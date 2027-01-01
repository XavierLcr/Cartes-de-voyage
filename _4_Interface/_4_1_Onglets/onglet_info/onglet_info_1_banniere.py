################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_1_Onglets/onglet_info                                        #
# Onglet d'informations 1 – Bannière                                           #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from PyQt6.QtCore import QEasingCurve, QPointF, QRectF, Qt, QVariantAnimation
from PyQt6.QtGui import QColor, QPainter, QPainterPath, QPen, QPixmap
from PyQt6.QtWidgets import QLabel, QSizePolicy, QVBoxLayout, QWidget

from _0_Utilitaires._0_07_voyages import table_pays_visites
from _4_Interface._4_1_Onglets.onglet_1.onglet_1_03_bouton import (
    HAUTEUR_ETABLI,
    LARGEUR_TALON,
    decouper_billet,
    dessiner_decoupe,
    dessiner_papier,
)
from _4_Interface._4_1_Onglets.onglet_2.onglet_2_01_dessin import (
    couleurs_onglet,
    dessiner_cachet,
    silhouette_avion,
)
from _4_Interface._4_1_Onglets.onglet_info.onglet_info_4_dessins import (
    dessiner_carte_depliee,
    dessiner_globe_bureau,
    dessiner_valise,
    situer,
)
from _4_Interface._4_3_Dessins._4_3_4_Transports._4_3_4_2_avion._4_3_4_2_2_avion_ligne import (
    _dessiner_avion_ligne,
)


# 1 -- Constantes --------------------------------------------------------------


HAUTEUR_BANNIERE = 96

# Talon de droite, entièrement couvert par la carte du monde
LARGEUR_CARTE = 268.0

# Espace entre les textes et les bords du papier
MARGE_TEXTE = 20

# Place à laisser au cachet, à droite des textes
LARGEUR_CACHET = 120

# Escales du vol : longitude, latitude et hauteur de l'arc qui y mène, rapportée à
# la distance.
ESCALES = (
    (-77, -12, 0.0),
    (2, 47, 0.10),
    (78, 22, 0.16),
    (139, 36, 0.14),
    (134, -23, 0.22),
)

# Encre de la route et des escales
ENCRE_ROUTE = "#C23B55"

# Longueur de l'avion, en pixels
TAILLE_AVION = 29.0

# Durée du vol complet, en millisecondes
DUREE_VOL = 7500


# 2 -- Classe de la bannière ---------------------------------------------------


