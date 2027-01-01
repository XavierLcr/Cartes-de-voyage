################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.201 – Samoa                                                              #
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


def draw_samoa_icon(painter: QPainter, centre: QPointF, taille: float):
    """To Sua Ocean Trench, gouffre turquoise sous la jungle d'Upolu (100 x 100)."""

    hasard = random.Random(4201)  # dessin identique à chaque affichage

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
        """Tache lumineuse aplatie (halo écrasé)."""
        painter.save()
        painter.translate(x, y)
        painter.scale(1, ry / rx)
        halo(0, 0, rx, couleur, alpha)
        painter.restore()

    def drapeau(x0, y0, l, h):
        """Drapeau rouge à canton bleu et Croix du Sud, qui flotte (rapport 1:2)."""

        def pt(u, v):
            return (
                x0 + u * l / 24,
                y0 + v * h / 12 + 0.6 * (u / 24) * math.sin(u * 0.5),
            )

        def rect(u0, u1, v0, v1, couleur):
            haut = [pt(u0 + (u1 - u0) * k / 8, v0) for k in range(9)]
            bas = [pt(u1 - (u1 - u0) * k / 8, v1) for k in range(9)]
            remplir(poly(haut + bas), couleur)

        def etoile(u, v, r):
            points = []
            for k in range(10):
                ang = -math.pi / 2 + k * math.pi / 5
                rayon = r if k % 2 == 0 else r * 0.42
                points.append(pt(u + rayon * math.cos(ang), v + rayon * math.sin(ang)))
            remplir(poly(points), "#FFFFFF")

        rect(0, 24, 0, 12, "#CE1126")
        rect(0, 12, 0, 6, "#002B7F")
        for u, v, r in (
            (6.4, 1.3, 1.1),
            (5.3, 4.8, 1.1),
            (3.2, 3.0, 1.1),
            (8.7, 2.7, 1.1),
            (7.1, 3.9, 0.6),
        ):
            etoile(u, v, r)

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
        disque(x1 - 0.4, y1 + 1, 1.0, 1.0, "#7A5A32")

    def arbre(x, y, r, clair="#4F9A4A", sombre="#2A6A36"):
        trait((x, y), (x, y - r * 0.8), "#5C4533", r * 0.25)
        disque(x, y - r * 1.2, r, r * 0.85, sombre)
        disque(x - r * 0.35, y - r * 1.4, r * 0.7, r * 0.6, clair)
        disque(x + r * 0.4, y - r * 1.0, r * 0.6, r * 0.5, clair)

    def fale(x, y, l, h):
        """Fale samoan : toit de chaume en dôme sur poteaux, socle de pierre."""
        remplir(
            poly(
                [
                    (x - l / 2 - 1, y),
                    (x - l / 2, y - 1.6),
                    (x + l / 2, y - 1.6),
                    (x + l / 2 + 1, y),
                ]
            ),
            degrade(y - 1.6, y, "#B4B0A4", "#7C786C"),
        )
        yb = y - 1.6 - h * 0.34
        ytop = yb - h * 0.7
        xl, xr = x - l / 2 - 1.2, x + l / 2 + 1.2
        remplir(
            poly(
                [
                    (x - l / 2, y - 1.6),
                    (x - l / 2, yb),
                    (x + l / 2, yb),
                    (x + l / 2, y - 1.6),
                ]
            ),
            degrade(yb, y, "#2A2016", "#4A3A28"),
        )
        for k in range(7):
            px = x - l / 2 + 0.6 + k * (l - 1.2) / 6
            trait((px, y - 1.6), (px, yb), "#7A5636", 0.8)
        toit = forme(
            (xl, yb),
            (xl, ytop, x, ytop),
            (xr, ytop, xr, yb),
            (x, yb + h * 0.12, xl, yb),
        )
        remplir(toit, degrade(ytop, yb, "#E2BC72", "#B88A44"))
        painter.save()
        painter.setClipPath(toit, Qt.ClipOperation.IntersectClip)
        for k in range(-7, 8):
            trait(
                (x + k * 0.25, ytop),
                (x + k * l / 12, yb + 1),
                QColor(120, 86, 40, 110),
                0.25,
            )
        painter.restore()
        courbe((xl, yb), (x, yb + h * 0.12), (xr, yb), QColor(110, 76, 36, 200), 0.6)
        disque(x, ytop + 0.2, 0.7, 0.5, "#8A6232")

    def buisson(x, y, r):
        """Buisson d'hibiscus (fleur nationale)."""
        for dx, dy, rx, ry, c in (
            (-0.9, 0.0, 1.0, 0.7, "#2A6A32"),
            (0.9, -0.1, 1.0, 0.7, "#2A6A32"),
            (0.0, -0.5, 0.9, 0.7, "#3F8A3E"),
            (-0.4, -0.9, 0.6, 0.5, "#4FA04A"),
            (0.5, -0.8, 0.6, 0.5, "#4FA04A"),
        ):
            disque(x + dx * r, y + dy * r, rx * r, ry * r, c)
        for dx, dy in (
            (-1.0, -0.3),
            (0.2, -1.0),
            (0.9, -0.2),
            (-0.2, 0.2),
            (0.5, -0.7),
        ):
            fx, fy, fr = x + dx * r, y + dy * r, r * 0.3
            for k in range(5):
                a = k * 2 * math.pi / 5
                disque(
                    fx + fr * 0.7 * math.cos(a),
                    fy + fr * 0.55 * math.sin(a),
                    fr * 0.6,
                    fr * 0.5,
                    "#E02A3C",
                )
            disque(fx, fy, fr * 0.35, fr * 0.3, "#FFD34A")

    def baigneur(x, y, s, short):
        """Baigneur de dos, qui grimpe l'échelle."""
        painter.save()
        painter.translate(x, y)
        painter.scale(s, s)
        trait((-0.7, 2.4), (-0.9, 5.4), "#B97A4C", 0.9)
        trait((0.7, 2.4), (0.9, 5.4), "#B97A4C", 0.9)
        remplir(poly([(-1.5, 0.2), (1.5, 0.2), (1.3, 3.0), (-1.3, 3.0)]), short)
        remplir(poly([(-1.4, -3.0), (1.4, -3.0), (1.5, 0.4), (-1.5, 0.4)]), "#C58A58")
        trait((-1.4, -2.6), (-2.1, -5.2), "#B97A4C", 0.8)
        trait((1.4, -2.6), (2.1, -5.2), "#B97A4C", 0.8)
        disque(0, -4.3, 1.15, 1.2, "#B97A4C")
        disque(0, -4.8, 1.25, 0.9, "#2A1A12")
        painter.restore()

    # ------------------------------------------------------------- géométrie
    centre_fosse = (50, 56)
    rx_bord, ry_bord = 49, 22  # bord du gouffre
    centre_eau = (50, 66)
    rx_eau, ry_eau = 34, 12  # surface de l'eau

    def point_bord(theta):
        return (
            centre_fosse[0] + rx_bord * math.cos(theta),
            centre_fosse[1] + ry_bord * math.sin(theta),
        )

    def point_eau(theta):
        return (
            centre_eau[0] + rx_eau * math.cos(theta),
            centre_eau[1] + ry_eau * math.sin(theta),
        )

    def y_bord_proche(x):
        return centre_fosse[1] + ry_bord * math.sqrt(
            max(0.0, 1 - ((x - centre_fosse[0]) / rx_bord) ** 2)
        )

    painter.save()

    try:

        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        # 1.1 -- Ciel du Pacifique Sud -----------------------------------------
        painter.fillRect(
            QRectF(0, 0, 100, 100),
            degrade(0, 22, "#2E8FE0", "#7CC4F0", "#CBEAF6"),
        )
        halo(82, 9, 20, "#FFF6D0", 170)
        disque(82, 9, 3.6, 3.6, "#FFFBEA")
        for x, y, w in ((30, 7, 22), (58, 4, 16), (4, 12, 18)):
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
        for x, y, e in ((60, 12, 1.0), (67, 9, 0.75)):
            courbe((x - 2 * e, y), (x - e, y - 1.3 * e), (x, y), "#6A8AA8", 0.55)
            courbe((x, y), (x + e, y - 1.3 * e), (x + 2 * e, y), "#6A8AA8", 0.55)
            courbe((x - 2 * e, y), (x - e, y - 1.3 * e), (x, y), "#FFFFFF", 0.35)
            courbe((x, y), (x + e, y - 1.3 * e), (x + 2 * e, y), "#FFFFFF", 0.35)

        # 1.2 -- L'océan, derrière la forêt côtière ----------------------------
        painter.fillRect(QRectF(0, 19, 100, 14), degrade(19, 31, "#1B6EB8", "#2E9AD2"))
        for _ in range(26):
            x, y = hasard.uniform(0, 100), hasard.uniform(20, 28)
            trait((x, y), (x + hasard.uniform(2, 7), y), QColor(255, 255, 255, 90), 0.2)
        trait((0, 25.4), (100, 25.4), QColor(255, 255, 255, 170), 0.5)
        for _ in range(30):
            x = hasard.uniform(0, 100)
            trait(
                (x, 25.6),
                (x + hasard.uniform(1, 4), 25.6),
                QColor(255, 255, 255, 230),
                0.6,
            )

        # 1.3 -- Le sol : pelouse du site, du vert tendre au vert profond ------
        sol = forme((0, 31), (25, 28, 50, 30), (75, 32, 100, 29), (100, 100), (0, 100))
        remplir(sol, degrade(28, 100, "#4E8C3A", "#5FA042", "#3F7A2E"))
        for _ in range(170):
            y = hasard.uniform(32, 100)
            x = hasard.uniform(0, 100)
            e = 0.6 + (y - 30) * 0.03
            trait(
                (x, y),
                (x + hasard.uniform(-0.5, 0.5) * e, y - 0.9 * e),
                hasard.choice(("#7DB852", "#2F6A26", "#6FAE48", "#A6CC6A")),
                0.25,
            )

        # 1.4 -- Forêt côtière derrière le gouffre -----------------------------
        for _ in range(26):
            x = hasard.choice((hasard.uniform(0, 34), hasard.uniform(56, 100)))
            y = hasard.uniform(31, 36)
            arbre(x, y, hasard.uniform(2.6, 5.2))
        for _ in range(12):
            x = hasard.uniform(34, 56)
            arbre(x, hasard.uniform(31, 33.5), hasard.uniform(1.6, 2.4))
        palmier(94, 38, 92, 19, 0.9)
        palmier(60, 35, 62, 22, 0.7)

        # 1.5 -- Fale samoan et drapeau national -------------------------------
        fale(79, 34.6, 20, 12)
        trait((40, 35), (40, 13.4), "#6A5A4A", 0.5)
        disque(40, 13.2, 0.6, 0.6, "#D9B25A")
        drapeau(40.6, 14.2, 18, 9)

        # 1.6 -- Le gouffre : parois de lave, eau turquoise, échelle -----------
        rim = QPainterPath()
        rim.addEllipse(QPointF(*centre_fosse), rx_bord, ry_bord)
        eau = QPainterPath()
        eau.addEllipse(QPointF(*centre_eau), rx_eau, ry_eau)

        painter.save()
        painter.setClipPath(rim, Qt.ClipOperation.IntersectClip)
        painter.fillPath(rim, degrade(34, 78, "#8E7E68", "#5C5448", "#2E3C3C"))
        # Strates de lave, resserrées en entonnoir vers l'eau
        painter.setBrush(Qt.BrushStyle.NoBrush)
        for k in range(1, 8):
            t = k / 8
            painter.setPen(QPen(QColor(30, 26, 22, 85), 0.3))
            painter.drawEllipse(
                QPointF(50, 56 + 10 * t), rx_bord - 15 * t, ry_bord - 10 * t
            )
        painter.setPen(Qt.PenStyle.NoPen)
        # Fissures verticales
        for _ in range(70):
            th = hasard.uniform(0, 2 * math.pi)
            x1, y1 = point_bord(th)
            x2, y2 = point_eau(th + hasard.uniform(-0.05, 0.05))
            t0 = hasard.uniform(0.0, 0.6)
            t1 = t0 + hasard.uniform(0.15, 0.4)
            trait(
                (x1 + (x2 - x1) * t0, y1 + (y2 - y1) * t0),
                (x1 + (x2 - x1) * t1, y1 + (y2 - y1) * t1),
                (
                    QColor(25, 22, 20, 110)
                    if hasard.random() < 0.7
                    else QColor(255, 235, 200, 60)
                ),
                hasard.uniform(0.2, 0.5),
            )
        # Mousses et fougères accrochées aux corniches
        for _ in range(90):
            th = hasard.uniform(math.pi * 0.85, math.pi * 2.15)
            t = hasard.uniform(0.04, 0.95)
            x = 50 + (rx_bord - 15 * t) * math.cos(th)
            y = 56 + 10 * t + (ry_bord - 10 * t) * math.sin(th)
            disque(
                x,
                y,
                hasard.uniform(0.6, 1.7),
                hasard.uniform(0.4, 0.9),
                QColor(hasard.choice(("#3F7A36", "#5C9A44", "#2C5A2C"))),
            )
        lagune(70, 46, 16, 10, "#FFE9B0", 100)
        penombre = QLinearGradient(0, 38, 0, 80)
        penombre.setColorAt(0, QColor(10, 30, 35, 0))
        penombre.setColorAt(1, QColor(10, 30, 35, 150))
        painter.fillRect(QRectF(0, 38, 100, 42), penombre)

        # Eau profonde : du bleu intense au centre au turquoise sur les bords
        painter.save()
        painter.translate(*centre_eau)
        painter.scale(1, ry_eau / rx_eau)
        g = QRadialGradient(0, 0, rx_eau)
        g.setColorAt(0.0, QColor("#07498A"))
        g.setColorAt(0.5, QColor("#0F86B6"))
        g.setColorAt(1.0, QColor("#4CDCC6"))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(g)
        painter.drawEllipse(QPointF(0, 0), rx_eau, rx_eau)
        painter.restore()
        painter.save()
        painter.setClipPath(eau, Qt.ClipOperation.IntersectClip)
        ombre = QLinearGradient(0, 53, 0, 68)
        ombre.setColorAt(0, QColor(4, 40, 60, 190))
        ombre.setColorAt(1, QColor(4, 40, 60, 0))
        painter.fillRect(QRectF(10, 53, 80, 16), ombre)
        lagune(62, 67, 16, 5, "#C8FFF0", 130)
        for _ in range(60):
            x, y = hasard.uniform(18, 82), hasard.uniform(56, 78)
            trait(
                (x, y),
                (x + hasard.uniform(2, 7), y),
                (
                    QColor(255, 255, 255, 110)
                    if hasard.random() < 0.6
                    else QColor(8, 70, 120, 90)
                ),
                0.22,
            )
        painter.restore()

        # Tunnel qui rejoint l'océan, ouvert au pied de la paroi
        remplir(
            forme((68.4, 57.4), (68.2, 52.2, 72.2, 51.0), (76.2, 52.2, 75.8, 57.4)),
            degrade(51, 57.4, "#0A2A30", "#2FB8B6"),
        )
        lagune(72.2, 58, 6, 1.8, "#BFFFF0", 170)

        # Ponton du bas, échelle et baigneurs
        remplir(
            poly([(24.5, 55.4), (38.5, 55.4), (40.6, 58.4), (22.4, 58.4)]),
            degrade(55, 58.4, "#C79A64", "#8F6840"),
        )
        remplir(
            poly([(22.4, 58.4), (40.6, 58.4), (40.6, 59.6), (22.4, 59.6)]), "#4A3524"
        )
        for x in (24.4, 30.6, 38.2):
            trait((x, 59.4), (x, 63.4), "#4A3524", 0.9)
        trait((29.4, 34.6), (31.0, 55.6), "#B88A56", 0.7)
        trait((32.2, 34.6), (33.8, 55.6), "#B88A56", 0.7)
        trait((29.4, 34.6), (31.0, 55.6), QColor(60, 40, 20, 90), 0.2)
        for k in range(14):
            t = k / 13
            yy = 36.0 + t * 19.2
            xx = 29.4 + t * 1.6
            trait((xx, yy), (xx + 2.8, yy), "#D2A66A", 0.55)
            trait((xx, yy + 0.35), (xx + 2.8, yy + 0.35), QColor(60, 40, 20, 80), 0.18)
        baigneur(31.2, 46.4, 0.95, "#2E6FD0")
        # Baigneur dans l'eau et ses rides
        disque(58, 68.4, 1.1, 1.0, "#2A1A12")
        disque(58, 68.7, 1.0, 0.9, "#B97A4C")
        disque(58, 68.2, 1.1, 0.6, "#2A1A12")
        courbe((56.8, 69.4), (54.6, 70.8), (52.8, 69.8), "#B97A4C", 0.8)
        courbe((59.2, 69.4), (61.4, 70.8), (63.4, 69.8), "#B97A4C", 0.8)
        for k in (1, 2, 3):
            courbe(
                (58 - 3 * k, 70.6 + 0.5 * k),
                (58, 71.8 + 0.8 * k),
                (58 + 3 * k, 70.6 + 0.5 * k),
                QColor(255, 255, 255, 150 - 30 * k),
                0.25,
            )
        # Bouée orange posée sur le ponton
        disque(36.2, 55.6, 1.5, 0.8, "#F2762E")
        disque(36.2, 55.6, 0.7, 0.35, "#C8A06A")
        painter.restore()

        # Lèvre du gouffre
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.setPen(QPen(QColor("#2A4A22"), 1.3))
        painter.drawEllipse(QPointF(*centre_fosse), rx_bord, ry_bord)
        painter.setPen(QPen(QColor("#86BE52"), 0.7))
        painter.drawEllipse(
            QPointF(centre_fosse[0], centre_fosse[1] + 0.7), rx_bord, ry_bord
        )
        painter.setPen(Qt.PenStyle.NoPen)

        # Plateforme d'accès en haut de l'échelle
        remplir(
            poly([(23, 33.4), (38, 33.4), (39.4, 35.8), (21.6, 35.8)]),
            degrade(33, 36, "#C79A64", "#8F6840"),
        )
        for x in (24.4, 28, 32, 36):
            trait((x, 33.4), (x - 0.2, 30.4), "#8A5A32", 0.5)
        trait((24.2, 30.8), (36.4, 30.8), "#8A5A32", 0.4)

        # Végétation qui déborde sur la paroi du fond, lianes retombantes
        for _ in range(150):
            th = hasard.uniform(math.pi * 0.88, math.pi * 2.12)
            x, y = point_bord(th)
            r = hasard.uniform(1.0, 2.6)
            disque(
                x + hasard.uniform(-0.8, 0.8),
                y - 0.2 + hasard.uniform(-0.6, 1.4),
                r * 1.2,
                r,
                hasard.choice(("#1E5A2E", "#2C7A3C", "#3F9A4A", "#6DBE62")),
            )
        for _ in range(34):
            th = hasard.uniform(math.pi * 0.95, math.pi * 2.05)
            x, y = point_bord(th)
            courbe(
                (x, y + 0.8),
                (x + hasard.uniform(-1.4, 1.4), y + hasard.uniform(3, 5)),
                (x + hasard.uniform(-1.8, 1.8), y + hasard.uniform(5, 9)),
                QColor(40, 110, 50, 200),
                0.4,
            )

        # 1.7 -- Barrière de bois au bord du gouffre, à droite -----------------
        xs = (64, 70, 76, 82, 88, 93)
        for i, x in enumerate(xs):
            yb = y_bord_proche(x) + 1.0
            trait((x, yb), (x, yb - 4.0), "#7A4E2C", 0.9)
            if i + 1 < len(xs):
                x2 = xs[i + 1]
                yb2 = y_bord_proche(x2) + 1.0
                trait((x, yb - 3.2), (x2, yb2 - 3.2), "#A06A3C", 0.5)
                trait((x, yb - 1.6), (x2, yb2 - 1.6), "#A06A3C", 0.5)

        # 1.8 -- Dalles du chemin d'accès --------------------------------------
        for y, w, h in ((98, 7, 2.6), (92, 6, 2.2), (86.6, 5, 1.9), (82.4, 4.2, 1.6)):
            xx = 50 + (98 - y) * -0.1
            remplir(
                forme(
                    (xx - w / 2, y),
                    (xx - w / 2 + 0.4, y - h),
                    (xx + w / 2 - 0.4, y - h),
                    (xx + w / 2, y),
                ),
                degrade(y - h, y, "#CFC8B4", "#A9A18C"),
            )

        # 1.9 -- Premier plan : palmier en cadre, hibiscus et pelouse ----------
        palmier(3, 98, 9, 26, 1.35)
        buisson(18, 93, 6)
        buisson(86, 95, 7)
        buisson(97, 80, 4.5)

    finally:
        painter.restore()
