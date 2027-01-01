################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_1_Onglets/onglet_info                                        #
# Onglet d'informations 4 – Dessins de la bannière                             #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


import math
from functools import lru_cache

import numpy as np
from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import (
    QColor,
    QLinearGradient,
    QPainter,
    QPainterPath,
    QPen,
    QPolygonF,
)

from _0_Utilitaires._0_02_couleurs import (
    degrade,
    degrade_gauche_droite,
    degrade_haut_bas,
    melanger,
)
from _4_Interface._4_1_Onglets.onglet_1.onglet_1_02_vignettes import (
    _projeter,
    _tracer,
    charger_contours,
)
from _4_Interface._4_1_Onglets.onglet_1.onglet_1_03_bouton import (
    BOIS,
    LAITON,
    LAITON_CLAIR,
    LAITON_SOMBRE,
)
from _4_Interface._4_1_Onglets.onglet_2.onglet_2_01_dessin import silhouette_avion
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_7.onglet_4_7_2_mappemonde import (
    terres_hemisphere,
)

# Partie du monde montrée par la carte, en degrés : ouest, est, sud et nord. L'est
# continue de l'autre côté du Pacifique.
CADRE = (-169, 191, -50, 75)
REDUCTION = 0.95

# Étendue à partir de laquelle une île est bordée d'eaux claires, en degrés
TAILLE_RIVAGE = 4.0

# Cuir de la valise, du plus clair au plus foncé
CUIR = ("#C98B57", "#AE6F3F", "#7C4727", "#5A3019")


# 1 -- Valise ------------------------------------------------------------------


def _dessiner_autocollants(painter: QPainter) -> None:
    """Souvenirs collés sur la valise : un avion, une montagne et un fanion."""

    # Rond corail, avec un avion
    painter.save()
    painter.translate(24, 25)
    painter.rotate(-14)
    painter.setPen(QPen(QColor("#FFFFFF"), 1.1))
    painter.setBrush(QColor("#DE6B75"))
    painter.drawEllipse(QPointF(0, 0), 7.6, 7.6)
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(QColor("#FFFFFF"))
    painter.drawPolygon(silhouette_avion(5.4))
    painter.restore()

    # Rectangle bleu, avec une montagne
    painter.save()
    painter.translate(42, 34)
    painter.rotate(9)
    painter.setPen(QPen(QColor("#FFFFFF"), 1.1))
    painter.setBrush(QColor("#6FB3D6"))
    painter.drawRoundedRect(QRectF(-8.5, -6, 17, 12), 1.2, 1.2)
    painter.setPen(Qt.PenStyle.NoPen)
    for couleur, points in (
        ("#3F7F78", ((-7.6, 5.2), (-2.6, -2.6), (2.6, 5.2))),
        ("#2F6660", ((-2, 5.2), (3, -0.8), (7.6, 5.2))),
        ("#FFFFFF", ((-3.9, -0.6), (-2.6, -2.6), (-1.3, -0.6))),
    ):
        painter.setBrush(QColor(couleur))
        painter.drawPolygon(QPolygonF([QPointF(x, y) for x, y in points]))
    painter.setBrush(QColor("#FFE08A"))
    painter.drawEllipse(QPointF(5, -3), 1.4, 1.4)
    painter.restore()

    # Fanion jaune
    painter.setPen(QPen(QColor("#FFFFFF"), 0.9))
    painter.setBrush(QColor("#EDBE57"))
    painter.drawPolygon(QPolygonF([QPointF(20, 37), QPointF(20, 45), QPointF(32, 42)]))


