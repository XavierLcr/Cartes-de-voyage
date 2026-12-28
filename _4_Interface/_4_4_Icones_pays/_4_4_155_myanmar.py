################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.155 – Birmanie                                                           #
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


def draw_myanmar_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    Lever du jour en Birmanie : sur le lac Inle, un pêcheur intha rame debout, la jambe
    enroulée autour de l'aviron, ce qui lui laisse les mains libres pour sa grande nasse
    conique et lui permet de voir par-dessus les herbes. Derrière lui, les temples de Bagan
    émergent de la brume parmi les montgolfières ; à gauche, le Rocher d'or de Kyaiktiyo
    tient en équilibre, dit-on, sur un cheveu du Bouddha. À droite, une maison sur pilotis
    et les jardins flottants. La frise imite les laques gravées de Bagan.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (63, 36)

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

    # 1.2 -- Aube, montgolfières et temples ------------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 58),
            degrade(0, 0, 0, 54, "#4E4EA8", "#A86EC2", "#F28EA2", "#FFB87E", "#FFE6A2"),
        )
        x, y = SOLEIL
        halo(x, y, 46, 36, "#FFE9A8", 210)
        rayons(x, y, 26, 92, "#FFF6D6", 42)
        halo(x, y, 15, 15, "#FFF8CE", 240)
        ovale(x, y, 7.0, 7.0, radial(x, y, 7.0, "#FFFFFF", "#FFF8C2", "#FFCE62"))
        for px, py, l, h, c in (
            (66, 7, 13, 1.1, "#FFC2B8"),
            (90, 13, 14, 1.0, "#FFD2B2"),
            (38, 29, 12, 0.9, "#FFD2AE"),
        ):
            remplir(
                trace(
                    (px - l, py),
                    (px - 0.4 * l, py - 1.6 * h, px + 0.3 * l, py - 1.1 * h),
                    (px + 0.8 * l, py - 0.9 * h, px + l, py),
                    (px + 0.2 * l, py + 0.7 * h, px - l, py),
                ),
                rgba(c, 180),
            )

    def montgolfiere(x, y, e, c1, c2):
        with repere(x, y, e):
            ballon = trace(
                (-1.6, 8.6),
                (-4.0, 5.0, -6.4, 2.0),
                (-9.0, -7.6, 0, -8.6),
                (9.0, -7.6, 6.4, 2.0),
                (4.0, 5.0, 1.6, 8.6),
            )
            remplir(
                ballon,
                degrade(
                    -7, 0, 7, 0, mix(c1, "#5E2E6E", 0.3), c1, mix(c1, "#FFF2B2", 0.45)
                ),
            )
            with decoupe(ballon):
                for k in (-1, 0, 1):
                    remplir(
                        trace(
                            (3.6 * k - 0.9, -9),
                            (6.2 * k - 1.3, -2, 3.0 * k - 0.5, 9),
                            (3.0 * k + 0.5, 9),
                            (6.2 * k + 1.3, -2, 3.6 * k + 0.9, -9),
                        ),
                        rgba(c2, 220),
                    )
                halo(3.4, -3.4, 3.4, 4.6, "#FFFFFF", 120)
            for px in (-1.4, 1.4):
                ligne(px, 8.6, 0.7 * px, 11.4, "#5E3242", 0.2)
            remplir(
                trace((-1.4, 11.2), (1.4, 11.2), (1.1, 13.2), (-1.1, 13.2)), "#8E5236"
            )
            ovale(0, 9.6, 0.6, 0.9, "#FFF2A2")

    def temple(x, y, e, tons):
        """Temple de Bagan : terrasses, porche et sikhara."""
        clair, moyen, ombre = tons
        with repere(x, y, e):
            for l, y1, h in (
                (9.0, 0, 6.6),
                (7.6, -6.4, 2.2),
                (6.2, -8.4, 2.0),
                (4.8, -10.2, 1.8),
            ):
                remplir(
                    rect(-l, y1 - h, 2 * l, h + 0.3),
                    degrade(-l, 0, l, 0, ombre, moyen, clair),
                )
                ligne(-l - 0.3, y1 - h, l + 0.3, y1 - h, clair, 0.44)
                for s in (-1, 1):
                    remplir(
                        trace(
                            (s * l - 0.7, y1 - h),
                            (s * l, y1 - h - 2.8),
                            (s * l + 0.7, y1 - h),
                        ),
                        moyen,
                    )
            sikhara = trace(
                (-3.4, -11.8),
                (-3.8, -17.0, -1.2, -21.4),
                (-0.5, -22.6),
                (0.5, -22.6),
                (1.2, -21.4),
                (3.8, -17.0, 3.4, -11.8),
            )
            remplir(sikhara, degrade(-3.4, 0, 3.4, 0, ombre, moyen, clair))
            for k in range(5):
                w = 3.4 - 0.42 * k
                courbe(
                    -w,
                    -13.0 - 1.7 * k,
                    0,
                    -12.6 - 1.7 * k,
                    w,
                    -13.0 - 1.7 * k,
                    rgba(ombre, 170),
                    0.26,
                )
            remplir(trace((-0.7, -22.4), (0, -29.0), (0.7, -22.4)), "#FFE28E")
            for px, h in ((0, 4.8), (-5.6, 3.2), (5.6, 3.2)):
                remplir(
                    trace(
                        (px - 0.28 * h, 0.2),
                        (px - 0.28 * h, -0.62 * h),
                        (px, -1.0 * h),
                        (px + 0.28 * h, -0.62 * h),
                        (px + 0.28 * h, 0.2),
                    ),
                    mix(ombre, "#2A0E3E", 0.5),
                )

    def bagan():
        alea = random.Random(1044)
        montagne(
            [
                (-4, 50),
                (8, 44),
                (20, 46.4),
                (34, 42.0),
                (46, 46),
                (58, 42.6),
                (72, 46),
                (86, 41.0),
                (104, 47),
            ],
            58,
            "#E29EB2",
            "#A872B2",
            alea,
            None,
            0,
            0.6,
        )
        brume(47, 10, "#FFE2B8", 190)
        loin = ("#F2B8A2", "#D28E9E", "#A86E9E")
        for x, e in ((40, 0.34), (53.4, 0.42), (71.6, 0.36), (92.6, 0.40)):
            temple(x, 52.6, e, loin)
        brume(52, 7, "#FFE6C2", 180)
        pres = ("#FFC28E", "#D27A5E", "#8E3E5E")
        x = 28.0
        while x < 102:
            feuillu(x, 54.4, 2.4, 1.3, "#6E4E72", "#8E7A6E", "#D8B27E", alea, 0.6)
            x += 2.6
        for x, e in ((46.6, 0.62), (80.4, 0.72)):
            temple(x, 55.4, e, pres)
        remplir(
            trace(
                (58.4, 55.4),
                (59.2, 52.6),
                (60.8, 51.6),
                (62.0, 48.8, 63.4, 48.6),
                (64.8, 48.8, 66.0, 51.6),
                (67.6, 52.6),
                (68.4, 55.4),
            ),
            degrade(58, 0, 68, 0, "#C27A2E", "#FFC84E", "#FFF2A8"),
        )  # stupa doré
        remplir(trace((62.4, 48.9), (63.4, 41.4), (64.4, 48.9)), "#FFE28E")

    def rocher_dor(x, y, e):
        """Kyaiktiyo : bloc de granit couvert de feuilles d'or."""
        alea = random.Random(7)
        with repere(x, y, e):
            socle = trace(
                (-24, 15),
                (-22, 3.4),
                (-14, 0.4, -6, -0.2),
                (0, -0.6, 4.6, 0.6),
                (7.4, 4.6, 6.4, 9),
                (8.4, 15),
            )
            remplir(socle, degrade(-20, 0, 8, 0, "#8E5E7E", "#B27A7E", "#E2A88E"))
            for _ in range(nombre(30)):
                px, py = alea.uniform(-21, 5), alea.uniform(2, 14)
                ligne(
                    px,
                    py,
                    px + 1.6,
                    py + 1.2,
                    rgba(alea.choice(("#5E3A62", "#FFD2B2")), 130),
                    0.24,
                )
            for k in range(9):
                remplir(
                    trace(
                        (-7.4 + 1.5 * k, 0.6),
                        (-6.7 + 1.5 * k, -1.2),
                        (-6.0 + 1.5 * k, 0.6),
                    ),
                    "#FFD25E",
                )
            roche = trace(
                (-3.6, -0.4),
                (-11.4, -4.4, -11.0, -12.4),
                (-10.4, -19.6, -3.0, -20.6),
                (6.4, -21.4, 10.4, -15.4),
                (12.8, -9.4, 9.0, -4.0),
                (6.4, -0.6, 2.4, -0.2),
                (-1, 0.4, -3.6, -0.4),
            )
            remplir(
                roche,
                degrade(-11, -4, 10, -16, "#A85E1E", "#E2982E", "#FFD24E", "#FFF6B2"),
            )
            with decoupe(roche):
                for _ in range(nombre(70)):
                    px, py = alea.uniform(-11, 11), alea.uniform(-20, 0)
                    remplir(
                        rect(px, py, 1.3, 1.1),
                        rgba(alea.choice(("#FFF6B2", "#C27A22", "#FFE27E")), 110),
                    )
            for l, h, yy in ((4.6, 1.5, -20.4), (3.8, 1.4, -21.8), (3.0, 1.5, -23.1)):
                remplir(
                    rect(-l, yy - h, 2 * l, h + 0.2),
                    degrade(-l, 0, l, 0, "#C27A22", "#FFD24E", "#FFF6B2"),
                )
            remplir(
                trace(
                    (-2.6, -24.4),
                    (-2.4, -28.2, -0.9, -29.6),
                    (-0.5, -34.6),
                    (0, -38.4),
                    (0.5, -34.6),
                    (0.9, -29.6),
                    (2.4, -28.2, 2.6, -24.4),
                ),
                degrade(-2.6, 0, 2.6, 0, "#C27A22", "#FFD24E", "#FFF6B2"),
            )
            for k in range(4):
                courbe(
                    -1.4 + 0.24 * k,
                    -29.0 - 1.2 * k,
                    0,
                    -28.6 - 1.2 * k,
                    1.4 - 0.24 * k,
                    -29.0 - 1.2 * k,
                    "#A85E1E",
                    0.24,
                )
            for px in (-2, 0, 4.0):  # pèlerins
                passant(
                    px - 13.4,
                    1.6,
                    1.12,
                    ("#FFFFFF", "#C22E3E", "#E28E2E")[int(abs(px)) % 3],
                    "#8E2E4E",
                    "#C28A62",
                    "#2A1622",
                    True,
                )

    # 1.3 -- Lac Inle ----------------------------------------------------------

    def lac():
        painter.fillRect(
            QRectF(0, 55.4, 100, 46),
            degrade(
                0, 55, 0, 94, "#FFE2AE", "#F2A8A2", "#A87EB8", "#4E5EA2", "#22306E"
            ),
        )
        alea = random.Random(116)
        reflets(SOLEIL[0], 56, 92, ("#FFFFFF", "#FFF2B2", "#FFE28E"), alea, 80, 12)
        vagues(57, 92, ("#FFE2C2", "#6E5EA2", "#F2B2B8", "#2E3A7E"), alea, 90, -2, 102)

    def maison(x, y, e):
        """Maison intha sur pilotis, en bambou tressé."""
        alea = random.Random(3)
        with repere(x, y, e):
            for px in (-9.4, -4.8, 0, 4.8, 9.4):
                ligne(px, -8, px, 1.6, "#5E3242", 0.8)
                ligne(px, 1.6, px + 0.3, 6, rgba("#5E3242", 90), 0.8)
            ligne(-11.6, -7.4, 11.6, -7.4, "#A86A4E", 1.1)
            mur = rect(-9.8, -17.4, 19.6, 9.8)
            remplir(mur, degrade(-10, 0, 10, 0, "#FFD8A2", "#D29A6E", "#8E5A52"))
            with decoupe(mur):
                for k in range(28):
                    ligne(
                        -10 + 0.9 * k, -18, -14 + 0.9 * k, -7, rgba("#6E3E3E", 110), 0.2
                    )
                    ligne(
                        -14 + 0.9 * k, -18, -10 + 0.9 * k, -7, rgba("#FFF2CE", 110), 0.2
                    )
            for px in (-6.8, 3.4):
                remplir(rect(px, -15.0, 3.6, 4.2), "#4E2A42")
                remplir(
                    rect(px + 0.4, -14.6, 2.8, 3.4),
                    degrade(0, -14.6, 0, -11, "#FFE28E", "#FFA84E"),
                )
            remplir(rect(-1.8, -15.4, 3.6, 7.8), "#6E3A42")
            toit = trace((-12.8, -16.4), (-7.6, -25.4), (7.6, -25.4), (12.8, -16.4))
            remplir(toit, degrade(0, -25, 0, -16, "#E2A86E", "#A8684E", "#6E3E46"))
            with decoupe(toit):
                for _ in range(nombre(70)):
                    px, py = alea.uniform(-12, 12), alea.uniform(-25, -17)
                    ligne(
                        px,
                        py,
                        px + 0.06 * px,
                        py + 1.8,
                        rgba(alea.choice(("#FFD8A2", "#5E2E3E")), 130),
                        0.2,
                    )
            ligne(-8.0, -25.4, 8.0, -25.4, "#5E2E3E", 0.7)
            for k, c in enumerate(
                ("#E2283E", "#FFC23E", "#2E9E8E", "#8E4EC2")
            ):  # tissus de lotus qui sèchent
                remplir(
                    trace(
                        (-10.6 + 2.3 * k, -7.2),
                        (-8.6 + 2.3 * k, -7.2),
                        (-8.8 + 2.3 * k, -3.2),
                        (-9.8 + 2.3 * k, -2.6),
                        (-10.6 + 2.3 * k, -3.4),
                    ),
                    c,
                )

    def jardins_flottants():
        alea = random.Random(5)
        for y, x1, x2 in ((66.0, 66, 103), (70.4, 72, 103)):
            remplir(
                trace((x1, y), (x2, y - 0.6), (x2, y + 1.7), (x1 + 0.6, y + 1.5)),
                degrade(0, y - 0.6, 0, y + 1.8, "#8EAE4E", "#4E5E3E"),
            )
            for k in range(int((x2 - x1) / 1.9)):
                px = x1 + 1.0 + 1.9 * k
                ligne(px, y + 0.4, px, y - 4.0, "#8E6A42", 0.22)
                feuillu(
                    px, y - 1.7, 0.95, 1.5, "#2E6E4A", "#5EA84E", "#C2E27E", alea, 0.5
                )
                for _ in range(2):
                    ovale(
                        px + alea.uniform(-0.7, 0.7),
                        y - alea.uniform(0.6, 3.0),
                        0.44,
                        0.44,
                        alea.choice(("#E2283E", "#FF6E3E", "#FFC23E")),
                    )

    # 1.4 -- Pêcheur intha -----------------------------------------------------

    def pecheur(x, y, e):
        peau, clair, sombre = "#C2845C", "#FFC896", "#7E4442"
        alea = random.Random(1950)
        with repere(x, y, e):
            # Pirogue très plate
            ovale(-3, 2.6, 34, 1.9, rgba("#1A1E52", 180))
            remplir(
                trace(
                    (-34, -4.0),
                    (-16, -0.8, 4, -1.0),
                    (18, -1.4, 28, -3.4),
                    (16, -2.6, 0, -2.8),
                    (-18, -3.0, -34, -4.0),
                ),
                "#5E2E32",
            )

            # Jambe d'appui, jambe rameuse
            ligne(12.6, -40.6, 20.0, 2.4, "#7E4A36", 1.0)  # aviron
            ligne(12.3, -40.6, 19.7, 2.4, "#F2BE86", 0.34)

            remplir(
                ruban(
                    lisser(
                        [(-1.4, -16.6), (-2.0, -10.4), (-1.0, -5.6), (-1.6, -1.8)], 9
                    ),
                    (2.4, 1.8, 1.4, 1.0),
                ),
                degrade(-4, 0, 1.4, 0, sombre, peau, clair),
            )
            remplir(
                trace(
                    (-2.8, -2.0), (-0.4, -2.4), (2.6, -1.4), (2.2, -0.5), (-2.8, -0.5)
                ),
                peau,
            )
            remplir(  # jambe levée, pied accroché à l'aviron
                trace(
                    (8.6, -21.4),
                    (11.6, -22.2, 13.6, -20.2),
                    (16.2, -16.0, 18.5, -11.0),
                    (20.8, -9.6, 22.8, -7.9),
                    (23.2, -6.7, 21.6, -6.7),
                    (18.6, -7.2, 16.4, -8.0),
                    (15.4, -8.8, 15.8, -10.2),
                    (12.0, -12.4, 11.2, -16.2),
                    (8.6, -15.6),
                ),
                degrade(9, -14, 16, -18, sombre, peau, clair),
            )
            for k in range(3):
                ligne(
                    21.2 + 0.5 * k,
                    -7.7 + 0.24 * k,
                    21.9 + 0.4 * k,
                    -7.2 + 0.12 * k,
                    rgba(sombre, 170),
                    0.18,
                )
            # Pantalon shan
            pantalon = trace(
                (-4.4, -24.0),
                (-5.2, -17, -4.4, -11.0),
                (-0.4, -10.6),
                (0.8, -14.4),
                (6.0, -16.0, 9.8, -15.8),
                (11.4, -18.6, 10.4, -21.4),
                (6.6, -22.0, 4.2, -24.4),
            )
            remplir(pantalon, degrade(-5, 0, 10, 0, "#8E3E2E", "#D86E3E", "#FFA85E"))
            for k in range(3):
                courbe(
                    -2.8 + 1.4 * k,
                    -22,
                    -2.4 + 1.2 * k,
                    -17,
                    -3.0 + 1.3 * k,
                    -12,
                    rgba("#6E2A2E", 130),
                    0.26,
                )
            # Chemise, écharpe de taille
            buste = trace(
                (-4.4, -36.4),
                (-5.4, -30, -4.4, -23.4),
                (0, -22.2, 4.4, -23.6),
                (5.4, -30, 4.4, -36.4),
                (0, -39.0, -4.4, -36.4),
            )
            remplir(buste, degrade(-5, 0, 5, 0, "#C2A8C2", "#FFF6EA", "#FFFFFF"))
            ligne(0.2, -37.4, 0.3, -24, "#C29EB2", 0.26)
            for k in range(4):
                ovale(0.8, -35.4 + 2.8 * k, 0.32, 0.32, "#C22E4E")
            remplir(
                trace(
                    (-4.6, -25.0),
                    (0, -23.6, 4.7, -25.0),
                    (4.6, -22.8),
                    (0, -21.6, -4.6, -22.8),
                ),
                "#C2283E",
            )
            remplir(
                trace((-3.0, -23.0), (-4.6, -18.6), (-2.6, -17.8), (-1.6, -22.6)),
                "#C2283E",
            )
            # Nasse conique
            with repere(-20.0, -23.0, 1, -12):
                cone = trace(
                    (-10.4, 19.4), (0, -25.0), (10.4, 19.4), (0, 22.6, -10.4, 19.4)
                )
                remplir(cone, rgba("#FFF2CE", 60))
                with decoupe(cone):
                    for k in range(-7, 8):
                        ligne(0, -25, 2.6 * k, 24, rgba("#FFFFFF", 190), 0.17)
                    for k in range(26):
                        yy = -22 + 1.75 * k
                        courbe(
                            -11,
                            yy,
                            0,
                            yy + 0.07 * (yy + 26),
                            11,
                            yy,
                            rgba("#FFFFFF", 150),
                            0.15,
                        )
                for s, c in ((-1, "#8E4E32"), (1, "#F2BE7E")):
                    ligne(0, -25, 10.4 * s, 19.4, c, 0.86)
                for s in (-0.36, 0.36):
                    ligne(0, -25, 10.4 * s, 20.9, "#C2824E", 0.6)
                for yy, l in ((-12.0, 3.0), (3.0, 6.5)):
                    trait(
                        trace((-l, yy), (0, yy + 0.35 * l, l, yy), ferme=False),
                        "#C2824E",
                        0.6,
                    )
                trait(
                    trace((-10.4, 19.4), (0, 23.0, 10.4, 19.4), (0, 16.4, -10.4, 19.4)),
                    "#A8623A",
                    0.86,
                )
                ovale(0, -25.2, 0.9, 0.9, "#5E2E32")
            # Bras tendus vers la nasse et l'aviron
            for pts, larg in (
                (
                    [(-3.8, -35.2), (-9.4, -34.4), (-13.4, -31.0), (-16.6, -28.2)],
                    (2.0, 1.8, 1.5, 1.2),
                ),
                (
                    [(3.8, -35.2), (8.4, -31.0), (11.2, -32.4), (13.6, -36.0)],
                    (2.0, 1.8, 1.5, 1.2),
                ),
            ):
                axe = lisser(pts, 9)
                m = ruban(axe, larg)
                m.addEllipse(QPointF(*pts[0]), larg[0], larg[0])
                m.setFillRule(Qt.FillRule.WindingFill)
                haut = min(p[1] for p in pts)
                remplir(
                    m,
                    degrade(
                        0, haut - 1.6, 0, haut + 7.4, "#FFFFFF", "#FFF2E6", "#B298BE"
                    ),
                )
                ovale(*axe[-1], 1.25, 1.15, peau)
                for k in range(3):
                    courbe(
                        axe[-1][0] - 0.9,
                        axe[-1][1] - 0.5 + 0.5 * k,
                        axe[-1][0],
                        axe[-1][1] - 0.7 + 0.5 * k,
                        axe[-1][0] + 0.9,
                        axe[-1][1] - 0.4 + 0.5 * k,
                        rgba(sombre, 190),
                        0.17,
                    )
            # Tête, thanaka et chapeau de bambou
            remplir(rect(-1.4, -40.0, 2.8, 3.0), sombre)
            remplir(
                trace((-1.8, -38.2), (0, -36.4, 1.8, -38.2), (0, -37.6, -1.8, -38.2)),
                "#FFFFFF",
            )
            ovale(0.2, -42.4, 3.0, 3.5, degrade(-2.8, 0, 3.2, 0, sombre, peau, clair))
            for px in (-1.1, 1.4):
                courbe(px - 0.7, -42.8, px, -43.4, px + 0.7, -42.8, "#2A1622", 0.36)
                courbe(px - 0.8, -44.0, px, -44.5, px + 0.8, -44.0, "#3E2028", 0.26)
            for px in (-1.7, 1.7):  # pâte de thanaka brossée sur les joues
                for k in range(3):
                    ligne(
                        px - 0.62,
                        -41.5 + 0.42 * k,
                        px + 0.62,
                        -41.7 + 0.42 * k,
                        rgba("#FFF2C2", 215),
                        0.34,
                    )
            remplir(trace((0.0, -42.6), (-0.4, -41.2), (0.8, -41.2)), rgba(sombre, 170))
            remplir(
                trace(
                    (-0.9, -40.6), (0.2, -40.2, 1.3, -40.6), (0.2, -39.2, -0.9, -40.6)
                ),
                "#FFFFFF",
            )
            chapeau = trace(
                (-8.6, -43.8),
                (-3.4, -46.8, 0.2, -50.2),
                (3.8, -46.8, 9.0, -43.8),
                (0.2, -42.8, -8.6, -43.8),
            )
            remplir(chapeau, degrade(-8, 0, 9, 0, "#A86A3E", "#F2C27E", "#FFF2C2"))
            with decoupe(chapeau):
                for k in range(-6, 7):
                    ligne(0.2, -50.2, 0.2 + 1.5 * k, -42.6, rgba("#8E5236", 130), 0.18)
                for k in range(3):
                    courbe(
                        -8 + 2 * k,
                        -44.6 - 1.4 * k,
                        0.2,
                        -44.2 - 1.4 * k,
                        8.4 - 2 * k,
                        -44.6 - 1.4 * k,
                        rgba("#8E5236", 130),
                        0.2,
                    )
            # Coque devant les pieds
            coque = trace(
                (-36.0, -5.2),
                (-18, -1.6, 0, -1.4),
                (18, -1.6, 30.0, -4.4),
                (24, 0.6, 14, 2.0),
                (-4, 3.4, -20, 2.0),
                (-30, 0.6, -36.0, -5.2),
            )
            remplir(coque, degrade(-36, 0, 30, 0, "#5E2E3E", "#A8623E", "#E2A06A"))
            courbe(-32, -2.6, -2, 1.8, 27, -2.0, rgba("#3E1A2E", 170), 0.3)
            trait(
                trace(
                    (-36.0, -5.2),
                    (-18, -1.6, 0, -1.4),
                    (18, -1.6, 30.0, -4.4),
                    ferme=False,
                ),
                "#FFD8A2",
                0.4,
            )
            for k in range(5):
                courbe(
                    -30 + 11 * k,
                    3.4,
                    -24 + 11 * k,
                    2.2,
                    -18 + 11 * k,
                    3.4,
                    "#FFE9CE",
                    0.4,
                )
            with repere(20.0, 1.8, 1, -9.4):  # pale de l'aviron, sous l'eau
                remplir(
                    trace(
                        (-0.5, 0),
                        (-1.5, 1.6, -1.5, 5.4),
                        (0, 7.6, 1.5, 5.4),
                        (1.5, 1.6, 0.5, 0),
                    ),
                    degrade(0, 0, 0, 7, "#C2865A", rgba("#5E4E7E", 60)),
                )
            for r in (2.6, 4.4):
                trait(
                    trace(
                        (20.4 - r, 3.0),
                        (20.4, 3.0 + 0.4 * r, 20.4 + r, 3.0),
                        ferme=False,
                    ),
                    rgba("#FFF2DC", 190),
                    0.3,
                )

    def lotus():
        for x, y, r in (
            (6, 88, 6.4),
            (17.0, 91.0, 5.2),
            (95, 89.6, 6.4),
            (84, 91.6, 4.6),
        ):
            ovale(x, y + 0.4, r, 0.28 * r, "#1E3E62")
            ovale(
                x,
                y,
                r,
                0.27 * r,
                degrade(x - r, 0, x + r, 0, "#2E7E6E", "#5EB27E", "#A8DE8E"),
            )
            for k in range(9):
                a = math.tau * k / 9
                ligne(
                    x,
                    y,
                    x + 0.86 * r * math.cos(a),
                    y + 0.22 * r * math.sin(a),
                    rgba("#E2FFC2", 140),
                    0.18,
                )
        for x, y, e in ((11.4, 86.8, 1.0), (90.0, 88.4, 0.9)):
            with repere(x, y, e):
                for n, r, c1, c2 in (
                    (9, 5.0, "#FF7EB2", "#FFE2EE"),
                    (6, 3.6, "#FFA8CE", "#FFFFFF"),
                ):
                    for k in range(n):
                        a = 68 * ((k + 0.5) / n * 2 - 1)
                        with repere(0, 0, 1, a):
                            remplir(
                                trace(
                                    (0, 0.4),
                                    (1.4, -0.5 * r, 0, -r),
                                    (-1.4, -0.5 * r, 0, 0.4),
                                ),
                                degrade(0, 0, 0, -r, c2, c1),
                            )
                ovale(0, -0.6, 1.1, 0.7, "#FFD23E")

    def frise():
        """Laque « yun » : rinceaux d'or et de vert gravés sur rouge."""
        painter.fillRect(
            QRectF(0, 93.2, 100, 6.8), degrade(0, 93, 0, 100, "#A81E2A", "#6E0E22")
        )
        for y, h, c in (
            (93.2, 0.6, "#1E0E16"),
            (93.9, 0.24, "#FFC84E"),
            (99.0, 0.24, "#FFC84E"),
            (99.4, 0.6, "#1E0E16"),
        ):
            painter.fillRect(QRectF(0, y, 100, h), QColor(c))
        for k in range(11):
            x = 5 + 9 * k
            forme = trace(
                (x - 3.0, 95.4),
                (x - 2.0, 95.4, x - 2.0, 94.5),
                (x + 2.0, 94.5),
                (x + 2.0, 95.4, x + 3.0, 95.4),
                (x + 3.0, 97.8),
                (x + 2.0, 97.8, x + 2.0, 98.7),
                (x - 2.0, 98.7),
                (x - 2.0, 97.8, x - 3.0, 97.8),
            )
            remplir(forme, "#1E0E16")
            trait(forme, "#FFC84E", 0.3)
            corolle(x, 96.6, 1.7, 8, 0, "#FFC84E", "#E2482E", 0.4)
            ovale(x, 96.6, 0.42, 0.42, "#1E0E16")
            for s in (-1, 1):  # rinceau vertical entre deux cartouches
                for t in (-1, 1):
                    remplir(
                        trace(
                            (x + 4.5, 96.6),
                            (
                                x + 4.5 + 1.5 * s,
                                96.6 + 0.5 * t,
                                x + 4.5 + 0.7 * s,
                                96.6 + 2.1 * t,
                            ),
                            (x + 4.5, 96.6 + 1.2 * t, x + 4.5, 96.6),
                        ),
                        "#4EB27E" if s == t else "#FFC84E",
                    )

    def drapeau():
        l, h = 22.5, 15.0
        with cadre_drapeau(l, h):
            for k, c in enumerate(("#FECB00", "#34B233", "#EA2839")):
                painter.fillRect(QRectF(0, k * h / 3, l, h / 3 + 0.05), QColor(c))
            remplir(etoile(l / 2, 0.535 * h, 0.367 * h), "#FFFFFF")

    # 1.5 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        montgolfiere(41.0, 14.6, 0.80, "#E2483E", "#FFD27E")
        montgolfiere(80.0, 19.0, 0.70, "#8E3E9E", "#FFB2A2")
        montgolfiere(93.4, 30.0, 0.48, "#E28E2E", "#FFF2B2")
        montgolfiere(52.0, 27.6, 0.36, "#2E8E9E", "#FFF2CE")
        bagan()
        rocher_dor(12.6, 47.6, 0.70)
        lac()
        maison(87.4, 63.4, 0.66)
        jardins_flottants()
        volee([(60, 15, 0.8), (64, 12.6, 0.6), (67.6, 16, 0.6)], "#5E2E6E")
        pecheur(48.6, 86.0, 0.98)
        lotus()
        assombrir_bords("#1E1246", 110)
        frise()
        drapeau()
    finally:
        painter.restore()
