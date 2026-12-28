################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.092 – Groenland                                                          #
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


def draw_greenland_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    Au Groenland, l'aurore boréale est le terrain de jeu des ancêtres : ils y jouent au
    football avec un crâne de morse. Sous les étoiles, une fillette en costume de fête et
    son chien de traîneau les imitent, au bord d'un fjord où passent deux narvals, devant
    les icebergs et les maisons de couleur d'Ilulissat ; la frise est en perles.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (60.0, 20.0)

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

    def vagues(y1, y2, couleurs, alea, n=420, x1=-3, x2=103):
        """Clapotis en perspective, de l'horizon y1 vers le premier plan y2."""
        lots = {}
        for _ in range(nombre(n)):
            p = alea.random() ** 1.3
            y = y1 + p * (y2 - y1)
            x, l = alea.uniform(x1, x2), 0.5 + p * 4.6 * alea.uniform(0.4, 1.2)
            lot = lots.setdefault((alea.choice(couleurs), int(p * 4)), QPainterPath())
            lot.moveTo(x - l / 2, y)
            lot.quadTo(x, y - 0.3 * p, x + l / 2, y)
        for (c, k), lot in lots.items():
            trait(lot, rgba(c, 105), 0.12 + 0.085 * k)

    @contextmanager
    def cadre_drapeau(l, h, x=3.0, y=3.0, lisere="#FFF1D6"):
        """Cartouche arrondi du drapeau, dans le repère du drapeau."""
        painter.save()
        painter.translate(x, y)
        fond = QPainterPath()
        fond.addRoundedRect(QRectF(0, 0, l, h), 1.3, 1.3)
        trait(fond, lisere, 1.5)
        painter.setClipPath(fond, Qt.ClipOperation.IntersectClip)
        try:
            yield
        finally:
            painter.restore()

    def assombrir_bords(couleur, alpha, x=52, y=46):
        bords = QRadialGradient(QPointF(x, y), 78)
        bords.setColorAt(0.6, rgba(couleur, 0))
        bords.setColorAt(1.0, rgba(couleur, alpha))
        painter.fillRect(QRectF(0, 0, 100, 100), QBrush(bords))

    # 1.2 -- Nuit polaire et match des ancêtres --------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 62),
            degrade(0, 0, 0, 58, "#060E36", "#0E2262", "#1A4286", "#2E7EA2", "#7EC8BE"),
        )
        etoiles(150, 48, random.Random(21))

    def aurore():
        """Draperies vertes et roses, en fins rideaux verticaux."""
        n = 136 if detail else 40
        for (y0, a1, a2, ph), haut, couleurs in (
            ((27.0, 4.4, 2.0, 1.4), 25, ("#B24EE2", "#2EE2A2", "#A2FFC2")),
            ((44.0, 2.6, 1.6, 3.0), 16, ("#4E7EF2", "#2ECAA2", "#8EFFD2")),
        ):
            for i in range(n):
                x = -1 + 102 * i / n
                y = (
                    y0
                    + a1 * math.sin(0.075 * x + ph)
                    + a2 * math.sin(0.19 * x + 2 * ph)
                )
                h = haut * (
                    0.62 + 0.24 * math.sin(0.33 * x + ph) + 0.14 * math.sin(1.3 * x)
                )
                v = 0.5 + 0.26 * math.sin(0.11 * x + 3 * ph) + 0.14 * math.sin(0.9 * x)
                g = QLinearGradient(0, y - h, 0, y + 1.6)
                for p, c, a in (
                    (0, couleurs[0], 0),
                    (0.4, couleurs[0], 70),
                    (0.72, couleurs[1], 130),
                    (0.87, couleurs[2], 190),
                    (1, couleurs[2], 0),
                ):
                    g.setColorAt(p, rgba(c, a * v))
                remplir(rect(x, y - h, 102 / n + 0.12, h + 1.6), g)

    def esprit(x, y, e, sens, tete, membres, traine):
        """Joueur de lumière : membres en ruban, longue traîne d'aurore."""
        with repere(x, y, e, 0, sens):
            halo(0, -9, 12, 13, "#7EFFC2", 105)
            for k in range(4):  # traîne
                axe = lisser(
                    [
                        (-1.0 + 0.7 * k, -8),
                        (traine[0] - 1.6 * k, -5.0 + 1.4 * k),
                        (traine[1] - 2.4 * k, traine[2] + 1.8 * k),
                    ],
                    8,
                )
                remplir(
                    ruban(axe, (1.5, 1.0, 0.1)),
                    degrade(
                        0,
                        0,
                        traine[1],
                        0,
                        rgba("#B2FFD8", 170),
                        rgba("#4EE2B2", 90),
                        rgba("#8E6EF2", 0),
                    ),
                )
            teinte = degrade(0, -20, 0, 0, "#FFFFFF", "#C2FFDE", "#5EF2B2")
            ex, ey = membres[0][0][0]
            for rang, (points, largeurs) in enumerate(membres):
                m = ruban(lisser(points, 8), largeurs)
                for (px, py), r in (
                    (points[0], largeurs[0]),
                    (points[-1], largeurs[-1]),
                ):
                    m.addEllipse(QPointF(px, py), r, r)
                m.setFillRule(Qt.FillRule.WindingFill)
                remplir(m, teinte)
                if rang:  # mains et pieds
                    ovale(
                        *points[-1], 1.12 * largeurs[-1], 1.12 * largeurs[-1], "#7EFFC6"
                    )
            remplir(ruban([(ex, ey), tete], (1.1, 0.8)), "#F2FFF6")
            ovale(*tete, 2.1, 2.35, "#FFFFFF")
            remplir(
                trace(
                    (tete[0] - 2.5, tete[1] + 0.6),
                    (tete[0] - 3.0, tete[1] - 3.2, tete[0] + 0.2, tete[1] - 3.2),
                    (tete[0] + 2.2, tete[1] - 3.0, tete[0] + 1.6, tete[1] - 1.2),
                    (tete[0] - 0.4, tete[1] - 1.6, tete[0] - 2.5, tete[1] + 0.6),
                ),
                "#8EFFCE",
            )

    def crane_de_morse(x, y, e, angle):
        with repere(x, y, e, angle):
            halo(0, 0, 7, 7, "#FFFFE2", 235)
            for s in (-1, 1):
                remplir(
                    trace(
                        (0.5 * s, 1.0),
                        (0.9 * s, 4.4, 1.5 * s, 6.4),
                        (2.6 * s, 3.6, 2.0 * s, 0.6),
                    ),
                    "#FFFFFF",
                )
            remplir(
                trace(
                    (-2.6, -0.4),
                    (-2.8, -3.6, 0, -3.6),
                    (2.8, -3.6, 2.6, -0.4),
                    (2.6, 1.6, 1.0, 1.9),
                    (0, 2.2, -1.0, 1.9),
                    (-2.6, 1.6, -2.6, -0.4),
                ),
                "#FFFFF0",
            )
            for s in (-1, 1):
                ovale(1.15 * s, -0.9, 0.75, 0.85, "#2E8E8E")
            remplir(trace((0, 0.2), (0.6, 1.3), (-0.6, 1.3)), "#2E8E8E")

    def match():
        # Tireur, gardien et équipier, au-dessus du fjord
        esprit(
            48.6,
            35.0,
            1.0,
            1,
            (-0.6, -18.6),
            (
                ([(0.0, -15.6), (-0.4, -12), (-0.8, -8.4)], (1.8, 2.1, 1.5)),
                ([(-0.6, -8.8), (-1.8, -4.8), (-3.0, -0.6)], (1.5, 1.1, 0.8)),
                ([(-0.2, -8.8), (4.0, -7.4), (8.0, -8.8)], (1.5, 1.1, 0.8)),
                ([(-0.6, -15.0), (-4.2, -13.2), (-6.6, -15.6)], (1.0, 0.8, 0.6)),
                ([(0.6, -15.0), (3.8, -13.0), (5.4, -15.4)], (1.0, 0.8, 0.6)),
            ),
            (-8, -17, -1),
        )
        esprit(
            87.0,
            32.6,
            1.0,
            -1,
            (1.8, -19.0),
            (
                ([(1.2, -16.0), (0.2, -12), (-1.0, -8.6)], (1.8, 2.1, 1.5)),
                ([(-1.2, -9.0), (-3.4, -5.4), (-2.2, -1.0)], (1.5, 1.1, 0.8)),
                ([(-0.8, -9.0), (1.6, -5.2), (-0.4, -1.8)], (1.5, 1.1, 0.8)),
                ([(0.8, -15.2), (4.6, -17.0), (8.0, -20.6)], (1.0, 0.8, 0.6)),
                ([(1.6, -15.2), (5.4, -14.4), (9.2, -15.6)], (1.0, 0.8, 0.6)),
            ),
            (-7, -13, 3),
        )
        esprit(
            15.4,
            40.6,
            0.86,
            1,
            (0.8, -18.4),
            (
                ([(0.4, -15.4), (-0.4, -12), (-1.2, -8.4)], (1.8, 2.1, 1.5)),
                ([(-1.2, -8.8), (-4.4, -6.0), (-7.4, -7.0)], (1.5, 1.1, 0.8)),
                ([(-0.8, -8.8), (2.0, -5.4), (1.6, -0.8)], (1.5, 1.1, 0.8)),
                ([(0.0, -14.8), (-3.2, -12.0), (-1.2, -9.6)], (1.0, 0.8, 0.6)),
                ([(0.8, -14.8), (4.0, -12.4), (6.4, -14.6)], (1.0, 0.8, 0.6)),
            ),
            (-8, -15, 1),
        )
        for k in range(3):
            courbe(
                58.6 + 1.2 * k,
                24.8 - 1.4 * k,
                62.0 + 1.0 * k,
                20.6 - 1.2 * k,
                65.6,
                18.6 - 1.2 * k,
                rgba("#FFFFFF", 190 - 40 * k),
                0.4,
            )
        crane_de_morse(69.6, 16.4, 1.06, 24)

    # 1.3 -- Fjord glacé d'Ilulissat -------------------------------------------

    def iceberg(points, base, alea):
        contour = trace(*points)
        g = min(p[0] for p in points)
        d = max(p[0] for p in points)
        h = min(p[1] for p in points)
        remplir(
            contour, degrade(g, 0, d, 0, "#E2FBFF", "#A2DCF2", "#5E9ED2", "#3E72B2")
        )
        with decoupe(contour):
            for _ in range(9):
                x, y = alea.uniform(g, d), alea.uniform(h, base - 3)
                l = alea.uniform(3, 8)
                remplir(
                    trace(
                        (x, y),
                        (x + 0.5 * l, y + 0.9 * l),
                        (x - 0.1 * l, y + 1.3 * l),
                        (x - 0.5 * l, y + 0.7 * l),
                    ),
                    rgba(alea.choice(("#FFFFFF", "#6EAEDE", "#C2F2FA")), 120),
                )
            for _ in range(6):
                x, y = alea.uniform(g, d), alea.uniform(h, base)
                courbe(x, y, x + 3, y + 1.6, x + 6, y + 1.0, rgba("#2E62A8", 120), 0.24)
            remplir(
                rect(g, base - 2.4, d - g, 2.4),
                degrade(
                    0, base - 2.4, 0, base, rgba("#1E9EC2", 0), rgba("#1E9EC2", 190)
                ),
            )
        trait(trace(*points[1:-1], ferme=False), rgba("#C2FFE2", 200), 0.28)
        for k in range(4):
            ligne(
                g + (d - g) * (0.1 + 0.2 * k),
                base + 0.8 + 0.6 * k,
                g + (d - g) * (0.4 + 0.2 * k),
                base + 0.8 + 0.6 * k,
                rgba("#C2F2FA", 150),
                0.34,
            )

    def fjord():
        alea = random.Random(1741)
        montagne(
            (
                (60, 58),
                (66, 50.4),
                (71, 53),
                (78, 45.6),
                (85, 50),
                (92, 44.4),
                (98, 48.4),
                (104, 46),
            ),
            62,
            "#5E86B8",
            "#2E4A8E",
            alea,
            ("#D8F6F2", "#7EAED8"),
            56,
            0.8,
        )
        remplir(
            rect(-1, 56.6, 102, 44),
            degrade(0, 56, 0, 94, "#5EC2B8", "#1E729E", "#123E7E", "#0A1E52"),
        )
        vagues(57.2, 94, ("#C2FFE2", "#5ED2C2", "#0A1E52"), alea, 260)
        for x, l, c in (
            (50, 8, "#A2FFD2"),
            (86, 8, "#A2FFD2"),
            (18, 7, "#8EFFD2"),
        ):  # reflets de l'aurore
            for _ in range(nombre(40)):
                y = alea.uniform(58, 84)
                px, d = x + alea.gauss(0, 0.5 * l), alea.uniform(0.6, 2.6)
                ligne(
                    px - d,
                    y,
                    px + d,
                    y,
                    rgba(c, 130 - 2.6 * (y - 58)),
                    alea.uniform(0.2, 0.5),
                )
        iceberg(
            [
                (1.0, 59.4),
                (0.0, 52.0),
                (3.4, 47.4),
                (6.0, 48.8),
                (9.6, 43.0),
                (13.4, 47.6),
                (16.4, 46.6),
                (20.0, 53.6),
                (22.4, 59.4),
            ],
            59.4,
            alea,
        )
        iceberg(
            [
                (29.0, 60.6),
                (30.6, 52.4),
                (33.0, 50.6),
                (34.4, 42.4),
                (38.6, 39.6),
                (41.4, 45.0),
                (44.6, 44.0),
                (47.0, 51.0),
                (51.6, 53.4),
                (53.4, 60.6),
            ],
            60.6,
            alea,
        )

    def village():
        alea = random.Random(5)
        rocher_ = trace(
            (54.6, 64.6),
            (59.0, 63.2),
            (61.4, 60.0),
            (65.0, 58.2),
            (71, 56.4),
            (78, 55.2),
            (86, 53.4),
            (102, 51.8),
            (102, 67.0),
            (90, 66.2),
            (78, 66.8),
            (66, 65.6),
        )
        remplir(rocher_, degrade(0, 52, 0, 65, "#8E9EC2", "#4E5E92", "#26386E"))
        with decoupe(rocher_):
            for _ in range(nombre(26)):
                x, y = alea.uniform(62, 100), alea.uniform(55, 65)
                ovale(x, y, alea.uniform(1.5, 4), 0.5, rgba("#E2F6FF", 210))
        for x, y, l, c in (
            (66.0, 58.4, 4.4, "#E23A3E"),
            (72.4, 56.6, 4.6, "#FFC23E"),
            (79.4, 55.4, 4.8, "#2E8EDA"),
            (87.0, 54.0, 5.0, "#E2583E"),
            (94.8, 53.0, 5.2, "#3EAE7E"),
            (70.0, 61.6, 4.8, "#3E72D2"),
            (77.6, 60.4, 5.0, "#E23A5E"),
            (85.8, 59.2, 5.4, "#3EB2A2"),
            (94.8, 58.8, 5.8, "#FFB22E"),
        ):
            maison(x, y, l, c)

    def maison(x, y, l, c):
        """Maison de bois aux fenêtres allumées."""
        h = 0.62 * l
        remplir(
            rect(x - l / 2, y - h, l, h),
            degrade(
                x - l / 2,
                0,
                x + l / 2,
                0,
                mix(c, "#FFFFFF", 0.18),
                mix(c, "#1E2A6E", 0.3),
            ),
        )
        remplir(
            trace((x - l / 2, y - h), (x, y - h - 0.52 * l), (x + l / 2, y - h)),
            mix(c, "#1E2A6E", 0.1),
        )
        trait(
            trace(
                (x - 0.58 * l, y - h + 0.1 * l),
                (x, y - h - 0.54 * l),
                (x + 0.58 * l, y - h + 0.1 * l),
                ferme=False,
            ),
            "#F2FAFF",
            0.12 * l,
        )
        for d in (-0.24, 0.24):
            halo(x + d * l, y - 0.5 * h, 0.3 * l, 0.3 * l, "#FFE28E", 170)
            remplir(
                rect(x + d * l - 0.1 * l, y - 0.72 * h, 0.2 * l, 0.36 * h), "#FFF2A8"
            )

    # 1.4 -- Narvals -----------------------------------------------------------

    def narval(x, y, e, graine):
        """Émerge vers la droite, défense torsadée."""
        clair, gris, bleu, nuit = "#F2FAFF", "#A2B8D2", "#5E7EAE", "#2E4A7E"
        alea = random.Random(graine)
        with repere(x, y, e):
            # Défense
            (xa, ya), (xb, yb) = (17.4, -13.4), (39.0, -30.4)
            a = math.atan2(yb - ya, xb - xa)
            nx, ny = -math.sin(a), math.cos(a)
            remplir(
                trace(
                    (xa + 0.85 * nx, ya + 0.85 * ny),
                    (xb, yb),
                    (xa - 0.85 * nx, ya - 0.85 * ny),
                ),
                degrade(
                    xa - nx, ya - ny, xa + nx, ya + ny, "#FFFFFF", "#FFF2D2", "#C2A88E"
                ),
            )
            for k in range(17):
                t = k / 18
                r = 0.85 * (1 - t)
                px, py = xa + (xb - xa) * t, ya + (yb - ya) * t
                ligne(
                    px + r * nx,
                    py + r * ny,
                    px + 0.7 * math.cos(a) - r * nx,
                    py + 0.7 * math.sin(a) - r * ny,
                    "#A2826E",
                    0.2,
                )
            corps = trace(
                (-17, 1.0),
                (-13, -6.6, -4, -11.4),
                (4.0, -15.8, 10.0, -16.8),
                (15.4, -17.6, 17.8, -15.2),
                (19.4, -13.4, 18.0, -11.6),
                (16.6, -10.0, 13.6, -9.0),
                (10.4, -6.4, 9.0, 1.0),
            )
            remplir(corps, degrade(-2, -15, 8, 2, gris, bleu, "#8EA6C8", clair))
            with decoupe(corps):
                halo(13.4, -6.4, 7.6, 5.4, "#FFFFFF", 235)
                for _ in range(nombre(150) if detail else 44):  # marbrures
                    t = alea.random()
                    px = -15 + 31 * t
                    py = (
                        -3.0
                        - 12.4 * math.sin(0.5 * math.pi * min(1, 1.1 * t))
                        + alea.uniform(-1.6, 7.0)
                    )
                    ovale(
                        px,
                        py,
                        alea.uniform(0.3, 1.0),
                        alea.uniform(0.2, 0.6),
                        rgba(
                            alea.choice((nuit, nuit, "#1E2E5E")), alea.uniform(90, 200)
                        ),
                    )
                trait(corps, rgba("#C2FFE2", 120), 0.5)
            # Nageoire, bouche, œil
            remplir(
                trace(
                    (5.4, -4.6),
                    (7.0, -1.6, 11.4, -0.6),
                    (12.6, -1.8, 11.2, -3.4),
                    (9.4, -6.0, 7.4, -6.8),
                ),
                degrade(5, -6, 12, 0, bleu, nuit),
            )
            trait(
                trace((18.4, -12.6), (16.8, -11.2, 14.6, -11.6), ferme=False),
                nuit,
                0.36,
            )
            ovale(13.6, -13.0, 0.78, 0.78, "#C8DAEE")
            ovale(13.7, -13.0, 0.54, 0.58, "#101836")
            ovale(13.9, -13.2, 0.2, 0.2, "#FFFFFF")
            # Collerette d'écume
            for k in range(26):
                px = -19 + 30 * k / 25
                ovale(
                    px,
                    1.0 + 0.5 * math.sin(k),
                    alea.uniform(1.0, 1.9),
                    alea.uniform(0.5, 0.9),
                    alea.choice(("#FFFFFF", "#D2F6FF", "#A2DEF2")),
                )
            for _ in range(nombre(18)):
                ovale(
                    alea.uniform(-18, 12), alea.uniform(-3.4, 0), 0.26, 0.26, "#FFFFFF"
                )

    # 1.5 -- Rive : la fillette, le ballon et le chien -------------------------

    def rive():
        alea = random.Random(83)
        contour = trace(
            (42, 100),
            (45, 91.6),
            (50, 88.4, 57, 87.6),
            (68, 85.6, 80, 84.2),
            (92, 82.6, 102, 83.6),
            (102, 100),
        )
        remplir(contour, degrade(0, 83, 0, 96, "#F6FFFF", "#C2E2F6", "#7EAADA"))
        with decoupe(contour):
            for _ in range(nombre(30)):
                x, y = alea.uniform(46, 100), alea.uniform(86, 93)
                ovale(
                    x,
                    y,
                    alea.uniform(1, 4),
                    0.3,
                    rgba(alea.choice(("#FFFFFF", "#9EC2E8")), 170),
                )
            halo(74, 86, 20, 3.4, "#B2FFDA", 130)
        trait(
            trace(
                (45, 91.6),
                (50, 88.4, 57, 87.6),
                (68, 85.6, 80, 84.2),
                (92, 82.6, 102, 83.6),
                ferme=False,
            ),
            "#FFFFFF",
            0.5,
        )

    def ballon(x, y, r):
        halo(x, y + r, 1.6 * r, 0.4 * r, "#3E5E9E", 190)
        ovale(
            x,
            y,
            r,
            r,
            radial(x - 0.4 * r, y - 0.4 * r, 1.7 * r, "#FFFFFF", "#F2F6FF", "#8E9EC8"),
        )
        balle = QPainterPath()
        balle.addEllipse(QPointF(x, y), r, r)
        with decoupe(balle):
            remplir(etoile(x + 0.05 * r, y, 0.42 * r, 0.82), "#1E1E3A")
            for k in range(5):
                t = math.radians(-90 + 72 * k)
                ligne(
                    x + 0.4 * r * math.cos(t),
                    y + 0.4 * r * math.sin(t),
                    x + 0.8 * r * math.cos(t),
                    y + 0.8 * r * math.sin(t),
                    "#1E1E3A",
                    0.09 * r,
                )
                ovale(
                    x + 1.02 * r * math.cos(t),
                    y + 1.02 * r * math.sin(t),
                    0.3 * r,
                    0.3 * r,
                    "#1E1E3A",
                )

    def fillette(x, y, e):
        """Costume de fête : col de perles, short de phoque, bottes kamik."""
        peau, ombre, rouge, sombre = "#F2BE92", "#C2805E", "#E2283E", "#9E0E32"
        perles = ("#FFFFFF", "#1E4EB2", "#FFD23E", "#E2283E", "#2E9E6E", "#FF8EB2")
        with repere(x, y, e):
            halo(-1, 0.3, 9, 1.2, "#3E5E9E", 220)

            def jambe(genou, cheville, pied, sens):
                for a, b, l1, l2, c1, c2 in (
                    ((1.5 * sens, -13.0), genou, 1.9, 1.6, "#A8B2C8", "#5E6A8E"),
                    (genou, cheville, 1.7, 1.25, "#FFFFFF", "#C8D2EA"),
                ):
                    m = ruban([a, b], (l1, l2))
                    m.addEllipse(QPointF(*b), l2, l2)
                    m.setFillRule(Qt.FillRule.WindingFill)
                    remplir(m, degrade(a[0] - 2, 0, a[0] + 2, 0, c1, c2))
                (gx, gy), (cx, cy) = genou, cheville
                d = math.hypot(cx - gx, cy - gy)
                ux, uy = (cx - gx) / d, (cy - gy) / d
                for q, c in (
                    (0.2, "#E2283E"),
                    (1.1, "#1E4EB2"),
                    (2.0, "#FFD23E"),
                ):  # broderies
                    px, py = gx + ux * q, gy + uy * q
                    ligne(
                        px - 1.6 * uy,
                        py + 1.6 * ux,
                        px + 1.6 * uy,
                        py - 1.6 * ux,
                        c,
                        0.7,
                    )
                remplir(
                    trace(*pied), degrade(0, cy - 1, 0, cy + 2, "#FFFFFF", "#C8D2EA")
                )

            jambe(
                (2.2, -7.4),
                (2.4, -1.8),
                (
                    (1.2, -2.0),
                    (3.6, -2.0),
                    (3.9, -0.6, 3.6, 0.2),
                    (-0.6, 0.2),
                    (-0.8, -0.9, 1.2, -2.0),
                ),
                1,
            )
            jambe(
                (-4.0, -9.6),
                (-8.4, -5.2),
                (
                    (-7.6, -6.4),
                    (-7.4, -4.2),
                    (-8.8, -3.4),
                    (-11.6, -6.4),
                    (-11.4, -7.8, -10.0, -7.4),
                ),
                -1,
            )
            short = trace(
                (-3.6, -14.6),
                (3.6, -14.6),
                (4.2, -11.4, 3.9, -8.8),
                (0.4, -9.0),
                (-1.0, -10.4),
                (-3.8, -7.8),
                (-5.6, -10.4),
                (-4.0, -12.4, -3.6, -14.6),
            )
            remplir(short, degrade(-4, 0, 4, 0, "#D2D8E6", "#8E9AB6", "#5E6A8E"))
            with decoupe(short):
                for k in range(26):
                    ovale(
                        -4.6 + 1.9 * (k % 5) + 0.6 * (k // 5 % 2),
                        -14 + 1.1 * (k // 5),
                        0.34,
                        0.2,
                        "#4E5A7E",
                    )

            # Anorak rouge
            def manche(points):
                m = ruban(lisser(points, 8), (1.75, 1.5, 1.15))
                m.addEllipse(QPointF(*points[0]), 1.75, 1.75)
                m.setFillRule(Qt.FillRule.WindingFill)
                remplir(m, degrade(0, -25, 0, -15, "#FF6E62", rouge, sombre))

            manche([(3.6, -22.4), (7.0, -20.4), (9.6, -23.4)])
            manche([(-3.6, -22.4), (-7.0, -19.6), (-9.8, -20.6)])
            for px, py in ((10.2, -24.2), (-10.8, -20.9)):
                ovale(
                    px + (-0.4 if px > 0 else 0.6),
                    py + (0.7 if px > 0 else 0.1),
                    1.25,
                    1.15,
                    "#1A1E3A",
                )
                ovale(px, py, 1.05, 1.0, peau)
            buste = trace(
                (-4.4, -14.0),
                (-4.8, -19, -4.6, -23.0),
                (0, -25.4, 4.6, -23.0),
                (4.8, -19, 4.4, -14.0),
                (0, -13.0, -4.4, -14.0),
            )
            remplir(buste, degrade(-5, 0, 5, 0, "#FF6E62", rouge, sombre))
            # Grand col de perles
            col = trace(
                (-5.4, -22.6),
                (0, -26.8, 5.4, -22.6),
                (5.4, -18.4, 0, -16.2),
                (-5.4, -18.4, -5.4, -22.6),
            )
            remplir(col, "#FFFFFF")
            with decoupe(col):
                for j in range(9):
                    r = 1.1 + 0.62 * j
                    anneau = QPainterPath()
                    anneau.addEllipse(QPointF(0, -23.0), 1.0 * r, 1.12 * r)
                    trait(anneau, perles[(3 * j + j // 3) % 6], 0.56)
                    for k in range(16):
                        if (k + j) % 2 == 0:
                            t = math.tau * k / 16
                            ovale(
                                r * math.cos(t),
                                -23.0 + 1.12 * r * math.sin(t),
                                0.26,
                                0.26,
                                perles[(3 * j + 2) % 6],
                            )
            # Tête, chignon et rire
            ovale(0, -33.6, 1.5, 1.6, "#1A1426")
            remplir(rect(-1.2, -34.0, 2.4, 0.9), "#E2283E")
            ovale(0, -29.4, 3.7, 3.7, "#1A1426")
            visage = trace(
                (-3.1, -29.0),
                (-3.2, -32.0, 0, -32.0),
                (3.2, -32.0, 3.1, -29.0),
                (3.0, -25.2, 0, -24.6),
                (-3.0, -25.2, -3.1, -29.0),
            )
            remplir(visage, degrade(-3, 0, 3, 0, "#FFDCB8", peau, "#E2A67E"))
            remplir(
                trace(
                    (-3.3, -28.6),
                    (-3.4, -32.6, 0, -32.6),
                    (3.4, -32.6, 3.3, -28.6),
                    (2.8, -31.0, 0, -31.2),
                    (-2.8, -31.0, -3.3, -28.6),
                ),
                "#1A1426",
            )
            for s in (-1, 1):
                courbe(0.7 * s, -28.8, 1.45 * s, -29.7, 2.2 * s, -28.8, "#1A1426", 0.4)
                ovale(2.1 * s, -27.4, 0.75, 0.5, rgba("#FF6E6E", 150))
            remplir(
                trace(
                    (-1.4, -27.0),
                    (0, -26.6, 1.4, -27.0),
                    (0.9, -25.6, 0, -25.6),
                    (-0.9, -25.6, -1.4, -27.0),
                ),
                "#8E1E3A",
            )
            remplir(
                trace(
                    (-1.1, -26.85), (0, -26.55, 1.1, -26.85), (0, -26.2, -1.1, -26.85)
                ),
                "#FFFFFF",
            )

    def chien(x, y, e):
        """Chien de traîneau assis, museau levé vers le ciel."""
        blanc, creme, gris, nuit = "#FFFFFF", "#EEF2FA", "#A2AAC8", "#4E5684"
        with repere(x, y, e):
            halo(0, 0.3, 8.6, 1.2, "#3E5E9E", 220)
            queue = ruban(
                lisser([(5.0, -2.2), (9.2, -4.6), (8.4, -9.4), (5.2, -9.0)], 8),
                (1.4, 2.0, 1.8, 0.4),
            )
            remplir(queue, degrade(4, 0, 10, 0, blanc, gris))
            for s in (-1, 1):
                ovale(
                    4.0 * s,
                    -2.8,
                    2.7,
                    3.1,
                    degrade(-6, 0, 6, 0, creme, gris, "#7E88B2"),
                )
                ovale(4.6 * s, -0.4, 2.0, 0.8, blanc)
            corps = trace(
                (-3.8, -12), (-5.4, -6, -4.0, -0.2), (4.0, -0.2), (5.4, -6, 3.8, -12)
            )
            remplir(corps, degrade(-5, 0, 5, 0, creme, gris, "#7E88B2"))
            jabot = trace(
                (-3.0, -12),
                (-3.9, -9),
                (-3.0, -8.4),
                (-3.5, -6.0),
                (-2.2, -5.6),
                (-1.8, -3.0),
                (0, -4.0),
                (1.8, -3.0),
                (2.2, -5.6),
                (3.5, -6.0),
                (3.0, -8.4),
                (3.9, -9),
                (3.0, -12),
            )
            remplir(jabot, blanc)
            for s in (-1, 1):
                remplir(
                    trace(
                        (0.4 * s, -5.0),
                        (2.6 * s, -5.4),
                        (2.7 * s, -1.2),
                        (3.2 * s, -0.2, 2.5 * s, 0.2),
                        (0.4 * s, 0.2),
                    ),
                    degrade(-2.8, 0, 2.8, 0, blanc, creme, "#C2CAE2"),
                )
                for d in (1.1, 1.8):
                    ligne(d * s, -0.7, d * s, 0.1, "#7E88B2", 0.2)
            # Harnais
            trait(
                trace((-3.6, -11.2), (0, -6.6), (3.6, -11.2), ferme=False),
                "#E2283E",
                0.8,
            )
            tete = trace(
                (0, -19.0),
                (1.5, -19.2, 2.2, -18.6),
                (3.0, -21.0, 4.4, -22.4),
                (5.4, -19.6, 4.8, -16.6),
                (6.6, -14.6),
                (5.2, -14.0),
                (5.6, -12.2),
                (3.8, -12.0, 2.6, -10.4),
                (1.4, -9.2, 0, -9.2),
                (-1.4, -9.2, -2.6, -10.4),
                (-3.8, -12.0, -5.6, -12.2),
                (-5.2, -14.0),
                (-6.6, -14.6),
                (-4.8, -16.6),
                (-5.4, -19.6, -4.4, -22.4),
                (-3.0, -21.0, -2.2, -18.6),
                (-1.5, -19.2, 0, -19.0),
            )
            remplir(tete, degrade(-6, 0, 6, 0, creme, gris, "#7E88B2"))
            for s in (-1, 1):
                remplir(
                    trace(
                        (2.8 * s, -18.4),
                        (3.2 * s, -20.2, 4.2 * s, -21.2),
                        (4.7 * s, -19.0, 4.0 * s, -17.2),
                    ),
                    "#F2B2B8",
                )
            with decoupe(tete):
                remplir(
                    trace(
                        (-0.5, -19.4),
                        (0, -16.4),
                        (0.5, -19.4),
                        (0.9, -16.6, 3.0, -16.4),
                        (4.8, -15.4, 4.6, -12),
                        (3, -8),
                        (-3, -8),
                        (-4.6, -12),
                        (-4.8, -15.4, -3.0, -16.4),
                        (-0.9, -16.6, -0.5, -19.4),
                    ),
                    blanc,
                )
            for s in (-1, 1):
                remplir(
                    trace(
                        (1.0 * s, -15.0),
                        (1.9 * s, -16.4, 3.0 * s, -15.4),
                        (2.2 * s, -14.4, 1.0 * s, -15.0),
                    ),
                    nuit,
                )
                ovale(2.0 * s, -15.3, 0.62, 0.62, "#6EC2F2")
                ovale(2.0 * s, -15.3, 0.32, 0.36, "#101836")
                ovale(2.0 * s - 0.16, -15.5, 0.15, 0.15, "#FFFFFF")
            remplir(
                trace(
                    (-1.1, -13.4),
                    (0, -14.0, 1.1, -13.4),
                    (0.8, -12.2, 0, -12.1),
                    (-0.8, -12.2, -1.1, -13.4),
                ),
                "#161A34",
            )
            remplir(
                trace(
                    (-1.6, -11.6),
                    (0, -11.0, 1.6, -11.6),
                    (1.2, -9.8, 0, -9.7),
                    (-1.2, -9.8, -1.6, -11.6),
                ),
                "#7E1A3A",
            )
            remplir(
                trace(
                    (-0.8, -10.8),
                    (0, -10.6, 0.8, -10.8),
                    (1.0, -8.7, 0, -8.5),
                    (-1.0, -8.7, -0.8, -10.8),
                ),
                "#FF7E92",
            )
            trait(
                trace(
                    (-2.0, -11.9),
                    (-0.9, -10.9, 0, -12.0),
                    (0.9, -10.9, 2.0, -11.9),
                    ferme=False,
                ),
                "#161A34",
                0.26,
            )

    def frise():
        """Losanges et zigzags de perles."""
        remplir(rect(-1, 93.2, 102, 8), "#FFFFFF")
        couleurs = ("#E2283E", "#1E4EB2", "#FFC61E", "#2E9E6E")
        for k in range(18):
            x = 0.4 + 6.0 * k
            c = couleurs[k % 4]
            for q, t in ((2.6, c), (1.7, "#FFFFFF"), (1.0, couleurs[(k + 1) % 4])):
                remplir(
                    trace((x, 96.9 - q), (x + q, 96.9), (x, 96.9 + q), (x - q, 96.9)), t
                )
            for d in (94.9, 98.9):
                remplir(
                    trace(
                        (x + 3.0, d - 0.9),
                        (x + 3.9, d),
                        (x + 3.0, d + 0.9),
                        (x + 2.1, d),
                    ),
                    "#1A1E3A",
                )
        remplir(rect(-1, 93.2, 102, 0.7), "#E2283E")
        remplir(rect(-1, 99.6, 102, 0.6), "#E2283E")

    def groenland(l, h):
        remplir(rect(0, 0, l, h / 2), "#FFFFFF")
        remplir(rect(0, h / 2, l, h / 2), "#C8102E")
        x, r = 7 * l / 18, h / 3
        ovale(x, h / 2, r, r, "#C8102E")
        with decoupe(rect(0, h / 2, l, h / 2)):
            ovale(x, h / 2, r, r, "#FFFFFF")

    def danemark(l, h):
        """Dannebrog."""
        remplir(rect(0, 0, l, h), "#C8102E")
        remplir(rect(12 * h / 28, 0, 4 * h / 28, h), "#FFFFFF")
        remplir(rect(0, 12 * h / 28, l, 4 * h / 28), "#FFFFFF")

    def drapeau():
        """Erfalasorput, puis drapeau du Danemark."""
        with cadre_drapeau(15.6, 10.4):
            groenland(15.6, 10.4)
        with cadre_drapeau(13.74, 10.4, 21.2):
            danemark(13.74, 10.4)

    # 1.6 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        aurore()
        match()
        fjord()
        village()
        narval(15.0, 72.6, 0.74, 3)
        narval(23.0, 88.4, 1.0, 9)
        rive()
        ballon(57.6, 86.6, 2.2)
        fillette(72.0, 90.6, 0.9)
        chien(90.4, 90.6, 0.94)
        assombrir_bords("#040A2E", 100)
        frise()
        drapeau()
    finally:
        painter.restore()
