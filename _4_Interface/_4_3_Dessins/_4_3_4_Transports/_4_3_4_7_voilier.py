################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_3_Dessins/_4_3_4_Transports                                  #
# 4.3.4.7 – Voilier : vieux gréement à coque bleue                             #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from __future__ import annotations

import math
from collections.abc import Callable
from functools import lru_cache

from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import (
    QColor,
    QFont,
    QLinearGradient,
    QPainter,
    QPainterPath,
    QPolygonF,
)

from _0_Utilitaires._0_02_couleurs import avec_alpha
from _4_Interface._4_3_Dessins._4_3_0_outils import crayon, preparer

# Le voilier est décrit dans un repère où sa longueur, beaupré compris, vaut
# environ 1. Il va vers la droite et la ligne de flottaison est en y = 0.


# 1 -- Texte ajusté ------------------------------------------------------------


@lru_cache(maxsize=256)
def _forme_texte(
    texte: str, famille: str, graisse: QFont.Weight
) -> tuple[QPainterPath, QRectF]:
    """Contour d'un texte et son cadre, calculés une seule fois."""

    police = QFont(famille, weight=graisse)
    police.setPixelSize(100)
    forme = QPainterPath()
    forme.addText(QPointF(0, 0), police, texte)

    return forme, forme.boundingRect()


def ecrire_dans(
    painter: QPainter,
    zone: QRectF,
    texte: str,
    couleur: QColor,
    famille: str = "Segoe UI",
    graisse: QFont.Weight = QFont.Weight.Bold,
) -> None:
    """
    Écrit le texte le plus grand possible, centré dans la zone.

    Le texte est tracé comme une forme : il suit ainsi le roulis sans trembler,
    même dans un repère très agrandi.
    """

    forme, cadre = _forme_texte(texte, famille, graisse)
    if cadre.isEmpty():
        return

    echelle = min(zone.width() / cadre.width(), zone.height() / cadre.height())

    painter.save()
    painter.translate(zone.center())
    painter.scale(echelle, echelle)
    painter.translate(-cadre.center())
    painter.fillPath(forme, couleur)
    painter.restore()


# 2 -- Voiles ------------------------------------------------------------------


def _forme_grand_voile(gonflement: float) -> QPainterPath:
    """Voile à quatre côtés, tendue entre la bôme et la corne."""

    voile = QPainterPath(QPointF(0.075, -0.235))
    voile.quadTo(-0.20, -0.200, -0.475, -0.235)
    voile.quadTo(-0.455 + gonflement, -0.56, -0.345, -0.850)
    voile.quadTo(-0.13, -0.760, 0.075, -0.660)
    voile.closeSubpath()
    return voile


def _forme_foc(bas: QPointF, haut: QPointF, ecoute: QPointF, g: float) -> QPainterPath:
    """Voile triangulaire, à l'avant du mât."""

    foc = QPainterPath(bas)
    foc.quadTo((bas + haut) / 2 + QPointF(-0.012, 0.0), haut)
    foc.quadTo((haut + ecoute) / 2 + QPointF(0.035 + g, 0.03), ecoute)
    foc.quadTo((ecoute + bas) / 2 + QPointF(0.0, 0.035), bas)
    foc.closeSubpath()
    return foc


def _dessiner_voiles(
    painter: QPainter, nombre: str, phase: float, eclairer: Callable, encre: QColor
) -> None:
    """Dessine les deux focs, puis la grand-voile qui porte le nombre."""

    g = 0.010 * math.sin(phase * 1.1)
    couture = crayon(avec_alpha(eclairer("#7F97B4"), 120), 0.004)
    bord = crayon(eclairer("#8CA0BA"), 0.007)

    # Focs : le premier est tendu jusqu'au bout du beaupré
    for bas, haut, ecoute, claire, sombre in (
        ((0.590, -0.225), (0.110, -0.830), (0.300, -0.215), "#F06A4C", "#CF4A34"),
        ((0.410, -0.205), (0.105, -0.690), (0.160, -0.205), "#FFFFFF", "#D3E1F0"),
    ):
        foc = _forme_foc(QPointF(*bas), QPointF(*haut), QPointF(*ecoute), g)
        teinte = QLinearGradient(0.10, 0, 0.52, 0)
        teinte.setColorAt(0.0, eclairer(sombre))
        teinte.setColorAt(0.7, eclairer(claire))
        painter.setPen(
            bord if claire == "#FFFFFF" else crayon(eclairer("#A83A2A"), 0.007)
        )
        painter.setBrush(teinte)
        painter.drawPath(foc)

    # Grand-voile
    voile = _forme_grand_voile(g)
    teinte = QLinearGradient(-0.47, -0.4, 0.08, -0.5)
    teinte.setColorAt(0.0, eclairer("#E4EDF7"))
    teinte.setColorAt(0.45, eclairer("#FFFFFF"))
    teinte.setColorAt(1.0, eclairer("#CDDCEC"))
    painter.setPen(bord)
    painter.setBrush(teinte)
    painter.drawPath(voile)

    painter.save()
    painter.setClipPath(voile, Qt.ClipOperation.IntersectClip)
    painter.setBrush(Qt.BrushStyle.NoBrush)
    painter.setPen(couture)
    for y in (-0.315, -0.665, -0.745):
        laize = QPainterPath(QPointF(-0.52, y - 0.030))
        laize.quadTo(-0.20, y + 0.035, 0.10, y + 0.010)
        painter.drawPath(laize)
    painter.restore()

    # Même police que les panneaux de bois. Trois chiffres sont un peu réduits
    ecrire_dans(
        painter,
        QRectF(-0.392, -0.592, 0.400, 0.222),
        nombre,
        encre,
        famille="Palatino Linotype",
    )


