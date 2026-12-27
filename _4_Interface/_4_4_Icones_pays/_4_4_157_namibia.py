################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.157 – Namibie                                                            #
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


def draw_namibia_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    Le jour se lève sur Deadvlei : l'argile blanche craquelée, les acacias
    morts et la dune Big Daddy, que des marcheurs gravissent par l'arête. Au
    premier plan un oryx, animal national, une welwitschia et un arbre à
    carquois ; des montgolfières survolent le Namib.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (39.0, 34.0)
    SOL = 55.0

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

    def rocher(x, y, rx, ry, clair, moyen, sombre, alea):
        """Bloc de pierre : arêtes irrégulières, facettes, fissures et grain."""
        n = 11
        pts = []
        for i in range(n):
            a = i * 2 * math.pi / n + alea.uniform(-0.16, 0.16)
            k = alea.uniform(0.86, 1.08)
            pts.append(
                (
                    x + rx * k * math.cos(a),
                    y
                    + ry * k * (math.sin(a) if math.sin(a) < 0 else 0.8 * math.sin(a)),
                )
            )
        bloc = trace(*pts)
        ux = vers_soleil(x, y)[0]
        remplir(
            bloc,
            degrade(
                x + ux * rx,
                y - ry,
                x - ux * rx * 0.6,
                y + ry * 0.8,
                moyen,
                mix(moyen, sombre, 0.55),
                sombre,
            ),
        )
        with decoupe(bloc):
            cx, cy = x + rx * 0.12 * ux, y - ry * 0.12
            for i in range(n):
                (xa, ya), (xb, yb) = pts[i], pts[(i + 1) % n]
                v = ((xa + xb) / 2 - x) / rx * ux - ((ya + yb) / 2 - y) / ry * 0.9
                if v > 0.35:
                    remplir(
                        trace(
                            (xa, ya),
                            (xb, yb),
                            (cx + (xb - cx) * 0.42, cy + (yb - cy) * 0.42),
                            (cx + (xa - cx) * 0.5, cy + (ya - cy) * 0.5),
                        ),
                        rgba(
                            clair, 130 + 90 * min(1, v - 0.35) + alea.uniform(-25, 25)
                        ),
                    )
                elif v < -0.4:
                    remplir(trace((xa, ya), (xb, yb), (cx, cy)), rgba(sombre, 80))
            for _ in range(nombre(rx * ry * 1.6)):
                ovale(
                    x + alea.uniform(-rx, rx),
                    y + alea.uniform(-ry, ry),
                    alea.uniform(0.06, 0.2),
                    alea.uniform(0.05, 0.13),
                    rgba(alea.choice((clair, sombre)), 120),
                )
            for _ in range(2):
                i = alea.randrange(n)
                trait(
                    trace(
                        *zigzag(
                            *pts[i],
                            x + alea.uniform(-0.4, 0.4) * rx,
                            y + alea.uniform(-0.2, 0.5) * ry,
                            5,
                            0.08 * rx,
                            alea
                        ),
                        ferme=False
                    ),
                    rgba(sombre, 190),
                    0.12,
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

    # 1.2 -- Ciel --------------------------------------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, SOL + 1),
            degrade(
                0,
                0,
                0,
                SOL,
                "#123A7C",
                "#2F72B4",
                "#7FB2D0",
                "#F3C9A0",
                "#FFB573",
                "#FF9A58",
            ),
        )
        sx, sy = SOLEIL
        halo(sx, sy, 46, 30, "#FFD594", 210)
        rayons(sx, sy, 24, 85, "#FFF0C4", 24)
        halo(sx, sy, 13, 13, "#FFF8D8", 245)
        ovale(sx, sy, 4.6, 4.6, radial(sx, sy, 4.6, "#FFFFF4", "#FFF3BC", "#FFE08A"))
        for x, y, l in ((30, 22, 12), (52, 26.5, 9), (8, 27, 9), (90, 7, 12)):
            halo(x, y, l, 0.8, "#FFF1DA", 150)
            halo(x + 4, y + 1.1, l * 0.6, 0.5, "#FFD9B4", 120)

    def montgolfiere(x, y, e, couleurs):
        with repere(x, y, e):
            ballon = trace(
                (0, -7),
                (4.4, -7, 5.6, -3.6, 4.9, -0.9),
                (4.2, 1.6, 1.5, 3.6, 0.9, 5),
                (-0.9, 5),
                (-1.5, 3.6, -4.2, 1.6, -4.9, -0.9),
                (-5.6, -3.6, -4.4, -7, 0, -7),
            )
            with decoupe(ballon):
                painter.fillRect(QRectF(-6, -8, 12, 14), QColor(couleurs[0]))
                for i, k in enumerate((1.0, 0.72, 0.44, 0.16)):
                    fuseau = trace(
                        (0, -7),
                        (6 * k, -6.5, 6.4 * k, 1, 0.95 * k, 5),
                        (-0.95 * k, 5),
                        (-6.4 * k, 1, -6 * k, -6.5, 0, -7),
                    )
                    remplir(fuseau, couleurs[i % len(couleurs)])
                painter.fillRect(
                    QRectF(-6, -8, 12, 14),
                    degrade(
                        -5,
                        0,
                        5,
                        0,
                        rgba("#FFF6D0", 120),
                        rgba("#FFFFFF", 0),
                        rgba("#2A1040", 120),
                    ),
                )
            for s in (-0.8, 0.8):
                ligne(s, 5, s * 0.75, 7, "#3A2430", 0.14)
            remplir(trace((-0.8, 7), (0.8, 7), (0.62, 8.3), (-0.62, 8.3)), "#7A4A2C")
            ligne(-0.85, 7, 0.85, 7, "#D9A05E", 0.24)

    # 1.3 -- Dunes du Namib ----------------------------------------------------

    def dune(contour, arete, jour, ombre, graine, rides):
        """Versant éclairé à gauche de l'arête, versant à l'ombre à droite."""
        corps = trace(*contour)
        crete = lisser(arete, 10)
        remplir(corps, jour)
        with decoupe(corps):
            versant = trace(
                *crete,
                (crete[-1][0] + 1, 101),
                (130, 101),
                (130, crete[0][1] - 30),
                (crete[0][0], crete[0][1] - 30)
            )
            # Rides du vent, sur le versant éclairé
            alea = random.Random(graine)
            x0, y0, l, h = corps.boundingRect().getRect()
            sombres, claires = QPainterPath(), QPainterPath()
            for i in range(nombre(rides)):
                y = y0 + h * (i + alea.random()) / nombre(rides)
                x = x0 + alea.random() * l
                k = alea.uniform(0.4, 1)
                for lot, d in ((sombres, 0), (claires, 0.2)):
                    lot.moveTo(x, y + d)
                    lot.cubicTo(
                        x + 3 * k,
                        y - 0.7 * k + d,
                        x + 5 * k,
                        y + 0.8 * k + d,
                        x + 9 * k,
                        y - 0.2 + d,
                    )
            trait(sombres, rgba("#A8391A", 70), 0.1)
            trait(claires, rgba("#FFE0A0", 90), 0.1)
            halo(x0 + l * 0.42, y0 + h * 0.62, l * 0.3, h * 0.3, "#FFD28A", 90)
            remplir(versant, ombre)
            with decoupe(versant):
                coulees = QPainterPath()
                for _ in range(nombre(rides * 0.6)):
                    x, y = alea.choice(crete)
                    d = alea.uniform(3, 17)
                    coulees.moveTo(x + 0.3, y + 0.4)
                    coulees.quadTo(x + d * 0.35, y + d * 0.55, x + d * 0.5, y + d)
                trait(coulees, rgba("#FF9A5C", 26), 0.24)
        trait(trace(*crete, ferme=False), rgba("#FFE9B4", 235), 0.26)

    def dunes():
        loin = random.Random(4)
        for y, c1, c2, n in (
            (45.5, "#F2A77C", "#E58C68", 7),
            (49, "#E98350", "#C95C3C", 5),
        ):
            pts = [(-2, y + 5)]
            for i in range(n + 1):
                pts.append(
                    (-2 + 104 * (i + 0.5) / (n + 1), y + loin.uniform(-2.2, 2.4))
                )
            pts.append((102, y + 4))
            courbe_ = lisser(pts, 8)
            remplir(
                trace(*courbe_, (102, SOL + 2), (-2, SOL + 2)),
                degrade(0, y - 3, 0, SOL + 2, c1, c2),
            )
            trait(trace(*courbe_, ferme=False), rgba("#FFE7BC", 130), 0.2)
        dune(
            [
                (-4, 58),
                *lisser(
                    [(-3, 47), (6, 41.6), (15, 40.4), (24, 45.6), (36, 51.8), (47, 55)],
                    8,
                ),
                (47, 58),
            ],
            [(13.4, 40.2), (11.6, 45), (15.4, 49), (13, 53), (15, 57)],
            degrade(-3, 40, 16, 57, "#FFB46A", "#F0803A", "#DE5F2A"),
            degrade(12, 40, 34, 57, "#8E2C34", "#5C1E3A"),
            8,
            46,
        )
        contour = [
            (17, 60),
            *lisser(
                [
                    (18, 55.6),
                    (30, 50),
                    (42, 41.6),
                    (54, 30.6),
                    (64, 20.6),
                    (71.6, 13.6),
                    (76, 12.4),
                    (83, 16.4),
                    (92, 21.6),
                    (104, 25),
                ],
                8,
            ),
            (104, 60),
        ]
        arete = [
            (74.6, 12.3),
            (72.4, 18),
            (68.2, 23.4),
            (69.4, 29),
            (74.6, 34.4),
            (74.4, 40),
            (67.6, 45.6),
            (63.4, 50.6),
            (65, 58),
        ]
        dune(
            contour,
            arete,
            degrade(28, 22, 72, 58, "#FFC070", "#F98F40", "#EC6A28", "#CF4A20"),
            degrade(72, 14, 100, 58, "#A5353A", "#7A2438", "#4A1838"),
            5,
            420,
        )
        # Marcheurs sur l'arête et leurs traces
        crete = lisser(arete, 10)
        pas = QPainterPath()
        for x, y in crete[22:76:2]:
            pas.addEllipse(QPointF(x - 0.35, y), 0.12, 0.07)
        remplir(pas, rgba("#8A3018", 170))
        for i, c in (
            (25, "#FFF3DC"),
            (29, "#2E6FB0"),
            (34, "#F4D04A"),
            (47, "#E33E4A"),
            (52, "#FFFFFF"),
        ):
            x, y = crete[i]
            e = 0.6 + 0.012 * i
            remplir(
                trace(
                    (x - 0.28 * e, y - 1.5 * e),
                    (x + 0.28 * e, y - 1.5 * e),
                    (x + 0.2 * e, y),
                    (x - 0.2 * e, y),
                ),
                "#33222C",
            )
            ovale(x, y - 1.3 * e, 0.34 * e, 0.5 * e, c)
            ovale(x, y - 2.02 * e, 0.22 * e, 0.24 * e, "#5A3426")
        brume(46, 10, "#FFC79A", 110)
        # Buissons de nara et d'acacias au pied des dunes
        alea = random.Random(9)
        for _ in range(nombre(60)):
            x, r = alea.uniform(-1, 101), alea.uniform(0.35, 1.0)
            halo(x + 1.0 * r, SOL + 0.5, 2.2 * r, 0.4, "#7A4A50", 150)
            feuillu(
                x,
                SOL - 0.2 * r,
                r * 1.3,
                r * 0.75,
                "#4A4A3A",
                "#7C7A4A",
                "#D9BE74",
                alea,
                0.45,
            )

    # 1.4 -- Cuvette d'argile --------------------------------------------------

    def cuvette():
        remplir(
            rect(-1, SOL, 102, 46),
            degrade(0, SOL, 0, 100, "#FBD9B6", "#F8E6D2", "#EFE0DA", "#D9C3C9"),
        )
        alea = random.Random(21)
        rangs = 24 if detail else 10
        grille = []
        for j in range(rangs + 1):
            v = j / rangs
            k = 1.5 + 9.0 * v**1.15
            grille.append(
                [
                    (
                        50 + (i - 17) * k + alea.uniform(-0.38, 0.38) * k,
                        SOL
                        + 0.3
                        + 46 * v**1.55
                        + alea.uniform(-0.3, 0.3) * (0.25 + 2.6 * v),
                    )
                    for i in range(35)
                ]
            )
        fentes, reflets_ = QPainterPath(), QPainterPath()
        for j in range(rangs):
            for i in range(34):
                x, y = grille[j][i]
                if not -8 < x < 108:
                    continue
                for xb, yb in ((grille[j][i + 1]), (grille[j + 1][i + (j % 2)])):
                    fentes.moveTo(x, y)
                    fentes.quadTo((x + xb) / 2 + 0.3, (y + yb) / 2, xb, yb)
                    reflets_.moveTo(x, y + 0.22)
                    reflets_.quadTo(
                        (x + xb) / 2 + 0.3, (y + yb) / 2 + 0.22, xb, yb + 0.22
                    )
                if alea.random() < 0.3:
                    remplir(
                        trace(
                            grille[j][i],
                            grille[j][i + 1],
                            grille[j + 1][i + 1],
                            grille[j + 1][i],
                        ),
                        rgba(alea.choice(("#FFFFFF", "#FFF3E0", "#D6B6B8")), 70),
                    )
        trait(reflets_, rgba("#FFFFFF", 150), 0.16)
        trait(fentes, rgba("#A9807E", 150), 0.18)
        halo(SOLEIL[0], SOL + 1, 34, 7, "#FFE9BE", 170)

    def ramure(graine):
        """Charpente d'un acacia mort : liste de rameaux (points, largeurs)."""
        alea, rameaux = random.Random(graine), []

        def pousser(x, y, a, l, w, n):
            pts = [(x, y)]
            for k in range(3):
                a += alea.uniform(-0.28, 0.28)
                x, y = x + l / 3 * math.cos(a), y + l / 3 * math.sin(a)
                pts.append((x, y))
            rameaux.append((lisser(pts, 4), (w, w * 0.62)))
            if n:
                for s in (-1, 1) if alea.random() < 0.85 else (alea.choice((-1, 1)),):
                    pousser(
                        x,
                        y,
                        a + s * alea.uniform(0.25, 0.75),
                        l * alea.uniform(0.55, 0.82),
                        w * 0.6,
                        n - 1,
                    )

        pousser(
            0,
            0,
            -math.pi / 2 + alea.uniform(-0.15, 0.15),
            5.2,
            0.85,
            4 if detail else 3,
        )
        return rameaux

    def acacia_mort(x, y, e, graine, sens=1):
        rameaux = ramure(graine)
        ux = (x - SOLEIL[0]) / 26
        with repere(x, y, e, 0, sens):
            painter.save()  # ombre portée, couchée à l'opposé du soleil
            painter.shear(-ux * sens * 1.4, 0)
            painter.scale(1, -0.3)
            for axe, larg in rameaux:
                remplir(ruban(axe, larg), rgba("#7A5A78", 120))
            painter.restore()
            remplir(
                trace(
                    (-1.5, 0.3),
                    (-0.8, -0.2, -0.8, -1.4),
                    (0.8, -1.4),
                    (0.8, -0.2, 1.7, 0.3),
                ),
                "#1E1218",
            )
            for axe, larg in rameaux:
                remplir(ruban(axe, larg), "#24141A")
                remplir(
                    ruban(
                        axe,
                        larg,
                        *((-1, -0.35) if sens * (x - SOLEIL[0]) > 0 else (0.35, 1))
                    ),
                    "#A8603A",
                )

    # 1.5 -- Arbre à carquois --------------------------------------------------

    def arbre_a_carquois():
        alea = random.Random(71)
        # Butte de dolérite
        remplir(
            trace(
                (-4, 80), (8, 78, 18, 80, 24, 86), (30, 92, 30, 98, 31, 101), (-4, 101)
            ),
            "#2C1A28",
        )
        for x, y, r in (
            (-3, 81, 4),
            (-3, 93, 5),
            (-2, 101, 5),
            (1, 79, 4.4),
            (21, 83.4, 3.6),
            (-1, 86.4, 5),
            (25.4, 89, 3.6),
            (7, 86, 4.6),
            (16.4, 87.6, 5.2),
            (3, 93.6, 5.6),
            (12.4, 95, 5),
            (22, 96, 5.4),
            (30, 97.4, 3.4),
            (5, 101, 5.4),
            (16.6, 102, 4.8),
        ):
            rocher(x, y, r, r * 0.78, "#EE9C62", "#9C523C", "#2C1A28", alea)
        # Tronc trapu à l'écorce dorée
        tronc = trace(
            (6.6, 81),
            (8.6, 74, 8.6, 66, 9.2, 57),
            (13.2, 57),
            (13.4, 66, 14.8, 75, 17.6, 82),
            (12, 80.6, 6.6, 81),
        )
        remplir(tronc, degrade(7, 0, 17, 0, "#7E5236", "#C98F4E", "#F4CE86", "#FFE6A8"))
        with decoupe(tronc):
            for _ in range(nombre(46)):  # plaques d'écorce
                x, y = alea.uniform(7, 17), alea.uniform(57, 82)
                l, h = alea.uniform(0.5, 1.5), alea.uniform(1.2, 3.4)
                remplir(
                    trace(
                        (x, y),
                        (x + l, y + h * 0.3),
                        (x + l * 0.7, y + h),
                        (x - l * 0.3, y + h * 0.8),
                    ),
                    rgba(alea.choice(("#8C5A38", "#FFF0BE", "#B87C42")), 105),
                )
        bouts = []

        def fourche(x, y, a, l, w, n):
            xb, yb = x + l * math.cos(a), y + l * math.sin(a)
            axe = lisser([(x, y), ((x + xb) / 2 + 0.25, (y + yb) / 2), (xb, yb)], 4)
            remplir(ruban(axe, (w, w * 0.72)), "#A87444")
            remplir(ruban(axe, (w, w * 0.72), 0.1, 0.95), "#FFDC98")
            if n == 0:
                bouts.append((xb, yb, a))
                return
            for s in (-1, 1):
                fourche(
                    xb,
                    yb,
                    a + s * alea.uniform(0.24, 0.46),
                    l * alea.uniform(0.7, 0.84),
                    w * 0.72,
                    n - 1,
                )

        for a, l in (
            (-2.45, 3.2),
            (-2.05, 4.0),
            (-1.57, 4.5),
            (-1.1, 4.0),
            (-0.7, 3.2),
        ):
            fourche(11.2 + 1.4 * math.cos(a), 58.4, a, l, 1.05, 4 if detail else 3)
        bouts.sort(key=lambda b: b[1])
        for x, y, a in bouts:  # rosettes de feuilles charnues
            for k in range(9):
                b = a + (k - 4) * 0.36 + alea.uniform(-0.1, 0.1)
                plume(
                    x,
                    y,
                    math.degrees(b),
                    2.4 * alea.uniform(0.8, 1.1),
                    0.27,
                    ("#4F6E52", "#7E9A62", "#C7CE84", "#F2E4A0")[
                        min(
                            3,
                            max(
                                0,
                                int(
                                    2
                                    + 2.2 * math.cos(b + 0.5)
                                    + alea.uniform(-0.8, 0.8)
                                ),
                            ),
                        )
                    ],
                )
            if alea.random() < 0.3:
                ligne(
                    x, y, x + 1.2 * math.cos(a), y + 2.4 * math.sin(a), "#FFD23E", 0.5
                )

    # 1.6 -- Welwitschia -------------------------------------------------------

    def welwitschia(x, y, e):
        alea = random.Random(35)
        with repere(x, y, e):
            halo(1, 1.6, 17, 3.6, "#7A5A78", 200)
            lanieres = []
            n = 17 if detail else 11
            for i in range(n):
                a = math.pi * (i + 0.5) / n
                c, s = math.cos(a), math.sin(a)
                c = math.copysign(abs(c) ** 0.7, c)
                l, haut = alea.uniform(9, 15) * (0.75 + 0.25 * abs(c)), alea.uniform(
                    3.0, 6.6
                ) * (0.45 + 0.55 * abs(c))
                lanieres.append(
                    (
                        s,
                        c,
                        [
                            (c * 1.6, -1.0 + s * 0.9),
                            (c * l * 0.3, -haut + s),
                            (c * l * 0.66, -haut * 0.5 + s * 2.4),
                            (c * l * 0.92, 0.4 + s * 3.4),
                            (c * l * 1.06, -0.5 + s * 3.2),
                            (c * l * 1.0, -1.3 + s * 3.0),
                        ],
                    )
                )
            for s, c, pts in sorted(lanieres, key=lambda t: t[0]):
                axe = lisser(pts, 7)
                w = alea.uniform(1.0, 1.7)
                vert = alea.choice(("#3B7450", "#4F8A50", "#2C6048", "#6B9C54"))
                larg = (w * 0.75, w, w * 1.05, w * 0.8, w * 0.45, 0.1)
                remplir(ruban(axe, larg), rgba("#1C3A34", 255))
                remplir(
                    ruban(axe, larg, -0.92, 0.8),
                    degrade(
                        pts[0][0],
                        0,
                        pts[3][0],
                        0,
                        vert,
                        vert,
                        mix(vert, "#C9A85A", 0.5),
                        "#A8683E",
                    ),
                )
                remplir(
                    ruban(axe, larg, *((-0.85, -0.2) if c > 0 else (0.1, 0.72))),
                    rgba("#E6EE9C", 95),
                )
                if detail:
                    for d in (-0.5, -0.15, 0.2, 0.52):
                        trait(
                            ruban(axe[2:-4], (w * 0.9, w), d, d + 0.01),
                            rgba("#173A30", 90),
                            0.06,
                        )
            remplir(
                trace(
                    (-3.4, -0.8),
                    (-2.4, -2.6, 2.4, -2.6, 3.4, -0.8),
                    (2.0, 0.6, -2.0, 0.6, -3.4, -0.8),
                ),
                degrade(0, -2.4, 0, 0.6, "#9C6A4A", "#4A2C2C"),
            )
            for cx, h, r in (
                (-2.7, 2.6, 0.5),
                (2.6, 2.8, 0.52),
                (-1.5, 4.0, 0.58),
                (1.4, 4.2, 0.6),
                (-0.1, 3.4, 0.66),
                (-2.0, 1.9, 0.5),
                (0.9, 2.2, 0.54),
            ):  # cônes
                courbe(
                    cx * 0.6,
                    -1.4,
                    cx * 0.9,
                    -1.6 - h * 0.5,
                    cx,
                    -1.2 - h,
                    "#7A4A36",
                    0.26,
                )
                ovale(
                    cx,
                    -1.7 - h,
                    r,
                    r * 1.75,
                    degrade(cx - r, 0, cx + r, 0, "#F7A46A", "#D8553C", "#8E2C34"),
                )
                if detail:
                    for k in range(-3, 4):
                        courbe(
                            cx - r * 0.8,
                            -1.7 - h + k * r * 0.42,
                            cx,
                            -1.7 - h + k * r * 0.42 + 0.22,
                            cx + r * 0.8,
                            -1.7 - h + k * r * 0.42,
                            rgba("#7A2430", 150),
                            0.08,
                        )

    # 1.7 -- Oryx --------------------------------------------------------------

    def oryx(x, y, e):
        robe = degrade(-14, -26, 12, -10, "#F3DDBE", "#D9B490", "#B98C70", "#8E6458")
        noir, blanc = "#1C141C", "#FFF6E6"
        with repere(x, y, e):
            painter.save()  # ombre au sol
            painter.shear(-1.2, 0)
            remplir(
                trace(
                    (-9, 0.4), (-6, 4.4, 6, 5.4, 17, 4.6), (22, 3, 14, -0.4, 10, 0.2)
                ),
                rgba("#7A5A78", 120),
            )
            painter.restore()

            def patte(pts, larg, fond):
                axe = lisser(pts, 8)
                n = len(axe)
                remplir(
                    ruban(axe, larg),
                    degrade(-10, 0, 12, 0, "#FFFDF6", fond) if fond == blanc else fond,
                )
                remplir(
                    ruban(axe[: int(n * 0.46)], (larg[0], larg[1], larg[1] * 0.66)),
                    noir,
                )
                trait(
                    ruban(
                        axe[1 : int(n * 0.44)],
                        (larg[0], larg[1], larg[1] * 0.66),
                        -0.95,
                        -0.9,
                    ),
                    rgba("#D98E62", 200),
                    0.16,
                )
                remplir(
                    ruban(
                        axe[int(n * 0.6) : int(n * 0.78)],
                        (larg[2] * 0.62, larg[3] * 0.62),
                        0.0,
                        1.35,
                    ),
                    noir,
                )
                xb, yb = axe[-1]
                remplir(
                    trace(
                        (xb - 0.9, yb - 0.9),
                        (xb + 0.62, yb - 0.9),
                        (xb + 0.85, yb + 0.25),
                        (xb - 1.35, yb + 0.25),
                    ),
                    noir,
                )

            # Pattes du second plan
            patte(
                [(-5.4, -12), (-5.2, -7.6), (-5.6, -3.4), (-5.4, 0)],
                (1.7, 1.3, 0.8, 0.62),
                "#C9B4A6",
            )
            patte(
                [(7.0, -13), (6.2, -8.6), (7.6, -4.6), (7.0, 0)],
                (2.2, 1.5, 0.8, 0.62),
                "#C9B4A6",
            )
            # Pattes du premier plan, engagées sous le corps
            patte(
                [(-8.4, -13.6), (-8.2, -7.8), (-8.7, -3.4), (-8.6, 0.4)],
                (2.9, 1.7, 0.86, 0.72),
                blanc,
            )
            patte(
                [(9.0, -14.6), (8.7, -8.8), (10.5, -4.8), (9.9, 0.4)],
                (3.2, 1.9, 0.88, 0.72),
                blanc,
            )
            # Queue
            trait(
                trace((11.0, -19), (13.4, -16.5, 13.0, -12, 13.2, -10), ferme=False),
                noir,
                0.7,
            )
            remplir(
                trace(
                    (12.5, -11),
                    (12, -7, 12.6, -4, 13.8, -2.4),
                    (14.8, -5, 14.6, -9, 13.8, -11.4),
                ),
                noir,
            )
            # Corps et encolure
            corps = trace(
                (-7.0, -22.8),
                (-3, -22.0, 3, -21.8, 7.4, -22.4),
                (10.4, -22.6, 12.0, -20.4, 11.8, -17.4),
                (11.6, -14.4, 10.8, -12.4, 9.4, -10.6),
                (6.6, -11.4, 0, -9.0, -5.4, -10.0),
                (-9.2, -10.8, -11.4, -13.6, -12.0, -17.2),
                (-12.6, -20.4, -13.6, -23.4, -14.6, -25.8),
                (-13.8, -30, -11.6, -30.6),
                (-10.4, -27.6, -9.4, -24.4, -7.0, -22.8),
            )
            remplir(corps, robe)
            with decoupe(corps):
                remplir(
                    trace(
                        (-7, -11.6),
                        (-3, -10.8, 2, -10.4, 6.6, -12.2),
                        (7, -8),
                        (-7, -8),
                    ),
                    blanc,
                )
                trait(
                    trace(
                        (-11.6, -15.0), (-6, -12.6, 2, -11.9, 9.8, -14.0), ferme=False
                    ),
                    noir,
                    1.3,
                )
                remplir(
                    trace(
                        (-12.4, -14.4),
                        (-10, -12.6, -7, -12.4, -5.2, -11.6),
                        (-5.0, -8),
                        (-12, -8),
                    ),
                    noir,
                )
                remplir(
                    trace((6.4, -9), (6.0, -13, 8.6, -15.6, 13, -14.2), (13, -9)), noir
                )
                halo(10.4, -17, 5, 6, "#6A3A48", 120)
                halo(-3, -21.4, 9, 2.6, "#FFF3D6", 190)
                halo(-6.4, -17, 3.4, 5, "#8E5E54", 100)
                trait(
                    trace((-14.4, -25.4), (-12.8, -21.6, -11.6, -17.4), ferme=False),
                    noir,
                    0.95,
                )
                trait(
                    trace((-6.8, -23.0), (2, -21.8, 9.6, -22.4), ferme=False), noir, 0.5
                )
                for d in (0, 1.1, 2.2):  # côtes et muscles, à peine marqués
                    courbe(
                        1 + d * 1.6,
                        -19.6,
                        0.2 + d * 1.6,
                        -16.8,
                        1.6 + d * 1.6,
                        -14.4,
                        rgba("#7E5448", 60),
                        0.3,
                    )
                courbe(5.8, -21, 4.6, -17, 6.6, -14, rgba("#6A3A48", 90), 0.5)
                courbe(-8.6, -21.6, -5.0, -18, -7.6, -13.6, rgba("#6A3A48", 80), 0.5)
                pelage(
                    [(-6, -20), (0, -19), (8, -19.4)],
                    2.6,
                    0.7,
                    1,
                    0.25,
                    ("#FFE9C6", "#B88C72"),
                    0.07,
                    3,
                    260,
                )
                pelage(
                    [(-12, -26), (-9.6, -20), (-8, -15)],
                    1.7,
                    0.7,
                    0.3,
                    1,
                    ("#FFE9C6", "#B88C72"),
                    0.07,
                    4,
                    130,
                )
            # Crinière
            trait(
                trace(
                    (-11.6, -30.4),
                    (-10.2, -26.8, -9.0, -24.4, -6.6, -22.8),
                    ferme=False,
                ),
                noir,
                0.62,
            )
            # Cornes annelées
            for dx, bout, c in (
                (0.5, (-3.6, -47.6), "#4A3438"),
                (-0.3, (-6.4, -48.6), noir),
            ):
                axe = lisser(
                    [
                        (-12.5 + dx, -31.4),
                        ((-12.5 + dx + bout[0]) / 2 - 0.7, -39.6),
                        bout,
                    ],
                    12,
                )
                remplir(ruban(axe, (0.72, 0.5, 0.06)), c)
                remplir(ruban(axe, (0.72, 0.5, 0.06), -0.8, -0.2), "#C08A5E")
                if detail:
                    for px, py in axe[1:15]:
                        ligne(
                            px - 0.5,
                            py + 0.1,
                            px + 0.5,
                            py - 0.25,
                            rgba("#0C080E", 190),
                            0.13,
                        )
            # Tête et masque
            remplir(
                trace(
                    (-11.4, -30.4),
                    (-9.6, -32.4, -7.6, -32.6),
                    (-8.4, -30.2, -10.8, -28.8),
                ),
                "#C79C7E",
            )
            remplir(
                trace(
                    (-10.9, -30.2),
                    (-9.6, -31.6, -8.4, -32),
                    (-9.2, -30.4, -10.6, -29.4),
                ),
                noir,
            )
            tete = trace(
                (-11.4, -31.0),
                (-12.6, -32.6, -14.0, -32.0, -14.8, -30.8),
                (-16.6, -28.8, -18.8, -26.6, -20.0, -25.2),
                (-20.8, -24.0, -20.0, -22.8, -18.6, -23.0),
                (-16.6, -23.4, -14.8, -24.2, -13.2, -25.2),
                (-11.2, -26.4, -10.6, -29, -11.4, -31.0),
            )
            remplir(tete, degrade(-18, -30, -11, -24, "#FFFDF4", blanc, "#D8BDA4"))
            with decoupe(tete):
                remplir(
                    trace(
                        (-14.6, -31.6), (-12.2, -32.6), (-12.4, -30.2), (-14.0, -29.4)
                    ),
                    noir,
                )
                remplir(
                    trace(
                        (-16.9, -29.4), (-14.9, -28.8), (-17.4, -25.4), (-19.6, -25.6)
                    ),
                    noir,
                )
                remplir(
                    trace(
                        (-13.2, -30.8),
                        (-11.8, -30.4),
                        (-13.2, -27, -15.0, -24.0),
                        (-16.2, -23.8),
                        (-14.6, -27, -13.2, -30.8),
                    ),
                    noir,
                )
            ovale(-14.2, -28.7, 0.52, 0.48, "#0B0810")
            ovale(-14.4, -28.9, 0.16, 0.16, "#FFFFFF")
            ovale(-19.7, -24.4, 0.3, 0.24, "#2A1A22")
            courbe(-19.9, -23.5, -18.8, -23.7, -17.9, -24.0, "#5A3C40", 0.16)
            # Liseré de lumière
            trait(
                trace((-20.0, -25.4), (-17.4, -28.6, -14.9, -31.0), ferme=False),
                "#FFF6D0",
                0.3,
            )
            trait(
                trace((-6.4, -22.95), (-1, -22.15, 4, -22.1, 8, -22.6), ferme=False),
                rgba("#FFE9B8", 230),
                0.26,
            )

    # 1.8 -- Drapeau -----------------------------------------------------------

    def drapeau():
        l, h = 19.5, 13.0
        with cadre_drapeau(l, h):
            remplir(trace((0, h), (0, 0), (l, 0)), "#002F6C")
            remplir(trace((l, 0), (l, h), (0, h)), "#009A44")
            for couleur, e in (("#FFFFFF", h / 3), ("#C8102E", h / 4)):
                painter.strokePath(
                    trace((-l * 0.2, h * 1.2), (l * 1.2, -h * 0.2), ferme=False),
                    QPen(QColor(couleur), e),
                )
            x, y = l * 0.2, h * 0.27235
            remplir(etoile(x, y, h / 6, 0.7577, 12), "#FFCD00")
            ovale(x, y, h * 0.0917, h * 0.0917, "#002F6C")
            ovale(x, y, h * 0.0833, h * 0.0833, "#FFCD00")

    # 1.9 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        montgolfiere(55, 12.5, 0.95, ("#E23D3A", "#FFD04A", "#FFF3DC"))
        montgolfiere(88, 7.6, 0.5, ("#2E6FB0", "#FFF3DC", "#F28A3C"))
        montgolfiere(29.6, 25.4, 0.4, ("#7A3A8E", "#FFD04A", "#FFF3DC"))
        dunes()
        cuvette()
        for x, y, e, g, s in (
            (49, 57.4, 0.5, 3, 1),
            (55, 58.4, 0.66, 8, -1),
            (30, 58.2, 0.62, 12, 1),
            (92, 60, 0.9, 5, 1),
            (37.5, 63.5, 1.35, 6, -1),
            (52, 68, 2.05, 14, 1),
        ):
            acacia_mort(x, y, e, g, s)
        painter.save()
        painter.translate(2.6, 0)
        arbre_a_carquois()
        painter.restore()
        oryx(77.5, 93.4, 1.06)
        welwitschia(40, 92, 0.98)
        assombrir_bords("#2A0A20", 95)
        drapeau()
    finally:
        painter.restore()
