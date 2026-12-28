################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.136 – Madagascar                                                         #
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


def draw_madagascar_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    Coucher de soleil sur l'Allée des baobabs, près de Morondava : un propithèque de
    Verreaux traverse la piste en dansant, bras levés, par bonds de côté. À droite, le
    sphinx de Darwin déroule sa trompe de près de trente centimètres vers l'orchidée
    étoile de Madagascar ; Darwin avait prédit son existence en 1862, quarante et un ans
    avant sa description. Un caméléon panthère observe, une charrette à zébus rentre, les
    lames calcaires des Tsingy ferment l'horizon. La frise reprend les soieries merina.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (56, 43)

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

    def brume(y, h, couleur, alpha):
        """Voile horizontal, plus dense en bas."""
        painter.fillRect(
            QRectF(-1, y, 102, h),
            degrade(0, y, 0, y + h, rgba(couleur, 0), rgba(couleur, alpha)),
        )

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

    def branche(points, largeurs, sombre, moyen, clair, graine=1):
        """Branche ou tronc, éclairé d'un côté, avec quelques fibres."""
        axe = lisser(points, 9)
        remplir(ruban(axe, largeurs), sombre)
        remplir(ruban(axe, largeurs, 0.0, 1), moyen)
        remplir(ruban(axe, largeurs, 0.5, 0.95), clair)
        if not detail:
            return
        alea = random.Random(graine)
        fibres = QPainterPath()
        for _ in range(nombre(10 + 1.5 * len(axe))):
            i = alea.randint(0, len(axe) - 4)
            x, y = axe[i]
            xb, yb = axe[min(len(axe) - 1, i + alea.randint(3, 8))]
            d = alea.uniform(-0.7, 0.7) * min(largeurs[0], largeurs[-1])
            fibres.moveTo(x + d, y + d)
            fibres.lineTo(xb + d, yb + d)
        trait(fibres, rgba(sombre, 130), 0.14)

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

    # 1.2 -- Couchant et Tsingy ------------------------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 66),
            degrade(
                0,
                0,
                0,
                62,
                "#2A1A66",
                "#7E2E8E",
                "#D8486E",
                "#FF7E4A",
                "#FFC25E",
                "#FFE9A2",
            ),
        )
        x, y = SOLEIL
        halo(x, y, 50, 36, "#FFD27A", 200)
        rayons(x, y, 26, 88, "#FFF2C2", 36)
        halo(x, y, 17, 17, "#FFF2B2", 240)
        ovale(x, y, 8.4, 8.4, radial(x, y, 8.4, "#FFFFFF", "#FFF6BE", "#FFC84E"))
        for px, py, l, h, c in (
            (44, 11, 20, 1.3, "#FF9E8E"),
            (64, 20, 15, 1.0, "#FFC29A"),
            (32, 25, 13, 0.9, "#FFB28A"),
            (8, 30, 14, 1.0, "#FF9A7E"),
            (70, 6.4, 13, 0.9, "#D8629A"),
        ):
            remplir(
                trace(
                    (px - l, py),
                    (px - 0.4 * l, py - 1.6 * h, px + 0.3 * l, py - 1.1 * h),
                    (px + 0.8 * l, py - 0.9 * h, px + l, py),
                    (px + 0.2 * l, py + 0.7 * h, px - l, py),
                ),
                rgba(c, 190),
            )

    def tsingy():
        """Forêt de lames de calcaire."""
        alea = random.Random(1990)
        for y, h, clair, sombre in (
            (57, 11, "#B2567E", "#8E3E76"),
            (60, 7, "#8E3E6E", "#6A2A62"),
        ):
            x = -2.0
            while x < 102:
                l = alea.uniform(1.6, 3.0)
                haut = (
                    h
                    * alea.uniform(0.45, 1.0)
                    * (0.55 + 0.45 * abs(math.cos(0.055 * (x - 56) + 1.57)))
                )
                remplir(
                    trace(
                        (x, y + 6),
                        (x + 0.24 * l, y - 0.7 * haut),
                        (x + 0.42 * l, y - haut),
                        (x + 0.6 * l, y - 0.76 * haut),
                        (x + l, y + 6),
                    ),
                    sombre,
                )
                cote = 1 if x < SOLEIL[0] else -1
                m = x + 0.42 * l
                remplir(
                    trace(
                        (m, y - haut),
                        (m + 0.24 * cote * l, y - 0.6 * haut),
                        (m + 0.3 * cote * l, y + 6),
                        (m + 0.06 * cote * l, y + 6),
                    ),
                    clair,
                )
                x += 0.72 * l
        brume(57, 9, "#FFB87A", 170)

    def plaine():
        alea = random.Random(7)
        remplir(
            trace(
                (-2, 101),
                (-2, 60.6),
                (30, 59.0, 56, 60.0),
                (80, 59.2, 103, 60.6),
                (103, 101),
            ),
            degrade(0, 59, 0, 94, "#F2A24A", "#C2763E", "#7E5236", "#3E3238"),
        )
        for _ in range(40):
            x, y = alea.uniform(-2, 102), alea.uniform(60, 63)
            ovale(
                x,
                y,
                alea.uniform(1.4, 3.0),
                alea.uniform(0.5, 1.0),
                alea.choice(("#6E5A3A", "#8E6A3A", "#5E4A3E")),
            )
        piste = trace(
            (55.4, 60),
            (50, 70, 28, 84),
            (14, 94, 8, 101),
            (92, 101),
            (80, 88, 68, 74),
            (60, 65, 57.4, 60),
        )
        remplir(
            piste, degrade(0, 60, 0, 96, "#FFD28A", "#F29A5A", "#C2623E", "#8E3E36")
        )
        for a, b, c, d in (
            ((56.0, 60.4), (51, 74), (30, 96), 0),
            ((57.0, 60.4), (64, 74), (70, 96), 0),
        ):
            courbe(*a, *b, *c, rgba("#8E3E32", 130), 0.7)
        herbes(
            330,
            (-1, 64, 24, 95),
            3.4,
            ("#6E7A36", "#D8A84A", "#8E6A36", "#F2CE6E"),
            alea,
            0.3,
        )
        herbes(
            200,
            (78, 66, 102, 95),
            3.4,
            ("#6E7A36", "#D8A84A", "#8E6A36", "#F2CE6E"),
            alea,
            0.3,
        )

    def baobab(x, pied, haut, large, graine):
        """Adansonia grandidieri : fût lisse, petite couronne plate."""
        alea = random.Random(graine)
        cote = 1 if x < SOLEIL[0] else -1
        clair, rose, ombre = "#FFC29A", "#B26A62", "#4E2A4A"
        h, l = haut, large / 2
        sommet = pied - 0.8 * h
        halo(
            x - 0.8 * cote * large,
            pied + 0.4,
            1.7 * large,
            0.16 * large,
            "#3E1E36",
            170,
        )

        def couronne(devant):
            for k in range(7):
                t = k / 6 * 2 - 1
                if (k % 2 == 0) != devant:
                    continue
                bx, by = x + 2.1 * large * t * alea.uniform(0.8, 1.1), sommet - h * (
                    0.13 + 0.07 * alea.random() - 0.07 * abs(t)
                )
                axe = lisser(
                    [
                        (x + 0.55 * l * t, sommet + 0.4),
                        (x + 0.9 * large * t, sommet - 0.05 * h),
                        (bx, by),
                    ],
                    6,
                )
                remplir(
                    ruban(axe, (0.34 * l, 0.2 * l, 0.08 * l)),
                    mix(rose, ombre, 0.25 if devant else 0.6),
                )
                for _ in range(3):
                    dx, dy = alea.gauss(0, 0.3 * large), alea.gauss(0, 0.02 * h)
                    feuillu(
                        bx + dx,
                        by + dy,
                        0.42 * large,
                        0.2 * large,
                        "#2A3A3E",
                        "#4E6A3E",
                        "#B2A24A",
                        alea,
                        0.5,
                    )

        couronne(False)
        tronc = trace(
            (x - 1.18 * l, pied + 0.3),
            (x - 1.0 * l, pied - 0.06 * h, x - 1.02 * l, pied - 0.3 * h),
            (x - 1.0 * l, pied - 0.6 * h, x - 0.66 * l, sommet),
            (x, sommet - 0.03 * h, x + 0.66 * l, sommet),
            (x + 1.0 * l, pied - 0.6 * h, x + 1.02 * l, pied - 0.3 * h),
            (x + 1.0 * l, pied - 0.06 * h, x + 1.18 * l, pied + 0.3),
            (x, pied + 0.1 * l + 0.4, x - 1.18 * l, pied + 0.3),
        )
        remplir(
            tronc,
            degrade(x - cote * l, 0, x + cote * l, 0, ombre, rose, "#E2906E", clair),
        )
        with decoupe(tronc):
            for _ in range(nombre(int(5 * large))):
                px, py = x + alea.uniform(-l, l), alea.uniform(sommet, pied)
                courbe(
                    px,
                    py,
                    px + 0.06 * l,
                    py + 0.03 * h,
                    px,
                    py + 0.06 * h,
                    rgba(ombre, 90),
                    0.02 * large + 0.05,
                )
            for k in range(5):
                py = pied - h * (0.08 + 0.15 * k)
                courbe(
                    x - l,
                    py,
                    x,
                    py + 0.03 * h,
                    x + l,
                    py,
                    rgba(ombre, 60),
                    0.025 * large,
                )
        couronne(True)

    def charrette(x, y, e):
        """Charrette à zébus rentrant du marché, à contre-jour."""
        nuit, bord = "#4E2440", "#FFC27A"
        with repere(x, y, e):
            ovale(1, 0.4, 13, 1.0, rgba("#6E2E32", 170))
            for dx, c in ((1.6, "#6E3A4E"), (0, nuit)):
                for px in (-9.0, -7.8, -3.4, -2.2):
                    ligne(px + dx, -3.4, px + dx + 0.2 * (px % 1.4), 0.2, c, 0.8)
                remplir(
                    trace(
                        (-1.4 + dx, -6.6),
                        (-2.6 + dx, -8.0, -4.6 + dx, -7.4),
                        (-6.0 + dx, -9.6, -7.4 + dx, -7.6),
                        (-9.0 + dx, -8.6, -10.4 + dx, -8.4),
                        (-12.4 + dx, -7.8, -12.8 + dx, -5.6),
                        (-11.8 + dx, -4.8, -10.4 + dx, -6.0),
                        (-9.6 + dx, -3.6, -8.4 + dx, -3.0),
                        (-2.0 + dx, -2.8),
                        (-0.8 + dx, -4.4, -1.4 + dx, -6.6),
                    ),
                    c,
                )
                for s in (-1, 1):
                    trait(
                        trace(
                            (-10.6 + dx, -8.2),
                            (-10.6 + 1.6 * s + dx, -9.4, -10.4 + 1.4 * s + dx, -11.6),
                            ferme=False,
                        ),
                        c,
                        0.4,
                    )
            ligne(-6.6, -6.0, 6.0, -4.6, nuit, 0.5)
            remplir(
                trace((0.6, -4.6), (0.2, -9.0), (10.6, -9.0), (10.2, -4.6)), "#6E3A3E"
            )
            for k in range(5):
                ligne(1.0 + 2.2 * k, -9.0, 1.0 + 2.1 * k, -4.6, nuit, 0.4)
            remplir(
                trace((0.6, -8.8), (2.6, -13.0, 6.0, -12.4), (9.6, -12.6, 10.4, -8.8)),
                degrade(0, -13, 0, -9, "#FFD27A", "#C2823E"),
            )
            ovale(0.4, -14.4, 1.0, 1.1, nuit)
            remplir(
                trace((-1.4, -8.8), (-1.2, -13.0, 0.4, -13.4), (2.0, -13.0, 2.0, -8.8)),
                "#8E2E4E",
            )
            remplir(trace((-1.8, -14.8), (0.4, -16.8, 2.6, -14.8)), bord)
            trait(
                trace(
                    *[
                        (
                            5.6 + 3.8 * math.cos(math.tau * k / 24),
                            -3.4 + 3.8 * math.sin(math.tau * k / 24),
                        )
                        for k in range(24)
                    ]
                ),
                nuit,
                0.6,
            )
            for k in range(6):
                a = math.pi * k / 6
                ligne(
                    5.6 - 3.8 * math.cos(a),
                    -3.4 - 3.8 * math.sin(a),
                    5.6 + 3.8 * math.cos(a),
                    -3.4 + 3.8 * math.sin(a),
                    nuit,
                    0.3,
                )

    # 1.3 -- Propithèque danseur -----------------------------------------------

    def propitheque(x, y, e):
        blanc, creme, lilas, brun, noir = (
            "#FFFEF6",
            "#F6E4D2",
            "#B292B2",
            "#5E3236",
            "#1E1420",
        )
        alea = random.Random(1867)

        def membre(pts, larg, vers):
            axe = lisser(pts, 8)
            xs = [p[0] for p in pts]
            m = ruban(axe, larg)
            m.addEllipse(QPointF(*pts[0]), larg[0], larg[0])
            m.setFillRule(Qt.FillRule.WindingFill)
            remplir(m, degrade(min(xs) - 1, 0, max(xs) + 1, 0, *vers))
            n = len(axe)
            for k in range(nombre(int(1.6 * n))):  # franges de poils
                i = alea.randrange(1, n - 1)
                w = larg[0] + (larg[-1] - larg[0]) * i / n
                px, py = axe[i][0] + alea.uniform(-w, w), axe[i][1] + alea.uniform(
                    -0.3 * w, 0.9 * w
                )
                courbe(
                    px,
                    py,
                    px + 0.2,
                    py + 0.9,
                    px - 0.1,
                    py + 1.6,
                    rgba(alea.choice((blanc, creme, lilas)), 190),
                    0.24,
                )

        with repere(x, y, e, 7):
            # Queue
            queue = lisser(
                [
                    (-1.6, -14),
                    (-7.4, -9.4),
                    (-14.6, -12.4),
                    (-16.6, -21.0),
                    (-13.4, -27.6),
                ],
                8,
            )
            remplir(
                ruban(queue, (1.5, 1.7, 1.9, 2.0, 1.2)),
                degrade(-17, 0, 0, 0, creme, "#E2C6C2", lilas),
            )
            ovale(*queue[-1], 1.2, 1.2, creme)
            # Jambes de sauteur
            for pts, pied, a in (
                (
                    [(-2.6, -14.6), (-9.6, -13.6), (-7.0, -6.4), (-10.4, -1.6)],
                    (-11.6, -0.4),
                    24,
                ),
                (
                    [(2.6, -14.6), (9.4, -14.4), (8.4, -7.0), (12.6, -3.2)],
                    (14.0, -2.2),
                    30,
                ),
            ):
                membre(
                    pts,
                    (3.6, 3.1, 1.8, 1.1),
                    (
                        ("#F2E2DA", blanc, blanc)
                        if pts[0][0] < 0
                        else (blanc, blanc, "#FFDDB2")
                    ),
                )
                with repere(*pied, 1, a):
                    remplir(
                        trace(
                            (-1.4, -1.2),
                            (1.6, -1.4, 3.0, 0.2),
                            (0.6, 1.0, -1.8, 0.6),
                            (-2.4, -0.2, -1.4, -1.2),
                        ),
                        noir,
                    )
                    for k in range(3):
                        ligne(
                            0.8,
                            -0.2 + 0.4 * k,
                            3.4 - 0.5 * k,
                            0.6 + 0.4 * k,
                            noir,
                            0.42,
                        )
            # Corps
            corps = trace(
                (-3.0, -30.6),
                (-6.2, -26, -5.2, -20.4),
                (-5.6, -14.6, -2.8, -12.0),
                (0, -9.8, 2.8, -12.0),
                (5.6, -14.6, 5.2, -20.4),
                (6.2, -26, 3.0, -30.6),
                (0, -32.6, -3.0, -30.6),
            )
            remplir(corps, degrade(-6, 0, 6, 0, blanc, blanc, blanc, "#FFF2DC"))
            for s in (-1, 1):  # plis de l'aine
                courbe(
                    5.4 * s,
                    -18.6,
                    3.0 * s,
                    -15.8,
                    1.7 * s,
                    -11.6,
                    rgba(lilas, 210),
                    0.42,
                )
            halo(0, -24, 3.4, 5.0, "#F2D8C6", 160)
            with decoupe(corps):
                for _ in range(nombre(90)):
                    px, py = alea.uniform(-5, 5), alea.uniform(-31, -10)
                    courbe(
                        px,
                        py,
                        px + 0.1 * px,
                        py + 1.0,
                        px + 0.02 * px,
                        py + 1.9,
                        rgba(alea.choice((creme, lilas, "#FFFFFF")), 150),
                        0.22,
                    )
            # Bras en balancier
            for pts, main, a in (
                (
                    [(-3.8, -28.2), (-9.4, -28.0), (-13.6, -33.4), (-14.6, -39.0)],
                    (-14.9, -40.4),
                    -8,
                ),
                (
                    [(3.8, -28.2), (9.6, -26.6), (14.4, -31.0), (16.4, -36.2)],
                    (16.9, -37.6),
                    18,
                ),
            ):
                membre(
                    pts,
                    (2.6, 2.0, 1.5, 0.9),
                    (
                        (creme, blanc, blanc)
                        if pts[0][0] < 0
                        else (blanc, creme, "#FFDCAA")
                    ),
                )
                with repere(*main, 1, a):
                    ovale(0, 0.4, 1.0, 1.1, noir)
                    for k in range(4):
                        ligne(
                            -0.6 + 0.4 * k,
                            0,
                            -1.3 + 0.85 * k,
                            -2.3 + 0.24 * abs(k - 1.5),
                            noir,
                            0.46,
                        )
                    ligne(0.7, 0.6, 1.9, -0.2, noir, 0.46)
            # Tête
            with repere(0, -35.4, 1.08, -5):
                for s in (-1, 1):
                    ovale(4.7 * s, -2.4, 1.9, 2.1, blanc)
                    ovale(4.8 * s, -2.2, 1.1, 1.3, "#5E4A56")
                contour = []
                for k in range(27):
                    t = math.tau * k / 26
                    r = 1.0 + (0.07 if k % 2 else 0.0)
                    contour.append(
                        (5.5 * r * math.sin(t), -0.6 - 5.4 * r * math.cos(t))
                    )
                remplir(
                    trace(*contour), degrade(-5, 0, 5, 0, "#F2E2E2", blanc, "#FFE9CC")
                )
                calotte = trace(
                    (-5.0, -2.8),
                    (-5.0, -6.5, 0, -6.6),
                    (5.0, -6.5, 5.0, -2.8),
                    (3.9, -4.6, 2.4, -4.5),
                    (0.9, -4.8, 0, -3.7),
                    (-0.9, -4.8, -2.4, -4.5),
                    (-3.9, -4.6, -5.0, -2.8),
                )
                remplir(calotte, degrade(0, -6.4, 0, -3.0, "#9E5E4A", brun))
                for k in range(9):
                    courbe(
                        -4.2 + 1.05 * k,
                        -4.4,
                        -3.9 + 0.98 * k,
                        -5.8,
                        -3.0 + 0.75 * k,
                        -6.4,
                        rgba("#D88E6A", 150),
                        0.2,
                    )
                face = trace(
                    (0, -4.0),
                    (3.2, -4.4, 3.5, -1.4),
                    (3.3, 0.8, 2.0, 2.0),
                    (1.5, 4.2, 0, 4.2),
                    (-1.5, 4.2, -2.0, 2.0),
                    (-3.3, 0.8, -3.5, -1.4),
                    (-3.2, -4.4, 0, -4.0),
                )
                remplir(face, degrade(0, -4, 0, 4, "#2E2230", noir))
                for s in (-1, 1):
                    ovale(1.75 * s, -1.0, 1.12, 1.18, "#FFC23E")
                    ovale(1.75 * s, -1.0, 0.62, 0.7, "#120A14")
                    ovale(1.75 * s + 0.3, -1.4, 0.28, 0.28, "#FFFFFF")
                ovale(0, 2.0, 0.8, 0.56, "#0A060C")
                ovale(-0.2, 1.84, 0.26, 0.16, "#8E7E92")
                trait(
                    trace((-1.1, 3.0), (0, 3.7, 1.1, 3.0), ferme=False), "#8E6E7E", 0.26
                )

    # 1.4 -- Branche, caméléon, orchidée et sphinx -----------------------------

    def cameleon(x, y, e):
        """Mâle de Nosy Be : turquoise à bandes vertes et rouges."""
        alea = random.Random(5)
        vert, turq, bleu, ombre = "#3ECE8E", "#5EF2D2", "#1E8EB2", "#0E5E6E"
        with repere(x, y, e):
            spirale = [(9.6 + 0.9 * k / 6, -2.4 + k * 0.3) for k in range(6)]
            cx, cy = 12.0, 1.4
            for k in range(30):
                t, r = 0.42 * k - 2.2, 3.0 * (1 - k / 34)
                spirale.append((cx + r * math.cos(t), cy + r * math.sin(t)))
            remplir(
                ruban(lisser(spirale, 3), (1.9, 1.3, 1.0, 0.7, 0.4)),
                degrade(9, -2, 14, 4, vert, bleu, ombre),
            )
            for px in (-4.0, 6.4):
                remplir(
                    ruban(
                        lisser([(px, -3.6), (px + 1.6, -1.8), (px + 0.2, 0.4)], 6),
                        (1.1, 0.8, 0.6),
                    ),
                    ombre,
                )
            corps = trace(
                (10.6, -1.6),
                (9.8, -6.4, 4.0, -8.4),
                (-1.6, -9.6, -5.4, -8.0),
                (-7.2, -11.2, -9.6, -11.8),
                (-9.4, -9.8, -10.4, -8.4),
                (-13.0, -7.6, -14.4, -5.4),
                (-14.8, -4.2, -13.4, -3.8),
                (-10.4, -2.8, -7.2, -3.2),
                (-4.4, -1.0, 1.0, -0.8),
                (6.6, -0.4, 10.6, -1.6),
            )
            remplir(corps, degrade(0, -10, 0, 0, turq, vert, bleu, ombre))
            with decoupe(corps):
                for k in range(6):
                    px = -4.6 + 2.6 * k
                    remplir(
                        trace(
                            (px, -10),
                            (px + 1.5, -5.4, px + 0.6, -0.4),
                            (px + 1.7, -0.4),
                            (px + 2.8, -5.4, px + 1.3, -10),
                        ),
                        rgba("#C22E4E" if k % 2 else "#0E8E5E", 190),
                    )
                trait(
                    trace((-6.6, -5.4), (0, -6.8, 7.6, -4.9), ferme=False),
                    rgba("#F2FFFA", 220),
                    0.5,
                )
                for _ in range(nombre(80)):
                    ovale(
                        alea.uniform(-13, 10),
                        alea.uniform(-11, -1),
                        0.17,
                        0.17,
                        rgba(alea.choice(("#FFFFFF", "#FFE27E", ombre)), 170),
                    )
            for k in range(13):  # crête dorsale
                t = k / 12
                px, py = (
                    -5.2 + 14.6 * t,
                    -8.1
                    - 1.5 * math.sin(math.pi * min(1, 0.62 * t + 0.3))
                    + 4.2 * t * t,
                )
                remplir(
                    trace((px - 0.4, py + 0.5), (px, py - 0.5), (px + 0.4, py + 0.6)),
                    "#0E8E7E",
                )
            ovale(-10.2, -7.2, 1.8, 1.7, degrade(-12, -8, -9, -6, "#FFB23E", "#E2562E"))
            ovale(-10.5, -7.2, 0.72, 0.72, "#FFE28E")
            ovale(-10.6, -7.2, 0.42, 0.42, "#141018")
            ovale(-10.75, -7.36, 0.14, 0.14, "#FFFFFF")
            courbe(-14.2, -4.6, -11.6, -4.0, -8.6, -5.0, ombre, 0.28)
            for px in (-5.6, 5.2):
                remplir(
                    ruban(
                        lisser([(px, -4.0), (px + 2.2, -2.0), (px + 0.6, 0.4)], 6),
                        (1.4, 1.0, 0.75),
                    ),
                    degrade(0, -4, 0, 1, vert, bleu),
                )
                for d in (-1, 1):
                    trait(
                        trace(
                            (px + 0.6, 0.2),
                            (px + 0.6 + 1.3 * d, 0.6, px + 0.6 + 1.1 * d, 2.0),
                            ferme=False,
                        ),
                        bleu,
                        0.8,
                    )

    def fleur_etoile(x, y, e, angle):
        """Angraecum sesquipedale : étoile de cire et éperon démesuré."""
        with repere(x, y, e):
            trait(
                trace((0, 1), (3.4, 8, 0.4, 15), (-1.6, 19, 0.8, 23), ferme=False),
                "#6E9E4E",
                0.62,
            )
            trait(
                trace((-0.1, 1), (3.2, 8, 0.2, 15), (-1.8, 19, 0.6, 23), ferme=False),
                "#D8F2A2",
                0.24,
            )
            with repere(0, 0, 1, angle):
                for k in range(6):
                    with repere(0, 0, 1, 60 * k + 30):
                        remplir(
                            trace(
                                (0, 0),
                                (1.9, -2.2, 0.9, -4.6),
                                (0.5, -6.0, 0, -7.2),
                                (-0.5, -6.0, -0.9, -4.6),
                                (-1.9, -2.2, 0, 0),
                            ),
                            degrade(0, 0, 0, -7, "#E2F2B2", "#FFFFFF", "#FFF2DC"),
                        )
                        ligne(0, -0.8, 0, -5.4, rgba("#A8C27E", 150), 0.16)
                remplir(
                    trace(
                        (0, -0.8),
                        (2.6, -0.6, 2.0, 2.0),
                        (1.0, 3.8, 0, 5.2),
                        (-1.0, 3.8, -2.0, 2.0),
                        (-2.6, -0.6, 0, -0.8),
                    ),
                    degrade(0, -1, 0, 5, "#F2FFD8", "#FFFFFF"),
                )
                ovale(0, 0.4, 0.8, 0.7, "#8EB24E")
                ovale(0, 0.3, 0.36, 0.34, "#3E5E2A")

    def sphinx(x, y, e, cible):
        """Xanthopan praedicta en vol stationnaire."""
        trait(
            trace(
                (x + 5.4 * e, y - 0.9 * e),
                (x + 11 * e, y - 1.6 * e, x + 11.4 * e, y + 5 * e),
                (x + 11.8 * e, y + 10 * e, *cible),
                ferme=False,
            ),
            "#4E1E26",
            0.42,
        )
        fauve, brun, rose = "#FFD29A", "#5E2A2E", "#FF7E8E"
        with repere(x, y, e, -8):
            for pts, c in (
                (
                    [(1.0, -0.6), (-3.4, -9.6, -9.4, -11.0), (-8.6, -5.0, -1.0, 0.4)],
                    (brun, "#A8623E"),
                ),
                (
                    [(-0.6, 0.6), (-6.4, 0.4, -7.8, 4.0), (-3.6, 4.4, 0.4, 1.6)],
                    (rose, "#C2623E"),
                ),
            ):
                remplir(trace(*pts), degrade(-8, -10, 0, 0, *c))
            aile = trace((2.2, -1.0), (2.0, -9.6, -2.2, -14.4), (-5.6, -8.4, -2.2, 0.2))
            remplir(aile, degrade(-3, -14, 1, 0, fauve, "#B26A42", brun))
            trait(aile, "#4E1E26", 0.3)
            with decoupe(aile):
                for k in range(5):
                    courbe(
                        -6,
                        -11.6 + 2.6 * k,
                        -1,
                        -12.6 + 2.6 * k,
                        3,
                        -9.4 + 2.6 * k,
                        rgba("#FFE2AE" if k % 2 else "#4E2430", 190),
                        0.5,
                    )
            corps = trace(
                (5.4, -0.6),
                (4.4, -2.4, 1.6, -2.0),
                (-3.0, -1.8, -7.6, 1.4),
                (-3.0, 2.6, 1.6, 1.8),
                (4.8, 1.6, 5.4, -0.6),
            )
            remplir(corps, degrade(0, -2, 0, 2, fauve, "#A8623E", brun))
            with decoupe(corps):
                for k in range(6):
                    courbe(
                        -6.2 + 1.3 * k,
                        -2.4,
                        -5.6 + 1.3 * k,
                        0,
                        -6.4 + 1.3 * k,
                        2.8,
                        rgba("#FFD892" if k % 2 else "#4E2430", 200),
                        0.44,
                    )
            ovale(4.4, -0.8, 0.62, 0.62, "#1E0E18")
            ovale(4.6, -1.0, 0.2, 0.2, "#FFFFFF")
            for d in (-0.4, 0.8):
                courbe(4.4, -1.6, 5.8, -4.0 + d, 7.6 + d, -4.4 + d, brun, 0.34)

    def branche_vivante():
        branche(
            [(104, 78.6), (94, 80.4), (82, 82.0), (70, 84.4), (59, 83.8)],
            (1.8, 1.6, 1.3, 1.0, 0.4),
            "#3E2230",
            "#7E4A4A",
            "#D88E6A",
            3,
        )
        branche(
            [(72, 84.0), (66, 87.0), (61, 91.0)],
            (0.8, 0.6, 0.3),
            "#3E2230",
            "#7E4A4A",
            "#D88E6A",
            5,
        )
        for a, l in (
            (-176, 13),
            (-158, 15),
            (-140, 16),
            (-118, 16),
            (-96, 15),
            (-74, 14),
            (-52, 12),
        ):  # feuilles en éventail
            feuille(95.6, 79.4, a, l, 1.5, "#2E6E4A" if l % 2 else "#4E9E56", "#B2E28E")
        for dx in (-1.6, 0.4, 2.0):
            courbe(
                95.4 + dx, 80, 94 + 1.6 * dx, 84, 95.4 + 1.9 * dx, 88.4, "#C2B29E", 0.5
            )
        trait(trace((95.2, 78.8), (90, 72, 84.6, 62.4), ferme=False), "#6E9E4E", 0.6)
        trait(trace((95.6, 78.8), (96, 70, 94.0, 57.4), ferme=False), "#6E9E4E", 0.6)
        fleur_etoile(94.0, 56.4, 0.9, 12)
        fleur_etoile(84.0, 61.4, 1.0, -10)

    def frise():
        """Akotofahana : losanges et peignes de soie."""
        painter.fillRect(QRectF(0, 93.2, 100, 6.8), QColor("#4E1236"))
        for y, c in ((93.2, "#FFC23E"), (99.4, "#FFC23E")):
            painter.fillRect(QRectF(0, y, 100, 0.6), QColor(c))
        tons = ("#FF5E4E", "#3EC27E", "#FFC23E", "#E24E9E", "#5EB2F2")
        for k in range(13):
            x = 4 + 7.7 * k
            c, d = tons[k % 5], tons[(k + 2) % 5]
            for r, t in ((2.6, c), (1.9, "#4E1236"), (1.3, d), (0.55, "#FFF6E2")):
                remplir(
                    trace(
                        (x - 1.15 * r, 96.6),
                        (x, 96.6 - r),
                        (x + 1.15 * r, 96.6),
                        (x, 96.6 + r),
                    ),
                    t,
                )
            xm = x + 3.85
            for j in range(5 if detail else 3):
                w = 0.85 - 0.3 * abs(j - 2) if detail else 0.8 - 0.4 * abs(j - 1)
                y = 94.7 + 0.95 * j if detail else 95.0 + 1.6 * j
                ligne(xm - w, y, xm + w, y, "#FFE28E", 0.4)

    def drapeau():
        l, h = 22.5, 15.0
        with cadre_drapeau(l, h):
            painter.fillRect(QRectF(0, 0, l, h), QColor("#FFFFFF"))
            painter.fillRect(
                QRectF(l / 3, 0, 2 * l / 3 + 0.1, h / 2), QColor("#FC3D32")
            )
            painter.fillRect(
                QRectF(l / 3, h / 2, 2 * l / 3 + 0.1, h / 2 + 0.1), QColor("#007E3A")
            )

    # 1.5 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        tsingy()
        plaine()
        baobab(50.6, 62.0, 13, 2.0, 1)
        baobab(59.4, 62.0, 12, 1.8, 2)
        baobab(46.0, 64.0, 20, 3.0, 3)
        baobab(63.8, 64.2, 21, 3.1, 4)
        charrette(56.6, 68.4, 0.5)
        baobab(38.6, 68.0, 36, 5.2, 8)
        baobab(82.0, 73.0, 60, 8.6, 6)
        baobab(6.0, 74.0, 50, 7.4, 7)
        volee([(47, 27, 0.8), (51, 24.8, 0.6), (43.6, 30, 0.6)], "#5E1E4E")
        halo(27.6, 87.4, 15, 1.8, "#3E1626", 220)
        propitheque(27.0, 84.0, 1.02)
        branche_vivante()
        cameleon(70.6, 82.6, 0.84)
        sphinx(71.4, 49.4, 0.74, (84.0, 61.6))
        assombrir_bords("#2A0E3A", 120)
        frise()
        drapeau()
    finally:
        painter.restore()
