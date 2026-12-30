################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_1_Onglets/onglet_4/                                          #
# 4.5 – Diagramme de Gantt                                                     #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from dataclasses import dataclass
from datetime import date, datetime
from operator import attrgetter

from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import QColor, QFont, QMouseEvent, QPainter, QPen
from PyQt6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QSizePolicy,
    QToolTip,
    QVBoxLayout,
    QWidget,
)

from _0_Utilitaires._0_07_fonctions_voyages import date_fin_effective
from _0_Utilitaires._0_10_selecteur_date import SelecteurDate
from _0_Utilitaires._0_2_fonctions_graphiques import generer_couleur_aleatoire_hex

# 1 -- Données ----------------------------------------------------------------


## 1.1 -- Structure d'un voyage normalisé --------------------------------------


@dataclass(frozen=True, slots=True)
class Voyage:
    """Voyage normalisé, prêt à être filtré et dessiné.

    Les dates sont des instances de ``datetime.date`` ; les entrées invalides
    sont écartées lors de la normalisation.
    """

    id: object
    label: str
    deb: date
    fin: date


## 1.2 -- Conversion d'une valeur en date --------------------------------------


def convertir_date(valeur) -> date:
    """
    Convertit une valeur en ``datetime.date``.

    Accepte ``datetime``, ``date`` ou toute valeur dont les 10 premiers
    caractères suivent le format ``YYYY-MM-DD``.
    """

    # ``datetime`` hérite de ``date`` : il doit donc être testé en premier.
    if isinstance(valeur, datetime):
        return valeur.date()

    if isinstance(valeur, date):
        return valeur

    return date.fromisoformat(str(valeur)[:10])


## 1.3 -- Nettoyage et normalisation des voyages --------------------------------


def traiter_voyages(
    voyages: dict,
    voyage_label: str = "nom",
    date_min_label: str = "date_debut",
) -> list[Voyage]:
    """
    Normalise les voyages une seule fois, triés chronologiquement.

    Les voyages sans nom, sans date ou avec une date invalide sont ignorés. Un
    voyage en cours s'arrête à aujourd'hui.
    """

    resultat = []

    for identifiant, item in voyages.items():

        label = item.get(voyage_label)
        debut = item.get(date_min_label)
        fin = date_fin_effective(item)

        if not (label and debut and fin):
            continue

        try:
            resultat.append(
                Voyage(
                    identifiant,
                    str(label),
                    convertir_date(debut),
                    convertir_date(fin),
                )
            )
        except (ValueError, TypeError):
            continue

    resultat.sort(key=attrgetter("deb", "fin", "label"))

    return resultat


## 1.4 -- Filtrage selon la période affichée ------------------------------------


def filtrer_voyages(
    voyages: list[Voyage],
    date_min: date,
    date_max: date,
) -> list[Voyage]:
    """Conserve les voyages qui intersectent la période demandée."""

    return [v for v in voyages if v.fin >= date_min and v.deb <= date_max]


# 2 -- Widget de dessin du Gantt -----------------------------------------------


