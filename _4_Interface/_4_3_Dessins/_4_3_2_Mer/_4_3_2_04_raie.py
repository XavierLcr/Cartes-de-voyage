################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_3_Dessins/_4_3_2_Mer                                         #
# 4.3.2.4 – Raie aigle                                                         #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


import math

from PyQt6.QtCore import QPointF, Qt
from PyQt6.QtGui import QColor, QPainter, QPainterPath

from _0_Utilitaires._0_02_couleurs import degrade_haut_bas, melanger
from _4_Interface._4_3_Dessins._4_3_0_outils import (
    crayon,
    dessiner_oeil,
    nageoire,
    preparer,
    ruban,
)


# 1 -- Fonction de création de la raie -----------------------------------------


def _dessiner_raie(
    painter: QPainter,
    centre: QPointF,
    taille: float,
    sens: float,
    couleur: QColor | None = None,
    phase: float = 0.0,
    **kwargs,
) -> None:
    """
    Dessine une raie aigle vue de trois quarts, qui vole dans l'eau.

    Les deux ailes battent ensemble : celle du fond s'étire vers le haut quand
    celle de devant se replie, et inversement.
    """

    teinte = QColor(couleur) if couleur else QColor("#3F6F9F")
    contour = melanger(teinte, "#101B33", 0.55)
    trait = crayon(contour, 0.018)

    # Hauteur du bout des ailes ; la pointe suit avec un léger retard
    leve = 0.13 * math.sin(phase)
    pointe = 0.05 * math.sin(phase - 0.9)
    y_loin = -0.215 - leve - pointe
    y_proche = 0.235 - leve - pointe

    preparer(painter, centre, taille, sens)
    painter.translate(0.12, 0)

    # Queue en fouet
    points = [
        (-0.20 - 0.47 * t, 0.010 + 0.035 * t * math.sin(phase * 1.0 - 3.2 * t))
        for t in (i / 8 for i in range(9))
    ]
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(contour)
    painter.drawPath(ruban(points, [0.030 * (1 - i / 8) + 0.006 for i in range(9)]))
    painter.setPen(trait)
    painter.setBrush(teinte)
    painter.drawPath(
        nageoire(
            (-0.19, -0.01),
            ((-0.25, -0.03), (-0.285, -0.060)),
            ((-0.265, -0.01), (-0.25, 0.012)),
        )
    )

    # Aile du fond
    aile = nageoire(
        (0.17, -0.030),
        ((0.12, y_loin * 0.62), (-0.075, y_loin)),
        ((-0.060, y_loin * 0.40), (-0.185, -0.015)),
    )
    painter.setBrush(
        degrade_haut_bas(
            min(y_loin, -0.05),
            0.0,
            (0.0, melanger(teinte, "#FFFFFF", 0.22)),
            (1.0, melanger(teinte, "#101B33", 0.18)),
        )
    )
    painter.drawPath(aile)

    # Aile de devant et corps, d'un seul tenant
    dos = QPainterPath(QPointF(0.295, 0.020))
    dos.cubicTo(0.27, -0.055, 0.17, -0.075, 0.06, -0.070)
    dos.cubicTo(-0.04, -0.066, -0.13, -0.035, -0.215, 0.006)
    dos.quadTo(-0.10, max(0.05, y_proche * 0.45), -0.070, y_proche)
    dos.quadTo(0.135, y_proche * 0.66 + 0.01, 0.185, 0.070)
    dos.quadTo(0.265, 0.072, 0.295, 0.020)
    dos.closeSubpath()

    painter.setBrush(
        degrade_haut_bas(
            -0.08,
            max(0.10, y_proche),
            (0.0, melanger(teinte, "#FFFFFF", 0.38)),
            (0.35, teinte),
            (1.0, melanger(teinte, "#101B33", 0.30)),
        )
    )
    painter.drawPath(dos)

    # Taches claires du dos et de l'aile, posées dans la perspective
    painter.save()
    painter.setClipPath(dos, Qt.ClipOperation.IntersectClip)
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(QColor(255, 255, 255, 205))
    for x, v, r in (
        (0.130, -0.04, 0.015),
        (0.050, -0.09, 0.017),
        (-0.040, -0.06, 0.015),
        (-0.115, 0.02, 0.013),
        (0.100, 0.18, 0.017),
        (0.005, 0.12, 0.019),
        (-0.070, 0.28, 0.014),
        (0.065, 0.44, 0.016),
        (-0.020, 0.50, 0.016),
        (0.010, 0.76, 0.013),
    ):
        painter.drawEllipse(QPointF(x, v * max(0.12, y_proche)), r, r * 0.8)
    painter.restore()

    # Museau clair, bouche et œil
    painter.setPen(crayon(contour, 0.013))
    painter.setBrush(Qt.BrushStyle.NoBrush)
    bouche = QPainterPath(QPointF(0.283, 0.042))
    bouche.quadTo(0.255, 0.058, 0.225, 0.052)
    painter.drawPath(bouche)
    dessiner_oeil(painter, 0.215, -0.012, 0.028)

    painter.restore()
