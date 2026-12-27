################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.232 – Tadjikistan                                                        #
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


def draw_tajikistan_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    Printemps au pied du Pamir : le pic Ismoil Somoni domine l'eau turquoise de
    l'Iskanderkoul et les tours de brique de la forteresse d'Hissar. Une
    danseuse en robe d'atlas soyeux tournoie, un léopard des neiges veille sur
    son rocher et les tulipes sauvages rougissent la prairie, bordée d'une
    broderie suzani.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (28.0, 21.0)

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

    # 1.2 -- Ciel et Pamir -----------------------------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 58),
            degrade(0, 0, 0, 54, "#0F46A0", "#2F86D9", "#9CD2EE", "#EAF4E9", "#FFEFCE"),
        )
        halo(*SOLEIL, 50, 36, "#FFFBE2", 235)
        rayons(*SOLEIL, 28, 112, "#FFFFFF", 32)
        ovale(*SOLEIL, 4.6, 4.6, "#FFFFF4")
        alea = random.Random(7495)
        for x, y, l, h in ((39, 9, 9, 2.8), (92, 15, 10, 3.4), (8, 31, 8, 2.4)):
            nuage(x, y, l, h, "#FFFFFF", "#FFF7EA", "#9CBCE4", alea, 30)

    def pamir():
        alea = random.Random(23)
        montagne(
            [
                (-6, 42),
                (5, 34),
                (12, 38),
                (22, 30),
                (30, 36),
                (37, 31),
                (45, 32),
                (54, 21),
                (59, 22.4),
                (66, 12),
                (74, 23),
                (82, 18.6),
                (90, 30),
                (97, 24),
                (107, 33),
            ],
            60,
            "#A9B4D2",
            "#6E80B8",
            alea,
            ("#FFFFFF", "#A9C2F2"),
            40,
            1.0,
        )
        brume(42, 14, "#EAF2F4", 140)
        for sommets, jour, ombre in (
            (
                [(-6, 48), (6, 40), (16, 46), (28, 39), (38, 48), (46, 51)],
                "#C9A07E",
                "#7E6A86",
            ),
            (
                [(52, 52), (62, 44), (70, 47), (80, 38), (90, 45), (98, 39), (108, 46)],
                "#D2A884",
                "#86688A",
            ),
        ):
            montagne(sommets, 60, jour, ombre, alea, None, 0, 0.8)
        brume(50, 9, "#FFF3DA", 140)

    def lac():
        """Iskanderkoul, le lac d'Alexandre."""
        alea = random.Random(2195)
        rive = trace(
            (-2, 54), (20, 51.6, 44, 53), (74, 54.4, 102, 51.6), (102, 80), (-2, 80)
        )
        remplir(rive, degrade(0, 52, 0, 76, "#B4C46A", "#6EA454", "#3E7E48"))
        eau = trace(
            (40, 56),
            (52, 53.4, 70, 54),
            (88, 54.4, 102, 53.4),
            (102, 64),
            (84, 66.6, 64, 65),
            (46, 63, 40, 56),
        )
        halo(72, 60, 36, 9, "#FFF3D0", 110)
        remplir(eau, degrade(0, 53, 0, 66, "#A9F2E4", "#3EC9CC", "#169CB9", "#0F749E"))
        with decoupe(eau):
            for x, h, c in (
                (66, 9, "#FFFFFF"),
                (82, 6, "#FFFFFF"),
                (54, 5, "#E9F4FF"),
            ):  # reflet des cimes
                remplir(trace((x - 7, 53), (x, 53 + h), (x + 7, 53)), rgba(c, 90))
            vagues(54, 66, ("#FFFFFF", "#D9FFF6", "#0F6E96"), alea, 130, 40, 101)
        for i in range(24):  # genévriers et peupliers
            x = 41 + i * 2.7
            y = 54.0 + 0.6 * math.sin(i) if i % 2 else 65.4 + 0.8 * math.sin(i * 1.3)
            h = alea.uniform(2.0, 4.4) * (1 if i % 2 else 1.2)
            remplir(
                trace(
                    (x - h * 0.16, y),
                    (x - h * 0.24, y - h * 0.6, x, y - h),
                    (x + h * 0.24, y - h * 0.6, x + h * 0.16, y),
                ),
                degrade(x - h * 0.2, 0, x + h * 0.2, 0, "#1F5A46", "#5E9E5A"),
            )

    # 1.3 -- Forteresse d'Hissar -----------------------------------------------

    def forteresse(x, base, e):
        brique = ("#9A6248", "#D99E6E", "#FFD9A4")
        with repere(x, base, e):
            halo(0, 0.6, 27, 1.8, "#2E4A34", 170)
            alea = random.Random(1865)
            for s in (-1, 1):  # courtines crénelées
                mur = trace((s * 10, 0), (s * 10, -8.6), (s * 27, -7.4), (s * 27, 0))
                moellons(
                    mur,
                    (min(s * 10, s * 27), -9, max(s * 10, s * 27), 0),
                    1.5,
                    0.6,
                    ("#D9A272", "#C98E60", "#E9B988", "#B97E56"),
                    "#8E5A44",
                    11 + s,
                )
                for k in range(8):
                    remplir(
                        trace(
                            (s * (10.8 + k * 2.1), -8.4),
                            (s * (10.8 + k * 2.1), -10.2),
                            (s * (11.4 + k * 2.1), -10.9),
                            (s * (12.0 + k * 2.1), -10.2),
                            (s * (12.0 + k * 2.1), -8.2),
                        ),
                        "#F2C692",
                    )
            # Porche monumental
            porche = rect(-6.4, -19, 12.8, 19)
            remplir(porche, degrade(-6.4, 0, 6.4, 0, *brique))
            with decoupe(porche):
                for k in range(32):
                    ligne(-6.4, -k * 0.6, 6.4, -k * 0.6, rgba("#7E4A3A", 90), 0.1)
            trait(
                trace(
                    (-5.4, -0.2), (-5.4, -17.8), (5.4, -17.8), (5.4, -0.2), ferme=False
                ),
                "#1F8EA8",
                0.5,
            )
            for l, c in ((4.4, "#FFE4B4"), (3.9, "#B4744E"), (2.7, "#5E3436")):
                remplir(
                    trace(
                        (-l, 0),
                        (-l, -8.6),
                        (-l, -11.4, 0, -10.0 - l * 1.3),
                        (l, -11.4, l, -8.6),
                        (l, 0),
                    ),
                    c,
                )
            for k in range(4):
                courbe(
                    -3.9 + k * 0.3,
                    -8.8 - k * 0.5,
                    0,
                    -13 - k * 0.5,
                    3.9 - k * 0.3,
                    -8.8 - k * 0.5,
                    rgba("#FFE4B4", 150),
                    0.17,
                )
            remplir(
                trace((-2.1, 0), (-2.1, -6.4), (0, -8.4), (2.1, -6.4), (2.1, 0)),
                degrade(0, -8, 0, 0, "#7E4A3A", "#4A2A30"),
            )
            ligne(0, 0, 0, -8, "#2E1820", 0.17)
            for k in range(11):
                remplir(
                    trace(
                        (-5.2 + k, -16.6),
                        (-4.7 + k, -17.2),
                        (-4.2 + k, -16.6),
                        (-4.7 + k, -16.0),
                    ),
                    ("#2FB4C4", "#FFFFFF")[k % 2],
                )
            for k in range(7):
                remplir(rect(-6.2 + k * 1.86, -20.4, 1.2, 1.6), "#F2C692")
            for s in (-1, 1):  # grosses tours rondes
                tx = s * 10.6
                fut = trace(
                    (tx - 5.0, 0), (tx - 4.3, -20.6), (tx + 4.3, -20.6), (tx + 5.0, 0)
                )
                remplir(fut, degrade(tx - 5, 0, tx + 5, 0, *brique, "#C98E60"))
                with decoupe(fut):
                    for k in range(34):
                        courbe(
                            tx - 5,
                            -k * 0.62,
                            tx,
                            -k * 0.62 + 0.6,
                            tx + 5,
                            -k * 0.62,
                            rgba("#7E4A3A", 90),
                            0.1,
                        )
                    for yb in (-6, -12):
                        for k in range(9):
                            px = tx - 4.8 + k * 1.2
                            remplir(
                                trace(
                                    (px, yb),
                                    (px + 0.55, yb - 0.8),
                                    (px + 1.1, yb),
                                    (px + 0.55, yb + 0.8),
                                ),
                                "#8E5440",
                            )
                    for k in range(5):
                        px = tx - 3.4 + k * 1.7
                        remplir(
                            trace(
                                (px - 0.45, -15.6),
                                (px - 0.45, -17.4),
                                (px, -18.2),
                                (px + 0.45, -17.4),
                                (px + 0.45, -15.6),
                            ),
                            "#5E3436",
                        )
                remplir(rect(tx - 4.7, -21.2, 9.4, 1.0), "#FFE4B4")
                for k in range(6):
                    remplir(
                        trace(
                            (tx - 4.4 + k * 1.6, -21.0),
                            (tx - 4.4 + k * 1.6, -22.8),
                            (tx - 3.9 + k * 1.6, -23.5),
                            (tx - 3.4 + k * 1.6, -22.8),
                            (tx - 3.4 + k * 1.6, -21.0),
                        ),
                        degrade(tx - 4, 0, tx + 4, 0, "#C98E60", "#FFD9A4"),
                    )

    def prairie():
        alea = random.Random(31)
        pts = lisser([(-3, 70), (16, 67.6), (36, 69), (56, 71), (78, 70), (103, 67)], 8)
        remplir(
            trace(*pts, (103, 102), (-3, 102)),
            degrade(0, 68, 0, 96, "#A9D062", "#5EA04E", "#2A6A46"),
        )
        remplir(
            trace((18.4, 67), (23.6, 67), (34, 84), (52, 102), (22, 102), (24, 84)),
            degrade(0, 67, 0, 98, "#F2D9B0", "#D9B486"),
        )
        herbes(330, (-1, 70, 101, 95), 2.4, ("#D9EC8A", "#8EC45A", "#2F7A48"), alea)
        for x, y, e, c in (
            (21.4, 70.4, 0.62, "#C8323A"),
            (24.4, 72.6, 0.74, "#2F62B4"),
            (19.6, 73.0, 0.72, "#E9A22E"),
        ):
            passant(x, y, e, c, "#3E3A5E", "#D9A07E", "#1F3A2E", c == "#E9A22E")

    def tulipe(x, y, r, pied):
        courbe(x, y, x + 0.5, (y + pied) / 2, x, pied, "#4E8E46", 0.36)
        for a in (-116, -64):
            feuille(x, pied, a, (pied - y) * 0.78, 1.2, "#4E9A50", "#B4DC82")
        for s, c in ((0, "#A8121E"), (-1, "#E2262E"), (1, "#D01A28")):
            remplir(
                trace(
                    (x, y + r * 0.1),
                    (
                        x + s * r * 0.95 - r * 0.3 * (s == 0),
                        y - r * 0.5,
                        x + s * r * 0.62,
                        y - r * 1.9,
                    ),
                    (
                        x + r * 0.5 * (s == 0) + s * r * 0.05,
                        y - r * 1.1,
                        x,
                        y + r * 0.1,
                    ),
                ),
                c,
            )
        remplir(
            trace(
                (x - r * 0.62, y - r * 0.6),
                (x - r * 0.4, y + r * 0.3, x, y + r * 0.3),
                (x + r * 0.4, y + r * 0.3, x + r * 0.62, y - r * 0.6),
                (x + r * 0.2, y - r * 1.2, x, y - r * 1.75),
                (x - r * 0.2, y - r * 1.2, x - r * 0.62, y - r * 0.6),
            ),
            degrade(x - r * 0.6, 0, x + r * 0.6, 0, "#FF6A5A", "#F2303A", "#C8141E"),
        )
        ovale(x, y + r * 0.16, r * 0.32, r * 0.16, "#FFC83E")

    # 1.4 -- Danseuse en atlas -------------------------------------------------

    def danseuse(x, y, e):
        soie = ("#E2263E", "#FFC82E", "#1F9A6A", "#FFFFFF", "#2F5EC8", "#F27A2E")
        with repere(x, y, e):
            halo(0.6, 0.5, 9.6, 1.4, "#1E3A2E", 190)
            for px in (-1.4, 1.8):
                remplir(
                    trace(
                        (px - 1.0, 0.2),
                        (px - 0.8, -1.4),
                        (px + 0.8, -1.4),
                        (px + 1.5, 0.4),
                    ),
                    "#C8323A",
                )
            # Robe tournoyante aux motifs ikat
            robe = trace(
                (-2.4, -17.6),
                (-4.0, -11, -9.6, -3.6),
                (-7.0, -1.4, -3.8, -2.0),
                (0, 0.4, 3.6, -1.6),
                (7.4, 0, 10.6, -4.0),
                (4.6, -11, 2.4, -17.6),
            )
            remplir(robe, "#E2263E")
            with decoupe(robe):
                for k in range(9):  # langues de couleur, bords fondus
                    a = 128 - 9.6 * k
                    dx, dy = math.cos(math.radians(a)), math.sin(math.radians(a))
                    c = soie[k % 6]
                    bande = trace(
                        (0, -20),
                        (dx * 9 - 0.4, -20 + dy * 9, dx * 23 - 1.0, -20 + dy * 21),
                        (dx * 23 + 1.7, -20 + dy * 21),
                        (dx * 9 + 0.6, -20 + dy * 9, 0, -20),
                    )
                    remplir(bande, c)
                    for q in range(4):
                        px, py = dx * (8 + q * 3.8), -20 + dy * (8 + q * 3.6)
                        losange = trace(
                            (px - 1.3, py),
                            (px, py - 1.1),
                            (px + 1.3, py),
                            (px, py + 1.1),
                        )
                        remplir(losange, soie[(k + q + 2) % 6])
                        remplir(
                            trace(
                                (px - 0.6, py),
                                (px, py - 0.5),
                                (px + 0.6, py),
                                (px, py + 0.5),
                            ),
                            "#1E1A2E" if q % 2 else "#FFFFFF",
                        )
                for s in (-1, 1):
                    courbe(
                        s * 1.2, -17, s * 3.4, -9, s * 6.0, -1, rgba("#3A0E2A", 90), 0.7
                    )
            trait(
                trace(
                    (-9.6, -3.6),
                    (-7.0, -1.4, -3.8, -2.0),
                    (0, 0.4, 3.6, -1.6),
                    (7.4, 0, 10.6, -4.0),
                    ferme=False,
                ),
                "#FFC82E",
                0.46,
            )
            # Gilet, bras levés
            for pts, c in (
                ([(-2.2, -21.6), (-6.6, -23.6), (-7.4, -29.0)], "#1F9A6A"),
                ([(2.2, -21.6), (6.6, -20.6), (10.2, -23.6)], "#E2263E"),
            ):
                axe = lisser(pts, 7)
                manche = ruban(axe, (2.0, 2.0, 1.5))
                remplir(manche, c)
                with decoupe(manche):
                    for q in range(6):
                        px, py = axe[min(len(axe) - 1, 2 + q * 2)]
                        ovale(px, py, 0.6, 0.6, soie[(q + 1) % 6])
                hx, hy = pts[2]
                ovale(hx, hy - 0.2, 0.75, 0.8, "#EDBE98")
                for k in (-0.5, 0, 0.5):
                    courbe(
                        hx,
                        hy - 0.6,
                        hx + k,
                        hy - 1.4,
                        hx + k * 1.7,
                        hy - 1.9,
                        "#EDBE98",
                        0.32,
                    )
            remplir(
                trace(
                    (-2.6, -23.2), (0, -24.2, 2.6, -23.2), (2.5, -17.4), (-2.5, -17.4)
                ),
                degrade(-2.6, 0, 2.6, 0, "#7E1430", "#C81E3E"),
            )
            for k in range(5):
                ovale(0, -22.6 + k * 1.1, 0.26, 0.26, "#FFD98A")
            trait(
                trace((-2.4, -23), (-1.2, -20, -1.6, -17.5), ferme=False),
                "#FFD23E",
                0.34,
            )
            trait(
                trace((2.4, -23), (1.2, -20, 1.6, -17.5), ferme=False), "#FFD23E", 0.34
            )
            # Longues tresses, visage et toki
            for pts in (
                [(-1.6, -26), (-6.0, -21), (-10, -15.6)],
                [(-1.4, -25), (-4.6, -18.6), (-8.6, -11.4)],
                [(1.7, -26), (4.4, -20.6), (5.4, -13.4)],
            ):
                axe = lisser(pts, 8)
                for k in range(0, len(axe) - 1, 1):
                    ovale(*axe[k], 0.52, 0.62, ("#1E1218", "#3A2430")[k % 2])
                ovale(*axe[-1], 0.5, 0.7, "#FFC82E")
            ovale(0, -27, 2.15, 2.6, "#F2C8A4")
            halo(0.8, -26.4, 1.3, 1.6, "#FFE2C9", 140)
            remplir(
                trace(
                    (-2.2, -27.0),
                    (-2.4, -30.2, 0, -30.2),
                    (2.4, -30.2, 2.2, -27.0),
                    (1.2, -28.6, 0, -28.8),
                    (-1.2, -28.6, -2.2, -27.0),
                ),
                "#1E1218",
            )
            toki = trace(
                (-2.2, -29.0),
                (-1.9, -31.8),
                (1.9, -31.8),
                (2.2, -29.0),
                (0, -28.2, -2.2, -29.0),
            )
            remplir(toki, degrade(-2, 0, 2, 0, "#8E1230", "#E2263E"))
            for k in range(5):
                ovale(-1.5 + k * 0.75, -30.2, 0.3, 0.36, ("#FFFFFF", "#FFC82E")[k % 2])
            ligne(-2.1, -29.2, 2.1, -29.2, "#FFD98A", 0.3)
            for s in (-0.8, 0.8):
                ovale(s, -27.1, 0.27, 0.21, "#241418")
                courbe(s - 0.52, -27.8, s, -28.2, s + 0.52, -27.8, "#241418", 0.2)
                halo(s * 1.5, -26.0, 0.6, 0.45, "#F2806E", 140)
                ovale(s * 2.7, -25.8, 0.26, 0.5, "#FFD23E")
            courbe(-0.7, -25.6, 0, -24.9, 0.7, -25.6, "#C8323A", 0.34)

    # 1.5 -- Léopard des neiges ------------------------------------------------

    def leopard(x, y, e):
        clair, gris, sombre = "#FFFBF2", "#D2CAC9", "#8E8894"
        alea = random.Random(19)

        def rosettes(zones):
            for cx, cy, r in zones:
                if detail:
                    for k in range(5):
                        a = k * 1.257 + cx
                        ovale(
                            cx + r * 0.72 * math.cos(a),
                            cy + r * 0.6 * math.sin(a),
                            r * 0.4,
                            r * 0.3,
                            "#3A3444",
                        )
                    ovale(cx, cy, r * 0.36, r * 0.3, "#A89C9E")
                else:
                    ovale(cx, cy, r * 0.8, r * 0.66, "#4A4454")

        with repere(x, y, e):
            # Longue queue en panache
            queue = lisser(
                [(13, -13), (20, -13.6), (24, -8), (20.6, -2.6), (14.6, -1.4)], 9
            )
            larg = (3.0, 3.6, 4.2, 4.0, 2.4)
            remplir(ruban(queue, larg), degrade(0, -15, 0, 0, clair, gris, sombre))
            with decoupe(ruban(queue, larg)):
                for k in range(3, len(queue) - 1, 4):
                    px, py = queue[k]
                    ovale(px, py, 1.1, 1.5, "#4A4454")
                    ovale(px, py, 0.5, 0.8, "#A89C9E")
            pelage(queue, 2.0, 1.3, 0.3, 0.6, ("#FFFFFF", sombre), 0.12, 3, 90)
            for pts, l in (
                ([(9.0, -9), (10.6, -5), (8.0, -0.6)], (5.0, 2.6, 2.0)),
                ([(-6.4, -9), (-5.4, -4.6), (-6.4, -0.6)], (3.8, 2.6, 2.1)),
            ):
                remplir(ruban(lisser(pts, 6), l), sombre)
                ovale(pts[2][0] - 0.9, -0.2, 1.9, 0.9, "#A8A0A8")
            corps = trace(
                (-10.4, -12.6),
                (-10.0, -17.6, -4.4, -17.4),
                (2.6, -15.8, 8.4, -17.6),
                (14.4, -18.0, 15.0, -11.8),
                (14.6, -7.6, 9.4, -7.4),
                (2, -6.4, -5.4, -6.0),
                (-10, -6.4, -10.4, -12.6),
            )
            remplir(corps, degrade(0, -18, 0, -6, clair, gris, "#B4AAB0", clair))
            with decoupe(corps):
                pelage(
                    [(-9, -12), (0, -12), (14, -12)],
                    5.4,
                    1.0,
                    1,
                    0.3,
                    ("#FFFFFF", "#BDB4B8", "#E9E2DE"),
                    0.12,
                    4,
                    260,
                )
                rosettes(
                    [
                        (
                            -6.0 + i * 3.4 + 1.7 * (j % 2),
                            -15.4 + j * 3.0,
                            alea.uniform(1.05, 1.25),
                        )
                        for j in range(3)
                        for i in range(6)
                    ]
                )
            for pts, l, taches in (
                (
                    [(9.4, -15.6), (11.6, -11.4), (13.6, -6), (11.6, -0.6)],
                    (1.0, 7.4, 3.6, 2.4),
                    ((11.0, -9.6), (13.0, -7.4), (12.6, -4.6), (11.6, -2.8)),
                ),
                (
                    [(-8.6, -13), (-8.6, -10), (-9.0, -5.6), (-9.6, -0.6)],
                    (3.0, 4.6, 3.1, 2.5),
                    ((-8.4, -8.2), (-9.4, -6.0), (-9.0, -3.8), (-9.8, -2.2)),
                ),
            ):
                patte = ruban(lisser(pts, 7), l)
                remplir(patte, degrade(0, pts[0][1], 0, 0, "#DED6D4", clair))
                with decoupe(patte):
                    rosettes([(px, py, 0.85) for px, py in taches])
                px = pts[3][0]
                remplir(
                    trace(
                        (px - 3.0, 0.4),
                        (px - 3.2, -1.7, px - 0.6, -1.9),
                        (px + 1.3, -1.6, px + 1.2, 0.4),
                    ),
                    clair,
                )
                for k in range(3):
                    ligne(
                        px - 2.4 + k * 0.85,
                        -0.7,
                        px - 2.4 + k * 0.85,
                        0.3,
                        "#6E6474",
                        0.17,
                    )
            # Encolure et tête de trois quarts
            encolure = trace(
                (-6.4, -18.4),
                (-9.4, -22, -14, -21),
                (-19, -16, -15.4, -10.4),
                (-11, -6.6, -6.6, -8.6),
                (-3.6, -13, -6.4, -18.4),
            )
            remplir(encolure, degrade(-16, 0, -4, 0, clair, gris))
            pelage(
                [(-7, -15), (-9.4, -12), (-12, -9.6)],
                2.0,
                1.1,
                -0.1,
                1,
                ("#FFFFFF", "#C4BBBC"),
                0.15,
                6,
                110,
            )
            for px, a in ((-17.6, -1), (-9.0, 1)):
                ovale(px, -22.4, 1.9, 1.8, sombre)
                ovale(px, -22.2, 1.2, 1.15, "#3A3444")
                ovale(px + 0.2 * a, -21.9, 0.7, 0.75, "#E2C4BC")
            tete = trace(
                (-19.4, -18),
                (-19.2, -22.8, -13.3, -23.0),
                (-7.4, -22.8, -7.2, -18),
                (-7.0, -14.6, -10, -12.8),
                (-13.3, -11.2, -16.6, -12.8),
                (-19.6, -14.6, -19.4, -18),
            )
            remplir(tete, radial(-13.3, -17, 8.6, "#FFFFFF", "#F2ECE8", gris))
            with decoupe(tete):
                for s in (-1, 1):
                    for k in range(4):
                        for q in range(3):
                            ovale(
                                -13.3 + s * (1.0 + 1.35 * q),
                                -21.6 + k * 0.85 + 0.36 * q,
                                0.34,
                                0.26,
                                "#4A4454",
                            )
                    for k in range(3):
                        courbe(
                            -13.3 + s * 4.0,
                            -16.6 + k * 1.0,
                            -13.3 + s * 5.0,
                            -16.2 + k * 1.1,
                            -13.3 + s * 6.2,
                            -16.6 + k * 1.3,
                            "#4A4454",
                            0.34,
                        )
            for s in (-1, 1):
                oeil_ = trace(
                    (-13.3 + s * 1.2, -17.8),
                    (-13.3 + s * 2.5, -19.5, -13.3 + s * 4.0, -18.4),
                    (-13.3 + s * 2.6, -17.0, -13.3 + s * 1.2, -17.8),
                )
                remplir(oeil_, "#C4E2C8")
                trait(oeil_, "#241E2A", 0.4)
                ovale(-13.3 + s * 2.6, -18.2, 0.5, 0.56, "#14101A")
                ovale(-13.3 + s * 2.6 - 0.2, -18.45, 0.18, 0.18, "#FFFFFF")
                ovale(-13.3 + s * 1.15, -14.4, 1.5, 1.15, "#FFFFFF")
                for k in range(3):
                    ovale(
                        -13.3 + s * (0.8 + 0.5 * k),
                        -14.7 + 0.32 * (k % 2),
                        0.12,
                        0.12,
                        "#4A4454",
                    )
                    courbe(
                        -13.3 + s * 1.7,
                        -14.4 + 0.3 * k,
                        -13.3 + s * 4.6,
                        -15.2 + 0.9 * k,
                        -13.3 + s * 7.4,
                        -14.4 + 1.2 * k,
                        rgba("#FFFFFF", 220),
                        0.12,
                    )
            remplir(
                trace(
                    (-14.3, -16.0),
                    (-13.3, -16.4, -12.3, -16.0),
                    (-13.3, -14.7),
                    (-14.3, -16.0),
                ),
                "#D98E8E",
            )
            ligne(-13.3, -14.8, -13.3, -14.0, "#4A3A44", 0.24)
            courbe(-14.8, -13.5, -13.9, -13.1, -13.3, -14.0, "#4A3A44", 0.24)
            courbe(-11.8, -13.5, -12.7, -13.1, -13.3, -14.0, "#4A3A44", 0.24)

    def promontoire():
        alea = random.Random(8)
        rocher(76, 90, 19, 7.4, "#E9D2B9", "#A08890", "#54486A", alea)
        rocher(95, 92, 9, 6.0, "#DCC4AE", "#947E8A", "#4A3E60", alea)
        rocher(58, 93, 6, 3.2, "#E9D2B9", "#A08890", "#54486A", alea)
        for _ in range(nombre(24)):
            ovale(
                alea.uniform(58, 98),
                alea.uniform(86, 93),
                alea.uniform(0.5, 1.4),
                0.36,
                rgba(alea.choice(("#E9A22E", "#8EA85A", "#C8C2B4")), 170),
            )

    def suzani():
        """Bande brodée : rosaces solaires et vrilles."""
        remplir(rect(-1, 94.4, 102, 7), "#FFF6E2")
        for y in (94.4, 99.6):
            remplir(rect(-1, y, 102, 0.5), "#A8122E")
            for i in range(68):
                ovale(
                    -0.4 + i * 1.5,
                    y + (0.95 if y < 96 else -0.45),
                    0.26,
                    0.26,
                    ("#A8122E", "#1F7A6A")[i % 2],
                )
        for i in range(9):
            x = 5 + i * 11.4
            courbe(x + 2.4, 97.2, x + 5.7, 94.6, x + 9.0, 97.2, "#1F7A6A", 0.3)
            courbe(x + 2.4, 97.2, x + 5.7, 99.8, x + 9.0, 97.2, "#1F7A6A", 0.3)
            for a in (-150, -30, 150, 30):
                plume(x + 5.7, 97.2, a, 1.9, 0.75, ("#2F62B4", "#E9A22E")[abs(a) > 90])
            corolle(x + 5.7, 97.2, 0.8, 6, 0, "#C8243A", "#FFC82E", 0.6)
            for r, c, n in (
                (2.25, "#A8122E", 14),
                (1.6, "#F27A2E", 10),
                (1.05, "#FFF6E2", 8),
            ):
                corolle(x, 97.1, r, n, i * 7, c, c, 0.36, 0.2)
            ovale(x, 97.1, 0.5, 0.5, "#1F3E8E")

    # 1.6 -- Drapeau -----------------------------------------------------------

    def drapeau():
        l, h = 21.0, 10.5
        with cadre_drapeau(l, h):
            painter.fillRect(QRectF(0, 0, l, h), QColor("#FFFFFF"))
            painter.fillRect(QRectF(0, 0, l, h * 2 / 7), QColor("#DC161D"))
            painter.fillRect(QRectF(0, h * 5 / 7, l, h * 2 / 7), QColor("#197B30"))
            painter.translate(l / 2, h / 2 + 0.6)
            or_ = "#F7BF00"
            for k in range(7):
                a = math.radians(180 + 30 * k)
                remplir(etoile(1.9 * math.cos(a), 0.1 + 1.7 * math.sin(a), 0.36), or_)
            trait(trace((-1.5, 1.15), (0, 0.72, 1.5, 1.15), ferme=False), or_, 0.3)
            trait(
                trace(
                    (-1.3, 0.85),
                    (-1.7, 0.1),
                    (-1.0, 0.5, -0.55, -0.1),
                    (-0.3, 0.42, 0, 0.42),
                    (0.3, 0.42, 0.55, -0.1),
                    (1.0, 0.5, 1.7, 0.1),
                    (1.3, 0.85),
                    ferme=False,
                ),
                or_,
                0.17,
            )
            trait(
                trace((-0.5, -0.4), (0, -1.0, 0.5, -0.4), (0, -0.3, -0.5, -0.4)),
                or_,
                0.17,
            )
            ligne(0, -0.4, 0, 0.7, or_, 0.17)

    # 1.7 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        pamir()
        volee(((45, 20, 0.7), (48.4, 18.6, 0.55), (42, 18.8, 0.5)), "#2F4E8E")
        lac()
        forteresse(21, 68, 0.72)
        prairie()
        danseuse(43.4, 92.4, 0.98)
        promontoire()
        leopard(80, 87.2, 0.94)
        for x, y, r in (
            (3.6, 85, 1.7),
            (9, 88, 2.0),
            (14.6, 84.6, 1.6),
            (20, 88.4, 1.9),
            (26.4, 86, 1.6),
            (31, 89.4, 1.8),
            (56, 88.6, 1.6),
            (62, 91, 1.6),
            (1, 90.6, 1.8),
        ):
            tulipe(x, y, r, 95)
        suzani()
        assombrir_bords("#141A44", 95)
        drapeau()
    finally:
        painter.restore()
