################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.055 – Colombie                                                           #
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


def draw_colombia_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    Fête du Yipao dans la région du café : une jeep Willys surchargée de sacs, de bananes et de meubles
    se cabre sur ses roues arrière. Tout là-haut, la grand-mère boit son café sans en perdre une goutte.
    Palmiers à cire de la vallée de Cocora, papillons jaunes, orchidée ; frise en sombrero vueltiao.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (66.0, 9.0)
    CABRE = 25.0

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

    def brume(y, h, couleur, alpha):
        """Voile horizontal, plus dense en bas."""
        painter.fillRect(
            QRectF(-1, y, 102, h),
            degrade(0, y, 0, y + h, rgba(couleur, 0), rgba(couleur, alpha)),
        )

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

    # 1.2 -- Vallée de Cocora --------------------------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 70),
            degrade(0, 0, 0, 58, "#1E8ED2", "#5EC2E6", "#C2EEE2", "#FFF6CE"),
        )
        x, y = SOLEIL
        rayons(x, y, 20, 96, "#FFFBE2", 70)
        halo(x, y, 20, 18, "#FFFBE2", 245)
        ovale(x, y, 4.8, 4.8, "#FFF6C2")
        alea = random.Random(1810)
        for cx, cy, l, h in (
            (38.0, 14.0, 8.4, 3.6),
            (89.0, 17.0, 7.8, 3.2),
            (52.0, 30.0, 5.4, 2.0),
        ):
            nuage(cx, cy, l, h, "#FFFFFF", "#FFF6E2", "#9ECADE", alea, 22)

    def colline(points, haut, bas, tons, graine, n):
        """Versant velouté : prairie, haies et bosquets."""
        alea = random.Random(graine)
        axe = lisser(points, 10)
        contour = trace(axe[0], *axe[1:], (104, bas), (-4, bas))
        remplir(contour, degrade(0, haut, 0, bas, *tons))
        with decoupe(contour):
            for _ in range(nombre(n)):
                x, y = alea.choice(axe)
                y += alea.random() ** 1.4 * (bas - y)
                l = alea.uniform(2, 7)
                courbe(
                    x - l,
                    y + 0.3 * l,
                    x,
                    y - 0.2 * l,
                    x + l,
                    y + 0.24 * l,
                    rgba(alea.choice(("#FFF6A2", tons[-1])), 60),
                    alea.uniform(0.3, 1.0),
                )
            for _ in range(nombre(n // 3) if graine > 1 else 0):
                x, y = alea.choice(axe)
                y += 1.0 + alea.random() * (bas - y)
                r = alea.uniform(0.4, 0.9)
                ovale(x, y + 0.7 * r, 2.4 * r, 0.4 * r, rgba("#0E4E4E", 80))
                for d, k in ((-1.1, 0.8), (1.0, 0.75), (0, 1.1)):
                    ovale(
                        x + d * r,
                        y - 0.2 * k * r,
                        k * r,
                        0.9 * k * r,
                        degrade(
                            0,
                            y - r,
                            0,
                            y + r,
                            mix(tons[1], "#FFF6A2", 0.15),
                            mix(tons[-1], "#0E5E4E", 0.5),
                        ),
                    )

    def vallee():
        colline(
            (
                (-4, 36),
                (10, 30),
                (24, 34),
                (42, 28),
                (58, 35),
                (76, 26),
                (92, 31),
                (104, 27),
            ),
            26,
            62,
            ("#6EB2B6", "#4E9EA2", "#3E8E8E"),
            1,
            20,
        )
        brume(36, 12, "#F2FFF2", 190)
        colline(
            ((-4, 42), (12, 46), (28, 40), (46, 46), (62, 41), (80, 46), (104, 38)),
            38,
            70,
            ("#A2D27E", "#5EB26E", "#2E8E6E"),
            2,
            60,
        )
        brume(48, 9, "#FFFFE2", 130)
        colline(
            ((-4, 52), (14, 50), (34, 56), (56, 53), (80, 57), (104, 51)),
            49,
            76,
            ("#D2E67E", "#8ECA5E", "#3E9E5E"),
            3,
            80,
        )

    def palmes_de_cire():
        """Palmiers à cire, les plus hauts du monde."""
        tons = ("#1E6E52", "#2E8E5E", "#4EAE6A")
        for k, (x, pied, hx, hy, e) in enumerate(
            (
                (4, 54, 3.2, 31, 0.5),
                (35, 55, 35.8, 35, 0.46),
                (76, 56, 75.0, 33.0, 0.5),
                (66.5, 55, 67.0, 38, 0.42),
                (30.5, 62, 29.4, 21.6, 0.8),
                (72.0, 63, 71.2, 23.0, 0.82),
                (48.6, 60, 49.4, 26.0, 0.66),
                (61.0, 58, 60.4, 31.6, 0.6),
                (92.4, 60, 93.2, 11.6, 0.95),
            )
        ):
            palmier(
                x,
                pied,
                hx,
                hy,
                e,
                40 + k,
                tons,
                ("#7E7E92", "#FFFBEE"),
                "#E2F2A2",
                None,
            )
            for d, r in ((-0.9, 0.9), (0.8, 0.8), (0, 1.1)):
                ovale(
                    x + 1.4 * d * e,
                    pied - 0.1,
                    1.5 * r * e,
                    1.2 * r * e,
                    mix("#1E7E52", "#8ECA5E", 0.3 + 0.3 * d),
                )

    def fete():
        """Maison à balcon de Salento, fanions, spectateurs."""
        alea = random.Random(1842)
        remplir(
            rect(79.0, 44, 23, 38),
            degrade(79, 0, 101, 0, "#FFFFFF", "#FFF6E6", "#E2D2D2"),
        )
        remplir(rect(79.0, 74.6, 23, 7.4), degrade(79, 0, 101, 0, "#2EA6C6", "#1E7EA8"))
        toit = trace((75.6, 45.0), (80.4, 36.6), (102, 36.6), (102, 45.0))
        remplir(toit, degrade(0, 36, 0, 45, "#F29E6E", "#D2603E", "#A83E36"))
        with decoupe(toit):
            for k in range(20):
                courbe(
                    80 + 1.4 * k,
                    36.4,
                    78.6 + 1.42 * k,
                    41,
                    76.0 + 1.5 * k,
                    45.2,
                    rgba("#7E2A2E" if k % 2 else "#FFCE9E", 150),
                    0.4,
                )
        remplir(rect(75.6, 44.6, 27, 1.0), "#8E3636")
        for x, y, l, h, c1, c2 in (
            (82.4, 48.4, 5.4, 11.4, "#F2502E", "#FFC92E"),
            (93.4, 48.4, 5.4, 11.4, "#F2502E", "#FFC92E"),
            (84.0, 65.4, 6.0, 16.6, "#1E8E6E", "#FFC92E"),
            (94.4, 66.4, 6.0, 8.4, "#1E8E6E", "#FFC92E"),
        ):
            remplir(rect(x - 0.7, y - 0.7, l + 1.4, h + 0.7), c2)
            remplir(
                rect(x, y, l, h),
                degrade(
                    0,
                    y,
                    0,
                    y + h,
                    mix(c1, "#FFFFFF", 0.15),
                    c1,
                    mix(c1, "#1E1238", 0.35),
                ),
            )
            ligne(x + l / 2, y, x + l / 2, y + h, mix(c1, "#1E1238", 0.5), 0.3)
            for i in (0, 1):
                for j in range(int(h / 3.6)):
                    trait(
                        rect(x + 0.6 + i * l / 2, y + 0.8 + 3.6 * j, l / 2 - 1.2, 2.4),
                        mix(c1, "#FFFFFF", 0.35),
                        0.24,
                    )
        for x, haut, peau, robe, cheveux, s in (
            (84.8, 0.0, "#B2744E", "#F2387E", "#2E1A26", -1),
            (89.8, 0.8, "#D29E72", "#FFD23E", "#5E3426", 1),
            (95.6, 0.2, "#7E4E3A", "#2E9ED2", "#1E1220", -1),
        ):  # au balcon
            y = 54.0 + haut
            bras = lisser(
                [
                    (x + 1.8 * s, y + 1.6),
                    (x + 3.4 * s, y - 1.6),
                    (x + 2.6 * s, y - 5.2),
                ],
                7,
            )
            remplir(ruban(bras, (0.95, 0.8, 0.5)), peau)
            remplir(
                trace(
                    (x + 2.5 * s, y - 5.4),
                    (x + 4.6 * s, y - 7.8),
                    (x + 5.0 * s, y - 4.8),
                ),
                "#FFFFFF",
            )
            remplir(
                trace(
                    (x - 2.4, y + 6),
                    (x - 2.6, y + 0.8, x - 1.0, y + 0.4),
                    (x + 1.0, y + 0.4),
                    (x + 2.6, y + 0.8, x + 2.4, y + 6),
                ),
                degrade(
                    x - 2.4,
                    0,
                    x + 2.4,
                    0,
                    mix(robe, "#FFFFFF", 0.25),
                    robe,
                    mix(robe, "#3E1246", 0.3),
                ),
            )
            ovale(x, y - 2.0, 2.05, 2.2, cheveux)
            ovale(x, y - 1.5, 1.6, 1.8, peau)
            for d in (-0.6, 0.6):
                ovale(x + d, y - 1.7, 0.22, 0.27, "#1E1220")
            remplir(
                trace(
                    (x - 0.6, y - 0.8),
                    (x + 0.6, y - 0.8),
                    (x, y + 0.3, x - 0.6, y - 0.8),
                ),
                "#9E2A3A",
            )
        for k in range(14):  # balustrade
            remplir(
                rect(78.4 + 1.75 * k, 56.6, 0.75, 5.0),
                "#F28E2E" if k % 2 else "#FFC92E",
            )
        remplir(rect(77.4, 55.8, 25, 1.1), "#1E7EA8")
        remplir(
            rect(77.4, 61.0, 25, 1.7), degrade(0, 61, 0, 62.7, "#2EA6C6", "#1E5E8E")
        )
        for x in (79.8, 87.2, 92.6, 99.4):
            for _ in range(12):
                ovale(
                    x + alea.uniform(-1.6, 1.6),
                    62.6 + alea.uniform(-1.0, 1.4),
                    0.6,
                    0.55,
                    alea.choice(("#2E8E4E", "#5EB25E", "#F2387E", "#FF6E4E")),
                )
        fil = trace((76.0, 45.6), (52, 56, 20, 45), ferme=False)
        trait(fil, "#FFFFFF", 0.24)
        for k in range(17):
            p, q = fil.pointAtPercent((k + 0.4) / 17), fil.pointAtPercent(
                (k + 0.95) / 17
            )
            remplir(
                trace(
                    (p.x(), p.y()), (q.x(), q.y()), ((p.x() + q.x()) / 2, p.y() + 3.0)
                ),
                ("#FFCD00", "#0E4EA2", "#D8203A")[k % 3],
            )

    def piste():
        alea = random.Random(1927)
        contour = trace(
            (-1, 101),
            (-1, 72.0),
            (30, 66.6, 60, 69.6),
            (82, 72.6, 101, 78.0),
            (101, 101),
        )
        remplir(contour, degrade(0, 68, 0, 93, "#F2C28E", "#D28E62", "#9E5A4A"))
        with decoupe(contour):
            for _ in range(nombre(150)):
                x, y = alea.uniform(0, 100), alea.uniform(69, 93)
                r = 0.05 * (y - 60) * alea.uniform(0.4, 1.5)
                ovale(
                    x,
                    y,
                    r,
                    0.36 * r,
                    rgba(alea.choice(("#FFE2B2", "#A8664E", "#C2805A")), 170),
                )
            for y, creux in ((86.6, -2.0), (90.4, -1.4)):
                courbe(
                    -1, y + 3.0, 26, y + creux, 101, y + 1.6, rgba("#8E4E42", 150), 1.4
                )

    # 1.3 -- Le chargement -----------------------------------------------------

    def lettres(texte, x, y, h, c, ep):
        """Capitales en lignes brisées."""
        formes = {
            "A": (((0, 4), (1.1, 0), (2.2, 4)), ((0.45, 2.7), (1.75, 2.7))),
            "C": (
                (
                    (2.1, 0.7),
                    (1.5, 0),
                    (0.6, 0),
                    (0, 0.8),
                    (0, 3.2),
                    (0.6, 4),
                    (1.5, 4),
                    (2.1, 3.3),
                ),
            ),
            "E": (((2, 0), (0, 0), (0, 4), (2, 4)), ((0, 2), (1.6, 2))),
            "F": (((2, 0), (0, 0), (0, 4)), ((0, 2), (1.6, 2))),
            "I": (((0.5, 0), (0.5, 4)),),
            "L": (((0, 0), (0, 4), (2, 4)),),
            "S": (
                (
                    (2, 0.6),
                    (1.4, 0),
                    (0.6, 0),
                    (0, 0.7),
                    (0.3, 1.6),
                    (1.7, 2.3),
                    (2, 3.2),
                    (1.4, 4),
                    (0.6, 4),
                    (0, 3.4),
                ),
            ),
            "W": (((0, 0), (0.7, 4), (1.4, 1.2), (2.1, 4), (2.8, 0)),),
            "Y": (((0, 0), (1.1, 1.9), (2.2, 0)), ((1.1, 1.9), (1.1, 4))),
        }
        for signe in texte:
            for points in formes[signe]:
                trait(
                    trace(
                        *[(x + px * h / 4, y + py * h / 4) for px, py in points],
                        ferme=False
                    ),
                    c,
                    ep,
                )
            x += h * {"I": 0.42, "W": 0.94}.get(signe, 0.76)

    def sac(x, y, l, h, texte=False):
        """Sac de jute rebondi, oreilles nouées."""
        for s in (-1, 1):
            remplir(
                trace(
                    (x + 0.9 * s * l, y - 0.7 * h),
                    (x + 1.16 * s * l, y - 1.24 * h),
                    (x + 0.6 * s * l, y - 0.94 * h),
                ),
                "#C2925E",
            )
        contour = trace(
            (x - l, y - 0.2 * h),
            (x - 1.08 * l, y - h, x - 0.7 * l, y - h),
            (x, y - 1.1 * h, x + 0.7 * l, y - h),
            (x + 1.08 * l, y - h, x + l, y - 0.2 * h),
            (x + l, y + 0.1 * h, x + 0.7 * l, y),
            (x, y + 0.12 * h, x - 0.7 * l, y),
            (x - l, y + 0.1 * h, x - l, y - 0.2 * h),
        )
        remplir(contour, degrade(0, y - h, 0, y, "#F2D29E", "#D2A26A", "#96683E"))
        with decoupe(contour):
            if detail:
                for k in range(int(4 * l)):
                    ligne(
                        x - l + 0.5 * k,
                        y - 1.1 * h,
                        x - l + 0.5 * k + 0.3,
                        y,
                        rgba("#8E5E36", 60),
                        0.14,
                    )
                for k in range(int(3 * h)):
                    ligne(
                        x - l,
                        y - h + 0.36 * k,
                        x + l,
                        y - h + 0.36 * k,
                        rgba("#FFEAC2", 70),
                        0.12,
                    )
        if texte:
            lettres("CAFE", x - 0.36 * h * 1.8, y - 0.76 * h, 0.48 * h, "#6E2A2E", 0.4)
            ligne(
                x + 0.42 * h * 1.45,
                y - 0.8 * h,
                x + 0.42 * h * 1.66,
                y - 0.9 * h,
                "#6E2A2E",
                0.34,
            )

    def regime(x, y, e, angle):
        """Régime de bananes plantains."""
        with repere(x, y, e, angle):
            ligne(0, -7.4, 0, 8.0, "#7E6E3E", 1.1)
            for j in range(4):
                py = 6.4 - 3.4 * j
                for k in (-2, 2, -1, 1, 0):  # mains de fruits, pointes relevées
                    doigt = (
                        ruban(
                            lisser(
                                [
                                    (0.5 * k, py),
                                    (1.75 * k, py + 0.7),
                                    (2.5 * k, py - 1.2 + 0.2 * abs(k)),
                                    (2.7 * k, py - 3.4 + 0.3 * abs(k)),
                                ],
                                6,
                            ),
                            (0.4, 0.95, 0.95, 0.25),
                        )
                        if k
                        else ruban(
                            [(0, py + 0.4), (0, py - 1.2), (0, py - 3.4)],
                            (0.7, 1.0, 0.3),
                        )
                    )
                    remplir(
                        doigt,
                        degrade(
                            0, py - 3.4, 0, py + 1.2, "#F2EE7E", "#B2D24E", "#4E9E3E"
                        ),
                    )
                    trait(doigt, rgba("#2E6E2E", 170), 0.18)

    def armoire(x, y, l, h):
        """L'armoire de famille et son miroir."""
        remplir(
            rect(x, y, l, h), degrade(x, 0, x + l, 0, "#E29A56", "#BE6E3A", "#8E4630")
        )
        remplir(
            trace(
                (x - 0.8, y + 0.4),
                (x + 0.4, y - 1.4, x + 0.5 * l, y - 1.8),
                (x + l - 0.4, y - 1.4, x + l + 0.8, y + 0.4),
            ),
            "#A8562E",
        )
        for i in (0, 1):
            remplir(rect(x + 0.7 + i * l / 2, y + 1.2, l / 2 - 1.4, h - 5.0), "#8E4A2E")
            remplir(
                rect(x + 1.1 + i * l / 2, y + 1.6, l / 2 - 2.2, h - 5.8),
                (
                    degrade(0, y, 0, y + h - 4, "#EAFAFF", "#8ECAE2")
                    if i
                    else degrade(0, y, 0, y + h, "#D28A4A", "#B2643A")
                ),
            )
        ligne(
            x + l / 2 + 1.8,
            y + h - 6.0,
            x + l - 1.6,
            y + 3.0,
            rgba("#FFFFFF", 200),
            0.6,
        )
        remplir(rect(x + 0.8, y + h - 3.0, l - 1.6, 2.2), "#D28A4A")
        for px in (0.28, 0.72):
            ovale(x + px * l, y + h - 1.9, 0.44, 0.44, "#FFE28E")

    def poule(x, y, e, sens, c, ombre):
        with repere(x, y, e, 0, sens):
            remplir(
                trace(
                    (-3.6, -5.2),
                    (-3.0, -2.6),
                    (0, -3.0, 1.0, -4.8),
                    (1.4, -7.4, 3.0, -7.2),
                    (4.4, -6.8, 4.0, -4.6),
                    (4.2, -0.4, 0.4, 0),
                    (-3.4, 0.2, -4.6, -3.4),
                ),
                degrade(0, -7, 0, 0, c, c, ombre),
            )
            remplir(
                trace((2.0, -6.8), (2.2, -8.8, 3.0, -7.8), (3.6, -8.8, 3.9, -6.8)),
                "#E2203A",
            )
            remplir(trace((4.0, -6.2), (5.4, -5.6), (4.0, -5.2)), "#FFB21E")
            ovale(4.0, -4.6, 0.4, 0.66, "#E2203A")
            ovale(3.2, -6.1, 0.34, 0.36, "#1E1220")
            courbe(-2.4, -2.4, -0.4, -1.0, 1.4, -2.8, ombre, 0.4)

    def grand_mere(x, y, e, redresse):
        """En rocking-chair au sommet, tasse bien horizontale."""
        peau, ombre = "#C98E62", "#9A5E46"
        with repere(x, y, e, 0):
            # Berceuse
            courbe(-7.4, -0.4, 0, 2.0, 7.4, -1.4, "#7E3E2A", 1.0)
            for x1, y1, x2, y2 in (
                (-3.6, 0.4, -4.6, -14.6),
                (4.4, 0.2, 3.8, -5.6),
                (-3.8, -4.4, 4.2, -5.2),
                (-4.0, -8.4, 3.8, -8.8),
                (3.8, -8.8, 4.0, -5.0),
            ):
                ligne(x1, y1, x2, y2, "#A8562E", 0.9)
            remplir(
                trace((-5.6, -15.0), (-4.2, -15.4), (-3.0, -4.6), (-4.4, -4.4)),
                "#D28A4A",
            )
            # Jupe, bas et souliers
            for d in (0.0, 1.5):
                ligne(5.4 + d, -2.8, 5.8 + d, -0.6, "#F2EEF6", 1.1)
                remplir(
                    trace(
                        (4.8 + d, -0.8),
                        (6.6 + d, -0.8),
                        (8.0 + d, 0.0, 7.8 + d, 0.6),
                        (4.8 + d, 0.6),
                    ),
                    "#2E1A26",
                )
            remplir(
                trace(
                    (-3.4, -7.6),
                    (-3.8, -4.4, -2.0, -4.2),
                    (3.4, -4.4),
                    (4.2, -2.4),
                    (8.0, -2.4),
                    (7.6, -6.4, 4.6, -7.4),
                    (0, -8.8),
                ),
                degrade(-3, 0, 8, 0, "#8E3E9E", "#C25EC2", "#7E2E8E"),
            )
            for k in range(3):
                ovale(-1.0 + 2.6 * k, -5.8 - 0.2 * (k % 2), 0.46, 0.46, "#FFD2F2")
            # Buste et châle
            remplir(
                trace(
                    (-3.6, -7.0),
                    (-4.6, -11.6, -2.6, -14.0),
                    (0.2, -14.6, 1.4, -12.0),
                    (2.4, -9.0, 1.6, -7.2),
                ),
                degrade(-4, 0, 2, 0, "#FFFFFF", "#D8CADE"),
            )
            remplir(
                trace(
                    (-4.0, -8.4),
                    (-4.8, -12.0, -2.4, -14.2),
                    (0.0, -14.4, 1.2, -12.4),
                    (0.4, -9.6, -1.0, -8.0),
                ),
                degrade(-4, 0, 1, 0, "#FF8E5E", "#F2502E", "#C2304E"),
            )
            for k in range(5):
                ligne(
                    -3.9 + 0.75 * k,
                    -8.4 + 0.1 * k,
                    -4.1 + 0.75 * k,
                    -7.2,
                    "#FFC92E",
                    0.3,
                )
            # Tête
            remplir(
                trace((-1.6, -13.2), (0.4, -13.2), (0.6, -15.4), (-1.8, -15.4)), ombre
            )
            ovale(-3.4, -18.2, 1.6, 1.6, radial(-3.8, -18.8, 2.0, "#FFFFFF", "#B2AEC6"))
            ovale(-0.4, -17.4, 2.9, 3.1, degrade(-3, 0, 2, 0, "#FFFFFF", "#CECADE"))
            remplir(
                trace(
                    (-1.0, -19.2),
                    (1.8, -20.0, 2.4, -17.6),
                    (3.2, -16.8),
                    (2.5, -16.4),
                    (2.4, -14.2, 0.4, -14.4),
                    (-1.6, -14.8, -1.6, -17.0),
                ),
                degrade(-1, 0, 3, 0, "#E2AE82", peau),
            )
            courbe(0.9, -17.6, 1.5, -18.1, 2.1, -17.6, "#2E1A26", 0.36)
            courbe(0.6, -15.6, 1.4, -14.8, 2.3, -15.6, "#9E2A36", 0.36)
            halo(0.6, -16.4, 0.9, 0.7, "#FF7E6E", 130)
            lunette = QPainterPath()
            lunette.addEllipse(QPointF(1.5, -17.6), 0.95, 0.95)
            trait(lunette, "#6E4E2E", 0.22)
            ligne(-1.0, -17.8, 0.6, -17.7, "#6E4E2E", 0.22)
            # Bras et tasse
            bras = ruban(
                lisser([(-1.4, -12.4), (0.8, -9.8), (4.4, -11.4)], 8), (1.4, 1.2, 0.8)
            )
            bras.addEllipse(QPointF(-1.4, -12.4), 1.4, 1.4)
            bras.setFillRule(Qt.FillRule.WindingFill)
            remplir(bras, degrade(0, -13, 0, -9, "#FFFFFF", "#D2C2DA"))
            ovale(4.8, -11.6, 0.85, 0.8, peau)
            with repere(5.8, -12.2, 1, redresse):
                for d in (-0.5, 0.7):
                    trait(
                        trace(
                            (d, -2.0),
                            (d - 1.1, -3.2, d, -4.4),
                            (d + 1.1, -5.6, d, -6.8),
                            ferme=False,
                        ),
                        rgba("#FFFFFF", 220),
                        0.44,
                    )
                remplir(
                    trace(
                        (-1.7, -1.6),
                        (1.7, -1.6),
                        (1.5, 1.2, 0, 1.2),
                        (-1.5, 1.2, -1.7, -1.6),
                    ),
                    degrade(-1.7, 0, 1.7, 0, "#FFFFFF", "#D2DAEE"),
                )
                ovale(0, -1.6, 1.7, 0.42, "#5E2E1E")
                ovale(0, 1.3, 2.3, 0.4, "#FFFFFF")

    def chargement():
        """Du bas vers le haut : sacs, armoire, bananes, matelas, grand-mère."""
        # Cage à poules à l'arrière
        remplir(rect(-16.4, -17.0, 9.4, 8.8), rgba("#3E1E2E", 120))
        poule(-12.6, -8.8, 0.84, -1, "#FFF6EA", "#D2AE92")
        poule(-10.0, -8.8, 0.74, 1, "#E28E4E", "#9E4E2E")
        for k in range(8):
            ligne(-16.2 + 1.3 * k, -17.0, -16.2 + 1.3 * k, -8.4, "#E2203A", 0.36)
        for y in (-17.0, -12.8, -8.4):
            ligne(-16.4, y, -7.0, y, "#E2203A", 0.5)
        armoire(-9.6, -42.4, 11.4, 16.0)
        for x, y, t in (
            (-10.6, -17.2, False),
            (-3.0, -17.2, True),
            (4.2, -17.2, False),
            (-7.0, -21.6, True),
            (1.0, -21.6, False),
        ):
            sac(x, y, 4.1, 4.6, t)
        regime(-12.2, -34.0, 0.84, 4)
        regime(5.6, -31.6, 0.8, -4)
        # Matelas rayé, noué de cordes
        matelas = QPainterPath()
        matelas.addRoundedRect(QRectF(-13.4, -47.2, 19.4, 3.6), 1.7, 1.7)
        remplir(matelas, degrade(0, -47.2, 0, -43.6, "#FFFFFF", "#E2E6F6", "#A8B2D6"))
        with decoupe(matelas):
            for k in range(14):
                ligne(
                    -13 + 1.5 * k,
                    -48,
                    -13 + 1.5 * k,
                    -43,
                    "#2E7EC2" if k % 2 else "#E23E5E",
                    0.44,
                )
        for a, b in (
            ((-13.8, -20.4), (-9.8, -44.0)),
            ((7.8, -19.4), (2.2, -44.0)),
            ((-10.0, -27.6), (2.2, -27.6)),
        ):
            ligne(*a, *b, "#6E3E2A", 0.75)
            ligne(*a, *b, "#F2D29E", 0.42)
        # Marmites
        for x, y, r, c in ((9.2, -21.4, 1.9, "#C2CADA"), (9.6, -25.0, 1.4, "#F28E2E")):
            remplir(
                trace(
                    (x - r, y - 0.7 * r),
                    (x + r, y - 0.7 * r),
                    (x + 0.9 * r, y + r, x, y + r),
                    (x - 0.9 * r, y + r, x - r, y - 0.7 * r),
                ),
                degrade(
                    x - r,
                    0,
                    x + r,
                    0,
                    mix(c, "#FFFFFF", 0.5),
                    c,
                    mix(c, "#2E1E3E", 0.4),
                ),
            )
            ovale(x, y - 0.7 * r, r, 0.3 * r, mix(c, "#2E1E3E", 0.5))

    # 1.4 -- La jeep -----------------------------------------------------------

    def roue(x, y, r):
        ovale(x, y, r, r, "#1E1824")
        if detail:
            for k in range(26):
                with repere(x, y, 1, 13.85 * k):
                    remplir(rect(r - 0.7, -0.36, 1.0, 0.72), "#2E2636")
        ovale(x, y, 0.82 * r, 0.82 * r, "#3E3648")
        ovale(
            x,
            y,
            0.6 * r,
            0.6 * r,
            degrade(x - r, y - r, x + r, y + r, "#FFF2C2", "#FFC92E", "#D28E1E"),
        )
        ovale(x, y, 0.34 * r, 0.34 * r, "#8E2A2E")
        ovale(x, y, 0.2 * r, 0.2 * r, "#F2EEF6")
        for k in range(5):
            a = math.radians(72 * k)
            ovale(
                x + 0.46 * r * math.cos(a),
                y + 0.46 * r * math.sin(a),
                0.055 * r,
                0.055 * r,
                "#5E2A2E",
            )

    def conducteur(x, y, e):
        """Arriero moustachu, ruana sur l'épaule, chapeau salué bien haut."""
        peau, ombre = "#C2845A", "#8E5440"
        with repere(x, y, e, 7):
            # Bras levé et chapeau aguadeño
            remplir(
                ruban(
                    lisser([(1.0, -9.4), (5.4, -13.4), (6.2, -19.0)], 8),
                    (1.7, 1.35, 0.9),
                ),
                degrade(0, 0, 7, 0, "#FFFFFF", "#D2D6EA"),
            )
            ovale(6.3, -19.8, 1.1, 1.1, peau)
            with repere(7.4, -21.4, 1, 24):
                remplir(
                    trace((-2.6, -0.4), (-2.6, -4.0, 0, -3.8), (2.6, -4.0, 2.6, -0.4)),
                    degrade(-3, 0, 3, 0, "#FFFFFF", "#E2D6C6"),
                )
                remplir(rect(-2.65, -1.5, 5.3, 1.1), "#241A2A")
                ovale(0, -0.2, 5.2, 0.95, degrade(-5, 0, 5, 0, "#FFFFFF", "#DACEBE"))
            # Buste
            remplir(
                trace(
                    (-3.8, 0),
                    (-4.6, -7.0, -2.8, -10.4),
                    (0, -11.6, 2.6, -10.2),
                    (4.2, -6.6, 3.4, 0),
                ),
                degrade(-4, 0, 4, 0, "#FFFFFF", "#F2F2FA", "#C2C6DE"),
            )
            ruana = trace(
                (-4.4, 0.4),
                (-5.2, -7.6, -3.0, -10.8),
                (-0.6, -11.6, 0.4, -10.6),
                (-0.4, -5.0, -0.8, 0.4),
            )
            remplir(ruana, degrade(-5, 0, 0, 0, "#D2203E", "#A8123E"))
            with decoupe(ruana):
                for k, c in enumerate(("#FFC92E", "#1E5EA8", "#FFC92E")):
                    ligne(-6, -7.4 + 2.2 * k, 1, -7.0 + 2.2 * k, c, 0.62)
            remplir(
                trace(
                    (-1.6, -10.8),
                    (0.4, -9.0),
                    (2.0, -10.8),
                    (0.8, -11.6),
                    (-0.6, -11.6),
                ),
                "#F2203E",
            )
            # Tête
            remplir(rect(-1.4, -12.6, 2.6, 2.2), ombre)
            tete = trace(
                (-2.8, -15.6),
                (-2.6, -18.8, 0.2, -18.8),
                (2.6, -18.8, 2.9, -16.4),
                (3.9, -15.0),
                (3.0, -14.6),
                (3.0, -11.6, 0.8, -11.4),
                (-2.4, -11.6, -2.8, -15.6),
            )
            remplir(tete, degrade(-3, 0, 4, 0, ombre, peau, mix(peau, "#FFE2B2", 0.35)))
            remplir(
                trace(
                    (2.8, -17.0),
                    (0.0, -17.2, -0.8, -15.4),
                    (-2.4, -14.0, -3.0, -14.6),
                    (-3.8, -19.8, 0.2, -19.8),
                    (2.8, -19.8, 2.8, -17.0),
                ),
                "#2A1A24",
            )
            ovale(1.8, -15.9, 0.36, 0.44, "#1A1018")
            courbe(1.0, -17.0, 1.8, -17.5, 2.6, -16.9, "#2A1A24", 0.36)
            courbe(1.6, -12.7, 2.3, -12.2, 2.9, -12.8, "#8E2A2E", 0.34)
            remplir(
                trace((3.3, -14.4), (1.6, -14.8, 0.4, -12.6), (1.8, -13.4, 3.4, -13.4)),
                "#2A1A24",
            )

    def jeep():
        """Willys rouge, vue de profil."""
        rouge, clair, ombre = "#E2203A", "#FF7E6E", "#9E1238"
        # Pare-brise, volant, siège
        remplir(trace((8.6, -17), (8.0, -22.4), (10.0, -22.6), (11.4, -17)), "#3E2A36")
        conducteur(9.6, -15.4, 0.94)
        ligne(18.8, -16.0, 18.4, -26.4, "#5E2A3E", 1.5)
        ligne(18.8, -16.0, 18.4, -26.4, "#F2EEF6", 0.8)
        remplir(
            trace((18.9, -17.0), (18.5, -26.0), (19.6, -26.0), (20.2, -17.0)),
            rgba("#E2F8FF", 170),
        )
        ligne(14.6, -20.4, 16.8, -17.0, "#241A2A", 1.0)
        ligne(13.6, -19.4, 15.8, -21.2, "#241A2A", 0.8)
        remplir(
            ruban(
                lisser([(10.4, -23.6), (12.0, -20.4), (14.4, -20.2)], 8),
                (1.5, 1.2, 0.8),
            ),
            degrade(0, -24, 0, -19, "#FFFFFF", "#C2C6DE"),
        )
        ovale(14.8, -20.3, 0.95, 0.9, "#C2845A")
        remplir(
            ruban(
                lisser([(8.0, -14.6), (13.8, -15.8), (15.4, -10.0)], 8), (2.3, 2.1, 1.7)
            ),
            degrade(0, -18, 0, -10, "#8E7A6E", "#5E4A4E"),
        )
        # Caisse
        caisse = trace(
            (-7.4, -7.2),
            (-7.4, -17.2),
            (6.4, -17.2),
            (7.4, -12.6, 10.0, -12.2),
            (13.4, -12.2, 14.4, -17.0),
            (18.0, -17.2),
            (26, -17.0, 32.6, -15.4),
            (33.4, -15.0, 33.4, -13.6),
            (33.4, -6.4),
            (20.0, -6.0),
            (-1, -6.0),
        )
        remplir(caisse, degrade(0, -17.4, 0, -6, clair, rouge, rouge, ombre))
        with decoupe(caisse):
            halo(25, -17.0, 9, 1.8, "#FFFFFF", 170)
            ligne(18.4, -17, 18.4, -6, rgba("#6E0A2E", 160), 0.4)
            courbe(18.8, -14.6, 26, -14.4, 33.4, -13.0, rgba("#6E0A2E", 110), 0.34)
            for k in range(5):
                ligne(
                    20.2 + 0.9 * k,
                    -12.8,
                    20.2 + 0.9 * k,
                    -10.4,
                    rgba("#5E0A2A", 170),
                    0.36,
                )
            remplir(rect(-7.4, -8.0, 41, 2.2), rgba("#5E0A2A", 120))
            for s in ((0, -6.2), (26.6, -6.2)):
                ovale(*s, 7.4, 7.4, "#3E1226")
        lettres("WILLYS", 21.4, -16.7, 1.5, "#FFF6E2", 0.34)
        # Ailes plates, marchepied, pare-chocs, phare
        remplir(
            trace(
                (17.6, -10.6),
                (20.2, -14.8),
                (33.0, -14.6),
                (35.6, -13.8),
                (35.6, -12.7),
                (21.2, -13.2),
                (18.8, -9.8),
            ),
            degrade(0, -14.4, 0, -10.4, clair, rouge, ombre),
        )
        remplir(
            trace(
                (-8.0, -10.0),
                (-6.0, -13.8, 0, -13.8),
                (6.0, -13.8, 8.0, -10.0),
                (7.0, -10.0),
                (5.0, -12.6, 0, -12.6),
                (-5.0, -12.6, -7.0, -10.0),
            ),
            degrade(0, -14, 0, -10, clair, ombre),
        )
        remplir(rect(7.4, -7.4, 12.0, 1.3), "#3E2A36")
        remplir(rect(33.2, -8.8, 3.0, 2.0), degrade(0, -9, 0, -7, "#F2F2F8", "#6E667E"))
        halo(35.4, -14.6, 3.4, 3.0, "#FFF6B2", 220)
        remplir(
            trace((32.8, -16.0), (34.6, -15.8), (34.6, -13.4), (32.8, -13.4)), "#B2AEC2"
        )
        ovale(34.7, -14.6, 0.7, 1.35, "#FFFBE2")
        roue(26.6, -6.2, 6.2)
        roue(0, -6.2, 6.2)

    def yipao(x, y, e):
        """Tout l'attelage bascule autour de la roue arrière."""
        alea = random.Random(1988)
        halo(x + 5 * e, y + 0.4, 25 * e, 2.6, "#4E1E2E", 200)
        with repere(x, y - 6.2 * e, e, -CABRE):
            painter.translate(0, 6.2)
            chargement()
            grand_mere(-3.6, -47.8, 0.96, CABRE)
            jeep()
        for k in range(20):  # nuage de poussière
            d = alea.random()
            halo(
                x - 7 * e - 21 * d,
                y - 0.2 - 3.6 * d * alea.random(),
                2.4 + 3.4 * d,
                1.6 + 2.2 * d,
                "#FFE6BE",
                165 - 70 * d,
            )

    # 1.5 -- Premier plan ------------------------------------------------------

    def papillon(x, y, e, angle):
        """Papillon jaune de Macondo."""
        with repere(x, y, e, angle):
            for s in (-1, 1):
                remplir(
                    trace(
                        (0, 0),
                        (0.6 * s, -3.4, 3.4 * s, -3.2),
                        (3.8 * s, -1.0, 0.4 * s, 0.4),
                    ),
                    degrade(0, -3, 0, 0, "#FFE23E", "#FFC21E"),
                )
                remplir(
                    trace(
                        (0, 0.2), (3.0 * s, 0.0, 2.8 * s, 1.8), (1.4 * s, 3.0, 0, 0.8)
                    ),
                    "#FFB21E",
                )
                trait(
                    trace(
                        (0.6 * s, -2.4),
                        (1.4 * s, -3.6, 3.4 * s, -3.2),
                        (3.9 * s, -1.8, 2.6 * s, -0.4),
                        ferme=False,
                    ),
                    "#A8621E",
                    0.26,
                )
            ligne(0, -1.0, 0, 1.4, "#5E3426", 0.44)

    def cafeier():
        """Branches de caféier chargées de cerises."""
        alea = random.Random(1730)
        for pts in (
            [(-2, 95), (3, 84), (9.6, 76.4)],
            [(-2, 90), (0, 76), (3.4, 66.4)],
            [(3, 97), (7.4, 91.4), (12.6, 88.4)],
        ):
            axe = lisser(pts, 9)
            trait(trace(*axe, ferme=False), "#7E5236", 0.8)
            for k in range(3, len(axe), 3):
                (x, y), a = axe[k], 58 if k % 2 else -128
                pente = math.degrees(
                    math.atan2(pts[-1][1] - pts[0][1], pts[-1][0] - pts[0][0])
                )
                feuille(
                    x,
                    y,
                    pente + a,
                    alea.uniform(6.4, 8.0),
                    1.9,
                    alea.choice(("#1E7E4E", "#2E9E5E", "#167046")),
                    "#B2E68E",
                )
            for k in range(2, len(axe), 4):
                x, y = axe[k]
                for m in range(4):
                    px, py = x + alea.uniform(-1.1, 1.1), y + alea.uniform(-0.8, 1.3)
                    ovale(
                        px,
                        py,
                        0.95,
                        1.0,
                        (
                            radial(
                                px - 0.3, py - 0.4, 1.3, "#FFB2A2", "#E2203A", "#9E0E2E"
                            )
                            if m
                            else radial(px - 0.3, py - 0.4, 1.3, "#F2F2A2", "#8EBE3E")
                        ),
                    )
            feuille(
                *axe[-1],
                math.degrees(
                    math.atan2(axe[-1][1] - axe[-5][1], axe[-1][0] - axe[-5][0])
                ),
                6.4,
                1.6,
                "#4EB26E",
                "#D2F2A2"
            )

    def orchidee(x, y, r, angle):
        """Cattleya trianae, la fleur nationale."""
        with repere(x, y, r / 10, angle):
            for a in (-90, 32, 148):  # sépales
                with repere(0, 0, 1, a):
                    remplir(
                        trace(
                            (0, 0),
                            (3.4, -2.6, 8.0, -1.8),
                            (9.6, -0.6, 10.2, 0),
                            (9.6, 0.6, 8.0, 1.8),
                            (3.4, 2.6, 0, 0),
                        ),
                        degrade(0, 0, 10, 0, "#F2C2F2", "#D29EE2"),
                    )
                    courbe(1, 0, 5, 0.3, 9.4, 0, "#B27ECA", 0.24)
            for s in (-1, 1):  # grands pétales ondulés
                petale = trace(
                    (0, 0.6),
                    (1.4 * s, -5.6, 5.4 * s, -7.0),
                    (8.2 * s, -8.0, 9.4 * s, -5.8),
                    (11.4 * s, -4.4, 10.4 * s, -2.0),
                    (10.8 * s, 0.8, 8.0 * s, 1.6),
                    (4.4 * s, 3.2, 0, 0.6),
                )
                remplir(
                    petale, degrade(0, 0, 10 * s, 0, "#FFE6FA", "#EEB2EA", "#CE86D6")
                )
                trait(petale, "#B26EC2", 0.2)
                for k in range(4):
                    courbe(
                        0.8 * s,
                        0,
                        4.6 * s,
                        -3.6 + 1.5 * k,
                        8.6 * s,
                        -5.2 + 2.0 * k,
                        rgba("#A85EBE", 120),
                        0.2,
                    )
            labelle = trace(
                (-1.6, -0.8),
                (-4.6, 2.2, -3.6, 5.2),
                (-4.4, 7.8, -1.8, 8.2),
                (0, 9.8, 1.8, 8.2),
                (4.4, 7.8, 3.6, 5.2),
                (4.6, 2.2, 1.6, -0.8),
            )
            remplir(labelle, degrade(0, -1, 0, 9, "#F27ECA", "#D21E8E", "#8E0E6E"))
            trait(labelle, "#FFB2E2", 0.34)
            remplir(
                trace(
                    (-1.8, 1.0),
                    (-2.6, 4.4, 0, 5.0),
                    (2.6, 4.4, 1.8, 1.0),
                    (0, -0.4, -1.8, 1.0),
                ),
                degrade(0, 0, 0, 5, "#FFF29E", "#FFC21E"),
            )
            ovale(0, 0, 1.1, 1.7, "#FFF6FF")

    def orchidees():
        for x, y, a, l in (
            (101, 94, -118, 21),
            (96, 95, -96, 17),
            (101, 90, -150, 17),
            (88, 95, -128, 13),
            (84, 95, -60, 9),
        ):
            feuille(x, y, a, l, 0.15 * l, "#2E8E5E" if l > 16 else "#1E7650", "#B2E68E")
        orchidee(93.4, 84.6, 7.4, 8)
        orchidee(80.8, 88.2, 5.6, -10)

    # 1.6 -- Frise et drapeau --------------------------------------------------

    def frise():
        """Bandes et pintas du sombrero vueltiao."""
        creme, noir = "#FFF2D2", "#241A1E"
        remplir(rect(-1, 92.9, 102, 8), creme)
        for y, e in ((93.2, 0.7), (94.35, 0.4), (98.65, 0.4), (99.7, 0.7)):
            ligne(-1, y, 101, y, noir, e)
        for k in range(13):
            x = 8 * k + 2
            if k % 2:  # losange à gradins
                for j in range(-3, 4):
                    l = 3.4 - 0.95 * abs(j)
                    remplir(rect(x - l, 96.5 + (j - 0.5) * 0.52, 2 * l, 0.54), noir)
                for j in range(-1, 2):
                    l = 1.5 - 0.9 * abs(j)
                    remplir(
                        rect(x - l, 96.5 + (j - 0.5) * 0.52, 2 * l, 0.54),
                        "#E2203A" if j == 0 else creme,
                    )
            else:  # épis tressés
                for j in range(-2, 3):
                    remplir(
                        trace(
                            (x + 1.3 * j - 0.7, 94.9),
                            (x + 1.3 * j, 94.9),
                            (x + 1.3 * j + 0.7, 96.5),
                            (x + 1.3 * j, 98.1),
                            (x + 1.3 * j - 0.7, 98.1),
                            (x + 1.3 * j, 96.5),
                        ),
                        noir,
                    )

    def drapeau():
        l, h = 18.9, 12.6
        with cadre_drapeau(l, h):
            remplir(rect(0, 0, l, h), "#FFCD00")
            remplir(rect(0, h / 2, l, h / 2), "#003087")
            remplir(rect(0, 0.75 * h, l, h / 4), "#C8102E")

    # 1.7 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        vallee()
        palmes_de_cire()
        fete()
        piste()
        yipao(42.0, 88.6, 1.02)
        for x, y, e, a in (
            (26.6, 27.4, 0.7, 16),
            (31.0, 34.0, 0.56, -20),
            (6.0, 44.0, 0.7, 24),
            (3.6, 57.4, 0.6, -12),
            (40.4, 39.0, 0.62, 30),
            (62.4, 41.6, 0.6, -18),
            (76.4, 70.6, 0.62, 14),
            (66.4, 84.6, 0.6, -24),
        ):
            papillon(x, y, e, a)
        cafeier()
        orchidees()
        assombrir_bords("#0E3E4E", 70)
        frise()
        drapeau()
    finally:
        painter.restore()
