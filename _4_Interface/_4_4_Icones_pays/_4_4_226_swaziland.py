################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.226 – Eswatini (Swaziland)                                               #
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


def draw_swaziland_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    En 2018, le roi a rebaptisé le Swaziland « Eswatini », en expliquant qu'à l'étranger on le
    confondait avec la Suisse. Voilà le résultat : un skieur suisse s'est trompé d'avion et dévale le
    dôme de granite de Sibebe, sous les yeux d'un zèbre et d'une habitante en emahiya qui lui montre
    gentiment le panneau. Huttes de paille en forme de ruche dans la vallée d'Ezulwini, touraco à huppe
    pourpre (ses plumes ornent le drapeau) ; frise de perles.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (86.0, 13.0)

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

    # 1.2 -- La vallée du Paradis ----------------------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 62),
            degrade(0, 0, 0, 56, "#1E72D2", "#5EB2F2", "#C2EAFA", "#FFF9DE"),
        )
        x, y = SOLEIL
        rayons(x, y, 26, 130, "#FFFFE6", 66)
        halo(x, y, 23, 21, "#FFF6BE", 240)
        ovale(x, y, 5.6, 5.6, "#FFFDEA")
        alea = random.Random(2018)
        for cx, cy, l, h in (
            (38.0, 11.0, 10.0, 3.6),
            (97.0, 32.0, 8.0, 3.2),
            (70.0, 24.0, 6.0, 2.0),
        ):
            nuage(cx, cy, l, h, "#FFFFFF", "#F6FAFF", "#9ECAEA", alea, 26)

    def collines():
        alea = random.Random(68)
        for y, tons, points in (
            (
                0,
                ("#8EB6D2", "#A2CEC6"),
                (
                    (24, 50.0),
                    (48, 40.6, 63, 43.6),
                    (74, 36.6, 84, 41.6),
                    (92, 38.0, 101, 42.0),
                ),
            ),
            (
                0,
                ("#5EA28E", "#8EC27E"),
                ((24, 54.0), (52, 47.6, 68, 50.6), (84, 45.6, 101, 49.6)),
            ),
            (
                0,
                ("#6EB25E", "#B2D66E"),
                ((24, 61.0), (56, 54.6, 76, 56.6), (90, 53.6, 101, 56.6)),
            ),
        ):
            remplir(
                trace(points[0], *points[1:], (101, 95), (24, 95)),
                degrade(0, 40, 0, 74, tons[0], tons[1]),
            )
        for _ in range(26):
            x = alea.uniform(46, 101)
            feuillu(
                x,
                53.6 + alea.uniform(-1.6, 1.6),
                alea.uniform(1.0, 2.0),
                alea.uniform(0.7, 1.3),
                "#2E7252",
                "#5E9E56",
                "#C2DA7E",
                alea,
                0.6,
            )

    def hutte(x, y, e):
        """Ruche de paille liée de cordes."""
        with repere(x, y, e):
            ovale(1, 0.2, 9.4, 1.3, rgba("#2E5E3E", 120))
            dome = trace(
                (-8, 0), (-8.6, -8.6, 0, -10.4), (8.6, -8.6, 8, 0), (0, 1.6, -8, 0)
            )
            remplir(dome, degrade(-8, 0, 8, 0, "#A8743E", "#E2B25E", "#FFE29A"))
            with decoupe(dome):
                for k in range(1, 5):
                    trait(
                        trace(
                            (-9, -2.1 * k + 1.2),
                            (0, -2.1 * k + 2.8, 9, -2.1 * k + 1.2),
                            ferme=False,
                        ),
                        rgba("#7E4E2E", 170),
                        0.34,
                    )
                for k in range(9):
                    a = -8 + 2 * k
                    courbe(
                        a, 1, 0.96 * a, -6.6, 0.1 * a, -10.6, rgba("#7E4E2E", 130), 0.28
                    )
            ovale(0, -10.2, 1.0, 0.7, "#8E5E32")
            remplir(
                trace((-2.4, 0.9), (-2.4, -4.6, 0, -4.8), (2.4, -4.6, 2.4, 0.9)),
                "#4E2A2A",
            )
            trait(
                trace(
                    (-2.4, 0.9),
                    (-2.4, -4.6, 0, -4.8),
                    (2.4, -4.6, 2.4, 0.9),
                    ferme=False,
                ),
                "#C2904E",
                0.6,
            )

    def palissade(x1, x2, y):
        """Clôture de roseaux tressés."""
        for k in range(int((x2 - x1) / 0.8)):
            x = x1 + 0.8 * k
            ligne(
                x,
                y + 0.4 * math.sin(k),
                x,
                y - 4.0 - 0.5 * math.sin(2.3 * k),
                "#C2985E" if k % 2 else "#A27A46",
                0.7,
            )
        for d in (1.2, 2.8):
            ligne(x1, y - d, x2, y - d, "#7E5636", 0.4)

    # 1.3 -- Le dôme de Sibebe -------------------------------------------------

    def profil(t):
        """Crête du dôme, du sommet vers le tremplin."""
        pts = lisser(
            [
                (-4, 41.6),
                (7, 35.8),
                (17, 34.6),
                (27, 38.6),
                (35.0, 45.4),
                (41.8, 49.8),
                (47.0, 49.8),
            ],
            12,
        )
        return pts[min(len(pts) - 1, int(t * (len(pts) - 1)))]

    def sibebe():
        """Granite nu, coulures sombres, et deux traces de skis toutes fraîches."""
        alea = random.Random(350)
        crete = [profil(k / 60) for k in range(61)]
        dome = trace((-4, 95), *crete, (49.6, 55.0, 47.0, 62.0), (52, 74, 60, 95))
        remplir(
            dome, degrade(0, 35, 46, 90, "#F6DECE", "#D2B2AE", "#A28A9E", "#7E6E8E")
        )
        with decoupe(dome):
            for k in range(17):  # coulures de pluie
                x = -2 + 3.2 * k + alea.uniform(-0.8, 0.8)
                y = 38 + 0.013 * (x - 14) ** 2 + alea.uniform(1, 9)
                axe = lisser(
                    [
                        (x, y),
                        (x + 1.2 + 0.05 * x, y + 8),
                        (x + 2.4 + 0.12 * x, y + alea.uniform(17, 30)),
                    ],
                    7,
                )
                remplir(
                    ruban(axe, (0.2, alea.uniform(0.6, 1.3), 0.15)),
                    rgba(alea.choice(("#8E7292", "#7E6286", "#FFEEDE")), 105),
                )
            for k in range(5):  # écailles du granite
                trait(
                    trace(
                        *zigzag(
                            -3 + 9 * k,
                            46 + 3.8 * k,
                            9 + 10 * k,
                            50 + 4.2 * k,
                            9,
                            0.6,
                            alea,
                        ),
                        ferme=False
                    ),
                    rgba("#6E5276", 110),
                    0.34,
                )
            for d in (1.2, 3.0):
                trace_ski = [(x + 0.18 * d, y + d) for x, y in crete[14:]]
                trait(trace(*trace_ski, ferme=False), "#8E6A82", 0.8)
                trait(
                    trace(*[(x, y - 0.3) for x, y in trace_ski], ferme=False),
                    "#FFFFFF",
                    0.4,
                )
        for x, y, rx, ry in (
            (2.4, 36.6, 3.6, 2.6),
            (7.8, 35.0, 2.4, 1.9),
        ):  # blocs en équilibre
            rocher(x, y, rx, ry, "#FFEAD6", "#C2A2A2", "#7E6286", alea)
        for x, y, r in (
            (44.0, 48.6, 3.0),
            (40.0, 46.8, 2.3),
            (36.2, 44.0, 1.7),
            (47.4, 47.4, 2.2),
        ):  # poussière
            halo(x, y, 1.5 * r, 1.1 * r, "#FFF6EA", 210)

    def prairie():
        alea = random.Random(4)
        remplir(
            trace(
                (-1, 81.0),
                (18, 77.0, 38, 80.6),
                (66, 75.0, 101, 77.4),
                (101, 95),
                (-1, 95),
            ),
            degrade(0, 76, 0, 93, "#A2CE5E", "#6EAA52", "#3E7E4E"),
        )
        herbes(
            330,
            (-1, 79, 101, 94),
            3.4,
            ("#D2E67E", "#7EBA5A", "#3E8A52", "#2E6E4A"),
            alea,
            0.1,
        )

    # 1.4 -- Le skieur ---------------------------------------------------------

    def membre(points, largeurs, couleur):
        """Bras ou jambe, articulation arrondie."""
        p = ruban(lisser(points, 8), largeurs)
        p.addEllipse(QPointF(*points[0]), largeurs[0], largeurs[0])
        p.setFillRule(Qt.FillRule.WindingFill)
        remplir(p, couleur)

    def ski(x, y, angle, couleur):
        with repere(x, y, 1, angle):
            axe = lisser([(-15, 0.4), (-8, 0), (6, 0), (13, -0.4), (16.4, -2.6)], 8)
            trait(trace(*axe, ferme=False), "#1E2E5E", 1.9)
            trait(trace(*axe, ferme=False), couleur, 1.2)
            remplir(rect(-3.2, -1.7, 6.6, 1.2), "#3E3E56")
            for px in (-9.6, 8.2):
                remplir(rect(px - 1.0, -0.5, 2.0, 0.9), "#FFFFFF")

    def baton(x, y, angle):
        with repere(x, y, 1, angle):
            ligne(0, -1.6, 0, 15.4, "#E2E6F2", 0.6)
            ligne(0, -1.8, 0, 0.6, "#2E2E46", 1.1)
            ovale(0, 13.4, 1.5, 0.5, "#E2283E")

    def skieur():
        """Parti de Zermatt, du moins le croyait-il ; origine au bassin."""
        peau, ombre = "#FFC6A2", "#E2926E"
        ski(3.0, 14.8, 1, "#FFD23E")
        membre([(1.4, 0.4), (9.6, 3.4), (5.0, 11.0)], (3.0, 2.5, 1.9), "#1E3E82")
        remplir(
            trace(
                (3.0, 9.8),
                (7.0, 11.0),
                (6.8, 13.6),
                (8.8, 14.6),
                (8.4, 16.0),
                (2.2, 15.0),
            ),
            "#A2AEC6",
        )
        baton(11.4, -17.0, -118)
        ski(-3.4, 14.4, -14, "#FFD23E")
        membre(
            [(-1.4, 0.4), (4.4, 5.4), (-3.0, 11.0)],
            (3.2, 2.7, 2.0),
            degrade(-5, 0, 6, 0, "#2E5EB2", "#4E8AE2"),
        )
        remplir(
            trace(
                (-5.2, 9.6),
                (-1.0, 9.8),
                (-1.2, 12.4),
                (1.2, 12.8),
                (1.0, 14.2),
                (-5.4, 15.2),
            ),
            "#E2E8F6",
        )
        # Écharpe au vent
        remplir(
            ruban(
                lisser(
                    [(-2.6, -13.4), (-8.4, -15.8), (-13.0, -13.0), (-18.6, -15.6)], 8
                ),
                (1.5, 1.6, 1.7, 1.9),
            ),
            "#FFFFFF",
        )
        for k in range(3):
            ligne(
                -10.0 - 3.0 * k,
                -16.4 + 0.5 * k,
                -10.4 - 3.0 * k,
                -12.4 + 0.3 * k,
                "#E2283E",
                1.0,
            )
        # Pull rouge à croix blanche
        membre([(3.6, -11.0), (9.0, -11.8), (11.0, -16.0)], (2.5, 2.1, 1.7), "#B21E32")
        pull = trace(
            (-4.8, 1.6),
            (-6.4, -8.0, -4.6, -13.0),
            (-1.0, -15.4, 3.6, -13.4),
            (6.0, -8.0, 4.8, 1.6),
            (0, 3.2, -4.8, 1.6),
        )
        remplir(pull, degrade(-6, 0, 6, 0, "#F2464E", "#E2283E", "#A81A2E"))
        remplir(rect(-1.4, -10.4, 2.8, 8.4), "#FFFFFF")
        remplir(rect(-4.2, -7.6, 8.4, 2.8), "#FFFFFF")
        trait(trace((-4.8, 0.8), (0, 2.4, 4.8, 0.8), ferme=False), "#FFFFFF", 0.9)
        ovale(11.2, -17.2, 1.9, 1.9, "#1E3E82")
        # Tête
        with repere(-0.6, -19.4, 1.06, -8):
            for s in (-1, 1):
                ovale(4.7 * s, 0.4, 1.0, 1.4, ombre)
            ovale(0, 0, 4.8, 5.2, degrade(-5, 0, 5, 0, peau, "#FFD6B6", ombre))
            for s in (-1, 1):
                ovale(3.0 * s, 1.8, 1.3, 0.9, "#FF9A86")
                ovale(1.9 * s + 0.2, -0.9, 1.55, 1.8, "#FFFFFF")
                ovale(1.9 * s + 0.7, -0.4, 0.72, 0.86, "#1E1A2E")
            remplir(
                trace(
                    (-1.8, 2.4),
                    (0.2, 1.4, 2.2, 2.4),
                    (2.0, 5.0, 0.2, 5.0),
                    (-1.6, 5.0, -1.8, 2.4),
                ),
                "#7E1626",
            )
            ovale(0.2, 4.4, 1.1, 0.6, "#FF8E9E")
            ovale(0.4, 1.0, 0.8, 0.7, ombre)
            remplir(
                trace(
                    (-5.0, -1.8),
                    (-5.8, -8.2, 0, -8.4),
                    (5.8, -8.2, 5.0, -1.8),
                    (0, -4.6, -5.0, -1.8),
                ),
                "#FFFFFF",
            )
            with decoupe(
                trace(
                    (-5.0, -1.8),
                    (-5.8, -8.2, 0, -8.4),
                    (5.8, -8.2, 5.0, -1.8),
                    (0, -4.6, -5.0, -1.8),
                )
            ):
                for y in (-3.0, -5.6, -8.2):
                    trait(
                        trace((-6, y), (0, y - 2.4, 6, y), ferme=False), "#E2283E", 1.1
                    )
            ovale(-0.4, -9.6, 2.0, 1.9, "#E2283E")
            trait(
                trace((-5.0, -3.2), (0, -6.2, 5.0, -3.2), ferme=False), "#1E2E5E", 0.7
            )
            for px in (-2.0, 1.9):
                ovale(px, -5.0, 1.8, 1.35, "#1E2E5E")
                ovale(px, -5.0, 1.35, 0.95, "#FFB23E")
        baton(-11.0, -19.0, 140)
        membre(
            [(-4.0, -11.4), (-9.4, -13.0), (-10.6, -18.0)],
            (2.6, 2.2, 1.7),
            degrade(-12, 0, -2, 0, "#F2464E", "#E2283E"),
        )
        ovale(-10.8, -19.4, 2.0, 2.0, "#2E5EB2")

    def elan():
        """Traits de vitesse derrière le skieur."""
        for x, y, l in ((31.6, 21.4, 4.6), (30.0, 27.0, 5.6), (32.4, 32.4, 4.0)):
            ligne(x, y, x - l, y - 0.36 * l, rgba("#FFFFFF", 230), 0.7)

    # 1.5 -- Le panneau --------------------------------------------------------

    def lettres(texte, x, y, h, c, ep):
        """Capitales et chiffres en lignes brisées."""
        formes = {
            "A": (((0, 4), (1.1, 0), (2.2, 4)), ((0.45, 2.7), (1.75, 2.7))),
            "E": (((2, 0), (0, 0), (0, 4), (2, 4)), ((0, 2), (1.6, 2))),
            "I": (((0.5, 0), (0.5, 4)),),
            "K": (((0, 0), (0, 4)), ((2, 0), (0, 2.3), (2, 4))),
            "M": (((0, 4), (0, 0), (1.2, 2.2), (2.4, 0), (2.4, 4)),),
            "N": (((0, 4), (0, 0), (2, 4), (2, 0)),),
            "S": (
                (
                    (2, 0.6),
                    (1.4, 0),
                    (0.6, 0),
                    (0, 0.7),
                    (0.3, 1.6),
                    (1.7, 2.3),
                    (2, 3.2),
                    (1.4, 4),
                    (0.6, 4),
                    (0, 3.4),
                ),
            ),
            "T": (((0, 0), (2.2, 0)), ((1.1, 0), (1.1, 4))),
            "U": (((0, 0), (0, 3.1), (0.6, 4), (1.5, 4), (2.1, 3.1), (2.1, 0)),),
            "W": (((0, 0), (0.7, 4), (1.4, 1.2), (2.1, 4), (2.8, 0)),),
            "0": (
                (
                    (0.6, 0),
                    (1.5, 0),
                    (2.1, 0.8),
                    (2.1, 3.2),
                    (1.5, 4),
                    (0.6, 4),
                    (0, 3.2),
                    (0, 0.8),
                    (0.6, 0),
                ),
            ),
            "5": (
                (
                    (1.9, 0),
                    (0.2, 0),
                    (0.1, 1.7),
                    (1.3, 1.5),
                    (2.0, 2.4),
                    (1.8, 3.5),
                    (0.9, 4),
                    (0, 3.6),
                ),
            ),
            "8": (
                (
                    (1, 1.9),
                    (0.2, 1.3),
                    (0.3, 0.3),
                    (1, 0),
                    (1.7, 0.3),
                    (1.8, 1.3),
                    (1, 1.9),
                    (0, 2.8),
                    (0.3, 3.8),
                    (1, 4),
                    (1.7, 3.8),
                    (2, 2.8),
                    (1, 1.9),
                ),
            ),
        }
        for signe in texte:
            for points in formes.get(signe, ()):
                trait(
                    trace(
                        *[(x + px * h / 4, y + py * h / 4) for px, py in points],
                        ferme=False
                    ),
                    c,
                    ep,
                )
            x += h * {"I": 0.44, "W": 0.94, " ": 0.42, "M": 0.84}.get(signe, 0.76)

    def panneau():
        """« Vous êtes ici », et la Suisse très loin ; origine au pied du poteau."""
        ovale(0, 0.2, 4.4, 0.9, rgba("#2E5E3E", 130))
        remplir(
            rect(-1.3, -28.0, 2.6, 28.2), degrade(-1.3, 0, 1.3, 0, "#C28E5E", "#7E4E36")
        )
        with repere(0, -22.4, 1, -3):
            planche = trace((-14.4, -4.4), (14.0, -4.4), (14.4, 4.0), (-14.0, 4.4))
            remplir(planche, degrade(0, -4.4, 0, 4.4, "#FFE2A8", "#E2AE6E"))
            trait(planche, "#8E5636", 0.6)
            for y in (-1.6, 1.6):
                ligne(-13.6, y, 13.6, y + 0.2, rgba("#A86E42", 90), 0.3)
            lettres("ESWATINI", -12.0, -2.4, 4.7, "#A81E32", 1.0)
        with repere(0.6, -12.6, 1, 3):
            fleche = trace(
                (-13.4, -3.0),
                (10.4, -3.0),
                (14.8, 0),
                (10.4, 3.0),
                (-13.4, 3.0),
                (-11.8, 0),
            )
            remplir(fleche, degrade(0, -3, 0, 3, "#FFF2D2", "#E2C69A"))
            trait(fleche, "#8E5636", 0.5)
            lettres("SUISSE 8500 KM", -10.6, -1.15, 2.3, "#3E2E4E", 0.46)

    def touraco():
        """Touraco à huppe pourpre, perché sur le panneau."""
        with repere(7.0, -27.0, 1.0):
            plume(-1.6, -1.6, 126, 8.6, 1.2, "#4E3E9E")
            plume(-1.4, -1.8, 118, 8.0, 0.9, "#6E5EC2")
            corps = trace(
                (-3.0, -1.6),
                (-3.4, -5.6, 0.0, -7.6),
                (1.2, -10.0),
                (3.8, -9.8),
                (3.8, -5.2, 2.4, -2.4),
                (0.4, 0.2, -3.0, -1.6),
            )
            remplir(corps, degrade(0, -10, 0, 0, "#3EAE5E", "#7EC26E", "#5E6EB2"))
            remplir(
                trace(
                    (-3.0, -4.6),
                    (-0.6, -6.4, 1.4, -4.4),
                    (0.4, -1.0, -4.6, 1.4),
                    (-4.4, -2.0, -3.0, -4.6),
                ),
                "#3E3E9E",
            )
            remplir(
                trace((-2.6, -1.6), (-0.4, -1.8, 0.6, -2.6), (-1.0, -0.2, -4.4, 1.2)),
                "#E2283E",
            )
            ovale(2.6, -10.4, 2.2, 2.1, "#2E9E56")
            remplir(
                trace(
                    (0.8, -10.6),
                    (0.0, -14.0, 1.8, -14.6),
                    (4.2, -14.4, 4.6, -11.4),
                    (2.6, -12.4, 0.8, -10.6),
                ),
                "#6E3EB2",
            )
            remplir(
                trace((4.4, -11.0), (6.8, -10.4, 6.4, -9.0), (5.4, -9.4, 4.4, -9.4)),
                "#2E1E2E",
            )
            ovale(3.3, -10.6, 0.95, 0.95, "#E2283E")
            ovale(3.4, -10.6, 0.52, 0.56, "#1E1220")
            for px in (0.0, 1.4):
                ligne(px, -1.0, px, 0.4, "#2E1E2E", 0.5)

    # 1.6 -- L'habitante -------------------------------------------------------

    def habitante():
        """Emahiya noué sur l'épaule ; origine aux pieds."""
        peau, ombre, clair = "#7E4A36", "#4E2A2C", "#B27654"
        ovale(0, 0.3, 7.6, 1.2, rgba("#1E4E3E", 140))
        for s in (-1, 1):
            remplir(
                trace(
                    (1.8 * s - 1.2, -4),
                    (1.8 * s + 1.2, -4),
                    (1.8 * s + 1.0, -0.6),
                    (1.8 * s + 1.0 + 0.8 * s, 0.5),
                    (1.8 * s - 1.2, 0.5),
                ),
                peau if s < 0 else ombre,
            )
        remplir(ruban([(0.2, -26), (0.4, -30.6)], (1.8, 1.6)), ombre)
        remplir(
            trace(
                (-4.8, -24),
                (-4.4, -28.4, 0, -28.2),
                (4.6, -28.4, 5.0, -24.0),
                (4.4, -14.0),
                (-4.2, -14.0),
            ),
            "#241A2E",
        )
        drape = trace(
            (-5.4, -20.0),
            (-3.0, -26.6, 4.4, -28.2),
            (6.0, -25.0, 5.2, -19.0),
            (7.0, -10.0, 6.8, -3.0),
            (0, -1.2, -6.8, -3.0),
            (-6.6, -12.0, -5.4, -20.0),
        )
        remplir(drape, degrade(-7, 0, 7, 0, "#F2464A", "#E2283A", "#A8182E"))
        with decoupe(drape):
            for y, c in ((-7.4, "#1E1626"), (-6.4, "#FFFFFF"), (-4.6, "#1E1626")):
                remplir(rect(-9, y, 18, 0.9), c)
            for y in (-19.6, -13.4):  # chevrons tissés
                trait(
                    trace(
                        (-9, y),
                        (-6, y + 1.8),
                        (-3, y),
                        (0, y + 1.8),
                        (3, y),
                        (6, y + 1.8),
                        (9, y),
                        ferme=False,
                    ),
                    "#FFFFFF",
                    0.8,
                )
                trait(
                    trace(
                        (-9, y + 1.7),
                        (-6, y + 3.5),
                        (-3, y + 1.7),
                        (0, y + 3.5),
                        (3, y + 1.7),
                        (6, y + 3.5),
                        (9, y + 1.7),
                        ferme=False,
                    ),
                    "#1E1626",
                    0.7,
                )
            for x in (-3.0, 1.0, 4.4):
                courbe(
                    0.5 * x + 1.0, -20, x, -10, 1.1 * x, -2.4, rgba("#7E0E22", 110), 0.5
                )
        ovale(4.2, -27.0, 1.7, 1.3, "#F2464A")
        for k in range(6):  # colliers de perles
            t = -1 + 0.4 * k
            ovale(
                2.9 * t + 0.2,
                -25.8 - 1.2 * t * t,
                0.6,
                0.6,
                ("#FFFFFF", "#FFD23E", "#2E7ED2")[k % 3],
            )
        # Tête
        ovale(0.4, -35.4, 5.3, 4.8, "#1E1220")
        for k in range(11):
            a = math.radians(176 + 18.6 * k)
            ovale(
                0.4 + 4.6 * math.cos(a), -35.0 + 4.6 * math.sin(a), 1.5, 1.45, "#1E1220"
            )
        ovale(0.4, -33.6, 4.1, 4.5, degrade(-4, 0, 5, 0, clair, peau, ombre))
        trait(
            trace((-3.2, -37.2), (0.4, -39.4, 4.0, -37.2), ferme=False), "#FFFFFF", 0.9
        )
        for k in range(5):
            ovale(
                -2.6 + 1.5 * k,
                -38.0 + 0.18 * (k - 2) ** 2,
                0.36,
                0.36,
                "#E2283E" if k % 2 else "#2E7ED2",
            )
        for s in (-1, 1):
            ovale(1.6 * s + 0.7, -34.0, 0.95, 1.05, "#FFFFFF")
            ovale(1.6 * s + 1.0, -34.1, 0.6, 0.74, "#1E1220")
            ovale(1.6 * s + 0.8, -34.4, 0.2, 0.22, "#FFFFFF")
            courbe(
                1.6 * s - 0.2,
                -35.9,
                1.6 * s + 0.7,
                -36.6,
                1.6 * s + 1.6,
                -35.9,
                "#1E1220",
                0.36,
            )
            ovale(4.0 * s + 0.4, -31.4, 0.55, 0.7, "#FFD23E")
        courbe(0.0, -32.4, 0.8, -31.9, 1.5, -32.4, ombre, 0.45)
        remplir(
            trace(
                (-1.6, -31.5),
                (0.8, -30.9, 3.0, -31.5),
                (2.2, -29.4, 0.8, -29.4),
                (-0.8, -29.4, -1.6, -31.5),
            ),
            "#7E1626",
        )
        remplir(
            trace(
                (-1.4, -31.45),
                (0.8, -30.9, 2.8, -31.45),
                (2.2, -30.5, 0.8, -30.4),
                (-0.8, -30.5, -1.4, -31.45),
            ),
            "#FFFFFF",
        )

    def bras_habitante():
        peau, clair = "#7E4A36", "#B27654"
        membre(
            [(-4.6, -26.0), (-8.6, -22.0), (-5.0, -18.6)],
            (1.7, 1.4, 1.1),
            degrade(-9, 0, -3, 0, clair, peau),
        )
        ovale(-4.6, -18.2, 1.4, 1.2, clair)
        membre([(4.8, -26.4), (8.6, -23.0), (12.0, -27.0)], (1.7, 1.4, 1.1), peau)
        ovale(12.6, -27.8, 1.5, 1.4, clair)
        ligne(13.2, -28.2, 15.4, -30.0, clair, 0.9)
        for k in range(3):
            ovale(
                9.6 + 0.7 * k,
                -24.2 - 0.8 * k,
                0.55,
                0.55,
                ("#FFFFFF", "#FFD23E", "#E2283E")[k],
            )

    # 1.7 -- Le zèbre ----------------------------------------------------------

    def zebre():
        """Tourné vers la gauche, tête levée ; origine entre les pieds."""
        blanc, ombre, noir = "#FFFFFF", "#C2C2DC", "#1E1A2C"
        ovale(1, 0.4, 17, 1.8, rgba("#1E4E3E", 140))

        def patte(x, y, dx, fond, arriere):
            genou = (x + dx, y + 6.4)
            axe = lisser([(x, y), genou, (x + dx - 0.3, y + 12.4)], 8)
            p = ruban(axe, (2.8, 1.6, 1.05))
            remplir(
                p,
                (
                    fond
                    if arriere
                    else degrade(0, y - 0.4, 0, y + 9, "#CDCDE3", "#E6E6F2", fond)
                ),
            )
            with decoupe(p):
                for k in range(6):
                    courbe(
                        x + dx - 4,
                        y + 2.6 + 1.7 * k,
                        x + dx,
                        y + 3.5 + 1.7 * k,
                        x + dx + 4,
                        y + 2.6 + 1.7 * k,
                        rgba(noir, 120) if arriere else noir,
                        0.8,
                    )
            remplir(
                trace(
                    (x + dx - 1.6, y + 12.0),
                    (x + dx + 1.0, y + 12.0),
                    (x + dx + 1.4, y + 14.0),
                    (x + dx - 2.4, y + 14.0),
                ),
                noir,
            )

        for x, dx in ((-3.6, -0.8), (6.0, 1.0)):
            patte(x, -14, dx, "#A2A2C2", True)
        trait(trace((12.6, -21.6), (16.4, -19.0, 15.4, -11.0), ferme=False), ombre, 1.3)
        remplir(
            trace((14.6, -13.0), (17.2, -10.0, 15.4, -5.6), (13.6, -8.4, 14.6, -13.0)),
            noir,
        )
        # Crinière en brosse
        criniere = lisser(
            [(-4.6, -25.0), (-8.0, -31.0), (-10.0, -38.4), (-12.6, -42.6)], 8
        )
        remplir(ruban(criniere, (1.0, 2.1, 2.4, 1.4)), blanc)
        for i in range(0, len(criniere) - 1, 2):
            (xa, ya), (xb, yb) = criniere[i], criniere[i + 1]
            a = math.atan2(yb - ya, xb - xa) + math.pi / 2
            ligne(xa, ya, xa + 2.4 * math.cos(a), ya + 2.4 * math.sin(a), noir, 0.95)
        corps = trace(
            (13.2, -17.0),
            (13.8, -23.4, 7.4, -24.0),
            (1.0, -22.4, -4.4, -25.4),
            (-8.4, -30.0, -10.2, -37.4),
            (-11.4, -42.0, -15.6, -41.8),
            (-18.4, -42.0, -20.0, -43.4),
            (-24.4, -47.0, -26.2, -44.6),
            (-27.6, -42.4, -25.2, -40.4),
            (-21.6, -37.4, -17.4, -35.4),
            (-15.4, -32.0, -14.6, -26.0),
            (-14.4, -19.0, -10.6, -14.0),
            (-7.4, -10.8, -2.0, -11.0),
            (4.0, -10.6, 7.4, -11.8),
            (12.4, -11.6, 13.2, -17.0),
        )
        remplir(corps, degrade(0, -42, 0, -11, blanc, blanc, ombre))
        with decoupe(corps):

            def rayure(points, w):
                remplir(ruban(lisser(points, 7), (0.15, w, w, 0.12)), noir)

            for k in range(6):  # encolure
                t = k / 5
                x, y = -8.4 - 3.6 * t, -24.6 - 13.4 * t
                rayure(
                    [
                        (x + 3.4, y - 0.4 - 0.8 * t),
                        (x - 1.0, y + 0.6),
                        (x - 3.6, y + 2.0),
                        (x - 7.4, y + 1.4),
                    ],
                    0.95 - 0.25 * t,
                )
            for k in range(5):  # flanc
                x = -4.4 + 2.9 * k
                rayure(
                    [
                        (x + 0.4, -26.0),
                        (x - 0.6, -20.6),
                        (x - 0.4, -15.4),
                        (x + 1.6, -10.4),
                    ],
                    0.95,
                )
            for k in range(4):  # croupe
                rayure(
                    [
                        (15.0, -20.8 + 2.9 * k),
                        (11.0, -20.4 + 2.5 * k),
                        (7.6 + 0.4 * k, -17.4 + 1.8 * k),
                        (7.0 + 0.8 * k, -11.0),
                    ],
                    0.9,
                )
            for k in range(4):  # chanfrein
                x, y = -15.4 - 2.0 * k, -43.4 - 0.4 * k
                rayure(
                    [
                        (x, y),
                        (x + 0.2, y + 2.4),
                        (x + 0.8, y + 3.8),
                        (x + 1.8, y + 5.0),
                    ],
                    0.44,
                )
            ovale(-26.0, -42.6, 3.4, 3.2, "#3E364E")
        for x, dx in ((-7.9, 0.2), (10.0, 0.2)):
            patte(x, -14, dx, blanc, False)
        for x, a in ((-13.4, -74), (-11.4, -58)):  # oreilles
            with repere(x, -41.0, 1, a):
                remplir(
                    trace((0, -1.4), (3.4, -2.6, 6.2, 0), (3.4, 2.2, 0, 1.4)), blanc
                )
                remplir(
                    trace((1.0, -0.6), (3.4, -1.4, 5.0, 0), (3.4, 1.2, 1.0, 0.7)),
                    "#8E6E8E",
                )
                trait(
                    trace(
                        (0, -1.4), (3.4, -2.6, 6.2, 0), (3.4, 2.2, 0, 1.4), ferme=False
                    ),
                    noir,
                    0.4,
                )
        ovale(-17.8, -39.9, 1.75, 1.85, "#FFFFFF")
        trait(
            trace((-19.6, -40.6), (-17.8, -42.8, -16.0, -40.4), ferme=False), noir, 0.7
        )
        ovale(-18.3, -40.4, 0.95, 1.1, noir)
        ovale(-18.6, -40.8, 0.32, 0.34, "#FFFFFF")
        ovale(-26.0, -43.6, 0.55, 0.42, "#14101E")
        # Bouche bée
        remplir(
            trace(
                (-26.6, -40.8),
                (-22.6, -38.6, -20.2, -37.0),
                (-21.6, -35.0, -24.0, -36.4),
                (-26.0, -38.0, -26.6, -40.8),
            ),
            "#C24E66",
        )
        remplir(
            trace(
                (-26.6, -41.4),
                (-24.6, -40.4, -23.2, -39.0),
                (-23.6, -38.2),
                (-25.0, -39.4, -26.5, -40.2),
            ),
            "#FFFFFF",
        )
        remplir(
            trace(
                (-20.0, -36.9),
                (-21.4, -34.2, -24.4, -35.6),
                (-26.4, -36.8, -26.2, -38.6),
                (-24.0, -36.4, -20.0, -36.9),
            ),
            "#3E364E",
        )

    # 1.8 -- Frise et drapeau --------------------------------------------------

    def frise():
        """Perles enfilées en losanges."""
        remplir(rect(-1, 92.9, 102, 8), "#1E1626")
        for i in range(70):
            for j in range(5):
                d = (i - 3) % 14
                d = min(d, 14 - d) + abs(j - 2)
                c = (
                    "#FFFFFF",
                    "#E2283E",
                    "#FFD23E",
                    "#FFFFFF",
                    "#2E7ED2",
                    "#1E3E82",
                    "#2E7ED2",
                    "#E2283E",
                    "#FFFFFF",
                    "#FFD23E",
                )[min(d, 9)]
                ovale(0.72 + 1.43 * i, 93.98 + 1.36 * j, 0.66, 0.62, c)
        ligne(-1, 92.9, 101, 92.9, "#FFD23E", 0.6)

    def drapeau():
        """Bouclier et lances sur fond pourpre, plumes bleues."""
        l, h = 18.9, 12.6
        with cadre_drapeau(l, h):
            for y, e, c in (
                (0, 12.6, "#3E5EB9"),
                (0.1875, 0.625 * 12.6, "#FFD900"),
                (0.25, 0.5 * 12.6, "#B10C0C"),
            ):
                painter.fillRect(QRectF(0, y * h, l, e), QColor(c))
            with repere(l / 2, h / 2, h / 207):
                for y, x1, x2 in ((-20, -92, 62), (-10, -104, 50), (0, -124, 126)):
                    ligne(x1, y, x2, y, "#FFD900", 4.2)
                for y, x in ((-20, 60), (-10, 48)):
                    remplir(
                        trace((x, y), (x + 13, y - 5), (x + 26, y), (x + 13, y + 5)),
                        "#FFFFFF",
                    )
                ecu = trace(
                    (-73, 0),
                    (-40, -44, 0, -44),
                    (40, -44, 73, 0),
                    (40, 44, 0, 44),
                    (-40, 44, -73, 0),
                )
                remplir(ecu, "#FFFFFF")
                with decoupe(ecu):
                    remplir(
                        trace(
                            (-80, -50),
                            (0, -50),
                            (-14, -28),
                            (6, -10),
                            (12, 6),
                            (-6, 22),
                            (14, 34),
                            (8, 50),
                            (-80, 50),
                        ),
                        "#000000",
                    )
                for k in range(9):
                    x = -44 + 10.6 * k
                    for y in (-15, 5):
                        remplir(rect(x, y, 4.6, 11), "#FFFFFF" if k < 5 else "#000000")
                for x, y in ((-110, 12), (110, 12), (-22, -22)):
                    for a in (55, 90, 125):
                        plume(x, y - 12, a, 27, 7, "#3E5EB9")

    # 1.9 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        collines()
        palissade(54.0, 101.0, 62.6)
        hutte(62.4, 66.0, 0.96)
        hutte(93.0, 65.0, 0.92)
        hutte(77.0, 69.4, 1.12)
        sibebe()
        prairie()
        elan()
        with repere(48.0, 30.4, 0.96, 8):
            skieur()
        with repere(35.6, 91.0, 1.0):
            touraco()
            panneau()
        with repere(10.4, 91.4, 1.08):
            habitante()
            bras_habitante()
        with repere(84.4, 91.4, 0.92):
            zebre()
        assombrir_bords("#1E3E5E", 46)
        frise()
        drapeau()
    finally:
        painter.restore()
