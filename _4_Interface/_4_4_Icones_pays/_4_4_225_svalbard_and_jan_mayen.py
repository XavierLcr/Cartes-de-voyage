################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.225 – Svalbard et Jan Mayen                                              #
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


def draw_svalbard_and_jan_mayen_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    Il est minuit au Svalbard et le soleil d'avril ne se couche pas. Une ourse polaire
    et ses deux oursons traversent la banquise, devant les maisons multicolores de
    Longyearbyen et l'entrée étincelante de la Réserve mondiale de semences, creusée
    dans le pergélisol. Un morse se repose sur la glace, sous le Beerenberg de Jan Mayen,
    volcan actif coiffé de glaciers. Le panneau avertit : attention aux ours, « valable
    dans tout le Svalbard ». La frise reprend les tricots nordiques.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (56, 37)
    # Lettres du panneau : suite de points sur une grille de 3 colonnes et 3 lignes
    LETTRES = {
        "G": "206854",
        "J": "2863",
        "E": "2034368",
        "L": "068",
        "D": "015760",
        "R": "602538",
        "H": "063528",
        "S": "203586",
        "V": "072",
        "A": "602853",
        "B": "02535860",
    }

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

    # 1.2 -- Ciel de minuit ----------------------------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 56),
            degrade(
                0,
                0,
                0,
                52,
                "#1C2C7E",
                "#4A4CA8",
                "#9A62B8",
                "#EE7E9E",
                "#FFB27E",
                "#FFE2A2",
            ),
        )
        x, y = SOLEIL
        halo(x, y + 4, 56, 26, "#FFD27E", 200)
        rayons(x, y, 22, 74, "#FFF2C2", 34)
        halo(x, y, 17, 17, "#FFF0B2", 235)
        ovale(x, y, 5.4, 5.4, radial(x, y, 5.4, "#FFFFFF", "#FFFBDC", "#FFE68E"))
        for px, py, l, h, c in (
            (34, 12, 17, 0.9, "#FFB2B2"),
            (70, 9, 20, 1.0, "#F29EC2"),
            (84, 17.4, 15, 0.8, "#FFC2A2"),
            (45, 21.4, 13, 0.7, "#FFD2A2"),
            (92, 25, 12, 0.7, "#FFD8B2"),
            (38, 30, 9, 0.5, "#FFE8BE"),
        ):
            remplir(
                trace(
                    (px - l, py),
                    (px - 0.4 * l, py - 1.5 * h, px + 0.3 * l, py - 1.1 * h),
                    (px + 0.8 * l, py - 0.9 * h, px + l, py - 0.1),
                    (px + 0.2 * l, py + 0.7 * h, px - l, py),
                ),
                rgba(c, 165),
            )

    def beerenberg():
        """Volcan de Jan Mayen, ses glaciers et son nuage en lentille."""
        alea = random.Random(2277)
        cone = trace(
            (-3, 53),
            (-3, 43.2),
            (4, 40.6, 9.4, 35.6),
            (13.2, 31.4, 16.6, 27.0),
            (18.0, 25.4),
            (19.4, 26.0),
            (20.6, 25.2),
            (22.4, 26.2),
            (24.4, 25.0),
            (26.0, 26.6),
            (30.0, 32.0, 35.4, 37.6),
            (41.0, 43.4, 50, 47.6),
            (54, 53),
        )
        remplir(
            cone, degrade(2, 26, 44, 50, "#B2A8E2", "#D8C2EA", "#FFD8D2", "#FFEAC2")
        )
        with decoupe(cone):
            for _ in range(nombre(70)):  # langues glaciaires et arêtes
                s = alea.choice((-1, 1))
                t = alea.uniform(0.0, 0.9)
                x0 = 21 + s * (3 + 17 * t) * alea.uniform(0.1, 1)
                y0 = 27 + 20 * t
                l = alea.uniform(2.4, 6.5)
                pente = (x0 - 21) / max(3, y0 - 20) * 0.95
                c = alea.choice(("#8E86CE", "#A28ED2", "#FFFFFF", "#FFF0D8"))
                remplir(
                    trace(
                        (x0, y0),
                        (
                            x0 + pente * l * 0.5 + 0.7,
                            y0 + l * 0.5,
                            x0 + pente * l + 0.3,
                            y0 + l,
                        ),
                        (x0 + pente * l * 0.4 - 0.5, y0 + l * 0.6, x0, y0),
                    ),
                    rgba(c, 120),
                )
            for px, py, l in (
                (3, 49.6, 9),
                (17, 50.4, 12),
                (33, 50.2, 11),
                (45, 50.6, 8),
            ):  # laves sombres du rivage
                remplir(
                    trace(
                        (px - l, 54),
                        (px - 0.6 * l, py - 1.2),
                        (px - 0.2 * l, py - 0.4),
                        (px + 0.1 * l, py - 1.8),
                        (px + 0.5 * l, py - 0.6),
                        (px + l, 54),
                    ),
                    "#5E4A92",
                )
        trait(
            trace(
                (9.4, 35.6),
                (13.2, 31.4, 16.6, 27.0),
                (18.0, 25.4),
                (19.4, 26.0),
                (20.6, 25.2),
                (22.4, 26.2),
                (24.4, 25.0),
                (26.0, 26.6),
                (30.0, 32.0, 35.4, 37.6),
                ferme=False,
            ),
            rgba("#FFF6DC", 210),
            0.26,
        )
        for k in range(7):  # fumerolle
            halo(
                22 + 1.7 * k,
                23.6 - 0.9 * k,
                1.5 + 0.55 * k,
                1.1 + 0.3 * k,
                "#FFE8E2",
                170 - 16 * k,
            )

    def plateau():
        """Montagnes tabulaires striées de neige, au-dessus de la ville."""
        alea = random.Random(78)
        for contour, haut, bas, ton in (
            (
                trace(
                    (64, 53),
                    (68, 43.6),
                    (71.6, 38.4),
                    (74.6, 35.2),
                    (82, 34.4),
                    (88, 34.8),
                    (92, 31.6),
                    (103, 31.0),
                    (103, 53),
                ),
                "#B28EC2",
                "#7E72BE",
                "#FFD8C2",
            ),
            (
                trace(
                    (69, 57),
                    (74.6, 47.6),
                    (79.4, 40.2),
                    (82.4, 37.8),
                    (103, 36.4),
                    (103, 60),
                ),
                "#7E6CB2",
                "#4E52A2",
                "#FFF0E2",
            ),
        ):
            remplir(contour, degrade(70, 34, 98, 58, "#FFD2C2", haut, bas))
            with decoupe(contour):
                r = contour.boundingRect()
                for _ in range(nombre(64)):  # couloirs d'avalanche
                    x = alea.uniform(r.left(), r.right())
                    y = r.top() + alea.uniform(0.02, 0.45) * r.height()
                    l = alea.uniform(4, 12)
                    remplir(
                        trace(
                            (x, y),
                            (x + 0.6, y + 0.4 * l, x + 1.1, y + l),
                            (x - 1.0, y + l),
                            (x - 0.4, y + 0.4 * l, x, y),
                        ),
                        rgba(alea.choice((ton, "#FFFFFF", bas)), 130),
                    )
                for k in range(4):  # strates
                    y = r.top() + 1.4 + 1.7 * k
                    trait(
                        trace(
                            (r.left(), y + 0.6),
                            (82, y - 0.4, 103, y - 0.9),
                            ferme=False,
                        ),
                        rgba(bas, 110),
                        0.3,
                    )

    def reserve_de_semences(x, y, e):
        """Coin de béton et façade de miroirs et de prismes."""
        alea = random.Random(2008)
        with repere(x, y, e):
            halo(0, -8, 17, 15, "#7EFFF0", 190)
            remplir(
                trace((-15, 5), (-9, 0.8, -3, 0.2), (8, 0.4, 20, 2), (20, 6)),
                degrade(0, 0, 0, 5, "#FFFFFF", rgba("#DCD8F8", 0)),
            )
            remplir(
                trace((2.6, 0.6), (2.6, -13.6), (16, -8.6), (16, 1)),
                degrade(2, 0, 15, 0, "#6E78B8", "#4A4E96"),
            )
            remplir(
                trace((-2.6, -14.6), (2.6, -14.6), (16, -9.4), (13, -8.4)),
                degrade(-2, 0, 15, 0, "#C2FFF6", "#5EC2D8", "#5E6EB8"),
            )
            remplir(
                rect(-2.8, -14.8, 5.6, 15.6),
                degrade(-3, 0, 3, 0, "#D2D4EE", "#A8AEDC", "#7E86C2"),
            )
            verre = rect(-2.1, -14.2, 4.2, 6.8)
            remplir(verre, "#2EA8C2")
            with decoupe(verre):
                for i in range(5):
                    for j in range(8):
                        px, py = -2.1 + 0.9 * i, -14.2 + 0.88 * j
                        for pts in (
                            ((px, py), (px + 0.9, py), (px, py + 0.88)),
                            ((px + 0.9, py), (px + 0.9, py + 0.88), (px, py + 0.88)),
                        ):
                            remplir(
                                trace(*pts),
                                alea.choice(
                                    (
                                        "#FFFFFF",
                                        "#C2FFF2",
                                        "#6EF2E2",
                                        "#2EC2D2",
                                        "#8EDCFF",
                                        "#1E8EB2",
                                    )
                                ),
                            )
            remplir(rect(-1.3, -6.2, 2.6, 6.8), "#2A2E62")
            remplir(
                rect(-1.05, -5.9, 2.1, 6.4), degrade(0, -6, 0, 0, "#FFE8A2", "#F2A25E")
            )
            ligne(0, -5.9, 0, 0.4, "#5E4662", 0.24)
            for k, (px, py) in enumerate(
                ((-4.4, -11.4), (4.4, -16.0), (-0.6, -17.0), (-4.0, -6.0))
            ):
                remplir(etoile(px, py, 1.1 - 0.14 * k, 0.16, 4), rgba("#FFFFFF", 230))

    # 1.3 -- Longyearbyen ------------------------------------------------------

    def maison(x, y, l, h, couleur, alea):
        """Maison étroite au toit pointu, à demi enneigée."""
        ombre = mix(couleur, "#3A2A6E", 0.42)
        remplir(
            trace(
                (x + l, y),
                (x + l, y - h),
                (x + 1.34 * l, y - h - 0.2),
                (x + 1.34 * l, y - 0.3),
            ),
            ombre,
        )
        remplir(
            trace(
                (x, y),
                (x, y - h),
                (x + 0.5 * l, y - 1.95 * h),
                (x + l, y - h),
                (x + l, y),
            ),
            degrade(x, 0, x + l, 0, mix(couleur, "#FFFFFF", 0.22), couleur),
        )
        remplir(
            trace(
                (x + 0.5 * l, y - 2.04 * h),
                (x + 0.88 * l, y - 2.0 * h),
                (x + 1.42 * l, y - 0.98 * h),
                (x + 1.04 * l, y - 0.92 * h),
            ),
            degrade(0, y - 2 * h, 0, y - h, "#FFFFFF", "#C6CCF6"),
        )
        trait(
            trace(
                (x - 0.08 * l, y - 0.9 * h),
                (x + 0.5 * l, y - 2.02 * h),
                (x + 1.06 * l, y - 0.92 * h),
                ferme=False,
            ),
            "#FFFFFF",
            0.34,
        )
        for px, py in ((0.18, 0.72), (0.58, 0.72), (0.38, 1.3)):
            remplir(rect(x + px * l, y - py * h, 0.25 * l, 0.32 * h), "#FFFFFF")
            remplir(
                rect(x + (px + 0.03) * l, y - (py - 0.03) * h, 0.19 * l, 0.26 * h),
                alea.choice(("#FFE28E", "#FFD26E", "#5E6EA8")),
            )
        remplir(
            trace(
                (x - 0.12 * l, y + 0.2),
                (x + 0.4 * l, y - 0.26 * h, x + 1.4 * l, y + 0.2),
            ),
            "#FFFFFF",
        )

    def longyearbyen():
        alea = random.Random(1906)
        for d, c in (
            (1.5, rgba("#3EB2D8", 130)),
            (0.8, "#4EC2DE"),
            (0, degrade(0, 53, 0, 66, "#FFF6EE", "#DCD8F8", "#A6B0EA")),
        ):
            remplir(
                trace(
                    (40, 62.4 + d),
                    (46, 57.4, 58, 56.2),
                    (76, 53.4, 103, 53.6),
                    (103, 66.6 + d),
                    (92, 67.4 + d, 84, 66.4 + d),
                    (72, 66.8 + d, 62, 65.2 + d),
                    (50, 64.8 + d, 40, 62.4 + d),
                ),
                c,
            )
        tons = (
            "#E2483E",
            "#F2B23E",
            "#4E9E6E",
            "#3E7EC2",
            "#F27E3E",
            "#8E5AAE",
            "#F2CE5E",
            "#2E9EA8",
            "#D8385A",
        )
        for rang, (y, x0, l, h, n) in enumerate(
            (
                (55.0, 60.4, 2.7, 2.5, 8),
                (57.6, 55.2, 3.5, 3.1, 9),
                (61.0, 50.6, 4.6, 4.1, 9),
            )
        ):
            for k in range(n):
                maison(
                    x0 + k * 1.6 * l,
                    y - 0.09 * k * l,
                    l,
                    h,
                    tons[(3 * k + 5 * rang) % len(tons)],
                    alea,
                )

    # 1.4 -- Mer, glaces et morse ----------------------------------------------

    def mer():
        alea = random.Random(5)
        remplir(
            rect(-1, 50.6, 102, 34),
            degrade(
                0, 50, 0, 80, "#FFC89E", "#C27EB8", "#3E56B2", "#1E3A92", "#122A72"
            ),
        )
        reflets(SOLEIL[0], 51, 60, ("#FFF6C2", "#FFE2A2", "#FFC2A2"), alea, 130, 1.5)
        vagues(53, 82, ("#8EB2F2", "#4E6ECE", "#FFC2B2", "#1A2E7E"), alea, 260)

    def glace(x, y, l, alea, e=1.0):
        """Radeau de glace, tranche turquoise et reflet."""
        n = 9
        haut = [
            (
                x - l + 2 * l * k / n,
                y - 0.32 * e * alea.uniform(0.4, 2.2) * math.sin(math.pi * k / n) - 0.2,
            )
            for k in range(n + 1)
        ]
        bas = [
            (
                x + l - 2 * l * k / n + alea.uniform(-0.3, 0.3),
                y
                + e * (0.5 + 1.0 * math.sin(math.pi * k / n)) * alea.uniform(0.75, 1.1),
            )
            for k in range(n + 1)
        ]
        remplir(
            trace(
                *[(a, b + 1.0 * e) for a, b in haut],
                *[(a, b + 1.7 * e) for a, b in bas]
            ),
            rgba("#3EB2D8", 130),
        )
        remplir(trace(*haut, *[(a, b + 0.8 * e) for a, b in bas]), "#4EC2DE")
        remplir(
            trace(*haut, *bas),
            degrade(x - l, 0, x + l, 0, "#E2E6FF", "#FFFFFF", "#FFEFE0"),
        )

    def iceberg():
        remplir(
            trace(
                (31.6, 58.0),
                (33.0, 53.0),
                (35.6, 50.6),
                (37.2, 46.8),
                (39.4, 48.8),
                (41.0, 47.4),
                (43.6, 53.4),
                (46.4, 55.0),
                (48.2, 58.0),
            ),
            degrade(31, 0, 48, 0, "#7EB2F2", "#C2E6FF", "#FFFFFF", "#FFE6C8"),
        )
        for pts, c in (
            (
                (
                    (37.2, 46.8),
                    (39.4, 48.8),
                    (38.4, 54.0),
                    (35.0, 58.0),
                    (31.6, 58.0),
                    (33.0, 53.0),
                    (35.6, 50.6),
                ),
                rgba("#5E8EE2", 130),
            ),
            (
                ((41.0, 47.4), (42.2, 52.2), (41.2, 58.0), (38.6, 58.0), (39.4, 48.8)),
                rgba("#8EC2FA", 120),
            ),
        ):
            remplir(trace(*pts), c)
        ligne(31.4, 58.1, 48.4, 58.1, rgba("#FFFFFF", 200), 0.3)
        for k in range(5):
            ligne(
                33 + 0.8 * k,
                59.0 + 0.8 * k,
                46.6 - 0.9 * k,
                59.0 + 0.8 * k,
                rgba("#C2E6FF", 130 - 22 * k),
                0.34,
            )

    def morse(x, y, e):
        """Morse accoudé sur la glace, tête dressée."""
        clair, moyen, ombre = "#E2A07E", "#A8665E", "#5E3A5E"
        alea = random.Random(12)
        with repere(x, y, e):
            halo(1, 0.4, 13, 1.4, "#3A4A9E", 170)
            remplir(
                trace(
                    (9.6, -2.6),
                    (13.0, -3.6, 15.0, -1.6),
                    (13.4, -0.8, 15.4, 0.4),
                    (12.0, 0.8, 9.0, 0),
                ),
                ombre,
            )
            corps = trace(
                (-6.6, -10.6),
                (-5.4, -13.4, -2.4, -12.8),
                (0.2, -12.2, 0.4, -9.8),
                (1.4, -8.4, 4.6, -7.2),
                (10.0, -5.4, 12.0, -2.2),
                (12.4, 0.2, 9.0, 0.3),
                (0, 0.6, -5.6, 0.3),
                (-7.8, -1.6, -6.9, -5.2),
                (-7.4, -8.0, -6.6, -10.6),
            )
            remplir(corps, degrade(-6, -12, 9, 2, "#FFC29E", clair, moyen, ombre))
            with decoupe(corps):
                halo(2, 0.6, 12, 2.6, ombre, 210)
                for _ in range(nombre(70)):  # plis de la peau
                    px, py = alea.uniform(-6, 11), alea.uniform(-10, 0)
                    courbe(
                        px,
                        py,
                        px + 0.7,
                        py + 0.5,
                        px + 1.5,
                        py + alea.uniform(-0.2, 0.5),
                        rgba(alea.choice((ombre, "#FFD2B2")), 90),
                        0.18,
                    )
            for px, r in ((-5.6, -14), (1.0, 10)):  # nageoires
                with repere(px, -0.4, 1, r):
                    remplir(
                        trace(
                            (-0.9, -4.4),
                            (-1.8, -1.6, -4.0, -0.2),
                            (-4.6, 0.7, -3.2, 0.9),
                            (0.2, 1.2, 1.6, 0.2),
                            (2.4, -2.6, 1.5, -4.2),
                            (0.4, -5.0, -0.9, -4.4),
                        ),
                        degrade(0, -4.8, 0, 1, moyen, "#8E5260", ombre),
                    )
            remplir(
                trace(
                    (-7.4, -9.2),
                    (-7.8, -6.8, -5.6, -6.4),
                    (-3.4, -5.9, -2.4, -7.6),
                    (-2.2, -9.6, -4.2, -10.3),
                    (-6.4, -10.7, -7.4, -9.2),
                ),
                degrade(-7, -10, -3, -6, "#FFD2AE", clair, moyen),
            )
            for px in (-6.3, -4.1):
                remplir(
                    trace(
                        (px - 0.4, -7.0),
                        (px + 0.36, -6.9),
                        (px + 0.3, -4.0, px - 0.1, -1.6),
                        (px - 0.6, -4.0, px - 0.4, -7.0),
                    ),
                    degrade(0, -7, 0, -1.6, "#FFE8BE", "#FFFFFF"),
                )
            for k in range(8):
                courbe(
                    -6.9 + 0.5 * k,
                    -8.0,
                    -7.2 + 0.54 * k,
                    -7.0,
                    -7.4 + 0.62 * k,
                    -6.0,
                    rgba("#FFF2DC", 220),
                    0.12,
                )
            ovale(-5.7, -9.5, 0.22, 0.16, ombre)
            ovale(-4.6, -9.5, 0.22, 0.16, ombre)
            for px in (-5.7, -3.3):
                ovale(px, -11.2, 0.36, 0.32, "#1E1230")
                ovale(px - 0.1, -11.3, 0.11, 0.1, "#FFFFFF")

    def mergules():
        """Mergules nains, en vol serré au-dessus du fjord."""
        for x, y, e, a in (
            (33, 38.0, 1.0, -8),
            (37.6, 36.4, 0.86, -4),
            (41.0, 39.8, 0.94, -10),
            (45.0, 34.6, 0.72, -6),
            (36.0, 42.6, 0.7, -8),
            (30.0, 34.4, 0.66, -12),
        ):
            with repere(x, y, e, a):
                remplir(
                    trace(
                        (-0.3, -0.3), (-0.6, -2.6, 1.1, -3.6), (1.0, -1.8, 0.8, -0.2)
                    ),
                    "#2A2856",
                )
                remplir(
                    trace(
                        (-1.9, -0.1),
                        (-1.7, -0.9, -0.8, -0.8),
                        (0.6, -0.8, 1.9, 0.1),
                        (0.4, 0.9, -0.8, 0.6),
                        (-1.7, 0.5, -1.9, -0.1),
                    ),
                    "#FFFFFF",
                )
                remplir(
                    trace(
                        (-2.2, -0.1),
                        (-1.7, -0.95, -0.8, -0.85),
                        (0.6, -0.85, 1.9, 0.1),
                        (0.2, 0.0, -1.0, 0.1),
                        (-1.8, 0.4, -2.2, -0.1),
                    ),
                    "#1E1C42",
                )

    # 1.5 -- Banquise ----------------------------------------------------------

    def banquise():
        alea = random.Random(80)
        bord = [
            (-2, 78.6),
            (6, 77.4),
            (13, 78.4),
            (22, 76.6),
            (31, 77.2),
            (40, 75.4),
            (52, 75.8),
            (64, 74.0),
            (76, 74.6),
            (88, 72.8),
            (103, 73.4),
        ]
        remplir(
            trace(*[(a, b + 1.6) for a, b in bord], (103, 101), (-2, 101)), "#3EB6D6"
        )
        remplir(
            trace(*bord, (103, 101), (-2, 101)),
            degrade(0, 74, 0, 95, "#FFEEE2", "#D8D6F8", "#9EACEA", "#7E8EDC"),
        )
        trait(trace(*bord, ferme=False), "#FFFFFF", 0.5)
        for x, y, rx, ry in ((20, 82, 20, 1.8), (76, 80, 22, 1.8), (48, 90, 30, 2.6)):
            halo(x, y, rx, ry, "#FFF6F0", 190)
        for _ in range(nombre(60)):  # sastrugi
            x, y = alea.uniform(0, 100), alea.uniform(77, 95)
            l = alea.uniform(1.4, 5)
            courbe(
                x,
                y,
                x + 0.5 * l,
                y - 0.4,
                x + l,
                y,
                rgba(alea.choice(("#FFFFFF", "#6E7ECE")), 130),
                0.2,
            )
        for k in range(9):  # empreintes de l'ourse
            x, y = 74 + 3.6 * k, 91.4 - 0.9 * k + (0.7 if k % 2 else -0.5)
            ovale(x, y, 1.0, 0.5, rgba("#5E6EC2", 170))

    def panneau(x, y, e):
        """Attention aux ours polaires, « Gjelder hele Svalbard »."""
        with repere(x, y, e, -3):
            halo(1.4, 0.4, 4, 0.8, "#4A5AB2", 180)
            remplir(
                rect(-0.42, -25, 0.84, 25),
                degrade(-0.4, 0, 0.5, 0, "#F2F2FF", "#9EA6D2", "#5E669E"),
            )
            remplir(trace((-8.0, -16.4), (0, -30.4), (8.0, -16.4)), "#F2F4FF")
            triangle = trace((-6.9, -17.0), (0, -29.2), (6.9, -17.0))
            remplir(triangle, "#D8203A")
            remplir(trace((-5.4, -17.9), (0, -27.4), (5.4, -17.9)), "#15131F")
            remplir(
                trace(
                    (-3.5, -21.0),
                    (-3.0, -21.9, -2.2, -21.8),
                    (-1.6, -22.5, -0.6, -22.2),
                    (0.8, -22.7, 2.0, -22.0),
                    (2.9, -21.2, 2.7, -18.5),
                    (1.7, -18.5),
                    (1.6, -19.8),
                    (0.9, -20.2),
                    (0.2, -18.5),
                    (-0.7, -18.5),
                    (-0.5, -20.2),
                    (-1.4, -20.3),
                    (-1.7, -18.5),
                    (-2.6, -18.5),
                    (-2.3, -20.6),
                    (-3.2, -20.4),
                ),
                "#FFFFFF",
            )
            remplir(rect(-6.6, -15.4, 13.2, 3.8), "#F2F4FF")
            remplir(rect(-6.3, -15.1, 12.6, 3.2), "#15131F")
            if detail:
                for k, mots in enumerate(("GJELDER HELE", "SVALBARD")):
                    for i, lettre in enumerate(mots):
                        if lettre in LETTRES:
                            x0, y0 = (
                                -0.45 * len(mots) + 0.9 * i + 0.12,
                                -14.75 + 1.42 * k,
                            )
                            trait(
                                trace(
                                    *[
                                        (
                                            x0 + 0.6 * (int(c) % 3) / 2,
                                            y0 + 1.05 * (int(c) // 3) / 2,
                                        )
                                        for c in LETTRES[lettre]
                                    ],
                                    ferme=False
                                ),
                                "#FFFFFF",
                                0.17,
                            )
            remplir(
                trace((-5.8, -15.4), (-3, -16.1, 0, -15.6), (3, -16.2, 6.4, -15.4)),
                "#FFFFFF",
            )

    # 1.6 -- Ourse et oursons --------------------------------------------------

    def ourse(x, y, e, alea, sens=1, cote_tete=0):
        clair, creme, lilas, ombre = "#FFFCEE", "#FBE6C6", "#C6B8DE", "#7E7AC2"
        with repere(x, y, e, 0, sens):
            halo(1, 0.3, 28, 2.0, "#3A4AA8", 200)

            def patte(contour, degrad, griffes):
                remplir(contour, degrad)
                for gx, gy in griffes:
                    courbe(
                        gx,
                        gy - 0.5,
                        gx - 0.5,
                        gy - 0.4,
                        gx - 0.6,
                        gy + 0.1,
                        "#2A2244",
                        0.34,
                    )

            loin = degrade(0, -16, 0, 0, "#A89ED6", "#8E8ACC", "#7276BE")
            patte(
                trace(
                    (-17.5, -15),
                    (-19.4, -10, -22.0, -6.0),
                    (-24.4, -4.0, -25.6, -2.6),
                    (-26.0, -0.6, -24.0, -0.5),
                    (-20.6, -0.2, -18.4, -0.9),
                    (-16.6, -4, -14.0, -7.0),
                    (-10, -11, -8, -15),
                ),
                loin,
                ((-25.0, -0.8), (-24.0, -0.5), (-22.8, -0.4)),
            )
            patte(
                trace(
                    (8, -14),
                    (12.0, -9.4, 15.4, -6.8),
                    (16.6, -4.4, 15.4, -2.6),
                    (13.6, -1.6, 13.8, -0.7),
                    (17.0, -0.3, 20.4, -0.9),
                    (21.6, -4.0, 21.2, -7.0),
                    (21.4, -11, 20, -17),
                ),
                loin,
                ((13.8, -0.9), (14.8, -0.7)),
            )
            for ox, oy, rx in ((-22.2, -24.4, 1.25),):  # oreille éloignée
                ovale(ox, oy, rx, rx, "#E2CDD2")
                ovale(ox, oy + 0.15, 0.7, 0.75, "#8E6E92")
            corps = trace(
                (-30.0, -17.8),
                (-29.7, -19.4, -28.0, -19.9),
                (-25.8, -20.5, -24.6, -22.2),
                (-23.0, -24.6, -20.2, -24.7),
                (-15.0, -24.6, -10.0, -26.0),
                (-5.0, -27.7, 0, -26.5),
                (5, -26.0, 10, -27.5),
                (17.8, -28.8, 20.9, -22.8),
                (22.6, -18.4, 21.0, -12.0),
                (18, -9.8, 12, -11.0),
                (4, -9.0, -4, -8.0),
                (-10, -7.4, -14.0, -10.6),
                (-17.0, -12.8, -19.6, -14.2),
                (-23.0, -13.8, -27.0, -14.9),
                (-30.0, -15.4, -30.0, -17.8),
            )
            remplir(corps, degrade(4, -30, -4, -6, clair, clair, creme, lilas, ombre))
            with decoupe(corps):
                halo(-1, -7, 22, 5.0, ombre, 200)
                halo(-15.0, -12.0, 6, 4, ombre, 170)
                halo(2.4, -15, 5, 8, lilas, 170)
                halo(-25.6, -14.6, 5, 1.8, lilas, 190)
                halo(-15.6, -19.6, 3.4, 5.6, lilas, 120)
                halo(12, -26, 13, 4.4, "#FFF0B2", 230)
                halo(-6, -26.4, 9, 3.4, "#FFF6D2", 220)
                for _ in range(nombre(330)):  # poil long, ton sur ton
                    px, py = alea.uniform(-19, 21), alea.uniform(-27, -8)
                    l = alea.uniform(1.0, 2.3)
                    courbe(
                        px,
                        py,
                        px + 0.8 * l,
                        py + 0.2 * l,
                        px + 1.2 * l,
                        py + 0.8 * l,
                        rgba(
                            alea.choice(("#FFFFFF", "#FFF2D2", "#E2CEDA", "#C2B2DA")),
                            100,
                        ),
                        0.17,
                    )
            for k in range(34):  # ventre frangé
                px = -8 + 0.66 * k
                py = -8.4 - 0.085 * (px + 4) - 0.4 * math.sin(0.5 * k)
                courbe(
                    px,
                    py - 0.6,
                    px + 0.4,
                    py + 0.3,
                    px + 1.0,
                    py + 0.5 + 0.3 * (k % 3),
                    rgba("#928CCA", 210),
                    0.36,
                )
            # Pattes proches
            pres = degrade(
                0, -21, 0, 0, rgba(creme, 0), "#F8E6D0", "#EAD8E2", "#B8ACDC"
            )
            for zone, bord, griffes in (
                (
                    trace(
                        (-14.6, -21),
                        (-14.6, -15, -13.0, -10),
                        (-11.8, -6.4, -12.6, -3.6),
                        (-15.4, -2.8, -15.8, -1.0),
                        (-15.6, 0.4, -12.4, 0.4),
                        (-8.0, 0.4, -6.6, -0.4),
                        (-6.0, -3.6, -5.6, -6.6),
                        (-3.6, -12, -2.6, -21),
                    ),
                    (-6.0, -3.6, -4.6, -9),
                    ((-15.2, 0.0), (-14.0, 0.3), (-12.6, 0.4)),
                ),
                (
                    trace(
                        (4.6, -21),
                        (3.4, -14.4, 6.6, -10.8),
                        (9.4, -8.0, 9.4, -3.8),
                        (6.2, -2.8, 6.0, -1.0),
                        (6.2, 0.4, 9.2, 0.4),
                        (13.8, 0.5, 15.4, -0.3),
                        (15.8, -4, 16.6, -6.6),
                        (20.8, -12, 21.6, -21),
                    ),
                    (15.8, -3.8, 18.4, -9),
                    ((6.6, 0.0), (7.8, 0.3), (9.2, 0.4)),
                ),
            ):
                patte(zone, pres, griffes)
                with decoupe(zone):
                    halo(*bord[:2], 2.4, 7, "#8E86CC", 130)
                    halo(*bord[2:], 2.4, 8, "#8E86CC", 90)
                    halo(zone.boundingRect().left() + 3.6, -9, 2.6, 8, "#FFF8E6", 170)
                    for _ in range(nombre(60)):
                        px, py = alea.uniform(-15, 21), alea.uniform(-19, -2)
                        courbe(
                            px,
                            py,
                            px + 0.4,
                            py + 0.8,
                            px + 0.3,
                            py + 1.7,
                            rgba(alea.choice(("#FFFFFF", "#B8ACDA")), 110),
                            0.17,
                        )
            # Tête : oreille, œil, truffe
            remplir(
                trace(
                    (-20.6, -23.8),
                    (-20.6, -26.3, -18.8, -26.2),
                    (-16.9, -26.0, -17.0, -23.4),
                    (-18.8, -22.6, -20.6, -23.8),
                ),
                degrade(-20, -26, -17, -23, "#FFFFFF", clair, "#EAD8DE"),
            )
            remplir(
                trace(
                    (-19.9, -23.9),
                    (-19.8, -25.5, -18.8, -25.4),
                    (-17.7, -25.2, -17.8, -23.8),
                    (-18.8, -23.3, -19.9, -23.9),
                ),
                "#C296A6",
            )
            ovale(-25.0, -19.3, 0.6, 0.52, "#1E162E")
            ovale(-25.2, -19.5, 0.2, 0.17, "#FFFFFF")
            courbe(-26.0, -19.7, -25.0, -20.4, -24.0, -19.7, rgba("#8E7EAE", 190), 0.24)
            remplir(
                trace(
                    (-30.4, -18.0),
                    (-30.3, -19.2, -29.0, -19.2),
                    (-27.9, -18.9, -28.3, -17.9),
                    (-29.4, -17.1, -30.4, -18.0),
                ),
                "#1E162E",
            )
            ovale(-29.6, -18.7, 0.34, 0.18, rgba("#C2BEE2", 200))
            courbe(-29.4, -17.3, -29.2, -16.4, -27.6, -16.1, "#5E4E7A", 0.26)
            courbe(-27.6, -16.1, -26.2, -15.8, -24.8, -16.4, "#5E4E7A", 0.26)

    def frise():
        """Tricot nordique : ours, étoiles à huit branches et points."""
        bleu, blanc, rouge = "#1E2E7E", "#FFF8EE", "#E23A4E"
        remplir(rect(0, 94.2, 100, 5.8), bleu)
        remplir(rect(0, 93.8, 100, 0.7), blanc)
        ours = (
            "..#######.",
            "###########",
            "##########.",
            "..########.",
            "..##..##.",
            "..##..##.",
        )
        rose = (
            "#..#..#",
            ".#.#.#.",
            "..###..",
            "#######",
            "..###..",
            ".#.#.#.",
            "#..#..#",
        )
        p = 0.56
        for k in range(9):
            x = 0.9 + 11.6 * k
            for motif, dx, dy, c in ((ours, 0, 95.6, blanc), (rose, 7.0, 95.35, rouge)):
                for j, rang in enumerate(motif):
                    for i, m in enumerate(rang):
                        if m == "#":
                            painter.fillRect(
                                QRectF(x + dx + p * i, dy + p * j, p * 0.96, p * 0.96),
                                QColor(c),
                            )
        if detail:
            for k in range(90):
                painter.fillRect(
                    QRectF(0.2 + 1.12 * k, 94.65, 0.5, 0.36), QColor("#8EB2F2")
                )
                painter.fillRect(
                    QRectF(0.2 + 1.12 * k, 99.4, 0.5, 0.36), QColor("#8EB2F2")
                )

    def drapeau():
        """Drapeau norvégien, seul officiel dans les deux territoires."""
        l, h = 21.0, 15.3
        with cadre_drapeau(l, h):
            painter.fillRect(QRectF(0, 0, l, h), QColor("#BA0C2F"))
            u = h / 16
            for c, a, b in (("#FFFFFF", 6, 4), ("#00205B", 7, 2)):
                painter.fillRect(QRectF(a * u, 0, b * u, h), QColor(c))
                painter.fillRect(QRectF(0, a * u, l, b * u), QColor(c))

    # 1.7 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        alea = random.Random(16)
        ciel()
        beerenberg()
        plateau()
        mer()
        iceberg()
        reserve_de_semences(84.6, 47.6, 0.86)
        longyearbyen()
        for x, y, l, e in (
            (6, 60.6, 5, 0.6),
            (25, 63.0, 4, 0.6),
            (48, 66.2, 5, 0.7),
            (3, 71.6, 6, 0.9),
            (36, 71.2, 5, 0.8),
            (92, 70.0, 7, 0.8),
        ):
            glace(x, y, l, alea, e)
        glace(20, 67.6, 13.5, alea, 1.3)
        morse(18.6, 67.2, 0.86)
        mergules()
        banquise()
        panneau(8.6, 91.4, 0.92)
        ourse(80.6, 86.4, 0.36, random.Random(2))
        ourse(56.4, 90.8, 0.98, random.Random(1))
        ourse(27.6, 92.6, 0.4, random.Random(3))
        assombrir_bords("#1A1E5E", 80)
        frise()
        drapeau()
    finally:
        painter.restore()
