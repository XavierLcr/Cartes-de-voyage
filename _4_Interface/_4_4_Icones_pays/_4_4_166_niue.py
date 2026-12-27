################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.166 – Niue                                                               #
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


def draw_niue_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    Nuit claire sur le « Rocher de Polynésie », premier pays entier classé pour
    son ciel étoilé : la Voie lactée passe derrière l'arche de Talava, une
    baleine à bosse bondit au large et une pirogue rentre à la lanterne. Dans
    la vasque de corail nagent des serpents de mer katuali ; un crabe de
    cocotier, l'uga, garde le platier.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (90.0, 33.0)  # la lune
    HORIZON = 50.0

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

    def union_jack(l, h, bleu="#012169", rouge="#C8102E"):
        """Drapeau britannique dans le rectangle (0, 0, l, h)."""

        def barre(x1, y1, x2, y2, couleur, epaisseur):
            painter.strokePath(
                trace((x1, y1), (x2, y2), ferme=False),
                QPen(
                    QColor(couleur),
                    epaisseur,
                    Qt.PenStyle.SolidLine,
                    Qt.PenCapStyle.FlatCap,
                ),
            )

        painter.save()
        painter.setClipRect(QRectF(0, 0, l, h), Qt.ClipOperation.IntersectClip)
        painter.fillRect(QRectF(0, 0, l, h), QColor(bleu))
        for y1, y2 in ((0, h), (h, 0)):
            barre(0, y1, l, y2, "#FFFFFF", h * 0.2)
        triangles = QPainterPath()
        for a, b in (
            ((0, 0), (0, h / 2)),
            ((l / 2, 0), (l, 0)),
            ((l, h), (l, h / 2)),
            ((l / 2, h), (0, h)),
        ):
            triangles.addPath(trace((l / 2, h / 2), a, b))
        with decoupe(triangles):
            for y1, y2 in ((0, h), (h, 0)):
                barre(0, y1, l, y2, rouge, h * 0.133)
        for couleur, e in (("#FFFFFF", h / 3), (rouge, h / 5)):
            barre(l / 2, 0, l / 2, h, couleur, e)
            barre(0, h / 2, l, h / 2, couleur, e)
        painter.restore()

    def assombrir_bords(couleur, alpha, x=52, y=46):
        bords = QRadialGradient(QPointF(x, y), 78)
        bords.setColorAt(0.6, rgba(couleur, 0))
        bords.setColorAt(1.0, rgba(couleur, alpha))
        painter.fillRect(QRectF(0, 0, 100, 100), QBrush(bords))

    # 1.2 -- Ciel étoilé -------------------------------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, HORIZON + 1),
            degrade(
                0, 0, 0, HORIZON, "#050A26", "#0D1A4E", "#1D3A7A", "#2F6A9A", "#6AB4B4"
            ),
        )
        alea = random.Random(20)
        # Voie lactée : halos croisés, puis poussière d'étoiles
        for i in range(34 if detail else 16):
            t = i / (33 if detail else 15)
            x, y = 22 + 62 * t, 46 - 50 * t + 2.4 * math.sin(i * 0.9)
            halo(
                x,
                y,
                alea.uniform(6, 10),
                alea.uniform(4, 6.6),
                alea.choice(("#8E7CE8", "#5FA8E8", "#E8A0D8", "#7FE0E0")),
                44,
            )
            halo(x + 1, y - 0.6, 5, 2.6, "#FFF1E0", 52)
        for i in range(10):  # nuages sombres
            t = (i + 0.5) / 10
            halo(
                23 + 62 * t,
                45.4 - 50 * t + 1.6 * math.sin(i * 1.7),
                5.2,
                1.4,
                "#0A1440",
                120,
            )
        for _ in range(nombre(620)):
            t = alea.random()
            d = alea.gauss(0, 5.2)
            x, y = 22 + 62 * t + d * 0.62, 46 - 50 * t + d * 0.78
            r = alea.uniform(0.05, 0.16)
            ovale(
                x,
                y,
                r,
                r,
                rgba(
                    alea.choice(("#FFFFFF", "#FFE9C8", "#C9E4FF", "#FFD0EE")),
                    alea.uniform(130, 255),
                ),
            )
        etoiles(320, 48, alea)
        for x, y, r in (
            (30.6, 14.8, 0.4),
            (52, 5.6, 0.34),
            (76.4, 9.4, 0.46),
            (69, 25.4, 0.3),
            (95.4, 14.6, 0.34),
            (45, 21, 0.28),
            (60, 39, 0.26),
        ):
            halo(x, y, r * 5, r * 5, "#BFD8FF", 190)
            remplir(etoile(x, y, r * 3, 0.13, 4), "#FFFFFF")
        ligne(56, 16.6, 66.6, 11.8, rgba("#FFFFFF", 60), 0.5)
        ligne(60, 14.8, 66.6, 11.8, "#FFFFFF", 0.24)
        lx, ly = SOLEIL
        halo(lx, ly, 26, 22, "#CFF3F0", 170)
        halo(lx, ly, 10, 10, "#FFFFFF", 180)
        ovale(
            lx,
            ly,
            4.9,
            4.9,
            radial(lx - 1.4, ly - 1.4, 7, "#FFFFFF", "#FFF9E2", "#D9DCD6"),
        )
        for x, y, r in (
            (-1.6, -0.6, 1.0),
            (1.2, 1.4, 1.3),
            (1.6, -1.8, 0.7),
            (-0.8, 2.2, 0.6),
        ):
            ovale(lx + x, ly + y, r, r * 0.9, rgba("#B9BEC4", 90))

    def ocean():
        remplir(
            rect(-1, HORIZON, 102, 30),
            degrade(0, HORIZON, 0, 78, "#4FA8B0", "#1F6A92", "#123F74", "#0C2A58"),
        )
        alea = random.Random(9)
        vagues(
            HORIZON + 0.6, 78, ("#BFF3EE", "#7FC8E0", "#0A2350", "#FFFFFF"), alea, 520
        )
        reflets(
            SOLEIL[0], HORIZON + 0.4, 76, ("#FFFFFF", "#E9FFF8", "#BFF0EA"), alea, 260
        )

    # 1.3 -- Baleine à bosse ---------------------------------------------------

    def baleine(x, y, e, angle):
        dos = degrade(-8, 0, 8, 0, "#0C1838", "#1E3462", "#3E6A9A", "#9AD0E4")
        with repere(x, y, e, angle):
            nageoire = trace(
                (3.0, -17.4),
                (8.4, -21.6, 13.4, -24.0, 17.4, -24.0),
                (17.0, -21.4, 12.4, -17.0, 5.6, -13.6),
            )
            remplir(nageoire, degrade(3, 0, 17, 0, "#1A2C58", "#4A7AA8", "#CFEAF4"))
            corps = trace(
                (6.6, 4),
                (7.4, -5, 7.4, -14, 5.4, -22),
                (4.2, -27, 2.4, -31.4, -0.6, -34.2),
                (-1.8, -35.0, -3.4, -34.4, -4.2, -32.6),
                (-6.2, -28, -8.4, -20, -8.4, -11),
                (-8.4, -5, -7.6, 0, -6.4, 4),
            )
            remplir(corps, dos)
            with decoupe(corps):
                # Gorge claire et sillons ventraux
                gorge = trace(
                    (-3.6, -34.0),
                    (-0.6, -29, 0.4, -22, -0.8, -14),
                    (-1.8, -7, -2.6, -2, -2.0, 5),
                    (-12, 5),
                    (-12, -34),
                )
                remplir(gorge, degrade(-9, 0, 1, 0, "#7FA4C4", "#D3E9F0", "#FFFFFF"))
                sillons = QPainterPath()
                for i in range(11):
                    k = i / 10
                    sillons.moveTo(-3.7 - 0.5 * k, -33.0 + 1.4 * k)
                    sillons.cubicTo(
                        -0.9 - 5.4 * k,
                        -28 + 1.5 * k,
                        -0.2 - 7.6 * k,
                        -20,
                        -1.4 - 6.4 * k,
                        -9 + 4 * k,
                    )
                trait(sillons, rgba("#3E6488", 200), 0.26)
                halo(-7, -6, 5, 12, "#0C1838", 120)
                halo(5.6, -14, 2.6, 16, "#CFF3F6", 150)
            # Bouche, œil, tubercules, balanes
            trait(
                trace(
                    (-2.6, -34.2),
                    (0.2, -29.6, 1.2, -25.6, 1.0, -22.0),
                    (0.9, -20.8, 1.8, -20.0, 2.6, -20.2),
                    ferme=False,
                ),
                "#081028",
                0.36,
            )
            ovale(2.7, -21.4, 0.42, 0.36, "#050A18")
            ovale(2.58, -21.54, 0.13, 0.13, "#FFFFFF")
            for px, py in (
                (-0.6, -32.6),
                (0.6, -31.0),
                (1.6, -29.0),
                (0.9, -28.2),
                (2.5, -27.0),
                (1.9, -25.6),
                (3.4, -24.8),
                (3.0, -23.2),
                (-0.1, -30.6),
            ):
                ovale(px, py, 0.44, 0.38, "#0C1838")
                ovale(px + 0.1, py - 0.1, 0.24, 0.2, "#6FA0C4")
            alea = random.Random(4)
            for _ in range(nombre(30)):
                px, py = -3.0 + alea.gauss(0, 0.9), -31.6 + alea.gauss(0, 1.4)
                ovale(px, py, 0.15, 0.15, "#EAF6F4")
            # Aileron dorsal
            remplir(
                trace(
                    (6.6, -9.4),
                    (8.8, -8.4, 9.2, -6.8, 8.6, -5.2),
                    (7.8, -5.6, 7.2, -5.6, 7.0, -5.0),
                ),
                "#2A4A7A",
            )
            # Longue pectorale blanche, bord bosselé
            bord = lisser(
                [(-1.4, -15.0), (-7, -20.4), (-12.6, -22.6), (-18.6, -22.4)], 7
            )
            axe2 = lisser(
                [(-18.6, -22.4), (-14.6, -17.8), (-8.4, -13.6), (-2.2, -10.6)], 7
            )
            pect = trace(*bord, *axe2)
            remplir(pect, degrade(-2, -12, -17, -22, "#5E86AE", "#D9EEF4", "#FFFFFF"))
            with decoupe(pect):
                for i in range(5):
                    courbe(
                        -3 - 2.6 * i,
                        -14.6 - 1.2 * i,
                        -5 - 2.6 * i,
                        -15.6 - 1.1 * i,
                        -6.4 - 2.6 * i,
                        -16.4 - 0.9 * i,
                        rgba("#2A4A7A", 110),
                        0.3,
                    )
            for px, py in bord[3::3]:
                ovale(px, py, 0.6, 0.46, "#EAF6FA")
            trait(
                trace(
                    (6.9, 1),
                    (7.4, -5, 7.4, -14, 5.4, -22),
                    (4.2, -27, 2.4, -31.4, -0.6, -34.2),
                    ferme=False,
                ),
                "#E6FFFA",
                0.34,
            )

    def gerbe(x, y, e):
        """Écume soulevée par le saut."""
        alea = random.Random(13)
        halo(x, y + 0.6, 17 * e, 3.2 * e, "#D9FBF6", 200)
        for c, n in (("#6FB4C4", 60), ("#BFEBEA", 80), ("#FFFFFF", 90)):
            painter.setBrush(rgba(c, 225))
            for _ in range(nombre(n)):
                u = alea.uniform(-1, 1)
                h = alea.random() ** 1.5 * (
                    9.5 * (0.35 + abs(u)) if abs(u) > 0.42 else 4
                )
                r = alea.uniform(0.25, 1.15) * e
                painter.drawEllipse(
                    QPointF(x + (u * 10.6 + u * h * 0.26) * e, y - h * e + 0.8),
                    r,
                    r * 0.8,
                )
        for _ in range(nombre(60)):
            u = alea.uniform(-1, 1)
            h = alea.uniform(4, 17) * (0.4 + abs(u))
            ovale(x + u * 16 * e, y - h * e, 0.17, 0.2, rgba("#FFFFFF", 210))

    # 1.4 -- Pirogue -----------------------------------------------------------

    def vaka(x, y, e):
        with repere(x, y, e):
            halo(0, 0.8, 9, 1.1, "#061536", 200)
            halo(-3.8, -2.4, 6, 5, "#FFC45A", 150)
            for i in range(6):
                ligne(
                    -4.6 + alea_vaka[i],
                    1.0 + i * 0.7,
                    -3.0 + alea_vaka[i],
                    1.0 + i * 0.7,
                    rgba("#FFD98A", 200 - 24 * i),
                    0.24,
                )
            ligne(-5.4, 2.0, 4.6, 2.0, "#4A2E2A", 0.5)  # balancier
            for bx in (-2.6, 2.0):
                ligne(bx, -0.8, bx - 0.3, 1.9, "#6E4636", 0.24)
            remplir(
                trace(
                    (-7.4, -1.4),
                    (-4, -0.4, 4, -0.4, 7.4, -1.5),
                    (5.6, 0.9, 3, 0.9, 0, 0.9),
                    (-3, 0.9, -5.6, 0.9, -7.4, -1.4),
                ),
                degrade(-7, 0, 7, 0, "#C97A44", "#7A4232", "#3A2230"),
            )
            trait(
                trace((-7.2, -1.3), (-4, -0.3, 4, -0.3, 7.2, -1.4), ferme=False),
                "#FFD9A0",
                0.2,
            )
            for px, c, t in ((-0.8, "#8E5A40", "#E8486A"), (3.2, "#7A4A36", "#F2C23E")):
                remplir(
                    trace(
                        (px - 0.8, -0.4),
                        (px - 0.7, -2.6, px, -3.4),
                        (px + 0.9, -2.8, px + 0.8, -0.4),
                    ),
                    t,
                )
                ovale(px + 0.1, -4.1, 0.56, 0.66, c)
                remplir(
                    trace(
                        (px - 0.5, -4.1),
                        (px - 0.3, -5.1, px + 0.6, -5.0, px + 0.7, -4.2),
                    ),
                    "#120C18",
                )
                ligne(px + 0.4, -2.8, px + 1.6, -1.8, c, 0.36)
                ligne(px + 1.4, -3.4, px + 2.1, 0.9, "#D9A05A", 0.2)
            ligne(-3.8, -0.8, -3.8, -3.2, "#3A2230", 0.2)
            ovale(-3.8, -3.0, 0.62, 0.78, "#FFF3C0")
            halo(-3.8, -3.0, 2.2, 2.2, "#FFE08A", 220)

    alea_vaka = (0.0, 0.5, -0.3, 0.4, -0.5, 0.2)

    # 1.5 -- Arche de Talava ---------------------------------------------------

    ROCHE = ("#0A1230", "#1C2A56", "#3E5A86", "#8FC4CC")

    def calcaire(contour, zone, graine, n):
        """Calcaire corallien déchiqueté : facettes sombres, arêtes sous la lune."""
        alea = random.Random(graine)
        x1, y1, x2, y2 = zone
        remplir(contour, degrade(x1, 0, x2, 0, *ROCHE[:3]))
        with decoupe(contour):
            for _ in range(nombre(n)):
                x, y = alea.uniform(x1, x2), alea.uniform(y1, y2)
                l, h = alea.uniform(0.8, 3.2), alea.uniform(1.0, 4.2)
                f = trace(
                    (x, y),
                    (x + l * 0.7, y + h * 0.25),
                    (x + l, y + h * 0.8),
                    (x + l * 0.3, y + h),
                    (x - l * 0.3, y + h * 0.5),
                )
                remplir(f, rgba(alea.choice(ROCHE[:3]), 170))
                if alea.random() < 0.5:
                    trait(
                        trace(
                            (x, y),
                            (x + l * 0.7, y + h * 0.25),
                            (x + l, y + h * 0.8),
                            ferme=False,
                        ),
                        rgba(ROCHE[3], alea.uniform(70, 190)),
                        0.2,
                    )
            for _ in range(nombre(n * 0.4)):  # trous et lapiaz
                x, y = alea.uniform(x1, x2), alea.uniform(y1, y2)
                ovale(
                    x,
                    y,
                    alea.uniform(0.2, 0.7),
                    alea.uniform(0.2, 0.9),
                    rgba("#050A20", 190),
                )

    def arche():
        alea = random.Random(31)
        dehors = [
            (-2, 24),
            *zigzag(-2, 24, 14, 20.6, 9, 0.8, alea)[1:],
            *zigzag(14, 20.6, 34, 25, 11, 0.9, alea)[1:],
            *zigzag(34, 25, 46, 34, 9, 0.9, alea)[1:],
            *zigzag(46, 34, 52, 50, 9, 0.9, alea)[1:],
            *zigzag(52, 50, 56.6, 74, 11, 1.0, alea)[1:],
            (57, 80),
            (41.4, 80),
        ]
        dedans = [
            *zigzag(41.4, 80, 42.6, 62, 9, 0.8, alea),
            *zigzag(42.6, 62, 38, 47, 9, 0.8, alea)[1:],
            *zigzag(38, 47, 28, 38.6, 7, 0.7, alea)[1:],
            *zigzag(28, 38.6, 17.6, 41, 6, 0.7, alea)[1:],
            *zigzag(17.6, 41, 11, 52, 7, 0.8, alea)[1:],
            *zigzag(11, 52, 9.4, 80, 11, 0.8, alea)[1:],
            (-2, 80),
        ]
        contour = trace(*dehors, *dedans)
        calcaire(contour, (-3, 19, 58, 81), 12, 430)
        trait(trace(*dehors[:-2], ferme=False), rgba("#D9FFF8", 230), 0.36)
        trait(trace(*dedans[8:26], ferme=False), rgba("#8FC4CC", 120), 0.24)
        # Stalactites sous la voûte
        for i in range(17):
            x = 15.6 + i * 1.5
            y = (
                40.4
                - 3.3 * math.sin(math.pi * (x - 11) / 30)
                + 0.12 * max(0, x - 30) ** 1.5
            )
            h = alea.uniform(1.2, 4.6)
            remplir(
                trace((x - 0.6, y - 0.8), (x + 0.7, y - 0.8), (x + 0.05, y + h)),
                degrade(x - 0.6, 0, x + 0.7, 0, "#101B40", "#5E8EAE"),
            )
        # Végétation du plateau
        for x, y, r in (
            (1, 22.8, 2.8),
            (6, 21.4, 2.6),
            (11, 20.4, 2.4),
            (16.4, 20.2, 2.2),
            (22, 21.6, 2.4),
            (27.6, 22.8, 2.1),
            (33, 24.4, 1.8),
        ):
            feuillu(
                x,
                y - 0.6,
                r * 1.2,
                r * 0.8,
                "#081E30",
                "#17464A",
                "#6FB48E",
                alea,
                0.75,
            )
        for x, y, hx, h, g in (
            (26.4, 22, 28.6, 10.4, 3),
            (31.6, 23.6, 35.6, 9.0, 5),
            (21, 21, 20.4, 5.0, 8),
        ):
            palmier(
                x,
                y,
                hx,
                y - h,
                0.5,
                g,
                ("#0C2E3A", "#17464A", "#0A2236"),
                ("#101B3A", "#6F9AB0"),
                "#A6EAD0",
                None,
            )

    # 1.6 -- Vasque de corail --------------------------------------------------

    def vasque():
        alea = random.Random(47)
        remplir(
            trace(
                (-1, 77),
                (20, 74.6, 40, 77.4),
                (62, 79.6, 80, 74.6, 101, 77),
                (101, 101),
                (-1, 101),
            ),
            "#0F1C40",
        )
        eau = trace(
            (5, 84),
            (12, 78.4, 30, 79.4),
            (48, 80, 60, 81.6),
            (68, 84.6, 62, 92),
            (54, 99.6, 34, 99.2),
            (10, 98.6, 5, 84),
        )
        trait(eau, "#8FD8D0", 1.1)
        remplir(eau, radial(34, 87, 34, "#8FFFEA", "#35D0CC", "#1488A8", "#0C4A7E"))
        with decoupe(eau):
            # Coraux du fond
            for _ in range(nombre(26)):
                x, y = alea.uniform(8, 62), alea.uniform(82, 98)
                c = alea.choice(("#E86A9A", "#F2A04E", "#8E6AE0", "#F2D86A", "#4FE0B0"))
                r = alea.uniform(0.8, 2.2)
                for k in range(7):
                    a = math.radians(-160 + k * 23)
                    ligne(
                        x,
                        y,
                        x + r * math.cos(a),
                        y + r * 0.9 * math.sin(a),
                        rgba(c, 150),
                        0.4,
                    )
            # Katuali, serpent de mer annelé endémique
            for pts, w in (
                (
                    [(13, 90), (18, 86.6), (23, 89), (28, 93), (34, 91.6), (38, 88)],
                    0.95,
                ),
                (
                    [
                        (57.6, 88.6),
                        (53, 86),
                        (48.6, 87.6),
                        (45, 91),
                        (41, 94.4),
                        (36.6, 95.4),
                    ],
                    0.85,
                ),
            ):
                axe = lisser(pts, 9)
                painter.save()
                painter.translate(0.6, 1.2)
                remplir(
                    ruban(axe, (w * 0.5, w, w, w * 0.8, w * 1.1)), rgba("#07335E", 120)
                )
                painter.restore()
                remplir(ruban(axe, (w * 0.5, w, w, w * 0.8, w * 1.1)), "#E9F6EC")
                for i in range(2, len(axe) - 2, 3):
                    remplir(ruban(axe[i : i + 2], (w * 1.0, w * 1.0)), "#14203E")
                ovale(*axe[0], w * 1.05, w * 0.85, "#14203E")
                ovale(axe[0][0], axe[0][1] - 0.2, 0.2, 0.2, "#FFFFFF")
            for x, y, c in (
                (26, 83.6, "#FFD23E"),
                (28.4, 85, "#FFD23E"),
                (47, 84, "#FF7A4E"),
                (20.6, 95.4, "#5FE4FF"),
                (51.6, 93.6, "#FFD23E"),
                (31, 97, "#FF7A4E"),
            ):
                ovale(x, y, 0.9, 0.5, c)
                remplir(trace((x + 0.7, y), (x + 1.5, y - 0.5), (x + 1.5, y + 0.5)), c)
                ovale(x - 0.5, y - 0.1, 0.12, 0.12, "#10203E")
            rides = QPainterPath()
            for _ in range(nombre(70)):
                x, y = alea.uniform(6, 62), alea.uniform(79, 99)
                l = alea.uniform(1.5, 4)
                rides.moveTo(x, y)
                rides.quadTo(x + l * 0.5, y - 0.7, x + l, y)
            trait(rides, rgba("#FFFFFF", 105), 0.18)
        # Rebords de calcaire
        for x, y, rx, ry in (
            (1, 82, 5, 4),
            (4, 90, 4, 4.4),
            (3, 98, 6, 5),
            (15, 101, 7, 3.4),
            (28, 102, 6, 3),
            (44, 101.6, 7, 3.2),
            (57, 99.4, 6, 3.8),
            (66.6, 91.4, 5, 4.2),
            (67, 83.6, 4.4, 3.2),
            (56, 79.4, 5, 2.4),
            (72, 97.4, 8, 6),
            (84, 94.6, 9, 7),
            (95, 95, 8, 8),
            (78, 84.6, 6, 4),
            (90, 83.4, 7, 4.4),
            (99, 82.4, 5, 4),
        ):
            rocher(x, y, rx, ry, "#8FC4CC", "#35507E", "#0A1230", alea)

    # 1.7 -- Crabe de cocotier -------------------------------------------------

    def uga(x, y, e):
        bleu, violet, orange = "#3E4E9E", "#6A3E8E", "#F28A4A"
        with repere(x, y, e):
            halo(0, 6, 19, 4, "#04081E", 220)

            def patte(pts, w, c1, c2):
                axe = lisser(pts, 7)
                remplir(ruban(axe, w), c1)
                remplir(ruban(axe, w, -0.9, -0.15), c2)
                for i in range(3, len(axe) - 2, 4):
                    ovale(
                        axe[i][0],
                        axe[i][1],
                        w[0] * 0.42,
                        w[0] * 0.3,
                        rgba("#FFD9A0", 170),
                    )
                ovale(*axe[7], w[0] * 0.62, w[0] * 0.62, "#C9604E")
                ovale(axe[7][0] - 0.2, axe[7][1] - 0.2, w[0] * 0.3, w[0] * 0.3, orange)

            # Abdomen replié, plaques rayées
            remplir(
                trace(
                    (-8, -7),
                    (-10, -15.6, -4.4, -19.6, 0, -19.6),
                    (4.4, -19.6, 10, -15.6, 8, -7),
                ),
                degrade(-9, -14, 9, -10, violet, "#8E5AB0", "#C98AC0"),
            )
            for k in range(4):
                courbe(
                    -8.6 + k * 0.5,
                    -10.4 - 2.2 * k,
                    0,
                    -14.2 - 2.0 * k,
                    8.6 - k * 0.5,
                    -10.4 - 2.2 * k,
                    "#2A1E56",
                    0.5,
                )
                courbe(
                    -8.4 + k * 0.5,
                    -9.9 - 2.2 * k,
                    0,
                    -13.7 - 2.0 * k,
                    8.4 - k * 0.5,
                    -9.9 - 2.2 * k,
                    rgba("#FFC9B0", 170),
                    0.24,
                )
            # Pattes marcheuses
            for s in (-1, 1):
                patte(
                    [(s * 5, -7.4), (s * 12, -13.4), (s * 18.4, -7), (s * 20.6, 1.4)],
                    (1.5, 1.35, 0.9, 0.1),
                    bleu,
                    "#7F93E0",
                )
                patte(
                    [(s * 5.4, -5.4), (s * 13, -8.4), (s * 17.4, -1), (s * 17.6, 5.6)],
                    (1.7, 1.5, 1.0, 0.1),
                    violet,
                    "#A88AE0",
                )
                patte(
                    [
                        (s * 5.2, -3.6),
                        (s * 11.4, -3.6),
                        (s * 13.4, 3.2),
                        (s * 11.6, 8.4),
                    ],
                    (1.7, 1.5, 1.0, 0.1),
                    bleu,
                    "#7F93E0",
                )
            # Céphalothorax
            carapace = trace(
                (-6.8, -4),
                (-8.2, -9.6, -5.0, -14.0, 0, -14.2),
                (5.0, -14.0, 8.2, -9.6, 6.8, -4),
                (4.6, -0.8, -4.6, -0.8, -6.8, -4),
            )
            remplir(
                carapace,
                radial(1.6, -11, 11, "#C9B6F6", "#7F6AC8", "#4A3E92", "#22205A"),
            )
            with decoupe(carapace):
                for s in (-1, 1):
                    courbe(s * 1.2, -13.6, s * 3.0, -9, s * 1.6, -3, "#22205A", 0.36)
                    courbe(
                        s * 4.0,
                        -12.6,
                        s * 6.2,
                        -8.6,
                        s * 4.8,
                        -3,
                        rgba("#22205A", 150),
                        0.3,
                    )
                alea = random.Random(6)
                for _ in range(nombre(60)):
                    ovale(
                        alea.uniform(-7, 7),
                        alea.uniform(-13.6, -2),
                        0.2,
                        0.17,
                        rgba(alea.choice(("#FFD9A0", "#F28A4A", "#EAE0FF")), 200),
                    )
            # Antennes et yeux pédonculés
            for s in (-1, 1):
                courbe(s * 1.8, -5.6, s * 7, -17, s * 13.4, -18.6, orange, 0.26)
                courbe(s * 1.2, -5.6, s * 3.0, -14, s * 6.0, -17.4, "#FFC08A", 0.2)
                ligne(s * 1.2, -4.8, s * 1.9, -7.4, "#F2A070", 0.6)
                ovale(s * 2.0, -7.7, 0.56, 0.68, "#C8322E")
                ovale(s * 2.0 - 0.16, -7.9, 0.16, 0.18, "#FFFFFF")
            remplir(
                trace(
                    (-2.6, -4.6),
                    (0, -6.0, 2.6, -4.6),
                    (2.0, -1.2, 0, -0.6),
                    (-2.0, -1.2, -2.6, -4.6),
                ),
                "#E0764A",
            )
            for k in (-1, 0, 1):
                ligne(k * 0.9, -4.2, k * 0.7, -1.6, "#7A2A3A", 0.24)
            # Pinces puissantes
            for s, k in ((-1, 1.0), (1, 0.86)):
                axe = lisser([(s * 4.4, -3.0), (s * 8.0, -0.4), (s * 7.0, 3.4)], 6)
                remplir(ruban(axe, (2.0, 2.2, 2.0)), violet)
                remplir(
                    ruban(
                        axe,
                        (2.0, 2.2, 2.0),
                        -0.9 if s < 0 else 0.1,
                        -0.1 if s < 0 else 0.9,
                    ),
                    rgba("#B08AE0", 170),
                )
                with repere(s * 6.0, 4.4, k, 0, s):
                    main = trace(
                        (-2.4, -2.4),
                        (2.6, -3.6, 5.0, -0.6, 4.4, 3.4),
                        (3.6, 6.6, 0.6, 8.6, -2.0, 9.4),
                        (-1.0, 7.4, -0.4, 6.0, -0.8, 4.4),
                        (-3.0, 3.0, -3.8, 0, -2.4, -2.4),
                    )
                    remplir(
                        main,
                        radial(
                            1.4, -0.4, 9, "#FFC59A", "#E0764A", "#8E3A5A", "#3A2466"
                        ),
                    )
                    remplir(
                        trace(
                            (-2.8, 0.4),
                            (-5.6, 2.6, -5.2, 6.8, -2.6, 9.0),
                            (-3.0, 6.6, -2.4, 4.6, -1.0, 3.6),
                        ),
                        degrade(-5, 0, -1, 0, "#6A3E8E", "#E08A6A"),
                    )
                    for i in range(4):
                        ovale(-1.0 - 0.14 * i, 4.6 + i * 1.1, 0.34, 0.3, "#FFF3E0")
                    for px, py in (
                        (1.4, 0.6),
                        (2.6, 2.4),
                        (0.8, 3.0),
                        (3.2, 0.2),
                        (1.8, 5.0),
                    ):
                        ovale(px, py, 0.3, 0.24, "#FFE0B8")

    # 1.8 -- Drapeau -----------------------------------------------------------

    def drapeau():
        l, h = 21.0, 10.5
        with cadre_drapeau(l, h):
            painter.fillRect(QRectF(0, 0, l, h), QColor("#FEDD00"))
            union_jack(l / 2, h / 2)
            k = h / 60
            ovale(30 * k, 15 * k, 5.104 * k, 5.104 * k, "#012169")
            for x, y, r in (
                (30, 15, 5.104),
                (12.5, 15.29, 3),
                (47.5, 15.29, 3),
                (30, 25.29, 3),
                (30, 5.29, 3),
            ):
                remplir(etoile(x * k, y * k, r * k), "#FEDD00")

    # 1.9 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        ocean()
        with decoupe(rect(40, 0, 60, 63.4)):
            baleine(74, 63, 0.88, 14)
        gerbe(74, 63.4, 0.86)
        vaka(26, 62, 0.84)
        arche()
        vasque()
        uga(82, 87, 0.86)
        assombrir_bords("#02061A", 120)
        drapeau()
    finally:
        painter.restore()
