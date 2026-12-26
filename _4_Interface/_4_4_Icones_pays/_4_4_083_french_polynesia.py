################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.083 – Polynésie française                                                #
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


def draw_french_polynesia_icon(
    painter: QPainter,
    centre: QPointF,
    taille: float,
    avec_ciel: bool = True,
    avec_drapeau: bool = True,
):
    """
    Dessine la Polynésie française dans une zone locale de 100 x 100.

    Le mont Otemanu de Bora Bora domine le lagon et son motu. Fares sur
    pilotis, pirogue à balancier (va'a) et son rameur, raie manta, poissons,
    coraux, tiki de pierre, perle de Tahiti, cocotiers, tiaré et hibiscus,
    pailles-en-queue et drapeau (optionnel).
    La densité des détails suit la taille demandée.
    avec_ciel=False conserve la transparence du ciel.
    """

    detail = taille >= 96  # détails moyens
    fin = taille >= 220  # détails très fins
    horizon = 58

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

    def halo(x, y, r, couleur):
        g = QRadialGradient(QPointF(x, y), r)
        g.setColorAt(0, couleur)
        g.setColorAt(1, rgba(couleur.name(), 0))
        disque(x, y, r, g)

    # 1.2 -- Ciel --------------------------------------------------------------

    def ciel():
        remplir(
            rect(0, 0, 100, horizon + 2),
            degrade(0, horizon, "#1B5C9C", "#3F9BCB", "#98D6DC", "#FBE3B8", "#FFC9A0"),
        )
        halo(83, 17, 30, rgba("#FFEBA8", 220))
        if detail:
            for i in range(18):
                a = i * math.pi / 9 + 0.1
                r = 17 if i % 2 else 12
                ligne(
                    83 + math.cos(a) * 6.8,
                    17 + math.sin(a) * 6.8,
                    83 + math.cos(a) * r,
                    17 + math.sin(a) * r,
                    rgba("#FFF6D0", 110),
                    0.45,
                )
        disque(83, 17, 5.4, degrade(11, 23, "#FFFEF2", "#FFD870"))
        for x, y, e, graine in (
            (34, 30, 0.95, 3),
            (74, 37, 1.15, 5),
            (94, 45, 0.8, 11),
            (8, 46, 1.0, 8),
            (62, 9, 0.6, 2),
        ):
            alea = random.Random(graine)
            nuage = QPainterPath()
            nuage.setFillRule(Qt.FillRule.WindingFill)
            for i in range(7):
                r = (4.0 - abs(i - 3) * 0.75 + alea.uniform(-0.3, 0.8)) * e
                nuage.addEllipse(QPointF(x + (i - 3) * 2.5 * e, y - r * 0.45), r, r)
            nuage = nuage.simplified().intersected(rect(x - 16, y - 13, 32, 13.2))
            remplir(
                nuage,
                degrade(
                    y - 6 * e,
                    y,
                    rgba("#FFFFFF", 248),
                    rgba("#FFE9D6", 230),
                    rgba("#D9C4D0", 200),
                ),
            )

    def paille_en_queue(x, y, e, angle=0):
        """Phaéton à longs brins, oiseau blanc des lagons."""
        painter.save()
        painter.translate(x, y)
        painter.rotate(angle)
        painter.scale(e, e)

        def aile(dx, ech, teinte):
            forme = courbe(
                (2.0 + dx, -0.5),
                (1.6 + dx, -4.6 * ech, -1.0 + dx, -7.6 * ech, -5.4 + dx, -8.8 * ech),
                (-3.6 + dx, -6.0 * ech, -3.2 + dx, -3.0 * ech, -1.6 + dx, 0),
            )
            remplir(forme, teinte)
            trait(forme, "#4A6E8C", 0.22)
            trait(
                arc(0.8 + dx, -1.4 * ech, -0.6 + dx, -4.6 * ech, -3.8 + dx, -7.2 * ech),
                "#1E2A34",
                0.65,
            )

        aile(1.6, 0.78, "#D6E5EF")
        for dy, dx in ((-0.1, -11.5), (0.5, -10.0)):
            trait(arc(-3.4, 0.2, -7, dy - 0.8, dx, dy + 1.2), "#E8564A", 0.3)
        remplir(poly((-2.4, -0.6), (-5.0, 0.1), (-2.4, 0.9)), "#F4F8FA")
        corps = courbe(
            (-3.2, 0.1),
            (-1.5, -1.4, 1.5, -1.8, 3.4, -1.4),
            (5.0, -0.8, 4.4, 0.4, 3.0, 0.8),
            (0.5, 1.6, -2.0, 1.0, -3.2, 0.1),
        )
        remplir(corps, "#FFFFFF")
        trait(corps, "#4A6E8C", 0.22)
        remplir(poly((4.4, -1.0), (6.6, -0.4), (4.3, 0.1)), "#F28A1E")
        ligne(3.0, -0.7, 4.0, -0.6, "#1E2A34", 0.45)
        disque(3.6, -0.65, 0.28, "#05080C")
        aile(0.0, 1.0, "#FFFFFF")
        painter.restore()

    # 1.3 -- Mont Otemanu ------------------------------------------------------

    def reliefs_lointains():
        remplir(
            courbe((-2, 59), (6, 47, 12, 45, 18, 49), (23, 45, 28, 48, 36, 59)),
            degrade(45, 59, "#6FA0AC", "#4C8288"),
        )
        remplir(
            courbe((66, 59), (73, 49, 78, 47, 83, 50), (89, 44, 94, 48, 102, 59)),
            degrade(45, 59, "#6FA0AC", "#4C8288"),
        )

    def bouquets(path, graine, nombre, teintes, r_min, r_max):
        """Couvert végétal : petites masses de feuillage dans une forme."""
        alea = random.Random(graine)
        zone = path.boundingRect()
        points = []
        for _ in range(nombre if fin else nombre // 3):
            x = alea.uniform(zone.left(), zone.right())
            y = alea.uniform(zone.top(), zone.bottom())
            if path.contains(QPointF(x, y)):
                points.append((x, y))
        for x, y in sorted(points, key=lambda p: p[1]):
            r = alea.uniform(r_min, r_max)
            sombre, clair = alea.choice(teintes)
            disque(x, y, r, sombre)
            disque(x + r * 0.25, y - r * 0.3, r * 0.6, clair)

    def montagne():
        """Otemanu : bloc de basalte aux parois verticales sur ses pentes boisées."""
        ensemble = poly(
            (8, 60),
            (18, 55),
            (26, 50),
            (33, 43),
            (38, 39),
            (41, 36),
            (42.2, 29),
            (42.6, 21),
            (44.2, 17.5),
            (46.5, 18.6),
            (48.2, 15.2),
            (51.5, 14.6),
            (53.6, 16.8),
            (55.4, 16.4),
            (56.6, 20),
            (56.0, 26),
            (57.8, 31),
            (58.6, 35.5),
            (62, 36.5),
            (65, 35.8),
            (67.5, 39.5),
            (70, 43),
            (76, 50),
            (84, 55),
            (94, 60),
        )
        remplir(ensemble, degrade(15, 60, "#A99A86", "#6E7A62", "#2F5C46"))
        painter.save()
        painter.setClipPath(ensemble, Qt.ClipOperation.IntersectClip)
        # Faces de la tour rocheuse, éclairées par la droite
        remplir(
            poly(
                (42, 17),
                (48, 15),
                (47, 24),
                (48.5, 31),
                (45.5, 41),
                (38, 43),
                (41, 36),
                (42.2, 28),
            ),
            rgba("#3E3848", 165),
        )
        remplir(
            poly(
                (50, 14),
                (56.6, 17),
                (56, 26),
                (58.6, 35),
                (54, 41),
                (52.5, 30),
                (51, 22),
            ),
            rgba("#FFDDAE", 125),
        )
        for points, couleur, ep in (
            (((45, 18), (45.4, 27), (44, 35), (43, 40)), "#2E2A38", 0.8),
            (((49, 16), (48.6, 23), (50, 30), (49.2, 39)), "#2E2A38", 0.65),
            (((51.6, 15), (52.6, 22), (52, 28), (54.4, 39)), "#F6D7AC", 0.55),
            (((54.6, 17), (54.2, 26), (56.4, 36)), "#5A4C52", 0.55),
            (((47, 19), (46.8, 25), (47.4, 33)), "#D9C2A4", 0.35),
        ):
            chemin = QPainterPath(QPointF(*points[0]))
            for p in points[1:]:
                chemin.lineTo(*p)
            trait(chemin, rgba(couleur, 200), ep)
        alea = random.Random(83)
        if detail:
            for _ in range(230 if fin else 70):
                x, y = alea.uniform(40, 59), alea.uniform(15, 42)
                ligne(
                    x,
                    y,
                    x + alea.uniform(-0.3, 0.3),
                    y + alea.uniform(1, 3.6),
                    rgba(
                        alea.choice(("#F4DDBC", "#2E2A38", "#6E5C5A")),
                        alea.randint(60, 140),
                    ),
                    alea.uniform(0.15, 0.4),
                )
        # Forêt des pentes, et quelques touffes accrochées aux parois
        foret = poly(
            (8, 60),
            (18, 55),
            (26, 50),
            (33, 43),
            (39, 38.5),
            (43, 43),
            (46.5, 37),
            (50, 43),
            (54.5, 37.5),
            (58.6, 36),
            (62, 36.5),
            (65, 35.8),
            (70, 43),
            (76, 50),
            (84, 55),
            (94, 60),
        )
        remplir(foret, degrade(36, 60, "#4F8050", "#2C5C40"))
        bouquets(
            foret,
            84,
            850,
            (("#245239", "#4E8448"), ("#2F6340", "#6FA050"), ("#1C4634", "#3C6E42")),
            0.55,
            1.35,
        )
        # Ravines
        for x1, y1, x2, y2 in (
            (39, 40, 30, 58),
            (47, 40, 44, 58),
            (58, 39, 66, 58),
            (68, 42, 80, 58),
        ):
            trait(
                arc(x1, y1, (x1 + x2) / 2 + 2, (y1 + y2) / 2, x2, y2),
                rgba("#0F2E2A", 110),
                1.1,
            )
        remplir(poly((55, 36), (65, 35), (94, 60), (70, 60)), rgba("#FFE0A0", 45))
        bouquets(rect(42, 17, 15, 4), 85, 50, (("#2F6340", "#6FA050"),), 0.3, 0.75)
        painter.restore()

    # 1.4 -- Lagon -------------------------------------------------------------

    def lagon():
        eau = rect(0, horizon, 100, 100 - horizon)
        remplir(
            eau,
            degrade(
                horizon, 100, "#1C8CA8", "#2FC4C4", "#7FE3CE", "#35BFC0", "#0E7F99"
            ),
        )
        alea = random.Random(85)
        # Bancs de sable clair et têtes de corail
        for x, y, rx, ry in (
            (24, 67, 20, 2.6),
            (68, 71, 24, 3.2),
            (40, 86, 22, 4.0),
            (88, 93, 18, 3.5),
        ):
            g = QRadialGradient(QPointF(0, 0), 1)
            g.setColorAt(0, rgba("#F4F0C4", 210))
            g.setColorAt(1, rgba("#F4F0C4", 0))
            painter.save()
            painter.translate(x, y)
            painter.scale(rx, ry)
            disque(0, 0, 1, g)
            painter.restore()
        for _ in range(26):
            x, y = alea.uniform(0, 100), alea.uniform(66, 96)
            for _ in range(5 if detail else 2):
                ovale(
                    x + alea.uniform(-2.5, 2.5),
                    y + alea.uniform(-0.8, 0.8),
                    alea.uniform(0.6, 2.2),
                    alea.uniform(0.3, 0.9),
                    rgba(alea.choice(("#0F6E78", "#3A7E66", "#8A6A8E")), 75),
                )
        # Reflet brisé de l'Otemanu
        for i in range(34):
            y = horizon + 1.5 + i * 0.62
            demi = 8.5 - i * 0.17
            for _ in range(2):
                x = 50 + alea.uniform(-demi, demi)
                ligne(
                    x - alea.uniform(1, 3.5),
                    y,
                    x + alea.uniform(1, 3.5),
                    y,
                    rgba("#1F5A5C", max(0, 120 - i * 3)),
                    0.45,
                )
        # Rides et éclats de lumière
        for _ in range(330 if fin else 100):
            x, y = alea.uniform(0, 100), alea.uniform(horizon + 1, 100)
            l = 0.6 + (y - horizon) * 0.07
            trait(
                arc(x, y, x + l / 2, y - 0.45, x + l, y),
                rgba(
                    alea.choice(("#FFFFFF", "#E4FFF4", "#0A6A80")),
                    alea.randint(60, 140),
                ),
                0.2,
            )
        for i in range(16):
            y = horizon + 1 + i * 1.5
            x = 83 + alea.uniform(-4, 4) - i * 0.5
            ligne(
                x - 1 - i * 0.2,
                y,
                x + 1 + i * 0.2,
                y,
                rgba("#FFF1B8", max(0, 190 - i * 9)),
                0.4,
            )
        # Houle qui brise au loin sur la barrière
        x = -1.0
        while x < 101:
            ovale(
                x,
                horizon + 0.5,
                alea.uniform(0.6, 2.0),
                alea.uniform(0.15, 0.4),
                "#FFFFFF",
            )
            x += alea.uniform(1.4, 3.4)

    def motu():
        """Îlot corallien bas : sable blanc, végétation et cocotiers."""
        for gauche, droite, graine in ((-4, 36, 3), (64, 104, 4)):
            milieu = (gauche + droite) / 2
            sable = courbe(
                (gauche, 63),
                (gauche + 8, 59.5, droite - 8, 59.5, droite, 63),
                (droite - 8, 65.3, gauche + 8, 65.3, gauche, 63),
            )
            ovale(milieu, 65.2, 19, 1.3, rgba("#E8FFF6", 140))
            remplir(sable, degrade(60, 65, "#FFF3D0", "#E9CF98"))
            alea = random.Random(graine)
            for i, dx in enumerate((-13, -7, 1, 9, 14)):
                petit_cocotier(
                    milieu + dx + alea.uniform(-1, 1),
                    62.2,
                    alea.uniform(6.5, 11),
                    alea.uniform(-2.5, 2.5),
                    graine * 10 + i,
                )
            buisson = courbe(
                (gauche + 3, 62.8),
                (gauche + 9, 58.8, milieu - 4, 60.5, milieu, 59.3),
                (milieu + 6, 58.3, droite - 8, 59.5, droite - 3, 62.8),
                (droite - 10, 63.2, gauche + 10, 63.2, gauche + 3, 62.8),
            )
            remplir(buisson, "#2A6240")
            bouquets(
                buisson,
                graine + 90,
                110,
                (("#2F6F42", "#69A24C"), ("#1F5238", "#478448")),
                0.4,
                0.9,
            )

    # 1.5 -- Cocotiers ---------------------------------------------------------

    def palme(x, y, dx, dy, leve, largeur, teintes, graine):
        """Palme retombante : nervure courbe et folioles effilées."""
        alea = random.Random(graine)
        nervure = arc(x, y, x + dx * 0.5, y + dy * 0.5 - leve, x + dx, y + dy)
        n = 26 if fin else (15 if detail else 9)
        if largeur < 3:
            n = max(7, n // 2)
        for i in range(1, n + 1):
            t = i / (n + 1)
            p = nervure.pointAtPercent(t)
            a = math.radians(-nervure.angleAtPercent(t))
            tx, ty = math.cos(a), math.sin(a)
            long_ = (
                largeur
                * math.sin(math.pi * (0.1 + 0.85 * t))
                * alea.uniform(0.85, 1.12)
            )
            for cote in (-1, 1):
                fx = p.x() + (tx * 0.55 - ty * cote * 0.7) * long_
                fy = p.y() + (ty * 0.55 + tx * cote * 0.7) * long_ + long_ * 0.55
                base = long_ * 0.16
                foliole = poly(
                    (p.x() - tx * base * 0.6, p.y() - ty * base * 0.6),
                    (
                        (p.x() + fx) / 2 - ty * cote * base,
                        (p.y() + fy) / 2 + tx * cote * base - base,
                    ),
                    (fx, fy),
                    (p.x() + tx * base * 0.9, p.y() + ty * base * 0.9),
                )
                remplir(foliole, teintes[0] if cote * tx < 0 else teintes[1])
        trait(nervure, "#C3B250", largeur * 0.07)

    def petit_cocotier(x, y, h, penche, graine):
        trait(
            arc(x, y, x + penche * 0.1, y - h * 0.6, x + penche, y - h), "#6E4E34", 0.65
        )
        sx, sy = x + penche, y - h
        e = h / 9
        for i, (dx, dy, leve) in enumerate(
            ((-5, 2.2, 3), (5, 2.4, 3), (-3.8, -1.2, 2.6), (4, -1, 2.6), (0.5, -3, 1.5))
        ):
            palme(
                sx,
                sy,
                dx * e,
                dy * e,
                leve * e,
                2.0 * e,
                ("#1F5E3A", "#3E8A46"),
                graine * 7 + i,
            )

    def grand_cocotier():
        """Cocotier penché qui encadre la scène à gauche."""
        tronc = courbe(
            (-5, 101),
            (-2, 82, 0, 58, 10.2, 39),
            (10.8, 39, 12, 39.6, 12.6, 40.2),
            (6, 58, 4, 80, 3.6, 101),
        )
        g = QLinearGradient(-2, 0, 9, 0)
        for t, c in ((0, "#5A3C28"), (0.55, "#B98A5A"), (1, "#6E4A30")):
            g.setColorAt(t, QColor(c))
        remplir(tronc, g)
        trait(tronc, "#3A2618", 0.3)
        painter.save()
        painter.setClipPath(tronc, Qt.ClipOperation.IntersectClip)
        for i in range(34):
            y = 100 - i * 1.85
            trait(arc(-8, y - 1.0, 2 + i * 0.2, y + 1.4, 16, y - 2.2), "#4A2F1E", 0.4)
            trait(
                arc(-8, y - 0.5, 2 + i * 0.2, y + 1.9, 16, y - 1.7),
                rgba("#E3BC86", 130),
                0.2,
            )
        painter.restore()
        teintes = ("#12523A", "#2F8244")
        clairs = ("#1F6B3E", "#62A63E")
        for i, (dx, dy, leve, larg, t) in enumerate(
            (
                (-15, 9, 10, 6.0, teintes),
                (-6, -13, 7, 5.5, teintes),
                (8, -14, 7, 5.5, clairs),
                (20, -5, 11, 6.5, teintes),
                (23, 9, 12, 6.5, clairs),
                (13, 17, 12, 5.5, teintes),
                (-12, -3, 9, 6.0, clairs),
                (18, -12, 5, 5.0, teintes),
            )
        ):
            palme(11.3, 40, dx, dy, leve, larg, t, 300 + i)
        for x, y, r in ((8.8, 42, 2.0), (12.8, 43, 2.2), (10.6, 45.2, 2.0)):
            disque(x, y, r, "#5E7A28")
            disque(x - r * 0.15, y - r * 0.15, r * 0.82, "#93A83A")
            disque(x - r * 0.35, y - r * 0.4, r * 0.3, "#D9DE7A")

    # 1.6 -- Fares sur pilotis -------------------------------------------------

    def fare(x, y, e):
        """Bungalow au toit de pandanus ; (x, y) = milieu de la terrasse."""
        pres = e > 0.6 and detail
        painter.save()
        painter.translate(x, y)
        painter.scale(e, e)
        ovale(0, 11.5, 18, 2.4, rgba("#064C5C", 100))
        # Pilotis et reflets
        for px, bas in ((-13, 11.5), (-6, 12), (3, 12), (12, 10.5), (-2, 9), (8, 8.5)):
            ligne(px, 0.5, px, bas, "#5A3A24", 1.25)
            ligne(px - 0.3, 0.8, px - 0.3, bas - 0.4, "#B98A58", 0.35)
            for k in range(1, 4):
                ligne(
                    px - 1.3 + k * 0.2,
                    bas + k * 1.3,
                    px + 1.1 - k * 0.2,
                    bas + k * 1.3,
                    rgba("#5A3A24", 150 - k * 35),
                    0.5,
                )
            ovale(px, bas, 1.5, 0.35, rgba("#FFFFFF", 160))
        ligne(-13, 2, -6, 8, "#6E4A2E", 0.6)
        ligne(3, 2, 12, 7.5, "#6E4A2E", 0.6)
        # Façade et pignon
        facade = rect(-11, -11, 17, 11)
        cote = poly((6, 0), (13, -2.2), (13, -13), (6, -11))
        remplir(facade, degrade(-11, 0, "#B98552", "#D9AA70"))
        remplir(cote, degrade(-13, 0, "#7E5432", "#9C6C42"))
        if pres:
            for i in range(17):
                ligne(-10.6 + i, -11, -10.6 + i, 0, "#8A5E3A", 0.18)
            for i in range(1, 7):
                ligne(6 + i, -11 - i * 0.3, 6 + i, -i * 0.3, "#5E3C24", 0.18)
        # Baie ouverte sur un intérieur éclairé
        remplir(rect(-7, -8.6, 9, 8.6), "#3A2418")
        remplir(rect(-6.3, -4, 7.6, 2.4, 0.6), "#F6F0E2")
        remplir(rect(-6.3, -5.4, 2.6, 1.6, 0.6), "#E8564A")
        halo(-2.5, -6.4, 4.0, rgba("#FFD98A", 190))
        disque(-2.5, -6.8, 0.8, "#FFE7A8")
        ligne(-2.5, -8.6, -2.5, -7.4, "#2A1A10", 0.2)
        for s, px in ((1, -7), (-1, 2)):
            voile = courbe(
                (px, -8.6),
                (px + s * 2.6, -8, px + s * 0.6, -4, px + s * 1.4, 0),
                (px + s * 0.8, 0, px + s * 0.3, 0, px, 0),
            )
            remplir(voile, rgba("#FFF8EC", 225))
        trait(rect(-7, -8.6, 9, 8.6), "#5A3A20", 0.5)
        for px in (-10, 3.4):
            remplir(rect(px, -7.4, 2.0, 4.6), "#2F4A50")
            for k in range(5):
                ligne(
                    px + 0.2, -6.8 + k * 0.85, px + 1.8, -6.8 + k * 0.85, "#C99A62", 0.3
                )
        remplir(poly((8, -7.6), (11, -8.5), (11, -4.2), (8, -3.4)), "#2F4A50")
        # Terrasse, garde-corps et échelle
        plancher = poly(
            (-16, -0.4), (10, -0.4), (16, -2.6), (16, -1.0), (10, 1.6), (-16, 1.6)
        )
        remplir(plancher, degrade(-2.6, 1.6, "#D9AE74", "#7A5030"))
        ligne(-16, -0.3, 10, -0.3, "#F2D29C", 0.35)
        for px in (-15.6, -12, -8.4, 4.4, 8, 11.2, 14.4):
            base = -0.4 if px <= 10 else -0.4 - (px - 10) * 0.37
            ligne(px, base, px, base - 3.6, "#6E4426", 0.55)
        for a, b in (
            ((-15.6, -3.9), (-8.4, -3.9)),
            ((4.4, -3.9), (10, -3.9)),
            ((10, -3.9), (15.6, -6.0)),
        ):
            ligne(*a, *b, "#E3B878", 0.6)
        for px in (-14.6, -12.4):
            ligne(px, 0.5, px - 0.8, 11, "#8A5E3A", 0.55)
        for k in range(1, 6):
            ligne(
                -14.7 - k * 0.14,
                1 + k * 1.7,
                -12.5 - k * 0.14,
                1 + k * 1.7,
                "#C99A62",
                0.45,
            )
        # Toit de pandanus à larges débords
        avant = courbe(
            (-15.5, -9.2),
            (-11, -12, -7.5, -18, -5.5, -22.5),
            (-2, -23, 2, -23, 4.5, -22.5),
            (5.5, -18, 7.5, -12, 9.5, -9.2),
            (2, -10.4, -8, -10.4, -15.5, -9.2),
        )
        flanc = courbe(
            (9.5, -9.2),
            (7.5, -12, 5.5, -18, 4.5, -22.5),
            (8, -19, 12, -15, 17.5, -12.5),
            (15, -11.6, 12, -10.4, 9.5, -9.2),
        )
        remplir(flanc, degrade(-23, -9, "#96703C", "#64451F"))
        remplir(avant, degrade(-23, -9, "#E3BC72", "#B58A46", "#8C6430"))
        alea = random.Random(int(x * 3))
        for forme, clair in ((avant, "#F6DA98"), (flanc, "#C9A060")):
            painter.save()
            painter.setClipPath(forme, Qt.ClipOperation.IntersectClip)
            for rang in range(6 if detail else 3):
                yy = -20.5 + rang * (2.3 if detail else 4.6)
                xx = -16.0
                while xx < 18:
                    ligne(
                        xx,
                        yy + alea.uniform(-0.3, 0.3),
                        xx + alea.uniform(-0.5, 0.5),
                        yy + alea.uniform(1.4, 2.6),
                        alea.choice((clair, "#6E4C22", clair)),
                        0.22,
                    )
                    xx += 0.55 if pres else 1.3
                ligne(-17, yy - 0.2, 19, yy - 0.2, rgba("#4A3012", 110), 0.4)
            painter.restore()
        # Frange des bords, arêtier et faîtage croisé
        xx = -15.4
        while xx < 9.5:
            yb = -9.4 - math.sin((xx + 15.5) / 25 * math.pi) * 0.9
            ligne(xx, yb, xx - 0.2, yb + alea.uniform(0.8, 1.7), "#8C6430", 0.3)
            xx += 0.5
        trait(arc(4.5, -22.5, 5.8, -15, 9.5, -9.2), "#F2D08C", 0.6)
        ligne(-5.8, -22.6, 4.8, -22.6, "#5E3E1C", 1.3)
        for px in (-5, -1.8, 1.4, 4.2):
            ligne(px - 0.9, -21.6, px + 0.9, -24.4, "#7A5228", 0.45)
            ligne(px + 0.9, -21.6, px - 0.9, -24.4, "#7A5228", 0.45)
        painter.restore()

    def ponton():
        """Passerelle reliant les fares au motu."""
        for i in range(8):
            t = i / 7
            x, y = 96 - 6 * t, 71.5 - 8 * t
            ligne(x, y, x, y + 3.6 - 1.8 * t, "#5A3A24", 0.8 - 0.35 * t)
        remplir(poly((97.5, 71), (100.5, 72), (90.8, 63.2), (89.4, 63)), "#C99A62")
        ligne(97.5, 71, 89.4, 63, "#F2D29C", 0.3)

    # 1.7 -- Pirogue à balancier -----------------------------------------------

    def pirogue(x, y):
        """Va'a à voile en pince de crabe, avec son rameur."""
        painter.save()
        painter.translate(x, y)
        ovale(1, 4.4, 19, 2.0, rgba("#064C5C", 100))
        # Mât et voile ornée de motifs
        ligne(1.5, 0, 1.5, -20, "#5A3820", 0.75)
        voile = courbe(
            (2.0, -1.2),
            (5, -8, 9, -18, 14.5, -23),
            (12.5, -17, 12.5, -12, 15.5, -5.5),
            (11, -3.4, 6, -2.0, 2.0, -1.2),
        )
        remplir(voile, degrade(-23, -1, "#FFFBF0", "#F2E2BC"))
        painter.save()
        painter.setClipPath(voile, Qt.ClipOperation.IntersectClip)
        for yy, couleur in ((-15.5, "#A8412C"), (-9.0, "#5A2E1E")):
            ligne(0, yy + 2.0, 18, yy - 2.0, couleur, 2.0)
            if detail:
                for i in range(16):
                    px = 1 + i * 1.1
                    py = yy + 2.0 - px * 4 / 18
                    remplir(
                        poly(
                            (px - 0.45, py + 0.5),
                            (px, py - 0.65),
                            (px + 0.45, py + 0.5),
                        ),
                        "#FFF6E0",
                    )
        painter.restore()
        trait(voile, "#8A6A42", 0.3)
        trait(arc(2.0, -1.2, 8, -13, 14.5, -23), "#6E4426", 0.55)
        trait(arc(2.0, -1.2, 9, -2.6, 15.5, -5.5), "#6E4426", 0.55)
        # Balancier en arrière-plan et traverses
        flotteur = courbe(
            (-13, -3.4), (-6, -4.6, 6, -4.6, 13, -3.6), (7, -1.9, -7, -1.9, -13, -3.4)
        )
        remplir(flotteur, "#8A5A34")
        ligne(-12, -3.5, 11, -3.8, "#D9A868", 0.35)
        for px in (-7, 7):
            trait(arc(px, -3.4, px + 1.2, -5.4, px + 2.0, 0.4), "#6E4426", 0.8)
        # Rameur à l'arrière
        buste = courbe(
            (-11.6, 0.6),
            (-12.2, -2.6, -11.4, -6.2, -9.4, -6.8),
            (-7.6, -7, -6.8, -5.2, -7.0, -3.6),
            (-7.4, -1.8, -7.8, -0.4, -7.8, 0.6),
        )
        remplir(buste, degrade(-7, 1, "#C8834E", "#9C5C34"))
        disque(-8.6, -8.4, 1.6, "#C8834E")
        trait(arc(-10.2, -8.6, -9.4, -11, -7.2, -9.2), "#1E120C", 0.9)
        for dx in (-1.3, -0.2, 0.9):
            disque(-8.6 + dx, -9.7 - (0.3 if dx < 0.5 else 0), 0.5, "#FFFFFF")
        disque(-8.0, -8.4, 0.2, "#1E120C")
        remplir(rect(-11.6, -0.8, 4.0, 1.8, 0.4), "#C0362C")
        ligne(-6.0, -6.8, -3.0, 4.4, "#7A4E28", 0.6)
        ovale(-2.7, 5.4, 0.75, 1.9, "#9C6A3A", -16)
        trait(arc(-9.6, -5.2, -7.6, -3.0, -5.6, -5.0), "#B06C40", 1.05)
        disque(-5.6, -5.2, 0.6, "#C8834E")
        # Coque fuselée à étraves relevées
        coque = courbe(
            (-19, -3.6),
            (-16, -0.4, -14, 0.2, -10, 0.2),
            (-3, 0.6, 7, 0.6, 13, 0.0),
            (16, -0.6, 18, -2.6, 20, -5.4),
            (19.4, -1.0, 17, 3.0, 11, 3.8),
            (4, 4.8, -7, 4.8, -13, 3.6),
            (-17, 2.4, -18.6, -0.6, -19, -3.6),
        )
        remplir(coque, degrade(-1, 5, "#B4542E", "#7E3420", "#4A1E14"))
        trait(coque, "#2E1208", 0.3)
        lisse = courbe(
            (-19, -3.6),
            (-16, -0.4, -14, 0.2, -10, 0.2),
            (-3, 0.6, 7, 0.6, 13, 0.0),
            (16, -0.6, 18, -2.6, 20, -5.4),
            ferme=False,
        )
        trait(lisse, "#F2CE8E", 0.55)
        if detail:
            for i in range(15):
                px = -12.6 + i * 1.75
                remplir(
                    poly(
                        (px, 2.4), (px + 0.65, 1.4), (px + 1.3, 2.4), (px + 0.65, 3.4)
                    ),
                    "#F6E3BC",
                )
        trait(arc(-21, 3.6, 0, 6.6, 22, 3.0), rgba("#FFFFFF", 200), 0.5)
        painter.restore()

    # 1.8 -- Vie du lagon ------------------------------------------------------

    def raie_manta(x, y, e, angle):
        painter.save()
        painter.translate(x, y)
        painter.rotate(angle)
        painter.scale(e, e)
        forme = courbe(
            (0, -4),
            (2.5, -4, 5, -3, 11, 1.5),
            (6, 1.0, 3.5, 2.5, 1.2, 4),
            (0.4, 4.6, -0.4, 4.6, -1.2, 4),
            (-3.5, 2.5, -6, 1.0, -11, 1.5),
            (-5, -3, -2.5, -4, 0, -4),
        )
        remplir(forme.translated(1.2, 2.6), rgba("#05404C", 80))
        trait(arc(0, 4, 1.5, 8, -0.5, 11), rgba("#12303C", 220), 0.45)
        remplir(forme, rgba("#183A48", 225))
        for s in (-1, 1):
            trait(arc(s * 1.3, -3.8, s * 2.4, -5.6, s * 1.2, -6.4), "#183A48", 0.8)
            ovale(s * 3.2, -1.2, 2.0, 0.8, rgba("#E8F4F4", 130), s * 28)
            disque(s * 1.9, -3.0, 0.3, "#04121A")
        painter.restore()

    def poisson(x, y, e, sens, corps, bande):
        """Poisson-papillon."""
        painter.save()
        painter.translate(x, y)
        painter.scale(e * sens, e)
        remplir(poly((-2.0, 0), (-3.8, -1.5), (-3.3, 0), (-3.8, 1.5)), corps)
        forme = courbe(
            (-2.4, 0),
            (-1.5, -2.6, 1.4, -2.6, 3.2, -0.2),
            (1.4, 2.5, -1.5, 2.5, -2.4, 0),
        )
        remplir(forme, corps)
        painter.save()
        painter.setClipPath(forme, Qt.ClipOperation.IntersectClip)
        for px in (-1.0, 1.6):
            ligne(px, -3, px - 0.3, 3, bande, 0.6)
        painter.restore()
        trait(forme, rgba("#10303A", 190), 0.2)
        disque(1.7, -0.4, 0.45, "#FFFFFF")
        disque(1.85, -0.4, 0.27, "#050505")
        painter.restore()

    def corail(x, y, e, couleur, graine):
        alea = random.Random(graine)

        def branche(px, py, angle, long_, ep, niveau):
            a = math.radians(angle)
            qx, qy = px + math.cos(a) * long_, py + math.sin(a) * long_
            ligne(px, py, qx, qy, couleur, ep)
            disque(qx, qy, ep * 0.6, QColor(couleur).lighter(135))
            if niveau > 0:
                for d in (-32, 30):
                    branche(
                        qx,
                        qy,
                        angle + d + alea.uniform(-10, 10),
                        long_ * 0.75,
                        ep * 0.72,
                        niveau - 1,
                    )

        for a in (-130, -92, -52):
            branche(x, y, a, 3.0 * e, 1.1 * e, 2 if detail else 1)

    # 1.9 -- Tiki, perle et fleurs ---------------------------------------------

    def tiki(x, y):
        """Tiki marquisien de pierre ; (x, y) = base."""
        ovale(x + 1, y + 1.2, 9, 1.8, rgba("#063A40", 130))
        remplir(
            courbe(
                (x - 8, y + 1.5),
                (x - 6, y - 2.6, x + 6, y - 2.8, x + 8, y + 1.2),
                (x + 4, y + 3, x - 4, y + 3, x - 8, y + 1.5),
            ),
            degrade(y - 2, y + 3, "#9C968A", "#57524A"),
        )
        pierre = degrade(y - 18, y, "#B9B2A2", "#8C857A", "#66605A")
        jambes = poly(
            (x - 4.2, y - 0.6),
            (x - 3.8, y - 5),
            (x + 3.8, y - 5),
            (x + 4.2, y - 0.6),
            (x + 1.2, y - 0.6),
            (x, y - 2.8),
            (x - 1.2, y - 0.6),
        )
        buste = rect(x - 3.8, y - 9.4, 7.6, 5.0, 1.6)
        tete = courbe(
            (x - 4.6, y - 9.2),
            (x - 5.6, y - 12, x - 5.2, y - 17.4, x - 2.8, y - 18.2),
            (x - 0.8, y - 18.8, x + 0.8, y - 18.8, x + 2.8, y - 18.2),
            (x + 5.2, y - 17.4, x + 5.6, y - 12, x + 4.6, y - 9.2),
            (x + 2, y - 8.4, x - 2, y - 8.4, x - 4.6, y - 9.2),
        )
        for forme in (jambes, buste, tete):
            remplir(forme, pierre)
            trait(forme, "#3E3A34", 0.35)
        sombre = "#3E3A34"
        ligne(x - 4.6, y - 16.4, x + 4.6, y - 16.4, sombre, 0.45)
        for s in (-1, 1):
            ovale(x + s * 2.2, y - 14.2, 1.9, 1.55, sombre)
            ovale(x + s * 2.2, y - 14.2, 1.35, 1.05, "#CFC8B8")
            disque(x + s * 2.2, y - 14.2, 0.55, sombre)
            trait(
                courbe(
                    (x + s * 3.6, y - 8.8),
                    (x + s * 4.8, y - 6, x + s * 3.0, y - 5.4, x + s * 0.6, y - 6.2),
                    ferme=False,
                ),
                sombre,
                0.55,
            )
            disque(x + s * 4.9, y - 13.6, 0.7, "#8C857A")
        trait(arc(x - 1.2, y - 12.4, x, y - 11.6, x + 1.2, y - 12.4), sombre, 0.5)
        ovale(x, y - 10.4, 3.0, 0.85, sombre)
        ligne(x - 2.6, y - 10.4, x + 2.6, y - 10.4, "#CFC8B8", 0.25)
        disque(x, y - 5.6, 0.45, sombre)
        if detail:
            alea = random.Random(9)
            for _ in range(45):
                disque(
                    x + alea.uniform(-4, 4),
                    y - alea.uniform(1, 18),
                    alea.uniform(0.12, 0.35),
                    rgba(alea.choice(("#4E7A3C", "#E8E2D0", "#3E3A34")), 110),
                )
        # Collier de tiaré
        for i in range(9):
            t = i / 8
            disque(
                x - 3.8 + 7.6 * t,
                y - 9.0 + math.sin(t * math.pi) * 2.0,
                0.62,
                "#FFFFFF",
            )
            disque(
                x - 3.8 + 7.6 * t, y - 9.0 + math.sin(t * math.pi) * 2.0, 0.2, "#F2B91E"
            )

    def perle(x, y):
        """Huître perlière et perle noire de Tahiti."""
        ovale(x, y + 2.4, 7, 1.2, rgba("#063A40", 120))
        valve = courbe(
            (x - 5.8, y + 0.8),
            (x - 7, y - 5, x - 2.5, y - 8, x + 1, y - 7.4),
            (x + 5.5, y - 6.8, x + 7, y - 2.5, x + 5.8, y + 0.8),
            (x + 2, y + 1.8, x - 2, y + 1.8, x - 5.8, y + 0.8),
        )
        remplir(valve, "#3A3A40")
        nacre = QRadialGradient(QPointF(x - 1, y - 2.5), 6)
        for t, c in (
            (0, "#FFF6F2"),
            (0.4, "#D9E8F4"),
            (0.7, "#E8D0E4"),
            (1, "#8FA89C"),
        ):
            nacre.setColorAt(t, QColor(c))
        painter.save()
        painter.translate(x, y - 0.2)
        painter.scale(0.86, 0.84)
        painter.translate(-x, -y)
        remplir(valve, nacre)
        painter.restore()
        for i in range(-3, 4):
            trait(
                arc(
                    x,
                    y + 0.6,
                    x + i * 1.0,
                    y - 2.5,
                    x + i * 1.75,
                    y - 5.6 + abs(i) * 0.5,
                ),
                rgba("#7A8C9A", 110),
                0.18,
            )
        basse = courbe(
            (x - 6, y + 0.6),
            (x - 3, y + 1.9, x + 3, y + 1.9, x + 6, y + 0.6),
            (x + 4, y + 4.0, x - 4, y + 4.0, x - 6, y + 0.6),
        )
        remplir(basse, degrade(y, y + 3.6, "#6A6A72", "#2A2A30"))
        g = QRadialGradient(QPointF(x - 0.9, y - 1.4), 3.6)
        for t, c in (
            (0, "#D8F0E8"),
            (0.22, "#6E8C94"),
            (0.6, "#2A3444"),
            (1, "#0E0E18"),
        ):
            g.setColorAt(t, QColor(c))
        disque(x, y - 0.4, 2.4, g)
        disque(x - 0.85, y - 1.25, 0.45, "#FFFFFF")

    def feuille(x, y, angle, long_, sombre, clair):
        painter.save()
        painter.translate(x, y)
        painter.rotate(angle)
        forme = courbe(
            (0, 0),
            (long_ * 0.2, -long_ * 0.38, long_ * 0.75, -long_ * 0.3, long_, 0),
            (long_ * 0.75, long_ * 0.28, long_ * 0.2, long_ * 0.34, 0, 0),
        )
        remplir(forme, degrade(-long_ * 0.28, long_ * 0.28, clair, sombre))
        trait(forme, "#08281C", 0.2)
        trait(arc(0, 0, long_ * 0.5, -long_ * 0.04, long_ * 0.92, 0), "#B8DA7A", 0.3)
        if detail:
            for k in (0.2, 0.36, 0.52, 0.68):
                for s in (-1, 1):
                    trait(
                        arc(
                            long_ * k,
                            0,
                            long_ * (k + 0.1),
                            s * long_ * 0.06,
                            long_ * (k + 0.17),
                            s * long_ * 0.19 * (1 - k * 0.4),
                        ),
                        rgba("#B8DA7A", 130),
                        0.18,
                    )
        painter.restore()

    def tiare(x, y, r, angle=0):
        """Tiaré Tahiti : pétales étroits en hélice, d'un blanc pur."""
        for i in range(7):
            painter.save()
            painter.translate(x, y)
            painter.rotate(i * 360 / 7 + angle)
            petale = courbe(
                (0, 0),
                (-r * 0.16, -r * 0.4, -r * 0.46, -r * 1.0, r * 0.04, -r * 1.3),
                (r * 0.54, -r * 1.12, r * 0.36, -r * 0.4, 0, 0),
            )
            remplir(petale, degrade(-r * 1.3, 0, "#FFFFFF", "#FFFFFF", "#E4E8CC"))
            trait(petale, "#A9B49C", 0.16)
            trait(
                arc(0, -r * 0.15, -r * 0.04, -r * 0.7, r * 0.06, -r * 1.1),
                rgba("#B9C4A4", 170),
                0.16,
            )
            painter.restore()
        disque(x, y, r * 0.22, "#D8DC8A")
        for i in range(5):
            a = math.radians(i * 72 + 20)
            disque(
                x + math.cos(a) * r * 0.13,
                y + math.sin(a) * r * 0.13,
                r * 0.08,
                "#F2B91E",
            )

    def hibiscus(x, y, r):
        for i in range(5):
            a = i * 72 - 90
            px = x + math.cos(math.radians(a)) * r * 0.6
            py = y + math.sin(math.radians(a)) * r * 0.6
            ovale(px, py, r * 0.68, r * 0.55, "#B81432", a)
            ovale(px, py, r * 0.56, r * 0.44, "#E6283E", a)
            if detail:
                for k in (-0.3, 0, 0.3):
                    ligne(
                        x,
                        y,
                        px + math.cos(math.radians(a + 90)) * r * k,
                        py + math.sin(math.radians(a + 90)) * r * k,
                        rgba("#FF8A8A", 150),
                        0.14,
                    )
        disque(x, y, r * 0.3, "#7A0A22")
        ligne(x, y, x + r * 0.55, y - r * 0.75, "#F6C945", r * 0.15)
        for dx, dy in ((0.55, -0.75), (0.66, -0.66), (0.44, -0.84)):
            disque(x + dx * r, y + dy * r, r * 0.1, "#FF9A1E")

    def premier_plan():
        for x, y, a, l in (
            (-3, 101, -72, 17),
            (1, 102, -38, 16),
            (2, 103, -12, 14),
            (-4, 93, -30, 12),
            (101, 102, -106, 18),
            (99, 103, -145, 19),
            (102, 93, -158, 14),
            (86, 103, -122, 15),
            (103, 98, -130, 16),
            (72, 104, -55, 10),
        ):
            feuille(x, y, a, l, "#0D4430", "#3C9050")
        hibiscus(5, 95, 3.9)
        for x, y, a, l in (
            (86, 91, -170, 9),
            (87, 90, -100, 8.5),
            (89, 93, -28, 10),
            (83, 96, 165, 8),
        ):
            feuille(x, y, a, l, "#175A38", "#5AAC55")
        tiare(85, 92.5, 4.8, 8)
        tiare(94.5, 96, 3.4, 30)
        tiare(75.5, 97, 2.7, -12)
        tiare(13, 98, 2.6, 20)

    # 1.10 -- Drapeau ----------------------------------------------------------

    def drapeau():
        x0, y0, larg, haut = 8.0, 6.0, 23.0, 15.4

        def onde(t):
            return math.sin(t * math.pi * 2.2) * 1.15 * t

        def bande(v1, v2):
            pts = [i / 20 for i in range(21)]
            return poly(
                *[(x0 + t * larg, y0 + v1 * haut + onde(t)) for t in pts],
                *[(x0 + t * larg, y0 + v2 * haut + onde(t)) for t in reversed(pts)]
            )

        ligne(x0 - 0.5, y0 - 1.5, x0 - 0.5, 61, "#5E4024", 0.9)
        ligne(x0 - 0.7, y0 - 1.5, x0 - 0.7, 61, "#D9B87C", 0.3)
        disque(x0 - 0.5, y0 - 2.1, 0.95, "#E3B53B")
        remplir(bande(0, 0.25), "#CE1126")
        remplir(bande(0.25, 0.75), "#FFFFFF")
        remplir(bande(0.75, 1), "#CE1126")
        embleme(x0 + larg / 2, y0 + haut / 2 + onde(0.5), 4.7)
        plis = QLinearGradient(x0, 0, x0 + larg, 0)
        for t, c in (
            (0, rgba("#000000", 0)),
            (0.22, rgba("#FFFFFF", 55)),
            (0.45, rgba("#000000", 40)),
            (0.68, rgba("#000000", 0)),
            (0.82, rgba("#FFFFFF", 45)),
            (1, rgba("#000000", 50)),
        ):
            plis.setColorAt(t, c)
        remplir(bande(0, 1), plis)
        trait(bande(0, 1), rgba("#3A0A0A", 150), 0.25)

    def embleme(x, y, r):
        """Soleil, mer en vagues et pirogue double aux cinq personnages."""
        forme = QPainterPath()
        forme.addEllipse(QPointF(x, y), r, r)
        painter.save()
        painter.setClipPath(forme, Qt.ClipOperation.IntersectClip)
        remplir(forme, "#FFFFFF")
        for i in range(9):
            a1 = math.pi + i * math.pi / 9 + 0.04
            a2 = a1 + math.pi / 9 - 0.12
            remplir(
                poly(
                    (x, y + 0.5),
                    (x + math.cos(a1) * r * 1.2, y + 0.5 + math.sin(a1) * r * 1.2),
                    (x + math.cos(a2) * r * 1.2, y + 0.5 + math.sin(a2) * r * 1.2),
                ),
                "#E8A81E",
            )
        remplir(rect(x - r, y + 0.5, 2 * r, r), "#1F5CA8")
        for k in range(3):
            yy = y + 1.5 + k * 1.15
            vague = QPainterPath(QPointF(x - r, yy))
            for i in range(6):
                px = x - r + i * r / 3
                vague.quadTo(QPointF(px + r / 12, yy - 0.55), QPointF(px + r / 6, yy))
                vague.quadTo(QPointF(px + r / 4, yy + 0.55), QPointF(px + r / 3, yy))
            trait(vague, "#FFFFFF", 0.38)
        painter.restore()
        # Pirogue et équipage
        remplir(
            courbe(
                (x - 4.0, y - 0.2),
                (x - 2.5, y + 1.6, x + 2.5, y + 1.6, x + 4.0, y - 0.2),
                (x + 1.5, y + 0.6, x - 1.5, y + 0.6, x - 4.0, y - 0.2),
            ),
            "#B51E24",
        )
        for i in range(5):
            px = x - 2.2 + i * 1.1
            ligne(px, y + 0.5, px, y - 0.6, "#B51E24", 0.5)
            disque(px, y - 1.0, 0.35, "#B51E24")
        trait(forme, "#B51E24", 0.3)

    # 1.11 -- Composition ------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipPath(rect(0, 0, 100, 100, 3), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        if avec_ciel:
            ciel()
        if avec_drapeau:
            drapeau()
        reliefs_lointains()
        montagne()
        lagon()
        motu()

        ponton()
        fare(93, 68.5, 0.42)
        pirogue(36, 74.5)
        raie_manta(45, 88.5, 0.88, -38)
        for x, y, e, s, c, b in (
            (33, 93, 1.0, 1, "#FFD426", "#1E1E28"),
            (38.5, 96.5, 0.75, 1, "#FFD426", "#1E1E28"),
            (60, 84, 0.7, -1, "#FF8A2A", "#FFFFFF"),
            (30, 87, 0.6, 1, "#3FA8F4", "#0E3A7A"),
        ):
            poisson(x, y, e, s, c, b)
        corail(31, 101, 1.1, "#E8607A", 1)
        corail(56, 101, 0.9, "#F28A3A", 2)
        corail(67, 102, 1.2, "#B45AB4", 3)
        fare(70, 81, 0.95)
        grand_cocotier()
        tiki(18, 93.5)
        perle(62, 95)
        premier_plan()

        if avec_ciel:
            paille_en_queue(65, 13, 0.95, -10)
            paille_en_queue(74.5, 27, 0.6, 6)
            paille_en_queue(32, 24, 0.55, -4)
    finally:
        painter.restore()
