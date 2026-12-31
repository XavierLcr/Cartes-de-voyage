################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_1_Onglets/onglet_info/                                       #
# Onglet d'informations 1 – Bannière                                           #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from PyQt6.QtCore import QEasingCurve, QPointF, QRectF, Qt, QVariantAnimation
from PyQt6.QtGui import (
    QColor,
    QLinearGradient,
    QPainter,
    QPainterPath,
    QPen,
    QPixmap,
    QRadialGradient,
)
from PyQt6.QtWidgets import QLabel, QSizePolicy, QVBoxLayout, QWidget

from _4_Interface._4_1_Onglets.onglet_1.onglet_1_03_bouton import _tracer_carte
from _4_Interface._4_3_Dessins._4_3_4_Transports._4_3_4_2_avion._4_3_4_2_2_avion_ligne import (
    _dessiner_avion_ligne,
)

# 1 -- Constantes --------------------------------------------------------------


HAUTEUR_BANNIERE = 94
RAYON = 14.0

# Fond de la bannière, de gauche à droite
MUR = ("#2A7D99", "#3672B2", "#5A62C6")

# Part de la largeur laissée au texte, à gauche du planisphère.
PART_TEXTE = 0.50

# Escales, dans le repère du planisphère (100 de haut) : position et couleur.
ESCALES = (
    (74, 62, "#FFC94A"),
    (121, 22, "#FF7A6B"),
    (160, 24, "#7FE0C8"),
    (214, 78, "#FFC94A"),
)

# Durée du vol complet, en millisecondes.
DUREE_VOL = 6500


# 2 -- Classe de la bannière ---------------------------------------------------


