################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_1_Onglets                                                    #
# Barre du haut : dessin des plaques, des vis, des crochets et de la clef      #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


import random
from functools import lru_cache

from PyQt6.QtCore import QLineF, QPointF, QRectF, Qt
from PyQt6.QtGui import (
    QColor,
    QLinearGradient,
    QPainter,
    QPainterPath,
    QPen,
    QRadialGradient,
)

from _4_Interface._4_1_Onglets.onglet_1.onglet_1_03_bouton import (
    LAITON,
    LAITON_CLAIR,
    LAITON_SOMBRE,
)
from _4_Interface._4_1_Onglets.onglet_2.onglet_2_dessin import (
    couleur_element,
    couleur_lisible,
    melanger,
)

NUIT = "#141B3A"  # ombres
METAL = "#EEF1F9"  # plaque d'une page fermée
METAL_SOMBRE = "#4A5980"

# Plaque de la page ouverte : reflet du haut, corps du métal, puis ombre du bas
HAUTEURS_REFLETS = (0, 0.12, 0.5, 0.9, 1)
REFLETS_LAITON = ("#FFF3D2", "#F8D898", "#EDBD70", "#DDA254", "#A8702F")
GRAVURE_LAITON = "#3A2509"


# 1 -- Couleurs ----------------------------------------------------------------


def transparente(couleur, alpha: int) -> QColor:
    """Donne la même couleur, plus ou moins transparente."""

    couleur = QColor(couleur)
    couleur.setAlpha(alpha)
    return couleur


def couleur_mur(couleurs: dict) -> QColor:
    """Donne la couleur du mur où sont vissées les plaques."""

    part = 0.17 if couleurs["sombre"] else 0.21
    return melanger(couleurs["fond"], couleurs["accent"], part)


def couleurs_plaque(couleurs: dict, clef: str, ouverture: float, survol: float) -> dict:
    """
    Donne les couleurs d'une plaque, entre le métal clair et le laiton.

    Avec le thème des cartes, la plaque ouverte prend une couleur du thème.

    ouverture : 0 pour une page fermée, 1 pour la page ouverte.
    survol : 1 quand la souris est sur la plaque.
    """

    sombre = couleurs["sombre"]
    metal = QColor(METAL_SOMBRE if sombre else METAL)
    metal = melanger(metal, couleurs["accent"], (0.30 if sombre else 0.14) * survol)
    reflets = (
        melanger(metal, "#FFFFFF", 0.25 if sombre else 0.8),
        metal,
        metal,
        melanger(metal, NUIT, 0.14 if sombre else 0.09),
        melanger(metal, NUIT, 0.38 if sombre else 0.22),
    )
    gravure = QColor("#E9EDFB" if sombre else "#28325A")

    vive = couleur_element(couleurs, clef)
    if vive is None:
        reflets_ouverts, gravure_ouverte = REFLETS_LAITON, QColor(GRAVURE_LAITON)
        bord_ouvert = QColor(LAITON_SOMBRE)
    else:
        reflets_ouverts = (
            melanger(vive, "#FFFFFF", 0.6),
            melanger(vive, "#FFFFFF", 0.2),
            vive,
            melanger(vive, NUIT, 0.10),
            melanger(vive, NUIT, 0.35),
        )
        gravure_ouverte = couleur_lisible(vive)
        bord_ouvert = melanger(vive, NUIT, 0.45)

    gravure = melanger(gravure, gravure_ouverte, ouverture)
    lisere = QColor("#FFFFFF" if gravure.lightnessF() < 0.5 else NUIT)
    lisere.setAlpha(170 if gravure.lightnessF() < 0.5 else 120)
    return {
        "reflets": [
            melanger(ferme, ouvert, ouverture)
            for ferme, ouvert in zip(reflets, reflets_ouverts)
        ],
        "bord": melanger(
            melanger(metal, NUIT, 0.55 if sombre else 0.42), bord_ouvert, ouverture
        ),
        "gravure": gravure,
        "lisere": lisere,  # bord éclairé des lettres creusées dans le métal
    }


