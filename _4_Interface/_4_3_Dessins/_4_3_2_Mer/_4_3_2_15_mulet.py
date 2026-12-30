################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_3_Dessins/_4_3_2_Mer                                         #
# 4.3.2.15 – Mulet : poisson des ports, qui saute hors de l'eau                #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from __future__ import annotations

import math
from collections.abc import Callable

from PyQt6.QtCore import QPointF, Qt
from PyQt6.QtGui import QColor, QPainter, QPainterPath

from _4_Interface._4_3_Dessins._4_3_2_Mer._4_3_2_00_outils import (
    courbe,
    crayon,
    preparer,
)

# Le mulet est décrit dans un repère où sa longueur vaut 1, le museau à droite.
# Demi-hauteur du corps à plusieurs abscisses, du museau à la queue
_PROFIL = (
    (0.500, 0.012),
    (0.440, 0.058),
    (0.320, 0.098),
    (0.140, 0.120),
    (-0.060, 0.104),
    (-0.220, 0.062),
    (-0.350, 0.030),
)


# 1 -- Formes ------------------------------------------------------------------


def _dos(x: float, cambrure: float) -> float:
    """Hauteur du milieu du corps, quand le poisson se cambre."""

    return cambrure * 4 * x * x


def _bande(cambrure: float, haut: float, bas: float) -> QPainterPath:
    """Partie du corps entre deux hauteurs : -1 pour le dos, 1 pour le ventre."""

    points = [(x, _dos(x, cambrure) + haut * demi) for x, demi in _PROFIL]
    points += [(x, _dos(x, cambrure) + bas * demi) for x, demi in reversed(_PROFIL)]
    return courbe(points, fermee=True)


def _nageoires(cambrure: float) -> list[QPainterPath]:
    """Queue fourchue, puis nageoires du dos et du ventre."""

    formes = []
    for points in (
        (
            (-0.33, -0.026),
            (-0.53, -0.150),
            (-0.445, 0.0),
            (-0.53, 0.150),
            (-0.33, 0.026),
        ),
        ((0.150, -0.105), (0.055, -0.205), (0.030, -0.105)),
        ((-0.110, -0.080), (-0.200, -0.150), (-0.215, -0.055)),
        ((0.130, 0.105), (0.040, 0.180), (0.030, 0.105)),
        ((-0.110, 0.080), (-0.200, 0.145), (-0.215, 0.055)),
    ):
        places = [QPointF(x, _dos(x, cambrure) + y) for x, y in points]
        forme = QPainterPath(places[0])
        for place in places[1:]:
            forme.lineTo(place)
        forme.closeSubpath()
        formes.append(forme)
    return formes


# 2 -- Fonctions de dessin du mulet --------------------------------------------


def dessiner_ombre_mulet(
    painter: QPainter, centre: QPointF, taille: float, sens: float, couleur: QColor
) -> None:
    """Dessine la silhouette du mulet, vue à travers l'eau."""

    preparer(painter, centre, taille, sens)
    ombre = _bande(0.0, -1.0, 1.0)
    for forme in _nageoires(0.0):
        ombre = ombre.united(forme)
    # Vue de biais à travers la surface, elle paraît plus plate
    painter.scale(1.0, 0.72)
    painter.fillPath(ombre, couleur)
    painter.restore()


def dessiner_mulet(
    painter: QPainter,
    centre: QPointF,
    taille: float,
    sens: float = 1.0,
    angle: float = 0.0,
    cambrure: float = 0.0,
    eclairer: Callable[[str], QColor] = QColor,
) -> None:
    """
    Dessine un mulet argenté, de profil.

    taille : longueur du poisson ;
    sens : 1 vers la droite, -1 vers la gauche ;
    angle : inclinaison en degrés, positive quand il pique du nez ;
    cambrure : 0 pour un corps droit, 0,1 pour un corps bien arqué.
    """

    preparer(painter, centre, taille, sens)
    painter.rotate(angle)

    painter.setPen(crayon(eclairer("#3C5F7C"), 0.016))
    painter.setBrush(eclairer("#7FA3BC"))
    for forme in _nageoires(cambrure):
        painter.drawPath(forme)

    # Dos bleu, flanc argenté et ventre blanc
    corps = _bande(cambrure, -1.0, 1.0)
    painter.setPen(Qt.PenStyle.NoPen)
    painter.fillPath(corps, eclairer("#4A7698"))
    painter.fillPath(_bande(cambrure, -0.42, 1.0), eclairer("#A9C9DC"))
    painter.fillPath(_bande(cambrure, 0.30, 1.0), eclairer("#F6FAFC"))

    # Rayures du flanc, ouïe et nageoire de côté
    painter.setBrush(Qt.BrushStyle.NoBrush)
    painter.setPen(crayon(eclairer("#7CA5BF"), 0.010))
    for hauteur in (-0.16, 0.08):
        painter.drawPath(
            courbe(
                [
                    (x, _dos(x, cambrure) + hauteur * demi)
                    for x, demi in _PROFIL
                    if x < 0.30
                ]
            )
        )
    painter.setPen(crayon(eclairer("#5E88A6"), 0.014))
    y = _dos(0.31, cambrure)
    painter.drawPath(courbe([(0.325, y - 0.066), (0.292, y), (0.320, y + 0.066)]))
    painter.setPen(crayon(eclairer("#5E88A6"), 0.012))
    painter.setBrush(eclairer("#8FB4CB"))
    y = _dos(0.24, cambrure)
    painter.drawPath(
        courbe([(0.265, y + 0.008), (0.140, y - 0.012), (0.165, y + 0.050)], True)
    )

    painter.setBrush(Qt.BrushStyle.NoBrush)
    painter.setPen(crayon(eclairer("#2F5270"), 0.015))
    painter.drawPath(corps)

    # Œil rond, cerclé de clair
    oeil = QPointF(0.402, _dos(0.402, cambrure) - 0.020)
    painter.setPen(Qt.PenStyle.NoPen)
    for rayon, couleur in ((0.027, "#F4E9B8"), (0.017, "#15202E")):
        painter.setBrush(eclairer(couleur))
        painter.drawEllipse(oeil, rayon, rayon)
    painter.restore()


def inclinaison_mulet(avance: float, montee: float) -> float:
    """Angle d'un mulet qui suit sa course, en degrés : négatif quand il monte."""

    return math.degrees(math.atan2(montee, abs(avance)))
