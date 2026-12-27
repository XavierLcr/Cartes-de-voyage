################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.091 – Grèce                                                              #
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


def draw_greece_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    Au-dessus de l'eau, Santorin et ses dômes bleus, des dauphins et le Parthénon. En
    dessous, l'épave d'Anticythère : relié à son caïque, un pêcheur d'éponges tombe en 1901
    sur la plus ancienne « machine à calculer » connue. Un poulpe sort d'une amphore
    mycénienne où l'on a peint... un poulpe ; la frise est une grecque.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (49.0, 12.0)
    SURFACE = 52.0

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

    # 1.2 -- Ciel et mer Égée --------------------------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 44),
            degrade(0, 0, 0, 42, "#0A5ACE", "#2E92F0", "#8ED2FA", "#E8F8FF"),
        )
        halo(*SOLEIL, 40, 28, "#FFFBD2", 230)
        rayons(*SOLEIL, 34, 110, "#FFFFF0", 58)
        ovale(*SOLEIL, 4.4, 4.4, "#FFFFF2")
        alea = random.Random(776)
        for x, y, l, h in ((66, 8, 9, 2.0), (37, 23, 6, 1.0), (95, 13, 7, 1.8)):
            nuage(x, y, l, h, "#FFFFFF", "#F2FAFF", "#A2D2F2", alea, 30)
        volee(((57, 22, 0.8), (60.4, 19.6, 0.7), (54.2, 18.6, 0.6)), "#FFFFFF")
        for x, y, l, c in (
            (60, 40.4, 14, "#8EB2DE"),
            (47, 40.6, 9, "#7EA2D6"),
        ):  # îles au loin
            remplir(
                trace(
                    (x - l, y + 0.4),
                    (x - 0.5 * l, y - 2.6, x - 0.1 * l, y - 2.0),
                    (x + 0.3 * l, y - 3.8, x + 0.5 * l, y - 1.6),
                    (x + 0.8 * l, y - 0.6, x + l, y + 0.4),
                ),
                c,
            )

    def mer():
        alea = random.Random(480)
        remplir(
            rect(-1, 40.6, 102, 14),
            degrade(0, 40.6, 0, 53, "#2E86DE", "#1E9ED8", "#3EC8DE"),
        )
        vagues(41, 53, ("#FFFFFF", "#A2ECF6", "#0E5EB2"), alea, 130)
        reflets(49, 41, 52, ("#FFFFFF", "#FFF9C8"), alea, 34, 1.5)

    # 1.3 -- Santorin ----------------------------------------------------------

    def maison(x, y, l, h, forme, volet="#1E62CE"):
        blanc = degrade(x, 0, x + l, 0, "#B8C8EE", "#EEF4FF", "#FFFFFF")
        if forme == 1:  # toit en berceau
            remplir(
                trace(
                    (x, y),
                    (x, y - 0.55 * h),
                    (x, y - 1.12 * h, x + l / 2, y - 1.12 * h),
                    (x + l, y - 1.12 * h, x + l, y - 0.55 * h),
                    (x + l, y),
                ),
                blanc,
            )
            courbe(
                x + 0.1 * l,
                y - 0.72 * h,
                x + 0.5 * l,
                y - 1.3 * h,
                x + 0.92 * l,
                y - 0.66 * h,
                "#FFFFFF",
                0.34,
            )
        else:
            remplir(rect(x, y - h, l, h), blanc)
            remplir(rect(x - 0.2, y - h - 0.3, l + 0.4, 0.6), "#FFFFFF")
            ligne(x, y - h + 0.5, x + l, y - h + 0.5, rgba("#7E96D2", 150), 0.18)
        px = x + 0.3 * l
        remplir(
            trace(
                (px - 0.6, y),
                (px - 0.6, y - 1.8),
                (px, y - 2.7, px + 0.6, y - 1.8),
                (px + 0.6, y),
            ),
            volet,
        )
        remplir(rect(x + 0.6 * l, y - 0.62 * h, 0.9, 1.2), volet)
        ligne(
            x + 0.6 * l + 0.45,
            y - 0.62 * h,
            x + 0.6 * l + 0.45,
            y - 0.62 * h + 1.2,
            "#FFFFFF",
            0.14,
        )

    def eglise(x, y, e):
        """Chapelle à dôme bleu et son clocher à jour."""
        blanc = degrade(-5, 0, 5, 0, "#A8BCEA", "#EEF4FF", "#FFFFFF")
        with repere(x, y, e):
            remplir(rect(-6.0, -4.6, 12.0, 4.8), blanc)
            remplir(trace((-4.6, -4.4), (-4.4, -8.4), (4.4, -8.4), (4.6, -4.4)), blanc)
            for px in (-2.9, 0, 2.9):
                remplir(
                    trace(
                        (px - 0.55, -5.0),
                        (px - 0.55, -6.6),
                        (px, -7.6, px + 0.55, -6.6),
                        (px + 0.55, -5.0),
                    ),
                    "#1E4EA8",
                )
            remplir(rect(-4.9, -8.9, 9.8, 0.7), "#FFFFFF")
            dome = trace((-4.6, -8.8), (-4.8, -13.6, 0, -13.8), (4.8, -13.6, 4.6, -8.8))
            remplir(dome, degrade(-5, -13, 5, -9, "#0E3EA2", "#1E6EE2", "#7EC2FF"))
            courbe(1.0, -13.0, 3.6, -12.4, 3.8, -9.8, rgba("#FFFFFF", 200), 0.5)
            remplir(rect(-0.5, -14.6, 1.0, 1.0), "#FFFFFF")
            ligne(0, -17.4, 0, -14.4, "#FFFFFF", 0.4)
            ligne(-0.9, -16.4, 0.9, -16.4, "#FFFFFF", 0.4)

    def clocher(x, y, e):
        with repere(x, y, e):
            blanc = degrade(-3, 0, 3, 0, "#A8BCEA", "#F2F6FF", "#FFFFFF")
            mur = trace(
                (-3.2, 0),
                (-3.2, -6.2),
                (-2.0, -6.2),
                (-2.0, -9.2),
                (0, -11.4, 2.0, -9.2),
                (2.0, -6.2),
                (3.2, -6.2),
                (3.2, 0),
            )
            remplir(mur, blanc)
            for px, py in ((-1.6, -2.4), (1.6, -2.4), (0, -6.6)):
                remplir(
                    trace(
                        (px - 0.9, py),
                        (px - 0.9, py - 1.8),
                        (px, py - 3.2, px + 0.9, py - 1.8),
                        (px + 0.9, py),
                    ),
                    "#5EB2EE",
                )
                ovale(px, py - 1.2, 0.55, 0.6, "#D89A3E")
            ligne(0, -13.2, 0, -10.2, "#FFFFFF", 0.4)
            ligne(-0.8, -12.4, 0.8, -12.4, "#FFFFFF", 0.4)

    def moulin(x, y, e):
        with repere(x, y, e):
            remplir(
                trace((-3.4, 0), (-2.8, -8.0), (2.8, -8.0), (3.4, 0)),
                degrade(-3, 0, 3, 0, "#A8BCEA", "#EEF4FF", "#FFFFFF"),
            )
            remplir(
                trace((-3.6, -7.8), (0, -11.8), (3.6, -7.8), (0, -7.0, -3.6, -7.8)),
                degrade(-3, 0, 3, 0, "#7E5A4E", "#D8A87E"),
            )
            remplir(
                trace((-0.7, 0), (-0.7, -2.2), (0, -3.2, 0.7, -2.2), (0.7, 0)),
                "#1E62CE",
            )
            for k in range(12):
                a = math.tau * k / 12
                b = a + math.tau / 24
                ligne(
                    0,
                    -8.6,
                    6.0 * math.cos(a),
                    -8.6 + 6.0 * math.sin(a),
                    "#6E4A3E",
                    0.24,
                )
                if k % 2:
                    remplir(
                        trace(
                            (1.6 * math.cos(a), -8.6 + 1.6 * math.sin(a)),
                            (5.8 * math.cos(a), -8.6 + 5.8 * math.sin(a)),
                            (4.6 * math.cos(b), -8.6 + 4.6 * math.sin(b)),
                        ),
                        "#FFF9EA",
                    )
            ovale(0, -8.6, 0.6, 0.6, "#5E3A2E")

    def santorin():
        alea = random.Random(1628)
        falaise = trace(
            (-2, 56),
            (-2, 24),
            (12, 23, 22, 26.6),
            (32, 30, 38, 36),
            (44, 41, 47.4, 45),
            (49.6, 48, 50, 56),
        )
        remplir(falaise, degrade(0, 26, 0, 54, "#E2A886", "#B25E4E", "#6E3646"))
        with decoupe(falaise):
            for k in range(9):  # couches volcaniques
                y = 41.4 + 1.6 * k
                courbe(
                    -2,
                    y + 1.0,
                    22,
                    y - 2.0,
                    52,
                    y + 2.0,
                    rgba(("#F2C29A", "#5E2A3E", "#D2705A")[k % 3], 130),
                    0.6,
                )
            for _ in range(nombre(60)):
                x, y = alea.uniform(-2, 49), alea.uniform(41, 53)
                ligne(
                    x,
                    y,
                    x + alea.uniform(-0.5, 0.5),
                    y + alea.uniform(1, 3),
                    rgba(alea.choice(("#4E2438", "#FFCEA2")), 110),
                    0.3,
                )
        halo(24, 53.0, 26, 0.9, "#FFFFFF", 210)
        for x, y, l, h, f in (
            (-1, 29.6, 5.6, 4.6, 0),
            (4.8, 28.8, 5.0, 4.4, 1),
            (15.8, 30.2, 5.4, 4.6, 0),
            (21.4, 31.4, 4.6, 3.8, 1),
        ):
            maison(x, y, l, h, f)
        moulin(29.6, 33.4, 0.82)
        eglise(11.6, 35.8, 0.96)
        for x, y, l, h, f in (
            (-1.4, 35.4, 6.0, 4.8, 1),
            (18.4, 36.4, 5.6, 4.8, 0),
            (24.2, 37.4, 5.0, 4.2, 1),
            (31.8, 38.6, 5.2, 4.4, 0),
        ):
            maison(x, y, l, h, f, ("#1E62CE", "#E2465E")[x == 24.2])
        eglise(28.4, 42.4, 0.66)
        clocher(4.0, 41.2, 0.86)
        for x, y, l, h, f in (
            (7.4, 41.8, 6.4, 5.0, 0),
            (14.6, 42.6, 6.0, 4.8, 1),
            (20.8, 43.0, 4.6, 4.2, 0),
            (33.6, 43.4, 5.0, 4.0, 1),
            (38.8, 44.2, 4.6, 3.6, 0),
            (-1.6, 43.2, 5.0, 4.0, 0),
        ):
            maison(x, y, l, h, f)
        for k in range(9):  # escalier de la falaise
            x = 26.0 + (2.2 if k % 2 else 0)
            ligne(
                x,
                43.6 + 0.95 * k,
                28.2 - (2.2 if k % 2 else 0),
                44.5 + 0.95 * k,
                "#FFF2E2",
                0.4,
            )
        for x, y, rx, ry in (
            (1.6, 36.6, 2.6, 1.6),
            (17.2, 38.0, 2.0, 1.4),
            (13.0, 43.4, 2.6, 1.3),
            (33.0, 44.0, 2.2, 1.1),
            (23.4, 32.2, 1.6, 1.0),
        ):
            feuillu(x, y, rx, ry, "#8E1E6E", "#E23E9E", "#FF9ED2", alea, 0.6)

    # 1.4 -- Acropole ----------------------------------------------------------

    def acropole():
        alea = random.Random(438)
        roc = trace(
            (57, 56),
            (58.4, 48.4),
            (61.4, 44.6),
            (62.0, 39.6),
            (65.0, 37.4),
            (66.4, 34.4),
            (102, 33.6),
            (102, 56),
        )
        remplir(roc, degrade(57, 34, 96, 56, "#FFEAC2", "#E8BE92", "#A87E7E"))
        with decoupe(roc):
            for _ in range(nombre(80)):
                x, y = alea.uniform(58, 102), alea.uniform(35, 53)
                l = alea.uniform(1.2, 4)
                remplir(
                    trace(
                        (x, y),
                        (x + alea.uniform(0.6, 2.4), y + 0.3 * l),
                        (x + alea.uniform(-0.6, 0.8), y + l),
                    ),
                    rgba(alea.choice(("#8E6276", "#FFF6DC", "#C2927E")), 130),
                )
            moellons(
                rect(66, 33.4, 37, 3.6),
                (66, 33.4, 102, 37.2),
                2.2,
                0.9,
                ("#FFEAC8", "#E8C8A2", "#D2AE92"),
                "#9E7A72",
                3,
            )
        for x, y, rx, ry in (
            (64.4, 46.8, 3.2, 1.8),
            (74.0, 45.0, 3.4, 1.8),
            (85.6, 44.0, 3.8, 1.9),
            (97.4, 45.6, 3.6, 2.2),
            (60.6, 51.0, 3.4, 1.4),
            (79.6, 49.6, 4.4, 1.8),
            (92.0, 50.4, 4.6, 1.8),
        ):
            feuillu(x, y, rx, ry, "#4E7E5E", "#8EAE6E", "#D2DE9E", alea, 0.6)
        for x, y, h in ((69.0, 47.6, 7.0), (70.8, 48.2, 5.4), (90.4, 47.6, 7.4)):
            remplir(
                trace(
                    (x - 0.13 * h, y),
                    (x - 0.16 * h, y - 0.55 * h, x, y - h),
                    (x + 0.16 * h, y - 0.55 * h, x + 0.13 * h, y),
                ),
                degrade(x - 1, 0, x + 1, 0, "#6EA25E", "#1E5E4A"),
            )
        halo(80, 53.0, 24, 0.9, "#FFFFFF", 210)

    def parthenon(x, y, e):
        clair, moyen, ombre = "#FFF8E2", "#F2D6A8", "#C29A86"
        with repere(x, y, e):
            l = 16.0
            for k in range(3):  # degrés
                remplir(
                    rect(
                        -l - 1.8 + 0.6 * k, -0.9 - 0.8 * k, 2 * (l + 1.8 - 0.6 * k), 1.0
                    ),
                    degrade(-l, 0, l, 0, clair, moyen, ombre),
                )
                ligne(
                    -l - 1.8 + 0.6 * k,
                    -0.1 - 0.8 * k,
                    l + 1.8 - 0.6 * k,
                    -0.1 - 0.8 * k,
                    rgba("#8E6A72", 130),
                    0.16,
                )
            remplir(
                rect(-l + 0.6, -14.6, 2 * l - 1.2, 12.2),
                degrade(0, -14.6, 0, -2.4, "#7E5E7A", "#C29A92"),
            )
            for k in range(6):  # colonnes intérieures
                px = -10.6 + 4.24 * k
                remplir(
                    trace(
                        (px - 0.9, -2.4),
                        (px - 0.75, -14),
                        (px + 0.75, -14),
                        (px + 0.9, -2.4),
                    ),
                    degrade(px - 0.9, 0, px + 0.9, 0, "#D8B49E", "#A07A86"),
                )
            remplir(
                rect(-1.6, -12.4, 3.2, 10),
                degrade(0, -12, 0, -2.4, "#8ECAF2", "#D8EEFA"),
            )
            for k in range(8):  # façade dorique
                px = -l + 1.2 + (2 * l - 2.4) * k / 7
                fut = trace(
                    (px - 1.25, -2.4),
                    (px - 1.24, -8, px - 0.95, -13.4),
                    (px + 0.95, -13.4),
                    (px + 1.24, -8, px + 1.25, -2.4),
                )
                remplir(
                    fut,
                    degrade(px - 1.25, 0, px + 1.25, 0, clair, "#FFFDF2", moyen, ombre),
                )
                for d in (-0.75, -0.25, 0.3, 0.8):
                    ligne(
                        px + d, -2.5, px + 0.78 * d, -13.2, rgba("#A87E7E", 120), 0.14
                    )
                remplir(
                    trace(
                        (px - 0.95, -13.3),
                        (px + 0.95, -13.3),
                        (px + 1.5, -14.2),
                        (px - 1.5, -14.2),
                    ),
                    clair,
                )
                remplir(
                    rect(px - 1.6, -14.8, 3.2, 0.7),
                    degrade(px - 1.6, 0, px + 1.6, 0, clair, moyen),
                )
            remplir(
                rect(-l - 0.5, -16.6, 2 * l + 1.0, 1.9),
                degrade(-l, 0, l, 0, clair, moyen, ombre),
            )  # architrave
            remplir(
                rect(-l - 0.5, -18.6, 2 * l + 1.0, 2.1),
                degrade(-l, 0, l, 0, moyen, "#E2BE98", "#B28A82"),
            )
            for k in range(15):  # triglyphes
                px = -l + 2 * l * k / 14
                for d in (-0.42, 0, 0.42):
                    ligne(px + d, -18.4, px + d, -16.8, clair, 0.26)
            ligne(-l - 0.5, -16.6, l + 0.5, -16.6, rgba("#8E6A72", 150), 0.18)
            corniche = trace(
                (-l - 1.3, -18.5), (-l - 1.3, -19.4), (l + 1.3, -19.4), (l + 1.3, -18.5)
            )
            remplir(corniche, degrade(-l, 0, l, 0, "#FFFFFF", clair, moyen))
            # Fronton brisé
            remplir(
                trace(
                    (-l - 0.8, -19.4),
                    (-6.4, -23.0),
                    (-0.6, -24.8),
                    (0.4, -23.4),
                    (1.6, -23.8),
                    (2.2, -21.8),
                    (3.4, -22.4),
                    (4.2, -20.8),
                    (6.0, -21.0),
                    (6.6, -19.4),
                ),
                degrade(-l, 0, 6, 0, clair, moyen, "#D8AE8E"),
            )
            remplir(
                trace(
                    (-l + 3.2, -19.8),
                    (-6.2, -22.2),
                    (-1.0, -23.6),
                    (0.0, -21.4),
                    (-0.4, -19.8),
                ),
                degrade(0, -24, 0, -20, "#B28A8E", "#D8B296"),
            )
            for px, h in (
                (-9.4, 1.2),
                (-6.8, 1.9),
                (-4.2, 2.4),
                (-2.0, 2.8),
            ):  # figures sculptées
                remplir(
                    trace(
                        (px - 0.8, -19.8),
                        (px - 0.6, -19.8 - 0.6 * h),
                        (px + 0.6, -19.8 - 0.6 * h),
                        (px + 0.8, -19.8),
                    ),
                    clair,
                )
                ovale(px, -19.8 - 0.78 * h, 0.44, 0.5, clair)
            remplir(
                trace(
                    (l - 2.6, -19.4),
                    (l - 1.6, -20.8),
                    (l + 0.2, -20.4),
                    (l + 1.0, -19.4),
                ),
                moyen,
            )

    # 1.5 -- Dauphins et caïque ------------------------------------------------

    def dauphin(x, y, e, angle):
        """Dauphin commun, au flanc blond."""
        with repere(x, y, e, angle):
            corps = trace(
                (9.8, 4.2),
                (8.6, 2.7, 7.5, 2.3),
                (6.8, -0.6, 3.4, -2.2),
                (2.4, -2.7, 1.2, -2.9),
                (0.6, -5.2, -1.8, -6.0),
                (-1.2, -4.4, -1.4, -2.8),
                (-5.2, -2.0, -8.0, 1.4),
                (-10.0, 0.4, -11.8, 1.6),
                (-10.2, 2.4, -9.0, 2.8),
                (-9.8, 4.4, -9.0, 6.0),
                (-7.4, 4.6, -6.9, 2.7),
                (-4.0, 1.0, 0.4, 1.2),
                (4.4, 1.6, 6.6, 4.4),
                (8.2, 5.1, 9.8, 4.2),
            )
            remplir(corps, degrade(0, -4, 0, 4, "#5E7EB2", "#3E5A92", "#2A3E72"))
            with decoupe(corps):
                remplir(
                    trace(
                        (8.6, 4.8),
                        (6.0, 1.6, 2.6, 0.4),
                        (-2.0, -0.8, -7.0, 2.2),
                        (-3, 5),
                        (6, 6),
                    ),
                    "#F2F8FF",
                )
                remplir(
                    trace(
                        (6.4, 1.4),
                        (4.0, -1.2, 0.0, -1.4),
                        (0.4, 0.2, 2.8, 0.7),
                        (4.8, 1.0, 6.4, 1.4),
                    ),
                    "#F2D28E",
                )
                courbe(2.6, -1.7, 5.6, -1.0, 7.0, 1.6, rgba("#FFFFFF", 150), 0.34)
            remplir(
                trace((3.6, 1.2), (3.0, 3.8, 0.6, 5.0), (0.4, 2.8, 1.6, 0.9)), "#2A3E72"
            )
            ovale(6.3, 1.7, 0.36, 0.36, "#101626")
            ovale(6.2, 1.6, 0.12, 0.12, "#FFFFFF")
            courbe(9.4, 4.1, 8.2, 3.9, 7.2, 3.2, "#1E2E56", 0.2)

    def gerbe(x, y, l, graine):
        alea = random.Random(graine)
        halo(x, y, l, 1.4, "#FFFFFF", 235)
        for _ in range(nombre(26)):
            a = math.radians(alea.uniform(-165, -15))
            d = l * alea.uniform(0.3, 1.0)
            ovale(x + d * math.cos(a), y + 0.8 * d * math.sin(a), 0.36, 0.36, "#FFFFFF")

    def caique(x, y, e):
        with repere(x, y, e):
            for k in range(3):
                courbe(
                    -13 - k,
                    1.0 + 0.5 * k,
                    0,
                    2.4 + 0.5 * k,
                    13 + k,
                    1.0 + 0.5 * k,
                    rgba("#FFFFFF", 130),
                    0.3,
                )
            coque = trace(
                (-12.0, -4.6),
                (-6, -2.0, 2, -2.2),
                (8, -2.4, 12.4, -5.6),
                (12.0, 0.4, 7.4, 2.8),
                (0, 4.0, -6.8, 2.8),
                (-11.2, 0.4, -12.0, -4.6),
            )
            remplir(coque, degrade(0, -5, 0, 3, "#FFFFFF", "#F2F6FF", "#B8C8E6"))
            with decoupe(coque):
                remplir(
                    rect(-13, 0.3, 26, 5), degrade(0, 0.3, 0, 3.6, "#D83E4E", "#7E1E46")
                )
                courbe(-12.4, -3.4, 0, -0.2, 12.6, -4.4, "#1E62CE", 1.0)
                courbe(-12.4, -2.4, 0, 0.8, 12.6, -3.4, "#FFC93E", 0.3)
            courbe(-12.2, -4.7, 0, -1.2, 12.6, -5.7, "#8E5236", 0.5)
            ligne(12.3, -5.4, 12.9, -7.2, "#8E5236", 0.7)
            remplir(
                rect(4.0, -7.0, 4.8, 4.4), degrade(4, 0, 9, 0, "#FFFFFF", "#C8D4F0")
            )  # cabine
            remplir(rect(3.6, -7.5, 5.6, 0.7), "#1E62CE")
            remplir(rect(5.0, -6.1, 1.2, 1.3), "#3E7EC2")
            remplir(rect(6.8, -6.1, 1.2, 1.3), "#3E7EC2")
            ligne(1.6, -2.4, 1.6, -14.0, "#8E5236", 0.44)
            for a in ((-11.6, -4.8), (12.4, -5.8)):
                ligne(1.6, -13.6, *a, "#5E4A56", 0.12)
            with repere(1.6, -13.8, 0.29):  # pavillon
                for k in range(9):
                    remplir(
                        rect(0, 1.15 * k, 15.6, 1.16), ("#0D5EAF", "#FFFFFF")[k % 2]
                    )
                remplir(rect(0, 0, 5.8, 5.8), "#0D5EAF")
                remplir(rect(2.3, 0, 1.2, 5.8), "#FFFFFF")
                remplir(rect(0, 2.3, 5.8, 1.2), "#FFFFFF")
            # Pompe à air et son servant
            remplir(rect(-5.6, -4.8, 3.0, 2.8), "#A8623E")
            ovale(-4.1, -4.8, 1.5, 1.5, "#5E3A3A")
            ovale(-4.1, -4.8, 1.05, 1.05, "#D89A4E")
            remplir(
                trace((-9.4, -2.6), (-9.6, -7.4, -8.0, -7.8), (-6.4, -7.6, -6.6, -2.4)),
                "#FFFFFF",
            )
            for k in range(3):
                ligne(-9.4, -6.8 + 1.4 * k, -6.6, -6.8 + 1.4 * k, "#1E4EA2", 0.44)
            remplir(
                ruban(
                    lisser([(-7.8, -7.0), (-6.4, -5.6), (-4.4, -5.9)], 6),
                    (0.7, 0.6, 0.4),
                ),
                "#D8986E",
            )
            ovale(-8.0, -9.2, 1.35, 1.5, "#D8986E")
            remplir(
                trace(
                    (-9.6, -9.6),
                    (-9.6, -11.4, -8.0, -11.3),
                    (-6.6, -11.3, -6.4, -9.9),
                    (-5.6, -9.7),
                    (-6.6, -9.4),
                ),
                "#1E2E56",
            )
            remplir(
                trace((-8.2, -8.8), (-7.4, -9.0, -6.6, -8.6), (-7.4, -8.2)), "#3A2428"
            )

    # 1.6 -- Sous la surface ---------------------------------------------------

    def eau():
        """Coupe de la mer, avec ses rais de lumière."""
        alea = random.Random(1901)
        crete = [
            (
                0.5 * x,
                SURFACE + 0.66 * math.sin(0.17 * x + 0.6) + 0.24 * math.sin(0.41 * x),
            )
            for x in range(-4, 209)
        ]
        volume = trace((-2, 102), *crete, (102, 102))
        remplir(
            volume, degrade(0, 52, 0, 95, "#4ED6E2", "#1EA6D2", "#1470B2", "#0E3E82")
        )
        with decoupe(volume):
            for x1, l, x2, a in (
                (15, 4, -8, 55),
                (30, 5, 16, 60),
                (42.5, 3.5, 36, 60),
                (52, 4, 55, 60),
                (62, 5, 78, 55),
                (77, 4, 104, 50),
            ):
                remplir(
                    trace((x1, 51), (x1 + l, 51), (x2 + 2.4 * l, 98), (x2, 98)),
                    degrade(0, 52, 0, 92, rgba("#E2FFFA", a), rgba("#E2FFFA", 0)),
                )
            for contour in (
                trace((-2, 50), (7, 52), (5.4, 60), (2.0, 66), (3.2, 74), (-2, 84)),
                trace(
                    (102, 50),
                    (91, 52),
                    (94.6, 58),
                    (93.8, 64),
                    (97.4, 70),
                    (96.8, 78),
                    (102, 84),
                ),
            ):
                remplir(contour, degrade(0, 52, 0, 84, "#7E6E8E", "#3E4E82"))
            for k in range(nombre(60)):
                x, y = alea.uniform(0, 100), alea.uniform(55, 88)
                ovale(x, y, 0.16, 0.16, rgba("#FFFFFF", 130))
        trait(trace(*crete, ferme=False), "#FFFFFF", 0.6)
        trait(
            trace(*[(x, y + 1.1) for x, y in crete], ferme=False),
            rgba("#D2FFFA", 150),
            0.5,
        )

    def fond():
        alea = random.Random(65)
        remplir(
            trace(
                (-2, 98),
                (-2, 85),
                (14, 82.4, 34, 85.0),
                (54, 87.4, 70, 84.6),
                (88, 82.0, 102, 84.4),
                (102, 98),
            ),
            degrade(0, 82, 0, 96, "#A8C2B2", "#7EA2A8", "#4E7E9A"),
        )
        # Tambours de colonnes et chapiteau ionique, au loin
        for x, y, a, l in ((94.6, 80.6, -14, 13), (62.4, 84.0, 5, 6)):
            with repere(x, y, 1, a):
                remplir(
                    rect(-l / 2, -2.4, l, 4.8),
                    degrade(0, -2.4, 0, 2.4, "#E2F2EE", "#A2C6CE", "#5E86A6"),
                )
                for k in range(6):
                    ligne(
                        -l / 2,
                        -2.0 + 0.8 * k,
                        l / 2,
                        -2.0 + 0.8 * k,
                        rgba("#4E769A", 150),
                        0.2,
                    )
                ovale(-l / 2, 0, 1.0, 2.4, "#D2E8E6")
                ovale(-l / 2, 0, 0.5, 1.3, "#A2C6CE")
        with repere(91.6, 90.2, 0.94, 10):
            teinte = degrade(0, -6, 0, 2, "#F2FAF2", "#A2C6CE")
            remplir(rect(-3.2, -2.6, 6.4, 5.6), teinte)
            for k in range(5):
                ligne(
                    -2.6 + 1.3 * k, -2.4, -2.6 + 1.3 * k, 3, rgba("#4E769A", 130), 0.24
                )
            remplir(
                trace((-5.0, -5.6), (5.0, -5.6), (5.0, -3.6), (0, -2.0, -5.0, -3.6)),
                teinte,
            )
            remplir(rect(-5.6, -6.6, 11.2, 1.2), "#F2FAF2")
            for s in (-1, 1):
                ovale(4.6 * s, -3.4, 2.1, 2.1, "#D2E8E6")
                ovale(4.6 * s, -3.4, 1.4, 1.4, "#8EB2C2")
                ovale(4.6 * s, -3.4, 0.7, 0.7, "#F2FAF2")
        for x, y, a, e in (
            (45.4, 85.0, 74, 0.5),
            (71.6, 85.6, -62, 0.46),
            (4.0, 86.4, 24, 0.5),
        ):  # amphores de transport
            with repere(x, y, e, a):
                remplir(
                    trace(
                        (-1.8, -13),
                        (1.8, -13),
                        (1.6, -9.4),
                        (5.2, -7.0, 4.4, -1.0),
                        (3.0, 6.0, 0, 9.0),
                        (-3.0, 6.0, -4.4, -1.0),
                        (-5.2, -7.0, -1.6, -9.4),
                    ),
                    degrade(-5, 0, 5, 0, "#E2B892", "#B27E6E", "#6E566E"),
                )
                for s in (-1, 1):
                    courbe(
                        1.7 * s, -12.0, 5.2 * s, -12.0, 4.0 * s, -6.6, "#C2907A", 0.9
                    )
        for x, y, h, n in (
            (36.6, 88.6, 8.6, 7),
            (99.0, 88, 10, 6),
            (3.0, 90, 9, 5),
        ):  # posidonies
            for k in range(n):
                d = k - n / 2
                courbe(
                    x + 0.5 * d,
                    y + 3,
                    x + 0.9 * d + 1.2,
                    y - 0.5 * h,
                    x + 1.3 * d + 1.6 * math.sin(k),
                    y - h * alea.uniform(0.7, 1.05),
                    ("#1E8E72", "#3EB87E", "#14706A")[k % 3],
                    0.8,
                )
        for _ in range(nombre(26)):
            rx = alea.uniform(0.4, 1.1)
            ovale(
                alea.uniform(0, 100),
                alea.uniform(88, 94),
                rx,
                0.5 * rx,
                alea.choice(("#E2F2DC", "#5E8E9E", "#C2D8C2")),
            )

    def poissons():
        alea = random.Random(12)
        for k in range(17):  # banc de bogues
            x, y = 47 + 1.9 * k + alea.uniform(-1, 1), 59.4 + 2.6 * math.sin(
                0.5 * k
            ) + alea.uniform(-1.4, 1.4)
            with repere(x, y, alea.uniform(0.7, 1.0), 6 * math.cos(0.5 * k)):
                remplir(
                    trace(
                        (1.6, 0),
                        (0.4, -0.9, -1.2, -0.1),
                        (-2.2, -0.8),
                        (-2.0, 0),
                        (-2.2, 0.8),
                        (-1.2, 0.1),
                        (0.4, 0.9, 1.6, 0),
                    ),
                    degrade(0, -0.8, 0, 0.8, "#6EA2D2", "#F6FFFF"),
                )
                ligne(-1.0, 0, 1.0, 0, "#FFD24E", 0.16)
                ovale(1.0, -0.12, 0.14, 0.14, "#101626")

    # 1.7 -- Poulpe et amphore mycénienne --------------------------------------

    def amphore(x, y, e):
        argile, clair, sombre, brun = "#F2D2A0", "#FFF0CC", "#B28262", "#4A2630"
        with repere(x, y, e):
            halo(0, 0.4, 10, 1.6, "#1E3E6E", 190)
            for s in (-1, 1):  # anses
                anse = trace(
                    (7.0 * s, -19.6), (10.8 * s, -21.0, 10.4 * s, -16.8), ferme=False
                )
                trait(anse, brun, 1.7)
                trait(anse, "#8E5A4E", 0.7)
            panse = trace(
                (-3.4, 0),
                (3.4, 0),
                (3.6, -3.4, 7.2, -8.4),
                (11.8, -14.4, 8.8, -18.6),
                (6.8, -21.4, 3.8, -22.2),
                (-3.8, -22.2),
                (-6.8, -21.4, -8.8, -18.6),
                (-11.8, -14.4, -7.2, -8.4),
                (-3.6, -3.4, -3.4, 0),
            )
            remplir(
                panse, degrade(-10, 0, 10, 0, sombre, argile, clair, argile, sombre)
            )
            with decoupe(panse):
                for h, ep in (
                    (-0.8, 2.4),
                    (-3.4, 0.5),
                    (-4.6, 0.5),
                    (-5.8, 0.5),
                    (-20.6, 0.5),
                ):
                    courbe(-11, h - 0.4, 0, h + 1.0, 11, h - 0.4, brun, ep)
                # Poulpe peint
                for s in (-1, 1):
                    for points, w in (
                        (
                            (
                                (0.8, -11.6),
                                (3.4, -9.4),
                                (6.4, -11.0),
                                (6.0, -13.6),
                                (4.2, -13.2),
                                (4.8, -11.9),
                            ),
                            0.72,
                        ),
                        (
                            (
                                (1.2, -13.0),
                                (3.0, -14.8),
                                (4.6, -17.2),
                                (7.2, -17.4),
                                (7.2, -15.2),
                                (5.9, -15.6),
                            ),
                            0.66,
                        ),
                        (
                            (
                                (0.5, -11.0),
                                (1.4, -7.9),
                                (4.2, -7.2),
                                (4.8, -8.9),
                                (3.4, -9.0),
                            ),
                            0.6,
                        ),
                    ):
                        axe = lisser([(px * s, py) for px, py in points], 6)
                        remplir(ruban(axe, (w, 0.8 * w, 0.5 * w, 0.2)), brun)
                        for px, py in axe[3::4]:
                            ovale(px, py + 0.1, 0.16, 0.16, argile)
                remplir(
                    trace(
                        (-1.6, -11.6),
                        (-2.2, -13.6, -1.5, -14.6),
                        (-2.6, -18.0, 0, -18.6),
                        (2.6, -18.0, 1.5, -14.6),
                        (2.2, -13.6, 1.6, -11.6),
                        (0, -9.8, -1.6, -11.6),
                    ),
                    brun,
                )
                for s in (-1, 1):
                    ovale(0.85 * s, -13.4, 0.72, 0.72, clair)
                    ovale(0.85 * s, -13.4, 0.32, 0.32, brun)
                halo(4.6, -15, 3, 5, "#FFFFFF", 70)
            col = trace(
                (-3.8, -21.8),
                (-3.2, -24.4, -4.6, -27.0),
                (4.6, -27.0),
                (3.2, -24.4, 3.8, -21.8),
                (0, -21.0, -3.8, -21.8),
            )
            remplir(col, degrade(-4, 0, 4, 0, "#2E1624", "#7E4E4E", "#3A1E2A"))
            ovale(0, -27.2, 5.6, 1.5, "#5E3640")
            ovale(0, -27.4, 4.6, 1.0, "#1E101C")

    def poulpe():
        vif, clair, sombre = "#F2603E", "#FFB07E", "#A82E3A"
        teinte = degrade(10, 54, 34, 90, clair, vif, "#D8443E", sombre)
        dessous = "#FFD2B2"

        def bras(points, w, cote):
            axe = lisser(points, 9)
            largeurs = [w * (1 - k / 6) ** 0.8 + 0.14 for k in range(7)]
            remplir(
                ruban([(px + 0.3, py + 0.6) for px, py in axe], largeurs),
                rgba("#0E2E5E", 90),
            )
            remplir(ruban(axe, largeurs), teinte)
            n = len(axe) - 1
            for k in range(8, n, 2):  # ventouses
                (xa, ya), (xb, yb) = axe[k - 1], axe[k + 1]
                d = math.hypot(xb - xa, yb - ya) or 1
                q = w * (1 - k / n) ** 0.8 + 0.14
                px, py = (
                    axe[k][0] - cote * 0.66 * q * (yb - ya) / d,
                    axe[k][1] + cote * 0.66 * q * (xb - xa) / d,
                )
                ovale(px, py, 0.34 * q + 0.08, 0.34 * q + 0.08, dessous)
                ovale(px, py, 0.15 * q, 0.15 * q, sombre)

        # Bras du fond, posés sur le bord du col
        bras(
            [
                (18.4, 66.4),
                (11.4, 61.6),
                (5.4, 62.4),
                (4.8, 67.4),
                (8.4, 68.0),
                (8.6, 65.6),
            ],
            1.9,
            1,
        )
        bras(
            [
                (25.0, 66.0),
                (32.0, 61.0),
                (38.6, 60.8),
                (41.4, 65.2),
                (38.0, 67.6),
                (36.4, 65.2),
            ],
            1.9,
            -1,
        )
        # Manteau
        manteau = trace(
            (17.4, 69.0),
            (14.6, 65.4, 15.6, 62.2),
            (12.8, 55.6, 18.4, 54.0),
            (23.6, 52.6, 28.0, 55.2),
            (31.6, 58.6, 27.6, 62.4),
            (28.8, 65.6, 26.0, 69.0),
            (21.6, 71.0, 17.4, 69.0),
        )
        remplir(manteau, teinte)
        with decoupe(manteau):
            alea = random.Random(8)
            halo(18.6, 57.0, 5.0, 3.2, "#FFD8B2", 170)
            for _ in range(nombre(46)):
                px, py = alea.uniform(13, 30), alea.uniform(54, 68)
                ovale(
                    px,
                    py,
                    alea.uniform(0.2, 0.6),
                    alea.uniform(0.2, 0.5),
                    rgba(alea.choice((sombre, "#FFC29A", "#D8443E")), 130),
                )
            halo(22, 69.8, 7, 1.8, sombre, 110)
        # Bras de devant, qui retombent autour de l'amphore
        bras(
            [
                (18.6, 68.0),
                (12.0, 68.6),
                (9.6, 74.6),
                (12.0, 80.4),
                (8.4, 86.0),
                (3.6, 85.0),
                (4.4, 81.8),
            ],
            2.1,
            1,
        )
        bras(
            [
                (25.4, 68.0),
                (32.0, 67.6),
                (35.0, 73.4),
                (32.4, 80.0),
                (35.6, 86.6),
                (42.4, 87.6),
                (45.0, 83.6),
                (42.0, 82.2),
            ],
            2.2,
            -1,
        )
        bras(
            [(20.6, 68.8), (17.4, 71.0), (15.4, 74.4), (17.2, 77.2), (15.6, 79.6)],
            1.5,
            1,
        )
        bras(
            [(23.6, 68.8), (27.4, 71.6), (28.6, 75.4), (26.6, 78.0), (28.8, 80.2)],
            1.5,
            -1,
        )
        # Membrane entre les bras, puis les yeux
        remplir(
            trace(
                (15.2, 66.0),
                (21.6, 63.4, 28.0, 66.0),
                (29.0, 69.4, 26.8, 70.8),
                (24.0, 70.6, 21.8, 72.2),
                (19.6, 70.6, 16.8, 70.8),
                (14.4, 69.4, 15.2, 66.0),
            ),
            teinte,
        )
        for x1, x2 in ((18.6, 19.4), (21.8, 21.8), (25.0, 24.2)):
            courbe(x1, 67.0, x1, 69.0, x2, 70.6, rgba(sombre, 120), 0.3)
        for px in (17.6, 25.6):
            ovale(px, 63.6, 2.3, 2.1, teinte)
            ovale(px, 63.4, 1.75, 1.6, "#FFE6A2")
            ovale(px, 63.4, 1.5, 1.36, "#F2B23E")
            ovale(px, 63.6, 1.12, 0.62, "#1A0E1E")
            ovale(px - 0.5, 62.9, 0.4, 0.38, "#FFFFFF")
            courbe(px - 2.1, 62.9, px, 60.7, px + 2.1, 62.9, sombre, 0.5)

    # 1.8 -- Scaphandrier et machine d'Anticythère -----------------------------

    def engrenage(x, y, r, n, c, clair, rayons_, angle=0):
        points = []
        for k in range(4 * n):
            a = math.radians(angle) + math.tau * k / (4 * n)
            q = r if k % 4 in (1, 2) else 0.88 * r
            points.append((x + q * math.cos(a), y + q * math.sin(a)))
        remplir(trace(*points), c)
        jante = QPainterPath()
        jante.addEllipse(QPointF(x, y), 0.76 * r, 0.76 * r)
        trait(jante, clair, 0.1 * r)
        if rayons_:
            ovale(x, y, 0.68 * r, 0.68 * r, "#1E5E5E")
            for k in range(rayons_):
                a = math.radians(angle) + math.tau * k / rayons_
                ligne(
                    x,
                    y,
                    x + 0.76 * r * math.cos(a),
                    y + 0.76 * r * math.sin(a),
                    clair,
                    0.2 * r,
                )
        ovale(x, y, 0.2 * r, 0.2 * r, clair)

    def machine(x, y, e):
        halo(x, y - 1, 12 * e, 10 * e, "#FFE98E", 190)
        with repere(x, y, e, -9):
            halo(0, 6.4, 8, 1.4, "#1E3E6E", 190)
            plaque = trace(
                (-6.4, 5.8),
                (-7.4, 1.0),
                (-6.2, -4.6),
                (-2.4, -6.6),
                (3.0, -6.2),
                (6.6, -3.0),
                (7.2, 2.4),
                (5.4, 6.2),
            )
            remplir(plaque, degrade(-7, -6, 7, 6, "#8EE2B8", "#3E9E8A", "#1E5E62"))
            with decoupe(plaque):
                alea = random.Random(87)
                for _ in range(nombre(46)):
                    ovale(
                        alea.uniform(-7, 7),
                        alea.uniform(-6, 6),
                        alea.uniform(0.3, 0.9),
                        alea.uniform(0.2, 0.7),
                        rgba(alea.choice(("#C2F6D2", "#1E5E62", "#D8A24E")), 150),
                    )
            engrenage(-0.4, 0, 5.2, 26, "#C28A3E", "#FFDC7E", 4, 20)
            engrenage(4.2, 3.4, 2.4, 14, "#A87236", "#F2C25E", 0)
            engrenage(3.6, -3.4, 1.7, 11, "#A87236", "#FFDC7E", 0, 10)
        for px, py, r in (
            (x - 6, y - 8.6, 1.0),
            (x + 4.6, y - 9.4, 1.4),
            (x + 7.4, y - 5.0, 0.8),
        ):  # éclats
            remplir(etoile(px, py, r, 0.22, 4), "#FFFFFF")

    def scaphandrier(x, y, e):
        toile, claire, ombre, cuivre = "#E2C89A", "#FFF0C8", "#B2937E", "#D8803E"
        with repere(x, y, e, 0, -1):
            halo(0, 0.4, 8, 1.4, "#1E3E6E", 190)
            # Jambe et bras du fond
            remplir(
                trace(
                    (-3.4, -11),
                    (0.4, -11),
                    (-0.8, -5.6, -3.4, -1.6),
                    (-6.8, -1.8),
                    (-5.8, -6.4, -3.4, -11),
                ),
                ombre,
            )
            remplir(
                trace((-7.4, -2.4), (-3.0, -2.0), (-2.4, 0.2), (-7.8, 0.2)), "#4E4660"
            )
            remplir(
                ruban(
                    lisser([(-2.8, -18.0), (-6.4, -15.4), (-6.0, -11.2)], 8),
                    (1.9, 1.6, 1.2),
                ),
                ombre,
            )
            for k in range(3):  # filet d'éponges
                ovale(
                    -6.2 + 1.1 * (k - 1),
                    -8.0 + 0.8 * (k % 2),
                    1.4,
                    1.3,
                    ("#F2B85E", "#E29E4E", "#FFD07E")[k],
                )
            trait(
                trace(
                    (-6.0, -11.4),
                    (-8.8, -8.0, -7.2, -6.2),
                    (-5.0, -5.6, -4.0, -7.2),
                    (-4.4, -9.6, -6.0, -11.4),
                ),
                "#6E5A5E",
                0.24,
            )
            ovale(-6.0, -10.8, 1.25, 1.1, "#D8A282")
            # Combinaison
            corps = trace(
                (-4.0, -18.8),
                (-5.0, -14.0, -3.8, -9.6),
                (-1.0, -8.4, -0.6, -8.0),
                (0.2, -5.0, 0.4, -1.8),
                (4.4, -1.8),
                (5.2, -6.0, 4.2, -9.8),
                (5.0, -14.0, 4.0, -18.8),
                (0, -20.4, -4.0, -18.8),
            )
            remplir(corps, degrade(-5, 0, 5, 0, ombre, toile, claire))
            with decoupe(corps):
                for px, py, l in (
                    (0.4, -12.4, 3.6),
                    (1.0, -10.6, 3.4),
                    (2.2, -6.4, 2.2),
                    (2.4, -4.0, 2.2),
                ):
                    courbe(
                        px - l,
                        py,
                        px,
                        py + 1.0,
                        px + l,
                        py - 0.4,
                        rgba("#8E6A62", 150),
                        0.3,
                    )
            remplir(
                trace((0.0, -2.4), (4.6, -2.4), (6.6, -1.0), (6.6, 0.3), (0.0, 0.3)),
                degrade(0, -2, 0, 0, "#8E86A2", "#3E3652"),
            )
            ligne(0.0, -1.0, 5.2, -1.0, cuivre, 0.5)
            remplir(rect(-4.4, -10.8, 8.8, 1.0), "#6E3E2E")
            ovale(1.4, -10.3, 0.8, 0.7, "#FFD27E")
            # Pèlerine de cuivre et casque
            remplir(
                trace(
                    (-4.6, -17.4),
                    (-3.8, -20.6, 0, -20.8),
                    (3.8, -20.6, 4.6, -17.4),
                    (0, -15.0, -4.6, -17.4),
                ),
                degrade(-4, 0, 4, 0, "#7E3A2E", cuivre, "#FFC282"),
            )
            for k in range(6):
                t = math.radians(20 + 28 * k)
                ovale(3.9 * math.cos(t), -18.0 + 2.0 * math.sin(t), 0.3, 0.3, "#FFE2A2")
            remplir(
                trace(
                    (-1.4, -14.6), (1.8, -14.6), (2.0, -12.0), (0.2, -11.0, -1.6, -12.0)
                ),
                "#5E566E",
            )
            ovale(
                0,
                -23.4,
                4.2,
                4.3,
                radial(1.4, -25.0, 6.4, "#FFE2A8", "#E29A52", "#9E4A32"),
            )
            ovale(-2.9, -23.2, 1.2, 1.5, "#7E3A2E")
            ovale(-2.9, -23.2, 0.8, 1.1, "#1E4E6E")
            ovale(1.7, -23.2, 2.3, 2.4, "#8E4632")
            ovale(1.8, -23.2, 1.85, 1.95, "#FFD28E")
            ovale(
                1.8,
                -23.2,
                1.5,
                1.6,
                degrade(0, -25, 3, -22, "#C2F6FF", "#3E8EB2", "#1E3E62"),
            )
            # Visage derrière le hublot
            ovale(2.0, -22.8, 1.0, 1.15, "#E2A882")
            for px in (1.75, 2.55):
                ovale(px, -23.2, 0.32, 0.36, "#FFFFFF")
                ovale(px + 0.08, -23.15, 0.17, 0.22, "#1E1220")
            remplir(
                trace(
                    (1.3, -22.2),
                    (1.8, -22.7, 2.15, -22.5),
                    (2.5, -22.7, 3.0, -22.2),
                    (2.5, -22.1, 2.15, -22.2),
                    (1.8, -22.1, 1.3, -22.2),
                ),
                "#3A2428",
            )
            ovale(2.15, -21.85, 0.26, 0.22, "#7E2E2E")
            courbe(0.8, -23.8, 1.2, -24.6, 2.0, -24.7, "#FFFFFF", 0.34)
            ovale(-0.2, -27.6, 0.9, 0.6, "#FFC282")
            # Bras tendu vers la trouvaille
            ovale(1.8, -17.4, 1.9, 1.9, toile)
            remplir(
                ruban(
                    lisser([(1.8, -17.4), (5.4, -14.0), (9.6, -11.0)], 8),
                    (1.9, 1.7, 1.1),
                ),
                degrade(1, 0, 10, 0, toile, claire),
            )
            ligne(8.6, -12.8, 9.6, -10.2, cuivre, 0.7)
            ovale(10.4, -10.6, 1.3, 1.1, "#F2BE94")
            for k in range(3):
                courbe(
                    11.0,
                    -11.0 + 0.6 * k,
                    12.2,
                    -10.8 + 0.6 * k,
                    12.6,
                    -10.0 + 0.5 * k,
                    "#F2BE94",
                    0.6,
                )

    def tuyau():
        """Du caïque au casque : l'air arrive par là."""
        chemin = trace(
            (66.4, 50.6),
            (68.0, 56, 83.0, 55, 80.6, 62.4),
            (79.6, 65.6, 77.6, 64.6, 76.6, 66.6),
            ferme=False,
        )
        trait(chemin, "#7E2E2E", 0.8)
        trait(chemin, "#E2705E", 0.4)
        alea = random.Random(3)
        for k in range(13):
            r = alea.uniform(0.3, 0.95)
            x, y = 73.0 + 1.4 * math.sin(1.7 * k) + 0.12 * k, 65.0 - 1.0 * k
            ovale(x, y, r, r, rgba("#E2FFFF", 120))
            ovale(x - 0.3 * r, y - 0.3 * r, 0.3 * r, 0.3 * r, "#FFFFFF")

    # 1.9 -- Frise et drapeau --------------------------------------------------

    def frise():
        """La grecque, tracée d'un seul trait."""
        remplir(rect(-1, 93.4, 102, 8), "#0D4EA2")
        u, points = 1.06, []
        for k in range(-1, 20):
            points += [
                (5 * k + dx, dy)
                for dx, dy in ((0, 4), (3, 4), (3, 2), (1, 2), (1, 0), (5, 0))
            ]
        grecque = trace(*[(u * px, 94.9 + u * py) for px, py in points], ferme=False)
        trait(grecque, "#0A3472", 1.0)
        trait(grecque, "#FFFFFF", 0.6)
        for y in (93.4, 99.9):
            remplir(rect(-1, y, 102, 0.62), "#FFC94E")

    def drapeau():
        l, h = 21.0, 14.0
        u = h / 18
        with cadre_drapeau(l, h):
            remplir(rect(0, 0, l, h), "#0D5EAF")
            for y in (2, 6, 10, 14):
                remplir(rect(0, y * u, l, 2 * u), "#FFFFFF")
            remplir(rect(0, 0, 10 * u, 10 * u), "#0D5EAF")
            remplir(rect(4 * u, 0, 2 * u, 10 * u), "#FFFFFF")
            remplir(rect(0, 4 * u, 10 * u, 2 * u), "#FFFFFF")

    # 1.10 -- Composition ------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        mer()
        acropole()
        parthenon(83.0, 34.4, 0.86)
        santorin()
        dauphin(53.6, 41.4, 0.74, -4)
        eau()
        gerbe(47.2, 51.6, 4.2, 5)
        fond()
        poissons()
        tuyau()
        caique(69.6, 51.0, 0.86)
        machine(58.4, 84.0, 0.92)
        scaphandrier(76.4, 91.4, 0.94)
        amphore(21.8, 95.4, 1.0)
        poulpe()
        frise()
        assombrir_bords("#06204E", 75)
        drapeau()
    finally:
        painter.restore()
