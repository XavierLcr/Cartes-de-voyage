################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.191 – Russie                                                             #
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


def draw_russia_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    En 1900, l'un des œufs de Fabergé cachait un Transsibérien miniature en or et platine, que l'on
    remontait avec une petite clé d'or. Ici l'œuf est géant, un ours tourne la clé, et le train en
    sort pour de bon, grandissant de wagon en wagon comme les matriochkas assises aux fenêtres. Il
    file sur la glace turquoise du lac Baïkal, sous les yeux de deux nerpas, les phoques du lac. Au
    fond, la cathédrale Saint-Basile et un soleil d'hiver entouré de ses parhélies ; frise en
    khokhloma.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (49.0, 25.0)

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

    def zigzag(x0, y0, x1, y1, n, ecart, alea):
        """Ligne brisée irrégulière d'un point à un autre."""
        d = math.hypot(x1 - x0, y1 - y0) or 1
        nx, ny = -(y1 - y0) / d, (x1 - x0) / d
        pts = [(x0, y0)]
        for i in range(1, n):
            t, k = i / n + alea.uniform(-0.3, 0.3) / n, alea.uniform(-ecart, ecart)
            pts.append((x0 + (x1 - x0) * t + nx * k, y0 + (y1 - y0) * t + ny * k))
        return pts + [(x1, y1)]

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

    # 1.2 -- L'hiver -----------------------------------------------------------

    def ciel():
        """Soleil bas, halo de glace et parhélies."""
        painter.fillRect(
            QRectF(0, 0, 100, 60),
            degrade(0, 0, 0, 56, "#2A66BE", "#6EACE6", "#C6DCF2", "#FFDCD2", "#FFE8BE"),
        )
        x, y = SOLEIL
        halo(x, y, 40, 34, "#FFF2D2", 190)
        rayons(x, y, 24, 120, "#FFFFFF", 48)
        for r, c, a in (
            (17.6, "#FFB27E", 105),
            (18.3, "#FFF2B2", 125),
            (19.0, "#A8DCF6", 90),
        ):
            anneau = QPainterPath()
            anneau.addEllipse(QPointF(x, y), r, r)
            trait(anneau, rgba(c, a), 0.7)
        halo(x, y + 2, 1.5, 20, "#FFFFFF", 170)
        halo(x, y, 32, 0.9, "#FFFFFF", 170)
        for s in (-1, 1):  # parhélies
            halo(x + 18.4 * s, y, 3.4, 5.6, "#FFE2A2", 235)
            halo(x + 17.4 * s, y, 1.6, 4.2, "#FF9A6E", 190)
            halo(x + 18.6 * s, y, 1.1, 2.6, "#FFFFFF", 255)
        halo(x, y, 9.6, 9.6, "#FFFBE2", 250)
        ovale(x, y, 3.4, 3.4, "#FFFFFF")

    def sapin(x, y, h, alea):
        """Épicéa étroit, chargé de neige."""
        ligne(x, y, x, y - 0.3 * h, "#4E3A46", 0.05 * h)
        for k in range(6):
            t = k / 6
            yy, l = y - h * (0.12 + 0.82 * t), 0.2 * h * (1 - t) ** 0.8 + 0.02 * h
            remplir(
                trace(
                    (x - l, yy + 0.03 * h),
                    (x - 0.5 * l, yy + 0.06 * h, x, yy + 0.035 * h),
                    (x + 0.5 * l, yy + 0.06 * h, x + l, yy + 0.03 * h),
                    (x + 0.2 * l, yy - 0.18 * h),
                    (x - 0.2 * l, yy - 0.18 * h),
                ),
                degrade(x - l, 0, x + l, 0, "#1E5E6A", "#3E8A7E", "#1E4E6A"),
            )
            d = alea.uniform(-0.1, 0.1) * l
            remplir(
                trace(
                    (x - 0.9 * l, yy + 0.02 * h),
                    (x - 0.3 * l + d, yy - 0.045 * h, x + 0.1 * l + d, yy + 0.005 * h),
                    (x + 0.6 * l, yy - 0.03 * h, x + 0.9 * l, yy + 0.02 * h),
                    (x + 0.2 * l, yy - 0.13 * h),
                    (x - 0.2 * l, yy - 0.13 * h),
                ),
                "#F6FAFF",
            )

    def taiga():
        alea = random.Random(9288)
        for y, c, d, n in (
            (50.0, "#A8C2E2", 1.2, 30),
            (52.4, "#86AAD2", 1.5, 26),
        ):  # forêt lointaine
            p = [(-1, 60)]
            for k in range(n + 1):
                x = -2 + 104 * k / n
                p += [
                    (x - 1.6, y + alea.uniform(-0.3, 0.6)),
                    (x, y - alea.uniform(2.0, 4.6) * d),
                ]
            remplir(trace(*p, (102, 52), (102, 60)), c)
        remplir(
            trace(
                (-1, 55.0),
                (20, 52.6, 44, 54.0),
                (70, 52.4, 101, 54.4),
                (101, 62),
                (-1, 62),
            ),
            degrade(0, 52, 0, 60, "#FFFFFF", "#E2EEFA", "#B6D2EE"),
        )
        for x, y, h in (
            (86.4, 54.6, 9.0),
            (90.6, 55.4, 12.0),
            (95.4, 55.0, 10.0),
            (99.4, 56.0, 14.0),
            (48.6, 55.0, 8.0),
            (45.4, 55.6, 9.6),
            (3.0, 55.6, 11.0),
            (8.4, 55.0, 8.4),
            (13.4, 55.4, 10.0),
        ):
            sapin(x, y, h, alea)

    def baikal():
        """Glace transparente, fissures et bulles prisonnières."""
        alea = random.Random(1642)
        glace = trace(
            (-1, 58.4), (24, 56.6, 50, 58.0), (76, 56.4, 101, 58.2), (101, 95), (-1, 95)
        )
        remplir(
            glace,
            degrade(
                0, 57, 0, 93, "#D2F2F6", "#8EDCE6", "#3EB6CE", "#1A86AE", "#125E8E"
            ),
        )
        with decoupe(glace):
            for x, y, rx, ry, a in (
                (52, 60, 40, 3.6, 170),
                (20, 72, 24, 4.0, 80),
                (84, 86, 26, 4.4, 70),
                (40, 90, 26, 4.0, 60),
            ):
                halo(x, y, rx, ry, "#FFFFFF", a)
            reflets(49, 58, 80, ("#FFFFFF", "#FFF2CE"), alea, 60, 1.4)
            for _ in range(26):  # grandes fractures en perspective
                t = alea.random() ** 0.7
                x, y = alea.uniform(-4, 104), 59 + 34 * t
                l = 3 + 15 * t
                a = alea.uniform(-0.5, 0.5)
                pts = zigzag(x, y, x + l, y + a * 0.4 * l, 5, 0.5 * t + 0.1, alea)
                trait(
                    trace(*pts, ferme=False),
                    rgba("#FFFFFF", 60 + 130 * t),
                    0.14 + 0.3 * t,
                )
                trait(
                    trace(
                        *[(px + 0.3 * t, py + 0.7 * t) for px, py in pts], ferme=False
                    ),
                    rgba("#D2FAFF", 45 + 50 * t),
                    0.3 + 0.7 * t,
                )
                k = alea.randint(1, 4)
                trait(
                    trace(
                        *zigzag(
                            *pts[k],
                            pts[k][0] + 0.3 * l,
                            pts[k][1] + 0.26 * l * alea.choice((-1, 1)),
                            4,
                            0.3 * t,
                            alea,
                        ),
                        ferme=False,
                    ),
                    rgba("#FFFFFF", 50 + 110 * t),
                    0.12 + 0.2 * t,
                )
            for _ in range(nombre(70)):  # chapelets de bulles
                t = alea.random()
                x, y, r = (
                    alea.uniform(0, 100),
                    66 + 27 * t,
                    (0.2 + 0.55 * t) * alea.uniform(0.6, 1.3),
                )
                ovale(x, y, 1.5 * r, 0.6 * r, rgba("#EAFEFF", 60 + 100 * t))
            for x, y, rx, ry in (
                (88, 62.4, 15, 1.2),
                (8, 61.8, 12, 1.0),
                (96, 92.6, 12, 2.0),
                (2, 93, 12, 2.2),
                (38, 94, 10, 1.4),
            ):  # congères
                ovale(x, y + 0.3 * ry, rx, ry, rgba("#5EA8D2", 90))
                ovale(x, y, rx, ry, degrade(0, y - ry, 0, y + ry, "#FFFFFF", "#DCECFA"))

    # 1.3 -- Saint-Basile ------------------------------------------------------

    def bulbe(x, y, r, c1, c2, motif):
        """Bulbe d'oignon, base du dôme à la hauteur y."""
        forme = trace(
            (x - 0.6 * r, y),
            (x - 0.95 * r, y - 0.2 * r, x - r, y - 0.66 * r),
            (x - 0.98 * r, y - 1.2 * r, x - 0.4 * r, y - 1.52 * r),
            (x - 0.12 * r, y - 1.68 * r, x, y - 2.06 * r),
            (x + 0.12 * r, y - 1.68 * r, x + 0.4 * r, y - 1.52 * r),
            (x + 0.98 * r, y - 1.2 * r, x + r, y - 0.66 * r),
            (x + 0.95 * r, y - 0.2 * r, x + 0.6 * r, y),
        )
        remplir(forme, c1)
        with decoupe(forme):
            if motif == "torsade":
                for k in range(-3, 6):
                    a = x - 1.6 * r + 0.62 * r * k
                    remplir(
                        trace(
                            (a, y),
                            (a + 0.3 * r, y - 0.9 * r, a + 1.2 * r, y - 2.1 * r),
                            (a + 1.42 * r, y - 2.1 * r),
                            (a + 0.62 * r, y - 0.9 * r, a + 0.32 * r, y),
                        ),
                        c2,
                    )
            elif motif == "cotes":
                for k in range(-3, 4):
                    b = k / 3.4
                    remplir(
                        trace(
                            (x + 0.6 * b * r - 0.07 * r, y),
                            (x + 1.24 * b * r - 0.1 * r, y - 0.8 * r, x, y - 2.0 * r),
                            (
                                x + 1.24 * b * r + 0.1 * r,
                                y - 0.8 * r,
                                x + 0.6 * b * r + 0.07 * r,
                                y,
                            ),
                        ),
                        c2,
                    )
            else:  # pointes de diamant
                for j in range(6):
                    yy = y - 0.34 * r * j
                    for k in range(-3, 4):
                        xx = x + 0.42 * r * (k + 0.5 * (j % 2))
                        remplir(
                            trace(
                                (xx - 0.18 * r, yy),
                                (xx, yy - 0.3 * r),
                                (xx + 0.18 * r, yy),
                                (xx, yy + 0.12 * r),
                            ),
                            c2,
                        )
            painter.fillRect(
                QRectF(x - r, y - 2.2 * r, 2 * r, 2.3 * r),
                degrade(
                    x - r,
                    0,
                    x + r,
                    0,
                    rgba("#FFF6D2", 120),
                    rgba("#FFFFFF", 0),
                    rgba("#2A1E5E", 40),
                    rgba("#2A1E5E", 150),
                ),
            )
            remplir(
                trace(
                    (x - 0.86 * r, y - 1.16 * r),
                    (x - 0.5 * r, y - 1.0 * r, x - 0.3 * r, y - 1.3 * r),
                    (x - 0.02 * r, y - 1.1 * r, x + 0.3 * r, y - 1.36 * r),
                    (x + 0.56 * r, y - 1.06 * r, x + 0.9 * r, y - 1.2 * r),
                    (x + 0.4 * r, y - 1.56 * r),
                    (x, y - 2.1 * r),
                    (x - 0.4 * r, y - 1.56 * r),
                ),
                rgba("#FFFFFF", 225),
            )
        ovale(x, y - 2.12 * r, 0.13 * r + 0.1, 0.13 * r + 0.1, "#FFD24E")
        h = 0.62 * r + 0.5
        ligne(x, y - 2.1 * r, x, y - 2.1 * r - h, "#FFC23E", 0.3)
        ligne(
            x - 0.28 * h,
            y - 2.1 * r - 0.66 * h,
            x + 0.28 * h,
            y - 2.1 * r - 0.66 * h,
            "#FFC23E",
            0.26,
        )

    def fut(x, y, l, h, etages):
        """Tour de brique : arcatures blanches, kokochniks, neige."""
        remplir(
            rect(x - l / 2, y - h, l, h),
            degrade(
                x - l / 2, 0, x + l / 2, 0, "#F28E62", "#D2553E", "#A83A3E", "#7E2E4A"
            ),
        )
        for e in range(etages):
            b = y - h * e / etages
            t = h / etages
            for k in range(3):
                xx = x + l * (k - 1) * 0.31
                remplir(
                    trace(
                        (xx - 0.12 * l, b - 0.14 * t),
                        (xx - 0.12 * l, b - 0.6 * t),
                        (xx, b - 0.86 * t, xx + 0.12 * l, b - 0.6 * t),
                        (xx + 0.12 * l, b - 0.14 * t),
                    ),
                    "#FFF4E2",
                )
                remplir(
                    trace(
                        (xx - 0.06 * l, b - 0.16 * t),
                        (xx - 0.06 * l, b - 0.54 * t),
                        (xx, b - 0.7 * t, xx + 0.06 * l, b - 0.54 * t),
                        (xx + 0.06 * l, b - 0.16 * t),
                    ),
                    "#5E2A4A",
                )
            remplir(rect(x - 0.54 * l, b - t - 0.1, 1.08 * l, 0.34), "#FFF4E2")

    def couronne(x, y, l, n=5):
        """Rang de kokochniks en écailles."""
        for k in range(n):
            xx = x - l / 2 + l * (k + 0.5) / n
            d = l / n
            remplir(
                trace(
                    (xx - 0.56 * d, y),
                    (xx - 0.56 * d, y - 0.7 * d, xx, y - 1.12 * d),
                    (xx + 0.56 * d, y - 0.7 * d, xx + 0.56 * d, y),
                ),
                "#FFF4E2",
            )
            remplir(
                trace(
                    (xx - 0.36 * d, y),
                    (xx - 0.36 * d, y - 0.5 * d, xx, y - 0.8 * d),
                    (xx + 0.36 * d, y - 0.5 * d, xx + 0.36 * d, y),
                ),
                "#3E9E7E" if k % 2 else "#D2553E",
            )

    def saint_basile():
        # Tour centrale, en tente
        fut(0, -9.0, 7.0, 18.4, 3)
        couronne(0, -27.4, 7.6, 5)
        couronne(0, -28.6, 6.2, 4)
        tente = trace((-3.0, -29.0), (-0.72, -39.0), (0.72, -39.0), (3.0, -29.0))
        remplir(tente, degrade(-3, 0, 3, 0, "#F29A6A", "#D2553E", "#8E304A"))
        with decoupe(tente):
            for k in range(5):
                y = -30.4 - 2.0 * k
                ligne(-3.2, y, 3.2, y, "#FFF4E2", 0.32)
                for j in range(-2, 3):
                    ovale(
                        j * 1.1, y - 1.0, 0.24, 0.42, "#3E9E7E" if j % 2 else "#FFD24E"
                    )
            for s in (-1, 1):
                ligne(0.32 * s, -39, 1.1 * s, -29, rgba("#FFF4E2", 210), 0.3)
        remplir(rect(-0.86, -40.6, 1.72, 1.8), "#FFF4E2")
        bulbe(0, -40.4, 1.6, "#FFC23E", "#FFE28E", "cotes")
        # Tours arrière
        fut(9.6, -9.0, 5.0, 14.0, 2)
        couronne(9.6, -23.0, 5.6, 4)
        bulbe(9.6, -24.0, 3.3, "#D2343E", "#3EA86E", "diamant")
        fut(-10.6, -9.0, 5.2, 13.4, 2)
        couronne(-10.6, -22.4, 5.8, 4)
        bulbe(-10.6, -23.4, 3.5, "#2E9E6E", "#FFD24E", "torsade")
        fut(-4.4, -9.0, 5.4, 13.0, 2)
        couronne(-4.4, -22.0, 6.0, 4)
        bulbe(-4.4, -23.0, 3.6, "#2E6ED2", "#FFFFFF", "cotes")
        # Tours avant
        for x, h, r, c1, c2, m in (
            (4.2, 6.4, 2.8, "#F2A22E", "#2E8E6E", "torsade"),
            (-8.0, 4.0, 2.3, "#E2464E", "#FFF4E2", "torsade"),
            (13.2, 4.4, 2.2, "#3EB2A2", "#FFD24E", "cotes"),
            (-13.8, 2.4, 1.9, "#8E4EB2", "#FFD24E", "diamant"),
        ):
            fut(x, -9.0, 1.5 * r, h, 1)
            couronne(x, -9.0 - h, 1.66 * r, 3)
            bulbe(x, -9.6 - h, r, c1, c2, m)
        # Galerie et porches
        remplir(
            rect(-16.6, -9.4, 33.2, 9.6),
            degrade(-16, 0, 16, 0, "#E2714E", "#C24A3E", "#8E304A"),
        )
        for k in range(11):
            x = -15.0 + 3.0 * k
            remplir(
                trace(
                    (x - 1.05, 0.2),
                    (x - 1.05, -4.2),
                    (x, -6.4, x + 1.05, -4.2),
                    (x + 1.05, 0.2),
                ),
                "#FFF4E2",
            )
            remplir(
                trace(
                    (x - 0.68, 0.2),
                    (x - 0.68, -3.9),
                    (x, -5.4, x + 0.68, -3.9),
                    (x + 0.68, 0.2),
                ),
                "#6E2E4A",
            )
            ovale(x + 1.5, -7.4, 0.42, 0.42, "#FFD24E")
        remplir(rect(-17.0, -9.7, 34.0, 0.8), "#FFFFFF")
        remplir(rect(-17.0, -6.6, 34.0, 0.34), "#FFF4E2")
        for x in (-12.6, 1.0):  # porches à toit vert
            remplir(rect(x - 2.5, -5.0, 5.0, 5.2), "#FFF4E2")
            remplir(
                trace(
                    (x - 1.5, 0.2),
                    (x - 1.5, -2.8),
                    (x, -4.8, x + 1.5, -2.8),
                    (x + 1.5, 0.2),
                ),
                "#6E2E4A",
            )
            remplir(
                trace((x - 3.1, -5.0), (x, -11.0), (x + 3.1, -5.0)),
                degrade(x - 3, 0, x + 3, 0, "#5EC29A", "#1E6E5E"),
            )
            remplir(
                trace(
                    (x - 1.5, -8.0),
                    (x, -11.0),
                    (x + 1.5, -8.0),
                    (x + 0.5, -8.6),
                    (x - 0.4, -7.7),
                ),
                "#FFFFFF",
            )

    # 1.4 -- L'œuf de Fabergé --------------------------------------------------

    def treillis(zone, pas, c, ep):
        x1, y1, x2, y2 = zone
        h = y2 - y1
        x = x1 - h
        while x < x2 + h:
            ligne(x, y1, x + 0.8 * h, y2, c, ep)
            ligne(x + 0.8 * h, y1, x, y2, c, ep)
            x += pas

    def couvercle():
        """Demi-œuf d'émail vert à treillis d'or ; charnière à l'origine."""
        demi = trace(
            (-12.2, 0),
            (-12.4, -10.4, -6.8, -17.4),
            (-3.2, -21.0, 0, -21.0),
            (3.2, -21.0, 6.8, -17.4),
            (12.4, -10.4, 12.2, 0),
            (0, 4.4, -12.2, 0),
        )
        remplir(demi, radial(-4, -12, 20, "#8EF2C2", "#2EB286", "#0E7A6A", "#0A4E5E"))
        with decoupe(demi):
            treillis((-14, -21, 14, 3), 5.0, rgba("#FFE28E", 235), 0.42)
            for j in range(5):
                for k in range(-3, 4):
                    x, y = 2.5 * (2 * k + j % 2), -1.6 - 3.12 * j * 1.0
                    for a in (-90, 30, 150):
                        plume(x, y, a, 1.15, 0.42, "#FF9A3E" if a == -90 else "#FFC24E")
            painter.fillRect(
                QRectF(-14, -22, 28, 28),
                degrade(
                    -12,
                    -10,
                    12,
                    -4,
                    rgba("#FFFFFF", 90),
                    rgba("#FFFFFF", 0),
                    rgba("#0A2A4E", 0),
                    rgba("#0A2A4E", 130),
                ),
            )
        # Bouquet d'or au sommet
        remplir(
            trace(
                (-3.4, -20.2),
                (0, -22.0, 3.4, -20.2),
                (2.4, -21.8),
                (0, -22.8, -2.4, -21.8),
            ),
            "#FFD24E",
        )
        bulbe(0, -21.8, 2.1, "#FFC23E", "#FFF0A8", "cotes")
        # Intérieur de satin
        ovale(0, 0, 12.4, 3.6, "#E2A22E")
        ovale(0, 0, 11.5, 3.0, degrade(-11, 0, 11, 0, "#FFF6EA", "#F2D2D6", "#C29AB2"))
        for k in range(7):
            courbe(
                -9 + 3 * k,
                -1.8,
                -8.4 + 2.8 * k,
                0,
                -7.5 + 2.5 * k,
                2.0,
                rgba("#B27E9E", 120),
                0.24,
            )

    def coupe():
        """Partie basse : bandeau d'argent gravé de la ligne, émail et griffes."""
        cuve = trace(
            (-12.2, 0),
            (-13.0, 8.0, -10.2, 16.0),
            (-7.0, 24.4, 0, 24.6),
            (7.0, 24.4, 10.2, 16.0),
            (13.0, 8.0, 12.2, 0),
            (0, 4.4, -12.2, 0),
        )
        # Piètement
        for s in (-1, 1):
            for e, c in ((2.5, "#8E5A1E"), (1.7, "#F2B22E"), (0.6, "#FFF0A8")):
                trait(
                    trace((2.0 * s, 23.6), (9.0 * s, 24.4, 9.6 * s, 19.4), ferme=False),
                    c,
                    e,
                )
                trait(
                    trace(
                        (3.0 * s, 23.4),
                        (4.0 * s, 29.4, 9.2 * s, 29.4),
                        (12.0 * s, 29.2, 11.4 * s, 26.8),
                        ferme=False,
                    ),
                    c,
                    e,
                )
        remplir(
            trace((-3.0, 23.4), (3.0, 23.4), (4.6, 30.2), (-4.6, 30.2)),
            degrade(-4, 0, 4, 0, "#FFE28E", "#E2A22E", "#8E5A1E"),
        )
        remplir(
            trace(
                (-13.6, 32.6),
                (-12.0, 29.8),
                (12.0, 29.8),
                (13.6, 32.6),
                (0, 34.4, -13.6, 32.6),
            ),
            degrade(-13, 0, 13, 0, "#FFFFFF", "#EAE2EE", "#A89EC2"),
        )
        remplir(
            cuve, degrade(-12, 0, 12, 0, "#4ED2A2", "#1E9A7E", "#0E6A6A", "#0A425A")
        )
        with decoupe(cuve):
            treillis((-14, 14.4, 14, 25), 4.6, rgba("#FFE28E", 220), 0.4)
            for k in range(-3, 4):
                for a in (-90, 30, 150):
                    plume(
                        4.6 * k + 1.6,
                        19.6,
                        a,
                        1.2,
                        0.44,
                        "#FF9A3E" if a == -90 else "#FFC24E",
                    )
            # Bandeau d'argent
            bande = trace(
                (-14, 2.0), (0, 6.6, 14, 2.0), (14, 12.2), (0, 16.8, -14, 12.2)
            )
            remplir(
                bande,
                degrade(-12, 0, 12, 0, "#FFFFFF", "#E2E8F2", "#B2BED2", "#6E7E9E"),
            )
            relief = random.Random(5)
            for k in range(16):  # montagnes et forêts gravées
                x = -11.6 + 1.5 * k
                y = (
                    11.0
                    + 3.6 * (1 - (x / 12.6) ** 2) ** 0.5 * 0.62
                    + relief.uniform(-0.5, 0.5)
                )
                trait(
                    trace((x - 0.8, y), (x, y - 1.5), (x + 0.8, y), ferme=False),
                    rgba("#7E8EAE", 200),
                    0.22,
                )
            route = lisser(
                [
                    (-11.4, 5.6),
                    (-8.0, 8.6),
                    (-4.0, 8.4),
                    (0.4, 10.6),
                    (4.4, 9.2),
                    (7.8, 9.0),
                    (11.6, 5.8),
                ],
                6,
            )
            trait(trace(*route, ferme=False), "#D28E1E", 0.62)
            for i, c in (
                (3, "#E2283E"),
                (10, "#2E6ED2"),
                (17, "#2EB26E"),
                (24, "#E2283E"),
                (31, "#8E4EC2"),
            ):
                ovale(*route[i], 0.86, 0.86, "#FFE28E")
                ovale(*route[i], 0.56, 0.56, c)
            painter.fillRect(
                QRectF(-14, 0, 28, 26),
                degrade(
                    -12,
                    0,
                    12,
                    0,
                    rgba("#FFFFFF", 70),
                    rgba("#FFFFFF", 0),
                    rgba("#0A2A4E", 0),
                    rgba("#0A2A4E", 120),
                ),
            )
        for l, y in ((12.62, 2.0), (11.72, 12.2)):
            trait(trace((-l, y), (0, y + 4.6, l, y), ferme=False), "#8E5A1E", 1.2)
            trait(trace((-l, y), (0, y + 4.6, l, y), ferme=False), "#FFD24E", 0.8)
        # Rebord serti
        ovale(0, 0, 12.8, 3.9, "#8E5A1E")
        ovale(
            0, -0.3, 12.7, 3.8, degrade(-12, 0, 12, 0, "#FFF0A8", "#F2B22E", "#B2741E")
        )
        ovale(
            0, -0.4, 11.0, 2.9, degrade(-11, 0, 11, 0, "#FFF6EA", "#F2D2D6", "#B28EAE")
        )
        for k in range(9):
            a = math.radians(20 + 17.5 * k)
            ovale(
                11.9 * math.cos(a),
                -0.3 + 3.35 * math.sin(a),
                0.52,
                0.42,
                ("#E2283E", "#2E6ED2")[k % 2],
            )

    def cle():
        """Clé d'or à trèfle ; tige vers la droite."""
        ligne(0, 0, 7.8, 0, "#8E5A1E", 2.0)
        ligne(0, -0.2, 7.8, -0.2, "#FFD24E", 1.3)
        ovale(1.0, 0, 1.0, 1.7, "#E2A22E")
        for rx, ry, c in (
            (1.5, 3.2, "#8E5A1E"),
            (1.15, 2.8, "#FFD24E"),
            (0.6, 1.5, "#5E3A1E"),
        ):  # entrée de serrure
            ovale(8.4, 0, rx, ry, c)
        anneau = QPainterPath()
        for a in (180, 90, -90):
            t = math.radians(a)
            anneau.addEllipse(
                QPointF(-3.6 + 2.9 * math.cos(t), 2.9 * math.sin(t)), 2.3, 2.3
            )
        for c, e in (("#8E5A1E", 2.3), ("#FFD24E", 1.5), ("#FFF6C2", 0.4)):
            trait(anneau, c, e)
        ovale(-3.6, 0, 1.4, 1.4, "#E2283E")
        ovale(-3.9, -0.4, 0.4, 0.4, "#FFB2B2")

    # 1.5 -- Le train ----------------------------------------------------------

    def matriochka(x, y, e, chale, robe):
        """Poupée en buste, à la fenêtre ou en pied."""
        with repere(x, y, e):
            remplir(
                trace(
                    (0, -7.6),
                    (3.0, -7.6, 3.0, -4.6),
                    (3.0, -3.4, 3.4, -2.4),
                    (4.2, 0, 3.0, 2.4),
                    (-3.0, 2.4),
                    (-4.2, 0, -3.4, -2.4),
                    (-3.0, -3.4, -3.0, -4.6),
                    (-3.0, -7.6, 0, -7.6),
                ),
                degrade(
                    -3.6,
                    0,
                    3.6,
                    0,
                    mix(chale, "#FFFFFF", 0.3),
                    chale,
                    mix(chale, "#2A1E4E", 0.3),
                ),
            )
            remplir(
                trace(
                    (-2.6, -2.0),
                    (0, -0.6, 2.6, -2.0),
                    (3.4, 0.4, 2.6, 2.4),
                    (-2.6, 2.4),
                    (-3.4, 0.4, -2.6, -2.0),
                ),
                robe,
            )
            ovale(0, -4.8, 2.05, 2.1, "#FFE2C6")
            remplir(
                trace((-2.05, -4.8), (-2.0, -7.0, 0, -6.9), (-0.6, -5.6, -2.05, -4.8)),
                "#8E4A2E",
            )
            remplir(
                trace((2.05, -4.8), (2.0, -7.0, 0, -6.9), (0.6, -5.6, 2.05, -4.8)),
                "#8E4A2E",
            )
            for s in (-1, 1):
                ovale(0.8 * s, -4.7, 0.3, 0.38, "#2A1E3E")
                ovale(1.25 * s, -3.9, 0.46, 0.34, "#FF9A9A")
            courbe(-0.55, -3.7, 0, -3.1, 0.55, -3.7, "#C2283E", 0.3)
            corolle(0, 0.6, 1.4, 5, 0, "#FFD24E", "#FF6E4E", 0.6)

    COULEURS = (
        ("#E2343E", "#FFF2D2"),
        ("#F2A22E", "#2E8E6E"),
        ("#2E9E8E", "#FFE2A2"),
        ("#8E4EC2", "#FFD2E2"),
        ("#2E6ED2", "#FFF2D2"),
    )

    def roue(x, y, r, c):
        ovale(x, y, r, r, "#2A1E32")
        ovale(x, y, 0.84 * r, 0.84 * r, c)
        for k in range(4):
            a = math.radians(45 * k + 12)
            ligne(
                x - 0.7 * r * math.cos(a),
                y - 0.7 * r * math.sin(a),
                x + 0.7 * r * math.cos(a),
                y + 0.7 * r * math.sin(a),
                "#5E1E32",
                0.16 * r,
            )
        ovale(x, y, 0.28 * r, 0.28 * r, "#FFD24E")

    def wagon(c, decale):
        """Voiture d'or et d'émail, trois voyageuses."""
        ligne(-8.6, -2.6, 8.6, -2.6, "#3E2A3E", 0.9)
        remplir(
            rect(-7.6, -11.4, 15.2, 9.0),
            degrade(
                0, -11.4, 0, -2.4, mix(c, "#FFFFFF", 0.3), c, mix(c, "#1E1A4E", 0.35)
            ),
        )
        remplir(rect(-7.8, -4.6, 15.6, 0.7), "#FFD24E")
        remplir(rect(-7.8, -2.9, 15.6, 0.8), "#FFD24E")
        for k in range(3):
            x = -4.8 + 4.8 * k
            fen = QPainterPath()
            fen.addRoundedRect(QRectF(x - 1.95, -10.6, 3.9, 5.3), 1.0, 1.0)
            remplir(fen, "#FFF2C2")
            with decoupe(fen):
                matriochka(
                    x,
                    -5.8,
                    0.6 - 0.05 * k if decale % 2 else 0.5 + 0.05 * k,
                    *COULEURS[(k + decale) % 5],
                )
            trait(fen, "#FFD24E", 0.55)
        remplir(
            trace(
                (-8.4, -11.2),
                (-7.8, -13.4, -5.4, -13.4),
                (5.4, -13.4),
                (7.8, -13.4, 8.4, -11.2),
            ),
            "#4E4A6E",
        )
        remplir(
            trace(
                (-8.2, -12.0),
                (-7.6, -14.4, -5.4, -14.3),
                (5.4, -14.3),
                (7.6, -14.4, 8.2, -12.0),
                (5.0, -12.6),
                (2.0, -11.9),
                (-1.6, -12.7),
                (-5.0, -11.9),
            ),
            "#FFFFFF",
        )
        for x in (-5.0, -2.2, 2.2, 5.0):
            roue(x, -1.5, 1.5, "#D2343E")

    def locomotive():
        """Machine à vapeur noir, rouge et or, phare en rubis."""
        noir, or_ = "#2A2A3E", "#FFD24E"
        remplir(
            rect(-11.4, -5.6, 21.6, 1.5), degrade(0, -5.6, 0, -4, "#F2464E", "#A81E36")
        )
        # Foyer et chaudière
        remplir(
            trace(
                (-3.4, -11.6),
                (8.6, -11.6),
                (10.0, -11.4, 10.0, -8.6),
                (10.0, -5.6, 8.6, -5.4),
                (-3.4, -5.4),
            ),
            degrade(0, -11.6, 0, -5.4, "#8E92AE", "#4A4C66", noir, "#16162A"),
        )
        for x in (-1.0, 2.4, 5.8):
            remplir(
                rect(x, -11.7, 0.7, 6.4),
                degrade(0, -11.7, 0, -5.4, "#FFF6C2", or_, "#A8662E"),
            )
        ovale(9.6, -8.5, 1.0, 2.9, "#3E3E56")
        ovale(9.9, -8.5, 0.7, 2.1, or_)
        for x, h in ((0.8, 2.2), (4.2, 1.8)):  # dômes
            remplir(
                trace(
                    (x - 1.3, -11.5),
                    (x - 1.3, -11.5 - 1.6 * h, x, -11.5 - 1.5 * h),
                    (x + 1.3, -11.5 - 1.6 * h, x + 1.3, -11.5),
                ),
                degrade(x - 1.3, 0, x + 1.3, 0, "#FFF6C2", or_, "#A8662E"),
            )
        # Cheminée évasée
        remplir(
            trace(
                (6.7, -11.4),
                (6.9, -14.6),
                (5.5, -17.6),
                (10.1, -17.6),
                (8.7, -14.6),
                (8.9, -11.4),
            ),
            degrade(5.6, 0, 10, 0, "#6E7292", noir, "#16162A"),
        )
        remplir(rect(5.3, -18.4, 5.0, 1.1), or_)
        # Cabine
        remplir(
            trace((-11.4, -5.4), (-11.4, -14.8), (-3.0, -14.8), (-3.0, -5.4)),
            degrade(-11, 0, -3, 0, "#2EA886", "#0E6A62"),
        )
        trait(
            trace(
                (-11.0, -5.8),
                (-11.0, -14.4),
                (-3.4, -14.4),
                (-3.4, -5.8),
                (-11.0, -5.8),
            ),
            or_,
            0.4,
        )
        fen = QPainterPath()
        fen.addRoundedRect(QRectF(-9.6, -13.6, 5.0, 5.4), 1.0, 1.0)
        remplir(fen, "#FFF2C2")
        with decoupe(fen):
            matriochka(-7.0, -8.0, 0.74, *COULEURS[0])
        trait(fen, or_, 0.6)
        remplir(trace((-12.6, -14.6), (-7.2, -17.6, -1.8, -14.6)), "#4E4A6E")
        remplir(
            trace(
                (-12.4, -15.0),
                (-7.2, -18.6, -2.0, -15.0),
                (-4.4, -15.4),
                (-7.0, -14.9),
                (-9.6, -15.6),
            ),
            "#FFFFFF",
        )
        # Roues, bielle, chasse-neige
        for x in (-8.4, -3.0, 2.4):
            roue(x, -2.6, 2.6, "#E2343E")
        roue(7.4, -1.6, 1.6, "#E2343E")
        ligne(-8.4, -1.9, 2.4, -1.9, "#5E2A32", 1.2)
        ligne(-8.4, -2.0, 6.0, -2.0, "#FFE28E", 0.8)
        remplir(rect(5.4, -4.4, 3.6, 2.0), "#FFD24E")
        remplir(
            trace((9.4, -4.4), (10.8, -4.4), (14.0, -0.2), (9.4, -0.2)),
            degrade(9, 0, 14, 0, "#F2464E", "#A81E36"),
        )
        for k in range(3):
            ligne(10.0 + 0.6 * k, -4.2, 10.4 + 1.3 * k, -0.4, or_, 0.36)
        # Phare
        halo(12.4, -12.4, 6.0, 4.6, "#FF7E6E", 150)
        ligne(10.0, -11.0, 10.4, -12.6, or_, 0.6)
        ovale(10.8, -12.8, 1.5, 1.5, or_)
        ovale(11.2, -12.8, 1.0, 1.1, "#F2283E")
        ovale(11.4, -13.2, 0.3, 0.3, "#FFFFFF")

    VOIE = lisser(
        [
            (39.4, 49.4),
            (47.0, 50.8),
            (53.4, 56.8),
            (61.6, 65.6),
            (71.0, 72.4),
            (81.0, 75.4),
            (92.0, 76.4),
            (104.0, 76.6),
        ],
        12,
    )

    def sur_la_voie(distance):
        """Point et pente à une distance donnée du départ."""
        d = 0
        for (xa, ya), (xb, yb) in zip(VOIE, VOIE[1:]):
            l = math.hypot(xb - xa, yb - ya)
            if d + l >= distance and l:
                t = (distance - d) / l
                return (
                    xa + (xb - xa) * t,
                    ya + (yb - ya) * t,
                    math.degrees(math.atan2(yb - ya, xb - xa)),
                )
            d += l
        return *VOIE[-1], 0.0

    def voie():
        """Rampe de filigrane d'or, puis traverses posées sur la glace."""
        for k in range(6):  # chevalets
            x, y, a = sur_la_voie(9.4 + 4.3 * k)
            bas = 75.6 + 0.9 * k
            if bas - y < 1.5:
                continue
            for e, c in ((0.95, "#8E5A1E"), (0.55, "#FFD24E")):
                for s in (-1, 1):
                    ligne(x, y, x + s * 0.085 * (bas - y), bas, c, e)
                for j in range(1, int((bas - y) / 4.4) + 1):
                    yy = y + 4.4 * j
                    ligne(
                        x - 0.085 * (yy - y), yy, x + 0.085 * (yy - y), yy, c, 0.8 * e
                    )
            ovale(x, bas, 2.4, 0.5, rgba("#0E4E7E", 90))
        d = 4.0
        while d < 78:
            x, y, a = sur_la_voie(d)
            e = 0.35 + 0.65 * min(1, d / 58)
            with repere(x, y, e, a):
                remplir(
                    rect(-0.9, 0.2, 1.8, 2.3),
                    degrade(0, 0, 0, 2.4, "#B27E56", "#5E3A46"),
                )
            d += 3.4 * e
        for dy, c, ep in (
            (1.5, rgba("#0E4E7E", 90), 1.4),
            (0.3, "#5E4A5E", 1.0),
            (0.1, "#E2E8F2", 0.5),
        ):
            trait(trace(*[(x, y + dy) for x, y in VOIE[8:]], ferme=False), c, ep)

    def train():
        """Du plus petit wagon, encore dans l'œuf, à la locomotive."""
        for d, e, c, k in (
            (5.6, 0.32, "#F2A22E", 0),
            (12.8, 0.45, "#2E9E8E", 1),
            (22.6, 0.62, "#8E4EC2", 2),
            (35.8, 0.82, "#2E6ED2", 3),
        ):
            x, y, a = sur_la_voie(d)
            with repere(x, y, e, a):
                wagon(c, k)
        x, y, a = sur_la_voie(54.6)
        with repere(x, y, 1.08, a):
            locomotive()

    def vapeur():
        """Panache qui s'enroule vers l'arrière."""
        liste = [
            (93.6, 55.4, 1.4),
            (93.0, 52.2, 2.0),
            (94.0, 48.6, 2.7),
            (91.4, 45.0, 3.2),
            (95.2, 41.4, 3.8),
            (90.6, 37.6, 4.0),
            (96.0, 34.4, 4.7),
            (90.4, 29.4, 4.9),
            (97.0, 26.6, 5.2),
            (91.8, 22.0, 5.0),
            (86.8, 25.4, 3.2),
            (98.0, 19.0, 4.4),
            (93.6, 15.0, 3.8),
            (88.4, 17.8, 3.2),
        ]
        bouffees(liste, "#FFFFFF", "#FFF4EA", "#CADCF2")
        for x, y, e in ((84.0, 20.4, 1.5), (89.4, 11.6, 1.5), (97.0, 11.0, 1.8)):
            bouffees(
                [
                    (x, y, e),
                    (x + 1.2 * e, y + 0.3 * e, 0.8 * e),
                    (x - 1.1 * e, y + 0.3 * e, 0.7 * e),
                ],
                "#FFFFFF",
                "#FFF4EA",
                "#CADCF2",
            )

    # 1.6 -- L'ours et les nerpas ----------------------------------------------

    def membre(points, largeurs, couleur):
        """Bras ou jambe, articulation arrondie."""
        p = ruban(lisser(points, 8), largeurs)
        p.addEllipse(QPointF(*points[0]), largeurs[0], largeurs[0])
        p.addEllipse(QPointF(*points[-1]), largeurs[-1], largeurs[-1])
        p.setFillRule(Qt.FillRule.WindingFill)
        remplir(p, couleur)

    def griffes(x, y, a):
        with repere(x, y, 1, a):
            for k in range(4):
                plume(1.4, -1.4 + 0.92 * k, 6 * (k - 1.5), 1.7, 0.3, "#FFF2DC")

    def ours():
        """Chef de gare en chapka, arc-bouté sur la clé. Pieds à la hauteur 0."""
        clair, ton, ombre = "#D2925A", "#A8623A", "#6E3A32"
        membre(
            [(5.0, -22.6), (8.6, -23.0), (10.4, -26.6)],
            (2.9, 2.5, 2.3),
            degrade(5, 0, 12, 0, ombre, "#8E4E36"),
        )
        membre(
            [(-4.0, -9.0), (-5.0, -4.6), (-4.0, -1.8)],
            (4.2, 3.4, 2.4),
            degrade(-8, 0, 0, 0, ombre, "#8E4E36"),
        )
        ovale(-2.6, -1.2, 3.8, 1.5, ombre)
        corps = trace(
            (-3.6, -28.0),
            (2.0, -30.0, 5.6, -26.0),
            (8.8, -20.0, 7.6, -11.0),
            (6.6, -4.0, 0.6, -3.6),
            (-6.6, -3.6, -8.4, -10.0),
            (-9.8, -20.6, -3.6, -28.0),
        )
        remplir(corps, degrade(-9, -14, 8, -18, ombre, ton, clair))
        remplir(
            trace(
                (3.4, -22.0),
                (7.6, -18.0, 6.4, -10.0),
                (5.0, -5.6, 1.6, -6.0),
                (0.0, -13.0, 3.4, -22.0),
            ),
            rgba("#F2C28E", 170),
        )
        membre(
            [(1.4, -8.4), (3.0, -4.4), (2.6, -1.8)],
            (4.2, 3.5, 2.6),
            degrade(-3, 0, 7, 0, ton, clair),
        )
        ovale(4.2, -1.3, 4.0, 1.6, ton)
        for k in range(4):
            ovale(6.4 + 0.7 * k, -1.0 + 0.14 * k, 0.5, 0.42, "#FFF2DC")
        # Écharpe
        remplir(
            trace(
                (-5.4, -27.4),
                (0.6, -23.0, 6.8, -27.0),
                (6.4, -24.0),
                (0.6, -20.6, -5.8, -24.4),
            ),
            degrade(-5, 0, 6, 0, "#A81E36", "#F2464E"),
        )
        remplir(
            trace(
                (-5.4, -25.4),
                (-8.6, -22.0, -8.8, -16.6),
                (-5.8, -16.0),
                (-5.6, -20.6, -3.0, -23.4),
            ),
            degrade(-9, 0, -3, 0, "#A81E36", "#E2343E"),
        )
        for y in (-18.4, -20.2):
            ligne(-8.6, y, -5.9, y + 0.4, "#FFE28E", 0.7)
        # Tête
        with repere(1.4, -32.4, 1, -4):
            ovale(-3.2, -5.2, 2.4, 2.4, ombre)
            remplir(
                trace(
                    (-6.2, 0),
                    (-6.4, -6.2, 0, -6.6),
                    (6.0, -6.4, 6.2, -1.6),
                    (9.8, -1.0, 9.6, 1.8),
                    (9.2, 4.6, 4.8, 4.8),
                    (0, 6.6, -4.0, 4.6),
                    (-6.2, 3.4, -6.2, 0),
                ),
                degrade(-6, -4, 7, 4, ton, clair, ton),
            )
            ovale(6.4, 1.8, 3.5, 2.7, "#F6D2A2")
            ovale(8.6, -0.2, 1.5, 1.1, "#2A1A2E")
            ovale(8.2, -0.6, 0.45, 0.3, "#FFFFFF")
            remplir(
                trace(
                    (4.4, 3.0),
                    (6.6, 4.6, 8.8, 2.6),
                    (8.0, 5.6, 6.2, 5.4),
                    (4.8, 5.0, 4.4, 3.0),
                ),
                "#8E2E46",
            )
            ovale(6.4, 4.8, 1.0, 0.5, "#FF8E9E")
            for x, r in ((1.2, 1.25), (4.7, 1.1)):
                ovale(x, -1.7, r, 1.14 * r, "#FFFFFF")
                ovale(x + 0.4, -1.6, 0.62 * r, 0.7 * r, "#2A1A2E")
                ovale(x + 0.6, -2.0, 0.22 * r, 0.24 * r, "#FFFFFF")
                courbe(x - 1.0, -3.7, x + 0.1, -4.5, x + 1.1, -3.7, ombre, 0.55)
            ovale(0.2, 1.6, 1.3, 0.85, rgba("#F27E6E", 120))
            # Chapka
            remplir(
                trace(
                    (-6.4, -4.2),
                    (-6.4, -11.0, 0.4, -11.0),
                    (6.6, -11.0, 6.4, -4.6),
                    (0, -6.6, -6.4, -4.2),
                ),
                degrade(-6, 0, 6, 0, "#1E4E9E", "#4E8EE2"),
            )
            remplir(
                trace(
                    (-7.0, -3.4),
                    (-7.4, -7.4, -4.6, -7.4),
                    (0, -8.6, 5.0, -7.6),
                    (7.4, -7.2, 7.0, -4.4),
                    (0, -5.6, -7.0, -3.4),
                ),
                degrade(0, -8, 0, -3.6, "#FFFFFF", "#DCE2F0", "#A8AECA"),
            )
            remplir(
                trace(
                    (-7.0, -4.6),
                    (-9.0, -1.0, -7.4, 2.4),
                    (-5.4, 3.2, -4.4, 1.6),
                    (-4.6, -2.0, -4.4, -4.6),
                ),
                degrade(-8, 0, -4, 0, "#C2C8DE", "#FFFFFF"),
            )
            ovale(0.8, -7.9, 1.2, 1.2, "#FFD24E")
            corolle(0.8, -7.9, 1.0, 6, 0, "#2E6ED2", "#9EC6F6", 0.4)

    def bras_ours():
        """Le bras avant, par-dessus la clé."""
        membre(
            [(-0.6, -22.0), (4.4, -17.4), (10.6, -19.2)],
            (3.7, 3.2, 2.5),
            degrade(-3, -20, 11, -18, "#A8623A", "#D2925A", "#C27E4A"),
        )
        ovale(11.6, -19.6, 2.6, 2.4, "#B26E42")
        griffes(11.8, -19.8, -8)

    def nerpa(blanchon=False):
        """Buste de phoque sorti de son trou, tourné vers le train."""
        c = (
            ("#FFFFFF", "#EAEAF6", "#B2BCDA")
            if blanchon
            else ("#D2DAE6", "#8E9AB6", "#4E5A7E")
        )
        corps = trace(
            (-5.6, 1.0),
            (-6.4, -5.0, -3.8, -8.4),
            (-3.8, -13.0, 0.4, -13.2),
            (4.6, -13.0, 4.6, -8.6),
            (7.0, -5.0, 6.4, 1.0),
            (0, 2.6, -5.6, 1.0),
        )
        remplir(corps, radial(2.0, -9.0, 12, *c))
        ovale(1.6, -2.6, 3.2, 3.4, rgba("#FFFFFF", 80))
        for s in (-1, 1):
            ovale(1.0 + 1.75 * s, -9.4, 1.15, 1.3, "#141022")
            ovale(1.4 + 1.75 * s, -9.9, 0.4, 0.44, "#FFFFFF")
            ovale(0.8 + 1.75 * s, -8.9, 0.2, 0.2, rgba("#FFFFFF", 170))
            ovale(1.1 + 1.05 * s, -7.0, 1.3, 0.95, mix(c[0], "#FFFFFF", 0.5))
            for k in range(3):
                courbe(
                    1.4 + 1.8 * s,
                    -7.0 + 0.4 * k,
                    1.4 + 3.8 * s,
                    -7.2 + 0.7 * k,
                    1.4 + 5.4 * s,
                    -6.6 + 0.9 * k,
                    rgba("#FFFFFF" if not blanchon else "#7E8AAE", 210),
                    0.18,
                )
        remplir(trace((0.4, -8.0), (1.1, -8.3, 1.8, -8.0), (1.1, -7.0)), "#141022")
        courbe(0.5, -6.3, 1.1, -5.8, 1.8, -6.3, "#2A2440", 0.3)

    def nageoires(blanchon=False):
        """Posées sur le bord de la glace."""
        c = ("#FFFFFF", "#C2CAE2") if blanchon else ("#A8B4CA", "#5E6A8E")
        for s in (-1, 1):
            with repere(5.0 * s, -0.6, 1, 0, s):
                remplir(
                    trace(
                        (-1.4, -2.6),
                        (2.0, -3.4, 4.2, 0.4),
                        (4.6, 2.2, 2.8, 2.4),
                        (-0.4, 2.2, -1.4, -2.6),
                    ),
                    degrade(0, -3, 0, 2.4, *c),
                )
                for k in range(3):
                    ligne(
                        1.9 + 0.8 * k,
                        0.9,
                        2.1 + 0.9 * k,
                        2.2,
                        rgba("#2A3454", 170),
                        0.24,
                    )

    def trou(x, y, l):
        ovale(x, y + 0.4, l + 1.3, 0.3 * l + 0.6, "#FFFFFF")
        ovale(x, y, l, 0.26 * l, "#0A3A66")

    def flocons():
        alea = random.Random(33)
        for _ in range(nombre(85)):
            x, y, r = (
                alea.uniform(0, 100),
                alea.uniform(0, 92),
                alea.uniform(0.16, 0.46),
            )
            ovale(x, y, r, r, rgba("#FFFFFF", alea.uniform(150, 245)))

    # 1.7 -- Frise et drapeau --------------------------------------------------

    def frise():
        """Khokhloma : baies rouges et feuilles d'or sur fond noir."""
        remplir(rect(-1, 92.9, 102, 8), "#1E1420")
        pas = 100 / 6
        for k in range(-1, 7):
            x = pas * k
            s = 1 if k % 2 else -1
            onde = lisser(
                [
                    (x, 96.6),
                    (x + 0.25 * pas, 96.6 + 1.9 * s),
                    (x + 0.75 * pas, 96.6 - 1.9 * s),
                    (x + pas, 96.6),
                ],
                6,
            )
            trait(trace(*onde, ferme=False), "#F2B22E", 0.5)
            for i, d in ((2, -1), (6, 1), (10, -1), (14, 1)):
                px, py = onde[i]
                for a in (-34, 0, 34):
                    plume(
                        px,
                        py,
                        90 * d + a - 14,
                        2.3,
                        0.52,
                        "#FFD24E" if a else "#E27E1E",
                    )
            for px, py, r in (
                (x + 0.5 * pas, 96.6, 1.35),
                (x + 0.5 * pas - 2.2, 96.6 - 1.1 * s, 0.85),
                (x + 0.5 * pas + 2.2, 96.6 + 1.1 * s, 0.85),
            ):
                ovale(px, py, r, r, "#E2283A")
                ovale(px - 0.3 * r, py - 0.34 * r, 0.28 * r, 0.28 * r, "#FFC2A2")
            corolle(x, 96.6, 1.9, 6, 0, "#E2283A", "#FF9A3E", 0.62)
            ovale(x, 96.6, 0.55, 0.55, "#FFD24E")
        for y in (93.5, 99.6):
            ligne(-1, y, 101, y, "#F2B22E", 0.42)
        ligne(-1, 92.9, 101, 92.9, "#E2283A", 0.7)

    def drapeau():
        """Blanc, bleu, rouge."""
        l, h = 18.9, 12.6
        with cadre_drapeau(l, h):
            for k, c in enumerate(("#FFFFFF", "#0039A6", "#D52B1E")):
                painter.fillRect(QRectF(0, k * h / 3, l, h / 3 + 0.05), QColor(c))

    # 1.8 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        taiga()
        with repere(68.0, 55.4, 1.0):
            saint_basile()
        for x, y, l in (
            (53.0, 55.6, 5.0),
            (61.6, 55.8, 6.0),
            (72.6, 55.7, 5.4),
            (82.6, 55.6, 5.4),
        ):
            ovale(x, y, l, 1.0, "#FFFFFF")
        baikal()
        vapeur()
        with repere(28.6, 47.4, 0.92, -46):
            couvercle()
        halo(36, 83.4, 17, 3.2, "#0A3E6E", 150)
        with repere(35.4, 50.6):
            coupe()
        voie()
        train()
        halo(9.0, 91.6, 12, 2.4, "#0A3E6E", 140)
        with repere(8.8, 91.8, 0.96):
            ours()
        with repere(20.4, 71.7, 0.95):
            cle()
        with repere(8.8, 91.8, 0.96):
            bras_ours()
        trou(60.0, 89.8, 7.6)
        with repere(59.4, 89.4, 0.92):
            nerpa()
            nageoires()
        trou(74.4, 90.8, 5.4)
        with repere(74.0, 90.4, 0.66):
            nerpa(True)
            nageoires(True)
        flocons()
        assombrir_bords("#1E3E7E", 50)
        frise()
        drapeau()
    finally:
        painter.restore()
