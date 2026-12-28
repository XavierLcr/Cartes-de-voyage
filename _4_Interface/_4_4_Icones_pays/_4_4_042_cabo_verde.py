################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.042 – Cap-Vert                                                           #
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


def draw_cabo_verde_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    Une chanteuse de morna, pieds nus sur le sable, émeut jusqu'aux larmes une tortue caouanne venue
    pondre. Les tortues pleurent pour de bon, afin de se débarrasser du sel. Derrière, le Pico do Fogo
    fume dans le couchant, le cavaquinho accompagne, les nouveau-nés reprennent en chœur ; frise de
    pano de terra, le pagne tissé des îles.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (45.0, 42.0)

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

    # 1.2 -- Couchant sur Fogo -------------------------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 60),
            degrade(0, 0, 0, 54, "#3E2A7E", "#8E3E9E", "#E25E86", "#FF9A5E", "#FFDC8E"),
        )
        x, y = SOLEIL
        etoiles(40, 22, random.Random(5))
        rayons(x, y, 24, 110, "#FFE2A2", 52)
        halo(x, y, 30, 27, "#FFE27E", 235)
        ovale(x, y, 7.6, 7.6, degrade(0, 34, 0, 50, "#FFFBD2", "#FFD25E"))
        alea = random.Random(1975)
        for cx, cy, l, h in (
            (36.0, 26.0, 9.0, 2.6),
            (60.0, 33.0, 8.0, 2.0),
            (12.0, 36.0, 9.0, 2.4),
        ):
            nuage(cx, cy, l, h, "#FFE2B2", "#FF9E8E", "#7E3E8E", alea, 20)

    def fogo():
        """Le volcan de l'île de Fogo, presque trois kilomètres de haut."""
        alea = random.Random(2829)
        for k in range(9):  # panache
            t = k / 8
            halo(
                83.4 + 9 * t,
                16.4 - 12.6 * t,
                3.0 + 4.4 * t,
                2.4 + 3.0 * t,
                "#FFC2AE" if k % 2 else "#C27EB2",
                150 - 60 * t,
            )
        cone = trace(
            (50, 51),
            (66, 44, 78.6, 19.6),
            (80.4, 18.4, 82.6, 19.4),
            (85.0, 18.6, 87.0, 20.0),
            (95, 36, 104, 42),
            (104, 53),
            (50, 53),
        )
        remplir(cone, degrade(56, 40, 102, 34, "#B2446E", "#6E2E72", "#3E1E5A"))
        with decoupe(cone):
            for _ in range(26):  # ravines
                a = alea.uniform(-1.05, 1.0)
                r1, r2 = alea.uniform(3, 12), alea.uniform(16, 38)
                x1, x2 = 82.6 + r1 * math.sin(a) * 0.9, 82.6 + r2 * math.sin(a) * 1.2
                remplir(
                    trace((x1, 19 + r1), (x2 - 0.9, 19 + r2), (x2 + 0.6, 19 + r2)),
                    rgba("#FF9E7E" if a < -0.1 else "#2A1446", 74),
                )
            remplir(
                rect(48, 43, 58, 10),
                degrade(0, 43, 0, 52, rgba("#FFAE7E", 0), rgba("#FFAE7E", 130)),
            )
        ovale(82.8, 19.6, 3.8, 0.8, "#FF7E3E")
        ovale(82.8, 19.9, 3.0, 0.5, "#FFE27E")

    def ville():
        """Façades pastel de Mindelo."""
        remplir(trace((60, 53), (78, 49.6, 101, 50.4), (101, 55), (60, 55)), "#5E2E5E")
        for x, l, h, c in (
            (79.4, 4.4, 4.6, "#FFB27E"),
            (83.6, 5.0, 6.0, "#7EBEC2"),
            (88.6, 4.6, 5.0, "#FF8E9E"),
            (93.0, 5.2, 6.6, "#FFD27E"),
            (98.0, 4.6, 5.4, "#A28EDC"),
        ):
            remplir(
                rect(x, 53.4 - h, l, h),
                degrade(
                    x, 0, x + l, 0, mix(c, "#FFE2A2", 0.3), mix(c, "#5E2E6E", 0.34)
                ),
            )
            remplir(rect(x - 0.2, 53.0 - h, l + 0.4, 0.6), "#FFF2D6")
            for k in range(2):
                for py in (51.0, 48.6):
                    if py > 54.6 - h:
                        remplir(rect(x + 0.8 + 1.8 * k, py, 0.9, 1.3), "#FFE68E")

    def mer():
        alea = random.Random(1460)
        remplir(
            rect(-1, 51.0, 102, 24),
            degrade(0, 51, 0, 68, "#FFB26E", "#D2607E", "#5E3E8E", "#2E3E86"),
        )
        vagues(51.6, 70, ("#FFE2B2", "#5E2E7E", "#FF9E8E"), alea, 210)
        reflets(45, 52, 68, ("#FFFBD2", "#FFD27E"), alea, 60, 10)

    def plage():
        alea = random.Random(12)
        sable = trace(
            (-1, 66.0),
            (16, 62.4, 36, 65.0),
            (58, 68.0, 78, 64.6),
            (90, 62.8, 101, 64.4),
            (101, 95),
            (-1, 95),
        )
        trait(
            trace(
                (-1, 65.4),
                (16, 61.8, 36, 64.4),
                (58, 67.4, 78, 64.0),
                (90, 62.2, 101, 63.8),
                ferme=False,
            ),
            "#FFF2E2",
            1.5,
        )
        remplir(sable, degrade(0, 63, 0, 94, "#FFCE96", "#EE9E7E", "#B25E72"))
        with decoupe(sable):
            halo(45, 65, 26, 9, "#FFF2B2", 170)
            for _ in range(nombre(260)):
                r = alea.uniform(0.08, 0.24)
                ovale(
                    alea.uniform(0, 100),
                    alea.uniform(64, 93),
                    r,
                    0.7 * r,
                    rgba(alea.choice(("#FFF2D2", "#9E4E66", "#FFD2A2")), 150),
                )

    # 1.3 -- Le concert --------------------------------------------------------

    def membre(points, largeurs, couleur):
        """Bras ou jambe, articulation arrondie."""
        p = ruban(lisser(points, 8), largeurs)
        p.addEllipse(QPointF(*points[0]), largeurs[0], largeurs[0])
        p.setFillRule(Qt.FillRule.WindingFill)
        remplir(p, couleur)

    def barque(x, y, e):
        """Barque de pêche, tirée au sec."""
        with repere(x, y, e):
            ovale(0, 5.6, 17, 1.6, rgba("#5E2E4E", 110))
            coque = trace(
                (-19.0, -5.6),
                (-12, -2.0, 0, -1.8),
                (12, -2.0, 18.0, -6.0),
                (15.4, 3.0, 9.0, 5.6),
                (-10.0, 5.6),
                (-16.4, 2.6, -19.0, -5.6),
            )
            remplir(coque, "#2E7EC2")
            with decoupe(coque):
                remplir(
                    trace(
                        (-20, -6),
                        (-12, -2.0, 0, -1.8),
                        (12, -2.0, 19, -6.4),
                        (19, -3.0),
                        (12, 0.6, 0, 0.8),
                        (-12, 0.6, -20, -3.2),
                    ),
                    "#FFD23E",
                )
                remplir(rect(-20, 3.8, 40, 3), "#E24E4E")
                painter.fillRect(
                    QRectF(-20, -8, 40, 16),
                    degrade(-19, 0, 18, 0, rgba("#5E1E6E", 110), rgba("#FFE2A2", 60)),
                )
            trait(
                trace(
                    (-19.0, -5.6),
                    (-12, -2.0, 0, -1.8),
                    (12, -2.0, 18.0, -6.0),
                    ferme=False,
                ),
                "#FFF6E2",
                0.7,
            )

    def musicien(x, y, e):
        """Assis sur le plat-bord, au cavaquinho."""
        peau, ombre, clair = "#8E5A42", "#5E3432", "#C28860"
        with repere(x, y, e):
            for px, q in ((-2.2, -1), (2.0, 1)):
                membre(
                    [(px, -1.4), (px + 1.6 * q + 1.4, 2.0), (px + 1.2 * q + 1.0, 8.0)],
                    (1.8, 1.5, 1.1),
                    "#F2DCC2",
                )
                ovale(px + 1.2 * q + 1.9, 8.6, 1.6, 0.7, peau)
            membre(
                [(-3.0, -10.6), (-5.4, -6.4), (-0.6, -4.2)], (1.4, 1.2, 0.8), "#B2324E"
            )
            remplir(
                trace(
                    (-3.8, -0.4),
                    (-4.4, -10.0, -1.6, -12.4),
                    (2.0, -13.0, 3.6, -11.0),
                    (4.6, -6, 3.8, -0.4),
                ),
                degrade(-4, 0, 4, 0, "#B2324E", "#FF6E5E"),
            )
            with repere(0.6, -5.0, 1, -24):
                ovale(-2.4, 0, 2.9, 2.6, degrade(-5, 0, 3, 0, "#8E4A2A", "#F2A24E"))
                ovale(1.0, 0, 2.1, 2.0, "#F2A24E")
                ovale(-0.6, 0, 0.8, 0.8, "#4E2222")
                remplir(rect(2.4, -0.45, 7.6, 0.9), "#5E3224")
                remplir(rect(9.6, -0.8, 1.9, 1.6), "#8E4A2A")
                for k in (-0.2, 0.2):
                    ligne(-3.8, k, 10.0, k, rgba("#FFF6E2", 200), 0.1)
            membre([(3.0, -10.4), (6.6, -7.0), (8.6, -9.0)], (1.4, 1.1, 0.8), "#FF7E5E")
            ovale(8.6, -9.2, 0.9, 0.9, clair)
            ovale(-0.4, -4.2, 0.95, 0.9, peau)
            remplir(ruban([(0.4, -12.0), (0.8, -14.2)], (1.0, 0.9)), ombre)
            ovale(1.0, -15.8, 2.5, 2.7, degrade(-1.5, 0, 3.6, 0, ombre, peau, clair))
            for px in (1.4, 2.9):
                courbe(px - 0.5, -15.8, px, -15.3, px + 0.5, -15.8, "#1E1220", 0.3)
            courbe(0.8, -14.6, 1.8, -13.7, 2.9, -14.6, "#FFFFFF", 0.5)
            ovale(0.8, -17.4, 4.2, 0.9, "#E2B86E")
            remplir(
                trace(
                    (-1.6, -17.4), (-1.4, -20.4, 1.0, -20.2), (3.2, -20.2, 3.4, -17.4)
                ),
                "#FFE2A2",
            )
            ligne(-1.5, -17.8, 3.3, -17.8, "#2E5EA2", 0.7)

    def tortue():
        """Caouanne en larmes, tournée vers la droite."""
        peau, claire, brune = "#E2A85E", "#FFDCA2", "#9E5E3A"
        ovale(0, 0.4, 27, 2.6, rgba("#5E2E4E", 120))
        # Nageoires du fond et arrière
        remplir(
            trace((9.0, -5.0), (17.0, -4.6, 23.6, -0.4), (18.0, 1.4, 8.0, -1.0)),
            "#B27A4A",
        )
        remplir(
            trace((-15.0, -5.6), (-22.0, -5.0, -27.0, -0.6), (-22.0, 1.6, -14.0, -0.6)),
            degrade(-27, 0, -14, 0, brune, peau),
        )
        # Cou et tête
        remplir(
            ruban(
                lisser([(9.0, -8.0), (16.0, -12.0), (20.6, -18.6)], 8), (5.0, 4.6, 4.0)
            ),
            degrade(9, -4, 18, -20, brune, peau),
        )
        tete = trace(
            *lisser(
                [
                    (16.0, -17.0),
                    (16.4, -23.4),
                    (21.0, -28.0),
                    (27.4, -28.4),
                    (32.0, -25.0),
                    (34.6, -20.6),
                    (33.4, -17.6),
                    (30.0, -16.4),
                    (24.0, -13.4),
                    (18.6, -13.6),
                    (16.0, -17.0),
                ],
                8,
            )
        )
        remplir(tete, degrade(18, -28, 26, -13, brune, peau, claire))
        with decoupe(tete):
            for px, py, rx, ry in (
                (18.6, -25.2, 2.0, 1.7),
                (22.0, -27.2, 2.2, 1.5),
                (26.4, -27.6, 2.2, 1.4),
                (17.6, -21.2, 1.7, 1.7),
                (30.6, -25.4, 1.6, 1.3),
            ):
                ovale(px, py, rx, ry, rgba("#7E3E2E", 170))
        # Gros chagrin
        remplir(
            trace(
                (23.4, -16.8),
                (26.6, -19.0, 30.4, -17.6),
                (29.4, -14.2, 26.4, -14.6),
                (24.2, -15.0, 23.4, -16.8),
            ),
            "#7E2238",
        )
        ovale(27.0, -15.5, 1.5, 0.8, "#FF8E8E")
        ovale(26.0, -22.0, 3.2, 3.4, "#FFFFFF")
        ovale(26.8, -22.4, 2.1, 2.4, "#1E1226")
        ovale(27.6, -23.5, 0.8, 0.85, "#FFFFFF")
        ovale(26.1, -21.4, 0.45, 0.5, "#FFFFFF")
        trait(
            trace((22.8, -25.0), (24.2, -27.2, 27.6, -27.6), ferme=False),
            "#6E3426",
            0.8,
        )
        larmes = QPainterPath()
        for pts in (
            ((23.6, -19.8), (21.8, -17.0), (22.0, -13.0), (21.0, -8.4)),
            ((26.4, -18.4), (25.6, -14.6), (25.8, -10.6), (25.0, -5.0)),
        ):
            larmes.addPath(ruban(lisser(list(pts), 6), (0.5, 0.9, 1.0, 1.2)))
        for px, py, r in (
            (20.8, -8.0, 1.5),
            (24.9, -4.6, 1.6),
            (31.6, -14.0, 1.0),
            (33.6, -11.0, 1.2),
            (30.6, -8.6, 1.1),
            (18.0, -11.4, 1.0),
        ):
            larmes.addEllipse(QPointF(px, py), r, 1.15 * r)
        larmes.setFillRule(Qt.FillRule.WindingFill)
        remplir(larmes, degrade(0, -20, 0, -3, "#D2FBFF", "#6ED2FF"))
        ovale(25.4, 0.2, 6.4, 1.2, "#6ED2FF")
        ovale(24.0, -0.1, 3.0, 0.5, "#E2FBFF")
        # Plastron et carapace
        remplir(
            trace(
                (-18.0, -6.0),
                (14.0, -6.6),
                (12.0, -0.8, 0, 0.2),
                (-12.0, 0.2, -18.0, -6.0),
            ),
            degrade(0, -6, 0, 0, claire, "#C2824E"),
        )
        dos = trace(
            *lisser(
                [
                    (-21.6, -4.6),
                    (-19.0, -11.6),
                    (-11.0, -18.4),
                    (0.0, -20.6),
                    (9.4, -17.4),
                    (15.4, -10.6),
                    (16.0, -5.6),
                    (4.0, -4.2),
                    (-10.0, -3.6),
                    (-21.6, -4.6),
                ],
                8,
            )
        )
        remplir(dos, degrade(-14, -4, 8, -20, "#5E2636", "#A8503A", "#F29A5E"))
        with decoupe(dos):
            joints = QPainterPath()
            haut = ((-15.6, -13.4), (-8.4, -15.6), (0.2, -16.4), (8.2, -13.6))
            for (xa, ya), (xb, yb) in zip(haut, haut[1:]):
                joints.moveTo(xa, ya)
                joints.lineTo(xb, yb)
            for (xa, ya), xb, yb in (
                (haut[0], -17.0, -7.6),
                (haut[1], -8.8, -7.0),
                (haut[2], 1.2, -7.4),
                (haut[3], 9.6, -8.2),
                (haut[1], -10.6, -21),
                (haut[2], 0.6, -23),
                (haut[3], 11.0, -19),
            ):
                joints.moveTo(xa, ya)
                joints.lineTo(xb, yb)
            trait(joints, rgba("#4E1E2E", 190), 0.6)
            trait(
                trace(
                    (-22, -8.0), (-8, -6.6, 2, -7.2), (10, -7.8, 17, -8.6), ferme=False
                ),
                rgba("#4E1E2E", 190),
                0.6,
            )
            for k in range(10):
                ligne(
                    -18 + 3.6 * k,
                    -7.4 - 0.1 * k,
                    -19 + 3.8 * k,
                    -3.0,
                    rgba("#4E1E2E", 150),
                    0.4,
                )
            halo(4, -18, 11, 4, "#FFE2A2", 170)
        # Nageoire proche et mouchoir
        remplir(
            trace(
                (6.6, -6.4),
                (13.0, -8.4, 14.0, -3.0),
                (13.6, 1.6, 9.0, 4.6),
                (4.6, 5.8, 4.0, 3.6),
                (6.4, 0.0, 6.6, -6.4),
            ),
            degrade(4, 4, 13, -6, brune, peau, claire),
        )
        for px, py in ((10.4, -3.6), (9.8, -0.4), (8.2, 2.0), (11.6, -1.6)):
            ovale(px, py, 0.95, 0.8, rgba("#9E5E3A", 150))

    def oeufs(x, y):
        """Le nid creusé dans le sable."""
        ovale(x, y - 0.2, 9.6, 3.6, "#E29A82")
        ovale(x, y + 0.3, 7.6, 2.6, "#6E3250")
        for dx, dy in (
            (-3.8, -0.6),
            (-0.6, -1.4),
            (2.8, -0.8),
            (-2.2, 0.6),
            (1.2, 0.5),
            (4.6, 0.5),
        ):
            ovale(
                x + dx,
                y + dy,
                1.8,
                1.65,
                radial(
                    x + dx - 0.5, y + dy - 0.6, 2.6, "#FFFFFF", "#FFF2E2", "#E2B2B2"
                ),
            )
        remplir(
            trace(
                (x - 9.6, y + 0.2),
                (x - 6.0, y + 2.4, x, y + 1.9),
                (x + 6.0, y + 2.4, x + 9.6, y + 0.2),
                (x + 10.0, y + 4.0, x, y + 4.4),
                (x - 10.0, y + 4.0, x - 9.6, y + 0.2),
            ),
            degrade(0, y, 0, y + 4.4, "#E8A088", "#C27E78"),
        )

    def bebe(x, y, e, angle, sens=1):
        """Nouveau-né qui chante à pleins poumons, de profil."""
        with repere(x, y, e, angle, sens):
            ovale(0, 0.4, 8.0, 1.2, rgba("#5E2E4E", 120))
            remplir(
                trace((-4.4, -2.0), (-7.4, -1.8, -8.8, 0.4), (-6.0, 0.8, -3.4, -0.4)),
                "#6E4A66",
            )
            remplir(
                trace((3.0, -2.0), (7.0, -2.0, 9.0, 0.6), (5.6, 0.9, 2.4, -0.4)),
                "#6E4A66",
            )
            remplir(ruban([(3.0, -3.4), (5.6, -7.0)], (1.9, 1.7)), "#A87E7E")
            ovale(6.4, -8.6, 3.3, 3.1, degrade(4, -11, 8, -5, "#8E6A7E", "#D2A28E"))
            remplir(
                trace(
                    (6.6, -7.8),
                    (8.4, -8.8, 10.4, -8.4),
                    (10.0, -5.2, 7.8, -5.4),
                    (6.4, -6.0, 6.6, -7.8),
                ),
                "#8E2238",
            )
            ovale(6.6, -9.8, 1.35, 1.5, "#FFFFFF")
            ovale(7.0, -9.8, 0.85, 1.05, "#1E1226")
            ovale(7.3, -10.3, 0.34, 0.36, "#FFFFFF")
            remplir(
                trace(
                    (-5.8, -1.4),
                    (4.8, -1.6),
                    (3.0, 0.0, -1, 0.0),
                    (-4.6, 0.0, -5.8, -1.4),
                ),
                "#FFDCA2",
            )
            dos = trace(
                (-6.2, -1.2),
                (-5.8, -6.8, -0.6, -7.2),
                (4.4, -7.0, 5.2, -1.6),
                (0, -0.6, -6.2, -1.2),
            )
            remplir(dos, degrade(-5, -1, 3, -7, "#4E2A4E", "#8E5A6A", "#C28E82"))
            with decoupe(dos):
                for a, b in ((-3.2, -4.2), (-0.4, -0.4), (2.4, 3.4)):
                    ligne(a, -7.4, b, -2.6, rgba("#3E1E3E", 170), 0.34)
                ligne(-6.4, -2.8, 5.6, -3.0, rgba("#3E1E3E", 170), 0.34)
            remplir(
                trace(
                    (1.4, -2.4),
                    (4.6, -2.6, 4.4, 0.6),
                    (3.2, 1.8, 1.0, 1.4),
                    (1.6, -0.4, 1.4, -2.4),
                ),
                "#A87E7E",
            )

    def chanteuse():
        """Pieds nus, face à la tortue ; tournée vers la gauche."""
        peau, ombre, clair = "#8E5640", "#5E3232", "#CA8A60"
        ovale(1.0, 0.8, 12.0, 1.7, rgba("#5E2E4E", 120))
        # Jambes et pieds nus
        for px, q in ((2.6, ombre), (-3.4, peau)):
            membre([(px + 1.0, -9.0), (px, -1.4)], (1.7, 1.1), q)
            remplir(
                trace(
                    (px + 1.2, -2.4),
                    (px + 1.4, 0.4),
                    (px - 3.6, 0.5),
                    (px - 4.6, -0.2, -3.6 + px, -0.8),
                    (px - 1.4, -1.4, px - 1.0, -2.6),
                ),
                q if q == ombre else clair,
            )
        ligne(-4.5, -2.6, -2.0, -2.4, "#FFD23E", 0.6)
        # Bras du fond, tendu vers son public
        membre(
            [(-2.0, -31.0), (-9.0, -29.0), (-15.2, -33.0)],
            (1.8, 1.5, 1.0),
            degrade(-2, 0, -15, 0, ombre, peau),
        )
        for a in (178, 204, 230, 256):
            t = math.radians(a)
            ligne(
                -15.6,
                -33.4,
                -15.6 + 2.8 * math.cos(t),
                -33.4 + 2.8 * math.sin(t),
                peau,
                0.8,
            )
        # Robe
        robe = trace(
            (-3.6, -31.6),
            (-1.0, -33.4, 2.6, -33.0),
            (5.4, -32.0, 5.0, -28.4),
            (4.0, -25.0, 4.4, -22.6),
            (8.0, -14.0, 12.6, -6.6),
            (13.0, -4.2, 10.0, -4.6),
            (7.0, -2.6, 4.0, -4.6),
            (0.6, -2.4, -2.4, -4.8),
            (-5.6, -3.0, -7.4, -6.0),
            (-5.4, -14.0, -3.4, -22.6),
            (-4.8, -27.0, -3.6, -31.6),
        )
        remplir(robe, degrade(-8, 0, 12, 0, "#FFE27E", "#FFB23E", "#E2763E", "#B2466E"))
        with decoupe(robe):
            for k in range(4):
                courbe(
                    -1.6 + 1.6 * k,
                    -21.0,
                    -3.6 + 3.0 * k,
                    -12,
                    -4.6 + 4.0 * k,
                    -3,
                    rgba("#B2466E", 120),
                    0.5,
                )
            bande = trace(
                (-9, -12.6), (2, -9.4, 14, -12.0), (14, -8.6), (2, -6.0, -9, -9.2)
            )
            remplir(bande, "#FFFFFF")
            with decoupe(bande):
                for k in range(14):
                    remplir(
                        trace(
                            (-8 + 1.8 * k, -13.4),
                            (-6.2 + 1.8 * k, -13.4),
                            (-7.0 + 1.8 * k, -5),
                            (-8.8 + 1.8 * k, -5),
                        ),
                        "#24346E" if k % 2 else "#FFFFFF",
                    )
            remplir(
                trace(
                    (-5, -24.0), (0, -22.2, 6, -23.6), (6, -21.2), (0, -19.8, -5, -21.6)
                ),
                "#24346E",
            )
        # Tête
        remplir(ruban([(0.8, -31.6), (0.2, -35.6)], (1.8, 1.7)), ombre)
        for px in (3.8, 5.4, 4.4):
            ovale(px, -40.0 - (px - 3.8), 3.2, 3.6, "#22141E")
        ovale(-0.4, -39.0, 4.3, 4.6, degrade(-5, 0, 4.4, 0, clair, peau, ombre))
        remplir(
            trace(
                (-4.6, -41.0),
                (-3.6, -45.6, 1.6, -44.8),
                (6.8, -43.6, 5.4, -37.4),
                (3.0, -39.0, 1.4, -41.4),
                (-1.4, -42.4, -4.6, -41.0),
            ),
            "#22141E",
        )
        foulard = trace(
            (-4.8, -41.4),
            (-2.0, -44.6, 2.4, -43.8),
            (5.6, -42.6, 6.2, -39.2),
            (4.6, -40.4, 2.0, -41.6),
            (-1.6, -43.0, -4.8, -41.4),
        )
        remplir(foulard, "#2EC2BE")
        ovale(6.6, -39.4, 1.4, 1.7, "#2EC2BE")
        ovale(2.6, -35.8, 0.9, 1.2, "#FFD23E")
        for px in (-3.4, -0.4):
            courbe(px - 1.0, -39.6, px, -38.6, px + 1.0, -39.8, "#1E1018", 0.5)
            courbe(px - 1.0, -41.0, px, -41.8, px + 1.0, -41.2, "#1E1018", 0.4)
        remplir(trace((-2.6, -38.6), (-4.0, -36.9, -2.0, -36.9)), ombre)
        ovale(-2.4, -35.4, 1.35, 1.65, "#6E1428")
        ovale(-2.4, -34.5, 0.9, 0.6, "#FF7E7E")
        ovale(0.8, -36.8, 0.9, 0.7, rgba("#FF6E5E", 110))
        # Main sur le cœur
        membre(
            [(4.2, -30.4), (7.2, -24.6), (0.2, -27.0)],
            (2.0, 1.7, 1.1),
            degrade(8, 0, 0, 0, ombre, peau, clair),
        )
        ovale(-0.4, -27.4, 1.5, 1.2, clair)

    def melodie():
        """La morna flotte de la chanteuse vers la tortue."""
        for d in (0, 1.7, 3.4):
            trait(
                trace(
                    (63.6, 44.0 + d),
                    (56, 38.0 + d, 48, 44.6 + d),
                    (41, 50.2 + d, 34.6, 46.6 + d),
                    ferme=False,
                ),
                rgba("#FFFFFF", 150),
                0.34,
            )
        for x, y, e, a, double in (
            (59.6, 41.0, 1.0, -8, 0),
            (49.6, 42.4, 1.05, 8, 1),
            (43.6, 48.0, 0.95, 4, 0),
            (35.6, 46.0, 1.0, -10, 1),
            (54.0, 32.6, 0.9, 10, 0),
        ):
            with repere(x, y, e, a):
                note(double, "#5E1E6E", 1.0)
                note(double, "#FFFFFF", 0.0)

    def note(double, couleur, bord):
        """Croche, ou deux croches liées ; bord élargit le contour."""
        ovale(0, 0, 1.6 + 0.5 * bord, 1.2 + 0.5 * bord, couleur)
        ligne(1.35, -0.2, 1.35, -6.2, couleur, 0.5 + bord)
        if double:
            ovale(4.6, -0.6, 1.6 + 0.5 * bord, 1.2 + 0.5 * bord, couleur)
            ligne(5.95, -0.8, 5.95, -6.8, couleur, 0.5 + bord)
            trait(trace((1.35, -5.6), (5.95, -6.3), ferme=False), couleur, 1.4 + bord)
        else:
            trait(
                trace(
                    (1.35, -6.2),
                    (2.0, -4.6, 3.6, -4.0),
                    (4.0, -2.8, 3.2, -1.8),
                    ferme=False,
                ),
                couleur,
                0.6 + bord,
            )

    # 1.4 -- Frise et drapeau --------------------------------------------------

    def frise():
        """Pano de terra : bandes tissées indigo et blanc."""
        remplir(rect(-1, 92.9, 102, 8), "#1E2A5E")
        c = 100 / 8
        pas = c / 16
        motif = (
            "...#........#...",
            "..###......###..",
            ".##.##....##.##.",
            "##...##..##...##",
            "#..#..####..#..#",
            "##...##..##...##",
            ".##.##....##.##.",
            "..###......###..",
            "...#........#...",
        )
        toile, azur = QPainterPath(), QPainterPath()
        for k in range(8):
            for j, rang in enumerate(motif):
                for i, m in enumerate(rang):
                    if m == "#":
                        (azur if (i in (3, 12) and j == 4) else toile).addRect(
                            QRectF(c * k + pas * i, 93.5 + 0.68 * j, pas + 0.02, 0.7)
                        )
        remplir(toile, "#F2F2FF")
        remplir(azur, "#FFC25E")
        for k in range(9):
            ligne(c * k, 93.2, c * k, 100, "#6E8ED2", 0.4)
        ligne(-1, 92.9, 101, 92.9, "#FFF2E2", 0.5)

    def drapeau():
        l, h = 21.4, 12.6
        with cadre_drapeau(l, h):
            painter.fillRect(QRectF(0, 0, l, h), QColor("#003893"))
            remplir(rect(0, h / 2, l, h / 4), "#FFFFFF")
            remplir(rect(0, 7 * h / 12, l, h / 12), "#CF2027")
            for k in range(10):
                a = math.radians(-90 + 36 * k)
                remplir(
                    etoile(
                        0.375 * l + 0.25 * h * math.cos(a),
                        0.625 * h + 0.25 * h * math.sin(a),
                        0.045 * h,
                    ),
                    "#F7D116",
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
        fogo()
        ville()
        mer()
        plage()
        barque(21.0, 63.0, 0.94)
        musicien(17.0, 61.4, 0.98)
        melodie()
        oeufs(10.0, 88.2)
        with repere(28.0, 85.0, 1.0):
            tortue()
        with repere(75.6, 87.4, 1.06):
            chanteuse()
        bebe(48.0, 90.6, 0.72, 0)
        bebe(62.0, 91.4, 0.6, -4)
        bebe(92.4, 90.4, 0.78, 3, -1)
        assombrir_bords("#3E1E5E", 70)
        frise()
        drapeau()
    finally:
        painter.restore()
