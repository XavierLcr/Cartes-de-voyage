################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.213 – Slovénie                                                           #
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


def draw_slovenia_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    Île du lac de Bled : la tradition veut que le marié porte la mariée jusqu'en haut des 99 marches,
    et qu'elle ne dise pas un mot. Autour, le château sur sa falaise, les Alpes juliennes, la barque
    pletna des invités et un rucher aux planchettes peintes. Frise d'œillets et de cœurs en pain d'épices.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (47.0, 11.0)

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

    # 1.2 -- Alpes juliennes, château et lac -----------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 60),
            degrade(0, 0, 0, 50, "#3E9EE2", "#8ECEF2", "#DCF2EE", "#FFF6DC"),
        )
        x, y = SOLEIL
        rayons(x, y, 20, 100, "#FFFFFF", 62)
        halo(x, y, 17, 15, "#FFF6C2", 240)
        ovale(x, y, 3.9, 3.9, "#FFF2B2")
        alea = random.Random(99)
        for cx, cy, l, h in (
            (62.0, 25.0, 7.0, 3.0),
            (10.0, 23.6, 8.0, 3.2),
            (94.0, 30.0, 7.0, 3.2),
        ):
            nuage(cx, cy, l, h, "#FFFFFF", "#FFFBF2", "#A2C6E2", alea, 22)

    def alpes():
        alea = random.Random(2864)
        montagne(
            (
                (-6, 44),
                (4, 33),
                (10, 36),
                (19, 26.4),
                (26, 33),
                (36, 20.4),
                (44, 31),
                (52, 24.6),
                (60, 34),
                (69, 28),
                (78, 38),
                (90, 32),
                (106, 44),
            ),
            50,
            "#A2B6D2",
            "#5E72A2",
            alea,
            ("#FFFFFF", "#C2D6F2"),
            33.6,
            1.0,
        )
        remplir(
            rect(-1, 38, 102, 14),
            degrade(0, 38, 0, 51, rgba("#E2F2F2", 0), rgba("#E2F2F2", 190)),
        )
        for base, hauteur, n, c, graine in (
            (50.6, 5.0, 60, "#4E8E7E", 3),
            (52.4, 5.6, 54, "#2E6E5E", 8),
        ):  # forêts d'épicéas
            alea = random.Random(graine)
            foret = QPainterPath()
            for k in range(n):
                x = 102 * k / n + alea.uniform(-0.8, 0.8)
                h = hauteur * alea.uniform(0.6, 1.15)
                foret.addPath(
                    trace((x - 1.3, base + 0.8), (x, base - h), (x + 1.3, base + 0.8))
                )
            foret.addRect(QRectF(-1, base, 102, 3))
            foret.setFillRule(Qt.FillRule.WindingFill)
            remplir(foret, c)

    def chateau():
        """Château de Bled, au bord de sa falaise."""
        falaise = trace(
            (-1, 38.6),
            (6, 37.4),
            (17, 37.0),
            (22.6, 39.4),
            (24.0, 45),
            (26.4, 53),
            (-1, 53),
        )
        remplir(falaise, degrade(0, 38, 26, 52, "#F2E6D6", "#B2A6AE", "#7E829E"))
        with decoupe(falaise):
            for x in (3, 7, 11.4, 15, 19, 22):
                trait(
                    trace((x, 38), (x + 1.4, 44), (x + 0.4, 53), ferme=False),
                    rgba("#6E7292", 130),
                    0.5,
                )
            alea = random.Random(6)
            for _ in range(9):
                feuillu(
                    alea.uniform(0, 26),
                    alea.uniform(45, 53),
                    alea.uniform(2, 3.4),
                    alea.uniform(1.0, 1.8),
                    "#2E6E4E",
                    "#4E9E5A",
                    "#A2CE6E",
                    alea,
                    0.8,
                )
        mur = degrade(0, 0, 22, 0, "#FFFBF2", "#F2E2D2", "#C2B2BE")
        remplir(rect(2.0, 31.4, 18.0, 7.0), mur)
        for x, y, l, h, t in (
            (1.0, 27.4, 4.4, 10.6, 5.2),
            (17.0, 28.6, 4.2, 10.2, 4.6),
            (9.0, 29.6, 5.4, 6, 3.6),
        ):
            remplir(rect(x, y, l, h), mur)
            remplir(
                trace((x - 0.6, y + 0.2), (x + l / 2, y - t), (x + l + 0.6, y + 0.2)),
                degrade(x, 0, x + l, 0, "#FF8E5E", "#D2523E", "#A23A3E"),
            )
        remplir(
            trace((4.8, 31.6), (6.0, 28.8), (16.0, 28.8), (17.4, 31.6)),
            degrade(4, 0, 18, 0, "#F27E4E", "#B2423E"),
        )
        for x in (2.6, 6.6, 8.4, 11.2, 13.2, 15.2, 18.6):
            remplir(rect(x, 33.4, 0.8, 1.3), "#5E5A7E")

    def lac():
        alea = random.Random(501)
        remplir(
            rect(-1, 52.6, 102, 41),
            degrade(0, 52.6, 0, 92, "#5EB6B6", "#1E92A6", "#0E6E92", "#0E5A7E"),
        )
        with decoupe(rect(-1, 52.6, 80, 41)):
            remplir(
                trace((0, 52.6), (24, 52.6), (22, 62), (3, 63)), rgba("#FFF6EA", 70)
            )  # reflet du château
            vagues(53.2, 92, ("#FFFFFF", "#0E5E82", "#A2F2E6"), alea, 190)
            reflets(47, 54, 74, ("#FFFBE2", "#FFF2B2"), alea, 20, 6)

    def cygne(x, y, e, sens):
        with repere(x, y, e, 0, sens):
            ovale(0, 0.3, 3.4, 0.5, rgba("#0E4E6E", 120))
            remplir(
                trace(
                    (-3.4, -1.8),
                    (-2.0, -3.0, 0.4, -2.0),
                    (2.6, -1.6, 2.4, -0.4),
                    (0, 0.8, -2.2, 0.2),
                    (-3.0, -0.4, -3.4, -1.8),
                ),
                degrade(0, -3, 0, 0.4, "#FFFFFF", "#D2E2F2"),
            )
            trait(
                trace(
                    (1.8, -0.9),
                    (3.8, -2.2, 2.4, -4.0),
                    (1.8, -5.4, 3.2, -5.6),
                    ferme=False,
                ),
                "#FFFFFF",
                0.9,
            )
            remplir(trace((3.0, -6.0), (4.7, -5.1), (3.2, -5.0)), "#FF8E2E")

    def pletna(x, y, e):
        """Barque à auvent, rameur debout et invités en liesse."""
        with repere(x, y, e):
            ovale(0, 1.0, 13.4, 0.9, rgba("#0E3E5E", 150))
            for px, c in (
                (-4.6, "#F25E7E"),
                (-1.4, "#FFD25E"),
                (1.8, "#8E5EC2"),
                (5.0, "#2EB29E"),
            ):
                for s in (-1, 1):
                    ligne(
                        px + 0.7 * s,
                        -3.8,
                        px + 1.4 * s,
                        -6.8 - 0.4 * (px > 0),
                        "#F2BE9A",
                        0.5,
                    )
                remplir(
                    trace(
                        (px - 1.0, -0.6),
                        (px - 0.9, -4.0),
                        (px + 0.9, -4.0),
                        (px + 1.0, -0.6),
                    ),
                    c,
                )
                ovale(px, -5.0, 0.95, 1.05, "#F2BE9A")
                remplir(
                    trace((px - 1.0, -5.1), (px, -7.2, px + 1.0, -5.1)),
                    "#5E3A32" if px < 0 else "#8E5E2E",
                )
            for px in (-7.4, 7.6):
                ligne(px, -1, px, -9.2, "#8E5E42", 0.5)
            toit = trace((-9.0, -8.6), (0, -13.4, 9.2, -8.6), (0, -9.6, -9.0, -8.6))
            remplir(toit, degrade(0, -12, 0, -8, "#FFFFFF", "#F2D2C2"))
            with decoupe(toit):
                for k in range(6):
                    remplir(rect(-8.4 + 3.0 * k, -14, 1.5, 7), rgba("#E23E4E", 230))
            ligne(-9.8, -4.6, -14.0, 1.4, "#C2925E", 0.5)  # rame
            remplir(
                trace((-11.2, -1.0), (-11.0, -5.6), (-9.2, -5.6), (-9.2, -1.0)),
                "#2E4E8E",
            )
            ovale(-10.1, -6.7, 0.95, 1.05, "#E2AA86")
            ovale(-10.1, -7.5, 1.7, 0.4, "#F2E2B2")
            ligne(-10.0, -4.8, -10.6, -3.4, "#FFFFFF", 0.7)
            remplir(
                trace(
                    (-13.4, -2.0),
                    (0, 0.4, 12.4, -2.8),
                    (10.4, 1.0, 5, 1.2),
                    (-9.0, 1.2),
                    (-12, 0.8, -13.4, -2.0),
                ),
                degrade(0, -2, 0, 1.4, "#C27E4E", "#6E3E32"),
            )
            trait(
                trace((-13.2, -1.7), (0, 0.7, 12.2, -2.5), ferme=False), "#FFE2A2", 0.36
            )

    # 1.3 -- L'île, son église et ses 99 marches -------------------------------

    MARCHES = 16

    def marche(k):
        """Nez de la k-ième marche, vue de profil."""
        return 21.0 + 3.6 * k, 92.4 - 2.45 * k

    def ilot():
        talus = trace((24, 101), (30, 86), (52, 70, 74, 55), (101, 53), (101, 101))
        remplir(talus, degrade(30, 60, 90, 96, "#8EC65E", "#4E9E56", "#2E6E56"))
        alea = random.Random(5)
        for x, y, rx, ry in (
            (66, 47, 5, 6),
            (71, 43, 5, 8),
            (98, 42, 7, 8),
            (90, 39, 6, 7),
        ):  # tilleuls
            feuillu(x, y, rx, ry, "#2E6E4E", "#4E9E56", "#B2DA6E", alea, 0.9)
        remplir(trace((60, 57), (66, 50, 74, 50), (76, 58)), "#3E7E52")
        with decoupe(talus):
            herbes(
                nombre(110),
                (44, 66, 101, 92),
                1.7,
                ("#2E7E4E", "#A2D26E", "#E2F29E"),
                alea,
                0.2,
            )
            for _ in range(nombre(34)):
                x, y = alea.uniform(46, 100), alea.uniform(70, 92)
                corolle(
                    x,
                    y,
                    alea.uniform(0.5, 0.9),
                    5,
                    30 * x,
                    alea.choice(("#FFFFFF", "#FF8EA2", "#FFE27E")),
                    "#F2A23E",
                    0.6,
                )

    def eglise():
        blanc, ombre = "#FFFFFF", "#B2B6D2"
        remplir(rect(84.6, 41, 18, 14), degrade(84, 0, 101, 0, "#FFF6EA", "#D2CADA"))
        remplir(
            trace((83.4, 41.6), (88.6, 34.0), (102, 34.0), (102, 41.6)),
            degrade(0, 34, 0, 42, "#D2624E", "#A23E42"),
        )
        for x in (88.4, 93.6, 98.8):
            remplir(
                trace(
                    (x - 0.9, 51),
                    (x - 0.9, 46.4),
                    (x - 0.9, 45.2, x, 45.2),
                    (x + 0.9, 45.2, x + 0.9, 46.4),
                    (x + 0.9, 51),
                ),
                "#5E6E9E",
            )
        remplir(
            rect(75.0, 21.0, 8.6, 34), degrade(75, 0, 83.6, 0, blanc, "#FFF6EA", ombre)
        )
        for y in (21.0, 31.6, 43.0):
            remplir(
                rect(74.4, y - 0.6, 9.8, 1.2),
                degrade(74, 0, 84, 0, "#FFE2B2", "#C2A2A2"),
            )
        baie = trace(
            (77.2, 30.6),
            (77.2, 25.4),
            (77.2, 23.2, 79.3, 23.2),
            (81.4, 23.2, 81.4, 25.4),
            (81.4, 30.6),
        )
        remplir(baie, "#3E3A62")
        remplir(
            trace((77.8, 29.4), (78.2, 25.4, 79.3, 25.0), (80.4, 25.4, 80.8, 29.4)),
            degrade(77.8, 0, 80.8, 0, "#FFE28E", "#C2822E"),
        )  # cloche des vœux
        ovale(79.3, 29.6, 0.5, 0.5, "#8E5A2E")
        for a, s in ((160, -1), (200, -1), (-20, 1), (20, 1)):
            t = math.radians(a)
            ligne(
                79.3 + 6.0 * math.cos(t),
                26.6 + 6.0 * math.sin(t),
                79.3 + 7.8 * math.cos(t),
                26.6 + 7.8 * math.sin(t),
                "#FFD25E",
                0.5,
            )
        ovale(79.3, 37.0, 1.7, 1.7, "#FFD25E")
        ovale(79.3, 37.0, 1.35, 1.35, "#FFFFFF")
        ligne(79.3, 37.0, 79.3, 36.0, "#3E3A62", 0.24)
        ligne(79.3, 37.0, 80.0, 37.3, "#3E3A62", 0.24)
        remplir(
            trace(
                (74.0, 20.6),
                (76.4, 18.6, 77.0, 16.0),
                (75.6, 14.0, 77.4, 12.6),
                (78.6, 11, 79.3, 3.6),
                (80.0, 11, 81.2, 12.6),
                (83.0, 14.0, 81.6, 16.0),
                (82.2, 18.6, 84.6, 20.6),
            ),
            degrade(75, 0, 84, 0, "#8E9ABE", "#5E6A96", "#3E4470"),
        )
        ovale(79.3, 3.2, 0.7, 0.7, "#FFD25E")

    def escalier():
        pts = [marche(0)]
        pts[0] = (21.0, 94.0)
        for k in range(MARCHES):
            x, y = marche(k)
            pts += [(x, y), (x + 3.6, y)]
        fin = pts[-1][0]
        mur = trace(
            *pts, (101, pts[-1][1]), (101, 63), (fin + 2, 63), (60, 78), (38, 94)
        )
        remplir(mur, degrade(24, 92, 84, 56, "#D2C2B6", "#F2E6D6", "#C2B2B2"))
        moellons(
            mur,
            (20, 52, 102, 95),
            4.2,
            2.2,
            ("#E2D2C2", "#CEBEB6", "#F2E6D6", "#BEB2B2"),
            "#9E8E92",
            12,
            190,
        )
        for k in range(MARCHES):
            x, y = marche(k)
            remplir(rect(x - 0.5, y - 0.1, 4.3, 0.95), "#FFFBF0")
            remplir(rect(x, y + 0.85, 0.5, 1.6), rgba("#8E7E8E", 170))
        x, y = marche(MARCHES - 1)  # la dernière est numérotée
        remplir(rect(x + 5.6, y + 2.2, 9.0, 5.8), "#FFFBF0")
        trait(rect(x + 5.6, y + 2.2, 9.0, 5.8), "#B24E3E", 0.5)
        neuf(x + 8.4, y + 5.1, 1.0)
        neuf(x + 11.8, y + 5.1, 1.0)

    def neuf(x, y, e):
        trait(
            trace(
                (x + 1.0 * e, y - 0.6 * e),
                (x + 0.9 * e, y + 0.5 * e, x, y + 0.5 * e),
                (x - 1.0 * e, y + 0.4 * e, x - 1.0 * e, y - 0.7 * e),
                (x - 0.9 * e, y - 1.9 * e, x, y - 1.9 * e),
                (x + 1.0 * e, y - 1.9 * e, x + 1.0 * e, y - 0.6 * e),
                (x + 1.1 * e, y + 1.8 * e, x - 0.7 * e, y + 1.9 * e),
                ferme=False,
            ),
            "#3E2E4E",
            0.7 * e,
        )

    def rucher(x, y, e):
        """Čebelnjak : chaque ruche a sa planchette peinte."""
        couleurs = ("#FFC93E", "#2E8EC2", "#E2483E", "#5EAE5E", "#F28E3E", "#8E6EC2")
        with repere(x, y, e):
            halo(0, 0.4, 14, 1.2, "#1E4E3E", 200)
            for px in (-9.4, 9.4):
                remplir(rect(px - 0.8, -3, 1.6, 3.2), "#6E4636")
            remplir(rect(-11.4, -14.6, 22.8, 12.2), "#7E523E")
            for i in range(3):
                for j in range(4):
                    px, py = -10.6 + 5.4 * j, -14.0 + 3.9 * i
                    c = couleurs[(2 * i + 5 * j + i * j) % 6]
                    remplir(rect(px, py, 5.0, 3.4), c)
                    trait(rect(px, py, 5.0, 3.4), "#FFF2D2", 0.24)
                    q = (i + 2 * j) % 4
                    if q == 0:  # fleur
                        corolle(
                            px + 2.5,
                            py + 1.5,
                            1.1,
                            6,
                            0,
                            "#FFFFFF",
                            "#E2483E" if c != "#E2483E" else "#FFC93E",
                            0.6,
                        )
                    elif q == 1:  # cœur
                        remplir(
                            coeur(px + 2.5, py + 1.5, 0.42),
                            "#FFFFFF" if c == "#E2483E" else "#E2304E",
                        )
                    elif q == 2:  # maison
                        remplir(rect(px + 1.5, py + 1.2, 2.0, 1.4), "#FFFFFF")
                        remplir(
                            trace(
                                (px + 1.2, py + 1.3),
                                (px + 2.5, py + 0.3),
                                (px + 3.8, py + 1.3),
                            ),
                            "#8E3A3A",
                        )
                    else:  # soleil
                        remplir(etoile(px + 2.5, py + 1.5, 1.2, 0.55, 8), "#FFF2A2")
                    remplir(rect(px + 1.1, py + 2.8, 2.8, 0.5), "#3E2430")
            remplir(
                trace((-13.6, -14.2), (-9.4, -19.6), (9.4, -19.6), (13.6, -14.2)),
                degrade(0, -20, 0, -14, "#D27E52", "#8E4A3E"),
            )
            for k in range(1, 4):
                ligne(
                    -9.4 - 1.05 * k,
                    -19.6 + 1.35 * k,
                    9.4 + 1.05 * k,
                    -19.6 + 1.35 * k,
                    rgba("#5E2E32", 150),
                    0.24,
                )

    def coeur(x, y, e):
        return trace(
            (x, y - 1.2 * e),
            (x - 1.0 * e, y - 3.2 * e, x - 2.6 * e, y - 2.0 * e),
            (x - 4.0 * e, y - 0.4 * e, x, y + 3.2 * e),
            (x + 4.0 * e, y - 0.4 * e, x + 2.6 * e, y - 2.0 * e),
            (x + 1.0 * e, y - 3.2 * e, x, y - 1.2 * e),
        )

    def abeille(x, y, e, angle, sens=1):
        with repere(x, y, e, angle, sens):
            for a in (-118, -78):
                with repere(0, -0.8, 1, a):
                    remplir(
                        trace((0, 0), (1.4, -1.1, 2.6, 0), (1.4, 1.1, 0, 0)),
                        rgba("#FFFFFF", 225),
                    )
            corps = trace(
                (-2.2, 0),
                (-1.6, -1.4, 0.2, -1.3),
                (1.7, -1.2, 1.7, 0),
                (1.7, 1.2, 0.2, 1.3),
                (-1.6, 1.4, -2.2, 0),
            )
            remplir(corps, "#FFC22E")
            with decoupe(corps):
                for px in (-1.5, -0.5, 0.5):
                    remplir(rect(px - 0.22, -2, 0.5, 4), "#3E2A32")
            ovale(1.8, -0.1, 0.8, 0.8, "#3E2A32")
            ovale(2.1, -0.3, 0.24, 0.24, "#FFFFFF")

    # 1.4 -- Les mariés --------------------------------------------------------

    def membre(points, largeurs, couleur):
        """Bras ou jambe, articulation arrondie."""
        p = ruban(lisser(points, 8), largeurs)
        p.addEllipse(QPointF(*points[0]), largeurs[0], largeurs[0])
        p.setFillRule(Qt.FillRule.WindingFill)
        remplir(p, couleur)

    def maries(x, y, e):
        """Lui n'en peut plus, elle se retient de parler."""
        noir, gris = "#2A2E4E", "#5A6290"
        peau, rouge, clair = "#F2AE92", "#E2705E", "#FFD8BE"
        with repere(x, y, e):
            halo(-2, 0.2, 6, 0.8, "#6E5E72", 190)
            # Traîne sur les marches
            traine = trace(
                (-8, -24),
                (-16.0, -20, -15.6, -8),
                (-15.4, 2, -19.0, 8.0),
                (-21.6, 12.0, -26.6, 13.8),
                (-27.6, 15.0, -25.6, 15.4),
                (-19.0, 13.4, -12.0, 6.6),
                (-8.0, 1.0, -7.0, -8.0),
                (-5.0, -13, -3.0, -15.6),
            )
            remplir(traine, degrade(-22, 12, -4, -20, "#D2DCF2", "#FFFFFF", "#F2F2FB"))
            for a, b, c, d, f, g in (
                (-12, -19, -12.6, 2, -22.4, 12.6),
                (-8.6, -17, -9, 0, -15.0, 8.0),
            ):
                courbe(a, b, c, d, f, g, rgba("#A2B2DA", 170), 0.4)
            # Jambes
            membre([(-1.4, -15.6), (-2.6, -8.4), (-3.4, -2.0)], (3.0, 2.4, 1.7), noir)
            remplir(
                trace(
                    (-5.2, -2.0),
                    (-1.9, -2.0),
                    (-1.4, -0.9, 1.4, -0.9),
                    (1.8, 0.0),
                    (-5.2, 0.0),
                ),
                "#14121E",
            )
            membre(
                [(1.4, -15.6), (7.6, -13.4), (6.6, -7.0)],
                (3.1, 2.7, 1.8),
                degrade(0, -18, 6, -7, gris, noir),
            )
            remplir(
                trace(
                    (4.8, -6.9),
                    (8.3, -6.9),
                    (8.8, -5.8, 11.2, -5.8),
                    (11.6, -4.9),
                    (4.8, -4.9),
                ),
                "#14121E",
            )
            # Bras de la mariée, passé derrière la nuque
            membre(
                [(10.4, -25.0), (6.4, -30.0), (-3.0, -30.6)],
                (1.6, 1.3, 0.9),
                degrade(0, -30, 10, -24, peau, clair),
            )
            # Buste
            buste = trace(
                (-4.8, -27.6),
                (-1.0, -30.0, 3.4, -28.4),
                (5.4, -26, 4.6, -20),
                (4.4, -15),
                (-4.4, -15),
                (-5.4, -21, -4.8, -27.6),
            )
            remplir(buste, degrade(-5, 0, 5, 0, gris, noir))
            remplir(trace((-1.8, -29.2), (2.6, -29.0), (0.6, -21.6)), "#FFFFFF")
            remplir(
                trace(
                    (-1.4, -28.8),
                    (0.5, -27.9),
                    (2.4, -28.6),
                    (2.2, -26.8),
                    (0.5, -27.5),
                    (-1.2, -26.9),
                ),
                "#E2304E",
            )
            ovale(-4.0, -28.0, 1.3, 1.1, clair)
            for k in range(3):
                ligne(-4.4 + 0.9 * k, -27.8, -4.9 + 0.9 * k, -26.2, clair, 0.7)
            # Tête du marié, écarlate
            remplir(rect(-1.0, -31.6, 2.6, 3), rouge)
            ovale(-3.6, -34.2, 0.9, 1.2, rouge)
            ovale(0.4, -34.6, 4.0, 4.3, degrade(-4, 0, 4.6, 0, rouge, "#F28E76", peau))
            remplir(
                trace(
                    (-3.8, -34.6),
                    (-5.2, -39.4, -0.8, -39.8),
                    (4.2, -40.6, 4.6, -36.2),
                    (2.0, -37.8, -1.4, -36.8),
                    (-3.0, -36.4, -3.8, -34.6),
                ),
                "#6E4232",
            )
            for px, s in ((-0.7, 1), (2.6, -1)):  # yeux plissés d'effort
                trait(
                    trace(
                        (px - 0.8 * s, -35.8),
                        (px + 0.6 * s, -35.0),
                        (px - 0.8 * s, -34.3),
                        ferme=False,
                    ),
                    "#241626",
                    0.44,
                )
            ovale(1.2, -33.6, 0.9, 0.7, "#E2604E")
            remplir(
                trace(
                    (-0.8, -32.4),
                    (1.2, -33.0, 3.0, -32.4),
                    (3.0, -30.6, 1.2, -30.7),
                    (-0.6, -30.6, -0.8, -32.4),
                ),
                "#6E1626",
            )
            remplir(
                trace(
                    (0.8, -31.6),
                    (2.6, -31.6),
                    (3.2, -28.8, 2.0, -28.8),
                    (0.9, -29.0, 0.8, -31.6),
                ),
                "#FF7E8E",
            )
            for px, py, a in (
                (-6.2, -38.4, -40),
                (-7.4, -34.8, -75),
                (-4.0, -41.4, -16),
                (5.8, -40.0, 30),
            ):
                with repere(px, py, 1, a):
                    remplir(
                        trace((0, -1.5), (1.0, 0.2, 0, 0.7), (-1.0, 0.2, 0, -1.5)),
                        "#7ED2F2",
                    )
            # Mariée

            for px, py, a in ((-14.2, -18.4, 150), (-12.8, -16.8, 140)):
                with repere(px, py, 1, a):
                    remplir(
                        trace(
                            (-1.2, -0.9),
                            (1.6, -0.9, 3.0, -0.2),
                            (2.6, 0.8),
                            (-1.2, 0.8),
                        ),
                        "#FFFFFF",
                    )
                    remplir(rect(-1.2, 0.4, 0.5, 1.4), "#D2DAEE")
            jupe = trace(
                (3.0, -24.0),
                (-3.0, -28.4, -8.4, -25.6),
                (-13.4, -22.6, -14.6, -16.4),
                (-9.6, -11.4, -3.2, -13.0),
                (2.4, -14.6, 6.4, -17.6),
                (6.8, -22, 3.0, -24.0),
            )
            remplir(jupe, degrade(0, -27, 0, -12, "#FFFFFF", "#F6F6FF", "#C6D0EA"))
            for a, b, c, d, f, g in (
                (1, -22, -5, -23, -11.4, -15),
                (3, -19.6, -2, -17.6, -7.4, -13.4),
                (-3, -25.6, -8, -24, -12.6, -18.6),
            ):
                courbe(a, b, c, d, f, g, rgba("#A2B2DA", 170), 0.4)
            corsage = trace(
                (2.6, -23.8),
                (6.4, -26.4, 10.4, -26.2),
                (13.0, -25, 12.4, -22.0),
                (9.6, -17.6, 5.2, -17.2),
                (2.2, -20, 2.6, -23.8),
            )
            remplir(corsage, degrade(3, -26, 10, -17, "#FFFFFF", "#DCE2F6"))
            remplir(
                trace(
                    (9.4, -26.0),
                    (11.6, -28.4, 13.4, -26.6),
                    (14.0, -24.0, 12.4, -22.6),
                    (10.8, -23.4, 9.4, -26.0),
                ),
                clair,
            )
            voile = trace(
                (12.6, -34.4),
                (18.4, -33, 18.0, -25.6),
                (18.4, -19, 21.6, -14.4),
                (15.6, -14.6, 13.6, -19),
                (12.4, -23, 12.6, -27),
            )
            remplir(voile, rgba("#FFFFFF", 215))
            courbe(15.6, -31, 16.8, -23, 18.6, -16.2, rgba("#A2B2DA", 170), 0.34)
            remplir(
                trace(
                    (9.6, -30.4),
                    (9.4, -35.2, 13.4, -35.0),
                    (17.6, -34.4, 16.6, -29.0),
                    (16.4, -26.4, 14.4, -25.8),
                    (12.0, -27.4, 9.6, -30.4),
                ),
                "#D28E3E",
            )
            ovale(12.6, -30.2, 3.4, 3.7, degrade(9, 0, 16, 0, "#FFE2CE", clair, peau))
            remplir(
                trace(
                    (9.3, -30.6),
                    (9.8, -34.6, 13.4, -34.4),
                    (16.0, -33.4, 16.0, -30.8),
                    (13.4, -33.0, 11.6, -32.8),
                    (10.0, -32.4, 9.3, -30.6),
                ),
                "#E2A24E",
            )
            for px in (11.2, 14.0):
                courbe(px - 0.8, -30.6, px, -31.7, px + 0.8, -30.6, "#241626", 0.46)
                ovale(
                    px + (0.6 if px > 12 else -0.6),
                    -29.4,
                    0.7,
                    0.5,
                    rgba("#F27E7E", 170),
                )
            for k in range(6):  # couronne
                corolle(
                    10.0 + 1.05 * k,
                    -33.6 - 0.8 * math.sin(math.pi * k / 5),
                    0.72,
                    5,
                    20 * k,
                    "#FFFFFF" if k % 2 else "#F25E7E",
                    "#FFD25E",
                    0.6,
                )
            membre(
                [(12.6, -24.6), (16.8, -24.8), (14.0, -28.2)], (1.5, 1.2, 0.8), clair
            )
            remplir(
                trace(
                    (11.0, -28.4),
                    (14.6, -29.2),
                    (15.0, -27.6),
                    (13.2, -26.9),
                    (11.4, -27.3),
                ),
                "#FFE2CE",
            )  # main sur la bouche
            for k in range(3):
                ligne(
                    11.2, -28.2 + 0.5 * k, 13.4, -28.6 + 0.55 * k, rgba(peau, 210), 0.16
                )
            # Bras du marié par-dessus
            membre(
                [(-4.0, -26.4), (-8.6, -20.6), (-5.0, -16.0)],
                (2.4, 2.0, 1.4),
                degrade(-9, 0, -3, 0, gris, noir),
            )
            ovale(-4.4, -15.6, 1.4, 1.2, "#FFFFFF")
            ovale(-3.2, -15.0, 1.4, 1.2, peau)
            remplir(ruban([(4.4, -17.0), (9.4, -17.6)], (1.6, 1.3)), noir)
            ovale(9.8, -17.8, 1.3, 1.2, "#FFFFFF")
            ovale(11.0, -18.2, 1.3, 1.2, peau)
            bouquet(1.0, -21.6)

    def bouquet(x, y):
        """Œillets rouges, la fleur nationale."""
        for a in (-160, -120, -60, -20, 30, 150):
            feuille(x, y, a, 4.4, 1.2, "#3E8E4E", "#B2E28E")
        for dx, dy, c in (
            (-1.7, 0.2, "#E2203E"),
            (1.6, 0.4, "#E2203E"),
            (0, -1.6, "#FF4E5E"),
            (0, 1.4, "#C2143A"),
            (-0.2, 0, "#FF6E7E"),
        ):
            corolle(x + dx, y + dy, 1.7, 9, 14 * dx, c, "#8E0E2A", 0.5)

    # 1.5 -- Frise et drapeau --------------------------------------------------

    def frise():
        """Cœurs en pain d'épices et œillets."""
        remplir(rect(-1, 92.9, 102, 8), degrade(0, 93, 0, 100, "#2E7E5A", "#1E5E4E"))
        c = 100 / 12
        for k in range(13):
            x = c * k
            if k % 2:
                corolle(x, 96.3, 2.4, 10, 0, "#FFFFFF", "#F2A2B2", 0.5)
                corolle(x, 96.3, 1.4, 8, 20, "#FFE2EA", "#E2607E", 0.5)
                for s in (-1, 1):
                    feuille(
                        x + 0.6 * s, 97.8, 90 - 50 * s, 2.6, 0.8, "#A2DA7E", "#E2F6B2"
                    )
            else:
                remplir(coeur(x, 96.4, 1.06), "#FFF6E2")
                remplir(coeur(x, 96.4, 0.9), "#D2203E")
                trait(coeur(x, 96.3, 0.52), "#FFE28E", 0.3)
            for y in (94.3, 98.9):
                ovale(x + c / 2, y, 0.36, 0.36, "#FFD25E")
        ligne(-1, 92.9, 101, 92.9, "#FFD25E", 0.5)

    def drapeau():
        l, h = 25.2, 12.6
        with cadre_drapeau(l, h):
            for k, c in enumerate(("#FFFFFF", "#0000FF", "#FF0000")):
                painter.fillRect(QRectF(0, k * h / 3, l, h / 3), QColor(c))
            x, w, y = 0.25 * l, 0.062 * l, 0.17 * h
            ecu = trace(
                (x - w, y),
                (x, y - 0.02 * h, x + w, y),
                (x + 1.05 * w, y + 0.24 * h, x, y + 0.325 * h),
                (x - 1.05 * w, y + 0.24 * h, x - w, y),
            )
            remplir(ecu, "#0000FF")
            with decoupe(ecu):
                remplir(
                    trace(
                        (x - w, y + 0.24 * h),
                        (x - 0.5 * w, y + 0.15 * h),
                        (x - 0.28 * w, y + 0.18 * h),
                        (x, y + 0.1 * h),
                        (x + 0.28 * w, y + 0.18 * h),
                        (x + 0.5 * w, y + 0.15 * h),
                        (x + w, y + 0.24 * h),
                        (x, y + 0.36 * h),
                    ),
                    "#FFFFFF",
                )
                for d in (0.235, 0.27):
                    courbe(
                        x - w,
                        y + d * h,
                        x,
                        y + (d - 0.02) * h,
                        x + w,
                        y + d * h,
                        "#0000FF",
                        0.18,
                    )
            for dx, dy in ((-0.4, 0.045), (0.4, 0.045), (0, 0.075)):
                remplir(etoile(x + dx * w, y + dy * h, 0.32, 0.45, 6), "#FFDE00")
            trait(ecu, "#FF0000", 0.2)

    # 1.6 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        alpes()
        chateau()
        lac()
        cygne(23.8, 56.8, 0.8, 1)
        cygne(28.8, 60.0, 0.95, -1)
        pletna(17.0, 73.0, 1.0)
        ilot()
        eglise()
        escalier()
        rucher(84.6, 92.0, 0.98)
        maries(49.0, 75.3, 0.98)
        for x, y, e, a, s in (
            (37.4, 46.6, 1.0, 16, 1),
            (70.6, 69.6, 0.8, -12, 1),
            (64.4, 79.0, 0.7, 10, 1),
            (69.6, 85.0, 0.8, -8, 1),
        ):
            abeille(x, y, e, a, s)
        assombrir_bords("#1E4E5E", 60)
        frise()
        drapeau()
    finally:
        painter.restore()
