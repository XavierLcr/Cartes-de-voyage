################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_3_Dessins/_4_3_2_Mer                                         #
# 4.3.2.8 – Bouée                                                              #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


import math

from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import QColor, QLinearGradient, QPainter, QPainterPath

from _0_Utilitaires._0_02_couleurs import avec_alpha, melanger
from _4_Interface._4_3_Dessins._4_3_0_outils import courbe, crayon, preparer


# 1 -- Cordage -----------------------------------------------------------------


def _dessiner_corde(
    painter: QPainter,
    haut: QPointF,
    bas: QPointF,
    epaisseur: float,
    phase: float,
) -> None:
    """Dessine un cordage lâche qui ondule dans le courant."""

    longueur = bas.y() - haut.y()
    points = []

    for i in range(9):
        t = i / 8
        ecart = math.sin(phase + 2.6 * t) * longueur * 0.045 * math.sin(math.pi * t)
        points.append(
            (haut.x() + (bas.x() - haut.x()) * t + ecart, haut.y() + longueur * t)
        )

    chemin = courbe(points)
    painter.setBrush(Qt.BrushStyle.NoBrush)
    painter.setPen(crayon("#6B5538", epaisseur))
    painter.drawPath(chemin)
    painter.setPen(crayon(QColor(236, 214, 170, 170), epaisseur * 0.42))
    painter.drawPath(chemin)


# 2 -- Fonction de création de la bouée ----------------------------------------


def _dessiner_bouee(
    painter: QPainter,
    centre_surface: QPointF,
    taille: float,
    y_fond: float,
    couleur: QColor | str | None = None,
    phase: float = 0.0,
    inclinaison: float = 0.0,
) -> None:
    """
    Dessine une bouée qui flotte, retenue par une corde.

    centre_surface : point de la surface de l'eau où elle flotte.
    taille : hauteur totale de la bouée, fanion compris.
    y_fond : ordonnée du fond, où la corde est attachée.
    inclinaison : pente de la vague, en degrés.
    """

    couleur = QColor(couleur) if couleur else QColor("#E8502E")
    contour = melanger(couleur, "#3A0F14", 0.55)
    roulis = inclinaison + 5.0 * math.sin(phase * 1.3)

    _dessiner_corde(
        painter,
        centre_surface + QPointF(0, taille * 0.16),
        QPointF(centre_surface.x() + taille * 0.16, y_fond),
        taille * 0.034,
        phase,
    )

    preparer(painter, centre_surface, taille)
    painter.rotate(roulis)
    painter.translate(0, 0.02 * math.sin(phase))

    # Mât et fanion au vent
    painter.setPen(crayon("#4B5563", 0.030))
    painter.drawLine(QPointF(0, -0.28), QPointF(0, -0.76))
    onde = 0.022 * math.sin(phase * 3.0)
    fanion = QPainterPath(QPointF(0.012, -0.75))
    fanion.quadTo(0.13, -0.735 + onde, 0.27, -0.655 + onde)
    fanion.quadTo(0.13, -0.600 - onde, 0.012, -0.545)
    fanion.closeSubpath()
    painter.setPen(crayon("#A87410", 0.018))
    painter.setBrush(QColor("#FBC93A"))
    painter.drawPath(fanion)

    # Flotteur : une boule rouge à large bande blanche
    flotteur = QPainterPath()
    flotteur.addRoundedRect(QRectF(-0.205, -0.310, 0.41, 0.48), 0.185, 0.185)
    volume = QLinearGradient(-0.21, 0, 0.21, 0)
    volume.setColorAt(0.0, melanger(couleur, "#FFFFFF", 0.18))
    volume.setColorAt(0.28, melanger(couleur, "#FFFFFF", 0.34))
    volume.setColorAt(0.60, couleur)
    volume.setColorAt(1.0, melanger(couleur, "#3A0F14", 0.42))
    painter.fillPath(flotteur, volume)

    painter.save()
    painter.setClipPath(flotteur, Qt.ClipOperation.IntersectClip)
    bande = QPainterPath(QPointF(-0.23, -0.150))
    bande.quadTo(0, -0.090, 0.23, -0.150)
    bande.lineTo(0.23, 0.000)
    bande.quadTo(0, 0.060, -0.23, 0.000)
    bande.closeSubpath()
    blanc = QLinearGradient(-0.21, 0, 0.21, 0)
    blanc.setColorAt(0.0, QColor("#F4F6F8"))
    blanc.setColorAt(0.35, QColor("#FFFFFF"))
    blanc.setColorAt(1.0, QColor("#AEB9C6"))
    painter.fillPath(bande, blanc)
    painter.restore()

    painter.setPen(crayon(contour, 0.024))
    painter.setBrush(Qt.BrushStyle.NoBrush)
    painter.drawPath(flotteur)

    # Reflet et anneau du dessous
    painter.setPen(crayon(QColor(255, 255, 255, 170), 0.032))
    reflet = QPainterPath(QPointF(-0.130, -0.175))
    reflet.quadTo(-0.120, -0.245, -0.055, -0.268)
    painter.drawPath(reflet)
    painter.setPen(crayon(avec_alpha("#4B5563", 255), 0.026))
    painter.drawEllipse(QPointF(0, 0.195), 0.032, 0.034)

    painter.restore()
