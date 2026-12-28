################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.028 – Bermudes                                                           #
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


def draw_bermuda_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    Dans le dos d'un parfait gentleman, le Triangle des Bermudes avale un avion et un paquebot ; lui,
    en bermuda, veston et chaussettes hautes, déguste son thé sans rien remarquer. Sable rose, maisons
    pastel aux toits blancs en escalier, phare de Gibbs Hill ; frise de bermudas et de bermudiennes.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (93.0, 11.0)
    TRIANGLE = ((67.0, 14.6), (40.0, 58.0), (95.6, 58.0))
    OEIL = (68.0, 43.0)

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

    def union_jack(l, h, bleu="#012169", rouge="#C8102E"):
        """Drapeau britannique dans le rectangle (0, 0, l, h)."""

        def barre(x1, y1, x2, y2, couleur, epaisseur):
            painter.strokePath(
                trace((x1, y1), (x2, y2), ferme=False),
                QPen(
                    QColor(couleur),
                    epaisseur,
                    Qt.PenStyle.SolidLine,
                    Qt.PenCapStyle.FlatCap,
                ),
            )

        painter.save()
        painter.setClipRect(QRectF(0, 0, l, h), Qt.ClipOperation.IntersectClip)
        painter.fillRect(QRectF(0, 0, l, h), QColor(bleu))
        for y1, y2 in ((0, h), (h, 0)):
            barre(0, y1, l, y2, "#FFFFFF", h * 0.2)
        triangles = QPainterPath()
        for a, b in (
            ((0, 0), (0, h / 2)),
            ((l / 2, 0), (l, 0)),
            ((l, h), (l, h / 2)),
            ((l / 2, h), (0, h)),
        ):
            triangles.addPath(trace((l / 2, h / 2), a, b))
        with decoupe(triangles):
            for y1, y2 in ((0, h), (h, 0)):
                barre(0, y1, l, y2, rouge, h * 0.133)
        for couleur, e in (("#FFFFFF", h / 3), (rouge, h / 5)):
            barre(l / 2, 0, l / 2, h, couleur, e)
            barre(0, h / 2, l, h / 2, couleur, e)
        painter.restore()

    def assombrir_bords(couleur, alpha, x=52, y=46):
        bords = QRadialGradient(QPointF(x, y), 78)
        bords.setColorAt(0.6, rgba(couleur, 0))
        bords.setColorAt(1.0, rgba(couleur, alpha))
        painter.fillRect(QRectF(0, 0, 100, 100), QBrush(bords))

    # 1.2 -- Baie et maisons pastel --------------------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 56),
            degrade(0, 0, 0, 52, "#1E86D2", "#5EC2EE", "#BEEEF2", "#FFF6DC"),
        )
        x, y = SOLEIL
        rayons(x, y, 22, 110, "#FFFFFF", 62)
        halo(x, y, 18, 17, "#FFF2A2", 240)
        ovale(x, y, 4.4, 4.4, "#FFFBDE")
        alea = random.Random(28)
        for cx, cy, l, h in ((12.0, 26.0, 8.6, 3.4), (90.0, 30.0, 8.0, 3.0)):
            nuage(cx, cy, l, h, "#FFFFFF", "#FFF2E6", "#9EC6E2", alea, 22)

    def mer():
        alea = random.Random(1609)
        remplir(
            rect(-1, 50.0, 102, 40),
            degrade(0, 50, 0, 76, "#1E8ECE", "#2EC2D6", "#8EEEDE"),
        )
        vagues(50.6, 74, ("#FFFFFF", "#1E86BE", "#A2FFF2"), alea, 240)
        reflets(93, 51, 66, ("#FFFFF2", "#FFF2BE"), alea, 26, 7)

    def colline():
        alea = random.Random(7)
        pente = trace(
            (-1, 40.0),
            (8, 35.0, 18, 37.6),
            (30, 36.4, 38, 45.0),
            (43, 49.4, 47, 51.6),
            (47, 53),
            (-1, 53),
        )
        remplir(pente, degrade(0, 35, 0, 53, "#5EBE72", "#2E8E62"))
        with decoupe(pente):
            for _ in range(22):
                feuillu(
                    alea.uniform(0, 44),
                    alea.uniform(38, 53),
                    alea.uniform(2.0, 3.6),
                    alea.uniform(1.2, 2.0),
                    "#2E8A5E",
                    "#4EB26A",
                    "#C2E27E",
                    alea,
                    0.8,
                )
        remplir(
            trace((-1, 51.6), (22, 50.2, 46, 51.4), (48, 52.6), (-1, 53.4)), "#FFDCD2"
        )
        phare(27.0, 38.6, 1.0)
        for x, y, e, c in (
            (5.6, 41.6, 1.0, "#FFB2C2"),
            (14.6, 40.4, 0.92, "#FFE28E"),
            (36.6, 47.6, 0.86, "#A2DEC6"),
            (1.4, 49.8, 1.1, "#8ECEF2"),
            (11.6, 49.6, 1.14, "#FF9E8E"),
            (22.0, 48.6, 1.12, "#D2B2F2"),
            (30.6, 49.8, 0.94, "#FFC27E"),
        ):
            maison(x, y, e, c)

    def maison(x, y, e, couleur):
        """Façade pastel et toit blanc en escalier, qui recueille la pluie."""
        with repere(x, y, e):
            remplir(
                rect(-3.6, -4.0, 7.2, 4.4),
                degrade(-4, 0, 4, 0, mix(couleur, "#5E4E8E", 0.18), couleur),
            )
            remplir(rect(2.0, -7.8, 1.0, 2.6), "#FFFFFF")
            for k in range(4):
                l = 4.2 - 0.9 * k
                remplir(
                    rect(-l, -4.7 - 0.74 * k, 2 * l, 0.9),
                    "#FFFFFF" if k % 2 == 0 else "#E6F2FA",
                )
                ligne(
                    -l, -3.9 - 0.74 * k, l, -3.9 - 0.74 * k, rgba("#7E9EC2", 170), 0.16
                )
            for px in (-2.8, 1.5):
                remplir(rect(px, -2.9, 1.3, 1.6), "#FFFFFF")
                remplir(rect(px + 0.2, -2.7, 0.9, 1.2), "#3E6E8E")
            remplir(rect(-0.6, -2.6, 1.2, 3.0), "#FFFFFF")

    def phare(x, y, e):
        """Gibbs Hill, tout de fonte peinte en blanc."""
        with repere(x, y, e):
            remplir(
                trace((-1.7, 1.0), (-1.0, -13.6), (1.0, -13.6), (1.7, 1.0)),
                degrade(-1.7, 0, 1.7, 0, "#C2D6E6", "#FFFFFF", "#FFFFFF"),
            )
            for k in range(4):
                ovale(0.2, -3.0 - 3.0 * k, 0.24, 0.36, "#5E7E9E")
            remplir(rect(-1.6, -14.4, 3.2, 0.9), "#FFFFFF")
            remplir(rect(-0.9, -16.4, 1.8, 2.0), "#FFE28E")
            for px in (-0.9, 0, 0.9):
                ligne(px, -16.4, px, -14.4, "#8EA2B6", 0.2)
            remplir(trace((-1.3, -16.4), (0, -18.6, 1.3, -16.4)), "#D24E4E")

    # 1.3 -- Le Triangle -------------------------------------------------------

    def triangle():
        contour = trace(*TRIANGLE)
        x, y = OEIL
        halo(67, 42, 40, 40, "#8E4EF2", 150)
        remplir(
            contour,
            radial(
                x,
                y,
                34,
                "#FFFFFF",
                "#F2B2FF",
                "#A25EF2",
                "#4E2EAE",
                "#24126E",
                "#160A4A",
            ),
        )
        with decoupe(contour):
            for k in range(7):  # bras de la spirale
                points = []
                for q in range(26):
                    r = 1.6 * 1.14**q
                    a = math.radians(360 * k / 7) - 0.95 * math.log(r)
                    points.append((x + r * math.cos(a), y + 0.86 * r * math.sin(a)))
                remplir(
                    ruban(points, (0.2, 0.9, 5.4)),
                    rgba(
                        ("#FF8EF2", "#5EE2FF", "#FFFFFF")[k % 3],
                        120 if k % 3 < 2 else 96,
                    ),
                )
            alea = random.Random(19)
            for _ in range(nombre(60)):
                px, py, r = (
                    alea.uniform(42, 94),
                    alea.uniform(16, 58),
                    alea.uniform(0.12, 0.34),
                )
                ovale(px, py, r, r, rgba("#FFFFFF", alea.uniform(120, 250)))
            halo(x, y, 7, 6, "#FFFFFF", 255)
            paquebot(79.6, 53.6, 0.92, -30)
        for c, e in (
            (rgba("#D27EFF", 90), 4.6),
            (rgba("#F2A2FF", 200), 2.2),
            (QColor("#FFFFFF"), 0.9),
        ):
            trait(contour, c, e)
        avion(58.6, 35.6, 1.0, 26)
        for pts in (
            ((92.6, 38.0), (88.0, 40.6), (89.4, 42.6), (85.0, 45.0)),
            ((56.6, 17.0), (59.4, 19.4), (58.0, 21.4), (61.4, 23.6)),
        ):
            eclair = trace(*pts, ferme=False)
            trait(eclair, "#FFFFFF", 1.5)
            trait(eclair, "#FFD23E", 0.8)

    def avion(x, y, e, angle):
        """Bimoteur aspiré, le nez vers l'œil du tourbillon."""
        with repere(x, y, e, angle):
            remplir(
                trace((1.6, -1.0), (-2.6, -7.4), (-4.8, -7.4), (-2.4, -0.6)), "#C2CEE2"
            )
            remplir(
                trace((-7.0, -0.6), (-10.6, -5.6), (-8.6, -5.8), (-5.0, -1.4)),
                "#FF6E4E",
            )
            corps = trace(
                (9.6, 0.6),
                (8.6, -2.2, 4.0, -2.2),
                (-2.0, -2.2, -9.6, -1.4),
                (-10.6, -0.4, -9.4, 0.4),
                (-2.0, 2.6, 4.0, 2.6),
                (8.6, 2.4, 9.6, 0.6),
            )
            remplir(corps, degrade(0, -2.2, 0, 2.6, "#FFFFFF", "#F2F6FF", "#A2AECE"))
            with decoupe(corps):
                remplir(rect(-11, 0.5, 22, 0.8), "#FF6E4E")
            remplir(trace((5.4, -1.9), (7.6, -1.6, 8.4, -0.4), (5.6, -0.3)), "#2E5E8E")
            for k in range(5):
                ovale(3.4 - 1.9 * k, -0.6, 0.55, 0.6, "#2E5E8E")
            remplir(
                trace((2.4, 1.0), (-3.6, 8.4), (-6.0, 8.4), (-2.6, 1.0)),
                degrade(0, 1, 0, 8, "#FFFFFF", "#C2CEE2"),
            )
            remplir(trace((1.6, 3.6), (1.8, 5.2), (-2.6, 5.4), (-2.6, 3.8)), "#FF6E4E")
            ovale(1.9, 4.5, 0.4, 2.0, rgba("#FFFFFF", 170))

    def paquebot(x, y, e, angle):
        """Navire cabré, qui coule sans un bruit."""
        with repere(x, y, e, angle, -1):
            for px in (-3.4, 0.0, 3.4):
                remplir(
                    trace(
                        (px - 1.0, -5.4),
                        (px - 0.7, -9.6),
                        (px + 1.1, -9.6),
                        (px + 1.2, -5.4),
                    ),
                    "#FF6E4E",
                )
                remplir(rect(px - 0.8, -9.7, 1.9, 1.1), "#1E1E3E")
            remplir(rect(-7.0, -5.8, 13.0, 3.0), "#FFFFFF")
            remplir(rect(-5.6, -7.2, 10.0, 1.6), "#E2EAF6")
            for k in range(7):
                ovale(-5.8 + 1.7 * k, -4.4, 0.44, 0.44, "#3E6E9E")
            remplir(
                trace(
                    (-10.0, -3.0),
                    (10.6, -3.0),
                    (13.0, -3.8),
                    (10.4, 1.4, 8.6, 2.6),
                    (-8.0, 2.6),
                    (-9.6, 0.8, -10.0, -3.0),
                ),
                degrade(0, -3, 0, 3, "#24387E", "#101A46"),
            )
            ligne(-9.8, -2.7, 11.2, -2.9, "#FFFFFF", 0.4)

    def remous():
        """La mer s'enroule au pied du Triangle."""
        for rx, ry, a in ((31, 4.6, 120), (25, 3.4, 170), (18, 2.2, 210)):
            t = QPainterPath()
            t.arcMoveTo(QRectF(67.6 - rx, 58.4 - ry, 2 * rx, 2 * ry), 170)
            t.arcTo(QRectF(67.6 - rx, 58.4 - ry, 2 * rx, 2 * ry), 170, 214)
            trait(t, rgba("#FFFFFF", a), 0.9)
        alea = random.Random(12)
        ecume = QPainterPath()
        for k in range(34):
            x, r = 40 + 56 * k / 33 + alea.uniform(-0.8, 0.8), alea.uniform(0.6, 1.5)
            ecume.addEllipse(QPointF(x, 58.6 - alea.uniform(0, 1.2)), r, 0.8 * r)
        ecume.setFillRule(Qt.FillRule.WindingFill)
        remplir(ecume, "#F2FBFF")

    # 1.4 -- Le gentleman imperturbable ----------------------------------------

    def membre(points, largeurs, couleur):
        """Bras ou jambe, articulation arrondie."""
        p = ruban(lisser(points, 8), largeurs)
        p.addEllipse(QPointF(*points[0]), largeurs[0], largeurs[0])
        p.setFillRule(Qt.FillRule.WindingFill)
        remplir(p, couleur)

    def plage():
        alea = random.Random(4)
        sable = trace(
            (-1, 68.6),
            (14, 64.8, 30, 67.4),
            (52, 70.6, 72, 67.0),
            (88, 64.6, 101, 66.4),
            (101, 95),
            (-1, 95),
        )
        trait(
            trace(
                (-1, 68.0),
                (14, 64.2, 30, 66.8),
                (52, 70.0, 72, 66.4),
                (88, 64.0, 101, 65.8),
                ferme=False,
            ),
            "#FFFFFF",
            1.9,
        )
        remplir(sable, degrade(0, 65, 0, 94, "#FFD2CE", "#FFAEB2", "#F28EA2"))
        with decoupe(sable):
            for _ in range(nombre(260)):
                r = alea.uniform(0.08, 0.24)
                ovale(
                    alea.uniform(0, 100),
                    alea.uniform(66, 93),
                    r,
                    0.7 * r,
                    rgba(alea.choice(("#FFFFFF", "#E2667E", "#FFF2DC")), 170),
                )

    def gueridon(x, y):
        """Table à thé, théière fumante."""
        ovale(x, y + 0.2, 6.4, 1.2, rgba("#8E3E6E", 90))
        for dx in (-3.6, 3.6):
            trait(
                trace((x, y - 6.0), (x + 0.2 * dx, y - 2.0, x + dx, y), ferme=False),
                "#FFFFFF",
                0.8,
            )
        ligne(x, y - 12, x, y - 5.6, "#FFFFFF", 1.0)
        ovale(x, y - 11.8, 7.4, 1.8, "#C2D2E6")
        ovale(x, y - 12.4, 7.4, 1.8, "#FFFFFF")
        with repere(x - 0.6, y - 12.6, 0.94):
            trait(
                trace(
                    (-3.4, -4.6),
                    (-7.0, -5.0, -6.4, -2.6),
                    (-5.6, -1.4, -3.4, -1.6),
                    ferme=False,
                ),
                "#5E9ED2",
                0.8,
            )
            remplir(
                trace(
                    (3.0, -2.0),
                    (5.4, -2.4, 6.0, -5.8),
                    (7.4, -6.0),
                    (6.8, -1.2, 3.2, -0.6),
                ),
                "#7EB6E2",
            )
            ovale(
                0, -3.0, 4.2, 3.2, radial(1.0, -4.2, 5, "#FFFFFF", "#A2D2F2", "#5E9ED2")
            )
            ovale(0, -5.8, 2.2, 0.6, "#FFFFFF")
            ovale(0, -6.7, 0.7, 0.7, "#FF7E8E")
            for a in range(3):
                corolle(-1.8 + 1.8 * a, -2.8, 0.9, 6, 20 * a, "#7E4ED2", "#FFD23E", 0.4)
            trait(
                trace(
                    (6.8, -7.0),
                    (5.6, -8.6, 7.0, -10.0),
                    (8.2, -11.4, 7.0, -13.0),
                    ferme=False,
                ),
                rgba("#FFFFFF", 210),
                0.6,
            )

    def gentleman():
        """Assis de profil, tourné vers la droite du repère ; le Triangle est dans son dos."""
        peau, ombre, clair = "#A8704E", "#6E4236", "#D29A6E"
        marine, nuit = "#2E4686", "#18244E"
        ovale(2, 0.2, 14, 1.6, rgba("#8E3E6E", 100))
        # Cravate happée vers l'arrière
        cravate = ruban(
            lisser([(1.4, -27.0), (-5.0, -28.6), (-10.0, -26.0), (-16.6, -28.4)], 9),
            (0.7, 1.2, 1.5, 2.3),
        )
        # Fauteuil de rotin
        for a, b in (((-6.6, -10.6), (-8.4, 0)), ((5.4, -10.6), (6.4, 0))):
            ligne(*a, *b, "#E2A25E", 1.1)
        ligne(-7.8, -4.0, 6.0, -4.0, "#C2824A", 0.7)
        # Jambe du fond
        membre([(-2.0, -12.4), (9.0, -11.8)], (3.0, 2.4), "#D24E6E")
        membre([(9.2, -11.2), (9.0, -2.0)], (1.7, 1.2), ombre)
        membre([(9.2, -8.6), (9.0, -1.6)], (1.75, 1.25), nuit)
        remplir(
            trace(
                (7.6, -2.6),
                (10.2, -2.6),
                (11.0, -1.4, 14.0, -1.0),
                (14.2, 0.2),
                (7.6, 0.2),
            ),
            "#6E3A2A",
        )
        # Buste
        membre([(-1.0, -24.0), (5.0, -19.6), (11.4, -20.0)], (2.2, 1.8, 1.4), nuit)
        ovale(12.6, -20.2, 1.4, 1.2, ombre)
        ovale(14.2, -21.2, 3.4, 0.7, "#FFFFFF")
        veste = trace(
            (-6.4, -11.0),
            (-7.6, -18.0, -5.6, -24.4),
            (-3.0, -28.0, 0.4, -27.6),
            (3.6, -26.4, 4.0, -22.0),
            (4.4, -16.0, 3.6, -11.0),
        )
        remplir(veste, degrade(-7, 0, 4, 0, nuit, marine, "#4E6EB6"))
        remplir(
            trace((0.0, -27.6), (3.4, -26.2, 3.9, -21.0), (2.6, -22.0, 0.0, -27.6)),
            "#FFFFFF",
        )
        ovale(3.3, -17.6, 0.4, 0.4, "#FFD25E")
        ovale(3.4, -14.8, 0.4, 0.4, "#FFD25E")
        dossier = trace((-7.0, -10.0), (-10.6, -26.6), (-9.0, -27.0), (-4.8, -10.6))
        remplir(dossier, degrade(-10, 0, -5, 0, "#C2824A", "#F2C27E"))
        membre([(-6.8, -10.6), (5.6, -10.6)], (0.9, 0.9), "#F2C27E")
        # Jambe croisée : bermuda, genou, chaussette haute à revers
        membre(
            [(12.0, -15.0), (15.8, -4.8)],
            (1.8, 1.25),
            degrade(10, 0, 17, 0, peau, clair),
        )
        remplir(
            ruban([(13.4, -11.0), (15.9, -4.4)], (2.0, 1.4)),
            degrade(12, 0, 17, 0, nuit, marine),
        )
        trait(
            trace((11.7, -10.6), (13.5, -10.4, 15.5, -11.7), ferme=False),
            "#4E6EB6",
            1.5,
        )
        remplir(
            trace(
                (14.6, -5.6),
                (17.2, -5.4),
                (18.6, -4.6, 21.4, -5.2),
                (21.8, -3.8),
                (18.0, -2.2, 14.8, -2.6),
            ),
            degrade(14, 0, 22, 0, "#7E4632", "#B2704A"),
        )
        membre([(12.0, -15.2), (6.0, -14.6)], (1.95, 2.4), clair)
        short = trace(
            (-4.6, -11.0),
            (-5.0, -15.6, -1.0, -16.4),
            (4.0, -17.4, 9.6, -17.8),
            (10.6, -15.4, 10.0, -12.6),
            (4.0, -11.0, -0.4, -9.8),
            (-3.6, -9.6, -4.6, -11.0),
        )
        remplir(short, degrade(0, -17.6, 0, -10, "#FF9EB2", "#FF6E8E", "#E24E76"))
        courbe(9.0, -17.6, 9.8, -15.2, 9.3, -12.6, rgba("#FFFFFF", 190), 0.5)
        courbe(-2.0, -13.0, 2.0, -14.4, 6.0, -14.6, rgba("#B22E5E", 130), 0.36)
        # Tête
        remplir(ruban([(-0.4, -26.6), (0.6, -30.0)], (1.9, 1.7)), ombre)
        remplir(
            trace((-2.0, -27.6), (0.4, -28.6, 2.8, -27.2), (1.6, -25.6), (-1.6, -26.0)),
            "#FFFFFF",
        )
        remplir(cravate, "#FFC93E")
        with decoupe(cravate):
            for k in range(8):
                ligne(-0.6 - 2.3 * k, -32, -2.2 - 2.3 * k, -22, "#D22E4E", 0.8)
        ovale(1.4, -27.0, 1.0, 0.9, "#FFC93E")
        ovale(1.0, -33.6, 4.6, 4.9, degrade(-4, 0, 6, 0, ombre, peau, clair))
        remplir(
            trace(
                (-3.4, -31.4),
                (-4.8, -37.4, -0.4, -38.6),
                (3.6, -39.0, 4.6, -36.6),
                (1.6, -36.8, -0.4, -34.8),
                (-1.2, -32.0, -3.4, -31.4),
            ),
            "#F2F2F6",
        )
        ovale(-1.4, -32.8, 1.0, 1.3, peau)
        for px in (1.8, 4.6):
            courbe(px - 0.9, -34.0, px, -33.0, px + 0.9, -34.0, "#2E1A1E", 0.5)
            courbe(px - 0.9, -35.8, px, -36.6, px + 0.9, -36.0, "#F2F2F6", 0.6)
        ovale(5.4, -32.0, 1.3, 1.0, clair)
        remplir(
            trace(
                (3.6, -31.4),
                (5.6, -31.8, 6.8, -30.0),
                (4.6, -29.6, 1.0, -28.8),
                (1.6, -30.8, 3.6, -31.4),
            ),
            "#FFFFFF",
        )
        ovale(1.8, -31.4, 1.0, 0.7, rgba("#FF6E6E", 90))
        # Bras proche et tasse
        tasse(10.2, -28.2)
        membre(
            [(-2.4, -23.4), (3.0, -17.8), (9.4, -24.4)],
            (2.7, 2.2, 1.5),
            degrade(-4, 0, 10, 0, marine, "#5E7EC6"),
        )
        membre([(8.7, -23.8), (9.4, -24.6)], (1.6, 1.6), "#FFFFFF")
        ovale(10.2, -25.8, 1.4, 1.4, clair)
        ligne(11.0, -26.0, 13.2, -27.6, clair, 0.7)

    def tasse(x, y):
        remplir(
            trace(
                (x - 2.6, y - 2.0),
                (x - 2.4, y + 1.8, x, y + 2.0),
                (x + 2.4, y + 1.8, x + 2.6, y - 2.0),
            ),
            degrade(x - 2.6, 0, x + 2.6, 0, "#C2D6EE", "#FFFFFF"),
        )
        ovale(x, y - 2.0, 2.6, 0.7, "#FFFFFF")
        ovale(x, y - 1.95, 2.1, 0.46, "#B2683E")
        ligne(x - 2.3, y - 0.4, x + 2.3, y - 0.4, "#FF7E8E", 0.4)
        trait(
            trace(
                (x + 0.4, y - 3.4),
                (x - 0.8, y - 4.8, x + 0.4, y - 6.2),
                (x + 1.6, y - 7.6, x + 0.4, y - 9.0),
                ferme=False,
            ),
            rgba("#FFFFFF", 220),
            0.6,
        )

    def canotier(x, y, angle):
        """Le chapeau s'envole vers le Triangle."""
        for k, l in enumerate((5.0, 7.0, 4.6)):
            ligne(
                x - 7.0 - l,
                y + 3.6 + 1.9 * k,
                x - 7.0,
                y + 2.0 + 1.7 * k,
                rgba("#FFFFFF", 220),
                0.5,
            )
        with repere(x, y, 1, angle):
            remplir(
                trace((-3.4, 0), (-3.2, -4.0), (3.2, -4.0), (3.4, 0)),
                degrade(-3, 0, 3, 0, "#FFE9AE", "#E2B86E"),
            )
            ovale(0, -4.0, 3.2, 0.9, "#FFF2C6")
            remplir(trace((-3.4, 0), (-3.3, -1.7), (3.3, -1.7), (3.4, 0)), "#D22E4E")
            ovale(0, 0.2, 6.2, 1.4, "#E2B86E")
            ovale(0, -0.1, 6.2, 1.3, "#FFE9AE")
            remplir(
                trace(
                    (-3.4, -0.1),
                    (-3.35, -1.4),
                    (3.35, -1.4),
                    (3.4, -0.1),
                    (0, 0.8, -3.4, -0.1),
                ),
                "#D22E4E",
            )

    def bouteille(x, y):
        """Un message d'un ancien visiteur du Triangle."""
        ovale(x, y + 2.2, 8.6, 1.3, rgba("#8E3E6E", 90))
        with repere(x, y, 1, -24):
            verre = trace(
                (-7.0, -2.4),
                (-7.8, 0, -7.0, 2.4),
                (2.0, 2.4),
                (4.2, 2.2, 4.8, 1.0),
                (8.0, 1.0),
                (8.0, -1.0),
                (4.8, -1.0),
                (4.2, -2.2, 2.0, -2.4),
            )
            remplir(verre, degrade(0, -2.4, 0, 2.4, "#D2FFEE", "#7EDEC2", "#3EA292"))
            remplir(rect(-5.4, -1.3, 7.6, 2.6), "#FFF2D2")
            for px in (-3.4, 0.4):
                ligne(px, -1.3, px, 1.3, "#E2B86E", 0.3)
            ovale(2.2, 0, 0.5, 1.3, "#E2C28E")
            remplir(rect(7.4, -0.9, 2.2, 1.8), "#B2744A")
            ligne(-5.8, -1.8, 1.6, -1.8, rgba("#FFFFFF", 210), 0.4)
        remplir(
            trace(
                (x - 12.0, y + 6.4),
                (x - 7.0, y + 0.4, x - 1.0, y + 2.6),
                (x + 3.0, y + 4.6, x + 7.0, y + 6.4),
            ),
            degrade(0, y + 1, 0, y + 6.4, "#FFC2C2", "#FFA6AE"),
        )

    def bermudiennes():
        """Fleur nationale, au pied de la dune."""
        alea = random.Random(16)
        herbes(
            120, (68, 88, 101, 95), 11.0, ("#2E8E5E", "#5EB26A", "#A2D27E"), alea, 0.1
        )
        for x, y, r in (
            (73.6, 84.0, 2.8),
            (81.0, 79.6, 3.4),
            (88.6, 84.6, 3.0),
            (94.6, 78.6, 3.6),
            (98.8, 86.4, 2.8),
            (80.4, 88.0, 2.6),
        ):
            courbe(x + 1.0, 94, x + 1.6, y + 6, x, y, "#2E8E5E", 0.5)
            corolle(x, y, r, 6, 14 * x, "#7E4EDC", "#C2A2FF", 0.42, 0.5)
            ovale(x, y, 0.26 * r, 0.26 * r, "#FFD23E")
            for k in range(3):
                a = math.radians(14 * x + 120 * k)
                ovale(
                    x + 0.3 * r * math.cos(a),
                    y + 0.3 * r * math.sin(a),
                    0.1 * r,
                    0.1 * r,
                    "#FF9E2E",
                )

    # 1.5 -- Frise et drapeaux -------------------------------------------------

    def frise():
        """Bermudas sur la corde à linge, entre deux bermudiennes."""
        remplir(rect(-1, 92.9, 102, 8), degrade(0, 93, 0, 100, "#1E5E9E", "#123E7E"))
        c = 100 / 9
        for k in range(10):
            x = c * k
            ton = ("#FF7E9E", "#FFD25E", "#7EDEB6", "#FF9E6E", "#A2CEFF")[k % 5]
            short = trace(
                (x - 2.0, 94.2),
                (x + 2.0, 94.2),
                (x + 3.0, 99.0),
                (x + 0.4, 99.2),
                (x, 96.8),
                (x - 0.4, 99.2),
                (x - 3.0, 99.0),
            )
            remplir(short, ton)
            remplir(
                trace(
                    (x - 2.0, 94.2), (x + 2.0, 94.2), (x + 2.2, 95.0), (x - 2.2, 95.0)
                ),
                mix(ton, "#5E2E5E", 0.3),
            )
            ligne(x, 95.0, x, 96.6, mix(ton, "#5E2E5E", 0.3), 0.22)
            for s in (-1, 1):
                ligne(x + 1.6 * s, 93.6, x + 1.6 * s, 94.7, "#FFF2D2", 0.42)
            corolle(x + c / 2, 96.8, 1.9, 6, 0, "#B28EFF", "#E2D2FF", 0.42, 0.5)
            ovale(x + c / 2, 96.8, 0.55, 0.55, "#FFD23E")
        ligne(-1, 94.1, 101, 94.1, "#FFF2D2", 0.24)
        ligne(-1, 92.9, 101, 92.9, "#FFFFFF", 0.5)

    def drapeau():
        """Enseigne rouge des Bermudes, puis Union Jack."""
        l, h = 20.8, 10.4
        with cadre_drapeau(l, h):
            painter.fillRect(QRectF(0, 0, l, h), QColor("#C8102E"))
            union_jack(l / 2, h / 2)
            with repere(0.75 * l, 0.49 * h, 0.1 * h):
                ecu = trace(
                    (-2.25, -2.75),
                    (2.25, -2.75),
                    (2.25, 0.6),
                    (2.0, 2.4, 0, 2.95),
                    (-2.0, 2.4, -2.25, 0.6),
                )
                remplir(ecu, "#FFFFFF")
                with decoupe(ecu):
                    remplir(rect(-3, 1.3, 6, 2), "#2E8E3E")
                lion = trace(
                    (-1.0, -2.2),
                    (0, -2.9, 1.0, -2.2),
                    (1.4, -1.2, 1.0, -0.5),
                    (2.0, 0.4, 1.7, 1.2),
                    (1.9, 2.0),
                    (-1.9, 2.0),
                    (-1.7, 1.2),
                    (-2.0, 0.4, -1.0, -0.5),
                    (-1.4, -1.2, -1.0, -2.2),
                )
                remplir(lion, "#C8102E")
                remplir(
                    trace((-1.1, -0.9), (1.1, -0.9), (1.1, 0.7), (0, 1.9), (-1.1, 0.7)),
                    "#8ED2F2",
                )
                remplir(
                    trace((-0.9, 0.5), (0.2, -0.5), (0.9, 0.3), (0.2, 1.1)), "#7E4E2E"
                )
                trait(ecu, "#2E2E2E", 0.12)
        with cadre_drapeau(l, h, 26.4):
            union_jack(l, h)

    # 1.6 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        mer()
        colline()
        triangle()
        remous()
        plage()
        canotier(43.0, 45.0, 24)
        gueridon(8.0, 87.6)
        with repere(28.6, 90.4, 1.0, 0, -1):
            gentleman()
        bouteille(56.0, 80.0)
        bermudiennes()
        assombrir_bords("#1E2E6E", 36)
        frise()
        drapeau()
    finally:
        painter.restore()
