################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.176 – Palaos                                                             #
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


def draw_palau_icon(painter: QPainter, centre: QPointF, taille: float):
    """Îlots calcaires en champignon des Rock Islands, sous la jungle (100 x 100)."""

    hasard = random.Random(4176)  # dessin identique à chaque affichage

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
        """Tache d'eau claire ou de fond marin : halo aplati."""
        painter.save()
        painter.translate(x, y)
        painter.scale(1, ry / rx)
        halo(0, 0, rx, couleur, alpha)
        painter.restore()

    def ilot(x, y, larg, haut, graine):
        """Îlot calcaire en champignon, coiffé de jungle (x, y = ligne d'eau)."""
        rr = random.Random(graine)
        a = larg * rr.uniform(0.27, 0.33)  # pied, rongé par la mer
        bg = larg * rr.uniform(0.45, 0.5)  # surplomb à gauche
        bd = larg * rr.uniform(0.45, 0.5)  # surplomb à droite
        cg = larg * rr.uniform(0.34, 0.42)  # sommet à gauche
        cd = larg * rr.uniform(0.34, 0.42)  # sommet à droite
        h = haut
        c = max(cg, cd)

        # Eau claire autour de l'îlot, puis ombre sur le fond
        lagune(x, y + a * 0.2, larg * 0.95, larg * 0.24, "#7FF0DC", 150)
        lagune(x, y + a * 0.15, larg * 0.62, larg * 0.15, "#C8FBE6", 190)
        lagune(x + larg * 0.05, y + a * 0.3, larg * 0.42, larg * 0.09, "#0E7C86", 120)

        painter.save()
        painter.translate(x, y)
        roche = forme(
            (-a, 0),
            (-a * 1.03, -h * 0.10),
            (-bg * 0.96, -h * 0.15, -bg, -h * 0.33),
            (-bg * 1.06, -h * 0.55, -cg, -h * 0.72),
            (-cg * 0.95, -h * 0.96, 0, -h * 0.94),
            (cd * 0.95, -h * 0.96, cd, -h * 0.72),
            (bd * 1.06, -h * 0.55, bd, -h * 0.33),
            (bd * 0.96, -h * 0.15, a * 1.03, -h * 0.10),
            (a, 0),
            (0, a * 0.34, -a, 0),
        )
        remplir(roche, degrade_x(-bg, bd, "#EDE6D2", "#C7BDA4", "#8F8573"))
        painter.save()
        painter.setClipPath(roche, Qt.ClipOperation.IntersectClip)
        # Strates et coulures de la falaise
        for k in range(6):
            yy = -h * (0.12 + 0.1 * k)
            courbe(
                (-bg - 1, yy),
                (0, yy + rr.uniform(-0.8, 0.8)),
                (bd + 1, yy),
                QColor(100, 90, 70, 70),
                0.3,
            )
        for _ in range(int(larg * 0.6)):
            xx = rr.uniform(-bg, bd)
            y0 = rr.uniform(-h * 0.75, -h * 0.15)
            trait(
                (xx, y0),
                (xx + rr.uniform(-0.3, 0.3), y0 + rr.uniform(h * 0.06, h * 0.22)),
                QColor(60, 55, 45, 90),
                rr.uniform(0.2, 0.5),
            )
        # Entaille sombre au niveau de l'eau
        ombre = QLinearGradient(0, -h * 0.28, 0, 0)
        ombre.setColorAt(0, QColor(30, 26, 22, 0))
        ombre.setColorAt(0.6, QColor(30, 26, 22, 150))
        ombre.setColorAt(1, QColor(20, 40, 40, 230))
        painter.fillRect(QRectF(-bg - 2, -h * 0.28, bg + bd + 4, h * 0.3), ombre)
        for _ in range(4):
            disque(
                rr.uniform(-a, a),
                -h * 0.07,
                rr.uniform(0.8, 1.8) * larg / 40,
                rr.uniform(0.5, 1.0) * larg / 40,
                QColor(15, 15, 18, 200),
            )
        painter.restore()

        # Pied immergé et écume
        disque(0, a * 0.14, a * 1.12, a * 0.3, QColor(40, 170, 170, 110))
        courbe(
            (-a * 1.05, 0.1),
            (0, a * 0.4),
            (a * 1.05, 0.1),
            QColor(255, 255, 255, 230),
            max(0.35, larg * 0.016),
        )

        # Jungle : de l'ombre vers la lumière
        for couleur, k, profondeur, n in (
            ("#17452B", 1.0, 0.36, 1.1),
            ("#26683C", 0.85, 0.28, 1.0),
            ("#3A8A4C", 0.62, 0.2, 0.9),
            ("#6DBE62", 0.38, 0.12, 0.7),
        ):
            for _ in range(int(larg * n)):
                xx = rr.uniform(-c * 1.02, c * 1.02)
                haut_profil = -h * 0.95 + (abs(xx) / c) ** 2 * h * 0.26
                yy = haut_profil + rr.uniform(0, h * profondeur)
                if k < 0.5:
                    xx -= larg * 0.02
                    yy -= h * 0.03
                r = h * 0.075 * k * rr.uniform(0.8, 1.4)
                disque(xx, yy, r * 1.2, r, couleur)
        # Lianes retombant sur la falaise
        for xx in (-cg * 0.95, -cg * 0.5, cd * 0.55, cd * 0.95):
            courbe(
                (xx, -h * 0.72),
                (xx + rr.uniform(-1, 1), -h * 0.66),
                (xx + rr.uniform(-1.5, 1.5), -h * 0.58),
                QColor(30, 90, 50, 200),
                0.5,
            )
        painter.restore()

    def ilot_lointain(x, y, larg, haut, couleur, graine):
        """Îlot noyé dans la brume de l'horizon."""
        rr = random.Random(graine)
        points = [(x - larg / 2, y)]
        for k in range(9):
            t = k / 8
            points.append(
                (
                    x - larg / 2 + larg * t,
                    y
                    - haut * (0.3 + 0.7 * math.sin(math.pi * t) ** 0.7)
                    + rr.uniform(-haut * 0.08, haut * 0.08),
                )
            )
        points.append((x + larg / 2, y))
        remplir(poly(points), couleur)
        trait((x - larg / 2, y), (x + larg / 2, y), QColor(255, 255, 255, 120), 0.3)

    def tortue(x, y, s, angle):
        """Tortue verte vue de dessus, dans l'eau claire."""
        painter.save()
        painter.translate(x, y)
        painter.rotate(angle)
        painter.scale(s, s * 0.78)
        disque(1.6, 2.4, 11, 7.5, QColor(0, 70, 90, 70))
        peau = "#8E9C4C"
        remplir(forme((3, -5), (8, -11, 13, -13), (10, -9, 7, -4)), peau)
        remplir(forme((3, 5), (8, 11, 13, 13), (10, 9, 7, 4)), peau)
        remplir(forme((-7, -4), (-11, -7, -13, -7.4), (-10, -4, -7, -2)), peau)
        remplir(forme((-7, 4), (-11, 7, -13, 7.4), (-10, 4, -7, 2)), peau)
        disque(11.4, 0, 3.2, 2.5, "#9AA856")
        disque(12.6, -1.4, 0.45, 0.45, "#1E2A18")
        disque(12.6, 1.4, 0.45, 0.45, "#1E2A18")
        remplir(
            forme(
                (-9, 0),
                (-9, -6.5, 0, -6.8),
                (9, -6.5, 10, 0),
                (9, 6.5, 0, 6.8),
                (-9, 6.5, -9, 0),
            ),
            degrade(-7, 7, "#A49440", "#6E6E2E", "#4E5524"),
        )
        for x1, y1, x2, y2 in (
            (-4, -5.6, -3, 5.6),
            (1, -6.4, 1.5, 6.4),
            (5.4, -5, 5.8, 5),
        ):
            trait((x1, y1), (x2, y2), QColor(40, 50, 20, 140), 0.4)
        trait((-8, -2.3), (8.4, -2.3), QColor(40, 50, 20, 140), 0.4)
        trait((-8, 2.3), (8.4, 2.3), QColor(40, 50, 20, 140), 0.4)
        disque(-2.5, -3.4, 4, 1.6, QColor(255, 255, 220, 55))
        painter.restore()

    def kayak(x, y, s):
        """Kayakiste sur le lagon, de profil."""
        painter.save()
        painter.translate(x, y)
        painter.scale(s, s)
        disque(0, 2.4, 14, 1.0, QColor(10, 70, 90, 110))
        remplir(
            forme((-13, -2), (-5, 1.6, 1, 1.6), (8, 1.6, 14, -2.4), (0, -3.6, -13, -2)),
            degrade(-3, 2, "#FFD84A", "#E5A81C"),
        )
        remplir(poly([(-1, -3.2), (-0.6, -8.4), (2.8, -8.4), (3.2, -3.2)]), "#E8503A")
        disque(1.2, -9.8, 1.3, 1.3, "#E0B088")
        disque(1.2, -10.6, 2.4, 0.55, "#F2E2A8")
        disque(1.2, -11.1, 1.2, 0.8, "#F2E2A8")
        trait((-6, -11), (8.4, -3), "#3A3A3A", 0.4)
        disque(-6, -11, 1.5, 0.7, "#FFD84A")
        disque(8.4, -3, 1.5, 0.7, "#FFD84A")
        courbe((-15, 3), (-14, 3.6), (-12, 3), QColor(255, 255, 255, 170), 0.25)
        courbe((14, 3), (16, 3.6), (18, 3), QColor(255, 255, 255, 170), 0.25)
        painter.restore()

    def poisson(x, y, s, couleur):
        painter.save()
        painter.translate(x, y)
        painter.scale(s, s)
        remplir(forme((-2.2, 0), (-3.6, -1.6), (-3.6, 1.6)), couleur)
        disque(0, 0, 2.5, 1.3, couleur)
        trait((0.5, -1.2), (0.5, 1.2), QColor(30, 40, 60, 200), 0.3)
        disque(1.6, -0.3, 0.25, 0.25, "#10202A")
        painter.restore()

    def meduse(x, y, s):
        """Méduse dorée, comme celles du lac des Méduses."""
        painter.save()
        painter.translate(x, y)
        painter.scale(s, s)
        for k in range(-2, 3):
            courbe(
                (k * 0.9, -0.2),
                (k * 0.9 + 0.9 * (1 if k % 2 else -1), 2.6),
                (k * 0.9 - 0.3, 5.4),
                QColor(255, 225, 175, 150),
                0.35,
            )
        remplir(
            forme(
                (-3.4, 0),
                (-3.4, -4.4, 0, -4.6),
                (3.4, -4.4, 3.4, 0),
                (0, -1.4, -3.4, 0),
            ),
            degrade(-5, 0, QColor(255, 215, 140, 210), QColor(255, 175, 90, 190)),
        )
        disque(-0.8, -3.2, 1.1, 0.7, QColor(255, 255, 255, 120))
        painter.restore()

    painter.save()

    try:

        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        # 1.1 -- Ciel tropical, avec la lune du drapeau
        painter.fillRect(
            QRectF(0, 0, 100, 100),
            degrade(0, 44, "#2E8FE0", "#76C2F0", "#C8EAF6", "#F2FAF4"),
        )
        halo(84, 13, 13, "#FFF2A8", 110)
        disque(84, 13, 3.4, 3.4, "#FFF6C4")
        for x, y, w in ((4, 12, 22), (38, 6, 20), (60, 24, 14)):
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
        for x, y, e in ((46, 18, 1.0), (53, 14, 0.75), (40, 14, 0.7)):
            courbe((x - 2 * e, y), (x - e, y - 1.3 * e), (x, y), "#6A8AA8", 0.55)
            courbe((x, y), (x + e, y - 1.3 * e), (x + 2 * e, y), "#6A8AA8", 0.55)
            courbe((x - 2 * e, y), (x - e, y - 1.3 * e), (x, y), "#FFFFFF", 0.35)
            courbe((x, y), (x + e, y - 1.3 * e), (x + 2 * e, y), "#FFFFFF", 0.35)

        # 1.2 -- La mer, du bleu profond de l'horizon au turquoise des hauts-fonds
        mer = poly([(0, 42), (100, 42), (100, 100), (0, 100)])
        remplir(
            mer,
            degrade(42, 100, "#1558A8", "#1273C4", "#1A94D2", "#2DB4D8", "#5FD8D8"),
        )
        painter.save()
        painter.setClipPath(mer, Qt.ClipOperation.IntersectClip)
        # Fonds de sable clair et patates de corail, vus par transparence
        for x, y, rx, ry in (
            (14, 84, 22, 7),
            (58, 92, 26, 8),
            (92, 86, 18, 6),
            (36, 98, 24, 5),
        ):
            lagune(x, y, rx, ry, "#F4EAB8", 95)
        for x, y, rx, ry in ((70, 76, 14, 3.6), (22, 76, 10, 3), (84, 97, 16, 4)):
            lagune(x, y, rx, ry, "#13787F", 80)
        y, pas = 42.6, 0.6
        while y < 100:
            for _ in range(6):
                x = hasard.uniform(-8, 100)
                trait(
                    (x, y),
                    (x + hasard.uniform(3, 12), y),
                    QColor(16, 80, 150, 90),
                    0.22 + (y - 42) * 0.006,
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
        # Reflets de lumière sur le fond
        for _ in range(44):
            x, y = hasard.uniform(0, 100), hasard.uniform(76, 100)
            courbe(
                (x, y),
                (x + hasard.uniform(1, 3), y - 0.8),
                (x + hasard.uniform(3, 6), y),
                QColor(255, 255, 255, 80),
                0.25,
            )
        painter.restore()

        # 1.3 -- Îlots de l'horizon, dans la brume
        for x, y, l, h, c, g in (
            (5, 43, 20, 5, "#86B6C0", 11),
            (24, 43, 14, 6, "#7FB0B8", 12),
            (45, 43, 10, 4, "#8CBAC2", 13),
            (84, 43, 18, 6, "#7FB0B8", 14),
            (99, 43, 12, 5, "#86B6C0", 15),
            (66, 43.4, 22, 8, "#6FA4AE", 16),
        ):
            ilot_lointain(x, y, l, h, c, g)
        brume = QLinearGradient(0, 36, 0, 46)
        brume.setColorAt(0, QColor(235, 247, 250, 0))
        brume.setColorAt(1, QColor(235, 247, 250, 110))
        painter.fillRect(QRectF(0, 36, 100, 10), brume)

        # 1.4 -- Les Rock Islands, du fond vers l'avant
        ilot(53, 47, 9, 6, 21)
        ilot(71, 54, 24, 17, 22)
        ilot(90, 62, 20, 14, 23)
        ilot(24, 70, 46, 40, 24)

        # 1.5 -- Oiseaux
        for x, y, e in ((38, 27, 1.0), (45, 31, 0.75), (33, 23, 0.7)):
            courbe((x - 2 * e, y), (x - e, y - 1.3 * e), (x, y), "#5A7A98", 0.6)
            courbe((x, y), (x + e, y - 1.3 * e), (x + 2 * e, y), "#5A7A98", 0.6)
            courbe((x - 2 * e, y), (x - e, y - 1.3 * e), (x, y), "#FFFFFF", 0.4)
            courbe((x, y), (x + e, y - 1.3 * e), (x + 2 * e, y), "#FFFFFF", 0.4)

        # 1.6 -- Premier plan : tortue, kayak, poissons et méduse
        tortue(46, 89, 0.9, -12)
        kayak(74, 80, 0.62)
        meduse(13, 90, 1.0)
        for _ in range(8):
            poisson(
                85 + hasard.uniform(-10, 10),
                91 + hasard.uniform(-5, 5),
                hasard.uniform(0.7, 1.0),
                "#F4D14A",
            )

    finally:
        painter.restore()
