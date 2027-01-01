################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.222 – Sri Lanka                                                          #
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


def draw_sri_lanka_icon(painter: QPainter, centre: QPointF, taille: float):
    """Sigiriya, le Rocher du Lion, et ses jardins d'eau (zone 100 x 100)."""

    hasard = random.Random(4094)  # feuillage identique à chaque affichage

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

    def degrade(y1, y2, *couleurs):
        g = QLinearGradient(0, y1, 0, y2)
        for i, couleur in enumerate(couleurs):
            g.setColorAt(i / (len(couleurs) - 1), QColor(couleur))
        return g

    def degrade_x(x1, x2, *couleurs):
        g = QLinearGradient(x1, 0, x2, 0)
        for i, couleur in enumerate(couleurs):
            g.setColorAt(i / (len(couleurs) - 1), QColor(couleur))
        return g

    def remplir(path, couleur):
        brosse = QColor(couleur) if isinstance(couleur, str) else couleur
        painter.fillPath(path, brosse)

    def trait(x1, y1, x2, y2, couleur, epaisseur):
        pen = QPen(QColor(couleur) if isinstance(couleur, str) else couleur, epaisseur)
        pen.setCapStyle(Qt.PenCapStyle.RoundCap)
        painter.setPen(pen)
        painter.drawLine(QPointF(x1, y1), QPointF(x2, y2))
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

    def jungle(path, couleurs, nombre, rayon):
        """Couvre une forme de cimes d'arbres (dessinées du fond vers l'avant)."""
        zone = path.boundingRect()
        painter.save()
        painter.setClipPath(path, Qt.ClipOperation.IntersectClip)
        points = [
            (
                hasard.uniform(zone.left(), zone.right()),
                hasard.uniform(zone.top(), zone.bottom()),
            )
            for _ in range(nombre)
        ]
        for x, y in sorted(points, key=lambda p: p[1]):
            r = rayon * hasard.uniform(0.7, 1.3)
            disque(x, y, r, r * 0.85, couleurs[0])
            disque(x - r * 0.2, y - r * 0.3, r * 0.6, r * 0.45, couleurs[1])
        painter.restore()

    def nuage(x, y, s):
        for dx, dy, r in ((0, 0, 4), (4.5, -2, 5.5), (10, 0, 4.5), (5, 1.6, 6)):
            disque(x + dx * s, y + dy * s, r * s * 1.25, r * s * 0.65, "#FFFFFF")

    def patte(x, y, s, miroir):
        """Patte de lion monumentale : jambe, trois orteils et griffes."""
        painter.save()
        painter.translate(x, y)
        painter.scale(-s if miroir else s, s)
        # Jambe qui s'élargit vers le pied
        remplir(
            forme(
                (-3, -12), (3, -12), (3.2, -8), (5.6, -4.6), (-5.6, -4.6), (-3.2, -8)
            ),
            degrade_x(-5, 5, "#E2D3B3", "#B8A380", "#7D6A55"),
        )
        trait(-1.2, -11.5, -1.6, -5, "#8E7A62", 0.35)
        # Orteils
        for dx in (-3.9, 0, 3.9):
            disque(dx, -2.6, 2.2, 2.6, "#CDBA9A")
            disque(dx - 0.4, -3.2, 1.3, 1.5, "#E8DBBE")
            disque(dx, -0.9, 2.0, 1.1, "#9C8870")
        for dx in (-1.95, 1.95):
            trait(dx, -4.4, dx, -0.8, "#5E4B3C", 0.4)
        # Griffes
        for dx in (-3.9, 0, 3.9):
            remplir(
                poly([(dx - 1.2, -0.4), (dx + 1.2, -0.4), (dx + 0.3, 2.8)]), "#FFF4D6"
            )
            trait(dx - 1.2, -0.4, dx + 0.3, 2.8, "#6B5646", 0.3)
        painter.restore()

    def palmier(x0, y0, x1, y1, s):
        """Cocotier penché : tronc annelé et palmes retombantes."""
        sens = 1 if x1 > x0 else -1
        tronc = poly(
            [(x0 - 1.8 * s, y0), (x1 - 0.9, y1), (x1 + 0.9, y1), (x0 + 1.8 * s, y0)]
        )
        tronc = forme(
            (x0 - 1.8 * s, y0),
            (x0 + sens * 3, (y0 + y1) / 2, x1 - 0.9, y1),
            (x1 + 0.9, y1),
            (x0 + sens * 3 + 1.2, (y0 + y1) / 2, x0 + 1.8 * s, y0),
        )
        remplir(
            tronc, degrade_x(min(x0, x1) - 3, max(x0, x1) + 3, "#8E6F4D", "#5C4533")
        )
        for k in range(1, 9):
            t = k / 9
            xt = (1 - t) ** 2 * x0 + 2 * (1 - t) * t * (x0 + sens * 3) + t * t * x1
            yt = y0 + (y1 - y0) * t
            trait(xt - 1.3 * s, yt, xt + 1.3 * s, yt - 0.5, "#4A3728", 0.35)
        for angle, long, couleur in (
            (200, 17, "#2F7A3E"),
            (-20, 17, "#2F7A3E"),
            (235, 15, "#3E9148"),
            (-55, 15, "#3E9148"),
            (180, 13, "#256B35"),
            (10, 13, "#256B35"),
            (270, 11, "#4BA052"),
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
            w = 2.6 * s
            remplir(
                forme(
                    (x1, y1),
                    (milieu[0] + nx * w, milieu[1] + ny * w, fin[0], fin[1]),
                    (milieu[0] - nx * w, milieu[1] - ny * w, x1, y1),
                ),
                couleur,
            )
        disque(x1 - 0.5, y1 + 1.2, 1.1, 1.1, "#7A5A32")
        disque(x1 + 1.3, y1 + 1.6, 1.0, 1.0, "#6B4A2C")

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

    def sri_lanka(l, h):
        """Le lion au sabre et ses quatre feuilles de pipal."""
        fond = (
            "102,15.9 102.6,16.6 101.3,20.5 100.5,28 99.8,47 102.5,48.7 102.4,50.4 "
            "101.2,51.9 107,57.5 107.2,53.4 108.8,49.2 116.6,41.9 116.2,41.3 "
            "114.5,42.9 112.9,41.1 112.1,41.9 110.7,40.6 107.4,41.5 108.1,39.9 "
            "104.7,40.2 106.4,35.9 105.3,34.4 105.9,33.2 115.8,35.9 113.8,33.4 "
            "113.2,34.4 111.7,33.7 111.8,34.8 110,33.9 106.3,30.2 105,26.4 "
            "106.5,24.1 109,24.4 109.9,26.5 116.6,25.2 117.6,24.1 117.1,22.6 "
            "120.9,22.3 123.5,23.7 123.9,21.8 125.1,21.5 128.4,23.4 129.6,21.5 "
            "134.5,23.8 137.3,21.5 136.8,24.5 134.9,27.1 136.1,29.8 135.9,36.2 "
            "135.2,37.1 136,40.2 134.6,40.2 135.4,42.3 137,43.4 158.8,42.8 "
            "163.4,41.5 165.1,39.3 164,36.6 161.6,35.9 148.9,36.9 140.9,35 "
            "139.9,37.2 139.1,37.2 137.8,35.2 138.5,32.1 136.6,29.5 136.2,26.5 "
            "137.4,23.9 141.6,21 145.8,20 151.7,20.4 158,23 166.7,29.1 167.8,27.1 "
            "170.2,27.3 170.9,30.3 169.8,31.7 167.7,32.3 164.5,31.3 159.9,27.7 "
            "161,29.8 160.6,30.5 158.2,29.7 156.2,28 154.9,29.6 152.6,30.2 "
            "153.4,26.8 151.6,24.5 151.3,27.9 148.5,29.9 146.5,30.3 148,26.2 "
            "145.3,23.7 144.1,26.3 141.9,25.3 139.6,27 140.8,29.4 143.5,27.7 "
            "146.8,28.8 144,30.5 144.5,32.3 146.7,30.9 147.9,32.9 149.9,33.6 "
            "162.9,32.8 166.2,34.1 168.2,36.2 168.7,40.3 165.7,44.1 168.4,49.8 "
            "168.2,55.4 165.3,65.2 166.1,69.2 168.8,71.3 165.4,75.8 167.1,80.8 "
            "165.5,81.2 163.5,80.5 161.6,81.2 159.9,80.4 157.6,81.2 156.4,80.5 "
            "152.7,81.2 150.9,80.5 149.1,81.2 147.5,80.5 145.7,81.2 144.1,80.4 "
            "141.7,81.2 141.6,79.7 142.9,78 147.3,77.3 148.4,76.4 148,70.2 "
            "144.2,64.8 143.3,61.1 138.6,61.8 127.6,66.1 125.2,70.8 128.8,72.6 "
            "127,74.8 123.9,76.1 124.1,79.2 122.7,81.2 119.8,80.5 118.1,81.2 "
            "115.9,80.5 114.4,81.2 112.4,80.5 110.2,81.1 110.1,79.8 111.6,77.3 "
            "116.8,76.7 118.4,75.5 118.8,73.2 117.3,67.7 112.7,65.4 110.3,67.5 "
            "108.4,68.1 103.3,64.5 101.9,65.4 101,64.5 100.9,60.5 99.9,59.6 99.3,60 "
            "100.2,60.7 100.2,61.7 98,62 99.1,63.7 98.1,66 98.8,67.3 100.3,66.6 "
            "101.1,67.3 100.8,68.8 98.8,69.8 100.5,71.3 98,71.6 96.6,73.6 95,71.6 "
            "92.7,71.3 94.3,69.8 92.9,69.2 92,67.6 92.8,66.6 94.7,66.9 94.9,65.4 "
            "93.9,63.6 95.1,62.3 93.3,61.8 92.9,60.6 93.8,59.8 95.1,60.2 95.2,59.4 "
            "93.4,54.5 94.2,52.5 91.8,51.2 91.1,49.1 92,47.7 94.1,47.1 94.8,27.2 "
            "97.3,20.2 / 78,12 80.8,12.6 82,14.1 84,25.3 81,21.8 74,18.9 74.1,12.8 / "
            "83.8,74.6 81.6,86.6 79.3,87.9 74.1,87.1 74,81 81,78.1 / 182.5,12 "
            "186.9,12.8 186.9,19.3 180.2,21.8 177.3,25.3 179.1,14.4 180.4,12.7 / "
            "177.3,74.7 180.5,78.3 186.9,80.7 186.9,87.1 183.6,87.9 180.5,87.3 "
            "179,85.1"
        )
        lion = (
            "145.3,20.5 151.4,20.9 154.5,21.9 166.5,29.6 167.5,29.5 167.6,28 "
            "168.7,27.3 170.5,28.7 170.1,30.8 168.3,31.7 164.8,30.9 159.3,26.6 "
            "160.5,29.9 157.8,28.8 156.2,26.8 154.9,29 152.8,29.8 153.8,26.2 "
            "152.6,24.5 150.6,23.7 150.9,27.7 147.6,29.5 148.5,27.7 148.4,25.6 "
            "147.3,24.1 144.8,23 143.8,25.9 141.4,24.8 139.1,27 139.3,28.5 "
            "140.8,30.1 142.8,28.4 145.7,28.8 143.4,30.5 144.4,33.1 146.6,31.4 "
            "147.4,33.2 149.4,34.1 163,33.4 165.5,34.3 167.7,36.3 168.4,38.8 "
            "168,40.7 164.9,44.1 167.9,49.7 167.7,55.4 164.8,65.2 165.6,69.5 "
            "168.3,71.2 164.8,75.7 166.6,80.5 163.3,79.8 161.5,80.7 159.8,79.8 "
            "157.6,80.7 156.6,79.8 154.5,80.7 155.9,78.4 160.7,76.5 160.7,71.4 "
            "159.2,69.2 148.1,61.2 144.3,60.5 139.7,60.9 127.7,65.5 130.2,59.8 "
            "130.3,56 129.1,61.6 124.7,70.2 125.3,71.7 128.2,72.6 126.6,74.5 "
            "123.4,75.9 123.7,78.9 122.8,80.5 119.5,80 117.3,80.7 115.9,79.8 "
            "114.5,80.7 112.6,79.9 110.5,80.6 111.9,77.8 117,77.2 119.4,74.5 "
            "116.9,64 117.3,59.6 116.5,62 116.7,67 110.2,62.4 107.5,56.7 107.9,52.7 "
            "109.4,49.3 117.2,42 115.9,40.9 114.5,42.3 112.8,40 112.1,41.3 "
            "110.9,40.1 108.4,40.8 109,39.1 105.5,39.6 107,36.2 113.7,37.4 "
            "113.3,38.7 117.3,39 117.7,38.2 113.7,32.2 113.1,33.8 111.2,32.5 "
            "111.1,33.9 107,30.2 105.6,27.1 105.8,25.3 108.1,24.5 109.5,27.1 "
            "116.5,25.9 118,24.5 118.1,23 121,22.9 123.7,24.2 124.4,22 125.1,22 "
            "128.4,24.3 129.8,22 134.1,24.3 136.6,22.9 135.8,25.4 134.2,27.1 "
            "135.5,29.8 135.4,36.6 133,34.5 131.2,30.7 131.2,34 129,32.8 131.2,35.2 "
            "131.8,31.9 132.7,34.7 134.7,36.7 135.5,40 130.9,36.2 129.9,37.8 "
            "128.1,36.1 127.7,38.2 125.9,37 127.7,39.1 128.8,37.3 130.2,38.4 "
            "130.8,37 133.9,39.7 135.2,42.9 130.6,41.6 137.2,45.2 134.1,45.2 "
            "133.8,47.6 130.2,46.5 128.2,48.4 126.3,44 124.8,47.1 123.4,45.2 "
            "121.6,47.8 120.7,45.5 120,47.4 118.5,48.4 117.9,45.6 115.8,46.6 "
            "116.7,43.8 114.8,46.8 117.4,46.5 118,49.2 120.8,46.7 121.4,48.6 "
            "123.3,46.1 124.6,48 126.2,44.7 128,49 130.4,47 134.3,48.1 134.5,45.7 "
            "137.7,45.2 136,43.8 159.2,43.3 163,42.3 165.2,40.3 165.2,37.2 "
            "162.1,35.4 148.7,36.3 141,34.5 139.5,36.8 138.3,35 139.1,32.1 137,28.8 "
            "137,25.6 139.7,22.6 / 102,16.5 100.1,26.2 99.3,46.2 98.5,48.5 99,49.8 "
            "94.8,49.9 94.8,31.5 96.8,22.2 98.9,18.9 / 143.9,60.9 147.3,61.3 "
            "150.1,62.9 154.8,66.8 153.4,68.8 153.8,70.1 156.6,71.1 153.8,75.4 "
            "154.3,79.6 153.8,80.6 150.8,79.8 149,80.7 147.7,79.7 145.5,80.7 "
            "144.2,79.7 142,80.7 143.4,78.3 147.3,77.8 148.9,76.6 148.6,70.5 "
            "144.2,63.7 / 100.5,52 107.2,58.4 112,65.5 108.2,67.6 103.4,63.9 "
            "101.6,64.5 101.4,60.6 100.3,59.2 100.9,56 98.9,57.9 100.9,55.1 "
            "100.6,54.1 99.8,56 98.9,56.1 100.9,52.9 98.8,53.4 97.7,52.6 / 78.1,12.3 "
            "80.4,12.8 81.7,14.5 83.4,24.1 81.2,21.5 75.9,19.7 74,18.2 74.5,13.2 / "
            "83.4,75.9 82,84.4 80.6,87 78.1,87.6 74.5,86.7 74,84.3 74.5,81 80.9,78.7 "
            "/ 182.7,12.3 186.7,13.2 186.9,18.8 180.4,21.2 177.9,24.1 179.5,14.5 "
            "180.9,12.8 / 177.9,75.9 180.2,78.6 186.9,81.2 186.7,86.7 183.1,87.6 "
            "180.8,87 179.4,85 / 95.7,59.6 99.8,60.9 99.4,61.7 97.3,61.6 98.5,63.7 "
            "97.6,65.9 98.6,67.8 99.8,67.1 100.6,67.6 100.2,68.7 98,69.5 99.3,70.9 "
            "97.6,71.2 96.6,73 95.5,71.2 93.8,70.9 95,69.6 93.1,68.8 92.6,67.6 "
            "93.3,67.1 94.3,68 95.2,67.1 95.5,65.4 94.6,63.6 95.7,62 93.7,61.4 "
            "93.4,60.6 95.2,60.7 / 99.7,47.7 101.3,48 102,49.9 100.9,51.3 98.5,52.1 "
            "93,51.5 91.7,50.1 91.9,48.5 94.4,47.8 94.6,50.2 97.5,50.6 99.5,49.9 "
            "98.9,48.4 / 105.9,33.8 116.3,36.6 117.3,38.2 113.7,38.3 114.2,37.1 "
            "107.7,35.9 / 94.2,54.1 97.8,54.9 98.6,55.9 94.7,55.5 / 94.9,56 "
            "97.7,56.5 98.6,57.6 95,57.2 / 94.9,52.7 97.8,53.2 98.6,54.3 95.2,53.7 / "
            "95.2,57.7 97.5,58.1 98.6,59.1 95.9,59.1"
        )
        creux = (
            "155.2,67.3 159.8,70.6 160.2,76.2 154.8,78.5 154.4,75.7 157.2,71.5 "
            "156.9,70.5 154.3,69.8"
        )
        k = h / 100
        bandeau(0, 0, l, h, "#FFBE29")
        for x, w, c in (
            (9.4, 25.8, "#00534E"),
            (35.2, 25.8, "#EB7400"),
            (70.6, 120, "#8D153A"),
        ):
            bandeau(x * k, 9.4 * k, w * k, 81.2 * k, c)
        releve("#2A060E", fond, k)
        releve("#8D153A", creux, k)
        releve("#FFBE29", lion, k)

    painter.save()

    try:

        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        base = 66  # pied du rocher

        # 1.1 -- Ciel tropical, soleil voilé et nuages -------------------------
        painter.fillRect(
            QRectF(0, 0, 100, 100), degrade(0, 62, "#4E9FDA", "#9FD0EA", "#FBE5BE")
        )
        halo = QRadialGradient(88, 13, 24)
        halo.setColorAt(0, QColor(255, 248, 215, 230))
        halo.setColorAt(1, QColor(255, 235, 170, 0))
        painter.setBrush(halo)
        painter.drawEllipse(QPointF(88, 13), 24, 24)
        disque(88, 13, 4.2, 4.2, "#FFF8DA")
        nuage(60, 12, 1.1)
        nuage(82, 26, 0.8)
        nuage(4, 38, 0.8)
        for x, y, e in ((40, 8, 1.0), (45, 5, 0.8), (35, 4.4, 0.7)):
            courbe((x - 2 * e, y), (x - 1 * e, y - 1.3 * e), (x, y), "#3E4A52", 0.45)
            courbe((x, y), (x + 1 * e, y - 1.3 * e), (x + 2 * e, y), "#3E4A52", 0.45)

        # 1.2 -- Collines lointaines dans la brume -----------------------------
        remplir(forme((0, 62), (0, 50), (12, 44, 24, 52), (30, 62)), "#8FB3B0")
        remplir(forme((70, 62), (78, 50), (90, 42, 100, 48), (100, 62)), "#8FB3B0")

        # 1.3 -- Le rocher : falaise verticale, couronnée d'un plateau boisé ---
        silhouette = poly(
            [
                (4, base),
                (14, 59),
                (22, 52),
                (25, 47),
                (23, 38),
                (24.5, 29),
                (26.5, 22),
                (31, 17.5),
                (38, 14.5),
                (47, 13),
                (57, 13.4),
                (66, 15),
                (72, 18.5),
                (75, 24),
                (76, 32),
                (74.5, 40),
                (76.5, 47),
                (80, 53),
                (88, 59),
                (97, base),
            ]
        )
        remplir(
            silhouette, degrade_x(23, 77, "#D9936A", "#BD7A58", "#8C5C4B", "#5C403A")
        )
        painter.save()
        painter.setClipPath(silhouette, Qt.ClipOperation.IntersectClip)
        # Coulées sombres, typiques du granite tropical
        for _ in range(34):
            x = hasard.uniform(25, 77)
            y0 = hasard.uniform(22, 36)
            longueur = hasard.uniform(8, 26)
            courbe(
                (x, y0),
                (x + hasard.uniform(-1.5, 1.5), y0 + longueur / 2),
                (x + hasard.uniform(-1.2, 1.2), y0 + longueur),
                QColor(48, 30, 28, int(hasard.uniform(70, 150))),
                hasard.uniform(0.5, 1.5),
            )
        # Failles verticales de la paroi
        for x1, x2 in ((33, 32), (43, 44.5), (58, 56.5), (67, 68.5)):
            courbe((x1, 24), ((x1 + x2) / 2 + 1, 36), (x2, 50), "#3E2924", 0.7)
        # Surplomb sous le plateau
        painter.fillRect(
            QRectF(20, 17, 62, 9),
            degrade(17, 26, QColor(40, 24, 22, 150), QColor(40, 24, 22, 0)),
        )
        # Lumière rasante sur l'arête de gauche
        courbe((25, 47), (22.6, 38), (24.5, 29), "#F3C198", 1.0)
        courbe((24.5, 29), (25.2, 24), (28, 20.5), "#F3C198", 0.9)
        painter.restore()

        # Grotte des fresques et son escalier en spirale
        remplir(
            forme((31, 36.5), (34, 31.5, 40, 31.8), (44, 36.5), (38, 38.2)), "#3A2420"
        )
        for k in range(6):
            y = 33.1 + k * 0.9
            trait(34.2, y, 41, y + 0.6, "#E8B83E", 0.4)
        trait(34, 33, 34, 38, "#E8B83E", 0.35)
        trait(41.2, 33.4, 41.2, 38, "#E8B83E", 0.35)

        # Plateau : forêt et ruines du palais
        plateau = forme(
            (26.5, 22),
            (31, 17.5),
            (38, 14.5),
            (47, 13),
            (57, 13.4),
            (66, 15),
            (72, 18.5),
            (75, 24),
            (71, 21.5),
            (66, 19.2),
            (57, 19.2),
            (47, 20),
            (38, 20.6),
            (31, 22.4),
        )
        remplir(plateau, "#2F5A3D")
        jungle(plateau, ("#3A6A44", "#78AA5D"), 60, 2.0)
        for x, y, w, h in ((50, 11.4, 6, 2.4), (57, 12, 3.5, 1.8), (44, 12, 3.2, 1.5)):
            painter.fillRect(QRectF(x, y, w, h), QColor("#EAD7B4"))
            painter.fillRect(QRectF(x, y, w * 0.45, h), QColor("#F8EBCF"))

        # 1.4 -- Escalier en zigzag qui monte vers le sommet -------------------
        zigzag = [
            (50, 47),
            (58.5, 43.6),
            (45, 40),
            (57, 35.6),
            (47, 31.6),
            (55, 27.8),
            (50, 24),
        ]
        for (xa, ya), (xb, yb) in zip(zigzag, zigzag[1:]):
            trait(xa, ya, xb, yb, "#4A3028", 1.5)
            trait(xa, ya, xb, yb, "#EBDDBF", 0.85)

        # 1.5 -- Éboulis et pied boisé du rocher -------------------------------
        pente_g = poly([(4, base + 1), (14, 59), (22, 52), (40, 49.5), (42, base + 1)])
        pente_d = poly([(58, base + 1), (60, 49.5), (80, 53), (88, 59), (97, base + 1)])
        for pente in (pente_g, pente_d):
            remplir(pente, "#4B4033")
            jungle(pente, ("#2F5A3D", "#5E9650"), 85, 2.5)
        # Gros blocs de granite au centre, derrière l'escalier des pattes
        remplir(
            poly(
                [(40, base + 1), (41, 54), (46, 49), (54, 49), (59, 54), (60, base + 1)]
            ),
            degrade(49, base, "#8E6A55", "#5C463C"),
        )

        # 1.6 -- Canopée lointaine derrière les jardins ------------------------
        remplir(
            forme(
                (0, base),
                (0, 62),
                (8, 60, 16, 63),
                (30, 61, 42, 65),
                (58, 65),
                (70, 61, 84, 63),
                (92, 60, 100, 62),
                (100, base),
            ),
            "#2C5A3C",
        )
        jungle(
            forme((0, base), (0, 61), (30, 60), (100, 61), (100, base)),
            ("#2F6240", "#5C9650"),
            120,
            2.4,
        )

        # 1.7 -- Pattes de lion et escalier monumental -------------------------
        remplir(
            poly([(47.2, 48), (52.8, 48), (56.5, 66), (43.5, 66)]),
            degrade(48, 66, "#F4EADB", "#CBB79A"),
        )
        for k in range(1, 12):
            y = 48 + k * 1.55
            largeur = 2.8 + k * 0.38
            trait(50 - largeur, y, 50 + largeur, y, "#A8957A", 0.3)
            trait(50 - largeur, y - 0.35, 50 + largeur, y - 0.35, "#FFFFFF", 0.22)
        trait(47.2, 48, 43.5, 66, "#5E4638", 0.5)
        trait(52.8, 48, 56.5, 66, "#5E4638", 0.5)
        # Brume légère au pied de la paroi
        brume = QLinearGradient(0, 50, 0, 66)
        brume.setColorAt(0, QColor(250, 240, 220, 0))
        brume.setColorAt(1, QColor(250, 240, 220, 130))
        painter.fillRect(QRectF(0, 50, 100, 16), brume)

        # 1.8 -- Jardins d'eau : bassins symétriques et chaussée centrale ------
        def x_a(u, y):  # abscisse d'une ligne de fuite (point de fuite en 50, 62)
            return 50 + u * (y - 62) / 38

        y_haut, y_bas = 68, 100
        bassin_g = poly(
            [
                (x_a(-100, y_haut), y_haut),
                (x_a(-19, y_haut), y_haut),
                (x_a(-19, y_bas), y_bas),
                (x_a(-100, y_bas), y_bas),
            ]
        )
        bassin_d = poly(
            [
                (x_a(19, y_haut), y_haut),
                (x_a(100, y_haut), y_haut),
                (x_a(100, y_bas), y_bas),
                (x_a(19, y_bas), y_bas),
            ]
        )
        # Sol de pierre et pelouse autour
        remplir(
            poly([(0, base), (100, base), (100, 100), (0, 100)]),
            degrade(base, 100, "#8FB265", "#5E8E43"),
        )
        for bassin in (bassin_g, bassin_d):
            remplir(bassin, degrade(y_haut, y_bas, "#A9D4DE", "#5BA3BC", "#3F85A6"))
            painter.save()
            painter.setClipPath(bassin, Qt.ClipOperation.IntersectClip)
            # Reflet inversé du rocher
            reflet = poly(
                [
                    (x, base + (base - y) * 0.62)
                    for x, y in [
                        (4, base),
                        (14, 59),
                        (22, 52),
                        (25, 47),
                        (23, 38),
                        (24.5, 29),
                        (26.5, 22),
                        (31, 17.5),
                        (38, 14.5),
                        (47, 13),
                        (57, 13.4),
                        (66, 15),
                        (72, 18.5),
                        (75, 24),
                        (76, 32),
                        (74.5, 40),
                        (76.5, 47),
                        (80, 53),
                        (88, 59),
                        (97, base),
                    ]
                ]
            )
            g = QLinearGradient(0, base, 0, base + (base - 13) * 0.62)
            g.setColorAt(0, QColor(140, 90, 66, 120))
            g.setColorAt(1, QColor(140, 90, 66, 10))
            painter.fillPath(reflet, g)
            for k in range(14):
                y = 69 + k * 2.3 + k * k * 0.04
                x0 = hasard.uniform(0, 60)
                trait(
                    x0,
                    y,
                    x0 + hasard.uniform(10, 30),
                    y,
                    QColor(190, 235, 240, 140),
                    0.25 + (y - 68) * 0.015,
                )
            painter.restore()
            # Margelle de pierre
            painter.setPen(QPen(QColor("#E8DCC0"), 0.8))
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.drawPath(bassin)
            painter.setPen(Qt.PenStyle.NoPen)

        # Chaussée centrale vers l'escalier des pattes
        chaussee = poly(
            [
                (x_a(-19, base), base),
                (x_a(19, base), base),
                (x_a(19, 100), 100),
                (x_a(-19, 100), 100),
            ]
        )
        remplir(chaussee, degrade(base, 100, "#E7D9B4", "#CDB98C"))
        painter.save()
        painter.setClipPath(chaussee, Qt.ClipOperation.IntersectClip)
        y, pas = base + 1, 1.0
        while y < 100:
            trait(0, y, 100, y, "#B8A47A", 0.2 + (y - base) * 0.012)
            y += pas
            pas *= 1.18
        trait(50, base, 50, 100, "#B8A47A", 0.3)
        painter.restore()

        # Pattes de lion : dessinées après le sol pour garder leurs griffes
        patte(39.5, 66, 1.35, False)
        patte(60.5, 66, 1.35, True)

        # Nénuphars et lotus
        for x, y, e in (
            (18, 78, 1.0),
            (26, 74, 0.8),
            (9, 88, 1.4),
            (30, 90, 1.5),
            (82, 77, 1.0),
            (74, 73, 0.8),
            (91, 87, 1.4),
            (70, 91, 1.5),
        ):
            disque(x, y, 3.2 * e, 1.0 * e, "#3E8E4A")
            disque(x - 0.6 * e, y - 0.2 * e, 2.2 * e, 0.7 * e, "#58AA5A")
            if e > 0.9:
                for dx in (-0.9, 0, 0.9):
                    remplir(
                        forme(
                            (x + dx * e, y - 0.4 * e),
                            (
                                x + (dx - 0.8) * e,
                                y - 2.2 * e,
                                x + dx * e * 1.4,
                                y - 3.2 * e,
                            ),
                            (x + (dx + 0.8) * e, y - 2.2 * e, x + dx * e, y - 0.4 * e),
                        ),
                        "#F4A6C4" if dx else "#FFC9DB",
                    )

        # 1.9 -- Cocotiers du premier plan -------------------------------------
        palmier(4, 100, 14, 54, 1.15)
        palmier(97, 100, 87, 58, 1.0)

        # Fleurs de frangipanier au sol
        for x, y in ((36, 95), (62, 97), (24, 97), (78, 95)):
            for a in range(5):
                ang = math.radians(a * 72)
                disque(
                    x + 1.1 * math.cos(ang),
                    y + 0.55 * math.sin(ang),
                    0.8,
                    0.55,
                    "#FFFFFF",
                )
            disque(x, y, 0.5, 0.35, "#F2C14E")

        # 1.10 -- Drapeau ------------------------------------------------------
        encadrer(3, 3, 23, 11.5, sri_lanka)
    finally:
        painter.restore()
