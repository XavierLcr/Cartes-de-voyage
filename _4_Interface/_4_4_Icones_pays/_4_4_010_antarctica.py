################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.010 – Antarctique                                                        #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


import math
import random

from contextlib import contextmanager

from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import (
    QBrush,
    QColor,
    QGradient,
    QLinearGradient,
    QPainter,
    QPainterPath,
    QPen,
    QRadialGradient,
)


# 1 -- Fonction de création du dessin ------------------------------------------


def draw_antarctica_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    Nuit polaire en Antarctique : une aurore australe ondule au-dessus des monts
    Transantarctiques et de la base Halley VI, posée sur ses skis. Les manchots
    empereurs se serrent autour d'un poussin, près du pôle Sud cérémoniel et de ses
    fanions ; un phoque de Weddell somnole au bord de la banquise. Le continent n'a
    pas de drapeau officiel ; la frise évoque une carotte de glace.

    La densité des textures suit la taille demandée.
    """

    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (74.0, 60.0)  # foyer de la lueur à l'horizon

    # 1.1 -- Outils ------------------------------------------------------------

    def nombre(n):
        """Nombre d'éléments de texture, adapté à la taille."""
        return max(4, int(n * densite))

    def rgba(couleur, alpha=255):
        q = QColor(couleur)
        q.setAlpha(max(0, min(255, int(alpha))))
        return q

    def mix(c1, c2, t):
        a, b = QColor(c1), QColor(c2)
        t = max(0.0, min(1.0, t))
        return QColor(
            int(a.red() + (b.red() - a.red()) * t),
            int(a.green() + (b.green() - a.green()) * t),
            int(a.blue() + (b.blue() - a.blue()) * t),
        )

    def trace(depart, *segments, ferme=True):
        """Contour : 2 valeurs = droite, 4 = quadratique, 6 = cubique."""
        path = QPainterPath(QPointF(*depart))
        for s in segments:
            if len(s) == 2:
                path.lineTo(*s)
            elif len(s) == 4:
                path.quadTo(*s)
            else:
                path.cubicTo(*s)
        if ferme:
            path.closeSubpath()
        return path

    def rect(x, y, l, h):
        return trace((x, y), (x + l, y), (x + l, y + h), (x, y + h))

    def degrade(x1, y1, x2, y2, *couleurs):
        g = QLinearGradient(x1, y1, x2, y2)
        for i, c in enumerate(couleurs):
            g.setColorAt(i / (len(couleurs) - 1), QColor(c))
        return g

    def radial(x, y, r, *couleurs):
        g = QRadialGradient(QPointF(x, y), r)
        for i, c in enumerate(couleurs):
            g.setColorAt(i / (len(couleurs) - 1), QColor(c))
        return g

    def remplir(path, couleur):
        painter.fillPath(
            path, QBrush(QColor(couleur) if isinstance(couleur, str) else couleur)
        )

    def trait(path, couleur, epaisseur):
        pen = (
            QPen(QBrush(couleur), epaisseur)
            if isinstance(couleur, QGradient)
            else QPen(QColor(couleur), epaisseur)
        )
        pen.setCapStyle(Qt.PenCapStyle.RoundCap)
        pen.setJoinStyle(Qt.PenJoinStyle.RoundJoin)
        painter.strokePath(path, pen)

    def ligne(x1, y1, x2, y2, couleur, epaisseur):
        trait(trace((x1, y1), (x2, y2), ferme=False), couleur, epaisseur)

    def courbe(x1, y1, cx, cy, x2, y2, couleur, epaisseur):
        trait(trace((x1, y1), (cx, cy, x2, y2), ferme=False), couleur, epaisseur)

    def ovale(x, y, rx, ry, couleur):
        painter.setBrush(
            QBrush(QColor(couleur) if isinstance(couleur, str) else couleur)
        )
        painter.drawEllipse(QPointF(x, y), rx, ry)

    def halo(x, y, rx, ry, couleur, alpha=255):
        """Lueur ou ombre aux bords fondus."""
        painter.save()
        painter.translate(x, y)
        painter.scale(rx, ry)
        g = QRadialGradient(QPointF(0, 0), 1)
        g.setColorAt(0, rgba(couleur, alpha))
        g.setColorAt(0.5, rgba(couleur, alpha * 0.55))
        g.setColorAt(1, rgba(couleur, 0))
        ovale(0, 0, 1, 1, g)
        painter.restore()

    @contextmanager
    def repere(x, y, e=1.0, angle=0.0, sens=1):
        """Repère local : origine en (x, y), échelle, rotation et miroir."""
        painter.save()
        painter.translate(x, y)
        painter.rotate(angle)
        painter.scale(e * sens, e)
        try:
            yield
        finally:
            painter.restore()

    @contextmanager
    def decoupe(path):
        """Limite le dessin à l'intérieur d'un contour."""
        painter.save()
        painter.setClipPath(path, Qt.ClipOperation.IntersectClip)
        try:
            yield
        finally:
            painter.restore()

    def lisser(points, n=10):
        """Courbe de Catmull-Rom passant par tous les points."""
        pts = [points[0], *points, points[-1]]
        sortie = []
        for p0, p1, p2, p3 in zip(pts, pts[1:], pts[2:], pts[3:]):
            for k in range(n):
                t = k / n
                sortie.append(
                    tuple(
                        0.5
                        * (
                            2 * b
                            + (c - a) * t
                            + (2 * a - 5 * b + 4 * c - d) * t**2
                            + (3 * b - a - 3 * c + d) * t**3
                        )
                        for a, b, c, d in zip(p0, p1, p2, p3)
                    )
                )
        return sortie + [points[-1]]

    def ruban(axe, largeurs, de=-1.0, a=1.0):
        """Bande suivant un axe, de demi-largeur variable, entre deux côtés."""
        n, m = len(axe) - 1, len(largeurs) - 1
        bord_1, bord_2 = [], []
        for i, (x, y) in enumerate(axe):
            xa, ya = axe[max(0, i - 1)]
            xb, yb = axe[min(n, i + 1)]
            d = math.hypot(xb - xa, yb - ya) or 1
            nx, ny = -(yb - ya) / d, (xb - xa) / d
            k = min(int(i / n * m), m - 1)
            t = i / n * m - k
            l = largeurs[k] + (largeurs[k + 1] - largeurs[k]) * t
            bord_1.append((x + nx * l * de, y + ny * l * de))
            bord_2.append((x + nx * l * a, y + ny * l * a))
        return trace(bord_1[0], *bord_1[1:], *bord_2[::-1])

    def zigzag(x0, y0, x1, y1, n, ecart, alea):
        """Ligne brisée irrégulière d'un point à un autre."""
        d = math.hypot(x1 - x0, y1 - y0) or 1
        nx, ny = -(y1 - y0) / d, (x1 - x0) / d
        pts = [(x0, y0)]
        for i in range(1, n):
            t, k = i / n + alea.uniform(-0.3, 0.3) / n, alea.uniform(-ecart, ecart)
            pts.append((x0 + (x1 - x0) * t + nx * k, y0 + (y1 - y0) * t + ny * k))
        return pts + [(x1, y1)]

    def etoile(x, y, r, creux=0.382, n=5, angle=-90.0):
        pts = []
        for i in range(2 * n):
            a, k = math.radians(angle + i * 180 / n), r if i % 2 == 0 else r * creux
            pts.append((x + k * math.cos(a), y + k * math.sin(a)))
        return trace(*pts)

    def etoiles(n, bas, alea):
        """Ciel étoilé, plus clairsemé vers l'horizon."""
        for _ in range(nombre(n)):
            x, y = alea.uniform(0, 100), bas * alea.random() ** 1.4
            r = alea.uniform(0.07, 0.2) if alea.random() < 0.9 else 0.3
            ovale(
                x,
                y,
                r,
                r,
                rgba(
                    alea.choice(("#FFFFFF", "#FFF1CE", "#CFE3FF")),
                    (1 - 0.75 * y / bas) * alea.uniform(120, 255),
                ),
            )

    def montagne(
        sommets, base, jour, ombre, alea, neige=None, limite=0.0, rugosite=1.0
    ):
        """
        Massif à facettes : cols et sommets alternés de gauche à droite, chaque pic
        masquant en partie les plus hauts. neige = (jour, ombre), au-dessus de la
        ligne moyenne limite.
        """
        pics = [
            i
            for i, (x, y) in enumerate(sommets)
            if all(sommets[k][1] >= y for k in (i - 1, i + 1) if 0 <= k < len(sommets))
        ]
        for i in sorted(pics, key=lambda i: sommets[i][1]):
            x, y = sommets[i]
            haut = base - y
            cote = -1 if SOLEIL[0] > x else 1  # côté à l'ombre
            bords, pentes = {}, {}
            for s in (-1, 1):
                j = i + s
                xc, yc = (
                    sommets[j]
                    if 0 <= j < len(sommets)
                    else (x + s * haut * 0.4, y + haut * 0.5)
                )
                pentes[s] = max(0.45, min(1.5, abs(xc - x) / max(0.5, yc - y)))
                d = math.hypot(xc - x, yc - y)
                pts = zigzag(x, y, xc, yc, max(3, int(d / 1.2)), 0.3 * rugosite, alea)
                xb = xc + s * 0.75 * pentes[s] * (base - yc)
                bords[s] = (
                    pts
                    + zigzag(
                        xc,
                        yc,
                        xb,
                        base,
                        max(3, int((base - yc) / 1.6)),
                        0.4 * rugosite,
                        alea,
                    )[1:]
                )
            contour = trace(*bords[-1][::-1], *bords[1][1:])
            m = max(4, int(haut / 3.4))
            derive, arete = alea.uniform(-0.1, 0.1) * haut, [(x, y)]
            for k in range(1, m + 1):
                t = k / m
                pli = (
                    (0.03 + 0.1 * t)
                    * haut
                    * alea.uniform(0.4, 1.1)
                    * (1 if k % 2 else -1)
                )
                arete.append((x + derive * t + pli, y + haut * t))
            facettes = []
            for k in range(1, m):
                xk, yk = arete[k]
                s = 1 if k % 2 else -1
                l = (base - yk) * alea.uniform(0.3, 0.75)
                bout = (xk + s * pentes[s] * l * alea.uniform(0.8, 1.1), yk + l)
                facettes.append(
                    (
                        s == cote,
                        trace(
                            (xk, yk),
                            *zigzag(xk, yk, *bout, 4, 0.3 * rugosite, alea)[1:],
                            arete[k + 1]
                        ),
                    )
                )
            for _ in range(nombre(haut * 0.9)):  # couloirs et arêtes secondaires
                s, t = alea.choice((-1, 1)), alea.uniform(0.05, 0.9)
                u, l = alea.uniform(0.1, 0.95), haut * alea.uniform(0.05, 0.16)
                xa, ya = x + s * u * pentes[s] * haut * t, y + haut * t
                facettes.append(
                    (
                        s == cote,
                        trace(
                            (xa, ya),
                            (xa + s * pentes[s] * l, ya + l),
                            (xa + s * pentes[s] * l * 0.45, ya + l * 1.15),
                        ),
                    )
                )

            def relief(c_jour, c_ombre):
                remplir(contour, c_jour)
                remplir(trace(*bords[cote], *arete[::-1]), c_ombre)
                for a_l_ombre, f in facettes:
                    remplir(
                        f,
                        (
                            rgba(mix(c_ombre, c_jour, 0.3), 170)
                            if a_l_ombre
                            else rgba(mix(c_ombre, c_jour, 0.12), 185)
                        ),
                    )

            with decoupe(contour):
                relief(jour, ombre)
                if neige and y < limite:
                    x0, x1 = x - 2 * haut, x + 2 * haut
                    dents, xd, k = [(x0, limite)], x0, 0
                    while xd < x1:
                        k += 1
                        xd += alea.uniform(0.5, 2.4)
                        onde = 1.6 * math.sin(xd * 0.37 + i) + 1.1 * math.sin(xd * 0.9)
                        dents.append(
                            (
                                xd,
                                limite
                                + (
                                    onde
                                    + (1.5 if k % 2 else -1.5) * alea.random() ** 1.5
                                )
                                * rugosite,
                            )
                        )
                    with decoupe(trace((x0, y - 2), (x1, y - 2), *dents[::-1])):
                        relief(*neige)
            lisere = bords[-cote][: max(3, len(bords[-cote]) * 2 // 3)]
            trait(
                trace(*lisere, ferme=False),
                rgba(mix(neige[0] if neige else jour, "#FFFFFF", 0.4), 150),
                0.18,
            )

    def assombrir_bords(couleur, alpha, x=52, y=46):
        bords = QRadialGradient(QPointF(x, y), 78)
        bords.setColorAt(0.6, rgba(couleur, 0))
        bords.setColorAt(1.0, rgba(couleur, alpha))
        painter.fillRect(QRectF(0, 0, 100, 100), QBrush(bords))

    # 1.2 -- Ciel et aurore australe -------------------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 72),
            degrade(0, 0, 0, 66, "#060A2A", "#0E1C52", "#1E3E7E", "#3E7EA8", "#A8D8D8"),
        )
        alea = random.Random(1911)
        etoiles(210, 46, alea)
        for k in range(nombre(18)):  # Voie lactée
            t = k / 17
            halo(
                4 + 40 * t + alea.uniform(-3, 3),
                34 - 30 * t + alea.uniform(-3, 3),
                alea.uniform(6, 10),
                alea.uniform(3, 5),
                alea.choice(("#8EA2F2", "#C4B0F2", "#8ED2F2")),
                34,
            )
        for x, y, r in (
            (38.0, 5.0, 1.0),
            (37.0, 13.6, 1.05),
            (33.6, 8.4, 0.85),
            (41.2, 9.6, 0.95),
            (39.6, 11.2, 0.5),
        ):  # Croix du Sud
            halo(x, y, 2.4 * r, 2.4 * r, "#C4E2FF", 190)
            remplir(etoile(x, y, 1.15 * r, 0.3, 4), "#FFFFFF")

    def rideau(points, haut, teintes, graine, force):
        """Voile d'aurore : rayons verticaux dressés sur une ligne sinueuse."""
        alea = random.Random(graine)
        axe = lisser(points, 26)
        n = len(axe)
        for i in range(0, n - 1):
            x, y = axe[i]
            t = i / n
            bord = math.sin(math.pi * t) ** 0.6
            h = (
                haut
                * (0.65 + 0.35 * math.sin(9.4 * t + graine))
                * (0.45 + 0.55 * bord)
                * alea.uniform(0.86, 1.1)
            )
            l = max(0.7, abs(axe[i + 1][0] - x) * 1.5)
            a = force * bord
            remplir(
                trace(
                    (x - l / 2, y),
                    (x + l / 2, axe[i + 1][1]),
                    (x + l / 2 + 0.05 * h, y - h),
                    (x - l / 2 + 0.05 * h, y - h),
                ),
                degrade(
                    0,
                    y - h,
                    0,
                    y + 0.2,
                    rgba(teintes[0], 0),
                    rgba(teintes[1], int(0.42 * a)),
                    rgba(teintes[2], int(0.8 * a)),
                    rgba(teintes[3], int(a)),
                ),
            )
        for (x1, y1), (x2, y2) in zip(axe, axe[1:]):
            t = (x1 - axe[0][0]) / max(1, axe[-1][0] - axe[0][0])
            ligne(
                x1,
                y1,
                x2,
                y2,
                rgba(
                    "#EAFFF0", int(95 * max(0, math.sin(math.pi * min(1, max(0, t)))))
                ),
                0.42,
            )

    def aurore():
        halo(52, 26, 60, 22, "#3EF2A8", 60)
        rideau(
            [
                (-6, 30),
                (12, 24),
                (26, 31),
                (42, 25.6),
                (58, 33),
                (74, 24),
                (90, 28),
                (106, 20),
            ],
            26,
            ("#B45EF2", "#5E8EF2", "#3EF2B4", "#A8FFC4"),
            3,
            175,
        )
        rideau(
            [(22, 42), (36, 37), (48, 43.6), (64, 38.4), (80, 42.6), (104, 34)],
            22,
            ("#F25EC8", "#8E6EF2", "#2EE2A2", "#B4FFD2"),
            5,
            200,
        )
        rideau(
            [(58, 18), (72, 12), (86, 17), (104, 9)],
            16,
            ("#F25EB4", "#B46EF2", "#4EE2C4", "#C4FFE2"),
            8,
            130,
        )

    # 1.3 -- Relief et barrière de glace ---------------------------------------

    def relief():
        alea = random.Random(4892)
        halo(*SOLEIL, 46, 10, "#FFE2B8", 190)
        montagne(
            (
                (-6, 58),
                (4, 52),
                (12, 55),
                (22, 47.6),
                (30, 53),
                (40, 49.6),
                (48, 55),
                (58, 51.4),
                (66, 54),
                (77, 44.4),
                (85, 50),
                (93, 45),
                (106, 53),
            ),
            66,
            "#8EB4DA",
            "#3E5E9E",
            alea,
            ("#F2FBFF", "#8EA8D8"),
            60,
            1.0,
        )
        halo(50, 62, 60, 4, "#D9FFF2", 120)
        glace = trace(
            (-2, 74),
            (-2, 61.6),
            (8, 61.0),
            (10, 62.0),
            (24, 61.4),
            (26, 60.4),
            (44, 60.8),
            (47, 62.0),
            (102, 61.0),
            (102, 74),
        )
        remplir(glace, degrade(0, 60, 0, 72, "#F6FFFF", "#A8DCF0", "#5EA2D6"))
        with decoupe(glace):
            for k in range(nombre(46)):
                x = -1 + 102 * (k + alea.random()) / nombre(46)
                courbe(
                    x,
                    62.4,
                    x + alea.uniform(-0.5, 0.5),
                    65,
                    x + alea.uniform(-0.6, 0.6),
                    69,
                    rgba(alea.choice(("#FFFFFF", "#3E82C4")), 130),
                    alea.uniform(0.2, 0.7),
                )

    def plaine():
        alea = random.Random(1957)
        remplir(
            rect(-1, 66.4, 102, 32),
            degrade(0, 66, 0, 95, "#F2FFFF", "#BEE4F2", "#8EBEE6", "#6E92D2"),
        )
        for k in range(7):  # sastrugi
            y = 68.6 + 3.7 * k
            pts = lisser(
                [
                    (-4, y + alea.uniform(-0.5, 0.5)),
                    (18, y - 0.9),
                    (40, y + 0.8),
                    (62, y - 0.7),
                    (84, y + 0.7),
                    (104, y - 0.4),
                ],
                6,
            )
            remplir(
                trace((-4, y + 3.4), *pts, (104, y + 3.4)),
                degrade(0, y - 1, 0, y + 3.4, rgba("#FFFFFF", 190), rgba("#8EC4EA", 0)),
            )
        for _ in range(nombre(90)):
            x, y = alea.uniform(-1, 101), alea.uniform(68, 94)
            l = alea.uniform(1.4, 4.0)
            courbe(
                x - l,
                y,
                x,
                y - 0.44,
                x + l,
                y + 0.1,
                rgba(alea.choice(("#FFFFFF", "#5E8ECE", "#A8FFDC")), 130),
                0.24,
            )
        halo(52, 73, 54, 5, "#A8FFDC", 90)
        for _ in range(nombre(70)):
            ovale(alea.uniform(0, 100), alea.uniform(69, 94), 0.13, 0.13, "#FFFFFF")

    # 1.4 -- Halley VI ---------------------------------------------------------

    def module(x, y, l, h, tons, fenetres):
        """Module sur vérins et skis, vitres allumées."""
        for px in (x - 0.36 * l, x + 0.36 * l):
            ligne(px, y + 0.2, px - 0.5, y + 3.4, "#4E5E7E", 0.52)
            ligne(px, y + 0.2, px + 0.5, y + 3.4, "#8EA0C0", 0.42)
            remplir(
                trace(
                    (px - 1.6, y + 3.2),
                    (px + 1.5, y + 3.2),
                    (px + 2.1, y + 2.7),
                    (px + 1.7, y + 3.9),
                    (px - 1.6, y + 3.9),
                ),
                "#2E3A5E",
            )
        c = 0.24 * h
        caisse = trace(
            (x - l / 2, y - h + c),
            (x - l / 2 + c, y - h),
            (x + l / 2 - c, y - h),
            (x + l / 2, y - h + c),
            (x + l / 2, y - c),
            (x + l / 2 - c, y),
            (x - l / 2 + c, y),
            (x - l / 2, y - c),
        )
        remplir(caisse, degrade(0, y - h, 0, y, *tons))
        ligne(
            x - l / 2 + c,
            y - h + 0.1,
            x + l / 2 - c,
            y - h + 0.1,
            rgba("#D9FFF0", 220),
            0.26,
        )
        for k in range(fenetres):
            px = x + l * (-0.34 + 0.68 * k / max(1, fenetres - 1))
            halo(px, y - 0.52 * h, 1.3, 1.1, "#FFE28E", 130)
            ovale(px, y - 0.52 * h, 0.52, 0.48, "#FFF2B4")
        remplir(rect(x - 0.42 * l, y - 0.22 * h, 0.84 * l, 0.26), rgba("#FFFFFF", 90))

    def halley():
        halo(77, 71.4, 26, 1.8, "#3E5EA8", 150)
        bleu = ("#5EA8F2", "#2E62C4", "#1E3E8E")
        for x in (61.6, 67.4, 86.4, 92.2, 98.0):
            module(x, 66.8, 5.2, 3.9, bleu, 2)
        for x in (64.5, 70.4, 83.6, 89.3, 95.1):
            remplir(rect(x - 0.6, 64.0, 1.2, 1.7), "#2E3A5E")
        module(77.0, 66.8, 11.4, 7.2, ("#FF7E6E", "#E2303E", "#8E1A3E"), 2)
        remplir(
            trace((72.6, 63.4), (74.0, 60.6), (80.0, 60.6), (81.4, 63.4)),
            degrade(0, 60.6, 0, 63.4, "#FFF6C4", "#FFC45E"),
        )
        for px in (74.6, 77.0, 79.4):
            ligne(px, 60.6, px + 0.2 * (px - 77), 63.4, "#8E1A3E", 0.3)
        ligne(92.2, 63, 92.2, 56.6, "#8EA0C0", 0.26)
        for k in range(4):
            ligne(91.2, 57 + 1.1 * k, 93.2, 57 + 1.1 * k, "#8EA0C0", 0.16)
        halo(92.2, 56.4, 1.3, 1.3, "#FF6E5E", 220)
        ovale(92.2, 56.4, 0.32, 0.32, "#FFFFFF")

    # 1.5 -- Pôle Sud cérémoniel -----------------------------------------------

    def fanion(x, y, h, bandes, sens, motif=None):
        """Petit drapeau au vent ; bandes : (couleur, part) de haut en bas ou de gauche à droite."""
        ligne(x, y, x, y - h, "#E2ECF6", 0.26)
        ovale(x, y - h, 0.26, 0.26, "#FFD25E")
        l, v = 4.4, 2.8
        toile = trace(
            (x, y - h + 0.2),
            (x + 1.5, y - h - 0.5, x + 2.4, y - h + 0.3),
            (x + 3.4, y - h + 1.0, x + l, y - h + 0.3),
            (x + l, y - h + 0.3 + v),
            (x + 3.4, y - h + 1.0 + v, x + 2.4, y - h + 0.3 + v),
            (x + 1.5, y - h - 0.5 + v, x, y - h + 0.2 + v),
        )
        with decoupe(toile):
            p = 0.0
            for c, part in bandes:
                if sens == "h":
                    remplir(
                        rect(
                            x - 0.1,
                            y - h - 0.6 + p * (v + 1.4),
                            l + 0.3,
                            part * (v + 1.4) + 0.1,
                        ),
                        c,
                    )
                else:
                    remplir(rect(x + p * l, y - h - 1, part * l + 0.1, v + 3), c)
                p += part
            if motif == "disque":
                ovale(x + 0.5 * l, y - h + 1.6, 0.85, 0.85, "#BC002D")
            elif motif == "canton":
                remplir(rect(x, y - h - 0.6, 1.6, 2.0), "#0039A6")

    def pole():
        x, y = 45.6, 82.4
        pays = (
            ((("#75AADB", 0.38), ("#FFFFFF", 0.24), ("#75AADB", 0.38)), "h"),
            ((("#1A1614", 0.33), ("#FFD90C", 0.34), ("#EF3340", 0.33)), "v"),
            ((("#0055A4", 0.33), ("#FFFFFF", 0.34), ("#EF4135", 0.33)), "v"),
            ((("#FFFFFF", 0.33), ("#0039A6", 0.34), ("#D52B1E", 0.33)), "h"),
            ((("#FFFFFF", 0.5), ("#D52B1E", 0.5)), "h", "canton"),
            ((("#FFFFFF", 1.0),), "h", "disque"),
        )
        for k, drapeau in enumerate(pays):  # arc de drapeaux des pays signataires
            a = math.radians(200 + 28 * k)
            fanion(
                x + 11.6 * math.cos(a) - 1.4, y - 2.2 + 3.4 * math.sin(a), 8.6, *drapeau
            )
        halo(x, y, 3.6, 0.8, "#3E5EA8", 170)
        remplir(rect(x - 0.95, y - 8.0, 1.9, 8.2), "#FFFFFF")
        with decoupe(rect(x - 0.95, y - 8.0, 1.9, 8.2)):
            for k in range(6):
                remplir(
                    trace(
                        (x - 1, y - 8.4 + 2.0 * k),
                        (x + 1, y - 9.6 + 2.0 * k),
                        (x + 1, y - 8.6 + 2.0 * k),
                        (x - 1, y - 7.4 + 2.0 * k),
                    ),
                    "#E2303E",
                )
            remplir(rect(x + 0.2, y - 8, 0.8, 8.4), rgba("#1E2E6E", 70))
        halo(x, y - 10.4, 4.2, 4.2, "#D9FFF0", 150)
        ovale(
            x,
            y - 10.4,
            2.5,
            2.5,
            radial(x - 0.8, y - 11.4, 3.8, "#FFFFFF", "#A8F2D9", "#3E7EC4", "#141E5E"),
        )
        courbe(x - 2.0, y - 9.4, x, y - 8.7, x + 2.0, y - 9.4, "#F2FFFF", 0.36)
        ovale(x - 0.9, y - 11.4, 0.62, 0.46, "#FFFFFF")

    # 1.6 -- Manchots empereurs ------------------------------------------------

    def manchot(x, y, e, sens=1, penche=0):
        """Manchot empereur adulte, de trois quarts ; penche : tête baissée vers le poussin."""
        nuit, bleu = "#141A34", "#3E4E7E"
        with repere(x, y, e, 0, sens):
            halo(0, 0.4, 7.6, 1.0, "#2E4E9E", 190)
            for px in (-2.2, 1.8):
                remplir(
                    trace(
                        (px - 1.7, 0.6),
                        (px - 1.4, -1.4, px, -1.4),
                        (px + 1.7, -1.2, px + 2.4, 0.6),
                        (px, 1.1, px - 1.7, 0.6),
                    ),
                    "#241E2E",
                )
            dos = trace(
                (-5.4, -2.0),
                (-8.2, -11.0, -5.2, -19.4),
                (-3.4, -25.0, 0.4, -25.4),
                (4.0, -24.4, 5.4, -18.6),
                (7.2, -10.0, 4.8, -2.0),
                (0, 1.2, -5.4, -2.0),
            )
            remplir(dos, degrade(-7, 0, 6, 0, bleu, nuit, "#0A0E22"))
            ventre = trace(
                (-2.2, -1.0),
                (-4.2, -9.6, -2.0, -18.4),
                (-0.6, -22.6, 2.4, -22.6),
                (4.8, -20.6, 5.4, -14.6),
                (6.0, -7.0, 4.0, -1.0),
                (1.0, 0.2, -2.2, -1.0),
            )
            remplir(
                ventre,
                degrade(0, -22.6, 0, 0, "#FFE28E", "#FFF9E6", "#FFFFFF", "#C4DCF2"),
            )
            with decoupe(ventre):
                halo(1.6, -21.4, 3.8, 2.6, "#FFB43E", 230)
                for k in range(16):
                    px, py = -2.4 + 1.1 * (k % 7), -15 + 2.0 * (k // 2)
                    courbe(
                        px,
                        py,
                        px + 0.3,
                        py + 0.9,
                        px + 0.1,
                        py + 1.6,
                        rgba("#8EB0D9", 150),
                        0.2,
                    )
            for ox, pts in (
                (-1, [(-4.2, -20.4), (-6.6, -15.0), (-7.6, -9.4), (-7.0, -5.0)]),
                (1, [(4.6, -20.0), (6.4, -14.6), (7.0, -9.6), (6.2, -5.4)]),
            ):
                axe = lisser(pts, 9)
                remplir(
                    ruban(axe, (0.6, 2.7, 2.3, 0.5)),
                    degrade(0, -19, 0, -5, nuit, bleu, "#5E72A8"),
                )
                for a, b in zip(axe[2:-2], axe[3:-1]):
                    ligne(
                        a[0] - 0.8 * ox,
                        a[1],
                        b[0] - 0.8 * ox,
                        b[1],
                        rgba("#D9ECFF", 130),
                        0.2,
                    )
            with repere(0.6, -24.0, 1, penche):
                cou = trace(
                    (-3.4, 2.4),
                    (-3.6, -1.8, -2.8, -4.4),
                    (-1.6, -7.4, 1.0, -7.2),
                    (3.8, -6.8, 4.0, -4.2),
                    (3.9, -1.8, 3.4, 2.2),
                    (0, 4.0, -3.4, 2.4),
                )
                remplir(cou, degrade(-3, -7, 4, 0, bleu, nuit, "#0A0E22"))
                tache = trace(
                    (-1.4, -4.4),
                    (-3.0, -2.6, -2.6, 0.6),
                    (-1.6, 2.6, 1.6, 2.6),
                    (0.2, 1.0, -0.2, -1.2),
                    (-0.3, -3.6, -1.4, -4.4),
                )
                remplir(
                    tache, degrade(0, -4.4, 0, 2.6, "#FF9E2E", "#FFC84E", "#FFF0B4")
                )
                remplir(
                    trace((3.4, -5.2), (6.2, -5.0, 7.9, -3.2), (5.8, -3.9, 3.6, -3.7)),
                    degrade(3, 0, 8, 0, "#2A3050", "#141A34"),
                )
                courbe(3.8, -4.2, 5.8, -4.2, 7.0, -3.5, "#F28EA8", 0.36)
                ovale(1.7, -4.9, 0.5, 0.5, "#2A1E2E")
                ovale(1.7, -4.9, 0.34, 0.34, "#05060E")
                ovale(1.85, -5.05, 0.15, 0.15, "#FFFFFF")

    def poussin(x, y, e, sens=1):
        """Poussin au duvet gris et masque blanc."""
        alea = random.Random(int(x))
        with repere(x, y, e, 0, sens):
            halo(0, 0.2, 4.2, 0.7, "#2E4E9E", 180)
            for px in (-1.3, 1.3):
                ovale(px, 0.1, 1.1, 0.5, "#2A2434")
            corps = trace(
                (-3.2, -0.6),
                (-4.8, -4.6, -3.2, -8.0),
                (-1.6, -10.0, 1.6, -9.8),
                (4.2, -8.0, 4.0, -4.4),
                (3.8, -1.6, 2.8, -0.4),
                (0, 0.6, -3.2, -0.6),
            )
            remplir(corps, degrade(-4, 0, 4, 0, "#EEF4FA", "#C4D0E2", "#8E9EC0"))
            with decoupe(corps):
                for _ in range(nombre(70)):
                    px, py = alea.uniform(-4, 4), alea.uniform(-9, 0)
                    courbe(
                        px,
                        py,
                        px + 0.2,
                        py + 0.5,
                        px - 0.1,
                        py + 1.0,
                        rgba(alea.choice(("#FFFFFF", "#7E8EB0", "#A8B8D2")), 170),
                        0.24,
                    )
            for s in (-1, 1):
                remplir(
                    ruban(
                        lisser([(3.0 * s, -7.4), (5.4 * s, -5.0), (5.0 * s, -2.8)], 6),
                        (1.6, 1.5, 0.6),
                    ),
                    "#A8B4CE",
                )
            ovale(0.4, -11.4, 3.2, 3.0, "#141A34")
            for s in (-0.9, 1.9):
                ovale(s + 0.1, -11.4, 1.5, 1.85, "#FFFFFF")
            remplir(
                trace((-0.6, -13.4), (0.5, -12.0), (1.6, -13.4), (0.5, -14.4)),
                "#141A34",
            )
            for s in (-0.5, 1.7):
                ovale(s, -11.6, 0.5, 0.56, "#0A0E1E")
                ovale(s + 0.16, -11.8, 0.18, 0.18, "#FFFFFF")
            remplir(trace((0.0, -11.2), (1.2, -11.2), (0.7, -9.9)), "#2A3050")

    def colonie():
        """Tortue de manchots, au loin."""
        alea = random.Random(40)
        for k in range(34):
            x = 27.4 + 15 * alea.random() - 7
            y = 70.4 + 3.4 * k / 34
            e = 0.12 + 0.002 * k
            with repere(x, y, e):
                remplir(
                    trace(
                        (-4.6, 0),
                        (-6, -13, -2.6, -22),
                        (0, -27, 2.6, -22),
                        (6, -13, 4.6, 0),
                    ),
                    "#1A2244",
                )
                remplir(
                    trace((-1.0, 0), (-3.4, -10, 0.6, -18), (4.8, -14, 3.6, 0)),
                    "#F2F9FF",
                )
                ovale(0.6, -18.6, 1.9, 1.7, "#FFB84E")

    def phoque(x, y, e):
        """Phoque de Weddell assoupi."""
        alea = random.Random(5)
        with repere(x, y, e):
            halo(0, 0.4, 18, 1.4, "#2E4E9E", 200)
            remplir(
                trace(
                    (14.4, -1.8),
                    (18.4, -5.0, 20.4, -4.2),
                    (19.0, -2.4, 18.6, -1.6),
                    (20.4, -0.6, 20.2, 0.6),
                    (17.0, 0.8, 14.0, 0.2),
                ),
                degrade(14, 0, 20, 0, "#5E6E92", "#3A4668"),
            )
            corps = trace(
                (-15.6, -1.0),
                (-16.6, -5.4, -12.4, -6.4),
                (-8.6, -7.0, -4.0, -8.6),
                (4.0, -9.8, 10.0, -5.4),
                (14.4, -3.4, 16.4, -1.4),
                (15.6, 0.4, 12.0, 0.5),
                (0, 1.2, -11, 0.7),
                (-14.8, 0.8, -15.6, -1.0),
            )
            remplir(
                corps, degrade(0, -9, 0, 1, "#B8C4DA", "#7E8EB4", "#C4CEDC", "#E9EEF2")
            )
            with decoupe(corps):
                for _ in range(nombre(60)):
                    px, py = alea.uniform(-11, 14), alea.uniform(-8.4, -0.4)
                    r = alea.uniform(0.25, 0.75)
                    ovale(
                        px,
                        py,
                        1.5 * r,
                        r,
                        rgba(alea.choice(("#4E5E86", "#F2F6FA", "#5E6E96")), 150),
                    )
                halo(0, -8.4, 12, 1.4, "#D9FFF0", 170)
            remplir(
                trace(
                    (-7.4, -3.0),
                    (-9.6, -0.4, -8.2, 1.4),
                    (-5.6, 1.8, -4.0, -0.6),
                    (-4.4, -3.2, -7.4, -3.0),
                ),
                degrade(0, -3, 0, 1.4, "#6E7EA4", "#3A4668"),
            )
            courbe(-14.6, -4.0, -13.8, -3.4, -13.0, -4.0, "#1A2038", 0.32)
            ovale(-16.0, -3.0, 0.7, 0.5, "#1A2038")
            courbe(-15.8, -1.9, -14.4, -1.0, -12.8, -1.7, "#2A3252", 0.26)
            for k in range(4):
                courbe(
                    -15.2,
                    -2.6,
                    -17.4,
                    -2.4 + 0.5 * k,
                    -18.6,
                    -1.8 + 0.8 * k,
                    rgba("#FFFFFF", 220),
                    0.12,
                )

    def frise():
        """Carotte de glace : couches de neige, bulles d'air et cendres."""
        alea = random.Random(800)
        remplir(
            rect(-1, 94.8, 102, 7),
            degrade(0, 94.8, 0, 100, "#EAFBFF", "#8ED2F2", "#4E9EDC", "#A8E2F6"),
        )
        x = -1.0
        k = 0
        while x < 101:
            l = alea.uniform(1.6, 4.4)
            remplir(
                rect(x, 94.8, l, 7),
                rgba(
                    ("#FFFFFF", "#3E8ED2", "#BEE9FA", "#1E5EB4")[k % 4],
                    (120, 90, 110, 120)[k % 4],
                ),
            )
            if k % 7 == 3:
                remplir(rect(x + 0.4 * l, 94.8, 0.44, 7), rgba("#2E2A44", 190))
            for _ in range(3):
                px, py = x + alea.uniform(0, l), alea.uniform(95.8, 99.4)
                r = alea.uniform(0.16, 0.42)
                ovale(px, py, r, r, rgba("#FFFFFF", 210))
            x += l
            k += 1
        remplir(rect(-1, 94.8, 102, 0.5), "#FFFFFF")
        remplir(rect(-1, 99.5, 102, 0.6), "#1E3E8E")

    # 1.7 -- Drapeau -----------------------------------------------------------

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

    def antarctique(l, h):
        """Carte blanche sur fond bleu (drapeau sans statut officiel)."""
        carte = (
            "72.4,8.5 73.3,10.3 83.8,10.7 90,15.2 94.4,14.5 97.4,15.7 98.7,19.8 "
            "100.1,18.5 105.1,19.7 112.5,23.9 114.8,35.7 113,42.2 118.2,44.9 "
            "121,44.7 120.3,47.5 121.5,50.3 119.8,54.5 122.3,56.5 121,63.3 117,66.7 "
            "117.8,71.3 114.1,72.8 114.1,77.1 112.1,77.3 112.8,78.9 108.7,80.5 "
            "109.9,83 107.4,85.1 108,86.5 105.3,86.4 98.6,90.7 98.6,89.5 96.5,89.9 "
            "96.1,88.8 92.3,91.4 85.5,89.5 80.8,90.3 77.4,87.8 81.1,83.2 81.5,80 "
            "79.6,75.5 76.7,77.5 66.3,74.8 56.4,76.4 47.8,72.1 44.9,72.3 44.8,69.9 "
            "42.8,69.8 42.4,63 40.3,62.4 41,60.9 39.1,58.2 38.8,59.6 35.4,57.7 "
            "35,54.9 37.4,55 36.7,49.9 39.8,46.6 39,43.7 37.3,44.9 37,41.7 35.4,40.3 "
            "33.3,41 31.8,39.1 34.4,36.6 29.1,32 27.2,23.9 31.9,28.4 41.8,33.3 "
            "45.3,36.5 56.1,33.7 55.9,32 57.9,31.5 59.5,22.3 61.1,20.7 60.7,17.3 "
            "67.7,12.4 67.3,10.8 69.9,12 71.3,11"
        )
        bandeau(0, 0, l, h, "#009EDB")
        releve("#FFFFFF", carte, h / 100)

    # 1.8 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        aurore()
        relief()
        plaine()
        halley()
        colonie()
        pole()
        manchot(22.4, 92.0, 0.98, 1, 14)
        manchot(8.4, 90.4, 0.92, 1, 0)
        poussin(34.4, 92.4, 0.92, -1)
        phoque(74.0, 91.0, 1.06)
        frise()
        assombrir_bords("#060A2A", 90)
        encadrer(3, 3, 19.5, 13, antarctique)
    finally:
        painter.restore()
