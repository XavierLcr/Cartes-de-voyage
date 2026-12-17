################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.228 – Suisse                                                             #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import QColor, QLinearGradient, QPainter, QPainterPath, QPen

# 1 -- Fonction de création du dessin ------------------------------------------


def draw_switzerland_icon(
    painter: QPainter,
    centre: QPointF,
    taille: float,
    avec_ciel: bool = True,
):
    """
    Dessine une petite illustration de la Suisse (zone 100 x 100).

    Éléments : Cervin, lac, sapins, chalet et drapeau suisse.
    avec_ciel=False laisse le fond transparent.
    """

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

    def sapin(x, pied, h):
        """Sapin à trois étages, avec un côté éclairé."""
        trait(x, pied, x, pied - h * 0.2, "#5A4031", h * 0.07)
        for k in range(3):
            bas = pied - h * (0.12 + 0.24 * k)
            demi = h * (0.27 - 0.06 * k)
            sommet = bas - h * 0.4
            remplir(forme((x, sommet), (x + demi, bas), (x - demi, bas)), "#234A39")
            remplir(forme((x, sommet), (x, bas), (x - demi, bas)), "#35664A")

    painter.save()

    try:

        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        # 1.1 -- Ciel
        if avec_ciel:
            painter.fillRect(
                QRectF(0, 0, 100, 100), degrade(0, 60, "#6FA8D2", "#CFE5EE", "#F4EBD9")
            )

        # 1.2 -- Chaînes lointaines
        remplir(
            forme((0, 42), (11, 30), (19, 39), (27, 33), (45, 55), (0, 60)), "#93B0C4"
        )
        remplir(
            forme((58, 55), (74, 32), (81, 39), (90, 28), (100, 40), (100, 60)),
            "#93B0C4",
        )
        for sommet in (
            ((11, 30), (15, 35), (12, 34), (10, 37), (7, 34.5)),
            ((90, 28), (95, 34), (91, 33), (89, 36), (85, 33.5)),
        ):
            remplir(forme(*sommet), "#EFF4F5")

        # 1.3 -- Le Cervin : face éclairée, face à l'ombre et neige
        remplir(
            forme(
                (10, 66),
                (26, 52),
                (37, 38),
                (48, 16),
                (51, 9),
                (55, 11),
                (58, 25),
                (64, 32),
                (72, 48),
                (91, 66),
            ),
            degrade(9, 66, "#8B8A94", "#59697A"),
        )
        remplir(
            forme(
                (51, 9),
                (55, 11),
                (58, 25),
                (64, 32),
                (72, 48),
                (91, 66),
                (56, 66),
                (53, 42),
                (55, 28),
            ),
            "#495569",
        )
        remplir(
            forme(
                (51, 9),
                (55, 28),
                (49, 36),
                (52, 43),
                (43, 50),
                (42, 43),
                (33, 55),
                (35, 47),
                (30, 51),
                (37, 38),
                (48, 16),
            ),
            "#F8F7F1",
        )
        remplir(forme((43, 55), (50, 49), (48, 60), (38, 66), (27, 66)), "#E6ECEE")
        remplir(
            forme(
                (55, 11),
                (58, 25),
                (64, 32),
                (68, 40),
                (61, 37),
                (62, 46),
                (57, 34),
                (55, 28),
            ),
            "#B9C9D8",
        )
        remplir(forme((65, 50), (72, 48), (82, 58), (73, 56), (75, 63)), "#B9C9D8")

        # 1.4 -- Forêt au pied des montagnes
        remplir(
            forme(
                (0, 52),
                (18, 56, 38, 66),
                (62, 66),
                (80, 55, 100, 50),
                (100, 70),
                (0, 70),
            ),
            "#3F6B55",
        )
        for i in range(27):
            x = i * 3.9
            pied = 66.5 - abs(x - 50) * 0.2
            sapin(x, pied + (i % 3), 7 + (i % 4))

        # 1.5 -- Lac et reflet du Cervin
        remplir(
            forme((0, 65), (100, 65), (100, 77), (0, 77)),
            degrade(65, 77, "#A8CBD6", "#4F8AA3"),
        )
        remplir(
            forme((36, 65), (68, 65), (55, 74), (51, 76), (48, 72)),
            QColor(72, 88, 112, 90),
        )
        for x1, x2, y in ((39, 57, 67.5), (58, 74, 69.5), (26, 40, 71), (47, 61, 73)):
            trait(x1, y, x2, y, "#E4F1F2", 0.5)

        # 1.6 -- Prairie et chemin qui mène au chalet
        remplir(
            forme((0, 72), (22, 70, 45, 77), (70, 82, 100, 72), (100, 100), (0, 100)),
            degrade(70, 100, "#9DBB63", "#4F7F3F"),
        )
        remplir(
            forme(
                (25.5, 88),
                (29.5, 88),
                (52, 89, 46, 93),
                (44, 96, 60, 100),
                (40, 100),
                (33, 95, 40, 92),
                (44, 90, 25.5, 88),
            ),
            "#D9C095",
        )

        # 1.7 -- Sapins de droite
        sapin(94, 85, 29)
        sapin(85, 80, 19)

        # 1.8 -- Chalet : façade, côté en perspective et grand toit
        remplir(forme((34, 70), (47, 72), (47, 83), (34, 88)), "#8A5A3C")
        remplir(forme((10, 72), (22, 62), (34, 70), (34, 88), (10, 88)), "#B97F52")
        remplir(forme((10, 80), (34, 80), (34, 88), (10, 88)), "#EBDFC6")
        remplir(forme((22, 58), (36, 61), (51, 73), (37, 70.5)), "#6E3B30")
        remplir(
            forme((22, 58), (37, 70.5), (36, 73), (22, 61.5), (8, 74), (6, 71.5)),
            "#8F4A3A",
        )
        trait(22, 58, 36, 61, "#FBF8F0", 1.3)

        # Balcon fleuri
        trait(10, 79, 34, 79, "#5E3826", 1.4)
        for x in range(12, 34, 3):
            trait(x, 76.5, x, 79, "#5E3826", 0.7)
        trait(10, 76.5, 34, 76.5, "#5E3826", 0.8)
        for i, x in enumerate(range(11, 35, 2)):
            painter.setBrush(QColor("#D8423C" if i % 3 else "#4E7D3A"))
            painter.drawEllipse(QPointF(x, 76.2), 1.1, 0.9)

        # Fenêtres à volets et porte
        for x, y, l, h in ((19.5, 67, 5, 5), (14, 82, 4.5, 4), (38, 75, 4, 4.5)):
            painter.fillRect(QRectF(x - 1.6, y, l + 3.2, h), QColor("#A9382F"))
            painter.fillRect(QRectF(x, y, l, h), QColor("#F7E3A1"))
            trait(x + l / 2, y, x + l / 2, y + h, "#6E4B32", 0.5)
        remplir(
            forme((25, 88), (25, 82.5), (27.5, 80.8, 30, 82.5), (30, 88)), "#553422"
        )

        # 1.9 -- Drapeau suisse carré qui flotte sur son mât
        trait(64, 95, 64, 61, "#6B5A4A", 1.3)
        painter.setBrush(QColor("#E4B84F"))
        painter.drawEllipse(QPointF(64, 60.3), 1.2, 1.2)
        remplir(
            forme(
                (64.6, 62),
                (69, 60, 73.5, 62),
                (78, 64, 82.5, 62),
                (82.5, 80),
                (78, 82, 73.5, 80),
                (69, 78, 64.6, 80),
            ),
            "#D52B1E",
        )
        remplir(
            forme(
                (71.8, 65.5),
                (75.2, 65.5),
                (75.2, 69.3),
                (79, 69.3),
                (79, 72.7),
                (75.2, 72.7),
                (75.2, 76.5),
                (71.8, 76.5),
                (71.8, 72.7),
                (68, 72.7),
                (68, 69.3),
                (71.8, 69.3),
            ),
            "#FFFFFF",
        )

        # 1.10 -- Fleurs au premier plan
        for x, y in ((6, 94), (13, 97), (22, 93), (73, 97), (80, 92), (90, 96)):
            painter.setBrush(QColor("#FBF8EC"))
            painter.drawEllipse(QPointF(x, y), 1.3, 1.0)
            painter.setBrush(QColor("#E8B93F"))
            painter.drawEllipse(QPointF(x, y), 0.5, 0.4)

    finally:
        painter.restore()
