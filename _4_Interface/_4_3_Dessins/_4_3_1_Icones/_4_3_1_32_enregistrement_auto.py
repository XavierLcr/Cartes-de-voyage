################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_3_Dessins/_4_3_1_Icones                                      #
# 4.3.1.32 – Icône de l'enregistrement automatique                             #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


import math

from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import (
    QBrush,
    QColor,
    QLinearGradient,
    QPainter,
    QPainterPath,
    QPen,
    QPolygonF,
)

from _4_Interface._4_3_Dessins._4_3_1_Icones._4_3_1_25_disquette import (
    _dessiner_icone_disquette,
)


# 1 -- Fonction de création de l'icône -----------------------------------------


def _dessiner_icone_enregistrement_auto(
    painter: QPainter, centre: QPointF, taille: float
) -> None:
    """Icône "enregistrement automatique" : une disquette au centre de deux
    flèches qui tournent en boucle, du turquoise au violet."""

    painter.save()
    painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)

    rayon = taille * 0.41
    epaisseur = taille * 0.065
    cadre = QRectF(centre.x() - rayon, centre.y() - rayon, 2 * rayon, 2 * rayon)

    degrade = QLinearGradient(cadre.topLeft(), cadre.bottomRight())
    degrade.setColorAt(0.0, QColor("#2FB9C4"))
    degrade.setColorAt(1.0, QColor("#7B74E8"))

    # -- Deux arcs, dans le sens des aiguilles d'une montre ----------------------
    for depart in (160.0, -20.0):
        balayage = -128.0

        arc = QPainterPath()
        arc.arcMoveTo(cadre, depart)
        arc.arcTo(cadre, depart, balayage)
        trait = QPen(QBrush(degrade), epaisseur)
        trait.setCapStyle(Qt.PenCapStyle.RoundCap)
        painter.setPen(trait)
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawPath(arc)

        # Pointe, dans le prolongement de l'arc
        angle = math.radians(depart + balayage)
        rayon_vers = QPointF(math.cos(angle), -math.sin(angle))
        avance = QPointF(math.sin(angle), math.cos(angle))
        base = centre + rayon_vers * rayon
        pointe = QPolygonF(
            [
                base + avance * taille * 0.15,
                base + rayon_vers * taille * 0.095,
                base - rayon_vers * taille * 0.095,
            ]
        )
        trait = QPen(QBrush(degrade), taille * 0.02)
        trait.setJoinStyle(Qt.PenJoinStyle.RoundJoin)
        painter.setPen(trait)
        painter.setBrush(QBrush(degrade))
        painter.drawPolygon(pointe)

    painter.restore()

    # -- Disquette ---------------------------------------------------------------
    _dessiner_icone_disquette(painter, centre, taille * 0.56)
