################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.103 – Honduras                                                           #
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


def draw_honduras_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    La lluvia de peces de Yoro : après l'orage, les rues se couvrent de petits poissons
    argentés que la légende dit tombés du ciel, et que les enfants récoltent dans des
    paniers et des parapluies retournés. Deux aras rouges, une stèle maya de Copán et
    l'orchidée frangée assistent au prodige ; la frise reprend la grecque à degrés.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (62.0, 11.0)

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

    def fronde(x, y, angle, l, couleur, reflet, courbure=0.12, ampleur=0.34, n=13):
        """Feuille plumeuse : fougère, flamboyant, palme."""
        with repere(x, y, 1, angle):
            axe = trace((0, 0), (l * 0.5, -l * courbure, l, l * courbure), ferme=False)
            n = n if detail else max(5, n // 2)
            pennes = QPainterPath()
            for i in range(1, n + 1):
                p = axe.pointAtPercent(i / (n + 0.6))
                w = l * ampleur * math.sin(math.pi * (0.16 + 0.76 * i / n))
                e = l * 0.32 / n
                for s in (-1, 1):
                    bx, by = p.x() + w * 0.5, p.y() + s * w
                    mx, my = p.x() + w * 0.2, p.y() + s * w * 0.55
                    pennes.moveTo(p)
                    pennes.quadTo(mx - e, my, bx, by)
                    pennes.quadTo(mx + e * 2, my, p.x() + e, p.y())
            remplir(pennes, couleur)
            trait(axe, reflet, 0.012 * l + 0.04)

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

    def oeil(x, y, r, iris, cerne="#14101A"):
        ovale(x, y, r * 1.25, r * 1.2, cerne)
        ovale(x, y, r, r, iris)
        ovale(x, y, r * 0.55, r * 0.58, "#0B0810")
        ovale(x - r * 0.35, y - r * 0.38, r * 0.27, r * 0.27, "#FFFFFF")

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

    # 1.2 -- Ciel d'orage ------------------------------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 74),
            degrade(0, 0, 0, 60, "#3A2E8E", "#6E62C8", "#A8B2EE", "#FFE8C2"),
        )
        halo(*SOLEIL, 42, 34, "#FFF2B2", 250)
        rayons(*SOLEIL, 30, 120, "#FFF9DA", 78)
        ovale(*SOLEIL, 5.0, 5.0, "#FFFFF0")
        for k, c in enumerate(
            ("#F2404E", "#FF9E3E", "#FFE24E", "#5ED27E", "#3EA8F2", "#8E5EE2")
        ):  # arc-en-ciel
            r = 42 - 1.2 * k
            arc = QPainterPath()
            arc.addEllipse(QPointF(45, 63), r, 0.98 * r)
            trait(arc, rgba(c, 150), 1.3)

    def orage():
        alea = random.Random(5)
        for x, y, l, h in (
            (32, 7, 13, 5.0),
            (90, 9, 14, 6.4),
            (6, 25, 12, 4.4),
            (98, 23, 10, 3.6),
        ):
            nuage(x, y, l, h, "#D2BEF2", "#9E8EDA", "#4E428E", alea, 32)
        for _ in range(nombre(90)):
            x, y = alea.uniform(-1, 101), alea.uniform(8, 72)
            ligne(x, y, x - 0.7, y + alea.uniform(2, 4.4), rgba("#F2F6FF", 120), 0.16)

    def poisson(x, y, e, angle, sens=1):
        """Petit poisson d'argent."""
        with repere(x, y, e, angle, sens):
            remplir(
                trace((3.6, 0), (6.2, -2.3), (5.6, 0), (6.2, 2.3)),
                degrade(3, 0, 6, 0, "#8EA2D2", "#5E6EB2"),
            )
            remplir(trace((-0.8, -1.6), (0.8, -3.2), (2.2, -1.3)), "#7E8EC8")
            corps = trace(
                (-4.6, 0.2),
                (-2.4, -2.5, 1.0, -2.0),
                (3.0, -1.4, 4.2, 0),
                (2.6, 1.8, 0, 2.0),
                (-3.0, 2.2, -4.6, 0.2),
            )
            remplir(corps, degrade(0, -2.2, 0, 2.0, "#5E72BE", "#C8DCF6", "#FFFFFF"))
            courbe(-1.8, 0.0, 1.0, -0.5, 3.8, 0, "#FFB2A2", 0.44)
            courbe(-2.0, -1.4, -1.2, 0, -2.0, 1.4, rgba("#4E5EA2", 200), 0.28)
            ovale(-3.0, -0.3, 0.62, 0.62, "#FFFFFF")
            ovale(-3.1, -0.3, 0.34, 0.34, "#141230")

    def pluie_de_poissons():
        alea = random.Random(12)
        for x, y, e in (
            (30, 17, 0.62),
            (40, 22, 0.8),
            (50, 13, 0.6),
            (71, 17, 0.72),
            (56, 26, 0.94),
            (28, 29, 0.86),
            (67, 32, 0.9),
            (76, 25, 0.6),
            (21, 38, 0.8),
            (36, 36, 0.7),
            (60, 41, 0.76),
            (9, 33, 0.7),
            (64.4, 48, 0.8),
            (47, 32, 0.66),
            (31, 49, 0.9),
            (63, 54, 0.8),
            (22, 23, 0.6),
            (83, 19, 0.66),
            (4, 42, 0.62),
            (56, 60, 0.74),
        ):
            for d in (-1.0, 0.2, 1.3):
                ligne(
                    x + d * e,
                    y - 3.4 * e,
                    x + (d + 0.6) * e,
                    y - alea.uniform(7, 11) * e,
                    rgba("#FFFFFF", 130),
                    0.24,
                )
            poisson(x, y, e, alea.uniform(-125, -40), alea.choice((-1, 1)))

    # 1.3 -- Village de Yoro ---------------------------------------------------

    def collines():
        alea = random.Random(504)
        montagne(
            (
                (-4, 58),
                (6, 47),
                (13, 50),
                (22, 43),
                (31, 50),
                (42, 46),
                (54, 51),
                (66, 44),
                (77, 49),
                (88, 42),
                (104, 52),
            ),
            64,
            "#8EA2DA",
            "#5E6EB2",
            alea,
        )
        sol = trace((-2, 98), (-2, 57), (18, 52, 40, 58), (68, 53, 102, 56), (102, 98))
        remplir(sol, degrade(0, 53, 0, 80, "#8ECE72", "#4E9E5A", "#3E7E52"))
        for k in range(20):  # pins
            x = -1 + 5.4 * k
            if 34 < x < 57:
                continue
            y, h = 60.4 + 1.6 * math.sin(2.3 * k), alea.uniform(7, 10)
            ligne(x, y, x, y - 0.4 * h, "#5E3E3A", 0.6)
            for j in range(4):
                l = 2.9 - 0.6 * j
                yy = y - 0.2 * h - 0.2 * h * j
                remplir(
                    trace((x - l, yy), (x, yy - 0.34 * h), (x + l, yy), (x, yy + 0.6)),
                    degrade(x - l, 0, x + l, 0, "#1E5E4E", "#3E9E62", "#8ED272"),
                )

    def eglise(x, y, e):
        ombre = "#B8AEDA"
        with repere(x, y, e):
            for s in (-1, 1):  # tours
                px = 8.0 * s
                remplir(
                    rect(px - 3.2, -21, 6.4, 21.4),
                    degrade(px - 3.2, 0, px + 3.2, 0, "#FFFFFF", "#FFF6E6", ombre),
                )
                for yy in (-21.4, -12.6):
                    remplir(rect(px - 3.7, yy, 7.4, 0.9), "#F2B24E")
                remplir(
                    trace(
                        (px - 1.4, -13.6),
                        (px - 1.4, -18),
                        (px - 1.4, -19.8, px, -19.8),
                        (px + 1.4, -19.8, px + 1.4, -18),
                        (px + 1.4, -13.6),
                    ),
                    "#4E3E7E",
                )
                remplir(
                    trace(
                        (px - 0.9, -15.0),
                        (px - 0.6, -17.6, px, -17.8),
                        (px + 0.6, -17.6, px + 0.9, -15.0),
                    ),
                    "#FFC94E",
                )
                remplir(
                    trace(
                        (px - 3.0, -21.3),
                        (px - 3.0, -25.8, px, -26.0),
                        (px + 3.0, -25.8, px + 3.0, -21.3),
                    ),
                    degrade(px - 3, 0, px + 3, 0, "#FF8E6E", "#D2503E", "#8E2E4E"),
                )
                ligne(px, -26, px, -29, "#5E4A6E", 0.36)
                ligne(px - 0.8, -28, px + 0.8, -28, "#5E4A6E", 0.36)
                remplir(
                    trace(
                        (px - 1.1, -5),
                        (px - 1.1, -9),
                        (px, -10.4, px + 1.1, -9),
                        (px + 1.1, -5),
                    ),
                    "#7E9ED8",
                )
            facade = trace(
                (-5, 0.4),
                (-5, -14.6),
                (-4.4, -17.6, -2.4, -17.8),
                (-1.6, -21.4, 0, -21.6),
                (1.6, -21.4, 2.4, -17.8),
                (4.4, -17.6, 5, -14.6),
                (5, 0.4),
            )
            remplir(facade, degrade(-5, 0, 5, 0, "#FFFFFF", "#FFF4DE", "#D8CCE6"))
            trait(
                trace(
                    (-5, -14.6),
                    (-4.4, -17.6, -2.4, -17.8),
                    (-1.6, -21.4, 0, -21.6),
                    (1.6, -21.4, 2.4, -17.8),
                    (4.4, -17.6, 5, -14.6),
                    ferme=False,
                ),
                "#F2B24E",
                0.8,
            )
            remplir(rect(-5.2, -10.8, 10.4, 0.8), "#F2B24E")
            ovale(0, -14.4, 1.7, 1.7, "#F2B24E")
            ovale(0, -14.4, 1.2, 1.2, "#5E8ED8")
            remplir(
                trace(
                    (-2.4, 0.4),
                    (-2.4, -5.6),
                    (-2.4, -8.6, 0, -8.6),
                    (2.4, -8.6, 2.4, -5.6),
                    (2.4, 0.4),
                ),
                "#F2B24E",
            )
            remplir(
                trace(
                    (-1.8, 0.4),
                    (-1.8, -5.6),
                    (-1.8, -7.9, 0, -7.9),
                    (1.8, -7.9, 1.8, -5.6),
                    (1.8, 0.4),
                ),
                "#7E3E3E",
            )
            ligne(0, 0.4, 0, -7.8, "#4E2436", 0.24)
            for px in (-3.8, 3.8):
                remplir(rect(px - 0.35, -9.8, 0.7, 10), "#FFFFFF")
            ligne(0, -21.6, 0, -25.2, "#5E4A6E", 0.4)
            ligne(-1.0, -24.0, 1.0, -24.0, "#5E4A6E", 0.4)

    def maison(x, y, e, c, porte):
        """Maison d'adobe au toit de tuiles rondes."""
        with repere(x, y, e):
            remplir(
                rect(-6, -7.8, 12, 8.2),
                degrade(
                    -6, 0, 6, 0, mix(c, "#FFFFFF", 0.4), c, mix(c, "#3E2E7E", 0.28)
                ),
            )
            remplir(rect(-6, -1.0, 12, 1.4), mix(c, "#5E2E5E", 0.4))
            remplir(rect(-1.4, -5.8, 2.8, 6.2), porte)
            ligne(0, -5.8, 0, 0.4, mix(porte, "#1E1230", 0.5), 0.2)
            for px in (-3.8, 3.8):
                remplir(rect(px - 1.1, -5.6, 2.2, 2.8), "#FFFFFF")
                remplir(rect(px - 0.8, -5.3, 1.6, 2.2), "#4E5EA2")
                for k in range(3):
                    ligne(
                        px - 0.5 + 0.5 * k,
                        -5.3,
                        px - 0.5 + 0.5 * k,
                        -3.1,
                        "#FFFFFF",
                        0.14,
                    )
            toit = trace((-7.4, -7.0), (-5.4, -11.8), (5.4, -11.8), (7.4, -7.0))
            remplir(toit, degrade(-7, 0, 7, 0, "#FF9E6E", "#D8603E", "#9E3E4A"))
            for k in range(12):
                t = -1 + (k + 0.5) / 6
                ligne(5.3 * t, -11.7, 7.2 * t, -7.3, rgba("#7E2A36", 150), 0.24)
                ovale(6.9 * t, -7.0, 0.62, 0.5, "#E87E52")
            ligne(-5.4, -11.8, 5.4, -11.8, "#FFC29E", 0.6)

    def rue():
        alea = random.Random(18)
        voie = trace(
            (-2, 98), (-2, 80), (26, 70, 38, 64), (54, 64), (68, 70, 102, 80), (102, 98)
        )
        remplir(voie, degrade(0, 64, 0, 95, "#E2CCD2", "#AE98B8", "#7E6C9A"))
        with decoupe(voie):
            y = 64.6
            while y < 96:
                r = 0.5 + 0.055 * (y - 64)
                x = -2 + alea.uniform(0, 2 * r)
                while x < 102:
                    ovale(
                        x,
                        y,
                        0.98 * r,
                        0.44 * r,
                        rgba(
                            alea.choice(("#D2C2D2", "#C2AEC2", "#9A88AE", "#E8D8DE")),
                            225,
                        ),
                    )
                    x += 2.2 * r
                y += 0.98 * r
            for x, y, l in (
                (58, 75, 9),
                (30, 77.4, 7),
                (64, 89.6, 10),
                (24, 92.6, 6),
            ):  # flaques
                remplir(
                    trace(
                        (x - l, y),
                        (x - 0.7 * l, y - 1.9, x - 0.1 * l, y - 1.4),
                        (x + 0.5 * l, y - 2.3, x + l, y - 0.1),
                        (x + 0.6 * l, y + 1.8, x, y + 1.4),
                        (x - 0.7 * l, y + 1.7, x - l, y),
                    ),
                    degrade(0, y - 2, 0, y + 2, "#FFE8C2", "#9EC2F2", "#6E86D8"),
                )
                courbe(
                    x - 0.5 * l,
                    y + 0.4,
                    x,
                    y + 0.9,
                    x + 0.4 * l,
                    y + 0.3,
                    "#FFFFFF",
                    0.24,
                )

    def au_sol():
        for x, y, e, a, s in (
            (55, 74.4, 0.62, -14, 1),
            (62.4, 75.0, 0.58, 10, -1),
            (45, 72, 0.44, 6, 1),
            (38.6, 70, 0.36, -8, -1),
            (28.4, 76.8, 0.62, 12, 1),
            (68, 80, 0.66, -10, -1),
            (60.0, 89.4, 0.92, -16, 1),
            (69.4, 90.6, 0.84, 8, -1),
            (23.6, 91.6, 0.84, 10, 1),
            (47, 78, 0.6, -20, 1),
            (75, 86, 0.8, 16, 1),
        ):
            halo(x, y + 1.6 * e, 5 * e, 0.8 * e, "#3E2E62", 170)
            poisson(x, y, e, a, s)
            for d in (-1, 1):  # éclaboussures
                courbe(
                    x + 3.0 * d * e,
                    y - 1.6 * e,
                    x + 4.6 * d * e,
                    y - 4.2 * e,
                    x + 6.0 * d * e,
                    y - 2.6 * e,
                    rgba("#FFFFFF", 200),
                    0.24,
                )

    # 1.4 -- Enfants -----------------------------------------------------------

    def enfant(x, y, e, sens, haut, bas, mains, jupe=False):
        peau, noir = "#C08258", "#241624"
        with repere(x, y, e, 0, sens):
            halo(0, 0.3, 5.6, 0.9, "#2E2252", 190)
            for s in (-1, 1):
                remplir(
                    ruban(
                        lisser([(1.4 * s, -8.6), (1.8 * s, -4.4), (1.8 * s, -0.4)], 5),
                        (1.1, 0.95, 0.75),
                    ),
                    peau,
                )
                remplir(
                    trace(
                        (0.8 * s, 0.4), (0.9 * s, -0.9), (2.6 * s, -0.9, 3.3 * s, 0.4)
                    ),
                    "#7E3E3E",
                )
            for (hx, hy), s in zip(mains, (-1, 1)):
                remplir(
                    ruban(
                        lisser(
                            [
                                (2.4 * s, -15.6),
                                ((3.4 * s + hx) / 2 + 1.0 * s, (hy - 15.6) / 2),
                                (hx, hy),
                            ],
                            7,
                        ),
                        (0.95, 0.85, 0.65),
                    ),
                    mix(peau, noir, 0.06 if s > 0 else 0.0),
                )
                ovale(hx, hy, 0.86, 0.86, peau)
            remplir(
                trace(
                    (-2.7, -16.4),
                    (0, -17.4, 2.7, -16.4),
                    (3.3, -13, 2.9, -8.8),
                    (-2.9, -8.8),
                    (-3.3, -13, -2.7, -16.4),
                ),
                degrade(
                    -3,
                    0,
                    3,
                    0,
                    mix(haut, "#FFFFFF", 0.35),
                    haut,
                    mix(haut, "#2E1E5E", 0.3),
                ),
            )
            for s in (-1, 1):
                remplir(
                    trace(
                        (2.0 * s, -16.8),
                        (4.4 * s, -17.0, 4.6 * s, -14.8),
                        (2.8 * s, -13.8),
                    ),
                    haut,
                )
            if jupe:
                remplir(
                    trace((-2.9, -10), (-5.4, -5.2), (0, -4.2, 5.4, -5.2), (2.9, -10)),
                    degrade(-5, 0, 5, 0, mix(bas, "#FFFFFF", 0.3), bas),
                )
                courbe(-5.0, -6.0, 0, -5.0, 5.0, -6.0, "#FFFFFF", 0.4)
            else:
                remplir(
                    trace(
                        (-2.9, -9.6),
                        (-3.2, -4.6),
                        (-0.4, -4.6),
                        (0, -7.4),
                        (0.4, -4.6),
                        (3.2, -4.6),
                        (2.9, -9.6),
                    ),
                    bas,
                )
            remplir(rect(-0.7, -18.2, 1.4, 1.8), mix(peau, noir, 0.2))
            if jupe:
                for s in (-1, 1):
                    remplir(
                        trace(
                            (2.2 * s, -21),
                            (5.0 * s, -20.6, 4.6 * s, -16.4),
                            (3.0 * s, -17.6, 2.4 * s, -19.4),
                        ),
                        noir,
                    )
                    ovale(3.2 * s, -20.2, 0.6, 0.6, "#FF5E8E")
            ovale(0, -20.6, 2.9, 3.0, peau)
            remplir(
                trace(
                    (-3.0, -20.2),
                    (-3.6, -24.6, 0, -24.6),
                    (3.6, -24.6, 3.0, -20.2),
                    (2.2, -22.4, 0.4, -22.6),
                    (-1.8, -22.6, -3.0, -20.2),
                ),
                noir,
            )
            for s in (-1, 1):
                ovale(1.1 * s, -20.8, 0.4, 0.5, noir)
                ovale(1.0 * s, -21.0, 0.14, 0.14, "#FFFFFF")
                ovale(1.9 * s, -19.7, 0.5, 0.34, rgba("#F2604E", 150))
            remplir(
                trace((-1.1, -19.4), (0, -19.0, 1.1, -19.4), (0, -17.7, -1.1, -19.4)),
                "#FFFFFF",
            )

    def parapluie(x, y, e):
        """Parapluie retourné, plein de poissons."""
        with repere(x, y, e):
            for px, py, a, s in (
                (-4.4, -6.2, -70, 1),
                (-1.4, -7.0, -110, 1),
                (3.2, -6.6, -60, -1),
                (5.4, -5.4, -120, 1),
            ):
                poisson(px, py, 0.72, a, s)
            ligne(0.8, 0, 0.8, -9.4, "#7E4A3E", 0.5)
            courbe(0.8, -9.4, 0.9, -11.4, 2.6, -10.4, "#7E4A3E", 0.6)
            c = ("#E2304E", "#FFC23E", "#1E9EB8", "#FFFFFF", "#8E4EC2", "#FF7E3E")
            for k in range(6):
                x1, x2 = -9.4 + 3.14 * k, -6.26 + 3.14 * k
                remplir(
                    trace(
                        (x1, -5.0),
                        ((x1 + x2) / 2, -3.9, x2, -5.0),
                        (0.84 * x2, -1.0, 0, 0.6),
                        (0.84 * x1, -1.0, x1, -5.0),
                    ),
                    c[k],
                )
                ligne(x2, -5.0, x2, -5.8, "#5E4A6E", 0.26)
            ligne(0, 0.4, 0, 1.8, "#5E4A6E", 0.5)

    def panier(x, y, e):
        with repere(x, y, e):
            for px, py, a, s in (
                (-3.4, -5.2, -66, 1),
                (0.4, -6.4, -100, 1),
                (3.6, -5.0, -124, 1),
                (1.8, -5.6, -70, -1),
            ):
                poisson(px, py, 0.7, a, s)
            remplir(
                trace(
                    (-6.4, -4.0), (0, -2.8, 6.4, -4.0), (4.6, 0.6), (0, 1.4, -4.6, 0.6)
                ),
                degrade(-6, 0, 6, 0, "#FFD28E", "#C2824A", "#8E5236"),
            )
            for j in range(3):
                for k in range(9):
                    px = -5.2 + 1.3 * k - 0.12 * j * (k - 4)
                    courbe(
                        px - 0.5,
                        -2.6 + 1.3 * j,
                        px,
                        -2.1 + 1.3 * j,
                        px + 0.5,
                        -2.6 + 1.3 * j,
                        rgba("#7E4632", 190),
                        0.24,
                    )
            courbe(-6.5, -4.0, 0, -2.6, 6.5, -4.0, "#FFE2A8", 0.7)

    # 1.5 -- Stèle de Copán ----------------------------------------------------

    def stele(x, y, e):
        """Souverain maya sculpté en haut relief."""
        clair, moyen, sombre, creux = "#F2DCC8", "#C2A8A2", "#8A6E7E", "#5A4460"

        def bloc(contour, a=clair, b=moyen, c=sombre):
            remplir(contour, degrade(-6, 0, 7, 0, a, b, c))
            trait(contour, rgba(creux, 190), 0.3)

        with repere(x, y, e):
            halo(0, 0.6, 12, 1.6, "#2A1E46", 200)
            bloc(trace((-9.6, 1.0), (-9.0, -2.6), (9.0, -2.6), (9.6, 1.0)))
            bloc(
                trace(
                    (-7.0, -2.6),
                    (-7.8, -22, -7.0, -41.0),
                    (-3, -44.2, 3, -44.2),
                    (7, -41.6),
                    (7.8, -22, 7.0, -2.6),
                ),
                "#C8AEA6",
                "#9E8490",
                "#6E5670",
            )
            for s in (-1, 1):  # panaches et volutes des côtés
                for k in range(6):
                    py = -39.4 + 5.8 * k
                    courbe(
                        4.4 * s,
                        py + 2.8,
                        7.2 * s,
                        py + 2.4,
                        6.6 * s,
                        py - 0.4,
                        moyen,
                        1.3,
                    )
                    courbe(
                        6.6 * s,
                        py - 0.4,
                        5.2 * s,
                        py - 1.4,
                        4.9 * s,
                        py + 0.6,
                        clair,
                        0.5,
                    )
            # Coiffe au masque de jaguar
            bloc(
                trace(
                    (-4.8, -33),
                    (-5.2, -40.6),
                    (-2.6, -42.8),
                    (2.6, -42.8),
                    (5.2, -40.6),
                    (4.8, -33),
                )
            )
            for s in (-1, 1):
                remplir(rect(1.9 * s - 1.05, -39.8, 2.1, 1.9), creux)
                ovale(1.9 * s, -38.8, 0.6, 0.6, "#4EBE9E")
                remplir(
                    trace((1.0 * s, -34.6), (1.5 * s, -36.0), (2.0 * s, -34.6)),
                    "#FFF6E6",
                )
            bloc(trace((-0.9, -39.4), (-1.5, -36.6), (1.5, -36.6), (0.9, -39.4)))
            ligne(-3.2, -35.9, 3.2, -35.9, creux, 0.5)
            for k in range(5):
                remplir(
                    rect(-4.6 + 1.9 * k, -33.4, 1.6, 1.4), ("#4EBE9E", "#D86E5E")[k % 2]
                )
            # Visage et boucles d'oreilles
            bloc(
                trace(
                    (-3.5, -32),
                    (-4.0, -26.6, -2.6, -24.2),
                    (0, -22.0, 2.6, -24.2),
                    (4.0, -26.6, 3.5, -32),
                ),
                "#FFEAD8",
                "#DCC0B2",
                "#A2848E",
            )
            for s in (-1, 1):
                ovale(5.0 * s, -27.4, 1.4, 1.5, clair)
                ovale(5.0 * s, -27.4, 0.66, 0.7, "#4EBE9E")
                remplir(
                    trace(
                        (0.7 * s, -28.8),
                        (1.7 * s, -29.9, 2.8 * s, -28.9),
                        (1.7 * s, -28.1, 0.7 * s, -28.8),
                    ),
                    "#FFF9EE",
                )
                ovale(1.7 * s, -28.9, 0.44, 0.5, creux)
                courbe(0.6 * s, -30.3, 1.8 * s, -31.0, 3.0 * s, -30.0, creux, 0.44)
            remplir(
                trace((-0.4, -30), (-1.0, -26.6), (1.0, -26.6), (0.4, -30)), "#C2A29E"
            )
            remplir(
                trace((-1.4, -25.2), (0, -26.0, 1.4, -25.2), (0, -24.0, -1.4, -25.2)),
                "#B8686A",
            )
            # Torse, barre cérémonielle et mains
            bloc(
                trace(
                    (-4.6, -22.6),
                    (0, -21.0, 4.6, -22.6),
                    (5.2, -16, 4.2, -11.4),
                    (-4.2, -11.4),
                    (-5.2, -16, -4.6, -22.6),
                )
            )
            for k in range(7):
                t = math.radians(10 + 26.6 * k)
                ovale(
                    3.4 * math.cos(t),
                    -21.8 + 2.4 * math.sin(t),
                    0.62,
                    0.62,
                    ("#4EBE9E", "#E8D2BE")[k % 2],
                )
            bloc(
                trace((-6.2, -17.4), (6.2, -18.4), (6.2, -16.2), (-6.2, -15.2)),
                "#E8C2A2",
                "#C28E82",
                "#8E5E72",
            )
            for s in (-1, 1):
                bloc(
                    trace(
                        (1.0 * s, -18.6),
                        (3.6 * s, -19.4),
                        (4.0 * s, -15.2),
                        (1.6 * s, -14.6),
                    ),
                    "#FFEAD8",
                    "#DCC0B2",
                    "#A2848E",
                )
                for k in range(3):
                    ligne(
                        (1.4 + 0.1 * k) * s,
                        -17.8 + 1.0 * k,
                        (2.8 + 0.1 * k) * s,
                        -18.1 + 1.0 * k,
                        creux,
                        0.2,
                    )
            # Pagne et glyphes
            bloc(trace((-4.4, -11.4), (4.4, -11.4), (4.8, -4.4), (-4.8, -4.4)))
            bloc(
                trace((-1.7, -11.8), (1.7, -11.8), (1.9, -3.2), (-1.9, -3.2)),
                "#F2B29E",
                "#C27672",
                "#8E4E66",
            )
            for j in range(3):
                for px in (-3.3, 0, 3.3):
                    ovale(px, -10.0 + 2.4 * j, 0.95, 0.84, clair)
                    courbe(
                        px - 0.5,
                        -10.2 + 2.4 * j,
                        px,
                        -9.4 + 2.4 * j,
                        px + 0.5,
                        -10.2 + 2.4 * j,
                        creux,
                        0.24,
                    )
            for s in (-1, 1):
                bloc(
                    trace(
                        (0.6 * s, -2.6),
                        (0.8 * s, -4.2),
                        (3.6 * s, -4.2),
                        (4.4 * s, -2.6),
                    )
                )
            alea = random.Random(18)
            for _ in range(nombre(60)):  # mousse et usure
                ovale(
                    alea.uniform(-7, 7),
                    alea.uniform(-42, -2),
                    alea.uniform(0.2, 0.8),
                    alea.uniform(0.15, 0.4),
                    rgba(
                        alea.choice(("#7EAE6E", "#5E8E5E", "#FFF2E2", "#6E5670")), 110
                    ),
                )
        for k in range(7):
            fronde(
                x - 9 * e + 3 * e * k,
                y + 1.2,
                -118 + 9 * k,
                7.0,
                ("#2E8E52", "#1E6E46")[k % 2],
                "#9EDA6E",
                0.24,
                0.36,
                11,
            )

    # 1.6 -- Aras et orchidée --------------------------------------------------

    def ara(x, y, e, sens):
        rouge, vif, sang = "#E2203A", "#FF6E5E", "#96102E"
        with repere(x, y, e, 0, sens):
            for k, (a, l, c) in enumerate(
                (
                    (66, 25, "#1E5EC2"),
                    (70, 28, sang),
                    (61, 23, "#2E8EE2"),
                    (74, 25, rouge),
                    (68, 31, vif),
                )
            ):  # queue
                plume(4.4, 0.6, a, l, 1.35, c, rgba("#4E0A2E", 160))
            corps = trace(
                (-7.6, -14),
                (-7.8, -4, -2.2, 1.6),
                (2.4, 5.4, 7.6, 3.4),
                (9.6, -4, 4.4, -11.4),
                (1.6, -16, -1.0, -18.6),
            )
            remplir(corps, degrade(-8, 0, 8, 0, vif, rouge, sang))
            with decoupe(corps):
                pelage(
                    [(-6.4, -11), (-5.6, -5), (-2.0, 0), (2, 2.4)],
                    2.4,
                    1.5,
                    0.3,
                    1.0,
                    ("#FF9E8E", "#C2162E", "#FF5E52"),
                    0.3,
                    6,
                    70,
                )
            # Aile : couvertures rouges, bande jaune, rémiges bleues
            for k in range(7):
                plume(
                    1.2 + 0.86 * k,
                    -8.6 + 1.2 * k,
                    62 + 1.6 * k,
                    15.0 - 0.7 * k,
                    1.35,
                    ("#1E4EB2", "#2E7EDC")[k % 2],
                    "#123482",
                )
            for k in range(6):
                plume(
                    -0.2 + 1.25 * k,
                    -9.4 + 1.1 * k,
                    66,
                    7.8,
                    1.45,
                    ("#FFC21E", "#FFDE4E")[k % 2],
                    "#D28E1E",
                )
            for k in range(6):
                plume(
                    -0.8 + 1.3 * k,
                    -10.6 + 1.1 * k,
                    66,
                    5.2,
                    1.4,
                    "#3EA85E" if k % 2 else "#FFB21E",
                    rgba("#7E5E1E", 120),
                )
            remplir(
                trace(
                    (-2.0, -12.4),
                    (1.6, -14.6, 4.6, -10.8),
                    (8.4, -5.4, 7.8, -2.0),
                    (3.6, -3.0, 0.4, -5.6),
                    (-2.6, -8.4, -2.0, -12.4),
                ),
                degrade(-2, 0, 8, 0, vif, rouge, sang),
            )
            for k in range(7):
                courbe(
                    -0.8 + 1.1 * k,
                    -9.4 + 0.9 * k,
                    0.4 + 1.1 * k,
                    -8.2 + 0.9 * k,
                    1.2 + 1.0 * k,
                    -9.4 + 1.0 * k,
                    rgba("#8E0E2E", 170),
                    0.3,
                )
            # Tête
            ovale(-4.4, -16.2, 4.7, 4.6, degrade(-9, 0, 1, 0, vif, rouge, sang))
            remplir(
                trace(
                    (-8.6, -18.2),
                    (-6.0, -20.0, -3.6, -17.6),
                    (-3.2, -14.4, -6.4, -13.0),
                    (-8.2, -13.4, -8.6, -18.2),
                ),
                "#FFF6EA",
            )
            for k in range(3):
                courbe(
                    -7.6 + 0.3 * k,
                    -15.6 + 0.7 * k,
                    -6.2,
                    -15.0 + 0.7 * k,
                    -4.4,
                    -15.6 + 0.7 * k,
                    "#F2A2A2",
                    0.18,
                )
            remplir(
                trace(
                    (-8.0, -13.8),
                    (-10.2, -13.2, -9.6, -11.4),
                    (-7.4, -11.0, -6.6, -13.2),
                ),
                "#241A2E",
            )
            remplir(
                trace(
                    (-7.8, -18.6),
                    (-12.2, -18.6, -12.0, -11.4),
                    (-11.0, -13.8, -7.6, -13.8),
                    (-7.0, -16, -7.8, -18.6),
                ),
                degrade(-12, 0, -7, 0, "#FFF9E6", "#E8CCA8"),
            )
            remplir(
                trace(
                    (-12.0, -11.4),
                    (-12.2, -14.0, -11.6, -15.4),
                    (-10.8, -14.0, -10.9, -13.2),
                ),
                "#4E3A46",
            )
            oeil(-5.6, -17.0, 0.9, "#FFE27E", "#241A2E")
            for px in (-1.2, 1.6):
                for d in (-0.8, 0, 0.8):
                    courbe(px + d, 1.2, px + d - 0.4, 2.4, px + d, 4.2, "#4E4252", 0.8)

    def orchidee(x, y, r):
        """Fleur nationale : pétales vert pâle, labelle frangé."""
        with repere(x, y, r / 5):
            for a, l, w in (
                (-90, 6.4, 1.5),
                (32, 6.0, 1.5),
                (148, 6.0, 1.5),
                (-20, 6.0, 2.2),
                (200, 6.0, 2.2),
            ):
                with repere(0, 0, 1, a):
                    remplir(
                        trace(
                            (0, 0), (0.5 * l, -1.3 * w, l, 0), (0.5 * l, 1.3 * w, 0, 0)
                        ),
                        degrade(0, 0, l, 0, "#F2FFD2", "#C2E27E"),
                    )
                    ligne(0.6, 0, 0.9 * l, 0, "#A2C25E", 0.16)
            alea = random.Random(2)
            for k in range(46 if detail else 26):  # franges
                t = math.radians(-24 + 228 * k / (45 if detail else 25))
                r1, r2 = 2.8, alea.uniform(4.4, 5.6)
                courbe(
                    r1 * math.cos(t),
                    1.2 + r1 * math.sin(t),
                    3.9 * math.cos(t + 0.1),
                    1.2 + 3.9 * math.sin(t + 0.1),
                    r2 * math.cos(t - 0.06),
                    1.2 + r2 * math.sin(t - 0.06),
                    "#FFFFEE",
                    0.26,
                )
            ovale(0, 1.2, 3.3, 3.2, radial(0, 0.8, 3.4, "#D2F28E", "#FFFFF2"))
            remplir(
                trace(
                    (-1.3, -1.4),
                    (0, -2.6, 1.3, -1.4),
                    (1.2, 1.4, 0, 2.0),
                    (-1.2, 1.4, -1.3, -1.4),
                ),
                degrade(0, -2, 0, 2, "#FFFFFF", "#A2D25E"),
            )
            ovale(0, 0.4, 0.5, 0.7, "#6EA23E")

    def branche_pin():
        branche(
            [(104, 63), (95, 61.6), (84, 62.6), (72.6, 60.8)],
            (1.9, 1.5, 1.2, 0.5),
            "#4A2A36",
            "#8E5A46",
            "#DAA27E",
            7,
        )
        alea = random.Random(3)
        for x, y, a0 in (
            (73.4, 60.8, 190),
            (99.6, 61.4, -70),
            (77.0, 61.6, 110),
        ):  # bouquets d'aiguilles
            for _ in range(26 if detail else 14):
                a = math.radians(a0 + alea.uniform(-62, 62))
                l = alea.uniform(3.6, 6.4)
                courbe(
                    x,
                    y,
                    x + 0.5 * l * math.cos(a),
                    y + 0.5 * l * math.sin(a) - 0.5,
                    x + l * math.cos(a),
                    y + l * math.sin(a),
                    alea.choice(("#1E6E4E", "#3E9E5E", "#8ED26E")),
                    0.34,
                )

    # 1.7 -- Frise et drapeau --------------------------------------------------

    def frise():
        """Grecque à degrés des façades mayas, incrustée de jade."""
        remplir(rect(-1, 94.0, 102, 8), degrade(0, 94, 0, 100, "#8E2E3E", "#6E1E3A"))
        for y in (94.0, 99.4):
            remplir(rect(-1, y, 102, 0.5), "#FFC94E")
        p = 8.0
        for k in range(14):
            x = -2 + p * k
            for j in range(4):  # escalier
                remplir(
                    rect(
                        x + 0.9 * j, 98.5 - 0.95 * (j + 1), 0.95, 0.95 * (j + 1) + 0.3
                    ),
                    "#F2E2C2",
                )
            for x1, y1, l, h in (
                (3.6, 95.0, 3.0, 0.7),
                (5.9, 95.0, 0.7, 3.2),
                (4.6, 97.5, 2.0, 0.7),
                (4.6, 96.3, 0.7, 1.7),
            ):
                remplir(rect(x + x1, y1, l, h), "#F2E2C2")
            remplir(
                trace(
                    (x + 7.4, 96.2), (x + 8.1, 97.0), (x + 7.4, 97.8), (x + 6.9, 97.0)
                ),
                "#3ED2A2",
            )

    def drapeau():
        l, h = 22.0, 11.0
        with cadre_drapeau(l, h):
            for k, c in enumerate(("#0D3B99", "#FFFFFF", "#0D3B99")):
                remplir(rect(0, k * h / 3, l, h / 3 + 0.05), c)
            for dx, dy in (
                (0, 0),
                (-3.4, -0.95),
                (3.4, -0.95),
                (-3.4, 0.95),
                (3.4, 0.95),
            ):
                remplir(etoile(l / 2 + dx, h / 2 + dy, 0.78), "#0D3B99")

    # 1.8 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        orage()
        collines()
        maison(17.0, 68.0, 0.96, "#FFC94E", "#1E7E8E")
        maison(75.0, 68.0, 0.96, "#FF9E8E", "#5E3E9E")
        maison(29.6, 65.6, 0.76, "#7ED2C8", "#C2503E")
        maison(62.4, 65.6, 0.76, "#FFE28E", "#2E6EB2")
        eglise(46.0, 64.6, 0.94)
        rue()
        pluie_de_poissons()
        au_sol()
        stele(12.4, 91.4, 0.94)
        branche_pin()
        ara(79.8, 60.2, 0.96, 1)
        ara(91.6, 59.0, 0.92, -1)
        orchidee(73.0, 67.6, 4.6)
        enfant(
            35.6,
            92.0,
            0.94,
            1,
            "#FF6E9E",
            "#5E3EB2",
            ((-4.4, -26.6), (4.4, -26.6)),
            True,
        )
        parapluie(35.6, 67.2, 0.94)
        enfant(52.4, 92.6, 0.88, 1, "#FFC23E", "#1E6EB2", ((-4.6, -25.8), (4.6, -25.8)))
        panier(52.4, 69.2, 0.9)
        frise()
        assombrir_bords("#1A1246", 80)
        drapeau()
    finally:
        painter.restore()
