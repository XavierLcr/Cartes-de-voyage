################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.078 – Îles Féroé                                                             #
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
)

# 1 -- Fonction de création du dessin ------------------------------------------


def draw_faroe_islands_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    Dessine les îles Féroé dans une zone locale de 100 x 100.

    Gásadalur et la cascade de Múlafossur, qui plonge de la falaise dans
    l'Atlantique : montagnes de basalte étagées, maisons aux toits de gazon,
    moutons, l'îlot dentelé de Tindhólmur, une barque féroïenne et une colonie
    de macareux au premier plan.

    La construction est entièrement vectorielle. Les textures et les menus
    détails s'adaptent à la taille de l'icône.
    """

    densite = max(0.25, min(1.0, taille / 380))

    HORIZON = 57.0
    MER = 90.0  # pied de la falaise et de la cascade
    CHUTE = 53.0  # axe de la cascade

    # 1.1 -- Outils géométriques et colorimétriques ----------------------------

    def poly(*points):
        path = QPainterPath(QPointF(*points[0]))
        for p in points[1:]:
            path.lineTo(*p)
        path.closeSubpath()
        return path

    def rect(x, y, largeur, hauteur):
        return poly(
            (x, y), (x + largeur, y), (x + largeur, y + hauteur), (x, y + hauteur)
        )

    def courbe(depart, *segments):
        path = QPainterPath(QPointF(*depart))
        for segment in segments:
            path.cubicTo(*segment)
        path.closeSubpath()
        return path

    def rgba(couleur, alpha=255):
        q = QColor(couleur)
        q.setAlpha(alpha)
        return q

    def degrade(y1, y2, *couleurs):
        g = QLinearGradient(0, y1, 0, y2)
        for i, couleur in enumerate(couleurs):
            g.setColorAt(i / (len(couleurs) - 1), QColor(couleur))
        return g

    def remplir(path, couleur):
        brosse = QBrush(QColor(couleur) if isinstance(couleur, str) else couleur)
        painter.fillPath(path, brosse)

    def trait(path, couleur, epaisseur):
        pen = QPen(QColor(couleur), epaisseur)
        pen.setCapStyle(Qt.PenCapStyle.RoundCap)
        pen.setJoinStyle(Qt.PenJoinStyle.RoundJoin)
        painter.strokePath(path, pen)

    def ligne(x1, y1, x2, y2, couleur, epaisseur):
        path = QPainterPath(QPointF(x1, y1))
        path.lineTo(x2, y2)
        trait(path, couleur, epaisseur)

    def arc(x1, y1, cx, cy, x2, y2, couleur, epaisseur):
        path = QPainterPath(QPointF(x1, y1))
        path.quadTo(QPointF(cx, cy), QPointF(x2, y2))
        trait(path, couleur, epaisseur)

    def ovale(x, y, rx, ry, couleur):
        path = QPainterPath()
        path.addEllipse(QPointF(x, y), rx, ry)
        remplir(path, couleur)

    def halo(x, y, rx, ry, couleur):
        painter.save()
        painter.translate(x, y)
        painter.scale(rx / 10, ry / 10)
        g = QRadialGradient(QPointF(0, 0), 10)
        g.setColorAt(0, couleur)
        g.setColorAt(1, rgba(couleur, 0))
        ovale(0, 0, 10, 10, g)
        painter.restore()

    def lisse(points):
        """Courbe douce passant par les points donnés."""
        path = QPainterPath(QPointF(*points[0]))
        for (x1, y1), (x2, y2) in zip(points, points[1:]):
            path.cubicTo((x1 + x2) / 2, y1, (x1 + x2) / 2, y2, x2, y2)
        return path

    def rebord(x):
        """Bord de la falaise : limite entre le pâturage et la paroi."""
        return (
            72.0
            + 1.6 * math.sin(x / 9.0)
            - 2.5 * math.exp(-(((x - 100) / 18) ** 2))
            + 1.4 * math.exp(-(((x - CHUTE) / 3.5) ** 2))
        )

    def brins(x1, x2, fonction, nombre, graine, hauteur, teintes):
        """Herbe plantée exactement sur la courbe y = fonction(x)."""
        alea = random.Random(graine)
        for _ in range(int(nombre * densite) + 8):
            x = alea.uniform(x1, x2)
            y = fonction(x) + alea.uniform(0, 0.4)
            ligne(
                x,
                y,
                x + alea.uniform(-0.5, 0.5),
                y - alea.uniform(0.4, hauteur),
                alea.choice(teintes),
                0.2,
            )

    # 1.2 -- Ciel nordique -----------------------------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, HORIZON + 2),
            degrade(0, HORIZON, "#33506E", "#5F819C", "#98B3C0", "#D9D9C9", "#F3DDB8"),
        )
        halo(31, 33, 34, 20, rgba("#FFEFC4", 190))
        # Faisceaux de lumière partant du centre du soleil.
        for x1, x2 in ((8, 15), (20, 24), (37, 46), (50, 62)):
            remplir(poly((31, 33), (x2, HORIZON), (x1, HORIZON)), rgba("#FFF4D0", 34))
        ovale(31, 33, 4.4, 4.4, "#FFF6DA")
        alea = random.Random(780)
        for cx, cy, rx, couleur, n in (
            (8, 27, 17, "#6F879C", 26),
            (38, 12, 22, "#526B86", 34),
            (70, 18, 24, "#7F95A8", 36),
            (98, 9, 18, "#4B6480", 26),
            (20, 43, 15, "#B9BFC0", 18),
            (52, 27, 13, "#C3C6C2", 16),
        ):
            for _ in range(int(n * densite) + 8):
                x = cx + alea.uniform(-rx, rx)
                r = alea.uniform(2.0, 4.6) * (1 - 0.55 * abs(x - cx) / rx)
                y = cy + alea.uniform(-1.0, 0.6)
                ovale(x, y, r * 1.5, r * 0.62, rgba(couleur, 90))
                ovale(x - 0.3, y - r * 0.28, r * 1.1, r * 0.34, rgba("#F4EFE2", 55))

    def goeland(x, y, e):
        for s in (-1, 1):
            remplir(
                courbe(
                    (x, y),
                    (
                        x + s * 1.2 * e,
                        y - 1.8 * e,
                        x + s * 2.6 * e,
                        y - 1.8 * e,
                        x + s * 4.2 * e,
                        y - 0.4 * e,
                    ),
                    (
                        x + s * 2.6 * e,
                        y - 1.0 * e,
                        x + s * 1.4 * e,
                        y - 0.3 * e,
                        x,
                        y + 0.7 * e,
                    ),
                ),
                "#F7F6F0",
            )
            ligne(
                x + s * 3.3 * e,
                y - 0.9 * e,
                x + s * 4.2 * e,
                y - 0.4 * e,
                "#39434F",
                0.4 * e,
            )
        ovale(x, y + 0.3 * e, 0.6 * e, 0.8 * e, "#F7F6F0")

    # 1.3 -- Montagnes de basalte ----------------------------------------------

    def montagne(crete, graine, teintes, marches):
        """Montagne tabulaire : les coulées de basalte forment des gradins."""
        path = poly(*crete, (crete[-1][0], 76), (crete[0][0], 76))
        haut = min(y for _, y in crete)
        remplir(path, degrade(haut, 74, *teintes))
        painter.save()
        painter.setClipPath(path, Qt.ClipOperation.IntersectClip)
        alea = random.Random(graine)
        y = haut + 3.0
        while y < 73:
            # Une corniche d'herbe, son ombre, puis les orgues de basalte.
            banc = [(x, y + alea.uniform(-0.5, 0.5)) for x in range(-4, 108, 8)]
            for (x1, y1), (x2, y2) in zip(banc, banc[1:]):
                ligne(x1, y1 + 1.0, x2, y2 + 1.0, rgba("#1E2830", 190), 1.3)
                ligne(x1, y1, x2, y2, rgba("#8AA05A", 220), 0.7)
            x = crete[0][0]
            while x < crete[-1][0]:
                ligne(
                    x,
                    y + 1.3,
                    x - 0.1,
                    y + 1.3 + alea.uniform(0.8, 2.4),
                    rgba(alea.choice(("#121C26", "#8C9698")), alea.randint(60, 140)),
                    0.28,
                )
                x += alea.uniform(0.7, 1.8) / max(0.5, densite)
            y += marches
        # Versants à l'ombre et ravines.
        sommet = min(crete, key=lambda p: p[1])
        remplir(
            poly(
                sommet, (sommet[0] + 12, 44), (sommet[0] + 9, 76), (108, 76), (108, 0)
            ),
            rgba("#182838", 80),
        )
        for _ in range(int(14 * densite) + 4):
            x = alea.uniform(crete[0][0] + 4, crete[-1][0] - 4)
            arc(
                x,
                haut + 4,
                x + alea.uniform(-4, 4),
                55,
                x + alea.uniform(-7, 7),
                74,
                rgba("#0F1C28", 90),
                0.6,
            )
        painter.restore()
        for (x1, y1), (x2, y2) in zip(crete, crete[1:]):
            ligne(x1, y1, x2, y2, rgba("#C9D6A0", 160), 0.35)

    def montagnes():
        montagne(
            (
                (40, 71),
                (44.5, 57),
                (45.5, 50),
                (49, 47),
                (54, 37),
                (57, 36),
                (60, 40),
                (66, 33),
                (70, 32),
                (76, 44),
                (84, 52),
            ),
            781,
            ("#6F8890", "#5E7670", "#4F6650"),
            4.2,
        )
        montagne(
            (
                (56, 74),
                (65, 52),
                (69, 49),
                (74, 35),
                (78, 33),
                (81, 25),
                (86, 21),
                (91, 22),
                (93, 27),
                (98, 29),
                (104, 36),
            ),
            782,
            ("#4F6268", "#40554A", "#3E5A38"),
            4.8,
        )
        # Nappe de brume accrochée aux sommets.
        for x, y, rx in ((62, 40, 11), (79, 30, 8), (95, 41, 12), (47, 56, 10)):
            halo(x, y, rx, 2.4, rgba("#F2F4EE", 190))

    # 1.4 -- Océan, Tindhólmur et barque --------------------------------------

    def ocean():
        remplir(
            rect(-2, HORIZON, 104, 45),
            degrade(HORIZON, 101, "#A9C2C2", "#58859A", "#2C5C76", "#173C55"),
        )
        alea = random.Random(783)
        for _ in range(int(260 * densite) + 40):
            y = alea.uniform(HORIZON + 0.4, 100)
            x = alea.uniform(-2, 101)
            l = alea.uniform(0.6, 1.3) + (y - HORIZON) * 0.07
            arc(
                x,
                y,
                x + l / 2,
                y - 0.1 - (y - HORIZON) * 0.008,
                x + l,
                y,
                rgba(
                    alea.choice(("#E6F2F0", "#FFEFC8", "#0E2C42", "#8DB8C4")),
                    alea.randint(80, 200),
                ),
                0.24,
            )

    def tindholmur():
        base = HORIZON + 4.0
        silhouette = (
            (1, base),
            (5, 56),
            (8, 50),
            (9.5, 54),
            (12, 46),
            (14, 52),
            (16.5, 44),
            (18.5, 51),
            (21, 45),
            (23, 52),
            (26, 48.5),
            (29, 56),
            (35, base),
        )
        path = poly(*silhouette)
        remplir(path, degrade(44, base, "#66808A", "#3F5862", "#28404C"))
        painter.save()
        painter.setClipPath(path, Qt.ClipOperation.IntersectClip)
        # Flancs éclairés par le soleil couchant sur la droite de chaque dent.
        for x, y in ((8, 50), (12, 46), (16.5, 44), (21, 45), (26, 48.5)):
            remplir(poly((x, y), (x + 3.0, base), (x + 0.8, base)), rgba("#D9C79A", 85))
        for y in (51, 54.5, 57.5):
            ligne(0, y, 36, y - 0.6, rgba("#93A870", 150), 0.45)
        painter.restore()
        arc(0, base, 17, base + 1.6, 37, base, rgba("#F4FBF8", 220), 0.7)

    def barque(x, y, e):
        """Barque féroïenne à clins, aux étraves relevées."""
        painter.save()
        painter.translate(x, y)
        painter.scale(e, e)
        arc(-11, 2.4, 0, 3.8, 12, 2.2, rgba("#F4FBF8", 220), 0.5)
        coque = courbe(
            (-9, -4.2),
            (-8, 0.4, -5, 2.4, 0, 2.4),
            (5, 2.4, 8, 0.4, 9, -4.2),
            (6, -0.8, 3, -0.6, 0, -0.6),
            (-3, -0.6, -6, -0.8, -9, -4.2),
        )
        remplir(coque, "#A8322F")
        painter.save()
        painter.setClipPath(coque, Qt.ClipOperation.IntersectClip)
        remplir(rect(-10, 1.1, 20, 2), "#1F3550")
        for yy in (0.1, 1.1):
            ligne(-10, yy, 10, yy, "#F4EBDD", 0.22)
        painter.restore()
        trait(coque, "#2A1B1E", 0.3)
        # Deux rameurs en chandail de laine.
        for cx in (-2.6, 2.6):
            remplir(
                poly(
                    (cx - 1.1, -0.6),
                    (cx - 0.7, -3.4),
                    (cx + 0.7, -3.4),
                    (cx + 1.1, -0.6),
                ),
                "#E9E2D0",
            )
            ovale(cx, -4.1, 0.75, 0.8, "#E5B795")
            ovale(cx, -4.7, 0.85, 0.45, "#B5372F")
            ligne(cx, -2.2, cx - 4.4, 2.6, "#6A4A30", 0.3)
        painter.restore()

    # 1.5 -- Falaise et cascade de Múlafossur ----------------------------------

    def falaise():
        bord = [(x, rebord(x)) for x in range(40, 103)]
        paroi = poly(*bord, (102, MER + 0.8), (37, MER + 0.8), (38.5, 82), (38, 76))
        remplir(paroi, degrade(70, MER + 2, "#5F6662", "#3F4A4E", "#222F3A"))
        painter.save()
        painter.setClipPath(paroi, Qt.ClipOperation.IntersectClip)
        alea = random.Random(784)
        x = 36.0
        while x < 102:
            l = alea.uniform(1.1, 2.6)
            haut = rebord(x) + alea.uniform(1.0, 3.0)
            remplir(
                rect(x, haut, l * 0.55, MER + 4 - haut),
                rgba("#8E9588", alea.randint(35, 100)),
            )
            ligne(x + l, haut - 0.5, x + l - 0.2, MER + 3, rgba("#111B24", 190), 0.3)
            x += l
        for y in (78.0, 84.0):
            for x in range(36, 102, 5):
                yy = y + alea.uniform(-0.8, 0.8)
                ligne(x, yy + 0.7, x + 5, yy + 0.9, rgba("#111B24", 160), 0.7)
                ligne(
                    x, yy, x + 5, yy + 0.2, rgba("#6E8A48", 210), alea.uniform(0.4, 0.9)
                )
        painter.restore()

    def cascade():
        haut = rebord(CHUTE)
        nappe = courbe(
            (CHUTE - 1.2, haut - 0.3),
            (CHUTE - 3.4, haut + 1.0, CHUTE - 3.0, 82, CHUTE - 4.6, MER),
            (CHUTE - 2.0, MER + 1.2, CHUTE + 0.6, MER + 1.2, CHUTE + 1.6, MER),
            (CHUTE + 1.0, 82, CHUTE + 2.0, haut + 2.0, CHUTE + 1.2, haut - 0.3),
        )
        remplir(nappe, degrade(haut, MER, "#FFFFFF", "#DCEEF0", "#BBD8DE", "#FFFFFF"))
        alea = random.Random(785)
        for _ in range(int(65 * densite) + 15):
            t = alea.uniform(0, 0.85)
            y = haut + t * (MER - haut)
            x = CHUTE - 1.6 * t + alea.uniform(-1.0 - t, 1.0)
            ligne(
                x,
                y,
                x - 0.3,
                min(MER, y + alea.uniform(1.5, 5.0)),
                rgba(
                    alea.choice(("#FFFFFF", "#FFFFFF", "#8FBAC6")),
                    alea.randint(120, 240),
                ),
                alea.uniform(0.18, 0.45),
            )
        # Embruns et écume le long de la falaise.
        halo(CHUTE - 2.0, MER - 0.5, 9, 5.5, rgba("#FFFFFF", 235))
        for _ in range(int(240 * densite) + 40):
            x = alea.uniform(37, 101)
            proche = abs(x - CHUTE) < 7
            y = MER + alea.uniform(-4.0 if proche else -0.8, 2.4)
            ovale(
                x,
                y,
                alea.uniform(0.15, 0.6),
                alea.uniform(0.12, 0.35),
                rgba("#FFFFFF", alea.randint(90, 230)),
            )

    # 1.6 -- Village de Gásadalur ----------------------------------------------

    def paturage():
        bord = [(x, rebord(x)) for x in range(40, 103)]
        pre = lisse(
            ((40, rebord(40)), (48, 66), (60, 62.5), (74, 61), (88, 63), (102, 61))
        )
        pre.lineTo(102, rebord(102))
        for point in reversed(bord):
            pre.lineTo(*point)
        pre.closeSubpath()
        remplir(pre, degrade(61, 74, "#A9BC54", "#7FA046", "#557F3C"))
        painter.save()
        painter.setClipPath(pre, Qt.ClipOperation.IntersectClip)
        alea = random.Random(786)
        for _ in range(int(380 * densite) + 50):
            x, y = alea.uniform(40, 102), alea.uniform(60, 75)
            ligne(
                x,
                y,
                x + alea.uniform(-0.2, 0.2),
                y - alea.uniform(0.3, 0.9),
                rgba(alea.choice(("#3F6A32", "#C9D468", "#6C8C3A")), 170),
                0.18,
            )
        # Le ruisseau qui alimente la cascade, puis le chemin du village.
        arc(72, 62, 54, 66, CHUTE, rebord(CHUTE), "#BFE0E4", 1.1)
        arc(72, 62, 54, 66, CHUTE, rebord(CHUTE), "#5E9AAC", 0.45)
        arc(102, 68.5, 80, 71.5, 62, 66.5, "#C9B790", 1.0)
        # Muret de pierres sèches.
        for k in range(26):
            x = 63 + k * 1.5
            ovale(
                x,
                70.6 - 0.9 * math.sin((x - 63) / 39 * math.pi),
                0.8,
                0.5,
                "#8D948C" if k % 2 else "#A9AEA4",
            )
        painter.restore()
        brins(40, 102, rebord, 160, 787, 1.3, ("#8FAE4A", "#B9CB5E", "#5E8238"))

    def maison(x, sol, l, h, couleur):
        """Maison de bois, fenêtres à croisillons et toit de gazon."""
        ovale(x + l / 2 + 0.6, sol + 0.1, l * 0.62, 0.55, rgba("#1F3020", 120))
        remplir(rect(x, sol - 0.7, l, 0.7), "#B9BBB2")
        facade = rect(x, sol - h, l, h - 0.7)
        remplir(facade, couleur)
        for k in range(1, int(l / 0.7)):
            ligne(
                x + k * 0.7, sol - h, x + k * 0.7, sol - 0.7, rgba("#000000", 45), 0.12
            )
        toit = poly(
            (x - 0.6, sol - h + 0.2),
            (x + 0.7, sol - h - 2.0),
            (x + l - 0.7, sol - h - 2.0),
            (x + l + 0.6, sol - h + 0.2),
        )
        remplir(toit, degrade(sol - h - 2.0, sol - h + 0.2, "#A8BE52", "#5F7E34"))
        ligne(x - 0.6, sol - h + 0.3, x + l + 0.6, sol - h + 0.3, "#3E2E26", 0.4)
        brins(
            x - 0.4,
            x + l + 0.4,
            lambda _: sol - h + 0.1,
            24,
            int(x * 9),
            0.8,
            ("#C3D468", "#7C9A3E"),
        )
        brins(
            x + 0.7,
            x + l - 0.7,
            lambda _: sol - h - 1.9,
            18,
            int(x * 11),
            0.9,
            ("#D2DE7A", "#8FAE4A"),
        )
        remplir(rect(x + l - 1.8, sol - h - 3.0, 0.8, 1.2), "#5C5F63")
        for fx in (0.12, 0.66):
            fen = x + l * fx
            remplir(rect(fen, sol - h + 1.0, l * 0.2, 1.4), "#FFFFFF")
            remplir(rect(fen + 0.18, sol - h + 1.18, l * 0.2 - 0.36, 1.04), "#F7C766")
            ligne(
                fen + l * 0.1,
                sol - h + 1.1,
                fen + l * 0.1,
                sol - h + 2.3,
                "#FFFFFF",
                0.16,
            )
            ligne(
                fen + 0.1,
                sol - h + 1.7,
                fen + l * 0.2 - 0.1,
                sol - h + 1.7,
                "#FFFFFF",
                0.14,
            )
        remplir(rect(x + l * 0.41, sol - 3.0, l * 0.17, 2.3), "#FFFFFF")
        remplir(rect(x + l * 0.435, sol - 2.8, l * 0.12, 2.1), "#2F5D4A")

    def mouton(x, sol, e, sens=1):
        painter.save()
        painter.translate(x, sol)
        painter.scale(e * sens, e)
        ovale(0, 0, 2.2, 0.3, rgba("#1F3020", 120))
        for dx in (-1.1, -0.5, 0.6, 1.2):
            ligne(dx, -1.4, dx, -0.1, "#2E2A2A", 0.35)
        for dx, dy, r in (
            (-1.0, -2.0, 1.0),
            (0.0, -2.4, 1.15),
            (1.0, -2.1, 1.0),
            (0.0, -1.7, 1.2),
        ):
            ovale(dx, dy, r, r * 0.85, "#F1ECE0")
        ovale(1.9, -2.6, 0.65, 0.75, "#2E2A2A")
        arc(1.6, -3.1, 1.0, -3.4, 0.9, -2.8, "#2E2A2A", 0.3)
        ovale(2.1, -2.8, 0.12, 0.12, "#FFFFFF")
        painter.restore()

    def village():
        maison(61.0, 65.0, 6.4, 3.8, "#2B2A2E")
        maison(70.0, 63.6, 5.8, 3.6, "#A8352E")
        maison(78.4, 64.2, 7.2, 4.2, "#EDE8DA")
        maison(88.5, 65.0, 6.0, 3.8, "#2B2A2E")
        maison(66.5, 68.8, 7.0, 4.0, "#2F5470")
        maison(93.0, 69.2, 6.6, 4.0, "#A8352E")
        for x, sol, e, sens in (
            (48.5, 68.0, 0.8, 1),
            (58.0, 70.4, 0.95, -1),
            (80.0, 68.6, 0.85, 1),
            (84.6, 68.0, 0.7, -1),
        ):
            mouton(x, sol, e, sens)

    # 1.7 -- Macareux et rochers du premier plan -------------------------------

    def cime_rocher(x):
        """Dessus herbeux du promontoire sur lequel se tiennent les macareux."""
        return 87.0 + 0.0065 * (x - 8) ** 2 + 0.7 * math.sin(x / 2.7)

    def promontoire():
        points = [(x, cime_rocher(x)) for x in range(-2, 43)]
        rocher = poly(*points, (45, 102), (-2, 102))
        remplir(rocher, degrade(87, 101, "#56605E", "#35434A", "#1B2831"))
        painter.save()
        painter.setClipPath(rocher, Qt.ClipOperation.IntersectClip)
        alea = random.Random(788)
        for _ in range(int(90 * densite) + 20):
            x, y = alea.uniform(-2, 44), alea.uniform(89, 101)
            ligne(
                x,
                y,
                x + alea.uniform(-1.0, 1.0),
                y + alea.uniform(1.0, 3.5),
                rgba(alea.choice(("#A3ABA0", "#0E1820")), alea.randint(80, 190)),
                alea.uniform(0.2, 0.55),
            )
        herbe = QPainterPath(QPointF(*points[0]))
        for p in points[1:]:
            herbe.lineTo(*p)
        trait(herbe, "#6F9140", 5.0)
        painter.restore()
        brins(-1, 42, cime_rocher, 210, 789, 2.0, ("#8FAE4A", "#C6D662", "#4F7234"))
        # Orpins et armérias en fleurs.
        for _ in range(int(34 * densite) + 8):
            x = alea.uniform(0, 40)
            y = cime_rocher(x) + alea.uniform(0.6, 2.6)
            couleur = alea.choice(("#F09CB4", "#F6D654", "#FFFFFF"))
            for k in range(5):
                a = math.tau * k / 5
                ovale(
                    x + 0.34 * math.cos(a), y + 0.34 * math.sin(a), 0.26, 0.26, couleur
                )
            ovale(x, y, 0.18, 0.18, "#B7742C")

    def macareux(x, e, sens=1):
        """Macareux moine debout : ses pattes touchent la cime du rocher."""
        painter.save()
        painter.translate(x, cime_rocher(x) + 0.3)
        painter.scale(e * sens, e)
        orange = "#F0772A"
        for dx in (-0.8, 0.9):
            ligne(dx, -1.4, dx, -0.3, orange, 0.55)
            remplir(poly((dx - 0.2, -0.5), (dx + 1.5, 0.1), (dx - 0.5, 0.1)), orange)
        dos = courbe(
            (-4.2, -1.2),
            (-2.6, -4.0, -3.0, -8.0, -0.6, -9.6),
            (1.0, -10.8, 3.4, -9.8, 3.1, -7.4),
            (2.9, -5.8, 3.0, -3.0, 1.4, -1.4),
            (-0.2, -0.6, -2.4, -1.0, -4.2, -1.2),
        )
        remplir(dos, "#17191F")
        remplir(
            courbe(
                (0.2, -1.4),
                (-1.2, -3.0, -0.6, -6.0, 1.3, -6.6),
                (3.0, -6.2, 3.0, -3.0, 1.4, -1.4),
                (1.0, -1.2, 0.6, -1.2, 0.2, -1.4),
            ),
            "#FBFAF5",
        )
        arc(-1.4, -6.0, -2.4, -3.4, -3.4, -1.8, "#3D4450", 0.45)
        # Joue gris clair, œil cerclé et bec tricolore.
        ovale(1.1, -8.3, 1.75, 1.45, "#E9E9E4")
        ovale(1.2, -8.7, 0.34, 0.34, "#17191F")
        arc(0.6, -9.1, 1.2, -9.6, 1.8, -9.0, "#C8452C", 0.22)
        arc(1.0, -8.5, 0.0, -8.3, -0.7, -8.8, "#6A707A", 0.2)
        bec = courbe(
            (2.6, -9.5),
            (4.2, -9.3, 5.4, -8.4, 5.6, -7.6),
            (4.6, -7.0, 3.4, -6.8, 2.5, -7.0),
            (2.3, -7.8, 2.3, -8.8, 2.6, -9.5),
        )
        remplir(bec, orange)
        painter.save()
        painter.setClipPath(bec, Qt.ClipOperation.IntersectClip)
        remplir(rect(2.0, -10.0, 1.5, 3.6), "#4F6478")
        ligne(3.5, -9.6, 3.5, -6.6, "#F6CC4A", 0.3)
        ligne(4.4, -9.2, 4.2, -7.0, "#C8382C", 0.28)
        painter.restore()
        painter.restore()

    # 1.8 -- Drapeau féroïen (Merkið) ------------------------------------------

    def drapeau():
        painter.save()
        painter.translate(4, 4)
        ombre = QPainterPath()
        ombre.addRoundedRect(QRectF(0.8, 1.0, 22.5, 15.4), 1.45, 1.45)
        remplir(ombre, rgba("#10243F", 120))
        fond = QPainterPath()
        fond.addRoundedRect(QRectF(0, 0, 22.5, 15.4), 1.35, 1.35)
        painter.save()
        painter.setClipPath(fond, Qt.ClipOperation.IntersectClip)
        painter.fillRect(QRectF(0, 0, 22.5, 15.4), QColor("#FFFFFF"))
        # Grille officielle 22 × 16 : croix bleue (4) puis croix rouge (2).
        u, v = 22.5 / 22, 15.4 / 16
        for couleur, debut_u, largeur in (("#005EB9", 6, 4), ("#EF303E", 7, 2)):
            painter.fillRect(QRectF(debut_u * u, 0, largeur * u, 15.4), QColor(couleur))
            painter.fillRect(QRectF(0, debut_u * v, 22.5, largeur * v), QColor(couleur))
        # La bordure bleue ne doit pas couper la croix rouge au croisement.
        painter.fillRect(QRectF(7 * u, 0, 2 * u, 15.4), QColor("#EF303E"))
        painter.restore()
        trait(fond, "#F7F0E3", 0.8)
        trait(fond, "#BDA77F", 0.25)
        ligne(1.2, 15.9, 21.3, 15.9, "#D1B77F", 0.42)
        painter.restore()

    # 1.9 -- Composition générale ----------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        ocean()
        tindholmur()
        montagnes()
        barque(25, 68.5, 0.8)
        falaise()
        paturage()
        village()
        cascade()
        for x, y, e in ((44, 24, 0.9), (50, 30, 0.65), (33, 47, 0.55), (60, 14, 0.75)):
            goeland(x, y, e)
        promontoire()
        macareux(8, 1.35)
        macareux(19.5, 1.15, -1)
        macareux(30, 0.95)
        drapeau()
    finally:
        painter.restore()
