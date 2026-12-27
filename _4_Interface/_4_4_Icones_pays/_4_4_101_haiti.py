################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.101 – Haïti                                                              #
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


def draw_haiti_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    Un tap-tap, ce taxi collectif peint comme un tableau, file chargé jusqu'au toit
    au pied de la citadelle Laferrière. Une marchande en robe karabela porte ses
    fruits sur la tête, un trogon d'Hispaniola se pose dans les hibiscus ; la frise
    reprend le fer découpé des artisans de Croix-des-Bouquets.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (84.0, 11.0)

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

    # 1.2 -- Ciel, mer et montagnes --------------------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 60),
            degrade(0, 0, 0, 48, "#0E72D8", "#46B4F2", "#A8E6F2", "#FFF6D2"),
        )
        halo(*SOLEIL, 46, 34, "#FFF6B2", 240)
        rayons(*SOLEIL, 34, 120, "#FFFFEA", 60)
        ovale(*SOLEIL, 5.4, 5.4, "#FFFFEE")
        alea = random.Random(1804)
        for x, y, l, h in ((36, 13, 9, 2.6), (68, 23, 7, 1.7), (6, 27, 8, 1.8)):
            nuage(x, y, l, h, "#FFFFFF", "#FFF8E8", "#9ED2EE", alea, 30)
        volee(((65, 9, 0.8), (68, 6.8, 0.65), (62, 6.6, 0.6)), "#2E5E9E")

    def mer():
        alea = random.Random(5)
        remplir(
            rect(-1, 43.6, 102, 22),
            degrade(0, 43, 0, 62, "#0E72C2", "#1EB2D8", "#7EE6DE"),
        )
        vagues(44, 62, ("#FFFFFF", "#B2F2F0", "#0E6AB2"), alea, 170, -1, 70)
        voilier(23.6, 47.6, 0.5, "#FFFFFF", "#FFD25E", "#D2303E", "#0A4668")
        voilier(33.0, 52.0, 0.8, "#FFE8B2", "#FF8E5E", "#1E5EB2", "#0A4668")

    def montagnes():
        alea = random.Random(970)
        montagne(
            (
                (28, 46),
                (36, 38),
                (42, 40),
                (52, 32),
                (60, 37),
                (70, 31),
                (80, 36),
                (90, 30),
                (104, 38),
            ),
            50,
            "#8EC2D2",
            "#5E96BE",
            alea,
        )
        pic = trace(
            (22, 66),
            (36, 54, 43, 40),
            (46.4, 32.6, 49, 30.4),
            (56, 28.8, 63, 30.4),
            (67, 34, 72, 42),
            (84, 52, 104, 50),
            (104, 66),
        )
        remplir(pic, degrade(34, 0, 84, 0, "#3E8E5A", "#5EB25E", "#A2D66E"))
        with decoupe(pic):
            for _ in range(nombre(95)):
                x = alea.uniform(32, 102)
                y = alea.uniform(33, 60)
                feuillu(
                    x,
                    y,
                    alea.uniform(1.2, 2.6),
                    alea.uniform(0.8, 1.4),
                    "#2E7E50",
                    "#5EAE54",
                    "#C2E272",
                    alea,
                    0.7,
                )
            trait(
                trace(
                    (57, 31),
                    (50, 36, 60, 39),
                    (72, 43, 58, 48),
                    (50, 51, 56, 58),
                    ferme=False,
                ),
                "#F2D8A2",
                0.7,
            )

    def citadelle(x, y, e):
        """Laferrière et sa proue tournée vers la mer."""
        clair, moyen, sombre = (
            ("#F2C896", "#DCA878", "#C89264"),
            ("#C28E6A", "#AE7A5C", "#9A6A52"),
            "#6E4A46",
        )
        with repere(x, y, e):
            halo(0, 0.8, 12, 1.8, "#1E4E3E", 150)
            for contour, zone, tons, g in (
                (
                    trace((-2, 0.8), (-2, -9.4), (9.6, -8.6), (10.4, 0.8)),
                    (-2, -10, 11, 1),
                    clair,
                    2,
                ),
                (
                    trace((-9.4, 0.8), (-8.6, -13.6), (-3.4, -13.0), (-2.0, 1.2)),
                    (-10, -14, -2, 2),
                    moyen,
                    3,
                ),
                (
                    trace((-2.0, 1.2), (-3.4, -13.0), (2.4, -13.6), (3.2, 0.8)),
                    (-4, -14, 4, 2),
                    clair,
                    4,
                ),
            ):
                moellons(contour, zone, 1.3, 0.7, tons, "#8E6450", g)
            for px, l in ((-8.7, 5.4), (-3.4, 5.9)):  # parapets
                remplir(rect(px, -14.2, l, 0.8), "#FFE2B2" if px > -5 else "#D2A278")
            remplir(rect(2.4, -9.8, 7.4, 0.8), "#FFE2B2")
            remplir(
                trace((3.6, -9.6), (4.8, -12.0), (8.6, -11.8), (9.4, -9.4)),
                degrade(4, 0, 9, 0, "#E8603E", "#A83A36"),
            )
            for rang in range(3):  # embrasures des canons
                for k in range(3):
                    remplir(rect(-1.9 + 1.7 * k, -11.6 + 3.4 * rang, 0.7, 0.95), sombre)
                for k in range(2):
                    remplir(
                        rect(-7.6 + 2.0 * k, -11.6 + 3.4 * rang, 0.6, 0.95), "#4E343E"
                    )
            for rang in range(2):
                for k in range(4):
                    remplir(rect(4.0 + 1.5 * k, -7.2 + 3.2 * rang, 0.6, 0.9), sombre)
            ligne(-3.2, -14, -3.2, -19.4, "#5E4A4E", 0.3)
            for k, c in enumerate(("#00209F", "#D21034")):
                remplir(
                    trace(
                        (-3.1, -19.3 + 1.5 * k),
                        (-1.2, -20.0 + 1.5 * k, 0.4, -19.2 + 1.5 * k),
                        (2.0, -18.6 + 1.5 * k, 3.4, -19.4 + 1.5 * k),
                        (3.4, -17.8 + 1.5 * k),
                        (2.0, -17.0 + 1.5 * k, 0.4, -17.6 + 1.5 * k),
                        (-1.2, -18.4 + 1.5 * k, -3.1, -17.7 + 1.5 * k),
                    ),
                    c,
                )

    # 1.3 -- Rue et palmiers royaux --------------------------------------------

    def maison(x, y, e, c, volet, toit):
        """Maison « gingerbread » à dentelle de bois."""
        with repere(x, y, e):
            remplir(
                rect(-5, -12, 10, 12.4),
                degrade(
                    -5, 0, 5, 0, mix(c, "#FFFFFF", 0.35), c, mix(c, "#4E2E6E", 0.25)
                ),
            )
            remplir(
                trace((-6.2, -11.6), (0, -19.4), (6.2, -11.6)),
                degrade(-6, 0, 6, 0, mix(toit, "#FFFFFF", 0.25), toit),
            )
            remplir(
                trace((-4.2, -11.6), (0, -16.8), (4.2, -11.6)), mix(c, "#FFFFFF", 0.4)
            )
            ovale(0, -13.4, 0.9, 0.9, volet)
            for k in range(9):
                ovale(-5.6 + 1.4 * k, -11.3, 0.56, 0.62, "#FFFFFF")
            for px in (-3.0, 0, 3.0):
                remplir(
                    trace(
                        (px - 0.9, -4.8),
                        (px - 0.9, -8.6),
                        (px, -9.8, px + 0.9, -8.6),
                        (px + 0.9, -4.8),
                    ),
                    volet,
                )
                ligne(px, -9, px, -4.8, rgba("#FFFFFF", 170), 0.16)
            remplir(rect(-5.8, -4.6, 11.6, 0.7), "#FFFFFF")
            for k in range(12):
                ligne(-5.4 + 0.98 * k, -4, -5.4 + 0.98 * k, -2.2, "#FFFFFF", 0.26)
            remplir(rect(-5.8, -2.4, 11.6, 0.5), "#FFFFFF")

    def palmier_royal(x, pied, h, e, graine):
        alea = random.Random(graine)
        axe = lisser(
            [(x, pied), (x + 0.3, pied - 0.35 * h), (x, pied - 0.7 * h), (x, pied - h)],
            8,
        )
        remplir(
            ruban(axe, (1.25 * e, 1.5 * e, 1.3 * e, 0.8 * e)),
            degrade(x - 1.4 * e, 0, x + 1.4 * e, 0, "#8E8A9A", "#C8C2C2", "#FFF6E6"),
        )
        for k in range(12):
            y = pied - h * (k + 0.5) / 12
            courbe(
                x - 1.0 * e, y, x, y + 0.5, x + 1.0 * e, y, rgba("#6E6A7E", 110), 0.18
            )
        haut = pied - h
        remplir(
            trace(
                (x - 0.85 * e, haut + 0.4),
                (x - 0.7 * e, haut - 4.4 * e),
                (x + 0.7 * e, haut - 4.4 * e),
                (x + 0.85 * e, haut + 0.4),
            ),
            degrade(x - e, 0, x + e, 0, "#3E8E46", "#A2DA62"),
        )
        for k, a in enumerate((196, -14, 214, -34, 174, 6, 234, -56, 252, -76)):
            c, r = (("#1E6E46", "#5EAE52"), ("#2E8E4E", "#A2DA62"))[k % 2]
            fronde(
                x,
                haut - 4.0 * e,
                a + alea.uniform(-5, 5),
                10.5 * e,
                c,
                r,
                0.3 if a < 90 else -0.3,
                0.26,
                15,
            )

    def rue():
        alea = random.Random(12)
        remplir(
            trace((-2, 98), (-2, 64), (22, 60, 48, 61), (76, 60, 102, 58), (102, 98)),
            degrade(0, 60, 0, 78, "#A2D66A", "#5EA84E"),
        )
        for x, y, e, c, v, t in (
            (41, 65, 0.86, "#FFC24E", "#1E8EA8", "#D2503E"),
            (52.6, 64.6, 0.96, "#FF8E9E", "#7E3EA8", "#5E7EB8"),
            (92.6, 65.0, 1.0, "#6ED2C2", "#E2503E", "#C24A3E"),
        ):
            maison(x, y, e, c, v, t)
        for k in range(9):
            feuillu(
                27.4 + 9.4 * k,
                66.4,
                4.2,
                2.0,
                "#2E8048",
                "#5EAE50",
                "#C8E672",
                alea,
                0.8,
            )
        route = trace((-2, 98), (-2, 79), (40, 74, 102, 75), (102, 98))
        remplir(route, degrade(0, 75, 0, 95, "#F8D292", "#E2A462", "#B87444"))
        with decoupe(route):
            for _ in range(nombre(200)):
                x, y = alea.uniform(-1, 101), alea.uniform(76, 95)
                ligne(
                    x,
                    y,
                    x + alea.uniform(0.6, 3),
                    y,
                    rgba(alea.choice(("#FFF0C8", "#9E5E3E")), 120),
                    0.24,
                )
        herbes(80, (-2, 76, 27, 82), 3.0, ("#5EA84A", "#A8D65E", "#3E8A46"), alea, 0.1)

    # 1.4 -- Tap-tap -----------------------------------------------------------

    def lettres(mot, x, y, h, c, ep):
        traces = {
            "A": ((0, 1, 0.4, 0), (0.4, 0, 0.8, 1), (0.15, 0.66, 0.65, 0.66)),
            "Y": ((0, 0, 0.4, 0.5), (0.8, 0, 0.4, 0.5), (0.4, 0.5, 0.4, 1)),
            "I": ((0.4, 0, 0.4, 1),),
            "T": ((0, 0, 0.8, 0), (0.4, 0, 0.4, 1)),
        }
        for k, lettre in enumerate(mot):
            for x1, y1, x2, y2 in traces[lettre]:
                ligne(
                    x + h * (1.08 * k + x1),
                    y + h * y1,
                    x + h * (1.08 * k + x2),
                    y + h * y2,
                    c,
                    ep,
                )

    def buste(x, y, e, haut, peau, coiffe):
        noir = "#1E1420"
        with repere(x, y, e):
            remplir(
                trace(
                    (-2.9, 3.4), (-2.7, 0.4, -0.9, 0), (0.9, 0), (2.7, 0.4, 2.9, 3.4)
                ),
                haut,
            )
            remplir(rect(-0.6, -1.2, 1.2, 1.6), mix(peau, noir, 0.2))
            ovale(0, -2.4, 1.6, 1.85, peau)
            if coiffe == "paille":
                ovale(0, -3.5, 3.1, 0.74, "#D8A24E")
                remplir(
                    trace((-1.7, -3.5), (-1.4, -5.8, 0, -5.7), (1.4, -5.8, 1.7, -3.5)),
                    "#F2CC7A",
                )
                ligne(-1.6, -3.8, 1.6, -3.8, "#D2303E", 0.4)
            elif coiffe:
                remplir(
                    trace(
                        (-1.7, -2.8),
                        (-2.0, -5.2, 0, -5.0),
                        (2.0, -5.2, 1.7, -2.8),
                        (0, -3.8, -1.7, -2.8),
                    ),
                    coiffe,
                )
                ovale(1.3, -4.8, 0.7, 0.6, coiffe)
            else:
                remplir(
                    trace(
                        (-1.7, -2.6),
                        (-1.9, -4.6, 0, -4.6),
                        (1.9, -4.6, 1.7, -2.6),
                        (0, -3.8, -1.7, -2.6),
                    ),
                    noir,
                )
            for s in (-1, 1):
                ovale(0.62 * s, -2.4, 0.22, 0.26, noir)
            courbe(-0.6, -1.5, 0, -1.0, 0.6, -1.5, "#FFFFFF", 0.32)

    def panneau(k, x, y, l, h):
        """Tableaux peints sur les flancs."""
        with decoupe(rect(x, y, l, h)):
            cx, cy = x + l / 2, y + h / 2
            if k == 0:  # couchant sur la mer
                remplir(
                    rect(x, y, l, h),
                    degrade(0, y, 0, y + h, "#7E2EA8", "#FF6E5E", "#FFD24E"),
                )
                ovale(cx, cy + 0.6, 1.7, 1.7, "#FFF6C2")
                remplir(rect(x, cy + 0.8, l, h), "#1E6EC2")
                ligne(x + 2.0, y + h, x + 2.6, y + 1.8, "#2E1E3E", 0.4)
                for a in (200, 235, 270, 305, 340):
                    t = math.radians(a)
                    courbe(
                        x + 2.6,
                        y + 1.8,
                        x + 2.6 + 1.4 * math.cos(t),
                        y + 1.2 + 1.2 * math.sin(t),
                        x + 2.6 + 2.2 * math.cos(t),
                        y + 2.4 + 1.0 * math.sin(t),
                        "#1E7E4E",
                        0.4,
                    )
            elif k == 1:  # cœur rayonnant
                remplir(rect(x, y, l, h), "#1E9EC2")
                for i in range(14):
                    t, u = math.tau * i / 14, math.tau * (i + 0.5) / 14
                    remplir(
                        trace(
                            (cx, cy),
                            (cx + 8 * math.cos(t), cy + 8 * math.sin(t)),
                            (cx + 8 * math.cos(u), cy + 8 * math.sin(u)),
                        ),
                        "#FFE27E",
                    )
                remplir(
                    trace(
                        (cx, cy + 2.5),
                        (cx - 4.6, cy - 0.6, cx - 1.6, cy - 2.6),
                        (cx - 0.4, cy - 2.6, cx, cy - 1.3),
                        (cx + 0.4, cy - 2.6, cx + 1.6, cy - 2.6),
                        (cx + 4.6, cy - 0.6, cx, cy + 2.5),
                    ),
                    "#E2203E",
                )
            elif k == 2:  # hibiscus
                remplir(rect(x, y, l, h), "#3E2E8E")
                for a in (30, 150):
                    feuille(cx, cy, a, 4.4, 1.6, "#2EA85E", "#A2E67E")
                corolle(cx, cy, 2.9, 5, -20, "#FF5E8E", "#FFD2DE", 0.6)
                ovale(cx, cy, 0.6, 0.6, "#FFE24E")
            else:  # coq
                remplir(rect(x, y, l, h), "#FFD23E")
                for i, c in enumerate(("#1E7E5E", "#1E5EB2", "#7E2E9E")):
                    courbe(
                        cx - 1.6,
                        cy + 0.6,
                        cx - 3.8 - 0.3 * i,
                        cy - 3.4 + i,
                        cx - 4.2,
                        cy + 0.6 + 0.8 * i,
                        c,
                        0.7,
                    )
                remplir(
                    trace(
                        (cx - 2.2, cy + 0.2),
                        (cx - 0.6, cy + 1.0, cx + 0.6, cy - 2.2),
                        (cx + 2.0, cy - 2.6),
                        (cx + 2.8, cy + 0.6, cx + 0.4, cy + 2.2),
                        (cx - 1.6, cy + 2.2, cx - 2.2, cy + 0.2),
                    ),
                    "#D2402E",
                )
                remplir(
                    trace(
                        (cx + 0.7, cy - 2.4),
                        (cx + 1.0, cy - 3.6),
                        (cx + 1.5, cy - 2.8),
                        (cx + 2.0, cy - 3.5),
                        (cx + 2.2, cy - 2.3),
                    ),
                    "#FF2E3E",
                )
                remplir(
                    trace(
                        (cx + 2.1, cy - 2.2), (cx + 3.2, cy - 1.7), (cx + 2.1, cy - 1.4)
                    ),
                    "#FF9E1E",
                )
                for d in (0, 1):
                    ligne(cx + d, cy + 2.0, cx + d, cy + 3.4, "#C2601E", 0.3)
        trait(rect(x, y, l, h), "#FFFFFF", 0.5)

    def roue(x, y, r):
        ovale(x, y, r, r, degrade(x - r, 0, x + r, 0, "#2A2636", "#464258"))
        for k in range(18):
            t = math.tau * k / 18
            ligne(
                x + 0.88 * r * math.cos(t),
                y + 0.88 * r * math.sin(t),
                x + r * math.cos(t),
                y + r * math.sin(t),
                "#1A1624",
                0.34,
            )
        ovale(x, y, 0.64 * r, 0.64 * r, "#F2F2F6")
        corolle(x, y, 0.62 * r, 8, 0, "#E2303E", "#FFC23E", 0.44)
        ovale(x, y, 0.2 * r, 0.2 * r, "#1E7EC2")

    def chargement():
        """Bagages, bananes, poules et voyageurs sur le toit."""
        buste(-21.4, -32.0, 1.05, "#2EA8D2", "#7E4A32", "paille")
        buste(-6.0, -32.2, 1.05, "#FFC23E", "#6E3E2E", "#E2307E")
        # Sac, panier et valise
        remplir(
            trace(
                (-31.4, -28.4),
                (-32.2, -33.6, -29.4, -34.6),
                (-29.8, -35.8),
                (-27.8, -35.8),
                (-28.2, -34.6),
                (-25.4, -33.6, -26.2, -28.4),
            ),
            degrade(-32, 0, -26, 0, "#E8D2A8", "#B8905E"),
        )
        remplir(
            trace((-17.6, -31.6), (-10.4, -31.6), (-11.6, -28.4), (-16.4, -28.4)),
            degrade(-17, 0, -10, 0, "#D89A56", "#8E5636"),
        )
        for px, py, r, c in (
            (-16.2, -32.2, 1.3, "#FFB23E"),
            (-13.8, -32.6, 1.5, "#FF7E3E"),
            (-11.8, -32.2, 1.3, "#F2D24E"),
            (-15.0, -33.6, 1.2, "#8EC24E"),
            (-12.8, -34.0, 1.2, "#FFB23E"),
        ):
            ovale(
                px, py, r, r, degrade(px - r, 0, px + r, 0, mix(c, "#FFFFFF", 0.35), c)
            )
        remplir(
            rect(-1.6, -32.8, 7.2, 4.4), degrade(0, -33, 0, -28, "#D2503E", "#8E2E3E")
        )
        for px in (0.0, 3.6):
            remplir(rect(px, -32.8, 0.6, 4.4), "#FFD27E")
        courbe(1.0, -32.8, 2.0, -34.2, 3.0, -32.8, "#5E2E2E", 0.5)
        # Régime de bananes
        for rang in range(3):
            for k in range(4):
                px, py = 7.0 + 1.35 * k, -33.4 + 1.6 * rang
                courbe(px, py, px + 1.1, py + 0.9, px + 0.5, py + 2.0, "#8E7E1E", 1.3)
                courbe(
                    px,
                    py,
                    px + 1.1,
                    py + 0.9,
                    px + 0.5,
                    py + 2.0,
                    ("#FFE04E", "#E2D23E", "#C2CE3E")[rang],
                    0.98,
                )
        ligne(6.2, -34.2, 12.2, -33.8, "#5E7E2E", 0.7)
        # Poule
        remplir(
            trace(
                (-2.4, -33.0),
                (-1.2, -32.4, 0.2, -35.2),
                (1.0, -36.6, 2.0, -35.8),
                (2.6, -33.4, 1.4, -32.8),
            ),
            "#FFFFFF",
        )
        remplir(trace((0.6, -36.0), (1.0, -37.2), (1.5, -36.2)), "#E2203E")
        remplir(trace((1.9, -35.8), (2.9, -35.4), (1.9, -35.1)), "#FF9E1E")
        ovale(1.4, -35.6, 0.2, 0.2, "#1A1420")

    def taptap(x, y, e):
        with repere(x, y, e):
            halo(0, 0.2, 38, 2.4, "#5E2E2E", 200)
            remplir(rect(-31, -7.4, 61, 3.4), "#2E2A3E")
            # Voyageur accroché au marchepied arrière
            ligne(-34.6, -4.0, -34.6, -27, "#E8E2F2", 0.6)
            for k in range(6):
                ligne(-34.6, -6 - 3.6 * k, -32.4, -6 - 3.6 * k, "#E8E2F2", 0.5)
            remplir(rect(-36.4, -4.8, 5, 0.9), "#8E8A9E")
            remplir(
                trace(
                    (-37.4, -12.4),
                    (-37.6, -4.8),
                    (-36.0, -4.8),
                    (-35.4, -10),
                    (-35.0, -4.8),
                    (-33.4, -4.8),
                    (-33.4, -12.4),
                ),
                "#2E4E9E",
            )
            buste(-35.4, -17.4, 1.05, "#FFFFFF", "#7E4A32", "#E2503E")
            remplir(rect(-38.3, -14.8, 5.9, 3.2), "#FFFFFF")
            remplir(
                ruban(
                    lisser([(-33.4, -16.4), (-31.8, -18.4), (-32.4, -21.4)], 6),
                    (0.7, 0.6, 0.5),
                ),
                "#7E4A32",
            )
            chargement()
            # Caisse
            caisse = trace((-32, -5.8), (-32.8, -28.4), (10.8, -28.4), (10.8, -5.8))
            remplir(caisse, degrade(0, -28, 0, -6, "#FFC21E", "#FF8E1E", "#E2402E"))
            remplir(rect(-32.4, -23.0, 43.2, 7.2), "#2E1E3E")
            gens = (
                ("#E2503E", "#7E4A32", "#FFC23E"),
                ("#5EC2A2", "#6E3E2E", None),
                ("#FFE27E", "#8E563A", "#7E3EC2"),
                ("#FFFFFF", "#6E3E2E", None),
            )
            for k, (haut, peau, coiffe) in enumerate(gens):
                with decoupe(rect(-31 + 10.4 * k, -23, 9.4, 7.2)):
                    buste(-27.6 + 10.4 * k + (k % 2), -17.6, 1.16, haut, peau, coiffe)
            for k in range(5):  # montants et arcs
                px = -32.4 + 10.4 * k
                remplir(rect(px, -23, 1.3, 7.4), "#1EA2B8")
                for j in range(4):
                    ovale(px + 0.65, -22.0 + 1.7 * j, 0.36, 0.36, "#FFF2B2")
                if k < 4:
                    remplir(
                        trace(
                            (px + 1.3, -23.1),
                            (px + 10.4, -23.1),
                            (px + 10.4, -20.8),
                            (px + 8.6, -22.6, px + 5.85, -22.6),
                            (px + 3.1, -22.6, px + 1.3, -20.8),
                        ),
                        "#E2203E",
                    )
                    panneau(k, px + 1.2, -14.9, 8.4, 6.6)
            remplir(rect(-32.6, -16.0, 43.4, 0.8), "#FFFFFF")
            # Bandeau
            remplir(
                rect(-33.4, -28.8, 44.8, 6.0),
                degrade(0, -29, 0, -23, "#1E4EB2", "#0E2E8E"),
            )
            for k in range(23):
                ovale(
                    -32.4 + 1.95 * k,
                    -22.8,
                    0.98,
                    0.84,
                    ("#FFC21E", "#FFFFFF", "#E2203E")[k % 3],
                )
            for yy in (-28.8, -23.5):
                remplir(rect(-33.4, yy, 44.8, 0.6), "#FFC21E")
            lettres("AYITI", -19.8, -27.4, 3.1, "#0A1E5E", 1.1)
            lettres("AYITI", -20.0, -27.6, 3.1, "#FFFFFF", 0.76)
            for px in (-30.4, -24.0, 1.0, 7.6):
                corolle(px, -25.9, 1.9, 8, 0, "#FF5E8E", "#FFE24E", 0.42)
            for px in (-27.2, 4.3):
                remplir(etoile(px, -25.9, 1.6), "#FFD23E")
            # Cabine
            cabine = trace(
                (10.6, -5.8),
                (10.6, -27.2),
                (20.6, -27.2),
                (22.0, -26.8, 22.6, -25.4),
                (25.6, -17.0),
                (32.6, -15.6),
                (35.0, -14.6, 35.0, -11.6),
                (35.0, -5.8),
            )
            remplir(cabine, degrade(0, -27, 0, -6, "#FF5E4E", "#E2203E", "#9E1236"))
            remplir(
                trace((13.0, -17.0), (13.0, -24.6), (20.2, -24.6), (23.2, -17.0)),
                degrade(13, -25, 23, -17, "#C2F2FF", "#4E9EC8"),
            )
            with decoupe(
                trace((13.0, -17.0), (13.0, -24.6), (20.2, -24.6), (23.2, -17.0))
            ):
                buste(16.8, -18.4, 1.1, "#3EA25E", "#6E3E2E", "paille")
                remplir(
                    trace((19.4, -25), (20.4, -25), (18.4, -16), (17.4, -16)),
                    rgba("#FFFFFF", 100),
                )
            trait(
                trace(
                    (12.0, -7), (12.0, -25.6), (20.8, -25.6), (24.4, -16.6), (24.4, -7)
                ),
                rgba("#FFE2A2", 220),
                0.34,
            )
            with repere(18.2, -11.6):  # soleil de portière
                for k in range(12):
                    t = math.tau * k / 12
                    remplir(
                        trace(
                            (2.0 * math.cos(t - 0.2), 2.0 * math.sin(t - 0.2)),
                            (3.7 * math.cos(t), 3.7 * math.sin(t)),
                            (2.0 * math.cos(t + 0.2), 2.0 * math.sin(t + 0.2)),
                        ),
                        ("#FFC21E", "#FFFFFF")[k % 2],
                    )
                ovale(0, 0, 2.1, 2.1, "#FFD23E")
                for s in (-1, 1):
                    ovale(0.7 * s, -0.4, 0.26, 0.3, "#7E2E2E")
                courbe(-0.8, 0.6, 0, 1.4, 0.8, 0.6, "#7E2E2E", 0.3)
            for k in range(3):  # flammes du capot
                remplir(
                    trace(
                        (34.6, -13.6 + 1.7 * k),
                        (30, -14.6 + 1.7 * k, 25.6 + 0.8 * k, -13.0 + 1.7 * k),
                        (30, -13.0 + 1.7 * k, 34.6, -12.4 + 1.7 * k),
                    ),
                    "#FFC21E",
                )
            ovale(34.0, -9.0, 1.4, 1.6, "#FFFFE2")

            halo(37, -9.0, 4, 2.6, "#FFF6B2", 170)
            remplir(
                rect(32.0, -6.4, 4.6, 1.7),
                degrade(0, -6.4, 0, -4.7, "#FFFFFF", "#8E92A8"),
            )
            # Couronne de tôle au-dessus de la cabine
            for k in range(9):
                t, u = math.radians(180 + 20 * k), math.radians(200 + 20 * k)
                m = (t + u) / 2
                a, b = (16.2 + 5.6 * math.cos(t), -27.0 + 4.4 * math.sin(t)), (
                    16.2 + 5.6 * math.cos(u),
                    -27.0 + 4.4 * math.sin(u),
                )
                remplir(
                    trace(
                        a,
                        (16.2 + 8.2 * math.cos(m), -27.0 + 7.4 * math.sin(m)),
                        b,
                        (16.2, -27.0),
                    ),
                    ("#FFC21E", "#1EA2B8", "#FFFFFF")[k % 3],
                )
            remplir(
                trace(
                    (10.6, -27), (10.8, -31.4, 16.2, -31.4), (21.6, -31.4, 21.8, -27)
                ),
                "#1E4EB2",
            )
            remplir(etoile(16.2, -28.8, 1.8), "#FFFFFF")
            remplir(rect(10.0, -27.6, 12.6, 1.0), "#FFFFFF")
            for px in (-20.6, 27.4):
                ovale(px, -5.4, 5.6, 5.6, "#241E30")
                roue(px, -4.7, 4.7)
        for k in range(6):  # poussière
            halo(
                20.6 - 2.4 * k,
                89.0 - 0.5 * k,
                3.6 + 0.5 * k,
                1.8 + 0.3 * k,
                "#FFF0CE",
                105,
            )

    # 1.5 -- Trogon et marchande -----------------------------------------------

    def trogon(x, y, e):
        """Trogon d'Hispaniola : poitrine grise, ventre rouge, longue queue."""
        vert, vif, sombre = "#1E8E6E", "#7EE2A2", "#0E4E56"
        branche(
            [(-4, y + 12.4), (6, y + 10.0), (14, y + 10.6), (23, y + 8.2)],
            (1.5, 1.1, 0.8, 0.3),
            "#4E2E2E",
            "#8E5E42",
            "#D8A67A",
            4,
        )
        for px, py, a in (
            (2, y + 11, 230),
            (4, y + 11, 110),
            (17, y + 9.6, 60),
            (21, y + 8.6, -40),
            (23, y + 8.2, 20),
            (19, y + 9.4, 130),
            (-1, y + 11.6, 60),
        ):
            feuille(px, py, a, 5.0, 2.2, "#2E8E46", "#B2E67E")
        with repere(x, y, e, 8):
            for k in range(4):  # queue étagée, bouts blancs
                with repere(-0.8 + 0.3 * k, 6.4, 1, 6 - 3 * k):
                    remplir(
                        trace(
                            (-1.5, 0),
                            (-1.8, 13 - 2.0 * k),
                            (0, 14.4 - 2.0 * k, 1.8, 13 - 2.0 * k),
                            (1.5, 0),
                        ),
                        degrade(-1.8, 0, 1.8, 0, "#3E5EA2", "#22264E"),
                    )
                    remplir(
                        trace(
                            (-1.8, 12.0 - 2.0 * k),
                            (0, 13.0 - 2.0 * k, 1.8, 12.0 - 2.0 * k),
                            (1.8, 13 - 2.0 * k),
                            (0, 14.4 - 2.0 * k, -1.8, 13 - 2.0 * k),
                        ),
                        "#FFFFFF",
                    )
            corps = trace(
                (-2.6, -7.6),
                (-6.2, -3.6, -5.4, 3.4),
                (-4.4, 8.6, -0.6, 9.4),
                (4.2, 8.2, 5.0, 2.2),
                (5.6, -3.8, 3.4, -7.4),
            )
            remplir(corps, degrade(-5, 0, 6, 0, sombre, vert, vif))
            with decoupe(corps):
                remplir(
                    trace(
                        (0.4, -10), (-1.6, -2, -1.2, 1.6), (2, 3.4, 8, 1.6), (8, -10)
                    ),
                    degrade(-1, 0, 6, 0, "#8E96A8", "#D8DEE6"),
                )
                remplir(
                    trace(
                        (-1.3, 0.8),
                        (2, 2.8, 8, 0.8),
                        (8, 12),
                        (-3, 12),
                        (-2.4, 6, -1.3, 0.8),
                    ),
                    degrade(-2, 0, 5, 0, "#B2122E", "#F2303E", "#FF7E6E"),
                )
            # Aile finement barrée
            aile = trace(
                (-4.4, -4.8),
                (-0.4, -4.6, -0.6, 1.0),
                (-1.2, 6.4, -3.6, 10.4),
                (-7.0, 4.0, -4.4, -4.8),
            )
            remplir(aile, degrade(-6, 0, 0, 0, "#0E4E56", "#2E9E7E"))
            with decoupe(aile):
                for k in range(13):
                    courbe(
                        -7,
                        0.2 + 0.8 * k,
                        -3.4,
                        1.4 + 0.8 * k,
                        0,
                        0.2 + 0.8 * k,
                        rgba("#F2FFF6", 210),
                        0.26,
                    )
            # Pattes, tête
            for px in (0.2, 2.0):
                for d in (-0.5, 0.1, 0.7):
                    courbe(px, 9.0, px + d, 9.4, px + d, 10.6, "#E8A25E", 0.46)
            tete = trace(
                (-3.0, -6.8),
                (-4.4, -13.0, 0.6, -13.6),
                (5.4, -13.4, 5.2, -9.2),
                (4.8, -6.6, 2.8, -6.0),
                (-0.4, -5.0, -3.0, -6.8),
            )
            remplir(tete, degrade(-4, 0, 5, 0, sombre, vert, vif))
            with decoupe(tete):
                for _ in range(nombre(30)):
                    k = random.Random(_).uniform(0, 1)
                    ovale(
                        -3 + 7.6 * k,
                        -12.6 + 5.6 * random.Random(_ + 90).random(),
                        0.5,
                        0.3,
                        rgba("#C2FFD2", 100),
                    )
            remplir(
                trace((4.2, -11.0), (7.4, -11.0, 7.8, -8.4), (6.4, -8.8, 4.4, -8.2)),
                degrade(0, -11, 0, -8, "#FFE86E", "#F2A21E"),
            )
            courbe(4.4, -9.4, 6.0, -9.6, 7.6, -8.8, "#B26E1E", 0.2)
            ovale(2.3, -10.4, 1.35, 1.35, "#FF7E3E")
            oeil(2.3, -10.4, 1.05, "#FFB23E")
        for px, py, r in ((11.6, y + 12.2, 4.0), (3.0, y + 14.0, 3.0)):  # hibiscus
            corolle(px, py, r, 5, -20, "#F21E4E", "#FF9EAE", 0.62)
            ovale(px, py, 0.26 * r, 0.26 * r, "#8E0E36")
            courbe(
                px,
                py,
                px + 0.4 * r,
                py - 0.1 * r,
                px + 0.76 * r,
                py - 0.5 * r,
                "#FFE27E",
                0.5,
            )
            for d in (-0.4, 0, 0.4):
                ovale(
                    px + 0.76 * r + d,
                    py - 0.5 * r - 0.5 * abs(d),
                    0.28,
                    0.28,
                    "#FFC21E",
                )

    def marchande(x, y, e):
        peau, noir, bleu = "#7E4A32", "#1E1420", "#2E6EC8"
        with repere(x, y, e):
            halo(0, 0.3, 8, 1.2, "#6E3A2E", 190)
            for s in (-1, 1):
                remplir(
                    trace((0.8 * s, -3), (0.8 * s, 0.4), (3.0 * s, 0.4), (2.4 * s, -3)),
                    peau,
                )
            jupe = trace(
                (-2.8, -16.6),
                (-6.4, -8, -8.2, -2.2),
                (-4, -0.6, 0, -1.2),
                (4, -0.4, 8.2, -2.2),
                (6.4, -8, 2.8, -16.6),
            )
            remplir(jupe, degrade(-8, 0, 8, 0, "#6EB2F2", bleu, "#1E3E8E"))
            with decoupe(jupe):
                for k in range(6):
                    courbe(
                        -1.8 + 0.72 * k,
                        -16,
                        -4 + 1.6 * k,
                        -8,
                        -6.6 + 2.6 * k,
                        -1,
                        rgba("#0E2E6E", 90),
                        0.34,
                    )
                for yy, c in ((-4.4, "#FFFFFF"), (-3.6, "#E2203E"), (-2.8, "#FFFFFF")):
                    courbe(-9, yy, 0, yy + 2.4, 9, yy, c, 0.5)
            # Bras gauche sur la hanche, bras droit tenant la corbeille
            remplir(
                ruban(
                    lisser([(-2.8, -23.4), (-6.6, -20.4), (-3.2, -17.0)], 8),
                    (1.0, 0.95, 0.7),
                ),
                mix(peau, noir, 0.15),
            )
            remplir(
                ruban(
                    lisser([(3.0, -23.6), (7.0, -27.0), (4.6, -33.4)], 8),
                    (1.0, 0.9, 0.65),
                ),
                peau,
            )
            remplir(
                trace(
                    (-3.0, -25),
                    (0, -26.2, 3.0, -25),
                    (3.6, -20, 2.9, -16.2),
                    (0, -15.6, -2.9, -16.2),
                    (-3.6, -20, -3.0, -25),
                ),
                degrade(-3, 0, 3, 0, "#6EB2F2", bleu, "#1E3E8E"),
            )
            for s in (-1, 1):  # volant d'épaules
                remplir(
                    trace(
                        (0, -23.0),
                        (3.2 * s, -22.0, 5.6 * s, -22.8),
                        (5.4 * s, -25.4, 2.2 * s, -26.0),
                    ),
                    "#FFFFFF",
                )
                courbe(0.4 * s, -23.1, 3.2 * s, -22.2, 5.4 * s, -22.9, "#E2203E", 0.4)
            remplir(rect(-2.9, -17.2, 5.8, 1.3), "#E2203E")
            remplir(rect(-0.8, -28, 1.6, 2.6), mix(peau, noir, 0.2))
            for k in range(7):
                t = math.radians(20 + 23 * k)
                ovale(
                    1.7 * math.cos(t),
                    -26.2 + 1.3 * math.sin(t),
                    0.36,
                    0.36,
                    ("#FFC21E", "#E2203E")[k % 2],
                )
            ovale(0, -29.8, 2.4, 2.75, peau)
            remplir(
                trace(
                    (-2.5, -30.2),
                    (-3.0, -33.8, 0, -33.8),
                    (3.0, -33.8, 2.5, -30.2),
                    (0, -32.4, -2.5, -30.2),
                ),
                "#FFC21E",
            )
            for k in range(4):
                ligne(-1.8 + 1.2 * k, -33.4, -1.9 + 1.25 * k, -31.6, "#E2503E", 0.36)
            for s in (-1, 1):
                ovale(0.95 * s, -29.7, 0.27, 0.32, noir)
                courbe(0.5 * s, -30.5, 1.0 * s, -30.9, 1.5 * s, -30.5, noir, 0.2)
                ovale(2.5 * s, -28.8, 0.4, 0.5, "#FFD24E")
            remplir(
                trace((-1.0, -28.5), (0, -28.1, 1.0, -28.5), (0, -27.3, -1.0, -28.5)),
                "#FFFFFF",
            )
            # Corbeille de fruits
            for px, py, r, c in (
                (-3.8, -38.4, 1.9, "#FFB23E"),
                (-0.8, -39.2, 2.2, "#E2503E"),
                (2.4, -38.8, 2.1, "#FFC94E"),
                (4.6, -38.0, 1.6, "#8EC24E"),
                (-2.4, -41.0, 1.8, "#FF8E3E"),
                (1.0, -41.6, 1.9, "#FFB23E"),
            ):
                ovale(
                    px,
                    py,
                    r,
                    r,
                    degrade(
                        px - r,
                        0,
                        px + r,
                        0,
                        mix(c, "#FFFFFF", 0.4),
                        c,
                        mix(c, "#7E1E2E", 0.25),
                    ),
                )
            for a in (-100, -70, -125, -50):
                feuille(2.6, -40.4, a, 4.2, 1.1, "#2E8E46", "#A2E67E")
            remplir(
                trace(
                    (-6.0, -38.0),
                    (0, -36.8, 6.0, -38.0),
                    (4.4, -33.8),
                    (0, -33.0, -4.4, -33.8),
                ),
                degrade(-6, 0, 6, 0, "#F2C27E", "#A8683A"),
            )
            for k in range(10):
                ligne(
                    -5.4 + 1.2 * k,
                    -37.7,
                    -4.0 + 0.9 * k,
                    -33.8,
                    rgba("#7E4A2E", 150),
                    0.22,
                )

    # 1.6 -- Frise et drapeau --------------------------------------------------

    def frise():
        """Fer découpé : soleils, oiseaux et poissons martelés."""
        fer, clair = "#2A2838", "#A2A2B8"
        remplir(rect(-1, 94.0, 102, 8), degrade(0, 94, 0, 100, "#FFB24E", "#FF7E4E"))
        for y in (94.0, 99.3):
            remplir(rect(-1, y, 102, 0.8), fer)
            for k in range(52):
                ovale(2.0 * k, y + 0.4, 0.2, 0.2, clair)
        for k in range(7):
            x = 2 + 16 * k
            for i in range(12):  # soleil
                t = math.tau * i / 12
                remplir(
                    trace(
                        (
                            x + 1.2 * math.cos(t - 0.22),
                            97.05 + 1.2 * math.sin(t - 0.22),
                        ),
                        (x + 2.2 * math.cos(t), 97.05 + 2.2 * math.sin(t)),
                        (
                            x + 1.2 * math.cos(t + 0.22),
                            97.05 + 1.2 * math.sin(t + 0.22),
                        ),
                    ),
                    fer,
                )
            ovale(x, 97.05, 1.35, 1.35, fer)
            for s in (-1, 1):
                ovale(x + 0.48 * s, 96.8, 0.2, 0.22, clair)
            courbe(x - 0.5, 97.4, x, 97.95, x + 0.5, 97.4, clair, 0.2)
            with repere(x + 5.4, 97.05):  # poisson
                remplir(
                    trace(
                        (-2.6, 0),
                        (-0.8, -2.0, 1.4, 0),
                        (2.8, -1.5),
                        (2.3, 0),
                        (2.8, 1.5),
                        (1.4, 0),
                        (-0.8, 2.0, -2.6, 0),
                    ),
                    fer,
                )
                ovale(-1.6, -0.2, 0.24, 0.24, clair)
                for d in (-0.6, 0.1, 0.8):
                    courbe(d, -0.6, d - 0.4, 0, d, 0.6, clair, 0.18)
            with repere(x + 10.8, 97.05):  # oiseau
                remplir(
                    trace(
                        (-2.9, -0.4),
                        (-2.0, -1.4, -1.2, -0.7),
                        (-0.2, -0.2, 0.2, -0.4),
                        (0.4, -2.0, 1.9, -2.1),
                        (1.5, -0.7, 1.2, -0.1),
                        (2.8, 0.4),
                        (1.2, 1.0),
                        (-0.8, 1.7, -1.8, 0.2),
                    ),
                    fer,
                )
                ovale(-1.8, -0.6, 0.2, 0.2, clair)
                for d in (0, 0.5):
                    courbe(0.5 + d, -0.4, 0.7 + d, -1.0, 1.2 + d, -1.5, clair, 0.18)

    def drapeau():
        l, h = 21.0, 12.6
        with cadre_drapeau(l, h):
            remplir(rect(0, 0, l, h / 2), "#00209F")
            remplir(rect(0, h / 2, l, h / 2 + 0.1), "#D21034")
            remplir(rect(7.3, 3.4, 6.4, 5.8), "#FFFFFF")
            with repere(10.5, 6.6):
                remplir(
                    trace((-2.9, 2.0), (-1.4, 0.9, 0, 0.9), (1.4, 0.9, 2.9, 2.0)),
                    "#2E9E4E",
                )
                for s in (-1, 1):  # drapeaux et canons
                    for k in range(3):
                        a = math.radians(-90 + s * (30 + 20 * k))
                        px, py = 2.5 * math.cos(a), 1.0 + 2.7 * math.sin(a)
                        ligne(0.3 * s, 1.0, px, py, "#8E6A3E", 0.14)
                        remplir(
                            trace(
                                (px, py),
                                (px + 0.1 * s, py + 0.9),
                                (px - 0.7 * s, py + 0.8),
                            ),
                            ("#00209F", "#D21034", "#00209F")[k],
                        )
                    ligne(0.6 * s, 1.3, 2.2 * s, 1.0, "#C29A3E", 0.36)
                ligne(0, 1.2, 0, -1.2, "#8E6A3E", 0.28)
                for a in (195, 225, 255, 285, 315, 345):
                    t = math.radians(a)
                    courbe(
                        0,
                        -1.2,
                        0.8 * math.cos(t),
                        -1.6 + 0.9 * math.sin(t),
                        1.3 * math.cos(t),
                        -1.0 + 0.7 * math.sin(t),
                        "#1E8E4E",
                        0.3,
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
        mer()
        montagnes()
        citadelle(56.0, 31.4, 0.98)
        rue()
        palmier_royal(77.0, 68.0, 27.0, 0.86, 3)
        palmier_royal(98.0, 72.0, 34.0, 1.0, 8)
        taptap(62.0, 91.4, 0.94)
        trogon(11.0, 40.0, 1.0)
        marchande(11.6, 93.0, 0.74)
        frise()
        assombrir_bords("#3E1E3E", 75)
        drapeau()
    finally:
        painter.restore()
