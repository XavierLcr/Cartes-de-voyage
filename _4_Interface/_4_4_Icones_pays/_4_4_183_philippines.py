################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.183 – Philippines                                                        #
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


def draw_philippines_icon(painter: QPainter, centre: QPointF, taille: float):
    """Lagune de Palawan : falaises calcaires, eau turquoise, bangka (100 x 100)."""

    hasard = random.Random(4608)  # feuillage identique à chaque affichage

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
        pen = QPen(QColor(couleur), epaisseur)
        pen.setCapStyle(Qt.PenCapStyle.RoundCap)
        painter.setPen(pen)
        painter.drawLine(QPointF(x1, y1), QPointF(x2, y2))
        painter.setPen(Qt.PenStyle.NoPen)

    def courbe(depart, controle, arrivee, couleur, epaisseur):
        path = QPainterPath(QPointF(*depart))
        path.quadTo(*controle, *arrivee)
        pen = QPen(QColor(couleur), epaisseur)
        pen.setCapStyle(Qt.PenCapStyle.RoundCap)
        painter.strokePath(path, pen)

    def disque(x, y, rx, ry, couleur):
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(couleur if isinstance(couleur, QColor) else QColor(couleur))
        painter.drawEllipse(QPointF(x, y), rx, ry)

    def jungle(path, couleurs, nombre, rayon):
        """Couvre une forme de petites cimes d'arbres."""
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

    def falaise(contour, haut, bas, bord_clair, cote):
        """Falaise calcaire : roche striée et couronne de jungle.

        cote = 1 : éclairée à droite (falaise de gauche) ; -1 : à gauche.
        """
        roche = forme(*contour)
        remplir(
            roche,
            (
                degrade_x(bord_clair[0], bord_clair[1], "#6E7468", "#A59F8A", "#D6C9A8")
                if cote == 1
                else degrade_x(
                    bord_clair[0], bord_clair[1], "#D6C9A8", "#9C9684", "#5F6659"
                )
            ),
        )
        painter.save()
        painter.setClipPath(roche, Qt.ClipOperation.IntersectClip)
        # Coulées sombres verticales typiques du karst
        for _ in range(16):
            x = hasard.uniform(bord_clair[0], bord_clair[1])
            y0 = hasard.uniform(haut + 5, haut + 22)
            longueur = hasard.uniform(10, 30)
            courbe(
                (x, y0),
                (x + hasard.uniform(-2, 2), y0 + longueur / 2),
                (x + hasard.uniform(-1.5, 1.5), y0 + longueur),
                QColor(50, 58, 50, 120),
                hasard.uniform(0.6, 1.6),
            )
        # Ombre portée au pied de la falaise (surplomb)
        painter.fillRect(
            QRectF(0, bas - 10, 100, 11),
            degrade(bas - 10, bas, QColor(30, 55, 50, 0), QColor(30, 55, 50, 170)),
        )
        painter.restore()

    def vegetation_haut(path, nombre, rayon):
        remplir(path, "#2F5A3D")
        jungle(path, ("#3A6A44", "#6DA05A"), nombre, rayon)

    def palmier(x0, y0, x1, y1, s):
        """Palmier penché : tronc courbe puis palmes retombantes."""
        tronc = forme(
            (x0 - 1.7 * s, y0),
            (x0 + 3, (y0 + y1) / 2, x1 - 0.9, y1),
            (x1 + 0.9, y1),
            (x0 + 5, (y0 + y1) / 2, x0 + 1.7 * s, y0),
        )
        remplir(tronc, degrade_x(x0 - 2, x1 + 6, "#8A6B4A", "#5A4332"))
        for k in range(1, 8):
            t = k / 8
            xt = (1 - t) ** 2 * x0 + 2 * (1 - t) * t * (x0 + 4) + t * t * x1
            yt = (1 - t) ** 2 * y0 + 2 * (1 - t) * t * ((y0 + y1) / 2) + t * t * y1
            trait(xt - 1.4 * s, yt, xt + 1.4 * s, yt - 0.5, "#4A3728", 0.35)
        # Palmes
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
            palme = forme(
                (x1, y1),
                (milieu[0] + nx * w, milieu[1] + ny * w, fin[0], fin[1]),
                (milieu[0] - nx * w, milieu[1] - ny * w, x1, y1),
            )
            remplir(palme, couleur)
            trait(
                x1,
                y1,
                fin[0] * 0.55 + x1 * 0.45,
                milieu[1] * 0.8 + y1 * 0.2,
                "#1F5A2B",
                0.3,
            )
        disque(x1 - 0.5, y1 + 1.2, 1.1, 1.1, "#6B4A2C")
        disque(x1 + 1.3, y1 + 1.6, 1.0, 1.0, "#5C3F25")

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

    def aplat(couleur, *points):
        p = QPainterPath(QPointF(*points[0]))
        for point in points[1:]:
            p.lineTo(*point)
        p.closeSubpath()
        painter.fillPath(p, QColor(couleur))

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

    def philippines(l, h):
        """Soleil aux huit faisceaux et trois étoiles."""
        soleil = (
            "31.1,28.9 32.3,30.2 31.6,39.9 32.5,39.8 33.6,31.3 34.5,32.4 33,40.2 "
            "36.6,41.6 40.9,35.2 42.4,35 37.2,41.9 37.7,42.5 44.2,35.1 45.9,35.1 "
            "45.9,36.9 38.5,43.4 39.1,43.9 46,38.5 46,39.9 39.4,44.4 40.8,48 "
            "48.7,46.5 49.7,47.4 41.2,48.5 40.9,49.2 50.9,48.8 52.1,49.9 50.9,51.2 "
            "40.9,50.7 41.3,51.4 49.7,52.5 48.7,53.4 40.8,52 39.4,55.5 45.9,59.9 "
            "46,61.4 39.1,56 38.5,56.6 45.9,63 45.9,64.8 44.2,64.8 37.7,57.4 37.2,58 "
            "42.4,64.8 41,64.8 36.6,58.2 33,59.7 34.5,67.5 33.6,68.6 32.5,60.1 "
            "31.7,59.8 32.3,69.7 31.1,71 29.8,69.8 30.4,59.8 29.7,59.9 28.6,68.6 "
            "27.7,67.3 29.1,59.7 25.5,58.3 21.1,64.8 19.7,64.9 25,58 24.5,57.4 "
            "18,64.8 16.2,64.8 16.2,63.1 23.6,56.6 23,56.1 16.2,61.3 16.3,59.8 "
            "22.8,55.5 21.2,51.9 13.4,53.4 12.5,52.5 21.2,51.3 21.2,50.6 11.2,51.2 "
            "10.1,50 11.2,48.8 21.2,49.3 21.2,48.6 12.5,47.4 13.4,46.5 21.2,48 "
            "22.8,44.5 16.3,40.1 16.2,38.6 23,43.8 23.6,43.4 16.2,36.9 16.2,35.1 "
            "18,35.1 24.5,42.5 25,42 19.7,35.1 21.1,35.1 25.5,41.7 29.1,40.2 "
            "27.7,32.7 28.6,31.3 29.7,40 30.4,40.1 29.8,30.2 / 72.7,44.8 72.7,48.6 "
            "76.3,49.9 72.7,51.3 72.7,55.1 70.3,52 66.6,53.1 68.8,50 66.6,46.8 "
            "70.3,47.9 / 5.1,8.8 7.9,11.2 11.3,9.5 9.8,13 12.7,15.6 8.8,15.3 "
            "7.2,18.8 6.2,15 2.5,14.5 5.8,12.5 / 7.2,81.1 8.8,84.6 12.7,84.3 9.8,87 "
            "11.3,90.5 7.9,88.7 5.1,91.2 5.8,87.4 2.5,85.4 6.2,84.9"
        )
        bandeau(0, 0, l, h / 2, "#0038A8")
        bandeau(0, h / 2, l, h / 2, "#CE1126")
        aplat("#FFFFFF", (0, 0), (0.866 * h, h / 2), (0, h))
        releve("#FCD116", soleil, h / 100)

    painter.save()

    try:

        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        horizon = 52

        # 1.1 -- Ciel de fin de journée ----------------------------------------
        painter.fillRect(
            QRectF(0, 0, 100, 100), degrade(0, horizon, "#4F9BD6", "#BFE0EA", "#FCE2B0")
        )

        # Soleil : halo et huit rayons discrets (clin d'œil au drapeau)
        halo = QRadialGradient(54, 44, 26)
        halo.setColorAt(0, QColor(255, 244, 200, 235))
        halo.setColorAt(0.35, QColor(255, 226, 150, 130))
        halo.setColorAt(1, QColor(255, 226, 150, 0))
        painter.setBrush(halo)
        painter.drawEllipse(QPointF(54, 44), 26, 26)
        for k in range(8):
            a = math.radians(k * 45 + 22.5)
            remplir(
                forme(
                    (54, 44),
                    (54 + 27 * math.cos(a - 0.07), 44 + 27 * math.sin(a - 0.07)),
                    (54 + 27 * math.cos(a + 0.07), 44 + 27 * math.sin(a + 0.07)),
                ),
                QColor(255, 236, 170, 55),
            )
        disque(54, 44, 4.6, 4.6, "#FFF6D2")

        # 1.2 -- Mer et îles lointaines ----------------------------------------
        remplir(
            forme((0, horizon), (100, horizon), (100, 100), (0, 100)),
            degrade(horizon, 100, "#8EDCE0", "#2FB2BD", "#38C4BC", "#7CE0CC"),
        )
        remplir(
            forme((0, horizon), (8, 47), (13, 49), (20, 46), (26, horizon)), "#98B4C4"
        )
        remplir(
            forme((72, horizon), (78, 49), (84, 44), (90, 47), (96, horizon)), "#98B4C4"
        )
        remplir(
            forme(
                (36, horizon + 0.5),
                (40, 45),
                (44, 42),
                (48, 46),
                (52, 50),
                (62, 48),
                (66, horizon + 0.5),
            ),
            "#7FA2B4",
        )

        # Reflet du soleil sur l'eau
        for k, (largeur, y) in enumerate(
            ((10, 54), (7, 57), (13, 61), (9, 66), (15, 72), (11, 79))
        ):
            trait(
                54 - largeur / 2,
                y,
                54 + largeur / 2,
                y,
                QColor(255, 248, 215, 150 - k * 12).name(QColor.NameFormat.HexArgb),
                0.7 + k * 0.1,
            )

        # 1.3 -- Karst lointain au centre --------------------------------------
        karst_loin = forme(
            (44, 60),
            (45, 49),
            (47, 40),
            (50, 37),
            (52, 41),
            (54, 38),
            (57, 46),
            (59, 60),
        )
        remplir(karst_loin, degrade(37, 60, "#8CA89A", "#B6C8BC"))
        remplir(forme((47, 40), (50, 37), (52, 41), (50, 44)), "#5F8A5E")
        remplir(forme((52, 41), (54, 38), (56.5, 44), (54, 46)), "#5F8A5E")

        # 1.4 -- Reflets des falaises, qui s'estompent -------------------------
        contour_g = (
            (0, 5),
            (7, 7),
            (11, 3),
            (17, 9),
            (22, 6),
            (28, 12),
            (31, 11),
            (35, 18),
            (33, 28),
            (36, 36),
            (33, 47),
            (35, 55),
            (32, 62),
            (26, 59),
            (17, 63),
            (0, 65),
        )
        contour_d = (
            (100, 11),
            (94, 8),
            (88, 13),
            (82, 11),
            (76, 18),
            (72, 24),
            (70, 32),
            (72, 41),
            (68, 50),
            (70, 58),
            (74, 63),
            (82, 60),
            (92, 64),
            (100, 65),
        )

        def reflet_miroir(contour, base, couleur):
            pts = [(x, base + (base - y) * 0.5) for x, y in contour]
            path = forme(pts[0], *pts[1:])
            g = QLinearGradient(0, base, 0, base + (base - 5) * 0.5)
            g.setColorAt(0, QColor(couleur[0], couleur[1], couleur[2], 165))
            g.setColorAt(1, QColor(couleur[0], couleur[1], couleur[2], 0))
            painter.save()
            painter.setClipRect(QRectF(0, base, 100, 100 - base))
            painter.fillPath(path, g)
            # Ondulations : fines bandes d'eau claire qui découpent le reflet
            for yy in range(int(base) + 2, int(base) + 26, 2):
                x0 = hasard.uniform(-5, 70)
                trait(
                    x0,
                    yy,
                    x0 + hasard.uniform(15, 40),
                    yy,
                    QColor(120, 215, 210, 120).name(QColor.NameFormat.HexArgb),
                    0.55,
                )
            painter.restore()

        reflet_miroir(contour_g, 63, (28, 70, 66))
        reflet_miroir(contour_d, 63, (28, 70, 66))

        # 1.5 -- Falaise de gauche ---------------------------------------------
        falaise(contour_g, 3, 63, (0, 36), 1)
        vegetation_haut(
            forme(
                (0, 3),
                (7, 5),
                (11, 1.5),
                (17, 7),
                (22, 4),
                (28, 10),
                (31, 9),
                (35, 17),
                (31, 19),
                (30, 13),
                (24, 16),
                (20, 13),
                (14, 16),
                (9, 12),
                (4, 14),
                (0, 12),
            ),
            55,
            2.2,
        )

        # 1.6 -- Falaise de droite ---------------------------------------------
        falaise(contour_d, 8, 64, (68, 100), -1)
        vegetation_haut(
            forme(
                (100, 9),
                (94, 6),
                (88, 11),
                (82, 9),
                (76, 16),
                (72, 22),
                (73, 28),
                (78, 22),
                (82, 19),
                (88, 21),
                (94, 17),
                (100, 20),
            ),
            50,
            2.2,
        )

        # Voile de brume sur la base des falaises
        brume = QLinearGradient(0, 58, 0, 66)
        brume.setColorAt(0, QColor(220, 245, 240, 0))
        brume.setColorAt(1, QColor(220, 245, 240, 90))
        painter.fillRect(QRectF(0, 58, 100, 8), brume)

        # 1.7 -- Plage au premier plan à gauche, et eau peu profonde -----------
        remplir(
            forme((0, 83), (13, 82), (27, 87), (39, 100), (0, 100)),
            QColor(170, 236, 220, 190),
        )
        remplir(
            forme((0, 87), (12, 86), (25, 91), (34, 100), (0, 100)),
            degrade(86, 100, "#EFE2BE", "#D8C493"),
        )
        courbe((0, 87), (13, 85), (26, 91), QColor(255, 255, 255, 200), 0.8)

        # 1.8 -- Bangka : coque, balancier et flotteurs ------------------------
        # Ombre et ondes autour du bateau
        painter.setBrush(QColor(20, 90, 98, 90))
        painter.drawEllipse(QPointF(52, 86.5), 27, 2.6)
        for rx, ry, y in ((31, 3.4, 87), (35, 4.4, 88.4)):
            painter.setPen(QPen(QColor(255, 255, 255, 110), 0.4))
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.drawEllipse(QPointF(52, y), rx, ry)
        painter.setPen(Qt.PenStyle.NoPen)

        # Flotteur arrière
        remplir(forme((36, 72.8), (52, 71.6, 72, 73), (52, 74.4, 36, 72.8)), "#B79A6C")
        trait(46, 79, 48.5, 73.4, "#7B5E3B", 0.9)
        trait(63, 80, 65, 73.6, "#7B5E3B", 0.9)

        # Coque
        coque = forme(
            (29, 77.6),
            (51, 80.6),
            (71, 79.6),
            (76, 71.5),
            (76.4, 74.5),
            (73.3, 79.4),
            (72, 83),
            (64, 86.6),
            (44, 86.8),
            (34, 85.4),
            (29, 81.6),
        )
        remplir(coque, QColor("#D8483A"))
        painter.save()
        painter.setClipPath(coque, Qt.ClipOperation.IntersectClip)
        painter.fillRect(QRectF(25, 82.2, 55, 6), QColor("#2B62AE"))
        painter.fillRect(QRectF(25, 81.5, 55, 0.9), QColor("#F8F1DE"))
        painter.fillRect(QRectF(25, 77.4, 55, 1.2), QColor("#F4C84A"))
        painter.fillRect(QRectF(25, 85.8, 55, 2.2), QColor(10, 40, 70, 150))
        painter.restore()
        trait(73.5, 79, 76.2, 72.4, "#F4C84A", 0.9)  # étrave
        disque(76.1, 71.6, 0.9, 0.9, "#F8F1DE")
        remplir(
            forme(
                (28.6, 77.6),
                (51, 80.2),
                (71.5, 79.2),
                (71.5, 78.2),
                (51, 79.2),
                (28.6, 76.8),
            ),
            "#7A3B2C",
        )  # plat-bord

        # Bras de balancier vers le spectateur et flotteur avant
        trait(46, 83.3, 38, 93, "#8B6B43", 1.0)
        trait(62.5, 84.3, 56, 94, "#8B6B43", 1.0)
        remplir(
            forme((22, 93.2), (44, 91.4, 66, 94.2), (44, 96.8, 22, 93.2)),
            degrade(91, 97, "#E8D2A1", "#AD8D5A"),
        )
        trait(24, 93.4, 64, 94.4, "#80623C", 0.35)
        for x in (36.5, 54.5):
            trait(x, 92.6, x + 0.6, 95, "#6E5232", 0.5)  # ligatures

        # Auvent : toile bleue et jaune sur deux mâts
        trait(42, 79.8, 42.2, 66.4, "#7B5E3B", 0.8)
        trait(60, 80, 60.2, 66.6, "#7B5E3B", 0.8)
        remplir(forme((37, 68.6), (64, 66.2), (67, 69.4), (39, 72.4)), "#2E83C4")
        remplir(forme((37, 68.6), (50, 67.4), (53, 70.6), (39, 72.4)), "#4CA0DC")
        remplir(forme((52, 67.2), (58, 66.7), (61, 69.9), (55, 70.4)), "#F4C84A")
        remplir(
            forme((39, 72.4), (67, 69.4), (67, 70.6), (39, 73.6)),
            QColor(20, 70, 110, 190),
        )

        # Drapeau des Philippines à l'arrière
        trait(30.8, 78, 30.8, 62.8, "#7B5E3B", 0.7)
        remplir(
            forme((31.2, 63.4), (37.8, 62.8, 38.4, 64.4), (38.4, 66), (31.2, 66)),
            "#2D55A7",
        )
        remplir(
            forme((31.2, 66), (38.4, 66), (38.2, 67.7), (37.6, 68.2), (31.2, 68.4)),
            "#D43A3A",
        )
        remplir(forme((31.2, 63.4), (34.8, 66.1), (31.2, 68.4)), "#FFFFFF")
        disque(32.3, 66, 0.6, 0.6, "#F4C84A")

        # 1.9 -- Palmier du premier plan ---------------------------------------
        palmier(5, 100, 15, 60, 1.1)

        # 1.10 -- Rochers et buissons à droite ---------------------------------
        rocher = forme((82, 100), (84, 92), (89, 88), (95, 90), (100, 89), (100, 100))
        remplir(rocher, degrade(88, 100, "#8E8A78", "#4C5249"))
        remplir(forme((84, 92), (89, 88), (95, 90), (92, 94), (86, 95)), "#B3AC93")
        buisson = forme((78, 100), (80, 94), (87, 91), (96, 91), (100, 93), (100, 100))
        remplir(buisson, "#2F5A3D")
        jungle(buisson, ("#356A44", "#6DAE5B"), 30, 2.6)
        for x, y in ((91, 91), (95, 93), (86, 94)):
            disque(x, y, 0.9, 0.8, "#F8F1DE")
            disque(x, y, 0.4, 0.35, "#F4C84A")

        # 1.11 -- Oiseaux et éclats sur l'eau ----------------------------------
        for x, y, e in ((24, 24, 1.3), (30, 20, 1.0), (79, 30, 1.1)):
            courbe((x - 2.4 * e, y), (x - 1.2 * e, y - 1.5 * e), (x, y), "#46525C", 0.5)
            courbe((x, y), (x + 1.2 * e, y - 1.5 * e), (x + 2.4 * e, y), "#46525C", 0.5)
        for x, y in ((18, 70), (40, 66), (86, 80), (66, 60), (12, 91)):
            trait(x - 0.8, y, x + 0.8, y, "#FFFFFF", 0.4)
            trait(x, y - 0.8, x, y + 0.8, "#FFFFFF", 0.4)

        # 1.12 -- Drapeau ------------------------------------------------------
        encadrer(3, 3, 23, 11.5, philippines)
    finally:
        painter.restore()
