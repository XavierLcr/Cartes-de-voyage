################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.075 – Estonie                                                            #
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


def draw_estonia_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    Soirée d'été sur la Baltique : Tallinn, ses remparts aux toits rouges, la
    flèche de Saint-Olaf et les bulbes d'Alexandre-Nevski, une cogue hanséatique
    au large et le moulin de Saaremaa sur sa falaise de calcaire. Une hirondelle
    rustique, oiseau national, survole les bleuets, fleur nationale, où passe un
    machaon ; un loup guette. L'étoile à huit branches des tricots orne le bas.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (58.0, 33.0)
    HORIZON = 47.0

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

    def moellons(contour, zone, l, h, tons, joint, graine, alpha=255):
        """Appareil de pierres irrégulier, limité à un contour."""
        x1, y1, x2, y2 = zone
        alea = random.Random(graine)
        with decoupe(contour):
            remplir(contour, joint)
            y = y1
            while y < y2:
                ht = h * alea.uniform(0.85, 1.15)
                x = x1 - alea.random() * l
                while x < x2:
                    lg = l * alea.uniform(0.6, 1.35)
                    painter.fillRect(
                        QRectF(x + 0.05, y + 0.05, lg - 0.1, ht - 0.1),
                        rgba(alea.choice(tons), alpha),
                    )
                    x += lg
                y += ht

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

    # 1.2 -- Ciel et Baltique --------------------------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, HORIZON + 1),
            degrade(
                0, 0, 0, HORIZON, "#1F4E9E", "#5E8ACB", "#C4C0DC", "#FFD0B0", "#FFB47E"
            ),
        )
        halo(*SOLEIL, 52, 34, "#FFF0C4", 235)
        rayons(*SOLEIL, 28, 112, "#FFFFFF", 30)
        ovale(*SOLEIL, 5.0, 5.0, "#FFFFEE")
        alea = random.Random(1918)
        for x, y, l, h in (
            (37, 8, 10, 2.8),
            (62, 14, 9, 2.4),
            (90, 9, 12, 3.4),
            (74, 25, 8, 1.8),
        ):
            nuage(x, y, l, h, "#FFF6EC", "#FFD2B4", "#9A9CCB", alea, 28)

    def mer():
        alea = random.Random(3)
        remplir(
            rect(-1, HORIZON, 102, 55),
            degrade(0, HORIZON, 0, 84, "#FFD2A8", "#A9B4D4", "#4E82BC", "#28589A"),
        )
        vagues(HORIZON, 80, ("#FFF3D9", "#C9D2EC", "#2A5A9E"), alea, 280)
        reflets(
            SOLEIL[0],
            HORIZON + 0.4,
            76,
            ("#FFFFEE", "#FFEDB4", "#FFD28E"),
            alea,
            130,
            9,
        )

    def cogue(x, y, e):
        """Navire marchand de la Hanse."""
        with repere(x, y, e):
            halo(0, 1.4, 12, 1.2, "#1F3E7A", 170)
            ligne(0.4, -3, 0.4, -22, "#5E3A2E", 0.62)
            voile = trace(
                (-7.4, -18.6),
                (0.4, -19.8, 8.2, -18.6),
                (10.4, -11.4, 8.4, -5.0),
                (0.8, -7.0, -7.0, -5.0),
                (-5.0, -11.4, -7.4, -18.6),
            )
            remplir(voile, degrade(-7, 0, 9, 0, "#E9D9C4", "#FFFBEE", "#F2E2CC"))
            with decoupe(voile):
                for k in (0, 2, 4):
                    remplir(
                        trace(
                            (-7.6 + k * 3.3, -20),
                            (-4.3 + k * 3.3, -20),
                            (-3.0 + k * 3.0, -4),
                            (-6.6 + k * 3.1, -4),
                        ),
                        rgba("#C8323A", 215),
                    )
            ligne(-8.0, -18.7, 8.8, -18.7, "#5E3A2E", 0.5)
            coque = trace(
                (-10.6, -6.6),
                (-8.6, -2.6, 0, -2.4),
                (8.4, -2.6, 11.6, -7.0),
                (10.6, 0.4, 7.0, 1.8),
                (0, 2.4, -6.8, 1.8),
                (-10, 0.2, -10.6, -6.6),
            )
            remplir(coque, degrade(0, -6, 0, 2, "#B97A4E", "#7E4A38", "#3E2634"))
            with decoupe(coque):
                for k in range(4):
                    courbe(
                        -11,
                        -4.4 + k * 1.4,
                        0,
                        -1.4 + k * 1.1,
                        12,
                        -4.8 + k * 1.5,
                        rgba("#FFD9A8", 110),
                        0.18,
                    )
            for px, l in ((-9.4, 3.8), (7.6, 3.6)):  # châteaux crénelés
                remplir(rect(px - (0.8 if px < 0 else 0), -9.0, l, 3.0), "#8E5640")
                for k in range(4):
                    remplir(
                        rect(px - (0.8 if px < 0 else 0) + k * 1.0, -9.8, 0.6, 0.9),
                        "#8E5640",
                    )
            remplir(
                trace((0.4, -22), (4.4, -21.6, 5.4, -20.6), (3.4, -20.4, 0.4, -20.6)),
                "#C8323A",
            )
            for a, b in ((-10, -7), (10.6, -7.4)):
                ligne(a, b, 0.4, -20.4, rgba("#3E2A34", 190), 0.14)
            for k in range(11):
                halo(-9 + k * 1.8, 1.9, 1.6, 0.5, "#FFFFFF", 190)

    # 1.3 -- Tallinn -----------------------------------------------------------

    def tour_ronde(x, base, l, h):
        pierre = ("#8E847E", "#D9CDB9", "#F7ECD6")
        remplir(
            rect(x - l / 2, base - h, l, h + 1),
            degrade(x - l / 2, 0, x + l / 2, 0, *pierre),
        )
        alea = random.Random(int(x * 10))
        for _ in range(int(h * l * 0.5) if detail else int(h)):
            px, py = alea.uniform(x - l / 2, x + l / 2 - 0.7), alea.uniform(
                base - h, base
            )
            ligne(px, py, px + 0.7, py, rgba("#6E6262", 120), 0.12)
        remplir(
            rect(x - l / 2 - 0.36, base - h - 0.2, l + 0.72, 1.1),
            degrade(x - l / 2, 0, x + l / 2, 0, *pierre),
        )
        for k in range(3):
            remplir(
                rect(x - l * 0.34 + k * l * 0.28, base - h + 1.6, 0.42, 1.0), "#3A2E40"
            )
        remplir(
            trace(
                (x - l / 2 - 0.6, base - h),
                (x, base - h - l * 1.25),
                (x + l / 2 + 0.6, base - h),
            ),
            degrade(x - l / 2, 0, x + l / 2, 0, "#A8382E", "#E26A48", "#F7946A"),
        )
        ligne(x, base - h - l * 1.2, x, base - h - l * 1.2 - 1.4, "#3A2E40", 0.14)

    def maison(x, base, l, h, c, alea):
        remplir(
            rect(x, base - h, l, h + 1),
            degrade(
                x, 0, x + l, 0, mix(c, "#5E4A7E", 0.24), c, mix(c, "#FFFFFF", 0.24)
            ),
        )
        remplir(
            trace(
                (x - 0.2, base - h),
                (x + l / 2, base - h - l * 0.86),
                (x + l + 0.2, base - h),
            ),
            degrade(x, 0, x + l, 0, "#9A3630", "#E26A48"),
        )
        for j in range(max(1, int(h / 2.1))):
            for i in range(2):
                remplir(
                    rect(
                        x + l * (0.2 + 0.42 * i),
                        base - h + 0.7 + j * 2.0,
                        l * 0.17,
                        1.1,
                    ),
                    "#FFE49A" if alea.random() < 0.45 else "#4A5A86",
                )

    def saint_olaf(x, base):
        """Flèche médiévale de cuivre vert, longtemps la plus haute d'Europe du Nord."""
        remplir(
            rect(x - 2.9, base - 22, 5.8, 22),
            degrade(x - 3, 0, x + 3, 0, "#A89E9E", "#F2EADC", "#FFFBF0"),
        )
        remplir(
            trace(
                (x + 2.6, base),
                (x + 2.6, base - 9),
                (x + 5, base - 14),
                (x + 11, base - 14),
                (x + 12.4, base - 9),
                (x + 12.4, base),
            ),
            degrade(x + 2, 0, x + 12, 0, "#C9BCB4", "#F7EFE0"),
        )
        remplir(
            trace(
                (x + 2.4, base - 8.6),
                (x + 4.8, base - 14.6),
                (x + 11.2, base - 14.6),
                (x + 12.8, base - 8.6),
            ),
            degrade(0, base - 14, 0, base - 8, "#E26A48", "#A8382E"),
        )
        for y, h in ((-3, 4), (-9.4, 4), (-16, 4.4)):
            for d in (-1.1, 1.1):
                remplir(
                    trace(
                        (x + d - 0.52, base + y),
                        (x + d - 0.52, base + y - h + 1),
                        (x + d, base + y - h),
                        (x + d + 0.52, base + y - h + 1),
                        (x + d + 0.52, base + y),
                    ),
                    "#4A4260",
                )
        remplir(rect(x - 3.2, base - 22.4, 6.4, 0.8), "#FFFFFF")
        cuivre = degrade(x - 2.8, 0, x + 2.8, 0, "#2F6E6E", "#7ECBB0", "#4E9E90")
        for s in (-1, 1):
            remplir(
                trace(
                    (x + s * 2.6 - 0.5, base - 22),
                    (x + s * 2.6, base - 27),
                    (x + s * 2.6 + 0.5, base - 22),
                ),
                cuivre,
            )
        remplir(
            trace(
                (x - 2.8, base - 22),
                (x - 1.0, base - 29, x, base - 44),
                (x + 1.0, base - 29, x + 2.8, base - 22),
            ),
            cuivre,
        )
        ligne(x, base - 43.6, x, base - 46.6, "#FFE08A", 0.24)
        ovale(x, base - 44.6, 0.34, 0.34, "#FFE08A")

    def nevski(x, base):
        """Cathédrale Alexandre-Nevski et ses cinq bulbes."""
        for px, h, r in ((x - 4.4, 10.4, 1.7), (x + 4.4, 10.4, 1.7), (x, 13.4, 2.7)):
            remplir(
                rect(px - r * 0.8, base - h, r * 1.6, h),
                degrade(px - r, 0, px + r, 0, "#C9A09A", "#FFE4D0", "#FFF6EA"),
            )
            for d in (-0.4, 0.4):
                remplir(rect(px + d * r - 0.2, base - h + 0.6, 0.4, 1.7), "#5E3E56")
            bulbe = trace(
                (px - r * 0.86, base - h),
                (px - r * 1.5, base - h - r * 1.3, px - r * 0.3, base - h - r * 2.1),
                (px, base - h - r * 2.9),
                (px + r * 0.3, base - h - r * 2.1),
                (px + r * 1.5, base - h - r * 1.3, px + r * 0.86, base - h),
            )
            remplir(
                bulbe, degrade(px - r, 0, px + r, 0, "#1E1A2A", "#6E6A86", "#2E2A40")
            )
            ligne(px, base - h - r * 2.8, px, base - h - r * 2.8 - 1.9, "#FFD98A", 0.22)
            ligne(
                px - 0.5,
                base - h - r * 2.8 - 1.2,
                px + 0.5,
                base - h - r * 2.8 - 1.2,
                "#FFD98A",
                0.2,
            )
        remplir(
            rect(x - 6.4, base - 7.4, 12.8, 8),
            degrade(x - 6, 0, x + 6, 0, "#D2A8A0", "#FFE4D0", "#FFF3E4"),
        )
        for k in range(4):
            px = x - 4.6 + k * 3.1
            remplir(
                trace(
                    (px - 0.8, base),
                    (px - 0.8, base - 4.4),
                    (px, base - 5.6, px + 0.8, base - 4.4),
                    (px + 0.8, base),
                ),
                "#FFFFFF",
            )
            remplir(
                trace(
                    (px - 0.5, base),
                    (px - 0.5, base - 4.2),
                    (px, base - 5.0, px + 0.5, base - 4.2),
                    (px + 0.5, base),
                ),
                "#7E4A5A",
            )

    def tallinn():
        alea = random.Random(1248)
        colline = trace(
            (-2, 47), (10, 42.4, 22, 43), (34, 44, 42, 52), (46, 58, 48, 64), (-2, 64)
        )
        remplir(colline, degrade(0, 43, 0, 62, "#8EB46A", "#4E8A56", "#2E6450"))
        nevski(6.4, 44)
        x = 13.6
        while x < 31:
            l = alea.uniform(2.4, 3.4)
            maison(
                x,
                47,
                l,
                alea.uniform(2.6, 5.0),
                alea.choice(
                    ("#FFE4B4", "#F2B0A0", "#C4D9C9", "#FFF3DC", "#F7CC8E", "#D2C4E4")
                ),
                alea,
            )
            x += l + 0.1
        saint_olaf(33, 55)
        for i in range(17):
            feuillu(
                -1 + i * 2.7,
                49.8 + 0.42 * max(0, i - 8) + alea.uniform(-0.4, 0.4),
                2.0,
                1.5,
                "#2E6A4E",
                "#5E9A54",
                "#C2D67E",
                alea,
                0.6,
            )
        x = -2.0
        while x < 44:
            l = alea.uniform(2.8, 4.0)
            maison(
                x,
                57.4,
                l,
                alea.uniform(3.0, 5.6),
                alea.choice(
                    (
                        "#FFE4B4",
                        "#F2A896",
                        "#C4D9C9",
                        "#FFF3DC",
                        "#F7C67E",
                        "#CFC0E4",
                        "#F2CFC0",
                    )
                ),
                alea,
            )
            x += l + 0.1
        # Muraille et tours de la ville basse
        mur = trace((-2, 56.6), (47, 56.6), (47, 64), (-2, 64))
        moellons(
            mur,
            (-2, 56.6, 47, 64),
            1.7,
            0.8,
            ("#D9CDB9", "#C2B4A4", "#EDE2CC", "#AEA196"),
            "#7E706E",
            7,
        )
        for i in range(25):
            remplir(rect(-1.6 + i * 1.98, 55.6, 1.1, 1.2), "#EDE2CC")
        for px, l, h in (
            (3.4, 5.0, 11),
            (16, 4.4, 9.6),
            (28.4, 5.2, 11.4),
            (43.6, 5.6, 12.4),
        ):
            tour_ronde(px, 64, l, h)
        # Porte de Viru
        remplir(
            trace((20.6, 64), (20.6, 60), (22.2, 58, 23.8, 60), (23.8, 64)), "#3A2E40"
        )

    # 1.4 -- Falaise, moulin et loup -------------------------------------------

    def falaise():
        alea = random.Random(60)
        pts = [(62, 71), (66, 62.6), (73, 60), (86, 58.6), (102, 58)]
        corps = trace(
            (60, 84), (61.4, 72), (66, 62.6), (74, 60.4, 102, 58.6), (102, 86)
        )
        remplir(corps, degrade(60, 0, 100, 0, "#F7EAD0", "#D2C4B4", "#A89CA0"))
        with decoupe(corps):
            for k in range(20):  # strates de calcaire
                y = 60 + k * 1.35
                strate = lisser(
                    [
                        (58, y + 3.4),
                        (70, y + 1.4 + alea.uniform(-0.3, 0.3)),
                        (86, y + 0.4),
                        (103, y),
                    ],
                    6,
                )
                trait(
                    trace(*strate, ferme=False),
                    rgba(("#7E7280", "#FFFBEC", "#B9A490")[k % 3], 170),
                    alea.uniform(0.2, 0.7),
                )
            for _ in range(26 if detail else 12):
                x, y = alea.uniform(60, 101), alea.uniform(62, 82)
                ligne(
                    x,
                    y,
                    x + alea.uniform(-0.6, 0.2),
                    y + alea.uniform(1, 3),
                    rgba("#6E6070", 150),
                    0.24,
                )
        remplir(
            trace(*lisser(pts, 7), (102, 61), (84, 61.6, 72, 63.4), (66, 65, 63, 71)),
            degrade(0, 58, 0, 66, "#B4D46A", "#5E9A4E"),
        )
        herbes(110, (66, 58.6, 101, 62), 1.8, ("#DCE88E", "#8EBE5A", "#3E7E48"), alea)
        for x, y, rx, ry in (
            (57, 81, 4, 1.8),
            (64, 83, 5, 2.0),
            (50, 82.6, 2.4, 1.2),
        ):  # blocs erratiques
            rocher(x, y, rx, ry, "#E2D2C4", "#9A8A94", "#5A4E68", alea)
            for k in range(7):
                halo(
                    x + (k - 3) * rx * 0.34, y + ry * 0.6, rx * 0.3, 0.5, "#FFFFFF", 200
                )

    def moulin(x, base, e):
        """Moulin à pivot d'Angla."""
        with repere(x, base, e):
            halo(1, 0.4, 8, 0.9, "#2A4A3E", 170)
            remplir(
                trace((-4.2, 0.4), (-3.2, -3.8), (3.2, -3.8), (4.2, 0.4)), "#B4A8A0"
            )
            alea = random.Random(9)
            for _ in range(26):
                ovale(
                    alea.uniform(-3.6, 3.6),
                    alea.uniform(-3.4, 0.2),
                    0.62,
                    0.42,
                    alea.choice(("#D9CDBC", "#8E828A", "#C4B4A4")),
                )
            corps = trace(
                (-3.7, -4), (-3.4, -13.4), (0, -18.4), (3.4, -13.4), (3.7, -4)
            )
            remplir(corps, degrade(-3.7, 0, 3.7, 0, "#6E6270", "#B9ABA8", "#E2D6CB"))
            with decoupe(corps):
                for k in range(14):
                    ligne(
                        -3.6 + k * 0.56,
                        -3.6,
                        -3.4 + k * 0.52,
                        -18,
                        rgba("#4E4250", 130),
                        0.13,
                    )
            remplir(
                trace(
                    (-4.2, -12.8),
                    (0, -19.2),
                    (4.2, -12.8),
                    (3.4, -12.6),
                    (0, -17.8),
                    (-3.4, -12.6),
                ),
                "#54465A",
            )
            remplir(rect(-0.8, -8.0, 1.6, 4.0), "#3A2E40")
            remplir(rect(-0.6, -12.4, 1.2, 1.4), "#3A2E40")
            ligne(0.8, -4, 6.4, 0.6, "#54465A", 0.42)
            for k in range(4):
                with repere(0, -14, 1, 27 + 90 * k):
                    ligne(0, 0, 13, 0, "#54465A", 0.42)
                    remplir(
                        trace((2.6, 0), (12.6, 0), (12.6, 2.3), (2.6, 2.0)),
                        rgba("#FFF6E4", 215),
                    )
                    for q in range(11):
                        ligne(2.8 + q * 0.96, 0, 2.8 + q * 0.96, 2.2, "#7E6A70", 0.13)
                    for q in (0.74, 1.48):
                        ligne(2.6, q, 12.6, q, "#7E6A70", 0.13)
            ovale(0, -14, 0.62, 0.62, "#3A2E40")

    def loup(x, y, e, sens):
        gris, clair, sombre = "#8E8790", "#E9E2DC", "#4A4454"
        with repere(x, y, e, 0, sens):
            halo(0, 0.4, 13, 1.1, "#1F3A34", 180)
            queue = lisser([(8.6, -10.4), (12.6, -8.0), (13.6, -2.8)], 7)
            remplir(ruban(queue, (1.6, 3.0, 0.4)), degrade(8, 0, 14, 0, gris, sombre))
            for pts, l, c in (
                ([(6.0, -8), (7.8, -4.4), (6.6, 0)], (3.0, 1.4, 0.9), sombre),
                ([(-4.6, -8), (-4.2, -4), (-4.4, 0)], (2.4, 1.3, 0.9), sombre),
                ([(7.6, -8), (9.6, -4.4), (8.6, 0)], (3.6, 1.6, 1.0), gris),
                ([(-6.4, -8), (-6.6, -4), (-6.4, 0)], (2.8, 1.5, 1.0), clair),
            ):
                remplir(ruban(lisser(pts, 6), l), c)
                ovale(pts[2][0] - 0.4, 0, 0.95, 0.45, c)
            corps = trace(
                (-9, -11),
                (-8, -14.4, -3, -13.6),
                (3, -12.8, 7, -13.0),
                (10.6, -12.4, 10, -8.6),
                (6.6, -6.0, 1, -7.0),
                (-4, -5.0, -7.4, -6.4),
                (-9.6, -8, -9, -11),
            )
            remplir(corps, degrade(0, -14, 0, -5, sombre, gris, clair))
            with decoupe(corps):
                pelage(
                    [(-7, -11.6), (0, -11.4), (9, -11)],
                    3.0,
                    1.3,
                    1,
                    0.3,
                    (sombre, clair, "#B4A494"),
                    0.15,
                    2,
                    240,
                )
            encolure = trace(
                (-3, -13.4),
                (-6, -17.4, -9, -18.4),
                (-13, -16, -11, -10.4),
                (-8, -5.4, -4.6, -7.4),
            )
            remplir(encolure, degrade(-12, 0, -3, 0, clair, gris, sombre))
            pelage(
                [(-5, -13.6), (-7.6, -11.6), (-8.4, -8.4)],
                3.2,
                1.9,
                0.1,
                1,
                (sombre, clair, gris),
                0.2,
                3,
                130,
            )
            for px, c in ((-7.4, sombre), (-10.4, gris)):
                remplir(
                    trace((px - 1.0, -18.4), (px - 0.4, -22.0), (px + 1.3, -18.2)), c
                )
                remplir(
                    trace((px - 0.5, -18.6), (px - 0.25, -20.6), (px + 0.7, -18.4)),
                    "#C9A9A4",
                )
            tete = trace(
                (-6.4, -17.0),
                (-8.0, -19.8, -11.0, -18.8),
                (-13, -17.4, -15.6, -15.8),
                (-17.0, -14.8, -16.0, -14.0),
                (-13, -13.0, -10.4, -13.2),
                (-7.4, -13.0, -6.4, -17.0),
            )
            remplir(tete, degrade(0, -19, 0, -13, sombre, gris, clair))
            remplir(
                trace(
                    (-15.8, -14.6),
                    (-12.6, -15.0, -9.4, -14.8),
                    (-10.4, -13.0, -15.6, -13.8),
                ),
                "#FFFBF4",
            )
            ovale(-16.0, -15.2, 0.62, 0.5, "#16121C")
            remplir(
                trace(
                    (-12.2, -16.8),
                    (-11.4, -17.4, -10.6, -16.7),
                    (-11.4, -16.4, -12.2, -16.8),
                ),
                "#FFC83E",
            )
            ovale(-11.4, -16.85, 0.26, 0.28, "#16121C")
            courbe(-15.6, -14.1, -13.4, -13.8, -11.8, -14.4, "#3A2E3A", 0.17)

    # 1.5 -- Hirondelle rustique, oiseau national ------------------------------

    def hirondelle(x, y, e, angle):
        nuit, bleu, reflet = "#14204E", "#2A4AA0", "#6E9AF2"
        with repere(x, y, e, angle):
            for s, (cx, cy, qx, qy) in enumerate(
                ((11, -0.6, 20.4, -5.4), (11, 3.0, 20.6, 4.8))
            ):
                axe = lisser([(4.4, 0.4 + s * 0.7), (cx, cy), (qx, qy)], 9)  # filets
                remplir(ruban(axe, (2.4, 1.3, 0.12)), degrade(4, 0, 20, 0, bleu, nuit))
                for k in range(3):
                    ovale(
                        7.0 + k * 1.4,
                        (0.2 - 0.1 * k) if s == 0 else (1.7 + 0.15 * k),
                        0.42,
                        0.26,
                        "#FFFFFF",
                    )
            for axe_, a1, a2, n in (
                ([(-1.0, -1.6), (4.0, -8.4), (13.0, -14.6)], 58, -22, 13),
                ([(-2.4, -0.4), (-5.0, -9.4), (-0.4, -19.0)], 40, -48, 15),
            ):
                axe = lisser(axe_, 10)
                for i in range(n):
                    t = i / (n - 1)
                    px, py = axe[int(t * (len(axe) - 1))]
                    plume(
                        px,
                        py,
                        a1 + (a2 - a1) * t,
                        5.6 + 7.4 * t**1.3,
                        1.5 - 0.3 * t,
                        (nuit, "#1F3070")[i % 2],
                        rgba(reflet, 170),
                    )
                for i in range(n - 3):
                    t = i / (n - 4) * 0.72
                    px, py = axe[int(t * (len(axe) - 1))]
                    plume(
                        px,
                        py,
                        a1 + (a2 - a1) * t,
                        3.6,
                        1.35,
                        (bleu, "#3A62C0")[i % 2],
                        rgba("#B4D0FF", 150),
                    )
                remplir(
                    ruban(axe, (2.8, 1.9, 0.3)),
                    degrade(
                        axe[0][0], axe[0][1], axe[-1][0], axe[-1][1], reflet, bleu, nuit
                    ),
                )
            corps = trace(
                (-8.4, -1.4),
                (-6.0, -4.4, -1.4, -3.6),
                (3.4, -2.4, 6.4, 0.9),
                (2.0, 3.2, -2.6, 2.9),
                (-7.4, 2.4, -8.4, -1.4),
            )
            remplir(corps, degrade(0, -4, 0, 3, bleu, nuit, "#FFF3DC", "#F2D2A8"))
            with decoupe(corps):
                remplir(
                    trace((-9, -0.6), (-3, 0.0, 6.8, 0.7), (6, 4), (-9, 4)),
                    degrade(-8, 0, 6, 0, "#FFE9CB", "#FFFBF0"),
                )
                pelage(
                    [(-5, 1.2), (0, 1.6), (4, 1.4)],
                    1.0,
                    0.9,
                    1,
                    0.1,
                    ("#F2CDA0", "#FFFFFF"),
                    0.11,
                    4,
                    60,
                )
            tete = trace(
                (-6.4, -3.4),
                (-7.6, -5.4, -10.0, -4.8),
                (-12.0, -4.0, -11.8, -2.2),
                (-11.2, -0.2, -8.8, 0.8),
                (-7.0, 1.0, -6.0, -0.4),
            )
            remplir(tete, degrade(0, -5, 0, 1, reflet, bleu, nuit))
            remplir(
                trace(
                    (-11.9, -2.8),
                    (-10.2, -2.6, -9.0, -1.2),
                    (-7.4, 0.4, -7.0, 1.0),
                    (-9.4, 1.6, -11.0, 0.0),
                    (-11.9, -1.2, -11.9, -2.8),
                ),
                "#C8502E",
            )
            ovale(-11.3, -3.5, 0.55, 0.4, "#C8502E")
            remplir(
                trace((-6.8, 1.2), (-8.0, 2.0, -9.4, 1.0), (-8.0, 0.4, -6.4, -0.4)),
                nuit,
            )
            remplir(trace((-11.7, -3.1), (-13.4, -2.4), (-11.6, -2.0)), "#1A1624")
            ovale(-9.8, -3.0, 0.5, 0.5, "#0E0C16")
            ovale(-9.95, -3.15, 0.16, 0.16, "#FFFFFF")

    # 1.6 -- Bleuets, seigle et machaon ----------------------------------------

    def bleuet(x, y, r, pied, penche):
        trait(
            trace(
                (x, y),
                (x + penche, (y + pied) / 2, x + penche * 0.4, pied),
                ferme=False,
            ),
            "#5E8A54",
            0.4,
        )
        for t, a in ((0.4, -140), (0.6, -30)):
            plume(x + penche * t, y + (pied - y) * t, a, 3.4, 0.5, "#7EAA6A")
        ovale(
            x + 0.05,
            y + r * 0.62,
            r * 0.36,
            r * 0.46,
            radial(x, y + r * 0.5, r * 0.5, "#A9C47E", "#4E7A4A"),
        )
        for k in range(10):
            a = math.radians(k * 36 + 8 + x)
            with repere(
                x + 0.2 * r * math.cos(a),
                y + 0.16 * r * math.sin(a),
                r,
                math.degrees(a),
            ):
                fleuron = trace(
                    (0, 0),
                    (0.4, -0.12, 0.62, -0.36),
                    (0.72, -0.16),
                    (0.98, -0.24),
                    (0.88, 0.0),
                    (0.98, 0.24),
                    (0.72, 0.16),
                    (0.62, 0.36),
                    (0.4, 0.12, 0, 0),
                )
                remplir(fleuron, degrade(0, 0, 1, 0, "#1E2F9E", "#3E6AE9", "#7EA4FF"))
        for k in range(9 if detail else 5):
            a = k * 0.7
            ligne(
                x,
                y,
                x + r * 0.34 * math.cos(a),
                y + r * 0.3 * math.sin(a),
                "#5E2A8E",
                0.15 * r,
            )
            ovale(
                x + r * 0.34 * math.cos(a),
                y + r * 0.3 * math.sin(a),
                0.07 * r,
                0.07 * r,
                "#F2D9FF",
            )

    def epi(x, y, h, penche):
        trait(
            trace(
                (x, y), (x + penche * 0.3, y - h * 0.6, x + penche, y - h), ferme=False
            ),
            "#D9B45E",
            0.26,
        )
        a = -90 + penche * 5
        for k in range(8):
            d = k * 0.62
            px, py = x + penche + d * math.cos(math.radians(a)), y - h + d * math.sin(
                math.radians(a)
            )
            for s in (-1, 1):
                plume(px, py, a + s * 26, 1.5, 0.5, "#F2CE72", "#C8923E")
                ligne(
                    px,
                    py,
                    px + 3.0 * math.cos(math.radians(a + s * 16)),
                    py + 3.0 * math.sin(math.radians(a + s * 16)),
                    rgba("#FFE9A8", 200),
                    0.09,
                )

    def machaon(x, y, e, angle):
        with repere(x, y, e, angle):
            for s in (-1, 1):
                bas = trace(
                    (s * 0.3, 0.4),
                    (s * 3.4, 0.6, s * 3.8, 3.0),
                    (s * 3.6, 4.6, s * 2.8, 4.8),
                    (s * 2.9, 6.6),
                    (s * 2.2, 5.0),
                    (s * 1.0, 4.4, s * 0.3, 0.4),
                )
                haut = trace(
                    (s * 0.3, 0.2),
                    (s * 1.6, -4.0, s * 5.6, -4.6),
                    (s * 5.6, -1.4, s * 4.0, 0.9),
                    (s * 2.0, 1.2, s * 0.3, 0.2),
                )
                for aile in (bas, haut):
                    remplir(aile, "#1E1A24")
                with decoupe(bas):
                    remplir(
                        trace(
                            (s * 0.6, 0.6),
                            (s * 2.6, 1.0, s * 2.8, 2.6),
                            (s * 1.4, 3.4, s * 0.6, 0.6),
                        ),
                        "#FFE46A",
                    )
                    for k in range(4):
                        ovale(s * (3.2 - 0.62 * k), 2.6 + 0.5 * k, 0.4, 0.34, "#3E6AE9")
                    ovale(s * 1.5, 4.0, 0.46, 0.42, "#E2443A")
                with decoupe(haut):
                    for q in range(5):
                        remplir(
                            trace(
                                (s * (1.0 + 0.3 * q), -0.2 - 0.72 * q),
                                (s * (4.2 - 0.05 * q), -0.4 - 0.72 * q),
                                (s * (4.4 - 0.05 * q), 0.1 - 0.72 * q),
                                (s * (1.0 + 0.3 * q), 0.3 - 0.72 * q),
                            ),
                            "#FFE46A",
                        )
                    for q in range(5):
                        ovale(
                            s * (5.1 - 0.13 * q), -3.7 + q * 0.92, 0.26, 0.26, "#FFE46A"
                        )
                courbe(0, -0.6, s * 0.9, -2.2, s * 1.4, -3.0, "#1E1A24", 0.13)
            ovale(0, 0.9, 0.4, 1.9, "#1E1A24")

    def prairie():
        alea = random.Random(24)
        pts = lisser(
            [(-2, 79), (16, 76.4), (36, 79), (56, 84), (78, 80.6), (102, 78)], 8
        )
        remplir(
            trace(*pts, (102, 102), (-2, 102)),
            degrade(0, 77, 0, 96, "#A9C45E", "#5E9650", "#2E6448"),
        )
        herbes(
            330,
            (-1, 80, 101, 95),
            3.0,
            ("#DCE28A", "#8EBE5A", "#3E7E4A", "#F2E4A4"),
            alea,
        )

    def fleurs():
        for x, h, p in (
            (1, 19, 1.0),
            (4, 15, 1.4),
            (9, 18, -0.8),
            (13, 14, 1.2),
            (30, 13, -1.0),
            (34, 15, 0.9),
            (44, 11, -0.8),
            (97, 16, -1.2),
            (99.4, 12, -0.8),
        ):
            epi(x, 95, h, p)
        for x, y, r, p in (
            (6.4, 82.4, 3.2, 0.8),
            (14.6, 87.4, 3.6, -0.6),
            (22.4, 82.8, 3.2, 0.6),
            (29, 88.6, 3.5, 0.8),
            (37.4, 85.2, 3.1, -0.8),
            (45, 89.4, 3.3, 0.5),
            (53, 88.0, 2.8, -0.4),
            (1.6, 89.6, 3.1, 0.4),
            (94.4, 87.6, 3.0, 0.4),
            (61, 90.4, 2.8, 0.4),
        ):
            bleuet(x, y, r, 96, p)

    def tricot():
        """Bande jacquard : étoile à huit branches et rayures des jupes."""
        remplir(rect(-1, 93.6, 102, 8), "#C8323A")
        for y, h, c in (
            (93.6, 0.5, "#FFFBEE"),
            (94.3, 0.4, "#1F3E8E"),
            (99.4, 0.4, "#1F3E8E"),
            (100.0, 0.5, "#FFFBEE"),
        ):
            remplir(rect(-1, y, 102, h), c)
        m = 0.42
        etoile_ = (
            "00100000100",
            "00110001100",
            "00111011100",
            "11101110111",
            "01110101110",
            "00111011100",
            "01110101110",
            "11101110111",
            "00111011100",
            "00110001100",
            "00100000100",
        )
        for i in range(14):
            x0 = 0.9 + i * 7.3
            for j, rang in enumerate(etoile_):
                for q, bit in enumerate(rang):
                    if bit == "1":
                        remplir(
                            rect(x0 + q * m, 94.72 + j * m, m + 0.02, m + 0.02),
                            "#FFFBEE",
                        )
            for j in range(5):
                l = (1, 3, 5, 3, 1)[j]
                remplir(
                    rect(x0 + 5.95 - l * m / 2, 95.9 + j * m, l * m, m + 0.02),
                    "#FFD23E",
                )

    # 1.7 -- Drapeau -----------------------------------------------------------

    def drapeau():
        l, h = 20.0, 12.75
        with cadre_drapeau(l, h):
            for i, c in enumerate(("#0072CE", "#000000", "#FFFFFF")):
                painter.fillRect(QRectF(0, i * h / 3, l, h / 3 + 0.05), QColor(c))

    # 1.8 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        mer()
        cogue(56, 57.4, 0.56)
        tallinn()
        falaise()
        moulin(88, 60.4, 1.12)
        prairie()
        loup(78, 88.6, 0.86, 1)
        fleurs()
        machaon(38, 77.6, 0.92, 24)
        hirondelle(62, 28, 1.05, 14)
        tricot()
        assombrir_bords("#1A1E4A", 95)
        drapeau()
    finally:
        painter.restore()