class BanniereInformations(QWidget):
    """
    Titre de l'application sur un billet, comme le bouton « Publier les cartes ! ».

    À gauche, une valise et un globe ; à droite, une carte du monde dépliée. À
    chaque affichage, un avion y trace sa route puis reste posé à la dernière escale.
    """

    def __init__(self, direction: str, regions_monde: dict, parent=None):
        """
        direction : dossier des données de l'application, pour les contours des pays.
        regions_monde : pays de chaque continent.
        """

        super().__init__(parent)

        self.direction = direction
        self.regions_monde = regions_monde
        self.couleurs = couleurs_onglet(style=1)

        self.setMinimumHeight(HAUTEUR_BANNIERE)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)

        self._avancee = 1.0
        self._fond = None
        self._carte = None

        # Textes
        self.titre = QLabel("Mes Voyages")
        self.slogan = QLabel(wordWrap=True)
        self.version = QLabel()

        self.layout_textes = QVBoxLayout(self)
        self.layout_textes.setContentsMargins(
            round(LARGEUR_TALON) + MARGE_TEXTE, 5, round(LARGEUR_CARTE) + 14, 8
        )
        self.layout_textes.setSpacing(0)
        self.layout_textes.addStretch()
        self.layout_textes.addWidget(self.titre)
        self.layout_textes.addWidget(self.slogan)
        self.layout_textes.addSpacing(5)
        self.layout_textes.addWidget(self.version, alignment=Qt.AlignmentFlag.AlignLeft)
        self.layout_textes.addStretch()
        self.set_couleurs(self.couleurs)

        # Vol de l'avion
        self.vol = QVariantAnimation(self)
        self.vol.setDuration(DUREE_VOL)
        self.vol.setStartValue(0.0)
        self.vol.setEndValue(1.0)
        self.vol.setEasingCurve(QEasingCurve.Type.InOutSine)
        self.vol.valueChanged.connect(self._avancer)

    def definir_textes(self, slogan: str, version: str):
        """Renseigne le slogan et la version."""

        self.slogan.setText(slogan)
        self.version.setText(version)
        self._fond = None
        self.update()

    def set_couleurs(self, couleurs: dict):
        """Applique les couleurs renvoyées par ``couleurs_onglet``."""

        self.couleurs = couleurs
        self._fond = self._carte = None

        self.titre.setStyleSheet(
            "background: transparent; color: #FFFFFF; font-size: 27px;"
            "font-weight: 800;"
        )
        self.slogan.setStyleSheet(
            "background: transparent; color: #FFFFFF; font-size: 14px;"
            "font-weight: 600;"
        )
        self.version.setStyleSheet(
            f"background: {couleurs['talon_bloc'].name()};"
            f"color: {couleurs['texte'].name()}; font-size: 11px; font-weight: 700;"
            "border-radius: 5px; padding: 2px 9px;"
        )
        self.update()

    # 2.1 -- Animation ---------------------------------------------------------

    def _avancer(self, avancee: float):
        """Seule la carte change pendant le vol."""

        self._avancee = avancee
        self.update(self._zone_carte().toAlignedRect())

    def showEvent(self, event):
        """L'avion repart de la première escale."""

        super().showEvent(event)
        self._avancee = 0.0
        self.vol.start()

    def hideEvent(self, event):
        super().hideEvent(event)
        self.vol.stop()

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self._fond = None

    # 2.2 -- Mise en place -----------------------------------------------------

    def _zone_billet(self) -> QRectF:
        """Le billet laisse sous lui la place de son ombre."""

        return QRectF(self.rect()).adjusted(1, 1, -1, -4)

    def _zone_carte(self) -> QRectF:
        """Zone de la carte du monde, à droite du billet."""
        zone = self._zone_billet()
        zone.setLeft(zone.right() - LARGEUR_CARTE)
        return zone

    def _tracer_route(self) -> tuple[list, QPainterPath]:
        """Escales sur la carte, et route en arcs qui les relie."""

        carte = self._zone_carte()
        escales = [situer(carte, *escale[:2]) for escale in ESCALES]

        route = QPainterPath(escales[0])
        for depart, arrivee, (_, _, hauteur) in zip(escales, escales[1:], ESCALES[1:]):
            # Le sommet de l'arc s'écarte à angle droit de la ligne directe.
            ecart = arrivee - depart
            sommet = (depart + arrivee) / 2 + QPointF(ecart.y(), -ecart.x()) * hauteur
            route.quadTo(sommet, arrivee)

        return escales, route

    # 2.3 -- Dessin ------------------------------------------------------------

    def _creer_image(self, largeur: float, hauteur: float) -> QPixmap:
        """Image transparente, à la finesse de l'écran."""

        ratio = self.devicePixelRatioF()
        image = QPixmap(round(largeur * ratio), round(hauteur * ratio))
        image.setDevicePixelRatio(ratio)
        image.fill(Qt.GlobalColor.transparent)
        return image

    def _peindre_carte(self, zone: QRectF) -> QPixmap:
        """Carte du monde, qui ne change pas avec la largeur de la fenêtre."""

        table = table_pays_visites(
            dict_granu={}, continents=self.regions_monde, palette={}
        )
        image = self._creer_image(zone.width(), zone.height())
        painter = QPainter(image)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        dessiner_carte_depliee(
            painter,
            QRectF(0, 0, zone.width(), zone.height()),
            direction=self.direction,
            continents=dict(zip(table["pays"], table["continent"], strict=True)),
            couleurs=self.couleurs,
        )
        painter.end()
        return image

    def _peindre_fond(self) -> QPixmap:
        """Tout ce qui ne bouge pas, peint une seule fois par taille."""

        image = self._creer_image(self.width(), self.height())
        painter = QPainter(image)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)

        zone, carte = self._zone_billet(), self._zone_carte()
        plis = [zone.left() + LARGEUR_TALON, carte.left()]
        dessiner_papier(painter, zone, plis, self.couleurs)

        # -- Bagages, sur l'étagère du premier talon ----------------------------
        etagere = zone.bottom() - HAUTEUR_ETABLI + 2.5
        dessiner_globe_bureau(painter, QPointF(zone.left() + 97, etagere - 0.5), 19)
        dessiner_valise(painter, QPointF(zone.left() + 41, etagere))

        # -- Cachet, à l'encre pâle, si les textes lui laissent la place ---------
        textes = max(
            label.fontMetrics().horizontalAdvance(label.text())
            for label in (self.titre, self.slogan)
        )
        if plis[0] + MARGE_TEXTE + textes + LARGEUR_CACHET < plis[1]:
            dessiner_cachet(
                painter,
                QPointF(plis[1] - 50, zone.center().y() + 2),
                rayon=25,
                angle=-12,
                couleur=QColor("#FFFFFF"),
                alpha=70,
            )

        # -- Carte, découpée comme le billet -------------------------------------
        if self._carte is None or self._carte.deviceIndependentSize() != carte.size():
            self._carte = self._peindre_carte(carte)
        painter.save()
        painter.setClipPath(decouper_billet(zone, plis))
        painter.drawPixmap(carte.topLeft(), self._carte)
        painter.restore()

        dessiner_decoupe(painter, zone, plis, self.couleurs)
        painter.end()
        return image

    def paintEvent(self, event):
        """Dessine le fond, la route parcourue et l'avion."""

        ratio = self.devicePixelRatioF()
        if self._fond is None or self._fond.devicePixelRatio() != ratio:
            self._fond = self._peindre_fond()

        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.drawPixmap(0, 0, self._fond)
        painter.setClipRect(self._zone_carte())

        escales, route = self._tracer_route()
        longueur = route.length()
        encre = QColor(ENCRE_ROUTE)

        # Route prévue, en pointillés pâles
        pale = QColor(encre)
        pale.setAlpha(120)
        trait = QPen(pale, 1.2)
        trait.setDashPattern([1.6, 2.6])
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.setPen(trait)
        painter.drawPath(route)

        # Route parcourue : un seul tiret, long comme la distance volée.
        epaisseur = 1.9
        if self._avancee > 0.002:
            trait = QPen(encre, epaisseur)
            trait.setCapStyle(Qt.PenCapStyle.FlatCap)
            trait.setDashPattern(
                [self._avancee * longueur / epaisseur, 2 * longueur / epaisseur]
            )
            painter.setPen(trait)
            painter.drawPath(route)

        # Escales
        painter.setPen(QPen(encre, 1.6))
        painter.setBrush(QColor("#FFFFFF"))
        for escale in escales:
            painter.drawEllipse(escale, 2.9, 2.9)

        # Avion et son ombre. Les angles de Qt tournent à l'inverse de l'affichage.
        avion = route.pointAtPercent(self._avancee)
        rotation = -route.angleAtPercent(min(self._avancee, 0.999))
        painter.save()
        painter.translate(avion + QPointF(2.5, 4))
        painter.rotate(rotation)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor(20, 30, 70, 70))
        painter.drawPolygon(silhouette_avion(TAILLE_AVION / 2))
        painter.restore()
        _dessiner_avion_ligne(
            painter,
            avion,
            TAILLE_AVION,
            rotation=rotation,
            couleur="#FFFFFF",
            couleur_secondaire="#AEBAD2",
            couleur_moteur="#DDE3EE",
            couleur_livree="#3F5FB0",
        )
