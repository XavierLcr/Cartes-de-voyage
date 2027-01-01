################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.149 – Monaco                                                             #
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


def draw_monaco_icon(painter: QPainter, centre: QPointF, taille: float):
    """Port Hercule, Rocher et Palais princier, colline de Monte-Carlo (100 x 100)."""

    hasard = random.Random(4149)  # dessin identique à chaque affichage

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

    def creneaux(x0, x1, y, h, pas, couleur, ombre=None):
        x = x0
        while x < x1 - 0.2:
            largeur = min(pas * 0.55, x1 - x)
            painter.fillRect(QRectF(x, y - h, largeur, h + 0.3), QColor(couleur))
            if ombre:
                painter.fillRect(
                    QRectF(x + largeur * 0.62, y - h, largeur * 0.38, h + 0.3),
                    QColor(ombre),
                )
            x += pas

    def drapeau(x0, y0, l, h):
        """Drapeau rouge et blanc, qui flotte (rapport 4:5)."""

        def pt(u, v):
            return (
                x0 + u * l / 25,
                y0 + v * h / 20 + 0.6 * (u / 25) * math.sin(u * 0.5),
            )

        def rect(u0, u1, v0, v1, couleur):
            haut = [pt(u0 + (u1 - u0) * k / 8, v0) for k in range(9)]
            bas = [pt(u1 - (u1 - u0) * k / 8, v1) for k in range(9)]
            remplir(poly(haut + bas), couleur)

        rect(0, 25, 0, 10, "#CE1126")
        rect(0, 25, 10, 20, "#F8F4EA")
        trait(pt(0, 20), pt(25, 20), QColor(120, 110, 100, 120), 0.3)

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

    def pin(x, y, h):
        """Pin d'Alep en parasol, sur la roche."""
        courbe(
            (x, y),
            (x + h * 0.08, y - h * 0.5),
            (x - h * 0.05, y - h),
            "#5A4030",
            max(0.3, h * 0.05),
        )
        for dx, dy, rx, ry, c in (
            (0, 0, 0.42, 0.15, "#2A5A32"),
            (-0.26, 0.06, 0.28, 0.12, "#2A5A32"),
            (0.26, 0.03, 0.26, 0.12, "#356A3A"),
            (0.0, -0.07, 0.32, 0.11, "#4A8648"),
        ):
            disque(x - 0.05 * h + dx * h, y - h + dy * h, rx * h, ry * h, c)

    def immeuble(x, y, w, h, c, rr):
        """Immeuble méditerranéen : façade claire, volets, toit."""
        base = QColor(c)
        remplir(
            poly([(x, y + h), (x, y), (x + w, y), (x + w, y + h)]),
            degrade_x(x, x + w, base.lighter(108).name(), c, base.darker(114).name()),
        )
        if rr.random() < 0.5:
            remplir(
                poly(
                    [(x - 0.3, y + 0.2), (x + w / 2, y - 1.6), (x + w + 0.3, y + 0.2)]
                ),
                degrade_x(x, x + w, "#C8663E", "#9E4A2E"),
            )
        else:
            painter.fillRect(QRectF(x - 0.3, y - 0.5, w + 0.6, 0.9), QColor("#CDB994"))
        nx = max(2, int(w / 1.9))
        ny = max(2, int(h / 2.4))
        for i in range(nx):
            for j in range(ny):
                wx = x + 0.7 + i * (w - 1.4) / nx
                wy = y + 1.1 + j * (h - 1.7) / ny
                painter.fillRect(QRectF(wx, wy, 0.75, 1.2), QColor("#4A6178"))
                if rr.random() < 0.5:
                    painter.fillRect(
                        QRectF(wx - 0.42, wy, 0.36, 1.2), QColor("#7A9A78")
                    )
                    painter.fillRect(
                        QRectF(wx + 0.81, wy, 0.36, 1.2), QColor("#7A9A78")
                    )
        painter.fillRect(QRectF(x + w - 0.5, y, 0.5, h), QColor(60, 40, 30, 40))

    def tour_carree(x0, x1, ytop, ybase, couleur="#EBCBA4"):
        remplir(
            poly([(x0, ybase), (x0, ytop), (x1, ytop), (x1, ybase)]),
            degrade_x(x0, x1, "#F4D8B4", couleur, "#C99D74"),
        )
        for k in range(1, int((ybase - ytop) / 3.2)):
            trait(
                (x0, ytop + k * 3.2),
                (x1, ytop + k * 3.2),
                QColor(150, 110, 70, 70),
                0.2,
            )
        painter.fillRect(QRectF(x0 - 0.7, ytop, x1 - x0 + 1.4, 1.8), QColor("#D6A878"))
        creneaux(x0 - 0.7, x1 + 0.7, ytop, 1.5, 1.8, "#EBCBA4", "#C99D74")
        remplir(
            forme(
                (x0 + 1.4, ytop + 7.4),
                (x0 + 1.4, ytop + 5.4),
                (x0 + 2.2, ytop + 4.4),
                (x0 + 3.0, ytop + 5.4),
                (x0 + 3.0, ytop + 7.4),
            ),
            "#4A3E4C",
        )

    def petit_bateau(x, y, s, coque="#F4F4F0"):
        painter.save()
        painter.translate(x, y)
        painter.scale(s, s)
        remplir(poly([(-3.4, -0.6), (3.4, -0.6), (2.6, 0.9), (-2.8, 0.9)]), coque)
        remplir(poly([(-1.4, -0.6), (-1.0, -2.0), (1.6, -2.0), (2, -0.6)]), "#EEF2F4")
        painter.fillRect(QRectF(-0.6, -1.7, 1.4, 0.6), QColor("#3A4C68"))
        trait((0.4, -2.0), (0.4, -6.6), "#5A5A66", 0.22)
        painter.restore()

    def voilier(x, y, s):
        """Voilier toutes voiles dehors."""
        painter.save()
        painter.translate(x, y)
        painter.scale(s, s)
        disque(0, 3.0, 17, 1.2, QColor(6, 30, 70, 110))
        remplir(
            poly([(0.8, -25), (0.8, -3.2), (11, -3.6)]),
            degrade_x(0, 11, "#FFFFFF", "#E8EEF2"),
        )
        remplir(
            poly([(-0.8, -24), (-0.8, -3.2), (-12.4, -2.8)]),
            degrade_x(-12, 0, "#D7E4EE", "#F2F6F8"),
        )
        trait((0, -1.8), (0, -26), "#9A9AA4", 0.45)
        trait((0.8, -3.2), (11.4, -3.4), "#8A8A92", 0.3)
        remplir(
            forme(
                (-14, -1.4),
                (-12, 2.4, -4, 2.4),
                (10, 2.6, 16, -1.6),
                (0, -2.4, -14, -1.4),
            ),
            degrade(-2, 3, "#FFFFFF", "#DDE4E8"),
        )
        courbe((-13, -0.4), (1, 0.4), (15, -0.6), "#1E3A5F", 0.7)
        painter.restore()

    def yacht(x, y, s):
        """Grand yacht à moteur, vu de profil, étrave à gauche."""
        painter.save()
        painter.translate(x, y)
        painter.scale(s, s)
        disque(0, 3.4, 34, 1.5, QColor(6, 30, 60, 130))
        # Superstructure : trois ponts
        remplir(
            poly([(-20, -5), (-18, -11), (16, -11), (22, -5)]),
            degrade(-11, -5, "#FFFFFF", "#E6EAEC"),
        )
        remplir(
            poly([(-17, -9.8), (14.6, -9.8), (16.8, -7.2), (-18, -7.2)]),
            degrade(-10, -7, "#1E2A44", "#3E5276"),
        )
        for k in range(-5, 5):
            trait(
                (k * 3.4, -9.8), (k * 3.4 + 0.9, -7.2), QColor(255, 255, 255, 70), 0.3
            )
        remplir(
            poly([(-12, -11), (-10, -16.4), (12, -16.4), (16, -11)]),
            degrade(-16, -11, "#FFFFFF", "#E8ECEE"),
        )
        remplir(
            poly([(-9, -15.2), (10.6, -15.2), (12.4, -12.6), (-10, -12.6)]),
            degrade(-15, -12, "#1E2A44", "#3E5276"),
        )
        remplir(poly([(-4, -16.4), (-3, -20.4), (8, -20.4), (10, -16.4)]), "#F6F8F8")
        remplir(
            poly([(-2.4, -19.4), (7.2, -19.4), (8.2, -17.4), (-3, -17.4)]), "#2A3A5A"
        )
        trait((3, -20.4), (3, -30), "#C8C8CC", 0.5)
        disque(3, -27, 2.4, 0.5, "#BBBBC0")
        trait((3, -30), (3, -32.4), "#C8C8CC", 0.25)
        # Coque : blanche, liseré bleu marine, ligne de flottaison
        remplir(
            forme(
                (-31, -4.4),
                (-30, 0.6, -24, 2.4),
                (6, 3.6, 26, 2.6),
                (29, 1.8),
                (29.6, -3.6),
                (26, -4.8),
                (-12, -5.2),
                (-24, -5, -31, -4.4),
            ),
            degrade(-5, 3, "#FFFFFF", "#E2E8EC"),
        )
        courbe((-29.6, -2.4), (0, -1.6), (28.8, -2.6), "#1E3A5F", 1.0)
        courbe((-25, 1.4), (2, 3), (26, 2.2), "#8A2A2A", 0.8)
        painter.fillRect(QRectF(16, -5.4, 12, 0.7), QColor("#C9A97A"))
        for k in range(8):
            xx = -24 + k * 6.4
            disque(xx, -3.6, 0.5, 0.5, QColor("#2A3A5A"))
        trait((-30.4, -4.6), (-21, -6.2), QColor(255, 255, 255, 200), 0.3)
        painter.restore()

    def casino():
        """Casino de Monte-Carlo : deux tours à dômes de cuivre vert."""
        remplir(
            poly([(10, 41), (10, 36.4), (35, 36.4), (35, 41)]),
            degrade(36, 41, "#BDB090", "#8E8268"),
        )
        painter.fillRect(QRectF(10, 36.4, 25, 0.8), QColor("#E2D6BA"))
        # Corps et fronton
        remplir(
            poly([(14, 36.4), (14, 28.6), (31, 28.6), (31, 36.4)]),
            degrade_x(14, 31, "#F6EAD0", "#EBD9B6", "#CDB68C"),
        )
        remplir(poly([(18.4, 28.6), (22.5, 25.4), (26.6, 28.6)]), "#F2E4C4")
        disque(22.5, 27.6, 0.7, 0.7, "#B89A5A")
        # Tours d'angle et dômes de cuivre
        for x0 in (11.6, 28.6):
            remplir(
                poly([(x0, 36.4), (x0, 24), (x0 + 4.8, 24), (x0 + 4.8, 36.4)]),
                degrade_x(x0, x0 + 4.8, "#F6EAD0", "#E6D2AC", "#C4AC82"),
            )
            painter.fillRect(QRectF(x0 - 0.5, 24, 5.8, 0.9), QColor("#CFB98C"))
            remplir(
                forme(
                    (x0 - 0.3, 24),
                    (x0 - 0.3, 19.6, x0 + 2.4, 19.2),
                    (x0 + 5.1, 19.6, x0 + 5.1, 24),
                ),
                degrade_x(x0, x0 + 4.8, "#8FC4AE", "#5E9C88", "#3F7A6A"),
            )
            trait((x0 + 2.4, 19.2), (x0 + 2.4, 16.8), "#C9B070", 0.3)
            remplir(
                forme(
                    (x0 + 1.4, 33),
                    (x0 + 1.4, 29.6),
                    (x0 + 2.4, 28.2),
                    (x0 + 3.4, 29.6),
                    (x0 + 3.4, 33),
                ),
                "#3E4A5C",
            )
        # Colonnade et fenêtres
        for k in range(7):
            x = 16 + k * 2.5
            remplir(
                forme(
                    (x, 35.4),
                    (x, 31.4),
                    (x + 0.6, 30.4),
                    (x + 1.2, 31.4),
                    (x + 1.2, 35.4),
                ),
                "#4A5A6C",
            )
        for k in range(8):
            trait(
                (15.4 + k * 2.4, 29.6),
                (15.4 + k * 2.4, 36.4),
                QColor(150, 120, 80, 120),
                0.3,
            )
        painter.fillRect(QRectF(14, 33.6, 17, 0.6), QColor("#D4BE8C"))

    def hauteurs(x):
        return 22 + (max(0.0, x) / 46) ** 1.5 * 30

    def colline_monte_carlo():
        """Quartier de Monte-Carlo : immeubles en gradins, jardins, casino."""
        rr = random.Random(1492)
        points = [(x, hauteurs(x)) for x in range(-2, 48, 2)]
        remplir(
            poly(points + [(47, 56), (47, 58), (-2, 58)]),
            degrade(22, 56, "#86A870", "#5C8456"),
        )
        couleurs = (
            "#EBCB9E",
            "#F2DFC0",
            "#E8B79A",
            "#E9C6C0",
            "#F5EFE2",
            "#D9A87A",
            "#EED6B0",
        )
        for ylev in [24 + 4.6 * k for k in range(8)]:
            x = -3 + rr.uniform(0, 3)
            while x < 46:
                w = rr.uniform(4.8, 7.2)
                if x + w <= 47.5 and ylev >= hauteurs(x + w * 0.3) - 1.5:
                    immeuble(x, ylev, w, rr.uniform(6.2, 8.8), rr.choice(couleurs), rr)
                    x += w + rr.uniform(0.1, 1.0)
                else:
                    x += w * 0.7
        casino()
        for _ in range(34):
            x = rr.uniform(0, 45)
            y = rr.uniform(hauteurs(x) + 2, 55)
            r = rr.uniform(1.1, 2.1)
            disque(x, y, r * 1.1, r, rr.choice(("#2F6A38", "#3F8A44", "#58A050")))
        palmier(9, 44, 9.6, 35, 0.6)
        palmier(35, 49, 35.6, 40, 0.6)
        palmier(5, 52, 5.6, 42, 0.6)

    def rocher_et_palais():
        """Le Rocher de Monaco, ses remparts et le Palais princier."""
        rr = random.Random(777)
        roche = forme(
            (54, 60),
            (53.5, 48, 56.5, 41),
            (59, 36, 66, 34.6),
            (82, 33.6, 100, 33.2),
            (100, 60),
        )
        remplir(roche, degrade_x(54, 100, "#E6D8BC", "#C6B492", "#9C8A6C"))
        painter.save()
        painter.setClipPath(roche, Qt.ClipOperation.IntersectClip)
        for k in range(1, 8):
            y = 34 + k * 3.4
            courbe(
                (52, y),
                (76, y + rr.uniform(-1, 1.4)),
                (101, y - 0.4),
                QColor(90, 70, 50, 70),
                0.25,
            )
        for _ in range(60):
            x, y0 = rr.uniform(55, 99), rr.uniform(37, 55)
            trait(
                (x, y0),
                (x + rr.uniform(-0.6, 0.6), y0 + rr.uniform(2, 7)),
                QColor(80, 62, 44, 90),
                rr.uniform(0.2, 0.5),
            )
        for _ in range(24):
            disque(
                rr.uniform(55, 99),
                rr.uniform(40, 58),
                rr.uniform(0.8, 2.0),
                rr.uniform(0.5, 1.0),
                QColor(rr.choice(("#6F8A4C", "#88A05A", "#5C7646"))),
            )
        ombre = QLinearGradient(0, 46, 0, 60)
        ombre.setColorAt(0, QColor(40, 50, 60, 0))
        ombre.setColorAt(1, QColor(40, 50, 60, 120))
        painter.fillRect(QRectF(52, 46, 50, 14), ombre)
        painter.restore()
        for x, y, h in (
            (60.5, 55, 5.4),
            (70, 53.4, 5.8),
            (83, 53, 6.2),
            (92, 52.6, 5.8),
            (98, 52, 5),
        ):
            pin(x, y, h)

        # Vieille ville sur le plateau, derrière le palais
        for x, y, w, h, c in (
            (55.6, 29.4, 5.2, 6.4, "#F2DFC0"),
            (94.2, 28.2, 5.6, 7.6, "#EBCB9E"),
            (97.6, 30.8, 4.6, 5.4, "#E8B79A"),
        ):
            immeuble(x, y, w, h, c, rr)

        # Palais princier : corps, toits, tours
        for pts in (
            [(66.4, 26), (68.4, 22.4), (72, 22.4), (73, 26)],
            [(80, 26), (81, 22.8), (87, 22.8), (88.6, 26)],
        ):
            remplir(poly(pts), degrade(22, 26, "#D27A52", "#A8502F"))
        remplir(
            poly([(63, 34.8), (63, 25.6), (93, 25.6), (93, 34.8)]),
            degrade_x(63, 93, "#F2D6B2", "#E4BE96", "#C99D74"),
        )
        painter.fillRect(QRectF(63, 25.6, 30, 1.0), QColor("#F8EAD0"))
        creneaux(63, 93, 25.6, 1.3, 3.0, "#EBCBA4", "#C99D74")
        for k in range(10):
            x = 64.2 + k * 2.9
            remplir(
                forme(
                    (x, 31), (x, 29.2), (x + 0.5, 28.4), (x + 1.0, 29.2), (x + 1.0, 31)
                ),
                "#5A4A56",
            )
            painter.fillRect(QRectF(x, 32.2, 1.0, 1.8), QColor("#5A4A56"))
        tour_carree(61.2, 66.8, 17.6, 34.8)
        tour_carree(72.6, 79.6, 13.4, 34.8, "#E8C49C")
        tour_carree(84.2, 88.4, 20.6, 34.8)
        # Tour ronde à droite
        cx, r = 92.0, 3.5
        remplir(
            forme((cx - r, 34.8), (cx - r, 19.6), (cx + r, 19.6), (cx + r, 34.8)),
            degrade_x(cx - r, cx + r, "#F4D8B4", "#E0B88C", "#B98E66"),
        )
        painter.fillRect(
            QRectF(cx - r - 0.6, 19.6, 2 * r + 1.2, 1.6), QColor("#D6A878")
        )
        creneaux(cx - r - 0.6, cx + r + 0.6, 19.6, 1.5, 1.8, "#EBCB9E", "#B98E66")
        remplir(
            forme(
                (cx - 0.8, 29), (cx - 0.8, 26), (cx, 25), (cx + 0.8, 26), (cx + 0.8, 29)
            ),
            "#4A3E4C",
        )

        # Remparts au bord du plateau, bastion rond à gauche
        mur = poly(
            [
                (55, 41),
                (57, 36.6),
                (66, 35.6),
                (100, 34.4),
                (100, 38),
                (66, 39),
                (58, 42),
            ]
        )
        remplir(mur, degrade(34, 42, "#F0E2C4", "#D2BE96"))
        for k in range(0, 44, 2):
            x = 58 + k
            y = 36.4 - (x - 58) * 0.045
            painter.fillRect(QRectF(x, y - 1.0, 1.2, 1.1), QColor("#F0E2C4"))
        for x in (64, 72, 80, 88, 95):
            y = 37.6 - (x - 64) * 0.03
            painter.fillRect(QRectF(x, y, 0.5, 1.8), QColor("#3E3A3A"))
        remplir(
            forme((56.4, 42), (56.4, 34.6), (62, 34.6), (62, 42)),
            degrade_x(56.4, 62, "#F4E8CC", "#DCC9A0", "#B49C74"),
        )
        creneaux(55.8, 62.6, 34.6, 1.4, 1.7, "#F0E2C4", "#B49C74")

    def ville():
        colline_monte_carlo()
        rocher_et_palais()

    painter.save()

    try:

        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        # 1.1 -- Ciel de la Côte d'Azur ----------------------------------------
        painter.fillRect(
            QRectF(0, 0, 100, 100),
            degrade(0, 42, "#3C8EE0", "#8CC8EE", "#D6ECF4", "#F6F4EA"),
        )
        halo(12, 9, 20, "#FFF6D0", 170)
        disque(12, 9, 3.4, 3.4, "#FFFBEA")
        for x, y, w in ((34, 6, 20), (60, 14, 22), (82, 4, 16)):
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

        # 1.2 -- La mer, jusqu'à l'horizon entre la colline et le Rocher -------
        gradient_mer = degrade(40, 100, "#5AAAE0", "#2A86C8", "#1B64A8", "#1F7DB0")
        painter.fillRect(QRectF(0, 40, 100, 60), gradient_mer)
        trait((42, 46.6), (60, 46.6), "#D8D0C0", 1.0)
        remplir(poly([(49.4, 46), (49.6, 42.4), (50.6, 42.4), (50.8, 46)]), "#F6F2EA")
        remplir(poly([(49.2, 42.4), (50.1, 41.2), (51, 42.4)]), "#CE3A30")

        # 1.3 -- La ville : colline de Monte-Carlo, Rocher et palais -----------
        ville()

        # 1.4 -- L'eau du port, ses reflets, ses ondulations -------------------
        eau = poly([(0, 56), (100, 56), (100, 100), (0, 100)])
        painter.fillRect(QRectF(0, 56, 100, 44), gradient_mer)
        painter.save()
        painter.setClipPath(eau, Qt.ClipOperation.IntersectClip)
        painter.translate(0, 56)
        painter.scale(1, -0.5)
        painter.translate(0, -56)
        painter.setOpacity(0.28)
        ville()
        painter.restore()
        painter.save()
        painter.setClipPath(eau, Qt.ClipOperation.IntersectClip)
        y, pas = 56.6, 0.8
        while y < 100:
            for _ in range(6):
                x = hasard.uniform(-8, 100)
                trait(
                    (x, y),
                    (x + hasard.uniform(3, 12), y),
                    QColor(10, 60, 130, 90),
                    0.22 + (y - 56) * 0.005,
                )
            for _ in range(3):
                x = hasard.uniform(0, 100)
                trait(
                    (x, y + 0.3),
                    (x + hasard.uniform(1.5, 5), y + 0.3),
                    QColor(255, 255, 255, 150),
                    0.2,
                )
            y += pas
            pas *= 1.07
        painter.restore()

        # 1.5 -- Quais et bateaux amarrés --------------------------------------
        painter.fillRect(QRectF(-1, 55.2, 47, 1.8), QColor("#D9CBB0"))
        painter.fillRect(QRectF(-1, 56.8, 47, 0.5), QColor(60, 50, 40, 120))
        painter.fillRect(QRectF(54, 55.2, 47, 1.8), QColor("#D9CBB0"))
        painter.fillRect(QRectF(54, 56.8, 47, 0.5), QColor(60, 50, 40, 120))
        for x in range(1, 45, 3):
            petit_bateau(
                x + hasard.uniform(-0.4, 0.4),
                59.4 + hasard.uniform(-0.3, 0.3),
                0.9,
                hasard.choice(("#F4F4F0", "#1E3A5F", "#E8DCC0", "#8A2A2A")),
            )
        for x in range(56, 100, 3):
            petit_bateau(
                x + hasard.uniform(-0.4, 0.4),
                60.2 + hasard.uniform(-0.3, 0.3),
                0.9,
                hasard.choice(("#F4F4F0", "#1E3A5F", "#E8DCC0", "#8A2A2A")),
            )

        # 1.6 -- Voilier dans le port et grands yachts -------------------------
        voilier(72, 77, 0.8)
        yacht(31, 91, 0.95)
        yacht(92, 94, 0.5)

        # 1.7 -- Drapeau du Prince sur la tour du palais, mouettes -------------
        trait((76.1, 13.6), (76.1, 5.4), "#6A5A4A", 0.4)
        disque(76.1, 5.2, 0.5, 0.5, "#D9B25A")
        drapeau(76.6, 5.8, 11.5, 9.2)
        for x, y, e in ((44, 30, 1.0), (50, 26, 0.75), (38, 26, 0.7)):
            courbe((x - 2 * e, y), (x - e, y - 1.3 * e), (x, y), "#6A8AA8", 0.55)
            courbe((x, y), (x + e, y - 1.3 * e), (x + 2 * e, y), "#6A8AA8", 0.55)
            courbe((x - 2 * e, y), (x - e, y - 1.3 * e), (x, y), "#FFFFFF", 0.35)
            courbe((x, y), (x + e, y - 1.3 * e), (x + 2 * e, y), "#FFFFFF", 0.35)

    finally:
        painter.restore()
