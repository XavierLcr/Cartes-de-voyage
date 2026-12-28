################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.090 – Gibraltar                                                          #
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


def draw_gibraltar_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    Gibraltar et sa piste d'atterrissage posée en travers de la route : barrières
    baissées, piétons et cycliste attendent que l'avion passe au pied du Rocher. Les
    macaques de Barbarie, seuls singes sauvages d'Europe, en profitent pour chaparder
    une glace ; au loin, le détroit, l'Afrique et le phare d'Europa Point.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (56.0, 11.0)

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

    def voilier(
        x, y, e, grand="#FFF6E2", foc="#F7B79C", coque="#B53A3E", eau="#0A4668"
    ):
        ovale(x, y + 0.3 * e, 2.6 * e, 0.34 * e, rgba(eau, 130))
        for h in (0.6, 1.6, 2.6):
            ligne(
                x - 0.9 * e,
                y + h * e,
                x + 1.1 * e,
                y + h * e,
                rgba(grand, 120),
                0.2 * e,
            )
        ligne(x, y - 0.4 * e, x, y - 6.6 * e, "#6B4A44", 0.18 * e)
        remplir(
            trace(
                (x + 0.25 * e, y - 6.4 * e),
                (x + 2.0 * e, y - 3.4 * e, x + 2.5 * e, y - 1.1 * e),
                (x + 0.25 * e, y - 1.0 * e),
            ),
            grand,
        )
        remplir(
            trace(
                (x - 0.25 * e, y - 5.7 * e),
                (x - 1.6 * e, y - 3.0 * e, x - 1.9 * e, y - 1.1 * e),
                (x - 0.25 * e, y - 1.0 * e),
            ),
            foc,
        )
        remplir(
            trace(
                (x - 2.3 * e, y - 0.7 * e),
                (x + 2.6 * e, y - 0.8 * e),
                (x + 1.7 * e, y + 0.35 * e),
                (x - 1.6 * e, y + 0.35 * e),
            ),
            coque,
        )
        ligne(x - 2.3 * e, y - 0.7 * e, x + 2.6 * e, y - 0.8 * e, "#FFF3DC", 0.24 * e)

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

    # 1.2 -- Ciel et détroit ---------------------------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 60),
            degrade(0, 0, 0, 48, "#0E62CE", "#3EA2F0", "#A2DEF6", "#F2F6E2"),
        )
        halo(*SOLEIL, 44, 34, "#FFFBD2", 235)
        rayons(*SOLEIL, 34, 120, "#FFFFF0", 54)
        ovale(*SOLEIL, 5.2, 5.2, "#FFFFF2")
        alea = random.Random(1704)
        for x, y, l, h in ((8, 27, 9, 2.2), (91, 8, 9, 2.4), (28, 32.6, 6, 1.3)):
            nuage(x, y, l, h, "#FFFFFF", "#F2FAFF", "#9ECBEE", alea, 30)
        volee(((44, 30, 0.7), (41, 27.6, 0.6), (47.4, 27.0, 0.55)), "#FFFFFF")

    def detroit():
        alea = random.Random(14)
        montagne(
            ((-4, 40), (4, 37.0), (9, 39), (16, 35.4), (22, 39), (30, 38.2), (40, 41)),
            43.4,
            "#A8C6E2",
            "#7E9ECA",
            alea,
        )
        remplir(
            rect(-1, 43, 102, 22),
            degrade(0, 43, 0, 62, "#0E62B0", "#1E9ED2", "#5ED2DE"),
        )
        vagues(43.4, 60, ("#FFFFFF", "#9EE6F0", "#0E5EA8"), alea, 170, -1, 60)
        reflets(SOLEIL[0], 43.4, 58, ("#FFFFFF", "#F2FFF2"), alea, 80, 1.6)
        # Cargo du détroit
        with repere(8.6, 45.4, 0.8):
            remplir(
                trace((-7.6, -1.4), (7.4, -1.4), (6.4, 1.0), (-6.4, 1.0)),
                degrade(0, -1.4, 0, 1, "#D2404A", "#7E1E32"),
            )
            for k in range(6):
                remplir(
                    rect(-5.6 + 1.6 * k, -2.9, 1.4, 1.5),
                    ("#FFC23E", "#2E8EC2", "#F2F2F2", "#E2603E")[k % 4],
                )
                remplir(
                    rect(-5.6 + 1.6 * k, -4.3, 1.4, 1.3),
                    ("#2E8E6E", "#F2F2F2", "#E2603E")[k % 3],
                )
            remplir(rect(4.6, -5.2, 2.2, 3.8), "#FFFFFF")
        voilier(20.0, 49.0, 0.44, "#FFFFFF", "#F2B49C", "#B53A3E", "#0A4668")
        for x, y, e, s in ((27.4, 53.6, 0.9, 1), (32.4, 52.0, 0.7, 1)):  # dauphins
            with repere(x, y, e, 0, s):
                remplir(
                    trace(
                        (-3.4, 0.8),
                        (-2.4, -3.0, 1.2, -2.8),
                        (3.0, -2.5, 3.8, -0.9),
                        (1.8, -1.2, -0.4, -0.2),
                        (-1.8, 0.4, -3.4, 0.8),
                    ),
                    degrade(0, -3, 0, 1, "#5E7EA2", "#D8E8F2"),
                )
                remplir(trace((-0.4, -2.6), (-1.4, -4.2), (0.8, -2.8)), "#4E6E92")
                halo(-3.0, 1.0, 2.0, 0.6, "#FFFFFF", 230)
                halo(3.6, 0.6, 1.6, 0.5, "#FFFFFF", 230)

    # 1.3 -- Le Rocher ---------------------------------------------------------

    def rocher_gibraltar():
        alea = random.Random(426)
        profil = [
            (37.0, 62),
            (38.6, 55),
            (41.0, 47),
            (42.0, 39),
            (44.0, 31),
            (46.4, 24),
            (49.6, 19.4),
            (52.4, 17.6),
            (57, 20.8),
            (62, 23.6),
            (67, 22.0),
            (72, 20.0),
            (77, 22.6),
            (83, 27.4),
            (90, 34),
            (96, 40.4),
            (104, 46),
        ]
        bord = [profil[0]]
        for a, b in zip(profil, profil[1:]):
            bord += zigzag(*a, *b, 6, 0.3, alea)[1:]
        roc = trace(*bord, (104, 64), (37, 64))
        remplir(roc, degrade(38, 0, 100, 0, "#FFF6E0", "#D8CCC4", "#B2AAAE", "#8E92A2"))
        with decoupe(roc):
            for _ in range(nombre(190)):  # falaise claire de la face nord
                x = alea.uniform(37, 60)
                y = alea.uniform(18, 56)
                c = alea.choice(("#8E8290", "#FFFFFF", "#B8A69E", "#6E6A7E"))
                ligne(
                    x,
                    y,
                    x - alea.uniform(-0.2, 0.9),
                    y + alea.uniform(1.4, 5),
                    rgba(c, 140),
                    alea.uniform(0.2, 0.55),
                )
            # Maquis du versant ouest
            maquis = trace(
                (55, 64),
                (53.0, 44),
                (56, 32),
                (54.6, 22.4),
                (60, 23.4),
                (72, 20.6),
                (84, 28),
                (104, 46.4),
                (104, 64),
            )
            remplir(maquis, degrade(0, 22, 0, 58, "#8EB05A", "#5E8E4A", "#3E6E46"))
            for _ in range(nombre(75)):
                x = alea.uniform(55, 101)
                y = alea.uniform(max(23, 0.62 * x - 22), 53)
                feuillu(
                    x,
                    y,
                    alea.uniform(1.0, 2.0),
                    alea.uniform(0.6, 1.1),
                    "#3E6E42",
                    "#6EA04C",
                    "#B8D25E",
                    alea,
                    0.7,
                )
            for x1, y1, x2, y2 in (
                (57, 30, 62, 40),
                (66, 25, 70, 36),
                (77, 27, 82, 38),
                (86, 35, 90, 44),
            ):
                for k in range(3):
                    courbe(
                        x1 + 1.2 * k,
                        y1 + k,
                        x1 + 2,
                        (y1 + y2) / 2,
                        x2 + 1.1 * k,
                        y2 - k,
                        rgba("#EFE4D8", 200),
                        0.7,
                    )
            courbe(50, 21, 45, 40, 40, 62, rgba("#FFFFFF", 130), 1.4)
        # Antenne et téléphérique
        remplir(rect(70.4, 17.6, 3.2, 2.6), degrade(70, 0, 74, 0, "#FFFFFF", "#C2C6D2"))
        ligne(72, 17.6, 72, 14.6, "#D2404A", 0.3)
        ligne(73.4, 18.8, 90, 50, "#4E4E62", 0.18)
        for t in (0.34, 0.68):
            x, y = 73.4 + 16.6 * t, 18.8 + 31.2 * t
            ligne(x, y, x, y + 1.3, "#4E4E62", 0.2)
            remplir(rect(x - 1.4, y + 1.2, 2.8, 2.1), "#E2303E")
            remplir(rect(x - 1.1, y + 1.5, 2.2, 0.9), "#D2F0FF")

    def chateau_maure(x, y, e):
        with repere(x, y, e):
            mur = rect(-4.4, -7.4, 8.8, 8)
            moellons(
                mur,
                (-4.4, -7.4, 4.4, 0.6),
                1.5,
                0.8,
                ("#F2C892", "#D8A472", "#C28E62"),
                "#8E5E4A",
                8,
            )
            remplir(rect(1.6, -7.4, 2.8, 8), rgba("#5E2E3E", 70))
            for k in range(5):
                remplir(rect(-4.4 + 1.9 * k, -8.8, 1.2, 1.5), "#E8BC86")
            for px, py in ((-2.0, -4.8), (1.4, -4.8), (-0.3, -2.0)):
                remplir(rect(px, py, 0.7, 1.4), "#5E3A3E")
            ligne(0, -8.0, 0, -13.4, "#8E7E7E", 0.3)
            with repere(0.1, -13.4, 0.5):
                for k, c in enumerate(("#FFFFFF", "#FFFFFF", "#DA000C")):
                    remplir(rect(0, 1.4 * k, 8, 1.45), c)

    def ville():
        alea = random.Random(33)
        for rang, (y, h) in enumerate(((53.4, 3.6), (56.6, 4.4), (59.6, 4.8))):
            x = 54 - 5 * rang
            while x < 102:
                l = alea.uniform(2.8, 5.0)
                hh = h * alea.uniform(0.7, 1.35)
                c = alea.choice(
                    (
                        "#FFF2D2",
                        "#FFD8A8",
                        "#F2B49E",
                        "#FFE27E",
                        "#D8EAF2",
                        "#F29E8E",
                        "#FFFFFF",
                    )
                )
                remplir(
                    rect(x, y - hh, l, hh + 5),
                    degrade(x, 0, x + l, 0, c, mix(c, "#6E5A7E", 0.3)),
                )
                remplir(
                    trace(
                        (x - 0.3, y - hh),
                        (x + 0.5, y - hh - 0.9),
                        (x + l - 0.5, y - hh - 0.9),
                        (x + l + 0.3, y - hh),
                    ),
                    "#C8583E" if alea.random() < 0.7 else "#8E9EB2",
                )
                for i in range(int(l / 1.1)):
                    for j in range(int(hh / 1.5)):
                        px, py = x + 0.5 + 1.1 * i, y - hh + 0.6 + 1.5 * j
                        remplir(rect(px, py, 0.5, 0.8), "#4E6E92")
                        remplir(rect(px - 0.2, py, 0.18, 0.8), "#3E8E6E")
                x += l + 0.1

    def phare(x, y, e):
        """Phare d'Europa Point, rouge et blanc."""
        with repere(x, y, e):
            remplir(
                trace((-1.7, 0), (-1.2, -12), (1.2, -12), (1.7, 0)),
                degrade(-1.6, 0, 1.6, 0, "#FFFFFF", "#C2CAD8"),
            )
            remplir(
                trace((-1.5, -4.4), (-1.36, -8.0), (1.36, -8.0), (1.5, -4.4)),
                degrade(-1.6, 0, 1.6, 0, "#F2404A", "#A81E32"),
            )
            remplir(rect(-1.8, -12.8, 3.6, 0.8), "#FFFFFF")
            remplir(rect(-0.9, -14.8, 1.8, 2.1), "#FFE88E")
            remplir(trace((-1.3, -14.7), (0, -16.6), (1.3, -14.7)), "#FFFFFF")

    # 1.4 -- La piste et la route ----------------------------------------------

    def piste():
        alea = random.Random(9)
        remplir(
            trace((-2, 60.4), (34, 59.6), (102, 60.0), (102, 97), (-2, 97)),
            degrade(0, 60, 0, 95, "#A8C268", "#8EB052", "#6E9446"),
        )
        trait(trace((-2, 60.2), (34, 59.4), ferme=False), "#F2E6C8", 0.7)
        remplir(rect(-1, 63.4, 102, 11.2), degrade(0, 63, 0, 75, "#7E8496", "#5E6276"))
        for _ in range(nombre(110)):
            x, y = alea.uniform(-1, 101), alea.uniform(63.8, 74.2)
            ligne(
                x,
                y,
                x + alea.uniform(1, 5),
                y,
                rgba(alea.choice(("#4A4E62", "#9EA4B4")), 80),
                0.18,
            )
        for y in (64.1, 73.8):
            remplir(rect(-1, y, 102, 0.42), "#FFFFFF")
        for k in range(9):
            remplir(rect(-3 + 13 * k, 68.6, 7.6, 0.8), "#FFFFFF")
        for k in range(17):  # balises
            for y in (62.9, 75.3):
                ovale(1 + 6.2 * k, y, 0.32, 0.26, "#FFE27E")
        # Route perpendiculaire
        route = trace((51.6, 60.2), (59.4, 60.2), (80, 97), (27, 97))
        with decoupe(rect(-1, 75.6, 102, 22)):
            remplir(route, degrade(0, 75, 0, 95, "#6E7286", "#52566A"))
            for s, x1, x2 in ((-1, 43.2, 28.6), (1, 67.6, 78.4)):
                ligne(x1, 75.6, x2, 95, "#FFFFFF", 0.6)
        with decoupe(rect(-1, 58, 102, 4.8)):
            remplir(route, "#7E8496")
        for k in range(4):  # passage pour piétons au ras de la piste
            remplir(
                trace(
                    (45.4 + 5.6 * k, 76.4),
                    (48.6 + 5.6 * k, 76.4),
                    (48.6 + 6.0 * k, 78.6),
                    (44.8 + 6.0 * k, 78.6),
                ),
                "#FFFFFF",
            )

    def avion(x, y, e):
        """Court-courrier qui touche la piste."""
        blanc, ombre, orange, gris = "#FFFFFF", "#C2CCDE", "#FF6A1E", "#5E667E"
        with repere(x, y, e, -3):
            halo(0, 11.4, 30, 1.5, "#2E3246", 150)
            # Dérive et aile éloignée
            remplir(
                trace((-21.0, -1.6), (-27.6, -13.4), (-23.4, -13.4), (-13.4, -2.6)),
                degrade(-27, 0, -14, 0, orange, "#F23E1E"),
            )
            remplir(trace((3.6, -0.6), (-2.6, -6.2), (0.4, -6.4), (10.0, -0.8)), ombre)
            for px in (-3.6, 17.6):  # trains
                ligne(px, 3.0, px - 0.3, 6.6, gris, 0.7)
                for d in (-0.9, 0.7):
                    ovale(px - 0.3 + d, 7.2, 1.05, 1.1, "#22242E")
                    ovale(px - 0.3 + d, 7.2, 0.4, 0.42, "#D2D8E4")
            fuselage = trace(
                (-26.4, -1.6),
                (-20, -3.6, -12, -3.8),
                (16, -3.8),
                (22.6, -3.6, 25.8, -0.4),
                (26.4, 1.0, 23.4, 2.2),
                (18, 3.8, 10, 3.8),
                (-10, 3.8),
                (-19, 3.0, -26.4, -1.6),
            )
            remplir(fuselage, degrade(0, -4, 0, 4, blanc, blanc, ombre, "#8E9AB4"))
            with decoupe(fuselage):
                remplir(trace((-28, -6), (-13.8, -6), (-20.0, 5), (-28, 5)), orange)
                remplir(rect(-28, 1.9, 56, 0.6), orange)
            for k in range(17):
                remplir(rect(-12.2 + 1.76 * k, -1.7, 0.86, 1.3), "#3E5278")
            for px in (-14.4, 17.8):
                trait(rect(px, -2.0, 1.4, 3.4), "#8E9AB4", 0.2)
            remplir(
                trace((20.4, -2.6), (23.2, -2.5), (24.8, -0.9), (21.0, -0.9)), "#2E3E62"
            )
            ligne(22.2, -2.6, 22.4, -0.9, blanc, 0.22)
            # Empennage, aile proche et réacteur
            remplir(
                trace((-23.6, -1.4), (-30.0, 0.4), (-27.0, 1.0), (-18.8, -0.4)),
                degrade(0, -1.4, 0, 1, blanc, ombre),
            )
            remplir(
                trace(
                    (1.2, 1.8),
                    (6.8, 1.8),
                    (7.6, 4.4),
                    (6.6, 5.6),
                    (0.4, 5.4),
                    (-0.6, 3.8),
                ),
                degrade(0, 1.8, 0, 5.6, blanc, "#8E9AB4"),
            )
            ovale(7.0, 3.7, 0.8, 1.86, "#2E3246")
            ovale(7.1, 3.7, 0.36, 0.9, "#B8C2D6")
            remplir(
                trace((6.4, 0.4), (-7.6, 7.4), (-12.0, 7.6), (-6.4, 0.6)),
                degrade(0, 0, 0, 7.6, blanc, ombre, "#A2AEC6"),
            )
            remplir(
                trace((-12.0, 7.6), (-13.2, 5.4), (-11.8, 5.4), (-10.4, 7.5)), orange
            )
            for px, py in ((25.4, 1.2), (4.6, 1.2)):
                halo(px, py, 4.4, 3.6, "#FFFBD2", 240)
                ovale(px, py, 0.6, 0.6, "#FFFFFF")
            for k in range(7):  # fumée des pneus
                halo(
                    -6.6 - 2.3 * k,
                    8.0 - 0.3 * k,
                    2.6 + 0.4 * k,
                    1.3 + 0.2 * k,
                    "#FFFFFF",
                    215 - 24 * k,
                )

    def feu_et_barriere():
        for x, sens in ((38.0, 1), (75.4, -1)):  # barrières baissées
            with repere(x, 86.4, 1, 0, sens):
                remplir(
                    rect(-1.7, -6.8, 3.0, 7.4),
                    degrade(-1.7, 0, 1.3, 0, "#FFE27E", "#E2A21E"),
                )
                ligne(0, -5.4, 17.4, -5.0, "#FFFFFF", 1.5)
                for k in range(6):
                    ligne(
                        1.6 + 2.8 * k,
                        -5.36 + 0.06 * k,
                        2.8 + 2.8 * k,
                        -5.33 + 0.06 * k,
                        "#E2202E",
                        1.5,
                    )
                ovale(17.6, -5.0, 0.9, 0.9, "#E2202E")
        with repere(81.4, 86.6):  # feu rouge clignotant
            ligne(0, 0.4, 0, -12, "#3E4256", 0.9)
            remplir(rect(-2.7, -17.4, 5.4, 5.6), "#22242E")
            halo(-1.2, -14.6, 3.6, 3.4, "#FF4E3E", 230)
            ovale(-1.2, -14.6, 1.05, 1.05, "#FF3A2E")
            ovale(1.3, -14.6, 1.05, 1.05, "#7E1E26")
            ovale(-1.5, -15.0, 0.34, 0.34, "#FFFFFF")

    # 1.5 -- Ceux qui attendent ------------------------------------------------

    def pieton(x, y, e, haut, bas, peau, coiffe, sens=1, sac=None):
        """Passant de dos, vu à mi-distance."""
        with repere(x, y, e, 0, sens):
            halo(0, 0.2, 2.6, 0.5, "#2E3246", 150)
            for s in (-1, 1):
                remplir(
                    trace(
                        (0.1 * s, -5.6),
                        (0.25 * s, -0.2),
                        (1.25 * s, -0.2),
                        (1.5 * s, -5.6),
                    ),
                    bas if s < 0 else mix(bas, "#1E1A3E", 0.25),
                )
                ovale(0.8 * s, 0, 0.72, 0.4, "#2A2632")
            remplir(
                trace(
                    (-1.7, -5.2),
                    (-2.0, -9.4),
                    (-1.2, -10.4, 0, -10.4),
                    (1.2, -10.4, 2.0, -9.4),
                    (1.7, -5.2),
                ),
                degrade(
                    -2,
                    0,
                    2,
                    0,
                    mix(haut, "#FFFFFF", 0.25),
                    haut,
                    mix(haut, "#2A1A4E", 0.25),
                ),
            )
            for s in (-1, 1):
                ligne(1.8 * s, -9.3, 2.3 * s, -5.6, haut, 0.9)
                ovale(2.35 * s, -5.1, 0.45, 0.45, peau)
            remplir(rect(-0.5, -11.0, 1.0, 1.0), peau)
            ovale(0, -12.0, 1.2, 1.35, coiffe)
            if sac:
                remplir(
                    trace((-1.3, -9.6), (1.3, -9.6), (1.5, -5.8), (-1.5, -5.8)), sac
                )
                ligne(-1.1, -7.4, 1.1, -7.4, rgba("#FFFFFF", 200), 0.2)

    def cycliste(x, y, e):
        with repere(x, y, e):
            halo(0, 0.2, 5.6, 0.6, "#2E3246", 150)
            for px in (-3.0, 3.0):
                roue = QPainterPath()
                roue.addEllipse(QPointF(px, -2.3), 2.2, 2.2)
                trait(roue, "#22242E", 0.4)
                for k in range(4):
                    a = math.pi * k / 4
                    ligne(
                        px + 2.1 * math.cos(a),
                        -2.3 + 2.1 * math.sin(a),
                        px - 2.1 * math.cos(a),
                        -2.3 - 2.1 * math.sin(a),
                        rgba("#8E96AA", 200),
                        0.12,
                    )
            trait(
                trace(
                    (-3, -2.3),
                    (-1.2, -5.6),
                    (2.3, -5.4),
                    (0, -2.3),
                    (-3, -2.3),
                    ferme=False,
                ),
                "#1E9EA8",
                0.5,
            )
            ligne(3, -2.3, 2.1, -6.6, "#1E9EA8", 0.5)
            ligne(-1.2, -5.6, 0, -2.3, "#1E9EA8", 0.4)
            courbe(2.1, -6.6, 2.8, -7.2, 3.3, -6.6, "#22242E", 0.4)
            ligne(-0.8, -6.6, 1.3, -4.0, "#F2C8A2", 1.0)
            ligne(1.3, -4.0, 0.7, 0, "#F2C8A2", 0.8)
            remplir(
                trace(
                    (-1.8, -6.0), (-1.6, -9.6, 0.2, -11.0), (2.0, -10.4), (0.8, -6.0)
                ),
                degrade(0, -11, 0, -6, "#FFD23E", "#F28E1E"),
            )
            ligne(1.2, -9.8, 2.6, -7.0, "#F2C8A2", 0.7)
            ovale(1.4, -12.2, 1.15, 1.3, "#F2C8A2")
            remplir(
                trace(
                    (-0.1, -12.2), (0.1, -14.2, 1.6, -14.1), (2.9, -13.8, 2.8, -12.6)
                ),
                "#E2303E",
            )

    # 1.6 -- Macaques ----------------------------------------------------------

    def macaque(x, y, e, sens=1, bebe=False, glace=False):
        """Macaque de Barbarie assis, sans queue."""
        clair, moyen, sombre, face = "#EACB8E", "#C0935A", "#7E583C", "#F0B49E"
        with repere(x, y, e, 0, sens):
            halo(0, 0.3, 9, 1.1, "#2E3246", 170)
            dos = trace(
                (-7.4, 0),
                (-10.0, -8, -6.4, -14.4),
                (-3.4, -19.4, 2.0, -19.0),
                (6.0, -18.0, 6.4, -11.6),
                (6.6, -5, 6.0, 0),
                (0, 1.0, -7.4, 0),
            )
            remplir(dos, degrade(-8, 0, 7, 0, moyen, clair, moyen))
            halo(3.0, -9.6, 3.4, 6.4, "#FFF0CC", 220)
            pelage(
                [(-8.0, -10), (-6.4, -14), (-2, -17)],
                1.8,
                1.5,
                -0.6,
                0.8,
                (sombre, clair, "#E8B870"),
                0.24,
                4,
                70,
            )
            pelage(
                [(-7.6, -2), (-8.4, -6), (-7.6, -10)],
                1.8,
                1.4,
                -0.3,
                0.9,
                (sombre, clair),
                0.24,
                5,
                50,
            )
            cuisse = trace(
                (-5.6, 0.2),
                (-7.0, -8.6, 0.4, -8.8),
                (5.4, -8.0, 5.0, -2.6),
                (4.6, 0.6, -5.6, 0.2),
            )
            remplir(cuisse, degrade(-5, -8, 4, 0, clair, moyen, sombre))
            remplir(
                trace(
                    (2.0, -1.2),
                    (4.6, -2.0, 7.8, -0.8),
                    (8.8, 0.4, 7.8, 0.8),
                    (3.0, 0.9, 2.0, -1.2),
                ),
                sombre,
            )
            if glace:  # le bras tend le cornet volé
                remplir(
                    ruban(
                        lisser([(3.0, -14.6), (8.2, -11.8), (10.0, -15.4)], 9),
                        (2.0, 1.6, 1.0),
                    ),
                    degrade(3, 0, 10, 0, moyen, clair),
                )
                remplir(
                    trace((8.9, -16.8), (11.7, -16.8), (10.4, -11.6)),
                    degrade(9, 0, 12, 0, "#F2C27A", "#B8783E"),
                )
                for d in (-0.6, 0.2):
                    ligne(9.6 + d, -16.6, 10.6 + 0.4 * d, -13.0, "#A8683A", 0.16)
                for px, py, c in (
                    (9.5, -17.9, "#FF9EB8"),
                    (11.2, -17.9, "#FFF2C2"),
                    (10.3, -19.4, "#8EDAC2"),
                ):
                    ovale(
                        px,
                        py,
                        1.35,
                        1.25,
                        degrade(px - 1, 0, px + 1.4, 0, "#FFFFFF", c),
                    )
                ovale(10.0, -15.0, 1.1, 0.95, sombre)
            elif not bebe:  # bras autour du petit
                remplir(
                    ruban(
                        lisser([(3.0, -14.6), (8.6, -11.0), (10.4, -6.0)], 9),
                        (2.0, 1.7, 1.0),
                    ),
                    degrade(3, 0, 11, 0, moyen, clair),
                )
                ovale(10.4, -5.6, 1.1, 0.95, sombre)
            else:
                remplir(
                    ruban(
                        lisser([(3.0, -13.6), (7.0, -9.0), (5.6, -4.0)], 9),
                        (1.8, 1.4, 0.9),
                    ),
                    degrade(2, 0, 7, 0, moyen, clair),
                )
                ovale(5.6, -3.7, 1.0, 0.9, sombre)
            with repere(3.2, -21.4, 1.0 if not bebe else 1.16):
                for s in (-1, 1):
                    ovale(4.9 * s, -0.4, 1.2, 1.5, face)
                for k in range(30):  # fourrure
                    t = math.radians(-220 + 260 * k / 29)
                    remplir(
                        trace(
                            (4.0 * math.cos(t - 0.16), 4.1 * math.sin(t - 0.16)),
                            (6.1 * math.cos(t), 6.0 * math.sin(t)),
                            (4.0 * math.cos(t + 0.16), 4.1 * math.sin(t + 0.16)),
                        ),
                        (moyen, clair, "#E8B870")[k % 3],
                    )
                ovale(0, -0.3, 4.9, 5.0, degrade(0, -5, 0, 5, moyen, clair))
                visage = trace(
                    (0, -2.6),
                    (2.0, -3.9, 3.5, -1.4),
                    (3.7, 0.8, 2.6, 2.6),
                    (1.9, 4.8, 0, 4.8),
                    (-1.9, 4.8, -2.6, 2.6),
                    (-3.7, 0.8, -3.5, -1.4),
                    (-2.0, -3.9, 0, -2.6),
                )
                remplir(visage, degrade(0, -3, 0, 5, "#F8CDB8", face, "#D88E7E"))
                for s in (-1, 1):
                    ovale(1.55 * s, -0.7, 0.95, 0.88, "#7E4636")
                    ovale(1.55 * s, -0.7, 0.74, 0.72, "#D8923E")
                    ovale(1.6 * s, -0.7, 0.42, 0.44, "#140C12")
                    ovale(1.45 * s, -0.95, 0.18, 0.18, "#FFFFFF")
                    courbe(0.6 * s, -1.9, 1.7 * s, -2.7, 2.9 * s, -1.6, sombre, 0.55)
                    ovale(0.36 * s, 1.5, 0.2, 0.26, "#7E3E36")
                courbe(-1.3, 3.0, 0, 3.8, 1.3, 3.0, "#7E3E36", 0.3)
                pelage(
                    [(-3.0, 3.6), (0, 5.0), (3.0, 3.6)],
                    1.0,
                    1.2,
                    0,
                    0.9,
                    ("#FFF2D8", clair),
                    0.24,
                    6,
                    30,
                )

    def muret():
        contour = trace((-2, 97), (-2, 85.4), (30.6, 85.0), (31.6, 97))
        moellons(
            contour,
            (-2, 85, 32, 97),
            4.4,
            2.6,
            ("#FFF0D2", "#EAD2AE", "#DABE9C", "#CBAE92"),
            "#8E7266",
            5,
        )
        remplir(
            trace((-2, 84.6), (31.4, 84.2), (31.8, 86.0), (-2, 86.4)),
            degrade(0, 84, 0, 86.4, "#FFFBEA", "#E2CAA8"),
        )
        for x, y in ((26.6, 92.8), (4, 94.0), (15.6, 93.6)):  # ibéris de Gibraltar
            for a in (-150, -100, -50, -20):
                feuille(x, y, a, 2.8, 0.5, "#6EA24E", "#C2E08A")
            for k in range(9):
                t = 0.7 * k
                corolle(
                    x + 1.7 * math.cos(t) * (k > 0),
                    y - 2.2 + 1.0 * math.sin(t) * (k > 0),
                    0.72,
                    4,
                    20 * k,
                    "#E2B2EE",
                    "#FFFFFF",
                    0.6,
                )

    # 1.7 -- Cabine, frise et drapeau ------------------------------------------

    def cabine(x, y, e):
        rouge, sombre = "#E2202E", "#9E1228"
        with repere(x, y, e):
            halo(0, 0.3, 5, 0.8, "#2E3246", 180)
            remplir(
                rect(-3.6, -15.4, 7.2, 15.8),
                degrade(-3.6, 0, 3.6, 0, "#FF4E4E", rouge, sombre),
            )
            remplir(
                trace(
                    (-4.0, -15.2), (-4.0, -16.2), (0, -18.6, 4.0, -16.2), (4.0, -15.2)
                ),
                degrade(-4, 0, 4, 0, "#FF4E4E", sombre),
            )
            remplir(rect(-2.9, -15.0, 5.8, 1.3), "#FFF6DA")
            for i in range(3):
                for j in range(6):
                    remplir(
                        rect(-2.6 + 1.8 * i, -12.9 + 1.9 * j, 1.5, 1.6),
                        degrade(0, -13, 0, -1, "#E2F6FF", "#8EC2DA"),
                    )
            remplir(rect(-3.9, -0.6, 7.8, 1.2), sombre)

    def frise():
        """Château et clé des armoiries de Gibraltar."""
        remplir(rect(-1, 94.0, 102, 8), "#FFFFFF")
        remplir(rect(-1, 98.4, 102, 3), "#DA000C")
        remplir(rect(-1, 94.0, 102, 0.5), "#F2C23E")
        for k in range(13):
            x = 2.0 + 8.2 * k
            remplir(rect(x - 2.0, 96.4, 4.0, 2.1), "#DA000C")
            for d, h in ((-1.6, 1.5), (0, 2.1), (1.6, 1.5)):
                remplir(rect(x + d - 0.6, 96.6 - h * 0.7, 1.2, h), "#DA000C")
                for s in (-0.42, 0.42):
                    remplir(
                        rect(x + d + s - 0.17, 96.3 - h * 0.7, 0.34, 0.4), "#DA000C"
                    )
            for d in (-1.3, 0, 1.3):
                remplir(
                    trace(
                        (x + d - 0.36, 98.5),
                        (x + d - 0.36, 97.6),
                        (x + d, 97.1, x + d + 0.36, 97.6),
                        (x + d + 0.36, 98.5),
                    ),
                    "#22121A",
                )
            ligne(x + 4.1, 95.6, x + 4.1, 99.4, "#F2B81E", 0.34)
            ovale(x + 4.1, 95.6, 0.72, 0.72, "#F2B81E")
            ovale(x + 4.1, 95.6, 0.34, 0.34, "#FFFFFF")
            for y in (98.9, 99.5):
                ligne(x + 4.1, y, x + 4.9, y, "#F2B81E", 0.3)

    def drapeau():
        l, h = 22.0, 11.0
        rouge, or_ = "#DA000C", "#F8D80E"
        with cadre_drapeau(20.8, 10.4):
            painter.scale(10.4 / h, 10.4 / h)
            remplir(rect(0, 0, l, h), "#FFFFFF")
            remplir(rect(0, 2 * h / 3, l, h / 3), rouge)
            with repere(l / 2, 7.2):
                for x, y, w, t in (
                    (-3.2, -3.6, 6.4, 3.6),
                    (-1.0, -6.1, 2.0, 4),
                    (-2.6, -5.7, 1.3, 3),
                    (1.3, -5.7, 1.3, 3),
                ):
                    remplir(rect(x, y, w, t), rouge)
                    n = 3 if w < 3 else 7
                    for k in range(n):
                        remplir(
                            rect(x + (w - 0.3) * k / (n - 1), y - 0.36, 0.3, 0.4), rouge
                        )
                trait(trace((-3.2, -3.6), (3.2, -3.6), ferme=False), "#7E0008", 0.12)
                for x, y, r in (
                    (0, -0.4, 0.62),
                    (-1.85, -0.5, 0.48),
                    (1.85, -0.5, 0.48),
                    (0, -4.1, 0.3),
                    (-1.95, -4.1, 0.28),
                    (1.95, -4.1, 0.28),
                ):
                    remplir(
                        trace(
                            (x - r, y),
                            (x - r, y - 1.0 * r),
                            (x, y - 2.2 * r, x + r, y - 1.0 * r),
                            (x + r, y),
                        ),
                        "#1A0A10",
                    )
                ligne(0, -0.6, 0, 3.0, or_, 0.26)
                trait(trace((-0.7, 0.6), (0, 0.1), (0.7, 0.6), (0, 1.1)), or_, 0.24)
                trait(rect(-0.8, 2.2, 0.62, 0.62), or_, 0.2)

    def union_jack(l, h, bleu="#012169", rouge="#C8102E"):
        """Drapeau britannique dans le rectangle (0, 0, l, h)."""

        def barre(x1, y1, x2, y2, couleur, epaisseur):
            p = QPainterPath(QPointF(x1, y1))
            p.lineTo(x2, y2)
            plat, droit = Qt.PenCapStyle.FlatCap, Qt.PenStyle.SolidLine
            painter.strokePath(p, QPen(QColor(couleur), epaisseur, droit, plat))

        painter.save()
        painter.setClipRect(QRectF(0, 0, l, h), Qt.ClipOperation.IntersectClip)
        painter.fillRect(QRectF(0, 0, l, h), QColor(bleu))
        for y1, y2 in ((0, h), (h, 0)):
            barre(0, y1, l, y2, "#FFFFFF", h * 0.2)
        triangles = QPainterPath()
        for a, b in (
            ((0, 0), (0, h / 2)),
            ((l / 2, 0), (l, 0)),
            ((l, h), (l, h / 2)),
            ((l / 2, h), (0, h)),
        ):
            triangles.moveTo(l / 2, h / 2)
            triangles.lineTo(*a)
            triangles.lineTo(*b)
            triangles.closeSubpath()
        painter.save()
        painter.setClipPath(triangles, Qt.ClipOperation.IntersectClip)
        for y1, y2 in ((0, h), (h, 0)):
            barre(0, y1, l, y2, rouge, h * 0.133)
        painter.restore()
        for couleur, e in (("#FFFFFF", h / 3), (rouge, h / 5)):
            barre(l / 2, 0, l / 2, h, couleur, e)
            barre(0, h / 2, l, h / 2, couleur, e)
        painter.restore()

    def drapeau_national():
        """Drapeau de l'État dont dépend le territoire, à côté du sien."""
        l, h = 20.8, 10.4
        with cadre_drapeau(l, h, 26.4):
            union_jack(l, h)

    # 1.8 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        detroit()
        rocher_gibraltar()
        chateau_maure(63.0, 48.6, 0.6)
        phare(96.8, 50.4, 0.76)
        ville()
        piste()
        avion(49.0, 61.6, 1.12)
        for x, y, e, h, b, p, c, s, sac in (
            (
                51.8,
                84.0,
                0.78,
                "#2E8ED2",
                "#4E4A6E",
                "#F2C8A2",
                "#6E4632",
                1,
                "#E2404E",
            ),
            (56.4, 83.4, 0.74, "#FF8EA8", "#F2F2F6", "#E2AE86", "#2A1E26", 1, None),
            (
                59.9,
                84.2,
                0.54,
                "#FFD23E",
                "#2E7EC2",
                "#E2AE86",
                "#4E2E26",
                1,
                "#3EAE7E",
            ),
        ):
            pieton(x, y, e, h, b, p, c, s, sac)
        cycliste(67.6, 85.4, 0.9)
        feu_et_barriere()
        cabine(92.6, 91.8, 1.02)
        muret()
        macaque(10.0, 85.2, 1.06)
        macaque(22.6, 85.4, 0.56, -1, True)
        macaque(38.6, 92.4, 0.76, 1, False, True)
        frise()
        assombrir_bords("#1E2E6E", 70)
        drapeau()
        drapeau_national()
    finally:
        painter.restore()
