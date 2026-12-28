################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.187 – Porto Rico                                                         #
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


def draw_puerto_rico_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    Fin d'après-midi au Vieux San Juan : la guérite du fort El Morro veille sur
    l'Atlantique et des cerfs-volants dansent au-dessus de l'esplanade. Une rue
    de façades colorées et de pavés bleus mène au port ; au premier plan, la
    petite rainette coquí et la flor de maga, fleur de l'île.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (58.0, 24.0)
    HORIZON = 43.0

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

    # 1.2 -- Ciel et mer -------------------------------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, HORIZON + 1),
            degrade(
                0, 0, 0, HORIZON, "#1650B4", "#3E9AE0", "#9CDCEC", "#FFF0BE", "#FFD08A"
            ),
        )
        halo(*SOLEIL, 50, 34, "#FFF8D2", 235)
        rayons(*SOLEIL, 28, 110, "#FFFFFF", 34)
        ovale(*SOLEIL, 4.8, 4.8, "#FFFFF0")
        alea = random.Random(1521)
        for x, y, l, h in (
            (38, 13, 9, 3.0),
            (92, 30, 11, 5.0),
            (40, 38.6, 10, 4.0),
            (76, 9, 10, 3.0),
        ):
            nuage(x, y, l, h, "#FFFFFF", "#FFEFCB", "#9CBCE0", alea, 30)

    def mer():
        alea = random.Random(12)
        remplir(
            rect(-1, HORIZON, 102, 40),
            degrade(0, HORIZON, 0, 66, "#9CE0E4", "#2FA4CC", "#1470AE", "#0F5492"),
        )
        vagues(HORIZON, 68, ("#FFFFFF", "#8EDCE4", "#0F5A9A"), alea, 210)
        reflets(SOLEIL[0], HORIZON + 0.4, 62, ("#FFFFF0", "#FFF4C0"), alea, 90, 8)
        voilier(47, 46.4, 0.7, "#FFFFFF", "#F2603E", "#1F4E8E", "#0F5A9A")

    # 1.3 -- Fort San Felipe del Morro -----------------------------------------

    def el_morro():
        alea = random.Random(1539)
        # Promontoire et remparts étagés sur la mer
        remplir(
            trace(
                (-2, 40),
                (12, 39, 26, 41.4),
                (34, 43, 38, 48),
                (40, 54, 34, 60),
                (-2, 66),
            ),
            degrade(0, 40, 0, 62, "#8EBE5A", "#5E9A4E", "#7E6A54"),
        )
        for contour, zone, l, h, g in (
            (
                trace((-2, 32), (17, 32), (19, 45), (-2, 46)),
                (-2, 32, 19, 46),
                2.0,
                0.9,
                1,
            ),
            (
                trace((-2, 37.4), (25, 38), (30, 51), (-2, 53)),
                (-2, 37, 30, 53),
                2.2,
                1.0,
                2,
            ),
            (
                trace((-2, 44.6), (31, 45.4), (39, 60.4), (-2, 64)),
                (-2, 44, 39, 64),
                2.5,
                1.15,
                3,
            ),
        ):
            moellons(
                contour,
                zone,
                l,
                h,
                ("#D9A86E", "#C08E5E", "#E9C48A", "#B07E56", "#CFA070"),
                "#7E5646",
                g,
            )
            with decoupe(contour):
                for _ in range(nombre(36)):
                    x, y = alea.uniform(zone[0], zone[2]), alea.uniform(
                        zone[1], zone[3]
                    )
                    halo(
                        x,
                        y,
                        alea.uniform(0.8, 2.6),
                        alea.uniform(1.4, 4),
                        alea.choice(("#4A3A3A", "#FFE4AE", "#6E7A4E")),
                        80,
                    )
                remplir(
                    rect(zone[0], zone[1], zone[2] - zone[0], zone[3] - zone[1]),
                    degrade(
                        zone[0], 0, zone[2], 0, rgba("#3E2A4A", 80), rgba("#FFD98A", 60)
                    ),
                )
        for x1, x2, y in (
            (-2, 17, 32),
            (-2, 25, 37.7),
            (-2, 31, 45),
        ):  # parapets, embrasures et canons
            remplir(
                rect(x1, y - 0.9, x2 - x1 + 0.4, 1.1),
                degrade(x1, 0, x2, 0, "#D2A06A", "#FFE9BC"),
            )
            for k in range(int((x2 - x1) / 3.4)):
                px = x2 - 1.8 - k * 3.4
                remplir(
                    trace(
                        (px - 0.6, y + 0.24),
                        (px - 0.4, y - 0.9),
                        (px + 0.4, y - 0.9),
                        (px + 0.6, y + 0.24),
                    ),
                    "#4A3240",
                )
        # Phare
        remplir(rect(4, 25.4, 3.6, 5.8), degrade(4, 0, 7.6, 0, "#8E9AA8", "#D9E0E4"))
        for k in range(4):
            ligne(4, 26.4 + k * 1.3, 7.6, 26.4 + k * 1.3, "#5E6A7E", 0.16)
        remplir(rect(3.4, 24.6, 4.8, 0.9), "#FFFFFF")
        remplir(rect(4.6, 22.4, 2.4, 2.3), degrade(4.6, 0, 7, 0, "#FFE9A0", "#FFFFFF"))
        ovale(5.8, 22.4, 1.5, 1.0, "#3E4A5E")
        # Drapeaux de l'île, des États-Unis et croix de Bourgogne sur leurs mâts
        for x, h in ((10, 11), (13.2, 11), (16.2, 11)):
            ligne(x, 31.4, x, 31.4 - h, "#FFFFFF", 0.24)
        for x, k in ((10, 0), (13.2, 1), (16.2, 2)):
            tissu = trace(
                (x, 20.6),
                (x + 0.8, 20.1, x + 1.4, 20.7),
                (x + 2.0, 21.1, x + 2.6, 20.7),
                (x + 2.6, 22.4),
                (x + 2.0, 22.8, x + 1.4, 22.4),
                (x + 0.8, 21.8, x, 22.3),
            )
            remplir(tissu, "#FFFFFF")
            with decoupe(tissu):
                if k < 2:
                    for j in range(3):
                        remplir(rect(x, 20.3 + j * 0.9, 3, 0.45), "#E0202A")
                    remplir(
                        (
                            trace((x, 20), (x + 1.2, 21.4), (x, 22.6))
                            if k == 0
                            else rect(x, 20, 1.2, 1.3)
                        ),
                        "#1F4EC8",
                    )
                else:
                    ligne(x, 20.4, x + 2.6, 22.6, "#D9202A", 0.34)
                    ligne(x, 22.5, x + 2.6, 20.6, "#D9202A", 0.34)
        # Ressac sur les rochers
        for x, y, rx, ry in (
            (38, 60, 3, 1.8),
            (34, 63, 4, 2.0),
            (41.4, 57, 1.6, 1.0),
            (28, 65, 4, 2),
        ):
            rocher(x, y, rx, ry, "#D9AE7E", "#8E6656", "#4A3444", alea)
        for k in range(34):
            t = k / 33
            halo(
                42 - 14 * t,
                58.6 + 8 * t + 0.7 * math.sin(k * 1.9),
                1.9,
                0.8,
                "#FFFFFF",
                215,
            )

    def guerite(x, base, e):
        """Garita : l'échauguette ronde, emblème de San Juan."""
        with repere(x, base, e):
            pierre = ("#D2A06A", "#BE8C5C", "#E9C690", "#A87A54", "#DDB47C")
            # Bastion porteur
            bastion = trace((-11, 40), (-9.4, 2), (10.6, 2), (14, 40))
            moellons(bastion, (-12, 2, 15, 40), 3.2, 1.5, pierre, "#7E5646", 8)
            remplir(
                bastion,
                degrade(
                    -11,
                    0,
                    13,
                    0,
                    rgba("#3A2446", 150),
                    rgba("#FFE0A0", 30),
                    rgba("#3A2446", 90),
                ),
            )
            remplir(
                trace((-10.2, 2.6), (-10.2, 0.6), (11.4, 0.6), (11.4, 2.6)),
                degrade(-10, 0, 11, 0, "#A87A54", "#FFE9BC", "#B98A5E"),
            )
            # Encorbellement mouluré
            for l, y in ((5.4, 0.6), (6.2, -0.9), (6.9, -2.3)):
                remplir(
                    trace(
                        (-l + 0.6, y),
                        (-l, y - 0.7, -l + 0.2, y - 1.5),
                        (l - 0.2, y - 1.5),
                        (l, y - 0.7, l - 0.6, y),
                    ),
                    degrade(-l, 0, l, 0, "#8E6248", "#F7D9A0", "#FFE9BC", "#A8784E"),
                )
            fut = trace((-6.0, -3.6), (-5.8, -15.4), (5.8, -15.4), (6.0, -3.6))
            moellons(fut, (-6, -15.4, 6, -3.6), 2.2, 1.2, pierre, "#8E6248", 4)
            remplir(
                fut,
                degrade(
                    -6,
                    0,
                    6,
                    0,
                    rgba("#3A2446", 170),
                    rgba("#FFE9BC", 20),
                    rgba("#FFE9BC", 120),
                    rgba("#3A2446", 120),
                ),
            )
            for px, l in ((-3.6, 0.5), (0.8, 0.8), (4.4, 0.42)):
                remplir(rect(px - l, -12.6, 2 * l, 5.8), "#FFE2A8")
                remplir(rect(px - l * 0.6, -12.2, 1.2 * l, 5.0), "#2E1E34")
            remplir(
                trace(
                    (-6.8, -15.2),
                    (-7.1, -16.2, -6.6, -17.0),
                    (6.6, -17.0),
                    (7.1, -16.2, 6.8, -15.2),
                ),
                degrade(-7, 0, 7, 0, "#8E6248", "#F7D9A0", "#FFE9BC", "#A8784E"),
            )
            dome = trace(
                (-6.2, -17.0),
                (-6.0, -22.6, -1.6, -25.0),
                (0, -25.6, 1.6, -25.0),
                (6.0, -22.6, 6.2, -17.0),
            )
            remplir(
                dome,
                radial(2.4, -21.6, 9.6, "#FFF0C8", "#E9BE84", "#B07E56", "#6E4644"),
            )
            with decoupe(dome):
                for k in range(-3, 4):
                    courbe(
                        k * 1.9, -17, k * 1.7, -23, 0, -25.4, rgba("#7E5646", 130), 0.16
                    )
                for px, py, r in (
                    (-3.4, -20, 1.6),
                    (0.6, -18.4, 1.3),
                    (-1.4, -22.8, 1.0),
                ):
                    halo(px, py, r, r * 0.8, "#4A3440", 110)
            remplir(
                trace((-0.8, -25.2), (-1.0, -26.2), (1.0, -26.2), (0.8, -25.2)),
                "#E9BE84",
            )
            ovale(
                0,
                -27.2,
                1.1,
                1.15,
                radial(0.3, -27.6, 1.6, "#FFF6DC", "#D9A86E", "#8E6248"),
            )

    def esplanade():
        alea = random.Random(19)
        pre = trace(
            (-2, 63), (14, 61, 30, 63.4), (40, 65.6, 52.4, 74.6), (52, 102), (-2, 102)
        )
        remplir(pre, degrade(0, 61, 0, 90, "#B4DC6A", "#6EB44E", "#2F7E46"))
        herbes(200, (-1, 63, 44, 84), 1.3, ("#D9F08E", "#7EC252", "#3E8A46"), alea)
        for x, y, e, c in (
            (30.4, 68.4, 0.72, "#E2443A"),
            (34.4, 69.6, 0.6, "#FFC83E"),
            (24.6, 69.6, 0.78, "#2F8AD9"),
            (39, 71.6, 0.86, "#FFFFFF"),
        ):
            passant(x, y, e, c, "#3E4A7E", "#A8684A")

    def cerf_volant(x, y, r, angle, c1, c2, px, py):
        courbe(
            x, y, (x + px) / 2 + 3, (y + py) / 2 + 3, px, py, rgba("#FFFFFF", 190), 0.1
        )
        with repere(x, y, r, angle):
            for a, b, c in (
                ((0, -1.3), (-0.9, 0), c1),
                ((0, -1.3), (0.9, 0), c2),
                ((0, 1.3), (-0.9, 0), c2),
                ((0, 1.3), (0.9, 0), c1),
            ):
                remplir(trace((0, 0), a, b), c)
            courbe(0, 1.3, 1.0, 2.4, -0.2, 3.4, c1, 0.14)
            courbe(-0.2, 3.4, -1.2, 4.4, 0.2, 5.6, c2, 0.14)
            for ty in (2.3, 3.5, 4.7):
                remplir(
                    trace(
                        (-0.4, ty - 0.24),
                        (0.4, ty + 0.24),
                        (0.4, ty - 0.24),
                        (-0.4, ty + 0.24),
                    ),
                    c1,
                )

    # 1.4 -- Rue du Vieux San Juan ---------------------------------------------

    FUITE = (57.0, 60.0)

    def facade(x1, x2, h, c, etages, graine):
        """Maison coloniale en perspective, balcons de bois et volets."""
        fx, fy = FUITE
        alea = random.Random(graine)

        def p(t, v):
            """Point de la façade : t le long de la rue, v en hauteur (0 = sol)."""
            x = x1 + (x2 - x1) * t
            k = (x - fx) / (100 - fx)
            return x, fy + k * (34 - v * h)

        def cadre(t1, t2, v1, v2):
            return trace(p(t1, v1), p(t2, v1), p(t2, v2), p(t1, v2))

        remplir(
            cadre(0, 1, 0, 1),
            degrade(x1, 0, x2, 0, mix(c, "#FFFFFF", 0.16), c, mix(c, "#3A1E4A", 0.12)),
        )
        remplir(cadre(0, 1, 0, 0.055), mix(c, "#4A2A4A", 0.45))
        blanc = "#FFFDF2"
        for v in (0.955, 0.985):
            ligne(*p(-0.02, v), *p(1.02, v), blanc, 0.5)
        for t in (0.015, 0.985):
            ligne(*p(t, 0.04), *p(t, 0.98), blanc, 0.42)
        n = 3
        for e in range(etages):
            v0 = 0.02 + e * 0.94 / etages
            hv = 0.94 / etages
            for i in range(n):
                t = (i + 0.5) / n
                d = 0.27 / n
                remplir(
                    cadre(t - d * 1.3, t + d * 1.3, v0 + 0.01, v0 + hv * 0.8), blanc
                )
                remplir(
                    trace(
                        p(t - d * 1.6, v0 + hv * 0.8),
                        p(t + d * 1.6, v0 + hv * 0.8),
                        p(t, v0 + hv * 0.9),
                    ),
                    blanc,
                )
                volet = ("#1F6E6E", "#7E3A2E", "#2F5EA8", "#3E7A44")[graine % 4]
                remplir(cadre(t - d, t + d, v0 + 0.01, v0 + hv * 0.76), volet)
                remplir(
                    cadre(t - d * 0.42, t + d * 0.42, v0 + 0.01, v0 + hv * 0.7),
                    "#2A1A30" if alea.random() < 0.6 else "#FFDC8E",
                )
                for q in range(7 if detail else 3):
                    v = v0 + hv * (0.08 + 0.095 * q)
                    ligne(
                        *p(t - d * 0.95, v),
                        *p(t - d * 0.5, v),
                        rgba("#FFFFFF", 90),
                        0.13
                    )
                    ligne(
                        *p(t + d * 0.5, v),
                        *p(t + d * 0.95, v),
                        rgba("#FFFFFF", 90),
                        0.13
                    )
            if e:  # balcon en saillie, balustres et fleurs
                a, b = 0.06, 0.94
                remplir(cadre(a, b, v0 - 0.03, v0 + 0.012), "#6E3E2E")
                ligne(*p(a, v0 + hv * 0.3), *p(b, v0 + hv * 0.3), "#FFF6E0", 0.5)
                for i in range(19 if detail else 9):
                    t = a + (b - a) * i / (18 if detail else 8)
                    ligne(*p(t, v0), *p(t, v0 + hv * 0.3), "#FFF6E0", 0.26)
                for i in range(nombre(16)):
                    x, y = p(alea.uniform(a, b), v0 + hv * alea.uniform(0.02, 0.3))
                    if i % 3 != 1:
                        ovale(x, y, 0.6, 0.6, "#3E8E46")
                        ovale(
                            x + 0.2,
                            y - 0.3,
                            0.5,
                            0.45,
                            alea.choice(("#E2307A", "#FF7AB4", "#FFD23E", "#E2303A")),
                        )

    def rue():
        fx, fy = FUITE
        # Chaussée d'adoquines bleutées, luisantes
        sol = trace(
            (fx - 1.2, fy - 0.4),
            (fx + 1.6, fy - 0.4),
            (102, 94.6),
            (102, 102),
            (44, 102),
            (46, 92),
        )
        remplir(sol, degrade(0, 60, 0, 101, "#B9CDE4", "#6E8EC4", "#4A62A4", "#36467E"))
        remplir(
            trace((fx - 2.0, fy - 0.8), (fx - 1.0, fy - 0.8), (46.4, 92), (42.6, 92)),
            degrade(43, 0, 56, 0, "#B98A5E", "#FFE9BC"),
        )
        alea = random.Random(33)
        with decoupe(sol):
            y, k = 61.0, 0
            while y < 102:
                pas = 0.34 + (y - 60) * 0.052
                l = pas * 1.9
                x = 40 + (k % 2) * l / 2
                while x < 102:
                    c = alea.choice(
                        (
                            "#7E9CD4",
                            "#5E7AB9",
                            "#93AEDC",
                            "#4E66A8",
                            "#6A7EB0",
                            "#A4B4D9",
                        )
                    )
                    remplir(rect(x, y, l * 0.9, pas * 0.8), c)
                    if alea.random() < 0.3:
                        ligne(
                            x + 0.1 * l,
                            y + pas * 0.18,
                            x + 0.7 * l,
                            y + pas * 0.18,
                            rgba("#FFFFFF", 160),
                            pas * 0.12,
                        )
                    x += l
                y += pas
                k += 1
            halo(66, 78, 9, 14, "#FFF0C0", 90)
        # Maisons, de la plus lointaine à la plus proche
        for x1, x2, h, c, n, g in (
            (58.4, 61.4, 60, "#F2A03E", 2, 1),
            (61.4, 65.4, 66, "#4FB4C4", 3, 2),
            (65.4, 71.4, 60, "#F27A8E", 2, 3),
            (71.4, 80.0, 66, "#FFCF4A", 3, 4),
            (80.0, 90.6, 60, "#5EC49A", 2, 5),
            (90.6, 104, 65, "#F2684A", 3, 6),
        ):
            facade(x1, x2, h, c, n, g)
        remplir(
            trace((fx + 1.4, fy + 1.0), (102, 95.6), (102, 98.0), (fx + 0.4, fy + 1.0)),
            "#D9C9BE",
        )
        ligne(fx + 0.6, fy + 1.0, 101, 97.6, "#8E8096", 0.3)
        for x, e in (
            (63.2, 0.6),
            (70, 1.05),
            (81, 1.7),
        ):  # lanternes et palmiers en pot
            y = fy + (x - fx) * 0.85
            ligne(x, y, x, y - 6.4 * e, "#1E1A2E", 0.34 * e)
            halo(x, y - 7.0 * e, 1.9 * e, 1.9 * e, "#FFE9A0", 190)
            remplir(
                trace(
                    (x - 0.5 * e, y - 6.4 * e),
                    (x - 0.7 * e, y - 7.7 * e),
                    (x + 0.7 * e, y - 7.7 * e),
                    (x + 0.5 * e, y - 6.4 * e),
                ),
                "#FFF0B0",
            )
            remplir(
                trace(
                    (x - 0.9 * e, y - 7.6 * e),
                    (x, y - 8.6 * e),
                    (x + 0.9 * e, y - 7.6 * e),
                ),
                "#1E1A2E",
            )
        for x, y, e, c in (
            (60.0, 65.6, 0.62, "#FFFFFF"),
            (63.0, 69.8, 0.86, "#E2307A"),
            (66.2, 72.0, 0.98, "#FFD23E"),
        ):
            passant(x, y, e, c, "#2F4A8E", "#8E5A40", "#FFF3D0", c == "#E2307A")

    # 1.5 -- Coquí, la rainette de l'île ---------------------------------------

    def coqui(x, y, e):
        with repere(x, y, e):
            halo(0, 0.6, 9, 1.4, "#0F2E2A", 200)
            brun, miel, clair = "#A8683A", "#D9984A", "#FFE0A0"
            for pts in ([(4.2, -3.4), (9.6, -7.4), (7.4, -1.4), (10.6, 0.2)],):
                remplir(ruban(lisser(pts, 8), (2.6, 2.3, 1.2, 0.6)), brun)
            corps = trace(
                (-3.4, -7.6),
                (1.6, -10.0, 6.4, -5.4),
                (8.4, -2.6, 6.4, -0.6),
                (2.6, 0.6, -2.0, 0.0),
                (-4.6, -2.4, -3.4, -7.6),
            )
            remplir(corps, degrade(-3, -9, 5, 0, "#F2BE72", miel, brun))
            with decoupe(corps):
                halo(-2, -1.4, 4, 2.4, "#FFF3CC", 200)
                for px, py, r in (
                    (1, -7, 0.8),
                    (3.4, -5.6, 0.9),
                    (5.2, -3.4, 0.7),
                    (2.0, -4.4, 0.6),
                    (4, -2, 0.6),
                    (-0.4, -5.6, 0.5),
                ):
                    ovale(px, py, r, r * 0.6, rgba("#6E3A24", 170))
                trait(
                    trace((-2, -8.2), (3, -8.4, 6.6, -3.6), ferme=False),
                    rgba("#FFEFC0", 190),
                    0.4,
                )
            cuisse = trace(
                (3.0, -4.4),
                (6.4, -6.0, 9.2, -3.0),
                (9.6, -0.6, 6.4, 0.1),
                (3.6, 0.2, 3.0, -4.4),
            )
            remplir(cuisse, degrade(3, -5, 9, 0, "#F2BE72", miel, brun))
            for k in range(3):
                courbe(
                    4.4 + k * 1.3,
                    -4.6 + k * 0.3,
                    5.0 + k * 1.3,
                    -2.8,
                    4.6 + k * 1.3,
                    -0.8,
                    rgba("#6E3A24", 130),
                    0.42,
                )
            sac = trace(
                (-7.4, -4.8), (-8.6, -0.8, -4.4, -0.2), (-1.0, -0.4, -1.6, -4.6)
            )
            remplir(sac, radial(-5.6, -3.4, 5, "#FFFFF0", "#FFF0BE", "#D9B47A"))
            tete = trace(
                (-8.6, -6.0),
                (-7.6, -9.6, -3.6, -10.0),
                (0.2, -10.0, 0.6, -7.0),
                (0.4, -4.8, -2.6, -4.2),
                (-6.6, -3.8, -8.6, -6.0),
            )
            remplir(tete, degrade(-7, -10, -1, -4, "#FFD08A", miel, brun))
            trait(
                trace((-8.5, -5.8), (-6.0, -4.2, -1.4, -5.0), ferme=False),
                "#6E3A24",
                0.26,
            )
            remplir(
                trace((-7.6, -7.8), (-3.6, -8.4, 0.4, -6.2), (-3.0, -6.8, -7.6, -7.0)),
                rgba("#6E3A24", 180),
            )
            for px, py, r in ((-4.7, -8.7, 1.65), (-7.6, -8.0, 1.0)):
                ovale(px, py, r, r, "#FFE0A0")
                ovale(
                    px, py, r * 0.84, r * 0.84, radial(px, py, r, "#FFC83E", "#D9862E")
                )
                ovale(px - 0.06, py, r * 0.5, r * 0.6, "#120C14")
                ovale(px - r * 0.24, py - r * 0.28, r * 0.2, r * 0.2, "#FFFFFF")
            for pts in (
                [(-3.2, -2.8), (-5.4, -1.6), (-6.2, 0.4)],
                [(-0.4, -2.4), (-1.6, -1.0), (-1.4, 0.7)],
            ):
                remplir(ruban(lisser(pts, 6), (1.5, 1.1, 0.7)), miel)
                hx, hy = pts[2]
                for a in (200, 165, 130, 95):
                    dx, dy = 1.5 * math.cos(math.radians(a)), 0.8 * math.sin(
                        math.radians(a)
                    )
                    ligne(hx, hy, hx + dx, hy + dy, miel, 0.36)
                    ovale(hx + dx, hy + dy, 0.42, 0.34, clair)
            for k in (0.0, 0.9, 1.8):
                ligne(9.8, 0.0, 11.6 - k * 0.6, 0.2 + k * 0.5, brun, 0.4)
                ovale(11.7 - k * 0.6, 0.2 + k * 0.5, 0.42, 0.34, clair)

    # 1.6 -- Flor de maga ------------------------------------------------------

    def maga(x, y, r, angle):
        halo(x, y + r * 0.3, r * 1.3, r * 1.2, "#123A34", 120)
        for k in range(5):
            with repere(x, y, r, angle + k * 72):
                petale = trace(
                    (0, 0),
                    (0.24, -0.7, 0.8, -0.72),
                    (1.1, -0.62, 1.06, -0.2),
                    (1.04, 0.2, 0.86, 0.44),
                    (0.5, 0.58, 0, 0),
                )
                remplir(petale, degrade(0, 0, 1, 0, "#7E0A2A", "#C81438", "#F23E58"))
                for q in (-0.44, -0.26, -0.06, 0.14, 0.3):
                    courbe(
                        0.14,
                        q * 0.16,
                        0.5,
                        q * 0.8,
                        0.92,
                        q * 1.1,
                        rgba("#5E0620", 110),
                        0.02,
                    )
                courbe(0.3, -0.5, 0.7, -0.68, 1.02, -0.4, rgba("#FFB4C0", 170), 0.03)
        courbe(
            x,
            y,
            x + r * 0.16,
            y - r * 0.34,
            x + r * 0.36,
            y - r * 0.6,
            "#FFF0C0",
            0.15 * r,
        )
        for k in range(13 if detail else 6):
            a = k * 2.4
            d = 0.05 + 0.011 * k
            ovale(
                x + r * (0.32 + d * math.cos(a)),
                y - r * (0.52 - d * math.sin(a)),
                r * 0.05,
                r * 0.05,
                "#FFD23E",
            )

    def premier_plan():
        for x, y, a, l, g, c in (
            (-3, 103, -66, 24, 6.4, "#17644A"),
            (4, 104, -36, 24, 6.4, "#1F8252"),
            (26, 105, -150, 17, 5.6, "#1F8252"),
            (47, 105, -128, 20, 6.0, "#17644A"),
            (52, 105, -96, 15, 5.4, "#2F9A56"),
            (38, 106, -70, 18, 5.6, "#2F9A56"),
            (20, 106, -92, 18, 5.4, "#17644A"),
        ):
            feuille(x, y, a, l, g, c, "#A9E48A")
        # Grande feuille où chante le coquí
        dessus = trace(
            (16, 97.4),
            (24, 90.6, 40, 91.6),
            (50, 92.4, 56.4, 96.6),
            (44, 101, 30, 100.6),
            (21, 100.4, 16, 97.4),
        )
        remplir(dessus, degrade(0, 91, 0, 101, "#A9E07A", "#4FB45A", "#1F7A4A"))
        courbe(16.6, 97.4, 36, 94.8, 56, 96.6, "#E9FFC0", 0.36)
        for k in range(9):
            px = 21 + k * 3.7
            courbe(
                px,
                96.4 - 0.05 * (k - 4) ** 2 + 0.2,
                px + 2,
                94,
                px + 4.6,
                92.6 + 0.1 * (k - 3) ** 2,
                rgba("#E9FFC0", 130),
                0.2,
            )
            courbe(
                px,
                96.4,
                px + 2,
                98.2,
                px + 4.4,
                99.8 - 0.1 * (k - 3) ** 2,
                rgba("#E9FFC0", 130),
                0.2,
            )

    # 1.7 -- Drapeau -----------------------------------------------------------

    def drapeau():
        l, h = 19.5, 13.0
        with cadre_drapeau(15.6, 10.4):
            painter.scale(10.4 / h, 10.4 / h)
            for k in range(5):
                painter.fillRect(
                    QRectF(0, k * h / 5, l, h / 5 + 0.05),
                    QColor("#FFFFFF" if k % 2 else "#E00000"),
                )
            remplir(trace((0, 0), (0.5774 * l, h / 2), (0, h)), "#0044FF")
            remplir(etoile(0.1925 * l, h / 2, h / 6), "#FFFFFF")

    def bandeau(x, y, l, h, couleur):
        painter.fillRect(QRectF(x, y, l, h), QColor(couleur))

    def aplat(couleur, *points):
        p = QPainterPath(QPointF(*points[0]))
        for point in points[1:]:
            p.lineTo(*point)
        p.closeSubpath()
        painter.fillPath(p, QColor(couleur))

    def astre(x, y, r, couleur, n=5, creux=0.382, angle=-90):
        """Étoile à n branches."""
        points = []
        for i in range(2 * n):
            a, d = math.radians(angle + i * 180 / n), r * (creux if i % 2 else 1)
            points.append((x + d * math.cos(a), y + d * math.sin(a)))
        aplat(couleur, *points)

    def etats_unis(l, h):
        """Bannière étoilée : treize bandes, cinquante étoiles."""
        for i in range(13):
            bandeau(0, i * h / 13, l, h / 13 + 0.05, "#FFFFFF" if i % 2 else "#BF0A30")
        cl, ch = 0.4 * l, 7 * h / 13
        bandeau(0, 0, cl, ch, "#00205B")
        for j in range(9):
            for i in range(6 - j % 2):
                x = cl * (1 + 2 * i + j % 2) / 12
                astre(x, ch * (j + 1) / 10, 0.031 * h, "#FFFFFF")

    def drapeau_national():
        """Drapeau de l'État dont dépend le territoire, à côté du sien."""
        l, h = 19.76, 10.4
        with cadre_drapeau(l, h, 21.2):
            etats_unis(l, h)

    # 1.8 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        mer()
        volee(((66, 33, 0.7), (69.4, 31.4, 0.55), (62.6, 31.8, 0.5)), "#FFFFFF")
        el_morro()
        esplanade()
        cerf_volant(33, 23, 2.4, 24, "#E2303A", "#FFD23E", 30.6, 67)
        cerf_volant(44, 17.6, 2.0, -16, "#2FB4D9", "#FFFFFF", 34.6, 68.4)
        cerf_volant(26, 31, 1.6, 10, "#F27A2E", "#8E4AC8", 24.8, 68)
        rue()
        guerite(13, 77, 1.02)
        premier_plan()
        coqui(38, 95.6, 1.0)
        maga(9.4, 90.4, 6.6, 14)
        maga(21.4, 95.6, 4.8, -20)
        assombrir_bords("#14204E", 95)
        drapeau()
        drapeau_national()
    finally:
        painter.restore()
