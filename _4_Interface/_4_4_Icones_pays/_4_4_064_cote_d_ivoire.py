################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.064 – Côte d'Ivoire                                                      #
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


def draw_cote_d_ivoire_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    Place au zaouli, la danse masquée du peuple gouro inscrite au patrimoine de l'UNESCO : le haut
    du corps reste calme pendant que les pieds vont si vite qu'on ne les voit plus. Le danseur a
    choisi pour piste une natte où sèche le cacao, dont le pays est le premier producteur mondial,
    et les fèves sautent comme du pop-corn ! À l'orchestre, l'éléphant, emblème national, bat le
    tambour avec sa trompe, et un chimpanzé de la forêt de Taï marque la mesure en cassant des noix
    avec une pierre, ce qu'ils font vraiment. Au fond, l'immense basilique de Yamoussoukro et un
    pont de lianes. Frise en toile de Korhogo.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (60.0, 30.0)

    ORANGE, VERT = "#F77F00", "#009E60"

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

    # 1.2 -- Le soir sur Yamoussoukro ------------------------------------------

    def membre(points, largeurs, couleur):
        """Bras, patte ou tuyau, articulations arrondies."""
        p = ruban(lisser(points, 8), largeurs)
        for k, q in enumerate(points):
            r = largeurs[round(k * (len(largeurs) - 1) / (len(points) - 1))]
            p.addEllipse(QPointF(*q), r, r)
        p.setFillRule(Qt.FillRule.WindingFill)
        remplir(p, couleur)

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 60),
            degrade(0, 0, 0, 54, "#6E3E9E", "#C24E8E", "#FF8E6E", "#FFD28E"),
        )
        rayons(60, 30, 18, 100, "#FFF2C2", 40)
        halo(60, 30, 42, 30, "#FFE6A2", 220)
        ovale(60, 30, 13.6, 13.6, "#FFF6CE")
        alea = random.Random(12)
        for x, y, l, h in (
            (36.0, 9.0, 9.0, 2.6),
            (84.0, 13.0, 10.0, 2.8),
            (6.0, 29.0, 8.0, 2.4),
        ):
            nuage(x, y, l, h, "#FFE6DA", "#FFB69E", "#B26E9E", alea, 16)

    def basilique():
        """Notre-Dame-de-la-Paix : coupole, lanternon et colonnades."""
        remplir(
            trace(
                (-3, 50),
                (20, 47.6, 50, 48.8),
                (80, 47.4, 104, 49.6),
                (104, 66),
                (-3, 66),
            ),
            degrade(0, 48, 0, 64, "#7EA25E", "#4E7E52"),
        )
        pierre = degrade(4, 0, 50, 0, "#C2929E", "#FFE2C2", "#FFD2A2")
        for x, l in ((2.6, 11.4), (40.0, 11.4)):
            remplir(rect(x, 40.6, l, 10.4), pierre)
            remplir(rect(x - 0.6, 39.6, l + 1.2, 1.4), "#FFF0DA")
            for k in range(6):
                remplir(rect(x + 0.8 + 1.8 * k, 41.8, 0.9, 9.2), rgba("#7E4E6E", 170))
            cx = x + 0.5 * l
            remplir(
                trace(
                    (cx - 2.8, 39.6),
                    (cx - 2.8, 36.0, cx, 34.6),
                    (cx + 2.8, 36.0, cx + 2.8, 39.6),
                ),
                degrade(cx - 3, 0, cx + 3, 0, "#8E92B2", "#E2E6F2"),
            )
            ligne(cx, 34.8, cx, 33.0, "#FFE2A2", 0.3)
        remplir(rect(13.6, 43.0, 27.0, 8.0), pierre)
        for k in range(14):
            remplir(rect(14.4 + 1.86 * k, 44.2, 0.9, 6.8), rgba("#7E4E6E", 170))
        remplir(rect(13.0, 42.2, 28.2, 1.2), "#FFF0DA")
        remplir(rect(17.6, 34.4, 19.0, 8.0), pierre)
        for k in range(10):
            remplir(rect(18.4 + 1.84 * k, 35.6, 0.94, 6.6), rgba("#7E4E6E", 180))
        remplir(rect(16.8, 33.4, 20.6, 1.4), "#FFF0DA")
        coupole = trace(
            (17.6, 33.6), (17.6, 24.4, 27.1, 21.4), (36.6, 24.4, 36.6, 33.6)
        )
        remplir(
            coupole, degrade(17, 0, 37, 0, "#6E72A2", "#B2B6D6", "#FFF2F0", "#D2C2D2")
        )
        with decoupe(coupole):
            for k in range(-4, 5):
                courbe(
                    27.1 + 0.4 * k,
                    21,
                    27.1 + 2.0 * k,
                    25,
                    27.1 + 2.36 * k,
                    34,
                    rgba("#5E5E8E", 130),
                    0.3,
                )
        remplir(rect(25.6, 19.4, 3.0, 2.4), "#FFF0DA")
        remplir(
            trace((25.4, 19.6), (25.6, 17.8, 27.1, 17.4), (28.6, 17.8, 28.8, 19.6)),
            "#F2C24E",
        )
        ligne(27.1, 17.6, 27.1, 15.0, "#F2C24E", 0.36)
        ligne(26.3, 15.9, 27.9, 15.9, "#F2C24E", 0.36)

    def foret():
        """Lisière de Taï et pont de lianes."""
        alea = random.Random(7)
        for x, y, q in (
            (66, 47, 4.6),
            (72, 44, 5.4),
            (80, 43, 5.6),
            (88, 41, 6.4),
            (96, 38, 7.0),
        ):
            ligne(x, y, x, 60, "#5E3E4E", 1.0)
            feuillu(x, y, q, 0.76 * q, "#2E5E52", "#4E8E56", "#C2C66E", alea, 0.9)
        for x, y, q in (
            (62, 53, 4.0),
            (70, 54, 4.6),
            (79, 54.6, 4.4),
            (88, 54, 5.0),
            (97, 53, 5.4),
        ):
            feuillu(x, y, q, 0.7 * q, "#244E46", "#3E7E4E", "#A2B65E", alea, 0.9)

        def y(x, h):
            return h + 7.0 * (1 - ((x - 81.0) / 17.0) ** 2)

        for h, c, e in ((40.6, "#D2A26E", 0.4), (44.2, "#A26E46", 0.9)):
            trait(trace(*[(x, y(x, h)) for x in range(64, 99, 2)], ferme=False), c, e)
        for k in range(23):
            x = 64.6 + 1.5 * k
            ligne(x, y(x, 40.6), x + 0.6 * (-1) ** k, y(x, 44.2), "#C2925E", 0.24)

    def place():
        """Terre battue, éclairée par le couchant."""
        remplir(
            trace(
                (-3, 60.0),
                (30, 57.4, 60, 58.6),
                (84, 59.6, 104, 58.0),
                (104, 95),
                (-3, 95),
            ),
            degrade(0, 58, 0, 93, "#F2A26E", "#D2724E", "#9E4A46"),
        )
        halo(56, 78, 40, 14, "#FFE2A2", 130)
        alea = random.Random(2)
        for _ in range(nombre(130)):
            ovale(
                alea.uniform(-1, 101),
                alea.uniform(61, 92),
                alea.uniform(0.2, 0.9),
                alea.uniform(0.08, 0.2),
                rgba(alea.choice(("#FFD2A2", "#7E3240")), 110),
            )

    # 1.3 -- Le cacao ----------------------------------------------------------

    def feve(x, y, e, angle):
        with repere(x, y, e, angle):
            ovale(0, 0, 1.25, 0.8, "#5E2E26")
            ovale(-0.2, -0.24, 0.8, 0.36, "#A25E3E")

    def natte():
        halo(56, 87.6, 26, 5.4, "#5E2236", 150)
        ovale(56.0, 86.0, 25.0, 5.6, "#E2BE7E")
        ovale(56.0, 86.0, 23.6, 4.9, "#C2925A")
        alea = random.Random(5)
        for k in range(36):
            a = math.radians(10 * k)
            ligne(
                56 + 23.8 * math.cos(a),
                86 + 5.0 * math.sin(a),
                56 + 24.8 * math.cos(a),
                86 + 5.5 * math.sin(a),
                "#8E5E3A",
                0.4,
            )
        for _ in range(nombre(210)):
            a, d = alea.uniform(0, 6.283), alea.random() ** 0.5
            feve(
                56 + 22.4 * d * math.cos(a),
                86 + 4.2 * d * math.sin(a),
                0.86,
                alea.uniform(0, 180),
            )

    def feves_volantes():
        alea = random.Random(23)
        for k in range(40):
            a = math.radians(-172 + 164 * k / 39 + alea.uniform(-4, 4))
            d = alea.uniform(0.62, 1.0)
            x, y = 56 + 24.0 * d * math.cos(a), 83 + 21.0 * d * math.sin(a)
            feve(x, y, alea.uniform(0.8, 1.2), alea.uniform(0, 180))

    def cabosse(x, y, e, angle, tons):
        with repere(x, y, e, angle):
            c = trace(
                (0, -4.4),
                (3.4, -3.4, 3.0, 1.0),
                (2.6, 4.4, 0, 6.0),
                (-2.6, 4.4, -3.0, 1.0),
                (-3.4, -3.4, 0, -4.4),
            )
            remplir(c, degrade(-3, 0, 3, 0, *tons))
            with decoupe(c):
                for k in (-1.7, -0.6, 0.6, 1.7):
                    courbe(
                        0.3 * k,
                        -4.4,
                        1.3 * k,
                        0.6,
                        0.2 * k,
                        6.0,
                        rgba("#5E1E26", 130),
                        0.3,
                    )
            ligne(0, -4.2, 0, -5.8, "#7E5A3E", 0.8)

    def cacaoyer():
        """Tronc couvert de cabosses, grandes feuilles pendantes."""
        membre(
            [(99.6, 92.0), (98.4, 70.0), (99.0, 48.0), (96.6, 26.0), (98.0, 4.0)],
            (2.6, 2.1, 1.9, 1.6, 1.2),
            degrade(96, 0, 101, 0, "#A2826E", "#5E4246"),
        )
        for x, y, a, l in (
            (97.0, 12.0, 160, 15),
            (97.0, 9.0, 130, 14),
            (97.4, 6.0, -170, 13),
            (98.0, 14.0, 105, 14),
            (97.0, 18.0, 146, 11),
            (99.0, 8.0, 80, 14),
        ):
            feuille(x, y, a, l, 2.7, "#2E7E4E", "#B2E27E")
        cabosse(93.4, 33.0, 1.0, 10, ("#FFD25E", "#F2A22E", "#C26A1E"))
        cabosse(94.8, 45.6, 0.94, 6, ("#FF9E5E", "#E2562E", "#A22E2E"))
        cabosse(98.6, 25.6, 0.8, -4, ("#C2527E", "#8E2A5E", "#5E1E46"))

    # 1.4 -- Le danseur de zaouli ----------------------------------------------

    def raffia(x, y, l, ouverture, w, n, graine, tons):
        """Jupette de raphia, brins évasés vers le bas."""
        alea = random.Random(graine)
        for k in range(n):
            u = -1 + 2 * (k + 0.5) / n
            plume(
                x + u * 0.42 * ouverture,
                y,
                90 - 62 * u + alea.uniform(-5, 5),
                l * alea.uniform(0.84, 1.1),
                w,
                tons[k % len(tons)],
            )

    def jambe(points, alpha):
        """Jambe rayée orange, blanc et vert ; alpha pour les images fantômes."""
        axe = lisser(points, 12)
        n = len(axe)
        for k in range(6):
            i, j = k * (n - 1) // 6, (k + 1) * (n - 1) // 6 + 1
            w = 2.3 - 0.16 * k
            remplir(
                ruban(axe[i : j + 1], (w, w - 0.16)),
                rgba((ORANGE, "#FFFFFF", VERT)[k % 3], alpha),
            )
        x, y = points[-1]
        for k in range(7):
            u = -1 + k / 3
            plume(
                x + 0.8 * u,
                y - 2.6,
                90 - 56 * u,
                4.2,
                0.8,
                rgba(("#1E8E5E", "#0E6E4A")[k % 2], alpha),
            )
        ovale(x, y + 0.9, 2.2, 1.0, rgba("#FFF6E2", alpha))

    def pieds():
        """Dix jambes pour deux : la vitesse."""
        for points, alpha in (
            ([(53.6, 66.0), (44.0, 70.0), (37.6, 78.0)], 120),
            ([(58.4, 66.0), (68.0, 70.0), (74.4, 78.0)], 120),
            ([(54.0, 66.0), (47.6, 73.0), (44.0, 82.4)], 170),
            ([(58.0, 66.0), (64.4, 73.0), (68.0, 82.4)], 170),
            ([(55.0, 66.0), (54.4, 74.0), (59.4, 83.6)], 150),
            ([(57.0, 66.0), (57.6, 74.0), (52.6, 83.6)], 150),
            ([(54.0, 66.0), (50.4, 74.0), (50.0, 83.4)], 255),
            ([(58.0, 66.0), (62.6, 72.0), (61.0, 79.6)], 255),
        ):
            jambe(points, alpha)
        for rx, ry, y in ((23.0, 6.0, 79.6), (18.0, 4.4, 76.0), (12.0, 3.0, 82.0)):
            for a1, a2 in ((12, 74), (106, 168), (196, 236), (300, 340)):
                trait(
                    trace(
                        *[
                            (
                                56 + rx * math.cos(math.radians(a)),
                                y + ry * math.sin(math.radians(a)),
                            )
                            for a in range(a1, a2, 6)
                        ],
                        ferme=False
                    ),
                    rgba("#FFFFFF", 200),
                    0.5,
                )
        alea = random.Random(6)
        for k in range(18):  # poussière
            a = math.radians(180 + 10 * k)
            ovale(
                56 + 25 * math.cos(a),
                85.6 - alea.uniform(0, 2.6),
                alea.uniform(1.4, 2.8),
                alea.uniform(1.0, 1.9),
                rgba("#FFE2BE", 80),
            )

    def tricot(points, larg, bandes):
        """Manche ou buste en tricot rayé."""
        axe = lisser(points, 12)
        n = len(axe)
        for k in range(bandes):
            i, j = k * (n - 1) // bandes, (k + 1) * (n - 1) // bandes + 1
            remplir(
                ruban(axe[i : j + 1], (larg, larg)),
                (ORANGE, "#FFFFFF", VERT, "#FFFFFF")[k % 4],
            )

    def danseur():
        pieds()
        # Buste droit, imperturbable
        buste = trace(
            (47.6, 45.6),
            (56.0, 41.6, 64.4, 45.6),
            (63.6, 54.0, 62.6, 64.0),
            (56.0, 66.4, 49.4, 64.0),
            (48.4, 54.0, 47.6, 45.6),
        )
        with decoupe(buste):
            for k in range(9):
                y = 42.0 + 2.8 * k
                remplir(
                    trace(
                        (44, y),
                        (56, y + 1.6, 68, y),
                        (68, y + 2.9),
                        (56, y + 4.5, 44, y + 2.9),
                    ),
                    (ORANGE, "#FFFFFF", VERT, "#FFFFFF")[k % 4],
                )
            painter.fillRect(
                QRectF(44, 40, 24, 28),
                degrade(
                    47,
                    0,
                    65,
                    0,
                    rgba("#FFFFFF", 40),
                    rgba("#FFFFFF", 0),
                    rgba("#5E2A4E", 90),
                ),
            )
        raffia(
            56,
            61.0,
            9.6,
            17.0,
            1.4,
            34,
            3,
            ("#1E9E66", "#0E7E52", "#5EC27E", "#0A5E42"),
        )
        raffia(56, 60.4, 6.4, 15.0, 1.1, 26, 5, ("#FFE2A2", "#F2C26E", "#2EAE72"))
        remplir(
            trace(
                (48.6, 60.4),
                (56, 62.6, 63.4, 60.4),
                (63.2, 62.6),
                (56, 64.8, 48.8, 62.6),
            ),
            "#C2283E",
        )
        for k in range(8):
            ovale(
                49.8 + 1.77 * k,
                61.7 + 0.9 * math.sin(math.pi * k / 7),
                0.5,
                0.62,
                "#FFF6E2",
            )
        # Bras, manchettes et chasse-mouches
        for s in (-1, 1):
            points = [
                (56 + 7.4 * s, 47.0),
                (56 + 13.6 * s, 53.4),
                (56 + 19.0 * s, 47.6),
            ]
            ovale(56 + 7.4 * s, 47.0, 2.5, 2.5, ORANGE)
            tricot(points, 2.3, 7)
            x, y = points[-1]
            with repere(x, y, 1.0, 0, s):
                for k in range(9):  # crins blonds
                    courbe(
                        1.0,
                        -3.4,
                        4.0 + 0.5 * k,
                        -9.4 + 0.9 * k,
                        7.0 + 0.44 * k,
                        -3.0 + 0.7 * k,
                        ("#FFF2CE", "#F2D29A")[k % 2],
                        0.8,
                    )
                ligne(-0.8, 0.2, 1.4, -4.0, "#7E3E2E", 1.0)
                for k in range(8):
                    plume(
                        -0.6,
                        0.4,
                        -160 + 45 * k,
                        3.4,
                        0.8,
                        ("#1E9E66", "#0E7E52")[k % 2],
                    )
                ovale(0, -0.8, 1.4, 1.4, "#5E3630")
        # Colliers
        for k in range(3):
            courbe(
                50.4 + 0.8 * k,
                44.6 + 0.4 * k,
                56,
                51.6 - 1.4 * k,
                61.6 - 0.8 * k,
                44.6 + 0.4 * k,
                ("#FFD23E", "#C2283E", "#FFD23E")[k],
                0.8,
            )

    def masque():
        """Masque zaouli : visage fin, cornes et calaos sculptés."""
        voile = trace(
            (48.6, 45.0),
            (47.4, 34.0, 50.6, 29.0),
            (56.0, 26.0, 61.4, 29.0),
            (64.6, 34.0, 63.4, 45.0),
            (56, 48.6, 48.6, 45.0),
        )
        remplir(voile, degrade(48, 0, 64, 0, "#2EAE72", "#0E6E4A"))
        for s in (-1, 1):  # cornes
            p = trace(
                (56 + 3.2 * s, 27.0),
                (56 + 9.6 * s, 25.4, 56 + 9.0 * s, 16.4),
                (56 + 13.6 * s, 26.0, 56 + 5.0 * s, 31.0),
            )
            remplir(p, degrade(0, 16, 0, 30, "#2A1A2A", "#A26E3E"))
            for k in range(3):
                courbe(
                    56 + (5.0 + 1.5 * k) * s,
                    26.4 - 1.0 * k,
                    56 + (6.4 + 1.5 * k) * s,
                    27.2 - 1.4 * k,
                    56 + (6.6 + 1.4 * k) * s,
                    29.4 - 2.0 * k,
                    "#FFD23E",
                    0.4,
                )
        visage = trace(
            (50.8, 34.0),
            (50.8, 27.0, 56.0, 26.6),
            (61.2, 27.0, 61.2, 34.0),
            (60.8, 41.0, 56.0, 45.6),
            (51.2, 41.0, 50.8, 34.0),
        )
        remplir(visage, degrade(50, 0, 62, 0, "#FFE27E", "#FFC62E", "#D28A1E"))
        with decoupe(visage):  # coiffure noire et joues rouges
            remplir(
                trace(
                    (50, 26),
                    (62, 26),
                    (62, 33.0),
                    (60.4, 30.6),
                    (58.6, 31.8),
                    (56, 29.8),
                    (53.4, 31.8),
                    (51.6, 30.6),
                    (50, 33.0),
                ),
                "#1E1622",
            )
            for s in (-1, 1):
                remplir(
                    trace(
                        (56 + 5.4 * s, 36.6), (56 + 2.6 * s, 38.4), (56 + 5.4 * s, 41.0)
                    ),
                    "#E2303E",
                )
                for k in range(3):
                    ovale(
                        56 + (2.0 + 0.9 * k) * s, 40.4 - 0.2 * k, 0.28, 0.28, "#FFFFFF"
                    )
        trait(visage, "#7E3A1E", 0.4)
        for s in (-1, 1):
            remplir(
                trace(
                    (56 + 1.2 * s, 35.4),
                    (56 + 2.6 * s, 33.8, 56 + 4.4 * s, 34.8),
                    (56 + 2.8 * s, 36.2, 56 + 1.2 * s, 35.4),
                ),
                "#FFFFFF",
            )
            remplir(
                trace(
                    (56 + 1.6 * s, 35.4),
                    (56 + 2.7 * s, 34.6, 56 + 4.0 * s, 35.0),
                    (56 + 2.7 * s, 35.8, 56 + 1.6 * s, 35.4),
                ),
                "#1E1622",
            )
            courbe(
                56 + 0.8 * s,
                33.6,
                56 + 2.6 * s,
                31.8,
                56 + 4.8 * s,
                33.4,
                "#1E1622",
                0.5,
            )
        remplir(
            trace((55.6, 34.0), (56.4, 34.0), (57.1, 38.6), (54.9, 38.6)), "#E2A22E"
        )
        remplir(
            trace((54.4, 41.2), (56, 40.0, 57.6, 41.2), (56, 43.2, 54.4, 41.2)),
            "#C2283E",
        )
        ligne(54.6, 41.3, 57.4, 41.3, "#FFFFFF", 0.3)
        # Deux calaos au sommet
        for s in (-1, 1):
            with repere(56 + 2.4 * s, 26.0, 1.0, 0, s):
                remplir(
                    trace((-2.0, 0.4), (-2.0, -5.0, 0.6, -7.4), (2.4, -5.6, 1.6, 0.4)),
                    degrade(-2, 0, 2, 0, "#2E5EC2", "#1E2E6E"),
                )
                remplir(
                    trace((0.0, -7.0), (3.4, -8.6, 5.6, -5.0), (3.4, -6.2, 1.0, -5.4)),
                    "#FF8E2E",
                )
                ovale(0.7, -6.6, 0.42, 0.46, "#FFFFFF")
                ligne(-1.4, -2.0, 1.4, -2.0, "#FFD23E", 0.5)

    # 1.5 -- L'orchestre -------------------------------------------------------

    GRIS = ("#D2BEC2", "#A28E9E", "#7E6A82", "#5A4664")

    def elephant():
        """Tambourinaire, pagne kita sur l'épaule."""
        with repere(12.0, 89.6, 1.26):
            halo(1, 0.2, 11, 1.3, "#5E2236", 170)
            for u in (-3.2, 5.6):
                remplir(
                    trace((u - 1.8, -9), (u + 1.8, -9), (u + 1.7, 0), (u - 1.7, 0)),
                    GRIS[3],
                )
            courbe(-7.2, -13.0, -10.4, -10.4, -9.0, -5.6, GRIS[2], 0.7)
            for u in (-5.6, 3.2):
                remplir(
                    trace(
                        (u - 2.0, -9.6), (u + 2.0, -9.6), (u + 2.0, 0.4), (u - 2.0, 0.4)
                    ),
                    degrade(u - 2, 0, u + 2, 0, GRIS[1], GRIS[2]),
                )
                for k in (-1, 0, 1):
                    ovale(u + 1.1 * k, 0.1, 0.5, 0.38, "#F2E2DA")
            corps = trace(
                (-7.8, -8.0),
                (-9.4, -17.6, -1.0, -18.6),
                (5.4, -19.0, 9.0, -14.6),
                (9.4, -8.4, 6.6, -5.6),
                (0, -3.8, -7.8, -8.0),
            )
            remplir(corps, radial(-1, -16, 15, GRIS[0], GRIS[1], GRIS[2]))
            with decoupe(corps):  # pagne kita
                bande = trace(
                    (-5.6, -20),
                    (0.6, -20),
                    (2.0, -12.0, -0.6, -3.0),
                    (-7.6, -3.0),
                    (-4.4, -12.0, -5.6, -20),
                )
                with decoupe(bande):
                    for j in range(9):
                        for k in range(6):
                            painter.fillRect(
                                QRectF(-8 + 2.0 * k, -20.5 + 2.0 * j, 2.02, 2.02),
                                QColor(
                                    (ORANGE, "#FFD23E", "#1E7E52", "#8E1E3E")[
                                        (j + 2 * k) % 4
                                    ]
                                ),
                            )
                            painter.fillRect(
                                QRectF(-7.5 + 2.0 * k, -20.0 + 2.0 * j, 1.0, 1.0),
                                QColor(("#1E2E5E", "#FFF6E2")[(j + k) % 2]),
                            )
            # Trompe tendue, baguette
            axe = lisser(
                [(10.4, -16.6), (15.4, -15.4), (18.0, -19.6), (17.0, -23.4)], 10
            )
            ligne(17.0, -23.0, 22.0, -13.6, "#FFE2AE", 0.7)
            ovale(22.2, -13.2, 1.1, 1.0, "#C2283E")
            trompe = ruban(axe, (3.1, 2.4, 1.8, 1.3))
            remplir(trompe, degrade(10, 0, 19, 0, GRIS[1], GRIS[0]))
            with decoupe(trompe):
                for i in range(6, len(axe), 3):
                    x, y = axe[i]
                    ligne(x - 2, y + 0.6, x + 2, y - 0.6, rgba(GRIS[3], 150), 0.26)
            ovale(8.6, -18.6, 5.6, 5.6, radial(7, -21, 8.4, GRIS[0], GRIS[1], GRIS[2]))
            remplir(
                trace(
                    (8.4, -14.6), (10.8, -11.6, 13.2, -14.2), (11.4, -14.2, 10.8, -15.4)
                ),
                "#C24E66",
            )
            oreille = trace(
                (5.6, -22.6),
                (-1.0, -25.4, -3.0, -19.0),
                (-3.6, -13.0, 1.6, -11.4),
                (5.0, -12.4, 6.0, -16.0),
            )
            remplir(oreille, GRIS[2])
            remplir(
                trace(
                    (4.4, -21.0),
                    (-0.4, -23.0, -1.8, -18.4),
                    (-2.0, -13.8, 1.8, -12.8),
                    (4.0, -13.8, 4.8, -16.4),
                ),
                "#D29EA6",
            )
            ovale(10.6, -20.0, 1.4, 1.55, "#FFFFFF")
            ovale(11.1, -19.9, 0.78, 1.0, "#2E1A2E")
            ovale(11.4, -20.4, 0.26, 0.28, "#FFFFFF")
            courbe(9.0, -22.0, 10.4, -23.0, 12.0, -21.8, GRIS[3], 0.4)

    def tambour(x, y, e, tons):
        """Tambour à pied, peau tendue et laçage."""
        with repere(x, y, e):
            halo(0, 0.2, 5.6, 0.9, "#5E2236", 170)
            remplir(
                trace(
                    (-4.4, -13.0),
                    (-3.6, -6.0, -1.8, -4.4),
                    (-3.0, 0.0),
                    (3.0, 0.0),
                    (1.8, -4.4),
                    (3.6, -6.0, 4.4, -13.0),
                ),
                degrade(-4, 0, 4, 0, *tons),
            )
            for k in range(6):
                ligne(-4.0 + 1.6 * k, -12.6, -3.0 + 1.3 * k, -6.8, "#FFF2CE", 0.3)
                ligne(-3.2 + 1.6 * k, -12.6, -4.0 + 1.5 * k, -8.6, "#FFF2CE", 0.3)
            ovale(0, -13.0, 4.6, 1.5, "#5E2E2A")
            ovale(0, -13.3, 4.4, 1.3, "#FFF2D6")

    def rythme():
        """Ondes sonores au-dessus du tambour et de la noix."""
        for x, y in ((37.4, 68.6), (80.0, 80.0)):
            for a in (-140, -90, -40):
                u, v = math.cos(math.radians(a)), math.sin(math.radians(a))
                ligne(
                    x + 2.0 * u, y + 2.0 * v, x + 4.4 * u, y + 4.4 * v, "#FFFFFF", 0.6
                )

    def chimpanze():
        """Casseur de noix de Taï : enclume, marteau de pierre."""
        noir, moyen, peau = "#2E2430", "#4E3E4A", "#EABE9A"
        with repere(88.6, 90.4):
            halo(-1, 0.0, 10, 1.3, "#5E2236", 170)
            remplir(
                trace(
                    (-6.0, -1.0),
                    (-6.6, -14.0, 0, -17.6),
                    (7.0, -15.0, 7.4, -4.0),
                    (7.0, 0.6, 0, 0.6),
                    (-5.4, 0.6, -6.0, -1.0),
                ),
                degrade(-6, 0, 8, 0, moyen, noir),
            )
            for x in (-4.6, 0.4):  # jambes repliées
                membre(
                    [(x + 5.0, -3.6), (x - 0.4, -7.4), (x - 2.4, -1.0)],
                    (2.7, 2.0, 1.5),
                    noir,
                )
                ovale(x - 3.6, -0.3, 2.1, 0.9, peau)
            membre([(-2.8, -13.0), (-8.0, -10.4), (-8.4, -5.6)], (1.9, 1.5, 1.1), moyen)
            ovale(-8.4, -4.8, 1.2, 1.0, peau)
            # Bras levé, marteau
            membre([(3.0, -14.0), (8.0, -20.0), (3.4, -29.0)], (2.2, 1.7, 1.3), noir)
            with repere(1.4, -31.0, 1.0, -20):
                remplir(
                    trace(
                        (-3.6, -1.2),
                        (-2.6, -3.4, 0.6, -3.0),
                        (4.0, -2.8, 3.8, 0.2),
                        (3.0, 2.4, 0, 2.0),
                        (-3.4, 2.2, -3.6, -1.2),
                    ),
                    degrade(0, -3, 0, 2, "#D2CED6", "#8E8696"),
                )
            ovale(3.2, -29.4, 1.5, 1.3, peau)
            # Tête
            ovale(1.9, -20.6, 1.9, 2.2, peau)
            ovale(2.0, -20.5, 1.1, 1.4, "#C2866E")
            ovale(-3.0, -21.0, 5.2, 5.4, radial(-4, -23, 8, moyen, noir))
            remplir(
                trace(
                    (-8.0, -21.6),
                    (-7.4, -25.2, -4.6, -23.6),
                    (-1.6, -25.2, -0.8, -21.4),
                    (-0.6, -19.4, -1.6, -18.6),
                    (-1.6, -14.6, -5.2, -14.6),
                    (-9.0, -14.8, -8.4, -18.6),
                    (-9.0, -19.6, -8.0, -21.6),
                ),
                radial(-5, -20, 7, "#FFDCBA", peau, "#C2927A"),
            )
            for x in (-6.4, -2.8):
                ovale(x, -21.6, 1.05, 1.15, "#FFFFFF")
                ovale(x - 0.3, -21.2, 0.58, 0.74, "#2A161E")
                ovale(x - 0.14, -21.6, 0.2, 0.22, "#FFFFFF")
                courbe(x - 1.2, -23.2, x, -24.0, x + 1.2, -23.2, noir, 0.4)
            for x in (-5.5, -4.5):
                ovale(x, -19.0, 0.28, 0.22, "#7E4A3E")
            remplir(
                trace(
                    (-7.2, -17.4),
                    (-5.0, -16.6, -2.8, -17.4),
                    (-3.4, -15.4, -5.0, -15.4),
                    (-6.6, -15.4, -7.2, -17.4),
                ),
                "#8E2A3A",
            )
            ligne(-6.6, -17.0, -3.4, -17.0, "#FFFFFF", 0.4)
            # Enclume et noix
            remplir(
                trace(
                    (-13.0, 0.4),
                    (-13.0, -3.0, -10.0, -3.6),
                    (-7.0, -3.8, -5.6, -2.0),
                    (-5.0, 0.6),
                ),
                degrade(0, -4, 0, 1, "#C2BAC6", "#7E7486"),
            )
            ovale(-8.8, -4.6, 1.5, 1.2, "#8E5636")
            ovale(-9.2, -4.9, 0.6, 0.4, "#D29A66")
            for x, y in ((-13.6, -6.0), (-14.4, 0.0), (-4.2, 0.6), (-11.6, -8.2)):
                remplir(
                    trace((x - 0.8, y), (x, y - 0.9), (x + 0.8, y + 0.2)), "#A2683E"
                )

    # 1.6 -- Frise et drapeau --------------------------------------------------

    def frise():
        """Toile de Korhogo : pintades, étoiles et poissons à la boue brune."""
        painter.fillRect(QRectF(-1, 92.9, 102, 8), QColor("#F6E6C6"))
        brun = "#3E2420"
        for k in range(9):
            with repere(12.6 * k, 97.0, 0.86, 0, 1 if k % 2 else -1):
                corps = trace(
                    (-3.6, -1.0),
                    (-1.6, -3.4, 1.4, -1.6),
                    (2.0, -3.4, 2.8, -3.8),
                    (3.6, -3.8, 3.8, -3.2),
                    (4.8, -2.9),
                    (3.6, -2.6),
                    (3.0, 0.6, 0.4, 1.4),
                    (-2.6, 1.4, -5.0, 0.2),
                )
                remplir(corps, brun)
                with decoupe(corps):
                    for j in range(5):
                        ligne(
                            -3.4 + 1.1 * j, 1.8, -2.4 + 1.1 * j, -1.4, "#F6E6C6", 0.24
                        )
                ovale(3.0, -3.2, 0.24, 0.24, "#F6E6C6")
                for u in (-0.4, 0.8):
                    ligne(u, 1.2, u + 0.2, 2.8, brun, 0.34)
            remplir(etoile(12.6 * k + 6.3, 96.7, 2.1, 0.46, 6), brun)
            ovale(12.6 * k + 6.3, 96.7, 0.56, 0.56, "#F6E6C6")
        for y in (92.9, 99.9):
            ligne(-1, y, 101, y, brun, 0.6)

    def drapeau():
        h = 12.4
        l = 1.5 * h
        with cadre_drapeau(l, h):
            for k, c in enumerate((ORANGE, "#FFFFFF", VERT)):
                remplir(rect(k * l / 3, 0, l / 3 + 0.02, h), c)

    # 1.7 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        basilique()
        foret()
        place()
        cacaoyer()
        with repere(4.4, 0.0):
            natte()
            danseur()
            masque()
            feves_volantes()
        elephant()
        tambour(37.4, 91.0, 1.24, ("#E2704E", "#A23A3E", "#6E2436"))
        chimpanze()
        rythme()
        assombrir_bords("#3E1238", 60)
        frise()
        drapeau()
    finally:
        painter.restore()
