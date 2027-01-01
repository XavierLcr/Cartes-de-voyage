################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.247 – Émirats arabes unis                                                #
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


def draw_united_arab_emirates_icon(painter: QPainter, centre: QPointF, taille: float):
    """Burj Al Arab et boutre au coucher du soleil (zone 100 x 100)."""

    hasard = random.Random(4247)  # dessin identique à chaque affichage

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

    def palmier(x, y, s):
        """Petit palmier en silhouette sur l'île."""
        courbe(
            (x, y),
            (x + 0.8 * s, y - 3 * s),
            (x + 0.4 * s, y - 6 * s),
            "#3B2E26",
            0.55 * s,
        )
        sx, sy = x + 0.4 * s, y - 6 * s
        for ang, long in (
            (200, 3.6),
            (240, 3.2),
            (290, 3.2),
            (-20, 3.6),
            (160, 3.2),
            (20, 3.2),
        ):
            a = math.radians(ang)
            fin = (
                sx + long * s * math.cos(a),
                sy + long * s * math.sin(a) * 0.6 + long * s * 0.4,
            )
            courbe((sx, sy), ((sx + fin[0]) / 2, sy - 1.2 * s), fin, "#2A5A3A", 0.6 * s)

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

    def emirats(l, h):
        """Couleurs panarabes."""
        for i, c in enumerate(("#00843D", "#FFFFFF", "#000000")):
            bandeau(0, i * h / 3, l, h / 3 + 0.05, c)
        bandeau(0, 0, l / 4, h, "#C8102E")

    painter.save()

    try:

        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        horizon = 64
        sx, sy = 30, 61  # soleil bas, à gauche

        # 1.1 -- Ciel doré de fin de journée -----------------------------------
        painter.fillRect(
            QRectF(0, 0, 100, 100),
            degrade(0, horizon, "#4F9FE0", "#9FD0EE", "#FFE0B2", "#FFC283"),
        )
        halo(sx, sy, 46, "#FFD9A0", 220)
        halo(sx, sy, 20, "#FFF2CC", 230)
        disque(sx, sy, 4.4, 4.4, "#FFFBE8")
        for x, y, w, a in (
            (52, 14, 22, 120),
            (8, 24, 16, 90),
            (72, 30, 20, 110),
            (60, 46, 26, 100),
        ):
            disque(x + w / 2, y, w / 2, 0.9, QColor(255, 220, 200, a))
            disque(x + w * 0.55, y - 0.6, w * 0.32, 0.6, QColor(255, 240, 225, a))
        # Mouettes
        for x, y, e in ((84, 12, 1.0), (90, 17, 0.8), (78, 18, 0.7)):
            courbe((x - 2 * e, y), (x - 1 * e, y - 1.3 * e), (x, y), "#5A4A4A", 0.4)
            courbe((x, y), (x + 1 * e, y - 1.3 * e), (x + 2 * e, y), "#5A4A4A", 0.4)

        # 1.2 -- Rivage lointain, dans la brume de chaleur ---------------------
        remplir(
            forme(
                (70, horizon), (80, horizon - 1.4, 100, horizon - 2.4), (100, horizon)
            ),
            QColor(228, 190, 150, 190),
        )
        for x, w, h in (
            (86, 2.0, 2.6),
            (89, 1.6, 3.4),
            (92.5, 2.2, 2.2),
            (96, 1.8, 3.0),
        ):
            remplir(
                poly(
                    [
                        (x, horizon),
                        (x, horizon - h),
                        (x + w, horizon - h),
                        (x + w, horizon),
                    ]
                ),
                QColor(214, 170, 140, 150),
            )

        # 1.3 -- Mer turquoise : reflets du soleil et ondulations --------------
        painter.fillRect(
            QRectF(0, horizon, 100, 100 - horizon),
            degrade(horizon, 100, "#FFD9A6", "#69D3CC", "#1BA6B6", "#0D7798"),
        )
        colonne = QLinearGradient(0, horizon, 0, 100)
        colonne.setColorAt(0, QColor(255, 244, 205, 235))
        colonne.setColorAt(1, QColor(255, 235, 180, 0))
        remplir(
            poly(
                [(sx - 5, horizon), (sx + 5, horizon), (sx + 18, 100), (sx - 18, 100)]
            ),
            colonne,
        )
        y, pas = horizon + 1.0, 0.7
        while y < 100:
            for _ in range(5):
                x = hasard.uniform(-5, 100)
                trait(
                    (x, y),
                    (x + hasard.uniform(5, 18), y),
                    QColor(8, 90, 120, 120),
                    0.25 + (y - horizon) * 0.012,
                )
            for _ in range(3):
                x = hasard.uniform(
                    sx - 14 - (y - horizon) * 0.3, sx + 14 + (y - horizon) * 0.3
                )
                trait(
                    (x, y),
                    (x + hasard.uniform(1.5, 5), y),
                    QColor(255, 247, 215, 190),
                    0.22 + (y - horizon) * 0.01,
                )
            y += pas
            pas *= 1.1

        # 1.4 -- Île artificielle, plage et pont d'accès -----------------------
        remplir(
            forme(
                (43, horizon + 0.2),
                (44, horizon - 2.2, 52, horizon - 2.6),
                (66, horizon - 2.7, 80, horizon - 2.4),
                (88, horizon - 2.0, 89, horizon + 0.2),
                (70, horizon + 1.6, 43, horizon + 0.2),
            ),
            degrade(horizon - 3, horizon + 1.6, "#F2D3A2", "#D9AE7A"),
        )
        courbe(
            (88, horizon - 1.2),
            (95, horizon - 5.6),
            (100, horizon - 2.6),
            "#F7E8D0",
            1.3,
        )
        courbe(
            (88, horizon - 0.2),
            (95, horizon - 4.6),
            (100, horizon - 1.6),
            QColor(80, 60, 50, 140),
            0.5,
        )
        for x in (90.5, 93, 95.5, 98):
            trait((x, horizon - 2.8), (x, horizon - 0.6), "#C9A27A", 0.4)
        palmier(47, horizon - 1.6, 1.0)
        palmier(83, horizon - 1.8, 1.1)
        palmier(86, horizon - 1.5, 0.8)

        # 1.5 -- Burj Al Arab : mât, voile et restaurant suspendu --------------
        voile = forme(
            (54.4, 61.8),
            (54.4, 9.4),
            (60, 11.5, 66, 16),
            (71.5, 24, 71.5, 40),
            (71.5, 52, 68, 61.8),
            (62, 62.6, 54.4, 61.8),
        )
        remplir(voile, degrade_x(54.4, 72, "#FFFEFA", "#FFF4E2", "#F5D9BE"))
        painter.save()
        painter.setClipPath(voile, Qt.ClipOperation.IntersectClip)
        # Étages : fines lignes horizontales de la structure
        y = 12.5
        while y < 62:
            trait((54, y), (73, y + (y - 10) * 0.03), QColor(190, 165, 140, 60), 0.14)
            y += 1.45
        # Bandes verticales de toile, qui épousent la courbure
        for k in range(1, 5):
            t = k / 5
            courbe(
                (54.4 + 11 * t, 10 + 5 * t),
                (54.4 + 16 * t, 36),
                (54.4 + 14 * t, 62),
                QColor(205, 180, 155, 70),
                0.2,
            )
        # Lumière du couchant qui traverse la toile
        halo(57, 38, 22, "#FFE8C0", 120)
        painter.restore()
        trait((54.4, 9.4), (60, 11.5), QColor(255, 255, 255, 230), 0.5)

        # Mât en acier clair et verre, avec ses croisillons
        mat = poly([(50.4, 62.2), (50.6, 10.2), (54.6, 9.4), (54.6, 62.2)])
        remplir(mat, degrade_x(50.4, 54.6, "#F4F1EC", "#CFD6E0", "#9FB0C6"))
        painter.save()
        painter.setClipPath(mat, Qt.ClipOperation.IntersectClip)
        y = 62
        while y > 12:
            trait((50.4, y), (54.6, y - 3.4), QColor(110, 130, 160, 210), 0.26)
            trait((54.6, y), (50.4, y - 3.4), QColor(110, 130, 160, 170), 0.26)
            y -= 3.4
        trait((51.2, 62), (51.2, 10), QColor(255, 255, 255, 190), 0.3)
        painter.restore()
        # Flèche sommitale et feu d'obstacle
        trait((52.4, 9.6), (52.4, 3.4), "#E9EDF5", 0.5)
        disque(52.4, 3.4, 0.5, 0.5, "#FF4A3A")
        halo(52.4, 3.4, 2.2, "#FF6A5A", 150)

        # Restaurant Al Muntaha : plate-forme en porte-à-faux
        remplir(
            forme((43, 25.8), (50.6, 24.6), (50.6, 26.8), (43.4, 27.8)),
            degrade(24, 28, "#FFFFFF", "#E6D2C4"),
        )
        remplir(
            forme((43.4, 27.8), (50.6, 26.8), (50.6, 27.8), (45, 29)),
            QColor(120, 100, 100, 140),
        )
        for x in (44.2, 45.9, 47.6, 49.2):
            disque(x, 26.4, 0.3, 0.38, QColor(255, 226, 160, 240))
        # Aire d'hélicoptère
        remplir(
            forme((54.6, 15.4), (62.4, 15.4), (62.4, 16.4), (54.6, 16.4)), "#FFFFFF"
        )

        # Lobby vitré à la base, éclairé de l'intérieur
        remplir(
            poly([(50.4, 62.2), (50.4, 57.6), (70.6, 57.6), (71.4, 62.2)]),
            degrade(57, 62, "#FFE4B0", "#EBB574"),
        )
        for x in range(52, 71, 2):
            trait((x, 57.8), (x, 62), QColor(255, 250, 235, 190), 0.25)
        halo(60, 60, 12, "#FFD08A", 90)

        # 1.6 -- Reflet de la tour dans l'eau ----------------------------------
        reflet = QLinearGradient(0, horizon + 1, 0, 90)
        reflet.setColorAt(0, QColor(255, 244, 232, 170))
        reflet.setColorAt(1, QColor(255, 244, 232, 0))
        painter.save()
        painter.setClipRect(QRectF(0, horizon + 1.2, 100, 36))
        remplir(
            poly([(50.4, horizon + 1.2), (71.6, horizon + 1.2), (69.5, 88), (52, 88)]),
            reflet,
        )
        y = horizon + 1.6
        while y < 90:
            trait((46, y), (76, y), QColor(20, 100, 130, 160), 0.35)
            y += 1.3
        painter.restore()

        # 1.7 -- Boutre traditionnel en bois, voile latine contre le soleil ----
        painter.save()
        painter.translate(29, 88)
        painter.scale(1.22, 1.22)

        # Sillage et ombre sur l'eau
        disque(0, 2.6, 25, 1.4, QColor(8, 70, 100, 120))
        for k, (dx, y, long) in enumerate(
            ((-21, 1.6, 15), (-23, 3.0, 20), (-20, 4.4, 14))
        ):
            trait(
                (dx, y), (dx - long, y + 0.5), QColor(255, 255, 255, 170 - k * 40), 0.45
            )

        # Coque
        coque = forme(
            (-20, -8),
            (-11, -8),
            (-3, -4.6, 8, -4.4),
            (17, -5, 22, -12.5),
            (22.8, -12.9),
            (21.6, -6, 17.5, 0.6),
            (0, 3.4, -15, 1.5),
            (-19.6, 0, -20, -8),
        )
        remplir(coque, degrade(-13, 3.4, "#9A6238", "#6A3F22", "#3A2212"))
        painter.save()
        painter.setClipPath(coque, Qt.ClipOperation.IntersectClip)
        for k in range(1, 5):
            courbe(
                (-20, -8 + k * 1.9),
                (0, -3.6 + k * 1.7),
                (23, -11 + k * 2.4),
                QColor(30, 16, 8, 120),
                0.2,
            )
        painter.restore()
        # Liston de plat-bord ocre et bande rouge
        pb = QPainterPath(QPointF(-20, -8))
        pb.lineTo(-11, -8)
        pb.quadTo(-3, -4.6, 8, -4.4)
        pb.quadTo(17, -5, 22.4, -12.7)
        painter.strokePath(pb, QPen(QColor("#E3AC52"), 1.1))
        pr = QPainterPath(QPointF(-19.8, -5.8))
        pr.lineTo(-11, -5.8)
        pr.quadTo(-3, -2.8, 8, -2.7)
        pr.quadTo(16.8, -3.1, 20.6, -8.8)
        painter.strokePath(pr, QPen(QColor("#B83A2A"), 0.7))
        # Étrave ornée et gouvernail
        courbe((22.8, -12.9), (25, -14.4), (23.6, -17.4), "#8A5A34", 1.0)
        disque(23.6, -17.6, 0.8, 0.8, "#E3AC52")
        courbe((-19, -3), (-23.5, 0), (-22, 5.6), "#4A2C18", 1.2)
        # Dunette arrière
        remplir(poly([(-20, -8), (-20, -12.4), (-12.6, -12.4), (-11.6, -8)]), "#B0763F")
        remplir(
            poly([(-20.6, -12.4), (-11.8, -12.4), (-12.4, -13.4), (-20.2, -13.4)]),
            "#5E3A20",
        )
        for x in (-18.4, -15.8, -13.4):
            disque(x, -10.3, 0.7, 0.9, "#2E2018")

        # Mât, vergue et grande voile latine
        trait((-1.5, -4.6), (0.6, -38.6), "#4A2E1A", 1.1)
        voile_b = forme(
            (-0.5, -38), (15, -9.6), (0, -6.8, -17.5, -9.2), (-13, -26, -0.5, -38)
        )
        remplir(voile_b, degrade_x(-18, 15, "#FFF1D2", "#F6DDB0", "#E2BE86"))
        for t in (0.15, 0.3, 0.45, 0.6, 0.75, 0.9):
            px = -0.5 + (15 + 0.5) * t
            py = -38 + (-9.6 + 38) * t
            courbe(
                (-17.5, -9.2),
                ((px - 17.5) / 2 - 2, (py - 9.2) / 2 + 3),
                (px, py),
                QColor(190, 150, 100, 120),
                0.2,
            )
        trait((-1.5, -40.2), (16.2, -9), "#5A3620", 1.1)
        # Haubans et petit fanion
        trait((0.6, -38.6), (22.4, -13), QColor(40, 24, 14, 200), 0.25)
        trait((0.6, -38.6), (-19.5, -12.4), QColor(40, 24, 14, 200), 0.25)
        remplir(poly([(0.6, -38.6), (5.4, -37.6), (3, -36.2)]), "#C0392B")
        # Éclat du soleil derrière la voile
        halo(-2, -22, 16, "#FFF4D0", 120)
        # Vague d'étrave
        disque(18.6, 0.6, 5.5, 0.9, QColor(255, 255, 255, 200))
        disque(20, 0.2, 3, 0.5, QColor(255, 255, 255, 235))
        painter.restore()

        # 1.8 -- Premier plan : éclats et vaguelettes sur l'eau ----------------
        for _ in range(18):
            x, y = hasard.uniform(2, 98), hasard.uniform(88, 99)
            trait(
                (x, y), (x + hasard.uniform(3, 9), y), QColor(255, 255, 255, 110), 0.3
            )

        # 1.9 -- Drapeau -------------------------------------------------------
        encadrer(3, 3, 23, 11.5, emirats)
    finally:
        painter.restore()
