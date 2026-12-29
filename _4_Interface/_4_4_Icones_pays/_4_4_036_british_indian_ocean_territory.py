################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.036 – Territoire britannique de l'océan Indien                           #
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


def draw_british_indian_ocean_territory_icon(
    painter: QPainter, centre: QPointF, taille: float
):
    """
    L'école du lagon, dans l'archipel des Chagos. Le professeur est le corail-cerveau Ctenella
    chagius, qu'on ne trouve pratiquement qu'ici ; ses élèves forment un banc de poissons, bien
    assis sur des bancs. Au premier rang, le poisson-clown des Chagos, lui aussi propre à
    l'archipel, lève la nageoire pendant que le chirurgien à poitrine blanche s'endort. La tortue
    imbriquée arrive en retard, cartable sur le dos. Au-dessus, îlots à cocotiers et fou à pieds
    rouges au couchant. Souveraineté disputée entre le Royaume-Uni et Maurice : pas de drapeau.
    Frise en palmes tressées.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (43.0, 17.0)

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

    def assombrir_bords(couleur, alpha, x=52, y=46):
        bords = QRadialGradient(QPointF(x, y), 78)
        bords.setColorAt(0.6, rgba(couleur, 0))
        bords.setColorAt(1.0, rgba(couleur, alpha))
        painter.fillRect(QRectF(0, 0, 100, 100), QBrush(bords))

    # 1.2 -- Le ciel et la surface ---------------------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 30),
            degrade(0, 0, 0, 25, "#5E3E9E", "#C2529E", "#FF8E72", "#FFD27E"),
        )
        x, y = SOLEIL
        rayons(x, y, 18, 90, "#FFE8A2", 40)
        halo(x, y, 24, 18, "#FFF2B2", 235)
        ovale(x, y, 5.6, 5.6, "#FFFBE2")
        for cx, cy, l in (
            (18.0, 6.0, 15.0),
            (66.0, 5.0, 17.0),
            (82.0, 11.0, 12.0),
            (30.0, 11.0, 9.0),
        ):
            halo(cx, cy, l, 1.3, "#FFB28E", 230)
            halo(cx + 0.2 * l, cy - 0.6, 0.6 * l, 0.8, "#FFE8C2", 220)

    def ilots():
        alea = random.Random(5)
        for x, l, palmes in (
            (
                8.0,
                19.0,
                (
                    (3.0, 1.0, 9.0, 0.7, 1),
                    (8.0, 11.0, 6.6, 0.86, 2),
                    (14.0, 19.0, 11.4, 0.62, 3),
                ),
            ),
            (
                92.0,
                17.0,
                (
                    (86.0, 81.0, 11.0, 0.62, 4),
                    (91.0, 89.0, 6.0, 0.88, 5),
                    (97.0, 100.0, 9.6, 0.7, 6),
                ),
            ),
        ):
            for px, hx, hy, e, g in palmes:
                palmier(
                    px,
                    23.6,
                    hx,
                    hy,
                    e,
                    g,
                    ("#1E6E5E", "#2E8E62", "#0E5A5A"),
                    ("#4E2E4A", "#A2625E"),
                    "#FFC27E",
                )
            feuillu(x, 22.6, 0.62 * l, 1.8, "#1E5E5A", "#2E8E62", "#FFC27E", alea, 0.8)
            remplir(
                trace(
                    (x - l, 25.4),
                    (x - 0.6 * l, 22.8, x, 22.8),
                    (x + 0.6 * l, 22.8, x + l, 25.4),
                ),
                degrade(0, 22.8, 0, 25.4, "#FFF2D2", "#F2C2A2"),
            )

    def fou():
        """Fou à pieds rouges en vol, vers la gauche."""
        with repere(66.0, 13.0, 0.92):
            remplir(
                trace((1.0, -0.6), (5.0, -6.0, 11.4, -7.6), (9.0, -3.0, 4.0, 1.0)),
                degrade(1, 0, 11, 0, "#E2D2EA", "#5E4A6E"),
            )
            remplir(
                trace(
                    (-5.4, -0.8),
                    (-3.0, -2.6, 0.6, -1.6),
                    (4.0, -0.6, 8.0, 1.8),
                    (3.0, 2.6, -1.0, 1.8),
                    (-4.6, 1.4, -5.4, -0.8),
                ),
                degrade(0, -2, 0, 2.4, "#FFFFFF", "#F2E2F2"),
            )
            remplir(
                trace((-1.4, -0.8), (-3.0, -6.6, 1.4, -11.4), (2.6, -6.0, 3.0, -0.4)),
                degrade(0, -11, 0, 0, "#4E3E62", "#FFFFFF", "#FFFFFF"),
            )
            remplir(trace((-5.0, -1.4), (-8.4, 0.2), (-4.8, 0.2)), "#7EB2EA")
            ovale(-4.0, -0.9, 0.34, 0.36, "#1E1422")
            for d in (0, 0.9):
                remplir(
                    trace(
                        (3.4 + d, 1.4), (5.6 + d, 1.6), (6.0 + d, 2.8), (4.2 + d, 2.4)
                    ),
                    "#F2384E",
                )

    def mer():
        painter.fillRect(
            QRectF(-1, 24.4, 102, 70),
            degrade(
                0, 24, 0, 94, "#8EF2E2", "#2EC6D2", "#1E8EC2", "#3E5EB2", "#4E3E92"
            ),
        )
        for x, l, dx in (
            (14.0, 5.0, -10.0),
            (30.0, 7.0, -5.0),
            (47.0, 9.0, 0.0),
            (64.0, 6.0, 6.0),
            (80.0, 7.0, 12.0),
        ):
            remplir(
                trace(
                    (x, 25), (x + l, 25), (x + 2.2 * l + dx, 84), (x - 0.8 * l + dx, 84)
                ),
                degrade(0, 25, 0, 84, rgba("#FFFBD2", 96), rgba("#FFFBD2", 0)),
            )
        bord = [(-2 + 4 * k, 24.8 + (0.55 if k % 2 else -0.55)) for k in range(28)]
        axe = lisser(bord, 5)
        remplir(
            trace(*axe, (106, 28.4), (-2, 28.4)),
            degrade(0, 24, 0, 28.4, rgba("#FFFFFF", 200), rgba("#FFFFFF", 0)),
        )
        trait(trace(*axe, ferme=False), "#FFFFFF", 0.7)
        trait(
            trace(*[(x, y + 0.9) for x, y in axe], ferme=False),
            rgba("#FFC28E", 200),
            0.4,
        )

    def fond():
        remplir(
            trace(
                *lisser(
                    [
                        (-2, 74.0),
                        (12, 71.0),
                        (28, 73.0),
                        (44, 71.4),
                        (60, 74.0),
                        (80, 71.0),
                        (102, 74.0),
                    ],
                    6,
                ),
                (102, 96),
                (-2, 96)
            ),
            degrade(0, 70, 0, 94, "#8ED2DE", "#C2DEDA", "#FFEAC8"),
        )
        alea = random.Random(16)
        for _ in range(nombre(90)):
            x, y = alea.uniform(0, 100), alea.uniform(76, 92.6)
            ovale(
                x,
                y,
                alea.uniform(0.3, 1.1),
                0.2,
                rgba(alea.choice(("#FFFFFF", "#C29EA2", "#7EAEBE")), 150),
            )
        # Récif du fond
        for x, y, h, c, g in (
            (2.0, 72.0, 12.0, "#C25EA2", 1),
            (57.6, 73.0, 9.0, "#F2726E", 2),
            (98.4, 76.0, 16.0, "#8E5EC2", 3),
            (36.0, 72.6, 6.4, "#F2A25E", 4),
        ):
            tirage = random.Random(g)
            for k in range(7):
                a = -90 + 19 * (k - 3) + tirage.uniform(-6, 6)
                l = h * tirage.uniform(0.7, 1.05)
                x2, y2 = x + l * math.cos(math.radians(a)), y + l * math.sin(
                    math.radians(a)
                )
                xm, ym = x + 0.5 * l * math.cos(
                    math.radians(a - 9)
                ), y + 0.5 * l * math.sin(math.radians(a - 9))
                for e, t in ((1.5, mix(c, "#2E1E62", 0.35)), (0.9, c)):
                    courbe(x, y, xm, ym, x2, y2, t, e)
                    ligne(
                        xm,
                        ym,
                        xm + 0.3 * l * math.cos(math.radians(a + 38)),
                        ym + 0.3 * l * math.sin(math.radians(a + 38)),
                        t,
                        0.8 * e,
                    )
                ovale(x2, y2, 0.7, 0.7, mix(c, "#FFFFFF", 0.5))

    def bulles(liste):
        for x, y, r in liste:
            ovale(x, y, r, r, rgba("#FFFFFF", 70))
            painter.setBrush(Qt.BrushStyle.NoBrush)
            rond = QPainterPath()
            rond.addEllipse(QPointF(x, y), r, r)
            trait(rond, rgba("#FFFFFF", 220), 0.24)
            ovale(x - 0.35 * r, y - 0.4 * r, 0.26 * r, 0.2 * r, "#FFFFFF")

    # 1.3 -- Le tableau noir ---------------------------------------------------

    def petit_poisson(x, y, e):
        craie = "#FFFFFF"
        trait(
            trace(
                (x + 2.6 * e, y),
                (x + 0.6 * e, y - 2.2 * e, x - 1.6 * e, y),
                (x - 3.2 * e, y + 1.5 * e),
                (x - 3.2 * e, y - 1.5 * e),
                (x - 1.6 * e, y),
                (x + 0.6 * e, y + 2.2 * e, x + 2.6 * e, y),
            ),
            craie,
            0.44,
        )
        ovale(x + 1.4 * e, y - 0.4 * e, 0.3, 0.3, craie)

    def tableau():
        """Un poisson plus un poisson égalent deux poissons. Origine au centre."""
        for s in (-1, 1):
            ligne(8.0 * s, 6, 11.4 * s, 26, "#6E3E4A", 1.4)
            ligne(8.0 * s, 6, 11.4 * s, 26, "#C2866A", 0.7)
        remplir(rect(-15.0, -9.6, 30.0, 19.2), "#6E3E4A")
        remplir(
            rect(-14.6, -9.2, 29.2, 18.4), degrade(0, -9, 0, 9, "#E2AE82", "#B2745E")
        )
        remplir(
            rect(-13.2, -7.8, 26.4, 15.6), degrade(-13, -8, 13, 8, "#1E6E62", "#0E4A52")
        )
        halo(-5, -4, 11, 5, "#FFFFFF", 34)
        petit_poisson(-9.8, -2.4, 0.84)
        petit_poisson(-0.4, -2.4, 0.84)
        petit_poisson(9.0, -4.6, 0.86)
        petit_poisson(9.0, 0.4, 0.86)
        ligne(-6.3, -2.4, -4.3, -2.4, "#FFE28E", 0.5)
        ligne(-5.3, -3.4, -5.3, -1.4, "#FFE28E", 0.5)
        for d in (-0.6, 0.6):
            ligne(2.6, -2.4 + d, 4.8, -2.4 + d, "#FFE28E", 0.5)
        trait(
            trace(
                (-11.0, 4.6), (-7.0, 3.0, -3.0, 4.8), (1.0, 6.2, 4.0, 4.4), ferme=False
            ),
            rgba("#FFFFFF", 90),
            0.4,
        )
        remplir(rect(-9.0, 7.4, 18.0, 1.4), "#F2C69A")
        for x, c in ((-4.0, "#FFFFFF"), (-1.0, "#FFB2C2"), (3.6, "#FFE28E")):
            remplir(rect(x, 6.7, 1.9, 0.8), c)

    # 1.4 -- Le professeur -----------------------------------------------------

    def sillons(rx, ry, vide):
        """Labyrinthe du corail-cerveau : chemins qui serpentent sans se croiser."""
        alea = random.Random(27)
        pas, ecart = 0.7, 1.3
        cases, chemins = {}, []

        def libre(x, y, moi):
            i, j = int(x // ecart), int(y // ecart)
            for a in (i - 1, i, i + 1):
                for b in (j - 1, j, j + 1):
                    for px, py, qui in cases.get((a, b), ()):
                        if qui != moi and (px - x) ** 2 + (py - y) ** 2 < ecart * ecart:
                            return False
            return True

        def permis(x, y, moi):
            dehors = (x / rx) ** 2 + (y / ry) ** 2 > 0.98 or (
                (x - vide[0]) / vide[2]
            ) ** 2 + ((y - vide[1]) / vide[3]) ** 2 < 1
            return not dehors and libre(x, y, moi)

        for n in range(700 if detail else 90):
            x, y = alea.uniform(-rx, rx), alea.uniform(-ry, 0.86 * ry)
            a, courbure = alea.uniform(0, 6.28), alea.choice((-1, 1)) * 0.34
            chemin = []
            for k in range(22):
                if not permis(x, y, n):
                    break
                chemin.append((x, y))
                cases.setdefault((int(x // ecart), int(y // ecart)), []).append(
                    (x, y, n)
                )
                if k % 5 == 4:
                    courbure = -courbure * alea.uniform(0.8, 1.3)
                for d in (
                    courbure,
                    -courbure,
                    3 * courbure,
                    -3 * courbure,
                ):  # contourne les voisins
                    xs, ys = x + pas * math.cos(a + d), y + pas * math.sin(a + d)
                    if permis(xs, ys, n):
                        break
                a, x, y = a + d, xs, ys
            if len(chemin) > 2:
                chemins.append(chemin)
        lot = QPainterPath()
        for chemin in chemins:
            lot.moveTo(*chemin[0])
            for p in chemin[1:]:
                lot.lineTo(*p)
        return lot

    def professeur():
        """Corail-cerveau à lunettes, coiffé d'un mortier. Origine au centre du dôme."""
        ovale(0, 16.6, 19.0, 2.6, rgba("#2E2A72", 110))
        dome = trace(
            (-16.0, 15.0),
            (-19.6, 6.0, -18.0, -3.0),
            (-15.0, -17.4, 0, -17.8),
            (15.0, -17.4, 18.0, -3.0),
            (19.6, 6.0, 16.0, 15.0),
            (0, 18.6, -16.0, 15.0),
        )
        remplir(dome, radial(-6, -8, 29, "#FFD2C2", "#F2A29E", "#D2728E", "#8E4A82"))
        with decoupe(dome):
            vide = (-3.4, 0.8, 11.6, 8.2)
            lot = sillons(18.6, 18.0, vide)
            painter.save()
            painter.translate(0.18, 0.3)
            trait(lot, rgba("#FFF2EA", 170), 0.5)
            painter.restore()
            trait(lot, "#B2527A", 0.5)
            courbe(-0.4, -18, 2.0, -12, -1.0, -7.4, "#8E3662", 0.9)
        # Lunettes
        for x in (-8.6, 1.6):
            ovale(x, -0.8, 4.5, 4.5, "#3E2A5E")
            ovale(x, -0.8, 3.8, 3.8, "#FFFFFF")
            ovale(x - 0.9, -0.4, 2.0, 2.15, "#2E8E8E")
            ovale(x - 1.0, -0.4, 1.15, 1.3, "#1E1422")
            ovale(x - 1.5, -1.1, 0.5, 0.52, "#FFFFFF")
            with decoupe(rect(x - 4, -5, 8, 2.7)):
                ovale(x, -0.8, 3.9, 3.9, "#F2A29E")
            ligne(x - 3.6, -2.3, x + 3.6, -2.3, "#8E3662", 0.5)
            courbe(x - 2.8, -6.2, x, -7.8, x + 2.8, -6.4, "#8E3662", 1.0)
        courbe(-4.2, -1.0, -3.5, -1.9, -2.8, -1.0, "#3E2A5E", 0.8)
        courbe(6.0, -1.4, 10.0, -2.6, 13.4, -1.0, "#3E2A5E", 0.6)
        # Sourire
        remplir(
            trace(
                (-8.0, 5.6),
                (-3.4, 7.2, 1.2, 5.6),
                (0.4, 10.0, -3.4, 10.0),
                (-7.2, 10.0, -8.0, 5.6),
            ),
            "#7E2A52",
        )
        with decoupe(
            trace(
                (-8.0, 5.6),
                (-3.4, 7.2, 1.2, 5.6),
                (0.4, 10.0, -3.4, 10.0),
                (-7.2, 10.0, -8.0, 5.6),
            )
        ):
            ovale(-3.0, 10.0, 3.0, 1.9, "#FF8E9E")
            remplir(
                trace((-8, 5), (2, 5), (1.0, 6.4), (-3.4, 7.7, -7.8, 6.4)), "#FFFFFF"
            )
        for x in (-13.0, 6.4):
            ovale(x, 4.6, 2.0, 1.2, rgba("#FF6E8E", 120))
        # Mortier
        with repere(1.0, -17.4, 1, 6):
            remplir(
                trace(
                    (-7.4, 2.6),
                    (-7.0, -1.6),
                    (7.0, -1.6),
                    (7.4, 2.6),
                    (0, 0.2, -7.4, 2.6),
                ),
                degrade(-7, 0, 7, 0, "#2E2A62", "#5E56A2", "#2E2A62"),
            )
            remplir(
                trace((-13.0, -2.8), (0, -6.6), (13.0, -2.8), (0, 1.0)),
                degrade(0, -6, 0, 1, "#5E56A2", "#3E3682"),
            )
            trait(
                trace((-13.0, -2.8), (0, 1.0), (13.0, -2.8), ferme=False),
                "#8E86D2",
                0.4,
            )
            courbe(0, -2.8, -8.0, -3.6, -9.6, 3.2, "#FFD24E", 0.6)
            ovale(0, -2.9, 1.0, 0.6, "#FFD24E")
            remplir(
                trace((-10.4, 2.6), (-8.8, 2.6), (-8.2, 7.0), (-11.2, 7.0)), "#FFC23E"
            )

    # 1.5 -- Les élèves --------------------------------------------------------

    def poisson(x, y, e, motif, humeur, angle=0.0):
        """Élève de profil, tourné vers la droite ; motif = robe de l'espèce."""
        fiches = {
            "clown": (4.3, "#FF9E3E", "#F2662E", "#FFC24E", "#FFC24E"),
            "chirurgien": (4.9, "#5EA8F2", "#2E66D2", "#FFD23E", "#FFFFFF"),
            "papillon": (5.4, "#FFE87E", "#FFC21E", "#FFD23E", "#FFC21E"),
            "bagnard": (4.7, "#F2F6D2", "#C2D29E", "#E2EABE", "#E2EABE"),
            "empereur": (5.2, "#4E6EDA", "#2E3E9E", "#FFC24E", "#4E9EE2"),
            "coffre": (4.9, "#FFF0A2", "#F2C22E", "#FFE28E", "#FFE28E"),
        }
        h, vif, fonce, dorsale, queue = fiches[motif]
        noir = "#1E1A32"
        with repere(x, y, e, angle):
            remplir(
                trace(
                    (-6.6, 0),
                    (-9.0, -1.4, -11.4, -4.2),
                    (-10.2, 0, -11.4, 4.2),
                    (-9.0, 1.4, -6.6, 0),
                ),
                degrade(-11, 0, -6, 0, mix(queue, "#FFFFFF", 0.3), queue),
            )
            remplir(
                trace(
                    (-6.0, -1.6),
                    (-5.4, -h - 1.8, 0.4, -h - 1.7),
                    (3.4, -h - 0.6, 4.4, -2.6),
                ),
                degrade(0, -h - 2, 0, -2, mix(dorsale, "#FFFFFF", 0.35), dorsale),
            )
            remplir(
                trace((-5.6, 1.6), (-4.8, h + 1.7, -0.6, h + 1.3), (0.6, h, 1.4, 2.6)),
                dorsale if motif != "chirurgien" else "#FFFFFF",
            )
            corps = trace(
                (8.0, 0.4),
                (6.0, -h * 1.02, 0.4, -h),
                (-4.6, -h * 0.92, -7.4, -0.9),
                (-7.4, 0.9),
                (-4.6, h * 0.92, 0.4, h),
                (6.0, h * 1.02, 8.0, 0.4),
            )
            remplir(corps, degrade(0, -h, 0, h, vif, fonce))
            with decoupe(corps):
                if motif == "clown":
                    for a, l in ((2.0, 2.2), (-3.0, 1.9)):
                        remplir(
                            trace(
                                (a - 0.4, -6),
                                (a + 1.5, 0, a - 0.4, 6),
                                (a + l + 0.4, 6),
                                (a + l + 1.9, 0, a + l + 0.4, -6),
                            ),
                            noir,
                        )
                        remplir(
                            trace(
                                (a, -6),
                                (a + 1.9, 0, a, 6),
                                (a + l, 6),
                                (a + l + 1.5, 0, a + l, -6),
                            ),
                            "#FFFFFF",
                        )
                elif motif == "chirurgien":
                    remplir(trace((3.4, -6), (2.0, 0, 3.6, 6), (9, 6), (9, -6)), noir)
                    remplir(
                        trace((3.0, 2.4), (5.4, 1.4, 9, 2.4), (9, 6), (2.6, 6)),
                        "#FFFFFF",
                    )
                elif motif == "papillon":
                    remplir(
                        trace((4.0, -6), (3.2, 0, 4.0, 6), (6.6, 6), (5.8, 0, 6.6, -6)),
                        noir,
                    )
                    for k in range(6):
                        courbe(
                            -6.0 + 1.6 * k,
                            -5.4,
                            -4.6 + 1.6 * k,
                            0,
                            -6.0 + 1.6 * k,
                            5.4,
                            rgba("#E2722E", 190),
                            0.36,
                        )
                    remplir(rect(-8, -2, 1.5, 4), noir)
                elif motif == "bagnard":
                    for k in range(5):
                        remplir(
                            trace(
                                (-5.4 + 2.5 * k, -6),
                                (-4.6 + 2.5 * k, 0, -5.4 + 2.5 * k, 6),
                                (-4.5 + 2.5 * k, 6),
                                (-3.8 + 2.5 * k, 0, -4.5 + 2.5 * k, -6),
                            ),
                            noir,
                        )
                elif motif == "empereur":
                    for k in range(8):
                        ligne(-7, -5.2 + 1.5 * k, 3.4, -6.0 + 1.5 * k, "#FFD24E", 0.6)
                    remplir(
                        trace((3.0, -6), (2.0, 0, 3.0, 6), (9, 6), (9, -6)), "#8ED2F2"
                    )
                    remplir(
                        trace((4.2, -6), (3.6, 0, 4.2, 6), (6.6, 6), (6.0, 0, 6.6, -6)),
                        noir,
                    )
                else:
                    for px, py in (
                        (-4.6, -1.4),
                        (-3.0, 1.4),
                        (-1.6, -2.8),
                        (-0.4, 0.4),
                        (0.8, 3.0),
                        (1.6, -1.4),
                        (-2.0, 3.6),
                        (-5.0, 1.8),
                        (1.2, -4.0),
                    ):
                        ovale(px, py, 0.56, 0.56, noir)
                painter.fillRect(
                    QRectF(-9, -h, 18, 2 * h),
                    degrade(
                        0,
                        -h,
                        0,
                        h,
                        rgba("#FFFFFF", 70),
                        rgba("#FFFFFF", 0),
                        rgba("#2E1E62", 70),
                    ),
                )
            # Nageoire pectorale
            if humeur == "moi":
                remplir(
                    trace(
                        (0.4, 0.4),
                        (-1.4, -5.0, 1.2, -9.6),
                        (3.0, -10.4, 3.6, -8.8),
                        (4.0, -4.6, 2.4, 0.6),
                    ),
                    degrade(0, -10, 0, 0, "#FFE28E", "#FFB23E"),
                )
                for d in (0.6, 1.4, 2.2):
                    ligne(d + 0.4, -0.8, d + 0.6, -8.2, rgba("#C2521E", 170), 0.22)
            else:
                remplir(
                    trace((1.0, 0.6), (-2.6, 0.4, -3.4, 3.0), (-1.0, 3.6, 1.4, 2.2)),
                    mix(dorsale, "#FFFFFF", 0.25),
                )
            # Œil et bouche
            if humeur == "dort":
                courbe(4.0, -0.8, 5.2, 0.3, 6.4, -0.8, "#FFFFFF", 0.5)
                ovale(7.6, 1.4, 0.44, 0.36, noir)
            else:
                ovale(5.0, -1.2, 1.7, 1.75, noir)
                ovale(5.0, -1.2, 1.45, 1.5, "#FFFFFF")
                ovale(5.5, -1.5, 0.8, 0.9, noir)
                ovale(5.8, -1.9, 0.3, 0.32, "#FFFFFF")
                if humeur == "moi":
                    remplir(
                        trace(
                            (5.4, 1.4),
                            (6.8, 1.4, 7.7, 1.0),
                            (7.4, 3.0, 6.2, 3.0),
                            (5.4, 2.8, 5.4, 1.4),
                        ),
                        "#7E1E32",
                    )
                elif humeur == "gene":
                    courbe(6.0, 2.0, 6.8, 1.4, 7.5, 1.8, noir, 0.36)
                    ovale(3.0, 1.2, 1.2, 0.7, rgba("#FF5E6E", 150))
                else:
                    courbe(5.6, 1.4, 6.6, 2.4, 7.6, 1.2, noir, 0.36)
            if humeur == "studieux":
                rond = QPainterPath()
                rond.addEllipse(QPointF(5.0, -1.2), 2.2, 2.2)
                trait(rond, "#E2344E", 0.5)
                ligne(2.8, -1.4, 0.6, -2.0, "#E2344E", 0.5)

    def banc(x1, x2, y, e):
        """Planche de bois flotté sur deux pieds de corail."""
        for x in (x1 + 5 * e, x2 - 5 * e):
            remplir(
                trace(
                    (x - 1.6 * e, y),
                    (x + 1.6 * e, y),
                    (x + 2.2 * e, y + 5.6 * e),
                    (x - 2.2 * e, y + 5.6 * e),
                ),
                degrade(x - 2 * e, 0, x + 2 * e, 0, "#F2B2A2", "#A2627E"),
            )
        planche = QPainterPath()
        planche.addRoundedRect(
            QRectF(x1, y - 1.0 * e, x2 - x1, 2.4 * e), 1.0 * e, 1.0 * e
        )
        remplir(
            planche, degrade(0, y - e, 0, y + 1.4 * e, "#F2CE9E", "#C2865E", "#7E4A4E")
        )
        for k in range(4):
            x = x1 + (0.12 + 0.24 * k) * (x2 - x1)
            ligne(
                x,
                y + 0.2 * e,
                x + 0.12 * (x2 - x1),
                y + 0.1 * e,
                rgba("#6E3E42", 150),
                0.24 * e,
            )

    # 1.6 -- La retardataire ---------------------------------------------------

    def tortue():
        """Tortue imbriquée pressée, cartable sangle au dos. Nage vers la droite."""
        peau, tache = "#F2D29E", "#6E4A3E"

        def nageoire(points):
            contour = trace(points[0], *points[1:])
            remplir(contour, degrade(0, -6, 0, 10, "#E2B27E", peau))
            with decoupe(contour):
                alea = random.Random(len(points) + int(points[0][0]))
                z = contour.boundingRect()
                for _ in range(nombre(26)):
                    ovale(
                        alea.uniform(z.left(), z.right()),
                        alea.uniform(z.top(), z.bottom()),
                        0.8,
                        0.6,
                        tache,
                    )
            trait(contour, rgba(tache, 200), 0.24)

        nageoire([(6.0, -2.0), (9.0, -9.0, 5.0, -14.6), (1.6, -10.0, 1.0, -3.0)])
        nageoire([(-9.0, 1.0), (-14.0, 0.0, -16.6, 3.4), (-13.0, 5.4, -8.4, 3.6)])
        # Tête
        tete = trace(
            (8.0, -2.4),
            (11.0, -5.6, 14.6, -4.8),
            (18.4, -3.8, 18.8, -1.0),
            (18.6, 0.6, 16.6, 0.4),
            (13.0, 2.0, 8.0, 2.4),
        )
        remplir(tete, degrade(0, -5, 0, 2, "#E2B27E", "#FFE8C2"))
        with decoupe(tete):
            for px, py in (
                (11.0, -3.6),
                (13.0, -4.4),
                (10.0, -1.6),
                (12.2, -2.2),
                (15.6, -4.2),
                (9.6, 0.4),
            ):
                ovale(px, py, 0.95, 0.72, tache)
        ovale(15.2, -2.4, 1.5, 1.6, "#FFFFFF")
        ovale(15.8, -2.3, 0.8, 0.95, "#1E1422")
        ovale(16.0, -2.7, 0.26, 0.28, "#FFFFFF")
        courbe(13.6, -4.4, 14.8, -5.4, 16.2, -4.9, tache, 0.44)
        remplir(
            trace((15.4, 0.2), (17.0, -0.2, 18.3, 0.0), (17.6, 1.7, 16.4, 1.6)),
            "#7E1E32",
        )
        # Carapace
        dos = trace(
            (-11.0, 1.4),
            (-9.0, -7.0, 0.0, -7.6),
            (8.0, -7.4, 10.0, 0.0),
            (8.0, 4.6, 0, 4.8),
            (-7.6, 4.8, -11.0, 1.4),
        )
        remplir(dos, degrade(0, -8, 0, 5, "#E29E4E", "#A25E2E", "#6E3A32"))
        with decoupe(dos):
            for k in range(5):
                x = -8.4 + 4.0 * k
                for j, y in enumerate((-4.4, -0.2)):
                    xx = x + 1.6 * j
                    remplir(
                        trace(
                            (xx - 2.4, y),
                            (xx - 1.0, y - 2.6),
                            (xx + 1.6, y - 2.4),
                            (xx + 2.2, y + 0.6),
                            (xx, y + 2.0),
                        ),
                        "#7E3E2A",
                    )
                    for a in (-50, -90, -130):
                        ligne(
                            xx,
                            y + 0.6,
                            xx + 2.2 * math.cos(math.radians(a)),
                            y + 0.6 + 2.2 * math.sin(math.radians(a)),
                            "#FFC26E",
                            0.4,
                        )
            remplir(trace((-12, 2.2), (0, 5.0, 11, 1.4), (11, 6), (-12, 6)), "#FFE2A8")
        nageoire([(4.0, 2.4), (10.0, 6.0, 9.0, 13.6), (3.4, 10.0, -0.4, 4.0)])
        # Cartable
        with repere(-3.0, -8.4, 1, -10):
            trait(trace((3.0, 0.0), (5.6, 5.4, 4.4, 11.4), ferme=False), "#8E1E3E", 0.9)
            sac = QPainterPath()
            sac.addRoundedRect(QRectF(-5.0, -5.6, 10.0, 7.6), 1.2, 1.2)
            remplir(sac, degrade(0, -6, 0, 2, "#F2465E", "#B21E46"))
            rabat = QPainterPath()
            rabat.addRoundedRect(QRectF(-5.0, -5.6, 10.0, 4.4), 1.2, 1.2)
            remplir(rabat, degrade(0, -6, 0, -1, "#FF7E8A", "#E2344E"))
            for x in (-2.6, 2.6):
                remplir(rect(x - 0.6, -2.4, 1.2, 1.9), "#FFD24E")
            trait(
                trace((-1.8, -5.6), (0, -7.8, 1.8, -5.6), ferme=False), "#8E1E3E", 0.7
            )
            for x, c in ((-3.4, "#FFD24E"), (3.2, "#5ED2A2")):  # crayons
                remplir(
                    trace(
                        (x - 0.5, -5.4),
                        (x - 0.5, -8.6),
                        (x, -9.8),
                        (x + 0.5, -8.6),
                        (x + 0.5, -5.4),
                    ),
                    c,
                )

    # 1.7 -- Frise -------------------------------------------------------------

    def frise():
        """Palmes tressées, brin dessus, brin dessous."""
        painter.fillRect(QRectF(-1, 92.9, 102, 8), QColor("#5E3E32"))
        l, h = 3.4, 1.72
        for j in range(4):
            for i in range(31):
                x, y = l * i - 1.0, 93.4 + h * j
                if (i + j) % 2:  # brin couché
                    c = "#5EC28E" if (i - j) % 6 == 1 else "#FFDC9E"
                    remplir(
                        rect(x - 0.3, y + 0.12, l + 0.6, h - 0.24),
                        degrade(
                            x - 0.3,
                            0,
                            x + l + 0.3,
                            0,
                            mix(c, "#7E4A32", 0.5),
                            c,
                            c,
                            mix(c, "#7E4A32", 0.5),
                        ),
                    )
                    ligne(
                        x + 0.2,
                        y + 0.5 * h,
                        x + l - 0.2,
                        y + 0.5 * h,
                        rgba("#7E4A32", 90),
                        0.16,
                    )
                else:  # brins debout
                    for k in range(2):
                        xk = x + 0.16 + 0.5 * l * k
                        remplir(
                            rect(xk, y - 0.2, 0.5 * l - 0.32, h + 0.4),
                            degrade(
                                0,
                                y - 0.2,
                                0,
                                y + h + 0.2,
                                "#8E5A3A",
                                "#E2A862",
                                "#E2A862",
                                "#8E5A3A",
                            ),
                        )
        ligne(-1, 92.9, 101, 92.9, "#FF7E6E", 0.8)

    # 1.8 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        ilots()
        fou()
        mer()
        fond()
        with repere(55.0, 43.4, 0.98):
            tableau()
        with repere(17.8, 44.2, 1.0, 9):
            tortue()
        bulles(
            (
                (33.0, 33.0, 0.9),
                (36.0, 30.0, 0.6),
                (5.0, 31.0, 0.7),
                (72.0, 34.0, 0.8),
                (94.0, 46.0, 1.1),
                (96.4, 41.0, 0.7),
                (92.6, 37.6, 0.5),
            )
        )
        banc(4.0, 54.0, 67.6, 0.8)
        poisson(13.0, 62.6, 0.84, "empereur", "sage", -6)
        poisson(29.6, 62.8, 0.84, "bagnard", "sage", -6)
        poisson(46.0, 62.6, 0.84, "coffre", "gene", -4)
        with repere(80.4, 73.0, 1.0):
            professeur()
        banc(2.0, 60.0, 86.6, 1.0)
        poisson(13.4, 80.2, 1.06, "papillon", "studieux", -6)
        poisson(32.4, 81.0, 1.06, "chirurgien", "dort", 7)
        poisson(51.2, 80.4, 1.06, "clown", "moi", -10)
        for x, y, e in ((42.6, 75.4, 1.0), (44.6, 71.8, 1.35)):  # ronflement
            trait(
                trace(
                    (x - e, y - e),
                    (x + e, y - e),
                    (x - e, y + e),
                    (x + e, y + e),
                    ferme=False,
                ),
                "#FFFFFF",
                0.3 + 0.16 * e,
            )
        bulles(((41.4, 80.4, 1.5), (60.6, 74.0, 0.6), (62.2, 70.6, 0.9)))
        assombrir_bords("#2E1E6E", 60)
        frise()
    finally:
        painter.restore()
