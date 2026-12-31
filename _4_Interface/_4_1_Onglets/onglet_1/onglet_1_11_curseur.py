################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_1_Onglets/onglet_1/                                          #
# Onglet 1.11 – Curseur de la qualité, et son icône plus ou moins nette        #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from PyQt6.QtCore import QPointF, QRectF, QSize, Qt
from PyQt6.QtGui import QColor, QImage, QPainter, QPainterPath, QPen, QPolygonF
from PyQt6.QtWidgets import QSizePolicy, QSlider

from _4_Interface._4_1_Onglets.onglet_2.onglet_2_dessin import (
    couleurs_pastille,
    melanger,
)

# 1 -- Icône -------------------------------------------------------------------


def _dessiner_paysage(painter: QPainter):
    """Dessine une île au soleil, dans un carré de côté 1."""

    painter.setPen(Qt.PenStyle.NoPen)
    painter.fillRect(QRectF(0, 0, 1, 1), QColor("#A9DFEE"))
    painter.setBrush(QColor("#FFC95C"))
    painter.drawEllipse(QPointF(0.74, 0.27), 0.14, 0.14)
    for couleur, points in (
        ("#8FA6EC", ((0.02, 0.76), (0.34, 0.24), (0.66, 0.76))),
        ("#4FB59B", ((0.36, 0.76), (0.64, 0.42), (0.94, 0.76))),
    ):
        painter.setBrush(QColor(couleur))
        painter.drawPolygon(QPolygonF([QPointF(x, y) for x, y in points]))
    painter.fillRect(QRectF(0, 0.74, 1, 0.26), QColor("#5C8AE0"))


def dessiner_icone_qualite(
    painter: QPainter, centre: QPointF, taille: float, part: float
):
    """
    Montre une photo d'autant plus nette que la qualité est élevée.

    part : qualité, de 0 (de gros pixels) à 1 (une image lisse).
    """

    cote = taille * 0.94
    zone = QRectF(centre.x() - cote / 2, centre.y() - cote / 2, cote, cote)
    cadre = QPainterPath()
    cadre.addRoundedRect(zone, cote * 0.14, cote * 0.14)

    # L'image est dessinée en petit, puis agrandie sans être lissée.
    pixels = round(5 * 24**part)
    image = QImage(pixels, pixels, QImage.Format.Format_RGB32)
    peintre = QPainter(image)
    peintre.setRenderHint(QPainter.RenderHint.Antialiasing)
    peintre.scale(pixels, pixels)
    _dessiner_paysage(peintre)
    peintre.end()

    painter.save()
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
    painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform, part > 0.7)
    painter.setClipPath(cadre, Qt.ClipOperation.IntersectClip)
    painter.drawImage(zone, image)
    painter.restore()
    painter.setBrush(Qt.BrushStyle.NoBrush)
    painter.setPen(QPen(QColor("#FFFFFF"), taille * 0.075))
    painter.drawPath(cadre)
    painter.setPen(QPen(QColor(70, 85, 140, 110), 0.7))
    painter.drawPath(cadre)


# 2 -- Curseur -----------------------------------------------------------------


class CurseurQualite(QSlider):
    """Curseur dont le rail s'épaissit avec la qualité, façon réglette."""

    RAYON = 8.0  # celui du bouton
    EPAISSEURS = (3.0, 10.0)  # du rail, à gauche puis à droite

    def __init__(self, couleurs: dict, parent=None):

        super().__init__(Qt.Orientation.Horizontal, parent)
        self.couleurs = couleurs
        self._au_clavier = False
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)

    def sizeHint(self) -> QSize:

        return QSize(120, 22)

    def minimumSizeHint(self) -> QSize:

        return QSize(60, 22)

    def set_couleurs(self, couleurs: dict):
        """Applique les couleurs renvoyées par ``couleurs_onglet``."""

        self.couleurs = couleurs
        self.update()

    def part(self) -> float:
        """Position du curseur, de 0 à 1."""

        return (self.value() - self.minimum()) / (self.maximum() - self.minimum())

    # 2.1 -- Souris et clavier -------------------------------------------------

    def _suivre(self, x: float):
        """Amène le bouton sous la souris."""

        largeur = self.width() - 2 * self.RAYON - 2
        part = min(1.0, max(0.0, (x - self.RAYON - 1) / largeur))
        self.setValue(round(self.minimum() + part * (self.maximum() - self.minimum())))

    def mousePressEvent(self, event):

        if event.button() == Qt.MouseButton.LeftButton:
            self.setSliderDown(True)
            self._suivre(event.position().x())

    def mouseMoveEvent(self, event):

        if self.isSliderDown():
            self._suivre(event.position().x())

    def mouseReleaseEvent(self, event):

        self.setSliderDown(False)
        self.update()

    def focusInEvent(self, event):
        """Le repère du clavier ne s'affiche pas après un simple clic."""

        self._au_clavier = event.reason() in (
            Qt.FocusReason.TabFocusReason,
            Qt.FocusReason.BacktabFocusReason,
        )
        super().focusInEvent(event)

    # 2.2 -- Dessin ------------------------------------------------------------

    def _tracer_rail(self) -> QPainterPath:
        """Rail aux bouts arrondis, plus épais du côté de la qualité élevée."""

        fin, epais = (e / 2 for e in self.EPAISSEURS)
        gauche, droite = self.RAYON + 1, self.width() - self.RAYON - 1
        y = self.height() / 2

        rail = QPainterPath()
        rail.setFillRule(Qt.FillRule.WindingFill)
        rail.addPolygon(
            QPolygonF(
                [
                    QPointF(gauche, y - fin),
                    QPointF(droite, y - epais),
                    QPointF(droite, y + epais),
                    QPointF(gauche, y + fin),
                ]
            )
        )
        rail.closeSubpath()
        rail.addEllipse(QPointF(gauche, y), fin, fin)
        rail.addEllipse(QPointF(droite, y), epais, epais)
        return rail.simplified()

    def paintEvent(self, event):

        contour, fond, _ = couleurs_pastille(self.couleurs, "qualite")
        y = self.height() / 2
        x = self.RAYON + 1 + self.part() * (self.width() - 2 * self.RAYON - 2)
        rail = self._tracer_rail()
        parcouru = QPainterPath()
        parcouru.addRect(QRectF(0, 0, x, self.height()))

        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        if not self.isEnabled():
            painter.setOpacity(0.45)
        painter.fillPath(rail, melanger(self.couleurs["fond"], fond, 0.42))
        painter.fillPath(rail.intersected(parcouru), contour)

        rayon = self.RAYON + (0.6 if self.underMouse() or self.isSliderDown() else 0)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor(30, 40, 80, 45))
        painter.drawEllipse(QPointF(x, y + 1.2), rayon, rayon)
        painter.setPen(QPen(contour, 2.2))
        painter.setBrush(QColor("#FFFFFF"))
        painter.drawEllipse(QPointF(x, y), rayon - 1, rayon - 1)
        if self.hasFocus() and self._au_clavier:
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.setPen(QPen(self.couleurs["texte"], 1.0, Qt.PenStyle.DotLine))
            painter.drawEllipse(QPointF(x, y), rayon + 1.8, rayon + 1.8)
        painter.end()
