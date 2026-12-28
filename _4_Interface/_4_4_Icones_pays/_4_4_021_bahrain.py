################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.021 – Bahreïn                                                            #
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


def draw_bahrain_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    Deux trésors de Bahreïn sous la surface : les perles, qui ont fait sa fortune, et les dugongs, dont
    les plus grands troupeaux connus vivent autour des îles Hawar. Un pêcheur de perles, pince-nez et
    panier au poignet, découvre qu'une coquette s'est servie. Au-dessus, le boutre et les deux voiles
    du World Trade Center, reliées par trois éoliennes. Frise d'étoiles à huit branches et de perles.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (62.0, 7.0)
    SURFACE = 27.0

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

    # 1.2 -- Au-dessus : Manama et le boutre -----------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, SURFACE + 3),
            degrade(0, 0, 0, SURFACE, "#5EB2D2", "#FFE2AE", "#FFB67E"),
        )
        x, y = SOLEIL
        rayons(x, y, 20, 70, "#FFFFFF", 80)
        halo(x, y, 15, 13, "#FFF6C2", 245)
        ovale(x, y, 3.6, 3.6, "#FFFBE2")

    def eolienne(x, y, angle):
        ligne(x - 4.0, y, x + 4.0, y, "#5E7E9E", 0.7)
        for k in range(3):
            t = math.radians(angle + 120 * k)
            remplir(
                ruban(
                    [(x, y), (x + 1.9 * math.cos(t), y + 1.9 * math.sin(t))],
                    (0.34, 0.1),
                ),
                "#FFFFFF",
            )
        ovale(x, y, 0.42, 0.42, "#E2304E")

    def manama():
        ville = QPainterPath()
        alea = random.Random(973)
        for k in range(17):
            x = 55 + 2.8 * k
            h = alea.uniform(3, 9.4)
            ville.addRect(QRectF(x, SURFACE - h, alea.uniform(1.8, 3.0), h + 2))
        ville.setFillRule(Qt.FillRule.WindingFill)
        remplir(ville, "#D2A2A2")
        # Fort de Qal'at al-Bahreïn
        fort = trace(
            (49.6, 28),
            (50.2, 22.0),
            (53.0, 22.0),
            (53.2, 23.6),
            (57.6, 23.6),
            (57.8, 21.6),
            (61.0, 21.6),
            (61.2, 23.6),
            (65.4, 23.6),
            (65.6, 22.0),
            (68.2, 22.0),
            (69.0, 28),
        )
        remplir(fort, degrade(50, 0, 69, 0, "#F2CE96", "#C2926E"))
        for x in (51.4, 55.2, 59.2, 63.2, 66.8):
            remplir(rect(x, 24.6, 0.8, 1.6), "#8E5E52")
        # Les deux voiles du World Trade Center
        for y, a in ((21.0, 10), (15.8, 50), (10.6, 85)):
            eolienne(83.6, y, a)
        for s in (-1, 1):
            tour = trace(
                (83.6 + 3.2 * s, 28),
                (83.6 + 3.2 * s, 9),
                (83.6 + 3.0 * s, 1.6),
                (83.6 + 6.2 * s, 11, 83.6 + 10.4 * s, 28),
            )
            remplir(
                tour,
                degrade(
                    83.6 + 3 * s, 0, 83.6 + 9.4 * s, 0, "#3E7EAE", "#8ED2E6", "#FFFFFF"
                ),
            )
            with decoupe(tour):
                for k in range(13):
                    courbe(
                        83.6 + 2 * s,
                        4 + 2 * k,
                        83.6 + 7 * s,
                        4.6 + 2 * k,
                        83.6 + 12 * s,
                        6 + 2 * k,
                        rgba("#1E4E82", 130),
                        0.24,
                    )
            trait(
                trace(
                    (83.6 + 3.0 * s, 1.6),
                    (83.6 + 6.2 * s, 11, 83.6 + 10.4 * s, 28),
                    ferme=False,
                ),
                "#FFFFFF",
                0.7,
            )

    def boutre(x, y, e):
        """Sambouk des pêcheurs de perles, voile latine et avirons-potences."""
        with repere(x, y, e):
            ligne(0.4, -1, 1.6, -17.4, "#7E4E36", 0.7)
            voile = trace(
                (-9.0, -5.0),
                (-3.6, -15.6, 7.0, -20.6),
                (5.6, -11, 6.4, -3.2),
                (-1.6, -6.0, -9.0, -5.0),
            )
            remplir(voile, degrade(-9, 0, 7, 0, "#FFFFFF", "#FFF2DC", "#E2B696"))
            for k in range(3):
                courbe(
                    -6.0 + 2.6 * k,
                    -7.6 - 1.9 * k,
                    -2 + 2.6 * k,
                    -9.4 - 1.0 * k,
                    6.0,
                    -6.4 - 3.6 * k,
                    rgba("#B2826E", 130),
                    0.24,
                )
            ligne(-10.0, -4.2, 7.6, -21.4, "#8E5E42", 0.5)
            for px, c in (
                (-7.4, "#FFFFFF"),
                (-3.6, "#D2304E"),
                (3.4, "#FFFFFF"),
                (8.2, "#2E7EB2"),
            ):
                remplir(
                    trace(
                        (px - 1.0, -1.6),
                        (px - 0.8, -4.4),
                        (px + 0.8, -4.4),
                        (px + 1.0, -1.6),
                    ),
                    c,
                )
                ovale(px, -5.4, 0.9, 1.0, "#B27A56")
                remplir(
                    trace((px - 1.05, -5.4), (px, -7.6, px + 1.05, -5.4)), "#FFFFFF"
                )
            coque = trace(
                (-14.6, -5.2),
                (-10.4, -2.0, 0, -2.0),
                (9.4, -2.0, 13.6, -5.0),
                (13.6, -1.0),
                (11.0, 2.4, 8.6, 3.0),
                (-8.0, 3.0),
                (-12.6, 1.6, -14.6, -5.2),
            )
            remplir(coque, degrade(0, -5, 0, 3, "#C2824E", "#7E4A36"))
            trait(
                trace(
                    (-14.4, -4.6),
                    (-10.2, -1.2, 0, -1.2),
                    (9.4, -1.2, 13.5, -4.2),
                    ferme=False,
                ),
                "#FFE2A2",
                0.5,
            )
            for px in (-6.0, 1.0, 7.0):
                ligne(px, -1.6, px + 1.6, 2.6, "#5E3A32", 0.34)

    # 1.3 -- Sous la surface ---------------------------------------------------

    def eau():
        painter.fillRect(
            QRectF(-1, SURFACE, 102, 74),
            degrade(0, SURFACE, 0, 93, "#7EEADA", "#1EB6C6", "#0E7EAE", "#0E4E86"),
        )
        zone = rect(-1, SURFACE, 102, 74)
        with decoupe(zone):
            for x1, l1, x2, l2, a in (
                (50, 5, 14, 16, 60),
                (60, 5, 44, 17, 75),
                (69, 5, 76, 15, 60),
                (77, 4, 101, 13, 50),
                (38, 3, -8, 12, 46),
            ):
                remplir(
                    trace((x1, SURFACE), (x1 + l1, SURFACE), (x2 + l2, 94), (x2, 94)),
                    degrade(
                        0, SURFACE, 0, 92, rgba("#FFFFE2", 2 * a), rgba("#FFFFE2", 0)
                    ),
                )
        alea = random.Random(2)
        houle = [(-1, SURFACE)]
        for k in range(11):
            houle.append(
                (
                    -1 + 10.2 * k + 5.1,
                    SURFACE + (0.9 if k % 2 else -0.9),
                    -1 + 10.2 * (k + 1),
                    SURFACE,
                )
            )
        remplir(
            trace(*houle, (101, SURFACE + 2.2), (-1, SURFACE + 2.2)),
            rgba("#E2FFF6", 200),
        )
        trait(trace(*houle, ferme=False), "#FFFFFF", 0.7)
        for _ in range(nombre(46)):  # friselis vus d'en bas
            x, y = alea.uniform(0, 100), SURFACE + 2 + 5 * alea.random() ** 1.6
            l = alea.uniform(1.2, 4)
            courbe(x, y, x + l / 2, y + 0.5, x + l, y, rgba("#FFFFFF", 150), 0.34)

    def fond():
        alea = random.Random(1932)
        lointain = trace(
            (-1, 80),
            (14, 75, 30, 79),
            (52, 84, 70, 78),
            (88, 74, 101, 78),
            (101, 101),
            (-1, 101),
        )
        remplir(lointain, "#1E7EA2")
        sable = trace(
            (-1, 85), (20, 81.6, 44, 84.4), (72, 88, 101, 83), (101, 101), (-1, 101)
        )
        remplir(sable, degrade(0, 82, 0, 93, "#C2EAC6", "#A2C6A2", "#5E96A2"))
        with decoupe(sable):
            for k in range(6):
                courbe(
                    -1,
                    85 + 1.7 * k,
                    46,
                    83.6 + 2.0 * k,
                    101,
                    84.6 + 1.7 * k,
                    rgba("#4E8E96", 110),
                    0.4,
                )
        for x0, y0, n, h in (
            (60, 84.4, 15, 8),
            (78, 84.4, 16, 10),
            (94, 84.6, 12, 12),
            (4, 86, 13, 11),
            (46, 85.6, 9, 6),
        ):  # herbiers
            for k in range(n if detail else n // 2):
                x = x0 + alea.uniform(-5, 5)
                y = y0 + alea.uniform(0, 3)
                t = h * alea.uniform(0.6, 1.1)
                d = alea.uniform(0.8, 3.0)
                c = alea.choice(("#1E8E6E", "#4EBE7E", "#0E6E6E", "#8EDA8E"))
                remplir(
                    ruban(
                        lisser(
                            [(x, y), (x + 0.3 * d, y - 0.55 * t), (x + d, y - t)], 5
                        ),
                        (0.55, 0.5, 0.1),
                    ),
                    c,
                )

    def huitre(x, y, e, angle, perle=True):
        """Huître perlière entrouverte."""
        with repere(x, y, e, angle):
            ovale(0.6, 1.0, 6.2, 1.0, rgba("#1E4E6E", 130))
            haut = trace(
                (-5.4, -1.0),
                (-7.0, -6.4, -3.4, -8.4),
                (0.4, -10.6, 4.2, -8.0),
                (7.4, -5.4, 5.4, -1.0),
            )
            remplir(haut, "#6E5A72")
            remplir(
                trace(
                    (-4.6, -1.2),
                    (-5.8, -5.8, -2.8, -7.4),
                    (0.4, -9.2, 3.6, -7.0),
                    (6.2, -5.0, 4.6, -1.2),
                ),
                radial(-1, -5, 8, "#FFFFFF", "#F2D6EA", "#B2C6EA"),
            )
            remplir(
                trace(
                    (-6.4, -1.4),
                    (0, 0.8, 6.4, -1.4),
                    (5.0, 2.4, 0, 2.4),
                    (-5.0, 2.4, -6.4, -1.4),
                ),
                degrade(0, -1, 0, 2.4, "#A28AA2", "#5E4A66"),
            )
            ovale(0, -1.2, 5.4, 1.1, "#F2C2C6")
            for k in range(4):
                courbe(
                    -5.2 + 0.9 * k,
                    0.2 + 0.4 * k,
                    0,
                    1.6 + 0.3 * k,
                    5.2 - 0.9 * k,
                    0.2 + 0.4 * k,
                    rgba("#3E2E4E", 130),
                    0.24,
                )
            if perle:
                une_perle(0, -2.4, 1.9)

    def une_perle(x, y, r):
        ovale(
            x,
            y,
            r,
            r,
            radial(
                x - 0.3 * r,
                y - 0.36 * r,
                1.35 * r,
                "#FFFFFF",
                "#FFF6F2",
                "#E2CEE2",
                "#9EA6CE",
            ),
        )
        ovale(x - 0.34 * r, y - 0.38 * r, 0.26 * r, 0.22 * r, "#FFFFFF")

    def bulle(x, y, r):
        ovale(
            x,
            y,
            r,
            r,
            radial(
                x, y, r, rgba("#FFFFFF", 10), rgba("#D2FFFF", 60), rgba("#FFFFFF", 215)
            ),
        )
        ovale(x - 0.36 * r, y - 0.38 * r, 0.24 * r, 0.2 * r, "#FFFFFF")

    def poissons():
        for x, y, e, c in (
            (60, 38.6, 0.9, "#FFC93E"),
            (66.4, 36.4, 0.8, "#FFC93E"),
            (72.0, 38.4, 0.9, "#FFC93E"),
            (66.0, 41.0, 0.7, "#FFC93E"),
            (9.0, 73.0, 0.9, "#FF8E5E"),
            (15.6, 75.4, 0.7, "#FF8E5E"),
        ):
            with repere(x, y, e, -6):
                remplir(trace((2.0, 0), (4.0, -1.5), (3.6, 0), (4.0, 1.5)), c)
                corps = trace((-2.6, 0), (0, -2.2, 2.4, 0), (0, 2.2, -2.6, 0))
                remplir(corps, degrade(0, -1.4, 0, 1.2, c, "#FFFFFF"))
                ovale(-1.4, -0.2, 0.34, 0.34, "#1A1830")

    # 1.4 -- La coquette et le plongeur ----------------------------------------

    def dugong(x, y, e):
        """Dugong paré de trois rangs de perles."""
        gris, clair, ombre = "#A89EAE", "#F2DED2", "#6A6A92"
        with repere(x, y, e, 0, -1):
            # Nageoire caudale en croissant
            queue = trace(
                (-17.4, -1.0),
                (-23.0, -4.4, -29.4, -10.6),
                (-32.4, -5.4, -28.0, -0.2),
                (-31.6, 5.6, -27.6, 11.6),
                (-21.6, 7.0, -17.0, 3.0),
            )
            remplir(queue, degrade(-30, -8, -17, 8, "#8E86A6", ombre))
            for k in range(4):
                courbe(
                    -19.6,
                    0.4 + 0.3 * k,
                    -23.6,
                    -1.4 + 1.5 * k,
                    -28.4,
                    -5.4 + 3.8 * k,
                    rgba("#4E4E7A", 110),
                    0.34,
                )
            # Nageoire du fond
            remplir(
                trace(
                    (9.6, 5.0),
                    (8.0, 11.0, 2.6, 15.4),
                    (1.6, 17.6, 4.8, 16.8),
                    (12.0, 14.0, 14.6, 5.6),
                ),
                ombre,
            )
            contour = [
                (20.6, -20.8),
                (25.4, -19.4),
                (29.0, -15.6),
                (31.2, -11.0),
                (31.2, -6.6),
                (27.6, -4.8),
                (23.0, -5.2),
                (19.8, -2.0),
                (15.6, 4.4),
                (7.6, 9.4),
                (-3.0, 9.6),
                (-12.0, 6.2),
                (-18.6, 2.8),
                (-18.6, -0.8),
                (-11.0, -5.6),
                (-1.0, -11.8),
                (8.0, -16.6),
                (14.4, -20.0),
            ]
            corps = trace(*lisser([*contour, contour[0]], 8))
            remplir(corps, degrade(4, -18, 0, 10, "#D2C6CE", gris, "#8A84A6", ombre))
            with decoupe(corps):
                halo(4, 9.0, 18, 5.4, clair, 190)
                for x1, y1, cx, cy, x2, y2 in (
                    (5.4, -16, 3.6, -9, 5.0, -3),
                    (-2.0, -12, -3.8, -5, -2.6, 0),
                    (-8.6, -7.6, -10, -2, -9.0, 3),
                    (12.6, 3.0, 14.4, 6.0, 12.6, 9.0),
                ):
                    courbe(x1, y1, cx, cy, x2, y2, rgba("#5E5A86", 110), 0.5)
                # Mufle rabattu
                halo(29.6, -7.6, 4.4, 4.6, "#F2C2B6", 200)
            # Visage
            for px, py in ((29.4, -13.6), (30.6, -12.4)):
                ovale(px, py, 0.5, 0.3, "#4E3E5E")
            for px, py in ((28.0, -8.2), (29.6, -8.6), (28.4, -6.4), (30.2, -6.6)):
                ovale(px, py, 0.26, 0.26, "#8E6272")
            courbe(23.4, -7.4, 25.4, -5.2, 28.6, -5.6, "#5E2E4E", 0.6)
            ovale(22.4, -9.8, 2.0, 1.2, rgba("#F27E8E", 130))
            ovale(24.0, -14.4, 1.9, 2.0, "#FFFFFF")
            ovale(24.6, -14.0, 1.15, 1.35, "#1A1428")
            ovale(25.0, -14.6, 0.4, 0.4, "#FFFFFF")
            paupiere = trace(
                (21.8, -14.6),
                (22.2, -17.0, 24.2, -16.8),
                (26.0, -16.4, 26.0, -14.4),
                (24.0, -15.6, 21.8, -14.6),
            )
            remplir(paupiere, "#7E6AA8")
            for px, py, dx, dy in (
                (22.2, -15.8, -1.5, -1.3),
                (23.2, -16.7, -0.9, -1.8),
                (24.5, -16.8, 0.2, -1.9),
                (25.6, -16.1, 1.2, -1.6),
            ):
                ligne(px, py, px + dx, py + dy, "#1A1428", 0.4)
            # Collier
            with decoupe(corps):
                for dx, r in ((0, 0.92), (-2.2, 1.0), (-4.6, 1.08)):
                    rang = lisser(
                        [
                            (17.0 + dx, -22.6),
                            (13.6 + 0.9 * dx, -12.4),
                            (15.4 + 0.7 * dx, -3.6 - 0.1 * dx),
                            (22.6 + 0.3 * dx, -1.0 - 0.7 * dx),
                        ],
                        40,
                    )
                    reste = 0.0
                    for (x1, y1), (x2, y2) in zip(rang, rang[1:]):  # perles jointives
                        reste -= math.hypot(x2 - x1, y2 - y1)
                        if reste <= 0:
                            une_perle(x2, y2, r)
                            reste += 1.86 * r
            une_perle(16.6, 1.6, 2.5)
            remplir(etoile(16.6, -1.2, 1.1, 0.5, 6), "#FFC93E")
            # Nageoire proche, posée sur le collier
            bras = trace(
                (5.6, 1.6),
                (8.6, -1.4, 12.4, 0.6),
                (17.6, 4.6, 22.6, 1.6),
                (25.4, 0.8, 24.6, 3.4),
                (20.4, 10.4, 12.0, 9.2),
                (5.4, 8.0, 5.6, 1.6),
            )
            remplir(bras, degrade(6, 0, 24, 6, "#C2B6C6", gris, ombre))
            courbe(7.0, 2.6, 11.0, 0.8, 16.0, 4.0, rgba("#FFFFFF", 150), 0.44)

    def membre(points, largeurs, couleur):
        """Bras ou jambe, articulation arrondie."""
        p = ruban(lisser(points, 8), largeurs)
        p.addEllipse(QPointF(*points[0]), largeurs[0], largeurs[0])
        p.setFillRule(Qt.FillRule.WindingFill)
        remplir(p, couleur)

    def plongeur(x, y, e, angle):
        """Pêcheur de perles, pince au nez, panier de corde au bras."""
        peau, ombre, clair = "#B2744E", "#7A4640", "#DCA276"
        with repere(x, y, e, angle):
            membre([(-0.6, -1.4), (-9.0, -4.6), (-17.0, -2.6)], (2.9, 2.2, 1.3), ombre)
            remplir(
                trace(
                    (-16.4, -4.0),
                    (-21.0, -5.6, -23.6, -3.4),
                    (-20.4, -1.6, -16.4, -1.4),
                ),
                ombre,
            )
            membre(
                [(-0.6, 1.2), (-8.6, 4.4), (-17.0, 2.0)],
                (3.0, 2.3, 1.4),
                degrade(0, -1, 0, 6, peau, ombre),
            )
            remplir(
                trace((-16.4, 0.6), (-21.0, 0.2, -23.4, 3.0), (-20.0, 4.0, -16.4, 3.4)),
                peau,
            )
            membre([(10.6, -3.4), (17.0, -9.0), (21.4, -14.6)], (2.0, 1.6, 1.0), ombre)
            for a in (-100, -66, -34, 0):
                t = math.radians(a)
                ligne(
                    21.6,
                    -15.0,
                    21.6 + 2.6 * math.cos(t),
                    -15.0 + 2.6 * math.sin(t),
                    ombre,
                    0.8,
                )
            torse = trace(
                (-2.0, -4.0),
                (5.0, -5.2, 11.0, -5.4),
                (14.6, -4.4, 14.0, -0.6),
                (12.6, 3.0, 7.0, 3.6),
                (2.0, 4.4, -2.0, 4.2),
            )
            remplir(torse, degrade(0, -5, 0, 4, clair, peau, ombre))
            remplir(
                trace(
                    (-6.4, -4.2),
                    (-3.0, -4.8, 1.0, -4.6),
                    (1.6, 0, 1.0, 4.6),
                    (-3.0, 5.6, -7.2, 5.8),
                    (-7.6, 2.6, -5.0, 0.4),
                    (-7.6, -2.0, -6.4, -4.2),
                ),
                degrade(0, -5, 0, 5, "#FFFFFF", "#D2DCF2", "#8E9EC6"),
            )
            ligne(0.8, -4.4, 0.8, 4.4, "#D2304E", 0.9)
            remplir(rect(11.0, -7.4, 3.2, 3.0), ombre)
            # Foulard à damier, qui flotte
            remplir(
                trace(
                    (13.2, -10.4),
                    (6.6, -12.4, 2.4, -10.0),
                    (0.4, -9.0, -1.6, -10.6),
                    (1.0, -7.0, 5.0, -7.6),
                    (9.0, -7.6, 12.6, -7.4),
                ),
                degrade(0, 0, 13, 0, "#D2DCF2", "#FFFFFF"),
            )
            for k in range(5):
                ligne(1.0 + 2.2 * k, -10.2, 1.8 + 2.2 * k, -8.0, "#D2304E", 0.44)
            ovale(16.4, -8.6, 4.2, 4.4, degrade(12, 0, 21, 0, ombre, peau, clair))
            turban = trace(
                (12.0, -8.6),
                (11.4, -14.4, 17.0, -14.0),
                (21.0, -13.6, 20.8, -10.4),
                (16.6, -12.2, 12.0, -8.6),
            )
            remplir(turban, "#FFFFFF")
            with decoupe(turban):
                for k in range(6):
                    ligne(10.6 + 1.9 * k, -15, 13.6 + 1.9 * k, -8, "#D2304E", 0.4)
                    ligne(10.6 + 1.9 * k, -8, 13.6 + 1.9 * k, -15, "#D2304E", 0.4)
            for px in (16.4, 19.4):
                ovale(px, -9.4, 1.3, 1.5, "#FFFFFF")
                ovale(px + 0.4, -9.2, 0.62, 0.78, "#1A1018")
            remplir(trace((18.0, -8.6), (20.4, -7.2, 18.6, -6.4), (17.4, -6.6)), clair)
            ligne(17.2, -7.7, 19.8, -7.0, "#FFF2D2", 0.8)  # pince-nez
            ovale(17.8, -5.4, 0.9, 1.0, "#5E1A26")
            # Bras tendu vers le collier
            membre(
                [(11.6, -0.8), (18.0, 4.0), (26.0, 1.4)],
                (2.2, 1.8, 1.1),
                degrade(11, 0, 26, 0, peau, clair),
            )
            ovale(26.6, 1.2, 1.5, 1.3, clair)
            ligne(26.6, 0.8, 30.6, -0.8, clair, 0.95)
            # Panier à huîtres, presque vide
            courbe(17.6, 4.6, 14.6, 7.0, 15.0, 10.0, "#E2C28E", 0.4)
            courbe(17.6, 4.6, 20.6, 7.0, 21.0, 10.0, "#E2C28E", 0.4)
            filet = trace(
                (13.4, 10.0), (12.6, 17.6, 18.0, 17.6), (23.4, 17.6, 22.6, 10.0)
            )
            remplir(filet, rgba("#5E4A4E", 90))
            with decoupe(filet):
                huitre(18.4, 15.6, 0.56, 16, False)
                mailles = QPainterPath()
                for k in range(9):
                    mailles.moveTo(8 + 2 * k, 9)
                    mailles.lineTo(16 + 2 * k, 18)
                    mailles.moveTo(16 + 2 * k, 9)
                    mailles.lineTo(8 + 2 * k, 18)
                trait(mailles, "#E2C28E", 0.34)
            trait(filet, "#E2C28E", 0.5)
            ovale(18.0, 10.0, 4.6, 0.9, rgba("#5E4A4E", 110))
            trait(cercle(18.0, 10.0, 4.6, 0.9), "#C2925E", 0.7)

    def cercle(x, y, rx, ry):
        p = QPainterPath()
        p.addEllipse(QPointF(x, y), rx, ry)
        return p

    # 1.5 -- Frise et drapeau --------------------------------------------------

    def frise():
        """Étoiles à huit branches et perles."""
        remplir(rect(-1, 92.9, 102, 8), degrade(0, 93, 0, 100, "#D2283E", "#9E1636"))
        c = 100 / 12
        for k in range(13):
            x = c * k
            for a in (0, 45):
                with repere(x, 96.5, 1, a):
                    trait(rect(-2.1, -2.1, 4.2, 4.2), "#FFF2DC", 0.44)
            remplir(etoile(x, 96.5, 1.7, 0.6, 8), "#FFC97E")
            une_perle(x + c / 2, 96.5, 1.35)
            for y in (93.9, 99.1):
                remplir(
                    trace(
                        (x + c / 2 - 1.0, y),
                        (x + c / 2, y - 0.6),
                        (x + c / 2 + 1.0, y),
                        (x + c / 2, y + 0.6),
                    ),
                    "#FFF2DC",
                )
        ligne(-1, 92.9, 101, 92.9, "#FFF2DC", 0.5)

    def drapeau():
        l, h = 21.0, 12.6
        with cadre_drapeau(l, h):
            painter.fillRect(QRectF(0, 0, l, h), QColor("#DA291C"))
            dents = [(0, 0), (0.25 * l, 0)]
            for k in range(5):
                dents += [(0.4 * l, (k + 0.5) * h / 5), (0.25 * l, (k + 1) * h / 5)]
            remplir(trace(*dents, (0, h)), "#FFFFFF")

    # 1.6 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        manama()
        boutre(36.8, 26.6, 0.92)
        eau()
        fond()
        poissons()
        trait(trace((21.0, 57.0), (24.0, 42, 33.0, 28.0), ferme=False), "#F2DEB2", 0.5)
        dugong(72.8, 63.0, 0.84)
        plongeur(20.4, 57.4, 0.82, 4)
        huitre(39.0, 88.0, 0.86, -6)
        huitre(20.6, 89.6, 0.72, 8, False)
        huitre(54.6, 89.8, 0.62, 4, False)
        for x, y, r in (
            (36.0, 46.4, 1.3),
            (38.4, 42.0, 0.9),
            (35.4, 39.4, 1.7),
            (39.6, 36.6, 0.7),
            (37.0, 34.0, 1.0),
            (45.0, 47.4, 0.7),
            (46.0, 43.4, 0.5),
            (93.0, 44.0, 0.8),
            (90.6, 40.0, 0.5),
        ):
            bulle(x, y, r)
        assombrir_bords("#0E2E5E", 70)
        frise()
        drapeau()
    finally:
        painter.restore()