def degrade_laiton(zone: QRectF, horizontal: bool = False) -> QLinearGradient:
    """Dégradé du laiton poli, éclairé en haut ou à gauche."""

    fin = zone.topRight() if horizontal else zone.bottomLeft()
    degrade = QLinearGradient(zone.topLeft(), fin)
    degrade.setColorAt(0.0, QColor(LAITON_CLAIR))
    degrade.setColorAt(0.45, QColor(LAITON))
    degrade.setColorAt(1.0, QColor("#A8692A"))
    return degrade


# 2 -- Plaques -----------------------------------------------------------------


def contour_plaque(zone: QRectF) -> QPainterPath:
    """Plaque dont les côtés finissent en pointe, comme dans les vieux hôtels."""

    centre, creux = zone.center(), zone.height() * 0.2
    moitie = QPainterPath(QPointF(centre.x(), zone.top()))
    moitie.lineTo(zone.right() - 8.5, zone.top())
    moitie.cubicTo(
        QPointF(zone.right() - 4.5, zone.top()),
        QPointF(zone.right() - 4, centre.y() - creux),
        QPointF(zone.right(), centre.y()),
    )
    moitie.cubicTo(
        QPointF(zone.right() - 4, centre.y() + creux),
        QPointF(zone.right() - 4.5, zone.bottom()),
        QPointF(zone.right() - 8.5, zone.bottom()),
    )
    moitie.lineTo(zone.left() + 8.5, zone.bottom())
    moitie.cubicTo(
        QPointF(zone.left() + 4.5, zone.bottom()),
        QPointF(zone.left() + 4, centre.y() + creux),
        QPointF(zone.left(), centre.y()),
    )
    moitie.cubicTo(
        QPointF(zone.left() + 4, centre.y() - creux),
        QPointF(zone.left() + 4.5, zone.top()),
        QPointF(zone.left() + 8.5, zone.top()),
    )
    moitie.closeSubpath()
    return moitie


@lru_cache(maxsize=64)
def stries(graine: int, largeur: int, hauteur: int) -> tuple[list, list]:
    """Fines rayures du métal brossé : les claires, puis les sombres."""

    alea = random.Random(graine)
    claires, sombres = [], []
    for _ in range(int(largeur * 0.55)):
        debut = QPointF(alea.uniform(-10, largeur), alea.uniform(0, hauteur))
        trait = QLineF(debut, debut + QPointF(alea.uniform(8, 34), 0))
        (claires if alea.random() < 0.55 else sombres).append(trait)
    return claires, sombres


def dessiner_plaque(painter: QPainter, zone: QRectF, teintes: dict, graine: int):
    """
    Dessine une plaque de métal brossé, son filet gravé et ses deux vis.

    teintes : couleurs renvoyées par ``couleurs_plaque``.
    graine : distingue les rayures d'une plaque de celles des autres.
    """

    contour = contour_plaque(zone)
    for decalage, alpha in ((0.9, 44), (2.0, 26), (3.2, 10)):
        painter.fillPath(
            contour.translated(0, decalage), transparente("#141A3C", alpha)
        )
    metal = QLinearGradient(zone.topLeft(), zone.bottomLeft())
    for hauteur, couleur in zip(HAUTEURS_REFLETS, teintes["reflets"]):
        metal.setColorAt(hauteur, couleur)
    painter.fillPath(contour, metal)

    painter.save()
    painter.setClipPath(contour)
    painter.translate(zone.topLeft())
    rayures = stries(graine, int(zone.width()), int(zone.height()))
    for traits, couleur in zip(rayures, ("#FFFFFF", NUIT)):
        painter.setPen(QPen(transparente(couleur, 12), 0.6))
        painter.drawLines(*traits)
    painter.restore()

    painter.setBrush(Qt.BrushStyle.NoBrush)
    painter.setPen(QPen(teintes["bord"], 0.9))
    painter.drawPath(contour)
    painter.setPen(QPen(transparente(teintes["gravure"], 80), 0.8))
    painter.drawPath(contour_plaque(zone.adjusted(3, 2.7, -3, -2.7)))


