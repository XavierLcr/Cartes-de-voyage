################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.066 – Danemark                                                           #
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


def draw_denmark_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    Matin sur le Danemark : les façades colorées de Nyhavn et ses vieux gréements,
    le château de Kronborg au bord de l'Øresund et les éoliennes en mer. Un cygne
    tuberculé, oiseau national, promène ses petits, dont le vilain petit canard,
    sous les yeux de la petite sirène d'Andersen ; un vélo fleuri, des marguerites
    et une frise de cœurs tressés complètent le tableau.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (62.0, 27.0)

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

    # 1.2 -- Ciel --------------------------------------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 54),
            degrade(0, 0, 0, 50, "#2E7CC8", "#6FB4E6", "#BFE2F2", "#FFE9C4", "#FFD9A8"),
        )
        halo(*SOLEIL, 52, 38, "#FFF8D6", 235)
        rayons(*SOLEIL, 30, 112, "#FFFDEC", 40)
        ovale(*SOLEIL, 5.2, 5.2, "#FFFFF2")
        alea = random.Random(1219)
        for x, y, l, h in (
            (36, 10, 10, 2.8),
            (84, 11, 13, 3.6),
            (94, 28, 9, 2.4),
            (52, 19, 6, 1.6),
        ):
            nuage(x, y, l, h, "#FFFFFF", "#FFF0DC", "#A9C2E2", alea, 28)

    # 1.3 -- Øresund, éoliennes et Kronborg ------------------------------------

    def oresund():
        alea = random.Random(1602)
        remplir(
            rect(-1, 48, 102, 47),
            degrade(
                0, 48, 0, 94, "#D9EFE9", "#7CC4D4", "#2F8FB8", "#175E92", "#0F4576"
            ),
        )
        remplir(
            trace(
                (50, 48.4),
                (60, 47.2, 70, 47.8),
                (84, 47.0, 102, 47.6),
                (102, 49),
                (50, 49),
            ),
            "#8FAAC0",
        )
        reflets(62, 49, 74, ("#FFFFFF", "#FFF3C8"), alea, 110, 1.5)
        vagues(49.4, 93, ("#FFFFFF", "#BFEBF2", "#0F4576"), alea, 430, 24, 103)

    def eolienne(x, base, h, a):
        remplir(
            trace(
                (x - 0.022 * h, base),
                (x - 0.01 * h, base - h),
                (x + 0.01 * h, base - h),
                (x + 0.022 * h, base),
            ),
            degrade(x - 0.02 * h, 0, x + 0.02 * h, 0, "#FFFFFF", "#B9CADC"),
        )
        remplir(rect(x - 0.03 * h, base - 0.05 * h, 0.06 * h, 0.05 * h), "#FFC93E")
        for k in range(3):
            with repere(x, base - h, 1, a + 120 * k):
                remplir(
                    trace(
                        (0, -0.016 * h),
                        (0.16 * h, -0.045 * h),
                        (0.6 * h, -0.004 * h),
                        (0.6 * h, 0.004 * h),
                        (0, 0.016 * h),
                    ),
                    "#FFFFFF",
                )
        ovale(x, base - h, 0.026 * h, 0.026 * h, "#DCE6F0")

    def fleche(x, y, l, h, cuivre):
        """Flèche renaissance : bulbe, lanterne et aiguille."""
        remplir(
            trace(
                (x - l, y),
                (x - l * 0.95, y - h * 0.2, x - l * 0.42, y - h * 0.26),
                (x + l * 0.42, y - h * 0.26),
                (x + l * 0.95, y - h * 0.2, x + l, y),
            ),
            cuivre,
        )
        remplir(rect(x - l * 0.34, y - h * 0.4, l * 0.68, h * 0.15), "#F2DDB4")
        remplir(
            trace(
                (x - l * 0.52, y - h * 0.39),
                (x - l * 0.4, y - h * 0.5, x - l * 0.13, y - h * 0.56),
                (x, y - h),
                (x + l * 0.13, y - h * 0.56),
                (x + l * 0.4, y - h * 0.5, x + l * 0.52, y - h * 0.39),
            ),
            cuivre,
        )
        ovale(x, y - h, l * 0.09, l * 0.09, "#FFC93E")

    def kronborg(x, base, e):
        pierre = ("#FFF0D0", "#EBCFA2", "#B99682")
        with repere(x, base, e):
            cuivre = degrade(-16, 0, 16, 0, "#A9E2C6", "#5FB89C", "#2F7E78")
            remplir(
                trace(
                    (-24, 1.4),
                    (-20, -2.6, -14, -2.4),
                    (14, -2.8, 22, -1.8),
                    (26, 0, 27, 1.4),
                ),
                degrade(0, -3, 0, 1.4, "#9CC46E", "#4E8E5A"),
            )
            for bx, l, h in ((-15.4, 13.4, 8.6), (2.4, 13.0, 8.6), (-4.0, 9.0, 7.4)):
                remplir(rect(bx, -2.4 - h, l, h), degrade(bx, 0, bx + l, 0, *pierre))
                remplir(
                    trace(
                        (bx - 0.4, -2.4 - h),
                        (bx + 0.8, -5.8 - h),
                        (bx + l - 0.8, -5.8 - h),
                        (bx + l + 0.4, -2.4 - h),
                    ),
                    cuivre,
                )
                n = int(l / 1.5)
                for i in range(n):
                    for y in (-8.6, -5.6):
                        remplir(
                            rect(bx + 0.6 + i * (l - 0.8) / n, y, 0.55, 1.3), "#6E5A78"
                        )
                for i in range(int(l / 4)):  # lucarnes
                    px = bx + 2.2 + i * 3.8
                    remplir(
                        trace(
                            (px - 0.7, -3.4 - h),
                            (px - 0.7, -4.8 - h),
                            (px, -6.0 - h),
                            (px + 0.7, -4.8 - h),
                            (px + 0.7, -3.4 - h),
                        ),
                        pierre[0],
                    )
                    remplir(rect(px - 0.28, -4.7 - h, 0.56, 0.9), "#6E5A78")
            for px, l, h, f in (
                (-15.4, 1.9, 13.6, 8.0),
                (15.4, 1.8, 13.0, 7.4),
                (6.0, 2.5, 18.6, 10.6),
                (-4.6, 1.5, 12.4, 6.4),
            ):
                remplir(
                    rect(px - l, -2.2 - h, 2 * l, h),
                    degrade(px - l, 0, px + l, 0, *pierre),
                )
                for k in range(3):
                    remplir(rect(px - 0.35, -h + 0.4 + k * 2.7, 0.7, 1.3), "#6E5A78")
                remplir(rect(px - l * 1.14, -2.5 - h, 2.28 * l, 0.5), "#FFF8E6")
                fleche(px, -2.5 - h, l, f, cuivre)
            ligne(6.0, -31.6, 6.0, -34.4, "#5E5A78", 0.16)
            remplir(trace((6.0, -34.4), (8.6, -34.0), (6.0, -32.6)), "#C8102E")
            remplir(
                trace((-23, 1.6), (-21.6, -1.2), (24, -1.0), (26, 1.6)),
                degrade(0, -1, 0, 1.6, "#D9BE9C", "#96807E"),
            )
            for k in range(15):
                ligne(
                    -20.6 + 3.1 * k,
                    -0.9,
                    -20.4 + 3.1 * k,
                    1.4,
                    rgba("#7E6A74", 110),
                    0.12,
                )

    # 1.4 -- Nyhavn ------------------------------------------------------------

    def fenetre(x, y, l, h):
        remplir(rect(x - 0.14, y - 0.14, l + 0.28, h + 0.28), "#FFFFFF")
        remplir(rect(x, y, l, h), degrade(0, y, 0, y + h, "#9CC8E2", "#2E4E7E"))
        ligne(x + l / 2, y, x + l / 2, y + h, "#FFFFFF", 0.13)
        ligne(x, y + h * 0.42, x + l, y + h * 0.42, "#FFFFFF", 0.12)

    def maison(x, base, l, h, c, toit, n, etages, pignon=False):
        """Façade de marchand : crépi vif, fenêtres à croisillons, toit de tuiles."""
        haut = base - h
        if pignon:
            remplir(
                trace(
                    (x, haut + 0.1), (x + l * 0.5, haut - l * 0.62), (x + l, haut + 0.1)
                ),
                degrade(
                    x, 0, x + l, 0, mix(c, "#FFFFFF", 0.22), mix(c, "#3A2040", 0.12)
                ),
            )
            trait(
                trace(
                    (x - 0.1, haut),
                    (x + l * 0.5, haut - l * 0.64),
                    (x + l + 0.1, haut),
                    ferme=False,
                ),
                toit,
                0.62,
            )
            fenetre(x + l * 0.5 - 0.6, haut - l * 0.3, 1.2, 1.7)
        else:
            remplir(
                trace(
                    (x - 0.2, haut),
                    (x + 0.5, haut - 4.0),
                    (x + l - 0.5, haut - 4.0),
                    (x + l + 0.2, haut),
                ),
                degrade(
                    0,
                    haut - 4,
                    0,
                    haut,
                    mix(toit, "#FFFFFF", 0.2),
                    toit,
                    mix(toit, "#3A1030", 0.25),
                ),
            )
            for k in range(4):
                ligne(
                    x + 0.3,
                    haut - 0.7 - k * 0.9,
                    x + l - 0.3,
                    haut - 0.7 - k * 0.9,
                    rgba("#4A1A2E", 70),
                    0.14,
                )
            for k in range(max(1, n // 2)):  # lucarnes
                px = x + l * (k + 0.5) / max(1, n // 2)
                remplir(rect(px - 0.75, haut - 2.7, 1.5, 2.2), mix(c, "#FFFFFF", 0.35))
                remplir(
                    trace(
                        (px - 1.0, haut - 2.6), (px, haut - 3.6), (px + 1.0, haut - 2.6)
                    ),
                    mix(toit, "#2A1030", 0.3),
                )
                remplir(rect(px - 0.42, haut - 2.3, 0.84, 1.4), "#3E5E8E")
            remplir(rect(x + l * 0.74, haut - 5.4, 1.0, 2.0), "#A8523E")
        remplir(
            rect(x, haut, l, h),
            degrade(x, 0, x + l, 0, mix(c, "#FFFFFF", 0.2), c, mix(c, "#3A2040", 0.16)),
        )
        remplir(rect(x - 0.15, haut - 0.1, l + 0.3, 0.5), mix(c, "#FFFFFF", 0.6))
        pas = (h - 5.6) / etages
        for j in range(etages):
            for i in range(n):
                fenetre(
                    x + l * (i + 0.5) / n - 0.62,
                    haut + 1.1 + j * pas,
                    1.24,
                    min(2.3, pas * 0.66),
                )
        remplir(rect(x, base - 4.3, l, 0.36), mix(c, "#2A1030", 0.35))
        for i in range(n):  # rez-de-chaussée : vitrines et porte
            px = x + l * (i + 0.5) / n
            if i == n // 2:
                remplir(rect(px - 0.75, base - 3.4, 1.5, 3.4), "#FFFFFF")
                remplir(rect(px - 0.52, base - 3.2, 1.04, 3.2), mix(c, "#142040", 0.7))
            else:
                fenetre(px - 0.7, base - 3.3, 1.4, 1.9)

    def parasol(x, y, e, c):
        ligne(x, y, x, y - 3.4 * e, "#6E4A3E", 0.2 * e)
        remplir(
            trace(
                (x - 2.0 * e, y - 2.7 * e),
                (x - 1.0 * e, y - 3.9 * e, x, y - 4.1 * e),
                (x + 1.0 * e, y - 3.9 * e, x + 2.0 * e, y - 2.7 * e),
                (x, y - 3.1 * e, x - 2.0 * e, y - 2.7 * e),
            ),
            degrade(x - 2 * e, 0, x + 2 * e, 0, mix(c, "#FFFFFF", 0.35), c),
        )

    def nyhavn():
        for x, l, h, c, t, n, et, p in (
            (-1.4, 7.4, 21.0, "#E9A23A", "#C8502E", 3, 3, False),
            (6.0, 6.0, 24.6, "#D2433A", "#8E3A34", 2, 3, True),
            (12.0, 7.6, 20.4, "#3E86B8", "#C8502E", 3, 3, False),
            (19.6, 5.8, 23.2, "#F6D05E", "#B0402E", 2, 3, True),
            (25.4, 7.8, 19.4, "#E8765A", "#A83C32", 3, 3, False),
            (33.2, 5.4, 21.6, "#6EAF86", "#C8502E", 2, 3, True),
            (38.6, 7.0, 17.6, "#F4E6CE", "#B0402E", 3, 2, False),
            (45.6, 5.6, 18.6, "#7E9ACA", "#8E3A34", 2, 2, True),
        ):
            maison(x, 61.4, l, h, c, t, n, et, p)
        remplir(
            trace((-2, 61.2), (52, 61.2), (55, 63.4), (-2, 63.8)),
            degrade(0, 61, 0, 64, "#F2DCC0", "#C9AE9E"),
        )
        remplir(
            trace((-2, 63.6), (55, 63.3), (54.4, 67), (-2, 68.6)),
            degrade(0, 63, 0, 68, "#A8948E", "#5E5668"),
        )
        joints = QPainterPath()
        for k in range(20):
            joints.moveTo(k * 2.8 + (0.6 if k % 2 else 0), 63.8)
            joints.lineTo(k * 2.8 + (0.6 if k % 2 else 0), 67.4)
        trait(joints, rgba("#3A3448", 110), 0.14)
        ligne(-1, 65.5, 54.6, 65.0, rgba("#3A3448", 120), 0.16)
        for x, c in (
            (3, "#FFFFFF"),
            (15.6, "#D2433A"),
            (22.6, "#FFFFFF"),
            (36.4, "#D2433A"),
            (48.4, "#FFFFFF"),
        ):
            parasol(x, 62.6, 0.86, c)
        for x, h, b in (
            (9, "#2E5E9E", "#2A2A3E"),
            (11, "#FFD04A", "#3A3A5E"),
            (29.6, "#D2433A", "#2A2A3E"),
            (42.6, "#4E9E7A", "#3A3A5E"),
            (44.6, "#FFFFFF", "#5E3A4E"),
        ):
            passant(x, 63.0, 0.72, h, b, "#F2C8A4", "#E9B44E")

    def vieux_greement(x, y, e, coque, sens=1):
        """Ketch de bois amarré, voiles ferlées."""
        with repere(x, y, e, 0, sens):
            halo(0, 0.7, 13, 1.2, "#0F2E56", 190)
            bois = "#8A5636"
            for mx, h in ((-3.0, 25), (6.2, 18)):
                remplir(
                    trace(
                        (mx - 0.32, -2),
                        (mx - 0.14, -h),
                        (mx + 0.14, -h),
                        (mx + 0.32, -2),
                    ),
                    degrade(mx - 0.3, 0, mx + 0.3, 0, "#C98E5A", bois),
                )
                for s in (-1, 1):
                    for k in (2.2, 3.4):
                        ligne(
                            mx, -h * 0.84, mx + s * k, -2.4, rgba("#3A2A34", 170), 0.1
                        )
                for k in range(4):
                    ligne(
                        mx - 1.6 + 0.3 * k,
                        -5 - 3 * k,
                        mx + 1.6 - 0.3 * k,
                        -5 - 3 * k,
                        rgba("#3A2A34", 120),
                        0.08,
                    )
                remplir(
                    ruban(
                        lisser(
                            [(mx + 0.3, -4.6), (mx + 3.6, -4.7), (mx + 7.0, -5.3)], 6
                        ),
                        (0.7, 0.85, 0.3),
                    ),
                    degrade(0, -5.6, 0, -3.8, "#FFF6E2", "#D9B49A"),
                )
                for k in range(4):
                    ligne(
                        mx + 1.4 + 1.4 * k,
                        -5.6,
                        mx + 1.4 + 1.4 * k,
                        -3.9,
                        rgba(bois, 170),
                        0.12,
                    )
            ligne(-3, -24.4, -14.6, -3.4, rgba("#3A2A34", 170), 0.1)
            ligne(-3, -24.4, 6.2, -17.6, rgba("#3A2A34", 170), 0.1)
            ligne(-9.4, -2.6, -15.4, -4.2, bois, 0.4)
            remplir(
                trace(
                    (-10.8, -3.2),
                    (-4, -1.8, 4, -2.2),
                    (9, -2.6, 11.4, -3.8),
                    (11.2, 0.4, 8.8, 1.0),
                    (-6.4, 1.0),
                    (-9.6, 0.2, -10.8, -3.2),
                ),
                degrade(
                    0,
                    -3,
                    0,
                    1,
                    mix(coque, "#FFFFFF", 0.25),
                    coque,
                    mix(coque, "#120A28", 0.4),
                ),
            )
            trait(
                trace(
                    (-10.8, -3.2),
                    (-4, -1.8, 4, -2.2),
                    (9, -2.6, 11.4, -3.8),
                    ferme=False,
                ),
                "#FFF3DC",
                0.42,
            )
            remplir(
                trace((0.6, -2.2), (0.8, -4.0), (4.4, -4.0), (4.6, -2.4)), "#F6E6CC"
            )
            for k in range(3):
                ovale(1.6 + k, -3.1, 0.3, 0.3, "#3E5E8E")
            ligne(11.0, -3.6, 12.2, -9.0, bois, 0.2)
            fanion = trace(
                (12.1, -8.8),
                (14, -9.6, 16.4, -8.2),
                (15.6, -7.2),
                (16.0, -5.8),
                (13.6, -6.8, 11.6, -6.2),
            )
            remplir(fanion, "#C8102E")
            with decoupe(fanion):
                ligne(11, -7.5, 17, -7.2, "#FFFFFF", 0.55)
                ligne(13.3, -10, 13.0, -5, "#FFFFFF", 0.55)

    # 1.5 -- Petite sirène -----------------------------------------------------

    def sirene(x, y, e):
        """La petite sirène du conte, vue de dos, sur son rocher."""
        alea = random.Random(1837)
        rocher(x + 1, y + 1.6, 9.6 * e, 5.4 * e, "#E2D6CE", "#A8989E", "#54506A", alea)
        rocher(
            x - 7.6 * e,
            y + 4.4 * e,
            4.4 * e,
            2.6 * e,
            "#D2C6C2",
            "#968A96",
            "#4A4862",
            alea,
        )
        ovale(x, y + 6.2 * e, 14 * e, 1.0 * e, rgba("#FFFFFF", 110))
        with repere(x, y - 2.2 * e, e):
            queue = lisser(
                [(-0.6, -0.4), (3.6, -1.6), (7.4, 0.4), (8.4, 4.0), (11.4, 5.4)], 9
            )
            larg = (2.5, 2.7, 2.0, 1.2, 0.5)
            for a in (-52, 24):
                plume(11.0, 5.3, a, 5.2, 1.5, "#3EC4B4", "#0F6E7E")
            remplir(
                ruban(queue, larg),
                degrade(0, -4, 8, 5, "#7EE2C4", "#2FA9A4", "#14687E"),
            )
            with decoupe(ruban(queue, larg)):
                for i in range(9):
                    for j in range(6):
                        ex, ey = -2 + i * 1.6 + 0.8 * (j % 2), -4 + j * 1.6
                        trait(
                            trace(
                                (ex - 0.8, ey),
                                (ex, ey + 1.3, ex + 0.8, ey),
                                ferme=False,
                            ),
                            rgba("#D9FFF0" if (i + j) % 2 else "#0B5A6E", 150),
                            0.18,
                        )
            for s, pts in (
                (1, [(1.9, -7.4), (4.6, -4.4), (4.0, -1.2)]),
                (-1, [(-1.9, -7.4), (-4.4, -4.6), (-3.4, -1.0)]),
            ):
                remplir(ruban(lisser(pts, 7), (0.85, 0.62, 0.45)), "#F2C4A0")
                ovale(pts[2][0] + 0.2 * s, pts[2][1] + 0.1, 0.75, 0.42, "#F2C4A0")
            remplir(
                trace(
                    (-2.3, -7.8),
                    (0, -9.0, 2.3, -7.8),
                    (1.7, -4, 2.2, -0.6),
                    (0, 0.6, -2.5, -0.6),
                    (-1.7, -4, -2.3, -7.8),
                ),
                degrade(-2.4, 0, 2.4, 0, "#FFDCC0", "#E2A884"),
            )
            ovale(0.2, -10.7, 1.95, 2.2, "#F2C4A0")
            cheveux = trace(
                (0.2, -13.6),
                (3.0, -13.6, 2.9, -10.4),
                (2.9, -7.4, 3.6, -4.8),
                (3.2, -2.2, 1.6, -0.4),
                (0.6, -1.6, 0.2, -0.2),
                (-0.8, -1.6, -1.8, -0.8),
                (-3.4, -3.8, -2.7, -7.4),
                (-2.6, -10, -2.2, -11.6),
                (-1.6, -13.6, 0.2, -13.6),
            )
            remplir(cheveux, degrade(-3, 0, 3.6, 0, "#F2A24E", "#C85A2E", "#7E2A2E"))
            with decoupe(cheveux):
                for k in range(9):
                    courbe(
                        0.2 + 0.1 * k,
                        -13.4,
                        -2.6 + 0.8 * k,
                        -8,
                        -2.4 + 0.7 * k,
                        0,
                        rgba("#FFD08A" if k % 2 else "#6E1E2A", 130),
                        0.2,
                    )
            for a in (-150, -90, -30):  # étoile de mer dans les cheveux
                plume(2.2, -12.0, a, 1.0, 0.34, "#FFF3DC")
            ovale(2.2, -12.0, 0.4, 0.4, "#FFD04A")

    # 1.6 -- Cygne et ses petits -----------------------------------------------

    def cygne(x, y, e):
        blanc, bleute, ombre = "#FFFFFF", "#DCE6F6", "#93A6CE"
        with repere(x, y, e):
            halo(1, 0.8, 17, 2.0, "#0C2E5E", 200)
            for k in range(5):
                ligne(
                    -8 + 0.6 * k,
                    1.4 + 0.9 * k,
                    9 - 1.2 * k,
                    1.4 + 0.9 * k,
                    rgba("#FFFFFF", 120 - 20 * k),
                    0.4,
                )
            for i in range(4):  # queue
                plume(
                    9.4,
                    -5.0,
                    -34 + 13 * i,
                    7.4,
                    1.6,
                    (bleute, blanc)[i % 2],
                    rgba(ombre, 120),
                )
            corps = trace(
                (-10.6, -4.6),
                (-11.4, -9.6, -5.4, -10.4),
                (3, -11.4, 10.6, -7.4),
                (12.4, -5.6, 11.6, -2.4),
                (8.4, 1.0, 0, 1.0),
                (-8.4, 1.0, -10.6, -4.6),
            )
            remplir(corps, degrade(0, -11, 0, 1, blanc, blanc, bleute, ombre))
            # Ailes arquées
            for rang, (n, l, w, c1, c2) in enumerate(
                (
                    (9, 13.5, 2.3, bleute, "#C8D6EE"),
                    (8, 10.0, 2.0, blanc, "#EAF0FA"),
                    (7, 6.6, 1.8, "#FFFFFF", "#F6F9FF"),
                )
            ):
                for i in range(n):
                    t = i / (n - 1)
                    px, py = (
                        -4.4 + t * (8.4 - rang),
                        -5.0 - 1.6 * math.sin(math.pi * t) - 0.8 * rang,
                    )
                    a = -74 + 62 * t - 5 * rang
                    plume(
                        px,
                        py,
                        a,
                        l * (0.86 + 0.2 * math.sin(math.pi * t)),
                        w,
                        (c1, c2)[i % 2],
                        rgba(ombre, 110),
                    )
            aile = trace(
                (-7.0, -4.4),
                (-8.4, -9.4, -4.4, -11.2),
                (-0.4, -11.0, 1.4, -7.6),
                (3.4, -4.4, 0.6, -2.4),
                (-4.4, -1.4, -7.0, -4.4),
            )
            remplir(aile, degrade(0, -11, 0, -2, blanc, "#F4F8FF", rgba(bleute, 0)))
            for i in range(12):
                t = i / 11
                plume(
                    -6.4 + 7.4 * t,
                    -4.4 - 4.4 * math.sin(math.pi * (0.2 + 0.7 * t)),
                    20 - 12 * t,
                    2.8,
                    1.0,
                    ("#FFFFFF", "#EEF3FC")[i % 2],
                    rgba(ombre, 70),
                )
            # Cou en S
            cou = lisser(
                [
                    (-6.4, -2.6),
                    (-11.4, -7.0),
                    (-12.2, -13.0),
                    (-8.6, -18.6),
                    (-8.4, -23.6),
                    (-11.8, -25.8),
                ],
                10,
            )
            larg = (4.0, 2.9, 1.8, 1.45, 1.4, 1.5)
            remplir(ruban(cou, larg), blanc)
            remplir(ruban(cou, larg, -1, -0.25), rgba(ombre, 80))
            remplir(ruban(cou, larg, -1, -0.6), rgba(ombre, 80))
            poitrail = trace(
                (-12.4, -8.6),
                (-12.6, -2.6, -8.0, -0.2),
                (-3.6, 1.6, 2.4, 0.8),
                (3.4, -4.6, -1.6, -7.0),
                (-6.6, -9.0, -9.0, -9.6),
            )
            remplir(
                poitrail,
                degrade(-12, -8, -2, 0, "#E4ECFA", blanc, "#F2F6FD", "#C4D0E8"),
            )
            for i in range(9):
                plume(
                    -9.4 + 1.1 * i,
                    -5.4 + 0.42 * i,
                    44 - 4 * i,
                    2.6,
                    0.95,
                    ("#FFFFFF", "#EEF3FC")[i % 2],
                    rgba(ombre, 60),
                )
            remplir(
                trace(
                    (-8.4, -24.4),
                    (-9.2, -27.6, -12.0, -27.6),
                    (-14.2, -27.2, -14.8, -25.2),
                    (-14.4, -23.6, -12.4, -23.4),
                    (-9.6, -23.0, -8.4, -24.4),
                ),
                degrade(0, -28, 0, -23, blanc, bleute),
            )
            # Bec orange, tubercule et lores noirs
            remplir(
                trace(
                    (-13.6, -26.4),
                    (-16.6, -25.4, -19.2, -22.8),
                    (-19.8, -21.8, -18.6, -21.6),
                    (-16.4, -22.2, -13.6, -23.8),
                ),
                degrade(0, -26, 0, -21, "#FFA24A", "#E8601E"),
            )
            remplir(
                trace(
                    (-13.4, -26.6),
                    (-15.2, -27.6, -15.8, -25.9),
                    (-15.0, -24.6, -13.7, -23.7),
                    (-12.8, -24.8, -11.7, -25.3),
                    (-12.6, -26.0, -13.4, -26.6),
                ),
                "#1C1A28",
            )
            ovale(-14.6, -26.7, 1.05, 0.9, "#1C1A28")
            ovale(-19.0, -22.2, 0.6, 0.45, "#1C1A28")
            courbe(-14.0, -23.9, -16.6, -23.0, -18.8, -21.9, "#8E3A1E", 0.18)
            ovale(-11.9, -25.4, 0.46, 0.46, "#1C1A28")
            ovale(-12.05, -25.55, 0.15, 0.15, "#FFFFFF")

    def cygneau(x, y, e, clair="#D2CCD6", ombre="#8E8698"):
        with repere(x, y, e):
            halo(0.2, 0.3, 5, 0.8, "#0C2E5E", 190)
            corps = trace(
                (-3.6, -1.4),
                (-3.8, -4.4, 0, -4.2),
                (3.4, -4.2, 5.4, -5.0),
                (5.4, -0.6, 2.0, 0.2),
                (-2.6, 0.6, -3.6, -1.4),
            )
            remplir(
                corps, degrade(0, -5, 0, 0.4, mix(clair, "#FFFFFF", 0.5), clair, ombre)
            )
            remplir(
                ruban(
                    lisser([(-2.0, -2.2), (-3.4, -4.4), (-3.2, -6.6)], 6),
                    (1.5, 1.0, 1.0),
                ),
                clair,
            )
            ovale(-3.4, -7.2, 1.5, 1.35, mix(clair, "#FFFFFF", 0.25))
            remplir(
                trace((-4.5, -7.8), (-6.6, -6.9), (-6.4, -6.4), (-4.4, -6.4)), "#2E2A3A"
            )
            ovale(-3.9, -7.5, 0.26, 0.26, "#14121C")
            pelage(
                [(-2.4, -2.6), (1, -2.4), (4, -3.6)],
                1.2,
                0.8,
                1,
                -0.1,
                ("#FFFFFF", ombre),
                0.13,
                int(x),
                60,
            )

    # 1.7 -- Vélo, marguerites et cœurs tressés --------------------------------

    def quai():
        remplir(
            trace(
                (-2, 77), (14, 75.6, 25, 77.4), (28.6, 79, 28.4, 82), (27, 95), (-2, 95)
            ),
            degrade(0, 76, 0, 95, "#EAD6C2", "#C0A59C", "#8E7884"),
        )
        alea = random.Random(12)
        with decoupe(
            trace(
                (-2, 77), (14, 75.6, 25, 77.4), (28.6, 79, 28.4, 82), (27, 95), (-2, 95)
            )
        ):
            y = 76.4
            while y < 95:  # pavés
                h = 1.0 + (y - 76) * 0.06
                x = -2 + alea.random()
                while x < 29:
                    l = h * alea.uniform(1.3, 1.9)
                    painter.setBrush(
                        rgba(
                            alea.choice(("#FFF3E2", "#A88E8E", "#D9C2B0", "#8E7884")),
                            105,
                        )
                    )
                    painter.drawRoundedRect(QRectF(x, y, l - 0.2, h - 0.18), 0.3, 0.3)
                    x += l
                y += h
        trait(
            trace((-2, 77), (14, 75.6, 25, 77.4), (28.6, 79, 28.4, 82), ferme=False),
            "#FFF3E2",
            0.5,
        )

    def marguerite(x, y, r, angle=0, aplati=1.0):
        corolle(x, y, r, 15, angle, "#FFFFFF", "#F4F0FF", 0.17, 0, aplati)
        ovale(
            x,
            y,
            r * 0.34,
            r * 0.32 * aplati,
            radial(x - 0.1 * r, y - 0.12 * r, r * 0.4, "#FFE46E", "#F2A41E"),
        )

    def velo(x, y, e):
        rouge, clair = "#C8102E", "#F2606A"
        with repere(x, y, e):
            halo(0, 0.3, 12, 1.0, "#3A2434", 170)
            for wx in (-6.4, 6.4):
                roue = QPainterPath()
                roue.addEllipse(QPointF(wx, -4.4), 4.3, 4.3)
                trait(roue, "#2A2436", 0.62)
                trait(roue, "#E9E2EE", 0.18)
                rais = QPainterPath()
                for k in range(14):
                    a = k * math.tau / 14
                    rais.moveTo(wx, -4.4)
                    rais.lineTo(wx + 4.1 * math.cos(a), -4.4 + 4.1 * math.sin(a))
                trait(rais, rgba("#FFFFFF", 190), 0.1)
                ovale(wx, -4.4, 0.5, 0.5, "#8E8AA0")
                courbe(wx - 4.6, -6.4, wx, -11.2, wx + 4.6, -6.4, rouge, 0.42)
            for a, b in (
                ((6.4, -4.4), (0.4, -4.0)),
                ((0.4, -4.0), (2.6, -11.4)),
                ((6.4, -4.4), (2.5, -10.6)),
            ):
                ligne(*a, *b, rouge, 0.56)
            for pts in (
                ((0.4, -4.0), (-3.6, -5.4, -4.4, -11.0)),
                ((1.6, -7.8), (-2.4, -7.8, -4.2, -10.0)),
            ):
                trait(trace(pts[0], pts[1], ferme=False), rouge, 0.6)
                trait(trace(pts[0], pts[1], ferme=False), clair, 0.18)
            ligne(-4.6, -12.8, -6.4, -4.4, rouge, 0.56)
            ligne(-4.6, -12.8, -4.8, -14.0, "#B9B4C8", 0.36)
            trait(
                trace(
                    (-3.4, -14.6),
                    (-5.4, -15.0, -5.4, -13.8),
                    (-4.4, -13.4, -2.4, -13.8),
                    ferme=False,
                ),
                "#B9B4C8",
                0.4,
            )
            ovale(-2.4, -13.8, 0.8, 0.36, "#7E4A2E")
            remplir(
                trace(
                    (0.8, -12.4),
                    (2.6, -13.2, 4.9, -12.5),
                    (4.6, -11.4),
                    (2.4, -11.2, 0.8, -12.4),
                ),
                "#7E4A2E",
            )
            ovale(0.4, -4.0, 1.15, 1.15, "#8E8AA0")
            ovale(0.4, -4.0, 0.6, 0.6, "#2A2436")
            ligne(0.4, -4.0, -0.5, -2.3, "#8E8AA0", 0.3)
            # Panier d'osier garni
            panier = trace((-9.8, -13.4), (-5.4, -13.4), (-6.0, -9.6), (-9.2, -9.6))
            for fx, fy, r in (
                (-10.0, -14.4, 1.5),
                (-7.6, -15.8, 1.7),
                (-5.2, -14.8, 1.5),
                (-8.8, -13.6, 1.3),
                (-6.4, -13.6, 1.3),
            ):
                feuille(fx, fy, -100 + 14 * (fx + 8), 2.6, 0.6, "#4E9A54", "#B4E08A")
                marguerite(fx, fy, r, fx * 20)
            remplir(panier, degrade(-9.8, 0, -5.4, 0, "#F2CE96", "#B9824E"))
            with decoupe(panier):
                for k in range(9):
                    ligne(
                        -10.4 + 0.7 * k,
                        -13.6,
                        -9.4 + 0.7 * k,
                        -9.4,
                        rgba("#7E4A2E", 120),
                        0.12,
                    )
                    ligne(
                        -9.2 + 0.7 * k,
                        -13.6,
                        -10.2 + 0.7 * k,
                        -9.4,
                        rgba("#7E4A2E", 120),
                        0.12,
                    )
            ligne(-9.9, -13.4, -5.3, -13.4, "#8E5A36", 0.4)

    def rivage():
        alea = random.Random(5)
        remplir(
            trace((62, 95), (70, 88.4, 80, 87.6), (92, 85.6, 102, 84), (102, 96)),
            degrade(0, 84, 0, 95, "#A8D274", "#4E9E5A", "#2A6E50"),
        )
        herbes(
            260, (66, 89, 101, 95), 3.4, ("#7EC45E", "#2E7E50", "#C9E88A"), alea, -0.2
        )
        for x, y, r in (
            (98.6, 79.4, 2.5),
            (91, 83.4, 2.4),
            (83, 85.6, 2.2),
            (75.4, 88.2, 2.0),
            (94.6, 88, 2.5),
            (86.8, 90.2, 2.1),
            (99.4, 85, 2.0),
            (79.6, 91.2, 1.8),
            (70, 92, 1.6),
        ):
            courbe(x, y, x + 0.8, (y + 95) / 2, x + 0.2, 95, "#3E8E50", 0.32)
            feuille(
                x + 0.4,
                (y + 96) / 2,
                -150 + 9 * (x % 7),
                2.4,
                0.6,
                "#4E9E54",
                "#B4E08A",
            )
            marguerite(x, y, r, x * 13, 0.88)
        for x, y in (
            (92.4, 92.2),
            (83.4, 92.4),
            (74.6, 93),
            (99, 91.8),
        ):  # trèfle rouge
            for k in range(12):
                a = k * 2.4
                ovale(
                    x + 0.16 * math.sqrt(k) * 1.6 * math.cos(a),
                    y - 0.4 + 0.15 * math.sqrt(k) * 1.6 * math.sin(a),
                    0.3,
                    0.42,
                    ("#D2468E", "#F28EB8")[k % 2],
                )

    def coeur_tresse(x, y, c, sens):
        """Julehjerte : deux languettes de papier entrecroisées."""
        rouge, blanc = ("#D21E34", "#FFFFFF") if sens > 0 else ("#FFFFFF", "#D21E34")
        with repere(x, y, c, 45):
            for (ex, ey), couleur in (((0, -0.5), rouge), ((-0.5, 0), blanc)):
                forme = QPainterPath()
                forme.addEllipse(QPointF(ex, ey), 0.5, 0.5)
                forme.addRect(QRectF(-0.5, -0.5, 1, 1))
                forme.setFillRule(Qt.FillRule.WindingFill)
                remplir(forme, couleur)
            n = 4
            for i in range(n):
                for j in range(n):
                    remplir(
                        rect(-0.5 + i / n, -0.5 + j / n, 1 / n, 1 / n),
                        rouge if (i + j) % 2 else blanc,
                    )

    def frise():
        remplir(rect(-1, 93.8, 102, 7.4), "#8E1428")
        for y, c, h in ((93.8, "#FFF3DC", 0.45), (99.7, "#FFF3DC", 0.4)):
            remplir(rect(-1, y, 102, h), c)
        for i in range(11):
            x = 4.6 + i * 9.1
            coeur_tresse(x, 96.9, 3.0, 1 if i % 2 else -1)
            for a in (0, 60, 120):  # flocon
                with repere(x + 4.55, 97, 1, a):
                    ligne(-1.5, 0, 1.5, 0, "#FFF3DC", 0.24)
                    for s in (-1, 1):
                        ligne(s * 0.9, 0, s * 1.35, 0.5, "#FFF3DC", 0.18)
                        ligne(s * 0.9, 0, s * 1.35, -0.5, "#FFF3DC", 0.18)

    # 1.8 -- Drapeau -----------------------------------------------------------

    def drapeau():
        l, h = 18.5, 14.0
        with cadre_drapeau(l, h):
            painter.fillRect(QRectF(0, 0, l, h), QColor("#C8102E"))
            painter.fillRect(QRectF(l * 12 / 37, 0, l * 4 / 37, h), QColor("#FFFFFF"))
            painter.fillRect(QRectF(0, h * 12 / 28, l, h * 4 / 28), QColor("#FFFFFF"))

    # 1.9 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        oresund()
        for x, h, a in (
            (57.4, 8.5, 20),
            (61.8, 11, 75),
            (66.4, 9.4, 48),
            (70.4, 7.4, 5),
            (74, 10, 100),
        ):
            eolienne(x, 49.2, h, a)
        kronborg(86, 49.4, 0.56)
        volee(((70, 32, 0.8), (74, 30, 0.6), (47, 28, 0.6), (78, 34, 0.5)), "#5E7EA8")
        nyhavn()
        voilier(68, 57, 0.72, "#FFFDF4", "#F2A48E", "#2E5E8E", "#1E5E8E")
        vieux_greement(12, 71.6, 0.92, "#2E6E5A")
        vieux_greement(43.6, 70.4, 0.84, "#A83232")
        sirene(80.6, 70.4, 1.02)
        quai()
        velo(13.6, 91.4, 1.04)
        rivage()
        cygne(50, 87.6, 0.98)
        cygneau(66.4, 82.4, 0.74, "#FFF3D2", "#D9B47E")
        cygneau(73.4, 80.6, 0.68, "#FFF3D2", "#D9B47E")
        cygneau(65.6, 89.6, 1.0)
        frise()
        assombrir_bords("#12285E", 80)
        drapeau()
    finally:
        painter.restore()
