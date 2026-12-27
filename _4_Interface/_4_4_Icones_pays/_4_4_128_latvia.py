################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.128 – Lettonie                                                           #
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


def draw_latvia_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    Soir d'été en Lettonie : la Maison des Têtes noires de Riga, la flèche de
    Saint-Pierre et le monument de la Liberté regardent la Daugava, tandis que le
    château de brique de Turaida domine la forêt. Une chanteuse en costume joue du
    kokle, une bergeronnette grise se pose sur un bloc d'ambre au milieu des
    marguerites, au-dessus d'une frise inspirée de la ceinture de Lielvārde.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (66.0, 25.0)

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

    # 1.2 -- Ciel et Daugava ---------------------------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 66),
            degrade(0, 0, 0, 60, "#2E6EC8", "#7EB4EA", "#F2DCC0", "#FFD084", "#FFE9B4"),
        )
        halo(*SOLEIL, 52, 38, "#FFF2B8", 235)
        rayons(*SOLEIL, 30, 114, "#FFFBDC", 42)
        ovale(*SOLEIL, 5.4, 5.4, "#FFFEF0")
        alea = random.Random(1918)
        for x, y, l, h in ((41, 10, 12, 2.9), (87, 9, 12, 2.9), (13, 26, 10, 2.2)):
            nuage(x, y, l, h, "#FFFFFF", "#FFE9CC", "#A4B4DE", alea, 28)

    def foret():
        alea = random.Random(5)
        remplir(
            trace(
                (-2, 62),
                (12, 56.4, 30, 58.6),
                (50, 60.6, 66, 57.6),
                (76, 48.4, 90, 47.6),
                (98, 47.6, 102, 49.0),
                (102, 74),
                (-2, 74),
            ),
            degrade(0, 47, 0, 72, "#8EB25E", "#4E8A5A", "#2A5E58"),
        )
        for _ in range(nombre(150)):
            x = alea.uniform(60, 101)
            haut = 57.6 - 9.6 * min(1, max(0, (x - 64) / 18))
            y = alea.uniform(haut + 1.0, 68)
            h = alea.uniform(3.2, 5.2)
            c = alea.choice(("#2A6652", "#3E8456", "#5E9E56", "#1E5248"))
            remplir(
                trace(
                    (x - h * 0.24, y),
                    (x - h * 0.1, y - h * 0.5, x, y - h),
                    (x + h * 0.1, y - h * 0.5, x + h * 0.24, y),
                ),
                degrade(x - 1, 0, x + 1, 0, mix(c, "#F2E28E", 0.35), c),
            )

    def turaida(x, base, e):
        brique = ("#FFB086", "#D9663E", "#9E3A34", "#6A2636")
        with repere(x, base, e):
            remplir(
                trace(
                    (-9, 1),
                    (-9, -5.4),
                    (-6.8, -5.8),
                    (-6.2, -4.8),
                    (-4.4, -5.6),
                    (-3.6, -5.0),
                    (-3.6, 1),
                ),
                degrade(-9, 0, -3, 0, *brique[:3]),
            )
            corps = rect(-3.4, -18.4, 6.8, 19.4)
            remplir(corps, degrade(-3.4, 0, 3.4, 0, *brique))
            moellons(
                corps,
                (-3.4, -18.4, 3.4, 1),
                0.8,
                0.42,
                ("#FFC49A", "#8E3230", "#C8583A"),
                rgba("#7E2A32", 40),
                6,
                90,
            )
            remplir(rect(-3.9, -20.2, 7.8, 2.0), degrade(-3.9, 0, 3.9, 0, *brique))
            for k in range(6):
                remplir(rect(-3.5 + 1.25 * k, -19.7, 0.6, 0.9), "#4E1E30")
            remplir(
                trace((-4.5, -20.0), (0, -26.6), (4.5, -20.0)),
                degrade(-4.5, 0, 4.5, 0, "#C87A5E", "#8E4640", "#4E2A3E"),
            )
            ligne(0, -26.4, 0, -28.4, "#4E2A3E", 0.24)
            for y in (-15, -11, -7, -3):
                remplir(
                    trace(
                        (-0.42, y),
                        (-0.42, y - 1.2),
                        (0, y - 1.8, 0.42, y - 1.2),
                        (0.42, y),
                    ),
                    "#4E1E30",
                )
            remplir(rect(5.4, -8.4, 5.6, 9.4), degrade(5.4, 0, 11, 0, *brique[1:]))
            remplir(
                trace((4.8, -8.2), (6.4, -11.6), (10.0, -11.6), (11.6, -8.2)), "#7E3A3E"
            )
            for k in range(3):
                remplir(rect(6.2 + 1.5 * k, -6.6, 0.7, 1.4), "#4E1E30")

    def daugava():
        alea = random.Random(1020)
        remplir(
            rect(-1, 66.4, 102, 10),
            degrade(0, 66, 0, 76, "#FFE2AE", "#8EC4DE", "#3E8ABE"),
        )
        reflets(SOLEIL[0], 66.8, 76, ("#FFFFFF", "#FFF0C0"), alea, 110, 1.5)
        vagues(67, 76, ("#FFFFFF", "#D9F0F6", "#2E6EA6"), alea, 120)
        remplir(rect(-1, 65.6, 79, 1.4), degrade(0, 65, 0, 67, "#F2E2D2", "#A894A4"))

    # 1.3 -- Riga --------------------------------------------------------------

    def saint_pierre(x, base, e):
        """Nef de brique et flèche baroque à trois galeries, coq doré."""
        vert = ("#9EE0C0", "#4EA488", "#1E5E5E")
        with repere(x, base, e):
            remplir(
                trace((-7, 0), (-7, -9.4), (-3.6, -14), (3.6, -14), (7, -9.4), (7, 0)),
                degrade(-7, 0, 7, 0, "#E2A48E", "#B8705E", "#7E4456"),
            )
            remplir(
                rect(-3.4, -20, 6.8, 20),
                degrade(-3.4, 0, 3.4, 0, "#F2C4A8", "#C88470", "#8E4E5A"),
            )
            for y in (-3.4, -10.4, -16.4):
                for px in (-1.7, 1.7):
                    remplir(
                        trace(
                            (px - 0.6, y),
                            (px - 0.6, y - 2.2),
                            (px, y - 3.1, px + 0.6, y - 2.2),
                            (px + 0.6, y),
                        ),
                        "#4E2A42",
                    )
            y = -20
            for l, h in ((3.2, 4.4), (2.3, 3.8), (1.5, 3.2)):
                remplir(rect(-l * 1.1, y - 0.5, l * 2.2, 0.6), "#FFF2DC")
                remplir(
                    rect(-l * 0.74, y - h * 0.55, l * 1.48, h * 0.5),
                    degrade(-l, 0, l, 0, *vert),
                )
                for k in range(3):
                    remplir(
                        rect(-l * 0.52 + l * 0.42 * k, y - h * 0.5, l * 0.2, h * 0.42),
                        "#143E46",
                    )
                remplir(
                    trace(
                        (-l * 0.95, y - h * 0.52),
                        (-l * 1.0, y - h * 0.86, -l * 0.42, y - h * 0.92),
                        (-l * 0.5, y - h * 1.02),
                        (l * 0.5, y - h * 1.02),
                        (l * 0.42, y - h * 0.92),
                        (l * 1.0, y - h * 0.86, l * 0.95, y - h * 0.52),
                    ),
                    degrade(-l, 0, l, 0, *vert),
                )
                y -= h
            remplir(
                trace((-0.7, y + 0.2), (0, y - 7.4), (0.7, y + 0.2)),
                degrade(-0.7, 0, 0.7, 0, *vert),
            )
            ovale(0, y - 7.4, 0.42, 0.42, "#FFD23E")
            remplir(
                trace(
                    (-1.1, y - 8.2),
                    (-0.2, y - 8.0, 0.4, y - 9.2),
                    (0.9, y - 9.0),
                    (0.6, y - 7.9, -0.3, y - 7.7),
                ),
                "#FFD23E",
            )

    def liberte(x, base, e):
        """Monument de la Liberté : femme de cuivre levant trois étoiles d'or."""
        pierre = ("#FFFFFF", "#EADFD6", "#A898B0")
        with repere(x, base, e):
            for l, h, y in ((7.4, 1.4, 0), (5.6, 3.4, -1.4), (3.6, 4.2, -4.8)):
                remplir(rect(-l, y - h, 2 * l, h), degrade(-l, 0, l, 0, *pierre))
            for px in (-4.6, 4.6):
                ovale(px, -5.8, 0.8, 1.2, "#C4B4BC")
            for px in (-2.4, 0, 2.4):
                ovale(px, -6.4, 0.7, 1.7, "#D2C2C6")
            remplir(
                trace((-1.5, -8.8), (-1.05, -30), (1.05, -30), (1.5, -8.8)),
                degrade(-1.5, 0, 1.5, 0, *pierre),
            )
            cuivre = degrade(-1.4, 0, 1.4, 0, "#B4F0D2", "#5EB49A", "#2E7674")
            remplir(
                trace(
                    (-0.9, -30),
                    (-1.2, -33, -0.6, -35.0),
                    (0.6, -35.0),
                    (1.2, -33, 0.9, -30),
                ),
                cuivre,
            )
            ovale(0, -35.8, 0.55, 0.65, "#7ED2B4")
            for s in (-1, 1):
                courbe(s * 0.5, -34.6, s * 1.4, -36.6, s * 0.6, -38.6, "#5EB49A", 0.42)
            for k in (-1, 0, 1):
                remplir(etoile(0.95 * k, -39.3 - 0.4 * (k == 0), 0.72, 0.42), "#FFD23E")

    def pignon(x, base, l, h, etages, horloge):
        """Façade hanséatique à gradins : brique, chaînages blancs et volutes."""
        blanc = "#FFF4E2"
        murs = rect(x, base - h, l, h)
        remplir(murs, degrade(x, 0, x + l, 0, "#FFA06E", "#E2623E", "#B03E3A"))
        n = max(3, int(l / 3.0))
        for r in range(2):
            y = base - h * (0.52 if r else 0.04)
            remplir(rect(x - 0.3, y - h * 0.44, l + 0.6, 0.42), blanc)
            for k in range(n):
                px = x + l * (k + 0.5) / n
                remplir(rect(px - 0.86, y - h * 0.36, 1.72, h * 0.30), blanc)
                remplir(
                    rect(px - 0.6, y - h * 0.335, 1.2, h * 0.25),
                    degrade(0, y - 4, 0, y, "#5E7EB8", "#2A3E72"),
                )
                ligne(px, y - h * 0.33, px, y - h * 0.09, blanc, 0.16)
                ligne(px - 0.6, y - h * 0.22, px + 0.6, y - h * 0.22, blanc, 0.16)
        y, larg = base - h, l
        for i in range(etages):
            ht = h * 0.36 * (0.92**i)
            nl = larg * (0.78 if i < etages - 1 else 0.62)
            x0 = x + (l - larg) / 2
            corps = trace(
                (x0, y),
                (x0 + (larg - nl) * 0.12, y - ht * 0.7, x0 + (larg - nl) / 2, y - ht),
                (x0 + (larg + nl) / 2, y - ht),
                (x0 + larg - (larg - nl) * 0.12, y - ht * 0.7, x0 + larg, y),
            )
            remplir(corps, degrade(x, 0, x + l, 0, "#FFA06E", "#E2623E", "#B03E3A"))
            trait(corps, blanc, 0.36)
            remplir(rect(x0 - 0.3, y - 0.24, larg + 0.6, 0.5), blanc)
            for s in (0, 1):
                px = x0 + s * larg
                ovale(px, y - 0.75, 0.5, 0.5, blanc)
                remplir(
                    trace((px - 0.26, y - 1.0), (px, y - 2.3), (px + 0.26, y - 1.0)),
                    blanc,
                )
            m = max(1, int(nl / 1.9))
            for k in range(m):
                px = x0 + (larg - nl) / 2 + nl * (k + 0.5) / m
                if i == 1 and horloge and k == m // 2:
                    ovale(x + l / 2, y - ht * 0.5, 1.35, 1.35, blanc)
                    ovale(x + l / 2, y - ht * 0.5, 1.05, 1.05, "#2E5EA8")
                    for a, r in ((-60, 0.8), (40, 0.6)):
                        ligne(
                            x + l / 2,
                            y - ht * 0.5,
                            x + l / 2 + r * math.cos(math.radians(a)),
                            y - ht * 0.5 + r * math.sin(math.radians(a)),
                            "#FFD23E",
                            0.2,
                        )
                elif not (i == 1 and horloge and abs(px - x - l / 2) < 1.9):
                    remplir(
                        trace(
                            (px - 0.5, y - ht * 0.16),
                            (px - 0.5, y - ht * 0.6),
                            (px, y - ht * 0.82, px + 0.5, y - ht * 0.6),
                            (px + 0.5, y - ht * 0.16),
                        ),
                        blanc,
                    )
                    remplir(
                        trace(
                            (px - 0.28, y - ht * 0.22),
                            (px - 0.28, y - ht * 0.58),
                            (px, y - ht * 0.72, px + 0.28, y - ht * 0.58),
                            (px + 0.28, y - ht * 0.22),
                        ),
                        "#3E4E82",
                    )
            y -= ht
            larg = nl
        cx = x + l / 2
        remplir(
            trace((cx - larg / 2, y), (cx, y - larg * 0.7), (cx + larg / 2, y)), blanc
        )
        ligne(cx, y - larg * 0.5, cx, y - larg * 0.5 - 4.0, "#7E5A3A", 0.24)
        remplir(
            trace(
                (cx, y - larg * 0.5 - 3.8),
                (cx + 1.7, y - larg * 0.5 - 3.3),
                (cx, y - larg * 0.5 - 2.8),
            ),
            "#FFD23E",
        )

    def vieille_riga():
        alea = random.Random(1334)
        for x, l, h, c in (
            (-3, 6.4, 12, "#F6D28E"),
            (3.4, 5.4, 15, "#BFD8C4"),
            (8.8, 5.0, 13, "#F2B8A4"),
            (47.8, 4.2, 9.6, "#F6E2B8"),
            (59.2, 4.6, 9.0, "#C4CCE4"),
        ):
            remplir(
                rect(x, 66 - h, l, h),
                degrade(
                    x, 0, x + l, 0, mix(c, "#FFFFFF", 0.3), c, mix(c, "#4E3A6E", 0.3)
                ),
            )
            remplir(
                trace(
                    (x - 0.4, 66 - h + 0.1),
                    (x + l / 2, 66 - h - 4.4),
                    (x + l + 0.4, 66 - h + 0.1),
                ),
                degrade(x, 0, x + l, 0, "#E2825A", "#A84A42"),
            )
            for i in range(3):
                for j in range(2):
                    remplir(
                        rect(
                            x + l * (0.18 + 0.4 * j),
                            66 - h + 1.6 + 3.6 * i,
                            l * 0.22,
                            1.9,
                        ),
                        alea.choice(("#4E5E8E", "#FFE29A", "#5E6E9E")),
                    )

    # 1.4 -- Chanteuse au kokle ------------------------------------------------

    def chanteuse(x, y, e):
        peau, blond = "#FAD8BA", "#E9B45E"
        with repere(x, y, e):
            halo(0, 0.4, 9.4, 1.3, "#1E4A3E", 200)
            for px in (-1.5, 1.5):
                ovale(px, 0, 1.4, 0.6, "#5E3A2E")
            jupe = trace(
                (-3.0, -17),
                (-5.6, -9, -8.0, -1.8),
                (-4, 0.2, 0, -0.2),
                (4, 0.2, 8.0, -1.8),
                (5.6, -9, 3.0, -17),
            )
            remplir(jupe, degrade(-8, 0, 8, 0, "#E2445A", "#B8203E", "#7E1032"))
            with decoupe(jupe):
                for k in range(-7, 8):  # rayures tissées
                    c = ("#FFD23E", "#2E8A5E", "#FFFFFF", "#2E4E9E")[k % 4]
                    courbe(k * 0.42, -17, k * 0.78, -9, k * 1.18, 0.4, c, 0.42)
                courbe(-9, -2.6, 0, -0.6, 9, -2.6, "#241E4E", 1.1)
                courbe(-9, -2.6, 0, -0.6, 9, -2.6, "#FFD23E", 0.3)
            # Villaine blanche brodée
            cape = trace(
                (-3.6, -26.4),
                (-7.0, -23, -7.6, -14.0),
                (-7.2, -7.4),
                (-4.0, -8.2),
                (-2.6, -17),
                (0, -25),
                (2.6, -17),
                (4.0, -8.2),
                (7.2, -7.4),
                (7.6, -14.0),
                (7.0, -23, 3.6, -26.4),
                (0, -27.6, -3.6, -26.4),
            )
            blouse = trace(
                (-3.2, -26.2),
                (0, -25, 3.2, -26.2),
                (3.2, -21, 2.9, -16.6),
                (-2.9, -16.6),
                (-3.2, -21, -3.2, -26.2),
            )
            remplir(blouse, degrade(-3, 0, 3, 0, "#FFFFFF", "#EDE4EC"))
            remplir(cape, degrade(-7, 0, 7, 0, "#FFFFFF", "#F6EEE6", "#CFC0D2"))
            for s in (-1, 1):
                trait(
                    trace(
                        (s * 0.3, -24.8), (s * 2.8, -17), (s * 4.2, -8.6), ferme=False
                    ),
                    "#C8203E",
                    0.62,
                )
                trait(
                    trace(
                        (s * 0.8, -24.6), (s * 3.3, -17), (s * 4.7, -8.4), ferme=False
                    ),
                    "#2E8A5E",
                    0.24,
                )
                for k in range(8):
                    ovale(
                        s * (4.3 + 0.4 * k),
                        -8.2 + 0.09 * k,
                        0.24,
                        0.24,
                        ("#C8203E", "#2E4E9E")[k % 2],
                    )
            # Ceinture de Lielvārde
            remplir(rect(-3.1, -17.6, 6.2, 1.5), "#FFFFFF")
            for k in range(6):
                remplir(
                    trace(
                        (-2.9 + 1.0 * k, -16.85),
                        (-2.4 + 1.0 * k, -17.4),
                        (-1.9 + 1.0 * k, -16.85),
                        (-2.4 + 1.0 * k, -16.3),
                    ),
                    "#C8102E",
                )
            remplir(
                trace((-1.6, -16.2), (-0.6, -16.2), (-0.9, -8.0), (-2.1, -8.0)),
                "#FFFFFF",
            )
            for k in range(5):
                remplir(
                    trace(
                        (-1.7 - 0.06 * k, -14.6 + 1.5 * k),
                        (-1.2 - 0.07 * k, -15.3 + 1.5 * k),
                        (-0.75 - 0.05 * k, -14.6 + 1.5 * k),
                        (-1.25 - 0.07 * k, -13.9 + 1.5 * k),
                    ),
                    "#C8102E",
                )
            # Kokle tenu en travers
            with repere(0.4, -13.6, 1, -14):
                caisse = trace(
                    (-8.6, 1.5),
                    (-8.9, -0.6),
                    (6.6, -3.0),
                    (8.4, -2.0),
                    (8.0, 1.0),
                    (-7.4, 2.4),
                )
                remplir(caisse, degrade(-8, 0, 8, 0, "#F6CC8A", "#D2934E", "#8E5430"))
                trait(caisse, "#6E3E26", 0.2)
                for k in range(9):
                    ligne(
                        -8.0 + 0.1 * k,
                        -0.2 + 0.22 * k,
                        6.6 + 0.12 * k,
                        -2.5 + 0.36 * k,
                        "#FFFBEA",
                        0.11,
                    )
                corolle(-0.6, 0.1, 1.05, 8, 0, "#6E3E26", "#6E3E26", 0.36, 0.4)
            for pts, m in (
                ([(-3.6, -24.4), (-6.2, -18.6), (-3.0, -14.6)], 1),
                ([(3.6, -24.4), (7.0, -20.0), (5.0, -16.8)], -1),
            ):
                remplir(
                    ruban(lisser(pts, 8), (2.0, 2.0, 1.2)),
                    degrade(0, -25, 0, -14, "#FFFFFF", "#E2D6E6"),
                )
                ovale(*pts[2], 0.85, 0.75, peau)
                for k in range(3):
                    courbe(
                        pts[2][0],
                        pts[2][1],
                        pts[2][0] + m * 0.8,
                        pts[2][1] + 0.1 + 0.2 * k,
                        pts[2][0] + m * 1.4,
                        pts[2][1] + 0.5 + 0.3 * k,
                        peau,
                        0.32,
                    )
            ovale(0, -23.4, 1.25, 1.25, "#E9EEF2")  # fibule d'argent
            ovale(0, -23.4, 0.85, 0.85, "#A8B4C4")
            for k in range(6):
                ovale(
                    0.85 * math.cos(1.047 * k),
                    -23.4 + 0.85 * math.sin(1.047 * k),
                    0.26,
                    0.26,
                    "#D21E3C",
                )
            for s in (-1, 1):  # nattes
                axe = lisser([(s * 1.9, -30), (s * 3.4, -26.4), (s * 3.0, -20.4)], 9)
                for i, (px, py) in enumerate(axe[::2]):
                    ovale(
                        px,
                        py,
                        0.85 - 0.03 * i,
                        0.72,
                        (blond, mix(blond, "#8E5A2E", 0.3))[i % 2],
                    )
            remplir(rect(-0.8, -27.6, 1.6, 2.4), mix(peau, "#B87A5E", 0.35))
            visage = trace(
                (-2.4, -30.6),
                (-2.4, -27.4, 0, -26.6),
                (2.4, -27.4, 2.4, -30.6),
                (2.4, -33.4, 0, -33.4),
                (-2.4, -33.4, -2.4, -30.6),
            )
            remplir(visage, degrade(-2.4, 0, 2.4, 0, "#FFE6CE", peau, "#EDBE9E"))
            for s in (-0.95, 0.95):
                courbe(s - 0.45, -30.5, s, -31.0, s + 0.45, -30.5, "#3A2A4E", 0.26)
                courbe(
                    s - 0.5,
                    -31.7,
                    s,
                    -32.1,
                    s + 0.5,
                    -31.7,
                    mix(blond, "#7E4A2A", 0.4),
                    0.22,
                )
                ovale(s * 1.5, -29.3, 0.55, 0.36, rgba("#F26E7E", 120))
            ovale(0, -28.5, 0.62, 0.5, "#A81E36")
            courbe(-0.5, -28.7, 0, -28.4, 0.5, -28.7, "#FFFFFF", 0.17)
            courbe(
                0.05, -30.2, 0.35, -29.6, -0.1, -29.5, mix(peau, "#A8604E", 0.5), 0.17
            )
            remplir(
                trace(
                    (-2.5, -30.2),
                    (-3.0, -34.0, 0, -34.0),
                    (3.0, -34.0, 2.5, -30.2),
                    (2.0, -32.4, 0, -32.8),
                    (-2.0, -32.4, -2.5, -30.2),
                ),
                blond,
            )
            couronne = trace(
                (-2.7, -32.2),
                (0, -33.6, 2.7, -32.2),
                (2.9, -35.0),
                (0, -36.4, -2.9, -35.0),
            )
            remplir(couronne, degrade(-3, 0, 3, 0, "#E2344A", "#A8122E"))
            for k in range(9):
                t = k / 8
                ovale(
                    -2.5 + 5.0 * t,
                    -33.6 - 0.95 * math.sin(math.pi * t),
                    0.3,
                    0.3,
                    ("#FFFFFF", "#FFD23E")[k % 2],
                )
                ovale(
                    -2.8 + 5.6 * t,
                    -35.1 - 1.0 * math.sin(math.pi * t),
                    0.34,
                    0.34,
                    "#FFE9A4",
                )

    # 1.5 -- Bergeronnette, ambre et marguerites -------------------------------

    def pre():
        alea = random.Random(23)
        remplir(
            trace(
                (-2, 74.6),
                (18, 71.8, 40, 74.4),
                (66, 77.4, 102, 73.0),
                (102, 96),
                (-2, 96),
            ),
            degrade(0, 72, 0, 95, "#D9E27E", "#8EC05A", "#3E8A52", "#1E5A48"),
        )
        herbes(
            380,
            (-1, 76, 101, 94),
            3.0,
            ("#E9EE9A", "#7EB44E", "#2F7E4A", "#FFF2B0"),
            alea,
            0.3,
        )

    def ambre(x, y, e):
        with repere(x, y, e):
            halo(0, 3.6, 13, 1.8, "#1E4A3E", 220)
            bloc = trace(
                (-11.4, 3.6),
                (-12.4, -0.4, -9.4, -3.2),
                (-5, -5.6, 1.4, -5.0),
                (8.2, -5.0, 11.0, -1.2),
                (12.6, 2.6, 10.6, 4.2),
                (0, 5.8, -11.4, 3.6),
            )
            remplir(
                bloc, radial(-3, -3, 14, "#FFF2A4", "#FFC23E", "#F2861E", "#A84A12")
            )
            with decoupe(bloc):
                for x1, y1, r in ((-7, 1, 2.6), (3, 2.4, 3.0), (7.4, -1.4, 1.8)):
                    halo(x1, y1, r, r * 0.7, "#FFE98E", 190)
                for px, py, r in (
                    (-4, -1, 0.42),
                    (-2.6, 1.4, 0.3),
                    (5.4, 0.4, 0.42),
                    (1.4, -2.6, 0.26),
                    (8.4, 1.6, 0.3),
                ):
                    ovale(px, py, r, r, rgba("#FFFBDC", 200))
                courbe(-10, -1, -7, -4.4, -1, -4.4, rgba("#FFFFFF", 200), 0.62)
                # Fourmi fossile
                for px, r in ((0.2, 0.55), (1.2, 0.42), (2.5, 0.8)):
                    ovale(px, 0.3, r, r * 0.72, "#6E2A12")
                for k in range(3):
                    for s in (-1, 1):
                        trait(
                            trace(
                                (1.0 + 0.3 * k, 0.3),
                                (0.6 + 0.8 * k, 0.3 + s * 1.0),
                                (0.2 + 1.2 * k, 0.3 + s * 1.5),
                                ferme=False,
                            ),
                            "#6E2A12",
                            0.14,
                        )

    def bergeronnette(x, y, e):
        nuit, gris, blanc = "#1A1A2E", "#8E9AB4", "#FFFFFF"
        with repere(x, y, e):
            for px, d in ((-0.4, -0.7), (1.7, 1.0)):
                ligne(px, -4.4, px + d * 0.4, -0.3, "#241E30", 0.36)
                for a in (-1.0, 0.2, 1.1):
                    courbe(
                        px + d * 0.4,
                        -0.3,
                        px + d * 0.4 + a * 0.6,
                        -0.4,
                        px + d * 0.4 + a,
                        0.2,
                        "#241E30",
                        0.3,
                    )
            for k, (c, w) in enumerate(
                ((blanc, 0.95), (nuit, 0.85), ("#3A3A56", 0.6))
            ):  # longue queue
                plume(-6.0, -8.0 + 0.24 * k, 164 - 2.4 * k, 14.6 - 0.5 * k, w, c)
            corps = trace(
                (-7.4, -8.2),
                (-6.4, -12.4, -1.0, -13.6),
                (1.6, -14.0, 3.0, -15.4),
                (5.6, -14.4, 6.6, -10.4),
                (6.4, -5.6, 1.6, -4.0),
                (-3.6, -3.6, -7.4, -8.2),
            )
            remplir(corps, degrade(0, -14, 0, -4, gris, "#E2E6F0", blanc, "#D2CCDE"))
            with decoupe(corps):
                pelage(
                    [(-3, -6), (2, -5.6), (5, -8)],
                    1.4,
                    1.2,
                    -1.0,
                    0.4,
                    ("#C4C0D4", blanc),
                    0.13,
                    3,
                    60,
                )
            dos = trace(
                (-7.4, -8.4),
                (-5.6, -12.8, -0.8, -13.8),
                (1.6, -14.2, 2.6, -15.2),
                (3.0, -12.4, 0.8, -10.6),
                (-3, -8.4, -7.4, -8.4),
            )
            remplir(dos, degrade(0, -15, 0, -8, "#B4C0D6", gris, "#5E6A8A"))
            # Aile repliée
            for k in range(7):
                plume(
                    1.6 - 0.55 * k,
                    -11.4 + 0.44 * k,
                    162 - 1.2 * k,
                    7.6 + 0.6 * k,
                    0.72,
                    (nuit, "#2E2E4A")[k % 2],
                    blanc,
                )
            for k in range(6):
                plume(
                    2.6 - 0.75 * k,
                    -11.8 + 0.3 * k,
                    156,
                    3.0,
                    0.72,
                    ("#5E6A8A", "#7E8AA8")[k % 2],
                    blanc,
                )
            for k in range(5):
                plume(1.4 - 0.95 * k, -10.4 + 0.34 * k, 152, 1.9, 0.5, blanc)
            # Tête : masque blanc, calotte et bavette noires
            tete = trace(
                (2.2, -13.6),
                (1.6, -18.0, 4.6, -19.0),
                (8.0, -19.4, 8.8, -16.6),
                (9.0, -14.4, 7.0, -13.4),
                (5.2, -11.6, 2.2, -13.6),
            )
            remplir(tete, blanc)
            with decoupe(tete):
                remplir(
                    trace(
                        (1, -13),
                        (1.2, -20.4),
                        (6.8, -20.4),
                        (6.2, -17.6, 4.4, -17.4),
                        (3.4, -16.6, 3.2, -13),
                    ),
                    nuit,
                )
            bavette = trace(
                (7.6, -14.8),
                (6.6, -13.6, 4.0, -14.2),
                (3.4, -10.6, 5.2, -8.4),
                (7.4, -9.6, 7.8, -12.6),
                (8.0, -13.8, 7.6, -14.8),
            )
            remplir(bavette, degrade(0, -15, 0, -8, nuit, "#2E2E4A"))

            remplir(trace((8.5, -17.0), (12.0, -15.9), (8.5, -15.4)), "#1A1A2E")
            ligne(8.6, -16.2, 11.4, -15.95, "#6E6A8A", 0.13)
            ovale(6.5, -16.6, 0.72, 0.72, "#1A1A2E")
            ovale(6.72, -16.85, 0.24, 0.24, "#FFFFFF")

    def marguerite(x, y, r, pied, aplati=0.86, bete=False):
        courbe(x, y, x + 0.6, (y + pied) / 2, x, pied, "#3E8A4E", 0.24 + 0.1 * r)
        feuille(x + 0.2, (y + pied) / 2 + 1, -34, 2.4, 0.42, "#4E9A56", "#A8D47E")
        corolle(x, y, r, 17, 5, "#FFFFFF", "#F6F2FA", 0.17, 0.15, aplati)
        ovale(x, y, r * 0.3, r * 0.27, "#F2A81E")
        ovale(x - r * 0.06, y - r * 0.06, r * 0.2, r * 0.17, "#FFD84E")
        if bete:  # coccinelle à deux points
            with repere(x + r * 0.55, y - r * 0.35, 1, 28):
                ovale(0.95, 0, 0.42, 0.5, "#1A1420")
                ovale(0, 0, 1.15, 0.92, "#E2261E")
                ligne(-1.1, 0, 1.0, 0, "#1A1420", 0.15)
                for s in (-1, 1):
                    ovale(-0.05, s * 0.45, 0.26, 0.24, "#1A1420")
                    courbe(1.2, s * 0.2, 1.7, s * 0.3, 1.8, s * 0.7, "#1A1420", 0.12)

    def lielvarde():
        """Frise de signes géométriques rouge et blanc, comme la ceinture ancienne."""
        remplir(rect(-1, 94.2, 102, 7), "#FFF6EA")
        rouge = "#B8142E"
        for y, h in ((94.2, 0.6), (95.1, 0.24), (99.0, 0.24), (99.5, 0.6)):
            remplir(rect(-1, y, 102, h), rouge)
        for i in range(14):
            x, m = 7.7 * i, 97.2
            if i % 2:
                remplir(
                    etoile(x, m, 1.85, 0.5, 8), rouge
                )  # auseklis, l'étoile du matin
                remplir(etoile(x, m, 0.95, 0.5, 8), "#FFF6EA")
                ovale(x, m, 0.26, 0.26, rouge)
            else:
                for a in (1.65, 0.95):  # losanges emboîtés
                    trait(
                        trace((x - a, m), (x, m - a), (x + a, m), (x, m + a)),
                        rouge,
                        0.42,
                    )
                ovale(x, m, 0.34, 0.34, rouge)
            for s in (-1, 1):
                trait(
                    trace(
                        (x + 3.85 + s * 0.75, m - 1.5),
                        (x + 3.85, m - 0.75),
                        (x + 3.85 + s * 0.75, m),
                        (x + 3.85, m + 0.75),
                        (x + 3.85 + s * 0.75, m + 1.5),
                        ferme=False,
                    ),
                    rouge,
                    0.36,
                )

    # 1.6 -- Drapeau -----------------------------------------------------------

    def drapeau():
        l, h = 22.0, 11.0
        with cadre_drapeau(l, h):
            painter.fillRect(QRectF(0, 0, l, h), QColor("#9D2235"))
            painter.fillRect(QRectF(0, h * 0.4, l, h * 0.2), QColor("#FFFFFF"))

    # 1.7 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        foret()
        turaida(88, 50.6, 0.86)
        volee(((56, 19, 0.6), (53, 21, 0.45), (75, 18, 0.45)), "#5E6E9E")
        saint_pierre(54.4, 66.2, 0.94)
        vieille_riga()
        pignon(33.2, 66.0, 14.6, 13.6, 4, True)
        pignon(21.6, 66.0, 11.2, 11.0, 3, False)
        liberte(70.6, 66.4, 0.84)
        daugava()
        pre()
        chanteuse(15.6, 92.4, 0.96)
        ambre(71, 88.6, 0.98)
        bergeronnette(71.6, 84.6, 1.36)
        for x, y, r, b in (
            (93.6, 79.6, 3.6, True),
            (36.0, 83.4, 3.2, False),
            (87.6, 87.4, 2.9, False),
            (43.6, 88.0, 2.7, False),
            (98.6, 87.8, 2.7, False),
            (52.4, 85.8, 2.4, False),
            (30.0, 89.6, 2.4, False),
            (3.4, 88.8, 2.5, False),
        ):
            marguerite(x, y, r, 94.6, 0.86, b)
        lielvarde()
        assombrir_bords("#1E2A5E", 85)
        drapeau()
    finally:
        painter.restore()
