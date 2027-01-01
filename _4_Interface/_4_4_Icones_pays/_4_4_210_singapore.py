################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.210 – Singapour                                                          #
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


def draw_singapore_icon(painter: QPainter, centre: QPointF, taille: float):
    """Marina Bay au crépuscule : Merlion, Marina Bay Sands, Supertrees."""

    hasard = random.Random(4065)  # dessin identique à chaque affichage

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

    def feu_artifice(cx, cy, rayon, couleur, branches=14):
        halo(cx, cy, rayon * 1.3, couleur, 70)
        for k in range(branches):
            a = 2 * math.pi * k / branches + hasard.uniform(-0.08, 0.08)
            r0, r1 = rayon * 0.3, rayon * hasard.uniform(0.85, 1.05)
            trait(
                (cx + r0 * math.cos(a), cy + r0 * math.sin(a)),
                (cx + r1 * math.cos(a), cy + r1 * math.sin(a)),
                QColor(couleur),
                0.35,
            )
            disque(cx + r1 * math.cos(a), cy + r1 * math.sin(a), 0.65, 0.65, "#FFFFFF")
            # Étincelles qui retombent
            disque(
                cx + (r1 + 1.6) * math.cos(a),
                cy + (r1 + 1.6) * math.sin(a) + 1.2,
                0.35,
                0.35,
                QColor(couleur),
            )
        disque(cx, cy, 0.8, 0.8, "#FFFFFF")

    def encadrer(x, y, l, h, motif):
        """Drapeau dans un cartouche arrondi, comme sur les autres pays."""
        painter.save()
        painter.translate(x, y)
        fond = QPainterPath()
        fond.addRoundedRect(QRectF(0, 0, l, h), 1.3, 1.3)
        painter.strokePath(fond, QPen(QColor("#FFF1D6"), 1.5))
        painter.setClipPath(fond, Qt.ClipOperation.IntersectClip)
        motif(l, h)
        painter.restore()

    def bandeau(x, y, l, h, couleur):
        painter.fillRect(QRectF(x, y, l, h), QColor(couleur))

    def releve(couleur, contours, k):
        """Contours relevés sur le drapeau officiel, pour une hauteur de 100."""
        p = QPainterPath()
        p.setFillRule(Qt.FillRule.WindingFill)
        for contour in contours.split(" / "):
            points = [[float(v) * k for v in xy.split(",")] for xy in contour.split()]
            p.moveTo(*points[0])
            for point in points[1:]:
                p.lineTo(*point)
            p.closeSubpath()
        painter.fillPath(p, QColor(couleur))

    def singapour(l, h):
        """Croissant et cinq étoiles."""
        lune = (
            "30.7,6.6 35.6,7.1 32.6,8 29.5,9.8 25,14.2 23.1,17.5 22,20.9 21.7,27.5 "
            "23.2,32.7 26.3,37.4 30.8,41 35.7,42.9 31.9,43.4 28.1,43 24.6,41.9 "
            "21.3,40.1 18,37.3 16.1,34.7 14.4,31.3 13.5,27.7 13.3,24 13.9,20.3 "
            "15.6,16.1 17.5,13.3 20,10.8 22.7,8.9 27.2,7.1 / 51.7,17 52.8,20.3 "
            "56.2,20.3 53.4,22.3 54.5,25.5 51.8,23.5 49,25.5 50,22.3 47.3,20.3 "
            "50.7,20.3 / 31.7,17 32.7,20.3 36.1,20.3 33.4,22.3 34.4,25.5 31.7,23.5 "
            "28.9,25.5 30,22.3 27.2,20.3 30.6,20.3 / 41.7,9.7 42.8,13 46.1,13 "
            "43.4,15 44.5,18.2 41.8,16.2 39,18.2 40,15 37.3,13 40.6,13 / 47.9,28.8 "
            "49,32.1 52.3,32.1 49.6,34 50.7,37.3 48,35.3 45.2,37.3 46.2,34.1 "
            "43.5,32.1 46.8,32.1 / 35.5,28.8 36.6,32.1 39.9,32.1 37.2,34.1 38.3,37.3 "
            "35.4,35.3 32.7,37.3 33.8,34 31.1,32.1 34.4,32.1"
        )
        bandeau(0, 0, l, h / 2, "#ED2939")
        bandeau(0, h / 2, l, h / 2, "#FFFFFF")
        releve("#FFFFFF", lune, h / 100)

    painter.save()

    try:

        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        horizon = 60

        # 1.1 -- Ciel de crépuscule, étoiles, lune et nuages -------------------
        painter.fillRect(
            QRectF(0, 0, 100, 100),
            degrade(0, horizon, "#111846", "#3F3584", "#C25C93", "#FFB26B"),
        )
        halo(62, horizon, 50, "#FFB66E", 200)
        for _ in range(45):
            x, y = hasard.uniform(0, 100), hasard.uniform(0, 34)
            a = int(255 * (1 - y / 40))
            disque(x, y, 0.22, 0.22, QColor(255, 255, 255, max(40, a)))
        # Croissant de lune
        lune = QPainterPath()
        lune.addEllipse(QPointF(87, 11), 3.6, 3.6)
        creux = QPainterPath()
        creux.addEllipse(QPointF(88.6, 10), 3.2, 3.2)
        painter.fillPath(lune.subtracted(creux), QColor("#FFF3D0"))
        halo(86, 11, 8, "#FFF3D0", 60)
        # Longs nuages roses au ras de l'horizon
        for x, y, w in ((10, 45, 22), (54, 40, 26), (84, 49, 18), (30, 52, 16)):
            disque(x + w / 2, y, w / 2, 1.1, QColor(255, 150, 140, 120))
            disque(x + w * 0.4, y - 0.7, w * 0.3, 0.8, QColor(255, 190, 160, 110))

        # 1.2 -- Feux d'artifice -----------------------------------------------
        feu_artifice(34.5, 14, 8.4, "#FF6FA8")
        feu_artifice(53, 9, 6.5, "#FFD34D", 12)
        feu_artifice(11, 27, 5.5, "#5DE0F5", 12)

        # 1.3 -- Skyline lointaine ---------------------------------------------
        immeubles = [
            (0, 6, 12),
            (5, 5, 17),
            (10, 6, 9),
            (15, 5, 21),
            (20, 7, 14),
            (27, 5, 18),
            (31, 6, 10),
            (36, 5, 24),
            (41, 6, 13),
            (79, 5, 16),
            (84, 5, 11),
            (95, 5, 19),
            (99, 5, 14),
        ]
        for x, w, h in immeubles:
            haut = horizon - h
            if h > 20:
                remplir(
                    poly(
                        [(x, horizon), (x, haut + 3), (x + w, haut), (x + w, horizon)]
                    ),
                    "#2E2F66",
                )
            else:
                remplir(
                    poly([(x, horizon), (x, haut), (x + w, haut), (x + w, horizon)]),
                    "#2B2C60",
                )
            trait((x, horizon), (x, haut + (3 if h > 20 else 0)), "#6D68B0", 0.3)
            for _ in range(int(w * h * 0.12)):
                disque(
                    x + hasard.uniform(0.6, w - 0.6),
                    haut + hasard.uniform(3, h - 1),
                    0.22,
                    0.22,
                    QColor(255, 224, 140, 210),
                )
        trait((38.5, horizon - 24), (38.5, horizon - 29), "#6D68B0", 0.3)
        disque(38.5, horizon - 29, 0.4, 0.4, "#FF5A5A")

        # 1.4 -- Supertrees des Gardens by the Bay -----------------------------
        for x, h, r in ((90.5, 24, 4.6), (95.2, 29, 5.2), (99.5, 21, 4.2)):
            tronc = forme(
                (x - 0.9, horizon),
                (x - 0.5, horizon - h * 0.5, x - 1.8, horizon - h + 2),
                (x + 1.8, horizon - h + 2),
                (x + 0.5, horizon - h * 0.5, x + 0.9, horizon),
            )
            remplir(tronc, degrade(horizon - h, horizon, "#2B3C74", "#1C2A55"))
            for k in range(1, 6):
                y = horizon - h * k / 6
                trait((x - 0.8, y), (x + 0.8, y), "#3E8E6C", 0.3)
            # Canopée : parapluie en éventail, éclairé de l'intérieur
            top = horizon - h
            canope = forme(
                (x - r, top + 2.4),
                (x - r * 0.6, top - 1.2, x, top - 1.6),
                (x + r * 0.6, top - 1.2, x + r, top + 2.4),
                (x, top + 1.1),
            )
            remplir(canope, degrade_x(x - r, x + r, "#C44BC0", "#F28BD6", "#7C3AC4"))
            for k in range(-3, 4):
                trait(
                    (x, top + 1.0),
                    (x + k * r / 3.2, top + 2.0 - abs(k) * 0.15),
                    QColor(255, 220, 255, 150),
                    0.18,
                )
            disque(x, top + 1.4, 1.1, 0.6, QColor(255, 235, 170, 220))
        # Musée ArtScience (fleur de lotus)
        remplir(
            forme(
                (36, horizon),
                (36.6, horizon - 4, 38.4, horizon - 5.8),
                (42, horizon - 4.2, 45.4, horizon - 6),
                (47, horizon - 4, 47.6, horizon),
            ),
            degrade(horizon - 6, horizon, "#E8EEFF", "#8EA2E8"),
        )
        for dx in (38, 40.2, 42.6, 45):
            trait(
                (dx, horizon - 0.8),
                (dx + 0.4, horizon - 5),
                QColor(255, 255, 255, 190),
                0.4,
            )

        # 1.5 -- Marina Bay Sands : trois tours et SkyPark ---------------------
        tours = [
            ((46, 55.5), (49.3, 57.4), 26.5),
            ((58, 67), (58.4, 66.6), 24.0),
            ((68.5, 78), (67, 75.2), 26.5),
        ]
        for (b0, b1), (t0, t1), haut in tours:
            tour = poly(
                [(b0, horizon + 0.5), (t0, haut), (t1, haut), (b1, horizon + 0.5)]
            )
            remplir(tour, degrade(haut, horizon, "#6B7BBE", "#4A4A92", "#E98F62"))
            painter.save()
            painter.setClipPath(tour, Qt.ClipOperation.IntersectClip)
            y = haut + 1.0
            while y < horizon:
                trait((40, y), (90, y), QColor(25, 26, 70, 100), 0.18)
                y += 1.15
            for frac in (0.34, 0.67):
                xa = b0 + (b1 - b0) * frac
                xb = t0 + (t1 - t0) * frac
                trait((xb, haut), (xa, horizon), QColor(25, 26, 70, 130), 0.25)
            for _ in range(70):
                x = hasard.uniform(min(b0, t0), max(b1, t1))
                y = hasard.uniform(haut + 2, horizon - 1)
                disque(x, y, 0.28, 0.2, QColor(255, 228, 150, 220))
            painter.restore()
            trait((t0, haut), (b0, horizon), QColor(190, 200, 255, 150), 0.35)
        # SkyPark : un navire de 340 m posé sur les trois tours
        skypark = forme(
            (43.5, 23.8),
            (60, 21.4, 84, 21.2),
            (89, 21.2, 92, 20.8),
            (91.4, 22.8),
            (88, 25.2),
            (78, 27.4, 62, 27.6),
            (50, 27.6, 43.5, 25.4),
        )
        remplir(skypark, degrade(20, 28, "#F6D9C0", "#B87A8E", "#4F4A8C"))
        remplir(
            forme(
                (43.5, 23.8),
                (60, 21.4, 84, 21.2),
                (89, 21.2, 92, 20.8),
                (91.8, 21.6),
                (84, 22.4),
                (60, 22.8),
                (43.8, 24.8),
            ),
            "#FFEBD2",
        )
        for x in range(46, 88, 2):
            disque(
                x + hasard.uniform(-0.4, 0.4),
                20.8 - (x - 46) * 0.0025,
                hasard.uniform(0.5, 0.9),
                hasard.uniform(0.5, 0.8),
                hasard.choice(("#2F7A52", "#3E9166", "#2A6A48")),
            )
        trait((70, 22.1), (86, 21.8), "#6FF0F0", 0.5)
        for x in range(45, 91, 3):
            disque(x, 25.1 + (x - 45) * 0.0, 0.3, 0.3, QColor(255, 226, 150, 230))

        # Quai éclairé sous les tours
        painter.fillRect(
            QRectF(0, horizon, 100, 1.4),
            degrade_x(0, 100, "#FFC48A", "#FFE1B0", "#FF9E7A"),
        )
        for x in range(2, 100, 4):
            disque(x, horizon + 0.5, 0.3, 0.3, "#FFF7D8")

        # 1.6 -- Baie : eau violette et reflets --------------------------------
        painter.fillRect(
            QRectF(0, horizon + 1.4, 100, 100 - horizon),
            degrade(horizon, 100, "#C86A92", "#5B4A9A", "#243070", "#12194A"),
        )
        # Reflets des tours : colonnes de lumière coupées par les vaguelettes
        reflets = [
            (46, 55.5, "#F6A56F"),
            (58, 67, "#F2B07A"),
            (68.5, 78, "#F6A56F"),
            (88, 99, "#E070D0"),
            (36, 47, "#A6B6FF"),
        ]
        for x0, x1, couleur in reflets:
            colonne = QColor(couleur)
            colonne.setAlpha(150)
            fin = QColor(couleur)
            fin.setAlpha(0)
            g = QLinearGradient(0, horizon + 1.4, 0, 92)
            g.setColorAt(0, colonne)
            g.setColorAt(1, fin)
            painter.fillRect(QRectF(x0, horizon + 1.4, x1 - x0, 92 - horizon), g)
        y = horizon + 2
        pas = 0.8
        while y < 100:
            for _ in range(6):
                x = hasard.uniform(-10, 100)
                trait(
                    (x, y),
                    (x + hasard.uniform(8, 26), y),
                    QColor(20, 26, 80, 170),
                    0.3 + (y - horizon) * 0.015,
                )
            y += pas
            pas *= 1.12
        for _ in range(18):
            x = hasard.uniform(0, 100)
            y = hasard.uniform(horizon + 3, 98)
            trait(
                (x, y), (x + hasard.uniform(2, 7), y), QColor(255, 220, 190, 120), 0.25
            )

        # Bateau-mouche aux guirlandes lumineuses
        disque(84, 87.3, 9, 1.1, QColor(10, 14, 50, 140))
        remplir(poly([(75.5, 84.5), (92.5, 84.5), (90.5, 88), (77.5, 88)]), "#7B2F3A")
        remplir(
            poly([(75.5, 84.5), (92.5, 84.5), (92.2, 85.5), (75.8, 85.5)]), "#F4C95D"
        )
        remplir(poly([(78.5, 80.2), (89.5, 80.2), (91, 84.5), (77, 84.5)]), "#FFE29A")
        for x in (80.5, 83.5, 86.5):
            trait((x, 80.8), (x, 84.2), "#B8742E", 0.35)
        courbe((75.5, 83), (84, 77.5), (92.5, 83), "#FFE9A8", 0.25)
        for x in range(77, 92, 2):
            disque(
                x,
                80.1 - 0.9 * math.sin((x - 77) / 14 * math.pi) + 2.2,
                0.3,
                0.3,
                hasard.choice(("#FFD34D", "#FF6FA8", "#5DE0F5")),
            )
        halo(84, 82.5, 8, "#FFD98A", 80)

        # 1.7 -- Quai au premier plan et Merlion -------------------------------
        remplir(
            poly([(0, 91.5), (36, 90.5), (47, 100), (0, 100)]),
            degrade(90, 100, "#444B86", "#262B5C"),
        )
        trait((0, 91.5), (36, 90.5), "#9AA3E8", 0.7)
        trait((36, 90.5), (47, 100), "#6F78C8", 0.5)
        for k in range(5):
            trait(
                (0, 93 + k * 1.9),
                (38 + k * 2.2, 92 + k * 1.9),
                QColor(15, 18, 60, 110),
                0.25,
            )

        painter.save()
        painter.translate(28.5, 93)
        painter.scale(1.08, 1.08)

        # Piédestal et écume
        remplir(
            poly([(-12, 0), (14, 0), (11, -4), (-9, -4)]),
            degrade_x(-12, 14, "#8E94C8", "#C9CDEA", "#EAD8D0"),
        )
        # Queue de poisson enroulée
        remplir(
            forme(
                (-9, -13),
                (-16, -13, -19, -19),
                (-21, -23, -19, -26),
                (-17, -22, -13, -20),
                (-13, -17, -9, -11),
            ),
            degrade_x(-20, -8, "#AEB2CE", "#E6E3EA"),
        )
        remplir(
            poly(
                [
                    (-19, -25.5),
                    (-23.5, -29),
                    (-24.5, -26),
                    (-21, -24.4),
                    (-24, -22),
                    (-19.5, -21.5),
                ]
            ),
            "#D2D2E2",
        )
        # Corps de poisson, couvert d'écailles
        corps = forme(
            (-6.5, -33),
            (-11, -27, -10, -18),
            (-9.5, -10, -3.5, -5),
            (2, -3, 6.5, -8),
            (10, -13, 9.2, -22),
            (8.4, -28, 6, -33),
        )
        remplir(corps, degrade_x(-12, 11, "#A9ADCB", "#EDE9EC", "#FFE1BC"))
        painter.save()
        painter.setClipPath(corps, Qt.ClipOperation.IntersectClip)
        for rang in range(9):
            y = -31 + rang * 3.0
            for k in range(-3, 4):
                x = k * 3.6 + (1.8 if rang % 2 else 0)
                path = QPainterPath(QPointF(x - 1.8, y))
                path.quadTo(x, y + 2.6, x + 1.8, y)
                painter.strokePath(path, QPen(QColor(120, 124, 170, 140), 0.28))
        painter.restore()
        trait((9.8, -24), (8.6, -12), QColor(255, 235, 200, 200), 0.6)

        # Crinière : couronne de boucles autour du visage
        for k in range(13):
            a = math.radians(-30 + k * 28)
            x = 1.5 + 8.4 * math.cos(a)
            y = -40.5 + 8.4 * math.sin(a)
            disque(
                x,
                y,
                3.3,
                3.0,
                (
                    degrade_x(x - 3, x + 3, "#A5A9C8", "#E7E3EA")
                    if False
                    else ("#B4B8D3" if k % 2 else "#D9D6E4")
                ),
            )
            disque(x + 0.7, y - 0.5, 2.0, 1.8, "#F2EFF0" if k % 2 else "#FFFFFF")
        # Visage de lion
        disque(2.6, -39.5, 6.9, 7.2, "#E9E6EC")
        disque(4.2, -40.4, 5.6, 5.9, "#F8F3F0")
        remplir(
            forme(
                (-3.6, -39),
                (-3.8, -34, 1, -32.5),
                (6, -33, 7.6, -36.4),
                (4, -35, 0, -36.8),
                (-2.4, -37.4, -3.6, -39),
            ),
            QColor(160, 164, 205, 120),
        )
        # Oreilles
        disque(-2.6, -46, 1.5, 1.6, "#D5D2E2")
        disque(3.2, -47.6, 1.5, 1.6, "#D5D2E2")
        # Yeux, sourcils, nez
        for ex in (3.3, 7.9):
            trait((ex - 1.3, -41.6), (ex + 1.2, -41.1), "#4A4666", 0.5)
            disque(ex, -40.4, 0.8, 0.55, "#2C2A4A")
        remplir(poly([(7.6, -38.6), (10, -38), (8.6, -36.5)]), "#4A4666")
        # Gueule ouverte d'où jaillit l'eau
        remplir(
            forme((7.4, -36.1), (10.4, -36.9), (12.4, -35.6), (10.2, -34), (8, -34.6)),
            "#6B3A5C",
        )
        remplir(poly([(8.4, -35), (11.6, -35.2), (10, -34.4)]), "#F28BA6")
        trait((9.2, -36.1), (9.2, -35.2), "#FFFFFF", 0.35)
        trait((10.8, -36.2), (10.8, -35.4), "#FFFFFF", 0.35)
        # Jet d'eau
        halo(24, -22, 13, "#BFE9FF", 55)
        courbe((11.6, -35.4), (27, -48), (33, -6), QColor(235, 248, 255, 235), 1.4)
        courbe((11.6, -35.4), (27, -48), (33, -6), "#FFFFFF", 0.55)
        for _ in range(26):
            t = hasard.uniform(0.15, 1.0)
            xj = (1 - t) ** 2 * 11.6 + 2 * (1 - t) * t * 27 + t * t * 33
            yj = (1 - t) ** 2 * -35.4 + 2 * (1 - t) * t * -48 + t * t * -6
            disque(
                xj + hasard.uniform(-1.8, 1.8),
                yj + hasard.uniform(-1.4, 1.4),
                0.28,
                0.28,
                QColor(240, 250, 255, 210),
            )
        disque(33.5, -5, 4.6, 1.1, QColor(235, 248, 255, 190))
        disque(33.5, -5.5, 2.8, 0.7, "#FFFFFF")
        painter.restore()

        # Écume au pied du Merlion
        for dx, rx in ((16, 6), (31, 4), (38, 6)):
            disque(dx, 93.2, rx, 0.7, QColor(235, 240, 255, 150))

        # Lampadaire du quai
        trait((44, 98), (44, 84), "#3A3F7A", 0.7)
        halo(44, 83.5, 7, "#FFE0A0", 190)
        disque(44, 83.5, 1.2, 1.2, "#FFF4C8")

        # 1.8 -- Drapeau -------------------------------------------------------
        encadrer(3, 3, 19.5, 13, singapour)
    finally:
        painter.restore()
