################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_3_Dessins/_4_3_2_Mer                                         #
# 4.3.2.10 – Poulpe                                                            #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


import math

from PyQt6.QtCore import QPointF, Qt
from PyQt6.QtGui import QColor, QPainter, QPainterPath, QRadialGradient

from _0_Utilitaires._0_02_couleurs import avec_alpha, melanger
from _4_Interface._4_3_Dessins._4_3_0_outils import (
    courbe,
    crayon,
    dessiner_oeil,
    preparer,
    ruban,
)

# Écartement des bras, de part et d'autre du corps : d'abord ceux du fond
BRAS_FOND = (-0.80, -0.30, 0.30, 0.80)
BRAS_DEVANT = (-1.0, -0.52, 0.52, 1.0, -0.12, 0.14)


# 1 -- Bras --------------------------------------------------------------------


def _points_bras(cote: float, phase: float, longueur: float) -> list:
    """Ligne centrale d'un bras, enroulé au bout. cote : -1 à gauche, 1 à droite."""

    ouverture = 0.88 + 0.16 * math.sin(phase)
    x, y = cote * 0.115, 0.010
    angle = math.radians(90 - 46 * cote * ouverture)
    points = [(x, y)]

    n = 13
    for i in range(n):
        t = (i + 1) / n
        # Le bras retombe, ondule, puis s'enroule vers l'extérieur
        angle += math.radians(5.5 * cote * (1 - t))
        angle += math.radians(9.0) * math.cos(phase + 5.0 * t + 2.1 * cote) * t
        angle -= math.radians(30 * (1 if cote > 0 else -1)) * max(0.0, t - 0.55) * 2.0
        x += math.cos(angle) * longueur / n
        y += math.sin(angle) * longueur / n
        points.append((x, y))

    return points


def _dessiner_bras(
    painter: QPainter,
    cote: float,
    phase: float,
    teinte: QColor,
    contour: QColor,
    longueur: float,
    ventouses: bool,
) -> None:
    """Dessine un bras effilé, avec ou sans ses ventouses."""

    points = _points_bras(cote, phase, longueur)
    n = len(points) - 1
    largeurs = [0.078 * (1 - i / n) ** 0.85 + 0.011 for i in range(n + 1)]

    painter.setPen(crayon(contour, 0.015))
    painter.setBrush(teinte)
    painter.drawPath(ruban(points, largeurs))

    if ventouses:
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor(255, 240, 232, 200))
        for i in range(2, n - 1):
            (x0, y0), (x1, y1) = points[i], points[i + 1]
            norme = math.hypot(x1 - x0, y1 - y0) or 1.0
            cran = largeurs[i] * 0.24 * (1 if cote > 0 else -1)
            centre = QPointF(
                x0 - (y1 - y0) / norme * cran, y0 + (x1 - x0) / norme * cran
            )
            painter.drawEllipse(centre, largeurs[i] * 0.17, largeurs[i] * 0.17)


# 2 -- Nuage d'encre -----------------------------------------------------------


def _dessiner_encre(painter: QPainter, intensite: float) -> None:
    """Dessine le nuage d'encre laissé derrière le poulpe, qui se disperse."""

    etendue = 1.0 - intensite
    painter.setPen(Qt.PenStyle.NoPen)

    for x, y, r in (
        (-0.20, 0.24, 0.10),
        (-0.29, 0.17, 0.12),
        (-0.33, 0.29, 0.12),
        (-0.43, 0.20, 0.14),
        (-0.52, 0.29, 0.11),
    ):
        x *= 1 + 0.45 * etendue
        rayon = r * (0.75 + 0.95 * etendue)
        fondu = QRadialGradient(QPointF(x, y), rayon)
        fondu.setColorAt(0.0, QColor(32, 26, 56, round(190 * intensite)))
        fondu.setColorAt(0.55, QColor(32, 26, 56, round(110 * intensite)))
        fondu.setColorAt(1.0, QColor(32, 26, 56, 0))
        painter.setBrush(fondu)
        painter.drawEllipse(QPointF(x, y), rayon, rayon)


# 3 -- Fonction de création du poulpe ------------------------------------------


def _dessiner_poulpe(
    painter: QPainter,
    centre: QPointF,
    taille: float,
    sens: float,
    couleur: QColor | None = None,
    phase: float = 0.0,
    intensite_encre: float = 0.0,
    **kwargs,
) -> None:
    """
    Dessine un poulpe penché dans le sens de sa nage.

    intensite_encre : 1 quand il vient de cracher son encre, 0 quand elle
    s'est dispersée.
    """

    teinte = QColor(couleur) if couleur else QColor("#D06A78")
    contour = melanger(teinte, "#2A1030", 0.58)

    preparer(painter, centre, taille, sens)

    if intensite_encre > 0:
        _dessiner_encre(painter, intensite_encre)

    painter.translate(0.06, -0.02)
    painter.rotate(20)

    # Le corps se tend quand les bras se referment
    painter.scale(1.0 - 0.025 * math.sin(phase), 1.0 + 0.035 * math.sin(phase))

    for cote in BRAS_FOND:
        _dessiner_bras(
            painter,
            cote,
            phase + 1.4,
            melanger(teinte, contour, 0.34),
            contour,
            longueur=0.40,
            ventouses=False,
        )
    for cote in BRAS_DEVANT:
        _dessiner_bras(
            painter, cote, phase, teinte, contour, longueur=0.46, ventouses=True
        )

    # Tête en forme de poire
    tete = courbe(
        [
            (-0.120, 0.050),
            (-0.150, -0.060),
            (-0.185, -0.200),
            (-0.125, -0.345),
            (0.000, -0.395),
            (0.125, -0.345),
            (0.185, -0.200),
            (0.150, -0.060),
            (0.120, 0.050),
            (0.000, 0.085),
        ],
        fermee=True,
    )
    volume = QRadialGradient(QPointF(-0.05, -0.28), 0.42)
    volume.setColorAt(0.0, melanger(teinte, "#FFFFFF", 0.48))
    volume.setColorAt(0.45, teinte)
    volume.setColorAt(1.0, melanger(teinte, contour, 0.35))
    painter.setPen(crayon(contour, 0.017))
    painter.setBrush(volume)
    painter.drawPath(tete)

    # Taches claires du manteau
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(avec_alpha(melanger(teinte, "#FFFFFF", 0.55), 150))
    for x, y, r in (
        (0.085, -0.285, 0.026),
        (0.035, -0.335, 0.017),
        (0.120, -0.215, 0.018),
        (-0.110, -0.170, 0.016),
    ):
        painter.drawEllipse(QPointF(x, y), r, r * 0.85)

    # Yeux, joues et sourire
    painter.setBrush(QColor(255, 130, 130, 90))
    painter.drawEllipse(QPointF(-0.105, -0.015), 0.026, 0.018)
    painter.drawEllipse(QPointF(0.115, -0.015), 0.026, 0.018)
    dessiner_oeil(painter, -0.062, -0.075, 0.048)
    dessiner_oeil(painter, 0.072, -0.075, 0.048)
    painter.setPen(crayon(contour, 0.015))
    painter.setBrush(Qt.BrushStyle.NoBrush)
    sourire = QPainterPath(QPointF(-0.030, -0.005))
    sourire.quadTo(0.008, 0.028, 0.045, -0.005)
    painter.drawPath(sourire)

    painter.restore()
