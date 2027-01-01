################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_1_Onglets/onglet_2                                           #
# Onglet 2.8 – Base commune aux deux arbres, faits de cartes dépliables        #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from datetime import date

from PyQt6.QtCore import QPointF, QRectF, QSize, Qt
from PyQt6.QtGui import QFont, QFontMetricsF, QPainter, QPainterPath, QPen
from PyQt6.QtWidgets import (
    QAbstractItemView,
    QFrame,
    QStyledItemDelegate,
    QTreeWidget,
    QTreeWidgetItem,
)

from _0_Utilitaires._0_02_couleurs import melanger
from _0_Utilitaires._0_07_voyages import table_pays_visites
from _0_Utilitaires._0_15_dates import dans
from _4_Interface._4_1_Onglets.onglet_2.onglet_2_01_dessin import (
    CONTINENT_INCONNU,
    charger_drapeau,
    couleur_element,
    couleurs_onglet,
    dessiner_compagnons,
    dessiner_drapeau,
    ecrire,
    police,
)
from _4_Interface._4_1_Onglets.onglet_2.onglet_2_07_souvenir import dessiner_commentaire

# Identifiant de la carte, et contenu à dessiner
ROLE_IDENTIFIANT = Qt.ItemDataRole.UserRole
ROLE_CONTENU = Qt.ItemDataRole.UserRole + 1

# Séparation entre deux lieux
SEPARATEUR = "  ·  "


# 1 -- Contenu et dessin d'une ligne -------------------------------------------


def lieux_par_pays(voyage: dict) -> list:
    """Donne les lieux d'un voyage : triplets (pays, granularité, lieux)."""

    return [
        (pays, granularite, lieux or [])
        for clef, granularite in (("granu_1", "Régions"), ("granu_2", "Départements"))
        for pays, lieux in (voyage.get(clef) or {}).items()
    ]


class DessinCarte(QStyledItemDelegate):
    """Confie le dessin des lignes à l'arbre : une carte, ou un de ses détails."""

    def paint(self, painter, option, index):
        """Confie le dessin de la ligne à l'arbre."""

        contenu = index.data(ROLE_CONTENU)
        if not contenu:
            return

        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        arbre, zone = self.parent(), QRectF(option.rect)
        if index.parent().isValid():
            arbre.dessiner_detail(painter, zone, contenu)
        else:
            arbre.dessiner_carte(
                painter,
                zone,
                contenu,
                survol=index.data(ROLE_IDENTIFIANT) == arbre.carte_survolee,
                ouvert=arbre.isExpanded(index),
            )

        painter.restore()

    def sizeHint(self, option, index):
        arbre = self.parent()
        return QSize(
            0,
            (
                arbre.hauteur_detail(index.data(ROLE_CONTENU))
                if index.parent().isValid()
                else arbre.HAUTEUR_CARTE
            ),
        )


# 2 -- Arbre -------------------------------------------------------------------


