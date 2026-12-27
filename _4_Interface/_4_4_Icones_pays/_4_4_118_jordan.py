################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.118 – Jordanie                                                           #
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


def draw_jordan_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    Nuit étoilée à Pétra : des centaines de lanternes illuminent la façade rose du
    Khazneh, taillée dans la falaise, tandis que le crépuscule s'éteint sur les
    djebels du Wadi Rum et une tente bédouine. Un oryx d'Arabie veille près d'un
    musicien qui joue de la rababa ; iris noir et roselin du Sinaï, fleur et oiseau
    nationaux, ainsi qu'une frise de broderie bédouine complètent la scène.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (83.0, 57.0)  # foyer des dernières lueurs du couchant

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

    def croissant(x, y, r, dx, dy, r2, couleur):
        """Disque de rayon r, échancré par un disque de rayon r2 décalé de (dx, dy)."""
        with repere(x, y, r / 100):  # grande échelle : contours nets
            plein, creux = QPainterPath(), QPainterPath()
            plein.addEllipse(QPointF(0, 0), 100, 100)
            creux.addEllipse(
                QPointF(dx * 100 / r, dy * 100 / r), r2 * 100 / r, r2 * 100 / r
            )
            remplir(plein.subtracted(creux), couleur)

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

    def oeil(x, y, r, iris, cerne="#14101A"):
        ovale(x, y, r * 1.25, r * 1.2, cerne)
        ovale(x, y, r, r, iris)
        ovale(x, y, r * 0.55, r * 0.58, "#0B0810")
        ovale(x - r * 0.35, y - r * 0.38, r * 0.27, r * 0.27, "#FFFFFF")

    def corolle(
        x, y, r, n, angle, bord, coeur, forme=0.5, pointe=0.0, aplati=1.0, ecart=0.0
    ):
        """
        Fleur à n pétales : forme = largeur relative, pointe = 0 (rond) à 1 (aigu),
        ecart = décalage hélicoïdal des pétales.
        """
        painter.save()
        painter.translate(x, y)
        painter.scale(1, aplati)
        painter.rotate(angle)
        g = radial(0, 0, r, coeur, mix(coeur, bord, 0.55), bord, bord)
        w = r * forme
        for i in range(n):
            painter.save()
            painter.rotate(i * 360 / n)
            petale = trace(
                (0, 0),
                (
                    r * 0.25,
                    -w * 0.9,
                    r * (0.72 - 0.1 * pointe),
                    -w,
                    r * (1 - 0.02 * pointe),
                    -w * 0.34 * (1 - pointe),
                ),
                (r * (1.04 + 0.05 * pointe), 0, r, w * (0.42 * (1 - pointe) + ecart)),
                (r * (0.7 - 0.1 * pointe), w * (1 + ecart), r * 0.25, w * 0.9, 0, 0),
            )
            remplir(petale, g)
            if detail and r > 1.2:
                trait(petale, rgba(mix(bord, "#30102A", 0.45), 90), 0.05 + 0.02 * r)
                courbe(
                    r * 0.2,
                    0,
                    r * 0.5,
                    w * 0.12,
                    r * 0.85,
                    0,
                    rgba(mix(bord, "#30102A", 0.3), 70),
                    0.03 + 0.02 * r,
                )
            painter.restore()
        painter.restore()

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

    # 1.2 -- Ciel étoilé et Wadi Rum -------------------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 72),
            degrade(
                0,
                0,
                0,
                62,
                "#0E1244",
                "#26246E",
                "#5E3A8E",
                "#C8568A",
                "#FF9A6E",
                "#FFD99A",
            ),
        )
        alea = random.Random(1812)
        for k in range(nombre(26)):  # Voie lactée
            t = k / max(1, nombre(26) - 1)
            halo(
                56 + 42 * t + alea.uniform(-3, 3),
                34 - 34 * t + alea.uniform(-3, 3),
                alea.uniform(5, 10),
                alea.uniform(2.5, 5),
                alea.choice(("#C4B8FF", "#FFC4E2", "#A8D2FF")),
                46,
            )
        for _ in range(nombre(230)):
            t = alea.random()
            d = alea.gauss(0, 4.4)
            ovale(
                56 + 44 * t + 0.6 * d,
                35 - 36 * t + 0.8 * d,
                0.12,
                0.12,
                rgba("#FFFFFF", alea.randint(110, 240)),
            )
        etoiles(120, 44, alea)
        for x, y, r in ((68, 7, 1.0), (91, 24, 0.9), (74, 30, 0.8), (62, 20, 0.7)):
            halo(x, y, 2.6 * r, 2.6 * r, "#FFFFFF", 150)
            for a in (0, 90):
                with repere(x, y, r, a):
                    remplir(trace((-2.0, 0), (0, -0.2), (2.0, 0), (0, 0.2)), "#FFFFFF")
        halo(82, 12, 11, 11, "#FFF6D2", 110)
        croissant(82, 12, 4.4, 1.9, -1.0, 3.8, "#FFF9E2")
        halo(*SOLEIL, 40, 11, "#FFE9A8", 210)

    def wadi_rum():
        """Djebels de grès aux parois striées, encore frangés de lumière."""
        alea = random.Random(1917)
        halo(70, 61, 50, 5, "#FFD9A8", 160)
        for contour, base, tons, n in (
            (
                (
                    (50, 58.0),
                    (56, 54.6),
                    (62, 55.0),
                    (66, 51.4),
                    (72, 51.0),
                    (77, 53.6),
                    (83, 53.2),
                    (88, 55.4),
                    (102, 54.6),
                ),
                66,
                ("#D27E9A", "#9E5E92", "#7E4E8A"),
                30,
            ),
            (
                (
                    (54, 66),
                    (56.4, 57.6),
                    (59.4, 51.4),
                    (62.8, 48.8),
                    (68, 47.4),
                    (72, 48.8),
                    (74.6, 53),
                    (77, 60),
                    (79, 66),
                ),
                68,
                ("#F28E62", "#C2505A", "#7E3462"),
                34,
            ),
            (
                (
                    (82, 66),
                    (84.4, 55),
                    (87.4, 47.2),
                    (91, 43.6),
                    (96, 42.2),
                    (102, 43.4),
                    (102, 66),
                ),
                68,
                ("#F28A5E", "#B84858", "#6E2E5E"),
                34,
            ),
        ):
            crete = lisser(contour, 5)
            forme = trace((contour[0][0], base), *crete, (contour[-1][0], base))
            x1, x2 = contour[0][0], contour[-1][0]
            remplir(forme, degrade(0, min(p[1] for p in contour), 0, base, *tons))
            with decoupe(forme):
                for k in range(nombre(n)):  # cannelures verticales du grès
                    x = x1 + (x2 - x1) * (k + alea.random()) / nombre(n)
                    y = 36 + alea.uniform(-4, 4)
                    courbe(
                        x,
                        y,
                        x + alea.uniform(-1.4, 1.4),
                        y + 14,
                        x + alea.uniform(-0.8, 0.8),
                        base,
                        rgba(tons[2], 135),
                        alea.uniform(0.4, 1.3),
                    )
                    courbe(
                        x + 0.7,
                        y,
                        x + 0.4,
                        y + 14,
                        x + 0.8,
                        base,
                        rgba("#FFD2A0", 90),
                        0.32,
                    )
            for a, b in zip(crete, crete[1:]):
                ligne(*a, *b, rgba("#FFE2B4", 210), 0.36)

    def sable():
        alea = random.Random(6)
        remplir(
            rect(-1, 64.6, 102, 32),
            degrade(0, 64, 0, 95, "#F2A06A", "#D2624E", "#8E3652", "#4E2246"),
        )
        for k in range(6):
            y = 66 + 4.6 * k
            dune = trace(
                (40, y + 2.4),
                (58, y - 2.0 + 0.6 * (k % 2), 74, y + 0.6),
                (88, y + 3.0, 103, y - 1.2),
                (103, y + 8),
                (40, y + 8),
            )
            remplir(
                dune,
                degrade(
                    0,
                    y - 2,
                    0,
                    y + 6,
                    rgba(
                        (
                            "#FFC48E",
                            "#F29A6E",
                            "#D8705E",
                            "#B8525A",
                            "#8E3E5A",
                            "#6E3054",
                        )[k],
                        220,
                    ),
                    rgba("#8E3652", 0),
                ),
            )
        for _ in range(nombre(90)):
            x, y = alea.uniform(50, 100), alea.uniform(67, 93)
            courbe(
                x - 2,
                y,
                x,
                y - 0.5,
                x + 2,
                y,
                rgba(alea.choice(("#FFD9A8", "#5E2650")), 90),
                0.22,
            )

    def tente(x, y, e):
        """Tente noire en poil de chèvre, éclairée de l'intérieur."""
        with repere(x, y, e):
            halo(0, -1, 16, 6, "#FFB45E", 120)
            remplir(
                trace((-9, 0), (-8.4, -4.6), (8.4, -4.6), (9, 0)),
                degrade(0, -5, 0, 0, "#8E3A3A", "#FFC46E", "#FFE2A0"),
            )
            for k in range(8):
                remplir(
                    rect(-8.6 + 2.2 * k, -5, 0.8, 5),
                    rgba(("#7E1E32", "#2E1A32")[k % 2], 190),
                )
            remplir(
                trace(
                    (-14, -1.6),
                    (-8, -5.6, -7, -7.6),
                    (-3.6, -6.2, 0, -8.6),
                    (3.6, -6.2, 7, -7.6),
                    (8, -5.6, 14, -1.6),
                    (9, -4.0),
                    (-9, -4.0),
                ),
                degrade(0, -8, 0, -2, "#4E3246", "#1E1428"),
            )
            for k in range(3):
                courbe(
                    -11.6 + 1.3 * k,
                    -3.0 - 0.7 * k,
                    -4,
                    -5.2 - 0.6 * k,
                    0,
                    -6.4 - 0.7 * k,
                    rgba("#F2D9B8", 140),
                    0.2,
                )
                courbe(
                    11.6 - 1.3 * k,
                    -3.0 - 0.7 * k,
                    4,
                    -5.2 - 0.6 * k,
                    0,
                    -6.4 - 0.7 * k,
                    rgba("#F2D9B8", 140),
                    0.2,
                )
            for s in (-1, 1):
                ligne(13.6 * s, -1.8, 17 * s, 0.4, "#D9B08E", 0.16)
                ligne(7 * s, -7.6, 7 * s, 0, "#6E4A3E", 0.32)

    # 1.3 -- Pétra -------------------------------------------------------------

    def falaise():
        """Paroi de grès rose veiné qui encadre le monument."""
        alea = random.Random(312)
        paroi = trace(
            (-2, 97),
            (-2, -2),
            (49, -2),
            (50.4, 6),
            (52.6, 14),
            (51.4, 22),
            (54.6, 32),
            (53.4, 42),
            (56.6, 54),
            (55.6, 64),
            (58.4, 74),
            (57.4, 82),
            (-2, 88),
        )
        remplir(paroi, degrade(0, 0, 0, 84, "#3E2258", "#7E3A62", "#C85E5E", "#F29A6A"))
        with decoupe(paroi):
            for k in range(46):  # veines ondulantes
                y = -4 + 2.1 * k
                c = ("#FFC49A", "#8E3A5A", "#F2825E", "#5E2A56", "#FFD9B4")[k % 5]
                d = alea.uniform(-2, 2)
                pts = lisser(
                    [
                        (-3, y + d),
                        (10, y + 2.4 - d),
                        (24, y - 1.4),
                        (38, y + 2 + d),
                        (60, y - 1),
                    ],
                    5,
                )
                remplir(ruban(pts, (0.5, 1.5, 0.7, 1.7, 0.6)), rgba(c, 62))
            for x, l in ((50, 7), (55, 9), (-1, 9), (3.4, 4)):  # failles
                for j in range(3):
                    pts = lisser(
                        [
                            (x + 0.9 * j - 1, 4 + 9 * j),
                            (x + l * 0.16, 34 + 5 * j),
                            (x + 0.7 * j, 84),
                        ],
                        10,
                    )
                    remplir(ruban(pts, (0.05, 1.1, 0.7)), rgba("#2E1444", 110))
            halo(50, 20, 10, 40, "#1E0E3E", 120)
            halo(-2, 40, 9, 60, "#1E0E3E", 150)
            halo(27, 70, 32, 20, "#FFC46E", 190)

    def colonne(x, haut, bas, r):
        tons = ("#FFE9C4", "#F6B08A", "#B85E5E")
        remplir(
            trace(
                (x - r, bas),
                (x - r * 0.86, haut + 1.6),
                (x + r * 0.86, haut + 1.6),
                (x + r, bas),
            ),
            degrade(x - r, 0, x + r, 0, *tons),
        )
        remplir(
            rect(x - r * 1.35, bas - 0.7, r * 2.7, 0.8),
            degrade(x - r, 0, x + r, 0, *tons),
        )
        remplir(
            trace(
                (x - r * 0.9, haut + 1.7),
                (x - r * 1.5, haut + 0.4),
                (x + r * 1.5, haut + 0.4),
                (x + r * 0.9, haut + 1.7),
            ),
            degrade(x - r, 0, x + r, 0, *tons),
        )
        remplir(rect(x - r * 1.6, haut, r * 3.2, 0.5), "#FFE9C4")
        for k in (-1, 0, 1):
            courbe(
                x + 0.5 * r * k,
                haut + 1.6,
                x + 0.9 * r * k,
                haut + 0.9,
                x + 1.2 * r * k,
                haut + 0.5,
                "#A84E56",
                0.16,
            )

    def khazneh(x, base, e):
        clair, moyen, sombre, nuit = "#FFDCB0", "#F2A07A", "#B85A5C", "#4E1E3E"
        with repere(x, base, e):
            # Niche taillée dans la falaise
            remplir(
                trace(
                    (-16.6, 1),
                    (-16.0, -43),
                    (-9, -46.4, 0, -46.8),
                    (9, -46.4, 16.0, -43),
                    (16.6, 1),
                ),
                degrade(0, -47, 0, 0, "#6E2A4E", "#A8484E", "#D2705A"),
            )
            halo(0, -4, 17, 12, "#FFD98E", 200)
            remplir(
                rect(-15.0, -43.4, 30, 43.6),
                degrade(0, -43, 0, 0, "#D27A6A", "#EE9A76", "#FFC48E"),
            )
            # Étage : demi-frontons et tholos
            for s in (-1, 1):
                remplir(
                    rect(min(5.4 * s, 14.2 * s), -36.0, 8.8, 14.6),
                    degrade(0, -36, 0, -22, "#C8685E", "#E28E70"),
                )
                remplir(
                    trace(
                        (8.4 * s, -23),
                        (8.4 * s, -30.6),
                        (11.2 * s, -30.6),
                        (11.2 * s, -23),
                    ),
                    degrade(0, -31, 0, -23, sombre, "#8E3A4E"),
                )
                ovale(9.8 * s, -28.6, 0.62, 0.72, clair)
                remplir(
                    trace(
                        (9.0 * s, -23),
                        (9.1 * s, -27.2),
                        (9.8 * s, -28.0),
                        (10.5 * s, -27.2),
                        (10.8 * s, -23),
                    ),
                    moyen,
                )
                for px in (6.8, 12.8):
                    colonne(px * s, -34.4, -21.8, 0.86)
                remplir(
                    rect(min(5.2 * s, 14.8 * s), -35.8, 9.6, 1.5),
                    degrade(0, -35.8, 0, -34.3, clair, moyen),
                )
                remplir(
                    trace((15.2 * s, -35.8), (5.4 * s, -41.8), (5.4 * s, -35.8)),
                    degrade(0, -42, 0, -36, clair, sombre),
                )
                remplir(
                    trace((13.0 * s, -36.3), (6.0 * s, -40.4), (6.0 * s, -36.3)),
                    "#C8685E",
                )
                remplir(
                    trace(
                        (5.0 * s, -41.8),
                        (5.0 * s, -44.0),
                        (6.6 * s, -42.8),
                        (6.6 * s, -41.0),
                    ),
                    moyen,
                )
            remplir(
                rect(-4.4, -35.2, 8.8, 13.8),
                degrade(-4.4, 0, 4.4, 0, moyen, "#FFC89A", sombre),
            )
            remplir(
                trace(
                    (-1.5, -22.6), (-1.5, -29.6), (0, -31.4, 1.5, -29.6), (1.5, -22.6)
                ),
                degrade(0, -31, 0, -23, "#8E3A4E", sombre),
            )
            ovale(0, -29.0, 0.7, 0.8, clair)
            remplir(
                trace(
                    (-0.9, -22.6), (-1.0, -26.6), (0, -28.2), (1.0, -26.6), (0.9, -22.6)
                ),
                clair,
            )
            for px in (-3.5, 3.5):
                colonne(px, -34.4, -21.8, 0.8)
            remplir(
                rect(-5.0, -35.8, 10, 1.6), degrade(-5, 0, 5, 0, clair, moyen, sombre)
            )
            remplir(
                trace(
                    (-5.2, -35.6),
                    (-3.4, -40.0, -1.0, -42.2),
                    (1.0, -42.2),
                    (3.4, -40.0, 5.2, -35.6),
                ),
                degrade(-5, 0, 5, 0, "#FFEBCB", moyen, sombre),
            )
            for k in range(5):
                courbe(
                    -3.6 + 1.8 * k,
                    -35.8,
                    -2.0 + 1.0 * k,
                    -40,
                    -0.5 + 0.25 * k,
                    -42.2,
                    rgba(sombre, 140),
                    0.2,
                )
            remplir(
                trace(
                    (-1.0, -42.2),
                    (-0.6, -43.2),
                    (-1.7, -44.8, -1.0, -46.2),
                    (0, -46.8, 1.0, -46.2),
                    (1.7, -44.8, 0.6, -43.2),
                    (1.0, -42.2),
                ),
                degrade(-1.5, 0, 1.5, 0, clair, sombre),
            )
            ovale(0, -46.9, 0.5, 0.5, clair)
            # Entablements
            remplir(rect(-15.4, -22.2, 30.8, 1.0), clair)
            remplir(rect(-15.0, -21.3, 30, 1.8), degrade(0, -21, 0, -19, moyen, sombre))
            for k in range(16):
                corolle(-14 + 1.87 * k, -20.4, 0.44, 5, 0, clair, "#FFF2DC", 0.5)
            # Fronton et portique
            remplir(
                trace((-9.8, -19.4), (0, -24.6), (9.8, -19.4)),
                degrade(-9, 0, 9, 0, clair, moyen, sombre),
            )
            remplir(trace((-7.4, -20.0), (0, -23.7), (7.4, -20.0)), "#D27A64")
            for a in (-150, -120, -90, -60, -30):
                plume(0, -20.3, a, 2.6, 0.6, clair)
            remplir(
                rect(-10, -19.6, 20, 1.3),
                degrade(-10, 0, 10, 0, "#FFEBCB", moyen, sombre),
            )
            remplir(
                rect(-9.2, -18.4, 18.4, 18.6),
                degrade(0, -18, 0, 0, "#7E2E48", "#A8484E", "#D2705A"),
            )
            remplir(
                trace((-2.5, 0), (-2.3, -13.4), (2.3, -13.4), (2.5, 0)),
                degrade(0, -13, 0, 0, "#1E0C28", nuit, "#A84E3E"),
            )
            remplir(rect(-3.0, -14.2, 6.0, 0.9), clair)
            for s in (-1, 1):
                remplir(
                    rect(min(9.4 * s, 15 * s), -19.4, 5.6, 19.4),
                    degrade(0, -19, 0, 0, "#E28E70", "#FFC48E"),
                )
                # Cavaliers sculptés entre les colonnes latérales
                remplir(
                    trace(
                        (11.0 * s, -4),
                        (11.1 * s, -10.4),
                        (13.2 * s, -10.4),
                        (13.3 * s, -4),
                    ),
                    "#C2645A",
                )
                ovale(12.2 * s, -9.2, 0.55, 0.62, clair)
                remplir(
                    trace(
                        (11.4 * s, -4.4),
                        (11.6 * s, -7.6),
                        (12.2 * s, -8.6),
                        (12.8 * s, -7.6),
                        (13.0 * s, -4.4),
                    ),
                    moyen,
                )
                for px in (3.6, 8.2, 10.4, 14.0):
                    colonne(px * s, -18.4, 0, 0.98)
            for k in range(3):
                remplir(
                    rect(-8.4 - 0.8 * k, 0.1 + 0.6 * k, 16.8 + 1.6 * k, 0.65),
                    (clair, moyen, "#D27A64")[k],
                )

    def lanternes():
        """Pétra by night : bougies dans des sacs de papier."""
        alea = random.Random(1500)
        halo(29, 86, 36, 8, "#FFB04E", 170)
        points = []
        for k in range(7):
            y = 82.6 + 1.55 * k
            n = 15 - k
            points += [
                (
                    5 + (50 - 0.6 * k) * (i + 0.5) / n + alea.uniform(-0.9, 0.9),
                    y + alea.uniform(-0.3, 0.3),
                    0.6 + 0.11 * k,
                )
                for i in range(n)
            ]
        for x, y, e in points:
            halo(x, y + 0.4 * e, 2.0 * e, 0.8 * e, "#FFE28E", 190)
            remplir(
                trace(
                    (x - 0.55 * e, y + 0.4 * e),
                    (x - 0.62 * e, y - 1.2 * e),
                    (x + 0.62 * e, y - 1.2 * e),
                    (x + 0.55 * e, y + 0.4 * e),
                ),
                degrade(
                    0, y - 1.2 * e, 0, y + 0.4 * e, "#FFB65E", "#FFF2B4", "#FFD26E"
                ),
            )
            ovale(x, y - 0.3 * e, 0.24 * e, 0.42 * e, "#FFFFFF")

    # 1.4 -- Premier plan ------------------------------------------------------

    def bedouin(x, y, e):
        """Joueur de rababa assis en tailleur sur un tapis."""
        peau = "#B87850"
        with repere(x, y, e):
            remplir(
                trace(
                    (-9.4, 0.4),
                    (-7.6, -2.0),
                    (8.0, -2.0),
                    (9.8, 0.4),
                    (8.8, 1.7),
                    (-8.6, 1.7),
                ),
                degrade(0, -2, 0, 1.6, "#C8323E", "#7E1A32"),
            )
            for k in range(9):
                remplir(
                    trace(
                        (-7.8 + 1.95 * k, 0.8),
                        (-7.0 + 1.95 * k, 0),
                        (-6.2 + 1.95 * k, 0.8),
                        (-7.0 + 1.95 * k, 1.5),
                    ),
                    ("#FFE2A0", "#1E1A32")[k % 2],
                )
            robe = trace(
                (-6.8, 0),
                (-7.4, -3.0, -3.0, -3.6),
                (-3.4, -8.6, -2.6, -11.2),
                (0, -12.4, 2.6, -11.2),
                (3.4, -8.6, 3.0, -3.6),
                (7.4, -3.0, 6.8, 0),
                (0, 0.9, -6.8, 0),
            )
            remplir(robe, degrade(-6, 0, 6, 0, "#FFF6E2", "#F2DCC4", "#B89AA8"))
            for cx in (-3.4, 0, 3.4):
                courbe(
                    cx * 0.4, -4.4, cx, -2.4, cx * 1.4, -0.4, rgba("#8E6E8E", 130), 0.26
                )
            remplir(
                trace(
                    (-2.7, -11.0), (-0.6, -11.8), (-1.0, -4.0), (-3.6, -3.4), (-3.4, -8)
                ),
                degrade(0, -11, 0, -3, "#5E3A5E", "#2E1E3E"),
            )
            remplir(
                trace((2.7, -11.0), (0.6, -11.8), (1.0, -4.0), (3.6, -3.4), (3.4, -8)),
                degrade(0, -11, 0, -3, "#4E2E52", "#241832"),
            )
            # Rababa
            with repere(-3.6, -5.0, 1, -10):
                ligne(0, 3.6, 0, -10.6, "#6E3E2E", 0.62)
                ligne(-0.9, -9.6, 0.9, -9.9, "#6E3E2E", 0.36)
                remplir(
                    trace(
                        (-1.9, -2.0),
                        (0, -1.5, 1.9, -2.0),
                        (1.6, 0.4, 1.9, 2.8),
                        (0, 2.3, -1.9, 2.8),
                        (-1.6, 0.4, -1.9, -2.0),
                    ),
                    degrade(-1.8, 0, 1.8, 0, "#FFE9BE", "#E2AE72", "#A8703E"),
                )
                trait(rect(-1.5, -1.6, 3.0, 3.9), rgba("#7E3E2E", 170), 0.2)
                ligne(0.1, -9.6, 0.1, 2.4, "#FFFBEA", 0.12)
            ligne(-8.4, -3.6, 4.6, -6.6, "#8E5636", 0.3)
            ligne(-8.2, -3.2, 4.6, -6.2, "#FFFBEA", 0.12)
            for pts in (
                [(2.4, -10.6), (5.0, -8.0), (4.0, -6.2)],
                [(-2.4, -10.6), (-5.6, -11.2), (-5.0, -12.4)],
            ):
                remplir(ruban(lisser(pts, 8), (2.2, 1.9, 1.2)), "#F2DCC4")
                ovale(*pts[2], 0.62, 0.58, peau)
            # Tête et keffieh à damier rouge
            voile = trace(
                (-2.6, -14.4),
                (-3.0, -18.6, 0, -18.8),
                (3.0, -18.6, 2.6, -14.4),
                (3.2, -11.6, 4.0, -8.6),
                (1.6, -9.6, 0, -9.4),
                (-1.6, -9.6, -3.4, -9.6),
                (-3.0, -11.6, -2.6, -14.4),
            )
            remplir(voile, "#FFF9F2")
            with decoupe(voile):
                for i in range(12):
                    for j in range(14):
                        if (i + j) % 2:
                            remplir(
                                rect(-3.6 + 0.62 * i, -18.8 + 0.72 * j, 0.42, 0.5),
                                "#D2323E",
                            )
            remplir(
                trace(
                    (-1.6, -15.8),
                    (-1.8, -12.6, 0, -11.8),
                    (1.8, -12.6, 1.6, -15.8),
                    (0, -16.6, -1.6, -15.8),
                ),
                degrade(-1.6, 0, 1.6, 0, "#D29A70", peau, "#8E5642"),
            )
            remplir(
                trace(
                    (-1.5, -13.8),
                    (-0.6, -14.0, 0, -13.7),
                    (0.6, -14.0, 1.5, -13.8),
                    (1.4, -12.0, 0, -11.4),
                    (-1.4, -12.0, -1.5, -13.8),
                ),
                "#2A1A22",
            )
            courbe(-0.4, -13.2, 0, -12.95, 0.4, -13.2, "#E2947E", 0.2)
            for s in (-0.7, 0.7):
                courbe(s - 0.32, -14.7, s, -14.4, s + 0.32, -14.7, "#1A1018", 0.22)
                courbe(s - 0.4, -15.3, s, -15.6, s + 0.4, -15.3, "#1A1018", 0.24)
            for yy in (-16.6, -17.3):
                courbe(-2.6, yy, 0, yy - 0.7, 2.6, yy, "#1A1420", 0.46)

    def oryx(x, y, e):
        """Oryx d'Arabie : robe blanche, masque et pattes sombres, cornes effilées."""
        blanc, creme, ombre, brun = "#FFFFFF", "#F6E6DA", "#C4A4B8", "#4E2A32"
        alea = random.Random(1982)
        with repere(x, y, e):
            halo(0, 0.2, 14, 1.5, "#2E0E32", 200)
            # Pattes du fond
            for membre in (
                (
                    (-7.6, -13.0),
                    (-7.4, -9.4, -5.6, -7.6),
                    (-6.2, -4, -6.0, 0),
                    (-4.6, 0),
                    (-4.8, -4, -4.0, -7.6),
                    (-2.8, -10, -3.0, -13),
                ),
                (
                    (6.8, -13.0),
                    (6.4, -9, 6.6, -6.6),
                    (6.2, -3, 6.4, 0),
                    (7.8, 0),
                    (7.8, -3, 8.2, -6.6),
                    (9.4, -10, 9.6, -13),
                ),
            ):
                remplir(
                    trace(*membre),
                    degrade(0, -13, 0, 0, "#B894A8", "#4E2A3A", "#2E1828"),
                )
            # Queue à toupet
            remplir(
                ruban(
                    lisser([(10.8, -18.6), (13.0, -14.6), (12.6, -9.6)], 9),
                    (1.0, 0.7, 0.6),
                ),
                creme,
            )
            for k in range(9):
                courbe(
                    12.6,
                    -10.4,
                    12.0 + 0.2 * k,
                    -7.4,
                    11.4 + 0.32 * k,
                    -4.6 + 0.2 * (k % 3),
                    ("#2E1828", brun)[k % 2],
                    0.42,
                )
            corps = trace(
                (-9.6, -17.4),
                (-10.6, -21.6, -13.0, -25.6),
                (-13.6, -28.4, -10.6, -28.4),
                (-7.4, -27.6, -5.4, -22.8),
                (-3.6, -20.4, 0.6, -20.4),
                (6.0, -21.2, 9.4, -20.0),
                (12.0, -18.6, 11.6, -14.4),
                (11.2, -11.6, 7.6, -11.4),
                (2.6, -9.6, -3.2, -10.4),
                (-7.6, -10.4, -9.6, -17.4),
            )
            remplir(corps, degrade(0, -27, 0, -9, blanc, creme, "#E2C4C4", ombre))
            with decoupe(corps):
                halo(-1, -19.4, 10, 2.6, blanc, 230)
                halo(1, -10.4, 9, 2.6, "#FFC48E", 130)
                pelage(
                    [
                        (-8, -22),
                        (-6, -17),
                        (-1, -16),
                        (4, -17),
                        (8, -16),
                        (1, -13),
                        (-5, -13),
                    ],
                    2.2,
                    1.4,
                    0.5,
                    0.7,
                    (blanc, "#D9BEC4", creme),
                    0.18,
                    6,
                    110,
                )
            # Pattes proches, sombres sous le genou
            for membre in (
                (
                    (-10.0, -16.4),
                    (-10.0, -11.8, -8.8, -8.6),
                    (-8.6, -6.6, -9.0, -4.2),
                    (-9.2, -2, -9.2, 0),
                    (-7.6, 0),
                    (-7.5, -2.6, -7.2, -4.4),
                    (-6.8, -7.0, -6.2, -8.8),
                    (-4.4, -12.6, -4.6, -16.6),
                    (-7.4, -19.6, -10.0, -16.4),
                ),
                (
                    (11.8, -15.8),
                    (12.2, -11.4, 10.6, -8.8),
                    (10.2, -7.4, 10.9, -5.6),
                    (11.2, -3, 10.8, 0),
                    (9.2, 0),
                    (9.2, -3.2, 9.0, -5.2),
                    (7.8, -7.0, 6.8, -8.8),
                    (4.6, -11.4, 5.2, -15.8),
                    (8.2, -19.6, 11.8, -15.8),
                ),
            ):
                forme = trace(*membre)
                remplir(
                    forme,
                    degrade(
                        0, -18, 0, 0, rgba(blanc, 0), creme, brun, "#5E3240", "#2E1828"
                    ),
                )
            for px in (-8.4, 10.0, -5.3, 7.1):
                remplir(rect(px - 0.85, -2.0, 1.6, 0.7), "#FFF6EE")
                remplir(
                    trace(
                        (px - 0.9, -0.7),
                        (px + 0.8, -0.7),
                        (px + 0.9, 0.4),
                        (px - 1.2, 0.4),
                    ),
                    "#1A0E18",
                )
            # Tête
            remplir(
                trace(
                    (-10.0, -28.6),
                    (-7.0, -31.0, -5.4, -29.2),
                    (-6.4, -27.4, -9.4, -27.2),
                ),
                degrade(-10, 0, -5, 0, "#F2B8A8", creme),
            )
            for dx, tons in (
                (1.0, ("#4E3040", "#7E5A62")),
                (0, ("#2E1A28", "#6E4A52", "#2E1A28")),
            ):
                axe = lisser(
                    [
                        (-10.6 + dx, -29.0),
                        (-8.4 + dx, -36.4),
                        (-4.6 + 1.5 * dx, -43.6),
                        (0.6 + 2.2 * dx, -50.0),
                    ],
                    12,
                )
                remplir(
                    ruban(axe, (1.35, 1.05, 0.7, 0.12)),
                    degrade(-10, -29, 0, -50, *tons),
                )
                for px, py in axe[2:20]:
                    ligne(
                        px - 0.5,
                        py - 0.1,
                        px + 0.5,
                        py + 0.24,
                        rgba("#E2BEB4", 120),
                        0.14,
                    )
            tete = trace(
                (-8.4, -28.4),
                (-9.6, -30.4, -12.4, -29.8),
                (-14.6, -28.8, -16.4, -25.0),
                (-18.0, -22.6, -17.6, -21.4),
                (-16.8, -20.4, -15.2, -21.0),
                (-12.6, -22.6, -10.2, -24.0),
                (-7.6, -25.6, -8.4, -28.4),
            )
            remplir(tete, degrade(-17, -29, -9, -22, blanc, creme, "#E2C8CC"))
            with decoupe(tete):
                remplir(
                    trace(
                        (-12.8, -30.4), (-10.8, -30.4), (-11.0, -28.6), (-12.6, -28.2)
                    ),
                    brun,
                )
                remplir(
                    trace(
                        (-14.6, -27.4),
                        (-16.6, -23.6),
                        (-14.8, -22.4),
                        (-12.4, -25.2),
                        (-12.9, -27.0),
                    ),
                    brun,
                )
                remplir(
                    trace(
                        (-12.2, -27.4), (-10.6, -27.4), (-10.8, -22.6), (-12.8, -22.2)
                    ),
                    brun,
                )
            remplir(
                trace(
                    (-17.6, -21.8),
                    (-17.2, -23.0, -16.0, -22.6),
                    (-15.8, -21.2, -16.6, -20.8),
                    (-17.6, -20.8, -17.6, -21.8),
                ),
                "#2E1828",
            )
            oeil(-12.0, -27.2, 0.72, "#3A1C1E", "#FFF2E9")
            remplir(
                trace(
                    (-9.4, -28.0),
                    (-5.6, -30.2, -3.2, -28.2),
                    (-5.4, -25.6, -9.0, -26.6),
                ),
                degrade(0, -30, 0, -26, blanc, "#E2B4B4"),
            )

    def iris(x, y, e):
        """Iris nigricans, fleur nationale."""
        with repere(x, y, e):
            for a, l in (
                (-112, 15),
                (-68, 14),
                (-100, 19),
                (-78, 18),
                (-128, 11),
                (-54, 10.6),
            ):
                feuille(0, 0, a, l, 0.95, "#3E8E6E", "#B4E2A8")
            courbe(0, 0, 0.4, -9, 0, -17.6, "#5EAE7E", 0.85)
            halo(0, -22, 10, 9, "#C48EFF", 90)

            def petale(a, l, w, c1, c2, veines="#B48EDA"):
                with repere(0, -18.6, 1, a):
                    forme = trace(
                        (0, 0.6),
                        (-w * 1.3, -l * 0.34, -w * 0.9, -l * 0.8),
                        (-w * 0.5, -l * 1.1, 0, -l),
                        (w * 0.5, -l * 1.1, w * 0.9, -l * 0.8),
                        (w * 1.3, -l * 0.34, 0, 0.6),
                    )
                    remplir(forme, degrade(0, -l, 0, 0, c1, c2))
                    trait(forme, rgba("#C4A0F2", 200), 0.22)
                    for k in (-2, -1, 0, 1, 2):
                        courbe(
                            0,
                            0,
                            w * 0.42 * k,
                            -l * 0.4,
                            w * 0.3 * k,
                            -l * 0.88,
                            rgba(veines, 120),
                            0.13,
                        )

            petale(-22, 9.4, 3.2, "#4E3272", "#2A1A44")
            petale(22, 9.4, 3.2, "#46306E", "#24163E")
            petale(0, 9.8, 3.2, "#6A4A96", "#2E1E4E")
            petale(118, 7.6, 3.0, "#3E2860", "#1A1030")
            petale(-118, 7.6, 3.0, "#3E2860", "#1A1030")
            petale(180, 8.2, 3.5, "#2E1C4A", "#160C26")
            for k in range(9):  # barbe et signal noir
                ligne(
                    -0.5 + 0.12 * k,
                    -18.2,
                    -0.8 + 0.2 * k,
                    -14.6,
                    "#FFC44E" if k % 2 else "#0E0818",
                    0.26,
                )
            remplir(
                trace((1.0, -7.0), (4.4, -9.6, 5.0, -14.6), (3.0, -13.6, 2.2, -10.4)),
                degrade(0, -14, 0, -7, "#3E2860", "#5EAE7E"),
            )

    def roselin(x, y, e):
        """Roselin du Sinaï, oiseau national, au plumage rose vif."""
        with repere(x, y, e):
            for k in range(4):
                plume(
                    5.0,
                    -3.6,
                    22 + 6 * k,
                    6.0,
                    0.95,
                    ("#6E4A5E", "#8E6272")[k % 2],
                    "#F2C8C4",
                )
            for px in (-0.4, 1.4):
                ligne(px, -1.6, px - 0.2, 0.4, "#5E3A46", 0.36)
            corps = trace(
                (-4.6, -9.6),
                (-1.6, -9.6, 1.6, -7.2),
                (5.6, -5.6, 6.0, -3.2),
                (3.6, -0.6, 0.2, -1.0),
                (-4.4, -1.4, -5.2, -5.6),
            )
            remplir(corps, degrade(0, -9, 0, -1, "#FF7E96", "#F2507A", "#FFB4B8"))
            ovale(
                -4.0, -9.0, 2.7, 2.5, degrade(0, -11.5, 0, -6.5, "#FF6E86", "#D2305E")
            )
            halo(-3.6, -10.8, 1.5, 0.6, "#FFFFFF", 150)
            remplir(trace((-6.2, -9.6), (-8.2, -8.6), (-6.2, -7.8)), "#F2D2B8")
            for k in range(6):
                plume(
                    0.2 + 0.4 * k,
                    -7.0 + 0.3 * k,
                    24 + 5 * k,
                    6.0 - 0.4 * k,
                    0.95,
                    ("#8E6272", "#B8808A")[k % 2],
                    "#F6D2CE",
                )
            oeil(-4.6, -9.3, 0.5, "#1A0E18", "#FFC4C8")

    def rochers():
        alea = random.Random(9)
        for x, y, rx, ry in (
            (20.6, 94.4, 5.4, 3.8),
            (1, 95, 6, 4.0),
            (97.6, 94.6, 6.4, 3.8),
            (13, 96, 5, 2.4),
        ):
            rocher(x, y, rx, ry, "#F2946E", "#9E4456", "#4E1E46", alea)

    def frise():
        """Broderie bédouine au point de croix : cyprès et étoiles à huit rais."""
        remplir(rect(-1, 94.6, 102, 7), "#1A1220")
        remplir(rect(-1, 94.6, 102, 0.4), "#F2B45E")
        motif = (
            "...1......2.2..",
            "..111....2.2.2.",
            ".11111....222..",
            "..111....22322.",
            ".11111....222..",
            "...1.....2.2.2.",
            "...1......2.2..",
        )
        teintes = {"1": "#E2323E", "2": "#FFB43E", "3": "#FFFFFF"}
        p = 0.68
        for i in range(150):
            for j in range(7):
                car = motif[j][i % 15]
                if car != ".":
                    remplir(
                        rect(-1 + p * i, 95.2 + p * j, p * 0.86, p * 0.86), teintes[car]
                    )

    # 1.5 -- Drapeau -----------------------------------------------------------

    def drapeau():
        l, h = 22.0, 11.0
        with cadre_drapeau(l, h):
            for k, c in enumerate(("#1A1614", "#FFFFFF", "#007A3D")):
                painter.fillRect(QRectF(0, k * h / 3, l, h / 3 + 0.05), QColor(c))
            remplir(trace((0, 0), (l / 2, h / 2), (0, h)), "#CE1126")
            remplir(etoile(l * 0.1557, h / 2, h * 0.095, 0.46, 7), "#FFFFFF")

    # 1.6 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        wadi_rum()
        sable()
        tente(62.4, 69.4, 0.42)
        falaise()
        khazneh(29.0, 81.0, 1.24)
        lanternes()
        bedouin(55.4, 91.8, 0.86)
        oryx(82.4, 92.8, 0.92)
        rochers()
        iris(7.6, 94.6, 0.92)
        roselin(21.0, 91.4, 0.74)
        frise()
        assombrir_bords("#0E0A36", 90)
        drapeau()
    finally:
        painter.restore()
