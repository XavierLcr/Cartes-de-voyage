################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_3_Dessins/_4_3_9_Traits                                      #
# 4.3.9.3 – Icônes de la mer et de la montagne, dans un carré de 24 × 24       #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from PyQt6.QtGui import QPainter

from _4_Interface._4_3_Dessins._4_3_0_outils import contour, crayon, facette


# 1 -- Dessins -----------------------------------------------------------------


def dessiner_mer(painter: QPainter) -> None:
    """Trois vagues, plus foncées vers le bas."""

    for y, couleur in ((8, "#7FD0EA"), (13.3, "#3FA7D6"), (18.6, "#2277AE")):
        vague = contour(
            (2.2, y),
            (5, y - 4.6, 8, y - 4.6, 10.4, y),
            (12.6, y + 3.2, 15.5, y + 2, 17, y - 1),
            (18.3, y - 3, 20.5, y - 2.6, 21.8, y - 0.6),
            ferme=False,
        )
        painter.strokePath(vague, crayon(couleur, 2.9))


def dessiner_montagne(painter: QPainter) -> None:
    """Deux sommets enneigés."""

    facette(painter, "#6F8798", (8.5, 22), (16.6, 8), (23.6, 22))
    facette(painter, "#8CA4B5", (0.5, 22), (9.6, 3), (18.6, 22))

    neige = ((9.6, 3), (13.2, 10.7), (11, 9.3), (9.5, 11.6), (7.7, 9.4), (6, 10.6))
    facette(painter, "#FFFFFF", *neige)
    neige = ((16.6, 8), (19, 12.8), (16.9, 11.7), (15.2, 12.8), (14.6, 11.5))
    facette(painter, "#F2F7FA", *neige)
