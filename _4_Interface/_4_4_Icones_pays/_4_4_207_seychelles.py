################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.207 – Seychelles                                                         #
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


def draw_seychelles_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    La gygis blanche ne fait pas de nid : elle pose son œuf unique en équilibre sur une branche nue.
    Une tortue géante, prévoyante, attend dessous avec un coussin. Autour, les blocs de granit
    d'Anse Source d'Argent et le palmier à coco de mer, aux fruits en cœur. Frise de paréo.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (39.0, 47.0)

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

    def voilier(
        x, y, e, grand="#FFF6E2", foc="#F7B79C", coque="#B53A3E", eau="#0A4668"
    ):
        ovale(x, y + 0.3 * e, 2.6 * e, 0.34 * e, rgba(eau, 130))
        for h in (0.6, 1.6, 2.6):
            ligne(
                x - 0.9 * e,
                y + h * e,
                x + 1.1 * e,
                y + h * e,
                rgba(grand, 120),
                0.2 * e,
            )
        ligne(x, y - 0.4 * e, x, y - 6.6 * e, "#6B4A44", 0.18 * e)
        remplir(
            trace(
                (x + 0.25 * e, y - 6.4 * e),
                (x + 2.0 * e, y - 3.4 * e, x + 2.5 * e, y - 1.1 * e),
                (x + 0.25 * e, y - 1.0 * e),
            ),
            grand,
        )
        remplir(
            trace(
                (x - 0.25 * e, y - 5.7 * e),
                (x - 1.6 * e, y - 3.0 * e, x - 1.9 * e, y - 1.1 * e),
                (x - 0.25 * e, y - 1.0 * e),
            ),
            foc,
        )
        remplir(
            trace(
                (x - 2.3 * e, y - 0.7 * e),
                (x + 2.6 * e, y - 0.8 * e),
                (x + 1.7 * e, y + 0.35 * e),
                (x - 1.6 * e, y + 0.35 * e),
            ),
            coque,
        )
        ligne(x - 2.3 * e, y - 0.7 * e, x + 2.6 * e, y - 0.8 * e, "#FFF3DC", 0.24 * e)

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

    # 1.2 -- Matin sur La Digue ------------------------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 60),
            degrade(0, 0, 0, 54, "#0E7E9E", "#2EB2B6", "#8EDCC6", "#FFE2C2", "#FFB6A2"),
        )
        x, y = SOLEIL
        rayons(x, y, 22, 110, "#FFFFFF", 58)
        halo(x, y, 24, 20, "#FFF6D2", 245)
        ovale(x, y, 4.0, 4.0, "#FFFFF2")
        alea = random.Random(115)
        for cx, cy, l, h in (
            (46.0, 12.0, 9.0, 3.8),
            (78.0, 8.0, 11.0, 4.6),
            (30.0, 43.0, 6.0, 1.8),
        ):
            nuage(cx, cy, l, h, "#FFFFFF", "#FFEEE2", "#8EC2CE", alea, 22)

    def ile():
        """Pentes boisées et dalles de granit."""
        alea = random.Random(6)
        remplir(
            trace((-1, 53.6), (6, 50, 14, 50.4), (22, 48.6, 28, 53.6)),
            degrade(0, 48, 0, 54, "#5EA2A2", "#8EC6BE"),
        )
        relief = trace(
            (43, 54),
            (49, 46, 54, 34.0),
            (58, 26, 63, 25.0),
            (68, 24, 72, 30.0),
            (77, 27, 82, 19.6),
            (87, 15.4, 92, 20),
            (97, 24, 101, 24),
            (101, 60),
            (43, 60),
        )
        remplir(relief, degrade(46, 24, 100, 56, "#3E9E72", "#1E7464", "#0E4E56"))
        with decoupe(relief):
            for pts in (
                (
                    (84, 20.6),
                    (88.6, 17.6, 90.4, 22),
                    (89.4, 30, 86.6, 33),
                    (83.0, 28, 84, 20.6),
                ),
                (
                    (60.4, 27),
                    (64.6, 24.6, 66.6, 29),
                    (64.6, 35, 61.6, 36),
                    (59.2, 32, 60.4, 27),
                ),
            ):
                remplir(trace(*pts), degrade(60, 18, 92, 36, "#E2C2B2", "#8E829A"))
            for _ in range(40):
                x, y = alea.uniform(46, 101), alea.uniform(30, 57)
                feuillu(
                    x,
                    y,
                    alea.uniform(2.6, 4.6),
                    alea.uniform(1.5, 2.6),
                    "#0E5E56",
                    "#2E8E62",
                    "#7EC67E",
                    alea,
                    0.8,
                )

    def lagon():
        alea = random.Random(155)
        remplir(
            rect(-1, 53.4, 102, 26),
            degrade(0, 53.4, 0, 78, "#1E8EA8", "#2EC6C2", "#A2F2DC"),
        )
        vagues(53.8, 76, ("#FFFFFF", "#0E8EA2", "#E2FFF2"), alea, 200)
        reflets(39, 54, 72, ("#FFFBE2", "#FFE2C2"), alea, 24, 7)
        voilier(33.0, 57.4, 0.9, "#FFFFFF", "#FF7E6E", "#1E4E7E", "#0E7E92")

    def granit(points, jour, ombre, sillons):
        """Bloc poli par la mer, cannelures verticales."""
        bloc = trace(*lisser([*points, points[0]], 9))
        xs, ys = [p[0] for p in points], [p[1] for p in points]
        x1, x2, y1, y2 = min(xs), max(xs), min(ys), max(ys)
        remplir(bloc, degrade(x1, y1, x2, y2, mix(jour, "#FFFFFF", 0.3), jour, ombre))
        with decoupe(bloc):
            for k in range(sillons):
                x = x1 + (x2 - x1) * (k + 0.9) / (sillons + 0.6)
                d = 0.05 * (x2 - x1) * (1 if k % 2 else -1)
                h = y1 + (0.14 + 0.17 * (k * 2 % 3)) * (y2 - y1)
                axe = lisser(
                    [(x - d, h), (x + d, 0.55 * h + 0.45 * y2), (x, y2 + 1)], 8
                )
                remplir(
                    ruban([(p - 0.7, q) for p, q in axe], (0.1, 0.9, 1.2)),
                    rgba("#FFF6EA", 120),
                )
                remplir(
                    ruban(axe, (0.1, 0.7, 1.1)), rgba(mix(ombre, "#2E2A4E", 0.35), 130)
                )
            halo((x1 + x2) / 2, y2, 0.7 * (x2 - x1), 0.3 * (y2 - y1), "#3E3A62", 130)

    def blocs():
        rose, violet = "#D2AEA8", "#6E6488"
        granit(
            [
                (68, 78),
                (66.4, 66),
                (70, 56.4),
                (77, 53.0),
                (84, 57),
                (86.4, 68),
                (85, 79),
            ],
            rose,
            violet,
            3,
        )
        granit(
            [
                (80, 82),
                (78.6, 64),
                (83, 48.6),
                (92, 44.8),
                (101, 48),
                (106, 64),
                (104, 83),
            ],
            "#E2BEB2",
            "#5E5680",
            4,
        )
        granit(
            [
                (73.4, 84),
                (72.6, 76.4),
                (77.4, 71.0),
                (85, 71.0),
                (89.6, 77),
                (88.6, 85),
            ],
            "#EACABE",
            "#7E7296",
            3,
        )
        granit(
            [(-5, 80), (-4, 68), (1, 61.6), (7.4, 63.4), (10.4, 71), (9.0, 80)],
            rose,
            violet,
            2,
        )
        alea = random.Random(3)
        for x, y in ((86, 47.0), (99, 46.6)):
            feuillu(x, y, 4.2, 1.8, "#1E6E56", "#3E9E5E", "#A2D27E", alea, 0.8)

    def plage():
        alea = random.Random(21)
        sable = trace(
            (-1, 79),
            (18, 73.4, 42, 76.4),
            (66, 79.6, 82, 80.6),
            (92, 80.4, 101, 78.4),
            (101, 101),
            (-1, 101),
        )
        for d, c in ((-1.5, rgba("#FFFFFF", 150)), (-0.6, "#FFFFFF")):
            trait(
                trace(
                    (-1, 79 + d),
                    (18, 73.4 + d, 42, 76.4 + d),
                    (56, 78.2 + d, 69, 79.6 + d),
                    ferme=False,
                ),
                c,
                1.3,
            )
        remplir(sable, degrade(0, 74, 0, 93, "#FFFDF4", "#FFF0DA", "#F2D6BA"))
        with decoupe(sable):
            for k in range(8):
                y = 79 + 2 * k
                courbe(
                    -1,
                    y,
                    40,
                    y - 1.6 + 0.8 * (k % 2),
                    101,
                    y + 1.2,
                    rgba("#E2BE9E", 90),
                    0.34,
                )
            for _ in range(nombre(110)):
                x, y = alea.uniform(0, 100), alea.uniform(77, 93)
                ovale(
                    x,
                    y,
                    alea.uniform(0.1, 0.34),
                    alea.uniform(0.07, 0.16),
                    rgba(alea.choice(("#D2A28E", "#FFFFFF", "#F2B2A2")), 200),
                )
        for x, y, r, a, c in (
            (90.4, 88.6, 2.6, 12, "#FF7E5E"),
            (11.0, 90.0, 2.2, 40, "#F25E7E"),
        ):  # étoiles de mer
            ovale(x + 0.3, y + 0.5, r, 0.7 * r, rgba("#C29E82", 150))
            remplir(etoile(x, y, r, 0.44, 5, a), c)
            for k in range(5):
                t = math.radians(a + 72 * k)
                ligne(
                    x,
                    y,
                    x + 0.66 * r * math.cos(t),
                    y + 0.66 * r * math.sin(t),
                    rgba("#FFE2C2", 220),
                    0.34,
                )

    # 1.3 -- Coco de mer -------------------------------------------------------

    def eventail(x, y, angle, r, clair, sombre):
        """Palme plissée en éventail."""
        with repere(x, y, 1, angle):
            ligne(-0.5 * r, 0, 0.16 * r, 0, "#8E9A4E", 0.09 * r)
            n = 13
            bord = [(0, 0)]
            for k in range(2 * n + 1):
                a = math.radians(-82 + 164 * k / (2 * n))
                d = r * ((1.0 if k % 2 else 0.84) - 0.1 * abs(k / n - 1) ** 2)
                bord.append((d * math.cos(a), d * math.sin(a)))
            remplir(
                trace(*bord), radial(0, 0, r, sombre, clair, mix(clair, "#FFF2A2", 0.3))
            )
            plis = QPainterPath()
            for k in range(n):
                a = math.radians(-82 + 164 * (2 * k + 1) / (2 * n))
                plis.moveTo(0, 0)
                plis.lineTo(0.9 * r * math.cos(a), 0.9 * r * math.sin(a))
            trait(plis, rgba(mix(sombre, "#0E2E3E", 0.3), 150), 0.035 * r)

    def coco_de_mer():
        remplir(
            ruban(lisser([(10.4, 81), (9.0, 62), (10.6, 42)], 10), (1.7, 1.2, 1.0)),
            degrade(8, 0, 12.4, 0, "#E2CEB6", "#A28E86", "#5E5262"),
        )
        for k in range(11):
            ligne(
                8.5 + 0.06 * k,
                77 - 3.2 * k,
                11.3 - 0.02 * k,
                77.2 - 3.2 * k,
                rgba("#4E3E4E", 150),
                0.3,
            )
        for a, d, r, c1, c2 in (
            (-176, 4.4, 10.4, "#2E8E5E", "#0E5E4E"),
            (-4, 4.4, 10.4, "#2E8E5E", "#0E5E4E"),
            (-128, 4.6, 11.4, "#3EA262", "#1E6E4E"),
            (-52, 4.6, 11.4, "#3EA262", "#1E6E4E"),
            (-90, 5.0, 11.4, "#4EB266", "#1E7E52"),
            (150, 2.0, 9.6, "#4EB266", "#1E7E52"),
            (30, 2.0, 9.6, "#4EB266", "#1E7E52"),
            (-148, 0.6, 9.0, "#6EC66E", "#2E8E56"),
            (-34, 0.6, 9.0, "#6EC66E", "#2E8E56"),
            (-92, 0.4, 9.0, "#8ED67E", "#3E9E5A"),
        ):
            t = math.radians(a)
            eventail(10.6 + d * math.cos(t), 41.8 + d * math.sin(t), a, r, c1, c2)
        for x, y, e, a in (
            (7.0, 48.0, 1.0, 10),
            (14.0, 48.6, 1.06, -8),
            (10.4, 51.8, 0.94, 0),
        ):  # fruits en cœur
            ligne(10.6, 42.4, x, y - 2.6 * e, "#7E8E3E", 0.6)
            with repere(x, y, e, a):
                fruit = trace(
                    (0, -2.2),
                    (-1.0, -3.8, -2.6, -3.2),
                    (-4.4, -2.2, -3.4, 0.6),
                    (-2.2, 3.0, 0, 4.2),
                    (2.2, 3.0, 3.4, 0.6),
                    (4.4, -2.2, 2.6, -3.2),
                    (1.0, -3.8, 0, -2.2),
                )
                remplir(
                    fruit, degrade(-3.6, -3, 3.6, 3, "#C2E26E", "#5EAA4E", "#1E6E46")
                )
                trait(
                    trace((-2.6, -1.8), (-3.0, -0.2, -1.8, 1.4), ferme=False),
                    rgba("#FFFFE2", 200),
                    0.5,
                )

    # 1.4 -- Gygis blanches ----------------------------------------------------

    def aile(axe, angles, longueurs, n, tons):
        """Rémiges en éventail, couvertures, puis bras."""
        axe = lisser(axe, 10)
        for part, l, largeur, c in (
            (1.0, 1.0, 1.35, tons[0]),
            (0.94, 0.52, 1.3, tons[1]),
        ):
            for k in range(n):
                t = k / (n - 1)
                px, py = axe[int(part * t * (len(axe) - 1))]
                a = angles[0] + (angles[1] - angles[0]) * t
                plume(
                    px,
                    py,
                    a,
                    l * (longueurs[0] + (longueurs[1] - longueurs[0]) * t),
                    largeur,
                    mix(c, "#FFFFFF", 0.35 * (k % 2)),
                    rgba("#8EA6C2", 130) if l == 1.0 else None,
                )
        remplir(ruban(axe, (1.7, 1.3, 0.6)), "#FFFFFF")

    def tete_gygis(x, y, r, angle):
        """Grand œil noir, bec bleu nuit."""
        with repere(x, y, r / 4.2, angle):
            remplir(
                trace((3.2, -1.5), (7.0, -1.2, 11.4, 0.5), (7.0, 1.8, 3.2, 1.6)),
                degrade(3, 0, 11.4, 0, "#3E5EA2", "#1A2248"),
            )
            ligne(3.6, 0.3, 9.6, 0.5, "#8EA6D2", 0.2)
            ovale(
                0, 0, 4.2, 4.0, radial(0.6, -1.4, 5.4, "#FFFFFF", "#FFFFFF", "#D2E2EE")
            )
            ovale(1.5, -0.5, 1.5, 1.55, "#8E9EBE")
            ovale(1.5, -0.5, 1.28, 1.34, "#0E0C18")
            ovale(1.95, -1.0, 0.46, 0.46, "#FFFFFF")

    def gygis_posee(x, y, e):
        """Elle retient son souffle au-dessus de l'œuf."""
        with repere(x, y, e, 0, -1):
            aile(
                [(-0.6, -12.4), (-3.6, -20.4), (-9.4, -27.6)],
                (158, 232),
                (9.0, 11.0),
                11,
                ("#D2E2EE", "#E8F0F6"),
            )
            for a, b in (((-19.6, 2.0), (-15.0, 4.8)), ((-17.0, 5.4), (-11.6, 4.4))):
                remplir(trace((-8.0, -5.4), a, b, (-6.0, -1.2)), "#D2E0EC")
            for d in (-0.4, 1.7):
                trait(trace((d, -2.4), (d + 0.3, 0), ferme=False), "#2E3E72", 0.6)
                trait(
                    trace((d - 0.7, 0.3), (d + 1.8, 0.2), ferme=False), "#2E3E72", 0.6
                )
            corps = trace(
                (5.4, -17.6),
                (8.0, -12, 5.8, -6.6),
                (3.4, -1.4, -2.0, -1.6),
                (-7.0, -2.0, -11.0, -1.6),
                (-9.0, -6, -5.4, -11.0),
                (-2.6, -15.4, 1.6, -19.0),
            )
            remplir(corps, degrade(-9, -6, 6, -10, "#C6D8E8", "#FFFFFF", "#FFFFFF"))
            for k in range(5):  # aile repliée
                plume(
                    -0.6 - 1.4 * k,
                    -10.0 + 1.0 * k,
                    148 - 3 * k,
                    13.6 - 0.8 * k,
                    1.5,
                    mix("#C2D6E6", "#FFFFFF", 0.25 * (k % 3)),
                    rgba("#8EA6C2", 150),
                )
            for k in range(5):
                plume(
                    1.8 - 1.4 * k,
                    -12.4 + 1.3 * k,
                    146,
                    6.4,
                    1.5,
                    "#F2F8FC" if k % 2 else "#E2ECF4",
                    None,
                )
            tete_gygis(4.6, -19.0, 4.2, 34)

    def gygis_en_vol(x, y, e, angle):
        """Son compagnon rapporte le déjeuner."""
        with repere(x, y, e, angle):
            aile(
                [(2.6, -2.0), (5.4, -9.6), (4.4, -18.6)],
                (172, 268),
                (7.6, 9.4),
                11,
                ("#BED2E2", "#D2E2EE"),
            )
            for a, b in (((-17.6, -1.4), (-14.0, 1.6)), ((-17.0, 4.6), (-11.4, 3.0))):
                remplir(trace((-7.0, -0.8), a, b, (-6.6, 2.0)), "#DCE8F0")
            corps = trace(
                (-9.4, 0.8),
                (-4.0, -3.8, 3.0, -4.0),
                (8.4, -4.2, 9.8, -2.0),
                (9.6, 2.4, 4.0, 3.2),
                (-3.0, 4.0, -9.4, 0.8),
            )
            remplir(corps, degrade(0, -4, 0, 4, "#FFFFFF", "#F2F8FC", "#A8C2DA"))
            aile(
                [(0.6, -1.6), (-1.0, -10.6), (-6.4, -19.4)],
                (158, 246),
                (8.6, 10.6),
                12,
                ("#DCE8F2", "#F2F8FC"),
            )
            with repere(17.4, -1.0, 1, 78):  # poisson en travers du bec
                remplir(
                    trace((-3.4, 0), (-5.8, -1.7), (-5.2, 0), (-5.8, 1.7)), "#5E8EC2"
                )
                remplir(
                    trace((-4.0, 0), (0, -2.4, 4.0, 0), (0, 2.4, -4.0, 0)),
                    degrade(0, -1.2, 0, 1.2, "#3E72B2", "#DCF2FF"),
                )
                ovale(2.4, -0.3, 0.36, 0.36, "#12101E")
            tete_gygis(9.8, -2.4, 3.8, 6)

    def branche_nue():
        """Le seul « nid » de la gygis."""
        axe = lisser(
            [(103, 39.0), (88, 44.6), (70, 47.6), (54, 48.8), (42.6, 48.4)], 12
        )
        remplir(ruban(axe, (2.5, 2.1, 1.7, 1.3, 0.3)), "#5E423E")
        remplir(ruban(axe, (2.5, 2.1, 1.7, 1.3, 0.3), -0.2, 1), "#A87E66")
        remplir(ruban(axe, (2.5, 2.1, 1.7, 1.3, 0.3), 0.5, 1), "#DCB692")
        for x, y, dx, dy in ((82, 46.0, 5, -7), (63, 49.2, -5, 4.6), (92, 43.6, 4, 6)):
            remplir(
                ruban(
                    lisser([(x, y), (x + 0.6 * dx, y + 0.5 * dy), (x + dx, y + dy)], 6),
                    (1.0, 0.7, 0.3),
                ),
                "#8E6654",
            )
        for x, y, a in (
            (87, 39.0, -100),
            (87, 39.0, -40),
            (87, 39.0, -150),
            (96, 49.6, 60),
            (96, 49.6, 110),
            (58, 53.6, 100),
            (58, 53.6, 160),
        ):
            feuille(x, y, a, 5.6, 2.3, "#3EA25E", "#C2F29E")

    def oeuf(x, y, e, angle):
        with repere(x, y, e, angle):
            coquille = trace(
                (0, -4.2),
                (2.3, -4.0, 2.7, -0.6),
                (2.8, 2.6, 0, 2.7),
                (-2.8, 2.6, -2.7, -0.6),
                (-2.3, -4.0, 0, -4.2),
            )
            remplir(coquille, radial(-0.8, -1.8, 5, "#FFFFFF", "#FFF2DC", "#D2A88E"))
            with decoupe(coquille):
                alea = random.Random(1)
                for _ in range(16):
                    q = alea.uniform(0.14, 0.44)
                    ovale(
                        alea.uniform(-2.4, 2.4),
                        alea.uniform(-3.8, 2.4),
                        q,
                        0.8 * q,
                        rgba("#8E5E4E", 210),
                    )
        for s in (-1, 1):  # il tangue
            for k in range(2):
                r = 4.4 + 1.3 * k
                trait(
                    trace(
                        (x + 0.86 * r * s, y - 3.0),
                        (x + 1.12 * r * s, y - 1.0, x + 0.92 * r * s, y + 1.2),
                        ferme=False,
                    ),
                    rgba("#FFFFFF", 240),
                    0.5,
                )

    # 1.5 -- La tortue prévoyante ----------------------------------------------

    def tortue(x, y, e):
        """Tortue géante d'Aldabra, le cou tendu vers l'œuf."""
        peau, clair, ombre = "#8E8A82", "#C2BAA8", "#5A5462"
        with repere(x, y, e, 0, -1):
            halo(0, 0.6, 24, 1.8, "#B28E7A", 230)
            # Pattes du fond, queue
            for px in (-7.4, 7.4):
                remplir(
                    trace(
                        (px - 2.6, -7),
                        (px + 2.6, -7),
                        (px + 2.8, -0.6),
                        (px, 0.2, px - 2.8, -0.6),
                    ),
                    ombre,
                )
            remplir(
                trace(
                    (-16.0, -6.6),
                    (-20.4, -5.4, -21.0, -1.8),
                    (-17.8, -3.0, -15.0, -4.0),
                ),
                ombre,
            )
            # Cou et tête
            cou = ruban(
                lisser([(11.0, -7.6), (17.6, -8.4), (20.8, -14.6), (20.0, -22.0)], 9),
                (4.0, 3.3, 2.5, 2.3),
            )
            remplir(cou, degrade(15, 0, 24, 0, ombre, peau, clair))
            for k in range(6):
                courbe(
                    18.4,
                    -9.6 - 2.0 * k,
                    20.6,
                    -8.8 - 2.0 * k,
                    23.2,
                    -10.4 - 2.0 * k,
                    rgba(ombre, 150),
                    0.34,
                )
            with repere(20.6, -23.6, 1, -34):
                crane = trace(
                    (-3.2, 2.4),
                    (-4.4, -1.6, -2.0, -3.2),
                    (1.4, -4.6, 4.8, -2.8),
                    (7.0, -1.8, 7.0, 0.4),
                    (6.8, 2.0, 5.0, 2.2),
                    (1.0, 3.8, -3.2, 2.4),
                )
                remplir(crane, degrade(0, -4, 0, 3.4, clair, peau, ombre))
                trait(
                    trace((6.8, 0.7), (4.4, 1.7, 1.4, 0.7), ferme=False),
                    "#3E3442",
                    0.44,
                )
                ovale(6.0, -1.3, 0.3, 0.24, "#3E3442")
                ovale(2.6, -1.4, 1.35, 1.4, "#FFFFFF")
                ovale(3.1, -1.8, 0.78, 0.86, "#12101A")
                ovale(3.4, -2.2, 0.28, 0.28, "#FFFFFF")
                courbe(1.0, -2.7, 2.2, -3.9, 3.9, -3.0, "#3E3442", 0.5)
            ovale(16.8, -26.6, 0.7, 1.1, "#A2E2F2")  # goutte de sueur
            # Dossière
            dos = trace(
                (-17.6, -5.4),
                (-17.4, -13.6, -10.4, -18.2),
                (-5.0, -21.6, 1.0, -21.4),
                (8.4, -21.0, 12.8, -15.4),
                (16.0, -11.0, 16.4, -6.4),
                (0, -2.8, -17.6, -5.4),
            )
            remplir(dos, degrade(-12, -20, 12, -4, "#8E8672", "#6A6258", "#3E3A46"))
            with decoupe(dos):
                joints = QPainterPath()
                for pts in (
                    ((-19, -11.4), (-9, -14, 0, -13.2), (9, -13, 18, -10.0)),
                    ((-9.6, -19.4), (-8.4, -15, -9.6, -13.4), (-11.4, -9, -10.4, -4)),
                    ((-1.6, -22), (-0.6, -17, -1.2, -13.2), (-2.4, -8, -1.6, -3)),
                    ((6.8, -21), (7.6, -16, 6.8, -13.0), (6.0, -8, 7.4, -3)),
                    ((-19, -7.6), (0, -5.0, 18, -8.2)),
                ):
                    joints.addPath(trace(*pts, ferme=False))
                trait(joints, "#2E2A36", 0.9)
                for px, py, l in (
                    (-13.4, -10.4, 1.0),
                    (-5.6, -9.6, 1.3),
                    (2.6, -9.4, 1.3),
                    (11.0, -9.6, 1.0),
                    (-5.0, -17.0, 1.1),
                    (3.0, -17.2, 1.1),
                ):
                    for q in (1.0, 0.6):  # stries de croissance
                        trait(
                            trace(
                                (px - 2.4 * l * q, py + 1.6 * q),
                                (px - 2.0 * l * q, py - 1.6 * q),
                                (px + 2.0 * l * q, py - 1.6 * q),
                                (px + 2.4 * l * q, py + 1.6 * q),
                            ),
                            rgba("#B2A88E", 130),
                            0.34,
                        )
            trait(
                trace((-17.0, -8.4), (-14.6, -16.0, -7.6, -18.8), ferme=False),
                rgba("#FFF2D2", 150),
                0.6,
            )
            remplir(
                trace(
                    (-18.4, -5.0),
                    (0, -1.8, 17.0, -6.4),
                    (17.2, -4.4),
                    (0, 0.2, -17.8, -3.2),
                ),
                degrade(-18, 0, 17, 0, "#A29882", "#5A5254"),
            )
            # Pattes avant
            for px in (-11.4, 11.6):
                patte = trace(
                    (px - 3.2, -6.6),
                    (px + 3.2, -6.6),
                    (px + 3.0, -3, px + 3.8, 0.2),
                    (px, 1.4, px - 3.6, 0.2),
                    (px - 3.0, -3, px - 3.2, -6.6),
                )
                remplir(patte, degrade(px - 3.4, 0, px + 3.6, 0, ombre, peau, clair))
                with decoupe(patte):
                    for k in range(8):
                        ovale(
                            px - 2.2 + 1.5 * (k % 4),
                            -4.4 + 2.0 * (k // 4),
                            0.6,
                            0.5,
                            rgba(ombre, 130),
                        )
                for d in (-2.0, 0, 2.0):
                    ovale(px + d, 0.3, 0.7, 0.56, "#F2E6D2")

    def coussin(x, y, e):
        """Velours rouge à glands dorés."""
        with repere(x, y, e, -3):
            halo(0, 3.2, 9, 1.4, "#1E1A2A", 170)
            housse = trace(
                (-8.6, -2.6),
                (-4.0, -3.2, 0, -1.6),
                (4.0, -3.2, 8.6, -2.6),
                (7.6, 0.4, 8.6, 3.2),
                (0, 4.4, -8.6, 3.2),
                (-7.6, 0.4, -8.6, -2.6),
            )
            remplir(housse, degrade(0, -3, 0, 4, "#FF6E7E", "#E2304E", "#A21A42"))
            ovale(0, -1.4, 4.4, 0.8, rgba("#8E1238", 130))
            trait(trace((-8.4, 0.6), (0, 2.0, 8.4, 0.6), ferme=False), "#FFD25E", 0.44)
            for s in (-1, 1):
                for py in (-2.6, 3.2):
                    ovale(8.7 * s, py, 0.8, 0.8, "#FFD25E")
                    remplir(
                        trace((8.6 * s, py), (10.6 * s, py + 1.0), (9.8 * s, py + 2.6)),
                        "#F2B23E",
                    )

    # 1.6 -- Frise et drapeau --------------------------------------------------

    def frise():
        """Paréo : palmes en éventail et étoiles de mer."""
        remplir(rect(-1, 92.9, 102, 8), degrade(0, 93, 0, 100, "#FF7E6E", "#F25E6E"))
        c = 100 / 9
        for k in range(10):
            x = c * k
            with repere(x, 99.0, 1, -90):
                for q in range(9):
                    a = math.radians(-80 + 20 * q)
                    l = 5.2 - 0.02 * abs(q - 4) ** 3
                    p, r_ = (l * math.cos(a), l * math.sin(a)), 0.62
                    remplir(
                        trace(
                            (0, 0),
                            (
                                0.6 * p[0] - r_ * math.sin(a),
                                0.6 * p[1] + r_ * math.cos(a),
                                *p,
                            ),
                            (
                                0.6 * p[0] + r_ * math.sin(a),
                                0.6 * p[1] - r_ * math.cos(a),
                                0,
                                0,
                            ),
                        ),
                        "#FFF6E2",
                    )
            remplir(etoile(x + c / 2, 96.4, 2.2, 0.46, 5, -90), "#FFD26E")
            for d in (-2.9, 2.9):
                ovale(x + c / 2 + d, 94.6, 0.46, 0.46, "#8EF2E2")
                ovale(x + c / 2 + 0.8 * d, 98.8, 0.36, 0.36, "#8EF2E2")
        ligne(-1, 92.9, 101, 92.9, "#FFFFFF", 0.5)

    def drapeau():
        l, h = 25.2, 12.6
        with cadre_drapeau(l, h):
            for a, b, c in (
                ((0, 0), (l / 3, 0), "#002F6C"),
                ((l / 3, 0), (2 * l / 3, 0), "#FED141"),
                ((l, h / 3), (l, 2 * h / 3), "#FFFFFF"),
                ((l, 2 * h / 3), (l, h), "#007A33"),
            ):
                remplir(trace((0, h), a, b), c)
            remplir(trace((0, h), (2 * l / 3, 0), (l, 0), (l, h / 3)), "#D22730")

    # 1.7 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        ile()
        lagon()
        blocs()
        plage()
        coco_de_mer()
        gygis_en_vol(34.8, 36.4, 0.74, 7)
        tortue(57.0, 91.0, 0.94)
        coussin(56.2, 69.0, 0.86)
        branche_nue()
        gygis_posee(67.4, 46.8, 0.94)
        oeuf(56.2, 45.6, 0.92, -9)
        assombrir_bords("#0E4E5E", 60)
        frise()
        drapeau()
    finally:
        painter.restore()
