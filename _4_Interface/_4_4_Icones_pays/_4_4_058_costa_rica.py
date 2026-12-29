################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.058 – Costa Rica                                                         #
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


def draw_costa_rica_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    Grecia, toucan recueilli au Costa Rica avec la moitié de son bec, a reçu en 2016 une prothèse
    imprimée en 3D : de quoi manger seul et chanter de nouveau. Ici, un toucan comblé essaie toute
    la collection devant un miroir que lui tient un paresseux, pendant qu'une rainette aux yeux
    rouges surveille l'impression du prochain. Au fond, le volcan Arenal et la cascade turquoise
    du Río Celeste ; devant, une sphère de pierre précolombienne et la guaria morada, l'orchidée
    nationale. Frise des charrettes à bœufs peintes de Sarchí.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (84.0, 4.0)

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

    def frondaison(boules, tons, alea, finesse=1.0):
        """Couronne d'arbre : masses bosselées, puis feuilles tournées vers le jour."""
        masses = []
        for x, y, r in boules:
            lobes = [(x, y, r * 0.8)]
            for i in range(5):
                a = i * 1.257 + alea.uniform(-0.4, 0.4)
                lobes.append(
                    (
                        x + r * 0.56 * math.cos(a),
                        y + r * 0.46 * math.sin(a),
                        r * alea.uniform(0.44, 0.62),
                    )
                )
            for lx, ly, lr in lobes:
                ovale(lx, ly, lr, lr * 0.9, tons[0])
            masses.append((x, y, r, lobes))
        for x, y, r, lobes in masses:
            ux, _ = vers_soleil(x, y)
            lots = [QPainterPath() for _ in tons]
            for _ in range(nombre(r * r * 13 / finesse)):
                lx, ly, lr = alea.choice(lobes)
                a, d = alea.uniform(0, 2 * math.pi), math.sqrt(alea.random()) * 1.12
                px, py = lx + d * lr * math.cos(a), ly + d * lr * math.sin(a) * 0.9
                dx, dy = (px - x) / r, (py - y) / r
                v = (
                    0.47
                    + 0.44 * (dx * ux * 0.8 - dy * 0.75)
                    + alea.uniform(-0.15, 0.15)
                )
                lot = lots[max(0, min(len(tons) - 1, int(v * len(tons))))]
                b, l = (
                    math.atan2(dy, dx) + alea.uniform(-0.9, 0.9),
                    alea.uniform(0.25, 0.55) * finesse,
                )
                lot.moveTo(px, py)
                lot.lineTo(px + l * math.cos(b), py + l * math.sin(b) * 0.8 + 0.12)
            for lot, ton in zip(lots, tons):
                trait(lot, ton, 0.36 * finesse)

    def feuille(x, y, angle, l, large, couleur, nervure):
        """Grande feuille à nervures pennées."""
        with repere(x, y, 1, angle):
            remplir(
                trace(
                    (0, 0),
                    (l * 0.2, -large, l * 0.7, -large * 0.85, l, 0),
                    (l * 0.7, large * 0.75, l * 0.2, large * 0.9, 0, 0),
                ),
                couleur,
            )
            remplir(
                trace(
                    (0, 0),
                    (l * 0.2, -large, l * 0.7, -large * 0.85, l, 0),
                    (l * 0.5, -large * 0.1, 0, 0),
                ),
                rgba("#FFFFFF", 30),
            )
            courbe(
                0,
                0,
                l * 0.5,
                -large * 0.08,
                l * 0.95,
                0,
                rgba(nervure, 200),
                0.045 * l**0.5 + 0.08,
            )
            if detail:
                nervures = QPainterPath()
                for i in range(1, 8):
                    k = i / 8.4
                    w = large * 0.8 * math.sin(math.pi * (0.16 + 0.8 * k))
                    for s in (-1, 1):
                        nervures.moveTo(l * k, 0)
                        nervures.quadTo(
                            l * (k + 0.05), s * w * 0.5, l * (k + 0.13), s * w * 0.92
                        )
                trait(nervures, rgba(nervure, 105), 0.03 * l**0.5 + 0.04)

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

    # 1.2 -- La forêt et le volcan ---------------------------------------------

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
            QRectF(0, 0, 100, 60), degrade(0, 0, 0, 52, "#4EC2E2", "#A2E6E6", "#F2FCDA")
        )
        halo(60, 26, 44, 30, "#FFFFEE", 170)
        alea = random.Random(5)
        for x, y, r in (
            (49.6, 20.4, 1.7),
            (51.6, 18.0, 2.3),
            (54.6, 15.6, 2.8),
            (58.6, 13.6, 3.2),
        ):  # panache
            for k in range(4):
                ovale(
                    x + alea.uniform(-0.5, 0.5) * r,
                    y + alea.uniform(-0.4, 0.4) * r,
                    r * alea.uniform(0.6, 0.9),
                    r * alea.uniform(0.5, 0.8),
                    mix("#FFFFFF", "#C2D2E6", 0.2 * k),
                )
        # Arenal : cône presque parfait, coulées sombres
        cone = trace(
            (14, 62),
            (36, 42, 45.6, 22.6),
            (47.0, 21.6),
            (49.6, 22.0),
            (51.0, 23.0),
            (59, 42, 82, 62),
        )
        remplir(cone, degrade(20, 0, 78, 0, "#5E7E8E", "#7E8EA2", "#C2BECA"))
        with decoupe(cone):
            for k in range(nombre(26)):
                a = alea.uniform(-0.9, 0.9)
                x0, x1 = 48.2 + 1.6 * a, 48.2 + 30 * a
                courbe(
                    x0,
                    23 + alea.uniform(0, 5),
                    48.2 + 10 * a,
                    40,
                    x1,
                    alea.uniform(48, 60),
                    rgba("#4E5E7E" if k % 2 else "#EADEDE", 110),
                    alea.uniform(0.3, 0.8),
                )
            remplir(
                trace(
                    (10, 64),
                    (24, 48.0),
                    (32, 47.0, 38, 44.0),
                    (43, 48.0, 48, 45.6),
                    (54, 48.4, 60, 45.0),
                    (68, 47.6, 78, 52),
                    (84, 64),
                ),
                degrade(0, 44, 0, 62, "#6EAE72", "#3E8E5A"),
            )
        brume(50, 8, "#E6F6DA", 170)

    def foret():
        alea = random.Random(9)
        tons = ("#1E6E52", "#2E8E52", "#5EB24E", "#C2E25E")
        frondaison(
            [
                (k * 9.0 - 2, 55.0 + 1.6 * (k % 2), 5.2)
                for k in range(13)
                if k not in (6, 7)
            ],
            ("#2E7E66", "#4E9E66", "#8EC66E", "#D2EA8E"),
            alea,
            0.9,
        )
        remplir(
            rect(-1, 58, 102, 36),
            degrade(0, 58, 0, 93, "#2E8E56", "#1E6E4E", "#124A42"),
        )
        # Étages de feuillage, du clair au profond
        frondaison(
            [
                (1, 63.0, 5.0),
                (10, 65.0, 5.4),
                (19, 62.6, 5.0),
                (40, 63.6, 5.0),
                (96, 60.0, 5.0),
            ],
            ("#1E6E56", "#2E8E56", "#5EB25A", "#A2DE72"),
            alea,
            1.0,
        )
        for x, y, a, l in (
            (5, 75, -112, 11),
            (12, 76, -84, 12),
            (20, 76, -58, 11),
            (2, 76, -64, 10),
            (38, 76, -118, 9),
            (43, 77, -92, 10),
        ):
            feuille(x, y, a, l, 3.0, "#3EA25A" if l % 2 else "#2E8E56", "#A2DE72")
        # Cascade et lagon du Río Celeste
        remplir(
            trace((47.0, 47.0), (58.0, 43.6, 70.0, 47.0), (72.0, 68), (45.0, 68)),
            degrade(46, 0, 71, 0, "#3E5E5E", "#6E7E72", "#3E5E5E"),
        )
        for k in range(5):
            for x, d in ((52.0 - 0.7 * k, -1), (65.0 + 0.7 * k, 1)):
                rocher(
                    x + 0.9 * d * (k % 2),
                    47.4 + 4.6 * k,
                    3.6,
                    3.2,
                    "#A2AE9A",
                    "#6E7E76",
                    "#3E4E56",
                    alea,
                )
        chute = trace(
            (54.6, 46.0), (58.4, 44.6, 62.2, 46.0), (63.2, 68.0), (53.6, 68.0)
        )
        remplir(chute, degrade(0, 45, 0, 68, "#FFFFFF", "#9EF2F6", "#3ED2EE"))
        with decoupe(chute):
            for k in range(14):
                x = 53.6 + 0.76 * k
                ligne(
                    x,
                    45,
                    x + 0.08 * (k - 7),
                    68,
                    "#FFFFFF" if k % 2 else "#7EE2F2",
                    0.34,
                )
        remplir(
            trace(
                (40.0, 72.0),
                (44.0, 66.6, 58.0, 67.0),
                (74.0, 66.0, 84.0, 72.0),
                (76.0, 78.0, 58.0, 78.0),
                (42.0, 78.0, 40.0, 72.0),
            ),
            degrade(0, 66, 0, 78, "#8EF2F6", "#1EC2E6", "#1282BE"),
        )
        vagues(70, 77, ("#FFFFFF", "#B2F6FA"), alea, 26, 46, 72)
        halo(58.4, 68.0, 7.0, 2.0, "#FFFFFF", 240)
        for x, y, q in (
            (42.6, 70.0, 2.6),
            (47.0, 67.6, 2.2),
            (70.0, 67.4, 2.4),
            (45.0, 73.4, 2.2),
        ):
            rocher(x, y, q, 0.8 * q, "#C2CEB2", "#7E8E82", "#4E5E62", alea)
        frondaison(
            [
                (46.4, 47.6, 3.8),
                (44.6, 55.0, 4.4),
                (43.0, 62.6, 4.0),
                (70.6, 48.0, 3.8),
                (72.4, 57.0, 4.2),
            ],
            tons,
            alea,
            0.9,
        )
        for k in range(8):
            fronde(
                4 + 13 * k,
                92,
                -90 + alea.uniform(-28, 28),
                alea.uniform(12, 18),
                "#2E9E56",
                "#8ED26A",
                0.16,
                0.3,
                12,
            )

    def morpho(x, y, e, angle):
        """Papillon bleu métallique."""
        with repere(x, y, e, angle):
            for s in (-1, 1):
                for q, c in ((1.0, "#1E2A56"), (0.8, "#2E8EFF")):
                    remplir(
                        trace(
                            (0, 0),
                            (1.6 * s * q, -4.4 * q, 5.0 * s * q, -3.6 * q),
                            (5.4 * s * q, -0.6 * q, 1.0 * s * q, 0.4 * q),
                            (4.0 * s * q, 1.2 * q, 2.8 * s * q, 3.4 * q),
                            (0.8 * s * q, 3.2 * q, 0, 0.6 * q),
                        ),
                        c,
                    )
                ovale(2.6 * s, -1.9, 1.0, 0.8, "#9EE2FF")
            ligne(0, -1.4, 0, 1.6, "#1E2A56", 0.6)

    # 1.3 -- Les becs ----------------------------------------------------------

    def etoile_peinte(x, y, r, c1, c2, c3):
        """Rosace des charrettes de Sarchí."""
        for k in range(8):
            plume(x, y, 45 * k, r, 0.2 * r, c1)
            plume(x, y, 45 * k + 22.5, 0.7 * r, 0.14 * r, c2)
        ovale(x, y, 0.24 * r, 0.24 * r, c3)

    def bec(motif, fermeture=True):
        """Bec factice pointé vers la droite, long de 22 ; origine au milieu de l'attache."""
        haut = trace(
            (0, -5.2),
            (9.0, -8.8, 17.4, -5.0),
            (23.6, -2.2, 22.0, 4.0),
            (20.0, 1.4, 14.0, 1.2),
            (6.0, 1.6, 0, 0.8),
        )
        bas = trace(
            (0, 0.8), (6.0, 1.6, 14.0, 1.2), (18.0, 1.4, 19.2, 2.4), (12.0, 6.0, 0, 5.4)
        )
        if motif == "arcenciel":
            fonds = (
                degrade(0, 0, 22, 0, "#8EDE3E", "#FFE23E", "#FF9E2E", "#E2304A"),
                degrade(0, 0, 20, 0, "#2EB2C2", "#6ECE8E", "#FF8E4E", "#C2203E"),
            )
        elif motif == "pois":
            fonds = ("#1EBEC2", "#1296A6")
        elif motif == "rayures":
            fonds = ("#FFD23E", "#FFB22E")
        elif motif == "nuit":
            fonds = ("#5E4EC2", "#4632A2")
        else:
            fonds = (degrade(0, -6, 0, 2, "#FF8E3E", "#F2622E"), "#D2402E")
        for p, c in zip((bas, haut), fonds[::-1]):
            remplir(p, c)
            with decoupe(p):
                if motif == "pois":
                    for k in range(24):
                        ovale(
                            1.6 + 2.6 * (k % 8) + 1.3 * (k // 8 % 2),
                            -5.4 + 3.4 * (k // 8),
                            0.8,
                            0.8,
                            "#FFFFFF",
                        )
                elif motif == "rayures":
                    for k in range(6):
                        ligne(1.8 + 3.9 * k, -9, 3.6 + 3.9 * k, 8, "#E2307E", 1.6)
                elif motif == "nuit":
                    for x, y, q in (
                        (3.4, -2.6, 2.0),
                        (9.0, -4.0, 1.6),
                        (13.6, -1.6, 2.0),
                        (18.6, -2.0, 1.4),
                        (7.0, 3.2, 1.4),
                        (12.6, 3.4, 1.1),
                    ):
                        remplir(etoile(x, y, q, 0.45, 5, -90), "#FFE24E")
                elif motif == "sarchi":
                    etoile_peinte(5.6, -2.4, 3.6, "#FFFFFF", "#1E9EC2", "#FFD23E")
                    etoile_peinte(12.8, -2.4, 3.0, "#FFE24E", "#2E8E5E", "#FFFFFF")
                    etoile_peinte(18.4, -1.0, 2.2, "#FFFFFF", "#1E9EC2", "#FFD23E")
                    for k in range(7):
                        ovale(
                            1.8 + 2.4 * k,
                            3.4 - 0.12 * k,
                            0.72,
                            0.72,
                            "#FFE24E" if k % 2 else "#FFFFFF",
                        )
        courbe(1.0, -4.4, 9.0, -7.4, 16.0, -4.4, rgba("#FFFFFF", 150), 0.5)
        trait(
            trace((0, 0.8), (6.0, 1.6, 14.0, 1.2), (18.0, 1.3, 20.6, 2.0), ferme=False),
            rgba("#3A1E3E", 210),
            0.4,
        )
        if fermeture:  # bague de fixation et ses deux vis
            remplir(
                trace((-0.8, -5.4), (1.0, -5.9), (1.0, 5.7), (-0.8, 5.5)), "#F2F6FA"
            )
            for y in (-3.8, 3.8):
                ovale(0.1, y, 0.56, 0.56, "#7E8EA2")

    def collection():
        """Fil à linge où pendent les becs déjà essayés."""
        fil = lisser([(-2.0, 22.0), (14.0, 26.4), (32.0, 26.0), (58.0, 19.0)], 10)
        trait(trace(*fil, ferme=False), "#FFF6DA", 0.44)
        for x, y, motif, a in (
            (4.6, 25.0, "pois", 84),
            (14.0, 27.4, "arcenciel", 92),
            (23.4, 28.0, "nuit", 97),
        ):
            with repere(x, y, 0.62, a):
                bec(motif)
            remplir(rect(x - 0.5, y - 2.6, 1.0, 3.2), "#E2A25E")

    # 1.4 -- Le toucan, son miroir et son équipe -------------------------------

    def tete_toucan(motif):
        """Profil droit, œil ravi ; origine au centre du crâne."""
        noir, jaune = "#22243E", "#FFE23E"
        remplir(
            trace(
                (-7.4, 9.0),
                (-9.0, -7.8, 1.4, -8.0),
                (8.4, -7.6, 8.0, 0),
                (8.0, 9.0, 4.0, 11.0),
            ),
            degrade(-8, -8, 6, 6, "#4A4E7A", noir),
        )
        remplir(
            trace(
                (7.8, 0.6),
                (7.6, -2.0, 4.6, -2.4),
                (1.0, -1.6, 0.6, 4.0),
                (0.8, 9.0, 3.0, 13.0),
                (9.4, 10.0, 7.8, 0.6),
            ),
            jaune,
        )
        ovale(2.6, -1.6, 3.6, 3.3, "#8EDE4E")
        ovale(2.6, -1.6, 2.6, 2.5, "#FFFFFF")
        ovale(3.2, -1.7, 1.75, 1.95, "#22243E")
        ovale(3.8, -2.5, 0.72, 0.8, "#FFFFFF")
        ovale(2.6, -0.8, 0.34, 0.38, "#FFFFFF")
        courbe(-0.6, -5.4, 1.8, -7.0, 4.4, -5.8, "#8EDE4E", 0.5)
        ovale(2.0, 3.6, 1.6, 1.0, "#FFA27E")
        with repere(8.0, 0, 0.9):
            bec(motif)

    def toucan():
        """Perché, une aile sur la hanche, il s'admire. Origine aux pattes, hauteur 44."""
        noir, bleu, patte = "#22243E", "#4A4E7A", "#2E9ED2"
        for k in range(4):  # queue
            plume(-7.0, -7.0, 116 + 7 * k, 19.0, 2.2, noir if k % 2 else "#34385E")
        remplir(
            trace((-8.6, -8.0), (-11.0, -3.6, -6.4, -1.6), (-2.6, -3.0, -4.0, -8.4)),
            "#E2304A",
        )
        for x in (-2.4, 3.6):
            ligne(x, -5.4, x + 0.2, -0.8, patte, 1.3)
        corps = trace(
            (-10.4, -14.0),
            (-10.4, -28.0, -3.0, -34.0),
            (6.0, -36.0, 9.4, -28.0),
            (12.0, -17.0, 7.0, -8.0),
            (3.0, -2.6, -4.0, -3.4),
            (-10.0, -5.0, -10.4, -14.0),
        )
        remplir(corps, degrade(-10, -30, 8, -6, bleu, noir, "#12142A"))
        with decoupe(corps):
            ovale(6.4, -28.0, 8.6, 9.0, "#E2304A")
            ovale(6.2, -29.0, 8.6, 9.0, "#FFE23E")
        # Aile sur la hanche
        remplir(
            trace(
                (-6.0, -26.0),
                (-16.4, -24.0, -15.6, -17.4),
                (-14.0, -12.4, -4.0, -11.4),
                (-1.6, -14.0, -4.0, -16.0),
                (-9.4, -16.0, -9.0, -18.4),
                (-5.0, -19.0, -1.6, -23.0),
                (-3.0, -26.4, -6.0, -26.0),
            ),
            degrade(-15, 0, 0, 0, "#5E62A2", "#34385E"),
        )
        for k in range(4):
            plume(
                -5.0,
                -13.6 + 0.4 * k,
                14 + 17 * k,
                5.6 - 0.4 * k,
                1.0,
                "#5E62A2" if k % 2 else "#34385E",
            )
        for x in (-2.4, 3.6):
            for d in (-1.8, 0.2, 2.2):
                membre([(x + 0.2, -1.0), (x + d, 0.7)], (0.8, 0.66), patte)
        with repere(3.0, -36.0, 1.0, -4):
            tete_toucan("sarchi")

    def reflet_miroir(x, y):
        """Miroir doré tenu la tête en bas, et le reflet comblé du toucan."""
        with repere(x, y):
            remplir(
                rect(-1.3, -21.0, 2.6, 10.0),
                degrade(-1.3, 0, 1.3, 0, "#C2782E", "#FFDC6E", "#C2782E"),
            )
            ovale(
                0,
                0,
                11.0,
                13.0,
                degrade(-10, -10, 10, 10, "#FFE68E", "#F2A23E", "#C2662E"),
            )
            for k in range(16):
                a = math.radians(22.5 * k)
                ovale(
                    10.4 * math.cos(a),
                    12.4 * math.sin(a),
                    1.5,
                    1.5,
                    "#FFD25E" if k % 2 else "#E2304A",
                )
            glace = QPainterPath()
            glace.addEllipse(QPointF(0, 0), 9.0, 11.0)
            remplir(glace, degrade(-8, -10, 8, 10, "#F2FFFF", "#A2E2EE"))
            with decoupe(glace):
                with repere(4.8, 1.8, 0.62, 4, -1):
                    remplir(
                        trace((-9.0, 24), (-9.0, 8.0, -3.0, 6.0), (8.0, 8.0, 8.4, 24)),
                        "#22243E",
                    )
                    ovale(4.6, 15.0, 6.6, 9.0, "#FFE23E")
                    tete_toucan("sarchi")
                for d in (0, 2.4):
                    ligne(
                        -9.0 + d,
                        0.6,
                        -1.4 + d,
                        -10.4,
                        rgba("#FFFFFF", 130),
                        0.9 if d else 0.5,
                    )

    def paresseux():
        """Suspendu à sa branche, il tient le miroir avec une lenteur appliquée."""
        poil, clair, fonce, griffe = "#B28E72", "#DEC2A2", "#8E6A5A", "#FFF2DA"
        # Pattes arrière
        for x, xb in ((97.0, 95.6), (91.0, 88.4)):
            membre(
                [(x, 24.0), (x + 0.8, 18.0), (xb, 12.6)],
                (3.0, 2.5, 2.1),
                fonce if x > 95 else poil,
            )
        # Bras du fond, accroché
        membre([(82.0, 27.0), (70.4, 26.0), (66.4, 16.4)], (2.6, 2.4, 2.0), fonce)
        corps = trace(
            (79.0, 24.0),
            (82.0, 18.6, 90.0, 19.0),
            (99.6, 18.0, 101.6, 24.0),
            (101.0, 35.0, 90.0, 35.6),
            (80.0, 35.6, 79.0, 24.0),
        )
        remplir(corps, degrade(0, 18, 0, 36, clair, poil, fonce))
        pelage(
            [(82.0, 24.0), (90.0, 27.0), (99.0, 25.0)],
            6.0,
            2.4,
            0.3,
            0.9,
            (rgba(fonce, 170), rgba(clair, 200), rgba("#8EB26E", 150)),
            0.3,
            5,
            190,
        )
        pelage(
            [(81.0, 31.4), (90.0, 34.2), (100.0, 31.0)],
            1.0,
            2.2,
            0.1,
            0.9,
            (fonce, poil),
            0.4,
            6,
            90,
        )
        for xb, y in (
            (95.6, 12.4),
            (88.4, 12.8),
            (66.4, 16.2),
        ):  # griffes passées sur la branche
            for d in (-1.2, 0, 1.2):
                courbe(
                    xb + d,
                    y + 0.8,
                    xb + d - 0.5,
                    y - 3.0,
                    xb + d - 1.5,
                    y - 2.2,
                    griffe,
                    0.62,
                )
        # Tête
        with repere(80.6, 25.4, 1.0, -7):
            ovale(0, 0, 7.6, 6.9, degrade(0, -7, 0, 7, clair, poil))
            pelage(
                [(-6.6, -2.0), (-3.0, -6.2), (3.0, -6.2), (6.6, -2.0)],
                0.7,
                1.7,
                0.0,
                -0.9,
                (clair, poil, fonce),
                0.34,
                7,
                90,
            )
            ovale(0, 0.8, 5.9, 4.9, "#FFF0DA")
            for s in (-1, 1):
                remplir(
                    trace(
                        (0.9 * s, -0.8),
                        (2.8 * s, -3.0, 5.6 * s, 0.4),
                        (6.4 * s, 2.4, 5.0 * s, 2.4),
                        (2.6 * s, 2.2, 0.9 * s, -0.8),
                    ),
                    "#7E5A4E",
                )
                ovale(2.7 * s, 0.0, 1.05, 1.15, "#2A1E2E")
                ovale(2.7 * s - 0.35, -0.4, 0.38, 0.42, "#FFFFFF")
                ovale(4.3 * s, 3.0, 1.0, 0.6, rgba("#FF8E8E", 130))
            ovale(0, 1.8, 1.4, 1.0, "#3E2A32")
            ovale(-0.4, 1.5, 0.4, 0.22, "#FFFFFF")
            courbe(-2.8, 3.2, 0, 5.4, 2.8, 3.2, "#3E2A32", 0.5)

    def bras_miroir(x, y):
        """Bras de devant, qui descend tenir le manche du miroir."""
        poil, griffe = "#B28E72", "#FFF2DA"
        membre([(86.0, 31.4), (82.0, 36.0), (x + 1.4, y)], (2.7, 2.4, 2.0), poil)
        for d in (-1.2, 0.1, 1.4):
            courbe(
                x + 1.6, y + d, x - 1.4, y + d - 0.5, x - 1.9, y + d + 0.8, griffe, 0.62
            )

    def imprimante(x, y):
        """Imprimante 3D : portique, buse, plateau et bec en cours de fabrication."""
        alu, sombre = "#E2EAF2", "#4E5672"
        with repere(x, y):
            halo(0, 0.2, 18, 2.4, "#0E3A3A", 200)
            remplir(rect(-14.0, -27.0, 28.0, 21.0), rgba("#123E4E", 150))
            # Bec couché, imprimé couche par couche ; le haut reste à faire
            with repere(-8.6, -12.2, 0.8):
                plein = trace(
                    (0, -5.2),
                    (9.0, -8.8, 17.4, -5.0),
                    (23.6, -2.2, 22.0, 4.0),
                    (20.0, 2.4, 18.4, 2.8),
                    (12.0, 6.0, 0, 5.4),
                )
                remplir(plein, rgba("#FFFFFF", 46))
                fait = trace((-1, -2.2), (24, -2.2), (24, 7), (-1, 7)).intersected(
                    plein
                )
                remplir(fait, degrade(0, 5, 0, -2, "#E2307E", "#FF8EC2"))
                with decoupe(fait):
                    for k in range(8):
                        ligne(-1, 4.9 - k, 24, 4.9 - k, rgba("#8E1256", 150), 0.22)
                tirets = QPen(QColor("#FFFFFF"), 0.4)
                tirets.setDashPattern([3.0, 2.0])
                painter.strokePath(plein, tirets)
            # Portique
            for u in (-14.0, 11.6):
                remplir(
                    rect(u, -29.0, 2.6, 25.0),
                    degrade(u, 0, u + 2.6, 0, "#FFFFFF", alu, "#A2AEC2"),
                )
            remplir(
                rect(-14.6, -30.4, 29.2, 3.2),
                degrade(0, -30, 0, -27, "#FFFFFF", "#B2BECE"),
            )
            remplir(rect(-12.0, -22.4, 24.0, 1.5), "#A2AEC2")
            remplir(rect(-3.0, -24.0, 6.0, 5.4), "#7E8AAE")
            remplir(
                trace((-1.6, -18.6), (1.6, -18.6), (0.4, -14.6), (-0.4, -14.6)),
                "#FFC23E",
            )
            ovale(0, -14.4, 0.6, 0.5, "#FF5E9E")
            # Plateau et socle
            remplir(rect(-9.4, -7.8, 18.8, 1.3), "#2EC2D2")
            remplir(
                trace((-15.4, 0), (-14.6, -6.4), (14.6, -6.4), (15.4, 0)),
                degrade(0, -6, 0, 0, sombre, "#2E3450"),
            )
            remplir(rect(-11.6, -5.0, 9.4, 3.4), "#8EF2CE")
            for k in range(4):
                remplir(rect(-10.8 + 2.0 * k, -4.2, 1.4, 1.8), "#1E8E7E")
            for u, c in ((3.4, "#FF5E5E"), (7.0, "#FFD23E"), (10.6, "#6EE27E")):
                ovale(u, -3.2, 1.2, 1.2, c)

    def bobine(x, y):
        """Bobine de fil rose, sur son bras à gauche du portique."""
        ligne(x, y, x + 5.0, y, "#A2AEC2", 1.2)
        courbe(x, y - 3.6, x + 8.0, y - 5.0, 81.6, 69.6, "#FF5E9E", 0.5)
        ovale(x, y, 4.6, 4.6, "#4E5672")
        ovale(x, y, 3.7, 3.7, "#FF5E9E")
        if detail:
            for r_ in (3.2, 2.6, 2.0):
                anneau = QPainterPath()
                anneau.addEllipse(QPointF(x, y), r_, r_)
                trait(anneau, "#C2306E", 0.2)
        ovale(x, y, 1.5, 1.5, "#F2F6FA")

    def rainette(x, y, e):
        """Rainette aux yeux rouges, accroupie, qui surveille la bobine."""
        vert, clair, bleu, orange = "#4ECE4E", "#A2F26E", "#2E7EE2", "#FF8E2E"
        with repere(x, y, e):
            for s in (-1, 1):
                membre(
                    [(2.4 * s, -2.4), (5.6 * s, -4.4), (4.8 * s, -0.6)],
                    (1.4, 1.2, 0.8),
                    bleu if s > 0 else vert,
                )
                for d in (-1.3, 0, 1.3):
                    ligne(4.8 * s, -0.6, 4.8 * s + d, 0.7, orange, 0.5)
                    ovale(4.8 * s + 1.1 * d, 0.8, 0.5, 0.4, orange)
            remplir(
                trace(
                    (-4.0, -1.0),
                    (-4.6, -7.0, 0, -7.4),
                    (4.6, -7.0, 4.0, -1.0),
                    (0, 0.8, -4.0, -1.0),
                ),
                degrade(-4, 0, 4, 0, clair, vert),
            )
            ovale(0, -2.2, 2.6, 2.2, "#FFFBE2")
            remplir(
                trace(
                    (-4.8, -7.6),
                    (-4.6, -11.0, 0, -11.0),
                    (4.6, -11.0, 4.8, -7.6),
                    (4.0, -4.6, 0, -4.6),
                    (-4.0, -4.6, -4.8, -7.6),
                ),
                degrade(0, -11, 0, -5, clair, vert),
            )
            for s in (-1, 1):
                ovale(3.0 * s, -10.4, 2.0, 2.1, vert)
                ovale(3.0 * s, -10.6, 1.6, 1.75, "#F2263E")
                ovale(3.0 * s - 0.2, -10.5, 0.44, 1.2, "#2A1222")
                ovale(3.0 * s - 0.6, -11.3, 0.4, 0.4, "#FFFFFF")
            courbe(-3.0, -7.0, 0, -5.0, 3.0, -7.0, "#1E6E3E", 0.44)

    def branches():
        """Branche du paresseux et tronc moussu du toucan."""
        branche(
            [(104, 11.0), (84, 13.0), (68, 16.0), (56.0, 19.4)],
            (2.4, 1.9, 1.5, 0.6),
            "#5E3E36",
            "#8E6246",
            "#CE9A66",
            4,
        )
        for x, y, a, l in (
            (58.0, 18.6, -150, 6.0),
            (61.0, 17.6, -112, 6.4),
            (74.0, 13.4, -96, 7.0),
            (78.0, 13.0, -64, 6.6),
            (100.0, 9.8, -120, 6.0),
        ):
            feuille(x, y, a, l, 2.2, "#4EB24E", "#1E6E3E")

    def tronc_couche():
        branche(
            [(-4, 80.6), (20, 79.0), (44, 80.0), (61.0, 78.6)],
            (4.4, 4.0, 3.8, 3.2),
            "#4E342E",
            "#7E5642",
            "#B2825A",
            11,
        )
        ovale(61.2, 78.6, 1.5, 3.3, "#E2B27E")
        ovale(61.2, 78.6, 0.9, 2.1, "#C28E5E")
        alea = random.Random(13)
        for _ in range(nombre(70)):  # mousse
            x = alea.uniform(-2, 59)
            ovale(
                x,
                76.0 + alea.uniform(-0.3, 1.0),
                alea.uniform(0.8, 1.8),
                alea.uniform(0.4, 0.8),
                alea.choice(("#6EBE4E", "#4E9E46", "#A2DE5E")),
            )

    def guaria(x, y, e):
        """Guaria morada, l'orchidée nationale."""
        with repere(x, y, e):
            for a in (-70, -112, -40):
                feuille(0, 4.0, a, 8.0, 1.7, "#4EAE5E", "#1E6E3E")
            for u, v, q in ((-3.6, -2.0, 1.0), (3.0, -4.0, 1.1), (0.2, 1.4, 0.9)):
                with repere(u, v, q):
                    for a in (-90, 30, 150):
                        plume(0, 0, a, 4.0, 1.0, "#D27EEA")
                    for a in (-28, -152):
                        plume(0, 0, a, 4.2, 1.6, "#E2A2F6", "#B25ED2")
                    ovale(0, 1.3, 1.4, 1.7, "#9E2EB2")
                    ovale(0, 0.6, 0.7, 0.7, "#FFE24E")

    def sphere(x, y, r_):
        """Sphère de pierre du delta du Diquís."""
        halo(x, y + r_, 1.2 * r_, 1.4, "#0E3A3A", 200)
        ovale(
            x,
            y,
            r_,
            r_,
            radial(
                x - 0.4 * r_, y - 0.5 * r_, 1.7 * r_, "#F2EEDE", "#B2AEA2", "#5E6272"
            ),
        )
        alea = random.Random(3)
        for _ in range(nombre(24)):
            a, q = alea.uniform(0, 6.28), alea.uniform(0, 0.85) * r_
            ovale(
                x + q * math.cos(a),
                y + q * math.sin(a),
                alea.uniform(0.2, 0.6),
                0.24,
                rgba("#5E6272", 110),
            )
        for d in (-3.4, -1.4, 0.8, 2.8):
            ovale(
                x + d,
                y - math.sqrt(max(0.0, r_ * r_ - d * d)) + 0.5,
                1.5,
                0.7,
                "#6EBE4E",
            )

    # 1.5 -- Frise et drapeau --------------------------------------------------

    def frise():
        """Roues de charrettes peintes : rosaces multicolores sur fond orange."""
        painter.fillRect(
            QRectF(-1, 92.9, 102, 8), degrade(0, 93, 0, 100, "#FF7E2E", "#E2502E")
        )
        for k in range(-1, 11):
            x = 10 * k + 5
            ovale(x, 96.6, 3.2, 3.2, "#1E5EA2")
            ovale(x, 96.6, 2.8, 2.8, "#FFF6E2")
            etoile_peinte(x, 96.6, 2.7, "#E2304A", "#2E9E5E", "#FFD23E")
            for s in (-1, 1):
                for a, c in ((-52, "#FFE24E"), (0, "#FFFFFF"), (52, "#FFE24E")):
                    plume(x + 5, 96.6, a if s > 0 else 180 - a, 2.3, 0.5, c)
            for y in (94.0, 99.2):
                ovale(x + 5, y, 0.44, 0.44, "#FFFFFF")
            ovale(x + 5, 96.6, 0.6, 0.6, "#1E5EA2")
        ligne(-1, 92.9, 101, 92.9, "#1E5EA2", 0.7)

    def drapeau():
        """Bandes bleues, blanches et rouge, avec les armoiries dans leur ovale."""
        h = 12.6
        l = 21.0
        with cadre_drapeau(l, h):
            for y, e, c in (
                (0, 1, "#001489"),
                (1, 1, "#FFFFFF"),
                (2, 2, "#DA291C"),
                (4, 1, "#FFFFFF"),
                (5, 1, "#001489"),
            ):
                remplir(rect(-1, y * h / 6, l + 2, e * h / 6 + 0.02), c)
            x, y = 0.355 * l, h / 2
            ovale(x, y, 2.5, 1.86, "#FFFFFF")
            ecu = trace(
                (x - 1.2, y - 1.0),
                (x, y - 1.4, x + 1.2, y - 1.0),
                (x + 1.3, y + 0.8, x, y + 1.36),
                (x - 1.3, y + 0.8, x - 1.2, y - 1.0),
            )
            trait(ecu, "#D2A23E", 0.3)
            remplir(ecu, "#7EC2EA")
            with decoupe(ecu):
                remplir(rect(x - 2, y + 0.5, 4, 2), "#2E7EC2")
                for d in (-0.72, 0, 0.72):
                    remplir(
                        trace(
                            (x + d - 0.5, y + 0.6),
                            (x + d, y - 0.4),
                            (x + d + 0.5, y + 0.6),
                        ),
                        "#3E8E4E",
                    )
            courbe(x - 1.7, y + 0.5, x, y + 2.3, x + 1.7, y + 0.5, "#3E8E4E", 0.26)

    # 1.6 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        foret()
        morpho(63.0, 32.0, 0.62, 18)
        collection()
        branches()
        paresseux()
        reflet_miroir(73.6, 47.0)
        bras_miroir(73.6, 31.4)
        tronc_couche()
        with repere(29.0, 76.6, 1.0):
            toucan()
        imprimante(81.6, 92.0)
        bobine(63.4, 80.4)
        rainette(91.4, 61.6, 0.94)
        guaria(50.0, 84.4, 1.0)
        sphere(12.0, 86.0, 6.4)
        assombrir_bords("#0E4A3E", 40)
        frise()
        drapeau()
    finally:
        painter.restore()
