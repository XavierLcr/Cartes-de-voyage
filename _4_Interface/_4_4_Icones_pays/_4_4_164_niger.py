################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.164 – Niger                                                              #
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


def draw_niger_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    La nuit tombe sur Agadez : le minaret de terre hérissé de poutres veille
    sur la vieille ville pendant qu'un méhariste touareg au chèche indigo mène
    son dromadaire. Une caravane de sel traverse les dunes du Ténéré, au pied
    de l'Aïr ; à droite des girafes d'Afrique de l'Ouest et, au premier plan,
    une croix d'Agadez en argent.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (63.0, 38.0)
    SOL = 52.0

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

    def croissant(x, y, r, dx, dy, r2, couleur):
        """Disque de rayon r, échancré par un disque de rayon r2 décalé de (dx, dy)."""
        with repere(x, y, r / 100):  # grande échelle : contours nets
            plein, creux = QPainterPath(), QPainterPath()
            plein.addEllipse(QPointF(0, 0), 100, 100)
            creux.addEllipse(
                QPointF(dx * 100 / r, dy * 100 / r), r2 * 100 / r, r2 * 100 / r
            )
            remplir(plein.subtracted(creux), couleur)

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

    def brume(y, h, couleur, alpha):
        """Voile horizontal, plus dense en bas."""
        painter.fillRect(
            QRectF(-1, y, 102, h),
            degrade(0, y, 0, y + h, rgba(couleur, 0), rgba(couleur, alpha)),
        )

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

    def pelage(points, ecart, l, dx, dy, couleurs, epaisseur, graine, n):
        """Poils courts plantés autour d'une ligne, couchés dans une direction."""
        if not detail:
            return
        alea = random.Random(graine)
        axe = lisser(points, 10)
        lots = [QPainterPath() for _ in couleurs]
        for _ in range(nombre(n)):
            x, y = alea.choice(axe)
            x += alea.uniform(-ecart, ecart)
            y += alea.uniform(-ecart, ecart) * 0.7
            k = alea.uniform(0.6, 1.2) * l
            lot = alea.choice(lots)
            lot.moveTo(x, y)
            lot.quadTo(x + dx * k * 0.6 + 0.1, y + dy * k * 0.4, x + dx * k, y + dy * k)
        for lot, c in zip(lots, couleurs):
            trait(lot, c, epaisseur)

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

    # 1.2 -- Ciel du Sahel -----------------------------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, SOL + 6),
            degrade(
                0,
                0,
                0,
                SOL,
                "#1B1650",
                "#4A2572",
                "#A03A74",
                "#E8604E",
                "#FF9A4A",
                "#FFD27A",
            ),
        )
        alea = random.Random(17)
        etoiles(210, 22, alea)
        sx, sy = SOLEIL
        halo(sx, sy, 52, 32, "#FFB45A", 200)
        rayons(sx, sy, 24, 95, "#FFE6B0", 17)
        halo(sx, sy, 18, 18, "#FFF1C0", 220)
        ovale(
            sx,
            sy,
            8.2,
            8.2,
            degrade(0, sy - 8, 0, sy + 8, "#FFFBE0", "#FFE79A", "#FFB45A"),
        )
        for x, y, l, c in (
            (84, 13, 15, "#FF8A6A"),
            (34, 24, 12, "#FF8A6A"),
            (80, 29, 13, "#FFB074"),
            (50, 18.6, 10, "#E86A78"),
        ):
            remplir(
                trace(
                    (x - l, y),
                    (x - l * 0.3, y - 1.5, x + l * 0.4, y - 0.9, x + l, y + 0.1),
                    (x + l * 0.3, y + 0.8, x - l * 0.5, y + 0.8, x - l, y),
                ),
                degrade(x - l, 0, x + l, 0, rgba(c, 0), rgba(c, 220), rgba(c, 0)),
            )
        # Croissant de lune
        halo(88.4, 7.8, 7, 7, "#FFF3CC", 110)
        croissant(89, 7.4, 2.6, 1.2, -0.7, 2.3, "#FFF6D6")

    def air():
        """Massif de l'Aïr et dunes du Ténéré."""
        alea = random.Random(5)
        montagne(
            [(20, 50), (28, 43), (34, 45), (42, 39.6), (49, 44), (55, 43), (66, 50)],
            SOL + 5,
            "#D9705A",
            "#7A3464",
            alea,
            None,
            0,
            0.9,
        )
        montagne(
            [(62, 50), (72, 42.4), (77, 44), (86, 35.6), (93, 40), (106, 36)],
            SOL + 5,
            "#C9604E",
            "#6A2C5E",
            alea,
            None,
            0,
            1.0,
        )
        brume(40, 13, "#FFB06A", 150)
        for crete, ar, c1, c2 in (
            (
                [
                    (-2, 55),
                    (12, 52),
                    (28, 54.6),
                    (44, 50.4),
                    (60, 54),
                    (80, 50.6),
                    (102, 53),
                ],
                [(44, 50.4), (47, 53), (44, 57), (50, 62)],
                ("#FFB866", "#F08A44"),
                "#B5483E",
            ),
            (
                [
                    (-2, 60),
                    (18, 56),
                    (36, 59.6),
                    (58, 57),
                    (74, 60),
                    (90, 55.6),
                    (102, 58),
                ],
                [(90, 55.6), (86, 59), (90, 63), (84, 70)],
                ("#FFA655", "#DE6E36"),
                "#8E3440",
            ),
        ):
            pts = lisser(crete, 9)
            contour = trace(*pts, (102, 80), (-2, 80))
            remplir(contour, degrade(0, 50, 0, 76, *c1))
            with decoupe(contour):
                a = lisser(ar, 9)
                remplir(
                    trace(
                        *a,
                        (a[-1][0] + 24, 80),
                        (a[0][0] + 26, a[0][1] + 6),
                        (a[0][0] + 12, a[0][1] + 0.5)
                    ),
                    degrade(a[0][0], 0, a[0][0] + 26, 0, rgba(c2, 235), rgba(c2, 0)),
                )
                rides = QPainterPath()
                for _ in range(nombre(200)):
                    x, y = alea.uniform(-2, 100), alea.uniform(crete[1][1], 78)
                    rides.moveTo(x, y)
                    rides.cubicTo(x + 2, y - 0.5, x + 3, y + 0.5, x + 6, y - 0.1)
                trait(rides, rgba("#A8402E", 65), 0.13)
            trait(trace(*pts, ferme=False), rgba("#FFE9B4", 190), 0.2)

    def dromadaire(x, y, e, robe, ombre, sens=1, bat=None, marche=0.0):
        """Dromadaire vu de profil, tourné vers la droite."""
        with repere(x, y, e, 0, sens):
            for dx, a, c in (
                (-5.0, 0.9, ombre),
                (3.6, 1.2, ombre),
                (-6.0, -1.2, robe),
                (4.4, -1.1, robe),
            ):
                a = a * (1 + marche)
                jambe = lisser(
                    [
                        (dx, -8.6),
                        (dx + a * 0.25 - 0.3, -5.0),
                        (dx + a * 0.8, -2.6),
                        (dx + a, -0.3),
                    ],
                    6,
                )
                remplir(ruban(jambe, (1.25, 0.72, 0.42, 0.4)), c)
                ovale(dx + a + 0.25, -0.22, 0.85, 0.34, c)
            corps = trace(
                (-7.4, -9.4),
                (-7.4, -12.4, -5.0, -13.0, -3.4, -14.0),
                (-2.0, -16.0, -0.8, -17.4, 0.4, -17.4),
                (1.8, -17.2, 2.8, -14.8, 4.0, -13.6),
                (5.6, -12.8, 6.8, -12.0, 7.8, -11.0),
                (9.2, -10.2, 10.4, -12.4, 10.8, -14.6),
                (11.2, -16.8, 11.0, -18.6, 11.8, -20.0),
                (12.6, -21.4, 14.4, -21.4, 15.6, -20.6),
                (17.0, -20.2, 17.6, -19.4, 17.4, -18.6),
                (16.6, -17.8, 15.0, -18.2, 13.9, -17.8),
                (13.4, -15, 13.0, -11.4, 10.8, -8.8),
                (9.0, -6.8, 6.8, -6.6, 5.2, -6.8),
                (1.4, -6.0, -3.6, -6.4, -6.0, -7.2),
                (-7.2, -7.8, -7.4, -8.4, -7.4, -9.4),
            )
            remplir(
                corps, degrade(-6, -8, 8, -18, ombre, robe, mix(robe, "#FFF0D0", 0.5))
            )
            with decoupe(corps):
                pelage(
                    [(-5, -12), (0, -15.4), (4, -12.6)],
                    1.8,
                    0.9,
                    -0.3,
                    1,
                    (mix(robe, "#FFF6E0", 0.5), ombre),
                    0.09,
                    2,
                    130,
                )
                pelage(
                    [(8.6, -9), (11, -12.6), (12, -17)],
                    0.8,
                    0.9,
                    -0.2,
                    1,
                    (mix(robe, "#FFF6E0", 0.5), ombre),
                    0.09,
                    3,
                    70,
                )
                halo(-1, -7.4, 8, 2.4, ombre, 170)
            courbe(-7.3, -10.6, -8.6, -8.4, -8.0, -5.8, ombre, 0.36)
            ovale(-8.0, -5.6, 0.34, 0.7, "#3A2028")
            remplir(
                trace(
                    (12.4, -20.9),
                    (11.8, -22.2, 12.6, -22.8),
                    (13.4, -22.0, 13.2, -21.0),
                ),
                robe,
            )
            ovale(14.4, -20.0, 0.28, 0.26, "#1A1018")
            courbe(13.8, -20.5, 14.4, -20.8, 15.0, -20.3, "#3A2028", 0.16)
            courbe(17.2, -18.9, 16.4, -19.0, 15.6, -18.7, "#5A3430", 0.14)
            ovale(17.0, -19.7, 0.18, 0.12, "#3A2028")
            if bat:
                bat()

    def caravane():
        for i in range(7):
            x, y = 47 + i * 6.4, 60.0 + 0.5 * math.sin(i * 1.3) - 0.1 * i
            e = 0.22

            def charge():
                remplir(
                    trace((-4.6, -9), (-3, -16.4), (4, -16.4), (5.4, -9)),
                    ("#F7E4C2", "#E8B06A")[i % 2],
                )
                ligne(-4, -12.6, 4.8, -12.6, "#8E3440", 0.7)

            ovale(x - 1.4, y + 0.1, 2.4, 0.24, rgba("#5A1E40", 130))
            dromadaire(x, y, e, "#7A4038", "#4A2434", 1, charge)
            ligne(x + 3.4, y - 3.6, x + 5.0, y - 2.6, "#4A2434", 0.07)
        passant(93.4, 59.8, 0.62, "#2A2A6E", "#2A2A6E", "#5A3426", "#2F3A9E", True)

    # 1.3 -- Agadez ------------------------------------------------------------

    def boue(contour, zone, c, graine, n):
        """Enduit de banco : dégradé, traînées de pluie et empreintes de mains."""
        remplir(contour, degrade(zone[0], 0, zone[2], 0, *c))
        if not detail:
            return
        alea = random.Random(graine)
        with decoupe(contour):
            clairs, sombres = QPainterPath(), QPainterPath()
            for i in range(nombre(n)):
                x, y = alea.uniform(zone[0], zone[2]), alea.uniform(zone[1], zone[3])
                lot = clairs if i % 2 else sombres
                lot.moveTo(x, y)
                lot.quadTo(
                    x + 0.4,
                    y + 0.3,
                    x + alea.uniform(0.4, 1.2),
                    y + alea.uniform(-0.1, 0.3),
                )
            trait(sombres, rgba("#5A2430", 70), 0.16)
            trait(clairs, rgba("#FFE0A4", 80), 0.14)

    def minaret(x, base, h):
        """Minaret de la mosquée d'Agadez, pyramide de banco hérissée de poutres."""
        l1, l2 = 6.6, 1.75
        for d in (0, 1):  # face à l'ombre puis face éclairée
            contour = (
                trace(
                    (x + l1 * 0.44, base),
                    (x + l1 + 1.6, base),
                    (x + l2 + 0.5, base - h),
                    (x + l2 * 0.4, base - h),
                )
                if d == 0
                else trace(
                    (x - l1, base),
                    (x + l1 * 0.62, base),
                    (x + l1 * 0.5, base - h * 0.4, x + l2 * 0.5, base - h),
                    (x - l2, base - h),
                    (x - l1 * 0.62, base - h * 0.42, x - l1, base),
                )
            )
            c = (
                ("#A8503A", "#7A3440", "#5A2440")
                if d == 0
                else ("#B8583C", "#E8904E", "#FFC47A")
            )
            boue(contour, (x - l1, base - h, x + l1 + 2, base), c, 7 + d, 300)
        remplir(
            trace(
                (x - l2 - 0.3, base - h),
                (x - l2, base - h - 1.5),
                (x - 0.6, base - h - 0.9),
                (x, base - h - 2.0),
                (x + 0.6, base - h - 0.9),
                (x + l2, base - h - 1.5),
                (x + l2 + 0.5, base - h),
            ),
            "#E8904E",
        )
        for k in range(13):  # poutres de bois en saillie
            t = (k + 0.6) / 13.2
            y = base - h * t
            w = l1 + (l2 - l1) * t**0.86
            for i in range(4):
                u = -0.86 + 0.5 * i
                bx = x + u * w * 0.98
                ligne(bx + 0.3, y + 0.45, bx + 0.9, y + 1.1, rgba("#5A1E30", 120), 0.3)
                ligne(bx, y, bx - 0.75, y + 0.34, "#4A2430", 0.38)
                ovale(bx - 0.75, y + 0.34, 0.2, 0.2, "#F0B878")
            for s in (-1, 1):
                ligne(
                    x + s * w * (1.0 if s < 0 else 1.12),
                    y,
                    x + s * (w * (1.0 if s < 0 else 1.12) + 1.5),
                    y - 0.1,
                    "#4A2430",
                    0.34,
                )
        for k in (0.3, 0.52, 0.72):
            painter.fillRect(QRectF(x - 0.6, base - h * k, 0.9, 1.5), QColor("#4A1E30"))

    def ville():
        alea = random.Random(41)
        maisons = []
        for r, (y, e) in enumerate(((63, 0.7), (66.5, 0.9), (71, 1.15))):
            x = -3.0
            while x < 46 - r * 1.5:
                l, h = alea.uniform(5, 8.4) * e, alea.uniform(3.8, 6.6) * e
                maisons.append((x, y, l, h, e))
                x += l + alea.uniform(-0.3, 0.7)
        for i, (x, y, l, h, e) in enumerate(maisons):
            if i == 7:
                minaret(15.6, 66, 45)
            c = alea.choice(
                (("#C06A44", "#F0A464"), ("#A8553E", "#E08A52"), ("#CC7A4C", "#FFBE7E"))
            )
            contour = trace(
                (x, y + 3),
                (x + 0.2 * e, y - h),
                (x + l - 0.2 * e, y - h),
                (x + l, y + 3),
            )
            boue(contour, (x, y - h, x + l, y + 3), c, 50 + i, 26)
            for k in (0, 1):  # acrotères
                px = x + 0.2 * e + k * (l - 1.0 * e)
                remplir(
                    trace(
                        (px, y - h + 0.1),
                        (px + 0.3 * e, y - h - 1.3 * e),
                        (px + 0.6 * e, y - h + 0.1),
                    ),
                    c[1],
                )
            ligne(
                x + 0.3 * e,
                y - h,
                x + l - 0.3 * e,
                y - h,
                rgba("#FFE6B4", 190),
                0.2 * e,
            )
            for k in range(int(l / (1.1 * e))):
                ligne(
                    x + (0.8 + k * 1.1) * e,
                    y - h + 0.9 * e,
                    x + (0.8 + k * 1.1) * e - 0.3 * e,
                    y - h + 1.2 * e,
                    "#4A2430",
                    0.24 * e,
                )
            if i % 3:
                px = x + l * alea.uniform(0.25, 0.6)
                remplir(
                    trace(
                        (px, y + 1),
                        (px, y - 2.0 * e),
                        (px + 0.65 * e, y - 2.8 * e, px + 1.3 * e, y - 2.0 * e),
                        (px + 1.3 * e, y + 1),
                    ),
                    "#4A1E30" if i % 2 else "#FFD98A",
                )
            else:
                remplir(rect(x + l * 0.4, y - h * 0.62, 0.8 * e, 1.0 * e), "#FFD98A")
        # Mur de la mosquée
        contour = trace((-1, 78), (-1, 70.6), (43, 70.0), (46.6, 78))
        boue(contour, (-1, 69, 47, 78), ("#A8553E", "#D97C4A", "#F7AE6A"), 77, 260)
        for i in range(16):
            x = 0.4 + i * 2.9
            remplir(trace((x, 70.7), (x + 0.6, 69.2), (x + 1.2, 70.7)), "#F0A464")

    # 1.4 -- Girafes et acacia -------------------------------------------------

    def acacia(x, pied, e, graine):
        alea = random.Random(graine)
        for pts, w in (
            (
                [(x, pied), (x + 0.6 * e, pied - 6 * e), (x - 0.6 * e, pied - 11 * e)],
                (0.9 * e, 0.6 * e, 0.45 * e),
            ),
            (
                [
                    (x - 0.4 * e, pied - 9 * e),
                    (x - 5 * e, pied - 13 * e),
                    (x - 9 * e, pied - 15 * e),
                ],
                (0.5 * e, 0.36 * e, 0.12 * e),
            ),
            (
                [
                    (x - 0.4 * e, pied - 9.6 * e),
                    (x + 4 * e, pied - 13 * e),
                    (x + 8.6 * e, pied - 15.6 * e),
                ],
                (0.5 * e, 0.36 * e, 0.12 * e),
            ),
            (
                [
                    (x - 0.6 * e, pied - 10.6 * e),
                    (x - 1 * e, pied - 14 * e),
                    (x + 0.6 * e, pied - 17 * e),
                ],
                (0.44 * e, 0.3 * e, 0.12 * e),
            ),
        ):
            axe = lisser(pts, 7)
            remplir(ruban(axe, w), "#3A1E34")
            remplir(ruban(axe, w, -1, -0.3), "#C9704E")
        for dx, dy, r in (
            (-9, -15.6, 2.6),
            (-5.4, -17, 2.9),
            (-1.4, -18, 3.0),
            (3, -18, 3.0),
            (6.8, -16.8, 2.8),
            (10, -15.6, 2.2),
            (0.6, -16.0, 2.4),
            (-6.8, -14.8, 2.0),
        ):
            feuillu(
                x + dx * e,
                pied + dy * e,
                r * 1.5 * e,
                r * 0.62 * e,
                "#3A3440",
                "#5E6A44",
                "#D9B45A",
                alea,
                0.6 * e + 0.2,
            )

    def girafe(x, y, e, sens, graine):
        """Girafe peralta : robe pâle, taches réticulées, bas des pattes blanc."""
        with repere(x, y, e, 0, sens):
            halo(0, 0.3, 6.4, 0.7, "#5A1E40", 160)
            for pts, c in (
                ([(-3.0, -11), (-2.5, -6), (-2.9, 0)], "#D9A878"),
                ([(2.6, -11), (3.0, -6), (2.7, 0)], "#D9A878"),
                ([(-4.0, -11), (-3.7, -5.6), (-4.3, 0)], "#FFE9C4"),
                ([(3.6, -11), (4.0, -5.6), (3.9, 0)], "#FFE9C4"),
            ):
                remplir(ruban(lisser(pts, 6), (0.95, 0.42, 0.34)), c)
                ovale(pts[-1][0], -0.1, 0.45, 0.24, "#3A2028")
            corps = trace(
                (-4.9, -11.4),
                (-5.0, -14.4, -2.4, -15.0, 1.2, -16.6),
                (3.0, -17.6, 4.4, -22, 6.4, -28.4),
                (6.8, -29.8, 8.0, -30.2, 9.0, -29.6),
                (10.6, -28.8, 11.4, -27.8, 11.2, -27.0),
                (10.2, -26.8, 9.0, -27.0, 8.2, -27.0),
                (7.2, -22, 6.4, -16.6, 5.0, -12.6),
                (3.4, -9.4, -1.4, -9.0, -3.4, -9.4),
                (-4.6, -9.8, -4.9, -10.4, -4.9, -11.4),
            )
            remplir(corps, "#FFE9C4")
            with decoupe(corps):
                alea = random.Random(graine)
                taches = []
                for j in range(26):
                    for i in range(14):
                        px, py = -6 + i * 1.35 + (j % 2) * 0.68, -30 + j * 0.86
                        if px > 7.6 and py < -26.4:
                            continue
                        r = 0.62 if py > -17 else 0.5
                        taches.append(
                            trace(
                                *(
                                    (
                                        px
                                        + r
                                        * alea.uniform(0.75, 1.15)
                                        * math.cos(k * 1.047),
                                        py
                                        + r
                                        * 0.72
                                        * alea.uniform(0.75, 1.15)
                                        * math.sin(k * 1.047),
                                    )
                                    for k in range(6)
                                )
                            )
                        )
                for t in taches:
                    remplir(t, alea.choice(("#C97A44", "#B5683C", "#D98A50")))
                painter.fillRect(
                    QRectF(-6, -31, 18, 23),
                    degrade(-3, -10, 5, -22, rgba("#6A2450", 110), rgba("#FFD08A", 30)),
                )
            courbe(0.9, -16.7, 3.4, -20, 6.0, -28.0, "#A85A3A", 0.34)
            for s in (0, 0.8):
                ligne(7.4 + s, -29.7, 7.2 + s, -31.4, "#D9A878", 0.3)
                ovale(7.2 + s, -31.5, 0.26, 0.26, "#3A2028")
            remplir(trace((6.8, -29.2), (5.4, -30.0), (5.8, -28.8)), "#FFE9C4")
            ovale(8.6, -28.9, 0.24, 0.24, "#1A1018")
            courbe(-4.8, -12.8, -6.0, -10.4, -5.6, -7.6, "#D9A878", 0.24)
            ovale(-5.6, -7.0, 0.3, 0.9, "#3A2028")

    # 1.5 -- Méhariste ---------------------------------------------------------

    def mehariste(x, y, e):
        """Touareg en tenue indigo sur sa selle à croix."""
        with repere(x, y, e):
            painter.save()
            painter.shear(-0.9, 0)
            remplir(
                trace((-9, 0.4), (-6, 3.4, 8, 4.4, 16, 3.4), (18, 1.6, 10, -0.4, 6, 0)),
                rgba("#5A1E40", 120),
            )
            painter.restore()

            def equipage():
                # Tapis et sacs de cuir à franges
                tapis = trace(
                    (-4.4, -13.4),
                    (-2.6, -16.6, 0.4, -17.8),
                    (3.4, -16.0, 4.6, -13.2),
                    (4.4, -9.4),
                    (-4.2, -9.4),
                )
                remplir(tapis, "#B5283A")
                with decoupe(tapis):
                    for i, c in enumerate(("#FFD04A", "#1F7A6E", "#FFF3DC", "#2A2A6E")):
                        trait(
                            trace(
                                (-5, -14.6 + i * 1.25),
                                (0, -16.4 + i * 1.25, 5, -14.4 + i * 1.25),
                                ferme=False,
                            ),
                            c,
                            0.42,
                        )
                    for i in range(9):
                        remplir(
                            trace(
                                (-4.4 + i * 1.05, -10.6),
                                (-3.9 + i * 1.05, -11.5),
                                (-3.4 + i * 1.05, -10.6),
                                (-3.9 + i * 1.05, -9.8),
                            ),
                            "#FFF3DC",
                        )
                for i in range(19):
                    courbe(
                        -4.2 + i * 0.47,
                        -9.5,
                        -4.3 + i * 0.47,
                        -8.6,
                        -4.0 + i * 0.47 + 0.2 * math.sin(i),
                        -7.6,
                        ("#FFD04A", "#B5283A", "#1F7A6E")[i % 3],
                        0.2,
                    )
                # Selle tamzak : pommeau en croix, haut dossier
                remplir(
                    trace((-2.6, -17.0), (-3.4, -22.6), (-1.8, -22.8), (-0.8, -17.2)),
                    degrade(-3, 0, -1, 0, "#8E2430", "#E8584A"),
                )
                ligne(2.8, -16.6, 3.3, -20.6, "#A8323A", 0.7)
                for bx, by in ((3.3, -22.6), (2.2, -21.0), (4.5, -21.2)):
                    ligne(3.3, -20.4, bx, by, "#E8584A", 0.46)
                    ovale(bx, by, 0.34, 0.34, "#FFD98A")
                # Harnais de tête à pompons
                trait(
                    trace((12.0, -20.4), (13.0, -18.6), (13.9, -17.9), ferme=False),
                    "#B5283A",
                    0.3,
                )
                trait(trace((15.7, -20.6), (15.4, -18.3), ferme=False), "#B5283A", 0.3)
                ligne(12.4, -19.6, 15.6, -19.6, "#FFD04A", 0.22)
                for i in range(5):
                    px, py = 10.6 + 0.28 * i, -13.6 - i * 1.1
                    ligne(
                        px, py, px + 1.6, py + 0.1, ("#FFD04A", "#1F7A6E")[i % 2], 0.24
                    )
                    ovale(px + 1.7, py + 0.6, 0.26, 0.4, ("#B5283A", "#FFF3DC")[i % 2])
                # Cavalier
                indigo = degrade(-3, -20, 4, -30, "#14144A", "#2C35A0", "#5A6AE0")
                remplir(
                    trace(
                        (-1.6, -17.6),
                        (2.6, -18.4, 5.0, -16.6),
                        (6.6, -13.8, 6.4, -12.2),
                        (4.8, -11.8),
                        (3.6, -14.4, -0.4, -15.4),
                    ),
                    "#F7EDDC",
                )  # sarouel
                ovale(6.2, -11.7, 0.9, 0.42, "#6A3A2A")
                remplir(
                    trace(
                        (-2.4, -17.2),
                        (-3.4, -22, -2.4, -26.4, 0.2, -27.4),
                        (3.0, -26.6, 4.0, -22, 4.2, -17.6),
                        (1.4, -16.2, -2.4, -17.2),
                    ),
                    indigo,
                )
                for a, b in ((-1.4, -2.2), (0.2, 0.2), (1.8, 2.4)):
                    courbe(a * 0.6, -26, a, -21.6, b, -17.2, rgba("#0A0A30", 150), 0.24)
                remplir(
                    trace(
                        (-1.4, -25.8),
                        (1.6, -24.6, 4.4, -22.4, 7.0, -21.0),
                        (6.8, -19.8, 3.6, -20.0, 0.4, -21.0),
                    ),
                    indigo,
                )  # bras
                ovale(7.2, -20.4, 0.55, 0.5, "#6A3E2C")
                courbe(7.4, -20.4, 11, -19.4, 14.4, -18.6, "#8E2430", 0.16)
                ligne(-1.8, -25.2, 3.4, -18.6, "#D9A05A", 0.34)  # baudrier et takouba
                remplir(
                    trace((2.8, -18.6), (3.6, -18.8), (6.6, -9.4), (6.0, -9.2)),
                    degrade(2, -18, 6, -9, "#C8463A", "#6E1E30"),
                )
                ligne(2.4, -19.0, 4.0, -19.4, "#E8E4EE", 0.36)
                # Chèche
                remplir(
                    trace(
                        (-1.4, -26.6),
                        (-2.2, -29.8, -1.4, -32.6, 1.0, -32.8),
                        (3.6, -32.8, 4.4, -30.4, 4.0, -28.6),
                        (3.8, -26.8, 2.6, -25.6, 1.0, -25.6),
                        (-0.4, -25.6, -1.2, -26, -1.4, -26.6),
                    ),
                    degrade(-2, -27, 4, -32, "#1B1C66", "#3A48C4", "#7F90F4"),
                )
                remplir(
                    trace(
                        (1.0, -30.2),
                        (2.6, -30.8, 4.2, -30.4),
                        (4.3, -29.2),
                        (2.6, -29.0, 1.2, -29.2),
                    ),
                    "#7A4A34",
                )
                for px in (2.3, 3.7):
                    ovale(px, -29.7, 0.26, 0.2, "#FFF6E0")
                    ovale(px + 0.08, -29.7, 0.15, 0.17, "#120A10")
                for k in range(4):
                    courbe(
                        -1.4 + 0.1 * k,
                        -30.4 + k * 0.1 - 0.5 * k,
                        1.4,
                        -32.4 + 0.1 * k,
                        4.0,
                        -31.0 - 0.36 * k,
                        rgba("#0E0E40", 150),
                        0.18,
                    )
                for k in range(3):
                    courbe(
                        0.0,
                        -27.0 - 0.6 * k,
                        2.4,
                        -26.2 - 0.6 * k,
                        4.0,
                        -27.8 - 0.3 * k,
                        rgba("#0E0E40", 150),
                        0.18,
                    )
                remplir(
                    trace(
                        (-1.4, -28.6),
                        (-3.6, -27.0, -4.4, -23.4, -5.8, -21.4),
                        (-3.8, -21.6, -2.4, -23.6, -1.0, -26.2),
                    ),
                    degrade(-5, 0, -1, 0, "#2C35A0", "#14144A"),
                )
                trait(
                    trace(
                        (3.0, -32.4), (4.4, -31.2, 4.4, -29.4, 3.9, -27.8), ferme=False
                    ),
                    "#FFD9A0",
                    0.2,
                )

            dromadaire(0, 0, 1, "#F7D9AC", "#B97A5E", 1, equipage, 0.5)

    # 1.6 -- Croix d'Agadez ----------------------------------------------------

    def croix_agadez(x, y, e):
        """Teneghelt en argent ciselé, au bout de son cordon."""
        with repere(x, y, e):
            halo(1.4, 1.6, 21, 21, "#2A0A1E", 200)
            ovale(0, -0.4, 18.4, 18.4, "#3A1020")
            ovale(
                0, -0.6, 17.6, 17.6, radial(-5, -8, 26, "#C23A3E", "#8E2430", "#5A1628")
            )
            for i in range(48 if detail else 24):  # cuir teint, surpiqué et ciselé
                a = i * 2 * math.pi / (48 if detail else 24)
                c, s = math.cos(a), math.sin(a)
                ligne(
                    16.6 * c,
                    -0.6 + 16.6 * s,
                    16.6 * math.cos(a + 0.07),
                    -0.6 + 16.6 * math.sin(a + 0.07),
                    "#FFD98A",
                    0.3,
                )
                if i % 2 == 0:
                    remplir(
                        trace(
                            (
                                15.4 * math.cos(a - 0.06),
                                -0.6 + 15.4 * math.sin(a - 0.06),
                            ),
                            (13.6 * c, -0.6 + 13.6 * s),
                            (
                                15.4 * math.cos(a + 0.06),
                                -0.6 + 15.4 * math.sin(a + 0.06),
                            ),
                        ),
                        ("#1F7A6E", "#FFD04A")[i // 2 % 2],
                    )
            silhouette = QPainterPath()
            silhouette.setFillRule(Qt.FillRule.WindingFill)
            silhouette.addPath(
                trace(
                    (0, 14.6),
                    (-1.6, 9.0, -4.4, 6.6, -5.0, 3.2),
                    (-8.0, 1.8),
                    (-9.4, 0.0),
                    (-8.0, -1.8),
                    (-5.0, -3.2),
                    (-3.0, -5.6, -1.8, -6.6),
                    (1.8, -6.6),
                    (3.0, -5.6, 5.0, -3.2),
                    (8.0, -1.8),
                    (9.4, 0.0),
                    (8.0, 1.8),
                    (5.0, 3.2),
                    (4.4, 6.6, 1.6, 9.0, 0, 14.6),
                )
            )
            silhouette.addEllipse(QPointF(0, -10.2), 4.6, 4.9)
            for s in (-1, 1):
                silhouette.addEllipse(QPointF(s * 9.6, 0), 1.15, 1.15)
                silhouette.addEllipse(QPointF(s * 4.6, -11.4), 1.0, 1.0)
            silhouette.addEllipse(QPointF(0, 14.4), 1.1, 1.1)
            silhouette.addEllipse(QPointF(0, -15.4), 1.2, 1.2)
            trou = QPainterPath()
            trou.addEllipse(QPointF(0, -10.2), 2.3, 2.6)
            forme = silhouette.subtracted(trou)
            painter.save()
            painter.translate(0.7, 0.9)
            remplir(forme, rgba("#1A0A20", 150))
            painter.restore()
            remplir(
                forme,
                degrade(
                    -8,
                    -14,
                    9,
                    14,
                    "#FFFFFF",
                    "#C9CFE0",
                    "#8088A8",
                    "#E9ECF6",
                    "#7A7FA0",
                ),
            )
            trait(forme, "#4A4668", 0.26)
            with decoupe(forme):
                trait(
                    trace(
                        (0, 11.6),
                        (-1.2, 7.6, -3.2, 5.4, -3.8, 2.4),
                        (-6.8, 0),
                        (-3.8, -2.4),
                        (0, -5.2),
                        (3.8, -2.4),
                        (6.8, 0),
                        (3.8, 2.4),
                        (3.2, 5.4, 1.2, 7.6, 0, 11.6),
                    ),
                    "#5E5A80",
                    0.32,
                )
                remplir(trace((0, -3.4), (2.6, 0), (0, 3.4), (-2.6, 0)), "#7A7FA0")
                remplir(trace((0, -3.4), (2.6, 0), (0, 0)), "#FFFFFF")
                remplir(trace((0, 3.4), (-2.6, 0), (0, 0)), "#4A4668")
                for i in range(12):
                    a = math.radians(i * 30)
                    ovale(
                        3.5 * math.cos(a),
                        -10.2 + 3.8 * math.sin(a),
                        0.28,
                        0.28,
                        "#5E5A80",
                    )
                for s in (-1, 1):
                    for k in range(4):
                        ligne(
                            s * (0.8 + 0.5 * k),
                            5.2 + 0.4 * k,
                            s * (0.5 + 0.3 * k),
                            7.4,
                            "#5E5A80",
                            0.16,
                        )

    def premier_plan():
        alea = random.Random(26)
        sol = trace(
            (-1, 77), (24, 75.6, 52, 78), (78, 80, 101, 75), (101, 101), (-1, 101)
        )
        remplir(sol, degrade(0, 76, 0, 101, "#F7A058", "#D9683C", "#8E3440"))
        with decoupe(sol):
            rides = QPainterPath()
            for _ in range(nombre(260)):
                x, y = alea.uniform(-2, 100), 77 + 25 * alea.random()
                k = 0.4 + (y - 77) / 18
                rides.moveTo(x, y)
                rides.cubicTo(
                    x + 2 * k, y - 0.5 * k, x + 3 * k, y + 0.5 * k, x + 6 * k, y - 0.1
                )
            trait(rides, rgba("#8E2E34", 85), 0.18)
            halo(62, 78, 34, 5, "#FFD08A", 120)
        for x, y, h in (
            (49, 80, 3.0),
            (30, 82, 3.4),
            (96, 84, 4),
            (5, 84, 3.6),
            (70, 98, 5),
            (45, 97, 4.4),
        ):
            for i in range(12):  # touffes de cram-cram
                a = math.radians(-150 + i * 11)
                courbe(
                    x,
                    y,
                    x + 0.5 * h * math.cos(a),
                    y + 0.7 * h * math.sin(a),
                    x + h * math.cos(a),
                    y + h * math.sin(a) * 0.9,
                    alea.choice(("#8E6A3A", "#D9A85A", "#5E4A34")),
                    0.2,
                )

    # 1.7 -- Drapeau -----------------------------------------------------------

    def drapeau():
        l, h = 15.2, 13.0
        with cadre_drapeau(l, h):
            for i, c in enumerate(("#E05206", "#FFFFFF", "#0DB02B")):
                painter.fillRect(QRectF(0, i * h / 3, l, h / 3 + 0.05), QColor(c))
            ovale(l / 2, h / 2, h * 0.1417, h * 0.1417, "#E05206")

    # 1.8 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        air()
        caravane()
        acacia(91, 68.6, 1.0, 3)
        girafe(76.6, 71.6, 0.86, 1, 4)
        girafe(97, 71.2, 0.66, -1, 8)
        ville()
        premier_plan()
        mehariste(54, 94.6, 1.18)
        croix_agadez(86.4, 86.4, 0.7)
        assombrir_bords("#1A0A2A", 115)
        drapeau()
    finally:
        painter.restore()
