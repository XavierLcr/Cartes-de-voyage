################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.202 – Saint-Marin                                                        #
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


def draw_san_marino_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    Lumière du soir sur Saint-Marin : les trois tours — Guaita, Cesta et Montale —
    couronnent les falaises du mont Titano, au-dessus des toits de la vieille ville,
    des collines du Montefeltro et de l'Adriatique. Devant le Palazzo Pubblico
    veille un garde en vert et rouge ; un arbalétrier et un lanceur de drapeau
    rejouent la fête du 3 septembre, près d'un faucon pèlerin et de cyclamens.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (78.0, 24.0)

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

    def volee(liste, couleur):
        """Oiseaux au loin, en simple trait d'ailes."""
        for x, y, e in liste:
            remplir(
                trace(
                    (x - 1.7 * e, y - 0.5 * e),
                    (x - 0.8 * e, y - 1.1 * e, x, y + 0.1 * e),
                    (x + 0.8 * e, y - 1.1 * e, x + 1.7 * e, y - 0.5 * e),
                    (x + 0.7 * e, y - 0.65 * e, x, y + 0.5 * e),
                    (x - 0.7 * e, y - 0.65 * e, x - 1.7 * e, y - 0.5 * e),
                ),
                couleur,
            )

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

    # 1.2 -- Ciel, Adriatique et collines --------------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 60),
            degrade(0, 0, 0, 54, "#2E5EC0", "#5EAEE6", "#BEE2EE", "#FFEBC0", "#FFCB9A"),
        )
        halo(*SOLEIL, 48, 32, "#FFF6BC", 235)
        rayons(*SOLEIL, 36, 122, "#FFFDE0", 52)
        ovale(*SOLEIL, 5.8, 5.8, "#FFFEEE")
        alea = random.Random(301)
        for x, y, l, h in (
            (62, 9, 11, 2.8),
            (95, 13, 9, 2.4),
            (6, 27, 8, 2.0),
            (92, 38, 9, 1.9),
        ):
            nuage(x, y, l, h, "#FFFFFF", "#FFEFD2", "#8EBCDE", alea, 30)

    def horizon():
        alea = random.Random(463)
        remplir(rect(40, 47.6, 62, 5), degrade(0, 47.6, 0, 52, "#8ED2E6", "#4EA2CE"))
        reflets(SOLEIL[0], 48, 51.6, ("#FFFFFF", "#FFF2C0"), alea, 40, 1.6)
        remplir(
            trace(
                (40, 56),
                (40, 51.4),
                (56, 50.6, 72, 51.8),
                (88, 50.4, 102, 51.6),
                (102, 58),
            ),
            degrade(0, 50, 0, 57, "#B8D8B4", "#A2CE8E"),
        )
        halo(74, 52, 34, 2.4, "#FFF4D2", 170)

    def parcelle(points, c1, c2, sillons, graine):
        """Champ vallonné aux sillons parallèles."""
        alea = random.Random(graine)
        forme = trace(*points)
        boite = forme.boundingRect()
        remplir(forme, degrade(0, boite.top(), 0, boite.bottom(), c1, c2))
        with decoupe(forme):
            for k in range(sillons):
                x = boite.left() - 6 + (boite.width() + 12) * k / sillons
                courbe(
                    x,
                    boite.bottom() + 1,
                    x + 3,
                    boite.center().y(),
                    x + 8 + alea.uniform(-0.4, 0.4),
                    boite.top() - 1,
                    rgba(mix(c2, "#3E5E2E", 0.4), 120),
                    0.3,
                )

    def collines():
        alea = random.Random(61)
        parcelle(
            ((38, 64), (44, 56), (58, 52.6, 72, 55.4), (74, 64)),
            "#D9DE7E",
            "#8EBE5E",
            20,
            1,
        )
        parcelle(
            ((70, 66), (71, 55.4), (84, 52.4, 102, 54.6), (102, 66)),
            "#F6DC8E",
            "#D9AE5A",
            22,
            2,
        )
        parcelle(
            ((40, 78), (44, 60.4), (60, 57.6, 76, 61.6), (84, 70, 82, 78)),
            "#A8D66A",
            "#5EA452",
            24,
            3,
        )
        parcelle(
            ((72, 78), (76, 61.4), (88, 57.8, 102, 59.6), (102, 78)),
            "#CFE07A",
            "#7EB452",
            20,
            4,
        )
        for x, y, h in (
            (53, 57.2, 3.2),
            (55, 57.6, 3.8),
            (57.2, 57.4, 3.0),
            (79, 58.4, 3.6),
            (81, 58.2, 4.2),
            (83, 58.4, 3.4),
            (96, 57.4, 3.4),
            (98, 57.6, 4.0),
            (66, 60.6, 3.8),
            (68, 60.8, 3.2),
            (92, 65.0, 4.6),
            (94.4, 65.4, 5.4),
            (74.4, 66.4, 4.6),
        ):
            remplir(
                trace(
                    (x - 0.6, y),
                    (x - 0.8, y - h * 0.5, x, y - h),
                    (x + 0.8, y - h * 0.5, x + 0.6, y),
                ),
                degrade(x - 0.6, 0, x + 0.6, 0, "#6EAE5E", "#1E5E46"),
            )
        for x, y in ((62, 56.6), (88.6, 57.2), (71.4, 64.6)):  # fermes
            remplir(rect(x - 1.4, y - 1.5, 2.8, 1.6), "#FFF2D9")
            remplir(
                trace(
                    (x - 1.7, y - 1.4),
                    (x - 1.0, y - 2.4),
                    (x + 1.0, y - 2.4),
                    (x + 1.7, y - 1.4),
                ),
                "#D2704E",
            )
        for _ in range(nombre(60)):
            x, y = alea.uniform(46, 100), alea.uniform(62, 74)
            ovale(x, y, 0.62, 0.52, alea.choice(("#3E8E4E", "#8EC85E", "#2E6E46")))

    # 1.3 -- Mont Titano et ses trois tours ------------------------------------

    def titano():
        alea = random.Random(739)
        roc = trace(
            (-2, 84),
            (-2, 49),
            (4, 46.0),
            (9, 42.4),
            (14, 41.4),
            (22, 41.0),
            (25, 43.0),
            (28.4, 44.8),
            (33, 41.0),
            (36, 36.4),
            (40, 35.4),
            (46, 35.8),
            (48.4, 40),
            (52, 45.4),
            (56, 47.6),
            (60, 46.4),
            (65, 46.8),
            (66.4, 52),
            (65.4, 58),
            (67.4, 64),
            (66, 71),
            (68, 84),
        )
        remplir(roc, degrade(0, 36, 0, 82, "#FFF2D4", "#E2C49E", "#B0927E", "#7E6A6E"))
        with decoupe(roc):
            for _ in range(nombre(75)):  # pans de calcaire
                x, y = alea.uniform(-2, 67), alea.uniform(36, 76)
                l, h = alea.uniform(1.0, 3.4), alea.uniform(3.0, 8.5)
                c = alea.choice(("#FFFBEC", "#8E7276", "#C8A68A", "#6E5A66", "#F6DEB4"))
                remplir(
                    trace(
                        (x, y),
                        (x + l, y + h * 0.16),
                        (x + l * 0.8, y + h),
                        (x - l * 0.3, y + h * 0.84),
                    ),
                    rgba(c, 120),
                )
            for _ in range(nombre(40)):
                x, y = alea.uniform(-1, 66), alea.uniform(42, 74)
                courbe(
                    x,
                    y,
                    x + alea.uniform(-0.8, 0.8),
                    y + 2.6,
                    x + alea.uniform(-1, 1),
                    y + alea.uniform(4, 7),
                    rgba("#5E4A5A", 150),
                    0.34,
                )
            for _ in range(nombre(70)):  # buissons accrochés
                x, y = alea.uniform(-1, 67), alea.uniform(46, 78)
                r = alea.uniform(0.7, 1.7)
                ovale(x, y, r, r * 0.66, alea.choice(("#4E8E4E", "#2E6E46", "#7EB05A")))
                ovale(x - 0.3 * r, y - 0.24 * r, r * 0.5, r * 0.3, "#A8D26E")

    def pan(x1, x2, haut, bas, consoles=True, n=2):
        """Mur ou tour crénelée, avec mâchicoulis."""
        clair, moyen, sombre = "#FFF6E0", "#E6CDA8", "#A88E86"
        alea = random.Random(int(31 * x1 + haut))
        l = x2 - x1
        mur = rect(x1, haut, l, bas - haut)
        remplir(mur, degrade(x1, 0, x2, 0, clair, moyen, sombre))
        with decoupe(mur):
            for _ in range(nombre(int(l * (bas - haut) * 1.3))):
                remplir(
                    rect(
                        alea.uniform(x1, x2),
                        alea.uniform(haut, bas),
                        alea.uniform(0.5, 1.0),
                        0.32,
                    ),
                    rgba(alea.choice(("#FFFFFF", "#8E7270", "#C8A282")), 120),
                )
        d = 0.42 if consoles else 0
        if consoles:
            remplir(
                rect(x1 - d, haut - 1.0, l + 2 * d, 1.3),
                degrade(x1, 0, x2, 0, clair, moyen, sombre),
            )
            k = max(3, int(l / 0.8))
            for i in range(k):
                px = x1 - d + (l + 2 * d) * (i + 0.5) / k
                remplir(
                    trace(
                        (px - 0.2, haut + 0.3), (px, haut - 0.2, px + 0.2, haut + 0.3)
                    ),
                    "#5E4A58",
                )
        m = max(3, round((l + 2 * d) / 1.15))
        pas = (l + 2 * d) / m
        y = haut - (1.0 if consoles else 0)
        for i in range(m):  # merlons
            remplir(
                rect(x1 - d + pas * i + pas * 0.16, y - 0.95, pas * 0.6, 1.0),
                degrade(x1, 0, x2, 0, clair, moyen, sombre),
            )
        for i in range(n):
            px = x1 + l * (i + 0.5) / n
            remplir(
                trace(
                    (px - 0.26, haut + 3.1),
                    (px - 0.26, haut + 1.9),
                    (px, haut + 1.4, px + 0.26, haut + 1.9),
                    (px + 0.26, haut + 3.1),
                ),
                "#4E3A50",
            )

    def plume_faitage(x, y, e=1.0):
        """Plume d'autruche du blason, plantée au sommet de chaque tour."""
        ligne(x, y, x, y - 3.0 * e, "#6E5A5E", 0.22)
        remplir(
            trace(
                (x - 0.1, y - 2.0 * e),
                (x - 1.0 * e, y - 4.2 * e, x + 0.3 * e, y - 5.4 * e),
                (x + 1.7 * e, y - 5.6 * e, x + 1.5 * e, y - 4.4 * e),
                (x + 0.8 * e, y - 4.7 * e, x + 0.8 * e, y - 3.8 * e),
                (x + 0.6 * e, y - 2.6 * e, x - 0.1, y - 2.0 * e),
            ),
            degrade(x - e, 0, x + 1.4 * e, 0, "#FFFFFF", "#C4D6EA"),
        )

    def tours():
        # Remparts qui courent sur la crête
        for x1, x2, h in (
            (24.0, 28.2, 42.4),
            (27.6, 32.4, 42.8),
            (31.6, 35.6, 39.4),
            (48.0, 51.2, 40.6),
            (50.6, 54.6, 43.8),
            (54.0, 59.2, 45.4),
        ):
            pan(x1, x2, h, h + 4.6, False, 1)
        # Guaita, la plus ancienne
        pan(4.6, 25.0, 38.2, 45.6, False, 6)
        pan(8.0, 21.6, 33.8, 41.6, False, 4)
        pan(18.4, 22.6, 28.4, 38.6, True, 1)
        pan(10.4, 16.0, 23.6, 38.0, True, 2)
        remplir(
            rect(11.6, 18.6, 3.2, 3.2), degrade(11.6, 0, 14.8, 0, "#FFF6E0", "#A88E86")
        )
        remplir(
            trace((12.5, 21.6), (12.5, 20.0), (13.2, 19.2, 13.9, 20.0), (13.9, 21.6)),
            "#4E3A50",
        )
        remplir(trace((11.1, 18.8), (13.2, 16.8), (15.3, 18.8)), "#C86A4E")
        remplir(
            trace((14.2, 45.6), (14.2, 43.0), (15.4, 41.6, 16.6, 43.0), (16.6, 45.6)),
            "#4E3A50",
        )
        # Cesta, au point culminant
        pan(34.4, 47.6, 32.0, 38.6, False, 4)
        pan(37.4, 43.8, 20.6, 34.6, True, 2)
        pan(43.0, 46.6, 27.4, 34.4, True, 1)
        plume_faitage(40.6, 19.0, 0.9)
        # Montale, svelte et isolée
        pan(59.4, 64.0, 33.4, 48.4, True, 1)
        plume_faitage(61.7, 31.8, 0.8)

    def bois_du_titano():
        alea = random.Random(57)
        forme = trace(
            (-2, 84),
            (-2, 58),
            (6, 55, 14, 58.6),
            (24, 57.4, 32, 62.6),
            (44, 63.2, 52, 68.4),
            (62, 70, 72, 78),
            (72, 86),
        )
        remplir(forme, degrade(0, 56, 0, 82, "#8ECB62", "#3E8E4E", "#1E5E46"))
        with decoupe(forme):
            for _ in range(nombre(230)):
                x, y = alea.uniform(-2, 70), alea.uniform(56, 82)
                r = alea.uniform(0.8, 1.6)
                courbe(
                    x - r,
                    y + 0.5 * r,
                    x,
                    y - r,
                    x + r,
                    y + 0.5 * r,
                    alea.choice(("#B4E07A", "#2E7E4A", "#5EAE56", "#1E5E46")),
                    0.56,
                )

    def vieille_ville():
        """Toits de tuiles serrés sous la Guaita."""
        alea = random.Random(1463)
        tons = ("#FFF2D9", "#F6DAB4", "#FFE6C4", "#F2CBA6", "#FFFAEE")
        for rang, (x1, x2, base) in enumerate(
            ((-2, 22, 60.6), (-2, 30, 64.4), (-2, 12, 68.4))
        ):
            x = x1 + 0.7 * rang
            while x < x2:
                l, h = alea.uniform(3.0, 4.6), alea.uniform(3.2, 5.0)
                b = base + 0.10 * max(0, x)
                c = alea.choice(tons)
                remplir(
                    rect(x, b - h, l, h + 1.4),
                    degrade(x, 0, x + l, 0, c, mix(c, "#8E6A8E", 0.24)),
                )
                remplir(
                    trace(
                        (x - 0.36, b - h + 0.1),
                        (x + 0.5, b - h - 1.5),
                        (x + l - 0.5, b - h - 1.5),
                        (x + l + 0.36, b - h + 0.1),
                    ),
                    degrade(0, b - h - 1.5, 0, b - h, "#F28E5E", "#C85E46"),
                )
                for k in range(3):
                    ligne(
                        x + 0.7 + k * l / 3,
                        b - h - 1.4,
                        x + 0.3 + k * l / 3,
                        b - h,
                        rgba("#8E3E32", 120),
                        0.16,
                    )
                for k in range(2):
                    px = x + l * (0.3 + 0.4 * k)
                    remplir(
                        rect(px - 0.32, b - h + 1.0, 0.64, 1.1),
                        "#5E7E8E" if alea.random() < 0.6 else "#FFD98E",
                    )
                x += l + 0.1

    # 1.4 -- Palazzo Pubblico et garde -----------------------------------------

    def palazzo(x, y, e):
        """Palais néogothique de la place de la Liberté."""
        clair, moyen, sombre = "#FFFAEC", "#F2DEBE", "#B89E92"
        with repere(x, y, e):
            halo(0, 0.4, 15, 1.4, "#2E4E32", 180)
            remplir(
                rect(-11, -17, 22, 17.2), degrade(-11, 0, 11, 0, clair, moyen, sombre)
            )
            for yy in (-4 - 0.0, -9.0):
                for k in range(11):
                    ligne(
                        -11 + 2.2 * k,
                        yy - 6.6,
                        -11 + 2.2 * k,
                        yy - 6.2,
                        rgba(sombre, 130),
                        0.2,
                    )
            for k in range(12):  # mâchicoulis et merlons
                px = -11 + 2.0 * k
                remplir(
                    trace((px - 0.6, -16.4), (px, -17.4, px + 0.6, -16.4)), "#8E726E"
                )
            remplir(
                rect(-11.8, -18.8, 23.6, 1.7),
                degrade(-11, 0, 11, 0, clair, moyen, sombre),
            )
            for k in range(11):
                remplir(
                    trace(
                        (-11.6 + 2.2 * k, -18.7),
                        (-11.6 + 2.2 * k, -20.4),
                        (-11.0 + 2.2 * k, -19.9),
                        (-10.4 + 2.2 * k, -20.4),
                        (-10.4 + 2.2 * k, -18.7),
                    ),
                    degrade(-11, 0, 11, 0, clair, moyen, sombre),
                )
            for k in range(3):  # portique en ogives
                px = -7.2 + 7.2 * k
                remplir(
                    trace(
                        (px - 2.5, 0),
                        (px - 2.5, -4.2),
                        (px - 2.2, -7.0, px, -8.0),
                        (px + 2.2, -7.0, px + 2.5, -4.2),
                        (px + 2.5, 0),
                    ),
                    degrade(0, -8, 0, 0, "#4E3448", "#8E5E5A"),
                )
                trait(
                    trace(
                        (px - 2.5, -4.2),
                        (px - 2.2, -7.0, px, -8.0),
                        (px + 2.2, -7.0, px + 2.5, -4.2),
                        ferme=False,
                    ),
                    clair,
                    0.5,
                )
                remplir(
                    trace(
                        (px - 1.9, -10.2),
                        (px - 1.9, -13.6),
                        (px, -15.8, px + 1.9, -13.6),
                        (px + 1.9, -10.2),
                    ),
                    "#5E7E9E",
                )  # triforium
                ligne(px, -14.6, px, -10.2, clair, 0.4)
                for s in (-0.95, 0.95):
                    courbe(
                        px + s - 0.9,
                        -12.8,
                        px + s,
                        -14.2,
                        px + s + 0.9,
                        -12.8,
                        clair,
                        0.3,
                    )
            remplir(rect(-2.6, -10.4, 5.2, 0.8), clair)  # balcon
            for k, c in enumerate(("#5EB6E4", "#FFFFFF", "#D2A03E", "#5EB6E4")):
                remplir(
                    trace(
                        (-5.4 + 3.4 * k, -9.4),
                        (-4.2 + 3.4 * k, -9.4),
                        (-4.2 + 3.4 * k, -8.2),
                        (-4.8 + 3.4 * k, -7.7),
                        (-5.4 + 3.4 * k, -8.2),
                    ),
                    c,
                )
            # Beffroi et horloge
            remplir(
                rect(6.0, -29.0, 5.0, 12.0), degrade(6, 0, 11, 0, clair, moyen, sombre)
            )
            ovale(8.5, -21.8, 1.75, 1.75, "#C8A24E")
            ovale(8.5, -21.8, 1.4, 1.4, "#FFFFFF")
            ligne(8.5, -21.8, 8.5, -22.9, "#2E2230", 0.24)
            ligne(8.5, -21.8, 9.3, -21.5, "#2E2230", 0.24)
            remplir(
                trace(
                    (7.4, -24.8), (7.4, -27.0), (8.5, -28.2, 9.6, -27.0), (9.6, -24.8)
                ),
                "#5E4458",
            )
            remplir(
                trace(
                    (7.9, -25.2), (8.1, -26.4), (8.5, -26.9), (8.9, -26.4), (9.1, -25.2)
                ),
                "#E2B24E",
            )
            remplir(
                rect(5.4, -30.2, 6.2, 1.4),
                degrade(5.4, 0, 11.6, 0, clair, moyen, sombre),
            )
            for k in range(4):
                remplir(
                    rect(5.5 + 1.62 * k, -31.4, 0.95, 1.3),
                    degrade(5.4, 0, 11.6, 0, clair, moyen, sombre),
                )
            ligne(8.5, -31, 8.5, -37, "#8E7A6E", 0.26)
            for k, c in enumerate(("#FFFFFF", "#5EB6E4")):
                remplir(
                    trace(
                        (8.6, -37 + 1.4 * k),
                        (10.4, -37.6 + 1.4 * k, 11.8, -36.8 + 1.4 * k),
                        (13.0, -36.2 + 1.4 * k, 14.2, -36.8 + 1.4 * k),
                        (14.2, -35.4 + 1.4 * k),
                        (13.0, -34.8 + 1.4 * k, 11.8, -35.4 + 1.4 * k),
                        (10.4, -36.2 + 1.4 * k, 8.6, -35.6 + 1.4 * k),
                    ),
                    c,
                )

    def garde(x, y, e):
        """Garde de la Rocca : tunique verte, pantalon rouge, shako à plumet."""
        peau = "#F2BE94"
        with repere(x, y, e):
            halo(0, 0.2, 3.6, 0.6, "#2E4E32", 190)
            for s in (-1, 1):
                remplir(
                    trace(
                        (0.1 * s, -8.6),
                        (2.0 * s, -8.6),
                        (1.9 * s, -0.9),
                        (0.4 * s, -0.9),
                    ),
                    degrade(-2, 0, 2, 0, "#E2404A", "#A81E36"),
                )
                ligne(1.7 * s, -8.4, 1.7 * s, -1.0, "#FFF2D9", 0.24)
                remplir(
                    trace(
                        (0.2 * s, -1.2), (1.9 * s, -1.2), (2.3 * s, 0.3), (0.2 * s, 0.3)
                    ),
                    "#1E161E",
                )
            remplir(
                trace(
                    (-2.5, -15.8),
                    (0, -16.8, 2.5, -15.8),
                    (2.6, -11, 2.8, -7.4),
                    (0, -6.8, -2.8, -7.4),
                    (-2.6, -11, -2.5, -15.8),
                ),
                degrade(-2.6, 0, 2.6, 0, "#3EA25E", "#1E7246", "#0E4A36"),
            )
            for k in range(4):
                ovale(0, -14.8 + 1.5 * k, 0.22, 0.22, "#FFD86E")
            ligne(-2.3, -15.6, 2.4, -9.4, "#FFFFFF", 0.52)
            remplir(rect(-2.6, -9.8, 5.2, 0.8), "#FFFFFF")
            for s in (-1, 1):
                ovale(2.7 * s, -15.6, 0.95, 0.5, "#E2404A")
                remplir(
                    ruban(
                        lisser(
                            [(2.6 * s, -15.2), (3.4 * s, -12.0), (2.9 * s, -9.0)], 7
                        ),
                        (1.5, 1.3, 1.0),
                    ),
                    "#1E7246",
                )
                ovale(2.9 * s, -8.6, 0.58, 0.6, "#FFFFFF")
            ligne(3.4, 0.2, 3.4, -13.4, "#6E4232", 0.5)  # fusil
            ligne(3.4, -13.4, 3.4, -17.6, "#C4CCDA", 0.26)
            ovale(0, -18.4, 1.55, 1.85, peau)
            for s in (-0.55, 0.55):
                ovale(s, -18.4, 0.2, 0.24, "#2A1A24")
            courbe(-0.5, -17.4, 0, -17.1, 0.5, -17.4, "#A84E46", 0.2)
            remplir(
                trace(
                    (-1.8, -19.2),
                    (-1.5, -22.6),
                    (1.5, -22.6),
                    (1.8, -19.2),
                    (0, -18.5, -1.8, -19.2),
                ),
                degrade(-1.6, 0, 1.6, 0, "#2E6E4E", "#123E32"),
            )
            remplir(rect(-1.9, -19.7, 3.8, 0.6), "#1A161E")
            ovale(0, -21.0, 0.6, 0.6, "#FFD86E")
            remplir(
                trace((-0.4, -22.4), (-1.0, -24.6, 0, -25.6), (1.0, -24.6, 0.4, -22.4)),
                degrade(0, -25.6, 0, -22.4, "#FFFFFF", "#E2404A"),
            )

    # 1.5 -- Fête médiévale ----------------------------------------------------

    def place():
        alea = random.Random(3)
        remplir(
            trace(
                (-2, 97),
                (-2, 78),
                (24, 74.6, 50, 76.6),
                (78, 73.6, 102, 75.6),
                (102, 97),
            ),
            degrade(0, 74, 0, 95, "#A8D66E", "#5EA84E", "#2E7244"),
        )
        sentier = trace(
            (66, 75.2),
            (90, 74.8),
            (91, 80, 84, 86),
            (76, 92, 72, 97),
            (28, 97),
            (40, 88, 58, 84),
            (66, 80, 66, 75.2),
        )
        remplir(sentier, degrade(0, 74, 0, 95, "#FFF2D9", "#E6CBA6", "#C49E86"))
        with decoupe(sentier):
            for _ in range(nombre(120)):
                x, y = alea.uniform(26, 92), alea.uniform(75, 95)
                t = 0.4 + (y - 74) / 24
                ovale(
                    x,
                    y,
                    1.3 * t,
                    0.46 * t,
                    rgba(alea.choice(("#FFFFFF", "#A8826E", "#D9B490")), 150),
                )
        herbes(
            210,
            (-1, 79, 101, 95),
            2.2,
            ("#D9F08E", "#3E8E46", "#7EC25A", "#1E6244"),
            alea,
            0.5,
        )

    def arbaletrier(x, y, e):
        """Arbalétrier épaulant la grande arbalète sammarinaise."""
        peau, bleu, blanc = "#F2BE94", "#3E8ECE", "#FFFFFF"
        with repere(x, y, e):
            halo(0, 0.3, 6.2, 0.9, "#1E4E32", 200)
            for pts, c in (
                ([(-0.9, -11.6), (-3.0, -6.4), (-3.6, -0.8)], bleu),
                ([(0.9, -11.6), (2.8, -6.0), (3.2, -0.8)], blanc),
            ):
                axe = lisser(pts, 9)
                ovale(pts[0][0], pts[0][1], 1.35, 1.3, c)
                remplir(
                    ruban(axe, (2.6, 2.1, 1.5)),
                    degrade(0, -12, 0, 0, c, mix(c, "#4E4A7E", 0.36)),
                )
                px, py = pts[2]
                remplir(
                    trace(
                        (px - 0.9, py - 0.8),
                        (px + 0.9, py - 0.8),
                        (px + 2.6, py + 0.8),
                        (px - 0.9, py + 1.0),
                    ),
                    "#8E4E36",
                )
            # Tunique mi-partie
            gauche = trace(
                (-2.8, -20.4),
                (0, -21.4),
                (0, -9.4),
                (-2.4, -8.6, -4.2, -9.4),
                (-3.2, -14, -2.8, -20.4),
            )
            droite = trace(
                (2.8, -20.4),
                (0, -21.4),
                (0, -9.4),
                (2.4, -8.6, 4.2, -9.4),
                (3.2, -14, 2.8, -20.4),
            )
            remplir(gauche, degrade(-4, 0, 0, 0, "#FFFFFF", "#DCE6F4"))
            remplir(droite, degrade(0, 0, 4, 0, "#5EB6E4", "#2E72B4"))
            for k in range(5):
                remplir(
                    trace(
                        (-4.1 + 1.66 * k, -9.5),
                        (-2.5 + 1.66 * k, -9.5),
                        (-3.3 + 1.66 * k, -7.8),
                    ),
                    (blanc, bleu)[k > 2],
                )
            for j, (a, b) in enumerate(
                ((-1.7, -16.4), (1.7, -16.4))
            ):  # petites tours brodées
                c = (bleu, blanc)[j]
                remplir(rect(a - 0.5, b - 1.0, 1.0, 2.2), c)
                for k in range(3):
                    remplir(rect(a - 0.62 + 0.46 * k, b - 1.5, 0.32, 0.6), c)
            remplir(rect(-3.1, -12.8, 6.2, 0.9), "#7E4632")
            ovale(0, -12.35, 0.62, 0.55, "#FFD25E")
            remplir(rect(-0.7, -22.4, 1.4, 1.6), "#D99E78")
            # Arbalète tenue devant soi, pointée vers la droite
            with repere(3.4, -19.0, 1, -27):
                remplir(
                    trace(
                        (-5.4, -0.2), (9.6, -0.7), (9.8, 0.6), (-1.6, 1.0), (-5.6, 1.9)
                    ),
                    degrade(0, -0.7, 0, 1.4, "#D99A5E", "#7E4632"),
                )
                for a, b in ((-0.36, 6.4), (6.4, -0.36)):
                    ligne(-0.4, -0.5, 8.9, -0.62, "#FFE2B0", 0.12)
                for c, w in (
                    ("#4E4A5E", 0.95),
                    ("#C4CCDA", 0.27),
                ):  # arc d'acier vu en perspective
                    trait(
                        trace(
                            (3.6, -4.8),
                            (8.2, -4.6, 9.2, -0.4),
                            (10.6, 2.4, 8.4, 3.8),
                            ferme=False,
                        ),
                        c,
                        w,
                    )
                ligne(3.6, -4.8, 1.6, -0.5, "#FFF9E9", 0.22)
                ligne(8.4, 3.8, 1.6, -0.3, "#FFF9E9", 0.22)
                ligne(1.4, -0.9, 11.4, -1.1, "#F6EAD2", 0.34)
                remplir(trace((11.2, -1.6), (13.2, -1.1), (11.2, -0.6)), "#8E96AA")
                ligne(2.4, 0.8, 3.0, 2.8, "#4E4A5E", 0.4)
            for pts, c in (
                ([(-2.4, -19.6), (-1.6, -16.6), (3.0, -17.4)], blanc),
                ([(2.4, -19.6), (5.2, -17.2), (7.6, -20.0)], bleu),
            ):
                remplir(
                    ruban(lisser(pts, 8), (2.6, 2.1, 1.3)),
                    degrade(0, -20, 0, -16, c, mix(c, "#4E4A7E", 0.3)),
                )
                ovale(*pts[2], 0.75, 0.7, peau)
            # Tête, chaperon et plume
            ovale(-0.1, -24.6, 2.2, 2.2, "#7E4632")
            ovale(0.25, -24.4, 1.85, 2.1, peau)
            ovale(0.95, -24.7, 0.24, 0.3, "#2A1A24")
            ovale(-0.35, -24.7, 0.24, 0.3, "#2A1A24")
            courbe(-0.2, -23.3, 0.4, -22.9, 1.0, -23.4, "#A84E46", 0.24)
            courbe(0.35, -24.4, 0.75, -23.9, 0.3, -23.8, "#D99E78", 0.2)
            remplir(
                trace(
                    (-2.9, -25.4),
                    (-3.2, -28.2, 0, -28.2),
                    (3.6, -28.2, 3.0, -25.5),
                    (0, -26.4, -2.9, -25.4),
                ),
                degrade(-3, 0, 3, 0, "#5EB6E4", "#2E72B4"),
            )
            remplir(
                trace(
                    (-2.9, -25.2),
                    (0, -26.3, 3.0, -25.3),
                    (3.2, -26.2),
                    (0, -27.2, -3.1, -26.1),
                ),
                "#FFFFFF",
            )
            plume(-1.8, -26.9, -146, 6.4, 1.6, "#FFFFFF", "#8EBADE")

    def alfiere(x, y, e):
        """Lanceur de drapeau, étendard blanc et azur au vent."""
        peau, bleu, blanc = "#E2AA80", "#5EB6E4", "#FFFFFF"
        with repere(x, y, e):
            halo(0, 0.3, 5.6, 0.8, "#1E4E32", 200)
            # Étendard ondoyant
            ligne(-2.9, -17.2, -10.6, -33.6, "#8E5E3E", 0.52)
            ovale(-10.8, -34.0, 0.6, 0.6, "#FFD25E")
            drap = trace(
                (-10.4, -33.2),
                (-5.4, -38.0, 0.6, -35.6),
                (5.6, -33.4, 10.4, -36.6),
                (12.8, -30.6, 11.0, -25.4),
                (6.4, -23.0, 1.8, -25.2),
                (-2.6, -27.0, -5.6, -22.8),
                (-8.0, -27.6, -10.4, -33.2),
            )
            remplir(drap, blanc)
            with decoupe(drap):
                remplir(
                    trace(
                        (-9.0, -28.6),
                        (-3.6, -33.0, 1.6, -30.4),
                        (6.4, -28.4, 13, -31.4),
                        (13, -20),
                        (-9, -20),
                    ),
                    bleu,
                )
                for a, b in ((-4.6, -35), (1.4, -35), (6.4, -34)):
                    courbe(
                        a, b, a + 1.6, b + 5, a + 0.2, b + 11, rgba("#2E5E9E", 90), 0.9
                    )
                    courbe(
                        a + 1.8,
                        b,
                        a + 3.4,
                        b + 5,
                        a + 2.0,
                        b + 11,
                        rgba("#FFFFFF", 120),
                        0.6,
                    )
                for k in range(3):  # trois tours de l'emblème
                    px, py = -0.6 + 2.0 * k, -29.8 - 0.4 * (k == 1)
                    remplir(rect(px - 0.55, py - 1.7, 1.1, 2.4), "#FFE2A0")
                    for j in range(3):
                        remplir(
                            rect(px - 0.7 + 0.52 * j, py - 2.3, 0.34, 0.7), "#FFE2A0"
                        )
            for pts, c in (
                ([(-0.8, -10.4), (-2.6, -5.8), (-3.8, -0.8)], blanc),
                ([(0.8, -10.4), (2.8, -6.0), (2.0, -0.8)], bleu),
            ):
                ovale(pts[0][0], pts[0][1], 1.25, 1.2, c)
                remplir(
                    ruban(lisser(pts, 9), (2.4, 1.9, 1.4)),
                    degrade(0, -11, 0, 0, c, mix(c, "#4E4A7E", 0.36)),
                )
                px, py = pts[2]
                remplir(
                    trace(
                        (px - 0.8, py - 0.8),
                        (px + 0.8, py - 0.8),
                        (px + 2.0, py + 0.8),
                        (px - 0.9, py + 0.9),
                    ),
                    "#8E4E36",
                )
            for s, c in ((-1, bleu), (1, blanc)):
                remplir(
                    trace(
                        (0, -19.4),
                        (2.5 * s, -18.4),
                        (2.9 * s, -13, 3.7 * s, -8.8),
                        (1.8 * s, -8.0, 0, -8.8),
                    ),
                    degrade(-3, 0, 3, 0, c, mix(c, "#4E4A7E", 0.22)),
                )
            remplir(rect(-2.8, -12.2, 5.6, 0.8), "#D2A03E")
            for pts, c in (
                ([(-2.2, -17.8), (-4.0, -15.6), (-3.2, -17.8)], bleu),
                ([(2.2, -17.8), (5.0, -19.4), (6.2, -23.0)], blanc),
            ):
                remplir(
                    ruban(lisser(pts, 8), (2.4, 1.9, 1.2)),
                    degrade(0, -20, 0, -15, c, mix(c, "#4E4A7E", 0.24)),
                )
                ovale(*pts[2], 0.7, 0.66, peau)
            remplir(rect(-0.65, -20.4, 1.3, 1.6), "#C88E68")
            ovale(0, -22.4, 1.8, 2.0, peau)
            for s in (-0.65, 0.65):
                ovale(s, -22.5, 0.22, 0.28, "#2A1A24")
            remplir(
                trace((-0.7, -21.6), (0, -20.9, 0.7, -21.6), (0, -21.3, -0.7, -21.6)),
                "#FFFFFF",
            )
            remplir(
                trace(
                    (-2.2, -23.0),
                    (-2.6, -25.8, 0, -25.8),
                    (2.6, -25.8, 2.2, -23.0),
                    (0, -24.4, -2.2, -23.0),
                ),
                "#5E3A32",
            )
            remplir(
                trace(
                    (-2.6, -24.0),
                    (0, -25.0, 2.6, -24.0),
                    (3.0, -26.6, 0.4, -26.8),
                    (-2.8, -26.8, -2.6, -24.0),
                ),
                degrade(-2, 0, 2, 0, "#FFFFFF", "#C4D6EA"),
            )

    def faucon(x, y, e):
        """Faucon pèlerin des falaises du Titano."""
        ardoise, nuit, creme = "#5E769A", "#2A3450", "#FFF6E6"
        alea = random.Random(12)
        with repere(x, y, e):
            rocher(1.0, 13.6, 9.0, 4.6, "#FFF2D9", "#C4A890", "#7E6A72", alea)
            for k in range(6):
                plume(
                    4.6, 6.0, 58 + 4.6 * k, 9.4, 1.2, (nuit, ardoise)[k % 2], "#B8C8DE"
                )
            corps = trace(
                (-4.6, -9.0),
                (-7.6, -3.4, -5.6, 3.4),
                (-3.6, 8.6, 1.6, 9.2),
                (6.4, 7.6, 6.6, 1.4),
                (6.4, -6.0, 2.6, -10.0),
            )
            remplir(corps, degrade(-6, 0, 6, 0, "#FFFFFF", creme, "#D2C4C4"))
            with decoupe(corps):
                for j in range(9):
                    for i in range(7):
                        px, py = -6.4 + 1.5 * i + 0.75 * (j % 2), -4.6 + 1.5 * j
                        courbe(
                            px - 0.55,
                            py,
                            px,
                            py + 0.42,
                            px + 0.55,
                            py,
                            rgba(nuit, 215),
                            0.36,
                        )
            for k in range(10):
                plume(
                    2.4 + 0.42 * k,
                    -8.2 + 1.0 * k,
                    72 + 2.0 * k,
                    15.6 - 0.9 * k,
                    2.0,
                    (ardoise, nuit)[k % 2],
                    "#C4D2E6",
                )
            for k in range(6):
                courbe(
                    2.6 + 0.6 * k,
                    -6.4 + 1.5 * k,
                    4.6 + 0.4 * k,
                    -5.8 + 1.5 * k,
                    5.8 + 0.2 * k,
                    -4.4 + 1.5 * k,
                    "#8EA4C4",
                    0.42,
                )
            for px in (-1.6, 1.8):
                remplir(
                    trace(
                        (px - 1.4, 6.6),
                        (px + 1.4, 6.6),
                        (px + 0.5, 10.0),
                        (px - 0.5, 10.0),
                    ),
                    creme,
                )
                for s in (-1.1, 0, 1.1):
                    courbe(px, 9.8, px + 0.6 * s, 9.8, px + s, 11.2, "#F2B43E", 0.75)
            tete = trace(
                (-5.8, -9.8),
                (-7.0, -13.0, -4.6, -15.0),
                (-1.6, -17.2, 1.8, -15.0),
                (4.4, -13.0, 3.8, -9.0),
                (0.6, -7.0, -3.8, -7.4),
                (-5.6, -8.0, -5.8, -9.8),
            )
            remplir(tete, "#FFFAF0")
            with decoupe(tete):
                remplir(
                    trace(
                        (-8, -11.6),
                        (-4.6, -11.0),
                        (-4.4, -9.0, -3.6, -7.6),
                        (-2.2, -8.8, -2.0, -10.8),
                        (0.8, -11.2, 1.6, -8.8),
                        (5, -6),
                        (5, -18),
                        (-8, -18),
                    ),
                    degrade(-6, -16, 4, -7, "#7E96BA", ardoise, nuit),
                )
                halo(-2.0, -15.2, 3.4, 0.9, "#C4D4EA", 150)
            ovale(-3.0, -12.6, 1.35, 1.25, "#F2C83E")
            ovale(-3.0, -12.6, 0.98, 0.95, "#1A1218")
            ovale(-3.4, -13.0, 0.32, 0.32, "#FFFFFF")
            remplir(
                trace(
                    (-5.5, -12.9), (-7.9, -13.0, -8.4, -9.8), (-7.2, -10.8, -5.4, -10.6)
                ),
                degrade(-8.2, 0, -5.4, 0, "#2A3040", "#7E90AE"),
            )
            remplir(
                trace(
                    (-5.2, -13.2),
                    (-6.5, -13.2, -6.6, -11.9),
                    (-6.0, -11.0, -5.2, -10.6),
                ),
                "#F2C83E",
            )
            ovale(-6.0, -12.3, 0.16, 0.2, "#8E6A1E")

    def cyclamen(x, y, h, angle):
        hx, hy = x + h * math.sin(math.radians(angle)), y - h * math.cos(
            math.radians(angle)
        )
        courbe(x, y, x, y - h * 0.7, hx, hy, "#A8485E", 0.42)
        with repere(hx, hy, 0.95, angle * 0.6):
            for a, c in (
                (-42, "#E258A8"),
                (40, "#D248A0"),
                (-18, "#F27EC0"),
                (18, "#F28ECB"),
                (0, "#FFB0DC"),
            ):
                with repere(0, 0.2, 1, a):
                    remplir(
                        trace(
                            (-0.5, 0.5), (-1.5, -1.8, -0.2, -4.0), (1.3, -2.2, 0.5, 0.5)
                        ),
                        degrade(0, -4, 0, 0.5, "#FFD2EC", c, "#A82A7E"),
                    )
            ovale(0, 0.6, 0.95, 0.6, "#A82A7E")

    def cyclamens():
        alea = random.Random(26)
        for x, y in (
            (2.0, 92.4),
            (6.4, 94.0),
            (10.6, 92.8),
            (88.6, 94.0),
            (94.0, 93.4),
            (98.6, 94.2),
        ):
            remplir(
                trace(
                    (x, y + 1.2),
                    (x - 3.4, y + 0.6, x - 2.8, y - 1.4),
                    (x - 1.0, y - 3.0, x, y - 1.6),
                    (x + 1.0, y - 3.0, x + 2.8, y - 1.4),
                    (x + 3.4, y + 0.6, x, y + 1.2),
                ),
                degrade(0, y - 2, 0, y + 1, "#5EAE5E", "#1E6246"),
            )
            courbe(x - 1.8, y - 0.8, x, y - 0.2, x + 1.8, y - 0.8, "#C4E6B4", 0.3)
            for k in range(2):
                cyclamen(
                    x + alea.uniform(-1.4, 1.4),
                    y - 0.4,
                    alea.uniform(4.6, 7.8),
                    alea.uniform(-16, 16),
                )

    def frise():
        """Rameaux de laurier et de chêne du blason, autour des trois tours."""
        remplir(rect(-1, 94.4, 102, 7), "#2E72B4")
        for y in (94.4, 99.6):
            remplir(rect(-1, y, 102, 0.55), "#FFFFFF")
        for i in range(8):
            x = 1.0 + 14.0 * i
            for k, dx in enumerate((-1.7, 0, 1.7)):
                h = 3.2 if k == 1 else 2.6
                remplir(rect(x + dx - 0.55, 99.2 - h, 1.1, h), "#FFFFFF")
                for j in range(3):
                    remplir(
                        rect(x + dx - 0.75 + 0.56 * j, 98.7 - h, 0.38, 0.6), "#FFFFFF"
                    )
                remplir(rect(x + dx - 0.18, 99.6 - h, 0.36, 0.8), "#2E72B4")
            for s in (-1, 1):
                c = ("#FFE28E", "#BEE6A8")[s > 0]
                courbe(x + 3.0 * s, 98.6, x + 5.0 * s, 98.2, x + 6.9 * s, 96.0, c, 0.26)
                for k in range(4):
                    px, py = x + (3.5 + 0.95 * k) * s, 98.4 - 0.12 * k - 0.1 * k * k
                    for a in (-1, 1):
                        with repere(
                            px,
                            py,
                            1,
                            (
                                (-24 - 8 * k + 48 * a)
                                if s > 0
                                else (180 + 24 + 8 * k + 48 * a)
                            ),
                        ):
                            remplir(
                                trace((0, 0), (0.7, -0.52, 1.6, 0), (0.7, 0.52, 0, 0)),
                                c,
                            )

    # 1.6 -- Drapeau -----------------------------------------------------------

    def drapeau():
        l, h = 16.0, 12.0
        with cadre_drapeau(l, h):
            painter.fillRect(QRectF(0, 0, l, h / 2 + 0.05), QColor("#FFFFFF"))
            painter.fillRect(QRectF(0, h / 2, l, h / 2), QColor("#5EB6E4"))
            for s in (-1, 1):  # laurier et chêne
                courbe(8, 8.5, 8 + 3.1 * s, 7.8, 8 + 2.7 * s, 4.6, "#5E7E3E", 0.16)
                for k in range(6):
                    t = k / 5
                    px, py = 8 + s * (1.4 + 2.6 * t - 1.3 * t * t), 8.3 - 3.5 * t
                    for a in (-46, 34):
                        with repere(px, py, 1, -90 + s * (30 - 26 * t) + a):
                            remplir(
                                trace(
                                    (0, 0), (0.36, -0.28, 0.85, 0), (0.36, 0.28, 0, 0)
                                ),
                                "#3E7E3E",
                            )
            ecu = trace(
                (6.2, 4.7),
                (8, 4.0, 9.8, 4.7),
                (10.0, 6.8, 8, 8.1),
                (6.0, 6.8, 6.2, 4.7),
            )
            remplir(ecu, "#6EC2EA")
            with decoupe(ecu):
                remplir(
                    trace((5.8, 8.2), (6.8, 6.7, 8, 6.5), (9.2, 6.7, 10.2, 8.2)),
                    "#5EA24E",
                )
                for k, dx in enumerate((-0.95, 0, 0.95)):
                    yy = 6.9 - 0.2 * (k == 1)
                    remplir(rect(8 + dx - 0.26, yy - 1.3, 0.52, 1.5), "#FFFFFF")
                    for j in range(3):
                        remplir(
                            rect(8 + dx - 0.36 + 0.27 * j, yy - 1.55, 0.18, 0.3),
                            "#FFFFFF",
                        )
                    ligne(8 + dx, yy - 1.5, 8 + dx + 0.12, yy - 2.0, "#FFFFFF", 0.14)
            trait(ecu, "#D2A02E", 0.3)
            remplir(
                trace(
                    (6.9, 3.9),
                    (6.5, 2.7),
                    (7.3, 3.1),
                    (8, 2.4),
                    (8.7, 3.1),
                    (9.5, 2.7),
                    (9.1, 3.9),
                ),
                "#E2B23E",
            )
            courbe(6.7, 2.8, 8, 1.3, 9.3, 2.8, "#E2B23E", 0.24)
            ligne(8, 2.2, 8, 1.4, "#E2B23E", 0.2)
            ligne(7.75, 1.7, 8.25, 1.7, "#E2B23E", 0.16)
            remplir(
                trace(
                    (5.7, 8.5), (8, 9.3, 10.3, 8.5), (10.3, 9.2), (8, 10.0, 5.7, 9.2)
                ),
                "#FFFFFF",
            )
            ligne(6.7, 9.15, 9.3, 9.15, "#4E4A5E", 0.16)

    # 1.7 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        horizon()
        volee(((52, 25, 0.62), (56, 22, 0.5), (69, 31, 0.5)), "#3E5E8E")
        collines()
        titano()
        tours()
        bois_du_titano()
        vieille_ville()
        place()
        palazzo(75.6, 76.4, 0.92)
        garde(61.0, 80.4, 0.54)
        alfiere(20.0, 91.8, 0.74)
        arbaletrier(43.4, 92.4, 0.88)
        faucon(89.4, 81.0, 0.82)
        cyclamens()
        frise()
        assombrir_bords("#1E3A6E", 75)
        drapeau()
    finally:
        painter.restore()
