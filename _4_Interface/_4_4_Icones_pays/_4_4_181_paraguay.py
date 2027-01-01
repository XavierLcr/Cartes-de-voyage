################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.181 – Paraguay                                                           #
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


def draw_paraguay_icon(painter: QPainter, centre: QPointF, taille: float):
    """Ruines jésuites de la Santísima Trinidad, sous un lapacho en fleurs (100 x 100)."""

    hasard = random.Random(4181)  # dessin identique à chaque affichage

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

    def lagune(x, y, rx, ry, couleur, alpha=170):
        """Tache d'ombre ou de lumière aplatie."""
        painter.save()
        painter.translate(x, y)
        painter.scale(1, ry / rx)
        halo(0, 0, rx, couleur, alpha)
        painter.restore()

    def arche(x0, x1, yb, yt):
        """Ouverture en plein cintre."""
        ymid = yt + (x1 - x0) / 2
        return forme(
            (x0, yb),
            (x0, ymid),
            (x0, yt, (x0 + x1) / 2, yt),
            (x1, yt, x1, ymid),
            (x1, yb),
        )

    def drapeau(x0, y0, l, h):
        """Drapeau rouge, blanc et bleu, qui flotte (rapport 3:5)."""

        def pt(u, v):
            return (
                x0 + u * l / 30,
                y0 + v * h / 18 + 0.6 * (u / 30) * math.sin(u * 0.45),
            )

        def rect(u0, u1, v0, v1, couleur):
            haut = [pt(u0 + (u1 - u0) * k / 8, v0) for k in range(9)]
            bas = [pt(u1 - (u1 - u0) * k / 8, v1) for k in range(9)]
            remplir(poly(haut + bas), couleur)

        rect(0, 30, 0, 6, "#D52B1E")
        rect(0, 30, 6, 12, "#FFFFFF")
        rect(0, 30, 12, 18, "#0038A8")
        # Emblème : couronne verte et étoile jaune
        cx_, cy_ = pt(15, 9)
        u = l / 30
        painter.setPen(QPen(QColor("#2E8B3E"), 0.55 * u * 1.4))
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawEllipse(QPointF(cx_, cy_), 2.5 * u, 2.5 * u)
        painter.setPen(Qt.PenStyle.NoPen)
        points = []
        for k in range(10):
            ang = -math.pi / 2 + k * math.pi / 5
            r = 1.7 * u if k % 2 == 0 else 0.7 * u
            points.append((cx_ + r * math.cos(ang), cy_ + r * math.sin(ang)))
        remplir(poly(points), "#F5C400")
        trait(pt(0, 18), pt(30, 18), QColor(80, 70, 70, 80), 0.25)

    def palmier(x0, y0, x1, y1, s):
        sens = 1 if x1 > x0 else -1
        tronc = forme(
            (x0 - 1.5 * s, y0),
            (x0 + sens * 2, (y0 + y1) / 2, x1 - 0.8, y1),
            (x1 + 0.8, y1),
            (x0 + sens * 2 + 1, (y0 + y1) / 2, x0 + 1.5 * s, y0),
        )
        remplir(
            tronc, degrade_x(min(x0, x1) - 2, max(x0, x1) + 2, "#8E6F4D", "#5C4533")
        )
        for k in range(1, 8):
            t = k / 8
            xt = (1 - t) ** 2 * x0 + 2 * (1 - t) * t * (x0 + sens * 2) + t * t * x1
            yt = y0 + (y1 - y0) * t
            trait((xt - 1.1 * s, yt), (xt + 1.1 * s, yt - 0.4), "#4A3728", 0.3)
        for angle, long, couleur in (
            (200, 14, "#3C8A3E"),
            (-20, 14, "#3C8A3E"),
            (235, 12, "#4FA04A"),
            (-55, 12, "#4FA04A"),
            (180, 10, "#2F7A38"),
            (10, 10, "#2F7A38"),
            (270, 9, "#5BAF54"),
        ):
            a = math.radians(angle)
            fin = (
                x1 + long * s * math.cos(a),
                y1
                + long * s * math.sin(a) * 0.55
                + (long * s * 0.55 if math.cos(a) else 0),
            )
            milieu = ((x1 + fin[0]) / 2, min(y1, fin[1]) - long * s * 0.25)
            nx, ny = -math.sin(a), math.cos(a)
            w = 2.3 * s
            remplir(
                forme(
                    (x1, y1),
                    (milieu[0] + nx * w, milieu[1] + ny * w, fin[0], fin[1]),
                    (milieu[0] - nx * w, milieu[1] - ny * w, x1, y1),
                ),
                couleur,
            )

    def maconnerie(zone, x0, x1, y0, y1, rr, ton=1.0):
        """Appareil de grès rouge : assises, joints décalés, taches de mousse."""
        painter.save()
        painter.setClipPath(zone, Qt.ClipOperation.IntersectClip)
        y = y0
        rang = 0
        while y < y1:
            trait((x0, y), (x1, y), QColor(80, 30, 16, int(80 * ton)), 0.2)
            x = x0 + (1.6 if rang % 2 else 0.0)
            while x < x1:
                trait((x, y), (x, y + 1.7), QColor(80, 30, 16, int(60 * ton)), 0.15)
                x += rr.uniform(2.4, 3.6)
            y += 1.7
            rang += 1
        for _ in range(60):
            x, y = rr.uniform(x0, x1), rr.uniform(y0, y1)
            painter.fillRect(
                QRectF(x, y, rr.uniform(1.4, 3.2), 1.5),
                (
                    QColor(255, 190, 130, 28)
                    if rr.random() < 0.5
                    else QColor(70, 20, 10, 32)
                ),
            )
        for _ in range(20):
            disque(
                rr.uniform(x0, x1),
                rr.uniform(y0, y1),
                rr.uniform(0.8, 2.2),
                rr.uniform(0.5, 1.2),
                QColor(70, 120, 50, 55),
            )
        painter.restore()

    def vegetation_sommet(points, rr, n=1.0):
        """Arbustes et herbes qui poussent sur la crête des murs ruinés."""
        for x, y in points:
            if rr.random() < 0.75 * n:
                disque(
                    x,
                    y - 0.3,
                    rr.uniform(0.8, 1.8),
                    rr.uniform(0.5, 1.1),
                    rr.choice(("#3F7A36", "#5C9A44", "#2C5A2C")),
                )
            if rr.random() < 0.4:
                trait(
                    (x, y),
                    (x + rr.uniform(-0.6, 0.6), y - rr.uniform(1.0, 2.0)),
                    "#4A8A3A",
                    0.25,
                )

    def guampa(x, y, s):
        """Guampa (corne de bœuf), bombilla et thermos de tereré."""
        painter.save()
        painter.translate(x, y)
        painter.scale(s, s)
        disque(2, 0.4, 9, 1.0, QColor(20, 50, 20, 110))
        # Thermos bleu
        remplir(
            poly([(5.4, 0), (5.4, -11.4), (9.6, -11.4), (9.6, 0)]),
            degrade_x(5.4, 9.6, "#4A8AE8", "#1E4FA8"),
        )
        painter.fillRect(QRectF(5.2, -12.8, 4.6, 1.6), QColor("#1A1A22"))
        courbe((9.6, -9), (12, -7.4), (9.6, -3.6), "#1A1A22", 0.5)
        # Guampa en corne et cuir, liseré d'argent
        remplir(
            forme((-1.4, 0), (-2.8, -5, -3.6, -10), (3.6, -10), (2.8, -5, 1.4, 0)),
            degrade_x(-3.6, 3.6, "#B88A52", "#7A4A28", "#4E2E18"),
        )
        for k in range(3):
            yy = -2.6 - k * 2.4
            courbe(
                (-1.8 - k * 0.3, yy),
                (0, yy + 0.7),
                (1.8 + k * 0.3, yy),
                QColor(30, 14, 6, 110),
                0.22,
            )
        disque(-1.4, -6.4, 0.5, 2.2, QColor(255, 220, 170, 60))
        painter.fillRect(QRectF(-3.9, -11.0, 7.8, 1.1), QColor("#C9CDD2"))
        # Herbe verte et bombilla d'argent
        disque(0, -11.0, 3.2, 0.7, "#6AA83A")
        trait((0.6, -11.3), (3.4, -18.4), "#D8DCE2", 0.4)
        disque(3.5, -18.6, 0.7, 0.45, "#E8ECF0")
        painter.restore()

    # ------------------------------------------------------ les ruines jésuites
    def ruines():
        rr = random.Random(1767)

        # Mur de la nef, à gauche : arcades vides ouvertes sur le ciel
        mur = poly(
            [
                (5, 70),
                (5, 45),
                (8, 43),
                (10, 44.6),
                (13, 42),
                (17, 44),
                (20, 43),
                (23, 46),
                (27, 44.4),
                (30, 47),
                (33, 46),
                (36, 49),
                (38, 50),
                (38, 66),
                (5, 68),
            ]
        )
        remplir(mur, degrade_x(5, 38, "#B65A34", "#C4663A", "#A8502E"))
        maconnerie(mur, 5, 38, 42, 68, rr, 1.1)
        for i in range(4):
            x0 = 9.4 + i * 7.2
            remplir(arche(x0, x0 + 4.4, 62.6, 50.2), "#3A2016")
            remplir(
                arche(x0 + 0.8, x0 + 3.6, 62.6, 51.2),
                degrade(51, 62.6, "#8CC8F0", "#DCEEF4", "#78A845", "#4E8A32"),
            )
        painter.fillRect(QRectF(5, 63.2, 33, 1.2), QColor("#9E4828"))
        vegetation_sommet(
            [
                (7, 44.5),
                (10.4, 43.6),
                (13.6, 42.4),
                (17, 44.2),
                (20.4, 43.2),
                (23.6, 46.2),
                (27, 44.6),
            ],
            rr,
        )

        # Tour du clocher, à droite : beffroi ouvert, sommet effondré
        tour = poly(
            [
                (74, 66),
                (74, 37),
                (76, 33),
                (78, 31),
                (80, 34),
                (82, 32),
                (85, 35),
                (86, 39),
                (86, 66),
            ]
        )
        remplir(tour, degrade_x(74, 86, "#DE8A56", "#CC6C3E", "#A24E2C"))
        maconnerie(tour, 74, 86, 30, 66, rr)
        remplir(arche(77.4, 82.6, 48.6, 36.2), "#3A2016")
        remplir(arche(78.2, 81.8, 48.6, 37.2), degrade(37, 48.6, "#7CC0EE", "#C8E6F4"))
        painter.fillRect(QRectF(73.4, 49.6, 13.2, 1.3), QColor("#EAA172"))
        remplir(arche(78.4, 81.6, 61, 53.6), "#3A2016")
        painter.fillRect(QRectF(73.4, 64.6, 13.2, 1.4), QColor("#B8532E"))
        vegetation_sommet(
            [(76, 33.4), (78, 31.4), (80.4, 34.4), (82, 32.4), (84.6, 35.4)], rr
        )

        # Façade de l'église : deux niveaux, portails à plein cintre, haut ébréché
        profil = [
            (38, 66),
            (38, 39),
            (40.6, 37),
            (41.8, 38.4),
            (44, 35.4),
            (46, 36),
            (48, 32.6),
            (52, 31),
            (56, 31.6),
            (59, 33),
            (62, 32),
            (64, 35),
            (67, 34.4),
            (69, 37),
            (72, 36),
            (74, 40),
            (74, 66),
        ]
        facade = poly(profil)
        remplir(facade, degrade_x(38, 74, "#E08C58", "#D27444", "#B2592F"))
        maconnerie(facade, 38, 74, 30, 66, rr, 0.9)
        # Pilastres, corniche et soubassement
        for x in (38.2, 45.0, 54.0, 71.6):
            painter.fillRect(QRectF(x, 38, 1.2, 28), QColor(240, 170, 120, 70))
            painter.fillRect(QRectF(x + 1.2, 38, 0.5, 28), QColor(80, 30, 16, 70))
        painter.fillRect(QRectF(38, 51.2, 36, 1.5), QColor("#EAA172"))
        painter.fillRect(QRectF(38, 52.7, 36, 0.7), QColor(80, 30, 16, 90))
        painter.fillRect(QRectF(38, 64.6, 36, 1.4), QColor("#B8532E"))
        # Portails : un grand, deux petits ; la nef sans toit laisse voir le ciel
        for x0, x1, yt in ((46.4, 53.6, 47.6), (40.0, 44.4, 54.8), (55.6, 60.0, 54.8)):
            remplir(arche(x0 - 0.8, x1 + 0.8, 66, yt - 0.8), "#4A2A1C")
            remplir(
                arche(x0, x1, 66, yt),
                degrade(yt, 66, "#8CC8F0", "#DCEEF4", "#78A845", "#4E8A32"),
            )
            trait((x0, yt + 2.4), (x0, 66), QColor(40, 20, 14, 140), 0.7)
        # Fenêtre haute et niches
        remplir(arche(47.4, 52.6, 45.4, 37.6), "#3A2016")
        remplir(arche(48.2, 51.8, 45.4, 38.6), degrade(38, 45.4, "#7CC0EE", "#C8E6F4"))
        for x in (41.4, 56.4):
            remplir(arche(x, x + 2.4, 50.2, 44.6), "#4A2A1C")
            remplir(
                poly(
                    [(x + 0.9, 50.2), (x + 0.9, 46.4), (x + 1.5, 46.4), (x + 1.5, 50.2)]
                ),
                "#C9855A",
            )
            disque(x + 1.2, 45.8, 0.55, 0.55, "#C9855A")
        for x in (60.8, 66.4):
            remplir(arche(x, x + 3.2, 50, 43.4), "#3A2016")
            remplir(
                arche(x + 0.6, x + 2.6, 50, 44.2), degrade(44, 50, "#8CC8F0", "#DCEEF4")
            )
        vegetation_sommet([(p[0], p[1]) for p in profil[2:-2]], rr)

        # Éboulis au pied des murs
        for _ in range(26):
            x = rr.uniform(6, 86)
            y = rr.uniform(65.6, 69)
            w, h = rr.uniform(1.2, 2.8), rr.uniform(0.8, 1.6)
            remplir(
                poly(
                    [(x, y), (x + 0.3, y - h), (x + w, y - h * 0.8), (x + w + 0.3, y)]
                ),
                QColor(rr.choice(("#C4663A", "#A8502E", "#D27444"))),
            )

    painter.save()

    try:

        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        # 1.1 -- Ciel de l'Itapúa ----------------------------------------------
        painter.fillRect(
            QRectF(0, 0, 100, 100),
            degrade(0, 54, "#3E8FE0", "#86C4F0", "#DDEFF6", "#FFF6E2"),
        )
        halo(86, 10, 20, "#FFF6D0", 170)
        disque(86, 10, 3.6, 3.6, "#FFFBEA")
        for x, y, w in ((4, 10, 20), (40, 5, 22), (62, 20, 16)):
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
                    QColor(255, 255, 255, 220),
                )
        for x, y, e in ((56, 12, 1.0), (63, 9, 0.75), (49, 9, 0.7)):
            courbe((x - 2 * e, y), (x - e, y - 1.3 * e), (x, y), "#55606A", 0.45)
            courbe((x, y), (x + e, y - 1.3 * e), (x + 2 * e, y), "#55606A", 0.45)

        # 1.2 -- Forêt lointaine et prairie ------------------------------------
        for haut, couleur in ((44, "#7FA88A"), (47, "#5E9068")):
            ligne = [
                (x, haut + 1.6 * math.sin(x * 0.19 + haut) + 0.8 * math.sin(x * 0.47))
                for x in range(-2, 104, 2)
            ]
            remplir(poly(ligne + [(102, 56), (-2, 56)]), couleur)
        for x, y0, y1 in ((52, 52, 41), (92, 52, 40), (96, 52, 42.4)):
            palmier(x, y0, x + 0.6, y1, 0.6)
        prairie = poly([(0, 51), (100, 51), (100, 100), (0, 100)])
        remplir(prairie, degrade(51, 100, "#86B850", "#6AA03E", "#4A8530"))
        for _ in range(190):
            y = hasard.uniform(52, 100)
            x = hasard.uniform(0, 100)
            e = 0.6 + (y - 50) * 0.03
            trait(
                (x, y),
                (x + hasard.uniform(-0.5, 0.5) * e, y - 0.9 * e),
                hasard.choice(("#9AD060", "#3F7A2A", "#78B848", "#C0E080")),
                0.25,
            )
        lagune(40, 68, 38, 3.4, "#1E4A22", 130)

        # 1.3 -- Chemin de terre rouge vers le portail -------------------------
        chemin = poly([(46.4, 66.4), (53.6, 66.4), (74, 100), (26, 100)])
        remplir(chemin, degrade(66, 100, "#D07A4A", "#B25A32", "#9A4A28"))
        painter.save()
        painter.setClipPath(chemin, Qt.ClipOperation.IntersectClip)
        for k in range(14):
            y = 67 + k * 2.5 + k * k * 0.03
            trait((20, y), (80, y), QColor(255, 210, 160, 30), 0.3 + k * 0.03)
        for dx in (-4, 4):
            trait(
                (50 + dx * 0.4, 66.6),
                (50 + dx * 3.0, 100),
                QColor(110, 50, 24, 70),
                0.9,
            )
        painter.restore()

        # 1.4 -- Les ruines de la Santísima Trinidad ---------------------------
        ruines()

        # 1.5 -- Lapacho en fleurs, au premier plan à gauche -------------------
        remplir(
            forme((12, 100), (12.8, 82, 13.2, 64), (15.6, 64), (16.2, 82, 17.4, 100)),
            degrade_x(12, 17.4, "#6A4E3A", "#4A3526"),
        )
        for p0, c, p1, w in (
            ((14.2, 66), (8, 62), (5, 54), 1.7),
            ((14.6, 66), (21, 60), (26, 52), 1.7),
            ((14.4, 64), (13, 56), (15, 46), 1.5),
        ):
            courbe(p0, c, p1, "#4A3526", w)
        for dx, dy, rx, ry, c in (
            (0, 0, 15, 10, "#B8347A"),
            (-8, 4, 8, 6, "#B8347A"),
            (9, 4, 9, 6, "#B8347A"),
            (2, -6, 10, 6, "#C43C84"),
        ):
            disque(14 + dx, 46 + dy, rx, ry, c)
        for _ in range(230):
            x = max(-2, min(34, hasard.gauss(14, 8)))
            y = max(30, min(60, hasard.gauss(46, 6)))
            r = hasard.uniform(1.0, 2.5)
            disque(
                x,
                y,
                r * 1.15,
                r,
                QColor(
                    hasard.choice(
                        ("#E65C9C", "#F07CB0", "#D44C8E", "#F28CB8", "#FFB4D2")
                    )
                ),
            )
        for _ in range(110):
            x = max(-2, min(32, hasard.gauss(15, 8)))
            y = max(30, min(58, hasard.gauss(44, 6)))
            disque(x + 0.6, y - 0.6, 0.55, 0.45, "#FFE2EE")
        # Pétales tombés sur l'herbe, quelques-uns encore en l'air
        for _ in range(60):
            x = hasard.uniform(2, 38)
            y = hasard.uniform(72, 99)
            disque(
                x,
                y,
                0.55,
                0.3,
                QColor(hasard.choice(("#F28CB8", "#E65C9C", "#FFB4D2"))),
            )
        for _ in range(8):
            disque(hasard.uniform(10, 32), hasard.uniform(58, 76), 0.5, 0.3, "#F28CB8")

        # 1.6 -- Tereré posé sur l'herbe, drapeau du pays ----------------------
        guampa(64, 93, 0.95)
        trait((86, 93), (86, 60.2), "#6A5A4A", 0.5)
        disque(86, 60, 0.6, 0.6, "#D9B25A")
        drapeau(86.6, 60.8, 13, 7.8)

        # 1.7 -- Perruches en vol ----------------------------------------------
        for x, y, e in ((46, 26, 1.0), (53, 22, 0.8), (40, 21, 0.7)):
            courbe((x - 2 * e, y), (x - e, y - 1.3 * e), (x, y), "#2F7A38", 0.6)
            courbe((x, y), (x + e, y - 1.3 * e), (x + 2 * e, y), "#2F7A38", 0.6)

    finally:
        painter.restore()
