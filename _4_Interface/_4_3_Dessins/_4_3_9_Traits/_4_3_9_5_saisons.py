################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_3_Dessins/_4_3_9_Traits                                      #
# 4.3.9.5 – Icônes de la meilleure saison, dans un carré de 24 × 24            #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


import math

from PyQt6.QtCore import QRectF
from PyQt6.QtGui import QColor, QLinearGradient, QPainter

from _4_Interface._4_3_Dessins._4_3_0_outils import (
    bloc,
    contour,
    crayon,
    disque,
    trait,
)
from _4_Interface._4_3_Dessins._4_3_1_Icones._4_3_1_34_badge_saison import (
    BadgeSaison,
)

BLANC = "#FFFFFF"


# 1 -- Motifs ------------------------------------------------------------------


def dessiner_flocon(painter: QPainter) -> None:
    """Flocon à six branches : hiver."""

    for degres in range(0, 360, 60):
        painter.save()
        painter.translate(12, 14.2)
        painter.rotate(degres)
        trait(painter, BLANC, 1.7, (0, 0), (0, -6.4))
        trait(painter, BLANC, 1.3, (-1.9, -5.4), (0, -3.6), (1.9, -5.4))
        painter.restore()


def dessiner_pousse(painter: QPainter) -> None:
    """Jeune pousse à deux feuilles : printemps."""

    tige = contour((12, 21), (12.4, 17, 12, 13.6), ferme=False)
    painter.strokePath(tige, crayon(BLANC, 2))
    for cote in (-1, 1):
        feuille = contour(
            (12, 15),
            (12 + cote * 0.6, 8.6, 12 + cote * 7.6, 8.4),
            (12 + cote * 7.4, 15, 12, 15),
        )
        painter.fillPath(feuille, QColor(BLANC))


def dessiner_soleil(painter: QPainter) -> None:
    """Soleil et ses rayons : été."""

    disque(painter, BLANC, 12, 14.2, 3.7)
    for degres in range(0, 360, 45):
        cos, sin = math.cos(math.radians(degres)), math.sin(math.radians(degres))
        bouts = ((12 + cos * r, 14.2 + sin * r) for r in (5.5, 7))
        trait(painter, BLANC, 1.6, *bouts)


def dessiner_feuille(painter: QPainter) -> None:
    """Feuille morte : automne."""

    painter.save()
    painter.translate(12, 14.2)
    painter.rotate(40)
    limbe = contour((0, -7.6), (6.6, -2.4, 0, 4.8), (-6.6, -2.4, 0, -7.6))
    painter.fillPath(limbe, QColor(BLANC))
    trait(painter, BLANC, 1.6, (0, 4), (0, 7.6))
    for depart, arrivee in (
        ((0, 4.6), (0, -4.4)),
        ((0, 1.6), (1.9, -0.4)),
        ((0, 1.6), (-1.9, -0.4)),
    ):
        trait(painter, "#D9543F", 0.9, depart, arrivee)
    painter.restore()


# 2 -- Calendrier de la saison -------------------------------------------------


MOTIFS = {
    "hiver": dessiner_flocon,
    "printemps": dessiner_pousse,
    "ete": dessiner_soleil,
    "automne": dessiner_feuille,
}


def raviver(couleur: str) -> QColor:
    """Couleur plus soutenue, de même teinte."""

    teinte, saturation, valeur, _ = QColor(couleur).getHsvF()
    return QColor.fromHsvF(teinte, min(1.0, 1.22 * saturation), 0.84 * valeur)


def dessiner_saison(painter: QPainter, saison: str) -> None:
    """
    Petit calendrier aux couleurs d'une saison.

    C'est le badge de la saison, aux couleurs plus soutenues et au motif plus simple,
    pour rester lisible sur une vingtaine de pixels.
    """

    page = QRectF(1, 2, 22, 21)
    debut, fin = map(raviver, BadgeSaison.COULEURS[saison])
    fond = QLinearGradient(page.topLeft(), page.bottomRight())
    fond.setColorAt(0, debut)
    fond.setColorAt(1, fin)
    bloc(painter, 1, 2, 23, 23, fond, 5)

    # Anneaux de la reliure
    for x in (7.4, 16.6):
        trait(painter, fin.darker(160), 2.2, (x, 1.6), (x, 4.2))

    MOTIFS[saison](painter)
