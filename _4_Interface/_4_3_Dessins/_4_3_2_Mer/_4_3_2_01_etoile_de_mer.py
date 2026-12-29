################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_3_Dessins/_4_3_2_Mer                                         #
# 4.3.2.1 – Script de création d'une étoile de mer                             #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


import math
import random

from PyQt6.QtCore import QPointF, Qt
from PyQt6.QtGui import QColor, QPainter, QRadialGradient

from _4_Interface._4_3_Dessins._4_3_2_Mer._4_3_2_00_outils import (
    courbe,
    crayon,
    melanger,
    preparer,
    translucide,
)


# 1 -- Fonction de création de l'étoile de mer ---------------------------------


def _dessiner_etoile_mer(
    painter: QPainter,
    centre: QPointF,
    taille: float,
    couleur: QColor | str = "#EE7B4E",
    angle_deg: float = 0.0,
    graine: int | None = 0,
) -> None:
    """
    Dessine une étoile de mer posée sur le sable, d'envergure ``taille``.

    graine : fixe la courbure des bras, propre à chaque étoile.
    """

    rng = random.Random(graine)
    couleur = QColor(couleur)
    contour = melanger(couleur, "#4A1420", 0.55)
    bras = []
    points = []

    # Chaque bras est arrondi au bout et penche un peu d'un côté
    for i in range(5):
        angle = -math.pi / 2 + i * math.tau / 5
        longueur = 0.50 * rng.uniform(0.92, 1.04)
        pli = rng.uniform(-0.17, 0.17)
        bras.append((angle, longueur, pli))

        for ecart, rayon in (
            (-0.34, longueur * 0.62),
            (-0.13, longueur * 0.95),
            (0.13, longueur * 0.95),
            (0.34, longueur * 0.62),
            (math.pi / 5, 0.185),
        ):
            penche = pli * max(0.0, rayon - 0.185) / 0.315
            points.append(
                (
                    rayon * math.cos(angle + ecart + penche),
                    rayon * math.sin(angle + ecart + penche),
                )
            )

    forme = courbe(points, fermee=True)

    # Ombre sur le sable
    preparer(painter, centre + QPointF(taille * 0.025, taille * 0.05), taille)
    painter.rotate(angle_deg)
    painter.fillPath(forme, QColor(70, 40, 20, 70))
    painter.restore()

    preparer(painter, centre, taille)
    painter.rotate(angle_deg)

    volume = QRadialGradient(QPointF(0, 0), 0.52)
    volume.setColorAt(0.0, melanger(couleur, "#FFF0D0", 0.45))
    volume.setColorAt(0.45, couleur)
    volume.setColorAt(1.0, melanger(couleur, "#4A1420", 0.22))
    painter.setPen(crayon(contour, 0.026))
    painter.setBrush(volume)
    painter.drawPath(forme)

    # Granules : une rangée au milieu de chaque bras, et une de chaque côté
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(translucide(melanger(couleur, "#FFFFFF", 0.72), 235))
    for angle, longueur, pli in bras:
        for i in range(6):
            t = 0.10 + 0.78 * i / 5
            rayon = longueur * t
            a = angle + pli * max(0.0, rayon - 0.185) / 0.315
            r = 0.026 * (1.15 - 0.65 * t)
            painter.drawEllipse(QPointF(rayon * math.cos(a), rayon * math.sin(a)), r, r)
            if 1 <= i <= 3:
                for cote in (-1, 1):
                    b = a + cote * (0.38 - 0.24 * t)
                    painter.drawEllipse(
                        QPointF(rayon * math.cos(b), rayon * math.sin(b)),
                        r * 0.62,
                        r * 0.62,
                    )

    painter.restore()
