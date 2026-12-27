################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.147 – Micronésie                                                         #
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


def draw_micronesia_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    Jour de paye à Yap : six porteurs promènent un rai, monnaie de pierre percée,
    devant la maison des hommes et sa banque à ciel ouvert. Au loin, le rocher de
    Sokehs, une pirogue à balancier et les murs de basalte de Nan Madol ; dans l'eau
    claire, une raie manta, et en frise un tissage lavalava.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (41.0, 13.0)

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

    def frondaison(boules, tons, alea, finesse=1.0):
        """Couronne d'arbre : masses bosselées, puis feuilles tournées vers le jour."""
        masses = []
        for x, y, r in boules:
            lobes = [(x, y, r * 0.8)]
            for i in range(5):
                a = i * 1.257 + alea.uniform(-0.4, 0.4)
                lobes.append(
                    (
                        x + r * 0.56 * math.cos(a),
                        y + r * 0.46 * math.sin(a),
                        r * alea.uniform(0.44, 0.62),
                    )
                )
            for lx, ly, lr in lobes:
                ovale(lx, ly, lr, lr * 0.9, tons[0])
            masses.append((x, y, r, lobes))
        for x, y, r, lobes in masses:
            ux, uy = vers_soleil(x, y)
            lots = [QPainterPath() for _ in tons]
            for _ in range(nombre(r * r * 13 / finesse)):
                lx, ly, lr = alea.choice(lobes)
                a, d = alea.uniform(0, 2 * math.pi), math.sqrt(alea.random()) * 1.12
                px, py = lx + d * lr * math.cos(a), ly + d * lr * math.sin(a) * 0.9
                dx, dy = (px - x) / r, (py - y) / r
                v = (
                    0.47
                    + 0.44 * (dx * ux * 0.8 - dy * 0.75)
                    + alea.uniform(-0.15, 0.15)
                )
                lot = lots[max(0, min(len(tons) - 1, int(v * len(tons))))]
                b, l = (
                    math.atan2(dy, dx) + alea.uniform(-0.9, 0.9),
                    alea.uniform(0.25, 0.55) * finesse,
                )
                lot.moveTo(px, py)
                lot.lineTo(px + l * math.cos(b), py + l * math.sin(b) * 0.8 + 0.12)
            for lot, ton in zip(lots, tons):
                trait(lot, ton, 0.36 * finesse)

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

    def palmier(
        x,
        pied,
        hx,
        hy,
        e,
        graine,
        tons,
        tronc=("#5A3F3E", "#C98F6E"),
        jour="#E8C878",
        noix="#8A5A36",
    ):
        """Cocotier : stipe courbe annelé, palmes retombantes, noix."""
        axe = lisser([(x, pied), (x + (hx - x) * 0.25, (pied + hy) / 2), (hx, hy)], 9)
        remplir(ruban(axe, (0.75 * e, 0.42 * e)), tronc[0])
        remplir(ruban(axe, (0.75 * e, 0.42 * e), -1, -0.2), tronc[1])
        anneaux = QPainterPath()
        for px, py in axe[1::2]:
            anneaux.moveTo(px - 0.5 * e, py)
            anneaux.lineTo(px + 0.5 * e, py + 0.12)
        trait(anneaux, rgba(tronc[0], 170), 0.14)
        alea = random.Random(graine)
        for dx, dy in (
            (-7, 3.4),
            (-7.4, -1),
            (-4.4, -4.4),
            (0.4, -5.4),
            (4.8, -4.2),
            (7.6, -0.6),
            (6.6, 3.8),
            (-3, 5.2),
            (3.4, 5.6),
        ):
            nervure = trace(
                (hx, hy),
                (
                    hx + dx * e * 0.5,
                    hy + min(0, dy) * e - 2.8 * e,
                    hx + dx * e,
                    hy + dy * e,
                ),
                ferme=False,
            )
            couleur = alea.choice(tons)
            n = 15 if detail else 8
            folioles = (QPainterPath(), QPainterPath())
            for i in range(1, n):
                p = nervure.pointAtPercent(i / n)
                for s in (0, 1):
                    folioles[s].moveTo(p)
                    folioles[s].lineTo(
                        p.x() + (2 * s - 1) * 0.8 * e + dx * 0.08 * e,
                        p.y() + 2.1 * e * (1 - i / n * 0.45),
                    )
            trait(folioles[0], couleur, 0.36 * e)
            trait(folioles[1], mix(couleur, jour, 0.4), 0.36 * e)
            trait(nervure, mix(couleur, jour, 0.5), 0.26 * e)
        if noix:
            for ox, oy in ((-0.7, 0.6), (0.6, 0.8), (0, 1.3)):
                ovale(hx + ox * e, hy + oy * e, 0.62 * e, 0.68 * e, noix)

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

    # 1.2 -- Ciel, rocher de Sokehs et lagon -----------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 50),
            degrade(0, 0, 0, 44, "#0E56C2", "#2E9EF2", "#8EDCF8", "#E8F8E8"),
        )
        halo(*SOLEIL, 44, 34, "#FFFBD2", 235)
        rayons(*SOLEIL, 34, 118, "#FFFFF0", 54)
        ovale(*SOLEIL, 5.2, 5.2, "#FFFFF2")
        alea = random.Random(607)
        for x, y, l, h in (
            (60, 9, 9, 2.6),
            (28, 27, 8, 2.4),
            (6, 25, 9, 2.6),
            (54, 31, 8, 2.2),
        ):
            nuage(x, y, l, h, "#FFFFFF", "#F2FAFF", "#9ECBEE", alea, 32)
        volee(((47, 24, 0.7), (50.4, 22.4, 0.6), (44.6, 21.6, 0.5)), "#FFFFFF")

    def sokehs():
        alea = random.Random(76)
        montagne(
            ((56, 39), (62, 35.6), (68, 37), (78, 32), (92, 36), (104, 34)),
            42.4,
            "#8EC2B8",
            "#5E9EB2",
            alea,
        )
        roc = trace(
            (24, 42.6),
            (29, 39.0, 32.4, 34.0),
            (33.6, 28.6),
            (36.0, 26.6),
            (40.4, 26.2),
            (42.6, 28.0),
            (43.8, 33.4),
            (47, 37.2, 57, 42.6),
        )
        remplir(roc, degrade(24, 0, 56, 0, "#4E9E62", "#5E8E72", "#2E5E62"))
        with decoupe(roc):
            falaise = trace(
                (32.6, 35.6),
                (33.6, 28.0),
                (36, 26),
                (40.4, 25.6),
                (43, 27.6),
                (44.2, 35.4),
                (40, 36.6, 36, 35.0),
            )
            remplir(falaise, degrade(33, 0, 44, 0, "#C2B2A8", "#8E8290", "#4E5270"))
            for _ in range(nombre(50)):
                x, y = alea.uniform(32, 45), alea.uniform(26, 34)
                ligne(
                    x,
                    y,
                    x + alea.uniform(-0.2, 0.2),
                    y + alea.uniform(1, 3),
                    rgba(alea.choice(("#3E4262", "#F2E2D2", "#5E9E62")), 130),
                    0.3,
                )
        frondaison(
            [
                (26, 41.6, 1.6),
                (29, 40.6, 1.8),
                (32, 39.0, 2.2),
                (35.6, 38.4, 2.2),
                (39.4, 38.8, 2.3),
                (43.2, 39.2, 2.1),
                (46.6, 40.2, 1.9),
                (50.4, 41.2, 1.7),
                (54, 41.9, 1.3),
                (37, 26.6, 0.9),
                (39.6, 26.2, 1.0),
            ],
            ("#1E5E4A", "#2E8A4E", "#6EBE52", "#C8E272"),
            alea,
            0.9,
        )

    def lagon():
        alea = random.Random(1991)
        remplir(
            rect(-1, 42.2, 102, 54),
            degrade(
                0,
                42.2,
                0,
                95,
                "#0E62B8",
                "#0EA2D2",
                "#3EDCD2",
                "#5EE8D2",
                "#1EA8C2",
                "#0E6EA8",
            ),
        )
        remplir(rect(-1, 44.6, 102, 0.36), rgba("#FFFFFF", 220))
        vagues(43, 60, ("#FFFFFF", "#9EF2EA", "#0E6EB8"), alea, 170, -1, 101)
        reflets(SOLEIL[0], 43, 58, ("#FFFFFF", "#E8FFF6"), alea, 90, 1.7)

    def pirogue(x, y, e):
        """Pirogue à balancier et sa voile triangulaire."""
        with repere(x, y, e):
            halo(0, 0.8, 10, 0.8, "#0E4E8E", 140)
            voile = trace(
                (-6.4, -1.4),
                (-1.0, -9.6, 0.6, -17.4),
                (4.6, -11.0, 8.8, -5.6),
                (1.6, -4.4, -6.4, -1.4),
            )
            remplir(voile, degrade(-6, 0, 8, 0, "#FFF6DA", "#F2D29A", "#D2A06E"))
            for k in range(5):
                courbe(
                    -4.8 + 1.1 * k,
                    -3.0 - 2.7 * k,
                    0.6 + 0.7 * k,
                    -5.4 - 2.0 * k,
                    6.8 - 1.2 * k,
                    -6.4 - 1.9 * k,
                    rgba("#A8764E", 170),
                    0.2,
                )
            ligne(-6.4, -1.4, 0.8, -17.8, "#8E5A3E", 0.4)
            courbe(-6.4, -1.4, 1.6, -4.4, 9.0, -5.6, "#8E5A3E", 0.36)
            ligne(-3.6, 1.6, 4.6, 1.8, "#C8925E", 0.8)
            for px in (-2.0, 2.4):
                ligne(px, 0, px, 1.7, "#8E5A3E", 0.3)
            remplir(
                trace(
                    (-10.4, -2.4),
                    (-6, -0.4, 0, -0.4),
                    (6, -0.4, 10.4, -2.6),
                    (7.4, 1.2, 0, 1.2),
                    (-7.4, 1.2, -10.4, -2.4),
                ),
                degrade(0, -1.4, 0, 1.2, "#D2403E", "#3E1E2E"),
            )
            ovale(-3.6, -2.6, 0.7, 0.76, "#6E4232")
            ligne(-3.6, -1.9, -3.4, -0.4, "#8E5A3E", 1.1)

    # 1.3 -- Nan Madol ---------------------------------------------------------

    def nan_madol():
        """Murs de colonnes de basalte empilées, tête et long alternés."""
        alea = random.Random(1200)
        tons = ("#7E7690", "#5E5A7A", "#8E869A", "#4E4A6A", "#A89EA8")

        def mur(x1, x2, bas, rangs, pente):
            for j in range(rangs):
                y = bas - 1.5 * j
                recul = pente * j
                if j % 2:  # têtes hexagonales
                    n = int((x2 - x1 - recul) / 1.55)
                    for i in range(n):
                        px = x1 + 0.8 + 1.55 * i
                        c = alea.choice(tons)
                        with repere(px, y - 0.75, 0.86, alea.uniform(-8, 8)):
                            remplir(
                                trace(
                                    *[
                                        (
                                            0.92 * math.cos(math.radians(60 * k)),
                                            0.9 * math.sin(math.radians(60 * k)),
                                        )
                                        for k in range(6)
                                    ]
                                ),
                                c,
                            )
                            remplir(
                                trace(
                                    *[
                                        (
                                            0.92 * math.cos(math.radians(60 * k)),
                                            0.9 * math.sin(math.radians(60 * k)),
                                        )
                                        for k in (3, 4, 5, 6)
                                    ],
                                    (0, 0)
                                ),
                                mix(c, "#FFE8CE", 0.34),
                            )
                else:
                    x = x1
                    while x < x2 - recul - 0.4:
                        l = min(alea.uniform(5, 9), x2 - recul - x)
                        c = alea.choice(tons)
                        remplir(rect(x, y - 1.44, l - 0.14, 1.4), c)
                        remplir(
                            rect(x, y - 1.44, l - 0.14, 0.46), mix(c, "#FFE8CE", 0.42)
                        )
                        remplir(
                            rect(x, y - 0.36, l - 0.14, 0.32), mix(c, "#1E1A3E", 0.4)
                        )
                        x += l

        remplir(trace((-2, 58), (-2, 38), (21, 38), (25.4, 58)), "#2E2A4A")
        mur(-2, 25.4, 58.4, 13, 0.24)
        mur(-2, 9.4, 39.6, 3, 0.2)
        remplir(rect(7.0, 48.6, 5.0, 9.4), "#1E1A36")
        remplir(
            rect(6.0, 47.0, 7.2, 1.7), degrade(0, 47, 0, 48.7, "#B8AEB2", "#5E5A7A")
        )
        frondaison(
            [
                (2, 35.0, 2.8),
                (6.4, 36.2, 2.2),
                (17.4, 39.0, 2.0),
                (-0.6, 45, 2.0),
                (24.6, 56.4, 1.8),
            ],
            ("#1E5E42", "#2E8A4A", "#7EC24E", "#D2E872"),
            alea,
            0.9,
        )
        for x, y, l in ((3.6, 38, 7), (15.6, 40.6, 6), (18.6, 40.4, 9), (22.0, 47, 5)):
            courbe(x, y, x + 0.8, y + l / 2, x - 0.2, y + l, "#4E9E4A", 0.4)
        remplir(rect(-1, 57.6, 27, 1.2), rgba("#0E5E8E", 150))
        for k in range(5):
            ligne(
                1 + 5 * k,
                59.4 + 0.5 * (k % 2),
                5 + 5 * k,
                59.4 + 0.5 * (k % 2),
                rgba("#FFFFFF", 180),
                0.3,
            )

    # 1.4 -- Village de Yap ----------------------------------------------------

    def rive():
        alea = random.Random(23)
        sol = trace(
            (30, 80),
            (30, 62.4),
            (40, 58.2, 54, 57.0),
            (76, 54.0, 102, 54.2),
            (102, 97),
            (62, 97),
            (52, 88.6, 37, 84.6),
            (25, 80.6, 21.6, 73.0),
            (20.4, 65.6, 30, 62.4),
        )
        trait(sol, rgba("#FFFFFF", 235), 1.5)
        remplir(sol, degrade(0, 55, 0, 95, "#A8D26E", "#E2D88E", "#FFEFC2", "#F2D29E"))
        with decoupe(sol):
            remplir(
                trace(
                    (30, 64),
                    (42, 60, 60, 59.4),
                    (80, 58.0, 102, 58.6),
                    (102, 53),
                    (30, 53),
                ),
                degrade(0, 54, 0, 63, "#4E9E4E", "#9ECB5E"),
            )
            herbes(
                150,
                (28, 58, 102, 66),
                2.0,
                ("#D2EA7E", "#4E9E4E", "#2E7E46", "#8ECA5E"),
                alea,
                0.2,
            )
            for _ in range(nombre(130)):
                ovale(
                    alea.uniform(22, 101),
                    alea.uniform(67, 95),
                    alea.uniform(0.1, 0.3),
                    alea.uniform(0.08, 0.18),
                    rgba(alea.choice(("#C89A6E", "#FFFFFF", "#D2A87E")), 180),
                )

    def maison_des_hommes(x, y, e):
        """Faluw : faîtage en proue et grand toit de palmes."""
        alea = random.Random(9)
        with repere(x, y, e):
            halo(0, 0.6, 22, 2.0, "#1E4E3E", 180)
            plateforme = trace((-18, 0.8), (-17, -2.8), (17, -2.8), (18, 0.8))
            moellons(
                plateforme,
                (-18, -3, 18, 1),
                2.4,
                1.2,
                ("#B8AEB2", "#8E8696", "#D2C8C2", "#A2988E"),
                "#4E4660",
                3,
            )
            remplir(
                rect(-14, -9.8, 28, 7.2), degrade(0, -10, 0, -3, "#3E2230", "#7E4A3A")
            )
            for k in range(9):
                remplir(
                    rect(-14.4 + 3.45 * k, -10.4, 1.1, 7.8),
                    degrade(
                        -14.4 + 3.45 * k, 0, -13.3 + 3.45 * k, 0, "#E2A86E", "#8E523A"
                    ),
                )
            for k in range(8):  # panneaux peints
                c = ("#F2E2C2", "#C83E36", "#2A1E2E")[k % 3]
                remplir(rect(-13.1 + 3.45 * k, -5.2, 2.0, 2.4), "#E2B87E")
                remplir(
                    trace(
                        (-13.0 + 3.45 * k, -2.9),
                        (-12.1 + 3.45 * k, -5.0),
                        (-11.2 + 3.45 * k, -2.9),
                    ),
                    c,
                )
            toit = trace(
                (-17.6, -8.4),
                (-19.6, -19.0, -24.4, -28.6),
                (-10.0, -23.0, 0, -22.8),
                (10.0, -23.0, 24.4, -28.6),
                (19.6, -19.0, 17.6, -8.4),
                (0, -9.8, -17.6, -8.4),
            )
            remplir(toit, degrade(-20, -26, 16, -8, "#FFE2A2", "#D29A5E", "#8E5A3E"))
            with decoupe(toit):
                for j in range(9):
                    y1 = -10.0 - 2.0 * j
                    for k in range(26 if detail else 12):
                        px = -22 + 44 * k / (25 if detail else 11)
                        d = 0.011 * px * px * j / 8
                        ligne(
                            px,
                            y1 - d,
                            px + alea.uniform(-0.3, 0.3),
                            y1 - d + 1.9,
                            rgba(alea.choice(("#FFF0C2", "#7E4A36", "#B87E4E")), 170),
                            0.42,
                        )
                    courbe(
                        -24,
                        y1 - 5.0 * j / 8,
                        0,
                        y1 + 0.4 + 3.0 * j / 8,
                        24,
                        y1 - 5.0 * j / 8,
                        rgba("#6E3E32", 130),
                        0.3,
                    )
            trait(
                trace(
                    (-24.6, -28.8),
                    (-10.0, -23.2, 0, -23.0),
                    (10.0, -23.2, 24.6, -28.8),
                    ferme=False,
                ),
                "#7E4636",
                1.1,
            )
            for s in (-1, 1):
                for k in range(3):
                    ovale((22.2 - 2.6 * k) * s, -27.4 + 0.86 * k, 0.5, 0.5, "#FFFFFF")

    def rai(x, y, r, graine, mousse=True, penche=0):
        """Disque de calcaire percé, épaisseur visible à droite."""
        alea = random.Random(graine)
        with repere(x, y, r, penche):
            pts = []
            for k in range(26):
                t, d = math.tau * k / 26, alea.uniform(0.965, 1.02)
                pts.append((d * math.cos(t), d * math.sin(t)))
            remplir(trace(*[(a + 0.17, b + 0.02) for a, b in pts]), "#5E526A")
            remplir(trace(*[(a + 0.1, b + 0.01) for a, b in pts]), "#8E7E86")
            disque = trace(*pts)
            remplir(
                disque,
                radial(-0.36, -0.46, 1.7, "#FFFBEA", "#E2D2BE", "#A89690", "#7E6E7E"),
            )
            with decoupe(disque):
                for rr, c in (
                    (0.8, "#8E7E86"),
                    (0.77, "#FFFBEA"),
                    (0.5, "#8E7E86"),
                    (0.47, "#FFFBEA"),
                ):
                    forme = QPainterPath()
                    forme.addEllipse(QPointF(0, 0), rr, rr)
                    trait(forme, rgba(c, 150), 0.032)
                for _ in range(nombre(12 * r)):
                    t, d = alea.uniform(0, math.tau), math.sqrt(alea.random())
                    ovale(
                        d * math.cos(t),
                        d * math.sin(t),
                        alea.uniform(0.012, 0.05),
                        alea.uniform(0.01, 0.035),
                        rgba(alea.choice(("#6E5E6E", "#FFFFFF", "#A8988E")), 150),
                    )
                if mousse:
                    for _ in range(nombre(5 * r)):
                        t = alea.uniform(-2.9, -0.3)
                        d = alea.uniform(0.84, 1.0)
                        ovale(
                            d * math.cos(t),
                            d * math.sin(t),
                            alea.uniform(0.05, 0.14),
                            alea.uniform(0.03, 0.08),
                            rgba(alea.choice(("#6EAE4E", "#3E7E46", "#A8D25E")), 220),
                        )
            ovale(0.02, 0, 0.2, 0.2, "#4E425A")
            ovale(0.05, 0.02, 0.15, 0.16, "#8ECA6E" if mousse else "#F2DCAA")

    def porteur(x, y, e, pas, sens, thu, collier):
        """Porteur en pagne thu, la perche sur l'épaule."""
        clair, moyen, sombre = "#C8825A", "#A05E42", "#6E3A30"
        with repere(x, y, e, 0, sens):
            halo(0, 0.2, 3.0, 0.6, "#8E5E4E", 170)
            a, b = (1.5, -1.3) if pas else (0.5, -0.6)
            remplir(
                ruban(
                    lisser([(-0.3, -6.2), (b * 0.5, -3.2), (b, -0.3)], 6),
                    (0.9, 0.72, 0.46),
                ),
                sombre,
            )
            ligne(b, -0.1, b + 0.8, 0.0, sombre, 0.6)
            remplir(
                ruban(
                    lisser([(0.4, -6.2), (a * 0.8 + 0.2, -3.2), (a, -0.3)], 6),
                    (0.95, 0.76, 0.5),
                ),
                moyen,
            )
            ligne(a, -0.1, a + 0.9, 0.0, moyen, 0.62)
            remplir(
                trace(
                    (-1.5, -7.0),
                    (1.6, -7.0),
                    (1.7, -4.6),
                    (0.9, -3.6),
                    (-0.8, -3.9),
                    (-1.5, -4.8),
                ),
                thu,
            )
            remplir(
                trace((-0.2, -6.8), (0.9, -6.8), (0.9, -2.9), (0.1, -3.1)),
                mix(thu, "#FFFFFF", 0.5),
            )
            torse = trace(
                (-1.4, -6.8),
                (-1.9, -9.2, -1.7, -11.0),
                (0, -12.0, 1.8, -11.0),
                (2.0, -9.0, 1.5, -6.8),
            )
            remplir(torse, degrade(-1.9, 0, 1.9, 0, clair, moyen, sombre))
            for k in range(7):  # collier de fleurs
                t = math.radians(20 + 23.4 * k)
                ovale(
                    1.15 * math.cos(t),
                    -10.9 + 1.5 * math.sin(t),
                    0.36,
                    0.36,
                    collier if k % 2 else "#FFFFFF",
                )
            ovale(0.4, -13.2, 1.2, 1.35, moyen)
            remplir(
                trace(
                    (-0.9, -13.2),
                    (-0.9, -14.9, 0.5, -14.8),
                    (1.7, -14.7, 1.6, -13.8),
                    (0.6, -14.0, -0.3, -12.7),
                ),
                "#1E121A",
            )
            for k in range(4):
                ovale(
                    -0.6 + 0.72 * k,
                    -14.2 + 0.12 * k * (3 - k) * -1,
                    0.34,
                    0.34,
                    collier if k % 2 else "#FFE24E",
                )
            ovale(1.1, -13.2, 0.15, 0.17, "#120A10")
            courbe(1.0, -12.5, 1.4, -12.4, 1.55, -12.7, "#4E2420", 0.14)

    def bras(x, y, e, sens):
        """Bras levé qui tient la perche, dessiné par-dessus."""
        with repere(x, y, e, 0, sens):
            remplir(
                ruban(
                    lisser([(-1.0, -10.6), (-2.6, -9.0), (-1.2, -11.8)], 6),
                    (0.62, 0.56, 0.4),
                ),
                "#B87050",
            )
            ovale(-1.1, -12.0, 0.56, 0.5, "#C8825A")

    def cortege(x, y, e):
        """La pierre voyage sur une perche passée dans le trou."""
        places = (
            (-20.6, 0, "#E2303E", "#FFC23E"),
            (-15.6, 1, "#2E62D2", "#FF6E9E"),
            (-10.9, 0, "#FFB82E", "#FF5E4E"),
            (10.9, 1, "#8E3EC2", "#FFE24E"),
            (15.6, 0, "#1E9E7E", "#FF6E9E"),
            (20.6, 1, "#E2303E", "#FFC23E"),
        )
        halo(x, y + 0.2, 11 * e, 1.3 * e, "#8E5E4E", 190)
        for dx, pas, thu, collier in places:
            porteur(x + dx * e, y, e, pas, 1, thu, collier)
        ligne(
            x - 23.6 * e, y - 11.9 * e, x + 23.6 * e, y - 12.5 * e, "#5E3428", 1.15 * e
        )
        ligne(
            x - 23.6 * e, y - 12.2 * e, x + 23.6 * e, y - 12.8 * e, "#D2965E", 0.44 * e
        )
        for dx, *_ in places:
            bras(x + dx * e, y, e, 1)
        rai(x, y - 11.2 * e, 9.6 * e, 4, False, 4)
        ovale(x + 0.2 * e, y - 12.0 * e, 0.8 * e, 0.8 * e, "#D2965E")
        ovale(x + 0.2 * e, y - 12.0 * e, 0.44 * e, 0.44 * e, "#8E5236")

    # 1.5 -- Raie manta et récif -----------------------------------------------

    def recif():
        alea = random.Random(31)
        for x, y, r, tons in (
            (2, 91.4, 5.0, ("#A82E6E", "#E24E8E", "#FFA2C2")),
            (12.4, 93.8, 3.4, ("#C85E1E", "#FF9A3E", "#FFE28E")),
            (47, 93.4, 4.0, ("#5E2EA2", "#9E62E2", "#E2B8FF")),
            (54.6, 94.6, 3.0, ("#C83E3E", "#FF7E5E", "#FFD2A8")),
            (-0.4, 80.0, 2.6, ("#C85E1E", "#FF9A3E", "#FFE28E")),
        ):
            for k in range(12):  # coraux branchus
                a = math.radians(-168 + 14.2 * k)
                l = r * alea.uniform(0.75, 1.1)
                x2, y2 = x + l * math.cos(a), y + l * math.sin(a)
                courbe(
                    x,
                    y + 1,
                    x + 0.4 * l * math.cos(a),
                    y + 0.7 * l * math.sin(a),
                    x2,
                    y2,
                    tons[k % 2],
                    0.17 * r,
                )
                ovale(x2, y2, 0.11 * r, 0.11 * r, tons[2])
        for x, y, c in (
            (8, 82.4, "#FFE24E"),
            (11.6, 84.4, "#FFE24E"),
            (7.0, 86.0, "#FFE24E"),
            (44.0, 88.2, "#FF8E3E"),
            (48.4, 87.4, "#FF8E3E"),
        ):
            with repere(x, y, 0.72):
                remplir(
                    trace(
                        (2.4, 0),
                        (0.4, -1.8, -1.6, -0.3),
                        (-3.0, -1.4),
                        (-2.7, 0),
                        (-3.0, 1.4),
                        (-1.6, 0.3),
                        (0.4, 1.8, 2.4, 0),
                    ),
                    c,
                )
                ligne(0.4, -1.0, 0.4, 1.0, "#1E1E3E", 0.4)
                ovale(1.4, -0.3, 0.24, 0.24, "#1E1E3E")

    def manta(x, y, e, angle):
        """Raie manta vue de dessus, glissant dans l'eau claire."""
        with repere(x + 1.6, y + 4.4, e, angle):  # ombre sur le fond
            remplir(
                trace(
                    (9, 0),
                    (3, -8, -3, -17),
                    (-5, -7, -7.4, -1.6),
                    (-7.4, 1.6),
                    (-5, 7, -3, 17),
                    (3, 8, 9, 0),
                ),
                rgba("#0E3E72", 80),
            )
        with repere(x, y, e, angle):
            courbe(-7.0, 0, -13, 0.6, -19, -1.6, "#16203E", 0.5)
            for s in (-1, 1):  # nageoires céphaliques
                remplir(
                    trace(
                        (7.4, 1.4 * s),
                        (10.6, 1.8 * s, 12.0, 3.4 * s),
                        (10.6, 4.4 * s, 7.4, 3.8 * s),
                    ),
                    degrade(7, 0, 12, 0, "#2A3A66", "#5E7EA8"),
                )
            corps = trace(
                (9.0, 0),
                (8.8, -2.6, 6.8, -4.0),
                (4.4, -7.2, 1.6, -13.0),
                (-0.4, -17.6, -5.0, -19.6),
                (-3.6, -14.0, -3.8, -9.6),
                (-4.6, -5.0, -7.6, -1.4),
                (-7.6, 1.4),
                (-4.6, 5.0, -3.8, 9.6),
                (-3.6, 14.0, -5.0, 19.6),
                (-0.4, 17.6, 1.6, 13.0),
                (4.4, 7.2, 6.8, 4.0),
                (8.8, 2.6, 9.0, 0),
            )
            remplir(corps, degrade(9, 0, -7, 0, "#3E527E", "#22305A", "#16203E"))
            with decoupe(corps):
                for s in (-1, 1):  # épaulettes blanches
                    remplir(
                        trace(
                            (5.4, 1.5 * s),
                            (4.8, 5.0 * s, 1.4, 9.6 * s),
                            (0.6, 6.0 * s, 2.4, 2.0 * s),
                        ),
                        rgba("#F2FAFF", 235),
                    )
                    courbe(
                        4.0,
                        5.6 * s,
                        0.6,
                        12.0 * s,
                        -4.4,
                        19.2 * s,
                        rgba("#8EC2E2", 190),
                        0.5,
                    )
                    for k in range(3):
                        courbe(
                            0.4 - 1.6 * k,
                            1.8 * s,
                            -0.4 - 1.6 * k,
                            3.4 * s,
                            -1.6 - 1.6 * k,
                            4.4 * s,
                            rgba("#0E1430", 160),
                            0.24,
                        )
                halo(3, 0, 6, 2.4, "#7EA2D2", 150)
            for s in (-1, 1):
                ovale(7.2, 4.0 * s, 0.62, 0.56, "#0A0E20")
                ovale(7.4, 4.1 * s, 0.2, 0.2, "#FFFFFF")

    def caustiques():
        alea = random.Random(18)
        eau = trace(
            (-2, 62),
            (21, 62),
            (19.6, 72, 25, 80),
            (36, 86, 50, 88),
            (58, 92, 62, 97),
            (-2, 97),
        )
        with decoupe(eau):
            for _ in range(nombre(95)):
                x, y = alea.uniform(-2, 62), alea.uniform(62, 95)
                l = alea.uniform(1.6, 4.4)
                courbe(
                    x,
                    y,
                    x + l / 2,
                    y + alea.uniform(-1.3, 1.3),
                    x + l,
                    y + alea.uniform(-0.6, 0.6),
                    rgba("#E8FFF6", 130),
                    alea.uniform(0.16, 0.4),
                )

    # 1.6 -- Crabe de cocotier et hibiscus -------------------------------------

    def crabe(x, y, e):
        with repere(x, y, e):
            halo(0, 0.6, 8, 1.2, "#8E5E4E", 200)
            bleu, clair, sombre = "#5E3E8E", "#8E72D2", "#36204E"
            for s in (-1, 1):
                for k in range(3):
                    courbe(
                        2.4 * s,
                        -2.4 + 0.5 * k,
                        (6.4 + 0.6 * k) * s,
                        -5.0 + 1.6 * k,
                        (7.4 + 0.3 * k) * s,
                        0.4 + 0.3 * k,
                        sombre if k % 2 else bleu,
                        0.9,
                    )
                courbe(2.4 * s, -3.2, 5.2 * s, -4.2, 5.0 * s, -1.4, bleu, 1.5)
                pince = trace(
                    (4.4 * s, -2.0),
                    (6.6 * s, -1.2, 5.6 * s, 1.2),
                    (4.6 * s, 0.6),
                    (4.0 * s, 1.4),
                    (2.9 * s, 0.2, 4.4 * s, -2.0),
                )
                remplir(pince, degrade(0, -2, 0, 1.4, clair, "#E2562E"))
            corps = trace(
                (-3.2, -1.2),
                (-3.8, -5.6, 0, -6.4),
                (3.8, -5.6, 3.2, -1.2),
                (0, 0.6, -3.2, -1.2),
            )
            remplir(corps, degrade(-3, -6, 3, 0, "#B29AF2", bleu, sombre))
            for k in range(3):
                courbe(
                    -2.8 + 0.3 * k,
                    -4.6 + 1.2 * k,
                    0,
                    -3.8 + 1.2 * k,
                    2.8 - 0.3 * k,
                    -4.6 + 1.2 * k,
                    rgba(sombre, 190),
                    0.3,
                )
            for s in (-1, 1):
                ligne(0.8 * s, -2.0, 1.2 * s, -3.4, "#E2562E", 0.4)
                ovale(1.2 * s, -3.6, 0.5, 0.54, "#120A18")
                ovale(1.05 * s, -3.8, 0.16, 0.16, "#FFFFFF")
                courbe(0.6 * s, -1.6, 2.6 * s, -5.4, 5.0 * s, -7.4, "#E2562E", 0.24)

    def hibiscus(x, y, e):
        with repere(x, y, e):
            for a in (-160, -120, -75, -30, 10):
                feuille(0, 0, a, 6.4, 1.9, "#2E8A4A", "#A8E272")
            for px, py, r, c in (
                (-3.0, -3.4, 3.5, "#FF3E5E"),
                (3.0, -2.6, 3.1, "#FFB82E"),
                (0.6, -6.4, 2.7, "#FF7EA8"),
            ):
                corolle(px, py, r, 5, 14, c, "#8E1236", 0.62, 0.0, 0.9)
                courbe(px, py, px + 0.7, py - 1.2, px + 1.5, py - 1.9, "#FFE27E", 0.4)
                ovale(px + 1.5, py - 1.9, 0.34, 0.34, "#FFF2A2")

    # 1.7 -- Frise et drapeau --------------------------------------------------

    def frise():
        """Tissage lavalava en bananier et hibiscus."""
        remplir(rect(-1, 94.2, 102, 7), "#1E1624")
        for y, l, c in (
            (94.2, 0.6, "#F2DCB2"),
            (95.3, 0.4, "#D2303E"),
            (99.4, 0.4, "#D2303E"),
        ):
            remplir(rect(-1, y, 102, l), c)
        for k in range(18):
            x = -1 + 5.8 * k
            for j, c in enumerate(("#F2DCB2", "#D2303E", "#F2DCB2")):
                t = 1.45 - 0.46 * j
                remplir(
                    trace(
                        (x - 1.5 * t, 97.5),
                        (x, 97.5 - t),
                        (x + 1.5 * t, 97.5),
                        (x, 97.5 + t),
                    ),
                    c if j != 1 else "#1E1624",
                )
            for d in (2.5, 2.9, 3.3):
                ligne(
                    x + d, 96.2, x + d, 98.8, "#F2DCB2" if d != 2.9 else "#E2A83E", 0.22
                )

    def drapeau():
        l, h = 21.0, 11.05
        with cadre_drapeau(l, h):
            remplir(rect(0, 0, l, h), "#75B2DD")
            for u, v, a in (
                (0.5, 0.2, -90),
                (0.34, 0.5, 180),
                (0.66, 0.5, 0),
                (0.5, 0.8, 90),
            ):
                remplir(etoile(u * l, v * h, 1.12, 0.382, 5, a), "#FFFFFF")

    # 1.8 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        sokehs()
        lagon()
        pirogue(50.0, 49.6, 0.62)
        nan_madol()
        palmier(63.0, 59.0, 60.0, 34.0, 1.2, 2, ("#2E8A4A", "#4EA852", "#1E6E46"))
        palmier(97.0, 58.0, 98.6, 25.0, 1.34, 4, ("#2E8A4A", "#4EA852", "#1E6E46"))
        rive()
        maison_des_hommes(81.0, 59.0, 0.86)
        rai(33.6, 62.6, 3.0, 11, True, -8)
        rai(41.4, 61.4, 3.9, 12, True, 5)
        rai(50.8, 60.8, 4.6, 13, True, -4)
        rai(97.6, 63.8, 4.6, 14, True, 7)
        recif()
        manta(23.0, 82.6, 0.8, -22)
        caustiques()
        cortege(65.6, 83.2, 1.14)
        crabe(74.6, 92.4, 0.74)
        hibiscus(93.6, 92.6, 1.06)
        frise()
        assombrir_bords("#0E2E6E", 70)
        drapeau()
    finally:
        painter.restore()
