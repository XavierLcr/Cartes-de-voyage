################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.219 – Soudan du Sud                                                      #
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


def draw_south_sudan_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    Aube dorée dans un camp de bétail mundari, au bord du Nil Blanc : les feux de bouse
    fument contre les moustiques, et un berger couvert de cendre veille sur un taureau
    aux cornes immenses. Derrière, des millions de cobes à oreilles blanches traversent
    la savane de Boma et de Badingilo : la plus grande migration de mammifères terrestres
    du monde. Un bec-en-sabot guette dans les papyrus du Sudd. La frise rappelle les
    corsets de perles dinka.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (62, 36)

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

    def oeil(x, y, r, iris, cerne="#14101A"):
        ovale(x, y, r * 1.25, r * 1.2, cerne)
        ovale(x, y, r, r, iris)
        ovale(x, y, r * 0.55, r * 0.58, "#0B0810")
        ovale(x - r * 0.35, y - r * 0.38, r * 0.27, r * 0.27, "#FFFFFF")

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

    # 1.2 -- Ciel d'aube et savane ---------------------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 60),
            degrade(
                0,
                0,
                0,
                52,
                "#5E3A8E",
                "#A84E92",
                "#E8627A",
                "#FF9A5A",
                "#FFC86A",
                "#FFE9A6",
            ),
        )
        x, y = SOLEIL
        halo(x, y + 4, 60, 34, "#FFD26A", 200)
        rayons(x, y, 24, 80, "#FFF2B6", 34)
        halo(x, y, 21, 21, "#FFF0A8", 235)
        ovale(x, y, 8.0, 8.0, radial(x, y, 8.0, "#FFFFFF", "#FFF8CC", "#FFDC70"))
        for px, py, l, h, c in (
            (40, 9, 16, 0.9, "#F2889E"),
            (76, 7, 18, 1.0, "#E87A9E"),
            (90, 15, 13, 0.8, "#FFA282"),
            (36, 17.6, 9, 0.6, "#FFAE86"),
            (30, 27, 10, 0.6, "#FFC88A"),
        ):
            remplir(
                trace(
                    (px - l, py),
                    (px - 0.4 * l, py - 1.6 * h, px + 0.3 * l, py - 1.1 * h),
                    (px + 0.8 * l, py - 0.9 * h, px + l, py - 0.1),
                    (px + 0.2 * l, py + 0.7 * h, px - l, py),
                ),
                rgba(c, 170),
            )

    def savane():
        remplir(
            trace(
                (-2, 60),
                (-2, 44.6),
                (14, 41.6, 28, 43.8),
                (44, 45.4, 58, 43.6),
                (78, 40.6, 103, 43.0),
                (103, 60),
            ),
            degrade(0, 41, 0, 56, "#D8846E", "#B8606A"),
        )
        alea = random.Random(9)
        for x, y, e in (
            (31.6, 45.6, 0.8),
            (46.6, 45.4, 0.6),
            (80.6, 44.6, 0.7),
            (93, 45.8, 1.1),
            (4, 45.6, 1.0),
        ):
            acacia(x, y, e, "#7E3E5E", alea)
        remplir(
            trace(
                (-2, 70),
                (-2, 49.6),
                (20, 46.4, 44, 48.2),
                (70, 49.8, 103, 46.6),
                (103, 70),
            ),
            degrade(0, 47, 0, 66, "#FFCE78", "#E8A04E", "#B87238"),
        )

    def acacia(x, y, e, c, alea):
        """Acacia parasol à contre-jour."""
        with repere(x, y, e):
            for dx in (-2.4, 0.4, 2.8):
                courbe(0, 0, 0.1, -3.0, dx, -5.4, c, 0.42)
            for px, py, rx in ((-2.6, -5.8, 2.6), (2.6, -6.0, 2.8), (0, -6.7, 3.6)):
                ovale(px, py, rx, 0.86, c)
                for _ in range(6 if detail else 2):
                    ovale(
                        px + alea.uniform(-rx, rx),
                        py - alea.uniform(0, 0.6),
                        0.6,
                        0.4,
                        c,
                    )

    def cobe(x, y, e, sens, pas, male):
        """Cobe à oreilles blanches : mâle sombre aux cornes en lyre, femelle fauve."""
        robe, ombre = ("#5E3232", "#3A1E2E") if male else ("#D8823E", "#8E4A36")
        with repere(x, y, e, 0, sens):
            ovale(0, 0.1, 3.2, 0.36, rgba("#6E3A2E", 110))
            for px, d in ((-1.9, 0.5), (-1.5, -0.6), (1.5, 0.6), (1.9, -0.5)):
                trait(
                    trace(
                        (px, -2.7),
                        (px + d * pas, -1.4),
                        (px + 0.5 * d * pas, 0),
                        ferme=False,
                    ),
                    ombre,
                    0.36,
                )
            remplir(
                trace(
                    (2.4, -4.4),
                    (3.2, -5.8),
                    (3.0, -6.8),
                    (3.6, -7.3),
                    (5.0, -6.3),
                    (4.7, -5.9),
                    (4.0, -5.9),
                    (3.0, -3.0),
                    (0, -2.3),
                    (-2.5, -2.5),
                    (-2.8, -4.2),
                    (-1.4, -4.9),
                    (1.0, -4.5),
                ),
                robe,
            )
            remplir(trace((-2.2, -2.6), (2.6, -2.9), (0.2, -2.1)), "#FFF0DC")
            remplir(trace((3.1, -7.0), (2.2, -7.8), (2.6, -6.8)), "#FFFFFF")
            ovale(3.9, -6.6, 0.26, 0.22, "#FFFFFF")
            if male:
                trait(
                    trace(
                        (3.4, -7.2),
                        (2.6, -8.6, 2.6, -9.2),
                        (3.0, -10.0, 2.7, -10.8),
                        ferme=False,
                    ),
                    "#2A1626",
                    0.24,
                )

    def migration():
        """Le fleuve d'antilopes serpente depuis l'horizon."""
        alea = random.Random(2023)
        axe = lisser(
            [
                (100, 47.0),
                (86, 47.6),
                (72, 47.0),
                (58, 48.4),
                (50, 50.6),
                (58, 53.4),
                (74, 54.6),
                (90, 56.4),
                (104, 60.4),
            ],
            14,
        )
        remplir(ruban(axe, (0.4, 0.7, 1.0, 1.5, 2.2, 3.4)), rgba("#FFE8B4", 110))
        n = len(axe)
        points = QPainterPath()
        points.setFillRule(Qt.FillRule.WindingFill)
        for _ in range(nombre(520)):  # au loin : simples silhouettes
            t = alea.random() ** 0.9 * 0.42
            i = min(n - 1, int(t * n))
            x, y = axe[i]
            e = 0.12 + 0.34 * t
            x, y = x + alea.uniform(-1, 1), y + alea.gauss(0, 0.5 + 1.2 * t)
            points.addRect(QRectF(x, y, 1.6 * e, 0.8 * e))
        remplir(points, "#7E3E3E")
        betes = []
        for _ in range(nombre(60) if detail else 16):
            t = 0.4 + 0.6 * alea.random() ** 0.8
            x, y = axe[min(n - 1, int(t * n))]
            betes.append(
                (
                    y + alea.gauss(0, 0.6 + 1.5 * t),
                    x + alea.uniform(-2.5, 2.5),
                    0.15 + 0.46 * (t - 0.4),
                    alea.uniform(0.6, 1.5),
                    alea.random() < 0.36,
                )
            )
        for y, x, e, pas, male in sorted(betes):
            cobe(x, y, e, 1, pas, male)
        for _ in range(16):  # poussière
            x, y = axe[alea.randrange(n // 3, n)]
            halo(x, y - 1.4, alea.uniform(3, 7), alea.uniform(0.8, 1.8), "#FFE2A2", 90)

    # 1.3 -- Nil Blanc et marais du Sudd ---------------------------------------

    def nil():
        alea = random.Random(4)
        remplir(
            trace(
                (-2, 76),
                (-2, 55.0),
                (12, 52.6, 26, 53.4),
                (40, 54.6, 46, 58.0),
                (40, 62, 26, 64.4),
                (10, 67, -2, 76),
            ),
            degrade(0, 53, 0, 72, "#FFD27E", "#F29A6E", "#C25E7E", "#7E3E7E"),
        )
        for _ in range(nombre(70)):
            x, y = alea.uniform(-2, 40), alea.uniform(54.4, 70)
            l = alea.uniform(0.8, 3)
            ligne(
                x,
                y,
                x + l,
                y,
                rgba(alea.choice(("#FFF2B6", "#FFE08E", "#8E4A86")), 150),
                0.2,
            )
        for x, y, r in (
            (17, 58.6, 1.7),
            (22.4, 60.6, 2.1),
            (28.4, 57.4, 1.4),
            (31.2, 61.4, 1.6),
        ):  # jacinthes d'eau
            ovale(x, y, r, 0.5, "#4E7E4E")
            for k in range(3):
                ovale(x - 0.5 * r + 0.5 * r * k, y - 0.6, 0.36, 0.5, "#C28EF2")

    def papyrus(x, y, h, penche, alea):
        courbe(x, y, x + 0.3 * penche, y - 0.6 * h, x + penche, y - h, "#5E7E3E", 0.34)
        for k in range(15 if detail else 8):
            a = math.radians(-172 + 164 * k / (14 if detail else 7))
            l = h * alea.uniform(0.17, 0.24)
            px, py = x + penche, y - h
            courbe(
                px,
                py,
                px + 0.7 * l * math.cos(a),
                py + 0.9 * l * math.sin(a),
                px + l * math.cos(a),
                py + 0.7 * l * math.sin(a) + 0.24 * l,
                alea.choice(("#7EA24E", "#A8BE5E", "#D8CE7E")),
                0.24,
            )

    def bec_en_sabot(x, y, e):
        """Bec-en-sabot, immobile dans les papyrus."""
        clair, gris, ombre = "#C2D0E6", "#7E8EB2", "#444E7E"
        alea = random.Random(33)
        with repere(x, y, e):
            for px in (-1.4, 1.6):
                ligne(px, -7, px + 0.2, 0, "#4A4A66", 0.7)
                ligne(px + 0.2, 0, px + 2.0, 0.3, "#4A4A66", 0.4)
            remplir(
                trace((-3.4, -9.0), (-7.4, -5.0), (-5.4, -4.4), (-1.0, -7.0)), ombre
            )
            corps = trace(
                (2.2, -21.6),
                (4.4, -18.6, 4.2, -13.0),
                (3.8, -7.2, 0.4, -6.0),
                (-3.6, -5.8, -5.2, -8.6),
                (-6.4, -14.0, -2.6, -18.0),
                (-1.4, -19.8, -1.0, -21.6),
            )
            remplir(corps, degrade(-5, 0, 5, 0, ombre, gris, clair, "#FFE2BE"))
            with decoupe(corps):
                for r in range(5):
                    for k in range(4):
                        px, py = -4.8 + 1.5 * k + 0.3 * r, -15.4 + 1.9 * r
                        remplir(
                            trace(
                                (px, py),
                                (px + 1.5, py + 0.8, px + 1.0, py + 3.2),
                                (px - 0.5, py + 2.0, px, py),
                            ),
                            mix(gris, ombre, 0.18 * r),
                        )
                        courbe(
                            px,
                            py,
                            px + 1.5,
                            py + 0.8,
                            px + 1.0,
                            py + 3.2,
                            rgba(clair, 190),
                            0.15,
                        )
            for k in range(5):  # huppe
                courbe(
                    -1.0 + 0.3 * k,
                    -25.8,
                    -2.2,
                    -26.8,
                    -3.0 + 0.5 * k,
                    -27.0 - 0.2 * k,
                    gris,
                    0.34,
                )
            remplir(
                trace(
                    (-2.6, -22.6),
                    (-2.6, -26.8, 0.8, -27.0),
                    (3.4, -27.0, 4.0, -25.0),
                    (4.4, -21.0, 1.4, -19.6),
                    (-1.8, -19.6, -2.6, -22.6),
                ),
                degrade(-2.6, 0, 4, 0, ombre, gris, clair),
            )
            bas = trace(
                (1.0, -22.4),
                (4.6, -20.6, 9.0, -18.4),
                (8.0, -15.6, 4.6, -16.0),
                (1.0, -17.2, 1.0, -22.4),
            )  # mandibule en sabot
            remplir(bas, degrade(1, -22, 6, -15, "#E8B28E", "#B27A7E", "#7E4E6E"))
            haut = trace(
                (1.6, -25.0),
                (4.6, -26.0, 7.0, -23.4),
                (9.2, -21.0, 10.2, -18.6),
                (10.4, -16.6, 9.4, -16.0),
                (9.2, -17.6, 8.2, -18.4),
                (4.6, -20.2, 0.9, -21.8),
                (0.4, -24.0, 1.6, -25.0),
            )
            remplir(haut, degrade(2, -26, 7, -18, "#FFEBBE", "#F2C29A", "#C2868A"))
            courbe(1.0, -21.8, 4.6, -20.2, 8.4, -18.3, "#6E3E56", 0.26)
            courbe(2.2, -24.4, 6.4, -23.8, 9.6, -18.4, rgba("#FFFFFF", 150), 0.3)
            for px, py in (
                (3.0, -23.0),
                (4.4, -22.0),
                (5.4, -23.0),
                (6.6, -21.2),
                (4.0, -18.4),
                (5.6, -17.6),
                (7.6, -20.4),
            ):
                ovale(px, py, 0.3, 0.17, rgba("#8E5A6E", 150))
            oeil(0.6, -24.0, 0.78, "#FFF2B2")
            courbe(-0.6, -25.0, 0.8, -25.5, 1.8, -24.6, ombre, 0.44)

    # 1.4 -- Camp de bétail ----------------------------------------------------

    def sol():
        alea = random.Random(6)
        remplir(
            trace(
                (-2, 101),
                (-2, 73.6),
                (14, 68.6, 30, 65.6),
                (54, 61.6, 76, 63.0),
                (92, 64.4, 103, 63.4),
                (103, 101),
            ),
            degrade(0, 62, 0, 96, "#FFC67A", "#D8864A", "#A2583E", "#7E3E3E"),
        )
        for _ in range(nombre(200)):
            x, y = alea.uniform(-1, 101), alea.uniform(67, 95)
            l = alea.uniform(0.5, 2.6)
            ligne(
                x,
                y,
                x + l,
                y,
                rgba(alea.choice(("#FFE2A2", "#7E3E36", "#F2A85E")), 90),
                alea.uniform(0.12, 0.4),
            )
        for x, y, rx, ry in ((60, 70, 34, 3), (24, 82, 24, 2.6)):
            halo(x, y, rx, ry, "#FFE2A2", 140)

    def fumee(x, y, h, alea, derive=5.0):
        """Fumée de bouse : voiles superposés, dorés par le soleil."""
        for k in range(17 if detail else 9):
            t = k / (17 if detail else 9)
            w = 1.2 + 7.4 * t
            halo(
                x + derive * t**1.3 + 1.3 * math.sin(5 * t),
                y - h * t,
                w,
                1.4 + 0.75 * w,
                "#FFEBC6" if k % 3 else "#E8B2B2",
                130 * (1 - t) ** 0.8 + 10,
            )

    def foyer(x, y, e):
        with repere(x, y, e):
            halo(0, 0, 4.2, 1.6, "#FFE2B2", 230)
            remplir(
                trace((-2.6, 0.5), (-1.4, -0.9, 0, -1.2), (1.6, -0.9, 2.8, 0.5)),
                "#D8C8C2",
            )
            for px, py in ((-0.8, -0.4), (0.6, -0.7), (0.1, 0)):
                ovale(px, py, 0.5, 0.26, "#FF8E3E")

    def betail_lointain(x, y, e, robe, sens=1):
        """Vaches du troupeau, à contre-jour."""
        ombre = mix(robe, "#3E1E3E", 0.5)
        with repere(x, y, e, 0, sens):
            ovale(0, 0.2, 6, 0.6, rgba("#5E2E36", 120))
            for px in (-3.8, -2.6, 2.6, 3.7):
                remplir(
                    trace((px - 0.5, -4), (px + 0.6, -4), (px + 0.4, 0), (px - 0.3, 0)),
                    ombre,
                )
            remplir(
                trace(
                    (-4.6, -7.6),
                    (-1, -8.4, 2.6, -8.2),
                    (3.8, -9.6, 4.8, -8.2),
                    (6.6, -9.4, 7.6, -8.6),
                    (9.0, -6.6, 9.4, -5.4),
                    (8.4, -4.6, 7.2, -5.6),
                    (5.6, -5.4, 4.6, -3.0),
                    (0, -2.8, -4.0, -3.4),
                    (-5.4, -5.0, -4.6, -7.6),
                ),
                degrade(0, -9, 0, -3, robe, ombre),
            )
            for s, a in ((-1, -1), (1, 1)):
                corne = lisser(
                    [
                        (7.0, -8.6),
                        (7.0 + 2.6 * a, -10.2),
                        (7.0 + 4.0 * a, -13.6),
                        (7.0 + 2.9 * a, -17.0),
                    ],
                    6,
                )
                remplir(
                    ruban(corne, (0.7, 0.55, 0.36, 0.05)),
                    "#FFF2D2" if s > 0 else "#E2B8A2",
                )

    # 1.5 -- Taureau et berger -------------------------------------------------

    def taureau(x, y, e):
        blanc, creme, ocre, ombre = "#FFFFFF", "#FFF0D6", "#E8B88A", "#A86A72"
        alea = random.Random(77)
        with repere(x, y, e):
            halo(8, 0.4, 30, 2.4, "#5E2A3A", 210)

            def patte(contour, c, sabot):
                remplir(contour, c)
                sx, sy = sabot
                remplir(
                    trace(
                        (sx - 1.7, sy - 1.8),
                        (sx + 1.5, sy - 1.8),
                        (sx + 1.9, sy + 0.2),
                        (sx - 2.3, sy + 0.2),
                    ),
                    "#4E2A3E",
                )

            loin = degrade(0, -18, 0, 0, "#D89A86", "#A8686E", "#7E4A62")
            patte(
                trace(
                    (-5.6, -18),
                    (-6.0, -10, -4.8, -8.4),
                    (-4.6, -4, -5.0, -1.4),
                    (-1.8, -1.4),
                    (-1.9, -5, -1.3, -8.4),
                    (0.4, -12, 0.8, -18),
                ),
                loin,
                (-3.4, -0.6),
            )
            patte(
                trace(
                    (21.0, -18),
                    (20.8, -12, 23.4, -9.6),
                    (23.0, -4, 22.6, -1.4),
                    (25.8, -1.4),
                    (26.0, -5, 26.8, -9.4),
                    (28.4, -13, 28.6, -18),
                ),
                loin,
                (24.2, -0.6),
            )
            # Queue
            courbe(31.0, -27.4, 34.4, -22, 32.8, -12.6, ocre, 0.9)
            remplir(
                trace(
                    (32.0, -13.0), (31.0, -8.6, 32.6, -4.6), (34.6, -8.0, 33.6, -13.0)
                ),
                "#5E3246",
            )
            corps = trace(
                (-10.0, -27.6),
                (-6.4, -31.0, -1.6, -32.4),
                (1.6, -35.0, 5.4, -31.4),
                (13, -29.4, 21, -30.0),
                (28.0, -31.0, 31.0, -27.0),
                (32.6, -21.6, 30.0, -15.4),
                (24.0, -12.6, 19.0, -13.6),
                (9.0, -10.8, 1.4, -11.6),
                (-3.4, -10.6, -7.4, -12.6),
                (-10.4, -13.0, -12.0, -18.0),
                (-12.4, -23.0, -10.0, -27.6),
            )
            remplir(corps, degrade(8, -34, 2, -8, blanc, creme, "#F6D8B2", ocre, ombre))
            with decoupe(corps):
                halo(8, -10, 24, 5.4, ombre, 200)
                halo(-3.4, -15, 7, 9, ocre, 150)
                halo(22, -21, 5, 9, ocre, 90)
                halo(14, -30.4, 18, 3.4, "#FFFFFF", 235)
                for k in range(5):  # côtes
                    courbe(
                        9.0 + 2.1 * k,
                        -26,
                        7.8 + 2.2 * k,
                        -20,
                        9.6 + 2.0 * k,
                        -14.6,
                        rgba(ocre, 120),
                        0.4,
                    )
                for _ in range(nombre(150)):  # cendre et poil ras
                    px, py = alea.uniform(-11, 31), alea.uniform(-33, -11)
                    ligne(
                        px,
                        py,
                        px + 0.7,
                        py + 0.5,
                        rgba(alea.choice((blanc, "#D8A886")), 110),
                        0.17,
                    )
            # Fanon plissé
            remplir(
                trace(
                    (-15.0, -20.4),
                    (-14.4, -12.0, -10.6, -7.4),
                    (-7.4, -9.0, -6.4, -14.0),
                    (-8.0, -20, -12.0, -23.0),
                ),
                degrade(-15, 0, -6, 0, creme, "#F2CEA6", ocre),
            )
            for k in range(4):
                courbe(
                    -13.8 + 1.5 * k,
                    -19.6,
                    -13.0 + 1.4 * k,
                    -13,
                    -10.4 + 0.9 * k,
                    -8.6 - 0.8 * k,
                    rgba(ombre, 130),
                    0.34,
                )
            pres = degrade(
                0, -19, 0, 0, rgba(creme, 0), "#FFF0DA", "#F2D2AE", "#C28E7E"
            )
            patte(
                trace(
                    (-9.8, -20),
                    (-10.6, -12, -8.8, -8.6),
                    (-8.4, -4, -8.8, -1.4),
                    (-5.2, -1.4),
                    (-5.4, -5, -4.6, -8.8),
                    (-2.4, -13, -1.8, -20),
                ),
                pres,
                (-7.0, 0),
            )
            patte(
                trace(
                    (16.6, -20),
                    (15.8, -14, 18.6, -9.8),
                    (18.0, -4, 17.4, -1.4),
                    (21.0, -1.4),
                    (21.4, -5, 22.6, -9.6),
                    (28.4, -13, 29.6, -20),
                ),
                pres,
                (19.2, 0),
            )
            courbe(-5.1, -2, -5.2, -6, -4.4, -9.4, rgba(ombre, 130), 0.5)
            courbe(21.2, -2, 21.6, -7, 26.0, -13, rgba(ombre, 130), 0.5)
            # Cornes gigantesques
            for axe, larg, c1, c2, c3 in (
                (
                    [
                        (-13.4, -33.0),
                        (-8.6, -34.6),
                        (-1.0, -39.0),
                        (3.4, -47.0),
                        (1.8, -56.4),
                    ],
                    (2.1, 2.2, 1.7, 1.0, 0.1),
                    "#E8C29A",
                    "#FFF2D8",
                    "#B27E6E",
                ),
                (
                    [
                        (-17.6, -33.0),
                        (-22.0, -34.2),
                        (-30.4, -38.0),
                        (-34.6, -46.0),
                        (-32.4, -55.8),
                    ],
                    (2.1, 2.2, 1.7, 1.0, 0.1),
                    "#FFE8C2",
                    "#FFFFFF",
                    "#D8A886",
                ),
            ):
                axe = lisser(axe, 10)
                remplir(ruban(axe, larg), c1)
                remplir(ruban(axe, larg, -0.9, -0.1), c3 if axe[-1][0] > -10 else c2)
                remplir(ruban(axe, larg, 0.25, 0.8), c2 if axe[-1][0] > -10 else c3)
                for i in range(2, 22, 2):  # anneaux à la base
                    (xa, ya), (xb, yb) = axe[i], axe[i + 1]
                    d = math.hypot(xb - xa, yb - ya) or 1
                    w = 1.7 - 0.03 * i
                    courbe(
                        xa - (yb - ya) / d * w,
                        ya + (xb - xa) / d * w,
                        xa + 0.4,
                        ya,
                        xa + (yb - ya) / d * w,
                        ya - (xb - xa) / d * w,
                        rgba("#8E5A5E", 90),
                        0.2,
                    )

                remplir(ruban(axe[-12:], (0.5, 0.3, 0.05)), "#6E3E4E")
            # Oreilles, tête de face trois quarts
            for s in (-1, 1):
                with repere(-15.6 + 3.4 * s, -30.4, 1, 14 * s, s):
                    remplir(
                        trace((0, -0.9), (3.0, -2.2, 6.0, -0.2), (3.2, 2.2, 0, 1.2)),
                        degrade(0, 0, 6, 0, creme, "#F2CEA6"),
                    )
                    remplir(
                        trace((0.8, -0.2), (3.0, -1.0, 4.8, 0), (2.8, 1.2, 0.8, 0.7)),
                        "#D88E8E",
                    )
            tete = trace(
                (-19.4, -32.0),
                (-19.0, -35.0, -15.6, -35.2),
                (-12.0, -35.0, -11.8, -32.0),
                (-11.6, -28.4, -12.8, -24.6),
                (-13.2, -21.8, -12.8, -19.6),
                (-13.0, -16.6, -16.0, -16.4),
                (-19.2, -16.6, -19.4, -19.6),
                (-19.0, -22.0, -19.2, -24.6),
                (-20.0, -28.4, -19.4, -32.0),
            )
            remplir(tete, degrade(-20, 0, -11, 0, "#FFFFFF", creme, "#F2CEA6"))
            with decoupe(tete):
                halo(-11.8, -26, 3.0, 10, ocre, 200)
                halo(-16.2, -16.6, 4.4, 3.6, "#C27E7E", 220)
                for k in range(9):
                    courbe(
                        -18.4 + 0.7 * k,
                        -34.6,
                        -18.2 + 0.7 * k,
                        -33.2,
                        -18.6 + 0.8 * k,
                        -31.8,
                        rgba("#E8B88A", 170),
                        0.3,
                    )
            for s in (-1, 1):
                ovale(-15.8 + 2.75 * s, -28.0, 0.86, 0.72, "#6E3E4A")
                ovale(-15.8 + 2.75 * s, -28.0, 0.66, 0.6, "#1E1020")
                ovale(-16.0 + 2.75 * s, -28.25, 0.2, 0.2, "#FFFFFF")
                courbe(
                    -15.8 + 1.7 * s,
                    -28.8,
                    -15.8 + 2.8 * s,
                    -29.5,
                    -15.8 + 3.7 * s,
                    -28.6,
                    "#8E5A5E",
                    0.3,
                )
                ovale(-16.1 + 1.5 * s, -18.8, 0.56, 0.42, "#5E2A3E")
            courbe(-18.0, -17.5, -16.1, -16.8, -14.2, -17.5, "#7E3E4E", 0.26)
            # Pompons et collier
            colliers = lisser(
                [
                    (-12.6, -20.0),
                    (-9.6, -17.6),
                    (-6.2, -20.6),
                    (-4.6, -26.0),
                    (-4.4, -31.6),
                ],
                5,
            )
            trait(trace(*colliers, ferme=False), "#7E3E3E", 0.4)
            for k, (px, py) in enumerate(colliers[1:-1]):
                ovale(
                    px,
                    py,
                    0.62,
                    0.62,
                    ("#E22028", "#FFFFFF", "#00914C", "#FFE51A", "#00A6E2")[k % 5],
                )
            for d in (-0.7, 0, 0.7):  # pompon chasse-mouches
                remplir(
                    trace(
                        (-9.6 + 0.6 * d, -17.4),
                        (-10.6 + 1.6 * d, -13.6, -9.6 + 1.9 * d, -10.6),
                        (-8.8 + 1.4 * d, -13.6, -9.4 + 0.6 * d, -17.4),
                    ),
                    "#D8203A" if d else "#FF5A4E",
                )

    def berger(x, y, e):
        """Jeune Mundari couvert de cendre, bâton sur l'épaule."""
        peau, clair, ombre = "#A8746A", "#E8C2AE", "#5E3448"
        with repere(x, y, e):
            halo(0.4, 0.3, 7, 1.1, "#5E2A3A", 210)
            for px, pied, c in ((1.6, 2.4, ombre), (-1.4, -2.0, None)):
                jambe = trace(
                    (px - 1.7, -17),
                    (px - 1.6, -10, px + 0.4 * (pied - px) - 1.1, -8.6),
                    (pied - 1.0, -4, pied - 0.8, -0.8),
                    (pied - 2.0, 0.2),
                    (pied + 0.9, 0.2),
                    (pied + 0.8, -4, px + 0.4 * (pied - px) + 1.1, -8.4),
                    (px + 2.0, -12, px + 1.9, -17),
                )
                remplir(
                    jambe,
                    (
                        degrade(px - 2, 0, px + 2, 0, clair, peau, ombre)
                        if c is None
                        else degrade(px - 2, 0, px + 2, 0, peau, ombre)
                    ),
                )
            # Étoffe nouée à l'épaule
            remplir(
                trace(
                    (-3.4, -27.6),
                    (-1.4, -28.8),
                    (4.0, -24.6),
                    (4.0, -14.4),
                    (1.6, -13.2, -3.8, -14.0),
                    (-3.8, -20, -3.4, -27.6),
                ),
                degrade(-4, 0, 4, 0, "#4EC2E8", "#0E86C2", "#0A4E8E"),
            )
            for k in range(4):
                courbe(
                    -2.6 + 1.2 * k,
                    -26.6 + 0.9 * k,
                    -2.8 + 1.5 * k,
                    -20,
                    -2.9 + 1.7 * k,
                    -13.9,
                    rgba("#FFFFFF" if k % 2 else "#0A3E7E", 130),
                    0.26,
                )
            remplir(
                trace((-3.9, -16.0), (4.1, -16.2), (4.1, -15.2), (-3.9, -15.0)),
                "#FFE51A",
            )
            remplir(
                trace(
                    (-0.4, -29.4),
                    (3.6, -29.0, 4.4, -26.8),
                    (4.6, -24.0, 4.0, -22.6),
                    (1.0, -25.4, -1.8, -28.4),
                ),
                degrade(-1, 0, 4, 0, clair, peau, ombre),
            )
            # Bras et long bâton
            ligne(-9.0, -33.6, 9.6, -28.0, "#6E3A32", 0.7)
            for epaule, coude, main, c, c2 in (
                ((3.4, -27.2), (7.4, -24.0), (6.6, -29.0), "#8E5A5E", ombre),
                ((-2.9, -27.2), (-7.0, -24.8), (-5.4, -32.0), "#D8A898", peau),
            ):
                bras = lisser(
                    [
                        epaule,
                        (
                            epaule[0] + 0.7 * (coude[0] - epaule[0]),
                            epaule[1] + 0.86 * (coude[1] - epaule[1]),
                        ),
                        coude,
                        (
                            coude[0] + 0.3 * (main[0] - coude[0]),
                            coude[1] + 0.36 * (main[1] - coude[1]),
                        ),
                        main,
                    ],
                    7,
                )
                for px, py, r in ((*epaule, 1.15), (*main, 0.82)):
                    ovale(px, py, r, r, c)
                remplir(ruban(bras, (1.15, 1.0, 0.9, 0.86, 0.66)), c)
                remplir(ruban(bras[:13], (1.15, 1.0, 0.8), -1, -0.35), c2)
                for d in range(3):  # doigts
                    courbe(
                        main[0] - 0.7,
                        main[1] - 0.5 + 0.46 * d,
                        main[0],
                        main[1] - 0.7 + 0.46 * d,
                        main[0] + 0.7,
                        main[1] - 0.4 + 0.46 * d,
                        rgba(c2, 170),
                        0.16,
                    )
            # Cou, tête, collier de perles
            remplir(rect(-1.1, -31.4, 2.4, 3.4), degrade(-1, 0, 1.4, 0, peau, ombre))
            for r, c in ((0, "#E22028"), (0.6, "#FFFFFF"), (1.2, "#00914C")):
                courbe(
                    -1.6 - 0.3 * r,
                    -28.9 + r,
                    0.1,
                    -28.0 + r,
                    1.8 + 0.3 * r,
                    -28.9 + r,
                    c,
                    0.46,
                )
            for s, c in ((-1, "#D8A898"), (1, "#8E5A5E")):
                ovale(2.35 * s, -33.7, 0.46, 0.66, c)
            ovale(
                0.1, -35.6, 2.5, 2.6, degrade(-2, 0, 3, 0, "#C2783E", "#7E3E2E")
            )  # cheveux ras, roussis à la cendre
            visage = trace(
                (-2.3, -34.6),
                (-2.4, -32.2, -1.2, -31.1),
                (0, -30.3, 1.2, -31.1),
                (2.4, -32.2, 2.4, -34.6),
                (2.2, -36.6, 1.2, -36.9),
                (0, -37.2, -1.1, -36.9),
                (-2.1, -36.6, -2.3, -34.6),
            )
            remplir(visage, degrade(-2.4, 0, 2.4, 0, "#E8C2AE", "#D2A292", "#96625E"))
            remplir(
                trace(
                    (-0.35, -34.4),
                    (-0.75, -33.0, -0.55, -32.75),
                    (0.1, -32.4, 0.8, -32.75),
                    (0.95, -33.0, 0.5, -34.4),
                ),
                rgba("#F2D2BE", 120),
            )
            for s in (-1, 1):
                ovale(1.08 * s, -34.1, 0.56, 0.4, "#FFFFFF")
                ovale(1.08 * s, -34.08, 0.34, 0.37, "#1E1020")
                ovale(1.08 * s - 0.12, -34.22, 0.1, 0.1, "#FFFFFF")
                courbe(0.44 * s, -34.4, 1.1 * s, -34.75, 1.72 * s, -34.2, ombre, 0.15)
                courbe(0.4 * s, -35.0, 1.1 * s, -35.5, 1.8 * s, -34.9, "#6E3A36", 0.24)
            for k in range(7):
                ovale(
                    -1.5 + 0.5 * k,
                    -35.8 - 0.3 * math.sin(math.pi * k / 6),
                    0.13,
                    0.13,
                    "#FFFFFF",
                )
            courbe(-0.45, -32.7, 0.1, -32.4, 0.65, -32.7, ombre, 0.18)
            remplir(
                trace(
                    (-0.95, -31.95),
                    (0.1, -31.9, 1.15, -31.95),
                    (0.1, -31.0, -0.95, -31.95),
                ),
                "#FFFFFF",
            )
            courbe(-1.0, -31.98, 0.1, -31.0, 1.2, -31.98, "#8E3A46", 0.22)
            courbe(-1.0, -31.98, 0.1, -31.86, 1.2, -31.98, "#8E3A46", 0.2)

    def frise():
        """Corset de perles dinka : rangs serrés et triangles."""
        painter.fillRect(QRectF(0, 93.8, 100, 6.2), QColor("#1E1420"))
        tons = ("#E22028", "#FFE51A", "#00A6E2", "#FFFFFF", "#00914C")
        for j in range(7):
            for i in range(100 if detail else 50):
                pas = 1.0 if detail else 2.0
                x = pas * (i + 0.5)
                k = int(x) % 10
                haut = abs(k - 4.5) - 0.5
                c = (
                    tons[int(x / 10) % 3]
                    if j > haut + 0.6
                    else tons[3] if j > haut - 0.6 else "#1E2A6E"
                )
                if j in (0, 6):
                    c = tons[(3, 0)[i % 2]] if j == 0 else tons[(4, 3)[i % 2]]
                ovale(x, 94.36 + 0.86 * j, 0.42 * pas, 0.4, c)

    def drapeau():
        l, h = 22.6, 11.3
        with cadre_drapeau(l, h):
            u = h / 80
            for y, e, c in (
                (0, 80, "#FFFFFF"),
                (0, 24, "#000000"),
                (28, 24, "#E22028"),
                (56, 24, "#00914C"),
            ):
                painter.fillRect(QRectF(0, y * u, l, e * u), QColor(c))
            remplir(trace((0, 0), (0.433 * l, h / 2), (0, h)), "#00B6F2")
            remplir(etoile(0.145 * l, h / 2, 0.082 * l, 0.382, 5, -90), "#FFE51A")

    # 1.6 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        alea = random.Random(11)
        ciel()
        volee(
            [(41, 24, 0.9), (45, 22, 0.7), (48, 25, 0.8), (84, 24, 0.8), (88, 26, 0.6)],
            "#6E2E5E",
        )
        savane()
        migration()
        nil()
        sol()
        for x, y, h, d in ((34, 66, 26, 5), (96, 68, 30, -4)):
            fumee(x, y, h, alea, d)
        for x, y, e, c, s in (
            (44.4, 67.0, 0.5, "#E8A25E", -1),
            (90.6, 68.0, 0.62, "#C2603E", -1),
            (98.0, 72.6, 0.8, "#FFE2BE", -1),
        ):
            betail_lointain(x, y, e, c, s)
        for x, y, h, p in (
            (1.4, 72, 22, -1.0),
            (4.6, 74, 27, 0.6),
            (15.4, 73, 24, 1.4),
            (18.6, 71, 18, 1.6),
        ):
            papyrus(x, y, h, p, alea)
        bec_en_sabot(9.6, 75.6, 0.88)
        for x, y, h, p in ((0.6, 80, 16, -0.6), (3.6, 81, 13, 0.4)):
            papyrus(x, y, h, p, alea)
        foyer(96.0, 82.0, 1.2)
        fumee(96.0, 81.0, 40, alea, -5)
        taureau(62.4, 89.6, 0.94)
        berger(28.0, 91.0, 0.98)
        assombrir_bords("#3E123E", 90)
        frise()
        drapeau()
    finally:
        painter.restore()
