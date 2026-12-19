################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.231 – Taïwan                                                             #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------

from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import (
    QBrush,
    QColor,
    QLinearGradient,
    QPainter,
    QPainterPath,
    QPen,
    QRadialGradient,
)

# 1 -- Fonction de création du dessin ------------------------------------------


def draw_taiwan_icon(painter: QPainter, centre: QPointF, taille: float):
    """Dalongdong Bao'an Temple, Taipei (dessin vectoriel dans une zone 100 x 100)."""

    def forme(depart, *segments):
        """Contour fermé : (x, y) = droite ; (cx, cy, x, y) = courbe quadratique."""
        path = QPainterPath(QPointF(*depart))
        for segment in segments:
            if len(segment) == 2:
                path.lineTo(QPointF(*segment))
            else:
                path.quadTo(
                    QPointF(segment[0], segment[1]),
                    QPointF(segment[2], segment[3]),
                )
        path.closeSubpath()
        return path

    def degrade_vertical(y1, y2, *couleurs):
        gradient = QLinearGradient(0, y1, 0, y2)
        dernier = len(couleurs) - 1
        for i, couleur in enumerate(couleurs):
            gradient.setColorAt(i / dernier, QColor(couleur))
        return gradient

    def degrade_horizontal(x1, x2, *couleurs):
        gradient = QLinearGradient(x1, 0, x2, 0)
        dernier = len(couleurs) - 1
        for i, couleur in enumerate(couleurs):
            gradient.setColorAt(i / dernier, QColor(couleur))
        return gradient

    def remplir(path, couleur, contour=None, epaisseur=0.4):
        brosse = (
            QBrush(QColor(couleur)) if isinstance(couleur, str) else QBrush(couleur)
        )
        if contour is None:
            painter.setPen(Qt.PenStyle.NoPen)
        else:
            painter.setPen(QPen(QColor(contour), epaisseur))
        painter.setBrush(brosse)
        painter.drawPath(path)
        painter.setPen(Qt.PenStyle.NoPen)

    def trait(p1, p2, couleur, epaisseur=0.5, arrondi=True):
        pen = QPen(QColor(couleur), epaisseur)
        if arrondi:
            pen.setCapStyle(Qt.PenCapStyle.RoundCap)
            pen.setJoinStyle(Qt.PenJoinStyle.RoundJoin)
        painter.setPen(pen)
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawLine(QPointF(*p1), QPointF(*p2))
        painter.setPen(Qt.PenStyle.NoPen)

    def courbe(depart, controle, arrivee, couleur, epaisseur=0.5):
        path = QPainterPath(QPointF(*depart))
        path.quadTo(QPointF(*controle), QPointF(*arrivee))
        pen = QPen(QColor(couleur), epaisseur)
        pen.setCapStyle(Qt.PenCapStyle.RoundCap)
        pen.setJoinStyle(Qt.PenJoinStyle.RoundJoin)
        painter.strokePath(path, pen)

    def disque(x, y, rx, ry, couleur, contour=None, epaisseur=0.3):
        painter.setBrush(QBrush(QColor(couleur)))
        if contour is None:
            painter.setPen(Qt.PenStyle.NoPen)
        else:
            painter.setPen(QPen(QColor(contour), epaisseur))
        painter.drawEllipse(QPointF(x, y), rx, ry)
        painter.setPen(Qt.PenStyle.NoPen)

    def halo(x, y, rayon, couleur, alpha=150):
        centre_gradient = QRadialGradient(x, y, rayon)
        couleur_centre = QColor(couleur)
        couleur_centre.setAlpha(alpha)
        centre_gradient.setColorAt(0, couleur_centre)
        couleur_bord = QColor(couleur)
        couleur_bord.setAlpha(0)
        centre_gradient.setColorAt(1, couleur_bord)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QBrush(centre_gradient))
        painter.drawEllipse(QPointF(x, y), rayon, rayon)

    def dragon_ceramique(x, y, echelle=1.0, miroir=False, couleur="#23877D"):
        """Petit dragon stylisé en céramique, destiné aux crêtes du toit."""
        signe = -1 if miroir else 1

        def point(dx, dy):
            return x + signe * dx * echelle, y + dy * echelle

        # Corps sinueux et queue relevée.
        courbe(
            point(-3.8, 1.0),
            point(-2.2, -2.0),
            point(-0.2, -0.5),
            couleur,
            0.8 * echelle,
        )
        courbe(
            point(-0.2, -0.5),
            point(1.2, 1.0),
            point(2.4, -1.5),
            couleur,
            0.75 * echelle,
        )
        courbe(
            point(-3.8, 1.0),
            point(-4.8, -0.2),
            point(-4.4, -1.8),
            couleur,
            0.55 * echelle,
        )

        # Tête, museau, cornes et petite patte.
        hx, hy = point(2.7, -1.65)
        disque(hx, hy, 0.9 * echelle, 0.65 * echelle, couleur)
        trait(point(3.1, -2.0), point(3.8, -2.9), couleur, 0.42 * echelle)
        trait(point(2.5, -2.1), point(2.3, -3.0), couleur, 0.42 * echelle)
        trait(point(3.35, -1.35), point(4.0, -1.0), couleur, 0.35 * echelle)
        trait(point(0.9, 0.1), point(1.1, 1.1), couleur, 0.4 * echelle)
        disque(*point(3.0, -1.8), 0.12 * echelle, 0.12 * echelle, "#F8E7B5")

    def tuile_toit(y, x_gauche, x_droite, couleur="#E7C99A", pas=2.7):
        """Lignes de tuiles légèrement cintrées sur la pente du toit."""
        courbe(
            (x_gauche, y),
            ((x_gauche + x_droite) / 2, y + 1.0),
            (x_droite, y),
            couleur,
            0.34,
        )
        x = x_gauche + 1.0
        while x < x_droite - 0.5:
            trait((x, y - 0.4), (x + 0.25, y + 0.55), couleur, 0.22)
            x += pas

    def colonne_pierre(x, haut=63.5, bas=87.5):
        """Colonne de pierre sculptée d'un dragon, inspirée des colonnes du temple."""
        largeur = 3.2
        # Chapiteau et base en pierre claire.
        remplir(
            forme(
                (x - 2.4, haut),
                (x + 2.4, haut),
                (x + 2.0, haut + 1.9),
                (x - 2.0, haut + 1.9),
            ),
            degrade_vertical(haut, haut + 2, "#E6DCC6", "#8E887A"),
        )
        remplir(
            forme(
                (x - 2.0, haut + 1.4),
                (x + 2.0, haut + 1.4),
                (x + largeur / 2, bas - 1.0),
                (x - largeur / 2, bas - 1.0),
            ),
            degrade_horizontal(x - 2, x + 2, "#77796F", "#D8D0BC", "#77796F"),
            "#5C625E",
            0.25,
        )
        remplir(
            forme(
                (x - 2.1, bas - 1.4),
                (x + 2.1, bas - 1.4),
                (x + 2.5, bas),
                (x - 2.5, bas),
            ),
            degrade_vertical(bas - 1.5, bas, "#D7CFBD", "#77766D"),
        )
        # Dragon gravé : une ligne sinueuse et quelques petites écailles.
        courbe(
            (x - 0.7, haut + 5),
            (x + 1.0, haut + 7),
            (x - 0.6, haut + 10),
            "#4E7771",
            0.55,
        )
        courbe(
            (x - 0.6, haut + 10),
            (x - 1.2, haut + 13),
            (x + 0.7, haut + 15.5),
            "#4E7771",
            0.55,
        )
        courbe(
            (x + 0.7, haut + 15.5),
            (x + 1.2, haut + 18),
            (x - 0.3, bas - 4.0),
            "#4E7771",
            0.5,
        )
        disque(x - 0.6, haut + 5.2, 0.55, 0.45, "#607E75")
        trait((x - 0.7, haut + 5), (x - 1.4, haut + 4.2), "#607E75", 0.35)
        trait((x - 0.7, haut + 5), (x + 0.1, haut + 4.0), "#607E75", 0.35)
        for dy in (8, 11, 14, 17):
            trait((x - 1.0, haut + dy), (x - 0.35, haut + dy + 0.4), "#B7A77F", 0.22)

    def lanterne(x, y, echelle=1.0):
        """Lanterne rouge et or suspendue sous l'avant-toit."""
        trait((x, y - 4 * echelle), (x, y - 2.6 * echelle), "#6D3826", 0.5 * echelle)
        remplir(
            forme(
                (x - 1.0 * echelle, y - 2.4 * echelle),
                (x + 1.0 * echelle, y - 2.4 * echelle),
                (x + 1.35 * echelle, y - 0.2 * echelle),
                (x + 0.65 * echelle, y + 1.7 * echelle),
                (x - 0.65 * echelle, y + 1.7 * echelle),
                (x - 1.35 * echelle, y - 0.2 * echelle),
            ),
            degrade_vertical(y - 2.5 * echelle, y + 2 * echelle, "#E85D37", "#A92C24"),
            "#F2C46C",
            0.25 * echelle,
        )
        trait(
            (x - 1.1 * echelle, y - 1.7 * echelle),
            (x + 1.1 * echelle, y - 1.7 * echelle),
            "#EFCB7D",
            0.3 * echelle,
        )
        trait((x, y + 1.7 * echelle), (x, y + 3.0 * echelle), "#C98A3C", 0.35 * echelle)

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        # 1.1 -- Fond : ciel clair et lumière chaude de fin d'après-midi.
        painter.fillRect(
            QRectF(0, 0, 100, 100),
            QBrush(degrade_vertical(0, 100, "#91B9D2", "#E8D6BC", "#C6B9A3")),
        )
        halo(50, 37, 45, "#FFF0C9", 85)
        disque(14, 17, 0.65, 0.65, "#FFF4D8")
        disque(84, 11, 0.45, 0.45, "#FFF4D8")
        courbe((3, 29), (13, 26), (22, 29), QColor(255, 255, 255, 90), 0.5)
        courbe((76, 24), (86, 21), (96, 25), QColor(255, 255, 255, 85), 0.45)

        # 1.2 -- Cour et mur d'enceinte en arrière-plan.
        remplir(
            forme((0, 62), (9, 59), (18, 61), (18, 88), (0, 91)),
            degrade_vertical(60, 92, "#C6B9A4", "#887E70"),
        )
        remplir(
            forme((82, 61), (92, 59), (100, 63), (100, 91), (82, 88)),
            degrade_vertical(60, 92, "#C6B9A4", "#887E70"),
        )
        trait((0, 91), (100, 91), "#716B61", 0.65)

        # 1.3 -- Corps du bâtiment derrière la galerie.
        remplir(
            forme((8, 54), (92, 54), (92, 88), (8, 88)),
            degrade_vertical(54, 89, "#E4D7BD", "#B9A98E"),
            "#75624F",
            0.45,
        )
        # Panneaux muraux latéraux et fenêtres circulaires ajourées.
        for x in (21, 67):
            remplir(
                forme((x, 65), (x + 12, 65), (x + 12, 84), (x, 84)),
                "#C8B99D",
                "#7C6955",
                0.45,
            )
            disque(x + 6, 74.5, 3.6, 3.6, "#6D4130", "#E3C58D", 0.65)
            disque(x + 6, 74.5, 2.75, 2.75, "#D5C6A7", "#6F4935", 0.35)
            trait((x + 3.5, 72), (x + 8.5, 77), "#77523A", 0.45)
            trait((x + 8.5, 72), (x + 3.5, 77), "#77523A", 0.45)
            trait((x + 6, 71.2), (x + 6, 77.8), "#77523A", 0.4)
            trait((x + 2.8, 74.5), (x + 9.2, 74.5), "#77523A", 0.4)

        # 1.4 -- Grande toiture supérieure : tuiles et ligne de faîtage.
        toiture_haute = forme(
            (5, 34.8),
            (13, 32.5, 19, 28.5),
            (30, 21.7, 42, 20.2),
            (50, 17.7, 58, 20.2),
            (70, 21.7, 81, 28.5),
            (87, 32.5, 95, 34.8),
            (92, 41.5),
            (50, 38.3),
            (8, 41.5),
        )
        remplir(
            toiture_haute,
            degrade_vertical(18, 42, "#B86F43", "#D69A61", "#80533C"),
            "#68442F",
            0.55,
        )
        # Rangées de tuiles courbes, de plus en plus larges vers les avant-toits.
        for y, gauche, droite in (
            (22.5, 42, 58),
            (24.5, 34, 66),
            (26.5, 26, 74),
            (28.5, 20, 80),
            (30.5, 15, 85),
            (32.5, 11, 89),
            (34.5, 8, 92),
        ):
            tuile_toit(y, gauche, droite, "#F0D8AD", 2.8)
        # Liserés de tuiles vernissées vert jade sur les rives.
        courbe((6.5, 35), (50, 41.1), (93.5, 35), "#356F67", 1.55)
        courbe((7.5, 36.2), (50, 42.0), (92.5, 36.2), "#E7C17D", 0.55)
        # Petites extrémités rondes des tuiles d'avant-toit.
        for x in range(10, 92, 3):
            y = 40.1 - abs(50 - x) * 0.055
            disque(x, y, 0.65, 0.48, "#6C9A84", "#E8C88C", 0.18)

        # 1.5 -- Crête supérieure : dragons, perles et petit ornement central.
        trait((12, 30.2), (88, 30.2), "#594332", 0.55)
        dragon_ceramique(21.2, 23.8, 1.15, False, "#278A82")
        dragon_ceramique(78.8, 23.8, 1.15, True, "#278A82")
        # Petite flamme/perle centrale et son support.
        remplir(
            forme((47.2, 19.8), (50, 13.8), (52.8, 19.8), (51.4, 21.2), (48.6, 21.2)),
            degrade_vertical(14, 22, "#E9C36F", "#B94B35"),
            "#75503B",
            0.3,
        )
        disque(50, 15.2, 1.1, 1.1, "#F4D887", "#9C5B37", 0.25)
        trait((50, 16.4), (50, 20.5), "#F2D18B", 0.45)

        # 1.6 -- Frise entre les deux niveaux de toiture : céramique jiannian.
        remplir(
            forme((10, 41.1), (90, 41.1), (88, 47.6), (12, 47.6)),
            degrade_vertical(41, 48, "#244D4A", "#173D3E"),
            "#6F4A35",
            0.45,
        )
        # Motifs répétitifs de mosaïque : alternance jade, ivoire, rouge et or.
        couleurs_mosaique = ("#D7B66D", "#4D9A87", "#E2D0A5", "#B84B3C", "#6D9E91")
        for i, x in enumerate(range(15, 87, 4)):
            couleur = couleurs_mosaique[i % len(couleurs_mosaique)]
            remplir(
                forme((x, 42.3), (x + 1.6, 43.1), (x, 45.5), (x - 1.6, 43.1)),
                couleur,
                "#D7B66D",
                0.15,
            )
        # Médaillon central de la frise.
        disque(50, 44.1, 2.2, 2.2, "#D4A64E", "#F0D99E", 0.35)
        disque(50, 44.1, 1.2, 1.2, "#276B62", "#F0D99E", 0.25)
        # Supports en bois sculpté sous la toiture.
        for x in (17, 29, 41, 59, 71, 83):
            remplir(
                forme(
                    (x - 1.5, 47.3),
                    (x + 1.5, 47.3),
                    (x + 2.1, 50.1),
                    (x, 48.8),
                    (x - 2.1, 50.1),
                ),
                degrade_vertical(47, 51, "#D6A75F", "#70412F"),
                "#4E382B",
                0.22,
            )

        # 1.7 -- Toiture inférieure : second avant-toit caractéristique.
        toiture_basse = forme(
            (2.5, 54.2),
            (12, 52.3, 20, 49.4),
            (31, 45.8, 42, 45.2),
            (50, 43.8, 58, 45.2),
            (69, 45.8, 80, 49.4),
            (88, 52.3, 97.5, 54.2),
            (94, 60.2),
            (50, 56.9),
            (6, 60.2),
        )
        remplir(
            toiture_basse,
            degrade_vertical(44, 61, "#A95D3D", "#D49A62", "#704432"),
            "#593B2D",
            0.55,
        )
        for y, gauche, droite in (
            (46.5, 43, 57),
            (48.2, 34, 66),
            (49.8, 25, 75),
            (51.4, 17, 83),
            (53.0, 10, 90),
            (54.5, 6, 94),
        ):
            tuile_toit(y, gauche, droite, "#E8CDA0", 2.65)
        courbe((3.5, 54.3), (50, 60.2), (96.5, 54.3), "#2F7067", 1.7)
        courbe((5.5, 55.7), (50, 61.2), (94.5, 55.7), "#E8C27B", 0.55)
        for x in range(7, 95, 3):
            y = 58.2 - abs(50 - x) * 0.055
            disque(x, y, 0.62, 0.43, "#79A08B", "#E9C989", 0.16)

        # Dragons plus petits aux deux angles du deuxième toit.
        dragon_ceramique(10.5, 51.2, 0.72, False, "#2C887E")
        dragon_ceramique(89.5, 51.2, 0.72, True, "#2C887E")

        # 1.8 -- Entablement et charpente peinte sous les avant-toits.
        remplir(
            forme((9, 59.4), (91, 59.4), (91, 64.4), (9, 64.4)),
            degrade_vertical(59, 65, "#6F3028", "#3C2927"),
            "#382A24",
            0.45,
        )
        remplir(forme((10, 59.3), (90, 59.3), (90, 60.5), (10, 60.5)), "#D2A653")
        remplir(forme((10, 63.2), (90, 63.2), (90, 64.5), (10, 64.5)), "#244E4A")
        for x in range(13, 89, 5):
            remplir(
                forme((x, 60.7), (x + 2.3, 60.7), (x + 2.3, 62.7), (x, 62.7)),
                "#A94C36" if x % 2 else "#398276",
                "#D7B46F",
                0.18,
            )
        # Petites consoles sculptées, sous le bandeau.
        for x in (15, 25, 35, 45, 55, 65, 75, 85):
            remplir(
                forme(
                    (x - 1.5, 64.2),
                    (x + 1.5, 64.2),
                    (x + 1.0, 67.2),
                    (x, 66.2),
                    (x - 1.0, 67.2),
                ),
                "#9C5C37",
                "#E1B96E",
                0.22,
            )

        # 1.9 -- Façade : panneaux de bois, trois portes centrales et ailes latérales.
        remplir(
            forme((9, 64.5), (91, 64.5), (91, 87.8), (9, 87.8)),
            degrade_vertical(64, 89, "#D9C7A7", "#AFA087"),
            "#655344",
            0.45,
        )
        # Bandeau supérieur en bois laqué.
        remplir(
            forme((28, 64.8), (72, 64.8), (72, 68), (28, 68)),
            degrade_vertical(65, 68, "#9D3F2F", "#542B26"),
            "#D4AB65",
            0.35,
        )
        for x in (30, 40, 50, 60, 70):
            trait((x, 65.2), (x, 67.6), "#E1BD79", 0.28)

        # Trois vantaux centraux, séparés par des montants fins.
        for x1, x2 in ((33, 44.2), (44.4, 55.6), (55.8, 67)):
            remplir(
                forme((x1, 68), (x2, 68), (x2, 86.8), (x1, 86.8)),
                degrade_horizontal(x1, x2, "#4B302A", "#7B3A2D", "#432A25"),
                "#D3AE6A",
                0.42,
            )
            # Cadre intérieur et panneaux moulurés.
            remplir(
                forme(
                    (x1 + 1.0, 69.2),
                    (x2 - 1.0, 69.2),
                    (x2 - 1.0, 76.2),
                    (x1 + 1.0, 76.2),
                ),
                "#59352C",
                "#B98B51",
                0.28,
            )
            remplir(
                forme(
                    (x1 + 1.0, 77.2),
                    (x2 - 1.0, 77.2),
                    (x2 - 1.0, 85.7),
                    (x1 + 1.0, 85.7),
                ),
                "#6B392C",
                "#B98B51",
                0.28,
            )
            # Lignes verticales et clous décoratifs.
            for k in range(1, 4):
                xx = x1 + k * (x2 - x1) / 4
                trait((xx, 78), (xx, 85.2), "#A96D43", 0.26)
            for xx in (x1 + 1.8, x2 - 1.8):
                disque(xx, 73.1, 0.28, 0.28, "#E5C47E")
                disque(xx, 81.4, 0.28, 0.28, "#E5C47E")
        # Anneaux de tirage sur les deux vantaux centraux.
        for x in (43.1, 56.9):
            disque(x, 78.1, 0.75, 0.75, "#D9B66F", "#6B412C", 0.22)
            disque(x, 78.1, 0.25, 0.25, "#68402C")

        # Panneaux latéraux de bois rouge, en retrait derrière les colonnes.
        for x in (10, 72):
            remplir(
                forme((x, 68), (x + 8, 68), (x + 8, 86.7), (x, 86.7)),
                degrade_horizontal(x, x + 8, "#6A382B", "#9A4A32"),
                "#6B503D",
                0.35,
            )
            for xx in (x + 2, x + 4, x + 6):
                trait((xx, 69), (xx, 85.8), "#D0A15C", 0.3)

        # 1.10 -- Colonnes de pierre sculptées de dragons.
        for x in (18, 32, 68, 82):
            colonne_pierre(x)

        # Colonnettes rouges intérieures et bases décorées.
        for x in (28.5, 71.5):
            remplir(
                forme(
                    (x - 1.0, 65.2), (x + 1.0, 65.2), (x + 0.9, 87.3), (x - 0.9, 87.3)
                ),
                degrade_horizontal(x - 1, x + 1, "#78372C", "#C46A43", "#713128"),
                "#583B2C",
                0.2,
            )
            remplir(
                forme((x - 1.8, 86.6), (x + 1.8, 86.6), (x + 2.0, 88), (x - 2.0, 88)),
                "#C5B28D",
            )

        # Lanterne rouge suspendue de part et d'autre des portes.
        lanterne(37.0, 66.9, 0.72)
        lanterne(63.0, 66.9, 0.72)

        # 1.11 -- Socle en pierre et marches de l'entrée.
        remplir(
            forme((7, 87.4), (93, 87.4), (95, 90.2), (5, 90.2)),
            degrade_vertical(87, 91, "#D4C8B0", "#817A6D"),
            "#625B51",
            0.45,
        )
        remplir(
            forme((37, 88.8), (63, 88.8), (67, 93.4), (33, 93.4)),
            degrade_vertical(89, 94, "#D8CFBD", "#948A78"),
            "#766D60",
            0.35,
        )
        trait((34, 90.3), (66, 90.3), "#F0E4CC", 0.45)
        trait((32, 92.4), (68, 92.4), "#6C665C", 0.35)

        # 1.12 -- Brûle-parfum en bronze dans la cour (silhouette discrète).
        trait((50, 88.4), (50, 89.2), "#68482F", 0.55)
        remplir(
            forme((47.4, 89.4), (52.6, 89.4), (52.2, 91.4), (50, 92.2), (47.8, 91.4)),
            degrade_vertical(89, 93, "#D5AC62", "#80502F"),
            "#583D2B",
            0.3,
        )
        courbe((47.6, 90.1), (45.7, 89.3), (46.4, 91.1), "#A47743", 0.55)
        courbe((52.4, 90.1), (54.3, 89.3), (53.6, 91.1), "#A47743", 0.55)
        remplir(forme((47, 92), (53, 92), (54, 92.8), (46, 92.8)), "#705039")
        trait((48, 93), (52, 93), "#D6B16C", 0.35)

        # 1.13 -- Pavage de la cour, avec lignes de fuite très légères.
        remplir(
            forme((0, 93), (100, 93), (100, 100), (0, 100)),
            degrade_vertical(93, 100, "#9C9588", "#6F6C65"),
        )
        for y in (95, 97.5):
            trait((0, y), (100, y), QColor(235, 222, 198, 100), 0.28)
        for x in (9, 25, 41, 59, 75, 91):
            trait(
                (x, 93.2), (50 + (x - 50) * 1.45, 100), QColor(235, 222, 198, 85), 0.24
            )

    finally:
        painter.restore()
