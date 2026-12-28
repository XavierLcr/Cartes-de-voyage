################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.197 – Saint-Pierre-et-Miquelon                                           #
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


def draw_saint_pierre_and_miquelon_icon(
    painter: QPainter, centre: QPointF, taille: float
):
    """
    Une nuit de Prohibition, vers 1925 : de 1920 à 1933, tout l'alcool destiné aux
    États-Unis assoiffés transitait par ce bout de France. À la lueur d'une lanterne, un
    contrebandier charge son doris de sacs de jute et de caisses de whisky, sous l'œil
    d'un phoque gris et d'un terre-neuve. Derrière : les maisons de toutes les couleurs
    du port, la Villa Cutty Sark bâtie avec des planches de caisses, le phare de la Pointe
    aux Canons et une goélette tous feux éteints. Le drapeau est celui que l'on hisse sur
    place, au navire de Jacques Cartier ; la frise est un cordage de marin.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (69, 13)  # la lune éclaire la scène
    LANTERNE = (54.6, 53.7)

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

    def brume(y, h, couleur, alpha):
        """Voile horizontal, plus dense en bas."""
        painter.fillRect(
            QRectF(-1, y, 102, h),
            degrade(0, y, 0, y + h, rgba(couleur, 0), rgba(couleur, alpha)),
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

    # 1.2 -- Nuit de brume -----------------------------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 60),
            degrade(0, 0, 0, 58, "#0A1238", "#1A2E6E", "#2E5E9E", "#5EA2BE", "#C2E2CE"),
        )
        etoiles(90, 34, random.Random(1816))
        x, y = SOLEIL
        halo(x, y, 34, 30, "#CFE8FF", 150)
        halo(x, y, 12, 12, "#FFF8DE", 220)
        ovale(
            x,
            y,
            5.4,
            5.4,
            radial(x - 1.4, y - 1.4, 7.4, "#FFFFFF", "#FFF6D6", "#E8D2A6"),
        )
        for dx, dy, r in (
            (-1.8, -1.2, 1.1),
            (1.4, 0.6, 1.4),
            (-0.8, 2.4, 0.8),
            (2.2, -2.4, 0.7),
        ):
            ovale(x + dx, y + dy, r, 0.9 * r, rgba("#D2B68E", 110))
        for px, py, l, h, a in (
            (58, 17.6, 17, 1.6, 170),
            (84, 8.0, 15, 1.3, 130),
            (42, 7.4, 12, 1.0, 110),
            (90, 24.6, 13, 1.3, 130),
        ):
            remplir(
                trace(
                    (px - l, py),
                    (px - 0.4 * l, py - 1.4 * h, px + 0.2 * l, py - 0.8 * h),
                    (px + 0.8 * l, py - h, px + l, py),
                    (px + 0.1 * l, py + 0.9 * h, px - l, py),
                ),
                rgba("#B8D2F2", a),
            )

    def goelette(x, y, e):
        """Rum-runner canadien, tous feux éteints, au large."""
        coque, voile = "#1E2250", "#8EA6D2"
        with repere(x, y, e):
            for mx, h in ((-3.6, 21), (4.4, 23)):
                ligne(mx, -2, mx, -h, coque, 0.42)
            for pts, c in (
                (
                    [(-3.2, -3.0), (-3.2, -15.6), (3.4, -18.6), (3.8, -3.4)],
                    (voile, "#D8E6F6"),
                ),
                (
                    [(4.8, -3.2), (4.8, -17.0), (11.6, -20.4), (13.6, -3.6)],
                    (voile, "#D8E6F6"),
                ),
                ([(-3.8, -16.8), (-12.6, -3.6), (-5.2, -4.6)], ("#7E96C6", "#C2D6EE")),
                ([(-4.0, -20.4), (-15.4, -3.8), (-12.0, -4.6)], ("#7E96C6", "#B2C8E6")),
            ):
                remplir(trace(*pts), degrade(pts[0][0], -10, pts[-1][0], -8, *c))
            remplir(
                trace(
                    (-13.6, -3.4),
                    (-4, -1.6, 13.8, -3.4),
                    (13.0, -0.6, 11.6, 0.8),
                    (-7.0, 0.8),
                    (-10.6, -0.6, -13.6, -3.4),
                ),
                coque,
            )
            courbe(-12.6, -2.9, -2, -1.2, 13.6, -2.8, "#7E96C6", 0.26)
            ligne(-13.0, -3.2, -18.0, -4.4, coque, 0.4)
            ligne(-18.0, -4.4, -3.6, -21, rgba(coque, 200), 0.12)

    def cap():
        """Collines pelées de Miquelon."""
        alea = random.Random(17)
        remplir(
            trace(
                (-2, 58),
                (-2, 37.0),
                (6, 32.6, 14, 34.4),
                (24, 30.2, 33, 33.0),
                (43, 34.6, 50, 39.6),
                (57, 43.2, 64, 47.4),
                (64, 58),
            ),
            degrade(0, 30, 0, 54, "#4E7AA2", "#3E5E8E", "#2A3E72"),
        )
        for _ in range(nombre(60)):
            x, y = alea.uniform(0, 46), alea.uniform(36, 46)
            courbe(
                x,
                y,
                x + 1.6,
                y - 0.8,
                x + 3.6,
                y - 0.1,
                rgba(alea.choice(("#8EBAD2", "#1E2E5E")), 90),
                0.22,
            )
        brume(38, 12, "#C2E2E2", 150)

    # 1.3 -- Port de Saint-Pierre ----------------------------------------------

    def maison(x, y, l, h, couleur, toit, alea, tambour=True, lucarne=False):
        """Maison de bois à bardeaux, avec son « tambour » contre le vent."""
        clair, fonce = mix(couleur, "#FFFFFF", 0.22), mix(couleur, "#141A4A", 0.42)
        with repere(x, y, 1):
            remplir(rect(-0.3, -1.0, l + 0.6, 1.6), "#5E6E92")
            remplir(rect(0, -h, l, h - 0.8), degrade(0, 0, l, 0, clair, couleur, fonce))
            for k in range(int(h / 0.62)):
                ligne(0, -h + 0.62 * k, l, -h + 0.62 * k, rgba("#141A4A", 70), 0.12)
            toiture = trace(
                (-0.7, -h),
                (0.7, -h - 0.34 * l),
                (l - 0.7, -h - 0.34 * l),
                (l + 0.7, -h),
            )
            remplir(
                toiture,
                degrade(0, -h - 0.34 * l, 0, -h, mix(toit, "#CFE8FF", 0.4), toit),
            )
            ligne(-0.7, -h, l + 0.7, -h, "#FFFFFF", 0.32)
            remplir(rect(0.72 * l, -h - 0.34 * l - 1.8, 1.1, 2.6), "#8E4A4E")
            if lucarne:
                for px in (0.3 * l, 0.62 * l):
                    remplir(
                        trace(
                            (px - 0.9, -h - 0.4),
                            (px - 0.9, -h - 0.17 * l),
                            (px, -h - 0.27 * l),
                            (px + 0.9, -h - 0.17 * l),
                            (px + 0.9, -h - 0.4),
                        ),
                        clair,
                    )
                    remplir(rect(px - 0.45, -h - 0.17 * l, 0.9, 1.1), "#FFD86E")
            n = 3 if l > 8 else 2
            for j in range(int((h - 1.6) / 3.0)):
                for k in range(n):
                    px, py = (k + 0.5) * l / n - 0.62, -h + 0.8 + 3.0 * j
                    if tambour and j == int((h - 1.6) / 3.0) - 1 and k == n - 1:
                        continue
                    remplir(rect(px - 0.24, py - 0.24, 1.72, 2.12), "#FFFFFF")
                    feu = alea.random() < 0.72
                    remplir(
                        rect(px, py, 1.24, 1.64),
                        (
                            degrade(0, py, 0, py + 1.6, "#FFF6C2", "#FFC04E")
                            if feu
                            else QColor("#22306A")
                        ),
                    )
                    ligne(px + 0.62, py, px + 0.62, py + 1.64, "#FFFFFF", 0.16)
                    ligne(px, py + 0.8, px + 1.24, py + 0.8, "#FFFFFF", 0.16)
            if tambour:
                px = l - 3.0
                remplir(
                    trace(
                        (px, 0),
                        (px, -3.4),
                        (px + 1.3, -4.4),
                        (px + 2.6, -3.4),
                        (px + 2.6, 0),
                    ),
                    mix(couleur, "#FFFFFF", 0.42),
                )
                remplir(rect(px + 0.7, -2.7, 1.2, 2.7), fonce)
                trait(
                    trace(
                        (px - 0.3, -3.3),
                        (px + 1.3, -4.6),
                        (px + 2.9, -3.3),
                        ferme=False,
                    ),
                    "#FFFFFF",
                    0.32,
                )

    LETTRES = {
        "C": (
            (1, 0.12),
            (0.7, 0),
            (0.25, 0),
            (0, 0.25),
            (0, 0.75),
            (0.25, 1),
            (0.7, 1),
            (1, 0.88),
        ),
        "U": ((0, 0), (0, 0.75), (0.25, 1), (0.75, 1), (1, 0.75), (1, 0)),
        "T": ((0, 0), (1, 0), (0.5, 0), (0.5, 1)),
        "Y": ((0, 0), (0.5, 0.5), (1, 0), (0.5, 0.5), (0.5, 1)),
        "S": (
            (1, 0.12),
            (0.7, 0),
            (0.25, 0),
            (0, 0.22),
            (0.25, 0.48),
            (0.75, 0.52),
            (1, 0.78),
            (0.75, 1),
            (0.25, 1),
            (0, 0.88),
        ),
        "A": ((0, 1), (0.5, 0), (1, 1), (0.8, 0.62), (0.2, 0.62)),
        "R": (
            (0, 1),
            (0, 0),
            (0.7, 0),
            (1, 0.25),
            (0.7, 0.5),
            (0, 0.5),
            (0.5, 0.5),
            (1, 1),
        ),
        "K": ((0, 0), (0, 1), (0, 0.55), (0.95, 0), (0.3, 0.4), (1, 1)),
        "W": ((0, 0), (0.25, 1), (0.5, 0.35), (0.75, 1), (1, 0)),
        "H": ((0, 0), (0, 1), (0, 0.5), (1, 0.5), (1, 0), (1, 1)),
        "I": ((0.5, 0), (0.5, 1)),
    }

    def texte(mot, x, y, h, c, ep):
        """Petit alphabet en bâtons, sans police de caractères."""
        for lettre in mot:
            if lettre in LETTRES:
                trait(
                    trace(
                        *[(x + 0.58 * h * a, y + h * b) for a, b in LETTRES[lettre]],
                        ferme=False
                    ),
                    c,
                    ep,
                )
            x += 0.86 * h

    def villa_cutty_sark(x, y, e):
        """Maison construite avec les planches des caisses de whisky."""
        alea = random.Random(1923)
        with repere(x, y, e):
            remplir(rect(-0.4, -1.2, 17.8, 2.0), "#6E7A9E")
            remplir(rect(0, -11.4, 17, 10.4), "#8E5A3E")
            for j in range(8):
                px = -alea.uniform(0, 2.4)
                while px < 17:
                    l = alea.uniform(2.4, 3.8)
                    a, b = max(0.0, px), min(17.0, px + l)
                    if b > a:
                        c = alea.choice(
                            ("#E2AE6E", "#D29A5A", "#F2C486", "#C2884E", "#DCA868")
                        )
                        remplir(
                            rect(a, -11.4 + 1.3 * j, b - a - 0.1, 1.2),
                            mix(c, "#1E2A6E", 0.018 * a),
                        )
                        if detail:
                            for q in (a + 0.2, b - 0.32):
                                ovale(q, -10.8 + 1.3 * j, 0.09, 0.09, "#5E3226")
                    px += l
            remplir(trace((-1.0, -11.2), (8.5, -18.4), (18.0, -11.2)), "#D8A262")
            for k in range(9):
                ligne(
                    -0.4 + 1.1 * k,
                    -11.9 - 0.72 * k,
                    17.4 - 1.1 * k,
                    -11.9 - 0.72 * k,
                    rgba("#8E5A3E", 190),
                    0.16,
                )
            trait(
                trace((-1.4, -10.9), (8.5, -18.6), (18.4, -10.9), ferme=False),
                "#A83A3E",
                0.9,
            )
            remplir(rect(12.6, -19.0, 1.6, 4.4), "#8E4A4E")
            remplir(rect(2.4, -13.8, 12.2, 2.3), "#FFF2D2")
            texte("CUTTY SARK", 3.1, -13.25, 1.26, "#8E2230", 0.26)
            for px in (1.6, 12.2):
                remplir(rect(px - 0.4, -9.2, 3.9, 4.2), "#FFFFFF")
                remplir(
                    rect(px, -8.8, 3.1, 3.4),
                    degrade(0, -8.8, 0, -5.4, "#FFF8CE", "#FFB84E"),
                )
                ligne(px + 1.55, -8.8, px + 1.55, -5.4, "#FFFFFF", 0.26)
                ligne(px, -7.1, px + 3.1, -7.1, "#FFFFFF", 0.26)
            remplir(rect(6.8, -8.2, 3.4, 7.2), "#FFFFFF")
            remplir(rect(7.2, -7.8, 2.6, 6.8), "#2E6E8E")
            remplir(rect(7.7, -7.2, 1.6, 1.8), "#FFD27E")

    def colline_du_bourg():
        remplir(
            trace((46, 62), (48, 49.6, 60, 46.4), (76, 41.0, 103, 38.0), (103, 62)),
            degrade(0, 40, 0, 60, "#4E6E9A", "#2E4476"),
        )

    def port():
        alea = random.Random(975)
        for x, y, l, h, c, t in (
            (66, 47.2, 6.6, 6.0, "#E2B83E", "#5E3E5E"),
            (73.6, 45.6, 6.4, 6.4, "#4E9E7E", "#3E4E6E"),
            (81, 44.6, 7.0, 6.6, "#E26E5E", "#4E4A6E"),
            (89.0, 43.6, 6.6, 6.4, "#6EA2DE", "#6E4252"),
            (96.4, 43.0, 7.0, 6.8, "#F2E2C2", "#4E4A6E"),
        ):
            maison(x, y, l, h, c, t, alea, False)
        for x, l, h, c, t, lu in (
            (56.6, 8.6, 8.2, "#D8383E", "#3E3A5E", True),
            (66.2, 7.4, 9.6, "#FFC23E", "#7E3E4E", False),
            (74.6, 8.4, 8.0, "#3E8EC2", "#4E3E5E", True),
        ):
            maison(x, 54.6, l, h, c, t, alea, True, lu)
        villa_cutty_sark(84.2, 55.0, 0.98)
        # Quai de pierre
        remplir(
            trace((52.6, 63), (54, 54.6), (103, 54.6), (103, 63)),
            degrade(0, 54.6, 0, 62, "#A2AEC6", "#6E7AA2", "#3E4A7E"),
        )
        for j in range(4):
            for k in range(17):
                x = 54 + 3.1 * k + 1.5 * (j % 2)
                ligne(x, 56.0 + 1.6 * j, x, 57.6 + 1.6 * j, rgba("#1E2A5E", 150), 0.18)
            ligne(53, 56.0 + 1.6 * j, 103, 56.0 + 1.6 * j, rgba("#1E2A5E", 150), 0.18)

    def phare(x, y, e):
        """Phare de la Pointe aux Canons, au bout du môle."""
        with repere(x, y, e):
            for a, c in ((-0.34, 90), (0.16, 74)):
                with repere(0.0, -21.6, 1, math.degrees(a)):
                    remplir(
                        (
                            trace((0, -0.7), (-62, -9.5), (-62, 9.5), (0, 0.7))
                            if a < 0
                            else trace((0, -0.7), (62, -9.5), (62, 9.5), (0, 0.7))
                        ),
                        degrade(
                            0,
                            0,
                            -62 if a < 0 else 62,
                            0,
                            rgba("#FFF6C2", 2 * c),
                            rgba("#FFF2B2", 0),
                        ),
                    )
            rocher(0, 1.2, 9, 2.8, "#8EA2C2", "#4E6296", "#2A3868", random.Random(3))
            tour = trace((-2.7, 0), (-1.9, -17.8), (1.9, -17.8), (2.7, 0))
            remplir(tour, degrade(-2.6, 0, 2.6, 0, "#FFFFFF", "#F2F2FA", "#9EAED2"))
            remplir(
                trace((-2.15, -11.8), (-1.9, -17.8), (1.9, -17.8), (2.15, -11.8)),
                degrade(-2, 0, 2, 0, "#FF5E5E", "#D8262E", "#7E1838"),
            )
            remplir(rect(-0.6, -2.8, 1.3, 2.8), "#3E4A7E")
            ovale(0, -8.0, 0.55, 0.7, "#3E4A7E")
            remplir(rect(-2.8, -18.6, 5.6, 0.9), "#3A2A4A")
            for k in range(6):
                ligne(-2.6 + 1.04 * k, -18.6, -2.6 + 1.04 * k, -20.0, "#3A2A4A", 0.16)
            ligne(-2.7, -20.0, 2.7, -20.0, "#3A2A4A", 0.2)
            remplir(
                rect(-1.4, -23.2, 2.8, 4.6),
                degrade(0, -23, 0, -18.6, "#FFFDE2", "#FFE07E"),
            )
            remplir(trace((-2.0, -23.0), (0, -26.2, 2.0, -23.0)), "#D8262E")
            ovale(0, -25.2, 0.4, 0.4, "#3A2A4A")
            halo(0, -21.4, 7, 6, "#FFF6C2", 230)

    # 1.4 -- Mer et doris ------------------------------------------------------

    def mer():
        painter.fillRect(
            QRectF(0, 53.4, 100, 47),
            degrade(0, 53, 0, 94, "#7EC2C6", "#2E7E9E", "#164A80", "#0E2250"),
        )
        alea = random.Random(1933)
        vagues(55, 92, ("#A2E2DA", "#0E2E66", "#4EA2B2", "#0A1E4E"), alea, 130, -2, 102)
        reflets(SOLEIL[0] - 30, 56, 70, ("#FFFFFF", "#DFF6F2"), alea, 26, 9)
        reflets(11, 58, 67, ("#FFF2B2", "#FFE28E"), alea, 18, 5)

    def caisse(x, y, l, h, mot, alea, angle=0):
        with repere(x, y, 1, angle):
            remplir(
                rect(0, -h, l, h), degrade(0, 0, l, 0, "#D89E5A", "#F2C27E", "#FFD892")
            )
            n = 3
            for k in range(1, n):
                ligne(0, -h + k * h / n, l, -h + k * h / n, "#8E5230", 0.24)
            for px in (0, l - 1.0):
                remplir(rect(px, -h, 1.0, h), "#C2824A")
                for k in range(n):
                    ovale(px + 0.5, -h + (k + 0.5) * h / n, 0.16, 0.16, "#5E3226")
            trait(rect(0, -h, l, h), "#6E3A26", 0.26)
            ht = min(0.34 * h, 0.74 * (l - 2.4) / (0.86 * len(mot) - 0.28))
            large = 0.86 * ht * len(mot) - 0.28 * ht
            texte(mot, (l - large) / 2, -0.5 * h - ht / 2, ht, "#7E2A2A", 0.16 * ht)

    def sac(x, y, e, angle=0):
        """Six bouteilles cousues dans du jute, plus silencieuses que des caisses."""
        alea = random.Random(int(10 * x))
        with repere(x, y, e, angle):
            forme = trace(
                (-2.9, 0),
                (-3.7, -2.8, -2.6, -5.2),
                (-1.6, -6.2, -0.8, -6.4),
                (-1.4, -7.8, -1.0, -8.2),
                (0.2, -7.6, 1.2, -8.2),
                (1.4, -7.4, 0.8, -6.4),
                (2.2, -6.2, 2.8, -5.0),
                (3.7, -2.6, 2.9, 0),
                (0, 0.6, -2.9, 0),
            )
            remplir(forme, degrade(-3, 0, 3, 0, "#A87E52", "#D2A872", "#F2D09A"))
            with decoupe(forme):
                for k in range(9):
                    ligne(-4 + k, -8, -4.6 + k * 1.05, 1, rgba("#7E5636", 100), 0.13)
                    ligne(-4, -7.6 + k, 4, -7.8 + k, rgba("#7E5636", 90), 0.13)
                for px in (-1.6, 0.2, 1.8):
                    courbe(
                        px, -5.2, px + 0.8, -2.6, px + 0.2, 0, rgba("#6E4A32", 130), 0.3
                    )
            ligne(-1.3, -6.5, 1.2, -6.5, "#7E3A2E", 0.5)

    def doris(x, y, e):
        """Doris jaune à fond plat, chargé à ras bord."""
        alea = random.Random(12)
        with repere(x, y, e):
            ovale(2, 2.4, 30, 2.6, rgba("#081838", 170))
            # Intérieur
            remplir(
                trace(
                    (-29, -13.0),
                    (-14, -8.4, 4, -8.0),
                    (20, -8.4, 31, -13.6),
                    (18, -11.4, 2, -11.2),
                    (-16, -11.4, -29, -13.0),
                ),
                "#6E3E26",
            )
            sac(-17.0, -7.8, 1.06, -8)
            sac(-11.6, -7.0, 1.12, 5)
            caisse(-7.0, -6.6, 11.4, 7.6, "WHISKY", alea)
            caisse(-5.4, -14.2, 9.4, 6.0, "CUTTY", alea, -2)
            sac(20.4, -8.0, 1.0, 8)
            coque = trace(
                (-29.4, -13.4),
                (-14, -7.8, 4, -7.2),
                (20, -7.6, 31.4, -14.2),
                (28.6, -5.0, 22.6, 1.4),
                (4, 3.0, -18.4, 1.4),
                (-25.0, -5.0, -29.4, -13.4),
            )
            remplir(
                coque,
                degrade(-29, 0, 31, 0, "#C28A1E", "#FFC82E", "#FFE27A", "#F2B22E"),
            )
            with decoupe(coque):
                for k, c in enumerate(("#B2741E", "#FFF2A2", "#B2741E", "#B2741E")):
                    d = 3.0 * k
                    courbe(
                        -29,
                        -10.4 + d,
                        2,
                        -2.4 + d * 0.85,
                        31,
                        -11.0 + d,
                        rgba(c, 190),
                        0.3,
                    )
                remplir(
                    trace((-30, -1.8), (2, 1.2, 32, -1.8), (32, 6), (-30, 6)),
                    rgba("#8E3E2A", 210),
                )
                halo(8, -5, 14, 5, "#FFFBD2", 150)
            trait(
                trace(
                    (-29.4, -13.4),
                    (-14, -7.8, 4, -7.2),
                    (20, -7.6, 31.4, -14.2),
                    ferme=False,
                ),
                "#2E6E8E",
                1.0,
            )
            trait(
                trace(
                    (-29.4, -13.8),
                    (-14, -8.2, 4, -7.6),
                    (20, -8.0, 31.4, -14.6),
                    ferme=False,
                ),
                "#8ED2E2",
                0.28,
            )
            trait(
                trace((31.0, -13.4), (33.0, -8, 32.0, 2.2), ferme=False), "#E2C28E", 0.5
            )
            trait(
                trace((29.6, 2.4), (32, 3.4, 34.4, 2.2), ferme=False),
                rgba("#D2F6F2", 200),
                0.4,
            )
            for k in range(4):
                courbe(
                    -22 + 11 * k,
                    2.2,
                    -17 + 11 * k,
                    1.0,
                    -12 + 11 * k,
                    2.4,
                    rgba("#D2F6F2", 200),
                    0.5,
                )

    def contrebandier(x, y, e):
        """Ciré, casquette, lanterne levée et caisse sous le bras."""
        peau, peau2 = "#F2B68A", "#A85E4A"
        cire, clair, ombre = "#4E6A5E", "#A2B27E", "#1E2E4A"
        with repere(x, y, e):
            remplir(
                trace((-4.6, 1), (-4.4, -13), (4.6, -13), (5.0, 1)),
                degrade(-5, 0, 5, 0, "#1A2448", "#3E4E6E", "#6E7A7E"),
            )
            ligne(0.2, 0, 0.1, -11, "#141C3E", 0.4)
            manteau = trace(
                (-5.6, -31),
                (-7.4, -22, -7.0, -8.0),
                (0, -6.4, 7.4, -8.0),
                (7.6, -22, 5.8, -31),
                (3, -33.4, 0, -33.4),
                (-3, -33.4, -5.6, -31),
            )
            remplir(manteau, degrade(-7, 0, 7, 0, ombre, cire, clair))
            ligne(0.8, -31, 1.0, -7.2, ombre, 0.4)
            for k in range(4):
                ovale(2.0, -28 + 5 * k, 0.5, 0.5, "#FFD27E")
            for px in (-5.0, 3.0):
                remplir(rect(px, -15.6, 3.0, 0.8), ombre)
            for s, c in ((-1, ombre), (1, "#D8D29A")):
                remplir(
                    trace(
                        (0.4, -31.0),
                        (1.6 * s + 0.4, -34.6),
                        (4.2 * s, -32.2),
                        (2.4 * s, -27.4),
                    ),
                    c,
                )
            remplir(
                trace(
                    (-3.0, -34.0), (0, -30.4, 3.6, -34.0), (3.4, -36.0), (-2.6, -36.0)
                ),
                "#C22A36",
            )
            for k in range(3):
                courbe(
                    -2.6,
                    -34.8 + 0.8 * k,
                    0.2,
                    -32.4 + 0.8 * k,
                    3.2,
                    -34.8 + 0.8 * k,
                    "#7E1A32",
                    0.24,
                )
            with repere(0.4, -35.6, 1.12, 3):
                remplir(
                    trace(
                        (-3.4, -7.4),
                        (-4.2, -3, -3.0, -0.2),
                        (3, -0.2),
                        (3.8, -3, 3.4, -7.4),
                    ),
                    "#3E2436",
                )
                visage = trace(
                    (-3.3, -6.6),
                    (-3.4, -2.6, -2.2, -0.8),
                    (0, 1.0, 2.0, -0.6),
                    (3.5, -2.4, 3.6, -6.4),
                    (3.2, -9, 0, -9),
                    (-3.2, -9, -3.3, -6.6),
                )
                remplir(visage, degrade(-3.2, 0, 3.4, 0, peau2, peau, "#FFE2B2"))
                ovale(-3.3, -4.4, 0.7, 1.0, peau2)
                remplir(
                    trace(
                        (-2.6, -3.2),
                        (0.6, -2.2, 3.4, -3.2),
                        (3.0, -0.2, 0.4, 0.7),
                        (-2.0, 0.2, -2.6, -3.2),
                    ),
                    rgba("#6E3E3A", 170),
                )
                for px in (-0.6, 2.2):
                    ovale(px, -4.9, 0.72, 0.56, "#FFFFFF")
                    ovale(px + 0.24, -4.86, 0.36, 0.42, "#1E1A2E")
                    trait(
                        trace(
                            (px - 0.9, -6.0), (px, -6.5, px + 0.9, -5.9), ferme=False
                        ),
                        "#3E2436",
                        0.42,
                    )
                remplir(
                    trace(
                        (1.0, -4.9),
                        (2.0, -3.2, 1.7, -2.8),
                        (1.0, -2.5, 0.5, -2.9),
                        (0.6, -4, 1.0, -4.9),
                    ),
                    "#E29A6E",
                )
                trait(
                    trace((0.2, -1.4), (1.2, -1.0, 2.2, -1.5), ferme=False),
                    "#6E2A2E",
                    0.34,
                )
                remplir(
                    trace(
                        (-4.4, -6.6),
                        (-4.8, -11.0, -0.4, -10.8),
                        (4.4, -10.8, 4.6, -7.0),
                        (0, -8.2, -4.4, -6.6),
                    ),
                    degrade(-4, 0, 4, 0, "#22284E", "#4E5672", "#8E8E8A"),
                )
                remplir(
                    trace(
                        (-1.4, -7.6), (2.6, -8.6, 6.0, -6.2), (3.0, -6.4, -1.4, -6.8)
                    ),
                    "#1A1E3E",
                )
                ovale(-0.2, -10.8, 0.5, 0.36, "#8E8E8A")
            # Bras gauche : appuyé sur la caisse
            bras = lisser(
                [(-5.0, -29.4), (-9.0, -22.6), (-8.4, -16.4), (-4.2, -13.6)], 8
            )
            m = ruban(bras, (2.2, 2.3, 2.0, 1.4))
            m.addEllipse(QPointF(-5.0, -29.4), 2.2, 2.2)
            m.setFillRule(Qt.FillRule.WindingFill)
            remplir(m, degrade(-10, 0, -3, 0, "#16224A", "#2E4258"))
            # Bras droit : lanterne levée
            bras = lisser([(5.0, -29.4), (9.6, -24.6), (14.4, -27.2), (17.6, -32.8)], 8)
            m = ruban(bras, (2.3, 2.3, 1.9, 1.3))
            m.addEllipse(QPointF(5.0, -29.4), 2.3, 2.3)
            m.setFillRule(Qt.FillRule.WindingFill)
            remplir(m, degrade(4, 0, 18, 0, cire, clair, "#F2E6A2"))
            ovale(18.3, -33.9, 1.35, 1.2, "#FFD2A2")
            for k in range(3):
                ligne(17.3, -34.4 + 0.6 * k, 19.3, -34.3 + 0.6 * k, peau2, 0.18)

    def lanterne():
        x, y = LANTERNE
        for r, a in ((26, 90), (13, 150), (6.5, 220)):
            halo(x, y, r, 0.9 * r, "#FFD87E", a)
        trait(
            trace(
                (x - 1.5, y - 2.4),
                (x - 1.6, y - 5.4, x, y - 5.4),
                (x + 1.6, y - 5.4, x + 1.5, y - 2.4),
                ferme=False,
            ),
            "#4E2E32",
            0.32,
        )
        remplir(
            rect(x - 1.7, y - 2.0, 3.4, 4.2),
            degrade(0, y - 2, 0, y + 2, "#FFF6C2", "#FFFFFF", "#FFC84E"),
        )
        remplir(
            trace(
                (x, y - 1.6),
                (x + 1.0, y + 0.2, x, y + 1.4),
                (x - 1.0, y + 0.2, x, y - 1.6),
            ),
            "#FF8E2E",
        )
        for dx in (-1.6, 1.6):
            ligne(x + dx, y - 2.2, x + dx, y + 2.4, "#4E2E32", 0.3)
        for yy, l in ((-2.8, 2.1), (2.2, 2.2)):
            remplir(rect(x - l, y + yy, 2 * l, 0.8), "#6E3E32")
        remplir(trace((x - 1.6, y - 2.8), (x, y - 4.2), (x + 1.6, y - 2.8)), "#6E3E32")

    def terre_neuve(x, y, e):
        """Le chien sauveteur, assis à la proue."""
        noir, brun, reflet = "#141430", "#2E2A4E", "#B28E6E"
        alea = random.Random(8)
        with repere(x, y, e):
            corps = trace(
                (-6.6, 0),
                (-8.6, -6, -4.8, -10.6),
                (-3.8, -13.4, -4.4, -15.6),
                (-6.2, -16.0, -8.0, -15.4),
                (-9.6, -15.4, -9.7, -16.8),
                (-9.4, -18.4, -7.2, -19.0),
                (-6.4, -21.8, -3.2, -22.2),
                (0.6, -22.2, 1.8, -18.8),
                (2.6, -15.6, 4.6, -12.6),
                (8.0, -7.4, 6.8, 0),
            )
            remplir(corps, degrade(-9, 0, 6, 0, "#7E6A6A", brun, noir))
            with decoupe(corps):
                for _ in range(nombre(130)):
                    px, py = alea.uniform(-8, 6), alea.uniform(-21, 0)
                    courbe(
                        px,
                        py,
                        px + 0.5,
                        py + 1.0,
                        px + 0.1,
                        py + 2.0,
                        rgba(reflet if px < -2 else "#5E5E8E", 130),
                        0.24,
                    )
            for px in (-5.2, -1.6):
                remplir(
                    trace(
                        (px - 1.4, 0.6), (px - 1.2, -7), (px + 1.4, -7), (px + 1.5, 0.6)
                    ),
                    degrade(px - 1, 0, px + 1.5, 0, "#5E4E5E", noir),
                )
                ovale(px - 0.2, 0.4, 1.8, 0.9, "#3E3652")
            remplir(
                trace(
                    (-1.4, -20.8),
                    (1.8, -19.8, 2.4, -16.2),
                    (2.0, -13.4, 0.2, -13.6),
                    (-1.8, -15.2, -1.4, -20.8),
                ),
                degrade(-1, 0, 2, 0, "#3E3656", "#0E0E26"),
            )
            ovale(-9.2, -17.2, 0.75, 0.62, "#0A0A1A")
            ovale(-9.4, -17.5, 0.24, 0.18, "#FFFFFF")
            ovale(-5.4, -18.6, 0.66, 0.7, "#B26A3A")
            ovale(-5.5, -18.6, 0.42, 0.5, "#0A0A1A")
            ovale(-5.66, -18.85, 0.18, 0.18, "#FFFFFF")
            remplir(trace((-8.4, -15.5), (-7.4, -13.4, -6.4, -15.6)), "#F27E8E")
            courbe(-9.0, -15.8, -7.4, -15.0, -5.2, -16.2, "#0A0A1A", 0.3)

    def phoque(x, y, e):
        """Phoque gris du Grand Barachois, curieux de tout."""
        robe, clair, ombre = "#8E9EB2", "#E2E6E2", "#3E4E7A"
        alea = random.Random(21)
        with repere(x, y, e):
            corps = trace(
                (-9.0, 4),
                (-9.4, -3, -6.6, -8.0),
                (-5.6, -12.6, -3.8, -14.8),
                (-1, -17.6, 2.6, -16.4),
                (5.4, -15.4, 6.4, -12.6),
                (8.6, -11.8, 8.8, -10.0),
                (8.6, -8.0, 5.8, -7.8),
                (6.2, -4, 7.8, 3.8),
                (0, 6.4, -9.0, 4),
            )
            remplir(corps, degrade(-8, 0, 8, 0, ombre, robe, clair))
            with decoupe(corps):
                for _ in range(nombre(46)):
                    px, py = alea.uniform(-9, 6), alea.uniform(-15, 4)
                    ovale(
                        px,
                        py,
                        alea.uniform(0.2, 0.7),
                        alea.uniform(0.2, 0.5),
                        rgba(ombre, 150),
                    )
                halo(7, -4, 6, 8, "#FFF2C2", 150)
            ovale(2.4, -12.6, 1.15, 1.2, "#0E1024")
            ovale(2.8, -13.0, 0.4, 0.4, "#FFFFFF")
            ovale(2.0, -12.2, 0.18, 0.18, "#FFFFFF")
            courbe(1.0, -14.6, 2.2, -15.2, 3.4, -14.5, ombre, 0.3)
            ovale(8.0, -11.0, 0.95, 0.66, "#1E2040")
            trait(
                trace((8.0, -10.4), (7.4, -9.2, 5.4, -9.4), ferme=False),
                "#2A3058",
                0.34,
            )
            for k in range(4):
                ovale(5.4 + 0.5 * k, -10.4 + 0.2 * (k % 2), 0.13, 0.13, ombre)
                courbe(
                    5.6 + 0.4 * k,
                    -10.2,
                    6.0 + 1.0 * k,
                    -8.6,
                    5.4 + 1.6 * k,
                    -7.2 + 0.2 * k,
                    "#FFFFFF",
                    0.14,
                )
            ovale(-3.6, -11.8, 0.32, 0.5, "#2A3058")
            for r, a in ((11.5, 230), (15, 140)):
                trait(
                    trace(
                        (-r, 3.0),
                        (-0.5 * r, 5.4, 0, 5.2),
                        (0.6 * r, 5.4, r, 2.8),
                        ferme=False,
                    ),
                    rgba("#D2F6F2", a),
                    0.6,
                )

    def nappes():
        """Bancs de brume qui rampent au ras de l'eau."""
        for x, y, rx, ry, a in (
            (30, 54.6, 34, 3.0, 150),
            (74, 60.6, 30, 1.8, 110),
            (4, 64, 20, 2.4, 90),
        ):
            halo(x, y, rx, ry, "#DFF2EE", a)

    def frise():
        """Cordage toronné et nœuds plats."""
        painter.fillRect(QRectF(0, 93.4, 100, 6.6), QColor("#0E1A4A"))
        for y in (93.4, 99.5):
            painter.fillRect(QRectF(0, y, 100, 0.5), QColor("#FFC82E"))
        pas = 1.3 if detail else 2.6
        corde = rect(-1, 95.6, 102, 2.4)
        remplir(corde, degrade(0, 95.6, 0, 98, "#FFEBC2", "#E2BE86", "#8E6240"))
        with decoupe(corde):
            for k in range(int(104 / pas)):
                courbe(
                    -2 + pas * k,
                    98.2,
                    -1.4 + pas * k,
                    96.4,
                    -0.4 + pas * k,
                    95.4,
                    "#7E5234",
                    0.26,
                )
        for k in range(6):
            x = 9 + 16.6 * k
            for ep, c in ((1.5, "#6E4630"), (1.0, "#FFE2AE")):
                for s in (-1, 1):
                    trait(
                        trace(
                            (x - 3.6 * s, 96.8 - 0.7),
                            (x + 1.0 * s, 94.0, x + 2.6 * s, 95.6),
                            (x + 3.4 * s, 96.8, x + 2.6 * s, 98.0),
                            (x + 1.0 * s, 99.6, x - 3.6 * s, 96.8 + 0.7),
                            ferme=False,
                        ),
                        c,
                        ep,
                    )

    def drapeau():
        """Drapeau local : bandes basque, bretonne et normande, navire de Cartier."""
        l, h = 22.5, 15.0
        bleu, jaune, rouge = "#0092C8", "#FFCF00", "#CC0000"
        with cadre_drapeau(15.6, 10.4):
            painter.scale(10.4 / h, 10.4 / h)
            painter.fillRect(QRectF(0, 0, l, h), QColor(bleu))
            b, c = 0.27 * l, h / 3
            # Pays basque
            painter.fillRect(QRectF(0, 0, b, c), QColor(rouge))
            with decoupe(rect(0, 0, b, c)):
                for x1, y1, x2, y2 in ((0, 0, b, c), (0, c, b, 0)):
                    ligne(x1, y1, x2, y2, "#009B48", 0.8)
                ligne(b / 2, 0, b / 2, c, "#FFFFFF", 0.8)
                ligne(0, c / 2, b, c / 2, "#FFFFFF", 0.8)
            # Bretagne
            painter.fillRect(QRectF(0, c, b, c), QColor("#FFFFFF"))
            for j in range(3):
                for k in range(5 if j % 2 == 0 else 4):
                    x, y = b * (0.1 + 0.2 * k + 0.1 * (j % 2)), c * (1.2 + 0.3 * j)
                    remplir(
                        trace(
                            (x, y - 0.5),
                            (x + 0.2, y + 0.2, x + 0.42, y + 0.6),
                            (x, y + 0.4),
                            (x - 0.42, y + 0.6),
                            (x - 0.2, y + 0.2, x, y - 0.5),
                        ),
                        "#000000",
                    )
            # Normandie
            painter.fillRect(QRectF(0, 2 * c, b, c + 0.1), QColor(rouge))
            for k in range(2):
                with repere(0.5 * b, c * (2.27 + 0.47 * k), 0.92):
                    remplir(
                        trace(
                            (-2.0, -0.5),
                            (0, -0.9, 1.4, -0.4),
                            (2.0, -0.2, 1.9, 0.3),
                            (0, 0.3, -1.6, 0.3),
                            (-2.2, 0.2, -2.0, -0.5),
                        ),
                        jaune,
                    )
                    ovale(-2.1, -0.6, 0.62, 0.56, jaune)
                    for px in (-1.6, -0.7, 0.9, 1.6):
                        ligne(px, 0, px - 0.3, 0.92, jaune, 0.34)
                    trait(
                        trace(
                            (1.8, -0.1),
                            (3.0, -0.4, 2.2, -1.0),
                            (1.4, -1.2, 1.7, -0.8),
                            ferme=False,
                        ),
                        jaune,
                        0.26,
                    )
            # Navire
            with repere(b + 0.5 * (l - b), 0.70 * h, 0.94):
                for px, y in ((-3.6, -7.0), (0.2, -8.4), (3.8, -7.0)):
                    ligne(px, 0, px, y, jaune, 0.26)
                    remplir(trace((px, y), (px + 1.5, y + 0.3), (px, y + 0.7)), rouge)
                for px, y, a, b2 in (
                    (-3.6, -5.8, 1.3, 1.9),
                    (-3.6, -3.4, 1.7, 2.0),
                    (0.2, -7.0, 1.5, 2.2),
                    (0.2, -4.2, 2.0, 2.6),
                    (3.8, -5.6, 1.4, 3.4),
                ):
                    remplir(
                        trace(
                            (px - a, y),
                            (px + a, y),
                            (px + a - 0.6, y + 0.5 * b2, px + a, y + b2),
                            (px, y + b2 - 0.4, px - a, y + b2),
                            (px - a - 0.8, y + 0.5 * b2, px - a, y),
                        ),
                        "#FFFFFF",
                    )
                remplir(
                    trace(
                        (-6.6, -1.6),
                        (-4.4, -1.4),
                        (-4.0, -0.6),
                        (2.6, -0.6),
                        (3.0, -2.0),
                        (6.2, -2.4),
                        (5.6, 1.4, 4.4, 2.2),
                        (-3.8, 2.2),
                        (-5.2, 1.2, -6.6, -1.6),
                    ),
                    jaune,
                )
                ligne(-6.0, -1.4, -7.6, -2.8, jaune, 0.32)
                courbe(-5.4, 0.2, 0, 1.4, 5.6, -0.4, "#000000", 0.2)
            for j, y in enumerate((0.86 * h, 0.95 * h)):
                for k in range(9):
                    x = b + 1.0 + 2.0 * k - 1.0 * j
                    if x - 0.9 < b:
                        continue
                    trait(
                        trace(
                            (x - 0.9, y),
                            (x - 0.3, y - 0.8, x + 0.1, y - 0.1),
                            (x + 0.5, y + 0.3, x + 0.9, y - 0.1),
                            ferme=False,
                        ),
                        "#FFFFFF",
                        0.3,
                    )

    def bandeau(x, y, l, h, couleur):
        painter.fillRect(QRectF(x, y, l, h), QColor(couleur))

    def france(l, h):
        """Drapeau français."""
        for i, c in enumerate(("#002654", "#FFFFFF", "#CE1126")):
            bandeau(i * l / 3, 0, l / 3 + 0.05, h, c)

    def drapeau_national():
        """Drapeau de l'État dont dépend le territoire, à côté du sien."""
        l, h = 15.6, 10.4
        with cadre_drapeau(l, h, 21.2):
            france(l, h)

    # 1.5 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        cap()
        colline_du_bourg()
        mer()
        goelette(25.6, 55.4, 0.54)
        port()
        phare(10.2, 56.0, 0.98)
        nappes()
        terre_neuve(22.6, 75.8, 0.74)
        contrebandier(37.6, 79.4, 0.92)
        doris(42.0, 85.6, 0.94)
        lanterne()
        phoque(86.0, 86.0, 0.86)
        assombrir_bords("#060A2A", 120)
        frise()
        drapeau()
        drapeau_national()
    finally:
        painter.restore()
