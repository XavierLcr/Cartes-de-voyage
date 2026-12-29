################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.192 – Rwanda                                                             #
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


def draw_rwanda_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    Chaque année, le Rwanda donne officiellement un nom aux bébés gorilles des montagnes : c'est la
    fête de Kwita Izina, inspirée de la cérémonie des nouveau-nés humains. Ici, le dos argenté
    présente fièrement son petit, la mère écrase une larme et les singes dorés mettent l'ambiance.
    Le cadeau de naissance arrive en parachute, largué par un drone : le pays livre ainsi du sang
    et des médicaments à ses hôpitaux depuis 2016. Au fond, les mille collines en terrasses et les
    volcans des Virunga ; frise d'imigongo, l'art géométrique rwandais.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (53.0, 27.0)
    # Zones sans pétales : les cinq visages et le cadeau
    VISAGES = (
        (53, 23, 11),
        (53, 56, 13),
        (85, 63, 12),
        (18, 59, 8),
        (29, 76, 8),
        (80, 28, 9),
    )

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

    # 1.2 -- Les mille collines ------------------------------------------------

    def membre(points, largeurs, couleur):
        """Bras ou jambe, articulation arrondie."""
        p = ruban(lisser(points, 8), largeurs)
        for k, q in enumerate(points):  # articulations rondes
            r = largeurs[round(k * (len(largeurs) - 1) / (len(points) - 1))]
            p.addEllipse(QPointF(*q), r, r)
        p.setFillRule(Qt.FillRule.WindingFill)
        remplir(p, couleur)

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 64),
            degrade(0, 0, 0, 52, "#1E8EC2", "#6EC6DA", "#D2EEC2", "#FFF2AE"),
        )
        x, y = SOLEIL
        rayons(x, y, 20, 110, "#FFFBD2", 62)
        halo(x, y, 32, 30, "#FFF6B2", 240)
        ovale(x, y, 14.0, 14.0, "#FFFBE2")

    def volcans():
        """Virunga : cônes bleutés, nuage en soucoupe sur le plus haut."""
        for pts, haut, bas in (
            (
                [
                    (60, 56),
                    (72, 45.0),
                    (80, 36.0),
                    (83.4, 33.6),
                    (87, 34.0),
                    (94, 43.0),
                    (106, 50),
                ],
                "#5E86B2",
                "#B2DAD2",
            ),
            (
                [
                    (-6, 50),
                    (4, 40.0),
                    (12, 31.0),
                    (15.4, 28.4),
                    (19, 29.0),
                    (27, 38.0),
                    (40, 48),
                    (50, 55),
                ],
                "#4E76AA",
                "#B2DAD2",
            ),
        ):
            axe = lisser(pts, 7)
            forme = trace(*axe, (axe[-1][0], 62), (axe[0][0], 62))
            remplir(forme, degrade(0, pts[3][1], 0, 58, haut, bas))
            with decoupe(forme):
                for k in range(9):
                    x = pts[3][0]
                    courbe(
                        x + 0.6 * (k - 4),
                        pts[3][1],
                        x + 2.4 * (k - 4),
                        42,
                        x + 6.0 * (k - 4),
                        60,
                        rgba("#2E4E8E", 60),
                        0.4,
                    )
        nuage(
            16.0, 28.6, 17.0, 5.6, "#FFFFFF", "#F6F6EA", "#A8CADA", random.Random(3), 9
        )
        nuage(
            84.4, 33.8, 9.0, 3.2, "#FFFFFF", "#F6F6EA", "#A8CADA", random.Random(5), 7
        )

    def colline(pts, base, tons, rangs, graine):
        """Colline en terrasses : talus clairs, thé et maisons."""
        axe = lisser(pts, 7)
        forme = trace(*axe, (axe[-1][0], base), (axe[0][0], base))
        haut = min(y for _, y in axe)
        remplir(forme, degrade(0, haut, 0, base, *tons))
        alea = random.Random(graine)
        with decoupe(forme):
            for k in range(1, rangs + 1):
                d = (base - haut) * (k / (rangs + 1)) ** 1.15
                ligne_ = [
                    (x, y + d * (1 + 0.05 * math.sin(0.09 * x + 2 * k))) for x, y in axe
                ]
                trait(
                    trace(*[(x, y + 0.5) for x, y in ligne_], ferme=False),
                    rgba("#0E5E4E", 90),
                    0.7,
                )
                trait(trace(*ligne_, ferme=False), rgba("#E2F28E", 190), 0.42)
            for _ in range(nombre(26)):
                i = alea.randrange(len(axe))
                x, y = axe[i][0], axe[i][1] + alea.uniform(1.5, 0.8 * (base - haut))
                feuillu(
                    x,
                    y,
                    alea.uniform(0.8, 1.7),
                    alea.uniform(0.5, 0.9),
                    "#0E6A4E",
                    "#2E9E5A",
                    "#A2DE6E",
                    alea,
                    0.6,
                )

    def maisonnette(x, y, e, c):
        with repere(x, y, e):
            remplir(
                rect(-2.4, -2.6, 4.8, 2.8),
                degrade(-2.4, 0, 2.4, 0, "#FFE8C2", "#D2A27E"),
            )
            remplir(trace((-3.2, -2.4), (-2.0, -4.6), (2.0, -4.6), (3.2, -2.4)), c)
            remplir(rect(-0.6, -1.8, 1.2, 2.0), "#7E3E32")

    def bananier(x, y, e):
        with repere(x, y, e):
            remplir(
                ruban([(0, 0), (0.3, -4), (0, -8)], (0.8, 0.6, 0.5)),
                degrade(-1, 0, 1, 0, "#A8C25E", "#5E8E3E"),
            )
            for a, l in (
                (-160, 6.0),
                (-130, 7.4),
                (-100, 7.8),
                (-74, 7.6),
                (-44, 7.2),
                (-16, 6.0),
            ):
                plume(0, -7.8, a, l, 1.3, "#2E9E52" if a % 4 else "#5EC25E", "#D2F28E")

    def collines():
        colline(
            [
                (-4, 50.0),
                (10, 47.0),
                (26, 51.0),
                (42, 47.0),
                (60, 51.0),
                (76, 47.6),
                (104, 51),
            ],
            70,
            ("#8ECE8E", "#5EB67E"),
            6,
            2,
        )
        brume(48, 12, "#FFFBD2", 130)
        colline(
            [
                (-4, 59.0),
                (14, 62.0),
                (30, 57.0),
                (46, 63.0),
                (64, 58.0),
                (82, 62.0),
                (104, 57),
            ],
            82,
            ("#6EC26E", "#2E9E62"),
            6,
            3,
        )
        for x, y, e, c in (
            (33.0, 61.6, 0.7, "#C24E3E"),
            (26.0, 64.0, 0.8, "#3E7EA2"),
            (68.4, 62.4, 0.76, "#C24E3E"),
        ):
            maisonnette(x, y, e, c)
        colline(
            [(-4, 74.0), (16, 72.0), (40, 77.0), (66, 73.0), (104, 76)],
            96,
            ("#5EBE5E", "#1E8E52"),
            4,
            4,
        )
        bananier(33.4, 76.6, 0.9)
        bananier(76.0, 74.0, 1.0)
        herbes(
            200,
            (-2, 82, 102, 95),
            2.4,
            ("#1E7E4E", "#4EB25A", "#A2E26E"),
            random.Random(8),
            0.1,
        )

    # 1.3 -- Le drone et le cadeau ---------------------------------------------

    def drone():
        """Petit avion sans pilote, ailes rouges et blanches."""
        with repere(85.6, 8.0, 1.0, -8):
            remplir(
                trace((-1.6, -0.4), (-8.6, -5.0), (-6.4, -5.2), (2.0, -0.8)), "#D2DAE6"
            )
            fuselage = trace(
                (-8.0, -0.4),
                (-3.0, -1.6, 4.0, -1.5),
                (8.6, -1.4, 8.8, 0.2),
                (7.0, 1.8, 2.0, 1.6),
                (-4.0, 1.4, -8.0, 0.4),
            )
            remplir(fuselage, degrade(0, -1.6, 0, 1.8, "#FFFFFF", "#E2E8F2", "#A2AEC6"))
            remplir(
                trace((3.0, -0.2), (-3.0, 6.2), (-0.4, 6.4), (6.0, 0.4)),
                degrade(0, 0, 0, 6, "#FFFFFF", "#E2E8F2"),
            )
            remplir(trace((-1.8, 4.9), (-3.0, 6.2), (-0.4, 6.4), (0.6, 5.2)), "#E2344E")
            remplir(
                trace((-7.6, 0), (-10.4, -3.6), (-9.0, -3.8), (-5.4, -0.6)), "#E2344E"
            )
            ovale(6.4, -0.3, 1.0, 0.7, "#2E3E62")
            for d in (-1.6, 0, 1.6):
                ligne(-10.0, d, -13.6 - abs(d), d, rgba("#FFFFFF", 200), 0.4)

    def colis():
        """Cadeau sous un parachute de papier."""
        with repere(80.6, 31.6, 0.98, 7):
            for x in (-6.4, -2.2, 2.2, 6.4):
                ligne(x, -8.2, 0.24 * x, 0, "#FFFFFF", 0.3)
            voile = trace(
                (-7.0, -8.0),
                (-7.0, -16.4, 0, -16.6),
                (7.0, -16.4, 7.0, -8.0),
                (4.8, -9.4, 2.4, -8.0),
                (0, -9.4, -2.4, -8.0),
                (-4.8, -9.4, -7.0, -8.0),
            )
            remplir(voile, "#FFFFFF")
            with decoupe(voile):
                for a, b in ((-7.4, -4.6), (-1.6, 1.6), (4.6, 7.4)):
                    remplir(trace((0, -17), (a, -7), (b, -7)), "#F2465E")
                painter.fillRect(
                    QRectF(-8, -17, 16, 10),
                    degrade(
                        -8,
                        0,
                        8,
                        0,
                        rgba("#FFFFFF", 90),
                        rgba("#FFFFFF", 0),
                        rgba("#2E3E7E", 70),
                    ),
                )
            remplir(
                rect(-2.9, -0.4, 5.8, 5.0),
                degrade(-3, 0, 3, 0, "#FFE28E", "#F2B23E", "#D28A2E"),
            )
            remplir(rect(-0.6, -0.4, 1.2, 5.0), "#2E9EC2")
            remplir(rect(-2.9, 1.5, 5.8, 1.0), "#2E9EC2")
            for s in (-1, 1):
                remplir(
                    trace(
                        (0, -0.4),
                        (1.0 * s, -2.6, 2.8 * s, -2.0),
                        (2.8 * s, -0.4, 0, -0.4),
                    ),
                    "#2E9EC2",
                )

    # 1.4 -- Les gorilles ------------------------------------------------------

    POIL = ("#7E7A96", "#4E4866", "#322C46", "#1E1A2E")
    PEAU = ("#6E5E72", "#4A3E54", "#2E2638")

    def tete_gorille(humeur, crete=1.0):
        """Origine au centre du visage, tournée vers nous."""
        clair, moyen, sombre = POIL[:3]
        for s in (-1, 1):
            ovale(7.4 * s, 0.4, 1.4, 1.9, PEAU[1])
            ovale(7.3 * s, 0.5, 0.7, 1.1, PEAU[0])
        crane = trace(
            (-7.4, 3.0),
            (-8.8, -4.0, -4.6, -8.0),
            (0, -8.0 - 4.6 * crete, 4.6, -8.0),
            (8.8, -4.0, 7.4, 3.0),
            (5.4, 9.4, 0, 9.4),
            (-5.4, 9.4, -7.4, 3.0),
        )
        remplir(crane, degrade(0, -11, 0, 8, clair, moyen, sombre))
        pelage(
            [
                (-6.4, -2.4),
                (-3.6, -6.8),
                (0, -7.6 - 1.6 * crete),
                (3.6, -6.8),
                (6.4, -2.4),
            ],
            0.8,
            2.6,
            0.0,
            -0.8,
            (rgba(clair, 170), sombre, moyen),
            0.3,
            3,
            80,
        )
        visage = trace(
            (-5.4, -3.4),
            (-3.0, -5.2, 0, -4.0),
            (3.0, -5.2, 5.4, -3.4),
            (6.4, -0.6, 5.2, 1.6),
            (6.6, 4.0, 5.4, 6.4),
            (3.0, 9.0, 0, 9.0),
            (-3.0, 9.0, -5.4, 6.4),
            (-6.6, 4.0, -5.2, 1.6),
            (-6.4, -0.6, -5.4, -3.4),
        )
        remplir(visage, degrade(0, -5, 0, 9, *PEAU[:2]))
        halo(0, 5.8, 4.6, 2.6, "#8E7A8E", 170)
        # Arcade
        remplir(
            trace(
                (-5.6, -2.0),
                (-3.2, -4.4, 0, -2.9),
                (3.2, -4.4, 5.6, -2.0),
                (3.2, -2.9, 0, -1.7),
                (-3.2, -2.9, -5.6, -2.0),
            ),
            PEAU[2],
        )
        for s in (-1, 1):
            if humeur == "ravi":
                courbe(1.6 * s, 0.3, 3.0 * s, -1.5, 4.4 * s, 0.3, "#120E1A", 0.7)
            else:
                ovale(2.9 * s, -0.5, 1.5, 1.45, "#FFFFFF")
                d = 0.4 if humeur == "ebloui" else 0.0
                ovale(2.9 * s + d, -0.8, 1.05, 1.1, "#8E4E1E")
                ovale(2.9 * s + d, -0.8, 0.66, 0.72, "#120E1A")
                ovale(2.9 * s + d - 0.4, -1.3, 0.36, 0.38, "#FFFFFF")
        # Nez en cœur
        nez = trace(
            (0, 1.2),
            (1.4, 0.4, 2.7, 1.8),
            (3.2, 3.4, 1.6, 3.9),
            (0.6, 3.9, 0, 3.3),
            (-0.6, 3.9, -1.6, 3.9),
            (-3.2, 3.4, -2.7, 1.8),
            (-1.4, 0.4, 0, 1.2),
        )
        remplir(nez, PEAU[2])
        for s in (-1, 1):
            ovale(1.4 * s, 2.6, 0.72, 0.6, "#120E1A")
        if humeur == "ebloui":
            remplir(
                trace(
                    (-2.4, 5.2),
                    (0, 5.8, 2.4, 5.2),
                    (2.0, 8.2, 0, 8.2),
                    (-2.0, 8.2, -2.4, 5.2),
                ),
                "#7E1E32",
            )
            ovale(0, 7.4, 1.2, 0.6, "#FF8E9E")
            remplir(rect(-0.9, 5.4, 1.8, 0.7), "#FFFFFF")
        else:
            courbe(-3.2, 5.4, 0, 8.0, 3.2, 5.4, "#120E1A", 0.6)
        if humeur != "ravi":
            for s in (-1, 1):
                ovale(4.4 * s, 4.0, 1.1, 0.7, rgba("#F27E8E", 110))

    def main_gorille(x, y, angle, e=1.0):
        with repere(x, y, e, angle):
            for k in range(4):
                membre(
                    [(-1.8 + 1.2 * k, 0), (-2.2 + 1.45 * k, -2.8)], (0.9, 0.7), PEAU[1]
                )
            ovale(0, 0.4, 2.6, 2.2, PEAU[1])
            ovale(0, 0.6, 1.7, 1.4, PEAU[0])

    def pere():
        """Dos argenté debout, bras levés. Pieds à 0."""
        clair, moyen, sombre, noir = POIL
        ovale(0, 0.6, 21, 2.4, rgba("#0E3E3E", 130))
        for s in (-1, 1):  # jambes courtes, cuisses argentées
            membre(
                [(6.0 * s, -13.0), (10.0 * s, -8.0), (8.0 * s, -2.6)],
                (6.4, 5.4, 4.0),
                degrade(0, -18, 0, 0, "#C2C6D6", "#8E8EA6", sombre),
            )
            ovale(9.6 * s, -0.9, 5.4, 2.0, PEAU[1])
            for k in range(4):
                ovale(
                    9.6 * s + s * (1.6 + 0.0) + 1.5 * (k - 1.5), 0.2, 0.8, 0.7, PEAU[0]
                )
        for s in (-1, 1):  # bras levés
            membre(
                [
                    (12.6 * s, -33.0),
                    (19.0 * s, -40.6),
                    (14.0 * s, -50.0),
                    (7.6 * s, -57.0),
                ],
                (6.4, 5.4, 4.4, 3.2),
                degrade(0, -58, 0, -30, moyen, clair, moyen, sombre),
            )
            pelage(
                [(15.6 * s, -36.0), (20.0 * s, -41.0), (15.6 * s, -48.0)],
                2.2,
                3.0,
                0.5 * s,
                0.9,
                (rgba(clair, 150), rgba(noir, 150)),
                0.3,
                5 + s,
                60,
            )
        tronc = trace(
            (-13.4, -12.0),
            (-18.0, -26.0, -16.4, -34.0),
            (-13.0, -40.0, 0, -40.0),
            (13.0, -40.0, 16.4, -34.0),
            (18.0, -26.0, 13.4, -12.0),
            (7.0, -4.6, 0, -4.6),
            (-7.0, -4.6, -13.4, -12.0),
        )
        remplir(tronc, degrade(-17, 0, 17, 0, sombre, moyen, clair, moyen, sombre))
        pelage(
            [(-15.0, -30.0), (-15.6, -22.0), (-12.0, -12.0)],
            1.8,
            3.0,
            -0.3,
            0.95,
            (rgba(clair, 140), rgba(noir, 160)),
            0.3,
            7,
            70,
        )
        pelage(
            [(15.0, -30.0), (15.6, -22.0), (12.0, -12.0)],
            1.8,
            3.0,
            0.3,
            0.95,
            (rgba(clair, 140), rgba(noir, 160)),
            0.3,
            8,
            70,
        )
        # Pectoraux et ventre nus
        remplir(
            trace(
                (-10.0, -33.0),
                (0, -36.0, 10.0, -33.0),
                (11.4, -26.4, 6.0, -24.6),
                (0, -24.0, -6.0, -24.6),
                (-11.4, -26.4, -10.0, -33.0),
            ),
            degrade(0, -35, 0, -24, PEAU[0], PEAU[1]),
        )
        courbe(0, -33.4, 0.4, -28.6, 0, -24.8, PEAU[2], 0.6)
        for s in (-1, 1):
            courbe(1.4 * s, -25.0, 6.4 * s, -23.4, 10.0 * s, -27.0, PEAU[2], 0.6)
        ovale(
            0, -15.4, 9.4, 8.0, radial(-2, -18, 11, PEAU[0], PEAU[1], rgba(PEAU[1], 0))
        )
        ovale(0, -12.6, 0.8, 0.6, PEAU[2])
        with repere(0, -40.6, 1.24):
            tete_gorille("ravi", 1.0)

    def bebe():
        """Tenu à bout de bras, il tend les mains vers le cadeau. Origine à l'assise."""
        clair, moyen, sombre = POIL[:3]
        membre(
            [(4.6, -7.4), (9.6, -10.0), (14.0, -13.4)],
            (2.2, 1.9, 1.5),
            degrade(4, 0, 14, 0, moyen, clair),
        )
        membre(
            [(-4.4, -7.4), (-9.6, -8.6), (-12.6, -13.0)],
            (2.2, 1.9, 1.5),
            degrade(-13, 0, -4, 0, clair, moyen),
        )
        main_gorille(14.8, -14.4, 46, 0.76)
        main_gorille(-13.0, -14.2, -20, 0.76)
        for s in (-1, 1):
            membre(
                [(3.0 * s, -1.4), (6.6 * s, 1.2), (6.0 * s, 4.6)],
                (2.8, 2.3, 1.7),
                degrade(0, -2, 0, 6, moyen, sombre),
            )
            ovale(6.4 * s, 5.8, 2.2, 1.7, PEAU[0])
        corps = trace(
            (-5.4, -8.6),
            (-7.4, -2.0, -4.6, 1.4),
            (0, 3.4, 4.6, 1.4),
            (7.4, -2.0, 5.4, -8.6),
            (0, -11.4, -5.4, -8.6),
        )
        remplir(corps, radial(-1, -6, 11, clair, moyen, sombre))
        pelage(
            [(-5.6, -6.0), (-5.8, -1.0), (0, 1.8), (5.8, -1.0), (5.6, -6.0)],
            0.9,
            2.0,
            0.0,
            0.8,
            (rgba(clair, 200), rgba(sombre, 200)),
            0.28,
            9,
            60,
        )
        with repere(0, -15.4, 0.98, 6):
            tete_gorille("ebloui", 0.3)

    def mere():
        """Assise de côté, émue, une feuille pour essuyer sa larme. Pieds à 0."""
        clair, moyen, sombre, noir = POIL
        ovale(0, 0.6, 14, 2.0, rgba("#0E3E3E", 130))
        corps = trace(
            (-9.6, -22.0),
            (-13.0, -10.0, -11.0, -2.0),
            (0, 1.6, 11.0, -2.0),
            (14.4, -12.0, 9.0, -22.6),
            (0, -27.0, -9.6, -22.0),
        )
        remplir(corps, degrade(-12, 0, 13, 0, clair, moyen, sombre))
        pelage(
            [(-10.0, -18.0), (-11.0, -8.0), (-8.0, -1.6)],
            1.6,
            2.6,
            -0.3,
            0.9,
            (rgba(clair, 150), rgba(noir, 150)),
            0.28,
            4,
            60,
        )
        pelage(
            [(10.0, -18.0), (11.4, -8.0), (8.0, -1.6)],
            1.6,
            2.6,
            0.3,
            0.9,
            (rgba(clair, 140), rgba(noir, 160)),
            0.28,
            5,
            60,
        )
        ovale(
            -1.0,
            -10.4,
            6.4,
            7.4,
            radial(-2, -13, 9, PEAU[0], PEAU[1], rgba(PEAU[1], 0)),
        )
        for s in (-1, 1):
            membre(
                [(6.4 * s, -6.0), (10.6 * s, -3.6), (6.0 * s, -1.4)],
                (4.4, 3.8, 2.4),
                degrade(0, -8, 0, 0, moyen, sombre),
            )
            ovale(4.0 * s, -0.8, 3.2, 1.5, PEAU[1])
        # Panier tressé rwandais sur les genoux
        with repere(-1.4, -4.4):
            cuve = trace(
                (-4.4, -3.4),
                (4.4, -3.4),
                (4.8, 0.6, 3.0, 2.0),
                (-3.0, 2.0),
                (-4.8, 0.6, -4.4, -3.4),
            )
            cone = trace(
                (-5.0, -3.0),
                (-3.4, -5.4, 0, -10.4),
                (3.4, -5.4, 5.0, -3.0),
                (0, -2.2, -5.0, -3.0),
            )
            for forme, y, h in ((cuve, 1.0, 2.0), (cone, -3.4, 2.4)):
                remplir(forme, degrade(-4, 0, 4, 0, "#FFFFFF", "#F2E2C2", "#C2A27E"))
                with decoupe(forme):
                    for d, c in ((0, "#3E1E2E"), (-1.5, "#C2362E")):
                        trait(
                            trace(
                                *[
                                    (-6.4 + 1.6 * k, y + d - h * (k % 2))
                                    for k in range(9)
                                ],
                                ferme=False
                            ),
                            c,
                            0.66,
                        )
            ovale(0, -10.3, 0.8, 0.8, "#C2362E")
        membre(
            [(8.8, -19.0), (12.4, -12.0), (4.0, -7.4)],
            (3.6, 3.0, 2.2),
            degrade(3, 0, 13, 0, moyen, sombre),
        )
        main_gorille(3.4, -7.0, -70, 0.8)
        with repere(-1.4, -28.4, 1.02, -9):
            tete_gorille("emue", 0.5)
            remplir(
                trace((-3.6, 1.0), (-4.8, 3.2, -3.6, 3.7), (-2.4, 3.2, -3.6, 1.0)),
                "#A2E6FF",
            )
        membre(
            [(-8.8, -19.0), (-14.4, -16.0), (-9.6, -25.0)],
            (3.6, 3.0, 2.1),
            degrade(-15, 0, -6, 0, clair, moyen),
        )
        with repere(-8.6, -26.6, 1, -34):
            plume(0, 1.4, -90, 6.4, 1.9, "#7ED25E", "#E2F2A2")
        main_gorille(-9.2, -25.4, 20, 0.8)

    # 1.5 -- Les singes dorés --------------------------------------------------

    def bambous():
        alea = random.Random(6)
        for x, h, e in ((2.0, 66.0, 1.3), (7.4, 60.0, 1.1), (-0.6, 50.0, 1.0)):
            remplir(
                rect(x - e, 94 - h, 2 * e, h),
                degrade(x - e, 0, x + e, 0, "#C2E27E", "#6EB25A", "#2E7E4E"),
            )
            y = 92.0
            while y > 95 - h:
                ligne(x - e, y, x + e, y, "#2E7E4E", 0.5)
                ligne(x - e, y - 0.5, x + e, y - 0.5, "#E2F2A2", 0.36)
                y -= 7.4
            for _ in range(7):
                yy = alea.uniform(94 - h, 94 - 0.4 * h)
                s = alea.choice((-1, 1))
                for a in (-30, 4, 34):
                    plume(
                        x + s * e,
                        yy,
                        a if s > 0 else 180 - a,
                        alea.uniform(4.4, 6.6),
                        0.72,
                        alea.choice(("#3E9E52", "#6EC25E", "#A2DE6E")),
                    )

    def singe(bras, humeur):
        """Singe doré assis, de face. Pieds à 0."""
        or_, orange, noir, gris = "#FFC23E", "#E28A2E", "#2A2436", "#5E566E"
        remplir(
            ruban(
                lisser([(4.0, -2.6), (9.6, -1.6), (11.4, -8.0), (8.6, -13.0)], 8),
                (1.2, 1.1, 1.0, 0.7),
            ),
            noir,
        )
        for s in (-1, 1):
            membre(
                [(3.0 * s, -4.0), (5.6 * s, -3.4), (3.8 * s, -0.8)],
                (2.4, 2.0, 1.2),
                noir,
            )
            ovale(4.2 * s, -0.5, 1.9, 0.9, gris)
        corps = trace(
            (-4.4, -11.6),
            (-6.4, -6.0, -4.2, -1.8),
            (0, 0, 4.2, -1.8),
            (6.4, -6.0, 4.4, -11.6),
            (0, -13.4, -4.4, -11.6),
        )
        remplir(corps, degrade(0, -13, 0, 0, or_, orange, "#A8522E"))
        pelage(
            [(-4.4, -10.0), (-5.0, -5.0), (0, -1.6), (5.0, -5.0), (4.4, -10.0)],
            1.0,
            1.8,
            0.0,
            0.9,
            ("#FFE28E", "#C2662E"),
            0.26,
            3,
            50,
        )
        for s, (cx, cy, mx, my) in zip((-1, 1), bras):
            membre([(3.8 * s, -10.6), (cx, cy), (mx, my)], (1.7, 1.4, 1.1), noir)
            ovale(mx, my, 1.35, 1.25, gris)
        with repere(0, -16.4):
            for s in (-1, 1):
                ovale(5.4 * s, -0.4, 1.3, 1.6, noir)
            ovale(0, 0, 5.9, 5.6, noir)
            for s in (-1, 1):
                ovale(3.9 * s, 1.6, 2.7, 3.4, or_)
                pelage(
                    [(5.0 * s, -0.6), (6.0 * s, 2.0), (4.4 * s, 4.4)],
                    0.5,
                    1.7,
                    0.9 * s,
                    0.4,
                    ("#FFE28E", orange),
                    0.3,
                    6 + s,
                    26,
                )
            remplir(
                trace((-4.6, -2.4), (0, -5.4, 4.6, -2.4), (0, -3.6, -4.6, -2.4)), or_
            )
            ovale(0, 0.8, 3.7, 4.2, "#4E465E")
            ovale(0, 2.8, 2.5, 2.0, "#8E7E92")
            for s in (-1, 1):
                if humeur == "ravi":
                    courbe(0.8 * s, -0.4, 1.7 * s, -1.6, 2.6 * s, -0.4, "#FFFFFF", 0.5)
                else:
                    ovale(1.7 * s, -0.7, 1.05, 1.1, "#FFFFFF")
                    ovale(1.7 * s + 0.24, -0.8, 0.66, 0.72, "#7E3E1E")
                    ovale(1.7 * s + 0.26, -0.8, 0.4, 0.44, "#120E1A")
            for s in (-1, 1):
                ovale(0.5 * s, 1.5, 0.3, 0.24, "#120E1A")
            remplir(
                trace(
                    (-1.6, 2.6),
                    (0, 3.0, 1.6, 2.6),
                    (1.2, 4.6, 0, 4.6),
                    (-1.2, 4.6, -1.6, 2.6),
                ),
                "#C23E52",
            )

    def tambour(x, y):
        with repere(x, y):
            remplir(
                trace((-4.4, -8.0), (4.4, -8.0), (2.6, 0), (0, 0.8, -2.6, 0)),
                degrade(-4, 0, 4, 0, "#D28E5E", "#A2523E", "#5E2A32"),
            )
            for k in range(5):
                trait(
                    trace(
                        (-4.2 + 1.7 * k, -7.4),
                        (-3.2 + 1.55 * k, -1.0),
                        (-2.6 + 1.7 * k, -7.4),
                        ferme=False,
                    ),
                    "#FFE8C2",
                    0.36,
                )
            ovale(0, -8.0, 4.5, 1.3, "#FFF2DE")
            ovale(0, -8.0, 3.7, 0.9, "#E2C2A2")

    def petales():
        alea = random.Random(19)
        for _ in range(nombre(46)):
            x, y = alea.uniform(8, 98), alea.uniform(26, 88)
            if any(math.hypot(x - a, y - b) < d for a, b, d in VISAGES):
                continue
            with repere(x, y, 1, alea.uniform(0, 180)):
                ovale(
                    0,
                    0,
                    0.9,
                    0.46,
                    alea.choice(("#FFD23E", "#FF7E8E", "#FFFFFF", "#4EC2E2")),
                )

    # 1.6 -- Frise et drapeau --------------------------------------------------

    def frise():
        """Imigongo : losanges emboîtés, noir, blanc et terre rouge."""
        painter.fillRect(QRectF(-1, 92.9, 102, 8), QColor("#B2402E"))
        pas = 100 / 9
        for k in range(-1, 10):
            x = pas * (k + 0.5)
            for l, c in (
                (1.0, "#1E1A26"),
                (0.8, "#FFF6EA"),
                (0.6, "#1E1A26"),
                (0.42, "#B2402E"),
                (0.24, "#FFF6EA"),
            ):
                remplir(
                    trace(
                        (x - 0.5 * pas * l, 96.7),
                        (x, 96.7 - 4.0 * l),
                        (x + 0.5 * pas * l, 96.7),
                        (x, 96.7 + 4.0 * l),
                    ),
                    c,
                )
            xb = pas * k
            for s in (-1, 1):
                for l, c in ((1.0, "#FFF6EA"), (0.64, "#1E1A26"), (0.32, "#FFF6EA")):
                    y = 96.7 + s * 3.6
                    remplir(
                        trace(
                            (xb - 0.34 * pas * l, y + 0.4 * s),
                            (xb, y - 2.4 * l * s),
                            (xb + 0.34 * pas * l, y + 0.4 * s),
                        ),
                        c,
                    )
        ligne(-1, 92.9, 101, 92.9, "#1E1A26", 0.9)

    def drapeau():
        """Bleu, jaune, vert ; soleil d'or à vingt-quatre rayons."""
        l, h = 18.9, 12.6
        with cadre_drapeau(l, h):
            painter.fillRect(QRectF(0, 0, l, h), QColor("#00A3E0"))
            remplir(rect(-1, h / 2, l + 2, h / 4), "#FAD201")
            remplir(rect(-1, 0.75 * h, l + 2, h / 3), "#20603D")
            with repere(0.82 * l, 0.262 * h, h):
                for k in range(24):
                    a = math.radians(15 * k)
                    remplir(
                        trace(
                            (0.158 * math.cos(a), 0.158 * math.sin(a)),
                            (0.052 * math.cos(a + 0.13), 0.052 * math.sin(a + 0.13)),
                            (0.052 * math.cos(a - 0.13), 0.052 * math.sin(a - 0.13)),
                        ),
                        "#E5BE01",
                    )
                ovale(0, 0, 0.052, 0.052, "#00A3E0")
                ovale(0, 0, 0.045, 0.045, "#E5BE01")

    # 1.7 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        volcans()
        collines()
        bambous()
        drone()
        colis()
        with repere(18.4, 73.0, 0.86):
            singe(((-9.0, -15.0, -6.4, -22.0), (9.0, -15.0, 7.0, -22.4)), "ravi")
        with repere(53.0, 91.6, 0.9):
            pere()
        with repere(53.0, 36.8, 0.94):
            bebe()
        with repere(53.0, 91.6, 0.9):
            main_gorille(-6.6, -58.0, 24, 1.1)
            main_gorille(6.6, -58.0, -24, 1.1)
        with repere(86.0, 91.8, 1.0):
            mere()
        tambour(18.6, 91.6)
        with repere(29.0, 91.8, 0.94):
            singe(((-8.4, -9.4, -9.6, -12.6), (7.0, -8.0, 9.0, -14.0)), "joyeux")
        petales()
        assombrir_bords("#0E4A3E", 56)
        frise()
        drapeau()
    finally:
        painter.restore()
