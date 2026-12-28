################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.086 – Gambie                                                             #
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


def draw_gambia_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    Au bassin sacré de Kachikally, les crocodiles sont si tranquilles qu'on vient les
    caresser. Ils écoutent une joueuse de kora, la harpe des griots, sous un grand fromager ;
    au loin, le fleuve Gambie, une pirogue peinte et les cercles de pierres de Wassu.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (62.0, 21.0)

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

    def frondaison(boules, tons, alea, finesse=1.0):
        """Couronne d'arbre : masses bosselées, puis feuilles tournées vers le jour."""
        masses = []
        for x, y, r in boules:
            lobes = [(x, y, r * 0.8)]
            for i in range(5):
                a = i * 1.257 + alea.uniform(-0.4, 0.4)
                lobes.append(
                    (
                        x + r * 0.56 * math.cos(a),
                        y + r * 0.46 * math.sin(a),
                        r * alea.uniform(0.44, 0.62),
                    )
                )
            for lx, ly, lr in lobes:
                ovale(lx, ly, lr, lr * 0.9, tons[0])
            masses.append((x, y, r, lobes))
        for x, y, r, lobes in masses:
            ux, uy = vers_soleil(x, y)
            lots = [QPainterPath() for _ in tons]
            for _ in range(nombre(r * r * 13 / finesse)):
                lx, ly, lr = alea.choice(lobes)
                a, d = alea.uniform(0, 2 * math.pi), math.sqrt(alea.random()) * 1.12
                px, py = lx + d * lr * math.cos(a), ly + d * lr * math.sin(a) * 0.9
                dx, dy = (px - x) / r, (py - y) / r
                v = (
                    0.47
                    + 0.44 * (dx * ux * 0.8 - dy * 0.75)
                    + alea.uniform(-0.15, 0.15)
                )
                lot = lots[max(0, min(len(tons) - 1, int(v * len(tons))))]
                b, l = (
                    math.atan2(dy, dx) + alea.uniform(-0.9, 0.9),
                    alea.uniform(0.25, 0.55) * finesse,
                )
                lot.moveTo(px, py)
                lot.lineTo(px + l * math.cos(b), py + l * math.sin(b) * 0.8 + 0.12)
            for lot, ton in zip(lots, tons):
                trait(lot, ton, 0.36 * finesse)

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

    # 1.2 -- Matin sur le fleuve -----------------------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 46),
            degrade(0, 0, 0, 44, "#1E8EB2", "#5EC2C2", "#B8E8B8", "#FFF2B2", "#FFD884"),
        )
        halo(*SOLEIL, 44, 30, "#FFF6BE", 225)
        rayons(*SOLEIL, 34, 125, "#FFFFE2", 74)
        ovale(*SOLEIL, 5.0, 5.0, "#FFFFF0")
        alea = random.Random(1965)
        for x, y, l, h in (
            (44, 9.4, 9, 1.4),
            (84, 15.0, 10, 1.5),
            (72, 32.4, 7, 0.9),
            (97, 29.0, 6, 0.9),
        ):
            nuage(x, y, l, h, "#FFFFFF", "#FFF6D2", "#A2D2CE", alea, 26)
        volee(
            ((74, 24.4, 0.7), (78, 22.4, 0.56), (81.4, 25.4, 0.5), (48, 27.0, 0.5)),
            "#2E6E72",
        )

    def palmeraie(x, y, h, alea):
        """Rôniers et bosquets de l'autre rive."""
        ligne(x, y, x + 0.3, y - h, "#5E7E52", 0.4)
        for a in range(-170, 11, 20):
            courbe(
                x + 0.3,
                y - h,
                x + 0.3 + 1.3 * math.cos(math.radians(a)),
                y - h + 1.6 * math.sin(math.radians(a)),
                x + 0.3 + 2.2 * math.cos(math.radians(a)),
                y - h + 1.3 * math.sin(math.radians(a)) + 0.6,
                alea.choice(("#3E8E5E", "#6EAE5E")),
                0.44,
            )

    def fleuve():
        alea = random.Random(1120)
        remplir(
            trace(
                (-2, 43),
                (20, 41.4, 42, 42.6),
                (70, 44.0, 102, 41.6),
                (102, 50),
                (-2, 50),
            ),
            degrade(0, 41, 0, 46, "#8EC29E", "#5EA27E"),
        )
        for x in range(2, 104, 5):
            feuillu(
                x + alea.uniform(-1, 1),
                43.2,
                3.2,
                alea.uniform(1.0, 1.9),
                "#3E8E6E",
                "#6EB67E",
                "#C2DE8E",
                alea,
                0.5,
            )
        for x, h in ((38, 7.0), (43.4, 5.6), (53, 6.4), (70, 5.4)):
            palmeraie(x, 43.4, h, alea)
        remplir(
            rect(-1, 44.0, 102, 16),
            degrade(0, 44, 0, 60, "#FFF0B2", "#9EE0CE", "#4EB6BE", "#2E8EA8"),
        )
        vagues(44.6, 60, ("#FFFFFF", "#D2F6E2", "#2E8EA2"), alea, 170)
        reflets(62, 44.4, 60, ("#FFFFE8", "#FFFFFF", "#FFE89E"), alea, 60, 1.3)

    def pirogue(x, y, e):
        """Pirogue peinte du fleuve."""
        with repere(x, y, e):
            halo(0, 0.5, 9.4, 1.0, "#1E5E72", 210)
            for px, c in ((-3.0, "#E2503E"), (0.4, "#FFC23E"), (3.6, "#3E7ECE")):
                remplir(
                    trace(
                        (px - 0.9, -1.2),
                        (px - 0.9, -3.4, px, -3.5),
                        (px + 0.9, -3.4, px + 0.9, -1.2),
                    ),
                    c,
                )
                ovale(px, -4.4, 0.72, 0.8, "#5E3A2E")
            coque = trace(
                (-9.4, -3.0),
                (-5, -1.2, 0, -1.2),
                (5, -1.2, 9.4, -3.0),
                (7.4, 0.5, 4.4, 0.6),
                (-4.4, 0.6),
                (-7.4, 0.5, -9.4, -3.0),
            )
            remplir(coque, degrade(0, -2.6, 0, 0.6, "#FFE26E", "#E2A22E"))
            with decoupe(coque):
                courbe(-9.4, -1.6, 0, 0.6, 9.4, -1.6, "#1E6EB2", 0.6)
                for k in range(9):
                    remplir(
                        trace(
                            (-6.4 + 1.5 * k, 0.3),
                            (-5.8 + 1.5 * k, -0.7),
                            (-5.2 + 1.5 * k, 0.3),
                        ),
                        ("#D8382E", "#2E9E5E")[k % 2],
                    )
            ligne(7.0, -5.4, 9.8, 1.4, "#8E5E3E", 0.36)
            for k in range(4):
                ligne(
                    -8 + 3 * k,
                    1.3 + 0.4 * (k % 2),
                    -5.6 + 3 * k,
                    1.3 + 0.4 * (k % 2),
                    rgba("#FFFFFF", 190),
                    0.26,
                )

    def cercle_de_pierres():
        """Mégalithes de latérite de Wassu."""
        alea = random.Random(750)
        remplir(
            trace(
                (62, 58),
                (68, 49.6, 80, 47.4),
                (92, 45.6, 102, 46.4),
                (102, 62),
                (62, 62),
            ),
            degrade(0, 46, 0, 60, "#CEE27E", "#8EC25E", "#5EA25A"),
        )
        cx, cy = 86.0, 50.6
        pierres = []
        for k in range(11):
            t = math.tau * (k + 0.4) / 11
            pierres.append(
                (
                    cy + 2.6 * math.sin(t),
                    cx + 10.6 * math.cos(t),
                    alea.uniform(5.0, 6.8),
                )
            )
        for y, x, h in sorted(pierres):
            l = 1.25 + 0.06 * (y - cy)
            ovale(x + 1.0, y + 0.2, 2.2, 0.5, rgba("#2E6E4E", 150))
            contour = trace(
                (x - l, y),
                (x - l * 0.94, y - h + 0.8),
                (x - l * 0.6, y - h - 0.2, x, y - h - 0.2),
                (x + l * 0.7, y - h - 0.2, x + l * 0.94, y - h + 0.8),
                (x + l, y),
            )
            remplir(
                contour, degrade(x - l, 0, x + l, 0, "#F2AE7A", "#C26E4A", "#7E3E3A")
            )
            with decoupe(contour):
                for _ in range(7):
                    ovale(
                        alea.uniform(x - l, x + l),
                        alea.uniform(y - h, y),
                        0.3,
                        0.2,
                        rgba(alea.choice(("#FFD2A2", "#7E3E3A")), 150),
                    )

    # 1.3 -- Bassin sacré ------------------------------------------------------

    def bassin():
        alea = random.Random(9)
        remplir(
            trace(
                (-2, 100),
                (-2, 57),
                (20, 54.6, 44, 56.0),
                (74, 57.4, 102, 55.0),
                (102, 100),
            ),
            degrade(0, 55, 0, 92, "#E2C27A", "#CE9A5A", "#A86E46"),
        )
        eau = trace(
            (34, 66.0),
            (38, 60.6, 56, 59.4),
            (78, 58.0, 102, 59.6),
            (102, 79.0),
            (84, 80.6, 62, 78.4),
            (36, 76.0, 34, 66.0),
        )
        trait(eau, "#8E5E42", 1.6)
        remplir(eau, degrade(0, 59, 0, 80, "#8EDC6E", "#4EB45E", "#1E8258"))
        with decoupe(eau):
            for _ in range(nombre(420)):  # lentilles d'eau
                px, py = alea.uniform(34, 101), alea.uniform(59, 80)
                r = 0.3 + 0.03 * (py - 59)
                ovale(
                    px,
                    py,
                    r * 1.5,
                    r * 0.6,
                    alea.choice(("#CEF28E", "#9EDC6E", "#5EBE62", "#2E9E5A")),
                )
            for x, y, l in ((58, 63.4, 9), (90, 72.4, 10), (50, 71.4, 6)):
                ovale(x, y, l, 0.7, rgba("#1E6E62", 130))
        for x, y in ((38.0, 63.4), (42.6, 61.0), (97.6, 60.4), (91.0, 59.6)):  # roseaux
            for k in range(6):
                courbe(
                    x + 0.4 * k,
                    y + 0.6,
                    x + 0.4 * k + 0.2,
                    y - 3.0,
                    x + 0.9 * k - 1.0,
                    y - alea.uniform(4, 6.4),
                    alea.choice(("#3E9E52", "#7EC25E", "#1E7E52")),
                    0.4,
                )
        for x, y, r in ((66, 67.4, 1.9), (45.0, 67.0, 1.6), (80.6, 63.2, 1.5)):
            ovale(x, y + 0.5, 2.0 * r, 0.62 * r, "#1E7E4E")
            corolle(x, y - 0.3, r, 9, 0, "#FFFFFF", "#F28EB2", 0.4, 0.4, 0.62)
            ovale(x, y - 0.3, 0.3 * r, 0.2 * r, "#FFD23E")

    def tete_a_fleur_d_eau(x, y, e):
        with repere(x, y, e):
            ovale(0, 0.5, 9.4, 1.0, rgba("#1E6E52", 190))
            tete = trace(
                (-8.4, 0.4),
                (-8.6, -1.4, -6.8, -1.5),
                (-3.4, -1.2, -0.4, -1.8),
                (0.2, -3.6, 1.8, -3.6),
                (3.4, -3.6, 3.8, -1.9),
                (6.2, -1.6, 8.4, 0.4),
            )
            remplir(tete, degrade(0, -3.6, 0, 0.6, "#B2CE7E", "#5E8E52", "#2E5E4A"))
            ovale(1.8, -2.4, 0.9, 0.8, "#FFD25E")
            ovale(1.7, -2.4, 0.3, 0.66, "#1E1A1E")
            ovale(-7.0, -1.3, 0.5, 0.3, "#1E4A3E")
            for k in range(4):
                ligne(-9 + 5 * k, 1.1, -6.6 + 5 * k, 1.1, rgba("#D8F6A8", 200), 0.24)

    def fromager(x, y):
        """Grand arbre aux contreforts, à gauche du bassin."""
        alea = random.Random(86)
        ecorce = trace(
            (x - 7.4, y + 3),
            (x - 4.6, y - 2.0, x - 3.4, y - 9),
            (x - 2.6, y - 20, x - 3.4, y - 34),
            (x + 3.6, y - 34),
            (x + 2.8, y - 20, x + 3.6, y - 9),
            (x + 5.0, y - 1.6, x + 9.6, y + 2.6),
            (x + 5.4, y + 2.0),
            (x + 2.0, y + 3.4),
            (x - 2.0, y + 2.2),
            (x - 4.4, y + 3.4),
        )
        remplir(
            ecorce,
            degrade(x - 6, 0, x + 6, 0, "#6E5A5E", "#B29A86", "#E2CEAE", "#A28672"),
        )
        with decoupe(ecorce):
            for k in range(9):
                px = -5.6 + 1.5 * k
                courbe(
                    x + 1.7 * px,
                    y + 3,
                    x + 0.7 * px,
                    y - 8,
                    x + 0.55 * px,
                    y - 34,
                    rgba("#5E4650", 120),
                    0.4,
                )
            for _ in range(nombre(24)):
                ovale(
                    x + alea.uniform(-4, 5),
                    y - alea.uniform(2, 32),
                    0.3,
                    0.22,
                    rgba("#5E4650", 170),
                )
        tons = ("#1E6E52", "#3E9E5A", "#8ECE62", "#E2F29E")
        frondaison(
            (
                (x - 8, y - 33, 6.4),
                (x + 0.6, y - 37, 7.6),
                (x + 9.4, y - 34.6, 6.6),
                (x + 15.4, y - 31.6, 4.6),
                (x - 13, y - 30, 5.2),
                (x + 4.0, y - 31.4, 5.0),
            ),
            tons,
            alea,
        )

    # 1.4 -- Joueuse de kora ---------------------------------------------------

    def bras(points, largeurs, c1, c2, c3):
        m = ruban(lisser(points, 8), largeurs)
        m.addEllipse(QPointF(*points[0]), largeurs[0], largeurs[0])
        m.setFillRule(Qt.FillRule.WindingFill)
        remplir(
            m,
            degrade(
                0,
                min(p[1] for p in points) - 1,
                0,
                max(p[1] for p in points) + 1,
                c1,
                c2,
                c3,
            ),
        )

    def koriste(x, y, e):
        peau, clair, sombre = "#7E4A32", "#B2764E", "#4E2A26"
        bleu, vif, nuit, or_ = "#1E4EB2", "#4E8EF2", "#142E7E", "#FFCB3E"
        with repere(x, y, e):
            halo(1, 0.4, 13, 1.4, "#5E3A2E", 210)
            remplir(
                trace((-6.6, 0), (-5.6, -6.8), (3.2, -6.8), (4.2, 0)),
                degrade(-6, 0, 4, 0, "#A2663E", "#6E3E2E"),
            )  # tabouret
            # Bras du fond
            bras(
                [(1.4, -20.4), (5.4, -16.0), (9.6, -18.4)],
                (1.5, 1.2, 0.8),
                nuit,
                bleu,
                nuit,
            )
            ovale(10.2, -18.8, 1.0, 0.9, sombre)
            # Boubou
            ovale(11.6, -0.2, 2.6, 0.8, peau)
            robe = trace(
                (-3.6, -21.8),
                (-6.4, -15.0, -6.2, -8.4),
                (-7.0, -4.6, -6.2, -3.0),
                (0, -1.6, 4.0, -2.6),
                (4.6, -1.0, 4.4, -0.2),
                (8.6, 0.6, 12.6, -0.2),
                (13.4, -5.0, 12.4, -8.4),
                (10.8, -10.8, 3.6, -10.6),
                (3.0, -15, 3.0, -21.2),
                (0, -23.4, -3.6, -21.8),
            )
            remplir(robe, degrade(-8, -20, 12, 0, vif, bleu, bleu, nuit))
            with decoupe(robe):
                for px, py in (
                    (4.6, -9.0),
                    (7.4, -9.4),
                    (10.0, -9.0),
                ):  # plis tombant des genoux
                    courbe(
                        px - 3,
                        py + 1.0,
                        px + 1.0,
                        py + 2.0,
                        px + 0.6,
                        1,
                        rgba(nuit, 150),
                        0.34,
                    )
                courbe(-6, -8.6, 0, -7.4, 5, -9.6, rgba(nuit, 170), 0.4)
                for j in range(4):  # semis d'étoiles dorées
                    for k in range(7):
                        px, py = -6.6 + 3.0 * k + 1.5 * (j % 2), -17.4 + 4.6 * j
                        etoile_ = etoile(px, py, 0.72, 0.5, 4)
                        remplir(etoile_, or_)
                courbe(3, -1.2, 8.6, 0.0, 13.6, -1.2, or_, 1.0)
                courbe(3, -2.4, 8.6, -1.2, 13.6, -2.4, "#FFFFFF", 0.3)
            courbe(-2.6, -22.2, 0, -17.4, 2.2, -22.0, or_, 0.8)
            # Kora : manche, table de peau, demi-calebasse
            remplir(
                trace((11.8, -6.0), (13.0, -6.0), (11.0, -39.0), (9.6, -39.0)),
                degrade(10, 0, 13, 0, "#D28E56", "#7E4632"),
            )
            for k in range(15):
                ligne(
                    9.4 + 0.075 * k,
                    -37.4 + 1.24 * k,
                    11.3 + 0.07 * k,
                    -37.4 + 1.24 * k,
                    "#3E2226",
                    0.5,
                )
            dome = trace(
                (12.4, -18.8), (22.4, -19.0, 22.4, -11.4), (22.4, -3.8, 12.4, -4.0)
            )
            remplir(
                dome,
                radial(15.6, -14.6, 10.4, "#FFD28E", "#E2984E", "#9E562E", "#6E3626"),
            )
            for k in range(6):
                t = math.radians(-65 + 26 * k)
                ovale(
                    14.4 + 6.0 * math.cos(t),
                    -11.4 + 6.2 * math.sin(t),
                    0.4,
                    0.4,
                    "#FFF2C2",
                )
            ovale(12.4, -11.4, 2.3, 7.5, "#8E5232")
            ovale(
                12.1, -11.4, 1.9, 7.0, degrade(10.2, 0, 14.0, 0, "#FFFBE8", "#F2DCB2")
            )
            remplir(
                trace((12.0, -7.6), (12.4, -9.4), (9.0, -11.6), (8.6, -10.8)), "#8E5232"
            )
            for k in range(11):
                ligne(
                    8.8 + 0.28 * k,
                    -11.2 + 0.24 * k,
                    9.7 + 0.08 * k,
                    -36.6 + 1.5 * k,
                    rgba("#FFFFFF", 235),
                    0.13,
                )
            # Tête, foulard noué, yeux clos
            remplir(
                trace(
                    (-1.8, -25.6),
                    (0.8, -25.8),
                    (1.6, -21.4),
                    (-0.4, -20.0, -2.6, -21.8),
                ),
                degrade(-2.4, 0, 1.6, 0, sombre, peau),
            )
            ovale(-0.4, -28.2, 3.0, 3.6, degrade(-3.2, 0, 2.6, 0, sombre, peau, clair))
            ovale(1.1, -28.0, 1.0, 1.7, rgba(clair, 90))
            for px in (-0.7, 1.4):
                courbe(px - 0.6, -28.4, px, -27.8, px + 0.6, -28.4, "#1E1218", 0.34)
                courbe(px - 0.6, -29.4, px, -29.9, px + 0.6, -29.4, "#1E1218", 0.24)
            courbe(0.4, -28.2, 0.9, -27.2, 0.3, -27.0, sombre, 0.26)
            remplir(
                trace(
                    (-0.9, -26.5),
                    (0.0, -26.7, 0.4, -26.3),
                    (0.9, -26.8, 1.6, -26.6),
                    (0.6, -24.9, -0.9, -26.5),
                ),
                "#C2304A",
            )
            courbe(-1.1, -26.6, 0.5, -25.6, 1.8, -26.8, "#5E1A2A", 0.2)
            foulard = trace(
                (-3.4, -29.0),
                (-5.0, -33.6, -2.2, -35.6),
                (0.8, -37.6, 3.0, -34.8),
                (4.0, -32.4, 2.6, -30.4),
                (0, -32.0, -3.4, -29.0),
            )
            remplir(foulard, degrade(-4, -36, 3, -30, "#FFE27E", or_, "#E27E2E"))
            for k in range(3):
                courbe(
                    -3.4 + 0.9 * k,
                    -30.4 - 0.4 * k,
                    -2.0 + 1.2 * k,
                    -34.0,
                    1.6 + 0.4 * k,
                    -34.8 + 0.6 * k,
                    "#D8502E",
                    0.4,
                )
            for a in (-150, -110, -60):
                with repere(-2.8, -34.8, 1, a):
                    remplir(
                        trace((0, 0), (2.0, -1.4, 4.0, 0), (2.0, 1.4, 0, 0)),
                        degrade(0, 0, 4, 0, "#E27E2E", "#FFE27E"),
                    )
            ovale(-3.2, -26.4, 0.6, 1.0, or_)
            # Bras proche, doigts sur les cordes
            bras(
                [(-2.2, -20.2), (-0.8, -13.6), (6.6, -15.0)],
                (1.8, 1.6, 1.2),
                vif,
                bleu,
                nuit,
            )
            ligne(6.0, -16.2, 6.3, -13.9, or_, 0.7)
            ovale(7.6, -15.2, 1.2, 1.0, peau)
            for k in range(3):
                ligne(8.0, -15.7 + 0.5 * k, 9.2, -16.3 + 0.6 * k, clair, 0.42)

    # 1.5 -- Crocodiles --------------------------------------------------------

    def crocodile(x, y, e):
        """Crocodile entier, tourné vers la gauche."""
        clair, vert, fonce, nuit, creme = (
            "#C2D27E",
            "#7E9E52",
            "#3E6E4E",
            "#1E3E3E",
            "#F6EEC2",
        )
        alea = random.Random(100)

        def patte(px, c1, c2, c3):
            m = trace(
                (px - 2.2, -6.4),
                (px - 3.4, -3.6, px - 4.4, -1.8),
                (px - 6.4, -1.0, px - 6.8, 0),
                (px - 1.4, 0.2),
                (px + 0.4, -1.6, px + 2.6, -4.6),
                (px + 1.0, -7.4, px - 2.2, -6.4),
            )
            remplir(m, degrade(px - 5, 0, px + 3, 0, c1, c2, c3))
            for k in range(3):
                remplir(
                    trace(
                        (px - 6.6 + 1.3 * k, -0.5),
                        (px - 5.8 + 1.3 * k, -0.5),
                        (px - 6.9 + 1.3 * k, 0.5),
                    ),
                    "#FFF6DC",
                )

        with repere(x, y, e):
            halo(0, 0.4, 30, 1.8, "#4E2E2E", 220)
            patte(-3.4, fonce, nuit, nuit)
            patte(13.4, fonce, nuit, nuit)
            corps = trace(
                (-26.0, -4.4),
                (-26.4, -6.4, -24.4, -6.6),
                (-22.6, -6.6, -21.0, -5.9),
                (-17.4, -6.2, -14.8, -7.4),
                (-14.4, -9.6, -12.4, -9.6),
                (-10.4, -9.6, -9.8, -8.0),
                (-6, -8.8, -2, -10.4),
                (4, -12.2, 10, -10.0),
                (16, -7.8, 21, -5.8),
                (26, -4.0, 30.4, -3.4),
                (26, -1.0, 20, -1.0),
                (15, -1.2, 11, -2.0),
                (2, -0.4, -5, -2.0),
                (-9, -2.6, -11, -2.4),
                (-18, -1.4, -24.0, -2.2),
                (-26.0, -2.6, -26.0, -4.4),
            )
            remplir(corps, degrade(0, -12, 0, -0.6, clair, vert, fonce, "#8E9E62"))
            with decoupe(corps):
                halo(-1, -1.0, 13, 2.6, creme, 230)
                halo(-19, -2.0, 9, 1.4, creme, 235)
                for j in range(4):  # écailles
                    for k in range(24 if detail else 12):
                        pas = 1.55 if detail else 3.1
                        px, py = (
                            -8.0 + pas * k + 0.8 * (j % 2),
                            -8.6 + 1.7 * j + 0.012 * (pas * k - 12) ** 2,
                        )
                        r = 0.72 if detail else 1.4
                        remplir(
                            trace(
                                (px - r, py),
                                (px, py - 0.9, px + r, py),
                                (px, py + 0.8, px - r, py),
                            ),
                            rgba(
                                mix(
                                    vert,
                                    nuit,
                                    0.18 + 0.12 * j + alea.uniform(-0.1, 0.1),
                                ),
                                190,
                            ),
                        )
                for _ in range(nombre(50)):
                    ovale(
                        alea.uniform(-25, -10),
                        alea.uniform(-8, -3),
                        0.26,
                        0.18,
                        rgba(alea.choice((fonce, clair)), 130),
                    )
            for k in range(19):  # crête du dos et de la queue
                t = k / 18
                px = -7.6 + 36 * t
                py = (
                    -9.2
                    - 2.0 * math.sin(math.pi * min(1, 1.5 * t))
                    + 7.0 * max(0, t - 0.36)
                )
                remplir(
                    trace(
                        (px - 0.9, py + 0.9), (px + 0.5, py - 1.3), (px + 1.1, py + 1.1)
                    ),
                    mix(vert, clair, 0.4 * (k % 2)),
                )
            patte(-6.8, clair, vert, fonce)
            patte(9.6, clair, vert, fonce)
            # Sourire, dents, paupière mi-close
            gueule = lisser(
                [
                    (-25.4, -4.2),
                    (-22, -4.6),
                    (-18.6, -3.8),
                    (-15.4, -4.4),
                    (-12.0, -4.6),
                    (-10.4, -6.2),
                ],
                6,
            )
            trait(trace(*gueule, ferme=False), nuit, 0.44)
            for i in range(2, len(gueule) - 8, 3):
                px, py = gueule[i]
                remplir(
                    trace(
                        (px - 0.42, py),
                        (px + 0.42, py),
                        (px, py + (1.1 if i % 2 else -1.0)),
                    ),
                    "#FFFBEA",
                )
            ovale(-12.4, -7.9, 1.5, 1.3, nuit)
            ovale(
                -12.4,
                -7.8,
                1.25,
                1.05,
                radial(-12.6, -7.6, 1.5, "#FFF29E", "#FFB82E", "#C2622A"),
            )
            ovale(-12.6, -7.8, 0.34, 0.92, "#140E16")
            ovale(-12.9, -8.2, 0.26, 0.24, "#FFFFFF")
            remplir(
                trace(
                    (-14.2, -8.0),
                    (-12.4, -10.4, -10.6, -8.0),
                    (-12.4, -8.9, -14.2, -8.0),
                ),
                fonce,
            )
            ovale(-24.6, -6.3, 0.5, 0.3, nuit)
            ovale(-13.6, -5.4, 1.2, 0.7, rgba("#FF9E8E", 110))

    def martin_pecheur(x, y, e):
        """Martin-pêcheur huppé, perché sur le museau."""
        with repere(x, y, e):
            for d in (-0.3, 0.5):
                ligne(d, -1.0, d, 0, "#E2502E", 0.3)
            remplir(trace((1.4, -2.2), (3.4, 0.0), (2.2, 0.3), (0.6, -1.2)), "#1E4EB2")
            remplir(
                trace(
                    (-1.5, -4.8),
                    (-2.2, -1.8, 0, -0.7),
                    (1.8, -0.8, 1.8, -3.0),
                    (1.4, -5.0, 0.6, -5.6),
                ),
                degrade(-2, 0, 2, 0, "#FFB24E", "#F2722E"),
            )
            remplir(
                trace((0.2, -5.0), (2.4, -4.0, 2.2, -1.4), (0.6, -2.0, 0.2, -5.0)),
                degrade(0, -5, 2, -1, "#4E9EF2", "#1E4EB2"),
            )
            ovale(-0.4, -6.0, 1.7, 1.55, degrade(-2, 0, 1.4, 0, "#5EB2FF", "#1E5EC2"))
            for k in range(4):
                ligne(
                    0.2 + 0.3 * k,
                    -7.0 + 0.3 * k,
                    0.9 + 0.5 * k,
                    -8.2 + 0.6 * k,
                    "#1E5EC2",
                    0.36,
                )
            remplir(trace((-1.7, -6.5), (-5.2, -5.5), (-1.6, -5.2)), "#E2382E")
            ovale(-0.9, -5.0, 0.8, 0.6, "#FFFFFF")
            ovale(-0.9, -6.3, 0.36, 0.38, "#14101A")
            ovale(-1.0, -6.45, 0.13, 0.13, "#FFFFFF")

    def enfant(x, y, e):
        """Fillette qui caresse le dos du crocodile."""
        peau, clair, sombre = "#7E4A32", "#B2764E", "#4E2A26"
        with repere(x, y, e):
            remplir(
                trace(
                    (-3.0, 0),
                    (-3.6, -5, -2.4, -8.8),
                    (0, -10.0, 2.4, -8.8),
                    (3.6, -5, 3.4, 0),
                ),
                degrade(-3, 0, 3, 0, "#FF9ECE", "#F2508E", "#B21E62"),
            )
            for px, py in ((-1.4, -6.4), (1.0, -4.6), (-1.0, -2.6), (1.8, -7.4)):
                corolle(px, py, 0.7, 5, 0, "#FFFFFF", "#FFE27E", 0.6)
            bras(
                [(2.2, -8.2), (3.8, -5.0), (3.4, -1.0)],
                (0.95, 0.8, 0.62),
                clair,
                peau,
                sombre,
            )

            ovale(3.4, -0.6, 0.8, 0.6, peau)
            for s in (-1, 1):
                ovale(2.7 * s, -14.6, 1.25, 1.25, "#1E1620")
                ovale(2.0 * s, -13.8, 0.5, 0.5, "#FFD23E")
            ovale(0, -12.8, 2.7, 2.9, "#1E1620")
            ovale(0, -12.2, 2.3, 2.5, degrade(-2.3, 0, 2.3, 0, clair, peau, sombre))
            for s in (-1, 1):
                ovale(0.95 * s, -12.2, 0.42, 0.5, "#FFFFFF")
                ovale(0.95 * s - 0.08, -12.0, 0.27, 0.34, "#140C10")
                courbe(0.5 * s, -13.2, 0.95 * s, -13.5, 1.4 * s, -13.2, "#1E1218", 0.2)
            remplir(
                trace((-1.1, -10.9), (0, -10.6, 1.1, -10.9), (0, -9.4, -1.1, -10.9)),
                "#FFFFFF",
            )

    def caresse(x, y, e):
        """Bras de la fillette, par-dessus le dos du crocodile."""
        with repere(x, y, e):
            bras(
                [(-2.2, -8.2), (-5.2, -6.6), (-6.4, -2.6)],
                (0.95, 0.8, 0.62),
                "#B2764E",
                "#7E4A32",
                "#6E3E2C",
            )
            ovale(-6.8, -2.0, 1.3, 0.62, "#9E6242")
            for k in range(4):
                ligne(-7.4 + 0.5 * k, -1.9, -7.8 + 0.55 * k, -1.4, "#9E6242", 0.36)

    def note(x, y, r, c):
        with repere(x, y, r, -18):
            ovale(0, 0, 1.0, 0.74, c)
        ligne(x + 0.86 * r, y - 0.2 * r, x + 0.86 * r, y - 4.0 * r, c, 0.34 * r)
        trait(
            trace(
                (x + 0.86 * r, y - 3.9 * r),
                (x + 1.3 * r, y - 3.0 * r, x + 2.4 * r, y - 2.9 * r),
                (x + 2.5 * r, y - 2.2 * r, x + 2.0 * r, y - 1.6 * r),
                ferme=False,
            ),
            c,
            0.42 * r,
        )

    def premier_plan():
        alea = random.Random(3)
        herbes(
            120,
            (0, 86, 100, 95),
            2.2,
            ("#8EC25E", "#5EA252", "#D2CE6E", "#3E7E4E"),
            alea,
        )

    def frise():
        """Petits crocodiles et zigzags."""
        remplir(rect(-1, 93.2, 102, 8), "#7E2E2A")
        for k in range(27):
            remplir(
                trace((-1 + 4 * k, 100.2), (1 + 4 * k, 98.6), (3 + 4 * k, 100.2)),
                "#FFC23E",
            )
        remplir(rect(-1, 93.2, 102, 0.6), "#FFC23E")
        ligne(-1, 94.5, 101, 94.5, "#FFF2CE", 0.3)
        for k in range(9):
            with repere(6 + 11 * k, 96.8, 0.98):
                remplir(
                    trace(
                        (-4.6, 0.3),
                        (-3.6, -0.7, -1.8, -0.6),
                        (0, -1.5, 1.8, -0.7),
                        (3.4, -0.4, 4.8, -0.9),
                        (3.6, 0.6, 1.8, 0.5),
                        (0, 1.3, -1.8, 0.5),
                        (-3.6, 0.9, -4.6, 0.3),
                    ),
                    "#FFF2CE",
                )
                for px, s in ((-1.3, -1), (-1.3, 1), (1.4, -1), (1.4, 1)):
                    ligne(px, 0.4 * s, px - 0.7, 1.5 * s, "#FFF2CE", 0.42)
                for d in (-0.9, 0, 0.9):
                    remplir(
                        trace((d - 0.3, 0), (d, -0.5), (d + 0.3, 0), (d, 0.5)),
                        "#C2502E",
                    )

    def drapeau():
        l, h = 19.5, 13.0
        with cadre_drapeau(l, h):
            for y1, t, c in (
                (0, 6, "#CE1126"),
                (6, 1, "#FFFFFF"),
                (7, 4, "#0C1C8C"),
                (11, 1, "#FFFFFF"),
                (12, 6, "#3A7728"),
            ):
                remplir(rect(0, y1 * h / 18, l, t * h / 18), c)

    # 1.6 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        fleuve()
        pirogue(51.0, 51.4, 0.92)
        cercle_de_pierres()
        bassin()
        tete_a_fleur_d_eau(54.6, 67.6, 1.0)
        fromager(11.0, 60.0)
        koriste(15.0, 90.8, 1.08)
        enfant(79.0, 80.6, 1.08)
        crocodile(69.4, 90.4, 1.0)
        caresse(79.0, 80.6, 1.08)
        martin_pecheur(47.6, 84.0, 0.92)
        note(35.0, 53.0, 0.72, "#D8384E")
        note(41.6, 47.6, 0.62, "#1E4EB2")
        premier_plan()
        assombrir_bords("#1E4A4E", 80)
        frise()
        drapeau()
    finally:
        painter.restore()
