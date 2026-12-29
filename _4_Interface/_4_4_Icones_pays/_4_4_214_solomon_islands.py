################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.214 – Îles Salomon                                                       #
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


def draw_solomon_islands_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    Naufragé sur un îlot, on n'a ni papier ni encre : le message se grave sur une noix de coco, et deux
    habitants des îles l'emportent en pirogue. L'histoire est vraie, à part le timbre : en août 1943,
    Biuku Gasa et Eroni Kumana sauvèrent ainsi l'équipage du futur président Kennedy, qui garda la coque
    sur son bureau. À la proue, le nguzu nguzu, gardien des pirogues ; frise d'incrustations de nacre.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (47.0, 26.0)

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

    # 1.2 -- Le lagon au soleil couchant ---------------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 60),
            degrade(0, 0, 0, 50, "#5E56B6", "#D27EBE", "#FFA88E", "#FFE2A2"),
        )
        x, y = SOLEIL
        rayons(x, y, 26, 130, "#FFF2C2", 62)
        halo(x, y, 27, 25, "#FFE28E", 245)
        ovale(x, y, 6.6, 6.6, "#FFF9D2")
        alea = random.Random(992)
        for cx, cy, l, h in (
            (36.0, 10.0, 8.0, 2.8),
            (12.0, 27.0, 8.0, 2.6),
            (66.0, 33.0, 6.0, 2.0),
        ):
            nuage(cx, cy, l, h, "#FFF6F2", "#FFC6B6", "#A272BE", alea, 24)

    def iles():
        """Un volcan et des îlots coiffés de cocotiers."""
        alea = random.Random(33)
        montagne(
            (
                (-8, 50),
                (2, 45),
                (12, 37.4),
                (17.6, 34.4),
                (21.0, 34.6),
                (30, 41),
                (41, 48),
                (46, 50),
            ),
            51,
            "#B27EB6",
            "#6E5AA6",
            alea,
            rugosite=0.5,
        )
        remplir(
            rect(-1, 40, 52, 11),
            degrade(0, 40, 0, 50, rgba("#FFCEB2", 0), rgba("#FFD2B2", 170)),
        )
        remplir(
            trace(
                (56, 50),
                (62, 46.8, 72, 47.4),
                (84, 45.0, 101, 48.0),
                (101, 51),
                (56, 51),
            ),
            degrade(0, 45, 0, 51, "#8E62A2", "#5E5296"),
        )
        for k in range(9):
            x = 60 + 4.4 * k + alea.uniform(-1, 1)
            ligne(x, 48.4, x + 0.5, 43.4 - (k % 3), "#5E4A8E", 0.4)
            for a in (-170, -130, -90, -50, -10):
                plume(x + 0.5, 43.4 - (k % 3), a, 2.2, 0.45, "#5E4A8E")

    def lagon():
        """Eau transparente : le récif affleure."""
        alea = random.Random(76)
        remplir(
            rect(-1, 50, 102, 45),
            degrade(
                0, 50, 0, 93, "#FFC29E", "#8ECEC6", "#2EBEC6", "#1696B6", "#0E6E9E"
            ),
        )
        reflets(47, 50.6, 72, ("#FFFFFF", "#FFF2BE", "#FFD2AE"), alea, 60, 24)
        for x, y, e, c, forme in (
            (8, 91, 1.2, "#FF6E8E", 0),
            (20, 92.6, 1.0, "#FFB24E", 1),
            (31, 91.4, 1.1, "#B26EE2", 0),
            (45, 92.4, 1.2, "#FF7E5E", 1),
            (55, 92.0, 0.9, "#FFD25E", 0),
        ):
            corail(x, y, e, c, forme)
        for x, y, e, c, s in (
            (14, 85.6, 1.0, "#FFD23E", 1),
            (36.6, 85.4, 1.0, "#FF8E3E", -1),
            (41.4, 87.6, 0.86, "#FF8E3E", -1),
            (25.4, 87.6, 0.86, "#5EE2F2", 1),
        ):
            poisson(x, y, e, c, s)
        painter.fillRect(QRectF(-1, 78, 102, 16), rgba("#1EAEC2", 60))

    def corail(x, y, e, couleur, forme):
        with repere(x, y, e):
            if forme:
                for a in (-150, -124, -98, -74, -48, -26):
                    t = math.radians(a)
                    ligne(0, 0, 4.8 * math.cos(t), 5.6 * math.sin(t), couleur, 1.3)
                    ligne(
                        2.8 * math.cos(t),
                        3.2 * math.sin(t),
                        4.2 * math.cos(t + 0.5),
                        5.0 * math.sin(t + 0.5),
                        mix(couleur, "#FFFFFF", 0.3),
                        0.9,
                    )
            else:
                ovale(
                    0,
                    0.6,
                    5.0,
                    4.4,
                    radial(
                        -1.4,
                        -2.4,
                        6.6,
                        mix(couleur, "#FFFFFF", 0.5),
                        couleur,
                        mix(couleur, "#3E2E7E", 0.4),
                    ),
                )
                for k in range(5):
                    courbe(
                        -3.6 + 1.8 * k,
                        1.0,
                        -2.6 + 1.3 * k,
                        -1.6,
                        -1.8 + 0.9 * k,
                        -3.0,
                        rgba("#FFFFFF", 110),
                        0.4,
                    )

    def poisson(x, y, e, couleur, sens):
        with repere(x, y, e, 0, sens):
            remplir(trace((-2.6, 0), (-5.0, -1.9), (-4.4, 0), (-5.0, 1.9)), couleur)
            ovale(
                0,
                0,
                3.0,
                1.9,
                degrade(0, -2, 0, 2, mix(couleur, "#FFFFFF", 0.3), couleur),
            )
            with decoupe(
                trace(
                    (-3, 0),
                    (-3, -2.5, 0, -1.9),
                    (3, -2, 3, 0),
                    (3, 2, 0, 1.9),
                    (-3, 2.5, -3, 0),
                )
            ):
                for px in (-1.0, 0.8):
                    ligne(px, -2.4, px, 2.4, "#FFFFFF", 0.66)
            ovale(1.9, -0.4, 0.42, 0.46, "#1E1A2E")

    # 1.3 -- L'îlot du naufragé ------------------------------------------------

    def ilot():
        remplir(
            trace(
                (52, 80),
                (60, 73.0, 76, 73.6),
                (90, 73.0, 101, 74.8),
                (101, 95),
                (60, 95),
                (50, 88, 52, 80),
            ),
            degrade(0, 73, 0, 92, "#CEF6E2", "#5EDACE"),
        )
        sable = trace(
            (57.6, 80.6),
            (66, 72.4, 80, 72.0),
            (92, 71.6, 101, 73.4),
            (101, 95),
            (70, 95),
            (60.0, 89.6, 57.6, 80.6),
        )
        remplir(sable, degrade(0, 72, 0, 94, "#FFF2CE", "#FFDCA6", "#E2AE7E"))
        alea = random.Random(9)
        with decoupe(sable):
            for _ in range(nombre(110)):
                ovale(
                    alea.uniform(58, 100),
                    alea.uniform(73, 93),
                    0.24,
                    0.16,
                    rgba(alea.choice(("#B27E56", "#FFFFFF")), 170),
                )
        palmier(
            94.0,
            80,
            78.6,
            17.0,
            1.5,
            3,
            ("#1E6E5E", "#3E9E56", "#A2CE5E"),
            ("#7E4E4A", "#D29A6E"),
            noix="#8E5E3E",
        )
        herbes(26, (86, 78, 101, 84), 4.0, ("#3E8E5E", "#7EBA56"), alea, 0.2)

    def etoile_de_mer(x, y):
        remplir(etoile(x, y, 2.5, 0.42, 5, -80), "#FF6E5E")
        for k in range(5):
            a = math.radians(-80 + 72 * k)
            ovale(x + 1.1 * math.cos(a), y + 1.1 * math.sin(a), 0.24, 0.24, "#FFD2B2")

    def membre(points, largeurs, couleur):
        """Bras ou jambe, articulation arrondie."""
        p = ruban(lisser(points, 8), largeurs)
        p.addEllipse(QPointF(*points[0]), largeurs[0], largeurs[0])
        p.setFillRule(Qt.FillRule.WindingFill)
        remplir(p, couleur)

    def naufrage():
        """Marin en guenilles, tourné vers la pirogue."""
        peau, ombre, clair = "#EEA682", "#BE7258", "#FFCEA6"
        ovale(0, 0.6, 10, 1.5, rgba("#7E4A5E", 110))
        # Jambes et pantalon effiloché
        for x, c in ((3.0, ombre), (-3.0, peau)):
            membre([(x, -15), (x - 0.4, -7), (x, -1.4)], (2.6, 2.0, 1.4), c)
            remplir(
                trace(
                    (x + 1.8, 0.6),
                    (x + 1.8, -2.2, x - 0.6, -2.2),
                    (x - 4.6, -1.6, x - 4.6, 0.6),
                ),
                c,
            )
        remplir(
            trace(
                (-6.2, -20),
                (6.2, -20),
                (6.6, -9.6),
                (5.0, -8.0),
                (4.2, -9.6),
                (2.6, -7.8),
                (1.6, -9.6),
                (0.3, -14),
                (-0.8, -9.4),
                (-2.2, -7.6),
                (-3.6, -9.4),
                (-5.2, -7.8),
                (-6.4, -9.6),
            ),
            degrade(-6, 0, 6, 0, "#4E76AE", "#2E4E82"),
        )
        # Bras du fond, grand salut
        membre([(4.8, -31.0), (11.0, -31.4), (12.6, -39.6)], (2.2, 1.9, 1.3), ombre)
        ovale(12.8, -40.6, 1.8, 1.8, ombre)
        for a in (-134, -106, -78, -50):
            t = math.radians(a)
            ligne(
                12.8,
                -41.0,
                12.8 + 3.6 * math.cos(t),
                -41.0 + 3.6 * math.sin(t),
                ombre,
                1.0,
            )
        # Tricot déchiré
        tricot = trace(
            (-6.0, -19),
            (-6.6, -31.0, -3.8, -33.4),
            (3.8, -33.4),
            (6.6, -31.0, 6.0, -19),
            (3.8, -20.4),
            (2.2, -17.8),
            (-0.4, -20.2),
            (-2.6, -17.8),
        )
        remplir(tricot, "#FFFFFF")
        with decoupe(tricot):
            for k in range(8):
                remplir(rect(-8, -32.4 + 2.2 * k, 16, 1.0), "#E2465E")
            painter.fillRect(QRectF(1.6, -34, 6, 18), rgba("#5E2E7E", 44))

        # Tête
        remplir(ruban([(0, -32), (-0.4, -36)], (2.2, 2.0)), ombre)
        remplir(trace((4.2, -44.0), (7.4, -40.0, 5.4, -35.0), (2.0, -36.0)), "#8E4E2E")
        ovale(-0.6, -40.2, 5.2, 5.7, degrade(-6, 0, 5, 0, clair, peau, ombre))
        ovale(4.0, -39.8, 1.0, 1.4, peau)
        remplir(
            trace(
                (4.6, -39.0),
                (3.0, -37.6, -0.6, -38.0),
                (-3.6, -37.8, -5.6, -39.4),
                (-6.8, -33.6, -3.4, -31.4),
                (-2.6, -32.6),
                (-1.0, -30.2),
                (0.6, -32.2),
                (2.4, -30.8),
                (3.0, -33.0),
                (5.6, -34.6, 4.6, -39.0),
            ),
            "#C2683E",
        )
        remplir(
            trace(
                (-3.8, -37.0),
                (-1.4, -36.4, 1.2, -37.0),
                (0.6, -34.2, -1.4, -34.2),
                (-3.2, -34.2, -3.8, -37.0),
            ),
            "#7E1E2E",
        )
        remplir(
            trace(
                (-3.6, -36.95),
                (-1.4, -36.4, 1.0, -36.95),
                (0.6, -35.8, -1.4, -35.7),
                (-3.2, -35.8, -3.6, -36.95),
            ),
            "#FFFFFF",
        )
        for px in (-3.4, 0.6):
            ovale(px, -41.0, 1.2, 1.35, "#FFFFFF")
            ovale(px - 0.5, -40.8, 0.7, 0.85, "#2A1A2E")
            courbe(px - 1.2, -43.2, px, -44.2, px + 1.2, -43.0, "#8E4E2E", 0.6)
        remplir(
            trace((-1.8, -40.4), (-3.4, -38.2, -1.8, -37.8), (-0.8, -38.2)), "#DA7E62"
        )
        remplir(
            trace(
                (-5.8, -44.0),
                (-6.0, -48.6, -0.4, -48.8),
                (5.4, -48.8, 4.8, -43.6),
                (0, -46.0, -5.8, -44.0),
            ),
            "#FFFFFF",
        )
        remplir(
            trace(
                (-6.2, -43.4),
                (0, -46.0, 5.2, -43.0),
                (5.0, -45.4),
                (0, -48.0, -6.0, -45.6),
            ),
            degrade(-6, 0, 5, 0, "#FFFFFF", "#CED6EA"),
        )

    def bras_tendu():
        peau, clair = "#EEA682", "#FFCEA6"
        membre(
            [(-4.8, -30.8), (-9.4, -27.0), (-15.0, -29.6)],
            (2.5, 2.0, 1.4),
            degrade(-16, 0, -4, 0, clair, peau),
        )
        remplir(
            trace(
                (-2.0, -33.2),
                (-6.6, -34.2, -9.4, -29.0),
                (-6.8, -25.6),
                (-3.0, -28.0),
                (-2.0, -30.0),
            ),
            "#FFFFFF",
        )
        ligne(-8.3, -29.6, -6.0, -26.8, "#E2465E", 0.9)
        remplir(
            trace(
                (-14.0, -28.0),
                (-17.6, -26.6, -19.6, -28.6),
                (-19.0, -30.0),
                (-14.6, -31.0),
            ),
            clair,
        )

    def coco_timbree(x, y, e):
        """Fibre brune, SOS gravé et timbre bien collé."""
        with repere(x, y, e, -8):
            ovale(
                0, 0, 5.6, 4.9, radial(-1.8, -2.0, 8.4, "#D29A62", "#8E5636", "#5E3426")
            )
            for k in range(9):
                t = math.radians(200 + 17 * k)
                ligne(
                    4.6 * math.cos(t),
                    4.0 * math.sin(t),
                    5.5 * math.cos(t + 0.06),
                    4.9 * math.sin(t + 0.06),
                    "#C28E5E",
                    0.3,
                )
            lettres = QPainterPath()
            for px in (-3.9, 1.5):
                lettres.moveTo(px + 2.2, -0.7)
                lettres.cubicTo(px + 1.0, -1.7, px - 0.2, -0.9, px + 0.2, 0.0)
                lettres.cubicTo(px + 0.6, 0.8, px + 2.2, 0.5, px + 2.2, 1.6)
                lettres.cubicTo(px + 2.2, 2.7, px + 0.8, 2.8, px - 0.1, 1.9)
            lettres.addEllipse(QPointF(0.0, 0.6), 0.95, 1.75)
            trait(lettres, "#3E2018", 1.15)
            trait(lettres, "#FFF6DE", 0.7)
            with repere(2.5, -3.5, 0.92, 12):
                remplir(rect(-1.5, -1.7, 3.0, 3.4), "#FFFFFF")
                for k in range(4):
                    for s in (-1, 1):
                        ovale(-1.15 + 0.77 * k, 1.7 * s, 0.22, 0.22, "#FFFFFF")
                        ovale(1.5 * s, -1.3 + 0.87 * k, 0.22, 0.22, "#FFFFFF")
                remplir(rect(-1.1, -1.3, 2.2, 2.6), "#1EA6BE")
                remplir(etoile(0, 0, 0.9), "#FFE27E")

    # 1.4 -- La pirogue --------------------------------------------------------

    def pirogue():
        """Coque noire incrustée de nacre, proue et poupe dressées."""
        remplir(
            trace(
                (2, 81.0),
                (28, 86.0, 58, 80.0),
                (52, 84.6, 28, 85.6),
                (8, 85.0, 2, 81.0),
            ),
            rgba("#0E3E6E", 110),
        )
        coque = trace(
            (6.4, 42.0),
            (9.4, 43.0, 9.6, 47.0),
            (9.6, 59.0, 14.6, 68.0),
            (32, 71.4, 50.0, 68.2),
            (54.4, 63.0, 54.8, 54.0),
            (55.4, 50.8, 58.4, 50.6),
            (59.8, 64.0, 55.0, 74.4),
            (51.6, 81.6, 44.0, 82.0),
            (28, 84.0, 14.0, 82.0),
            (5.4, 80.6, 3.8, 68.0),
            (2.6, 54.0, 6.4, 42.0),
        )
        remplir(coque, degrade(0, 42, 0, 83, "#4E3246", "#2E1E32", "#1A1222"))
        trait(trace((14.6, 68.0), (32, 71.4, 50.0, 68.2), ferme=False), "#C27E56", 1.2)
        nacre = ("#FFFFFF", "#D2F6F2", "#FFE2F2", "#E2E6FF")
        for k in range(17):  # dents de nacre le long du bordé
            x = 12.6 + 2.36 * k
            y = 77.4 - 0.012 * (x - 31) ** 2
            remplir(
                trace((x - 1.0, y), (x, y - 2.4), (x + 1.0, y), (x, y + 0.7)),
                nacre[k % 4],
            )
            ovale(x, y + 2.2, 0.42, 0.42, nacre[(k + 1) % 4])
        for k in range(8):  # et sur la proue
            y = 48.0 + 2.7 * k
            x = 6.3 - 0.06 * k + 0.02 * k * k
            remplir(
                trace((x - 1.2, y), (x, y - 1.1), (x + 1.2, y), (x, y + 1.1)),
                nacre[k % 4],
            )
            remplir(
                trace(
                    (57.0 - 0.07 * k * k, 53.4 + 2.5 * k),
                    (58.0 - 0.07 * k * k, 54.4 + 2.5 * k),
                    (57.0 - 0.07 * k * k, 55.4 + 2.5 * k),
                    (56.2 - 0.07 * k * k, 54.4 + 2.5 * k),
                ),
                nacre[(k + 2) % 4],
            )
        for k in range(5):  # plumet de proue
            plume(
                6.6,
                43.0,
                -128 + 19 * k,
                6.4,
                0.8,
                ("#FFFFFF", "#FF5E6E", "#FFD25E", "#FF5E6E", "#FFFFFF")[k],
            )
        nguzu(4.6, 73.0)

    def nguzu(x, y):
        """Figure de proue au ras de l'eau, elle veille sur la route."""
        with repere(x, y, 1.0):
            remplir(
                trace(
                    (-3.0, -4.0),
                    (-3.4, -8.4, 0.6, -8.6),
                    (4.2, -8.4, 4.0, -3.6),
                    (3.6, 0.4, 0.4, 0.8),
                    (-1.8, 0.8, -3.8, -0.6),
                    (-4.4, -2.0, -3.0, -4.0),
                ),
                "#1A1222",
            )
            trait(
                trace((-2.6, -3.0), (0.4, -2.4, 2.8, -5.0), ferme=False), "#FFFFFF", 0.5
            )
            trait(
                trace((-3.0, -0.8), (0.2, 0.0, 2.6, -2.4), ferme=False), "#FFFFFF", 0.5
            )
            ovale(-0.6, -5.4, 1.3, 1.3, "#FFFFFF")
            ovale(-0.8, -5.4, 0.65, 0.65, "#1A1222")
            ovale(2.6, -4.6, 0.7, 1.1, "#D2F6F2")

    def collier(y):
        for k in range(7):
            t = -1 + k / 3
            ovale(
                3.4 * t, y - 1.4 * t * t, 0.62, 0.62, "#FFFFFF" if k % 2 else "#FF9E7E"
            )

    def rameur(blond, regard):
        """Buste de face ; origine à la ceinture."""
        peau, ombre, clair = "#7E4A3A", "#4E2A2C", "#AE6E50"
        torse = trace(
            (-5.0, 1),
            (-5.4, -8.6, -5.8, -11.0),
            (-4.6, -13.4, 0, -13.4),
            (4.6, -13.4, 5.8, -11.0),
            (5.4, -8.6, 5.0, 1),
        )
        remplir(torse, degrade(-6, 0, 6, 0, ombre, peau, clair))
        courbe(-3.6, -8.4, -1.6, -7.4, 0, -8.4, rgba(ombre, 160), 0.4)
        courbe(0, -8.4, 1.6, -7.4, 3.6, -8.4, rgba(ombre, 160), 0.4)
        remplir(ruban([(0, -12.0), (0, -16.0)], (2.1, 1.9)), ombre)
        collier(-10.4)
        cheveux = "#F2C25E" if blond else "#2A1A22"
        for k in range(13):  # boucles serrées
            a = math.radians(170 + 200 * k / 12)
            ovale(4.6 * math.cos(a), -20.2 + 4.9 * math.sin(a), 1.9, 1.8, cheveux)
        for s in (-1, 1):
            ovale(4.7 * s, -18.4, 0.9, 1.3, peau)
        ovale(0, -18.8, 4.8, 5.4, degrade(-5, 0, 5, 0, ombre, peau, clair))
        for k in range(9):
            a = math.radians(196 + 148 * k / 8)
            ovale(3.9 * math.cos(a), -20.6 + 3.6 * math.sin(a), 1.5, 1.3, cheveux)
        ovale(0, -23.4, 3.0, 1.8, cheveux)
        for s in (-1, 1):
            ovale(1.9 * s, -19.0, 1.1, 1.25, "#FFFFFF")
            ovale(1.9 * s + 0.45 * regard, -18.9, 0.65, 0.8, "#1E1220")
            courbe(
                1.9 * s - 1.1,
                -20.7,
                1.9 * s,
                -21.5,
                1.9 * s + 1.1,
                -20.7,
                "#8E5E2E" if blond else "#1E1220",
                0.44,
            )
        courbe(-0.8, -17.0, 0, -16.5, 0.8, -17.0, ombre, 0.5)
        remplir(
            trace(
                (-2.3, -15.8),
                (0, -15.2, 2.3, -15.8),
                (1.6, -13.4, 0, -13.4),
                (-1.6, -13.4, -2.3, -15.8),
            ),
            "#7E1E2E",
        )
        remplir(
            trace(
                (-2.1, -15.75),
                (0, -15.2, 2.1, -15.75),
                (1.6, -14.7, 0, -14.6),
                (-1.6, -14.7, -2.1, -15.75),
            ),
            "#FFFFFF",
        )

    def equipage():
        peau, ombre, clair = "#7E4A3A", "#4E2A2C", "#AE6E50"
        # Celui de l'avant tient la pagaie, prêt à partir
        with repere(22.6, 69.6, 1.0):
            membre([(-5.0, -11.0), (-6.8, -4.0), (-9.0, -5.4)], (2.1, 1.8, 1.2), ombre)
            rameur(True, 1)
            ligne(-8.4, 2.0, -10.6, -22.0, "#A8683E", 1.4)
            with repere(-10.5, -21.0, 1, -95):
                remplir(
                    trace(
                        (-1.0, -0.9),
                        (3.0, -3.0, 8.0, -2.2),
                        (12.4, 0),
                        (8.0, 2.2, 3.0, 3.0),
                        (-1.0, 0.9),
                    ),
                    degrade(0, -2.6, 0, 2.6, "#F2B27E", "#A8683E"),
                )
                for k in range(3):
                    remplir(
                        trace(
                            (3.0 + 2.2 * k, -1.2),
                            (4.0 + 2.2 * k, 0),
                            (3.0 + 2.2 * k, 1.2),
                            (3.6 + 2.2 * k, 0),
                        ),
                        "#5E2E2E",
                    )
            membre(
                [(5.0, -11.0), (8.8, -6.4), (4.4, -2.0)],
                (2.2, 1.9, 1.2),
                degrade(4, 0, 11, 0, peau, clair),
            )
            ovale(4.0, -1.6, 1.5, 1.4, "#94583F")
            ovale(-9.1, -5.4, 1.5, 1.5, peau)
        # Celui de l'arrière reçoit le courrier
        with repere(41.6, 69.0, 1.0):
            membre([(-5.0, -11.0), (-8.6, -6.0), (-3.6, -2.0)], (2.1, 1.8, 1.2), ombre)
            rameur(False, 1)
            membre(
                [(5.0, -11.0), (8.6, -7.0), (12.6, -11.4)],
                (2.3, 1.9, 1.3),
                degrade(4, 0, 13, 0, peau, clair),
            )

    def main_du_rameur():
        remplir(
            trace(
                (52.6, 57.0),
                (55.0, 60.8, 58.6, 60.0),
                (59.0, 58.8),
                (55.4, 57.6, 54.6, 55.6),
            ),
            "#AE6E50",
        )

    # 1.5 -- Frise et drapeau --------------------------------------------------

    def frise():
        """Nacre incrustée dans le bois noirci."""
        remplir(rect(-1, 92.9, 102, 8), "#1E1626")
        nacre = ("#FFFFFF", "#C2F2EE", "#FFD6EE", "#D6DCFF")
        c = 100 / 10
        for k in range(11):
            x = c * k
            for s in (-1, 1):
                for j in range(3):
                    remplir(
                        trace(
                            (x + 0.6 * s + 1.35 * j * s, 96.5),
                            (x + 1.4 * s + 1.35 * j * s, 94.0 + 0.5 * j),
                            (x + 1.7 * s + 1.35 * j * s, 96.5),
                            (x + 1.4 * s + 1.35 * j * s, 99.0 - 0.5 * j),
                        ),
                        nacre[(k + j) % 4],
                    )
            remplir(
                trace((x, 94.2), (x + 0.6, 96.5), (x, 98.8), (x - 0.6, 96.5)), "#E2465E"
            )
        ligne(-1, 92.9, 101, 92.9, "#E2465E", 0.6)

    def drapeau():
        """Bleu et vert séparés d'une diagonale d'or, cinq étoiles."""
        l, h = 25.2, 12.6
        with cadre_drapeau(l, h):
            remplir(trace((0, 0), (l, 0), (0, h)), "#0051BA")
            remplir(trace((l, 0), (l, h), (0, h)), "#215B33")
            ligne(-1, h + 0.5, l + 1, -0.5, "#FCD116", 0.9)
            for x, y in ((2.4, 2.3), (7.2, 2.3), (4.8, 4.5), (2.4, 6.7), (7.2, 6.7)):
                remplir(etoile(x, y, 1.15), "#FFFFFF")

    # 1.6 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        iles()
        lagon()
        ilot()
        equipage()
        pirogue()
        with repere(76.6, 86.0, 0.98):
            naufrage()
        coco_timbree(57.0, 50.8, 1.22)
        with repere(76.6, 86.0, 0.98):
            bras_tendu()
        main_du_rameur()
        etoile_de_mer(66.0, 89.6)
        assombrir_bords("#3E1E5E", 60)
        frise()
        drapeau()
    finally:
        painter.restore()
