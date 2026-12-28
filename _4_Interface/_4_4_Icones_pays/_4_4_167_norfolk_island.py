################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.167 – Île Norfolk                                                        #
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


def draw_norfolk_island_icon(
    painter: QPainter,
    centre: QPointF,
    taille: float,
):
    """
    Lagon d'Emily Bay derrière son récif, îles Nepean et Phillip au large,
    bâtiments géorgiens et ruines de Kingston, jetée de pierre, pins de
    Norfolk (dont le Lone Pine), vaches, sternes blanches, perruche verte sur une branche de chêne blanc,
    tortue et hibiscus de Phillip Island.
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

    def semer(path, graine, nb, dessin):
        """Appelle dessin(x, y, alea) sur des points à l'intérieur de path."""
        if not detail:
            return
        alea = random.Random(graine)
        zone = path.boundingRect()
        painter.save()
        painter.setClipPath(path, Qt.ClipOperation.IntersectClip)
        for _ in range(nb if fin else nb // 3):
            dessin(
                alea.uniform(zone.left(), zone.right()),
                alea.uniform(zone.top(), zone.bottom()),
                alea,
            )
        painter.restore()

    # 1.2 -- Ciel --------------------------------------------------------------

    def ciel():
        remplir(
            rect(0, 0, 100, 45),
            degrade(0, 40, "#2569B0", "#5BA3D9", "#A5D4EE", "#E9F5F3"),
        )
        halo = QRadialGradient(QPointF(41, 9), 22)
        halo.setColorAt(0, rgba("#FFF4C2", 200))
        halo.setColorAt(1, rgba("#FFF4C2", 0))
        disque(41, 9, 22, halo)
        disque(41, 9, 4.6, degrade(4, 14, "#FFFEF4", "#FFDD7A"))
        for x, y, e, graine in (
            (30, 30, 1.0, 3),
            (70, 24, 0.9, 5),
            (48, 36, 0.6, 7),
            (6, 34, 0.7, 9),
        ):
            alea = random.Random(graine)
            nuage = QPainterPath()
            nuage.setFillRule(Qt.FillRule.WindingFill)
            for i in range(6):
                r = (3.6 - abs(i - 2.5) * 0.7 + alea.uniform(-0.2, 0.8)) * e
                nuage.addEllipse(QPointF(x + (i - 2.5) * 2.7 * e, y - r * 0.4), r, r)
            nuage = nuage.simplified().intersected(rect(x - 15, y - 12, 30, 12.3))
            remplir(
                nuage, degrade(y - 5 * e, y, rgba("#FFFFFF", 245), rgba("#D3E6F4", 205))
            )

    # 1.3 -- Océan, récif et lagon ---------------------------------------------

    def ocean():
        remplir(rect(0, 40, 100, 40), degrade(40, 54, "#0D4C86", "#12679E", "#1687AE"))
        alea = random.Random(2)
        if detail:
            for _ in range(160 if fin else 60):
                x, y = alea.uniform(0, 100), alea.uniform(40.4, 50)
                l = 0.4 + (y - 40) * 0.2
                ligne(
                    x,
                    y,
                    x + l,
                    y,
                    rgba(alea.choice(("#BFE4F2", "#083A66", "#5FB0D4")), 150),
                    0.18,
                )

    def iles():
        # Nepean : îlot bas de roche claire
        nepean = poly(
            (40, 42), (42, 39.6), (44.5, 39.9), (46, 38.8), (49.5, 40.2), (52, 42)
        )
        remplir(nepean, degrade(38.8, 42, "#E6CFA4", "#A98E6A"))
        ligne(42.3, 39.7, 49, 39.9, "#8A9A62", 0.35)
        # Phillip : falaises ocre et rouges, érosion
        phillip = poly(
            (59, 42),
            (61, 37),
            (63.5, 35.5),
            (65, 31.5),
            (68.5, 30),
            (71, 33),
            (74, 29),
            (77, 31.5),
            (79, 35),
            (83, 36),
            (86, 42),
        )
        remplir(phillip, degrade(29, 42, "#C9784A", "#D99A5B", "#8E5A45"))
        painter.save()
        painter.setClipPath(phillip, Qt.ClipOperation.IntersectClip)
        remplir(
            poly(
                (64, 32),
                (68.5, 29),
                (71, 33),
                (74, 28),
                (78, 32),
                (80, 35.5),
                (74, 33.5),
                (71, 35),
                (68, 32.5),
            ),
            "#5E7C4A",
        )
        alea = random.Random(17)
        for _ in range(45 if detail else 12):
            x, y = alea.uniform(60, 85), alea.uniform(32, 40)
            ligne(
                x,
                y,
                x + alea.uniform(-1, 1),
                y + alea.uniform(1.5, 4),
                rgba(alea.choice(("#7A3F2E", "#F0C27E", "#A6503A")), 170),
                0.35,
            )
        painter.restore()
        for x1, x2 in ((39.5, 52.5), (58.5, 86.5)):
            ligne(x1, 42.1, x2, 42.1, rgba("#FFFFFF", 190), 0.45)

    def lagon():
        eau = courbe(
            (0, 52),
            (20, 49.5, 40, 51.5, 55, 50),
            (72, 48.5, 88, 51, 100, 49.5),
            (100, 60, 100, 75, 100, 90),
            (60, 95, 30, 90, 0, 80),
        )
        remplir(eau, degrade(50, 76, "#1496B4", "#24BFC4", "#63DCCB", "#B5F0DC"))

        # Patates de corail vues à travers l'eau
        alea = random.Random(5)
        for _ in range(16):
            x, y = alea.uniform(36, 96), alea.uniform(53, 68)
            for _ in range(5 if detail else 2):
                ovale(
                    x + alea.uniform(-3, 3),
                    y + alea.uniform(-0.8, 0.8),
                    alea.uniform(0.7, 2.4),
                    alea.uniform(0.3, 0.9),
                    rgba(alea.choice(("#0F6E78", "#2F7F62", "#6D6A8E")), 85),
                )
        # Reflets
        semer(
            eau,
            8,
            260,
            lambda x, y, a: trait(
                arc(x, y, x + 1.1, y - 0.5, x + 2.2, y),
                rgba("#FFFFFF", a.randint(50, 130)),
                0.2,
            ),
        )

        # Récif : houle blanche qui ferme le lagon
        alea = random.Random(9)
        x = -1.0
        while x < 101:
            y = 50.6 + math.sin(x * 0.11) * 0.8
            ovale(x, y + 0.35, alea.uniform(1.0, 2.4), 0.45, rgba("#8FE0DC", 210))
            ovale(x, y, alea.uniform(0.8, 2.2), alea.uniform(0.25, 0.65), "#FFFFFF")
            if fin:
                for _ in range(3):
                    disque(
                        x + alea.uniform(-1.5, 1.5),
                        y - alea.uniform(0.3, 1.2),
                        alea.uniform(0.1, 0.28),
                        "#FFFFFF",
                    )
            x += alea.uniform(1.4, 2.8)

    def tortue(x, y, e):
        painter.save()
        painter.translate(x, y)
        painter.rotate(-18)
        painter.scale(e, e)
        ovale(0.4, 1.8, 3.6, 1.6, rgba("#0B5560", 70))
        for dx, dy, a in (
            (1.8, -2.1, -52),
            (1.8, 2.1, 52),
            (-2.6, -1.4, 35),
            (-2.6, 1.4, -35),
        ):
            ovale(dx, dy, 1.7 if dx > 0 else 1.0, 0.55, "#4E6B3C", a)
        disque(3.9, 0, 1.0, "#5F7F45")
        disque(4.3, -0.4, 0.2, "#101810")
        ovale(0, 0, 3.0, 2.2, "#6E4F25")
        ovale(0, 0, 2.6, 1.8, "#9A7432")
        if detail:
            for dx in (-1.4, 0, 1.4):
                trait(rect(dx - 0.65, -0.65, 1.3, 1.3, 0.45), "#5A3E1C", 0.18)
                ligne(dx, -0.7, dx, -1.8, "#5A3E1C", 0.15)
                ligne(dx, 0.7, dx, 1.8, "#5A3E1C", 0.15)
        painter.restore()

    def poissons():
        if not detail:
            return
        alea = random.Random(41)
        for cx, cy in ((48, 68), (86, 66)):
            for _ in range(7):
                x, y = cx + alea.uniform(-4, 4), cy + alea.uniform(-1.8, 1.8)
                ovale(x, y, 0.65, 0.25, rgba("#0E4656", 170))
                remplir(
                    poly((x - 0.5, y), (x - 1.1, y - 0.35), (x - 1.1, y + 0.35)),
                    rgba("#0E4656", 170),
                )

    # 1.4 -- Pins de Norfolk ---------------------------------------------------

    def araucaria(x, y, h, graine, sombre="#143D2C", moyen="#22603A", clair="#5C9A4C"):
        """Araucaria heterophylla : verticilles réguliers, rameaux dressés."""
        alea = random.Random(graine)
        tronc = poly(
            (x - h * 0.026, y),
            (x - h * 0.003, y - h * 0.96),
            (x + h * 0.003, y - h * 0.96),
            (x + h * 0.026, y),
        )
        remplir(tronc, "#5A3E2B")
        ligne(x - h * 0.008, y - 0.3, x - h * 0.001, y - h * 0.8, "#9A7658", h * 0.006)

        if h < 12:
            # Arbre lointain : silhouette nette, étage par étage
            for i in range(7):
                t = i / 7
                yy = y - h * 0.16 - t * h * 0.74
                d = h * 0.27 * (1 - t) + h * 0.05
                etage = courbe(
                    (x - d, yy - d * 0.35),
                    (x - d * 0.6, yy + d * 0.25, x - d * 0.2, yy, x, yy + h * 0.01),
                    (x + d * 0.2, yy, x + d * 0.6, yy + d * 0.25, x + d, yy - d * 0.35),
                    (
                        x + d * 0.5,
                        yy - h * 0.04,
                        x + d * 0.2,
                        yy - h * 0.08,
                        x,
                        yy - h * 0.11,
                    ),
                    (
                        x - d * 0.2,
                        yy - h * 0.08,
                        x - d * 0.5,
                        yy - h * 0.04,
                        x - d,
                        yy - d * 0.35,
                    ),
                )
                remplir(etage, sombre)
                trait(
                    arc(
                        x - d * 0.85,
                        yy - d * 0.27,
                        x - d * 0.3,
                        yy - d * 0.05,
                        x,
                        yy - h * 0.07,
                    ),
                    moyen,
                    h * 0.022,
                )
            ligne(x, y - h * 0.88, x, y - h, sombre, h * 0.035)
            return

        nb = max(8, min(14, int(h / 2.6)))
        for i in range(nb):
            t = i / nb
            yy = y - h * 0.15 - t * h * 0.78
            rayon = h * 0.27 * (1 - t) ** 0.9 + h * 0.028
            # Sept branches autour du tronc, de l'arrière vers l'avant
            angles = [k * 2 * math.pi / 7 + i * 0.47 for k in range(7)]
            for a in sorted(angles, key=math.sin):
                dx, prof = math.cos(a), math.sin(a)
                long_ = rayon * alea.uniform(0.9, 1.08)
                creux = prof * long_ * 0.17
                branche = arc(
                    x,
                    yy,
                    x + dx * long_ * 0.65,
                    yy + creux + long_ * 0.13,
                    x + dx * long_,
                    yy + creux - long_ * 0.17,
                )
                fond = sombre if prof < 0.2 else moyen
                trait(branche, sombre, h * 0.022)
                n = 11 if fin else 6
                for k in range(1, n + 1):
                    u = k / n
                    pt = branche.pointAtPercent(u)
                    lg = h * 0.033 * (1.15 - u * 0.45) * (1 - t * 0.3)
                    bout = (pt.x() + dx * lg * 0.55, pt.y() - lg)
                    touffe_ = arc(
                        pt.x() - dx * lg * 0.2,
                        pt.y() + lg * 0.15,
                        pt.x() + dx * lg * 0.75,
                        pt.y() - lg * 0.15,
                        *bout
                    )
                    trait(touffe_, fond, lg * 0.55)
                    if detail and prof > -0.4:
                        trait(
                            touffe_.translated(0, -lg * 0.12),
                            clair if prof > 0.3 else moyen,
                            lg * 0.2,
                        )
        # Flèche terminale
        ligne(x, y - h * 0.9, x, y - h, sombre, h * 0.015)
        for k in range(4):
            yy = y - h * (0.915 + k * 0.02)
            for s_ in (-1, 1):
                trait(
                    arc(
                        x,
                        yy,
                        x + s_ * h * 0.015,
                        yy,
                        x + s_ * h * (0.028 - k * 0.004),
                        yy - h * 0.022,
                    ),
                    moyen,
                    h * 0.009,
                )

    # 1.5 -- Colline, côte et plage --------------------------------------------

    def colline():
        relief = courbe(
            (0, 29),
            (8, 30, 13, 38, 21, 40),
            (29, 42, 34, 50, 45, 55),
            (40, 66, 20, 68, 0, 68),
        )
        remplir(relief, degrade(30, 62, "#4F8049", "#6FA04E"))
        alea = random.Random(23)
        points = []
        for _ in range(85 if fin else 40):
            x, y = alea.uniform(0, 42), alea.uniform(31, 56)
            if relief.contains(QPointF(x, y)):
                points.append((x, y))
        for i, (x, y) in enumerate(sorted(points, key=lambda p: p[1])):
            araucaria(x, y + 2, 5.0 + alea.uniform(0, 4.0), i, "#1D4C35", "#3B754A")

    def pointe_droite():
        roche = courbe(
            (73, 62),
            (76, 57, 80, 56, 84, 55),
            (89, 52, 95, 53, 100, 50),
            (100, 55, 100, 66, 100, 72),
            (90, 70, 80, 66, 73, 62),
        )
        remplir(roche, degrade(52, 70, "#8E7A66", "#54463A"))
        herbe = courbe(
            (76, 59),
            (80, 55, 87, 53, 91, 53),
            (95, 52, 98, 51, 100, 50),
            (100, 56, 100, 60, 100, 62),
            (92, 58, 84, 62, 76, 59),
        )
        remplir(herbe, "#5F9444")
        semer(
            roche,
            12,
            90,
            lambda x, y, a: ligne(
                x, y, x + a.uniform(1.0, 2.8), y - a.uniform(0.0, 0.6), "#3D322A", 0.22
            ),
        )
        for x, y, r in ((74, 62.5, 1.6), (77.5, 65, 1.1), (84, 67.5, 1.4)):
            ovale(x, y + r * 0.5, r * 1.6, r * 0.4, rgba("#FFFFFF", 200))
            ovale(x, y, r, r * 0.7, "#5E5046")
        araucaria(96, 56, 17, 71)
        araucaria(87, 57, 37, 72)  # le « Lone Pine »

    def plage_et_pre():
        sable = courbe(
            (0, 67),
            (22, 65, 40, 68, 52, 74),
            (66, 80, 80, 71, 100, 64),
            (100, 80, 100, 90, 100, 100),
            (60, 100, 30, 100, 0, 100),
        )
        remplir(sable, degrade(65, 85, "#FFF0C9", "#EBCF94"))
        ecume = courbe(
            (0, 67), (22, 65, 40, 68, 52, 74), (66, 80, 80, 71, 100, 64), ferme=False
        )
        trait(ecume, "#FFFFFF", 0.8)
        trait(ecume.translated(0, -1.3), rgba("#FFFFFF", 130), 0.35)
        semer(
            sable,
            14,
            700,
            lambda x, y, a: disque(
                x, y, a.uniform(0.1, 0.3), a.choice(("#C9A96E", "#FFF8E2", "#B39567"))
            ),
        )

        pre = courbe(
            (0, 71),
            (22, 69, 38, 73, 50, 79),
            (66, 86, 82, 76, 100, 69),
            (100, 80, 100, 90, 100, 100),
            (60, 100, 30, 100, 0, 100),
        )
        remplir(pre, degrade(69, 100, "#9CC456", "#6FA23C", "#47782A"))
        semer(
            pre,
            16,
            1100,
            lambda x, y, a: ligne(
                x,
                y,
                x + a.uniform(-0.6, 0.6),
                y - 0.5 - max(0, y - 70) * 0.06,
                a.choice(("#C3DB6E", "#3D6A22", "#86B546")),
                0.2,
            ),
        )

    # 1.6 -- Kingston ----------------------------------------------------------

    def appareil(path, graine, ombre=False):
        """Pierres de taille en assises régulières (calcarénite blonde)."""
        if not detail:
            return
        alea = random.Random(graine)
        zone = path.boundingRect()
        teintes = (
            ("#9B7B50", "#B69363", "#7F6340")
            if ombre
            else ("#E7CB93", "#F4DFAE", "#D3B077", "#C7A570")
        )
        painter.save()
        painter.setClipPath(path, Qt.ClipOperation.IntersectClip)
        yy, rang = zone.top(), 0
        while yy < zone.bottom():
            xx = zone.left() - (rang % 2) * 0.9
            while xx < zone.right():
                l = alea.uniform(1.4, 2.3)
                remplir(rect(xx, yy, l - 0.14, 0.86), alea.choice(teintes))
                if fin:
                    ligne(
                        xx + 0.1,
                        yy + 0.08,
                        xx + l - 0.3,
                        yy + 0.08,
                        rgba("#FFF6DC", 110),
                        0.1,
                    )
                xx += l
            yy += 1.0
            rang += 1
        painter.restore()

    def fenetre(cx_, bas, l=2.1, h=3.2):
        """Fenêtre à guillotine géorgienne à petits carreaux."""
        remplir(rect(cx_ - l / 2 - 0.35, bas - h - 0.65, l + 0.7, 0.55), "#F8E9C2")
        remplir(rect(cx_ - l / 2 - 0.2, bas - h - 0.15, l + 0.4, h + 0.3), "#FFFDF4")
        vitre = QLinearGradient(cx_ - l / 2, bas - h, cx_ + l / 2, bas)
        vitre.setColorAt(0, QColor("#8DBBD6"))
        vitre.setColorAt(0.5, QColor("#2C4A66"))
        vitre.setColorAt(1, QColor("#1B3048"))
        remplir(rect(cx_ - l / 2, bas - h, l, h), vitre)
        if detail:
            for k in (-1, 1):
                ligne(cx_ + k * l / 6, bas - h, cx_ + k * l / 6, bas, "#FFFDF4", 0.11)
            for k in (1, 3):
                yy = bas - h + h * k / 4
                ligne(cx_ - l / 2, yy, cx_ + l / 2, yy, "#FFFDF4", 0.11)
        ligne(cx_ - l / 2, bas - h / 2, cx_ + l / 2, bas - h / 2, "#FFFDF4", 0.28)
        remplir(rect(cx_ - l / 2 - 0.4, bas + 0.1, l + 0.8, 0.4), "#FFF1CC")

    def porte(cx_, bas, l=2.4, h=4.2):
        """Porte à panneaux surmontée d'une imposte en éventail."""
        cadre_ = QPainterPath(QPointF(cx_ - l / 2 - 0.35, bas))
        cadre_.lineTo(cx_ - l / 2 - 0.35, bas - h + l / 2)
        cadre_.arcTo(
            QRectF(cx_ - l / 2 - 0.35, bas - h - 0.35, l + 0.7, l + 0.7), 180, -180
        )
        cadre_.lineTo(cx_ + l / 2 + 0.35, bas)
        cadre_.closeSubpath()
        remplir(cadre_, "#FFFDF4")
        imposte = QPainterPath(QPointF(cx_, bas - h + l / 2))
        imposte.arcTo(QRectF(cx_ - l / 2, bas - h, l, l), 180, -180)
        imposte.closeSubpath()
        remplir(imposte, "#2C4A66")
        for a in (45, 90, 135):
            ligne(
                cx_,
                bas - h + l / 2,
                cx_ + math.cos(math.radians(a)) * l / 2,
                bas - h + l / 2 - math.sin(math.radians(a)) * l / 2,
                "#FFFDF4",
                0.13,
            )
        remplir(rect(cx_ - l / 2, bas - h + l / 2 + 0.2, l, h - l / 2 - 0.2), "#1F5C55")
        if detail:
            for dx in (-l * 0.27, l * 0.07):
                for yy, hh in ((bas - 2.6, 1.0), (bas - 1.35, 1.0)):
                    trait(rect(cx_ + dx, yy, l * 0.2, hh), "#8FC0B4", 0.1)
        disque(cx_ + l * 0.3, bas - 1.5, 0.17, "#E8C04A")

    def toiture(path, couleur, x1, x2, y1, y2, pente=0.0):
        """Pan de toit en tôle nervurée."""
        remplir(path, degrade(y1, y2, QColor(couleur).lighter(128).name(), couleur))
        if detail:
            painter.save()
            painter.setClipPath(path, Qt.ClipOperation.IntersectClip)
            xx = x1 - 6
            while xx < x2 + 6:
                ligne(xx + pente, y1 - 1, xx, y2 + 1, rgba("#FFFFFF", 80), 0.16)
                ligne(
                    xx + pente + 0.3,
                    y1 - 1,
                    xx + 0.3,
                    y2 + 1,
                    rgba("#000000", 70),
                    0.16,
                )
                xx += 1.05
            painter.restore()
        trait(path, "#3B211B", 0.22)

    def maison(x, y, l, h, prof, toit, etages, graine):
        """Maison géorgienne vue de trois quarts : façade, pignon, véranda."""
        k = 0.36  # fuite du côté droit
        ovale(
            x + l / 2 + prof * 0.7,
            y - 0.6,
            l * 0.62 + prof * 0.6,
            1.8,
            rgba("#24461A", 120),
        )
        face = rect(x, y - h, l, h)
        cote = poly(
            (x + l, y),
            (x + l + prof, y - prof * k),
            (x + l + prof, y - h - prof * k),
            (x + l, y - h),
        )
        remplir(face, "#DCBD82")
        appareil(face, graine)
        remplir(cote, "#9A7A4E")
        appareil(cote, graine + 1, ombre=True)
        # Chaînes d'angle
        if detail:
            for i in range(int(h)):
                lg = 1.5 if i % 2 else 0.9
                for xx in (x, x + l - lg):
                    remplir(rect(xx, y - h + i, lg, 0.86), "#FBEBC2")
        trait(face, "#6E5232", 0.22)
        trait(cote, "#5A4128", 0.22)

        # Cheminées à mitres
        rh = 3.2 + prof * 0.3
        for px in (x + l * 0.2, x + l * 0.74):
            souche = rect(px, y - h - rh - 3.0, 1.9, rh + 1.5)
            remplir(souche, "#C9A56C")
            appareil(souche, graine + 2)
            remplir(rect(px - 0.3, y - h - rh - 3.5, 2.5, 0.65), "#F2DDAE")
            for dx in (0.2, 1.1):
                remplir(rect(px + dx, y - h - rh - 4.6, 0.6, 1.2, 0.15), "#B5532F")

        # Toit à croupes
        fa1, fa2 = (x + l * 0.2, y - h - rh), (x + l * 0.88, y - h - rh)
        pan = poly((x - 1.0, y - h + 0.3), fa1, fa2, (x + l + 0.7, y - h + 0.3))
        croupe = poly(
            (x + l + 0.7, y - h + 0.3),
            fa2,
            (x + l + prof + 0.8, y - h - prof * k + 0.3),
        )
        toiture(pan, toit, x, x + l, y - h - rh, y - h)
        toiture(
            croupe,
            QColor(toit).darker(145).name(),
            x + l,
            x + l + prof,
            y - h - rh,
            y - h,
            -1.0,
        )
        ligne(*fa1, *fa2, "#F4E9D2", 0.3)
        ligne(*fa2, x + l + 0.7, y - h + 0.3, "#F4E9D2", 0.25)
        ligne(x - 1.0, y - h + 0.35, x + l + 0.7, y - h + 0.35, "#FFFDF4", 0.45)
        ligne(
            x + l + 0.7,
            y - h + 0.35,
            x + l + prof + 0.8,
            y - h - prof * k + 0.35,
            "#D9D2BF",
            0.4,
        )

        # Fenêtres : façade, puis côté (cisaillé pour suivre la fuite)
        nb = 5 if l > 14 else 3
        travee = l / nb
        h_rdc = h / etages
        larg = min(2.1, travee * 0.56)
        if etages == 2:
            for i in range(nb):
                fenetre(x + (i + 0.5) * travee, y - h_rdc - 1.9, larg, h_rdc * 0.46)
        for i in range(nb):
            if i == nb // 2:
                porte(
                    x + (i + 0.5) * travee, y - 0.5, larg * 1.1, min(4.6, h_rdc - 1.4)
                )
            else:
                fenetre(x + (i + 0.5) * travee, y - 1.5, larg, min(3.0, h_rdc * 0.46))
        painter.save()
        painter.translate(x + l, y)
        painter.shear(0, -k)
        for e in range(etages):
            for u in (prof * 0.3, prof * 0.72):
                fenetre(u, -1.5 - e * (h_rdc + 0.4), prof * 0.2, min(3.0, h_rdc * 0.46))
        painter.restore()

        # Véranda : auvent en tôle, poteaux, consoles et dallage
        yv = y - min(h_rdc, h - 1.8) if etages == 2 else y - h + 1.3
        remplir(rect(x + 0.1, yv, l - 0.2, 1.1), rgba("#3A2712", 100))
        auvent = poly(
            (x - 1.7, yv + 0.5),
            (x - 0.2, yv - 1.4),
            (x + l + 0.2, yv - 1.4),
            (x + l + 1.7, yv + 0.5),
        )
        toiture(auvent, toit, x - 1.7, x + l + 1.7, yv - 1.4, yv + 0.5)
        ligne(x - 1.7, yv + 0.6, x + l + 1.7, yv + 0.6, "#FFFDF4", 0.45)
        remplir(rect(x - 1.5, y - 0.5, l + 3.0, 0.9), "#B9A078")
        ligne(x - 1.5, y - 0.5, x + l + 1.5, y - 0.5, "#EFDFB8", 0.25)
        for i in range(nb + 1):
            px = x - 1.1 + i * (l + 2.2) / nb
            ligne(px, yv + 0.6, px, y - 0.4, "#8D8775", 0.55)
            ligne(px - 0.1, yv + 0.6, px - 0.1, y - 0.4, "#FFFDF4", 0.32)
            if detail:
                for s_ in (-1, 1):
                    trait(
                        arc(
                            px,
                            yv + 2.0,
                            px + s_ * 0.2,
                            yv + 0.8,
                            px + s_ * 1.1,
                            yv + 0.7,
                        ),
                        "#FFFDF4",
                        0.18,
                    )

    def cloture_blanche(x1, x2, y):
        for yy in (y - 2.0, y - 0.9):
            ligne(x1, yy, x2, yy, "#D8D2C0", 0.4)
        xx = x1
        while xx <= x2:
            remplir(
                poly(
                    (xx - 0.3, y),
                    (xx - 0.3, y - 2.4),
                    (xx, y - 2.9),
                    (xx + 0.3, y - 2.4),
                    (xx + 0.3, y),
                ),
                "#FFFDF4",
            )
            ligne(xx + 0.3, y - 2.3, xx + 0.3, y, "#A9A290", 0.12)
            xx += 1.25

    def ruines():
        """Porche voûté et pan de mur de l'ancien bagne."""
        mur = poly(
            (40.5, 76),
            (40.5, 67.5),
            (41.6, 67.3),
            (41.7, 65.6),
            (43, 65.4),
            (43.2, 63.6),
            (45, 62.6),
            (49.5, 62.6),
            (51.2, 63.8),
            (51.3, 66),
            (52.6, 66.2),
            (52.8, 69),
            (54.4, 69.4),
            (54.6, 71.8),
            (55.6, 72),
            (55.6, 76),
        )
        porche = QPainterPath(QPointF(44.6, 76))
        porche.lineTo(44.6, 69.4)
        porche.arcTo(QRectF(44.6, 66.8, 5.2, 5.2), 180, -180)
        porche.lineTo(49.8, 76)
        porche.closeSubpath()
        forme = mur.subtracted(porche)
        ovale(49.5, 76.1, 10, 1.3, rgba("#24461A", 130))
        epaisseur = forme.translated(1.3, -0.55)
        remplir(epaisseur, "#7A5F3C")
        remplir(forme, "#CBAA70")
        appareil(forme, 93)
        trait(forme, "#5F482E", 0.3)
        # Claveaux et clé de voûte
        for i in range(9):
            a1 = math.radians(180 - i * 20)
            a2 = math.radians(180 - (i + 1) * 20)
            pts = [
                (47.2 + math.cos(a) * r, 69.4 - math.sin(a) * r)
                for a, r in ((a1, 2.6), (a1, 4.0), (a2, 4.0), (a2, 2.6))
            ]
            claveau = poly(*pts)
            remplir(
                claveau, "#FBE8BA" if i == 4 else ("#EBD29C" if i % 2 else "#DDBE84")
            )
            trait(claveau, "#6E5232", 0.18)
        for x_ in (43.9, 50.5):
            remplir(rect(x_ - 0.9, 69.4, 1.8, 0.8), "#F4DFAE")
        # Herbes accrochées au sommet
        for x_, y_ in ((41.2, 67.4), (44.6, 62.8), (50.4, 63.2), (53.6, 69.2)):
            for dx in (-0.8, -0.2, 0.5, 1.0):
                trait(
                    arc(x_, y_, x_ + dx * 0.3, y_ - 1.3, x_ + dx, y_ - 0.5),
                    "#5E8C34",
                    0.22,
                )

    def terrain_kingston():
        sol = courbe(
            (0, 59),
            (14, 57, 30, 59, 37, 63),
            (46, 69, 56, 70, 58, 75),
            (40, 80, 16, 80, 0, 80),
        )
        remplir(sol, degrade(58, 78, "#8FBC52", "#7BAA45"))

    def jetee():
        quai = poly((36, 64.5), (54, 61.5), (57, 62), (57, 64.5), (40, 69), (36, 68.5))
        ovale(48, 67.5, 11, 1.1, rgba("#0A5A66", 90))
        remplir(quai, "#C3A675")
        appareil(quai, 91)
        remplir(poly((36, 64.5), (40, 65), (40, 69), (36, 68.5)), rgba("#4A351E", 90))
        trait(quai, "#6A5237", 0.25)
        dalle = poly((36, 64.5), (54, 61.5), (57, 62), (40, 65.2))
        remplir(dalle, "#F4E3BC")
        trait(dalle, "#8C7350", 0.18)
        for x_, y_ in ((44, 63.6), (50, 62.6), (55, 62.2)):
            remplir(rect(x_ - 0.35, y_ - 1.4, 0.7, 1.5, 0.3), "#3E3224")

    def chaloupe(x, y):
        """Baleinière, comme celles qui débarquaient à Kingston."""
        ovale(x, y + 1.5, 5.0, 0.6, rgba("#0A5A66", 110))
        coque = courbe(
            (x - 4.6, y - 0.4),
            (x - 2, y + 0.3, x + 2, y + 0.3, x + 4.8, y - 0.8),
            (x + 3.8, y + 1.0, x + 2.6, y + 1.6, x + 1.5, y + 1.6),
            (x - 1, y + 1.7, x - 3.5, y + 1.3, x - 4.6, y - 0.4),
        )
        remplir(coque, "#FFFDF4")
        trait(coque, "#3A4A58", 0.22)
        trait(arc(x - 4.3, y + 0.2, x, y + 1.0, x + 4.4, y - 0.2), "#B5342A", 0.4)
        for dx in (-1.8, 0.6):
            ligne(x + dx, y + 0.2, x + dx - 2.2, y + 2.3, "#8A6642", 0.25)
        trait(
            arc(x - 6, y + 2.0, x, y + 2.8, x + 6, y + 1.8), rgba("#FFFFFF", 150), 0.25
        )

    # 1.7 -- Faune -------------------------------------------------------------

    def sterne(x, y, e, sens=1, angle=0, ailes_hautes=True):
        """Sterne blanche (gygis) en vol, vue de profil."""
        painter.save()
        painter.translate(x, y)
        painter.scale(e * sens, e)
        painter.rotate(angle)
        v = 1.0 if ailes_hautes else -0.62

        def aile(dx, dy, ech, teinte):
            forme = courbe(
                (2.0 + dx, -0.7 + dy),
                (
                    1.8 + dx,
                    -5.0 * v * ech + dy,
                    -1.0 + dx,
                    -8.6 * v * ech + dy,
                    -5.6 + dx,
                    -10.0 * v * ech + dy,
                ),
                (
                    -3.8 + dx,
                    -7.4 * v * ech + dy,
                    -3.6 + dx,
                    -6.4 * v * ech + dy,
                    -3.0 + dx,
                    -5.4 * v * ech + dy,
                ),
                (
                    -3.4 + dx,
                    -4.0 * v * ech + dy,
                    -2.6 + dx,
                    -2.0 * v * ech + dy,
                    -1.8 + dx,
                    -0.2 + dy,
                ),
            )
            remplir(forme, teinte)
            trait(forme, "#5F83A6", 0.2)
            if detail:
                for i in range(6):
                    trait(
                        arc(
                            0.6 + dx - i * 0.35,
                            -1.0 * v + dy - i * 0.1,
                            -1.0 + dx - i * 0.4,
                            (-3.2 - i * 0.7) * v * ech + dy,
                            -2.6 + dx - i * 0.5,
                            (-3.6 - i * 1.05) * v * ech + dy,
                        ),
                        "#A9C3D8",
                        0.16,
                    )

        aile(1.6, -0.2, 0.82, "#D3E2EE")  # aile du fond
        queue = poly((-2.6, -0.5), (-8.0, -1.7), (-5.0, 0.1), (-7.6, 1.6), (-2.4, 0.9))
        remplir(queue, "#F1F6FA")
        trait(queue, "#5F83A6", 0.2)
        corps = courbe(
            (-3.4, 0.2),
            (-1.5, -1.5, 1.0, -1.6, 2.6, -2.0),
            (4.0, -2.8, 5.4, -1.8, 5.0, -0.6),
            (4.4, 1.0, 1.5, 1.7, -0.5, 1.5),
            (-2.0, 1.4, -3.0, 0.9, -3.4, 0.2),
        )
        remplir(corps, degrade(-2.4, 1.7, "#FFFFFF", "#FFFFFF", "#D5E4F0"))
        trait(corps, "#5F83A6", 0.2)
        remplir(poly((4.8, -1.65), (7.7, -1.75), (4.95, -0.7)), "#1B2430")
        remplir(poly((4.8, -1.65), (5.8, -1.68), (4.95, -0.9)), "#2E6FB0")
        disque(3.8, -1.35, 0.62, "#2B3848")
        disque(3.8, -1.35, 0.46, "#05080C")
        disque(3.96, -1.52, 0.14, "#FFFFFF")
        aile(0.0, 0.2, 1.0, "#FFFFFF")  # aile de devant
        painter.restore()

    def branche_chene():
        """Grosse branche de chêne blanc de Norfolk (Lagunaria)."""
        bois = courbe(
            (-2, 20.5),
            (6, 23.5, 12, 24.6, 18, 25.0),
            (23, 25.4, 27, 26.8, 31, 25.6),
            (27, 28.4, 22, 28.0, 18, 27.8),
            (11, 28.0, 5, 28.6, -2, 27.6),
        )
        rameau = courbe((5, 24), (8, 19, 6, 15, 3, 12), (7, 15, 10, 19, 10, 25))
        for forme in (rameau, bois):
            remplir(forme, degrade(20, 28.6, "#A58566", "#7C5B41", "#4C3423"))
            trait(forme, "#38251A", 0.3)
        if detail:
            alea = random.Random(4)
            painter.save()
            painter.setClipPath(bois, Qt.ClipOperation.IntersectClip)
            for _ in range(70):
                xx, yy = alea.uniform(-1, 30), alea.uniform(21, 28)
                trait(
                    arc(xx, yy, xx + 1.2, yy + 0.7, xx + 2.4, yy + 0.4),
                    "#4A3121" if alea.random() < 0.6 else "#C3A585",
                    0.2,
                )
            painter.restore()
            ovale(8.5, 26.4, 1.0, 0.6, "#4C3423", 8)

    def feuillage_chene():
        def feuille(x, y, a, taille_=1.0):
            painter.save()
            painter.translate(x, y)
            painter.rotate(a)
            painter.scale(taille_, taille_)
            forme = courbe(
                (0, 0), (1.2, -1.8, 3.8, -1.8, 5.2, 0), (3.8, 1.8, 1.2, 1.8, 0, 0)
            )
            remplir(forme, degrade(-1.4, 1.4, "#93B389", "#4E7A52", "#35603F"))
            trait(forme, "#27492F", 0.18)
            ligne(0, 0, 4.6, 0, "#C3D9B4", 0.16)
            if detail:
                for u in (1.3, 2.4, 3.5):
                    ligne(u, 0, u + 0.7, -0.8, "#C3D9B4", 0.09)
                    ligne(u, 0, u + 0.7, 0.8, "#C3D9B4", 0.09)
            painter.restore()

        def fleur_rose(x, y, r):
            for i in range(5):
                a = i * 72 - 90
                px = x + math.cos(math.radians(a)) * r * 0.62
                py = y + math.sin(math.radians(a)) * r * 0.62
                ovale(px, py, r * 0.62, r * 0.42, "#E58AB8", a)
                ovale(px, py, r * 0.36, r * 0.2, "#F8C3DA", a)
            disque(x, y, r * 0.24, "#A93572")
            ligne(x, y, x + r * 0.3, y - r * 0.55, "#FBE38A", r * 0.14)

        for x, y, a, t_ in (
            (3, 12.5, -160, 1.0),
            (3, 12, -100, 0.95),
            (3.5, 12.5, -35, 1.0),
            (5, 16, 180, 0.9),
            (6.5, 17.5, -20, 0.85),
            (30.5, 25.6, -55, 1.0),
            (30.5, 26, -5, 1.05),
            (30, 26.5, 48, 0.95),
            (26, 26.6, 100, 0.85),
            (1.5, 27, 70, 1.0),
            (3, 26.5, 120, 0.9),
        ):
            feuille(x, y, a, t_)
        fleur_rose(3.4, 12.4, 2.2)
        fleur_rose(30.2, 26.4, 2.0)

    def perruche(x, y):
        """Perruche de Norfolk (« green parrot ») ; (x, y) = dessus du perchoir."""
        painter.save()
        painter.translate(x, y)
        contour = "#14461F"
        # Longue queue étagée
        for bx, by, teinte in (
            (-9.8, 8.4, "#1F5E9C"),
            (-8.2, 10.2, "#2A8C3A"),
            (-6.2, 9.4, "#3AA344"),
        ):
            plume = courbe(
                (-2.8, -2.6),
                (-4.8, 1.0, bx + 0.6, by - 3.0, bx, by),
                (bx + 2.6, by - 2.6, -1.0, 1.6, 0.2, -1.2),
            )
            remplir(plume, teinte)
            trait(plume, contour, 0.2)
            ligne(-1.6, -1.2, bx + 0.6, by - 0.9, "#A8E08A", 0.14)
        # Corps et poitrine
        corps = courbe(
            (0.2, -11.5),
            (3.6, -9.8, 4.8, -6.6, 3.8, -3.8),
            (2.8, -0.8, -0.4, 0.2, -2.4, -1.2),
            (-4.0, -3.4, -3.6, -8.4, 0.2, -11.5),
        )
        remplir(corps, degrade(-11, 0, "#56C24E", "#3BA943", "#86CE52"))
        trait(corps, contour, 0.25)
        # Tête
        disque(1.5, -11.6, 3.15, contour)
        disque(1.5, -11.6, 2.95, "#4FBF4B")
        ovale(2.0, -10.3, 1.9, 1.3, "#8ADC62")
        calotte = courbe(
            (4.2, -12.8),
            (3.9, -14.4, 2.6, -15.0, 1.2, -14.7),
            (0.4, -14.5, -0.1, -14.1, -0.3, -13.6),
            (1.3, -13.9, 2.2, -12.9, 4.2, -12.8),
        )
        remplir(calotte, "#D8202C")
        ovale(0.4, -11.7, 1.2, 0.48, "#D8202C", -6)
        # Aile : couvertures écaillées et rémiges bleues
        aile = courbe(
            (0.4, -8.8),
            (2.4, -6.8, 1.6, -3.0, -1.2, -1.0),
            (-2.6, 0.2, -4.4, 1.8, -6.0, 3.2),
            (-5.2, -0.6, -4.6, -4.4, -2.8, -7.4),
            (-1.8, -9.0, -0.6, -9.4, 0.4, -8.8),
        )
        remplir(aile, "#2E9440")
        painter.save()
        painter.setClipPath(aile, Qt.ClipOperation.IntersectClip)
        remplir(
            courbe(
                (1.8, -5.0),
                (0.2, -3.0, -3.0, -1.0, -6.4, 3.6),
                (-3.0, 3.0, 1.0, 0, 1.8, -5.0),
            ),
            "#2464B4",
        )
        for i in range(3):
            trait(
                arc(
                    0.8 - i * 1.0,
                    -3.6 + i * 0.9,
                    -2.0 - i,
                    -1.0 + i,
                    -5.4,
                    2.4 + i * 0.2,
                ),
                "#153E78",
                0.2,
            )
        if detail:
            for rang in range(4):
                for i in range(4):
                    cx_ = -3.6 + i * 1.25 + (rang % 2) * 0.6 + rang * 0.25
                    cy_ = -8.0 + rang * 1.15 + i * 0.1
                    trait(
                        arc(cx_ - 0.55, cy_, cx_ - 0.1, cy_ + 0.95, cx_ + 0.55, cy_),
                        "#7FD46A",
                        0.17,
                    )
        painter.restore()
        trait(aile, contour, 0.25)
        # Bec crochu
        haut = courbe(
            (3.9, -12.7),
            (5.9, -12.8, 6.6, -10.8, 5.3, -9.1),
            (5.2, -10.4, 4.5, -10.9, 3.6, -10.8),
        )
        bas = courbe(
            (3.6, -10.8),
            (4.9, -10.6, 5.0, -9.8, 4.4, -9.4),
            (3.8, -9.5, 3.3, -10.0, 3.6, -10.8),
        )
        remplir(bas, "#7D8B98")
        remplir(haut, degrade(-12.7, -9.1, "#E8EEF3", "#B9C6D1", "#4A5560"))
        trait(haut, "#2C3640", 0.2)
        # Œil
        disque(2.6, -12.0, 0.8, "#F0891C")
        disque(2.7, -12.0, 0.46, "#0B0B0B")
        disque(2.88, -12.18, 0.15, "#FFFFFF")
        # Pattes : doigts refermés sur la branche
        for px in (-0.9, 1.8):
            ligne(px, -1.4, px + 0.1, -0.1, "#6C6660", 0.95)
            for dx in (-0.95, 0.15, 1.15):
                doigt = arc(px + 0.1, -0.2, px + dx, -0.1, px + dx * 1.05, 1.35)
                trait(doigt, "#3F3A36", 0.62)
                trait(doigt, "#8B837B", 0.34)
                disque(px + dx * 1.05, 1.5, 0.2, "#1E1A17")
        painter.restore()

    def vache(x, y, e, robe, ombre, mouchete, sens=1):
        """Vache au pâturage (robe « Norfolk Blue » si mouchetée)."""
        painter.save()
        painter.translate(x, y)
        painter.scale(e * sens, e)
        ovale(1.0, 0.2, 9.5, 1.3, rgba("#1F3D12", 120))
        # Pattes du côté opposé, puis queue
        for px in (-4.4, 2.8):
            remplir(rect(px, -5, 1.5, 4.8, 0.6), ombre)
        trait(
            courbe((-6.2, -9.2), (-8.4, -8.5, -7.6, -4.5, -8.3, -2.6), ferme=False),
            ombre,
            0.55,
        )
        ovale(-8.4, -2.0, 0.7, 1.3, "#2E3540", 12)
        corps = courbe(
            (-6.6, -8.8),
            (-5, -10.8, 2, -9.8, 4.8, -10.4),
            (7.2, -9.4, 6.8, -5.6, 4.6, -4.2),
            (1, -2.9, -3, -3.0, -5.6, -4.2),
            (-7.2, -5.6, -7.4, -7.4, -6.6, -8.8),
        )
        ovale(-2.4, -3.5, 1.7, 1.1, "#E8A9A0")
        for px in (-5.9, 4.0):
            remplir(rect(px, -6, 1.7, 6.0, 0.6), robe)
            remplir(rect(px, -0.8, 1.7, 0.9, 0.3), "#22262C")
        remplir(corps, robe)
        if mouchete:
            semer(
                corps,
                19,
                330,
                lambda a_, b_, al: disque(
                    a_,
                    b_,
                    al.uniform(0.12, 0.34),
                    rgba(al.choice(("#E9EEF2", "#3A4350", "#C5CED8")), 150),
                ),
            )
        trait(corps, ombre, 0.25)
        # Encolure baissée et tête en train de brouter
        cou = courbe(
            (3.6, -10.1),
            (7.2, -9.6, 9.4, -7.4, 10.4, -4.8),
            (9.2, -3.4, 7.8, -3.2, 7.0, -3.4),
            (6.4, -4.8, 5.4, -5.6, 4.0, -5.6),
        )
        remplir(cou, robe)
        if mouchete:
            semer(
                cou,
                20,
                80,
                lambda a_, b_, al: disque(
                    a_,
                    b_,
                    al.uniform(0.12, 0.3),
                    rgba(al.choice(("#E9EEF2", "#3A4350", "#C5CED8")), 140),
                ),
            )
        tete = courbe(
            (7.9, -6.0),
            (9.8, -6.6, 11.2, -5.4, 11.6, -2.6),
            (12.0, -0.8, 10.2, -0.3, 9.3, -1.4),
            (8.4, -2.8, 7.2, -4.2, 7.9, -6.0),
        )
        remplir(tete, robe)
        trait(tete, ombre, 0.25)
        ovale(10.6, -1.3, 1.15, 0.95, "#D9B8AE", 30)
        disque(10.9, -1.3, 0.2, "#4A2A24")
        disque(9.8, -4.0, 0.36, "#111111")
        ovale(7.6, -5.3, 1.4, 0.55, ombre, 28)
        trait(arc(8.7, -6.2, 9.0, -7.8, 10.2, -7.6), "#EDE3CB", 0.55)
        painter.restore()

    # 1.8 -- Premier plan ------------------------------------------------------

    def barriere():
        poteaux = [(57 + i * 7.6, 88.5 - i * 1.35) for i in range(7)]
        for haut in (4.6, 2.3):
            for (x1, y1), (x2, y2) in zip(poteaux, poteaux[1:]):
                ligne(x1, y1 - haut, x2, y2 - haut, "#7D5C3D", 0.85)
                ligne(x1, y1 - haut - 0.25, x2, y2 - haut - 0.25, "#C49C70", 0.25)
        for x, y in poteaux:
            ovale(x + 0.6, y, 1.6, 0.4, rgba("#1F3D12", 120))
            remplir(rect(x - 0.7, y - 6, 1.4, 6.2, 0.35), "#8A6642")
            ligne(x - 0.35, y - 5.6, x - 0.35, y - 0.4, "#C49C70", 0.3)

    def hibiscus(x, y, r, angle=0):
        """Hibiscus insularis, endémique de Phillip Island."""
        for s in (-1, 1):
            ovale(x + s * r * 0.95, y + r * 0.6, r * 0.8, r * 0.42, "#2F6630", s * 30)
        for i in range(5):
            a = angle + i * 72
            px = x + math.cos(math.radians(a)) * r * 0.55
            py = y + math.sin(math.radians(a)) * r * 0.55
            ovale(px, py, r * 0.62, r * 0.5, "#FBEA8C", a)
            ovale(px, py, r * 0.42, r * 0.3, "#FFF6BE", a)
            if detail:
                ligne(x, y, px, py, rgba("#B8912E", 150), 0.14)
        disque(x, y, r * 0.3, "#8E1F4F")
        ligne(x, y, x + r * 0.45, y - r * 0.55, "#F2C230", r * 0.16)
        disque(x + r * 0.47, y - r * 0.57, r * 0.13, "#D9531E")

    def touffe(x, y, e):
        alea = random.Random(int(x * 7 + y))
        for i in range(13):
            dx = (i - 6) * 0.65 * e + alea.uniform(-0.3, 0.3)
            h = (5.6 - abs(i - 6) * 0.45 + alea.uniform(-0.6, 0.8)) * e
            trait(
                arc(x + dx * 0.2, y, x + dx * 0.5, y - h, x + dx * 1.5, y - h * 0.65),
                alea.choice(("#3E7A28", "#6DA438", "#A4C957")),
                0.45 * e,
            )

    def fleurs():
        for x, y, e in ((3, 98, 1.3), (44, 99, 1.1), (55, 97, 0.8), (98, 93, 1.0)):
            touffe(x, y, e)
        alea = random.Random(61)
        if detail:
            for _ in range(60 if fin else 22):
                x, y = alea.uniform(2, 98), alea.uniform(86, 99)
                r = alea.uniform(0.3, 0.55)
                disque(x, y, r, alea.choice(("#FFFFFF", "#FFE04A", "#FFFFFF")))
                disque(x, y, r * 0.35, "#D98A14")
        for x, y, r, a in (
            (89, 93, 3.3, 10),
            (81, 96, 2.7, 40),
            (95.5, 97, 2.5, -15),
            (72, 95, 2.1, 25),
        ):
            hibiscus(x, y, r, a)

    # 1.9 -- Drapeaux ----------------------------------------------------------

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

    def astre(x, y, r, couleur, n=5, creux=0.382, angle=-90):
        """Étoile à n branches."""
        points = []
        for i in range(2 * n):
            a, d = math.radians(angle + i * 180 / n), r * (creux if i % 2 else 1)
            points.append((x + d * math.cos(a), y + d * math.sin(a)))
        aplat(couleur, *points)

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

    def union_jack(l, h, bleu="#012169", rouge="#C8102E"):
        """Drapeau britannique dans le rectangle (0, 0, l, h)."""

        def barre(x1, y1, x2, y2, couleur, epaisseur):
            p = QPainterPath(QPointF(x1, y1))
            p.lineTo(x2, y2)
            plat, droit = Qt.PenCapStyle.FlatCap, Qt.PenStyle.SolidLine
            painter.strokePath(p, QPen(QColor(couleur), epaisseur, droit, plat))

        painter.save()
        painter.setClipRect(QRectF(0, 0, l, h), Qt.ClipOperation.IntersectClip)
        painter.fillRect(QRectF(0, 0, l, h), QColor(bleu))
        for y1, y2 in ((0, h), (h, 0)):
            barre(0, y1, l, y2, "#FFFFFF", h * 0.2)
        triangles = QPainterPath()
        for a, b in (
            ((0, 0), (0, h / 2)),
            ((l / 2, 0), (l, 0)),
            ((l, h), (l, h / 2)),
            ((l / 2, h), (0, h)),
        ):
            triangles.moveTo(l / 2, h / 2)
            triangles.lineTo(*a)
            triangles.lineTo(*b)
            triangles.closeSubpath()
        painter.save()
        painter.setClipPath(triangles, Qt.ClipOperation.IntersectClip)
        for y1, y2 in ((0, h), (h, 0)):
            barre(0, y1, l, y2, rouge, h * 0.133)
        painter.restore()
        for couleur, e in (("#FFFFFF", h / 3), (rouge, h / 5)):
            barre(l / 2, 0, l / 2, h, couleur, e)
            barre(0, h / 2, l, h / 2, couleur, e)
        painter.restore()

    def norfolk(l, h):
        """Pin de Norfolk entre deux bandes vertes."""
        pin = (
            "100.7,7.1 101.2,12.7 102.6,13.2 101.3,15.1 103,14.8 101.6,17.5 103,18 "
            "101.3,19.8 106.7,19.7 101.5,21.2 107,21.5 101.2,22.7 107.4,23 "
            "101.6,24.6 108.1,24.8 101.5,26.9 108.4,26.7 108.4,29.9 101.9,30.8 "
            "108.4,31.3 103.4,32.9 109.9,32.7 101.8,34.5 109.3,34.5 112.4,36.7 "
            "101.9,39.1 115.9,38.1 115.4,40.7 111.1,42.3 116.8,43.6 117.7,44.8 "
            "110.8,46.2 118.1,46.6 119,49.5 116.2,49.3 114.5,51.6 110.9,53 117,51.8 "
            "118,53 121.1,51.5 117.7,54.3 112.9,55.5 111.6,57.3 119.7,55.9 "
            "119.9,57.2 112,59.3 122,60.1 122,60.9 114.1,62.5 122.3,62.2 115.2,63.7 "
            "112,65.9 123.4,64.2 121.4,65.8 110.3,68.3 123.8,67.6 124.3,69 "
            "117.7,69.7 116.7,71.2 126.2,71.6 126,72.6 110.5,72.6 125.2,73.8 "
            "125.4,75 112.1,75.1 118.7,76.6 126.1,76.6 121.2,77.9 111.7,76.5 "
            "109.1,79.1 104.1,78.4 102.7,80.5 103.8,93.3 98.3,93.2 98.2,79.3 "
            "92.8,79.9 91.5,78.8 79.4,80.3 76.8,79.4 77.2,78.2 82.3,78.8 82.2,77 "
            "86.3,77.4 89.1,75.9 92.4,77.1 92.4,76.2 88.4,75 78.9,76.1 73.6,73.2 "
            "77,71.5 81.4,73.3 81.4,71.6 76.5,68.3 80.8,68 84.5,69.8 88.2,68.4 "
            "79,65.1 86.1,67 86.2,65.6 92,66.6 81.2,64 80.9,62.4 89.5,63.1 80.7,60.2 "
            "87.1,61.2 87.1,59.8 90.2,61.6 90.9,60.3 99,63 96.6,61.2 81.4,57.2 "
            "90.6,58 89.3,56 81.7,55 84,53.7 88.4,53.8 95.3,56.2 95.7,55 99.4,56.8 "
            "95.5,54.1 84.5,52.3 84.4,51.2 87.3,51.2 83.8,49.8 82.2,47 84.6,46.3 "
            "86.4,47.3 86.3,45.8 89.2,47 88.1,44.8 83.9,43.5 86,42.5 99.6,46.6 "
            "95.8,44.2 85.4,40.9 87.9,39.8 85.8,38.4 89.5,37.6 99,40.1 86.7,34.6 "
            "88.8,33.4 99.4,36.4 89.2,32.3 88.2,30.8 90.4,29.4 99.8,30.4 91.6,28.7 "
            "99.6,28.4 92,27 90,25.5 98.8,25.9 93.3,24.5 99.9,24.7 99.4,23.7 93.7,23 "
            "99.8,22.6 93.7,20.6 99.3,21 95,18.2 99.8,20.2 97.8,17 99.8,16.5 "
            "98.4,14.7 99.8,14 98.4,12.6 100.2,12.3"
        )
        bandeau(0, 0, l, h, "#FFFFFF")
        for x in (0, 0.695 * l):
            bandeau(x, 0, 0.305 * l, h, "#007934")
        releve("#007934", pin, h / 100)

    def australie(l, h):
        """Drapeau australien."""
        bandeau(0, 0, l, h, "#012169")
        union_jack(l / 2, h / 2, "#012169", "#E4002B")
        astre(l / 4, 0.75 * h, 0.15 * h, "#FFFFFF", 7, 4 / 9)
        for x, y in (
            (3 / 4, 5 / 6),
            (5 / 8, 7 / 16),
            (3 / 4, 1 / 6),
            (31 / 36, 89 / 240),
        ):
            astre(x * l, y * h, h / 14, "#FFFFFF", 7, 4 / 9)
        astre(0.8 * l, 13 / 24 * h, h / 24, "#FFFFFF")

    # 1.10 -- Composition ------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipPath(rect(0, 0, 100, 100, 3), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        # Lointains
        ciel()
        ocean()
        iles()
        lagon()
        tortue(68, 63, 1.05)
        poissons()
        pointe_droite()
        colline()

        # Rivage et Kingston
        plage_et_pre()
        terrain_kingston()
        painter.save()
        painter.translate(36.5, 60)
        painter.scale(0.82, 0.82)
        painter.translate(-36, -66)
        jetee()
        painter.restore()
        chaloupe(59, 62.5)
        araucaria(4, 65, 29, 81)
        araucaria(30.5, 64, 22, 82)
        maison(3, 75, 20, 13.5, 7, "#A8432F", 2, 95)
        maison(31, 73.5, 9, 7.6, 4, "#3F6E66", 1, 96)
        ruines()
        cloture_blanche(1, 20.5, 79.5)
        cloture_blanche(26.5, 40, 78.5)

        # Premier plan
        vache(46.5, 87, 0.55, "#9A5A34", "#633619", False, -1)
        vache(25, 93, 1.0, "#7C8A9C", "#465264", True)
        barriere()
        fleurs()

        # Ciel animé
        branche_chene()
        feuillage_chene()
        perruche(17, 25.0)
        sterne(48, 24, 1.05, 1, -12, True)
        sterne(56, 34, 0.6, 1, 4, False)
        sterne(68, 20, 0.6, -1, -8, True)

        # Drapeaux de Norfolk et de l'Australie
        encadrer(52.8, 3, 20.8, 10.4, norfolk)
        encadrer(76.2, 3, 20.8, 10.4, australie)
    finally:
        painter.restore()
