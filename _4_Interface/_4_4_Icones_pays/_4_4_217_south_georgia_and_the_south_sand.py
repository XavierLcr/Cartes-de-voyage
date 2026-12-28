################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.217 – Géorgie du Sud-et-les Îles Sandwich du Sud                         #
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


def draw_south_georgia_and_the_south_sand_icon(
    painter: QPainter, centre: QPointF, taille: float
):
    """
    Mai 1916 : partis chercher du secours, Shackleton, Worsley et Crean traversent l'île à pied et,
    surpris par la nuit, dévalent la montagne assis sur leur corde enroulée. Le jury de manchots royaux
    apprécie, une otarie aussi. En bas, la station baleinière et son église ; frise en cordage.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (74.0, 18.0)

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

    def bouffees(liste, vif, chaud, ombre):
        """Nuage : silhouette à l'ombre, puis volutes gagnées par la lumière."""
        silhouette = QPainterPath()
        silhouette.setFillRule(Qt.FillRule.WindingFill)
        for x, y, r in liste:
            silhouette.addEllipse(QPointF(x, y), r, r * 0.86)
        remplir(silhouette, ombre)
        with decoupe(silhouette):
            for decalage, rayon, couleur, alpha in (
                (0.22, 1.0, chaud, 175),
                (0.46, 0.6, vif, 190),
            ):
                for x, y, r in liste:
                    ux, uy = vers_soleil(x, y)
                    cx, cy = x + ux * r * decalage, y + (uy * 0.6 - 0.4) * r * decalage
                    g = QRadialGradient(QPointF(cx, cy), r * rayon)
                    g.setColorAt(0, rgba(couleur, alpha))
                    g.setColorAt(0.55, rgba(couleur, alpha * 0.72))
                    g.setColorAt(1, rgba(couleur, 0))
                    ovale(cx, cy, r * rayon, r * rayon, g)
            zone = silhouette.boundingRect()
            painter.fillRect(
                zone,
                degrade(
                    0,
                    zone.top(),
                    0,
                    zone.bottom(),
                    rgba(ombre, 0),
                    rgba(ombre, 30),
                    rgba(ombre, 160),
                ),
            )

    def nuage(x, y, l, h, vif, chaud, ombre, alea, n=26):
        """Cumulus à base plate, de demi-largeur l et de hauteur h."""
        n = n if detail else n // 2
        m = max(7, int(5 * l / h) + 2)
        liste = []
        for i in range(m):  # socle continu
            t = -0.88 + 1.76 * i / (m - 1)
            liste.append(
                (
                    x + t * l,
                    y - (0.05 + 0.08 * alea.random()) * h,
                    0.22 + h * (0.07 + 0.36 * (1 - t * t)),
                )
            )
        for _ in range(n):  # bourgeons
            t = max(-0.8, min(0.8, alea.gauss(0, 0.36)))
            k = 1 - t * t
            liste.append(
                (
                    x + t * l,
                    y - alea.uniform(0.1, 0.9) * h * k**1.6,
                    0.35 + h * alea.uniform(0.26, 0.5) * k,
                )
            )
        liste.sort(key=lambda b: b[1] + b[2] * 0.4)
        bouffees(liste, vif, chaud, ombre)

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

    def union_jack(l, h, bleu="#012169", rouge="#C8102E"):
        """Drapeau britannique dans le rectangle (0, 0, l, h)."""

        def barre(x1, y1, x2, y2, couleur, epaisseur):
            painter.strokePath(
                trace((x1, y1), (x2, y2), ferme=False),
                QPen(
                    QColor(couleur),
                    epaisseur,
                    Qt.PenStyle.SolidLine,
                    Qt.PenCapStyle.FlatCap,
                ),
            )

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
            triangles.addPath(trace((l / 2, h / 2), a, b))
        with decoupe(triangles):
            for y1, y2 in ((0, h), (h, 0)):
                barre(0, y1, l, y2, rouge, h * 0.133)
        for couleur, e in (("#FFFFFF", h / 3), (rouge, h / 5)):
            barre(l / 2, 0, l / 2, h, couleur, e)
            barre(0, h / 2, l, h / 2, couleur, e)
        painter.restore()

    def assombrir_bords(couleur, alpha, x=52, y=46):
        bords = QRadialGradient(QPointF(x, y), 78)
        bords.setColorAt(0.6, rgba(couleur, 0))
        bords.setColorAt(1.0, rgba(couleur, alpha))
        painter.fillRect(QRectF(0, 0, 100, 100), QBrush(bords))

    # 1.2 -- Clair de lune sur les Allardyce -----------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 60),
            degrade(0, 0, 0, 52, "#0E1A4A", "#1E4A8E", "#4E92C2", "#C2E2E6"),
        )
        alea = random.Random(1916)
        etoiles(230, 40, alea)
        x, y = SOLEIL
        rayons(x, y, 18, 90, "#E2F6FF", 26)
        halo(x, y, 27, 25, "#D2F2FF", 190)
        ovale(
            x, y, 7.4, 7.4, radial(x - 2, y - 2.4, 11, "#FFFFFF", "#FFFBE2", "#D2E2EA")
        )
        for dx, dy, r in (
            (-2.4, -1.4, 1.7),
            (1.8, 1.2, 2.1),
            (-1.0, 3.2, 1.1),
            (3.2, -2.8, 1.0),
            (-4.2, 1.8, 0.8),
        ):
            ovale(x + dx, y + dy, r, 0.92 * r, rgba("#A2BECE", 90))
        for cx, cy, l, h in ((92.0, 26.0, 7.0, 1.8), (57.0, 25.0, 6.4, 1.6)):
            nuage(cx, cy, l, h, "#FFFFFF", "#D2E6F2", "#5E86B2", alea, 18)

    def sommets():
        alea = random.Random(2934)
        montagne(
            [
                (22, 40),
                (32, 27),
                (38, 32),
                (47, 22.4),
                (53, 28),
                (59, 24.4),
                (66, 34.6),
                (74, 31.0),
                (81, 35.6),
                (90, 29.0),
                (97, 34.4),
                (106, 28.6),
            ],
            49,
            "#8EB2D2",
            "#3E5E96",
            alea,
            ("#FFFFFF", "#8EB6DE"),
            45.0,
            1.0,
        )
        brume(38, 11, "#D2EEF6", 150)

    def crique():
        """Baie, station baleinière et église norvégienne."""
        alea = random.Random(1913)
        remplir(
            rect(-1, 47.4, 102, 40),
            degrade(0, 47.4, 0, 76, "#5E9EC2", "#1E5E8E", "#0E3E6E"),
        )
        vagues(48, 74, ("#CFF2FF", "#0E3A6A", "#5EA8CE"), alea, 170, 46, 102)
        reflets(74, 48.4, 74, ("#FFFFFF", "#E2F6F2"), alea, 110, 1.1)
        remplir(
            trace(
                (60, 51.6),
                (68, 47.6, 78, 47.2),
                (90, 46.6, 102, 47.6),
                (102, 53.8),
                (88, 52.4, 78, 53.4),
                (68, 53.6, 60, 51.6),
            ),
            degrade(0, 47, 0, 54, "#FFFFFF", "#A2CAE6"),
        )
        for x, l, h in (
            (66.4, 4.6, 2.2),
            (72.0, 5.4, 2.8),
            (92.6, 5.0, 2.6),
            (97.4, 5.0, 2.2),
        ):  # hangars rouille
            remplir(
                rect(x, 50.6 - h, l, h), degrade(x, 0, x + l, 0, "#8E3E3A", "#D2664A")
            )
            remplir(
                trace(
                    (x - 0.4, 50.7 - h),
                    (x + 0.5 * l, 48.9 - h),
                    (x + l + 0.4, 50.7 - h),
                ),
                "#F2FBFF",
            )
            for k in range(3):
                px = x + l * (0.2 + 0.3 * k)
                halo(px, 50.6 - 0.45 * h, 0.9, 0.9, "#FFD25E", 200)
                remplir(rect(px - 0.34, 50.6 - 0.7 * h, 0.68, 0.9), "#FFE28E")
        for k in range(6):
            halo(
                75.6 + 0.8 * k,
                46.0 - 1.4 * k,
                0.9 + 0.32 * k,
                0.8 + 0.26 * k,
                "#D2DEEA",
                150 - 18 * k,
            )
        # Église
        x = 84.4
        remplir(
            rect(x - 1.6, 44.4, 7.6, 6.6),
            degrade(x - 1.6, 0, x + 6, 0, "#FFFFFF", "#C2D6EA"),
        )
        remplir(
            trace((x - 2.0, 44.8), (x + 0.4, 41.0), (x + 5.4, 41.0), (x + 6.6, 44.8)),
            degrade(0, 41, 0, 45, "#5E6E92", "#3E4A72"),
        )
        remplir(
            rect(x - 3.4, 41.8, 3.6, 9.2),
            degrade(x - 3.4, 0, x + 0.2, 0, "#FFFFFF", "#DAE6F2"),
        )
        remplir(
            trace((x - 3.9, 42.0), (x - 1.6, 33.6), (x + 0.7, 42.0)),
            degrade(x - 3.9, 0, x + 0.7, 0, "#6E7EA2", "#3E4A72"),
        )
        ligne(x - 1.6, 33.8, x - 1.6, 32.0, "#FFD25E", 0.3)
        remplir(rect(x - 2.3, 48.2, 1.5, 2.8), "#B23E3E")
        for px, py in ((x - 1.6, 44.8), (x + 1.8, 47.4), (x + 4.2, 47.4)):
            halo(px, py, 1.5, 1.6, "#FFD25E", 210)
            remplir(
                trace(
                    (px - 0.5, py + 1.1),
                    (px - 0.5, py - 0.4),
                    (px, py - 1.2, px + 0.5, py - 0.4),
                    (px + 0.5, py + 1.1),
                ),
                "#FFE28E",
            )

    # 1.3 -- La grande glissade ------------------------------------------------

    PENTE = (
        (-6.0, 24.0),
        (8.0, 31.8),
        (24.0, 43.0),
        (42.0, 55.6),
        (60.0, 68.0),
        (76.0, 77.0),
        (106.0, 83.0),
    )

    def versant():
        alea = random.Random(54)
        axe = lisser(PENTE, 10)
        contour = trace(axe[0], *axe[1:], (106, 101), (-6, 101))
        remplir(
            contour, degrade(60, 40, 14, 96, "#FFFFFF", "#D2ECF8", "#8EC2E6", "#4E86C2")
        )
        trait(trace(*axe, ferme=False), "#FFFFFF", 0.7)
        with decoupe(contour):
            for _ in range(nombre(46)):  # sastrugi
                i = alea.randrange(len(axe))
                x, y = axe[i]
                d = 3 + 46 * alea.random()
                l = alea.uniform(3, 9)
                px, py = x - 0.35 * d, y + d
                courbe(
                    px,
                    py,
                    px + 0.5 * l,
                    py + 0.26 * l,
                    px + l,
                    py + 0.56 * l,
                    rgba(alea.choice(("#FFFFFF", "#4E8EC6", "#FFFFFF")), 110),
                    alea.uniform(0.25, 0.8),
                )
            for x, y, rx, ry in (
                (6.4, 47.0, 2.6, 1.8),
                (1.6, 48.4, 3.8, 2.8),
                (9.6, 49.6, 1.6, 1.1),
                (4.6, 51.4, 2.6, 1.6),
                (28.4, 72.4, 2.8, 1.7),
                (31.8, 73.6, 1.8, 1.1),
                (1.0, 71.6, 2.8, 1.9),
            ):
                halo(x + 1, y + 0.8 * ry, 1.7 * rx, 0.9 * ry, "#3E6EAE", 150)
                rocher(x, y, rx, ry, "#A2B2D2", "#5E6E9A", "#2E3E6E", alea)
                remplir(
                    trace(
                        (x - 0.8 * rx, y - 0.4 * ry),
                        (x - 0.2 * rx, y - 1.5 * ry, x + 0.8 * rx, y - 0.45 * ry),
                        (x + 0.1 * rx, y - 0.2 * ry, x - 0.8 * rx, y - 0.4 * ry),
                    ),
                    "#FFFFFF",
                )
            # Sillon du toboggan
            sillon = [(x - 0.6, y + 1.7) for x, y in axe[:29]]
            trait(trace(*sillon, ferme=False), rgba("#3E7EBE", 190), 2.8)
            trait(
                trace(*[(x, y + 0.5) for x, y in sillon], ferme=False),
                rgba("#A2D2F2", 230),
                1.5,
            )
            trait(
                trace(*[(x - 0.6, y + 1.7) for x, y in sillon], ferme=False),
                "#FFFFFF",
                0.6,
            )

    def profil(peau, ombre):
        """Visage de profil, tourné vers la droite."""
        tete = trace(
            (-0.8, -3.9),
            (1.6, -4.1, 2.2, -2.6),
            (2.3, -1.6, 2.5, -1.2),
            (3.3, -0.2, 4.0, 0.5),
            (3.5, 1.1, 2.8, 1.0),
            (3.0, 1.6, 3.0, 2.4),
            (2.6, 4.1, 1.2, 4.0),
            (-0.4, 3.8, -1.4, 2.4),
            (-3.2, 1.2, -3.0, -1.4),
            (-2.6, -3.6, -0.8, -3.9),
        )
        remplir(tete, degrade(-3, -2, 3, 3, ombre, peau, mix(peau, "#FFF2E2", 0.4)))
        ovale(3.4, 0.3, 0.6, 0.5, "#F28E7E")

    def tete_marin(x, y, e, angle, qui):
        peau, ombre = "#F2BC98", "#B27A6E"
        poil, clair = {
            "shackleton": ("#2E2230", "#5E4650"),
            "worsley": ("#A8683E", "#E2A266"),
            "crean": ("#6E6274", "#B2A6B6"),
        }[qui]
        with repere(x, y, e, angle):
            if qui == "worsley":
                remplir(
                    trace(
                        (-3.4, -2.0), (-4.2, 1.0, -2.6, 2.6), (-0.6, 1.0), (0.4, -2.6)
                    ),
                    poil,
                )
            profil(peau, ombre)
            barbe = trace(
                (-1.6, -0.6),
                (-0.6, 0.8, 1.0, 1.0),
                (2.2, 0.4, 3.3, 1.3),
                (3.0, 2.0),
                (3.7, 4.0, 2.4, 5.6),
                (0.6, 6.8, -1.2, 4.8),
                (-2.6, 2.6, -2.4, 0.2),
            )
            remplir(barbe, degrade(-2, 0, 3.4, 0, poil, poil, clair))
            for k in range(4):
                courbe(
                    -0.6 + 0.8 * k,
                    2.2,
                    -0.2 + 0.8 * k,
                    3.8,
                    0.0 + 0.7 * k,
                    5.0,
                    clair,
                    0.24,
                )
            if qui != "crean":  # cri de joie
                remplir(
                    trace(
                        (3.2, 1.5),
                        (1.6, 1.3, 1.5, 2.4),
                        (1.8, 3.8, 3.0, 3.4),
                        (3.4, 2.6, 3.2, 1.5),
                    ),
                    "#6E1626",
                )
                remplir(
                    trace((3.15, 1.55), (2.2, 1.4, 1.7, 1.9), (2.4, 2.1, 3.2, 2.0)),
                    "#FFFFFF",
                )
                courbe(1.0, -0.9, 1.6, -1.6, 2.3, -1.0, "#241A2A", 0.4)
            else:  # pipe, œil rond
                ovale(1.7, -0.9, 0.7, 0.8, "#FFFFFF")
                ovale(1.95, -0.9, 0.36, 0.42, "#241A2A")
                trait(
                    trace((2.8, 2.0), (4.8, 2.6), (5.4, 1.9), ferme=False),
                    "#3E2226",
                    0.5,
                )
                remplir(trace((4.8, 0.4), (6.6, 0.6), (6.3, 2.8, 5.0, 2.7)), "#7E3E2A")
                for k in range(6):
                    halo(
                        5.2 - 2.0 * k,
                        -1.0 - 1.1 * k - 0.1 * k * k,
                        0.8 + 0.34 * k,
                        0.7 + 0.28 * k,
                        "#FFFFFF",
                        210 - 26 * k,
                    )
            courbe(0.9, -2.2, 1.7, -2.8, 2.5, -2.1, poil, 0.5)
            if qui == "shackleton":  # bonnet de laine bordeaux
                remplir(
                    trace(
                        (-3.4, -0.8),
                        (-4.4, -5.6, -0.6, -6.0),
                        (2.6, -5.8, 2.6, -2.8),
                        (0, -3.4, -1.4, -1.8),
                        (-2.0, 0.6, -3.4, -0.8),
                    ),
                    degrade(-4, 0, 3, 0, "#7E1232", "#D2304A", "#FF7E7E"),
                )
                trait(
                    trace((-3.2, -0.6), (-1.8, -3.0, 2.6, -2.9), ferme=False),
                    "#FFE2C2",
                    0.8,
                )
            elif qui == "worsley":  # casquette de marin
                remplir(
                    trace(
                        (-3.6, -2.0),
                        (-5.0, -4.6, -3.6, -5.6),
                        (0, -7.0, 2.8, -5.0),
                        (3.2, -4.2, 2.6, -2.8),
                        (-0.6, -3.4, -3.6, -2.0),
                    ),
                    degrade(-4, 0, 3, 0, "#1E2A5E", "#3E569E"),
                )
                remplir(
                    trace(
                        (-3.5, -2.2),
                        (-0.6, -3.6, 2.6, -3.0),
                        (2.5, -2.2),
                        (-0.6, -2.6, -3.4, -1.4),
                    ),
                    "#FFD25E",
                )
                remplir(
                    trace((1.2, -3.0), (4.8, -3.0, 5.0, -1.7), (3.0, -2.4, 1.4, -2.2)),
                    "#141E42",
                )
            else:  # passe-montagne vert
                remplir(
                    trace(
                        (2.4, -3.0),
                        (0.2, -3.2, -0.6, -1.0),
                        (-1.4, 2.4, -0.6, 4.4),
                        (-3.4, 4.6, -3.8, 0.0),
                        (-4.4, -5.4, -0.4, -5.8),
                        (2.4, -5.8, 2.4, -3.0),
                    ),
                    degrade(-4, 0, 3, 0, "#1E5E4E", "#3E9E7E", "#8EDCAE"),
                )
                for k in range(4):
                    courbe(
                        -3.4 + 0.9 * k,
                        -0.4 - 1.2 * k,
                        -2.8 + 0.9 * k,
                        -3.4,
                        -2.0 + 1.0 * k,
                        -5.0 + 0.1 * k,
                        rgba("#0E3E36", 120),
                        0.24,
                    )

    def corde(chemin, ep):
        trait(chemin, "#5E3E2E", ep + 0.4)
        trait(chemin, "#E8C28C", ep)
        if detail:
            n = int(chemin.length() / 0.62)
            for k in range(n):
                p = chemin.pointAtPercent((k + 0.5) / n)
                a = math.radians(-chemin.angleAtPercent((k + 0.5) / n) + 58)
                ligne(
                    p.x() - 0.42 * ep * math.cos(a),
                    p.y() - 0.42 * ep * math.sin(a),
                    p.x() + 0.42 * ep * math.cos(a),
                    p.y() + 0.42 * ep * math.sin(a),
                    "#A8743E",
                    0.17,
                )

    def corde_lovee(x, y):
        """Corde enroulée en galette, en guise de luge."""
        for dx, dy, r in ((0.3, -0.2, 5.3), (-0.3, -1.1, 5.0), (0.2, -2.0, 4.7)):
            anneau = QPainterPath()
            anneau.addEllipse(QPointF(x + dx, y + dy), r, 0.85)
            remplir(anneau, "#8E5E3A")
            corde(anneau, 0.86)

    def glisseur(x, qui, laine, pantalon, geste):
        """Marin assis, bien calé contre celui de devant ; origine au contact de la neige."""
        clair, moyen, sombre = laine
        with repere(x, 0):

            def jambe(dy, assombri):
                axe = lisser(
                    [(-0.4, -4.4 + dy), (6.6, -9.0 + dy), (12.2, -3.8 + dy)], 9
                )
                c = [mix(k, "#0E1E4E", 0.35) if assombri else k for k in pantalon]
                remplir(ruban(axe, (2.9, 2.3, 1.6)), degrade(0, -11, 0, -2, *c))
                with repere(12.8, -3.2 + dy, 1, -48):
                    remplir(
                        trace(
                            (-2.0, -1.9),
                            (1.4, -1.9),
                            (4.4, -0.6, 4.2, 1.1),
                            (-2.2, 1.1),
                        ),
                        degrade(0, -2, 0, 1, "#8E5E42", "#4E2E2E"),
                    )
                    ligne(-2.2, 1.3, 4.2, 1.3, "#1E1420", 0.7)
                    ligne(-2.0, -1.8, 1.4, -1.8, "#F2E6D2", 0.9)

            jambe(-1.8, True)
            # Bras du fond
            if geste == "leve":
                remplir(
                    ruban(
                        lisser([(-3.0, -13.8), (4.6, -14.0), (8.6, -19.6)], 8),
                        (1.9, 1.6, 1.1),
                    ),
                    sombre,
                )
                ovale(9.2, -20.6, 1.25, 1.2, "#B8806E")
                for k in range(4):
                    a = math.radians(-116 + 30 * k)
                    ligne(
                        9.2,
                        -20.6,
                        9.2 + 2.3 * math.cos(a),
                        -20.6 + 2.3 * math.sin(a),
                        "#B8806E",
                        0.75,
                    )
            torse = trace(
                (-3.6, -2.4),
                (-6.4, -8.4, -7.4, -13.2),
                (-6.6, -15.8, -4.0, -15.8),
                (-1.2, -15.6, -0.6, -13.0),
                (1.6, -8.0, 2.4, -3.2),
                (0, -1.8, -3.6, -2.4),
            )
            remplir(torse, degrade(-7, 0, 2.4, 0, sombre, moyen, clair))
            with decoupe(torse):
                for k in range(5):
                    courbe(
                        -8,
                        -13.0 + 2.5 * k,
                        -3,
                        -12.0 + 2.5 * k,
                        3,
                        -13.0 + 2.5 * k,
                        rgba(sombre, 150),
                        0.36,
                    )
            remplir(
                trace(
                    (-6.6, -14.4),
                    (-4, -13.0, -0.8, -14.2),
                    (-1.2, -16.2),
                    (-4, -16.4, -6.4, -16.0),
                ),
                mix(moyen, "#FFFFFF", 0.35),
            )
            tete_marin(-3.4, -20.0, 1.06, -14, qui)
            jambe(0, False)
            # Bras de devant
            points, main = {
                "leve": ([(-4.6, -13.0), (1.6, -10.4), (6.4, -14.4)], (7.2, -15.3)),
                "tient": ([(-4.4, -13.2), (0.8, -9.6), (5.0, -12.0)], (5.8, -12.4)),
                "salue": (
                    [(-5.0, -13.4), (-10.4, -12.6), (-14.2, -16.4)],
                    (-15.0, -17.2),
                ),
            }[geste]
            bras = ruban(lisser(points, 9), (2.1, 1.8, 1.2))
            bras.addEllipse(QPointF(*points[0]), 2.1, 2.1)
            bras.setFillRule(Qt.FillRule.WindingFill)
            remplir(bras, degrade(points[2][0], points[2][1], *points[0], clair, moyen))
            ovale(*main, 1.35, 1.3, "#E8A98A")
            if geste == "leve":
                for k in range(4):
                    a = math.radians(-104 + 30 * k)
                    ligne(
                        *main,
                        main[0] + 2.5 * math.cos(a),
                        main[1] + 2.5 * math.sin(a),
                        "#E8A98A",
                        0.8
                    )
            if geste == "salue":  # herminette brandie, en guise de piolet
                with repere(-15.0, -17.2, 0.84, -36):
                    ligne(0, 4.6, 0, -6.6, "#6E4632", 1.0)
                    ligne(-0.2, 4.4, -0.2, -6.4, "#D29E6E", 0.4)
                    remplir(
                        trace(
                            (-3.2, -7.6),
                            (0, -8.2, 3.6, -5.6),
                            (2.8, -5.0),
                            (0, -6.4, -3.0, -6.0),
                        ),
                        degrade(-3, 0, 4, 0, "#FFFFFF", "#8E9EBE"),
                    )
                    ovale(0, 0, 1.35, 1.3, "#E8A98A")

    def echarpe(x, y, c):
        axe = lisser([(x, y), (x - 5, y + 0.6), (x - 9, y - 2.0), (x - 14, y - 1.0)], 8)
        remplir(
            ruban(axe, (1.2, 1.3, 1.1, 1.2)),
            degrade(x - 14, 0, x, 0, mix(c, "#FFFFFF", 0.3), c),
        )
        for k in range(3):
            ligne(x - 14, y - 1.9 + 0.8 * k, x - 15.8, y - 2.2 + 0.9 * k, c, 0.34)

    def toboggan(x, y, e, angle):
        """Shackleton devant, Worsley au milieu, Crean derrière."""
        alea = random.Random(20)
        halo(x + 2, y + 2.6, 24 * e, 4.0, "#1E4E8E", 120)
        with repere(x, y, e, angle):
            corde(
                trace(
                    (-13.0, -1.0),
                    (-17, 0.6, -20, -3.0),
                    (-23, -6.4, -26.4, -2.8),
                    (-28.4, -0.6, -31.6, -2.6),
                    ferme=False,
                ),
                0.86,
            )
            for px in (9.4, 0.2, -9.0):
                corde_lovee(px - 0.8, -0.3)
            glisseur(
                9.4,
                "shackleton",
                ("#C2CEE2", "#7E92BA", "#46588A"),
                ("#8E7E7E", "#5E5262"),
                "leve",
            )
            echarpe(3.6, -14.6, "#E22E4E")
            glisseur(
                0.2,
                "worsley",
                ("#FFE2B2", "#E2B27E", "#A8764E"),
                ("#5E7296", "#38466E"),
                "tient",
            )
            glisseur(
                -9.0,
                "crean",
                ("#F28E5E", "#C2503E", "#7E2A36"),
                ("#9A8A72", "#665648"),
                "salue",
            )
            for _ in range(nombre(60)):  # gerbe de neige
                d = alea.random() ** 1.2
                px, py = 18 + 9 * d + alea.uniform(-3, 1), -1.4 - 11 * d * alea.random()
                r = alea.uniform(0.3, 1.0) * (1.15 - 0.7 * d)
                ovale(px, py, r, r, rgba("#FFFFFF", 235 - 90 * d))
            for k in range(12):
                halo(
                    21 - 2.6 * k,
                    0.8 + alea.uniform(-0.4, 0.4),
                    3.2,
                    1.5,
                    "#FFFFFF",
                    215,
                )
            for y0, a, b in (
                (-25, -31, -20),
                (-19, -36, -22),
                (-10, -34, -19),
                (-4, -30, -16),
            ):
                ligne(a, y0, b, y0, rgba("#FFFFFF", 150), 0.5)

    # 1.4 -- Jury et public ----------------------------------------------------

    def chiffres(texte, x, y, h, c, ep):
        formes = {
            "0": (
                (0.7, 0),
                (1.5, 0),
                (2.1, 0.9),
                (2.1, 3.1),
                (1.5, 4),
                (0.7, 4),
                (0.1, 3.1),
                (0.1, 0.9),
                (0.7, 0),
            ),
            "1": ((0.2, 1.0), (1.1, 0), (1.1, 4)),
            "9": (
                (2.0, 1.2),
                (1.6, 0.1),
                (0.6, 0.1),
                (0.1, 1.0),
                (0.5, 2.1),
                (1.5, 2.1),
                (2.0, 1.2),
                (1.9, 2.8),
                (1.2, 4),
                (0.4, 3.8),
            ),
        }
        for signe in texte:
            trait(
                trace(
                    *[(x + px * h / 4, y + py * h / 4) for px, py in formes[signe]],
                    ferme=False
                ),
                c,
                ep,
            )
            x += h * (0.46 if signe == "1" else 0.72)

    def royal(x, y, e, note, tete, couleur):
        """Manchot royal, juge de glisse."""
        nuit, dos, clair = "#16162A", "#4E5E86", "#8E9EC2"
        with repere(x, y, e, 0, -1):
            halo(0, 0.2, 6.6, 1.1, "#1E4E8E", 200)
            remplir(
                trace((-2.6, -3.0), (-5.6, -0.8, -5.8, 0.4), (-2.6, 0.4, -0.8, -1.2)),
                nuit,
            )
            for px in (-1.6, 2.2):
                remplir(
                    trace(
                        (px - 1.3, -1.0),
                        (px + 1.2, -1.0),
                        (px + 2.6, 0.7),
                        (px + 1.2, 0.4),
                        (px + 0.2, 0.9),
                        (px - 0.8, 0.4),
                        (px - 1.7, 0.7),
                    ),
                    "#2E2E42",
                )
            # Pancarte tenue par l'aileron du fond
            ligne(6.4, -12.0, 8.8, -29.0, "#6E4632", 0.9)
            ligne(6.3, -12.0, 8.7, -29.0, "#D2A272", 0.4)
            with repere(9.4, -33.2, 1, 7):
                carton = QPainterPath()
                carton.addRoundedRect(QRectF(-4.5, -3.9, 9.0, 7.8), 1.1, 1.1)
                trait(carton, couleur, 1.4)
                remplir(carton, "#FFFFFF")
                with repere(0, 0, 1, 0, -1):
                    chiffres(
                        note,
                        -2.55 if len(note) > 1 else -1.15,
                        -2.3,
                        4.6,
                        "#1E2A5E",
                        0.95,
                    )
            with repere(3.0, -16.2, 1, -46):
                remplir(
                    trace(
                        (-1.2, -0.6),
                        (3.0, 1.6, 1.8, 8.4),
                        (0.4, 9.4, -0.8, 7.8),
                        (-1.6, 3.0, -1.2, -0.6),
                    ),
                    degrade(-1, 0, 2, 0, dos, nuit),
                )
            corps = trace(
                (-1.6, -21.6),
                (-5.2, -16.6, -5.4, -9.0),
                (-5.6, -1.4, -1.8, -0.4),
                (2.8, -0.2),
                (5.6, -1.6, 5.2, -9.4),
                (4.8, -17.0, 2.6, -21.6),
            )
            remplir(corps, degrade(-5.4, 0, 5.2, 0, dos, clair, dos))
            ventre = trace(
                (0.2, -20.4),
                (-2.6, -15.0, -2.6, -8.0),
                (-2.4, -0.9, 1.0, -0.7),
                (5.2, -0.9, 4.8, -9.4),
                (4.4, -16.4, 2.7, -20.6),
            )
            remplir(
                ventre,
                degrade(
                    0,
                    -20.4,
                    0,
                    -1,
                    "#FFA21E",
                    "#FFE28E",
                    "#FFFFFF",
                    "#FFFFFF",
                    "#D2E6F6",
                ),
            )
            trait(
                trace(
                    (0.2, -20.4),
                    (-2.6, -15.0, -2.6, -8.0),
                    (-2.4, -2.6, -0.8, -1.2),
                    ferme=False,
                ),
                nuit,
                0.5,
            )
            with repere(0.6, -21.8, 1, tete):
                crane = trace(
                    (-2.8, 2.2),
                    (-3.6, -3.4, 0.2, -3.8),
                    (3.0, -3.7, 3.4, -1.4),
                    (3.2, 0.8, 2.4, 2.8),
                    (0, 3.6, -2.8, 2.2),
                )
                remplir(crane, nuit)
                remplir(
                    trace(
                        (-1.4, -1.8),
                        (0.4, -2.6, 0.4, -0.4),
                        (0.4, 1.4, 1.8, 2.9),
                        (0.4, 3.2, -0.8, 2.6),
                        (-2.2, 0.4, -1.4, -1.8),
                    ),
                    degrade(0, -2, 0, 3, "#FF8E1E", "#FFC23E"),
                )
                remplir(
                    trace((3.0, -2.2), (6.4, -2.8, 9.4, -0.4), (6.6, -1.2, 3.2, -0.4)),
                    nuit,
                )
                remplir(
                    trace((3.3, -0.6), (5.6, -1.4, 8.2, -0.8), (5.4, -0.4, 3.2, 0.2)),
                    "#FF7E3E",
                )
                ovale(1.7, -1.6, 0.62, 0.66, "#FFFFFF")
                ovale(1.85, -1.6, 0.4, 0.46, "#0A0812")
                ovale(1.75, -1.8, 0.14, 0.14, "#FFFFFF")
                if note == "9":  # le juge difficile
                    ligne(0.9, -2.7, 2.7, -2.1, "#8E9EC2", 0.42)
            with repere(-3.0, -17.0, 1, 12):
                aile = trace(
                    (-1.2, -0.6),
                    (-2.2, 4.8, -0.8, 10.8),
                    (0.4, 11.4, 1.0, 8.2),
                    (2.0, 2.8, 1.0, -0.8),
                )
                remplir(aile, degrade(-2, 0, 2, 0, dos, clair))
                trait(aile, nuit, 0.34)

    def otarie(x, y, e):
        """Jeune otarie à fourrure, enthousiaste."""
        brun, clair, nuit = "#5E4650", "#A2827E", "#2E2030"
        with repere(x, y, e, -4):
            halo(0, 0.2, 12, 1.4, "#1E4E8E", 210)
            for a in (0, 1.4):
                remplir(
                    trace(
                        (-9.0, -1.6),
                        (-13.4, -3.0 - a, -15.0, -5.4 - 1.4 * a),
                        (-15.6, -1.8 - a, -10.0, 0.4),
                    ),
                    nuit,
                )
            corps = trace(
                (-10.0, 0.2),
                (-11.6, -4.0, -5.4, -7.0),
                (-0.4, -9.2, 0.4, -14.6),
                (0.6, -19.6, 4.8, -19.4),
                (7.6, -19.2, 8.4, -16.8),
                (10.4, -16.6, 11.2, -15.2),
                (11.4, -13.4, 9.0, -13.0),
                (7.2, -12.6, 6.8, -10.6),
                (7.4, -4.4, 4.6, 0.4),
                (-3.0, 0.8, -10.0, 0.2),
            )
            remplir(corps, degrade(-10, 0, 9, 0, nuit, brun, clair))
            with decoupe(corps):
                halo(5.4, -7.0, 2.8, 5.4, "#D2B2A2", 150)
            for px, a in ((1.6, 14), (4.6, -16)):
                with repere(px, -4.6, 1, a):
                    remplir(
                        trace(
                            (-1.6, -0.8),
                            (-3.0, 4.0, -4.4, 5.2),
                            (-0.8, 5.8, 1.6, 4.4),
                            (2.2, 1.4, 1.6, -0.8),
                        ),
                        degrade(-3, 0, 2, 0, nuit, brun),
                    )
            ovale(10.7, -15.9, 0.95, 0.8, "#16101C")
            ovale(6.6, -16.6, 0.86, 0.94, "#16101C")
            ovale(6.35, -16.95, 0.32, 0.32, "#FFFFFF")
            remplir(
                trace((3.0, -16.8), (0.8, -16.2, 0.4, -14.2), (2.4, -14.6, 3.6, -15.8)),
                nuit,
            )
            remplir(
                trace(
                    (10.6, -14.2), (8.8, -13.8, 7.8, -14.4), (8.4, -11.8, 10.0, -12.6)
                ),
                "#C23E5E",
            )
            for k in range(4):
                courbe(
                    9.6,
                    -14.7 + 0.24 * k,
                    8.0,
                    -13.8 + 0.7 * k,
                    5.6,
                    -13.4 + 1.0 * k,
                    rgba("#FFF2E2", 210),
                    0.16,
                )

    def acclamations():
        for x, y, a in ((17.8, 70.8, -52), (20.4, 73.6, -26), (21.0, 77.0, 0)):
            with repere(x, y, 1, a):
                ligne(1.0, 0, 3.4, 0, "#FFFFFF", 0.6)

    # 1.5 -- Frise et drapeaux -------------------------------------------------

    def frise():
        """Cordage noué et cristaux de neige."""
        remplir(rect(-1, 92.9, 102, 8), degrade(0, 93, 0, 100, "#12285E", "#0A1A42"))
        ligne(-1, 92.9, 101, 92.9, "#FFFFFF", 0.5)
        for phase in (0, 1):
            brin = trace(
                (-10, 96.5),
                *[
                    s
                    for k in range(12)
                    for s in (
                        (
                            (-5 + 10 * k),
                            96.5 + (4.4 if (k + phase) % 2 else -4.4),
                            10 * k,
                            96.5,
                        ),
                    )
                ],
                ferme=False
            )
            trait(brin, "#4E3226", 1.5)
            trait(brin, "#E2B67E", 1.05)
            if detail:
                for k in range(150):
                    p = brin.pointAtPercent((k + 0.5) / 150)
                    ligne(
                        p.x() - 0.18,
                        p.y() - 0.42,
                        p.x() + 0.22,
                        p.y() + 0.42,
                        "#9E6E42",
                        0.18,
                    )
        for k in range(12):
            x = -5 + 10 * k
            for a in range(6):
                with repere(x, 96.5, 0.92, 60 * a + 30):
                    ligne(0, 0, 1.7, 0, "#CFF2FF", 0.34)
                    ligne(1.0, 0, 1.5, 0.55, "#CFF2FF", 0.26)
                    ligne(1.0, 0, 1.5, -0.55, "#CFF2FF", 0.26)
            ovale(
                x + 5,
                96.5,
                1.0,
                1.15,
                degrade(x + 4, 0, x + 6, 0, "#F2D29E", "#B2804E"),
            )

    def georgie_du_sud(l, h):
        """Pavillon bleu aux armes : otarie, manchot, renne et écu au lion."""
        remplir(rect(0, 0, l, h), "#012169")
        union_jack(l / 2, h / 2)
        x, y = 0.745 * l, 0.56 * h
        remplir(
            trace(
                (x - 0.12 * h, y + 0.17 * h),
                (x - 0.27 * h, y + 0.17 * h),
                (x - 0.25 * h, y - 0.08 * h, x - 0.17 * h, y - 0.18 * h),
                (x - 0.12 * h, y - 0.17 * h),
            ),
            "#8E8A8E",
        )
        remplir(
            trace(
                (x + 0.13 * h, y + 0.15 * h),
                (x + 0.11 * h, y - 0.06 * h, x + 0.17 * h, y - 0.19 * h),
                (x + 0.26 * h, y - 0.1 * h, x + 0.25 * h, y + 0.15 * h),
            ),
            "#14121E",
        )
        remplir(
            trace(
                (x + 0.135 * h, y + 0.12 * h),
                (x + 0.13 * h, y - 0.06 * h, x + 0.165 * h, y - 0.1 * h),
                (x + 0.2 * h, y, x + 0.18 * h, y + 0.12 * h),
            ),
            "#FFFFFF",
        )
        ligne(x + 0.15 * h, y - 0.17 * h, x + 0.23 * h, y - 0.2 * h, "#FFD21E", 0.24)
        ecu = trace(
            (x - 0.105 * h, y - 0.12 * h),
            (x + 0.105 * h, y - 0.12 * h),
            (x + 0.105 * h, y + 0.06 * h),
            (x + 0.09 * h, y + 0.14 * h, x, y + 0.19 * h),
            (x - 0.09 * h, y + 0.14 * h, x - 0.105 * h, y + 0.06 * h),
        )
        remplir(ecu, "#FFFFFF")
        with decoupe(ecu):
            for i in range(-3, 4):
                for j in range(-3, 5):
                    if (i + j) % 2:
                        a, b = x + 0.05 * h * i, y + 0.055 * h * j
                        remplir(
                            trace(
                                (a, b - 0.055 * h),
                                (a + 0.05 * h, b),
                                (a, b + 0.055 * h),
                                (a - 0.05 * h, b),
                            ),
                            "#0E5EC2",
                        )
            remplir(
                trace(
                    (x - 0.1 * h, y - 0.13 * h),
                    (x + 0.1 * h, y - 0.13 * h),
                    (x, y + 0.17 * h),
                ),
                "#1E8E3E",
            )
            ovale(x, y - 0.03 * h, 0.03 * h, 0.05 * h, "#FFD21E")
        remplir(
            trace(
                (x - 0.05 * h, y - 0.13 * h),
                (x - 0.06 * h, y - 0.22 * h, x, y - 0.24 * h),
                (x + 0.06 * h, y - 0.22 * h, x + 0.05 * h, y - 0.13 * h),
            ),
            "#8E8E9E",
        )  # heaume
        ovale(x, y - 0.3 * h, 0.055 * h, 0.035 * h, "#8E4E1E")  # renne
        for d in (-0.035, 0.035):
            ligne(x + d * h, y - 0.29 * h, x + d * h, y - 0.24 * h, "#8E4E1E", 0.16)
        ligne(x - 0.04 * h, y - 0.32 * h, x - 0.055 * h, y - 0.38 * h, "#8E4E1E", 0.24)
        for d in (-0.1, -0.02):
            ligne(x - 0.055 * h, y - 0.39 * h, x + d * h, y - 0.45 * h, "#E2B24E", 0.12)
        trait(
            trace(
                (x - 0.2 * h, y + 0.27 * h),
                (x, y + 0.18 * h, x + 0.2 * h, y + 0.27 * h),
                ferme=False,
            ),
            "#F2B21E",
            0.07 * h,
        )

    def drapeau():
        """Pavillon du territoire, puis Union Jack."""
        with cadre_drapeau(20.8, 10.4):
            georgie_du_sud(20.8, 10.4)
        with cadre_drapeau(20.8, 10.4, 26.4):
            union_jack(20.8, 10.4)

    # 1.6 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        sommets()
        crique()
        versant()
        toboggan(36.6, 52.4, 1.08, 34.6)
        royal(74.8, 89.6, 0.92, "10", -14, "#E22E4E")
        royal(97.0, 89.0, 0.92, "10", -14, "#1E8EC2")
        royal(86.6, 92.0, 1.02, "9", -10, "#FFB21E")
        otarie(11.6, 91.4, 0.98)
        acclamations()
        assombrir_bords("#0A1A4E", 110)
        frise()
        drapeau()
    finally:
        painter.restore()
