################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_3_Dessins/_4_3_2_Mer                                         #
# 4.3.2.5 – Tortue de mer                                                      #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


import math

from PyQt6.QtCore import QPointF, Qt
from PyQt6.QtGui import QColor, QPainter, QPainterPath

from _0_Utilitaires._0_02_couleurs import avec_alpha, degrade_haut_bas, melanger
from _4_Interface._4_3_Dessins._4_3_0_outils import (
    courbe,
    crayon,
    dessiner_oeil,
    nageoire,
    preparer,
)


# 1 -- Palette natatoire -------------------------------------------------------


def _dessiner_patte(
    painter: QPainter,
    x: float,
    y: float,
    longueur: float,
    angle: float,
    peau: QColor,
    contour: QColor,
) -> None:
    """Dessine une patte en forme de pale, avec ses écailles."""

    painter.save()
    painter.translate(x, y)
    painter.rotate(angle)
    painter.scale(longueur, longueur)

    patte = courbe(
        [
            (-0.06, -0.10),
            (0.25, -0.20),
            (0.62, -0.17),
            (1.00, 0.05),
            (0.66, 0.10),
            (0.30, 0.13),
            (-0.06, 0.12),
        ],
        fermee=True,
    )
    painter.setPen(crayon(contour, 0.017 / longueur))
    painter.setBrush(peau)
    painter.drawPath(patte)

    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(avec_alpha(contour, 105))
    for i, (px, py) in enumerate(
        ((0.16, -0.06), (0.36, -0.08), (0.56, -0.06), (0.30, 0.03), (0.52, 0.03))
    ):
        r = 0.060 - 0.004 * i
        painter.drawEllipse(QPointF(px, py), r * 1.25, r)

    painter.restore()


# 2 -- Fonction de création de la tortue de mer --------------------------------


def _dessiner_tortue(
    painter: QPainter,
    centre: QPointF,
    taille: float,
    sens: float,
    couleur: QColor | None = None,
    phase: float = 0.0,
    **kwargs,
) -> None:
    """Dessine une tortue de mer de profil, dont les pattes battent l'eau."""

    teinte = QColor(couleur) if couleur else QColor("#6E9455")
    carapace = melanger(teinte, "#7A4A22", 0.45)
    peau = melanger(teinte, "#E9EFC2", 0.35)
    contour = melanger(teinte, "#1E2416", 0.62)
    trait = crayon(contour, 0.018)
    battement = math.sin(phase)

    preparer(painter, centre, taille, sens)
    painter.translate(-0.03, 0.02)

    # Pattes du fond, plus sombres
    peau_loin = melanger(peau, contour, 0.30)
    _dessiner_patte(painter, 0.17, 0.0, 0.31, 100 + 34 * battement, peau_loin, contour)
    _dessiner_patte(
        painter, -0.21, 0.03, 0.17, 150 - 14 * battement, peau_loin, contour
    )

    # Queue, cou et tête
    painter.setPen(trait)
    painter.setBrush(peau)
    painter.drawPath(
        nageoire(
            (-0.28, 0.0),
            ((-0.33, 0.01), (-0.37, 0.045)),
            ((-0.32, 0.05), (-0.27, 0.045)),
        )
    )
    tete = courbe(
        [
            (0.13, -0.045),
            (0.24, -0.075),
            (0.33, -0.135),
            (0.43, -0.120),
            (0.482, -0.050),
            (0.42, -0.015),
            (0.32, 0.0),
            (0.22, 0.035),
            (0.13, 0.050),
        ],
        fermee=True,
    )
    painter.setBrush(
        degrade_haut_bas(
            -0.14, 0.05, (0.0, melanger(peau, "#FFFFFF", 0.30)), (1.0, peau)
        )
    )
    painter.drawPath(tete)
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(avec_alpha(contour, 95))
    for x, y, r in (
        (0.345, -0.108, 0.018),
        (0.300, -0.068, 0.016),
        (0.330, -0.036, 0.015),
        (0.245, -0.030, 0.018),
        (0.215, 0.010, 0.015),
    ):
        painter.drawEllipse(QPointF(x, y), r * 1.2, r)
    painter.setPen(crayon(contour, 0.013))
    painter.setBrush(Qt.BrushStyle.NoBrush)
    bouche = QPainterPath(QPointF(0.468, -0.042))
    bouche.quadTo(0.430, -0.032, 0.395, -0.042)
    painter.drawPath(bouche)
    dessiner_oeil(painter, 0.405, -0.078, 0.027)

    # Plastron clair, sous la carapace
    painter.setPen(trait)
    painter.setBrush(melanger(peau, "#FFF6D8", 0.55))
    painter.drawPath(
        nageoire(
            (0.19, 0.025),
            ((0.10, 0.125), (-0.05, 0.110)),
            ((-0.22, 0.10), (-0.29, 0.03)),
        )
    )

    # Carapace
    dome = courbe(
        [
            (0.215, 0.030),
            (0.175, -0.075),
            (0.060, -0.165),
            (-0.075, -0.180),
            (-0.215, -0.105),
            (-0.320, 0.035),
            (-0.180, 0.066),
            (0.020, 0.075),
        ],
        fermee=True,
    )
    painter.setBrush(
        degrade_haut_bas(
            -0.18,
            0.075,
            (0.0, melanger(carapace, "#FFE9B0", 0.42)),
            (0.55, carapace),
            (1.0, melanger(carapace, "#24190C", 0.35)),
        )
    )
    painter.drawPath(dome)

    # Écailles : une rangée haute, une rangée basse et la bordure
    painter.save()
    painter.setClipPath(dome, Qt.ClipOperation.IntersectClip)
    painter.setBrush(Qt.BrushStyle.NoBrush)
    painter.setPen(crayon(melanger(carapace, "#FFEFC4", 0.58), 0.014))
    painter.drawPath(
        courbe([(0.20, 0.02), (0.10, 0.026), (-0.08, 0.030), (-0.30, 0.012)])
    )
    ligne = [
        (0.19, -0.045),
        (0.115, -0.060),
        (0.065, -0.105),
        (-0.025, -0.085),
        (-0.085, -0.118),
        (-0.165, -0.070),
        (-0.235, -0.070),
    ]
    for (x0, y0), (x1, y1) in zip(ligne, ligne[1:]):
        painter.drawLine(QPointF(x0, y0), QPointF(x1, y1))
    for x, y in (ligne[1], ligne[3], ligne[5]):
        painter.drawLine(QPointF(x, y), QPointF(x - 0.012, 0.028))
    for x, y in (ligne[2], ligne[4]):
        painter.drawLine(QPointF(x, y), QPointF(x + 0.008, -0.20))
    for x in (0.13, 0.05, -0.03, -0.11, -0.19):
        painter.drawLine(QPointF(x, 0.028), QPointF(x - 0.012, 0.085))
    painter.restore()

    # Pattes de devant, au premier plan
    _dessiner_patte(painter, -0.24, 0.05, 0.19, 146 + 14 * battement, peau, contour)
    _dessiner_patte(painter, 0.115, 0.045, 0.37, 112 + 36 * battement, peau, contour)

    painter.restore()
