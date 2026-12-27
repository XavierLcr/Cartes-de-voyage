################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.165 – Nigeria                                                            #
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


def draw_nigeria_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    Au pied du rocher Zuma, un cavalier du Durbar de Kano parade en grand
    apparat ; les bus jaunes de Lagos franchissent le pont Lekki-Ikoyi devant
    les tours de Victoria Island. Le masque d'ivoire de la reine Idia, chef-
    d'œuvre du royaume du Bénin, et des Costus spectabilis, fleurs nationales,
    occupent le premier plan.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (50.0, 33.0)
    HORIZON = 49.0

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

    # 1.2 -- Ciel --------------------------------------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, HORIZON + 2),
            degrade(
                0,
                0,
                0,
                HORIZON,
                "#0F5E6E",
                "#2A9A92",
                "#8FCF9E",
                "#FFE59A",
                "#FFC062",
                "#FF9A52",
            ),
        )
        sx, sy = SOLEIL
        halo(sx, sy, 48, 34, "#FFF0B0", 215)
        rayons(sx, sy, 26, 95, "#FFFFFF", 24)
        ovale(sx, sy, 6.4, 6.4, degrade(0, sy - 6, 0, sy + 6, "#FFFFF0", "#FFE88E"))
        alea = random.Random(2)
        for x, y, l, h in ((36, 12, 8, 2.4), (86, 12, 11, 3.4), (72, 24, 7, 2.0)):
            nuage(x, y, l, h, "#FFFFF4", "#FFE2A6", "#8EB8A8", alea, 24)

    def zuma():
        """Monolithe de gabbro, strié de coulures verticales."""
        alea = random.Random(6)
        contour = trace(
            (-6, 53),
            (-4, 42, -3, 33, 2, 28),
            (7, 22.6, 15, 19.6, 24, 20.4),
            (32, 21, 36.6, 25.4, 39, 32),
            (41, 38, 41.6, 46, 45, 53),
        )
        remplir(
            contour, degrade(-4, 0, 44, 0, "#3E4660", "#5E6476", "#9A8E84", "#E3B684")
        )
        with decoupe(contour):
            for _ in range(nombre(230)):
                x = alea.uniform(-4, 44)
                y1 = 19 + abs(x - 21) ** 2 * 0.014 + alea.uniform(0, 12)
                l, w = alea.uniform(6, 26), alea.uniform(0.15, 0.95)
                c = alea.choice(("#22283E", "#2E3450", "#FFE9C0", "#C9B49A", "#4A5068"))
                remplir(
                    trace(
                        (x - w / 2, y1),
                        (x - w, y1 + l * 0.6, x - w * 0.4, y1 + l),
                        (x + w * 0.4, y1 + l),
                        (x + w, y1 + l * 0.5, x + w / 2, y1),
                    ),
                    rgba(c, 62 if c[1] in "FC" else 88),
                )
            # Le « visage » de Zuma
            halo(29.6, 32.4, 2.4, 1.5, "#1A1E34", 170)
            halo(35.2, 33.4, 1.9, 1.3, "#1A1E34", 170)
            halo(32.6, 41.6, 3.0, 1.0, "#1A1E34", 160)
            halo(32.4, 37, 1.1, 2.8, "#FFF0D0", 120)
            for k in (0.2, 0.55, 0.8):
                courbe(
                    -4,
                    30 + 22 * k,
                    20,
                    27 + 22 * k,
                    44,
                    33 + 22 * k,
                    rgba("#1A1E34", 40),
                    0.5,
                )
        trait(
            trace(
                (2, 28),
                (7, 22.6, 15, 19.6, 24, 20.4),
                (32, 21, 36.6, 25.4, 39, 32),
                (41, 38, 41.6, 46, 45, 53),
                ferme=False,
            ),
            rgba("#FFF0C0", 200),
            0.3,
        )
        for i in range(30):
            x = -2 + i * 1.7
            feuillu(
                x,
                51 + alea.uniform(-0.8, 0.6),
                1.7,
                1.3,
                "#1C5A48",
                "#3A8A4E",
                "#C9D86A",
                alea,
                0.6,
            )

    # 1.3 -- Lagos -------------------------------------------------------------

    def immeuble(x, base, l, h, c1, c2, alea, coiffe=0):
        painter.fillRect(QRectF(x, base - h, l, h), degrade(x, 0, x + l, 0, c1, c2))
        if detail:
            vitres = QPainterPath()
            for i in range(max(1, int(l / 0.75))):
                for j in range(int(h / 0.95)):
                    if alea.random() < 0.82:
                        vitres.addRect(
                            QRectF(
                                x + 0.2 + i * 0.75,
                                base - h + 0.35 + j * 0.95,
                                0.42,
                                0.5,
                            )
                        )
            remplir(vitres, rgba("#FFF2B8", 170))
        if coiffe == 1:
            ligne(x + l / 2, base - h, x + l / 2, base - h - 3, c1, 0.2)
        elif coiffe == 2:
            remplir(
                trace((x, base - h), (x + l * 0.5, base - h - 1.8), (x + l, base - h)),
                c2,
            )

    def lagos():
        alea = random.Random(23)
        for tons, hs in (
            (("#7FA9A0", "#C9CBA0"), (4, 11)),
            (("#3E7480", "#A8B898"), (3, 9)),
        ):
            x = 45.0
            while x < 102:
                l = alea.uniform(1.8, 3.6)
                h = alea.uniform(*hs) * (1.25 if 62 < x < 88 else 0.7)
                immeuble(x, HORIZON + 0.6, l, h, *tons, alea, alea.choice((0, 0, 1, 2)))
                x += l + alea.uniform(-0.3, 0.5)
        remplir(
            rect(44, HORIZON, 58, 56),
            degrade(0, HORIZON, 0, 80, "#FFD98A", "#7FC4A8", "#2A8E94", "#176478"),
        )
        vagues(HORIZON + 0.8, 78, ("#FFF7CE", "#BFEFD8", "#125A70"), alea, 420, 46, 103)
        for x, y, e in ((94, 57.6, 0.9), (56.4, 61.6, 1.1)):  # pirogues de Makoko
            ovale(x, y + 0.2, 3.6 * e, 0.3 * e, rgba("#0E4A5A", 150))
            remplir(
                trace(
                    (x - 3.4 * e, y - 0.9 * e),
                    (x, y + 0.1 * e, x + 3.4 * e, y - 0.9 * e),
                    (x + 2.4 * e, y + 0.4 * e, x, y + 0.4 * e),
                    (x - 2.4 * e, y + 0.4 * e, x - 3.4 * e, y - 0.9 * e),
                ),
                "#6E3A2C",
            )
            passant(x + 1.4 * e, y - 0.2 * e, 0.75 * e, "#E8486A", "#2A3A5E", "#5A3426")
            ligne(x + 1.9 * e, y - 4.2 * e, x + 3.0 * e, y + 0.8 * e, "#5A3426", 0.12)

    def pont():
        """Pont à haubans Lekki-Ikoyi."""

        def tablier(t):
            return 43 + 60 * t, 57.6 - 5.0 * t + 0.6 * math.sin(math.pi * t)

        px, py = 70.0, 12.5
        t0 = (px - 43) / 60
        bx, by = tablier(t0)
        # Haubans
        lot = QPainterPath()
        for i in range(1, 15):
            for s in (-1, 1):
                t = t0 + s * i * 0.031
                if 0 < t < 1:
                    x, y = tablier(t)
                    lot.moveTo(px + s * 0.2, py + 3.2 + i * 0.32)
                    lot.lineTo(x, y)
        trait(lot, rgba("#FFFDF0", 225), 0.17)
        for i in range(8):  # piles
            x, y = tablier(0.03 + i * 0.135)
            if abs(x - bx) > 3:
                remplir(
                    trace(
                        (x - 0.5, y),
                        (x + 0.5, y),
                        (x + 0.4, y + 3.8),
                        (x - 0.4, y + 3.8),
                    ),
                    degrade(x - 0.5, 0, x + 0.5, 0, "#6E8C90", "#E9E2C6"),
                )
        # Pylône en Y renversé
        for s in (-1, 1):
            remplir(
                trace(
                    (px + s * 0.25 - 0.5, py + 9),
                    (px + s * 0.25 + 0.5, py + 9),
                    (bx + s * 2.6 + 0.65, by + 4.6),
                    (bx + s * 2.6 - 0.65, by + 4.6),
                ),
                degrade(px - 3, 0, px + 3, 0, "#FFFFF4", "#9DB4B0"),
            )
        remplir(
            trace(
                (px - 0.8, py + 10),
                (px - 1.0, py),
                (px - 0.35, py + 2.4),
                (px + 0.35, py + 2.4),
                (px + 1.0, py),
                (px + 0.8, py + 10),
            ),
            degrade(px - 1, 0, px + 1, 0, "#FFFFF4", "#B4C4BC"),
        )
        remplir(rect(bx - 4.2, by + 4.4, 8.4, 1.0), "#C9CBB4")
        pts = [tablier(i / 20) for i in range(21)]
        remplir(trace(*pts, *[(x, y + 1.0) for x, y in pts[::-1]]), "#5E7C80")
        trait(trace(*[(x, y - 0.1) for x, y in pts], ferme=False), "#FFF7DC", 0.3)
        # Danfos, les minibus jaunes à bande noire
        for t, e in (
            (0.1, 1.0),
            (0.23, 0.98),
            (0.4, 0.95),
            (0.62, 0.9),
            (0.72, 0.88),
            (0.9, 0.84),
        ):
            x, y = tablier(t)
            with repere(x, y - 0.2, e, -4):
                remplir(
                    trace(
                        (-1.7, 0),
                        (-1.75, -1.5),
                        (-1.5, -1.8),
                        (1.1, -1.8),
                        (1.75, -0.9),
                        (1.8, 0),
                    ),
                    "#FFC71E",
                )
                remplir(rect(-1.74, -0.72, 3.52, 0.26), "#1A1A22")
                for k in range(3):
                    remplir(rect(-1.45 + k * 0.85, -1.55, 0.65, 0.6), "#2E5A68")
                for k in (-1.0, 1.1):
                    ovale(k, 0, 0.36, 0.36, "#1A1A22")

    # 1.4 -- Cavalier du Durbar ------------------------------------------------

    def esplanade():
        alea = random.Random(8)
        sol = trace(
            (-1, 53),
            (20, 51.6, 44, 54),
            (54, 56, 58, 64),
            (64, 78, 101, 74),
            (101, 101),
            (-1, 101),
        )
        remplir(sol, degrade(0, 52, 0, 101, "#F2B463", "#D9854A", "#9A4A3A", "#5E2A34"))
        # Public et étendards
        for i in range(44 if detail else 22):
            x = -1 + i * (1.16 if detail else 2.32)
            c = alea.choice(
                (
                    "#FFFFFF",
                    "#1F8A5A",
                    "#2A5AB0",
                    "#E8486A",
                    "#FFD04A",
                    "#7A3A9E",
                    "#F28A3C",
                )
            )
            passant(
                x,
                57.0 + alea.uniform(-0.8, 1.0) + max(0, x - 40) * 0.3,
                1.0,
                c,
                mix(c, "#22203A", 0.35),
                alea.choice(("#5A3426", "#4A2A22", "#6E4230")),
                alea.choice(("#FFFFFF", "#C8322E", "#FFD04A", "#2A2A5E")),
                True,
            )
        with decoupe(sol):
            for _ in range(nombre(300)):
                x, y = alea.uniform(-1, 101), alea.uniform(61, 101)
                ovale(
                    x,
                    y,
                    alea.uniform(0.2, 1.0),
                    alea.uniform(0.1, 0.3),
                    rgba(alea.choice(("#FFD08A", "#7A3430", "#C9704A")), 110),
                )
        halo(26, 94, 24, 4.4, "#FFE0A0", 120)

    def cheval_du_durbar(x, y, e):
        with repere(x, y, e):
            halo(2, 0.8, 19, 2.0, "#3A1426", 200)
            gris = ("#8E8A9E", "#D9D6E2", "#FFFFFF")
            # Jambes, l'antérieur gauche levé
            for pts, c in (
                ([(-7.6, -10), (-9.4, -6.2), (-8.2, -3.2), (-9.0, -0.5)], gris[0]),
                ([(6.4, -10), (7.4, -6), (6.8, -3), (7.0, -0.5)], gris[0]),
                ([(-9.6, -11), (-10.4, -6.6), (-12.4, -3.4), (-12.4, -0.5)], gris[1]),
                ([(8.2, -10.4), (12.6, -9.4), (12.8, -6.6), (11.4, -4.4)], gris[1]),
            ):
                jambe = lisser(pts, 7)
                remplir(ruban(jambe, (1.7, 0.95, 0.62, 0.6)), c)
                for k in range(3):  # bracelets de laine
                    a = jambe[-8 + k]
                    ovale(a[0], a[1], 0.8, 0.42, ("#E8486A", "#FFD04A", "#1F8A5A")[k])
                xb, yb = pts[-1]
                remplir(
                    trace(
                        (xb - 0.7, yb - 0.3),
                        (xb + 0.7, yb - 0.3),
                        (xb + 1.1, yb + 0.6),
                        (xb - 0.9, yb + 0.6),
                    ),
                    "#2A2030",
                )
            # Queue
            remplir(
                trace(
                    (-11.6, -16.6),
                    (-15.4, -16, -16.2, -10, -15.0, -4.0),
                    (-13.6, -7, -12.4, -11, -11.0, -13.4),
                ),
                degrade(-16, 0, -11, 0, "#4A4256", "#9A94AA"),
            )
            corps = trace(
                (-12.0, -14.6),
                (-12.2, -18.4, -8.6, -19.4, -5.4, -18.6),
                (-1.4, -17.8, 3.0, -17.8, 5.6, -18.8),
                (8.4, -21.4, 9.8, -25.0, 11.4, -28.6),
                (12.2, -30.4, 13.4, -30.8, 14.6, -30.0),
                (16.4, -28.8, 18.8, -26.0, 20.2, -23.8),
                (20.8, -22.6, 20.0, -21.4, 18.8, -21.8),
                (17.0, -22.4, 15.6, -23.2, 14.6, -23.8),
                (14.4, -20, 13.0, -15.2, 10.4, -11.0),
                (8.6, -8.6, 5.4, -8.8, 3.0, -9.2),
                (-1.6, -9.6, -5.6, -8.6, -8.4, -9.0),
                (-10.8, -9.6, -11.8, -11.6, -12.0, -14.6),
            )
            remplir(corps, degrade(-8, -9, 6, -24, *gris))
            with decoupe(corps):
                halo(-2, -9.6, 12, 2.6, "#5E5A78", 170)
                for px, py in (
                    (-9, -13),
                    (-7.4, -15.6),
                    (-10, -16.4),
                    (-6.4, -12.4),
                    (8.8, -13),
                    (9.8, -16),
                ):  # robe pommelée
                    ovale(px, py, 0.9, 0.7, rgba("#FFFFFF", 90))
            # Crinière tressée
            for i in range(8):
                t = i / 7
                courbe(
                    11.2 - 5.2 * t,
                    -28.6 + 9.0 * t,
                    9.2 - 5.0 * t,
                    -28.4 + 9.4 * t,
                    9.0 - 5.0 * t,
                    -25.6 + 9.4 * t,
                    "#4A4256",
                    0.7,
                )
            remplir(
                trace(
                    (12.0, -29.8),
                    (12.0, -32.0, 12.8, -32.8),
                    (13.8, -31.6, 13.6, -30.2),
                ),
                gris[1],
            )

            ovale(19.7, -23.2, 0.3, 0.24, "#3A2A3A")
            # Harnachement : chanfrein brodé, plastron, caparaçon
            chanfrein = trace(
                (12.6, -30.2),
                (14.2, -30.4, 14.8, -29.8),
                (18.2, -26.0),
                (17.0, -24.6),
                (14.4, -28.0, 12.8, -28.8),
            )
            remplir(chanfrein, "#C8322E")
            for i in range(5):
                ovale(13.6 + i * 0.86, -29.3 + i * 0.95, 0.34, 0.34, "#FFD98A")
            ovale(14.0, -26.6, 0.5, 0.46, "#14101A")
            ovale(13.86, -26.74, 0.15, 0.15, "#FFFFFF")
            courbe(13.3, -27.0, 14.0, -27.5, 14.7, -26.9, "#5E5A78", 0.2)
            for i in range(6):
                ligne(
                    12.6 + 0.3 * i,
                    -30.4,
                    11.4 + 0.75 * i,
                    -33.4 - 0.5 * math.sin(i),
                    ("#FFD04A", "#E8486A", "#1F8A5A")[i % 3],
                    0.3,
                )
            trait(
                trace((13.0, -24.4), (15.0, -24.6, 16.8, -23.4), ferme=False),
                "#1F6A9E",
                0.6,
            )
            plastron = trace(
                (8.0, -21.4),
                (11.2, -20.6, 13.6, -21.0),
                (13.2, -16.6, 11.6, -13.0, 9.8, -11.0),
                (7.6, -12.6, 7.0, -17, 8.0, -21.4),
            )
            remplir(plastron, degrade(7, 0, 14, 0, "#1F5A9E", "#3FA0D8"))
            with decoupe(plastron):
                for i in range(6):
                    trait(
                        trace(
                            (6.6, -20.6 + i * 1.7),
                            (10, -19.2 + i * 1.7, 14, -20.4 + i * 1.7),
                            ferme=False,
                        ),
                        ("#FFD04A", "#FFFFFF", "#E8486A")[i % 3],
                        0.4,
                    )
            for i in range(8):
                px, py = 9.0 + 0.6 * i, -11.2 - 1.15 * i
                ligne(px, py, px + 0.5, py + 1.8, ("#E8486A", "#FFD04A")[i % 2], 0.34)
                ovale(px + 0.5, py + 1.9, 0.3, 0.4, ("#E8486A", "#FFD04A")[i % 2])
            caparacon = trace(
                (-12.2, -17.2),
                (-8, -20.4, 0, -19.2, 4.6, -18.4),
                (5.4, -14, 4.6, -10, 4.0, -7.4),
                (-1, -6.2, -8, -6.4, -11.8, -8.0),
                (-12.8, -11, -12.6, -14, -12.2, -17.2),
            )
            remplir(caparacon, degrade(-12, 0, 5, 0, "#8E1E34", "#E23A46", "#F2664A"))
            with decoupe(caparacon):
                for i in range(9):
                    for j in range(6):
                        px, py = -12 + i * 2.2 + (j % 2) * 1.1, -18 + j * 2.1
                        remplir(
                            trace(
                                (px, py - 0.85),
                                (px + 0.8, py),
                                (px, py + 0.85),
                                (px - 0.8, py),
                            ),
                            ("#FFD04A", "#FFF3DC", "#1F8A5A", "#2A5AB0")[(i + j) % 4],
                        )
                        ovale(px, py, 0.26, 0.26, "#8E1E34")
                trait(caparacon, "#FFD98A", 1.1)
            for i in range(17):
                px = -11.6 + i * 0.97
                py = -8.0 + 1.5 * math.sin(math.pi * i / 16)
                ligne(
                    px, py, px, py + 1.7, ("#FFD04A", "#1F8A5A", "#FFF3DC")[i % 3], 0.4
                )
            # Cavalier : grand boubou brodé
            boubou = trace(
                (-6.4, -11.6),
                (-7.2, -18, -5.8, -25.4, -2.6, -28.4),
                (0, -29.4, 2.6, -28.4),
                (5.4, -26, 7.4, -22.4, 9.4, -21.2),
                (8.6, -18.8, 6.0, -19.2, 4.2, -20.4),
                (5.4, -16.4, 5.4, -13, 4.6, -10.6),
                (0.6, -9.2, -3.4, -9.8, -6.4, -11.6),
            )
            remplir(boubou, degrade(-7, -12, 6, -28, "#241A6E", "#4A35B8", "#7F6AF0"))
            with decoupe(boubou):
                alea = random.Random(9)
                for _ in range(nombre(60)):
                    px, py = alea.uniform(-7, 8), alea.uniform(-28, -10)
                    remplir(
                        etoile(px, py, 0.62, 0.4, 4, alea.uniform(0, 90)),
                        "#FFFFFF" if alea.random() < 0.6 else "#FFD98A",
                    )
                for a, b in ((-4.6, -6.0), (-1.6, -2.0), (1.6, 2.2)):
                    courbe(a * 0.5, -27, a, -20, b, -10, rgba("#120A3E", 140), 0.34)
                remplir(
                    trace(
                        (-0.8, -28.8),
                        (1.8, -28.8),
                        (2.2, -20.4, 0.8, -19.4),
                        (-0.6, -20.4, -0.8, -28.8),
                    ),
                    "#FFF3DC",
                )
                for k in range(6):
                    ligne(-0.4, -27.4 + 1.2 * k, 1.7, -27.4 + 1.2 * k, "#C9962E", 0.24)
            ovale(9.4, -20.0, 0.75, 0.68, "#4A2A20")
            courbe(9.8, -20.2, 13, -21.6, 16.4, -23.6, "#8E1E34", 0.26)
            remplir(
                trace(
                    (-3.0, -11.0),
                    (-1.2, -10.6),
                    (0.2, -6.6),
                    (2.0, -5.9),
                    (1.8, -5.0),
                    (-1.6, -5.2),
                ),
                "#C9962E",
            )  # botte
            ligne(9.6, -14, 9.2, -33.6, "#6E3A2C", 0.4)  # hampe et fanion
            remplir(
                trace(
                    (9.2, -33.4),
                    (4.6, -34.4, 2.0, -32.4, -1.6, -33.6),
                    (-0.4, -31.2),
                    (2.4, -29.6, 5.6, -30.6, 9.3, -29.6),
                ),
                degrade(-1, 0, 9, 0, "#0E7A48", "#2FB06A"),
            )
            remplir(etoile(4.4, -32.0, 1.0, 0.4, 5), "#FFFFFF")
            # Visage et turban aux deux « oreilles »
            ovale(0.7, -31.0, 1.75, 2.1, "#4A2A20")
            remplir(
                trace(
                    (-1.4, -30.4),
                    (-0.6, -28.0, 2.6, -28.0, 2.9, -30.0),
                    (1.8, -29.4, 0.4, -29.4, -1.4, -30.4),
                ),
                "#FFFFFF",
            )
            turban = trace(
                (-2.0, -31.4),
                (-3.0, -34.8, -0.6, -36.4, 1.0, -36.0),
                (3.4, -35.8, 3.8, -33.0, 2.9, -31.6),
                (1.2, -32.6, -0.6, -32.6, -2.0, -31.4),
            )
            remplir(turban, degrade(-2, 0, 3, 0, "#C9C6DE", "#FFFFFF"))
            for s in (-1, 1):
                remplir(
                    trace(
                        (0.6, -35.6),
                        (0.6 + s * 0.6, -38.6, 0.6 + s * 2.6, -38.4),
                        (0.6 + s * 2.2, -36.4, 0.6 + s * 0.6, -35.2),
                    ),
                    "#F4F2FA",
                )
            for k in range(3):
                courbe(
                    -1.9 + 0.1 * k,
                    -32.4 - k,
                    0.8,
                    -34.0 - 0.8 * k,
                    3.1,
                    -32.6 - k,
                    rgba("#7A76A0", 150),
                    0.2,
                )
            for px in (0.6, 2.0):
                ovale(px, -31.4, 0.3, 0.22, "#FFFFFF")
                ovale(px + 0.08, -31.4, 0.16, 0.18, "#120A10")

    # 1.5 -- Masque de la reine Idia -------------------------------------------

    IVOIRE = ("#FFFBE8", "#F7E3B4", "#D9AE72", "#9A6A40")

    def tete_de_portugais(x, y, e, angle):
        """Petite tête barbue au chapeau rond, motif de la couronne et du col."""
        with repere(x, y, e, angle):
            ovale(0, 0, 1.15, 1.7, "#7A4E30")
            ovale(-0.08, -0.1, 0.95, 1.45, IVOIRE[1])
            remplir(
                trace((-1.35, -0.75), (-0.8, -2.1, 0.8, -2.1, 1.35, -0.75)), IVOIRE[2]
            )
            ligne(-1.35, -0.75, 1.35, -0.75, "#6E4428", 0.24)
            if detail:
                for s in (-1, 1):
                    ovale(s * 0.38, -0.25, 0.17, 0.13, "#4A2C1E")
                ligne(0, -0.2, 0, 0.35, "#A8703E", 0.16)
            remplir(
                trace(
                    (-0.86, 0.1),
                    (-0.4, 0.75, 0.4, 0.75, 0.86, 0.1),
                    (0.8, 1.2, 0.4, 1.6, 0, 1.7),
                    (-0.4, 1.6, -0.8, 1.2, -0.86, 0.1),
                ),
                "#A8703E",
            )

    def masque_idia(x, y, e):
        with repere(x, y, e):
            halo(2, 3, 21, 27, "#2A1020", 210)
            # Résille de la chevelure
            coiffe = trace(
                (-11.4, -2),
                (-12.4, -15, -7, -23.4, 0, -23.4),
                (7, -23.4, 12.4, -15, 11.4, -2),
                (9.6, -8, 6, -12.6, 0, -12.8),
                (-6, -12.6, -9.6, -8, -11.4, -2),
            )
            remplir(coiffe, degrade(-12, 0, 12, 0, "#A8743E", "#E8C084", "#8E5E38"))
            with decoupe(coiffe):
                for j in range(9):
                    for i in range(-10, 11):
                        a = math.radians(-90 + i * 9.2 + (j % 2) * 4.6)
                        k = 1.0 + 0.1 * j
                        px, py = 10.2 * k * 0.98 * math.cos(
                            a
                        ), -4.4 + 11.6 * k * math.sin(a)
                        ovale(px, py, 0.6, 0.5, "#7A4E30")
                        ovale(px - 0.08, py - 0.1, 0.42, 0.34, IVOIRE[1])
            # Couronne : têtes de Portugais et poissons-boues
            for i in range(-5, 6):
                a = math.radians(-90 + i * 15.6)
                px, py = 12.4 * math.cos(a), -6.6 + 18.4 * math.sin(a)
                if i % 2:
                    with repere(px, py, 1.25, i * 15.6):
                        for s in (-1, 1):
                            trait(
                                trace(
                                    (0, 1.2),
                                    (s * 1.2, 0.6, s * 1.0, -0.8),
                                    (s * 0.7, -1.8, s * 0.1, -1.2),
                                    ferme=False,
                                ),
                                "#6E4428",
                                0.62,
                            )
                            trait(
                                trace(
                                    (0, 1.2),
                                    (s * 1.2, 0.6, s * 1.0, -0.8),
                                    (s * 0.7, -1.8, s * 0.1, -1.2),
                                    ferme=False,
                                ),
                                IVOIRE[1],
                                0.36,
                            )
                        ovale(0, 0.4, 0.42, 0.9, IVOIRE[2])
                else:
                    tete_de_portugais(px, py, 1.45, i * 15.6)
            # Collerette ajourée
            col = trace(
                (-10.4, 5),
                (-11.0, 15, -6, 23.4, 0, 24.4),
                (6, 23.4, 11.0, 15, 10.4, 5),
                (8.6, 13, 5, 17.6, 0, 18.2),
                (-5, 17.6, -8.6, 13, -10.4, 5),
            )
            remplir(col, "#6E4428")
            for i in range(-5, 6):
                a = math.radians(90 - i * 17)
                tete_de_portugais(
                    9.0 * math.cos(a) * 1.02, 4.0 + 17.4 * math.sin(a), 1.35, -i * 17
                )
            trait(
                trace(
                    (-9.6, 5),
                    (-8.4, 13, -5, 16.8, 0, 17.4),
                    (5, 16.8, 8.4, 13, 9.6, 5),
                    ferme=False,
                ),
                IVOIRE[1],
                0.5,
            )
            # Oreilles et visage
            for s in (-1, 1):
                ovale(s * 9.9, 0.4, 1.3, 2.9, "#7A4E30")
                ovale(s * 9.8, 0.2, 0.95, 2.4, IVOIRE[1] if s < 0 else IVOIRE[2])
            visage = trace(
                (0, -13.6),
                (5.4, -13.6, 9.2, -9.4, 9.4, -2.6),
                (9.5, 3.6, 8.4, 9.6, 5.2, 13.6),
                (3.4, 15.6, 1.8, 16.4, 0, 16.4),
                (-1.8, 16.4, -3.4, 15.6, -5.2, 13.6),
                (-8.4, 9.6, -9.5, 3.6, -9.4, -2.6),
                (-9.2, -9.4, -5.4, -13.6, 0, -13.6),
            )
            remplir(visage, degrade(-9, -4, 9.6, 4, *IVOIRE))
            with decoupe(visage):
                halo(-3.4, -8.6, 5.4, 4.4, "#FFFFFF", 190)
                halo(-5.6, 5.4, 2.8, 3.6, "#FFFFFF", 160)
                halo(5.8, 5.4, 2.8, 4.0, "#B9824E", 110)
                halo(0, 16.6, 6, 2.6, "#8E5E38", 140)
                for s in (-1, 1):
                    halo(s * 4.6, 0.6, 3.8, 1.9, "#A8703E", 150)
                alea = random.Random(16)
                veines = QPainterPath()
                for _ in range(nombre(26)):
                    px, py = alea.uniform(-9, 9), alea.uniform(-13, 10)
                    veines.moveTo(px, py)
                    veines.quadTo(px + 0.3, py + 2, px, py + alea.uniform(3, 6))
                trait(veines, rgba("#B98A54", 70), 0.1)
            # Incrustations de fer et scarifications du front
            for s in (-1, 1):
                remplir(
                    trace(
                        (s * 1.2 - 0.62, -11.4),
                        (s * 1.2 + 0.62, -11.4),
                        (s * 1.3 + 0.62, -4.8),
                        (s * 1.3 - 0.62, -4.8),
                    ),
                    degrade(s * 1.2 - 0.6, 0, s * 1.2 + 0.6, 0, "#5A3A2E", "#2A1A1E"),
                )
                for k in range(3):
                    courbe(
                        s * (3.6 + k * 1.2),
                        -7.6 + 0.4 * k,
                        s * (3.9 + k * 1.2),
                        -6.2 + 0.4 * k,
                        s * (3.6 + k * 1.2),
                        -4.8 + 0.4 * k,
                        rgba("#A8703E", 190),
                        0.32,
                    )
            for s in (-1, 1):
                # Paupières lourdes, iris de fer
                trait(
                    trace(
                        (s * 1.7, -2.6),
                        (s * 3.6, -5.0, s * 6.6, -4.6, s * 8.0, -2.0),
                        ferme=False,
                    ),
                    "#8E5E38",
                    0.62,
                )
                trait(
                    trace(
                        (s * 1.8, -3.0),
                        (s * 3.6, -5.4, s * 6.6, -5.0, s * 7.9, -2.5),
                        ferme=False,
                    ),
                    IVOIRE[0],
                    0.3,
                )
                oeil_ = trace(
                    (s * 1.9, 0.9),
                    (s * 3.2, -1.7, s * 6.2, -1.7, s * 7.5, 0.5),
                    (s * 5.8, 2.1, s * 3.4, 2.1, s * 1.9, 0.9),
                )
                remplir(oeil_, "#FFF6DC")
                with decoupe(oeil_):
                    ovale(s * 4.7, 0.2, 1.65, 1.6, "#2A1A1E")
                    ovale(s * 4.7 - 0.5, -0.4, 0.4, 0.34, "#9A7A6A")
                trait(
                    trace(
                        (s * 1.7, 1.0),
                        (s * 3.2, -1.9, s * 6.2, -1.9, s * 7.7, 0.5),
                        ferme=False,
                    ),
                    "#5A3626",
                    0.56,
                )
                trait(
                    trace(
                        (s * 1.9, 0.9),
                        (s * 3.4, 2.2, s * 5.8, 2.2, s * 7.5, 0.5),
                        ferme=False,
                    ),
                    "#8E5E38",
                    0.32,
                )
            nez = trace(
                (-0.9, -3),
                (-1.2, 1, -1.8, 4, -2.9, 5.4),
                (-3.4, 6.8, -2.0, 7.7, -1.0, 7.0),
                (0, 7.7, 1.0, 7.0),
                (2.0, 7.7, 3.4, 6.8, 2.9, 5.4),
                (1.8, 4, 1.2, 1, 0.9, -3),
            )
            remplir(nez, degrade(-3, 0, 3, 0, "#FFFFF4", "#F2D9A4", "#B98450"))
            trait(
                trace(
                    (-2.9, 5.4),
                    (-3.4, 6.8, -2.0, 7.7, -1.0, 7.0),
                    (0, 7.7, 1.0, 7.0),
                    (2.0, 7.7, 3.4, 6.8, 2.9, 5.4),
                    ferme=False,
                ),
                "#8E5E38",
                0.3,
            )
            for s in (-1, 1):
                ovale(s * 1.5, 6.9, 0.55, 0.3, "#5A3626")
            haut = trace(
                (-3.9, 10.7),
                (-2.4, 9.2, -1.2, 8.8, 0, 9.5),
                (1.2, 8.8, 2.4, 9.2, 3.9, 10.7),
                (1.6, 11.3, -1.6, 11.3, -3.9, 10.7),
            )
            bas = trace(
                (-3.7, 10.9),
                (-1.6, 11.5, 1.6, 11.5, 3.7, 10.9),
                (2.2, 13.6, -2.2, 13.6, -3.7, 10.9),
            )
            remplir(haut, degrade(0, 9, 0, 11.2, "#F2D9A4", "#C08A52"))
            remplir(bas, degrade(-3, 11, 3, 13.4, "#FFF6DC", "#D9AE72"))
            courbe(-4.0, 10.7, 0, 11.7, 4.0, 10.7, "#5A3626", 0.36)
            trait(visage, rgba("#7A4E30", 200), 0.28)
            courbe(-9.2, -4, -8.4, -11.4, -2, -13.2, "#FFFFFF", 0.4)

    # 1.6 -- Costus spectabilis ------------------------------------------------

    def costus(x, y, r, angle):
        """Fleur nationale : grand labelle jaune froissé sur une rosette au ras du sol."""
        with repere(x, y, 1, angle):
            for k, c in ((1.0, "#E8A81E"), (0.9, "#FFD02E"), (0.68, "#FFE46A")):
                pts = []
                for i in range(26):
                    a = i * 2 * math.pi / 26
                    ondul = 1 + 0.07 * math.sin(a * 7) + 0.04 * math.sin(a * 11 + 1)
                    pts.append(
                        (
                            r * k * ondul * math.cos(a),
                            r * k * 0.78 * ondul * math.sin(a),
                        )
                    )
                remplir(trace(*lisser(pts + [pts[0]], 3)), c)
            if detail:
                for i in range(20):
                    a = i * 2 * math.pi / 20
                    ligne(
                        0.2 * r * math.cos(a),
                        0.16 * r * math.sin(a),
                        0.86 * r * math.cos(a),
                        0.68 * r * math.sin(a),
                        rgba("#D98A1E", 110),
                        0.12,
                    )
            ovale(0, 0.1 * r, 0.3 * r, 0.24 * r, "#D9701E")
            ovale(0, 0.16 * r, 0.18 * r, 0.14 * r, "#8E3A1E")
            remplir(
                trace(
                    (-0.12 * r, 0.12 * r),
                    (-0.2 * r, -0.3 * r, 0, -0.42 * r),
                    (0.2 * r, -0.3 * r, 0.12 * r, 0.12 * r),
                ),
                "#FFF3A8",
            )

    def parterre():
        for x, y, a, l, w in (
            (44, 98, 184, 13, 4.2),
            (44, 98, 214, 11, 4.0),
            (46, 98, -28, 13, 4.2),
            (46, 99, 8, 15, 4.4),
            (45, 98, -90, 9, 3.8),
            (62, 101, 200, 11, 3.8),
            (62, 101, -40, 12, 3.8),
            (63, 102, -96, 9, 3.6),
            (4, 101, -34, 12, 3.8),
            (3, 101, -86, 10, 3.6),
            (97, 102, 214, 12, 3.8),
            (98, 102, -100, 10, 3.6),
        ):
            feuille(
                x, y, a, l, w, ("#1F6B4A", "#2F8A54", "#17553E")[int(l) % 3], "#C9E58A"
            )
        for x, y, r, a in (
            (42.4, 96.0, 4.0, -8),
            (49.0, 98.4, 3.7, 12),
            (62, 98.6, 3.8, -4),
            (4.4, 98.0, 3.8, 10),
            (96.4, 98.6, 3.7, -12),
        ):
            costus(x, y, r, a)

    # 1.7 -- Drapeau -----------------------------------------------------------

    def drapeau():
        l, h = 21.0, 10.5
        with cadre_drapeau(l, h):
            painter.fillRect(QRectF(0, 0, l, h), QColor("#008751"))
            painter.fillRect(QRectF(l / 3, 0, l / 3, h), QColor("#FFFFFF"))

    # 1.8 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        volee(((58, 9, 0.7), (61.4, 11, 0.55), (45, 15.6, 0.6)), "#1F4A56")
        lagos()
        zuma()
        pont()
        esplanade()
        cheval_du_durbar(25, 91.6, 1.0)
        masque_idia(80, 73, 0.98)
        parterre()
        assombrir_bords("#1A0A24", 100)
        drapeau()
    finally:
        painter.restore()
