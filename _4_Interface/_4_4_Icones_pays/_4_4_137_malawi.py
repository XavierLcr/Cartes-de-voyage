################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.137 – Malawi                                                             #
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


def draw_malawi_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    Le lac Malawi vu de l'intérieur : sous la surface, un bouquet de cichlidés, une
    mère qui abrite ses alevins dans sa bouche et des nids de sable en cratère. En
    surface, soleil levant du drapeau, massif du Mulanje, baobab, pirogue et aigle
    pêcheur en piqué ; la frise reprend le soleil levant sur un pagne chitenge.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (53.0, 34.6)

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

    def branche(points, largeurs, sombre, moyen, clair, graine=1):
        """Branche ou tronc, éclairé d'un côté, avec quelques fibres."""
        axe = lisser(points, 9)
        remplir(ruban(axe, largeurs), sombre)
        remplir(ruban(axe, largeurs, 0.0, 1), moyen)
        remplir(ruban(axe, largeurs, 0.5, 0.95), clair)
        if not detail:
            return
        alea = random.Random(graine)
        fibres = QPainterPath()
        for _ in range(nombre(10 + 1.5 * len(axe))):
            i = alea.randint(0, len(axe) - 4)
            x, y = axe[i]
            xb, yb = axe[min(len(axe) - 1, i + alea.randint(3, 8))]
            d = alea.uniform(-0.7, 0.7) * min(largeurs[0], largeurs[-1])
            fibres.moveTo(x + d, y + d)
            fibres.lineTo(xb + d, yb + d)
        trait(fibres, rgba(sombre, 130), 0.14)

    def plume(x, y, angle, l, w, couleur, rachis=None):
        """Plume arrondie, pointée dans la direction de l'angle."""
        with repere(x, y, 1, angle):
            remplir(
                trace(
                    (0, 0),
                    (l * 0.25, -w, l * 0.8, -w, l, 0),
                    (l * 0.8, w, l * 0.25, w, 0, 0),
                ),
                couleur,
            )
            if rachis and detail:
                ligne(0, 0, l * 0.92, 0, rachis, 0.05 + 0.02 * l)

    def oeil(x, y, r, iris, cerne="#14101A"):
        ovale(x, y, r * 1.25, r * 1.2, cerne)
        ovale(x, y, r, r, iris)
        ovale(x, y, r * 0.55, r * 0.58, "#0B0810")
        ovale(x - r * 0.35, y - r * 0.38, r * 0.27, r * 0.27, "#FFFFFF")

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

    # 1.2 -- Au-dessus du lac --------------------------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 40),
            degrade(0, 0, 0, 36, "#1E3E9E", "#7E5AB8", "#F27E72", "#FFC05E", "#FFE89A"),
        )
        halo(*SOLEIL, 52, 32, "#FFE68E", 230)
        rayons(*SOLEIL, 34, 118, "#FFF4C2", 60)
        alea = random.Random(1964)
        for x, y, l, h in (
            (38, 8, 10, 1.8),
            (60, 14, 8, 1.4),
            (95, 7, 10, 2.0),
            (34, 20.4, 7, 1.0),
        ):
            nuage(x, y, l, h, "#FFE8B8", "#FF9E7E", "#8E5AA8", alea, 26)

    def soleil_levant():
        """Demi-soleil rayonnant, comme sur le drapeau."""
        x, y = SOLEIL
        for k in range(31):
            t = math.radians(-180 + 6 * k)
            with repere(x + 9.4 * math.cos(t), y + 9.4 * math.sin(t), 1, -180 + 6 * k):
                remplir(
                    trace((0, 0), (1.6, -0.62, 3.4, 0), (1.6, 0.62, 0, 0)), "#F23A2E"
                )
        disque = QPainterPath()
        disque.addEllipse(QPointF(x, y), 8.4, 8.4)
        remplir(disque, radial(x, y - 1, 9, "#FFE27E", "#FF8E3E", "#E8302E"))

    def rivage():
        alea = random.Random(3002)
        montagne(
            (
                (60, 33),
                (66, 27.6),
                (70, 29),
                (76, 22.6),
                (81, 25.2),
                (86, 21.2),
                (92, 25.4),
                (97, 22.8),
                (104, 28),
            ),
            36.4,
            "#F29A7E",
            "#7E4A92",
            alea,
        )
        montagne(
            (
                (-4, 30),
                (3, 25.6),
                (10, 29.6),
                (18, 27.0),
                (26, 31),
                (32, 29.6),
                (38, 34),
            ),
            36.4,
            "#E88A7E",
            "#6E4490",
            alea,
        )
        remplir(
            rect(-1, 35.4, 102, 14),
            degrade(0, 35.4, 0, 44, "#FFC87E", "#E2809A", "#3E9EC8"),
        )
        vagues(35.8, 43, ("#FFF2C8", "#FFB08E", "#2E6EB8"), alea, 130, -1, 101)
        reflets(SOLEIL[0], 35.8, 43, ("#FFFBE2", "#FFDC8E", "#FF7E5E"), alea, 90, 1.7)
        plage = trace(
            (-2, 47),
            (-2, 35.0),
            (8, 34.4, 18, 35.8),
            (27, 37.0, 32, 38.4),
            (22, 40.6, 14, 42.0),
            (4, 44, -2, 47),
        )
        remplir(plage, degrade(0, 34, 0, 43, "#FFE2A2", "#F2B87E", "#C88A6E"))
        for x, y in ((21.6, 36.0), (26.4, 36.8)):  # cases rondes
            remplir(
                rect(x - 1.3, y - 1.7, 2.6, 2.0),
                degrade(x - 1.3, 0, x + 1.3, 0, "#A85E4E", "#F2B07E"),
            )
            remplir(rect(x - 0.4, y - 1.2, 0.8, 1.5), "#4E2636")
            remplir(
                trace((x - 2.0, y - 1.5), (x, y - 4.4), (x + 2.0, y - 1.5)),
                degrade(x - 2, 0, x + 2, 0, "#7E5238", "#F2C27A"),
            )

    def baobab(x, y, e):
        alea = random.Random(17)
        with repere(x, y, e):
            halo(0, 0.4, 8, 1.0, "#6E3A4E", 170)
            tronc = trace(
                (-4.6, 0.6),
                (-3.4, -1.6, -3.2, -7.0),
                (-3.4, -11.0, -2.0, -13.0),
                (2.0, -13.0),
                (3.4, -11.0, 3.2, -7.0),
                (3.4, -1.6, 4.6, 0.6),
            )
            for pts, l in (
                ([(-1.6, -11.6), (-4.4, -15.0), (-9.0, -16.4)], (1.5, 0.8, 0.25)),
                ([(-0.8, -12), (-2.4, -17.0), (-5.4, -20.0)], (1.3, 0.7, 0.2)),
                ([(0.6, -12), (1.0, -17.4), (0.2, -21.4)], (1.3, 0.7, 0.2)),
                ([(1.2, -12), (4.0, -16.0), (6.0, -19.6)], (1.3, 0.7, 0.2)),
                ([(1.8, -11.4), (5.4, -14.0), (9.6, -15.0)], (1.4, 0.8, 0.25)),
            ):
                branche(pts, l, "#6E3E4A", "#B8786A", "#F2B892", 3)
            remplir(tronc, degrade(-4, 0, 4, 0, "#7E4A54", "#C08672", "#F2BE96"))
            with decoupe(tronc):
                for k in range(7):
                    courbe(
                        -3.2 + 1.05 * k,
                        0,
                        -2.6 + 0.9 * k,
                        -6,
                        -2.4 + 0.8 * k,
                        -13,
                        rgba("#6E3E4A", 120),
                        0.26,
                    )
            for px, py, r in (
                (-9.4, -17.0, 2.1),
                (-5.8, -20.8, 2.2),
                (0.0, -22.4, 2.5),
                (6.2, -20.4, 2.2),
                (9.8, -15.8, 2.0),
                (-2.6, -18.8, 1.7),
                (3.2, -18.0, 1.6),
            ):
                feuillu(
                    px,
                    py,
                    1.25 * r,
                    0.72 * r,
                    "#3E6E3E",
                    "#7EA848",
                    "#E2DA6E",
                    alea,
                    0.9,
                )

    def pirogue(x, y, e):
        """Pêcheur debout lançant son filet."""
        with repere(x, y, e):
            peau, sombre = "#7E4A36", "#5E3028"
            for k in range(4):  # reflet
                remplir(
                    rect(-7 + 1.1 * k, 1.5 + 0.6 * k, 14 - 2.2 * k, 0.28),
                    rgba("#5E2A4E", 110 - 20 * k),
                )
            ligne(-0.6, -0.4, -0.9, -3.6, peau, 0.8)
            ligne(0.9, -0.4, 0.3, -3.6, sombre, 0.8)
            remplir(
                trace((-1.5, -2.6), (-1.4, -4.6), (0.9, -4.6), (1.3, -2.4)), "#E2303E"
            )
            remplir(
                trace((-1.2, -4.4), (-1.3, -7.4), (1.0, -7.4), (0.8, -4.4)), "#FFE27E"
            )
            ovale(0.0, -8.8, 0.86, 0.95, peau)
            remplir(trace((-1.7, -9.0), (0, -11.0), (1.8, -9.0)), "#F2C87E")
            ligne(0.8, -7.0, 3.4, -8.0, peau, 0.6)
            ligne(-1.0, -7.0, 1.6, -6.0, peau, 0.6)
            filet = trace(
                (3.2, -8.2),
                (6.4, -11.6, 10.2, -8.4),
                (11.2, -5.0, 9.4, -2.4),
                (6.4, -3.4, 3.2, -8.2),
            )
            remplir(filet, rgba("#FFFFFF", 70))
            with decoupe(filet):
                for k in range(12):
                    ligne(
                        2.4 + 0.9 * k,
                        -12,
                        2.0 + 0.9 * k - 3,
                        -1,
                        rgba("#FFFFFF", 220),
                        0.14,
                    )
                    ligne(
                        1.0 + 0.9 * k,
                        -12,
                        2.0 + 0.9 * k + 3,
                        -1,
                        rgba("#FFFFFF", 220),
                        0.14,
                    )
            trait(filet, rgba("#FFFFFF", 235), 0.22)
            coque = trace(
                (-9.4, -1.6),
                (-4, -0.2, 0, -0.2),
                (4, -0.2, 9.4, -1.8),
                (6.6, 1.5, 0, 1.5),
                (-6.6, 1.5, -9.4, -1.6),
            )
            remplir(coque, degrade(0, -1.4, 0, 1.5, "#B8764E", "#5E3034"))

    # 1.3 -- Aigle pêcheur -----------------------------------------------------

    def aile(x, y, angle, e, proche):
        """Aile déployée : bord de fuite du côté des angles négatifs."""
        noir, brun, clair = (
            ("#1E1826", "#8E3E26", "#D2743E")
            if proche
            else ("#2E2434", "#6E3028", "#A8562E")
        )
        with repere(x, y, e, angle):
            for k in range(8):
                plume(
                    9.6 - 0.75 * k,
                    0.2,
                    -6 - 9.4 * k,
                    12.6 - 0.62 * k,
                    1.12,
                    noir if k % 2 else "#3A3040",
                    "#5E5262",
                )
            for k in range(7):
                plume(
                    8.0 - 1.15 * k,
                    0.2,
                    -74 - 4.4 * k,
                    7.0,
                    1.1,
                    "#2A2230" if k % 2 else noir,
                    "#5E5262",
                )
            for k in range(9):
                plume(
                    10.2 - 1.15 * k, 0.4, -40 - 6.6 * k, 4.6, 0.95, (brun, clair)[k % 2]
                )
            remplir(
                ruban(
                    lisser([(-0.6, 0), (5.2, 1.1), (11.0, 0), (13.4, -1.2)], 8),
                    (1.7, 1.5, 1.0, 0.2),
                ),
                brun,
            )

    def aigle(x, y, e, sens):
        blanc, gris = "#FFFFFF", "#D2D8EA"
        with repere(x, y, e, 0, sens):
            aile(3.0, -4.0, -62, 0.96, False)
            for k in range(5):  # queue
                plume(
                    -6.0, -2.4, 196 - 9 * k, 7.6, 1.3, (blanc, gris)[k % 2], "#A8B2CC"
                )
            corps = trace(
                (-7.6, -3.6),
                (-2.0, -7.6, 4.4, -6.6),
                (8.0, -5.4, 7.0, -2.0),
                (3.6, 2.0, -2.4, 0.8),
                (-6.0, -0.4, -7.6, -3.6),
            )
            remplir(corps, degrade(-7, 0, 7, 0, "#4E2428", "#A84E2E", blanc, blanc))
            for s, dx in ((-1, -1.6), (1, 0.6)):  # serres tendues
                remplir(
                    trace(
                        (0.2 + dx, -1.0),
                        (3.6 + dx, -1.6),
                        (4.6 + dx, 3.4),
                        (2.6 + dx, 3.8),
                    ),
                    "#A84E2E" if s > 0 else "#7E3828",
                )
                ligne(3.6 + dx, 3.4, 4.8 + dx, 6.0, "#FFD23E", 0.8)
                for a in (-0.9, 0.3, 1.5):
                    courbe(
                        4.8 + dx,
                        6.0,
                        5.8 + dx + a,
                        6.2,
                        5.7 + dx + a,
                        7.8,
                        "#FFD23E",
                        0.5,
                    )
                    courbe(
                        5.7 + dx + a,
                        7.6,
                        5.7 + dx + a,
                        8.6,
                        5.0 + dx + a,
                        8.9,
                        "#1E1826",
                        0.3,
                    )
            with repere(7.6, -5.0, 1.0, 26):
                tete = trace(
                    (-2.8, 2.4),
                    (-3.2, -2.4, 0.6, -2.9),
                    (3.6, -2.8, 3.9, -0.2),
                    (3.6, 2.0, 1.2, 2.6),
                    (-0.8, 3.4, -2.8, 2.4),
                )
                remplir(tete, degrade(0, -3, 0, 3, blanc, gris))
                remplir(
                    trace((3.1, -1.7), (6.4, -1.9, 6.4, 1.7), (5.0, 1.0, 3.3, 1.2)),
                    degrade(3, 0, 6.4, 0, "#FFD23E", "#4E4A5E", "#1E1826"),
                )
                remplir(
                    trace((1.5, -1.2), (3.6, -1.5), (3.6, 0.9), (2.2, 0.8)), "#FFC83E"
                )
                oeil(1.7, -0.7, 0.5, "#7E3E1E")
            aile(0.4, -5.0, -104, 1.05, True)

    # 1.4 -- Sous la surface ---------------------------------------------------

    def surface(x):
        return 42.6 + 0.8 * math.sin(x / 6.5) + 0.4 * math.sin(x / 2.9 + 1)

    def eau():
        alea = random.Random(706)
        pts = [(x, surface(x)) for x in range(-2, 103, 2)]
        masse = trace((-2, 98), *pts, (102, 98))
        remplir(
            masse,
            degrade(
                0, 42, 0, 94, "#8EF2E2", "#2EC2DA", "#1282C8", "#0E4E9E", "#0E2E72"
            ),
        )
        with decoupe(masse):
            halo(53, 43, 40, 24, "#FFFBD2", 190)
            for k in range(13):  # faisceaux de lumière
                x = 2 + 8 * k + alea.uniform(-2, 2)
                l, d = alea.uniform(1.2, 3.4), (x - 53) * 0.42
                remplir(
                    trace(
                        (x - l / 2, 42),
                        (x + l / 2, 42),
                        (x + d + 1.7 * l, 90),
                        (x + d - 1.7 * l, 90),
                    ),
                    degrade(0, 42, 0, 88, rgba("#FFFFE2", 105), rgba("#FFFFE2", 0)),
                )
            for _ in range(nombre(90)):
                x, y = alea.uniform(-1, 101), alea.uniform(46, 90)
                ovale(x, y, 0.16, 0.16, rgba("#FFFFFF", 130))
        trait(
            trace(*[(x, y + 0.8) for x, y in pts], ferme=False),
            rgba("#1E8EC2", 150),
            0.9,
        )
        trait(trace(*pts, ferme=False), "#FFFFFF", 0.62)

    def fond():
        alea = random.Random(29)
        for x, y, rx, ry in ((92, 80, 9, 8), (99, 70, 7, 8), (2, 84, 8, 9)):
            rocher(x, y, rx, ry, "#9EDAD2", "#3E7EA2", "#142E62", alea)
        sable = trace(
            (-2, 97),
            (-2, 87),
            (14, 84.4, 30, 86.4),
            (52, 89.0, 72, 86.4),
            (88, 84.4, 102, 86.6),
            (102, 97),
        )
        remplir(sable, degrade(0, 84, 0, 95, "#F2E2B2", "#C8B48E", "#7E8AA2"))
        with decoupe(sable):
            for k in range(16):
                y = 86.4 + 0.6 * k
                courbe(
                    -2,
                    y,
                    40 + 3 * (k % 3),
                    y + (1.6 if k % 2 else -1.0),
                    102,
                    y,
                    rgba("#FFFBE2" if k % 2 else "#8E7E8A", 110),
                    0.28,
                )
            for _ in range(nombre(90)):
                ovale(
                    alea.uniform(-1, 101),
                    alea.uniform(86, 95),
                    0.18,
                    0.12,
                    rgba(alea.choice(("#FFFFFF", "#7E6A72")), 170),
                )
        for x, y, rx, ry in (
            (96, 88.6, 9, 6.4),
            (84.6, 91.0, 5.6, 4.0),
            (4, 91.4, 7.4, 4.6),
        ):
            rocher(x, y, rx, ry, "#C2E8CE", "#5E92A2", "#22386A", alea)
            for _ in range(nombre(16)):  # algues broutées par les mbuna
                px = x + alea.uniform(-0.7, 0.7) * rx
                py = y - 0.72 * ry * math.sqrt(max(0, 1 - ((px - x) / rx) ** 2))
                courbe(
                    px,
                    py + 0.6,
                    px + 0.4,
                    py - 0.6,
                    px + alea.uniform(-0.8, 0.8),
                    py - 1.5,
                    alea.choice(("#8EDA7E", "#4EAE72", "#D2F29A")),
                    0.32,
                )
        for x, y, l, h in (
            (36.0, 90.6, 7.4, 4.4),
            (57.6, 91.6, 6.2, 3.6),
        ):  # nids en cratère
            halo(x, y + 0.2, 1.2 * l, 1.0, "#5E5A7E", 170)
            cone = trace(
                (x - l, y + 0.6),
                (x - 0.7 * l, y - 0.4 * h, x - 0.5 * l, y - h),
                (x, y - 0.8 * h, x + 0.5 * l, y - h),
                (x + 0.7 * l, y - 0.4 * h, x + l, y + 0.6),
                (x, y + 1.4, x - l, y + 0.6),
            )
            remplir(cone, degrade(x - l, 0, x + l, 0, "#FFF2C8", "#E2CC9E", "#9E8E9A"))
            ovale(x, y - h, 0.51 * l, 0.17 * h, "#FFF6D9")
            ovale(x, y - 0.94 * h, 0.4 * l, 0.12 * h, "#A8947E")
        for x0, n in ((14.6, 6), (76.0, 5)):  # vallisnéries
            for k in range(n):
                x = x0 + 1.0 * k
                h = alea.uniform(12, 22)
                axe = lisser(
                    [
                        (x, 90),
                        (x - 1.2, 90 - 0.4 * h),
                        (x + 0.8, 90 - 0.75 * h),
                        (x - 0.8 + 0.4 * k, 90 - h),
                    ],
                    8,
                )
                remplir(
                    ruban(axe, (0.5, 0.6, 0.5, 0.1)),
                    degrade(0, 90, 0, 90 - h, "#1E6E6E", "#4EB872", "#B8F29A"),
                )

    # 1.5 -- Cichlidés ---------------------------------------------------------

    def cichlide(x, y, e, sens, tons, motif, angle=0, bouche=False):
        """Poisson du lac ; tons = (dos, flanc, ventre, nageoires, motif)."""
        dos, flanc, ventre, nage, marque = tons
        with repere(x, y, e, angle, sens):
            # Caudale, dorsale et anale
            queue = trace(
                (-10.0, -1.6),
                (-13.6, -5.0, -17.4, -5.6),
                (-16.0, 0, -17.2, 5.4),
                (-13.6, 4.4, -10.0, 1.7),
            )
            remplir(queue, degrade(-17, 0, -10, 0, nage, flanc))
            dorsale = trace(
                (4.6, -4.8),
                (3.0, -8.6, -1.0, -8.0),
                (-6.0, -7.6, -11.6, -8.0),
                (-12.4, -5.6, -9.4, -2.4),
                (-2.0, -4.6, 4.6, -4.8),
            )
            remplir(dorsale, degrade(0, -8, 0, -3, nage, dos))
            anale = trace((-2.4, 4.4), (-4.0, 7.0, -10.4, 7.6), (-10.8, 4.8, -9.0, 2.2))
            remplir(anale, degrade(0, 2, 0, 7, flanc, nage))
            remplir(
                trace((2.6, 4.6), (0.4, 8.0, -2.6, 9.6), (-1.4, 6.4, -0.6, 4.6)), nage
            )
            for k in range(9):
                ligne(
                    3.0 - 1.6 * k,
                    -4.6 + 0.16 * k,
                    2.0 - 1.6 * k,
                    -7.6,
                    rgba(marque, 130),
                    0.16,
                )
            for k in range(6):
                ligne(
                    -10.6,
                    -1.2 + 0.5 * k,
                    -16.2,
                    -4.0 + 1.6 * k,
                    rgba(marque, 130),
                    0.16,
                )
            for px, py in (
                (-5.8, 5.6),
                (-7.6, 5.8),
                (-9.0, 5.2),
            ):  # ocelles en forme d'œufs
                ovale(px, py, 0.62, 0.62, "#FFF27E")
                trait(
                    trace((px + 0.62, py), (px, py + 1.2, px - 0.62, py), ferme=False),
                    rgba("#E2602E", 150),
                    0.14,
                )
            corps = trace(
                (11.6, 0.6),
                (8.4, -4.6, 1.4, -5.6),
                (-5.0, -5.8, -10.6, -1.9),
                (-10.6, 1.9),
                (-4.6, 5.0, 1.0, 5.2),
                (8.0, 5.2, 11.6, 0.6),
            )
            remplir(corps, degrade(0, -5.6, 0, 5.2, dos, flanc, flanc, ventre))
            with decoupe(corps):
                if motif == "barres":
                    for k in range(6):
                        px = 3.6 - 2.4 * k
                        remplir(
                            trace(
                                (px - 0.7, -6),
                                (px + 0.8, -6),
                                (px + 0.5, 0, px + 0.1, 4.6),
                                (px - 0.3, 4.6),
                                (px - 0.6, 0, px - 0.7, -6),
                            ),
                            rgba(marque, 215),
                        )
                elif motif == "rayures":
                    for yy, l in ((-3.9, 1.0), (-0.4, 1.3)):
                        courbe(9.0, yy + 0.8, 0, yy - 0.3, -11, yy * 0.4, marque, l)
                elif motif == "masque":
                    remplir(
                        trace((3.8, -7), (6.2, 0, 3.2, 7), (14, 7), (14, -7)), marque
                    )
                    for k in range(6):
                        courbe(
                            2.6 - 2.2 * k,
                            -5,
                            2.0 - 2.2 * k,
                            0,
                            2.6 - 2.2 * k,
                            4.6,
                            rgba(marque, 120),
                            0.6,
                        )
                elif motif == "taches":
                    alea = random.Random(6)
                    for _ in range(16):
                        ovale(
                            alea.uniform(-10, 6),
                            alea.uniform(-4.6, 3.6),
                            alea.uniform(0.6, 1.5),
                            alea.uniform(0.5, 1.0),
                            rgba(marque, 215),
                        )
                if detail:  # écailles
                    for j in range(7):
                        for i in range(9):
                            px, py = 3.0 - 1.55 * i + 0.75 * (j % 2), -4.0 + 1.35 * j
                            courbe(
                                px,
                                py - 0.62,
                                px - 0.95,
                                py,
                                px,
                                py + 0.62,
                                rgba("#FFFFFF", 95),
                                0.16,
                            )
                halo(2, -3.4, 7, 1.9, "#FFFFFF", 150)
                courbe(5.0, -4.2, 3.2, 0, 5.0, 3.8, rgba("#1E1E3E", 110), 0.34)
            remplir(
                trace((3.0, 0.8), (-0.6, 0.0, -2.6, 2.6), (-0.4, 4.0, 3.0, 2.2)),
                rgba(QColor(nage), 235),
            )
            for k in range(3):
                ligne(
                    2.6, 1.3 + 0.3 * k, -1.4, 1.9 + 0.6 * k, rgba("#FFFFFF", 150), 0.14
                )
            if bouche:
                ovale(11.0, 0.9, 1.0, 1.5, "#4E1E3E")
                trait(
                    trace((11.8, -0.6), (12.8, 0.9, 11.6, 2.5), ferme=False),
                    ventre,
                    0.6,
                )
            else:
                courbe(11.6, 0.8, 10.2, 1.4, 9.2, 1.0, rgba("#1E1E3E", 190), 0.3)
            oeil(7.6, -1.5, 1.05, "#FFD23E")

    BLEU = ("#1E4EE2", "#3E9EFF", "#B2EAFF", "#8ED2FF", "#0E1652")
    CITRON = ("#F2C21E", "#FFE23E", "#FFF8B2", "#FFF27E", "#2A2436")
    FEU = ("#F25A1E", "#FF8E3E", "#FFD29A", "#FF6E3E", "#C8321E")
    PAON = ("#F27E1E", "#FFB23E", "#FF7E2E", "#5EC2FF", "#1E3EC2")
    VIOLET = ("#6E2EC2", "#B27EFF", "#F2D2FF", "#E29EFF", "#2E1272")
    ZEBRE = ("#FFD23E", "#FFF2A2", "#FFFFFF", "#FFE27E", "#1E1A3E")
    SABLE = ("#C8A872", "#FFF2D2", "#FFFFFF", "#F2D29A", "#7E4E3A")

    def alevins(x, y):
        """Les petits rejoignent la bouche de leur mère."""
        alea = random.Random(40)
        for k in range(20):
            t = k / 19
            px, py = x - 1.4 - 9.4 * t + alea.uniform(-0.8, 0.8), y + alea.uniform(
                -1, 1
            ) * (0.8 + 4.6 * t)
            with repere(px, py, 0.5, alea.uniform(-16, 16) + (y - py) * 4):
                remplir(
                    trace(
                        (1.6, 0),
                        (0.4, -1.0, -1.2, -0.2),
                        (-2.4, -1.0),
                        (-2.2, 0.0),
                        (-2.4, 1.0),
                        (-1.2, 0.2),
                        (0.4, 1.0, 1.6, 0),
                    ),
                    alea.choice(("#FFE27E", "#FFF2B2", "#FFC85E")),
                )
                ovale(0.8, -0.2, 0.26, 0.26, "#141022")

    # 1.6 -- Frise et drapeau --------------------------------------------------

    def frise():
        """Pagne chitenge : soleils levants et losanges."""
        remplir(rect(-1, 93.8, 102, 8), "#140E16")
        remplir(rect(-1, 93.8, 102, 0.5), "#FFD23E")
        p = 8.5
        for k in range(13):
            x = 2.4 + p * k
            fond = ("#1E8E4A", "#E2A82E")[k % 2]
            remplir(rect(x - p / 2 + 0.2, 94.8, p - 0.4, 6), fond)
            for a in range(9):
                t = math.radians(-180 + 22.5 * a)
                remplir(
                    trace(
                        (x + 2.0 * math.cos(t - 0.12), 99.6 + 2.0 * math.sin(t - 0.12)),
                        (x + 3.6 * math.cos(t), 99.6 + 3.6 * math.sin(t)),
                        (x + 2.0 * math.cos(t + 0.12), 99.6 + 2.0 * math.sin(t + 0.12)),
                    ),
                    "#FFF2D2",
                )
            ovale(x, 99.6, 1.8, 1.8, "#D2202E")
            ovale(x, 99.6, 0.9, 0.9, "#FFD23E")
            remplir(rect(x - p / 2 + 0.2, 99.6, p - 0.4, 2), "#140E16")
            for j in range(5):
                remplir(
                    trace(
                        (x - 3.4 + 1.7 * j - 0.7, 100.4),
                        (x - 3.4 + 1.7 * j, 99.8),
                        (x - 3.4 + 1.7 * j + 0.7, 100.4),
                    ),
                    "#FFF2D2",
                )

    def drapeau():
        l, h = 21.0, 14.0
        with cadre_drapeau(l, h):
            for k, c in enumerate(("#000000", "#CE1126", "#339E35")):
                remplir(rect(0, k * h / 3, l, h / 3 + 0.05), c)
            x, y = l / 2, h / 3 - 0.34
            with decoupe(rect(0, 0, l, y)):
                ovale(x, y + 0.9, 3.0, 3.0, "#CE1126")
            for k in range(31):
                t = math.radians(-180 + 6 * k)
                ligne(
                    x + 3.3 * math.cos(t),
                    y + 3.0 * math.sin(t) * 0.98,
                    x + 4.5 * math.cos(t),
                    y + 4.0 * math.sin(t),
                    "#CE1126",
                    0.26,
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
        soleil_levant()
        rivage()
        baobab(10.0, 37.8, 0.8)
        pirogue(38.0, 40.6, 0.86)
        eau()
        fond()
        cichlide(52, 51.0, 0.34, -1, CITRON, "uni")
        cichlide(60, 49.4, 0.3, -1, CITRON, "uni")
        cichlide(45, 48.8, 0.28, -1, CITRON, "uni")
        cichlide(9.0, 50.6, 0.42, 1, BLEU, "barres", 8)
        cichlide(20.4, 47.8, 0.36, 1, BLEU, "barres", 4)
        cichlide(93, 50.0, 0.46, -1, VIOLET, "barres", -6)
        cichlide(8.4, 77.4, 0.52, 1, FEU, "uni", 6)
        cichlide(38.0, 79.6, 0.48, 1, VIOLET, "barres", 18)
        cichlide(58.4, 81.4, 0.44, -1, SABLE, "taches", -14)
        cichlide(90.0, 77.4, 0.6, -1, BLEU, "barres", -8)
        cichlide(39.4, 62.0, 0.6, 1, ZEBRE, "rayures", -5)
        cichlide(76.0, 52.6, 0.5, -1, FEU, "uni", 14)
        cichlide(18.0, 66.0, 1.12, 1, PAON, "masque", -4)
        alevins(56.6, 68.4)
        cichlide(71.4, 67.0, 1.16, -1, CITRON, "barres", 0, True)
        aigle(81.0, 31.0, 0.94, -1)
        frise()
        assombrir_bords("#0E1246", 90)
        drapeau()
    finally:
        painter.restore()
