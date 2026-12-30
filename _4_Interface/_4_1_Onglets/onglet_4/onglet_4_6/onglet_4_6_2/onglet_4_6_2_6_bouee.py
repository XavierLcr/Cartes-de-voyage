################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_1_Onglets/onglet_4/onglet_4_6/onglet_4_6_2                   #
# Onglet 4.6.2.6 – Bouée qui porte l'évolution du nombre de voyages            #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from __future__ import annotations

import math

from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import (
    QColor,
    QFont,
    QLinearGradient,
    QPainter,
    QPainterPath,
    QRadialGradient,
)

from _4_Interface._4_1_Onglets.onglet_4.onglet_4_6.onglet_4_6_2.onglet_4_6_2_2_lumiere import (
    Lumiere,
)
from _4_Interface._4_3_Dessins._4_3_2_Mer._4_3_2_00_outils import (
    crayon,
    preparer,
    translucide,
)
from _4_Interface._4_3_Dessins._4_3_4_Transports._4_3_4_7_voilier import ecrire_dans


# 1 -- Fonction de dessin de la bouée ------------------------------------------


def dessiner_bouee_evolution(
    painter: QPainter,
    flottaison: QPointF,
    taille: float,
    lignes: tuple[str, str],
    inclinaison: float,
    temps: float,
    eclairer: Lumiere,
    nuit: float,
) -> None:
    """
    Dessine une grosse bouée rouge à bande blanche, comme celles de la plage.

    flottaison : milieu de la bouée, au ras de l'eau.
    taille : hauteur de la bouée hors de l'eau, feu compris.
    lignes : évolution, puis rappel de l'année, peints sur la bande.
    """

    preparer(painter, flottaison, taille)
    painter.rotate(inclinaison)

    # Feu, qui respire doucement la nuit
    painter.setPen(crayon(eclairer("#3C4C60"), 0.022))
    painter.setBrush(eclairer("#5B6E84"))
    painter.drawRoundedRect(QRectF(-0.075, -0.885, 0.15, 0.075), 0.02, 0.02)
    painter.setBrush(eclairer("#FBC93A"))
    painter.drawRoundedRect(QRectF(-0.048, -0.995, 0.096, 0.120), 0.045, 0.045)
    eclat = nuit * (0.35 + 0.65 * (0.5 + 0.5 * math.sin(temps * 1.1)) ** 2)
    if eclat > 0.02:
        halo = QRadialGradient(QPointF(0, -0.935), 0.34)
        halo.setColorAt(0.0, translucide("#FFF0B8", round(230 * eclat)))
        halo.setColorAt(0.25, translucide("#FFD25E", round(120 * eclat)))
        halo.setColorAt(1.0, translucide("#FFD25E", 0))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(halo)
        painter.drawEllipse(QPointF(0, -0.935), 0.34, 0.34)

    # Flotteur
    corps = QPainterPath()
    corps.addRoundedRect(QRectF(-0.555, -0.830, 1.11, 1.02), 0.40, 0.40)
    volume = QLinearGradient(-0.555, 0, 0.555, 0)
    for t, couleur in (
        (0.0, "#F07A5C"),
        (0.28, "#F58B6C"),
        (0.62, "#E8502E"),
        (1.0, "#A93422"),
    ):
        volume.setColorAt(t, eclairer.toile(couleur))
    painter.setPen(Qt.PenStyle.NoPen)
    painter.fillPath(corps, volume)

    painter.save()
    painter.setClipPath(corps, Qt.ClipOperation.IntersectClip)
    bande = QPainterPath(QPointF(-0.60, -0.665))
    bande.quadTo(0, -0.585, 0.60, -0.665)
    bande.lineTo(0.60, -0.120)
    bande.quadTo(0, -0.040, -0.60, -0.120)
    bande.closeSubpath()
    blanc = QLinearGradient(-0.555, 0, 0.555, 0)
    for t, couleur in (
        (0.0, "#EEF3F8"),
        (0.35, "#FFFFFF"),
        (0.72, "#F3F6FA"),
        (1.0, "#B4C2D2"),
    ):
        blanc.setColorAt(t, eclairer.toile(couleur))
    painter.fillPath(bande, blanc)
    painter.restore()

    painter.setBrush(Qt.BrushStyle.NoBrush)
    painter.setPen(crayon(eclairer("#7E2A1E"), 0.020))
    painter.drawPath(corps)
    painter.setPen(crayon(QColor(255, 255, 255, 150), 0.034))
    reflet = QPainterPath(QPointF(-0.440, -0.690))
    reflet.quadTo(-0.385, -0.760, -0.270, -0.778)
    painter.drawPath(reflet)

    encre = QColor("#1F3F66")
    ecrire_dans(painter, QRectF(-0.40, -0.555, 0.80, 0.270), lignes[0], encre)
    ecrire_dans(
        painter,
        QRectF(-0.36, -0.215, 0.72, 0.105),
        lignes[1],
        translucide(encre, 215),
        graisse=QFont.Weight.DemiBold,
    )
    painter.restore()
