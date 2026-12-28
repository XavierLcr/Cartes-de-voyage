################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.228 – Suisse                                                             #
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


def draw_switzerland_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    L'aube embrase le Cervin, qui se mire dans un lac d'altitude. Un saint-bernard, race
    née à l'hospice du col, pose avec le tonnelet que lui prête la légende ; à côté de
    lui résonne un cor des Alpes. Le petit train rouge des Grisons franchit le viaduc de
    Landwasser, un chalet fleurit ses balcons de géraniums, l'edelweiss et la gentiane
    percent l'herbe. La frise est un papier découpé du Pays-d'Enhaut : la montée à
    l'alpage, en ombres noires. Comme celui du Vatican, le drapeau est carré.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (76, 25)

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

    def rayons(x, y, n, portee, couleur, alpha):
        """Rayons de lumière en éventail."""
        for i in range(n):
            a, d = math.radians(i * 360 / n + 6), (0.35 + 0.3 * (i % 3)) / n
            remplir(
                trace(
                    (x, y),
                    (x + portee * math.cos(a - d), y + portee * math.sin(a - d)),
                    (x + portee * math.cos(a + d), y + portee * math.sin(a + d)),
                ),
                rgba(couleur, alpha),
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

    def brume(y, h, couleur, alpha):
        """Voile horizontal, plus dense en bas."""
        painter.fillRect(
            QRectF(-1, y, 102, h),
            degrade(0, y, 0, y + h, rgba(couleur, 0), rgba(couleur, alpha)),
        )

    def feuille(x, y, angle, l, large, couleur, nervure):
        """Grande feuille à nervures pennées."""
        with repere(x, y, 1, angle):
            remplir(
                trace(
                    (0, 0),
                    (l * 0.2, -large, l * 0.7, -large * 0.85, l, 0),
                    (l * 0.7, large * 0.75, l * 0.2, large * 0.9, 0, 0),
                ),
                couleur,
            )
            remplir(
                trace(
                    (0, 0),
                    (l * 0.2, -large, l * 0.7, -large * 0.85, l, 0),
                    (l * 0.5, -large * 0.1, 0, 0),
                ),
                rgba("#FFFFFF", 30),
            )
            courbe(
                0,
                0,
                l * 0.5,
                -large * 0.08,
                l * 0.95,
                0,
                rgba(nervure, 200),
                0.045 * l**0.5 + 0.08,
            )
            if detail:
                nervures = QPainterPath()
                for i in range(1, 8):
                    k = i / 8.4
                    w = large * 0.8 * math.sin(math.pi * (0.16 + 0.8 * k))
                    for s in (-1, 1):
                        nervures.moveTo(l * k, 0)
                        nervures.quadTo(
                            l * (k + 0.05), s * w * 0.5, l * (k + 0.13), s * w * 0.92
                        )
                trait(nervures, rgba(nervure, 105), 0.03 * l**0.5 + 0.04)

    def herbes(n, zone, hauteur, couleurs, alea, penche=0.0):
        """Brins d'herbe de plus en plus hauts vers le premier plan."""
        x1, y1, x2, y2 = zone
        lots = {}
        for _ in range(nombre(n)):
            p = alea.random() ** 0.8
            x, y = alea.uniform(x1, x2), y1 + p * (y2 - y1)
            h = hauteur * (0.25 + 0.75 * p) * alea.uniform(0.6, 1.3)
            lot = lots.setdefault((alea.choice(couleurs), int(p * 3)), QPainterPath())
            lot.moveTo(x, y)
            lot.quadTo(
                x + (penche + alea.uniform(-0.15, 0.15)) * h * 0.4,
                y - h * 0.6,
                x + (penche + alea.uniform(-0.45, 0.45)) * h,
                y - h,
            )
        for (c, k), lot in lots.items():
            trait(lot, c, 0.12 + 0.06 * k)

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

    # 1.2 -- Aube et Cervin ----------------------------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 60),
            degrade(0, 0, 0, 52, "#1E5EB8", "#4E9EE2", "#A2D8F2", "#FFDCC8", "#FFC27E"),
        )
        x, y = SOLEIL
        halo(x, y, 46, 38, "#FFE8A8", 190)
        rayons(x, y, 22, 80, "#FFFFFF", 38)
        halo(x, y, 15, 15, "#FFF8CE", 240)
        ovale(x, y, 5.4, 5.4, radial(x, y, 5.4, "#FFFFFF", "#FFFBDC", "#FFDC7E"))
        for px, py, l, h, c in (
            (66, 9, 15, 1.0, "#FFFFFF"),
            (88, 13, 13, 0.9, "#FFE8DC"),
            (26, 25, 9, 0.8, "#FFE2D2"),
            (62, 17, 8, 0.6, "#FFF0E2"),
        ):
            remplir(
                trace(
                    (px - l, py),
                    (px - 0.4 * l, py - 1.6 * h, px + 0.3 * l, py - 1.1 * h),
                    (px + 0.8 * l, py - 0.9 * h, px + l, py - 0.1),
                    (px + 0.2 * l, py + 0.7 * h, px - l, py),
                ),
                rgba(c, 190),
            )

    def lointains():
        alea = random.Random(1865)
        montagne(
            [
                (-6, 46),
                (3, 38.0),
                (10, 43),
                (17, 36.6),
                (24, 44),
                (34, 41),
                (58, 44),
                (66, 38.4),
                (73, 43.0),
                (82, 36.0),
                (91, 42),
                (97, 37),
                (106, 44),
            ],
            56,
            "#FFC2AE",
            "#7E8ED2",
            alea,
            ("#FFF2E6", "#B2C2F2"),
            44.0,
            0.9,
        )
        brume(44, 10, "#FFE6D2", 170)

    ARETE = [
        (42.2, 6.8),
        (43.2, 10.6),
        (42.2, 15.0),
        (44.0, 19.6),
        (43.0, 24.6),
        (46.0, 30.6),
        (45.2, 36.4),
        (49.4, 43.4),
        (50.0, 56),
    ]
    FLANC_EST = [
        (3, 56),
        (9, 48.6),
        (14.4, 45.6),
        (19.6, 40.6),
        (24.4, 37.2),
        (28.4, 31.0),
        (31.6, 27.4),
        (34.6, 21.0),
        (37.0, 16.8),
        (38.6, 11.6),
        (40.4, 8.4),
        (42.2, 6.8),
    ]
    FLANC_NORD = [
        (42.2, 6.8),
        (45.0, 7.8),
        (47.8, 9.2),
        (49.2, 12.8),
        (51.6, 16.6),
        (53.2, 21.0),
        (56.6, 25.4),
        (59.0, 30.4),
        (63.6, 34.8),
        (67.4, 38.8),
        (73.6, 42.2),
        (79.6, 47.0),
        (88, 56),
    ]

    def cervin():
        """Pyramide du Cervin : face est au soleil levant, face nord dans l'ombre."""
        alea = random.Random(4478)
        est, nord = trace(*FLANC_EST, *ARETE[1:]), trace(*FLANC_NORD, *ARETE[:0:-1])
        remplir(est, degrade(40, 7, 24, 56, "#FFE2A8", "#FFA272", "#E8747E", "#A85E92"))
        remplir(
            nord, degrade(46, 7, 66, 56, "#7E8EDC", "#4E62BE", "#3E4EA2", "#5E72BE")
        )
        for zone, jour, roche, sens in (
            (
                est,
                ("#FFF6E8", "#FFE8CE", "#FFD2B2"),
                ("#B25272", "#8E4676", "#C8626A"),
                -1,
            ),
            (
                nord,
                ("#E2EAFF", "#B2C6FA", "#8EA8EE"),
                ("#2A367E", "#364492", "#222E6E"),
                1,
            ),
        ):
            with decoupe(zone):
                for _ in range(
                    nombre(470 if sens < 0 else 330)
                ):  # barres rocheuses, névés et couloirs
                    t = alea.random() ** 0.62
                    y = 7 + 47 * t
                    x = 43.5 + sens * alea.uniform(0, 1) * (2 + 36 * t)
                    l = alea.uniform(0.7, 3.6) * (0.5 + t)
                    p = alea.uniform(0.35, 0.85) * sens
                    c = alea.choice(jour if alea.random() < 0.42 + 0.3 * t else roche)
                    if alea.random() < 0.55:  # le long de la pente
                        remplir(
                            trace(
                                (x, y),
                                (x + p * l + 0.3 + 0.1 * l, y + 0.8 * l),
                                (x + 1.1 * p * l, y + 1.3 * l),
                                (x + 0.3 * p * l, y + 0.6 * l),
                            ),
                            rgba(c, 165),
                        )
                    else:  # strates
                        remplir(
                            trace(
                                (x, y),
                                (x + sens * l, y + 0.36 * l),
                                (x + 0.8 * sens * l, y + 0.36 * l + 0.4),
                                (x + 0.2 * sens * l, y + 0.5),
                            ),
                            rgba(c, 175),
                        )
                if sens < 0:
                    halo(20, 57, 24, 9, "#FFF2E2", 200)
                else:  # glaciers suspendus
                    remplir(
                        trace(
                            (50, 45),
                            (56, 41.6, 62, 43.4),
                            (70, 45.4, 78, 47.6),
                            (90, 56),
                            (48, 56),
                        ),
                        degrade(0, 42, 0, 56, "#E8F0FF", "#A2B8F2"),
                    )
                    for k in range(9):
                        courbe(
                            53 + 3.4 * k,
                            44.4 + 0.5 * k,
                            54 + 3.4 * k,
                            47 + 0.4 * k,
                            52.8 + 3.6 * k,
                            50 + 0.5 * k,
                            rgba("#6E86D8", 150),
                            0.24,
                        )
        trait(trace(*ARETE, ferme=False), rgba("#FFF6E2", 230), 0.34)
        trait(trace(*FLANC_EST[4:], ferme=False), rgba("#FFF2C8", 230), 0.3)
        for k in range(7):  # nuage en bannière
            halo(
                48 + 2.6 * k,
                9.6 + 0.2 * k * math.sin(k),
                3.2 + 0.5 * k,
                1.5 + 0.16 * k,
                "#FFF2E6",
                150 - 14 * k,
            )

    # 1.3 -- Lac, viaduc et chalet ---------------------------------------------

    def lac():
        alea = random.Random(3)
        remplir(
            rect(-1, 55, 102, 18),
            degrade(0, 55, 0, 70, "#FFD8B8", "#8EC2E8", "#3E86C8", "#1E5EA8"),
        )
        with decoupe(rect(-1, 55.2, 102, 16)):  # reflet du Cervin
            for pts, c in (
                (FLANC_EST + ARETE[1:], "#F2947E"),
                (FLANC_NORD + ARETE[:0:-1], "#4E62BE"),
            ):
                remplir(
                    trace(*[(x, 55.4 + (56 - y) * 0.34) for x, y in pts]), rgba(c, 165)
                )
        for _ in range(nombre(150)):
            x, y = alea.uniform(-2, 100), 55.6 + 14 * alea.random() ** 1.2
            l = alea.uniform(0.8, 4)
            ligne(
                x,
                y,
                x + l,
                y,
                rgba(alea.choice(("#FFFFFF", "#FFE2C2", "#2E72B8")), 110),
                0.16,
            )

    def sapin(x, y, h, graine):
        alea = random.Random(graine)
        remplir(rect(x - 0.03 * h, y - 0.1 * h, 0.06 * h, 0.11 * h), "#4E3236")
        n = 8
        for k in range(n):
            t = k / n
            yb, w = y - 0.05 * h - 0.88 * h * t, 0.24 * h * (1 - t) ** 0.9 + 0.02 * h
            dents = []
            for i in range(7):
                s = -1 + 2 * i / 6
                dents.append(
                    (
                        x + s * w,
                        yb
                        + 0.03 * h * (1 - s * s)
                        + (0.02 * h if i % 2 else -0.012 * h) * alea.uniform(0.6, 1.3),
                    )
                )
            remplir(
                trace((x, yb - 0.24 * h), *dents),
                degrade(x - w, 0, x + w, 0, "#0E4A4A", "#1E6E4E", "#6EAE5A"),
            )

    def contreforts():
        """Moraines et alpages boisés au pied du Cervin."""
        alea = random.Random(17)
        for pts, c1, c2 in (
            (
                [
                    (-2, 52.4),
                    (10, 50.2),
                    (22, 52.6),
                    (34, 50.0),
                    (47, 52.8),
                    (60, 50.6),
                    (74, 52.8),
                    (88, 50.8),
                    (103, 52.0),
                ],
                "#8E6E92",
                "#5E5A8E",
            ),
            (
                [
                    (-2, 54.4),
                    (14, 53.2),
                    (28, 54.4),
                    (42, 53.0),
                    (56, 54.4),
                    (70, 53.2),
                    (103, 54.0),
                ],
                "#7EA868",
                "#2E6E5E",
            ),
        ):
            crete = lisser(pts, 7)
            remplir(
                trace(*crete, (103, 55.8), (-2, 55.8)), degrade(0, 50, 0, 56, c1, c2)
            )
        for _ in range(nombre(110)):
            x = alea.uniform(-1, 101)
            h = alea.uniform(0.9, 2.2)
            remplir(
                trace((x - 0.24 * h, 55.7), (x, 55.7 - h), (x + 0.24 * h, 55.7)),
                alea.choice(("#1E5A52", "#2E6E56", "#164A4A")),
            )
        ligne(-1, 55.7, 101, 55.7, rgba("#FFF2DE", 150), 0.16)

    def viaduc():
        """Viaduc de Landwasser : hautes piles de pierre et tablier en courbe."""
        alea = random.Random(1902)
        remplir(
            trace((57, 62), (58.6, 50), (61, 45.4), (64.6, 44.2), (67, 50), (69, 62)),
            degrade(56, 0, 69, 0, "#5EA25E", "#2E6E52"),
        )

        def tablier(x):
            return 43.6 - 0.085 * (x - 62) + 0.0009 * (x - 62) ** 2

        pierre = degrade(62, 40, 103, 62, "#FFE8CE", "#E2C2AE", "#B29AA8")
        ouvrage = QPainterPath()
        ouvrage.setFillRule(Qt.FillRule.WindingFill)
        haut = [(62 + 2 * k, tablier(62 + 2 * k)) for k in range(22)]
        ouvrage.addPath(trace(*haut, *[(x, y + 2.0) for x, y in haut[::-1]]))
        piles = [68.6 + 7.2 * k for k in range(5)]
        for px in piles:
            ouvrage.addPath(
                trace(
                    (px - 1.0, tablier(px) + 1.6),
                    (px + 1.0, tablier(px) + 1.6),
                    (px + 1.5, 64),
                    (px - 1.5, 64),
                )
            )
        remplir(ouvrage, pierre)
        for px in [61.4] + piles:  # arcs en plein cintre
            x1, x2 = px + 1.0, px + 6.2
            y = tablier(px + 3.6) + 1.9
            remplir(
                trace(
                    (x1 - 0.2, y - 0.4),
                    (x2 + 0.2, y - 0.4),
                    (x2 + 0.1, y + 3.0),
                    (x2 - 0.2, y + 0.5, 0.5 * (x1 + x2), y + 0.4),
                    (x1 + 0.2, y + 0.5, x1 - 0.1, y + 3.0),
                ),
                pierre,
            )
        with decoupe(ouvrage):
            for px in piles:
                remplir(
                    trace(
                        (px + 0.3, tablier(px) + 2),
                        (px + 1.0, tablier(px) + 2),
                        (px + 1.5, 64),
                        (px + 0.5, 64),
                    ),
                    rgba("#6E5E92", 150),
                )
                for k in range(20):
                    ligne(
                        px - 1.6,
                        44 + 1.05 * k,
                        px + 1.6,
                        44 + 1.05 * k,
                        rgba("#8E6E82", 110),
                        0.12,
                    )
            for _ in range(nombre(90)):
                x, y = alea.uniform(62, 102), alea.uniform(39, 63)
                ligne(
                    x,
                    y,
                    x + 0.6,
                    y,
                    rgba(alea.choice(("#FFFFFF", "#8E6E82")), 130),
                    0.24,
                )
        trait(trace(*[(x, y - 0.1) for x, y in haut], ferme=False), "#FFF2DE", 0.5)
        for k in range(5):  # le train rouge
            x1 = 65.6 + 7.3 * k
            x2 = x1 + 6.9
            y1, y2 = tablier(x1) - 0.4, tablier(x2) - 0.4
            nez = 1.3 if k == 0 else 0.1
            voiture = trace(
                (x1 + nez * 0.2, y1),
                (x1, y1 - 1.0, x1 + nez, y1 - 2.7),
                (x2 - 0.1, y2 - 2.7),
                (x2, y2),
            )
            remplir(
                voiture, degrade(0, y1 - 2.8, 0, y1, "#FF6A4E", "#E2202A", "#A2142E")
            )
            ligne(x1 + nez, y1 - 2.7, x2 - 0.1, y2 - 2.7, "#E8E2EE", 0.36)
            for i in range(5):
                f = x1 + 1.2 + 1.12 * i
                remplir(
                    rect(f, y1 - 2.15 + 0.16 * (y2 - y1) * i, 0.86, 0.94),
                    "#1E3A6E" if k else "#2E2A4E",
                )
                ligne(
                    f + 0.1,
                    y1 - 1.9 + 0.16 * (y2 - y1) * i,
                    f + 0.6,
                    y1 - 1.9 + 0.16 * (y2 - y1) * i,
                    "#A2D8F2",
                    0.17,
                )
            ligne(x1 + 0.6, y1 - 0.8, x2 - 0.2, y2 - 0.8, "#FFFFFF", 0.2)
        for px in piles:  # caténaire
            ligne(px + 0.2, tablier(px), px + 0.2, tablier(px) - 4.8, "#5E4E6E", 0.18)
        trait(
            trace(*[(x, y - 4.4) for x, y in haut[1:]], ferme=False),
            rgba("#5E4E6E", 180),
            0.1,
        )

    def rives():
        remplir(
            trace(
                (-2, 70),
                (-2, 54.6),
                (8, 53.0, 18, 55.6),
                (26, 58.0, 33, 60.2),
                (20, 63, -2, 70),
            ),
            degrade(0, 53, 0, 66, "#C2E27E", "#5EAE52", "#2E7E4A"),
        )
        remplir(
            trace(
                (103, 74),
                (103, 56.6),
                (88, 55.6, 74, 58.6),
                (64, 60.6, 58, 62.4),
                (74, 66, 103, 74),
            ),
            degrade(0, 56, 0, 70, "#B2DC72", "#4E9E4E", "#1E6E46"),
        )
        for x, y, h, g in (
            (62.6, 61.4, 10, 1),
            (66.0, 61.6, 13, 2),
            (98, 60.4, 14, 3),
            (92.6, 60.6, 10, 4),
            (102, 61.4, 18, 5),
            (26.6, 60.0, 11, 6),
            (30.0, 60.8, 8, 7),
            (0, 57, 17, 8),
            (5.0, 56.6, 13, 9),
        ):
            sapin(x, y, h, g)

    def chalet(x, y, e):
        """Chalet de madriers, balcons de géraniums, toit chargé de pierres."""
        clair, bois, ombre = "#E8A25E", "#A85E32", "#5E2E26"
        alea = random.Random(1291)
        with repere(x, y, e):
            ovale(1, 0.4, 15, 1.4, rgba("#1E5E3E", 150))
            remplir(
                trace((8.4, 0.2), (8.4, -11.6), (15.0, -12.4), (15.0, -1.2)),
                degrade(8, 0, 15, 0, "#7E4230", "#4E2628"),
            )
            remplir(
                rect(-9.6, -5.0, 18.0, 5.2),
                degrade(-9, 0, 9, 0, "#FFFFFF", "#F2E8E2", "#C2B2C6"),
            )
            facade = trace(
                (-9.6, -4.8), (-9.6, -11.6), (-0.6, -19.0), (8.4, -11.6), (8.4, -4.8)
            )
            remplir(facade, degrade(-9.6, 0, 8.4, 0, clair, bois, "#8E4A2E"))
            with decoupe(facade):
                for k in range(16):
                    ligne(
                        -10, -5.4 - 0.9 * k, 9, -5.4 - 0.9 * k, rgba(ombre, 130), 0.16
                    )
            for px in (-6.4, 4.2):
                remplir(rect(px, -3.8, 2.4, 2.6), "#5E4662")
                remplir(rect(px + 0.2, -3.6, 2.0, 2.2), "#FFE8A2")
            remplir(
                trace((-1.6, 0.2), (-1.6, -3.0), (-0.4, -4.2, 0.8, -3.0), (0.8, 0.2)),
                "#7E3E2A",
            )
            for y0, xs in ((-8.8, (-7.6, -4.0, 0.6, 4.2)), (-13.8, (-2.8, 0.2))):
                for px in xs:
                    remplir(rect(px, y0, 2.0, 2.4), "#FFFFFF")
                    remplir(rect(px + 0.2, y0 + 0.2, 1.6, 2.0), "#FFE28E")
                    ligne(px + 1.0, y0 + 0.2, px + 1.0, y0 + 2.2, "#FFFFFF", 0.17)
                    for s in (-0.75, 2.0):
                        remplir(
                            rect(px + s, y0, 0.75, 2.4),
                            "#D8242E" if y0 > -10 else "#2E8E52",
                        )
            for y0, x1, x2 in (
                (-6.0, -9.8, 8.6),
                (-11.0, -4.4, 3.4),
            ):  # balcons fleuris
                remplir(rect(x1, y0, x2 - x1, 1.3), "#6E3426")
                for k in range(int((x2 - x1) / 0.62)):
                    ovale(
                        x1 + 0.3 + 0.62 * k,
                        y0 - 0.1 + alea.uniform(-0.3, 0.2),
                        0.42,
                        0.42,
                        alea.choice(
                            ("#FF3E4E", "#E2203A", "#FF7E92", "#3E9E4E", "#FF3E4E")
                        ),
                    )
            for pts, c in (
                (
                    ((-0.6, -20.6), (6.4, -20.8), (17.2, -12.4), (10.6, -10.6)),
                    degrade(0, -20, 12, -10, "#8E5E5A", "#5E3A46"),
                ),
                (
                    (
                        (-0.6, -20.6),
                        (-12.0, -11.2),
                        (-11.0, -10.2),
                        (-0.6, -18.8),
                        (9.6, -10.4),
                        (10.6, -11.2),
                    ),
                    "#4E2A2E",
                ),
            ):
                remplir(trace(*pts), c)
            trait(
                trace((-12.0, -11.2), (-0.6, -20.6), (10.6, -11.2), ferme=False),
                "#C27A4A",
                0.34,
            )
            for k in range(8):
                ovale(
                    3.2 + 1.5 * (k % 5) + 0.7 * (k // 5),
                    -18.6 + 1.3 * (k % 5) - 1.0 * (k // 5),
                    0.66,
                    0.36,
                    "#D8CCD2",
                )
            remplir(rect(3.4, -22.6, 1.6, 3.4), "#F2E8E2")
            remplir(rect(3.1, -23.0, 2.2, 0.6), "#7E5A5E")

    # 1.4 -- Prairie et premier plan -------------------------------------------

    def prairie():
        alea = random.Random(1848)
        remplir(
            trace(
                (-2, 101),
                (-2, 68.0),
                (16, 63.6, 36, 66.0),
                (58, 68.6, 78, 67.0),
                (92, 66.0, 103, 67.6),
                (103, 101),
            ),
            degrade(0, 64, 0, 95, "#D2EA7E", "#7EC24E", "#2E8E46", "#1E5E3E"),
        )
        for x, y, rx, ry in ((22, 72, 24, 3), (72, 74, 28, 3)):
            halo(x, y, rx, ry, "#FFF6A2", 170)
        herbes(
            520,
            (-1, 68, 101, 96),
            3.4,
            ("#2E8E42", "#A8DC5E", "#5EB24A", "#E2F28E"),
            alea,
            0.3,
        )
        for _ in range(nombre(70)):
            x, y = alea.uniform(0, 100), alea.uniform(68, 92)
            ovale(x, y, 0.3, 0.26, alea.choice(("#FFE24E", "#FFFFFF", "#FF8EB2")))

    def edelweiss(x, y, r):
        for dx, l in ((-0.5, 1.6), (0.6, 1.3)):
            feuille(
                x + dx, y + 1.9 * r, -90 + 40 * dx, l * r, 0.3 * r, "#8EB292", "#D8EED8"
            )
        ligne(x, y, x, y + 2.4 * r, "#7EA87E", 0.2 * r)
        for n, k, c, d in ((8, 1.0, "#D2DCEE", 0), (7, 0.78, "#FFFFFF", 24)):
            for i in range(n):
                with repere(x, y, 1, d + 360 * i / n + 5 * math.sin(3 * i)):
                    l = r * k * (0.86 + 0.2 * math.sin(2.3 * i))
                    remplir(
                        trace(
                            (0, 0),
                            (0.36 * l, -0.26 * l, 0.72 * l, -0.2 * l),
                            (l, 0),
                            (0.72 * l, 0.2 * l),
                            (0.36 * l, 0.26 * l, 0, 0),
                        ),
                        c,
                    )
        for i in range(6):
            a = math.radians(60 * i)
            ovale(
                x + 0.24 * r * math.cos(a),
                y + 0.22 * r * math.sin(a),
                0.14 * r,
                0.13 * r,
                "#F2CE4E",
            )
        ovale(x, y, 0.15 * r, 0.14 * r, "#FFE28E")

    def gentiane(x, y, r, a):
        with repere(x, y, r, a):
            remplir(
                trace(
                    (-0.4, 2.0),
                    (-1.0, 0.2, -0.9, -1.2),
                    (-0.4, -0.7),
                    (0, -1.6),
                    (0.4, -0.7),
                    (0.9, -1.2),
                    (1.0, 0.2, 0.4, 2.0),
                ),
                degrade(-1, 0, 1, 0, "#4E7EFF", "#1E3ED2", "#121E8E"),
            )
            ovale(0, -0.8, 0.5, 0.22, "#0E1666")
            ligne(0, 2.0, 0, 3.4, "#3E8E4E", 0.26)

    def saint_bernard(x, y, e):
        roux, clair, brun, noir, blanc, creme = (
            "#C2622A",
            "#F2A25A",
            "#7E3A24",
            "#2A1A20",
            "#FFFFFF",
            "#FFEBD6",
        )
        alea = random.Random(1800)

        def meches(cx, cy, rx, ry, n, l, tons, ep=0.2):
            for _ in range(nombre(n)):
                t, q = alea.uniform(0, math.tau), math.sqrt(alea.random())
                px, py = cx + q * rx * math.cos(t), cy + q * ry * math.sin(t)
                dx, dy = 0.5 * l * q * math.cos(t), l * (0.7 + 0.4 * q * math.sin(t))
                courbe(
                    px,
                    py,
                    px + 0.7 * dx,
                    py + 0.4 * dy,
                    px + dx,
                    py + dy,
                    rgba(alea.choice(tons), 150),
                    ep,
                )

        with repere(x, y, e):
            halo(1, 0.6, 21, 2.2, "#0E4A2E", 220)
            # Queue en panache
            queue = trace(
                (8, -4.6),
                (15, -7.6, 19.6, -4.4),
                (23.6, -1.0, 20.4, 0.8),
                (14, 2.0, 7, 0.6),
            )
            remplir(queue, degrade(8, 0, 22, 0, roux, clair, blanc))
            # Corps et cuisses
            corps = trace(
                (-8.6, -29),
                (-13.4, -22, -13.6, -13),
                (-15.6, -8, -14.6, -2.6),
                (-13, 0.4, -7, 0.4),
                (7, 0.4),
                (13, 0.4, 14.6, -2.6),
                (15.6, -8, 13.6, -13),
                (13.4, -22, 8.6, -29),
            )
            remplir(corps, degrade(-14, -10, 14, -4, clair, roux, "#A84E26", brun))
            with decoupe(corps):
                meches(-10.6, -13, 4.4, 13, 130, 1.8, (clair, brun, "#FFC88E"))
                meches(10.6, -13, 4.4, 13, 130, 1.8, (clair, brun, roux))
            for s in (-1, 1):
                with repere(11.0 * s, 0, 1, 0, s):  # cuisse et patte arrière
                    remplir(
                        trace(
                            (-3.4, -1.4),
                            (-4.6, -9.6, 0.4, -11.4),
                            (4.8, -10.8, 4.2, -4.2),
                            (4.0, -1.0, 2.0, -0.4),
                        ),
                        degrade(
                            -4, -11, 4, 0, "#E2823E" if s < 0 else roux, roux, brun
                        ),
                    )
                    remplir(
                        trace(
                            (-5.0, 0.7),
                            (-5.6, -2.6, -2.0, -3.0),
                            (2.6, -3.2, 3.6, -0.8),
                            (3.4, 1.0, 0, 1.0),
                        ),
                        degrade(0, -3, 0, 1, blanc, creme, "#D8C2CE"),
                    )
                    for k in (-3.4, -1.8):
                        courbe(
                            k, -1.2, k - 0.3, -0.2, k, 0.7, rgba("#8E6E82", 170), 0.24
                        )
            # Poitrail blanc et pattes avant
            poitrail = trace(
                (-8.4, -28),
                (-10.0, -20, -8.4, -13.4),
                (-8.6, -6, -8.8, -2.4),
                (-9.6, 1.2, -6.0, 1.4),
                (-2.0, 1.5, -1.6, -0.6),
                (-1.6, -6, -1.2, -10.4),
                (0, -9.6, 1.2, -10.4),
                (1.6, -6, 1.6, -0.6),
                (2.0, 1.5, 6.0, 1.4),
                (9.6, 1.2, 8.8, -2.4),
                (8.6, -6, 8.4, -13.4),
                (10.0, -20, 8.4, -28),
            )
            remplir(
                poitrail,
                degrade(-9, 0, 9, 0, blanc, blanc, creme, "#E8CEC6", "#C2A6B8"),
            )
            with decoupe(poitrail):
                halo(0, -9, 3.2, 6.0, "#A88EA8", 190)
                halo(0, -25.4, 9, 4.4, "#B29AB2", 200)
                meches(0, -17, 8, 8, 170, 1.9, (blanc, "#E2D2DC", "#F2DCC8"))
                meches(-5, -5, 3, 6, 50, 1.3, ("#E2D2DC", blanc))
                meches(5, -5, 3, 6, 50, 1.3, ("#CEB6C6", blanc))
            for s in (-1, 1):
                for k in (-1.3, 0.2, 1.7):
                    courbe(
                        5.3 * s + k * 0.9,
                        -1.0,
                        5.2 * s + k,
                        0.2,
                        5.3 * s + k * 0.95,
                        1.2,
                        rgba("#8E6E82", 190),
                        0.26,
                    )
            meches(0, -11.8, 5.4, 1.6, 60, 2.2, (blanc, "#FFF6EE", "#E2D2DC"), 0.26)
            # Collier et tonnelet
            remplir(
                trace(
                    (-8.6, -28.0),
                    (0, -20.6, 8.6, -28.0),
                    (8.2, -25.0),
                    (0, -17.8, -8.2, -25.0),
                ),
                degrade(-8, 0, 8, 0, "#FF4E4E", "#D81E2E", "#8E1232"),
            )
            for k in range(5):
                t = -0.8 + 0.4 * k
                ovale(8 * t, -20.6 - 5.0 * t * t, 0.42, 0.42, "#FFD86E")
            with repere(0, -17.6):
                tonneau = trace(
                    (-4.6, -2.6),
                    (0, -3.8, 4.6, -2.6),
                    (5.3, 0, 4.6, 2.6),
                    (0, 3.8, -4.6, 2.6),
                    (-5.3, 0, -4.6, -2.6),
                )
                remplir(
                    tonneau, degrade(0, -3.6, 0, 3.6, "#F2B26A", "#B8682E", "#6E3222")
                )
                with decoupe(tonneau):
                    for k in range(6):
                        courbe(
                            -5.2,
                            -2.4 + 0.95 * k,
                            0,
                            -3.2 + 1.28 * k,
                            5.2,
                            -2.4 + 0.95 * k,
                            rgba("#5E2A1E", 170),
                            0.16,
                        )
                    for px in (-3.6, 3.6):
                        trait(
                            trace(
                                (px - 0.3, -3.6),
                                (
                                    px + (0.8 if px > 0 else -0.8) - 0.3,
                                    0,
                                    px - 0.3,
                                    3.6,
                                ),
                                ferme=False,
                            ),
                            "#5E5A72",
                            0.9,
                        )
                        trait(
                            trace(
                                (px - 0.4, -3.6),
                                (
                                    px + (0.8 if px > 0 else -0.8) - 0.4,
                                    0,
                                    px - 0.4,
                                    3.6,
                                ),
                                ferme=False,
                            ),
                            "#D2D2E2",
                            0.24,
                        )
                ovale(0, 0, 2.2, 2.2, "#E8202E")
                for a, b in ((3.0, 0.94), (0.94, 3.0)):
                    remplir(rect(-0.5 * a, -0.5 * b, a, b), "#FFFFFF")
            # Tête : oreilles, masque, liste blanche et babines
            for s in (-1, 1):
                with repere(0, 0, 1, 0, s):
                    oreille = trace(
                        (6.0, -45.8),
                        (11.2, -46.8, 13.0, -41.0),
                        (14.4, -35.0, 12.0, -31.0),
                        (9.8, -29.4, 8.4, -32.4),
                        (7.4, -37.0, 6.0, -40.6),
                    )
                    remplir(
                        oreille, degrade(6, -46, 13, -31, "#8E4426", "#5E2A20", noir)
                    )
                    with decoupe(oreille):
                        meches(10.6, -38, 3.4, 8, 34, 1.7, ("#A85E36", "#3A1C1E"))
            crane = trace(
                (0, -48.4),
                (6.6, -48.6, 8.6, -42.6),
                (9.4, -38.6, 8.6, -34.8),
                (9.4, -29.8, 6.4, -27.4),
                (3.4, -25.6, 0, -26.8),
                (-3.4, -25.6, -6.4, -27.4),
                (-9.4, -29.8, -8.6, -34.8),
                (-9.4, -38.6, -8.6, -42.6),
                (-6.6, -48.6, 0, -48.4),
            )
            remplir(crane, degrade(-9, -46, 9, -32, clair, roux, "#A84E26", brun))
            with decoupe(crane):
                for s in (-1, 1):
                    halo(5.0 * s, -39.6, 4.2, 4.4, "#3A1A1E", 235)
                    halo(7.4 * s, -34.0, 3.4, 4.0, "#5E2A22", 200)
                    meches(5.4 * s, -43.6, 3.0, 3.4, 40, 1.3, (clair, brun))
                liste = trace(
                    (0, -48.6),
                    (1.2, -48.6, 1.4, -45),
                    (1.6, -41.6, 2.6, -39.8),
                    (6.4, -37.8, 7.6, -33.8),
                    (8.8, -29, 6.0, -27.2),
                    (3.0, -25.4, 0, -26.8),
                    (-3.0, -25.4, -6.0, -27.2),
                    (-8.8, -29, -7.6, -33.8),
                    (-6.4, -37.8, -2.6, -39.8),
                    (-1.6, -41.6, -1.4, -45),
                    (-1.2, -48.6, 0, -48.6),
                )
                remplir(liste, degrade(-7, -40, 7, -27, blanc, blanc, creme, "#D8BECA"))
                with decoupe(liste):
                    halo(0, -40, 2.4, 3.4, "#E8CEC2", 130)
                    halo(6.6, -30, 3.0, 5, "#B296AE", 150)
                    meches(0, -44, 1.2, 4, 26, 1.0, ("#E2CEC8",), 0.17)
            for s in (-1, 1):  # yeux tombants
                remplir(
                    trace(
                        (3.0 * s, -39.6),
                        (4.3 * s, -41.3, 6.0 * s, -39.6),
                        (5.0 * s, -37.4, 4.0 * s, -37.6),
                        (3.2 * s, -38.2, 3.0 * s, -39.6),
                    ),
                    "#1E1016",
                )
                ovale(4.4 * s, -39.3, 0.98, 0.98, "#A85E26")
                ovale(4.4 * s, -39.3, 0.6, 0.64, "#120A0E")
                ovale(4.4 * s - 0.35, -39.75, 0.3, 0.3, blanc)
                courbe(3.4 * s, -38.1, 4.3 * s, -37.0, 5.4 * s, -38.2, "#E28E86", 0.36)
                courbe(2.8 * s, -41.6, 4.4 * s, -43.2, 6.4 * s, -41.6, "#E2964E", 0.6)
            # Gueule entrouverte, langue, truffe
            remplir(
                trace(
                    (-3.6, -29.6),
                    (0, -31.0, 3.6, -29.6),
                    (2.8, -26.2, 0, -26.0),
                    (-2.8, -26.2, -3.6, -29.6),
                ),
                "#5E1A2A",
            )
            remplir(
                trace(
                    (-2.0, -29.0),
                    (0, -30.0, 2.0, -29.0),
                    (2.7, -24.4, 0, -23.8),
                    (-2.7, -24.4, -2.0, -29.0),
                ),
                degrade(0, -29, 0, -24, "#F2707E", "#FF9EA2"),
            )
            ligne(0, -28.8, 0, -25.4, "#D8505E", 0.24)
            for s in (-1, 1):  # babines
                babine = trace(
                    (0, -33.0),
                    (3.2 * s, -33.6, 6.2 * s, -31.6),
                    (8.0 * s, -28.4, 5.8 * s, -26.7),
                    (3.8 * s, -26.8, 3.0 * s, -29.4),
                    (1.8 * s, -30.6, 0, -30.8),
                )
                remplir(
                    babine,
                    degrade(
                        0, -34, 0, -26, blanc, creme if s < 0 else "#F2DCD8", "#CEB2C2"
                    ),
                )
                courbe(0, -30.8, 1.9 * s, -30.6, 3.0 * s, -29.2, "#4E2A36", 0.34)
                courbe(3.0 * s, -29.2, 3.8 * s, -26.9, 5.8 * s, -26.7, "#8E6A7E", 0.3)
                for k in range(4):
                    ovale(
                        (2.4 + 0.8 * k) * s,
                        -31.4 + 0.44 * (k % 2),
                        0.14,
                        0.14,
                        "#8E6A7E",
                    )
            ligne(0, -34, 0, -30.9, "#4E2A36", 0.34)
            remplir(
                trace(
                    (-2.4, -35.8),
                    (-2.2, -37.1, 0, -37.0),
                    (2.2, -37.1, 2.4, -35.8),
                    (2.0, -33.9, 0, -33.6),
                    (-2.0, -33.9, -2.4, -35.8),
                ),
                degrade(0, -37, 0, -33.6, "#4E3E4E", "#1E1218"),
            )
            ovale(-0.7, -36.4, 0.8, 0.26, rgba("#FFFFFF", 150))
            for s in (-1, 1):
                ovale(1.25 * s, -35.0, 0.42, 0.34, "#000000")

    def corniste(x, y, e):
        """Joueur de cor des Alpes en costume brodé."""
        peau = "#F2BE96"
        with repere(x, y, e):
            halo(-1, 0.4, 8, 1.3, "#0E4A2E", 200)
            for px, c in ((1.4, "#241E2E"), (-2.6, "#3A3246")):
                remplir(
                    trace(
                        (px - 1.2, -17),
                        (px - 1.0, -8, px - 1.0, -2),
                        (px + 1.9, -2),
                        (px + 2.2, -9, px + 2.6, -17),
                    ),
                    c,
                )
                remplir(
                    trace(
                        (px - 2.6, 0.3),
                        (px - 2.4, -1.8, px - 0.8, -2.4),
                        (px + 2.0, -2.4),
                        (px + 2.1, 0.3),
                    ),
                    "#4E2A22",
                )
            torse = trace(
                (-3.6, -28.6),
                (-5.0, -22, -4.4, -15.6),
                (0, -14.6, 5.0, -15.6),
                (5.6, -23, 4.0, -28.6),
                (0, -30.4, -3.6, -28.6),
            )
            remplir(torse, degrade(-5, 0, 5, 0, "#4E7EE2", "#1E46A8", "#122A72"))
            remplir(
                trace(
                    (-3.3, -28.8),
                    (-1.6, -22, -2.4, -15.4),
                    (-4.2, -15.6),
                    (-5.0, -22, -3.6, -28.6),
                ),
                "#FFFFFF",
            )
            remplir(
                trace(
                    (-2.4, -29.0),
                    (-0.4, -22, -1.4, -15.2),
                    (-2.6, -15.3),
                    (-1.8, -22, -3.4, -28.8),
                ),
                "#D8202E",
            )
            for k in range(4):
                edel = (1.4 + 0.4 * math.sin(k), -26.0 + 2.8 * k)
                remplir(etoile(*edel, 0.7, 0.4, 6), "#FFFFFF")
                ovale(*edel, 0.2, 0.2, "#FFD24E")
            # Cor : 3,4 m d'épicéa, pavillon relevé
            cor = lisser(
                [
                    (-3.1, -31.7),
                    (-13, -21.6),
                    (-22.4, -10.8),
                    (-29.6, -2.6),
                    (-33.4, -1.0),
                    (-36.2, -3.2),
                    (-37.2, -6.6),
                ],
                8,
            )
            larg = (0.34, 0.5, 0.74, 1.05, 1.5, 2.3)
            with repere(0.4, 0.9):
                remplir(ruban(cor, larg), rgba("#0E3A26", 90))
            remplir(
                ruban(cor, larg),
                degrade(-4, -31, -34, 0, "#E8A85E", "#F2BE72", "#B26A32"),
            )
            remplir(ruban(cor, larg, 0.1, 0.9), rgba("#7E3E22", 130))
            remplir(ruban(cor, larg, -0.8, -0.4), rgba("#FFF0C8", 200))
            for i in range(5, 40, 5):
                remplir(
                    ruban(
                        cor[i : i + 2],
                        (larg[0] + 0.5 + 0.018 * i, larg[0] + 0.5 + 0.018 * i),
                    ),
                    "#6E3222",
                )
            with repere(-37.4, -7.4, 1, -10):
                ovale(0, 0, 2.7, 1.1, "#FFD89A")
                ovale(0, 0.1, 2.2, 0.8, "#4E1E1A")
                for k in range(5):
                    ovale(
                        -2.2 + 1.1 * k,
                        1.5 + 0.2 * math.sin(k),
                        0.34,
                        0.34,
                        ("#E2203A", "#FFFFFF")[k % 2],
                    )
            # Tête de profil gauche, joue gonflée
            remplir(
                trace((-0.8, -31), (2.6, -31), (3.0, -28.4), (-1.4, -28.4)), "#D8986E"
            )
            remplir(
                trace(
                    (-2.0, -29.4), (0.6, -27.6, 3.4, -29.6), (2.6, -31.0), (-1.4, -31.0)
                ),
                "#FFFFFF",
            )
            visage = trace(
                (3.4, -34.6),
                (3.4, -31.4, 1.0, -30.2),
                (-1.0, -29.6, -2.3, -30.6),
                (-3.2, -31.0, -3.0, -31.8),
                (-3.6, -32.4, -3.0, -33.0),
                (-4.2, -33.6),
                (-3.0, -35.4),
                (-3.0, -38.0, 0.4, -38.2),
                (3.4, -38.0, 3.4, -34.6),
            )
            remplir(visage, degrade(-4, 0, 3.4, 0, "#FFDCBC", peau, "#C2825E"))
            ovale(-0.9, -32.2, 1.5, 1.3, rgba("#FF8E7E", 150))
            ovale(-2.0, -34.8, 0.32, 0.36, "#241A26")
            courbe(-2.8, -35.8, -2.0, -36.3, -1.1, -35.8, "#7E4A2A", 0.32)
            remplir(
                trace(
                    (-3.2, -32.6),
                    (-1.6, -33.2, -0.2, -31.8),
                    (-1.8, -32.0, -3.0, -31.6),
                ),
                "#8E5A32",
            )
            ovale(1.9, -33.6, 0.62, 0.9, "#E2A27E")
            remplir(
                trace(
                    (1.0, -36.8),
                    (3.8, -37.4, 3.5, -33.0),
                    (2.8, -32.0),
                    (2.6, -35.0, 1.0, -36.8),
                ),
                "#8E5A32",
            )
            remplir(
                trace(
                    (-5.0, -36.4),
                    (0, -37.6, 5.0, -36.0),
                    (4.6, -35.2, 0, -36.4),
                    (-4.4, -35.6),
                ),
                "#1E1A2A",
            )
            remplir(
                trace(
                    (-3.1, -36.6),
                    (-3.2, -40.0, 0.4, -40.2),
                    (3.8, -40.0, 3.4, -36.4),
                    (0, -37.4, -3.1, -36.6),
                ),
                "#2E2A42",
            )
            trait(
                trace((-3.1, -37.2), (0, -38.0, 3.5, -37.0), ferme=False),
                "#D8202E",
                0.6,
            )
            remplir(
                trace((2.4, -37.6), (4.6, -40.4, 5.4, -43.0), (6.0, -39.6, 3.4, -37.4)),
                "#FFFFFF",
            )
            # Bras tenant le cor
            for pts, main in (
                ([(3.6, -27.4), (2.6, -21.6), (-6.0, -25.4)], (-6.6, -26.6)),
                ([(-2.6, -27.2), (-5.6, -21.8), (-10.0, -22.8)], (-10.6, -23.6)),
            ):
                bras = lisser(pts, 8)
                ovale(*pts[0], 1.6, 1.6, "#2E5EC2")
                remplir(
                    ruban(bras, (1.6, 1.5, 1.2)),
                    degrade(pts[0][0], 0, pts[2][0], 0, "#2E5EC2", "#4E7EE2"),
                )
                remplir(ruban(bras[-3:], (1.3, 1.3)), "#FFFFFF")
                ovale(*main, 1.05, 0.95, peau)

    def notes():
        """Le son du cor s'envole."""
        for k in range(3):
            trait(
                trace(
                    (51.0 - 1.4 * k, 78.6 - 1.4 * k),
                    (52.6, 75.4 - 2.4 * k, 56.0 + 1.0 * k, 75.6 - 2.0 * k),
                    ferme=False,
                ),
                rgba("#FFFFFF", 200 - 45 * k),
                0.4,
            )

    def frise():
        """Papier découpé : montée à l'alpage en ombres noires."""
        creme, noir = "#FFFAEC", "#16121E"
        painter.fillRect(QRectF(0, 91.6, 100, 8.4), QColor(creme))
        painter.fillRect(QRectF(0, 91.2, 100, 0.7), QColor("#E2202E"))
        painter.fillRect(QRectF(0, 98.7, 100, 1.3), QColor(noir))
        for k in range(50 if detail else 25):
            pas = 2.0 if detail else 4.0
            remplir(
                trace((pas * k, 98.8), (pas * (k + 0.5), 98.1), (pas * (k + 1), 98.8)),
                noir,
            )

        def vache(x, e, sens=1):
            with repere(x, 98.4, e, 0, sens):
                remplir(
                    trace(
                        (-3.4, -3.6),
                        (-1.0, -4.0, 1.6, -3.8),
                        (2.2, -4.6),
                        (3.0, -4.9),
                        (4.4, -4.0),
                        (4.7, -3.3),
                        (4.0, -3.1),
                        (3.3, -3.3),
                        (2.7, -2.2),
                        (2.6, 0),
                        (2.0, 0),
                        (1.8, -1.6),
                        (-1.6, -1.5),
                        (-2.0, 0),
                        (-2.6, 0),
                        (-2.7, -1.6),
                        (-3.2, -2.2),
                        (-3.4, -3.6),
                    ),
                    noir,
                )
                courbe(-3.3, -3.4, -4.1, -2.4, -3.9, -1.0, noir, 0.2)
                for s in (-0.5, 0.5):
                    courbe(
                        3.0, -4.8, 3.0 + 1.1 * s, -5.0, 3.0 + 1.5 * s, -5.8, noir, 0.26
                    )
                ovale(2.9, -2.5, 0.44, 0.5, noir)
                ovale(-0.6, -3.0, 0.8, 0.34, creme)
                ovale(1.0, -2.6, 0.34, 0.22, creme)

        def arbre(x, e):
            with repere(x, 98.4, e):
                ligne(0, 0, 0, -5.6, noir, 0.3)
                for h, w in ((-1.4, 1.9), (-2.7, 1.5), (-3.9, 1.0), (-4.9, 0.6)):
                    for s in (-1, 1):
                        courbe(0, h, 0.6 * w * s, h - 0.1, w * s, h - 1.0, noir, 0.3)
                        ovale(w * s, h - 1.0, 0.3, 0.26, noir)

        def coeur(x, y, r):
            remplir(
                trace(
                    (x, y + r),
                    (x - 1.5 * r, y - 0.1 * r, x - 0.8 * r, y - 0.8 * r),
                    (x - 0.2 * r, y - 1.1 * r, x, y - 0.3 * r),
                    (x + 0.2 * r, y - 1.1 * r, x + 0.8 * r, y - 0.8 * r),
                    (x + 1.5 * r, y - 0.1 * r, x, y + r),
                ),
                "#E2202E",
            )

        for x in (6.0, 17.6, 29.2):
            vache(x, 0.92)
            vache(100 - x, 0.92, -1)
        for x in (11.8, 23.4, 35.2, 0.6):
            arbre(x, 0.98)
            arbre(100 - x, 0.98)
        with repere(50, 98.4, 1.0):  # chalet central
            remplir(
                trace(
                    (-6.2, -3.4),
                    (0, -6.4),
                    (6.2, -3.4),
                    (5.0, -3.4),
                    (5.0, 0),
                    (-5.0, 0),
                    (-5.0, -3.4),
                ),
                noir,
            )
            for px in (-3.6, -1.6, 0.8, 2.8):
                remplir(rect(px, -2.6, 0.9, 1.1), creme)
            remplir(rect(-0.5, -1.2, 1.0, 1.2), creme)
            coeur(0, -4.4, 0.6)
        for x in (41.4, 58.6):
            coeur(x, 95.6, 1.4)
            for s in (-1, 1):
                courbe(x, 98.4, x + 1.0 * s, 97.8, x + 2.4 * s, 95.0, noir, 0.24)
                ovale(x + 2.4 * s, 94.8, 0.4, 0.5, noir)

    def drapeau():
        """Drapeau carré, croix aux bras un sixième plus longs que larges."""
        c = 14.6
        with cadre_drapeau(c, c):
            painter.fillRect(QRectF(0, 0, c, c), QColor("#FF0000"))
            u = c / 32
            painter.fillRect(QRectF(13 * u, 6 * u, 6 * u, 20 * u), QColor("#FFFFFF"))
            painter.fillRect(QRectF(6 * u, 13 * u, 20 * u, 6 * u), QColor("#FFFFFF"))

    # 1.5 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        lointains()
        cervin()
        contreforts()
        lac()
        viaduc()
        rives()
        chalet(14.6, 65.4, 0.92)
        prairie()
        corniste(86.0, 88.4, 0.98)
        notes()
        saint_bernard(30.6, 88.0, 0.94)
        for x, y, r in (
            (5.4, 82.0, 2.6),
            (10.4, 86.0, 2.2),
            (58.4, 85.6, 2.3),
            (96.6, 84.4, 2.2),
        ):
            edelweiss(x, y, r)
        for x, y, r, a in (
            (13.8, 82.6, 0.9, 10),
            (2.2, 88.0, 0.86, -14),
            (62.8, 87.4, 0.86, 14),
            (54.4, 88.0, 0.8, -10),
            (74.6, 87.8, 0.8, 8),
        ):
            gentiane(x, y, r, a)
        assombrir_bords("#0E2E5E", 70)
        frise()
        drapeau()
    finally:
        painter.restore()
