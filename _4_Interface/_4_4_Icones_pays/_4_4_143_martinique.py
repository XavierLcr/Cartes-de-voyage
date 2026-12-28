################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.143 – Martinique                                                         #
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


def draw_martinique_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    Régate de yoles rondes, voiliers sans lest ni dérive que l'équipage tient droits en se
    suspendant au-dessus de l'eau sur des perches, les « bois dressés ». À droite, le rocher
    du Diamant, que la Royal Navy hissa de canons et inscrivit sur ses rôles en 1804 comme
    s'il s'agissait d'un navire, le « HMS Diamond Rock » ; à gauche, la montagne Pelée. Au
    premier plan, une spectatrice en madras et, sur un balisier, la matoutou falaise,
    mygale arboricole qui ne vit qu'en Martinique. La frise est un tissu madras.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (54, 13)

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

    # 1.2 -- Ciel, Pelée et rocher du Diamant ----------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 50),
            degrade(0, 0, 0, 47, "#0E6EC2", "#3EB2EA", "#A2E8F2", "#FFF6D8"),
        )
        x, y = SOLEIL
        halo(x, y, 34, 26, "#FFF6CE", 210)
        rayons(x, y, 24, 84, "#FFFFFF", 48)
        ovale(x, y, 4.8, 4.8, radial(x, y, 4.8, "#FFFFFF", "#FFFBD8", "#FFE28E"))
        alea = random.Random(972)
        for px, py, l, h in ((66, 9, 8, 2.6), (90, 14, 9, 2.8), (37, 27, 6, 1.8)):
            nuage(px, py, l, h, "#FFFFFF", "#FFF2E2", "#9ED2EA", alea, 24)

    def pelee():
        alea = random.Random(1902)
        remplir(
            trace(
                (-2, 48),
                (-2, 41),
                (8, 37, 14, 31.4),
                (17, 28.0, 19.6, 25.6),
                (21.4, 24.4, 23.2, 25.0),
                (25.4, 24.2, 27.6, 26.0),
                (31, 30.6, 37, 35.4),
                (46, 41.6, 58, 43.8),
                (66, 45.6, 70, 48),
            ),
            degrade(0, 24, 0, 48, "#5E9E9E", "#4EA27E", "#6EC26E", "#C2E88E"),
        )
        for x1, y1, cx, cy, x2, y2 in (
            (21, 26.6, 17, 33, 7, 42),
            (23.4, 26.4, 23, 34, 19, 45),
            (26, 27, 29, 34, 33, 45),
            (28, 29, 36, 37, 46, 44.6),
            (18, 30, 12, 36, 1, 41),
        ):
            courbe(x1, y1, cx, cy, x2, y2, rgba("#2E6E6E", 130), 0.9)
            courbe(x1 + 0.9, y1, cx + 1, cy, x2 + 1.4, y2, rgba("#E2FFBE", 130), 0.5)
        nuage(24.4, 24.8, 9, 2.4, "#FFFFFF", "#FFFAF0", "#A8D2E2", alea, 24)
        x = 0.0
        while x < 62:  # Saint-Pierre et le rivage
            feuillu(x, 46.8, 2.6, 1.6, "#1E7E5A", "#3EAE62", "#B2E87E", alea, 0.6)
            x += 2.6
        for k in range(9):
            px = 5 + 3.6 * k
            remplir(rect(px, 45.2, 2.2, 1.8), ("#FFFFFF", "#FFE2A2", "#FFC2B2")[k % 3])
            remplir(
                trace((px - 0.3, 45.3), (px + 1.1, 44.1), (px + 2.5, 45.3)), "#E2583E"
            )

    def rocher_du_diamant(x, y, e):
        alea = random.Random(1804)
        with repere(x, y, e):
            contour = trace(
                (-17, 0.6),
                (-13.6, -3.4),
                (-11.4, -9.6),
                (-8.4, -13.0),
                (-6.4, -18.4),
                (-2.4, -22.8),
                (1.4, -24.4),
                (5.4, -24.0),
                (8.6, -19.6),
                (12.0, -13.0),
                (13.0, -5.4),
                (14.6, 0.6),
            )
            remplir(
                contour,
                degrade(-16, 0, 14, 0, "#FFF2DC", "#D8BEB2", "#9E8896", "#6A5E7E"),
            )
            with decoupe(contour):
                for _ in range(nombre(90)):
                    px, py = alea.uniform(-15, 13), alea.uniform(-22, 0)
                    l = alea.uniform(1.5, 4)
                    remplir(
                        trace(
                            (px, py),
                            (px + 0.4 * l, py - l),
                            (px + 0.7 * l, py + 0.3 * l),
                        ),
                        rgba(
                            alea.choice(("#FFFFFF", "#7E6A82", "#C29E8E", "#5E5276")),
                            110,
                        ),
                    )
                remplir(
                    trace((-6.0, 1), (-5.0, -5.6, -2.8, -6.4), (-0.6, -5.6, 0.2, 1)),
                    "#4E3E5E",
                )  # grotte marine
            for px, py, rx, ry in (
                (-10.6, -9.0, 2.6, 1.6),
                (-6.4, -16.0, 2.8, 1.8),
                (-2.0, -21.4, 3.0, 1.8),
                (3.0, -23.2, 3.8, 1.7),
                (8.0, -18.4, 2.4, 1.8),
                (5.0, -12.0, 2.6, 1.5),
                (11.0, -9.4, 1.8, 1.4),
            ):
                feuillu(px, py, rx, ry, "#1E6E52", "#3EA25E", "#B2E07E", alea, 0.6)
            for px, py, s in (
                (-8.8, -12.6, -1),
                (10.2, -17.0, 1),
            ):  # batteries oubliées
                with repere(px, py, 1.3, -8 * s, s):
                    remplir(
                        trace((-2.6, 1.4), (-2.0, 0.5), (1.6, 0.5), (2.0, 1.4)),
                        "#7E5A4E",
                    )
                    remplir(
                        trace((-2.0, -0.62), (2.8, -0.42), (2.8, 0.42), (-2.0, 0.62)),
                        "#2A2A42",
                    )
                    remplir(rect(2.5, -0.6, 0.6, 1.2), "#2A2A42")
                    ovale(-0.8, 0.8, 0.72, 0.72, "#5E3A32")
                    ovale(-0.8, 0.8, 0.3, 0.3, "#C28E6E")
            for k in range(6):
                courbe(
                    -18 + 5.6 * k,
                    1.0,
                    -15 + 5.6 * k,
                    -0.6,
                    -12 + 5.6 * k,
                    1.0,
                    "#FFFFFF",
                    0.7,
                )

    def mer():
        painter.fillRect(
            QRectF(0, 47.6, 100, 54),
            degrade(
                0, 47.6, 0, 94, "#1E8EC6", "#2EB8D2", "#4EDCD2", "#12A2B2", "#0E6E96"
            ),
        )
        alea = random.Random(4)
        vagues(49, 92, ("#D2FFF6", "#0E6EA2", "#8EF2E6", "#0E7EA8"), alea, 150, -2, 102)
        reflets(SOLEIL[0], 48.6, 62, ("#FFFFFF", "#FFF6CE"), alea, 30, 8)

    # 1.3 -- Yole ronde --------------------------------------------------------

    def petite_yole(x, y, e, c1, c2):
        with repere(x, y, e):
            remplir(
                trace((-5.6, -1.0), (0, -0.2, 6.4, -1.4), (5.0, 0.9), (-4.8, 0.9)), c2
            )
            remplir(
                trace((1.8, -1.2), (1.4, -8.4), (-4.6, -10.4), (-5.4, -2.0)),
                degrade(-5, 0, 2, 0, "#FFFFFF", c1),
            )
            remplir(trace((1.8, -4.2), (1.6, -6.2), (-4.9, -7.2), (-5.1, -4.6)), c2)
            for k in range(5):
                ligne(-3.4 + 1.5 * k, -0.6, -4.2 + 1.5 * k, 1.2, "#8E5A3E", 0.26)
                ovale(-4.2 + 1.5 * k, 0.4, 0.42, 0.5, "#5E3228")
            courbe(-7, 1.6, 0, 0.8, 7, 1.6, "#FFFFFF", 0.4)

    def equipier(x, y, e, maillot, graine):
        """Coursier suspendu à son bois dressé, cramponné à l'écoute."""
        peau, clair, sombre = (
            ("#7E4632", "#B8744E", "#4A2228"),
            ("#A2623E", "#D8966A", "#5E2E30"),
            ("#5E3228", "#96583E", "#381A22"),
        )[graine % 3]
        with repere(x, y, e, -13):
            for d in (-0.8, 0.8):  # jambes tendues vers le plat-bord
                remplir(
                    ruban(
                        lisser([(d, 0), (d + 1.8, -2.4), (d + 3.4, -5.6)], 6),
                        (1.1, 0.95, 0.7),
                    ),
                    "#2E3E7E",
                )
            torse = trace(
                (-2.6, 0.9),
                (-3.2, -4.0, -2.8, -7.2),
                (0, -8.8, 2.8, -7.2),
                (3.2, -4.0, 2.6, 0.9),
                (0, 1.9, -2.6, 0.9),
            )
            remplir(
                torse,
                degrade(
                    -3,
                    0,
                    3,
                    0,
                    mix(maillot, "#FFFFFF", 0.35),
                    maillot,
                    mix(maillot, "#2A0E2E", 0.3),
                ),
            )
            with decoupe(torse):
                ligne(-4, -2.6, 4, -2.6, "#FFFFFF", 1.5)
                ligne(-4, -2.6, 4, -2.6, "#12A27E", 0.6)
                remplir(etoile(0, -5.6, 1.1), "#FFC82E")
            ligne(-1.7, 1.5, 1.7, 1.5, "#5E3228", 1.3)  # bout de la perche
            ligne(-1.7, 1.2, 1.7, 1.2, "#F2C28E", 0.5)
            for s in (-1, 1):
                m = ruban(
                    lisser(
                        [
                            (2.5 * s, -6.6),
                            (3.7 * s, -8.4),
                            (2.3 * s, -11.6),
                            (1.9 + 0.5 * s, -14.2),
                        ],
                        6,
                    ),
                    (0.95, 0.85, 0.7, 0.55),
                )
                m.addEllipse(QPointF(2.5 * s, -6.6), 0.95, 0.95)
                m.setFillRule(Qt.FillRule.WindingFill)
                remplir(m, degrade(-3, 0, 3, 0, clair, peau, sombre))
            ovale(1.9, -14.4, 1.0, 0.7, peau)
            remplir(rect(-0.8, -9.4, 1.6, 1.8), sombre)
            ovale(-0.3, -11.0, 1.9, 2.2, degrade(-2.2, 0, 1.6, 0, clair, peau, sombre))
            if graine % 2:
                remplir(
                    trace(
                        (-2.3, -11.4),
                        (-2.4, -13.7, -0.3, -13.7),
                        (1.8, -13.7, 1.7, -11.2),
                        (-0.3, -12.2, -2.3, -11.4),
                    ),
                    "#FFFFFF" if graine % 4 == 1 else "#FFC82E",
                )
            else:
                remplir(
                    trace(
                        (-2.2, -11.2),
                        (-2.5, -13.6, -0.3, -13.5),
                        (1.9, -13.6, 1.6, -11.0),
                        (0.6, -12.4, -2.2, -11.2),
                    ),
                    "#1E1018",
                )
            for px in (-1.2, 0.2):
                ovale(px, -11.0, 0.32, 0.36, "#FFFFFF")
                ovale(px, -10.98, 0.18, 0.24, "#1A0C12")
            remplir(
                trace(
                    (-1.4, -10.0), (-0.5, -9.7, 0.5, -10.0), (-0.4, -8.9, -1.4, -10.0)
                ),
                "#FFFFFF",
            )

    def yole(x, y, e):
        maillots, bois = "#E2283E", "#D8965A"
        alea = random.Random(14)
        with repere(x, y, e, -4):
            ovale(0, 4.8, 36, 2.6, rgba("#0E4E7E", 150))
            # Mât, livarde et voile
            ligne(12.4, -1, 10.4, -43, "#8E5A3E", 1.1)
            ligne(12.0, -1, 10.0, -43, "#F2C28E", 0.34)
            voile = trace(
                (11.2, -6.4),
                (7.0, -24, 10.2, -40.8),
                (-6, -46.4, -21.4, -47.6),
                (-29.4, -28, -27.0, -8.0),
                (-8, -4.4, 11.2, -6.4),
            )
            remplir(voile, degrade(-27, 0, 11, 0, "#FFFFFF", "#FFF6E2", "#F2DCC2"))
            with decoupe(voile):
                soleil_y = -24
                for k in range(20):
                    a1, a2 = math.pi * (k - 0.25) / 10, math.pi * (k + 0.25) / 10
                    remplir(
                        trace(
                            (-8, soleil_y),
                            (-8 + 50 * math.cos(a1), soleil_y + 50 * math.sin(a1)),
                            (-8 + 50 * math.cos(a2), soleil_y + 50 * math.sin(a2)),
                        ),
                        ("#FFC82E", "#FF8E2E")[k % 2],
                    )
                remplir(
                    trace((-32, -12.6), (-10, -9.4, 14, -12.4), (14, 0), (-32, 0)),
                    "#12A27E",
                )
                remplir(
                    trace((-32, -10.6), (-10, -7.4, 14, -10.4), (14, 0), (-32, 0)),
                    "#0E6EA2",
                )
                ovale(-8, soleil_y, 10.4, 10.4, "#FFFFFF")
                ovale(-8, soleil_y, 9.4, 9.4, "#E2283E")
                corolle(-8, soleil_y, 7.6, 5, 10, "#FFE9D2", "#FF5E6E", 0.72)
                ligne(-8, soleil_y, -2.6, soleil_y - 4.4, "#FFC82E", 0.8)
                for k in range(5):
                    ovale(-4.8 + 0.7 * k, soleil_y - 2.9 - 0.5 * k, 0.5, 0.5, "#E2283E")
                for k in range(6):
                    courbe(
                        -27 + 6.6 * k,
                        -48,
                        -31 + 7.2 * k,
                        -26,
                        -27 + 6.6 * k,
                        -4,
                        rgba("#5E3E6E", 60),
                        0.24,
                    )
            trait(voile, "#8E5A6E", 0.34)
            ligne(11.6, -8.0, -21.0, -47.2, "#8E5A3E", 0.8)
            # Coque de gommier
            coque = trace(
                (-28.0, -4.6),
                (-8, -1.6, 12, -2.6),
                (24, -3.8, 33.6, -8.0),
                (30.0, -0.4, 24, 3.6),
                (0, 6.4, -23.4, 3.6),
                (-27.0, 0, -28.0, -4.6),
            )
            remplir(coque, degrade(0, -6, 0, 5, "#FFE27E", "#FFC22E", "#E28E1E"))
            with decoupe(coque):
                courbe(-30, 3.4, 2, 6.2, 34, 0.4, "#12A27E", 3.4)
                courbe(-30, 0.6, 2, 3.4, 34, -3.0, "#FFFFFF", 0.8)
            trait(
                trace(
                    (-28.0, -4.6),
                    (-8, -1.6, 12, -2.6),
                    (24, -3.8, 33.6, -8.0),
                    ferme=False,
                ),
                "#E2283E",
                0.9,
            )
            # Barreur à la pagaie
            with repere(-24.6, -4.0, 0.98):
                ligne(-1.0, -7.6, -9.4, 9.6, bois, 0.8)
                remplir(
                    trace(
                        (-8.0, 6.4), (-11.8, 9.6, -12.4, 14.8), (-8.4, 13.0, -7.4, 7.0)
                    ),
                    bois,
                )
                remplir(
                    trace(
                        (-2.2, 1),
                        (-2.6, -4.6, -2.2, -7.4),
                        (0, -8.8, 2.2, -7.4),
                        (2.6, -4.6, 2.2, 1),
                    ),
                    degrade(-2, 0, 2, 0, "#FF7E8E", maillots, "#8E1232"),
                )
                remplir(
                    ruban(
                        lisser([(1.8, -6.8), (0.4, -4.4), (-2.4, -4.8)], 6),
                        (0.9, 0.8, 0.6),
                    ),
                    "#A2623E",
                )
                ovale(
                    0.2,
                    -10.8,
                    1.8,
                    2.1,
                    degrade(-1.6, 0, 2, 0, "#D8966A", "#A2623E", "#5E2E30"),
                )
                remplir(
                    trace(
                        (-3.0, -11.4),
                        (0.2, -15.6),
                        (3.4, -11.4),
                        (0.2, -12.4, -3.0, -11.4),
                    ),
                    degrade(-3, 0, 3, 0, "#FFF2C2", "#D8A25E"),
                )
                ovale(1.0, -10.8, 0.26, 0.3, "#1A0C12")
            # Bois dressés et équipage
            for k in range(7):
                px = -18.4 + 6.1 * k
                ligne(px + 3.4, -3.6, px - 1.4, 5.2, "#5E3228", 1.0)
                ligne(px + 3.2, -3.6, px - 1.6, 5.2, "#F2C28E", 0.36)
            for k in range(7):
                px = -18.4 + 6.1 * k
                ligne(px + 3.0, -11.6, 4.6 + 0.6 * k, -30, rgba("#FFFFFF", 170), 0.16)
                equipier(px - 0.6, 2.6 + 0.6 * math.sin(2.1 * k), 0.94, maillots, k)
            for k in range(nombre(60)):  # embruns
                px = alea.uniform(-32, 36)
                r = alea.uniform(0.16, 0.6)
                ovale(
                    px,
                    5.6 - 4.4 * alea.random() ** 2.4 * (1.6 if px > 24 else 0.7),
                    r,
                    r,
                    rgba("#FFFFFF", 220),
                )
            for px, l in ((-26, 6), (-12, 7), (2, 7), (16, 7), (30, 6)):
                courbe(px - l, 6.4, px, 4.2, px + l, 6.0, "#FFFFFF", 0.9)

    # 1.4 -- Premier plan : madras, balisier et matoutou -----------------------

    def carreaux(x1, y1, x2, y2, pas, tons):
        """Écossais madras : trames croisées et translucides."""
        k, x = 0, x1
        while x < x2:
            painter.fillRect(
                QRectF(x, y1, pas * (0.62 if k % 2 else 0.3), y2 - y1),
                QColor(rgba(tons[k % len(tons)], 170)),
            )
            x += pas
            k += 1
        k, y = 1, y1
        while y < y2:
            painter.fillRect(
                QRectF(x1, y, x2 - x1, pas * (0.62 if k % 2 else 0.3)),
                QColor(rgba(tons[k % len(tons)], 150)),
            )
            y += pas
            k += 1

    def spectatrice(x, y, e):
        """Robe créole, foulard et coiffe « tête » à un bout."""
        peau, clair, sombre = "#8E5236", "#CE8A5C", "#4E242C"
        tons = ("#E2283E", "#12A27E", "#FF8E2E", "#2E5EC2")
        with repere(x, y, e):
            jupe = trace(
                (-3.8, -21.6), (-8.0, -12, -11.0, 3), (11.0, 3), (8.0, -12, 3.8, -21.6)
            )
            remplir(jupe, "#FFD23E")
            with decoupe(jupe):
                carreaux(-11, -22, 11, 3, 2.0, tons)
                remplir(
                    jupe,
                    degrade(
                        -10,
                        0,
                        10,
                        0,
                        rgba("#FFFFFF", 90),
                        rgba("#FFFFFF", 0),
                        rgba("#3E0E3E", 110),
                    ),
                )
                for k in range(-2, 3):
                    courbe(
                        1.0 * k,
                        -21,
                        2.0 * k,
                        -10,
                        4.4 * k,
                        3,
                        rgba("#5E1E3E", 110),
                        0.34,
                    )
            # Bras sur la hanche, bras levé avec mouchoir
            for pts, larg, main in (
                (
                    [(-3.6, -30.4), (-8.6, -26.0), (-7.8, -22.0), (-4.2, -21.0)],
                    (1.7, 1.4, 1.1, 0.9),
                    None,
                ),
                (
                    [(3.6, -30.4), (8.4, -31.0), (10.0, -36.0), (10.8, -41.6)],
                    (1.7, 1.4, 1.1, 0.8),
                    (10.9, -42.2),
                ),
            ):
                m = ruban(lisser(pts, 8), larg)
                m.addEllipse(QPointF(*pts[0]), 1.7, 1.7)
                m.setFillRule(Qt.FillRule.WindingFill)
                remplir(
                    m,
                    degrade(
                        min(p[0] for p in pts) - 1,
                        0,
                        max(p[0] for p in pts) + 1,
                        0,
                        clair,
                        peau,
                        sombre,
                    ),
                )
                if main:
                    ovale(*main, 1.05, 1.15, peau)
                    for j in range(4):
                        ligne(
                            main[0] - 0.7 + 0.46 * j,
                            main[1] - 0.4,
                            main[0] - 1.1 + 0.7 * j,
                            main[1] - 2.3,
                            peau,
                            0.5,
                        )
            buste = trace(
                (-4.0, -31.6),
                (-4.9, -26, -3.8, -20.8),
                (0, -19.6, 3.8, -20.8),
                (4.9, -26, 4.0, -31.6),
                (0, -33.6, -4.0, -31.6),
            )
            remplir(buste, degrade(-4.6, 0, 4.6, 0, "#FFFFFF", "#FFF6F2", "#D8C2DC"))
            for k in range(7):  # volant de dentelle
                ovale(
                    -3.9 + 1.3 * k,
                    -30.4 + 0.5 * math.cos(1.0 * (k - 3)),
                    0.98,
                    0.9,
                    "#FFFFFF",
                )
                ovale(
                    -3.9 + 1.3 * k,
                    -30.2 + 0.5 * math.cos(1.0 * (k - 3)),
                    0.3,
                    0.3,
                    "#FFC2CE",
                )
            for s in (-1, 1):
                for k in range(4):
                    courbe(
                        (3.0 + 0.5 * k) * s,
                        -31.8,
                        (4.6 + 0.4 * k) * s,
                        -31.0,
                        (4.2 + 0.4 * k) * s,
                        -28.6,
                        "#FFFFFF",
                        0.8,
                    )
            # Tête
            remplir(rect(-1.4, -35.2, 2.8, 3.8), sombre)
            for k in range(7):  # collier « grains d'or »
                ovale(
                    -1.9 + 0.63 * k,
                    -32.4 + 0.62 * math.sin(math.pi * k / 6),
                    0.46,
                    0.46,
                    "#FFD24E",
                )
            ovale(0, -38.0, 3.2, 3.8, degrade(-3.2, 0, 3.2, 0, clair, peau, sombre))
            for s in (-1, 1):
                ovale(1.3 * s, -38.2, 0.66, 0.5, "#FFFFFF")
                ovale(1.3 * s + 0.2, -38.2, 0.36, 0.42, "#1A0C12")
                courbe(
                    1.3 * s - 0.7,
                    -39.5,
                    1.3 * s,
                    -40.1,
                    1.3 * s + 0.7,
                    -39.4,
                    "#2A1218",
                    0.28,
                )
                ovale(3.2 * s, -36.4, 0.62, 0.62, "#FFD24E")
            remplir(
                trace((-0.4, -38.0), (-0.8, -36.7), (0.5, -36.7)), rgba(sombre, 170)
            )
            remplir(
                trace((-1.5, -35.9), (0, -35.4, 1.5, -35.9), (0, -33.9, -1.5, -35.9)),
                "#FFFFFF",
            )
            trait(
                trace((-1.6, -35.9), (0, -35.4, 1.6, -35.9), (0, -33.7, -1.6, -35.9)),
                "#D8203E",
                0.34,
            )
            coiffe = trace(
                (-3.7, -39.0),
                (-4.6, -43.0, -1.8, -44.4),
                (0, -45.0, 0.6, -44.6),
                (0.8, -48.6, 3.4, -50.2),
                (3.8, -47.0, 2.6, -44.0),
                (4.6, -42.4, 3.7, -39.0),
                (0, -41.4, -3.7, -39.0),
            )
            remplir(coiffe, "#FFD23E")
            with decoupe(coiffe):
                carreaux(-5, -51, 5, -38.6, 1.3, tons)
                remplir(
                    coiffe,
                    degrade(
                        -4,
                        0,
                        4,
                        0,
                        rgba("#FFFFFF", 80),
                        rgba("#FFFFFF", 0),
                        rgba("#3E0E3E", 110),
                    ),
                )
            trait(coiffe, rgba("#8E2E2E", 200), 0.24)

    def balisier():
        for x, y, a, l, w in (
            (103, 88, -146, 34, 6.4),
            (104, 80, -112, 26, 5.4),
            (103, 91.6, -172, 45, 10.5),
        ):
            feuille(x, y, a, l, w, "#12825A", "#A2EE86")
        # Inflorescence en zigzag
        trait(trace((92.4, 96), (90.4, 82, 91.6, 66), ferme=False), "#B8223A", 1.2)
        for k in range(7):
            s = 1 if k % 2 else -1
            y = 90.4 - 3.9 * k
            x = 91.4 + 0.3 * math.sin(k)
            l = 9.0 - 0.8 * k
            remplir(
                trace(
                    (x, y + 1.6),
                    (x + 0.5 * l * s, y + 1.4, x + l * s, y - 3.4),
                    (x + 0.4 * l * s, y - 2.6, x, y - 1.8),
                ),
                degrade(x, y, x + l * s, y - 3, "#E2203E", "#FF4E3E", "#FFC23E"),
            )
            courbe(
                x,
                y - 1.6,
                x + 0.4 * l * s,
                y - 2.4,
                x + 0.96 * l * s,
                y - 3.3,
                "#A8E25E",
                0.5,
            )

    def matoutou(x, y, e):
        """Caribena versicolor : carapace verte, pattes à pinceaux roses, abdomen rouge."""
        alea = random.Random(16)
        vert, rouge, nuit = "#2ED2A2", "#E23E5E", "#3E1238"
        with repere(x, y, e, -20):
            halo(0, 1.6, 12, 5, "#0E3E32", 170)
            for s in (-1, 1):
                for k, a in enumerate((-52, -20, 16, 50)):
                    r = math.radians(a)
                    gx, gy = 7.0 * math.cos(r) * s, 6.6 * math.sin(r) - 1.8
                    px, py = (
                        12.6 * math.cos(r * 1.18) * s,
                        11.8 * math.sin(r * 1.18) + 0.8,
                    )
                    axe = lisser(
                        [(1.6 * s, -0.4 + 0.5 * (k - 1.5)), (gx, gy), (px, py)], 8
                    )
                    remplir(
                        ruban(axe, (0.95, 0.85, 0.62)),
                        degrade(0, -8, 0, 8, "#C24E8E", nuit),
                    )
                    for i in range(2, len(axe) - 1):
                        for d in (-1, 1):
                            qx, qy = axe[i]
                            nx, ny = (
                                axe[i + 1][1] - axe[i - 1][1],
                                axe[i - 1][0] - axe[i + 1][0],
                            )
                            n = math.hypot(nx, ny) or 1
                            ligne(
                                qx,
                                qy,
                                qx + 1.5 * d * nx / n,
                                qy + 1.5 * d * ny / n,
                                rgba(
                                    alea.choice(("#FF8EC2", "#C24E8E", "#7E3E9E")), 210
                                ),
                                0.2,
                            )
                    ovale(*axe[-1], 1.15, 1.05, "#FF9ECE")
            ovale(0, 5.6, 4.0, 4.9, radial(-1, 4, 5.6, "#FF8E7E", rouge, "#7E1238"))
            for _ in range(nombre(70)):
                a, q = alea.uniform(0, math.tau), alea.uniform(0.5, 1)
                px, py = 4.0 * q * math.cos(a), 5.6 + 4.9 * q * math.sin(a)
                ligne(
                    px,
                    py,
                    px + 0.9 * math.cos(a),
                    py + 0.9 * math.sin(a) + 0.3,
                    rgba(alea.choice(("#FFC2B2", rouge, "#FF5E6E")), 210),
                    0.18,
                )
            ovale(0, -1.4, 3.1, 3.4, radial(-0.8, -2.2, 4, "#C2FFE2", vert, "#0E6E6E"))
            for k in range(8):
                a = math.tau * k / 8 + 0.3
                ligne(
                    0,
                    -1.2,
                    2.6 * math.cos(a),
                    -1.2 + 2.8 * math.sin(a),
                    rgba("#0E5E5E", 150),
                    0.2,
                )
            for s in (-1, 1):
                ovale(0.9 * s, -4.6, 0.8, 1.2, "#C24E8E")
            for px, py, r in (
                (-0.6, -3.7, 0.3),
                (0.6, -3.7, 0.3),
                (-0.2, -3.3, 0.18),
                (0.2, -3.3, 0.18),
            ):
                ovale(px, py, r, r, "#120814")

    def frise():
        painter.fillRect(QRectF(0, 93.2, 100, 6.8), QColor("#FFD23E"))
        with decoupe(rect(0, 93.2, 100, 6.8)):
            carreaux(
                0,
                93.2,
                100,
                100,
                1.72,
                ("#E2283E", "#12A27E", "#FF6E2E", "#2E5EC2", "#FFFFFF"),
            )
        for y in (93.2, 99.5):
            painter.fillRect(QRectF(0, y, 100, 0.5), QColor("#8E1232"))

    def drapeau():
        """Drapeau rouge-vert-noir adopté par l'Assemblée de Martinique en 2023."""
        l, h = 22.5, 15.0
        with cadre_drapeau(15.6, 10.4):
            painter.scale(10.4 / h, 10.4 / h)
            painter.fillRect(QRectF(0, 0, l, h / 2), QColor("#00A651"))
            painter.fillRect(QRectF(0, h / 2, l, h / 2 + 0.1), QColor("#231F20"))
            remplir(trace((0, 0), (l / 2, h / 2), (0, h)), "#EF1923")

    def bandeau(x, y, l, h, couleur):
        painter.fillRect(QRectF(x, y, l, h), QColor(couleur))

    def france(l, h):
        """Drapeau français."""
        for i, c in enumerate(("#002654", "#FFFFFF", "#CE1126")):
            bandeau(i * l / 3, 0, l / 3 + 0.05, h, c)

    def drapeau_national():
        """Drapeau de l'État dont dépend le territoire, à côté du sien."""
        l, h = 15.6, 10.4
        with cadre_drapeau(l, h, 21.2):
            france(l, h)

    # 1.5 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        pelee()
        mer()
        rocher_du_diamant(82.0, 49.4, 0.94)
        petite_yole(66.4, 54.4, 0.6, "#FFC2D8", "#2E5EC2")
        petite_yole(30.0, 52.0, 0.56, "#FFE28E", "#C2283E")
        volee([(58, 19, 0.9), (62.4, 16.6, 0.7), (54.6, 22, 0.6)], "#2E4E6E")
        yole(52.0, 70.6, 0.92)
        balisier()
        matoutou(76.4, 84.4, 0.66)
        spectatrice(12.6, 92.0, 0.98)
        assombrir_bords("#062A4E", 100)
        frise()
        drapeau()
        drapeau_national()
    finally:
        painter.restore()
