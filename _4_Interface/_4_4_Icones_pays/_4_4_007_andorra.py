################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.007 – Andorre                                                            #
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


def draw_andorra_icon(
    painter: QPainter,
    centre: QPointF,
    taille: float,
):
    """
    Dessine l'Andorre dans une zone locale de 100 x 100.

    Sommets des Pyrénées, forêts de pins, télécabine, drapeau, église romane
    de Sant Joan de Caselles, pont de la Margineda sur la rivière, gypaète
    barbu, isard, marmotte, truite et grandalles (fleur nationale).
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

    def baie(x, y, l, h):
        """Ouverture en plein cintre : (x, y) = bas au centre."""
        path = QPainterPath(QPointF(x - l / 2, y))
        path.lineTo(x - l / 2, y - h + l / 2)
        path.arcTo(QRectF(x - l / 2, y - h, l, l), 180, -180)
        path.lineTo(x + l / 2, y)
        path.closeSubpath()
        return path

    def rgba(c, a=255):
        q = QColor(c)
        q.setAlpha(a)
        return q

    def degrade(x1, y1, x2, y2, *couleurs):
        g = QLinearGradient(x1, y1, x2, y2)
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

    def maconnerie(path, graine, teintes, pas=1.25):
        """Appareil de pierres irrégulières, limité à la forme donnée."""
        if not detail:
            return
        alea = random.Random(graine)
        zone = path.boundingRect()
        painter.save()
        painter.setClipPath(path, Qt.ClipOperation.IntersectClip)
        y = zone.top()
        while y < zone.bottom():
            x = zone.left() - alea.uniform(0, 1.5)
            while x < zone.right():
                larg = alea.uniform(1.0, 2.3)
                pierre = rect(x, y, larg - 0.18, pas - 0.18, 0.3)
                remplir(pierre, rgba(alea.choice(teintes), alea.randint(90, 190)))
                if fin:
                    ligne(
                        x + 0.2,
                        y + 0.18,
                        x + larg - 0.4,
                        y + 0.18,
                        rgba("#FFF4DA", 80),
                        0.12,
                    )
                x += larg
            y += pas
        painter.restore()

    # 1.2 -- Ciel --------------------------------------------------------------

    def ciel():
        remplir(
            rect(0, 0, 100, 80),
            degrade(0, 0, 0, 62, "#1D5BA6", "#4C93CF", "#93C6E8", "#E4F1F6"),
        )
        halo = QRadialGradient(QPointF(86, 13), 24)
        halo.setColorAt(0, rgba("#FFF2B8", 190))
        halo.setColorAt(1, rgba("#FFF2B8", 0))
        disque(86, 13, 24, halo)
        disque(86, 13, 5.0, degrade(86, 8, 86, 18, "#FFFDF0", "#FFD566"))
        for x, y, e, graine in ((43, 29, 0.85, 3), (76, 27, 1.0, 5), (16, 36, 0.7, 9)):
            alea = random.Random(graine)
            nuage = QPainterPath()
            nuage.setFillRule(Qt.FillRule.WindingFill)
            for i in range(5):
                r = (4.0 - abs(i - 2) * 1.0 + alea.uniform(-0.3, 0.6)) * e
                nuage.addEllipse(QPointF(x + (i - 2) * 2.8 * e, y - r * 0.5), r, r)
            nuage = nuage.simplified().intersected(rect(x - 14, y - 12, 28, 12))
            remplir(
                nuage,
                degrade(0, y - 5 * e, 0, y, rgba("#FFFFFF", 245), rgba("#CBDDF0", 200)),
            )

    # 1.3 -- Montagnes des Pyrénées --------------------------------------------

    def chaine(crete, haut, bas, neige, profondeur, graine):
        alea = random.Random(graine)
        massif = poly(*crete, (100, 80), (0, 80))
        remplir(massif, degrade(0, 24, 0, 66, haut, bas))
        painter.save()
        painter.setClipPath(massif, Qt.ClipOperation.IntersectClip)
        for i in range(1, len(crete) - 1):
            g, s, d = crete[i - 1], crete[i], crete[i + 1]
            if not (s[1] < g[1] and s[1] < d[1]):
                continue
            # Versant à l'ombre
            remplir(
                poly(
                    s,
                    d,
                    (d[0], 80),
                    (s[0] + 3, 80),
                    (s[0] + 1.5, s[1] + 12),
                    (s[0] - 1, s[1] + 6),
                ),
                rgba("#1E2F4E", 55),
            )
            # Calotte de neige au bord déchiqueté
            gx = s[0] + (g[0] - s[0]) * profondeur
            gy = s[1] + (g[1] - s[1]) * profondeur
            dx = s[0] + (d[0] - s[0]) * profondeur
            dy = s[1] + (d[1] - s[1]) * profondeur
            bord = []
            for k in range(1, 7):
                t = k / 7
                y = (
                    dy
                    + (gy - dy) * t
                    + (3.2 if k % 2 else -0.5)
                    + alea.uniform(-0.8, 1.6)
                )
                bord.append((dx + (gx - dx) * t, y))
            calotte = poly((gx, gy), s, (dx, dy), *bord)
            remplir(calotte, neige)
            remplir(calotte.intersected(rect(s[0], 0, 30, 80)), rgba("#7FA6D6", 95))
        if detail:
            for _ in range(130 if fin else 45):
                x, y = alea.uniform(0, 100), alea.uniform(28, 66)
                ligne(
                    x,
                    y,
                    x + alea.uniform(-1, 1),
                    y + alea.uniform(1, 3.5),
                    rgba("#22324A", 60),
                    0.2,
                )
        painter.restore()

    def sommets():
        chaine(
            (
                (0, 45),
                (10, 36),
                (18, 43),
                (30, 29),
                (41, 43),
                (51, 34),
                (61, 45),
                (72, 27),
                (83, 42),
                (92, 33),
                (100, 40),
            ),
            "#7F95B8",
            "#B4C8DA",
            "#F4F8FF",
            0.55,
            4,
        )
        chaine(
            (
                (0, 49),
                (7, 45),
                (20, 56),
                (37, 40),
                (48, 55),
                (55, 51),
                (65, 43),
                (78, 57),
                (90, 45),
                (100, 50),
            ),
            "#56687F",
            "#6E8C78",
            "#EAF2FC",
            0.34,
            12,
        )

    # 1.4 -- Forêts et versants ------------------------------------------------

    def pin(x, y, h, teinte, clair):
        ligne(x, y, x, y - h * 0.25, "#4A3322", h * 0.09)
        for i in range(4):
            base = y - h * 0.12 - i * h * 0.2
            demi = h * (0.30 - i * 0.055)
            pointe = base - h * 0.34
            remplir(
                poly(
                    (x - demi, base),
                    (x, pointe),
                    (x + demi, base),
                    (x + demi * 0.35, base - h * 0.04),
                    (x, base + h * 0.02),
                    (x - demi * 0.4, base - h * 0.05),
                ),
                teinte,
            )
            if detail and h > 4:
                remplir(
                    poly(
                        (x - demi, base),
                        (x, pointe),
                        (x - demi * 0.15, base - h * 0.08),
                    ),
                    clair,
                )

    def versants():
        gauche = courbe(
            (0, 47),
            (10, 46, 18, 55, 28, 57),
            (38, 60, 46, 66, 56, 70),
            (40, 76, 20, 78, 0, 78),
        )
        droite = courbe(
            (100, 44),
            (90, 46, 84, 56, 72, 58),
            (62, 60, 52, 66, 42, 70),
            (60, 76, 80, 78, 100, 78),
        )
        for versant, graine in ((gauche, 31), (droite, 47)):
            remplir(versant, degrade(0, 46, 0, 76, "#5C8350", "#3F6B3A"))
            alea = random.Random(graine)
            points = []
            for _ in range(330 if fin else 120):
                x, y = alea.uniform(0, 100), alea.uniform(46, 72)
                if versant.contains(QPointF(x, y)):
                    points.append((x, y))
            for x, y in sorted(points, key=lambda p: p[1]):
                h = 2.0 + (y - 46) * 0.09 + alea.uniform(-0.4, 0.8)
                teinte, clair = alea.choice(
                    (
                        ("#1F4D32", "#3C7048"),
                        ("#2A5A36", "#4D8250"),
                        ("#17402C", "#2F6040"),
                    )
                )
                pin(x, y + h * 0.4, h, teinte, clair)

    def telecabine():
        depart, arrivee = (31, 63), (3, 42)

        def sur_cable(t):
            x = depart[0] + (arrivee[0] - depart[0]) * t
            y = depart[1] + (arrivee[1] - depart[1]) * t + math.sin(t * math.pi) * 1.6
            return x, y

        for t in (0.02, 0.5, 0.98):
            x, y = sur_cable(t)
            ligne(x, y, x, y + 7, "#C9D1D8", 0.55)
            ligne(x - 1.1, y, x + 1.1, y, "#C9D1D8", 0.55)
        cable = QPainterPath(QPointF(*depart))
        for i in range(1, 21):
            cable.lineTo(*sur_cable(i / 20))
        trait(cable, "#2B3440", 0.22)
        for t in (0.25, 0.72):
            x, y = sur_cable(t)
            ligne(x, y, x, y + 1.2, "#2B3440", 0.3)
            remplir(rect(x - 1.5, y + 1.1, 3.0, 2.7, 0.8), "#D62839")
            remplir(rect(x - 1.1, y + 1.6, 2.2, 1.1, 0.3), "#CDEBFA")
            ligne(x, y + 1.6, x, y + 2.7, "#D62839", 0.2)

    # 1.5 -- Drapeau -----------------------------------------------------------

    def drapeau():
        x0, y0, larg, haut = 8.0, 8.0, 23.0, 16.1
        b1, b2 = 8 / 25, 17 / 25  # bande centrale légèrement plus large

        def onde(t):
            return math.sin(t * math.pi * 2.2) * 1.2 * t

        def bande(t1, t2):
            pts = [t1 + (t2 - t1) * i / 16 for i in range(17)]
            return poly(
                *[(x0 + t * larg, y0 + onde(t)) for t in pts],
                *[(x0 + t * larg, y0 + haut + onde(t)) for t in reversed(pts)]
            )

        ligne(x0 - 0.5, y0 - 1.5, x0 - 0.5, 62, "#6B5436", 0.9)
        ligne(x0 - 0.7, y0 - 1.5, x0 - 0.7, 62, "#D9C08C", 0.3)
        disque(x0 - 0.5, y0 - 2.2, 0.95, "#E3B53B")
        entier = bande(0, 1)
        remplir(bande(0, b1), "#10299B")
        remplir(bande(b1, b2), "#FEDD00")
        remplir(bande(b2, 1), "#D0103A")
        armoiries(x0 + larg / 2, y0 + haut / 2 + onde(0.5))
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
        remplir(entier, plis)
        trait(entier, rgba("#3A2A10", 150), 0.25)

    def armoiries(x, y):
        """Écu écartelé : Urgell, Foix, Catalogne et Béarn."""
        painter.save()
        painter.translate(x, y)
        painter.scale(1.08, 1.08)
        ecu = courbe(
            (-3.1, -4.2),
            (-1, -4.2, 1, -4.2, 3.1, -4.2),
            (3.1, -1, 3.1, 3.0, 0, 4.4),
            (-3.1, 3.0, -3.1, -1, -3.1, -4.2),
        )
        # Cartouche brun autour de l'écu
        trait(ecu, "#8A5A24", 1.3)
        painter.save()
        painter.setClipPath(ecu, Qt.ClipOperation.IntersectClip)
        remplir(rect(-3.2, -4.3, 6.4, 9), "#F6C445")
        remplir(rect(-3.2, -4.3, 3.2, 4.2), "#C8102E")
        # 1 : mitre et crosse de l'évêque d'Urgell
        remplir(
            poly((-2.5, -0.9), (-2.6, -2.5), (-1.85, -3.6), (-1.1, -2.5), (-1.2, -0.9)),
            "#FFF6DC",
        )
        ligne(-1.85, -3.3, -1.85, -0.9, "#D9A520", 0.22)
        ligne(-0.6, -0.5, -0.6, -3.1, "#FFD84D", 0.28)
        trait(arc(-0.6, -3.1, -0.6, -4.1, -1.1, -3.4), "#FFD84D", 0.28)
        # 2 : Foix, trois pals
        for px in (0.6, 1.65, 2.7):
            remplir(rect(px - 0.27, -4.3, 0.54, 4.2), "#C8102E")
        # 3 : Catalogne, quatre pals
        for px in (-2.7, -2.0, -1.3, -0.6):
            remplir(rect(px - 0.18, -0.1, 0.36, 4.8), "#C8102E")
        # 4 : Béarn, deux vaches
        for vy in (0.8, 2.3):
            ovale(1.45, vy, 0.85, 0.42, "#B4161B")
            disque(0.6, vy - 0.25, 0.33, "#B4161B")
            for px in (0.95, 1.35, 1.75, 2.1):
                ligne(px, vy + 0.2, px, vy + 0.75, "#B4161B", 0.17)
            ligne(0.7, vy + 0.05, 0.9, vy + 0.35, "#1D4E9E", 0.2)
        ligne(0, -4.3, 0, 4.5, "#5B3A10", 0.18)
        ligne(-3.2, -0.1, 3.2, -0.1, "#5B3A10", 0.18)
        painter.restore()
        trait(ecu, "#5B3A10", 0.25)
        # Devise « Virtus unita fortior » sur son listel
        trait(arc(-3.4, 4.3, 0, 6.4, 3.4, 4.3), "#FFF3CF", 1.0)
        if fin:
            for i in range(11):
                t = i / 10
                px = -2.8 + 5.6 * t
                py = 4.3 + 4.2 * t * (1 - t) * 0.95 + 0.2
                ligne(px, py - 0.22, px, py + 0.18, "#5B3A10", 0.16)
        painter.restore()

    # 1.6 -- Fond de vallée, bordes et rivière ---------------------------------

    def prairie():
        sol = courbe(
            (0, 72),
            (20, 68, 34, 66, 48, 66),
            (64, 66, 82, 70, 100, 69),
            (100, 80, 100, 90, 100, 100),
            (70, 100, 30, 100, 0, 100),
        )
        remplir(sol, degrade(0, 66, 0, 100, "#A6C257", "#74A03C", "#4C7A2A"))
        alea = random.Random(13)
        if detail:
            for _ in range(650 if fin else 200):
                x, y = alea.uniform(0, 100), alea.uniform(71, 100)
                h = 0.5 + (y - 71) * 0.065
                ligne(
                    x,
                    y,
                    x + alea.uniform(-0.6, 0.6),
                    y - h,
                    alea.choice(("#C5D96C", "#3F6A22", "#8FB849")),
                    0.2,
                )

    def borde(x, y, e):
        """Grange traditionnelle en pierre au toit de lauzes."""
        mur = poly(
            (x, y),
            (x, y - 3.6 * e),
            (x + 2.6 * e, y - 5.6 * e),
            (x + 5.2 * e, y - 3.6 * e),
            (x + 5.2 * e, y),
        )
        cote = rect(x + 5.2 * e, y - 3.6 * e, 4.4 * e, 3.6 * e)
        remplir(mur, "#B39C7C")
        remplir(cote, "#8E7A60")
        maconnerie(mur, int(x), ("#8C765A", "#C9B595", "#776450"), 0.9)
        maconnerie(cote, int(x) + 1, ("#6F5D47", "#A18D70"), 0.9)
        remplir(
            poly(
                (x + 2.6 * e, y - 5.9 * e),
                (x + 7.4 * e, y - 5.9 * e),
                (x + 10.2 * e, y - 3.4 * e),
                (x + 5.4 * e, y - 3.4 * e),
            ),
            "#46505C",
        )
        trait(
            poly(
                (x - 0.4 * e, y - 3.4 * e),
                (x + 2.6 * e, y - 5.9 * e),
                (x + 5.6 * e, y - 3.4 * e),
            ).simplified(),
            "#353E48",
            0.5 * e,
        )
        remplir(rect(x + 1.7 * e, y - 2.4 * e, 1.6 * e, 2.4 * e), "#3A2616")
        remplir(rect(x + 7.0 * e, y - 2.6 * e, 1.1 * e, 1.1 * e), "#2A1E16")

    def riviere():
        eau = courbe(
            (47.5, 66.5),
            (44, 70, 30, 72, 30.5, 79),
            (31, 87, 43, 90, 35, 101),
            (42, 101, 50, 101, 57, 101),
            (58, 90, 42, 85, 40.5, 79),
            (40, 73, 52, 70, 50, 66.5),
        )
        trait(eau, "#C9B98F", 1.5)
        remplir(eau, degrade(0, 66, 0, 100, "#A9DCE8", "#4FA6C4", "#1F6E96"))
        alea = random.Random(71)
        painter.save()
        painter.setClipPath(eau, Qt.ClipOperation.IntersectClip)
        for _ in range(140 if fin else 45):
            x, y = alea.uniform(28, 58), alea.uniform(68, 100)
            l = alea.uniform(1, 3.5)
            trait(
                arc(x, y, x + l / 2, y - 0.6, x + l, y),
                rgba(alea.choice(("#FFFFFF", "#DDF4FA", "#14546F")), 150),
                0.25,
            )
        painter.restore()
        for x, y, rx in (
            (33, 82, 1.5),
            (43.5, 87, 1.1),
            (37, 96, 1.8),
            (52.5, 97, 1.3),
            (31.5, 75, 1.0),
        ):
            ovale(x, y + 0.5, rx + 0.8, rx * 0.45, rgba("#FFFFFF", 170))
            ovale(x, y, rx, rx * 0.65, "#8C8578")
            ovale(x - rx * 0.25, y - rx * 0.2, rx * 0.55, rx * 0.3, "#C3BCAE")

    def truite(x, y):
        painter.save()
        painter.translate(x, y)
        painter.rotate(-28)
        corps = courbe(
            (-3.2, 0),
            (-1.5, -1.7, 1.8, -1.5, 3.4, -0.1),
            (1.8, 1.3, -1.5, 1.4, -3.2, 0),
        )
        remplir(poly((-2.9, 0), (-4.8, -1.4), (-4.2, 0), (-4.8, 1.3)), "#8A7A45")
        remplir(corps, degrade(0, -1.4, 0, 1.2, "#5E6B3A", "#C9B86A", "#F3E9C4"))
        trait(corps, "#3E4524", 0.18)
        if detail:
            for px, py in (
                (-1.6, -0.3),
                (-0.5, 0.1),
                (0.6, -0.4),
                (1.3, 0.2),
                (-1.0, -0.8),
            ):
                disque(px, py, 0.2, "#B03A2E")
        disque(2.5, -0.4, 0.3, "#111111")
        painter.restore()
        for dx, dy, r in ((-3.5, 3.2, 0.45), (-1.8, 4.0, 0.3), (-4.8, 2.0, 0.28)):
            disque(x + dx, y + dy, r, "#E8F8FF")
        trait(
            arc(x - 6, y + 3.8, x - 3, y + 5.6, x, y + 3.8), rgba("#FFFFFF", 200), 0.35
        )

    # 1.7 -- Pont de la Margineda ----------------------------------------------

    def pont():
        corps = QPainterPath(QPointF(16, 77.5))
        corps.quadTo(QPointF(36, 56), QPointF(56, 75.5))
        corps.lineTo(56, 78)
        corps.lineTo(46.5, 80.5)
        corps.quadTo(QPointF(36, 58), QPointF(26, 80.5))
        corps.lineTo(16, 80)
        corps.closeSubpath()
        ovale(36, 80.5, 11, 1.3, rgba("#0D3A50", 100))
        remplir(corps, degrade(0, 66, 0, 80, "#D6C29C", "#A68F6C"))
        maconnerie(corps, 5, ("#8D775A", "#D9C7A3", "#B39B76", "#77654C"))
        trait(corps, "#5C4A33", 0.3)
        # Claveaux de l'arche
        voute = arc(26, 80.5, 36, 58, 46.5, 80.5)
        trait(voute, "#E3D2AD", 1.7)
        if detail:
            for i in range(1, 26):
                p = voute.pointAtPercent(i / 26)
                a = math.radians(-voute.angleAtPercent(i / 26))
                nx, ny = -math.sin(a) * 0.85, math.cos(a) * 0.85
                ligne(p.x() - nx, p.y() - ny, p.x() + nx, p.y() + ny, "#6B573C", 0.18)
        # Tablier et parapet
        tablier = arc(16, 77.5, 36, 56, 56, 75.5)
        trait(tablier, "#7A6548", 1.5)
        trait(tablier.translated(0, -0.5), "#E9DAB8", 0.55)
        for x, y in ((19, 80), (23.5, 81), (48.5, 80.5), (53.5, 78.5)):
            ovale(x, y, 2.6, 1.3, "#7E776A")
            ovale(x - 0.5, y - 0.4, 1.4, 0.6, "#B7B0A0")

    # 1.8 -- Église Sant Joan de Caselles --------------------------------------

    def eglise():
        ovale(74, 78.5, 20, 2.4, rgba("#22401A", 110))
        lauze, lauze_sombre = "#4A5563", "#333C47"
        teintes = ("#8F775A", "#C9B08A", "#A88F6C", "#6F5B44")

        def mur(path, graine, haut="#CFB78F", bas="#A58C68"):
            zone = path.boundingRect()
            remplir(path, degrade(0, zone.top(), 0, zone.bottom(), haut, bas))
            maconnerie(path, graine, teintes, 1.15)
            trait(path, "#5C4A33", 0.28)

        def toit(path):
            remplir(path, lauze)
            zone = path.boundingRect()
            if detail:
                painter.save()
                painter.setClipPath(path, Qt.ClipOperation.IntersectClip)
                y, rang = zone.top() + 0.8, 0
                while y < zone.bottom():
                    ligne(zone.left(), y, zone.right(), y, lauze_sombre, 0.22)
                    x = zone.left() + (rang % 2) * 0.6
                    while x < zone.right():
                        ligne(x, y - 0.9, x, y, rgba("#8D99A8", 140), 0.14)
                        x += 1.2
                    y += 0.95
                    rang += 1
                painter.restore()
            trait(path, "#222932", 0.35)

        # Abside semi-circulaire
        mur(rect(58.5, 68, 5.5, 10), 80, "#D8C29B", "#8F785A")
        toit(poly((58, 68.3), (63.5, 63.5), (64.5, 68.3)))
        mur(baie(61.2, 74.8, 1.1, 3.2), 81, "#2B1D12", "#2B1D12")
        # Nef
        mur(poly((63, 78), (63, 66), (77, 66), (77, 78)), 82)
        toit(poly((61.8, 66.4), (65.5, 59.5), (78, 59.5), (78, 66.4)))
        # Porche à piliers
        remplir(rect(63.8, 71, 11.6, 7), "#4A3526")
        remplir(baie(69.6, 78, 3.0, 5.6), "#2A1A0E")
        for x in (64.2, 67.0, 72.2, 75.0):
            remplir(rect(x - 0.45, 71, 0.9, 7), "#8A5F3C")
            ligne(x - 0.2, 71.2, x - 0.2, 77.8, "#C08F62", 0.18)
        toit(poly((62.8, 71.6), (64.6, 68.4), (74.6, 68.4), (76.4, 71.6)))
        # Clocher lombard : face et côté à l'ombre
        face = rect(76, 46, 9, 32)
        cote = poly((85, 46), (87.8, 47.2), (87.8, 77), (85, 78))
        mur(face, 83, "#DCC69E", "#A99070")
        mur(cote, 84, "#9C8564", "#6E5B43")
        for y in (55.5, 64.5, 46.8):
            ligne(75.7, y, 85.2, y, "#EBDAB5", 0.7)
            ligne(85.2, y, 87.9, y + 0.9, "#A8926F", 0.6)
            if detail:
                for i in range(7):
                    x = 76.2 + i * 1.25
                    trait(
                        arc(x, y + 1.7, x + 0.62, y + 0.1, x + 1.25, y + 1.7),
                        "#6B573C",
                        0.25,
                    )
        # Baies géminées des trois étages
        for y, h in ((54, 4.6), (63, 4.6), (72.5, 4.2)):
            for x in (78.9, 82.1):
                trait(baie(x, y, 2.0, h), "#EBDAB5", 0.5)
                remplir(baie(x, y, 2.0, h), "#24170D")
            ligne(80.5, y - h + 1.2, 80.5, y, "#EBDAB5", 0.55)
            remplir(baie(86.4, y + 0.3, 1.1, h - 0.6), "#1B1109")
        # Toit pyramidal et croix
        toit(poly((74.8, 46.4), (81.3, 37.5), (86, 46.4)))
        remplir(poly((81.3, 37.5), (86, 46.4), (89, 47.3)), lauze_sombre)
        ligne(81.3, 37.8, 81.3, 33.2, "#2A2A2A", 0.55)
        ligne(79.9, 34.6, 82.7, 34.6, "#2A2A2A", 0.55)

    # 1.9 -- Faune -------------------------------------------------------------

    def gypaete(x, y):
        """Gypaète barbu en vol plané."""
        painter.save()
        painter.translate(x, y)
        painter.rotate(-7)
        for s in (-1, 1):
            aile = courbe(
                (s * 1.0, -0.8),
                (s * 5, -3.4, s * 9, -3.6, s * 14, -2.0),
                (s * 11, -1.0, s * 7, 0.6, s * 1.0, 1.4),
            )
            remplir(aile, "#2F3138")
            for i in range(5):
                ligne(
                    s * (11.5 + i * 0.3),
                    -2.4 + i * 0.3,
                    s * (15.2 - i * 0.7),
                    -2.6 + i * 0.85,
                    "#2F3138",
                    0.45,
                )
            if detail:
                for i in range(6):
                    px = s * (2.5 + i * 1.5)
                    ligne(px, -1.9, px + s * 1.0, -0.2 - (i * 0.1), "#6B6F7A", 0.22)
        remplir(poly((-1.1, 0.8), (0, 6.2), (1.1, 0.8)), "#4A4C55")
        ovale(0, 0, 1.4, 2.5, "#D98E3F")
        ovale(0, -0.3, 0.8, 1.6, "#F0B870")
        disque(0, -2.8, 1.05, "#F6E2BC")
        ligne(-0.9, -3.0, -0.1, -2.9, "#151515", 0.35)
        remplir(poly((-0.7, -3.4), (-1.9, -3.1), (-0.8, -2.5)), "#3A3A3A")
        ligne(-0.8, -2.3, -0.9, -1.5, "#151515", 0.3)
        painter.restore()

    def isard(x, y):
        """Isard des Pyrénées dressé sur son rocher."""
        painter.save()
        painter.translate(x, y)
        painter.scale(0.85, 0.85)
        rocher = poly(
            (-9, 4.5),
            (-7.5, 0.5),
            (-4, -0.8),
            (1, 0.2),
            (5, -0.6),
            (8, 2),
            (9.5, 4.8),
            (2, 6),
            (-4, 5.6),
        )
        remplir(rocher, degrade(0, -1, 0, 6, "#B9B4A8", "#6E695F"))
        for a, b in (
            ((-4, -0.8), (-2, 5)),
            ((5, -0.6), (4, 3)),
            ((-7.5, 0.5), (-5, 3)),
        ):
            ligne(*a, *b, "#57534B", 0.25)
        pelage, sombre = "#8B5A32", "#4A2E1A"
        for hx, bx in ((-3.6, -4.4), (-2.2, -2.0), (3.0, 2.6), (4.4, 5.0)):
            trait(arc(hx, -6, (hx + bx) / 2 + 0.5, -3, bx, 0), sombre, 0.95)
            ligne(bx - 0.4, 0.15, bx + 0.3, 0.15, "#17100A", 0.7)
        ovale(0.4, -7.0, 5.2, 2.9, pelage, -4)
        ovale(4.6, -7.6, 1.5, 1.9, "#E9DDC4", 10)
        ovale(0.2, -5.6, 3.6, 1.1, "#B98D60")
        remplir(poly((5.2, -8.6), (7.0, -8.0), (5.6, -7.2)), sombre)
        # Cou et tête tournés vers la gauche
        remplir(
            poly(
                (-4.8, -8.0), (-6.6, -12.4), (-4.0, -12.8), (-1.6, -8.8), (-3.4, -5.8)
            ),
            pelage,
        )
        for s, dx in ((0, 0), (1, 1.1)):
            trait(
                courbe(
                    (-5.7 + dx, -13.6),
                    (-5.9 + dx, -16.4, -5.4 + dx, -17.4, -4.3 + dx, -16.4),
                    ferme=False,
                ),
                "#1C140E",
                0.5 - s * 0.08,
            )
        remplir(poly((-4.6, -13.4), (-2.6, -15.0), (-3.9, -12.4)), sombre)
        tete = courbe(
            (-4.0, -13.0),
            (-5.0, -14.6, -6.6, -14.0, -7.2, -12.8),
            (-8.4, -11.4, -9.0, -10.6, -8.2, -10.0),
            (-6.8, -10.0, -5.0, -11.0, -4.0, -13.0),
        )
        remplir(tete, "#F1E6CF")
        trait(arc(-5.3, -13.6, -6.4, -12.0, -8.5, -10.6), sombre, 0.85)
        disque(-6.2, -12.5, 0.36, "#000000")
        disque(-6.3, -12.62, 0.11, "#FFFFFF")
        disque(-8.3, -10.4, 0.32, "#17100A")
        painter.restore()

    def marmotte(x, y):
        painter.save()
        painter.translate(x, y)
        ovale(0.5, 1.0, 6.5, 2.2, "#77726A")
        ovale(-0.6, 0.4, 4.2, 1.2, "#ABA598")
        ovale(3.0, -0.8, 2.4, 0.9, "#6B4524", 18)
        ovale(0.4, -3.6, 2.8, 4.1, "#9A6B3C", 8)
        ovale(-0.4, -3.0, 1.7, 2.8, "#D9B078", 8)
        disque(-0.5, -8.0, 2.3, "#9A6B3C")
        for dx in (-2.0, 1.1):
            disque(-0.5 + dx, -9.9, 0.7, "#7A4F2A")
            disque(-0.5 + dx, -9.9, 0.3, "#D9B078")
        ovale(-0.8, -7.3, 1.5, 1.1, "#E8CDA0")
        for dx in (-1.5, 0.2):
            disque(dx - 0.2, -8.7, 0.34, "#140C06")
            disque(dx - 0.3, -8.8, 0.11, "#FFFFFF")
        ovale(-0.8, -7.8, 0.55, 0.38, "#3A2414")
        remplir(rect(-1.15, -7.0, 0.7, 0.75), "#FFFDF0")
        if detail:
            for s in (-1, 1):
                for k in (-0.4, 0.2):
                    ligne(
                        -0.8 + s * 0.8, -7.4, -0.8 + s * 3.0, -7.4 + k, "#3A2414", 0.1
                    )
        # Pattes avant et arrière
        for dx in (-1.5, 0.6):
            ovale(dx, -3.6, 0.6, 1.3, "#7A4F2A", 14)
            ovale(dx - 0.3, -0.2, 1.1, 0.55, "#5E3B1E")
        painter.restore()

    # 1.10 -- Flore ------------------------------------------------------------

    def grandalla(x, y, r, angle=0):
        """Narcisse des poètes, fleur nationale de l'Andorre."""
        trait(arc(x, y, x - 0.8, y + 2.5, x + 0.2, y + 5.5), "#3D6E28", 0.45)
        for s in (-1, 1):
            trait(
                arc(x + 0.2, y + 6, x + s * 1.0, y + 3, x + s * 2.6, y + 1.8),
                "#4F8A32",
                0.6,
            )
        for i in range(6):
            a = math.radians(angle + i * 60)
            px, py = math.cos(a), math.sin(a)
            petale = courbe(
                (x, y),
                (
                    x + (px - py * 0.7) * r * 0.7,
                    y + (py + px * 0.7) * r * 0.7,
                    x + px * r,
                    y + py * r,
                    x + px * r * 1.12,
                    y + py * r * 1.12,
                ),
                (
                    x + px * r,
                    y + py * r,
                    x + (px + py * 0.7) * r * 0.7,
                    y + (py - px * 0.7) * r * 0.7,
                    x,
                    y,
                ),
            )
            remplir(petale, "#FFFDF4" if i % 2 else "#EEF0EC")
            if detail:
                trait(petale, rgba("#8C9A90", 170), 0.12)
                ligne(
                    x,
                    y,
                    x + px * r * 0.75,
                    y + py * r * 0.75,
                    rgba("#B8C4BA", 160),
                    0.11,
                )
        disque(x, y, r * 0.38, "#D9261C")
        disque(x, y, r * 0.30, "#FFD21E")
        disque(x, y, r * 0.12, "#8AA83A")

    def gentiane(x, y, e):
        ligne(x, y, x, y + 2.4 * e, "#3D6E28", 0.4 * e)
        for dx, a in ((-0.9, -24), (0.9, 24), (0, 0)):
            ovale(
                x + dx * e,
                y - abs(dx) * -0.3,
                0.6 * e,
                1.5 * e,
                "#1F46C8" if dx else "#2F63E8",
                a,
            )
        ligne(x, y - 0.9 * e, x, y + 0.8 * e, "#A9C4FF", 0.18 * e)

    def fleurs():
        alea = random.Random(55)
        if detail:
            for _ in range(70 if fin else 25):
                x, y = alea.uniform(2, 98), alea.uniform(83, 99)
                if 33 < x < 57:
                    continue
                couleur = alea.choice(("#FFE04A", "#FFFFFF", "#D977C8", "#FFE04A"))
                r = alea.uniform(0.3, 0.6)
                disque(x, y, r, couleur)
                disque(x, y, r * 0.35, "#C77C12")
        for x, y, e in (
            (24, 88, 1.0),
            (27.5, 90.5, 0.85),
            (60, 94.5, 1.1),
            (80, 87, 0.9),
            (4, 89, 0.8),
        ):
            gentiane(x, y, e)
        for x, y, r, a in (
            (8, 92.5, 2.9, 10),
            (13.5, 95.5, 2.5, 35),
            (27, 95, 2.7, 0),
            (58.5, 89, 2.0, 20),
            (74, 94.5, 2.8, 5),
            (80.5, 92, 2.3, 40),
            (87.5, 95.5, 2.9, 15),
            (94, 90.5, 2.2, 28),
        ):
            grandalla(x, y, r, a)

    # 1.11 -- Composition ------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipPath(rect(0, 0, 100, 100, 3), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        # drapeau()
        sommets()
        versants()
        telecabine()
        prairie()
        borde(6, 73, 0.95)
        borde(51, 68.5, 0.55)
        riviere()
        pont()
        eglise()
        # Grands pins de premier plan
        pin(3.5, 84, 27, "#143826", "#2E5C3C")
        pin(11, 82, 15, "#1B452E", "#376A44")
        pin(95.5, 85, 30, "#143826", "#2E5C3C")
        truite(46, 91)
        marmotte(18.5, 86)
        isard(67, 91.5)
        fleurs()
        gypaete(55, 14)
    finally:
        painter.restore()
