################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.242 – Turkménistan                                                       #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


import math
import random

from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import (
    QColor,
    QLinearGradient,
    QPainter,
    QPainterPath,
    QPen,
    QRadialGradient,
)

# 1 -- Fonction de création du dessin ------------------------------------------


def draw_turkmenistan_icon(painter: QPainter, centre: QPointF, taille: float):
    """Cratère de Darvaza, la « porte de l'enfer », sous la Voie lactée (100 x 100)."""

    hasard = random.Random(4242)  # dessin identique à chaque affichage

    # ------------------------------------------------------------------ outils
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

    def poly(points):
        return forme(points[0], *points[1:])

    def degrade(y1, y2, *stops):
        g = QLinearGradient(0, y1, 0, y2)
        n = len(stops) - 1
        for i, c in enumerate(stops):
            g.setColorAt(i / n, QColor(c))
        return g

    def remplir(path, couleur):
        brosse = QColor(couleur) if isinstance(couleur, str) else couleur
        painter.setPen(Qt.PenStyle.NoPen)
        painter.fillPath(path, brosse)

    def trait(p1, p2, couleur, epaisseur):
        pen = QPen(QColor(couleur) if isinstance(couleur, str) else couleur, epaisseur)
        pen.setCapStyle(Qt.PenCapStyle.RoundCap)
        painter.setPen(pen)
        painter.drawLine(QPointF(*p1), QPointF(*p2))
        painter.setPen(Qt.PenStyle.NoPen)

    def courbe(depart, controle, arrivee, couleur, epaisseur):
        path = QPainterPath(QPointF(*depart))
        path.quadTo(*controle, *arrivee)
        pen = QPen(QColor(couleur) if isinstance(couleur, str) else couleur, epaisseur)
        pen.setCapStyle(Qt.PenCapStyle.RoundCap)
        painter.strokePath(path, pen)

    def disque(x, y, rx, ry, couleur):
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(couleur if isinstance(couleur, QColor) else QColor(couleur))
        painter.drawEllipse(QPointF(x, y), rx, ry)

    def halo(x, y, rx, ry, couleur, alpha=200):
        painter.save()
        painter.translate(x, y)
        painter.scale(1, ry / rx)
        g = QRadialGradient(0, 0, rx)
        c = QColor(couleur)
        c.setAlpha(alpha)
        g.setColorAt(0, c)
        c2 = QColor(couleur)
        c2.setAlpha(0)
        g.setColorAt(1, c2)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(g)
        painter.drawEllipse(QPointF(0, 0), rx, rx)
        painter.restore()

    def flamme(x, y, h, l, balancement=0.0):
        """Langue de feu : trois couches, du rouge sombre au cœur blanc-jaune."""
        halo(x, y - h * 0.4, l * 2.4, h * 0.9, "#FF8A2A", 110)
        for k, (echelle, couleur) in enumerate(
            ((1.0, "#C8321A"), (0.84, "#F0661E"), (0.62, "#FFB236"), (0.38, "#FFE9A0"))
        ):
            hh, ll = h * echelle, l * echelle
            dec = balancement * echelle
            remplir(
                forme(
                    (x - ll / 2, y),
                    (x - ll * 0.75, y - hh * 0.5, x + dec * 0.4, y - hh),
                    (
                        x + ll * 0.2,
                        y - hh * 0.55,
                        x + ll * 0.55 + dec * 0.2,
                        y - hh * 0.62,
                    ),
                    (x + ll * 0.8, y - hh * 0.3, x + ll / 2, y),
                ),
                couleur,
            )

    def silhouette(x, y, h, coude=False):
        """Silhouette humaine debout, de profil, éclairée par en dessous."""
        c = "#0F0A14"
        disque(x, y - h * 0.9, h * 0.1, h * 0.11, c)
        remplir(
            poly(
                [
                    (x - h * 0.13, y - h * 0.8),
                    (x + h * 0.13, y - h * 0.8),
                    (x + h * 0.15, y - h * 0.42),
                    (x - h * 0.15, y - h * 0.42),
                ]
            ),
            c,
        )
        remplir(
            poly(
                [
                    (x - h * 0.12, y - h * 0.44),
                    (x - h * 0.02, y - h * 0.44),
                    (x - h * 0.05, y),
                    (x - h * 0.13, y),
                ]
            ),
            c,
        )
        remplir(
            poly(
                [
                    (x + h * 0.02, y - h * 0.44),
                    (x + h * 0.12, y - h * 0.44),
                    (x + h * 0.13, y),
                    (x + h * 0.05, y),
                ]
            ),
            c,
        )
        if coude:
            trait((x + h * 0.1, y - h * 0.72), (x + h * 0.3, y - h * 0.86), c, h * 0.07)
        trait(
            (x - h * 0.14, y - h * 0.38),
            (x + h * 0.14, y - h * 0.38),
            QColor(255, 140, 60, 90),
            0.2,
        )

    def yourte(x, y, s):
        """Petite yourte turkmène, un peu éclairée."""
        remplir(
            forme(
                (x - 4 * s, y),
                (x - 4 * s, y - 2.6 * s),
                (x + 4 * s, y - 2.6 * s),
                (x + 4 * s, y),
            ),
            "#1A1220",
        )
        remplir(
            forme(
                (x - 4.4 * s, y - 2.6 * s),
                (x - 2 * s, y - 6.2 * s, x, y - 6.4 * s),
                (x + 2 * s, y - 6.2 * s, x + 4.4 * s, y - 2.6 * s),
            ),
            "#241A2C",
        )
        remplir(
            forme(
                (x - 0.9 * s, y),
                (x - 0.9 * s, y - 1.6 * s),
                (x + 0.9 * s, y - 1.6 * s),
                (x + 0.9 * s, y),
            ),
            "#FFB04A",
        )
        halo(x, y - s, 6 * s, 3 * s, "#FF9A3A", 120)

    painter.save()

    try:

        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        cx, cy = 50, 64  # centre du cratère
        rx, ry = 48, 23  # rayon du bord, en perspective

        # 1.1 -- Nuit du Karakoum : Voie lactée et étoiles
        painter.fillRect(
            QRectF(0, 0, 100, 100),
            degrade(0, 46, "#07091C", "#141640", "#2D2058", "#5A2D5E"),
        )
        # Bande de la Voie lactée (de gauche, en bas, vers la droite, en haut)
        for _ in range(130):
            t = hasard.random()
            x = -5 + t * 112
            y = 34 - t * 36 + hasard.uniform(-1, 1) * 8
            r = hasard.uniform(3, 8)
            disque(
                x,
                y,
                r,
                r * 0.6,
                QColor(
                    *hasard.choice(((150, 130, 220), (200, 150, 210), (120, 150, 230))),
                    hasard.randint(6, 16)
                ),
            )
        for _ in range(230):
            t = hasard.random()
            if hasard.random() < 0.55:
                x = -5 + t * 112
                y = 34 - t * 36 + hasard.gauss(0, 5)
            else:
                x, y = hasard.uniform(0, 100), hasard.uniform(0, 42)
            if y < 0 or y > 41:
                continue
            a = int(hasard.uniform(90, 255) * (1 - y / 60))
            disque(x, y, 0.17, 0.17, QColor(255, 255, 255, a))
        for x, y in ((14, 8), (60, 5), (82, 14), (30, 22), (92, 4), (46, 14)):
            disque(x, y, 0.4, 0.4, "#FFFFFF")
            trait((x - 1.2, y), (x + 1.2, y), QColor(255, 255, 255, 110), 0.15)
            trait((x, y - 1.2), (x, y + 1.2), QColor(255, 255, 255, 110), 0.15)

        # 1.2 -- Lueur du feu qui monte dans le ciel
        halo(cx, 44, 56, 40, "#FF7A2A", 120)
        halo(cx, 50, 30, 18, "#FFB04A", 120)

        # 1.3 -- Dunes lointaines et campement de yourtes
        remplir(
            poly(
                [
                    (0, 46),
                    (0, 40),
                    (10, 38),
                    (20, 41),
                    (32, 38.4),
                    (44, 41.4),
                    (56, 40),
                    (68, 42),
                    (80, 38.6),
                    (92, 40.6),
                    (100, 38),
                    (100, 50),
                    (0, 50),
                ]
            ),
            degrade(38, 50, "#7A4A48", "#3A2438"),
        )
        remplir(
            poly(
                [
                    (0, 50),
                    (0, 44),
                    (14, 42.4),
                    (26, 45),
                    (40, 43),
                    (60, 44),
                    (76, 42.6),
                    (90, 45),
                    (100, 43.4),
                    (100, 54),
                    (0, 54),
                ]
            ),
            degrade(42, 54, "#523240", "#26182E"),
        )
        yourte(11, 44.4, 1.0)
        yourte(17.4, 44.8, 0.8)
        yourte(87, 43.6, 0.9)

        # 1.4 -- Fumée qui monte, éclairée par en dessous
        for x, y, r, a in (
            (44, 36, 9, 60),
            (56, 32, 11, 55),
            (50, 26, 12, 40),
            (62, 38, 7, 55),
            (38, 40, 6, 55),
        ):
            halo(x, y, r * 1.6, r, "#8A3E34", a)
        for x, y in ((50, 20), (46, 14), (54, 10)):
            halo(x, y, 9, 5, "#5A2E48", 55)

        # 1.5 -- Le cratère : bord effondré, parois en terre brûlée
        # Sol du désert tout autour du cratère
        remplir(
            poly([(0, 48), (100, 48), (100, 100), (0, 100)]),
            degrade(48, 100, "#4A2A3A", "#241626"),
        )
        pts = []
        bruit = 0.0
        for k in range(64):
            a = math.pi + math.pi * k / 63  # moitié supérieure et côtés
            bruit = bruit * 0.55 + hasard.uniform(-0.05, 0.05)
            r = 1 + bruit
            pts.append((cx + rx * r * math.cos(a), cy + ry * r * math.sin(a)))
        pts += [(100, 100), (0, 100)]
        crater = poly(pts)
        painter.save()
        painter.setClipPath(crater, Qt.ClipOperation.IntersectClip)
        g = QRadialGradient(cx, cy + 8, 52)
        g.setColorAt(0.0, QColor("#FFC24E"))
        g.setColorAt(0.22, QColor("#F0651F"))
        g.setColorAt(0.5, QColor("#9A2E24"))
        g.setColorAt(0.78, QColor("#4A2030"))
        g.setColorAt(1.0, QColor("#22142A"))
        painter.fillRect(QRectF(0, 30, 100, 70), g)
        # Strates de terre sur les parois, arrondies comme le cratère
        for k in range(6):
            f = 0.55 + k * 0.085
            path = QPainterPath()
            path.arcMoveTo(QRectF(cx - rx * f, cy - ry * f, 2 * rx * f, 2 * ry * f), 0)
            path.arcTo(QRectF(cx - rx * f, cy - ry * f, 2 * rx * f, 2 * ry * f), 0, 180)
            painter.strokePath(path, QPen(QColor(24, 10, 24, 110), 0.5))
            path2 = QPainterPath()
            path2.arcMoveTo(
                QRectF(cx - rx * f, cy - ry * f + 0.6, 2 * rx * f, 2 * ry * f), 0
            )
            path2.arcTo(
                QRectF(cx - rx * f, cy - ry * f + 0.6, 2 * rx * f, 2 * ry * f), 0, 180
            )
            painter.strokePath(path2, QPen(QColor(255, 150, 70, 70), 0.3))
        # Ravines : éboulements verticaux sur la paroi du fond
        for _ in range(34):
            a = math.pi + math.pi * hasard.uniform(0.04, 0.96)
            r0 = hasard.uniform(0.86, 0.98)
            r1 = r0 - hasard.uniform(0.1, 0.3)
            x0, y0 = cx + rx * r0 * math.cos(a), cy + ry * r0 * math.sin(a)
            x1, y1 = cx + rx * r1 * math.cos(a), cy + ry * r1 * math.sin(a)
            trait((x0, y0), (x1, y1), QColor(16, 6, 20, 120), hasard.uniform(0.3, 0.8))
            trait((x0 + 0.4, y0), (x1 + 0.4, y1), QColor(255, 140, 60, 50), 0.25)
        painter.restore()
        # Liseré incandescent sur le bord du fond
        for k in range(63):
            a, b = pts[k], pts[k + 1]
            trait(a, b, QColor(255, 128, 50, 120), 0.7)

        # 1.6 -- Visiteurs debout sur le bord du fond
        silhouette(72.4, 40.8, 6.2, coude=True)
        silhouette(75.6, 41.2, 5.6)
        silhouette(79, 41.8, 5.9)
        # Blocs de terre effondrés sur le bord
        for _ in range(26):
            a = math.pi + math.pi * hasard.uniform(0.03, 0.97)
            r = hasard.uniform(0.97, 1.05)
            x, y = cx + rx * r * math.cos(a), cy + ry * r * math.sin(a)
            w = hasard.uniform(0.8, 2.0)
            remplir(
                poly(
                    [
                        (x - w, y + 0.4),
                        (x - w * 0.4, y - w * 0.9),
                        (x + w * 0.5, y - w * 0.8),
                        (x + w, y + 0.4),
                    ]
                ),
                "#1A1020",
            )
            trait(
                (x - w * 0.6, y + 0.4),
                (x + w * 0.6, y + 0.4),
                QColor(255, 130, 60, 140),
                0.3,
            )

        # 1.7 -- Fond du cratère : braises et jets de gaz enflammé
        sol = QPainterPath()
        sol.addEllipse(QPointF(cx, cy + 6), 33, 12.6)
        sg = QRadialGradient(cx, cy + 6, 34)
        sg.setColorAt(0, QColor("#FFE690"))
        sg.setColorAt(0.4, QColor("#FFA23A"))
        sg.setColorAt(0.8, QColor("#C8421C"))
        sg.setColorAt(1, QColor("#6A2224"))
        painter.save()
        painter.setClipPath(sol)
        painter.setBrush(sg)
        painter.drawRect(QRectF(0, 40, 100, 50))
        for _ in range(110):
            a = hasard.uniform(0, 2 * math.pi)
            r = math.sqrt(hasard.random())
            x = cx + 32 * r * math.cos(a)
            y = cy + 6 + 12 * r * math.sin(a)
            disque(
                x,
                y,
                hasard.uniform(0.3, 0.9),
                hasard.uniform(0.2, 0.5),
                QColor(255, int(hasard.uniform(160, 250)), 80, 180),
            )
        painter.restore()
        # Les flammes, de l'arrière vers l'avant (plus grandes quand elles sont proches)
        tongues = []
        for _ in range(46):
            a = hasard.uniform(0, 2 * math.pi)
            r = math.sqrt(hasard.random()) * 0.94
            x = cx + 31 * r * math.cos(a)
            y = cy + 6 + 11.4 * r * math.sin(a)
            tongues.append((y, x))
        for y, x in sorted(tongues):
            t = (y - (cy - 6)) / 24
            h = 4.2 + t * 11 + hasard.uniform(0, 3)
            l = 2.0 + t * 3.6
            flamme(x, y, h, l, hasard.uniform(-1.8, 1.8) * (0.5 + t))

        # 1.8 -- Étincelles et air chaud
        for _ in range(70):
            x = hasard.gauss(cx, 14)
            y = hasard.uniform(18, 62)
            if (x - cx) ** 2 / 36**2 > 0.8:
                continue
            a = int(220 * (1 - (62 - y) / 46))
            disque(
                x,
                y,
                hasard.uniform(0.15, 0.4),
                hasard.uniform(0.15, 0.4),
                QColor(255, int(hasard.uniform(140, 230)), 60, max(a, 40)),
            )
        for k in range(5):
            y = 58 - k * 4
            courbe(
                (cx - 16 + k * 2, y),
                (cx, y - 1.4),
                (cx + 16 - k * 2, y),
                QColor(255, 180, 90, 26),
                1.2,
            )

        # 1.9 -- Bord proche du cratère, en ombre chinoise
        pente = poly(
            [
                (0, 100),
                (0, 88),
                (6, 85.4),
                (14, 87.4),
                (22, 84.6),
                (32, 86.6),
                (44, 85.4),
                (58, 87.6),
                (70, 84.8),
                (82, 86.8),
                (92, 84.6),
                (100, 86.4),
                (100, 100),
            ]
        )
        remplir(pente, degrade(84, 100, "#1A1020", "#0A060E"))
        for k, ((xa, ya), (xb, yb)) in enumerate(
            zip(
                [
                    (0, 88),
                    (6, 85.4),
                    (14, 87.4),
                    (22, 84.6),
                    (32, 86.6),
                    (44, 85.4),
                    (58, 87.6),
                    (70, 84.8),
                    (82, 86.8),
                    (92, 84.6),
                ],
                [
                    (6, 85.4),
                    (14, 87.4),
                    (22, 84.6),
                    (32, 86.6),
                    (44, 85.4),
                    (58, 87.6),
                    (70, 84.8),
                    (82, 86.8),
                    (92, 84.6),
                    (100, 86.4),
                ],
            )
        ):
            trait((xa, ya), (xb, yb), QColor(255, 120, 50, 140), 0.55)
        for _ in range(22):
            x = hasard.uniform(0, 100)
            y = 86 + hasard.uniform(0, 4) + 0.0
            w = hasard.uniform(0.8, 2.2)
            remplir(
                poly(
                    [
                        (x - w, y + 0.6),
                        (x - w * 0.3, y - w * 0.8),
                        (x + w * 0.6, y - w * 0.6),
                        (x + w, y + 0.6),
                    ]
                ),
                "#120B18",
            )
        # Touffes d'épineux du désert, en ombre chinoise
        for x, y in ((8, 87), (26, 86), (50, 88), (73, 85.6), (91, 86.4)):
            for dx, dy in (
                (-2.4, -3.0),
                (-1.0, -4.2),
                (0.4, -3.6),
                (1.8, -3.0),
                (2.8, -1.8),
            ):
                courbe(
                    (x, y),
                    (x + dx * 0.4, y + dy * 0.8),
                    (x + dx, y + dy),
                    "#0F0A14",
                    0.45,
                )
        for _ in range(30):
            x, y = hasard.uniform(0, 100), hasard.uniform(90, 99)
            disque(x, y, hasard.uniform(0.6, 1.4), hasard.uniform(0.3, 0.6), "#0D0812")

    finally:
        painter.restore()
