################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.158 – Nauru                                                              #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


import math
import random

from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import (
    QBrush,
    QColor,
    QLinearGradient,
    QPainter,
    QPainterPath,
    QPen,
    QRadialGradient,
)

# 1 -- Fonction de création du dessin ------------------------------------------


def draw_nauru_icon(
    painter: QPainter,
    centre: QPointF,
    taille: float,
    avec_ciel: bool = True,
):
    """
    Dessine une illustration de Nauru dans une zone locale de 100 x 100.

    Pinacles de calcaire corallien dans la mer au couchant (sujet principal),
    pointe boisée, frégates et drapeau. Sous 96 px, les détails trop fins sont omis.
    avec_ciel=False conserve la transparence du ciel.
    """

    detail = taille >= 96

    # 1.1 -- Outils ------------------------------------------------------------

    def poly(*points):
        path = QPainterPath(QPointF(*points[0]))
        for p in points[1:]:
            path.lineTo(*p)
        path.closeSubpath()
        return path

    def courbe(depart, *segments, ferme=True):
        path = QPainterPath(QPointF(*depart))
        for s in segments:
            path.cubicTo(*s)
        if ferme:
            path.closeSubpath()
        return path

    def degrade(y1, y2, *couleurs):
        g = QLinearGradient(0, y1, 0, y2)
        for i, c in enumerate(couleurs):
            g.setColorAt(i / (len(couleurs) - 1), QColor(c))
        return g

    def remplir(path, couleur):
        painter.fillPath(
            path, QBrush(QColor(couleur) if isinstance(couleur, str) else couleur)
        )

    def trait(path, couleur, epaisseur):
        pen = QPen(QColor(couleur), epaisseur)
        pen.setCapStyle(Qt.PenCapStyle.RoundCap)
        pen.setJoinStyle(Qt.PenJoinStyle.RoundJoin)
        painter.strokePath(path, pen)

    def ligne(x1, y1, x2, y2, couleur, epaisseur):
        path = QPainterPath(QPointF(x1, y1))
        path.lineTo(x2, y2)
        trait(path, couleur, epaisseur)

    def disque(x, y, r, couleur):
        path = QPainterPath()
        path.addEllipse(QPointF(x, y), r, r)
        remplir(path, couleur)

    # 1.2 -- Ciel au couchant --------------------------------------------------

    soleil_x, horizon = 60, 45

    def halo(x, y, r, couleur):
        g = QRadialGradient(QPointF(x, y), r)
        g.setColorAt(0, couleur)
        bord = QColor(couleur)
        bord.setAlpha(0)
        g.setColorAt(1, bord)
        disque(x, y, r, g)

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, horizon),
            degrade(0, horizon, "#25245C", "#6B3F7E", "#D9607A", "#FF9D63", "#FFD58A"),
        )
        halo(soleil_x, 40, 34, QColor(255, 220, 140, 200))
        disque(soleil_x, 40, 8.5, "#FFF1C4")
        # Longs nuages effilés, éclairés par dessous
        for x, y, l, e, c in (
            (-8, 13, 58, 3.6, "#4A2F6B"),
            (48, 21, 62, 3.0, "#8E4375"),
            (4, 29, 44, 2.0, "#E8707A"),
            (54, 34, 40, 1.6, "#F58A6C"),
            (20, 39, 30, 1.1, "#FFAE6E"),
        ):
            remplir(
                courbe(
                    (x, y),
                    (x + l * 0.25, y - e, x + l * 0.6, y - e * 1.3, x + l, y),
                    (x + l * 0.65, y + e * 0.25, x + l * 0.3, y + e * 0.4, x, y),
                ),
                c,
            )

    # 1.3 -- Mer ---------------------------------------------------------------

    def mer():
        painter.fillRect(
            QRectF(0, horizon, 100, 100 - horizon),
            degrade(horizon, 100, "#F29A72", "#8D5F85", "#2C5B7C", "#0C3349"),
        )

    def reflet_soleil():
        alea = random.Random(7)
        y = horizon + 0.8
        while y < 96:
            etale = 3 + (y - horizon) * 0.32
            for _ in range(2 if detail else 1):
                x = soleil_x + alea.uniform(-etale, etale)
                l = alea.uniform(1.5, 3 + (y - horizon) * 0.14)
                ligne(
                    x - l / 2,
                    y,
                    x + l / 2,
                    y,
                    QColor(255, 222, 150, int(230 - (y - horizon) * 2.8)),
                    0.45 + (y - horizon) * 0.012,
                )
            y += 1.3 + (y - horizon) * 0.05

    # 1.4 -- Pinacles ----------------------------------------------------------

    def silhouette(x, pied, l, h, graine):
        """Roc érodé : base creusée par les vagues, sommet en dents irrégulières."""
        alea = random.Random(graine)

        def j(v, a=0.07):
            return v + alea.uniform(-a, a)

        profil = [
            (-0.36, 0),
            (-0.30, 0.10),
            (-0.50, 0.22),
            (-0.42, 0.42),
            (j(-0.30), j(0.55)),
            (j(-0.32), j(0.72)),
            (j(-0.19), j(0.84)),
            (j(-0.08), j(0.66)),
            (j(0.03), j(0.99, 0.05)),
            (j(0.13), j(0.78)),
            (j(0.24), j(0.86)),
            (j(0.34), j(0.62)),
            (0.30, j(0.48)),
            (0.48, 0.26),
            (0.34, 0.11),
            (0.39, 0),
        ]
        if alea.random() < 0.5:
            profil = [(-dx, dy) for dx, dy in reversed(profil)]
        points = []
        for (ax, ay), (bx, by) in zip(profil, profil[1:]):
            points.append((ax, ay))
            for t in (0.33, 0.66):
                points.append(
                    (j(ax + (bx - ax) * t, 0.035), j(ay + (by - ay) * t, 0.025))
                )
        points.append(profil[-1])
        return poly(*((x + dx * l, pied - dy * h) for dx, dy in points))

    def pinacle(x, pied, l, h, graine, brume=0.0):
        roc = silhouette(x, pied, l, h, graine)

        def teinte(c):
            """Perspective atmosphérique : les rocs lointains se fondent dans le ciel."""
            a, b = QColor(c), QColor("#C9758A")
            return QColor(
                *(
                    int(u + (v - u) * brume)
                    for u, v in (
                        (a.red(), b.red()),
                        (a.green(), b.green()),
                        (a.blue(), b.blue()),
                    )
                )
            )

        # Reflet : la silhouette retournée sous la ligne d'eau
        miroir = QPainterPath()
        for n, p in enumerate(roc.toFillPolygon()):
            q = QPointF(p.x(), pied + (pied - p.y()) * 0.55)
            miroir.moveTo(q) if n == 0 else miroir.lineTo(q)
        remplir(miroir, QColor(14, 26, 48, int(125 * (1 - brume))))

        remplir(roc, degrade(pied - h, pied, teinte("#4D3D55"), teinte("#17182B")))

        sens = 1 if soleil_x > x else -1
        painter.save()
        painter.setClipPath(roc, Qt.ClipOperation.IntersectClip)
        # Pans éclairés puis liseré de contre-jour, du côté du soleil
        remplir(
            roc.subtracted(roc.translated(-sens * l * 0.24, h * 0.07)),
            teinte("#9A5563"),
        )
        remplir(
            roc.subtracted(roc.translated(-sens * l * 0.07, h * 0.025)),
            teinte("#FFB478"),
        )
        if detail and brume < 0.2:
            alea = random.Random(graine + 99)
            # Cassures anguleuses du calcaire
            for _ in range(int(l * h / 18)):
                px = x + alea.uniform(-0.38, 0.38) * l
                py = pied - alea.uniform(0.12, 0.85) * h
                r = alea.uniform(0.5, 1.5)
                remplir(
                    poly(
                        (px - r, py + r * 0.3),
                        (px - r * 0.1, py - r * 0.7),
                        (px + r * 0.8, py - r * 0.1),
                        (px + r * 0.1, py + r),
                    ),
                    QColor(12, 12, 28, 80),
                )
                ligne(
                    px - r,
                    py + r * 0.5,
                    px + r * 0.1,
                    py + r * 1.15,
                    QColor(255, 175, 130, 55),
                    0.3,
                )
            for dx in (-0.14, 0.12):
                ligne(
                    x + dx * l,
                    pied - h * 0.62,
                    x + (dx + 0.05) * l,
                    pied - h * 0.28,
                    QColor(10, 10, 24, 120),
                    0.5,
                )
        # Bande sombre mouillée par la marée
        painter.fillRect(
            QRectF(x - l, pied - h * 0.11, 2 * l, h * 0.11), QColor(8, 16, 30, 170)
        )
        painter.restore()

        # Clapot au pied du roc
        for k, (decal, long) in enumerate(((0.2, 0.62), (1.9, 0.40), (3.8, 0.24))):
            if k and (brume > 0.2 or not detail):
                break
            onde = QPainterPath(QPointF(x - l * long, pied + decal - 0.3))
            onde.quadTo(
                QPointF(x, pied + decal + 1.3),
                QPointF(x + l * long * 0.85, pied + decal - 0.2),
            )
            trait(
                onde,
                QColor(255, 226, 205, 165 - k * 50 - int(90 * brume)),
                0.55 - k * 0.12,
            )

    def champ_de_pinacles():
        # Lointain : petits rocs serrés et brumeux
        alea = random.Random(3)
        for i, x in enumerate((19, 25, 29, 36, 41, 71, 76, 80, 87, 91, 97)):
            pinacle(
                x,
                horizon + 3 + alea.uniform(0, 3),
                alea.uniform(3, 6),
                alea.uniform(3.5, 8),
                20 + i,
                0.55,
            )
        # Plan moyen
        for p in (
            (33, 60, 10, 13, 5, 0.25),
            (43, 58, 6, 8, 8, 0.3),
            (84, 61, 13, 20, 11, 0.18),
            (95, 58, 8, 10, 4, 0.25),
        ):
            pinacle(*p)
        reflet_soleil()
        # Premier plan : quelques masses fortes, de tailles très différentes
        for p in (
            (14, 77, 24, 32, 12),
            (30, 79, 11, 13, 31),
            (80, 82, 25, 40, 2),
            (66, 80, 10, 14, 17),
            (47, 91, 17, 15, 23),
        ):
            pinacle(*p)

    # 1.5 -- Pointe boisée -----------------------------------------------------

    def palme(cx, cy, fx, fy, couleur):
        """Feuille dentelée suivant une courbe de la cime (cx, cy) à la pointe."""
        nervure = QPainterPath(QPointF(cx, cy))
        nervure.quadTo(QPointF((cx + fx) / 2, min(cy, fy) - 6), QPointF(fx, fy))
        n = 10
        haut, bas = [], []
        for i in range(n + 1):
            t = i / n
            p = nervure.pointAtPercent(t)
            e = 3.2 * math.sin(math.pi * min(0.95, t * 0.85 + 0.08))
            dent = 1 if i % 2 else 0.35
            haut.append((p.x(), p.y() - e * 0.25))
            bas.append((p.x(), p.y() + e * dent))
        remplir(poly(*haut, *reversed(bas)), couleur)

    def pointe_boisee():
        remplir(
            courbe(
                (-2, 47),
                (-2, 33, 6, 35, 9, 37),
                (13, 33, 18, 40, 19, 42),
                (23, 41, 27, 46, 30, 47),
            ),
            "#241B38",
        )
        for x, pied, cx, cy, ech in ((7, 40, 10, 17, 1.0), (15, 42, 21, 27, 0.7)):
            trait(
                courbe((x, pied), (x, pied - 8, cx - 3, cy + 8, cx, cy), ferme=False),
                "#1B1430",
                1.7 * ech,
            )
            for dx, dy in (
                (-14, 5),
                (-11, -5),
                (-1, -10),
                (10, -6),
                (13, 4),
                (5, 9),
                (-7, 10),
            ):
                palme(cx, cy, cx + dx * ech, cy + dy * ech, "#1B1430")

    # 1.6 -- Frégates et drapeau -----------------------------------------------

    def fregate(x, y, e):
        pts = (
            (0, 0),
            (4, -3),
            (8, -2),
            (10, 1),
            (12, -2),
            (17, -4),
            (23, -1),
            (16, -1.5),
            (13, 2),
            (11, 4),
            (13, 8),
            (10.5, 5),
            (9, 8),
            (9, 4),
            (7, 1),
            (4, -1),
        )
        remplir(poly(*((x + a * e, y + b * e) for a, b in pts)), "#1B1430")

    def drapeau():
        painter.save()
        painter.translate(73, 6)
        tissu = QPainterPath()
        tissu.addRoundedRect(QRectF(0, 0, 21, 11), 1.4, 1.4)
        trait(tissu, "#FFF1D6", 1.6)
        remplir(tissu, "#002B7F")
        painter.setClipPath(tissu, Qt.ClipOperation.IntersectClip)
        painter.fillRect(QRectF(0, 4.9, 21, 1.2), QColor("#FFC61E"))
        points = []
        for i in range(24):
            r = 2.1 if i % 2 == 0 else 1.0
            a = math.radians(i * 15)
            points.append((5.5 + r * math.cos(a), 8.5 + r * math.sin(a)))
        remplir(poly(*points), "#FFFFFF")
        painter.restore()

    # 1.7 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        if avec_ciel:
            ciel()
        mer()
        pointe_boisee()
        champ_de_pinacles()
        fregate(36, 17, 0.75)
        fregate(48, 10, 0.4)
        drapeau()
    finally:
        painter.restore()
