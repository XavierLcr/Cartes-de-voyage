################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.110 – Irlande                                                            #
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


def draw_ireland_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    Solstice d'hiver à Newgrange, vu en coupe : au lever du soleil, un rayon entre par la
    lucarne de ce tumulus vieux d'environ cinq mille ans, plus ancien que les pyramides
    de Gizeh, et va éclairer la chambre du fond. Un lévrier irlandais écoute la harpe
    près d'une pierre gravée de spirales ; la frise tresse un entrelacs celtique.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (9.0, 43.6)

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

    def brume(y, h, couleur, alpha):
        """Voile horizontal, plus dense en bas."""
        painter.fillRect(
            QRectF(-1, y, 102, h),
            degrade(0, y, 0, y + h, rgba(couleur, 0), rgba(couleur, alpha)),
        )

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

    # 1.2 -- Aube d'hiver ------------------------------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 64),
            degrade(0, 0, 0, 52, "#2E5EB8", "#7EA2E2", "#F2BCC2", "#FFE2A2"),
        )
        halo(*SOLEIL, 46, 34, "#FFF2B2", 250)
        rayons(*SOLEIL, 36, 125, "#FFFBE0", 58)
        ovale(*SOLEIL, 5.0, 5.0, "#FFFFF0")
        alea = random.Random(3200)
        for x, y, l, h in ((38, 11, 10, 2.0), (90, 9, 10, 2.2), (30, 27, 8, 1.5)):
            nuage(x, y, l, h, "#FFFFFF", "#FFE6D2", "#A8A2D8", alea, 28)

    def vallee():
        alea = random.Random(17)
        for y, a, c1, c2, g in (
            (49, 1.6, "#B2B8E2", "#C8C8E8", 0.0),
            (52.4, 1.4, "#8EB29E", "#A8CCA2", 1.4),
            (55.6, 1.0, "#6EA86E", "#8EC26E", 2.6),
        ):
            pts = [(x, y + a * math.sin(x / 9 + g)) for x in range(-2, 62, 4)]
            remplir(
                trace((-2, 70), *pts, (62, 70)), degrade(0, y - 1, 0, y + 6, c2, c1)
            )
        remplir(
            trace(
                (-2, 58.0),
                (12, 55.4, 26, 57.0),
                (34, 58.2, 40, 57.4),
                (40, 58.8),
                (26, 59.6, 14, 58.2),
                (6, 57.8, -2, 60.4),
            ),
            degrade(0, 0, 40, 0, "#FFF2C2", "#A8D2EE"),
        )  # la Boyne
        for k in range(9):  # haies et arbres nus
            feuillu(
                2 + 4.2 * k,
                54.4 + 0.5 * math.sin(2 * k),
                1.8,
                0.9,
                "#4E7E5E",
                "#7EA86A",
                "#D8D88E",
                alea,
                0.6,
            )
        brume(48, 9, "#FFF2D8", 120)

    # 1.3 -- Tumulus en coupe --------------------------------------------------

    def section():
        alea = random.Random(1967)
        butte = trace(
            (35, 63),
            (35.4, 39.4),
            (46, 30.2, 60, 26.6),
            (72, 22.8, 86, 24.4),
            (96, 25.8, 104, 29.4),
            (104, 63),
        )
        remplir(butte, degrade(0, 24, 0, 63, "#A87E5A", "#86604E", "#5A4048"))
        with decoupe(butte):
            for k in range(9):  # lits de terre et de galets
                y = 30.6 + 3.9 * k
                pts = [
                    (
                        x,
                        y
                        + 1.6
                        - 5.4 * math.exp(-(((x - 76) / 26) ** 2)) * (1 - k / 9)
                        + 0.4 * math.sin(x / 3 + k),
                    )
                    for x in range(33, 106, 4)
                ]
                trait(
                    trace(pts[0], *pts[1:], ferme=False),
                    rgba(("#5E7E4A", "#C29A6E", "#4E3640")[k % 3], 170),
                    0.8,
                )
            for _ in range(nombre(420)):
                x, y = alea.uniform(35, 102), alea.uniform(25, 63)
                r = alea.uniform(0.35, 1.05)
                c = alea.choice(("#C2B2AA", "#9E8E92", "#7E6E78", "#D8C8B2"))
                ovale(x, y, r, 0.66 * r, c)
                ovale(
                    x - 0.2 * r, y - 0.2 * r, 0.45 * r, 0.24 * r, rgba("#FFFFFF", 110)
                )
            trait(
                trace(
                    (35.4, 39.4),
                    (46, 30.2, 60, 26.6),
                    (72, 22.8, 86, 24.4),
                    (96, 25.8, 104, 29.4),
                    ferme=False,
                ),
                "#4E8E46",
                3.0,
            )
            trait(
                trace(
                    (35.4, 38.8),
                    (46, 29.6, 60, 26.0),
                    (72, 22.2, 86, 23.8),
                    (96, 25.2, 104, 28.8),
                    ferme=False,
                ),
                "#A2D25E",
                1.4,
            )
        for _ in range(nombre(70)):
            (xa, ya), (xb, yb), (xc, yc) = alea.choice(
                (
                    ((42, 34.6), (50, 29.2), (60, 26.2)),
                    ((60, 26.2), (72, 22.4), (86, 24.0)),
                    ((86, 24.0), (96, 25.4), (104, 29)),
                )
            )
            t = alea.random()
            x = (1 - t) ** 2 * xa + 2 * t * (1 - t) * xb + t * t * xc
            y = (1 - t) ** 2 * ya + 2 * t * (1 - t) * yb + t * t * yc
            courbe(
                x,
                y + 0.6,
                x + 0.2,
                y - 0.3,
                x + alea.uniform(-0.3, 0.7),
                y - alea.uniform(0.7, 1.4),
                alea.choice(("#5E9E46", "#C2E272")),
                0.24,
            )
        for x, y, e, s in (
            (62, 25.0, 0.62, 1),
            (69, 23.2, 0.56, -1),
            (94, 24.6, 0.6, 1),
        ):
            mouton(x, y, e, s)

    def mouton(x, y, e, sens):
        with repere(x, y, e, 0, sens):
            for px in (-1.8, -0.8, 1.2, 2.2):
                ligne(px, -1.8, px, 0.2, "#3A3444", 0.5)
            for px, py, r in (
                (-2.0, -2.8, 1.7),
                (0.2, -3.3, 2.0),
                (2.0, -2.9, 1.7),
                (-0.6, -2.2, 1.7),
                (1.4, -2.1, 1.5),
            ):
                ovale(px, py, r, 0.9 * r, "#FFF9EE")
            halo(0, -1.6, 3, 0.8, "#B2A8C8", 160)
            ovale(4.0, -3.4, 1.1, 0.9, "#3A3444")
            ovale(3.2, -4.1, 0.8, 0.3, "#3A3444")

    def spirale(x, y, r, tours, sens, angle, couleur, ep):
        n = int(16 * tours)
        pts = []
        for k in range(n + 1):
            t = k / n
            a = math.radians(angle) + sens * math.tau * tours * t
            pts.append(
                (
                    x + r * (1 - 0.94 * t) * math.cos(a),
                    y + r * (1 - 0.94 * t) * math.sin(a),
                )
            )
        trait(trace(pts[0], *pts[1:], ferme=False), couleur, ep)

    def couloir():
        """Couloir, lucarne et chambre en encorbellement."""
        alea = random.Random(21)
        # Façade de quartz blanc
        mur = trace((34.0, 46), (35.0, 38.4), (42.6, 33.6), (42.6, 46))
        moellons(
            mur,
            (33, 33, 43, 47),
            1.3,
            0.8,
            ("#FFFFFF", "#F2F0F6", "#E2DEEA", "#FFF6E2"),
            "#A8A2B8",
            5,
        )
        for _ in range(12):
            ovale(
                alea.uniform(35.6, 41.8), alea.uniform(39, 44.6), 0.46, 0.38, "#5E5668"
            )
        marches = [(74, 58.4), (74, 46.8)]
        for k in range(7):  # encorbellement
            marches += [
                (74.6 + 0.92 * k, 46.8 - 2.1 * k),
                (74.6 + 0.92 * k, 44.7 - 2.1 * k),
            ]
        marches += [(86.4, 32.1)]
        for k in range(6, -1, -1):
            marches += [
                (91.4 - 0.92 * k + 0.0, 44.7 - 2.1 * k),
                (91.4 - 0.92 * k, 46.8 - 2.1 * k),
            ]
        marches += [(92, 46.8), (92, 58.4)]
        chambre = trace(*marches)
        galerie = trace(
            (34.0, 62.4),
            (34.4, 50.8),
            (41.6, 50.2),
            (41.6, 48.0),
            (34.8, 48.4),
            (34.9, 46.0),
            (44, 45.4),
            (76, 45.8),
            (76, 58.4),
            (56, 60.0),
        )
        for contour in (chambre, galerie):
            trait(contour, "#3E2E3A", 1.6)
            remplir(contour, degrade(36, 0, 92, 0, "#6E5E6E", "#4E4256", "#6E5450"))
        with decoupe(galerie):
            x = 42
            while x < 76:  # orthostates
                l = alea.uniform(2.6, 3.8)
                h = 46.6 + alea.uniform(0, 1.0)
                pierre = trace(
                    (x + 0.1, 62),
                    (x + 0.1, h + 0.8),
                    (x + 0.5 * l, h - 0.6, x + l - 0.2, h + 0.8),
                    (x + l - 0.2, 62),
                )
                remplir(
                    pierre, degrade(x, 0, x + l, 0, "#A8968E", "#7E6A72", "#54465A")
                )
                x += l
            spirale(51.6, 54.0, 1.2, 2.4, 1, 0, rgba("#3E2E3A", 190), 0.3)
            for k in range(3):
                trait(
                    trace(
                        (62.6, 51 + 2 * k),
                        (63.8, 50.2 + 2 * k),
                        (65.0, 51 + 2 * k),
                        (63.8, 51.8 + 2 * k),
                    ),
                    rgba("#3E2E3A", 190),
                    0.26,
                )
        with decoupe(chambre):
            for k in range(8):
                y = 46.8 - 2.1 * k
                remplir(rect(72, y - 0.24, 24, 0.5), "#3A2C3A")
                for j in range(6):
                    x = 74 + 3.4 * j + 1.4 * (k % 2)
                    ligne(x, y, x, y - 2.0, rgba("#3A2C3A", 200), 0.26)
            stele = trace(
                (78.6, 58.4), (78.4, 48.8), (83, 46.6, 87.6, 48.8), (87.4, 58.4)
            )
            halo(83, 52, 9, 8, "#FFC24E", 220)
            remplir(stele, degrade(78, 0, 88, 0, "#FFE2A2", "#F2B262", "#B2744E"))
            for px, py, a in (
                (81.2, 53.6, 0),
                (84.8, 53.6, 180),
                (83.0, 50.6, 90),
            ):  # triple spirale
                spirale(px, py, 1.75, 3.0, 1, a, "#6E3E36", 0.36)
        sol = trace(
            (33.6, 63.4),
            (34, 61.8),
            (56, 59.6),
            (76, 57.8),
            (92.4, 57.8),
            (92.4, 59.6),
            (76, 59.8),
            (56, 61.8),
        )
        remplir(sol, degrade(34, 0, 92, 0, "#D8B27E", "#A87E62", "#C89262"))
        for x, y, h in ((36.6, 49.6, 1.2), (38.6, 45.4, 1.0)):  # linteaux de la lucarne
            remplir(
                rect(x - 3.4, y - h / 2, 8.4, h),
                degrade(0, y - h, 0, y + h, "#D8CCD2", "#7E6E82"),
            )

    def rayon():
        """La lumière du solstice traverse tout le tumulus."""
        faisceau = trace(
            (9, 42.0), (37, 46.4), (87.6, 51.6), (87.6, 56.6), (37, 48.8), (9, 45.2)
        )
        remplir(
            faisceau,
            degrade(
                9,
                0,
                88,
                0,
                rgba("#FFFBE0", 235),
                rgba("#FFE88E", 205),
                rgba("#FFC23E", 70),
            ),
        )
        coeur = trace(
            (9, 43.0), (37, 47.2), (87, 53.4), (87, 54.8), (37, 48.0), (9, 44.2)
        )
        remplir(
            coeur,
            degrade(
                9,
                0,
                88,
                0,
                rgba("#FFFFF2", 230),
                rgba("#FFFFF2", 190),
                rgba("#FFFFF2", 60),
            ),
        )
        halo(84, 54, 8, 5, "#FFE88E", 150)
        alea = random.Random(17)
        for _ in range(nombre(60)):
            t = alea.random()
            ovale(
                38 + 48 * t,
                47.6 + 6.4 * t + alea.uniform(-1.4, 1.4),
                0.17,
                0.17,
                "#FFFFFF",
            )
        passant(77.6, 58.2, 0.62, "#2E8E62", "#2E3A5E", "#F2C2A2", "#C8582E")
        passant(90.0, 58.2, 0.5, "#E2503E", "#2E3A5E", "#F2C2A2", "#5E3A2E")

    # 1.4 -- Prairie givrée ----------------------------------------------------

    def prairie():
        alea = random.Random(26)
        pre = trace(
            (-2, 98), (-2, 61.4), (20, 59.4, 40, 62.0), (70, 63.4, 102, 61.0), (102, 98)
        )
        remplir(pre, degrade(0, 60, 0, 95, "#BEE07E", "#6EB24E", "#2E7E46"))
        with decoupe(pre):
            halo(6, 63, 36, 6, "#FFF6C2", 190)
            for x, y, l in ((46, 72, 18), (84, 70, 16), (16, 76, 12), (60, 86, 18)):
                halo(x, y, l, 2.6, "#E2F2A2", 90)
            herbes(
                430,
                (-2, 62, 102, 96),
                3.3,
                ("#E2F2B2", "#4E9E46", "#2E7E3E", "#9ED25E", "#FFFFFF"),
                alea,
                0.2,
            )

    def pierre_gravee(x, y, e):
        """Pierre de bordure aux grandes spirales."""
        with repere(x, y, e):
            halo(0, 0.6, 18, 1.8, "#1E4A32", 210)
            bloc = trace(
                (-16.4, 0.6),
                (-17.6, -6.4, -13.6, -9.4),
                (-6, -12.6, 3, -11.8),
                (12.4, -11.2, 15.6, -7.0),
                (17.0, -2.6, 15.4, 0.6),
            )
            remplir(bloc, degrade(-17, 0, 16, 0, "#F2E2CC", "#C2B2AC", "#867A8A"))
            with decoupe(bloc):
                alea = random.Random(1)
                for _ in range(nombre(90)):
                    ovale(
                        alea.uniform(-17, 16),
                        alea.uniform(-12, 0),
                        alea.uniform(0.15, 0.6),
                        0.2,
                        rgba(alea.choice(("#FFFFFF", "#6E6274", "#8EAE6E")), 130),
                    )
                graves = (
                    ((-10.4, -5.8), 3.6, 0, 1),
                    ((-3.6, -7.6), 3.3, 180, 1),
                    ((-4.0, -2.0), 2.6, 120, -1),
                    ((3.4, -5.6), 3.5, 20, -1),
                    ((10.0, -5.4), 3.2, 200, 1),
                )
                for dx, c, ep in ((0.24, "#FFF6E6", 0.62), (0.0, "#5A4C5E", 0.56)):
                    for (px, py), r, a, s in graves:
                        spirale(px + dx, py + dx, r, 3.4, s, a, c, ep)
                    for k in range(4):
                        trait(
                            trace(
                                (14.0 - 0.2 * k + dx, -8.4 + 2.2 * k + dx),
                                (15.2, -7.3 + 2.2 * k + dx),
                                (14.0 + dx, -6.2 + 2.2 * k + dx),
                                ferme=False,
                            ),
                            c,
                            0.4,
                        )
            courbe(-15.2, -8.4, -6, -12.2, 3, -11.4, "#FFFFFF", 0.6)

    def rougegorge(x, y, e, sens):
        with repere(x, y, e, 0, sens):
            for px in (-0.4, 0.8):
                ligne(px, -0.8, px, 0.8, "#7E4E3E", 0.26)
            remplir(
                trace((-2.4, -2.4), (-6.0, -1.6), (-5.8, -0.6), (-2.0, -1.0)), "#6E5A4E"
            )
            remplir(
                trace(
                    (-2.8, -1.6),
                    (-3.2, -4.8, 0, -6.4),
                    (3.4, -7.4, 3.8, -4.6),
                    (4.0, -1.2, 1.0, -0.4),
                    (-1.8, -0.2, -2.8, -1.6),
                ),
                degrade(-3, 0, 4, 0, "#7E6A56", "#A8906E"),
            )
            remplir(
                trace(
                    (0.6, -5.4),
                    (2.4, -7.0, 3.6, -5.2),
                    (4.0, -1.6, 1.4, -1.4),
                    (-0.4, -2.6, 0.6, -5.4),
                ),
                degrade(0, -6, 0, -1, "#FF7E2E", "#F2A24E"),
            )
            remplir(
                trace((0.4, -1.6), (2.6, -2.2, 3.2, -1.4), (1.8, 0, 0.4, -0.5)),
                "#FFF6E6",
            )
            remplir(trace((3.4, -5.6), (5.0, -5.0), (3.5, -4.7)), "#3A2E32")
            ovale(2.2, -5.6, 0.42, 0.44, "#14101A")
            ovale(2.08, -5.76, 0.14, 0.14, "#FFFFFF")

    # 1.5 -- Harpiste ----------------------------------------------------------

    def harpiste(x, y, e):
        peau, roux, vert, or_ = "#FFDCC4", "#D8562A", "#1E8E5E", "#F2B83E"
        with repere(x, y, e):
            halo(1, 0.4, 13, 1.7, "#1E4A32", 210)
            remplir(
                trace(
                    (-10.0, 0.6),
                    (-11.0, -5.4, -6.6, -8.0),
                    (-1, -9.6, 3.4, -7.4),
                    (6.0, -3.4, 5.0, 0.6),
                ),
                degrade(-10, 0, 5, 0, "#D2C8C8", "#8E8294"),
            )
            # Chevelure derrière
            remplir(
                trace(
                    (-1.6, -28.6),
                    (-8.6, -29.0, -8.8, -21.6),
                    (-9.0, -17.4, -10.6, -14.6),
                    (-10.0, -10.8, -6.6, -10.6),
                    (-4.4, -11.4, -3.4, -14.0),
                    (-1.4, -18.0, -1.2, -22.0),
                ),
                degrade(-10, 0, -1, 0, "#FF8E4E", roux, "#9E3420"),
            )
            for k in range(5):
                courbe(
                    -6.8 + 0.8 * k,
                    -25.6,
                    -7.4 + 0.8 * k,
                    -19.0,
                    -9.0 + 1.2 * k,
                    -12.2 + 0.2 * k,
                    rgba("#FFB27E", 150),
                    0.26,
                )
            # Robe
            robe = trace(
                (-6.4, -11.4),
                (-9.6, -5.0, -8.6, 0.2),
                (-3.0, 1.4, 4.6, 0.6),
                (8.2, 0.2, 8.0, -1.4),
                (7.6, -6.4, 4.4, -9.4),
                (1.2, -12.2, -1.6, -12.6),
            )
            remplir(robe, degrade(-9, 0, 8, 0, "#5ED296", vert, "#0E5A46"))
            with decoupe(robe):
                for k in range(6):
                    courbe(
                        -3.6 + 1.0 * k,
                        -11.6,
                        -5.4 + 2.2 * k,
                        -6,
                        -7.2 + 2.9 * k,
                        1,
                        rgba("#0A4638", 130),
                        0.4,
                    )
                courbe(-9.4, -1.4, -2, 0.6, 8.4, -1.6, or_, 0.8)
            for px in (4.4, 6.8):
                remplir(
                    trace(
                        (px - 1.0, -0.4),
                        (px + 0.4, -1.4, px + 2.2, 0),
                        (px + 2.2, 0.7),
                        (px - 1.0, 0.7),
                    ),
                    "#6E3E2E",
                )
            torse = trace(
                (-5.4, -19.4),
                (-3.0, -20.8, -0.6, -19.6),
                (1.6, -16.6, 0.4, -11.2),
                (-3.0, -10.0, -6.6, -11.4),
                (-7.0, -16.0, -5.4, -19.4),
            )
            # Bras du fond
            remplir(
                ruban(
                    lisser([(-0.8, -18.4), (3.6, -15.8), (8.4, -17.0)], 8),
                    (1.2, 1.1, 0.7),
                ),
                "#167A50",
            )
            ovale(8.9, -17.2, 0.85, 0.7, peau)
            remplir(torse, degrade(-6, 0, 1, 0, "#5ED296", vert))
            # Harpe
            for k in range(12):  # cordes
                t = k / 11
                bx, by = 1.9 + 5.4 * t, -18.6 + 13.4 * t
                hx, hy = 3.0 + 9.4 * t, -20.4 - 3.2 * t + 2.0 * math.sin(math.pi * t)
                ligne(bx, by, hx, hy, "#FFF6C2", 0.16)
            remplir(
                trace(
                    (0.6, -20.0),
                    (2.0, -20.6),
                    (8.8, -4.6),
                    (8.6, -2.2),
                    (5.4, -2.2),
                    (4.8, -4.8),
                ),
                degrade(1, 0, 8, 0, "#E2A24E", "#A85E2E", "#6E3626"),
            )
            console = trace(
                (0.4, -20.8),
                (3.4, -18.6, 6.6, -19.6),
                (10.0, -20.8, 12.6, -24.6),
                (15.0, -25.6, 14.8, -22.8),
                (11.0, -18.2, 6.8, -17.8),
                (3.0, -17.4, 0.6, -19.0),
            )
            remplir(console, degrade(0, -25, 0, -17, "#FFD27E", "#C27A36"))
            remplir(
                trace(
                    (12.6, -24.0),
                    (14.8, -23.8),
                    (18.6, -11.6, 9.0, -2.2),
                    (6.6, -2.2),
                    (15.4, -11.6, 12.6, -24.0),
                ),
                degrade(8, 0, 17, 0, "#A85E2E", "#F2B25E", "#8E4A2A"),
            )
            for k in range(7):
                ovale(
                    2.6 + 1.6 * k,
                    -19.3 - 0.52 * k * (k > 2) + 0.3 * (k > 2),
                    0.24,
                    0.24,
                    "#FFF6C2",
                )
            spirale(14.2, -24.6, 1.1, 1.8, 1, 90, "#8E4A2A", 0.32)
            spirale(12.6, -11.6, 0.8, 1.6, -1, 0, "#FFE8A8", 0.24)
            # Bras proche
            remplir(
                ruban(
                    lisser([(-4.0, -18.0), (-2.2, -12.8), (3.8, -13.4)], 8),
                    (1.7, 1.6, 0.9),
                ),
                degrade(-5, 0, 4, 0, "#5ED296", vert),
            )
            courbe(3.4, -14.4, 4.0, -13.4, 3.6, -12.4, or_, 0.5)
            ovale(4.8, -13.6, 1.05, 0.85, peau)
            for d in (-0.5, 0.1, 0.6):
                courbe(5.2, -13.6 + d, 6.2, -13.9 + d, 6.6, -13.2 + d, peau, 0.42)
            # Cou et tête inclinée
            remplir(
                trace(
                    (-4.0, -21.6),
                    (-1.8, -21.8),
                    (-1.6, -19.2),
                    (-3.0, -18.4),
                    (-4.6, -19.4),
                ),
                "#F2BE9E",
            )
            with repere(-2.4, -21.0, 1, 7):
                ovale(0, -3.2, 3.0, 3.35, peau)
                remplir(
                    trace(
                        (-3.1, -1.4),
                        (-4.4, -7.4, 0, -7.6),
                        (3.6, -7.6, 3.2, -3.4),
                        (2.6, -5.6, 0.6, -6.0),
                        (-1.6, -5.4, -2.0, -2.6),
                        (-2.2, 0.6, -3.8, 2.4),
                        (-3.8, 0.4, -3.1, -1.4),
                    ),
                    degrade(-4, 0, 3, 0, "#FF8E4E", roux),
                )
                for k in range(4):
                    courbe(
                        -2.8 + 0.8 * k,
                        -5.2 - 0.4 * k,
                        -1.8 + 0.9 * k,
                        -7.0,
                        -0.2 + 0.8 * k,
                        -7.0,
                        rgba("#FFC28E", 190),
                        0.24,
                    )
                for px in (-0.2, 2.0):
                    courbe(px - 0.55, -3.2, px, -2.7, px + 0.55, -3.2, "#5E2A2A", 0.34)
                    courbe(px - 0.6, -4.5, px, -4.8, px + 0.6, -4.4, "#B2482A", 0.26)
                courbe(1.0, -2.8, 1.6, -2.2, 1.0, -1.9, "#E29E7E", 0.24)
                courbe(0.1, -1.1, 1.0, -0.4, 1.8, -1.2, "#C23E4E", 0.4)
                for px in (-0.9, 2.3):
                    ovale(px, -1.8, 0.62, 0.4, rgba("#FF7E6E", 130))
                for px, py in ((-0.6, -2.2), (0.1, -1.95), (1.9, -2.2)):
                    ovale(px, py, 0.1, 0.1, "#D8825E")
                for k in range(7):  # couronne de houx
                    t = math.radians(-172 + 26 * k)
                    with repere(
                        0.2 + 3.0 * math.cos(t),
                        -4.2 + 3.2 * math.sin(t),
                        1,
                        math.degrees(t) + 90,
                    ):
                        ovale(0, 0, 0.95, 0.42, ("#2E8E4E", "#4EB26E")[k % 2])
                    ovale(
                        0.2 + 2.9 * math.cos(t + 0.2),
                        -4.2 + 3.1 * math.sin(t + 0.2),
                        0.3,
                        0.3,
                        "#E2202E",
                    )

    # 1.6 -- Lévrier irlandais -------------------------------------------------

    def levrier(x, y, e, sens):
        clair, moyen, sombre = "#E2E4EA", "#9AA0B0", "#565C74"
        alea = random.Random(12)
        with repere(x, y, e, 0, sens):
            halo(1, 0.4, 19, 1.9, "#1E4A32", 215)
            # Pattes du fond
            fond = degrade(0, -16, 0, 0, "#6E748A", "#454A62")
            remplir(
                trace(
                    (9.0, -15),
                    (13.4, -14.4),
                    (15.6, -7.4, 15.6, -1.6),
                    (17.2, -1.2, 17.2, -0.2),
                    (12.8, -0.2),
                    (12.4, -7.0, 9.0, -15),
                ),
                fond,
            )
            remplir(
                trace(
                    (-8.6, -14),
                    (-3.4, -12.6),
                    (-1.8, -8.0, -3.8, -5.4),
                    (-3.0, -3.2, -2.8, -1.4),
                    (-1.2, -1.1, -1.2, -0.2),
                    (-5.4, -0.2),
                    (-6.4, -3.0, -7.0, -5.0),
                    (-8.6, -8.4, -8.6, -14),
                ),
                fond,
            )
            # Queue
            axe = lisser(
                [(-12.4, -18.4), (-17.0, -13.4), (-17.4, -6.4), (-14.8, -3.4)], 8
            )
            remplir(
                ruban(axe, (1.5, 1.4, 1.2, 0.4)), degrade(0, -18, 0, -3, moyen, sombre)
            )
            for px, py in axe[::2]:
                for d in (-0.7, 0.3, 1.0):
                    courbe(
                        px + d,
                        py,
                        px + d - 0.6,
                        py + 1.2,
                        px + d - 0.4,
                        py + 2.6,
                        alea.choice(("#A6ACBC", moyen, "#747A92")),
                        0.34,
                    )
            corps = trace(
                (-12.8, -18.6),
                (-10.2, -22.8, -4.6, -21.8),
                (1.0, -20.6, 6.0, -22.6),
                (9.4, -25.0, 11.0, -30.4),
                (11.8, -34.4, 15.4, -34.8),
                (18.4, -35.0, 20.2, -33.0),
                (24.0, -32.2, 27.0, -30.8),
                (28.6, -29.6, 27.2, -28.2),
                (23.8, -26.2, 20.2, -26.8),
                (17.0, -26.0, 16.0, -21.4),
                (15.6, -16.4, 12.8, -13.0),
                (12.6, -7.0, 12.4, -1.8),
                (14.2, -1.3, 14.2, 0),
                (9.2, 0),
                (9.2, -7.0, 7.8, -11.4),
                (1.0, -10.0, -4.0, -13.4),
                (-3.4, -10.0, -6.2, -7.4),
                (-8.2, -4.8, -7.6, -1.6),
                (-5.8, -1.2, -5.8, 0),
                (-10.6, 0),
                (-11.6, -3.0, -11.6, -5.2),
                (-11.2, -7.4, -13.8, -10.4),
                (-16.2, -15.0, -12.8, -18.6),
            )
            remplir(corps, degrade(0, -35, 0, 0, clair, "#B8BECB", moyen, sombre))
            with decoupe(corps):
                halo(-3, -21.6, 11, 2.0, "#FFF6E2", 190)
                halo(15, -34.4, 5, 1.6, "#FFF6E2", 190)
                halo(0, -12.4, 9, 2.2, sombre, 120)
                halo(8.6, -14, 3.4, 5, sombre, 70)
            # Poil rêche, dans le sens du corps
            zones = (
                ((-12, -17), (-6, -20), (0, -18.6), (6, -20.4)),
                ((-11, -13), (-5, -16), (1, -14.6), (8, -16)),
                ((8, -20), (11, -24), (13, -29)),
                ((12, -18), (14, -22), (16, -26)),
                ((-12, -10), (-9.4, -6), (-9.4, -2)),
                ((10.4, -11), (10.8, -6), (11.0, -2)),
            )
            for k, pts in enumerate(zones):
                tons = (
                    ("#C6CAD6", "#A6ACBC", "#D2D6E0", "#9298AC")
                    if k != 4 and k != 5
                    else ("#8A90A4", "#6E748C", "#9CA2B4")
                )
                pelage(
                    list(pts),
                    2.2,
                    1.8,
                    -0.9,
                    0.9,
                    [rgba(c, 200) for c in tons],
                    0.26,
                    30 + k,
                    80,
                )
            for _ in range(nombre(40)):
                px, py = alea.uniform(12, 24), alea.uniform(-34, -28.6)
                courbe(
                    px,
                    py,
                    px - 0.6,
                    py + 0.2,
                    px - 1.3,
                    py + 0.8,
                    rgba(alea.choice(("#FFFFFF", "#B8BECB")), 170),
                    0.24,
                )
            for x1, y1, x2, y2, n in (
                (-3.8, -13.2, 7.6, -11.2, 16),
                (12.8, -13, 16, -22, 13),
                (-11.4, -5, -13.6, -11, 9),
                (9.2, -7, 9.2, -2, 6),
            ):  # franges
                for k in range(n):
                    t = k / (n - 1)
                    px, py = x1 + (x2 - x1) * t, y1 + (y2 - y1) * t
                    courbe(
                        px,
                        py - 0.4,
                        px - 0.3,
                        py + 0.8,
                        px + alea.uniform(-0.9, 0.3),
                        py + alea.uniform(1.4, 2.5),
                        alea.choice(("#A6ACBC", moyen, "#7E849A")),
                        0.36,
                    )
            for k in range(15):  # crête du dos et de la nuque
                t = k / 14
                px, py = (
                    -11 + 21 * t,
                    -21.4
                    + 1.2 * math.sin(2.6 * t * math.pi)
                    - 5.0 * max(0, t - 0.76) * 4,
                )
                courbe(
                    px,
                    py,
                    px - 0.6,
                    py - 0.8,
                    px - 1.6,
                    py - 0.7,
                    alea.choice((clair, "#CBD0DC")),
                    0.34,
                )
            # Tête : oreille, œil, truffe, barbe
            remplir(
                trace(
                    (12.6, -33.4),
                    (9.6, -33.8, 9.4, -30.6),
                    (10.6, -28.6, 12.8, -29.4),
                    (14.4, -31.2, 12.6, -33.4),
                ),
                degrade(9, 0, 14, 0, "#7E849A", "#4E546C"),
            )
            for k in range(5):
                courbe(
                    12.0 - 0.4 * k,
                    -32.6 + 0.6 * k,
                    10.6 - 0.2 * k,
                    -31.6 + 0.6 * k,
                    10.0,
                    -29.8 + 0.5 * k,
                    rgba("#C2C8D6", 190),
                    0.24,
                )
            for k in range(12):
                px = 19.8 + 0.56 * k
                courbe(
                    px,
                    -27.0 - 0.16 * k,
                    px - 0.2,
                    -25.8,
                    px - 0.9 + 0.1 * k,
                    -24.6 + 0.4 * (k % 3),
                    (clair, "#B8BECB", moyen)[k % 3],
                    0.42,
                )
            remplir(
                trace(
                    (22.4, -28.2),
                    (24.8, -28.2),
                    (25.6, -24.8, 24.2, -24.0),
                    (22.6, -24.4, 22.4, -28.2),
                ),
                degrade(0, -28, 0, -24, "#E2607E", "#FF9EAE"),
            )
            courbe(20.4, -28.6, 23.6, -27.8, 26.8, -28.8, "#2A2A3E", 0.42)
            ovale(27.3, -30.1, 1.1, 0.95, "#1E1C2A")
            ovale(27.0, -30.5, 0.34, 0.22, rgba("#FFFFFF", 200))
            ovale(18.6, -32.0, 0.95, 0.82, "#3E3A4E")
            ovale(18.7, -32.0, 0.66, 0.66, "#8E5A2E")
            ovale(18.8, -32.0, 0.38, 0.42, "#120E1A")
            ovale(18.55, -32.3, 0.18, 0.18, "#FFFFFF")
            for k in range(7):  # sourcils broussailleux
                courbe(
                    17.0 + 0.5 * k,
                    -33.6,
                    17.8 + 0.5 * k,
                    -34.2,
                    19.0 + 0.4 * k,
                    -32.9 + 0.1 * k,
                    (clair, "#CBD0DC")[k % 2],
                    0.34,
                )
            # Collier
            trait(
                trace((10.0, -27.4), (13.4, -23.6, 17.2, -25.0), ferme=False),
                "#1E8E5E",
                1.2,
            )
            ovale(14.4, -23.6, 0.95, 0.95, "#F2B83E")

    # 1.7 -- Frise et drapeau --------------------------------------------------

    def frise():
        """Entrelacs celtique à deux brins et anneaux."""
        remplir(rect(-1, 94.0, 102, 8), degrade(0, 94, 0, 100, "#0E6E4E", "#0A4A3E"))
        for y in (94.0, 99.4):
            remplir(rect(-1, y, 102, 0.45), "#F2B83E")
        p, a = 7.0, 1.45

        def brin(x1, x2, phase, c, ep):
            n = max(6, int((x2 - x1) * 3))
            pts = [
                (
                    x1 + (x2 - x1) * k / n,
                    97.0
                    + a * math.sin(math.tau * (x1 + (x2 - x1) * k / n) / p + phase),
                )
                for k in range(n + 1)
            ]
            trait(trace(pts[0], *pts[1:], ferme=False), c, ep)

        for phase, c in ((0, "#FFE29E"), (math.pi, "#F2A83E")):
            brin(-2, 102, phase, "#06362E", 1.35)
            brin(-2, 102, phase, c, 0.8)
        for k in range(16):
            x = k * p  # un croisement sur deux passe dessus
            brin(x - 0.9, x + 0.9, 0, "#06362E", 1.35)
            brin(x - 1.1, x + 1.1, 0, "#FFE29E", 0.8)
        for k in range(31):
            x = 1.75 + k * p / 2
            ovale(x, 97.0, 0.5, 0.5, "#FFFFFF" if k % 2 else "#FF9E4E")

    def drapeau():
        l, h = 22.0, 11.0
        with cadre_drapeau(l, h):
            for k, c in enumerate(("#169B62", "#FFFFFF", "#FF883E")):
                remplir(rect(k * l / 3, 0, l / 3 + 0.05, h), c)

    # 1.8 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        vallee()
        section()
        couloir()
        rayon()
        prairie()
        pierre_gravee(18.4, 91.6, 0.92)
        rougegorge(9.0, 81.4, 0.9, 1)
        harpiste(49.0, 91.4, 0.98)
        levrier(82.6, 92.4, 0.86, -1)
        frise()
        assombrir_bords("#0E2E3E", 75)
        drapeau()
    finally:
        painter.restore()
