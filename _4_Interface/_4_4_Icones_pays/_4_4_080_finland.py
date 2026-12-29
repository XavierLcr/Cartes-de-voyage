################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.080 – Finlande                                                           #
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


def draw_finland_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    En finnois, l'aurore boréale s'appelle « revontulet », les feux du renard : d'après la légende,
    un renard court sur les collines de Laponie et sa queue, en balayant la neige, envoie des
    étincelles dans le ciel. En bas, l'autre grand feu du pays : le sauna de rondins au bord du lac
    gelé. Un renne en sort pour barboter dans le trou de glace, bonnet de feutre sur la tête,
    serviette sur les bois et branches de bouleau à portée de sabot. Frise inspirée du pull
    d'Ostrobotnie.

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

    def etoile(x, y, r, creux=0.382, n=5, angle=-90.0):
        pts = []
        for i in range(2 * n):
            a, k = math.radians(angle + i * 180 / n), r if i % 2 == 0 else r * creux
            pts.append((x + k * math.cos(a), y + k * math.sin(a)))
        return trace(*pts)

    def etoiles(n, bas, alea):
        """Ciel étoilé, plus clairsemé vers l'horizon."""
        for _ in range(nombre(n)):
            x, y = alea.uniform(0, 100), bas * alea.random() ** 1.4
            r = alea.uniform(0.07, 0.2) if alea.random() < 0.9 else 0.3
            ovale(
                x,
                y,
                r,
                r,
                rgba(
                    alea.choice(("#FFFFFF", "#FFF1CE", "#CFE3FF")),
                    (1 - 0.75 * y / bas) * alea.uniform(120, 255),
                ),
            )

    def pelage(points, ecart, l, dx, dy, couleurs, epaisseur, graine, n):
        """Poils courts plantés autour d'une ligne, couchés dans une direction."""
        if not detail:
            return
        alea = random.Random(graine)
        axe = lisser(points, 10)
        lots = [QPainterPath() for _ in couleurs]
        for _ in range(nombre(n)):
            x, y = alea.choice(axe)
            x += alea.uniform(-ecart, ecart)
            y += alea.uniform(-ecart, ecart) * 0.7
            k = alea.uniform(0.6, 1.2) * l
            lot = alea.choice(lots)
            lot.moveTo(x, y)
            lot.quadTo(x + dx * k * 0.6 + 0.1, y + dy * k * 0.4, x + dx * k, y + dy * k)
        for lot, c in zip(lots, couleurs):
            trait(lot, c, epaisseur)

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

    # 1.2 -- La nuit polaire ---------------------------------------------------

    def membre(points, largeurs, couleur):
        """Patte ou bras, articulation arrondie."""
        p = ruban(lisser(points, 8), largeurs)
        p.addEllipse(QPointF(*points[0]), largeurs[0], largeurs[0])
        p.addEllipse(QPointF(*points[-1]), largeurs[-1], largeurs[-1])
        p.setFillRule(Qt.FillRule.WindingFill)
        remplir(p, couleur)

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 64),
            degrade(0, 0, 0, 58, "#0A1240", "#122A66", "#1E5682", "#4E96A2"),
        )
        etoiles(110, 46, random.Random(7))

    def aurore():
        """Rideaux de lumière qui partent de la queue du renard."""
        n = 170 if detail else 50
        for pts, haut, couleurs, force in (
            (
                [
                    (33.0, 45.0),
                    (20.0, 43.0),
                    (9.0, 36.0),
                    (14.0, 27.0),
                    (34.0, 22.6),
                    (56.0, 21.0),
                    (78.0, 13.0),
                    (104.0, 17.0),
                ],
                21.0,
                ("#A24EF2", "#2EE2A2", "#C2FFC2"),
                1.0,
            ),
            (
                [(33.0, 46.0), (22.0, 47.0), (8.0, 45.0), (-4.0, 38.0)],
                15.0,
                ("#F24EA2", "#5EE2B2", "#F2FFB2"),
                0.9,
            ),
        ):
            axe = lisser(pts, 14)
            for i in range(n):
                t = i / (n - 1) * (len(axe) - 1.001)
                k = int(t)
                x = axe[k][0] + (axe[k + 1][0] - axe[k][0]) * (t - k)
                y = axe[k][1] + (axe[k + 1][1] - axe[k][1]) * (t - k)
                u = i / n
                h = (
                    haut
                    * min(1, 0.16 + 2.6 * u)
                    * (0.72 + 0.2 * math.sin(0.5 * i) + 0.08 * math.sin(1.7 * i))
                )
                v = force * (0.74 + 0.26 * math.sin(0.31 * i + 1))
                g = QLinearGradient(0, y - h, 0, y + 1.4)
                for p, c, a in (
                    (0, couleurs[0], 0),
                    (0.4, couleurs[0], 60),
                    (0.74, couleurs[1], 130),
                    (0.9, couleurs[2], 205),
                    (1, couleurs[2], 0),
                ):
                    g.setColorAt(p, rgba(c, a * v))
                l = max(0.4, 1.04 * abs(axe[k + 1][0] - axe[k][0]) * len(axe) / n)
                remplir(rect(x - l / 2, y - h, l, h + 1.4), g)

    def sapin(x, y, h, tons):
        """Épicéa étroit de Laponie, chargé de neige."""
        fonce, moyen, neige = tons
        for k in range(5 if h > 9 else 3):
            m = 5 if h > 9 else 3
            t = k / m
            b, l = y - 0.94 * h * t, 0.19 * h * (1 - 0.8 * t)
            haut = b - 1.5 * h / m
            remplir(
                trace(
                    (x - l, b),
                    (x - 0.3 * l, b - 0.1 * h, x, haut),
                    (x + 0.3 * l, b - 0.1 * h, x + l, b),
                    (x, b + 0.05 * h, x - l, b),
                ),
                degrade(x - l, 0, x + l, 0, moyen, fonce),
            )
            remplir(
                trace(
                    (x - 0.86 * l, b - 0.01 * h),
                    (x - 0.34 * l, b - 0.1 * h, x, haut),
                    (x + 0.1 * l, b - 0.1 * h, x + 0.3 * l, b - 0.05 * h),
                    (x - 0.2 * l, b - 0.03 * h, x - 0.86 * l, b - 0.01 * h),
                ),
                neige,
            )

    def collines():
        loin = lisser(
            [
                (-4, 52.0),
                (14, 47.6),
                (30, 50.0),
                (48, 46.0),
                (66, 49.4),
                (84, 43.0),
                (104, 47.0),
            ],
            7,
        )
        remplir(
            trace(*loin, (104, 70), (-4, 70)),
            degrade(0, 43, 0, 66, "#8EC2DE", "#3E6EA2"),
        )
        alea = random.Random(3)
        for _ in range(nombre(44)):
            i = alea.randrange(len(loin))
            x, y = loin[i]
            sapin(
                x + alea.uniform(-1.5, 1.5),
                y + alea.uniform(1.0, 6.0),
                alea.uniform(2.6, 4.2),
                ("#1E3E72", "#2E5E8E", rgba("#D2F2F2", 190)),
            )
        crete = lisser(
            [(-4, 58.0), (12, 54.6), (30, 52.4), (52, 53.8), (74, 58.6), (104, 57.0)], 8
        )
        remplir(
            trace(*crete, (104, 80), (-4, 80)),
            degrade(0, 52, 0, 74, "#F2FFFF", "#B2DEF2", "#6E9ED2"),
        )
        trait(trace(*crete, ferme=False), "#FFFFFF", 0.6)
        halo(30, 54, 26, 5, "#A2FFD2", 170)

    # 1.3 -- Le renard de feu --------------------------------------------------

    def renard():
        """En pleine course vers la droite. Origine au milieu du corps."""
        vif, roux, fonce, blanc, noir = (
            "#FFC25E",
            "#F2762E",
            "#B23E2E",
            "#FFF6E6",
            "#3E1E32",
        )
        halo(-2, 0, 33, 19, "#FFB24E", 120)
        # Pattes du côté opposé
        membre(
            [(7.0, 1.0), (12.6, 5.0), (17.6, 7.4)],
            (2.0, 1.2, 0.8),
            degrade(7, 0, 17, 0, fonce, noir),
        )
        membre(
            [(-6.4, 0.6), (-10.0, 6.4), (-16.4, 9.8)],
            (2.6, 1.3, 0.8),
            degrade(-16, 0, -6, 0, noir, fonce),
        )
        # Queue : la fourrure devient lumière
        axe = lisser(
            [(-8.6, -2.0), (-15.0, -6.4), (-23.6, -6.0), (-31.0, 0.0), (-38.0, 5.6)], 10
        )
        larg = (1.6, 4.4, 6.0, 4.6, 0.4)
        remplir(
            ruban(axe, larg),
            degrade(-38, 0, -8, 0, "#B2FFC2", "#EAFFD2", "#FFF2A2", vif, roux),
        )
        remplir(ruban(axe, larg, 0.1, 0.86), rgba("#FFFFFF", 70))
        alea = random.Random(5)
        n = len(axe) - 1
        lots = [QPainterPath() for _ in range(3)]
        for _ in range(nombre(120)):
            i = alea.randrange(3, n)
            (xa, ya), (xb, yb) = axe[i - 1], axe[i]
            d = math.hypot(xb - xa, yb - ya) or 1
            tx, ty = (xb - xa) / d, (yb - ya) / d
            k = min(int(i / n * 4), 3)
            l = larg[k] + (larg[k + 1] - larg[k]) * (i / n * 4 - k)
            u = alea.choice((-1, 1)) * alea.uniform(0.2, 1.0) ** 0.5
            x, y = xb - ty * u * l * 0.95, yb + tx * u * l * 0.95
            lot = lots[0 if i < 0.4 * n else 1 if i < 0.72 * n else 2]
            lot.moveTo(x, y)
            lot.quadTo(
                x + 1.6 * tx,
                y + 1.6 * ty,
                x + 3.4 * tx - ty * 1.2 * u,
                y + 3.4 * ty + tx * 1.2 * u,
            )
        for lot, c in zip(lots, (roux, "#FFE28E", "#C2FFD2")):
            trait(lot, c, 0.36)
        # Pattes du côté visible, raccordées sous le corps
        avant = [(8.4, 0.4), (15.4, 1.6), (21.4, 0.8)], (2.5, 1.3, 0.85)
        arriere = [(-7.2, 0.0), (-13.0, 3.8), (-19.6, 4.6)], (3.1, 1.5, 0.85)
        membre(*avant, degrade(8, 0, 21, 0, roux, "#D2562E", noir))
        membre(*arriere, degrade(-20, 0, -7, 0, noir, "#D2562E", roux))
        corps = trace(
            (-10.6, -0.6),
            (-10.4, -5.4, -4.6, -5.8),
            (1.0, -6.0, 4.6, -5.6),
            (7.6, -6.0, 8.8, -9.4),
            (9.6, -12.8, 13.4, -12.8),
            (16.6, -12.6, 18.4, -9.8),
            (22.0, -8.4, 23.4, -7.4),
            (24.2, -6.4, 22.6, -5.8),
            (19.0, -4.8, 16.4, -4.6),
            (14.4, -1.4, 11.4, 1.6),
            (8.0, 4.0, 3.0, 2.4),
            (-2.0, 0.6, -5.0, 2.4),
            (-9.8, 4.0, -10.6, -0.6),
        )
        remplir(corps, degrade(0, -13, 0, 4, vif, roux, "#E2622E", fonce))
        with decoupe(corps):
            remplir(
                trace(
                    (24.6, -6.8),
                    (18.0, -7.4, 14.4, -7.6),
                    (11.6, -5.0, 10.4, 0.4),
                    (7.0, 4.6),
                    (13.0, 5.0),
                    (25.0, -3.0),
                ),
                blanc,
            )
            halo(-1, 3.4, 9, 2.6, blanc, 190)
        pelage(
            [(-8.0, -2.4), (-2.0, -3.6), (4.0, -3.4), (8.6, -6.4)],
            2.4,
            1.9,
            -0.95,
            0.2,
            (rgba("#FFD28E", 120), rgba(fonce, 80)),
            0.16,
            4,
            60,
        )
        pelage(
            [(14.6, -6.2), (12.4, -2.8), (9.6, 1.6)],
            0.8,
            1.9,
            -0.6,
            0.8,
            ("#FFFFFF", "#F2D2C2"),
            0.24,
            6,
            40,
        )
        # Oreilles
        for d, c in ((2.6, fonce), (0.0, roux)):
            remplir(
                trace(
                    (9.6 + d, -11.4),
                    (6.4 + d, -16.2, 6.6 + d, -18.8),
                    (11.0 + d, -17.0, 13.0 + d, -12.4),
                ),
                c,
            )
            remplir(
                trace(
                    (7.0 + d, -16.0),
                    (6.6 + d, -18.8),
                    (9.0 + d, -17.9, 10.2 + d, -16.4),
                ),
                noir,
            )
        remplir(
            trace((9.8, -12.2), (8.0, -15.4), (10.8, -14.2, 11.8, -12.4)), "#FFE2C2"
        )
        # Œil, truffe, sourire
        ovale(16.4, -9.2, 1.25, 1.35, noir)
        ovale(16.8, -9.7, 0.42, 0.45, "#FFFFFF")
        courbe(14.6, -11.0, 16.2, -12.0, 17.8, -10.9, fonce, 0.44)
        ovale(23.2, -7.2, 1.0, 0.8, noir)
        courbe(22.0, -5.8, 19.0, -4.6, 17.2, -6.6, noir, 0.4)

    def etincelles():
        """Neige soulevée, qui s'allume en montant."""
        alea = random.Random(11)
        for _ in range(nombre(90)):
            t = alea.random() ** 0.8
            x = 33 - 17 * t + alea.gauss(0, 2.0 + 3.6 * t)
            y = 47 - 12 * t + alea.gauss(0, 1.6 + 2.6 * t)
            r = alea.uniform(0.16, 0.5)
            ovale(x, y, r, r, alea.choice(("#FFFFFF", "#FFF2A2", "#A2FFC2")))
        for x, y, r in (
            (21.0, 39.6, 1.7),
            (28.4, 40.0, 1.3),
            (14.6, 45.0, 1.4),
            (24.0, 48.6, 1.1),
            (10.6, 38.6, 1.1),
            (31.6, 48.8, 0.9),
        ):
            remplir(etoile(x, y, r, 0.22, 4, 0), "#FFFFFF")

    # 1.4 -- Le lac et le sauna ------------------------------------------------

    def lac():
        painter.fillRect(
            QRectF(-1, 71, 102, 24),
            degrade(0, 71, 0, 94, "#8EC6E2", "#5E9ED2", "#3E72B2"),
        )
        alea = random.Random(9)
        for _ in range(nombre(24)):  # reflets de l'aurore sur la glace
            x, y, l = alea.uniform(30, 100), alea.uniform(73, 92), alea.uniform(4, 15)
            ovale(
                x, y, l, 0.34, rgba(alea.choice(("#A2FFD2", "#FFFFFF", "#C2A2F2")), 74)
            )
        rive = lisser(
            [
                (-3, 72.0),
                (12, 69.6),
                (28, 71.6),
                (44, 70.4),
                (62, 72.8),
                (80, 70.4),
                (103, 72.0),
            ],
            7,
        )
        remplir(
            trace(*rive, (103, 60), (-3, 60)),
            degrade(0, 60, 0, 72, "#C2E2F6", "#EAF8FF"),
        )
        for x, y, h in (
            (44.0, 69.0, 12.0),
            (50.4, 70.0, 9.4),
            (39.4, 70.0, 8.0),
            (58.0, 70.6, 7.0),
            (92.0, 70.0, 13.0),
            (98.6, 72.0, 16.0),
            (86.6, 70.4, 8.4),
        ):
            sapin(x, y, h, ("#12325E", "#1E5272", "#EAF8FF"))
        remplir(
            trace((-3, 78.0), (12, 77.0, 30, 82.0), (42, 85.6, 44, 95), (-3, 95)),
            degrade(0, 77, 0, 94, "#FFFFFF", "#D2E8FA", "#A2C6EA"),
        )

    def sauna():
        """Cabane de rondins, fenêtre chaude, toit de neige. Pied au point (0, 0)."""
        halo(6, 0.6, 24, 4.6, "#FFB25E", 150)
        mur = rect(-12.0, -14.6, 24.0, 15.2)
        remplir(mur, degrade(-12, 0, 12, 0, "#D25E3E", "#B2402E", "#7E2A32"))
        for k in range(7):
            y = -13.6 + 2.2 * k
            ligne(-12.8, y + 1.0, 12.8, y + 1.0, "#5E1E2E", 0.4)
            ligne(-12.8, y - 0.5, 12.8, y - 0.5, rgba("#FFA27E", 150), 0.34)
            for x in (-12.6, 12.6):
                ovale(x, y - 0.1, 0.95, 1.05, "#F2C28E")
                ovale(x, y - 0.1, 0.45, 0.5, "#B2744E")
        remplir(
            trace((-12.0, -14.4), (0, -21.6), (12.0, -14.4)),
            degrade(0, -21, 0, -14, "#C24E36", "#8E2E32"),
        )
        # Porte et fenêtre
        remplir(rect(-8.6, -10.8, 7.2, 11.2), "#FFF2DE")
        remplir(
            rect(-7.8, -10.0, 5.6, 10.4), degrade(-8, 0, -2, 0, "#F2A85E", "#C2743E")
        )
        coeur = trace(
            (-5.0, -5.2),
            (-7.8, -7.4, -6.4, -8.6),
            (-5.4, -9.2, -5.0, -7.8),
            (-4.6, -9.2, -3.6, -8.6),
            (-2.2, -7.4, -5.0, -5.2),
        )
        remplir(coeur, "#FFF6B2")
        ovale(-3.0, -4.0, 0.44, 0.44, "#5E1E2E")
        halo(5.4, -7.2, 9, 8, "#FFD27E", 170)
        remplir(rect(1.6, -10.8, 8.0, 7.0), "#FFF2DE")
        remplir(
            rect(2.4, -10.0, 6.4, 5.4), degrade(0, -10, 0, -5, "#FFF6B2", "#FFB84E")
        )
        ligne(5.6, -10.0, 5.6, -4.6, "#FFF2DE", 0.6)
        ligne(2.4, -7.3, 8.8, -7.3, "#FFF2DE", 0.6)
        # Cheminée et toit
        remplir(rect(5.0, -23.0, 3.4, 6.6), degrade(5, 0, 8.4, 0, "#B2A2B2", "#6E5E7E"))
        remplir(
            trace((4.4, -23.0), (4.6, -24.8, 6.7, -24.8), (8.8, -24.8, 9.0, -23.0)),
            "#FFFFFF",
        )
        toit = trace(
            (-15.4, -12.0),
            (0, -21.4),
            (15.4, -12.0),
            (15.8, -14.0, 14.4, -15.4),
            (2.4, -23.0),
            (0, -24.8, -2.4, -23.0),
            (-14.4, -15.4),
            (-15.8, -14.0, -15.4, -12.0),
        )
        remplir(toit, degrade(0, -24, 0, -12, "#FFFFFF", "#E2F2FF", "#A8CEF2"))
        for x, l in (
            (-13.4, 2.2),
            (-11.0, 3.0),
            (-8.6, 1.8),
            (11.8, 2.8),
            (14.0, 1.9),
        ):  # glaçons
            y = -21.4 + abs(x) * 9.4 / 15.4
            remplir(
                trace((x - 0.44, y - 0.2), (x + 0.44, y - 0.2), (x, y + l)),
                rgba("#D2F2FF", 230),
            )
        # Bûches de bouleau
        for x, y in (
            (15.4, -0.6),
            (17.8, -0.6),
            (20.2, -0.6),
            (16.6, -2.6),
            (19.0, -2.6),
            (17.8, -4.6),
        ):
            ovale(x, y, 1.25, 1.15, "#FFFFFF")
            ovale(x, y, 0.9, 0.82, "#F2D2A2")
            ovale(x, y, 0.36, 0.34, "#C2925E")

    def fumee(x, y):
        """Fumée de bois, éclairée par l'aurore."""
        for k in range(9):
            t = k / 8
            halo(
                x + 2.0 * math.sin(3.4 * t) + 3.6 * t,
                y - 9 * t,
                1.5 + 2.0 * t,
                1.5 + 1.6 * t,
                "#F2FFFF",
                205 * (1 - 0.72 * t),
            )

    def bouleau(x, y, h, penche):
        axe = lisser([(x, y), (x + 0.4 * penche, y - 0.5 * h), (x + penche, y - h)], 8)
        for i, a, l in (
            (9, -40, 0.24),
            (10, -146, 0.22),
            (12, -52, 0.2),
            (13, -132, 0.18),
            (15, -60, 0.15),
        ):
            px, py = axe[min(i, len(axe) - 1)]
            a = math.radians(a)
            courbe(
                px,
                py,
                px + 0.6 * l * h * math.cos(a),
                py + 0.5 * l * h * math.sin(a),
                px + l * h * math.cos(a),
                py + l * h * math.sin(a) + 1.0,
                "#D2DEF2",
                0.44,
            )
        remplir(ruban(axe, (0.05 * h, 0.036 * h, 0.012 * h)), "#FFFFFF")
        remplir(ruban(axe, (0.05 * h, 0.036 * h, 0.012 * h), 0.2, 1.0), "#C2CEE6")
        for i, (px, py) in enumerate(axe[1:-2]):
            ligne(
                px - 0.7 * (i % 2),
                py,
                px + 0.8 - 0.5 * (i % 2),
                py - 0.1,
                "#2E2A4E",
                0.36,
            )

    # 1.5 -- Le baigneur -------------------------------------------------------

    def trou():
        """Trou dans la glace, bord de neige et échelle de bois."""
        remplir(
            trace(
                (-15.4, 0.0),
                (-15.0, -5.4, 0, -5.8),
                (15.6, -5.4, 15.8, 0.2),
                (15.0, 5.8, 0, 6.0),
                (-15.6, 5.6, -15.4, 0.0),
            ),
            degrade(0, -6, 0, 6, "#FFFFFF", "#D2EEFF"),
        )
        eau = trace(
            (-12.4, 0.2),
            (-12.0, -3.8, 0, -4.0),
            (12.6, -3.8, 12.8, 0.4),
            (12.0, 4.2, 0, 4.2),
            (-12.6, 4.0, -12.4, 0.2),
        )
        remplir(eau, degrade(0, -4, 0, 4, "#0E3A72", "#1E6EA2"))
        with decoupe(eau):
            for r in (7.4, 9.6, 11.8):
                rond = QPainterPath()
                rond.addEllipse(QPointF(0, 1.2), r, 0.32 * r)
                trait(rond, rgba("#A2F2F2", 170), 0.34)

    def bois_de_renne(s):
        """Ramure d'un côté, andouillers vers l'extérieur."""
        for d, c in ((0.0, "#7E5A4E"), (-0.3, "#D2AE8E")):
            e = 1.0 if c == "#7E5A4E" else 0.55
            for pts, w in (
                (
                    [(3.6, -21.0), (8.4, -23.4), (11.6, -28.4), (10.4, -35.0)],
                    (1.0, 0.95, 0.8, 0.4),
                ),
                ([(8.6, -23.6), (13.0, -23.4), (15.8, -26.4)], (0.8, 0.7, 0.3)),
                ([(11.4, -28.4), (15.2, -29.6), (16.8, -33.0)], (0.75, 0.6, 0.25)),
                ([(11.2, -31.4), (8.0, -33.0), (7.0, -36.4)], (0.65, 0.5, 0.25)),
                ([(4.6, -21.6), (4.8, -25.0), (3.2, -27.6)], (0.65, 0.55, 0.25)),
            ):
                remplir(
                    ruban(
                        lisser([(s * (x + d), y) for x, y in pts], 7),
                        [e * v for v in w],
                    ),
                    c,
                )

    def renne():
        """Dans l'eau jusqu'au poitrail, de face, yeux fermés de bonheur."""
        brun, clair, creme, noir = "#8E6A5E", "#C29E86", "#FFF2E2", "#3A2432"
        for s in (-1, 1):
            bois_de_renne(s)
        # Poitrail et collier de fourrure
        buste = trace(
            (-7.4, 1.6),
            (-9.4, -6.6, -4.6, -11.6),
            (4.6, -11.6),
            (9.4, -6.6, 7.4, 1.6),
            (0, 3.4, -7.4, 1.6),
        )
        remplir(buste, degrade(-9, 0, 9, 0, brun, clair, creme, clair, brun))
        pelage(
            [(-4.6, -7.6), (0, -4.4), (4.6, -7.6)],
            2.2,
            2.8,
            0.0,
            0.95,
            ("#FFFFFF", creme, "#D2BEB2"),
            0.32,
            3,
            80,
        )
        # Oreilles
        for s in (-1, 1):
            remplir(
                trace(
                    (4.4 * s, -18.6),
                    (8.6 * s, -21.0, 11.2 * s, -18.4),
                    (9.0 * s, -15.4, 4.8 * s, -16.2),
                ),
                brun,
            )
            remplir(
                trace(
                    (5.6 * s, -18.0),
                    (8.4 * s, -19.4, 9.9 * s, -18.0),
                    (8.2 * s, -16.6, 5.8 * s, -16.8),
                ),
                "#F2B6A8",
            )
        # Tête
        tete = trace(
            (-5.8, -18.4),
            (-6.0, -23.0, 0, -23.0),
            (6.0, -23.0, 5.8, -18.4),
            (5.6, -13.4, 4.9, -9.6),
            (4.4, -5.8, 0, -5.8),
            (-4.4, -5.8, -4.9, -9.6),
            (-5.6, -13.4, -5.8, -18.4),
        )
        remplir(tete, degrade(-6, 0, 6, 0, brun, clair, brun))
        with decoupe(tete):
            ovale(0, -7.4, 5.2, 4.2, creme)
            halo(0, -14, 2.6, 7, "#E2C2A8", 220)
        for s in (-1, 1):
            courbe(s * 1.7, -15.4, s * 3.0, -13.6, s * 4.5, -15.6, noir, 0.6)
            ligne(s * 4.4, -15.4, s * 5.2, -14.7, noir, 0.36)
            ovale(3.5 * s, -11.6, 1.5, 1.0, rgba("#FF6E7E", 170))
        remplir(
            trace(
                (-2.7, -10.2),
                (0, -11.6, 2.7, -10.2),
                (2.4, -7.8, 0, -7.6),
                (-2.4, -7.8, -2.7, -10.2),
            ),
            degrade(0, -11, 0, -7.6, "#F27E6E", "#C23E4E"),
        )
        ovale(-0.9, -10.1, 0.7, 0.36, rgba("#FFFFFF", 190))
        courbe(-2.0, -6.9, 0, -5.6, 2.0, -6.9, noir, 0.44)
        # Bonnet de feutre
        bonnet = trace(
            (-6.6, -19.0),
            (-6.4, -25.0, -1.6, -29.8),
            (0.4, -31.4, 1.8, -29.6),
            (6.4, -25.0, 6.6, -19.0),
            (0, -21.4, -6.6, -19.0),
        )
        remplir(bonnet, degrade(-6, 0, 6, 0, "#E2E2EA", "#FFFFFF", "#B2B6CE"))
        remplir(
            trace(
                (-7.4, -18.4),
                (0, -21.6, 7.4, -18.4),
                (7.2, -20.4),
                (0, -23.6, -7.2, -20.4),
            ),
            "#2E5EB2",
        )
        # Pattes posées sur le bord
        for s in (-1, 1):
            membre(
                [(6.6 * s, -3.6), (9.6 * s, 0.4), (8.4 * s, 4.0)],
                (1.7, 1.45, 1.2),
                degrade(0, -4, 0, 4, brun, clair),
            )
            remplir(
                trace((7.0 * s, 3.4), (9.8 * s, 3.4), (10.4 * s, 6.0), (6.6 * s, 6.0)),
                noir,
            )
            ligne(8.5 * s, 4.2, 8.5 * s, 6.0, "#8E7A86", 0.3)
        # Serviette accrochée à un andouiller
        drap = trace(
            (12.2, -30.4),
            (13.0, -31.4, 13.8, -30.4),
            (15.4, -27.0, 16.8, -17.8),
            (15.0, -18.6, 13.2, -17.6),
            (11.4, -16.8, 9.6, -17.8),
            (10.8, -27.0, 12.2, -30.4),
        )
        remplir(drap, degrade(9, 0, 17, 0, "#FFFFFF", "#F2F6FF", "#B2C2E2"))
        with decoupe(drap):
            for y in (-21.8, -19.6):
                courbe(8.0, y + 0.8, 13.0, y - 0.6, 18.6, y + 0.8, "#E2344E", 1.1)
            for d in (-1.6, 0.2, 1.9):
                ligne(13.0, -30.6, 13.0 + d, -16.4, rgba("#4E5EA2", 80), 0.5)
        for k in range(8):
            ligne(9.9 + 0.94 * k, -17.7, 9.9 + 0.94 * k, -16.4, "#FFFFFF", 0.3)

    def vapeur(x, y):
        for d, h, a in ((-4.0, 9.0, 84), (0.4, 13.0, 96), (4.4, 8.0, 84)):
            for k in range(6):
                t = k / 5
                halo(
                    x + d + 1.6 * math.sin(4 * t + d),
                    y - h * t,
                    2.6 - 0.8 * t,
                    2.8,
                    "#FFFFFF",
                    a * (1 - 0.8 * t),
                )

    def vihta(x, y):
        """Bouquet de bouleau du sauna, posé sur la neige."""
        with repere(x, y, 1, -24):
            for k in range(5):
                courbe(
                    -5.4,
                    0.3 * k - 0.6,
                    0,
                    0.6 * k - 1.2,
                    4.4,
                    1.3 * k - 2.6,
                    "#8E5E3E",
                    0.4,
                )
            alea = random.Random(2)
            for _ in range(26):
                px, py = alea.uniform(-0.6, 6.4), alea.uniform(-3.0, 3.0)
                plume(
                    px,
                    py,
                    alea.uniform(-50, 50),
                    2.3,
                    0.7,
                    alea.choice(("#3E9E4E", "#6EC25E", "#2E7E4E")),
                )
            ligne(-3.4, -0.9, -3.4, 0.9, "#F2D2A2", 1.0)

    def seau(x, y):
        with repere(x, y):
            remplir(
                trace((-2.6, -4.2), (2.6, -4.2), (2.1, 0), (0, 0.7, -2.1, 0)),
                degrade(-2.6, 0, 2.6, 0, "#F2C68E", "#C28A5A", "#8E5A4A"),
            )
            for d in (-3.2, -1.0):
                ligne(-2.4, d, 2.4, d, "#5E3E4E", 0.4)
            ovale(0, -4.2, 2.6, 0.7, "#8ED2EA")
            courbe(-2.5, -4.4, 0, -9.0, 2.5, -4.4, "#5E3E4E", 0.4)
            ligne(1.0, -4.4, 4.0, -8.6, "#E2AE72", 0.6)

    # 1.6 -- Frise et drapeau --------------------------------------------------

    def frise():
        """Pull d'Ostrobotnie : losanges et dents, rouge, jaune et noir."""
        painter.fillRect(QRectF(-1, 92.9, 102, 8), QColor("#F2F2F6"))
        remplir(rect(-1, 92.9, 102, 1.5), "#D22638")
        remplir(rect(-1, 98.7, 102, 2), "#D22638")
        pas = 100 / 20
        for k in range(-1, 22):
            x = pas * k
            remplir(trace((x, 94.3), (x + pas / 2, 95.8), (x + pas, 94.3)), "#D22638")
            remplir(trace((x, 98.8), (x + pas / 2, 97.3), (x + pas, 98.8)), "#D22638")
            remplir(
                trace((x - 1.5, 96.55), (x, 95.0), (x + 1.5, 96.55), (x, 98.1)),
                "#1E2A4E",
            )
            remplir(
                trace((x - 0.7, 96.55), (x, 95.8), (x + 0.7, 96.55), (x, 97.3)),
                "#FFD23E",
            )
            ovale(x + pas / 2, 93.6, 0.4, 0.36, "#FFD23E")
            ovale(x + pas / 2, 99.4, 0.4, 0.36, "#FFD23E")
        ligne(-1, 92.9, 101, 92.9, "#1E2A4E", 0.6)

    def drapeau():
        """Croix nordique bleue, proportions 18 x 11."""
        h = 12.6
        u = h / 11
        with cadre_drapeau(18 * u, h):
            painter.fillRect(QRectF(0, 0, 18 * u, h), QColor("#FFFFFF"))
            remplir(rect(5 * u, -1, 3 * u, h + 2), "#002F6C")
            remplir(rect(-1, 4 * u, 18 * u + 2, 3 * u), "#002F6C")

    # 1.7 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        aurore()
        collines()
        etincelles()
        with repere(68.0, 38.8, 0.98, -5):
            renard()
        lac()
        bouleau(95.0, 90.0, 36.0, -4.0)
        bouleau(100.0, 92.0, 44.0, 2.0)
        fumee(25.4, 58.0)
        with repere(18.6, 83.6, 0.98):
            sauna()
        with repere(66.4, 85.8, 0.98):
            trou()
            renne()
        vapeur(66.4, 60.0)
        vihta(46.6, 88.4)
        seau(39.0, 89.6)
        flocons = random.Random(15)
        for _ in range(nombre(40)):
            x, y, r = (
                flocons.uniform(0, 100),
                flocons.uniform(20, 90),
                flocons.uniform(0.16, 0.44),
            )
            ovale(x, y, r, r, rgba("#FFFFFF", 210))
        assombrir_bords("#0A1240", 70)
        frise()
        drapeau()
    finally:
        painter.restore()
