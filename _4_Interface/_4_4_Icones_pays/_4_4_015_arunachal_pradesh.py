################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.015 – Arunachal Pradesh                                                  #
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


def draw_arunachal_pradesh_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    Livraison à domicile au « pays des montagnes éclairées par l'aube ». Pour couver, la femelle du
    calao bicorne se mure dans un tronc creux et n'y laisse qu'une fente ; pendant des mois, le
    mâle lui passe les fruits du bout du bec. Celui-ci fait ses courses avec une hotte en rotin,
    qu'un panda roux allège en douce. Au fond, le monastère de Tawang ; en bas, un pont suspendu en
    rotin tressé ; orchidées queue-de-renard. Zone disputée : pas de drapeau. Frise inspirée des
    tissages rouges et noirs des collines.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (30.0, 23.0)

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

    def fronde(x, y, angle, l, couleur, reflet, courbure=0.12, ampleur=0.34, n=13):
        """Feuille plumeuse : fougère, flamboyant, palme."""
        with repere(x, y, 1, angle):
            axe = trace((0, 0), (l * 0.5, -l * courbure, l, l * courbure), ferme=False)
            n = n if detail else max(5, n // 2)
            pennes = QPainterPath()
            for i in range(1, n + 1):
                p = axe.pointAtPercent(i / (n + 0.6))
                w = l * ampleur * math.sin(math.pi * (0.16 + 0.76 * i / n))
                e = l * 0.32 / n
                for s in (-1, 1):
                    bx, by = p.x() + w * 0.5, p.y() + s * w
                    mx, my = p.x() + w * 0.2, p.y() + s * w * 0.55
                    pennes.moveTo(p)
                    pennes.quadTo(mx - e, my, bx, by)
                    pennes.quadTo(mx + e * 2, my, p.x() + e, p.y())
            remplir(pennes, couleur)
            trait(axe, reflet, 0.012 * l + 0.04)

    def branche(points, largeurs, sombre, moyen, clair, graine=1):
        """Branche ou tronc, éclairé d'un côté, avec quelques fibres."""
        axe = lisser(points, 9)
        remplir(ruban(axe, largeurs), sombre)
        remplir(ruban(axe, largeurs, 0.0, 1), moyen)
        remplir(ruban(axe, largeurs, 0.5, 0.95), clair)
        if not detail:
            return
        alea = random.Random(graine)
        fibres = QPainterPath()
        for _ in range(nombre(10 + 1.5 * len(axe))):
            i = alea.randint(0, len(axe) - 4)
            x, y = axe[i]
            xb, yb = axe[min(len(axe) - 1, i + alea.randint(3, 8))]
            d = alea.uniform(-0.7, 0.7) * min(largeurs[0], largeurs[-1])
            fibres.moveTo(x + d, y + d)
            fibres.lineTo(xb + d, yb + d)
        trait(fibres, rgba(sombre, 130), 0.14)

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

    def assombrir_bords(couleur, alpha, x=52, y=46):
        bords = QRadialGradient(QPointF(x, y), 78)
        bords.setColorAt(0.6, rgba(couleur, 0))
        bords.setColorAt(1.0, rgba(couleur, alpha))
        painter.fillRect(QRectF(0, 0, 100, 100), QBrush(bords))

    # 1.2 -- L'aube sur les montagnes ------------------------------------------

    def membre(points, largeurs, couleur):
        """Patte ou bras, articulation arrondie."""
        p = ruban(lisser(points, 8), largeurs)
        p.addEllipse(QPointF(*points[0]), largeurs[0], largeurs[0])
        p.addEllipse(QPointF(*points[-1]), largeurs[-1], largeurs[-1])
        p.setFillRule(Qt.FillRule.WindingFill)
        remplir(p, couleur)

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 60),
            degrade(0, 0, 0, 36, "#1E5E9E", "#5EA2C2", "#F2C69E", "#FFD27E", "#FFF2B2"),
        )
        x, y = SOLEIL
        rayons(x, y, 18, 110, "#FFF2B2", 46)
        halo(x, y, 30, 26, "#FFF6C2", 235)
        ovale(x, y, 5.6, 5.6, "#FFFFF2")
        for cx, cy, l in (
            (14.0, 9.0, 15.0),
            (46.0, 6.0, 16.0),
            (62.0, 13.0, 11.0),
            (6.0, 16.0, 8.0),
        ):
            halo(cx, cy, l, 1.1, "#FFE2B2", 220)
            halo(cx + 0.2 * l, cy + 0.7, 0.7 * l, 0.7, "#F28E7E", 170)

    def crete(points, base, haut, bas, lisere):
        """Ligne de montagnes boisées, bord éclairé par l'aube."""
        axe = lisser(points, 7)
        remplir(
            trace(*axe, (axe[-1][0], base), (axe[0][0], base)),
            degrade(0, min(y for _, y in axe), 0, base, haut, bas),
        )
        trait(trace(*axe, ferme=False), lisere, 0.34)

    def monastere():
        """Tawang : cubes blancs et toits jaunes étagés sur la crête."""
        for x, y, l, h in (
            (-9.0, 0.0, 4.4, 2.4),
            (-5.4, -0.8, 4.6, 3.0),
            (5.0, -0.2, 5.0, 2.8),
            (9.0, 0.8, 4.2, 2.2),
            (-1.6, 0.6, 7.4, 2.4),
            (-0.6, -2.0, 6.4, 5.0),
            (-7.4, 1.6, 5.0, 2.0),
            (4.4, 2.0, 5.4, 2.0),
        ):
            remplir(
                rect(x - l / 2, y - h, l, h + 1.6),
                degrade(x - l / 2, 0, x + l / 2, 0, "#FFFFFF", "#F2DEDA", "#B29EC2"),
            )
            remplir(rect(x - l / 2, y - h, l, 0.5), "#A23E3E")
            remplir(
                trace(
                    (x - l / 2 - 0.6, y - h + 0.1),
                    (x - l / 2 + 0.5, y - h - 1.0),
                    (x + l / 2 - 0.5, y - h - 1.0),
                    (x + l / 2 + 0.6, y - h + 0.1),
                ),
                degrade(0, y - h - 1, 0, y - h, "#FFE27E", "#E2A22E"),
            )
            for k in range(int(l / 1.1)):
                remplir(
                    rect(x - l / 2 + 0.5 + 1.1 * k, y - h + 1.0, 0.46, 0.66), "#5E3E5E"
                )
        remplir(trace((-2.4, -8.0), (-0.6, -9.4), (1.2, -8.0)), "#FFD24E")
        ligne(-0.6, -9.4, -0.6, -10.6, "#FFD24E", 0.36)

    def montagnes():
        crete(
            [
                (-4, 26),
                (6, 21.0),
                (15, 25.4),
                (24, 24.0),
                (33, 26.4),
                (42, 22.0),
                (52, 26.0),
                (62, 20.6),
                (74, 26.0),
                (86, 22),
                (104, 27),
            ],
            62,
            "#A88EC2",
            "#F2C2A2",
            "#FFF2C2",
        )
        brume(27, 15, "#FFE8BE", 235)
        crete(
            [
                (-4, 33.0),
                (5, 35.0),
                (13, 34.6),
                (22, 38.6),
                (32, 35.6),
                (43, 39.0),
                (54, 34.4),
                (66, 38.0),
                (78, 34),
                (104, 38),
            ],
            66,
            "#5E7EAE",
            "#C2BEB2",
            "#FFDCA8",
        )
        brume(39, 14, "#FFE8CA", 235)
        crete(
            [
                (-4, 47.0),
                (8, 49.6),
                (18, 45.0),
                (30, 49.4),
                (42, 45.6),
                (53, 50.0),
                (64, 46.0),
                (80, 49),
                (104, 46),
            ],
            76,
            "#2E7E82",
            "#8EC29E",
            "#E2DC9E",
        )
        with repere(63.2, 45.4, 0.66):
            monastere()
        bois = random.Random(41)
        for x, y, rx in (
            (56.4, 47.4, 2.2),
            (60.0, 47.6, 2.4),
            (64.0, 48.0, 2.6),
            (68.0, 47.6, 2.4),
            (71.6, 47.2, 2.2),
        ):
            feuillu(x, y, rx, 1.3, "#2E7A7A", "#4E9E86", "#A8D29E", bois, 0.8)
        brume(50, 20, "#FFF0D2", 245)
        crete(
            [
                (-4, 58.0),
                (6, 56.6),
                (16, 60.0),
                (28, 66.0),
                (38, 68.0),
                (48, 65.0),
                (57, 59.4),
                (68, 57.0),
                (104, 57),
            ],
            96,
            "#1E7262",
            "#4EA26E",
            "#A8DC8E",
        )
        alea = random.Random(5)
        for lieu in (
            [(-2, 60.6), (3, 59.6), (8, 60.4), (13, 62.4), (18, 65.0)],
            [(53, 65.4), (58, 63.0), (63, 61.6), (68, 61.0)],
        ):  # forêt
            for x, y in lieu:
                feuillu(x, y, 3.6, 2.9, "#0E5A52", "#2E8E62", "#8ED27E", alea)

    # 1.3 -- La gorge et son pont ----------------------------------------------

    def gorge():
        axe = lisser(
            [
                (37.0, 66.4),
                (44.0, 70.0),
                (40.0, 74.6),
                (28.0, 79.0),
                (30.0, 86.0),
                (40.0, 97.0),
            ],
            10,
        )
        largeurs = (1.4, 3.4, 5.6, 8.0, 12.0, 19.0)
        remplir(
            ruban(axe, [1.12 * l + 0.4 for l in largeurs]),
            degrade(0, 67, 0, 94, "#E2E2B2", "#B2BE92"),
        )
        eau = ruban(axe, largeurs)
        remplir(eau, degrade(0, 67, 0, 94, "#C2F2DE", "#4EC2B2", "#1E9EA8", "#0E7A92"))
        alea = random.Random(4)
        with decoupe(eau):
            n = len(axe)
            for _ in range(nombre(60)):
                i, u = alea.randrange(n - 7), alea.uniform(-0.94, 0.94)
                t = i / n
                bouts = []
                for j in (i, i + 3, i + 6):
                    k = min(int(j / (n - 1) * 5), 4)
                    l = largeurs[k] + (largeurs[k + 1] - largeurs[k]) * (
                        j / (n - 1) * 5 - k
                    )
                    bouts.append(
                        (axe[j][0] + u * l, axe[j][1] + 0.12 * l * math.sin(9 * u))
                    )
                courbe(
                    *bouts[0],
                    *bouts[1],
                    *bouts[2],
                    rgba("#FFFFFF", 175),
                    0.18 + 0.44 * t
                )
        for x, y, rx, ry in (
            (18.0, 81.0, 2.4, 1.5),
            (47.0, 83.0, 2.6, 1.6),
            (15.0, 87.4, 3.4, 2.2),
            (34.0, 86.6, 2.2, 1.2),
            (54.0, 88.0, 3.6, 2.2),
        ):
            rocher(x, y, rx, ry, "#D2D8C2", "#8E9E9A", "#3E5E6A", alea)

    def berges():
        """Jungle au bord de l'eau : arbres, fougères arborescentes."""
        alea = random.Random(12)
        for x, y, rx, ry in (
            (2.0, 79.0, 5.0, 3.2),
            (9.0, 82.4, 4.0, 2.4),
            (59.0, 79.6, 5.4, 3.2),
            (52.4, 77.4, 3.0, 1.8),
            (66.0, 83.0, 4.0, 3.0),
            (1.0, 88.0, 6.0, 3.4),
            (64.0, 90.0, 5.0, 3.0),
        ):
            feuillu(x, y + 0.8, rx, ry, "#0E5246", "#2E8A56", "#8ED26E", alea)
        for x, y, l in ((5.0, 91.5, 11.0), (61.0, 92.0, 11.0)):
            for a in (-168, -140, -112, -84, -56, -28, -6):
                fronde(
                    x,
                    y,
                    a,
                    l * (0.86 + 0.14 * math.sin(a)),
                    "#3E9E4E" if a % 3 else "#6EC25E",
                    "#C2F28E",
                    0.16,
                    0.22,
                )

    def pont(x1, y1, x2, y2, fleche):
        """Pont en rotin : un long tube tressé, tenu par des cerceaux."""

        def axe(t):
            return x1 + (x2 - x1) * t, y1 + (y2 - y1) * t + 4 * fleche * t * (1 - t)

        n = 26
        pts = [axe(k / n) for k in range(n + 1)]
        fond, vif = "#6E3E2E", "#F2C27E"
        for d, c, e in (
            (-3.4, vif, 0.4),
            (-2.0, "#B2764E", 0.24),
            (2.0, "#B2764E", 0.24),
        ):
            trait(trace(*[(x, y + d) for x, y in pts], ferme=False), c, e)
        arriere, avant = QPainterPath(), QPainterPath()
        for x, y in pts:
            arriere.moveTo(x, y - 3.4)
            arriere.cubicTo(x + 1.5, y - 2.6, x + 1.5, y + 1.6, x, y + 2.4)
            avant.moveTo(x, y - 3.4)
            avant.cubicTo(x - 1.5, y - 2.6, x - 1.5, y + 1.6, x, y + 2.4)
        trait(arriere, "#9E6242", 0.42)
        trait(trace(*[(x, y + 2.2) for x, y in pts], ferme=False), fond, 1.3)
        trait(trace(*[(x, y + 2.0) for x, y in pts], ferme=False), "#D29A5E", 0.7)
        trait(avant, fond, 0.8)
        trait(avant, vif, 0.44)
        for d in (-1.2, 0.6):
            trait(
                trace(*[(x - 1.0, y + d) for x, y in pts], ferme=False), "#E2AE6E", 0.3
            )

    # 1.4 -- L'arbre au nid ----------------------------------------------------

    def tronc():
        bois = degrade(70, 0, 100, 0, "#D29A72", "#A2705A", "#6E4A4A", "#4E3642")
        remplir(
            trace(
                (74.0, -2),
                (71.0, 14.0, 72.4, 28.0),
                (73.8, 44.0, 71.0, 60.0),
                (69.4, 76.0, 63.0, 96.0),
                (102, 96),
                (102, -2),
            ),
            bois,
        )
        alea = random.Random(17)
        sillons = (QPainterPath(), QPainterPath())
        for _ in range(nombre(110)):
            x, y = alea.uniform(73.5, 100), alea.uniform(-1, 94)
            l = alea.uniform(3, 10)
            d = 0 if y < 58 else (x - 88) * 0.02 * l
            lot = alea.choice(sillons)
            lot.moveTo(x, y)
            lot.cubicTo(
                x + 0.7, y + 0.3 * l, x - 0.7 + 0.5 * d, y + 0.7 * l, x + d, y + l
            )
        trait(sillons[0], rgba("#3E2632", 130), 0.34)
        trait(sillons[1], rgba("#F2C296", 90), 0.26)
        for x, y, rx, ry in (
            (74.4, 8.0, 2.2, 1.0),
            (73.6, 54.0, 2.0, 1.0),
            (71.0, 72.0, 2.6, 1.3),
        ):  # mousse
            feuillu(x + 1, y, rx, ry, "#2E7E52", "#5EAE5E", "#B2DE7E", alea, 0.7)

    def nid():
        """La fente dans le mur de boue ; dedans, la femelle et un poussin."""
        contour = [
            (
                (9.6 + 0.4 * math.sin(5 * k)) * math.cos(k * math.pi / 9),
                (11.8 + 0.5 * math.cos(3 * k)) * math.sin(k * math.pi / 9),
            )
            for k in range(18)
        ]
        for i in range(3):  # bourrelets de l'écorce
            remplir(
                trace(
                    *lisser(
                        [
                            ((1.16 - 0.06 * i) * x, (1.14 - 0.05 * i) * y)
                            for x, y in contour + contour[:1]
                        ],
                        4,
                    )
                ),
                ("#4E3240", "#B27E62", "#7E5248")[i],
            )
        remplir(
            trace(*lisser(contour + contour[:1], 4)),
            degrade(-8, -10, 8, 10, "#7E5242", "#5E3A3A", "#3E2632"),
        )
        boue = [(0.9 * x, 0.91 * y) for x, y in contour]
        mur = trace(*lisser(boue + boue[:1], 4))
        remplir(mur, degrade(-7, -9, 7, 9, "#F2D2A2", "#D2A27E", "#9E6E5E"))
        alea = random.Random(9)
        with decoupe(mur):
            for _ in range(nombre(110)):  # boulettes de boue
                x, y = alea.uniform(-9, 9), alea.uniform(-11, 11)
                ovale(x, y + 0.2, 0.9, 0.7, rgba("#7E5242", 90))
                ovale(
                    x,
                    y,
                    0.84,
                    0.62,
                    rgba(alea.choice(("#F2D2A2", "#DEB28A", "#C2906E")), 220),
                )
        fente = trace(
            (-3.4, 0),
            (-3.6, -8.0, -0.2, -8.2),
            (3.2, -8.0, 3.2, 0),
            (3.2, 8.0, -0.2, 8.2),
            (-3.6, 8.0, -3.4, 0),
        )
        remplir(fente, "#2A1626")
        with decoupe(fente):
            # Femelle : tête noire, œil blanc cerné de rose
            ovale(3.6, -1.4, 6.4, 5.6, "#3A2A3E")
            ovale(0.7, -3.6, 1.9, 1.9, "#F28E9E")
            ovale(0.6, -3.6, 1.35, 1.35, "#FFFFFF")
            ovale(0.2, -3.5, 0.72, 0.8, "#120A14")
            ovale(0.0, -3.9, 0.24, 0.26, "#FFFFFF")
            # Poussin
            ovale(1.6, 6.6, 3.0, 2.8, "#F2B6A2")
            ovale(0.7, 5.6, 0.62, 0.68, "#120A14")
            ovale(0.55, 5.4, 0.2, 0.2, "#FFFFFF")
        for a in (-150, -120, -92):  # cils
            ligne(
                0.7 + 1.8 * math.cos(math.radians(a)),
                -3.6 + 1.8 * math.sin(math.radians(a)),
                0.7 + 2.9 * math.cos(math.radians(a)),
                -3.6 + 2.9 * math.sin(math.radians(a)),
                "#120A14",
                0.36,
            )
        # Becs qui sortent de la fente
        with decoupe(fente.united(rect(-14, -12, 13.4, 24))):
            remplir(
                trace(
                    (3.0, 1.0),
                    (-4.4, 0.8, -8.2, 3.6),
                    (-4.6, 3.8, 1.4, 3.2),
                    (3.0, 1.0),
                ),
                degrade(-8, 0, 1, 0, "#F28E3E", "#FFE28E"),
            )
            remplir(
                trace(
                    (3.4, 0.2),
                    (-4.0, 0.8, -10.0, 0.4),
                    (-6.4, -3.0, 0.6, -2.2),
                    (3.4, 0.2),
                ),
                degrade(-10, 0, 1, 0, "#F2663E", "#FFC23E", "#FFE28E"),
            )
            remplir(
                trace((1.8, 6.6), (-3.0, 5.2, -5.2, 5.6), (-3.0, 6.6, 1.8, 6.6)),
                "#FFC25E",
            )
            remplir(
                trace((1.8, 7.2), (-2.6, 7.2, -4.4, 8.2), (-1.8, 8.6, 1.8, 7.2)),
                "#F29A3E",
            )

    def grosse_branche():
        branche(
            [
                (80.0, 66.0),
                (62.0, 63.4),
                (44.0, 63.0),
                (28.0, 62.4),
                (12.0, 64.6),
                (-3.0, 62.0),
            ],
            (3.6, 2.7, 2.3, 1.9, 1.5, 1.1),
            "#4E3240",
            "#8E5E4E",
            "#D29A72",
            6,
        )
        alea = random.Random(23)
        for x, y, rx in ((68.0, 62.0, 3.0), (30.0, 61.0, 2.4), (7.0, 62.6, 2.4)):
            feuillu(x, y, rx, 0.9, "#2E7E52", "#5EAE5E", "#B2DE7E", alea, 0.7)

    def orchidee(x, y, l, angle):
        """Queue-de-renard : grappe pendante de petites fleurs roses."""
        with repere(x, y, 1, angle):
            for a, k in ((196, 7.0), (-16, 7.4), (222, 5.0), (-44, 5.4)):
                plume(0, 0, a, k, 0.7, "#3E9E5E", "#8ED27E")
            alea = random.Random(int(10 * x))
            n = int(2.2 * l)
            for i in range(n):
                t = i / (n - 1)
                r = 2.0 * math.sin(math.pi * (0.16 + 0.74 * t)) ** 0.7
                for s in (-0.9, -0.3, 0.3, 0.9):
                    px, py = s * r + alea.uniform(
                        -0.2, 0.2
                    ), 0.6 + t * l + alea.uniform(-0.2, 0.2)
                    ovale(
                        px,
                        py,
                        0.62,
                        0.52,
                        alea.choice(("#FFFFFF", "#FFC2DE", "#F28EC2")),
                    )
                    ovale(px, py + 0.14, 0.26, 0.24, "#C22E8E")

    # 1.5 -- Le calao ----------------------------------------------------------

    def fruit(x, y, r, c, ombre):
        ovale(
            x,
            y,
            r,
            0.96 * r,
            radial(x - 0.4 * r, y - 0.5 * r, 1.7 * r, mix(c, "#FFFFFF", 0.4), c, ombre),
        )
        ligne(x, y - 0.9 * r, x + 0.2, y - 1.4 * r, "#5E7E2E", 0.3)

    def hotte():
        """Hotte en rotin pleine de fruits, portée dans le dos. Origine au fond."""
        for x, y, r, c, o in (
            (-4.6, -17.2, 2.1, "#F2A22E", "#C2662E"),
            (-1.0, -18.4, 2.3, "#E2344E", "#8E1E42"),
            (3.0, -17.6, 2.1, "#8E4EA2", "#4E2A72"),
            (5.4, -16.0, 1.7, "#E2344E", "#8E1E42"),
            (-6.2, -15.6, 1.7, "#8EC23E", "#4E8E3E"),
        ):
            fruit(x, y, r, c, o)
        for d in (0, 1.3, 2.6):  # bananes
            remplir(
                trace(
                    (0.4 + d, -15.0),
                    (-1.4 + d, -18.0, 0.0 + d, -21.4),
                    (0.9 + d, -21.2),
                    (0.8 + d, -18.0, 2.4 + d, -15.0),
                ),
                degrade(d - 1, 0, d + 2, 0, "#FFE86E", "#E2B22E"),
            )
        panier = trace((-7.4, -14.8), (7.4, -14.8), (3.4, 0.4), (0, 1.0, -3.4, 0.4))
        remplir(panier, degrade(-7, 0, 7, 0, "#E2B06E", "#C2864E", "#7E4E3E"))
        with decoupe(panier):
            tresse = (QPainterPath(), QPainterPath())
            for k in range(-9, 10):
                for lot, s in zip(tresse, (1, -1)):
                    lot.moveTo(1.6 * k, -16)
                    lot.lineTo(1.6 * k + 7 * s, 2)
            trait(tresse[0], rgba("#6E3E2E", 170), 0.4)
            trait(tresse[1], rgba("#FFE2A2", 170), 0.34)
        ligne(-7.4, -14.6, 7.4, -14.6, "#7E4E3E", 1.7)
        ligne(-7.4, -14.8, 7.4, -14.8, "#FFDC9E", 0.9)

    def calao():
        """Calao bicorne mâle, perché, de profil vers la droite. Pattes en (0, 0)."""
        noir, blanc = "#262436", "#FFFAEA"
        # Queue, derrière la branche
        queue = trace(
            (-8.0, -8.0),
            (-3.0, -5.0),
            (-4.6, 10.0, -7.4, 21.0),
            (-11.0, 23.0, -13.6, 20.4),
            (-11.0, 6.0, -8.0, -8.0),
        )
        remplir(queue, degrade(-13, 0, -4, 0, "#E2D8E2", blanc))
        with decoupe(queue):
            remplir(trace((-16, 9.0), (-2, 11.4), (-3, 17.4), (-16, 15.0)), noir)
            for d in (-2.0, 0.6, 3.0):
                ligne(-7 + d, -6, -11 + 1.2 * d, 22, rgba("#8E82A2", 150), 0.24)

    def calao_devant():
        noir, blanc = "#262436", "#FFFAEA"
        # Corps
        corps = trace(
            (-8.6, -8.0),
            (-12.0, -20.0, -4.4, -28.6),
            (4.4, -30.0),
            (10.6, -24.0, 10.0, -14.0),
            (9.0, -5.0, 3.6, -2.0),
            (-3.0, -0.4, -8.6, -8.0),
        )
        remplir(corps, degrade(-10, 0, 10, 0, "#16141F", "#3E3E5A", noir))
        with decoupe(corps):
            halo(5.0, -2.0, 9, 7.6, blanc, 255)
            ovale(5.4, -2.4, 6.4, 5.0, blanc)
        # Cou jaune
        cou = trace(
            (-5.4, -26.6),
            (-4.0, -33.0, 0.6, -39.0),
            (9.0, -37.0),
            (8.0, -31.0, 10.4, -23.4),
            (6.0, -19.6, 1.0, -21.4),
            (-3.0, -22.4, -5.4, -26.6),
        )
        remplir(cou, degrade(-5, -38, 10, -22, blanc, "#FFF0B2", "#FFD866", "#F2B23E"))
        pelage(
            [(-3.6, -26.6), (0.0, -23.0), (5.4, -21.6), (9.0, -24.0)],
            1.0,
            2.2,
            0.0,
            0.9,
            ("#FFF6D2", "#F2C24E", "#FFE28E"),
            0.3,
            8,
            60,
        )
        # Sangle de la hotte
        for e, c in ((1.6, "#8E1E32"), (1.0, "#E2344E")):
            trait(trace((-7.0, -25.6), (3.4, -28.0, 10.3, -18.0), ferme=False), c, e)
            trait(trace((10.3, -18.0), (6.0, -12.0, -3.0, -11.0), ferme=False), c, e)
        for k in range(7):
            ovale(-4.4 + 2.2 * k, -25.6 + 0.24 * k * k * 0.72, 0.36, 0.36, "#FFE28E")
        # Aile
        aile = trace(
            (-4.4, -26.0),
            (4.6, -25.0, 4.4, -16.0),
            (3.4, -7.0, -3.0, -1.0),
            (-7.0, 2.6, -10.6, 5.4),
            (-12.6, -4.0, -11.2, -14.0),
            (-9.6, -22.0, -4.4, -26.0),
        )
        remplir(aile, degrade(-11, 0, 4, 0, "#14121E", "#4A4A6E", noir))
        with decoupe(aile):
            remplir(
                trace((-14, -9.6), (6, -12.6), (6, -9.4), (-14, -5.8)),
                degrade(-12, 0, 5, 0, "#E2D8E2", blanc, "#FFF0C2"),
            )
            remplir(trace((-14, 2.0), (0, -1.6), (0, 6), (-14, 7)), blanc)
            for k in range(6):
                courbe(
                    -11.0 + 2.4 * k,
                    -8.0,
                    -12.0 + 2.0 * k,
                    -2.0,
                    -12.6 + 1.6 * k,
                    5.0,
                    rgba("#8E8EB2", 130),
                    0.24,
                )
            for y in (-22.0, -18.6, -15.2):
                for k in range(5):
                    courbe(
                        -9.6 + 3.0 * k,
                        y,
                        -8.2 + 3.0 * k,
                        y + 2.0,
                        -6.6 + 3.0 * k,
                        y,
                        rgba("#8E8EB2", 120),
                        0.26,
                    )
        # Pattes
        for x in (-1.0, 3.4):
            for d in (-1.2, 0, 1.2):
                membre(
                    [(x + d, -1.6), (x + 1.3 * d, 0.0), (x + 1.4 * d, 1.6)],
                    (0.62, 0.62, 0.36),
                    "#8E8292",
                )

    def tete_calao():
        noir, jaune = "#262436", "#FFD23E"
        # Masque noir
        remplir(
            trace(
                (1.0, -38.6),
                (1.4, -43.6, 7.0, -44.0),
                (11.0, -43.6, 12.0, -40.0),
                (12.6, -35.6, 9.0, -34.4),
                (3.4, -33.6, 1.0, -38.6),
            ),
            degrade(1, 0, 12, 0, "#3E3E5A", noir),
        )
        # Mandibules
        remplir(
            trace((9.6, -36.6), (18.0, -35.6, 26.0, -28.6), (17.4, -30.6, 9.4, -33.6)),
            degrade(9, 0, 26, 0, "#FFF0B2", "#F2C23E", "#F28E3E"),
        )
        remplir(
            trace((9.4, -42.0), (22.0, -42.4, 28.4, -31.0), (21.0, -36.4, 9.4, -36.4)),
            degrade(9, 0, 28, 0, "#FFF6C2", jaune, "#F2A22E", "#E2523E"),
        )
        courbe(10.0, -36.4, 20.0, -36.0, 26.4, -30.4, "#7E3E1E", 0.4)
        remplir(trace((9.0, -41.6), (11.2, -41.6), (11.0, -34.6), (9.0, -34.6)), noir)
        # Casque
        casque = trace(
            (0.4, -41.0),
            (-0.6, -46.6, 3.6, -47.4),
            (12.0, -48.6, 18.6, -45.6),
            (20.6, -44.4, 19.4, -41.6),
            (14.0, -42.8, 9.0, -41.4),
            (4.0, -40.6, 0.4, -41.0),
        )
        remplir(casque, degrade(0, -48, 0, -41, "#FFF2A2", jaune, "#F2A22E"))
        remplir(
            trace(
                (18.0, -45.8),
                (20.6, -44.4, 19.4, -41.6),
                (17.6, -42.2),
                (18.8, -44.0, 18.0, -45.8),
            ),
            noir,
        )
        remplir(
            trace((0.4, -41.0), (-0.6, -46.6, 3.6, -47.4), (1.4, -45.0, 2.2, -40.8)),
            noir,
        )
        courbe(4.6, -46.0, 11.0, -47.2, 17.0, -45.0, rgba("#FFFFFF", 220), 0.6)
        # Œil rouge, attendri
        ovale(6.6, -39.4, 2.1, 2.1, "#F2C2A2")
        ovale(6.6, -39.4, 1.65, 1.65, "#E2324E")
        ovale(7.0, -39.4, 0.95, 1.05, "#120A14")
        ovale(7.3, -39.9, 0.36, 0.38, "#FFFFFF")
        courbe(4.4, -41.6, 6.6, -42.8, 8.6, -41.2, "#F2EAF6", 0.5)

    # 1.6 -- Le panda roux -----------------------------------------------------

    def panda_roux():
        """Debout sur la branche, une patte dans la hotte. Pieds à 0."""
        roux, clair, noir = "#C2502A", "#F28E4E", "#3A1E28"
        # Queue annelée, pendante
        axe = lisser(
            [(-3.4, -4.0), (-8.6, -1.6), (-10.4, 5.6), (-8.4, 13.6), (-9.6, 19.0)], 9
        )
        remplir(
            ruban(axe, (1.8, 2.9, 3.2, 2.9, 1.0)), degrade(-13, 0, -5, 0, clair, roux)
        )
        n = len(axe)
        for k in range(1, 6):
            i = int(n * k / 6.4)
            remplir(
                ruban(axe[i : i + 3], (2.9, 3.1) if k < 4 else (2.8, 2.2)), "#7E2E22"
            )
        # Pattes arrière et corps
        for x in (-3.4, 2.8):
            membre(
                [(x, -6.0), (x + 0.6 * (1 if x > 0 else -1), -2.8), (x, -0.8)],
                (2.6, 2.1, 1.7),
                noir,
            )
            ovale(x + 0.7, -0.4, 2.2, 1.2, noir)
        corps = trace(
            (-4.4, -18.0),
            (-8.0, -10.0, -5.8, -3.4),
            (0, -0.6, 5.6, -3.4),
            (7.6, -10.0, 4.4, -18.0),
        )
        remplir(corps, degrade(-7, 0, 7, 0, clair, roux, "#8E3222"))
        with decoupe(corps):
            remplir(
                trace(
                    (-3.0, -19),
                    (-3.8, -10.0, -2.0, -2.0),
                    (4.0, -2.0),
                    (6.0, -10.0, 4.0, -19),
                ),
                noir,
            )
        # Patte gauche portant un fruit à la bouche
        membre([(-3.8, -15.4), (-6.4, -11.8), (-3.0, -11.2)], (1.9, 1.7, 1.4), noir)
        # Patte droite, tendue vers la hotte
        membre([(3.8, -15.6), (8.4, -16.6), (13.4, -21.8)], (1.9, 1.7, 1.4), noir)
        # Tête
        with repere(-0.2, -22.4, 1, -6):
            for s in (-1, 1):
                remplir(
                    trace(
                        (3.0 * s, -4.4),
                        (5.0 * s, -9.6, 7.6 * s, -8.8),
                        (9.0 * s, -6.0, 7.0 * s, -1.8),
                    ),
                    "#FFF6EA",
                )
                remplir(
                    trace(
                        (4.0 * s, -4.6),
                        (5.6 * s, -8.0, 7.0 * s, -7.4),
                        (7.8 * s, -5.4, 6.4 * s, -2.6),
                    ),
                    "#7E2E22",
                )
            crane = trace(
                (0, -6.0),
                (5.0, -6.2, 7.2, -1.6),
                (9.4, 2.4, 5.4, 4.8),
                (0, 7.0, -5.4, 4.8),
                (-9.4, 2.4, -7.2, -1.6),
                (-5.0, -6.2, 0, -6.0),
            )
            remplir(crane, degrade(0, -6, 0, 6, clair, roux))
            with decoupe(crane):
                for s in (-1, 1):
                    ovale(6.4 * s, 1.8, 2.7, 3.0, "#FFF6EA")
                    ovale(2.9 * s, -3.2, 1.2, 0.86, "#FFF6EA")
                    remplir(
                        trace(
                            (2.4 * s, 0.4),
                            (3.8 * s, 0.4),
                            (4.4 * s, 7.0),
                            (2.6 * s, 7.0),
                        ),
                        "#A23E22",
                    )
                ovale(0, 3.2, 2.9, 2.5, "#FFFAF2")
            for s in (-1, 1):
                ovale(3.0 * s, -0.8, 1.35, 1.45, "#FFFFFF")
                ovale(3.0 * s + 0.5, -0.8, 0.92, 1.05, "#1E0E18")
                ovale(3.0 * s + 0.7, -1.2, 0.34, 0.36, "#FFFFFF")
            remplir(
                trace(
                    (-1.2, 1.5),
                    (0, 1.0, 1.2, 1.5),
                    (0.6, 2.7, 0, 2.7),
                    (-0.6, 2.7, -1.2, 1.5),
                ),
                "#1E0E18",
            )
            courbe(-1.8, 3.6, 0, 4.9, 1.8, 3.6, "#1E0E18", 0.36)
        fruit(-2.4, -13.2, 1.7, "#E2344E", "#8E1E42")
        ovale(-3.0, -11.6, 1.5, 1.2, noir)

    # 1.7 -- Frise -------------------------------------------------------------

    def frise():
        """Tissage rouge et noir : chevrons et triangles à gradins."""
        painter.fillRect(QRectF(-1, 92.9, 102, 8), QColor("#B21E32"))
        remplir(rect(-1, 92.9, 102, 1.5), "#1E1A2A")
        remplir(rect(-1, 98.6, 102, 2), "#1E1A2A")
        for k in range(-1, 26):
            x = 4.0 * k
            trait(
                trace((x, 94.2), (x + 2.0, 93.4), (x + 4.0, 94.2), ferme=False),
                "#FFD24E",
                0.3,
            )
            ovale(x + 2.0, 99.3, 0.42, 0.34, "#FFF6E2")
            for j in range(3):  # gradins
                l = 3.4 - 1.15 * j
                c = ("#FFF6E2", "#1E1A2A", "#2E9E7E")[j]
                if k % 2:
                    remplir(rect(x + 2 - l / 2, 98.6 - 1.25 * (j + 1), l, 1.27), c)
                else:
                    remplir(rect(x + 2 - l / 2, 94.4 + 1.25 * j, l, 1.27), c)
        ligne(-1, 92.9, 101, 92.9, "#FFD24E", 0.6)

    # 1.8 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        montagnes()
        gorge()
        berges()
        pont(-3, 73.0, 74, 72.0, 3.4)
        with repere(43.6, 61.0):
            calao()
        orchidee(20.4, 64.6, 12.0, 4)
        orchidee(56.6, 65.4, 13.0, -4)
        grosse_branche()
        tronc()
        with repere(83.0, 32.0):
            nid()
        with repere(17.0, 61.6, 0.98):
            panda_roux()
        with repere(43.6, 61.0):
            calao_devant()
            tete_calao()
        with repere(33.0, 49.0, 0.78, -9):
            hotte()
        fruit(72.0, 30.6, 1.9, "#E2344E", "#8E1E42")
        assombrir_bords("#2E1E4E", 56)
        frise()
    finally:
        painter.restore()
