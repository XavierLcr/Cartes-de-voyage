################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.196 – Sainte-Lucie                                                       #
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


def draw_saint_lucia_icon(
    painter: QPainter,
    centre: QPointF,
    taille: float,
    avec_ciel: bool = True,
):
    """
    Dessine une illustration de Sainte-Lucie dans une zone locale de 100 x 100.

    Les deux Pitons en perspective sous une lumière de fin d'après-midi, la
    baie de Soufrière, un voilier, la végétation tropicale, le perroquet
    Jacquot et le drapeau. La densité des détails suit la taille demandée.
    avec_ciel=False conserve la transparence du ciel.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 400))
    soleil = QPointF(84, 33)
    horizon = 63

    # 1.1 -- Outils ------------------------------------------------------------

    def poly(*points):
        path = QPainterPath(QPointF(*points[0]))
        for p in points[1:]:
            path.lineTo(*p)
        path.closeSubpath()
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

    def mix(c1, c2, t):
        a, b = QColor(c1), QColor(c2)
        return QColor(
            int(a.red() + (b.red() - a.red()) * t),
            int(a.green() + (b.green() - a.green()) * t),
            int(a.blue() + (b.blue() - a.blue()) * t),
        )

    def degrade(y1, y2, *couleurs):
        g = QLinearGradient(0, y1, 0, y2)
        for i, c in enumerate(couleurs):
            g.setColorAt(i / (len(couleurs) - 1), QColor(c))
        return g

    def remplir(path, couleur):
        painter.fillPath(
            path, QBrush(QColor(couleur) if isinstance(couleur, str) else couleur)
        )

    def trait(path, couleur, epaisseur):
        pen = QPen(QColor(couleur), epaisseur)
        pen.setCapStyle(Qt.PenCapStyle.RoundCap)
        pen.setJoinStyle(Qt.PenJoinStyle.RoundJoin)
        painter.strokePath(path, pen)

    def ligne(x1, y1, x2, y2, couleur, epaisseur):
        path = QPainterPath(QPointF(x1, y1))
        path.lineTo(x2, y2)
        trait(path, couleur, epaisseur)

    def ovale(x, y, rx, ry, couleur):
        path = QPainterPath()
        path.addEllipse(QPointF(x, y), rx, ry)
        remplir(path, couleur)

    def halo(x, y, rx, ry, couleur):
        """Tache de lumière ou de brume aux bords fondus."""
        painter.save()
        painter.translate(x, y)
        painter.scale(rx / 10, ry / 10)
        g = QRadialGradient(QPointF(0, 0), 10)
        g.setColorAt(0, couleur)
        g.setColorAt(1, rgba(couleur, 0))
        ovale(0, 0, 10, 10, g)
        painter.restore()

    # 1.2 -- Ciel, soleil et nuages --------------------------------------------

    def nuage(x, y, e, graine):
        alea = random.Random(graine)
        path = QPainterPath()
        path.setFillRule(Qt.FillRule.WindingFill)
        for i in range(11):
            dx = (i - 5) * 2.1 * e
            r = (3.4 - abs(i - 5) * 0.42) * e * alea.uniform(0.8, 1.25)
            path.addEllipse(QPointF(x + dx, y - r * 0.55), r, r)
        path = path.simplified().intersected(
            poly(
                (x - 20 * e, y - 12 * e),
                (x + 20 * e, y - 12 * e),
                (x + 20 * e, y),
                (x - 20 * e, y),
            )
        )
        remplir(path, degrade(y - 7 * e, y, "#FFF6E4", "#F7C9A8", "#B58DB0"))
        vers = 1 if soleil.x() > x else -1
        remplir(
            path.subtracted(path.translated(-vers * 0.8 * e, 0.7 * e)),
            rgba("#FFE9A8", 230),
        )

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, horizon),
            degrade(0, horizon, "#1D4E94", "#3F8FC4", "#93CBD0", "#FFDC9C", "#FFB47A"),
        )
        sx, sy = soleil.x(), soleil.y()
        halo(sx, sy, 52, 44, rgba("#FFD57A", 170))
        for i in range(18):  # rayons
            a = math.radians(i * 20 + 7)
            l = 62 if i % 2 else 44
            remplir(
                poly(
                    (sx, sy),
                    (sx + l * math.cos(a - 0.045), sy + l * math.sin(a - 0.045)),
                    (sx + l * math.cos(a + 0.045), sy + l * math.sin(a + 0.045)),
                ),
                rgba("#FFF2C0", 24),
            )
        halo(sx, sy, 17, 17, rgba("#FFF3BF", 240))
        ovale(sx, sy, 6.6, 6.6, "#FFF8DA")
        nuage(43, 15, 0.62, 4)
        nuage(96, 48, 0.9, 9)
        nuage(74, 56, 0.55, 2)
        nuage(5, 37, 0.75, 6)
        for y, x, l in ((23, 62, 30), (27, 74, 24), (43, 70, 22)):
            trait(arc(x, y, x + l / 2, y - 1.2, x + l, y), rgba("#FFF0CC", 140), 0.7)

    def oiseaux():
        for x, y, e in ((66, 14, 1.0), (72, 18, 0.7), (61, 20, 0.5)):
            trait(arc(x - 3 * e, y, x - 1.4 * e, y - 2 * e, x, y), "#26314F", 0.55 * e)
            trait(arc(x, y, x + 1.4 * e, y - 2 * e, x + 3 * e, y), "#26314F", 0.55 * e)

    # 1.3 -- Les Pitons --------------------------------------------------------

    def rugueux(points, graine, force):
        """Déplacement de points milieux : donne une crête naturelle."""
        alea = random.Random(graine)
        for passe in range(3):
            nouveaux = [points[0]]
            for (ax, ay), (bx, by) in zip(points, points[1:]):
                f = force / (passe + 1)
                nouveaux.append(
                    (
                        (ax + bx) / 2 + alea.uniform(-f, f),
                        (ay + by) / 2 + alea.uniform(-f, f),
                    )
                )
                nouveaux.append((bx, by))
            points = nouveaux
        return points

    def piton(contour, arete, falaises, graine, brume, nb_arbres):
        brume_c = "#9CB8C4"
        bord = rugueux(contour, graine, 1.0)
        forme = poly(*bord)
        sommet = min(range(len(bord)), key=lambda i: bord[i][1])
        crete = rugueux(arete, graine + 1, 1.3)
        face = poly(*crete, *reversed(bord[sommet:])).intersected(forme)
        haut, bas = bord[sommet][1], max(p[1] for p in bord)

        remplir(
            forme,
            degrade(
                haut,
                bas,
                mix("#2E5367", brume_c, brume),
                mix("#123B38", brume_c, brume),
            ),
        )
        remplir(
            face,
            degrade(
                haut,
                bas,
                mix("#C9A255", brume_c, brume),
                mix("#4E7D35", brume_c, brume),
            ),
        )

        painter.save()
        painter.setClipPath(forme, Qt.ClipOperation.IntersectClip)

        # Canopée : des milliers de petites cimes, éclairées côté soleil
        alea = random.Random(graine + 2)
        boite = forme.boundingRect()
        arbres = []
        while len(arbres) < int(nb_arbres * densite):
            p = QPointF(
                alea.uniform(boite.left(), boite.right()),
                alea.uniform(boite.top(), boite.bottom()),
            )
            if forme.contains(p):
                arbres.append(p)
        for p in sorted(arbres, key=lambda q: q.y()):
            t = (p.y() - haut) / (bas - haut)
            r = (0.38 + 0.75 * t) * alea.uniform(0.7, 1.3)
            if face.contains(p):
                fond, clair = alea.choice(
                    (
                        ("#3F6B2C", "#A9B84A"),
                        ("#54752B", "#D8B650"),
                        ("#2F5E2E", "#7FA63F"),
                    )
                )
            else:
                fond, clair = alea.choice(
                    (
                        ("#0F3036", "#245256"),
                        ("#143A3A", "#2E6058"),
                        ("#173447", "#31596A"),
                    )
                )
            ovale(
                p.x() - r * 0.25,
                p.y() + r * 0.35,
                r,
                r * 0.85,
                mix(fond, brume_c, brume),
            )
            ovale(
                p.x() + r * 0.25,
                p.y() - r * 0.15,
                r * 0.68,
                r * 0.6,
                mix(clair, brume_c, brume),
            )

        # Ravines qui descendent du sommet
        alea = random.Random(graine + 3)
        sx, sy = bord[sommet]
        for i in range(7):
            fx = boite.left() + boite.width() * (i + 0.6) / 7.4
            fy = bas - alea.uniform(0, 14)
            trait(
                arc(
                    sx + (fx - sx) * 0.12,
                    sy + 6,
                    sx + (fx - sx) * 0.75,
                    sy + (fy - sy) * 0.4,
                    fx,
                    fy,
                ),
                rgba(mix("#08222A", brume_c, brume), 100),
                alea.uniform(0.5, 1.1),
            )

        # Parois de roche nue, striées verticalement
        for k, paroi in enumerate(falaises):
            roc = poly(*rugueux(list(paroi) + [paroi[0]], graine + 10 + k, 0.9))
            r = roc.boundingRect()
            remplir(
                roc,
                degrade(
                    r.top(),
                    r.bottom(),
                    mix("#E8B27A", brume_c, brume),
                    mix("#7A6258", brume_c, brume),
                ),
            )
            painter.save()
            painter.setClipPath(roc, Qt.ClipOperation.IntersectClip)
            for i in range(int(24 * densite) + 5):
                x = alea.uniform(r.left(), r.right())
                y = alea.uniform(r.top(), r.bottom())
                l = alea.uniform(1.5, 6)
                ligne(
                    x, y, x - 0.4, y + l, rgba("#4A3440", 130), alea.uniform(0.2, 0.6)
                )
                ligne(x + 0.55, y, x + 0.15, y + l * 0.8, rgba("#FFD9A0", 120), 0.25)
            painter.restore()
        painter.restore()

        # Liseré doré sur le flanc exposé
        lisere = QPainterPath(QPointF(*bord[sommet]))
        for p in bord[sommet + 1 :]:
            lisere.lineTo(*p)
        trait(lisere, rgba("#FFD880", int(220 * (1 - brume))), 0.65)

    def les_pitons():
        # Gros Piton, en retrait : large, sommet arrondi, voilé par la distance
        piton(
            [
                (-8, 67),
                (4, 54),
                (13, 40),
                (20, 30),
                (25, 25.5),
                (30, 24.5),
                (35, 27),
                (40, 35),
                (47, 46),
                (56, 56),
                (67, 67),
            ],
            [(30, 24.5), (31, 36), (37, 47), (36, 57), (42, 67)],
            (
                ((31, 27), (35, 29), (38, 36), (35, 40), (33, 34)),
                ((18, 37), (21, 35), (20, 45), (16, 50), (15, 44)),
            ),
            11,
            0.42,
            1500,
        )
        halo(30, 60, 38, 7, rgba("#F4E3D2", 165))
        # Petit Piton, plus proche : aiguille élancée et contrastée
        piton(
            [
                (34, 68),
                (43, 58),
                (49, 44),
                (53, 29),
                (57, 17),
                (60, 12),
                (62.5, 13),
                (65, 19),
                (68, 30),
                (73, 44),
                (80, 55),
                (91, 68),
            ],
            [(60, 12), (60, 24), (63, 35), (60, 47), (64, 57), (62, 68)],
            (
                ((60.5, 15), (64, 20), (66.5, 32), (65, 38), (62, 30), (61.5, 22)),
                ((67, 40), (70, 44), (71, 52), (68, 49)),
                ((55, 29), (57, 27), (55, 42), (51, 49), (52, 39)),
            ),
            31,
            0.0,
            1900,
        )
        halo(12, 63, 24, 4, rgba("#FFF0DC", 150))
        halo(76, 65, 22, 3.5, rgba("#FFE4BE", 140))

    # 1.4 -- Baie, village et voilier ------------------------------------------

    def mer():
        painter.fillRect(
            QRectF(0, horizon, 100, 100 - horizon),
            degrade(horizon, 100, "#F3C58E", "#4FB0B0", "#137C91", "#08476A"),
        )
        # Reflets des deux Pitons : bandes de plus en plus étroites et brisées
        alea = random.Random(21)
        for cx, base, demi, fin, couleur, a0 in (
            (24, 70, 27, 84, "#1D5A66", 130),
            (63, 68.5, 27, 96, "#08333F", 165),
        ):
            h = fin - base
            remplir(
                poly(
                    (cx - demi, base),
                    (cx - demi * 0.55, base + h * 0.45),
                    (cx - 3, fin - 4),
                    (cx + 2, fin),
                    (cx + demi * 0.5, base + h * 0.5),
                    (cx + demi, base),
                ),
                degrade(base, fin, rgba(couleur, a0 * 2 // 3), rgba(couleur, 20)),
            )
            for _ in range(int(170 * densite) + 20):
                t = alea.random()
                y = base + t * h
                x = cx + alea.uniform(-1, 1) * demi * (1.05 - t)
                l = alea.uniform(0.8, 4.5)
                ligne(
                    x - l / 2,
                    y,
                    x + l / 2,
                    y,
                    rgba(couleur, int(a0 * (1 - 0.6 * t))),
                    alea.uniform(0.3, 0.75),
                )
        alea = random.Random(5)
        for _ in range(int(230 * densite) + 25):
            y = horizon + 3 + (alea.random() ** 1.3) * 34
            x = alea.uniform(-3, 100)
            l = alea.uniform(1, 2.5 + (y - horizon) * 0.18)
            clair = alea.random() < 0.55
            ligne(
                x,
                y,
                x + l,
                y,
                rgba("#A8E6DA" if clair else "#06364F", 120),
                0.25 + (y - horizon) * 0.008,
            )
        y = horizon + 1.0
        while y < 92:  # scintillement sous le soleil
            etale = 2 + (y - horizon) * 0.28
            for _ in range(3 if detail else 1):
                x = soleil.x() + alea.uniform(-etale, etale)
                l = alea.uniform(0.8, 2 + (y - horizon) * 0.1)
                ligne(
                    x - l / 2,
                    y,
                    x + l / 2,
                    y,
                    rgba("#FFF0B4", 220),
                    0.4 + (y - horizon) * 0.008,
                )
            y += 1.0 + (y - horizon) * 0.045

    def village():
        rivage = courbe(
            (-2, 70),
            (-2, 61, 10, 62, 20, 64),
            (34, 60, 44, 66, 60, 68),
            (44, 71, 16, 71, -2, 70),
        )
        remplir(rivage, "#1F5138")
        alea = random.Random(8)
        for _ in range(int(150 * densite)):
            x = alea.uniform(0, 54)
            ovale(
                x,
                alea.uniform(64, 68),
                1.1,
                0.9,
                alea.choice(("#2D6B3C", "#4F8A3D", "#17402F")),
            )
        trait(arc(0, 69.6, 30, 70.8, 58, 68.2), "#F4DCA8", 1.0)
        murs = ("#FFF4E0", "#F7A8A0", "#8FD0D8", "#FFD46B", "#FFF4E0", "#B9DE9A")
        for i in range(15):
            x = 10 + i * 2.55 + alea.uniform(-0.5, 0.5)
            y = 68.8 - (i % 3) * 1.1
            l, h = alea.uniform(2, 2.8), alea.uniform(1.6, 2.4)
            remplir(
                poly((x, y - h), (x + l, y - h), (x + l, y), (x, y)),
                murs[i % len(murs)],
            )
            remplir(
                poly(
                    (x - 0.35, y - h), (x + l / 2, y - h - 1.3), (x + l + 0.35, y - h)
                ),
                "#C8452F" if i % 4 else "#8D3A3A",
            )
            if detail:
                remplir(
                    poly(
                        (x + 0.5, y - h + 0.5),
                        (x + 1, y - h + 0.5),
                        (x + 1, y - 0.5),
                        (x + 0.5, y - 0.5),
                    ),
                    "#35526B",
                )
        # Église de Soufrière
        remplir(poly((23, 63), (25.6, 63), (25.6, 69), (23, 69)), "#FFF8EA")
        remplir(poly((22.7, 63), (24.3, 58.8), (25.9, 63)), "#9E3B30")
        ligne(24.3, 58.8, 24.3, 57.4, "#FFF8EA", 0.3)

    def rochers_du_rivage():
        alea = random.Random(33)
        x = 53.0
        while x < 91:
            r = alea.uniform(0.5, 2.1) * (1 - max(0, x - 82) / 12)
            y = 68.9 + alea.uniform(-0.4, 0.4)
            sx, sy = x + alea.uniform(-0.4, 0.4) * r, y - r * alea.uniform(0.8, 1.5)
            remplir(
                poly(
                    (x - r, y),
                    (x - r * 0.7, y - r * 0.7),
                    (sx, sy),
                    (x + r * 0.8, y - r * 0.6),
                    (x + r * 1.1, y),
                ),
                "#343B38",
            )
            remplir(
                poly(
                    (sx, sy),
                    (x + r * 0.8, y - r * 0.6),
                    (x + r * 1.1, y),
                    (x + r * 0.2, y - r * 0.2),
                ),
                alea.choice(("#A98562", "#8E7358", "#C29C6E")),
            )
            x += r * alea.uniform(1.0, 2.4)
        trait(
            courbe(
                (50, 69.6),
                (62, 71, 70, 68.6, 80, 69.7),
                (85, 70.2, 89, 69, 93, 68.6),
                ferme=False,
            ),
            "#F6FFF8",
            0.6,
        )

    def voilier():
        ovale(43, 83.6, 8, 0.8, rgba("#063247", 120))
        ligne(43, 66.5, 43, 81, "#5A3A2E", 0.5)
        remplir(
            courbe(
                (43.5, 67), (47, 70, 50.5, 75, 50.5, 79.5), (48, 79, 45, 79.3, 43.5, 80)
            ),
            degrade(67, 80, "#FFFDF2", "#F4C99A"),
        )
        remplir(
            courbe(
                (42.4, 69), (40, 72, 37.5, 76, 36, 80), (38, 79.2, 40.5, 79.3, 42.4, 80)
            ),
            "#F6E3CB",
        )
        remplir(poly((35, 80.8), (52, 80.3), (49, 83.3), (38, 83.5)), "#7E2F36")
        ligne(35.5, 81.2, 51.3, 80.8, "#FFE9C4", 0.45)
        for k in range(3):
            ligne(
                38 + k * 1.5,
                85 + k * 1.4,
                49 - k * 1.5,
                85 + k * 1.4,
                rgba("#FFF2DA", 150 - k * 40),
                0.4,
            )

    # 1.5 -- Végétation du premier plan ----------------------------------------

    def fronde(x0, y0, cx, cy, x1, y1, long, c1, c2):
        nervure = arc(x0, y0, cx, cy, x1, y1)
        n = 24 if detail else 11
        for i in range(1, n + 1):
            t = i / n
            p = nervure.pointAtPercent(t)
            a = nervure.angleAtPercent(t)
            L = long * math.sin(math.pi * (0.12 + 0.82 * t))
            for cote, couleur in ((1, c1), (-1, c2)):
                b = math.radians(a + cote * 52)
                fx, fy = p.x() + L * math.cos(b), p.y() - L * math.sin(b) + L * 0.38
                mx, my = (p.x() + fx) / 2, (p.y() + fy) / 2 - L * 0.12
                folio = arc(p.x(), p.y(), mx - 0.7, my - 0.7, fx, fy)
                folio.quadTo(QPointF(mx + 0.7, my + 0.7), p)
                remplir(folio, couleur)
        trait(nervure, "#B5B24C", 0.45)

    def cocotier():
        trait(arc(1, 101, -1, 75, 9, 52), "#4A2F25", 3.6)
        trait(arc(1.9, 101, 0.3, 75, 9.8, 52.5), "#B0774A", 0.8)
        for i in range(13):
            t = i / 13
            y = 101 - 47 * t
            x = (1 - t) ** 2 * 1 + 2 * t * (1 - t) * -1 + t * t * 9
            ligne(x - 1.7, y - 0.4, x + 1.7, y + 0.2, "#2E1D1B", 0.45)
        for args in (
            (-4, 41, -7, 56),
            (3, 34, -3, 37),
            (15, 37, 19, 43),
            (22, 46, 27, 61),
            (18, 57, 17, 69),
            (-2, 52, -5, 71),
        ):
            fronde(9, 52, *args, 7.5, "#14553B", "#2F8148")
        for x, y in ((8, 54), (11, 54.5), (9.6, 56.6)):
            ovale(x, y, 1.7, 1.9, "#7B5127")
            ovale(x + 0.5, y - 0.6, 0.6, 0.7, "#D89C48")

    def feuille(x, y, angle, l, couleur):
        painter.save()
        painter.translate(x, y)
        painter.rotate(angle)
        remplir(
            courbe(
                (0, 0),
                (l * 0.2, -l * 0.42, l * 0.75, -l * 0.34, l, 0),
                (l * 0.75, l * 0.3, l * 0.2, l * 0.36, 0, 0),
            ),
            couleur,
        )
        trait(arc(0, 0, l * 0.5, -l * 0.05, l * 0.93, 0), rgba("#B8D66A", 170), 0.35)
        if detail:
            for k in (0.25, 0.43, 0.61, 0.77):
                for s in (-1, 1):
                    ligne(
                        l * k,
                        -0.01 * l,
                        l * (k + 0.12),
                        s * l * 0.17 * (1 - k * 0.5),
                        rgba("#B8D66A", 90),
                        0.22,
                    )
        painter.restore()

    def massif():
        alea = random.Random(14)
        for i in range(34):
            x = i * 3.1 - 3 + alea.uniform(-1.5, 1.5)
            bas_coins = abs(x - 45) / 55
            y = 101 - bas_coins * 5
            feuille(
                x,
                y,
                alea.uniform(-155, -25),
                alea.uniform(6, 8 + 7 * bas_coins),
                alea.choice(("#0C3B2D", "#145236", "#1F6B3D", "#2C7F40")),
            )

    def hibiscus(x, y, r):
        for i in range(5):
            painter.save()
            painter.translate(x, y)
            painter.rotate(i * 72 + 12)
            petale = courbe(
                (0, 0),
                (-r * 0.9, -r * 0.5, -r * 0.7, -r * 1.3, 0, -r * 1.1),
                (r * 0.7, -r * 1.3, r * 0.9, -r * 0.5, 0, 0),
            )
            remplir(petale, degrade(-r * 1.2, 0, "#FF6A57", "#D91E4A", "#7E0F36"))
            ligne(0, -r * 0.2, 0, -r * 0.85, rgba("#FFB0A0", 150), 0.2)
            painter.restore()
        trait(arc(x, y, x + r * 0.5, y - r * 0.7, x + r, y - r), "#FFD15C", 0.45)
        for dx, dy in ((1, -1), (0.8, -1.15), (1.15, -0.82)):
            ovale(x + dx * r, y + dy * r, 0.42, 0.42, "#FFE680")

    def heliconia(x, y):
        trait(arc(x, y + 14, x - 1, y + 6, x, y), "#2C6B3A", 0.9)
        for i in range(5):
            s = 1 if i % 2 else -1
            yy = y + i * 2.3
            remplir(
                courbe(
                    (x, yy + 1.6),
                    (x + s * 2, yy + 1.8, x + s * 4, yy, x + s * 4.8, yy - 2),
                    (x + s * 3, yy - 0.6, x + s * 1.4, yy - 0.2, x, yy - 0.4),
                ),
                "#E8401F",
            )
            trait(
                arc(x, yy - 0.4, x + s * 2.6, yy - 0.3, x + s * 4.8, yy - 2),
                "#FFD13F",
                0.5,
            )

    # 1.6 -- Perroquet Jacquot (Amazona versicolor) ----------------------------

    def perroquet():
        trait(arc(104, 90, 90, 90, 72, 95), "#4E3226", 2.4)
        trait(arc(103, 89.3, 90, 89.3, 73, 94.3), "#A9744C", 0.55)
        painter.save()
        painter.translate(84, 75)
        remplir(
            poly((4, 13), (10, 26), (8, 27), (6, 25), (4.5, 26), (0, 15)),
            degrade(13, 27, "#2F8F3E", "#C9D83E"),
        )
        corps = courbe(
            (-3.5, 2),
            (-6, 7, -5, 15, 1, 18),
            (7, 20, 10, 13, 7, 6),
            (5, 2, 2, 0, -3.5, 2),
        )
        remplir(corps, degrade(0, 19, "#6FC23C", "#1F7A3A"))
        ovale(-2.6, 8.5, 1.7, 2.8, "#D6313A")
        aile = courbe((1, 5), (7, 4, 10, 11, 8.5, 22), (5, 19, 0, 14, 1, 5))
        remplir(aile, degrade(5, 22, "#2E8B3C", "#17603F", "#1E4FA8"))
        if detail:
            for i in range(5):
                for j in range(3 if i < 3 else 2):
                    x, y = 2 + j * 1.9 + (i % 2) * 0.8, 7 + i * 2.2
                    trait(
                        arc(x, y, x + 0.9, y + 1.6, x + 1.9, y),
                        rgba("#C4EE6A", 190),
                        0.3,
                    )
        ovale(0, 0, 4.6, 4.8, "#55AE3C")
        ovale(-1.3, -0.7, 3.2, 3.5, "#2577C9")  # face bleue
        ovale(-0.7, -2.8, 2.4, 1.4, "#4BA3E3")
        remplir(
            courbe(
                (-3.8, -0.8),
                (-7, -0.8, -7.4, 2.4, -5.6, 4.4),
                (-5.4, 2.6, -4.2, 2.2, -2.8, 2.1),
            ),
            "#E9DCC4",
        )
        trait(arc(-5.6, 1.6, -4.4, 1.0, -3, 1.6), "#6B5A50", 0.3)
        ovale(-0.8, -0.9, 1.25, 1.25, "#F59A23")
        ovale(-1, -0.9, 0.68, 0.68, "#160D0B")
        ovale(-1.25, -1.15, 0.22, 0.22, "#FFFFFF")
        for x in (-0.5, 3):
            trait(arc(x, 17.5, x - 1.4, 19, x - 0.6, 20.5), "#8C8178", 0.9)
        painter.restore()

    # 1.7 -- Drapeau -----------------------------------------------------------

    def drapeau():
        painter.save()
        painter.translate(4, 4)
        fond = QPainterPath()
        fond.addRoundedRect(QRectF(0, 0, 22, 11), 1.4, 1.4)
        trait(fond, "#FFF1D6", 1.6)
        remplir(fond, "#65CFFF")
        remplir(poly((7, 9.6), (11, 1.6), (15, 9.6)), "#FFFFFF")
        remplir(poly((7.8, 9.6), (11, 3.0), (14.2, 9.6)), "#000000")
        remplir(poly((7, 9.6), (11, 5.5), (15, 9.6)), "#FCD116")
        painter.restore()

    # 1.8 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        if avec_ciel:
            ciel()
            oiseaux()
        mer()
        les_pitons()
        village()
        rochers_du_rivage()
        voilier()
        cocotier()
        massif()
        heliconia(27, 87)
        hibiscus(15, 91, 4.2)
        hibiscus(22, 96, 2.8)
        hibiscus(68, 96, 3.2)
        perroquet()
        drapeau()
    finally:
        painter.restore()
