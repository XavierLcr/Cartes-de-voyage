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

    painter.save()

    try:

        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        base = 66  # pied du rocher

        # 1.1 -- Ciel tropical, soleil voilé et nuages
        painter.fillRect(
            QRectF(0, 0, 100, 100), degrade(0, 62, "#4E9FDA", "#9FD0EA", "#FBE5BE")
        )
        halo = QRadialGradient(14, 14, 24)
        halo.setColorAt(0, QColor(255, 248, 215, 230))
        halo.setColorAt(1, QColor(255, 235, 170, 0))
        painter.setBrush(halo)
        painter.drawEllipse(QPointF(14, 14), 24, 24)
        disque(14, 14, 4.2, 4.2, "#FFF8DA")
        nuage(60, 12, 1.1)
        nuage(82, 26, 0.8)
        nuage(4, 38, 0.8)
        for x, y, e in ((84, 12, 1.0), (89, 9, 0.8), (79, 8, 0.7)):
            courbe((x - 2 * e, y), (x - 1 * e, y - 1.3 * e), (x, y), "#3E4A52", 0.45)
            courbe((x, y), (x + 1 * e, y - 1.3 * e), (x + 2 * e, y), "#3E4A52", 0.45)

        # 1.2 -- Collines lointaines dans la brume
        remplir(forme((0, 62), (0, 50), (12, 44, 24, 52), (30, 62)), "#8FB3B0")
        remplir(forme((70, 62), (78, 50), (90, 42, 100, 48), (100, 62)), "#8FB3B0")

        # 1.3 -- Le rocher : falaise verticale, couronnée d'un plateau boisé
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

        # 1.4 -- Escalier en zigzag qui monte vers le sommet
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

        # 1.5 -- Éboulis et pied boisé du rocher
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

        # 1.7 -- Canopée lointaine derrière les jardins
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

        # 1.6 -- Pattes de lion et escalier monumental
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

        # 1.8 -- Jardins d'eau : bassins symétriques et chaussée centrale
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

        # 1.9 -- Cocotiers du premier plan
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

    finally:
        painter.restore()
