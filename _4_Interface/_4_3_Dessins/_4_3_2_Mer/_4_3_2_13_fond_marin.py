################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_3_Dessins/_4_3_2_Mer                                         #
# 4.3.2.13 – Algues, coraux et rochers                                         #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


import math
import random

from PyQt6.QtCore import QPointF, Qt
from PyQt6.QtGui import QColor, QPainter

from _0_Utilitaires._0_02_couleurs import degrade_haut_bas, melanger
from _4_Interface._4_3_Dessins._4_3_0_outils import courbe, crayon, ruban


# 1 -- Algues ------------------------------------------------------------------


def _dessiner_algue(
    painter: QPainter,
    pied: QPointF,
    hauteur: float,
    couleur: QColor | str = "#3E9A6B",
    phase: float = 0.0,
    graine: int = 0,
) -> None:
    """Dessine une touffe d'algues que le courant fait onduler."""

    rng = random.Random(graine)
    couleur = QColor(couleur)
    contour = melanger(couleur, "#0E2A2E", 0.55)

    for i in range(5):
        cote = (i - 2) / 2
        haut = hauteur * rng.uniform(0.70, 1.0) * (1 - 0.30 * abs(cote))
        decalage = rng.uniform(0.0, 0.8)
        points = []
        for k in range(8):
            t = k / 7
            x = cote * (0.10 + 0.34 * t * t) + 0.13 * t * math.sin(
                phase + decalage - 3.0 * t
            )
            points.append((pied.x() + hauteur * x, pied.y() - haut * t))

        largeurs = [
            hauteur * 0.115 * math.sin(math.pi * (0.16 + 0.82 * k / 7))
            for k in range(8)
        ]
        teinte = melanger(couleur, "#D8F0A0", rng.uniform(0.0, 0.30))
        painter.setPen(crayon(contour, hauteur * 0.022))
        painter.setBrush(
            degrade_haut_bas(
                pied.y() - haut,
                pied.y(),
                (0.0, melanger(teinte, "#FFFFFF", 0.18)),
                (1.0, melanger(teinte, "#0E2A2E", 0.30)),
            )
        )
        painter.drawPath(ruban(points, largeurs))
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.setPen(crayon(QColor(255, 255, 255, 60), hauteur * 0.014))
        painter.drawPath(courbe(points[1:-1]))


# 2 -- Corail ------------------------------------------------------------------


def _dessiner_corail(
    painter: QPainter,
    pied: QPointF,
    hauteur: float,
    couleur: QColor | str = "#F0708A",
    graine: int = 0,
) -> None:
    """Dessine un corail branchu aux bouts arrondis et clairs."""

    rng = random.Random(graine)
    couleur = QColor(couleur)
    contour = melanger(couleur, "#3A1030", 0.55)
    branches, bouts = [], []

    def pousser(x: float, y: float, angle: float, longueur: float, etage: int) -> None:
        x1 = x + math.cos(angle) * longueur
        y1 = y + math.sin(angle) * longueur
        branches.append((QPointF(x, y), QPointF(x1, y1), hauteur * 0.125 * 0.76**etage))
        if etage == 3:
            bouts.append((QPointF(x1, y1), hauteur * 0.125 * 0.76**etage))
            return
        for cote in (-1, 1):
            ecart = math.radians(rng.uniform(17, 33)) * cote
            pousser(
                x1, y1, angle + ecart, longueur * rng.uniform(0.70, 0.88), etage + 1
            )

    for depart, longueur in ((-108, 0.36), (-66, 0.30)):
        pousser(pied.x(), pied.y(), math.radians(depart), hauteur * longueur, 0)

    painter.setBrush(Qt.BrushStyle.NoBrush)
    for teinte, marge in ((contour, hauteur * 0.050), (couleur, 0.0)):
        for debut, fin, epaisseur in branches:
            painter.setPen(crayon(teinte, epaisseur + marge))
            painter.drawLine(debut, fin)

    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(melanger(couleur, "#FFFFFF", 0.60))
    for point, epaisseur in bouts:
        painter.drawEllipse(point, epaisseur * 0.42, epaisseur * 0.42)


# 3 -- Rocher ------------------------------------------------------------------


def _dessiner_rocher(
    painter: QPainter,
    pied: QPointF,
    largeur: float,
    couleur: QColor | str = "#7E8CA0",
) -> None:
    """Dessine un rocher arrondi, éclairé par le dessus."""

    couleur = QColor(couleur)
    contour = melanger(couleur, "#162032", 0.55)
    x, y = pied.x(), pied.y()

    painter.setPen(crayon(contour, largeur * 0.030))
    painter.setBrush(
        degrade_haut_bas(
            y - largeur * 0.55,
            y,
            (0.0, melanger(couleur, "#FFFFFF", 0.35)),
            (0.5, couleur),
            (1.0, melanger(couleur, "#162032", 0.35)),
        )
    )
    painter.drawPath(
        courbe(
            [
                (x - largeur * 0.52, y + largeur * 0.06),
                (x - largeur * 0.44, y - largeur * 0.22),
                (x - largeur * 0.16, y - largeur * 0.50),
                (x + largeur * 0.16, y - largeur * 0.42),
                (x + largeur * 0.42, y - largeur * 0.26),
                (x + largeur * 0.52, y + largeur * 0.06),
            ],
            fermee=True,
        )
    )
    painter.setBrush(Qt.BrushStyle.NoBrush)
    painter.setPen(crayon(QColor(255, 255, 255, 90), largeur * 0.035))
    painter.drawPath(
        courbe(
            [
                (x - largeur * 0.30, y - largeur * 0.28),
                (x - largeur * 0.12, y - largeur * 0.42),
                (x + largeur * 0.06, y - largeur * 0.40),
            ]
        )
    )
