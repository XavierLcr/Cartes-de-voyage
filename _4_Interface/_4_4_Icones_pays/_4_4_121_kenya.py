################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.121 – Kenya                                                              #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------

import math
import random

from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import (
    QBrush,
    QColor,
    QLinearGradient,
    QPainter,
    QPainterPath,
    QPen,
    QRadialGradient,
    QTransform,
)

# 1 -- Fonction de création du dessin ------------------------------------------


def draw_kenya_icon(
    painter: QPainter,
    centre: QPointF,
    taille: float,
    avec_drapeau: bool = True,
):
    """
    Dessine le Kenya dans une zone locale de 100 x 100.

    Mont Kenya et ses glaciers, lac aux flamants roses, acacias parasols,
    girafe Masaï, éléphants, zèbres, lion sur son rocher, rollier à longs
    brins, montgolfière et drapeau (optionnel).
    La densité des détails suit la taille demandée.
    """

    detail = taille >= 96  # détails moyens
    fin = taille >= 220  # détails très fins

    # 1.1 -- Outils ------------------------------------------------------------

    def poly(*points):
        path = QPainterPath(QPointF(*points[0]))
        for p in points[1:]:
            path.lineTo(*p)
        path.closeSubpath()
        return path

    def rect(x, y, l, h, r=0):
        path = QPainterPath()
        path.addRoundedRect(QRectF(x, y, l, h), r, r)
        return path

    def courbe(depart, *segments, ferme=True):
        path = QPainterPath(QPointF(*depart))
        for s in segments:
            path.cubicTo(*s)
        if ferme:
            path.closeSubpath()
        return path

    def arc(x1, y1, cx, cy, x2, y2):
        path = QPainterPath(QPointF(x1, y1))
        path.quadTo(QPointF(cx, cy), QPointF(x2, y2))
        return path

    def rgba(c, a=255):
        q = QColor(c)
        q.setAlpha(a)
        return q

    def degrade(y1, y2, *couleurs):
        g = QLinearGradient(0, y1, 0, y2)
        for i, c in enumerate(couleurs):
            g.setColorAt(i / (len(couleurs) - 1), QColor(c))
        return g

    def remplir(path, couleur):
        if isinstance(couleur, str):
            couleur = QColor(couleur)
        painter.fillPath(path, QBrush(couleur))

    def trait(path, couleur, epaisseur):
        pen = QPen(QColor(couleur), epaisseur)
        pen.setCapStyle(Qt.PenCapStyle.RoundCap)
        pen.setJoinStyle(Qt.PenJoinStyle.RoundJoin)
        painter.strokePath(path, pen)

    def ligne(x1, y1, x2, y2, couleur, epaisseur):
        path = QPainterPath(QPointF(x1, y1))
        path.lineTo(x2, y2)
        trait(path, couleur, epaisseur)

    def ovale(x, y, rx, ry, couleur, angle=0):
        path = QPainterPath()
        path.addEllipse(QPointF(0, 0), rx, ry)
        t = QTransform()
        t.translate(x, y)
        t.rotate(angle)
        remplir(t.map(path), couleur)

    def disque(x, y, r, couleur):
        ovale(x, y, r, r, couleur)

    # 1.2 -- Ciel de fin d'après-midi ------------------------------------------

    def ciel():
        remplir(
            rect(0, 0, 100, 66),
            degrade(0, 60, "#2B5C9E", "#6A9CC8", "#C9C9C4", "#FFD08A", "#FF9E55"),
        )
        halo = QRadialGradient(QPointF(19, 43), 28)
        halo.setColorAt(0, rgba("#FFF0A8", 230))
        halo.setColorAt(1, rgba("#FFB050", 0))
        disque(19, 43, 28, halo)
        disque(19, 43, 6.2, degrade(37, 49, "#FFFBE0", "#FFC240"))
        # Bancs de nuages étirés, ourlés de lumière
        for x, y, l, h in (
            (60, 27, 26, 1.5),
            (70, 29, 20, 1.1),
            (33, 33, 18, 1.0),
            (4, 31, 22, 1.2),
            (86, 8, 24, 1.4),
            (48, 7, 18, 0.9),
        ):
            ovale(x, y + h * 0.45, l * 0.45, h * 0.8, rgba("#FFC27A", 150))
            ovale(x, y, l * 0.5, h, rgba("#FFF3E4", 200))
            ovale(x - l * 0.12, y - h * 0.7, l * 0.25, h * 0.9, rgba("#FFF3E4", 200))

    # 1.3 -- Mont Kenya --------------------------------------------------------

    def mont_kenya():
        massif = poly(
            (0, 62),
            (12, 57),
            (24, 51),
            (34, 45),
            (40, 39),
            (43, 33),
            (44.5, 35),
            (47.5, 26.5),
            (49.3, 30),
            (50.6, 27.5),
            (53, 33),
            (55, 31.5),
            (58, 39),
            (64, 43),
            (74, 50),
            (88, 56),
            (100, 59),
            (100, 66),
            (0, 66),
        )
        remplir(massif, degrade(26, 62, "#4C4A73", "#6B6592", "#9A7F94", "#C7987F"))
        painter.save()
        painter.setClipPath(massif, Qt.ClipOperation.IntersectClip)
        # Versants à l'ombre
        for face in (
            ((47.5, 26.5), (49.3, 30), (52, 45), (60, 62), (50, 45)),
            ((55, 31.5), (58, 39), (74, 62), (58, 48)),
            ((43, 33), (44.5, 35), (43, 45), (36, 60), (41, 40)),
        ):
            remplir(poly(*face), rgba("#2E2C55", 120))
        # Arêtes
        for x1, y1, x2, y2 in (
            (47.5, 26.5, 38, 52),
            (50.6, 27.5, 56, 50),
            (43, 33, 28, 56),
            (55, 31.5, 70, 56),
        ):
            trait(
                arc(x1, y1, (x1 + x2) / 2 - 2, (y1 + y2) / 2, x2, y2),
                rgba("#F2C9B0", 90),
                0.4,
            )
        # Glaciers et névés
        for pts in (
            (
                (47.5, 26.5),
                (49.3, 30),
                (48.8, 34),
                (47.8, 32),
                (46.8, 37),
                (46.2, 33),
                (45, 35.5),
            ),
            (
                (50.6, 27.5),
                (53, 33),
                (52.2, 37),
                (51.4, 34),
                (50.6, 38.5),
                (50, 33),
                (49.3, 30),
            ),
            ((55, 31.5), (57.3, 37), (55.6, 36), (55.4, 40), (54, 35), (53, 33)),
            ((43, 33), (44.5, 35), (43.6, 38), (42.8, 36.5), (41.5, 40), (41.4, 36.5)),
        ):
            remplir(poly(*pts), "#FFF6F0")
        alea = random.Random(3)
        if detail:
            for _ in range(120 if fin else 40):
                x, y = alea.uniform(20, 80), alea.uniform(32, 58)
                ligne(
                    x,
                    y,
                    x + alea.uniform(-0.8, 0.8),
                    y + alea.uniform(1, 3),
                    rgba("#2E2C55", 80),
                    0.2,
                )
        painter.restore()
        # Brume au pied de la montagne
        for x, y, rx in ((14, 56, 17), (38, 55, 13), (66, 54.5, 16), (90, 58, 15)):
            ovale(x, y, rx, 1.3, rgba("#FFE6D2", 120))
            ovale(x + 4, y - 0.9, rx * 0.5, 1.0, rgba("#FFF2E6", 110))

    # 1.4 -- Plaine et lac aux flamants ----------------------------------------

    def plaine():
        forets = courbe(
            (0, 60),
            (15, 56, 30, 61, 50, 59),
            (70, 57, 85, 61, 100, 57.5),
            (100, 66, 100, 70, 100, 70),
            (60, 70, 30, 70, 0, 70),
        )
        remplir(forets, degrade(56, 68, "#5F6B52", "#7C7A45"))
        sol = courbe(
            (0, 62),
            (30, 60, 70, 63, 100, 61),
            (100, 80, 100, 90, 100, 100),
            (70, 100, 30, 100, 0, 100),
        )
        remplir(sol, degrade(61, 100, "#D9B45E", "#C79A3C", "#9C7C2C", "#6E5A22"))
        alea = random.Random(17)
        if detail:
            for _ in range(1100 if fin else 320):
                x, y = alea.uniform(0, 100), alea.uniform(63, 100)
                h = 0.4 + (y - 62) * 0.075
                trait(
                    arc(x, y, x, y - h * 0.6, x + alea.uniform(-1, 1), y - h),
                    alea.choice(("#F2D27A", "#A8842E", "#7E6A24", "#E3BC58")),
                    0.18,
                )
        for x, y, e in (
            (36, 62.5, 0.55),
            (60, 63, 0.7),
            (4, 62, 0.45),
            (68, 61.5, 0.4),
        ):
            petit_acacia(x, y, e)

    def petit_acacia(x, y, e):
        for dx in (-2.2, 2.4):
            trait(arc(x, y, x, y - 3 * e, x + dx * e, y - 5.2 * e), "#4A3524", 0.7 * e)
        for dx, dy, rx in ((-3, -5.6, 4.2), (2.8, -5.9, 4.6), (0, -6.8, 4.0)):
            ovale(x + dx * e, y + dy * e, rx * e, 1.3 * e, "#3E5A2A")
            ovale(x + dx * e, y + (dy - 0.5) * e, rx * e * 0.75, 0.6 * e, "#6E8A38")

    def lac():
        eau = courbe(
            (-1, 66),
            (8, 63.5, 30, 63, 42, 66),
            (44, 69, 30, 72, 20, 71.5),
            (10, 72, 2, 71, -1, 70),
        )
        trait(eau, "#F3DCA0", 1.0)
        remplir(eau, degrade(63, 72, "#FFD2A0", "#8CC3D0", "#4A8FB0"))
        for x, y, l in ((5, 68.5, 6), (20, 70, 9), (31, 66.5, 5), (13, 65.3, 4)):
            ligne(x, y, x + l, y, rgba("#FFFFFF", 150), 0.25)
        alea = random.Random(8)
        oiseaux = [(alea.uniform(3, 39), alea.uniform(65, 70)) for _ in range(26)]
        for x, y in sorted(oiseaux, key=lambda p: p[1]):
            flamant(
                x, y, 0.55 + (y - 65) * 0.05, alea.choice((-1, 1)), alea.random() < 0.3
            )

    def flamant(x, y, e, sens, penche):
        painter.save()
        painter.translate(x, y)
        painter.scale(e * sens, e)
        ovale(0, 1.0, 1.8, 0.3, rgba("#E0527A", 80))
        ligne(-0.2, -2.0, -0.4, 0.8, "#D8567C", 0.22)
        ligne(0.5, -2.0, 0.6, 0.8, "#D8567C", 0.22)
        ovale(0, -2.6, 1.6, 0.95, "#FF8FAB", -8)
        ovale(-0.3, -2.8, 1.1, 0.55, "#FFB3C6", -8)
        remplir(poly((-1.3, -2.8), (-2.5, -2.2), (-1.2, -2.0)), "#3A2430")
        if penche:
            trait(
                courbe((1.1, -2.9), (2.8, -3.4, 2.8, -1.4, 2.5, -0.4), ferme=False),
                "#FF8FAB",
                0.45,
            )
            ligne(2.5, -0.4, 2.1, 0.4, "#2B1A20", 0.38)
        else:
            trait(
                courbe((1.1, -2.9), (3.0, -3.5, 0.6, -4.6, 1.8, -5.6), ferme=False),
                "#FF8FAB",
                0.45,
            )
            disque(1.95, -5.7, 0.48, "#FF8FAB")
            trait(arc(2.3, -5.7, 3.0, -5.6, 2.9, -4.8), "#2B1A20", 0.36)
        painter.restore()

    # 1.5 -- Acacia parasol ----------------------------------------------------

    def grappe(x, y, rx, ry, graine):
        """Plateau de feuillage : dessous plat et sombre, dessus clair."""
        alea = random.Random(graine)
        forme = courbe(
            (x - rx, y),
            (x - rx * 0.9, y - ry * 1.5, x - rx * 0.3, y - ry * 1.9, x, y - ry * 1.7),
            (x + rx * 0.4, y - ry * 2.0, x + rx * 0.9, y - ry * 1.3, x + rx, y),
            (x + rx * 0.5, y + ry * 0.5, x - rx * 0.5, y + ry * 0.45, x - rx, y),
        )
        remplir(
            forme, degrade(y - ry * 1.7, y + ry * 0.4, "#5F8034", "#3C5A27", "#243A1C")
        )
        if not detail:
            return
        for _ in range(int(rx * (34 if fin else 10))):
            u, v = alea.uniform(-1.08, 1.08), alea.uniform(-1.75, 0.35)
            if u * u + (v + 0.3 if v > 0 else v / 1.75) ** 2 > 1.1:
                continue
            if v < -1.05:
                teinte = alea.choice(("#A9C056", "#8EAA44", "#C9CF6A"))
            elif v < -0.35:
                teinte = alea.choice(("#6F9038", "#587A2C", "#87A23F"))
            else:
                teinte = alea.choice(("#2A441F", "#3A5A26", "#1F3418"))
            ovale(
                x + u * rx,
                y + v * ry,
                alea.uniform(0.3, 0.6),
                0.22,
                teinte,
                alea.uniform(-40, 40),
            )

    def acacia():
        ovale(91, 80.5, 14, 1.6, rgba("#3A2A10", 110))
        bois = "#4E3422"

        def branche(depart, c1, c2, fin_, ep):
            path = courbe(depart, (*c1, *c2, *fin_), ferme=False)
            trait(path, bois, ep)
            trait(path.translated(-ep * 0.22, 0), "#8A6444", ep * 0.22)

        branche((94, 80.5), (92, 74), (95, 66), (92.5, 57), 3.4)
        branche((95, 80.5), (97, 70), (93, 64), (97, 52), 1.8)
        branche((92.5, 58), (90, 50), (84, 46), (76, 38), 1.7)
        branche((92.5, 58), (92, 48), (89, 42), (90, 33), 1.5)
        branche((97, 53), (99, 48), (98, 44), (101, 39), 1.1)
        branche((84.5, 46), (82, 42), (87, 39), (84, 34), 0.8)
        branche((76, 38), (73, 36), (70, 37), (67, 34), 0.8)
        branche((76, 38), (78, 35), (76, 33), (78, 30), 0.7)
        branche((90, 39), (94, 36), (95, 35), (97, 31), 0.6)
        for i, (x, y, rx, ry) in enumerate(
            (
                (84, 31, 10, 2.7),
                (68, 35, 8.5, 2.3),
                (97, 32, 9, 2.6),
                (76, 31, 9, 2.8),
                (91, 35.5, 8, 2.4),
                (99, 40.5, 7, 2.2),
                (81, 37.5, 7.5, 2.1),
            )
        ):
            grappe(x, y, rx, ry, 40 + i)

    # 1.6 -- Girafe Masaï ------------------------------------------------------

    def girafe(x, y, e):
        painter.save()
        painter.translate(x, y)
        painter.scale(e, e)
        ovale(0, 0.5, 28, 3, rgba("#3A2A10", 110))
        robe, fond = "#E9BE74", "#B9874A"

        def patte(hx, hy, gx, px, couleur, taches):
            forme = poly(
                (hx - 4, hy),
                (gx - 1.9, -21),
                (px - 1.4, -3),
                (px + 1.8, -3),
                (gx + 2.1, -21),
                (hx + 4, hy),
            )
            remplir(forme, degrade(hy, 0, couleur, couleur, "#F3E2BC"))
            if taches:
                tacheter(forme, int(hx) + 50, 4.2, -18)
            trait(forme, "#6E4A26", 0.6)
            disque(gx, -21, 2.2, couleur)
            remplir(
                poly((px - 1.9, -3), (px + 2.0, -3), (px + 2.8, 0.4), (px - 2.4, 0.4)),
                "#3A281A",
            )

        def tacheter(forme, graine, pas, y_max=0):
            """Taches irrégulières et dentelées de la girafe Masaï."""
            alea = random.Random(graine)
            zone = forme.boundingRect()
            painter.save()
            painter.setClipPath(forme, Qt.ClipOperation.IntersectClip)
            yy, rang = zone.top(), 0
            while yy < min(zone.bottom(), y_max):
                xx = zone.left() + (rang % 2) * pas / 2
                while xx < zone.right() + pas:
                    cx_ = xx + alea.uniform(-0.8, 0.8)
                    cy_ = yy + alea.uniform(-0.8, 0.8)
                    pts = []
                    for k in range(9):
                        a = k * 2 * math.pi / 9
                        r = pas * alea.uniform(0.32, 0.54) * (0.8 if k % 2 else 1)
                        pts.append((cx_ + math.cos(a) * r, cy_ + math.sin(a) * r))
                    remplir(poly(*pts), alea.choice(("#8A4B1F", "#7A3F18", "#9A5A26")))
                    xx += pas
                yy += pas * 0.9
                rang += 1
            painter.restore()

        # Pattes du côté opposé
        patte(-12, -42, -10, -8, fond, False)
        patte(12, -46, 14, 14, fond, False)
        # Queue
        trait(
            courbe((-22, -49), (-28, -44, -27, -32, -29, -24), ferme=False),
            "#8A5A2E",
            1.6,
        )
        remplir(
            courbe(
                (-29, -25),
                (-33, -20, -31, -13, -29, -14),
                (-27, -16, -27, -22, -29, -25),
            ),
            "#2B1A0E",
        )
        # Pattes proches
        patte(-18, -44, -20, -19, robe, True)
        patte(17, -48, 20, 21, robe, True)
        # Corps et cou d'un seul tenant
        corps = courbe(
            (-23, -48),
            (-19, -59, -1, -57, 11, -64),
            (18, -72, 23, -84, 27, -93),
            (29, -96, 33, -95, 34, -91),
            (32, -82, 28, -68, 26, -58),
            (27, -46, 22, -40, 15, -40),
            (3, -34, -13, -36, -19, -39),
            (-23, -41, -25, -45, -23, -48),
        )
        remplir(corps, robe)
        tacheter(corps, 7, 6.0, -36)
        trait(corps, "#6E4A26", 0.7)
        # Crinière courte
        for i in range(22):
            t = i / 21
            px, py = 11 + 16 * t, -63.5 - 29.5 * t - math.sin(t * math.pi) * 0.5
            ligne(px, py, px - 2.6, py - 1.0, "#5A3416", 0.9)
        # Tête
        for ox, incl in ((29.0, -1.0), (33.0, 1.0)):
            ligne(ox, -97, ox + incl, -103.5, "#C8965A", 1.4)
            disque(ox + incl, -104, 1.25, "#2B1A0E")
        remplir(
            courbe(
                (27, -96), (21, -101, 19, -100, 20, -98), (21, -94, 25, -93, 28, -93)
            ),
            "#D8A866",
        )
        tete = courbe(
            (26, -93),
            (26, -99, 33, -101, 37, -97),
            (41, -94, 46, -92, 46, -88.5),
            (45, -85.5, 40, -86, 36, -86.5),
            (31, -87, 27, -88, 26, -93),
        )
        remplir(tete, robe)
        remplir(
            courbe(
                (39, -92),
                (43, -92, 46.5, -90, 46, -88),
                (45, -85.5, 41, -86, 39, -87),
                (38, -89, 38, -91, 39, -92),
            ),
            "#F6E4C0",
        )
        trait(tete, "#6E4A26", 0.6)
        ovale(33.5, -95, 1.7, 1.4, "#1A0E06")
        disque(34.0, -95.5, 0.5, "#FFFFFF")
        for dx in (-1.4, -0.2, 1.0):
            ligne(33.5 + dx, -96.2, 33.5 + dx - 0.5, -97.8, "#1A0E06", 0.4)
        ovale(43.6, -90.4, 0.9, 0.55, "#4A2A14", 30)
        trait(arc(38.5, -87.4, 42, -86.8, 45.6, -87.8), "#4A2A14", 0.5)
        painter.restore()

    # 1.7 -- Éléphant de savane ------------------------------------------------

    def elephant(x, y, e, sens=1):
        painter.save()
        painter.translate(x, y)
        painter.scale(e * sens, e)
        ovale(0, 0.3, 17, 1.6, rgba("#3A2A10", 120))
        peau, ombre, bord = "#8F8580", "#6A625F", "#463F3D"

        def patte(px, haut, couleur):
            forme = courbe(
                (px - 2.7, haut),
                (px - 2.3, -5, px - 2.1, -3, px - 2.5, 0),
                (px - 1, 0.6, px + 1, 0.6, px + 2.5, 0),
                (px + 2.1, -3, px + 2.5, -5, px + 2.9, haut),
            )
            remplir(forme, couleur)
            trait(forme, bord, 0.25)
            for dx in (-1.4, 0, 1.4):
                ovale(px + dx, -0.2, 0.55, 0.5, "#D9CFC0")
            if detail:
                for yy in (-3.2, -4.4, -5.6):
                    trait(arc(px - 1.8, yy, px, yy + 0.6, px + 1.8, yy), bord, 0.14)

        patte(-6.5, -11, ombre)
        patte(5.5, -11, ombre)
        trait(
            courbe((-13.5, -15), (-17, -13, -15.5, -8, -16.5, -5), ferme=False),
            ombre,
            0.8,
        )
        ovale(-16.6, -4.4, 0.7, 1.3, "#2E2624", 10)
        patte(-10.5, -10, peau)
        patte(2.0, -10, peau)
        corps = courbe(
            (-14, -13),
            (-14, -21, -7, -22.5, -2, -21),
            (2, -20, 5, -21, 8, -22.5),
            (13, -24, 17, -20, 16.5, -15),
            (16, -10, 13, -8.5, 10, -8.5),
            (6, -6, -4, -5.5, -9, -7.5),
            (-13, -8, -14, -10, -14, -13),
        )
        remplir(corps, degrade(-23, -6, "#AAA09A", peau, ombre))
        trait(corps, bord, 0.3)
        # Trompe
        trompe = courbe(
            (13, -20),
            (18, -18, 17.5, -10, 19, -6),
            (20, -3, 22, -3.5, 22.5, -5.5),
            (24, -3, 22, -0.8, 19.5, -1.4),
            (16, -2, 14.5, -8, 11.5, -11),
        )
        remplir(trompe, degrade(-20, -1, "#A39993", peau, peau))
        trait(trompe, bord, 0.3)
        if detail:
            for yy, x1, x2 in (
                (-12, 14, 18),
                (-10, 14.6, 18.1),
                (-8, 15.2, 18.5),
                (-6, 15.9, 19),
                (-4, 17.2, 19.8),
            ):
                trait(arc(x1, yy, (x1 + x2) / 2, yy + 0.8, x2, yy - 0.2), bord, 0.16)
        # Défense
        defense = courbe(
            (12.5, -10.5),
            (14, -6.5, 18, -5.5, 21.5, -8.5),
            (18.5, -7.8, 15.5, -8.8, 14.6, -12),
        )
        remplir(defense, "#FFF6DE")
        trait(defense, "#A89878", 0.2)
        # Grande oreille (en forme d'Afrique)
        oreille = courbe(
            (10, -21.5),
            (4, -25, -2.5, -21, -1.5, -15.5),
            (-0.8, -11, 3, -10, 4, -6.5),
            (6, -7, 9, -9.5, 9.5, -13),
            (11.5, -15, 11.5, -19, 10, -21.5),
        )
        remplir(oreille, degrade(-23, -7, "#A89E99", "#877D79"))
        trait(oreille, bord, 0.35)
        trait(
            courbe((8.5, -20), (3, -21.5, 0.5, -17, 1.2, -14), ferme=False), ombre, 0.3
        )
        disque(13.4, -17.6, 0.6, "#140E0C")
        disque(13.6, -17.8, 0.18, "#FFFFFF")
        trait(arc(12.2, -18.6, 13.4, -19.3, 14.6, -18.5), bord, 0.22)
        painter.restore()

    # 1.8 -- Zèbre -------------------------------------------------------------

    def zebre(x, y, e, sens=1, broute=False):
        painter.save()
        painter.translate(x, y)
        painter.scale(e * sens, e)
        ovale(0, 0.3, 10, 1.1, rgba("#3A2A10", 120))
        blanc, noir = "#F7F3EA", "#1E1A18"

        def patte(hx, px, teinte):
            forme = poly(
                (hx - 1.4, -8),
                (px - 0.55, -4),
                (px - 0.5, -0.8),
                (px + 0.6, -0.8),
                (px + 0.65, -4),
                (hx + 1.4, -8),
            )
            remplir(forme, teinte)
            for i in range(8):
                yy = -7.4 + i * 0.85
                xx = hx + (px - hx) * min(1, (yy + 8) / 4)
                painter.save()
                painter.setClipPath(forme, Qt.ClipOperation.IntersectClip)
                ligne(xx - 2, yy, xx + 2, yy + 0.25, noir, 0.38)
                painter.restore()
            trait(forme, "#5A524C", 0.16)
            remplir(rect(px - 0.7, -0.9, 1.5, 1.1, 0.3), noir)

        patte(-4.4, -3.8, "#CFC9BE")
        patte(3.4, 4.4, "#CFC9BE")
        trait(arc(-6.8, -10.5, -9.2, -9, -8.8, -5.5), blanc, 0.7)
        ovale(-8.8, -4.9, 0.65, 1.5, noir, 8)
        patte(-5.8, -6.4, blanc)
        patte(4.8, 5.0, blanc)
        corps = courbe(
            (-7.2, -9.5),
            (-6.8, -13.4, -2.5, -12, 0, -11.8),
            (2, -11.8, 3.5, -12.8, 5, -12.4),
            (7.6, -11, 7.4, -7.8, 5.2, -6.4),
            (2, -5.2, -2, -5.0, -5, -6.6),
            (-7, -7.2, -7.4, -8.2, -7.2, -9.5),
        )
        remplir(corps, blanc)
        painter.save()
        painter.setClipPath(corps, Qt.ClipOperation.IntersectClip)
        for i in range(8):
            xx = -2.6 + i * 1.3
            trait(arc(xx, -14, xx + 1.3, -9, xx - 0.3, -4.5), noir, 0.55)
        for i in range(4):
            trait(
                arc(
                    -8.5,
                    -11.6 + i * 1.7,
                    -5,
                    -12.6 + i * 1.8,
                    -3.2 + i * 0.2,
                    -7.2 + i * 1.5,
                ),
                noir,
                0.6,
            )
        painter.restore()
        trait(corps, "#5A524C", 0.18)
        # Encolure et tête (dressée ou en train de brouter)
        painter.save()
        if broute:
            painter.translate(5.0, -10.0)
            painter.rotate(95)
            painter.translate(-5.0, 10.0)
        cou = courbe(
            (2.8, -11.6),
            (5, -14, 6, -17.5, 8.4, -18.4),
            (10, -17.5, 10, -16, 9.6, -15),
            (8.6, -12.5, 7.8, -10, 7.0, -8.2),
            (5.5, -8.5, 3.5, -10, 2.8, -11.6),
        )
        remplir(cou, blanc)
        painter.save()
        painter.setClipPath(cou, Qt.ClipOperation.IntersectClip)
        for i in range(8):
            yy = -18 + i * 1.3
            trait(arc(1, yy + 1.6, 6, yy + 0.6, 12, yy + 1.6), noir, 0.52)
        painter.restore()
        for i in range(12):
            t = i / 11
            px, py = 3.2 + 4.8 * t, -12.2 - 6.6 * t
            ligne(px, py, px - 1.2, py - 0.7, noir if i % 2 else blanc, 0.55)
        for dx in (0, 1.0):
            oreille = poly((7.6 + dx, -18.2), (7.4 + dx, -21.0), (9.0 + dx, -18.6))
            remplir(oreille, blanc)
            trait(oreille, noir, 0.3)
        painter.save()
        if broute:
            # La tête pivote sur la nuque pour pointer le museau vers l'herbe
            painter.translate(8.6, -17.0)
            painter.rotate(-60)
            painter.translate(-8.6, 17.0)
        tete = courbe(
            (7.6, -17.4),
            (8.6, -19.6, 10.8, -18.6, 11.6, -16.4),
            (12.4, -14.6, 13.6, -13.2, 13.2, -12.0),
            (12.4, -11, 11.2, -11.4, 10.6, -12.6),
            (9.6, -14, 8, -15, 7.6, -17.4),
        )
        remplir(tete, blanc)
        painter.save()
        painter.setClipPath(tete, Qt.ClipOperation.IntersectClip)
        for i in range(4):
            ligne(
                7.6 + i * 0.95,
                -19.5 + i * 0.9,
                9.6 + i * 0.6,
                -14.2 + i * 0.9,
                noir,
                0.34,
            )
        ovale(12.5, -12.0, 1.35, 1.2, noir, 40)
        painter.restore()
        trait(tete, "#5A524C", 0.16)
        disque(9.9, -16.6, 0.42, noir)
        disque(10.02, -16.75, 0.12, "#FFFFFF")
        painter.restore()
        painter.restore()
        painter.restore()

    # 1.9 -- Lion --------------------------------------------------------------

    def lion(x, y, e):
        painter.save()
        painter.translate(x, y)
        painter.scale(e, e)
        ovale(1, 7, 17, 2.4, rgba("#3A2A10", 120))
        # Rocher (kopje)
        roche = courbe(
            (-15, 7),
            (-14, 1, -9, -1, -3, -0.5),
            (3, -2, 12, -1, 14, 2),
            (17, 4, 16, 7, 15, 7.5),
            (6, 9, -8, 9, -15, 7),
        )
        remplir(roche, degrade(-1, 8, "#C9A98A", "#8A6E5A", "#5E493C"))
        for x1, y1, x2, y2 in ((-10, 1, -7, 7), (6, 0, 9, 7), (-2, 3, 4, 4)):
            ligne(x1, y1, x2, y2, "#5E493C", 0.3)
        pelage, clair, contour = "#D99B45", "#F1CB85", "#7A4C1C"
        # Queue pendante
        trait(courbe((-9, -2), (-14, -2, -13, 5, -10, 6), ferme=False), contour, 1.35)
        trait(courbe((-9, -2), (-14, -2, -13, 5, -10, 6), ferme=False), pelage, 0.9)
        ovale(-9.3, 6.2, 1.5, 0.85, "#4A2A10", 20)
        # Corps allongé et cuisse
        corps = courbe(
            (-10, 0),
            (-11, -6, -5, -8.5, 0, -7.5),
            (5, -7, 9, -6, 9, -2),
            (8, 0.5, 2, 0.8, -3, 0.8),
            (-7, 1, -10, 1.5, -10, 0),
        )
        remplir(corps, degrade(-8, 1, "#E8B05A", pelage, "#B97C30"))
        trait(corps, contour, 0.3)
        trait(
            courbe((-8, -1), (-7.5, -6, -2, -5.5, -2.5, 0), ferme=False), contour, 0.3
        )
        ovale(-2.6, 0.5, 3.0, 1.0, clair)
        # Pattes avant étendues
        for px in (4.6, 10.0):
            patte = rect(px - 1.7, -3.4, 3.4, 4.6, 1.5)
            remplir(patte, pelage)
            trait(patte, contour, 0.28)
            ovale(px, 0.6, 2.0, 1.0, clair)
            for dx in (-0.7, 0.2, 1.1):
                ligne(px + dx, 0.2, px + dx, 1.4, contour, 0.18)
        # Crinière
        mx, my = 6.4, -9.0
        alea = random.Random(5)
        for rayon, teintes, nb in (
            (7.0, ("#6E3A14", "#5A2E10", "#874818"), 64),
            (5.4, ("#A85F22", "#96501C", "#BC7430"), 46),
        ):
            disque(mx, my, rayon * 0.86, teintes[0])
            for i in range(nb):
                a = i * 2 * math.pi / nb + alea.uniform(-0.05, 0.05)
                r = rayon * alea.uniform(0.95, 1.2)
                bas = 1.15 if math.sin(a) > 0.4 else 1.0
                meche = arc(
                    mx + math.cos(a) * rayon * 0.6,
                    my + math.sin(a) * rayon * 0.6,
                    mx + math.cos(a + 0.25) * r * 0.9,
                    my + math.sin(a + 0.25) * r * 0.9 * bas,
                    mx + math.cos(a + 0.12) * r,
                    my + math.sin(a + 0.12) * r * bas,
                )
                trait(meche, alea.choice(teintes), 1.0)
        # Face
        for s in (-1, 1):
            disque(mx + s * 3.6, my - 3.8, 1.5, pelage)
            disque(mx + s * 3.6, my - 3.7, 0.8, "#6E3A14")
        face = courbe(
            (mx - 4, my - 1),
            (mx - 4.4, my - 5.6, mx + 4.4, my - 5.6, mx + 4, my - 1),
            (mx + 3, my + 3, mx + 2, my + 5, mx, my + 5),
            (mx - 2, my + 5, mx - 3, my + 3, mx - 4, my - 1),
        )
        remplir(face, degrade(my - 5, my + 5, "#E8B05A", pelage, clair))
        trait(face, contour, 0.25)
        remplir(
            courbe(
                (mx - 0.9, my - 2),
                (mx - 1.0, my - 0.5, mx - 1.3, my + 0.6, mx - 1.2, my + 1.2),
                (mx - 0.4, my + 1.6, mx + 0.4, my + 1.6, mx + 1.2, my + 1.2),
                (mx + 1.3, my + 0.6, mx + 1.0, my - 0.5, mx + 0.9, my - 2),
            ),
            "#E9B564",
        )
        for s in (-1, 1):
            ovale(mx + s * 1.15, my + 2.6, 1.45, 1.15, "#FBEBCB")
            oeil = mx + s * 2.0
            ovale(oeil, my - 1.4, 0.95, 0.62, "#3A2008", -s * 8)
            disque(oeil, my - 1.4, 0.5, "#E8A020")
            disque(oeil, my - 1.4, 0.26, "#100800")
            disque(oeil + 0.18, my - 1.6, 0.11, "#FFFFFF")
            trait(
                arc(oeil - s * 1.2, my - 2.5, oeil, my - 2.9, oeil + s * 1.1, my - 2.2),
                contour,
                0.3,
            )
            if detail:
                for dx, dy in ((0.6, 2.4), (1.3, 2.3), (0.9, 3.0)):
                    disque(mx + s * dx, my + dy, 0.13, "#7A4C1C")
                for dy in (2.2, 3.0):
                    trait(
                        arc(
                            mx + s * 1.8,
                            my + dy,
                            mx + s * 3.4,
                            my + dy - 0.5,
                            mx + s * 4.8,
                            my + dy + 0.4,
                        ),
                        "#FFF6DE",
                        0.12,
                    )
        remplir(
            courbe(
                (mx - 1.1, my + 1.1),
                (mx - 0.5, my + 0.8, mx + 0.5, my + 0.8, mx + 1.1, my + 1.1),
                (mx + 0.7, my + 1.9, mx + 0.3, my + 2.2, mx, my + 2.3),
                (mx - 0.3, my + 2.2, mx - 0.7, my + 1.9, mx - 1.1, my + 1.1),
            ),
            "#3A1C10",
        )
        ligne(mx, my + 2.2, mx, my + 3.2, "#3A1C10", 0.25)
        for s in (-1, 1):
            trait(
                arc(mx, my + 3.2, mx + s * 0.6, my + 4.0, mx + s * 1.5, my + 3.4),
                "#3A1C10",
                0.25,
            )
        painter.restore()

    # 1.10 -- Rollier à longs brins --------------------------------------------

    def rollier(x, y):
        """Perché sur une souche d'acacia ; (x, y) = dessus du perchoir."""
        souche = courbe(
            (x - 2.6, 101),
            (x - 1.6, y + 8, x - 2.4, y + 4, x - 7, y + 0.6),
            (x - 4, y - 0.4, x + 2, y - 0.2, x + 6, y - 1.6),
            (x + 3, y + 1.6, x + 1.8, y + 5, x + 3.2, 101),
        )
        remplir(souche, degrade(y - 1, 101, "#B8977A", "#8A6A50", "#5A402E"))
        trait(souche, "#3A2718", 0.35)
        for dx, dy1, dy2 in (
            (-0.6, 2.5, 8),
            (0.9, 1.5, 6),
            (1.6, 6, 10),
            (-1.2, 7, 11),
        ):
            trait(
                arc(
                    x + dx, y + dy1, x + dx + 0.7, y + (dy1 + dy2) / 2, x + dx, y + dy2
                ),
                "#3A2718",
                0.25,
            )
        painter.save()
        painter.translate(x, y)
        # Longs brins de la queue
        for dx in (-9.6, -8.0):
            trait(arc(-2.6, -0.6, -5.5, 2.5, dx, 8.5), "#123C7A", 0.28)
        queue = courbe(
            (-1.0, -2.8),
            (-3, -1.5, -5.6, 1.8, -7.0, 4.4),
            (-5.6, 4.0, -4.0, 2.6, 0.2, -1.4),
        )
        remplir(queue, "#2FB6D0")
        trait(queue, "#0E4A68", 0.2)
        # Ventre turquoise, gorge et poitrine lilas
        corps = courbe(
            (1.0, -10.4),
            (4.2, -8.8, 4.8, -4.6, 2.8, -2.2),
            (1.2, -0.4, -1.4, -0.8, -2.2, -2.6),
            (-3.0, -5.6, -1.8, -9.4, 1.0, -10.4),
        )
        remplir(corps, degrade(-10, -1, "#9C6FC4", "#B57FC8", "#48C4DA", "#2FB6D0"))
        trait(corps, "#3A2A5A", 0.22)
        if detail:
            for px, py in ((2.2, -7.6), (2.9, -6.4), (1.9, -5.8), (2.6, -8.6)):
                ligne(px, py, px + 0.2, py + 0.9, "#F4E4FF", 0.16)
        # Aile : dos fauve et rémiges bleu électrique
        aile = courbe(
            (0.2, -8.8),
            (1.8, -6.2, 0.6, -3.2, -2.0, -1.2),
            (-3.6, 0, -5.0, 1.0, -6.4, 2.0),
            (-4.8, -2.4, -4.6, -6.6, -1.8, -8.8),
            (-1.2, -9.4, -0.4, -9.4, 0.2, -8.8),
        )
        remplir(aile, "#B5763C")
        painter.save()
        painter.setClipPath(aile, Qt.ClipOperation.IntersectClip)
        remplir(
            courbe(
                (1.8, -6.6),
                (-0.6, -5.0, -3.0, -2.8, -7, 2.6),
                (-3, 2.0, 0.6, -0.6, 1.8, -6.6),
            ),
            "#1F49C8",
        )
        trait(
            courbe((1.8, -6.6), (-0.6, -5.0, -3.0, -2.8, -6.4, 2.0), ferme=False),
            "#46D0E8",
            0.55,
        )
        for i in range(3):
            trait(
                arc(0.4 - i, -3.4 + i, -2.4 - i, -1.0 + i * 0.7, -6.0, 1.8),
                "#0E2670",
                0.16,
            )
        painter.restore()
        trait(aile, "#4A2C12", 0.2)
        # Tête
        disque(1.6, -11.3, 2.35, "#5C9C4C")
        ovale(2.4, -10.2, 1.5, 1.0, "#C9A0D8")
        trait(arc(0.6, -12.6, 2.4, -13.6, 3.6, -12.2), "#FFFFFF", 0.55)
        trait(arc(0.2, -11.4, 1.8, -12.0, 3.8, -11.3), "#1A1420", 0.55)
        remplir(
            courbe(
                (3.5, -12.0),
                (5.2, -11.8, 6.6, -11.0, 7.0, -9.9),
                (5.8, -10.4, 4.6, -10.3, 3.6, -10.4),
            ),
            "#1E1A1E",
        )
        disque(2.5, -11.6, 0.55, "#6E3A10")
        disque(2.5, -11.6, 0.34, "#050505")
        disque(2.65, -11.75, 0.12, "#FFFFFF")
        for px in (-0.6, 1.4):
            ligne(px, -1.6, px + 0.1, -0.2, "#A8884A", 0.55)
            for dx in (-0.7, 0.2, 0.9):
                trait(arc(px + 0.1, -0.3, px + dx, -0.2, px + dx, 0.8), "#8A6A34", 0.34)
        painter.restore()

    # 1.11 -- Ciel animé -------------------------------------------------------

    def montgolfiere(x, y, e):
        painter.save()
        painter.translate(x, y)
        painter.scale(e, e)
        enveloppe = courbe(
            (0, -10),
            (6.5, -10, 9, -5.5, 8, -1),
            (7, 3, 3, 6, 1.7, 8.2),
            (0.6, 8.6, -0.6, 8.6, -1.7, 8.2),
            (-3, 6, -7, 3, -8, -1),
            (-9, -5.5, -6.5, -10, 0, -10),
        )
        remplir(enveloppe, "#D9372C")
        painter.save()
        painter.setClipPath(enveloppe, Qt.ClipOperation.IntersectClip)
        for rx, couleur in (
            (6.6, "#F6B21E"),
            (4.6, "#F7F0DC"),
            (2.6, "#1E8A5A"),
            (0.8, "#F6B21E"),
        ):
            ovale(0, -1, rx, 10.6, couleur)
        lumiere = QRadialGradient(QPointF(-4, -5), 14)
        lumiere.setColorAt(0, rgba("#FFFFFF", 90))
        lumiere.setColorAt(0.5, rgba("#FFFFFF", 0))
        lumiere.setColorAt(1, rgba("#2A0A0A", 120))
        remplir(rect(-10, -12, 20, 22), lumiere)
        painter.restore()
        trait(enveloppe, "#6E2418", 0.3)
        for x1, x2 in ((-1.6, -1.2), (1.6, 1.2), (0, 0)):
            ligne(x1, 8.3, x2, 11, "#3A2A1A", 0.18)
        remplir(rect(-1.5, 11, 3, 2.4, 0.4), "#8A5A2A")
        for yy in (11.7, 12.5):
            ligne(-1.4, yy, 1.4, yy, "#5A3814", 0.18)
        painter.restore()

    def flamant_en_vol(x, y, e):
        painter.save()
        painter.translate(x, y)
        painter.scale(e, e)
        for dx, ech, teinte in ((0.8, 0.8, "#E86A90"), (0, 1.0, "#FF8FAB")):
            aile = courbe(
                (1.4 + dx, -0.4),
                (0.6 + dx, -3.4 * ech, -1 + dx, -5 * ech, -3.2 + dx, -5.6 * ech),
                (-2.2 + dx, -3.4 * ech, -2 + dx, -1.6 * ech, -1.4 + dx, 0.2),
            )
            remplir(aile, teinte)
            remplir(
                poly(
                    (-3.2 + dx, -5.6 * ech),
                    (-1.0 + dx, -3.9 * ech),
                    (-2.4 + dx, -3.0 * ech),
                ),
                "#24141C",
            )
        ovale(0, 0, 2.4, 0.95, "#FF9DB6")
        trait(
            courbe((2.0, -0.2), (3.8, -0.8, 4.4, 0.4, 6.4, -0.3), ferme=False),
            "#FF9DB6",
            0.55,
        )
        disque(6.5, -0.35, 0.55, "#FF9DB6")
        trait(arc(6.9, -0.3, 7.8, -0.2, 7.8, 0.6), "#24141C", 0.4)
        for dy in (0.2, 0.6):
            ligne(-2.0, dy, -7.0, dy + 0.7, "#D8567C", 0.2)
        painter.restore()

    # 1.12 -- Drapeau ----------------------------------------------------------

    def drapeau():
        x0, y0, larg, haut = 8.0, 6.5, 23.0, 15.4

        def onde(t):
            return math.sin(t * math.pi * 2.2) * 1.15 * t

        def bande(v1, v2):
            pts = [i / 20 for i in range(21)]
            return poly(
                *[(x0 + t * larg, y0 + v1 * haut + onde(t)) for t in pts],
                *[(x0 + t * larg, y0 + v2 * haut + onde(t)) for t in reversed(pts)]
            )

        ligne(x0 - 0.5, y0 - 1.5, x0 - 0.5, 63, "#4A3420", 0.9)
        ligne(x0 - 0.7, y0 - 1.5, x0 - 0.7, 63, "#C9A46C", 0.3)
        disque(x0 - 0.5, y0 - 2.1, 0.95, "#E3B53B")
        remplir(bande(0, 0.30), "#101010")
        remplir(bande(0.30, 0.35), "#FFFFFF")
        remplir(bande(0.35, 0.65), "#BB0A1E")
        remplir(bande(0.65, 0.70), "#FFFFFF")
        remplir(bande(0.70, 1.0), "#00662B")
        bouclier(x0 + larg / 2, y0 + haut / 2 + onde(0.5))
        plis = QLinearGradient(x0, 0, x0 + larg, 0)
        for t, c in (
            (0, rgba("#000000", 0)),
            (0.22, rgba("#FFFFFF", 55)),
            (0.45, rgba("#000000", 45)),
            (0.68, rgba("#000000", 0)),
            (0.82, rgba("#FFFFFF", 45)),
            (1, rgba("#000000", 55)),
        ):
            plis.setColorAt(t, c)
        remplir(bande(0, 1), plis)
        trait(bande(0, 1), rgba("#2A1A0A", 160), 0.25)

    def bouclier(x, y):
        """Bouclier masaï et deux lances croisées."""
        painter.save()
        painter.translate(x, y)
        for s in (-1, 1):
            ligne(-4.6 * s, 6.6, 4.6 * s, -6.6, "#FFFFFF", 0.42)
            remplir(
                poly(
                    (4.6 * s, -6.6), (3.3 * s, -5.9), (4.0 * s, -5.0), (5.3 * s, -7.6)
                ),
                "#FFFFFF",
            )
        forme = courbe(
            (0, -6.4), (4.2, -3.6, 4.2, 3.6, 0, 6.4), (-4.2, 3.6, -4.2, -3.6, 0, -6.4)
        )
        remplir(forme, "#BB0A1E")
        painter.save()
        painter.setClipPath(forme, Qt.ClipOperation.IntersectClip)
        for s in (-1, 1):
            ovale(s * 3.3, 0, 1.7, 4.0, "#101010")
        painter.restore()
        for yy in (-3.6, 3.6):
            ovale(0, yy, 0.55, 1.35, "#FFFFFF")
        ovale(0, 0, 1.0, 2.0, "#FFFFFF")
        ovale(0, 0, 0.45, 1.25, "#BB0A1E")
        trait(forme, "#FFFFFF", 0.3)
        painter.restore()

    # 1.13 -- Végétation du premier plan ---------------------------------------

    def touffe(x, y, e, graine):
        alea = random.Random(graine)
        for i in range(17):
            dx = (i - 8) * 0.45 * e + alea.uniform(-0.3, 0.3)
            h = (6.5 - abs(i - 8) * 0.35 + alea.uniform(-0.8, 1.0)) * e
            trait(
                arc(
                    x + dx * 0.2,
                    y,
                    x + dx * 0.6,
                    y - h * 0.9,
                    x + dx * 1.6,
                    y - h * 0.8,
                ),
                alea.choice(("#F4D77E", "#C8A03C", "#8C7428", "#E6C162")),
                0.32 * e,
            )

    # 1.14 -- Composition ------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipPath(rect(0, 0, 100, 100, 3), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        if avec_drapeau:
            drapeau()
        montgolfiere(73, 13, 0.9)
        flamant_en_vol(46, 13, 0.85)
        flamant_en_vol(54, 18, 0.65)
        flamant_en_vol(39, 19.5, 0.55)
        mont_kenya()
        plaine()
        lac()
        elephant(44, 75, 0.8, 1)
        elephant(29.5, 76, 0.42, 1)  # éléphanteau
        acacia()
        girafe(73, 83, 0.43)
        zebre(65, 90.5, 0.82, -1, False)
        zebre(46, 93.5, 0.9, -1, True)
        lion(18, 87.5, 0.95)
        for x, y, e, g in (
            (3, 100, 1.2, 1),
            (33, 99.5, 1.0, 2),
            (40, 101, 0.8, 3),
            (57, 100, 1.1, 4),
            (73, 98, 1.0, 5),
            (97, 99, 1.3, 6),
            (79, 101, 0.8, 7),
            (30, 93, 0.6, 8),
        ):
            touffe(x, y, e, g)
        rollier(88.5, 86)
    finally:
        painter.restore()
