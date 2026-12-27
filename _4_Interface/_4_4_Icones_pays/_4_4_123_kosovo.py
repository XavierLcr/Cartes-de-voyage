################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.123 – Kosovo                                                             #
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


def draw_kosovo_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    Au pied des monts Šar enneigés, Prizren aligne sa forteresse, la mosquée de
    Sinan Pacha et son pont de pierre sur la Bistrica, face aux coupoles étagées
    du monastère de Gračanica. Un musicien coiffé du plis joue de la çifteli pour
    une danseuse, sous la garde d'un berger de Šar, parmi les pivoines rouges ;
    une frise évoque les filigranes d'argent de Prizren.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (50.0, 25.0)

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

    def croissant(x, y, r, dx, dy, r2, couleur):
        """Disque de rayon r, échancré par un disque de rayon r2 décalé de (dx, dy)."""
        with repere(x, y, r / 100):  # grande échelle : contours nets
            plein, creux = QPainterPath(), QPainterPath()
            plein.addEllipse(QPointF(0, 0), 100, 100)
            creux.addEllipse(
                QPointF(dx * 100 / r, dy * 100 / r), r2 * 100 / r, r2 * 100 / r
            )
            remplir(plein.subtracted(creux), couleur)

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

    # 1.2 -- Ciel et monts Šar -------------------------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 60),
            degrade(0, 0, 0, 54, "#2A5EB8", "#6EA8E2", "#BEDCEE", "#FFEECB", "#FFD6A4"),
        )
        halo(*SOLEIL, 50, 36, "#FFF8D9", 240)
        rayons(*SOLEIL, 30, 114, "#FFFDEA", 40)
        ovale(*SOLEIL, 5.3, 5.3, "#FFFFF2")
        alea = random.Random(2008)
        for x, y, l, h in ((36, 9, 9, 2.6), (84, 8, 12, 3.2), (72, 21, 7, 1.7)):
            nuage(x, y, l, h, "#FFFFFF", "#FFF0DC", "#A4BCDE", alea, 28)

    def monts():
        alea = random.Random(2747)
        montagne(
            [
                (-5, 42),
                (4, 34),
                (12, 40),
                (22, 30),
                (31, 38),
                (40, 33),
                (48, 41),
                (57, 32),
                (66, 39),
                (76, 28),
                (86, 36),
                (94, 31),
                (105, 39),
            ],
            60,
            "#8EA4CC",
            "#5E70AC",
            alea,
            ("#FFFDF8", "#B4C4EA"),
            40,
        )
        halo(50, 55, 62, 8, "#FFF2DC", 150)
        for pts, c1, c2, g in (
            (
                [(-3, 50), (12, 46), (28, 50), (46, 53), (66, 49), (84, 46), (103, 49)],
                "#8EBE8E",
                "#4E8E7A",
                3,
            ),
            (
                [(40, 58), (56, 55.6), (74, 52), (90, 53), (103, 50.6)],
                "#9ECB7A",
                "#4E9462",
                5,
            ),
        ):
            axe = lisser(pts, 8)
            versant = trace(*axe, (pts[-1][0], 70), (pts[0][0], 70))
            remplir(versant, degrade(0, 46, 0, 68, c1, c2))
            lots = [QPainterPath(), QPainterPath()]
            a = random.Random(g)
            for _ in range(nombre(260)):  # forêts
                x, y = a.choice(axe)
                y += 0.4 + a.random() ** 1.4 * 9
                r = a.uniform(0.4, 0.8)
                lot = lots[a.randrange(2)]
                lot.moveTo(x - r, y)
                lot.quadTo(x, y - 2.3 * r, x + r, y)
            trait(lots[0], rgba(mix(c2, "#123A3E", 0.4), 150), 0.26)
            trait(lots[1], rgba("#E2F2AE", 120), 0.24)

    # 1.3 -- Prizren -----------------------------------------------------------

    def forteresse():
        colline = trace(
            (-2, 46),
            (4, 40.6, 14, 39.4),
            (24, 38.6, 30, 45),
            (38, 54, 44, 64),
            (-2, 66),
        )
        remplir(colline, degrade(0, 39, 0, 64, "#B4CE86", "#6EA468", "#3E7E5E"))
        alea = random.Random(13)
        with decoupe(colline):
            for _ in range(nombre(46)):
                x, y = alea.uniform(-1, 40), alea.uniform(43, 60)
                feuillu(
                    x,
                    y,
                    alea.uniform(0.7, 1.4),
                    alea.uniform(0.6, 1.1),
                    "#2F6E54",
                    "#5E9E58",
                    "#C4DC82",
                    alea,
                    0.6,
                )
        pierre = ("#FFF0D2", "#E2C6A4", "#A88A86")
        mur = trace(
            (1, 43.4),
            (1, 40.4),
            (9, 38.0),
            (21, 37.6),
            (28, 41.4),
            (28, 45.0),
            (21, 41.0),
            (9, 41.4),
        )
        moellons(
            mur,
            (0, 37, 29, 46),
            1.1,
            0.62,
            ("#FFF0D2", "#EBD2B0", "#D2B294"),
            "#A88A86",
            4,
        )
        for k in range(17):
            t = k / 16
            x = 1 + 27 * t
            y = 40.4 - 9.6 * t * (1 - t) - 1.6 * math.sin(math.pi * t) + 1.0 * t
            remplir(rect(x, y - 0.55, 0.8, 0.9), "#F2DCBC")
        for x, y, l, h in (
            (2.4, 43.6, 1.7, 5.4),
            (12.6, 41.6, 2.0, 6.4),
            (21.4, 41.4, 1.7, 5.4),
            (28, 45.2, 1.6, 5.4),
        ):
            remplir(rect(x - l, y - h, 2 * l, h), degrade(x - l, 0, x + l, 0, *pierre))
            for k in range(3):
                remplir(
                    rect(x - l + k * l * 0.78, y - h - 0.7, l * 0.46, 0.8), pierre[0]
                )
            remplir(rect(x - 0.22, y - h * 0.62, 0.44, 1.1), "#5E4A5E")

    def maison(x, base, l, h, c="#FFF8EA"):
        """Maison ottomane à encorbellement."""
        remplir(
            rect(x + l * 0.08, base - h * 0.5, l * 0.84, h * 0.5),
            degrade(x, 0, x + l, 0, "#E9D9C6", "#C4AC9E"),
        )
        remplir(
            rect(x, base - h, l, h * 0.52),
            degrade(x, 0, x + l, 0, c, mix(c, "#8E7A8E", 0.24)),
        )
        remplir(
            trace(
                (x - 0.6, base - h),
                (x + l * 0.24, base - h - 1.7),
                (x + l * 0.76, base - h - 1.7),
                (x + l + 0.6, base - h),
            ),
            degrade(0, base - h - 1.7, 0, base - h, "#F28A5E", "#B9482E"),
        )
        n = max(2, int(l / 1.3))
        for k in range(n):
            px = x + l * (k + 0.5) / n
            remplir(rect(px - 0.36, base - h + 0.6, 0.72, h * 0.3), "#6E4636")
            remplir(rect(px - 0.24, base - h + 0.75, 0.48, h * 0.24), "#4E6E9E")
        for k in range(n):
            remplir(
                rect(x + l * (k + 0.5) / n - 0.3, base - h * 0.36, 0.6, h * 0.24),
                "#5E4438",
            )

    def vieille_ville():
        alea = random.Random(1615)
        for x, y, l, h in (
            (31, 57.4, 4.4, 3.6),
            (36.6, 58.6, 4.8, 4.0),
            (0, 55.6, 4.6, 3.8),
            (5.4, 57.0, 4.8, 4.2),
            (42.4, 60.6, 4.6, 3.8),
            (-1, 60.6, 5.4, 4.6),
            (4.8, 62.0, 5.0, 4.4),
            (33.4, 62.4, 5.0, 4.6),
            (39.2, 63.6, 5.0, 4.4),
        ):
            maison(x, y, l, h, alea.choice(("#FFF8EA", "#FFE9CE", "#F6E2DC")))
        for x, y in (
            (11.6, 60.4),
            (32, 62.8),
            (45.4, 63.8),
            (-0.6, 63.6),
            (10.6, 64.4),
        ):
            feuillu(x, y, 1.9, 1.9, "#1E5E4A", "#4E9E56", "#CBE07E", alea, 0.7)

    def mosquee(x, base, e):
        pierre = ("#FFF6E2", "#EBD4B6", "#B99C94")
        plomb = ("#D9E4F0", "#8EA4C4", "#4E6290")
        with repere(x, base, e):
            # Minaret effilé
            remplir(rect(7.4, -9, 2.6, 9), degrade(7.4, 0, 10, 0, *pierre))
            remplir(
                trace((7.8, -8.8), (8.0, -26), (9.4, -26), (9.6, -8.8)),
                degrade(7.8, 0, 9.6, 0, *pierre),
            )
            remplir(
                trace(
                    (7.9, -19.4),
                    (7.1, -20.4),
                    (7.1, -21.2),
                    (10.3, -21.2),
                    (10.3, -20.4),
                    (9.5, -19.4),
                ),
                degrade(7, 0, 10.4, 0, *pierre),
            )
            remplir(
                trace((7.6, -26), (8.7, -32.6), (9.8, -26)),
                degrade(7.6, 0, 9.8, 0, *plomb),
            )
            ligne(8.7, -32.4, 8.7, -34.4, "#FFC93E", 0.24)
            # Salle de prière et coupole
            salle = rect(-7.6, -11, 15.2, 11)
            remplir(salle, degrade(-7.6, 0, 7.6, 0, *pierre))
            moellons(
                salle,
                (-7.6, -11, 7.6, 0),
                1.6,
                0.8,
                ("#FFF6E2", "#F2DEC0", "#E2C8A8"),
                rgba("#A88A86", 80),
                8,
                90,
            )
            remplir(rect(-8.1, -11.5, 16.2, 0.7), pierre[0])
            remplir(
                trace((-6.6, -11.4), (-6.0, -13.4), (6.0, -13.4), (6.6, -11.4)),
                degrade(-6.6, 0, 6.6, 0, *pierre),
            )
            dome = trace(
                (-6.2, -13.3), (-6.4, -20.4, 0, -20.8), (6.4, -20.4, 6.2, -13.3)
            )
            remplir(dome, degrade(-6.2, 0, 6.2, 0, *plomb))
            with decoupe(dome):
                for k in range(-4, 5):
                    courbe(
                        k * 1.4,
                        -13,
                        k * 1.4,
                        -18.6,
                        0,
                        -20.9,
                        rgba("#3E4E7E", 100),
                        0.13,
                    )
            ligne(0, -20.6, 0, -23, "#FFC93E", 0.24)
            croissant(0, -23.4, 0.7, 0.32, -0.2, 0.6, "#FFC93E")
            for j, y in enumerate((-8.4, -4.4)):
                for k in range(4):
                    px = -5.4 + 3.6 * k
                    remplir(
                        trace(
                            (px - 0.7, y + 1.5),
                            (px - 0.7, y - 0.4),
                            (px, y - 1.7, px + 0.7, y - 0.4),
                            (px + 0.7, y + 1.5),
                        ),
                        "#FFFFFF",
                    )
                    remplir(
                        trace(
                            (px - 0.45, y + 1.3),
                            (px - 0.45, y - 0.3),
                            (px, y - 1.2, px + 0.45, y - 0.3),
                            (px + 0.45, y + 1.3),
                        ),
                        "#4E5E8E",
                    )
            # Portique à trois coupoles
            remplir(rect(-8.4, -4.2, 14.8, 4.2), "#5E4A62")
            for k in range(4):
                remplir(rect(-8.6 + 4.7 * k, -4.4, 0.8, 4.4), pierre[0])
            for k in range(3):
                px = -6.0 + 4.7 * k
                arc = QPainterPath()
                arc.addRect(QRectF(px - 2.35, -5.6, 4.7, 2.6))
                arc.addPath(
                    trace(
                        (px - 1.9, -3.0),
                        (px - 1.9, -4.8, px, -5.0),
                        (px + 1.9, -4.8, px + 1.9, -3.0),
                    )
                )
                remplir(arc, degrade(-8, 0, 6, 0, *pierre))
                remplir(
                    trace(
                        (px - 1.9, -5.5),
                        (px - 1.9, -7.4, px, -7.5),
                        (px + 1.9, -7.4, px + 1.9, -5.5),
                    ),
                    degrade(px - 1.9, 0, px + 1.9, 0, *plomb),
                )

    def riviere_et_pont():
        alea = random.Random(6)
        remplir(
            trace(
                (-2, 64),
                (20, 62.6, 46, 64.4),
                (70, 62.4, 102, 61.6),
                (102, 96),
                (-2, 96),
            ),
            degrade(0, 62, 0, 95, "#BEDC82", "#6EB05A", "#2F7E4E"),
        )
        eau = trace(
            (47, 64.4),
            (53, 66, 49.4, 70),
            (45, 75, 48, 80),
            (52, 87, 40, 96),
            (66, 96),
            (72, 86, 63, 80),
            (58, 75, 62, 70),
            (64, 66.4, 56.6, 64.2),
        )
        trait(eau, "#E9DCC0", 1.4)
        remplir(eau, degrade(0, 64, 0, 95, "#D2F2F2", "#5EBCD4", "#1E7EB0"))
        with decoupe(eau):
            reflets(55, 65, 94, ("#FFFFFF", "#D9F6F6"), alea, 90, 1.7)
            vagues(65, 95, ("#FFFFFF", "#1E6E9E"), alea, 90, 38, 74)
        for x, y, r in (
            (46.6, 78.6, 1.3),
            (64.6, 83.4, 1.5),
            (62.0, 76.4, 1.0),
            (45, 87.4, 1.4),
        ):
            rocher(x, y, 1.5 * r, r, "#FFF2DC", "#C4B0A4", "#6E6478", alea)
        # Pont aux trois arches
        pont = trace(
            (33.6, 73.6),
            (34, 68.4),
            (45, 66.8, 55.4, 62.6),
            (66, 66.8, 77, 68.0),
            (77.4, 73.2),
        )
        for x, y, l, h in (
            (55.4, 73.8, 6.0, 7.4),
            (43.2, 73.8, 3.0, 4.2),
            (67.8, 73.6, 3.0, 4.2),
        ):
            pont.addPath(
                trace(
                    (x - l, y),
                    (x - l, y - h * 1.24, x, y - h * 1.2),
                    (x + l, y - h * 1.24, x + l, y),
                )
            )
        ombre = trace(
            (49.4, 73.8),
            (49.4, 64.6, 55.4, 64.9),
            (61.4, 64.6, 61.4, 73.8),
            (59.4, 73.8),
            (59.6, 66.6, 55.4, 66.6),
            (51.0, 66.6, 51.0, 73.8),
        )
        remplir(ombre, "#6E5A6E")
        moellons(
            pont,
            (33, 62, 78, 74),
            1.7,
            0.86,
            ("#FFF0D6", "#EBD0AE", "#D2B092", "#C09C86"),
            "#8E7078",
            11,
        )
        for x, y, l, h in (
            (55.4, 73.8, 6.0, 7.4),
            (43.2, 73.8, 3.0, 4.2),
            (67.8, 73.6, 3.0, 4.2),
        ):
            trait(
                trace(
                    (x - l, y),
                    (x - l, y - h * 1.24, x, y - h * 1.2),
                    (x + l, y - h * 1.24, x + l, y),
                    ferme=False,
                ),
                "#FFF6E2",
                0.66,
            )
        trait(
            trace(
                (33.6, 68.2),
                (45, 66.4, 55.4, 62.2),
                (66, 66.4, 77.2, 67.8),
                ferme=False,
            ),
            "#FFF6E2",
            0.8,
        )

    # 1.4 -- Monastère de Gračanica --------------------------------------------

    def tambour(x, base, r, h, dome):
        """Tambour à arcatures de brique, coiffé d'une calotte de plomb et d'une croix."""
        brique, pierre = "#C8623E", "#FFE9C8"
        remplir(
            rect(x - r, base - h, 2 * r, h),
            degrade(x - r, 0, x + r, 0, "#F2C49A", "#D98A5E", "#8E4A42"),
        )
        n = 5 if r > 1.6 else 3
        for k in range(n):
            t = -0.8 + 1.6 * k / (n - 1)
            px, w = x + r * math.sin(t * 1.35) * 0.92, r * 0.2 * math.cos(t)
            remplir(
                trace(
                    (px - w * 1.5, base - h * 0.08),
                    (px - w * 1.5, base - h * 0.7),
                    (px, base - h * 1.02, px + w * 1.5, base - h * 0.7),
                    (px + w * 1.5, base - h * 0.08),
                ),
                pierre,
            )
            remplir(
                trace(
                    (px - w, base - h * 0.08),
                    (px - w, base - h * 0.66),
                    (px, base - h * 0.88, px + w, base - h * 0.66),
                    (px + w, base - h * 0.08),
                ),
                "#3E2E4E",
            )
        onde = QPainterPath(QPointF(x - r * 1.12, base - h * 0.98))
        for k in range(n):
            a = x - r * 1.12 + 2.24 * r * k / n
            onde.quadTo(
                a + 1.12 * r / n, base - h * 1.34, a + 2.24 * r / n, base - h * 0.98
            )
        onde.closeSubpath()
        remplir(onde, brique)
        remplir(
            trace(
                (x - r * 1.05, base - h * 1.06),
                (x - r, base - h * 1.06 - dome * 0.9, x, base - h * 1.06 - dome),
                (x + r, base - h * 1.06 - dome * 0.9, x + r * 1.05, base - h * 1.06),
            ),
            degrade(x - r, 0, x + r, 0, "#DCE4EE", "#8E9EBE", "#4E5C86"),
        )
        y = base - h * 1.06 - dome
        ligne(x, y + 0.1, x, y - 1.3 - 0.3 * r, "#FFC93E", 0.24)
        ligne(x - 0.5, y - 0.85 - 0.2 * r, x + 0.5, y - 0.85 - 0.2 * r, "#FFC93E", 0.22)

    def gracanica(x, base, e):
        pierre, brique = ("#FFEFD2", "#EBCBA4", "#C89A80"), "#C05A3A"
        with repere(x, base, e):
            ovale(0, 0.4, 20, 1.2, rgba("#2A4E3E", 130))

            def corps(l, y, h, arcs, graine):
                """Étage à lits de brique et arcades festonnées."""
                forme = trace((-l, y), (-l, y - h), ferme=False)
                pas = 2 * l / arcs
                for k in range(arcs):
                    a = -l + pas * k
                    forme.cubicTo(
                        a,
                        y - h - pas * 0.66,
                        a + pas,
                        y - h - pas * 0.66,
                        a + pas,
                        y - h,
                    )
                forme.lineTo(l, y)
                forme.closeSubpath()
                moellons(
                    forme, (-l, y - h - pas, l, y), 1.7, 0.95, pierre, brique, graine
                )
                with decoupe(forme):
                    for k in range(int(h / 1.9) + 2):
                        ligne(-l, y - 1.0 - 1.9 * k, l, y - 1.0 - 1.9 * k, brique, 0.3)
                    remplir(
                        rect(-l, y - h - pas, 2 * l, h + pas),
                        degrade(
                            -l,
                            0,
                            l,
                            0,
                            rgba("#FFF6DC", 90),
                            rgba("#FFFFFF", 0),
                            rgba("#4E1E3E", 120),
                        ),
                    )
                for k in range(arcs):
                    a = -l + pas * k
                    bord = QPainterPath(QPointF(a + 0.1, y - h))
                    bord.cubicTo(
                        a + 0.1,
                        y - h - pas * 0.66,
                        a + pas - 0.1,
                        y - h - pas * 0.66,
                        a + pas - 0.1,
                        y - h,
                    )
                    trait(bord, "#8E9EBE", 0.86)
                    trait(bord, brique, 0.36)
                    px, w = a + pas / 2, pas * 0.13
                    remplir(
                        trace(
                            (px - w * 1.7, y - h * 0.26),
                            (px - w * 1.7, y - h * 0.86),
                            (px, y - h * 1.24, px + w * 1.7, y - h * 0.86),
                            (px + w * 1.7, y - h * 0.26),
                        ),
                        brique,
                    )
                    remplir(
                        trace(
                            (px - w, y - h * 0.26),
                            (px - w, y - h * 0.84),
                            (px, y - h * 1.08, px + w, y - h * 0.84),
                            (px + w, y - h * 0.26),
                        ),
                        "#3E2E4E",
                    )

            tambour(-6.4, -16.6, 2.0, 4.6, 1.9)
            tambour(6.4, -16.6, 2.0, 4.6, 1.9)
            corps(8.6, -13.4, 4.8, 3, 5)
            tambour(-12.4, -11.6, 2.1, 4.4, 1.9)
            tambour(12.4, -11.6, 2.1, 4.4, 1.9)
            corps(3.8, -19.6, 3.4, 1, 7)
            tambour(0, -23.6, 3.0, 7.0, 2.8)
            corps(16.4, 0, 10.6, 5, 3)
            remplir(
                trace((-2.3, 0.2), (-2.3, -4.8), (0, -7.8, 2.3, -4.8), (2.3, 0.2)),
                brique,
            )
            remplir(
                trace((-1.7, 0.2), (-1.7, -4.6), (0, -6.8, 1.7, -4.6), (1.7, 0.2)),
                "#FFEFD2",
            )
            remplir(
                trace((-1.3, 0.2), (-1.3, -4.4), (0, -6.0, 1.3, -4.4), (1.3, 0.2)),
                "#5E2E2E",
            )

    # 1.5 -- Berger de Šar -----------------------------------------------------

    def chien(x, y, e):
        """Šarplaninac au pelage gris fer et feu, tourné vers la droite."""
        fer, sombre, feu, clair = "#8A8490", "#3E3A4A", "#D2A878", "#F6E6CE"
        alea = random.Random(39)

        def fourrure(points, angle, l, w, tons, n, rangs=1, ecart=0.9):
            axe = lisser(points, 10)
            for r in range(rangs):
                for i in range(n):
                    px, py = axe[int((i + 0.5 * (r % 2)) / n * (len(axe) - 1))]
                    a = angle(i / n) if callable(angle) else angle
                    plume(
                        px + alea.uniform(-0.2, 0.2),
                        py + ecart * r,
                        a + alea.uniform(-9, 9),
                        l * alea.uniform(0.8, 1.2),
                        w,
                        alea.choice(tons),
                    )

        with repere(x, y, e):
            halo(0, 0.4, 14, 1.4, "#1E4A34", 200)
            # Queue en panache
            queue = lisser(
                [(-9.6, -17.6), (-14.6, -17.4), (-15.6, -11.0), (-13.4, -6.0)], 8
            )
            remplir(
                ruban(queue, (2.0, 3.0, 3.2, 1.0)), degrade(-16, 0, -9, 0, sombre, fer)
            )
            fourrure(
                [(-10, -18.4), (-15.6, -17.4), (-17.2, -11), (-14.4, -5.4)],
                lambda t: 190 - 100 * t,
                3.4,
                0.8,
                (sombre, fer, "#6E6878"),
                17,
            )
            fourrure(
                [(-9.6, -15.6), (-12.8, -14.6), (-13.2, -10), (-12.4, -6)],
                lambda t: 100,
                3.0,
                0.8,
                (fer, feu, clair),
                11,
            )
            for pts, l in (
                (
                    [(-5.6, -10), (-4.2, -6.4), (-5.6, -3.4), (-5.2, -0.8)],
                    (3.0, 1.9, 1.3, 1.3),
                ),
                (
                    [(7.6, -10), (7.4, -6), (7.4, -3), (7.4, -0.8)],
                    (2.4, 1.7, 1.4, 1.35),
                ),
            ):
                remplir(ruban(lisser(pts, 6), l), "#96785E")
                ovale(pts[3][0] + 0.5, -0.4, 1.8, 0.95, "#96785E")
            corps = trace(
                (-11.4, -13),
                (-12.0, -20.4, -5.4, -20.8),
                (1.4, -20.4, 7, -22.6),
                (12.4, -20.6, 11.6, -12),
                (10.6, -7.4, 5, -7.6),
                (-2, -6.8, -7, -7.8),
                (-11.0, -9.0, -11.4, -13),
            )
            remplir(corps, degrade(0, -22, 0, -7, sombre, fer, "#B9A698", clair))
            with decoupe(corps):
                pelage(
                    [(-10, -17), (0, -17), (10, -18)],
                    4.0,
                    2.2,
                    -0.9,
                    0.5,
                    (sombre, "#A49CA6", "#6E6878"),
                    0.18,
                    3,
                    260,
                )
                pelage(
                    [(-10, -11), (0, -10.4), (9, -11)],
                    2.4,
                    2.0,
                    -0.5,
                    1,
                    ("#D9C4AC", feu, fer),
                    0.16,
                    4,
                    130,
                )
            fourrure(
                [(-10.6, -9.6), (-4, -8.0), (4, -8.2), (9.6, -9.0)],
                104,
                3.0,
                0.8,
                (clair, feu, "#B9A698"),
                20,
            )
            for pts, l in (
                (
                    [(-8.6, -13), (-10.0, -8.0), (-8.0, -4.4), (-8.8, -0.8)],
                    (4.0, 2.6, 1.5, 1.45),
                ),
                (
                    [(9.4, -13), (10.4, -8), (10.0, -4), (10.2, -0.8)],
                    (3.4, 2.4, 1.7, 1.6),
                ),
            ):
                patte = ruban(lisser(pts, 7), l)
                remplir(
                    patte,
                    degrade(0, -13, 0, 0, rgba(feu, 0), rgba(feu, 230), feu, clair),
                )
                with decoupe(patte):
                    pelage(
                        [(pts[1][0], -8), (pts[2][0], -5), (pts[3][0], -2)],
                        1.4,
                        1.3,
                        -0.2,
                        1,
                        ("#E2C49A", "#B9906A"),
                        0.13,
                        5,
                        46,
                    )
                px = pts[3][0]
                remplir(
                    trace(
                        (px - 1.7, 0.4),
                        (px - 1.8, -1.6, px + 0.4, -1.8),
                        (px + 2.9, -1.8, px + 2.9, 0.4),
                    ),
                    clair,
                )
                for k in range(3):
                    ligne(
                        px + 0.5 + 0.8 * k,
                        -0.7,
                        px + 0.6 + 0.8 * k,
                        0.3,
                        "#8E6E5A",
                        0.17,
                    )
            fourrure(
                [(-9.8, -10.6), (-10.6, -8.6), (-10.0, -6)],
                118,
                2.2,
                0.62,
                (feu, "#E2C49A"),
                7,
            )
            # Collerette
            for r, (d, l, tons) in enumerate(
                (
                    (0, 5.4, (sombre, "#5E5868")),
                    (-1.9, 5.0, (fer, "#6E6878", feu)),
                    (-3.8, 4.6, (clair, "#C9BDB4", feu)),
                )
            ):
                for k in range(19):
                    a = 28 + 184 * k / 18
                    r0 = math.radians(a)
                    plume(
                        11.2 + (4.6 + d * 0.5) * math.cos(r0),
                        -23.6 + (4.9 + d * 0.5) * math.sin(r0),
                        a + 14 * math.cos(r0),
                        l * alea.uniform(0.85, 1.1),
                        1.15,
                        tons[k % len(tons)],
                    )
            # Tête : masque sombre, sourcils feu, langue pendante
            remplir(
                trace(
                    (6.2, -29.4),
                    (3.4, -29.0, 3.6, -24.6),
                    (4.6, -21.6, 6.8, -22.6),
                    (8.6, -25.0, 8.8, -28.8),
                ),
                degrade(3, 0, 9, 0, "#2E2A3A", sombre),
            )
            tete = trace(
                (6.4, -27.0),
                (6.8, -32.0, 11.6, -31.8),
                (15.2, -31.6, 16.2, -28.0),
                (18.6, -27.2, 20.4, -25.6),
                (21.4, -24.2, 20.4, -22.8),
                (17.6, -20.8, 14.6, -20.6),
                (8.6, -19.8, 6.6, -23.0),
                (6.0, -25.0, 6.4, -27.0),
            )
            remplir(tete, degrade(6, -31, 15, -21, "#6E6878", fer, "#C4AC96"))
            with decoupe(tete):
                pelage(
                    [(8, -28), (10, -25), (12, -22)],
                    2.4,
                    1.5,
                    -0.6,
                    1,
                    (clair, sombre, feu),
                    0.15,
                    8,
                    110,
                )
                remplir(
                    trace(
                        (13.8, -28.4),
                        (17, -28.6, 22, -26),
                        (22, -21),
                        (16.4, -20.6, 14.4, -23.4),
                        (12.8, -26, 13.8, -28.4),
                    ),
                    degrade(13, 0, 21, 0, "#4E4858", "#241F2E"),
                )
            remplir(
                trace(
                    (9.0, -31.4),
                    (7.4, -33.0, 5.2, -31.6),
                    (3.8, -28.4, 5.2, -25.6),
                    (7.4, -26.0, 8.8, -28.4),
                ),
                degrade(4, 0, 9, 0, "#2E2A3A", "#5E5868"),
            )
            remplir(
                trace(
                    (15.6, -22.2),
                    (17.4, -21.6, 18.6, -22.4),
                    (18.8, -19.6, 17.0, -18.8),
                    (15.4, -19.4, 15.6, -22.2),
                ),
                "#F2808E",
            )
            ligne(17.1, -21.6, 17.0, -19.6, "#C85E70", 0.2)
            courbe(14.4, -23.0, 17.2, -21.4, 20.2, -23.0, "#120E18", 0.3)
            remplir(
                trace(
                    (19.2, -26.4),
                    (20.8, -26.8, 21.3, -25.2),
                    (20.6, -24.2, 19.4, -24.8),
                ),
                "#0E0B14",
            )
            ovale(20.2, -25.9, 0.32, 0.2, rgba("#FFFFFF", 170))
            ovale(13.2, -27.8, 0.95, 0.5, feu)
            ovale(13.6, -26.7, 0.66, 0.62, "#7E4A26")
            ovale(13.7, -26.7, 0.38, 0.4, "#0E0B14")
            ovale(13.5, -26.95, 0.17, 0.17, "#FFFFFF")

    # 1.6 -- Musicien au plis et danseuse --------------------------------------

    def visage(x, y, peau, moustache=False):
        remplir(rect(x - 0.8, y + 1.4, 1.6, 2.2), mix(peau, "#5E2A2A", 0.3))
        ovale(x, y, 1.95, 2.35, peau)
        halo(x - 0.5, y + 0.4, 1.1, 1.3, "#FFE6D0", 130)
        for s in (-0.75, 0.75):
            ovale(x + s, y - 0.1, 0.26, 0.23, "#241418")
            courbe(
                x + s - 0.46,
                y - 0.75,
                x + s,
                y - 1.1,
                x + s + 0.46,
                y - 0.75,
                "#3A241E",
                0.2,
            )
        courbe(
            x,
            y + 0.1,
            x + 0.3,
            y + 0.7,
            x - 0.1,
            y + 0.8,
            mix(peau, "#8E3A2A", 0.4),
            0.16,
        )
        if moustache:
            remplir(
                trace(
                    (x - 1.1, y + 1.4),
                    (x, y + 0.7, x + 1.1, y + 1.4),
                    (x, y + 1.2, x - 1.1, y + 1.4),
                ),
                "#3A241E",
            )
            courbe(x - 0.4, y + 1.6, x, y + 1.8, x + 0.4, y + 1.6, "#B04A3E", 0.2)
        else:
            remplir(
                trace(
                    (x - 0.7, y + 1.2),
                    (x, y + 1.5, x + 0.7, y + 1.2),
                    (x, y + 2.2, x - 0.7, y + 1.2),
                ),
                "#D23A4A",
            )

    def musicien(x, y, e):
        peau = "#EBC09A"
        with repere(x, y, e):
            halo(0, 0.5, 7, 1.1, "#1E4A34", 190)
            for s in (-1, 1):  # tirq de laine blanche à galons noirs
                jambe = ruban(
                    lisser([(s * 1.4, -13), (s * 2.1, -7), (s * 2.0, -1.4)], 6),
                    (2.1, 1.6, 1.1),
                )
                remplir(
                    jambe,
                    degrade(
                        s * 1.6 - 2, 0, s * 1.6 + 2, 0, "#FFFFFF", "#F2EAE4", "#C4B6C4"
                    ),
                )
                courbe(s * 1.7, -12.4, s * 2.5, -7, s * 2.4, -1.6, "#241E2E", 0.4)
                remplir(
                    trace(
                        (s * 2.0 - 1.3, 0.3),
                        (s * 2.0 - 1.1, -1.4),
                        (s * 2.0 + 1.1, -1.4),
                        (s * 2.0 + 1.1 + 1.3 * (s > 0), 0.3),
                    ),
                    "#6E3A2A",
                )
            buste = trace(
                (-3.4, -23.8),
                (0, -25.0, 3.4, -23.8),
                (3.3, -18, 3.0, -12.4),
                (-3.0, -12.4),
                (-3.3, -18, -3.4, -23.8),
            )
            remplir(buste, degrade(-3.4, 0, 3.4, 0, "#FFFFFF", "#FFFFFF", "#D2C6D9"))
            for s in (-1, 1):
                gilet = trace(
                    (s * 1.0, -24.6),
                    (s * 3.5, -24.0),
                    (s * 3.5, -14.6),
                    (s * 1.6, -14.8),
                    (s * 1.2, -19, s * 1.0, -24.6),
                )
                remplir(
                    gilet,
                    degrade(min(0, s * 3), 0, max(0, s * 3), 0, "#2E2636", "#1A1624"),
                )
                trait(
                    trace(
                        (s * 1.0, -24.4), (s * 1.2, -19, s * 1.6, -14.9), ferme=False
                    ),
                    "#FFC83E",
                    0.32,
                )
                for k in range(3):
                    ovale(s * 2.4, -22.2 + 2.5 * k, 0.42, 0.42, "#FFC83E")
            for k in range(4):
                ligne(
                    -3.1,
                    -14.6 + 0.66 * k,
                    3.1,
                    -14.4 + 0.66 * k,
                    ("#D2263A", "#FFC83E", "#D2263A", "#1E7E5A")[k],
                    0.6,
                )
            visage(0, -27.8, peau, True)
            plis = trace(
                (-2.1, -28.8),
                (-2.4, -33.2, 0, -33.4),
                (2.4, -33.2, 2.1, -28.8),
                (0, -29.6, -2.1, -28.8),
            )
            remplir(plis, degrade(-2.2, 0, 2.2, 0, "#FFFFFF", "#F6F0EA", "#C9BCC9"))
            # Çifteli au long manche
            with repere(1.0, -17.4, 1, -28):
                ligne(1.0, 0, 15.4, 0, "#8E5230", 0.72)
                for k in range(9):
                    ligne(4.4 + 1.1 * k, -0.36, 4.4 + 1.1 * k, 0.36, "#FFE9B4", 0.14)
                remplir(
                    trace(
                        (-6.0, 0),
                        (-5.4, -2.7, -1.6, -2.4),
                        (0.8, -1.8, 2.2, -0.3),
                        (2.2, 0.3),
                        (0.8, 1.8, -1.6, 2.4),
                        (-5.4, 2.7, -6.0, 0),
                    ),
                    degrade(0, -2.6, 0, 2.6, "#F2BE7E", "#C98244", "#7E4426"),
                )
                ovale(-1.4, 0, 0.62, 0.62, "#4E2620")
                for d in (-0.17, 0.17):
                    ligne(-4.6, d, 15.2, d, "#FFFBEA", 0.09)
                remplir(rect(15.0, -0.7, 2.2, 1.4), "#7E4426")
                for d in (-1.0, 1.0):
                    ligne(15.8, 0, 15.8, d, "#FFC83E", 0.3)
            for pts, l in (
                ([(-3.2, -23.0), (-5.6, -18.8), (-2.0, -16.4)], (1.4, 1.25, 0.9)),
                ([(3.2, -23.0), (7.4, -21.4), (9.0, -21.8)], (1.4, 1.2, 0.85)),
            ):
                manche = ruban(lisser(pts, 7), l)
                remplir(manche, degrade(0, -24, 0, -16, "#FFFFFF", "#DCD0E0"))
                ovale(pts[2][0] + 0.3, pts[2][1], 0.85, 0.75, peau)

    def danseuse(x, y, e):
        peau = "#F2CCA8"
        with repere(x, y, e):
            halo(0, 0.5, 8, 1.2, "#1E4A34", 190)
            for px in (-1.3, 1.5):
                ovale(px, 0, 1.2, 0.5, "#8E1E2E")
            jupe = trace(
                (-2.6, -15.4),
                (-5.4, -9, -8.4, -2.6),
                (-4.4, -0.2, 0, -0.6),
                (4.4, -0.2, 8.4, -2.6),
                (5.4, -9, 2.6, -15.4),
            )
            remplir(jupe, degrade(-8, 0, 8, 0, "#FFFFFF", "#FFFFFF", "#D9CCDC"))
            with decoupe(jupe):
                for k in range(3):
                    courbe(
                        -9,
                        -3.6 - 1.5 * k,
                        0,
                        -1.6 - 1.5 * k,
                        9,
                        -3.6 - 1.5 * k,
                        ("#D2263A", "#FFC83E", "#1E7E5A")[k],
                        0.55,
                    )
                for t in (-5, -2, 2, 5):
                    courbe(
                        t * 0.4,
                        -15,
                        t * 0.8,
                        -9,
                        t * 1.3,
                        0,
                        rgba("#A898B4", 140),
                        0.26,
                    )
            tablier = trace(
                (-1.9, -15.2),
                (-2.9, -8, -2.9, -3.2),
                (0, -2.0, 2.9, -3.2),
                (2.9, -8, 1.9, -15.2),
            )
            remplir(tablier, degrade(-3, 0, 3, 0, "#E2344A", "#A8142E"))
            with decoupe(tablier):
                for j in range(6):
                    for i in range(3):
                        px, py = -2.0 + 2.0 * i + 1.0 * (j % 2) - 0.5, -13.6 + 2.0 * j
                        remplir(
                            trace(
                                (px - 0.6, py),
                                (px, py - 0.75),
                                (px + 0.6, py),
                                (px, py + 0.75),
                            ),
                            ("#FFC83E", "#FFFFFF", "#2E9E6E")[(i + j) % 3],
                        )
            for pts in (
                [(-2.6, -22.4), (-7.0, -23.4), (-8.6, -28.4)],
                [(2.6, -22.4), (7.0, -20.8), (9.6, -25.0)],
            ):
                manche = ruban(lisser(pts, 7), (1.4, 1.5, 1.3))
                remplir(manche, degrade(0, -28, 0, -20, "#FFFFFF", "#E2D6E4"))
                hx, hy = pts[2]
                ovale(hx, hy - 0.7, 0.8, 0.85, peau)
            remplir(
                trace(
                    (-8.8, -29.4),
                    (-11.8, -31.8, -13.6, -29.4),
                    (-12.0, -28.6, -12.6, -26.4),
                    (-10.4, -27.4, -8.6, -28.6),
                ),
                degrade(-13, 0, -8, 0, "#FFE46E", "#E2263A"),
            )
            corsage = trace(
                (-2.9, -23.4),
                (0, -22.0, 2.9, -23.4),
                (2.7, -19, 2.4, -14.8),
                (0, -14.0, -2.4, -14.8),
                (-2.7, -19, -2.9, -23.4),
            )
            remplir(corsage, degrade(-3, 0, 3, 0, "#C8203A", "#8E0E28"))
            for s in (-1, 1):
                trait(
                    trace((s * 2.6, -23), (s * 0.6, -19, s * 1.6, -15), ferme=False),
                    "#FFC83E",
                    0.42,
                )
            for k in range(7):  # collier de pièces
                ovale(
                    -1.8 + 0.6 * k,
                    -22.6 + 0.9 * math.sin(math.pi * k / 6),
                    0.36,
                    0.36,
                    "#FFD87E",
                )
            remplir(
                trace(
                    (-2.1, -27.2), (-3.0, -24.0, -2.2, -20.8), (-1.4, -22, -1.3, -25)
                ),
                "#4E2E26",
            )
            visage(0, -26.8, peau)
            remplir(
                trace(
                    (-2.2, -26.6),
                    (-2.4, -29.8, 0, -29.8),
                    (2.4, -29.8, 2.2, -26.6),
                    (1.2, -28.2, 0, -28.4),
                    (-1.2, -28.2, -2.2, -26.6),
                ),
                "#4E2E26",
            )
            foulard = trace(
                (-2.3, -27.6),
                (-2.5, -30.9, 0, -30.9),
                (2.5, -30.9, 2.3, -27.6),
                (0, -29.6, -2.3, -27.6),
            )
            remplir(foulard, "#FFFFFF")
            remplir(
                trace((1.9, -29.2), (4.2, -26, 3.6, -20.8), (2.4, -22.4, 2.0, -26)),
                "#F2EAF2",
            )
            for k in range(7):
                t = k / 6
                ovale(
                    -2.0 + 4.0 * t,
                    -28.0 - 1.3 * math.sin(math.pi * t),
                    0.36,
                    0.36,
                    ("#FFC83E", "#E2263A")[k % 2],
                )

    # 1.7 -- Pivoines et filigrane ---------------------------------------------

    def pivoine(x, y, r, pied, angle):
        courbe(x, y, x + 0.8, (y + pied) / 2, x, pied, "#3E7E42", 0.42)
        for k, a in enumerate((-148, -30, 170, 12)):
            for d in (-24, 0, 24):
                feuille(
                    x + 0.4,
                    y + (pied - y) * (0.42 + 0.12 * k),
                    a + d,
                    3.0,
                    0.62,
                    ("#2F8E50", "#4EA85A")[k % 2],
                    "#A4DC8E",
                )
        corolle(x, y, r, 8, angle, "#C8101E", "#F2402E", 0.52, 0, 0.88)
        corolle(x, y, r * 0.74, 6, angle + 20, "#E2202A", "#FF6E4E", 0.56, 0, 0.88)
        for k in range(20):
            a, d = k * 2.4, r * 0.075 * math.sqrt(k)
            ovale(
                x + d * math.cos(a),
                y + 0.86 * d * math.sin(a),
                r * 0.07,
                r * 0.08,
                ("#FFD23E", "#F2A41E")[k % 2],
            )

    def champ():
        alea = random.Random(1389)
        remplir(
            trace((-2, 86), (16, 83.6, 34, 86.4), (43, 88, 44, 96), (-2, 96)),
            degrade(0, 84, 0, 95, "#A4D26E", "#2F7E4E"),
        )
        remplir(
            trace((62, 96), (66, 87, 80, 85.4), (92, 84.6, 102, 84), (102, 96)),
            degrade(0, 84, 0, 95, "#A4D26E", "#2F7E4E"),
        )
        herbes(210, (-1, 87, 43, 95), 3.0, ("#8ECB5E", "#3E8E4E", "#D9EE92"), alea)
        herbes(200, (66, 87, 101, 95), 3.0, ("#8ECB5E", "#3E8E4E", "#D9EE92"), alea)

    def filigrane():
        """Frise d'argent filigrané sur velours."""
        remplir(rect(-1, 94.4, 102, 7), degrade(0, 94, 0, 100, "#24357E", "#121C4E"))
        argent = "#E9EFFA"
        for y in (94.4, 99.6):
            remplir(rect(-1, y, 102, 0.42), argent)
            for k in range(68):
                ovale(
                    0.6 + 1.5 * k, y + (0.75 if y < 96 else -0.32), 0.17, 0.17, argent
                )
        for i in range(11):
            x = 4.6 + 9.1 * i
            for s in (-1, 1):
                for v in (-1, 1):
                    trait(
                        trace(
                            (x, 97.2),
                            (x + s * 1.2, 97.2 + v * 2.2, x + s * 2.8, 97.2 + v * 1.4),
                            (x + s * 3.9, 97.2 + v * 0.5, x + s * 2.7, 97.2 + v * 0.3),
                            (x + s * 2.0, 97.2 + v * 0.4, x + s * 2.4, 97.2 + v * 0.95),
                            ferme=False,
                        ),
                        argent,
                        0.24,
                    )
            for k in range(8):
                a = k * math.pi / 4
                ovale(x + 1.0 * math.cos(a), 97.2 + 1.0 * math.sin(a), 0.3, 0.3, argent)
            ovale(x, 97.2, 0.6, 0.6, "#E2263A")
            ovale(x - 0.15, 97.0, 0.18, 0.18, "#FFC4C4")
            trait(
                trace(
                    (x + 4.55, 95.7), (x + 5.4, 97.2), (x + 4.55, 98.7), (x + 3.7, 97.2)
                ),
                argent,
                0.24,
            )
            ovale(x + 4.55, 97.2, 0.34, 0.34, "#5EC4E2")

    # 1.8 -- Drapeau -----------------------------------------------------------

    def drapeau():
        l, h = 18.9, 13.5
        with cadre_drapeau(l, h):
            painter.fillRect(QRectF(0, 0, l, h), QColor("#244AA5"))
            with repere(0, 0, l / 840):
                remplir(
                    trace(
                        (425, 190),
                        (430, 203),
                        (421, 208),
                        (474, 222),
                        (481, 245),
                        (488, 241),
                        (494, 250),
                        (498, 268),
                        (528, 276),
                        (522, 305),
                        (557, 308),
                        (568, 322),
                        (582, 316),
                        (592, 326),
                        (586, 349),
                        (565, 379),
                        (563, 394),
                        (545, 398),
                        (546, 408),
                        (562, 422),
                        (542, 424),
                        (532, 417),
                        (528, 428),
                        (520, 426),
                        (511, 435),
                        (509, 458),
                        (488, 459),
                        (469, 434),
                        (409, 467),
                        (407, 502),
                        (393, 514),
                        (372, 510),
                        (370, 498),
                        (378, 487),
                        (361, 431),
                        (328, 405),
                        (311, 406),
                        (299, 367),
                        (279, 350),
                        (285, 327),
                        (261, 312),
                        (278, 296),
                        (306, 302),
                        (318, 286),
                        (348, 284),
                        (361, 276),
                        (355, 265),
                        (359, 255),
                        (385, 240),
                        (392, 226),
                        (378, 206),
                        (412, 184),
                    ),
                    "#D0A650",
                )
                for x, y in (
                    (217, 163),
                    (295.7, 134.4),
                    (378, 120),
                    (461.8, 120),
                    (544, 134.4),
                    (623, 163),
                ):
                    remplir(etoile(x, y, 34.6), "#FFFFFF")

    # 1.9 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        monts()
        forteresse()
        vieille_ville()
        mosquee(20.4, 66.4, 0.84)
        gracanica(82, 65.4, 0.98)
        volee(((40, 24, 0.7), (44, 22, 0.5), (60, 28, 0.6)), "#4E6496")
        riviere_et_pont()
        champ()
        chien(19.4, 92.6, 1.02)
        danseuse(83, 91.6, 0.9)
        musicien(60.6, 91.8, 0.94)
        for x, y, r, p, a in (
            (97, 82.6, 2.7, 95, 10),
            (70.6, 88.0, 2.2, 95, 30),
            (92.8, 88.8, 2.4, 95, 50),
            (40.6, 87.4, 2.3, 95, 15),
            (3.4, 86.6, 2.2, 95, 70),
            (74.4, 91.6, 1.7, 95, 5),
            (36.4, 91.4, 1.8, 95, 40),
            (98.6, 90.6, 2.0, 95, 0),
        ):
            pivoine(x, y, r, p, a)
        filigrane()
        assombrir_bords("#14205E", 90)
        drapeau()
    finally:
        painter.restore()
