################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.160 – Pays-Bas                                                           #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


import random

from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import QColor, QLinearGradient, QPainter, QPainterPath, QPen

# 1 -- Fonction de création du dessin ------------------------------------------


def draw_netherlands_icon(
    painter: QPainter,
    centre: QPointF,
    taille: float,
):
    """Moulin, canal et champs de tulipes en perspective (zone 100 x 100)."""

    hasard = random.Random(4160)  # dessin identique à chaque affichage

    horizon = 40
    fuite = (50, horizon)  # point de fuite des rangs de tulipes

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

    def disque(x, y, rx, ry, couleur):
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor(couleur))
        painter.drawEllipse(QPointF(x, y), rx, ry)

    def nuage(x, y, s):
        for dx, dy, r in ((0, 0, 5), (5, -2, 6), (11, 0, 5), (5.5, 1.8, 7)):
            disque(x + dx * s, y + dy * s, r * s * 1.2, r * s * 0.7, "#FFFFFF")

    def tulipe(x, y, s, couleur, ombre):
        """Grande tulipe de premier plan (y = pied de la tige)."""
        trait(x, y, x, y - 16 * s, "#4F8A3F", 1.3 * s)
        remplir(
            forme(
                (x, y - 2 * s),
                (x - 9 * s, y - 8 * s, x - 7 * s, y - 20 * s),
                (x - 3 * s, y - 9 * s, x, y - 2 * s),
            ),
            "#5E9A47",
        )
        remplir(
            forme(
                (x, y - 2 * s),
                (x + 9 * s, y - 7 * s, x + 6 * s, y - 17 * s),
                (x + 3 * s, y - 8 * s, x, y - 2 * s),
            ),
            "#437A38",
        )
        h = y - 16 * s
        remplir(
            forme(
                (x - 4.6 * s, h - 6 * s),
                (x - 5.5 * s, h + 3 * s, x, h + 4 * s),
                (x + 5.5 * s, h + 3 * s, x + 4.6 * s, h - 6 * s),
                (x + 2.4 * s, h - 3.6 * s),
                (x, h - 7.5 * s),
                (x - 2.4 * s, h - 3.6 * s),
            ),
            couleur,
        )
        remplir(
            forme(
                (x + 0.5 * s, h - 6 * s),
                (x + 4.6 * s, h - 6 * s),
                (x + 5.5 * s, h + 3 * s, x, h + 4 * s),
                (x + 3 * s, h, x + 0.5 * s, h - 6 * s),
            ),
            ombre,
        )

    def moulin(cx, pied, s, rotation):
        """Moulin à pivot : corps conique, calotte, ailes à treillis."""
        painter.save()
        painter.translate(cx, pied)
        painter.scale(s, s)

        # Corps conique en briques : face éclairée à gauche, ombre à droite
        remplir(forme((-9, 0), (-5.2, -22), (0.5, -23), (0.5, 0)), "#BE6D4E")
        remplir(forme((0.5, -23), (5.2, -22), (9, 0), (0.5, 0)), "#8D4B3B")
        for k in range(1, 6):
            y = -k * 3.6
            demi = 9 - (9 - 5.2) * (-y) / 22
            trait(-demi, y, 0.5, y - 0.4, "#9E573F", 0.22)
            trait(0.5, y - 0.4, demi, y, "#6B3A30", 0.22)

        # Galerie, porte et fenêtre
        remplir(forme((-9.8, -7.4), (9.8, -7.4), (9, -6), (-9, -6)), "#4B3A33")
        remplir(
            forme((-2.3, 0), (-2.3, -3.8), (-0.8, -5.2, 0.7, -3.8), (0.7, 0)), "#4A352C"
        )
        remplir(
            forme((-1.5, -13.5), (-1.5, -16), (0, -17.2, 1.5, -16), (1.5, -13.5)),
            "#E9D8A6",
        )

        # Calotte pointue (toit pivotant)
        remplir(forme((-6.1, -22), (0.5, -31), (0.5, -22.6)), "#50433C")
        remplir(forme((0.5, -31), (6, -22), (0.5, -22.6)), "#352B28")
        trait(-6.4, -22, 6.4, -22, "#E5D3A8", 0.8)

        # Ailes à treillis, vues de face
        moyeu = (0.5, -24.5)
        painter.translate(*moyeu)
        for k in range(4):
            painter.save()
            painter.rotate(rotation + 90 * k)
            trait(1, 0, 25, 0, "#5B4034", 0.8)
            painter.setPen(QPen(QColor("#5B4034"), 0.35))
            painter.setBrush(QColor(246, 236, 210, 215))
            painter.drawRect(QRectF(6.5, 0.7, 18, 4.6))
            for i in range(1, 9):
                x = 6.5 + i * 2
                painter.drawLine(QPointF(x, 0.7), QPointF(x, 5.3))
            painter.drawLine(QPointF(6.5, 3), QPointF(24.5, 3))
            painter.setPen(Qt.PenStyle.NoPen)
            painter.restore()
        disque(0, 0, 1.9, 1.9, "#E0BA6C")
        disque(0, 0, 0.9, 0.9, "#6B4A36")
        painter.restore()

    painter.save()

    try:

        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        # 1.1 -- Ciel et nuages
        painter.fillRect(
            QRectF(0, 0, 100, 100),
            degrade(0, horizon + 4, "#6BA8D8", "#BFE0F0", "#F9F1DC"),
        )
        nuage(60, 12, 1.3)
        nuage(7, 24, 1.0)
        nuage(80, 27, 0.8)

        # 1.2 -- Horizon : haie d'arbres et moulin lointain
        remplir(
            forme(
                (0, horizon + 4),
                (0, horizon - 1),
                (12, horizon - 3),
                (24, horizon - 1),
                (40, horizon - 3),
                (58, horizon - 1),
                (74, horizon - 4),
                (88, horizon - 1),
                (100, horizon - 3),
                (100, horizon + 4),
            ),
            "#5E8A5B",
        )
        for x in range(2, 100, 7):
            disque(x + hasard.uniform(-1, 1), horizon - 1.5, 3.6, 3.4, "#4D7A4F")
            disque(x - 1 + hasard.uniform(-1, 1), horizon - 2.4, 1.9, 1.7, "#79A367")
        moulin(80, horizon + 1, 0.3, 28)

        # 1.3 -- Canal étroit et berge herbeuse
        remplir(
            forme((0, horizon + 3), (100, horizon + 3), (100, 49), (0, 49)),
            degrade(horizon + 3, 49, "#BCDDE6", "#5E9DB8"),
        )
        for x1, x2, y in ((6, 20, 45.5), (38, 56, 47), (64, 84, 44.5), (24, 33, 48)):
            trait(x1, y, x2, y, "#E7F4F4", 0.5)
        remplir(
            forme((0, 48.5), (100, 48.5), (100, 59), (0, 59)),
            degrade(48, 59, "#8DB35E", "#6D9A4B"),
        )
        remplir(forme((0, 48.5), (100, 48.5), (100, 49.8), (0, 49.8)), "#C9B98A")

        # 1.4 -- Grand moulin sur la berge
        remplir(
            forme((20, 56.5), (40, 56.5), (44, 58.5), (16, 58.5)),
            QColor(60, 90, 50, 110),
        )
        moulin(30, 56, 0.85, 22)

        # 1.5 -- Champs de tulipes : bandes qui fuient vers l'horizon
        couleurs = [
            "#D9363E",
            "#F2C230",
            "#E9729B",
            "#F6F0E4",
            "#EE7F2D",
            "#8C4A9C",
            "#D9363E",
            "#F2C230",
            "#E9729B",
            "#F6F0E4",
            "#EE7F2D",
            "#8C4A9C",
        ]

        def x_a(xb, y):  # abscisse d'une ligne de fuite à la hauteur y
            return fuite[0] + (xb - fuite[0]) * (y - fuite[1]) / (100 - fuite[1])

        haut_champ, largeur_bande = 59, 34
        for i, hex_c in enumerate(couleurs):
            xb = -105 + i * largeur_bande
            bande = forme(
                (x_a(xb, haut_champ), haut_champ),
                (x_a(xb + largeur_bande, haut_champ), haut_champ),
                (xb + largeur_bande, 100),
                (xb, 100),
            )
            remplir(bande, hex_c)

            # Rangs de tulipes : lignes vertes fines et fleurs qui grossissent
            painter.save()
            painter.setClipPath(bande, Qt.ClipOperation.IntersectClip)
            for r in range(5):
                xr = xb + (r + 0.5) * largeur_bande / 5
                trait(
                    x_a(xr, haut_champ),
                    haut_champ,
                    xr,
                    100,
                    "#5C8D43",
                    0.18 + 0.1 * (r == 0),
                )
            y = haut_champ + 1
            pas = 1.4
            while y < 100:
                for r in range(5):
                    xr = xb + (r + 0.5) * largeur_bande / 5
                    xx = x_a(xr, y)
                    rayon = 0.35 + (y - haut_champ) * 0.045
                    disque(xx, y, rayon, rayon * 0.7, QColor(hex_c).darker(118).name())
                    disque(
                        xx - rayon * 0.2,
                        y - rayon * 0.3,
                        rayon * 0.6,
                        rayon * 0.45,
                        QColor(hex_c).lighter(122).name(),
                    )
                y += pas
                pas *= 1.13
            painter.restore()

        # Brume légère sur le champ éloigné
        g = QLinearGradient(0, 59, 0, 72)
        g.setColorAt(0, QColor(249, 241, 220, 190))
        g.setColorAt(1, QColor(249, 241, 220, 0))
        painter.fillRect(QRectF(0, 59, 100, 13), g)

        # 1.6 -- Drapeau néerlandais sur son mât, au bord du canal
        trait(90, 58, 90, 34, "#6B5A4A", 0.9)
        disque(90, 33.4, 0.9, 0.9, "#E4B84F")
        for k, couleur in enumerate(("#AE1C28", "#FFFFFF", "#21468B")):
            y = 35 + k * 3.2
            remplir(
                forme(
                    (90.4, y),
                    (93, y - 0.8, 95.5, y + 0.6),
                    (98, y + 1.2, 99.5, y + 0.4),
                    (99.5, y + 3.6),
                    (98, y + 4.4, 95.5, y + 3.8),
                    (93, y + 2.4, 90.4, y + 3.2),
                ),
                couleur,
            )

        # 1.7 -- Tulipes de premier plan
        tulipe(10, 100, 1.2, "#D9363E", "#9E1F2D")
        tulipe(20, 102, 0.95, "#F2C230", "#C8921C")
        tulipe(90, 101, 1.25, "#E9729B", "#B84A74")
        tulipe(79, 103, 0.95, "#D9363E", "#9E1F2D")

    finally:
        painter.restore()
