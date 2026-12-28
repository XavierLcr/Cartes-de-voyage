################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.252 – Ouzbékistan                                                        #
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


def draw_uzbekistan_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    Un dorboz, funambule de la tradition ouzbèke, traverse le Régistan de Samarcande sur une
    corde tendue entre deux minarets, un melon à chaque bout du balancier, au son des longues
    trompes karnaï. Sur la médersa Cher-Dor, les tigres au soleil ; au premier plan, plov, thé
    et melons. Frise en ikat.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (50.0, 19.0)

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

    # 1.2 -- Soir de fête au Régistan ------------------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 74),
            degrade(0, 0, 0, 72, "#4E3292", "#B24A9A", "#FF7E7E", "#FFB86E", "#FFE2A2"),
        )
        x, y = SOLEIL
        rayons(x, y, 30, 104, "#FFE8B2", 90)
        halo(x, y, 30, 28, "#FFE29E", 235)
        ovale(x, y, 14.6, 14.6, "#FFF0B2")
        ovale(x, y, 13.0, 13.0, "#FFF8D2")
        alea = random.Random(1636)
        for cx, cy, l, h in (
            (31.0, 9.0, 4.6, 2.0),
            (90.0, 10.0, 7.0, 3.2),
            (6.0, 24.0, 5.0, 2.3),
            (96.0, 32.0, 5.6, 2.5),
        ):
            nuage(cx, cy, l, h, "#FFFFFF", "#FFD2C2", "#C27EB2", alea, 22)

    def place():
        """Dallage de la place, en fuite vers le portail."""
        remplir(
            rect(-1, 70.6, 102, 30),
            degrade(0, 70.6, 0, 93, "#E2B27E", "#D2966E", "#A86658"),
        )
        for k in range(-14, 15):
            ligne(50 + 3.4 * k, 70.6, 50 + 9.6 * k, 94, rgba("#8E4E4A", 110), 0.2)
        for k in range(9):
            y = 71.4 + 0.42 * k * k * 0.72 + 0.7 * k
            ligne(-1, y, 101, y, rgba("#8E4E4A", 110), 0.2)

    def coupole(x, y, l):
        """Coupole turquoise à côtes, sur son tambour."""
        remplir(
            rect(x - 0.86 * l, y, 1.72 * l, 1.5 * l),
            degrade(x - l, 0, x + l, 0, "#F2CE96", "#D29E6E", "#A06A5E"),
        )
        remplir(rect(x - 0.9 * l, y + 0.24 * l, 1.8 * l, 0.5 * l), "#1E4E9E")
        for k in range(9):
            losange = x - 0.76 * l + 0.19 * l * k
            remplir(
                trace(
                    (losange, y + 0.28 * l),
                    (losange + 0.08 * l, y + 0.49 * l),
                    (losange, y + 0.7 * l),
                    (losange - 0.08 * l, y + 0.49 * l),
                ),
                "#FFE28E" if k % 2 else "#5EE2DE",
            )
        dome = trace(
            (x - 0.86 * l, y),
            (x - 1.16 * l, y - 0.5 * l, x - 0.84 * l, y - 0.96 * l),
            (x - 0.46 * l, y - 1.5 * l, x, y - 1.76 * l),
            (x + 0.46 * l, y - 1.5 * l, x + 0.84 * l, y - 0.96 * l),
            (x + 1.16 * l, y - 0.5 * l, x + 0.86 * l, y),
        )
        remplir(
            dome,
            degrade(x - l, 0, x + l, 0, "#8EF2E8", "#2EC2C8", "#0E8EA8", "#0E5E86"),
        )
        with decoupe(dome):
            for k in range(-4, 5):
                u = k / 4.4
                courbe(
                    x + 0.84 * u * l,
                    y,
                    x + 1.22 * u * l,
                    y - 0.9 * l,
                    x + 0.1 * u * l,
                    y - 1.72 * l,
                    rgba("#0A4E7E", 170),
                    0.07 * l,
                )
                courbe(
                    x + (0.84 * u + 0.07) * l,
                    y,
                    x + (1.22 * u + 0.08) * l,
                    y - 0.9 * l,
                    x + 0.1 * u * l,
                    y - 1.72 * l,
                    rgba("#D2FFF6", 110),
                    0.05 * l,
                )
        ligne(x, y - 1.7 * l, x, y - 2.2 * l, "#FFD23E", 0.09 * l)
        ovale(x, y - 1.92 * l, 0.1 * l, 0.1 * l, "#FFD23E")

    def minaret(x, s):
        """Minaret d'angle, briques émaillées en losanges."""
        haut, bas = 24.6, 72.0
        fut = trace((x - 2.4, haut), (x + 2.4, haut), (x + 3.0, bas), (x - 3.0, bas))
        remplir(
            fut,
            degrade(
                x - 3,
                0,
                x + 3,
                0,
                *(
                    ("#FFE2AE", "#E8B27E", "#B2745E")
                    if s < 0
                    else ("#F2CE9A", "#D29A6E", "#96584E")
                )
            ),
        )
        with decoupe(fut):
            for j in range(16):
                for k in range(-1, 2):
                    px, py = x + 2.1 * k + 1.05 * (j % 2), haut + 3.6 + 2.9 * j
                    remplir(
                        trace(
                            (px, py - 1.35),
                            (px + 0.92, py),
                            (px, py + 1.35),
                            (px - 0.92, py),
                        ),
                        ("#1E5EB2", "#1EA8BE")[j % 2],
                    )
                    remplir(
                        trace(
                            (px, py - 0.6),
                            (px + 0.4, py),
                            (px, py + 0.6),
                            (px - 0.4, py),
                        ),
                        "#FFF2CE",
                    )
            halo(x + 3.4, 50, 3.0, 40, "#5E2A4E", 110)
        for y, l, c in (
            (haut, 2.9, "#1E5EB2"),
            (haut - 1.1, 3.5, "#F2CE96"),
            (haut - 2.2, 3.9, "#1EA8BE"),
            (haut - 3.1, 3.6, "#F2CE96"),
        ):
            remplir(rect(x - l, y, 2 * l, 1.15), c)
        remplir(rect(x - 3.2, 71.0, 6.4, 1.8), "#C28A66")

    def tigre(x, y, e, sens):
        """Tigre-lion de Cher-Dor, un soleil à visage sur le dos."""
        with repere(x, y, e, 0, sens):
            for k in range(14):
                a = math.tau * k / 14
                remplir(
                    trace(
                        (
                            1.2 + 3.0 * math.cos(a - 0.17),
                            -5.6 + 3.0 * math.sin(a - 0.17),
                        ),
                        (1.2 + 4.7 * math.cos(a), -5.6 + 4.7 * math.sin(a)),
                        (
                            1.2 + 3.0 * math.cos(a + 0.17),
                            -5.6 + 3.0 * math.sin(a + 0.17),
                        ),
                    ),
                    "#FFE26E",
                )
            ovale(1.2, -5.6, 3.1, 3.1, "#FFD23E")
            ovale(1.2, -5.7, 2.1, 2.4, "#FFF2D2")
            for d in (-0.8, 0.8):
                ovale(1.2 + d, -6.2, 0.3, 0.24, "#3E1E2E")
                courbe(
                    1.2 + d - 0.6,
                    -7.0,
                    1.2 + d,
                    -7.4,
                    1.2 + d + 0.6,
                    -7.0,
                    "#3E1E2E",
                    0.22,
                )
            courbe(0.6, -4.8, 1.2, -4.4, 1.8, -4.8, "#C2383E", 0.26)
            corps = trace(
                (-8.2, -2.4),
                (-8.8, -4.6, -6.6, -4.8),
                (-4.8, -5.2, -4.2, -3.4),
                (0, -4.8, 5.4, -3.2),
                (7.4, -2.4, 7.0, -0.2),
                (9.6, 1.8, 11.4, 1.2),
                (11.4, 2.4),
                (8.4, 2.8, 5.6, 0.6),
                (2.0, 1.0, -2.0, 0.6),
                (-5.0, 2.8, -8.0, 2.6),
                (-8.2, 1.6),
                (-6.0, 1.4, -4.8, -0.4),
                (-6.4, -0.8, -8.2, -2.4),
            )
            remplir(corps, degrade(0, -5, 0, 3, "#FFC24E", "#F28E2E", "#D2621E"))
            trait(
                trace(
                    (6.6, -2.4),
                    (10.4, -3.4, 9.6, -6.0),
                    (9.0, -7.6, 10.6, -7.8),
                    ferme=False,
                ),
                "#F28E2E",
                0.9,
            )
            for k in range(7):
                courbe(
                    -3.2 + 1.5 * k,
                    -4.0 + 0.16 * abs(k - 2),
                    -2.7 + 1.5 * k,
                    -2.6,
                    -3.3 + 1.5 * k,
                    -1.2,
                    "#3E1E2E",
                    0.42,
                )
            ovale(-7.0, -3.4, 0.4, 0.42, "#FFFFFF")
            ovale(-7.1, -3.4, 0.24, 0.26, "#3E1E2E")
            ovale(-5.4, -4.7, 0.6, 0.6, "#D2621E")
            courbe(-8.4, -2.2, -7.4, -1.6, -6.6, -2.2, "#3E1E2E", 0.24)

    def cher_dor():
        """Grand portail de la médersa Cher-Dor."""
        x1, x2, y1, y2 = 31.6, 68.4, 33.0, 72.0
        # Ailes latérales
        for s in (-1, 1):
            a, b = sorted((50 + 18.0 * s, 50 + 31.0 * s))
            remplir(
                rect(a, 52.0, b - a, 20.4),
                degrade(
                    a,
                    0,
                    b,
                    0,
                    *(("#F2C896", "#D29E72") if s < 0 else ("#D29E72", "#A86E5E"))
                ),
            )
            remplir(rect(a, 51.0, b - a, 1.6), "#1E5EB2")
            for k in range(8):
                ovale(a + 0.9 + 1.6 * k, 51.8, 0.4, 0.4, "#FFE28E")
            for k in range(2):
                px = a + 3.4 + 6.0 * k
                niche = trace(
                    (px - 2.0, 71.4),
                    (px - 2.0, 60.6),
                    (px - 1.9, 57.4, px, 55.8),
                    (px + 1.9, 57.4, px + 2.0, 60.6),
                    (px + 2.0, 71.4),
                )
                trait(niche, "#1EA8BE", 0.9)
                remplir(niche, degrade(0, 56, 0, 72, "#3E2A5E", "#7E4A62"))
        remplir(
            rect(x1, y1, x2 - x1, y2 - y1 + 0.4),
            degrade(x1, 0, x2, 0, "#FFE2B2", "#EEBC86", "#C2866A"),
        )
        # Encadrement émaillé
        cadre = rect(x1 + 1.2, y1 + 1.2, x2 - x1 - 2.4, y2 - y1 - 1.2)
        remplir(cadre, "#17489A")
        for k in range(1, 12):
            for px in (x1 + 2.5, x2 - 2.5):
                py = y1 + 3.0 + 3.0 * k
                remplir(etoile(px, py, 1.1, 0.5, 8), "#FFD86E" if k % 2 else "#5EE2DE")
        for k in range(12):
            remplir(
                etoile(x1 + 2.5 + 2.89 * k, y1 + 2.6, 1.1, 0.5, 8),
                "#5EE2DE" if k % 2 else "#FFD86E",
            )
        remplir(rect(x1 + 4.0, y1 + 4.4, x2 - x1 - 8.0, y2 - y1 - 4.4), "#FFE2B2")
        tympan = rect(x1 + 4.6, y1 + 5.0, x2 - x1 - 9.2, y2 - y1 - 5.0)
        remplir(tympan, degrade(0, y1 + 5, 0, y1 + 24, "#1E5EC2", "#123E8E"))
        alea = random.Random(17)
        with decoupe(tympan):
            for _ in range(nombre(54)):  # rinceaux et fleurs
                px, py = alea.uniform(36, 64), alea.uniform(38, 56)
                courbe(px, py, px + 1.0, py - 1.4, px + 2.0, py - 0.2, "#2EA8D2", 0.26)
                corolle(
                    px,
                    py,
                    0.62,
                    5,
                    alea.uniform(0, 72),
                    alea.choice(("#FFFFFF", "#5EE2DE", "#FF9EB2")),
                    "#FFD23E",
                    0.6,
                )
        # Arc brisé
        arc = trace(
            (40.2, 72.4),
            (40.2, 57.6),
            (40.6, 51.4, 50.0, 45.4),
            (59.4, 51.4, 59.8, 57.6),
            (59.8, 72.4),
        )
        trait(arc, "#FFE2B2", 1.9)
        trait(arc, "#1EA8BE", 0.8)
        remplir(arc, degrade(0, 45, 0, 72, "#2A1E52", "#5E3462", "#A85E62"))
        with decoupe(arc):
            for j in range(4):  # voûte en nid d'abeilles
                for k in range(-4 + j // 2, 5 - j // 2):
                    px, py = 50 + (2.5 - 0.1 * j) * k + 1.2 * (j % 2), 57.6 - 2.8 * j
                    remplir(
                        trace(
                            (px - 1.2, py),
                            (px - 1.0, py - 1.9, px, py - 2.7),
                            (px + 1.0, py - 1.9, px + 1.2, py),
                        ),
                        ("#E8B27E", "#C2825E")[(k + j) % 2],
                    )
            remplir(rect(40, 58.0, 20, 1.0), "#1EA8BE")
            porte = trace(
                (45.4, 72.4),
                (45.4, 64.6),
                (45.6, 62.0, 50, 60.4),
                (54.4, 62.0, 54.6, 64.6),
                (54.6, 72.4),
            )
            trait(porte, "#FFE2B2", 1.0)
            remplir(porte, degrade(45, 0, 55, 0, "#8E5A3A", "#5E3428"))
            ligne(50, 61, 50, 72.4, "#3E1E1E", 0.3)
        tigre(41.0, 46.8, 0.52, 1)
        tigre(59.0, 46.8, 0.52, -1)
        for k in range(13):  # merlons
            remplir(rect(x1 + 0.3 + 2.86 * k, y1 - 0.9, 1.7, 1.1), "#F2CE96")

    # 1.3 -- Le funambule ------------------------------------------------------

    def corde():
        trait(
            trace(
                (21.0, 22.6), (36, 27.6, 50, 28.0), (64, 27.6, 79.0, 22.6), ferme=False
            ),
            "#5E3A2E",
            0.95,
        )
        trait(
            trace(
                (21.0, 22.4), (36, 27.4, 50, 27.8), (64, 27.4, 79.0, 22.4), ferme=False
            ),
            "#FFE2A8",
            0.4,
        )

    def melon(x, y, e):
        """Melon allongé dans son filet."""
        with repere(x, y, e):
            for d in (-1.2, 0, 1.2):
                ligne(0, -5.0, d, -2.2, "#7E4A2E", 0.24)
            corps = trace(
                (0, -2.8),
                (2.6, -2.4, 2.6, 1.0),
                (2.4, 4.4, 0, 4.8),
                (-2.4, 4.4, -2.6, 1.0),
                (-2.6, -2.4, 0, -2.8),
            )
            remplir(corps, radial(-0.8, -0.4, 5.2, "#FFF6A2", "#FFD23E", "#D2921E"))
            with decoupe(corps):
                for k in range(-2, 3):
                    courbe(
                        1.1 * k, -3, 1.9 * k, 1, 1.0 * k, 5, rgba("#7E4A2E", 170), 0.2
                    )
                for k in range(4):
                    courbe(
                        -3,
                        -1.4 + 1.6 * k,
                        0,
                        -0.6 + 1.6 * k,
                        3,
                        -1.4 + 1.6 * k,
                        rgba("#7E4A2E", 170),
                        0.2,
                    )

    def ikat_bandes(x1, x2, y1, y2, pas):
        """Rayures d'ikat aux bords flammés."""
        couleurs = ("#F2C21E", "#D2203E", "#FFFFFF", "#1E8E9E", "#7E2A8E", "#2E9E5E")
        for k in range(int((x2 - x1) / pas) + 1):
            x = x1 + pas * k
            bord = [
                (x + (0.24 * pas if j % 2 else -0.1 * pas), y1 + (y2 - y1) * j / 14)
                for j in range(15)
            ]
            remplir(
                trace(*bord, *[(px + pas, py) for px, py in bord[::-1]]),
                couleurs[k % 6],
            )

    def dorboz(x, y, e):
        """Funambule en tchapane d'ikat, calot brodé ; y : corde."""
        peau, ombre = "#E2A87E", "#B87854"
        with repere(x, y, e):
            # Balancier et melons
            trait(
                trace((-28, -11.4), (0, -15.8, 28, -11.4), ferme=False), "#7E4A2E", 0.95
            )
            trait(
                trace((-28, -11.7), (0, -16.1, 28, -11.7), ferme=False), "#F2C68E", 0.36
            )
            for s in (-1, 1):
                melon(27.4 * s, -6.6, 0.96)
            # Jambes
            for points, c in (
                ([(0.8, -9.0), (3.6, -4.6), (4.4, -0.8)], "#3E2A6E"),
                ([(-0.8, -9.0), (-1.6, -4.4), (-3.2, -0.8)], "#5E3E92"),
            ):
                remplir(ruban(lisser(points, 8), (1.7, 1.4, 1.0)), c)
            for px in (-3.2, 4.4):
                remplir(
                    trace(
                        (px - 1.0, -1.6),
                        (px + 0.8, -1.6),
                        (px + 3.0, -0.5, px + 2.4, 0.2),
                        (px - 1.2, 0.2),
                    ),
                    "#C2203E",
                )
            # Tchapane
            robe = trace(
                (-2.8, -17.8),
                (0, -18.8, 2.8, -17.8),
                (4.2, -11.6, 6.4, -5.4),
                (3.0, -4.4, 0.2, -6.2),
                (-3.0, -4.0, -6.2, -5.2),
                (-4.2, -11.6, -2.8, -17.8),
            )
            with decoupe(robe):
                ikat_bandes(-7.0, 7.0, -19.4, -3.6, 1.9)
                halo(4.6, -10, 3.4, 9, "#4E1E4E", 120)
            remplir(rect(-3.7, -12.0, 7.5, 1.8), "#C2203E")
            remplir(
                trace((0.4, -10.6), (2.4, -10.6), (3.0, -6.4), (1.2, -6.8)), "#C2203E"
            )
            # Bras tendus sur le balancier
            for s in (-1, 1):
                bras = ruban(
                    lisser([(2.2 * s, -16.8), (5.6 * s, -13.8), (8.6 * s, -13.6)], 8),
                    (1.7, 1.7, 1.5),
                )
                bras.addEllipse(QPointF(2.2 * s, -16.8), 1.7, 1.7)
                bras.setFillRule(Qt.FillRule.WindingFill)
                with decoupe(bras):
                    ikat_bandes(-10.0, 10.0, -19.4, -10.4, 1.9)
                ovale(9.2 * s, -13.9, 1.15, 1.15, peau)
            # Tête et calot
            remplir(rect(-1.0, -20.2, 2.0, 2.4), ombre)
            for s in (-1, 1):
                ovale(3.6 * s, -22.8, 0.8, 1.1, ombre)
            visage = trace(
                (-3.6, -23.6),
                (-3.6, -19.0, 0, -18.8),
                (3.6, -19.0, 3.6, -23.6),
                (3.2, -26.4, 0, -26.4),
                (-3.2, -26.4, -3.6, -23.6),
            )
            remplir(visage, degrade(-3.6, 0, 3.6, 0, "#F6C69E", peau, ombre))
            for s in (-1, 1):
                ovale(1.5 * s, -22.8, 0.62, 0.8, "#2A1620")
                ovale(1.5 * s - 0.2, -23.1, 0.2, 0.2, "#FFFFFF")
                courbe(0.8 * s, -24.2, 1.6 * s, -24.8, 2.5 * s, -24.1, "#2A1620", 0.4)
                ovale(2.4 * s, -21.4, 0.7, 0.46, rgba("#FF6E5E", 120))
            courbe(-1.3, -21.0, 0, -19.6, 1.3, -21.0, "#8E2A2E", 0.4)
            calot = trace(
                (-3.9, -24.4),
                (-3.7, -28.4),
                (0, -29.6),
                (3.7, -28.4),
                (3.9, -24.4),
                (0, -25.6, -3.9, -24.4),
            )
            remplir(calot, degrade(-4, 0, 4, 0, "#2E2A3E", "#1E1828"))
            ligne(0, -29.4, 0, -25.4, "#5E566E", 0.2)
            for px in (-2.0, 2.0):
                remplir(
                    trace(
                        (px, -28.0), (px + 0.9, -26.9), (px, -25.8), (px - 0.9, -26.9)
                    ),
                    "#FFFFFF",
                )
                ovale(px, -26.9, 0.3, 0.3, "#1E1828")

    # 1.4 -- Musiciens et festin -----------------------------------------------

    def karnai(x, y, e, sens):
        """Joueur de karnaï, trompe de cuivre dressée ; y : pieds."""
        peau, ombre = "#D69A70", "#A86A4A"
        c1, c2 = ("#1E6EB2", "#134A8E") if sens > 0 else ("#1E9E7E", "#0E6E5E")
        with repere(x, y, e, 0, sens):
            halo(0, 0.4, 8, 1.2, "#5E2A3E", 210)
            for px in (-1.8, 2.0):
                remplir(rect(px - 1.4, -7.0, 2.8, 6.0), "#2E2440")
                remplir(
                    trace(
                        (px - 1.5, -2.4),
                        (px + 1.5, -2.4),
                        (px + 3.6, -1.0, px + 3.2, 0),
                        (px - 1.5, 0),
                    ),
                    "#3E1E1E",
                )
            robe = trace(
                (-4.0, -24.0),
                (0, -25.8, 3.8, -24.0),
                (5.4, -14.0, 6.0, -5.0),
                (0, -3.4, -6.2, -5.0),
                (-5.8, -14.0, -4.0, -24.0),
            )
            remplir(robe, degrade(-6, 0, 6, 0, mix(c1, "#FFFFFF", 0.25), c1, c2))
            with decoupe(robe):
                for k in range(5):
                    courbe(
                        -3.2 + 1.7 * k,
                        -24,
                        -4.2 + 2.1 * k,
                        -14,
                        -4.8 + 2.4 * k,
                        -4,
                        rgba("#FFFFFF", 90),
                        0.3,
                    )
                trait(
                    trace((0.6, -25), (1.6, -14, 1.4, -3), ferme=False), "#FFD23E", 1.1
                )
                trait(
                    trace((-7, -5.4), (0, -3.6, 7, -5.4), ferme=False), "#FFD23E", 1.1
                )
            remplir(
                trace(
                    (-5.4, -15.6),
                    (0, -14.4, 5.2, -15.6),
                    (5.4, -13.4),
                    (0, -12.2, -5.6, -13.4),
                ),
                "#E2383E",
            )
            # Trompe
            with repere(5.2, -27.8, 1, 13):
                tube = trace((-0.45, 0), (-0.75, -30.0), (0.75, -30.0), (0.45, 0))
                remplir(tube, degrade(-0.8, 0, 0.8, 0, "#FFF2A2", "#FFC92E", "#B2701E"))
                for yy in (-6.0, -13.0, -20.0, -27.0):
                    remplir(
                        rect(-1.0, yy, 2.0, 0.9),
                        degrade(-1, 0, 1, 0, "#FFF6C2", "#E2A21E", "#8E521E"),
                    )
                pavillon = trace(
                    (-0.75, -29.6),
                    (-0.9, -34.6, -3.7, -37.2),
                    (3.7, -37.2),
                    (0.9, -34.6, 0.75, -29.6),
                )
                remplir(
                    pavillon,
                    degrade(
                        -3.6, 0, 3.6, 0, "#FFF6B2", "#FFC92E", "#E2921E", "#A2601E"
                    ),
                )
                ovale(0, -37.2, 3.7, 1.05, "#FFE27E")
                ovale(0, -37.2, 2.9, 0.72, "#8E4E1E")
                remplir(
                    trace(
                        (-0.5, -9), (-4.6, -7.6, -4.4, -3.2), (-2.6, -4.6, -0.5, -4.0)
                    ),
                    "#E2383E",
                )
            # Tête : joues gonflées, calot
            remplir(rect(-1.4, -27.2, 2.8, 3.0), ombre)
            visage = trace(
                (-4.0, -30.6),
                (-4.0, -26.4, -1.0, -26.0),
                (2.0, -25.6, 3.6, -27.4),
                (4.6, -28.6),
                (4.4, -30.0),
                (4.6, -33.6, 0.4, -33.8),
                (-3.8, -33.8, -4.0, -30.6),
            )
            remplir(visage, degrade(-4, 0, 4.4, 0, ombre, peau, "#F2C29A"))
            ovale(1.6, -28.4, 1.9, 1.7, "#EEB088")
            ovale(1.6, -28.2, 1.2, 0.9, rgba("#FF6E5E", 130))
            ovale(-2.6, -30.0, 0.9, 1.3, ombre)
            courbe(1.0, -31.2, 2.0, -30.5, 3.2, -31.2, "#2A1620", 0.46)
            courbe(0.8, -32.4, 2.0, -33.0, 3.4, -32.3, "#2A1620", 0.42)
            remplir(
                trace(
                    (-0.6, -27.0),
                    (1.4, -26.4, 3.4, -27.2),
                    (2.6, -24.6, 0.6, -24.4),
                    (-0.8, -25.0, -0.6, -27.0),
                ),
                "#F2F2F6" if sens < 0 else "#3E2A2A",
            )
            calot = trace(
                (-4.4, -31.6),
                (-4.0, -36.0),
                (0.2, -37.2),
                (4.4, -36.0),
                (4.8, -31.8),
                (0.2, -33.2, -4.4, -31.6),
            )
            remplir(calot, degrade(-4, 0, 5, 0, "#1E1828", "#3E3650"))
            for px in (-1.9, 2.3):
                remplir(
                    trace(
                        (px, -35.8), (px + 1.0, -34.4), (px, -33.2), (px - 1.0, -34.4)
                    ),
                    "#FFFFFF",
                )
            # Bras
            for points, c in (
                ([(-2.8, -22.4), (4.6, -20.6), (6.6, -25.6)], c2),
                ([(-2.6, -22.0), (6.6, -23.4), (7.4, -33.0)], c1),
            ):
                bras = ruban(lisser(points, 9), (2.0, 1.8, 1.4))
                bras.addEllipse(QPointF(*points[0]), 2.0, 2.0)
                bras.setFillRule(Qt.FillRule.WindingFill)
                remplir(bras, c)
                ovale(points[-1][0], points[-1][1] - 0.6, 1.35, 1.35, "#F2C29A")

    def festin():
        """Nappe brodée : plov, théière, pains et melons."""
        halo(50, 90.6, 28, 2.6, "#5E2A3E", 210)
        nappe = trace((29.6, 81.0), (70.4, 81.0), (76.6, 91.6), (50, 93.4, 23.4, 91.6))
        remplir(nappe, degrade(0, 81, 0, 93, "#C2203E", "#8E1236"))
        with decoupe(nappe):
            for k in range(10):
                ovale(24 + 5.8 * k, 90.8, 2.0, 1.1, "#FFF2CE")
                ovale(24 + 5.8 * k, 90.8, 1.2, 0.66, "#1E6EB2" if k % 2 else "#F2A21E")
        # Plov
        ovale(50, 86.6, 11.6, 3.4, "#0E3E8E")
        ovale(50, 86.0, 11.4, 3.2, "#FFFFFF")
        trait(trace((39.4, 86.0), (50, 92.0, 60.6, 86.0), ferme=False), "#1E5EC2", 0.6)
        alea = random.Random(40)
        riz = trace(
            (40.6, 85.8),
            (43.6, 78.8, 50, 78.2),
            (56.4, 78.8, 59.4, 85.8),
            (50, 89.2, 40.6, 85.8),
        )
        remplir(riz, degrade(0, 78, 0, 88, "#FFE8A2", "#F2BE4E", "#D28E2E"))
        with decoupe(riz):
            for _ in range(nombre(230)):
                px, py, a = (
                    alea.uniform(40, 60),
                    alea.uniform(78, 88),
                    alea.uniform(0, math.pi),
                )
                ligne(
                    px,
                    py,
                    px + 0.8 * math.cos(a),
                    py + 0.5 * math.sin(a),
                    alea.choice(
                        ("#FFFBE2", "#FFE8A2", "#FF8E2E", "#F26E1E", "#FFD26E")
                    ),
                    0.32,
                )
        for px, py in ((47.0, 80.2), (50.4, 79.0), (53.4, 80.6), (49.6, 81.6)):
            ovale(
                px, py, 1.6, 1.15, degrade(0, py - 1, 0, py + 1, "#A85E36", "#6E3420")
            )
        ovale(51.8, 79.0, 1.1, 1.25, "#FFF6EA")
        # Théière bleue à fleurs de coton
        trait(
            trace((29.6, 84.0), (26.4, 82.4, 27.4, 87.4), ferme=False), "#123E8E", 0.9
        )
        remplir(
            trace(
                (37.4, 86.6),
                (40.2, 84.8, 40.0, 81.6),
                (41.0, 81.4),
                (41.4, 86.0, 37.4, 88.6),
            ),
            "#123E8E",
        )
        ovale(
            33.6,
            85.8,
            4.6,
            4.0,
            radial(32.0, 84.0, 6.6, "#5E9EF2", "#1E4EB2", "#0E2A72"),
        )
        ovale(33.6, 82.0, 2.2, 0.7, "#FFD23E")
        ovale(33.6, 81.3, 1.7, 0.9, "#1E4EB2")
        ovale(33.6, 80.4, 0.6, 0.6, "#FFD23E")
        corolle(33.6, 86.0, 2.3, 5, -90, "#FFFFFF", "#FFFFFF", 0.62)
        ovale(33.6, 86.0, 0.6, 0.6, "#FFD23E")
        # Melon ouvert et pains
        with repere(69.4, 84.6, 1, -7):
            corps = trace(
                (-8.4, 0),
                (-7.6, -4.6, 0, -4.7),
                (7.8, -4.6, 8.6, -0.2),
                (7.8, 4.4, 0, 4.5),
                (-7.6, 4.4, -8.4, 0),
            )
            remplir(corps, radial(-2, -2.4, 11, "#FFF6A2", "#FFD23E", "#C2821E"))
            with decoupe(corps):
                for k in range(-9, 10):
                    for d in (-1, 1):
                        courbe(
                            1.3 * k - 1.6 * d,
                            -5,
                            1.3 * k,
                            0,
                            1.3 * k + 1.6 * d,
                            5,
                            rgba("#A2621E", 130),
                            0.2,
                        )
            trait(
                trace((8.4, -0.2), (10.0, -0.8, 10.4, -2.2), ferme=False),
                "#6E7E3E",
                0.8,
            )
        tranche = trace(
            (59.0, 86.6), (63.0, 94.0, 72.0, 88.4), (65.6, 89.8, 59.0, 86.6)
        )
        remplir(tranche, "#FFD23E")
        remplir(
            trace((59.6, 86.9), (63.6, 92.4, 71.2, 88.6), (65.6, 89.9, 59.6, 86.9)),
            "#FFF6E2",
        )

    def frise():
        """Ikat aux losanges flammés."""
        remplir(rect(-1, 93.2, 102, 8), "#7E1E5E")
        couleurs = (
            ("#F2C21E", "#1E8E9E", "#FFFFFF"),
            ("#FFFFFF", "#D2203E", "#F2C21E"),
            ("#2EB27E", "#4E2A8E", "#FFD86E"),
        )
        for k in range(14):
            x = 1.6 + 7.4 * k
            for q, c in zip((1.0, 0.66, 0.3), couleurs[k % 3]):
                pts = []
                for i in range(24):
                    a = math.tau * i / 24
                    m = (
                        q
                        * (1.0 if i % 2 else 0.8)
                        / (abs(math.cos(a)) ** 1.2 + abs(math.sin(a)) ** 1.2)
                    )
                    pts.append(
                        (x + 3.5 * m * math.cos(a), 97.0 + 3.0 * m * math.sin(a))
                    )
                remplir(trace(*pts), c)
        remplir(rect(-1, 92.9, 102, 0.9), "#F2C21E")

    def drapeau():
        """Bleu, blanc, vert, croissant et douze étoiles."""
        l, h = 21.6, 10.8
        with cadre_drapeau(l, h):
            for k, c in enumerate(("#3081F7", "#FFFFFF", "#308738")):
                remplir(rect(0, k * h / 3, l, h / 3 + 0.05), c)
            for y in (0.33, 0.67):
                remplir(rect(0, y * h - 0.12, l, 0.24), "#EE162E")
            ovale(0.142 * l, 0.16 * h, 0.118 * h, 0.118 * h, "#FFFFFF")
            ovale(0.162 * l, 0.16 * h, 0.118 * h, 0.118 * h, "#3081F7")
            for j, n in enumerate((3, 4, 5)):
                for k in range(n):
                    remplir(
                        etoile(
                            (0.367 - 0.0478 * k) * l, (0.064 + 0.096 * j) * h, 0.026 * h
                        ),
                        "#FFFFFF",
                    )

    # 1.5 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        coupole(27.6, 48.6, 4.6)
        coupole(72.4, 48.6, 4.6)
        place()
        cher_dor()
        minaret(18.4, -1)
        minaret(81.6, 1)
        corde()
        dorboz(50.0, 27.8, 0.84)
        karnai(9.0, 90.4, 0.98, 1)
        karnai(91.0, 90.4, 0.98, -1)
        festin()
        assombrir_bords("#3E1E5E", 80)
        frise()
        drapeau()
    finally:
        painter.restore()