def dessiner_vis(painter: QPainter, centre: QPointF, rayon: float):
    """Dessine une tête de vis en laiton, avec sa fente."""

    reflet = QRadialGradient(centre - QPointF(rayon, rayon) * 0.4, rayon * 1.6)
    reflet.setColorAt(0.0, QColor(LAITON_CLAIR))
    reflet.setColorAt(0.6, QColor(LAITON))
    reflet.setColorAt(1.0, QColor(LAITON_SOMBRE))
    painter.setPen(QPen(QColor(LAITON_SOMBRE), 0.5))
    painter.setBrush(reflet)
    painter.drawEllipse(centre, rayon, rayon)
    fente = QPointF(rayon, -rayon) * 0.6
    painter.setPen(QPen(transparente(LAITON_SOMBRE, 200), 0.6))
    painter.drawLine(centre - fente, centre + fente)


# 3 -- Clef et crochets --------------------------------------------------------


def dessiner_crochet(painter: QPainter, centre: QPointF):
    """Dessine un crochet de laiton, vissé dans le mur."""

    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(transparente(NUIT, 50))
    painter.drawEllipse(centre + QPointF(0, 1), 3.6, 3.6)
    dessiner_vis(painter, centre, 3.3)

    bras = QPainterPath(centre + QPointF(0, 0.5))
    bras.cubicTo(
        centre + QPointF(0.4, 7.5),
        centre + QPointF(6, 7.5),
        centre + QPointF(5.6, 2.6),
    )
    painter.setBrush(Qt.BrushStyle.NoBrush)
    for couleur, epaisseur in (
        (LAITON_SOMBRE, 2.4),
        (LAITON, 1.7),
        (LAITON_CLAIR, 0.7),
    ):
        painter.setPen(
            QPen(
                QColor(couleur),
                epaisseur,
                Qt.PenStyle.SolidLine,
                Qt.PenCapStyle.RoundCap,
            )
        )
        painter.drawPath(bras)


def dessiner_clef(painter: QPainter, crochet: QPointF, angle: float):
    """
    Dessine une clef pendue par son anneau.

    crochet : centre de la vis du crochet qui la porte.
    angle : inclinaison de la clef qui se balance, en degrés.
    """

    clef = QPainterPath()
    clef.setFillRule(Qt.FillRule.WindingFill)
    clef.addEllipse(QPointF(0, 0), 6.0, 5.6)  # anneau
    clef.addRoundedRect(QRectF(-1.5, 4.5, 3, 19), 1.2, 1.2)  # tige
    clef.addRoundedRect(QRectF(-2.5, 6.4, 5, 2), 0.8, 0.8)
    clef.addRect(QRectF(1, 16.4, 5, 2.6))  # dents
    clef.addRect(QRectF(1, 20.4, 6, 2.8))
    trou = QPainterPath()
    trou.addEllipse(QPointF(0, 0), 3.0, 2.7)
    clef = clef.simplified().subtracted(trou)

    # Le haut de l'anneau repose dans le creux du crochet.
    painter.save()
    painter.translate(crochet + QPointF(3, 5))
    painter.rotate(angle)
    painter.translate(0, 3)
    painter.fillPath(clef.translated(0.8, 1.3), transparente(NUIT, 70))
    painter.fillPath(clef, degrade_laiton(QRectF(-6, 0, 12, 1), horizontal=True))
    painter.setPen(QPen(QColor(LAITON_SOMBRE), 0.7))
    painter.setBrush(Qt.BrushStyle.NoBrush)
    painter.drawPath(clef)
    painter.restore()
