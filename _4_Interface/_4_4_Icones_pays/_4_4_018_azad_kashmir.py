################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.018 – Azad Cachemire                                                     #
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


def draw_azad_kashmir_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    L'écureuil volant laineux, un mètre de la truffe au bout de la queue, était resté sans la
    moindre observation pendant environ 70 ans, jusqu'à sa redécouverte en 1994 ; on l'a depuis
    retrouvé dans la vallée de la Neelum. Ici, un naturaliste le cherche aux jumelles depuis le
    petit téléphérique, du mauvais côté : l'animal plane juste dans son dos, en faisant un clin
    d'œil, sous les yeux d'un enfant et d'une chèvre. Rivière turquoise, forêts de cèdres, maisons
    de bois aux toits de tôle colorée. Zone disputée : pas de drapeau. Frise en noyer sculpté.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (86.0, 11.0)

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

    def assombrir_bords(couleur, alpha, x=52, y=46):
        bords = QRadialGradient(QPointF(x, y), 78)
        bords.setColorAt(0.6, rgba(couleur, 0))
        bords.setColorAt(1.0, rgba(couleur, alpha))
        painter.fillRect(QRectF(0, 0, 100, 100), QBrush(bords))

    # 1.2 -- La vallée ---------------------------------------------------------

    def membre(points, largeurs, couleur):
        """Patte ou bras, articulation arrondie."""
        p = ruban(lisser(points, 8), largeurs)
        p.addEllipse(QPointF(*points[0]), largeurs[0], largeurs[0])
        p.addEllipse(QPointF(*points[-1]), largeurs[-1], largeurs[-1])
        p.setFillRule(Qt.FillRule.WindingFill)
        remplir(p, couleur)

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 60),
            degrade(0, 0, 0, 44, "#0E7EC2", "#3EB2DE", "#A2E6EA", "#F2FFF2"),
        )
        x, y = SOLEIL
        rayons(x, y, 16, 110, "#FFFFFF", 28)
        halo(x, y, 22, 20, "#FFFBD2", 235)
        ovale(x, y, 4.6, 4.6, "#FFFFF2")
        alea = random.Random(3)
        nuage(20.0, 13.0, 13.0, 6.0, "#FFFFFF", "#F2FAFF", "#A8D2EA", alea)
        nuage(58.0, 9.0, 8.0, 3.6, "#FFFFFF", "#F2FAFF", "#A8D2EA", alea, 18)

    def sapin(x, y, h, tons):
        """Cèdre de l'Himalaya : étages de branches, ombre d'un côté."""
        sombre, moyen, clair = tons
        ligne(x, y, x, y - 0.3 * h, "#5E3E3A", 0.06 * h)
        for k in range(4 if h > 5 else 3):
            t = k / 4
            b, l = y - (0.1 + 0.62 * t) * h, 0.27 * h * (1 - 0.72 * t)
            haut = b - 0.4 * h
            remplir(
                trace(
                    (x - l, b),
                    (x - 0.4 * l, b - 0.1 * h, x, haut),
                    (x + 0.4 * l, b - 0.1 * h, x + l, b),
                    (x + 0.4 * l, b - 0.02 * h),
                    (x, b + 0.05 * h),
                    (x - 0.4 * l, b - 0.02 * h),
                ),
                sombre if k == 0 else moyen,
            )
            remplir(
                trace(
                    (x + 0.05 * l, haut + 0.06 * h),
                    (x + 0.4 * l, b - 0.1 * h, x + 0.94 * l, b - 0.01 * h),
                    (x + 0.4 * l, b - 0.05 * h),
                ),
                clair,
            )

    FORET = ("#0E5E56", "#1E8262", "#5EB66E")
    FORET_LOIN = ("#3E8E8E", "#56A892", "#8ECEA2")

    def versants():
        alea = random.Random(21)
        montagne(
            [
                (18, 44),
                (28, 27.0),
                (35, 32.0),
                (47, 15.0),
                (56, 27.0),
                (63, 21.0),
                (72, 34.0),
                (82, 44),
            ],
            62,
            "#7E9EC2",
            "#4E6EA2",
            alea,
            ("#FFFFFF", "#A8C6EE"),
            36.0,
        )
        brume(34, 32, "#E2FAF2", 235)
        # Versants lointains, puis proches
        for pts, tons, h, n, graine in (
            (
                [(-3, 30.0), (12, 38.0), (26, 47.0), (46, 62.0)],
                ("#4E9E96", "#8ED2A8"),
                3.6,
                64,
                1,
            ),
            (
                [(103, 31.0), (90, 39.0), (76, 48.0), (57, 62.0)],
                ("#4E9E96", "#8ED2A8"),
                3.6,
                64,
                2,
            ),
            (
                [(-3, 42.0), (10, 48.0), (22, 57.0), (34, 66.0)],
                ("#2E8E6E", "#8ED27E"),
                5.6,
                46,
                3,
            ),
            (
                [(103, 46.0), (92, 50.0), (80, 57.0), (68, 66.0)],
                ("#2E8E6E", "#8ED27E"),
                5.6,
                46,
                4,
            ),
        ):
            axe = lisser(pts, 8)
            remplir(
                trace(*axe, (axe[-1][0], 80), (axe[0][0], 80)),
                degrade(0, pts[0][1], 0, 72, *tons),
            )
            tirage = random.Random(graine)
            arbres = []
            for _ in range(nombre(n)):
                i = tirage.randrange(len(axe))
                x, y = axe[i]
                arbres.append(
                    (
                        y + tirage.random() ** 1.4 * 15 + 1.0,
                        x + tirage.uniform(-1.4, 1.4),
                    )
                )
            for y, x in sorted(arbres):
                if y < 72:
                    sapin(
                        x,
                        y,
                        h * tirage.uniform(0.8, 1.25),
                        FORET_LOIN if h < 4 else FORET,
                    )

    def riviere():
        painter.fillRect(
            QRectF(-1, 63, 102, 33),
            degrade(0, 63, 0, 93, "#A2DA7E", "#6EC26E", "#3E9E5E"),
        )
        remplir(
            trace(
                *lisser(
                    [
                        (-2, 66.0),
                        (14, 64.6),
                        (30, 65.0),
                        (44, 61.6),
                        (56, 62.0),
                        (68, 64.6),
                        (82, 62.8),
                        (102, 65.0),
                    ],
                    6,
                ),
                (102, 80),
                (-2, 80)
            ),
            degrade(0, 62, 0, 80, "#AEE28E", "#8ED27E", rgba("#6EC26E", 0)),
        )
        alea = random.Random(9)
        for x, y, rx in (
            (38.0, 63.6, 3.0),
            (43.4, 62.2, 2.6),
            (58.0, 62.6, 2.8),
            (63.6, 64.0, 3.2),
            (69.6, 64.4, 2.6),
            (90.0, 63.6, 3.4),
            (96.6, 64.6, 3.4),
        ):
            feuillu(x, y, rx, 1.5, "#1E7E5E", "#4EAE6A", "#A8DE7E", alea, 0.8)
        axe = lisser(
            [
                (51.0, 60.0),
                (56.0, 63.4),
                (51.0, 68.0),
                (57.0, 74.0),
                (66.0, 81.0),
                (69.0, 99.0),
            ],
            10,
        )
        largeurs = (0.8, 2.4, 4.0, 6.4, 10.0, 15.0)
        remplir(
            ruban(axe, [1.14 * l + 0.5 for l in largeurs]),
            degrade(0, 58, 0, 94, "#F2F2DE", "#D2DEDA"),
        )
        eau = ruban(axe, largeurs)
        remplir(eau, degrade(0, 58, 0, 94, "#B2F6EA", "#4EDCD2", "#1EB6C2", "#0E8EB2"))
        alea = random.Random(14)
        with decoupe(eau):
            n = len(axe)
            for _ in range(nombre(64)):
                i, u = alea.randrange(n - 7), alea.uniform(-0.94, 0.94)
                bouts = []
                for j in (i, i + 3, i + 6):
                    k = min(int(j / (n - 1) * 5), 4)
                    l = largeurs[k] + (largeurs[k + 1] - largeurs[k]) * (
                        j / (n - 1) * 5 - k
                    )
                    bouts.append(
                        (axe[j][0] - u * l, axe[j][1] + 0.1 * l * math.sin(9 * u))
                    )
                courbe(
                    *bouts[0],
                    *bouts[1],
                    *bouts[2],
                    rgba("#FFFFFF", 120),
                    0.16 + 0.36 * i / n
                )
        for x, y, rx, ry in (
            (49.0, 78.0, 2.6, 1.6),
            (54.6, 84.6, 3.2, 2.0),
            (82.0, 86.0, 3.4, 2.2),
            (64.6, 80.6, 1.9, 1.1),
            (75.6, 91.0, 2.6, 1.4),
            (48.6, 90.6, 3.8, 2.4),
        ):
            rocher(x, y, rx, ry, "#F2F2E6", "#B2BEC2", "#5E7E92", alea)

    def maison(x, y, e, toit, sens=1):
        """Maison de bois, balcon et toit de tôle."""
        vif, fonce = toit
        with repere(x, y, e, 0, sens):
            ovale(1, 0.2, 10, 1.2, rgba("#1E5E4E", 120))
            remplir(rect(-7, -3.0, 14, 3.2), degrade(-7, 0, 7, 0, "#B2AEA2", "#7E7E82"))
            for k in range(6):
                ligne(-6.6 + 2.4 * k, -1.4, -5.0 + 2.4 * k, -1.4, "#E2DED2", 0.4)
            remplir(
                rect(-7, -9.4, 14, 6.6),
                degrade(-7, 0, 7, 0, "#E2AE72", "#B27A4E", "#8E5642"),
            )
            for k in range(5):
                ligne(-7, -8.2 + 1.3 * k, 7, -8.2 + 1.3 * k, rgba("#6E3E32", 150), 0.24)
            for px in (-4.6, 0.0, 4.6):
                remplir(rect(px - 1.2, -7.8, 2.4, 3.2), "#5E3232")
                remplir(rect(px - 0.9, -7.5, 1.8, 2.6), "#FFE28E")
                ligne(px, -7.5, px, -4.9, "#5E3232", 0.3)
                ligne(px - 0.9, -6.3, px + 0.9, -6.3, "#5E3232", 0.3)
            ligne(-8, -3.0, 8, -3.0, "#6E3E32", 0.8)
            ligne(-8, -4.6, 8, -4.6, "#F2C68E", 0.44)
            for k in range(11):
                ligne(-8 + 1.6 * k, -4.6, -8 + 1.6 * k, -3.0, "#F2C68E", 0.3)
            remplir(
                trace((-9.4, -9.0), (-6.0, -14.6), (6.0, -14.6), (9.4, -9.0)),
                degrade(-9, 0, 9, 0, mix(vif, "#FFFFFF", 0.3), vif, fonce),
            )
            for k in range(9):
                t = -1 + k / 4
                ligne(6.0 * t, -14.6, 9.4 * t, -9.0, rgba(fonce, 170), 0.24)
            ligne(-9.4, -9.0, 9.4, -9.0, mix(vif, "#FFFFFF", 0.5), 0.5)

    def village():
        alea = random.Random(33)
        for x, y, h in (
            (3.0, 73.0, 9.0),
            (36.0, 71.0, 7.0),
            (40.6, 74.0, 8.0),
            (30.6, 72.0, 7.4),
        ):
            sapin(x, y, h, FORET)
        maison(7.0, 76.6, 0.56, ("#3E7ED2", "#1E4E9E"))
        for k in range(4):  # maïs en rangs
            for j in range(12):
                x, y = 26.4 + 1.3 * j + 0.5 * k, 78.0 + 1.5 * k
                ligne(x, y, x + 0.1, y - 2.2, "#3E9E4E", 0.4)
                courbe(x, y - 1.0, x + 0.7, y - 2.0, x + 0.9, y - 1.0, "#8ED25E", 0.28)
                ovale(x, y - 2.3, 0.26, 0.5, "#FFD24E")
        maison(11.0, 90.0, 0.94, ("#E2464E", "#9E1E3E"))
        maison(33.0, 91.0, 0.82, ("#2EAE8E", "#0E6E6A"), -1)
        herbes(150, (-2, 86, 48, 95), 2.2, ("#2E8E4E", "#5EB65E", "#A2DE7E"), alea, 0.1)
        for _ in range(nombre(30)):
            x, y = alea.uniform(0, 45), alea.uniform(90.0, 92.6)
            corolle(
                x,
                y,
                0.9,
                5,
                alea.uniform(0, 70),
                alea.choice(("#F25E8E", "#FFFFFF", "#FFC23E", "#A26ED2")),
                "#FFF2B2",
                0.5,
            )
        for x, y, h in ((92.0, 80.0, 13.0), (99.0, 86.0, 19.0), (90.0, 92.0, 15.0)):
            sapin(x, y, h, FORET)

    # 1.3 -- Le téléphérique ---------------------------------------------------

    def cable():
        for x, y, h in ((3.6, 44.0, 12.0),):
            for d in (-1.6, 1.6):
                ligne(x + d, y + 6, x + 0.4 * d, y - h + 4, "#6E4A3E", 0.8)
            for k in range(4):
                ligne(
                    x - 1.4 + 0.22 * k,
                    y + 3 - 3 * k,
                    x + 1.4 - 0.22 * k,
                    y + 0.6 - 3 * k,
                    "#8E5E4A",
                    0.4,
                )
        trait(trace((3.6, 36.0), (44.0, 45.0, 101, 27.0), ferme=False), "#2E3A5E", 0.5)
        trait(trace((3.6, 35.8), (44.0, 44.8, 101, 26.8), ferme=False), "#A8BECE", 0.2)

    def enfant():
        """Tourné vers la gauche, bouche bée, le doigt tendu. Origine à la taille."""
        peau, ombre = "#D29A72", "#A26A52"
        remplir(
            trace((-3.0, 1.0), (-3.4, -4.4, 0, -5.0), (3.4, -4.4, 3.2, 1.0)),
            degrade(-3, 0, 3, 0, "#F2667E", "#C22E5E"),
        )
        membre([(-2.4, -3.6), (-5.2, -4.4), (-8.0, -6.6)], (1.1, 0.95, 0.8), "#F2667E")
        ovale(-8.4, -7.0, 0.95, 0.9, peau)
        membre([(-8.8, -7.3), (-10.4, -8.6)], (0.42, 0.34), peau)
        ovale(-0.4, -8.2, 3.7, 3.7, radial(-1.8, -9.4, 5.6, "#EAB68A", peau, ombre))
        ovale(3.0, -7.8, 0.8, 1.0, ombre)
        remplir(
            trace(
                (-4.4, -9.4),
                (-4.6, -13.4, -0.4, -13.8),
                (3.8, -13.6, 3.8, -8.8),
                (0, -10.8, -4.4, -9.4),
            ),
            degrade(-4, 0, 4, 0, "#3E9EDA", "#1E5EA2"),
        )
        ligne(-4.4, -9.6, 3.7, -9.4, "#FFE28E", 0.8)
        ovale(-0.4, -14.2, 1.1, 1.0, "#FFE28E")
        for x in (-2.6, 0.4):
            ovale(x, -8.2, 0.95, 1.1, "#FFFFFF")
            ovale(x - 0.36, -8.4, 0.52, 0.6, "#1E1422")
            ovale(x - 0.5, -8.6, 0.16, 0.18, "#FFFFFF")
        ovale(-1.5, -5.9, 0.95, 1.15, "#7E2A3A")
        ovale(-1.4, -5.3, 0.6, 0.44, "#F27E8E")

    def chevre_ebahie():
        """Chèvre blanche accoudée à la nacelle, tournée vers la gauche."""
        blanc, creme, ombre = "#FFFFFF", "#F2E6DA", "#B2A2AE"
        membre(
            [(1.6, -1.0), (-0.2, -4.6), (-1.6, -8.0)],
            (3.0, 2.3, 1.9),
            degrade(-3, 0, 4, 0, blanc, creme, ombre),
        )
        for d in (0.8, 0.0):  # cornes
            remplir(
                ruban(
                    lisser(
                        [
                            (-0.6 + d, -11.4),
                            (1.0 + d, -14.4),
                            (3.4 + d, -15.0),
                            (4.6 + d, -13.4),
                        ],
                        7,
                    ),
                    (0.7, 0.56, 0.4, 0.1),
                ),
                "#8E6E5E" if d else "#C2A27E",
            )
        tete = trace(
            (0.6, -11.6),
            (-1.6, -12.6, -3.6, -10.8),
            (-6.8, -9.4, -7.8, -7.8),
            (-8.0, -6.4, -6.2, -6.4),
            (-3.0, -6.0, -0.6, -6.6),
            (1.6, -8.4, 0.6, -11.6),
        )
        remplir(tete, degrade(-8, -10, 1, -7, blanc, creme))
        remplir(
            trace(
                (-6.8, -6.5),
                (-4.4, -6.3, -2.6, -6.4),
                (-2.6, -4.0, -4.6, -3.9),
                (-6.6, -4.2, -6.8, -6.5),
            ),
            "#8E3A4A",
        )
        remplir(
            trace(
                (-6.6, -4.6),
                (-4.6, -3.2, -2.0, -5.4),
                (-2.4, -3.0, -4.4, -2.9),
                (-6.4, -3.2, -6.6, -4.6),
            ),
            creme,
        )
        remplir(
            trace(
                (-4.6, -3.2),
                (-3.4, -3.2),
                (-4.2, 0.4, -5.0, 0.6),
                (-5.2, -1.6, -4.6, -3.2),
            ),
            "#E2D2C6",
        )
        ovale(-7.4, -7.8, 0.4, 0.3, "#5E3E4E")
        remplir(
            trace(
                (0.2, -10.4),
                (3.4, -10.2, 3.6, -6.4),
                (2.4, -5.0, 1.4, -7.0),
                (0.6, -8.4, 0.2, -10.4),
            ),
            "#E2C2B2",
        )
        ovale(-3.2, -9.6, 1.2, 1.35, "#FFFFFF")
        ovale(-3.7, -9.7, 0.62, 0.72, "#1E1422")
        ovale(-3.9, -10.0, 0.2, 0.22, "#FFFFFF")
        trait(
            trace((-4.3, -9.8), (-3.2, -11.6, -2.0, -9.8), ferme=False), "#8E7A86", 0.26
        )

    def naturaliste():
        """Tourné vers la droite, jumelles vissées aux yeux. Origine à la taille."""
        peau, ombre = "#F2C2A2", "#C28A76"
        remplir(
            trace((-4.0, 1.0), (-4.6, -5.6, 0, -6.4), (4.4, -5.6, 4.0, 1.0)),
            degrade(-4, 0, 4, 0, "#8E7A4E", "#D2BE82", "#A28E5E"),
        )
        remplir(trace((-1.0, -6.2), (2.2, -6.2), (0.8, -2.8)), "#E2464E")
        ovale(0.4, -9.8, 4.0, 4.1, radial(2.4, -11, 6.4, "#FFDCC2", peau, ombre))
        ovale(-2.6, -9.2, 0.9, 1.2, ombre)
        remplir(
            trace(
                (-3.0, -8.4),
                (-1.0, -5.2, 2.6, -5.6),
                (4.4, -6.4, 4.2, -8.0),
                (1.6, -7.0, -0.6, -9.4),
            ),
            "#C2622E",
        )  # barbe
        courbe(1.6, -7.5, 2.8, -7.0, 3.8, -7.7, "#5E2A22", 0.4)
        # Chapeau
        remplir(
            trace((-3.8, -11.8), (-3.8, -16.0, 0.4, -16.0), (4.4, -16.0, 4.4, -11.8)),
            degrade(-4, 0, 4, 0, "#A28E5E", "#E2D2A2", "#C2AE7E"),
        )
        remplir(
            trace((-3.9, -13.0), (4.5, -13.0), (4.5, -11.7), (-3.9, -11.7)), "#7E3E2E"
        )
        remplir(
            trace((-6.6, -11.2), (0, -13.4, 7.6, -11.4), (0, -10.2, -6.6, -11.2)),
            degrade(0, -12.6, 0, -10.4, "#E2D2A2", "#8E7A4E"),
        )
        # Jumelles
        for dy, c in ((-0.5, "#1E2236"), (0.5, "#3E4666")):
            remplir(
                trace(
                    (3.0, -10.4 + dy),
                    (6.4, -10.8 + dy),
                    (6.4, -11.2 + dy),
                    (10.4, -11.6 + dy),
                    (10.4, -7.8 + dy),
                    (6.4, -8.2 + dy),
                    (6.4, -8.6 + dy),
                    (3.0, -8.8 + dy),
                ),
                c,
            )
        ovale(10.5, -9.2, 0.7, 1.9, "#8EE2F2")
        ovale(10.6, -9.8, 0.26, 0.6, "#FFFFFF")
        # Bras
        membre(
            [(-2.6, -4.2), (1.8, -2.6), (6.2, -7.2)],
            (1.6, 1.3, 1.0),
            degrade(-3, 0, 6, 0, "#A28E5E", "#D2BE82"),
        )
        ovale(6.6, -7.8, 1.25, 1.1, peau)

    def affichette(x, y):
        """Avis de recherche : l'écureuil et un point d'interrogation."""
        with repere(x, y, 1, -4):
            remplir(rect(-4.1, -4.9, 8.8, 10.0), rgba("#3E1E2E", 90))
            remplir(rect(-4.4, -5.2, 8.8, 10.0), "#FFF6DE")
            gris = "#4E5E82"
            remplir(
                trace(
                    (-3.4, -2.2),
                    (0, -3.2, 3.4, -2.2),
                    (2.2, -0.6, 2.4, 1.4),
                    (0, 1.0, -2.4, 1.4),
                    (-2.2, -0.6, -3.4, -2.2),
                ),
                gris,
            )
            trait(trace((0, 0.8), (-0.6, 3.6, -3.4, 2.6), ferme=False), gris, 1.0)
            ovale(0, -3.2, 1.3, 1.15, gris)
            for d in (-0.95, 0.95):
                ovale(d, -4.1, 0.52, 0.55, gris)
                ovale(0.46 * d, -3.3, 0.24, 0.28, "#FFF6DE")
            trait(
                trace(
                    (1.2, 2.3),
                    (1.4, 1.6, 2.2, 1.7),
                    (3.0, 1.9, 2.6, 2.7),
                    (2.1, 3.0, 2.1, 3.5),
                    ferme=False,
                ),
                "#D2283E",
                0.5,
            )
            ovale(2.1, 4.3, 0.34, 0.34, "#D2283E")

    def nacelle():
        """Cabine de bois peinte comme les camions. Origine au milieu du plancher."""
        # Suspente
        ligne(0, -31.4, 0, -24.4, "#3E4A6E", 1.0)
        for x in (-2.0, 2.0):
            ovale(x, -32.2, 1.5, 1.5, "#2E3A5E")
            ovale(x, -32.2, 0.7, 0.7, "#C2D2E2")
        ligne(-2.6, -31.0, 2.6, -31.0, "#3E4A6E", 1.0)
        for x in (-12.6, 12.6):
            ligne(x, -23.6, x, -1, "#7E2E3E", 1.0)
        with repere(-6.6, -7.4, 0.94):
            chevre_ebahie()
        with repere(0.6, -7.8, 0.84):
            enfant()
        with repere(8.0, -7.4, 0.82):
            naturaliste()
        # Toit
        remplir(
            trace((-15.0, -23.0), (-11.6, -26.6, 0, -26.6), (11.6, -26.6, 15.0, -23.0)),
            degrade(0, -26, 0, -23, "#FFD24E", "#F29A2E"),
        )
        for k in range(15):
            remplir(
                trace((-15 + 2 * k, -23.1), (-13 + 2 * k, -23.1), (-14 + 2 * k, -21.4)),
                ("#E2344E", "#2EAE8E", "#FFFFFF")[k % 3],
            )
        ligne(-15.0, -23.0, 15.0, -23.0, "#C2283E", 0.7)
        # Caisse
        caisse = QPainterPath()
        caisse.addRoundedRect(QRectF(-14.0, -9.0, 28.0, 10.0), 1.0, 1.0)
        remplir(caisse, degrade(0, -9, 0, 1, "#E2344E", "#B21E46"))
        remplir(
            rect(-13.0, -7.8, 26.0, 7.6), degrade(0, -8, 0, 0, "#1E8EA2", "#0E5E7E")
        )
        for s in (-1, 1):
            corolle(8.6 * s, -4.0, 2.9, 8, 0, "#F2667E", "#FFF2C2", 0.5)
            ovale(8.6 * s, -4.0, 0.8, 0.8, "#FFD24E")
            for a in (30, 150, 210, 330):
                plume(
                    8.6 * s + 2.6 * math.cos(math.radians(a)),
                    -4.0 + 2.2 * math.sin(math.radians(a)),
                    a,
                    2.2,
                    0.6,
                    "#8EDE6E",
                )
        for k in range(14):
            ovale(-13.0 + 2.0 * k, -8.4, 0.42, 0.42, "#FFE28E")
            ovale(-13.0 + 2.0 * k, 0.4, 0.42, 0.42, "#FFE28E")
        affichette(0, -4.0)

    # 1.4 -- L'écureuil volant -------------------------------------------------

    def ecureuil():
        """Vol plané, ventre vers nous, clin d'œil. Origine au milieu du corps."""
        dos, gris, clair, bord = "#5E6A86", "#94A2BA", "#E2E8F0", "#46506E"
        # Queue en panache
        axe = lisser(
            [(-1.0, 11.0), (-6.0, 19.0), (-15.6, 23.0), (-25.6, 18.0), (-31.0, 7.0)], 10
        )
        panache = (2.2, 3.8, 5.2, 5.0, 0.6)
        remplir(ruban(axe, panache), degrade(-31, 4, -4, 20, bord, dos, gris))
        remplir(ruban(axe, panache, -0.62, 0.3), rgba("#C2CEDE", 90))
        poils = random.Random(8)
        lots = [QPainterPath() for _ in range(3)]
        n = len(axe) - 1
        for _ in range(nombre(210)):
            i = poils.randrange(3, n)
            (xa, ya), (xb, yb) = axe[i - 1], axe[i]
            d = math.hypot(xb - xa, yb - ya) or 1
            tx, ty = (xb - xa) / d, (yb - ya) / d
            k = min(int(i / n * 4), 3)
            l = panache[k] + (panache[k + 1] - panache[k]) * (i / n * 4 - k)
            u = poils.choice((-1, 1)) * poils.uniform(0.3, 1.0) ** 0.5
            x, y = xb - ty * u * l * 0.96, yb + tx * u * l * 0.96
            lot = poils.choice(lots)
            lot.moveTo(x, y)
            lot.quadTo(
                x + 1.2 * tx - ty * 0.3 * u,
                y + 1.2 * ty + tx * 0.3 * u,
                x + 2.4 * tx - ty * 1.1 * u,
                y + 2.4 * ty + tx * 1.1 * u,
            )
        for lot, c in zip(lots, (bord, "#A8B6CC", dos)):
            trait(lot, c, 0.24)
        # Membrane
        cote = [(20.6, -9.6), (21.0, -3.0), (20.2, 4.0), (17.6, 12.0)]
        ourlet = [(-x, y) for x, y in cote]
        voile = trace(
            *lisser(cote, 6),
            (9.0, 11.0, 2.6, 15.0),
            (0, 16.2, -2.6, 15.0),
            (-9.0, 11.0, -17.6, 12.0),
            *lisser(ourlet[::-1], 6),
            (-12.0, -9.0, -5.0, -12.6),
            (0, -14.6, 5.0, -12.6),
            (12.0, -9.0, 20.6, -9.6)
        )
        remplir(voile, degrade(-21, -8, 21, 10, "#B2BED2", gris, "#7E8CA8"))
        with decoupe(voile):
            halo(0, 1.0, 19.0, 19.0, clair, 255)
            for s in (-1, 1):  # plis de la peau tendue
                for k in range(4):
                    courbe(
                        5.0 * s,
                        -5.0 + 4.0 * k,
                        12.0 * s,
                        -5.4 + 4.6 * k,
                        20.0 * s,
                        -5.0 + 5.0 * k,
                        rgba(dos, 80),
                        0.26,
                    )
        for s in (-1, 1):  # frange de laine
            bout = [(s * x, y) for x, y in cote]
            pelage(
                bout, 0.7, 2.0, 0.75 * s, 0.6, (bord, dos, "#D2DAE6"), 0.26, 11 + s, 90
            )
            pelage(
                [(17.0 * s, 12.0), (9.0 * s, 12.2), (3.6 * s, 14.4)],
                0.5,
                1.7,
                0.3 * s,
                0.9,
                (bord, dos, "#D2DAE6"),
                0.26,
                21 + s,
                50,
            )
        # Pattes
        for s in (-1, 1):
            t = degrade(4 * s, 0, 22 * s, 0, rgba(gris, 0), gris, dos)
            membre(
                [(5.0 * s, -10.0), (12.0 * s, -10.6), (20.6 * s, -10.4)],
                (2.4, 1.8, 1.3),
                t,
            )
            membre(
                [(4.4 * s, 10.0), (11.0 * s, 11.0), (17.0 * s, 13.0)],
                (2.8, 2.0, 1.4),
                t,
            )
            for (x, y), base in (((21.8 * s, -10.6), -8), ((18.0 * s, 13.8), 40)):
                for k in range(4):
                    a = math.radians(base - 42 + 28 * k)
                    membre(
                        [(x, y), (x + 2.3 * s * math.cos(a), y + 2.3 * math.sin(a))],
                        (0.75, 0.42),
                        "#F2B2AE",
                    )
                ovale(x, y, 1.35, 1.2, "#E29EA2")
        ventre = trace(
            (-6.4, -11.0),
            (-10.4, 2.0, -5.0, 12.0),
            (0, 17.0, 5.0, 12.0),
            (10.4, 2.0, 6.4, -11.0),
        )
        remplir(
            ventre,
            radial(
                0,
                -2,
                15,
                "#FFFFFF",
                "#FFFFFF",
                rgba("#F2F4F8", 200),
                rgba("#E2E8F0", 0),
            ),
        )
        for s in (-1, 1):
            pelage(
                [(6.0 * s, -6.0), (7.4 * s, 2.0), (4.6 * s, 11.0)],
                1.4,
                2.0,
                0.7 * s,
                0.8,
                (rgba("#FFFFFF", 230), rgba("#A8B6CC", 190)),
                0.2,
                4 + s,
                60,
            )
        # Tête
        with repere(0, -16.2, 1.06):
            for s in (-1, 1):
                ovale(6.0 * s, -5.6, 2.7, 3.0, dos)
                ovale(6.0 * s, -5.2, 1.5, 1.8, "#F2B2AE")
            crane = trace(
                (0, -7.0),
                (6.4, -7.4, 8.4, -1.6),
                (10.2, 3.4, 5.6, 5.8),
                (0, 8.2, -5.6, 5.8),
                (-10.2, 3.4, -8.4, -1.6),
                (-6.4, -7.4, 0, -7.0),
            )
            remplir(crane, degrade(0, -7, 0, 7, dos, gris, "#D2DAE6"))
            with decoupe(crane):
                ovale(0, 4.6, 6.6, 4.0, "#FFFFFF")
            pelage(
                [(-8.2, -1.0), (-8.0, 3.0), (-5.4, 5.6)],
                0.7,
                2.2,
                -0.9,
                0.5,
                ("#E2E8F0", dos, gris),
                0.26,
                4,
                40,
            )
            pelage(
                [(8.2, -1.0), (8.0, 3.0), (5.4, 5.6)],
                0.7,
                2.2,
                0.9,
                0.5,
                ("#E2E8F0", dos, gris),
                0.26,
                5,
                40,
            )
            ovale(-3.8, -0.4, 2.5, 2.7, "#2A1E32")
            ovale(-3.8, -0.3, 2.1, 2.3, "#B2722E")
            ovale(-3.6, -0.3, 1.4, 1.6, "#14101A")
            ovale(-4.4, -1.2, 0.74, 0.78, "#FFFFFF")
            courbe(1.6, 0.4, 3.8, -2.2, 6.2, 0.2, "#2A1E32", 0.8)
            for x, a in ((5.6, -28), (6.2, -4)):
                ligne(
                    x,
                    -0.2,
                    x + 1.5 * math.cos(math.radians(a)),
                    -0.2 + 1.5 * math.sin(math.radians(a)),
                    "#2A1E32",
                    0.44,
                )
            courbe(-6.4, -4.4, -4.4, -5.8, -2.4, -4.6, bord, 0.6)
            courbe(2.0, -3.4, 3.8, -4.4, 5.8, -3.0, bord, 0.6)
            remplir(
                trace(
                    (-1.4, 2.0),
                    (0, 1.3, 1.4, 2.0),
                    (0.8, 3.4, 0, 3.4),
                    (-0.8, 3.4, -1.4, 2.0),
                ),
                "#F27E8E",
            )
            trait(
                trace(
                    (-3.0, 4.0), (-1.4, 5.4, 0, 4.0), (1.4, 5.4, 3.0, 4.0), ferme=False
                ),
                "#2A1E32",
                0.46,
            )
            remplir(rect(-0.86, 4.6, 0.82, 1.4), "#FFFFFF")
            remplir(rect(0.04, 4.6, 0.82, 1.4), "#FFFFFF")
            for s in (-1, 1):
                for d in (-0.8, 0, 0.8):
                    courbe(
                        3.0 * s,
                        3.2 + 0.4 * d,
                        7.0 * s,
                        2.4 + d,
                        11.0 * s,
                        3.0 + 1.9 * d,
                        rgba("#FFFFFF", 230),
                        0.18,
                    )

    # 1.5 -- Frise -------------------------------------------------------------

    def frise():
        """Noyer sculpté : rinceaux de feuilles et noix, en léger relief."""
        remplir(rect(-1, 92.9, 102, 8), degrade(0, 93, 0, 100, "#8E5232", "#6E3A2A"))
        pas = 100 / 7
        for d, c in ((0.34, "#3E1E1E"), (0.0, "#D29A62")):
            for k in range(-1, 8):
                x = pas * k
                trait(
                    trace(
                        (x, 96.6 + d),
                        (x + 0.25 * pas, 91.8 + d, x + 0.5 * pas, 96.6 + d),
                        (x + 0.75 * pas, 101.4 + d, x + pas, 96.6 + d),
                        ferme=False,
                    ),
                    c,
                    0.46,
                )
                for t, s in ((0.25, 1), (0.75, -1)):
                    px, py = x + t * pas, 96.6 + 0.4 * s + d
                    for a, l in (
                        (0, 3.0),
                        (44, 2.6),
                        (-44, 2.6),
                        (84, 2.0),
                        (-84, 2.0),
                    ):
                        plume(px, py - 0.4 * s, 90 * s + a, l, 0.6, c)
                ovale(x + 0.5 * pas, 96.6 + d, 1.7, 1.5, c)
        for k in range(-1, 8):
            x = pas * (k + 0.5)
            ovale(x, 96.6, 1.4, 1.22, "#F2C68E")
            ligne(x, 95.5, x, 97.7, "#7E4A2E", 0.3)
            for s in (-1, 1):
                courbe(
                    x + 0.4 * s,
                    95.8,
                    x + 1.1 * s,
                    96.6,
                    x + 0.4 * s,
                    97.4,
                    "#A26A42",
                    0.24,
                )
        ligne(-1, 93.4, 101, 93.4, "#F2C68E", 0.5)
        ligne(-1, 99.8, 101, 99.8, "#D29A62", 0.4)

    # 1.6 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        versants()
        riviere()
        village()
        cable()
        with repere(77.6, 66.2, 1.0):
            nacelle()
        for k, (x1, y1, x2, y2, x3, y3) in enumerate(
            (
                (2.0, 66.0, 6.0, 74.0, 16.0, 75.0),
                (6.0, 24.0, 10.0, 20.6, 16.0, 19.6),
                (3.0, 29.0, 6.4, 24.0, 11.4, 22.6),
            )
        ):
            courbe(x1, y1, x2, y2, x3, y3, rgba("#FFFFFF", 210), 0.6)
        with repere(34.0, 45.4, 1.02, -13):
            ecureuil()
        assombrir_bords("#0E3E4E", 52)
        frise()
    finally:
        painter.restore()
