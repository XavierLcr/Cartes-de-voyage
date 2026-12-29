################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.048 – République centrafricaine                                          #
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


def draw_central_african_republic_icon(
    painter: QPainter, centre: QPointF, taille: float
):
    """
    Au cœur de la forêt de Dzanga-Sangha, jusqu'à cent cinquante éléphants se retrouvent chaque
    jour dans une même clairière, Dzanga Bai, pour l'eau et la boue pleines de sels minéraux. C'est
    le plus grand spa du monde ! Une cliente mijote dans son bain, serviette sur la tête, rondelle
    de concombre sur l'œil, et fait des bulles avec sa trompe ; un gorille des plaines la masse,
    son petit tient la douche, un bongo rayé apporte les serviettes. Au fond, les chutes de Boali ;
    tout autour, des papillons, dont les ailes servent à Bangui à composer des tableaux, comme sur
    la frise.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (60.0, 8.0)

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

    def brume(y, h, couleur, alpha):
        """Voile horizontal, plus dense en bas."""
        painter.fillRect(
            QRectF(-1, y, 102, h),
            degrade(0, y, 0, y + h, rgba(couleur, 0), rgba(couleur, alpha)),
        )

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

    def branche(points, largeurs, sombre, moyen, clair, graine=1):
        """Branche ou tronc, éclairé d'un côté, avec quelques fibres."""
        axe = lisser(points, 9)
        remplir(ruban(axe, largeurs), sombre)
        remplir(ruban(axe, largeurs, 0.0, 1), moyen)
        remplir(ruban(axe, largeurs, 0.5, 0.95), clair)
        if not detail:
            return
        alea = random.Random(graine)
        fibres = QPainterPath()
        for _ in range(nombre(10 + 1.5 * len(axe))):
            i = alea.randint(0, len(axe) - 4)
            x, y = axe[i]
            xb, yb = axe[min(len(axe) - 1, i + alea.randint(3, 8))]
            d = alea.uniform(-0.7, 0.7) * min(largeurs[0], largeurs[-1])
            fibres.moveTo(x + d, y + d)
            fibres.lineTo(xb + d, yb + d)
        trait(fibres, rgba(sombre, 130), 0.14)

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

    # 1.2 -- La forêt, les chutes et la clairière ------------------------------

    def membre(points, largeurs, couleur):
        """Bras, patte ou tuyau, articulations arrondies."""
        p = ruban(lisser(points, 8), largeurs)
        for k, q in enumerate(points):
            r = largeurs[round(k * (len(largeurs) - 1) / (len(points) - 1))]
            p.addEllipse(QPointF(*q), r, r)
        p.setFillRule(Qt.FillRule.WindingFill)
        remplir(p, couleur)

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 60),
            degrade(0, 0, 0, 50, "#8EDED6", "#E6F6C6", "#FFE6A6", "#FFC2A2"),
        )
        rayons(60, 8, 20, 110, "#FFFFFF", 60)
        halo(60, 8, 40, 26, "#FFFFE2", 230)

    def foret():
        """Trois rideaux d'arbres, de la brume vers l'avant."""
        alea = random.Random(14)
        for y0, haut, tons, n in (
            (44.0, 12.0, ("#7EBE9E", "#A2D6AE", "#D2EEC2"), 17),
            (48.0, 9.0, ("#3E8E72", "#5EAE7E", "#A6D68E"), 14),
        ):
            for k in range(n):
                x = -3 + 106 * k / (n - 1) + alea.uniform(-1.6, 1.6)
                h = haut * alea.uniform(0.7, 1.3) + (7.0 if x < 6 or x > 88 else 0)
                ligne(x, y0 + 6, x, y0 - h + 3, mix(tons[0], "#5E4E4E", 0.4), 0.8)
                feuillu(
                    x,
                    y0 - h + 2,
                    alea.uniform(4.4, 6.6),
                    alea.uniform(2.8, 4.2),
                    *tons,
                    alea,
                    0.8
                )
            painter.fillRect(QRectF(-1, y0 - 1, 102, 16), QColor(tons[0]))
            brume(y0 - 1, 4, "#FFF6DE", 110)

    def chutes():
        """Les chutes de Boali, sur leurs gradins de roche."""
        alea = random.Random(6)
        roche = trace(
            (-3, 30.6),
            (8, 28.6, 18, 30.0),
            (27, 30.4, 32, 33.4),
            (35, 42, 38, 57),
            (-3, 59),
        )
        remplir(roche, degrade(0, 28, 0, 58, "#7E6E6E", "#5E4E56", "#3E3644"))
        with decoupe(roche):
            for x, l in ((3.0, 7.4), (13.0, 8.6), (24.0, 7.0)):
                nappe = trace(
                    (x - 0.5 * l, 28.0),
                    (x + 0.5 * l, 28.0),
                    (x + 0.6 * l, 40, x + 0.8 * l, 59),
                    (x - 0.7 * l, 59),
                    (x - 0.6 * l, 40, x - 0.5 * l, 28.0),
                )
                remplir(nappe, degrade(0, 28, 0, 58, "#FFFFFF", "#D2F2F2", "#FFFFFF"))
                with decoupe(nappe):
                    for _ in range(nombre(26)):
                        u = alea.uniform(-0.6, 0.6)
                        y = alea.uniform(28, 48)
                        ligne(
                            x + u * l,
                            y,
                            x + 1.3 * u * l,
                            y + alea.uniform(5, 12),
                            alea.choice(("#A6DEE6", "#FFFFFF", "#8ECEDA")),
                            alea.uniform(0.2, 0.5),
                        )
            for y in (36.0, 45.0):  # ressauts
                for x in (1.0, 9.0, 18.4, 29.0):
                    ovale(
                        x + alea.uniform(-1, 1),
                        y + alea.uniform(-1, 1),
                        alea.uniform(1.4, 2.6),
                        0.9,
                        "#6E5E62",
                    )
        for x, y, q in (
            (-1.0, 30.0, 4.4),
            (8.2, 29.2, 1.8),
            (18.6, 29.6, 1.8),
            (30.6, 32.0, 3.2),
            (35.6, 45.0, 3.4),
            (37.6, 53.0, 3.6),
        ):
            feuillu(x, y, q, 0.7 * q, "#2E7E5E", "#4EA662", "#B2E27E", alea, 0.8)
        halo(14, 57, 24, 5, "#FFFFFF", 220)

    def clairiere():
        """Eau dorée, bancs de sable et boue."""
        alea = random.Random(9)
        painter.fillRect(
            QRectF(-1, 57, 102, 38),
            degrade(0, 57, 0, 92, "#D2EEC2", "#8ED6BE", "#4EB2A6", "#2E8E92"),
        )
        halo(60, 60, 40, 6, "#FFFFE6", 200)
        for x, y, l, h in (
            (82, 62.4, 26, 2.6),
            (30, 64.0, 16, 1.8),
            (96, 71.0, 16, 2.8),
        ):
            ovale(x, y, l, h, "#F2D69E")
            ovale(x, y - 0.4, 0.92 * l, 0.8 * h, "#FFEBC2")
        vagues(60, 92, ("#FFFFFF", "#D2F6E2", "#2E9696"), alea, 170)
        for y, tons in (
            (49.6, ("#3E8E72", "#5EAE7E", "#A6D68E")),
            (54.6, ("#2E7E66", "#4E9E6E", "#A6D67E")),
        ):  # lisière
            for k in range(13):
                feuillu(
                    38.0 + 5.4 * k,
                    y + alea.uniform(-1.4, 1.0),
                    4.4,
                    3.4,
                    *tons,
                    alea,
                    0.8
                )
        for x, y, s in ((90.4, 60.6, 0.5), (76.0, 59.6, 0.4), (97.0, 61.0, 0.44)):
            silhouette(x, y, s)

    def silhouette(x, y, e):
        """Éléphant lointain, dans la brume."""
        with repere(x, y, e, 0, -1):
            c = "#8E9A9A"
            for u in (-5.0, -2.4, 2.6, 5.0):
                remplir(rect(u - 1.0, -5.0, 2.0, 5.4), c)
            remplir(
                trace(
                    (-7.4, -4.0),
                    (-8.4, -12.0, 0, -12.6),
                    (5.0, -13.4, 8.0, -13.0),
                    (12.6, -12.0, 12.4, -7.0),
                    (12.0, -2.0, 13.4, -0.6),
                    (11.6, 0.2, 10.4, -2.4),
                    (9.6, -5.4, 7.4, -5.4),
                    (6.4, -3.6, 6.2, -3.4),
                    (-7.4, -4.0),
                ),
                c,
            )
            ovale(6.4, -9.4, 2.4, 3.0, "#7E8A8E")

    # 1.3 -- Le bain de boue ---------------------------------------------------

    GRIS = ("#C6BECA", "#9A90A2", "#746A7E", "#524860")

    def oreille(s):
        with repere(43.0, 52.0, 1.0, 0, s):
            o = trace(
                (6.0, -7.0),
                (12.0, -14.6, 20.0, -10.6),
                (26.0, -6.0, 23.4, 3.0),
                (20.4, 11.6, 13.0, 10.6),
                (7.0, 9.0, 6.0, 3.0),
            )
            remplir(o, radial(12, -4, 16, GRIS[1], GRIS[2], GRIS[3]))
            remplir(
                trace(
                    (8.0, -5.4),
                    (13.0, -11.0, 18.6, -8.0),
                    (22.4, -4.0, 20.6, 2.4),
                    (18.0, 8.6, 12.6, 7.8),
                    (8.4, 6.0, 8.0, 1.0),
                ),
                radial(13, -2, 12, "#E2B2AE", "#C28E92"),
            )
            for k in range(3):
                courbe(
                    9.0,
                    -2.0 + 2.6 * k,
                    14.0,
                    -4.0 + 3.4 * k,
                    18.6,
                    -3.4 + 3.6 * k,
                    rgba("#8E5E6A", 130),
                    0.3,
                )

    def baigneuse():
        """Éléphante de forêt, oreilles rondes, dans sa boue."""
        halo(52, 82, 38, 9, "#2E5E5E", 120)
        ovale(52.0, 80.6, 35.0, 9.6, "#A2704A")
        boue = QPainterPath()
        boue.addEllipse(QPointF(52.0, 79.8), 34.0, 8.8)
        remplir(boue, degrade(0, 71, 0, 89, "#E2B27E", "#BE8656", "#9A6440"))
        dos = trace(
            (36.0, 82.0),
            (36.0, 58.0, 46.0, 48.0),
            (58.0, 41.0, 70.0, 49.6),
            (80.0, 58.0, 78.6, 80.0),
            (60.0, 86.0, 36.0, 82.0),
        )
        remplir(dos, radial(56, 48, 34, GRIS[0], GRIS[1], GRIS[2], GRIS[3]))
        with decoupe(dos):
            for k in range(5):
                courbe(
                    66 + 2.4 * k,
                    50 + 3 * k,
                    70 + 2 * k,
                    62,
                    66 + 2.6 * k,
                    78,
                    rgba(GRIS[3], 120),
                    0.3,
                )
        with decoupe(boue):  # la boue passe devant le corps
            remplir(
                trace(
                    (14, 78),
                    (30, 74.6, 44, 76.0),
                    (56, 77.6, 66, 75.0),
                    (78, 72.6, 90, 76),
                    (90, 92),
                    (14, 92),
                ),
                degrade(0, 71, 0, 89, "#E2B27E", "#BE8656", "#9A6440"),
            )
            trait(
                trace(
                    (14, 78),
                    (30, 74.6, 44, 76.0),
                    (56, 77.6, 66, 75.0),
                    (78, 72.6, 90, 76),
                    ferme=False,
                ),
                "#F2D2A2",
                0.7,
            )
        oreille(1)
        oreille(-1)
        tete = trace(
            (32.0, 50.0),
            (31.0, 38.0, 43.0, 37.4),
            (55.0, 38.0, 54.0, 50.0),
            (53.6, 58.6, 49.6, 62.6),
            (43.0, 66.0, 36.4, 62.6),
            (32.4, 58.6, 32.0, 50.0),
        )
        remplir(tete, radial(39, 43, 21, GRIS[0], GRIS[1], GRIS[2]))
        # Masque d'argile
        with decoupe(tete):
            remplir(
                trace(
                    (33.0, 47.0),
                    (36.0, 42.4, 43.0, 44.4),
                    (50.0, 42.4, 53.0, 47.0),
                    (55.0, 58.0, 49.0, 60.4),
                    (46.6, 56.0, 43.0, 56.0),
                    (39.4, 56.0, 37.0, 60.4),
                    (31.0, 58.0, 33.0, 47.0),
                ),
                rgba("#F2E2C2", 225),
            )
        # Trompe pendante, qui souffle dans la boue
        axe = lisser([(43.0, 52.0), (43.0, 60.0), (42.0, 69.0), (43.4, 77.0)], 12)
        trompe = ruban(axe, (6.0, 5.4, 4.4, 3.6))
        ovale(43.0, 52.4, 6.0, 5.0, degrade(37, 0, 49, 0, GRIS[0], GRIS[1], GRIS[2]))
        remplir(trompe, degrade(37, 0, 49, 0, GRIS[0], GRIS[1], GRIS[2]))
        with decoupe(trompe):
            for i in range(12, len(axe), 3):
                x, y = axe[i]
                courbe(
                    x - 6, y - 0.6, x, y + 1.2, x + 6, y - 0.6, rgba(GRIS[3], 170), 0.34
                )
        for s in (-1, 1):  # petites défenses
            remplir(
                trace(
                    (43 + 5.6 * s, 60.0),
                    (43 + 7.4 * s, 64.0, 43 + 6.0 * s, 67.4),
                    (43 + 5.0 * s, 64.0, 43 + 3.8 * s, 61.0),
                ),
                "#FFF6DE",
            )
        # Œil ravi, rondelle de concombre
        ovale(49.2, 50.4, 2.3, 2.5, "#FFFFFF")
        ovale(48.7, 50.8, 1.3, 1.5, "#2E1E2E")
        ovale(49.2, 50.2, 0.44, 0.46, "#FFFFFF")
        with decoupe(rect(46.4, 47.4, 5.6, 2.6)):
            ovale(49.2, 50.4, 2.5, 2.7, "#E2CEB2")
        ligne(46.8, 50.0, 51.6, 50.0, "#5E4656", 0.4)
        ovale(36.8, 50.4, 3.1, 3.1, "#3E9E4E")
        ovale(36.8, 50.4, 2.6, 2.6, "#D2F2AE")
        for k in range(6):
            a = math.radians(60 * k)
            ovale(
                36.8 + 1.3 * math.cos(a), 50.4 + 1.3 * math.sin(a), 0.42, 0.3, "#8ECE6E"
            )
        # Turban de serviette
        remplir(
            trace(
                (33.0, 42.0),
                (32.0, 33.0, 40.0, 29.6),
                (47.0, 26.4, 52.0, 32.0),
                (55.0, 36.0, 53.4, 42.0),
                (43.0, 38.0, 33.0, 42.0),
            ),
            degrade(32, 0, 54, 0, "#FFFFFF", "#FFE2EA", "#F2A6BE"),
        )
        remplir(
            trace(
                (38.0, 33.0),
                (40.0, 24.0, 47.0, 25.4),
                (52.6, 27.4, 49.6, 33.4),
                (44.0, 37.0, 38.0, 33.0),
            ),
            degrade(38, 25, 50, 35, "#FFFFFF", "#FFC2D2"),
        )
        for a, b, c in (
            ((34.4, 39.6), (40.0, 32.0), (49.0, 33.0)),
            ((52.0, 39.4), (47.0, 33.4), (39.4, 33.0)),
            ((40.4, 31.0), (43.0, 27.4), (47.4, 27.4)),
        ):
            courbe(*a, *b, *c, "#E286A6", 0.4)
        # Bulles et éclaboussures
        ovale(43.4, 78.4, 6.4, 1.9, "#8E5A3A")
        alea = random.Random(3)
        for _ in range(26):
            x, y, q = (
                43.4 + alea.gauss(0, 3.4),
                78.0 - alea.uniform(-0.6, 3.0),
                alea.uniform(0.6, 1.5),
            )
            ovale(x, y, q, q, "#D29E6A")
            ovale(x - 0.3 * q, y - 0.36 * q, 0.34 * q, 0.3 * q, "#FFF0D2")
        trait(
            trace(
                (20.0, 83.0), (36, 90.0, 60, 89.0), (78, 88.0, 86, 82.0), ferme=False
            ),
            rgba("#FFE2B2", 200),
            0.5,
        )

    def gorille():
        """Masseur : gorille des plaines de l'Ouest."""
        noir, moyen, gris = "#2A2834", "#4A4656", "#8E8A9A"
        with repere(73.0, 47.0):
            remplir(
                trace(
                    (-6.0, 12.0),
                    (-9.4, -2.0, -4.0, -8.0),
                    (4.0, -12.0, 11.0, -5.0),
                    (15.6, 4.0, 13.0, 14.0),
                ),
                degrade(-8, 0, 14, 0, moyen, noir),
            )
            remplir(
                trace(
                    (3.0, -7.0),
                    (11.0, -6.0, 13.0, 4.0),
                    (12.4, 12.0, 10.6, 14.0),
                    (6.0, 4.0, 3.0, -7.0),
                ),
                rgba(gris, 170),
            )
            for k in range(9):
                courbe(
                    -3.0 + 1.3 * k,
                    2.0,
                    -3.6 + 1.4 * k,
                    6.0,
                    -3.0 + 1.4 * k,
                    10.0,
                    rgba("#6E6A7E", 130),
                    0.34,
                )
            # Tête
            remplir(
                trace(
                    (-7.4, -9.0),
                    (-9.0, -19.0, -1.4, -22.4),
                    (6.0, -21.0, 5.6, -11.0),
                    (3.0, -5.0, -2.0, -5.0),
                    (-6.4, -5.0, -7.4, -9.0),
                ),
                radial(-3, -17, 13, "#8E5A46", moyen, noir),
            )
            ovale(4.4, -12.6, 1.3, 1.6, "#4A4656")
            remplir(
                trace(
                    (-7.6, -13.4),
                    (-5.0, -16.4, -1.8, -14.4),
                    (1.4, -16.4, 3.4, -13.0),
                    (3.6, -8.0, 0.8, -6.2),
                    (-2.4, -4.6, -6.0, -6.4),
                    (-8.6, -9.0, -7.6, -13.4),
                ),
                "#5E586A",
            )
            for x in (-4.6, 0.4):
                ovale(x, -12.6, 1.25, 1.3, "#FFFFFF")
                ovale(x - 0.5, -12.3, 0.7, 0.84, "#2E1A1A")
                ovale(x - 0.3, -12.7, 0.22, 0.24, "#FFFFFF")
            courbe(-6.6, -14.4, -4.6, -15.6, -2.8, -14.4, "#1E1C28", 0.8)
            courbe(-1.4, -14.4, 0.6, -15.6, 2.6, -14.2, "#1E1C28", 0.8)
            for x in (-3.0, -1.2):
                ovale(x, -9.8, 0.8, 0.6, "#2A2834")
            courbe(-5.4, -7.8, -2.0, -5.8, 1.4, -8.0, "#1E1C28", 0.5)

    def bras_gorille():
        """Bras puissants, mains à plat sur le dos."""
        noir, moyen = "#2A2834", "#4A4656"
        with repere(73.0, 47.0):
            membre([(8.6, -2.0), (4.6, 7.0), (-3.4, 6.4)], (4.0, 3.2, 2.2), noir)
            membre([(-5.0, -2.6), (-11.0, 0.6), (-13.6, 4.4)], (3.6, 2.8, 2.0), moyen)
            for x, y in ((-3.6, 6.6), (-13.8, 4.8)):
                for k in range(4):
                    ovale(x - 1.6 + 1.0 * k, y + 1.4, 0.75, 1.3, "#5E586A")
            for x, y in (
                (-18.6, 1.0),
                (-19.6, 4.4),
                (1.8, 11.0),
            ):  # vibrations du massage
                courbe(x, y, x - 1.0, y + 1.4, x, y + 2.8, "#FFFFFF", 0.4)

    def petit():
        """Éléphanteau, préposé à la douche."""
        with repere(14.0, 86.6):
            halo(0, 0.4, 11, 1.4, "#1E5E62", 170)
            for u, c in ((-3.4, GRIS[3]), (5.6, GRIS[3])):
                remplir(
                    trace(
                        (u - 1.7, -8.0), (u + 1.7, -8.0), (u + 1.6, 0.2), (u - 1.6, 0.2)
                    ),
                    c,
                )
            courbe(-7.4, -13.0, -10.6, -10.0, -9.4, -5.4, GRIS[2], 0.7)
            for u in (-5.6, 3.4):
                remplir(
                    trace(
                        (u - 1.9, -8.6), (u + 1.9, -8.6), (u + 1.8, 0.6), (u - 1.8, 0.6)
                    ),
                    degrade(u - 2, 0, u + 2, 0, GRIS[1], GRIS[2]),
                )
                for k in (-1, 0, 1):
                    ovale(u + 1.0 * k, 0.2, 0.44, 0.34, "#F2E2DA")
            corps = trace(
                (-7.8, -7.0),
                (-9.0, -16.4, -1.0, -17.4),
                (5.0, -18.0, 9.0, -14.0),
                (9.4, -8.0, 6.4, -5.4),
                (0, -3.6, -7.8, -7.0),
            )
            remplir(corps, radial(-1, -15, 15, GRIS[0], GRIS[1], GRIS[2]))
            # Trompe levée, puis tête
            axe = lisser(
                [
                    (11.0, -15.6),
                    (15.4, -14.6),
                    (17.4, -19.0),
                    (16.6, -24.6),
                    (18.0, -27.6),
                ],
                10,
            )
            trompe = ruban(axe, (3.0, 2.4, 1.9, 1.5, 1.3))
            remplir(trompe, GRIS[1])
            with decoupe(trompe):
                for i in range(6, len(axe), 3):
                    x, y = axe[i]
                    ligne(x - 2, y + 0.4, x + 2, y - 0.4, rgba(GRIS[3], 150), 0.26)
            ovale(9.0, -17.6, 5.4, 5.4, radial(7.4, -20, 8, GRIS[0], GRIS[1], GRIS[2]))
            remplir(
                trace(
                    (8.8, -13.6), (11.6, -11.0, 13.6, -13.4), (12.0, -13.2, 11.6, -14.4)
                ),
                "#C25E72",
            )
            ovale(4.2, -17.0, 4.0, 4.8, GRIS[2])
            ovale(4.4, -16.8, 2.9, 3.6, "#D29E9E")
            ovale(10.8, -18.8, 1.3, 1.45, "#FFFFFF")
            ovale(11.2, -19.0, 0.74, 0.94, "#2E1E2E")
            ovale(11.5, -19.4, 0.24, 0.26, "#FFFFFF")
            for k in range(4):
                courbe(
                    7.0 + 0.9 * k,
                    -22.6,
                    6.8 + 1.0 * k,
                    -24.0,
                    7.4 + 1.1 * k,
                    -24.6,
                    GRIS[3],
                    0.34,
                )

    def douche():
        """Jet du petit, en pluie sur la baigneuse."""
        alea = random.Random(8)
        for k in range(7):
            q = trace(
                (32.0, 58.6),
                (33.0 + 0.8 * k, 42.0 - 2.2 * k, 37.0 + 1.6 * k, 40.0 - 1.7 * k),
                ferme=False,
            )
            trait(q, rgba("#FFFFFF" if k % 2 else "#8EDEF2", 210), 0.5)
        for _ in range(nombre(40)):
            t = alea.uniform(0.2, 1.0)
            x, y = 32.0 + 12 * t + alea.uniform(
                -2, 3
            ), 58.0 - 34 * t + 14 * t * t + alea.uniform(-3, 2)
            ovale(x, y, 0.4, 0.62, alea.choice(("#FFFFFF", "#6ECEEA", "#A6E6F6")))

    def bongo():
        """Antilope rayée, garçon de bain."""
        with repere(87.0, 90.0):
            halo(0, 0.4, 11, 1.4, "#1E5E62", 170)
            for u in (-4.4, 7.0):
                membre(
                    [(u, -11.0), (u + 0.6, -5.6), (u, 0.0)], (1.9, 1.3, 1.0), "#8E3E22"
                )
            corps = trace(
                (-7.4, -12.0),
                (-7.0, -19.0, 0.0, -18.6),
                (8.0, -20.0, 11.0, -15.0),
                (12.6, -9.0, 8.6, -7.4),
                (0, -5.6, -5.4, -7.4),
                (-8.0, -8.6, -7.4, -12.0),
            )
            remplir(corps, degrade(0, -20, 0, -6, "#E2824E", "#C25A2E", "#8E3E22"))
            with decoupe(corps):
                for k in range(8):
                    x = -3.0 + 1.9 * k
                    courbe(x, -21.0, x + 1.2, -13.0, x - 0.2, -7.6, "#FFF6E2", 0.5)
            for u in (-6.0, 5.0):
                membre(
                    [(u, -10.0), (u - 0.4, -5.0), (u, 0.0)], (2.1, 1.4, 1.1), "#C25A2E"
                )
                ovale(u - 0.1, -4.6, 1.3, 0.9, "#FFF6E2")
                remplir(rect(u - 1.1, -0.8, 2.2, 1.2), "#2E2226")
            cou = trace(
                (-7.4, -10.0),
                (-10.6, -17.0, -11.4, -24.0),
                (-5.6, -25.4),
                (-3.0, -20.0, 0.0, -18.0),
                (-2.0, -12.0, -7.4, -10.0),
            )
            remplir(cou, degrade(-11, 0, -1, 0, "#E2824E", "#A24A26"))
            courbe(-10.0, -15.0, -7.0, -13.0, -3.6, -14.4, "#FFF6E2", 0.8)
            for s, d in ((1, 2.4), (-1, 0.0)):  # cornes en lyre
                trait(
                    trace(
                        (-7.4 + d, -28.6),
                        (-11.0 + 3.0 * d, -33.0, -7.0 + 1.4 * d, -36.0),
                        (-4.6 + 1.2 * d, -39.0, -6.4 + 1.4 * d, -42.0),
                        ferme=False,
                    ),
                    "#7E5A4A" if s > 0 else "#A27A62",
                    1.5,
                )
                trait(
                    trace(
                        (-7.8 + d, -28.6),
                        (-11.4 + 3.0 * d, -33.0, -7.4 + 1.4 * d, -36.0),
                        (-5.0 + 1.2 * d, -39.0, -6.8 + 1.4 * d, -42.0),
                        ferme=False,
                    ),
                    "#E2C2A2",
                    0.36,
                )
                ovale(-6.4 + 1.4 * d, -42.2, 0.5, 0.7, "#FFF6E2")
            for s in (-1, 1):
                with repere(-6.0 if s > 0 else -10.6, -27.0, 1.0, -24 * s, s):
                    remplir(
                        trace((0, -1.0), (3.0, -3.4, 6.0, -1.6), (3.6, 1.8, 0, 1.2)),
                        "#A24A26",
                    )
                    remplir(
                        trace(
                            (1.0, -0.6), (3.0, -2.2, 4.8, -1.3), (3.0, 0.8, 1.0, 0.6)
                        ),
                        "#FFE2CE",
                    )
            tete = trace(
                (-12.0, -28.0),
                (-8.4, -31.4, -5.0, -28.0),
                (-4.6, -23.6, -7.0, -19.6),
                (-8.6, -16.4, -11.4, -17.0),
                (-13.8, -19.0, -13.0, -23.0),
            )
            remplir(tete, radial(-10, -27, 11, "#F2A26A", "#D26A36", "#A24A26"))
            remplir(
                trace(
                    (-12.8, -20.6),
                    (-10.0, -21.8, -7.2, -19.6),
                    (-8.6, -16.2, -11.4, -16.8),
                    (-13.2, -18.0, -12.8, -20.6),
                ),
                "#FFF2E2",
            )
            courbe(-11.8, -17.8, -10.0, -16.6, -8.0, -18.0, "#7E3A2E", 0.34)
            ovale(-11.8, -18.8, 0.42, 0.36, "#2E2226")
            ovale(-9.8, -18.6, 0.42, 0.36, "#2E2226")
            for x in (-11.4, -7.4):
                ovale(x, -25.6, 1.1, 1.2, "#FFFFFF")
                ovale(x - 0.36, -25.5, 0.62, 0.8, "#2A161E")
                ovale(x - 0.2, -25.9, 0.2, 0.22, "#FFFFFF")
            # Pile de serviettes
            for k, c in enumerate(("#FF8EAE", "#FFFFFF", "#4EC2B2", "#FFD26E")):
                remplir(
                    trace(
                        (-1.0, -19.4 - 2.2 * k),
                        (-2.4, -21.6 - 2.2 * k, -0.6, -21.6 - 2.2 * k),
                        (8.4, -21.8 - 2.2 * k),
                        (10.0, -20.6 - 2.2 * k, 8.4, -19.6 - 2.2 * k),
                    ),
                    degrade(-2, 0, 10, 0, c, mix(c, "#5E4E6E", 0.2)),
                )
                courbe(
                    -0.6,
                    -20.5 - 2.2 * k,
                    4,
                    -20.3 - 2.2 * k,
                    8.0,
                    -20.7 - 2.2 * k,
                    rgba("#5E4E6E", 90),
                    0.24,
                )

    def papillon(x, y, e, angle, c1, c2):
        """Ailes bordées de sombre, sans ocelles."""
        with repere(x, y, e, angle):
            for s in (-1, 1):
                haut = trace(
                    (0, -0.4),
                    (1.6 * s, -4.6, 5.2 * s, -4.4),
                    (6.4 * s, -1.4, 0.6 * s, 0.6),
                )
                bas = trace(
                    (0, 0.2), (4.6 * s, 0.2, 4.4 * s, 2.8), (2.6 * s, 5.0, 0.4 * s, 1.6)
                )
                for p, c in ((haut, c1), (bas, c2)):
                    remplir(p, c)
                    trait(p, "#2A1E2E", 0.5)
                for k in range(3):
                    ligne(
                        0.8 * s,
                        -0.4,
                        (3.0 + 0.8 * k) * s,
                        -3.6 + 1.1 * k,
                        "#2A1E2E",
                        0.2,
                    )
            ligne(0, -1.6, 0, 1.8, "#2A1E2E", 0.8)
            for s in (-1, 1):
                courbe(0, -1.6, 0.4 * s, -3.2, 1.3 * s, -3.8, "#2A1E2E", 0.2)

    def envol():
        papillon(27.0, 26.0, 1.1, 24, "#FF8E2E", "#FFD23E")
        papillon(38.0, 13.6, 0.9, -20, "#2E9EE2", "#6EDEF2")
        papillon(90.0, 29.0, 1.15, 16, "#2EB28E", "#A6E66E")
        papillon(58.6, 20.6, 0.8, 30, "#E2405E", "#FFA23E")
        papillon(95.6, 43.0, 0.8, -18, "#FFFFFF", "#FFE28E")
        papillon(24.0, 47.0, 0.7, -10, "#FFD23E", "#FF8E2E")
        papillon(66.0, 88.6, 0.7, 14, "#2E9EE2", "#6EDEF2")

    def feuillage():
        """Branche du premier plan et perroquets gris."""
        branche(
            [(104, 10.0), (92, 12.6), (80, 10.4), (72, 12.0)],
            (1.4, 1.0, 0.7, 0.3),
            "#5E3E36",
            "#8E6246",
            "#C29A72",
        )
        for x, y, a, l in (
            (99, 11.0, -100, 8),
            (93, 12.4, 100, 7),
            (82, 11.0, -120, 8),
            (79, 10.4, 100, 7),
            (73, 12.0, 170, 7),
            (98, 12.0, 60, 7),
            (75.6, 11.4, 60, 6),
        ):
            feuille(x, y, a, l, 1.7, "#2E8E5E", "#C2EE9E")
        for x, sens in ((88.6, -1),):
            with repere(x, 11.6, 1.06, 0, sens):
                for k in (-1, 0, 1):
                    plume(-1.6, 0.4, 112 + 8 * k, 5.0, 0.7, "#E2303E")
                remplir(
                    trace(
                        (-2.2, 1.0),
                        (-3.0, -4.6, 0.4, -7.6),
                        (3.2, -5.0, 2.0, 0.0),
                        (0.2, 2.0, -2.2, 1.0),
                    ),
                    degrade(-3, 0, 3, 0, "#8E92A2", "#C2C6D2"),
                )
                ovale(1.0, -7.4, 2.0, 2.0, "#C2C6D2")
                ovale(1.7, -7.5, 1.0, 0.9, "#FFFFFF")
                remplir(
                    trace((2.6, -8.2), (4.6, -7.8, 3.6, -5.4), (3.0, -6.4, 2.4, -6.4)),
                    "#2A2834",
                )
                ovale(1.8, -7.6, 0.4, 0.46, "#1E1A24")

    # 1.4 -- Frise et drapeau --------------------------------------------------

    def frise():
        """Tableau en ailes de papillons."""
        painter.fillRect(QRectF(-1, 92.9, 102, 8), QColor("#FFF2D6"))
        for k in range(9):
            papillon(
                12.6 * k,
                96.8,
                0.62,
                0,
                *(
                    ("#FF8E2E", "#FFD23E"),
                    ("#2E9EE2", "#6EDEF2"),
                    ("#2EB28E", "#A6E66E"),
                )[k % 3]
            )
            u = 12.6 * k + 6.3
            for s in (-1, 1):
                feuille(u, 98.6, -90 + 40 * s, 3.8, 0.7, "#2E8E5E", "#C2EE9E")
            remplir(
                trace((u, 94.4), (u + 0.9, 96.0), (u, 97.6), (u - 0.9, 96.0)), "#E2405E"
            )
        ligne(-1, 92.9, 101, 92.9, "#B2622E", 0.7)

    def drapeau():
        h = 12.4
        l = 1.5 * h
        with cadre_drapeau(l, h):
            for k, c in enumerate(("#003082", "#FFFFFF", "#289728", "#FFCE00")):
                remplir(rect(0, k * h / 4, l, h / 4 + 0.02), c)
            remplir(rect(0.42 * l, 0, 0.16 * l, h), "#D21034")
            remplir(etoile(0.16 * l, 0.125 * h, 1.4), "#FFCE00")

    # 1.5 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        foret()
        chutes()
        clairiere()
        gorille()
        baigneuse()
        bras_gorille()
        douche()
        petit()
        bongo()
        feuillage()
        envol()
        assombrir_bords("#0E3E3E", 50)
        frise()
        drapeau()
    finally:
        painter.restore()
