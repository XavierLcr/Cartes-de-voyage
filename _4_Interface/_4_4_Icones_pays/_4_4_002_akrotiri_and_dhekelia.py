################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.002 – Akrotiri et Dhekelia                                               #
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


def draw_akrotiri_and_dhekelia_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    Hiver doux dans les bases britanniques de Chypre : des flamants roses pêchent
    dans le lac salé d'Akrotiri pendant que neuf avions rouges tracent leurs fumées
    tricolores au-dessus des colonnes antiques de Kourion. Au bord de l'eau, le
    monastère Saint-Nicolas-des-Chats et ses pensionnaires ; la frise imite les
    mosaïques romaines du site.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (47.0, 27.0)

    # 1.1 -- Outils ------------------------------------------------------------

    def nombre(n):
        """Nombre d'éléments de texture, adapté à la taille."""
        return max(4, int(n * densite))

    def rgba(couleur, alpha=255):
        q = QColor(couleur)
        q.setAlpha(max(0, min(255, int(alpha))))
        return q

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

    # 1.2 -- Ciel et patrouille ------------------------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 60),
            degrade(0, 0, 0, 54, "#1E5AC4", "#4EA8EA", "#AEE0F2", "#FFEFD0", "#FFC9B4"),
        )
        halo(*SOLEIL, 48, 32, "#FFF8C6", 235)
        rayons(*SOLEIL, 36, 122, "#FFFFE6", 50)
        ovale(*SOLEIL, 5.6, 5.6, "#FFFFF0")
        alea = random.Random(1960)
        for x, y, l, h in ((8, 27, 9, 2.4), (93, 32, 10, 2.4), (30, 36, 7, 1.5)):
            nuage(x, y, l, h, "#FFFFFF", "#FFEBDC", "#92C2E4", alea, 30)

    def patrouille():
        """Losange de neuf jets rouges et leurs fumées bleues, blanches et rouges."""
        places = (
            (0, 0),
            (-4.6, -2.7),
            (-4.6, 2.7),
            (-9.2, -5.4),
            (-9.2, 0),
            (-9.2, 5.4),
            (-13.8, -2.7),
            (-13.8, 2.7),
            (-18.4, 0),
        )
        a = math.radians(-24)
        positions = [
            (
                88 + 0.86 * (u * math.cos(a) - v * math.sin(a)),
                11.4 + 0.86 * (u * math.sin(a) + v * math.cos(a)),
                v,
            )
            for u, v in places
        ]
        for k, (x, y, v) in enumerate(positions):
            c = "#3E6EE2" if v < -1.5 else ("#FFFFFF" if abs(v) <= 1.5 else "#F2505A")
            axe = lisser(
                [
                    (x - 1.6, y + 0.7),
                    (x - 13, y + 7.0),
                    (x - 34, y + 17.4 + 0.4 * v),
                    (x - 62, y + 25.6 + 0.9 * v),
                    (x - 104, y + 31 + 1.4 * v),
                ],
                14,
            )
            remplir(
                ruban(axe, (0.35, 1.0, 1.7, 2.3, 3.0)),
                degrade(x - 100, 0, x, 0, rgba(c, 40), rgba(c, 150), rgba(c, 225)),
            )
        for x, y, _ in positions:
            avion(x, y, 0.5, -24)

    def avion(x, y, e, angle):
        """Petit avion d'entraînement rouge vu de trois quarts."""
        with repere(x, y, e, angle):
            remplir(
                trace((0.6, -0.5), (-2.6, -4.4), (-3.9, -4.4), (-2.4, -0.5)), "#A8182E"
            )
            remplir(
                trace((-3.6, -0.4), (-4.9, -2.2), (-5.7, -2.2), (-5.2, -0.3)), "#A8182E"
            )
            fuselage = trace(
                (5.4, 0.1),
                (3.6, -0.9, 1.2, -0.9),
                (-3.4, -0.7),
                (-5.4, -0.3),
                (-5.4, 0.4),
                (-2.0, 0.9),
                (3.0, 0.9, 5.4, 0.1),
            )
            remplir(fuselage, degrade(0, -0.9, 0, 0.9, "#FF5E5E", "#E2203A", "#8E1430"))
            remplir(
                trace((1.0, 0.4), (-2.4, 4.8), (-3.8, 4.8), (-2.2, 0.4)),
                degrade(0, 0, 0, 5, "#F23E4A", "#B81A34"),
            )
            remplir(
                trace((-3.4, -0.4), (-5.2, -2.9), (-6.2, -2.9), (-5.3, -0.2)), "#FFFFFF"
            )
            remplir(
                trace((-5.0, -2.9), (-5.3, -2.9), (-5.0, -1.2), (-4.5, -1.6)), "#1E3E9E"
            )
            ovale(2.4, -0.65, 1.25, 0.42, "#1E2E4E")
            ligne(4.6, 0.25, -4.8, 0.3, "#FFFFFF", 0.26)

    # 1.3 -- Baie, falaise de Kourion et phare ---------------------------------

    def baie():
        alea = random.Random(74)
        remplir(
            rect(-1, 49.4, 102, 14),
            degrade(0, 49, 0, 62, "#BEF0EE", "#4EC0DA", "#1E8EC4"),
        )
        vagues(50, 60, ("#FFFFFF", "#CFF6F2", "#1A7EB4"), alea, 90, -1, 101)
        reflets(SOLEIL[0], 50, 59, ("#FFFFFF", "#FFF6CC"), alea, 60, 1.4)
        # Cap Gata et son phare
        cap = trace(
            (74, 60), (78, 53.4), (82, 50.4), (90, 49.2), (102, 48.6), (102, 62)
        )
        remplir(cap, degrade(0, 48, 0, 61, "#F6E6BE", "#D9B488", "#A88270"))
        remplir(
            trace(
                (80, 51.8),
                (84, 49.6, 92, 48.8),
                (102, 47.8),
                (102, 50.2),
                (90, 50.6, 80, 51.8),
            ),
            "#8EB862",
        )
        for k in range(9):
            courbe(
                80 + 2.4 * k,
                51.6,
                79.6 + 2.4 * k,
                55,
                80.4 + 2.4 * k,
                59,
                rgba("#8E6A62", 130),
                0.3,
            )
        with repere(91, 48.8, 0.62):
            remplir(
                rect(-4.2, -3.4, 8.4, 3.8), degrade(-4, 0, 4, 0, "#FFFFFF", "#D2DAE8")
            )
            remplir(
                rect(-1.5, -10.6, 3.0, 8),
                degrade(-1.5, 0, 1.5, 0, "#FFFFFF", "#C4CEE2"),
            )
            remplir(rect(-2.1, -11.2, 4.2, 0.8), "#E2303E")
            remplir(rect(-1.1, -13.2, 2.2, 2.1), "#FFE28E")
            remplir(trace((-1.7, -13.1), (0, -15.2), (1.7, -13.1)), "#E2303E")

    def fut(x, haut, bas, r, chapiteau=True):
        remplir(
            trace(
                (x - r, bas), (x - 0.86 * r, haut), (x + 0.86 * r, haut), (x + r, bas)
            ),
            degrade(x - r, 0, x + r, 0, "#FFFBEC", "#F2DDB8", "#B8967E"),
        )
        for k in (-0.5, 0, 0.5):
            ligne(x + k * r, haut + 0.5, x + k * r, bas, rgba("#A8846E", 150), 0.12)
        remplir(rect(x - 1.4 * r, bas - 0.5, 2.8 * r, 0.6), "#F2DDB8")
        if chapiteau:
            remplir(
                trace(
                    (x - r, haut + 0.2),
                    (x - 1.7 * r, haut - 1.1),
                    (x + 1.7 * r, haut - 1.1),
                    (x + r, haut + 0.2),
                ),
                degrade(x - r, 0, x + r, 0, "#FFFBEC", "#D2B492"),
            )

    def kourion():
        """Sanctuaire d'Apollon et théâtre au bord de la falaise."""
        alea = random.Random(365)
        plateau = trace(
            (-2, 64),
            (-2, 46.6),
            (12, 45.0, 26, 46.0),
            (34, 47.0),
            (38, 50.4),
            (39.6, 55),
            (43, 60),
            (45, 64),
        )
        remplir(plateau, degrade(0, 45, 0, 63, "#FFF0C8", "#E6C092", "#B0887A"))
        with decoupe(plateau):
            remplir(
                trace((-2, 44), (34, 44), (36, 47.6), (24, 48.6, 10, 47.4), (-2, 48.6)),
                "#A2C468",
            )
            for _ in range(nombre(60)):
                x, y = alea.uniform(-1, 42), alea.uniform(48, 62)
                courbe(
                    x,
                    y,
                    x + alea.uniform(-0.6, 0.6),
                    y + 1.6,
                    x + alea.uniform(-0.8, 0.8),
                    y + 3.4,
                    rgba(alea.choice(("#8E6A62", "#FFFBEA")), 140),
                    0.3,
                )
            for k in range(4):  # gradins
                courbe(
                    23.4 + 1.1 * k,
                    47.6 + 1.0 * k,
                    30,
                    54.2 - 0.3 * k,
                    37.6 - 0.9 * k,
                    48.8 + 0.8 * k,
                    ("#FFFBEC", "#D2AE8C")[k % 2],
                    0.8,
                )
        remplir(rect(3.0, 45.0, 17.6, 1.2), degrade(3, 0, 20, 0, "#FFFBEC", "#D9BE98"))
        remplir(rect(4.0, 44.2, 15.6, 0.9), "#F6E6C6")
        for x in (5.4, 8.8, 14.8, 18.2):
            fut(x, 32.4, 44.4, 0.72)
        remplir(rect(3.8, 30.2, 6.6, 1.3), degrade(3, 0, 11, 0, "#FFFBEC", "#D9BE98"))
        remplir(rect(13.2, 30.2, 6.6, 1.3), degrade(13, 0, 20, 0, "#FFFBEC", "#D9BE98"))
        remplir(
            trace((3.4, 30.4), (7.0, 27.8), (10.4, 29.8), (9.8, 30.4)),
            degrade(3, 0, 10, 0, "#FFFBEC", "#D9BE98"),
        )
        for x, h in ((25.0, 39.4), (28.6, 41.4)):
            fut(x, h, 46.4, 0.62, h < 40)

    # 1.4 -- Lac salé ----------------------------------------------------------

    def lac():
        alea = random.Random(1080)
        remplir(
            rect(-1, 59.8, 102, 38),
            degrade(
                0, 60, 0, 94, "#FFF2E2", "#FFC4C4", "#F29AB8", "#A88ACE", "#5E7EC4"
            ),
        )
        remplir(
            trace(
                (-2, 59.0),
                (20, 60.4, 44, 60.6),
                (72, 61.6, 102, 60.2),
                (102, 63.0),
                (70, 64.4, 44, 62.6),
                (18, 62.0, -2, 63.2),
            ),
            degrade(0, 59, 0, 64, "#C8C27E", "#FFFFFF"),
        )
        reflets(SOLEIL[0], 63, 92, ("#FFFFFF", "#FFF6D9", "#FFE2D2"), alea, 190, 1.9)
        vagues(64, 94, ("#FFFFFF", "#FFE2E6", "#8E7EC4"), alea, 170, -1, 101)
        for x, y, l in ((6, 71.4, 9), (58, 69.0, 8), (33, 66.4, 6)):  # croûtes de sel
            remplir(
                trace(
                    (x - l, y),
                    (x - 0.4 * l, y - 0.9, x + 0.3 * l, y - 0.6),
                    (x + 0.8 * l, y - 0.5, x + l, y + 0.2),
                    (x + 0.2 * l, y + 0.9, x - 0.4 * l, y + 0.7),
                    (x - 0.8 * l, y + 0.6, x - l, y),
                ),
                rgba("#FFFFFF", 225),
            )

    def flamant(x, y, e, sens=1, leve=False, bas=False):
        """Flamant rose ; bas : bec dans l'eau."""
        rose, vif, pale, ombre = "#FFC4CE", "#F2607E", "#FFF2F2", "#E2889E"
        with repere(x, y, e, 0, sens):
            for k in range(5):  # reflet
                remplir(
                    rect(-2.6 + 0.5 * (k % 2), 0.8 + 1.0 * k, 5.2 - 0.7 * k, 0.4),
                    rgba("#F2789A", 130 - 22 * k),
                )
            # Pattes
            ligne(-0.4, -11.6, -0.8, -5.6, "#E2607E", 0.52)
            ligne(-0.8, -5.6, -0.4, 0, "#E2607E", 0.46)
            ovale(-0.8, -5.6, 0.45, 0.42, "#C8405E")
            if leve:
                ligne(1.4, -11.6, 3.4, -7.4, "#E2607E", 0.5)
                ligne(3.4, -7.4, -0.2, -6.6, "#E2607E", 0.42)
            else:
                ligne(1.4, -11.6, 1.8, -5.8, "#E2607E", 0.52)
                ligne(1.8, -5.8, 1.4, 0, "#E2607E", 0.46)
                ovale(1.8, -5.8, 0.45, 0.42, "#C8405E")
            for k in range(5):
                plume(-5.0, -14.0, 148 + 9 * k, 4.6, 1.1, (vif, "#3A2432", rose)[k % 3])
            if bas:
                axe = lisser(
                    [
                        (1.0, -14.6),
                        (6.6, -17.8),
                        (9.4, -12.0),
                        (7.6, -6.4),
                        (8.4, -2.6),
                    ],
                    11,
                )
                tx, ty, ta = 8.4, -2.4, 78
            else:
                axe = lisser(
                    [
                        (1.0, -14.6),
                        (7.2, -17.4),
                        (6.6, -22.0),
                        (3.4, -25.6),
                        (4.4, -30.4),
                        (6.8, -31.2),
                    ],
                    11,
                )
                tx, ty, ta = 6.8, -31.0, 14
            remplir(
                ruban(axe, (3.4, 2.0, 1.4, 1.25, 1.25, 1.4)),
                degrade(3, 0, 9, 0, pale, rose, ombre),
            )
            corps = trace(
                (4.6, -17.6),
                (5.4, -13.2, 1.8, -11.4),
                (-3.0, -10.2, -6.4, -13.2),
                (-5.2, -17.4, 0.4, -18.4),
                (3.0, -18.8, 4.6, -17.6),
            )
            remplir(corps, degrade(0, -18.6, 0, -11, pale, rose, ombre))
            for k in range(8):
                plume(
                    1.8 - 0.5 * k,
                    -16.4 + 0.24 * k,
                    156 + 3.4 * k,
                    6.4 - 0.2 * k,
                    1.3,
                    (vif, "#FF8EA0", rose)[k % 3],
                    pale,
                )
            with repere(tx, ty, 1, ta):
                ovale(0.4, 0, 1.55, 1.25, degrade(0, -1.2, 0, 1.2, pale, rose))
                remplir(
                    trace(
                        (1.4, -0.9),
                        (3.6, -0.9, 4.0, 1.0),
                        (4.0, 2.4, 3.2, 3.0),
                        (2.8, 1.4, 1.4, 0.9),
                    ),
                    degrade(1.4, 0, 4, 0, "#FFDCE0", "#F2788E"),
                )
                remplir(
                    trace(
                        (3.4, 0.5),
                        (4.1, 1.0, 4.0, 2.2),
                        (3.8, 2.8, 3.2, 3.1),
                        (2.9, 2.0, 2.9, 1.4),
                    ),
                    "#241822",
                )
                ovale(0.8, -0.3, 0.32, 0.32, "#F2D23E")
                ovale(0.8, -0.3, 0.17, 0.17, "#1A1018")

    # 1.5 -- Monastère Saint-Nicolas-des-Chats ---------------------------------

    def monastere(x, y, e):
        alea = random.Random(327)
        clair, moyen, sombre = "#FFF2D2", "#E9C89C", "#A8806E"
        with repere(x, y, e):
            halo(0, 0.4, 19, 1.3, "#8E6A5E", 150)
            for px, h, l in (
                (-19, 8.4, 2.2),
                (17.4, 9.6, 2.4),
                (20.6, 7.8, 2.0),
            ):  # cyprès
                remplir(
                    trace(
                        (px - l / 2, 0.2),
                        (px - l * 0.7, -h * 0.5, px, -h * 1.3),
                        (px + l * 0.7, -h * 0.5, px + l / 2, 0.2),
                    ),
                    degrade(px - l / 2, 0, px + l / 2, 0, "#5E9E5A", "#1E5642"),
                )
            # Aile à arcades
            remplir(rect(-17, -6.8, 16, 7), degrade(-17, 0, -1, 0, clair, moyen))
            remplir(
                trace((-17.8, -6.6), (-16.6, -8.4), (-1, -8.4), (-1, -6.6)),
                degrade(0, -8.4, 0, -6.6, "#F29A68", "#C86248"),
            )
            for k in range(5):
                px = -15.2 + 3.1 * k
                remplir(
                    trace(
                        (px - 1.1, 0.2),
                        (px - 1.1, -3.4),
                        (px - 1.0, -4.9, px, -5.2),
                        (px + 1.0, -4.9, px + 1.1, -3.4),
                        (px + 1.1, 0.2),
                    ),
                    degrade(0, -5, 0, 0, "#5E3E4E", "#9E6E62"),
                )
            # Église
            remplir(
                trace(
                    (-1.4, 0.2), (-1.4, -9.4), (6.0, -14.8), (13.4, -9.4), (13.4, 0.2)
                ),
                degrade(-1.4, 0, 13.4, 0, clair, moyen, sombre),
            )
            with decoupe(rect(-1.4, -12, 14.8, 12.2)):
                for _ in range(nombre(70)):
                    px, py = alea.uniform(-1, 13), alea.uniform(-9.4, 0)
                    remplir(
                        rect(px, py, alea.uniform(0.6, 1.3), 0.5),
                        rgba(alea.choice(("#FFFBEA", "#B8907A", "#D9B088")), 140),
                    )
            for s in (-1, 1):
                remplir(
                    trace(
                        (6 + 8.4 * s, -8.6), (6, -14.6), (6, -16.0), (6 + 8.4 * s, -9.9)
                    ),
                    "#D2704E" if s < 0 else "#A84E42",
                )
            remplir(
                trace(
                    (3.8, 0.2),
                    (3.8, -4.6),
                    (3.9, -6.8, 6, -7.2),
                    (8.1, -6.8, 8.2, -4.6),
                    (8.2, 0.2),
                ),
                "#FFF6E0",
            )
            remplir(
                trace(
                    (4.5, 0.2),
                    (4.5, -4.4),
                    (4.6, -6.0, 6, -6.4),
                    (7.4, -6.0, 7.5, -4.4),
                    (7.5, 0.2),
                ),
                degrade(0, -6.4, 0, 0, "#6E4236", "#A8683E"),
            )
            ovale(6, -10.0, 1.1, 1.1, "#5E4A6E")
            for k in range(6):
                a = math.tau * k / 6
                ligne(
                    6,
                    -10.0,
                    6 + 1.1 * math.cos(a),
                    -10 + 1.1 * math.sin(a),
                    "#FFF6E0",
                    0.16,
                )
            remplir(
                trace((4.4, -14.6), (4.4, -18.4), (6, -20.2, 7.6, -18.4), (7.6, -14.6)),
                degrade(4.4, 0, 7.6, 0, clair, sombre),
            )
            remplir(
                trace((5.2, -15.2), (5.2, -17.6), (6, -18.6, 6.8, -17.6), (6.8, -15.2)),
                "#7E9ECA",
            )
            remplir(
                trace((5.4, -15.8), (5.7, -17.2, 6, -17.4), (6.3, -17.2, 6.6, -15.8)),
                "#D2A03E",
            )
            ligne(6, -19.6, 6, -22.4, "#6E5A5E", 0.3)
            ligne(5.2, -21.4, 6.8, -21.4, "#6E5A5E", 0.3)

    # 1.6 -- Rive et chats -----------------------------------------------------

    def rive():
        alea = random.Random(9)
        sol = trace(
            (46, 97), (50, 90.4, 58, 87.0), (72, 81.4, 88, 79.8), (102, 78.8), (102, 97)
        )
        remplir(sol, degrade(0, 79, 0, 95, "#F6E2AE", "#C8C06E", "#7E9E52"))
        with decoupe(sol):
            herbes(
                170,
                (50, 82, 101, 95),
                2.2,
                ("#F2EA9E", "#7EA24E", "#4E7E46", "#B8C45E"),
                alea,
                0.5,
            )
        muret = trace(
            (58, 95), (58.6, 88.6), (66, 87.6), (78, 87.0), (102, 86.4), (102, 95)
        )
        moellons(
            muret,
            (57, 86, 102, 95.4),
            3.6,
            2.0,
            ("#FFEFCC", "#E9CBA2", "#D9B08E", "#C89A80"),
            "#8E6A62",
            5,
        )
        ligne(58.6, 88.5, 102, 86.3, rgba("#FFFBEA", 220), 0.4)
        for x, y in (
            (49.6, 93.4),
            (52.6, 91.8),
            (55.4, 93.8),
            (56.4, 90.6),
        ):  # cyclamens de Chypre
            for a in (-26, 4, 30):
                t = math.radians(a)
                hx, hy = x + 3.6 * math.sin(t), y - 3.6 * math.cos(t)
                courbe(x, y, x, y - 2, hx, hy, "#A8485E", 0.24)
                for b in (-36, 0, 36):
                    with repere(hx, hy, 1, a + b):
                        remplir(
                            trace((0, 0.3), (-0.6, -0.8, 0, -1.7), (0.6, -0.8, 0, 0.3)),
                            degrade(0, -1.7, 0, 0.3, "#FFFFFF", "#F28EC4"),
                        )

    def chat(x, y, e, sens, robe, tons, yeux, dort=False):
        """Chat du monastère. robe : uni, tigre, calico ou pie."""
        clair, moyen, sombre = tons
        with repere(x, y, e, 0, sens):
            halo(0, 0.2, 5.6, 0.7, "#6E4E4E", 170)
            if dort:
                forme = trace(
                    (-6.4, 0),
                    (-7.4, -4.4, -2.6, -5.0),
                    (2.2, -5.6, 5.0, -3.2),
                    (6.4, -1.4, 5.4, 0),
                    (0, 0.7, -6.4, 0),
                )
                tx, ty = 4.4, -2.6
            else:
                queue = lisser(
                    [(-2.8, -0.8), (-6.0, -1.0), (-6.6, -4.6), (-4.8, -6.8)], 8
                )
                remplir(
                    ruban(queue, (1.6, 1.5, 1.35, 1.0)),
                    degrade(0, -7, 0, 0, sombre, moyen),
                )
                ovale(-4.8, -6.8, 0.5, 0.5, sombre)
                forme = trace(
                    (-3.8, 0),
                    (-5.0, -4.2, -2.6, -7.4),
                    (-1.6, -9.6, -1.4, -11.4),
                    (1.8, -11.8),
                    (2.8, -8.8, 2.8, -5.6),
                    (3.0, -2.4, 3.4, 0),
                    (0, 0.6, -3.8, 0),
                )
                tx, ty = 0.5, -12.6
            remplir(forme, degrade(-4, 0, 4, 0, clair, moyen, sombre))
            with decoupe(forme):
                if robe == "tigre":
                    for k in range(8):
                        yy = -10.4 + 1.3 * k
                        courbe(
                            -5.4,
                            yy + 0.8,
                            -3.0,
                            yy - 0.3,
                            -1.0,
                            yy + 0.8,
                            rgba(sombre, 220),
                            0.52,
                        )
                elif robe == "calico":
                    ovale(-3.0, -6.4, 2.2, 2.6, "#F29A4E")
                    ovale(-2.6, -1.6, 2.4, 1.9, "#3A2A34")
                    ovale(2.4, -7.6, 1.3, 1.9, "#3A2A34")
                elif robe == "pie":
                    halo(1.2, -6.4, 2.4, 4.0, "#FFFFFF", 255)
                    halo(1.2, -6.4, 2.0, 3.4, "#FFFFFF", 255)
            if not dort:
                for px in (0.3, 2.2):  # pattes avant
                    remplir(
                        trace(
                            (px - 0.75, -5.6),
                            (px - 0.75, -0.6),
                            (px - 1.0, 0.5, px, 0.5),
                            (px + 1.0, 0.5, px + 0.75, -0.6),
                            (px + 0.75, -5.6),
                        ),
                        degrade(
                            0,
                            -5.6,
                            0,
                            0,
                            rgba(clair, 0),
                            "#FFFFFF" if robe != "uni" else clair,
                        ),
                    )
            with repere(tx, ty, 1.05, 4):
                for s in (-1, 1):
                    remplir(
                        trace((0.7 * s, -2.0), (2.4 * s, -4.4), (2.9 * s, -1.0)),
                        degrade(0, -4.4, 0, -1, sombre, moyen),
                    )
                    remplir(
                        trace((1.2 * s, -2.0), (2.2 * s, -3.4), (2.45 * s, -1.4)),
                        "#F2A8A8",
                    )
                tete = trace(
                    (0, -2.7),
                    (2.2, -2.7, 2.9, -0.8),
                    (3.2, 1.0, 1.8, 2.0),
                    (0, 2.9, -1.8, 2.0),
                    (-3.2, 1.0, -2.9, -0.8),
                    (-2.2, -2.7, 0, -2.7),
                )
                remplir(tete, degrade(-3, 0, 3, 0, clair, moyen, sombre))
                with decoupe(tete):
                    if robe == "tigre":
                        for s in (-1, 0, 1):
                            ligne(0.7 * s, -2.7, 0.55 * s, -1.4, sombre, 0.32)
                        for s in (-1, 1):
                            courbe(
                                3.0 * s, 0.2, 2.2 * s, 0.2, 1.9 * s, 0.6, sombre, 0.3
                            )
                    elif robe == "calico":
                        ovale(-1.9, -1.8, 1.8, 1.7, "#F29A4E")
                        ovale(2.0, -2.0, 1.5, 1.4, "#3A2A34")
                    halo(0, 1.4, 1.7, 1.2, "#FFFFFF", 235)
                for s in (-1, 1):
                    if dort:
                        courbe(
                            0.6 * s, -0.1, 1.2 * s, 0.4, 1.8 * s, -0.1, "#2A1A24", 0.26
                        )
                    else:
                        ovale(1.2 * s, -0.2, 0.72, 0.66, yeux)
                        ovale(1.2 * s, -0.2, 0.26, 0.56, "#140E16")
                        ovale(1.0 * s, -0.45, 0.16, 0.16, "#FFFFFF")
                    for k in range(3):
                        courbe(
                            0.8 * s,
                            1.1,
                            2.6 * s,
                            0.7 + 0.5 * k,
                            4.2 * s,
                            0.6 + 0.8 * k,
                            rgba("#FFFFFF", 235),
                            0.1,
                        )
                    courbe(0, 1.2, 0.35 * s, 1.7, 0.85 * s, 1.4, "#5E3A42", 0.17)
                remplir(trace((-0.36, 0.7), (0.36, 0.7), (0, 1.15)), "#E2788A")

    def frise():
        """Mosaïque romaine : tresse et poissons en tesselles."""
        remplir(rect(-1, 94.8, 102, 7), "#FFF4DC")
        p = 0.74
        motif = ("...a...b", "..aca.b.", ".accca..", "..aca.b.", "...a...b")
        teintes = {"a": "#C8483E", "b": "#2E6E8E", "c": "#E2A83E"}
        alea = random.Random(20)
        for i in range(138):
            for j in range(7):
                if j in (0, 6):
                    c = ("#3A3242", "#FFF4DC")[(i // 2) % 2] if j == 0 else "#3A3242"
                else:
                    c = teintes.get(
                        motif[j - 1][i % 8], alea.choice(("#FFFBEE", "#F2E2C2"))
                    )
                remplir(rect(-1 + p * i, 94.9 + p * j, p * 0.88, p * 0.88), c)

    # 1.7 -- Drapeau -----------------------------------------------------------

    def drapeau():
        l, h = 22.0, 11.0
        with cadre_drapeau(l, h):
            union_jack(l, h)

    # 1.8 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        patrouille()
        baie()
        kourion()
        lac()
        monastere(66.0, 65.0, 0.72)
        for x, y, e, s, b in (
            (49, 67.4, 0.3, 1, False),
            (52.6, 66.4, 0.28, -1, True),
            (40.6, 68.4, 0.32, 1, True),
            (45, 65.8, 0.26, -1, False),
            (36.8, 66.0, 0.27, 1, False),
            (90, 70.4, 0.34, -1, False),
            (94.6, 71.6, 0.36, -1, True),
            (86, 72.4, 0.38, 1, False),
            (57, 72.6, 0.4, -1, False),
        ):
            flamant(x, y, e, s, False, b)
        flamant(52.6, 82.0, 0.84, -1, False, True)
        flamant(10.4, 87.6, 1.16, 1, True)
        flamant(25.4, 91.6, 1.3, 1)
        rive()
        chat(66.0, 88.6, 0.96, 1, "tigre", ("#FFD29A", "#F2A052", "#C86A2E"), "#8EC84E")
        chat(
            78.4, 87.8, 0.96, -1, "calico", ("#FFFFFF", "#F6EEE6", "#D9CCD2"), "#FFC83E"
        )
        chat(
            91.4,
            87.2,
            1.0,
            -1,
            "uni",
            ("#6E6A86", "#3E3A52", "#221E30"),
            "#F2D24E",
            True,
        )
        frise()
        assombrir_bords("#1E2E6E", 70)
        drapeau()
    finally:
        painter.restore()
