################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.115 – Jammu-et-Cachemire                                                 #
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


def draw_jammu_and_kashmir_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    Matin d'automne sur le lac Dal, à Srinagar : une shikara chargée de fleurs glisse
    devant le dôme blanc de Hazratbal, les house-boats et un pavillon de jardin
    moghol, au pied des crêtes enneigées du Pir Panjal. Un cerf hangul brame sous un
    platane « chinar » flamboyant ; lotus, safran et une frise de motifs « boteh »
    des châles pashmina ferment la scène. Territoire disputé : aucun drapeau.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (22.0, 21.0)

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

    def assombrir_bords(couleur, alpha, x=52, y=46):
        bords = QRadialGradient(QPointF(x, y), 78)
        bords.setColorAt(0.6, rgba(couleur, 0))
        bords.setColorAt(1.0, rgba(couleur, alpha))
        painter.fillRect(QRectF(0, 0, 100, 100), QBrush(bords))

    # 1.2 -- Ciel et Pir Panjal ------------------------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 60),
            degrade(0, 0, 0, 56, "#3E5EB8", "#7E8ED6", "#D2B0D8", "#FFCFB4", "#FFE8B4"),
        )
        halo(*SOLEIL, 44, 30, "#FFF2B8", 235)
        rayons(*SOLEIL, 34, 118, "#FFFCDE", 50)
        ovale(*SOLEIL, 5.6, 5.6, "#FFFEEE")
        alea = random.Random(1586)
        for x, y, l, h in ((52, 9, 13, 2.8), (8, 34, 10, 2.0), (66, 20, 9, 1.8)):
            nuage(x, y, l, h, "#FFFFFF", "#FFE0D2", "#A8A0D2", alea, 28)

    def pir_panjal():
        alea = random.Random(4745)
        montagne(
            (
                (-6, 44),
                (4, 36),
                (12, 38.4),
                (24, 29),
                (31, 33),
                (41, 24.4),
                (49, 31),
                (60, 21.6),
                (68, 28.4),
                (80, 19),
                (90, 27),
                (106, 21),
            ),
            58,
            "#A8A6DA",
            "#6E72B8",
            alea,
            ("#FFFFFF", "#CFD2F2"),
            44,
            1.2,
        )
        halo(50, 52, 60, 5, "#FFF2E4", 160)
        montagne(
            (
                (-6, 50),
                (8, 45.4),
                (18, 48),
                (30, 43),
                (42, 47.4),
                (56, 42.4),
                (70, 47),
                (84, 41.4),
                (106, 46),
            ),
            60,
            "#6E92B4",
            "#4A6A98",
            alea,
            ("#F6F8FF", "#C4CEEA"),
            45.4,
            0.9,
        )
        halo(50, 57, 60, 3.6, "#FFF6E4", 170)

    def lac():
        alea = random.Random(18)
        remplir(
            rect(-1, 56.6, 102, 41),
            degrade(
                0, 56, 0, 88, "#FFE4BE", "#C4C4E2", "#6EA0D2", "#2E72A8", "#1E5488"
            ),
        )
        reflets(SOLEIL[0], 57, 84, ("#FFFFFF", "#FFF2C4", "#FFD9A8"), alea, 210, 1.7)
        vagues(58, 84, ("#FFFFFF", "#DCE6FF", "#3E72AE"), alea, 170, -1, 101)

    # 1.3 -- Rive : hautes haies, Hazratbal, pavillon moghol et house-boats ----

    def rive():
        alea = random.Random(29)
        remplir(
            trace(
                (-2, 58.4),
                (-2, 53.6),
                (20, 52.4, 44, 53.4),
                (70, 52.2, 102, 53),
                (102, 58.4),
                (50, 59.4, -2, 58.4),
            ),
            degrade(0, 52, 0, 59, "#8EB05E", "#4E8252"),
        )
        for k in range(26):
            x = -1 + 4.1 * k + alea.uniform(-1, 1)
            if 31 < x < 58:
                continue
            h = alea.uniform(4.5, 8.5)
            if k % 3:
                c = alea.choice(
                    (
                        ("#8E4A2E", "#D9824A", "#FFC46E"),
                        ("#4E6E3E", "#8EAA4E", "#D9DC7E"),
                        ("#9E3A2E", "#E2623E", "#FFA85E"),
                    )
                )
                feuillu(x, 53.6 - h * 0.35, 2.0, h * 0.42, *c, alea, 0.5)
            else:  # peuplier
                remplir(
                    trace(
                        (x - 0.8, 54),
                        (x - 1.0, 50, x, 53.4 - h * 1.25),
                        (x + 1.0, 50, x + 0.8, 54),
                    ),
                    degrade(x - 1, 0, x + 1, 0, "#FFE07E", "#D9A03E", "#8E6A32"),
                )

    def hazratbal(x, base, e):
        clair, blanc, ombre = "#FFFFFF", "#F0ECF2", "#B4B0CE"
        with repere(x, base, e):
            ovale(0, 0.6, 24, 1.2, rgba("#3E5E3E", 150))
            # Minaret
            remplir(
                trace((-13.6, 0), (-13.2, -29), (-9.8, -29), (-9.4, 0)),
                degrade(-13.6, 0, -9.4, 0, clair, blanc, ombre),
            )
            for y in (-13, -20, -28.6):
                remplir(rect(-14.2, y, 5.4, 0.9), degrade(-14, 0, -9, 0, clair, ombre))
            for px in (-12.9, -11.9, -10.9, -10.1):
                ligne(px, -32.0, px, -28.6, blanc, 0.42)
            remplir(
                trace(
                    (-13.4, -31.8),
                    (-13.8, -34.6, -11.5, -36.0),
                    (-9.2, -34.6, -9.6, -31.8),
                ),
                degrade(-13.5, 0, -9.5, 0, clair, ombre),
            )
            ligne(-11.5, -36, -11.5, -39.0, "#E2B23E", 0.36)
            # Dôme sur tambour à arcades
            remplir(
                rect(-7.6, -17.6, 15.2, 5.6),
                degrade(-7.6, 0, 7.6, 0, clair, blanc, ombre),
            )
            for k in range(7):
                px = -6.3 + 2.1 * k
                remplir(
                    trace(
                        (px - 0.68, -12.4),
                        (px - 0.68, -15.2),
                        (px - 0.6, -16.4, px, -16.8),
                        (px + 0.6, -16.4, px + 0.68, -15.2),
                        (px + 0.68, -12.4),
                    ),
                    "#7E80B0",
                )
            dome = trace(
                (-7.4, -17.4),
                (-9.6, -24.0, -4.6, -28.4),
                (-2.0, -30.4, 0, -31.8),
                (2.0, -30.4, 4.6, -28.4),
                (9.6, -24.0, 7.4, -17.4),
            )
            remplir(dome, radial(-3, -26, 13, "#FFFFFF", "#F2EEF4", "#A8A6CC"))
            with decoupe(dome):
                for k in range(7):
                    courbe(
                        -7 + 2.33 * k,
                        -17.4,
                        -8.6 + 2.86 * k,
                        -25,
                        0,
                        -32,
                        rgba("#8E8CBE", 100),
                        0.17,
                    )
            remplir(rect(-8.2, -18.2, 16.4, 0.9), degrade(-8, 0, 8, 0, clair, ombre))
            ligne(0, -31.6, 0, -37.0, "#E2B23E", 0.42)
            for y, r in ((-32.6, 0.75), (-34.4, 0.55), (-35.8, 0.36)):
                ovale(0, y, r, r, "#F2C84E")
            # Salle de prière
            remplir(
                rect(-21, -12.2, 42, 12.6),
                degrade(-21, 0, 21, 0, clair, blanc, "#C8C4DC"),
            )
            remplir(rect(-21.8, -12.8, 43.6, 1.0), degrade(-21, 0, 21, 0, clair, ombre))
            for k in range(11):
                px = -19 + 3.8 * k
                grand = k in (4, 5, 6)
                h = 9.4 if grand else 6.2
                remplir(
                    trace(
                        (px - 1.25, 0),
                        (px - 1.25, -h + 2),
                        (px - 1.1, -h + 0.7, px, -h),
                        (px + 1.1, -h + 0.7, px + 1.25, -h + 2),
                        (px + 1.25, 0),
                    ),
                    degrade(0, -h, 0, 0, "#6E72AA", "#A8AACE"),
                )
                ligne(px, -h + 0.4, px, 0, rgba(clair, 200), 0.2)
                ligne(px - 1.2, -h * 0.45, px + 1.2, -h * 0.45, rgba(clair, 200), 0.2)
            for k in range(22):
                remplir(rect(-20.8 + 1.93 * k, -13.6, 0.9, 0.85), blanc)
            for s in (-20, 20):
                remplir(
                    trace(
                        (s - 1.4, -13.4),
                        (s - 1.6, -15.4, s, -16.4),
                        (s + 1.6, -15.4, s + 1.4, -13.4),
                    ),
                    degrade(s - 1.4, 0, s + 1.4, 0, clair, ombre),
                )
                ligne(s, -16.4, s, -17.8, "#E2B23E", 0.27)

    def pavillon(x, base, e):
        """Pavillon à toits étagés des jardins de Shalimar."""
        with repere(x, base, e):
            remplir(
                rect(-12, -1.4, 24, 2.4), degrade(-12, 0, 12, 0, "#F2E0C8", "#B89EA0")
            )
            remplir(
                rect(-9.4, -7.4, 18.8, 6.2),
                degrade(-9, 0, 9, 0, "#D9A878", "#A87258", "#6E4A4E"),
            )
            for k in range(5):
                px = -7.2 + 3.6 * k
                remplir(
                    trace(
                        (px - 1.05, -1.4),
                        (px - 1.05, -4.6),
                        (px - 0.9, -6.0, px, -6.5),
                        (px + 0.9, -6.0, px + 1.05, -4.6),
                        (px + 1.05, -1.4),
                    ),
                    "#4A2E42" if k != 2 else "#FFE2A0",
                )
            for y, l, h in ((-7.0, 13.4, 2.9), (-10.8, 9.0, 2.7), (-14.2, 5.4, 3.2)):
                if y < -7:
                    remplir(rect(-l * 0.6, y - 0.1, l * 1.2, 1.4), "#8E5E4E")
                remplir(
                    trace(
                        (-l, y + 0.2),
                        (-l * 0.84, y - h * 0.62, -l * 0.55, y - h),
                        (l * 0.55, y - h),
                        (l * 0.84, y - h * 0.62, l, y + 0.2),
                    ),
                    degrade(-l, 0, l, 0, "#C48A5E", "#8E5648", "#54303E"),
                )
                ligne(-l, y + 0.2, l, y + 0.2, "#F6D29A", 0.32)
            ligne(0, -17.4, 0, -19.6, "#F2C84E", 0.36)

    def houseboat(x, y, e, toit):
        with repere(x, y, e):
            ovale(0, 0.8, 13.6, 0.9, rgba("#1E3E72", 130))
            remplir(
                trace((-13.6, -2.4), (13.6, -2.4), (12.4, 0.8), (0, 1.5, -12.4, 0.8)),
                degrade(0, -2.4, 0, 1, "#A86E4A", "#5E3636"),
            )
            remplir(
                rect(-11.6, -7.8, 23.2, 5.6),
                degrade(-11, 0, 11, 0, "#F2C48A", "#C88E5E", "#8E5A4E"),
            )
            remplir(
                trace((-13, -7.6), (-11.8, -9.6), (11.8, -9.6), (13, -7.6)),
                degrade(-12, 0, 12, 0, *toit),
            )
            for k in range(8):
                px = -10 + 2.86 * k
                remplir(
                    rect(px - 0.75, -6.4, 1.5, 2.6), "#FFE8A8" if k % 3 else "#5E3A4A"
                )
                ligne(px, -6.4, px, -3.8, "#6E4238", 0.15)
            for k in range(16):
                courbe(
                    -12.2 + 1.55 * k,
                    -7.5,
                    -11.4 + 1.55 * k,
                    -6.4,
                    -10.65 + 1.55 * k,
                    -7.5,
                    "#FFF2D9",
                    0.3,
                )
            for k in range(10):
                ligne(-12 + 2.67 * k, -4.0, -12 + 2.67 * k, -2.4, "#FFE2B4", 0.2)
            ligne(-12.2, -4.0, 12.2, -4.0, "#FFE2B4", 0.24)

    # 1.4 -- Shikara -----------------------------------------------------------

    def shikara(x, y, e):
        """Barque à dais brodé, conduite à la pagaie en forme de cœur."""
        alea = random.Random(64)
        with repere(x, y, e):
            halo(0, 1.6, 21, 1.7, "#1E3E72", 170)
            for k in range(9):  # reflet du dais
                remplir(
                    rect(
                        -6.4 + alea.uniform(-1, 1),
                        2.6 + 0.62 * k,
                        alea.uniform(6, 13),
                        0.3,
                    ),
                    rgba("#F2463E", 120 - 11 * k),
                )
            coque = trace(
                (-23, -3.0),
                (-14, -0.8, 0, -0.8),
                (14, -0.8, 24, -3.8),
                (18, 1.6, 6, 2.0),
                (-8, 2.2, -16, 1.0),
                (-20, -0.4, -23, -3.0),
            )
            remplir(coque, degrade(0, -3, 0, 2, "#F2C46E", "#C8843E", "#7E4632"))
            courbe(-22.6, -2.6, -14, 0, 0, 0.1, "#1E8E6E", 0.75)
            courbe(0, 0.1, 14, 0, 23.4, -3.2, "#1E8E6E", 0.75)
            # Voyageuse et coussins
            remplir(
                trace(
                    (-7.4, -0.8),
                    (-7.0, -4.4, -4.4, -4.4),
                    (7.0, -4.4),
                    (8.4, -3.8, 8.2, -0.8),
                ),
                "#C8263A",
            )
            for px, c in ((-5.6, "#FED14E"), (6.6, "#FED14E")):
                ovale(px, -3.8, 1.3, 1.5, c)
            with repere(0.6, -1.6, 1):
                remplir(
                    trace(
                        (-3.0, 0.4),
                        (-2.6, -4.6, -0.9, -5.8),
                        (0.9, -5.8),
                        (2.6, -4.6, 3.4, 0.4),
                    ),
                    degrade(-3, 0, 3, 0, "#3EB4A8", "#1E7E8A"),
                )
                for k in range(5):
                    ovale(-1.6 + 0.8 * k, -0.6, 0.24, 0.24, "#FFE28E")
                ovale(0, -7.4, 1.55, 1.75, "#E9B48A")
                remplir(
                    trace(
                        (-2.4, -4.0),
                        (-3.0, -10.0, 0, -10.0),
                        (3.0, -10.0, 2.4, -4.0),
                        (1.0, -5.4, 1.4, -7.4),
                        (1.2, -8.9, 0, -8.9),
                        (-1.2, -8.9, -1.4, -7.4),
                        (-1.0, -5.4, -2.4, -4.0),
                    ),
                    degrade(-2, 0, 2, 0, "#FFB4C8", "#E2608E"),
                )
                for s in (-0.55, 0.55):
                    ovale(s, -7.4, 0.2, 0.24, "#2A1A24")
                courbe(-0.5, -6.6, 0, -6.2, 0.5, -6.6, "#B83A4A", 0.2)
            # Fleurs à la proue
            for k in range(26):
                px = alea.uniform(10.4, 18.6)
                ovale(
                    px,
                    -1.4 - 2.1 * (1 - ((px - 14.4) / 4.6) ** 2) * alea.random(),
                    0.72,
                    0.68,
                    alea.choice(
                        ("#FF6E9E", "#FFD23E", "#FFFFFF", "#B87EE2", "#FF8A3E")
                    ),
                )
            # Dais
            for px in (-7.6, 8.6):
                ligne(px, -12.6, px, -0.8, "#8E5636", 0.52)
            dais = trace(
                (-9.0, -11.6),
                (-8.4, -14.2, -7.0, -14.4),
                (0.4, -15.6, 8.0, -14.4),
                (9.6, -14.2, 10.2, -11.6),
                (0.6, -12.8, -9.0, -11.6),
            )
            remplir(dais, degrade(-9, 0, 10, 0, "#FF6E4E", "#E2303E", "#9E1A3E"))
            for k in range(16):
                px = -8.4 + 1.2 * k
                remplir(
                    trace(
                        (px - 0.6, -12.2 - 0.3 * math.sin(math.pi * k / 15)),
                        (px + 0.6, -12.2 - 0.3 * math.sin(math.pi * k / 15)),
                        (px + 0.5, -10.4, px, -10.2),
                        (px - 0.5, -10.4, px - 0.6, -12.2),
                    ),
                    ("#FED14E", "#1E8E6E")[k % 2],
                )
            for px in (-5, -1.4, 2.2, 5.8):
                corolle(px, -13.7, 0.62, 6, 0, "#FFE28E", "#FFFFFF", 0.5)
            # Batelier en pheran
            with repere(-15.0, -1.2, 1):
                remplir(
                    trace(
                        (-2.4, 0.6),
                        (-2.2, -5.2, -1.1, -6.2),
                        (1.1, -6.2),
                        (2.4, -5.0, 2.8, 0.6),
                    ),
                    degrade(-2.4, 0, 2.6, 0, "#9E8AC8", "#5E4A8E"),
                )
                remplir(
                    ruban(
                        lisser([(0.8, -5.4), (2.6, -3.6), (4.8, -4.2)], 8),
                        (1.5, 1.3, 0.9),
                    ),
                    "#7E6AB0",
                )
                ligne(4.4, -9.6, 7.6, 4.0, "#8E5636", 0.42)
                remplir(
                    trace((7.3, 3.0), (5.6, 4.6, 7.9, 6.8), (9.8, 4.4, 7.9, 2.9)),
                    "#C8843E",
                )
                ovale(4.9, -4.3, 0.55, 0.5, "#D9A078")
                ovale(0, -7.7, 1.3, 1.5, "#D9A078")
                remplir(
                    trace(
                        (-1.4, -8.0),
                        (-1.4, -9.9, 0, -9.9),
                        (1.4, -9.9, 1.4, -8.0),
                        (0, -8.6, -1.4, -8.0),
                    ),
                    "#F6EADB",
                )
                ovale(0.6, -7.6, 0.17, 0.2, "#2A1A24")
                remplir(
                    trace(
                        (-0.4, -6.8),
                        (0.6, -6.4, 1.2, -7.0),
                        (0.9, -5.6, 0.2, -5.7),
                        (-0.4, -5.9, -0.4, -6.8),
                    ),
                    "#5E4A4E",
                )

    # 1.5 -- Rive proche : hangul, chinar, safran et lotus ---------------------

    def pre():
        alea = random.Random(2020)
        sol = trace(
            (40, 97),
            (44, 88.4, 56, 86.0),
            (70, 81.4, 86, 80.6),
            (95, 80.2, 103, 80.8),
            (103, 97),
        )
        remplir(sol, degrade(0, 80, 0, 96, "#D9CE6E", "#94AE52", "#4E7E4A"))
        with decoupe(sol):
            herbes(
                190,
                (42, 83, 101, 96),
                2.3,
                ("#F6EA9A", "#6E9A4A", "#3E6E46", "#C4C85E"),
                alea,
                0.5,
            )

    def chinar():
        """Platane d'Orient aux feuilles palmées, rouges et or."""
        branche(
            [(101, 84), (99.0, 70), (98.6, 50), (99, 30), (95, 12)],
            (4.4, 3.2, 2.6, 2.0, 1.0),
            "#6E564E",
            "#B09882",
            "#EAD9C0",
            7,
        )
        branche(
            [(98.6, 44), (90, 33), (82, 27)],
            (1.5, 1.0, 0.4),
            "#6E564E",
            "#A88E7A",
            "#E2CDB2",
            8,
        )
        branche(
            [(98.4, 26), (88, 15), (76, 11)],
            (1.4, 0.9, 0.4),
            "#6E564E",
            "#A88E7A",
            "#E2CDB2",
            9,
        )
        alea = random.Random(700)
        frondaison(
            (
                (97, 5, 8),
                (86, 6, 7),
                (76.6, 8.6, 5.4),
                (93, 17, 7),
                (83.4, 24, 5.2),
                (98, 30, 5.4),
            ),
            ("#8E2A2E", "#D24A32", "#F28A3E", "#FFCE5E"),
            alea,
            0.9,
        )
        for x, y, a, r, k in (
            (70.6, 13.4, 20, 3.5, 0),
            (75.4, 18.0, -20, 3.2, 1),
            (80.6, 14.0, 40, 3.7, 2),
            (78.0, 30.0, 10, 3.2, 1),
            (86.6, 30.8, -30, 3.5, 0),
            (89.4, 23.4, 24, 3.8, 1),
            (90.8, 11.0, -16, 3.9, 0),
            (84.0, 4.6, 30, 3.5, 1),
            (96.6, 24.0, 8, 3.8, 2),
            (96.0, 37.0, -24, 3.3, 0),
            (97.4, 13.0, 40, 3.7, 1),
            (62.6, 33.4, 60, 2.2, 0),
            (55.4, 46.0, -40, 1.9, 1),
        ):
            feuille_chinar(
                x,
                y,
                a,
                r,
                (
                    ("#FF9E4E", "#C83232"),
                    ("#FFD46E", "#E2703A"),
                    ("#F2623E", "#9E2234"),
                )[k],
            )

    def feuille_chinar(x, y, a, r, tons):
        with repere(x, y, r, a):
            forme = trace(
                (0, 0.62),
                (-0.34, 0.60),
                (-0.86, 0.52),
                (-0.66, 0.26),
                (-1.06, 0.02),
                (-0.72, -0.12),
                (-0.80, -0.56),
                (-0.44, -0.40),
                (-0.30, -0.72),
                (0, -1.12),
                (0.30, -0.72),
                (0.44, -0.40),
                (0.80, -0.56),
                (0.72, -0.12),
                (1.06, 0.02),
                (0.66, 0.26),
                (0.86, 0.52),
                (0.34, 0.60),
            )
            remplir(forme, degrade(-0.8, -1, 0.8, 0.8, *tons))
            for bx, by in (
                (0, -0.95),
                (-0.68, -0.44),
                (0.68, -0.44),
                (-0.9, 0.04),
                (0.9, 0.04),
            ):
                ligne(0, 0.5, bx, by, rgba("#FFF0B8", 190), 0.05)
            courbe(0, 0.5, 0.1, 0.9, 0.0, 1.2, "#8E4A32", 0.08)

    def hangul(x, y, e):
        """Cerf du Cachemire : robe brune, croupe claire, ramure à cinq cors."""
        brun, fonce, clair = "#9E6242", "#5E3636", "#D9A070"
        alea = random.Random(5)
        with repere(x, y, e, 0, -1):  # tourné vers la gauche
            halo(-1, 0.2, 14, 1.5, "#3E5E32", 190)
            for pts, larg in (
                (
                    [(-7.6, -15.0), (-6.0, -9.2), (-7.6, -5.0), (-6.6, 0)],
                    (4.6, 2.2, 1.4, 1.1),
                ),
                (
                    [(6.0, -13.6), (7.0, -7.4), (6.4, -4.0), (7.0, 0)],
                    (3.4, 1.9, 1.3, 1.1),
                ),
            ):
                remplir(
                    ruban(lisser(pts, 8), larg), degrade(0, -15, 0, 0, "#7E4A3A", fonce)
                )
                px, py = pts[-1]
                remplir(
                    trace(
                        (px - 0.7, py - 1.0),
                        (px + 0.7, py - 1.0),
                        (px + 1.1, py + 0.2),
                        (px - 0.9, py + 0.2),
                    ),
                    "#241820",
                )
            corps = trace(
                (-11.6, -17.6),
                (-10.4, -20.8, -6.0, -20.4),
                (0, -19.4, 4.0, -21.0),
                (6.6, -23.6, 8.4, -29.4),
                (10.0, -32.4, 13.0, -31.2),
                (13.8, -27.6, 11.8, -22.6),
                (11.2, -17.4, 8.6, -13.2),
                (5.6, -11.4, 2.0, -11.8),
                (-2.6, -11.0, -5.4, -12.4),
                (-9.4, -10.6, -10.8, -13.0),
                (-12.2, -15.2, -11.6, -17.6),
            )
            remplir(corps, degrade(0, -30, 2, -10, "#C88E5E", brun, "#7A4A3A"))
            with decoupe(corps):
                halo(-1, -11.6, 9, 2.4, "#F2DCB8", 190)
                halo(-12.0, -16.6, 3.0, 4.0, "#FFF2DC", 240)
                halo(2, -19.6, 8, 2.0, "#EAB884", 150)
                pelage(
                    [
                        (5.4, -23),
                        (8.4, -20),
                        (10.4, -25),
                        (6.6, -16.6),
                        (0, -16),
                        (-6, -16),
                        (-9, -18),
                    ],
                    1.9,
                    1.7,
                    -0.6,
                    1.0,
                    (fonce, clair, "#7A4A3A"),
                    0.2,
                    6,
                    120,
                )
            for k in range(18):  # crinière du cou
                t = k / 17
                px, py = 12.6 - 3.2 * t, -28.0 + 13.0 * t
                courbe(
                    px,
                    py,
                    px + 0.9,
                    py + 1.4,
                    px + 0.1,
                    py + 2.8,
                    alea.choice((fonce, "#7A4A3A", clair)),
                    0.42,
                )
            ovale(-11.9, -17.0, 0.95, 1.7, "#FFF2DC")
            for membre, px in (
                (
                    (
                        (-11.7, -16.8),
                        (-12.4, -12.6, -10.8, -9.8),
                        (-9.9, -8.2, -10.7, -6.2),
                        (-11.4, -4.6, -11.0, 0),
                        (-9.6, 0),
                        (-9.7, -3.4, -9.3, -5.2),
                        (-8.4, -7.6, -6.6, -9.4),
                        (-4.4, -12.4, -5.4, -16.6),
                        (-8.4, -19.8, -11.7, -16.8),
                    ),
                    -10.3,
                ),
                (
                    (
                        (4.8, -17.0),
                        (5.2, -12.2, 7.1, -9.0),
                        (8.0, -6.6, 8.0, -4.4),
                        (8.2, -2.0, 8.7, 0),
                        (10.0, 0),
                        (9.8, -2.4, 9.4, -4.6),
                        (9.4, -7.0, 10.1, -9.6),
                        (11.8, -13.4, 11.0, -17.4),
                        (8.0, -20.4, 4.8, -17.0),
                    ),
                    9.4,
                ),
            ):
                forme = trace(*membre)
                remplir(
                    forme,
                    degrade(0, -19, 0, 0, rgba("#B07450", 0), brun, "#7A4A3A", fonce),
                )
                courbe(px, -9.4, px - 0.4, -7.0, px, -4.6, rgba(clair, 120), 0.3)
                remplir(
                    trace(
                        (px - 0.8, -1.2),
                        (px + 0.8, -1.2),
                        (px + 1.3, 0.3),
                        (px - 1.0, 0.3),
                    ),
                    "#241820",
                )
            # Tête levée, bouche entrouverte
            remplir(
                trace((9.4, -31.8), (7.0, -34.4, 6.2, -33.2), (6.6, -31.2, 9.4, -30.8)),
                degrade(6, 0, 9, 0, "#F2D2AE", brun),
            )
            tete = trace(
                (9.0, -30.4),
                (9.4, -34.0, 12.8, -33.8),
                (16.0, -33.6, 19.4, -34.2),
                (20.8, -34.0, 20.4, -32.8),
                (19.0, -31.8, 16.6, -31.4),
                (18.0, -30.8, 18.6, -30.2),
                (17.4, -29.2, 14.6, -29.0),
                (11.0, -27.6, 9.0, -30.4),
            )
            remplir(tete, degrade(9, -34, 16, -28, "#D29A66", brun, "#7A4A3A"))
            remplir(
                trace(
                    (18.0, -34.0),
                    (20.8, -34.4, 20.4, -32.8),
                    (19.0, -32.0, 18.0, -32.4),
                    (17.6, -33.2, 18.0, -34.0),
                ),
                "#2E1E28",
            )
            courbe(17.4, -31.5, 16.0, -31.2, 15.0, -31.4, "#3A2028", 0.32)
            halo(15.4, -29.8, 2.2, 0.8, "#F6E4C8", 210)
            oeil(13.2, -32.1, 0.72, "#3E221E", "#F2D2AE")
            # Ramure
            for dx, teinte in (
                (1.4, ("#7E5A4A", "#A88466")),
                (0, ("#A87E5E", "#F2D9AE")),
            ):
                for pts, larg in (
                    (
                        [
                            (11.0, -33.4),
                            (8.2, -38.2),
                            (4.6, -43.0),
                            (5.4, -48.6),
                            (9.4, -53.4),
                        ],
                        (1.4, 1.2, 1.0, 0.8, 0.25),
                    ),
                    ([(10.4, -34.6), (13.0, -37.6), (17.0, -39.6)], (0.95, 0.75, 0.2)),
                    ([(9.0, -37.0), (11.4, -40.4), (15.0, -43.4)], (0.9, 0.7, 0.2)),
                    ([(5.4, -41.8), (9.0, -44.6), (12.4, -48.4)], (0.85, 0.66, 0.2)),
                    ([(5.0, -46.6), (2.4, -50.0), (2.4, -54.0)], (0.8, 0.6, 0.2)),
                ):
                    axe = [
                        (px + dx * (1.2 + 0.09 * (-33 - py)), py + 0.3 * dx)
                        for px, py in lisser(pts, 9)
                    ]
                    remplir(ruban(axe, larg), degrade(2, -34, 14, -54, *teinte))
            remplir(
                trace(
                    (10.8, -31.6), (9.6, -35.4, 8.4, -35.0), (7.6, -33.0, 10.0, -30.8)
                ),
                degrade(8, 0, 11, 0, "#F6DCBC", "#B87A52"),
            )

    def lotus(x, y, r):
        with repere(x, y, r):
            for a, k in (
                (-68, 0),
                (68, 0),
                (-44, 1),
                (44, 1),
                (-22, 0),
                (22, 0),
                (0, 2),
            ):
                with repere(0, 0, 1, a):
                    remplir(
                        trace((0, 0.1), (-0.52, -0.6, 0, -1.55), (0.52, -0.6, 0, 0.1)),
                        degrade(
                            0,
                            -1.5,
                            0,
                            0,
                            "#F25E9E",
                            ("#FFC4DC", "#FFDCEA", "#FFF0F6")[k],
                            "#FFFFFF",
                        ),
                    )
                    ligne(0, -0.2, 0, -1.2, rgba("#E24E8E", 90), 0.04)
            ovale(0, -0.1, 0.4, 0.22, "#FFD24E")

    def nenuphars():
        alea = random.Random(12)
        for x, y, r in (
            (3, 85.6, 4.2),
            (11.6, 88.8, 4.4),
            (22, 90.0, 4.0),
            (31.6, 88.4, 3.6),
            (0, 92.4, 4.6),
            (14.6, 93.4, 4.4),
            (27.8, 93.4, 4.4),
            (38.4, 92.2, 4.2),
            (47, 93.8, 3.4),
        ):
            ovale(
                x,
                y,
                r,
                r * 0.34,
                degrade(x - r, 0, x + r, 0, "#8ED27E", "#3E9E5E", "#1E6E52"),
            )
            for k in range(9):
                a = math.tau * k / 9
                ligne(
                    x,
                    y,
                    x + r * 0.92 * math.cos(a),
                    y + r * 0.31 * math.sin(a),
                    rgba("#D9F2B0", 130),
                    0.13,
                )
            if alea.random() < 0.5:
                ovale(x + r * 0.4, y - 0.2, 0.36, 0.2, "#FFFFFF")
        for x, y, r in (
            (7.0, 87.4, 3.7),
            (26.6, 90.6, 3.5),
            (17.6, 92.0, 2.5),
            (36.6, 91.0, 2.6),
        ):
            lotus(x, y, r)

    def safran():
        for x, y, r in (
            (51.4, 93.4, 2.4),
            (57.0, 91.4, 2.2),
            (62.4, 93.6, 2.5),
            (72.0, 93.8, 2.2),
            (92.6, 93.6, 2.5),
            (98.0, 91.8, 2.2),
        ):
            with repere(x, y, r):
                for dx in (-0.7, 0.7):
                    courbe(0, 0.3, dx * 0.5, -0.5, dx, -1.1, "#4E8E4E", 0.1)
                for a, c in (
                    (-46, "#8E5ECE"),
                    (46, "#7E4EBE"),
                    (-20, "#B08AEA"),
                    (20, "#A87EE2"),
                    (0, "#CDB0F6"),
                ):
                    with repere(0, 0, 1, a):
                        remplir(
                            trace(
                                (0, 0.2), (-0.48, -0.6, 0, -1.4), (0.48, -0.6, 0, 0.2)
                            ),
                            degrade(0, -1.4, 0, 0.2, c, "#6E3EA8"),
                        )
                for a in (-26, 4, 30):
                    with repere(0, -0.5, 1, a):
                        courbe(0, 0, 0.1, -0.6, 0.0, -1.0, "#F2402E", 0.13)

    def frise():
        """Bordure de châle : bothe alternés et rinceaux."""
        remplir(rect(-1, 94.4, 102, 7), "#7E1A3A")
        for y, c, h in (
            (94.4, "#F2C86E", 0.5),
            (95.1, "#1E5E5E", 0.3),
            (99.7, "#F2C86E", 0.5),
        ):
            remplir(rect(-1, y, 102, h), c)
        for i in range(18):
            x = 2.0 + 5.8 * i
            with repere(x, 97.6, 1, 0, (-1) ** i):
                boteh = trace(
                    (-0.2, 1.7),
                    (-2.0, 1.4, -1.6, -0.2),
                    (-1.1, -1.6, 0.6, -2.2),
                    (1.5, -2.0, 1.2, -1.2),
                    (0.7, -1.5, 0.6, -0.9),
                    (1.9, 0.9, -0.2, 1.7),
                )
                remplir(boteh, ("#F2C86E", "#FFF2DC")[i % 2])
                remplir(
                    trace(
                        (-0.2, 1.1),
                        (-1.2, 0.9, -0.9, -0.1),
                        (-0.5, -0.9, 0.2, -1.2),
                        (0.9, 0.4, -0.2, 1.1),
                    ),
                    ("#1E7E72", "#C8323E")[i % 2],
                )
                ovale(-0.15, 0.3, 0.32, 0.42, ("#FFF2DC", "#F2C86E")[i % 2])
            cx = x + 2.9
            corolle(cx, 97.5, 0.95, 5, -90, "#FF8E6E", "#FFE2B4", 0.5)
            ovale(cx, 97.5, 0.26, 0.26, "#F2C86E")
            for s in (-1, 1):
                courbe(
                    cx, 98.4, cx + 0.8 * s, 99.4, cx + 1.4 * s, 98.8, "#4EAE8E", 0.24
                )

    # 1.6 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        pir_panjal()
        volee(((44, 15, 0.6), (49, 13, 0.5), (38, 18, 0.45)), "#5E5E9E")
        rive()
        lac()
        hazratbal(43.4, 56.4, 0.68)
        pavillon(12.6, 57.0, 0.62)
        houseboat(68.0, 61.6, 0.62, ("#5E9E8E", "#2E6E72"))
        houseboat(86.6, 63.4, 0.7, ("#E2825E", "#9E3E4A"))
        shikara(28.4, 75.0, 0.96)
        pre()
        chinar()
        hangul(76.4, 91.6, 0.86)
        nenuphars()
        safran()
        frise()
        assombrir_bords("#3A1E4E", 80)
    finally:
        painter.restore()