# 3 -- Coque et mâture ---------------------------------------------------------


def _dessiner_mature(painter: QPainter, phase: float, eclairer: Callable) -> None:
    """Dessine le mât, la corne, la bôme, le beaupré et la flamme."""

    bois, clair = eclairer("#7A4A2C"), eclairer("#B98256")

    for depart, arrivee, epaisseur in (
        ((0.330, -0.150), (0.605, -0.228), 0.022),  # beaupré
        ((0.090, -0.120), (0.090, -0.930), 0.026),  # mât
        ((0.085, -0.655), (-0.362, -0.862), 0.017),  # corne
        ((0.085, -0.222), (-0.495, -0.222), 0.019),  # bôme
    ):
        painter.setPen(crayon(bois, epaisseur))
        painter.drawLine(QPointF(*depart), QPointF(*arrivee))
        painter.setPen(crayon(clair, epaisseur * 0.34))
        painter.drawLine(
            QPointF(*depart) - QPointF(0.003, 0.003),
            QPointF(*arrivee) - QPointF(0.003, 0.003),
        )

    # Cordages
    painter.setPen(crayon(avec_alpha(eclairer("#4C5A6E"), 190), 0.005))
    for depart, arrivee in (
        ((0.090, -0.915), (0.600, -0.228)),
        ((0.090, -0.915), (-0.350, -0.857)),
        ((-0.490, -0.222), (-0.440, -0.140)),
    ):
        painter.drawLine(QPointF(*depart), QPointF(*arrivee))

    # Flamme en tête de mât, qui flotte vers l'arrière
    onde = 0.016 * math.sin(phase * 2.6)
    flamme = QPainterPath(QPointF(0.088, -0.985))
    flamme.cubicTo(0.02, -0.985 + onde, -0.02, -0.955 - onde, -0.095, -0.950 + onde)
    flamme.cubicTo(-0.02, -0.935 - onde, 0.02, -0.930 + onde, 0.088, -0.935)
    flamme.closeSubpath()
    painter.setPen(crayon(bois, 0.012))
    painter.drawLine(QPointF(0.090, -0.92), QPointF(0.090, -0.990))
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(eclairer("#E8502E"))
    painter.drawPath(flamme)


def _dessiner_barreur(painter: QPainter, phase: float, eclairer: Callable) -> None:
    """Dessine le marin à la barre, en marinière et bonnet rouge."""

    painter.save()
    painter.translate(-0.420, -0.148)
    painter.rotate(2.5 * math.sin(phase * 0.8))

    # Barre, bras, puis buste rayé
    painter.setPen(crayon(eclairer("#7A4A2C"), 0.010))
    painter.drawLine(QPointF(-0.045, -0.010), QPointF(0.040, -0.034))
    buste = QPainterPath()
    buste.addRoundedRect(QRectF(-0.021, -0.064, 0.042, 0.070), 0.014, 0.014)
    painter.setPen(Qt.PenStyle.NoPen)
    painter.fillPath(buste, eclairer("#FFFFFF"))
    painter.setBrush(eclairer("#2F5F94"))
    for y in (-0.052, -0.034, -0.016):
        painter.drawRect(QRectF(-0.021, y, 0.042, 0.008))
    painter.setPen(crayon(eclairer("#FFFFFF"), 0.013))
    painter.drawLine(QPointF(0.008, -0.048), QPointF(0.036, -0.032))

    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(eclairer("#E9B48C"))
    painter.drawEllipse(QPointF(0.002, -0.082), 0.020, 0.021)
    bonnet = QPainterPath(QPointF(-0.021, -0.086))
    bonnet.cubicTo(-0.022, -0.118, 0.024, -0.118, 0.023, -0.088)
    bonnet.closeSubpath()
    painter.setBrush(eclairer("#D8452E"))
    painter.drawPath(bonnet)
    painter.restore()


