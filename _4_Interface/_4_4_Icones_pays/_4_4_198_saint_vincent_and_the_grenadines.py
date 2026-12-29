################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.198 – Saint-Vincent-et-les-Grenadines                                    #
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


def draw_saint_vincent_and_the_grenadines_icon(
    painter: QPainter, centre: QPointF, taille: float
):
    """
    Janvier 1793 : le Providence apporte à Kingstown les arbres à pain venus de Tahiti. À bord, l'eau
    douce était d'abord pour les plantes : le jeune Matthew Flinders raconta que ses camarades et lui
    léchaient les gouttes tombées des arrosoirs. Au fond, la Soufrière ; frise de feuilles et de fruits
    d'arbre à pain.

    La densité des textures suit la taille demandée.
    """

    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (39.0, 13.0)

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

    # 1.2 -- La baie et la Soufrière -------------------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 60),
            degrade(0, 0, 0, 48, "#1E92D6", "#6EC6E6", "#E2EEC2", "#FFEAA2"),
        )
        x, y = SOLEIL
        rayons(x, y, 28, 130, "#FFF6BE", 90)
        halo(x, y, 25, 23, "#FFE86E", 250)
        ovale(x, y, 6.2, 6.2, "#FFF9C2")

    def soufriere():
        """Le volcan de l'île, un panache au sommet."""
        alea = random.Random(1979)
        for px, py, r in (
            (69.0, 18.6, 2.4),
            (71.6, 16.2, 2.9),
            (75.4, 14.0, 3.4),
            (80.0, 12.4, 3.6),
            (84.6, 11.6, 2.8),
        ):
            ovale(px, py, 1.3 * r, r, rgba("#FFFFFF", 225))
            ovale(px + 0.4, py + 0.6 * r, 1.1 * r, 0.5 * r, rgba("#C2D6E2", 150))
        montagne(
            (
                (26, 52),
                (38, 44.6),
                (50, 36),
                (60, 24.6),
                (65.4, 20.6),
                (68.4, 22.0),
                (72.0, 20.4),
                (79, 28),
                (89, 38.4),
                (106, 47),
                (112, 54),
            ),
            56,
            "#7ECE7E",
            "#2E8E72",
            alea,
            rugosite=0.6,
        )
        remplir(
            rect(-1, 42, 102, 14),
            degrade(0, 42, 0, 54, rgba("#E2F6CE", 0), rgba("#F2FAD6", 190)),
        )

    def mer():
        alea = random.Random(12)
        remplir(
            rect(-1, 52, 102, 16),
            degrade(0, 52, 0, 64, "#5EE2DE", "#1EB2CE", "#1682B2"),
        )
        remplir(
            trace(
                (40, 53.0),
                (56, 49.6, 76, 50.6),
                (92, 51.4, 101, 49.6),
                (101, 53.6),
                (40, 53.4),
            ),
            "#4EA65E",
        )
        for k in range(11):  # Kingstown
            x = 50 + 4.7 * k + alea.uniform(-0.8, 0.8)
            y, l, h = (
                52.8 - 0.8 * (k % 3),
                alea.uniform(2.4, 3.4),
                alea.uniform(1.8, 2.8),
            )
            remplir(
                rect(x, y - h, l, h),
                alea.choice(("#FFFFFF", "#FFE6B2", "#FFCEC2", "#D2F2F2")),
            )
            remplir(
                trace((x - 0.4, y - h), (x + l / 2, y - h - 1.4), (x + l + 0.4, y - h)),
                "#D25E3E",
            )
            remplir(rect(x + l / 2 - 0.3, y - 0.6 * h, 0.6, 0.6 * h), "#5E3E4E")
        remplir(rect(40, 52.6, 61, 0.9), "#FFF2C6")
        reflets(44, 54, 62, ("#FFFFFF", "#FFF6A2", "#D2FAF6"), alea, 40, 26)

    def navire():
        """Le pont : mât, haubans, pavois et bordages."""
        remplir(
            rect(3.0, -1, 5.4, 70),
            degrade(3, 0, 8.4, 0, "#7E4A32", "#D29A62", "#8E5638"),
        )
        for k in range(4):
            ligne(8.0, 2 + 1.4 * k, 14.0 + 5.4 * k, 62, "#5E3E32", 0.44)
        for k in range(13):
            y = 14 + 3.8 * k
            t = (y - 3) / 59
            ligne(8.4 + 5.6 * t, y, 8.4 + 21.6 * t, y + 0.2, "#7E5A42", 0.3)
        remplir(rect(-1, 60.4, 102, 9.6), degrade(0, 60, 0, 70, "#D2453E", "#A22E36"))
        remplir(rect(-1, 59.0, 102, 2.4), degrade(0, 59, 0, 61.4, "#F2C27E", "#A8683E"))
        for k in range(9):
            remplir(
                rect(5 + 12 * k, 61.4, 2.0, 8.6),
                degrade(5 + 12 * k, 0, 7 + 12 * k, 0, "#E2A25E", "#A8683E"),
            )
        pont = rect(-1, 69.4, 102, 26)
        remplir(pont, degrade(0, 69, 0, 93, "#C28A56", "#F2C68A", "#D29A62"))
        alea = random.Random(4)
        for k in range(22):
            ligne(
                50 + 3.6 * (k - 10.5),
                69.4,
                50 + 7.4 * (k - 10.5),
                94,
                rgba("#8E5638", 150),
                0.34,
            )
        for _ in range(nombre(40)):
            x, y = alea.uniform(0, 100), alea.uniform(71, 92)
            ovale(x, y, 0.3, 0.2, "#8E5638")
        painter.fillRect(
            QRectF(-1, 69.4, 102, 2.4),
            degrade(0, 69.4, 0, 71.8, rgba("#5E2E32", 120), rgba("#5E2E32", 0)),
        )

    # 1.3 -- Les arbres à pain -------------------------------------------------

    def feuille_lobee(x, y, angle, l, couleur):
        """Grande feuille aux lobes larges et arrondis."""
        with repere(x, y, 1, angle):
            haut = [
                (0.05, 0.02),
                (0.1, 0.16),
                (0.2, 0.33),
                (0.3, 0.32),
                (0.33, 0.21),
                (0.41, 0.26),
                (0.5, 0.4),
                (0.6, 0.35),
                (0.62, 0.21),
                (0.7, 0.22),
                (0.79, 0.27),
                (0.86, 0.18),
                (0.88, 0.09),
                (1.0, 0),
            ]
            bas = [(a, -b) for a, b in reversed(haut[:-1])]
            limbe = trace(*lisser([(a * l, b * l) for a, b in haut + bas], 4))
            remplir(
                limbe,
                degrade(
                    0,
                    -0.4 * l,
                    0,
                    0.4 * l,
                    mix(couleur, "#EAFF9E", 0.4),
                    couleur,
                    mix(couleur, "#0E3E4E", 0.34),
                ),
            )
            ligne(0, 0, 0.92 * l, 0, "#E2F69E", 0.5)
            for a, b, c in ((0.1, 0.24, 0.26), (0.34, 0.52, 0.31), (0.6, 0.77, 0.2)):
                for s in (-1, 1):
                    ligne(a * l, 0, b * l, c * l * s, rgba("#E2F69E", 170), 0.28)

    def fruit(x, y, r):
        """Fruit à pain, peau en petites écailles."""
        forme = trace(
            (x, y - 1.1 * r),
            (x + 1.1 * r, y - 1.05 * r, x + r, y + 0.1 * r),
            (x + 0.9 * r, y + 1.1 * r, x, y + 1.1 * r),
            (x - 0.9 * r, y + 1.1 * r, x - r, y + 0.1 * r),
            (x - 1.1 * r, y - 1.05 * r, x, y - 1.1 * r),
        )
        remplir(
            forme,
            radial(x - 0.3 * r, y - 0.4 * r, 1.7 * r, "#F2FA9E", "#B2D24E", "#5E9E3E"),
        )
        with decoupe(forme):
            for j in range(-2, 3):
                for i in range(-2, 3):
                    ovale(
                        x + 0.44 * r * (i + 0.5 * (j % 2)),
                        y + 0.42 * r * j,
                        0.07 * r,
                        0.07 * r,
                        rgba("#3E7E3E", 170),
                    )

    def plant(x, y, e, graine):
        """Jeune arbre à pain dans son pot de terre."""
        alea = random.Random(graine)
        with repere(x, y, e):
            remplir(ruban([(0, -8), (0.4, -18)], (0.9, 0.6)), "#7E8E4E")
            for a, l, c in (
                (-196, 10.6, "#1E7E52"),
                (16, 10.6, "#1E7E52"),
                (-150, 13.6, "#1E8E56"),
                (-30, 13.6, "#1E8E56"),
                (-112, 15.0, "#2E9E52"),
                (-66, 15.0, "#3EAA52"),
            ):
                feuille_lobee(0.3, -15.6, a + alea.uniform(-6, 6), l, c)
            if graine == 2:
                fruit(0.6, -16.4, 3.0)
            remplir(
                trace((-5.2, -9.4), (5.2, -9.4), (4.0, 0), (-4.0, 0)),
                degrade(-5, 0, 5, 0, "#A84E32", "#F29A62", "#C2623E"),
            )
            remplir(
                rect(-6.0, -11.0, 12.0, 2.6),
                degrade(-6, 0, 6, 0, "#B25A3A", "#FFB27E", "#D2744A"),
            )
            ovale(0, -11.0, 6.0, 0.9, "#5E3426")

    def etagere():
        """Banc percé où les pots s'égouttent."""
        ovale(80, 91.4, 22, 1.8, rgba("#5E2E2A", 100))
        for x in (60.6, 97.6):
            remplir(
                rect(x - 1.1, 74.4, 2.2, 16.6),
                degrade(x - 1.1, 0, x + 1.1, 0, "#A8683E", "#7E4A32"),
            )
        remplir(
            rect(57.4, 71.6, 45, 3.2), degrade(0, 71.6, 0, 74.8, "#F2BE7E", "#A8683E")
        )

    def goutte(x, y, r):
        remplir(
            trace(
                (x, y - 2.0 * r),
                (x + 1.3 * r, y - 0.2 * r, x + 0.9 * r, y + 0.5 * r),
                (x, y + 1.4 * r, x - 0.9 * r, y + 0.5 * r),
                (x - 1.3 * r, y - 0.2 * r, x, y - 2.0 * r),
            ),
            degrade(0, y - 2 * r, 0, y + r, "#FFFFFF", "#5EC6F2", "#1E8ED2"),
        )

    # 1.4 -- L'officier et son arrosoir ----------------------------------------

    def membre(points, largeurs, couleur):
        """Bras ou jambe, articulation arrondie."""
        p = ruban(lisser(points, 8), largeurs)
        p.addEllipse(QPointF(*points[0]), largeurs[0], largeurs[0])
        p.setFillRule(Qt.FillRule.WindingFill)
        remplir(p, couleur)

    def officier():
        """Habit bleu à galons d'or ; il n'a d'yeux que pour ses plantes."""
        peau, ombre, clair = "#F2B28E", "#C27E66", "#FFD6B6"
        ovale(0, 0.8, 11, 1.7, rgba("#5E2E2A", 120))
        # Bas blancs, souliers à boucle
        for x, s in ((-3.6, 0), (3.8, 1)):
            remplir(
                ruban([(x, -20), (x + 0.2, -9), (x, -1.6)], (2.9, 2.3, 1.7)),
                degrade(x - 3, 0, x + 3, 0, "#C2C6D2", "#FFFFFF"),
            )
            remplir(
                trace(
                    (x - 2.2, 0.6),
                    (x - 2.2, -2.6, x + 0.6, -2.6),
                    (x + 5.0, -2.0, 0 + x + 5.0, 0.6),
                ),
                "#241E2E",
            )
            remplir(rect(x + 0.6, -2.2, 1.6, 1.3), "#FFD24E")
        # Culotte et gilet
        remplir(
            trace(
                (-6.8, -20),
                (6.8, -20),
                (6.8, -12.6),
                (0.8, -12.0),
                (0, -17),
                (-0.8, -12.0),
                (-6.8, -12.6),
            ),
            "#FFF6E2",
        )
        membre(
            [(-6.4, -36.0), (-11.8, -31.0), (-8.0, -25.0)], (2.8, 2.4, 1.8), "#16264E"
        )
        remplir(
            trace((-5.0, -39.6), (5.0, -39.6), (6.4, -19), (0, -16.4), (-6.4, -19)),
            degrade(-5, 0, 5, 0, "#DCD6CE", "#FFFFFF"),
        )
        for k in range(5):
            ovale(0.4, -35.6 + 3.6 * k, 0.5, 0.5, "#E2A62E")
        # Habit
        for s in (-1, 1):
            remplir(
                trace(
                    (2.4 * s, -40.0),
                    (7.0 * s, -39.6, 8.0 * s, -35.0),
                    (8.6 * s, -24.0, 10.4 * s, -10.4),
                    (5.0 * s, -9.6),
                    (6.0 * s, -22.0, 2.8 * s, -30.0),
                ),
                degrade(-10, 0, 10, 0, "#16264E", "#2E4E8E", "#3E62A6"),
            )
            trait(
                trace(
                    (2.6 * s, -39.6),
                    (3.0 * s, -30.0),
                    (6.0 * s, -22.0, 5.1 * s, -9.8),
                    ferme=False,
                ),
                "#FFD24E",
                0.7,
            )
            remplir(
                trace(
                    (4.4 * s, -40.0),
                    (8.8 * s, -39.6),
                    (9.0 * s, -37.4),
                    (4.8 * s, -38.0),
                ),
                "#FFD24E",
            )
        # Jabot
        remplir(ruban([(0, -38.6), (0, -43.0)], (2.4, 2.1)), ombre)
        remplir(
            trace((-2.6, -41.2), (2.6, -41.2), (1.8, -34.6), (0, -35.6), (-1.8, -34.6)),
            "#FFFFFF",
        )
        # Tête : perruque à catogan, bicorne
        remplir(
            trace(
                (-4.8, -44.0), (-9.0, -43.0, -8.4, -36.0), (-6.4, -37.4, -4.0, -42.0)
            ),
            "#DADAE6",
        )
        ovale(-6.4, -42.8, 1.2, 1.0, "#241E2E")
        ovale(0.2, -47.0, 5.4, 5.9, degrade(-5, 0, 6, 0, ombre, peau, clair))
        remplir(
            trace(
                (-5.2, -44.0),
                (-7.4, -50.0, -3.0, -53.0),
                (4.4, -53.0),
                (6.0, -51.0),
                (1.0, -51.4, -2.4, -49.0),
                (-3.0, -45.0, -5.2, -44.0),
            ),
            "#F2F2F8",
        )
        for r, py in ((1.2, -47.6), (1.2, -45.4)):
            ovale(-4.6, py, r, 0.95, "#FFFFFF")
        for px in (1.0, 4.4):
            ovale(px, -47.6, 1.25, 1.4, "#FFFFFF")
            ovale(px + 0.5, -47.2, 0.7, 0.85, "#2A1A22")
            courbe(px - 1.2, -49.6, px, -50.6, px + 1.2, -49.8, "#B2A2A2", 0.55)
        remplir(trace((3.0, -47.0), (5.6, -44.8, 3.8, -44.2), (2.6, -44.4)), "#E2967A")
        ovale(0.2, -44.4, 1.3, 0.8, rgba("#FF6E5E", 120))
        courbe(1.0, -43.0, 3.0, -41.6, 4.6, -43.2, "#8E2E36", 0.6)
        chapeau = trace(
            (-10.4, -51.0),
            (-7.0, -54.0, -5.0, -58.4),
            (0.6, -62.0, 6.0, -58.0),
            (7.6, -54.0, 11.0, -51.4),
            (4.0, -53.2, 0.4, -52.8),
            (-5.0, -52.8, -10.4, -51.0),
        )
        remplir(chapeau, degrade(0, -61, 0, -51, "#4E4E6E", "#1A1A2A"))
        trait(
            trace(
                (-10.2, -51.2),
                (-7.0, -54.2, -5.0, -58.4),
                (0.6, -61.8, 6.0, -58.0),
                (7.6, -54.2, 10.8, -51.6),
                ferme=False,
            ),
            "#FFD24E",
            0.8,
        )
        ovale(3.0, -56.6, 1.5, 1.5, "#E22E36")
        ovale(3.0, -56.6, 0.8, 0.8, "#FFFFFF")

    def bras_a_l_arrosoir():
        """Repère de l'officier."""
        membre(
            [(6.4, -36.0), (12.4, -31.0), (19.0, -35.4)],
            (3.1, 2.7, 2.1),
            degrade(5, 0, 20, 0, "#2E4E8E", "#4E76BE"),
        )
        remplir(
            trace((16.6, -36.6), (19.2, -38.4), (21.2, -34.4), (18.6, -32.4)), "#FFD24E"
        )
        remplir(
            trace((18.8, -37.6), (21.4, -38.0), (22.4, -35.2), (20.6, -34.0)), "#FFFFFF"
        )
        ovale(22.4, -37.0, 1.9, 1.7, "#FFD6B6")

    def arrosoir(x, y):
        """Fer-blanc cabossé, qui fuit un peu."""
        with repere(x, y, 1, 14):
            trait(
                trace(
                    (-5.4, -4.6),
                    (-9.6, -7.6, -8.6, -1.0),
                    (-7.6, 3.0, -5.0, 3.2),
                    ferme=False,
                ),
                "#7E8EA2",
                1.2,
            )
            trait(
                trace((-4.4, -5.6), (0, -12.0, 4.4, -5.6), ferme=False), "#7E8EA2", 1.2
            )
            remplir(
                trace((4.0, 1.4), (12.6, -6.4), (13.8, -5.2), (4.6, 4.6)),
                degrade(4, 0, 14, 0, "#96A6BA", "#D2DEEA"),
            )
            remplir(
                trace((11.4, -7.4), (16.2, -10.0), (18.2, -5.0), (13.6, -4.2)),
                degrade(12, 0, 18, 0, "#8E9EB2", "#EAF2FA"),
            )
            ligne(16.3, -9.8, 18.1, -5.2, "#5E6E86", 0.9)
            remplir(
                trace((-5.4, -5.6), (5.4, -5.6), (6.0, 5.6), (-6.0, 5.6)),
                degrade(-6, 0, 6, 0, "#7E8EA2", "#F2F8FC", "#A2B2C6"),
            )
            ovale(0, -5.6, 5.4, 1.2, "#5E6E86")
            for py in (-2.6, 3.0):
                ligne(-5.6, py, 5.7, py, "#7E8EA2", 0.5)

    def jet():
        """La pluie fine sur la première plante."""
        for k in range(6):
            courbe(
                65.6 - 0.18 * k,
                45.0 + 0.7 * k,
                72.0 - 0.9 * k,
                43.6 + 1.0 * k,
                74.6 - 1.6 * k,
                52.6 + 0.5 * k,
                rgba("#FFFFFF", 225),
                0.5,
            )
            goutte(74.8 - 1.6 * k, 54.6 + 0.5 * k, 0.66)

    # 1.5 -- Les matelots assoiffés --------------------------------------------

    def tete_levee(foulard):
        """Profil, bouche grande ouverte, langue tendue ; origine à la nuque."""
        peau, ombre, clair = "#EE9E7A", "#B8664E", "#FFC2A2"
        remplir(ruban([(-1.0, 1.6), (0, -3.0)], (2.6, 2.4)), ombre)
        face = trace(
            (-5.2, -6.0),
            (-5.4, -12.4, 0.6, -12.4),
            (4.6, -12.2, 4.8, -8.4),
            (7.4, -7.6, 7.0, -6.2),
            (6.4, -5.4, 4.8, -5.6),
            (5.4, -4.2),
            (2.4, -3.4),
            (4.6, -1.0),
            (3.4, 0.6, 1.0, 0.4),
            (-3.0, 0.2, -5.2, -6.0),
        )
        remplir(face, degrade(-5, 0, 7, 0, ombre, peau, clair))
        remplir(trace((5.2, -4.4), (1.2, -3.6), (4.2, -0.9)), "#7E1E2E")
        langue = ruban(
            lisser([(2.4, -2.8), (5.6, -2.4), (8.8, -3.4)], 6), (0.9, 1.15, 0.9)
        )
        remplir(langue, "#FF6E8E")
        ovale(8.8, -3.4, 0.9, 0.9, "#FF6E8E")
        ovale(3.0, -8.6, 1.3, 1.5, "#FFFFFF")
        ovale(3.6, -8.8, 0.75, 0.9, "#2A1A22")
        ligne(1.6, -10.8, 4.2, -10.6, "#5E3426", 0.6)
        ovale(6.4, -6.6, 1.0, 0.8, rgba("#FF4E3E", 150))
        ovale(-1.6, -6.4, 1.1, 1.5, clair)
        for k in range(6):  # barbe de trois jours
            ovale(-2.0 + 0.9 * k, -1.6 + 0.5 * (k % 2), 0.2, 0.2, "#7E4A3E")
        remplir(
            trace(
                (-5.6, -7.2),
                (-6.2, -13.6, 0.6, -13.6),
                (5.0, -13.4, 5.0, -10.4),
                (0, -11.0, -5.6, -7.2),
            ),
            foulard,
        )
        for px, py in ((-3.0, -10.6), (0, -12.0), (2.8, -12.0)):
            ovale(px, py, 0.5, 0.5, "#FFFFFF")
        remplir(
            trace((-5.4, -8.0), (-9.4, -8.6, -10.0, -5.4), (-7.6, -6.0, -5.4, -6.6)),
            foulard,
        )

    def marinier(l, h):
        """Tricot rayé, col en haut."""
        forme = trace(
            (-l, 0),
            (-l - 0.4, -h + 1.0, -0.6 * l, -h),
            (0.6 * l, -h),
            (l + 0.4, -h + 1.0, l, 0),
        )
        remplir(forme, "#FFFFFF")
        with decoupe(forme):
            for k in range(9):
                remplir(rect(-l - 1, -h + 0.6 + 2.0 * k, 2 * l + 2, 0.9), "#2E5E9E")
            painter.fillRect(QRectF(-l - 1, -h, 0.8 * l, h), rgba("#2E2E5E", 50))

    def matelot_a_genoux():
        """Sous l'arrosoir, mains jointes."""
        peau, clair = "#EE9E7A", "#FFC2A2"
        ovale(0, 0.8, 9, 1.4, rgba("#5E2E2A", 120))
        membre([(-2.0, -8.0), (4.6, -1.8), (-6.0, -0.4)], (3.4, 2.6, 1.6), "#C2A27E")
        remplir(trace((-6.0, -1.8), (-10.4, -2.4, -10.6, 0.4), (-6.0, 1.0)), peau)
        with repere(0, -7.0, 1, 4):
            marinier(4.8, 13)
        with repere(0.6, -20.4, 1.0, -58):
            tete_levee("#E22E36")
        membre(
            [(2.6, -16.6), (7.0, -10.4), (10.4, -15.6)],
            (2.1, 1.8, 1.2),
            degrade(2, 0, 11, 0, "#FFFFFF", "#DCE6F2"),
        )
        ovale(10.8, -16.6, 1.4, 1.7, clair)

    def matelot_couche():
        """Allongé sous le banc, la bouche sous le trou d'un pot."""
        peau, clair = "#EE9E7A", "#FFC2A2"
        ovale(9, 1.6, 17, 1.4, rgba("#5E2E2A", 120))
        membre([(14.0, -2.6), (20.0, -8.6), (24.0, -0.6)], (2.9, 2.3, 1.5), "#4E8E9E")
        membre([(14.0, -2.0), (22.0, -1.2), (27.0, -0.4)], (2.9, 2.2, 1.5), "#5EA2B2")
        ovale(27.6, -1.4, 1.3, 2.0, clair)
        ovale(25.0, -1.0, 1.9, 1.2, peau)
        with repere(14.6, -2.6, 1, -90):
            marinier(3.8, 12)
        with repere(2.0, -2.8, 0.86, -84):
            tete_levee("#F2B22E")
        membre([(6.0, -2.4), (9.0, 0.4), (13.0, -4.4)], (1.8, 1.5, 1.0), "#E2ECF6")
        ovale(13.2, -5.0, 1.4, 1.2, clair)

    def tonneau(x, y, e):
        """La barrique d'eau, renversée et vide."""
        with repere(x, y, e):
            ovale(0, 0.6, 9.4, 1.6, rgba("#5E2E2A", 120))
            remplir(
                trace(
                    (-7.0, -10.4),
                    (0, -12.6, 6.0, -10.6),
                    (6.0, 0),
                    (0, 1.8, -7.0, -0.4),
                ),
                degrade(0, -12, 0, 1, "#E2A25E", "#A8683E", "#7E4632"),
            )
            for px in (-4.4, 3.2):
                courbe(px, -11.4, px + 0.9, -5.6, px, 0.6, "#5E6276", 1.0)
            ovale(6.4, -5.3, 2.6, 5.4, "#C28A56")
            ovale(6.6, -5.3, 1.9, 4.5, "#3E2226")
            goutte(8.0, -0.6, 0.6)

    # 1.6 -- Frise et drapeau --------------------------------------------------

    def frise():
        """Feuilles et fruits de l'arbre à pain."""
        remplir(rect(-1, 92.9, 102, 8), degrade(0, 93, 0, 100, "#FFE27E", "#FFC93E"))
        c = 100 / 7
        for k in range(8):
            x = c * k
            for s in (-1, 1):
                feuille_lobee(x + 1.6 * s, 96.5, 90 - 90 * s, 6.6, "#1E8E4E")
            fruit(x, 96.5, 2.3)
        for k in range(7):
            x = c * (k + 0.5)
            remplir(
                trace((x, 94.2), (x + 1.1, 96.5), (x, 98.8), (x - 1.1, 96.5)), "#1E6EA8"
            )
        ligne(-1, 92.9, 101, 92.9, "#1E6E4E", 0.6)

    def drapeau():
        """Bleu, or et vert ; trois losanges disposés en V."""
        l, h = 18.9, 12.6
        with cadre_drapeau(l, h):
            painter.fillRect(QRectF(0, 0, l, h), QColor("#FCD116"))
            painter.fillRect(QRectF(0, 0, l / 4, h), QColor("#0072C6"))
            painter.fillRect(QRectF(0.75 * l, 0, l / 4 + 0.1, h), QColor("#009E60"))
            for x, y in ((-2.05, -1.0), (2.05, -1.0), (0, 2.2)):
                px, py = l / 2 + x, 0.5 * h + y
                remplir(
                    trace(
                        (px, py - 2.9), (px + 1.8, py), (px, py + 2.9), (px - 1.8, py)
                    ),
                    "#009E60",
                )

    # 1.7 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        soufriere()
        mer()
        navire()
        etagere()
        for x, graine in ((93.0, 3), (81.0, 2), (68.6, 1)):
            plant(x, 72.4, 0.98, graine)
        with repere(26.0, 90.0, 0.94):
            officier()
        arrosoir(47.4, 49.6)
        with repere(26.0, 90.0, 0.94):
            bras_a_l_arrosoir()
        jet()
        with repere(46.6, 90.4, 0.94):
            matelot_a_genoux()
        for x, y, r in (
            (50.4, 58.6, 0.9),
            (52.8, 60.8, 0.8),
            (71.6, 77.4, 0.8),
            (71.6, 81.0, 0.7),
        ):
            goutte(x, y, r)
        with repere(68.6, 90.0, 0.94):
            matelot_couche()
        tonneau(8.6, 90.6, 0.8)
        assombrir_bords("#5E2E3E", 50)
        frise()
        drapeau()
    finally:
        painter.restore()
