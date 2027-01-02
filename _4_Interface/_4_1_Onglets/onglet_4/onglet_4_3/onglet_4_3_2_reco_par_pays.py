################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_1_Onglets/onglet_4/onglet_4_3                                #
# Onglet 4.3.2 – Suggestions par pays                                          #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


import math
import random

from PyQt6.QtCore import (
    QElapsedTimer,
    QPointF,
    QRectF,
    Qt,
    QTimer,
    QVariantAnimation,
)
from PyQt6.QtGui import (
    QBrush,
    QColor,
    QFont,
    QFontMetricsF,
    QLinearGradient,
    QPainter,
    QPen,
    QPixmap,
)
from PyQt6.QtWidgets import QSizePolicy, QWidget

from _0_Utilitaires._0_02_couleurs import degrade_vertical
from _0_Utilitaires._0_21_mouvement import ECRASEMENT_MIN
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_3.onglet_4_3_8_dessin import (
    ajuster_texte,
    creer_police,
    dessiner_affiche,
    dessiner_ombre,
    dessiner_rivet,
    image_icone_pays,
    police_technique,
    police_titre,
)
from _4_Interface._4_3_Dessins._4_3_9_Traits._4_3_9_traits import dessiner_traits


# 1 -- Classe de recommandations par pays --------------------------------------


