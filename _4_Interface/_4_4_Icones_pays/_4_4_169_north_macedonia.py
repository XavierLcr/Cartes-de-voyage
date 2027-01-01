################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.169 – Macédoine du Nord                                                  #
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


def draw_north_macedonia_icon(painter: QPainter, centre: QPointF, taille: float):
    """Église Saint-Jean de Kaneo sur le lac d'Ohrid, sous les Galičica (100 x 100)."""

    hasard = random.Random(4171)  # dessin identique à chaque affichage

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

    def degrade_x(x1, x2, *stops):
        g = QLinearGradient(x1, 0, x2, 0)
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

    def halo(x, y, rayon, couleur, alpha=200):
        g = QRadialGradient(x, y, rayon)
        c = QColor(couleur)
        c.setAlpha(alpha)
        g.setColorAt(0, c)
        c2 = QColor(couleur)
        c2.setAlpha(0)
        g.setColorAt(1, c2)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(g)
        painter.drawEllipse(QPointF(x, y), rayon, rayon)

    def drapeau(x0, y0, l, h):
        """Drapeau rouge au soleil d'or à huit rayons, qui flotte (rapport 1:2)."""

        def pt(u, v):
            return (
                x0 + u * l / 24,
                y0 + v * h / 12 + 0.6 * (u / 24) * math.sin(u * 0.5),
            )

        n = 10
        haut = [pt(24 * k / n, 0) for k in range(n + 1)]
        bas = [pt(24 - 24 * k / n, 12) for k in range(n + 1)]
        contour = poly(haut + bas)
        remplir(contour, "#D82126")

        painter.save()
        painter.setClipPath(contour, Qt.ClipOperation.IntersectClip)
        for k in range(8):
            ang = k * math.pi / 4
            c, s = math.cos(ang), math.sin(ang)
            jusqu_au_bord = min(
                12 / abs(c) if abs(c) > 1e-6 else 99,
                6 / abs(s) if abs(s) > 1e-6 else 99,
            )
            nx, ny = -s, c
            gauche, droite = [], []
            for j in range(7):
                t = j / 6
                r = 3.0 + (jusqu_au_bord + 1 - 3.0) * t
                w = 0.7 + 1.6 * t
                gauche.append(pt(12 + c * r + nx * w, 6 + s * r + ny * w))
                droite.append(pt(12 + c * r - nx * w, 6 + s * r - ny * w))
            remplir(poly(gauche + droite[::-1]), "#F8E92E")
        cx_, cy_ = pt(12, 6)
        u = l / 24
        disque(cx_, cy_, 3.5 * u, 3.5 * u, "#F8E92E")
        disque(cx_, cy_, 2.7 * u, 2.7 * u, "#D82126")
        disque(cx_, cy_, 2.1 * u, 2.1 * u, "#F8E92E")
        painter.restore()

    def barque(x, y, s, coque, bande, pecheur=False):
        """Barque en bois du lac, vue de profil, proue à gauche."""
        painter.save()
        painter.translate(x, y)
        painter.scale(s, s)
        disque(0, 2.6, 15, 1.1, QColor(10, 50, 90, 120))
        remplir(
            forme((-14, -3.6), (13, -3.6), (11, 2.0), (-10, 2.0), (-14.6, -1)),
            "#F1E6CC",
        )
        remplir(forme((-14.4, -0.6), (-10, 2.0), (11, 2.0), (12.2, -0.6)), coque)
        remplir(poly([(-14.6, -1.0), (12.4, -1.0), (12.2, -0.1), (-14.4, -0.1)]), bande)
        remplir(
            forme((-17, -5.4), (-14.2, -3.6), (-14.2, -1), (-15.6, -3.4)), "#F1E6CC"
        )
        painter.fillRect(QRectF(-9, -4.4, 3.2, 0.9), QColor("#8A5A38"))
        painter.fillRect(QRectF(3.4, -4.4, 3.2, 0.9), QColor("#8A5A38"))
        trait((-3, -5.2), (-9.5, 3.6), "#8A5A38", 0.5)
        trait((-9.5, 3.6), (-10.4, 4.6), "#6B4E36", 0.9)
        if pecheur:
            remplir(poly([(3.6, -4), (3.9, -8.4), (7.0, -8.4), (7.6, -4)]), "#C84B3A")
            disque(5.6, -10.1, 1.6, 1.6, "#E8B890")
            disque(5.6, -11.1, 3.0, 0.7, "#E8CF8A")
            disque(5.6, -11.7, 1.5, 1.0, "#E8CF8A")
            trait((6.6, -7.6), (12.5, -13.5), "#6B4E36", 0.35)
            trait((12.5, -13.5), (13.0, -3), QColor(255, 255, 255, 170), 0.15)
        disque(-14, -2.4, 0.5, 0.5, "#E88B2E")
        painter.restore()

    def voilier(x, y, s):
        """Petit voilier au loin."""
        painter.save()
        painter.translate(x, y)
        painter.scale(s, s)
        remplir(poly([(-5, 0), (5, 0), (3.6, 1.6), (-3.6, 1.6)]), "#F4F4F4")
        trait((0, 0), (0, -9), "#6A5A4A", 0.3)
        remplir(poly([(0.5, -9), (0.5, -0.8), (4.6, -0.8)]), "#FFFFFF")
        remplir(poly([(-0.5, -8), (-0.5, -0.8), (-3.8, -0.8)]), "#F2E7D0")
        painter.restore()

    def cypres(x, y, h, l=1.7):
        remplir(
            forme(
                (x - l * 0.8, y),
                (x - l, y - h * 0.6, x, y - h),
                (x + l, y - h * 0.6, x + l * 0.8, y),
            ),
            degrade_x(x - l, x + l, "#2F5A36", "#1F3E26"),
        )

    def arbre(x, y, r, clair="#6A9450", sombre="#3F6A38"):
        trait((x, y), (x, y - r * 0.8), "#5C4533", r * 0.25)
        disque(x, y - r * 1.2, r, r * 0.85, sombre)
        disque(x - r * 0.35, y - r * 1.4, r * 0.7, r * 0.6, clair)
        disque(x + r * 0.4, y - r * 1.0, r * 0.6, r * 0.5, clair)

    def mur(x0, x1, y0, y1):
        """Mur en pierre claire à bandeaux de brique."""
        remplir(
            poly([(x0, y1), (x0, y0), (x1, y0), (x1, y1)]),
            degrade_x(x0, x1, "#F0E4CA", "#D9C6A0", "#B49E78"),
        )
        y = y0 + 1.5
        while y < y1 - 0.5:
            trait((x0, y), (x1, y), QColor(178, 92, 64, 150), 0.45)
            y += 2.4

    # ------------------------------------------- décor lointain (et son reflet)
    def fond():
        """Massif des Galičica, neiges, collines de la rive d'en face."""
        rr = random.Random(2020)
        massif = [
            (0, 40),
            (6, 34),
            (12, 28),
            (17, 31),
            (23, 23),
            (28, 27),
            (33, 19),
            (38, 24),
            (43, 14),
            (47, 20),
            (52, 11),
            (57, 19),
            (62, 15),
            (67, 24),
            (73, 20),
            (79, 28),
            (86, 25),
            (93, 30),
            (100, 26),
            (100, 50),
            (0, 50),
        ]
        remplir(poly(massif), degrade_x(0, 100, "#6F82A8", "#9AA0BC", "#D7C0B4"))
        painter.save()
        painter.setClipPath(poly(massif), Qt.ClipOperation.IntersectClip)
        # Combes et arêtes
        for _ in range(46):
            x = rr.uniform(2, 98)
            y0 = rr.uniform(16, 34)
            trait(
                (x, y0),
                (x + rr.uniform(-1.2, 1.2), y0 + rr.uniform(6, 16)),
                QColor(52, 56, 90, 60),
                rr.uniform(0.3, 0.6),
            )
            trait(
                (x + 0.6, y0),
                (x + 0.6 + rr.uniform(-1, 1), y0 + rr.uniform(5, 12)),
                QColor(255, 235, 200, 60),
                0.25,
            )
        # Neiges éternelles : tout ce qui dépasse la ligne des neiges
        neige = [(-2, -5), (102, -5)]
        for i in range(43):
            x = 102 - i * 2.5
            y = 24.5 + 2.0 * math.sin(x * 0.7) + rr.uniform(-1.4, 1.4)
            neige.append((x, y))
        remplir(poly(neige), degrade(8, 28, "#FFFFFF", "#D8E2F0"))
        painter.restore()
        # Brume au pied des montagnes
        brume = QLinearGradient(0, 36, 0, 52)
        brume.setColorAt(0, QColor(235, 244, 250, 0))
        brume.setColorAt(1, QColor(235, 244, 250, 170))
        painter.fillRect(QRectF(0, 36, 100, 16), brume)
        # Collines de la rive opposée
        remplir(
            forme((0, 52), (0, 46), (25, 42, 50, 47), (75, 49, 100, 44), (100, 52)),
            degrade(42, 52, "#8DA77C", "#668762"),
        )
        for _ in range(60):
            x, y = rr.uniform(0, 100), rr.uniform(45, 51)
            disque(
                x,
                y,
                rr.uniform(0.5, 1.3),
                rr.uniform(0.35, 0.7),
                rr.choice(("#6C8450", "#89996A", "#A8A468", "#5C7646")),
            )

    # ------------------------------ décor de la falaise de Kaneo (et son reflet)
    def decor():
        """Falaise, cyprès et église Saint-Jean : dessinés deux fois (reflet)."""
        rr = random.Random(1707)
        base = 46.6

        # Falaise rocheuse plongeant dans le lac
        falaise = forme(
            (45, 72),
            (47, 64, 51, 60.5),
            (54, 57.5, 58, 54.4),
            (61, 51.6, 64, 49.4),
            (66, 47.6, 69, 46.6),
            (100, 46),
            (100, 72),
        )
        remplir(falaise, degrade_x(45, 100, "#DCCBAA", "#B7A482", "#8E7B60"))
        painter.save()
        painter.setClipPath(falaise, Qt.ClipOperation.IntersectClip)
        for k in range(1, 9):
            y = 46 + k * 3.3
            trait((44, y), (100, y - 0.6), QColor(90, 70, 50, 70), 0.25)
        for _ in range(34):
            x, y0 = rr.uniform(46, 99), rr.uniform(47, 62)
            trait(
                (x, y0),
                (x + rr.uniform(-0.8, 0.8), y0 + rr.uniform(3, 10)),
                QColor(80, 60, 45, 80),
                rr.uniform(0.2, 0.5),
            )
        for _ in range(20):
            disque(
                rr.uniform(46, 99),
                rr.uniform(48, 66),
                rr.uniform(1.4, 3.2),
                rr.uniform(0.6, 1.4),
                QColor(255, 240, 210, 45),
            )
        ombre = QLinearGradient(0, 58, 0, 72)
        ombre.setColorAt(0, QColor(40, 60, 70, 0))
        ombre.setColorAt(1, QColor(40, 60, 70, 120))
        painter.fillRect(QRectF(44, 58, 60, 14), ombre)
        for _ in range(26):
            disque(
                rr.uniform(47, 99),
                rr.uniform(50, 68),
                rr.uniform(0.6, 1.4),
                rr.uniform(0.4, 0.8),
                QColor(rr.choice(("#6F8A4C", "#88A05A", "#5C7646"))),
            )
        painter.restore()
        painter.fillRect(QRectF(46, 71.2, 58, 1.2), QColor(255, 255, 255, 110))
        for _ in range(14):
            disque(
                rr.uniform(44, 72),
                rr.uniform(71.4, 73.2),
                rr.uniform(0.8, 2.0),
                rr.uniform(0.5, 1.1),
                rr.choice(("#8A7E6E", "#A39682", "#6E6458")),
            )

        # Herbe du plateau
        herbe = [(66.2, 47.6), (69, 46.3), (100, 45.8)]
        x = 100
        while x > 67:
            herbe.append((x, 46.4 + rr.uniform(1.0, 2.4)))
            x -= 2.2
        remplir(poly(herbe), degrade(45, 49, "#9DAA62", "#6E8A4A"))

        # Arbres derrière l'église
        arbre(95, 46.4, 3.4)
        arbre(99.6, 46.2, 3.0)
        arbre(60.6, 51.4, 2.2)

        # Église Saint-Jean de Kaneo : abside, nef, toit, tambour et coupole
        painter.fillRect(QRectF(65.4, 46.1, 23, 0.9), QColor(40, 50, 30, 90))
        mur(65.8, 70, 39.8, base)
        remplir(
            forme((65.4, 39.9), (65.6, 36.8, 68, 36.2), (70.4, 36.6, 70.6, 39.9)),
            degrade_x(65.4, 70.6, "#C4624A", "#9A4632"),
        )
        remplir(
            forme((67.0, 43.6), (67.0, 41.8), (67.5, 41.0), (68.0, 41.8), (68.0, 43.6)),
            "#2E2A34",
        )
        mur(69.6, 87.4, 38.2, base)
        remplir(
            poly([(68.6, 38.6), (70, 34.8), (86.8, 34.8), (88.2, 38.6)]),
            degrade(34.8, 38.6, "#C8684C", "#9E4630"),
        )
        for y in (35.6, 36.4, 37.2, 38.0):
            gx = 70 - (y - 34.8) * 0.368 + 0.5
            dx = 86.8 + (y - 34.8) * 0.368 - 0.5
            trait((gx, y), (dx, y), QColor(90, 30, 20, 90), 0.2)
        mur(75.6, 82, 30.2, 36.2)
        painter.fillRect(QRectF(75.0, 29.6, 7.6, 0.9), QColor("#B8A07A"))
        for x in (76.6, 78.4, 80.2):
            remplir(
                forme(
                    (x, 34.8),
                    (x, 32.4),
                    (x + 0.45, 31.6),
                    (x + 0.9, 32.4),
                    (x + 0.9, 34.8),
                ),
                "#2E2A34",
            )
        coupole = forme(
            (75.2, 29.6), (75.2, 24.8, 78.8, 24.0), (82.4, 24.8, 82.4, 29.6)
        )
        remplir(coupole, degrade_x(75.2, 82.4, "#D07A5C", "#B5543A", "#8A3A28"))
        courbe(
            (76.4, 28.2), (76.6, 26.0), (78.2, 25.2), QColor(255, 230, 200, 120), 0.4
        )
        trait((78.8, 24.0), (78.8, 21.2), "#5A4630", 0.4)
        trait((77.9, 22.2), (79.7, 22.2), "#5A4630", 0.4)
        # Fenêtres et porte de la nef
        for x in (71.6, 74.8, 83.4, 86.0):
            remplir(
                forme(
                    (x, 44.4),
                    (x, 41.2),
                    (x + 0.5, 40.2),
                    (x + 1.0, 41.2),
                    (x + 1.0, 44.4),
                ),
                "#2E2A34",
            )
        remplir(
            forme((77.8, base), (77.8, 43.2), (78.9, 41.8), (80.0, 43.2), (80.0, base)),
            degrade(41.8, base, "#6A4A34", "#33281F"),
        )

        # Cyprès et buissons devant la falaise
        cypres(64.4, 48.8, 11)
        cypres(89.4, 46.6, 12.5, 1.8)
        cypres(92.6, 46.4, 10)
        for _ in range(10):
            disque(
                rr.uniform(66, 99),
                46.8,
                rr.uniform(1.2, 2.2),
                rr.uniform(0.8, 1.3),
                rr.choice(("#5E8A48", "#7A9A52", "#4A7A40")),
            )

    painter.save()

    try:

        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        # 1.1 -- Ciel limpide des Balkans --------------------------------------
        painter.fillRect(
            QRectF(0, 0, 100, 100),
            degrade(0, 56, "#3F8FDB", "#86C5EE", "#D3ECF4", "#FFF1D6"),
        )
        halo(84, 11, 22, "#FFF6D0", 170)
        disque(84, 11, 3.6, 3.6, "#FFFBEA")
        for x, y, w in ((6, 9, 20), (36, 5, 22), (62, 19, 18)):
            for dx, dy, r in (
                (0, 0, 3.4),
                (3.6, -1.4, 4.4),
                (7.8, 0, 3.4),
                (4, 1.2, 4.8),
            ):
                disque(
                    x + dx * w / 14,
                    y + dy,
                    r * w / 14 * 1.2,
                    r * 0.62 * w / 14,
                    QColor(255, 255, 255, 215),
                )
        for x, y, e in ((20, 19, 1.0), (26, 15, 0.75), (14, 15, 0.7)):
            courbe((x - 2 * e, y), (x - 1 * e, y - 1.3 * e), (x, y), "#55606A", 0.4)
            courbe((x, y), (x + 1 * e, y - 1.3 * e), (x + 2 * e, y), "#55606A", 0.4)

        # 1.2 -- Les monts Galičica et la rive d'en face -----------------------
        fond()

        # 1.3 -- Le lac d'Ohrid : eau profonde, reflets et scintillements ------
        eau = poly([(0, 52), (100, 52), (100, 100), (0, 100)])
        remplir(eau, degrade(52, 100, "#9BDCE6", "#4CB4D2", "#2584B8", "#16588F"))
        painter.save()
        painter.setClipPath(eau, Qt.ClipOperation.IntersectClip)
        painter.translate(0, 52)
        painter.scale(1, -0.5)
        painter.translate(0, -52)
        painter.setOpacity(0.35)
        fond()
        painter.restore()
        painter.save()
        painter.setClipPath(eau, Qt.ClipOperation.IntersectClip)
        painter.translate(0, 72)
        painter.scale(1, -0.55)
        painter.translate(0, -72)
        painter.setOpacity(0.45)
        decor()
        painter.restore()
        painter.save()
        painter.setClipPath(eau, Qt.ClipOperation.IntersectClip)
        voile = QLinearGradient(0, 52, 0, 86)
        voile.setColorAt(0, QColor(150, 215, 235, 40))
        voile.setColorAt(1, QColor(15, 80, 140, 150))
        painter.fillRect(QRectF(0, 52, 100, 48), voile)
        y, pas = 52.6, 0.9
        while y < 100:
            for _ in range(6):
                x = hasard.uniform(-8, 100)
                trait(
                    (x, y),
                    (x + hasard.uniform(4, 14), y),
                    QColor(18, 80, 140, 100),
                    0.25 + (y - 52) * 0.008,
                )
            for _ in range(3):
                x = hasard.uniform(0, 100)
                trait(
                    (x, y + 0.3),
                    (x + hasard.uniform(1.5, 5), y + 0.3),
                    QColor(255, 255, 255, 150),
                    0.22,
                )
            y += pas
            pas *= 1.06
        # Le soleil scintille sur l'eau
        for k in range(14):
            yy = 74 + k * 1.9
            w = 1.0 + k * 0.35
            xx = 84 + hasard.uniform(-1.5, 1.5)
            trait(
                (xx - w, yy),
                (xx + w, yy),
                QColor(255, 250, 220, max(60, 210 - k * 10)),
                0.28,
            )
        painter.restore()

        # 1.4 -- Voiliers au large ---------------------------------------------
        voilier(22, 57.6, 0.62)
        voilier(33, 55.2, 0.42)

        # 1.5 -- La falaise de Kaneo et l'église Saint-Jean --------------------
        decor()

        # 1.6 -- Ponton de bois, drapeau et mouettes ---------------------------
        ponton = poly([(0, 80), (32, 76.5), (33.5, 78.2), (0, 84.4)])
        remplir(ponton, degrade(76, 84, "#B58A5C", "#8A6440"))
        painter.save()
        painter.setClipPath(ponton, Qt.ClipOperation.IntersectClip)
        for x in range(0, 34, 3):
            trait(
                (x, 80 - 0.109 * x),
                (x + 0.6, 84.4 - 0.185 * (x + 0.6)),
                QColor(60, 40, 25, 110),
                0.22,
            )
        painter.restore()
        remplir(poly([(0, 84.4), (33.5, 78.2), (33.5, 79.4), (0, 86)]), "#4A3524")
        for x in (6, 18, 30):
            yb = 84.4 - 0.185 * x
            trait((x, yb + 0.8), (x, yb + 8), "#4A3524", 1.1)
            trait(
                (x - 1.5, yb + 7.8),
                (x + 1.5, yb + 7.8),
                QColor(255, 255, 255, 120),
                0.25,
            )
        # Mât et drapeau national
        trait((7, 81.6), (7, 57.8), "#6A5A4A", 0.5)
        disque(7, 57.6, 0.6, 0.6, "#D9B25A")
        drapeau(7.6, 58.4, 15, 7.5)
        for x, y in ((14, 79.8), (25, 78.0)):
            disque(x, y, 0.8, 0.6, "#FFFFFF")
            disque(x - 0.5, y - 0.6, 0.4, 0.35, "#FFFFFF")
            trait((x - 0.8, y - 0.6), (x - 1.3, y - 0.5), "#E8A33A", 0.2)

        # 1.7 -- Barques de pêche ----------------------------------------------
        barque(36, 66.5, 0.42, "#B93A2E", "#F6F0E2")
        barque(89, 79, 0.7, "#2E5E8C", "#E8761E")
        barque(58, 89, 1.3, "#1E5E8C", "#F4D14A", pecheur=True)

        # 1.8 -- Roseaux au premier plan ---------------------------------------
        for x0, x1, n in ((88, 101, 16), (-2, 8, 8)):
            for _ in range(n):
                x = hasard.uniform(x0, x1)
                h = hasard.uniform(10, 20)
                courbe(
                    (x, 101),
                    (x + hasard.uniform(-2, 2), 101 - h * 0.6),
                    (x + hasard.uniform(-4, 4), 101 - h),
                    hasard.choice(("#6E8A3C", "#8FA04C", "#B8A858")),
                    0.5,
                )

    finally:
        painter.restore()
