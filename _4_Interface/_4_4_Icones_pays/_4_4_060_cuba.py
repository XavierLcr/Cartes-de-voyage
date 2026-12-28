################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.060 – Cuba                                                               #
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


def draw_cuba_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    La Havane un jour de houle : la vague passe par-dessus le parapet du Malecón et le trio de son
    continue de jouer ; il sort un poisson de la trompette. Capitole, belle américaine turquoise,
    tocororo (l'oiseau national aux couleurs du drapeau) perché sur la contrebasse, fleurs de mariposa.
    Frise de carreaux de ciment.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (52.0, 45.0)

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

    # 1.2 -- Fin de journée houleuse sur La Havane -----------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 70),
            degrade(0, 0, 0, 64, "#2E4E8E", "#6E7EB2", "#F2A27E", "#FFD27E", "#FFF2B2"),
        )
        x, y = SOLEIL
        rayons(x, y, 24, 110, "#FFF2C2", 80)
        halo(x, y, 28, 26, "#FFF2B2", 250)
        ovale(x, y, 4.6, 4.6, "#FFFBE2")
        alea = random.Random(1902)
        for cx, cy, l, h in (
            (33.0, 21.0, 8.0, 3.6),
            (7.0, 24.0, 10.0, 4.6),
            (44.0, 10.0, 7.0, 3.0),
        ):
            nuage(cx, cy, l, h, "#FFF2D2", "#F2B29E", "#6E6EA2", alea, 24)

    def capitole(x, y, e):
        clair, ombre = "#FFF6DC", "#C29E92"
        with repere(x, y, e):
            remplir(
                rect(-10, -9, 20, 12), degrade(-10, 0, 10, 0, ombre, clair, "#FFFFFF")
            )
            for k in range(10):
                remplir(rect(-9.4 + 2.05 * k, -7.6, 0.8, 9), rgba("#A87E7E", 170))
            remplir(rect(-11, -10, 22, 1.4), "#FFFFFF")
            remplir(
                rect(-6.0, -17.6, 12, 7.8),
                degrade(-6, 0, 6, 0, ombre, clair, "#FFFFFF"),
            )
            for k in range(8):
                remplir(rect(-5.5 + 1.42 * k, -16.4, 0.7, 6.0), rgba("#8E6A72", 190))
            remplir(rect(-6.7, -18.4, 13.4, 1.2), "#FFFFFF")
            dome = trace(
                (-6.0, -18.4), (-6.0, -26.4, 0, -27.4), (6.0, -26.4, 6.0, -18.4)
            )
            remplir(dome, degrade(-6, 0, 6, 0, "#A8867E", "#F2D2A2", "#FFF6D2"))
            with decoupe(dome):
                for s in (-0.8, -0.5, -0.2, 0.2, 0.5, 0.8):
                    courbe(6 * s, -18, 6.2 * s, -25, 0, -28, rgba("#8E6A72", 160), 0.34)
            remplir(rect(-1.4, -30.0, 2.8, 3.0), clair)
            for d in (-0.8, 0.1):
                remplir(rect(d, -29.4, 0.6, 2.2), "#8E6A72")
            remplir(trace((-1.7, -30.0), (0, -33.6), (1.7, -30.0)), "#FFD27E")

    def immeuble(x1, x2, hauteur, mur, ombre, volet, etages, travees):
        """Façade à arcades, en perspective vers le bout du Malecón."""

        def point(u, v):
            x = x1 + (x2 - x1) * u
            recul = max(0.0, min(1.0, (x + 1) / 53))
            bas, haut = (
                77 - 12.6 * recul,
                77 - hauteur + (hauteur - 12.6 - 0.24 * hauteur) * recul,
            )
            return x, haut + (bas - haut) * v

        def pan(u1, v1, u2, v2, c):
            remplir(
                trace(point(u1, v1), point(u2, v1), point(u2, v2), point(u1, v2)), c
            )

        pan(0, 0, 1, 1, degrade(x1, 0, x2, 0, ombre, mur, mur))
        base = 0.72
        for k in range(travees):
            a, b = (k + 0.14) / travees, (k + 0.86) / travees
            p, q, r, s = (
                point(a, 1),
                point(a, base + 0.08),
                point(b, base + 0.08),
                point(b, 1),
            )
            m = point((a + b) / 2, base - 0.02)
            remplir(
                trace(p, q, (*m, *r), s),
                degrade(0, q[1], 0, p[1], "#5E3E5E", "#8E5E6E"),
            )  # arcade
            for n in range(etages):
                v = 0.07 + n * (base - 0.08) / etages
                w = v + 0.68 * (base - 0.08) / etages
                pan(a + 0.12 / travees, v, b - 0.12 / travees, w, volet)
                pan(
                    (a + b) / 2 - 0.02 / travees,
                    v,
                    (a + b) / 2 + 0.03 / travees,
                    w,
                    rgba("#FFFFFF", 160),
                )
                pan(a, w, b, w + 0.012, "#FFFBEA")
                if detail:
                    for t in range(6):
                        u = a + (b - a) * t / 5
                        trait(
                            trace(
                                point(u, w), point(u, w - 0.3 * (w - v)), ferme=False
                            ),
                            rgba("#3E2E4E", 190),
                            0.14,
                        )
                    trait(
                        trace(
                            point(a, w - 0.3 * (w - v)),
                            point(b, w - 0.3 * (w - v)),
                            ferme=False,
                        ),
                        rgba("#3E2E4E", 190),
                        0.18,
                    )
        for v, c in ((0.0, "#FFFBEA"), (base - 0.03, "#FFFBEA")):
            trait(trace(point(0, v), point(1, v), ferme=False), c, 0.7)

    def malecon():
        remplir(
            trace((-1, 76), (54, 63.6), (62, 66.0, 101, 72), (101, 101), (-1, 101)),
            degrade(0, 64, 0, 93, "#E2B28E", "#8E7E9E", "#5E5E86"),
        )
        for x1, x2, h, mur, ombre, volet, etages, travees in (
            (-1, 11.0, 44, "#F2A27E", "#C2665E", "#1E8E9E", 3, 2),
            (11.0, 20.0, 49, "#8EC6BE", "#4E8E9E", "#FFE9B2", 3, 2),
            (20.0, 28.6, 41, "#FFDC82", "#D29A4E", "#3E7EB2", 3, 2),
            (28.6, 36.0, 46, "#E29EBE", "#A8668E", "#FFF2D2", 3, 2),
            (36.0, 42.6, 38, "#B2D292", "#6E9E6E", "#C2523E", 3, 2),
            (42.6, 48.4, 44, "#FFC29E", "#C27E6E", "#2E8E8E", 3, 2),
            (48.4, 53.0, 36, "#A2BEE2", "#6E86B2", "#FFF2D2", 2, 1),
        ):
            immeuble(x1, x2, h, mur, ombre, volet, etages, travees)

    # 1.3 -- La vague ----------------------------------------------------------

    def vague():
        alea = random.Random(23)
        remplir(
            trace((52.6, 60.4), (101, 60), (101, 76), (60, 70), (52.6, 64.4)),
            degrade(0, 60, 0, 74, "#FFE2A2", "#2E8EA2"),
        )
        corps = trace(
            (101, 6),
            (88, -1, 70, 2.0),
            (50, 5.0, 41.0, 20.0),
            (38.6, 24.4, 39.0, 31.0),
            (44.0, 22.0, 55, 22.6),
            (70, 23.6, 75.0, 39.0),
            (79, 54, 66.0, 68.8),
            (80, 76, 101, 78),
        )
        remplir(
            corps, degrade(44, 8, 100, 74, "#8EF2DC", "#2EC2C2", "#0E86A2", "#0E4E7E")
        )
        with decoupe(corps):
            halo(56, 16, 24, 14, "#FFF2B2", 190)
            for k in range(16):  # filets d'eau qui suivent l'enroulement
                t = (k + 0.6) / 16
                c = rgba("#E2FFF2" if k % 2 else "#0E5E8E", 190 - 5 * k)
                trait(
                    trace(
                        (40.0 + 3 * t, 27 - 9 * t),
                        (47 + 6 * t, 20.6 - 17 * t, 58 + 6 * t, 21.4 - 18 * t),
                        (74 + 22 * t, 22 - 14 * t, 78 + 25 * t, 40 - 4 * t),
                        (82 + 22 * t, 58, 68 + 38 * t, 73),
                        ferme=False,
                    ),
                    c,
                    0.9 - 0.3 * t + 0.4 * (k % 3 == 0),
                )
        # Écume du rouleau : dentelle, puis griffes
        levre = lisser(
            [
                (101, 5.0),
                (86, 0.4),
                (70, 2.6),
                (54, 7.0),
                (45.6, 14.6),
                (41.0, 22.0),
                (39.0, 30.0),
            ],
            12,
        )
        dentelle, griffes, embruns = QPainterPath(), QPainterPath(), QPainterPath()
        n = len(levre)
        for k, (px, py) in enumerate(levre):
            t = k / (n - 1)
            r = 0.7 + 1.0 * t + 0.4 * math.sin(2.2 * k)
            dentelle.addEllipse(
                QPointF(px + 1.5 * t + 0.2, py + 1.1 + 0.5 * r), 1.25 * r, 1.1 * r
            )
            griffes.addEllipse(QPointF(px, py), r, r)
        with decoupe(corps):
            for k in range(34):  # filaments sous la lèvre
                px, py = levre[int((0.18 + 0.8 * k / 33) * (n - 1))]
                l = alea.uniform(4, 9.0)
                courbe(
                    px,
                    py,
                    px + 0.42 * l,
                    py + 0.3 * l,
                    px + 0.95 * l,
                    py + 0.1 * l + 1.0,
                    rgba("#F2FFFF", 170),
                    alea.uniform(0.3, 0.8),
                )
        for k in range(15):
            t = 0.36 + 0.64 * k / 14
            px, py = levre[int(t * (n - 1))]
            l = 3.6 + 3.6 * abs(math.sin(1.7 * k + 0.6)) + 0.6 * t
            a = math.radians(198 - 74 * t + 10 * math.sin(2.3 * k))
            bout = (px + l * math.cos(a), py + l * math.sin(a) + 0.34 * l)
            coude = (
                px + 0.72 * l * math.cos(a + 0.35),
                py + 0.72 * l * math.sin(a + 0.35),
            )
            griffes.addPath(ruban(lisser([(px, py), coude, bout], 6), (1.4, 1.0, 0.24)))
            for q in range(3):
                d = 1.25 + 0.3 * q
                e = 0.52 - 0.12 * q
                embruns.addEllipse(
                    QPointF(
                        px + d * l * math.cos(a + 0.2 * q - 0.1),
                        py + d * l * math.sin(a + 0.2 * q - 0.1) + 0.5 * l,
                    ),
                    e,
                    e,
                )
        for chemin, c in (
            (dentelle, "#A2EAE6"),
            (griffes, "#FFFFFF"),
            (embruns, "#FFFFFF"),
        ):
            chemin.setFillRule(Qt.FillRule.WindingFill)
            remplir(chemin, c)
        # Explosion contre le parapet
        boules, reflets_ecume = QPainterPath(), QPainterPath()
        for _ in range(60):
            x = alea.uniform(58, 101)
            y = 71.0 - 9 * alea.random() ** 1.6 + 0.10 * (x - 60)
            r = alea.uniform(1.4, 3.2)
            boules.addEllipse(QPointF(x, y), r, r)
            reflets_ecume.addEllipse(QPointF(x - 0.3, y - 0.5), 0.78 * r, 0.74 * r)
        for p, c in ((boules, "#A2E2E6"), (reflets_ecume, "#FFFFFF")):
            p.setFillRule(Qt.FillRule.WindingFill)
            remplir(p, c)

    def parapet():
        haut = trace(
            (53.4, 63.4), (62, 66.6, 101, 71.6), (101, 74.2), (62, 68.6, 53.4, 64.6)
        )
        face = trace(
            (53.4, 64.6), (62, 68.6, 101, 74.2), (101, 82), (64, 73.6, 53.4, 66.0)
        )
        remplir(face, degrade(54, 0, 101, 0, "#C29282", "#8E7286", "#6E5E7E"))
        remplir(haut, degrade(54, 0, 101, 0, "#FFE9C2", "#E2CACA"))
        for x, y, l in (
            (66, 69.4, 5.0),
            (78, 71.4, 6.4),
            (92, 74.0, 6.8),
        ):  # l'eau déborde
            remplir(
                trace(
                    (x - 0.5 * l, y - 1.2),
                    (x, y - 2.0, x + 0.5 * l, y - 0.4),
                    (x + 0.34 * l, y + 1.0, x + 0.3 * l, y + 5.0),
                    (x + 0.1 * l, y + 2.4, x, y + 6.4),
                    (x - 0.2 * l, y + 2.2, x - 0.34 * l, y + 3.8),
                    (x - 0.4 * l, y + 0.8, x - 0.5 * l, y - 1.2),
                ),
                rgba("#F2FFFF", 235),
            )

    def trottoir_mouille():
        alea = random.Random(8)
        for x, y, rx in ((50, 90.4, 26), (82, 86.0, 20), (22, 91.6, 24)):
            ovale(x, y, rx, 0.075 * rx + 0.5, rgba("#8EC2D2", 120))
        for _ in range(nombre(90)):
            x, y = alea.uniform(0, 100), alea.uniform(80, 92.6)
            ligne(
                x,
                y,
                x + alea.uniform(0.8, 3.4),
                y,
                rgba(
                    alea.choice(("#FFE9B2", "#FFFFFF", "#A2D2E2")),
                    alea.randint(90, 200),
                ),
                0.3,
            )

    # 1.4 -- La belle américaine -----------------------------------------------

    def roue(x, y, r):
        ovale(x, y, r, r, "#1E1A2A")
        ovale(x, y, 0.8 * r, 0.8 * r, "#FFFFFF")
        ovale(x, y, 0.52 * r, 0.52 * r, "#2E2A3E")
        ovale(
            x,
            y,
            0.46 * r,
            0.46 * r,
            degrade(x - r, y - r, x + r, y + r, "#FFFFFF", "#8E9EB2"),
        )
        ovale(x, y, 0.16 * r, 0.16 * r, "#D2304E")

    def americaine(x, y, e):
        turquoise, clair, nuit = "#1EB2BE", "#7EF2E2", "#0E6E8E"
        chrome = degrade(0, -10, 0, 0, "#FFFFFF", "#A2B2C6", "#F2F6FA")
        with repere(x, y, e):
            halo(19, 0.4, 23, 1.6, "#1E1A3E", 230)
            # Habitacle et chauffeur
            remplir(
                trace((10.6, -9.4), (14.6, -15.2), (26.4, -15.2), (30.4, -9.4)),
                "#2E3A5E",
            )
            remplir(
                trace((13.0, -9.4), (15.6, -14.6), (19.8, -14.6), (19.8, -9.4)),
                degrade(12, 0, 20, 0, "#A2E2EE", "#5E92B2"),
            )
            remplir(
                trace((21.0, -9.4), (21.0, -14.6), (25.6, -14.6), (28.2, -9.4)),
                degrade(21, 0, 28, 0, "#8ED2E2", "#4E7EA2"),
            )
            ovale(17.0, -11.8, 1.7, 1.9, "#9E623E")
            remplir(
                trace(
                    (14.4, -12.6),
                    (15.2, -14.6, 17.4, -14.4),
                    (19.0, -14.0, 18.8, -12.2),
                ),
                "#FFFBEA",
            )
            ovale(15.9, -11.9, 0.26, 0.34, "#1A1018")
            courbe(15.6, -10.8, 16.4, -10.2, 17.2, -10.8, "#5E2A26", 0.3)
            remplir(
                trace(
                    (13.6, -15.4),
                    (14.6, -17.4, 18, -17.4),
                    (24, -17.4),
                    (27.0, -17.4, 28.0, -15.0),
                    (27.2, -14.4),
                    (14.2, -14.4),
                ),
                degrade(0, -17.4, 0, -14.4, "#FFFFFF", "#D2DCE6"),
            )
            # Caisse
            caisse = trace(
                (0.6, -3.0),
                (-0.6, -6.6, 1.0, -8.2),
                (6.0, -9.8, 11.0, -9.8),
                (30.0, -9.6),
                (35.0, -10.0, 40.0, -12.6),
                (39.6, -8.4, 38.6, -3.0),
                (37, -2.0),
                (2, -2.0),
            )
            remplir(caisse, degrade(0, -12, 0, -2, clair, turquoise, nuit))
            remplir(
                trace(
                    (17.0, -7.2),
                    (30, -8.6, 39.4, -11.0),
                    (38.9, -5.4),
                    (28, -5.0, 17.0, -7.2),
                ),
                degrade(17, 0, 40, 0, "#FFFFFF", "#E2ECF2"),
            )
            trait(
                trace((1.0, -7.0), (17.0, -7.4), (30, -8.8, 39.4, -11.2), ferme=False),
                "#FFFFFF",
                0.44,
            )
            trait(
                trace((17.0, -7.2), (28, -5.0, 38.8, -5.4), ferme=False),
                "#FFFFFF",
                0.44,
            )
            for px in (12.4, 20.4):
                ligne(px, -9.4, px, -2.6, rgba(nuit, 200), 0.24)
            for px in (14.0, 22.0):
                ligne(px, -8.4, px + 1.8, -8.4, "#FFFFFF", 0.44)
            remplir(trace((-1.6, -4.4), (2.6, -4.6), (2.8, -2.4), (-1.2, -2.0)), chrome)
            remplir(
                trace(
                    (33.0, -5.4),
                    (39.8, -5.8),
                    (41.0, -5.6, 40.8, -4.2),
                    (40.8, -2.4, 39.6, -2.2),
                    (33.0, -2.0),
                ),
                chrome,
            )
            ligne(34.0, -3.6, 40.6, -3.9, "#7E92AE", 0.3)
            ovale(0.5, -7.0, 1.3, 1.5, "#FFFFFF")
            ovale(0.3, -7.0, 0.9, 1.1, "#FFF2A2")
            remplir(
                trace((39.0, -11.8), (40.4, -12.8), (40.0, -8.0), (38.8, -7.6)),
                "#E2203E",
            )
            for px in (7.6, 30.4):
                ovale(px, -3.6, 4.6, 4.5, "#1E1A2E")
                roue(px, -3.5, 3.6)

    # 1.5 -- Le trio -----------------------------------------------------------

    def membre(points, largeurs, couleur):
        """Bras ou jambe, articulation arrondie."""
        p = ruban(lisser(points, 8), largeurs)
        p.addEllipse(QPointF(*points[0]), largeurs[0], largeurs[0])
        p.setFillRule(Qt.FillRule.WindingFill)
        remplir(p, couleur)

    def jambes(pantalon, ombre, ecart):
        for s in (-1, 1):
            membre(
                [
                    (1.8 * s, -17),
                    ((1.6 + 0.4 * ecart) * s, -9),
                    ((1.8 + ecart) * s, -1.4),
                ],
                (2.7, 2.2, 1.7),
                degrade(-5, 0, 5, 0, ombre, pantalon),
            )
            px = (1.8 + ecart) * s
            remplir(
                trace(
                    (px - 1.6, -1.8),
                    (px + 1.6, -1.8),
                    (px + 1.8 + s, -0.6, px + 1.7 + s, 0.4),
                    (px - 1.7 + s, 0.4),
                    (px - 2.0, -0.6, px - 1.6, -1.8),
                ),
                "#FFFFFF",
            )
            remplir(
                trace(
                    (px + 0.4 + 1.2 * s, -1.0),
                    (px + 1.7 + s, -0.6),
                    (px + 1.7 + s, 0.4),
                    (px - 1.7 + s, 0.4),
                    (px - 1.4 + s, -0.5),
                ),
                "#3E2A3A",
            )

    def guayabera(clair, ombre):
        """Chemise à plis verticaux."""
        chemise = trace(
            (-3.0, -30.6),
            (0, -31.6, 3.0, -30.6),
            (6.0, -29.8, 5.8, -26),
            (5.0, -20, 5.6, -14.6),
            (0, -13.4, -5.6, -14.6),
            (-5.0, -20, -5.8, -26),
            (-6.0, -29.8, -3.0, -30.6),
        )
        remplir(chemise, degrade(-6, 0, 6, 0, ombre, clair, clair))
        for d in (-3.2, -2.4, 2.4, 3.2):
            ligne(d, -29.4, 1.05 * d, -15, rgba("#8E86A2", 120), 0.22)
        ligne(0, -29.6, 0, -14.6, rgba("#8E86A2", 150), 0.3)

    def paille(bande):
        """Canotier de paille."""
        remplir(
            trace((-3.4, -38.4), (-3.2, -42.4), (3.2, -42.4), (3.4, -38.4)),
            degrade(-3, 0, 3, 0, "#D2A25E", "#FFE9B2"),
        )
        remplir(rect(-3.4, -39.9, 6.8, 1.6), bande)
        ovale(0, -38.3, 6.6, 1.3, degrade(-7, 0, 7, 0, "#D2A25E", "#FFF2C6"))

    def visage(peau, ombre, moustache):
        """De face, yeux clos, ravi."""
        remplir(rect(-1.3, -33, 2.6, 3), ombre)
        for s in (-1, 1):
            ovale(4.0 * s, -35.0, 0.9, 1.2, ombre)
        ovale(0, -35.4, 4.0, 4.3, degrade(-4, 0, 4, 0, ombre, peau, peau))
        for s in (-1, 1):
            courbe(0.9 * s, -35.8, 1.8 * s, -36.8, 2.7 * s, -35.8, "#1E1018", 0.46)
            courbe(0.9 * s, -37.3, 1.8 * s, -37.9, 2.8 * s, -37.1, moustache, 0.5)
        remplir(
            trace((-0.6, -35.2), (-1.4, -33.8, 0, -33.6), (1.4, -33.8, 0.6, -35.2)),
            ombre,
        )
        remplir(
            trace(
                (-2.0, -32.9),
                (0, -32.5, 2.0, -32.9),
                (1.4, -31.2, 0, -31.2),
                (-1.4, -31.2, -2.0, -32.9),
            ),
            "#FFFFFF",
        )
        remplir(
            trace(
                (0, -33.4),
                (1.4, -33.9, 2.6, -32.8),
                (1.4, -32.7, 0, -32.8),
                (-1.4, -32.7, -2.6, -32.8),
                (-1.4, -33.9, 0, -33.4),
            ),
            moustache,
        )

    def trompettiste(x, y, e):
        """De profil, les joues gonflées."""
        peau, ombre, laiton = (
            "#8E563A",
            "#5E342E",
            degrade(4, -40, 18, -32, "#FFF2A2", "#F2B22E", "#C27E1E"),
        )
        with repere(x, y, e, 0, -1):
            halo(0, 0.4, 8, 1.1, "#1E1A3E", 220)
            jambes("#F2E6D2", "#C2A69E", 1.6)
            guayabera("#FF8E6E", "#D2564E")
            membre(
                [(-3.4, -28.4), (0.6, -25.0), (9.6, -33.6)], (2.3, 2.0, 1.2), "#DE6A58"
            )
            remplir(rect(-1.6, -33, 2.8, 3), ombre)
            ovale(0, -35.4, 4.1, 4.3, degrade(-4, 0, 5, 0, ombre, peau, "#A86E4A"))
            ovale(-1.2, -35.2, 0.9, 1.2, ombre)
            remplir(
                trace((3.6, -36.8), (6.0, -35.6, 5.0, -34.8), (3.8, -34.6)), "#A86E4A"
            )
            ovale(2.6, -33.6, 2.3, 2.1, radial(3.2, -34.4, 3, "#C28A5E", peau))
            courbe(1.6, -36.6, 2.6, -37.4, 3.4, -36.5, "#1E1018", 0.5)
            courbe(1.2, -38.0, 2.6, -38.6, 3.8, -37.6, "#F2EAE2", 0.5)
            paille("#1E4E9E")
            # Trompette
            with repere(4.8, -33.6, 1, -16):
                trait(trace((0, 0), (15, 0), ferme=False), "#C2821E", 1.0)
                trait(trace((0, -0.2), (15, -0.2), ferme=False), "#FFE27E", 0.5)
                trait(
                    trace(
                        (3.6, 0),
                        (3.0, 3.0, 5.0, 3.0),
                        (9.6, 3.0),
                        (11.6, 3.0, 11.0, 0),
                        ferme=False,
                    ),
                    "#E2A22E",
                    0.8,
                )
                for k in range(3):
                    remplir(
                        rect(5.6 + 1.5 * k, -2.0, 1.1, 5.4),
                        degrade(
                            5.6 + 1.5 * k, 0, 6.7 + 1.5 * k, 0, "#FFF2A2", "#D2922E"
                        ),
                    )
                    ovale(6.15 + 1.5 * k, -2.3, 0.6, 0.36, "#FFFFFF")
                remplir(
                    trace(
                        (13.4, -0.5),
                        (17.0, -0.8, 18.6, -3.4),
                        (18.6, 3.4),
                        (17.0, 0.8, 13.4, 0.5),
                    ),
                    laiton,
                )
                ovale(18.6, 0, 1.0, 3.4, "#A8661E")
                ovale(18.7, 0, 0.7, 2.7, "#6E3E1E")
                ovale(0, 0, 0.5, 0.9, "#FFE27E")
            membre(
                [(3.0, -28.0), (6.6, -24.4), (11.4, -33.0)],
                (2.4, 2.0, 1.2),
                degrade(0, -34, 0, -24, "#FF9E7E", "#F27E5E"),
            )
            ovale(11.6, -33.8, 1.6, 1.5, peau)
            for k in range(3):
                ligne(
                    10.6 + 1.5 * k,
                    -34.6,
                    11.0 + 1.45 * k,
                    -37.6 - 0.4 * k,
                    "#A86E4A",
                    0.95,
                )

    def contrebassiste(x, y, e):
        peau, ombre = "#D29A6E", "#9E623E"
        with repere(x, y, e):
            halo(4, 0.4, 13, 1.2, "#1E1A3E", 220)
            jambes("#4E4A6E", "#2E2A4A", 1.0)
            guayabera("#FFFFFF", "#C6CEE2")
            visage(peau, ombre, "#F2EEF2")
            paille("#D2203E")
            contrebasse(8.6, 1.0, 6)
            membre(
                [(4.6, -28.6), (9.0, -27.0), (12.8, -35.6)],
                (2.4, 2.0, 1.3),
                degrade(0, -36, 0, -26, "#E2E6F2", "#FFFFFF"),
            )
            ovale(12.9, -36.4, 1.7, 1.4, peau)
            for k in range(3):
                ligne(12.0, -37.2 + 0.9 * k, 14.2, -37.4 + 0.9 * k, "#E2AE82", 0.8)
            membre(
                [(-4.6, -28.6), (-6.8, -20.6), (6.6, -19.0)],
                (2.4, 2.1, 1.3),
                degrade(-7, 0, 6, 0, "#D2D8EA", "#FFFFFF"),
            )
            ovale(7.6, -18.9, 1.7, 1.4, peau)
            ligne(8.2, -18.4, 9.8, -16.8, "#E2AE82", 0.9)

    def contrebasse(x, y, angle):
        with repere(x, y, 1, angle):
            ligne(0, -2, 0, 0.6, "#2E2A3E", 0.6)

            def contour(t):
                return trace(
                    (0, -1.6),
                    (-7.8 * t, -1.6, -7.6 * t, -7.6),
                    (-7.2 * t, -11.0, -4.6 * t, -12.0),
                    (-4.2 * t, -14.4, -5.6 * t, -16.4),
                    (-6.8 * t, -20.6, -3.4 * t, -23.4),
                    (-1.6 * t, -24.6, -1.0 * t, -27.4),
                    (1.0 * t, -27.4),
                    (1.6 * t, -24.6, 3.4 * t, -23.4),
                    (6.8 * t, -20.6, 5.6 * t, -16.4),
                    (4.2 * t, -14.4, 4.6 * t, -12.0),
                    (7.2 * t, -11.0, 7.6 * t, -7.6),
                    (7.8 * t, -1.6, 0, -1.6),
                )

            remplir(contour(1.06), "#5E2A26")
            remplir(
                contour(0.96), degrade(-7, -24, 8, 0, "#FFB25E", "#D2702E", "#A2422A")
            )
            for s in (-1, 1):
                trait(
                    trace(
                        (3.0 * s, -15.0),
                        (2.0 * s, -14.4, 2.8 * s, -12.0),
                        (3.6 * s, -9.6, 2.6 * s, -9.0),
                        ferme=False,
                    ),
                    "#3E1A1E",
                    0.5,
                )
            remplir(
                trace((-0.8, -13.6), (0.8, -13.6), (0.6, -41.4), (-0.6, -41.4)),
                "#2E1E26",
            )
            remplir(
                trace((-2.0, -9.8), (0, -11.4, 2.0, -9.8), (1.6, -9.0), (-1.6, -9.0)),
                "#FFE2A2",
            )
            remplir(
                trace((-0.9, -8.6), (0.9, -8.6), (0.6, -4.0), (-0.6, -4.0)), "#2E1E26"
            )
            for d in (-0.45, -0.15, 0.15, 0.45):
                ligne(1.5 * d, -8.0, d, -41, rgba("#FFF2D2", 210), 0.12)
            remplir(
                trace((-0.9, -41), (0.9, -41), (1.0, -44.6), (-1.0, -44.6)), "#A2422A"
            )
            for s in (-1, 1):
                for k in range(2):
                    ligne(0, -42.0 - 1.6 * k, 2.4 * s, -42.4 - 1.6 * k, "#FFD25E", 0.5)
            ovale(0, -45.4, 1.6, 1.5, "#C25A2E")
            ovale(0, -45.4, 0.7, 0.66, "#6E2A22")

    def guitariste(x, y, e):
        peau, ombre = "#A8683E", "#6E3E2E"
        with repere(x, y, e):
            halo(0, 0.4, 9, 1.1, "#1E1A3E", 220)
            jambes("#E2D2BE", "#A88E92", 1.4)
            guayabera("#FFE27E", "#E2A23E")
            visage(peau, ombre, "#2E1E22")
            paille("#1E7E5E")
            with repere(-1.0, -18.4, 1, -34):
                caisse = trace(
                    (-7.4, 0),
                    (-7.4, -5.0, -3.0, -4.8),
                    (-0.4, -4.4, 0.8, -3.4),
                    (3.0, -4.4, 4.6, -3.2),
                    (6.0, -1.8, 6.0, 0),
                    (6.0, 1.8, 4.6, 3.2),
                    (3.0, 4.4, 0.8, 3.4),
                    (-0.4, 4.4, -3.0, 4.8),
                    (-7.4, 5.0, -7.4, 0),
                )
                trait(caisse, "#5E2A22", 0.9)
                remplir(caisse, degrade(-7, -4, 6, 4, "#FFD28E", "#E28E3E"))
                ovale(1.0, 0, 1.7, 1.7, "#4E1E22")
                trait(cercle(1.0, 0, 2.1), "#A2422A", 0.4)
                remplir(rect(-4.8, -1.5, 1.0, 3.0), "#4E1E22")
                remplir(rect(2.6, -0.85, 14.4, 1.7), "#3E2228")
                for k in range(6):
                    ligne(6.6 + 1.8 * k, -0.8, 6.6 + 1.8 * k, 0.8, "#FFE2A2", 0.18)
                for d in (-0.45, 0, 0.45):
                    ligne(-4.2, d, 17.4, d, "#FFFBEA", 0.13)
                remplir(
                    trace((16.8, -1.1), (20.4, -1.5), (20.4, 1.5), (16.8, 1.1)),
                    "#A2422A",
                )
                for k in range(3):
                    for s in (-1, 1):
                        ovale(17.6 + 1.1 * k, 1.7 * s, 0.4, 0.4, "#FFF2D2")
            membre(
                [(4.6, -28.6), (8.6, -21.4), (10.6, -25.4)],
                (2.4, 2.1, 1.3),
                degrade(0, -28, 0, -20, "#FFE27E", "#E2A83E"),
            )
            ovale(10.6, -26.0, 1.6, 1.5, peau)
            for k in range(3):
                ligne(
                    9.8 + 0.8 * k,
                    -26.0 - 0.3 * k,
                    9.2 + 0.8 * k,
                    -27.8 - 0.4 * k,
                    "#C2865A",
                    0.8,
                )
            membre(
                [(-4.6, -28.6), (-8.4, -21.0), (-1.0, -18.6)],
                (2.4, 2.1, 1.3),
                degrade(-8, 0, 0, 0, "#E2A83E", "#FFEC9E"),
            )
            ovale(0, -18.4, 1.7, 1.4, peau)

    def cercle(x, y, r):
        p = QPainterPath()
        p.addEllipse(QPointF(x, y), r, r)
        return p

    def poisson(x, y, e, angle):
        """Il sort de la trompette, plutôt surpris."""
        with repere(x, y, e, angle, -1):
            remplir(trace((-4.4, 0), (-8.6, -3.6), (-7.4, 0), (-8.6, 3.6)), "#FF7E3E")
            remplir(trace((-2.6, -2.4), (0, -5.4, 2.6, -2.2)), "#FF7E3E")
            corps = trace(
                (-5.0, 0),
                (-1.0, -4.0, 3.0, -2.8),
                (5.6, -1.6, 5.8, 0),
                (5.4, 1.8, 3.0, 2.8),
                (-1.0, 4.0, -5.0, 0),
            )
            remplir(corps, degrade(0, -3.4, 0, 3.4, "#F2384E", "#FF8E5E", "#FFE9C2"))
            remplir(trace((0.4, 0.6), (-2.6, 1.0), (-0.8, 2.6)), "#FFB25E")
            ovale(3.4, -0.9, 1.2, 1.2, "#FFFFFF")
            ovale(3.7, -0.9, 0.6, 0.64, "#1A1018")
            ovale(5.6, 0.5, 0.6, 0.8, "#8E1E2E")

    def jet(x, y):
        """Eau de mer soufflée par le pavillon."""
        remplir(
            trace(
                (x, y - 2.0),
                (x - 9, y - 12.6, x - 17, y - 9.6),
                (x - 24, y - 6.6, x - 25.6, y + 4),
                (x - 22, y - 3.6, x - 16, y - 5.0),
                (x - 8, y - 6.6, x + 0.6, y + 2.2),
            ),
            degrade(x - 26, 0, x, 0, rgba("#FFFFFF", 215), "#8EE2EE", "#E2FFFF"),
        )
        trait(
            trace(
                (x - 1, y - 0.6),
                (x - 9, y - 10.0, x - 16.6, y - 7.6),
                (x - 22, y - 5.6, x - 24.6, y + 1),
                ferme=False,
            ),
            "#FFFFFF",
            0.7,
        )

    def gouttes():
        alea = random.Random(61)
        grosses = QPainterPath()
        for _ in range(nombre(120)):
            x = alea.uniform(30, 100)
            y = alea.uniform(26, 80) if x > 44 else alea.uniform(30, 60)
            r = alea.uniform(0.18, 0.62)
            grosses.addEllipse(QPointF(x, y), 0.8 * r, r)
        for x, y, r in (
            (2.4, 60.4, 0.8),
            (4.8, 64.0, 0.6),
            (1.6, 66.4, 0.7),
            (8.4, 52.0, 0.5),
            (17.4, 40.0, 0.7),
            (22.0, 41.6, 0.5),
            (11.0, 41.4, 0.6),
            (5.0, 46.6, 0.6),
        ):
            grosses.addEllipse(QPointF(x, y), 0.8 * r, r)
        remplir(grosses, rgba("#F2FFFF", 230))

    def tocororo(x, y, e):
        """Couronne bleue, gorge blanche, ventre rouge."""
        with repere(x, y, e):
            remplir(
                trace(
                    (0.6, -2.4),
                    (4.6, 5.4),
                    (6.0, 4.6),
                    (6.4, 6.0),
                    (8.0, 4.4),
                    (3.0, -4.0),
                ),
                degrade(0, -3, 6, 6, "#1E6E6E", "#2E4E8E"),
            )
            remplir(
                trace(
                    (-2.6, -5.8),
                    (-3.8, -1.4, -0.6, 1.0),
                    (3.2, 0.4, 3.8, -3.4),
                    (3.4, -7.0, 0.6, -8.0),
                ),
                "#FFFFFF",
            )
            remplir(
                trace(
                    (-3.1, -3.0),
                    (-2.8, 0, -0.6, 1.0),
                    (3.0, 0.6, 3.7, -2.6),
                    (0, -1.6, -3.1, -3.0),
                ),
                "#E2203E",
            )
            remplir(
                trace(
                    (0.2, -7.4),
                    (4.2, -7.0, 4.6, -1.6),
                    (4.0, 0.4, 2.8, 0.6),
                    (0.2, -3.0, 0.2, -7.4),
                ),
                degrade(0, -7, 4, 0, "#2EB28E", "#1E6E6E"),
            )
            for k in range(3):
                ligne(
                    1.8 + 0.7 * k,
                    -3.6 + 1.1 * k,
                    3.4 + 0.4 * k,
                    -4.0 + 1.1 * k,
                    "#FFFFFF",
                    0.34,
                )
            ovale(-0.9, -8.6, 2.8, 2.6, degrade(0, -11, 0, -6, "#2E5EC2", "#1E3E8E"))
            ovale(-1.6, -8.8, 0.8, 0.8, "#E2304E")
            ovale(-1.6, -8.8, 0.46, 0.46, "#12101A")
            remplir(
                trace((-3.4, -9.4), (-5.4, -8.6, -5.6, -7.0), (-4.2, -7.0, -3.0, -7.2)),
                "#E2384E",
            )
            for d in (-0.8, 0.8):
                ligne(d, 0.8, d, 1.9, "#8E5A4E", 0.4)

    def mariposa():
        """Papillons blancs du gingembre."""
        for x, y, a, l in (
            (97.6, 92, -112, 13),
            (99.4, 92, -84, 14),
            (95.4, 92.6, -146, 9),
            (101, 92, -128, 17),
        ):
            feuille(x, y, a, l, 0.24 * l, "#2E8E5E", "#A2E28E")
        for x, y, r in ((96.4, 85.6, 2.6), (99.4, 80.6, 2.2), (92.0, 90.0, 2.0)):
            for a in (-150, -30, 90, 200, -20):
                with repere(x, y, 1, a):
                    remplir(
                        trace(
                            (0, 0),
                            (0.5 * r, -0.8 * r, 1.3 * r, -0.3 * r),
                            (1.5 * r, 0.3 * r, 0.9 * r, 0.44 * r),
                            (0.4 * r, 0.4 * r, 0, 0),
                        ),
                        degrade(0, 0, 1.4 * r, 0, "#FFF2A2", "#FFFFFF"),
                    )
            ligne(x, y, x - 0.5 * r, y - 1.2 * r, "#FFB23E", 0.4)

    # 1.6 -- Frise et drapeau --------------------------------------------------

    def frise():
        """Carreaux de ciment."""
        creme, brique, bleu, or_ = "#FFF2DC", "#C2482E", "#1E6E8E", "#E2A23E"
        remplir(rect(-1, 92.9, 102, 8), creme)
        c = 7.15
        for k in range(15):
            x, y = c * (k + 0.5) - 3.6, 93.2 + c / 2
            for i, s in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
                coin = QPainterPath()
                coin.moveTo(x + i * c / 2, y + s * c / 2)
                coin.lineTo(x + i * (c / 2 - 2.0), y + s * c / 2)
                coin.quadTo(
                    x + i * (c / 2 - 1.9),
                    y + s * (c / 2 - 1.9),
                    x + i * c / 2,
                    y + s * (c / 2 - 2.0),
                )
                remplir(coin, bleu)
            for q in range(4):
                with repere(x, y, 1, 90 * q):
                    remplir(
                        trace((0, 0), (1.5, -1.3, 3.3, 0), (1.5, 1.3, 0, 0)),
                        brique if k % 2 else bleu,
                    )
                    remplir(
                        trace((0.5, 0), (1.5, -0.6, 2.5, 0), (1.5, 0.6, 0.5, 0)), or_
                    )
                with repere(x, y, 1, 90 * q + 45):
                    remplir(
                        trace((0.4, 0), (1.4, -0.6), (2.6, 0), (1.4, 0.6)),
                        or_ if k % 2 else brique,
                    )
            ligne(x + c / 2, 92.9, x + c / 2, 100, rgba("#8E6E5E", 150), 0.2)
        ligne(-1, 92.9, 101, 92.9, or_, 0.5)

    def drapeau():
        l, h = 25.2, 12.6
        with cadre_drapeau(l, h):
            for k in range(5):
                painter.fillRect(
                    QRectF(0, k * h / 5, l, h / 5),
                    QColor("#FFFFFF" if k % 2 else "#002A8F"),
                )
            remplir(trace((0, 0), (0.433 * l, h / 2), (0, h)), "#CB1515")
            remplir(etoile(0.145 * l, 0.5 * h, 0.165 * h, 0.382, 5, -90), "#FFFFFF")

    # 1.7 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        capitole(31.6, 50.6, 0.92)
        malecon()
        vague()
        parapet()
        trottoir_mouille()
        americaine(-4.0, 90.6, 0.92)
        gouttes()
        trompettiste(47.0, 91.0, 0.96)
        jet(27.2, 53.0)
        poisson(13.4, 45.6, 1.0, 14)
        contrebassiste(61.6, 91.4, 0.98)
        guitariste(83.6, 91.0, 0.96)
        tocororo(74.6, 45.0, 0.86)
        mariposa()
        assombrir_bords("#2E1E4E", 70)
        frise()
        drapeau()
    finally:
        painter.restore()