class CarteRecommandationPays(QWidget):
    """
    Petit tableau mécanique de gare regroupant les recommandations d'un pays.

    Une affiche de voyage illustre le pays à gauche. À droite, son nom figure
    dans un bandeau et chaque région apparaît sur un volet mécanique, avec un
    numéro de voie, la meilleure saison pour y aller et les icônes de ses traits,
    en couleurs s'ils rappellent un voyage. Les volets basculent l'un après
    l'autre lorsque le tableau devient visible pour la première fois. Un nom trop
    long pour sa colonne défile ensuite, comme sur les afficheurs des gares.
    """

    # Dimensions, en pixels
    MARGE = 5
    EPAISSEUR_CADRE = 4
    ESPACE_INTERIEUR = 5
    HAUTEUR_ENTETE = 36
    HAUTEUR_LIGNE = 30
    ESPACEMENT_LIGNE = 3
    COTE_AFFICHE_MAX = 104
    COTE_ICONE = 20
    PAS_ICONE = 25
    COTE_SAISON = 23

    # Bascule des volets, en millisecondes
    DUREE_BASCULE = 380
    DECALAGE_BASCULE = 130

    # Défilement des noms trop longs : arrêt au début du nom, puis avancée
    PAUSE_NOM = 2500  # en millisecondes
    VITESSE_NOM = 0.032  # en pixels par milliseconde
    INTERVALLE_NOM = 30  # entre deux images, en millisecondes
    ESPACE_NOM = 45  # en pixels, entre la fin du nom et son retour
    FONDU_NOM = 12  # en pixels, aux bords de la colonne

    N_VOIES = 12
    COULEUR_ETEINTE = "#45494A"

    def __init__(
        self,
        fonction_traduction,
        pays_nom: str,
        emoji: str,
        regions: list[str],
        parent=None,
        fonction_dessin_icone=None,
        animer: bool = True,
        traits: list[list] | None = None,
    ):
        """
        Crée la carte d'un pays et ses dimensions selon son nombre de régions.

        traits : ceux de chaque région, dans le même ordre pour toutes.
        """
        super().__init__(parent)

        self.pays_nom = pays_nom
        self.emoji = emoji
        self.regions = regions
        # La saison a sa propre colonne, les autres traits se suivent
        self.saisons, self.traits = (
            [
                [trait for trait in ligne if (trait.theme == "saison") == seule]
                for ligne in traits or [[] for _ in regions]
            ]
            for seule in (True, False)
        )
        self.fonction_traduction = fonction_traduction
        self.fonction_dessin_icone = fonction_dessin_icone

        self.voies = self._attribuer_voies(regions)

        # Partie immobile du tableau (cadre, affiche, bandeau)
        self._fond: QPixmap | None = None
        self._clef_fond = None

        # Hauteur fixe : elle ne dépend que du nombre de régions.
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self.setFixedHeight(
            2 * (self.MARGE + self.EPAISSEUR_CADRE + self.ESPACE_INTERIEUR)
            + self.HAUTEUR_ENTETE
            + max(1, len(regions)) * (self.HAUTEUR_LIGNE + self.ESPACEMENT_LIGNE)
        )

        # Bascule des volets, déclenchée par le premier affichage
        duree = self.DUREE_BASCULE + self.DECALAGE_BASCULE * len(regions)
        self._temps = 0 if animer else duree
        self._animation = QVariantAnimation(self)
        self._animation.setStartValue(0)
        self._animation.setEndValue(duree)
        self._animation.setDuration(duree)
        self._animation.valueChanged.connect(self._avancer_bascule)
        self._a_animer = animer

        # Défilement des noms trop longs, arrêté tant qu'on ne voit pas le tableau
        self._police_nom = creer_police(police_technique(), 10, espacement=0.05)
        self._temps_noms = 0
        self._chrono_noms = QElapsedTimer()
        self._minuterie_noms = QTimer(self)
        self._minuterie_noms.setInterval(self.INTERVALLE_NOM)
        self._minuterie_noms.timeout.connect(self._avancer_noms)

    @classmethod
    def _attribuer_voies(cls, regions: list[str]) -> list[int]:
        """Attribue à chaque région une voie décorative.

        Le tirage dépend uniquement du nom des régions : une même suggestion
        garde sa voie d'un affichage à l'autre. Les voies d'un même tableau
        sont toutes différentes, dans la limite des voies disponibles.
        """
        voies = []
        for region in regions:
            alea = random.Random(region)
            libres = [v for v in range(1, cls.N_VOIES + 1) if v not in voies]
            voies.append(alea.choice(libres or range(1, cls.N_VOIES + 1)))
        return voies

    # 1.1 -- Animation ---------------------------------------------------------

    def _avancer_bascule(self, temps: int):
        """Mémorise l'avancement de la bascule et redessine les volets."""
        self._temps = temps
        self.update()

    def _avancement_ligne(self, numero: int) -> float:
        """Avancement entre 0 et 1 de la bascule d'une ligne."""
        ecoule = self._temps - numero * self.DECALAGE_BASCULE
        return max(0.0, min(1.0, ecoule / self.DUREE_BASCULE))

    def _longueur_nom(self, numero: int) -> float:
        """Longueur d'un nom de région, en pixels."""
        metrics = QFontMetricsF(self._police_nom, self)
        return metrics.horizontalAdvance(self.regions[numero].upper())

    def _noms_trop_longs(self) -> list[int]:
        """Numéros des régions dont le nom dépasse de sa colonne."""

        largeur = self._colonnes(self._rects_contenu()[1])["region"].width()
        return [i for i in range(len(self.regions)) if self._longueur_nom(i) > largeur]

    def _decalage_nom(self, numero: int) -> float:
        """
        Avancée d'un nom trop long vers la gauche.

        Elle est arrondie au pixel de l'écran : sinon, les lettres tremblent.
        """

        tour = self._longueur_nom(numero) + self.ESPACE_NOM
        temps = self._temps_noms % (self.PAUSE_NOM + tour / self.VITESSE_NOM)
        echelle = self.devicePixelRatioF()
        avancee = max(0.0, temps - self.PAUSE_NOM) * self.VITESSE_NOM
        return round(avancee * echelle) / echelle

    def _avancer_noms(self):
        """Fait défiler les noms trop longs, et ne redessine que leurs lignes."""

        # Le prochain dessin relancera la minuterie
        if self.visibleRegion().isEmpty():
            self._minuterie_noms.stop()
            return

        noms = self._noms_trop_longs()
        avant = [self._decalage_nom(i) for i in noms]
        # Un retard de l'application ne fait pas sauter le texte
        self._temps_noms += min(self._chrono_noms.restart(), 2 * self.INTERVALLE_NOM)

        for i, decalage in zip(noms, avant):
            if self._decalage_nom(i) != decalage:
                rect = self._rect_ligne(i)
                self.update(self._colonnes(rect)["region"].toAlignedRect())

    # 1.2 -- Géométrie ---------------------------------------------------------

    def _rect_cadre(self) -> QRectF:
        """Contour extérieur du tableau, sans son ombre."""
        m = self.MARGE
        return QRectF(m, m - 1, self.width() - 2 * m, self.height() - 2 * m)

    def _rects_contenu(self) -> tuple[QRectF, QRectF]:
        """Sépare l'intérieur du cadre entre l'affiche et le tableau."""

        retrait = self.EPAISSEUR_CADRE + self.ESPACE_INTERIEUR
        interieur = self._rect_cadre().adjusted(retrait, retrait, -retrait, -retrait)

        # Colonne de même largeur pour tous les pays : les tableaux empilés
        # restent alignés, quel que soit leur nombre de lignes.
        colonne = max(62.0, min(self.COTE_AFFICHE_MAX, interieur.width() * 0.16))
        cote = min(colonne, interieur.height() - self.ESPACEMENT_LIGNE)

        affiche = QRectF(0, 0, cote, cote)
        affiche.moveCenter(
            QPointF(interieur.left() + colonne / 2, interieur.center().y() - 1)
        )
        tableau = interieur.adjusted(colonne + 8, 0, 0, 0)
        return affiche, tableau

    def _rect_ligne(self, numero: int) -> QRectF:
        """Volet d'une région."""

        _, tableau = self._rects_contenu()
        return QRectF(
            tableau.left(),
            tableau.top()
            + self.HAUTEUR_ENTETE
            + self.ESPACEMENT_LIGNE
            + numero * (self.HAUTEUR_LIGNE + self.ESPACEMENT_LIGNE),
            tableau.width(),
            self.HAUTEUR_LIGNE,
        )

    def _colonnes(self, rect: QRectF) -> dict[str, QRectF]:
        """Découpe une ligne en colonnes, à l'identique pour le bandeau."""

        numero = min(38.0, rect.width() * 0.08)
        voie = min(58.0, rect.width() * 0.12)
        quand = min(50.0, rect.width() * 0.1) if any(self.saisons) else 0.0
        icones = self.PAS_ICONE * max(map(len, self.traits), default=0)
        traits = min(icones + 8.0, rect.width() * 0.36)

        def colonne(gauche: float, largeur: float) -> QRectF:
            return QRectF(gauche, rect.top(), largeur, rect.height())

        return {
            "numero": colonne(rect.left(), numero),
            "region": colonne(
                rect.left() + numero + 10,
                rect.width() - numero - voie - quand - traits - 18,
            ),
            "voie": colonne(rect.right() - traits - quand - voie, voie),
            "quand": colonne(rect.right() - traits - quand, quand),
            "traits": colonne(rect.right() - traits, traits),
        }

    # 1.3 -- Dessin principal --------------------------------------------------

    def paintEvent(self, event):
        """Dessine la partie immobile, puis les volets des destinations."""

        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        echelle = self.devicePixelRatioF()
        if self._clef_fond != (self.width(), echelle):
            self._fond = self._creer_fond(echelle)
            self._clef_fond = (self.width(), echelle)

        painter.drawPixmap(QPointF(0, 0), self._fond)

        for i in range(len(self.regions)):
            rect = self._rect_ligne(i)
            if rect.intersects(QRectF(event.rect())):
                self._dessiner_volet(
                    painter, rect, numero=i, avancement=self._avancement_ligne(i)
                )

        if self._a_animer:
            self._a_animer = False
            self._animation.start()

        # Les noms attendent que tous les volets soient en place
        elif (
            not self._minuterie_noms.isActive()
            and self._avancement_ligne(len(self.regions) - 1) >= 1
            and self._noms_trop_longs()
        ):
            self._chrono_noms.start()
            self._minuterie_noms.start()

    def _creer_fond(self, echelle: float) -> QPixmap:
        """Dessine une fois pour toutes le cadre, l'affiche et le bandeau."""

        fond = QPixmap(
            math.ceil(self.width() * echelle), math.ceil(self.height() * echelle)
        )
        fond.setDevicePixelRatio(echelle)
        fond.fill(Qt.GlobalColor.transparent)

        painter = QPainter(fond)
        painter.setRenderHints(
            QPainter.RenderHint.Antialiasing | QPainter.RenderHint.SmoothPixmapTransform
        )

        # Cadre métallique
        cadre = self._rect_cadre()
        dessiner_ombre(painter, cadre, rayon=5, diffusion=4, decalage=2, alpha=95)

        painter.setPen(QPen(QColor("#1D1E1F"), 0.9))
        painter.setBrush(
            degrade_vertical(
                cadre, (0.0, "#6B6F71"), (0.35, "#3E4243"), (1.0, "#252728")
            )
        )
        painter.drawRoundedRect(cadre, 5, 5)

        # Surface intérieure
        e = self.EPAISSEUR_CADRE
        painter.setPen(QPen(QColor("#0C0D0D"), 0.8))
        painter.setBrush(QColor("#121414"))
        painter.drawRoundedRect(cadre.adjusted(e, e, -e, -e), 3, 3)

        # Affiche du pays
        affiche, tableau = self._rects_contenu()
        image = None
        if self.fonction_dessin_icone is not None:
            image = image_icone_pays(
                self.fonction_dessin_icone, round(affiche.width()), echelle, sepia=True
            )
        dessiner_affiche(painter, affiche, image=image, emoji=self.emoji)

        # Bandeau du pays
        self._dessiner_entete(
            painter,
            QRectF(tableau.left(), tableau.top(), tableau.width(), self.HAUTEUR_ENTETE),
        )

        # Rivets
        for x in (cadre.left() + 5, cadre.right() - 5):
            for y in (cadre.top() + 5, cadre.bottom() - 5):
                dessiner_rivet(painter, QPointF(x, y), 1.9)

        painter.end()
        return fond

    # 1.4 -- Bandeau du pays ---------------------------------------------------

    def _dessiner_entete(self, painter: QPainter, rect: QRectF):
        """Dessine le bandeau du pays et le titre de la colonne des voies."""

        painter.setBrush(degrade_vertical(rect, (0.0, "#34433F"), (1.0, "#1F2B29")))
        painter.setPen(QPen(QColor("#4F5F5A"), 0.7))
        painter.drawRoundedRect(rect, 2, 2)

        # Reflet supérieur et filet en laiton
        painter.setPen(QPen(QColor(255, 255, 255, 22), 0.7))
        painter.drawLine(
            QPointF(rect.left() + 4, rect.top() + 1),
            QPointF(rect.right() - 4, rect.top() + 1),
        )
        painter.setPen(QPen(QColor("#A47D3B"), 1.1))
        painter.drawLine(
            QPointF(rect.left() + 1, rect.bottom() - 0.6),
            QPointF(rect.right() - 1, rect.bottom() - 0.6),
        )

        colonnes = self._colonnes(rect)

        # Pays
        zone_pays = QRectF(rect)
        zone_pays.setLeft(rect.left() + 12)
        zone_pays.setRight(colonnes["voie"].left() - 8)

        texte = ajuster_texte(
            painter,
            texte=self.pays_nom,
            famille=police_titre(),
            largeur=zone_pays.width(),
            taille_max=15,
            taille_min=9,
        )
        painter.setPen(QColor("#F0E8D2"))
        painter.drawText(
            zone_pays, Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft, texte
        )

        # Titres des colonnes
        painter.setPen(QColor("#B5B2A4"))
        for nom in ("voie", "quand"):
            if colonnes[nom].isEmpty():
                continue
            texte = ajuster_texte(
                painter,
                texte=self.fonction_traduction(f"onglet_4_3_{nom}").upper(),
                famille=police_technique(),
                largeur=colonnes[nom].width() - 4,
                taille_max=7,
                taille_min=5,
                espacement=0.08,
            )
            painter.drawText(colonnes[nom], Qt.AlignmentFlag.AlignCenter, texte)

    # 1.5 -- Volets mécaniques -------------------------------------------------

    def _dessiner_volet(
        self, painter: QPainter, rect: QRectF, numero: int, avancement: float
    ):
        """Dessine un volet, éventuellement en train de basculer.

        Comme sur un vrai tableau à palettes, la moitié supérieure vierge tombe
        et découvre le haut du texte, puis se rabat en montrant le bas.
        """

        if avancement >= 1:
            self._dessiner_palette(painter, rect)
            self._dessiner_destination(painter, rect, numero)
            self._dessiner_charniere(painter, rect)
            return

        y_centre = rect.center().y()
        haut = QRectF(rect.left(), rect.top(), rect.width(), rect.height() / 2)
        bas = haut.translated(0, haut.height())

        # Palette vierge, puis moitié haute du texte dès le début de la chute
        self._dessiner_palette(painter, rect)
        if avancement > 0:
            painter.save()
            painter.setClipRect(haut)
            self._dessiner_destination(painter, rect, numero)
            painter.restore()

        # Palette en mouvement, écrasée vers la charnière centrale
        chute = avancement < 0.5
        ouverture = abs(math.cos(avancement * math.pi))

        painter.save()
        painter.translate(0, y_centre)
        painter.scale(1, max(ECRASEMENT_MIN, ouverture))
        painter.translate(0, -y_centre)
        painter.setClipRect(haut if chute else bas)

        self._dessiner_palette(painter, rect)
        if not chute:
            self._dessiner_destination(painter, rect, numero)

        # Elle s'assombrit à mesure qu'elle se présente par la tranche.
        painter.fillRect(rect, QColor(0, 0, 0, round(120 * (1 - ouverture))))
        painter.restore()

        self._dessiner_charniere(painter, rect)

    @staticmethod
    def _dessiner_palette(painter: QPainter, rect: QRectF):
        """Dessine le fond noir mat d'un volet."""
        painter.setBrush(
            degrade_vertical(
                rect,
                (0.00, "#272929"),
                (0.48, "#191A1A"),
                (0.52, "#101111"),
                (1.00, "#1D1E1E"),
            )
        )
        painter.setPen(QPen(QColor("#353838"), 0.6))
        painter.drawRoundedRect(rect, 1.5, 1.5)

        # Fente centrale, sous le texte
        y = rect.center().y()
        painter.setPen(QPen(QColor("#050505"), 1.0))
        painter.drawLine(QPointF(rect.left() + 1, y), QPointF(rect.right() - 1, y))

    @staticmethod
    def _dessiner_charniere(painter: QPainter, rect: QRectF):
        """Dessine la coupure du texte entre les deux palettes."""

        y = rect.center().y()

        # Trait fin et translucide, pour ne pas gêner la lecture
        painter.setPen(QPen(QColor(5, 5, 5, 105), 0.8))
        painter.drawLine(QPointF(rect.left() + 1, y), QPointF(rect.right() - 1, y))

    # 1.6 -- Destination -------------------------------------------------------

    def _dessiner_destination(self, painter: QPainter, rect: QRectF, numero: int):
        """Écrit une région avec son numéro, sa voie, sa saison et ses icônes."""

        colonnes = self._colonnes(rect)
        centre = Qt.AlignmentFlag.AlignCenter

        # Séparations verticales
        painter.setPen(QPen(QColor(85, 86, 85, 110), 0.6))
        for x in (
            colonnes["numero"].right(),
            colonnes["voie"].left(),
            colonnes["quand"].left(),
            colonnes["traits"].left(),
        ):
            painter.drawLine(QPointF(x, rect.top() + 4), QPointF(x, rect.bottom() - 4))

        # Numéro
        painter.setFont(QFont(police_technique(), 8, QFont.Weight.DemiBold))
        painter.setPen(QColor("#96937F"))
        painter.drawText(colonnes["numero"], centre, f"{numero + 1:02d}")

        self._dessiner_nom(painter, colonnes["region"], numero)

        # Voie : petite plaque de quai émaillée bleue
        plaque = QRectF(0, 0, 25, 19)
        plaque.moveCenter(colonnes["voie"].center())
        painter.setPen(QPen(QColor("#D9D3BF"), 0.9))
        painter.setBrush(degrade_vertical(plaque, (0.0, "#33607F"), (1.0, "#1F4259")))
        painter.drawRoundedRect(plaque, 2.5, 2.5)
        painter.setFont(QFont(police_technique(), 8, QFont.Weight.Bold))
        painter.setPen(QColor("#F6F1E2"))
        painter.drawText(plaque, centre, str(self.voies[numero]))

        # Meilleure saison, puis icônes de la région
        for zone, traits, cote in (
            (colonnes["quand"], self.saisons[numero], self.COTE_SAISON),
            (
                colonnes["traits"].adjusted(4, 0, -4, 0),
                self.traits[numero],
                self.COTE_ICONE,
            ),
        ):
            dessiner_traits(
                painter,
                zone=zone,
                traits=traits,
                cote=cote,
                eteinte=self.COULEUR_ETEINTE,
            )

    def _dessiner_nom(self, painter: QPainter, zone: QRectF, numero: int):
        """Écrit le nom d'une région, qui défile s'il dépasse de sa colonne."""

        nom = self.regions[numero].upper()
        longueur = self._longueur_nom(numero)
        cote = Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft
        couleur = QColor("#F1EDDF")

        painter.setFont(self._police_nom)
        painter.setPen(couleur)
        if longueur <= zone.width():
            painter.drawText(zone, cote, nom)
            return

        # Le texte s'efface aux bords, mais le début du nom est net à l'arrêt
        decalage = self._decalage_nom(numero)
        efface = QColor(couleur)
        efface.setAlpha(0)
        fondu = QLinearGradient(zone.left(), 0, zone.right(), 0)
        bord = self.FONDU_NOM / zone.width()
        fondu.setColorAt(0, efface if decalage else couleur)
        fondu.setColorAt(bord, couleur)
        fondu.setColorAt(1 - bord, couleur)
        fondu.setColorAt(1, efface)

        painter.save()
        painter.setClipRect(zone, Qt.ClipOperation.IntersectClip)
        painter.setPen(QPen(QBrush(fondu), 1))
        for depart in (0, longueur + self.ESPACE_NOM):
            place = zone.translated(depart - decalage, 0)
            place.setWidth(longueur + 1)
            if place.left() < zone.right():
                painter.drawText(place, cote, nom)
        painter.restore()