class ArbreCartes(QTreeWidget):
    """Arbre à deux niveaux : des cartes, et leurs détails une fois dépliées.

    Les classes filles définissent `HAUTEUR_CARTE` et `dessiner_carte`. Un clic
    sur une carte la déplie ou la replie.
    """

    HAUTEUR_CARTE = 50

    # Retrait des détails de chaque côté, et marges de leur texte
    RETRAIT_DETAIL = 14
    MARGE_DETAIL = 10

    def __init__(self, constantes, fonction_traduire, parent=None):
        super().__init__(parent)

        self.constantes = constantes
        self.fonction_traduire = fonction_traduire
        self.langue = "français"
        self.couleurs = couleurs_onglet(style=1)

        # Continent de chaque pays, qui donne sa couleur à la carte. Un pays peut
        # figurer dans plusieurs listes : même choix que dans l'onglet 4.1.
        table = table_pays_visites(
            dict_granu={}, continents=constantes.liste_regions_monde, palette={}
        )
        self.continents = dict(zip(table["pays"], table["continent"], strict=True))

        # Carte sous la souris, et carte enfoncée
        self.carte_survolee = None
        self.carte_pressee = None

        # Configuration de l'arbre
        self.setHeaderHidden(True)
        self.setColumnCount(1)
        self.setIndentation(0)
        self.setRootIsDecorated(False)
        self.setExpandsOnDoubleClick(False)
        self.setSelectionMode(QAbstractItemView.SelectionMode.NoSelection)
        self.setFrameShape(QFrame.Shape.NoFrame)
        self.setAnimated(True)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.setVerticalScrollMode(QAbstractItemView.ScrollMode.ScrollPerPixel)
        self.verticalScrollBar().setSingleStep(18)
        self.setMouseTracking(True)
        self.setItemDelegate(DessinCarte(self))

    # 2.1 -- Configuration -----------------------------------------------------

    def set_langue(self, langue):
        """Définit la langue utilisée pour les noms de pays et les libellés."""
        self.langue = langue

    def set_couleurs(self, couleurs: dict):
        """Applique les couleurs renvoyées par `couleurs_onglet`."""
        self.couleurs = couleurs
        self.viewport().update()

    def nom_pays(self, pays: str) -> str:
        """Traduit le nom d'un pays dans la langue de l'interface."""

        return self.constantes.pays_differentes_langues.get(pays, {}).get(
            self.langue, str(pays)
        )

    def nom_granularite(self, granularite: str) -> str:
        """Traduit « Régions » ou « Départements »."""

        return (
            self.constantes.parametres_traduits.get("granularite", {})
            .get(self.langue, {})
            .get(granularite, granularite)
        )

    def delai(self, voyage: dict) -> str:
        """Écrit le temps qui reste avant un voyage à venir : « Dans 12 jours »."""

        return dans(
            date.fromisoformat(str(voyage["date_debut"])[:10]),
            date.today(),
            self.constantes.ecriture_des_dates.get(self.langue, {}),
            self.langue,
            self.constantes.dict_langues_dispo.get(self.langue, ""),
        )

    def drapeau(self, pays: str):
        """Donne le drapeau d'un pays."""
        return charger_drapeau(self.constantes.direction_donnees_drapeaux, pays)

    def continent(self, pays: str | None) -> str:
        """Donne le continent d'un pays, parmi ceux qui ont une couleur."""

        continent = self.continents.get(pays)
        return continent if continent in self.couleurs["vives"] else CONTINENT_INCONNU

    # 2.2 -- Remplissage -------------------------------------------------------

    def remplir(self, cartes: list):
        """Reconstruit l'arbre, en gardant les cartes dépliées et la position.

        `cartes` contient des triplets (identifiant, contenu, détails).
        """

        depliees = {
            self.topLevelItem(i).data(0, ROLE_IDENTIFIANT)
            for i in range(self.topLevelItemCount())
            if self.topLevelItem(i).isExpanded()
        }
        position = self.verticalScrollBar().value()

        self.survoler()
        self.clear()

        items = []
        for identifiant, contenu, details in cartes:

            item = QTreeWidgetItem()
            item.setData(0, ROLE_IDENTIFIANT, identifiant)
            item.setData(0, ROLE_CONTENU, contenu)
            item.setData(
                0, Qt.ItemDataRole.AccessibleTextRole, contenu.get("titre", "")
            )

            for i, detail in enumerate(details):
                ligne = QTreeWidgetItem(item)
                ligne.setData(
                    0,
                    ROLE_CONTENU,
                    detail
                    | {
                        "carte": identifiant,
                        "premier": i == 0,
                        "dernier": i == len(details) - 1,
                    },
                )

            items.append(item)

        self.addTopLevelItems(items)

        # Sans animation : l'arbre est reconstruit, pas déplié par l'utilisateur.
        self.setAnimated(False)
        for item in items:
            item.setExpanded(item.data(0, ROLE_IDENTIFIANT) in depliees)
        self.setAnimated(True)

        self.verticalScrollBar().setValue(position)

    # 2.3 -- Détails d'une carte -----------------------------------------------

    def _polices_detail(self):
        """Donne les polices du titre et du texte d'un détail."""

        return (
            police(self.font(), 12, QFont.Weight.DemiBold),
            police(self.font(), 12),
        )

    def _largeur_texte_detail(self) -> float:
        return self.viewport().width() - 2 * (self.RETRAIT_DETAIL + self.MARGE_DETAIL)

    def hauteur_detail(self, detail: dict) -> int:
        """Calcule la hauteur d'un détail, dont le texte passe à la ligne."""

        hauteur = 25 + (4 if detail["dernier"] else 0)
        if detail["texte"]:
            _, fonte = self._polices_detail()
            hauteur += (
                QFontMetricsF(fonte)
                .boundingRect(
                    QRectF(0, 0, max(40, self._largeur_texte_detail()), 10**5),
                    int(Qt.TextFlag.TextWordWrap),
                    detail["texte"],
                )
                .height()
                + 5
            )

        return round(hauteur)

    def dessiner_detail(self, painter: QPainter, zone: QRectF, detail: dict):
        """Dessine un détail : un volet accroché sous la carte."""

        volet = zone.adjusted(self.RETRAIT_DETAIL, 0, -self.RETRAIT_DETAIL, 0)

        # -- Volet, arrondi en bas du dernier détail ---------------------------
        fond = QPainterPath()
        if detail["dernier"]:
            volet.setBottom(volet.bottom() - 4)
            fond.addRoundedRect(volet.adjusted(0, -12, 0, 0), 8, 8)
        else:
            fond.addRect(volet)
        painter.setClipRect(zone)
        # Avec le thème des cartes, le volet rappelle la couleur de sa carte.
        teinte = couleur_element(self.couleurs, detail["carte"])
        painter.fillPath(
            fond,
            (
                self.couleurs["fond_doux"]
                if teinte is None
                else melanger(self.couleurs["fond"], teinte, 0.2)
            ),
        )

        if not detail["premier"]:
            painter.setPen(QPen(self.couleurs["bord"], 0.8, Qt.PenStyle.DotLine))
            painter.drawLine(
                QPointF(volet.left() + self.MARGE_DETAIL, volet.top()),
                QPointF(volet.right() - self.MARGE_DETAIL, volet.top()),
            )

        # -- Titre : drapeau ou icône, nom, puis précision à droite ------------
        ligne = volet.adjusted(self.MARGE_DETAIL, 3, -self.MARGE_DETAIL, 0)
        ligne.setHeight(21)
        gras, normal = self._polices_detail()

        retrait = 0
        if detail.get("pays"):
            dessiner_drapeau(
                painter,
                QRectF(ligne.left(), ligne.top() + 3, 22, 15),
                self.drapeau(detail["pays"]),
            )
            retrait = 28
        elif detail.get("commentaire"):
            dessiner_commentaire(
                painter, QPointF(ligne.left() + 10, ligne.center().y()), 20
            )
            retrait = 28
        elif detail.get("compagnons"):
            dessiner_compagnons(
                painter,
                QPointF(ligne.left() + 10, ligne.center().y()),
                17,
                self.couleurs["accent"],
            )
            retrait = 28

        precision = detail.get("precision", "")
        petite = police(self.font(), 11)
        largeur = QFontMetricsF(petite).horizontalAdvance(precision) + 1
        ecrire(
            painter,
            ligne.adjusted(retrait, 0, -largeur - 6, 0),
            detail["titre"],
            gras,
            self.couleurs["texte"],
        )
        ecrire(
            painter,
            ligne.adjusted(ligne.width() - largeur, 0, 0, 0),
            precision,
            petite,
            self.couleurs["texte_doux"],
        )

        # -- Lieux ou commentaire, à la ligne si besoin ------------------------
        if detail["texte"]:
            painter.setFont(normal)
            painter.setPen(self.couleurs["texte_doux"])
            painter.drawText(
                QRectF(
                    ligne.left(),
                    ligne.bottom() + 1,
                    self._largeur_texte_detail(),
                    zone.height(),
                ),
                int(Qt.TextFlag.TextWordWrap),
                detail["texte"],
            )

    def dessiner_carte(self, painter, zone, contenu, survol, ouvert):
        """Dessine une carte repliée ou dépliée."""
        raise NotImplementedError

    # 2.4 -- Affichage ---------------------------------------------------------

    def drawRow(self, painter, option, index):
        """Dessine la ligne sans les fonds de survol du style de Windows."""

        option.rect = self.visualRect(index)
        self.itemDelegate().paint(painter, option, index)

    def resizeEvent(self, event):
        """Recalcule la hauteur des détails, qui dépend de la largeur."""

        super().resizeEvent(event)
        if event.oldSize().width() != event.size().width():
            self.scheduleDelayedItemsLayout()

    # 2.5 -- Souris ------------------------------------------------------------

    def survoler(self, position=None):
        """Retient la carte qui se trouve sous la souris."""

        item = self.itemAt(position) if position is not None else None
        carte = item.data(0, ROLE_IDENTIFIANT) if item else None

        if carte != self.carte_survolee:
            self.carte_survolee = carte
            self.viewport().setCursor(
                Qt.CursorShape.ArrowCursor
                if carte is None
                else Qt.CursorShape.PointingHandCursor
            )
            self.viewport().update()

    def cliquer(self, item, position):
        """Réagit à un clic sur une carte : elle se déplie ou se replie."""

        if item.childCount():
            item.setExpanded(not item.isExpanded())

    def mouseMoveEvent(self, event):
        super().mouseMoveEvent(event)
        self.survoler(event.position().toPoint())

    def mousePressEvent(self, event):
        super().mousePressEvent(event)
        self.survoler(event.position().toPoint())
        if event.button() == Qt.MouseButton.LeftButton:
            self.carte_pressee = self.carte_survolee

    def mouseReleaseEvent(self, event):
        super().mouseReleaseEvent(event)
        position = event.position().toPoint()
        self.survoler(position)

        carte, self.carte_pressee = self.carte_pressee, None
        if carte is not None and carte == self.carte_survolee:
            self.cliquer(self.itemAt(position), position)

    def leaveEvent(self, event):
        super().leaveEvent(event)
        self.survoler()
