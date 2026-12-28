################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.246 – Ukraine                                                            #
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


def draw_ukraine_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    Une fillette couronnée de fleurs peint une pysanka géante au milieu des tournesols, une
    cigogne lui tenant le pot de peinture. Selon une légende houtsoule, le mal reste enchaîné
    tant que l'on décore ces œufs. Au fond, Saint-Michel-au-Dôme-d'Or de Kyiv ; le ciel et le
    champ reprennent les couleurs du drapeau. Frise brodée au point de croix.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (44.0, 27.0)

    # 1.1 -- Outils ------------------------------------------------------------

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

    # 1.2 -- Ciel bleu, champs d'or --------------------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 62),
            degrade(0, 0, 0, 60, "#0E5EC2", "#2E8AE2", "#8ECAF6", "#E8F6FF"),
        )
        x, y = SOLEIL
        rayons(x, y, 26, 96, "#FFFFFF", 70)
        halo(x, y, 24, 22, "#FFF6B2", 235)
        ovale(x, y, 7.6, 7.6, "#FFFBD8")
        alea = random.Random(24)
        for cx, cy, l, h in (
            (88.0, 13.0, 8.0, 3.8),
            (33.0, 9.0, 5.6, 2.6),
            (6.0, 30.0, 6.6, 3.0),
            (97.0, 34.0, 6.0, 2.8),
        ):
            nuage(cx, cy, l, h, "#FFFFFF", "#FFFFFF", "#A8CEF2", alea, 24)

    def champs():
        alea = random.Random(1991)
        remplir(
            trace(
                (-1, 62),
                (-1, 55.0),
                (10, 52.4, 24, 54.4),
                (40, 56.6, 60, 53.4),
                (80, 51.0, 101, 54.4),
                (101, 62),
            ),
            degrade(0, 52, 0, 60, "#7EB25E", "#4E9A4E"),
        )
        for k in range(20):
            x = 5.4 * k - 1
            feuillu(
                x,
                54.6 + 0.9 * math.sin(1.7 * k),
                2.6,
                1.5,
                "#2E7A4E",
                "#5EA84E",
                "#B2D26E",
                alea,
                0.8,
            )
        remplir(
            rect(-1, 56.0, 102, 45),
            degrade(0, 56, 0, 93, "#FFE24E", "#D2B62E", "#6E8E2E", "#2E5E2E"),
        )
        for j in range(15):  # rangs de tournesols jusqu'à l'horizon
            t = j / 14
            y = 57.0 + 31.0 * t**1.6
            r = 0.34 + 2.3 * t
            n = int(66 - 48 * t)
            for k in range(n):
                x = -1 + 102 * (k + 0.5 * (j % 2)) / n + alea.uniform(-0.3, 0.3) * r
                yy = y + alea.uniform(-0.3, 0.3) * r
                ovale(
                    x, yy + 0.7 * r, 1.1 * r, 0.7 * r, "#6E8E2E" if k % 2 else "#4E7E2E"
                )
                ovale(x, yy, r, 0.86 * r, "#FFD21E" if (k + j) % 3 else "#FFE65E")
                ovale(x, yy, 0.44 * r, 0.38 * r, "#6E3E1E")

    def bulbe(x, y, l, c=("#FFF6B2", "#FFCE2E", "#C27E12")):
        """Coupole en poire dorée et sa croix ; y : base du tambour doré."""
        h = 1.24 * l
        dome = trace(
            (x - 0.5 * l, y),
            (x - 1.16 * l, y - 0.44 * h, x - 0.66 * l, y - 0.86 * h),
            (x - 0.26 * l, y - 1.16 * h, x, y - 1.66 * h),
            (x + 0.26 * l, y - 1.16 * h, x + 0.66 * l, y - 0.86 * h),
            (x + 1.16 * l, y - 0.44 * h, x + 0.5 * l, y),
        )
        remplir(dome, degrade(x - 0.9 * l, 0, x + 0.9 * l, 0, c[1], c[0], c[1], c[2]))
        for k in (-1, 0, 1):
            courbe(
                x + 0.3 * k * l,
                y,
                x + 0.62 * k * l,
                y - 0.6 * h,
                x + 0.05 * k * l,
                y - 1.3 * h,
                rgba("#A2621A", 120),
                0.05 * l,
            )
        ovale(x, y - 1.72 * h, 0.12 * l, 0.12 * l, c[1])
        ligne(x, y - 1.7 * h, x, y - 2.36 * h, c[1], 0.1 * l)
        ligne(x - 0.24 * l, y - 2.1 * h, x + 0.24 * l, y - 2.1 * h, c[1], 0.1 * l)

    def tambour(x, y, l, h):
        """Tour blanche et bleue à fenêtres cintrées."""
        remplir(
            rect(x - l, y - h, 2 * l, h),
            degrade(x - l, 0, x + l, 0, "#FFFFFF", "#8EC6F2", "#5E9EDE"),
        )
        for k in (-1, 0, 1):
            fx = x + 0.62 * k * l
            remplir(
                trace(
                    (fx - 0.16 * l, y - 0.2 * h),
                    (fx - 0.16 * l, y - 0.66 * h),
                    (fx, y - 0.86 * h, fx + 0.16 * l, y - 0.66 * h),
                    (fx + 0.16 * l, y - 0.2 * h),
                ),
                "#3E5E9E",
            )
        remplir(rect(x - 1.1 * l, y - h - 0.3, 2.2 * l, 0.7), "#FFFFFF")
        remplir(rect(x - 1.1 * l, y - 0.4, 2.2 * l, 0.6), "#FFFFFF")

    def saint_michel():
        """Monastère Saint-Michel-au-Dôme-d'Or."""
        for x, y, l, h in ((6.6, 43.0, 1.9, 5.0), (24.4, 43.0, 1.9, 5.0)):
            tambour(x, y, l, h)
            bulbe(x, y - h - 0.2, 2.5)
        tambour(15.5, 42.0, 3.2, 7.0)
        bulbe(15.5, 34.8, 4.4)
        for x, y, l, h in ((10.6, 44.6, 1.9, 4.8), (20.4, 44.6, 1.9, 4.8)):
            tambour(x, y, l, h)
            bulbe(x, y - h - 0.2, 2.5)
        remplir(
            rect(1.0, 43.0, 29.0, 14),
            degrade(1, 0, 30, 0, "#A2D2F6", "#6EB2EA", "#4E8ED2"),
        )
        for x, l, h in (
            (6.0, 7.4, 3.2),
            (15.5, 9.4, 5.0),
            (25.0, 7.4, 3.2),
        ):  # frontons baroques
            remplir(
                trace(
                    (x - 0.5 * l, 43.4),
                    (x - 0.46 * l, 43.0 - 0.5 * h, x - 0.2 * l, 43.0 - 0.6 * h),
                    (x - 0.16 * l, 43.0 - 1.1 * h, x, 43.0 - 1.1 * h),
                    (x + 0.16 * l, 43.0 - 1.1 * h, x + 0.2 * l, 43.0 - 0.6 * h),
                    (x + 0.46 * l, 43.0 - 0.5 * h, x + 0.5 * l, 43.4),
                ),
                "#FFFFFF",
            )
            remplir(
                trace(
                    (x - 0.36 * l, 43.2),
                    (x - 0.3 * l, 43.0 - 0.4 * h, x - 0.12 * l, 43.0 - 0.5 * h),
                    (x, 43.0 - 1.0 * h, x + 0.12 * l, 43.0 - 0.5 * h),
                    (x + 0.3 * l, 43.0 - 0.4 * h, x + 0.36 * l, 43.2),
                ),
                "#5EA6E6",
            )
            ovale(x, 43.0 - 0.42 * h, 0.13 * l, 0.13 * l, "#FFD23E")
        for x in (1.0, 10.0, 20.0, 29.0):
            remplir(rect(x, 43.0, 1.1, 14), "#FFFFFF")
        for y in (43.0, 49.6):
            remplir(rect(0.8, y, 29.6, 0.7), "#FFFFFF")
        for x in (3.4, 6.8, 12.8, 16.4, 23.0, 26.4):
            for y in (45.0, 51.2):
                remplir(
                    trace(
                        (x - 0.3, y + 3.4),
                        (x - 0.3, y + 0.8),
                        (x + 0.75, y - 0.9, x + 1.8, y + 0.8),
                        (x + 1.8, y + 3.4),
                    ),
                    "#FFFFFF",
                )
                remplir(
                    trace(
                        (x + 0.1, y + 3.0),
                        (x + 0.1, y + 1.0),
                        (x + 0.75, y - 0.2, x + 1.4, y + 1.0),
                        (x + 1.4, y + 3.0),
                    ),
                    "#3E5E9E",
                )

    # 1.3 -- La pysanka géante -------------------------------------------------

    OEUF = (62.0, 53.0, 19.4, 30.0)

    def oeuf():
        """Contour de l'œuf, plus large vers le bas."""
        x, y, l, h = OEUF
        return trace(
            (x, y - h),
            (x + 0.74 * l, y - h, x + 1.0 * l, y - 0.22 * h, x + 1.0 * l, y + 0.2 * h),
            (x + 1.0 * l, y + 0.74 * h, x + 0.56 * l, y + h, x, y + h),
            (x - 0.56 * l, y + h, x - 1.0 * l, y + 0.74 * h, x - 1.0 * l, y + 0.2 * h),
            (x - 1.0 * l, y - 0.22 * h, x - 0.74 * l, y - h, x, y - h),
        )

    def sur_oeuf(u, v):
        """Point de la coquille : u, tour de -1 à 1 ; v, hauteur de -1 à 1."""
        x, y, l, h = OEUF
        w = (
            l * math.sqrt(max(0.0, 1 - v * v)) * (1 + 0.13 * v)
            if v < 0
            else l * max(0.0, 1 - abs(v) ** 2.3) ** 0.5
        )
        return (
            x + w * math.sin(1.5 * u),
            y + h * v + 3.6 * math.cos(1.5 * u) * (1 - 0.4 * abs(v)),
        )

    def bande(v1, v2, c):
        haut = [sur_oeuf(-1.05 + 2.1 * k / 24, v1) for k in range(25)]
        bas = [sur_oeuf(-1.05 + 2.1 * k / 24, v2) for k in range(25)]
        remplir(trace(*haut, *bas[::-1]), c)

    def motif(points, c):
        remplir(trace(*[sur_oeuf(u, v) for u, v in points]), c)

    def pysanka():
        rouge, noir, jaune, blanc, orange, vert = (
            "#D2202E",
            "#2A1620",
            "#FFD21E",
            "#FFFBEA",
            "#FF8A1E",
            "#1E8E4E",
        )
        x, y, l, h = OEUF
        halo(x, y + h + 0.6, 22, 3.0, "#3E4E1E", 230)
        contour = oeuf()
        remplir(contour, noir)
        with decoupe(contour):
            bande(-1.0, -0.80, rouge)
            bande(-0.66, -0.62, jaune)
            bande(-0.62, -0.36, rouge)
            bande(-0.36, -0.32, blanc)
            bande(-0.32, 0.30, noir)
            bande(0.30, 0.34, blanc)
            bande(0.34, 0.60, rouge)
            bande(0.60, 0.64, jaune)
            bande(0.80, 1.05, rouge)
            for k in range(9):  # dents de loup
                u = -1.0 + 0.25 * k
                motif(((u - 0.125, -0.80), (u + 0.125, -0.80), (u, -0.67)), jaune)
                motif(((u - 0.125, 0.79), (u + 0.125, 0.79), (u, 0.66)), jaune)
            for k in range(8):  # épis et losanges
                u = -0.875 + 0.25 * k
                for v0, s in ((-0.49, 1), (0.47, -1)):
                    motif(
                        (
                            (u, v0 - 0.10),
                            (u + 0.09, v0),
                            (u, v0 + 0.10),
                            (u - 0.09, v0),
                        ),
                        blanc,
                    )
                    motif(
                        (
                            (u, v0 - 0.055),
                            (u + 0.05, v0),
                            (u, v0 + 0.055),
                            (u - 0.05, v0),
                        ),
                        orange,
                    )
                    motif(
                        (
                            (u + 0.125, v0 - 0.11 * s),
                            (u + 0.155, v0 - 0.02 * s),
                            (u + 0.125, v0 + 0.09 * s),
                            (u + 0.095, v0 - 0.02 * s),
                        ),
                        jaune,
                    )
            for u0 in (-0.86, 0.0, 0.86):  # rosaces à huit branches
                for k in range(8):
                    a = math.tau * k / 8

                    def pt(r, d):
                        return (
                            u0 + r * 0.92 * math.sin(a + d),
                            -0.01 - 0.96 * r * math.cos(a + d),
                        )

                    fini = u0 > -0.5 or k in (0, 1, 2, 3)
                    motif(
                        (pt(0, 0), pt(0.16, -0.39), pt(0.285, 0), pt(0.16, 0.39)),
                        (rouge if k % 2 else jaune) if fini else blanc,
                    )
                    if fini:
                        motif(
                            (pt(0.05, 0), pt(0.15, -0.2), pt(0.235, 0), pt(0.15, 0.2)),
                            jaune if k % 2 else orange,
                        )
            for u0 in (-0.44, 0.44):  # arbres de vie
                motif(
                    (
                        (u0 - 0.014, 0.26),
                        (u0 + 0.014, 0.26),
                        (u0 + 0.01, -0.24),
                        (u0 - 0.01, -0.24),
                    ),
                    blanc,
                )
                for j in range(4):
                    for s in (-1, 1):
                        v0 = 0.17 - 0.115 * j
                        motif(
                            (
                                (u0, v0 + 0.02),
                                (u0 + 0.05 * s, v0 - 0.075),
                                (u0 + (0.13 - 0.02 * j) * s, v0 - 0.09),
                                (u0 + 0.09 * s, v0 - 0.01),
                            ),
                            vert if j % 2 else jaune,
                        )
                motif(
                    (
                        (u0, -0.29),
                        (u0 + 0.04, -0.235),
                        (u0, -0.18),
                        (u0 - 0.04, -0.235),
                    ),
                    rouge,
                )
            remplir(etoile(x, y - 0.93 * h, 2.4, 0.42, 8), jaune)
            halo(x - 0.34 * l, y - 0.42 * h, 0.62 * l, 0.5 * h, "#FFFFFF", 110)
            halo(x + 0.95 * l, y + 0.45 * h, 0.9 * l, 1.0 * h, "#1E0E2E", 170)
            halo(x, y + 1.05 * h, 1.1 * l, 0.36 * h, "#1E0E2E", 150)
            remplir(
                trace(
                    (x - 0.62 * l, y - 0.30 * h),
                    (x - 0.66 * l, y - 0.62 * h, x - 0.3 * l, y - 0.82 * h),
                    (x - 0.5 * l, y - 0.6 * h, x - 0.52 * l, y - 0.30 * h),
                ),
                rgba("#FFFFFF", 120),
            )

    # 1.4 -- L'artiste et son assistante ---------------------------------------

    def escabeau(x, y):
        """Escabeau de bois ; y : sol."""
        for a, b in ((x - 6.4, x - 3.8), (x + 6.4, x + 3.8)):
            ligne(a, y, b, y - 16.4, "#7E4E2E", 1.6)
            ligne(a - 0.3, y, b - 0.3, y - 16.4, "#C28E5A", 0.7)
        for k in range(3):
            l = 5.9 - 0.8 * k
            remplir(
                rect(x - l, y - 4.4 - 5.2 * k, 2 * l, 1.4),
                degrade(
                    0, y - 4.6 - 5.2 * k, 0, y - 3.0 - 5.2 * k, "#E2B27E", "#8E5A36"
                ),
            )
        remplir(
            rect(x - 5.4, y - 17.4, 10.8, 1.7),
            degrade(0, y - 17.4, 0, y - 15.7, "#F2C68E", "#A26E42"),
        )

    def fillette(x, y, e):
        """Petite peintre en chemise brodée et couronne de fleurs ; y : semelles."""
        peau, ombre, rouge = "#F6CBA6", "#DE9E7E", "#D2202E"
        alea = random.Random(5)
        with repere(x, y, e):
            # Bottes rouges
            for px in (-2.4, 1.6):
                remplir(
                    trace(
                        (px - 1.6, -6.4),
                        (px + 1.6, -6.4),
                        (px + 1.7, -2.0),
                        (px + 4.4, -1.6, px + 4.2, 0.0),
                        (px - 1.6, 0.0),
                    ),
                    degrade(px - 2, 0, px + 4, 0, "#F2485A", rouge, "#8E1226"),
                )
            # Rubans et tresse au vent
            for k, c in enumerate(("#1E6ED2", "#FFD21E", rouge, "#2E9E5E", "#F2608E")):
                ruban_ = ruban(
                    lisser(
                        [
                            (-3.0, -33.0 + 0.5 * k),
                            (-8.0, -29.0 + 1.6 * k),
                            (-11.6, -29.6 + 2.6 * k),
                            (-16.0 + 0.5 * k, -25.4 + 3.0 * k),
                        ],
                        9,
                    ),
                    (0.7, 0.8, 0.8, 0.5),
                )
                remplir(ruban_, c)
            for k in range(8):
                ovale(
                    -4.6 - 0.34 * k,
                    -27.4 + 1.9 * k,
                    1.75 - 0.1 * k,
                    1.4,
                    "#E2A83E" if k % 2 else "#F2C25E",
                )
            remplir(
                trace((-7.6, -12.6), (-6.4, -11.2), (-6.2, -8.4), (-8.4, -8.4)),
                "#F2C25E",
            )
            ovale(-7.1, -12.6, 1.1, 0.8, rouge)
            # Jupe et tablier
            jupe = trace(
                (-4.0, -17.6),
                (3.6, -17.6),
                (6.0, -11.0, 7.0, -5.2),
                (0, -3.6, -7.4, -5.2),
                (-6.0, -11.0, -4.0, -17.6),
            )
            remplir(jupe, degrade(-7, 0, 7, 0, "#E23A46", rouge, "#8E1226"))
            with decoupe(jupe):
                for k in range(6):
                    courbe(
                        -3.0 + 1.2 * k,
                        -17.6,
                        -4.4 + 1.8 * k,
                        -10,
                        -5.6 + 2.3 * k,
                        -4,
                        rgba("#7E0E22", 120),
                        0.3,
                    )
                for yy, c in ((-6.6, "#FFD21E"), (-7.7, "#2A1620")):
                    trait(
                        trace((-8, yy - 0.2), (0, yy + 1.6, 8, yy - 0.2), ferme=False),
                        c,
                        0.7,
                    )
            # Chemise brodée
            buste = trace(
                (-3.6, -25.6),
                (0, -26.6, 3.2, -25.6),
                (4.8, -21.0, 3.9, -17.0),
                (0, -16.0, -4.2, -17.0),
                (-5.0, -21.0, -3.6, -25.6),
            )
            remplir(buste, degrade(-5, 0, 5, 0, "#FFFFFF", "#FFFBF2", "#DCDCE8"))
            remplir(rect(-4.4, -18.2, 8.6, 1.6), "#1E6ED2")
            for j in range(6):
                for k in (0, 1):
                    ovale(
                        0.9 + 0.8 * k,
                        -24.6 + 1.1 * j,
                        0.36,
                        0.42,
                        rouge if (j + k) % 2 else "#2A1620",
                    )
            for k in range(7):  # collier de corail
                ovale(
                    -1.9 + 0.65 * k,
                    -25.4 + 0.9 * math.sin(math.pi * k / 6),
                    0.5,
                    0.5,
                    "#E2283E",
                )
            remplir(rect(-1.1, -27.6, 2.4, 2.2), ombre)

            # Bras au pinceau
            def manche(points, largeurs, c):
                m = ruban(lisser(points, 9), largeurs)
                m.addEllipse(QPointF(*points[0]), largeurs[0], largeurs[0])
                m.setFillRule(Qt.FillRule.WindingFill)
                remplir(m, c)

            ligne(10.4, -29.8, 17.2, -34.6, "#8E5A36", 0.8)
            remplir(trace((16.2, -34.6), (17.6, -33.4), (21.0, -36.4)), "#FFD21E")
            ligne(16.0, -34.0, 17.4, -33.6, "#C2C8D6", 1.4)
            manche(
                [(2.0, -23.6), (6.6, -24.0), (9.4, -28.4)],
                (2.7, 2.6, 1.5),
                degrade(0, -30, 0, -20, "#FFFFFF", "#E2E2EE"),
            )
            for t, w in ((0.0, 2.3), (0.9, 2.2)):
                for k in range(4):
                    ovale(
                        5.4 + 0.75 * t + 0.1 * k,
                        -26.0 + 1.1 * k + 0.4 * t,
                        0.42,
                        0.42,
                        rouge if k % 2 else "#2A1620",
                    )
            ovale(9.6, -28.8, 1.5, 1.4, rouge)
            ovale(10.6, -30.0, 1.35, 1.25, peau)
            # Tête de profil, levée vers l'œuf
            with repere(0.2, -31.6, 1.12, -12):
                ovale(-0.8, -0.6, 5.2, 5.2, "#F2C25E")
                visage = trace(
                    (-1.6, -4.2),
                    (3.4, -5.0, 4.4, -1.6),
                    (4.6, -0.6),
                    (5.8, 0.6, 4.9, 1.0),
                    (4.8, 2.0, 4.4, 2.8),
                    (3.4, 4.8, 1.0, 4.4),
                    (-2.4, 3.8, -3.0, 0.4),
                    (-3.2, -3.0, -1.6, -4.2),
                )
                remplir(visage, degrade(5, 0, -4, 0, "#FFE0C2", peau, ombre))
                ovale(-2.4, 0.4, 1.0, 1.4, peau)
                ovale(2.9, -0.8, 0.85, 1.15, "#FFFFFF")
                ovale(3.2, -0.9, 0.6, 0.86, "#2E6EC2")
                ovale(3.3, -0.9, 0.34, 0.5, "#141020")
                ovale(3.5, -1.3, 0.2, 0.2, "#FFFFFF")
                courbe(1.9, -2.6, 2.9, -3.4, 4.0, -2.7, "#B27E2E", 0.42)
                courbe(2.0, 1.9, 3.2, 3.7, 4.7, 2.2, "#A8323E", 0.5)
                ovale(1.4, 1.6, 1.1, 0.8, rgba("#FF6E6E", 120))
                remplir(
                    trace(
                        (-3.0, -4.4),
                        (0.6, -5.6, 4.0, -3.0),
                        (1.0, -3.6, -0.6, -2.0),
                        (-1.6, -0.6, -2.0, 0.0),
                        (-4.4, -1.4, -3.0, -4.4),
                    ),
                    "#F2C25E",
                )
            for k in range(11):  # couronne de fleurs
                t = k / 10
                px, py = (
                    -5.2 + 9.4 * t,
                    -33.2 - 5.0 * math.sin(math.pi * (0.16 + 0.74 * t)) - 1.4 * t,
                )
                feuille(
                    px,
                    py,
                    -90 + 60 * (t - 0.5) + 30 * (-1) ** k,
                    2.2,
                    0.6,
                    "#2E8E4E",
                    "#8ECE6E",
                )
                c = ("#E2283E", "#FFFFFF", "#2E6ED2", "#FFD21E", "#F2608E")[k % 5]
                corolle(
                    px,
                    py,
                    1.55,
                    6,
                    alea.uniform(0, 60),
                    c,
                    "#FFC92E" if k % 5 != 3 else "#7E3E1E",
                    0.62,
                )
                ovale(px, py, 0.46, 0.46, "#FFC92E" if k % 5 != 3 else "#7E3E1E")

    def cigogne(x, y, e):
        """Cigogne blanche, l'anse du pot de peinture au bec ; y : sol."""
        rouge = "#E2402E"
        with repere(x, y, e):
            halo(0, 0.4, 7, 1.0, "#3E4E1E", 200)
            for a, b, c in ((1.0, 2.6, "#B22A26"), (-1.6, -2.4, rouge)):
                trait(trace((a, -19), (b, -10.4), (b - 0.6, 0), ferme=False), c, 0.95)
                ovale(b, -10.4, 0.85, 0.85, c)
                for d in (-2.6, -1.4, 1.4):
                    ligne(b - 0.6, -0.1, b - 0.6 + d, 0.6, c, 0.7)
            for k in range(6):  # rémiges noires
                plume(
                    4.6 - 0.5 * k,
                    -23.0 + 0.7 * k,
                    42 + 4 * k,
                    12.0 - 0.7 * k,
                    1.5,
                    "#2A2430" if k % 2 else "#453E50",
                    "#6E667E",
                )
            corps = trace(
                (-8.4, -23.6),
                (-7.4, -29.4, -1.0, -28.6),
                (6.6, -27.4, 9.4, -19.6),
                (4.0, -16.2, -1.6, -16.8),
                (-7.6, -17.6, -8.4, -23.6),
            )
            remplir(corps, degrade(0, -29, 0, -16, "#FFFFFF", "#FFFFFF", "#CED6E8"))
            for k in range(4):
                plume(
                    -3.6 + 1.6 * k,
                    -25.4 + 0.5 * k,
                    36 + 3 * k,
                    8.4,
                    1.7,
                    "#FFFFFF" if k % 2 else "#EEF2FA",
                    "#C2CADA",
                )
            cou = ruban(
                lisser(
                    [(-5.4, -22.6), (-7.6, -29.4), (-4.8, -35.2), (-5.8, -40.0)], 10
                ),
                (3.4, 2.5, 1.7, 1.9),
            )
            remplir(cou, degrade(-9, 0, -3, 0, "#FFFFFF", "#F6F8FF", "#D2DAEA"))
            for k in range(5):
                plume(
                    -7.6 + 0.8 * k,
                    -26.4,
                    96 - 4 * k,
                    5.4,
                    0.8,
                    "#FFFFFF" if k % 2 else "#E8ECF6",
                )
            ovale(-6.2, -40.8, 2.9, 2.6, degrade(-9, 0, -3, 0, "#FFFFFF", "#E2E8F4"))
            remplir(
                trace((-8.0, -42.0), (-19.0, -36.4), (-7.9, -39.4)),
                degrade(-19, 0, -8, 0, "#F2683E", rouge),
            )
            ligne(-8.2, -40.6, -18.0, -36.6, "#9E2A26", 0.24)
            ovale(-7.2, -41.4, 0.95, 0.8, "#2A2430")
            ovale(-7.2, -41.4, 0.52, 0.54, "#0E0A14")
            ovale(-7.4, -41.7, 0.22, 0.22, "#FFFFFF")
            # Pot de peinture
            trait(
                trace(
                    (-19.4, -28.6),
                    (-19.0, -36.6, -16.2, -37.4),
                    (-13.0, -36.6, -12.6, -28.6),
                    ferme=False,
                ),
                "#7E869E",
                0.55,
            )
            pot = trace(
                (-19.8, -29.0),
                (-12.2, -29.0),
                (-12.8, -21.0),
                (-16, -20.0, -19.2, -21.0),
            )
            remplir(pot, degrade(-20, 0, -12, 0, "#FFFFFF", "#C2CADA", "#7E869E"))
            ovale(-16, -29.0, 3.9, 1.15, "#8E96AE")
            ovale(-16, -28.9, 3.4, 0.9, "#FFD21E")
            remplir(
                trace(
                    (-18.6, -28.6),
                    (-14.6, -28.4),
                    (-14.8, -25.6),
                    (-15.6, -24.4, -16.0, -26.2),
                    (-16.6, -23.0, -17.4, -25.8),
                    (-18.0, -26.8, -18.6, -28.6),
                ),
                "#FFD21E",
            )

    def tournesol(x, y, r, tige, a):
        """Grand capitule du premier plan."""
        trait(
            trace((x, y), (x + 0.6, y + 0.5 * tige, x - 0.4, y + tige), ferme=False),
            "#4E8E3E",
            0.24 * r,
        )
        feuille(
            x + 0.2,
            y + 0.55 * tige + 0.4 * r,
            18 + a,
            1.7 * r,
            0.52 * r,
            "#4E9A42",
            "#A2D26E",
        )
        feuille(
            x,
            y + 0.7 * tige + 0.4 * r,
            166 - a,
            1.7 * r,
            0.52 * r,
            "#3E8A3E",
            "#8EC65E",
        )
        for n, q, c, d in ((17, 1.0, "#F2A81E", 0), (17, 0.95, "#FFD21E", 10.6)):
            for k in range(n):
                plume(
                    x + 0.4 * r * math.cos(math.radians(d + a + 360 * k / n)),
                    y + 0.4 * r * math.sin(math.radians(d + a + 360 * k / n)),
                    d + a + 360 * k / n,
                    0.62 * q * r,
                    0.15 * r,
                    c,
                    "#E2921E",
                )
        ovale(
            x,
            y,
            0.5 * r,
            0.5 * r,
            radial(
                x - 0.1 * r, y - 0.14 * r, 0.62 * r, "#8E5426", "#5E3018", "#3A1A12"
            ),
        )
        if detail:
            for k in range(46):
                t = 2.39996 * k
                d = 0.46 * r * math.sqrt((k + 0.5) / 46)
                ovale(
                    x + d * math.cos(t),
                    y + d * math.sin(t),
                    0.034 * r,
                    0.034 * r,
                    "#E2A23E" if k > 24 else "#B27232",
                )

    def premier_plan():
        for x, y, r, t, a in (
            (20.4, 82.6, 4.8, 12, 9),
            (82.0, 86.6, 4.4, 8, 3),
            (69.4, 86.0, 4.6, 9, 14),
            (99.0, 83.4, 5.6, 11, 6),
            (4.6, 80.4, 6.6, 14, 0),
            (55.6, 87.2, 4.4, 7, 5),
            (13.0, 88.4, 5.2, 6, 12),
            (90.4, 89.2, 4.6, 5, 9),
            (43.0, 89.4, 4.6, 5, 2),
        ):
            tournesol(x, y, r, t, a)

    def frise():
        """Broderie rouge et noire au point de croix."""
        remplir(rect(-1, 93.2, 102, 8), "#FFFDF6")
        motifs = (
            "..r.....r..",
            ".rrr...rrr.",
            "rr.rr.rr.rr",
            "r...rnr...r",
            "rr.rr.rr.rr",
            ".rrr...rrr.",
            "..r..n..r..",
        )
        p = 0.92
        croix = {"r": QPainterPath(), "n": QPainterPath()}
        for i in range(112):
            for j, l in enumerate(motifs):
                c = l[i % 11] if i % 11 < len(l) else "."
                if c in croix:
                    x, y = -0.6 + p * i, 93.9 + 0.86 * j
                    for a, b in (
                        ((0.12, 0.12), (0.76, 0.72)),
                        ((0.76, 0.12), (0.12, 0.72)),
                    ):
                        croix[c].moveTo(x + a[0], y + a[1])
                        croix[c].lineTo(x + b[0], y + b[1])
        trait(croix["r"], "#D2202E", 0.36)
        trait(croix["n"], "#1E1420", 0.36)
        remplir(rect(-1, 92.8, 102, 0.8), "#D2202E")

    def drapeau():
        l, h = 18.9, 12.6
        with cadre_drapeau(l, h):
            remplir(rect(0, 0, l, h / 2 + 0.05), "#005BBB")
            remplir(rect(0, h / 2, l, h / 2), "#FFD500")

    # 1.5 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        champs()
        saint_michel()
        pysanka()
        escabeau(31.4, 90.0)
        fillette(30.6, 72.8, 1.02)
        cigogne(91.0, 90.4, 0.95)
        premier_plan()
        assombrir_bords("#1E2E6E", 60)
        frise()
        drapeau()
    finally:
        painter.restore()
