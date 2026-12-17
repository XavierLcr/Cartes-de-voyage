################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.202 – Saint-Marin                                                        #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


import random

from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import QColor, QLinearGradient, QPainter, QPainterPath, QPen

# 1 -- Fonction de création du dessin ------------------------------------------


def draw_san_marino_icon(painter: QPainter, centre: QPointF, taille: float):
    """Les trois tours du mont Titano en perspective (zone 100 x 100)."""

    hasard = random.Random(4202)  # feuillage identique à chaque affichage

    def forme(depart, *segments):
        """Contour fermé : (x, y) = droite, (cx, cy, x, y) = courbe."""
        path = QPainterPath(QPointF(*depart))
        for s in segments:
            if len(s) == 2:
                path.lineTo(*s)
            else:
                path.quadTo(*s)
        path.closeSubpath()
        return path

    def degrade(y1, y2, *couleurs):
        g = QLinearGradient(0, y1, 0, y2)
        for i, couleur in enumerate(couleurs):
            g.setColorAt(i / (len(couleurs) - 1), QColor(couleur))
        return g

    def remplir(path, couleur):
        brosse = QColor(couleur) if isinstance(couleur, str) else couleur
        painter.fillPath(path, brosse)

    def trait(x1, y1, x2, y2, couleur, epaisseur):
        pen = QPen(QColor(couleur), epaisseur)
        pen.setCapStyle(Qt.PenCapStyle.RoundCap)
        painter.setPen(pen)
        painter.drawLine(QPointF(x1, y1), QPointF(x2, y2))
        painter.setPen(Qt.PenStyle.NoPen)

    def bloc(x, y, largeur, hauteur, couleur):
        painter.fillRect(QRectF(x, y, largeur, hauteur), QColor(couleur))

    def creneaux(x, y, largeur, nombre, hauteur, couleur):
        dent = largeur / (nombre * 2 - 1)
        for i in range(nombre):
            bloc(x + 2 * i * dent, y - hauteur, dent, hauteur + 0.3, couleur)

    def plume(x, y, h):
        """Girouette en forme de plume, symbole des trois tours."""
        trait(x, y, x, y - h, "#5B4B38", h * 0.09)
        remplir(
            forme(
                (x, y - h * 0.45),
                (x + h * 0.55, y - h * 0.75, x + h * 0.2, y - h * 1.3),
                (x - h * 0.15, y - h * 0.85, x, y - h * 0.45),
            ),
            "#E0B752",
        )

    def tour(cx, pied, l, h):
        """Tour vue d'angle : face au soleil à gauche, face à l'ombre à droite."""
        haut = pied - h
        gauche, arete, droite = cx - l / 2, cx + l * 0.12, cx + l / 2
        remplir(
            forme(
                (gauche, haut + l * 0.08),
                (arete, haut),
                (arete, pied),
                (gauche, pied - l * 0.08),
            ),
            "#EFDDB8",
        )
        remplir(
            forme(
                (arete, haut),
                (droite, haut + l * 0.1),
                (droite, pied - l * 0.1),
                (arete, pied),
            ),
            "#B0926F",
        )

        # Corniche en encorbellement et créneaux
        e = l * 0.09
        remplir(
            forme(
                (gauche - e, haut),
                (arete, haut - l * 0.09),
                (arete, haut + l * 0.13),
                (gauche - e, haut + l * 0.2),
            ),
            "#F9ECCB",
        )
        remplir(
            forme(
                (arete, haut - l * 0.09),
                (droite + e, haut + l * 0.02),
                (droite + e, haut + l * 0.22),
                (arete, haut + l * 0.13),
            ),
            "#C6A983",
        )
        creneaux(
            gauche - e, haut + l * 0.02, arete - gauche + e * 0.6, 3, l * 0.2, "#F9ECCB"
        )
        creneaux(arete + e, haut + l * 0.02, droite - arete, 2, l * 0.18, "#C6A983")

        # Assises de pierre et fenêtres
        for k in (0.34, 0.54, 0.74):
            y = haut + h * k
            trait(gauche, y, arete, y - l * 0.05, "#CDB690", l * 0.025)
            trait(arete, y - l * 0.05, droite, y + l * 0.02, "#947859", l * 0.025)
        for k in (0.24, 0.58):
            x = (gauche + arete) / 2 - l * 0.07
            y = haut + h * k
            remplir(
                forme(
                    (x, y + l * 0.34),
                    (x, y + l * 0.08),
                    (x + l * 0.07, y - l * 0.04, x + l * 0.14, y + l * 0.08),
                    (x + l * 0.14, y + l * 0.34),
                ),
                "#4E4A4A",
            )

    painter.save()

    try:

        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        # 1.1 -- Ciel et soleil
        painter.fillRect(
            QRectF(0, 0, 100, 100), degrade(0, 55, "#79AFD4", "#C4DFE8", "#F6E7C6")
        )
        painter.setBrush(QColor("#FBE2A0"))
        painter.drawEllipse(QPointF(84, 14), 6, 6)

        # 1.2 -- Adriatique à l'horizon, collines et champs en contrebas
        bloc(0, 54, 100, 6, "#8DB7C8")
        remplir(
            forme(
                (0, 57),
                (15, 52, 33, 59),
                (55, 64, 75, 58),
                (90, 54, 100, 60),
                (100, 100),
                (0, 100),
            ),
            "#A3B8A0",
        )
        remplir(
            forme((0, 66), (30, 60, 55, 70), (78, 76, 100, 68), (100, 100), (0, 100)),
            "#8DA872",
        )
        remplir(forme((62, 77), (80, 73), (90, 80), (72, 86)), "#D5C27E")
        remplir(forme((83, 72), (100, 69), (100, 79), (91, 80)), "#B9C681")
        remplir(forme((74, 89), (93, 82), (100, 88), (100, 96), (86, 100)), "#C9A968")

        # 1.3 -- Mont Titano : la crête recule vers la droite
        crete = forme(
            (0, 63),
            (10, 65),
            (38, 66),
            (46, 71),
            (52, 60),
            (66, 59),
            (73, 65),
            (79, 58),
            (88, 58),
            (92, 64),
            (87, 72),
            (78, 74),
            (70, 85),
            (64, 100),
            (0, 100),
        )
        remplir(crete, degrade(58, 100, "#C4AC8A", "#8D735A", "#5F5346"))

        # Parois verticales : éperons éclairés qui se fondent vers le bas,
        # chacun bordé d'une faille à l'ombre
        for x1, y1, x2, y2, bas in (
            (2, 63.5, 13, 65.5, 93),
            (18, 65.5, 33, 66, 95),
            (38, 66, 46, 71, 92),
            (51, 61, 62, 59.5, 90),
            (66, 59, 72, 64, 85),
            (79, 58, 87, 58, 76),
        ):
            milieu = (x1 + x2) / 2
            remplir(
                forme(
                    (x1, y1),
                    (x2, y2),
                    (x2 - 1, (y2 + bas) / 2),
                    (milieu - 2, bas),
                    (x1 - 2, (y1 + bas) / 2 + 3),
                ),
                degrade(y1, bas, "#E0CBA6", "#A88F71", "#6B5A49"),
            )
            remplir(
                forme(
                    (x2, y2),
                    (x2 + 2.2, y2 + 2),
                    (x2 - 0.5, (y2 + bas) / 2),
                    (milieu - 2, bas),
                    (x2 - 1, (y2 + bas) / 2),
                ),
                "#6E5946",
            )

        # 1.4 -- Remparts qui relient les trois tours
        for x1, y1, x2, y2, h in (
            (28, 66, 46, 70, 5),
            (46, 70, 56, 59, 4),
            (64, 58, 73, 64, 3.2),
            (73, 64, 81, 57, 2.6),
        ):
            remplir(
                forme((x1, y1 - h), (x2, y2 - h * 0.85), (x2, y2 + 1), (x1, y1 + 1)),
                "#D9C29C",
            )
            for i in range(5):
                t = i / 5
                x = x1 + (x2 - x1) * t
                y = y1 - h + (y2 - h * 0.85 - y1 + h) * t
                bloc(x, y - h * 0.28, (x2 - x1) / 10, h * 0.4, "#D9C29C")

        # 1.5 -- Les trois tours, de la plus lointaine à la plus proche
        tour(84, 59, 7, 15)  # Montale
        plume(84.8, 43.5, 5)

        tour(60, 60, 12, 27)  # Cesta
        plume(61.4, 31, 8)

        # Guaita : enceinte, tour principale et tourelle
        tour(33, 66, 9, 17)
        tour(19, 65, 19, 39)
        plume(21.3, 23.5, 12)
        remplir(
            forme((3, 58), (24, 61), (40, 59), (40, 68), (24, 71), (3, 66)), "#DCC59D"
        )
        remplir(forme((24, 61), (40, 59), (40, 68), (24, 71)), "#BCA07B")
        creneaux(3, 59, 21, 6, 2.6, "#EFDDB8")
        creneaux(26, 60.2, 14, 4, 2.4, "#CDB28B")
        remplir(forme((11, 68.3), (11, 64), (13.5, 61.5, 16, 64), (16, 69)), "#4E4A4A")

        # 1.6 -- Drapeau de Saint-Marin sur la tourelle de Guaita
        trait(33, 49, 33, 36, "#5B4B38", 0.8)
        remplir(
            forme((33.3, 36.5), (37, 35, 42.5, 37), (42.5, 41), (37, 39, 33.3, 40.5)),
            "#FFFFFF",
        )
        remplir(
            forme((33.3, 40.5), (37, 39, 42.5, 41), (42.5, 45), (37, 43, 33.3, 44.5)),
            "#5EB6E4",
        )

        # 1.7 -- Forêt au pied de la falaise
        points = []
        for _ in range(230):
            x = hasard.uniform(-2, 74)
            y = hasard.uniform(80 + x * 0.14, 103)
            points.append((x, y))
        remplir(
            forme((0, 86), (30, 87, 50, 91), (65, 95, 76, 100), (0, 100)), "#2F5339"
        )
        for x, y in sorted(points, key=lambda p: p[1]):
            r = 1.2 + (y - 80) * 0.07
            painter.setBrush(QColor("#35603F"))
            painter.drawEllipse(QPointF(x, y), r, r)
            painter.setBrush(QColor("#5C8751"))
            painter.drawEllipse(QPointF(x - r * 0.25, y - r * 0.3), r * 0.55, r * 0.5)

    finally:
        painter.restore()