class DiagrammeGantt(QWidget):
    """Widget PyQt6 qui dessine les voyages sous forme de diagramme de Gantt.

    Les dimensions sont exprimées en pixels. La géométrie est recalculée à la
    demande pour rester synchronisée avec le redimensionnement du widget.
    """

    MARGE_GAUCHE = 30
    MARGE_DROITE = 30
    MARGE_HAUT = 50
    MARGE_BAS = 40

    # Sommes réutilisées par les calculs de géométrie et de hauteur minimale.
    MARGE_HORIZONTALE = MARGE_GAUCHE + MARGE_DROITE
    MARGE_VERTICALE = MARGE_HAUT + MARGE_BAS

    # Barre + espace « confortable » quand la place ne manque pas
    HAUTEUR_BARRE_MAX = 22
    ESPACE_BARRE_MAX = 10

    # Valeurs minimales pour garder les barres lisibles
    HAUTEUR_BARRE_MIN = 6
    ESPACE_BARRE_MIN = 2

    UNITE_MAX = HAUTEUR_BARRE_MAX + ESPACE_BARRE_MAX
    UNITE_MIN = HAUTEUR_BARRE_MIN + ESPACE_BARRE_MIN

    LARGEUR_BARRE_MIN = 4
    NB_GRADUATIONS_MAX = 6

    # 2.1 -- Initialisation ----------------------------------------------------

    def __init__(self, parent=None):
        """Initialise le widget et les ressources de dessin réutilisables."""

        super().__init__(parent=parent)

        self.setMouseTracking(True)
        self.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Expanding,
        )

        # Données : liste de (Voyage, QColor)
        self._barres: list[tuple[Voyage, QColor]] = []
        self._graduations: list[tuple[date, str]] = []
        self._survol: int | None = None

        self.date_min = date.today()
        self.date_max = date.today()
        self._nb_jours = 1
        self.titre = ""

        # Objets de dessin créés une seule fois (et non à chaque paintEvent)
        self.couleur_accent = QColor("#10B981")

        self._pen_grille = QPen(QColor("#e5e7eb"), 1)
        self._pen_axe = QPen(QColor("#9ca3af"), 1)
        self._pen_accent = QPen(self.couleur_accent, 2)

        self._font_titre = QFont()
        self._font_titre.setPointSize(13)
        self._font_titre.setBold(True)
        self._font_titre.setLetterSpacing(
            QFont.SpacingType.PercentageSpacing,
            102,
        )

        self._font_axe = QFont()
        self._font_axe.setPointSize(8)

    # 2.2 -- Chargement des données -------------------------------------------

    def set_donnees(
        self,
        voyages: list[Voyage],
        couleurs: dict[object, QColor] | None = None,
        date_min: date | None = None,
        date_max: date | None = None,
        titre: str = "",
    ):
        """Remplace les données et recalcule les grandeurs dépendantes.

        Si une borne de période est omise, elle est déduite des voyages, ou
        prend la date du jour lorsqu'il n'y en a pas. Les voyages sans couleur
        associée utilisent la couleur d'accent.
        """

        couleurs = couleurs or {}

        self._barres = [(v, couleurs.get(v.id, self.couleur_accent)) for v in voyages]
        self._survol = None
        self.titre = titre

        aujourdhui = date.today()

        self.date_min = date_min or min(
            (v.deb for v in voyages),
            default=aujourdhui,
        )
        self.date_max = date_max or max(
            (v.fin for v in voyages),
            default=aujourdhui,
        )

        # Ces valeurs ne changent que lorsque les données ou la période changent.
        # Le minimum d'un jour évite une division par zéro dans _x_pour_date.
        self._nb_jours = max((self.date_max - self.date_min).days, 1)
        self._graduations = self._calculer_graduations()

        self.setMinimumHeight(
            self.MARGE_VERTICALE + max(len(self._barres), 1) * self.UNITE_MIN
        )

        self.update()

    # 2.3 -- Graduations mensuelles --------------------------------------------

    def _calculer_graduations(self) -> list[tuple[date, str]]:
        """Renvoie les premiers de mois à afficher, avec au plus six libellés.

        L'indice absolu d'un mois ``year * 12 + month - 1`` simplifie le
        passage d'une année à l'autre. Le pas est choisi avant la génération :
        les mois non affichés ne sont donc jamais construits.
        """

        d_min, d_max = self.date_min, self.date_max

        # Premier mois dont le 1er est supérieur ou égal à date_min.
        premier = d_min.year * 12 + d_min.month - 1 + (d_min.day != 1)
        dernier = d_max.year * 12 + d_max.month - 1
        nb_mois = max(dernier - premier + 1, 0)

        # Division entière arrondie au supérieur, avec un pas minimal de 1.
        pas = max(
            1,
            (nb_mois + self.NB_GRADUATIONS_MAX - 1) // self.NB_GRADUATIONS_MAX,
        )

        graduations = []
        for indice in range(premier, dernier + 1, pas):
            jour = date(indice // 12, indice % 12 + 1, 1)
            graduations.append((jour, jour.strftime("%b %Y")))

        return graduations

    # 2.4 -- Géométrie ---------------------------------------------------------

    def _geometrie(self) -> tuple[float, float, float]:
        """Renvoie ``(hauteur_barre, pas_vertical, largeur_zone)``.

        La hauteur et le pas vertical sont bornés pour garder les barres
        lisibles. Ce calcul est effectué à la demande afin de rester
        synchronisé avec le redimensionnement, sans état supplémentaire.
        """

        nb_barres = max(len(self._barres), 1)
        unite = (self.height() - self.MARGE_VERTICALE) / nb_barres
        unite = min(max(unite, self.UNITE_MIN), self.UNITE_MAX)

        hauteur = max(
            unite * self.HAUTEUR_BARRE_MAX / self.UNITE_MAX,
            self.HAUTEUR_BARRE_MIN,
        )

        # Équivalent à hauteur + max(unite - hauteur, ESPACE_BARRE_MIN),
        # sans avoir à calculer puis additionner une variable d'espace.
        pas_vertical = max(unite, hauteur + self.ESPACE_BARRE_MIN)
        largeur_zone = self.width() - self.MARGE_HORIZONTALE

        return hauteur, pas_vertical, largeur_zone

    def _x_pour_date(self, d: date, largeur_zone: float) -> float:
        """Position X d'une date, bornée aux extrémités de la zone affichée.

        La limitation des dates aux bords de la période permet de dessiner des
        voyages qui la débordent sans modifier leurs dates normalisées.
        """

        offset = min(max((d - self.date_min).days, 0), self._nb_jours)

        return self.MARGE_GAUCHE + offset / self._nb_jours * largeur_zone

    def _rect_barre(
        self,
        i: int,
        voyage: Voyage,
        geometrie: tuple[float, float, float],
    ) -> QRectF:
        """Rectangle de la i-ème barre (source unique : rendu ET survol)."""

        hauteur, pas, largeur_zone = geometrie

        x_deb = self._x_pour_date(voyage.deb, largeur_zone)
        x_fin = self._x_pour_date(voyage.fin, largeur_zone)

        return QRectF(
            x_deb,
            self.MARGE_HAUT + i * pas,
            max(x_fin - x_deb, self.LARGEUR_BARRE_MIN),
            hauteur,
        )

    # 2.5 -- Rendu -------------------------------------------------------------

    def paintEvent(self, event):
        """Dessine le titre, la grille mensuelle et les barres des voyages."""

        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        self._dessiner_titre(painter)

        if self._barres:

            geometrie = self._geometrie()

            self._dessiner_graduations(painter, geometrie[2])
            self._dessiner_barres(painter, geometrie)

        painter.end()

    def _dessiner_titre(self, painter: QPainter):
        """Dessine le titre et son trait décoratif centré."""

        if not self.titre:
            return

        largeur = self.width()
        centre = largeur / 2

        painter.setFont(self._font_titre)
        painter.drawText(
            QRectF(0, 8, largeur, 25),
            Qt.AlignmentFlag.AlignHCenter,
            self.titre,
        )

        # Petit trait décoratif
        painter.setPen(self._pen_accent)
        painter.drawLine(
            QPointF(centre - 22, 34),
            QPointF(centre + 22, 34),
        )

    def _dessiner_graduations(self, painter: QPainter, largeur_zone: float):
        """Dessine les lignes de grille puis leurs libellés mensuels."""

        bas = self.height() - self.MARGE_BAS

        positions = [
            (self._x_pour_date(d, largeur_zone), texte)
            for d, texte in self._graduations
        ]

        # Lignes de grille, puis textes : un seul changement de stylo chacun
        painter.setPen(self._pen_grille)

        for x, _ in positions:
            painter.drawLine(
                QPointF(x, self.MARGE_HAUT - 5),
                QPointF(x, bas),
            )

        painter.setFont(self._font_axe)
        painter.setPen(self._pen_axe)

        for x, texte in positions:
            painter.drawText(
                QRectF(x - 30, bas + 5, 60, 20),
                Qt.AlignmentFlag.AlignHCenter,
                texte,
            )

    def _dessiner_barres(self, painter: QPainter, geometrie):
        """Dessine chaque barre avec la couleur de son voyage."""

        hauteur, _, _ = geometrie
        rayon = min(4, hauteur / 2)

        painter.setPen(Qt.PenStyle.NoPen)

        for i, (voyage, couleur) in enumerate(self._barres):

            painter.setBrush(couleur.lighter(115) if i == self._survol else couleur)
            painter.drawRoundedRect(
                self._rect_barre(i, voyage, geometrie),
                rayon,
                rayon,
            )

    # 2.6 -- Gestion du survol -------------------------------------------------

    def _barre_sous_curseur(self, pos: QPointF) -> int | None:
        """
        Indice de la barre située sous ``pos``, ou None.

        La ligne est déduite directement de Y : pas de parcours de toutes les
        barres, donc coût constant quel que soit le nombre de voyages.
        """

        geometrie = self._geometrie()
        _, pas_vertical, _ = geometrie

        i = int((pos.y() - self.MARGE_HAUT) // pas_vertical)

        if not 0 <= i < len(self._barres):
            return None

        rect = self._rect_barre(i, self._barres[i][0], geometrie)

        return i if rect.contains(pos) else None

    def mouseMoveEvent(self, event: QMouseEvent):
        """Affiche l'infobulle du voyage survolé et actualise sa couleur."""

        i = self._barre_sous_curseur(event.position())

        if i is None:

            QToolTip.hideText()

        else:

            voyage = self._barres[i][0]

            QToolTip.showText(
                event.globalPosition().toPoint(),
                (f"{voyage.label}\n" f"{voyage.deb:%d/%m/%Y} - {voyage.fin:%d/%m/%Y}"),
                self,
            )

        if i != self._survol:

            self._survol = i
            self.update()

    def leaveEvent(self, event):
        """Efface l'infobulle et le survol lorsque la souris quitte le widget."""

        QToolTip.hideText()

        if self._survol is not None:

            self._survol = None
            self.update()

        super().leaveEvent(event)


# 3 -- Classe PyQt6 : onglet Calendrier des voyages ---------------------------


class CalendrierVisite(QWidget):
    """Onglet de calendrier combinant sélecteurs de dates et diagramme de Gantt."""

    # 3.1 -- Initialisation ----------------------------------------------------

    def __init__(
        self,
        fct_traduction,
        parent=None,
    ):
        """Construit les sélecteurs de période et le diagramme associé."""

        super().__init__(parent=parent)

        self.langue = "français"
        self.fct_traduction = fct_traduction

        # Voyages normalisés (les données brutes ne sont pas conservées)
        self.voyages_traites: list[Voyage] = []

        # identifiant du voyage -> QColor
        # Les couleurs survivent aux changements de bornes ou de langue.
        self.couleurs_voyages: dict[object, QColor] = {}

        # Style par défaut
        self.style = 1
        self.teinte = None
        self.nuances = {}

        # Sélecteurs de dates : de "il y a un an" à aujourd'hui
        aujourdhui = date.today()

        try:
            il_y_a_un_an = aujourdhui.replace(year=aujourdhui.year - 1)
        except ValueError:  # 29 février
            il_y_a_un_an = aujourdhui.replace(year=aujourdhui.year - 1, day=28)

        self.debut_voyage_label = QLabel()
        self.debut_voyage = SelecteurDate(
            parent=self,
            date=il_y_a_un_an.isoformat(),
        )

        self.fin_voyage_label = QLabel()
        self.fin_voyage = SelecteurDate(
            parent=self,
            date=aujourdhui.isoformat(),
        )

        self.debut_voyage.dateChanged.connect(self.creer_graphique)
        self.fin_voyage.dateChanged.connect(self.creer_graphique)

        # Disposition
        layout_dates = QHBoxLayout()
        layout_dates.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout_dates.addWidget(self.debut_voyage_label)
        layout_dates.addWidget(self.debut_voyage)
        layout_dates.addSpacing(50)
        layout_dates.addWidget(self.fin_voyage_label)
        layout_dates.addWidget(self.fin_voyage)

        self.diagramme = DiagrammeGantt(parent=self)

        # Nommé ``layout_principal`` : ``self.layout`` masquerait la méthode
        # ``QWidget.layout()``.
        self.layout_principal = QVBoxLayout(self)
        self.layout_principal.addLayout(layout_dates)
        self.layout_principal.addWidget(self.diagramme, stretch=1)

    # 3.2 -- Mise à jour de la langue -----------------------------------------

    def set_langue(self, langue: str):
        """Met à jour les libellés traduits puis reconstruit le graphique."""

        self.langue = langue

        self.debut_voyage_label.setText(
            self.fct_traduction("general_voyage_debut", suffixe=" :")
        )
        self.fin_voyage_label.setText(
            self.fct_traduction("general_voyage_fin", suffixe=" :")
        )

        self.creer_graphique()

    # 3.3 -- Mise à jour des voyages ------------------------------------------

    def set_voyages(self, voyages: dict):
        """Normalise les voyages et actualise leur représentation graphique.

        Les couleurs des voyages déjà connus sont conservées.
        """

        self.voyages_traites = traiter_voyages(voyages)

        # Les voyages déjà connus gardent leur couleur
        self._mettre_a_jour_couleurs_voyages(forcer=False)

        self.creer_graphique()

    # 3.4 -- Mise à jour du style ---------------------------------------------

    def set_style(self, style, teinte, nuances):
        """Applique un nouveau thème en recréant les couleurs des voyages."""

        self.style = style
        self.teinte = teinte
        self.nuances = nuances

        # Le thème change : toutes les couleurs sont recréées
        self._mettre_a_jour_couleurs_voyages(forcer=True)

        self.creer_graphique()

    # 3.5 -- Couleurs des voyages ---------------------------------------------

    def _mettre_a_jour_couleurs_voyages(self, forcer: bool = False):
        """
        Affecte une couleur (QColor) à chaque voyage.

        Si ``forcer`` vaut False, les couleurs existantes sont conservées ;
        sinon toutes sont recréées. Les voyages disparus sont purgés.
        """

        anciennes = {} if forcer else self.couleurs_voyages

        self.couleurs_voyages = {
            v.id: (
                anciennes[v.id]
                if v.id in anciennes
                else QColor(
                    generer_couleur_aleatoire_hex(
                        preset=self.nuances,
                        teintes_autorisees=self.teinte,
                    )
                )
            )
            for v in self.voyages_traites
        }

    # 3.6 -- Création du graphique --------------------------------------------

    def creer_graphique(self):
        """Filtre les voyages sur la période sélectionnée et met à jour le Gantt.

        Une date invalide laisse le graphique inchangé.
        """

        try:
            date_min = convertir_date(self.debut_voyage.obtenir_date_str())
            date_max = convertir_date(self.fin_voyage.obtenir_date_str())
        except (ValueError, TypeError):
            return

        self.diagramme.set_donnees(
            voyages=filtrer_voyages(self.voyages_traites, date_min, date_max),
            couleurs=self.couleurs_voyages,
            date_min=date_min,
            date_max=date_max,
            titre=self.fct_traduction("titre_graphique_calendrier_voyages"),
        )
