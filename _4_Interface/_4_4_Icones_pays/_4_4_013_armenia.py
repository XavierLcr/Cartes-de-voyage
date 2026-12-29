################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.013 – Arménie                                                            #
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


def draw_armenia_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    Dans la grotte d'Areni, on a retrouvé le plus vieux pressoir à vin connu, où l'on foulait le raisin
    aux pieds il y a six mille ans, et une seule chaussure de cuir, vieille de cinq mille cinq cents
    ans. Voici enfin qui a emporté l'autre : un chiot gampr, le berger d'Arménie. Derrière, le monastère
    de Khor Virap et le mont Ararat ; frise d'arévakhatch, la roue d'éternité.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (30.0, 27.0)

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

    # 1.2 -- Ararat, un soir de vendanges --------------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 62),
            degrade(0, 0, 0, 56, "#3E72B2", "#9EB6D2", "#FFD2AE", "#FFEBC2"),
        )
        x, y = SOLEIL
        rayons(x, y, 24, 120, "#FFFBDE", 60)
        halo(x, y, 24, 22, "#FFE69E", 245)
        ovale(x, y, 5.0, 5.0, "#FFFBE2")
        alea = random.Random(301)
        for cx, cy, l, h in ((45.0, 12.0, 8.0, 2.8), (92.0, 33.0, 8.0, 2.4)):
            nuage(cx, cy, l, h, "#FFFFFF", "#FFE6CE", "#A2A2C6", alea, 24)

    def ararat():
        alea = random.Random(5137)
        montagne(
            (
                (34, 58),
                (45, 48),
                (54.6, 35.4),
                (62.6, 45),
                (68, 36),
                (79, 17.6),
                (92, 36),
                (106, 50),
                (112, 58),
            ),
            60,
            "#D2A28E",
            "#7E6E9E",
            alea,
            ("#FFFFFF", "#C2CCEA"),
            36.6,
            1.0,
        )
        remplir(
            rect(-1, 42, 102, 20),
            degrade(0, 42, 0, 60, rgba("#FFE2BE", 0), rgba("#FFE6C2", 210)),
        )

    def khor_virap():
        """Le monastère, sur sa butte au pied du volcan."""
        butte = trace(
            (-1, 53), (6, 49.6, 14, 50.0), (24, 50.6, 34, 57.0), (40, 60), (-1, 60)
        )
        remplir(butte, degrade(0, 50, 0, 60, "#D2925E", "#A8684E"))
        with repere(12.0, 50.6, 1.0):
            remplir(
                rect(-9.0, -3.0, 19.0, 3.8), degrade(-9, 0, 10, 0, "#B27A5E", "#E2AE82")
            )
            for px, py, l, h in ((-3.4, -7.4, 7.6, 7.6),):
                remplir(
                    rect(px, py, l, h), degrade(px, 0, px + l, 0, "#A86E56", "#E8B88C")
                )
                remplir(
                    trace((px - 0.5, py), (px + l / 2, py - 2.0), (px + l + 0.5, py)),
                    "#C27E5E",
                )
            remplir(
                rect(-1.6, -12.4, 4.0, 4.2),
                degrade(-1.6, 0, 2.4, 0, "#A86E56", "#F2C69A"),
            )
            for k in range(3):
                remplir(
                    trace(
                        (-1.1 + 1.2 * k, -9.0),
                        (-1.1 + 1.2 * k, -10.8),
                        (-0.75 + 1.2 * k, -11.4, -0.4 + 1.2 * k, -10.8),
                        (-0.4 + 1.2 * k, -9.0),
                    ),
                    "#5E3E46",
                )
            remplir(
                trace((-2.2, -12.2), (0.4, -17.4), (3.0, -12.2)),
                degrade(-2, 0, 3, 0, "#8E5A4E", "#D2926E"),
            )
            ligne(0.4, -17.2, 0.4, -19.6, "#8E5A4E", 0.34)
            ligne(-0.5, -18.8, 1.3, -18.8, "#8E5A4E", 0.34)
            for px in (-7.4, 7.6):
                remplir(rect(px - 1.0, -4.6, 2.0, 5.2), "#C28A66")
                remplir(
                    trace((px - 1.4, -4.4), (px, -6.8), (px + 1.4, -4.4)), "#8E5A4E"
                )

    def vignes():
        alea = random.Random(61)
        champ = trace(
            (-1, 58.0), (30, 56.0, 60, 57.4), (84, 58.4, 101, 56.6), (101, 95), (-1, 95)
        )
        remplir(champ, degrade(0, 57, 0, 94, "#E2B26E", "#C28A52", "#9E6242"))
        with decoupe(champ):
            for k in range(17):  # rangs fuyant vers l'horizon
                t = (k - 8) / 8
                x1, x2 = 52 + 34 * t, 52 + 130 * t
                points = [
                    (x1 + (x2 - x1) * q / 9, 58 + 20 * (q / 9) ** 1.5)
                    for q in range(10)
                ]
                for q, (px, py) in enumerate(points[:-1]):
                    if py < 73 and -2 < px < 102:
                        feuillu(
                            px,
                            py - 0.3,
                            1.1 + 0.32 * q,
                            0.6 + 0.2 * q,
                            "#5E7E3E",
                            "#A2A646",
                            "#F2C24E",
                            alea,
                            0.6,
                        )
        for _ in range(nombre(130)):
            r = alea.uniform(0.12, 0.44)
            ovale(
                alea.uniform(0, 100),
                alea.uniform(74, 93),
                r,
                0.6 * r,
                rgba(alea.choice(("#FFE2AE", "#7E4A3E", "#E2AE7E")), 190),
            )
        herbes(70, (-1, 80, 101, 94), 2.4, ("#A28A4E", "#D2B262", "#7E7E42"), alea, 0.1)

    # 1.3 -- Le fouleur de raisin ----------------------------------------------

    def membre(points, largeurs, couleur):
        """Bras ou jambe, articulation arrondie."""
        p = ruban(lisser(points, 8), largeurs)
        p.addEllipse(QPointF(*points[0]), largeurs[0], largeurs[0])
        p.setFillRule(Qt.FillRule.WindingFill)
        remplir(p, couleur)

    def cuve(devant):
        """Bassin d'argile plein de grappes ; le jus file dans la jarre."""
        x, y = 36.6, 77.0
        if not devant:
            ovale(x, y + 10.0, 25, 3.4, rgba("#5E2E2E", 120))
            ovale(x, y, 22.0, 5.0, "#C27A52")
            ovale(
                x, y + 0.5, 19.6, 4.0, degrade(0, y - 4, 0, y + 4, "#4E1642", "#8E2A66")
            )
            grappes(x, y, 0)
            return
        grappes(x, y, 1)
        bord = QPainterPath()
        bord.moveTo(x - 22.0, y)
        bord.cubicTo(x - 22.0, y + 6.4, x + 22.0, y + 6.4, x + 22.0, y)
        bord.cubicTo(x + 21.6, y + 6.0, x + 20.0, y + 9.6, x + 16.0, y + 11.2)
        bord.quadTo(x, y + 14.4, x - 16.0, y + 11.2)
        bord.cubicTo(x - 20.0, y + 9.6, x - 21.6, y + 6.0, x - 22.0, y)
        remplir(
            bord,
            degrade(x - 22, 0, x + 22, 0, "#9E5A3E", "#E2A26E", "#C27A52", "#8E4E3A"),
        )
        with decoupe(bord):
            for k in range(15):
                remplir(
                    trace(
                        (x - 22 + 3.0 * k, y + 9.6),
                        (x - 20.5 + 3.0 * k, y + 6.8),
                        (x - 19 + 3.0 * k, y + 9.6),
                    ),
                    rgba("#7E3E32", 170),
                )
        trait(
            trace(
                (x - 22.0, y),
                (x - 22.0, y + 6.4, x + 22.0, y + 6.4, x + 22.0, y),
                ferme=False,
            ),
            "#F2BE8E",
            1.1,
        )
        # Bec et filet de jus
        remplir(
            trace(
                (x - 20.6, y + 1.6),
                (x - 26.6, y + 1.0),
                (x - 26.8, y + 3.4),
                (x - 20.0, y + 5.6),
            ),
            degrade(0, y + 1, 0, y + 6, "#F2BE8E", "#9E5A3E"),
        )
        remplir(
            ruban(
                lisser(
                    [
                        (x - 22.0, y + 1.9),
                        (x - 26.4, y + 1.7),
                        (x - 28.0, y + 4.0),
                        (x - 28.2, y + 9.8),
                    ],
                    8,
                ),
                (0.8, 1.0, 1.0, 0.8),
            ),
            degrade(0, y, 0, y + 10, "#C23E8E", "#7E1E5E"),
        )

    def grappes(x, y, devant):
        """Grains noirs et violets, plus quelques feuilles."""
        alea = random.Random(40 + devant)
        grains = []
        for _ in range(80):
            a, d = alea.uniform(0, math.tau), math.sqrt(alea.random())
            px, py = x + 18.2 * d * math.cos(a), y + 0.2 + 3.4 * d * math.sin(a)
            if (py > y + 0.6) == bool(devant):
                grains.append(
                    (py, px, alea.choice(("#5E1E5E", "#7E2E7E", "#3E1646", "#9E3E8E")))
                )
        for py, px, c in sorted(grains):
            ovale(px, py - 0.7, 1.35, 1.3, c)
            ovale(px - 0.4, py - 1.2, 0.36, 0.3, rgba("#FFFFFF", 150))

    def fouleur():
        """Il danse, les yeux fermés, et n'a rien vu."""
        peau, ombre, clair = "#D2946A", "#9E5E4A", "#F2BE92"
        # Jambe levée et jambe d'appui, teintes jusqu'aux mollets
        membre([(-2.4, -15.0), (-3.6, -7.0), (-3.0, 1.0)], (3.0, 2.3, 1.6), ombre)
        membre([(-3.5, -5.6), (-3.0, 1.0)], (2.45, 1.9), "#7E2A62")
        membre(
            [(2.6, -15.6), (10.6, -14.4), (8.6, -5.6)],
            (3.2, 2.6, 1.7),
            degrade(2, 0, 12, 0, peau, clair),
        )
        membre([(9.9, -10.4), (8.6, -5.6)], (2.5, 1.95), "#8E2E6E")
        remplir(
            trace(
                (6.9, -6.4),
                (10.3, -6.4),
                (11.6, -4.6, 14.6, -4.4),
                (15.4, -3.0, 13.8, -2.6),
                (9.4, -2.2, 7.2, -2.8),
                (6.0, -3.6, 6.9, -6.4),
            ),
            "#8E2E6E",
        )
        for dx, dy, r in ((8.0, -1.4, 0.6), (11.4, -1.0, 0.5), (13.6, -1.8, 0.44)):
            ovale(dx, dy, r, 1.4 * r, "#8E2E6E")
        # Bras du fond
        membre([(-5.0, -30.0), (-12.0, -31.0), (-13.4, -39.4)], (2.3, 1.9, 1.3), ombre)
        for a in (-128, -100, -72, -44):
            t = math.radians(a)
            ligne(
                -13.6,
                -40.6,
                -13.6 + 3.6 * math.cos(t),
                -40.6 + 3.6 * math.sin(t),
                ombre,
                1.0,
            )
        ovale(-13.6, -40.2, 1.7, 1.8, ombre)
        # Tunique de peau
        tunique = trace(
            (-7.0, -30.6),
            (-4.0, -33.4, 0, -33.4),
            (4.6, -33.4, 7.2, -30.2),
            (7.0, -24.0, 8.4, -15.6),
            (6.4, -13.6),
            (5.0, -15.0),
            (3.0, -12.4),
            (0.8, -14.8),
            (-1.4, -12.2),
            (-3.4, -14.6),
            (-5.4, -12.8),
            (-7.8, -15.6),
            (-7.0, -24.0, -7.0, -30.6),
        )
        remplir(tunique, degrade(-8, 0, 8, 0, "#8E5636", "#D29A5E", "#F2C27E"))
        trait(
            trace((-3.6, -32.6), (0.4, -27.6), (4.2, -32.6), ferme=False),
            "#5E3426",
            0.6,
        )
        for k in range(3):
            ligne(
                -2.0 + 0.9 * k,
                -31.2 + 1.2 * k,
                2.8 - 0.9 * k,
                -31.2 + 1.2 * k,
                "#5E3426",
                0.4,
            )
        for px, py in ((-3.6, -20.0), (3.6, -18.6), (0.4, -26.0), (5.0, -24.4)):
            ovale(px, py, 1.1, 0.8, rgba("#7E2A62", 170))
        ligne(-6.9, -21.0, 7.4, -21.0, "#5E3426", 1.3)
        ligne(0.6, -21.0, 1.8, -17.0, "#5E3426", 0.7)
        # Tête
        remplir(ruban([(0, -31.6), (0.2, -36.0)], (2.2, 2.0)), ombre)
        remplir(
            trace(
                (-6.4, -42.0), (-7.6, -34.0, -3.4, -32.6), (-2.6, -37.0), (-3.0, -42.0)
            ),
            "#3E2420",
        )
        ovale(0.4, -39.8, 5.3, 5.8, degrade(-5, 0, 6, 0, ombre, peau, clair))
        remplir(
            trace(
                (-5.4, -38.4),
                (-6.8, -47.6, 0.6, -47.6),
                (7.2, -47.4, 6.0, -39.6),
                (4.6, -43.4, 0.4, -43.4),
                (-3.0, -43.0, -5.4, -38.4),
            ),
            "#4E2E26",
        )
        ovale(-0.6, -48.4, 2.4, 2.1, "#4E2E26")
        barbe = trace(
            (-4.6, -38.6),
            (-3.2, -36.4, 0.8, -37.0),
            (4.6, -36.6, 5.6, -39.0),
            (6.2, -31.4, 1.0, -30.4),
            (-4.8, -30.8, -4.6, -38.6),
        )
        remplir(barbe, "#4E2E26")
        for px in (-1.4, 3.0):
            courbe(px - 1.1, -40.0, px, -41.6, px + 1.1, -40.0, "#24140E", 0.6)
            courbe(px - 1.3, -42.3, px, -43.1, px + 1.3, -42.4, "#4E2E26", 0.8)
        remplir(trace((0.8, -39.8), (2.4, -37.4, 0.8, -37.4), (-0.4, -37.6)), ombre)
        bouche = trace(
            (-1.6, -36.0),
            (0.9, -35.0, 3.4, -36.0),
            (2.8, -32.6, 0.9, -32.6),
            (-1.0, -32.6, -1.6, -36.0),
        )
        remplir(bouche, "#7E1E2E")
        remplir(
            trace(
                (-1.4, -35.9),
                (0.9, -35.0, 3.2, -35.9),
                (2.8, -34.4, 0.9, -34.2),
                (-1.0, -34.4, -1.4, -35.9),
            ),
            "#FFFFFF",
        )
        for px in (-2.8, 4.4):
            ovale(px, -38.0, 1.2, 0.8, rgba("#FF6E5E", 120))
        # Bras proche et grappe brandie
        membre(
            [(5.4, -30.4), (11.4, -32.6), (11.6, -42.0)],
            (2.5, 2.0, 1.4),
            degrade(4, 0, 14, 0, peau, clair),
        )
        trait(
            trace((12.2, -43.6), (15.6, -45.0, 16.8, -41.0), ferme=False),
            "#7E9E46",
            0.7,
        )
        raisin(16.8, -40.4, 0.92)
        ovale(11.9, -43.4, 1.9, 1.9, clair)
        for k in range(3):
            ligne(
                12.2 + 0.2 * k,
                -44.6 + 1.0 * k,
                13.9 + 0.1 * k,
                -44.6 + 1.0 * k,
                clair,
                0.95,
            )
            ligne(
                12.4 + 0.2 * k,
                -44.1 + 1.0 * k,
                14.2 + 0.1 * k,
                -44.1 + 1.0 * k,
                peau,
                0.2,
            )

    def raisin(x, y, e):
        """Grappe d'areni noir, le cépage du pays."""
        with repere(x, y, e):
            ligne(0, 2.0, 0.2, -1.4, "#6E8E3E", 0.6)
            for j, n in enumerate((4, 5, 4, 3, 2, 1)):
                for i in range(n):
                    px, py = (i - (n - 1) / 2) * 1.75, 1.6 + 1.55 * j
                    ovale(
                        px,
                        py,
                        1.12,
                        1.12,
                        radial(
                            px - 0.3, py - 0.4, 1.7, "#B25EB2", "#6E2A7E", "#36143E"
                        ),
                    )

    def chaussure(x, y, e, angle, sens=1):
        """Cuir d'une seule pièce, lacé dessus."""
        with repere(x, y, e, angle, sens):
            semelle = trace(
                (-6.4, -1.0),
                (-6.8, -5.4, -4.6, -5.8),
                (-2.0, -6.0, -0.6, -4.4),
                (2.0, -4.6, 5.0, -3.4),
                (8.0, -2.4, 7.8, -0.4),
                (7.0, 0.8, 0, 0.7),
                (-6.0, 0.8, -6.4, -1.0),
            )
            trait(semelle, "#FFDCA2", 0.9)
            remplir(semelle, degrade(0, -6, 0, 1, "#C2623E", "#8E3A2A"))
            ovale(-3.6, -5.5, 2.3, 0.7, "#3E1E1E")
            for k in range(4):  # herbe de bourre
                ligne(-4.6 + 0.7 * k, -5.4, -5.4 + 1.1 * k, -7.6, "#D2C25E", 0.34)
            for k in range(4):
                px, py = 0.0 + 1.6 * k, -4.4 + 0.38 * k
                ligne(px - 0.5, py + 0.1, px + 0.6, py + 1.5, "#FFE6B2", 0.4)
                ligne(px + 0.6, py + 0.1, px - 0.5, py + 1.5, "#FFE6B2", 0.4)

    def chiot():
        """Gampr au galop, la chaussure dans la gueule."""
        creme, sable, ombre, blanc = "#F2D6A6", "#D2A26E", "#9E6E52", "#FFF6E2"
        ovale(1, 1.6, 15, 1.5, rgba("#5E2E2E", 110))
        # Pattes du fond, queue
        membre([(-7.0, -8.6), (-12.4, -5.0), (-15.0, -0.6)], (2.8, 1.7, 1.2), ombre)
        membre([(6.6, -8.0), (12.4, -5.6), (15.0, -1.4)], (2.2, 1.5, 1.1), ombre)
        remplir(
            ruban(
                lisser(
                    [(-9.4, -12.6), (-14.4, -17.4), (-12.4, -22.4), (-8.6, -20.6)], 8
                ),
                (1.9, 2.1, 1.9, 0.9),
            ),
            degrade(-15, 0, -8, 0, sable, creme),
        )
        # Corps
        corps = trace(
            *lisser(
                [
                    (-11.4, -10.0),
                    (-9.6, -15.2),
                    (-2.0, -16.4),
                    (5.4, -17.4),
                    (10.0, -14.0),
                    (9.4, -8.0),
                    (4.4, -5.2),
                    (-3.0, -6.4),
                    (-8.4, -5.4),
                    (-11.4, -10.0),
                ],
                8,
            )
        )
        remplir(corps, degrade(0, -17, 0, -5, creme, creme, sable))
        # Pattes proches
        membre(
            [(-7.6, -9.4), (-9.4, -4.0), (-13.4, 0.4)],
            (3.3, 2.0, 1.3),
            degrade(-14, 0, -5, 0, blanc, creme),
        )
        membre(
            [(6.0, -8.8), (10.4, -3.6), (15.6, -4.6)],
            (2.8, 1.8, 1.3),
            degrade(5, 0, 16, 0, creme, blanc),
        )
        for px, py in ((-13.8, 0.6), (16.2, -4.6)):
            ovale(px, py, 1.8, 1.2, blanc)
        # Tête
        membre(
            [(5.0, -12.4), (12.0, -18.6)],
            (4.9, 4.4),
            degrade(2, 0, 14, 0, creme, creme, sable),
        )
        ovale(13.0, -20.4, 6.0, 5.6, radial(14.0, -22.6, 9.4, blanc, creme, sable))
        remplir(
            trace((8.6, -24.6), (4.4, -25.4, 4.0, -20.0), (6.4, -17.6, 9.2, -20.6)),
            ombre,
        )
        remplir(
            trace(
                (14.8, -25.6), (18.4, -27.6, 18.6, -23.4), (17.4, -22.4, 15.8, -23.4)
            ),
            ombre,
        )
        remplir(
            trace(
                (13.6, -17.0), (15.0, -13.4, 18.8, -14.4), (19.6, -15.6, 19.0, -17.4)
            ),
            sable,
        )
        chaussure(21.4, -11.0, 1.1, 22)
        remplir(
            trace(
                (13.4, -20.4),
                (18.0, -22.0, 21.0, -19.6),
                (21.8, -17.4, 19.0, -16.6),
                (15.0, -15.4, 12.8, -17.0),
            ),
            blanc,
        )
        ovale(20.4, -19.8, 1.4, 1.1, "#2A1A1E")
        ovale(14.6, -21.6, 1.7, 1.85, "#FFFFFF")
        ovale(14.2, -21.4, 1.05, 1.3, "#2A1A1E")
        ovale(13.9, -22.0, 0.4, 0.42, "#FFFFFF")
        courbe(12.8, -24.0, 14.4, -25.0, 16.0, -24.0, ombre, 0.6)
        trait(
            trace((14.0, -16.4), (17.0, -15.2, 20.4, -16.6), ferme=False),
            "#6E3E32",
            0.5,
        )
        for k in range(3):  # poussière
            ovale(
                -15.0 - 2.0 * k,
                -9.0 + 2.6 * k,
                0.9 + 0.2 * k,
                0.7 + 0.2 * k,
                rgba("#FFE6C2", 210),
            )

    # 1.4 -- Jarre et treille --------------------------------------------------

    def jarre(x, y, e):
        """Karas enterré jusqu'aux épaules, où fermente le vin."""
        with repere(x, y, e):
            ovale(0, -6.2, 13.0, 3.6, degrade(0, -9.6, 0, -2.6, "#A2683E", "#7E4A36"))
            with decoupe(
                trace((-12, -20), (12, -20), (12, -6.0), (0, -2.6, -12, -6.0))
            ):
                panse_de_jarre()
            for k in range(9):
                ovale(
                    -9.6 + 2.4 * k,
                    -4.2 - 0.022 * (9.6 - 2.4 * k) ** 2,
                    1.5,
                    0.8,
                    ("#C28A5E", "#9E6242", "#B2744E")[k % 3],
                )

    def panse_de_jarre():
        """Flancs peints d'une frise de dents."""
        panse = trace(
            (-4.4, -15.6),
            (-10.6, -11.0, -8.0, -3.0),
            (-7.0, 0.8, 0, 0.8),
            (7.0, 0.8, 8.0, -3.0),
            (10.6, -11.0, 4.4, -15.6),
        )
        remplir(panse, degrade(-9, 0, 9, 0, "#8E4A36", "#D2885A", "#F2B27E", "#A85E42"))
        with decoupe(panse):
            for k in range(11):
                remplir(
                    trace((-10 + 2 * k, -8.0), (-9 + 2 * k, -10.4), (-8 + 2 * k, -8.0)),
                    "#6E2E2E",
                )
            for py in (-11.4, -7.0):
                ligne(-11, py, 11, py, "#6E2E2E", 0.5)
        ovale(0, -15.8, 5.4, 1.6, "#E2A26E")
        ovale(0, -15.7, 4.2, 1.1, "#6E1E52")

    def treille():
        branche(
            [(101, 2.4), (90, 5.0), (78, 2.6), (68, 4.4)],
            (1.1, 0.9, 0.7, 0.3),
            "#5E3A2E",
            "#8E5E42",
            "#C2926A",
            3,
        )
        for x, y, e in ((94.6, 6.6, 1.16), (83.4, 6.0, 1.05)):
            raisin(x, y, e)
        for x, y, r, a, c in (
            (99.4, 6.0, 4.0, 70, "#A2B24E"),
            (89.0, 6.4, 3.8, 100, "#E2A23E"),
            (78.4, 5.6, 3.8, 80, "#8EAE4E"),
            (72.0, 4.2, 3.2, 110, "#F2BE4E"),
            (90.0, 0.6, 3.4, 60, "#7E9E46"),
            (99.0, 0.4, 3.0, 40, "#E28A3E"),
        ):
            feuille_de_vigne(x, y, r, a, c)

    def feuille_de_vigne(x, y, r, angle, couleur):
        """Cinq lobes dentés."""
        with repere(x, y, 1, angle):
            pts = []
            for k in range(21):
                a = -2.5 + 5.0 * k / 20
                q = r * (
                    0.72 + 0.3 * abs(math.cos(2.5 * a)) + (0.08 if k % 2 else -0.04)
                )
                pts.append((q * math.cos(a), q * math.sin(a)))
            remplir(
                trace((0.0, 0), *pts),
                radial(
                    0,
                    0,
                    1.2 * r,
                    mix(couleur, "#FFFFFF", 0.3),
                    couleur,
                    mix(couleur, "#4E5E2E", 0.4),
                ),
            )
            for a in (-1.25, -0.62, 0, 0.62, 1.25):
                ligne(
                    0,
                    0,
                    0.8 * r * math.cos(a),
                    0.8 * r * math.sin(a),
                    rgba(mix(couleur, "#FFFFFF", 0.6), 200),
                    0.24,
                )

    # 1.5 -- Frise et drapeau --------------------------------------------------

    def frise():
        """Arévakhatch : la roue d'éternité, sculptée dans le tuf rose."""
        remplir(rect(-1, 92.9, 102, 8), degrade(0, 93, 0, 100, "#C27E66", "#8E4E4A"))
        c = 100 / 9
        for k in range(10):
            x = c * k
            ovale(x, 96.5, 3.3, 3.3, "#6E3238")
            for q in range(8):
                with repere(x, 96.5, 1, 45 * q):
                    remplir(
                        trace((0, 0), (0.9, -1.9, 3.0, -0.5), (2.2, 0.5, 0, 0)),
                        "#FFDCB2",
                    )
            ovale(x, 96.5, 0.5, 0.5, "#6E3238")
            m = x + c / 2
            for s in (-1, 1):
                for t in (-1, 1):
                    plume(m, 96.5, 90 * s + 34 * t, 2.8, 0.6, "#FFDCB2")
                remplir(etoile(m, 96.5 + 2.9 * s, 0.6, 0.5, 4), "#F2B23E")
            ovale(m, 96.5, 0.7, 0.7, "#F2B23E")
        ligne(-1, 92.9, 101, 92.9, "#FFE6C2", 0.5)

    def drapeau():
        l, h = 25.2, 12.6
        with cadre_drapeau(l, h):
            for k, c in enumerate(("#D90012", "#0033A0", "#F2A800")):
                painter.fillRect(QRectF(0, k * h / 3, l, h / 3 + 0.02), QColor(c))

    # 1.6 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        ararat()
        khor_virap()
        vignes()
        cuve(False)
        with repere(36.6, 77.6, 1.0):
            fouleur()
        jarre(8.6, 96.6, 0.8)
        cuve(True)
        chaussure(44.0, 91.4, 0.95, 0)
        with repere(70.6, 89.8, 0.89):
            chiot()
        treille()
        assombrir_bords("#4E2642", 60)
        frise()
        drapeau()
    finally:
        painter.restore()
