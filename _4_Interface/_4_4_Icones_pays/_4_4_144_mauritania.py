################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.144 – Mauritanie                                                         #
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


def draw_mauritania_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    L'Œil du Sahara, structure de Richat large de quarante kilomètres, contourné par
    le train de minerai de fer et ses passagers enturbannés, l'un des plus longs du
    monde. À gauche, le minaret de Chinguetti et ses œufs d'autruche ; au premier
    plan, un fennec ; la frise imite les peintures murales de Oualata.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (74.0, 14.0)

    HORIZON = 35.4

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

    def palmier(
        x,
        pied,
        hx,
        hy,
        e,
        graine,
        tons,
        tronc=("#5A3F3E", "#C98F6E"),
        jour="#E8C878",
        noix="#8A5A36",
    ):
        """Cocotier : stipe courbe annelé, palmes retombantes, noix."""
        axe = lisser([(x, pied), (x + (hx - x) * 0.25, (pied + hy) / 2), (hx, hy)], 9)
        remplir(ruban(axe, (0.75 * e, 0.42 * e)), tronc[0])
        remplir(ruban(axe, (0.75 * e, 0.42 * e), -1, -0.2), tronc[1])
        anneaux = QPainterPath()
        for px, py in axe[1::2]:
            anneaux.moveTo(px - 0.5 * e, py)
            anneaux.lineTo(px + 0.5 * e, py + 0.12)
        trait(anneaux, rgba(tronc[0], 170), 0.14)
        alea = random.Random(graine)
        for dx, dy in (
            (-7, 3.4),
            (-7.4, -1),
            (-4.4, -4.4),
            (0.4, -5.4),
            (4.8, -4.2),
            (7.6, -0.6),
            (6.6, 3.8),
            (-3, 5.2),
            (3.4, 5.6),
        ):
            nervure = trace(
                (hx, hy),
                (
                    hx + dx * e * 0.5,
                    hy + min(0, dy) * e - 2.8 * e,
                    hx + dx * e,
                    hy + dy * e,
                ),
                ferme=False,
            )
            couleur = alea.choice(tons)
            n = 15 if detail else 8
            folioles = (QPainterPath(), QPainterPath())
            for i in range(1, n):
                p = nervure.pointAtPercent(i / n)
                for s in (0, 1):
                    folioles[s].moveTo(p)
                    folioles[s].lineTo(
                        p.x() + (2 * s - 1) * 0.8 * e + dx * 0.08 * e,
                        p.y() + 2.1 * e * (1 - i / n * 0.45),
                    )
            trait(folioles[0], couleur, 0.36 * e)
            trait(folioles[1], mix(couleur, jour, 0.4), 0.36 * e)
            trait(nervure, mix(couleur, jour, 0.5), 0.26 * e)
        if noix:
            for ox, oy in ((-0.7, 0.6), (0.6, 0.8), (0, 1.3)):
                ovale(hx + ox * e, hy + oy * e, 0.62 * e, 0.68 * e, noix)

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

    # 1.2 -- Ciel et plateaux --------------------------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 44),
            degrade(0, 0, 0, 37, "#1E6EC8", "#5EB8EA", "#D2ECE8", "#FFE8BC", "#FFC896"),
        )
        halo(*SOLEIL, 46, 32, "#FFF6C2", 240)
        rayons(*SOLEIL, 34, 120, "#FFFFE2", 58)
        ovale(*SOLEIL, 5.6, 5.6, "#FFFFF0")
        alea = random.Random(1960)
        for x, y, l, h in ((44, 9, 11, 1.4), (34, 23, 9, 1.1), (93, 27, 10, 1.4)):
            nuage(x, y, l, h, "#FFFFFF", "#FFE8D2", "#E2B4AE", alea, 26)

    def plateaux():
        """Falaises de l'Adrar à l'horizon."""
        alea = random.Random(22)
        for pts, c1, c2 in (
            (
                [
                    (-2, 31),
                    (6, 30.4),
                    (18, 30.8),
                    (23, 33.6),
                    (34, 33.0),
                    (41, 34.4),
                    (56, 34.0),
                    (66, 32.4),
                    (78, 32.0),
                    (86, 33.8),
                    (102, 32.8),
                ],
                "#F2B48E",
                "#C88292",
            ),
            (
                [
                    (-2, 33.4),
                    (12, 33.0),
                    (28, 34.6),
                    (48, 35.2),
                    (72, 34.6),
                    (82, 32.6),
                    (93, 32.2),
                    (102, 32.8),
                ],
                "#E29A6E",
                "#A85E6E",
            ),
        ):
            bord = [pts[0]]
            for a, b in zip(pts, pts[1:]):
                bord += zigzag(*a, *b, 8, 0.24, alea)[1:]
            forme = trace((-2, 40), *bord, (102, 40))
            remplir(forme, degrade(0, 30, 0, 37, c1, c2))
            with decoupe(forme):
                for _ in range(nombre(70)):
                    x, y = alea.uniform(-1, 101), alea.uniform(30.6, 35)
                    ligne(
                        x,
                        y,
                        x + alea.uniform(-0.3, 0.3),
                        y + alea.uniform(0.8, 2.2),
                        rgba(alea.choice(("#7E3E5E", "#FFE2BA")), 110),
                        0.26,
                    )

    def desert():
        alea = random.Random(1030)
        remplir(
            rect(-1, HORIZON, 102, 62),
            degrade(0, HORIZON, 0, 95, "#FFDCA2", "#F2B06A", "#E28E4E", "#C2663E"),
        )
        for _ in range(nombre(200)):
            p = alea.random() ** 1.3
            x, y, l = alea.uniform(-4, 100), 37 + 58 * p, 1.6 + 9 * p
            courbe(
                x,
                y,
                x + l / 2,
                y - 0.7 * p - 0.1,
                x + l,
                y + 0.1,
                rgba(alea.choice(("#FFF0C8", "#B85E3E", "#FFD292")), 120),
                0.14 + 0.34 * p,
            )

    # 1.3 -- Œil du Sahara -----------------------------------------------------

    def richat(x, y, rx, ry):
        """Cuestas concentriques, en perspective."""
        alea = random.Random(40)
        halo(x, y, 1.24 * rx, 1.3 * ry, "#A8563E", 130)
        phases = [(alea.uniform(0, 6.3), alea.uniform(0, 6.3)) for _ in range(3)]

        def anneau(r, dy=0.0, ondes=1.0):
            pts = []
            for k in range(72):
                t = math.tau * k / 72
                d = 1 + ondes * (
                    0.018 * math.sin(3 * t + phases[0][0])
                    + 0.012 * math.sin(7 * t + phases[1][0])
                    + 0.01 * math.sin(13 * t + 9 * r)
                )
                pts.append(
                    (x + rx * r * d * math.cos(t), y + dy + ry * r * d * math.sin(t))
                )
            return trace(*pts)

        tons = (
            (1.0, "#D28A5A"),
            (0.95, "#FFE2AE"),
            (0.87, "#B8644A"),
            (0.82, "#F2BE86"),
            (0.74, "#7E5E92"),
            (0.68, "#FFF0CC"),
            (0.6, "#C8785A"),
            (0.55, "#8EA2C2"),
            (0.485, "#FFE8BE"),
            (0.42, "#9E5A5E"),
            (0.36, "#F2C48E"),
            (0.29, "#6E7EB2"),
            (0.23, "#FFF2D6"),
            (0.15, "#D29268"),
        )
        for r, c in tons:
            remplir(anneau(r, 0.05 * ry * r), rgba("#5E2A3E", 150))
            remplir(anneau(r), c)
            trait(anneau(r * 0.985), rgba("#FFFBE6", 150), 0.24)
        with decoupe(anneau(0.98)):
            for _ in range(nombre(170)):  # ravines rayonnantes
                t, r = alea.uniform(0, math.tau), alea.uniform(0.16, 0.94)
                r2 = r + alea.uniform(0.02, 0.07)
                c = alea.choice(("#5E2A3E", "#FFF6DA", "#8E4A4A"))
                ligne(
                    x + rx * r * math.cos(t),
                    y + ry * r * math.sin(t),
                    x + rx * r2 * math.cos(t + 0.02),
                    y + ry * r2 * math.sin(t + 0.02),
                    rgba(c, 130),
                    0.22,
                )
            for _ in range(nombre(60)):
                t, r = alea.uniform(0, math.tau), alea.uniform(0, 0.16)
                ovale(
                    x + rx * r * math.cos(t),
                    y + ry * r * math.sin(t),
                    0.3,
                    0.16,
                    rgba(alea.choice(("#6E3A4A", "#FFF6DA")), 170),
                )

    # 1.4 -- Chinguetti --------------------------------------------------------

    def chinguetti(x, y, e):
        """Minaret carré de pierre sèche, coiffé d'œufs d'autruche."""
        tons = ("#F2C08A", "#E2A06A", "#C8825A", "#B87052", "#FFD6A0")
        with repere(x, y, e):
            halo(0, 1.4, 21, 2.2, "#8E3E3A", 150)
            for px, py, l, h, g in (
                (-15.5, -2, 12, 7, 1),
                (7.6, -1.6, 12, 6.4, 2),
                (-6, 0.6, 9, 5.4, 3),
                (3.6, 1.6, 12.6, 4.6, 4),
            ):
                mur = rect(px, py - h, l, h + 1.4)
                moellons(
                    mur, (px, py - h, px + l, py + 1.4), 1.3, 0.62, tons, "#8E4E48", g
                )
                remplir(rect(px, py - h, l, 0.5), "#FFE2B2")
                remplir(
                    rect(px + 0.62 * l, py - h, 0.38 * l, h + 1.4), rgba("#5E2A3E", 70)
                )
                remplir(
                    rect(px + 0.3 * l, py - 0.52 * h, 1.4, 0.52 * h + 1.0), "#4E2434"
                )
            tour = trace((-4.4, 1.0), (-3.6, -20), (3.6, -20), (4.4, 1.0))
            moellons(tour, (-4.6, -20, 4.6, 1), 1.5, 0.72, tons, "#8E4E48", 8)
            remplir(
                trace((1.0, 1.0), (0.8, -20), (3.6, -20), (4.4, 1.0)),
                rgba("#5E2A3E", 90),
            )
            for px, py in ((-1.4, -15.6), (1.4, -15.6), (0, -9.4)):
                remplir(rect(px - 0.5, py, 1.0, 1.7), "#4E2434")
            remplir(rect(-4.0, -20.8, 8.0, 1.0), "#FFD6A0")
            for px in (-3.3, 0, 3.3):  # merlons et œufs
                remplir(
                    trace(
                        (px - 0.9, -20.6),
                        (px - 0.62, -23.2),
                        (px + 0.62, -23.2),
                        (px + 0.9, -20.6),
                    ),
                    degrade(px - 1, 0, px + 1, 0, "#FFD6A0", "#B87052"),
                )
                ovale(
                    px,
                    -24.2,
                    0.86,
                    1.1,
                    degrade(px - 0.8, 0, px + 0.8, 0, "#FFFFFF", "#E2CDBE"),
                )

    # 1.5 -- Train du désert ---------------------------------------------------

    RAIL = lisser(
        [
            (7.0, 91.6),
            (23, 88.2),
            (40, 82.8),
            (58, 75.4),
            (74, 66.6),
            (84.6, 57.4),
            (88.6, 50.2),
            (85.6, 45.0),
            (77, 41.6),
            (64, 39.2),
            (50, 37.6),
            (36, 36.6),
        ],
        16,
    )

    def taille_a(y):
        """Échelle de perspective à la hauteur y."""
        return max(0.02, (y - HORIZON) / 57)

    def sur_rail(s):
        """Point du rail à la distance s, comptée en longueurs réelles."""
        for (xa, ya), (xb, yb) in zip(RAIL, RAIL[1:]):
            d = math.hypot(xb - xa, 2.2 * (yb - ya)) / taille_a((ya + yb) / 2)
            if s <= d:
                return xa + (xb - xa) * s / d, ya + (yb - ya) * s / d
            s -= d
        return RAIL[-1]

    def voie():
        traverses = QPainterPath()
        s = 0
        for _ in range(150 if detail else 60):
            x, y = sur_rail(s)
            k = taille_a(y)
            traverses.moveTo(x - 1.2 * k, y + 1.7 * k)
            traverses.lineTo(x - 5.4 * k, y - 1.0 * k)
            s += 3.0 if detail else 8.0
        trait(traverses, rgba("#6E3A3E", 200), 0.5)
        for dx, dy in ((-1.0, 1.5), (-5.0, -0.8)):
            pts = [
                (x + dx * taille_a(y), y + dy * taille_a(y), taille_a(y))
                for x, y in RAIL
            ]
            remplir(
                trace(
                    *[(x, y - 0.3 * k) for x, y, k in pts],
                    *[(x, y + 0.3 * k) for x, y, k in pts[::-1]]
                ),
                "#5E3A4E",
            )

    def caisse(s1, s2, h, tons, detail_face):
        """Volume posé sur le rail entre deux distances ; renvoie sa face visible."""
        (xa, ya), (xb, yb) = sur_rail(s1), sur_rail(s2)
        ka, kb = taille_a(ya), taille_a(yb)

        def pt(u, v):
            k = ka + (kb - ka) * u
            return xa + (xb - xa) * u, ya + (yb - ya) * u - (1.9 + v * h) * k

        pente = abs(yb - ya) / (0.34 * abs(xb - xa) + abs(yb - ya) + 1e-6)
        w = 1.0 + 6.0 * pente

        def bout(u, v):
            x, y = pt(0, v)
            return x - u * w * ka, y - 0.16 * u * w * ka

        halo(
            (xa + xb) / 2,
            (ya + yb) / 2 + 0.6 * ka,
            0.62 * abs(xb - xa) + 3 * ka,
            1.9 * ka,
            "#5E1E2E",
            170,
        )
        for u in (0.12, 0.24, 0.76, 0.88):  # bogies
            x, y = pt(u, 0)
            ovale(x, y + 0.9 * ka, 1.15 * ka, 1.25 * ka, "#2A1826")
            ovale(x, y + 0.9 * ka, 0.5 * ka, 0.56 * ka, "#8E6A6E")
        remplir(
            trace(pt(0, 0), pt(1, 0), pt(1, 1), pt(0, 1)),
            degrade(*pt(0, 1), *pt(0, 0), *tons[0]),
        )
        remplir(
            trace(bout(0, 0), bout(0, 1), bout(1, 1), bout(1, 0)),
            degrade(*bout(0, 1), *bout(0, 0), *tons[1]),
        )
        detail_face(pt, bout, ka)
        return pt, ka

    def wagon(s1, graine):
        alea = random.Random(graine)

        def face(pt, bout, k):
            for i in range(8):
                ligne(
                    *pt(i / 7, 0.03), *pt(i / 7, 0.97), rgba("#5E2A2E", 190), 0.42 * k
                )
                ligne(
                    *pt(i / 7 + 0.012, 0.03),
                    *pt(i / 7 + 0.012, 0.97),
                    rgba("#FFC08A", 130),
                    0.2 * k
                )
            ligne(*pt(0, 0.98), *pt(1, 0.98), "#F2AE7A", 0.62 * k)
            ligne(*pt(0, 0.02), *pt(1, 0.02), "#4E2232", 0.8 * k)
            # Minerai
            pts = [pt(0, 1.0)]
            for i in range(1, 12):
                x, y = pt(i / 12, 1.0)
                pts.append(
                    (
                        x,
                        y
                        - k
                        * (
                            1.1
                            + 1.9 * math.sin(math.pi * i / 12)
                            + alea.uniform(-0.4, 0.4)
                        ),
                    )
                )
            tas = trace(*pts, pt(1, 1.0))
            remplir(
                tas,
                degrade(
                    0, pts[6][1], 0, pt(0.5, 1)[1], "#A8788E", "#5E3E56", "#3A2438"
                ),
            )
            if k > 0.24:
                for _ in range(nombre(60 * k)):
                    x, y = pt(alea.uniform(0.04, 0.96), 1.0)
                    ovale(
                        x,
                        y - k * alea.uniform(0.2, 1.7),
                        0.3 * k,
                        0.2 * k,
                        alea.choice(("#C89AA8", "#2A1828", "#7E566E")),
                    )

        return caisse(
            s1,
            s1 + 17.4,
            9.6,
            (("#D2764E", "#A84E3A", "#7E3432"), ("#8E3E36", "#5E2630")),
            face,
        )

    def locomotive(s1):
        def face(pt, bout, k):
            for v1, v2, c in ((0.0, 0.16, "#3A2438"), (0.42, 0.56, "#1E5E8E")):
                remplir(trace(pt(0, v1), pt(1, v1), pt(1, v2), pt(0, v2)), c)
                remplir(trace(bout(0, v1), bout(1, v1), bout(1, v2), bout(0, v2)), c)
            for i in range(12):  # grilles du moteur
                u = 0.4 + 0.045 * i
                ligne(*pt(u, 0.62), *pt(u, 0.9), rgba("#7E3E1E", 200), 0.44)
            remplir(
                trace(pt(0.07, 0.6), pt(0.15, 0.6), pt(0.15, 0.88), pt(0.07, 0.88)),
                "#1E2A4E",
            )
            remplir(
                trace(pt(0.18, 0.6), pt(0.27, 0.6), pt(0.27, 0.88), pt(0.18, 0.88)),
                "#1E2A4E",
            )
            ligne(*pt(0.08, 0.84), *pt(0.14, 0.66), rgba("#FFFFFF", 150), 0.4)
            for i in range(17):  # rambarde
                u = 0.32 + 0.042 * i
                ligne(*pt(u, 0.16), *pt(u, 0.4), "#FFF2D2", 0.24)
            ligne(*pt(0.32, 0.4), *pt(1.0, 0.4), "#FFF2D2", 0.3)
            ligne(*pt(0, 1.0), *pt(1, 1.0), "#FFE8A2", 0.7)
            # Nez : pare-brise, phare, chevrons
            remplir(
                trace(
                    bout(0.08, 0.62), bout(0.92, 0.62), bout(0.88, 0.9), bout(0.12, 0.9)
                ),
                "#1E2A4E",
            )
            ligne(*bout(0.5, 0.62), *bout(0.5, 0.9), "#F2A83E", 0.5)
            for i in range(5):
                remplir(
                    trace(
                        bout(0.2 * i, 0.02),
                        bout(0.2 * i + 0.1, 0.02),
                        bout(0.2 * i + 0.2, 0.15),
                        bout(0.2 * i + 0.1, 0.15),
                    ),
                    "#FFD23E",
                )

        pt, k = caisse(
            s1,
            s1 + 23,
            15.0,
            (("#FFC84E", "#F29A2E", "#C8602E"), ("#FFD87E", "#F2A83E")),
            face,
        )
        x, y = pt(0, 0.95)
        return pt, (x - 2.6, y - 1.0)

    def voyageur(x, y, e, boubou, turban, sens=1):
        """Passager assis sur le minerai, visage protégé par le haouli."""
        with repere(x, y, e, 0, sens):
            habit = trace(
                (-3.6, 0.6),
                (-3.4, -3.6, -1.7, -6.0),
                (0, -6.9, 1.7, -6.0),
                (2.6, -4.0, 4.6, -2.2),
                (5.4, -0.6, 4.6, 0.6),
                (0, 1.3, -3.6, 0.6),
            )
            remplir(
                habit,
                degrade(
                    -3,
                    0,
                    4,
                    0,
                    mix(boubou, "#FFFFFF", 0.4),
                    boubou,
                    mix(boubou, "#2A1A4E", 0.35),
                ),
            )
            courbe(-0.6, -5.4, 1.4, -2.6, 4.2, -1.4, rgba("#2A1A4E", 120), 0.3)
            courbe(-2.0, -4.6, -1.6, -1.8, -2.2, 0.4, rgba("#FFFFFF", 150), 0.3)
            remplir(
                trace((-1.6, -7.4), (-5.6, -9.4, -9.6, -7.0), (-6.2, -6.8, -1.4, -5.8)),
                mix(turban, "#FFFFFF", 0.18),
            )
            ovale(0.2, -8.0, 1.9, 1.95, turban)
            remplir(
                trace((-0.4, -8.5), (2.1, -8.9), (2.1, -7.7), (-0.3, -7.6)), "#8E5A42"
            )
            ovale(1.25, -8.25, 0.26, 0.26, "#1A0E16")
            for a in (-9.3, -8.9, -7.2, -6.7):
                courbe(
                    -1.7, a + 0.3, 0.3, a - 0.3, 2.0, a + 0.3, rgba("#1A0E2E", 80), 0.2
                )

    def chevre(x, y, e):
        with repere(x, y, e):
            for px in (-2.4, -1.4, 1.6, 2.4):
                ligne(px, -2.6, px, 0.4, "#6E4A42", 0.5)
            remplir(
                trace(
                    (-3.4, -4.8),
                    (0, -5.6, 2.6, -5.0),
                    (3.8, -3.6, 2.8, -2.2),
                    (0, -1.6, -3.0, -2.2),
                    (-4.0, -3.4, -3.4, -4.8),
                ),
                degrade(0, -5.4, 0, -2, "#FFFFFF", "#E2CDBE"),
            )
            ovale(-1.4, -3.9, 1.4, 1.0, "#8E5A42")
            remplir(
                trace(
                    (1.6, -4.6),
                    (2.8, -7.4),
                    (4.4, -7.6),
                    (6.0, -6.2),
                    (5.4, -5.4),
                    (4.0, -5.8),
                    (3.2, -3.4),
                ),
                "#FFFFFF",
            )
            remplir(trace((3.0, -7.0), (1.2, -6.4), (2.6, -6.0)), "#8E5A42")
            courbe(3.2, -7.4, 2.4, -9.0, 1.2, -9.4, "#5E3E3A", 0.4)
            ovale(4.4, -6.7, 0.24, 0.24, "#1A0E16")
            ligne(5.0, -5.4, 4.8, -4.4, "#E2CDBE", 0.4)

    def train():
        voie()
        departs = [24.2 + 18.2 * k for k in range(60)]
        visibles = [s for s in departs if sur_rail(s + 17.4) != RAIL[-1]]
        faces = {}
        for i in range(len(visibles) - 1, -1, -1):
            faces[i] = wagon(visibles[i], i)
            if i < 5:
                peupler(i, *faces[i])
        _, (x, y) = locomotive(0.0)
        halo(x, y + 0.6, 7, 6, "#FFF6C2", 235)
        ovale(x, y + 0.6, 1.0, 1.0, "#FFFFFF")

    def peupler(i, pt, k):
        """Passagers des premiers wagons."""
        groupes = {
            0: (
                (0.2, "#3E8EE2", "#1E2E7E", 1),
                (0.47, "#FFFFFF", "#FFC23E", -1),
                (0.76, "#8EC8F2", "#E2405E", 1),
            ),
            1: ((0.3, "#2E5EB8", "#FFFFFF", 1),),
            2: ((0.36, "#FFFFFF", "#2E8E72", 1), (0.7, "#5EA8E8", "#8E3EA8", -1)),
            4: ((0.5, "#3E7ED2", "#FF8E3E", 1),),
        }
        for u, boubou, turban, sens in groupes.get(i, ()):
            x, y = pt(u, 1.0)
            voyageur(x, y - 1.5 * k, 0.94 * k, boubou, turban, sens)
        if i == 1:
            x, y = pt(0.66, 1.0)
            chevre(x, y - 2.0 * k, 0.95 * k)

    # 1.6 -- Fennec ------------------------------------------------------------

    def fennec(x, y, e):
        """Fennec assis, oreilles dressées, queue ramenée devant lui."""
        clair, sable, roux, ombre = "#FFF8EA", "#FFDCA8", "#F2AE6A", "#B86E42"
        with repere(x, y, e):
            halo(1, 0.4, 13, 1.7, "#5E1E2E", 210)
            # Dos et cuisses
            remplir(
                trace(
                    (-7.2, 0),
                    (-9.4, -7.0, -5.0, -12.6),
                    (-2, -17, 2, -17),
                    (6.4, -14.6, 8.2, -9.0),
                    (10.4, -3.2, 7.4, 0.2),
                    (0, 1.2, -7.2, 0),
                ),
                degrade(-8, 0, 9, 0, sable, roux, ombre),
            )
            for s in (-1, 1):
                ovale(
                    5.4 * s,
                    -3.6,
                    3.5,
                    4.0,
                    degrade(5.4 * s, -7.6, 5.4 * s, 0, sable, roux),
                )
                remplir(
                    trace(
                        (3.4 * s, -1.4),
                        (4.6 * s, -2.2, 7.2 * s, -1.2),
                        (8.0 * s, 0.7, 6.4 * s, 0.8),
                        (3.8 * s, 0.9, 3.4 * s, -1.4),
                    ),
                    clair,
                )
            # Poitrail et pattes avant
            remplir(
                trace(
                    (-4.6, -14),
                    (0, -17.0, 4.6, -14),
                    (4.8, -8, 3.2, 0),
                    (-3.2, 0),
                    (-4.8, -8, -4.6, -14),
                ),
                degrade(0, -16, 0, 0, clair, clair, sable),
            )
            pelage(
                [(-3.4, -12.4), (0, -10.4), (3.4, -12.4)],
                1.6,
                1.7,
                0.0,
                1.0,
                ("#FFFFFF", sable, "#F2D2A2"),
                0.24,
                3,
                70,
            )
            for s in (-1, 1):
                remplir(
                    trace(
                        (0.4 * s, -9),
                        (0.5 * s, 0.3),
                        (1.0 * s, 1.2, 2.4 * s, 1.1),
                        (3.7 * s, 0.9, 3.3 * s, -0.4),
                        (3.4 * s, -9),
                    ),
                    degrade(0, -9, 0, 1, rgba(clair, 0), clair, clair),
                )
                for a in (1.4, 2.4):
                    ligne(a * s, 0.2, a * s, 1.0, ombre, 0.2)
            ligne(0, -6.4, 0, 0.8, rgba(ombre, 190), 0.26)
            # Queue
            axe = lisser(
                [(7.4, -6.0), (12.6, -5.4), (13.0, -1.2), (6.6, 0.6), (-1.6, 0.4)], 9
            )
            remplir(ruban(axe, (1.0, 2.5, 2.7, 2.3, 0.2)), rgba("#7E3E32", 200))
            remplir(
                ruban(axe, (0.7, 2.1, 2.3, 1.9, 0.1)),
                degrade(13, 0, -1, 0, ombre, roux, sable, roux, "#4E2A2A", "#2E161E"),
            )
            pelage(
                [(12.6, -3.0), (10.0, 0.0), (5.4, 0.6)],
                1.7,
                1.5,
                -1.0,
                0.2,
                (clair, roux, ombre),
                0.22,
                9,
                80,
            )
            # Oreilles
            for s in (-1, 1):
                oreille = trace(
                    (1.4 * s, -23.6),
                    (3.0 * s, -33.6, 9.8 * s, -40.0),
                    (13.4 * s, -36.0, 12.4 * s, -29.6),
                    (11.4 * s, -24.4, 7.0 * s, -20.8),
                )
                remplir(oreille, degrade(2 * s, 0, 13 * s, 0, roux, sable, ombre))
                remplir(
                    trace(
                        (3.0 * s, -24.0),
                        (4.4 * s, -32.4, 9.6 * s, -37.6),
                        (11.8 * s, -34.0, 11.0 * s, -29.4),
                        (10.0 * s, -25.0, 6.6 * s, -22.0),
                    ),
                    degrade(3 * s, 0, 11 * s, 0, "#FFE8DC", "#F2A89A", "#C87A6E"),
                )
                for k in range(7):
                    courbe(
                        3.4 * s,
                        -23.6,
                        (4.2 + 0.4 * k) * s,
                        -28 - 0.3 * k,
                        (5.6 + 0.62 * k) * s,
                        -33.4 + 1.0 * k,
                        rgba("#FFFFFF", 235),
                        0.36,
                    )
            # Tête
            tete = trace(
                (0, -26.4),
                (6.0, -26.4, 8.2, -20.8),
                (8.8, -17.6, 5.4, -15.4),
                (2.6, -13.8, 1.2, -12.2),
                (0, -11.4, -1.2, -12.2),
                (-2.6, -13.8, -5.4, -15.4),
                (-8.8, -17.6, -8.2, -20.8),
                (-6.0, -26.4, 0, -26.4),
            )
            remplir(tete, degrade(0, -26, 0, -13, sable, sable, clair))
            with decoupe(tete):
                halo(0, -25.4, 4.2, 5.4, roux, 200)
                for s in (-1, 1):
                    remplir(
                        trace(
                            (1.0 * s, -18.8),
                            (4.0 * s, -20.0, 9.4 * s, -19.0),
                            (8.6 * s, -14.0, 1.0 * s, -11.0),
                        ),
                        rgba("#FFFFFF", 225),
                    )
                    halo(3.4 * s, -21.8, 2.6, 1.9, "#FFFFFF", 190)
                    courbe(
                        2.6 * s,
                        -18.6,
                        2.0 * s,
                        -16.8,
                        2.3 * s,
                        -15.2,
                        rgba(ombre, 200),
                        0.44,
                    )
            for s in (-1, 1):
                ovale(3.7 * s, -19.4, 1.62, 1.7, "#1E0E16")
                ovale(3.7 * s, -19.2, 1.3, 1.36, "#5E2E22")
                ovale(3.7 * s, -19.4, 0.92, 1.0, "#0E060C")
                ovale(3.7 * s - 0.5, -20.0, 0.48, 0.5, "#FFFFFF")
                courbe(2.2 * s, -20.4, 3.6 * s, -21.8, 5.6 * s, -20.4, "#4E2A2A", 0.36)
                for k in range(3):
                    courbe(
                        1.4 * s,
                        -13.9,
                        5.0 * s,
                        -14.8 + 0.8 * k,
                        8.4 * s,
                        -14.4 + 1.3 * k,
                        rgba("#4E2A2A", 170),
                        0.12,
                    )
                courbe(0, -12.9, 0.7 * s, -12.1, 1.5 * s, -12.7, "#4E2A2A", 0.26)
            remplir(
                trace(
                    (-1.15, -14.9),
                    (0, -15.5, 1.15, -14.9),
                    (0.8, -13.6, 0, -13.2),
                    (-0.8, -13.6, -1.15, -14.9),
                ),
                "#1E0E16",
            )
            ovale(-0.3, -14.7, 0.32, 0.2, rgba("#FFFFFF", 180))

    def dunes_avant():
        alea = random.Random(55)
        for contour, c1, c2 in (
            (
                trace((56, 97), (66, 86.4, 80, 84.6), (92, 83.0, 102, 85.0), (102, 97)),
                "#FFD68E",
                "#D27A46",
            ),
            (
                trace((-2, 97), (-2, 93.0), (14, 95.6, 34, 91.4), (50, 88.8, 70, 97)),
                "#FFC87E",
                "#C86A40",
            ),
        ):
            remplir(contour, degrade(0, 84, 0, 95, c1, c2))
            with decoupe(contour):
                for k in range(13):
                    y = 85.6 + 0.9 * k
                    courbe(
                        -2,
                        y + 7,
                        50,
                        y + 1.0 + 0.6 * (k % 2),
                        102,
                        y,
                        rgba("#FFF0C8" if k % 2 else "#A84E3A", 120),
                        0.3,
                    )
        herbes(26, (88, 88, 101, 94), 4.4, ("#9E8E42", "#D2C26E", "#6E7A3E"), alea, 0.4)

    # 1.7 -- Frise et drapeau --------------------------------------------------

    def frise():
        """Arabesques blanches sur enduit rouge, à la manière de Oualata."""
        remplir(rect(-1, 93.6, 102, 8), degrade(0, 93.6, 0, 100, "#B84A32", "#8E2E2A"))
        remplir(rect(-1, 93.6, 102, 0.5), "#FFF2DC")
        blanc, p = "#FFF2DC", 9.2
        for k in range(12):
            x = -0.4 + p * k
            ovale(x, 97.3, 2.3, 2.3, blanc)
            ovale(x, 97.3, 1.8, 1.8, "#A83C2E")
            remplir(etoile(x, 97.3, 1.6, 0.42, 8), blanc)
            ovale(x, 97.3, 0.5, 0.5, "#2E3E7E")
            for s in (-1, 1):
                for y in (-1, 1):
                    courbe(
                        x + p / 2,
                        97.3,
                        x + p / 2 + 1.0 * s,
                        97.3 + 2.6 * y,
                        x + p / 2 + 1.9 * s,
                        97.3 + 0.9 * y,
                        blanc,
                        0.42,
                    )
                    ovale(x + p / 2 + 1.0 * s, 97.3 + 2.4 * y, 0.32, 0.32, blanc)
            remplir(
                trace(
                    (x + p / 2 - 0.6, 97.3),
                    (x + p / 2, 96.5),
                    (x + p / 2 + 0.6, 97.3),
                    (x + p / 2, 98.1),
                ),
                "#F2B85E",
            )

    def drapeau():
        l, h = 21.0, 14.0
        with cadre_drapeau(l, h):
            remplir(rect(0, 0, l, h), "#00A95C")
            remplir(rect(0, 0, l, 0.2 * h), "#D01C1F")
            remplir(rect(0, 0.8 * h, l, 0.2 * h), "#D01C1F")
            lune = trace(
                (5.25, 4.7),
                (6.0, 9.8, 10.5, 9.8),
                (15.0, 9.8, 15.75, 4.7),
                (14.4, 8.4, 10.5, 8.4),
                (6.6, 8.4, 5.25, 4.7),
            )
            remplir(lune, "#FFD700")
            remplir(etoile(10.5, 5.65, 1.45), "#FFD700")

    # 1.8 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        plateaux()
        desert()
        richat(45.0, 51.6, 36.0, 11.6)
        chinguetti(12.0, 66.0, 0.92)
        palmier(29.6, 67.6, 30.6, 57.0, 0.62, 3, ("#2E7E46", "#4E9E4E", "#1E5E42"))
        palmier(25.4, 69.4, 24.6, 60.4, 0.54, 5, ("#2E7E46", "#4E9E4E", "#1E5E42"))
        train()
        dunes_avant()
        fennec(82.0, 91.2, 0.98)
        frise()
        assombrir_bords("#5E1E3E", 80)
        drapeau()
    finally:
        painter.restore()
