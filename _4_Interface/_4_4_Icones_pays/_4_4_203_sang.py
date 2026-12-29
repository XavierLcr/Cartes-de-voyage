################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.203 – Sang                                                               #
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


def draw_sang_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    Sang, ou Jadhang, dans la vallée de Nelang, en Himalaya : un escalier de bois accroché à la
    falaise y menait les marchands vers le Tibet, et le village mise aujourd'hui sur ses étoiles.
    Un marchand de sel se cramponne à la rambarde ; les bharals, eux, vont et viennent sur la
    paroi. Le premier arrivé au télescope découvre la constellation du Bélier : c'est tout lui.
    Rivière turquoise, cèdres déodars et village éclairé au fond de la gorge ; frise de laine
    tissée. Zone disputée : pas de drapeau.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (18.0, 50.0)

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

    def brume(y, h, couleur, alpha):
        """Voile horizontal, plus dense en bas."""
        painter.fillRect(
            QRectF(-1, y, 102, h),
            degrade(0, y, 0, y + h, rgba(couleur, 0), rgba(couleur, alpha)),
        )

    def corolle(
        x, y, r, n, angle, bord, coeur, forme=0.5, pointe=0.0, aplati=1.0, ecart=0.0
    ):
        """
        Fleur à n pétales : forme = largeur relative, pointe = 0 (rond) à 1 (aigu),
        ecart = décalage hélicoïdal des pétales.
        """
        painter.save()
        painter.translate(x, y)
        painter.scale(1, aplati)
        painter.rotate(angle)
        g = radial(0, 0, r, coeur, mix(coeur, bord, 0.55), bord, bord)
        w = r * forme
        for i in range(n):
            painter.save()
            painter.rotate(i * 360 / n)
            petale = trace(
                (0, 0),
                (
                    r * 0.25,
                    -w * 0.9,
                    r * (0.72 - 0.1 * pointe),
                    -w,
                    r * (1 - 0.02 * pointe),
                    -w * 0.34 * (1 - pointe),
                ),
                (r * (1.04 + 0.05 * pointe), 0, r, w * (0.42 * (1 - pointe) + ecart)),
                (r * (0.7 - 0.1 * pointe), w * (1 + ecart), r * 0.25, w * 0.9, 0, 0),
            )
            remplir(petale, g)
            if detail and r > 1.2:
                trait(petale, rgba(mix(bord, "#30102A", 0.45), 90), 0.05 + 0.02 * r)
                courbe(
                    r * 0.2,
                    0,
                    r * 0.5,
                    w * 0.12,
                    r * 0.85,
                    0,
                    rgba(mix(bord, "#30102A", 0.3), 70),
                    0.03 + 0.02 * r,
                )
            painter.restore()
        painter.restore()

    def assombrir_bords(couleur, alpha, x=52, y=46):
        bords = QRadialGradient(QPointF(x, y), 78)
        bords.setColorAt(0.6, rgba(couleur, 0))
        bords.setColorAt(1.0, rgba(couleur, alpha))
        painter.fillRect(QRectF(0, 0, 100, 100), QBrush(bords))

    # 1.2 -- Le ciel et le Bélier ----------------------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 66),
            degrade(
                0,
                0,
                0,
                62,
                "#061430",
                "#0B2E56",
                "#14607E",
                "#4EAAA6",
                "#D6E6B2",
                "#FFD89A",
            ),
        )
        alea = random.Random(203)
        for x, y, rx, ry, c, a in (
            (14, 40, 34, 10, "#7EE2D2", 60),
            (30, 12, 40, 12, "#3E8EC2", 70),
            (70, 8, 30, 12, "#5E7ED2", 60),
        ):
            halo(x, y, rx, ry, c, a)
        etoiles(260, 50, alea)
        for x, y, r in (
            (4.0, 6.0, 0.9),
            (43.6, 5.0, 0.8),
            (62.0, 5.2, 1.0),
            (75.6, 18.0, 0.8),
            (47.0, 38.0, 0.7),
            (3.0, 34.6, 0.7),
            (82.6, 5.0, 0.7),
        ):
            eclat(x, y, r)
        # Étoile filante
        remplir(
            trace((69.0, 12.6), (77.6, 8.0), (68.6, 13.4)),
            degrade(77, 8, 68.8, 13, rgba("#FFFFFF", 0), "#FFFFFF"),
        )
        ovale(68.8, 13.0, 0.5, 0.5, "#FFFFFF")

    def eclat(x, y, r, c="#FFF6D2"):
        """Étoile à quatre branches et son halo."""
        halo(x, y, 2.6 * r, 2.6 * r, c, 110)
        remplir(etoile(x, y, 1.7 * r, 0.16, 4, -90), c)
        ovale(x, y, 0.42 * r, 0.42 * r, "#FFFFFF")

    def belier():
        """La constellation, tournée vers le télescope."""
        corps = trace(
            (25.6, 11.8),
            (22.0, 14.8, 16.0, 14.0),
            (8.0, 12.6, 4.6, 16.0),
            (2.6, 18.6, 5.2, 21.6),
            (5.6, 25.0, 3.8, 29.4),
            (6.4, 29.4),
            (8.6, 25.0, 9.2, 21.6),
            (14.0, 23.0, 18.8, 21.8),
            (20.4, 25.0, 20.4, 29.4),
            (23.0, 29.4),
            (24.0, 25.0, 23.8, 21.0),
            (27.4, 19.0, 28.6, 14.6),
            (31.0, 15.4, 33.6, 14.0),
            (35.2, 12.6, 33.6, 11.0),
            (31.6, 7.6, 28.4, 7.0),
            (26.0, 7.6, 25.6, 11.8),
        )
        corne = ruban(
            lisser(
                [
                    (28.6, 7.4),
                    (25.6, 2.8),
                    (20.0, 2.0),
                    (16.6, 6.0),
                    (18.6, 10.2),
                    (22.0, 9.4),
                ],
                8,
            ),
            (1.7, 1.6, 1.4, 1.1, 0.8, 0.2),
        )
        halo(18, 15, 23, 18, "#7ED2F2", 70)
        for p in (corps, corne):
            remplir(
                p,
                degrade(
                    0,
                    2,
                    0,
                    30,
                    rgba("#CEF6FF", 105),
                    rgba("#7EC6F2", 62),
                    rgba("#7EC6F2", 14),
                ),
            )
        traits = (
            (
                (28.4, 7.2),
                (25.6, 2.8),
                (20.0, 2.0),
                (16.6, 6.0),
                (18.6, 10.2),
                (22.0, 9.4),
            ),
            ((28.4, 7.2), (33.8, 12.2), (28.6, 14.8), (23.8, 21.2), (21.6, 29.2)),
            (
                (28.4, 7.2),
                (25.4, 12.0),
                (14.0, 13.6),
                (4.4, 16.4),
                (7.4, 21.6),
                (5.0, 29.2),
            ),
            ((7.4, 21.6), (18.8, 21.8), (23.8, 21.2)),
            ((4.4, 16.4), (1.8, 14.8)),
        )
        for pts in traits:
            trait(trace(*pts, ferme=False), rgba("#E2FAFF", 210), 0.3)
        for pts in traits:
            for x, y in pts:
                ovale(x, y, 0.62, 0.62, "#FFFFFF")
        for x, y, r in (
            (28.4, 7.2, 1.6),
            (33.8, 12.2, 1.1),
            (20.0, 2.0, 1.1),
            (4.4, 16.4, 1.3),
            (23.8, 21.2, 0.9),
            (16.6, 6.0, 0.9),
            (5.0, 29.2, 0.8),
            (21.6, 29.2, 0.8),
        ):
            eclat(x, y, r)
        ovale(29.8, 10.4, 0.5, 0.5, "#FFFFFF")

    # 1.3 -- La vallée ---------------------------------------------------------

    def sommets():
        alea = random.Random(5290)
        remplir(
            trace(
                (-1, 62),
                (6, 50),
                (14, 53),
                (24, 45),
                (34, 50),
                (44, 46),
                (58, 54),
                (58, 70),
                (-1, 70),
            ),
            "#5E9EA8",
        )
        montagne(
            [
                (-4, 56),
                (4.0, 47.0),
                (9.0, 52.4),
                (17.0, 42.0),
                (23.0, 50.0),
                (31.6, 43.6),
                (37.4, 51.0),
                (44.6, 46.6),
                (56.0, 60.0),
            ],
            66,
            "#4E86A2",
            "#26527E",
            alea,
            ("#FFF2DA", "#7EB6CE"),
            53.0,
            0.8,
        )
        brume(50, 16, "#BEE2C2", 150)

    def cedre(x, y, h, sombre, moyen, clair, alea):
        """Cèdre déodar : étages plats, pointe penchée."""
        remplir(
            ruban([(x, y), (x + 0.01 * h, y - 0.96 * h)], (0.028 * h, 0.006 * h)),
            "#4E3A46",
        )
        masse, jour = QPainterPath(), QPainterPath()
        masse.setFillRule(Qt.FillRule.WindingFill)
        n = 9
        for k in range(n):
            t = k / (n - 1)
            yy = y - h * (0.14 + 0.8 * t)
            l = h * (0.27 * (1 - t) ** 0.85 + 0.035)
            for s in (-1, 1):
                b = l * alea.uniform(0.82, 1.12)
                masse.addPath(
                    trace(
                        (x, yy - 0.075 * h),
                        (x + 0.5 * b * s, yy - 0.035 * h, x + b * s, yy + 0.03 * h),
                        (x + 0.75 * b * s, yy + 0.045 * h),
                        (x + 0.6 * b * s, yy + 0.028 * h),
                        (x + 0.42 * b * s, yy + 0.055 * h),
                        (x + 0.24 * b * s, yy + 0.032 * h),
                        (x, yy + 0.05 * h),
                    )
                )
                if s < 0:
                    jour.addPath(
                        trace(
                            (x, yy - 0.07 * h),
                            (x - 0.5 * b, yy - 0.035 * h, x - b, yy + 0.028 * h),
                            (x - 0.5 * b, yy - 0.008 * h, x, yy - 0.02 * h),
                        )
                    )
        remplir(masse, degrade(x - 0.25 * h, 0, x + 0.25 * h, 0, moyen, sombre))
        remplir(jour, clair)

    def gorge():
        """Versant d'en face, terrasse du village, rivière tout au fond."""
        alea = random.Random(3727)
        # Rivière
        remplir(
            rect(-1, 60, 60, 36), degrade(0, 60, 0, 94, "#5E9E92", "#2E6A72", "#143A56")
        )
        axe = lisser(
            [
                (35.0, 60.2),
                (29.0, 63.4),
                (30.6, 66.8),
                (37.0, 71.4),
                (36.2, 78.0),
                (32.4, 86.0),
                (30.6, 99.0),
            ],
            9,
        )
        larg = (0.25, 0.8, 1.5, 2.7, 4.0, 5.8, 8.0)
        trait(ruban(axe, larg), "#CEEADA", 0.9)
        eau = ruban(axe, larg)
        remplir(eau, degrade(0, 62, 0, 94, "#D2F6E2", "#5EDCD2", "#1EA8BE", "#1282A8"))
        with decoupe(eau):
            lots = [QPainterPath(), QPainterPath(), QPainterPath()]
            for _ in range(nombre(130)):  # filets d'écume dans le courant
                i = alea.randint(2, len(axe) - 5)
                t = i / len(axe)
                l = (0.5 + 8.2 * t**1.7) * alea.uniform(-0.9, 0.9)
                pts = [
                    (axe[k][0] + l, axe[k][1] + 0.1 * l)
                    for k in (i, i + 1, i + 2 + int(1.6 * t))
                ]
                lot = lots[alea.randrange(2) if t < 0.55 else 2]
                lot.moveTo(*pts[0])
                lot.quadTo(*pts[1], *pts[2])
            trait(lots[0], rgba("#FFFFFF", 210), 0.26)
            trait(lots[1], rgba("#0E7A9E", 130), 0.26)
            trait(lots[2], rgba("#EAFFFA", 190), 0.42)
        # Versant de droite, qui ferme la vallée
        remplir(
            trace(
                (31.4, 61.8),
                (36, 57.2, 42, 58.4),
                (47, 57.0, 52, 58.0),
                (52, 84),
                (45, 84),
                (41.8, 74.0, 38.4, 68.6),
                (33.4, 65.6, 31.4, 61.8),
            ),
            degrade(32, 58, 48, 80, "#7EB292", "#3E7E7A", "#1E5268"),
        )
        # Versant du village
        versant = trace(
            (-1, 57.0),
            (6, 56.0, 12, 58.6),
            (22, 60.0, 31.0, 61.2),
            (26.4, 62.8, 27.0, 64.4),
            (27.8, 67.4, 31.6, 69.6),
            (35.4, 72.4, 32.6, 77.0),
            (27.0, 82.4, 24.0, 87.0),
            (22.6, 90.6, 23.0, 95),
            (-1, 95),
        )
        remplir(
            versant, degrade(0, 56, 0, 94, "#8EB692", "#4E8A7E", "#23586A", "#123A54")
        )
        with decoupe(versant):
            for y0, d, c in (
                (66.0, 0.0, "#6EA88A"),
                (70.4, 1.4, "#4E8E7E"),
                (75.6, 3.0, "#36746E"),
                (82.0, 4.0, "#265E66"),
            ):  # terrasses
                pts = lisser(
                    [
                        (-2 + 5 * k, y0 + 0.9 * math.sin(1.3 * k + d) + 0.10 * k)
                        for k in range(9)
                    ],
                    5,
                )
                remplir(trace((-2, 95), *pts, (38, 95)), rgba(c, 200))
                trait(trace(*pts, ferme=False), rgba("#D2E2AE", 130), 0.34)

    def maison(x, y, l, h, alea):
        """Maison de pierre et de cèdre, balcon et fenêtres allumées."""
        remplir(
            rect(x - l / 2, y - h, l, h),
            degrade(x - l / 2, 0, x + l / 2, 0, "#D2A67E", "#7E5A5E"),
        )
        remplir(
            rect(x - l / 2, y - 0.4 * h, l, 0.4 * h),
            degrade(x - l / 2, 0, x + l / 2, 0, "#C2BEB2", "#6E7286"),
        )
        ligne(x - 0.56 * l, y - 0.42 * h, x + 0.56 * l, y - 0.42 * h, "#5E3A3E", 0.3)
        for d in (-0.26, 0.24):
            halo(x + d * l, y - 0.68 * h, 0.34 * l, 0.36 * h, "#FFC25E", 150)
            remplir(
                rect(x + d * l - 0.1 * l, y - 0.84 * h, 0.2 * l, 0.3 * h), "#FFE28E"
            )
        remplir(rect(x - 0.08 * l, y - 0.34 * h, 0.18 * l, 0.34 * h), "#5E3A3E")
        remplir(
            trace(
                (x - 0.64 * l, y - 0.96 * h),
                (x - 0.4 * l, y - 1.5 * h),
                (x + 0.4 * l, y - 1.5 * h),
                (x + 0.64 * l, y - 0.96 * h),
            ),
            degrade(x - l / 2, 0, x + l / 2, 0, "#8E9EA8", "#46587A"),
        )
        if alea.random() < 0.6:  # filet de fumée
            for k in range(5):
                ovale(
                    x + 0.3 * l + 0.5 * math.sin(1.4 * k),
                    y - 1.7 * h - 1.0 * k,
                    0.34 + 0.12 * k,
                    0.4 + 0.12 * k,
                    rgba("#EAF6EE", 120 - 20 * k),
                )

    def village():
        alea = random.Random(14)
        for x, y, l, h in (
            (4.4, 62.4, 4.2, 3.0),
            (10.6, 63.4, 4.4, 3.1),
            (17.2, 64.6, 4.2, 3.0),
            (1.6, 67.2, 4.6, 3.3),
            (7.8, 68.0, 4.8, 3.4),
            (14.4, 69.0, 4.8, 3.4),
            (21.0, 69.8, 4.2, 3.0),
        ):
            maison(x, y, l, h, alea)

    def cedres():
        alea = random.Random(77)
        for x, y, h in (
            (25.0, 67.0, 7.0),
            (23.6, 74.6, 9.0),
            (18.8, 76.4, 10.0),
            (26.0, 80.0, 9.4),
            (39.6, 66.4, 6.4),
            (43.0, 69.8, 8.0),
            (13.0, 78.0, 10.4),
        ):
            cedre(x, y, h, "#164A56", "#2A6E66", "#6EB68A", alea)

    def premier_plan():
        alea = random.Random(21)
        for x, y, h in (
            (21.0, 95.0, 15.0),
            (14.6, 96.0, 20.0),
            (1.0, 97.0, 26.0),
            (8.6, 98.0, 23.0),
        ):
            cedre(x, y, h, "#0A2A42", "#144A56", "#3E8E7A", alea)

    # 1.4 -- La falaise et l'escalier ------------------------------------------

    def falaise():
        alea = random.Random(1500)
        paroi = trace(
            (36, 96),
            (39.4, 86),
            (43.6, 78),
            (43.0, 70),
            (47.6, 62),
            (48.6, 54.6),
            (45.6, 48.4),
            (43.4, 44.6),
            (42.4, 42.2),
            (79.0, 42.2),
            (79.6, 34.0),
            (83.4, 27.0),
            (84.0, 19.0),
            (89.0, 12.4),
            (91.0, 6.6),
            (101, 2.6),
            (101, 96),
        )
        remplir(
            paroi, degrade(40, 30, 100, 74, "#E2B08E", "#B67E72", "#7E5470", "#4E3A66")
        )
        with decoupe(paroi):
            for _ in range(46):  # dalles de granite, éclairées à gauche
                x, y = alea.uniform(38, 100), alea.uniform(4, 94)
                l, h = alea.uniform(3.0, 7.0), alea.uniform(5, 12)
                d = alea.uniform(-1.2, 1.2)
                remplir(
                    trace(
                        (x, y),
                        (x + 0.6 * l, y - 0.12 * h),
                        (x + 0.5 * l + d, y + h),
                        (x - 0.12 * l + d, y + 0.86 * h),
                    ),
                    rgba("#FFD2A8", alea.uniform(18, 52)),
                )
                remplir(
                    trace(
                        (x + 0.6 * l, y - 0.12 * h),
                        (x + l, y + 0.1 * h),
                        (x + 0.9 * l + d, y + 0.8 * h),
                        (x + 0.5 * l + d, y + h),
                    ),
                    rgba("#3E2A5E", alea.uniform(28, 66)),
                )
            for _ in range(16):  # fissures
                x, y = alea.uniform(40, 100), alea.uniform(6, 88)
                trait(
                    trace(
                        *zigzag(
                            x,
                            y,
                            x + alea.uniform(-3, 3),
                            y + alea.uniform(6, 13),
                            6,
                            0.5,
                            alea,
                        ),
                        ferme=False
                    ),
                    rgba("#3E264E", 150),
                    0.26,
                )
            for _ in range(nombre(70)):  # lichens
                x, y, r = (
                    alea.uniform(40, 100),
                    alea.uniform(6, 94),
                    alea.uniform(0.3, 0.9),
                )
                ovale(
                    x,
                    y,
                    r,
                    0.6 * r,
                    rgba(alea.choice(("#F2A24E", "#D2C27E", "#8EB68A")), 95),
                )
            painter.fillRect(
                QRectF(34, 60, 68, 36),
                degrade(0, 60, 0, 95, rgba("#141E46", 0), rgba("#141E46", 150)),
            )
        # Rebord du sommet
        remplir(
            trace(
                (41.8, 42.8),
                (42.4, 41.4),
                (60, 41.8),
                (79.6, 41.4),
                (79.6, 43.4),
                (62, 44.4),
                (46, 44.0),
            ),
            degrade(0, 41, 0, 44.6, "#FFE2BA", "#A8726A"),
        )

    def lampe(x, y, e=1.0):
        """Lanterne suspendue à une potence."""
        halo(x, y, 13 * e, 12 * e, "#FFB24E", 175)
        with repere(x, y, e):
            trait(
                trace((1.8, -4.6), (0.2, -4.6, 0, -2.0), ferme=False), "#3E2A3E", 0.45
            )
            ovale(1.8, -4.6, 0.55, 0.55, "#3E2A3E")
            remplir(trace((-1.3, -1.0), (0, -2.0), (1.3, -1.0)), "#3E2A3E")
            remplir(
                rect(-1.0, -1.0, 2.0, 2.5), degrade(0, -1, 0, 1.6, "#FFF6C2", "#FFC24E")
            )
            ovale(0, 0.4, 0.5, 0.8, "#FFFFFF")
            for dx in (-1.0, 1.0):
                ligne(dx, -1.0, dx, 1.5, "#3E2A3E", 0.3)
            remplir(rect(-1.3, 1.4, 2.6, 0.5), "#3E2A3E")

    def volee_de_marches(xa, ya, xb, yb, n):
        """Marches de cèdre, longerons et jambes de force fichées dans la roche."""
        dx, dy = (xb - xa) / n, (yb - ya) / n
        s = 1 if xb > xa else -1
        for k in range(1, n, 3):  # jambes de force
            x, y = xa + (k + 0.5) * dx, ya + (k + 0.5) * dy
            for e, c in ((1.3, "#3E2436"), (0.8, "#8E5A46")):
                ligne(x, y + 1.6, x + 2.2 * s, y + 7.4, c, e)
            ovale(x + 2.2 * s, y + 7.6, 0.9, 0.7, "#3E2436")
        for e, c, d in (
            (2.4, "#3E2436", 1.5),
            (1.5, "#8E5A46", 1.4),
            (0.5, "#D29A6A", 0.9),
        ):
            ligne(xa, ya + d, xb, yb + d, c, e)
        for k in range(n):
            x, y = xa + k * dx, ya + (k + 1) * dy
            remplir(
                trace(
                    (x, y),
                    (x + 1.12 * dx, y),
                    (x + 1.12 * dx, y - dy + 0.4),
                    (x, y - dy + 0.4),
                ),
                "#5E3646",
            )
            remplir(
                trace(
                    (x - 0.24 * s, y - 0.1),
                    (x + 1.18 * dx, y - 0.1),
                    (x + 1.18 * dx, y + 0.95),
                    (x - 0.24 * s, y + 0.95),
                ),
                degrade(0, y - 0.1, 0, y + 1, "#FFD29A", "#B67A52"),
            )
            ligne(
                x + 0.1 * dx,
                y + 0.42,
                x + 1.0 * dx,
                y + 0.42,
                rgba("#8E5642", 170),
                0.16,
            )

    def rambarde(xa, ya, xb, yb, n, h):
        """Côté vide."""
        for k in range(n + 1):
            t = k / n
            x, y = xa + (xb - xa) * t, ya + (yb - ya) * t
            ligne(x, y + 1.6, x, y - h - 0.6, "#3E2436", 1.35)
            ligne(x - 0.12, y + 1.6, x - 0.12, y - h - 0.6, "#C2865E", 0.8)
        for d, e in ((h, 1.4), (0.52 * h, 1.0)):
            ligne(xa, ya - d, xb, yb - d, "#3E2436", e)
            ligne(xa, ya - d - 0.12, xb, yb - d - 0.12, "#E2A876", 0.6 * e)

    def fanions(points):
        """Drapeaux de prière tendus au vent."""
        axe = lisser(points, 12)
        trait(trace(*axe, ferme=False), "#F2E2CE", 0.22)
        couleurs = ("#3E8EE2", "#FFFFFF", "#E2464E", "#3EB276", "#FFD24E")
        k = 0
        for i in range(2, len(axe) - 2, 4):
            x, y = axe[i]
            c = couleurs[k % 5]
            remplir(
                trace(
                    (x - 0.95, y),
                    (x + 0.95, y + 0.1),
                    (x + 1.25, y + 1.4, x + 0.9, y + 2.7),
                    (x, y + 2.3, x - 1.0, y + 2.6),
                    (x - 0.7, y + 1.3, x - 0.95, y),
                ),
                degrade(x - 1, 0, x + 1.2, 0, c, mix(c, "#1E1E5E", 0.25)),
            )
            k += 1

    # 1.5 -- Les bharals -------------------------------------------------------

    def membre(points, largeurs, couleur):
        """Bras ou jambe, articulation arrondie."""
        p = ruban(lisser(points, 8), largeurs)
        p.addEllipse(QPointF(*points[0]), largeurs[0], largeurs[0])
        p.setFillRule(Qt.FillRule.WindingFill)
        remplir(p, couleur)

    POIL = ("#E2DEE2", "#A8A8BC", "#6E6E8E")

    def patte(points, fonce=False):
        clair = "#C2BECC" if fonce else "#FFFAF2"
        membre(
            [*points[:2], (points[2][0], points[2][1] - 0.7)],
            (1.75, 0.95, 0.7),
            degrade(points[0][0] - 1.4, 0, points[0][0] + 1.4, 0, "#8E8EA6", clair),
        )
        (xa, ya), (xb, yb) = points[1], points[2]
        ligne(xa - 0.35, ya - 0.8, xb - 0.25, yb - 0.8, "#3A3650", 0.55)
        remplir(
            trace(
                (xb - 1.05, yb + 0.1),
                (xb - 0.8, yb - 1.1),
                (xb + 0.8, yb - 1.1),
                (xb + 0.95, yb + 0.1),
            ),
            "#2E2A3E",
        )

    def corps_bharal(pattes):
        """Corps de profil, tourné à gauche, sabots à la hauteur 0."""
        for p in pattes[:2]:
            patte(p, True)
        remplir(
            trace((6.8, -10.8), (9.4, -11.6, 9.8, -8.6), (8.6, -8.2, 7.2, -8.8)),
            "#3A3650",
        )
        corps = trace(
            (-6.0, -11.4),
            (-1.6, -12.6, 3.0, -11.9),
            (7.6, -11.6, 8.0, -7.6),
            (7.8, -5.2, 5.4, -4.8),
            (0, -3.8, -4.8, -4.6),
            (-8.0, -5.6, -7.6, -8.8),
            (-7.4, -10.6, -6.0, -11.4),
        )
        remplir(corps, degrade(0, -12.4, 0, -4, *POIL))
        remplir(
            trace(
                (-5.0, -4.9),
                (0, -5.9, 5.6, -5.2),
                (4.0, -4.3, 0, -4.1),
                (-3.0, -4.2, -5.0, -4.9),
            ),
            "#FFFAF2",
        )
        trait(trace((-5.8, -5.5), (0, -6.7, 6.2, -5.8), ferme=False), "#3A3650", 0.75)
        ovale(7.0, -8.0, 1.2, 1.7, "#FFFAF2")
        for p in pattes[2:]:
            patte(p)

    def corne(points, largeurs):
        axe = lisser(points, 7)
        p = ruban(axe, largeurs)
        p.addEllipse(QPointF(*points[0]), largeurs[0], largeurs[0])
        p.setFillRule(Qt.FillRule.WindingFill)
        remplir(
            p,
            degrade(
                points[0][0],
                points[0][1],
                points[-1][0],
                points[-1][1],
                "#F2CE9A",
                "#C2925E",
                "#7E5A4E",
            ),
        )
        for i in range(2, len(axe) - 3, 3):
            (xa, ya), (xb, yb) = axe[i - 1], axe[i + 1]
            d = math.hypot(xb - xa, yb - ya) or 1
            l = largeurs[0] * (1 - 0.72 * i / len(axe)) * 0.86
            nx, ny = -(yb - ya) / d * l, (xb - xa) / d * l
            ligne(
                axe[i][0] - nx,
                axe[i][1] - ny,
                axe[i][0] + nx,
                axe[i][1] + ny,
                rgba("#7E4E3E", 170),
                0.26,
            )

    def tete_bharal(regard, petit=False):
        """Tête de profil tournée à gauche, origine à la base des cornes."""
        if petit:
            corne([(0.9, -0.5), (1.5, -1.9), (2.4, -2.6)], (0.6, 0.45, 0.15))
        else:
            corne(
                [(1.4, -0.4), (3.4, -4.6), (8.0, -4.6), (9.2, -0.8)],
                (1.35, 1.2, 0.9, 0.2),
            )
        remplir(
            trace((1.6, 0.6), (4.2, -1.0, 6.0, 0.8), (4.6, 2.4, 1.8, 2.0)),
            degrade(0, 0, 0, 2.2, POIL[1], POIL[2]),
        )
        remplir(
            trace((2.4, 0.8), (4.0, 0.0, 5.2, 0.9), (4.0, 1.7, 2.4, 1.6)), "#F2B2B6"
        )
        tete = trace(
            (1.8, -0.8),
            (-0.6, -1.9, -2.6, -0.2),
            (-4.4, 2.0, -6.4, 3.6),
            (-7.6, 4.8, -6.6, 6.0),
            (-5.2, 7.0, -3.4, 6.2),
            (-0.6, 5.6, 1.6, 4.6),
            (3.2, 2.0, 1.8, -0.8),
        )
        remplir(tete, degrade(-5, 0, 2, 5, POIL[0], POIL[1]))
        remplir(
            trace(
                (-0.8, -1.4),
                (-2.0, -1.0, -2.6, -0.2),
                (-4.4, 2.0, -6.4, 3.6),
                (-7.3, 4.4, -7.0, 5.2),
                (-5.0, 4.6, -3.4, 2.8),
                (-1.6, 1.0, -0.8, -1.4),
            ),
            "#4A4560",
        )
        remplir(
            trace(
                (-7.0, 4.2),
                (-7.4, 5.4, -6.4, 6.1),
                (-5.0, 6.9, -3.6, 6.2),
                (-4.4, 5.0, -5.4, 4.4),
            ),
            "#FFFAF2",
        )
        ovale(-6.6, 4.6, 0.34, 0.26, "#2E2438")
        if not petit:
            corne(
                [(0.2, -0.9), (0.6, -5.8), (5.4, -7.6), (9.0, -5.2), (9.4, -2.8)],
                (1.55, 1.45, 1.2, 0.8, 0.15),
            )
        else:
            corne([(-0.2, -1.0), (0.0, -2.5), (0.8, -3.6)], (0.65, 0.5, 0.15))
        if regard == "ouvert":
            ovale(-1.2, 1.7, 1.15, 1.25, "#FFFFFF")
            ovale(-1.6, 1.9, 0.68, 0.8, "#2A1E2E")
            ovale(-1.8, 1.6, 0.22, 0.24, "#FFFFFF")
            courbe(-2.5, 0.0, -1.2, -0.9, 0.2, 0.1, "#3A3650", 0.42)
        else:
            courbe(-2.4, 1.7, -1.2, 2.8, 0.1, 1.5, "#2A1E2E", 0.55)
            ovale(-1.4, 3.6, 1.0, 0.55, rgba("#F28E8E", 120))

    def cou(points, largeurs):
        membre(
            points,
            largeurs,
            degrade(
                points[0][0] - 3,
                points[0][1],
                points[0][0] + 4,
                points[0][1],
                "#4A4560",
                POIL[1],
                POIL[0],
            ),
        )

    def astronome():
        """Il se reconnaît dans les étoiles."""
        corps_bharal(
            (
                ((-4.2, -6), (-4.6, -3), (-4.0, 0)),
                ((6.6, -6.6), (7.6, -3.4), (7.0, 0)),
                ((-6.0, -6.4), (-6.6, -3.2), (-6.4, 0)),
                ((5.0, -7.0), (6.0, -3.4), (4.8, 0)),
            )
        )
        cou([(-4.6, -9.0), (-7.0, -12.0), (-8.2, -14.6)], (3.4, 2.8, 2.2))
        with repere(-8.6, -17.0, 1.0, 14):
            tete_bharal("clos")
            remplir(
                trace(
                    (-5.6, 5.0),
                    (-4.2, 5.7, -2.6, 4.8),
                    (-2.8, 6.9, -4.4, 6.9),
                    (-5.4, 6.6, -5.6, 5.0),
                ),
                "#8E2E46",
            )
            ovale(-4.0, 6.4, 0.8, 0.4, "#FF8E9E")

    def telescope():
        """Lunette de laiton sur trépied de bois."""
        for x in (-4.6, 4.8, 0.6):
            ligne(0, 0, x, 18.6, "#3E2436", 1.3)
            ligne(-0.1, 0, x - 0.1, 18.4, "#D2966A", 0.75)
        ligne(-2.4, 9.8, 2.6, 9.8, "#C2865E", 0.6)
        ovale(0, 0, 1.6, 1.6, "#8E5A3E")
        with repere(0, -1.2, 1, 27):
            remplir(
                rect(-13.0, -2.0, 15.6, 4.0),
                degrade(0, -2, 0, 2, "#FFF2B2", "#F2BE4E", "#A8662E"),
            )
            remplir(
                rect(-15.6, -2.7, 4.6, 5.4),
                degrade(0, -2.7, 0, 2.7, "#FFFAE2", "#E2A83E", "#8E4E2E"),
            )
            ovale(-15.6, 0, 0.8, 2.7, "#9EE2F6")
            ovale(-15.7, -0.6, 0.3, 1.3, "#FFFFFF")
            remplir(
                rect(2.6, -1.4, 3.2, 2.8),
                degrade(0, -1.4, 0, 1.4, "#FFE28E", "#C2823E", "#7E4A2E"),
            )
            remplir(rect(5.6, -1.1, 1.5, 2.2), "#2E2438")
            for x in (-10.9, -4.6, 2.4):
                remplir(
                    rect(x, -2.3, 0.8, 4.6),
                    degrade(0, -2.3, 0, 2.3, "#FFFAE2", "#C2823E", "#7E4A2E"),
                )
            remplir(
                rect(-6.0, -4.0, 6.0, 1.3),
                degrade(0, -4, 0, -2.7, "#FFF2B2", "#B2743E"),
            )

    def grimpeur():
        """Les quatre sabots sur un caillou, une fleur au bec."""
        corps_bharal(
            (
                ((-3.4, -6), (-3.4, -3), (-1.0, 0)),
                ((5.4, -6.6), (5.4, -3.2), (1.9, 0)),
                ((-5.0, -6.4), (-4.8, -3.0), (-2.2, 0)),
                ((4.2, -7.0), (4.0, -3.2), (0.6, 0)),
            )
        )
        cou([(-4.6, -9.0), (-7.4, -11.2), (-9.0, -13.2)], (3.4, 2.8, 2.2))
        with repere(-9.4, -15.4, 1.0, -6):
            ligne(-5.6, 5.8, -9.6, 5.0, "#5E9E56", 0.4)
            corolle(-9.8, 5.0, 1.5, 6, 0, "#FFD24E", "#FF9A3E", 0.5)
            tete_bharal("ouvert")
            courbe(-6.0, 5.6, -4.6, 6.2, -3.0, 5.0, "#4A3A4E", 0.36)

    def cabri():
        """Le petit lèche le sel."""
        corps_bharal(
            (
                ((-4.2, -6), (-4.6, -4), (-5.0, -2.4)),
                ((6.6, -6.6), (7.4, -3.4), (6.8, 0)),
                ((-6.0, -6.4), (-6.8, -4.4), (-7.0, -2.4)),
                ((5.0, -7.0), (5.8, -3.4), (4.6, 0)),
            )
        )
        cou([(-4.8, -8.8), (-6.4, -11.4), (-7.2, -13.6)], (3.0, 2.6, 2.2))
        with repere(-7.2, -15.6, 1.2, 30):
            remplir(
                trace((-6.0, 4.6), (-8.4, 4.0, -9.0, 5.0), (-8.8, 6.2, -6.0, 6.0)),
                "#FF7E92",
            )
            tete_bharal("clos", True)

    # 1.6 -- Le marchand de sel ------------------------------------------------

    def marchand():
        """Cramponné à son poteau. Tourné vers la droite, pieds à la hauteur 0."""
        # Hotte : sacs de sel et couverture roulée
        remplir(
            trace(
                (-3.0, -17.4),
                (-9.6, -17.8, -10.4, -12.0),
                (-10.8, -6.4, -7.0, -5.0),
                (-3.6, -4.6, -2.0, -7.0),
            ),
            degrade(-10, 0, -2, 0, "#FFFFFF", "#F2E6DA", "#C2A8A8"),
        )
        for y in (-14.6, -8.6):
            courbe(-10.2, y, -6.4, y + 1.6, -2.4, y, "#A8623E", 0.6)
        courbe(-6.6, -17.6, -7.4, -11, -6.4, -5.0, "#A8623E", 0.6)
        with repere(-6.0, -18.6, 1, -4):
            remplir(
                rect(-4.4, -1.5, 8.6, 3.0),
                degrade(0, -1.5, 0, 1.5, "#F2686E", "#A82E4E"),
            )
            for x in (-2.6, 0, 2.4):
                remplir(rect(x - 0.4, -1.5, 0.8, 3.0), "#FFD24E")
            ovale(-4.4, 0, 0.8, 1.5, "#FFB2A2")
        for x, y in (
            (-8.4, -4.6),
            (-7.0, -4.0),
            (-9.6, -4.0),
            (-7.8, -3.0),
            (-9.0, -2.4),
            (-6.4, -2.8),
            (-7.4, -1.6),
            (-8.6, -0.8),
        ):
            ovale(x, y, 0.27, 0.27, "#FFFFFF")  # le sel s'échappe
        # Genoux qui s'entrechoquent
        for pts in (
            [(-1.6, -6.6), (0.6, -3.6), (-1.8, -0.8)],
            [(1.8, -6.6), (0.9, -3.4), (2.8, -0.8)],
        ):
            membre(pts, (1.9, 1.35, 1.1), "#E2D2C2")
        for x in (-1.6, 3.0):
            remplir(
                trace(
                    (x - 1.4, 0),
                    (x - 1.3, -2.4),
                    (x + 1.0, -2.4),
                    (x + 1.2, -1.2, x + 2.4, -0.9),
                    (x + 2.4, 0),
                ),
                "#7E3A3E",
            )
            ligne(x - 1.3, -2.2, x + 1.0, -2.2, "#FFC24E", 0.5)
        for s in (-1, 1):
            for k in range(2):
                courbe(
                    s * (4.4 + 0.9 * k) + 0.6,
                    -5.0,
                    s * (5.2 + 0.9 * k) + 0.6,
                    -3.6,
                    s * (4.4 + 0.9 * k) + 0.6,
                    -2.2,
                    rgba("#FFFFFF", 200),
                    0.32,
                )
        # Manteau de laine
        remplir(
            trace(
                (-2.6, -14.6),
                (0, -15.6, 2.8, -14.4),
                (4.4, -10.4, 4.8, -5.6),
                (0.8, -4.6, -4.0, -5.6),
                (-4.0, -10.4, -2.6, -14.6),
            ),
            degrade(-4, 0, 5, 0, "#1E5E8E", "#3E9EC2", "#5EC2D2"),
        )
        remplir(
            trace(
                (-3.7, -10.0),
                (0.4, -9.0, 4.2, -10.0),
                (4.5, -8.2),
                (0.4, -7.2, -4.0, -8.2),
            ),
            "#F2A23E",
        )
        trait(trace((0.6, -15.0), (2.0, -12.0, 0.8, -9.4), ferme=False), "#F2E6CE", 0.7)
        trait(trace((-3.9, -6.0), (0.6, -5.0, 4.7, -6.0), ferme=False), "#F2E6CE", 0.8)
        trait(
            trace((-2.2, -14.4), (-3.6, -11.6, -3.4, -9.8), ferme=False), "#A8623E", 0.8
        )
        # Tête
        with repere(0.8, -19.0, 1, 8):
            ovale(-3.4, 0.2, 0.9, 1.2, "#C27E56")
            remplir(
                trace((-3.4, -1.6), (-3.8, 3.8, 0.2, 4.4), (4.0, 4.2, 3.7, -1.6)),
                degrade(-4, 0, 4, 0, "#C2825A", "#EAB284", "#F6C696"),
            )
            remplir(
                trace((-3.9, -1.6), (-4.0, -5.8, 0, -5.9), (4.0, -5.8, 4.1, -1.6)),
                degrade(-4, 0, 4, 0, "#8E8696", "#D2CCCE"),
            )
            remplir(
                trace(
                    (-4.1, -1.2),
                    (-4.0, -3.4),
                    (0, -4.0, 4.1, -3.4),
                    (4.2, -1.2),
                    (0, -1.9, -4.1, -1.2),
                ),
                degrade(-4, 0, 4, 0, "#1E7E56", "#3EC27E"),
            )
            ligne(-4.0, -3.5, 4.1, -3.5, "#E2464E", 0.4)
            for x, r in ((-0.7, 1.3), (2.2, 1.25)):
                ovale(x, 0.4, r + 0.14, 1.12 * r + 0.14, "#7E4A3E")
                ovale(x, 0.4, r, 1.12 * r, "#FFFFFF")
                ovale(x + 0.2, 1.0, 0.5, 0.56, "#2A1A2E")
                ovale(x + 0.06, 0.8, 0.16, 0.16, "#FFFFFF")
            remplir(
                trace((0.5, 1.4), (1.5, 2.2, 0.9, 2.5), (0.2, 2.5, 0.5, 1.4)), "#C27E56"
            )
            bouche = trace(
                (-0.8, 2.9),
                (0.8, 2.5, 2.4, 2.9),
                (2.6, 3.9, 0.8, 3.9),
                (-1.0, 3.9, -0.8, 2.9),
            )
            remplir(bouche, "#FFFFFF")
            trait(bouche, "#7E2E3E", 0.3)
            for x in (0.0, 0.8, 1.6):
                ligne(x, 2.7, x, 3.9, "#7E2E3E", 0.2)
            for x, y in ((-4.8, -2.6), (5.0, -1.8), (-5.2, 0.8)):  # sueurs froides
                remplir(
                    trace(
                        (x, y - 1.3),
                        (x + 0.9, y + 0.3, x, y + 0.5),
                        (x - 0.9, y + 0.3, x, y - 1.3),
                    ),
                    "#9EE6FF",
                )

    def bras():
        """Par-dessus la main courante, qu'il ne lâcherait pour rien au monde."""
        for a, b, c in (
            ((-2.0, -13.0), (0.2, -9.2), (3.0, -9.0)),
            ((2.6, -13.4), (5.6, -13.8), (7.4, -11.6)),
        ):
            membre(
                [a, b, c], (1.7, 1.5, 1.2), degrade(-2, 0, 7, 0, "#2E7EAA", "#5EBAD2")
            )
        for x, y in ((3.6, -9.2), (7.6, -11.4)):
            ovale(x - 0.2, y - 0.2, 1.55, 1.35, "#EAB284")
            for k in range(4):
                ligne(
                    x - 1.1 + 0.62 * k,
                    y - 0.6 - 0.12 * k,
                    x - 0.9 + 0.62 * k,
                    y + 0.9 - 0.12 * k,
                    rgba("#8E4E3E", 180),
                    0.24,
                )

    # 1.7 -- Frise -------------------------------------------------------------

    def frise():
        """Laine tissée : étoiles et cornes de bélier."""
        remplir(rect(-1, 92.9, 102, 8), "#16305E")
        for y in (93.6, 99.5):
            ligne(-1, y, 101, y, "#F2A23E", 0.5)
        pas = 100 / 6
        for k in range(7):
            x = pas * k
            for r, c in ((2.7, "#E2464E"), (1.8, "#FFF2D6")):
                for a in (0, 45):
                    with repere(x, 96.55, 1, a):
                        remplir(rect(-0.74 * r, -0.74 * r, 1.48 * r, 1.48 * r), c)
            remplir(etoile(x, 96.55, 1.5, 0.5, 8), "#16305E")
            m = x + pas / 2
            remplir(
                trace((m, 98.8), (m + 0.9, 96.4), (m, 94.6), (m - 0.9, 96.4)), "#3EB2A2"
            )
            for s in (-1, 1):  # cornes enroulées
                spire = [
                    (
                        m
                        + s
                        * (0.8 + 2.0 + (2.2 - 0.17 * j) * math.cos(math.pi - 0.62 * j)),
                        96.5 - (2.1 - 0.17 * j) * math.sin(0.62 * j) + 0.2,
                    )
                    for j in range(12)
                ]
                trait(trace(*lisser(spire, 3), ferme=False), "#FFF2D6", 0.62)
        ligne(-1, 92.9, 101, 92.9, "#F2A23E", 0.7)

    # 1.8 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        with repere(1.6, 4.6, 0.98):
            belier()
        sommets()
        gorge()
        village()
        cedres()
        falaise()
        alea_cedres = random.Random(9)
        for x, y, h in ((96.4, 5.0, 11.0), (88.0, 14.0, 9.0), (82.0, 30.0, 8.0)):
            cedre(x, y, h, "#164A56", "#2A6E66", "#6EB68A", alea_cedres)
        volee_de_marches(98.0, 60.4, 79.0, 42.4, 9)
        rambarde(97.0, 58.4, 79.6, 41.4, 4, 6.4)
        fanions([(80.6, 34.0), (87.0, 38.6), (94.0, 38.0), (101.0, 33.0)])
        with repere(52.6, 23.6):
            telescope()
        with repere(71.2, 42.0, 1.0):
            astronome()
        halo(54.8, 63.0, 8, 3, "#2A1A3E", 120)
        remplir(
            trace(
                (49.4, 61.8),
                (51.8, 60.6),
                (58.4, 60.8),
                (59.8, 62.2),
                (57.4, 65.2),
                (52.8, 65.6),
            ),
            degrade(49, 60, 60, 65, "#FFDCB2", "#A8726A", "#5E3E5E"),
        )
        with repere(54.6, 61.0, 0.86, 0, -1):
            grimpeur()
        lampe(52.0, 75.4)
        lampe(93.0, 48.6, 0.9)
        lampe(76.4, 82.0, 0.9)
        volee_de_marches(37.0, 96.0, 101.0, 59.6, 16)
        with repere(65.3, 78.0, 0.73, -20, -1):
            cabri()
        with repere(83.6, 69.4, 0.98):
            marchand()
        rambarde(38.6, 95.6, 102.0, 59.5, 7, 7.6)
        with repere(83.6, 69.4, 0.98):
            bras()
        premier_plan()
        for x, y, h in ((87.0, 97.0, 13.0), (95.6, 98.0, 20.0)):
            cedre(x, y, h, "#0A2A42", "#144A56", "#3E8E7A", alea_cedres)
        assombrir_bords("#050E28", 90, 56, 48)
        frise()
    finally:
        painter.restore()