def dessiner_valise(painter: QPainter, base: QPointF) -> None:
    """Valise en cuir de 64 pixels de large, posée debout sur `base`."""

    painter.save()
    painter.translate(base - QPointF(32, 52))
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(QColor(50, 25, 10, 80))
    painter.drawEllipse(QRectF(-1, 49.6, 68, 5))

    # Poignée et ses attaches
    poignee = QPainterPath(QPointF(23, 8))
    poignee.cubicTo(23, 0.5, 26, 0.5, 32, 0.5)
    poignee.cubicTo(38, 0.5, 41, 0.5, 41, 8)
    painter.setBrush(Qt.BrushStyle.NoBrush)
    for couleur, epaisseur in ((CUIR[3], 4.0), (CUIR[2], 2.6)):
        painter.setPen(QPen(QColor(couleur), epaisseur))
        painter.drawPath(poignee)
    painter.setPen(QPen(QColor(LAITON_SOMBRE), 0.5))
    painter.setBrush(QColor(LAITON))
    for x in (20.5, 38.5):
        painter.drawRoundedRect(QRectF(x, 5.6, 5, 3.4), 1, 1)

    # Coque, renforcée aux coins
    coque = QPainterPath()
    coque.addRoundedRect(QRectF(0, 8, 64, 44), 5.5, 5.5)
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(degrade_haut_bas(8, 52, CUIR[0], CUIR[1]))
    painter.drawPath(coque)
    coins = QPainterPath()
    for x in (0, 64):
        for y in (8, 52):
            coins.addEllipse(QPointF(x, y), 10, 10)
    painter.setBrush(QColor(CUIR[2]))
    painter.drawPath(coque.intersected(coins))

    # Couture, puis les deux sangles et leurs boucles
    painter.setBrush(Qt.BrushStyle.NoBrush)
    couture = QPen(QColor("#EBC49A"), 0.7)
    couture.setDashPattern([3.0, 2.2])
    painter.setPen(couture)
    painter.drawRoundedRect(QRectF(2.4, 10.4, 59.2, 39.2), 3.6, 3.6)
    for x in (11.0, 47.5):
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor(CUIR[2]))
        painter.drawRect(QRectF(x, 8, 5.5, 44))
        painter.setBrush(QColor(255, 255, 255, 26))
        painter.drawRect(QRectF(x, 8, 1.4, 44))
        painter.setPen(QPen(QColor(LAITON_SOMBRE), 0.5))
        painter.setBrush(degrade((x, 15), (x + 6, 21), LAITON_CLAIR, LAITON))
        painter.drawRoundedRect(QRectF(x - 1.1, 14.5, 7.7, 6.2), 1.2, 1.2)
        painter.setBrush(QColor(CUIR[3]))
        painter.drawRect(QRectF(x + 1.0, 16.3, 3.5, 2.6))

    _dessiner_autocollants(painter)

    painter.setPen(QPen(QColor(CUIR[3]), 0.9))
    painter.setBrush(Qt.BrushStyle.NoBrush)
    painter.drawPath(coque)
    painter.restore()


# 2 -- Globe -------------------------------------------------------------------


def dessiner_globe_bureau(painter: QPainter, base: QPointF, rayon: float) -> None:
    """Globe terrestre sur son pied de bois tourné, posé sur `base`."""

    centre = base - QPointF(0, rayon + 13.5)
    painter.save()

    # Pied et tige
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(QColor(50, 25, 10, 80))
    painter.drawEllipse(QRectF(base.x() - 15, base.y() - 2.4, 31, 5))
    painter.setPen(QPen(QColor(LAITON_SOMBRE), 0.5))
    painter.setBrush(
        degrade_gauche_droite(base.x() - 2, base.x() + 2, LAITON_CLAIR, LAITON)
    )
    painter.drawRect(QRectF(base.x() - 1.5, base.y() - 12.5, 3, 7.5))
    pied = QPainterPath(base + QPointF(-13, 0))
    pied.cubicTo(
        base + QPointF(-13, -5), base + QPointF(-4, -3.4), base + QPointF(-3.4, -7.4)
    )
    pied.lineTo(base + QPointF(3.4, -7.4))
    pied.cubicTo(base + QPointF(4, -3.4), base + QPointF(13, -5), base + QPointF(13, 0))
    pied.closeSubpath()
    painter.setPen(QPen(QColor(CUIR[3]), 0.7))
    painter.setBrush(degrade_haut_bas(base.y() - 8, base.y(), BOIS[1], CUIR[2]))
    painter.drawPath(pied)

    # Sphère, inclinée comme la Terre
    painter.translate(centre)
    painter.rotate(23.4)
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(QColor("#8CC0E3"))
    painter.drawEllipse(QPointF(0, 0), rayon, rayon)
    painter.save()
    painter.scale(rayon, rayon)
    painter.setBrush(QColor("#7DB58B"))
    painter.drawPath(terres_hemisphere(15.0))
    painter.restore()

    # Ombre mate, du côté opposé à la lumière
    painter.save()
    painter.rotate(-23.4)
    sphere, eclairee = QPainterPath(), QPainterPath()
    sphere.addEllipse(QPointF(0, 0), rayon, rayon)
    eclairee.addEllipse(QPointF(-0.24, -0.2) * rayon, 1.02 * rayon, 1.02 * rayon)
    painter.setBrush(QColor(25, 40, 90, 46))
    painter.drawPath(sphere.subtracted(eclairee))
    painter.restore()
    painter.setPen(QPen(QColor("#4F7FA8"), 0.7))
    painter.setBrush(Qt.BrushStyle.NoBrush)
    painter.drawEllipse(QPointF(0, 0), rayon, rayon)

    # Méridien de laiton, d'un pôle à l'autre
    r = rayon + 2.6
    arc = QRectF(-r, -r, 2 * r, 2 * r)
    for couleur, epaisseur in ((LAITON_SOMBRE, 2.4), (LAITON, 1.5)):
        painter.setPen(
            QPen(
                QColor(couleur),
                epaisseur,
                Qt.PenStyle.SolidLine,
                Qt.PenCapStyle.RoundCap,
            )
        )
        painter.drawArc(arc, 90 * 16, -180 * 16)
    painter.setPen(QPen(QColor(LAITON_SOMBRE), 0.5))
    painter.setBrush(QColor(LAITON_CLAIR))
    for y in (-r, r):
        painter.drawEllipse(QPointF(0, y), 1.9, 1.9)
    painter.restore()


