################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.231 – Taïwan                                                             #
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


def draw_taiwan_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    Fête des lanternes à Shifen, un soir de pleine lune : le petit train jaune de la
    ligne de Pingxi traverse la rue au ras des boutiques et l'on se tient sur les rails
    pour lâcher les lanternes. Une ourse noire de Formose, reconnaissable au V de son
    poitrail, en libère une marquée « paix » ; son petit boit un thé aux perles. Au fond,
    Taipei 101 ; à gauche, une pie bleue de Taïwan. La frise imite un tissu hakka.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (35.0, 13.0)
    FUITE = (40.0, 55.0)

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

    def passant(x, y, e, haut, bas, peau="#8A5A3E", coiffe=None, robe=False):
        """Petit personnage debout, vu de loin."""
        ovale(x + 0.5 * e, y, 1.0 * e, 0.22 * e, rgba("#1A1230", 90))
        if robe:
            remplir(
                trace(
                    (x - 0.5 * e, y - 2.3 * e),
                    (x + 0.5 * e, y - 2.3 * e),
                    (x + 0.85 * e, y),
                    (x - 0.85 * e, y),
                ),
                bas,
            )
        else:
            for s in (-1, 1):
                ligne(
                    x + s * 0.2 * e,
                    y - 1.6 * e,
                    x + s * 0.34 * e,
                    y - 0.15 * e,
                    bas,
                    0.42 * e,
                )
        remplir(
            trace(
                (x - 0.62 * e, y - 3.0 * e),
                (x, y - 3.5 * e, x + 0.62 * e, y - 3.0 * e),
                (x + 0.5 * e, y - 1.5 * e),
                (x - 0.5 * e, y - 1.5 * e),
            ),
            haut,
        )
        for s in (-1, 1):
            courbe(
                x + s * 0.55 * e,
                y - 2.95 * e,
                x + s * 0.95 * e,
                y - 2.3 * e,
                x + s * 0.62 * e,
                y - 1.7 * e,
                haut,
                0.28 * e,
            )
        ovale(x, y - 3.75 * e, 0.42 * e, 0.48 * e, peau)
        if coiffe:
            remplir(
                trace(
                    (x - 0.48 * e, y - 3.75 * e),
                    (
                        x - 0.5 * e,
                        y - 4.45 * e,
                        x + 0.5 * e,
                        y - 4.45 * e,
                        x + 0.48 * e,
                        y - 3.75 * e,
                    ),
                    (x, y - 4.0 * e, x - 0.48 * e, y - 3.75 * e),
                ),
                coiffe,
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

    # 1.2 -- Ciel, lune et Taipei 101 ------------------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 60),
            degrade(
                0,
                0,
                0,
                56,
                "#141A5E",
                "#3A2E96",
                "#8A3EA6",
                "#E2628E",
                "#FFA872",
                "#FFD896",
            ),
        )
        etoiles(130, 34, random.Random(231))
        halo(*SOLEIL, 24, 22, "#FFE9B8", 150)
        halo(*SOLEIL, 9, 9, "#FFF6DA", 220)
        ovale(
            *SOLEIL, 5.4, 5.4, radial(33.6, 11.4, 8.0, "#FFFFFF", "#FFF6D6", "#F6DCA2")
        )
        for x, y, r in (
            (33.4, 12.0, 1.1),
            (36.8, 14.8, 1.4),
            (36.4, 10.6, 0.7),
            (33.0, 15.8, 0.6),
        ):
            ovale(x, y, r, 0.8 * r, rgba("#D8B684", 80))
        alea = random.Random(12)
        for x, y, l, h in (
            (27.0, 26.0, 7.0, 1.6),
            (47.4, 30.0, 6.0, 1.4),
            (95.0, 27.0, 8.0, 1.8),
        ):
            nuage(x, y, l, h, "#FFD2BE", "#E88AB2", "#7E4AA8", alea, 22)

    def collines():
        alea = random.Random(4)
        montagne(
            [
                (-4, 50),
                (10, 40),
                (22, 47),
                (34, 42.4),
                (44, 48.6),
                (62, 41),
                (78, 47),
                (92, 39),
                (104, 48),
            ],
            66,
            "#7E4E9E",
            "#4E3486",
            alea,
            None,
            0,
            0.7,
        )
        for k in range(12):
            x = 26 + 3.4 * k
            feuillu(
                x,
                53.4 + 0.8 * math.sin(k),
                3.2,
                2.4,
                "#1E3A5E",
                "#2E6A6E",
                "#6EA87E",
                alea,
                0.6,
            )

    def taipei_101(x, y, e):
        """Huit corolles de verre empilées sur un socle, comme une tige de bambou."""
        nuit, verre, clair, or_ = "#134A6E", "#1E9E9E", "#8EF2D2", "#FFE28E"
        with repere(x, y, e):
            halo(0, -24, 13, 30, "#8EF2E2", 90)
            remplir(
                trace((-5.2, 0), (-3.7, -13.0), (3.7, -13.0), (5.2, 0)),
                degrade(-5, 0, 5, 0, verre, "#2EB8AE", nuit),
            )
            for k in range(8):
                courbe(
                    -5.1 + 0.19 * k,
                    -0.6 - 1.55 * k,
                    0,
                    -0.4 - 1.55 * k,
                    5.1 - 0.19 * k,
                    -0.6 - 1.55 * k,
                    rgba(or_, 170),
                    0.2,
                )
            ovale(0, -11.0, 1.3, 1.3, or_)
            ovale(0, -11.0, 0.75, 0.75, nuit)
            for k in range(8):
                bas = -13.0 - 3.7 * k
                remplir(
                    trace((-2.7, bas), (-3.9, bas - 3.4), (3.9, bas - 3.4), (2.7, bas)),
                    degrade(-4, 0, 4, 0, "#5EDCC8", verre, nuit),
                )
                for i in range(1, 4):
                    w = 2.7 + 0.3 * i
                    ligne(
                        -w,
                        bas - 0.85 * i,
                        w,
                        bas - 0.85 * i,
                        rgba(or_ if (i + k) % 2 else clair, 210),
                        0.2,
                    )
                for i in (-1, 0, 1):
                    ligne(1.1 * i, bas, 1.5 * i, bas - 3.4, rgba(nuit, 130), 0.16)
                remplir(
                    trace(
                        (-4.3, bas - 3.9),
                        (4.3, bas - 3.9),
                        (3.8, bas - 3.2),
                        (-3.8, bas - 3.2),
                    ),
                    clair,
                )
                for s in (-1, 1):
                    ovale(3.7 * s, bas - 3.4, 0.4, 0.4, or_)
            remplir(
                trace((-2.5, -42.6), (-1.9, -46.0), (1.9, -46.0), (2.5, -42.6)),
                degrade(-2, 0, 2, 0, "#5EDCC8", nuit),
            )
            remplir(
                trace((-1.3, -46.0), (-0.9, -48.6), (0.9, -48.6), (1.3, -46.0)), clair
            )
            remplir(trace((-0.42, -48.6), (0, -56), (0.42, -48.6)), "#E2FFF6")
            halo(0, -55.4, 1.8, 1.8, "#FF8E9E", 230)

    # 1.3 -- Lanternes célestes ------------------------------------------------

    def lanterne_lointaine(x, y, e, c1, c2, angle=0):
        with repere(x, y, e, angle):
            halo(0, 0, 3.6, 3.8, c1, 130)
            remplir(
                trace(
                    (-0.85, 1.5),
                    (-1.5, 0.2, -1.35, -0.9),
                    (-1.0, -2.0, 0, -2.0),
                    (1.0, -2.0, 1.35, -0.9),
                    (1.5, 0.2, 0.85, 1.5),
                ),
                degrade(0, -2, 0, 1.5, c2, c1, "#FFF2B2"),
            )
            ligne(0, -1.9, 0, 1.4, rgba("#8E2A3E", 90), 0.12)
            ovale(0, 1.35, 0.5, 0.22, "#FFFFE2")

    def lacher():
        alea = random.Random(888)
        tons = (
            ("#FFA23E", "#E2503E"),
            ("#FFC24E", "#F2802E"),
            ("#FF8E9E", "#D83E7E"),
            ("#FFD88E", "#F2A23E"),
            ("#9EE2B2", "#3EA88E"),
            ("#A2D2FF", "#4E7EE2"),
        )
        for _ in range(26):
            x, y = alea.uniform(26, 99), alea.uniform(3, 42)
            e = 0.2 + 0.55 * alea.random() ** 2
            if 47 < x < 60 or (x < 28 and y < 22) or math.hypot(x - 35, y - 13) < 8:
                continue
            lanterne_lointaine(x, y, e, *alea.choice(tons), alea.uniform(-10, 10))
        for x, y, e, k, a in (
            (30.4, 33.0, 1.25, 0, -7),
            (44.4, 24.6, 1.05, 2, 6),
            (62.6, 11.4, 0.95, 1, -5),
            (91.4, 33.6, 1.35, 3, 8),
            (43.6, 5.4, 0.7, 5, 5),
        ):
            lanterne_lointaine(x, y, e, *tons[k], a)

    def caractere(traits, x, y, e, couleur, ep):
        with repere(x, y, e):
            for points in traits:
                trait(trace(points[0], *points[1:], ferme=False), couleur, ep)

    def grande_lanterne(x, y, e):
        """Lanterne de papier à quatre pans, marquée « paix »."""
        with repere(x, y, e):
            halo(0, -15, 32, 32, "#FFB24E", 150)
            halo(0, -4, 20, 16, "#FFE28E", 150)
            gauche = trace(
                (-8.4, -1.0),
                (-11.6, -8, -14.2, -19),
                (-15.0, -26, -10.4, -29.4),
                (-7.0, -31.6, -2.0, -31.8),
                (-7.6, -28, -7.4, -19),
                (-6.8, -8, -5.6, 0),
            )
            droite = trace(
                (8.4, -1.0),
                (11.6, -8, 14.2, -19),
                (15.0, -26, 10.4, -29.4),
                (7.0, -31.6, 2.0, -31.8),
                (7.6, -28, 7.4, -19),
                (6.8, -8, 5.6, 0),
            )
            face = trace(
                (-5.6, 0),
                (-6.8, -8, -7.8, -19),
                (-8.2, -28, -3.6, -31.4),
                (0, -32.8, 3.6, -31.4),
                (8.2, -28, 7.8, -19),
                (6.8, -8, 5.6, 0),
                (0, 0.9, -5.6, 0),
            )
            remplir(gauche, degrade(0, -31, 0, 0, "#F29A1E", "#FFC23E", "#FFF2A2"))
            remplir(droite, degrade(0, -31, 0, 0, "#D8407E", "#FF7E9E", "#FFE2B2"))
            remplir(
                face, degrade(0, -32, 0, 1, "#C8202E", "#F2442E", "#FF8E3E", "#FFE28E")
            )
            for s in (-1, 1):
                trait(
                    trace(
                        (5.6 * s, 0),
                        (6.8 * s, -8, 7.8 * s, -19),
                        (8.2 * s, -28, 3.6 * s, -31.4),
                        ferme=False,
                    ),
                    rgba("#FFF2C2", 170),
                    0.3,
                )
                for k in range(3):  # plis du papier
                    courbe(
                        s * (2.4 + 2 * k),
                        -31 + 0.6 * k,
                        s * (3.0 + 2.0 * k),
                        -24,
                        s * (3.4 + 1.5 * k),
                        -17 - 2 * k,
                        rgba("#8E1428", 60),
                        0.24,
                    )
            encre = "#2A0E1E"
            caractere(
                (
                    ((-2.6, -2.6), (2.6, -2.8)),
                    ((-1.8, -1.7), (-1.4, -1.2, -1.2, -0.5)),
                    ((1.9, -1.8), (1.6, -1.2, 1.0, -0.6)),
                    ((-3.6, 0.3), (3.6, 0.1)),
                    ((0, -2.7), (0, 3.4)),
                ),
                0,
                -22.4,
                1.12,
                encre,
                0.92,
            )
            caractere(
                (
                    ((0, -3.6), (0.2, -2.8)),
                    ((-3.0, -1.2), (-3.2, -1.8, -3.0, -2.4)),
                    ((-3.0, -2.4), (3.2, -2.5), (2.6, -1.3)),
                    ((-0.6, -1.5), (-1.2, 0.6, -1.9, 1.6), (0.6, 2.2, 2.6, 3.4)),
                    ((1.7, -0.2), (0.8, 2.6, -2.6, 3.5)),
                    ((-3.4, 0.4), (3.4, 0.1)),
                ),
                0,
                -12.4,
                1.12,
                encre,
                0.92,
            )
            # Cerceau et flamme
            trait(trace((-8.4, -1.0), (0, 2.0, 8.4, -1.0), ferme=False), "#B2682E", 0.6)
            halo(0, -1.4, 7, 5, "#FFFFE2", 235)
            remplir(
                trace((-1.7, 0.7), (-2.2, -2.4, 0.1, -5.2), (2.2, -2.4, 1.7, 0.7)),
                degrade(0, -5, 0, 1, "#FF9E2E", "#FFF2A2", "#FFFFFF"),
            )

    # 1.4 -- Rue de Shifen -----------------------------------------------------

    def point(cote, t, h, toit):
        """Façade en fuite : t = éloignement (1 = bord du cadre), h = hauteur (0 à 1)."""
        x = FUITE[0] + (62 * t if cote > 0 else -42 * t)
        return x, FUITE[1] + t * (29 - h * (29 + toit))

    def boutique(cote, t1, t2, toit, mur, store, enseigne):
        p = lambda t, h: point(cote, t, h, toit)
        m = lambda u: t1 + (t2 - t1) * u
        remplir(
            trace(p(t1, 0), p(t1, 1), p(t2, 1), p(t2, 0)),
            degrade(
                0,
                p(t1, 1)[1],
                0,
                p(t1, 0)[1],
                mix(mur, "#2A1A5E", 0.45),
                mur,
                mix(mur, "#FFB25E", 0.35),
            ),
        )
        # Échoppe éclairée
        remplir(
            trace(p(m(0.06), 0), p(m(0.06), 0.44), p(m(0.94), 0.44), p(m(0.94), 0)),
            degrade(0, p(t1, 0.44)[1], 0, p(t1, 0)[1], "#FFF2B2", "#FFC25E", "#E27E3E"),
        )
        alea = random.Random(int(100 * t1) + cote)
        for k in range(4):  # rayonnages chargés de souvenirs
            for i in range(9):
                u = 0.1 + 0.1 * i
                x, y = p(m(u), 0.035 + 0.095 * k)
                c, forme = (
                    alea.choice(
                        (
                            "#E2384E",
                            "#D8622E",
                            "#3E9E8E",
                            "#F27EA2",
                            "#8E4EC2",
                            "#FFFFFF",
                        )
                    ),
                    alea.random(),
                )
                w, h = 0.95 * t1, (1.3 + 0.8 * forme) * t1
                if forme < 0.4:
                    ovale(x, y - 0.5 * h, 0.8 * w, 0.5 * h, c)
                else:
                    remplir(rect(x - 0.5 * w, y - h, w, h), c)
            ligne(
                *p(m(0.06), 0.03 + 0.095 * k),
                *p(m(0.94), 0.03 + 0.095 * k),
                "#8E4A3E",
                0.4 * t1
            )
        for u in (0.0, 0.5, 1.0):
            ligne(*p(m(u), 0), *p(m(u), 0.5), "#4E2A3E", 0.9 * t1)
        # Store rayé
        n = 7
        for k in range(n):
            ua, ub = k / n, (k + 1) / n
            (xa, ya), (xb, yb) = p(m(ua), 0.55), p(m(ub), 0.55)
            (xc, yc), (xd, yd) = p(m(ub), 0.42), p(m(ua), 0.42)
            d = -cote * 3.4 * t1
            c = store if k % 2 else "#FFF2DC"
            remplir(
                trace(
                    (xa, ya),
                    (xb, yb),
                    (xc + d, yc),
                    (0.5 * (xc + xd) + d, yc + 1.3 * t1, xd + d, yd),
                ),
                degrade(0, ya, 0, yd, mix(c, "#3A1E5E", 0.25), c),
            )
        # Étage
        for u in (0.12, 0.56):
            a, b = m(u), m(u + 0.32)
            remplir(trace(p(a, 0.64), p(a, 0.88), p(b, 0.88), p(b, 0.64)), "#4E2A3E")
            for v1, v2 in ((0.05, 0.46), (0.54, 0.95)):
                ta, tb = a + (b - a) * v1, a + (b - a) * v2
                remplir(
                    trace(p(ta, 0.66), p(ta, 0.86), p(tb, 0.86), p(tb, 0.66)), "#FFD27E"
                )
            ligne(*p(a, 0.76), *p(b, 0.76), "#4E2A3E", 0.3 * t1)
        ligne(*p(t1, 0.62), *p(t2, 0.62), "#5E3A4E", 0.8 * t1)
        remplir(
            trace(p(t1, 0.035), p(t2, 0.035), p(t2, -0.02), p(t1, -0.02)), "#6E4A72"
        )
        ligne(*p(t1, 0.035), *p(t2, 0.035), "#E2A28E", 0.24 * t1)
        # Toit de tuiles
        (xa, ya), (xb, yb) = p(t1, 1), p(t2, 1)
        d = -cote * 3.0
        remplir(
            trace(
                (xa + cote, ya - 3.4 * t1),
                (xb, yb - 3.4 * t2),
                (xb + d * t2, yb + 1.0 * t2),
                (xa + d * t1, ya + 1.0 * t1),
            ),
            degrade(0, ya - 3, 0, ya + 2, "#3E4E8E", "#1E2456"),
        )
        for k in range(13):
            u = k / 12
            (x, y), t = p(m(u), 1), m(u)
            ligne(x, y - 3.2 * t, x + d * t, y + 0.8 * t, rgba("#8E9ED8", 130), 0.3 * t)
            ovale(x + d * t, y + 1.0 * t, 0.42 * t, 0.42 * t, "#FFB25E")
        # Enseigne verticale
        x, y = p(m(0.1), 0.66)
        x += d * 1.1 * t1
        l, h = 3.0 * t1, 9.4 * t1
        remplir(
            rect(x - l / 2 - 0.3 * t1, y - h - 0.3 * t1, l + 0.6 * t1, h + 0.6 * t1),
            "#FFF2C2",
        )
        remplir(
            rect(x - l / 2, y - h, l, h),
            degrade(0, y - h, 0, y, enseigne, mix(enseigne, "#FFFFFF", 0.25)),
        )
        for k in range(3):  # pictogrammes : nouilles, thé, lanterne
            with repere(x, y - h + 1.7 * t1 + 3.0 * t1 * k, t1):
                if k == 0:
                    remplir(
                        trace(
                            (-1.1, 0),
                            (1.1, 0),
                            (0.9, 1.1, 0, 1.1),
                            (-0.9, 1.1, -1.1, 0),
                        ),
                        "#FFFFFF",
                    )
                    courbe(-0.4, -0.3, -0.7, -0.8, -0.3, -1.2, "#FFFFFF", 0.2)
                    courbe(0.4, -0.3, 0.1, -0.8, 0.5, -1.2, "#FFFFFF", 0.2)
                elif k == 1:
                    remplir(
                        trace((-0.8, -0.8), (0.8, -0.8), (0.55, 1.1), (-0.55, 1.1)),
                        "#FFFFFF",
                    )
                    ligne(0.1, -0.8, 0.5, -1.6, "#FFFFFF", 0.24)
                else:
                    ovale(0, 0, 0.95, 0.85, "#FFFFFF")
                    ligne(0, 0.8, 0, 1.4, "#FFFFFF", 0.24)

    def lampion(x, y, e, c="#F2302E"):
        with repere(x, y, e):
            halo(0, 0, 3.8, 3.6, "#FF9E4E", 140)
            ligne(0, -2.2, 0, 2.6, "#FFD25E", 0.24)
            ovale(
                0,
                0,
                1.75,
                1.5,
                radial(-0.3, 0.2, 2.0, "#FFE28E", c, mix(c, "#5E0E2E", 0.4)),
            )
            for k in (-0.9, 0, 0.9):
                courbe(
                    0.4 * k,
                    -1.45,
                    1.3 * k,
                    0,
                    0.4 * k,
                    1.45,
                    rgba("#8E142A", 150),
                    0.13,
                )
            for s in (-1, 1):
                remplir(rect(-0.75, 1.4 * s - 0.2, 1.5, 0.4), "#FFD25E")
            for k in (-0.25, 0.25):
                ligne(k, 1.7, k, 3.2, "#FFB23E", 0.16)

    def rue():
        remplir(
            trace((-2, 100), (-2, 83.6), (40, 54.8), (102, 83.6), (102, 100)),
            degrade(0, 55, 0, 95, "#E28E6E", "#8E4E7E", "#4E2E6E", "#2E1E56"),
        )
        for liste in (
            (
                (1, 0.24, 0.17, 15, "#C27E8E", "#E2485E", "#C8283E"),
                (1, 0.36, 0.24, 20, "#9E6E8E", "#2E9E8E", "#1E7E7E"),
                (1, 0.56, 0.36, 27, "#C88E7E", "#E2485E", "#C8283E"),
                (1, 0.8, 0.56, 24, "#8E6E9E", "#F29E2E", "#D8622E"),
                (1, 1.12, 0.8, 30, "#B27E7E", "#3E7EC2", "#2E5EA8"),
            ),
            (
                (-1, 0.34, 0.22, 16, "#A8768E", "#F29E2E", "#D8622E"),
                (-1, 0.5, 0.34, 26, "#C2867E", "#2E9E8E", "#1E7E7E"),
                (-1, 0.74, 0.5, 20, "#9E6E8E", "#E2485E", "#C8283E"),
                (-1, 1.12, 0.74, 26, "#C88E7E", "#3E7EC2", "#2E5EA8"),
            ),
        ):
            for b in liste:
                boutique(*b)

    def voie():
        fx, fy = FUITE
        remplir(
            trace((fx - 1, fy + 1), (fx + 1, fy + 1), (66, 100), (12, 100)),
            degrade(0, 56, 0, 96, "#B2707E", "#6E4676", "#3E2A5E"),
        )
        alea = random.Random(70)
        for _ in range(nombre(230)):  # ballast
            t = alea.random() ** 0.6
            x, y = fx + alea.uniform(-26, 26) * t, fy + 41 * t
            ovale(
                x,
                y,
                0.7 * t,
                0.4 * t,
                rgba(alea.choice(("#C28E9E", "#5E3E72", "#8E6286", "#2E1E4E")), 200),
            )
        for k in range(1, 17):  # traverses
            t = 0.1 + 0.9 * (k / 16) ** 2.0
            y = fy + 41 * t
            remplir(
                trace(
                    (fx - 21 * t, y),
                    (fx + 21 * t, y),
                    (fx + 21.6 * t, y + 1.7 * t),
                    (fx - 21.6 * t, y + 1.7 * t),
                ),
                degrade(0, y, 0, y + 1.7 * t, "#A8727E", "#5E3A5E"),
            )
        for s in (-1, 1):
            remplir(
                trace((fx + 0.1 * s, fy + 1), (fx + 15.2 * s, 97), (fx + 17.2 * s, 97)),
                "#2E1A3E",
            )
            remplir(
                trace((fx + 0.1 * s, fy + 1), (fx + 15.0 * s, 96), (fx + 16.2 * s, 96)),
                degrade(0, 56, 0, 95, "#FFF6D2", "#FFC28E", "#D8A2C2"),
            )
        halo(fx, 78, 20, 14, "#FFB25E", 90)

    def train(x, y, e):
        """Autorail jaune et orange de la ligne de Pingxi, vu de face."""
        jaune, orange, saumon, noir = "#FFD21E", "#F2701E", "#FFA27E", "#1E1A2E"
        with repere(x, y, e):
            halo(0, 0.6, 12, 1.8, "#1E0E3A", 230)
            remplir(rect(-6.6, -3.4, 13.2, 3.2), "#2A2440")
            for s in (-1, 1):
                ovale(3.4 * s, -0.8, 1.0, 1.1, "#4E4668")
            remplir(
                trace(
                    (-8, -3.0),
                    (-8.2, -20.0),
                    (-7.8, -23.6, -4.4, -24.4),
                    (0, -25.0, 4.4, -24.4),
                    (7.8, -23.6, 8.2, -20.0),
                    (8, -3.0),
                ),
                degrade(-8, 0, 8, 0, "#D8522E", saumon, "#FFC2A2", saumon, "#D8522E"),
            )
            remplir(
                trace(
                    (-7.0, -4.0),
                    (-7.1, -19.8),
                    (-6.7, -22.0, -4.0, -22.6),
                    (4.0, -22.6),
                    (6.7, -22.0, 7.1, -19.8),
                    (7.0, -4.0),
                ),
                degrade(0, -22, 0, -4, orange, jaune, "#FFE25E"),
            )
            for s in (-1, 1):  # pare-brise
                remplir(
                    trace(
                        (2.6 * s, -20.4),
                        (5.8 * s, -20.0),
                        (6.3 * s, -13.0),
                        (2.6 * s, -13.0),
                    ),
                    noir,
                )
                remplir(
                    trace(
                        (3.0 * s, -19.8),
                        (5.5 * s, -19.5),
                        (5.9 * s, -13.6),
                        (3.0 * s, -13.6),
                    ),
                    degrade(0, -20, 0, -13, "#5E7EC2", "#FFD2A2"),
                )
                ligne(3.4 * s, -13.8, 5.0 * s, -17.2, noir, 0.24)
            remplir(rect(-2.2, -20.8, 4.4, 17.0), noir)  # porte d'intercirculation
            remplir(
                rect(-1.8, -20.4, 3.6, 16.4), degrade(0, -20, 0, -4, jaune, "#F2B21E")
            )
            remplir(rect(-1.2, -19.4, 2.4, 6.0), noir)
            remplir(
                rect(-0.95, -19.1, 1.9, 5.4),
                degrade(0, -19, 0, -13, "#7E9ED8", "#FFE2B2"),
            )
            for s in (-1, 1):
                remplir(
                    trace(
                        (2.2 * s, -8.4),
                        (7.0 * s, -11.6),
                        (7.0 * s, -9.6),
                        (2.2 * s, -6.2),
                    ),
                    orange,
                )
                halo(5.0 * s, -6.6, 6.0, 5.4, "#FFF6C2", 235)
                ovale(5.0 * s, -6.6, 1.25, 1.25, "#FFFFFF")
                ovale(5.0 * s, -10.8, 0.5, 0.5, "#FF3E3E")
            remplir(rect(-3.0, -23.6, 6.0, 1.7), noir)
            for k in range(5):
                remplir(rect(-2.4 + 1.0 * k, -23.2, 0.7, 0.9), "#FFB23E")
            remplir(rect(-7.6, -4.4, 15.2, 1.2), "#C8283E")
            remplir(rect(-1.4, -3.4, 2.8, 2.0), "#5E5678")
            ovale(0, -2.4, 0.8, 0.8, "#2A2440")

    def guirlande(x1, y1, x2, y2, n, creux, e):
        """Fil de lampions tendu au-dessus de la rue."""
        fil = trace(
            (x1, y1), (0.5 * (x1 + x2), max(y1, y2) + creux, x2, y2), ferme=False
        )
        trait(fil, "#2E1A3E", 0.22)
        for k in range(1, n + 1):
            p = fil.pointAtPercent(k / (n + 1))
            lampion(p.x(), p.y() + 2.4 * e, e, ("#F2302E", "#FFB22E", "#F2508E")[k % 3])

    # 1.5 -- Ours noirs de Formose ---------------------------------------------

    def touffe(cx, cy, rx, ry, n, l, couleur, alea, tombe=0.4):
        """Boule de fourrure au contour soyeux."""
        pas = math.tau / n
        segments = []
        for k in range(1, n + 1):
            t, q = pas * k, l * alea.uniform(0.6, 1.25)
            m, u = t - 0.35 * pas, t - 0.95 * pas
            segments.append(
                (
                    cx + (rx + 0.55 * q) * math.cos(u),
                    cy + (ry + 0.55 * q) * math.sin(u),
                    cx + (rx + q) * math.cos(m),
                    cy + (ry + q) * math.sin(m) + tombe * q,
                )
            )
            segments.append(
                (
                    cx + (rx + 0.1 * q) * math.cos(t),
                    cy + (ry + 0.1 * q) * math.sin(t),
                    cx + rx * math.cos(t),
                    cy + ry * math.sin(t),
                )
            )
        remplir(trace((cx + rx, cy), *segments), couleur)

    def meches(cx, cy, rx, ry, n, l, tons, alea, ep=0.2):
        for _ in range(nombre(n)):  # poils fins, ton sur ton
            t, q = alea.uniform(0, math.tau), math.sqrt(alea.random())
            px, py = cx + q * rx * math.cos(t), cy + q * ry * math.sin(t)
            dx, dy = l * q * math.cos(t), l * (0.6 + 0.6 * q * math.sin(t))
            courbe(
                px,
                py,
                px + 0.6 * dx,
                py + 0.4 * dy,
                px + dx,
                py + dy,
                rgba(alea.choice(tons), 150),
                ep,
            )

    def tete_d_ours(x, y, e, angle, alea, bouche):
        noir, bleu, museau = "#1A1626", "#4A4472", "#D8A678"
        with repere(x, y, e, angle):
            for s in (-1, 1):  # grandes oreilles rondes
                touffe(6.9 * s, -5.9, 2.9, 2.9, 14, 0.7, noir, alea)
                ovale(6.8 * s, -5.6, 1.7, 1.8, "#5E4A62")
            touffe(
                0,
                0,
                8.4,
                7.4,
                34,
                1.2,
                degrade(0, -8, 0, 8, "#3E3862", "#221E34", noir),
                alea,
            )
            for s in (-1, 1):
                touffe(6.4 * s, 3.4, 3.2, 3.6, 14, 1.6, "#221E34", alea, 0.7)
            meches(0, -1.0, 8.0, 6.8, 120, 1.5, (bleu, "#0E0C18", "#6E669E"), alea)
            for s in (-1, 1):
                courbe(
                    6.9 * s - 2.6,
                    -7.6,
                    6.9 * s,
                    -9.8,
                    6.9 * s + 2.5,
                    -7.4,
                    rgba("#FFB26E", 190),
                    0.4,
                )
            courbe(-5.0, -6.0, 0, -8.6, 5.0, -6.0, rgba("#FFB26E", 130), 0.4)
            # Museau
            remplir(
                trace(
                    (-3.6, 2.6),
                    (-3.8, -0.6, -1.7, -1.4),
                    (0, -1.9, 1.7, -1.4),
                    (3.8, -0.6, 3.6, 2.6),
                    (3.2, 5.6, 0, 5.8),
                    (-3.2, 5.6, -3.6, 2.6),
                ),
                degrade(0, -2, 0, 6, "#B27E5E", museau, "#F6D2A2"),
            )
            remplir(
                trace(
                    (-1.7, -0.3),
                    (0, -1.1, 1.7, -0.3),
                    (1.7, 1.0, 0, 1.6),
                    (-1.7, 1.0, -1.7, -0.3),
                ),
                "#120E18",
            )
            ovale(-0.5, -0.1, 0.55, 0.26, "#8E86A2")
            ligne(0, 1.4, 0, 2.6, "#3E1E22", 0.32)
            if bouche:
                remplir(
                    trace(
                        (-2.2, 2.5),
                        (0, 3.4, 2.2, 2.5),
                        (1.9, 5.0, 0, 5.1),
                        (-1.9, 5.0, -2.2, 2.5),
                    ),
                    "#6E1626",
                )
                remplir(
                    trace(
                        (-1.2, 4.2),
                        (0, 3.4, 1.2, 4.2),
                        (0.8, 5.0, 0, 5.0),
                        (-0.8, 5.0, -1.2, 4.2),
                    ),
                    "#FF7E8E",
                )
            courbe(-2.4, 2.4, -1.0, 3.6, 0, 2.6, "#3E1E22", 0.34)
            courbe(2.4, 2.4, 1.0, 3.6, 0, 2.6, "#3E1E22", 0.34)
            for s in (-1, 1):
                ovale(3.7 * s, -1.9, 1.35, 1.4, "#6E4E3E")
                ovale(3.7 * s, -1.9, 1.08, 1.14, "#0E0A14")
                ovale(3.7 * s - 0.3, -2.35, 0.4, 0.42, "#FFFFFF")
                ovale(3.7 * s + 0.4, -1.5, 0.18, 0.18, "#FFD2A2")
                courbe(2.6 * s, -4.0, 3.8 * s, -4.7, 4.9 * s, -3.9, "#7E6A5E", 0.42)

    def patte(points, largeurs, alea):
        """Membre velu aux bords ébouriffés, dessous sombre."""
        axe = lisser(points, 8)
        remplir(
            ruban(axe, largeurs),
            degrade(*points[0], *points[-1], "#1E1A2C", "#2A2640", "#3E3862"),
        )
        for k in range(nombre(46)):
            i = alea.randint(0, len(axe) - 2)
            (x, y), (xb, yb) = axe[i], axe[i + 1]
            w = largeurs[0] + (largeurs[-1] - largeurs[0]) * i / len(axe)
            d = alea.uniform(-0.9, 0.9) * w
            n = math.hypot(xb - x, yb - y) or 1
            px, py = x - (yb - y) / n * d, y + (xb - x) / n * d
            courbe(
                px,
                py,
                px + 0.3 * d,
                py + 0.5,
                px + 0.35 * d,
                py + 1.5,
                rgba(alea.choice(("#4A4472", "#1A1626", "#6E669E")), 190),
                0.24,
            )

    def plastron(alea, e=1.0):
        """V clair du poitrail, aux bords duveteux."""
        creme = "#FFEBC2"
        v = trace(
            (-7.0, -27.0),
            (-4.4, -22.4, 0, -20.6),
            (4.4, -22.4, 7.0, -27.0),
            (6.6, -21.8, 0, -16.8),
            (-6.6, -21.8, -7.0, -27.0),
        )
        remplir(v, degrade(0, -27, 0, -17, "#FFF6DC", creme, "#F2C88E"))
        for k in range(nombre(60)):
            t = alea.uniform(-1, 1)
            x, y = 6.6 * t, -20.0 - 6.2 * abs(t) ** 1.5 + alea.uniform(-0.8, 2.2) * (
                1 - 0.7 * abs(t)
            )
            courbe(
                x,
                y,
                x - 0.3 * t,
                y + 0.7,
                x - 0.6 * t,
                y + 1.6,
                rgba(alea.choice(("#FFFFFF", creme, "#E2B27E")), 200),
                0.24,
            )

    def ourse(x, y, e):
        alea = random.Random(1010)
        with repere(x, y, e):
            halo(0, 0.4, 17, 2.2, "#120828", 230)
            for s in (-1, 1):  # pattes arrière
                touffe(6.0 * s, -5.0, 5.0, 6.0, 20, 1.0, "#1E1A2C", alea)
                remplir(
                    trace(
                        (2.0 * s, -1.6),
                        (2.2 * s, -4.4, 6.6 * s, -4.6),
                        (11.6 * s, -4.2, 11.8 * s, -1.0),
                        (11.6 * s, 0.8, 7.0 * s, 0.8),
                        (2.2 * s, 0.9, 2.0 * s, -1.6),
                    ),
                    degrade(0, -4, 0, 1, "#3A3456", "#1A1626"),
                )
                for k in range(4):
                    ligne(
                        (4.0 + 2.1 * k) * s,
                        -0.4,
                        (4.1 + 2.2 * k) * s,
                        0.9,
                        "#D8C8B2",
                        0.42,
                    )
            corps = trace(
                (-6.4, -28.6),
                (-10.6, -25.0, -11.0, -16.0),
                (-12.6, -9.0, -10.4, -3.4),
                (-6.0, -0.6, 0, -0.8),
                (6.0, -0.6, 10.4, -3.4),
                (12.6, -9.0, 11.0, -16.0),
                (10.6, -25.0, 6.4, -28.6),
                (0, -31, -6.4, -28.6),
            )
            touffe(0, -11.0, 11.2, 9.6, 40, 1.3, "#1E1A2C", alea)
            remplir(corps, radial(-1, -17, 17, "#3E3862", "#2A2640", "#1A1626"))
            meches(
                0, -12.0, 10.6, 10.4, 230, 1.8, ("#4A4472", "#14101E", "#6E669E"), alea
            )
            plastron(alea)
            for s in (-1, 1):  # bras levés vers le cerceau
                touffe(8.6 * s, -25.4, 3.6, 3.8, 18, 1.0, "#26223A", alea)
                patte(
                    [
                        (8.4 * s, -23.6),
                        (11.8 * s, -30.0),
                        (11.2 * s, -37.0),
                        (8.6 * s, -42.6),
                    ],
                    (3.7, 3.4, 3.0, 2.6),
                    alea,
                )
                courbe(
                    14.6 * s,
                    -35.0,
                    14.0 * s,
                    -39.0,
                    11.4 * s,
                    -42.6,
                    rgba("#FFB26E", 210),
                    0.36,
                )
            tete_d_ours(0, -33.6, 1.0, 0, alea, True)

    def pattes_sur_cerceau(x, y, e):
        with repere(x, y, e):
            for s in (-1, 1):
                ovale(
                    8.4 * s,
                    -43.6,
                    2.7,
                    2.3,
                    degrade(0, -46, 0, -41, "#5E4E6E", "#1E1A2C"),
                )
                for k in range(4):
                    ligne(
                        (7.0 + 0.95 * k) * s,
                        -45.2,
                        (6.9 + 0.95 * k) * s,
                        -46.8,
                        "#F2DCC2",
                        0.4,
                    )

    def ourson(x, y, e):
        """Le petit, assis, son thé aux perles entre les pattes."""
        alea = random.Random(2020)
        with repere(x, y, e):
            halo(0, 0.6, 15, 2.0, "#120828", 220)
            touffe(
                0,
                -9.6,
                9.4,
                9.8,
                36,
                1.2,
                radial(-1, -13, 14, "#3E3862", "#2A2640", "#1A1626"),
                alea,
            )
            meches(0, -10, 8.8, 9.0, 130, 1.6, ("#4A4472", "#14101E", "#6E669E"), alea)
            with repere(0, 8.2, 0.95):
                plastron(alea)
            for s in (-1, 1):  # plantes de pied vers nous
                touffe(8.0 * s, -3.0, 3.9, 3.9, 18, 0.7, "#26223A", alea)
                ovale(8.1 * s, -2.4, 2.0, 1.8, "#8E6E72")
                for k in (-1, 0, 1):
                    ovale(
                        (8.1 + 1.45 * k) * s, -5.0 + 0.4 * abs(k), 0.7, 0.75, "#8E6E72"
                    )
            tete_d_ours(0, -21.6, 0.98, -5, alea, False)
            # Gobelet : thé au lait, perles de tapioca, large paille
            ligne(0.2, -8.0, 1.0, -17.4, "#F2508E", 1.0)
            ligne(-0.05, -8.0, 0.75, -17.2, "#FFB2CE", 0.3)
            gobelet = trace(
                (-3.9, -10.6), (3.9, -10.6), (2.9, 0.2), (0, 0.9, -2.9, 0.2)
            )
            remplir(gobelet, degrade(-4, 0, 4, 0, "#F6D8AE", "#E2AE76", "#B27A4E"))
            with decoupe(gobelet):
                for k in range(26):
                    ovale(
                        alea.uniform(-3.0, 3.0),
                        alea.uniform(-3.0, 0.2),
                        0.62,
                        0.62,
                        alea.choice(("#2E1420", "#4E2430")),
                    )
                remplir(rect(-5, -11, 10, 1.7), "#FFF6E6")
                ligne(-2.7, -9.4, -2.1, -0.6, rgba("#FFFFFF", 170), 0.6)
            ovale(0, -10.6, 4.3, 0.95, "#FFFFFF")
            ovale(0, -10.7, 3.7, 0.65, "#FFDCE8")
            ligne(0.4, -10.7, 0.6, -13.0, "#F2508E", 1.0)
            for s in (-1, 1):
                touffe(7.4 * s, -13.0, 3.0, 3.2, 16, 0.9, "#26223A", alea)
                patte(
                    [(8.0 * s, -13.4), (8.6 * s, -8.2), (3.8 * s, -5.4)],
                    (2.7, 2.4, 1.9),
                    alea,
                )
                ovale(3.7 * s, -5.5, 1.9, 1.7, "#2E2A44")
                for k in range(3):
                    ligne(
                        (2.5 - 0.1 * k) * s,
                        -6.4 + 0.9 * k,
                        (1.5 - 0.1 * k) * s,
                        -6.3 + 0.9 * k,
                        "#F2DCC2",
                        0.32,
                    )

    # 1.6 -- Pie bleue et prunier ----------------------------------------------

    def pie_bleue(x, y, e, angle):
        """Pie bleue de Taïwan : tête noire, bec rouge, très longue queue étagée."""
        bleu, clair, nuit, noir, rouge = (
            "#2A56D2",
            "#6E9EFF",
            "#16287E",
            "#14121E",
            "#F2342E",
        )
        with repere(x, y, e, angle):
            for k, (l, c) in enumerate(
                ((21, bleu), (18.6, nuit), (16.0, bleu), (13.0, nuit))
            ):  # queue
                plume(-4.0, 0.9 + 0.2 * k, 158 - 3.0 * k, l, 1.0, c)
                with repere(-4.0, 0.9 + 0.2 * k, 1, 158 - 3.0 * k):
                    ovale(l - 0.9, 0, 1.1, 0.62, "#FFFFFF")
                    ovale(l - 2.3, 0, 0.8, 0.72, noir)
            for d in (0, 1.6):  # pattes
                ligne(0.6 + d, 3.0, 0.8 + d, 5.2, rouge, 0.5)
                ligne(0.0 + d, 5.3, 1.9 + d, 5.3, rouge, 0.5)
            corps = trace(
                (6.0, -3.0),
                (4.6, 3.0, 0.4, 3.6),
                (-3.6, 3.4, -6.4, 0.4),
                (-4.4, -2.0, -0.4, -3.4),
                (2.6, -4.6, 4.0, -5.8),
                (6.2, -6.0, 6.0, -3.0),
            )
            remplir(corps, degrade(0, -4, 0, 4, bleu, "#3E72E8", "#B2CCFF"))
            tete = trace(
                (1.4, -3.4),
                (1.2, -7.4, 4.4, -7.6),
                (7.2, -7.6, 7.4, -5.2),
                (7.2, -2.2, 5.0, 0.6),
                (2.8, 0.4, 1.4, -3.4),
            )
            remplir(tete, degrade(2, -7, 6, 0, "#3E3A5E", noir))
            remplir(
                trace((7.0, -6.3), (9.0, -6.4, 10.2, -4.6), (8.6, -4.5, 7.1, -4.1)),
                degrade(7, 0, 10, 0, rouge, "#FF7A4E"),
            )
            ligne(7.2, -5.1, 9.8, -4.8, "#8E1420", 0.16)
            oeil(5.4, -5.7, 0.62, "#FFD23E", "#0E0C16")
            aile = trace(
                (2.6, -2.8),
                (1.8, 1.6, -3.0, 1.8),
                (-7.6, 1.6, -9.6, 0.6),
                (-5.0, -1.6, -1.4, -3.2),
                (1.0, -4.0, 2.6, -2.8),
            )
            remplir(aile, degrade(0, -3, -6, 2, clair, bleu, nuit))
            for k in range(6):
                courbe(
                    1.6 - 1.2 * k,
                    -2.2 + 0.2 * k,
                    0.6 - 1.3 * k,
                    0.4,
                    -2.6 - 1.2 * k,
                    1.3 - 0.1 * k,
                    rgba("#C2D8FF", 190),
                    0.2,
                )

    def prunier():
        """Rameau de prunier en fleurs, fleur nationale."""
        alea = random.Random(5)
        sombre, moyen, clair = "#2E1A2E", "#5E3A4A", "#A87A72"
        branche(
            [(103, 13.6), (95, 9.6), (88.4, 10.0), (80, 5.4), (72.6, 5.8)],
            (1.3, 1.0, 0.7, 0.45, 0.14),
            sombre,
            moyen,
            clair,
        )
        branche(
            [(95, 9.8), (91.4, 4.6), (85.4, 1.2)],
            (0.7, 0.45, 0.14),
            sombre,
            moyen,
            clair,
            2,
        )
        branche(
            [(99, 11.6), (95.4, 17.0), (90.2, 19.4)],
            (0.7, 0.45, 0.14),
            sombre,
            moyen,
            clair,
            3,
        )
        for x, y in (
            (73.4, 4.6),
            (77.4, 6.6),
            (81.4, 3.8),
            (84.6, 8.6),
            (88.0, 8.0),
            (86.4, 0.8),
            (90.2, 3.0),
            (92.6, 8.0),
            (95.6, 5.4),
            (97.0, 11.6),
            (92.0, 18.4),
            (95.6, 15.0),
            (99.4, 15.4),
            (99.2, 7.6),
            (94.0, 1.0),
        ):
            r = alea.uniform(1.5, 2.2)
            a = alea.uniform(0, 72)
            corolle(x, y, r, 5, a, "#FFFFFF", "#FFB2C8", 0.62)
            for k in range(5):
                t = math.radians(a + 36 + 72 * k)
                ligne(
                    x,
                    y,
                    x + 0.44 * r * math.cos(t),
                    y + 0.44 * r * math.sin(t),
                    "#E2386E",
                    0.13,
                )
                ovale(
                    x + 0.5 * r * math.cos(t),
                    y + 0.5 * r * math.sin(t),
                    0.17,
                    0.17,
                    "#FFE27E",
                )
        for x, y in ((71.6, 6.0), (79.0, 4.4), (89.0, 20.0), (84.0, 0.6)):
            ovale(x, y, 0.62, 0.7, "#F27E9E")

    # 1.7 -- Frise et drapeau --------------------------------------------------

    def frise():
        """Cotonnade hakka : grandes pivoines roses sur fond rouge."""
        remplir(rect(-1, 93.6, 102, 8), degrade(0, 93, 0, 100, "#E2243E", "#B2142E"))
        remplir(rect(-1, 93.0, 102, 0.9), "#FFD25E")
        for i in range(10):
            x = 1.0 + 11.0 * i
            for a in (20, 160, -24, 204):
                feuille(
                    x + 1.6 * math.cos(math.radians(a)),
                    97.2 + 1.6 * math.sin(math.radians(a)),
                    a,
                    3.4,
                    1.0,
                    ("#1E8E6E", "#2E6EC2")[a % 3 == 0],
                    "#BEF2C2",
                )
            for r, n, a, c1, c2 in (
                (2.9, 8, 0, "#FFC2D8", "#F2609E"),
                (2.0, 7, 20, "#FFE2EC", "#F27EB2"),
                (1.1, 6, 40, "#FFFFFF", "#FF9EC2"),
            ):
                corolle(x, 97.2, r, n, a, c1, c2, 0.52)
            ovale(x, 97.2, 0.42, 0.42, "#FFD23E")
            corolle(x + 5.5, 96.0, 1.15, 5, 10, "#FFFFFF", "#FFE27E", 0.62)
            corolle(x + 5.5, 98.7, 1.15, 5, 46, "#8EC2FF", "#FFFFFF", 0.62)

    def drapeau():
        l, h = 21.0, 14.0
        with cadre_drapeau(l, h):
            remplir(rect(0, 0, l, h), "#FE0000")
            remplir(rect(0, 0, l / 2, h / 2), "#000095")
            remplir(etoile(l / 4, h / 4, 0.1875 * h, 0.55, 12), "#FFFFFF")
            ovale(l / 4, h / 4, 0.1125 * h, 0.1125 * h, "#000095")
            ovale(l / 4, h / 4, 0.09375 * h, 0.09375 * h, "#FFFFFF")

    # 1.8 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        collines()
        taipei_101(53.6, 52.0, 0.82)
        lacher()
        rue()
        voie()
        train(40.0, 63.4, 0.92)
        guirlande(23.0, 36.0, 62.0, 34.0, 6, 5.0, 0.72)
        for x, y, e, haut, bas in (
            (29.4, 66.6, 1.3, "#F2508E", "#2E3A7E"),
            (31.8, 65.4, 1.2, "#3EB2A2", "#4E2E5E"),
            (53.4, 66.0, 1.25, "#FFC23E", "#2E3A7E"),
        ):
            passant(x, y, e, haut, bas, "#F2C2A2", "#1E1218")
        pie_bleue(13.4, 37.3, 0.86, 0)
        grande_lanterne(75.0, 53.4, 1.05)
        ourse(75.0, 91.8, 0.93)
        pattes_sur_cerceau(75.0, 91.8, 0.93)
        ourson(17.4, 91.6, 0.9)
        prunier()
        frise()
        assombrir_bords("#0E0A32", 110)
        drapeau()
    finally:
        painter.restore()
