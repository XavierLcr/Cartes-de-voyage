################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.216 – Afrique du Sud                                                     #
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


def draw_south_africa_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    Au Cap, un nuage plat recouvre souvent la Montagne de la Table : tout le monde l'appelle « la
    nappe ». Les « Big Five » (rhinocéros, léopard, éléphant, lion, buffle) ont donc mis le couvert, et
    les manchots du Cap font le service, déjà en tenue. L'un d'eux sonne le repas à la vuvuzela. Sous la
    montagne, les maisons colorées de Bo-Kaap ; protée royale, fleur nationale, au centre de la table ;
    frise d'après les façades peintes des Ndebele.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (80.4, 9.6)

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

    # 1.2 -- La Montagne de la Table -------------------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 70),
            degrade(0, 0, 0, 60, "#1E8EBE", "#7ECED2", "#FFEEB6", "#FFCE8E"),
        )
        x, y = SOLEIL
        rayons(x, y, 26, 130, "#FFFBE0", 74)
        halo(x, y, 26, 24, "#FFF2B2", 245)
        ovale(x, y, 5.4, 5.4, "#FFFDE6")
        alea = random.Random(1652)
        for cx, cy, l, h in ((32.0, 9.0, 7.0, 2.2), (96.0, 22.0, 6.0, 2.0)):
            nuage(cx, cy, l, h, "#FFFFFF", "#FFF2DE", "#9ED2DA", alea, 22)

    def table_du_cap():
        """Falaise plate entre le pic du Diable et la Tête de Lion."""
        alea = random.Random(1086)
        remplir(
            trace(
                (-1, 58),
                (3.4, 48.6),
                (6.0, 47.6),
                (9.0, 52.0),
                (16, 60),
                (16, 72),
                (-1, 72),
            ),
            degrade(0, 47, 0, 72, "#C2927E", "#7E6E86", "#5E8E6A"),
        )
        remplir(
            trace(
                (84, 66),
                (91, 57.0),
                (94.4, 50.4),
                (96.6, 49.6),
                (98.4, 53.0),
                (101, 56),
                (101, 72),
                (84, 72),
            ),
            degrade(0, 49, 0, 72, "#D29E7E", "#8E7282", "#5E8E6A"),
        )
        falaise = trace(
            (1.6, 72), (4.6, 57.0), (5.8, 45.6), (95.4, 45.6), (96.6, 57.4), (100, 72)
        )
        remplir(
            falaise, degrade(0, 45, 0, 72, "#E2AE8E", "#C28E82", "#8E7286", "#6E8E6E")
        )
        with decoupe(falaise):
            x = 3.0
            while x < 100:  # contreforts verticaux
                l = alea.uniform(2.2, 4.4)
                h = alea.uniform(14, 19)
                remplir(
                    trace(
                        (x, 45),
                        (x + 0.42 * l, 45),
                        (x + 0.3 * l, 45 + 0.6 * h),
                        (x - 0.4 * l, 45 + h),
                    ),
                    rgba("#FFDCB2", 125),
                )
                remplir(
                    trace(
                        (x + 0.55 * l, 45),
                        (x + 0.95 * l, 45),
                        (x + 1.1 * l, 45 + h),
                        (x + 0.6 * l, 45 + 0.7 * h),
                    ),
                    rgba("#5E4270", 105),
                )
                x += l
            for y in (52.4, 57.6):
                trait(
                    trace(*zigzag(6, y, 96, y + 0.4, 34, 0.5, alea), ferme=False),
                    rgba("#6E4A6A", 105),
                    0.34,
                )
            remplir(
                trace(
                    (4, 73),
                    (4, 65),
                    (16, 61.4, 24, 64.4),
                    (36, 60.4, 50, 64.0),
                    (64, 60.6, 76, 64.2),
                    (88, 61.4, 98, 66),
                    (98, 73),
                ),
                degrade(0, 61, 0, 72, "#8EB26E", "#4E8A5E"),
            )
            for _ in range(60):
                feuillu(
                    alea.uniform(4, 97),
                    alea.uniform(64.6, 70),
                    alea.uniform(0.9, 1.7),
                    alea.uniform(0.6, 1.0),
                    "#2E6A4E",
                    "#5E9A5A",
                    "#C2D27E",
                    alea,
                    0.6,
                )

    def nappe():
        """Le nuage : à plat sur la table, puis en plis qui débordent."""
        alea = random.Random(7)
        remplir(
            trace(
                (3.6, 47.4),
                (3.0, 43.0, 10, 42.8),
                (91, 42.8),
                (98, 43.0, 97.4, 47.4),
                (94, 52),
                (7, 52),
            ),
            degrade(0, 42.6, 0, 52, "#FFFFFF", "#F6F9FE", "#E2ECF8"),
        )
        liste = []
        for k in range(30):
            x = 4.4 + 92.2 * k / 29
            chute = (
                3.0 + 2.6 * (1 + math.sin(1.15 * k + 0.6)) + (2.0 if k % 6 == 2 else 0)
            )
            for j in range(4):
                liste.append(
                    (
                        x + alea.uniform(-0.8, 0.8),
                        49.6 + chute * j / 3,
                        3.7 - 0.62 * j + alea.uniform(-0.3, 0.4),
                    )
                )
        liste.sort(key=lambda b: -b[1])
        bouffees(liste, "#FFFFFF", "#FFFFFF", "#C6D8EE")
        remplir(
            trace(
                (4.0, 47.6),
                (3.4, 43.2, 10, 43.0),
                (91, 43.0),
                (97.6, 43.2, 97.0, 47.6),
                (50, 52.0, 4.0, 47.6),
            ),
            degrade(0, 43, 0, 50, "#FFFFFF", rgba("#FFFFFF", 235), rgba("#FFFFFF", 0)),
        )

    # 1.3 -- Les convives ------------------------------------------------------

    def serviette(c1, c2, l=6.4):
        """Nouée autour du cou, à carreaux ; pointe vers la table."""
        p = trace(
            (-l, -4.6), (0, -2.2, l, -4.6), (0.7 * l, 1.6), (0, 4.6), (-0.7 * l, 1.6)
        )
        remplir(p, c1)
        with decoupe(p):
            for k in range(-4, 5):
                ligne(2.0 * k, -6, 2.0 * k, 6, rgba(c2, 170), 0.8)
                ligne(-8, 2.0 * k, 8, 2.0 * k, rgba(c2, 170), 0.8)
        trait(
            trace((-l, -4.6), (0, -2.2, l, -4.6), ferme=False),
            mix(c1, "#3E1E3E", 0.25),
            0.5,
        )

    def yeux(x, y, r, iris, dx=0.0, dy=0.0):
        for s in (-1, 1):
            ovale(x * s, y, r, 1.08 * r, "#FFFFFF")
            ovale(x * s + dx * r, y + dy * r, 0.6 * r, 0.7 * r, iris)
            ovale(x * s + dx * r, y + dy * r, 0.34 * r, 0.42 * r, "#160E1A")
            ovale(
                x * s + dx * r - 0.22 * r,
                y + dy * r - 0.26 * r,
                0.18 * r,
                0.2 * r,
                "#FFFFFF",
            )

    def elephant():
        """Il sert le vin du Cap avec sa trompe."""
        clair, ton, ombre = "#CEC6D6", "#9A92AE", "#625A7E"
        remplir(
            trace((-15, 6), (-15, -9, -8, -13), (8, -13), (15, -9, 15, 6)),
            degrade(-15, 0, 15, 0, ombre, ton, ton, ombre),
        )
        for s in (-1, 1):
            oreille = trace(
                (6.0 * s, -34.0),
                (14.0 * s, -40.6, 20.6 * s, -34.4),
                (24.6 * s, -25.0, 19.6 * s, -15.0),
                (14.0 * s, -8.8, 7.0 * s, -15.6),
            )
            remplir(
                oreille, degrade(0, -38, 0, -10, clair if s > 0 else ton, ton, ombre)
            )
            remplir(
                trace(
                    (8.0 * s, -31.0),
                    (14.6 * s, -36.6, 18.4 * s, -31.6),
                    (21.0 * s, -24.6, 17.4 * s, -17.6),
                    (13.0 * s, -12.6, 8.4 * s, -18.0),
                ),
                rgba("#E2A6B2", 120),
            )
        crane = trace(
            (0, -37.6),
            (5.0, -39.0, 8.0, -34.6),
            (10.6, -29.0, 9.4, -22.0),
            (8.6, -14.0, 4.6, -10.0),
            (-4.6, -10.0),
            (-8.6, -14.0, -9.4, -22.0),
            (-10.6, -29.0, -8.0, -34.6),
            (-5.0, -39.0, 0, -37.6),
        )
        remplir(crane, degrade(-10, 0, 10, 0, ton, clair, ton))
        yeux(5.6, -25.4, 1.5, "#7E4A2E", 0.35, 0.25)
        for s in (-1, 1):
            remplir(
                trace(
                    (3.6 * s, -26.0),
                    (5.6 * s, -28.8, 7.6 * s, -25.6),
                    (5.6 * s, -26.6, 3.6 * s, -26.0),
                ),
                ton,
            )
            courbe(3.6 * s, -29.6, 5.4 * s, -31.4, 7.4 * s, -29.8, ombre, 0.6)
            ovale(6.8 * s, -20.4, 1.6, 1.1, rgba("#F28E9E", 130))
        for s in (-1, 1):  # défenses
            remplir(
                ruban(
                    lisser([(4.4 * s, -15.4), (6.0 * s, -10.0), (9.4 * s, -8.0)], 8),
                    (1.5, 1.2, 0.2),
                ),
                degrade(0, -16, 0, -7, "#E2CEB2", "#FFFDF0"),
            )
        remplir(trace((-3.6, -12.0), (0, -7.4, 3.6, -12.0)), "#8E3A4E")

    def trompe():
        clair, ton, ombre = "#CEC6D6", "#9A92AE", "#625A7E"
        axe = lisser(
            [
                (0, -22.4),
                (1.2, -14.6),
                (3.8, -8.6),
                (2.4, -4.6),
                (-1.6, -5.6),
                (-2.0, -11.0),
            ],
            9,
        )
        p = ruban(axe, (4.2, 3.9, 3.2, 2.7, 2.2, 1.7))
        p.addEllipse(QPointF(0, -22.4), 4.2, 3.4)
        p.setFillRule(Qt.FillRule.WindingFill)
        remplir(p, degrade(-5, 0, 8, 0, ton, clair, ton, ombre))
        for i in range(6, len(axe) - 4, 4):
            (xa, ya), (xb, yb) = axe[i - 1], axe[i + 1]
            with repere(*axe[i], 1, math.degrees(math.atan2(yb - ya, xb - xa))):
                l = 3.5 - 1.8 * i / len(axe)
                courbe(0, -l, 1.0, 0, 0, l, rgba(ombre, 130), 0.34)
        # Bouteille et filet de vin
        with repere(-2.4, -11.6, 1, -108):
            remplir(
                trace(
                    (-1.9, 4.4),
                    (-1.9, -2.6),
                    (-1.7, -4.2, -0.75, -4.8),
                    (-0.75, -8.4),
                    (0.75, -8.4),
                    (0.75, -4.8),
                    (1.7, -4.2, 1.9, -2.6),
                    (1.9, 4.4),
                ),
                degrade(-2, 0, 2, 0, "#143A34", "#3E8E5E", "#1E4E3E"),
            )
            remplir(rect(-1.9, -1.4, 3.8, 4.6), "#FFF6DE")
            remplir(etoile(0, 1.0, 1.2), "#C2283E")
        trait(
            trace((-10.6, -8.6), (-11.6, -8.0, -11.6, -2.4), ferme=False),
            "#A81E3E",
            0.6,
        )
        ovale(-2.1, -11.4, 1.7, 1.9, ton)

    def rhinoceros():
        clair, ton, ombre = "#D6C6BE", "#A8968E", "#6A5866"
        remplir(
            trace((-10.6, 6), (-11, -6, -6, -10), (6, -10), (11, -6, 10.6, 6)),
            degrade(-10, 0, 10, 0, ombre, ton, ombre),
        )
        serviette("#FFFFFF", "#3E8EC2")
        for s in (-1, 1):
            remplir(
                trace(
                    (3.6 * s, -23.0),
                    (3.2 * s, -28.4, 6.6 * s, -30.4),
                    (8.8 * s, -26.6, 7.0 * s, -21.4),
                ),
                ton,
            )
            remplir(
                trace(
                    (4.6 * s, -23.4),
                    (4.4 * s, -27.0, 6.4 * s, -28.6),
                    (7.6 * s, -25.6, 6.2 * s, -22.4),
                ),
                "#E2A2A2",
            )
        tete = trace(
            (0, -25.4),
            (5.0, -25.6, 7.0, -21.0),
            (8.4, -16.0, 6.4, -12.6),
            (9.4, -9.0, 8.4, -5.0),
            (6.4, -0.6, 0, -0.4),
            (-6.4, -0.6, -8.4, -5.0),
            (-9.4, -9.0, -6.4, -12.6),
            (-8.4, -16.0, -7.0, -21.0),
            (-5.0, -25.6, 0, -25.4),
        )
        remplir(tete, degrade(-8, 0, 8, 0, ton, clair, ton, ombre))
        yeux(5.0, -17.4, 1.45, "#5E3426", 0.3, 0.2)
        for s in (-1, 1):
            remplir(
                trace(
                    (3.2 * s, -18.2),
                    (5.0 * s, -20.6, 6.8 * s, -17.6),
                    (5.0 * s, -18.8, 3.2 * s, -18.2),
                ),
                ton,
            )
            ovale(4.4 * s, -5.6, 0.95, 1.3, ombre)
            for k in range(2):
                courbe(
                    3.6 * s,
                    -13.4 - 1.0 * k,
                    5.4 * s,
                    -12.6 - 1.0 * k,
                    6.6 * s,
                    -13.8 - 1.0 * k,
                    rgba(ombre, 150),
                    0.34,
                )
        trait(trace((-5.4, -3.2), (0, -0.8, 5.4, -3.2), ferme=False), ombre, 0.7)
        remplir(
            trace(
                (-2.0, -17.0),
                (-1.6, -21.0, 0.2, -24.4),
                (1.8, -21.0, 2.0, -17.0),
                (0, -16.0, -2.0, -17.0),
            ),
            degrade(-2, 0, 2, 0, "#F2E2CE", "#A28A82"),
        )
        remplir(
            trace(
                (-3.0, -8.0),
                (-2.8, -15.0, 0.4, -21.0),
                (2.6, -15.0, 3.0, -8.0),
                (0, -6.4, -3.0, -8.0),
            ),
            degrade(-3, 0, 3, 0, "#FFF6E2", "#DCC6B2", "#9A8280"),
        )

    def rosette(x, y, r):
        for a in (10, 130, 250):
            t = math.radians(a)
            ovale(
                x + 0.62 * r * math.cos(t),
                y + 0.55 * r * math.sin(t),
                0.46 * r,
                0.4 * r,
                "#4E2A22",
            )
        ovale(x, y, 0.36 * r, 0.32 * r, "#C2762E")

    def leopard():
        clair, ton, ombre = "#FFDC8E", "#F2AE46", "#B26E2E"
        remplir(
            trace((-9.6, 6), (-10, -4, -5.4, -8), (5.4, -8), (10, -4, 9.6, 6)),
            degrade(-10, 0, 10, 0, ombre, ton, ombre),
        )
        for x, y in (
            (-7.6, -0.6),
            (7.6, -0.6),
            (-8.0, 3.4),
            (8.0, 3.4),
            (-5.8, -4.6),
            (5.8, -4.6),
        ):
            rosette(x, y, 1.3)
        serviette("#FFD23E", "#E2464E", 5.6)
        with repere(0, -12.0, 1, 5):
            for s in (-1, 1):
                ovale(6.0 * s, -6.8, 2.5, 2.5, "#4E2A22")
                ovale(5.8 * s, -6.4, 1.6, 1.7, "#F2C2AE")
            crane = trace(
                (0, -8.6),
                (5.6, -8.6, 7.4, -4.4),
                (9.2, -0.8, 8.2, 1.6),
                (8.6, 5.4, 5.6, 5.8),
                (3.6, 7.8, 0, 7.8),
                (-3.6, 7.8, -5.6, 5.8),
                (-8.6, 5.4, -8.2, 1.6),
                (-9.2, -0.8, -7.4, -4.4),
                (-5.6, -8.6, 0, -8.6),
            )
            remplir(crane, radial(1, -3, 12, clair, ton, ombre))
            for s in (-1, 1):
                ovale(3.0 * s, -2.4, 2.4, 2.1, "#FFF2D2")
                for x, y, r in (
                    (1.0, -7.2, 0.6),
                    (2.8, -6.6, 0.7),
                    (0.8, -5.2, 0.5),
                    (4.8, -5.2, 0.7),
                    (7.0, 0.6, 0.6),
                    (6.6, 2.8, 0.55),
                    (7.2, -1.8, 0.55),
                ):
                    ovale(x * s, y, r, 0.76 * r, "#4E2A22")
            yeux(3.0, -1.8, 1.65, "#5EA85E", 0.2, 0.25)
            gueule = trace(
                (-3.6, 3.8),
                (0, 5.2, 3.6, 3.8),
                (2.6, 7.8, 0, 7.8),
                (-2.6, 7.8, -3.6, 3.8),
            )
            remplir(gueule, "#7E1E2E")
            ovale(1.0, 7.6, 1.7, 2.0, "#FF8E9E")
            for s in (-1, 1):
                ovale(1.9 * s, 3.0, 2.4, 1.75, "#FFFFFF")
                for k in range(2):
                    courbe(
                        3.4 * s,
                        2.7 + 0.8 * k,
                        7.0 * s,
                        2.2 + 1.2 * k,
                        10.4 * s,
                        2.2 + 2.0 * k,
                        rgba("#FFFFFF", 230),
                        0.26,
                    )
            remplir(
                trace(
                    (-1.4, 0.8),
                    (0, 0.2, 1.4, 0.8),
                    (0.9, 2.2, 0, 2.5),
                    (-0.9, 2.2, -1.4, 0.8),
                ),
                "#4E2A22",
            )

    def lion():
        clair, ton, ombre = "#FFE09A", "#F2B656", "#C27E36"
        remplir(
            trace((-11, 6), (-11, -6, -6, -9), (6, -9), (11, -6, 11, 6)),
            degrade(-11, 0, 11, 0, ombre, ton, ombre),
        )
        for rang, (r, n, l, c1, c2) in enumerate(
            (
                (7.4, 20, 7.2, "#7E3A26", "#8E4628"),
                (6.4, 18, 6.0, "#A8562A", "#BE662E"),
                (5.2, 16, 5.0, "#D27E36", "#E2924A"),
            )
        ):
            for k in range(n):  # crinière en trois rangs
                a = 360 / n * (k + 0.5 * (rang % 2))
                t = math.radians(a)
                plume(
                    r * 0.62 * math.cos(t),
                    -14.4 + r * 0.62 * math.sin(t),
                    a,
                    l,
                    1.9,
                    c1 if k % 2 else c2,
                )
        for s in (-1, 1):
            ovale(6.4 * s, -21.4, 2.3, 2.3, ton)
            ovale(6.3 * s, -21.0, 1.4, 1.5, "#8E4628")
        crane = trace(
            (0, -22.4),
            (5.0, -22.4, 6.4, -18.4),
            (7.8, -14.4, 6.6, -11.4),
            (5.6, -7.0, 0, -6.6),
            (-5.6, -7.0, -6.6, -11.4),
            (-7.8, -14.4, -6.4, -18.4),
            (-5.0, -22.4, 0, -22.4),
        )
        remplir(crane, radial(1.4, -17, 11, clair, ton, ombre))
        remplir(
            trace((-1.3, -18.4), (1.3, -18.4), (2.0, -12.4), (-2.0, -12.4)),
            rgba("#FFF2C6", 150),
        )
        yeux(3.3, -16.6, 1.5, "#A85E1E", -0.35, 0.1)
        for s in (-1, 1):
            trait(
                trace((1.4 * s, -19.0), (3.4 * s, -20.0, 5.4 * s, -18.6), ferme=False),
                "#8E4628",
                0.7,
            )
        gueule = trace(
            (-3.6, -10.4),
            (0, -9.2, 3.6, -10.4),
            (2.8, -6.2, 0, -6.2),
            (-2.8, -6.2, -3.6, -10.4),
        )
        remplir(gueule, "#7E1E2E")
        ovale(0, -6.9, 1.9, 1.0, "#FF8E9E")
        for s in (-1, 1):
            ovale(1.9 * s, -11.2, 2.4, 1.75, "#FFF6E2")
            for k in range(3):
                ovale(
                    1.6 * s + 0.7 * s * k, -11.2 + 0.4 * (k % 2), 0.17, 0.17, "#8E4628"
                )
        remplir(
            trace(
                (-1.8, -13.6),
                (0, -14.2, 1.8, -13.6),
                (1.1, -11.8, 0, -11.4),
                (-1.1, -11.8, -1.8, -13.6),
            ),
            "#5E2A26",
        )
        with repere(0, 0.6, 0.9):
            serviette("#FFFFFF", "#E2464E")

    def buffle():
        clair, ton, ombre = "#7E6A76", "#4E3E4E", "#2A1E30"
        remplir(
            trace((-11, 6), (-11.4, -6, -6, -10), (6, -10), (11.4, -6, 11, 6)),
            degrade(-11, 0, 11, 0, ombre, ton, ombre),
        )
        serviette("#8ED2B2", "#FFFFFF", 6.0)
        for s in (-1, 1):  # oreilles tombantes et frangées
            remplir(
                trace(
                    (5.4 * s, -18.4),
                    (9.0 * s, -18.0, 11.4 * s, -12.6),
                    (8.0 * s, -12.0, 5.0 * s, -15.0),
                ),
                ton,
            )
            for k in range(4):
                ligne(
                    (7.0 + 1.2 * k) * s,
                    -13.6 - 0.1 * k,
                    (7.2 + 1.3 * k) * s,
                    -11.4,
                    ombre,
                    0.5,
                )
        tete = trace(
            (0, -22),
            (5.4, -22, 6.4, -17.6),
            (7.0, -13.0, 5.6, -9.6),
            (6.8, -5.0, 4.6, -2.4),
            (2.6, -0.8, 0, -0.8),
            (-2.6, -0.8, -4.6, -2.4),
            (-6.8, -5.0, -5.6, -9.6),
            (-7.0, -13.0, -6.4, -17.6),
            (-5.4, -22, 0, -22),
        )
        remplir(tete, degrade(-7, 0, 7, 0, ton, clair, ton, ombre))
        yeux(4.0, -15.2, 1.5, "#8E5A2E", -0.3, 0.2)
        for s in (-1, 1):
            remplir(
                trace(
                    (2.2 * s, -16.0),
                    (4.0 * s, -18.0, 5.8 * s, -15.4),
                    (4.0 * s, -16.6, 2.2 * s, -16.0),
                ),
                ton,
            )
        ovale(0, -5.2, 5.0, 3.6, degrade(0, -9, 0, -2, "#2A1E30", "#5E4A5A"))
        for s in (-1, 1):
            ovale(2.2 * s, -6.0, 1.05, 0.8, "#120A16")
        trait(trace((-2.6, -3.2), (0, -1.8, 2.6, -3.2), ferme=False), "#B28E9E", 0.55)
        ovale(0, -7.8, 2.2, 0.6, rgba("#FFFFFF", 90))
        for s in (-1, 1):  # le casque de cornes, d'un seul tenant
            corne = trace(
                (0, -24.6),
                (4.0 * s, -26.0, 7.0 * s, -22.6),
                (9.4 * s, -18.0, 11.6 * s, -20.4),
                (12.6 * s, -23.4, 10.0 * s, -27.4),
                (14.8 * s, -24.0, 13.8 * s, -18.6),
                (11.6 * s, -13.6, 7.0 * s, -17.0),
                (3.6 * s, -19.6, 0, -18.4),
            )
            remplir(corne, degrade(0, -26, 0, -15, "#E2D2C2", "#A28E8E", "#6A5866"))
            for k in range(3):
                courbe(
                    (2.0 + 1.7 * k) * s,
                    -24.6 + 0.5 * k,
                    (2.6 + 1.7 * k) * s,
                    -21.6 + 0.4 * k,
                    (1.8 + 1.8 * k) * s,
                    -19.0 + 0.5 * k,
                    rgba("#4E3E4E", 120),
                    0.32,
                )
        ligne(0, -24.4, 0, -18.6, rgba("#4E3E4E", 170), 0.4)

    # 1.4 -- Le couvert --------------------------------------------------------

    def verre(x, y, e=1.0, plein=True):
        with repere(x, y, e):
            ovale(0, 0, 1.7, 0.45, "#C2D6EA")
            ligne(0, 0, 0, -2.4, "#C2D6EA", 0.5)
            coupe = trace((-1.7, -6.6), (-2.2, -2.4, 0, -2.2), (2.2, -2.4, 1.7, -6.6))
            remplir(coupe, rgba("#EAF6FF", 170))
            if plein:
                remplir(
                    trace(
                        (-1.85, -4.9),
                        (1.85, -4.9),
                        (1.8, -2.5, 0, -2.4),
                        (-1.8, -2.5, -1.85, -4.9),
                    ),
                    "#A81E3E",
                )
            trait(coupe, "#FFFFFF", 0.32)

    def couvert(x, y, main, fourchette):
        """Poing posé sur la nappe, couvert dressé."""
        if fourchette:
            ligne(x, y, x, y - 5.4, "#D2DAE6", 0.8)
            for d in (-0.95, 0, 0.95):
                ligne(x + d, y - 5.4, x + d, y - 8.2, "#D2DAE6", 0.46)
            ligne(x - 0.95, y - 5.4, x + 0.95, y - 5.4, "#D2DAE6", 0.7)
        else:
            ligne(x, y, x, y - 4.0, "#A8B2C6", 0.9)
            remplir(
                trace(
                    (x - 0.7, y - 3.8),
                    (x - 0.7, y - 9.0),
                    (x + 1.3, y - 7.6, x + 0.9, y - 3.8),
                ),
                "#E6ECF6",
            )
        ovale(x, y - 1.4, 2.2, 1.8, main)
        for k in range(3):
            ligne(
                x - 1.0 + 1.0 * k,
                y - 0.6,
                x - 1.0 + 1.0 * k,
                y - 2.0,
                rgba("#4E2A2E", 130),
                0.3,
            )

    def protee(x, y, e):
        """Protée royale, artichaut rose au cœur d'argent."""
        with repere(x, y, e):
            for k in range(9):
                plume(0, 0, -178 + 22 * k, 6.6, 1.25, "#D23E6E" if k % 2 else "#E25E86")
            for k in range(8):
                plume(
                    0, 0.2, -167 + 22 * k, 5.6, 1.15, "#F78EA8" if k % 2 else "#FFB2BE"
                )
            ovale(
                0,
                -1.0,
                3.4,
                2.7,
                degrade(0, -4, 0, 1.6, "#FFFFFF", "#F6D6DE", "#E2A2B6"),
            )
            for k in range(7):
                courbe(
                    -2.4 + 0.8 * k,
                    1.0,
                    -2.0 + 0.66 * k,
                    -1.6,
                    -1.1 + 0.36 * k,
                    -3.4,
                    rgba("#C26E8E", 150),
                    0.24,
                )

    def dessus_de_table():
        for x in (15.6, 33.0, 71.4, 89.0):
            ovale(x, 47.0, 5.6, 1.15, "#B2C6DE")
            ovale(x, 46.8, 5.2, 1.0, "#FFFFFF")
            ovale(x, 46.8, 3.4, 0.6, "#5E9ECE")
            ovale(x, 46.8, 2.8, 0.48, "#FFFFFF")
        with repere(59.4, 47.4, 0.9):
            remplir(
                trace(
                    (-4.0, -5.8),
                    (-5.0, -2.0, -2.4, 0),
                    (2.4, 0),
                    (5.0, -2.0, 4.0, -5.8),
                ),
                degrade(-5, 0, 5, 0, "#2E7EB2", "#6EC2E2", "#1E5E96"),
            )
            for k in range(4):
                remplir(
                    trace(
                        (-4.1 + 2.1 * k, -2.8),
                        (-3.1 + 2.1 * k, -4.4),
                        (-2.1 + 2.1 * k, -2.8),
                        (-3.1 + 2.1 * k, -1.2),
                    ),
                    "#FFFFFF",
                )
            for s in (-1, 1):
                plume(3.0 * s, -5.0, -90 + 66 * s, 6.0, 1.5, "#4E8E5E")
            protee(0, -6.2, 0.92)
        for x in (24.4, 40.6, 82.6):
            verre(x, 47.4)

    # 1.5 -- Bo-Kaap et la plage -----------------------------------------------

    def bo_kaap():
        """Façades vives, encadrements blancs."""
        alea = random.Random(1760)
        couleurs = (
            "#F26E8E",
            "#3EB2A2",
            "#FFC23E",
            "#7E6ECE",
            "#F2824A",
            "#5EB24E",
            "#E2466E",
            "#2E9ED2",
            "#FFD98E",
            "#C25EB2",
        )
        x = -2.0
        k = 0
        while x < 101:
            l = alea.uniform(9.0, 11.6)
            h = alea.uniform(9.4, 12.4)
            c = couleurs[k % len(couleurs)]
            y = 79.6
            remplir(
                rect(x, y - h, l, h + 1),
                degrade(
                    x, 0, x + l, 0, mix(c, "#3E2E6E", 0.2), c, mix(c, "#FFFFFF", 0.2)
                ),
            )
            forme = k % 3
            if forme == 0:
                remplir(rect(x - 0.2, y - h - 0.5, l + 0.4, 1.2), "#FFFFFF")
            elif forme == 1:
                remplir(
                    trace(
                        (x, y - h),
                        (x + 0.2 * l, y - h - 0.6, x + 0.3 * l, y - h - 1.8),
                        (x + 0.5 * l, y - h - 3.4, x + 0.7 * l, y - h - 1.8),
                        (x + 0.8 * l, y - h - 0.6, x + l, y - h),
                    ),
                    "#FFFFFF",
                )
                ovale(x + 0.5 * l, y - h - 0.6, 0.66, 0.66, c)
            else:
                for j in range(4):
                    remplir(
                        rect(x + j * 0.27 * l, y - h - 1.0, 0.16 * l, 1.2), "#FFFFFF"
                    )
                ligne(x, y - h, x + l, y - h, "#FFFFFF", 0.5)
            for px in (0.2, 0.76):
                remplir(rect(x + px * l - 1.25, y - h + 2.2, 2.5, 3.6), "#FFFFFF")
                remplir(rect(x + px * l - 0.9, y - h + 2.6, 1.8, 2.8), "#2E4E7E")
                ligne(x + px * l, y - h + 2.6, x + px * l, y - h + 5.4, "#FFFFFF", 0.26)
            remplir(rect(x + 0.48 * l - 1.2, y - 6.0, 2.4, 7.0), "#FFFFFF")
            remplir(
                rect(x + 0.48 * l - 0.85, y - 5.5, 1.7, 6.5),
                mix(couleurs[(k + 4) % 10], "#2E1E4E", 0.25),
            )
            x += l
            k += 1

    def plage():
        alea = random.Random(33)
        remplir(
            rect(-1, 79.2, 102, 15),
            degrade(0, 79, 0, 93, "#FFE8BE", "#F6CE96", "#DCA272"),
        )
        for _ in range(nombre(130)):
            ovale(
                alea.uniform(0, 100),
                alea.uniform(80, 93),
                0.26,
                0.15,
                rgba(alea.choice(("#B27E56", "#FFFFFF")), 160),
            )
        for x, y, rx, ry in (
            (2.6, 84.6, 6.4, 4.4),
            (97.0, 83.6, 6.0, 4.0),
        ):  # gros galets de granite
            ovale(x, y + 0.8 * ry, 1.1 * rx, 0.3 * ry, rgba("#8E5E4E", 110))
            ovale(
                x,
                y,
                rx,
                ry,
                radial(x + 1.6, y - 2.0, 1.5 * rx, "#F6E2D2", "#C2A69E", "#8E7282"),
            )

    # 1.6 -- Le service --------------------------------------------------------

    def manchot(accessoire):
        """Manchot du Cap, frac naturel et nœud papillon ; origine aux pieds."""
        noir, blanc = "#1E1C2E", "#FFFFFF"
        ovale(0, 0.3, 6.6, 1.0, rgba("#8E5E4E", 120))
        for s in (-1, 1):
            remplir(
                trace(
                    (2.6 * s - 1.4, -1.2),
                    (2.6 * s + 1.4, -1.2),
                    (2.6 * s + 2.4, 0.7),
                    (2.6 * s - 1.6, 0.7),
                ),
                "#2E2A3E",
            )
        corps = trace(
            (0, -17.4),
            (5.0, -16.6, 6.4, -9.0),
            (7.0, -2.0, 3.4, -0.6),
            (-3.4, -0.6),
            (-7.0, -2.0, -6.4, -9.0),
            (-5.0, -16.6, 0, -17.4),
        )
        remplir(corps, degrade(-7, 0, 7, 0, noir, "#3E3C56", noir))
        ventre = trace(
            (0, -16.6),
            (4.0, -15.8, 4.8, -9.0),
            (5.2, -2.6, 2.4, -1.2),
            (-2.4, -1.2),
            (-5.2, -2.6, -4.8, -9.0),
            (-4.0, -15.8, 0, -16.6),
        )
        remplir(ventre, degrade(-5, 0, 5, 0, "#DCE2F2", blanc, blanc))
        trait(
            trace(
                (-3.9, -2.8),
                (-4.2, -13.6, 0, -13.9),
                (4.2, -13.6, 3.9, -2.8),
                ferme=False,
            ),
            noir,
            0.95,
        )
        for x, y in ((-1.8, -9.6), (1.4, -7.4), (-0.6, -4.8), (2.0, -10.8)):
            ovale(x, y, 0.32, 0.36, noir)
        # Tête
        ovale(0, -20.4, 4.2, 4.3, noir)
        for s in (-1, 1):
            remplir(
                trace(
                    (0.6 * s, -17.0),
                    (4.4 * s, -16.8, 3.9 * s, -20.6),
                    (3.6 * s, -23.4, 2.0 * s, -23.6),
                    (3.0 * s, -20.6, 0.6 * s, -17.0),
                ),
                blanc,
            )
            remplir(
                trace(
                    (1.0 * s, -20.6),
                    (1.0 * s, -22.8, 2.6 * s, -22.6),
                    (3.0 * s, -21.6, 2.8 * s, -20.6),
                ),
                "#FF9EAE",
            )
            ovale(1.7 * s, -20.5, 0.95, 1.0, blanc)
            ovale(1.7 * s + 0.15, -20.4, 0.55, 0.62, "#14101E")
            ovale(1.7 * s, -20.7, 0.18, 0.2, blanc)
        if accessoire != "vuvuzela":
            remplir(
                trace(
                    (-1.0, -19.6),
                    (0, -20.4, 1.0, -19.6),
                    (0.5, -17.2, 0, -16.9),
                    (-0.5, -17.2, -1.0, -19.6),
                ),
                "#3E3A4E",
            )
            ligne(-0.4, -17.7, 0.4, -17.7, "#D2CEDC", 0.4)
        for s in (-1, 1):
            remplir(trace((0, -15.4), (2.9 * s, -17.0), (2.9 * s, -13.8)), "#E2283E")
        ovale(0, -15.4, 0.75, 0.75, "#A81428")

    def aileron(x, y, angle, l=8.4):
        with repere(x, y, 1, angle):
            remplir(
                trace(
                    (-0.6, -1.4), (0.5 * l, -2.2, l, -0.3), (0.55 * l, 1.8, -0.6, 1.5)
                ),
                degrade(0, -2, 0, 2, "#4E4C6A", "#1E1C2E"),
            )

    def cloche(x, y):
        """Plat sous cloche d'argent."""
        ovale(x, y, 6.6, 1.2, "#8E9AB6")
        ovale(x, y - 0.4, 6.4, 1.0, "#F2F6FC")
        remplir(
            trace(
                (x - 5.2, y - 0.5),
                (x - 5.2, y - 6.6, x, y - 6.8),
                (x + 5.2, y - 6.6, x + 5.2, y - 0.5),
            ),
            degrade(x - 5, 0, x + 5, 0, "#A2AEC6", "#FFFFFF", "#C2CCDE", "#7E8AA8"),
        )
        ovale(x, y - 7.3, 0.9, 0.9, "#D2DAE8")
        courbe(x - 3.6, y - 2.0, x - 3.4, y - 5.0, x - 1.0, y - 5.8, "#FFFFFF", 0.6)

    def boerewors(x, y):
        """Longue saucisse grillée, servie en spirale."""
        ovale(x, y, 6.6, 1.4, "#8E9AB6")
        ovale(x, y - 0.4, 6.4, 1.2, "#F2F6FC")
        spire = [
            (
                x + (4.6 - 0.105 * k) * math.cos(0.42 * k),
                y - 2.0 + 0.44 * (4.6 - 0.105 * k) * math.sin(0.42 * k),
            )
            for k in range(40)
        ]
        p = trace(*spire, ferme=False)
        trait(p, "#6E2E1E", 1.5)
        trait(p, "#B2562E", 0.9)
        trait(p, rgba("#FFC28E", 150), 0.26)
        for dx in (-2.4, 0.4, 3.0):
            trait(
                trace(
                    (x + dx, y - 5.0),
                    (x + dx + 1.4, y - 6.6, x + dx, y - 8.0),
                    (x + dx - 1.2, y - 9.4, x + dx + 0.2, y - 10.6),
                    ferme=False,
                ),
                rgba("#FFFFFF", 200),
                0.5,
            )

    def vuvuzela():
        remplir(
            trace(
                (-0.5, -19.1),
                (0.5, -17.9),
                (8.0, -22.6, 13.4, -25.3),
                (9.8, -29.9),
                (6.0, -25.0, -0.5, -19.1),
            ),
            degrade(0, -18, 12, -28, "#FFD23E", "#2EA85E", "#1E7E46"),
        )
        with repere(11.6, -27.6, 1, -38):
            ovale(0, 0, 1.2, 2.95, "#0E4E2E")
        for r in (3.4, 5.6, 7.8):
            a = math.radians(-38)
            p = [
                (14.0 + r * math.cos(a + t), -30.0 + r * math.sin(a + t))
                for t in (-0.5, -0.25, 0, 0.25, 0.5)
            ]
            trait(trace(*lisser(p, 4), ferme=False), "#FFFFFF", 0.7)

    # 1.7 -- Frise et drapeau --------------------------------------------------

    def frise():
        """Façade ndebele : aplats vifs cernés de noir."""
        remplir(rect(-1, 92.9, 102, 8), "#FFFFFF")
        c = 100 / 6
        noir = "#1A1626"

        def bloc(p, couleur):
            remplir(p, couleur)
            trait(p, noir, 0.5)

        for k in range(7):
            x = c * k
            for s in (-1, 1):
                bloc(
                    trace(
                        (x, 99.6),
                        (x + 5.4 * s, 99.6),
                        (x + 5.4 * s, 97.9),
                        (x + 3.7 * s, 97.9),
                        (x + 3.7 * s, 96.2),
                        (x + 2.0 * s, 96.2),
                        (x + 2.0 * s, 94.4),
                        (x, 94.4),
                    ),
                    "#2E8ECE" if s < 0 else "#F2C22E",
                )
            bloc(trace((x - 1.8, 99.6), (x, 96.0), (x + 1.8, 99.6)), "#E2464E")
            m = x + c / 2
            bloc(trace((m - 2.4, 94.4), (m + 2.4, 94.4), (m, 96.9)), "#3EA86E")
            bloc(trace((m - 2.4, 99.6), (m + 2.4, 99.6), (m, 97.1)), "#E27E2E")
            for s in (-1, 1):
                bloc(
                    trace(
                        (m + 1.0 * s, 97.0), (m + 2.8 * s, 95.4), (m + 2.8 * s, 98.6)
                    ),
                    "#7E4EA8",
                )
        ligne(-1, 92.9, 101, 92.9, noir, 0.7)

    def drapeau():
        """Six couleurs, un Y couché."""
        l, h = 18.9, 12.6
        with cadre_drapeau(l, h):
            painter.fillRect(QRectF(0, 0, l, h / 2), QColor("#E03C31"))
            painter.fillRect(QRectF(0, h / 2, l, h / 2), QColor("#001489"))
            for couleur, e in (("#FFFFFF", h / 3), ("#007749", h / 5)):
                pen = QPen(QColor(couleur), e)
                pen.setCapStyle(Qt.PenCapStyle.FlatCap)
                pen.setJoinStyle(Qt.PenJoinStyle.MiterJoin)
                painter.strokePath(
                    trace(
                        (-6.3, -4.2), (h * 0.75, h / 2), (-6.3, h + 4.2), ferme=False
                    ),
                    pen,
                )
                painter.strokePath(
                    trace((h * 0.75, h / 2), (l + 1, h / 2), ferme=False), pen
                )
            for c, d in (("#FFB81C", 7.05), ("#000000", 5.55)):
                remplir(
                    trace(
                        (-0.1, h / 2 - d * 0.68), (d, h / 2), (-0.1, h / 2 + d * 0.68)
                    ),
                    c,
                )

    # 1.8 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        table_du_cap()
        with decoupe(rect(0, 0, 100, 48)):
            for convive, x, e in (
                (elephant, 52.0, 0.98),
                (rhinoceros, 15.6, 0.94),
                (leopard, 32.6, 1.0),
                (lion, 71.6, 1.0),
                (buffle, 88.8, 0.86),
            ):
                with repere(x, 46.0, e):
                    convive()
        nappe()
        dessus_de_table()
        with repere(52.0, 46.0, 0.98):
            trompe()
        for x, main, f in ((64.4, "#F2B656", True), (78.8, "#F2B656", False)):
            couvert(x, 48.6, main, f)
        bo_kaap()
        plage()
        with repere(19.0, 91.6, 1.0):
            aileron(-5.0, -14.4, 116)
            manchot("cloche")
            cloche(10.6, -17.6)
            aileron(4.6, -13.6, -32, 7.6)
        with repere(50.0, 92.0, 1.0):
            aileron(5.0, -14.4, 64)
            manchot("plat")
            boerewors(-10.4, -17.6)
            aileron(-4.6, -13.6, 212, 7.6)
        with repere(78.4, 91.6, 1.0):
            aileron(-5.0, -14.4, 116)
            manchot("vuvuzela")
            vuvuzela()
            aileron(4.4, -13.8, -62, 9.0)
        assombrir_bords("#4E2E5E", 50)
        frise()
        drapeau()
    finally:
        painter.restore()
