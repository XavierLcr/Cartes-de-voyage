################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.019 – Azerbaïdjan                                                        #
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


def draw_azerbaijan_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    Heure bleue au pays du feu : un cheval du Karabagh galope devant le Yanar Dag, la
    colline que le gaz fait brûler sans fin. Au bord de la Caspienne, les Flame
    Towers et la tour de la Vierge ; au premier plan, volcans de boue et gravures de
    Gobustan, grenades, orchidée khari bulbul, et une frise de tapis à motif buta.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (40.0, 44.0)

    # 1.1 -- Outils ------------------------------------------------------------

    def nombre(n):
        """Nombre d'éléments de texture, adapté à la taille."""
        return max(4, int(n * densite))

    def rgba(couleur, alpha=255):
        q = QColor(couleur)
        q.setAlpha(max(0, min(255, int(alpha))))
        return q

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

    def oeil(x, y, r, iris, cerne="#14101A"):
        ovale(x, y, r * 1.25, r * 1.2, cerne)
        ovale(x, y, r, r, iris)
        ovale(x, y, r * 0.55, r * 0.58, "#0B0810")
        ovale(x - r * 0.35, y - r * 0.38, r * 0.27, r * 0.27, "#FFFFFF")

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

    # 1.2 -- Ciel --------------------------------------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 60),
            degrade(0, 0, 0, 50, "#0A1246", "#26207E", "#6E3296", "#E25A7E", "#FFB05E"),
        )
        halo(40, 50, 60, 24, "#FFC46E", 190)
        alea = random.Random(1918)
        etoiles(110, 34, alea)
        croissant(37.4, 10.6, 4.2, 1.9, -0.9, 3.7, "#FFF6DA")
        halo(37.0, 11, 9, 9, "#FFF2C2", 90)
        for x, y, l, h in (
            (14, 30, 13, 1.7),
            (48, 25, 9, 1.2),
            (94, 36, 10, 1.6),
            (30, 37, 8, 1.0),
        ):
            nuage(x, y, l, h, "#FFB07E", "#E2607E", "#5E2E82", alea, 26)

    # 1.3 -- Bakou -------------------------------------------------------------

    def flame_tower(x, base, l, h, s):
        """Tour en forme de flamme, façade de lumière."""
        tour = trace(
            (x - l, base),
            (
                x - 1.42 * l,
                base - 0.44 * h,
                x - 0.5 * l * s - 0.4 * l,
                base - 0.8 * h,
                x + 0.42 * l * s,
                base - h,
            ),
            (
                x + 0.62 * l * s + 0.6 * l,
                base - 0.76 * h,
                x + 1.36 * l,
                base - 0.4 * h,
                x + l,
                base,
            ),
        )
        halo(x, base - 0.5 * h, 2.4 * l, 0.64 * h, "#FF8A3E", 130)
        remplir(
            tour,
            degrade(
                0,
                base,
                0,
                base - h,
                "#FFF6A2",
                "#FFC82E",
                "#FF7E1E",
                "#F2303E",
                "#A81E6E",
            ),
        )
        with decoupe(tour):
            alea = random.Random(int(x))
            for _ in range(9):  # flammes animées
                px, hh = x + alea.uniform(-l, l), h * alea.uniform(0.3, 0.75)
                remplir(
                    trace(
                        (px - 0.3 * l, base),
                        (px - 0.5 * l, base - 0.5 * hh, px + 0.1 * l, base - hh),
                        (px + 0.5 * l, base - 0.4 * hh, px + 0.3 * l, base),
                    ),
                    rgba(alea.choice(("#FFFBD2", "#FFE24E", "#FF5E2E")), 110),
                )
            for k in range(int(h / 0.85)):
                ligne(
                    x - 1.5 * l,
                    base - 0.85 * k,
                    x + 1.5 * l,
                    base - 0.85 * k,
                    rgba("#5E0E3E", 120),
                    0.16,
                )
            for k in range(-4, 5):
                ligne(
                    x + 0.32 * l * k,
                    base,
                    x + 0.32 * l * k * 0.6 + 0.2 * l * s,
                    base - h,
                    rgba("#5E0E3E", 90),
                    0.12,
                )
            courbe(
                x - 0.92 * l,
                base,
                x - 1.2 * l,
                base - 0.5 * h,
                x + 0.3 * l * s,
                base - 0.98 * h,
                rgba("#FFFFFF", 170),
                0.42,
            )

    def bakou():
        alea = random.Random(28)
        colline = trace(
            (46, 54), (56, 46.6, 66, 45.0), (80, 42.6, 102, 44.2), (102, 56), (46, 56)
        )
        remplir(colline, degrade(0, 43, 0, 55, "#3A2466", "#22184E"))
        flame_tower(82.4, 45.0, 4.5, 30.5, -1)
        flame_tower(70.6, 45.6, 4.2, 34.0, 1)
        flame_tower(93.6, 45.4, 4.2, 26.0, 1)
        for _ in range(nombre(60)):  # immeubles éclairés
            x = alea.uniform(53, 101)
            h = alea.uniform(1.4, 4.2)
            y = 50.4 - 0.05 * (x - 50) + alea.uniform(-1.6, 2.4)
            remplir(
                rect(x, y - h, alea.uniform(1.4, 2.6), h + 4),
                alea.choice(("#4E3278", "#5E3A7E", "#3A2866", "#7E4A7E")),
            )
            for j in range(int(h / 0.7)):
                for i in range(2):
                    if alea.random() < 0.7:
                        remplir(
                            rect(x + 0.3 + 0.6 * i, y - h + 0.3 + 0.7 * j, 0.3, 0.36),
                            alea.choice(("#FFE28A", "#FFC24E", "#FFF6D2")),
                        )

    def tour_vierge(x, base):
        """Tour de la Vierge et remparts de la vieille ville."""
        alea = random.Random(12)
        clair, moyen, sombre = "#FFDC9E", "#D9945E", "#6E3A5E"
        rempart = trace(
            (x - 17, base + 3),
            (x - 17, base - 4.2),
            (x + 17, base - 4.8),
            (x + 17, base + 3),
        )
        moellons(
            rempart,
            (x - 17, base - 5, x + 17, base + 3),
            1.5,
            0.9,
            ("#E2A872", "#C88A62", "#A86E5E"),
            "#6E3E56",
            4,
        )
        for k in range(18):
            remplir(
                trace(
                    (x - 16.8 + 1.9 * k, base - 4.0),
                    (x - 16.8 + 1.9 * k, base - 5.6),
                    (x - 16.2 + 1.9 * k, base - 6.1),
                    (x - 15.6 + 1.9 * k, base - 5.6),
                    (x - 15.6 + 1.9 * k, base - 4.0),
                ),
                "#C88A62",
            )
        contrefort = trace(
            (x + 3, base + 3),
            (x + 3, base - 19.6),
            (x + 6.4, base - 19.6),
            (x + 7.2, base + 3),
        )
        moellons(
            contrefort,
            (x + 3, base - 20, x + 8, base + 3),
            1.3,
            0.7,
            ("#B87A5E", "#9E645A", "#8E5458"),
            sombre,
            6,
        )
        tour = trace(
            (x - 5.4, base + 3),
            (x - 4.9, base - 20.4),
            (x + 4.2, base - 20.4),
            (x + 4.6, base + 3),
        )
        remplir(tour, degrade(x - 5, 0, x + 5, 0, clair, moyen, sombre))
        with decoupe(tour):
            for k in range(26):  # assises alternées, en relief
                y = base - 20 + 0.86 * k
                courbe(
                    x - 5.4,
                    y,
                    x,
                    y + 0.7,
                    x + 5,
                    y,
                    rgba("#6E3A4E" if k % 2 else "#FFEFC2", 130),
                    0.3,
                )
            for _ in range(nombre(60)):
                px, py = x + alea.uniform(-5, 4.6), base - alea.uniform(-2, 20)
                remplir(
                    rect(px, py, 0.7, 0.4),
                    rgba(alea.choice(("#FFEFC2", "#8E4E56")), 120),
                )
            for px, py in (
                (-2.0, -16),
                (1.4, -13),
                (-2.6, -9.4),
                (1.0, -6.4),
                (-1.6, -3),
            ):
                remplir(
                    trace(
                        (x + px - 0.4, base + py + 1.5),
                        (x + px - 0.4, base + py),
                        (x + px, base + py - 0.6, x + px + 0.4, base + py),
                        (x + px + 0.4, base + py + 1.5),
                    ),
                    "#FFD26E",
                )
        remplir(
            rect(x - 5.2, base - 21.2, 9.8, 1.0),
            degrade(x - 5, 0, x + 5, 0, "#FFF0C8", moyen, sombre),
        )

    def caspienne():
        alea = random.Random(371)
        remplir(
            rect(-1, 49.8, 102, 24),
            degrade(0, 49.8, 0, 64, "#FFA86E", "#A8488A", "#3A2A82", "#1E1E62"),
        )
        vagues(50.4, 66, ("#FFD29A", "#E2708E", "#1A1650"), alea, 130, -1, 101)
        reflets(40, 50.4, 60, ("#FFF0C2", "#FFC27E"), alea, 80, 2.2)
        for x in (70.6, 82.4, 93.6):
            reflets(x, 53, 60, ("#FFC24E", "#FF7E3E"), alea, 24, 0.7)
        for x in (12.0, 20.6):  # derricks en mer
            for s in (-1, 1):
                ligne(x + 1.7 * s, 51.0, x + 0.4 * s, 43.0, "#2A1A4E", 0.32)
            for k in range(4):
                t = 1.7 - 0.34 * k
                ligne(x - t, 51 - 2.0 * k, x + t - 0.3, 49 - 2.0 * k, "#2A1A4E", 0.2)
                ligne(x + t, 51 - 2.0 * k, x - t + 0.3, 49 - 2.0 * k, "#2A1A4E", 0.2)
            remplir(rect(x - 2.6, 50.6, 5.2, 0.7), "#2A1A4E")
            halo(x, 42.4, 1.7, 1.7, "#FF6E4E", 220)
            ovale(x, 42.6, 0.36, 0.36, "#FFE2C2")

    # 1.4 -- Yanar Dag ---------------------------------------------------------

    def langues(x1, x2, base, h, n, couleurs, graine, opaque=235):
        """Rideau de flammes ; base(x) donne le pied du feu."""
        alea = random.Random(graine)
        for c, k, l in couleurs:
            for i in range(n):
                x = x1 + (x2 - x1) * (i + alea.uniform(0.1, 0.9)) / n
                y, hh = base(x), h * k * alea.uniform(0.5, 1.25)
                w, d = l * alea.uniform(0.7, 1.25), alea.uniform(-0.3, 0.55) * hh
                remplir(
                    trace(
                        (x - w, y + 0.5),
                        (
                            x - 1.5 * w,
                            y - 0.36 * hh,
                            x + 0.1 * d,
                            y - 0.56 * hh,
                            x + d,
                            y - hh,
                        ),
                        (
                            x + 0.55 * d + 0.9 * w,
                            y - 0.6 * hh,
                            x + 1.7 * w,
                            y - 0.3 * hh,
                            x + w,
                            y + 0.5,
                        ),
                        (x, y + 1.2, x - w, y + 0.5),
                    ),
                    rgba(c, opaque),
                )

    def yanar_dag():
        alea = random.Random(65)
        mont = trace(
            (22, 82),
            (28, 66),
            (36, 60.4, 47, 59.0),
            (62, 55.2, 78, 55.6),
            (92, 55.2, 102, 57.4),
            (102, 82),
        )
        remplir(mont, degrade(0, 55, 0, 78, "#3E1E4E", "#8E3236", "#E2662E", "#FFB04E"))
        with decoupe(mont):
            for _ in range(nombre(150)):
                x, y = alea.uniform(24, 101), alea.uniform(56, 74)
                c = alea.choice(("#2A1238", "#FFA04E", "#6E2436"))
                courbe(
                    x,
                    y,
                    x + 0.6,
                    y + 1.3,
                    x + alea.uniform(-0.6, 1.2),
                    y + 2.6,
                    rgba(c, 150),
                    0.4,
                )
            halo(68, 74, 46, 13, "#FFC24E", 235)
        trait(
            trace(
                (28, 66),
                (36, 60.4, 47, 59.0),
                (62, 55.2, 78, 55.6),
                (92, 55.2, 102, 57.4),
                ferme=False,
            ),
            rgba("#FFA86E", 130),
            0.4,
        )

        def pied(x):
            return 75.4 + 1.1 * math.sin(x / 7)

        langues(
            43,
            102,
            pied,
            13.0,
            21,
            (
                ("#E2301E", 1.0, 2.5),
                ("#FF6E1E", 0.86, 2.0),
                ("#FFAE2E", 0.66, 1.6),
                ("#FFE25E", 0.45, 1.2),
                ("#FFFBD9", 0.24, 0.8),
            ),
            8,
        )
        for _ in range(nombre(70)):  # étincelles
            x, y = alea.uniform(42, 101), 75 - abs(alea.gauss(0, 13))
            ovale(x, y, 0.2, 0.26, alea.choice(("#FFE27E", "#FFA83E", "#FFF6CE")))

    # 1.5 -- Steppe, volcans de boue et gravures -------------------------------

    def steppe():
        alea = random.Random(44)
        sol = trace(
            (-2, 97),
            (-2, 61.6),
            (10, 59.4, 22, 63.0),
            (30, 67.6, 38, 74.6),
            (66, 77.6, 102, 74.4),
            (102, 97),
        )
        remplir(sol, degrade(0, 60, 0, 95, "#9E5A72", "#C8704E", "#8E3E46", "#4E2046"))
        halo(68, 78, 48, 9, "#FFC85E", 215)
        with decoupe(sol):
            for _ in range(nombre(220)):
                p = alea.random()
                x, y = alea.uniform(-1, 101), 64 + 31 * p
                c = alea.choice(("#FFB86E", "#4E1E3E", "#E27E4E"))
                courbe(
                    x,
                    y,
                    x + 0.8 + p,
                    y - 0.3,
                    x + 1.4 + 2 * p,
                    y + 0.1,
                    rgba(c, 130),
                    0.18 + 0.2 * p,
                )

    def volcan_boue(x, y, l, h, graine):
        alea = random.Random(graine)
        cone = trace(
            (x - l, y),
            (x - 0.5 * l, y - 0.36 * h, x - 0.24 * l, y - h),
            (x, y - 1.06 * h, x + 0.24 * l, y - h),
            (x + 0.5 * l, y - 0.36 * h, x + l, y),
            (x, y + 0.12 * h, x - l, y),
        )
        remplir(cone, degrade(x - l, 0, x + l, 0, "#6E5A7E", "#A88E9E", "#F2BE9A"))
        with decoupe(cone):
            for _ in range(nombre(2.6 * l)):
                px = x + alea.uniform(-0.8, 0.8) * l
                courbe(
                    x + 0.24 * (px - x),
                    y - 0.95 * h,
                    x + 0.5 * (px - x),
                    y - 0.36 * h,
                    px,
                    y,
                    rgba(alea.choice(("#FFE2C8", "#4E3A62", "#C8A8A8")), 170),
                    0.36,
                )
        ovale(x, y - h, 0.25 * l, 0.075 * l, "#4E3E62")
        ovale(x, y - 0.995 * h, 0.2 * l, 0.055 * l, "#8E7E9A")
        for px, r in ((-0.05, 0.075), (0.09, 0.05)):
            ovale(
                x + px * l,
                y - 1.02 * h - 0.3 * r * l,
                r * l,
                0.9 * r * l,
                degrade(x - 1, 0, x + 1, 0, "#C8B8CA", "#F2D8CE"),
            )
            ovale(
                x + px * l - 0.3 * r * l,
                y - 1.02 * h - 0.7 * r * l,
                0.25 * r * l,
                0.2 * r * l,
                "#FFFFFF",
            )
        remplir(
            trace(
                (x + 0.1 * l, y - 0.98 * h),
                (x + 0.3 * l, y - 0.6 * h, x + 0.36 * l, y - 0.2 * h),
                (x + 0.44 * l, y - 0.14 * h, x + 0.46 * l, y - 0.26 * h),
                (x + 0.36 * l, y - 0.7 * h, x + 0.2 * l, y - 0.98 * h),
            ),
            "#7E6E8E",
        )

    def gravures():
        """Dalle de Gobustan : ronde du yalli, barque au soleil et bouquetin."""
        alea = random.Random(6000)
        dalle = trace(
            (-2, 97),
            (-2, 77.0),
            (3.6, 75.0),
            (11.0, 76.2),
            (17.4, 74.8),
            (22.6, 78.6),
            (24.4, 85.0),
            (28.4, 90.4),
            (29.6, 97),
        )
        remplir(dalle, degrade(0, 75, 28, 95, "#B87A72", "#8E5264", "#4E2A4E"))
        with decoupe(dalle):
            remplir(
                trace(
                    (-2, 77),
                    (3.6, 75),
                    (11, 76.2),
                    (17.4, 74.8),
                    (22.6, 78.6),
                    (16, 78.4),
                    (8, 79.0),
                    (-2, 79.4),
                ),
                "#E2A88A",
            )
            for _ in range(nombre(60)):
                ovale(
                    alea.uniform(-1, 28),
                    alea.uniform(79, 95),
                    alea.uniform(0.1, 0.4),
                    alea.uniform(0.08, 0.2),
                    rgba(alea.choice(("#E2A88A", "#3E1E3E")), 150),
                )
            trait(
                trace(*zigzag(22.6, 78.6, 18.0, 95, 9, 0.8, alea), ferme=False),
                rgba("#3E1E3E", 180),
                0.3,
            )
        trait_c = "#FFE2B8"
        for k in range(5):  # danseurs du yalli
            x, y = 2.6 + 3.1 * k, 87.0 - 0.1 * k
            ovale(x, y - 5.3, 0.62, 0.62, trait_c)
            ligne(x, y - 4.6, x, y - 2.0, trait_c, 0.66)
            ligne(x, y - 2.0, x - 0.9, y, trait_c, 0.46)
            ligne(x, y - 2.0, x + 0.9, y - 0.1, trait_c, 0.46)
            ligne(x, y - 4.2, x + 1.55, y - 3.3, trait_c, 0.4)
            ligne(x, y - 4.2, x - 1.55, y - 3.3, trait_c, 0.4)
        courbe(2.4, 90.4, 8, 93.6, 14.0, 90.0, trait_c, 0.6)  # barque
        for k in range(6):
            ligne(4.4 + 1.5 * k, 91.2, 4.4 + 1.5 * k, 89.4, trait_c, 0.32)
        ovale(14.8, 88.6, 0.72, 0.72, trait_c)
        for k in range(8):
            t = math.tau * k / 8
            ligne(
                14.8 + 1.1 * math.cos(t),
                88.6 + 1.1 * math.sin(t),
                14.8 + 1.7 * math.cos(t),
                88.6 + 1.7 * math.sin(t),
                trait_c,
                0.24,
            )

    # 1.6 -- Cheval du Karabagh ------------------------------------------------

    def cheval(x, y, e, sens):
        """Cheval doré au galop, tapis de selle brodé."""
        clair, or_, cuivre, sombre, crin = (
            "#FFE29A",
            "#F2A23E",
            "#B8542E",
            "#5E2232",
            "#2E1226",
        )
        with repere(x, y, e, 0, sens):
            halo(0, 0.8, 26, 1.7, "#2E0E2E", 210)

            def patte(points, largeurs, fond, sabot):
                remplir(ruban(lisser(points, 8), largeurs), fond)
                (sx, sy), a = points[-1], sabot
                with repere(sx, sy, 1, a):
                    remplir(
                        trace((-1.0, -0.6), (1.0, -0.6), (1.6, 1.6), (-1.3, 1.6)),
                        "#1E0E1E",
                    )

            # Queue au vent
            for k in range(16):
                t = k / 15
                axe = lisser(
                    [
                        (-16.6, -25.6 + 0.8 * t),
                        (-22, -30.0 + 5 * t),
                        (-28 - 1.2 * (k % 3), -28.6 + 9 * t),
                        (-34 + 5 * t, -25.0 + 14 * t),
                    ],
                    7,
                )
                remplir(
                    ruban(axe, (0.8, 1.25, 0.9, 0.08)),
                    (crin, "#5E2A32", "#4E1E2E", "#8E4A36")[k % 4],
                )
            # Membres du côté opposé
            patte(
                [(8, -21), (15.4, -16.4), (18.4, -13.4), (14.0, -9.6), (11.2, -9.0)],
                (3.6, 2.4, 1.4, 1.1, 0.95),
                degrade(8, -20, 14, -9, cuivre, sombre),
                72,
            )
            patte(
                [(-10, -22), (-5.4, -14.6), (-8.0, -9.4), (-5.6, -4.6), (-3.6, -2.0)],
                (4.6, 3.0, 1.5, 1.1, 0.95),
                degrade(-8, -20, -5, -2, cuivre, sombre),
                -34,
            )
            avant = [
                (9.6, -23),
                (15.6, -20.2),
                (21.6, -19.2),
                (25.6, -13.8),
                (28.0, -11.0),
            ], (4.4, 2.9, 1.55, 1.15, 0.95)
            arriere = [
                (-11.6, -23),
                (-12.4, -16.6),
                (-18.8, -11.6),
                (-22.4, -5.6),
                (-24.6, -2.8),
            ], (5.4, 4.6, 1.75, 1.15, 0.95)
            patte(*avant, or_, -42)
            patte(*arriere, or_, 44)
            corps = trace(
                (-17.2, -20.4),
                (-18.0, -28.4, -9.8, -28.2),
                (-3.4, -27.2, 1.8, -27.4),
                (7.8, -28.6, 11.0, -34.0),
                (13.6, -39.6, 18.8, -42.0),
                (22.6, -37.6),
                (18.6, -34.0, 17.0, -28.4),
                (17.2, -21.6, 12.4, -18.0),
                (6.0, -14.8, -1.0, -15.6),
                (-6.0, -16.2, -9.0, -17.8),
                (-13.0, -15.2, -17.2, -20.4),
            )
            remplir(corps, degrade(0, -34, 0, -15, clair, or_, or_, cuivre))
            with decoupe(corps):
                halo(-10, -26, 8, 3.6, "#FFFBE2", 200)
                halo(14, -33, 3.4, 5.4, "#FFFBE2", 150)
                halo(3, -16, 12, 3.4, "#8E3232", 170)
                courbe(8.6, -27.6, 6.0, -22, 9.6, -17.4, rgba(sombre, 120), 0.7)
                courbe(13.4, -28.0, 16, -24, 13.4, -20.4, rgba(clair, 200), 0.8)
                courbe(-9.6, -26, -5.8, -21, -8.6, -17.4, rgba(sombre, 110), 0.7)
            # Membres du premier plan
            patte(
                *avant, degrade(9, -22, 27, -10, rgba(or_, 0), or_, cuivre, sombre), -42
            )
            ovale(21.4, -19.0, 1.6, 1.5, "#D27A36")
            patte(
                *arriere,
                degrade(-11, -23, -24, -2, rgba(or_, 0), or_, cuivre, sombre),
                44
            )
            ovale(-18.8, -11.4, 1.7, 1.5, "#B85E30")
            # Tapis de selle
            tapis = trace(
                (-6.6, -28.4),
                (-1.0, -28.2, 4.6, -28.2),
                (5.8, -22.4, 4.6, -17.6),
                (-1.0, -16.6, -6.4, -17.8),
                (-7.2, -22.6, -6.6, -28.4),
            )
            remplir(tapis, "#B81E36")
            trait(tapis, "#FFD27E", 0.44)
            with decoupe(tapis):
                for y1, c in ((-19.0, "#1E3A7E"), (-26.8, "#1E3A7E")):
                    ligne(-8, y1, 6, y1, c, 1.5)
                    for k in range(9):
                        ovale(-6.4 + 1.5 * k, y1, 0.42, 0.42, "#FFE29A")
                remplir(
                    trace((-1, -26.0), (3.0, -22.9), (-1, -19.9), (-5.0, -22.9)),
                    "#FFE8B8",
                )
                remplir(
                    trace((-1, -25.0), (1.7, -22.9), (-1, -20.9), (-3.7, -22.9)),
                    "#1E6E72",
                )
                remplir(etoile(-1, -22.9, 1.35, 0.6, 8), "#FFD24E")
            for k in range(12):
                ligne(
                    -6.0 + 0.94 * k,
                    -17.7 + 0.03 * k * (11 - k),
                    -6.2 + 0.94 * k,
                    -16.2 + 0.03 * k * (11 - k),
                    "#FFD27E",
                    0.34,
                )
            # Tête
            with repere(19.4, -39.6, 1.05, 34):
                remplir(
                    trace(
                        (-1.6, -2.2), (-2.4, -5.0, -0.4, -6.2), (1.4, -4.6, 1.0, -2.2)
                    ),
                    degrade(0, -6, 0, -2, sombre, or_),
                )
                tete = trace(
                    (-2.4, -1.6),
                    (0.0, -3.4, 3.2, -2.7),
                    (6.8, -1.3, 10.2, -1.9),
                    (12.8, -1.7, 12.7, 0.6),
                    (12.2, 2.5, 9.9, 2.1),
                    (6.9, 1.9, 5.2, 3.5),
                    (2.4, 5.4, -0.4, 4.0),
                    (-3.2, 2.4, -2.4, -1.6),
                )
                remplir(tete, degrade(0, -3, 3, 5, clair, or_, cuivre))
                with decoupe(tete):
                    halo(12, 0.8, 3.0, 2.6, sombre, 235)
                    remplir(
                        trace(
                            (3.6, -3.0),
                            (7.4, -1.7),
                            (11, -2.2),
                            (10, -1.0),
                            (5.0, -1.3),
                        ),
                        rgba("#FFFFFF", 235),
                    )
                courbe(0.8, 3.6, 4.0, 3.6, 5.0, 1.4, rgba(sombre, 150), 0.36)
                ovale(11.7, 0.0, 0.6, 0.46, "#1E0E1E")
                courbe(10.0, 1.7, 11.0, 1.1, 12.3, 1.4, "#2E1226", 0.24)
                oeil(3.2, -0.6, 0.78, "#5E2A1E")
                for pts in (
                    ((5.4, -2.0), (6.4, 0.6), (6.2, 2.6)),
                    ((-1.0, -2.6), (0.8, 0.4), (0.4, 4.4)),
                ):  # bride
                    trait(
                        trace(pts[0], (*pts[1], *pts[2]), ferme=False), "#8E1E3E", 0.5
                    )
                courbe(0.4, 1.8, 3.4, 2.4, 6.3, 1.0, "#8E1E3E", 0.44)
                for px, py in ((6.2, 1.0), (0.5, 1.4)):
                    ovale(px, py, 0.46, 0.46, "#FFE27E")
            # Pompon bleu et crinière
            courbe(14.0, -37.2, 18.4, -32.6, 17.8, -28.6, "#8E1E3E", 0.5)
            remplir(
                trace((17.3, -29.0), (18.4, -29.0), (19.0, -24.6), (17.0, -24.8)),
                degrade(0, -29, 0, -24, "#2E72E2", "#1E3A9E"),
            )
            ovale(17.8, -29.2, 0.72, 0.6, "#FFE27E")
            for k in range(20):
                t = k / 19
                px, py = 19.6 - 14.2 * t, -42.4 + 14.4 * t**0.86
                axe = lisser(
                    [
                        (px, py + 0.5),
                        (px - 4.0, py - 2.6 + 0.6 * (k % 2)),
                        (px - 8.4 + 0.9 * (k % 3), py - 1.4 + 1.2 * (k % 2)),
                        (px - 12.0 + 1.7 * (k % 3), py - 3.0 + 1.6 * (k % 3)),
                    ],
                    6,
                )
                remplir(
                    ruban(axe, (0.8, 1.05, 0.7, 0.06)),
                    (crin, "#5E2A32", "#4E1E2E", "#8E4A36")[k % 4],
                )
            courbe(19.8, -42.4, 22.4, -41.6, 23.0, -39.4, crin, 0.9)

    # 1.7 -- Grenades et khari bulbul ------------------------------------------

    def grenades(x, y, e):
        with repere(x, y, e):
            halo(0, 0.6, 9, 1.2, "#2E0E2E", 200)
            for a in (-150, -118, -62, -24):
                feuille(0.5, -5, a, 7.0, 1.15, "#3E8E4A", "#B8E27E")
            for px, py, r in ((-3.6, -3.4, 3.9), (3.0, -3.8, 4.3)):
                ovale(
                    px,
                    py,
                    r,
                    0.95 * r,
                    radial(
                        px - 0.36 * r,
                        py - 0.4 * r,
                        1.6 * r,
                        "#FF9A72",
                        "#E22E3E",
                        "#8E1236",
                    ),
                )
                remplir(
                    trace(
                        (px - 0.2 * r, py - 0.84 * r),
                        (px - 0.4 * r, py - 1.34 * r),
                        (px - 0.12 * r, py - 1.14 * r),
                        (px, py - 1.42 * r),
                        (px + 0.14 * r, py - 1.14 * r),
                        (px + 0.4 * r, py - 1.34 * r),
                        (px + 0.2 * r, py - 0.84 * r),
                    ),
                    "#D2443E",
                )
            fente = trace(
                (0.6, -4.8),
                (2.6, -7.0, 5.6, -5.0),
                (6.2, -2.4, 4.0, -1.2),
                (1.6, -1.6, 0.6, -4.8),
            )
            remplir(fente, "#FFE2B8")
            with decoupe(fente):
                for j in range(4):
                    for i in range(6):
                        ovale(
                            0.9 + 1.05 * i + 0.5 * (j % 2),
                            -5.8 + 1.25 * j,
                            0.58,
                            0.64,
                            ("#C80E3E", "#F2305E")[(i + j) % 2],
                        )
                        ovale(
                            0.75 + 1.05 * i + 0.5 * (j % 2),
                            -6.0 + 1.25 * j,
                            0.16,
                            0.16,
                            "#FFD2DA",
                        )

    def khari_bulbul(x, y, e):
        """Orchidée de Choucha, dont la fleur évoque un rossignol."""
        with repere(x, y, e):
            for a, l in ((-150, 7), (-32, 7.4), (-118, 5.6)):
                feuille(0, 0, a, l, 1.2, "#4E9E4E", "#B8E27E")
            courbe(0, 0, 1.0, -8, 0.2, -17, "#6EAE52", 0.7)
            for px, py, r, s in ((0.4, -16.6, 1.0, 1), (0.8, -9.8, 0.86, -1)):
                with repere(px, py, r, 0, s):
                    for a in (-168, -90, -12):
                        with repere(0, 0, 1, a):
                            remplir(
                                trace((0, 0), (1.8, -1.7, 4.8, 0), (1.8, 1.7, 0, 0)),
                                degrade(0, 0, 4.8, 0, "#FFF2FF", "#F29ADA"),
                            )
                            ligne(0.4, 0, 4.0, 0, "#9ED27E", 0.2)
                    for s2 in (-1, 1):
                        remplir(
                            trace((0, -0.2), (2.4 * s2, -1.9), (0.6 * s2, 0.5)),
                            "#FFB47E",
                        )
                    levre = trace(
                        (0, 0),
                        (2.5, 0.8, 1.9, 3.2),
                        (1.3, 5.0, 0, 5.2),
                        (-1.3, 5.0, -1.9, 3.2),
                        (-2.5, 0.8, 0, 0),
                    )
                    remplir(levre, degrade(0, 0, 0, 5.2, "#C8429E", "#6E1662"))
                    trait(
                        trace(
                            (-0.8, 1.2),
                            (-0.7, 3.4, 0, 3.6),
                            (0.7, 3.4, 0.8, 1.2),
                            ferme=False,
                        ),
                        "#FFE2F2",
                        0.4,
                    )
                    ovale(0, -0.1, 0.9, 0.8, "#D2E27E")
                    ovale(0, -0.2, 0.3, 0.3, "#4E1E3E")

    # 1.8 -- Frise et drapeau --------------------------------------------------

    def buta(x, y, e, angle, c1, c2, c3):
        """Goutte recourbée des tapis azerbaïdjanais."""
        with repere(x, y, e, angle):
            for r, c in ((1.0, c1), (0.66, c2), (0.32, c3)):
                with repere(0, 0.4 * (1 - r), r):
                    remplir(
                        trace(
                            (0, 2.6),
                            (-2.5, 2.4, -2.3, -0.2),
                            (-2.0, -2.2, 0.4, -2.6),
                            (1.6, -3.0, 1.2, -3.9),
                            (3.2, -2.6, 2.4, -0.2),
                            (2.6, 2.4, 0, 2.6),
                        ),
                        c,
                    )

    def frise():
        remplir(rect(-1, 93.4, 102, 8), "#8E1230")
        for y, c in ((93.4, "#FFD27E"), (99.2, "#FFD27E")):
            remplir(rect(-1, y, 102, 0.44), c)
        for k in range(52):
            c = ("#1E3A7E", "#FFE8B8")[k % 2]
            remplir(trace((-1 + 2 * k, 94.0), (0 + 2 * k, 94.9), (1 + 2 * k, 94.0)), c)
            remplir(trace((-1 + 2 * k, 101), (0 + 2 * k, 99.7), (1 + 2 * k, 101)), c)
        for k in range(13):
            x = 2.0 + 8.0 * k
            buta(x, 97.3, 0.6, 0, "#FFE8B8", "#1E6E72", "#FFC23E")
            remplir(etoile(x + 4.0, 97.2, 1.5, 0.55, 8), "#FFC23E")
            ovale(x + 4.0, 97.2, 0.5, 0.5, "#1E3A7E")

    def drapeau():
        l, h = 22.0, 11.0
        with cadre_drapeau(l, h):
            for k, c in enumerate(("#00B5E2", "#EF3340", "#509E2F")):
                remplir(rect(0, k * h / 3, l, h / 3 + 0.05), c)
            croissant(10.6, 5.5, 1.64, 0.44, 0, 1.38, "#FFFFFF")
            remplir(etoile(12.4, 5.5, 0.95, 0.5, 8), "#FFFFFF")

    # 1.9 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        caspienne()
        bakou()
        tour_vierge(47.0, 51.0)
        yanar_dag()
        steppe()
        volcan_boue(19.4, 71.0, 6.4, 7.4, 3)
        volcan_boue(6.6, 74.4, 9.4, 11.4, 7)
        gravures()
        cheval(60.0, 91.4, 0.98, -1)
        khari_bulbul(27.6, 93.8, 0.9)
        grenades(93.4, 92.8, 0.92)
        frise()
        assombrir_bords("#0E0A3E", 100)
        drapeau()
    finally:
        painter.restore()
