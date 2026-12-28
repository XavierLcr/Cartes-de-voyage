################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.152 – Montserrat                                                         #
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


def draw_montserrat_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    Montserrat, moitié cendre, moitié jardin : sous la Soufrière fumante, les toits et
    le clocher de Plymouth, capitale ensevelie en 1997. Côté vert, l'oriole endémique
    sur un héliconia, des danseurs de mascarade, la grenouille « poulet des
    montagnes » et les trèfles de l'île d'émeraude ; la frise est un madras.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (54.0, 10.0)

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

    def oeil(x, y, r, iris, cerne="#14101A"):
        ovale(x, y, r * 1.25, r * 1.2, cerne)
        ovale(x, y, r, r, iris)
        ovale(x, y, r * 0.55, r * 0.58, "#0B0810")
        ovale(x - r * 0.35, y - r * 0.38, r * 0.27, r * 0.27, "#FFFFFF")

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

    # 1.2 -- Ciel et Soufrière -------------------------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 60),
            degrade(0, 0, 0, 50, "#1656B8", "#46A6EA", "#A8DEF0", "#FFE8C2"),
        )
        painter.fillRect(
            QRectF(0, 0, 100, 60),
            degrade(
                42,
                30,
                100,
                10,
                rgba("#5E4E7E", 0),
                rgba("#5E4E7E", 120),
                rgba("#4E3E6A", 210),
            ),
        )
        halo(*SOLEIL, 42, 32, "#FFF8C6", 235)
        rayons(*SOLEIL, 34, 116, "#FFFFE6", 50)
        ovale(*SOLEIL, 5.2, 5.2, "#FFFFF0")
        alea = random.Random(1493)
        for x, y, l, h in ((8, 26, 9, 2.2), (30, 27, 7, 1.6)):
            nuage(x, y, l, h, "#FFFFFF", "#FFF0E2", "#9EC8E6", alea, 28)

    def panache():
        """Colonne de cendres emportée par les alizés."""
        alea = random.Random(18)
        axe = lisser([(65, 21), (67, 14), (74, 8.4), (85, 5.0), (104, 3.0)], 9)
        for passe, (c, dx, dy, k) in enumerate(
            (
                ("#4E3E5E", 0.8, 1.4, 1.1),
                ("#8E7E96", 0, 0, 0.94),
                ("#C8B8C2", -0.8, -1.0, 0.68),
                ("#FFE8D6", -1.5, -2.0, 0.36),
            )
        ):
            for i, (x, y) in enumerate(axe[::2]):
                r = 2.0 + 6.6 * 2 * i / len(axe)
                for _ in range(6 if detail else 3):
                    a = alea.uniform(0, math.tau)
                    d = 0.62 * r * alea.random()
                    ovale(
                        x + dx * r / 4 + d * math.cos(a),
                        y + dy * r / 4 + 0.8 * d * math.sin(a),
                        0.62 * r * k,
                        0.54 * r * k,
                        rgba(c, 190 if passe else 235),
                    )
        halo(65, 21, 5, 4, "#FF8E3E", 200)

    def soufriere():
        alea = random.Random(1995)
        remplir(
            trace((60, 60), (76, 36), (86, 31.0, 104, 35.6), (104, 60)),
            degrade(0, 31, 0, 56, "#8E869E", "#6E6684"),
        )
        cone = trace(
            (24, 60),
            (41, 45, 50.6, 32.6),
            (56, 25.0),
            (59.4, 21.8),
            (62.4, 22.8),
            (66.0, 20.4),
            (70.4, 23.8),
            (76, 31),
            (90, 45, 108, 54),
            (108, 62),
            (22, 62),
        )
        remplir(
            cone, degrade(36, 30, 92, 44, "#D2C2BE", "#A2929E", "#6E6080", "#4E4466")
        )
        with decoupe(cone):
            for _ in range(nombre(170)):  # ravines
                t = alea.uniform(-1, 1)
                y1 = alea.uniform(22, 48)
                d = (y1 - 20) * 1.05
                x1 = 65 + t * d
                l = alea.uniform(2, 7)
                c = alea.choice(("#4E4060", "#FFF2E6", "#7E6E82", "#4E4060"))
                courbe(
                    x1,
                    y1,
                    x1 + 0.5 * t * l + alea.uniform(-0.4, 0.4),
                    y1 + 0.5 * l,
                    x1 + 1.15 * t * l,
                    y1 + l,
                    rgba(c, 130),
                    alea.uniform(0.2, 0.56),
                )
            coulee = trace(
                (63.0, 22),
                (62.0, 32, 57.4, 40),
                (53, 50, 46, 62),
                (78, 62),
                (72.4, 50, 69.6, 40),
                (66.6, 30, 67.6, 22),
            )
            remplir(
                coulee,
                degrade(
                    0,
                    22,
                    0,
                    58,
                    rgba("#F2E2D8", 230),
                    rgba("#C8B8B8", 220),
                    rgba("#B2A2A6", 230),
                ),
            )
            for _ in range(nombre(60)):
                t, y = alea.uniform(-1, 1), alea.uniform(25, 58)
                x = 65 + t * (2 + 0.36 * (y - 22)) - 0.06 * (y - 22)
                courbe(
                    x,
                    y,
                    x + 0.4 * t,
                    y + 1.6,
                    x + 1.2 * t,
                    y + 3.4,
                    rgba(alea.choice(("#7E6E7E", "#FFFFFF")), 130),
                    0.32,
                )
            for x1, y1, x2, y2, x3, y3 in (
                (64.6, 21.4, 63.4, 26, 61.6, 30.4),
                (66.4, 21.0, 67.4, 25, 67.2, 29.6),
                (65.4, 21.6, 65.8, 27, 64.4, 34.0),
            ):  # lave
                courbe(x1, y1, x2, y2, x3, y3, rgba("#FF4E1E", 235), 0.95)
                courbe(x1, y1, x2, y2, x3, y3, "#FFD23E", 0.4)
        halo(65.4, 22.4, 6.4, 4.4, "#FF9A3E", 170)
        for x, y, r in ((57.6, 39.6, 3.6), (54.6, 44, 4.4), (72.4, 42.6, 4.0)):
            halo(x, y, r, 0.8 * r, "#FFF6EE", 170)

    def mer():
        alea = random.Random(39)
        remplir(
            rect(-1, 45.4, 80, 22),
            degrade(0, 45, 0, 60, "#1272BE", "#2EB2D2", "#8EE2DA"),
        )
        vagues(45.8, 60, ("#FFFFFF", "#9EE8EE", "#0E5EA8"), alea, 110, -1, 46)
        reflets(SOLEIL[0], 46, 56, ("#FFFFFF", "#FFF6D2"), alea, 40, 1.4)

    def collines():
        """Côté épargné : forêt des Centre Hills et maisons du nord."""
        alea = random.Random(39)
        foret = trace(
            (-2, 50),
            (-2, 34.6),
            (6, 31.6, 13, 33.4),
            (21, 35.4, 28, 40.4),
            (35, 45.4, 44, 49.4),
            (30, 52, -2, 51),
        )
        remplir(foret, degrade(0, 32, 0, 50, "#7EC262", "#3E9252", "#1E6A4E"))
        with decoupe(foret):
            for _ in range(nombre(50)):
                x, y = alea.uniform(-1, 40), alea.uniform(33, 50)
                feuillu(x, y, 1.6, 0.9, "#1E6A4A", "#4EA24E", "#A8D85E", alea, 0.7)
        for x, y, c in (
            (8, 45.0, "#FF8E7E"),
            (13.4, 46.4, "#FFD25E"),
            (19.4, 46.0, "#7ECAE2"),
            (25.4, 47.6, "#FFFFFF"),
        ):  # maisons de Brades
            remplir(rect(x - 1.1, y - 1.4, 2.2, 1.7), c)
            remplir(
                trace((x - 1.5, y - 1.3), (x, y - 2.7), (x + 1.5, y - 1.3)), "#C8483E"
            )
            remplir(rect(x - 0.3, y - 0.8, 0.6, 1.1), "#4E3A4E")

    # 1.3 -- Plymouth ensevelie ------------------------------------------------

    def cendres():
        alea = random.Random(1997)
        plaine = trace(
            (26, 90), (24, 60), (32, 54.0, 46, 52.0), (72, 48.8, 104, 50.6), (104, 92)
        )
        remplir(plaine, degrade(0, 49, 0, 86, "#D9CCC8", "#B2A2A8", "#8E7E92"))
        with decoupe(plaine):
            for _ in range(nombre(150)):
                p = alea.random()
                x, y = alea.uniform(26, 102), 51 + 32 * p
                courbe(
                    x,
                    y,
                    x + 1.4 + 2 * p,
                    y - 0.4 - 0.3 * p,
                    x + 3 + 4 * p,
                    y,
                    rgba(alea.choice(("#FFFFFF", "#6E5E76", "#F2E6E0")), 120),
                    0.2 + 0.24 * p,
                )
            for _ in range(nombre(60)):
                x, y = alea.uniform(28, 101), alea.uniform(54, 82)
                ovale(
                    x,
                    y,
                    alea.uniform(0.2, 0.7),
                    alea.uniform(0.14, 0.42),
                    alea.choice(("#7E6E80", "#A2929A", "#5E5068")),
                )

    def toit(x, y, l, h, c, incline=0):
        """Toit de tôle émergeant de la cendre."""
        with repere(x, y, 1, incline):
            remplir(
                rect(-0.86 * l, -1.7, 1.72 * l, 2.4),
                degrade(-l, 0, l, 0, "#FFF2DC", "#B8A2A2"),
            )
            for k in range(3):
                remplir(rect(-0.6 * l + 0.5 * l * k, -1.4, 0.2 * l, 1.6), "#4E4262")
            remplir(
                trace(
                    (-l, -1.6), (-0.62 * l, -1.6 - h), (0.62 * l, -1.6 - h), (l, -1.6)
                ),
                degrade(-l, 0, l, 0, mix(c, "#FFFFFF", 0.3), c, mix(c, "#3E2E4E", 0.4)),
            )
            for k in range(9):
                u = -1 + 0.25 * k
                ligne(u * 0.62 * l, -1.6 - h, u * l, -1.6, rgba("#3E2E4E", 90), 0.16)
            remplir(
                trace(
                    (-0.62 * l, -1.6 - h),
                    (-0.2 * l, -2.0 - h, 0.62 * l, -1.6 - h),
                    (0.3 * l, -1.2 - 0.7 * h, -0.5 * l, -1.3 - 0.8 * h),
                ),
                "#D9CCC8",
            )
        remplir(
            trace(
                (x - 1.3 * l, y + 1.0),
                (x - 0.7 * l, y - 0.9, x - 0.1 * l, y - 0.1),
                (x + 0.6 * l, y - 0.9, x + 1.3 * l, y + 1.0),
                (x, y + 2.0, x - 1.3 * l, y + 1.0),
            ),
            degrade(0, y - 1, 0, y + 1.6, "#E2D6D2", "#B2A2A8"),
        )

    def plymouth():
        for x, y, l, h, c, a in (
            (44, 56.6, 3.6, 1.9, "#C8483E", -3),
            (57, 55.6, 3.4, 1.8, "#5E8EA8", 4),
            (78, 54.4, 3.6, 1.9, "#C87E3E", -4),
            (91, 55.4, 4.0, 2.2, "#A8485E", 3),
        ):
            toit(x, y, l, h, c, a)
        # Clocher de l'église
        with repere(86.6, 63.6, 1.0, 5):
            remplir(
                rect(-2.4, -10.4, 4.8, 11),
                degrade(-2.4, 0, 2.4, 0, "#FFF6E2", "#D2BEB2", "#8E7A8A"),
            )
            remplir(
                trace((-3.0, -10.2), (0, -17.0), (3.0, -10.2)),
                degrade(-3, 0, 3, 0, "#E2705A", "#8E2E3E"),
            )
            ligne(0, -16.8, 0, -19.4, "#5E4A5E", 0.36)
            ligne(-0.9, -18.4, 0.9, -18.4, "#5E4A5E", 0.36)
            for px in (-1.0, 1.0):
                remplir(
                    trace(
                        (px - 0.6, -3.4),
                        (px - 0.6, -5.8),
                        (px, -7.0, px + 0.6, -5.8),
                        (px + 0.6, -3.4),
                    ),
                    "#4E4262",
                )
            ovale(0, -8.6, 0.8, 0.8, "#4E4262")
        # Tour de l'horloge
        with repere(66.4, 63.4, 1.06, -6):
            remplir(
                rect(-2.6, -13.4, 5.2, 14),
                degrade(-2.6, 0, 2.6, 0, "#FFFFFF", "#E2D2CA", "#9E8A96"),
            )
            for y in (-13.8, -6.6):
                remplir(
                    rect(-3.1, y, 6.2, 0.9), degrade(-3, 0, 3, 0, "#FFFFFF", "#A8969E")
                )
            remplir(
                trace((-3.0, -13.6), (-2.6, -16.4, 0, -18.2), (2.6, -16.4, 3.0, -13.6)),
                degrade(-3, 0, 3, 0, "#8EBEB2", "#3E6E72"),
            )
            ligne(0, -18.0, 0, -20.0, "#4E4262", 0.34)
            ovale(0, -10.2, 1.95, 1.95, "#4E4262")
            ovale(0, -10.2, 1.65, 1.65, "#FFFBEA")
            for k in range(12):
                t = math.tau * k / 12
                ligne(
                    1.3 * math.cos(t),
                    -10.2 + 1.3 * math.sin(t),
                    1.55 * math.cos(t),
                    -10.2 + 1.55 * math.sin(t),
                    "#4E4262",
                    0.16,
                )
            ligne(0, -10.2, 0.2, -11.4, "#2E2442", 0.24)
            ligne(0, -10.2, 0.9, -9.8, "#2E2442", 0.28)
            remplir(
                trace((-0.9, 0), (-0.9, -3.6), (0, -5.0, 0.9, -3.6), (0.9, 0)),
                "#4E4262",
            )
        for x, y, l in ((66.4, 64.0, 5.4), (86.8, 64.4, 5.0)):
            remplir(
                trace(
                    (x - 1.3 * l, y + 1.2),
                    (x - 0.7 * l, y - 1.7, x, y - 0.4),
                    (x + 0.6 * l, y - 1.5, x + 1.3 * l, y + 1.2),
                    (x, y + 2.4, x - 1.3 * l, y + 1.2),
                ),
                degrade(0, y - 1.4, 0, y + 1.8, "#E8DCD8", "#AE9EA6"),
            )
        for x, y, l, h, c, a in (
            (53.6, 63.0, 5.0, 2.7, "#3E8E8E", 3),
            (77.0, 68.0, 5.4, 3.0, "#C8483E", -4),
            (97, 68.6, 5.4, 3.0, "#5E7EB2", 5),
            (43, 69.0, 5.4, 3.0, "#D29A3E", -3),
        ):
            toit(x, y, l, h, c, a)
        for x, y, a in ((60.0, 69.4, -8), (36.6, 62.4, 7)):  # lampadaires
            with repere(x, y, 1, a):
                ligne(0, 0, 0, -6.4, "#5E5270", 0.36)
                courbe(0, -6.4, 0.2, -7.6, 1.8, -7.4, "#5E5270", 0.32)
                remplir(
                    trace((1.0, -7.2), (2.6, -7.2), (2.2, -6.6), (1.3, -6.6)), "#5E5270"
                )

    # 1.4 -- Versant vert ------------------------------------------------------

    def versant():
        alea = random.Random(17)
        sol = trace(
            (-2, 97),
            (-2, 60),
            (10, 57.6, 22, 63.0),
            (34, 71.4, 48, 73.6),
            (72, 77.4, 102, 74.6),
            (102, 97),
        )
        remplir(sol, degrade(0, 58, 0, 95, "#A2D85E", "#4EAE4E", "#1E7E4A", "#16604A"))
        with decoupe(sol):
            herbes(
                420,
                (-2, 62, 102, 96),
                3.2,
                ("#C8EC72", "#4EA84E", "#2E8E4A", "#8ED25E", "#1E6E46"),
                alea,
                0.2,
            )
        courbe(22, 63.0, 34, 71.4, 48, 73.6, rgba("#E2F29E", 210), 0.5)
        courbe(48, 73.6, 72, 77.4, 102, 74.6, rgba("#E2F29E", 210), 0.5)

    def trefle(x, y, r, angle=0):
        with repere(x, y, r, angle):
            courbe(0, 0, 0.2, 0.9, -0.3, 1.9, "#1E6E3E", 0.2)
            for a in (-90, 30, 150):
                with repere(0, 0, 1, a + 90):
                    remplir(
                        trace(
                            (0, 0),
                            (-1.3, -0.5, -0.95, -1.3),
                            (-0.5, -1.75, 0, -1.25),
                            (0.5, -1.75, 0.95, -1.3),
                            (1.3, -0.5, 0, 0),
                        ),
                        radial(0, -0.8, 1.2, "#C2F27E", "#5EC24E", "#2E9E4A"),
                    )
                    ligne(0, -0.1, 0, -1.0, rgba("#FFFFFF", 150), 0.08)

    # 1.5 -- Héliconia et oriole -----------------------------------------------

    def heliconia(x, y, e, graine, retombe=1):
        """Pince de homard : bractées rouges bordées de jaune et de vert."""
        with repere(x, y, e, 0, retombe):
            axe = lisser(
                [
                    (0, 0),
                    (0.8, -5),
                    (3.0, -9),
                    (1.6, -13),
                    (4.4, -17),
                    (3.2, -21),
                    (5.4, -25),
                ],
                6,
            )
            remplir(ruban(axe, (0.7, 0.7, 0.62, 0.5, 0.3)), "#C82E2E")
            for k in range(9):
                px, py = axe[min(len(axe) - 1, 3 + 4 * k)]
                s = 1 if k % 2 else -1
                l = 9.0 - 0.66 * k
                with repere(px, py, 1, (-38 if s > 0 else 38), s):
                    bractee = trace(
                        (-0.4, 0.9),
                        (0.40 * l, 2.0, 0.76 * l, 0.6),
                        (0.94 * l, -0.2, l, -1.2),
                        (0.6 * l, -1.4, -0.2, -1.0),
                    )
                    remplir(
                        bractee, degrade(0, 0, l, 0, "#E2242E", "#FF4E3E", "#FFB23E")
                    )
                    courbe(-0.2, -0.95, 0.6 * l, -1.4, l, -1.2, "#FFE24E", 0.5)
                    courbe(0.5 * l, -1.26, 0.8 * l, -1.4, l, -1.2, "#6EC24E", 0.34)
                    courbe(
                        0.4,
                        0.8,
                        0.4 * l,
                        1.3,
                        0.74 * l,
                        0.2,
                        rgba("#8E0E2E", 150),
                        0.26,
                    )

    def feuilles_larges():
        for x, y, a, l, w, c in (
            (3, 92, -104, 34, 4.4, "#1E7E46"),
            (9, 94, -74, 27, 4.0, "#2E9A4E"),
            (-1, 88, -58, 24, 3.6, "#1E6E42"),
            (31, 95, -58, 17, 3.0, "#2E9A4E"),
            (6, 95, -28, 20, 3.2, "#46AE52"),
            (14, 96, -140, 18, 3.4, "#46AE52"),
        ):
            feuille(x, y, a, l, w, c, "#B8EC7E")

    def oriole(x, y, e, sens):
        """Oriole de Montserrat mâle : tête, dos et queue noirs, ventre d'or."""
        noir, gris = "#17141E", "#3E3A52"
        with repere(x, y, e, 0, sens):
            for k in range(5):  # longue queue
                plume(
                    -6.6,
                    2.4,
                    140 - 4 * k,
                    14.6 - 0.7 * k,
                    1.25,
                    (noir, "#262232", gris)[k % 3],
                    "#5E5A74",
                )
            for px in (0.6, 2.8):  # pattes
                ligne(px, 5.4, px + 0.5, 8.4, "#5E6A82", 0.5)
                for a in (-0.9, 0.1, 1.0):
                    courbe(
                        px + 0.5,
                        8.3,
                        px + 0.5 + 0.6 * a,
                        8.2,
                        px + 0.6 + a,
                        9.2,
                        "#5E6A82",
                        0.4,
                    )
            corps = trace(
                (6.8, -7.6),
                (9.4, -2.8, 6.6, 2.4),
                (3.4, 6.8, -2.0, 6.0),
                (-6.4, 5.0, -8.0, 3.4),
                (-6.0, -1.6, -1.0, -5.6),
                (2.0, -8.0, 6.8, -7.6),
            )
            remplir(corps, degrade(4, -8, -2, 7, "#FFE24E", "#FFC61E", "#F29A1E"))
            with decoupe(corps):
                remplir(
                    trace(
                        (-2, -12),
                        (12, -12),
                        (12, -1.6),
                        (7.0, -1.0, 5.4, -3.2),
                        (2.4, -4.6, -4, 0.4),
                    ),
                    noir,
                )
                for k in range(9):  # plastron frangé
                    t = k / 8
                    remplir(
                        trace(
                            (4.0 + 5.4 * t, -3.8 + 2.2 * t),
                            (4.6 + 5.0 * t, -0.2 + 1.2 * t),
                            (5.6 + 4.6 * t, -3.0 + 2.2 * t),
                        ),
                        noir,
                    )
            pelage(
                [(5.6, 1.2), (3.0, 3.6), (-1.0, 4.6)],
                1.8,
                1.4,
                -0.9,
                0.5,
                ("#FFF29E", "#F2A21E", "#FFE25E"),
                0.2,
                4,
                60,
            )
            aile = trace(
                (1.8, -5.6),
                (5.0, -3.4, 2.6, 0.2),
                (-1.6, 3.4, -9.6, 5.4),
                (-7.0, 0.4, -4.0, -2.8),
                (-1.4, -5.6, 1.8, -5.6),
            )
            remplir(aile, degrade(2, -6, -6, 4, gris, noir, noir))
            for k in range(6):
                courbe(
                    1.2 - 0.6 * k,
                    -2.0 + 0.7 * k,
                    -2.0 - 0.6 * k,
                    0.8 + 0.7 * k,
                    -7.0 - 0.3 * k,
                    3.4 + 0.3 * k,
                    rgba("#7E7A9E", 190),
                    0.24,
                )
            remplir(
                trace((1.8, -5.6), (3.8, -4.6, 3.0, -2.6), (1.0, -3.2, -0.4, -4.6)),
                "#FFD23E",
            )
            tete = trace(
                (1.8, -7.0),
                (1.4, -12.6, 6.4, -13.2),
                (10.6, -13.0, 11.0, -9.4),
                (11.0, -5.6, 7.4, -4.2),
                (3.6, -4.0, 1.8, -7.0),
            )
            remplir(tete, degrade(3, -13, 9, -4, gris, noir, noir))
            remplir(
                trace(
                    (10.4, -11.0), (13.6, -10.0, 16.4, -7.4), (13.0, -7.6, 10.6, -7.8)
                ),
                degrade(0, -11, 0, -7, "#8E9AB8", "#3E465E"),
            )
            ligne(10.8, -9.0, 15.8, -7.6, "#1E2232", 0.18)
            ovale(8.3, -9.7, 0.98, 0.98, "#6E6A8E")
            oeil(8.3, -9.7, 0.7, "#4E1E1E")

    # 1.6 -- Mascarade ---------------------------------------------------------

    def danseur(x, y, e, sens, tons):
        """Danseur masqué : haute mitre, plumes de paon et rubans."""
        a, b, c = tons
        alea = random.Random(int(x))
        with repere(x, y, e, 0, sens):
            halo(0, 0.2, 5.0, 0.8, "#0E3E2E", 190)
            remplir(
                ruban(
                    lisser([(-0.8, -9), (-1.6, -4.6), (-1.0, -0.8)], 7), (1.6, 1.1, 0.7)
                ),
                b,
            )
            remplir(
                trace((-1.8, -0.9), (-0.4, -0.9), (0.8, 0.2), (-1.8, 0.2)), "#2A1A2E"
            )
            remplir(
                ruban(
                    lisser([(0.8, -9), (4.0, -7.4), (3.4, -3.4)], 7), (1.7, 1.2, 0.7)
                ),
                mix(b, "#FFFFFF", 0.2),
            )
            with repere(3.4, -3.3, 1, 26):
                remplir(trace((-0.8, 0), (0.7, 0), (1.9, 1.1), (-0.8, 1.1)), "#2A1A2E")
            for (x1, y1), (x2, y2), (x3, y3) in (
                ((1.6, -15.4), (4.4, -15.6), (6.2, -19.4)),
                ((-1.6, -15.4), (-4.6, -13.4), (-6.4, -16.0)),
            ):
                remplir(
                    ruban(lisser([(x1, y1), (x2, y2), (x3, y3)], 7), (1.2, 1.1, 0.7)), a
                )
                for t in (0.35, 0.65, 0.95):  # rubans des manches
                    px, py = x1 + (x3 - x1) * t, y1 + (y2 - y1) * t
                    for k in range(3):
                        courbe(
                            px,
                            py,
                            px + 0.4 * k,
                            py + 1.4,
                            px - 0.5 + 0.5 * k,
                            py + 3.0,
                            (c, b, "#FFFFFF")[k],
                            0.4,
                        )
                ovale(x3, y3, 0.75, 0.75, "#FFFFFF")
            courbe(6.2, -19.6, 9.6, -23.6, 12.4, -19.4, "#5E3A2E", 0.26)  # fouet
            remplir(
                trace(
                    (-2.4, -16.0),
                    (0, -17.0, 2.4, -16.0),
                    (2.9, -11.8, 3.3, -8.0),
                    (0, -6.9, -3.3, -8.0),
                    (-2.9, -11.8, -2.4, -16.0),
                ),
                a,
            )
            for j in range(5):  # rangs de rubans
                for k in range(8):
                    px = -2.7 + 0.76 * k
                    courbe(
                        px,
                        -15.4 + 1.7 * j,
                        px + 0.4,
                        -14.6 + 1.7 * j,
                        px + alea.uniform(-0.4, 0.5),
                        -13.2 + 1.7 * j,
                        (a, b, c, "#FFFFFF", "#FFE24E")[(j + k) % 5],
                        0.52,
                    )
            ovale(0, -18.0, 1.9, 2.1, "#FFD9C8")  # masque peint
            for s in (-1, 1):
                ovale(0.8 * s, -18.4, 0.42, 0.26, "#1E1A2E")
                courbe(0.35 * s, -19.1, 0.9 * s, -19.5, 1.4 * s, -19.0, "#1E1A2E", 0.24)
                ovale(1.05 * s, -17.4, 0.46, 0.4, "#FF8E8E")
            courbe(-0.6, -16.9, 0, -16.5, 0.6, -16.9, "#C81E3E", 0.36)
            for k in range(7):  # plumes de paon
                t = -90 + 13 * (k - 3)
                px, py = 0.6 * (k - 3) * 0.6, -26.4
                r = math.radians(t)
                x2, y2 = px + 5.0 * math.cos(r), py + 5.0 * math.sin(r)
                courbe(0, -24, px, py - 1, x2, y2, "#2E8E5E", 0.36)
                ovale(x2, y2, 0.78, 0.95, "#3EBE72")
                ovale(x2, y2, 0.5, 0.62, "#FFC83E")
                ovale(x2, y2, 0.28, 0.36, "#1E3EB2")
            mitre = trace(
                (-2.2, -19.4),
                (-2.0, -23.6, 0, -27.8),
                (2.0, -23.6, 2.2, -19.4),
                (0, -20.6, -2.2, -19.4),
            )
            remplir(
                mitre,
                degrade(-2, 0, 2, 0, mix(c, "#FFFFFF", 0.3), c, mix(c, "#2E1A3E", 0.3)),
            )
            trait(mitre, "#FFE27E", 0.3)
            for yy, r in ((-21.7, 0.5), (-23.4, 0.42), (-24.9, 0.34)):
                ovale(0, yy, r * 1.4, r * 1.4, "#FFE27E")
                ovale(0, yy, r, r, b)

    # 1.7 -- Grenouille des montagnes ------------------------------------------

    def grenouille(x, y, e):
        clair, moyen, sombre, bande = "#FFD28A", "#D98A3E", "#8E4A2A", "#5E2A22"
        with repere(x, y, e, 0, -1):
            halo(0, 0.4, 12, 1.4, "#0E3E2E", 200)
            # Cuisse arrière repliée
            remplir(
                trace(
                    (-3.0, -1.0),
                    (-4.0, -8.4, -9.4, -7.8),
                    (-13.0, -6.4, -11.4, -1.6),
                    (-8.0, 0.8, -3.0, -1.0),
                ),
                degrade(-10, -8, -6, 1, moyen, sombre),
            )
            for k in range(3):
                courbe(
                    -10.8 + 1.9 * k,
                    -6.6 - 0.3 * k,
                    -8.6 + 1.6 * k,
                    -4.4,
                    -8.8 + 1.9 * k,
                    -1.0,
                    bande,
                    0.7,
                )
            for a in (-0.9, 0, 0.9):
                courbe(
                    -8.6, -0.4, -4.4, 0.6 + 0.3 * a, -2.6, 0.5 + 0.6 * a, sombre, 0.7
                )
                ovale(-2.4, 0.5 + 0.6 * a, 0.44, 0.4, moyen)
            corps = trace(
                (-8.6, -6.4),
                (-3.4, -11.8, 2.2, -13.0),
                (7.4, -14.0, 10.4, -10.8),
                (11.8, -8.4, 9.2, -6.6),
                (7.0, -2.4, 1.6, -0.8),
                (-4.6, 0.2, -8.0, -2.0),
                (-9.8, -4.4, -8.6, -6.4),
            )
            remplir(corps, degrade(0, -13, 0, 0, clair, moyen, moyen, "#FFE8BE"))
            with decoupe(corps):
                for px, py, rx, ry in (
                    (-5.4, -8.0, 1.5, 1.0),
                    (-2.0, -9.6, 1.3, 1.0),
                    (1.6, -10.4, 1.3, 0.8),
                    (-3.6, -5.6, 1.0, 0.8),
                    (-6.6, -5.0, 0.9, 0.9),
                    (0.2, -7.4, 0.9, 0.7),
                ):
                    ovale(px, py, rx, ry, rgba(bande, 215))
                courbe(7.6, -9.6, 4.6, -9.0, 2.6, -5.6, bande, 0.8)
                halo(6.4, -5.0, 4.0, 2.6, "#FFF2CE", 210)
                halo(0, -1.0, 7.0, 2.0, "#FFF2CE", 200)
            courbe(10.6, -8.2, 8.0, -6.6, 4.4, -7.8, bande, 0.34)
            ovale(3.4, -8.6, 0.95, 1.05, degrade(0, -9.6, 0, -7.6, "#B86A3A", bande))
            # Patte avant
            remplir(
                ruban(
                    lisser([(2.6, -4.0), (5.4, -2.6), (4.6, 0.3)], 7), (1.7, 1.2, 0.7)
                ),
                degrade(0, -4, 0, 0, moyen, sombre),
            )
            for a in (-0.8, 0.2, 1.2):
                courbe(
                    4.6,
                    0.2,
                    5.4 + 0.5 * a,
                    0.2,
                    6.4 + 0.8 * a,
                    0.8 - 0.1 * a,
                    sombre,
                    0.6,
                )
                ovale(6.5 + 0.8 * a, 0.8 - 0.1 * a, 0.42, 0.38, moyen)
            ovale(6.6, -12.4, 2.1, 1.9, moyen)
            ovale(6.8, -12.4, 1.6, 1.55, "#FFC83E")
            ovale(6.9, -12.4, 1.1, 0.9, "#120A10")
            ovale(6.4, -12.9, 0.42, 0.42, "#FFFFFF")
            ovale(10.2, -10.0, 0.24, 0.2, bande)

    # 1.8 -- Frise et drapeau --------------------------------------------------

    def frise():
        """Madras vert, or et orange semé de trèfles."""
        remplir(rect(-1, 93.8, 102, 8), "#FFF6DE")
        p = 7.4
        for k in range(15):
            x = -2 + p * k
            remplir(rect(x, 93.8, 2.3, 8), rgba("#1E8E4E", 220))
            remplir(rect(x + 3.0, 93.8, 0.5, 8), rgba("#F28E2E", 230))
            remplir(rect(x + 6.1, 93.8, 0.5, 8), rgba("#F28E2E", 230))
        for y, h, c, a in (
            (94.4, 1.5, "#1E8E4E", 150),
            (99.0, 1.4, "#1E8E4E", 150),
            (96.4, 0.4, "#F2B82E", 220),
            (98.2, 0.4, "#F2B82E", 220),
        ):
            remplir(rect(-1, y, 102, h), rgba(c, a))
        for k in range(15):
            trefle(-2 + p * k + 4.8, 97.3, 1.05)
        remplir(rect(-1, 93.6, 102, 0.5), "#0E5E3E")

    def drapeau():
        l, h = 22.0, 11.0
        with cadre_drapeau(20.8, 10.4):
            painter.scale(10.4 / h, 10.4 / h)
            remplir(rect(0, 0, l, h), "#012169")
            union_jack(l / 2, h / 2)
            ecu = trace(
                (14.1, 2.7),
                (18.8, 2.7),
                (18.8, 6.4),
                (18.6, 7.9, 16.45, 8.6),
                (14.3, 7.9, 14.1, 6.4),
            )
            trait(ecu, "#FFFFFF", 0.3)
            remplir(ecu, "#00A2E0")
            with decoupe(ecu):
                remplir(rect(14, 6.4, 5, 3), "#A53F0E")
                remplir(rect(16.2, 3.0, 0.4, 4.6), "#4E1E12")
                remplir(rect(15.3, 3.4, 2.1, 0.36), "#4E1E12")
                remplir(
                    trace((16.7, 4.2), (17.3, 4.3), (17.7, 7.9), (16.6, 7.8)), "#0E8E3E"
                )
                ovale(16.95, 3.8, 0.28, 0.34, "#F2C8A2")
                courbe(17.15, 3.6, 17.5, 4.0, 17.3, 4.6, "#D29A2E", 0.24)
                ligne(16.8, 4.5, 16.3, 5.0, "#F2C8A2", 0.2)
                trait(
                    trace((15.3, 5.4), (15.6, 6.6, 16.5, 7.4), (16.5, 6.0, 15.3, 5.4)),
                    "#FFC83E",
                    0.24,
                )

    def drapeau_national():
        """Drapeau de l'État dont dépend le territoire, à côté du sien."""
        l, h = 20.8, 10.4
        with cadre_drapeau(l, h, 26.4):
            union_jack(l, h)

    # 1.9 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        mer()
        soufriere()
        panache()
        collines()
        cendres()
        plymouth()
        versant()
        feuilles_larges()
        heliconia(17.4, 95.0, 1.12, 1, 1)
        oriole(22.4, 57.0, 1.12, 1)
        for x, y, r, a in (
            (38, 89.4, 1.2, 8),
            (41.6, 91.2, 1.4, -12),
            (44.8, 88.8, 1.1, 20),
            (36.0, 92.2, 1.0, -8),
            (74.2, 91.6, 1.2, 10),
            (72.0, 88.8, 0.95, -14),
            (47.4, 91.8, 1.0, 4),
        ):
            trefle(x, y, r, a)
        danseur(48.4, 87.0, 0.78, -1, ("#E2304E", "#FFC23E", "#2E72E2"))
        danseur(60.0, 90.6, 0.9, 1, ("#2EA2D2", "#FF7E2E", "#C82E8E"))
        grenouille(87.0, 91.6, 1.0)
        frise()
        assombrir_bords("#1E1A3E", 80)
        drapeau()
        drapeau_national()
    finally:
        painter.restore()
