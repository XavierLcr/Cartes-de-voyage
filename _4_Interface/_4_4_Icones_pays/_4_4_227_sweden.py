################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.227 – Suède                                                              #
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


def draw_sweden_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    Heure bleue du 13 décembre : sainte Lucie, coiffée de bougies, apporte les brioches
    au safran avec un garçon à l'étoile. Derrière eux, la chèvre de paille géante de
    Gävle, haute de près de 13 mètres et si souvent incendiée depuis 1966 ; au fond,
    Stockholm, son hôtel de ville aux trois couronnes et la flèche de Riddarholmen sous
    une aurore boréale. À droite, un élan blanc du Värmland et un bouvreuil. La frise
    aligne les chevaux de Dalécarlie.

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

    def etoile(x, y, r, creux=0.382, n=5, angle=-90.0):
        pts = []
        for i in range(2 * n):
            a, k = math.radians(angle + i * 180 / n), r if i % 2 == 0 else r * creux
            pts.append((x + k * math.cos(a), y + k * math.sin(a)))
        return trace(*pts)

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

    # 1.2 -- Ciel polaire et aurore --------------------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 62),
            degrade(
                0,
                0,
                0,
                56,
                "#081038",
                "#16246E",
                "#3A449E",
                "#8E68B4",
                "#F29EA2",
                "#FFD2A2",
            ),
        )
        etoiles(170, 40, random.Random(1313))

    def aurore():
        """Draperies vertes et violettes, en fins rideaux verticaux."""
        n = 136 if detail else 40
        for (y0, a1, a2, ph), haut, couleurs in (
            ((25.0, 4.6, 2.2, 0.4), 23, ("#8E4EE2", "#3EE2A2", "#B2FFC2")),
            ((33.0, 3.4, 1.8, 2.6), 17, ("#4E6EF2", "#2EC2A2", "#8EFFD2")),
        ):
            for i in range(n):
                x = -1 + 102 * i / n
                y = (
                    y0
                    + a1 * math.sin(0.075 * x + ph)
                    + a2 * math.sin(0.19 * x + 2 * ph)
                )
                h = haut * (
                    0.62 + 0.24 * math.sin(0.33 * x + ph) + 0.14 * math.sin(1.3 * x)
                )
                v = 0.55 + 0.3 * math.sin(0.11 * x + 3 * ph) + 0.15 * math.sin(0.9 * x)
                g = QLinearGradient(0, y - h, 0, y + 1.6)
                for p, c, a in (
                    (0, couleurs[0], 0),
                    (0.4, couleurs[0], 70),
                    (0.72, couleurs[1], 150),
                    (0.87, couleurs[2], 215),
                    (1, couleurs[2], 0),
                ):
                    g.setColorAt(p, rgba(c, a * v))
                remplir(rect(x, y - h, 102 / n + 0.12, h + 1.6), g)

    def sapin(x, y, h, graine):
        """Épicéa chargé de neige."""
        alea = random.Random(graine)
        remplir(rect(x - 0.03 * h, y - 0.1 * h, 0.06 * h, 0.12 * h), "#3E2A3E")
        n = 7
        for k in range(n):
            t = k / n
            yb, w = y - 0.06 * h - 0.86 * h * t, 0.27 * h * (1 - t) ** 0.85 + 0.02 * h
            yh = yb - 0.27 * h
            etage = trace(
                (x, yh),
                (x + 0.4 * w, yb - 0.1 * h),
                (x + w, yb + alea.uniform(-0.01, 0.02) * h),
                (x + 0.5 * w, yb - 0.02 * h),
                (x + 0.3 * w, yb + 0.03 * h),
                (x - 0.1 * w, yb - 0.01 * h),
                (x - 0.4 * w, yb + 0.03 * h),
                (x - 0.55 * w, yb - 0.02 * h),
                (x - w, yb + alea.uniform(-0.01, 0.02) * h),
                (x - 0.4 * w, yb - 0.1 * h),
            )
            remplir(etage, degrade(x - w, 0, x + w, 0, "#2E6A72", "#1A4260", "#10264E"))
            for s, a in ((-1, 0.9), (1, 0.6)):  # neige sur les branches
                remplir(
                    trace(
                        (x + 0.05 * w * s, yh + 0.09 * h),
                        (
                            x + 0.42 * w * s,
                            yb - 0.1 * h,
                            x + 0.94 * w * s,
                            yb - 0.004 * h,
                        ),
                        (
                            x + 0.4 * w * s,
                            yb - 0.05 * h,
                            x + 0.05 * w * s,
                            yh + 0.17 * h,
                        ),
                    ),
                    rgba("#EAF2FF", 255 * a),
                )

    # 1.3 -- Stockholm ---------------------------------------------------------

    def fenetres(x, y, l, h, cols, rangs, alea, ombre="#3E2A4E"):
        for i in range(cols):
            for j in range(rangs):
                fx, fy = x + l * (i + 0.5) / cols, y - h * (j + 0.42) / rangs
                w, k = 0.4 * l / cols, 0.5 * h / rangs
                remplir(
                    rect(fx - w / 2, fy - k / 2, w, k),
                    "#FFE28E" if alea.random() < 0.72 else ombre,
                )

    def facade(x, y, l, h, couleur, pignon, alea):
        """Maison à pignon de la vieille ville, coiffée de neige."""
        c2 = mix(couleur, "#2A1A4E", 0.34)
        if pignon == 0:  # redents
            haut = trace(
                (x, y - h),
                (x, y - h - 0.9),
                (x + 0.2 * l, y - h - 0.9),
                (x + 0.2 * l, y - h - 2.1),
                (x + 0.38 * l, y - h - 2.1),
                (x + 0.38 * l, y - h - 3.2),
                (x + 0.62 * l, y - h - 3.2),
                (x + 0.62 * l, y - h - 2.1),
                (x + 0.8 * l, y - h - 2.1),
                (x + 0.8 * l, y - h - 0.9),
                (x + l, y - h - 0.9),
                (x + l, y - h),
            )
        elif pignon == 1:  # volutes
            haut = trace(
                (x, y - h),
                (x + 0.02 * l, y - h - 1.4, x + 0.24 * l, y - h - 1.6),
                (x + 0.24 * l, y - h - 3.0, x + 0.5 * l, y - h - 3.4),
                (x + 0.76 * l, y - h - 3.0, x + 0.76 * l, y - h - 1.6),
                (x + 0.98 * l, y - h - 1.4, x + l, y - h),
            )
        else:  # comble brisé
            haut = trace(
                (x - 0.2, y - h),
                (x + 0.12 * l, y - h - 1.7),
                (x + 0.3 * l, y - h - 2.4),
                (x + 0.7 * l, y - h - 2.4),
                (x + 0.88 * l, y - h - 1.7),
                (x + l + 0.2, y - h),
            )
        remplir(
            haut, "#3E4468" if pignon == 2 else degrade(x, 0, x + l, 0, couleur, c2)
        )
        painter.save()
        painter.setClipPath(haut, Qt.ClipOperation.IntersectClip)
        painter.translate(0, -0.55)
        trait(haut, "#F2F6FF", 1.1)
        painter.restore()
        remplir(
            rect(x, y - h, l, h),
            degrade(x, 0, x + l, 0, mix(couleur, "#FFE2B2", 0.25), couleur, c2),
        )
        if pignon < 2:
            remplir(rect(x + 0.42 * l, y - h - 1.4, 0.16 * l, 0.9), "#FFE28E")
        fenetres(x, y - 0.16 * h, l, 0.84 * h, 3, 4, alea)
        remplir(rect(x + 0.4 * l, y - 0.15 * h, 0.2 * l, 0.15 * h), "#4E2A3E")
        ligne(x, y - 0.17 * h, x + l, y - 0.17 * h, rgba("#FFF2DC", 150), 0.14)

    def vieille_ville():
        alea = random.Random(1252)
        x = 42.6
        for k, (l, h, c) in enumerate(
            (
                (3.8, 9.2, "#E2923E"),
                (4.0, 10.6, "#C24E3E"),
                (3.6, 9.6, "#F2BE5E"),
                (4.2, 11.0, "#5E9E86"),
                (3.8, 9.4, "#E2783E"),
                (4.0, 10.8, "#F2D28E"),
                (3.7, 9.8, "#B2463E"),
                (4.1, 10.4, "#E2A84E"),
                (3.8, 9.2, "#7E8EC2"),
                (4.0, 10.6, "#D8623E"),
            )
        ):
            facade(x, 55.0, l, h, c, (0, 1, 2)[(k * 2 + k // 3) % 3], alea)
            x += l

    def hotel_de_ville(x, y, e):
        """Stadshuset : tour de brique, lanternon de cuivre et trois couronnes d'or."""
        clair, brique, ombre, cuivre = "#E27E5E", "#B24A42", "#6E2A42", "#5EB29E"
        with repere(x, y, e):
            remplir(
                rect(-12.6, -8.6, 11.0, 8.6),
                degrade(-12, 0, -2, 0, clair, brique, ombre),
            )
            for k in range(6):  # arcades sur l'eau
                px = -11.6 + 1.78 * k
                remplir(
                    trace(
                        (px - 0.6, 0),
                        (px - 0.6, -2.4),
                        (px - 0.6, -3.4, px, -3.4),
                        (px + 0.6, -3.4, px + 0.6, -2.4),
                        (px + 0.6, 0),
                    ),
                    "#FFD27E",
                )
                remplir(rect(px - 0.32, -6.8, 0.64, 1.9), "#FFE28E")
            remplir(
                trace((-13.2, -8.4), (-12.0, -11.0), (-1.8, -11.0), (-1.8, -8.4)),
                "#E8F0FF",
            )
            for px in (-12.0, -2.8):
                remplir(
                    trace(
                        (px - 0.9, -10.0),
                        (px - 0.7, -12.4),
                        (px + 0.7, -12.4),
                        (px + 0.9, -10.0),
                    ),
                    brique,
                )
                remplir(
                    trace((px - 0.9, -12.4), (px, -14.6), (px + 0.9, -12.4)), cuivre
                )
            tour = trace((-3.4, 0), (-2.7, -27.0), (2.7, -27.0), (3.4, 0))
            remplir(tour, degrade(-3.4, 0, 3.4, 0, clair, brique, ombre))
            with decoupe(tour):
                for k in range(27):
                    ligne(-3.4, -1.0 * k, 3.4, -1.0 * k, rgba("#4E1A32", 70), 0.12)
            for h in (-6, -12, -18):
                remplir(rect(-0.4, h, 0.8, 1.9), "#FFE28E")
            for px in (-1.7, 0, 1.7):
                remplir(rect(px - 0.42, -25.6, 0.84, 2.6), "#4E2242")
            remplir(rect(-3.2, -27.8, 6.4, 1.0), "#E8F0FF")
            for px in (-2.2, -0.75, 0.75, 2.2):  # lanternon ouvert
                remplir(rect(px - 0.26, -32.2, 0.52, 4.6), cuivre)
            remplir(
                rect(-2.6, -33.0, 5.2, 1.0),
                degrade(-2.6, 0, 2.6, 0, "#A2E2CE", cuivre, "#2E6E72"),
            )
            remplir(
                trace(
                    (-2.2, -33.0),
                    (-1.8, -35.2, -0.5, -36.2),
                    (0.5, -36.2),
                    (1.8, -35.2, 2.2, -33.0),
                ),
                degrade(-2, 0, 2, 0, "#A2E2CE", cuivre, "#2E6E72"),
            )
            ligne(0, -36.0, 0, -40.0, "#FFD25E", 0.3)
            halo(0, -39.8, 3.6, 3.0, "#FFD25E", 170)
            for px, py in ((-1.3, -38.6), (1.3, -38.6), (0, -40.4)):
                remplir(
                    trace(
                        (px - 0.75, py + 0.5),
                        (px - 0.95, py - 0.7),
                        (px - 0.4, py - 0.15),
                        (px, py - 0.95),
                        (px + 0.4, py - 0.15),
                        (px + 0.95, py - 0.7),
                        (px + 0.75, py + 0.5),
                    ),
                    "#FFD25E",
                )

    def riddarholmen(x, y, e):
        """Église à la flèche de fonte ajourée."""
        clair, brique, ombre, fonte = "#D8765E", "#9E3E42", "#5E2642", "#2A2A4E"
        with repere(x, y, e):
            remplir(
                rect(-2.8, -20.0, 5.6, 20.0),
                degrade(-2.8, 0, 2.8, 0, clair, brique, ombre),
            )
            for px in (-1.2, 1.2):
                remplir(
                    trace(
                        (px - 0.5, -12.6),
                        (px - 0.5, -16.0),
                        (px, -17.2),
                        (px + 0.5, -16.0),
                        (px + 0.5, -12.6),
                    ),
                    "#FFDC8A",
                )
            ovale(0, -18.6, 0.8, 0.8, "#FFF2C2")
            for px in (-2.7, 2.7):
                remplir(trace((px - 0.5, -19.6), (px, -24.4), (px + 0.5, -19.6)), fonte)
            remplir(rect(-3.1, -20.5, 6.2, 0.7), "#E8F0FF")
            for s in (-1, 1):
                ligne(2.1 * s, -20.4, 0, -40.0, fonte, 0.44)
            for k in range(9):
                t1, t2 = k / 9, (k + 1) / 9
                w1, w2, y1, y2 = (
                    2.1 * (1 - t1),
                    2.1 * (1 - t2),
                    -20.4 - 19.6 * t1,
                    -20.4 - 19.6 * t2,
                )
                ligne(-w1, y1, w2, y2, fonte, 0.26)
                ligne(w1, y1, -w2, y2, fonte, 0.26)
                ligne(-w2, y2, w2, y2, fonte, 0.3)
            ligne(0, -40, 0, -42.4, "#FFD25E", 0.26)
            ligne(-0.6, -41.4, 0.6, -41.4, "#FFD25E", 0.26)

    def baie_gelee():
        alea = random.Random(3)
        remplir(
            rect(-1, 54.6, 102, 16),
            degrade(0, 54, 0, 68, "#FFC2AE", "#B28EC8", "#6E86C8", "#8EAEDC"),
        )
        for x, l, c in (
            (36, 6, "#E27E5E"),
            (45, 5, "#E2A24E"),
            (52, 5, "#C25E4E"),
            (59, 5, "#F2D28E"),
            (66, 5, "#E2A24E"),
            (75, 5, "#D8724E"),
        ):  # reflets sur la glace
            for k in range(8):
                w = l * alea.uniform(0.2, 0.52)
                ligne(
                    x - w,
                    55.4 + 0.8 * k,
                    x + w,
                    55.4 + 0.8 * k,
                    rgba(c, 130 - 14 * k),
                    0.4,
                )
        for _ in range(nombre(34)):  # traces de patins
            x, y = alea.uniform(20, 84), alea.uniform(56, 66)
            courbe(
                x,
                y,
                x + 2,
                y + alea.uniform(-0.6, 0.6),
                x + alea.uniform(3, 7),
                y + alea.uniform(-0.2, 0.5),
                rgba("#FFFFFF", 130),
                0.14,
            )
        for x, y, e, haut, s in (
            (40.0, 59.4, 0.8, "#E2283E", 1),
            (60.8, 58.4, 0.7, "#FFC22E", -1),
            (64.4, 60.4, 0.85, "#2E8EC2", 1),
        ):  # patineurs
            with repere(x, y, e, 12 * s, s):
                ligne(0, -1.7, 1.0, 0, "#1E2A5E", 0.42)
                ligne(0, -1.7, -1.7, -0.9, "#1E2A5E", 0.42)
                ligne(0.5, 0.1, 1.6, 0.1, "#FFFFFF", 0.16)
                remplir(
                    trace((-0.5, -3.2), (0.5, -3.3), (0.4, -1.6), (-0.4, -1.6)), haut
                )
                ligne(0.3, -3.0, 1.3, -2.2, haut, 0.28)
                ligne(-0.3, -3.0, -1.4, -2.5, haut, 0.28)
                ovale(0.1, -3.8, 0.42, 0.46, "#F2C2A2")
                remplir(trace((-0.4, -3.9), (0.1, -4.9, 0.56, -3.9)), haut)

    # 1.4 -- Rive enneigée -----------------------------------------------------

    def rive_lointaine():
        remplir(
            trace(
                (103, 72),
                (103, 52.0),
                (92, 50.6, 82, 53.4),
                (76, 55.0, 70, 57.0),
                (80, 62),
                (90, 72),
            ),
            degrade(0, 50, 0, 68, "#FFFFFF", "#D2DCF8", "#9EB2E8"),
        )
        for x, y, h, g in (
            (73.4, 57.0, 9, 5),
            (77.0, 56.4, 13, 1),
            (81.6, 55.4, 17, 6),
            (100.4, 54.6, 24, 2),
            (96.6, 55.6, 18, 7),
        ):
            sapin(x, y, h, g)
        with repere(89.4, 54.6, 0.9):  # maison rouge de Falun
            remplir(
                rect(-4.6, -5.0, 9.2, 5.0),
                degrade(-4.6, 0, 4.6, 0, "#E2402E", "#B2242A", "#7E1A32"),
            )
            remplir(trace((-5.4, -4.8), (0, -9.0), (5.4, -4.8)), "#C82E2C")
            trait(
                trace((-5.6, -4.6), (0, -9.2), (5.6, -4.6), ferme=False), "#FFFFFF", 0.9
            )
            for px in (-4.5, 4.5):
                ligne(px, -4.6, px, -0.2, "#FFFFFF", 0.44)
            for px in (-2.6, 2.6):
                halo(px, -2.6, 2.4, 2.0, "#FFD27E", 170)
                remplir(rect(px - 0.9, -3.6, 1.8, 2.0), "#FFFFFF")
                remplir(rect(px - 0.7, -3.4, 1.4, 1.6), "#FFD86E")
            remplir(rect(-0.8, -3.4, 1.6, 3.4), "#FFF2DC")
            remplir(rect(-0.55, -3.1, 1.1, 3.1), "#2E6E8E")
            ovale(0, -6.6, 0.7, 0.7, "#FFD86E")
            remplir(rect(2.0, -9.8, 1.2, 2.6), "#7E3A3E")

    def foret():
        """Lisière sombre derrière l'élan, et rive boisée au loin."""
        alea = random.Random(18)
        for k in range(12):
            sapin(
                0.6 + 2.5 * k + alea.uniform(-0.6, 0.6), 55.6, alea.uniform(4.6, 7.4), k
            )
        remplir(
            trace(
                (103, 76),
                (103, 57.6),
                (90, 56.0, 78, 58.6),
                (70, 60.6, 66, 64.0),
                (74, 70),
                (88, 76),
            ),
            degrade(0, 56, 0, 74, "#5E74C2", "#7E92DA", "#B2C2F2"),
        )
        for x, y, h, g in (
            (70.0, 64.4, 13, 21),
            (74.6, 65.4, 18, 22),
            (85.0, 66.6, 21, 24),
            (90.4, 67.4, 19, 25),
            (96.0, 67.6, 25, 26),
            (101.4, 68.6, 23, 27),
            (79.6, 67.0, 17, 23),
        ):
            sapin(x, y, h, g)

    def neige():
        alea = random.Random(24)
        remplir(
            trace(
                (-2, 101),
                (-2, 62.0),
                (8, 60.6, 20, 64.4),
                (34, 68.4, 50, 67.4),
                (70, 66.0, 82, 66.4),
                (94, 66.8, 103, 65.4),
                (103, 101),
            ),
            degrade(0, 61, 0, 95, "#F6F4FF", "#C2D0F6", "#8EA6E2"),
        )
        for x, y, rx, ry in (
            (30, 72.0, 24, 2.4),
            (76, 72.6, 26, 2.6),
            (48, 84, 30, 3.4),
            (8, 80, 18, 3),
        ):
            halo(x, y, rx, ry, "#FFFFFF", 170)
        for x, y in (
            (38, 88),
            (42.4, 85.0),
            (46.0, 82.0),
            (49.4, 79.6),
            (40.0, 90.4),
            (44.4, 87.4),
            (48.0, 84.2),
        ):  # empreintes
            ovale(x, y, 0.95, 0.42, rgba("#6E7EC8", 190))
        for _ in range(nombre(90)):
            ovale(
                alea.uniform(0, 100),
                alea.uniform(66, 93),
                0.16,
                0.12,
                rgba("#FFFFFF", 230),
            )

    def cloture(x1, y1, x2, y2, n):
        """Gärdsgård, clôture de perches obliques."""
        for k in range(n + 1):
            t = k / n
            x, y = x1 + (x2 - x1) * t, y1 + (y2 - y1) * t
            for d in (-0.25, 0.35):
                ligne(x + d, y + 0.5, x + d, y - 4.6, "#6E4E52", 0.34)
        for k in range(int(1.6 * n)):
            x = x1 + (x2 - x1) * (k - 0.6) / (1.6 * n)
            y = y1 + (y2 - y1) * (k - 0.6) / (1.6 * n)
            ligne(x, y + 0.2, x + 5.4, y - 3.9, "#A87E6E", 0.46)
            ligne(x + 0.1, y - 0.05, x + 5.5, y - 4.15, "#F6F8FF", 0.24)

    # 1.5 -- Chèvre de Gävle ---------------------------------------------------

    def chevre(x, y, e, sens):
        paille, clair, ombre, rouge = "#E2A84E", "#FFDC8E", "#9E6236", "#E2283E"
        alea = random.Random(1966)
        with repere(x, y, e, 0, sens):
            halo(0, 0.6, 15, 2.0, "#4E5EB2", 220)
            halo(0, -14, 24, 20, "#FFC86E", 120)
            for px in (-4.4, 6.0):  # pattes éloignées
                remplir(rect(px, -11, 3.4, 11), ombre)
                remplir(rect(px, -2.0, 3.4, 1.5), "#8E1A32")
            silhouette = trace(
                (-9.0, 0),
                (-9.2, -12.0),
                (-9.8, -17.0, -8.8, -21.0),
                (-9.6, -22.6, -12.4, -22.0),
                (-14.8, -21.2, -14.6, -24.0),
                (-13.6, -26.6, -10.4, -29.0),
                (-8.0, -30.6, -5.2, -29.6),
                (-3.0, -28.0, -3.4, -24.6),
                (-3.2, -20.6, -0.8, -19.4),
                (4.0, -19.0, 9.0, -19.4),
                (10.8, -21.6, 12.0, -20.8),
                (11.6, -18.8, 10.6, -17.6),
                (10.8, -8.0, 10.6, 0),
                (6.4, 0),
                (6.6, -7.6, 5.4, -9.4),
                (0, -10.4, -4.2, -9.2),
                (-5.0, -7.0, -5.0, 0),
            )
            remplir(silhouette, degrade(-12, 0, 12, 0, clair, paille, "#C2823E", ombre))
            with decoupe(silhouette):
                for _ in range(nombre(420)):  # brins de paille
                    px, py = alea.uniform(-15, 12), alea.uniform(-30, 0)
                    ligne(
                        px,
                        py,
                        px + alea.uniform(-0.5, 0.5),
                        py + alea.uniform(1.0, 2.4),
                        rgba(alea.choice((clair, "#FFF2C2", ombre, "#B2743E")), 190),
                        0.17,
                    )
                for y1, h in ((-2.3, 1.6),):
                    remplir(rect(-10, y1, 21, h), rouge)
                remplir(
                    trace((-10.6, -20.4), (-3, -18.6), (-3, -16.8), (-10.6, -18.6)),
                    rouge,
                )  # collier
                remplir(
                    trace((1.2, -20), (4.4, -20), (4.8, -8), (1.0, -8)),
                    degrade(1, 0, 4.8, 0, "#FF5A5E", rouge, "#A8142E"),
                )
                for bx in (2.0, 3.6):
                    ligne(bx, -20, bx, -8, rgba("#FFE28E", 150), 0.2)
            # Barbiche, œil, naseau, oreille
            remplir(
                trace(
                    (-13.0, -22.4),
                    (-13.4, -19.0, -11.6, -15.4),
                    (-10.0, -18.0, -9.4, -21.6),
                ),
                degrade(-13, 0, -9, 0, clair, paille, ombre),
            )
            for k in range(6):
                courbe(
                    -12.6 + 0.55 * k,
                    -22.0,
                    -12.7 + 0.45 * k,
                    -19.0,
                    -11.8 + 0.08 * k,
                    -16.0 - 0.3 * abs(k - 2),
                    (ombre, clair)[k % 2],
                    0.18,
                )
            ovale(-9.6, -26.0, 0.62, 0.7, "#2A1626")
            ovale(-9.8, -26.2, 0.2, 0.2, "#FFFFFF")
            remplir(
                trace(
                    (-5.6, -27.0),
                    (-3.0, -26.4, -1.6, -23.8),
                    (-4.0, -24.0, -5.6, -25.4),
                ),
                ombre,
            )
            # Grandes cornes en arc, enrubannées et illuminées
            for d, c1, c2 in ((0.9, ombre, "#8E1A32"), (0.0, paille, rouge)):
                corne = lisser(
                    [
                        (-6.4 + d, -29.2),
                        (-4.0 + d, -35.4),
                        (3.0 + d, -37.4),
                        (9.4 + d, -33.2),
                        (11.0 + d, -26.0),
                        (9.0 + d, -19.8),
                    ],
                    9,
                )
                remplir(ruban(corne, (1.35, 1.3, 1.15, 0.9, 0.7)), c1)
                n = len(corne)
                for k in range(3, n - 2, 5):
                    remplir(ruban(corne[k : k + 3], (1.34, 1.34)), c2)
                if d == 0:
                    for k in range(1, n, 2):  # guirlande
                        px, py = corne[k]
                        halo(px, py, 1.5, 1.5, "#FFF2B2", 200)
                        ovale(px, py, 0.3, 0.3, "#FFFFFF")
                    haut = [(px - 0.1, py - 0.95) for px, py in corne[7:31]]
                    remplir(ruban(haut, (0.1, 0.55, 0.5, 0.05)), "#FFFFFF")
            # Neige sur le dos et la tête
            remplir(
                trace(
                    (-1.4, -19.4),
                    (2.0, -21.4, 6.0, -20.6),
                    (9.0, -21.0, 9.6, -19.0),
                    (7.4, -17.8, 6.0, -18.8),
                    (4.0, -17.4, 2.4, -18.6),
                    (0.4, -17.6, -1.4, -19.4),
                ),
                "#FFFFFF",
            )
            remplir(
                trace(
                    (-12.0, -28.0),
                    (-9.6, -31.0, -6.6, -30.4),
                    (-5.2, -29.8, -5.4, -28.6),
                    (-7.6, -29.4, -9.2, -28.0),
                    (-10.6, -26.8, -12.0, -28.0),
                ),
                "#FFFFFF",
            )

    # 1.6 -- Élan blanc --------------------------------------------------------

    def bois_d_elan(sens, clair, moyen, ombre):
        """Palmure et andouillers, le pédicule à l'origine."""
        with repere(0, 0, 1, 0, sens):
            palme = trace(
                (-0.9, 0.6),
                (2.0, -1.2, 5.0, -2.6),
                (6.6, -1.4, 9.4, -0.8),
                (11.4, -1.0, 12.2, -3.2),
                (11.0, -2.6, 9.4, -3.8),
                (12.0, -3.8, 14.8, -5.6),
                (15.6, -7.2, 15.6, -9.2),
                (14.2, -7.4, 12.4, -7.6),
                (14.4, -9.6, 14.6, -13.4),
                (13.0, -11.0, 11.2, -10.6),
                (12.0, -13.4, 11.2, -16.2),
                (10.2, -13.4, 8.6, -12.4),
                (8.6, -15.0, 7.0, -17.0),
                (6.8, -13.6, 5.8, -11.4),
                (4.4, -7.6, 0.8, -3.2),
                (-0.8, -1.6, -0.9, 0.6),
            )
            remplir(palme, degrade(0, 0, 13, -10, moyen, clair, "#FFFFFF", moyen))
            with decoupe(palme):
                for x2, y2 in (
                    (12.2, -3.2),
                    (15.0, -6.0),
                    (14.8, -10.6),
                    (12.2, -14.2),
                    (8.4, -14.8),
                ):
                    courbe(1.0, -1.0, 6.0, -5.4, x2, y2, rgba(ombre, 130), 0.34)
                remplir(
                    trace(
                        (-1, 1),
                        (3, -1.2, 5.4, -1.8),
                        (9.0, 0.2, 12.4, -2.8),
                        (12.4, 1),
                        (-1, 2),
                    ),
                    rgba(ombre, 120),
                )
            trait(
                trace(
                    (0.8, -3.2),
                    (4.4, -7.6, 5.8, -11.4),
                    (6.8, -13.6, 7.0, -17.0),
                    ferme=False,
                ),
                rgba("#FFFFFF", 220),
                0.34,
            )

    def elan(x, y, e):
        blanc, lilas, chaud = "#FFFFFF", "#CFD6F6", "#FFE6D2"
        alea = random.Random(100)
        with repere(x, y, e):
            halo(8, 0.6, 26, 2.2, "#3E4EA2", 210)

            def sabots(px, bas, c):
                for d in (-0.95, 0.75):
                    remplir(
                        trace(
                            (px + d - 0.75, bas - 1.5),
                            (px + d + 0.75, bas - 1.5),
                            (px + d + 0.75, bas + 0.4),
                            (px + d - 1.2, bas + 0.4),
                        ),
                        c,
                    )

            def patte_avant(d, bas, haut, bord):
                """Épaule, genou marqué, canon fin."""
                sabots(d - 2.4, bas, "#4A4272")
                jambe = trace(
                    (d - 6.6, -25),
                    (d - 7.2, -20, d - 5.4, -15.2),
                    (d - 4.6, -12, d - 4.5, -9.8),
                    (d - 5.0, -8.2, d - 4.3, -6.6),
                    (d - 3.9, -3.6, d - 4.1, bas - 1.1),
                    (d - 0.7, bas - 1.1),
                    (d - 1.0, -3.8, d - 0.8, -6.8),
                    (d - 0.1, -8.4, d - 0.6, -9.9),
                    (d + 0.6, -13, d + 2.6, -18),
                    (d + 4.4, -24, d + 0.4, -31),
                    (d - 4.4, -31, d - 6.6, -25),
                )
                remplir(jambe, haut)
                remplir(
                    trace(
                        (d - 1.9, bas - 1.1),
                        (d - 2.4, -4, d - 2.0, -7),
                        (d - 1.8, -12, d + 0.4, -19),
                        (d + 2.6, -18),
                        (d + 0.6, -13, d - 0.6, -9.9),
                        (d - 0.1, -8.4, d - 0.8, -6.8),
                        (d - 1.0, -3.8, d - 0.7, bas - 1.1),
                    ),
                    bord,
                )

            def patte_arriere(d, bas, haut, bord):
                """Cuisse, jarret coudé vers l'arrière."""
                sabots(d + 23.4, bas, "#4A4272")
                jambe = trace(
                    (d + 17.0, -29),
                    (d + 15.6, -22, d + 18.4, -17.4),
                    (d + 20.8, -13.8, d + 22.6, -11.0),
                    (d + 22.6, -6, d + 21.8, bas - 1.1),
                    (d + 25.2, bas - 1.1),
                    (d + 25.4, -6, d + 26.6, -10.4),
                    (d + 27.6, -13.6, d + 28.8, -17),
                    (d + 31.4, -22, d + 31.0, -30),
                    (d + 24, -34, d + 17.0, -29),
                )
                remplir(jambe, haut)
                remplir(
                    trace(
                        (d + 24.0, bas - 1.1),
                        (d + 24.0, -6, d + 24.8, -11),
                        (d + 26.4, -15, d + 27.0, -20),
                        (d + 30.4, -22),
                        (d + 29.4, -18, d + 28.8, -17),
                        (d + 27.6, -13.6, d + 26.6, -10.4),
                        (d + 25.4, -6, d + 25.2, bas - 1.1),
                    ),
                    bord,
                )

            patte_avant(
                4.6,
                -1.2,
                degrade(0, -26, 0, 0, "#8E9CDA", "#7686CC", "#5E6CB2"),
                rgba("#4E5CA2", 90),
            )
            patte_arriere(
                -5.4,
                -1.4,
                degrade(0, -26, 0, 0, "#8E9CDA", "#7686CC", "#5E6CB2"),
                rgba("#4E5CA2", 90),
            )
            # Bois éloignés, derrière la tête
            with repere(-14.6, -43.6, 0.94, 6):
                bois_d_elan(-1, "#E2CDB8", "#C2A294", "#8E6E7E")
            corps = trace(
                (-12.6, -44.6),
                (-8.0, -44.4, -4.0, -44.2),
                (1.0, -46.4, 5.6, -43.6),
                (12.0, -39.6, 22.0, -39.0),
                (31.0, -38.2, 31.6, -28.0),
                (31.0, -20.0, 25.0, -18.6),
                (14.0, -16.6, 5.0, -17.4),
                (-2.6, -17.4, -5.8, -22.6),
                (-8.0, -26.8, -10.8, -29.0),
                (-13.6, -29.4, -16.4, -28.2),
                (-19.6, -26.0, -22.4, -25.6),
                (-24.0, -25.4, -24.4, -26.8),
                (-27.0, -26.6, -27.9, -29.8),
                (-28.4, -33.6, -25.2, -35.2),
                (-21.4, -37.6, -18.6, -41.4),
                (-16.6, -44.8, -12.6, -44.6),
            )
            remplir(
                corps,
                degrade(-20, -42, 14, -15, blanc, blanc, "#EEF0FF", lilas, "#7E8CD0"),
            )
            with decoupe(corps):
                halo(16, -17, 22, 7.0, "#7E8CD2", 170)
                halo(-2.0, -21, 7, 7.0, "#A2AEE6", 170)
                halo(-13.0, -29.4, 6, 3.0, "#A2AEE6", 200)
                halo(6, -42, 14, 5, "#FFFFFF", 230)
                for _ in range(nombre(260)):  # poil d'hiver
                    px, py = alea.uniform(-9, 31), alea.uniform(-45, -17)
                    l = alea.uniform(0.9, 2.2)
                    courbe(
                        px,
                        py,
                        px + 0.6 * l,
                        py + 0.3 * l,
                        px + l,
                        py + 0.9 * l,
                        rgba(alea.choice(("#FFFFFF", "#B2BEEC", "#A2AEE2")), 150),
                        0.2,
                    )
                for px, py, l in (
                    (-16.0, -38.4, 1.4),
                    (-18.8, -35.4, 1.3),
                    (-14.8, -35.0, 1.4),
                    (-20.4, -31.4, 1.2),
                    (-17.2, -32.4, 1.2),
                ):
                    courbe(
                        px,
                        py,
                        px - 0.3 * l,
                        py + 0.5 * l,
                        px - 0.9 * l,
                        py + l,
                        rgba("#B2BEEC", 170),
                        0.18,
                    )
            for k in range(14):  # garrot ébouriffé
                px = -8.6 + 0.92 * k
                py = -43.6 - 1.2 * math.sin(max(0, min(1, (px + 4) / 11)) * math.pi)
                courbe(px, py + 0.5, px + 0.7, py - 0.7, px + 1.7, py - 0.1, blanc, 0.5)
            # Fanon
            remplir(
                trace(
                    (-14.0, -28.8),
                    (-14.6, -24.0, -12.6, -20.2),
                    (-10.8, -23.0, -10.4, -28.4),
                ),
                degrade(0, -29, 0, -20, "#E2E6FC", "#8E9CD8"),
            )
            for k in range(5):
                courbe(
                    -13.6 + 0.7 * k,
                    -27.6,
                    -13.4 + 0.5 * k,
                    -24,
                    -12.7 + 0.1 * k,
                    -20.4 - 0.5 * abs(k - 2),
                    rgba("#FFFFFF", 170),
                    0.24,
                )
            # Oreille, œil, mufle
            remplir(
                trace(
                    (-11.6, -43.0),
                    (-9.4, -47.2, -4.6, -47.6),
                    (-5.6, -43.4, -9.8, -41.6),
                ),
                degrade(-11, 0, -5, 0, blanc, lilas),
            )
            remplir(
                trace(
                    (-10.4, -43.0),
                    (-8.6, -46.0, -5.8, -46.6),
                    (-6.8, -43.8, -9.4, -42.6),
                ),
                "#E2A8B2",
            )
            ovale(-17.0, -40.0, 1.15, 1.05, "#8E7A9E")
            ovale(-17.0, -40.0, 0.86, 0.84, "#2A1A2E")
            ovale(-17.3, -40.3, 0.28, 0.28, "#FFFFFF")
            courbe(-18.4, -40.4, -17.2, -41.8, -15.4, -40.8, "#7E7AA8", 0.32)
            for k in range(3):
                ligne(
                    -18.0 + 0.6 * k, -41.0 - 0.1 * k, -18.6 + 0.6 * k, -41.6, blanc, 0.2
                )
            mufle = trace(
                (-24.4, -26.8),
                (-27.0, -26.6, -27.9, -29.8),
                (-28.4, -33.0, -25.6, -34.9),
                (-22.6, -34.0, -22.2, -30.8),
                (-22.2, -28.0, -24.4, -26.8),
            )
            remplir(
                mufle, degrade(-28, 0, -22, 0, "#F2C8C8", "#E6D2E2", rgba("#E6DCF4", 0))
            )
            remplir(
                trace(
                    (-26.9, -32.2),
                    (-25.6, -33.2, -25.0, -31.9),
                    (-25.8, -31.2, -26.9, -32.2),
                ),
                "#6E4A66",
            )
            courbe(-24.6, -26.9, -21.6, -27.2, -18.4, -28.8, "#9E8AB2", 0.34)
            ovale(-24.9, -29.0, 0.16, 0.16, "#9E8AB2")
            ovale(-24.0, -28.2, 0.16, 0.16, "#9E8AB2")
            with repere(-11.4, -44.0, 1.0, -4):
                bois_d_elan(1, "#FFF2DE", "#DCC0A6", "#9E7A82")
            pres = degrade(
                0, -30, 0, 0, rgba("#FFFFFF", 0), "#F6F6FF", "#EEF0FF", "#C6CEF4"
            )
            galbe = degrade(0, -21, 0, -8, rgba("#8E9CD8", 0), rgba("#8E9CD8", 120))
            patte_avant(0, 0, pres, galbe)
            patte_arriere(0, 0, pres, galbe)
            courbe(-6.8, -25.0, -7.2, -20, -5.4, -15.4, rgba(chaud, 230), 0.4)

    def bouvreuil(x, y, e):
        """Bouvreuil pivoine, oiseau des cartes de Noël."""
        noir, gris = "#1A1830", "#7E8CB2"
        with repere(x, y, e):
            for d in (-0.5, 0.6):
                ligne(d, 2.6, d, 3.8, "#6E4E52", 0.32)
            remplir(trace((2.6, 0.6), (6.6, 2.8), (5.8, 4.2), (2.0, 2.2)), noir)
            remplir(
                trace(
                    (-3.2, -1.4),
                    (-3.6, 2.8, 0.2, 3.2),
                    (3.4, 3.0, 3.8, 0.4),
                    (3.2, -2.8, 0.4, -3.4),
                ),
                degrade(-3, 0, 3, 0, "#FF7A5E", "#F2402E", "#C2202E"),
            )
            remplir(
                trace(
                    (0.4, -2.8),
                    (3.6, -2.0, 5.4, 2.0),
                    (3.2, 2.0, 1.4, 0.8),
                    (0.0, -1.0, 0.4, -2.8),
                ),
                gris,
            )
            remplir(trace((1.6, 0.4), (3.6, 1.2), (5.6, 2.8), (3.0, 2.2)), noir)
            courbe(1.2, 0.0, 2.4, 0.6, 3.4, 0.5, "#FFFFFF", 0.4)
            remplir(
                trace(
                    (-3.4, -2.4),
                    (-3.4, -5.0, -0.8, -5.0),
                    (1.6, -4.8, 1.6, -2.6),
                    (-0.6, -3.4, -1.8, -2.0),
                    (-2.6, -1.6, -3.4, -2.4),
                ),
                noir,
            )
            remplir(trace((-3.2, -3.4), (-4.7, -2.9), (-3.2, -2.1)), "#3A3656")
            ovale(-1.9, -3.5, 0.3, 0.3, "#FFFFFF")
            ovale(-1.95, -3.5, 0.17, 0.17, "#000000")

    # 1.7 -- Sainte Lucie et le garçon à l'étoile ------------------------------

    def flamme(x, y, e, lueur=4.6):
        halo(x, y - 0.8 * e, lueur * e, lueur * e, "#FFC25E", 170)
        remplir(
            trace(
                (x, y - 2.3 * e),
                (x + 0.75 * e, y - 0.7 * e, x + 0.1 * e, y),
                (x - 0.75 * e, y - 0.6 * e, x, y - 2.3 * e),
            ),
            degrade(0, y - 2.3 * e, 0, y, "#FF9E2E", "#FFF2A2", "#FFFFFF"),
        )

    def visage(s_yeux, cheveux):
        """Visage souriant, menton à l'origine."""
        peau, ombre = "#FFDCC6", "#EAAE98"
        forme = trace(
            (-3.9, -6.6),
            (-3.9, -2.4, -2.2, -0.9),
            (-1.0, 0, 0, 0),
            (1.0, 0, 2.2, -0.9),
            (3.9, -2.4, 3.9, -6.6),
            (3.6, -10.4, 0, -10.4),
            (-3.6, -10.4, -3.9, -6.6),
        )
        remplir(forme, degrade(-4, 0, 4, 0, "#FFEAD6", peau, ombre))
        for s in (-1, 1):
            ovale(2.3 * s, -3.3, 1.0, 0.66, rgba("#FF7E72", 105))
            ovale(1.65 * s, -5.2, 0.74, 0.62, "#FFFFFF")
            ovale(1.65 * s, -5.15, 0.48, 0.54, s_yeux)
            ovale(1.65 * s, -5.15, 0.25, 0.3, "#141A3A")
            ovale(1.65 * s - 0.17, -5.4, 0.15, 0.15, "#FFFFFF")
            courbe(0.85 * s, -5.5, 1.65 * s, -6.2, 2.55 * s, -5.4, "#5E3A3A", 0.24)
            courbe(0.8 * s, -6.9, 1.7 * s, -7.5, 2.7 * s, -6.8, cheveux, 0.34)
        courbe(-0.4, -3.6, 0, -3.2, 0.4, -3.6, ombre, 0.3)
        courbe(-1.3, -2.2, 0, -1.1, 1.3, -2.2, "#D8485E", 0.44)

    def lucie(x, y, e):
        or_, clair, ombre, rouge = "#F2BE5E", "#FFE6A2", "#C2843E", "#E2203A"
        alea = random.Random(13)
        with repere(x, y, e):
            halo(0, 0.4, 14, 1.8, "#3E4EA2", 200)
            halo(0, -58, 26, 24, "#FFD27E", 150)
            # Cheveux, derrière
            remplir(
                trace(
                    (-4.4, -49.0),
                    (-6.6, -42.0, -6.0, -33.6),
                    (-3.0, -32.0, 0, -33.0),
                    (3.0, -32.0, 6.0, -33.6),
                    (6.6, -42.0, 4.4, -49.0),
                ),
                degrade(-6, 0, 6, 0, clair, or_, ombre),
            )
            # Aube blanche
            aube = trace(
                (-4.4, -40.0),
                (-6.4, -28.0, -8.0, -16.0),
                (-9.4, -6.0, -11.4, -0.4),
                (-6.0, 1.4, 0, 0.8),
                (6.0, 1.4, 11.4, -0.4),
                (9.4, -6.0, 8.0, -16.0),
                (6.4, -28.0, 4.4, -40.0),
                (0, -41.6, -4.4, -40.0),
            )
            remplir(
                aube, degrade(-10, 0, 11, 0, "#FFFFFF", "#FFFAF0", "#F2EEFF", "#B8C2F0")
            )
            with decoupe(aube):
                for a, b in (
                    (-8.2, -2.8),
                    (-3.6, -1.2),
                    (1.6, 0.6),
                    (6.2, 2.4),
                    (9.2, 3.6),
                ):  # plis
                    remplir(
                        trace(
                            (b, -27),
                            (b + 0.4 * (a - b), -12, a - 0.9, 2),
                            (a + 1.0, 2),
                            (b + 0.4 * (a - b) + 0.5, -12, b + 0.3, -27),
                        ),
                        rgba("#A2AEE6", 120),
                    )
                halo(0, -40, 9, 10, "#FFE2B2", 150)
            for k in range(16):
                ovale(
                    -10.6 + 1.42 * k,
                    -0.2 + 0.5 * math.sin(0.4 * k),
                    0.8,
                    0.5,
                    "#FFFFFF",
                )
            # Ruban rouge, noué à la taille
            remplir(
                trace(
                    (-6.5, -27.4),
                    (0, -25.8, 6.5, -27.4),
                    (6.8, -25.0),
                    (0, -23.4, -6.8, -25.0),
                ),
                degrade(-6, 0, 6, 0, "#FF4E5E", rouge, "#9E1230"),
            )
            for pts, c in (
                (
                    (
                        (-0.6, -24.6),
                        (0.8, -24.6),
                        (2.2, -14, 1.4, -5.0),
                        (-0.2, -6.0),
                        (-1.4, -4.8),
                        (-0.2, -14, -0.6, -24.6),
                    ),
                    rouge,
                ),
                (
                    (
                        (0.4, -24.6),
                        (1.8, -24.8),
                        (4.8, -15, 4.6, -7.6),
                        (3.4, -8.6),
                        (2.2, -7.2),
                        (2.2, -15, 0.4, -24.6),
                    ),
                    "#C2182E",
                ),
            ):
                remplir(trace(*pts), c)
            # Encolure et visage
            remplir(
                trace(
                    (-1.4, -42.6),
                    (1.4, -42.6),
                    (1.6, -40.8, 3.0, -39.8),
                    (0, -38.2, -3.0, -39.8),
                    (-1.6, -40.8, -1.4, -42.6),
                ),
                "#F2BFA8",
            )
            courbe(-3.4, -40.2, 0, -37.4, 3.4, -40.2, "#FFFFFF", 0.9)
            with repere(0, -41.4, 1.06):
                visage("#3E8ED8", "#C2843E")
            # Mèches de devant
            ovale(0, -51.6, 3.6, 1.8, or_)
            for s in (-1, 1):
                meche = trace(
                    (0.2 * s, -52.6),
                    (-0.0 * s, -52.8, 3.4 * s, -52.0),
                    (5.6 * s, -49.0, 5.2 * s, -44.0),
                    (5.0 * s, -39.4, 6.0 * s, -34.4),
                    (4.2 * s, -33.4, 3.2 * s, -34.6),
                    (3.0 * s, -39.0, 3.8 * s, -43.6),
                    (4.0 * s, -48.2, 0.2 * s, -50.6),
                )
                remplir(
                    meche,
                    degrade(-5 * s, 0, 5 * s, 0, clair, or_, or_ if s < 0 else ombre),
                )
                for k in range(3):
                    courbe(
                        (3.4 + 0.5 * k) * s,
                        -49.6,
                        (5.1 + 0.2 * k) * s,
                        -43.6,
                        (3.9 + 0.6 * k) * s,
                        -35.2,
                        rgba("#FFF6D2", 170),
                        0.2,
                    )
            # Couronne d'airelles et bougies
            for px in (-3.9, -2.0, 0, 2.0, 3.9):
                h = 4.6 + 1.0 * (1 - abs(px) / 3.9)
                remplir(
                    rect(px - 0.46, -53.6 - h, 0.92, h),
                    degrade(
                        px - 0.46, 0, px + 0.46, 0, "#FFFFFF", "#FFF6E2", "#D8C2CE"
                    ),
                )
                flamme(px, -53.7 - h, 0.92, 3.6)
            for rang in range(2):
                for k in range(15):
                    t = -1 + k / 7
                    px, py = 5.0 * t, -51.4 - 1.5 * (1 - t * t) - 0.8 * rang
                    feuille(
                        px,
                        py,
                        -90 + 62 * t + (32 if k % 2 else -32),
                        2.3,
                        0.72,
                        ("#1E7E4E", "#3EA65A", "#14604A")[(k + rang) % 3],
                        "#C2F2B2",
                    )
            for k in range(8):
                t = -0.9 + 0.257 * k
                ovale(
                    5.0 * t,
                    -52.0 - 1.4 * (1 - t * t) + 0.3 * (k % 2),
                    0.46,
                    0.46,
                    "#F2283E",
                )
                ovale(
                    5.0 * t - 0.15,
                    -52.2 - 1.4 * (1 - t * t) + 0.3 * (k % 2),
                    0.14,
                    0.14,
                    "#FFFFFF",
                )
            # Bras et plateau de brioches au safran
            for s in (-1, 1):
                manche = trace(
                    (4.0 * s, -39.6),
                    (7.8 * s, -38.4, 9.2 * s, -33.4),
                    (10.2 * s, -29.6, 8.2 * s, -27.8),
                    (6.4 * s, -26.6, 4.0 * s, -28.4),
                    (3.6 * s, -31.6),
                    (5.4 * s, -32.6, 5.0 * s, -35.0),
                )
                remplir(
                    manche,
                    degrade(
                        4 * s,
                        0,
                        10 * s,
                        0,
                        "#FFFFFF",
                        "#F6F0FF",
                        "#C2CAF2" if s > 0 else "#E2E0F6",
                    ),
                )
                courbe(
                    8.6 * s,
                    -33.4,
                    8.0 * s,
                    -30.6,
                    5.2 * s,
                    -29.8,
                    rgba("#A2AEE6", 170),
                    0.3,
                )
            remplir(
                trace((-7.4, -31.4), (7.4, -31.4), (6.6, -29.2), (-6.6, -29.2)),
                degrade(-7, 0, 7, 0, "#C88E5E", "#8E5638", "#5E3236"),
            )
            ovale(0, -31.4, 7.4, 1.3, "#E2AE7E")
            for px, py in (
                (-4.4, -32.4),
                (0, -32.2),
                (4.4, -32.4),
                (-2.2, -33.9),
                (2.2, -33.9),
            ):
                trait(
                    trace(
                        (px - 1.5, py + 0.3),
                        (px - 1.7, py - 1.3, px - 0.2, py - 0.6),
                        (px + 1.0, py + 0.1, px + 1.5, py - 0.3),
                        (px + 1.9, py - 1.2, px + 0.7, py - 1.0),
                        ferme=False,
                    ),
                    "#C8741E",
                    1.0,
                )
                trait(
                    trace(
                        (px - 1.5, py + 0.2),
                        (px - 1.7, py - 1.4, px - 0.2, py - 0.7),
                        (px + 1.0, py, px + 1.5, py - 0.4),
                        (px + 1.9, py - 1.3, px + 0.7, py - 1.1),
                        ferme=False,
                    ),
                    "#FFC23E",
                    0.66,
                )
                for d in (-0.9, 0.9):
                    ovale(px + d, py - 0.5, 0.2, 0.2, "#4E1E2E")
            for s in (-1, 1):
                ovale(5.6 * s, -29.9, 1.3, 1.1, "#FFDCC6")
                for k in range(3):
                    courbe(
                        (4.9 + 0.5 * k) * s,
                        -30.8,
                        (4.8 + 0.5 * k) * s,
                        -30.2,
                        (5.0 + 0.5 * k) * s,
                        -29.7,
                        "#EAAE98",
                        0.2,
                    )

    def garcon_a_l_etoile(x, y, e):
        with repere(x, y, e, 0, -1):
            halo(0, 0.4, 11, 1.5, "#3E4EA2", 200)
            ligne(9.0, -4.0, 9.4, -42.0, "#C28E4E", 0.8)
            halo(9.4, -44.6, 9, 9, "#FFE28E", 170)
            remplir(etoile(9.4, -44.6, 4.2, 0.45, 6), "#FFC22E")
            remplir(etoile(9.4, -44.6, 2.4, 0.45, 6), "#FFF6C2")
            aube = trace(
                (-4.2, -26.0),
                (-6.4, -14.0, -8.6, -0.6),
                (0, 1.6, 8.6, -0.6),
                (6.4, -14.0, 4.2, -26.0),
                (0, -27.6, -4.2, -26.0),
            )
            remplir(aube, degrade(-8, 0, 8, 0, "#FFFFFF", "#FAF6FF", "#B8C2F0"))
            for a in (-4.6, 0.4, 4.8):
                courbe(0.4 * a, -20, 0.7 * a, -10, a, -0.4, rgba("#A2AEE6", 170), 0.5)
            bras = trace(
                (3.4, -25.6),
                (7.6, -24.6, 9.4, -21.4),
                (10.8, -18.6, 9.4, -17.4),
                (6.0, -16.8, 3.8, -20.0),
            )
            remplir(bras, degrade(3, 0, 11, 0, "#FFFFFF", "#D2D6F6"))
            ovale(9.2, -19.0, 1.4, 1.5, "#FFDCC6")
            remplir(
                trace(
                    (-3.4, -25.6),
                    (-7.4, -23.6, -7.2, -18.0),
                    (-6.6, -14.2, -4.8, -14.4),
                    (-4.0, -18.0, -3.0, -21.0),
                ),
                degrade(-7, 0, -3, 0, "#FFFFFF", "#E2E0F6"),
            )
            ovale(-5.7, -13.9, 1.2, 1.3, "#FFDCC6")
            remplir(
                trace(
                    (-1.3, -28.4), (1.3, -28.4), (1.4, -26.6), (0, -25.2, -1.4, -26.6)
                ),
                "#F2BFA8",
            )
            courbe(-1.9, -26.9, 0, -24.4, 1.9, -26.9, "#FFFFFF", 0.7)
            with repere(0, -27.4, 1.02):
                for s in (-1, 1):
                    ovale(4.0 * s, -4.8, 0.8, 1.1, "#F2BFA8")
                visage("#5E8E5E", "#A8622E")
                remplir(
                    trace(
                        (-4.2, -6.0),
                        (-4.8, -10.8, 0, -11.0),
                        (4.8, -10.8, 4.2, -6.0),
                        (3.4, -8.2, 1.6, -8.6),
                        (0.4, -7.6, -1.0, -8.6),
                        (-3.0, -8.4, -4.2, -6.0),
                    ),
                    "#D8823E",
                )
            cone = trace(
                (-4.4, -36.4), (0, -34.8, 4.4, -36.4), (0.3, -53.0), (-0.3, -53.0)
            )
            remplir(cone, degrade(-4, 0, 4, 0, "#FFFFFF", "#F6F2FF", "#B8C2F0"))
            for px, py, r in (
                (-1.6, -39.4, 1.3),
                (1.6, -42.0, 1.1),
                (-0.4, -45.8, 0.9),
            ):
                remplir(etoile(px, py, r, 0.42, 5), "#FFB82E")
            courbe(-4.4, -36.4, 0, -34.8, 4.4, -36.4, "#FFC22E", 0.6)

    # 1.8 -- Flocons, frise et drapeau -----------------------------------------

    def flocons():
        alea = random.Random(77)
        for _ in range(nombre(95)):
            x, y, r = (
                alea.uniform(0, 100),
                alea.uniform(4, 92),
                alea.uniform(0.14, 0.42),
            )
            ovale(x, y, r, r, rgba("#FFFFFF", 215))
        for x, y, r in (
            (29.0, 27.0, 1.1),
            (47.6, 37.0, 0.9),
            (95.0, 24.0, 1.3),
            (66.0, 90.0, 1.0),
            (4.0, 33.0, 1.0),
        ):
            for k in range(3):
                a = math.radians(60 * k + 10)
                ligne(
                    x - r * math.cos(a),
                    y - r * math.sin(a),
                    x + r * math.cos(a),
                    y + r * math.sin(a),
                    rgba("#FFFFFF", 230),
                    0.17,
                )

    def frise():
        """Chevaux de Dalécarlie et fleurs kurbits."""
        remplir(rect(-1, 93.4, 102, 8), "#FFF6E2")
        remplir(rect(-1, 93.0, 102, 0.7), "#FECC02")
        remplir(rect(-1, 93.7, 102, 0.36), "#006AA7")
        for i in range(9):
            x = 0.6 + 12.4 * i
            with repere(x, 99.6, 0.235):
                cheval = trace(
                    (-7.0, 0),
                    (-6.6, -9.0),
                    (-8.6, -13.0, -7.6, -16.0),
                    (-3.0, -17.6, 1.0, -16.0),
                    (2.6, -20.0, 4.6, -23.6),
                    (5.4, -26.0),
                    (7.0, -23.8),
                    (10.0, -22.4, 11.6, -18.8),
                    (11.4, -16.6, 9.4, -16.8),
                    (8.0, -17.8, 7.0, -17.6),
                    (6.8, -13.0, 6.4, -9.0),
                    (6.8, 0),
                    (2.8, 0),
                    (2.4, -7.0),
                    (-0.4, -8.0, -2.8, -7.0),
                    (-3.0, 0),
                )
                remplir(cheval, degrade(-8, 0, 10, 0, "#F2503E", "#E2342E", "#B21E2A"))
                courbe(1.4, -16.0, 3.0, -12.6, 6.8, -13.0, "#FFFFFF", 1.0)
                courbe(1.6, -15.0, 3.2, -11.0, 6.6, -11.4, "#2E8EC2", 0.9)
                remplir(
                    trace(
                        (-5.4, -16.4),
                        (-1, -17.8, 1.0, -15.8),
                        (0, -11.4, -2.6, -11.0),
                        (-5.4, -12.4, -5.4, -16.4),
                    ),
                    "#FFFFFF",
                )
                ovale(-2.4, -14.2, 1.7, 1.4, "#2E9E6E")
                ovale(-2.4, -14.2, 0.8, 0.7, "#FFC22E")
                courbe(4.8, -23.0, 2.6, -20.4, 2.2, -16.6, "#FFFFFF", 1.0)
                ovale(8.0, -20.6, 0.55, 0.55, "#1A1830")
            cx = x + 6.2  # kurbits
            for a, l, c in (
                (-150, 2.9, "#2E8EC2"),
                (-30, 2.9, "#2E8EC2"),
                (150, 2.6, "#2E9E6E"),
                (30, 2.6, "#2E9E6E"),
            ):
                feuille(cx, 97.2, a, l, 0.8, c, "#FFFFFF")
            corolle(cx, 97.0, 1.9, 7, 0, "#E2342E", "#FFC22E", 0.5)
            ovale(cx, 97.0, 0.6, 0.6, "#FFFFFF")

    def drapeau():
        l, h = 22.0, 13.75
        with cadre_drapeau(l, h):
            remplir(rect(0, 0, l, h), "#006AA7")
            remplir(rect(5 * l / 16, 0, l / 8, h), "#FECC02")
            remplir(rect(0, 0.4 * h, l, 0.2 * h), "#FECC02")

    # 1.9 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        aurore()
        hotel_de_ville(37.6, 55.2, 0.84)
        riddarholmen(55.6, 50.0, 0.86)
        vieille_ville()
        baie_gelee()
        rive_lointaine()
        foret()
        neige()
        halo(70, 77, 24, 11, "#6E84D2", 200)
        chevre(46.6, 79.0, 0.86, -1)
        halo(46, 81.4, 17, 1.6, "#7E92DA", 190)
        cloture(37.0, 80.8, 58.0, 80.4, 5)
        elan(79.2, 91.6, 0.84)
        bouvreuil(82.4, 40.6, 0.72)
        flocons()
        garcon_a_l_etoile(33.0, 91.6, 0.66)
        lucie(15.6, 91.8, 0.9)
        assombrir_bords("#060E3A", 105)
        frise()
        drapeau()
    finally:
        painter.restore()
