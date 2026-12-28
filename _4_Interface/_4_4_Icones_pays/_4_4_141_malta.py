################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.141 – Malte                                                              #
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


def draw_malta_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    Soir de « festa » dans le Grand Port de La Valette : les feux d'artifice, passion
    nationale entretenue par les fabriques de village, éclatent au-dessus du dôme du
    Carmel et de la flèche Saint-Paul. Au premier plan, un « luzzu » de pêcheur veille de
    ses deux yeux peints, censés le protéger en mer. Sur son étrave, un faucon pèlerin :
    en 1530, Charles Quint céda l'archipel aux Hospitaliers contre un faucon par an. La
    frise aligne les croix à huit pointes de l'Ordre.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))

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

    def passant(x, y, e, haut, bas, peau="#8A5A3E", coiffe=None, robe=False):
        """Petit personnage debout, vu de loin."""
        ovale(x + 0.5 * e, y, 1.0 * e, 0.22 * e, rgba("#1A1230", 90))
        if robe:
            remplir(
                trace(
                    (x - 0.5 * e, y - 2.3 * e),
                    (x + 0.5 * e, y - 2.3 * e),
                    (x + 0.85 * e, y),
                    (x - 0.85 * e, y),
                ),
                bas,
            )
        else:
            for s in (-1, 1):
                ligne(
                    x + s * 0.2 * e,
                    y - 1.6 * e,
                    x + s * 0.34 * e,
                    y - 0.15 * e,
                    bas,
                    0.42 * e,
                )
        remplir(
            trace(
                (x - 0.62 * e, y - 3.0 * e),
                (x, y - 3.5 * e, x + 0.62 * e, y - 3.0 * e),
                (x + 0.5 * e, y - 1.5 * e),
                (x - 0.5 * e, y - 1.5 * e),
            ),
            haut,
        )
        for s in (-1, 1):
            courbe(
                x + s * 0.55 * e,
                y - 2.95 * e,
                x + s * 0.95 * e,
                y - 2.3 * e,
                x + s * 0.62 * e,
                y - 1.7 * e,
                haut,
                0.28 * e,
            )
        ovale(x, y - 3.75 * e, 0.42 * e, 0.48 * e, peau)
        if coiffe:
            remplir(
                trace(
                    (x - 0.48 * e, y - 3.75 * e),
                    (
                        x - 0.5 * e,
                        y - 4.45 * e,
                        x + 0.5 * e,
                        y - 4.45 * e,
                        x + 0.48 * e,
                        y - 3.75 * e,
                    ),
                    (x, y - 4.0 * e, x - 0.48 * e, y - 3.75 * e),
                ),
                coiffe,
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

    # 1.2 -- Crépuscule et feux d'artifice -------------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 52),
            degrade(0, 0, 0, 50, "#120E46", "#34206E", "#7E3286", "#E25E7E", "#FFAE6E"),
        )
        etoiles(100, 30, random.Random(1530))
        halo(66, 50, 60, 20, "#FFC27E", 170)

    def gerbe(x, y, r, c1, c2, sorte, graine):
        """Bouquet d'artifice : pivoine, saule ou couronne."""
        alea = random.Random(graine)
        halo(x, y, 1.5 * r, 1.5 * r, c1, 120)
        halo(x, y, 0.5 * r, 0.5 * r, "#FFFFFF", 200)
        n = 30 if detail else 16
        if sorte == "couronne":
            for rr, c in ((1.0, c1), (0.66, c2)):
                for k in range(n):
                    a = math.tau * k / n
                    px, py = x + rr * r * math.cos(a), y + rr * r * math.sin(a)
                    ligne(
                        x + 0.8 * rr * r * math.cos(a),
                        y + 0.8 * rr * r * math.sin(a),
                        px,
                        py,
                        rgba(c, 150),
                        0.26,
                    )
                    ovale(px, py, 0.4, 0.4, c)
                    ovale(px, py, 0.18, 0.18, "#FFFFFF")
            return
        for k in range(n):
            a = math.tau * (k + alea.random() * 0.5) / n
            q = r * alea.uniform(0.72, 1.0)
            chute = (0.55 if sorte == "saule" else 0.12) * r
            px, py = x + q * math.cos(a), y + 0.86 * q * math.sin(a) + chute
            c = c1 if k % 3 else c2
            courbe(
                x + 0.16 * q * math.cos(a),
                y + 0.16 * q * math.sin(a),
                x + 0.72 * q * math.cos(a),
                y + 0.7 * q * math.sin(a),
                px,
                py,
                rgba(c, 200),
                0.3,
            )
            for t in (0.55, 0.78, 1.0):
                sx = x + q * math.cos(a) * (0.2 + 0.8 * t)
                sy = y + 0.86 * q * math.sin(a) * (0.2 + 0.8 * t) + chute * t * t
                ovale(sx, sy, 0.16 + 0.2 * t, 0.16 + 0.2 * t, c if t < 1 else "#FFFFFF")

    # 1.3 -- La Valette --------------------------------------------------------

    def la_valette():
        clair, miel, ombre, nuit = "#FFF2C2", "#FFCE86", "#D88A5E", "#7E4668"
        alea = random.Random(1566)
        base = 50.4

        def immeuble(x, l, h, y=43.0):
            c = alea.uniform(0, 0.24)
            remplir(
                rect(x, y - h, l, h + 1),
                degrade(
                    x,
                    0,
                    x + l,
                    0,
                    mix(clair, miel, c),
                    mix(miel, ombre, c),
                    mix(ombre, nuit, 0.2),
                ),
            )
            ligne(x - 0.1, y - h, x + l + 0.1, y - h, clair, 0.3)
            n = max(1, int(l / 1.5))
            for j in range(int(h / 2.1)):
                for i in range(n):
                    px, py = x + (i + 0.5) * l / n - 0.32, y - h + 0.7 + 2.1 * j
                    if (
                        alea.random() < 0.28
                    ):  # « gallarija », balcon fermé en bois peint
                        c2 = alea.choice(("#C22E3E", "#2E6EA8", "#2E8E62", "#8E3E6E"))
                        remplir(rect(px - 0.24, py - 0.1, 1.12, 1.4), c2)
                        remplir(rect(px - 0.06, py + 0.1, 0.74, 0.5), "#FFF2B2")
                    else:
                        remplir(
                            rect(px, py, 0.6, 0.98),
                            "#FFE27E" if alea.random() < 0.55 else "#8E4E6A",
                        )

        x = 0.0
        while x < 100:  # rang du fond
            l = alea.uniform(3.0, 5.4)
            immeuble(x, l - 0.1, alea.uniform(7.4, 11.4) - 0.05 * abs(x - 62))
            x += l
        # Dôme du Carmel
        dx = 61.0
        remplir(
            rect(dx - 5.2, 27.4, 10.4, 9),
            degrade(dx - 5, 0, dx + 5, 0, clair, miel, ombre, nuit),
        )
        for k in range(6):
            px = dx - 4.3 + 1.72 * k
            remplir(rect(px - 0.34, 28.6, 0.7, 3.4), "#8E4E6A")
            ligne(px + 0.86, 27.8, px + 0.86, 33, clair, 0.3)
        dome = trace(
            (dx - 5.0, 27.4),
            (dx - 5.2, 17.0, dx, 16.4),
            (dx + 5.2, 17.0, dx + 5.0, 27.4),
        )
        remplir(
            dome,
            degrade(dx - 5, 0, dx + 5, 0, "#FFE2B2", "#E2A47E", "#A8627A", "#5E3A6E"),
        )
        with decoupe(dome):
            for k in range(-3, 4):
                courbe(
                    dx,
                    16,
                    dx + 1.7 * k,
                    18.6,
                    dx + 1.6 * k,
                    27.4,
                    rgba(clair if k < 1 else nuit, 170),
                    0.3,
                )
        remplir(rect(dx - 5.7, 26.8, 11.4, 1.0), clair)
        remplir(
            rect(dx - 0.9, 12.8, 1.8, 3.9),
            degrade(dx - 0.9, 0, dx + 0.9, 0, clair, ombre),
        )
        remplir(trace((dx - 1.1, 12.9), (dx, 10.4), (dx + 1.1, 12.9)), "#E2A47E")
        ligne(dx, 10.6, dx, 8.6, clair, 0.26)
        ligne(dx - 0.6, 9.4, dx + 0.6, 9.4, clair, 0.26)
        # Flèche anglicane Saint-Paul
        fx = 72.6
        remplir(
            rect(fx - 1.9, 25.4, 3.8, 11),
            degrade(fx - 2, 0, fx + 2, 0, clair, miel, nuit),
        )
        remplir(rect(fx - 0.6, 27.4, 1.2, 2.6), "#8E4E6A")
        remplir(
            rect(fx - 1.4, 22.4, 2.8, 3.2),
            degrade(fx - 1.4, 0, fx + 1.4, 0, clair, miel, nuit),
        )
        remplir(
            trace((fx - 1.5, 22.6), (fx, 9.6), (fx + 1.5, 22.6)),
            degrade(fx - 1.4, 0, fx + 1.4, 0, "#FFE2B2", "#D88E72", nuit),
        )
        x = -1.0
        while x < 101:  # rang de devant
            l = alea.uniform(3.4, 6.0)
            immeuble(x, l - 0.14, alea.uniform(3.4, 6.4), 44.6)
            x += l
        # Bastions des Chevaliers
        mur = trace(
            (-2, base + 1),
            (-2, 43.6),
            (22, 43.0),
            (24.4, 41.8),
            (34, 42.0),
            (36, 43.4),
            (57, 43.8),
            (59, 42.2),
            (70, 42.2),
            (72, 43.8),
            (86, 43.6),
            (88, 41.6),
            (102, 41.6),
            (102, base + 1),
        )
        remplir(mur, degrade(0, 42, 0, base, clair, "#FFC27E", "#D8845E", "#8E4A66"))
        with decoupe(mur):
            for j in range(5):
                ligne(
                    -2, 43.8 + 1.5 * j, 102, 43.8 + 1.5 * j, rgba("#8E4A5E", 100), 0.16
                )
            for k in range(26):
                px = 4 * k + (2 if k % 2 else 0)
                ligne(
                    px,
                    43.8 + 1.5 * (k % 4),
                    px,
                    45.3 + 1.5 * (k % 4),
                    rgba("#8E4A5E", 110),
                    0.16,
                )
            for px in (24.4, 36, 59, 72, 88):
                remplir(rect(px, 41, 1.6, 11), rgba("#8E4A66", 90))
        for px in (3, 10, 28, 45, 52, 64, 80, 94):  # arcades du quai
            remplir(
                trace(
                    (px - 1.0, base + 0.6),
                    (px - 1.0, 48.4),
                    (px, 46.8, px + 1.0, 48.4),
                    (px + 1.0, base + 0.6),
                ),
                "#7E3A5E",
            )
            halo(px, 49.6, 1.4, 1.2, "#FFE28E", 200)

    # 1.4 -- Port et luzzu -----------------------------------------------------

    def port():
        painter.fillRect(
            QRectF(0, 50, 100, 51),
            degrade(
                0, 50, 0, 94, "#F28E7E", "#8E4A92", "#3E3288", "#1A1E5E", "#0E123E"
            ),
        )
        alea = random.Random(5)
        for x, c, l in (
            (61, "#FFE2A2", 5),
            (72.6, "#FFD28E", 3),
            (12, "#FF8EB2", 5),
            (47, "#8EE2FF", 5),
            (90, "#B2FFB2", 4),
            (80, "#FFD25E", 5),
            (30, "#FFC27E", 4),
        ):
            reflets(x, 52, 90, (c, "#FFFFFF"), alea, 22, l)
        vagues(52, 92, ("#FFB28E", "#2A2468", "#8E6EC2", "#12164A"), alea, 100, -2, 102)

    def dghajsa(x, y, e):
        """Barque-taxi du port, à hautes étraves."""
        with repere(x, y, e):
            remplir(
                trace(
                    (-9, -6.0),
                    (-7.4, -1.6, -4, -1.2),
                    (0, -0.8, 4, -1.2),
                    (7.4, -1.6, 9, -6.0),
                    (8.4, 0.6, 4.6, 1.2),
                    (-4.6, 1.2),
                    (-8.4, 0.6, -9, -6.0),
                ),
                degrade(-9, 0, 9, 0, "#2E9E6E", "#FFD23E", "#E2283E"),
            )
            courbe(-8, -2.6, 0, 0.6, 8, -2.6, "#FFFFFF", 0.4)
            passant(1.4, -1.0, 1.5, "#FFFFFF", "#2E3E7E", "#C28A62", "#2E1E2E", False)
            ligne(2.4, -5.0, 6.4, 1.6, "#FFE2B2", 0.3)

    def bord(u, v, cote):
        """Point de la coque : u de l'étrave vers l'arrière, v du plat-bord à la flottaison."""
        s = (38 + 3.4 * v + 1.6 * math.sin(math.pi * v), 48.6 + 40.4 * v)
        if cote > 0:
            c, a = (54 - 3 * v, 61.6 + 29 * v), (101 - 9 * v, 59.6 + 31 * v)
        else:
            c, a = (31 + 6 * v, 60.6 + 30 * v), (12.6 + 13 * v, 59.0 + 30.4 * v)
        i, j, k = (1 - u) ** 2, 2 * u * (1 - u), u * u
        return i * s[0] + j * c[0] + k * a[0], i * s[1] + j * c[1] + k * a[1]

    def bande(v1, v2, cote, couleurs):
        n = 12
        haut = [bord(k / n, v1, cote) for k in range(n + 1)]
        bas = [bord(k / n, v2, cote) for k in range(n, -1, -1)]
        x1, x2 = haut[0][0], haut[-1][0]
        remplir(trace(*haut, *bas), degrade(x1, 0, x2, 0, *couleurs))

    def oeil_du_luzzu(u, v, cote, e):
        x, y = bord(u, v, cote)
        with repere(x, y, e, 13 * cote, cote):
            courbe(-4.0, -2.6, 0.4, -5.0, 4.6, -1.8, "#C2203A", 1.1)
            courbe(-4.0, -3.5, 0.4, -5.9, 4.6, -2.7, "#2E8E5E", 0.44)
            forme = trace(
                (-4.2, 0.6),
                (-1.6, -3.0, 1.4, -2.5),
                (3.6, -1.8, 5.0, 0.4),
                (2.4, 2.4, 0, 2.3),
                (-2.4, 2.2, -4.2, 0.6),
            )
            remplir(forme, "#FFFFFF")
            with decoupe(forme):
                ovale(0.4, -0.1, 2.0, 2.2, "#2E6EC2")
                ovale(0.4, -0.1, 1.1, 1.25, "#0E1236")
                ovale(-0.2, -0.8, 0.5, 0.5, "#FFFFFF")
            trait(forme, "#1E1230", 0.5)
            trait(
                trace(
                    (4.6, 0.8),
                    (6.6, 1.6, 7.0, 0.0),
                    (6.6, -1.0, 5.8, -0.2),
                    ferme=False,
                ),
                "#1E1230",
                0.44,
            )

    def luzzu():
        halo(54, 90.6, 48, 2.6, "#080A2E", 220)
        # Intérieur, cabine, filets
        pont = [bord(k / 12, 0, -1) for k in range(12, -1, -1)] + [
            bord(k / 12, 0, 1) for k in range(13)
        ]
        remplir(
            trace(*pont, (99, 54.6), (70, 53.0, 40, 54.6), (22, 55.4)),
            degrade(0, 53, 0, 62, "#8E5A46", "#5E3242"),
        )
        alea = random.Random(4)
        remplir(
            trace((78, 60.4), (78.6, 45.6), (97, 45.6), (97.6, 60.4)),
            degrade(78, 0, 97, 0, "#FFF6E2", "#F2CE9E", "#A86E7E"),
        )
        remplir(
            rect(76.8, 43.8, 22, 2.2),
            degrade(77, 0, 99, 0, "#5EC2E2", "#2E6EB2", "#22387E"),
        )
        for px in (80.6, 86.4, 92.2):
            remplir(
                rect(px, 48.0, 4.0, 4.8), degrade(0, 48, 0, 53, "#FFF6B2", "#FFB85E")
            )
            trait(rect(px, 48.0, 4.0, 4.8), "#C2203A", 0.5)
        for _ in range(nombre(70)):  # filets et flotteurs
            a, r = alea.uniform(math.pi, math.tau), alea.random() ** 0.5
            px, py = 69 + 6.4 * r * math.cos(a), 60.6 + 5.2 * r * math.sin(a)
            trait(
                trace(
                    (px - 1, py), (px, py - 1.2, px + 1, py), (px, py + 1.0, px - 1, py)
                ),
                alea.choice(("#FFC23E", "#E28E2E", "#FFE28E")),
                0.26,
            )
        for px, py in ((65, 59), (70, 56.6), (74, 59.4), (68, 60.0)):
            ovale(px, py, 1.1, 0.8, "#E2583E")
            ovale(px - 0.3, py - 0.24, 0.4, 0.26, "#FFC2A2")
        pecheur(56.4, 63.4, 0.98)
        # Coque
        for cote, f in ((-1, 0.30), (1, 0.0)):

            def tons(*cs):
                return [
                    mix(c, "#120E46", f + 0.10 * i * (1 if cote > 0 else 1.6))
                    for i, c in enumerate(cs)
                ]

            for v1, v2, c in (
                (0.0, 0.075, "#2E9E62"),
                (0.075, 0.10, "#FFFFFF"),
                (0.10, 0.165, "#E2283E"),
                (0.165, 0.19, "#FFFFFF"),
                (0.19, 0.49, "#FFC82E"),
                (0.49, 0.52, "#FFFFFF"),
                (0.52, 0.86, "#2E86DE"),
                (0.86, 1.0, "#A8323E"),
            ):
                bande(v1, v2, cote, tons(mix(c, "#FFFFFF", 0.22), c, c))
            for v in (0.61, 0.70, 0.79):
                trait(
                    trace(*[bord(k / 12, v, cote) for k in range(13)], ferme=False),
                    rgba("#0E1A4E", 110),
                    0.3,
                )
            for k in range(9):  # rinceaux sculptés
                x, y = bord(0.5 + 0.055 * k, 0.33, cote)
                corolle(
                    x,
                    y,
                    1.15,
                    5,
                    14 * k,
                    ("#C2203A", "#2E9E62")[k % 2],
                    "#FFFFFF",
                    0.44,
                )
        oeil_du_luzzu(0.30, 0.335, 1, 1.0)
        oeil_du_luzzu(0.40, 0.335, -1, 0.72)
        # Étrave et son bourrelet de cordage
        etrave = [bord(0, k / 10, 1) for k in range(11)]
        remplir(
            ruban([(36.6, 41.4), (37.2, 45)] + etrave, (1.5, 1.3, 1.1, 0.9)),
            degrade(36, 0, 42, 0, "#FFFFFF", "#F2D2A2", "#8E6A7E"),
        )
        remplir(
            rect(35.4, 41.0, 3.4, 5.4),
            degrade(35.4, 0, 38.8, 0, "#5ED29E", "#2E8E62", "#1E4E5E"),
        )
        for k in range(4):
            trait(
                trace(
                    (34.8, 46.0 + 1.0 * k),
                    (37.4, 47.4 + 1.0 * k, 40.2, 46.0 + 1.0 * k),
                    ferme=False,
                ),
                "#FFE2B2" if k % 2 else "#D8A26E",
                1.0,
            )
        for k in range(5):
            x = 24 + 15 * k
            courbe(x, 90.4, x + 5, 89.0, x + 11, 90.6, rgba("#FFD2C2", 200), 0.6)

    def pecheur(x, y, e):
        peau, peau2 = "#D89A6E", "#8E4E4E"
        with repere(x, y, e):
            remplir(
                trace(
                    (-4.6, 2),
                    (-5.4, -8, -4.4, -14.4),
                    (0, -17.0, 4.4, -14.4),
                    (5.4, -8, 4.6, 2),
                ),
                degrade(-5, 0, 5, 0, "#FFFFFF", "#D8E2F2", "#7E7EA8"),
            )
            for k in range(6):  # marinière
                courbe(
                    -4.8,
                    -12.6 + 2.3 * k,
                    0,
                    -11.4 + 2.3 * k,
                    4.8,
                    -12.6 + 2.3 * k,
                    "#2E4E9E",
                    0.8,
                )
            for s, pts in (
                (-1, [(-4.2, -13.6), (-7.0, -8.4), (-5.6, -3.4), (-1.8, -2.4)]),
                (1, [(4.2, -13.6), (8.0, -10.4), (10.4, -6.0), (11.6, -2.4)]),
            ):
                m = ruban(lisser(pts, 7), (1.8, 1.6, 1.3, 1.0))
                m.addEllipse(QPointF(*pts[0]), 1.8, 1.8)
                m.setFillRule(Qt.FillRule.WindingFill)
                remplir(m, degrade(-7, 0, 11, 0, "#FFFFFF", "#D8E2F2", "#8E8EB2"))
                ovale(*pts[3], 1.1, 1.0, peau)
            remplir(rect(-1.2, -18.0, 2.4, 3.0), peau2)
            ovale(0, -20.6, 3.0, 3.6, degrade(-3, 0, 3, 0, "#FFCE9E", peau, peau2))
            ovale(-0.4, -18.6, 2.3, 1.7, rgba("#8E6E6E", 150))
            for px in (-1.5, 0.8):
                courbe(px - 0.6, -20.8, px, -21.5, px + 0.6, -20.8, "#2A1A2E", 0.34)
            trait(
                trace((-1.6, -18.8), (-0.4, -17.6, 1.2, -18.8), ferme=False),
                "#FFFFFF",
                0.5,
            )
            remplir(trace((-0.6, -20.6), (-1.1, -19.4), (0, -19.4)), peau2)
            remplir(
                trace(
                    (-3.4, -21.8),
                    (-3.4, -25.6, 0.4, -25.4),
                    (3.8, -25.0, 3.4, -21.6),
                    (0, -22.8, -3.4, -21.8),
                ),
                degrade(-3, 0, 3, 0, "#4E5E9E", "#22285E"),
            )
            remplir(
                trace(
                    (-3.4, -22.4), (-6.0, -21.6, -5.6, -21.0), (-2, -21.8, 0.6, -22.4)
                ),
                "#1A1E4A",
            )

    def faucon(x, y, e):
        """Faucon pèlerin, moustache noire et poitrail barré."""
        ardoise, nuit, creme = "#5E6E9E", "#22264E", "#FFF6E2"
        with repere(x, y, e):
            remplir(
                trace((1.0, -3), (5.0, 1.6), (6.2, 7.4), (3.6, 7.8), (-0.6, 1.0)),
                degrade(0, 0, 6, 8, ardoise, nuit),
            )
            corps = trace(
                (-3.0, -16.4),
                (-5.6, -11, -4.2, -5.4),
                (-3.0, -0.8, 0.4, 0.4),
                (3.6, -0.4, 4.6, -5.0),
                (6.2, -11, 3.4, -16.4),
                (0, -19, -3.0, -16.4),
            )
            remplir(corps, degrade(-5, 0, 5, 0, "#FFFFFF", creme, "#D8C2C2"))
            with decoupe(corps):
                for j in range(8):
                    for i in range(5):
                        px, py = -4.2 + 1.7 * i + 0.8 * (j % 2), -12.4 + 1.6 * j
                        courbe(px, py, px + 0.6, py + 0.55, px + 1.2, py, nuit, 0.34)
            aile = trace(
                (1.0, -17.4),
                (6.4, -15.4, 6.8, -9),
                (7.0, -2.0, 5.8, 4.4),
                (3.4, 0, 2.6, -5),
                (1.2, -10.6, 1.0, -17.4),
            )
            remplir(aile, degrade(1, 0, 7, 0, "#8E9EC6", ardoise, nuit))
            with decoupe(aile):
                for k in range(7):
                    courbe(
                        1.4,
                        -14 + 2.6 * k,
                        4.4,
                        -12.4 + 2.6 * k,
                        7.4,
                        -14 + 2.6 * k,
                        rgba(nuit, 170),
                        0.32,
                    )
            tete = trace(
                (-3.2, -16.6),
                (-4.4, -19.4, -3.4, -21.8),
                (-1.6, -24.2, 1.0, -23.6),
                (3.8, -22.6, 3.6, -18.8),
                (3.6, -17.4, 3.2, -16.2),
                (0, -14.8, -3.2, -16.6),
            )
            remplir(tete, degrade(-3.4, 0, 3.6, 0, "#5E6694", nuit))
            remplir(
                trace(
                    (-3.4, -19.0),
                    (-2.2, -18.6, -2.0, -16.6),
                    (-0.6, -15.4, 0.6, -16.2),
                    (1.6, -17.8, 0.4, -19.2),
                    (-0.4, -18.4, -1.2, -19.4),
                    (-2.2, -20.2, -3.4, -19.0),
                ),
                creme,
            )
            remplir(
                trace(
                    (-1.4, -19.8),
                    (-0.2, -18.4, -0.6, -15.9),
                    (-2.0, -16.8, -2.0, -19.4),
                ),
                nuit,
            )
            remplir(
                trace(
                    (-3.2, -20.8),
                    (-5.0, -20.6, -5.4, -18.6),
                    (-5.2, -17.8),
                    (-4.4, -18.8, -3.3, -18.8),
                ),
                degrade(0, -21, 0, -18, "#FFD23E", "#5E6E8E"),
            )
            ovale(-1.7, -20.6, 1.0, 0.98, "#FFD23E")
            ovale(-1.75, -20.6, 0.7, 0.72, "#0E0E22")
            ovale(-2.0, -20.9, 0.24, 0.24, "#FFFFFF")
            for px in (-1.6, 1.2):
                remplir(
                    trace(
                        (px - 1.0, -1.2),
                        (px - 0.7, 1.4),
                        (px + 0.8, 1.4),
                        (px + 1.2, -1.2),
                    ),
                    "#FFFDF2",
                )
                for k in range(3):
                    courbe(
                        px - 0.7 + 0.7 * k,
                        1.2,
                        px - 1.1 + 0.9 * k,
                        1.8,
                        px - 1.1 + 1.0 * k,
                        2.8,
                        "#FFC23E",
                        0.6,
                    )
            ligne(1.2, 2.0, 2.6, 6.4, "#C2703A", 0.4)

    def frise():
        """Croix à huit pointes sur le rouge de l'Ordre."""
        painter.fillRect(
            QRectF(0, 93.2, 100, 6.8), degrade(0, 93, 0, 100, "#C81236", "#8E0A32")
        )
        for y in (93.2, 99.4):
            painter.fillRect(QRectF(0, y, 100, 0.6), QColor("#FFD25E"))
        for k in range(13):
            x = 4.0 + 7.7 * k
            for j in range(4):
                with repere(x, 96.6, 1, 90 * j):
                    remplir(
                        trace((0, 0), (1.15, -2.5), (0, -1.75), (-1.15, -2.5)),
                        "#FFFFFF",
                    )
            xm = x + 3.85
            for r, c in ((1.3, "#FFD25E"), (0.75, "#C81236")):
                remplir(
                    trace(
                        (xm - r, 96.6), (xm, 96.6 - r), (xm + r, 96.6), (xm, 96.6 + r)
                    ),
                    c,
                )
            for s in (-1, 1):
                ovale(xm, 96.6 + 2.0 * s, 0.26, 0.26, "#FFFFFF")

    def drapeau():
        """Blanc et rouge, avec la croix de Georges remise en 1942."""
        l, h = 22.5, 15.0
        with cadre_drapeau(l, h):
            painter.fillRect(QRectF(0, 0, l / 2, h), QColor("#FFFFFF"))
            painter.fillRect(QRectF(l / 2, 0, l / 2 + 0.1, h), QColor("#CF142B"))
            with repere(0.125 * l, 0.188 * h, h):
                for d, c in (
                    (0.012, "#CF142B"),
                    (0.004, "#FFFFFF"),
                    (0.0, "#96969E"),
                    (-0.008, "#F2F2F4"),
                ):
                    a, b = 0.134 + d, 0.042 + d
                    remplir(
                        trace(
                            (-a, -b),
                            (-b, -b),
                            (-b, -a),
                            (b, -a),
                            (b, -b),
                            (a, -b),
                            (a, b),
                            (b, b),
                            (b, a),
                            (-b, a),
                            (-b, b),
                            (-a, b),
                        ),
                        c,
                    )
                for r, c in (
                    (0.062, "#96969E"),
                    (0.054, "#FFFFFF"),
                    (0.04, "#96969E"),
                    (0.034, "#E2E2E8"),
                ):
                    ovale(0, 0, r, r, c)
                ligne(-0.018, 0.012, 0.014, -0.016, "#7E7E8A", 0.012)
                ligne(-0.008, -0.012, 0.016, 0.014, "#7E7E8A", 0.012)

    # 1.5 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        gerbe(47.0, 12.0, 9.0, "#FF5E8E", "#FFD23E", "pivoine", 1)
        gerbe(88.0, 13.0, 11.0, "#FFD25E", "#FFF2B2", "saule", 2)
        gerbe(12.0, 29.0, 7.4, "#5EE2FF", "#FFFFFF", "couronne", 3)
        gerbe(73.0, 5.6, 5.6, "#8EFFB2", "#FFFFFF", "pivoine", 4)
        gerbe(31.0, 24.0, 4.6, "#C28EFF", "#FFFFFF", "pivoine", 5)
        la_valette()
        port()
        dghajsa(9.0, 60.0, 0.62)
        luzzu()
        faucon(37.4, 41.0, 0.86)
        assombrir_bords("#08082E", 110)
        frise()
        drapeau()
    finally:
        painter.restore()
