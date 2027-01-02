################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_3_Dessins/_4_3_9_Traits                                      #
# 4.3.9.1 – Icônes des climats, dans un carré de 24 × 24                       #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


import math

from PyQt6.QtGui import QColor, QPainter

from _4_Interface._4_3_Dessins._4_3_0_outils import (
    bloc,
    contour,
    crayon,
    disque,
    trait,
)


# 1 -- Éléments du ciel --------------------------------------------------------


def _poser_soleil(painter: QPainter, x: float, y: float, rayon: float) -> None:
    """Dessine un soleil et ses huit rayons."""

    for i in range(8):
        cos, sin = math.cos(i * math.pi / 4), math.sin(i * math.pi / 4)
        bouts = ((x + cos * r, y + sin * r) for r in (rayon + 2.2, rayon + 4.6))
        trait(painter, "#F2A91E", 1.9, *bouts)
    disque(painter, "#FFC93C", x, y, rayon)


def _poser_nuage(painter: QPainter) -> None:
    """Dessine un nuage, souligné d'une ombre."""

    for couleur, dy in (("#B3C3D2", 1.1), ("#DDE6EE", 0)):
        disque(painter, couleur, 7.5, 15 + dy, 4.8, 4.3)
        disque(painter, couleur, 12.5, 11.8 + dy, 5.6, 5.4)
        disque(painter, couleur, 17.3, 15.2 + dy, 4.2, 4)
        bloc(painter, 5, 14 + dy, 19.5, 19.2 + dy, couleur, 2.5)


# 2 -- Climats -----------------------------------------------------------------


def dessiner_flocon(painter: QPainter) -> None:
    """Grand froid."""

    for i in range(6):
        angle = i * math.pi / 3 + math.pi / 6
        cos, sin = math.cos(angle), math.sin(angle)
        trait(painter, "#7CC7F2", 1.9, (12, 12), (12 + cos * 9.6, 12 + sin * 9.6))
        x, y = 12 + cos * 5.6, 12 + sin * 5.6
        for ecart in (-0.75, 0.75):
            bout = (
                x + math.cos(angle + ecart) * 3.5,
                y + math.sin(angle + ecart) * 3.5,
            )
            trait(painter, "#7CC7F2", 1.9, (x, y), bout)


def dessiner_nuage(painter: QPainter) -> None:
    """Climat frais."""

    _poser_nuage(painter)


def dessiner_eclaircie(painter: QPainter) -> None:
    """Climat tempéré."""

    _poser_soleil(painter, 14.8, 9.4, 3.6)
    painter.save()
    painter.translate(-1.2, 3.1)
    painter.scale(0.93, 0.93)
    _poser_nuage(painter)
    painter.restore()


def dessiner_soleil(painter: QPainter) -> None:
    """Climat doux."""

    _poser_soleil(painter, 12, 12, 5)


def dessiner_cactus(painter: QPainter) -> None:
    """Désert."""

    painter.fillPath(contour((1, 23), (12, 16.5, 23, 23)), QColor("#E7B45C"))
    trait(painter, "#4E9A51", 4.2, (12, 20), (12, 4.5))
    trait(painter, "#4E9A51", 3, (12, 14.5), (6, 14.5), (6, 9))
    trait(painter, "#4E9A51", 3, (12, 12), (18, 12), (18, 6.5))


def dessiner_acacia(painter: QPainter) -> None:
    """Savane."""

    trait(painter, "#8A5A34", 2, (12, 21.5), (12, 13), (7, 8.5))
    trait(painter, "#8A5A34", 1.8, (12, 13.5), (17, 8.5))
    disque(painter, "#7FA544", 12, 7, 10.5, 3.4)
    disque(painter, "#97BD57", 10, 5.2, 6.5, 2.6)
    trait(painter, "#D9A441", 1.7, (4, 21.8), (20, 21.8))


def dessiner_palmier(painter: QPainter) -> None:
    """Climat tropical."""

    tronc = contour((10, 22), (10.5, 14, 13, 8.5), ferme=False)
    painter.strokePath(tronc, crayon("#9A6A3F", 2.4))

    # Chaque palme va du haut du tronc à sa pointe, en passant par un sommet
    for pointe, (x, y) in (
        ((3, 9), (7, 3.5)),
        ((5.5, 14), (7, 7.5)),
        ((22.5, 10.5), (19, 3.5)),
        ((20, 15.5), (19.5, 7.5)),
        ((15, 2), (14, 3.5)),
    ):
        palme = contour((13, 8.5), (x, y, *pointe), (x + 1.3, y + 3.6, 13, 8.5))
        painter.fillPath(palme, QColor("#3FA35B"))


CLIMATS = {
    "grand froid": dessiner_flocon,
    "frais": dessiner_nuage,
    "tempéré": dessiner_eclaircie,
    "doux": dessiner_soleil,
    "désert": dessiner_cactus,
    "savane": dessiner_acacia,
    "tropical": dessiner_palmier,
}
