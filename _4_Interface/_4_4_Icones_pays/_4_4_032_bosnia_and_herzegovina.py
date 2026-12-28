################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.032 – Bosnie-Herzégovine                                                 #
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


def draw_bosnia_and_herzegovina_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    Plongeon « de l'hirondelle » du haut du Vieux Pont de Mostar, au-dessus de la Neretva couleur
    d'émeraude : trois vraies hirondelles, lunettes de natation sur le bec, plongent en formation avec
    le champion. Au premier plan, le café bosnien dans son service en cuivre ; frise de kilim.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (66.0, 11.0)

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

    def moellons(contour, zone, l, h, tons, joint, graine, alpha=255):
        """Appareil de pierres irrégulier, limité à un contour."""
        x1, y1, x2, y2 = zone
        alea = random.Random(graine)
        with decoupe(contour):
            remplir(contour, joint)
            y = y1
            while y < y2:
                ht = h * alea.uniform(0.85, 1.15)
                x = x1 - alea.random() * l
                while x < x2:
                    lg = l * alea.uniform(0.6, 1.35)
                    painter.fillRect(
                        QRectF(x + 0.05, y + 0.05, lg - 0.1, ht - 0.1),
                        rgba(alea.choice(tons), alpha),
                    )
                    x += lg
                y += ht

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

    # 1.2 -- Mostar et la vallée -----------------------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 64),
            degrade(0, 0, 0, 56, "#2E8ED6", "#7ECAEE", "#D2F0EE", "#FFF2CE"),
        )
        x, y = SOLEIL
        rayons(x, y, 22, 110, "#FFFFFF", 62)
        halo(x, y, 21, 19, "#FFF2A2", 240)
        ovale(x, y, 4.6, 4.6, "#FFFBDE")
        alea = random.Random(1566)
        for cx, cy, l, h in ((43.0, 11.6, 8.0, 3.4), (88.0, 22.0, 9.0, 3.6)):
            nuage(cx, cy, l, h, "#FFFFFF", "#FFF2DC", "#9EC2DE", alea, 22)

    def vallee():
        alea = random.Random(32)
        montagne(
            (
                (-8, 40),
                (6, 23),
                (18, 34),
                (30, 25.4),
                (42, 36),
                (54, 30),
                (66, 36),
                (80, 21.6),
                (92, 31),
                (106, 24),
                (112, 40),
            ),
            60,
            "#B2CEA2",
            "#5E929E",
            alea,
            None,
            0,
            1.0,
        )
        remplir(
            rect(-1, 34, 102, 28),
            degrade(0, 34, 0, 60, rgba("#EEF6E2", 0), rgba("#FFF6DC", 170)),
        )
        fond = trace(
            (-1, 50),
            (16, 44, 34, 51.6),
            (50, 56, 66, 51.4),
            (84, 44, 101, 49),
            (101, 70),
            (-1, 70),
        )
        remplir(fond, degrade(0, 46, 0, 64, "#6EAE72", "#2E7E62"))
        for x, y, e in (
            (25.0, 55.4, 0.9),
            (31.0, 54.0, 0.8),
            (36.4, 56.4, 0.8),
            (64.0, 56.4, 0.85),
            (69.0, 54.2, 0.8),
            (75.0, 55.0, 0.95),
        ):
            maison(x, y, e)
        minaret(41.0, 57.6, 0.95)
        for _ in range(16):
            x = alea.uniform(20, 80)
            if 45 < x < 58:
                continue
            feuillu(
                x,
                alea.uniform(57.6, 61),
                alea.uniform(2.0, 3.2),
                alea.uniform(1.3, 2.0),
                "#1E6E56",
                "#3E9A5E",
                "#B2D67E",
                alea,
                0.8,
            )

    def maison(x, y, e):
        """Maison de pierre au toit de lauzes."""
        with repere(x, y, e):
            remplir(
                rect(-2.8, -4.0, 5.6, 5.0), degrade(-3, 0, 3, 0, "#D2BE9E", "#FFF2D6")
            )
            remplir(
                trace((-3.4, -3.8), (0, -6.8), (3.4, -3.8)),
                degrade(-3, 0, 3, 0, "#7E8292", "#B2B6BE"),
            )
            for px in (-1.6, 0.9):
                remplir(rect(px, -2.8, 0.9, 1.3), "#5E6A7E")

    def minaret(x, y, e):
        """Mosquée Koski Mehmed Pacha, au bord de la rivière."""
        with repere(x, y, e):
            remplir(
                rect(-5.6, -4.6, 7.0, 6.0), degrade(-5, 0, 2, 0, "#DCC8A8", "#FFF6E0")
            )
            remplir(
                trace((-5.0, -4.6), (-4.8, -8.4, -2.1, -8.4), (0.6, -8.4, 0.8, -4.6)),
                degrade(-5, 0, 1, 0, "#5E8E92", "#A2CEC2"),
            )
            remplir(
                rect(1.8, -14.6, 1.5, 16), degrade(1.8, 0, 3.3, 0, "#DCC8A8", "#FFFBEC")
            )
            remplir(rect(1.3, -11.2, 2.5, 0.7), "#FFF2D2")
            remplir(trace((1.6, -14.4), (2.55, -18.6), (3.5, -14.4)), "#5E8E92")
            for px in (-4.4, -2.0):
                remplir(
                    trace(
                        (px, 0),
                        (px, -2.4),
                        (px + 0.6, -3.4, px + 1.2, -2.4),
                        (px + 1.2, 0),
                    ),
                    "#5E6A7E",
                )

    def riviere():
        alea = random.Random(1664)
        remplir(
            rect(-1, 60.0, 102, 41),
            degrade(0, 60, 0, 93, "#A2EED2", "#2EC2A6", "#0E9A92", "#0A6E7E"),
        )
        vagues(60.6, 92, ("#EEFFF2", "#0A7E7E", "#7EF2D2"), alea, 230)
        reflets(60, 61, 80, ("#FFFFF2", "#FFF2BE"), alea, 40, 7)
        for r, a in ((4.0, 230), (8.0, 170), (12.6, 110)):  # cible
            anneau = QPainterPath()
            anneau.addEllipse(QPointF(72.0, 82.6), 1.5 * r, 0.36 * r)
            trait(anneau, rgba("#FFFFFF", a), 0.62)

    # 1.3 -- Le Vieux Pont -----------------------------------------------------

    def arche(d=0.0):
        """Intrados, écarté de d vers l'extérieur."""
        return (
            (18.6 - d, 68),
            (18.6 - d, 47.0 - d, 34.0 - 0.6 * d, 37.4 - d, 50.0, 37.4 - d),
            (66.0 + 0.6 * d, 37.4 - d, 81.4 + d, 47.0 - d, 81.4 + d, 68),
        )

    def pont():
        tablier = ((-1, 42.6), (14, 41.4), (50, 30.6), (86, 41.4), (101, 42.6))
        corps = trace(
            *tablier,
            (101, 70),
            (81.4, 70),
            (81.4, 68),
            (81.4, 47.0, 66.0, 37.4, 50.0, 37.4),
            (34.0, 37.4, 18.6, 47.0, 18.6, 68),
            (18.6, 70),
            (-1, 70)
        )
        moellons(
            corps,
            (-1, 30, 101, 70),
            3.6,
            1.8,
            ("#F2DCB2", "#E6CC9E", "#FFEECB", "#DCC096"),
            "#B29A7A",
            1566,
        )
        with decoupe(corps):
            for k in range(23):  # claveaux
                a = math.radians(188 + 164 * k / 22)
                ligne(
                    50 + 31.4 * math.cos(a),
                    67 + 29.6 * math.sin(a),
                    50 + 36.4 * math.cos(a),
                    67 + 34.4 * math.sin(a),
                    rgba("#9E8262", 150),
                    0.3,
                )
            trait(trace(*arche(1.2), ferme=False), rgba("#FFF6DC", 220), 2.0)
            trait(trace(*arche(2.6), ferme=False), rgba("#9E8262", 190), 0.4)
            painter.fillRect(
                QRectF(-1, 30, 102, 40),
                degrade(0, 40, 0, 68, rgba("#6E5E8E", 0), rgba("#4E5E8E", 110)),
            )
        trait(trace(*arche(0.0), ferme=False), "#8E7A72", 0.5)
        for x1, x2 in ((14.0, 19.6), (80.4, 86.0)):  # au ras de l'eau
            ligne(x1, 70.0, x2, 70.0, "#D2FFF2", 0.8)
        parapet = trace(
            (-1, 40.8),
            (14, 39.6),
            (50, 28.6),
            (86, 39.6),
            (101, 40.8),
            (101, 43.2),
            (86, 42.0),
            (50, 31.2),
            (14, 42.0),
            (-1, 43.2),
        )
        remplir(parapet, "#FFF2D2")
        trait(
            trace(
                (-1, 43.2), (14, 42.0), (50, 31.2), (86, 42.0), (101, 43.2), ferme=False
            ),
            "#A88E6E",
            0.5,
        )

    def foule():
        """Le public, massé derrière le parapet."""
        alea = random.Random(24)
        tons = (
            "#FF5E5E",
            "#FFC93E",
            "#3E8EDC",
            "#FFFFFF",
            "#3EBE92",
            "#B26ED2",
            "#FF8E3E",
        )
        for k in range(17):
            x = 22.4 + 3.5 * k
            if 46.4 < x < 53.4:
                continue
            y = 28.8 + 0.306 * abs(x - 50) + alea.uniform(-0.2, 0.4)
            c, p = tons[k % 7], ("#F2BE96", "#DCA27A", "#FFD2AE")[k % 3]
            remplir(
                trace(
                    (x - 1.3, y + 1.0),
                    (x - 1.2, y - 1.6, x, y - 1.6),
                    (x + 1.2, y - 1.6, x + 1.3, y + 1.0),
                ),
                c,
            )
            if k % 2:
                for s in (-1, 1):
                    ligne(x + s * 0.9, y - 0.9, x + s * 1.7, y - 4.0, c, 0.6)
                    ovale(x + s * 1.75, y - 4.3, 0.42, 0.42, p)
            ovale(x, y - 2.5, 1.0, 1.1, p)
            remplir(
                trace(
                    (x - 1.05, y - 2.5),
                    (x - 1.1, y - 3.9, x, y - 3.8),
                    (x + 1.1, y - 3.9, x + 1.05, y - 2.5),
                    (x, y - 3.3, x - 1.05, y - 2.5),
                ),
                ("#5E3A2E", "#2E2230", "#C28A4E", "#8E4E32")[k % 4],
            )

    def tours():
        """Tours Halebija et Tara."""
        for x1, x2, haut, graine in ((1.6, 15.4, 25.0, 1), (85.0, 100.6, 22.0, 2)):
            m = (x1 + x2) / 2
            corps = trace((x1, 70), (x1 + 0.6, haut), (x2 - 0.6, haut), (x2, 70))
            moellons(
                corps,
                (x1, haut, x2, 70),
                3.0,
                1.7,
                ("#DCC49C", "#CEB48E", "#EED6AE", "#C2A884"),
                "#9E866A",
                graine,
            )
            with decoupe(corps):
                painter.fillRect(
                    QRectF(x1, haut, x2 - x1, 46),
                    (
                        degrade(
                            x1,
                            0,
                            x2,
                            0,
                            rgba("#5E4E7E", 120),
                            rgba("#FFF2D2", 50),
                            rgba("#5E4E7E", 70),
                        )
                        if x1 < 50
                        else degrade(
                            x1, 0, x2, 0, rgba("#FFF2D2", 90), rgba("#5E4E7E", 130)
                        )
                    ),
                )
            remplir(
                trace(
                    (x1 - 1.2, haut + 0.6),
                    (m, haut - 6.4),
                    (x2 + 1.2, haut + 0.6),
                    (m, haut + 2.0, x1 - 1.2, haut + 0.6),
                ),
                degrade(x1, 0, x2, 0, "#7E8496", "#C2C6CA", "#8E92A2"),
            )
            for k in range(3):
                courbe(
                    x1 + 0.6 + 1.9 * k,
                    haut - 1.2 - 1.7 * k,
                    m,
                    haut - 0.2 - 1.7 * k,
                    x2 - 0.6 - 1.9 * k,
                    haut - 1.2 - 1.7 * k,
                    rgba("#5E647A", 130),
                    0.28,
                )
            for px, py in (
                (m - 2.6, haut + 6),
                (m + 1.6, haut + 6),
                (m - 0.5, haut + 12.6),
            ):
                remplir(
                    trace(
                        (px, py + 2.6),
                        (px, py),
                        (px + 0.7, py - 1.0, px + 1.4, py),
                        (px + 1.4, py + 2.6),
                    ),
                    "#4E4E66",
                )

    # 1.4 -- Le plongeon de l'hirondelle ---------------------------------------

    def membre(points, largeurs, couleur):
        """Bras ou jambe, articulation arrondie."""
        p = ruban(lisser(points, 8), largeurs)
        p.addEllipse(QPointF(*points[0]), largeurs[0], largeurs[0])
        p.setFillRule(Qt.FillRule.WindingFill)
        remplir(p, couleur)

    def main(x, y, angle, couleur):
        """Main tendue, doigts joints."""
        with repere(x, y, 1, angle):
            remplir(
                trace(
                    (-0.6, -1.1),
                    (1.2, -1.5, 3.4, -0.4),
                    (3.8, 0.2, 3.2, 0.6),
                    (1.2, 1.4, -0.6, 1.0),
                ),
                couleur,
            )
            ligne(0.4, 0.8, 1.5, 1.9, couleur, 0.7)

    def plongeur():
        """En vol, tourné vers la droite du repère, bras déployés comme des ailes."""
        peau, ombre, clair = "#E8A678", "#B26E56", "#FFD2A6"
        # Côté du fond
        membre(
            [(8.4, -1.6), (6.4, -9.6), (0.4, -17.4)],
            (2.0, 1.6, 1.0),
            degrade(8, -2, 0, -18, ombre, "#CE8A66"),
        )
        main(0.2, -17.6, -124, "#CE8A66")
        membre([(-6.4, -1.8), (-15.4, -4.8), (-25.0, -10.4)], (2.6, 1.9, 1.1), ombre)
        remplir(
            trace(
                (-24.4, -11.0),
                (-28.0, -13.6, -30.0, -13.4),
                (-29.0, -11.0, -25.0, -9.0),
            ),
            ombre,
        )
        # Torse cambré
        torse = trace(
            (11.0, -2.8),
            (3.0, -5.0, -6.0, -4.4),
            (-9.0, -1.0, -6.0, 2.8),
            (2.0, 4.6, 8.6, 5.2),
            (13.0, 4.0, 13.0, 0.4),
            (12.6, -2.2, 11.0, -2.8),
        )
        remplir(torse, degrade(0, -5, 0, 5.4, clair, peau, ombre))
        courbe(6.4, 4.6, 9.4, 3.6, 9.8, 1.0, rgba(ombre, 170), 0.36)
        for k in range(2):
            courbe(
                0.6 - 2.6 * k,
                3.4,
                1.6 - 2.6 * k,
                2.4,
                1.2 - 2.6 * k,
                0.8,
                rgba(ombre, 120),
                0.32,
            )
        membre(
            [(-6.4, -0.4), (-16.0, -2.4), (-26.6, -7.4)],
            (3.1, 2.2, 1.2),
            degrade(0, -8, 0, 3, clair, peau),
        )
        remplir(
            trace(
                (-26.0, -8.2), (-29.6, -10.6, -32.0, -10.4), (-31.0, -7.6, -26.4, -6.0)
            ),
            peau,
        )
        slip = trace(
            (-2.8, -5.0),
            (-3.6, 0.0, -2.6, 3.7),
            (-7.0, 3.6, -13.4, 1.7),
            (-14.2, -2.0, -13.0, -5.6),
            (-8.0, -5.4, -2.8, -5.0),
        )
        remplir(slip, degrade(0, -5, 0, 4, "#2E5EDC", "#0E2E92"))
        with decoupe(slip):
            remplir(trace((-6.0, -6), (-9.4, -6), (-12.0, 4), (-8.0, 4)), "#FFD02E")
            for k in range(3):
                remplir(etoile(-11.4 - 0.4 * k, -4.2 + 2.5 * k, 0.8), "#FFFFFF")
        # Bras proche
        membre(
            [(8.4, 0.8), (5.4, 9.4), (-2.0, 17.0)],
            (2.4, 1.9, 1.15),
            degrade(8, 0, -2, 18, clair, peau),
        )
        main(-2.2, 17.2, 136, peau)
        remplir(
            ruban([(10.4, -0.8), (15.2, -4.4)], (2.3, 2.0)),
            degrade(10, -3, 14, 2, peau, ombre),
        )
        with repere(17.0, -6.4, 1.06, -26):
            tete(peau, ombre, clair)

    def tete(peau, ombre, clair):
        meches = (
            (-3.0, -3.4, -8.4, -6.4),
            (-3.4, -1.8, -9.6, -3.4),
            (-3.4, 0.0, -8.6, -0.2),
        )
        for a, b, c, d in meches:
            remplir(
                trace(
                    (a + 1.6, b - 1.4),
                    ((a + c) / 2, b - 2.0, c, d),
                    ((a + c) / 2, b + 1.4, a + 1.2, b + 2.0),
                ),
                "#5E3426",
            )
        ovale(0, 0, 4.2, 4.5, degrade(-4, 0, 4, 0, ombre, peau, clair))
        remplir(
            trace(
                (-4.4, 0.8),
                (-5.4, -5.6, 0.6, -5.4),
                (3.6, -5.2, 4.0, -2.6),
                (0.6, -3.8, -1.4, -1.8),
                (-2.2, 0.4, -4.4, 0.8),
            ),
            "#7E4A32",
        )
        ovale(-2.6, 0.8, 1.0, 1.3, peau)
        trait(trace((-3.6, -1.2), (0, -2.0, 4.0, -1.0), ferme=False), "#1E2E5E", 0.7)
        for px, r in ((0.6, 1.5), (3.4, 1.3)):  # lunettes de natation
            ovale(px, -0.8, r, 1.35, "#1E2E5E")
            ovale(
                px,
                -0.8,
                r - 0.36,
                1.0,
                degrade(px - 1, -2, px + 1, 0.4, "#D2FFFF", "#3EC2DC"),
            )
        remplir(trace((2.0, 0.4), (4.2, 1.6, 2.2, 1.8), (1.6, 1.4)), ombre)
        remplir(
            trace(
                (-0.4, 2.0),
                (1.6, 2.8, 3.4, 1.9),
                (3.0, 4.0, 1.4, 3.9),
                (0.0, 3.6, -0.4, 2.0),
            ),
            "#8E2E36",
        )
        remplir(
            trace(
                (-0.2, 2.1),
                (1.6, 2.8, 3.2, 2.0),
                (2.6, 3.1, 1.5, 3.0),
                (0.4, 3.0, -0.2, 2.1),
            ),
            "#FFFFFF",
        )

    def hirondelle(x, y, e, angle):
        """Hirondelle rustique dans la même pose, lunettes comprises."""
        with repere(x, y, e, angle):
            bleu, nuit = "#3E62C2", "#141E4E"
            remplir(
                trace((1.4, -1.4), (0.4, -7.0, -6.4, -13.0), (-6.2, -6.4, -3.4, -0.6)),
                degrade(1, -1, -6, -12, "#2E4696", nuit),
            )
            for s in (-1, 1):  # filets
                remplir(
                    trace(
                        (-5.4, 0.6 * s),
                        (-10.0, 0.7 * s, -16.0, 3.0 * s - 0.4),
                        (-10.0, 2.6 * s, -5.0, 1.6 * s),
                    ),
                    nuit,
                )
            corps = trace(
                (8.0, 0.4),
                (6.6, -3.0, 3.0, -2.6),
                (-2.4, -2.6, -7.4, -0.8),
                (-7.6, 0.8, -7.0, 1.2),
                (-1.0, 3.6, 4.0, 2.8),
                (7.4, 2.4, 8.0, 0.4),
            )
            remplir(corps, degrade(0, -3, 0, 3, bleu, "#24388A"))
            with decoupe(corps):
                remplir(
                    trace(
                        (8, 2.0),
                        (4.4, 0.6, 1, 1.2),
                        (-4, 1.6, -8, 0.8),
                        (-8, 5),
                        (8, 5),
                    ),
                    "#FFF2DC",
                )
                ovale(6.0, 2.2, 2.4, 1.5, "#D2603E")
                ovale(7.4, -1.2, 1.2, 0.9, "#D2603E")
            remplir(trace((7.4, -0.8), (10.0, 0.3), (7.6, 0.9)), "#1A1A2E")
            remplir(
                trace((3.0, 0.2), (0.6, 7.4, -7.0, 13.4), (-6.4, 6.4, -3.0, 0.2)),
                degrade(2, 0, -6, 12, "#5E86DC", nuit),
            )
            for k in range(4):
                courbe(
                    -1.8 - 0.4 * k,
                    1.8 + 1.8 * k,
                    -3.0 - 0.6 * k,
                    4.0 + 1.6 * k,
                    -5.0 - 0.4 * k,
                    6.4 + 1.6 * k,
                    rgba("#A2C2FF", 120),
                    0.26,
                )
            trait(trace((3.0, -1.8), (4.8, -0.6), ferme=False), "#FFC93E", 0.6)
            ovale(5.6, -0.6, 1.4, 1.25, "#FFC93E")
            ovale(5.6, -0.6, 1.0, 0.86, "#D2FFFF")
            ovale(5.9, -0.5, 0.46, 0.5, "#141422")

    def vitesse():
        """Filets d'air derrière le plongeur."""
        for x, y, l in ((42.6, 33.0, 9.0), (30.6, 40.0, 8.0)):
            ligne(x, y, x + 0.72 * l, y + 0.69 * l, rgba("#FFFFFF", 200), 0.6)

    # 1.5 -- Premier plan ------------------------------------------------------

    def berge():
        """Rochers et rebord de la terrasse."""
        alea = random.Random(5)
        for x, y, rx, ry in ((97, 88, 10, 9), (84, 93, 7, 5), (100, 76, 6, 7)):
            rocher(x, y, rx, ry, "#FFF2D6", "#D2BE9E", "#7E7A82", alea)
        muret = trace((-1, 84.4), (32.0, 84.4), (34.6, 87.0), (34.6, 95), (-1, 95))
        moellons(
            muret,
            (-1, 84, 35, 95),
            5.4,
            2.8,
            ("#E2CCA6", "#D2BA94", "#EEDAB6"),
            "#A28A6A",
            8,
        )
        remplir(
            trace((-1, 83.4), (32.6, 83.4), (35.6, 86.0), (-1, 86.0)),
            degrade(0, 83, 0, 86, "#FFF6E0", "#D6C09C"),
        )

    def cafe():
        """Džezva, fildžan et rahat-loukoum sur leur plateau de cuivre."""
        with repere(15.0, 81.6, 1.0):
            ovale(0, 1.6, 14.4, 3.6, rgba("#4E3A3E", 110))
            ovale(0, 0.8, 14.0, 3.6, "#8E4A2E")
            ovale(
                0,
                0.2,
                14.0,
                3.5,
                degrade(-14, 0, 14, 0, "#D27A4A", "#FFD2A2", "#C2683E"),
            )
            ovale(
                0,
                0.3,
                11.6,
                2.7,
                degrade(-12, 0, 12, 0, "#B25E3A", "#F2AE7E", "#A8522E"),
            )
            for k in range(24):
                a = math.tau * k / 24
                ovale(
                    12.8 * math.cos(a), 0.2 + 3.1 * math.sin(a), 0.34, 0.16, "#8E4A2E"
                )
            trait(
                trace((-1.4, -8.6), (3.0, -11.6, 9.6, -13.4), ferme=False),
                "#A8522E",
                1.1,
            )
            trait(
                trace((-1.4, -8.9), (3.0, -11.9, 9.6, -13.7), ferme=False),
                "#FFC292",
                0.36,
            )
            pot = trace(
                (-8.6, -9.4),
                (-8.0, -6.4, -9.8, -3.6),
                (-10.6, 0.8, -5.2, 0.8),
                (0.4, 0.8, -0.6, -3.6),
                (-2.2, -6.4, -1.6, -9.4),
            )
            remplir(
                pot,
                degrade(
                    -10, 0, 0, 0, "#8E3E26", "#E88A5A", "#FFDCB6", "#C2623A", "#7E3626"
                ),
            )
            with decoupe(pot):
                for k in range(6):
                    px = -9.2 + 1.64 * k
                    trait(
                        trace(
                            (px, -3.0),
                            (px + 0.8, -4.6),
                            (px + 1.64, -3.0),
                            (px + 0.8, -1.4),
                            (px, -3.0),
                        ),
                        rgba("#7E3626", 190),
                        0.26,
                    )
                for py in (-5.4, -0.7):
                    ligne(-11, py, 1, py, rgba("#7E3626", 160), 0.24)
            ovale(-5.1, -9.4, 3.6, 0.9, "#FFDCB6")
            ovale(-5.1, -9.3, 2.9, 0.62, "#4E261E")
            remplir(
                trace((3.0, -4.6), (3.2, -0.2, 6.0, 0.0), (8.8, -0.2, 9.0, -4.6)),
                degrade(3, 0, 9, 0, "#DCE6F2", "#FFFFFF", "#C2D2E6"),
            )
            for k in range(4):
                remplir(etoile(3.9 + 1.4 * k, -2.6, 0.7, 0.5, 4), "#2E6EC2")
            ovale(6.0, -4.6, 3.0, 0.8, "#FFFFFF")
            ovale(6.0, -4.5, 2.5, 0.56, "#5E3224")
            for px, py, c in ((-0.2, 1.4, "#FF9EB6"), (1.8, 2.0, "#FFE2A2")):
                remplir(
                    trace(
                        (px - 1.0, py - 1.4),
                        (px + 0.2, py - 1.9),
                        (px + 1.2, py - 1.3),
                        (px + 1.2, py),
                        (px, py + 0.5),
                        (px - 1.0, py - 0.1),
                    ),
                    c,
                )
                remplir(
                    trace(
                        (px - 1.0, py - 1.4),
                        (px + 0.2, py - 1.9),
                        (px + 1.2, py - 1.3),
                        (px, py - 0.8),
                    ),
                    "#FFFFFF",
                )
            for px in (-6.4, -3.6, 6.0):  # vapeur
                h0 = -10.4 if px < 0 else -5.6
                trait(
                    trace(
                        (px, h0),
                        (px - 1.4, h0 - 1.6, px, h0 - 3.0),
                        (px + 1.4, h0 - 4.4, px, h0 - 6.0),
                        ferme=False,
                    ),
                    rgba("#FFFFFF", 190),
                    0.6,
                )

    def grenadier():
        """Branche de grenadier, fruit d'Herzégovine."""
        branche(
            [(101, 1.0), (92, 3.6), (82.6, 3.0)],
            (0.9, 0.7, 0.3),
            "#5E3E32",
            "#8E6246",
            "#C29A6E",
            3,
        )
        branche([(93, 3.4), (90, 8.0)], (0.5, 0.3), "#5E3E32", "#8E6246", "#C29A6E", 4)
        for x, y, a, l in (
            (98, 2.0, 60, 6.4),
            (95, 3.0, 118, 6.0),
            (90.6, 3.8, 30, 6.0),
            (87, 3.4, 128, 5.6),
            (84, 3.0, 60, 5.6),
            (83, 3.0, 168, 6.0),
            (99, 1.4, 100, 7.4),
            (88, 3.6, 78, 5.6),
        ):
            feuille(
                x, y, a, l, 1.2, degrade(0, 0, l, 0, "#1E7E4E", "#7EC25E"), "#D2F2A2"
            )
        for x, y, r in ((90.0, 11.0, 3.4), (97.4, 9.6, 3.0)):
            for k in range(5):
                a = math.radians(90 + 26 * (k - 2))
                remplir(
                    trace(
                        (x - 0.7, y + 0.86 * r),
                        (x + 1.9 * math.cos(a), y + 0.9 * r + 1.9 * math.sin(a)),
                        (x + 0.7, y + 0.86 * r),
                    ),
                    "#C22E3E",
                )
            ovale(
                x,
                y,
                r,
                0.96 * r,
                radial(x - 0.8, y - 1.0, 1.5 * r, "#FF9E6E", "#E23E46", "#9E1E3E"),
            )
            ovale(x - 0.36 * r, y - 0.4 * r, 0.26 * r, 0.2 * r, rgba("#FFFFFF", 170))
        ouvert = trace(
            (88.4, 11.4),
            (89.2, 9.0, 91.2, 9.2),
            (92.8, 10.6, 91.6, 12.8),
            (89.6, 13.8, 88.4, 11.4),
        )
        remplir(ouvert, "#FFE6BE")
        grains = QPainterPath()
        for gx, gy in (
            (89.6, 10.6),
            (90.7, 10.2),
            (91.5, 11.0),
            (90.4, 11.4),
            (89.5, 11.9),
            (91.0, 12.2),
            (90.1, 12.7),
        ):
            grains.addEllipse(QPointF(gx, gy), 0.52, 0.58)
        grains.setFillRule(Qt.FillRule.WindingFill)
        remplir(grains, "#D21E3E")

    # 1.6 -- Frise et drapeau --------------------------------------------------

    def frise():
        """Kilim : losanges à redents."""
        remplir(rect(-1, 92.9, 102, 8), "#A81E2E")
        c = 12.5
        for k in range(9):
            x = c * k
            for e, teinte in (
                (1.0, "#FFF2D6"),
                (0.8, "#1E2E4E"),
                (0.58, "#E8A23E"),
                (0.34, "#A81E2E"),
            ):
                remplir(redents(x, 96.5, 5.6 * e, 3.1 * e), teinte)
            ovale(x, 96.5, 0.44, 0.44, "#FFF2D6")
            for dy in (-1, 1):
                remplir(
                    trace(
                        (x + c / 2 - 1.7, 96.5 + 3.3 * dy),
                        (x + c / 2, 96.5 + 1.1 * dy),
                        (x + c / 2 + 1.7, 96.5 + 3.3 * dy),
                    ),
                    "#2E8E8E",
                )
        ligne(-1, 92.9, 101, 92.9, "#FFE2A2", 0.5)

    def redents(x, y, a, b):
        """Losange en escalier."""
        n, haut, bas = 4, [], []
        for k in range(-n, n):
            h = b * (1 - abs(k + 0.5) / n) + 0.12 * b
            haut += [(x + a * k / n, y - h), (x + a * (k + 1) / n, y - h)]
            bas += [(x + a * k / n, y + h), (x + a * (k + 1) / n, y + h)]
        return trace(*haut, *bas[::-1])

    def drapeau():
        l, h = 25.2, 12.6
        with cadre_drapeau(l, h):
            painter.fillRect(QRectF(0, 0, l, h), QColor("#002395"))
            remplir(trace((0.265 * l, 0), (0.765 * l, 0), (0.765 * l, h)), "#FECB00")
            for k in range(9):
                remplir(
                    etoile(
                        0.175 * l + 0.0625 * l * k, 0.125 * h * k - 0.02 * h, 0.095 * h
                    ),
                    "#FFFFFF",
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
        vallee()
        riviere()
        foule()
        pont()
        tours()
        vitesse()
        berge()
        grenadier()
        hirondelle(30.0, 60.0, 0.86, 46)
        hirondelle(70.6, 44.6, 0.8, 40)
        hirondelle(82.0, 62.0, 0.66, 44)
        with repere(50.0, 58.0, 1.0, 44):
            plongeur()
        cafe()
        assombrir_bords("#0E3E5E", 60)
        frise()
        drapeau()
    finally:
        painter.restore()
