################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_3_Dessins/_4_3_2_Mer                                         #
# 4.3.2.12 – Seau de plage                                                     #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


import math

from PyQt6.QtCore import QPointF, Qt
from PyQt6.QtGui import QColor, QLinearGradient, QPainter, QPainterPath

from _0_Utilitaires._0_02_couleurs import melanger
from _4_Interface._4_3_Dessins._4_3_0_outils import crayon, nageoire, preparer


# 1 -- Fonction de création du seau --------------------------------------------


def _dessiner_seau(
    painter: QPainter,
    bec: QPointF,
    taille: float,
    rotation: float = 0.0,
    couleur: QColor | str = "#E2483D",
    couleur_sable: QColor | str = "#E2C47D",
) -> None:
    """
    Dessine un seau d'enfant rempli de sable, de hauteur ``taille``.

    bec : point du bord par lequel le sable s'écoule (le bord droit). C'est
    autour de lui que le seau bascule, pour que le filet de sable ne bouge pas.
    rotation : 0 quand il est droit, 90 quand il est couché sur la droite.
    """

    couleur = QColor(couleur)
    contour = melanger(couleur, "#3A0F14", 0.55)
    sable = QColor(couleur_sable)

    preparer(painter, bec, taille)
    painter.rotate(rotation)
    # Le repère du dessin est centré sur le seau : on ramène le bec à l'origine
    painter.translate(-0.50, 0.42)

    # Anse, qui pend du côté du sol
    painter.setBrush(Qt.BrushStyle.NoBrush)
    painter.setPen(crayon("#8A94A3", 0.045))
    anse = QPainterPath(QPointF(-0.44, -0.36))
    creux = 0.16 + 0.32 * math.cos(math.radians(rotation))
    anse.cubicTo(-0.40, -0.40 - creux, 0.40, -0.40 - creux, 0.44, -0.36)
    painter.drawPath(anse)

    # Intérieur et sable, visibles par l'ouverture
    painter.setPen(crayon(contour, 0.030))
    painter.setBrush(melanger(couleur, "#3A0F14", 0.40))
    painter.drawEllipse(QPointF(0, -0.42), 0.50, 0.105)
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(sable)
    painter.drawEllipse(QPointF(0.02, -0.405), 0.435, 0.075)
    painter.setBrush(melanger(sable, "#FFFFFF", 0.35))
    painter.drawEllipse(QPointF(-0.06, -0.420), 0.250, 0.036)

    # Cuve évasée
    cuve = QPainterPath(QPointF(-0.50, -0.42))
    cuve.quadTo(0.0, -0.215, 0.50, -0.42)
    cuve.lineTo(0.355, 0.40)
    cuve.quadTo(0.0, 0.52, -0.355, 0.40)
    cuve.closeSubpath()
    volume = QLinearGradient(-0.50, 0, 0.50, 0)
    volume.setColorAt(0.0, melanger(couleur, "#FFFFFF", 0.10))
    volume.setColorAt(0.26, melanger(couleur, "#FFFFFF", 0.38))
    volume.setColorAt(0.60, couleur)
    volume.setColorAt(1.0, melanger(couleur, "#3A0F14", 0.38))
    painter.setPen(crayon(contour, 0.032))
    painter.setBrush(volume)
    painter.drawPath(cuve)

    # Bandeau du bord
    bandeau = QPainterPath(QPointF(-0.50, -0.42))
    bandeau.quadTo(0.0, -0.215, 0.50, -0.42)
    bandeau.lineTo(0.482, -0.315)
    bandeau.quadTo(0.0, -0.110, -0.482, -0.315)
    bandeau.closeSubpath()
    painter.setPen(crayon(contour, 0.022))
    painter.setBrush(QColor("#FFF6E4"))
    painter.drawPath(bandeau)

    # Étoile moulée dans le plastique
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(QColor("#FFD35A"))
    points = []
    for i in range(10):
        angle = -math.pi / 2 + i * math.pi / 5
        rayon = 0.175 if i % 2 == 0 else 0.080
        points.append((rayon * math.cos(angle), 0.125 + rayon * math.sin(angle)))
    painter.drawPath(nageoire(points[0], *((point, point) for point in points[1:])))

    painter.restore()
