################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.111 – Île de Man                                                         #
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


def draw_isle_of_man_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    Au Tourist Trophy, les motos foncent sur les routes ordinaires de l'île et décollent
    sur le pont en dos d'âne de Ballaugh. Un bélier Loaghtan à quatre cornes et un chat
    de Man, sans queue, n'en perdent pas une miette ; derrière tournent la grande roue de
    Laxey et le tramway du Snaefell ; la frise reprend le tartan mannois.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (56.0, 11.0)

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

    # 1.2 -- Ciel, mer et landes -----------------------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 64),
            degrade(0, 0, 0, 50, "#0E68D2", "#4EB0F2", "#B2E4F6", "#FFF6DC"),
        )
        halo(*SOLEIL, 42, 32, "#FFFBD2", 235)
        rayons(*SOLEIL, 34, 120, "#FFFFF0", 56)
        ovale(*SOLEIL, 4.8, 4.8, "#FFFFF2")
        alea = random.Random(1907)
        for x, y, l, h in ((60, 9, 8, 2.0), (92, 13, 9, 2.6), (6, 27, 9, 2.0)):
            nuage(x, y, l, h, "#FFFFFF", "#F6FBFF", "#A2CEEE", alea, 30)
        volee(((30, 27, 0.7), (33.4, 24.6, 0.6), (27.6, 23.6, 0.5)), "#FFFFFF")

    def mer_et_peel():
        alea = random.Random(8)
        remplir(
            rect(-1, 45, 60, 20), degrade(0, 45, 0, 60, "#0E66B8", "#2EA2D8", "#7ED8E2")
        )
        vagues(45.4, 60, ("#FFFFFF", "#A8E6F2", "#0E5EA8"), alea, 130, -1, 50)
        remplir(
            trace(
                (1, 51.4),
                (3, 47.4, 8, 46.6),
                (18, 45.4, 25, 47.4),
                (28, 49.0, 30, 51.4),
            ),
            degrade(0, 45, 0, 52, "#8EC25E", "#5E8E5A"),
        )
        halo(16, 51.6, 16, 0.8, "#FFFFFF", 220)
        # Château de Peel, en grès
        for x, y, l, h in (
            (4.6, 46.8, 17, 3.0),
            (6.2, 46.0, 2.6, 5.0),
            (12.0, 45.8, 3.6, 7.6),
            (20.4, 47.0, 2.4, 4.6),
        ):
            remplir(
                rect(x, y - h, l, h + 1), degrade(x, 0, x + l, 0, "#F2C2A2", "#C28A7E")
            )
            for k in range(int(l / 0.9)):
                remplir(rect(x + 0.9 * k, y - h - 0.5, 0.5, 0.6), "#E2AE94")
        for x, y in (
            (8.6, 45),
            (10.4, 45),
            (13.0, 41),
            (14.2, 41),
            (13.6, 43.6),
            (17, 45.4),
            (18.8, 45.4),
            (7.2, 43),
            (21.4, 44.4),
        ):
            remplir(rect(x, y, 0.5, 0.9), "#6E4A52")

    def snaefell():
        alea = random.Random(2036)
        for contour, c1, c2 in (
            (
                trace(
                    (20, 62),
                    (30, 50, 42, 44),
                    (54, 34.4, 64, 38),
                    (80, 42, 104, 34),
                    (104, 64),
                ),
                "#A2C2A8",
                "#6E9EA2",
            ),
            (
                trace(
                    (14, 66),
                    (28, 54.6, 44, 52),
                    (62, 45, 80, 51),
                    (92, 53, 104, 50),
                    (104, 66),
                ),
                "#A8D26A",
                "#5EA254",
            ),
        ):
            remplir(contour, degrade(0, 36, 0, 64, c1, c2))
            with decoupe(contour):
                for _ in range(nombre(80)):
                    x, y = alea.uniform(20, 102), alea.uniform(38, 64)
                    feuillu(
                        x,
                        y,
                        alea.uniform(1.4, 3.2),
                        alea.uniform(0.5, 1.0),
                        alea.choice(("#8E5EA8", "#6E9E4E")),
                        alea.choice(("#C27ECE", "#A2C65E")),
                        alea.choice(("#E8B2EA", "#D8E67E")),
                        alea,
                        0.6,
                    )
        # Tramway de montagne
        courbe(25, 57.6, 38, 47.4, 53, 41.6, "#F2E6D2", 0.6)
        with repere(41.6, 47.4, 0.8, -31):
            remplir(
                rect(-4.4, -4.6, 8.8, 4.0), degrade(0, -4.6, 0, 0, "#E2364A", "#A81E36")
            )
            remplir(rect(-4.4, -4.4, 8.8, 1.8), "#FFF6E2")
            for k in range(5):
                remplir(rect(-3.9 + 1.65 * k, -4.0, 1.1, 1.2), "#5E8EB8")
            remplir(rect(-4.8, -5.2, 9.6, 0.7), "#FFFFFF")
            for px in (-3, 3):
                ovale(px, -0.4, 0.7, 0.7, "#3A3444")

    def roue_de_laxey(x, y, r):
        """« Lady Isabella », la grande roue à eau."""
        alea = random.Random(1854)
        # Tour blanche et passerelle
        remplir(
            rect(x + 13.4, y - 17.6, 4.8, 36),
            degrade(x + 13, 0, x + 18, 0, "#FFFFFF", "#F2F2F6", "#A8AEC6"),
        )
        for k in range(6):  # escalier en spirale
            courbe(
                x + 13.0,
                y - 12.6 + 5.2 * k,
                x + 15.8,
                y - 11.0 + 5.2 * k,
                x + 18.6,
                y - 14.8 + 5.2 * k,
                "#3E4258",
                0.5,
            )
        remplir(rect(x + 12.4, y - 18.6, 6.8, 1.2), "#C22E3E")
        ligne(x + 15.8, y - 18, x + 15.8, y - 24, "#5E5E72", 0.3)
        remplir(
            trace(
                (x + 15.9, y - 24),
                (x + 18.4, y - 24.8, x + 21, y - 23.8),
                (x + 21, y - 20.6),
                (x + 18.4, y - 21.4, x + 15.9, y - 20.6),
            ),
            "#CF142B",
        )
        remplir(
            rect(x - 1.6, y - 15.4, 15.2, 1.3),
            degrade(0, y - 15.4, 0, y - 14, "#FFFFFF", "#B8BED2"),
        )
        remplir(rect(x - 1.6, y - 15.6, 15.2, 0.4), "#5EC2EE")
        courbe(x + 13.4, y - 8.6, x + 11.0, y - 13.2, x + 5.4, y - 14.2, "#D2D6E4", 0.7)
        for k in range(4):
            courbe(
                x - 1.5,
                y - 15.4 + 0.2 * k,
                x - 3.2 - 0.3 * k,
                y - 15.0,
                x - 3.4 - 0.4 * k,
                y - 11.8,
                rgba("#C2F0FF", 230),
                0.3,
            )
        # Roue
        ovale(x, y, r, r, rgba("#4E2A36", 90))
        for ep, c, k in (
            (1.9, "#7E1A2A", 1.0),
            (1.2, "#E2304A", 1.0),
            (0.5, "#FFFFFF", 0.9),
        ):
            jante = QPainterPath()
            jante.addEllipse(QPointF(x, y), k * r, k * r)
            trait(jante, c, ep)
        for k in range(24):
            t = math.tau * k / 24
            ligne(
                x,
                y,
                x + 0.9 * r * math.cos(t),
                y + 0.9 * r * math.sin(t),
                ("#E2304A", "#8E1E32")[k % 2],
                0.42,
            )
            ligne(
                x + 0.92 * r * math.cos(t),
                y + 0.92 * r * math.sin(t),
                x + 1.08 * r * math.cos(t + 0.05),
                y + 1.08 * r * math.sin(t + 0.05),
                "#5E1626",
                0.6,
            )
        ovale(x, y, 1.9, 1.9, "#22202E")
        ovale(x - 0.3, y - 0.3, 0.9, 0.9, "#FFC94E")
        for _ in range(nombre(70)):  # eau qui ruisselle
            t = math.radians(alea.uniform(-100, 60))
            px, py = x + r * math.cos(t), y + r * math.sin(t)
            ligne(px, py, px + 0.3, py + alea.uniform(1, 3), rgba("#E2F6FF", 210), 0.24)
        # Soubassement à arches
        mur = rect(x - 14.4, y + 4.6, 33.4, 18)
        moellons(
            mur,
            (x - 15, y + 4, x + 20, y + 24),
            1.7,
            0.9,
            ("#FFFFFF", "#F2F2F6", "#E2E4EE"),
            "#B8BCD0",
            3,
        )
        remplir(rect(x - 15, y + 4.2, 34.6, 0.9), "#C22E3E")
        for px in (-8.4, 1.6, 11.0):
            remplir(
                trace(
                    (x + px - 3.6, y + 13.4),
                    (x + px - 3.4, y + 7.0, x + px, y + 6.8),
                    (x + px + 3.4, y + 7.0, x + px + 3.6, y + 13.4),
                ),
                "#3E4258",
            )
            courbe(
                x + px - 3.4,
                y + 12,
                x + px,
                y + 1.8,
                x + px + 3.4,
                y + 12,
                "#22202E",
                0.5,
            )

    # 1.3 -- Public et pont ----------------------------------------------------

    def spectateurs():
        alea = random.Random(37)
        for k in range(11):
            x = 37.0 + 6.2 * k + alea.uniform(-0.8, 0.8)
            y = 66.0 + alea.uniform(-0.4, 0.6)
            haut = alea.choice(
                (
                    "#E2304A",
                    "#FFC93E",
                    "#2E72D2",
                    "#FFFFFF",
                    "#3EAE72",
                    "#FF7E3E",
                    "#7E4EC2",
                )
            )
            peau = alea.choice(("#FFD2B2", "#F2BE9A", "#A86E4E"))
            for s in (-1, 1):
                if alea.random() < 0.62:
                    ligne(x + 1.3 * s, y - 2.0, x + 2.6 * s, y - 6.6, haut, 0.9)
                    ovale(x + 2.7 * s, y - 7.0, 0.6, 0.6, peau)
            remplir(
                trace(
                    (x - 2.0, y + 2),
                    (x - 2.0, y - 2.4, x, y - 2.6),
                    (x + 2.0, y - 2.4, x + 2.0, y + 2),
                ),
                haut,
            )
            ovale(x, y - 4.4, 1.6, 1.8, peau)
            remplir(
                trace(
                    (x - 1.7, y - 4.6),
                    (x - 1.8, y - 6.7, x, y - 6.7),
                    (x + 1.8, y - 6.7, x + 1.7, y - 4.6),
                    (x, y - 5.4, x - 1.7, y - 4.6),
                ),
                alea.choice(("#5E3626", "#2A1E26", "#E8B85E", "#CF142B", "#2E72D2")),
            )
            for s in (-1, 1):
                ovale(x + 0.6 * s, y - 4.4, 0.2, 0.24, "#22182A")
            ovale(x, y - 3.4, 0.5, 0.36, "#8E2436")
            if k % 4 == 1:  # drapeau mannois
                ligne(x + 2.7, y - 6.6, x + 3.2, y - 11.6, "#E8D2A8", 0.26)
                remplir(
                    trace(
                        (x + 3.2, y - 11.6),
                        (x + 4.8, y - 12.2, x + 6.6, y - 11.4),
                        (x + 6.4, y - 9.0),
                        (x + 4.8, y - 9.8, x + 3.0, y - 9.2),
                    ),
                    "#CF142B",
                )
                ovale(x + 4.8, y - 10.6, 0.62, 0.6, "#FFFFFF")

    def muret():
        contour = trace(
            (-2, 66.6), (24, 65.4), (52, 67.0), (102, 66.0), (102, 75), (-2, 75)
        )
        moellons(
            contour,
            (-2, 65, 103, 76),
            2.1,
            1.0,
            ("#C2BAC2", "#A29AA8", "#D8D2D2", "#8E8698"),
            "#5E586E",
            12,
        )
        alea = random.Random(4)
        for k in range(30):
            x = -1 + 3.5 * k
            remplir(
                trace(
                    (x, 66.8),
                    (x + 0.3, 64.8),
                    (x + 2.6, 64.6 + 0.4 * (k % 2)),
                    (x + 3.1, 66.8),
                ),
                degrade(0, 64.6, 0, 67, "#E8E2E2", "#9E96A8"),
            )
        for _ in range(nombre(40)):
            ovale(
                alea.uniform(-1, 101),
                alea.uniform(65.4, 73),
                0.6,
                0.26,
                rgba("#8EB25E", 200),
            )

    def pont():
        alea = random.Random(11)
        herbe = trace(
            (-2, 98), (-2, 73.0), (30, 71.4, 60, 72.6), (84, 73.4, 102, 72.0), (102, 98)
        )
        remplir(herbe, degrade(0, 71, 0, 95, "#AEDA62", "#6EB04A", "#3E8446"))
        arriere = trace(
            (-2, 85.0),
            (18, 84.6, 34, 79.4),
            (50, 73.8, 66, 74.8),
            (84, 76.0, 102, 82.4),
            (102, 88),
            (84, 81.4, 66, 80.0),
            (50, 79.0, 34, 84.6),
            (18, 90.0, -2, 90.4),
        )
        pierre = trace(
            (-2, 98),
            (-2, 90.2),
            (18, 89.8, 34, 84.4),
            (50, 78.8, 66, 79.8),
            (84, 81.2, 102, 87.8),
            (102, 98),
        )
        moellons(
            pierre,
            (-2, 78, 103, 98),
            2.5,
            1.2,
            ("#D2C8C8", "#B2A8B2", "#E8E0DC", "#9A92A4"),
            "#665E74",
            5,
        )
        remplir(arriere, degrade(0, 74, 0, 90, "#8A8E9E", "#666A7E"))  # chaussée
        with decoupe(arriere):
            for _ in range(nombre(120)):
                x, y = alea.uniform(-1, 101), alea.uniform(74, 90)
                ligne(
                    x,
                    y,
                    x + alea.uniform(1, 4),
                    y,
                    rgba(alea.choice(("#4E5266", "#B2B6C6")), 120),
                    0.2,
                )
        trait(
            trace(
                (-2, 87.8),
                (18, 87.4, 34, 82.0),
                (50, 76.4, 66, 77.4),
                (84, 78.6, 102, 85.2),
                ferme=False,
            ),
            rgba("#FFFFFF", 200),
            0.4,
        )
        bord = lisser(
            [
                (-2, 90.3),
                (16, 89.0),
                (34, 84.2),
                (48, 80.2),
                (62, 79.4),
                (78, 80.8),
                (90, 83.6),
                (102, 87.8),
            ],
            6,
        )
        for k, ((x1, y1), (x2, y2)) in enumerate(
            zip(bord, bord[1:])
        ):  # bordures peintes
            ligne(x1, y1, x2, y2, ("#FFFFFF", "#22242E")[k % 2], 0.95)
        # Arche et ruisseau
        remplir(
            trace((50, 98), (50.4, 85.8, 60, 85.4), (69.6, 85.8, 70, 98)), "#E8E0DC"
        )
        remplir(
            trace((51.6, 98), (52, 87.2, 60, 86.8), (68, 87.2, 68.4, 98)),
            degrade(0, 87, 0, 94, "#2E3448", "#3E7E9E", "#8EDCEE"),
        )
        for k in range(5):
            courbe(
                53 + 0.8 * k,
                91.4 + 0.6 * k,
                60,
                92.2 + 0.6 * k,
                67 - 0.8 * k,
                91.4 + 0.6 * k,
                rgba("#FFFFFF", 180),
                0.24,
            )
        for k in range(9):
            t = math.radians(-172 + 20.6 * k)
            ligne(
                60 + 8.2 * math.cos(t),
                94 + 7.4 * math.sin(t),
                60 + 9.8 * math.cos(t),
                94 + 8.8 * math.sin(t),
                "#8E8698",
                0.3,
            )
        for x, y in ((78, 88), (86, 91), (45.6, 90)):  # lierre
            feuillu(x, y, 3.4, 2.0, "#2E7E46", "#5EAE4E", "#BEE26E", alea, 0.7)

    # 1.4 -- Moto --------------------------------------------------------------

    def moto(x, y, e, angle):
        rouge, blanc, bleu, noir = "#E2203A", "#FFFFFF", "#1E4EC2", "#1C1A28"
        with repere(x, y, e, angle, -1):
            for k in range(8):  # traînées de vitesse
                y1, x2 = -29 + 3.3 * k, -29 - 3 * ((k * 7) % 5)
                remplir(
                    trace(
                        (-14 - 1.6 * (k % 3), y1),
                        (x2, y1 + 0.2),
                        (-14 - 1.6 * (k % 3), y1 + 0.7),
                    ),
                    rgba("#5ECAFF", 200),
                )
            for px in (-12.4, 13.0):  # roues
                ovale(
                    px, -6.2, 6.3, 6.3, degrade(px - 6, 0, px + 6, 0, "#3A3848", noir)
                )
                ovale(px, -6.2, 4.7, 4.7, "#8E92A8")
                ovale(px, -6.2, 4.2, 4.2, "#2A2838")
                for k in range(6):
                    t = math.tau * k / 6 + 0.2
                    ligne(
                        px,
                        -6.2,
                        px + 4.4 * math.cos(t),
                        -6.2 + 4.4 * math.sin(t),
                        "#F2C23E",
                        0.8,
                    )
                ovale(px, -6.2, 2.0, 2.0, "#C8CCDA")
                ovale(px, -6.2, 0.9, 0.9, "#3A3848")
                courbe(
                    px - 5.6,
                    -8.6,
                    px - 3.6,
                    -12.2,
                    px + 0.6,
                    -12.1,
                    rgba("#FFFFFF", 140),
                    0.34,
                )
            ligne(-12.4, -6.2, -2.0, -8.0, "#B2B6C8", 1.7)  # bras oscillant
            ligne(13.0, -6.2, 8.8, -17.4, "#F2C23E", 1.3)  # fourche
            ligne(13.6, -6.0, 9.6, -17.4, "#8E92A8", 0.5)
            remplir(
                trace(
                    (8.6, -12.6),
                    (13.4, -14.0, 18.6, -10.2),
                    (17.0, -10.6, 14.6, -11.8),
                    (11.0, -12.2, 8.6, -12.6),
                ),
                rouge,
            )
            remplir(
                trace((-6.0, -13.6), (-4.4, -4.6), (4, -3.8), (4, -14)), "#3A3848"
            )  # moteur
            for k in range(4):
                ligne(-4.6, -12 + 1.7 * k, 1, -12 + 1.7 * k, "#8E92A8", 0.4)
            remplir(
                trace(
                    (-4.4, -8.2),
                    (-8.6, -9.4, -10.4, -13.4),
                    (-15.6, -16.4),
                    (-16.6, -14.4),
                    (-11.4, -10.8, -8.4, -6.6),
                    (-4.4, -6.2),
                ),
                degrade(0, -16, 0, -6, "#C2C8DA", "#5E627A"),
            )
            ovale(-16.1, -15.4, 0.6, 1.1, "#22202E")
            halo(-18.4, -16.6, 2.6, 1.6, "#FF9E3E", 200)
            remplir(
                trace(
                    (-2.8, -14.8),
                    (-9.4, -16.6, -18.4, -22.4),
                    (-19.0, -20.6),
                    (-14, -15.4, -9.6, -13.2),
                    (-4, -11.8),
                ),
                degrade(0, -22, 0, -12, "#FF5E5E", rouge, "#8E1230"),
            )
            remplir(
                trace(
                    (-8.0, -16.2),
                    (-13.0, -18.2, -17.8, -21.6),
                    (-17.4, -20.6),
                    (-12.6, -16.8, -8.0, -15.2),
                ),
                blanc,
            )
            ovale(-18.6, -21.6, 0.7, 0.8, "#FFD24E")
            # Jambe et corps du pilote
            cuir = degrade(0, -28, 0, -10, blanc, "#E2E8F4", "#A2AECA")
            remplir(
                trace(
                    (-9.4, -19.4),
                    (-8.0, -23.4, -3.6, -21.6),
                    (2.8, -18.6, 4.2, -15.4),
                    (4.4, -13.0, 2.0, -12.8),
                    (-0.8, -12.8, -2.4, -10.0),
                    (-3.6, -7.0, -3.4, -5.6),
                    (-6.4, -5.6),
                    (-6.6, -10.4, -4.6, -14.2),
                    (-8.0, -16.0, -9.4, -19.4),
                ),
                cuir,
            )
            remplir(
                trace(
                    (-6.6, -7.6), (-3.2, -7.6), (-1.0, -5.2, -1.2, -4.4), (-6.8, -4.4)
                ),
                noir,
            )
            remplir(
                trace((0.4, -17.4), (3.4, -16.8, 4.2, -14.8), (3.2, -13.0, 1.4, -13.2)),
                bleu,
            )
            # Carénage
            remplir(
                trace(
                    (6.6, -20.2),
                    (12.2, -21.2, 17.0, -16.6),
                    (15.6, -14.6, 12.4, -14.2),
                    (11.8, -9.4, 8.4, -4.0),
                    (2.4, -2.8, -4.8, -4.0),
                    (-2.6, -8.4),
                    (0.6, -12.6),
                    (3.6, -17.0, 6.6, -20.2),
                ),
                degrade(0, -21, 0, -3, "#FF5E5E", rouge, "#9E1230"),
            )
            remplir(
                trace(
                    (9.6, -13.4),
                    (10.4, -9.0, 7.4, -4.4),
                    (3.6, -3.4, -1.0, -3.6),
                    (3.4, -8.0, 9.6, -13.4),
                ),
                blanc,
            )
            remplir(
                trace(
                    (7.4, -9.0),
                    (7.4, -6.4, 5.6, -4.4),
                    (3.6, -3.8, 1.8, -3.9),
                    (4.4, -6.0, 7.4, -9.0),
                ),
                bleu,
            )
            ovale(7.2, -15.4, 3.0, 2.5, blanc)
            ligne(6.0, -16.7, 8.4, -16.7, noir, 0.6)
            ligne(8.4, -16.7, 6.8, -13.8, noir, 0.6)
            remplir(
                trace(
                    (13.4, -18.6),
                    (15.6, -17.6, 16.4, -16.4),
                    (14.4, -16.2, 13.4, -18.6),
                ),
                "#FFF6B2",
            )
            remplir(
                trace(
                    (-3.4, -15.0),
                    (-2.4, -20.6, 2.4, -20.6),
                    (6.4, -20.2, 6.8, -18.2),
                    (3.4, -14.6),
                    (-2.0, -12.8),
                ),
                degrade(0, -21, 0, -13, "#5E8EFF", bleu, "#122E7E"),
            )
            bulle = trace(
                (6.8, -20.0),
                (8.0, -25.0, 11.0, -23.6),
                (14.0, -21.4, 15.6, -17.8),
                (11.6, -20.4, 6.8, -20.0),
            )
            # Buste couché, bras, casque
            remplir(
                trace(
                    (-9.4, -19.6),
                    (-10.0, -24.6, -4.6, -27.2),
                    (0.0, -29.0, 4.8, -27.0),
                    (6.6, -25.0, 5.2, -22.4),
                    (1.0, -20.6, -4.0, -19.2),
                ),
                cuir,
            )
            remplir(
                trace(
                    (-8.8, -22.4),
                    (-6.0, -26.6, 0.4, -28.0),
                    (2.0, -27.4, 0.8, -26.2),
                    (-5.0, -24.6, -7.4, -20.4),
                ),
                rouge,
            )
            remplir(
                trace(
                    (-7.6, -20.0),
                    (-4.6, -23.6, 1.6, -25.2),
                    (2.4, -24.0, 0.4, -23.4),
                    (-3.6, -22.0, -5.4, -19.6),
                ),
                bleu,
            )
            remplir(
                trace(
                    (3.4, -26.2),
                    (6.6, -25.0, 6.2, -21.2),
                    (6.4, -19.4, 10.2, -18.8),
                    (10.4, -16.8),
                    (5.0, -16.6, 3.4, -19.4),
                    (1.6, -22.6, 3.4, -26.2),
                ),
                cuir,
            )
            remplir(
                trace((3.0, -20.6), (6.0, -20.0), (5.6, -18.4), (3.8, -18.4)), rouge
            )
            ovale(10.4, -17.8, 1.3, 1.15, noir)
            casque = trace(
                (5.2, -25.4),
                (4.6, -31.8, 9.6, -31.8),
                (14.4, -31.6, 14.2, -27.0),
                (13.8, -24.4, 11.4, -23.8),
                (7.4, -23.0, 5.2, -25.4),
            )
            remplir(casque, degrade(5, 0, 14, 0, "#9E1230", rouge, "#FF7E6E"))
            with decoupe(casque):
                remplir(trace((4, -30), (8, -31.4, 11, -33), (8, -34), (3, -33)), blanc)
                courbe(5, -27.6, 7.4, -29.4, 9.4, -31.8, "#FFC93E", 0.8)
            remplir(
                trace(
                    (9.8, -28.8),
                    (12.0, -29.4, 14.2, -28.4),
                    (14.4, -26.6, 13.6, -25.6),
                    (11.2, -25.0, 9.4, -26.0),
                    (9.0, -27.6, 9.8, -28.8),
                ),
                degrade(9, -29, 14, -25, "#8EDCFF", "#1E3E8E", "#0E1A3E"),
            )
            courbe(10.4, -28.0, 12.0, -28.6, 13.4, -28.0, "#FFFFFF", 0.4)
            remplir(bulle, rgba("#C2F0FF", 130))
            courbe(8.6, -24.0, 11.8, -23.0, 14.6, -19.0, "#FFFFFF", 0.44)

    # 1.5 -- Mouton à quatre cornes --------------------------------------------

    def belier(x, y, e):
        laine, moyen, sombre, brun = "#E2B88A", "#B27E56", "#6E4636", "#4E3030"
        alea = random.Random(4)
        with repere(x, y, e):
            halo(-1, 0.3, 18, 1.8, "#1E4A2E", 210)
            for px, c in (
                (-9.6, "#3A2428"),
                (3.4, "#3A2428"),
                (-12.4, brun),
                (6.4, brun),
            ):
                remplir(
                    trace(
                        (px - 1.5, -10),
                        (px - 1.1, -1.4),
                        (px - 1.4, 0),
                        (px + 1.6, 0),
                        (px + 1.2, -1.4),
                        (px + 1.7, -10),
                    ),
                    c,
                )
                ligne(px + 0.1, -0.9, px + 0.1, 0, "#1E1218", 0.26)
            # Toison en boucles
            boules = [
                (-13.4, -15.4, 4.4),
                (-8.6, -18.6, 5.0),
                (-2.6, -19.4, 5.2),
                (3.0, -18.6, 5.0),
                (6.4, -14.4, 4.8),
                (-13.0, -11.0, 4.0),
                (-7.0, -10.4, 4.6),
                (-0.6, -10.2, 4.6),
                (5.0, -10.4, 4.4),
                (-4, -14.6, 6.4),
            ]
            for r2, dx, dy, c in (
                (1.0, 0.4, 0.8, sombre),
                (0.95, 0, 0, moyen),
                (0.72, -0.4, -0.9, laine),
            ):
                for bx, by, r in boules:
                    ovale(bx + dx, by + dy, r * r2, 0.92 * r * r2, c)
            for _ in range(nombre(130)):
                t, d = alea.uniform(0, math.tau), math.sqrt(alea.random())
                px, py = -3.6 + 13.0 * d * math.cos(t), -14.6 + 7.4 * d * math.sin(t)
                courbe(
                    px - 0.7,
                    py,
                    px,
                    py - 1.2,
                    px + 0.7,
                    py,
                    rgba(alea.choice((sombre, "#FFE2BE", moyen, "#8E5E42")), 200),
                    0.34,
                )
            remplir(
                trace((-16.6, -15), (-20.0, -11.4), (-17.6, -8.6), (-15.4, -12)), moyen
            )
            # Encolure
            for px, py, r in ((8.0, -18.6, 4.4), (9.4, -14.8, 4.0)):
                ovale(px + 0.3, py + 0.6, r, r, sombre)
                ovale(px, py, 0.94 * r, 0.94 * r, moyen)
                ovale(px - 0.5, py - 0.8, 0.62 * r, 0.6 * r, laine)

            def corne(points, largeurs):
                axe = lisser(points, 9)
                remplir(
                    ruban(axe, largeurs),
                    degrade(
                        points[0][0] - 2,
                        0,
                        points[0][0] + 3,
                        0,
                        "#8E7262",
                        "#F2DEBA",
                        "#A88870",
                    ),
                )
                for k in range(2, len(axe) - 2, 2):
                    (x1, y1), (x2, y2) = axe[k - 1], axe[k + 1]
                    d = math.hypot(x2 - x1, y2 - y1) or 1
                    w = 0.94 * (
                        largeurs[0] + (largeurs[-1] - largeurs[0]) * k / len(axe)
                    )
                    nx, ny = -(y2 - y1) / d * w, (x2 - x1) / d * w
                    ligne(
                        axe[k][0] - nx,
                        axe[k][1] - ny,
                        axe[k][0] + nx,
                        axe[k][1] + ny,
                        rgba("#5E4038", 170),
                        0.26,
                    )

            with repere(10.4, -23.0):
                for s in (-1, 1):  # deux cornes dressées, deux enroulées
                    corne(
                        [
                            (1.6 * s, -4.4),
                            (3.4 * s, -10.4),
                            (6.8 * s, -15.6),
                            (11.4 * s, -19.0),
                        ],
                        (1.7, 1.35, 0.9, 0.2),
                    )
                    corne(
                        [
                            (3.0 * s, -3.2),
                            (7.4 * s, -4.6),
                            (9.8 * s, 0.0),
                            (7.6 * s, 4.4),
                            (5.2 * s, 3.6),
                        ],
                        (1.45, 1.35, 1.1, 0.75, 0.2),
                    )
                    remplir(
                        trace(
                            (3.0 * s, -1.6),
                            (6.6 * s, -2.4, 7.6 * s, 0.4),
                            (5.2 * s, 1.4, 3.0 * s, 0.6),
                        ),
                        degrade(0, -2, 0, 1, "#7E5442", brun),
                    )
                tete = trace(
                    (-3.6, -3.8),
                    (0, -6.4, 3.6, -3.8),
                    (4.4, 0.4, 2.9, 4.4),
                    (2.6, 7.4, 0, 7.6),
                    (-2.6, 7.4, -2.9, 4.4),
                    (-4.4, 0.4, -3.6, -3.8),
                )
                remplir(tete, degrade(-4, 0, 4, 0, "#A8725A", "#7E5040", brun))
                for px, py, r in (
                    (-2.0, -4.6, 1.5),
                    (0.2, -5.2, 1.8),
                    (2.2, -4.6, 1.5),
                ):  # toupet
                    ovale(px, py, r, 0.8 * r, moyen)
                    ovale(px - 0.2, py - 0.3, 0.6 * r, 0.44 * r, laine)
                ovale(0, 5.2, 2.5, 2.1, "#C29278")
                for s in (-1, 1):
                    ovale(2.5 * s, -0.8, 1.35, 1.25, "#FFF6E2")
                    ovale(2.5 * s + 0.4, -0.8, 0.95, 0.95, "#E8A83E")
                    remplir(rect(2.5 * s - 0.25, -1.1, 1.3, 0.62), "#160E16")
                    courbe(1.2 * s, -2.2, 2.6 * s, -3.0, 3.8 * s, -1.6, brun, 0.44)
                    courbe(0.5 * s, 4.4, 1.2 * s, 4.0, 1.3 * s, 5.0, "#3A2028", 0.42)
                courbe(-1.2, 6.4, 0, 6.9, 1.2, 6.4, "#3A2028", 0.34)
                ligne(0, 5.0, 0, 6.6, "#3A2028", 0.26)

    def chat_de_man(x, y, e):
        """Vu de dos : pas l'ombre d'une queue."""
        roux, clair, sombre = "#F28E3E", "#FFC27E", "#A84E26"
        with repere(x, y, e):
            halo(0, 0.3, 7, 1.1, "#1E3A2E", 210)
            corps = trace(
                (-4.6, 0.2),
                (-6.8, -6.0, -3.0, -10.4),
                (0, -12.6, 3.0, -10.4),
                (6.8, -6.0, 4.6, 0.2),
                (0, 1.2, -4.6, 0.2),
            )
            remplir(corps, degrade(-5, 0, 5, 0, clair, roux, sombre))
            with decoupe(corps):
                for k in range(5):
                    courbe(
                        -5.6,
                        -8.6 + 1.9 * k,
                        0,
                        -10.6 + 1.9 * k,
                        5.6,
                        -8.6 + 1.9 * k,
                        rgba(sombre, 190),
                        0.7,
                    )
                for k in range(8):  # houppette à la place de la queue
                    courbe(
                        0,
                        -1.0,
                        0.25 * (k - 3.5),
                        -2.0,
                        0.42 * (k - 3.5),
                        -2.6 + 0.07 * (k - 3.5) ** 2,
                        clair,
                        0.42,
                    )
                ligne(0, -9.6, 0, -4.0, rgba(sombre, 150), 0.5)
            for s in (-1, 1):
                ovale(3.9 * s, -0.4, 1.7, 0.9, roux)
                remplir(
                    trace((0.6 * s, -16.4), (2.9 * s, -19.4), (3.6 * s, -14.8)), roux
                )
                remplir(
                    trace((1.4 * s, -16.4), (2.7 * s, -18.2), (3.0 * s, -15.4)), sombre
                )
            ovale(0, -13.6, 3.9, 3.5, degrade(-4, 0, 4, 0, clair, roux, sombre))
            for d in (-1.3, 0, 1.3):
                courbe(d, -16.8, 0.8 * d, -15.0, 1.1 * d, -13.2, rgba(sombre, 200), 0.6)
            for s in (-1, 1):
                for k in range(3):
                    courbe(
                        3.2 * s,
                        -12.6 + 0.4 * k,
                        5.0 * s,
                        -13.0 + 0.6 * k,
                        6.4 * s,
                        -12.8 + 0.9 * k,
                        rgba("#FFFFFF", 230),
                        0.16,
                    )

    # 1.6 -- Frise et drapeau --------------------------------------------------

    def frise():
        """Tartan mannois : mer, bruyère, ajoncs, prés et chaumières."""
        remplir(rect(-1, 94.0, 102, 8), "#5EA2D8")
        bandes = (
            (0.0, 2.6, "#2E7E4E", 210),
            (3.4, 1.2, "#7E3E9E", 220),
            (5.4, 0.4, "#FFFFFF", 240),
            (6.4, 0.5, "#FFC93E", 240),
            (7.7, 1.1, "#7E3E9E", 170),
        )
        p = 9.6
        for k in range(11):
            for dx, l, c, a in bandes:
                remplir(rect(-1 + p * k + dx, 94, l, 6.4), rgba(c, a))
        for dy, h, c, a in (
            (94.0, 0.5, "#FFC93E", 255),
            (95.1, 1.5, "#2E7E4E", 150),
            (97.0, 0.36, "#FFFFFF", 220),
            (97.7, 0.9, "#7E3E9E", 150),
            (99.4, 0.6, "#FFC93E", 255),
        ):
            remplir(rect(-1, dy, 102, h), rgba(c, a))
        if detail:
            for k in range(130):  # sergé
                ligne(
                    -4 + 0.82 * k, 99.4, 0.6 + 0.82 * k, 94.5, rgba("#0E2E5E", 40), 0.2
                )

    def drapeau():
        l, h = 22.0, 11.0
        jambe = (
            (314, 136),
            (309, 119),
            (297, 92),
            (292, 88),
            (287, 87),
            (280, 87),
            (272, 94),
            (259, 97),
            (233, 110),
            (225, 108),
            (208, 93),
            (205, 92),
            (203, 94),
            (206, 102),
            (214, 112),
            (219, 124),
            (222, 127),
            (225, 127),
            (230, 123),
            (237, 121),
            (264, 118),
            (272, 115),
            (280, 110),
            (283, 141),
            (300, 150),
        )
        eperon = (
            (226, 126),
            (229, 128),
            (236, 126),
            (232, 131),
            (236, 136),
            (229, 135),
            (224, 139),
            (223, 134),
            (217, 132),
            (222, 130),
            (224, 126),
        )
        with cadre_drapeau(20.8, 10.4):
            painter.scale(10.4 / h, 10.4 / h)
            remplir(rect(0, 0, l, h), "#CF142B")
            for a in (0, 120, 240):  # trois jambes en armure
                with repere(l / 2, h / 2, l / 600, a):
                    for points, c, ep in (
                        (jambe, "#FFFFFF", 3.4),
                        (eperon, "#F9DD16", 2.0),
                    ):
                        contour = trace(*[(px - 300, py - 150) for px, py in points])
                        trait(contour, "#2A1420", ep)
                        remplir(contour, c)
                    for x1, y1, x2, y2 in (
                        (-20, -40, -14, -10),
                        (-28, -62, -8, -62),
                        (-34, -46, -20, -34),
                    ):
                        ligne(x1, y1, x2, y2, "#D8A81E", 5)

    def union_jack(l, h, bleu="#012169", rouge="#C8102E"):
        """Drapeau britannique dans le rectangle (0, 0, l, h)."""

        def barre(x1, y1, x2, y2, couleur, epaisseur):
            p = QPainterPath(QPointF(x1, y1))
            p.lineTo(x2, y2)
            plat, droit = Qt.PenCapStyle.FlatCap, Qt.PenStyle.SolidLine
            painter.strokePath(p, QPen(QColor(couleur), epaisseur, droit, plat))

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
            triangles.moveTo(l / 2, h / 2)
            triangles.lineTo(*a)
            triangles.lineTo(*b)
            triangles.closeSubpath()
        painter.save()
        painter.setClipPath(triangles, Qt.ClipOperation.IntersectClip)
        for y1, y2 in ((0, h), (h, 0)):
            barre(0, y1, l, y2, rouge, h * 0.133)
        painter.restore()
        for couleur, e in (("#FFFFFF", h / 3), (rouge, h / 5)):
            barre(l / 2, 0, l / 2, h, couleur, e)
            barre(0, h / 2, l, h / 2, couleur, e)
        painter.restore()

    def drapeau_national():
        """Drapeau de l'État dont dépend le territoire, à côté du sien."""
        l, h = 20.8, 10.4
        with cadre_drapeau(l, h, 26.4):
            union_jack(l, h)

    # 1.7 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        mer_et_peel()
        snaefell()
        roue_de_laxey(80.0, 38.0, 12.4)
        spectateurs()
        muret()
        pont()
        halo(62, 79.6, 20, 1.6, "#22182E", 190)
        moto(63.6, 73.4, 1.16, 7)
        herbes(
            60,
            (-2, 86, 34, 95),
            4.0,
            ("#8ECE4E", "#3E8E46", "#C8E87E"),
            random.Random(5),
            0.2,
        )
        herbes(
            50,
            (76, 87, 102, 95),
            3.6,
            ("#8ECE4E", "#3E8E46", "#C8E87E"),
            random.Random(6),
            0.2,
        )
        belier(17.6, 92.6, 1.02)
        chat_de_man(90.0, 93.4, 1.08)
        frise()
        assombrir_bords("#0E1E4E", 75)
        drapeau()
        drapeau_national()
    finally:
        painter.restore()
