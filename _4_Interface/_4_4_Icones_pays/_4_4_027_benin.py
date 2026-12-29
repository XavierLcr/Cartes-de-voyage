################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.027 – Bénin                                                              #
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


def draw_benin_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    Carrefour animé à Ganvié, la « Venise de l'Afrique », cité lacustre bâtie sur pilotis au milieu
    du lac Nokoué. Pour régler la circulation des pirogues, on a fait appel à un Zangbéto : cette
    grande meule de raphia qui tournoie est, dans la tradition vodoun, le gardien de la nuit,
    l'ancêtre du policier. Et qui se cache dessous ? Personne, dit-on… sauf, aujourd'hui, un
    caneton qui a le tournis. Une marchande passe avec ses ananas pain de sucre, des écoliers
    rentrent avec leur chèvre et un python royal, sacré à Ouidah, regarde le spectacle. Frise
    inspirée des toiles appliquées d'Abomey, aux emblèmes des anciens rois.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (72.0, 14.0)

    PEAUX = ("#8E5A40", "#6E4232", "#A26A4A")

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

    def vers_soleil(x, y):
        """Direction unitaire du point vers le soleil."""
        dx, dy = SOLEIL[0] - x, SOLEIL[1] - y
        n = math.hypot(dx, dy) or 1
        return dx / n, dy / n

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

    # 1.2 -- Le matin sur le lac Nokoué ----------------------------------------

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
            degrade(0, 0, 0, 50, "#3EB6C2", "#8EDECE", "#FFF2B2", "#FFD68A"),
        )
        halo(72, 14, 40, 30, "#FFFFE6", 235)
        ovale(72, 14, 5.0, 5.0, "#FFFFF2")
        alea = random.Random(5)
        for x, y, l, h in (
            (36.0, 8.0, 9.0, 2.6),
            (90.0, 7.6, 9.0, 2.6),
            (8.0, 24.0, 9.0, 2.6),
            (60.0, 28.0, 12.0, 3.0),
        ):
            nuage(x, y, l, h, "#FFFFFF", "#FFF6E2", "#8ECEC6", alea, 16)
        volee([(80, 20, 0.9), (84.4, 18.2, 0.7), (76.6, 22.6, 0.6)], "#3E6E7E")

    def lac():
        remplir(
            trace((-3, 44), (30, 43.4, 70, 44), (104, 43.4), (104, 95), (-3, 95)),
            degrade(0, 44, 0, 93, "#FFE2A2", "#7ED2B6", "#2EA69E", "#0E6E7E"),
        )
        alea = random.Random(6)
        remplir(
            trace(
                (-3, 44.6),
                (12, 42.6),
                (30, 43.8),
                (50, 42.8),
                (70, 43.8),
                (88, 42.4),
                (104, 43.6),
                (104, 45),
                (-3, 45),
            ),
            "#5EAE82",
        )
        vagues(46, 93, ("#FFFFFF", "#D2F6DE", "#0E7E82"), alea, 300)
        reflets(72, 45, 62, ("#FFFFE6", "#FFE68E"), alea, 90, 1.2)

    def case(x, y, e, mur, volet, toit, graine):
        """Maison sur pilotis ; origine au ras de l'eau, au milieu."""
        with repere(x, y, e):
            alea = random.Random(graine)
            halo(0, 0.8, 11, 1.4, "#0E5E62", 150)
            for k in range(5):
                u = -7.4 + 3.7 * k
                ligne(u, -5.6, u + 0.3, 1.0, "#5E3E3A", 0.7)
                ligne(u, 1.6, u + 0.3, 3.6, rgba("#3E4E4E", 110), 0.6)
            ligne(-7.4, -1.0, -3.7, -4.8, "#5E3E3A", 0.4)
            ligne(7.4, -1.0, 3.7, -4.8, "#5E3E3A", 0.4)
            remplir(
                rect(-9.6, -6.6, 19.2, 1.3),
                degrade(0, -6.6, 0, -5.3, "#D2A26E", "#8E5E46"),
            )
            remplir(
                rect(-7.0, -14.0, 14.0, 7.6),
                degrade(
                    -7,
                    0,
                    7,
                    0,
                    mix(mur, "#FFFFFF", 0.25),
                    mur,
                    mix(mur, "#3E2E4E", 0.22),
                ),
            )
            for k in range(8):
                ligne(
                    -7 + 1.75 * k, -14, -7 + 1.75 * k, -6.4, rgba("#3E2E4E", 70), 0.18
                )
            remplir(rect(-1.3, -12.0, 2.6, 5.6), "#4E2E3A")
            for u in (-5.6, 3.0):
                remplir(rect(u, -11.6, 2.6, 2.6), "#4E2E3A")
                remplir(rect(u - 1.0, -11.8, 1.0, 3.0), volet)
                remplir(rect(u + 2.6, -11.8, 1.0, 3.0), volet)
            # Toit de paille ou de tôle
            t = trace((-9.6, -12.6), (-5.2, -20.0), (5.2, -20.0), (9.6, -12.6))
            remplir(
                t,
                degrade(
                    0,
                    -20,
                    0,
                    -12.6,
                    mix(toit, "#FFFFFF", 0.35),
                    toit,
                    mix(toit, "#3E2230", 0.35),
                ),
            )
            with decoupe(t):
                for k in range(nombre(44)):
                    u = alea.uniform(-9, 9)
                    ligne(
                        0.6 * u,
                        -20,
                        u + alea.uniform(-0.3, 0.3),
                        -12.4,
                        rgba(alea.choice(("#FFF2C2", "#6E4632")), 130),
                        0.22,
                    )
            for k in range(20):
                u = -9.4 + 0.99 * k
                ligne(
                    u,
                    -12.8,
                    u,
                    -12.2 + alea.uniform(0, 0.8),
                    mix(toit, "#5E3E32", 0.3),
                    0.5,
                )

    def village():
        for x, y, e, m, v, t, g in (
            (47, 45.6, 0.32, "#F2A65E", "#2E8E8E", "#C29A5E", 1),
            (57, 46.0, 0.36, "#8ECEC2", "#E2503E", "#B28A56", 2),
            (38, 46.8, 0.42, "#F2D27E", "#3E6EA2", "#C29A5E", 3),
            (66, 47.4, 0.46, "#F28E7E", "#FFE68E", "#B28A56", 4),
        ):
            case(x, y, e, m, v, t, g)
        case(26.0, 51.6, 0.78, "#5EC2AE", "#F2A62E", "#C2965A", 5)
        case(78.6, 51.6, 0.8, "#F2B24E", "#2E8EA2", "#B28652", 6)
        case(8.0, 59.4, 1.1, "#F27E5E", "#FFE28E", "#D2A25E", 7)
        case(95.0, 59.0, 1.08, "#6EB2E2", "#E2304A", "#C2965A", 8)

    def python_royal():
        """Enroulé autour d'un pilotis, tête curieuse."""
        spires = [58.0 - 3.3 * k for k in range(5)]

        def corps(points, r1, r2, c, taches=True):
            axe = lisser(points, 10)
            remplir(ruban(axe, (r1, r2)), c)
            if taches:
                for a, b in axe[2:-1:5]:
                    ovale(a, b, 0.92, 0.7, "#E2B27A")
                    ovale(a, b, 0.4, 0.28, "#8E5E42")

        for h in spires:  # demi-spires derrière le poteau
            corps(
                [(86.0, h - 0.9), (83.4, h - 2.0), (80.9, h - 2.5)],
                1.3,
                1.3,
                "#3A2428",
                False,
            )
        corps(
            [(86.0, 43.9), (85.6, 41.8), (82.6, 40.6), (79.6, 41.2), (77.0, 40.7)],
            1.6,
            1.4,
            "#4E3230",
        )
        ligne(83.2, 36.0, 83.6, 63.0, "#6E4A3E", 1.5)
        ligne(82.8, 36.0, 83.2, 63.0, "#B28662", 0.5)
        remplir(
            ruban(
                lisser([(81.0, 59.0), (80.2, 60.6), (80.9, 62.4), (80.0, 63.8)], 8),
                (1.4, 0.8, 0.2),
            ),
            "#4E3230",
        )
        for h in spires:
            corps(
                [(80.9, h + 0.9), (83.4, h + 0.5), (86.0, h - 0.9)],
                1.62,
                1.62,
                "#4E3230",
            )
            courbe(80.7, h + 2.5, 83.4, h + 2.2, 86.2, h + 0.7, "#2E1C22", 0.22)
        remplir(
            trace(
                (78.6, 39.0),
                (76.4, 37.8, 73.6, 39.4),
                (72.2, 40.8, 73.8, 42.0),
                (76.6, 43.2, 78.6, 42.2),
            ),
            degrade(0, 38.4, 0, 42.8, "#7E5240", "#4E3230"),
        )
        ovale(75.8, 39.9, 0.86, 0.92, "#FFF2A2")
        ovale(75.5, 39.9, 0.36, 0.6, "#1E1420")
        courbe(73.6, 41.4, 75.0, 42.3, 76.8, 41.5, "#FFD2B2", 0.26)
        for d in (-0.7, 0.5):
            courbe(73.0, 41.0, 71.6, 41.0, 70.6, 41.0 + d, "#E2304A", 0.26)

    # 1.3 -- Le Zangbéto -------------------------------------------------------

    def meule(x, y, e):
        """Meule de raphia qui tournoie ; origine au milieu de l'ourlet, haute de 44."""
        tons = (
            "#F2C25E",
            "#E2A23E",
            "#FFDE8E",
            "#8E3EA2",
            "#B25EC2",
            "#2E9E6A",
            "#5EC27E",
            "#E2403E",
            "#FF7E5E",
        )

        def bande(t):
            """Paille naturelle coupée de larges bandes teintes, en spirale."""
            t %= 1.0
            return (
                (0, 1, 2)
                if t < 0.4
                else (
                    (3, 4)
                    if t < 0.6
                    else (0, 2) if t < 0.72 else (5, 6) if t < 0.88 else (7, 8)
                )
            )

        def demi(h):
            """Demi-largeur de la meule à la hauteur h, évasée vers l'ourlet."""
            return (
                13.4 * (1 - min(1.0, h / 45.0) ** 2.1) ** 0.62
                + 3.4 * max(0.0, 1 - h / 14.0) ** 2
            )

        alea = random.Random(15)
        with repere(x, y, e):
            profil = [(-0.78 * demi(h), -h) for h in range(3, 45, 3)]
            remplir(
                trace(*profil, (0, -45), *[(-a, b) for a, b in profil[::-1]]), "#A2662A"
            )
            rangs = 11
            for j in range(rangs):  # de l'ourlet vers le sommet
                t = j / (rangs - 1)
                haut = 9.0 + 35.6 * t
                l = 10.6 - 3.0 * t
                lots = {}
                n = nombre(66 - 34 * t) if detail else 28
                for k in range(n):
                    u = -1 + 2 * (k + 0.5) / n + alea.uniform(-0.02, 0.02)
                    ya = -haut + 1.4 * (1 - u * u)
                    yb = ya + l * alea.uniform(0.85, 1.1)
                    xa, xb = (
                        u * demi(haut),
                        u * demi(max(0.0, -yb)) * 1.05 + 0.8 + 1.6 * (1 - t) ** 3,
                    )
                    c = alea.choice(bande(0.55 * u + 0.5 * t + 0.3))
                    lot = lots.setdefault(c, QPainterPath())
                    lot.setFillRule(Qt.FillRule.WindingFill)
                    w = 0.44 if detail else 0.9
                    lot.addPath(
                        trace(
                            (xa - 0.6 * w, ya),
                            (xa - w, 0.5 * (ya + yb), xb, yb),
                            (xa + 1.8 * w, 0.5 * (ya + yb), xa + 0.6 * w, ya),
                        )
                    )
                for c, lot in lots.items():
                    remplir(lot, tons[c])
            halo(-4, -24, 6, 17, "#FFFFFF", 60)
            halo(9, -18, 6, 18, "#4E1E2E", 70)
            for k in range(13):  # toupet noué au sommet
                a = math.radians(-160 + 11.7 * k)
                plume(0, -44.0, math.degrees(a), 6.0, 0.66, tons[(0, 7, 2, 4)[k % 4]])
            remplir(
                trace(
                    (-2.3, -44.4),
                    (0, -43.5, 2.3, -44.4),
                    (2.7, -43.0),
                    (0, -42.0, -2.7, -43.0),
                ),
                "#C2283E",
            )

    def tourbillon(x, y):
        """Traits de rotation, devant et derrière."""
        for rx, ry, dy, a1, a2 in (
            (20.5, 4.2, -4.0, 20, 100),
            (18.4, 3.6, -12.0, 10, 84),
            (15.0, 3.0, -22.0, 14, 90),
            (20.5, 4.2, -4.0, 205, 236),
            (18.4, 3.6, -12.0, 196, 226),
        ):
            p = trace(
                *[
                    (
                        x + rx * math.cos(math.radians(a)),
                        y + dy + ry * math.sin(math.radians(a)),
                    )
                    for a in range(a1, a2, 6)
                ],
                ferme=False
            )
            trait(p, rgba("#FFFFFF", 225), 0.62)

    def caneton(x, y, e):
        """Pris dans le tourbillon, les yeux en spirale."""
        with repere(x, y, e, 6):
            for s in (-1, 1):
                ligne(1.0 * s, -0.6, 1.3 * s, 0.6, "#F28E2E", 0.6)
                ovale(1.6 * s, 0.7, 1.1, 0.42, "#F28E2E")
            ovale(
                0,
                -2.6,
                3.3,
                2.7,
                radial(-1, -3.6, 4.6, "#FFF6A2", "#FFD63E", "#F2B22E"),
            )
            for s in (-1, 1):
                plume(2.4 * s, -3.2, 90 - 62 * s, 2.8, 0.9, "#FFC62E")
            ovale(
                0,
                -6.6,
                2.9,
                2.7,
                radial(-0.8, -7.6, 4.0, "#FFF6A2", "#FFD63E", "#F2B22E"),
            )
            for s in (-1, 1):
                ovale(1.15 * s, -7.0, 1.0, 1.05, "#FFFFFF")
                p = trace(
                    *[
                        (
                            1.15 * s + 0.017 * k * math.cos(0.42 * k),
                            -7.0 + 0.017 * k * math.sin(0.42 * k),
                        )
                        for k in range(44)
                    ],
                    ferme=False
                )
                trait(p, "#3E2A32", 0.22)
            remplir(
                trace((-1.3, -5.7), (0, -6.4, 1.3, -5.7), (0, -4.6, -1.3, -5.7)),
                "#F28E2E",
            )
            ligne(-1.0, -5.65, 1.0, -5.65, "#A2521E", 0.2)
            for k in range(3):
                courbe(
                    0.1 * k,
                    -9.2,
                    0.6 * (k - 1),
                    -10.2,
                    0.9 * (k - 1),
                    -10.4,
                    "#FFC62E",
                    0.36,
                )

    def etoiles_du_tournis(x, y):
        for a in (190, 250, 310):
            u, w = 6.4 * math.cos(math.radians(a)), 3.4 * math.sin(math.radians(a))
            remplir(etoile(x + u, y + w, 1.15), "#FFFFFF")
            remplir(etoile(x + u, y + w, 0.72), "#FFC62E")

    # 1.4 -- Les pirogues ------------------------------------------------------

    def pirogue(l, c1, c2, motif):
        """Coque effilée vue de côté, demi-longueur l."""
        halo(0, 3.0, 1.06 * l, 1.8, "#0E4E52", 170)
        p = trace(
            (-l, -2.6),
            (-0.7 * l, 0.4, 0, 0.4),
            (0.7 * l, 0.4, l, -2.6),
            (0.86 * l, 3.4, 0.6 * l, 3.6),
            (-0.6 * l, 3.6),
            (-0.86 * l, 3.4, -l, -2.6),
        )
        remplir(
            p,
            degrade(
                0, -2, 0, 3.6, mix(c1, "#FFFFFF", 0.25), c1, mix(c1, "#1E1E3E", 0.4)
            ),
        )
        with decoupe(p):
            n = int(2 * l / 3.2)
            for k in range(n):
                u = -l + 3.2 * k + 1.6
                if motif:
                    remplir(
                        trace((u, 0.9), (u + 0.9, 1.8), (u, 2.7), (u - 0.9, 1.8)), c2
                    )
                else:
                    remplir(trace((u - 1.2, 2.6), (u, 1.0), (u + 1.2, 2.6)), c2)
        trait(
            trace(
                (-l, -2.6),
                (-0.7 * l, 0.4, 0, 0.4),
                (0.7 * l, 0.4, l, -2.6),
                ferme=False,
            ),
            mix(c1, "#FFFFFF", 0.55),
            0.6,
        )
        for u in (-0.72 * l, -0.2 * l, 0.34 * l, 0.8 * l):
            courbe(u - 2.4, 3.8, u, 4.6, u + 2.4, 3.8, "#FFFFFF", 0.36)

    def visage(x, y, r_, peau, regard, bouche="sourire", femme=False):
        """Tête de face, regard orientable."""
        with repere(x, y, r_ / 3.0):
            for s in (-1, 1):
                ovale(3.0 * s, 0.2, 0.7, 0.95, mix(peau, "#2E1420", 0.2))
            ovale(
                0,
                0,
                3.0,
                3.4,
                radial(
                    -0.8,
                    -1.2,
                    5.0,
                    mix(peau, "#FFD2A2", 0.24),
                    peau,
                    mix(peau, "#2E1420", 0.24),
                ),
            )
            for s in (-1, 1):
                ovale(1.2 * s, -0.4, 0.86, 0.92, "#FFFFFF")
                ovale(
                    1.2 * s + 0.32 * regard[0],
                    -0.4 + 0.32 * regard[1],
                    0.48,
                    0.56,
                    "#1E1016",
                )
                ovale(
                    1.2 * s + 0.32 * regard[0] + 0.14,
                    -0.62 + 0.32 * regard[1],
                    0.17,
                    0.18,
                    "#FFFFFF",
                )
                courbe(
                    1.2 * s - 0.8,
                    -1.9,
                    1.2 * s,
                    -2.7,
                    1.2 * s + 0.8,
                    -1.9,
                    "#2E1620",
                    0.3,
                )
                if femme:
                    ovale(2.9 * s, 1.5, 0.36, 0.5, "#FFD23E")
            ovale(0, 0.7, 0.55, 0.42, mix(peau, "#2E1420", 0.3))
            if bouche == "sourire":
                remplir(
                    trace(
                        (-1.3, 1.5),
                        (0, 2.0, 1.3, 1.5),
                        (1.0, 2.8, 0, 2.8),
                        (-1.0, 2.8, -1.3, 1.5),
                    ),
                    "#FFFFFF",
                )
                trait(
                    trace(
                        (-1.3, 1.5),
                        (-1.0, 2.8, 0, 2.8),
                        (1.0, 2.8, 1.3, 1.5),
                        ferme=False,
                    ),
                    "#8E2A36",
                    0.26,
                )
            else:
                ovale(0, 2.0, 0.72, 0.8, "#6E1A2A")

    def ananas(x, y, e, angle=0.0):
        """Ananas pain de sucre, vert et or."""
        with repere(x, y, e, angle):
            for a, l in ((-140, 2.6), (-40, 2.6), (-120, 3.2), (-60, 3.2), (-90, 3.8)):
                plume(0, -2.2, a, l, 0.62, "#3E9E5E" if l < 3 else "#6EC26E")
            p = trace(
                (-1.6, 1.8),
                (-2.2, -2.4, 0, -2.6),
                (2.2, -2.4, 1.6, 1.8),
                (0, 2.6, -1.6, 1.8),
            )
            remplir(p, degrade(-2, 0, 2, 0, "#FFD25E", "#E2A23E"))
            with decoupe(p):
                for k in range(-4, 5):
                    ligne(-3 + k, -3, 1.6 + k, 3, "#8E8E3E", 0.24)
                    ligne(3 + k, -3, -1.6 + k, 3, "#8E8E3E", 0.24)

    def marchande():
        """Grand chapeau de paille, pagne en wax, pirogue pleine d'ananas et de tomates."""
        peau = PEAUX[0]
        # Buste et bras à la pagaie
        ligne(9.6, -21.0, 13.0, 4.0, "#8E5A3E", 0.9)
        ligne(9.3, -21.0, 12.7, 4.0, "#D2A272", 0.3)
        robe = trace(
            (-4.0, -16.0),
            (0, -17.4, 4.0, -16.0),
            (5.4, -8.0, 6.4, 0.6),
            (-6.4, 0.6),
            (-5.4, -8.0, -4.0, -16.0),
        )
        remplir(robe, degrade(-6, 0, 6, 0, "#1E5EAE", "#2E8ED2", "#1E4E9E"))
        with decoupe(robe):
            for i in range(4):
                for j in range(5):
                    u, w = -5.4 + 3.6 * i + 1.8 * (j % 2), -15.0 + 3.6 * j
                    ovale(u, w, 1.35, 1.35, "#FFC62E")
                    ovale(u, w, 0.9, 0.9, "#E2403E")
                    ovale(u, w, 0.4, 0.4, "#FFF2D2")
        membre(
            [(-3.4, -14.6), (-5.4, -9.6), (-0.6, -6.6)],
            (1.5, 1.2, 0.95),
            mix(peau, "#2E1420", 0.2),
        )
        for pts in ([(3.4, -14.8), (7.4, -11.4), (10.2, -14.4)],):
            membre(pts, (1.5, 1.2, 0.95), peau)
        membre(
            [(-0.6, -6.6), (6.0, -7.0), (11.0, -7.6)],
            (0.95, 0.9, 0.85),
            mix(peau, "#2E1420", 0.12),
        )
        ovale(10.3, -14.6, 1.15, 1.15, peau)
        ovale(11.2, -7.6, 1.15, 1.1, peau)
        for s in (-1, 1):  # manches bouffantes
            ovale(3.7 * s, -14.8, 2.2, 2.0, "#2E8ED2")
            ovale(3.7 * s, -14.8, 0.8, 0.8, "#FFC62E")
        membre([(0, -16.6), (0, -18.6)], (1.2, 1.1), mix(peau, "#2E1420", 0.2))
        visage(0.2, -21.4, 3.1, peau, (0.8, -0.8), "sourire", True)
        remplir(
            trace(
                (-9.4, -23.2),
                (0, -26.0, 9.4, -23.2),
                (4.0, -22.6, 0, -22.7),
                (-4.0, -22.6, -9.4, -23.2),
            ),
            "#A26E3E",
        )
        remplir(
            trace(
                (-9.6, -23.4),
                (-4.4, -25.6, -3.4, -29.4),
                (0, -31.0, 3.4, -29.4),
                (4.4, -25.6, 9.6, -23.4),
                (0, -25.8, -9.6, -23.4),
            ),
            degrade(-9, 0, 9, 0, "#FFE6A2", "#F2C67E", "#C28E52"),
        )
        for q in (0.4, 0.7):
            courbe(
                -9.6 * q - 0.6,
                -23.4 - 3.2 * (1 - q),
                0,
                -26.6 - 1.4 * (1 - q),
                9.6 * q + 0.6,
                -23.4 - 3.2 * (1 - q),
                rgba("#8E5E3E", 150),
                0.22,
            )
        courbe(-3.7, -27.4, 0, -28.6, 3.7, -27.4, "#E2403E", 0.8)
        for x, y, a in (
            (-14.2, -2.4, -16),
            (-11.0, -2.2, 8),
            (-7.8, -2.0, -6),
            (-12.6, -5.6, 6),
            (-9.4, -5.4, -8),
            (-11.0, -8.8, 4),
        ):
            ananas(x, y, 0.9, a)
        for x, y in (
            (8.2, -1.0),
            (10.2, -0.8),
            (12.2, -0.9),
            (14.2, -1.2),
            (9.2, -2.6),
            (11.2, -2.6),
            (13.2, -2.7),
            (10.2, -4.2),
            (12.2, -4.3),
        ):
            ovale(
                x,
                y,
                1.1,
                1.0,
                radial(x - 0.4, y - 0.4, 1.6, "#FF8E6E", "#E2303A", "#A21A32"),
            )
            ovale(x, y - 0.8, 0.3, 0.2, "#3E9E5E")
        pirogue(18.0, "#E2503E", "#FFD23E", True)

    def chevre():
        """La chèvre des écoliers, très digne."""
        blanc, ombre = "#FFFFFF", "#D2CEDE"
        membre([(-3.6, -3.0), (-3.8, 0.6)], (0.9, 0.7), ombre)
        membre([(2.6, -3.0), (2.8, 0.6)], (0.9, 0.7), ombre)
        remplir(
            trace(
                *lisser(
                    [
                        (-5.4, -7.4),
                        (-1.0, -8.0),
                        (3.6, -8.0),
                        (4.8, -5.4),
                        (3.0, -2.6),
                        (-3.4, -2.6),
                        (-5.8, -4.6),
                        (-5.4, -7.4),
                    ],
                    8,
                )
            ),
            degrade(0, -8, 0, -2, blanc, ombre),
        )
        ovale(-1.4, -5.6, 1.9, 1.4, "#C28E5E")
        remplir(trace((-5.2, -7.0), (-7.4, -9.2), (-6.4, -5.8)), "#C28E5E")
        membre([(3.4, -6.8), (5.0, -10.4)], (1.7, 1.3), blanc)
        for d in (0.0, 1.3):
            remplir(
                trace(
                    (4.6 + d, -13.4),
                    (4.4 + d, -16.4, 2.8 + d, -17.2),
                    (4.6 + d, -15.4, 5.6 + d, -13.2),
                ),
                "#6E5A62",
            )
        remplir(
            trace(
                (3.0, -12.0),
                (4.0, -14.6, 6.4, -13.8),
                (8.4, -12.2, 9.4, -10.2),
                (9.0, -8.8, 7.4, -9.2),
                (4.4, -9.4, 3.0, -12.0),
            ),
            degrade(3, 0, 9, 0, blanc, "#F2E6E2"),
        )
        remplir(
            trace((3.6, -12.6), (0.6, -13.0, 0.2, -11.0), (1.8, -10.6, 3.8, -11.4)),
            "#C28E5E",
        )
        ovale(6.2, -12.2, 0.72, 0.62, "#FFD23E")
        ligne(5.8, -12.2, 6.6, -12.2, "#1E1420", 0.34)
        ovale(8.7, -10.2, 0.4, 0.34, "#6E4A52")
        courbe(6.6, -9.8, 7.6, -9.4, 8.6, -9.7, "#8E5A5E", 0.24)
        remplir(trace((5.6, -9.4), (5.6, -6.6), (6.8, -9.2)), "#E2DEE8")

    def ecoliers():
        """Deux écoliers en uniforme kaki et leur chèvre."""
        with repere(9.0, 0.6, 0.98):
            chevre()
        for x, peau, regard, bouche, fille in (
            (-9.0, PEAUX[1], (-0.9, -0.7), "o", False),
            (-0.4, PEAUX[2], (-0.9, -0.7), "sourire", True),
        ):
            with repere(x, 0.4, 0.92):
                kaki = "#E2B276" if fille else "#D2A062"
                remplir(
                    trace((-3.2, -10.0), (0, -11.2, 3.2, -10.0), (4.0, 0), (-4.0, 0)),
                    degrade(
                        -3.6,
                        0,
                        3.6,
                        0,
                        mix(kaki, "#FFFFFF", 0.2),
                        kaki,
                        mix(kaki, "#5E3E2E", 0.3),
                    ),
                )
                remplir(trace((-1.3, -10.8), (0, -9.0), (1.3, -10.8)), peau)
                for s in (-1, 1):
                    ligne(2.0 * s, -10.2, 2.3 * s, -4.0, "#E2403E", 0.6)
                if fille:
                    membre(
                        [(3.0, -9.2), (5.6, -6.6), (7.4, -8.4)], (1.2, 1.0, 0.8), peau
                    )
                    membre(
                        [(-3.0, -9.2), (-4.4, -5.6), (-1.6, -3.6)],
                        (1.2, 1.0, 0.8),
                        peau,
                    )
                else:
                    membre(
                        [(-3.0, -9.2), (-6.4, -10.6), (-7.0, -15.0)],
                        (1.2, 1.0, 0.8),
                        peau,
                    )
                    ovale(-7.1, -15.8, 1.0, 1.1, peau)
                    membre(
                        [(3.0, -9.2), (4.2, -5.6), (1.6, -3.6)], (1.2, 1.0, 0.8), peau
                    )
                membre([(0, -10.6), (0, -12.0)], (1.0, 1.0), mix(peau, "#2E1420", 0.2))
                if fille:
                    for a, b in ((-3.4, -16.8), (3.4, -16.8), (0, -19.6)):
                        ovale(a, b, 1.5, 1.5, "#241620")
                        ovale(0.78 * a, -15.4 + 0.76 * (b + 15.4), 0.6, 0.6, "#FFC62E")
                ovale(0, -15.4, 3.3, 3.5, "#241620")
                visage(0, -14.4, 2.75, peau, regard, bouche)
        pirogue(17.0, "#1E8E7E", "#FFE28E", False)

    def radeau():
        """Pirogue double où tourne le gardien, éclaboussures autour."""
        with repere(50.6, 73.0, 1.0):
            pirogue(22.0, "#8E5A42", "#FFD27E", True)
            remplir(
                trace((-15.6, -0.6), (-14.0, -2.8), (14.0, -2.8), (15.6, -0.6)),
                degrade(0, -2.8, 0, -0.6, "#F2C68E", "#C28E5E"),
            )
            for k in range(11):
                ligne(
                    -13.0 + 2.6 * k,
                    -2.7,
                    -14.0 + 2.8 * k,
                    -0.7,
                    rgba("#7E4E36", 150),
                    0.24,
                )
            ovale(0.6, -1.7, 12.6, 0.9, rgba("#3E1E2E", 130))

    def jacinthes():
        """Jacinthes d'eau, au premier plan."""
        alea = random.Random(30)
        for x, y, q in (
            (44.0, 90.8, 1.0),
            (49.8, 92.0, 1.1),
            (56.0, 91.0, 1.0),
            (1.0, 92.0, 0.9),
            (99.0, 92.0, 1.0),
        ):
            for _ in range(6):
                a = alea.uniform(-150, -30)
                u, w = x + alea.uniform(-2.4, 2.4) * q, y + alea.uniform(-0.6, 0.8)
                ovale(
                    u + 1.4 * math.cos(math.radians(a)),
                    w + 0.8 * math.sin(math.radians(a)),
                    1.7 * q,
                    1.0 * q,
                    alea.choice(("#2E9E5E", "#5EC26E", "#1E7E52")),
                )
            for k in range(7):
                u, w = x + 0.6 * q * math.cos(2.4 * k), y - (1.6 + 0.5 * k) * q
                ovale(u, w, 0.72 * q, 0.62 * q, "#B28EF2" if k % 2 else "#D2B6FF")
                ovale(u, w, 0.2 * q, 0.2 * q, "#FFE26E")

    # 1.5 -- Frise et drapeau --------------------------------------------------

    def embleme(k):
        """Silhouettes cousues : requin, jarre percée, oiseau, buffle, ananas, pirogue."""
        if k == 0:
            remplir(
                trace(
                    (-3.6, 0.3),
                    (-1.4, -1.9, 2.0, -0.9),
                    (3.6, -2.0),
                    (3.2, 0.1),
                    (3.8, 1.8),
                    (1.8, 0.8),
                    (-1.4, 1.7, -3.6, 0.3),
                ),
                "#FFFFFF",
            )
            remplir(trace((-0.8, -1.2), (0.6, -2.7), (0.9, -1.0)), "#FFFFFF")
            ovale(-2.4, -0.1, 0.26, 0.26, "#1E1420")
        elif k == 1:
            remplir(
                trace(
                    (-1.0, -2.4),
                    (1.0, -2.4),
                    (0.8, -1.6),
                    (2.8, -1.0, 2.2, 1.0),
                    (1.6, 2.6, 0, 2.6),
                    (-1.6, 2.6, -2.2, 1.0),
                    (-2.8, -1.0, -0.8, -1.6),
                ),
                "#E2403E",
            )
            for a, b in ((-1.0, 0.0), (0, -0.4), (1.0, 0.0), (-0.6, 1.2), (0.6, 1.2)):
                ovale(a, b, 0.28, 0.28, "#1E1420")
        elif k == 2:
            remplir(
                trace(
                    (-3.0, -0.6),
                    (-1.8, -1.6),
                    (0, -0.8, 1.0, 0.0),
                    (3.2, -0.6),
                    (2.6, 1.0),
                    (0.6, 1.6, -0.8, 1.2),
                    (-1.8, 0.6, -1.7, -0.2),
                ),
                "#FFC62E",
            )
            ligne(0, 1.4, 0, 2.7, "#FFC62E", 0.36)
            ovale(-1.9, -0.9, 0.22, 0.22, "#1E1420")
        elif k == 3:
            remplir(
                trace(
                    (-3.0, -1.4),
                    (-1.6, -1.0, 1.4, -1.4),
                    (3.0, -1.0, 3.0, 0.6),
                    (2.8, 2.4),
                    (2.0, 2.4),
                    (1.8, 1.0),
                    (-1.0, 1.0),
                    (-1.2, 2.4),
                    (-2.0, 2.4),
                    (-2.2, 0.8),
                    (-3.8, 0.4),
                ),
                "#2E9ED2",
            )
            courbe(-3.4, -1.0, -4.0, -2.4, -2.6, -2.6, "#FFFFFF", 0.4)
            ovale(-2.9, -0.5, 0.22, 0.22, "#1E1420")
        elif k == 4:
            ananas(0, 0.9, 0.72)
        else:
            remplir(
                trace((-3.6, 0.4), (0, 1.4, 3.6, 0.4), (2.4, 2.4), (-2.4, 2.4)),
                "#5EC27E",
            )
            ligne(0, 0.8, 0, -2.6, "#5EC27E", 0.4)
            remplir(trace((0.3, -2.6), (2.6, 0.2), (0.3, 0.2)), "#FFFFFF")

    def frise():
        painter.fillRect(QRectF(-1, 92.9, 102, 8), QColor("#1E1822"))
        for k in range(9):
            x = 11.4 * k + 4.4
            with repere(x, 96.7, 1.04):
                embleme(k % 6)
            for y in (94.6, 96.7, 98.8):
                remplir(
                    trace(
                        (x + 5.7, y - 0.8),
                        (x + 6.4, y),
                        (x + 5.7, y + 0.8),
                        (x + 5.0, y),
                    ),
                    ("#E2403E", "#FFC62E", "#2E9E6A")[(k + int(y)) % 3],
                )
        ligne(-1, 92.9, 101, 92.9, "#FFC62E", 0.7)
        ligne(-1, 99.8, 101, 99.8, "#E2403E", 0.5)

    def drapeau():
        h = 12.4
        l = 1.5 * h
        with cadre_drapeau(l, h):
            remplir(rect(0, 0, 0.4 * l + 0.02, h), "#008751")
            remplir(rect(0.4 * l, 0, 0.6 * l, h / 2 + 0.02), "#FCD116")
            remplir(rect(0.4 * l, h / 2, 0.6 * l, h / 2), "#E8112D")

    # 1.6 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        lac()
        village()
        python_royal()
        radeau()
        halo(51.0, 68.4, 12, 6.0, "#2E1E2E", 120)
        caneton(51.0, 70.8, 0.96)
        meule(50.2, 58.4, 0.96)
        tourbillon(51.0, 59.0)
        etoiles_du_tournis(51.0, 64.6)
        with repere(20.0, 85.6, 1.0):
            marchande()
        with repere(80.2, 87.4, 1.0):
            ecoliers()
        jacinthes()
        assombrir_bords("#0E3E4E", 40)
        frise()
        drapeau()
    finally:
        painter.restore()
