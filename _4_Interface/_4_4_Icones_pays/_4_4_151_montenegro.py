################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.151 – Monténégro                                                         #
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


def draw_montenegro_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    Coucher de soleil du 22 juillet dans les bouches de Kotor : c'est la « fašinada ». Les
    barques de Perast, attachées en procession et garnies de branchages, vont jeter des
    pierres autour de Notre-Dame-du-Rocher, îlot artificiel que les marins bâtissent ainsi
    depuis le quinzième siècle. Derrière, l'île Saint-Georges et ses cyprès, et les remparts
    de Kotor qui escaladent la montagne. Au premier plan, un pélican frisé du lac Skadar. La
    frise évoque les mosaïques romaines de Risan.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (57, 27)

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

    def vers_soleil(x, y):
        """Direction unitaire du point vers le soleil."""
        dx, dy = SOLEIL[0] - x, SOLEIL[1] - y
        n = math.hypot(dx, dy) or 1
        return dx / n, dy / n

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

    def reflets(x, y1, y2, couleurs, alea, n=200, large=1.0):
        """Chemin de lumière sous le soleil."""
        lots = {}
        for _ in range(nombre(n)):
            p = alea.random()
            y = y1 + p * (y2 - y1)
            cx, l = x + alea.gauss(0, 1.3 + p * 4) * large, alea.uniform(
                0.3, 1 + p * 2.4
            )
            lot = lots.setdefault((alea.choice(couleurs), int(p * 3)), QPainterPath())
            lot.moveTo(cx - l, y)
            lot.lineTo(cx + l, y)
        for (c, k), lot in lots.items():
            trait(lot, rgba(c, 225 - 32 * k), 0.16 + 0.1 * k)

    def feuillu(x, y, rx, ry, fond, moyen, clair, alea, finesse=1.0):
        """Masse de feuillage en petites touches, éclairée du côté du soleil."""
        ux = vers_soleil(x, y)[0]
        ovale(x, y, rx, ry, fond)
        lots = [[], [], []]
        for _ in range(int(rx * ry * 3.2 * densite) + 6):
            a, d = alea.uniform(0, 2 * math.pi), math.sqrt(alea.random()) * 1.07
            dx, dy = d * math.cos(a), d * math.sin(a)
            v = dx * ux * 0.8 - dy * 0.75 + alea.uniform(-0.4, 0.4)
            t = finesse * alea.uniform(0.75, 1.3)
            lots[2 if v > 0.62 else 1 if v > -0.15 else 0].append(
                (QPointF(x + dx * rx, y + dy * ry), 0.62 * t, 0.42 * t)
            )
        for touches, couleur in zip(lots, (fond, moyen, clair)):
            painter.setBrush(QColor(couleur))
            for touche in touches:
                painter.drawEllipse(*touche)

    def volee(liste, couleur):
        """Oiseaux au loin, en simple trait d'ailes."""
        for x, y, e in liste:
            remplir(
                trace(
                    (x - 1.7 * e, y - 0.5 * e),
                    (x - 0.8 * e, y - 1.1 * e, x, y + 0.1 * e),
                    (x + 0.8 * e, y - 1.1 * e, x + 1.7 * e, y - 0.5 * e),
                    (x + 0.7 * e, y - 0.65 * e, x, y + 0.5 * e),
                    (x - 0.7 * e, y - 0.65 * e, x - 1.7 * e, y - 0.5 * e),
                ),
                couleur,
            )

    def passant(x, y, e, haut, bas, peau="#8A5A3E", coiffe=None, robe=False):
        """Petit personnage debout, vu de loin."""
        ovale(x + 0.5 * e, y, 1.0 * e, 0.22 * e, rgba("#1A1230", 90))
        if robe:
            remplir(
                trace(
                    (x - 0.5 * e, y - 2.3 * e),
                    (x + 0.5 * e, y - 2.3 * e),
                    (x + 0.85 * e, y),
                    (x - 0.85 * e, y),
                ),
                bas,
            )
        else:
            for s in (-1, 1):
                ligne(
                    x + s * 0.2 * e,
                    y - 1.6 * e,
                    x + s * 0.34 * e,
                    y - 0.15 * e,
                    bas,
                    0.42 * e,
                )
        remplir(
            trace(
                (x - 0.62 * e, y - 3.0 * e),
                (x, y - 3.5 * e, x + 0.62 * e, y - 3.0 * e),
                (x + 0.5 * e, y - 1.5 * e),
                (x - 0.5 * e, y - 1.5 * e),
            ),
            haut,
        )
        for s in (-1, 1):
            courbe(
                x + s * 0.55 * e,
                y - 2.95 * e,
                x + s * 0.95 * e,
                y - 2.3 * e,
                x + s * 0.62 * e,
                y - 1.7 * e,
                haut,
                0.28 * e,
            )
        ovale(x, y - 3.75 * e, 0.42 * e, 0.48 * e, peau)
        if coiffe:
            remplir(
                trace(
                    (x - 0.48 * e, y - 3.75 * e),
                    (
                        x - 0.5 * e,
                        y - 4.45 * e,
                        x + 0.5 * e,
                        y - 4.45 * e,
                        x + 0.48 * e,
                        y - 3.75 * e,
                    ),
                    (x, y - 4.0 * e, x - 0.48 * e, y - 3.75 * e),
                ),
                coiffe,
            )

    def rocher(x, y, rx, ry, clair, moyen, sombre, alea):
        """Bloc de pierre : arêtes irrégulières, facettes, fissures et grain."""
        n = 11
        pts = []
        for i in range(n):
            a = i * 2 * math.pi / n + alea.uniform(-0.16, 0.16)
            k = alea.uniform(0.86, 1.08)
            pts.append(
                (
                    x + rx * k * math.cos(a),
                    y
                    + ry * k * (math.sin(a) if math.sin(a) < 0 else 0.8 * math.sin(a)),
                )
            )
        bloc = trace(*pts)
        ux = vers_soleil(x, y)[0]
        remplir(
            bloc,
            degrade(
                x + ux * rx,
                y - ry,
                x - ux * rx * 0.6,
                y + ry * 0.8,
                moyen,
                mix(moyen, sombre, 0.55),
                sombre,
            ),
        )
        with decoupe(bloc):
            cx, cy = x + rx * 0.12 * ux, y - ry * 0.12
            for i in range(n):
                (xa, ya), (xb, yb) = pts[i], pts[(i + 1) % n]
                v = ((xa + xb) / 2 - x) / rx * ux - ((ya + yb) / 2 - y) / ry * 0.9
                if v > 0.35:
                    remplir(
                        trace(
                            (xa, ya),
                            (xb, yb),
                            (cx + (xb - cx) * 0.42, cy + (yb - cy) * 0.42),
                            (cx + (xa - cx) * 0.5, cy + (ya - cy) * 0.5),
                        ),
                        rgba(
                            clair, 130 + 90 * min(1, v - 0.35) + alea.uniform(-25, 25)
                        ),
                    )
                elif v < -0.4:
                    remplir(trace((xa, ya), (xb, yb), (cx, cy)), rgba(sombre, 80))
            for _ in range(nombre(rx * ry * 1.6)):
                ovale(
                    x + alea.uniform(-rx, rx),
                    y + alea.uniform(-ry, ry),
                    alea.uniform(0.06, 0.2),
                    alea.uniform(0.05, 0.13),
                    rgba(alea.choice((clair, sombre)), 120),
                )
            for _ in range(2):
                i = alea.randrange(n)
                trait(
                    trace(
                        *zigzag(
                            *pts[i],
                            x + alea.uniform(-0.4, 0.4) * rx,
                            y + alea.uniform(-0.2, 0.5) * ry,
                            5,
                            0.08 * rx,
                            alea
                        ),
                        ferme=False
                    ),
                    rgba(sombre, 190),
                    0.12,
                )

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

    # 1.2 -- Bouches de Kotor --------------------------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 56),
            degrade(0, 0, 0, 50, "#3A2E8E", "#8E4EA8", "#E2668E", "#FF9E6E", "#FFDC92"),
        )
        x, y = SOLEIL
        halo(x, y, 44, 34, "#FFE2A2", 210)
        rayons(x, y, 24, 88, "#FFF2CE", 44)
        halo(x, y, 14, 14, "#FFF6C2", 240)
        ovale(x, y, 6.2, 6.2, radial(x, y, 6.2, "#FFFFFF", "#FFF6BE", "#FFC85E"))
        for px, py, l, h, c in (
            (48, 7, 19, 1.2, "#FFB2A2"),
            (70, 14, 15, 1.0, "#FFD2AE"),
            (34, 20, 12, 0.9, "#FFC2A8"),
        ):
            remplir(
                trace(
                    (px - l, py),
                    (px - 0.4 * l, py - 1.6 * h, px + 0.3 * l, py - 1.1 * h),
                    (px + 0.8 * l, py - 0.9 * h, px + l, py),
                    (px + 0.2 * l, py + 0.7 * h, px - l, py),
                ),
                rgba(c, 190),
            )

    def montagnes():
        alea = random.Random(1979)
        montagne(
            [
                (24, 52),
                (32, 42),
                (40, 36.4),
                (47, 41.6),
                (54, 38.4),
                (61, 41.4),
                (68, 35.6),
                (76, 41),
                (86, 52),
            ],
            56,
            "#E296A2",
            "#A8629E",
            alea,
            None,
            0,
            0.8,
        )
        brume(44, 10, "#FFD2A2", 170)
        montagne(
            [
                (-6, 30),
                (4, 21.6),
                (12, 24.6),
                (20, 19.4),
                (27, 28.0),
                (33, 35.0),
                (39, 42.6),
                (46, 52.6),
            ],
            56,
            "#C27E92",
            "#6E4A8E",
            alea,
            None,
            0,
            1.0,
        )
        montagne(
            [
                (66, 52.6),
                (72, 42.0),
                (78, 31.4),
                (84, 22.6),
                (90, 17.4),
                (96, 21.0),
                (106, 14.0),
            ],
            56,
            "#D28E92",
            "#7E4E8E",
            alea,
            None,
            0,
            1.0,
        )
        for x1, x2, tons in (
            (-2, 43, ("#2E3E62", "#4E5E6E", "#A88E7E")),
            (69, 102, ("#2E3E62", "#4E5E6E", "#C29E82")),
        ):
            x = x1
            while x < x2:
                feuillu(x, 52.2, 2.4, 1.7, *tons, alea, 0.6)
                x += 2.3
        # Remparts illuminés de Kotor
        mur = [
            (80, 51.6),
            (76.4, 46.6),
            (82.6, 43.0),
            (79.4, 38.6),
            (86.4, 35.4),
            (84.4, 30.6),
            (90.4, 27.0),
        ]
        trait(trace(*mur, ferme=False), "#8E5A72", 1.3)
        trait(trace(*[(x, y - 0.4) for x, y in mur], ferme=False), "#FFE2A2", 0.62)
        for k in range(len(mur) - 1):
            (xa, ya), (xb, yb) = mur[k], mur[k + 1]
            for t in (0.0, 0.33, 0.66):
                px, py = xa + t * (xb - xa), ya + t * (yb - ya)
                remplir(rect(px - 0.42, py - 1.5, 0.84, 1.2), "#FFD28E")
                halo(px, py - 0.6, 1.3, 1.1, "#FFE28E", 130)
        remplir(
            trace(
                (88.4, 27.6),
                (88.4, 24.6),
                (89.4, 24.6),
                (89.4, 25.4),
                (91.4, 25.4),
                (91.4, 24.2),
                (92.6, 24.2),
                (92.6, 27.6),
            ),
            "#FFE2A8",
        )
        ligne(91.9, 24.2, 91.9, 21.0, "#5E3A6E", 0.24)
        remplir(trace((91.9, 21.0), (94.6, 21.5), (91.9, 22.6)), "#E22E3E")
        for k in range(11):  # Perast et ses palais
            px = 0.6 + 3.6 * k
            h = 2.2 + 0.9 * (k % 3)
            remplir(
                rect(px, 52.8 - h, 2.8, h),
                degrade(px, 0, px + 2.8, 0, "#FFF2D2", "#E2AE92"),
            )
            remplir(
                trace((px - 0.3, 52.9 - h), (px + 1.4, 51.7 - h), (px + 3.1, 52.9 - h)),
                "#D8583E",
            )
            for i in (0.5, 1.6):
                remplir(
                    rect(px + i, 53.4 - h, 0.6, 0.8), "#FFC85E" if k % 2 else "#6E4A7E"
                )
        remplir(rect(30.2, 43.6, 1.7, 9.2), degrade(30, 0, 32, 0, "#FFF2D2", "#C28E8E"))
        remplir(trace((29.9, 43.8), (31.05, 40.6), (32.2, 43.8)), "#D8583E")

    def mer():
        painter.fillRect(
            QRectF(0, 52.6, 100, 48),
            degrade(
                0, 52, 0, 94, "#FFC28E", "#D8768E", "#7E4E9E", "#3E3A8E", "#1E2466"
            ),
        )
        alea = random.Random(22)
        reflets(SOLEIL[0], 53.4, 88, ("#FFFFFF", "#FFF2B2", "#FFD28E"), alea, 70, 11)
        vagues(54, 92, ("#FFD2B2", "#4E3A8E", "#E29EB2", "#1E2A72"), alea, 120, -2, 102)

    def ile_saint_georges(x, y, e):
        with repere(x, y, e):
            remplir(
                trace((-13, 0.8), (-10, -1.8, 0, -1.6), (10, -1.8, 13, 0.8)), "#8E6272"
            )
            remplir(
                rect(-11, -2.8, 22, 2.2), degrade(-11, 0, 11, 0, "#FFE2B8", "#C28E8E")
            )
            for px, h in (
                (-9, 8),
                (-7.2, 10),
                (-5.2, 8.6),
                (-3.2, 11),
                (4.6, 9.4),
                (6.4, 11.4),
                (8.4, 9),
            ):
                remplir(
                    trace(
                        (px - 0.9, -2.6),
                        (px - 1.0, -0.6 * h, px, -h - 2),
                        (px + 1.0, -0.6 * h, px + 0.9, -2.6),
                    ),
                    degrade(px - 1, 0, px + 1, 0, "#4E6E6E", "#1E3A56"),
                )
            remplir(
                rect(-1.6, -7.0, 5.0, 5), degrade(-2, 0, 4, 0, "#FFF2D2", "#D8A89A")
            )
            remplir(trace((-2.0, -6.9), (0.9, -9.0), (3.8, -6.9)), "#C2583E")

    def notre_dame_du_rocher(x, y, e):
        """L'îlot, l'église à coupole bleue et la maison du gardien."""
        clair, pierre, ombre = "#FFFBE8", "#F2D2B2", "#B2868E"
        alea = random.Random(1452)
        with repere(x, y, e):
            for k in range(26):  # reflet et enrochement
                px = -21 + 1.75 * k
                rocher(
                    px,
                    0.9 + 0.3 * (k % 2),
                    1.7,
                    1.0,
                    "#FFE2C2",
                    "#B28E92",
                    "#6E527E",
                    alea,
                )
            remplir(
                rect(-20.6, -2.2, 43, 2.6), degrade(-20, 0, 22, 0, clair, pierre, ombre)
            )
            ligne(-20.6, -2.2, 22.4, -2.2, "#FFFFFF", 0.3)
            # Nef et abside
            remplir(rect(-15, -9.4, 13.4, 7.3), degrade(-15, 0, -1, 0, clair, pierre))
            remplir(
                trace((-15.8, -9.2), (-14.4, -12.0), (-2.4, -12.0), (-1.0, -9.2)),
                degrade(0, -12, 0, -9, "#FF8E5E", "#C24E3E"),
            )
            for px in (-13, -9.4, -4.6):
                remplir(
                    trace(
                        (px, -4.0),
                        (px, -6.6),
                        (px + 0.6, -7.4),
                        (px + 1.2, -6.6),
                        (px + 1.2, -4.0),
                    ),
                    "#6E4A72",
                )
            remplir(
                rect(-17.4, -11.6, 5.8, 9.5),
                degrade(-17.4, 0, -11.6, 0, clair, pierre, ombre),
            )
            remplir(rect(-17.8, -12.2, 6.6, 0.9), clair)
            dome = trace(
                (-17.4, -12.0),
                (-17.6, -17.4, -14.5, -17.6),
                (-11.4, -17.4, -11.6, -12.0),
            )
            remplir(dome, degrade(-17.4, 0, -11.4, 0, "#D2FFF2", "#5EC2C2", "#2E6E92"))
            for k in (-1.4, 0, 1.4):
                courbe(
                    -14.5,
                    -17.5,
                    -14.5 + 1.2 * k,
                    -15.6,
                    -14.5 + 1.4 * k,
                    -12.2,
                    rgba("#FFFFFF", 150),
                    0.2,
                )
            ligne(-14.5, -17.6, -14.5, -20.0, "#FFE28E", 0.3)
            ligne(-15.2, -19.2, -13.8, -19.2, "#FFE28E", 0.3)
            # Campanile rond
            remplir(
                rect(-2.4, -17.0, 4.2, 14.9),
                degrade(-2.4, 0, 1.8, 0, clair, pierre, ombre),
            )
            remplir(rect(-2.8, -17.4, 5.0, 0.8), clair)
            for px in (-1.9, -0.5, 0.9):
                remplir(
                    trace(
                        (px, -13.2),
                        (px, -15.4),
                        (px + 0.45, -16.0),
                        (px + 0.9, -15.4),
                        (px + 0.9, -13.2),
                    ),
                    "#6E4A72",
                )
            remplir(
                trace(
                    (-2.4, -17.2), (-2.4, -20.6, -0.3, -20.8), (1.8, -20.6, 1.8, -17.2)
                ),
                degrade(-2.4, 0, 1.8, 0, "#D2FFF2", "#5EC2C2", "#2E6E92"),
            )
            ligne(-0.3, -20.8, -0.3, -22.8, "#FFE28E", 0.26)
            # Maison du gardien
            for px, l, h in ((2.6, 7.6, 6.0), (10.6, 5.4, 4.6)):
                remplir(
                    rect(px, -2.1 - h, l, h),
                    degrade(px, 0, px + l, 0, clair, pierre, ombre),
                )
                remplir(
                    trace(
                        (px - 0.4, -1.9 - h),
                        (px + 0.9, -4.2 - h),
                        (px + l - 0.9, -4.2 - h),
                        (px + l + 0.4, -1.9 - h),
                    ),
                    degrade(0, -4 - h, 0, -2 - h, "#FF8E5E", "#C24E3E"),
                )
                for i in range(int(l / 2)):
                    remplir(rect(px + 0.8 + 2.0 * i, -0.6 - h, 1.0, 1.5), "#FFD27E")
            remplir(rect(19.4, -6.6, 1.6, 4.5), degrade(19.4, 0, 21, 0, clair, ombre))
            remplir(trace((19.0, -6.6), (20.2, -8.6), (21.4, -6.6)), "#2E9E7E")
            halo(20.2, -7.4, 2.2, 2.0, "#FFF2A2", 230)

    # 1.3 -- Fašinada ----------------------------------------------------------

    def branche_de_peuplier(x, y, e, angle, graine):
        alea = random.Random(graine)
        with repere(x, y, e, angle):
            ligne(0, 0, 0, -9, "#6E4A42", 0.42)
            for k in range(34):
                t = (k + 1) / 34
                s = 1 if k % 2 else -1
                px, py = s * (1.7 - 1.3 * t) * alea.uniform(0.1, 1.0), -1.0 - 8.4 * t
                with repere(
                    px, py, alea.uniform(0.8, 1.15), -90 + s * alea.uniform(25, 75)
                ):
                    remplir(
                        trace((0, 0), (0.9, -0.85, 2.1, 0), (0.9, 0.85, 0, 0)),
                        ("#1E6E4E", "#4EA85A", "#A8DE72")[k % 3],
                    )

    def petite_barque(x, y, e, c, graine):
        with repere(x, y, e):
            remplir(
                trace((-8.6, -3.0), (0, -0.6, 8.6, -3.0), (7.2, 1.2), (-7.2, 1.2)),
                degrade(
                    -8, 0, 8, 0, mix(c, "#FFFFFF", 0.3), c, mix(c, "#1E1E5E", 0.45)
                ),
            )
            for px in (-3.0, 2.4):
                passant(
                    px, -0.6, 1.36, "#FFFFFF", "#2E2E5E", "#D8A07A", "#1E1A2E", False
                )
                ligne(px + 0.8, -3.4, px + 3.4, 2.2, "#F2CE9E", 0.26)
            branche_de_peuplier(-6.6, -1.8, 0.72, -8, graine)
            branche_de_peuplier(6.6, -1.8, 0.66, 10, graine + 1)
            courbe(-9, 1.7, 0, 0.8, 9, 1.7, "#FFE2C2", 0.4)

    def marin(x, y, e, pose):
        """Costume monténégrin : gilet rouge brodé d'or, ceinture de soie, calotte."""
        peau, clair, sombre = "#E2A67E", "#FFD8AE", "#A8625E"

        def bras(pts, larg=(1.9, 1.7, 1.4, 1.0)):
            m = ruban(lisser(pts, 8), larg)
            m.addEllipse(QPointF(*pts[0]), larg[0], larg[0])
            m.setFillRule(Qt.FillRule.WindingFill)
            remplir(
                m,
                degrade(
                    min(p[0] for p in pts) - 1,
                    0,
                    max(p[0] for p in pts) + 1,
                    0,
                    "#FFFFFF",
                    "#FFF2EA",
                    "#D2B8D2",
                ),
            )
            ovale(*pts[-1], 1.1, 1.1, peau)

        with repere(x, y, e):
            culotte = trace(
                (-4.0, -12), (-6.0, -6, -5.0, 1), (5.0, 1), (6.0, -6, 4.0, -12)
            )
            remplir(culotte, degrade(-5, 0, 5, 0, "#4E72C2", "#2E4E9E", "#1E2A6E"))
            ligne(0, -9, 0, 1, "#1E2A6E", 0.3)
            buste = trace(
                (-4.6, -22.6),
                (-5.4, -17, -4.4, -11.4),
                (0, -10.4, 4.4, -11.4),
                (5.4, -17, 4.6, -22.6),
                (0, -25.0, -4.6, -22.6),
            )
            remplir(buste, "#FFFFFF")
            for s in (-1, 1):
                pan = trace(
                    (1.0 * s, -23.6),
                    (2.2 * s, -17, 1.7 * s, -11.2),
                    (4.5 * s, -11.4),
                    (5.4 * s, -17, 4.7 * s, -22.6),
                )
                remplir(pan, degrade(-5, 0, 5, 0, "#FF5E5E", "#C2182E", "#7E0E32"))
                trait(
                    trace(
                        (1.0 * s, -23.4), (2.2 * s, -17, 1.8 * s, -11.6), ferme=False
                    ),
                    "#FFD25E",
                    0.5,
                )
                for k in range(3):
                    courbe(
                        2.6 * s,
                        -21.0 + 3.0 * k,
                        4.2 * s,
                        -20.4 + 3.0 * k,
                        3.4 * s,
                        -18.8 + 3.0 * k,
                        "#FFD25E",
                        0.3,
                    )
            for k in range(4):
                courbe(
                    -4.7,
                    -13.2 + 0.8 * k,
                    0,
                    -12.2 + 0.8 * k,
                    4.7,
                    -13.2 + 0.8 * k,
                    ("#FFC82E", "#2E9E62", "#E22E4E", "#5E4EC2")[k],
                    0.86,
                )
            if pose == "pierre":
                bras([(-4.2, -21.6), (-7.8, -25.6), (-6.0, -30.6), (-2.6, -34.4)])
                bras([(4.2, -21.6), (7.8, -25.6), (6.2, -30.6), (2.8, -34.4)])
                rocher(
                    0,
                    -37.0,
                    5.2,
                    3.4,
                    "#FFF2E2",
                    "#C2A2A2",
                    "#7E5E86",
                    random.Random(int(x)),
                )
            else:
                ligne(9.6, -21.4, -8.4, 1.2, "#8E5A3E", 0.95)
                ligne(9.3, -21.4, -8.7, 1.2, "#F2C28E", 0.3)
                bras([(4.2, -21.6), (8.8, -20.4), (9.6, -17.6), (6.4, -17.0)])
                bras([(-4.2, -21.6), (-6.8, -17.6), (-4.0, -12.8), (-0.6, -9.0)])
            remplir(rect(-1.4, -26.2, 2.8, 2.8), sombre)
            ovale(0, -28.6, 3.0, 3.5, degrade(-3, 0, 3, 0, clair, peau, sombre))
            for px in (-1.4, 0.8):
                ovale(px, -28.8, 0.36, 0.44, "#2A1A2E")
                courbe(px - 0.7, -30.0, px, -30.5, px + 0.7, -29.9, "#3E2430", 0.32)
            remplir(
                trace(
                    (-2.3, -26.6),
                    (-1.2, -27.8, -0.3, -27.0),
                    (0.6, -27.8, 1.8, -26.6),
                    (0.6, -26.2, -0.3, -26.6),
                    (-1.2, -26.2, -2.3, -26.6),
                ),
                "#3E2430",
            )
            remplir(
                trace(
                    (-3.1, -30.0),
                    (-3.0, -33.0),
                    (3.0, -33.0),
                    (3.1, -30.0),
                    (0, -30.9, -3.1, -30.0),
                ),
                "#1E1622",
            )
            remplir(
                trace((-3.0, -32.8), (0, -34.6, 3.0, -32.8), (0, -32.2, -3.0, -32.8)),
                "#D8202E",
            )
            for k in range(3):
                courbe(
                    0.8 + 0.3 * k,
                    -32.9,
                    1.8,
                    -33.6 + 0.2 * k,
                    2.6 - 0.2 * k,
                    -32.8,
                    "#FFD25E",
                    0.2,
                )

    def grande_barque(x, y, e):
        bois, clair, nuit = "#B2683E", "#FFC28A", "#5E2E42"
        with repere(x, y, e):
            ovale(0, 4.0, 31, 2.4, rgba("#120E42", 190))
            remplir(
                trace(
                    (-27.6, -11.4),
                    (-12, -6.6, 2, -6.4),
                    (16, -6.6, 27.6, -10.4),
                    (14, -9.4, 0, -9.4),
                    (-14, -9.6, -27.6, -11.4),
                ),
                "#5E2E3E",
            )
            for k in range(4):
                branche_de_peuplier(
                    -23.6 + 1.9 * k, -8.6, 1.34 - 0.08 * k, -26 + 13 * k, 40 + k
                )
            for k in range(3):
                branche_de_peuplier(20.6 + 2.0 * k, -8.4, 1.16, -6 + 14 * k, 50 + k)
            marin(12.6, -7.0, 0.94, "rame")
            marin(-4.0, -6.0, 1.0, "pierre")
            alea = random.Random(9)
            for px, py, r in (
                (-13.6, -8.0, 3.4),
                (-9.0, -7.0, 3.0),
                (3.4, -7.4, 3.2),
                (6.4, -6.4, 2.6),
                (-12.0, -10.8, 2.6),
            ):
                rocher(px, py, r, 0.76 * r, "#FFF2E2", "#C2A2A2", "#7E5E86", alea)
            coque = trace(
                (-28.6, -12.6),
                (-12, -7.0, 2, -6.6),
                (16, -6.8, 28.0, -11.2),
                (27.0, -3.0, 22.6, 3.4),
                (0, 5.8, -21.0, 3.4),
                (-26.6, -4.0, -28.6, -12.6),
            )
            remplir(coque, degrade(-28, 0, 28, 0, clair, bois, "#8E4A3E", nuit))
            with decoupe(coque):
                for k in range(3):
                    courbe(
                        -29,
                        -9.2 + 3.4 * k,
                        0,
                        -3.0 + 2.8 * k,
                        29,
                        -8.0 + 3.2 * k,
                        rgba(nuit, 190),
                        0.34,
                    )
                    courbe(
                        -29,
                        -8.8 + 3.4 * k,
                        0,
                        -2.6 + 2.8 * k,
                        29,
                        -7.6 + 3.2 * k,
                        rgba("#FFE2B2", 130),
                        0.2,
                    )
                courbe(-29, -12.0, 0, -5.4, 29, -10.6, "#FFFFFF", 1.5)
                courbe(-29, -10.9, 0, -4.3, 29, -9.5, "#2E6EB2", 0.8)
            trait(
                trace(
                    (-28.6, -12.6),
                    (-12, -7.0, 2, -6.6),
                    (16, -6.8, 28.0, -11.2),
                    ferme=False,
                ),
                nuit,
                0.62,
            )
            ligne(6.0, -7.4, -5.6, 7.2, "#8E5A3E", 0.92)  # rame passée par-dessus bord
            ligne(5.7, -7.4, -5.9, 7.2, "#F2C28E", 0.3)
            for k in range(5):
                courbe(
                    -26 + 10.4 * k,
                    4.6,
                    -21 + 10.4 * k,
                    2.8,
                    -15 + 10.4 * k,
                    4.6,
                    "#FFE2CE",
                    0.6,
                )

    # 1.4 -- Pélican frisé -----------------------------------------------------

    def pelican(x, y, e):
        blanc, perle, ombre, nuit = "#FFFDF6", "#E2DCEA", "#9E92C2", "#4E4678"
        alea = random.Random(1983)
        with repere(x, y, e):
            for px, f in ((-3.4, 0.3), (1.8, 0.0)):
                remplir(
                    trace(
                        (px - 0.9, -8), (px - 0.6, -1), (px + 0.8, -1), (px + 1.1, -8)
                    ),
                    mix("#5E5672", "#2A2042", f),
                )
                remplir(
                    trace(
                        (px - 0.8, -1.4),
                        (px + 5.0, 0.2),
                        (px + 3.4, 1.4),
                        (px + 0.4, 1.0),
                        (px - 1.6, 1.2),
                        (px - 0.9, -0.4),
                    ),
                    mix("#6E6682", "#2A2042", f),
                )
            corps = trace(
                (-17, -5.0),
                (-13.4, -14.4, -4.6, -19.6),
                (1.4, -22.6, 1.6, -27.6),
                (0.2, -34.0, 2.6, -37.8),
                (4.6, -41.4, 8.8, -41.0),
                (12.4, -40.4, 12.6, -37.4),
                (12.0, -34.6, 9.8, -33.8),
                (7.6, -31.6, 8.6, -26.6),
                (10.4, -19.6, 7.8, -12.8),
                (5.2, -5.8, -1.4, -5.4),
                (-8.4, -4.4, -17, -5.0),
            )
            remplir(corps, degrade(-14, -4, 10, -28, ombre, perle, blanc, "#FFF2DC"))
            with decoupe(corps):
                for _ in range(nombre(80)):
                    px, py = alea.uniform(-2, 11), alea.uniform(-39, -8)
                    courbe(
                        px,
                        py,
                        px + 0.3,
                        py + 1.1,
                        px - 0.1,
                        py + 2.2,
                        rgba(alea.choice((ombre, "#FFFFFF", perle)), 120),
                        0.24,
                    )
            # Aile repliée, longues rémiges
            for k in range(8):
                t = k / 7
                remplir(
                    trace(
                        (-3.0 + 2.4 * t, -17.6 + 8.0 * t),
                        (
                            -11.4 + 3.0 * t,
                            -15.0 + 7.4 * t,
                            -17.8 + 2.0 * t,
                            -4.4 + 1.0 * t,
                        ),
                        (
                            -9.4 + 3.0 * t,
                            -7.4 + 3.4 * t,
                            -1.0 + 1.6 * t,
                            -11.0 + 4.4 * t,
                        ),
                    ),
                    degrade(-17, 0, 0, 0, nuit if k < 2 else ombre, perle, blanc),
                )
            aile = trace(
                (1.6, -20.0),
                (-6.6, -19.6, -11.6, -11.8),
                (-7.4, -9.6, -2.0, -8.6),
                (4.8, -8.6, 5.2, -13.6),
                (5.0, -18.6, 1.6, -20.0),
            )
            remplir(aile, degrade(-11, -9, 5, -18, perle, blanc))
            with decoupe(aile):
                for j in range(4):
                    for i in range(7):
                        px, py = -10 + 2.4 * i + 1.2 * (j % 2), -17.6 + 2.4 * j
                        courbe(
                            px,
                            py,
                            px + 0.6,
                            py + 1.9,
                            px + 2.2,
                            py + 1.0,
                            rgba(ombre, 200),
                            0.34,
                        )
            # Huppe frisée
            for k in range(11):
                a = math.radians(-198 + 13 * k)
                px, py = 6.0 + 4.6 * math.cos(a), -37.2 + 3.9 * math.sin(a)
                courbe(
                    px,
                    py,
                    px + 2.8 * math.cos(a) - 0.6,
                    py + 2.4 * math.sin(a),
                    px + 2.6 * math.cos(a) - 1.8,
                    py + 2.4 * math.sin(a) + 1.8,
                    blanc if k % 3 else perle,
                    0.72,
                )
            # Bec et poche orangée
            poche = trace(
                (9.6, -34.4),
                (11.6, -27.4, 17.0, -24.6),
                (21.6, -22.4, 26.0, -21.4),
                (18.6, -29.6, 12.2, -36.8),
            )
            remplir(poche, degrade(10, -30, 22, -24, "#FFB23E", "#FF6E2E", "#D83E2E"))
            for k in range(3):
                courbe(
                    11.4 + 1.0 * k,
                    -33.4 + 1.0 * k,
                    15.0 + 1.0 * k,
                    -27.6 + 0.8 * k,
                    22.4 + 0.6 * k,
                    -22.6,
                    rgba("#A82E2E", 130),
                    0.24,
                )
            bec = trace(
                (11.6, -39.0),
                (18.6, -32.6, 26.4, -23.0),
                (27.6, -21.2, 26.6, -19.4),
                (25.8, -20.0, 25.6, -21.4),
                (18.6, -29.4, 11.4, -36.0),
            )
            remplir(bec, degrade(11, -36, 18, -30, "#FFF2CE", "#B2AEC2", "#6E6A8E"))
            courbe(11.4, -36.0, 18.6, -29.4, 25.6, -21.4, "#4E4678", 0.26)
            remplir(
                trace(
                    (7.6, -39.0),
                    (10.4, -40.0, 12.4, -38.6),
                    (12.4, -36.8, 10.4, -36.0),
                    (8.0, -36.4, 7.6, -39.0),
                ),
                "#FFD8A2",
            )
            ovale(9.8, -38.0, 1.05, 1.05, "#FFF6C2")
            ovale(9.9, -38.0, 0.62, 0.66, "#1A1230")
            ovale(9.7, -38.3, 0.22, 0.22, "#FFFFFF")

    def rivage():
        alea = random.Random(33)
        for px, py, rx, ry in (
            (8, 95, 14, 6),
            (24, 96, 13, 5.6),
            (-1, 88, 7, 7),
            (15, 92.4, 10, 4.6),
        ):
            rocher(px, py, rx, ry, "#FFD8B8", "#A87E92", "#4E3A72", alea)
        for x in (2, 12, 24, 33):
            courbe(x - 5, 92.6, x, 91.0, x + 6, 92.8, "#FFE2D2", 0.6)

    def frise():
        """Losanges de tesselles, à la romaine."""
        painter.fillRect(QRectF(0, 93.2, 100, 6.8), QColor("#F6E8CE"))
        pas = 0.72 if detail else 1.44
        n, m = int(100 / pas) + 1, int(6.8 / pas) + 1
        for i in range(n):
            for j in range(m):
                x, y = i * pas, 93.2 + j * pas
                v, u = abs(y + pas / 2 - 96.6), (i % 12) - 5.5
                d = abs(u) * 0.72 * (2 if not detail else 1) + v
                paire = (i // 12) % 2
                if v > 2.75:
                    c = "#2A1E32"
                elif d < 1.0:
                    c = "#FFC85E"
                elif d < 1.8:
                    c = ("#C24E3E", "#2E5E8E")[paire]
                elif d < 2.6:
                    c = ("#FFB27E", "#9ED2E2")[paire]
                elif 3.3 < d < 4.1:
                    c = "#2A1E32"
                else:
                    c = "#F2DDBC" if (i + j) % 2 else "#E6CDA8"
                painter.fillRect(
                    QRectF(x + 0.05, y + 0.05, pas - 0.1, pas - 0.1), QColor(c)
                )

    def drapeau():
        """Aigle bicéphale d'or, lion passant sur l'écu."""
        l, h = 25.0, 12.5
        rouge, or_ = "#E40000", "#FFC000"
        with cadre_drapeau(l, h):
            painter.fillRect(QRectF(0, 0, l, h), QColor(or_))
            painter.fillRect(
                QRectF(0.05 * h, 0.05 * h, l - 0.1 * h, 0.9 * h), QColor(rouge)
            )
            with repere(l / 2, 0.5 * h, 1):
                for s in (-1, 1):
                    aile = trace(
                        (0.6 * s, -1.4),
                        (1.6 * s, -1.6, 2.0 * s, -3.2),
                        (2.4 * s, -1.9),
                        (2.75 * s, -2.8),
                        (2.9 * s, -1.2),
                        (3.4 * s, -1.9),
                        (3.3 * s, -0.4),
                        (3.65 * s, -0.8),
                        (3.3 * s, 0.7),
                        (2.5 * s, 1.4, 0.8 * s, 1.2),
                    )
                    remplir(aile, or_)
                    for k in range(3):
                        ligne(
                            (1.7 + 0.5 * k) * s,
                            -1.3 + 0.35 * k,
                            (1.3 + 0.36 * k) * s,
                            0.6,
                            rouge,
                            0.12,
                        )
                    remplir(
                        ruban(
                            lisser(
                                [
                                    (0.2 * s, -0.6),
                                    (0.7 * s, -1.9),
                                    (0.5 * s, -2.7),
                                    (1.1 * s, -2.9),
                                ],
                                6,
                            ),
                            (0.42, 0.36, 0.34, 0.2),
                        ),
                        or_,
                    )
                    remplir(
                        trace((0.95 * s, -3.15), (1.75 * s, -2.75), (0.95 * s, -2.6)),
                        or_,
                    )
                    remplir(
                        trace(
                            (0.5 * s, 1.0),
                            (1.3 * s, 2.5),
                            (1.7 * s, 2.3),
                            (1.0 * s, 0.9),
                        ),
                        or_,
                    )
                ligne(-1.5, 2.4, -3.0, 1.2, or_, 0.2)
                ligne(-1.5, 2.4, -1.0, 2.9, or_, 0.2)
                ovale(-3.1, 1.1, 0.24, 0.24, or_)
                ovale(1.9, 2.4, 0.42, 0.42, "#2E6EC2")
                ligne(1.5, 2.3, 2.3, 2.3, or_, 0.13)
                remplir(
                    trace(
                        (-0.6, 1.4),
                        (-1.0, 3.3),
                        (-0.4, 3.0),
                        (0, 3.7),
                        (0.4, 3.0),
                        (1.0, 3.3),
                        (0.6, 1.4),
                    ),
                    or_,
                )
                remplir(
                    trace(
                        (-0.8, -3.3),
                        (-0.95, -4.1),
                        (-0.4, -3.8),
                        (0, -4.4),
                        (0.4, -3.8),
                        (0.95, -4.1),
                        (0.8, -3.3),
                    ),
                    or_,
                )
                ecu = trace(
                    (-1.25, -0.9),
                    (1.25, -0.9),
                    (1.2, 1.0, 0, 1.8),
                    (-1.2, 1.0, -1.25, -0.9),
                )
                remplir(ecu, "#2E6EC2")
                with decoupe(ecu):
                    remplir(rect(-1.4, 0.7, 2.8, 1.4), "#3E9E3E")
                trait(ecu, or_, 0.14)
                remplir(
                    trace(
                        (-0.8, -0.1),
                        (-0.2, -0.4, 0.7, -0.1),
                        (0.8, 0.6),
                        (0.5, 0.6),
                        (0.4, 0.2),
                        (-0.4, 0.2),
                        (-0.5, 0.6),
                        (-0.8, 0.6),
                    ),
                    or_,
                )
                ovale(-0.75, -0.2, 0.26, 0.26, or_)

    # 1.5 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        montagnes()
        mer()
        ile_saint_georges(68.6, 54.0, 0.56)
        notre_dame_du_rocher(51.6, 58.0, 0.72)
        for _k, (_x, _y, _e, _c) in enumerate(
            (
                (72.6, 58.8, 0.44, "#2E6EB2"),
                (81.4, 61.0, 0.52, "#E2583E"),
                (91.0, 64.2, 0.62, "#2E9E7E"),
            )
        ):
            petite_barque(_x, _y, _e, _c, 10 * _k)
        courbe(75.8, 58.6, 77, 59.8, 77.2, 60.2, "#FFE2B2", 0.24)
        courbe(85.6, 60.8, 86.4, 62.6, 86.0, 63.0, "#FFE2B2", 0.28)
        courbe(96.6, 63.0, 101, 69, 93.4, 74.6, "#FFE2B2", 0.34)
        volee([(44, 18, 0.9), (39.6, 21, 0.7), (48.4, 21.4, 0.6)], "#4E2A62")
        grande_barque(67.0, 85.6, 1.0)
        rivage()
        pelican(18.6, 90.4, 1.02)
        assombrir_bords("#160E46", 110)
        frise()
        drapeau()
    finally:
        painter.restore()
