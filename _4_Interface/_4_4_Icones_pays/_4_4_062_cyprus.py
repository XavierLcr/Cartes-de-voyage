################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.062 – Chypre                                                             #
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


def draw_cyprus_icon(painter: QPainter, centre: QPointF, taille: float):
    """Petra tou Romiou, le rocher d'Aphrodite, au coucher du soleil (100 x 100)."""

    hasard = random.Random(4062)  # dessin identique à chaque affichage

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

    def ecume(x, y, rx, ry, alpha=235):
        """Nappe d'écume : plusieurs bulles blanches irrégulières."""
        for _ in range(int(rx * 1.4) + 4):
            dx = hasard.uniform(-rx, rx)
            dy = hasard.uniform(-ry, ry) * (1 - abs(dx) / rx * 0.5)
            r = hasard.uniform(0.5, 1.4)
            disque(x + dx, y + dy, r * 1.3, r * 0.75, QColor(255, 255, 255, alpha))
        disque(x, y, rx * 0.9, ry * 0.7, QColor(246, 250, 255, alpha // 2))

    def roche_calcaire(contour, x0, x1, y_haut, y_bas, sombre=False):
        """Falaise ou rocher de calcaire : plans éclairés par le soleil de droite."""
        zone = poly(contour)
        remplir(zone, degrade_x(x0, x1, "#9A8CA6", "#C4A9A6", "#F0C896", "#FFDDA6"))
        painter.save()
        painter.setClipPath(zone, Qt.ClipOperation.IntersectClip)
        # Bancs de calcaire : strates horizontales ocre et blanches
        y = y_haut + 3
        while y < y_bas:
            ondul = hasard.uniform(-0.8, 0.8)
            courbe(
                (x0 - 2, y),
                ((x0 + x1) / 2, y + ondul),
                (x1 + 2, y + ondul * 0.6),
                QColor(150, 108, 74, 70),
                0.35,
            )
            courbe(
                (x0 - 2, y + 0.55),
                ((x0 + x1) / 2, y + 0.55 + ondul),
                (x1 + 2, y + 0.55 + ondul * 0.6),
                QColor(255, 244, 226, 60),
                0.25,
            )
            y += hasard.uniform(3.4, 6.2)
        # Ravines et cassures verticales
        for _ in range(int((x1 - x0) * 0.9)):
            x = hasard.uniform(x0, x1)
            y0 = hasard.uniform(y_haut, y_haut + (y_bas - y_haut) * 0.6)
            long = hasard.uniform(5, 14)
            courbe(
                (x, y0),
                (x + hasard.uniform(-0.8, 0.8), y0 + long / 2),
                (x + hasard.uniform(-1.2, 1.2), y0 + long),
                QColor(70, 56, 80, 100),
                hasard.uniform(0.25, 0.55),
            )
        painter.restore()

    def vague(x0, x1, y, creux, force=1.0):
        """Rouleau qui déferle : creux sombre, crête et écume par endroits."""
        x = x0
        while x < x1:
            long = hasard.uniform(10, 22)
            if hasard.random() < 0.82:
                xb = min(x + long, x1 + 2)
                haut = hasard.uniform(0.3, 1.0) * creux
                path = QPainterPath(QPointF(x, y + hasard.uniform(-0.4, 0.4)))
                path.quadTo((x + xb) / 2, y - haut, xb, y + hasard.uniform(-0.5, 0.5))
                painter.strokePath(path, QPen(QColor(16, 62, 132, 55), 1.2 * force))
                painter.strokePath(path, QPen(QColor(255, 255, 255, 215), 0.6 * force))
                for _ in range(int(long / 3.6)):
                    ecume(
                        x + hasard.uniform(0, long),
                        y - 0.25,
                        hasard.uniform(1.4, 3.0) * force,
                        0.42 * force,
                        175,
                    )
            x += long + hasard.uniform(1, 5)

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

    def chypre(l, h):
        """L'île couleur de cuivre et ses deux rameaux d'olivier."""
        carte = (
            "123.6,10.5 123.5,12.6 122,14.8 119.6,15.6 117.4,18.5 109.7,22.8 "
            "105.3,27.8 101,29.8 99.9,31.2 99.5,35.8 105.9,44.8 101.3,44.1 97.5,46.2 "
            "93.7,44.4 90.1,45 88.7,46.8 87.7,52.1 86.2,52.1 74.9,57.6 70.7,57.4 "
            "67,58.4 65.3,60.3 65.8,63.9 61.9,64.3 61.7,61.3 59.3,59.1 53.1,60.3 "
            "43.1,55.8 41.6,53.3 41.5,51 39.6,49.9 38.8,45.5 36.6,41.8 36.1,38.1 "
            "39,40.7 42,41.4 44.1,40.4 47.6,35.3 52.4,34.8 56.5,36.2 59.5,36.1 "
            "61.2,34.7 62.3,31.2 61.7,24.3 66.5,26.6 78.8,28.4 89.2,27 92.6,25 "
            "99.8,22.8"
        )
        rameaux = (
            "71.8,85.4 78.1,85.4 76,86.2 78.5,87.5 77.7,89.5 75,86.6 72.2,89.5 "
            "71.4,87.5 73.9,86.2 / 60.5,81.5 64.9,81.8 67.3,83 68.1,84.2 65.3,84.2 / "
            "87.2,81.5 89.5,81.5 85.7,83.9 81.9,84.3 82.2,83.4 84.3,82 / 65.9,80.4 "
            "70.7,82.4 71.9,84.7 69.7,84.2 / 108,65.4 105.6,69.9 102.9,71.5 "
            "103.4,69.3 / 83.7,80.4 80.2,84.2 78,84.7 78.6,83 / 41.9,65.4 46,68.5 "
            "47,71.4 44.3,69.9 / 53.3,77.7 58.7,79.4 59.9,81.1 57.8,81.1 / 95.9,77.7 "
            "96.7,77.7 95.4,79 92.7,80.8 90,81.2 90.7,80 92.8,78.5 / 57.6,77.1 "
            "61.3,78.1 63.3,80.7 60.6,80.1 / 92,77.1 90.8,79 88.3,80.7 86.5,80.8 "
            "87.3,79.2 89.3,77.7 / 102.3,72.3 98.9,76.7 97.2,77.3 98.4,74.6 / "
            "47.5,72.3 51,74.1 52.7,77.1 49.9,75.9 / 91.7,81.7 95.7,82.4 93.4,83.4 "
            "90.2,83.5 89.1,82.7 / 56.4,81.7 59.3,81.9 61,83.1 56.1,83.3 54.2,82.4 / "
            "81.3,84.7 86.2,85.9 80.6,86.4 79,85.4 / 67.8,84.7 70.9,85.5 69,86.4 "
            "65.1,86.2 63.9,85.8 / 100.2,77 102.8,77 98.7,79.4 96.8,78.9 / 47.2,77 "
            "50.1,77.1 52.4,78.1 53.3,79.3 50.8,79.3 / 51.3,71.5 54,74 54.9,76.6 "
            "53,75.6 / 98.5,71.5 96.5,76.2 95,77.1 95.4,74.9 / 42.8,71.7 46.4,72.5 "
            "47.7,74.2 45.5,74 / 106,71.7 107.2,71.8 104.4,74 102.2,74.2 102.8,73.2 "
            "/ 102.6,66.8 102.1,70.4 100.8,72.3 100.7,69.8 / 47.3,66.8 49.4,71.2 "
            "49.2,72.3 48.2,71.1 / 55.8,75.9 56.8,76.4 57,77.6 55.5,77.2 / 93.8,75.9 "
            "94.6,76.2 94.4,77.2 92.9,77.6 / 50.3,71.2 51.1,71.8 51,73.1 49.9,72.6 / "
            "99.5,71.2 100.1,71.9 99.8,73 98.7,72.7 / 64.2,79.6 65.4,81.2 64,80.9 / "
            "85.5,79.6 85.9,80.9 84.5,81.2 / 54,80 55.3,81 53.7,81.2 / 95.3,80 "
            "96.5,80.8 94.8,81.2 / 61.9,83.8 63.1,84.7 61.5,85.1 / 87.3,83.8 88.4,84 "
            "88.6,84.9 87.1,84.9 / 47.6,75.1 48.8,76.4 47.5,76.3 / 101.9,75.1 "
            "102.6,75.4 102.5,76.3 101.1,76.4"
        )
        bandeau(0, 0, l, h, "#FFFFFF")
        releve("#D67900", carte, h / 100)
        releve("#4D5B2D", rameaux, h / 100)

    painter.save()

    try:

        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        horizon = 50
        sx, sy = 80, 47.5  # soleil bas, à droite

        # 1.1 -- Ciel cuivré de fin de journée, soleil et nuages ---------------
        painter.fillRect(
            QRectF(0, 0, 100, 100),
            degrade(0, horizon, "#3E5FA8", "#8E78B6", "#E49BA0", "#F6B079", "#FFD58E"),
        )
        halo(sx, sy, 46, "#FFB568", 210)
        halo(sx, sy, 20, "#FFE2A0", 230)
        painter.save()
        painter.setClipRect(QRectF(0, 0, 100, horizon))
        disque(sx, sy, 4.8, 4.8, "#FFF6D6")
        painter.restore()
        for x, y, w, a in (
            (4, 14, 30, 120),
            (30, 24, 34, 140),
            (56, 12, 28, 110),
            (50, 32, 36, 120),
            (70, 22, 26, 150),
        ):
            disque(x + w / 2, y, w / 2, 1.0, QColor(255, 170, 150, a))
            disque(x + w * 0.55, y - 0.7, w * 0.32, 0.6, QColor(255, 224, 190, a))
        for x, y, e in ((26, 15, 1.1), (34, 11, 0.8)):
            courbe((x - 2 * e, y), (x - 1 * e, y - 1.3 * e), (x, y), "#6A5A6E", 0.4)
            courbe((x, y), (x + 1 * e, y - 1.3 * e), (x + 2 * e, y), "#6A5A6E", 0.4)

        # Cap lointain dans la brume
        remplir(
            forme(
                (90, horizon),
                (92, horizon - 2.2, 96, horizon - 2.8),
                (100, horizon - 2.4),
                (100, horizon),
            ),
            QColor(150, 108, 134, 210),
        )

        # 1.2 -- Méditerranée : bleu profond et chemin de lumière --------------
        painter.fillRect(
            QRectF(0, horizon, 100, 100 - horizon),
            degrade(horizon, 100, "#F4B882", "#6C8EC0", "#1F5AA6", "#0E3A7E"),
        )
        colonne = QLinearGradient(0, horizon, 0, 90)
        colonne.setColorAt(0, QColor(255, 236, 190, 170))
        colonne.setColorAt(1, QColor(255, 220, 170, 0))
        remplir(
            poly([(sx - 3, horizon), (sx + 3, horizon), (sx + 11, 90), (sx - 13, 90)]),
            colonne,
        )
        y, pas = horizon + 0.8, 0.8
        while y < 78:
            for _ in range(5):
                x = hasard.uniform(-8, 100)
                trait(
                    (x, y),
                    (x + hasard.uniform(5, 16), y),
                    QColor(18, 60, 130, 120),
                    0.25 + (y - horizon) * 0.01,
                )
            for _ in range(2):
                x = hasard.uniform(
                    sx - 14 - (y - horizon) * 0.5, sx + 14 + (y - horizon) * 0.5
                )
                trait(
                    (x, y),
                    (x + hasard.uniform(1.4, 4.4), y),
                    QColor(255, 244, 210, 210),
                    0.25 + (y - horizon) * 0.012,
                )
            y += pas
            pas *= 1.09

        # 1.3 -- Falaise de craie dorée, à gauche ------------------------------
        falaise = (
            (0, 22),
            (6, 24),
            (12, 26.5),
            (18, 30),
            (24, 34.5),
            (30, 40.5),
            (35, 46),
            (38.4, 53),
            (37.6, 61),
            (40, 69),
            (33, 75),
            (0, 79),
        )
        roche_calcaire(falaise, 0, 40, 22, 78)
        # Garrigue sur le plateau : buissons, genêts et herbes sèches
        crete = forme(
            (0, 22),
            (6, 24),
            (12, 26.5),
            (18, 30),
            (24, 34.5),
            (30, 40.5),
            (34, 45),
            (31, 45.4),
            (26, 40.6),
            (20, 36.6),
            (14, 33.6),
            (8, 31),
            (0, 29.6),
        )
        remplir(crete, degrade(22, 45, "#8C8C4A", "#6A7640"))
        for _ in range(46):
            t = hasard.random()
            x = t * 33
            y = 24 + t * 18 + hasard.uniform(0, 5.5) - (0 if t < 0.8 else 2)
            disque(
                x,
                y,
                hasard.uniform(0.7, 1.6),
                hasard.uniform(0.5, 1.0),
                hasard.choice(("#7A8244", "#A29A52", "#5C6C3A", "#C6AE62")),
            )
        # Éboulis au pied de la falaise
        for _ in range(26):
            x = hasard.uniform(2, 38)
            y = hasard.uniform(70, 78) - (x * 0.05)
            disque(
                x,
                y,
                hasard.uniform(1.2, 2.8),
                hasard.uniform(0.8, 1.6),
                hasard.choice(("#8E8294", "#6D6580", "#B0A096")),
            )

        # 1.4 -- Rochers : l'aiguille principale d'Aphrodite et ses voisins ----
        # Petits rochers à gauche et à droite
        for contour, x0, x1, hy in (
            (
                (
                    (36, 69),
                    (37, 60),
                    (36.2, 53.5),
                    (38, 48.4),
                    (41.4, 46.2),
                    (43.6, 50.4),
                    (44.6, 58),
                    (45.4, 69),
                ),
                36,
                45.4,
                46,
            ),
            (
                ((76, 69), (77, 63), (79, 58.2), (82, 56), (84.2, 61), (85.4, 69)),
                76,
                85.4,
                56,
            ),
        ):
            roche_calcaire(contour, x0, x1, hy, 69)
            remplir(poly(list(contour)), QColor(255, 180, 110, 22))
        remplir(
            poly([(36.2, 53.5), (38, 48.4), (41.4, 46.2), (40.4, 49.6), (38, 51.4)]),
            "#7A8644",
        )
        # L'aiguille centrale
        contour = (
            (45, 69),
            (45.8, 62),
            (44.2, 55),
            (45.6, 49),
            (44.8, 44),
            (47.4, 40),
            (48.6, 35),
            (50.6, 32.6),
            (51.4, 28.6),
            (53.6, 29.4),
            (54.8, 25.4),
            (57.6, 23.4),
            (59.4, 21.4),
            (62.4, 21.8),
            (64.2, 20.2),
            (66.8, 22.6),
            (68.4, 26),
            (67.6, 29),
            (69.8, 32),
            (70.4, 37),
            (72.2, 41),
            (71.6, 46),
            (73.6, 51),
            (73, 58),
            (74.4, 63),
            (75, 69),
        )
        roche_calcaire(contour, 44, 75, 22, 69)
        zone = poly(list(contour))
        painter.save()
        painter.setClipPath(zone, Qt.ClipOperation.IntersectClip)
        # Facettes : plans de roche éclairés et dans l'ombre
        for pts, a in (
            (((55, 26), (63, 22), (70, 31), (66, 48), (58, 40)), 38),
            (((46, 41), (53, 31), (56, 44), (52, 62), (46, 58)), -55),
            (((64, 30), (70, 31), (73, 47), (72, 60), (66, 52)), 42),
        ):
            remplir(
                poly(list(pts)),
                (
                    QColor(255, 224, 170, a)
                    if a > 0
                    else QColor(46, 40, 86, int(-a * 0.7))
                ),
            )
        # Lueur rasante du couchant sur le flanc droit
        remplir(
            poly(
                [(68, 26), (70, 30), (72, 38), (74, 50), (72, 50), (70, 38), (67, 28)]
            ),
            QColor(255, 226, 160, 120),
        )
        painter.restore()
        # Végétation au sommet et en corniche
        for x, y, r in (
            (55.2, 27.2, 1.5),
            (59, 23.6, 1.7),
            (63.6, 23.2, 1.6),
            (67.4, 25.6, 1.4),
            (52, 31.6, 1.2),
            (70, 31.2, 1.3),
        ):
            disque(x, y, r, r * 0.65, hasard.choice(("#6A7640", "#8C8C4A", "#A29A52")))
        # Pied mouillé de l'aiguille
        disque(60, 68.6, 17, 1.6, QColor(30, 52, 100, 120))

        # Gerbes d'écume au pied de la roche
        for x, y, rx in (
            (40.5, 69.2, 6),
            (48, 69.8, 7),
            (62, 70.2, 9),
            (72, 69.6, 6),
            (80.6, 69.4, 6),
        ):
            ecume(x, y, rx, 1.1)
        for x, y, h in ((74, 67, 8), (76.4, 67.6, 6), (79, 67, 7), (47, 68, 5)):
            for _ in range(11):
                disque(
                    x + hasard.uniform(-1.6, 1.8),
                    y - hasard.uniform(0.5, h),
                    hasard.uniform(0.25, 0.55),
                    hasard.uniform(0.25, 0.5),
                    QColor(255, 255, 255, int(hasard.uniform(150, 235))),
                )

        # 1.5 -- Rouleaux qui déferlent vers la plage --------------------------
        for y, x0, creux, f in (
            (71.6, 30, 1.2, 0.8),
            (75.6, 4, 1.6, 1.0),
            (80.4, -4, 2.0, 1.3),
        ):
            vague(x0, 104, y, creux, f)

        # 1.6 -- Plage de galets -----------------------------------------------
        rivage = ((0, 82), (14, 85.2), (30, 88), (50, 89.4), (72, 90), (100, 89))
        plage = poly([*rivage, (100, 100), (0, 100)])
        remplir(plage, degrade(82, 100, "#C7B3A0", "#B59E8B", "#8F7B6E"))
        painter.save()
        painter.setClipPath(plage, Qt.ClipOperation.IntersectClip)
        # Galets : de plus en plus gros vers le premier plan
        galets = []
        for _ in range(360):
            y = hasard.uniform(83, 101)
            x = hasard.uniform(-2, 102)
            galets.append((y, x))
        for y, x in sorted(galets):
            r = 0.55 + (y - 83) * 0.095
            couleur = hasard.choice(
                (
                    "#E9DCCB",
                    "#B9A998",
                    "#D9B8A0",
                    "#8E8F96",
                    "#C9C2B2",
                    "#F2E9DC",
                    "#A79488",
                    "#CDB8A4",
                )
            )
            disque(x, y + r * 0.15, r * 1.05, r * 0.72, QColor(60, 44, 50, 110))
            disque(x, y, r * 1.05, r * 0.72, couleur)
            disque(
                x - r * 0.25, y - r * 0.22, r * 0.5, r * 0.3, QColor(255, 255, 255, 90)
            )
        painter.restore()
        # Bord mouillé : dentelle d'écume qui lèche les galets
        liseré = QPainterPath(QPointF(*rivage[0]))
        for (xa, ya), (xb, yb) in zip(rivage, rivage[1:]):
            liseré.quadTo((xa + xb) / 2, (ya + yb) / 2 - 1.8, xb, yb)
        painter.strokePath(liseré, QPen(QColor(255, 255, 255, 235), 1.1))
        painter.strokePath(liseré, QPen(QColor(120, 160, 210, 90), 1.6))
        for x in range(0, 100, 4):
            disque(
                x + hasard.uniform(0, 3),
                84.8 + x * 0.04 + hasard.uniform(0, 3.5),
                hasard.uniform(0.6, 1.4),
                0.4,
                QColor(255, 255, 255, 190),
            )

        # 1.7 -- Coquillage de Vénus (Aphrodite) posé sur les galets -----------
        cx, cy, R = 18, 94.4, 8.4
        disque(cx + 0.8, cy + 3.2, R * 1.0, R * 0.32, QColor(40, 30, 40, 120))
        coquille = QPainterPath(QPointF(cx, cy + 3.6))
        nb = 7
        for k in range(nb + 1):
            a = math.radians(-165 + 150 * k / nb)
            x = cx + R * math.cos(a)
            y = cy + 3.6 + R * 0.88 * math.sin(a)
            if k == 0:
                coquille.lineTo(x, y)
            else:
                am = math.radians(-165 + 150 * (k - 0.5) / nb)
                coquille.quadTo(
                    cx + R * 1.12 * math.cos(am),
                    cy + 3.6 + R * 0.98 * math.sin(am),
                    x,
                    y,
                )
        coquille.closeSubpath()
        painter.fillPath(
            coquille, degrade(cy - 6, cy + 4, "#FFF6F0", "#F7D8D2", "#E9B5B0")
        )
        painter.save()
        painter.setClipPath(coquille, Qt.ClipOperation.IntersectClip)
        for k in range(9):
            a = math.radians(-165 + 150 * k / 8)
            trait(
                (cx, cy + 3.6),
                (cx + R * 1.1 * math.cos(a), cy + 3.6 + R * 1.0 * math.sin(a)),
                QColor(214, 150, 150, 170),
                0.35,
            )
        for rr in (0.35, 0.62, 0.84):
            arc = QPainterPath()
            arc.arcMoveTo(
                QRectF(
                    cx - R * rr, cy + 3.6 - R * rr * 0.95, 2 * R * rr, 2 * R * rr * 0.95
                ),
                15,
            )
            arc.arcTo(
                QRectF(
                    cx - R * rr, cy + 3.6 - R * rr * 0.95, 2 * R * rr, 2 * R * rr * 0.95
                ),
                15,
                150,
            )
            painter.strokePath(arc, QPen(QColor(255, 255, 255, 120), 0.3))
        painter.restore()
        remplir(
            poly(
                [
                    (cx - 2.2, cy + 3.5),
                    (cx + 2.2, cy + 3.5),
                    (cx + 1.4, cy + 5.2),
                    (cx - 1.4, cy + 5.2),
                ]
            ),
            "#D99A98",
        )
        disque(cx - 1.2, cy - 1.2, 1.2, 0.8, QColor(255, 255, 255, 120))

        # 1.8 -- Branche d'olivier sur les galets (clin d'œil au drapeau) ------
        tige = QPainterPath(QPointF(99, 99.4))
        tige.quadTo(82, 96.6, 58, 92)
        painter.strokePath(tige, QPen(QColor("#5A4026"), 0.8))
        for k in range(10):
            t = (k + 1) / 11
            bx = 99 + (58 - 99) * t
            by = 99.4 + (92 - 99.4) * t - 1.2 * math.sin(math.pi * t)
            for lado in (-1, 1):
                long = 8.0 - t * 2.4
                fin = (bx - long * 0.62, by + lado * long * 0.62)
                feuille = forme(
                    (bx, by),
                    (
                        (bx + fin[0]) / 2 + lado * 0.2,
                        (by + fin[1]) / 2 - lado * 0.75 - 0.3,
                        fin[0],
                        fin[1],
                    ),
                    (
                        (bx + fin[0]) / 2 - lado * 0.2,
                        (by + fin[1]) / 2 + lado * 0.75 + 0.3,
                        bx,
                        by,
                    ),
                )
                remplir(feuille, "#6E8444" if lado > 0 else "#A5B58A")
                trait((bx, by), fin, QColor(50, 70, 36, 150), 0.25)
        for x, y in ((88.4, 97.6), (79, 95.2), (70, 93.6)):
            trait((x, y), (x - 0.2, y - 1.2), "#5A4026", 0.3)
            disque(x, y, 1.5, 1.2, "#4E4A3A")
            disque(x - 0.45, y - 0.4, 0.5, 0.35, QColor(210, 220, 190, 150))

        # 1.9 -- Coquelicots au pied de la falaise -----------------------------
        for x, y in ((6, 77.4), (11, 79), (16.4, 77), (22, 78.6), (27, 76.6)):
            trait((x, y), (x + 0.2, y + 3.0), "#52743A", 0.35)
            disque(x, y, 0.9, 0.8, "#D83A2E")
            disque(x, y, 0.3, 0.3, "#2A1E2C")

        # 1.10 -- Chaleur du couchant sur toute la scène -----------------------
        halo(sx, sy + 4, 60, "#FF9A5A", 55)

        # 1.11 -- Drapeau ------------------------------------------------------
        encadrer(3, 3, 19.5, 13, chypre)
    finally:
        painter.restore()
