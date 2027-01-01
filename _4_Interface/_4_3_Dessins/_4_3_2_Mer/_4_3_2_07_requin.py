################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_3_Dessins/_4_3_2_Mer                                         #
# 4.3.2.7 – Requin                                                             #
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


# 1 -- Fonction de création du requin ------------------------------------------


def _dessiner_requin(
    painter: QPainter,
    centre: QPointF,
    taille: float,
    sens: float,
    couleur: QColor | None = None,
    phase: float = 0.0,
    **kwargs,
) -> None:
    """Dessine un requin de profil : dos sombre, ventre blanc et grand sourire."""

    teinte = QColor(couleur) if couleur else QColor("#6C8AA6")
    contour = melanger(teinte, "#142032", 0.60)
    trait = crayon(contour, 0.013)
    battement = math.sin(phase)

    preparer(painter, centre, taille, sens)
    painter.translate(0.02, 0.03)

    dos = degrade_haut_bas(
        -0.27,
        0.12,
        (0.0, melanger(teinte, "#142032", 0.12)),
        (0.45, melanger(teinte, "#FFFFFF", 0.14)),
        (1.0, melanger(teinte, "#142032", 0.10)),
    )

    # Nageoires du côté caché
    painter.setPen(trait)
    painter.setBrush(melanger(teinte, "#142032", 0.32))
    painter.drawPath(
        nageoire(
            (0.21, 0.055), ((0.19, 0.12), (0.12, 0.175)), ((0.12, 0.11), (0.13, 0.07))
        )
    )

    # Queue : le lobe du haut est le plus long
    painter.save()
    painter.translate(-0.37, 0)
    painter.scale(0.84 + 0.16 * battement, 1)
    painter.translate(0.37, 0)
    painter.setBrush(dos)
    painter.drawPath(
        nageoire(
            (-0.345, -0.034),
            ((-0.435, -0.080), (-0.530, -0.255)),
            ((-0.500, -0.090), (-0.440, 0.000)),
            ((-0.465, 0.060), (-0.500, 0.130)),
            ((-0.410, 0.075), (-0.345, 0.022)),
        )
    )
    painter.restore()

    # Ailerons du dos et du ventre
    painter.setBrush(dos)
    painter.drawPath(
        nageoire(
            (0.115, -0.105),
            ((0.045, -0.225), (-0.065, -0.275)),
            ((-0.045, -0.175), (-0.075, -0.090)),
        )
    )
    painter.drawPath(
        nageoire(
            (-0.225, -0.055),
            ((-0.265, -0.100), (-0.305, -0.105)),
            ((-0.295, -0.070), (-0.295, -0.040)),
        )
    )
    painter.drawPath(
        nageoire(
            (-0.150, 0.050),
            ((-0.195, 0.105), (-0.245, 0.115)),
            ((-0.230, 0.070), (-0.235, 0.035)),
        )
    )

    # Corps fuselé
    corps = courbe(
        [
            (0.490, -0.018),
            (0.430, -0.058),
            (0.300, -0.102),
            (0.110, -0.122),
            (-0.110, -0.098),
            (-0.300, -0.045),
            (-0.400, -0.018),
            (-0.400, 0.012),
            (-0.260, 0.040),
            (-0.050, 0.086),
            (0.150, 0.102),
            (0.310, 0.082),
            (0.430, 0.040),
        ],
        fermee=True,
    )
    painter.save()
    painter.setClipPath(corps, Qt.ClipOperation.IntersectClip)
    painter.fillPath(
        corps,
        degrade_haut_bas(
            -0.125,
            0.05,
            (0.0, melanger(teinte, "#FFFFFF", 0.34)),
            (0.35, teinte),
            (1.0, melanger(teinte, "#142032", 0.10)),
        ),
    )
    ventre = courbe(
        [
            (0.55, 0.000),
            (0.40, 0.022),
            (0.26, 0.014),
            (0.12, 0.034),
            (-0.10, 0.030),
            (-0.42, 0.004),
        ]
    )
    ventre.lineTo(-0.42, 0.30)
    ventre.lineTo(0.55, 0.30)
    ventre.closeSubpath()
    painter.fillPath(
        ventre, degrade_haut_bas(0.0, 0.11, (0.0, "#FFFFFF"), (1.0, "#C9D6E0"))
    )

    # Bouche ouverte en sourire, et ses dents
    bouche = nageoire(
        (0.425, 0.032),
        ((0.365, 0.046), (0.290, 0.030)),
        ((0.345, 0.086), (0.425, 0.032)),
    )
    painter.fillPath(bouche, QColor("#7A2E3A"))
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(QColor("#FFFFFF"))
    for i in range(6):
        x = 0.305 + i * 0.019
        dent = QPainterPath(QPointF(x, 0.034))
        dent.lineTo(x + 0.018, 0.035)
        dent.lineTo(x + 0.009, 0.053)
        painter.drawPath(dent)
    painter.setPen(crayon(contour, 0.010))
    painter.setBrush(Qt.BrushStyle.NoBrush)
    painter.drawPath(bouche)
    painter.restore()

    painter.setPen(trait)
    painter.setBrush(Qt.BrushStyle.NoBrush)
    painter.drawPath(corps)

    # Ouïes
    painter.setPen(crayon(avec_alpha(contour, 170), 0.011))
    for i in range(4):
        x = 0.225 - i * 0.026
        fente = QPainterPath(QPointF(x + 0.006, -0.048))
        fente.quadTo(x - 0.014, -0.010, x + 0.002, 0.026)
        painter.drawPath(fente)

    # Œil, narine et arcade
    dessiner_oeil(painter, 0.345, -0.030, 0.021, regard=0.15)
    painter.setPen(crayon(contour, 0.013))
    painter.drawLine(QPointF(0.318, -0.060), QPointF(0.372, -0.050))
    painter.setPen(crayon(avec_alpha(contour, 180), 0.010))
    painter.drawLine(QPointF(0.440, -0.016), QPointF(0.448, -0.010))

    # Nageoire pectorale, au premier plan
    painter.save()
    painter.translate(0.135, 0.055)
    painter.rotate(5 * math.sin(phase + 0.8))
    painter.setPen(trait)
    painter.setBrush(
        degrade_haut_bas(
            0.0,
            0.20,
            (0.0, teinte),
            (1.0, melanger(teinte, "#142032", 0.30)),
        )
    )
    painter.drawPath(
        nageoire(
            (0.025, 0.0),
            ((-0.030, 0.125), (-0.150, 0.195)),
            ((-0.115, 0.085), (-0.100, 0.010)),
            ((-0.030, 0.015), (0.025, 0.0)),
        )
    )
    painter.restore()

    painter.restore()
