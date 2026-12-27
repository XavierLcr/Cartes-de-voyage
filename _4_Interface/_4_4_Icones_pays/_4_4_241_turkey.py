################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.241 – Turquie                                                            #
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


def draw_turkey_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    Aube turque : Sainte-Sophie et ses minarets se reflètent dans le Bosphore,
    où passe un vapur, tandis que les montgolfières s'élèvent des cheminées de
    fées de Cappadoce. Un derviche tourneur s'élance sur le marbre, un chat de
    Van aux yeux vairons garde le thé sur son kilim et les tulipes fleurissent
    au-dessus d'une frise en faïence d'Iznik.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (54.0, 40.0)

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
            QRectF(0, 0, 100, 62),
            degrade(0, 0, 0, 58, "#2E4EA8", "#7E86D2", "#EAA4B4", "#FFC494", "#FFE9B4"),
        )
        halo(*SOLEIL, 54, 40, "#FFF4C4", 240)
        rayons(*SOLEIL, 30, 112, "#FFFBE4", 34)
        ovale(*SOLEIL, 5.8, 5.8, "#FFFFEE")
        alea = random.Random(1453)
        for x, y, l, h in ((40, 9, 10, 2.6), (10, 27, 9, 2.4), (90, 7, 9, 2.6)):
            nuage(x, y, l, h, "#FFF6F0", "#FFD2C4", "#A89ED2", alea, 28)

    def montgolfiere(x, y, r, c1, c2, c3):
        ballon = trace(
            (x, y - r),
            (x + r * 1.24, y - r, x + r * 1.1, y + r * 0.24),
            (x + r * 0.7, y + r * 0.9, x + r * 0.26, y + r * 1.3),
            (x - r * 0.26, y + r * 1.3),
            (x - r * 0.7, y + r * 0.9, x - r * 1.1, y + r * 0.24),
            (x - r * 1.24, y - r, x, y - r),
        )
        remplir(ballon, c1)
        with decoupe(ballon):
            for k in range(-2, 3):  # fuseaux
                a, b = k * 0.46 - 0.12, k * 0.46 + 0.12
                remplir(
                    trace(
                        (x, y - r),
                        (x + a * r * 2.3, y - r * 0.5, x + a * r * 2.1, y + r * 0.2),
                        (x + a * r * 1.4, y + r, x + a * r * 0.5, y + r * 1.4),
                        (x + b * r * 0.5, y + r * 1.4),
                        (x + b * r * 1.4, y + r, x + b * r * 2.1, y + r * 0.2),
                        (x + b * r * 2.3, y - r * 0.5, x, y - r),
                    ),
                    c2,
                )
            remplir(
                trace(
                    (x - 2 * r, y - r * 0.1),
                    (x, y + r * 0.26, x + 2 * r, y - r * 0.1),
                    (x + 2 * r, y + r * 0.14),
                    (x, y + r * 0.52, x - 2 * r, y + r * 0.14),
                ),
                c3,
            )
            remplir(
                ballon,
                degrade(
                    x - r,
                    0,
                    x + r,
                    0,
                    rgba("#FFFFFF", 120),
                    rgba("#FFFFFF", 0),
                    rgba("#3A1E5E", 120),
                ),
            )
        remplir(rect(x - r * 0.2, y + r * 1.62, r * 0.4, r * 0.3), "#7E4E34")
        for s in (-1, 1):
            ligne(
                x + s * r * 0.24,
                y + r * 1.3,
                x + s * r * 0.18,
                y + r * 1.64,
                "#7E4E34",
                r * 0.03,
            )
        ovale(x, y + r * 1.4, r * 0.08, r * 0.12, "#FFE46E")

    # 1.3 -- Bosphore et pont --------------------------------------------------

    def bosphore():
        alea = random.Random(1973)
        remplir(
            trace(
                (-2, 54),
                (20, 50.6, 42, 52),
                (56, 49.4, 74, 52),
                (90, 50, 102, 53),
                (102, 60),
                (-2, 60),
            ),
            degrade(0, 50, 0, 59, "#A88EB8", "#8E9AAE"),
        )
        for i in range(34):  # collines d'Asie, maisons et cyprès
            x = 38 + i * 1.05
            h = alea.uniform(0.9, 2.2)
            remplir(
                rect(x, 55.8 - h - 1.4 * math.sin(i * 0.2), 0.9, h + 2),
                rgba(alea.choice(("#F2C4AE", "#D9A8AE", "#FFE4C4", "#B48EA8")), 210),
            )
        remplir(
            rect(-1, 56, 102, 24),
            degrade(0, 56, 0, 76, "#FFD9AE", "#7EBCC8", "#2F8EB4", "#1E5E94"),
        )
        reflets(54, 57, 74, ("#FFF6D2", "#FFDCA4"), alea, 38, 4.2)
        vagues(57.4, 76, ("#FFFFFF", "#C4ECF2", "#1E5E94"), alea, 170, -1, 101)
        # Pont suspendu
        rouge = "#C83E4E"
        for px in (47, 66):
            for d in (-0.8, 0.8):
                ligne(px + d, 57.4, px + d * 0.8, 40.4, rouge, 0.42)
            for y in (41, 45, 49.6):
                ligne(px - 0.8, y, px + 0.8, y, rouge, 0.34)
        cable = trace(
            (36, 53),
            (43, 47, 47, 40.8),
            (56.5, 59.4, 66, 40.8),
            (70, 47, 78, 53),
            ferme=False,
        )
        trait(cable, rouge, 0.26)
        for k in range(1, 19):
            t = k / 19
            y = 40.8 * (1 - t) ** 2 + 2 * 59.4 * t * (1 - t) + 40.8 * t * t
            ligne(47 + 19 * t, y, 47 + 19 * t, 52.2, rgba(rouge, 170), 0.11)
        courbe(34, 53.4, 56.5, 51.0, 80, 53.4, "#8E3A54", 0.62)

    def vapur(x, y, e):
        """Le ferry blanc du Bosphore."""
        with repere(x, y, e):
            halo(0, 0.8, 13, 1.1, "#16406E", 180)
            remplir(
                trace(
                    (-12, -2.6), (11.4, -2.6), (13.6, -3.6), (11.0, 0.8), (-10.6, 0.8)
                ),
                degrade(0, -3, 0, 1, "#FFFFFF", "#C8D2E2"),
            )
            remplir(
                trace((-11.4, -0.4), (11.8, -0.4), (11.0, 0.8), (-10.6, 0.8)), "#C8323E"
            )
            remplir(rect(-10.4, -5.4, 19.6, 2.8), "#FFFFFF")
            remplir(rect(-8.6, -7.8, 15.6, 2.4), "#FFF2DC")
            for k in range(15):
                remplir(rect(-9.8 + k * 1.26, -4.8, 0.8, 1.2), "#2E5E8E")
            for k in range(11):
                remplir(rect(-8.0 + k * 1.34, -7.3, 0.9, 1.1), "#2E5E8E")
            remplir(rect(-10.8, -5.7, 20.4, 0.42), "#E9A24E")
            remplir(rect(-9.0, -8.1, 16.4, 0.42), "#E9A24E")
            remplir(rect(3.4, -9.8, 3.2, 1.8), "#FFFFFF")
            remplir(
                trace((-2.6, -8), (-2.2, -12.2), (0.2, -12.2), (0.4, -8)),
                degrade(-2.6, 0, 0.4, 0, "#FFC83E", "#D98A1E"),
            )
            remplir(rect(-2.3, -12.2, 2.6, 1.1), "#241E2E")
            ligne(8.4, -5.6, 8.4, -9.6, "#5E6E8E", 0.2)
            remplir(trace((8.4, -9.6), (10.8, -9.2), (8.4, -8.0)), "#E30A17")
            for k in range(5):
                halo(
                    -3.6 - k * 1.7,
                    -13.4 - 0.5 * k,
                    1.5 + 0.35 * k,
                    0.9 + 0.2 * k,
                    "#FFFFFF",
                    150 - 22 * k,
                )

    # 1.4 -- Sainte-Sophie -----------------------------------------------------

    def minaret(x, base, h, clair="#FFF6EA", ombre="#B4A0B8", l=0.95):
        remplir(
            rect(x - l * 1.25, base - h * 0.26, l * 2.5, h * 0.26),
            degrade(x - l, 0, x + l, 0, clair, ombre),
        )
        remplir(
            trace(
                (x - l * 0.8, base - h * 0.25),
                (x - l * 0.72, base - h * 0.76),
                (x + l * 0.72, base - h * 0.76),
                (x + l * 0.8, base - h * 0.25),
            ),
            degrade(x - l, 0, x + l, 0, clair, ombre),
        )
        for t in (0.6, 0.76):  # balcons du muezzin
            remplir(
                trace(
                    (x - l * 0.7, base - h * t + 0.6),
                    (x - l * 1.3, base - h * t),
                    (x - l * 1.3, base - h * t - 0.5),
                    (x + l * 1.3, base - h * t - 0.5),
                    (x + l * 1.3, base - h * t),
                    (x + l * 0.7, base - h * t + 0.6),
                ),
                degrade(x - l, 0, x + l, 0, "#FFFFFF", ombre),
            )
        remplir(
            rect(x - l * 0.6, base - h * 0.84, l * 1.2, h * 0.08),
            degrade(x - l, 0, x + l, 0, clair, ombre),
        )
        remplir(
            trace(
                (x - l * 0.85, base - h * 0.835),
                (x, base - h),
                (x + l * 0.85, base - h * 0.835),
            ),
            degrade(x - l, 0, x + l, 0, "#A4B2CC", "#5E6A94"),
        )
        ligne(x, base - h + 0.2, x, base - h - 1.2, "#FFC93E", 0.24)
        ovale(x, base - h - 0.6, 0.27, 0.27, "#FFC93E")

    def coupole(x, y, r, haut, cotes=9):
        """Dôme de plomb posé sur y."""
        forme = trace(
            (x - r, y),
            (x - r, y - haut * 0.92, x, y - haut),
            (x + r, y - haut * 0.92, x + r, y),
        )
        remplir(
            forme,
            degrade(x - r, 0, x + r, 0, "#A8B4CE", "#E2EAF4", "#8E9CC0", "#5A6694"),
        )
        if r > 2:
            for k in range(1, cotes):
                t = -1 + 2 * k / cotes
                courbe(
                    x + t * r,
                    y,
                    x + t * r * 0.98,
                    y - haut * 0.8,
                    x,
                    y - haut,
                    rgba("#4E5A88", 110),
                    0.13,
                )
        ligne(x, y - haut, x, y - haut - 0.5 - r * 0.12, "#FFC93E", 0.12 + r * 0.02)
        ovale(
            x, y - haut - 0.4 - r * 0.08, 0.12 + r * 0.028, 0.12 + r * 0.028, "#FFC93E"
        )

    def baies(x1, x2, y, l, h, n):
        for k in range(n):
            x = x1 + (x2 - x1) * k / (n - 1)
            remplir(
                trace(
                    (x - l, y),
                    (x - l, y - h * 0.6),
                    (x, y - h * 1.3, x + l, y - h * 0.6),
                    (x + l, y),
                ),
                "#5E3E5E",
            )

    def sainte_sophie(x, base, e):
        rose = ("#FFD9BE", "#F0A890", "#C07E86")
        with repere(x, base, e):
            minaret(-15.4, -4, 25.6)
            minaret(15.8, -4, 25.6)
            # Contreforts et tympan
            for s in (-1, 1):
                tour = rect(s * 10.6 - 2.3, -17.4, 4.6, 17.4)
                remplir(tour, degrade(s * 10.6 - 2.3, 0, s * 10.6 + 2.3, 0, *rose))
                baies(s * 10.6 - 0.9, s * 10.6 + 0.9, -13.6, 0.34, 1.1, 2)
                remplir(rect(s * 10.6 - 2.6, -17.9, 5.2, 0.6), "#FFEBD6")
                coupole(s * 10.6, -17.8, 1.9, 1.5, 6)
            remplir(rect(-8.6, -18.6, 17.2, 18.6), degrade(-8.6, 0, 8.6, 0, *rose))
            arc = trace(
                (-7.4, -6),
                (-7.4, -12),
                (-7.0, -18.0, 0, -18.0),
                (7.0, -18.0, 7.4, -12),
                (7.4, -6),
            )
            remplir(arc, "#FFEBD6")
            arc2 = trace(
                (-6.7, -6),
                (-6.7, -12),
                (-6.2, -17.2, 0, -17.2),
                (6.2, -17.2, 6.7, -12),
                (6.7, -6),
            )
            remplir(arc2, degrade(0, -17, 0, -6, "#E29A86", "#C87E7E"))
            baies(-2.6, 2.6, -13.8, 0.5, 1.5, 4)
            baies(-5.0, 5.0, -10.8, 0.52, 1.7, 7)
            # Tambour aux fenêtres serrées et grande coupole
            remplir(rect(-9.2, -21.0, 18.4, 2.6), degrade(-9.2, 0, 9.2, 0, *rose))
            baies(-8.2, 8.2, -18.9, 0.36, 1.2, 15)
            remplir(rect(-9.5, -21.3, 19, 0.5), "#FFEBD6")
            coupole(0, -21.2, 9.0, 7.0, 16)
            # Demi-coupoles et bas-côtés
            for s in (-1, 1):
                remplir(
                    rect(s * 15.2 - 4.6, -10.4, 9.2, 10.4),
                    degrade(s * 15.2 - 4.6, 0, s * 15.2 + 4.6, 0, *rose),
                )
                baies(s * 15.2 - 3.4, s * 15.2 + 3.4, -7.6, 0.42, 1.4, 5)
                remplir(rect(s * 15.2 - 4.9, -10.8, 9.8, 0.5), "#FFEBD6")
                coupole(s * 15.2, -10.6, 4.5, 3.6, 9)
            remplir(
                rect(-22, -6.0, 44, 6.4),
                degrade(-22, 0, 22, 0, "#FFE4CC", "#F2B49E", "#D9988E", "#A8707E"),
            )
            remplir(rect(-22.4, -6.4, 44.8, 0.6), "#FFF2E2")
            baies(-20.4, 20.4, -2.6, 0.56, 1.9, 17)
            for k in range(8):
                coupole(-19.6 + k * 5.6, -6.3, 2.3, 1.9, 7)
            remplir(
                trace((-1.8, 0.4), (-1.8, -3.4), (0, -5.8, 1.8, -3.4), (1.8, 0.4)),
                "#FFF2E2",
            )
            remplir(
                trace((-1.2, 0.4), (-1.2, -3.2), (0, -4.9, 1.2, -3.2), (1.2, 0.4)),
                "#4A2E4E",
            )
            minaret(-22.6, 0.4, 30.4)
            minaret(22.6, 0.4, 30.4, "#F2A488", "#A85E6E", 1.05)

    def jardin():
        alea = random.Random(537)
        remplir(
            trace(
                (-2, 60), (24, 58.6, 47, 60), (52, 61.4, 54, 63.4), (30, 65.4, -2, 65)
            ),
            degrade(0, 59, 0, 65, "#8EB45E", "#3E7E5A"),
        )
        for i in range(17):
            x = -0.6 + i * 3.1 + alea.uniform(-0.6, 0.6)
            if i % 4 == 1:  # cyprès
                h = alea.uniform(4.6, 6.6)
                remplir(
                    trace(
                        (x - 0.7, 62),
                        (x - 1.0, 62 - h * 0.6, x, 62 - h),
                        (x + 1.0, 62 - h * 0.6, x + 0.7, 62),
                    ),
                    degrade(x - 1, 0, x + 1, 0, "#1E5648", "#5E9A5E"),
                )
            else:
                feuillu(x, 61.4, 2.2, 1.6, "#1E5E48", "#4E9E56", "#D2E27E", alea, 0.8)

    # 1.5 -- Cheminées de fées -------------------------------------------------

    def cheminee(x, base, l, h, graine, cap=True):
        alea = random.Random(graine)
        d = l * 0.5
        cone = trace(
            (x - d, base),
            (x - d * 0.6, base - h * 0.5, x - d * 0.26, base - h),
            (x + d * 0.26, base - h),
            (x + d * 0.66, base - h * 0.5, x + d, base),
        )
        remplir(
            cone,
            degrade(x - d, 0, x + d, 0, "#FFF2D9", "#F7D2AE", "#D99E8E", "#9A6E84"),
        )
        with decoupe(cone):
            for k in range(9):
                y = base - h * (k + 0.4 * alea.random()) / 9
                courbe(
                    x - d,
                    y,
                    x,
                    y + 0.5,
                    x + d,
                    y - 0.2,
                    rgba(alea.choice(("#C98A72", "#FFF8E9", "#E2AE94")), 120),
                    0.3,
                )
            for k in range(5):
                px = x - d + l * (k + 0.5) / 5
                courbe(
                    px,
                    base,
                    x + (px - x) * 0.5,
                    base - h * 0.5,
                    x + (px - x) * 0.2,
                    base - h,
                    rgba("#A8748A", 80),
                    0.24,
                )
            for _ in range(max(2, int(h / 4.4))):  # habitations troglodytes
                y = base - h * alea.uniform(0.12, 0.62)
                px = x + d * alea.uniform(-0.3, 0.26)
                s = alea.uniform(0.42, 0.72)
                remplir(
                    trace(
                        (px - s, y),
                        (px - s, y - s * 1.3),
                        (px, y - s * 2.3, px + s, y - s * 1.3),
                        (px + s, y),
                    ),
                    "#FFF6E6",
                )
                remplir(
                    trace(
                        (px - s * 0.7, y),
                        (px - s * 0.7, y - s * 1.2),
                        (px, y - s * 1.9, px + s * 0.7, y - s * 1.2),
                        (px + s * 0.7, y),
                    ),
                    "#5E3A4E",
                )
        if cap:
            remplir(
                trace(
                    (x - d * 0.62, base - h + 0.3),
                    (x - d * 0.5, base - h - l * 0.22),
                    (x, base - h - l * 0.52),
                    (x + d * 0.56, base - h - l * 0.18),
                    (x + d * 0.66, base - h + 0.4),
                    (x, base - h + 0.9),
                ),
                degrade(
                    x - d * 0.6, 0, x + d * 0.6, 0, "#C98E7E", "#8E5E6A", "#5A3E5A"
                ),
            )

    def cappadoce():
        alea = random.Random(1985)
        pts = lisser([(66, 56), (72, 52.6), (80, 54), (90, 50.6), (103, 53)], 6)
        remplir(
            trace(*pts, (103, 76), (62, 76)),
            degrade(0, 52, 0, 72, "#F2C4A0", "#D99A7E"),
        )
        for x, b, l, h, c in (
            (70, 59, 5, 9, True),
            (77.4, 58, 5.4, 13, True),
            (98, 58, 6, 15, True),
            (92, 57, 5, 10, True),
            (84.6, 60, 8, 20, True),
            (74, 63.4, 6.4, 13, True),
            (95, 64.6, 9.4, 19, True),
            (81, 66, 6.4, 10.4, True),
            (88.6, 66.6, 6, 9, False),
            (68.6, 66, 5, 6.4, False),
        ):
            cheminee(x, b, l, h, int(x * 3), c)
        remplir(
            trace(
                (60, 68), (72, 64.6, 84, 66.4), (94, 67, 102, 65), (102, 78), (56, 78)
            ),
            degrade(0, 65, 0, 76, "#C9C46E", "#7E9E54"),
        )
        for _ in range(10):
            x = alea.uniform(66, 100)
            feuillu(
                x,
                alea.uniform(67.4, 70),
                1.5,
                1.1,
                "#3E6E4A",
                "#7EAE56",
                "#E2E28E",
                alea,
                0.7,
            )

    # 1.6 -- Terrasse de marbre ------------------------------------------------

    def terrasse():
        remplir(
            rect(-1, 73.4, 102, 28),
            degrade(0, 73, 0, 96, "#FFF6E9", "#EBD9D9", "#C4B0C4"),
        )
        for k in range(-9, 26):
            ligne(
                50 + (k * 6 - 50) * 0.7,
                73.4,
                50 + (k * 6 - 50) * 1.36,
                95,
                rgba("#A88EB0", 130),
                0.16,
            )
        for y in (75.4, 78.2, 82, 87, 93):
            ligne(-1, y, 101, y, rgba("#A88EB0", 130), 0.16)
        remplir(
            rect(-1, 72.4, 102, 1.3), degrade(0, 72.4, 0, 73.7, "#FFFFFF", "#D2BECB")
        )
        for k in range(34):  # balustrade basse
            ovale(1 + k * 3, 73.0, 0.6, 0.3, rgba("#A88EB0", 120))

    def kilim(x, y, l, h):
        """Tapis tissé, vu en légère perspective."""
        quad = trace(
            (x - l * 0.86, y - h), (x + l * 0.86, y - h), (x + l, y), (x - l, y)
        )
        remplir(
            trace(
                (x - l * 1.02, y + 0.5),
                (x - l * 0.88, y - h),
                (x + l * 0.88, y - h),
                (x + l * 1.02, y + 0.5),
            ),
            rgba("#5E3E5E", 90),
        )
        remplir(quad, "#A8182E")
        with decoupe(quad):
            for t, c, e in (
                (0.06, "#FFE4B4", 0.5),
                (0.16, "#1E3E7E", 0.9),
                (0.84, "#1E3E7E", 1.2),
                (0.94, "#FFE4B4", 0.7),
            ):
                ligne(x - l, y - h + h * t, x + l, y - h + h * t, c, e)
            for k in range(-3, 4):
                px = x + k * l * 0.3
                for q, c in (
                    (1.0, "#FFE4B4"),
                    (0.76, "#1E6E7E"),
                    (0.5, "#F2A41E"),
                    (0.24, "#1E2A5E"),
                ):
                    rx, ry = l * 0.15 * q, h * 0.31 * q
                    remplir(
                        trace(
                            (px - rx, y - h * 0.5),
                            (px, y - h * 0.5 - ry),
                            (px + rx, y - h * 0.5),
                            (px, y - h * 0.5 + ry),
                        ),
                        c,
                    )
        for s in (-1, 1):
            for k in range(9):
                t = k / 8
                px, py = x + s * l * (0.86 + 0.14 * t), y - h * (1 - t)
                ligne(px, py, px + s * 1.1, py + 0.2, "#FFF2DC", 0.24)

    # 1.7 -- Derviche tourneur -------------------------------------------------

    def derviche(x, y, e):
        blanc, creme, ombre = "#FFFFFF", "#F2E9E9", "#A898BE"
        peau = "#E2AE8A"
        with repere(x, y, e):
            halo(0, 0.6, 15, 1.9, "#6E527E", 180)
            for px in (-1.0, 1.4):
                remplir(ruban([(px, -4), (px + 0.2, -0.4)], (1.5, 1.2)), "#F2E9E9")
                ovale(px - 0.4, 0, 1.4, 0.55, "#2A1E2A")
            # Tennure en corolle, dessous puis dessus
            dessous = trace(
                (-16.4, -6.6),
                (-10, -1.0, 0, -2.4),
                (9, -0.6, 16.6, -5.4),
                (12, -9.6, 0, -9.6),
                (-12, -10, -16.4, -6.6),
            )
            remplir(dessous, degrade(0, -9, 0, -1, "#8E7EAE", "#C4B8D4"))
            jupe = trace(
                (-2.2, -17.0),
                (-5.0, -11, -16.4, -6.8),
                (-15.4, -4.8, -10.8, -5.6),
                (-6.6, -2.6, -2.0, -4.8),
                (3.2, -2.0, 7.4, -4.6),
                (12, -3.2, 16.6, -5.6),
                (8, -9.6, 2.2, -17.0),
            )
            remplir(jupe, degrade(-14, -12, 14, -4, blanc, blanc, creme, "#D9CCE2"))
            with decoupe(jupe):
                for k, (x2, y2) in enumerate(
                    (
                        (-14, -4.8),
                        (-10.8, -4),
                        (-6.6, -2),
                        (-2, -3),
                        (2.6, -1.8),
                        (7.4, -3),
                        (11.6, -2.4),
                        (15, -4),
                    )
                ):
                    courbe(
                        x2 * 0.13,
                        -17,
                        x2 * 0.34 - 0.6,
                        -9.6,
                        x2,
                        y2,
                        rgba(ombre, 170),
                        0.62,
                    )
                    courbe(
                        x2 * 0.13 + 0.5,
                        -17,
                        x2 * 0.34 + 0.6,
                        -9.6,
                        x2 + 1.4,
                        y2,
                        rgba("#FFFFFF", 220),
                        0.5,
                    )
            trait(
                trace(
                    (-16.4, -6.8),
                    (-15.4, -4.8, -10.8, -5.6),
                    (-6.6, -2.6, -2.0, -4.8),
                    (3.2, -2.0, 7.4, -4.6),
                    (12, -3.2, 16.6, -5.6),
                    ferme=False,
                ),
                "#D2C4DC",
                0.42,
            )
            for a, r in ((200, 19), (340, 19.6), (168, 18)):  # souffle du mouvement
                pts = [
                    (
                        r * math.cos(math.radians(a + d)),
                        -6 + r * 0.24 * math.sin(math.radians(a + d)),
                    )
                    for d in range(0, 34, 4)
                ]
                trait(trace(*pts, ferme=False), rgba("#FFFFFF", 170), 0.24)
            # Bras : une paume vers le ciel, l'autre vers la terre
            for pts, paume in (
                ([(-1.9, -23.4), (-7.0, -25.0), (-11.6, -29.4)], -1),
                ([(1.9, -23.4), (7.6, -24.4), (12.4, -21.8)], 1),
            ):
                axe = lisser(pts, 7)
                manche = ruban(axe, (2.4, 2.5, 2.1))
                remplir(manche, degrade(0, -30, 0, -20, blanc, creme, "#D2C4DC"))
                for k in range(4, len(axe) - 2, 3):
                    ligne(
                        axe[k][0],
                        axe[k][1] - 0.9,
                        axe[k][0] + 0.3,
                        axe[k][1] + 0.9,
                        rgba(ombre, 130),
                        0.2,
                    )
                hx, hy = pts[2]
                if paume < 0:
                    remplir(
                        trace(
                            (hx + 0.7, hy + 0.3),
                            (hx - 0.2, hy - 1.4, hx - 2.4, hy - 1.7),
                            (hx - 2.8, hy - 1.1),
                            (hx - 1.4, hy + 0.6, hx - 0.4, hy + 1.0),
                        ),
                        peau,
                    )
                else:
                    remplir(
                        trace(
                            (hx - 0.4, hy - 1.0),
                            (hx + 1.6, hy - 0.2, hx + 2.7, hy + 1.5),
                            (hx + 2.0, hy + 1.8),
                            (hx + 0.6, hy + 1.2, hx - 0.7, hy + 0.8),
                        ),
                        peau,
                    )
            buste = trace(
                (-2.6, -24.6),
                (0, -25.6, 2.6, -24.6),
                (3.0, -21, 2.2, -16.8),
                (0, -16.0, -2.2, -16.8),
                (-3.0, -21, -2.6, -24.6),
            )
            remplir(buste, degrade(-2.6, 0, 2.6, 0, blanc, creme, "#C9BCD4"))
            trait(
                trace((-1.2, -25.2), (0, -21), (0.2, -17), ferme=False),
                rgba(ombre, 170),
                0.3,
            )
            trait(trace((1.2, -25.2), (0, -21), ferme=False), rgba(ombre, 170), 0.3)
            remplir(
                trace(
                    (-2.4, -18.2),
                    (0, -17.4, 2.4, -18.2),
                    (2.3, -16.4),
                    (0, -15.6, -2.3, -16.4),
                ),
                "#241A2E",
            )
            # Tête inclinée, barbe et sikke
            with repere(0.1, -25.0, 1, 11):
                remplir(rect(-0.8, -1.8, 1.6, 2.4), "#C08A6E")
                ovale(0, -3.5, 1.9, 2.3, peau)
                halo(-0.7, -3.6, 1.1, 1.3, "#FFDCC0", 130)
                remplir(
                    trace(
                        (-1.85, -3.4),
                        (-1.9, -0.9, 0, -0.8),
                        (1.9, -0.9, 1.85, -3.4),
                        (1.2, -2.5, 0, -2.6),
                        (-1.2, -2.5, -1.85, -3.4),
                    ),
                    "#3A2A30",
                )
                courbe(-0.6, -1.95, 0, -1.6, 0.6, -1.95, "#C87E72", 0.27)
                for s in (-0.8, 0.8):
                    courbe(s - 0.42, -3.9, s, -3.5, s + 0.42, -3.9, "#2A1A20", 0.24)
                    courbe(s - 0.5, -4.5, s, -4.9, s + 0.5, -4.5, "#2A1A20", 0.24)
                courbe(0, -3.8, 0.35, -3.0, 0, -2.9, "#B9785E", 0.17)
                sikke = trace(
                    (-1.9, -4.7),
                    (-1.7, -8.0, -1.4, -10.2),
                    (0, -11.2, 1.4, -10.2),
                    (1.7, -8.0, 1.9, -4.7),
                    (0, -5.6, -1.9, -4.7),
                )
                remplir(
                    sikke, degrade(-1.9, 0, 1.9, 0, "#E9C08E", "#C08E5E", "#7E5644")
                )

    # 1.8 -- Chat de Van et thé ------------------------------------------------

    def chat(x, y, e):
        blanc, gris, roux = "#FFFFFF", "#D9D2E2", "#E29A5E"
        with repere(x, y, e):
            halo(0.6, 0.3, 9, 1.4, "#3E1E3A", 170)
            queue = lisser(
                [(5.0, -2), (10.4, -1.4), (12.4, -6.4), (9.6, -11.0), (11.2, -14.4)], 8
            )
            larg = (3.0, 3.3, 3.5, 3.3, 1.8)
            remplir(ruban(queue, larg), roux)
            with decoupe(ruban(queue, larg)):
                for k in range(4, len(queue) - 1, 5):
                    ovale(*queue[k], 2.6, 0.72, "#F7C892")
            pelage(queue, 2.4, 1.3, 0.4, -0.5, ("#F2B47E", "#C87E44"), 0.13, 3, 110)
            ovale(11.2, -14.4, 0.9, 0.9, roux)
            corps = trace(
                (-3.6, -14.0),
                (-7.4, -8, -6.8, -2.6),
                (-6.4, 0.4, -3, 0.4),
                (4, 0.4),
                (7.8, 0.4, 7.4, -4.0),
                (6.8, -10, 3.4, -14.0),
            )
            remplir(corps, degrade(-7, 0, 8, 0, blanc, "#FFFBF6", gris, "#B4A8C8"))
            with decoupe(corps):
                pelage(
                    [(0, -13), (0.6, -8), (1, -2)],
                    6.6,
                    1.3,
                    0.1,
                    1,
                    ("#FFFFFF", "#D2C8DC", "#F2ECF4"),
                    0.13,
                    5,
                    230,
                )
            for px in (-2.5, 1.2):
                patte = trace(
                    (px - 1.5, -7),
                    (px - 1.4, -2, px - 1.9, -0.6),
                    (px - 1.8, 0.8, px, 0.8),
                    (px + 1.9, 0.8, px + 1.8, -0.6),
                    (px + 1.2, -2, px + 1.5, -7),
                )
                remplir(
                    patte, degrade(px - 1.6, 0, px + 1.8, 0, blanc, "#F2ECF4", gris)
                )
                for k in (-0.55, 0.45):
                    ligne(px + k, -0.5, px + k, 0.6, "#A89CB8", 0.17)
            # Collerette et tête
            for k in range(17):
                a = 90 + (k - 8) * 11
                plume(
                    -0.4,
                    -14.4,
                    a,
                    5.6 - 0.16 * abs(k - 8),
                    1.7,
                    (blanc, "#F2ECF4")[k % 2],
                    rgba("#C4B8D2", 120),
                )
            for s in (-1, 1):
                remplir(
                    trace(
                        (-0.4 + s * 1.4, -21.6),
                        (-0.4 + s * 3.4, -23.6, -0.4 + s * 4.7, -25.8),
                        (-0.4 + s * 6.0, -22, -0.4 + s * 4.9, -18.6),
                    ),
                    roux,
                )
                remplir(
                    trace(
                        (-0.4 + s * 2.6, -21.6),
                        (-0.4 + s * 3.8, -23, -0.4 + s * 4.5, -24.4),
                        (-0.4 + s * 5.0, -21.6, -0.4 + s * 4.3, -19.4),
                    ),
                    "#FFC4BE",
                )
            tete = trace(
                (-0.4, -23.2),
                (4.4, -22.9, 5.0, -17.8),
                (4.9, -14.6, 2.0, -13.2),
                (-0.4, -12.2, -2.8, -13.2),
                (-5.7, -14.6, -5.8, -17.8),
                (-5.2, -22.9, -0.4, -23.2),
            )
            remplir(tete, radial(-1.6, -18.6, 8, blanc, "#FFFBF8", gris))
            with decoupe(tete):
                for s in (-1, 1):
                    remplir(
                        trace(
                            (-0.4 + s * 1.0, -23),
                            (-0.4 + s * 2.0, -20.4, -0.4 + s * 4.6, -19.6),
                            (-0.4 + s * 6, -23),
                        ),
                        roux,
                    )
            for s, iris in ((-1, "#3EA4F2"), (1, "#F2A41E")):  # yeux vairons
                cx = -0.4 + s * 2.35
                forme = trace(
                    (cx - s * 1.25, -16.9),
                    (cx - s * 0.2, -19.4, cx + s * 1.4, -18.2),
                    (cx + s * 0.7, -16.4, cx - s * 1.25, -16.9),
                )
                remplir(forme, iris)
                trait(forme, "#3A2A3E", 0.34)
                ovale(cx, -17.6, 0.36, 0.8, "#140C18")
                ovale(cx - 0.3, -18.1, 0.24, 0.24, "#FFFFFF")
                for k in range(3):
                    courbe(
                        -0.4 + s * 1.6,
                        -15.0 + 0.3 * k,
                        -0.4 + s * 4.6,
                        -15.6 + 0.8 * k,
                        -0.4 + s * 7.8,
                        -15.4 + 1.2 * k,
                        rgba("#FFFFFF", 235),
                        0.14,
                    )
            for s in (-1, 1):
                ovale(-0.4 + s * 0.8, -14.7, 1.05, 0.8, "#FFFFFF")
                courbe(
                    -0.4,
                    -14.9,
                    -0.4 + s * 0.5,
                    -14.2,
                    -0.4 + s * 1.2,
                    -14.5,
                    "#8E6E7E",
                    0.2,
                )
            remplir(trace((-1.0, -15.9), (0.2, -15.9), (-0.4, -15.1)), "#F28E9A")

    def the(x, y, e):
        """Verre tulipe et simit."""
        with repere(x, y, e):
            halo(1.4, 0.4, 6, 0.8, "#3E1E3A", 160)
            ovale(0, 0, 3.0, 0.8, degrade(-3, 0, 3, 0, "#FFFFFF", "#C8323E", "#FFFFFF"))
            ovale(0, -0.1, 2.0, 0.5, "#FFFFFF")
            verre = trace(
                (-1.7, -7.4),
                (-1.5, -5.4, -1.0, -4.0),
                (-0.9, -3.0, -1.6, -1.8),
                (-1.5, -0.3, 0, -0.3),
                (1.5, -0.3, 1.6, -1.8),
                (0.9, -3.0, 1.0, -4.0),
                (1.5, -5.4, 1.7, -7.4),
            )
            remplir(verre, rgba("#FFFFFF", 130))
            with decoupe(verre):
                remplir(
                    rect(-2, -6.4, 4, 6.4),
                    degrade(-1.7, 0, 1.7, 0, "#F2622E", "#C8321E", "#7E1420"),
                )
                ovale(0, -6.4, 1.6, 0.3, "#FF9A5E")
                ligne(-1.0, -6.6, -0.6, -4.4, rgba("#FFFFFF", 200), 0.3)
            ovale(0, -7.4, 1.7, 0.3, rgba("#FFFFFF", 200))
            for k in (-0.6, 0.5):
                trait(
                    trace(
                        (k, -7.9),
                        (k - 0.9, -9.0, k, -10.0),
                        (k + 0.9, -11, k, -12.2),
                        ferme=False,
                    ),
                    rgba("#FFFFFF", 170),
                    0.3,
                )
            trait(
                trace(
                    (5.6, -2.2),
                    (8.8, -2.2, 8.8, -0.7),
                    (8.8, 0.7, 5.6, 0.7),
                    (2.6, 0.7, 2.6, -0.7),
                    (2.6, -2.2, 5.6, -2.2),
                ),
                "#8E4A24",
                1.7,
            )
            trait(
                trace(
                    (5.6, -2.4),
                    (8.7, -2.4, 8.7, -0.9),
                    (8.7, 0.5, 5.6, 0.5),
                    (2.7, 0.5, 2.7, -0.9),
                    (2.7, -2.4, 5.6, -2.4),
                ),
                "#D98A44",
                1.2,
            )
            for k in range(22):
                a = k * math.tau / 22
                ovale(
                    5.7 + 2.9 * math.cos(a) + 0.2 * (-1) ** k,
                    -0.9 + 1.4 * math.sin(a) + 0.16 * (-1) ** (k // 2),
                    0.2,
                    0.13,
                    "#FFF2D2",
                )

    # 1.9 -- Tulipes -----------------------------------------------------------

    def tulipe(x, y, r, pied, c):
        courbe(x, y, x + 0.6, (y + pied) / 2, x, pied, "#4E9A4E", r * 0.2)
        for a, k in ((-118, 0.8), (-62, 0.72)):
            feuille(x, pied, a, (pied - y) * k, r * 0.72, "#3E9654", "#B4E08A")
        clair, sombre = mix(c, "#FFFFFF", 0.4), mix(c, "#3A0A2E", 0.36)
        for s in (-1, 1):  # pétales effilés, à l'ottomane
            remplir(
                trace(
                    (x, y + r * 0.2),
                    (x + s * r * 1.1, y + r * 0.1, x + s * r * 0.8, y - r * 1.0),
                    (x + s * r * 0.72, y - r * 1.7, x + s * r * 1.0, y - r * 2.4),
                    (x + s * r * 0.1, y - r * 1.8, x, y + r * 0.2),
                ),
                degrade(x - r, 0, x + r, 0, c, sombre),
            )
        remplir(
            trace(
                (x, y + r * 0.3),
                (x - r * 0.9, y - r * 0.1, x - r * 0.42, y - r * 1.3),
                (x - r * 0.2, y - r * 1.8, x, y - r * 2.5),
                (x + r * 0.2, y - r * 1.8, x + r * 0.42, y - r * 1.3),
                (x + r * 0.9, y - r * 0.1, x, y + r * 0.3),
            ),
            degrade(x - r * 0.6, 0, x + r * 0.6, 0, clair, c, sombre),
        )
        courbe(x, y, x - r * 0.06, y - r, x, y - r * 2.1, rgba(clair, 170), r * 0.07)

    def parterre():
        remplir(
            trace((-2, 88), (10, 85.6, 24, 87.6), (33, 89.4, 35, 95), (-2, 95)),
            degrade(0, 86, 0, 95, "#7EB45A", "#2E6E4A"),
        )
        for x, y, r, c in (
            (3, 79, 2.0, "#F2C02E"),
            (12.4, 76.4, 2.1, "#E2263A"),
            (22.4, 79.4, 1.9, "#E25A9E"),
            (30.6, 84.6, 1.6, "#F2C02E"),
            (7.4, 82.6, 2.1, "#E2263A"),
            (17.4, 83, 2.2, "#8E2E9E"),
            (26.4, 85.4, 1.9, "#E2263A"),
            (1, 87.4, 1.8, "#E25A9E"),
            (12.6, 88.4, 1.8, "#F2822E"),
            (21.6, 89, 1.7, "#E2263A"),
        ):
            tulipe(x, y, r, 95.4, c)

    def iznik():
        """Frise de faïence : tulipes, œillets et saz."""
        remplir(rect(-1, 94, 102, 7), "#FFFFFF")
        for y in (94, 99.7):
            remplir(rect(-1, y, 102, 0.6), "#1E3E9E")
            for i in range(52):
                ovale(i * 2, y + 0.3, 0.42, 0.2, "#2FB8C4")
        for i in range(13):
            x = 4 + i * 7.8
            courbe(x - 3.9, 99.2, x - 1.6, 95.0, x + 0.2, 97.4, "#1E3E9E", 0.3)
            courbe(x + 3.9, 95.2, x + 2.4, 99.4, x + 0.2, 97.4, "#1E3E9E", 0.3)
            for px, py, a in (
                (x - 2.8, 97.4, -150),
                (x + 2.6, 97.8, 20),
                (x - 1.2, 96.2, 30),
            ):
                plume(px, py, a, 2.0, 0.8, "#1E9E9A", "#1E3E9E")
            if i % 2 == 0:
                for a in (-112, -90, -68):
                    plume(x, 98.9, a, 3.6, 1.15, "#D21E2E", "#FFFFFF")
                ovale(x, 98.8, 0.6, 0.42, "#1E3E9E")
            else:
                corolle(x, 97.2, 1.95, 9, 0, "#2E5EC8", "#9ED2F2", 0.4)
                ovale(x, 97.2, 0.82, 0.82, "#D21E2E")
                ovale(x, 97.2, 0.36, 0.36, "#FFFFFF")

    # 1.10 -- Drapeau ----------------------------------------------------------

    def drapeau():
        l, h = 19.5, 13.0
        with cadre_drapeau(l, h):
            painter.fillRect(QRectF(0, 0, l, h), QColor("#E30A17"))
            k = l / 90
            ovale(30 * k, h / 2, 15 * k, 15 * k, "#FFFFFF")
            ovale(33.75 * k, h / 2, 12 * k, 12 * k, "#E30A17")
            remplir(etoile(49.0 * k, h / 2, 7.5 * k, 0.382, 5, 180), "#FFFFFF")

    # 1.11 -- Composition ------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        montgolfiere(68, 14, 5.0, "#E2263A", "#FFC83E", "#FFFFFF")
        montgolfiere(88, 24.6, 6.4, "#1E5EC8", "#FFFFFF", "#F2822E")
        montgolfiere(76, 30, 2.7, "#8E2E9E", "#FFB0C4", "#FFC83E")
        montgolfiere(97.4, 10.6, 2.8, "#1E9E8E", "#FFE46E", "#E2263A")
        montgolfiere(60, 27, 1.9, "#F2822E", "#FFF2D2", "#C8323E")
        bosphore()
        cappadoce()
        jardin()
        sainte_sophie(25.4, 61, 0.94)
        vapur(19, 69.4, 0.8)
        volee(
            (
                (38, 27, 0.7),
                (41.6, 25.4, 0.6),
                (35, 25.6, 0.5),
                (64, 61, 0.5),
                (35, 66.4, 0.5),
            ),
            "#FFFFFF",
        )
        terrasse()
        parterre()
        kilim(80, 93.2, 18, 9.6)
        derviche(48.6, 91.0, 1.0)
        the(67.6, 91.2, 0.72)
        chat(84, 91.0, 0.98)
        iznik()
        assombrir_bords("#2A1450", 90)
        drapeau()
    finally:
        painter.restore()
