################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_3_Dessins/_4_3_2_Mer                                         #
# 4.3.2.11 – Script de création d'une mouette en vol                           #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


import math

from PyQt6.QtCore import QPointF, Qt
from PyQt6.QtGui import QColor, QPainter, QPainterPath

from _4_Interface._4_3_Dessins._4_3_2_Mer._4_3_2_00_outils import (
    courbe,
    crayon,
    degrade_haut_bas,
    melanger,
    nageoire,
    preparer,
)

BLANC = "#FFFFFF"
GRIS = "#A9B7C6"
NOIR = "#272C38"
CONTOUR = "#66758A"


# 1 -- Aile --------------------------------------------------------------------


def _dessiner_aile(painter: QPainter, leve: float, pointe: float, proche: bool) -> None:
    """
    Dessine une aile en deux parties, articulée au poignet.

    leve, pointe : hauteur du poignet, puis du bout de l'aile par rapport au
    poignet. L'aile proche s'ouvre vers nous, l'autre vers le fond.
    """

    recul = 0.170 if proche else -0.110
    x = 0.0 if proche else 0.045

    # Points d'articulation : épaule, poignet et bout de l'aile
    y_poignet = recul - 0.25 * leve
    y_bout = y_poignet + recul * 0.55 - 0.26 * pointe
    epaule = (0.120 + x, -0.040)
    poignet = (0.125 + x, y_poignet)
    bout = (-0.215 + x, y_bout)

    aile = QPainterPath(QPointF(*epaule))
    aile.quadTo(0.165 + x, y_poignet * 0.55 - 0.02, *poignet)
    aile.quadTo(0.030 + x, y_poignet + (y_bout - y_poignet) * 0.75, *bout)
    aile.quadTo(
        -0.065 + x,
        y_poignet + (y_bout - y_poignet) * 0.38,
        -0.080 + x,
        y_poignet * 0.62 + 0.010,
    )
    aile.quadTo(-0.105 + x, y_poignet * 0.25, -0.135 + x, -0.020)
    aile.closeSubpath()

    gris = QColor(GRIS) if proche else melanger(GRIS, "#5C6B80", 0.35)
    haut, bas = sorted((y_bout, -0.03))
    painter.setPen(crayon(CONTOUR, 0.012))
    painter.setBrush(
        degrade_haut_bas(
            haut,
            max(bas, haut + 0.05),
            (0.0, melanger(gris, BLANC, 0.30)),
            (1.0, gris),
        )
    )
    painter.drawPath(aile)

    painter.save()
    painter.setClipPath(aile, Qt.ClipOperation.IntersectClip)

    # Liseré blanc à l'arrière des plumes
    painter.setBrush(Qt.BrushStyle.NoBrush)
    painter.setPen(crayon(BLANC, 0.034))
    lisere = QPainterPath(QPointF(*bout))
    lisere.quadTo(
        -0.065 + x,
        y_poignet + (y_bout - y_poignet) * 0.38,
        -0.080 + x,
        y_poignet * 0.62 + 0.010,
    )
    lisere.quadTo(-0.105 + x, y_poignet * 0.25, -0.135 + x, -0.020)
    painter.drawPath(lisere)

    # Bout noir, avec sa perle blanche
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(QColor(NOIR))
    painter.drawEllipse(QPointF(*bout), 0.135, 0.100)
    painter.setBrush(QColor(BLANC))
    painter.drawEllipse(QPointF(bout[0] + 0.050, bout[1] * 0.96), 0.017, 0.014)
    painter.restore()


# 2 -- Fonction de création de la mouette --------------------------------------


def _dessiner_mouette(
    painter: QPainter,
    centre: QPointF,
    taille: float,
    rotation: float = 0.0,
    phase: float = 0.0,
    amplitude: float = 1.0,
    inverse: bool = False,
) -> None:
    """
    Dessine une mouette en vol, de longueur ``taille``.

    phase : avancée du battement d'ailes, en radians.
    amplitude : 1 quand elle bat des ailes, 0 quand elle plane.
    rotation : inclinaison en degrés, positive quand elle pique du bec.
    inverse : vole vers la gauche.
    """

    # En vol plané, les ailes restent un peu relevées ; le bout suit le poignet
    leve = 0.30 * (1 - amplitude) + amplitude * (0.22 + 0.80 * math.sin(phase))
    pointe = 0.10 * (1 - amplitude) + amplitude * (0.15 + 0.85 * math.sin(phase - 0.45))

    preparer(painter, centre, taille, -1.0 if inverse else 1.0)
    painter.rotate(rotation)
    # Le corps descend quand les ailes montent
    painter.translate(0, 0.025 * amplitude * math.sin(phase))

    _dessiner_aile(painter, leve, pointe, proche=False)

    # Corps, tête et queue en éventail, d'un seul tenant
    queue = nageoire(
        (-0.14, -0.050),
        ((-0.28, -0.042), (-0.425, -0.062)),
        ((-0.445, -0.020), (-0.420, 0.022)),
        ((-0.27, 0.016), (-0.12, 0.048)),
    )
    corps = courbe(
        [
            (0.395, -0.055),
            (0.350, -0.108),
            (0.275, -0.112),
            (0.205, -0.072),
            (0.060, -0.075),
            (-0.120, -0.060),
            (-0.270, -0.020),
            (-0.180, 0.035),
            (-0.020, 0.080),
            (0.150, 0.075),
            (0.280, 0.025),
            (0.360, -0.020),
        ],
        fermee=True,
    )

    # Le trait d'abord, le blanc par-dessus : seul le tour des deux se voit
    painter.setBrush(Qt.BrushStyle.NoBrush)
    painter.setPen(crayon(CONTOUR, 0.024))
    painter.drawPath(queue)
    painter.drawPath(corps)
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(
        degrade_haut_bas(-0.11, 0.09, (0.0, BLANC), (0.55, "#F7F9FB"), (1.0, "#C6D1DC"))
    )
    painter.drawPath(queue)
    painter.drawPath(corps)
    painter.setPen(crayon("#C3CDD8", 0.010))
    for y in (-0.030, 0.002):
        painter.drawLine(QPointF(-0.300, y * 0.7 - 0.006), QPointF(-0.410, y - 0.006))

    # Bec jaune à tache rouge, puis œil
    painter.setPen(crayon("#B9761A", 0.009))
    painter.setBrush(QColor("#F6B52E"))
    painter.drawPath(
        nageoire(
            (0.382, -0.080),
            ((0.450, -0.078), (0.500, -0.040)),
            ((0.440, -0.036), (0.378, -0.040)),
        )
    )
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(QColor("#D8432F"))
    painter.drawEllipse(QPointF(0.455, -0.045), 0.012, 0.009)
    painter.setBrush(QColor("#1B2130"))
    painter.drawEllipse(QPointF(0.330, -0.072), 0.018, 0.018)
    painter.setBrush(QColor(BLANC))
    painter.drawEllipse(QPointF(0.336, -0.078), 0.006, 0.006)

    # Pattes repliées
    painter.setPen(crayon("#E08A2A", 0.014))
    painter.drawLine(QPointF(-0.120, 0.058), QPointF(-0.235, 0.040))

    _dessiner_aile(painter, leve, pointe, proche=True)

    painter.restore()
