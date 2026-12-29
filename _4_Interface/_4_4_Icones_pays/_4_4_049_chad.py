################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.049 – Tchad                                                              #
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


def draw_chad_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    Bienvenue à l'école de natation du Sahara ! La vache kouri, race du lac Tchad et excellente
    nageuse, porte d'énormes cornes renflées et légères, dont on dit qu'elles lui servent de
    flotteurs. Elle fait donc le bateau de secours, avec un fennec maître-nageur sur la tête,
    pendant qu'un cabri plonge du haut d'une corne et qu'un dromadaire, brassards et bouée canard,
    n'ose pas mettre le pied à l'eau. Le bassin est l'un des lacs d'Ounianga, posés en plein
    désert ; derrière se dresse l'arche d'Aloba, haute de cent vingt mètres. Frise inspirée des
    peintures rupestres de l'Ennedi.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))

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

    # 1.2 -- Dunes, lacs et arche ----------------------------------------------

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
            degrade(0, 0, 0, 56, "#1E72C6", "#5EB6E6", "#D2EEE2", "#FFE2AE"),
        )
        halo(34, 14, 34, 24, "#FFFBE2", 230)
        ovale(34, 14, 4.6, 4.6, "#FFFFF2")

    def dunes():
        """Mer de sable et lacs d'Ounianga, bleus et verts."""
        alea = random.Random(8)
        for pts, c1, c2 in (
            (
                (
                    (-3, 40.0),
                    (10, 34.0, 20, 38.0),
                    (30, 42.4, 42, 39.4),
                    (60, 36.0, 104, 42.0),
                ),
                "#FFCE8E",
                "#F2A262",
            ),
            (
                (
                    (-3, 47.0),
                    (14, 43.0, 26, 46.4),
                    (40, 49.0, 60, 45.0),
                    (80, 43.0, 104, 47.0),
                ),
                "#FFBE76",
                "#E28A4A",
            ),
        ):
            p = trace(*pts, (104, 64), (-3, 64))
            remplir(p, degrade(0, 34, 0, 60, c1, c2))
            trait(trace(*pts, ferme=False), "#FFE6BE", 0.4)
            with decoupe(p):
                for _ in range(nombre(50)):
                    x, y = alea.uniform(-2, 102), alea.uniform(37, 60)
                    courbe(
                        x, y, x + 4, y - 0.8, x + 8, y + 0.2, rgba("#C26A3A", 60), 0.24
                    )
        for x, y, l, h, c in (
            (12.0, 50.6, 17.0, 1.5, "#1E7EC2"),
            (40.0, 48.6, 9.0, 1.0, "#2E9E8E"),
        ):  # lacs lointains
            ovale(x, y + 0.5, l + 1.4, h + 0.5, "#6EA24E")
            ovale(x, y, l, h, degrade(0, y - h, 0, y + h, mix(c, "#FFFFFF", 0.4), c))
            for _ in range(nombre(2 * l)):
                u = x + alea.uniform(-l, l)
                ligne(
                    u,
                    y + h + 0.6,
                    u + alea.uniform(-0.3, 0.3),
                    y + h - 1.0,
                    "#3E7E46",
                    0.3,
                )
        remplir(
            trace(
                (-3, 56.0),
                (6, 52.0, 18, 55.0),
                (32, 58.0, 48, 56.0),
                (50, 66),
                (-3, 70),
            ),
            degrade(0, 52, 0, 66, "#FFC27E", "#E28E4E"),
        )
        for x, h, hx, g in ((4.0, 41.6, 2.4, 3), (8.6, 44.0, 10.0, 6)):
            palmier(x, 54.4, hx, h, 0.46, g, ("#2E6E46", "#5E9E4E", "#C2DE7E"))

    def arche():
        """L'arche d'Aloba, grès rouge."""
        alea = random.Random(17)
        dehors = [
            (45, 64),
            (46.4, 52),
            (45.6, 42),
            (48.4, 33),
            (50.4, 26),
            (57, 21),
            (64, 18.6),
            (71, 14.6),
            (80, 15.6),
            (87, 13.8),
            (94, 18.4),
            (99, 20),
            (104, 26),
            (104, 64),
        ]
        dedans = [
            (60.4, 64),
            (59.4, 54),
            (61.4, 44),
            (62.4, 36.4),
            (67.0, 30.4),
            (74.0, 27.6),
            (81.0, 30.0),
            (85.6, 36.0),
            (88.0, 46),
            (86.8, 55),
            (88.6, 64),
        ]
        p = trace(*lisser(dehors, 4))
        p.addPath(trace(*lisser(dedans, 4)))
        p.setFillRule(Qt.FillRule.OddEvenFill)
        remplir(p, degrade(46, 14, 102, 60, "#F2A66E", "#D2724A", "#A24A3E", "#7E3640"))
        with decoupe(p):
            for k in range(15):  # strates
                y = 15 + 3.4 * k
                pts = [
                    (
                        x,
                        y
                        + 1.2 * math.sin(0.09 * x + 0.7 * k)
                        + alea.uniform(-0.3, 0.3),
                    )
                    for x in range(43, 106, 3)
                ]
                trait(
                    trace(*pts, ferme=False),
                    rgba("#6E2A36" if k % 2 else "#FFC68E", 110),
                    alea.uniform(0.3, 0.7),
                )
            for _ in range(nombre(34)):  # fissures verticales
                x, y = alea.uniform(45, 103), alea.uniform(16, 58)
                ligne(
                    x,
                    y,
                    x + alea.uniform(-1.4, 1.4),
                    y + alea.uniform(4, 13),
                    rgba(alea.choice(("#5E2432", "#FFBE86")), 90),
                    alea.uniform(0.2, 0.5),
                )
        trait(trace(*lisser(dedans, 4), ferme=False), rgba("#5E2432", 200), 0.9)
        trait(trace(*lisser(dehors[:-1], 4), ferme=False), rgba("#FFDCAE", 200), 0.5)
        halo(74, 62, 30, 5, "#FFE2B2", 130)

    def lac():
        alea = random.Random(6)
        remplir(
            trace(
                (-3, 64.0),
                (20, 60.0, 46, 60.6),
                (76, 59.0, 104, 60.4),
                (104, 95),
                (-3, 95),
            ),
            degrade(0, 60, 0, 92, "#4EC6DE", "#1E86CE", "#1656A6", "#123E86"),
        )
        for _ in range(nombre(90)):  # roseaux
            x = alea.uniform(20, 103)
            y = 61.6 - 1.0 * math.sin(math.pi * (x - 20) / 84)
            courbe(
                x,
                y,
                x + 0.2,
                y - 1.6,
                x + alea.uniform(-0.8, 0.8),
                y - alea.uniform(1.6, 3.6),
                alea.choice(("#3E8E46", "#6EB24E", "#2E6E46")),
                0.4,
            )
        vagues(64, 92, ("#FFFFFF", "#8EE2F2", "#0E3E7E"), alea, 260)
        reflets(34, 63, 80, ("#FFFFF2", "#FFE2A2"), alea, 60, 1.0)

    # 1.3 -- La vache kouri et ses passagers -----------------------------------

    def corne(s):
        """Corne renflée comme une bouée, pointe sombre."""
        axe = lisser(
            [
                (50 + 3.0 * s, 57.0),
                (50 + 11.0 * s, 54.6),
                (50 + 20.0 * s, 47.0),
                (50 + 24.6 * s, 36.0),
                (50 + 24.0 * s, 25.4),
            ],
            12,
        )
        p = ruban(axe, (3.4, 6.2, 6.6, 4.2, 0.5))
        g = degrade(50 + 4 * s, 58, 50 + 28 * s, 30, "#FFF2DA", "#EED2AE", "#C29A7E")
        remplir(p, g)
        with decoupe(p):
            n = len(axe)
            for i in range(2, n - 2, 3):  # anneaux
                (xa, ya), (xb, yb) = axe[i - 1], axe[i + 1]
                d = math.hypot(xb - xa, yb - ya) or 1
                nx, ny = -(yb - ya) / d, (xb - xa) / d
                x, y = axe[i]
                courbe(
                    x - 7 * nx,
                    y - 7 * ny,
                    x + 1.6 * (xb - xa) / d,
                    y + 1.6 * (yb - ya) / d,
                    x + 7 * nx,
                    y + 7 * ny,
                    rgba("#A27A66", 130),
                    0.3,
                )
            remplir(ruban(axe[n - 14 :], (4.6, 3.0, 1.0)), rgba("#5E3E42", 210))
            halo(50 + 15 * s - 3, 47.6, 5, 4, "#FFFFFF", 190)

    def vache():
        """Blanche, tranquille, un brin de roseau aux lèvres."""
        halo(50, 80, 32, 6, "#0E2E66", 150)
        dos = trace(
            (30.0, 79.0),
            (32.0, 68.0, 42.0, 66.6),
            (50.0, 61.0, 58.0, 66.6),
            (72.0, 68.6, 76.0, 79.0),
            (52.0, 83.0, 30.0, 79.0),
        )
        remplir(dos, degrade(0, 62, 0, 82, "#FFFFFF", "#F2E2D6", "#C2AEB6"))
        for s in (-1, 1):  # oreilles
            with repere(50 + 6.6 * s, 61.4, 1.0, 16 * s, s):
                remplir(
                    trace((0, -1.6), (5.0, -3.4, 9.6, 0.4), (5.0, 4.0, 0, 1.6)),
                    "#F2E2D6",
                )
                remplir(
                    trace((1.4, -0.8), (5.0, -1.8, 7.8, 0.5), (4.6, 2.4, 1.4, 1.0)),
                    "#F2B6AE",
                )
        corne(1)
        corne(-1)
        tete = trace(
            (42.6, 58.6),
            (43.0, 53.0, 50.0, 52.6),
            (57.0, 53.0, 57.4, 58.6),
            (57.4, 66.0, 55.6, 72.0),
            (55.0, 77.4, 50.0, 77.6),
            (45.0, 77.4, 44.4, 72.0),
            (42.6, 66.0, 42.6, 58.6),
        )
        remplir(tete, degrade(42, 0, 58, 0, "#FFFFFF", "#FFF9F0", "#DECCCA"))
        remplir(
            trace(
                (44.0, 73.4),
                (44.0, 69.0, 50.0, 69.0),
                (56.0, 69.0, 56.0, 73.4),
                (55.6, 78.6, 50.0, 78.6),
                (44.4, 78.6, 44.0, 73.4),
            ),
            radial(48.6, 71, 8, "#FFD6CE", "#EEAEA6", "#CE8A8A"),
        )
        for s in (-1, 1):
            ovale(50 + 2.4 * s, 72.4, 0.9, 0.66, "#7E3E4A")
            ovale(50 + 4.3 * s, 62.6, 2.0, 2.2, "#FFFFFF")
            ovale(50 + 4.1 * s, 62.9, 1.2, 1.5, "#2A1A2A")
            ovale(50 + 4.1 * s + 0.4, 62.3, 0.42, 0.46, "#FFFFFF")
            for k in range(3):
                courbe(
                    50 + (5.6 + 0.3 * k) * s,
                    61.4 + 0.6 * k,
                    50 + (6.6 + 0.3 * k) * s,
                    60.8 + 0.7 * k,
                    50 + (7.2 + 0.3 * k) * s,
                    60.2 + 0.9 * k,
                    "#5E4A56",
                    0.26,
                )
        courbe(46.2, 75.6, 50.0, 77.6, 53.8, 75.6, "#7E3E4A", 0.44)
        for k in range(4):  # roseaux mâchonnés
            courbe(
                53.0,
                76.0,
                57.0 + 0.8 * k,
                76.6 - 1.0 * k,
                60.0 + 1.0 * k,
                73.6 - 1.7 * k,
                ("#3E9E4E", "#7EC25E")[k % 2],
                0.6,
            )
        trait(
            trace((28, 79.6), (40, 82.4, 52, 82.4), (66, 82.6, 78, 79.6), ferme=False),
            rgba("#FFFFFF", 230),
            0.7,
        )
        for l in (33, 40):
            trait(
                trace(
                    (52 - l, 81.0),
                    (52 - 0.6 * l, 86.4, 52 + 0.6 * l, 86.4, 52 + l, 81.0),
                    ferme=False,
                ),
                rgba("#FFFFFF", 140),
                0.4,
            )

    def fennec():
        """Maître-nageur : casquette rouge, sifflet, grandes oreilles."""
        with repere(50.0, 53.6):
            remplir(
                trace(
                    (2.0, -1.0),
                    (8.0, 0.4, 9.0, -5.4),
                    (9.4, -8.6, 7.0, -9.4),
                    (6.6, -5.0, 2.6, -4.6),
                ),
                "#F2B26E",
            )
            ovale(7.6, -8.8, 1.2, 1.4, "#5E3A32")
            remplir(
                trace(
                    (-4.0, 0.6),
                    (-4.6, -5.6, -2.4, -9.6),
                    (2.4, -9.6),
                    (4.6, -5.6, 4.0, 0.6),
                ),
                degrade(-4, 0, 4, 0, "#FFD6A2", "#F2B26E"),
            )
            remplir(
                trace((-3.4, 0.6), (-3.6, -3.0), (3.6, -3.0), (3.4, 0.6)), "#E2303E"
            )
            for s in (-1, 1):
                membre(
                    [(1.4 * s, -6.6), (2.2 * s, -3.4), (1.6 * s, -0.4)],
                    (1.1, 0.9, 0.8),
                    "#F9C48A",
                )
                with repere(2.6 * s, -15.4, 1.0, 20 * s, s):  # oreilles immenses
                    remplir(
                        trace(
                            (-1.8, 0.8), (-2.6, -6.0, 0.6, -11.6), (4.4, -6.4, 2.4, 0.8)
                        ),
                        "#F2B26E",
                    )
                    remplir(
                        trace(
                            (-1.0, 0.4), (-1.4, -5.0, 0.6, -9.6), (3.0, -5.4, 1.6, 0.4)
                        ),
                        "#FFE6DA",
                    )
            remplir(
                trace(
                    (-5.2, -13.4),
                    (-5.0, -18.0, 0, -18.0),
                    (5.0, -18.0, 5.2, -13.4),
                    (3.0, -10.4, 0, -8.6),
                    (-3.0, -10.4, -5.2, -13.4),
                ),
                radial(-1, -15.6, 7, "#FFE2B6", "#F9C48A", "#E2A262"),
            )
            remplir(
                trace(
                    (-3.4, -11.6),
                    (0, -12.6, 3.4, -11.6),
                    (1.6, -9.6, 0, -8.6),
                    (-1.6, -9.6, -3.4, -11.6),
                ),
                "#FFFAF0",
            )
            ovale(0, -10.8, 0.9, 0.7, "#2A1A22")
            for s in (-1, 1):
                ovale(2.2 * s, -13.6, 1.2, 1.35, "#FFFFFF")
                ovale(2.2 * s + 0.3, -13.4, 0.72, 0.92, "#2A161E")
                ovale(2.2 * s + 0.56, -13.9, 0.24, 0.26, "#FFFFFF")
            remplir(
                trace(
                    (-3.6, -15.8),
                    (-3.6, -19.6, 0, -19.8),
                    (3.6, -19.6, 3.6, -15.8),
                    (0, -17.0, -3.6, -15.8),
                ),
                "#E2303E",
            )
            remplir(
                trace(
                    (-3.8, -15.6),
                    (0, -17.0, 3.8, -15.6),
                    (3.0, -14.8, 0, -15.6),
                    (-3.0, -14.8, -3.8, -15.6),
                ),
                "#B21E32",
            )
            ovale(0, -18.0, 1.3, 1.3, "#FFFFFF")
            ovale(0, -18.0, 0.56, 0.56, "#E2303E")
            for a in range(45, 360, 90):
                u, v = math.cos(math.radians(a)), math.sin(math.radians(a))
                ligne(
                    0.7 * u, -18.0 + 0.7 * v, 1.15 * u, -18.0 + 1.15 * v, "#E2303E", 0.5
                )
            # Sifflet
            courbe(-2.0, -8.0, 0.0, -5.6, 1.6, -9.0, "#1E5EB2", 0.3)
            ovale(2.2, -9.2, 1.0, 0.9, "#FFD23E")
            remplir(rect(0.6, -10.0, 1.8, 0.8), "#FFD23E")
            for a in (-20, 8, 36):
                u, v = math.cos(math.radians(a)), math.sin(math.radians(a))
                ligne(
                    4.6 + 1.0 * u,
                    -9.0 + 1.4 * v,
                    4.6 + 2.8 * u,
                    -9.0 + 3.4 * v,
                    "#FFFFFF",
                    0.4,
                )

    def cabri():
        """Plongeon du haut de la corne, lunettes de piscine."""
        p = trace((80.6, 23.6), (85.0, 13.0, 90.4, 26.0), ferme=False)
        for k in range(9):
            q = p.pointAtPercent(k / 9)
            ovale(q.x(), q.y(), 0.3, 0.3, "#FFFFFF")
        with repere(91.0, 39.0, 0.94, 72):
            for u, v, w in (
                (-5.0, 1.8, 1),
                (-3.6, 2.2, 0),
                (4.0, 2.0, 1),
                (5.4, 1.4, 0),
            ):
                membre(
                    [
                        (u, v),
                        (u - 1.6 * (1 if u < 0 else -1), v + 3.0),
                        (u - 4.4 * (1 if u < 0 else -1), v + 3.6),
                    ],
                    (1.3, 0.9, 0.7),
                    "#C2B2A6" if w else "#EEE2D6",
                )
            remplir(
                trace(
                    (-7.0, 0.0),
                    (-7.0, -4.4, 0, -4.0),
                    (6.0, -4.4, 7.4, -1.6),
                    (7.0, 3.4, 0, 3.2),
                    (-6.4, 3.6, -7.0, 0.0),
                ),
                degrade(0, -4, 0, 4, "#FFFFFF", "#D2C2B6"),
            )
            ovale(-2.0, -1.4, 2.4, 1.6, "#A26A4E")
            remplir(trace((-6.6, -2.4), (-9.0, -4.6), (-7.6, -1.0)), "#FFFFFF")
            membre([(6.0, -1.0), (9.4, -2.6)], (2.4, 1.9), "#F6ECE2")
            for k in (0, 1):
                courbe(
                    9.6 + 0.8 * k,
                    -4.6,
                    7.4 + 0.8 * k,
                    -8.0,
                    4.6 + 0.8 * k,
                    -7.4,
                    "#7E6256",
                    0.8,
                )
            remplir(
                trace((8.0, -3.6), (5.0, -3.0, 3.6, -1.2), (6.4, -1.0, 8.4, -2.0)),
                "#C29A86",
            )
            remplir(
                trace(
                    (7.6, -3.2),
                    (9.0, -6.2, 12.0, -5.0),
                    (15.6, -3.0, 15.8, -1.4),
                    (14.6, 0.6, 11.0, 0.0),
                    (8.0, 0.0, 7.6, -3.2),
                ),
                degrade(8, 0, 16, 0, "#FFFFFF", "#EEDACE"),
            )
            ovale(11.2, -3.2, 1.5, 1.4, "#1E5EB2")
            ovale(11.2, -3.2, 1.1, 1.0, "#A6E6FF")
            ovale(11.5, -3.1, 0.5, 0.62, "#1E1A2E")
            ligne(9.8, -3.6, 7.8, -3.0, "#1E5EB2", 0.6)
            ovale(15.0, -1.6, 0.5, 0.4, "#5E3A3E")
            courbe(12.6, -0.7, 14.0, -0.2, 15.0, -0.7, "#5E3A3E", 0.3)
            remplir(
                trace((11.4, 0.0), (11.0, 2.6, 12.0, 3.4), (12.8, 1.6, 12.6, 0.0)),
                "#E2D2C6",
            )
        for k in (-1, 0, 1):  # vitesse
            ligne(
                91.0 + 2.0 * k,
                23.6 - abs(k),
                91.2 + 2.0 * k,
                29.0 - abs(k),
                rgba("#FFFFFF", 220),
                0.36,
            )

    # 1.4 -- Le dromadaire frileux ---------------------------------------------

    def rive():
        p = trace((-3, 74.0), (10, 72.6, 22, 77.0), (32, 82.0, 36, 95), (-3, 95))
        trait(
            trace((-3, 73.4), (10, 72.0, 22.6, 76.4), (33, 81.6, 37, 95), ferme=False),
            rgba("#FFFFFF", 220),
            1.0,
        )
        remplir(p, degrade(0, 73, 0, 93, "#FFDCA2", "#F2AE66", "#D28A4E"))
        with decoupe(p):
            alea = random.Random(4)
            for _ in range(nombre(70)):
                ovale(
                    alea.uniform(-1, 36),
                    alea.uniform(75, 93),
                    alea.uniform(0.1, 0.4),
                    0.12,
                    alea.choice(("#FFF2CE", "#C27A42")),
                )

    def dromadaire():
        clair, moyen, sombre = "#EEB676", "#C2824A", "#8E5636"
        with repere(10.6, 88.2, 0.94):
            halo(-1, 0.2, 13, 1.4, "#8E4E2E", 160)
            for x, dx in ((-8.0, -0.6), (4.0, -1.0)):
                membre(
                    [(x, -17.0), (x + dx, -9.0), (x + 0.4, 0.0)],
                    (2.4, 1.3, 1.1),
                    sombre,
                )
            membre(
                [(-10.0, -19.0), (-10.8, -9.0), (-10.2, 0.0)], (2.8, 1.4, 1.2), moyen
            )
            membre([(6.0, -18.0), (12.4, -12.0), (17.4, -4.0)], (2.6, 1.4, 1.1), moyen)
            ovale(17.8, -3.2, 1.8, 1.0, sombre)
            for x in (-10.0, 4.4):
                ovale(x, 0.0, 1.9, 0.9, sombre)
            corps = trace(
                (-13.4, -20.0),
                (-13.6, -26.0, -7.0, -26.4),
                (-4.6, -34.6, -0.6, -34.4),
                (3.0, -33.6, 5.0, -26.6),
                (9.0, -26.0, 9.4, -21.0),
                (8.6, -15.4, 0, -15.0),
                (-12.0, -14.4, -13.4, -20.0),
            )
            remplir(corps, radial(-1, -30, 20, clair, moyen, sombre))
            courbe(-13.2, -21.0, -16.0, -18.0, -14.6, -12.6, moyen, 0.8)
            ovale(-14.6, -12.0, 0.8, 1.4, "#7E4E36")
            for k in range(7):  # toison de la bosse
                courbe(
                    -3.6 + 1.0 * k,
                    -33.0 + 0.4 * abs(k - 3),
                    -3.4 + 1.0 * k,
                    -30.6,
                    -4.0 + 1.1 * k,
                    -29.0,
                    "#A26A42",
                    0.5,
                )
            cou = trace(
                (3.4, -24.6),
                (7.0, -17.0, 13.0, -21.6),
                (17.0, -27.0, 15.4, -37.0),
                (11.4, -37.6),
                (11.6, -29.0, 9.4, -26.6),
                (6.6, -26.6, 3.4, -24.6),
            )
            remplir(cou, degrade(6, 0, 16, 0, moyen, clair))
            # Bouée canard
            trait(
                trace((7.4, -27.6), (13.6, -29.0, 17.0, -24.6), ferme=False),
                "#F2AE1E",
                3.4,
            )
            trait(
                trace((7.0, -26.4), (11.4, -22.0, 17.2, -23.8), ferme=False),
                "#FFD23E",
                3.6,
            )
            courbe(8.0, -26.0, 11.6, -22.8, 16.0, -24.2, "#FFF2B2", 0.7)
            ovale(
                20.0,
                -28.4,
                2.7,
                2.6,
                radial(19, -29.6, 4, "#FFF2A2", "#FFD23E", "#F2AE1E"),
            )
            remplir(
                trace(
                    (22.0, -29.4),
                    (25.2, -28.6, 25.4, -27.6),
                    (23.6, -27.0, 21.8, -27.2),
                ),
                "#F2702E",
            )
            ovale(20.8, -29.2, 0.5, 0.6, "#1E1A2E")
            # Brassards
            for x, y, a in ((9.6, -14.6, 44), (-10.6, -12.6, 0)):
                with repere(x, y, 1.0, a):
                    remplir(
                        trace(
                            (-2.6, -2.0),
                            (0, -2.8, 2.6, -2.0),
                            (3.4, 0, 2.6, 2.0),
                            (0, 2.8, -2.6, 2.0),
                            (-3.4, 0, -2.6, -2.0),
                        ),
                        degrade(-3, 0, 3, 0, "#FF9E5E", "#FF6E2E", "#D24E1E"),
                    )
                    courbe(-1.8, -1.2, -0.6, -1.8, 0.6, -1.4, "#FFE2CE", 0.5)
            # Tête inquiète
            remplir(
                trace(
                    (10.6, -38.0),
                    (10.4, -43.4, 15.0, -43.4),
                    (19.0, -43.0, 22.4, -40.0),
                    (24.6, -37.6, 22.6, -35.8),
                    (19.0, -34.4, 15.0, -35.6),
                    (11.0, -35.4, 10.6, -38.0),
                ),
                radial(14, -42, 11, clair, "#EEC07E", moyen),
            )
            for dx in (0.0, 2.4):
                remplir(
                    trace(
                        (11.4 + dx, -42.4),
                        (10.6 + dx, -46.0, 12.4 + dx, -46.2),
                        (13.6 + dx, -44.6, 13.4 + dx, -42.6),
                    ),
                    moyen,
                )
            for x, q in ((15.0, 1.7), (18.4, 1.5)):
                ovale(x, -41.4, q, 1.1 * q, "#FFFFFF")
                ovale(x + 0.7, -40.6, 0.5 * q, 0.62 * q, "#2A1A22")
                ligne(
                    x - 1.6,
                    -44.2 + 0.6 * (x > 16),
                    x + 0.8,
                    -44.8 + 1.2 * (x > 16),
                    "#7E4E36",
                    0.5,
                )
            ovale(21.6, -38.8, 0.5, 0.4, "#7E4E36")
            trait(
                trace(
                    (15.6, -36.6),
                    (17.0, -37.6, 18.0, -36.8),
                    (19.2, -36.0, 20.4, -37.0),
                    (21.4, -37.6, 22.6, -36.8),
                    ferme=False,
                ),
                "#7E3E36",
                0.46,
            )
            for u, v in ((9.0, -44.0), (8.0, -40.6)):
                remplir(
                    trace(
                        (u, v - 1.4), (u + 1.0, v, u, v + 0.8), (u - 1.0, v, u, v - 1.4)
                    ),
                    "#8EDEFF",
                )
        for l in (2.6, 4.6):  # orteil dans l'eau
            trait(
                trace(
                    (27.6 - l, 85.6),
                    (27.6, 85.6 + 0.5 * l, 27.6 + l, 85.6),
                    ferme=False,
                ),
                rgba("#FFFFFF", 230),
                0.4,
            )

    # 1.5 -- Frise et drapeau --------------------------------------------------

    def frise():
        """Bœufs à longues cornes, comme sur les parois de l'Ennedi."""
        painter.fillRect(QRectF(-1, 92.9, 102, 8), QColor("#F2C692"))
        alea = random.Random(11)
        for _ in range(nombre(90)):
            ovale(
                alea.uniform(0, 100),
                alea.uniform(93.4, 99.8),
                alea.uniform(0.2, 0.9),
                0.14,
                rgba("#C2824E", 120),
            )
        for k in range(9):
            c = ("#A23A2A", "#6E2A2A")[k % 2]
            with repere(12.6 * k, 97.0, 0.86):
                remplir(
                    trace(
                        (-4.4, -1.6),
                        (-1.0, -2.6, 2.6, -1.8),
                        (4.8, -2.2),
                        (5.6, -0.8),
                        (3.6, 0.0),
                        (2.4, 0.9),
                        (-3.8, 0.7),
                    ),
                    c,
                )
                for u in (-3.6, -2.6, 1.6, 2.4):
                    ligne(u, 0.4, u - 0.2, 2.6, c, 0.5)
                trait(trace((4.2, -2.0), (3.2, -4.0, 4.6, -4.8), ferme=False), c, 0.5)
                trait(trace((4.8, -2.0), (6.8, -3.0, 6.4, -4.8), ferme=False), c, 0.5)
                courbe(-4.2, -1.4, -5.4, -0.4, -5.0, 1.2, c, 0.34)
                ovale(-1.0, -0.8, 1.1, 0.6, "#FFF2DE")
            with repere(12.6 * k + 6.6, 97.0, 0.86):
                ovale(0, -3.2, 0.6, 0.6, c)
                ligne(0, -2.6, 0, 0.2, c, 0.8)
                for s in (-1, 1):
                    ligne(0, -2.0, 1.5 * s, -3.0 + 1.2 * (s > 0), c, 0.4)
                    ligne(0, 0, 0.9 * s, 2.6, c, 0.46)
        ligne(-1, 92.9, 101, 92.9, "#8E3A2A", 0.7)

    def drapeau():
        h = 12.4
        l = 1.5 * h
        with cadre_drapeau(l, h):
            for k, c in enumerate(("#002664", "#FECB00", "#C60C30")):
                remplir(rect(k * l / 3, 0, l / 3 + 0.02, h), c)

    # 1.6 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        dunes()
        arche()
        lac()
        with repere(6.0, 0.0):
            vache()
            fennec()
        cabri()
        rive()
        dromadaire()
        assombrir_bords("#3E1E2E", 40)
        frise()
        drapeau()
    finally:
        painter.restore()
