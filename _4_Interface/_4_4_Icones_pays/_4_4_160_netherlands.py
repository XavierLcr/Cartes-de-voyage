################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.160 – Pays-Bas                                                           #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


import math

from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import QColor, QPainter, QPolygonF

# 1 -- Fonction de création du dessin ------------------------------------------


def draw_netherlands_icon(
    painter: QPainter,
    centre: QPointF,
    taille: float,
):
    """Dessine un moulin hollandais entouré de tulipes."""

    painter.save()

    try:

        # Repère local
        x = centre.x() - taille / 2
        y = centre.y() - taille / 2

        def pt(px, py):
            return QPointF(
                x + px * taille,
                y + py * taille,
            )

        def polygone(points):
            return QPolygonF([pt(px, py) for px, py in points])

        def dessiner_tulipe(px, py, couleur):
            """Dessine une petite tulipe avec sa tige."""

            # Tige
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(QColor("#66875F"))
            painter.drawRoundedRect(
                QRectF(pt(px - 0.012, py + 0.025), pt(px + 0.012, py + 0.16)),
                taille * 0.008,
                taille * 0.008,
            )

            # Feuille
            painter.setBrush(QColor("#7D9D6B"))
            painter.drawPolygon(
                polygone(
                    [
                        (px, py + 0.10),
                        (px - 0.075, py + 0.055),
                        (px - 0.025, py + 0.15),
                    ]
                )
            )

            # Fleur
            painter.setBrush(QColor(couleur))
            painter.drawPolygon(
                polygone(
                    [
                        (px - 0.055, py + 0.035),
                        (px - 0.045, py - 0.045),
                        (px, py - 0.015),
                        (px + 0.045, py - 0.045),
                        (px + 0.055, py + 0.035),
                        (px, py + 0.075),
                    ]
                )
            )

        # ----------------------------------------------------------------------
        # 1. Paysage en arrière-plan
        # ----------------------------------------------------------------------

        # Petite colline
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor("#A9B98A"))
        painter.drawPolygon(
            polygone(
                [
                    (0.00, 0.82),
                    (0.20, 0.69),
                    (0.43, 0.76),
                    (0.67, 0.68),
                    (1.00, 0.79),
                    (1.00, 1.00),
                    (0.00, 1.00),
                ]
            )
        )

        # ----------------------------------------------------------------------
        # 2. Ailes du moulin
        # ----------------------------------------------------------------------

        centre_ailes = (0.56, 0.35)

        painter.setPen(Qt.PenStyle.SolidLine)
        painter.setPen(QColor("#654B3D"))
        painter.setBrush(QColor("#F0E2C7"))

        # Quatre ailes orientées en diagonale
        for angle in (45, 135, 225, 315):

            angle_rad = math.radians(angle)

            def coordonnee(distance, largeur):
                return (
                    centre_ailes[0]
                    + distance * math.cos(angle_rad)
                    - largeur * math.sin(angle_rad),
                    centre_ailes[1]
                    + distance * math.sin(angle_rad)
                    + largeur * math.cos(angle_rad),
                )

            points = [
                coordonnee(0.035, -0.025),
                coordonnee(0.43, -0.018),
                coordonnee(0.47, 0.000),
                coordonnee(0.43, 0.018),
                coordonnee(0.035, 0.025),
            ]

            painter.drawPolygon(polygone(points))

            # Extrémité légèrement plus large de l'aile
            painter.setBrush(QColor("#A87855"))
            painter.drawPolygon(
                polygone(
                    [
                        coordonnee(0.36, -0.018),
                        coordonnee(0.47, -0.025),
                        coordonnee(0.47, 0.025),
                        coordonnee(0.36, 0.018),
                    ]
                )
            )
            painter.setBrush(QColor("#F0E2C7"))

        # ----------------------------------------------------------------------
        # 3. Corps du moulin
        # ----------------------------------------------------------------------

        # Tour en briques
        painter.setPen(QColor("#744B3C"))
        painter.setBrush(QColor("#B96F51"))

        painter.drawPolygon(
            polygone(
                [
                    (0.39, 0.39),
                    (0.73, 0.39),
                    (0.68, 0.91),
                    (0.44, 0.91),
                ]
            )
        )

        # Partie éclairée de la façade
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor("#D08A66"))
        painter.drawPolygon(
            polygone(
                [
                    (0.40, 0.40),
                    (0.57, 0.40),
                    (0.57, 0.90),
                    (0.45, 0.90),
                ]
            )
        )

        # Porte
        painter.setBrush(QColor("#594237"))
        painter.drawRoundedRect(
            QRectF(pt(0.51, 0.76), pt(0.61, 0.92)),
            taille * 0.025,
            taille * 0.025,
        )

        # Fenêtre
        painter.setBrush(QColor("#A9C6CC"))
        painter.drawRect(QRectF(pt(0.47, 0.54), pt(0.54, 0.62)))

        painter.setPen(QColor("#704C3D"))
        painter.drawLine(pt(0.505, 0.54), pt(0.505, 0.62))
        painter.drawLine(pt(0.47, 0.58), pt(0.54, 0.58))

        # ----------------------------------------------------------------------
        # 4. Toit du moulin
        # ----------------------------------------------------------------------

        painter.setPen(QColor("#51433C"))
        painter.setBrush(QColor("#66534A"))

        painter.drawPolygon(
            polygone(
                [
                    (0.36, 0.40),
                    (0.56, 0.25),
                    (0.76, 0.40),
                ]
            )
        )

        # Petit liseré du toit
        painter.setPen(QColor("#A87855"))
        painter.drawLine(pt(0.36, 0.40), pt(0.76, 0.40))

        # Axe central des ailes
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor("#E2C18A"))
        painter.drawEllipse(QRectF(pt(0.525, 0.315), pt(0.595, 0.385)))

        painter.setBrush(QColor("#74513E"))
        painter.drawEllipse(QRectF(pt(0.545, 0.335), pt(0.575, 0.365)))

        # ----------------------------------------------------------------------
        # 5. Tulipes au premier plan
        # ----------------------------------------------------------------------

        dessiner_tulipe(0.19, 0.82, "#D85C57")
        dessiner_tulipe(0.34, 0.87, "#E8B94F")
        dessiner_tulipe(0.82, 0.83, "#D85C57")

        # ----------------------------------------------------------------------
        # 6. Petite touche finale : drapeau néerlandais
        # ----------------------------------------------------------------------

        # Petit mât
        painter.setPen(QColor("#705A46"))
        painter.drawLine(pt(0.88, 0.49), pt(0.88, 0.64))

        # Drapeau
        painter.setPen(Qt.PenStyle.NoPen)

        painter.setBrush(QColor("#C94D48"))
        painter.drawRect(QRectF(pt(0.88, 0.49), pt(0.98, 0.515)))

        painter.setBrush(QColor("#F3F0E7"))
        painter.drawRect(QRectF(pt(0.88, 0.515), pt(0.98, 0.54)))

        painter.setBrush(QColor("#6C9DB8"))
        painter.drawRect(QRectF(pt(0.88, 0.54), pt(0.98, 0.565)))

    finally:
        painter.restore()
