################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.140 – Mali                                                               #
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


def draw_mali_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    Jour de crépissage à Djenné : chaque année avant les pluies, toute la ville refait la
    peau de sa Grande Mosquée, plus grand édifice en terre crue du monde. Les hommes
    grimpent aux « toron », ces poutres de rônier qui servent d'échafaudage permanent, les
    femmes apportent l'eau du Bani ; des œufs d'autruche coiffent les minarets. Au premier
    plan bondit un danseur dogon au masque kanaga, venu de la falaise de Bandiagara que
    l'on devine à gauche avec ses greniers. La frise est un bogolan, tissu teint à la boue.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (38, 21)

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

    def passant(x, y, e, haut, bas, peau="#8A5A3E", coiffe=None, robe=False):
        """Petit personnage debout, vu de loin."""
        ovale(x + 0.5 * e, y, 1.0 * e, 0.22 * e, rgba("#1A1230", 90))
        if robe:
            remplir(
                trace(
                    (x - 0.5 * e, y - 2.3 * e),
                    (x + 0.5 * e, y - 2.3 * e),
                    (x + 0.85 * e, y),
                    (x - 0.85 * e, y),
                ),
                bas,
            )
        else:
            for s in (-1, 1):
                ligne(
                    x + s * 0.2 * e,
                    y - 1.6 * e,
                    x + s * 0.34 * e,
                    y - 0.15 * e,
                    bas,
                    0.42 * e,
                )
        remplir(
            trace(
                (x - 0.62 * e, y - 3.0 * e),
                (x, y - 3.5 * e, x + 0.62 * e, y - 3.0 * e),
                (x + 0.5 * e, y - 1.5 * e),
                (x - 0.5 * e, y - 1.5 * e),
            ),
            haut,
        )
        for s in (-1, 1):
            courbe(
                x + s * 0.55 * e,
                y - 2.95 * e,
                x + s * 0.95 * e,
                y - 2.3 * e,
                x + s * 0.62 * e,
                y - 1.7 * e,
                haut,
                0.28 * e,
            )
        ovale(x, y - 3.75 * e, 0.42 * e, 0.48 * e, peau)
        if coiffe:
            remplir(
                trace(
                    (x - 0.48 * e, y - 3.75 * e),
                    (
                        x - 0.5 * e,
                        y - 4.45 * e,
                        x + 0.5 * e,
                        y - 4.45 * e,
                        x + 0.48 * e,
                        y - 3.75 * e,
                    ),
                    (x, y - 4.0 * e, x - 0.48 * e, y - 3.75 * e),
                ),
                coiffe,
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

    # 1.2 -- Ciel d'harmattan et falaise ---------------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 66),
            degrade(0, 0, 0, 62, "#2E8EC2", "#7EC6D6", "#F2E6B2", "#FFCE82", "#FFB26A"),
        )
        x, y = SOLEIL
        halo(x, y, 46, 38, "#FFF2B2", 210)
        rayons(x, y, 24, 90, "#FFFFFF", 44)
        halo(x, y, 14, 14, "#FFFBD2", 240)
        ovale(x, y, 5.8, 5.8, radial(x, y, 5.8, "#FFFFFF", "#FFFBD2", "#FFD86E"))
        for px, py, l, h, c in (
            (60, 6, 18, 1.0, "#FFFFFF"),
            (84, 12, 16, 1.0, "#FFF6E2"),
            (12, 27, 13, 0.9, "#FFF2DC"),
        ):
            remplir(
                trace(
                    (px - l, py),
                    (px - 0.4 * l, py - 1.6 * h, px + 0.3 * l, py - 1.1 * h),
                    (px + 0.8 * l, py - 0.9 * h, px + l, py),
                    (px + 0.2 * l, py + 0.7 * h, px - l, py),
                ),
                rgba(c, 170),
            )

    def falaise():
        """Bandiagara : habitations accrochées et greniers à chapeau de paille."""
        alea = random.Random(1989)
        contour = trace(
            (-2, 66),
            (-2, 31.6),
            (4, 30.6),
            (10, 32.0),
            (14, 31.4),
            (17.6, 34.6),
            (20.4, 35.0),
            (22.4, 44),
            (25.6, 52),
            (30, 66),
        )
        remplir(
            contour, degrade(0, 30, 0, 64, "#E2A06E", "#C27A5A", "#A85E52", "#D8966A")
        )
        with decoupe(contour):
            for k in range(9):
                y = 33 + 3.4 * k
                courbe(
                    -2,
                    y,
                    10,
                    y + alea.uniform(-1, 1),
                    30,
                    y + 1.0,
                    rgba(alea.choice(("#7E3E42", "#FFD2A2")), 130),
                    0.5,
                )
            for _ in range(nombre(50)):
                x, y = alea.uniform(-2, 26), alea.uniform(31, 60)
                ligne(
                    x,
                    y,
                    x + alea.uniform(-0.3, 0.3),
                    y + alea.uniform(1.5, 4),
                    rgba("#7E3E42", 110),
                    0.24,
                )
            remplir(
                trace((-2, 46), (8, 42.6, 19, 46.4), (21, 48.6), (8, 47.4, -2, 50)),
                "#6E3240",
            )
        for x, y, l, h, toit in (
            (1.6, 50.4, 2.4, 4.4, False),
            (5.4, 50.0, 3.0, 5.0, True),
            (9.6, 50.6, 2.2, 3.8, False),
            (13.2, 50.2, 2.8, 4.6, True),
            (17.2, 51.0, 2.4, 3.6, True),
            (3.0, 60.0, 4.0, 6.0, True),
            (10.6, 60.6, 4.4, 6.6, True),
            (18.6, 60.8, 3.8, 5.6, True),
        ):
            remplir(
                rect(x - l / 2, y - h, l, h),
                degrade(x - l / 2, 0, x + l / 2, 0, "#FFCE96", "#D8946A", "#9E5A4E"),
            )
            remplir(rect(x - 0.22 * l, y - 0.72 * h, 0.34 * l, 0.24 * h), "#5E2A32")
            if toit:
                remplir(
                    trace(
                        (x - 0.78 * l, y - 0.92 * h),
                        (x + 0.05 * l, y - 1.56 * h),
                        (x + 0.78 * l, y - 0.92 * h),
                        (x, y - 0.8 * h, x - 0.78 * l, y - 0.92 * h),
                    ),
                    degrade(
                        x - 0.7 * l, 0, x + 0.7 * l, 0, "#FFE29A", "#C2904E", "#7E5A3E"
                    ),
                )
            else:
                for i in (-0.4, 0, 0.4):
                    ligne(x + i * l, y - h, x + i * l, y - h - 0.7, "#8E4E42", 0.3)

    # 1.3 -- Grande Mosquée de Djenné ------------------------------------------

    def mosquee(x, y, e):
        clair, banco, ombre, frais = "#FFD8A2", "#DEA06C", "#96584A", "#A8663E"
        alea = random.Random(1907)

        def cone(cx, base, l, h, oeuf=False):
            remplir(
                trace(
                    (cx - l / 2, base),
                    (cx - 0.44 * l, base - 0.66 * h, cx, base - h),
                    (cx + 0.44 * l, base - 0.66 * h, cx + l / 2, base),
                ),
                degrade(cx - l / 2, 0, cx + l / 2, 0, clair, banco, ombre),
            )
            if oeuf:
                ligne(cx, base - h + 0.3, cx, base - h - 1.0, ombre, 0.3)
                ovale(
                    cx,
                    base - h - 1.5,
                    0.62,
                    0.84,
                    degrade(cx - 0.6, 0, cx + 0.6, 0, "#FFFFFF", "#E2D2C2"),
                )

        def toron(px, py):
            ligne(px, py + 0.24, px + 0.9, py + 1.5, rgba("#6E3240", 130), 0.44)
            ligne(px - 0.5, py, px + 0.7, py, "#6E4232", 0.56)
            ovale(px - 0.5, py, 0.3, 0.32, "#D8A26E")

        with repere(x, y, e):
            # Muraille à pilastres
            remplir(
                rect(-34, -21, 68, 19),
                degrade(-34, 0, 34, 0, clair, banco, "#C28460", ombre),
            )
            for k in range(23):
                px = -33 + 3.0 * k
                if any(abs(px - c) < 4.6 for c in (-22, 0, 22)):
                    continue
                remplir(
                    trace(
                        (px - 0.95, -2),
                        (px - 0.8, -20.6),
                        (px, -24.4),
                        (px + 0.8, -20.6),
                        (px + 0.95, -2),
                    ),
                    degrade(px - 0.95, 0, px + 0.95, 0, clair, banco, ombre),
                )
                ligne(px + 1.5, -19.6, px + 1.5, -3, rgba("#6E3240", 100), 0.5)
                for j in range(2):
                    toron(px, -17.4 + 5.2 * j)
            # Minarets
            for cx, l, h in ((-22, 8.4, 29), (22, 8.4, 29), (0, 9.6, 33)):
                corps = trace(
                    (cx - 0.6 * l, -2),
                    (cx - 0.44 * l, -h),
                    (cx + 0.44 * l, -h),
                    (cx + 0.6 * l, -2),
                )
                remplir(
                    corps,
                    degrade(
                        cx - l / 2, 0, cx + l / 2, 0, clair, banco, "#C07E5C", ombre
                    ),
                )
                with decoupe(
                    corps
                ):  # enduit frais, encore humide, qui descend du sommet
                    coulure = [
                        (cx - l, -h - 1),
                        (cx + l, -h - 1),
                        (cx + l, -h + (13 if cx else 9)),
                    ]
                    for k in range(9):
                        coulure.append(
                            (
                                cx + l - 2 * l * (k + 1) / 9,
                                -h + (13 if cx else 9) + alea.uniform(-2.4, 2.4),
                            )
                        )
                    remplir(trace(*coulure), rgba(frais, 170))
                    for _ in range(nombre(24)):
                        px, py = cx + alea.uniform(-l / 2, l / 2), alea.uniform(-h, -3)
                        courbe(
                            px,
                            py,
                            px + 0.8,
                            py - 0.5,
                            px + 1.5,
                            py + 0.1,
                            rgba(alea.choice((clair, "#7E3E3E")), 120),
                            0.24,
                        )
                for dx in (-0.44, -0.15, 0.15, 0.44):
                    cone(cx + dx * l, -h + 0.4, 0.29 * l, 3.0)
                remplir(
                    rect(cx - 0.3 * l, -h - 3.4, 0.6 * l, 3.6),
                    degrade(cx - 0.3 * l, 0, cx + 0.3 * l, 0, clair, banco, ombre),
                )
                for dx in (-0.24, 0.24):
                    cone(cx + dx * l, -h - 3.2, 0.24 * l, 2.4)
                cone(cx, -h - 3.2, 0.42 * l, 6.4, True)
                for j in range(6):
                    for i in (-0.27, 0, 0.27):
                        toron(cx + i * l, -h + 3.0 + 3.9 * j)
                for i in (-0.135, 0.135):  # niches élancées
                    remplir(
                        trace(
                            (cx + i * l - 0.42, -5),
                            (cx + i * l - 0.42, -9.4),
                            (cx + i * l, -10.6),
                            (cx + i * l + 0.42, -9.4),
                            (cx + i * l + 0.42, -5),
                        ),
                        "#6E3240",
                    )
            # Terrasse et escalier
            remplir(
                trace((-37, 2.4), (-36.4, -4.0), (36.4, -4.0), (37, 2.4)),
                degrade(-36, 0, 36, 0, "#FFE2AE", "#DCA06E", "#A8684E"),
            )
            for _ in range(nombre(40)):
                px, py = alea.uniform(-36, 34), alea.uniform(-3.4, 1.8)
                courbe(
                    px,
                    py,
                    px + 1.0,
                    py - 0.3,
                    px + 2.0,
                    py + 0.1,
                    rgba("#8E4E42", 90),
                    0.26,
                )
            for k in range(5):
                remplir(
                    rect(-4.0 - 0.5 * k, -4.2 + 1.35 * k, 8.0 + 1.0 * k, 1.4),
                    mix("#FFE2AE", banco, 0.2 * k),
                )
                ligne(
                    -4.0 - 0.5 * k,
                    -4.2 + 1.35 * k,
                    4.0 + 0.5 * k,
                    -4.2 + 1.35 * k,
                    "#FFF2CE",
                    0.22,
                )
            for s in (-1, 1):
                cone(5.6 * s, -2.6, 2.4, 7.0)
                cone(8.0 * s, -2.8, 1.8, 4.6)
            # Échelles de bois et maçons
            for ex, bas, haut_ in ((-15.4, -4, -22), (13.4, -4, -23)):
                for d in (0, 1.3):
                    ligne(ex + d, bas, ex + d + 1.6, haut_, "#8E5A3A", 0.36)
                for k in range(11):
                    yy = bas + (haut_ - bas) * (k + 0.5) / 11
                    xx = ex + 1.6 * (k + 0.5) / 11
                    ligne(xx, yy, xx + 1.3, yy, "#C28E5A", 0.3)
            gens = (
                (-24.4, -14.6, "#FFFFFF", "#2E5EA2"),
                (-20.0, -22.4, "#3EB28E", "#3E2E5E"),
                (-2.4, -25.6, "#FFC23E", "#6E2E4E"),
                (2.6, -17.8, "#E2483E", "#2E3E6E"),
                (20.2, -18.6, "#5EB2E2", "#5E3232"),
                (24.4, -10.8, "#FFFFFF", "#8E2E4E"),
                (-14.2, -13.4, "#FF8E3E", "#2E3E6E"),
                (14.6, -15.6, "#E2E26E", "#3E3E6E"),
                (-30.0, -21.4, "#E24E8E", "#2E4E6E"),
                (9.0, -21.6, "#FFFFFF", "#3E6E5E"),
                (30.4, -21.6, "#3E8ED2", "#5E3232"),
            )
            for px, py, haut_, bas in gens:
                passant(px, py, 0.94, haut_, bas, "#5E3428", "#2A1620", False)
                ovale(px + 0.9, py - 2.6, 0.62, 0.42, "#6E3E2A")  # boule de banco

    def place():
        alea = random.Random(6)
        remplir(
            trace(
                (-2, 101),
                (-2, 63.4),
                (30, 61.4, 60, 63.0),
                (84, 63.8, 103, 62.2),
                (103, 101),
            ),
            degrade(0, 62, 0, 94, "#FFDCA2", "#EEB27A", "#C27E56", "#8E5246"),
        )
        halo(56, 68, 40, 3.4, "#FFF2CE", 190)
        for _ in range(nombre(140)):
            x, y = alea.uniform(0, 100), alea.uniform(66, 93)
            ovale(
                x,
                y,
                alea.uniform(0.2, 0.9),
                alea.uniform(0.08, 0.26),
                rgba(alea.choice(("#8E4E42", "#FFEFCE")), 120),
            )
        remplir(
            trace(
                (47, 74.0),
                (55, 71.2, 64, 73.0),
                (71, 75.2, 63, 77.0),
                (52, 78.6, 47, 74.0),
            ),
            degrade(0, 71, 0, 78, "#A8663E", "#6E3A2E"),
        )  # fosse de banco
        courbe(50, 74, 57, 72.4, 64, 74, "#E2AE7E", 0.5)

    def porteuse(x, y, e, pagne, haut, graine, sens=1):
        """Femme portant l'eau du fleuve pour gâcher le banco."""
        alea = random.Random(graine)
        peau, sombre, clair = "#7E4632", "#4E2428", "#B2704A"
        with repere(x, y, e, 0, sens):
            halo(0, 0.4, 7, 1.0, "#5E2A2E", 200)
            for px in (-1.6, 1.7):
                remplir(
                    trace(
                        (px - 1.0, -4),
                        (px - 0.6, -0.6),
                        (px - 0.8, 0.4),
                        (px + 1.7, 0.4),
                        (px + 1.0, -0.8),
                        (px + 1.1, -4),
                    ),
                    degrade(px - 1, 0, px + 1.4, 0, clair, peau, sombre),
                )
            jupe = trace(
                (-3.0, -17.4),
                (-4.4, -10, -3.7, -3.2),
                (0, -2.2, 3.8, -3.2),
                (4.4, -10, 3.2, -17.4),
            )
            remplir(
                jupe,
                degrade(
                    -4,
                    0,
                    4,
                    0,
                    mix(pagne, "#FFFFFF", 0.3),
                    pagne,
                    mix(pagne, "#2A0E2E", 0.4),
                ),
            )
            with decoupe(jupe):
                for _ in range(20):
                    px, py = alea.uniform(-4, 4), alea.uniform(-17, -3)
                    corolle(px, py, 0.8, 5, alea.uniform(0, 70), "#FFF2C2", haut, 0.45)
            remplir(
                trace(
                    (3.2, -17.4),
                    (4.6, -12, 2.6, -5.0),
                    (1.4, -5.6),
                    (2.8, -12, 1.6, -17.0),
                ),
                mix(pagne, "#2A0E2E", 0.25),
            )
            buste = trace(
                (-3.0, -26.0),
                (-3.9, -22, -3.1, -16.8),
                (0, -16.0, 3.3, -16.8),
                (4.0, -22, 3.0, -26.0),
                (0, -27.4, -3.0, -26.0),
            )
            remplir(
                buste,
                degrade(
                    -4,
                    0,
                    4,
                    0,
                    mix(haut, "#FFFFFF", 0.3),
                    haut,
                    mix(haut, "#2A0E2E", 0.35),
                ),
            )
            trait(
                trace((-2.2, -26.4), (0, -24.4, 2.2, -26.4), ferme=False),
                "#FFE28E",
                0.5,
            )
            # Bras ballant puis bras levé vers la bassine
            for pts, larg in (
                (
                    [(3.0, -25.4), (5.4, -21.0), (5.0, -17.6), (4.4, -14.0)],
                    (1.4, 1.1, 0.9, 0.7),
                ),
                (
                    [(-3.0, -25.4), (-6.6, -27.6), (-6.4, -32.6), (-4.0, -37.4)],
                    (1.4, 1.1, 0.95, 0.75),
                ),
            ):
                m = ruban(lisser(pts, 7), larg)
                m.addEllipse(QPointF(*pts[0]), 1.4, 1.4)
                m.setFillRule(Qt.FillRule.WindingFill)
                remplir(
                    m,
                    degrade(
                        min(p[0] for p in pts) - 1,
                        0,
                        max(p[0] for p in pts) + 1,
                        0,
                        clair,
                        peau,
                        sombre,
                    ),
                )
                ovale(*pts[-1], 0.85, 0.95, peau)
            for d in (0, 0.7):
                ligne(3.8, -15.6 - d, 5.6, -15.2 - d, "#FFD25E", 0.36)
            # Tête, foulard et bassine
            remplir(rect(-0.9, -28.6, 1.9, 2.8), sombre)
            ovale(0, -31.0, 2.5, 3.0, degrade(-2.4, 0, 2.4, 0, clair, peau, sombre))
            remplir(
                trace(
                    (-2.7, -31.6),
                    (-3.2, -35.0, 0, -35.2),
                    (3.2, -35.0, 2.7, -31.6),
                    (0, -33.8, -2.7, -31.6),
                ),
                degrade(-2.6, 0, 2.6, 0, mix(haut, "#FFFFFF", 0.35), haut),
            )
            for s in (-1, 1):
                ovale(1.0 * s, -31.0, 0.46, 0.36, "#FFFFFF")
                ovale(1.0 * s + 0.06, -31.0, 0.24, 0.3, "#1E0E14")
                courbe(
                    1.0 * s - 0.5,
                    -31.9,
                    1.0 * s,
                    -32.3,
                    1.0 * s + 0.5,
                    -31.9,
                    "#2A1218",
                    0.2,
                )
                ovale(2.5 * s, -30.0, 0.3, 0.44, "#FFD25E")
            remplir(
                trace((-1.0, -29.7), (0, -29.4, 1.0, -29.7), (0, -28.2, -1.0, -29.7)),
                "#FFFFFF",
            )
            trait(
                trace((-1.1, -29.7), (0, -29.4, 1.1, -29.7), ferme=False),
                "#8E2E3E",
                0.26,
            )
            ovale(0.1, -30.3, 0.36, 0.28, sombre)
            ovale(0, -35.2, 2.0, 0.6, "#FFF2D8")
            bassine = trace(
                (-4.8, -39.6),
                (0, -40.6, 4.8, -39.6),
                (4.4, -36.4, 2.6, -35.4),
                (-2.6, -35.4),
                (-4.4, -36.4, -4.8, -39.6),
            )
            remplir(bassine, degrade(-4.6, 0, 4.6, 0, "#FFFFFF", "#8EC2DE", "#3E6E9E"))
            ovale(0, -39.7, 4.7, 0.9, "#D8F2FA")
            ovale(0, -39.6, 4.0, 0.64, "#3E9EC2")
            for px, py in ((-5.4, -38.0), (5.4, -37.2), (5.0, -40.8)):
                ovale(px, py, 0.26, 0.4, "#A8E2F2")
            for _ in range(9):
                ovale(
                    alea.uniform(-3.4, 3.4),
                    alea.uniform(-24, -4),
                    alea.uniform(0.2, 0.44),
                    alea.uniform(0.2, 0.36),
                    "#8E5236",
                )

    # 1.4 -- Danseur dogon -----------------------------------------------------

    def danseur_kanaga(x, y, e):
        peau, clair, sombre = "#6E3A2C", "#A8623E", "#3A1A22"
        prune, rose, jaune, noir, blanc = (
            "#A81E8E",
            "#FF5EC2",
            "#FFC82E",
            "#1E1218",
            "#FFF6E6",
        )
        alea = random.Random(1931)

        def membre(pts, larg):
            m = ruban(lisser(pts, 8), larg)
            m.addEllipse(QPointF(*pts[0]), larg[0], larg[0])
            m.setFillRule(Qt.FillRule.WindingFill)
            remplir(
                m,
                degrade(
                    min(p[0] for p in pts) - 1,
                    0,
                    max(p[0] for p in pts) + 1,
                    0,
                    sombre,
                    peau,
                    clair,
                ),
            )

        def fibres(cx, cy, l, n, ouvert, tons, angle=90.0, ep=0.62):
            for k in range(n):
                a = math.radians(angle + ouvert * ((k + 0.5) / n * 2 - 1))
                q = l * alea.uniform(0.82, 1.08)
                px, py = cx + q * math.cos(a), cy + q * math.sin(a)
                courbe(
                    cx + 0.24 * (px - cx),
                    cy + 0.06 * (py - cy),
                    cx + 0.8 * (px - cx),
                    cy + 0.42 * (py - cy),
                    px,
                    py,
                    tons[k % len(tons)],
                    ep,
                )

        with repere(x, y, e, 4):
            # Jambes en plein bond
            for pts, pied, a in (
                (
                    [(-2.6, -19.6), (-8.0, -14.6), (-4.6, -9.0), (-7.4, -3.4)],
                    (-8.0, -2.4),
                    24,
                ),
                (
                    [(2.6, -19.6), (9.4, -17.6), (10.0, -11.0), (14.0, -7.6)],
                    (15.0, -6.6),
                    14,
                ),
            ):
                membre(pts, (2.6, 2.2, 1.5, 1.0))
                m = ruban(lisser(pts, 8)[:11], (3.2, 2.9, 2.5))
                m.addEllipse(QPointF(*pts[0]), 3.3, 3.3)
                m.setFillRule(Qt.FillRule.WindingFill)
                remplir(m, degrade(-9, 0, 10, 0, "#1E2A5E", "#3E4E9E", "#2A3670"))
                fibres(
                    pts[3][0],
                    pts[3][1] - 1.6,
                    3.0,
                    13,
                    70,
                    (prune, rose, jaune),
                    90 - 0.6 * a,
                    0.44,
                )
                with repere(*pied, 1, a):
                    remplir(
                        trace(
                            (-1.4, -0.9),
                            (1.4, -1.0, 2.9, 0.4),
                            (0.4, 1.0, -1.5, 0.7),
                            (-2.2, 0, -1.4, -0.9),
                        ),
                        peau,
                    )
            # Torse et baudrier de cauris
            torse = trace(
                (-4.6, -34.6),
                (-4.4, -27, -3.2, -21.0),
                (3.2, -21.0),
                (4.4, -27, 4.6, -34.6),
                (0, -37.4, -4.6, -34.6),
            )
            remplir(torse, degrade(-4.6, 0, 4.6, 0, sombre, peau, clair))
            for s in (-1, 1):
                for k in range(8):
                    t = k / 7
                    ovale((-3.8 + 7.0 * t) * s, -34.4 + 10.6 * t, 0.78, 0.68, "#B22E3E")
                    ovale((-3.8 + 7.0 * t) * s, -34.4 + 10.6 * t, 0.5, 0.42, blanc)
            # Pagne de fibres teintes
            fibres(0, -23.4, 13.2, 46, 62, (noir, "#4E2A3E"), 90, 0.7)
            fibres(0, -23.6, 11.4, 52, 66, (prune, rose, "#7E1272"), 90, 0.7)
            fibres(0, -23.8, 6.4, 40, 74, (jaune, "#FFE88E", "#E29A1E"), 90, 0.6)
            remplir(
                trace(
                    (-3.8, -24.8),
                    (0, -23.6, 3.8, -24.8),
                    (3.7, -22.4),
                    (0, -21.2, -3.7, -22.4),
                ),
                "#B22E3E",
            )
            for k in range(7):
                ovale(
                    -3.0 + 1.0 * k,
                    -23.4 + 0.5 * math.sin(math.pi * k / 6),
                    0.42,
                    0.5,
                    blanc,
                )
            # Bras et chasse-mouches
            for pts, main, a in (
                (
                    [(-4.4, -34.0), (-10.4, -31.6), (-14.0, -35.6), (-15.0, -41.0)],
                    (-15.2, -42.4),
                    -100,
                ),
                (
                    [(4.4, -34.0), (9.6, -28.6), (14.6, -29.4), (18.0, -33.4)],
                    (18.9, -34.4),
                    -40,
                ),
            ):
                membre(pts, (1.9, 1.5, 1.2, 0.9))
                fibres(
                    0.4 * pts[1][0] + 0.6 * pts[0][0],
                    pts[0][1] + 0.8,
                    3.6,
                    13,
                    60,
                    (prune, rose, jaune),
                    90,
                    0.46,
                )
                fibres(
                    pts[3][0],
                    pts[3][1] + 0.4,
                    3.2,
                    14,
                    66,
                    (rose, prune, jaune),
                    90,
                    0.46,
                )
                for k in range(13):
                    b = math.radians(a + 6 * (k - 6))
                    courbe(
                        *main,
                        main[0] + 4 * math.cos(b),
                        main[1] + 4 * math.sin(b),
                        main[0] + 6.4 * math.cos(b) - 0.6,
                        main[1] + 6.4 * math.sin(b) + 1.6,
                        blanc if k % 3 else "#C2A89E",
                        0.4
                    )
                ovale(*main, 1.05, 1.05, peau)
            # Masque kanaga
            with repere(0, -36.4, 1.0, -6):
                fibres(0, -3.2, 6.0, 38, 118, ("#E2283E", jaune, "#FF6E5E"), 90, 0.6)
                planche = rect(-0.95, -26.0, 1.9, 18.0)
                remplir(planche, degrade(-1, 0, 1, 0, blanc, "#D8C2B2"))
                for yy, s in ((-22.4, -1), (-14.4, 1)):
                    remplir(
                        rect(-8.4, yy - 0.95, 16.8, 1.9),
                        degrade(0, yy - 1, 0, yy + 1, blanc, "#D8C2B2"),
                    )
                    for d in (-1, 1):
                        remplir(
                            rect(7.0 * d - 0.85, yy - (4.2 if s < 0 else 0), 1.7, 4.2),
                            degrade(-8, 0, 8, 0, blanc, "#D8C2B2"),
                        )
                        remplir(
                            rect(
                                7.0 * d - 0.5, yy - (3.8 if s < 0 else -1.4), 1.0, 2.4
                            ),
                            noir,
                        )
                    for k in range(5):
                        remplir(
                            trace(
                                (-5.0 + 2.5 * k - 0.8, yy + 0.7),
                                (-5.0 + 2.5 * k, yy - 0.7),
                                (-5.0 + 2.5 * k + 0.8, yy + 0.7),
                            ),
                            noir,
                        )
                for k in range(3):
                    remplir(rect(-0.5, -20.4 + 1.7 * k, 1.0, 1.0), noir)
                remplir(trace((-0.8, -26.0), (0, -29.0), (0.8, -26.0)), "#B22E3E")
                boite = trace(
                    (-3.2, -9.0),
                    (0, -10.4, 3.2, -9.0),
                    (3.0, -1.4),
                    (0, 0.2, -3.0, -1.4),
                )
                remplir(boite, degrade(-3, 0, 3, 0, "#5E3A32", "#3A2226", noir))
                for s in (-1, 1):
                    remplir(
                        trace(
                            (0.7 * s, -7.8),
                            (2.5 * s, -7.8),
                            (2.4 * s, -3.2),
                            (0.7 * s, -3.0),
                        ),
                        blanc,
                    )
                    remplir(
                        trace(
                            (0.95 * s, -7.0),
                            (2.2 * s, -7.0),
                            (2.1 * s, -4.8),
                            (0.95 * s, -4.8),
                        ),
                        noir,
                    )
                remplir(trace((0, -8.6), (0.8, -2.4), (-0.8, -2.4)), "#8E5A42")

    def frise():
        """Bogolan : chevrons, croisillons et points."""
        painter.fillRect(QRectF(0, 93.2, 100, 6.8), QColor("#2A1518"))
        creme, ocre = "#FFEFD2", "#C2702E"
        for y, h, c in (
            (93.2, 0.5, ocre),
            (99.5, 0.5, ocre),
            (94.1, 0.2, creme),
            (98.9, 0.2, creme),
        ):
            painter.fillRect(QRectF(0, y, 100, h), QColor(c))
        for k in range(13):
            x = 8 * k
            if k % 2 == 0:
                for d in (-1.6, 0, 1.6):
                    trait(
                        trace(
                            (x + d - 0.8, 95.0),
                            (x + d + 0.8, 96.6),
                            (x + d - 0.8, 98.2),
                            ferme=False,
                        ),
                        creme,
                        0.46,
                    )
            else:
                for r, c in ((2.0, creme), (1.35, "#2A1518"), (0.8, ocre)):
                    remplir(
                        trace(
                            (x - 1.3 * r, 96.6),
                            (x, 96.6 - r),
                            (x + 1.3 * r, 96.6),
                            (x, 96.6 + r),
                        ),
                        c,
                    )
            xm = x + 4
            for dy in (-1.3, 0, 1.3):
                ovale(xm, 96.6 + dy, 0.34, 0.34, creme)
            for d in (-0.7, 0.7):
                ligne(xm + d, 94.9, xm + d, 98.3, creme, 0.3)

    def drapeau():
        l, h = 22.5, 15.0
        with cadre_drapeau(l, h):
            for k, c in enumerate(("#14B53A", "#FCD116", "#CE1126")):
                painter.fillRect(QRectF(k * l / 3, 0, l / 3 + 0.05, h), QColor(c))

    # 1.5 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        falaise()
        mosquee(63.0, 63.0, 1.0)
        place()
        volee([(48, 15.4, 0.8), (52, 13.4, 0.6), (45, 18, 0.6)], "#7E3E4E")
        porteuse(48.4, 80.0, 0.42, "#2E9E8E", "#FFC23E", 3)
        porteuse(57.0, 82.6, 0.52, "#E2622E", "#F2F2FF", 4)
        porteuse(82.0, 90.4, 1.02, "#1E6EB2", "#FF8E2E", 5, -1)
        halo(25, 89.6, 17, 1.7, "#5E2A2E", 220)
        danseur_kanaga(24.6, 89.0, 0.98)
        assombrir_bords("#4E1A2E", 100)
        frise()
        drapeau()
    finally:
        painter.restore()