def _dessiner_coque(painter: QPainter, eclairer: Callable, nuit: float) -> None:
    """Dessine la cabine puis la coque, ornée d'un filet et d'une étoile."""

    # Cabine en bois, derrière le plat-bord
    painter.setPen(crayon(eclairer("#5E3820"), 0.006))
    painter.setBrush(eclairer("#A8703F"))
    painter.drawRoundedRect(QRectF(-0.33, -0.205, 0.30, 0.09), 0.015, 0.015)
    painter.setBrush(eclairer("#F4F7FB"))
    painter.drawRoundedRect(QRectF(-0.345, -0.214, 0.33, 0.020), 0.008, 0.008)
    for x in (-0.275, -0.180, -0.085):
        # Les hublots s'allument avec la nuit
        painter.setBrush(eclairer("#BFE0F2"))
        painter.drawEllipse(QPointF(x, -0.172), 0.016, 0.016)
        painter.setBrush(avec_alpha("#FFD680", round(255 * nuit)))
        painter.drawEllipse(QPointF(x, -0.172), 0.016, 0.016)

    # Coque : la tonture remonte vers l'étrave
    coque = QPainterPath(QPointF(-0.515, -0.165))
    coque.cubicTo(-0.25, -0.115, 0.12, -0.112, 0.425, -0.190)
    coque.cubicTo(0.385, -0.110, 0.352, -0.045, 0.330, 0.018)
    coque.lineTo(-0.455, 0.018)
    coque.cubicTo(-0.480, -0.040, -0.500, -0.100, -0.515, -0.165)
    coque.closeSubpath()

    volume = QLinearGradient(0, -0.17, 0, 0.05)
    volume.setColorAt(0.0, eclairer("#35679A"))
    volume.setColorAt(0.5, eclairer("#234B78"))
    volume.setColorAt(1.0, eclairer("#16304F"))
    painter.setPen(crayon(eclairer("#132843"), 0.007))
    painter.setBrush(volume)
    painter.drawPath(coque)

    # Bas de coque rouge, au ras de l'eau
    painter.save()
    painter.setClipPath(coque, Qt.ClipOperation.IntersectClip)
    painter.fillRect(QRectF(-0.6, -0.022, 1.2, 0.06), eclairer("#C8452F"))
    painter.setPen(crayon(eclairer("#FFFFFF"), 0.007))
    painter.drawLine(QPointF(-0.6, -0.024), QPointF(0.6, -0.024))

    # Virures du bordé, puis filet clair qui suit la tonture
    tonture = QPainterPath(QPointF(-0.520, -0.128))
    tonture.cubicTo(-0.25, -0.080, 0.12, -0.078, 0.420, -0.150)
    painter.setBrush(Qt.BrushStyle.NoBrush)
    painter.setPen(crayon(avec_alpha(eclairer("#0F2440"), 120), 0.004))
    for dy in (0.026, 0.044):
        painter.drawPath(tonture.translated(0, dy))
    painter.setPen(crayon(eclairer("#F3E3B8"), 0.010))
    painter.drawPath(tonture)
    painter.restore()

    # Plat-bord en bois verni
    lisse = QPainterPath(QPointF(-0.522, -0.168))
    lisse.cubicTo(-0.25, -0.117, 0.12, -0.114, 0.435, -0.195)
    painter.setBrush(Qt.BrushStyle.NoBrush)
    painter.setPen(crayon(eclairer("#6E4125"), 0.021))
    painter.drawPath(lisse)
    painter.setPen(crayon(eclairer("#D19A66"), 0.008))
    painter.drawPath(lisse.translated(0, -0.004))

    # Étoile dorée à l'étrave
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(eclairer("#F2C75C"))
    painter.drawPolygon(
        QPolygonF(
            [
                QPointF(
                    0.292 + rayon * math.cos(math.tau * i / 10 - math.pi / 2),
                    -0.078 + rayon * math.sin(math.tau * i / 10 - math.pi / 2),
                )
                for i, rayon in enumerate((0.026, 0.011) * 5)
            ]
        )
    )


# 4 -- Fonction de dessin du voilier -------------------------------------------


def _dessiner_voilier(
    painter: QPainter,
    flottaison: QPointF,
    taille: float,
    nombre: str = "",
    phase: float = 0.0,
    roulis: float = 0.0,
    nuit: float = 0.0,
    eclairer: Callable[[str], QColor] = QColor,
    eclairer_toile: Callable[[str], QColor] = QColor,
) -> None:
    """
    Dessine un voilier qui va vers la droite.

    flottaison : milieu de la coque, au ras de l'eau.
    taille : longueur du voilier, beaupré compris.
    nombre : texte de la grand-voile.
    phase : temps qui fait vivre les voiles et la flamme.
    roulis : inclinaison, en degrés.
    nuit : part de la nuit (0-1), qui allume les hublots.
    eclairer, eclairer_toile : donnent à une couleur la lumière du moment, sur
        la coque et sur les voiles.
    """

    preparer(painter, flottaison, taille)
    painter.rotate(roulis)
    _dessiner_voiles(painter, nombre, phase, eclairer_toile, QColor("#1F3F66"))
    _dessiner_mature(painter, phase, eclairer)
    _dessiner_barreur(painter, phase, eclairer)
    _dessiner_coque(painter, eclairer, nuit)
    painter.restore()
