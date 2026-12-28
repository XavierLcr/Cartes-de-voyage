################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.099 – Guinée-Bissau                                                      #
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


def draw_guinea_bissau_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    Archipel des Bijagós : à quatre pattes sous un masque aux vraies cornes, un jeune
    initié danse la « vaca bruto », le taureau indompté qui rue au soleil couchant. Près
    de la case peinte, une femme d'Orango demande un homme en mariage en lui offrant un
    plat de poisson à l'huile de palme. Branche d'anacardier et frise de tortues.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (43.0, 41.0)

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

    # 1.2 -- Couchant sur l'archipel -------------------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 54),
            degrade(0, 0, 0, 51, "#8E1E4E", "#D8364A", "#FF6A3E", "#FFA83E", "#FFDC72"),
        )
        x, y = SOLEIL
        rayons(x, y, 24, 96, "#FFE28E", 70)
        halo(x, y, 28, 28, "#FFE27E", 230)
        ovale(x, y, 13.6, 13.6, radial(x, y, 13.6, "#FFFFE2", "#FFF2A2", "#FFCE4E"))
        alea = random.Random(1973)
        for px, py, l in ((15, 27, 11), (62, 31, 9), (30, 21, 6)):
            for k in range(4):
                ovale(
                    px + alea.uniform(-3, 3),
                    py + 0.9 * k,
                    l * alea.uniform(0.5, 1.0),
                    0.5,
                    rgba("#FFC27E" if k % 2 else "#E24E4E", 190),
                )
        volee(
            [(54, 22, 1.0), (58.4, 19.4, 0.9), (51, 17.4, 0.7), (62, 23.4, 0.7)],
            "#5E1638",
        )

    def archipel():
        alea = random.Random(88)
        remplir(
            rect(-1, 50, 102, 18),
            degrade(0, 50, 0, 67, "#FFB24E", "#F2704E", "#B23E6E", "#6E2E6E"),
        )
        vagues(50.6, 66, ("#FFE28E", "#FF9E5E", "#7E2E5E"), alea, 210)
        reflets(43, 50.4, 66, ("#FFF6B2", "#FFDC72"), alea, 60, 9)
        for x1, x2, h in ((58, 80, 2.0), (-2, 9, 1.6)):  # îles
            remplir(
                trace((x1, 50.3), ((x1 + x2) / 2, 50.3 - 2 * h, x2, 50.3)), "#7E2A52"
            )
            for k in range(int((x2 - x1) / 3.2)):
                px = x1 + 2 + 3.2 * k
                hy = 50 - h - alea.uniform(2.0, 3.8)
                courbe(px, 50, px + 0.5, hy + 2, px + 0.3, hy, "#6E2148", 0.34)
                for a in (-170, -140, -100, -60, -30, 0):
                    t = math.radians(a)
                    courbe(
                        px + 0.3,
                        hy,
                        px + 0.3 + 1.0 * math.cos(t),
                        hy + 1.0 * math.sin(t),
                        px + 0.3 + 1.9 * math.cos(t),
                        hy + 0.7 + 0.8 * math.sin(t),
                        "#6E2148",
                        0.34,
                    )

    def pirogue(x, y, e):
        """Longue pirogue peinte et ses pagayeurs."""
        with repere(x, y, e):
            for k in range(4):
                ligne(
                    -13 + 1.6 * k,
                    2.2 + 0.7 * k,
                    13 - 2 * k,
                    2.2 + 0.7 * k,
                    rgba("#5E1E52", 190 - 30 * k),
                    0.5,
                )
            for px, c in ((-7.4, "#FFD23E"), (-1.6, "#FFFFFF"), (4.4, "#3EB27E")):
                remplir(
                    trace(
                        (px - 1.4, 0.4),
                        (px - 1.3, -4.2),
                        (px, -5.2, px + 1.3, -4.2),
                        (px + 1.4, 0.4),
                    ),
                    c,
                )
                ovale(px, -6.4, 1.15, 1.3, "#5E2E2E")
                ligne(px + 0.8, -3.8, px + 2.8, -2.6, "#5E2E2E", 0.62)
                ligne(px + 2.0, -5.6, px + 3.8, 2.6, "#4E2430", 0.36)
                ovale(px + 4.0, 3.2, 0.5, 1.1, "#4E2430")
            coque = trace(
                (-15.0, -3.6),
                (-11, -0.2, 0, -0.2),
                (11, -0.2, 15.6, -4.6),
                (13.0, 1.4, 8.4, 2.2),
                (-8.4, 2.2),
                (-13.0, 1.4, -15.0, -3.6),
            )
            remplir(coque, degrade(0, -4, 0, 2, "#2E8EC2", "#1E5E9E"))
            with decoupe(coque):
                for k in range(13):
                    remplir(
                        trace(
                            (-14 + 2.3 * k, 1.6),
                            (-12.9 + 2.3 * k, 0.2),
                            (-11.7 + 2.3 * k, 1.6),
                        ),
                        ("#FFD23E", "#FFFFFF", "#F24E3E")[k % 3],
                    )
            trait(
                trace(
                    (-15.0, -3.6),
                    (-11, -0.2, 0, -0.2),
                    (11, -0.2, 15.6, -4.6),
                    ferme=False,
                ),
                "#FFE8B2",
                0.42,
            )

    def plage():
        alea = random.Random(9)
        contour = trace(
            (-1, 100),
            (-1, 66.0),
            (18, 63.4, 40, 65.4),
            (62, 67.2, 78, 63.4),
            (90, 61.0, 102, 61.4),
            (102, 100),
        )
        remplir(
            contour, degrade(0, 62, 0, 94, "#FFDC8E", "#F6A85E", "#D8704A", "#A8484A")
        )
        trait(
            trace((-1, 65.6), (18, 63.0, 40, 65.0), (62, 66.8, 78, 63.0), ferme=False),
            "#FFF6D8",
            0.8,
        )
        with decoupe(contour):
            for _ in range(nombre(110)):
                x, y = alea.uniform(0, 100), alea.uniform(66, 93)
                ovale(
                    x,
                    y,
                    alea.uniform(0.4, 2.0),
                    0.2,
                    rgba(alea.choice(("#FFF2C2", "#9E3E3E", "#C2583E")), 120),
                )

    def case_peinte(x, y, e):
        """Case bijago : murs peints et grand toit de paille."""
        alea = random.Random(17)
        with repere(x, y, e):
            halo(0, 0.4, 17, 1.8, "#6E2A3E", 200)
            mur = trace((-12, 0), (-11.6, -16), (11.6, -16), (12, 0), (0, 1.6, -12, 0))
            remplir(mur, degrade(-12, 0, 12, 0, "#FFE2AE", "#F2AE6E", "#B2624E"))
            with decoupe(mur):
                for k in range(15):
                    remplir(
                        trace(
                            (-12.6 + 1.8 * k, 0.8),
                            (-11.7 + 1.8 * k, -2.4),
                            (-10.8 + 1.8 * k, 0.8),
                        ),
                        ("#C22E3A", "#2E1E2E")[k % 2],
                    )
                for yy, c in ((-3.0, "#2E1E2E"), (-12.0, "#C22E3A")):
                    remplir(rect(-13, yy, 26, 0.7), c)
                for px, s in ((-8.4, 1), (7.6, -1)):  # poissons et soleil peints
                    with repere(px, -7.6, 1, 0, s):
                        remplir(
                            trace(
                                (-2.6, 0),
                                (0, -2.2, 2.4, 0),
                                (3.6, -1.4),
                                (3.6, 1.4),
                                (2.4, 0),
                                (0, 2.2, -2.6, 0),
                            ),
                            "#FFFBEE",
                        )
                        ovale(-1.3, -0.3, 0.32, 0.32, "#2E1E2E")
                        for q in (0.0, 0.8, 1.6):
                            ligne(q, -0.8, q, 0.8, "#C22E3A", 0.26)
            remplir(
                trace((-2.8, 0.8), (-2.8, -9.4), (2.8, -9.4), (2.8, 0.8)), "#3E1E2E"
            )
            trait(
                trace((-3.1, 0.8), (-3.1, -9.8), (3.1, -9.8), (3.1, 0.8), ferme=False),
                "#FFFBEE",
                0.6,
            )
            toit = trace(
                (-17.0, -11.4),
                (-10, -21, -1.0, -31),
                (1.0, -31),
                (10, -21, 17.0, -11.4),
                (0, -8.6, -17.0, -11.4),
            )
            remplir(toit, degrade(-16, 0, 16, 0, "#FFD68E", "#C2824E", "#6E3E42"))
            with decoupe(toit):
                for _ in range(nombre(190)):
                    px, py = alea.uniform(-16, 16), alea.uniform(-30, -9)
                    ligne(
                        px,
                        py,
                        px * 1.1,
                        py + 3.0,
                        rgba(alea.choice(("#FFF2C2", "#8E5A3E", "#E2A862")), 170),
                        0.28,
                    )
                for j in range(3):
                    courbe(
                        -17,
                        -22.6 + 4.6 * j,
                        0,
                        -19.4 + 4.6 * j,
                        17,
                        -22.6 + 4.6 * j,
                        rgba("#5E2E3A", 170),
                        0.5,
                    )

    # 1.3 -- Demande en mariage ------------------------------------------------

    def membre(points, largeurs, couleur):
        m = ruban(lisser(points, 8), largeurs)
        m.addEllipse(QPointF(*points[0]), largeurs[0], largeurs[0])
        m.setFillRule(Qt.FillRule.WindingFill)
        remplir(m, couleur)

    def coeur(x, y, r, angle, c="#FF3E5E"):
        with repere(x, y, r, angle):
            remplir(
                trace(
                    (0, 1.0),
                    (-1.6, -0.2, -0.9, -0.9),
                    (-0.3, -1.3, 0, -0.5),
                    (0.3, -1.3, 0.9, -0.9),
                    (1.6, -0.2, 0, 1.0),
                ),
                c,
            )
            ovale(-0.5, -0.5, 0.2, 0.16, "#FFE2E2")

    def visage(x, y, e, sens, clair, peau, ombre, timide=False):
        """Tête de trois quarts ; sens = côté du regard."""
        with repere(x, y, e, 0, sens):
            ovale(-3.4, 0.4, 0.8, 1.1, ombre)
            remplir(
                trace(
                    (-3.4, -0.6),
                    (-3.6, -4.4, 0, -4.4),
                    (3.6, -4.4, 3.5, -0.8),
                    (3.6, 2.6, 0.6, 4.2),
                    (-2.8, 3.4, -3.4, -0.6),
                ),
                degrade(-3, 0, 3, 0, ombre, peau, clair),
            )
            for d in (-0.4, 2.3):
                if timide:
                    ovale(d, -0.4, 0.86, 1.0, "#FFFFFF")
                    ovale(d + 0.32, -0.2, 0.5, 0.62, "#1E0E12")
                    ovale(d + 0.16, -0.5, 0.16, 0.16, "#FFFFFF")
                    courbe(d - 0.8, -2.0, d, -2.7, d + 0.8, -2.2, "#1E0E12", 0.34)
                else:
                    courbe(d - 0.8, -0.2, d, -1.1, d + 0.8, -0.2, "#1E0E12", 0.42)
                    courbe(d - 0.8, -1.8, d, -2.4, d + 0.8, -1.8, "#1E0E12", 0.32)
            ovale(-1.4, 1.2, 0.9, 0.55, rgba("#FF4E4E", 150 if timide else 90))
            ovale(2.6, 1.2, 0.7, 0.5, rgba("#FF4E4E", 150 if timide else 90))
            courbe(1.2, 0.6, 1.9, 1.0, 1.4, 1.3, ombre, 0.3)
            if timide:
                courbe(0.2, 2.3, 1.2, 2.9, 2.1, 2.1, "#4E161E", 0.4)
            else:
                remplir(
                    trace(
                        (-0.4, 1.9),
                        (1.2, 2.5, 2.6, 1.7),
                        (1.6, 3.7, 0.8, 3.4),
                        (-0.1, 3.0, -0.4, 1.9),
                    ),
                    "#FFFFFF",
                )

    def pretendante(x, y, e):
        clair, peau, ombre = "#B26E4E", "#7E4634", "#4E2A2A"
        with repere(x, y, e):
            halo(0, 0.3, 7, 1.0, "#6E2A3E", 220)
            for px in (-1.8, 2.0):
                remplir(ruban([(px, -5), (px + 0.2, -0.8)], (1.3, 0.8)), peau)
                ovale(px + 0.9, -0.3, 1.6, 0.6, peau)
            membre([(2.8, -21.0), (6.4, -16.6), (11.0, -17.2)], (1.6, 1.3, 0.9), ombre)
            pagne = trace(
                (-3.7, -21.6),
                (-4.6, -16, -4.4, -12.4),
                (-6.0, -7, -5.2, -2.6),
                (0, -1.4, 5.0, -2.8),
                (5.4, -8, 3.8, -13),
                (4.2, -17, 3.6, -21.8),
                (0, -20.6, -3.7, -21.6),
            )
            remplir(pagne, degrade(-5, 0, 5, 0, "#0E7E6E", "#1EB28E", "#5EE2B2"))
            with decoupe(pagne):
                for j in range(7):
                    for k in range(4):
                        px, py = -5 + 3.2 * k + 1.6 * (j % 2), -20.4 + 2.9 * j
                        ovale(px, py, 1.0, 1.0, "#FFD23E")
                        ovale(px, py, 0.45, 0.45, "#E2283E")
                remplir(rect(-6, -13.0, 12, 1.2), "#E2283E")
            remplir(
                trace(
                    (-3.6, -21.4),
                    (-3.8, -23.6, 0, -24.2),
                    (3.8, -23.6, 3.6, -21.4),
                    (0, -20.4, -3.6, -21.4),
                ),
                degrade(-3, 0, 3, 0, ombre, peau, clair),
            )
            remplir(rect(-1.2, -26.0, 2.4, 3.0), peau)
            for k in range(8):
                t = math.radians(12 + 22 * k)
                ovale(
                    2.3 * math.cos(t),
                    -23.6 + 1.6 * math.sin(t),
                    0.42,
                    0.42,
                    "#FFFFFF" if k % 2 else "#E2283E",
                )
            membre(
                [(-2.8, -21.2), (0.8, -15.4), (9.6, -16.2)],
                (1.6, 1.35, 0.9),
                degrade(-3, 0, 10, 0, peau, clair),
            )
            # Plat de poisson à l'huile rouge
            ovale(13.0, -16.8, 5.6, 1.5, "#FFFFFF")
            ovale(13.0, -17.1, 4.7, 1.1, "#F2562E")
            with repere(13.0, -18.3, 1.15):
                remplir(
                    trace(
                        (-3.4, 0),
                        (-0.6, -1.8, 1.8, -0.1),
                        (3.8, -1.5),
                        (3.6, 1.3),
                        (1.8, 0.3),
                        (-0.6, 1.8, -3.4, 0),
                    ),
                    degrade(0, -1.4, 0, 1.4, "#FFE2A2", "#E29A4E", "#A8522E"),
                )
                ovale(-2.1, -0.25, 0.3, 0.3, "#2E1420")
                for q in (-0.9, 0.0, 0.9):
                    courbe(q, -0.9, q + 0.4, 0, q, 0.9, "#8E3E2A", 0.22)
            remplir(
                trace(
                    (7.6, -16.6),
                    (13, -13.4, 18.4, -16.6),
                    (16, -14.0, 13, -14.0),
                    (10, -14.0, 7.6, -16.6),
                ),
                degrade(8, 0, 18, 0, "#FFFFFF", "#D2B2C2"),
            )
            ovale(9.4, -15.8, 1.2, 1.0, clair)
            visage(0.4, -29.4, 1.0, 1, clair, peau, ombre)
            foulard = trace(
                (-3.6, -29.8),
                (-4.6, -35.4, 0.4, -35.4),
                (4.8, -35.2, 4.0, -30.6),
                (0.6, -33.4, -3.6, -29.8),
            )
            remplir(foulard, degrade(-4, 0, 4, 0, "#C21E3E", "#FF4E4E", "#FF9E5E"))
            for bx, by in ((-5.6, -36.4), (-6.6, -32.8)):
                remplir(
                    trace(
                        (-2.6, -33.4),
                        (bx, by + 0.8, bx, by),
                        (bx + 1.8, by - 0.6, -2.0, -32.4),
                    ),
                    "#E2283E",
                )
            for k in range(3):
                ovale(-1.8 + 2.1 * k, -34.0 + 0.3 * abs(k - 1), 0.42, 0.42, "#FFD23E")

    def pretendant(x, y, e):
        """Assis sur un tabouret, une main sur le cœur, l'autre dans les cheveux."""
        clair, peau, ombre = "#A8664A", "#6E3E30", "#42222A"
        with repere(x, y, e):
            halo(-1, 0.3, 9, 1.1, "#6E2A3E", 230)
            remplir(
                trace(
                    (-4.0, 0),
                    (-3.4, -7.4),
                    (4.4, -7.4),
                    (5.0, 0),
                    (3.6, 0),
                    (3.0, -5.6),
                    (-2.0, -5.6),
                    (-2.6, 0),
                ),
                "#5E2E2E",
            )
            for hx, kx, fx, c in (
                (1.6, -4.0, -3.4, "#24407E"),
                (0.6, -7.2, -7.0, "#2E5EB2"),
            ):
                jambe = ruban([(hx, -9.0), (kx, -9.4), (fx, -2.0)], (2.4, 2.2, 1.5))
                remplir(jambe, c)
                ovale(fx - 0.9, -0.7, 2.1, 0.9, peau)
            buste = trace(
                (-3.8, -7.4),
                (-4.8, -14, -4.4, -19.4),
                (0, -22.2, 4.6, -19.4),
                (5.4, -13, 4.8, -7.4),
            )
            remplir(buste, degrade(-5, 0, 5, 0, "#FFFFFF", "#FFE8C2", "#D2925E"))
            with decoupe(buste):
                for k in range(4):
                    remplir(rect(-6, -18.4 + 3.0 * k, 12, 1.0), "#F2562E")
            membre(
                [(4.0, -18.4), (8.8, -20.4), (4.4, -27.4)],
                (1.8, 1.5, 1.0),
                degrade(3, 0, 9, 0, peau, ombre),
            )
            membre(
                [(-3.8, -18.4), (-6.8, -13.4), (-0.6, -14.6)],
                (1.8, 1.5, 1.0),
                degrade(-7, 0, 0, 0, clair, peau),
            )
            ovale(-0.2, -14.8, 1.5, 1.1, clair)
            remplir(rect(-1.4, -23.4, 2.8, 3.2), ombre)
            ovale(0.2, -28.4, 4.0, 4.0, "#1E1018")
            visage(-0.2, -26.6, 1.0, -1, clair, peau, ombre, True)
            remplir(
                trace(
                    (-3.6, -27.6),
                    (-4.0, -32.6, 0.4, -32.6),
                    (4.6, -32.2, 3.8, -26.6),
                    (2.0, -30.0, -3.6, -27.6),
                ),
                "#1E1018",
            )
            ovale(4.0, -28.8, 1.4, 1.2, peau)

    # 1.4 -- Danseur de la vaca bruto ------------------------------------------

    def raphia(
        x1, y1, x2, y2, l, a1, a2, n, graine, tons=("#FFE2A2", "#E2A852", "#B2722E")
    ):
        """Frange de raphia le long d'une ligne, soulevée par le mouvement."""
        alea = random.Random(graine)
        for k in range(n):
            t = k / (n - 1)
            x, y = x1 + (x2 - x1) * t, y1 + (y2 - y1) * t
            a = math.radians(a1 + (a2 - a1) * t + alea.uniform(-7, 7))
            d = l * alea.uniform(0.8, 1.12)
            courbe(
                x,
                y,
                x + 0.6 * d * math.cos(a),
                y + 0.6 * d * math.sin(a) - 0.12 * d,
                x + d * math.cos(a),
                y + d * math.sin(a),
                alea.choice(tons),
                0.62,
            )

    def danseur(x, y, e):
        clair, peau, ombre = "#B2663E", "#7E3E2E", "#4A2228"
        with repere(x, y, e):
            halo(2, 0.8, 30, 2.4, "#6E1E3A", 230)
            # Membres du côté opposé
            membre(
                [(10.6, -17.0), (19.4, -10.4), (22.6, -1.4)],
                (3.4, 2.6, 1.5),
                degrade(10, 0, 23, 0, ombre, "#5E2C2A"),
            )
            remplir(
                trace(
                    (21.0, -2.0), (24.0, -2.2), (26.4, -0.4), (25.8, 0.6), (21.0, 0.6)
                ),
                ombre,
            )
            membre(
                [(-13.4, -15.0), (-6.0, -9.4), (-12.4, -2.0)],
                (4.4, 3.4, 1.7),
                degrade(-14, 0, -5, 0, ombre, "#5E2C2A"),
            )
            remplir(
                trace(
                    (-13.8, -2.6),
                    (-11.0, -2.8),
                    (-7.0, -0.4),
                    (-7.4, 0.6),
                    (-14.2, 0.6),
                ),
                ombre,
            )
            # Jambe lancée dans la ruade
            cuisse = ruban(
                lisser(
                    [(-13.0, -18.0), (-21.0, -17.0), (-25.0, -22.6), (-29.8, -29.0)], 9
                ),
                (5.0, 3.9, 2.8, 1.5),
            )
            remplir(cuisse, degrade(-20, -26, -18, -12, clair, peau, ombre))
            remplir(
                trace(
                    (-28.2, -28.4),
                    (-31.0, -27.6),
                    (-35.4, -31.8),
                    (-35.0, -33.4),
                    (-30.4, -31.4),
                ),
                degrade(-35, 0, -28, 0, clair, peau),
            )
            # Dos cambré
            torse = trace(
                (-17.0, -20.0),
                (-14.0, -25.0, -7.0, -23.0),
                (2.0, -20.4, 9.0, -24.4),
                (15.6, -26.0, 16.4, -19.4),
                (16.0, -12.6, 9.0, -11.6),
                (0, -12.4, -8.0, -11.6),
                (-17.4, -11.4, -17.0, -20.0),
            )
            remplir(torse, degrade(0, -25, 0, -11, "#D28450", clair, peau, ombre))
            for a, b, c, d, f, g in (
                (4.4, -19.6, 6.6, -16.4, 5.4, -13.2),
                (1.4, -19.4, 3.4, -16.6, 2.4, -13.4),
            ):
                courbe(a, b, c, d, f, g, rgba(ombre, 130), 0.4)
            # Jupe de raphia
            for l, g, a1, a2 in ((13.0, 1, 128, 84), (11.0, 2, 138, 92)):
                raphia(-17.4, -21.0, -7.0, -12.6, l, a1, a2, 34, g)
            raphia(-15.4, -23.4, -8.0, -22.4, 7.4, 205, 160, 16, 3)
            trait(
                trace((-16.8, -22.0), (-10.0, -20.6, -7.0, -12.0), ferme=False),
                "#C2283E",
                1.5,
            )
            trait(
                trace((-16.4, -22.6), (-9.4, -21.2, -6.2, -12.0), ferme=False),
                "#FFFBEE",
                0.44,
            )
            # Bras d'appui, brassard et grelots
            membre(
                [(9.6, -18.4), (6.0, -10.0), (9.4, -1.6)],
                (4.0, 2.9, 1.6),
                degrade(4, 0, 12, 0, "#D28450", clair, peau),
            )
            remplir(
                trace((7.8, -2.2), (11.0, -2.4), (13.8, -0.6), (13.4, 0.7), (7.6, 0.7)),
                clair,
            )
            for k in range(3):
                ligne(11.0 + 0.9 * k, -0.6, 11.6 + 0.9 * k, 0.6, peau, 0.24)
            raphia(4.0, -13.4, 9.6, -12.4, 4.8, 112, 70, 12, 4)
            ligne(3.8, -13.6, 9.8, -12.6, "#C2283E", 1.0)
            for k in range(5):
                ovale(
                    -27.4 - 0.75 * k + 1.6, -23.9 - 1.0 * k + 0.6, 0.74, 0.74, "#FFD23E"
                )

    def masque_taureau(x, y, e, angle):
        """Tête de taureau en bois peint, vraies cornes et oreilles de cuir."""
        bois, nuit, rouge, blanc = "#5E2E2A", "#24141E", "#D2283A", "#FFFBEE"
        with repere(x, y, e, angle):
            raphia(-7.0, -5.4, -4.4, 8.0, 7.0, 168, 128, 22, 7)
            raphia(7.0, -5.4, 4.4, 8.0, 6.0, 12, 52, 20, 8)
            for s in (-1, 1):  # cornes
                axe = lisser(
                    [
                        (4.0 * s, -8.4),
                        (10.4 * s, -10.0),
                        (14.0 * s, -15.6),
                        (11.6 * s, -23.0),
                    ],
                    9,
                )
                remplir(
                    ruban(axe, (2.5, 2.3, 1.7, 0.2)),
                    degrade(0, -23, 0, -8, "#3E2430", "#C29A72", "#FFF2D2"),
                )
                for k in (3, 6, 9, 12):
                    remplir(
                        ruban(axe[k : k + 2], (2.3 - 0.03 * k, 2.3 - 0.03 * k), -1, 1),
                        rgba("#8E5E4E", 90),
                    )
                with repere(6.0 * s, -4.4, 1, 18, s):  # oreilles
                    remplir(
                        trace((0, -1.6), (4.6, -4.0, 8.4, 0.4), (4.4, 2.6, 0, 1.6)),
                        degrade(0, 0, 8, 0, nuit, "#8E4E3E"),
                    )
                    remplir(
                        trace((1.2, -0.5), (4.6, -2.0, 7.0, 0.3), (4.2, 1.4, 1.2, 0.7)),
                        "#E28E6E",
                    )
            tete = trace(
                (0, -11.0),
                (6.0, -11.2, 7.0, -6.0),
                (7.6, -1.6, 5.4, 2.6),
                (4.6, 5.4, 6.0, 8.0),
                (7.2, 12.4, 3.4, 14.0),
                (0, 14.8, -3.4, 14.0),
                (-7.2, 12.4, -6.0, 8.0),
                (-4.6, 5.4, -5.4, 2.6),
                (-7.6, -1.6, -7.0, -6.0),
                (-6.0, -11.2, 0, -11.0),
            )
            remplir(tete, degrade(-7, 0, 7, 0, "#8E4A36", bois, nuit))
            with decoupe(tete):
                remplir(
                    trace((-4.6, -11.6), (4.6, -11.6), (0, -1.6)), blanc
                )  # triangle du front
                remplir(trace((-3.0, -11.6), (3.0, -11.6), (0, -5.0)), rouge)
                remplir(rect(-9, 3.4, 18, 1.0), blanc)
                remplir(rect(-9, 4.6, 18, 1.5), rouge)
                remplir(rect(-9, 6.3, 18, 0.7), blanc)
                for px, py in (
                    (-3.6, 1.6),
                    (-1.8, 1.1),
                    (0, 0.9),
                    (1.8, 1.1),
                    (3.6, 1.6),
                    (0, -7.4),
                    (-1.1, -9.6),
                    (1.1, -9.6),
                ):
                    ovale(px, py, 0.5, 0.5, blanc)
                halo(-3.4, 9.0, 3.4, 3.0, "#D2825E", 120)
            for s in (-1, 1):
                ovale(3.9 * s, -3.4, 2.7, 2.7, rouge)
                ovale(3.9 * s, -3.4, 2.15, 2.15, blanc)
                ovale(3.9 * s + 0.3, -3.2, 1.2, 1.25, "#140A10")
                ovale(3.9 * s - 0.1, -3.8, 0.42, 0.42, "#FFFFFF")
                ovale(2.6 * s, 9.4, 1.2, 0.95, "#140A10")
            trait(
                trace((-3.6, 12.2), (0, 13.6, 3.6, 12.2), ferme=False), "#140A10", 0.6
            )
            # Corde passée dans les naseaux
            trait(trace((-2.6, 9.6), (0, 11.8, 2.6, 9.6), ferme=False), "#FFE2A2", 0.95)
            corde = lisser(
                [(2.6, 9.6), (6.0, 13.4), (10.0, 9.8), (13.4, 13.4), (16.4, 10.6)], 10
            )
            trait(trace(*corde, ferme=False), "#8E5A2E", 1.15)
            trait(trace(*corde, ferme=False), "#FFE2A2", 0.7)
            for k in range(4):
                ligne(16.4, 10.6, 17.6 + 0.4 * k, 8.6 + 0.9 * k, "#FFE2A2", 0.3)

    def poussiere(points):
        alea = random.Random(6)
        for x, y, r in points:
            for _ in range(nombre(9)):
                q = r * alea.uniform(0.3, 0.8)
                halo(
                    x + alea.uniform(-r, r),
                    y - alea.uniform(0, 0.7 * r),
                    1.5 * q,
                    q,
                    "#FFE2AE",
                    190,
                )

    # 1.5 -- Anacardier et frise -----------------------------------------------

    def noix_de_cajou(x, y, e, c1, c2, angle):
        """Pomme de cajou et sa noix, pendue dessous."""
        with repere(x, y, e, angle):
            ligne(0, -3.4, 0, 0.4, "#6E3A2A", 0.6)
            coque = trace(
                (-0.6, 9.4),
                (-2.6, 10.2, -2.2, 12.6),
                (-1.6, 15.4, 1.2, 15.2),
                (3.4, 14.8, 2.8, 13.2),
                (1.0, 13.0, 0.9, 11.6),
                (1.2, 10.0, 0.8, 9.4),
            )
            remplir(coque, degrade(-3, 0, 3, 0, "#B2A27E", "#7E7E5A", "#4E4E42"))
            courbe(-1.6, 11.4, -1.5, 13.4, 0.2, 14.2, rgba("#FFFFFF", 150), 0.3)
            pomme = trace(
                (0, 0),
                (3.0, -0.2, 3.2, 3.0),
                (3.4, 5.6, 4.2, 7.4),
                (4.0, 10.2, 0, 10.2),
                (-4.0, 10.2, -4.2, 7.4),
                (-3.4, 5.6, -3.2, 3.0),
                (-3.0, -0.2, 0, 0),
            )
            remplir(pomme, degrade(-4, 0, 4, 10, "#FFF29E", c1, c2))
            halo(-1.6, 5.0, 0.9, 3.0, "#FFFFFF", 170)

    def anacardier():
        alea = random.Random(52)
        branche(
            [(103, 13), (92, 6.6), (80, 5.0), (66, 7.4)],
            (1.8, 1.3, 0.9, 0.3),
            "#4E1E2E",
            "#7E3E3A",
            "#C2704E",
            4,
        )
        branche(
            [(88, 6.0), (82, 11.0), (77.4, 12.0)],
            (0.8, 0.5, 0.2),
            "#4E1E2E",
            "#7E3E3A",
            "#C2704E",
            5,
        )
        for x, y, a, l in (
            (66, 7.4, 172, 7.6),
            (68, 7.0, 214, 7.0),
            (71, 6.4, -60, 6.6),
            (76, 5.4, -118, 6.6),
            (81, 5.0, -70, 7.0),
            (86, 5.4, -104, 6.4),
            (92, 6.6, -62, 7.0),
            (97, 9.4, -30, 6.4),
            (77.4, 12.0, 150, 6.8),
            (78, 12, 96, 6.0),
            (95, 8.4, 74, 7.0),
            (71.6, 6.6, 118, 6.4),
            (85, 9.0, 60, 6.4),
        ):
            feuille(
                x,
                y,
                a,
                l,
                0.27 * l,
                alea.choice(("#1E7E4E", "#2EA25A", "#5EBE4E")),
                "#C2F28E",
            )
        noix_de_cajou(68.6, 9.4, 0.84, "#FFC22E", "#F27E1E", 6)
        noix_de_cajou(80.2, 13.6, 0.92, "#FF7E3E", "#D21E3A", -4)
        noix_de_cajou(92.4, 10.0, 0.96, "#FFC22E", "#F2701E", 4)

    def frise():
        """Tortues vertes de Poilão, entre des dents rouges et blanches."""
        remplir(rect(-1, 93.2, 102, 8), "#24141E")
        for k in range(52):
            x = -1 + 2.0 * k
            remplir(
                trace((x, 93.2), (x + 2.0, 93.2), (x + 1.0, 94.6)),
                ("#D2283A", "#FFFBEE")[k % 2],
            )
            remplir(
                trace((x, 100.2), (x + 2.0, 100.2), (x + 1.0, 98.9)),
                ("#FFFBEE", "#D2283A")[k % 2],
            )
        for k in range(9):
            x, y = 5.5 + 11.2 * k, 96.8
            for px, py, a in (
                (1.0, -1.0, -50),
                (1.0, 1.0, 50),
                (-1.4, -0.8, -140),
                (-1.4, 0.8, 140),
            ):
                t = math.radians(a)
                remplir(
                    ruban(
                        [
                            (x + px, y + py),
                            (x + px + 1.5 * math.cos(t), y + py + 1.0 * math.sin(t)),
                        ],
                        (0.55, 0.2),
                    ),
                    "#FFC23E",
                )
            ovale(x + 2.7, y, 0.8, 0.62, "#FFC23E")
            ovale(x, y, 2.1, 1.5, "#2EA25A")
            ovale(x, y, 1.0, 0.7, "#FFC23E")
            ovale(x + 5.6, y, 0.6, 0.6, "#FFFBEE")

    def drapeau():
        """Bande rouge à l'étoile noire, jaune et vert."""
        l, h = 22.0, 11.0
        with cadre_drapeau(l, h):
            remplir(rect(0, 0, l, h / 2), "#FCD116")
            remplir(rect(0, h / 2, l, h / 2), "#009E49")
            remplir(rect(0, 0, l / 3, h), "#CE1126")
            remplir(etoile(l / 6, 0.505 * h, 0.16 * h), "#000000")

    # 1.6 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        archipel()
        pirogue(17.0, 57.4, 0.74)
        plage()
        case_peinte(89.6, 73.0, 1.0)
        pretendant(92.6, 84.6, 0.82)
        pretendante(72.0, 85.4, 0.82)
        for x, y, r, a in (
            (82.6, 61.4, 2.0, -12),
            (86.0, 56.8, 1.3, 14),
            (79.6, 56.4, 1.0, -20),
        ):
            coeur(x, y, r, a)
        poussiere(((12, 90, 4), (24, 91, 5), (46, 91, 5)))
        danseur(33.4, 89.8, 0.9)
        masque_taureau(49.6, 70.0, 0.97, 6)
        poussiere(((9, 91.6, 4), (30, 92, 4), (52, 92, 4)))
        anacardier()
        assombrir_bords("#4E0E32", 100)
        frise()
        drapeau()
    finally:
        painter.restore()
