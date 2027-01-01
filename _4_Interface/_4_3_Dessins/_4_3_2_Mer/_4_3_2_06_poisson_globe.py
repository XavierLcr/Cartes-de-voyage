################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_3_Dessins/_4_3_2_Mer                                         #
# 4.3.2.6 – Poisson-globe                                                      #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


import math

from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import QColor, QPainter, QPainterPath

from _0_Utilitaires._0_02_couleurs import avec_alpha, degrade_haut_bas, melanger
from _4_Interface._4_3_Dessins._4_3_0_outils import (
    courbe,
    crayon,
    dessiner_oeil,
    nageoire,
    preparer,
)


# 1 -- Fonction de création du poisson-globe -----------------------------------


def _dessiner_poisson_globe(
    painter: QPainter,
    centre: QPointF,
    taille: float,
    sens: float,
    couleur: QColor | None = None,
    phase: float = 0.0,
    **kwargs,
) -> None:
    """Dessine un poisson-globe tout gonflé, qui avance en frétillant."""

    teinte = QColor(couleur) if couleur else QColor("#E3B14B")
    contour = melanger(teinte, "#33200E", 0.60)
    trait = crayon(contour, 0.018)
    battement = math.sin(phase)

    # Il se gonfle et se dégonfle à peine en nageant
    rx, ry = 0.325 + 0.006 * battement, 0.295 - 0.006 * battement

    preparer(painter, centre, taille, sens)
    painter.translate(0.08, 0)

    # Queue et nageoire du dos
    painter.setPen(trait)
    painter.setBrush(melanger(teinte, "#FFFFFF", 0.12))
    painter.save()
    painter.translate(-0.30, 0.0)
    painter.scale(0.85 + 0.15 * battement, 1)
    painter.drawPath(
        courbe(
            [
                (0.03, -0.045),
                (-0.12, -0.105),
                (-0.185, 0.0),
                (-0.12, 0.105),
                (0.03, 0.045),
            ],
            fermee=True,
        )
    )
    painter.restore()
    painter.drawPath(
        nageoire(
            (-0.13, -0.25),
            ((-0.20, -0.37), (-0.29, -0.31 + 0.01 * battement)),
            ((-0.26, -0.24), (-0.23, -0.18)),
        )
    )

    # Piquants du pourtour
    painter.setPen(crayon(contour, 0.012))
    painter.setBrush(melanger(teinte, "#FFF6DC", 0.45))
    for i in range(22):
        angle = math.tau * (i + 0.5) / 22
        if abs(math.sin(angle)) < 0.22:
            continue  # rien devant la bouche ni sur la queue
        c, s = math.cos(angle), math.sin(angle)
        pied = QPointF(rx * 0.97 * c, ry * 0.97 * s)
        bout = QPointF((rx + 0.075) * c, (ry + 0.075) * s)
        cote = QPointF(-s * 0.020, c * 0.020)
        pic = QPainterPath(pied + cote)
        pic.lineTo(bout)
        pic.lineTo(pied - cote)
        painter.drawPath(pic)

    # Corps rond, ventre blanc
    corps = QPainterPath()
    corps.addEllipse(QPointF(0, 0), rx, ry)
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(
        degrade_haut_bas(
            -ry,
            ry,
            (0.0, melanger(teinte, "#FFFFFF", 0.30)),
            (0.28, teinte),
            (0.52, melanger(teinte, "#FFF8E6", 0.35)),
            (0.68, "#FFF8E8"),
            (1.0, "#E2D3BC"),
        )
    )
    painter.drawPath(corps)

    # Taches du dos et petits piquants du flanc
    painter.save()
    painter.setClipPath(corps, Qt.ClipOperation.IntersectClip)
    painter.setBrush(avec_alpha(melanger(teinte, "#5A3410", 0.55), 190))
    for x, y, r in (
        (-0.20, -0.13, 0.036),
        (-0.10, -0.205, 0.040),
        (0.02, -0.160, 0.030),
        (0.06, -0.255, 0.032),
        (-0.24, -0.02, 0.026),
        (-0.10, -0.085, 0.026),
        (0.17, -0.215, 0.024),
        (-0.17, -0.235, 0.026),
    ):
        painter.drawEllipse(QPointF(x, y), r, r * 0.85)
    painter.setPen(crayon(avec_alpha(contour, 120), 0.012))
    for x, y in (
        (-0.18, 0.13),
        (-0.07, 0.19),
        (0.05, 0.15),
        (0.14, 0.21),
        (-0.02, 0.255),
    ):
        painter.drawLine(QPointF(x, y), QPointF(x - 0.030, y + 0.020))
        painter.drawLine(QPointF(x - 0.030, y + 0.020), QPointF(x - 0.002, y + 0.026))
    painter.restore()

    painter.setBrush(Qt.BrushStyle.NoBrush)
    painter.setPen(trait)
    painter.drawPath(corps)

    # Bec aux deux grosses lèvres, joue et œil
    painter.setBrush(melanger(teinte, "#D9675A", 0.45))
    painter.setPen(crayon(contour, 0.014))
    painter.drawEllipse(QRectF(0.292, 0.000, 0.060, 0.040))
    painter.drawEllipse(QRectF(0.284, 0.034, 0.056, 0.040))
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(QColor(232, 120, 104, 80))
    painter.drawEllipse(QPointF(0.205, 0.075), 0.040, 0.028)
    dessiner_oeil(painter, 0.175, -0.065, 0.075)

    # Nageoire qui bat très vite
    painter.save()
    painter.translate(-0.005, 0.035)
    painter.rotate(18 + 26 * math.sin(phase + 1.2))
    painter.setPen(crayon(contour, 0.016))
    painter.setBrush(melanger(teinte, "#FFFFFF", 0.18))
    painter.drawPath(
        nageoire(
            (0.0, -0.040),
            ((-0.10, -0.095), (-0.165, -0.020)),
            ((-0.13, 0.065), (0.0, 0.040)),
        )
    )
    painter.setPen(crayon(avec_alpha(contour, 110), 0.009))
    for y in (-0.030, 0.0, 0.026):
        painter.drawLine(QPointF(-0.035, y * 0.7), QPointF(-0.125, y))
    painter.restore()

    painter.restore()
