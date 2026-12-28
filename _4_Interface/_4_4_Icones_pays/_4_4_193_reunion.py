################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.193 – La Réunion                                                         #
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


def draw_reunion_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    Notre-Dame des Laves, à Piton Sainte-Rose : en 1977, la coulée du piton de la Fournaise a cerné
    l'église et s'est arrêtée à sa porte. Ici, une gramoune s'en charge, la main levée et le balai coco
    au poing, sous l'œil du curé et d'un gecko vert de Manapany. Frise de lambrequins créoles.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (43.0, 27.0)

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

    # 1.2 -- Nuit d'éruption ---------------------------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 70),
            degrade(0, 0, 0, 66, "#1A1446", "#3E2270", "#8E2E72", "#F2623E"),
        )
        etoiles(110, 40, random.Random(1977))
        x, y = SOLEIL
        halo(x, y, 44, 34, "#FF7E3E", 200)
        halo(x, y, 20, 18, "#FFD26E", 210)
        alea = random.Random(5)
        for cx, cy, l, h in (
            (50.0, 15.0, 9.0, 5.6),
            (59.0, 8.6, 12.0, 6.4),
            (74.0, 4.0, 13.0, 5.0),
        ):  # panache
            nuage(cx, cy, l, h, "#F28E6E", "#C24E6E", "#4E2662", alea, 26)

    def coulees(*bras):
        """Ruisseaux de lave, peints ensemble : bords sombres, cœur jaune."""
        axes = [(lisser(points, 10), largeurs) for points, largeurs in bras]
        for k, c in (
            (1.5, "#5E1A2E"),
            (1.15, "#E2341E"),
            (0.8, "#FF8E1E"),
            (0.42, "#FFE26E"),
        ):
            for axe, largeurs in axes:
                remplir(ruban(axe, [k * v for v in largeurs]), c)

    def volcan():
        lointain = trace(
            (-1, 52),
            (10, 44, 20, 46),
            (30, 40, 40, 42),
            (60, 44, 76, 38),
            (90, 36, 101, 42),
            (101, 72),
            (-1, 72),
        )
        remplir(lointain, degrade(0, 38, 0, 66, "#6E2E6E", "#3E1E56"))
        cone = trace(
            (8, 66),
            (24, 52, 33, 37),
            (36.6, 30.6, 38.4, 29.0),
            (40, 31.2, 43, 30.6),
            (46, 31.4, 47.6, 28.6),
            (50, 31, 55, 39),
            (68, 56, 86, 66),
        )
        remplir(cone, degrade(14, 0, 80, 0, "#4E1E52", "#8E2E4E", "#5E2252", "#2A1640"))
        with decoupe(cone):
            for x1, y1, cx, x2 in (
                (37, 33, 30, 18),
                (39.6, 32, 34, 29),
                (47, 32, 53, 60),
                (48.6, 31, 60, 72),
                (35, 39, 26, 12),
            ):
                trait(
                    trace((x1, y1), (cx, 48, x2, 66), ferme=False),
                    rgba("#FF7E4E", 110),
                    0.7,
                )
        # Fontaine
        alea = random.Random(9)
        halo(43, 22, 10, 9, "#FFE28E", 220)
        for c, h, ep in (
            ("#E2341E", 17, 2.2),
            ("#FF8E1E", 14.5, 1.5),
            ("#FFE26E", 11.5, 0.9),
        ):
            for d in (-7, -4, -1.4, 1.4, 4.2, 7.4):
                trait(
                    trace(
                        (43 + 0.18 * d, 31.0),
                        (
                            43 + 0.5 * d,
                            31 - 1.25 * h * (1 - abs(d) / 16),
                            43 + d,
                            31 - 0.52 * h * (1 - abs(d) / 11),
                        ),
                        ferme=False,
                    ),
                    c,
                    ep * (1 - abs(d) / 12),
                )
        bombes = QPainterPath()
        for _ in range(nombre(46)):
            a = alea.uniform(-2.75, -0.4)
            d = alea.uniform(8, 21)
            q = alea.uniform(0.2, 0.62)
            bombes.addEllipse(
                QPointF(43 + 1.05 * d * math.cos(a), 30 + 0.92 * d * math.sin(a)), q, q
            )
        bombes.setFillRule(Qt.FillRule.WindingFill)
        remplir(bombes, "#FFC24E")

    def sol():
        terre = trace(
            (-1, 63), (24, 60, 50, 63.4), (76, 60, 101, 63), (101, 101), (-1, 101)
        )
        remplir(terre, degrade(0, 60, 0, 93, "#4E2A56", "#2E1A3E", "#1E1230"))
        alea = random.Random(4)
        with decoupe(terre):
            for _ in range(nombre(60)):  # lave refroidie
                x, y, r = (
                    alea.uniform(0, 100),
                    alea.uniform(66, 92),
                    alea.uniform(1.0, 2.8),
                )
                remplir(
                    trace(
                        (x - r, y),
                        (x - 0.5 * r, y - 0.6 * r),
                        (x + 0.6 * r, y - 0.5 * r),
                        (x + r, y + 0.1 * r),
                        (x, y + 0.4 * r),
                    ),
                    rgba(alea.choice(("#6E3E6E", "#1A1028", "#8E4A5E")), 170),
                )
        coulees(
            (
                [
                    (43, 31),
                    (41.4, 38),
                    (45.0, 45),
                    (40.6, 53),
                    (28, 60),
                    (16, 67),
                    (10, 76),
                ],
                (0.9, 1.3, 1.6, 2.2, 3.2, 5.0, 8.0),
            ),
            (
                [
                    (43.4, 41.6),
                    (45.6, 46.4),
                    (51, 52.6),
                    (57, 58),
                    (66, 62.6),
                    (80, 64),
                    (94, 68),
                    (103, 77),
                ],
                (0.8, 1.2, 1.3, 1.5, 1.8, 1.8, 2.2, 3.4),
            ),
        )
        pre = trace(
            (50, 81),
            (60, 77.6, 80, 77.4),
            (95, 77.6, 101, 80),
            (101, 101),
            (45, 101),
            (45, 88, 50, 81),
        )
        remplir(pre, degrade(45, 0, 101, 0, "#8E9A3E", "#4E8A4E", "#1E5A4E"))
        herbes(
            nombre(60),
            (50, 81, 100, 92),
            1.5,
            ("#C2C24E", "#5EA25A", "#2E6E4E"),
            alea,
            -0.2,
        )

    # 1.3 -- Notre-Dame des Laves ----------------------------------------------

    def baie_cintree(x, y, l, h, vitre):
        """Fenêtre en plein cintre encadrée de bleu."""
        for m, c in ((0.9, "#FFF2E2"), (0.0, "#2E6EB2"), (-0.7, vitre)):
            a, b = l / 2 + m, h + m
            remplir(
                trace(
                    (x - a, y + max(m, 0)),
                    (x - a, y - b + a),
                    (x - a, y - b, x, y - b),
                    (x + a, y - b, x + a, y - b + a),
                    (x + a, y + max(m, 0)),
                ),
                c,
            )
        ligne(x, y, x, y - h + 0.7, "#2E6EB2", 0.4)
        ligne(x - l / 2, y - 0.5 * h, x + l / 2, y - 0.5 * h, "#2E6EB2", 0.4)

    def eglise():
        rose, clair, ombre, creme = "#F28E7E", "#FFBE9E", "#A84E6E", "#FFF2E2"
        # Nef, vers la droite
        remplir(
            trace((74, 43), (101, 49), (101, 60), (87, 58)),
            degrade(74, 0, 101, 0, "#C2B2D2", "#8E7EAE"),
        )
        remplir(
            trace((87, 57.4), (101, 59.6), (101, 80), (87, 84)),
            degrade(87, 0, 101, 0, ombre, "#6E3262"),
        )
        # Clocher
        halo(95, 85, 9, 1.2, "#0E0A20", 200)
        remplir(rect(90.4, 36, 9.2, 49), degrade(90.4, 0, 99.6, 0, clair, rose, ombre))
        for x in (90.4, 98.2):
            remplir(rect(x, 36, 1.4, 49), creme if x < 95 else "#D2B2CE")
        for y in (36.0, 49.6, 63.0):
            remplir(
                rect(89.6, y - 0.9, 10.8, 1.5), degrade(89, 0, 100, 0, creme, "#D2B2CE")
            )
        baie_cintree(95, 47.4, 3.4, 8.4, "#2A1846")
        baie_cintree(95, 60.8, 3.0, 7.6, "#FFD26E")
        remplir(
            trace((90.8, 35.2), (90.6, 27.4, 95, 26.0), (99.4, 27.4, 99.2, 35.2)),
            degrade(90, 0, 100, 0, "#E2ECF6", "#A2A2CE", "#5E5292"),
        )
        ligne(95, 26.4, 95, 20.6, creme, 0.7)
        ligne(93.3, 22.4, 96.7, 22.4, creme, 0.7)
        # Façade
        halo(75, 84.6, 16, 1.4, "#0E0A20", 210)
        remplir(
            trace((61.6, 84.6), (61.6, 56), (75, 42.4), (88.4, 56), (88.4, 84.6)),
            degrade(61.6, 0, 88.4, 0, "#FFC2A2", rose, "#D26E72"),
        )
        remplir(
            rect(61.6, 80.8, 26.8, 3.8), degrade(61, 0, 89, 0, "#A2B6DA", "#5E6EA2")
        )
        for x in (61.6, 69.0, 79.0, 86.6):
            remplir(
                rect(x, 56.0, 1.8, 28.6), degrade(61, 0, 89, 0, "#FFFBF2", "#E2C6CE")
            )
        remplir(
            rect(60.8, 55.0, 28.4, 1.8), degrade(61, 0, 89, 0, "#FFFBF2", "#E2C6CE")
        )
        trait(
            trace((60.4, 56.6), (75, 41.6), (89.6, 56.6), ferme=False),
            degrade(61, 0, 89, 0, "#FFFFFF", "#D2C2E2"),
            1.7,
        )
        ligne(75, 41.4, 75, 33.0, creme, 0.9)
        ligne(72.4, 35.8, 77.6, 35.8, creme, 0.9)
        ovale(75, 50.4, 2.9, 2.9, creme)
        ovale(75, 50.4, 2.3, 2.3, "#2E6EB2")
        for k in range(8):
            with repere(75, 50.4, 1, 45 * k):
                remplir(
                    trace((0.3, 0), (1.2, -0.7, 2.0, 0), (1.2, 0.7, 0.3, 0)),
                    "#FFD26E" if k % 2 else "#FF9E7E",
                )
        baie_cintree(66.2, 73.6, 3.4, 11.0, "#FFD26E")
        baie_cintree(83.8, 73.6, 3.4, 11.0, "#FFD26E")
        # Porche entrouvert, curé
        porche = trace(
            (71.6, 84.6),
            (71.6, 66),
            (71.6, 61.6, 75, 61.6),
            (78.4, 61.6, 78.4, 66),
            (78.4, 84.6),
        )
        trait(porche, creme, 1.8)
        remplir(porche, degrade(0, 61, 0, 85, "#FFE28E", "#FFB24E"))
        with decoupe(porche):
            cure(75.6, 85.6)
            remplir(
                rect(70.8, 60, 2.6, 26), degrade(70.8, 0, 73.4, 0, "#3E86C2", "#1E4E92")
            )
            ovale(73.0, 75, 0.3, 0.3, "#FFE28E")

    def cure(x, y):
        """Il prie, un œil sur la coulée."""
        remplir(
            trace(
                (x - 2.6, y),
                (x - 2.4, y - 9.4),
                (x - 1.8, y - 11.6, x, y - 11.6),
                (x + 1.8, y - 11.6, x + 2.4, y - 9.4),
                (x + 2.6, y),
            ),
            "#241A3A",
        )
        remplir(rect(x - 0.6, y - 11.9, 1.2, 0.9), "#FFFFFF")
        ovale(x, y - 14.0, 2.1, 2.4, degrade(x - 2, 0, x + 2, 0, "#C2865E", "#8E5642"))
        remplir(
            trace(
                (x - 2.2, y - 14.4),
                (x - 2.0, y - 17.2, x, y - 17.0),
                (x + 2.0, y - 17.2, x + 2.2, y - 14.4),
                (x, y - 15.8, x - 2.2, y - 14.4),
            ),
            "#3E2A36",
        )
        for s in (-0.85, 0.75):
            ovale(x + s, y - 14.2, 0.56, 0.66, "#FFFFFF")
            ovale(x + s - 0.2, y - 14.1, 0.32, 0.4, "#140C1A")
        ovale(x - 0.1, y - 12.6, 0.44, 0.5, "#5E1A2E")
        remplir(
            trace(
                (x - 0.9, y - 7.4),
                (x - 0.7, y - 9.8),
                (x, y - 10.4),
                (x + 0.7, y - 9.8),
                (x + 0.9, y - 7.4),
            ),
            "#D29A6E",
        )
        ligne(x, y - 7.6, x, y - 10.0, "#8E5642", 0.2)

    def gecko(x, y, e, angle):
        """Gecko vert de Manapany, sur le pilastre."""
        with repere(x, y, e, angle):
            for px, s in ((-2.0, -1), (-2.0, 1), (1.6, -1), (1.6, 1)):
                trait(
                    trace(
                        (px, 0.5 * s),
                        (px + 0.4, 2.0 * s),
                        (px + 1.4, 2.2 * s),
                        ferme=False,
                    ),
                    "#2EA25E",
                    0.6,
                )
                ovale(px + 1.6, 2.2 * s, 0.5, 0.46, "#8EEE8E")
            remplir(
                trace((-3.0, -0.8), (-6, -0.6, -8.4, 1.6), (-6, 0.9, -3.0, 0.8)),
                "#1EC2A2",
            )
            remplir(
                trace(
                    (-3.4, 0),
                    (-1.0, -1.7, 2.2, -0.9),
                    (3.4, -1.7, 5.4, -0.5),
                    (5.8, 0, 5.4, 0.5),
                    (3.4, 1.7, 2.2, 0.9),
                    (-1.0, 1.7, -3.4, 0),
                ),
                degrade(-3, 0, 5, 0, "#1ED28E", "#7EF26E"),
            )
            for px, py in ((-1.8, 0), (-0.4, -0.5), (0.4, 0.4), (1.6, 0)):
                ovale(px, py, 0.4, 0.34, "#F2304E")
            for s in (-1, 1):
                ovale(3.9, 0.9 * s, 0.44, 0.44, "#140C1A")

    # 1.4 -- La coulée arrêtée -------------------------------------------------

    def front_de_lave():
        alea = random.Random(77)
        halo(24, 78, 38, 26, "#FF6E1E", 170)
        masse = trace(
            (-1, 63),
            (10, 58.6, 20, 60.4),
            (31, 58.6, 36.4, 63.6),
            (42.4, 67.0, 40.4, 73.4),
            (44.4, 78, 41.0, 82.6),
            (44.0, 87.6, 38.0, 90.2),
            (30, 93.6, 20, 92.6),
            (-1, 95),
        )
        remplir(masse, degrade(0, 58, 0, 93, "#FF9E2E", "#F2541E", "#C2241E"))
        with decoupe(masse):
            halo(38, 76, 12, 16, "#FFE26E", 250)
            for k in range(7):  # plis cordés
                d = 5.4 * k
                trait(
                    trace(
                        (38.6 - d, 60.6 + 0.5 * k),
                        (43.6 - d, 70, 40.0 - d, 77),
                        (43.4 - d, 85, 35.4 - d, 93),
                        ferme=False,
                    ),
                    rgba("#FFF2A2" if k % 2 else "#FF8E1E", 210),
                    1.5 - 0.1 * k,
                )
            # Croûte noire en plaques
            for k in range(44):
                x = 4.9 * (k % 7) + 2.4 * (k // 7 % 2) - 1 + alea.uniform(-1.2, 1.2)
                y = 63.0 + 4.9 * (k // 7) + alea.uniform(-1.0, 1.0)
                r = (3.5 - 0.052 * x) * alea.uniform(0.86, 1.08)
                pts = []
                for q in range(8):
                    a = math.tau * q / 8 + alea.uniform(-0.2, 0.2)
                    pts.append(
                        (
                            x + r * math.cos(a) * alea.uniform(0.8, 1.15),
                            y + 0.76 * r * math.sin(a) * alea.uniform(0.8, 1.15),
                        )
                    )
                remplir(trace(*pts), degrade(x, y - r, x, y + r, "#6E3A56", "#2E1630"))
                trait(trace(*pts[3:6], ferme=False), rgba("#FFB27E", 150), 0.3)
        trait(masse, "#FFD25E", 0.5)
        etincelles = QPainterPath()
        for _ in range(nombre(60)):
            x, y = alea.uniform(2, 48), 62 - 26 * alea.random() ** 1.7
            q = alea.uniform(0.14, 0.42)
            etincelles.addEllipse(QPointF(x, y), q, q)
        etincelles.setFillRule(Qt.FillRule.WindingFill)
        remplir(etincelles, "#FFD27E")
        for x, y, h in (
            (46.4, 90.4, 5),
            (43.8, 64.0, 6),
            (30.0, 57.6, 7),
        ):  # fumerolles
            trait(
                trace(
                    (x, y),
                    (x + 1.8, y - 0.3 * h, x, y - 0.6 * h),
                    (x - 1.6, y - 0.9 * h, x + 0.6, y - 1.2 * h),
                    ferme=False,
                ),
                rgba("#FFE2D2", 160),
                0.8,
            )

    def membre(points, largeurs, couleur):
        """Bras ou jambe, articulation arrondie."""
        p = ruban(lisser(points, 8), largeurs)
        p.addEllipse(QPointF(*points[0]), largeurs[0], largeurs[0])
        p.setFillRule(Qt.FillRule.WindingFill)
        remplir(p, couleur)

    def gramoune(x, y, e):
        """Halte-là ! Paume levée, balai au pied."""
        peau, ombre, clair = "#A8683E", "#6E3A36", "#F2A25E"
        with repere(x, y, e, 0, -1):
            halo(0, 0.4, 9, 1.2, "#0E0A20", 230)
            # Balai coco
            ligne(-7.0, 0.2, -7.8, -21.4, "#D29A5E", 1.0)
            for k in range(9):
                courbe(
                    -7.7,
                    -20.4,
                    -8.0 + 0.6 * (k - 4),
                    -24,
                    -8.0 + 0.95 * (k - 4),
                    -29.4 + 0.12 * (k - 4) ** 2,
                    "#E2C27E" if k % 2 else "#A8763E",
                    0.7,
                )
            ligne(-9.0, -21.8, -6.5, -21.6, "#E2384E", 0.9)
            for d in (-2.0, 2.2):  # jambes, savates
                remplir(
                    ruban([(d, -6), (d, -0.8)], (1.4, 1.1)),
                    degrade(d - 1.4, 0, d + 1.4, 0, ombre, clair),
                )
                remplir(
                    trace(
                        (d - 1.5, -0.4), (d + 2.0, -0.5), (d + 2.2, 0.4), (d - 1.5, 0.4)
                    ),
                    "#F2F2F6",
                )
                courbe(d + 0.2, -0.4, d + 1.0, -1.8, d + 1.7, -0.5, "#2EB2C2", 0.5)
            # Bras au balai
            membre(
                [(-2.6, -17.6), (-6.8, -14.6), (-7.2, -10.6)],
                (2.2, 1.8, 1.2),
                "#1E4E9E",
            )
            ovale(-7.3, -10.2, 1.5, 1.4, peau)
            # Robe à fleurs
            robe = trace(
                (-2.8, -19.6),
                (0.4, -20.6, 3.0, -19.2),
                (5.4, -14.4, 5.6, -10.4),
                (6.4, -6.4, 7.2, -3.4),
                (0.6, -1.6, -6.6, -3.4),
                (-5.8, -8, -4.6, -12),
                (-4.6, -17, -2.8, -19.6),
            )
            remplir(robe, degrade(-6, 0, 7, 0, "#1E3E8E", "#2E72C2", "#8E9AD2"))
            with decoupe(robe):
                for px, py in (
                    (-2.6, -16.0),
                    (1.6, -13.6),
                    (-3.8, -10.4),
                    (4.6, -9.6),
                    (0.4, -8.0),
                    (-3.4, -5.0),
                    (4.0, -4.8),
                ):
                    corolle(px, py, 1.3, 5, 40 * px, "#FFFFFF", "#FFD25E", 0.62)
                trait(
                    trace((-7, -3.7), (0.6, -1.9, 7.4, -3.7), ferme=False),
                    "#FFFFFF",
                    0.7,
                )
            remplir(
                trace(
                    (-2.6, -19.8),
                    (0.4, -20.9, 2.8, -19.4),
                    (2.4, -17.6, 0.6, -17.4),
                    (-1.6, -17.6, -2.6, -19.8),
                ),
                "#FFFFFF",
            )
            # Tête
            ovale(-3.0, -23.4, 2.1, 2.1, "#F2EAF2")
            ovale(0.6, -24.0, 3.8, 4.0, degrade(-3, 0, 4.6, 0, ombre, peau, clair))
            remplir(
                trace(
                    (-3.4, -24.0),
                    (-3.0, -28.4, 1.0, -28.0),
                    (3.4, -27.8, 4.0, -26.0),
                    (0.6, -26.6, -0.4, -23.8),
                    (-1.6, -22.2, -3.4, -24.0),
                ),
                "#F2EAF2",
            )
            remplir(trace((3.9, -25.0), (6.0, -23.6, 5.0, -22.9), (3.9, -22.7)), clair)
            for px, r in ((3.2, 1.3), (0.5, 1.3)):
                ovale(px, -24.6, r, r, "#FFFFFF")
                trait(cercle(px, -24.6, r), "#2A1836", 0.4)
            ligne(-0.8, -24.7, -2.6, -24.9, "#2A1836", 0.4)
            ovale(3.6, -24.5, 0.56, 0.7, "#140C1A")
            ovale(0.9, -24.5, 0.56, 0.7, "#140C1A")
            ligne(1.9, -26.0, 4.2, -25.6, "#D2C2D2", 0.7)
            ligne(-0.8, -26.8, 1.4, -26.2, "#D2C2D2", 0.7)
            courbe(1.6, -21.4, 2.9, -22.2, 4.0, -21.5, "#5E1A2E", 0.6)
            # Capeline
            with repere(0.2, -27.2, 1, -6):
                remplir(
                    trace((-3.6, -0.2), (-3.4, -4.6, 0, -4.6), (3.4, -4.6, 3.6, -0.2)),
                    degrade(-4, 0, 4, 0, "#A86E4E", "#FFE29E"),
                )
                ovale(
                    0,
                    0,
                    7.0,
                    1.4,
                    degrade(-7, 0, 7, 0, "#A86E4E", "#FFD28E", "#FFF2B2"),
                )
                trait(
                    trace((-3.5, -0.7), (0, 0.2, 3.5, -0.7), ferme=False),
                    "#E2384E",
                    1.0,
                )
            # Paume levée
            membre(
                [(2.6, -17.6), (7.0, -14.6), (11.2, -19.4)],
                (2.3, 1.8, 1.2),
                degrade(2, 0, 11, 0, "#2E72C2", "#7E92D2"),
            )
            ovale(10.8, -18.8, 1.5, 1.2, "#FFFFFF")
            remplir(
                trace(
                    (10.2, -19.8),
                    (9.6, -23.2),
                    (13.0, -23.6),
                    (13.2, -20.4),
                    (11.6, -18.8),
                ),
                clair,
            )
            for k in range(4):
                ligne(
                    10.2 + 0.86 * k,
                    -23.0,
                    9.8 + 1.1 * k,
                    -26.8 - (0.6 if k in (1, 2) else -0.3),
                    clair,
                    1.0,
                )
            ligne(12.8, -21.0, 14.8, -22.8, clair, 1.0)
            trait(
                trace((10.8, -20.6), (11.4, -21.8, 12.6, -21.6), ferme=False),
                rgba(ombre, 150),
                0.24,
            )

    def cercle(x, y, r):
        p = QPainterPath()
        p.addEllipse(QPointF(x, y), r, r)
        return p

    def vanille():
        """Liane, fleur et gousses."""
        for x, y, a, l in (
            (101, 92, -150, 13),
            (101, 88, -128, 12),
            (96, 93, -168, 12),
            (100, 94, -100, 14),
        ):
            feuille(x, y, a, l, 0.3 * l, "#1E7E4E", "#A2E27E")
        for d in (0, 1.4, 2.8):
            courbe(
                97.0 - d,
                84.6,
                95.6 - 1.5 * d,
                89,
                97.6 - 2.0 * d,
                92.8,
                "#7E9A2E" if d else "#A2B23E",
                0.9,
            )
        for x, y, r in ((97.2, 82.4, 3.4), (91.4, 88.4, 2.7)):
            for a in (-150, -100, -40, 20, 170):
                with repere(x, y, 1, a):
                    remplir(
                        trace(
                            (0, 0),
                            (0.6 * r, -0.4 * r, 1.4 * r, 0),
                            (0.6 * r, 0.4 * r, 0, 0),
                        ),
                        degrade(0, 0, 1.4 * r, 0, "#DCEE9E", "#FFFBDC"),
                    )
            remplir(
                trace(
                    (x - 0.3 * r, y - 0.2 * r),
                    (x + 0.3 * r, y - 0.2 * r),
                    (x + 0.75 * r, y + 0.9 * r, x, y + 0.86 * r),
                    (x - 0.75 * r, y + 0.9 * r, x - 0.3 * r, y - 0.2 * r),
                ),
                "#FFF6A2",
            )
            ovale(x, y + 0.34 * r, 0.2 * r, 0.3 * r, "#F2A22E")

    # 1.5 -- Frise et drapeaux -------------------------------------------------

    def frise():
        """Lambrequins de case créole."""
        remplir(rect(-1, 92.9, 102, 8), degrade(0, 93, 0, 100, "#1EB2B2", "#0E7E92"))
        bois, jours = QPainterPath(), QPainterPath()
        bois.addRect(QRectF(-1, 92.9, 102, 1.7))
        c = 100 / 16
        for k in range(17):
            x = c * k
            bois.addPath(
                trace(
                    (x - c / 2, 94.4),
                    (x - 0.42 * c, 97.2, x - 0.16 * c, 97.2),
                    (x - 0.1 * c, 98.0),
                    (x, 99.4),
                    (x + 0.1 * c, 98.0),
                    (x + 0.16 * c, 97.2),
                    (x + 0.42 * c, 97.2, x + c / 2, 94.4),
                )
            )
            jours.addPath(
                trace((x, 95.0), (x + 1.1, 95.4, x, 96.9), (x - 1.1, 95.4, x, 95.0))
            )
            for s in (-1, 1):
                jours.addEllipse(QPointF(x + 0.27 * c * s, 95.5), 0.5, 0.5)
        bois.setFillRule(Qt.FillRule.WindingFill)
        remplir(bois, "#FFFFFF")
        remplir(jours, "#0E8E9E")
        ligne(-1, 92.9, 101, 92.9, "#FF8E4E", 0.6)

    def mahaveli(l, h):
        """Lö Mahavéli : le volcan rayonnant."""
        remplir(rect(0, 0, l, h), "#3366FF")
        x, y = 0.5 * l, 0.5 * h
        for a, b in (
            ((0, 0.36 * h), (0, 0.6 * h)),
            ((0, 0), (0.12 * l, 0)),
            ((0.46 * l, 0), (0.54 * l, 0)),
            ((0.88 * l, 0), (l, 0)),
            ((l, 0.36 * h), (l, 0.6 * h)),
        ):
            remplir(trace((x, y), a, b), "#FFFF00")
        remplir(trace((0, h), (x, y), (l, h)), "#FF0000")

    def drapeau():
        """Drapeau réunionnais, puis drapeau français."""
        l, h = 15.6, 10.4
        with cadre_drapeau(l, h):
            mahaveli(l, h)
        with cadre_drapeau(l, h, 21.2):
            for k, c in enumerate(("#002654", "#FFFFFF", "#CE1126")):
                painter.fillRect(QRectF(k * l / 3, 0, l / 3, h), QColor(c))

    # 1.6 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        volcan()
        sol()
        eglise()
        gecko(87.4, 71.0, 0.74, -96)
        front_de_lave()
        gramoune(56.4, 90.4, 1.0)
        vanille()
        assombrir_bords("#120A2E", 90)
        frise()
        drapeau()
    finally:
        painter.restore()