# 3 -- Carte du monde ----------------------------------------------------------


@lru_cache(maxsize=1)
def _tracer_monde(direction: str) -> tuple[dict[str, QPainterPath], list]:
    """
    Tracé de chaque pays, sans l'Antarctique, puis rivages des grandes terres.

    Un large trait sur un contour détaillé est très long à peindre : les rivages sont
    arrondis au degré, ce qui ne se voit pas à cette échelle.
    """

    pays, rivages = {}, []
    for nom, contours in charger_contours(direction).items():
        if nom == "Antarctica":
            continue
        projetes = [_projeter(contour, CADRE[0], REDUCTION) for contour in contours]
        pays[nom] = _tracer(projetes)
        for contour in projetes:
            if np.ptp(contour, axis=0).max() > TAILLE_RIVAGE:
                points = np.round(contour)
                nouveaux = np.any(points != np.roll(points, 1, axis=0), axis=1)
                rivages.append(_tracer([points[nouveaux]]))

    return pays, rivages


def _placer(zone: QRectF) -> tuple[float, QPointF]:
    """Échelle de la carte et position du point (0° ; 0°) dans la zone."""

    ouest, est, sud, nord = CADRE
    echelle = min(
        zone.width() / ((est - ouest) * REDUCTION), zone.height() / (nord - sud)
    )
    milieu = QPointF((ouest + est) / 2 * REDUCTION, -(sud + nord) / 2)
    return echelle, zone.center() - milieu * echelle


def situer(zone: QRectF, longitude: float, latitude: float) -> QPointF:
    """Position d'un lieu sur la carte dessinée dans la zone."""

    echelle, origine = _placer(zone)
    return origine + QPointF(longitude * REDUCTION, -latitude) * echelle


def dessiner_carte_depliee(
    painter: QPainter,
    zone: QRectF,
    direction: str,
    continents: dict[str, str],
    couleurs: dict,
) -> None:
    """
    Carte du monde en papier, encore marquée par ses plis.

    continents : continent de chaque pays, qui lui donne sa couleur.
    couleurs : celles renvoyées par ``couleurs_onglet``.
    """

    mer = melanger(couleurs["fond"], "#7FB5DF", 0.40)
    painter.fillRect(zone, mer)

    # -- Terres, bordées d'eaux moins profondes ----------------------------------
    echelle, origine = _placer(zone)
    terres, rivages = _tracer_monde(direction)
    painter.save()
    painter.translate(origine)
    painter.scale(echelle, echelle)
    painter.setBrush(Qt.BrushStyle.NoBrush)
    eau_claire = melanger(mer, "#FFFFFF", 0.13 if couleurs["sombre"] else 0.5)
    trait = QPen(eau_claire, 4.0 / echelle)
    trait.setJoinStyle(Qt.PenJoinStyle.RoundJoin)
    painter.setPen(trait)
    for rivage in rivages:
        painter.drawPath(rivage)
    painter.setPen(QPen(couleurs["fond"], 0.4 / echelle))
    for pays, trace in terres.items():
        continent = continents.get(pays, "Antarctica")
        painter.setBrush(melanger(couleurs["vives"][continent], couleurs["fond"], 0.42))
        painter.drawPath(trace)
    painter.restore()

    # -- Rose des vents, dans le Pacifique Sud -----------------------------------
    centre, rayon = situer(zone, -128, -26), 8.5
    encre = melanger(mer, couleurs["texte"], 0.45)
    painter.setPen(QPen(encre, 0.7))
    painter.drawEllipse(centre, rayon * 0.62, rayon * 0.62)
    painter.setPen(Qt.PenStyle.NoPen)
    for longueur, depart in ((0.62, 45), (1.0, 0)):
        for degres in range(depart, 360 + depart, 90):
            pointe, *creux = (
                centre
                + QPointF(math.sin(math.radians(a)), -math.cos(math.radians(a)))
                * rayon
                * distance
                for a, distance in (
                    (degres, longueur),
                    (degres - 45, 0.2),
                    (degres + 45, 0.2),
                )
            )
            for cote, teinte in zip(creux, (couleurs["fond"], encre)):
                painter.setBrush(teinte)
                painter.drawPolygon(QPolygonF([centre, cote, pointe]))

    # -- Plis : un volet sur deux est un peu dans l'ombre ------------------------
    volet = zone.width() / 4
    for k in (0, 2):
        gauche = zone.left() + k * volet
        ombre = QLinearGradient(gauche, 0, gauche + volet, 0)
        ombre.setColorAt(0.0, QColor(20, 35, 80, 6))
        ombre.setColorAt(1.0, QColor(20, 35, 80, 30))
        painter.fillRect(QRectF(gauche, zone.top(), volet, zone.height()), ombre)