class BanniereInformations(QWidget):
    """
    Titre de l'application devant un planisphère.

    À chaque affichage, un avion relie les escales puis reste posé à la dernière.
    Le dessin ne dépend pas du thème, comme le bouton de publication des cartes.
    """

    def __init__(self, parent=None):
        super().__init__(parent)

        self.setMinimumHeight(HAUTEUR_BANNIERE)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)

        self._avancee = 1.0
        self._fond = None

        # Textes
        self.titre = QLabel("Mes Voyages")
        self.slogan = QLabel(wordWrap=True)
        self.version = QLabel()
        self.titre.setStyleSheet(
            "background: transparent; color: #FFFFFF; font-size: 27px;"
            "font-weight: 800;"
        )
        self.slogan.setStyleSheet(
            "background: transparent; color: #E9F1FF; font-size: 14px;"
        )
        self.version.setStyleSheet(
            "background: rgba(255, 255, 255, 45); color: #FFFFFF; font-size: 11px;"
            "font-weight: 700; border-radius: 9px; padding: 2px 9px;"
        )

        self.layout_textes = QVBoxLayout(self)
        self.layout_textes.setSpacing(1)
        self.layout_textes.addStretch()
        self.layout_textes.addWidget(self.titre)
        self.layout_textes.addWidget(self.slogan)
        self.layout_textes.addSpacing(4)
        self.layout_textes.addWidget(self.version, alignment=Qt.AlignmentFlag.AlignLeft)
        self.layout_textes.addStretch()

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

    # 2.1 -- Animation ---------------------------------------------------------

    def _avancer(self, avancee: float):
        self._avancee = avancee
        self.update()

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
        self.layout_textes.setContentsMargins(
            22, 6, round(self.width() * (1 - PART_TEXTE)), 6
        )

    # 2.2 -- Dessin ------------------------------------------------------------

    def _placer_carte(self) -> tuple:
        """Échelle et origine du planisphère, calé à droite."""

        largeur_carte = _tracer_carte("Monde")[0]
        echelle = min(
            (self.height() - 14) / 100,
            (self.width() * (1 - PART_TEXTE) - 24) / largeur_carte,
        )
        origine = QPointF(
            self.width() - largeur_carte * echelle - 24,
            (self.height() - 100 * echelle) / 2,
        )
        return echelle, origine

    def _tracer_route(self) -> tuple:
        """Points des escales et route en arcs qui les relie."""

        echelle, origine = self._placer_carte()
        points = [origine + QPointF(x, y) * echelle for x, y, _ in ESCALES]

        route = QPainterPath(points[0])
        for depart, arrivee in zip(points, points[1:]):
            ecart = arrivee - depart
            # Le sommet de l'arc est décalé vers le haut, sans quitter la bannière.
            sommet = (depart + arrivee) / 2 - QPointF(0, 0.22 * abs(ecart.x()))
            sommet.setY(max(sommet.y(), 4.0))
            route.quadTo(sommet, arrivee)

        return points, route

    def _peindre_fond(self) -> QPixmap:
        """Tout ce qui ne bouge pas, peint une seule fois par taille."""

        ratio = self.devicePixelRatioF()
        image = QPixmap(self.size() * ratio)
        image.setDevicePixelRatio(ratio)
        image.fill(Qt.GlobalColor.transparent)

        painter = QPainter(image)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)

        cadre = QRectF(self.rect())
        forme = QPainterPath()
        forme.addRoundedRect(cadre, RAYON, RAYON)
        painter.setClipPath(forme)

        # Ciel, aux couleurs du bouton de publication
        ciel = QLinearGradient(cadre.topLeft(), cadre.bottomRight())
        for k, couleur in enumerate(MUR):
            ciel.setColorAt(k / (len(MUR) - 1), QColor(couleur))
        painter.fillRect(cadre, ciel)

        lueur = QRadialGradient(
            QPointF(cadre.width() * 0.74, cadre.height() * 0.4), cadre.width() * 0.34
        )
        lueur.setColorAt(0.0, QColor(255, 255, 255, 46))
        lueur.setColorAt(1.0, QColor(255, 255, 255, 0))
        painter.fillRect(cadre, lueur)

        echelle, origine = self._placer_carte()
        _, ensemble, _ = _tracer_carte("Monde")

        # Méridiens et parallèles, qui s'effacent derrière le texte
        voile = QLinearGradient(cadre.topLeft(), cadre.topRight())
        voile.setColorAt(0.25, QColor(255, 255, 255, 0))
        voile.setColorAt(0.70, QColor(255, 255, 255, 34))
        painter.setPen(QPen(voile, 0.7))
        pas = 28 * echelle
        x = origine.x() % pas
        while x < cadre.width():
            painter.drawLine(QPointF(x, 0), QPointF(x, cadre.height()))
            x += pas
        y = (origine.y() - 6 * echelle) % pas
        while y < cadre.height():
            painter.drawLine(QPointF(0, y), QPointF(cadre.width(), y))
            y += pas

        # Continents
        painter.save()
        painter.translate(origine)
        painter.scale(echelle, echelle)
        painter.setPen(QPen(QColor(255, 255, 255, 105), 0.8 / echelle))
        painter.setBrush(QColor(255, 255, 255, 62))
        painter.drawPath(ensemble.simplified())
        painter.restore()

        # Route prévue
        _, route = self._tracer_route()
        trait = QPen(QColor(255, 255, 255, 120), 1.5)
        trait.setDashPattern([2.5, 3.0])
        painter.setPen(trait)
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawPath(route)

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

        points, route = self._tracer_route()
        longueur = route.length()

        # Route parcourue : un seul tiret, long comme la distance volée.
        epaisseur = 2.0
        if self._avancee > 0.002:
            trait = QPen(QColor("#FFFFFF"), epaisseur)
            trait.setCapStyle(Qt.PenCapStyle.FlatCap)
            trait.setDashPattern(
                [self._avancee * longueur / epaisseur, 2 * longueur / epaisseur]
            )
            painter.setPen(trait)
            painter.drawPath(route)

        # Escales
        for point, (_, _, couleur) in zip(points, ESCALES):
            painter.setPen(QPen(QColor("#FFFFFF"), 1.6))
            painter.setBrush(QColor(couleur))
            painter.drawEllipse(point, 4.6, 4.6)

        # Les angles de Qt tournent à l'inverse du sens d'affichage.
        _dessiner_avion_ligne(
            painter,
            route.pointAtPercent(self._avancee),
            30.0,
            rotation=-route.angleAtPercent(min(self._avancee, 0.999)),
        )
