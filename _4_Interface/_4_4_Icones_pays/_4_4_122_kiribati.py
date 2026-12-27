################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.122 – Kiribati                                                           #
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


def draw_kiribati_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    Premier lever de soleil du monde sur les Kiribati : une grande frégate, emblème
    du drapeau, plane au-dessus d'une pirogue à balancier. Devant la maneaba, la
    maison commune au grand toit de pandanus, des danseurs imitent son vol, bras
    déployés. Bernard-l'ermite, bénitier et poissons-papillons animent la plage,
    au-dessus d'une natte tressée.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (45.0, 47.0)
    HORIZON = 51.0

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

    def palmier(
        x,
        pied,
        hx,
        hy,
        e,
        graine,
        tons,
        tronc=("#5A3F3E", "#C98F6E"),
        jour="#E8C878",
        noix="#8A5A36",
    ):
        """Cocotier : stipe courbe annelé, palmes retombantes, noix."""
        axe = lisser([(x, pied), (x + (hx - x) * 0.25, (pied + hy) / 2), (hx, hy)], 9)
        remplir(ruban(axe, (0.75 * e, 0.42 * e)), tronc[0])
        remplir(ruban(axe, (0.75 * e, 0.42 * e), -1, -0.2), tronc[1])
        anneaux = QPainterPath()
        for px, py in axe[1::2]:
            anneaux.moveTo(px - 0.5 * e, py)
            anneaux.lineTo(px + 0.5 * e, py + 0.12)
        trait(anneaux, rgba(tronc[0], 170), 0.14)
        alea = random.Random(graine)
        for dx, dy in (
            (-7, 3.4),
            (-7.4, -1),
            (-4.4, -4.4),
            (0.4, -5.4),
            (4.8, -4.2),
            (7.6, -0.6),
            (6.6, 3.8),
            (-3, 5.2),
            (3.4, 5.6),
        ):
            nervure = trace(
                (hx, hy),
                (
                    hx + dx * e * 0.5,
                    hy + min(0, dy) * e - 2.8 * e,
                    hx + dx * e,
                    hy + dy * e,
                ),
                ferme=False,
            )
            couleur = alea.choice(tons)
            n = 15 if detail else 8
            folioles = (QPainterPath(), QPainterPath())
            for i in range(1, n):
                p = nervure.pointAtPercent(i / n)
                for s in (0, 1):
                    folioles[s].moveTo(p)
                    folioles[s].lineTo(
                        p.x() + (2 * s - 1) * 0.8 * e + dx * 0.08 * e,
                        p.y() + 2.1 * e * (1 - i / n * 0.45),
                    )
            trait(folioles[0], couleur, 0.36 * e)
            trait(folioles[1], mix(couleur, jour, 0.4), 0.36 * e)
            trait(nervure, mix(couleur, jour, 0.5), 0.26 * e)
        if noix:
            for ox, oy in ((-0.7, 0.6), (0.6, 0.8), (0, 1.3)):
                ovale(hx + ox * e, hy + oy * e, 0.62 * e, 0.68 * e, noix)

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

    # 1.2 -- Aube --------------------------------------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 54),
            degrade(
                0,
                0,
                0,
                51,
                "#1E2E8E",
                "#7E3E9E",
                "#E2466E",
                "#FF8A4E",
                "#FFC95E",
                "#FFF0A8",
            ),
        )
        halo(*SOLEIL, 58, 46, "#FFF2A4", 235)
        for k, (n, a) in enumerate(
            ((17, 56), (17, 40))
        ):  # dix-sept rayons, comme sur le drapeau
            for i in range(n):
                ang = math.radians(180 + 180 * (i + 0.5 * k) / (n - 1))
                d = 0.05 - 0.018 * k
                remplir(
                    trace(
                        SOLEIL,
                        (
                            SOLEIL[0] + 118 * math.cos(ang - d),
                            SOLEIL[1] + 118 * math.sin(ang - d),
                        ),
                        (
                            SOLEIL[0] + 118 * math.cos(ang + d),
                            SOLEIL[1] + 118 * math.sin(ang + d),
                        ),
                    ),
                    degrade(
                        SOLEIL[0],
                        SOLEIL[1],
                        SOLEIL[0] + 80 * math.cos(ang),
                        SOLEIL[1] + 80 * math.sin(ang),
                        rgba("#FFF6BE", 2.6 * a),
                        rgba("#FFE28E", 0.4 * a),
                    ),
                )
        ovale(*SOLEIL, 9.4, 9.4, radial(*SOLEIL, 9.4, "#FFFFF2", "#FFFBD2", "#FFE88E"))
        alea = random.Random(1979)
        for x, y, l, h in (
            (15, 26, 12, 2.8),
            (88, 34, 12, 3.0),
            (40, 13, 8, 1.9),
            (93, 9, 9, 2.2),
        ):
            nuage(x, y, l, h, "#FFF2C4", "#FF9E7E", "#8E4A9E", alea, 26)

    def lagon():
        alea = random.Random(33)
        remplir(
            rect(-1, HORIZON, 102, 30),
            degrade(
                0, HORIZON, 0, 80, "#FFC46E", "#F28E7E", "#4EB4BE", "#1EA4B4", "#3ED2C4"
            ),
        )
        for x1, x2, h in ((3, 24, 1.0), (66, 103, 1.3)):  # motus
            remplir(
                trace(
                    (x1, HORIZON + 0.6), ((x1 + x2) / 2, HORIZON - h, x2, HORIZON + 0.6)
                ),
                "#7E3E6E",
            )
            for k in range(int((x2 - x1) / 1.1)):
                px = x1 + 1.4 + 1.1 * k
                ht = (
                    alea.uniform(1.6, 3.4)
                    * math.sin(math.pi * min(0.9, max(0.12, (px - x1) / (x2 - x1))))
                    ** 0.5
                )
                ligne(px, HORIZON, px + 0.2, HORIZON - ht, "#5E2E62", 0.18)
                for d in (-0.9, -0.45, 0.3, 0.8):
                    courbe(
                        px + 0.2,
                        HORIZON - ht,
                        px + 0.2 + d * 0.6,
                        HORIZON - ht - 0.5,
                        px + 0.2 + d,
                        HORIZON - ht + 0.35,
                        "#5E2E62",
                        0.24,
                    )
        reflets(
            45, HORIZON + 0.4, 72, ("#FFFFFF", "#FFF2B4", "#FFD26E"), alea, 210, 1.5
        )
        vagues(52, 78, ("#FFE9BE", "#FFFFFF", "#1E7E9E"), alea, 300)

    # 1.3 -- Pirogue à balancier -----------------------------------------------

    def pirogue(x, y, e):
        """Te wa : coque affinée, balancier et voile océanienne triangulaire."""
        bois, creme = "#8E4E30", "#FFF3D6"
        with repere(x, y, e):
            halo(0, 0.7, 14, 1.0, "#1E4A6E", 170)
            for k in range(4):
                ligne(
                    -5 + k,
                    1.6 + 0.9 * k,
                    7 - k,
                    1.6 + 0.9 * k,
                    rgba(creme, 110 - 20 * k),
                    0.34,
                )
            ligne(-7, 1.6, 7.4, 1.4, "#5E3426", 0.62)  # flotteur
            for px in (-3.6, 0, 3.6):
                courbe(px, -2.0, px + 0.5, -1.4, px + 0.6, 1.4, "#5E3426", 0.24)
            ligne(-2.6, -2.2, 1.4, -21.4, bois, 0.42)
            voile = trace(
                (-11.4, -3.4),
                (-6.0, -15.0, 5.4, -28.6),
                (8.4, -17.4, 10.4, -7.0),
                (0, -6.6, -11.4, -3.4),
            )
            remplir(voile, degrade(-10, 0, 10, 0, "#FFFBEA", "#FFE0A8", "#F2A46E"))
            with decoupe(voile):
                for k in range(1, 7):
                    courbe(
                        -11.4,
                        -3.4,
                        -2 + 1.4 * k,
                        -13 + 0.9 * k,
                        5.6 + 0.8 * k,
                        -28 + 3.6 * k,
                        rgba("#B9623E", 100),
                        0.18,
                    )
                remplir(
                    trace((0.6, -13.6), (3.4, -17.6), (6.2, -13.6), (3.4, -9.6)),
                    "#E2463E",
                )
                remplir(
                    trace((2.0, -13.6), (3.4, -15.6), (4.8, -13.6), (3.4, -11.6)),
                    "#FFD23E",
                )
            trait(
                trace((-11.6, -3.2), (-6.0, -15.0, 5.6, -29.0), ferme=False), bois, 0.44
            )
            trait(trace((-11.6, -3.2), (0, -6.6, 10.8, -7.0), ferme=False), bois, 0.36)
            ligne(5.0, -7.0, 7.6, -2.8, "#FFF3D6", 0.14)
            for px, c in ((3.0, "#E2463E"), (6.6, "#1E6E9E")):  # équipage
                remplir(
                    trace(
                        (px - 0.9, -2.0),
                        (px - 0.8, -5.0),
                        (px + 0.8, -5.0),
                        (px + 0.9, -2.0),
                    ),
                    "#6E3E2C",
                )
                remplir(rect(px - 1.0, -3.2, 2.0, 1.4), c)
                ovale(px, -5.9, 0.85, 1.0, "#6E3E2C")
                remplir(
                    trace(
                        (px - 0.9, -5.8),
                        (px - 1.0, -7.3, px, -7.2),
                        (px + 1.0, -7.3, px + 0.9, -5.8),
                        (px, -6.6, px - 0.9, -5.8),
                    ),
                    "#1E1218",
                )
            courbe(3.6, -4.6, 4.6, -5.4, 5.2, -6.6, "#6E3E2C", 0.4)
            coque = trace(
                (-12.4, -4.2),
                (-6, -2.4, 0, -2.2),
                (6, -2.4, 11.6, -4.0),
                (10.2, 0.2, 5, 0.8),
                (-5, 0.8, -10.4, 0.2, -12.4, -4.2),
            )
            remplir(coque, degrade(0, -4, 0, 1, "#D98A52", bois, "#4E2A2A"))
            trait(
                trace(
                    (-12.4, -4.2),
                    (-6, -2.4, 0, -2.2),
                    (6, -2.4, 11.6, -4.0),
                    ferme=False,
                ),
                "#FFD9A0",
                0.34,
            )

    # 1.4 -- Grande frégate ----------------------------------------------------

    def fregate(x, y, e, angle):
        noir, vert, brun = "#161426", "#2E4E5E", "#6E5A5E"
        with repere(x, y, e, angle):
            for s, (cx, cy, qx, qy) in enumerate(
                ((11, -0.8, 21.4, -5.0), (11, 2.8, 21.6, 4.6))
            ):  # queue fourchue
                axe = lisser([(4.4, 0.4 + s * 0.6), (cx, cy), (qx, qy)], 9)
                remplir(
                    ruban(axe, (2.2, 1.5, 0.14)), degrade(4, 0, 21, 0, "#2E2A44", noir)
                )
            for axe_, a1, a2, n in (
                ([(0.4, -1.6), (6.4, -9.4), (15.6, -13.0), (30.0, -12.6)], 74, 4, 21),
                (
                    [(-2.6, -0.6), (-6.6, -10.6), (-3.4, -18.4), (3.4, -29.6)],
                    44,
                    -56,
                    23,
                ),
            ):
                axe = lisser(axe_, 10)
                for i in range(n):
                    t = i / (n - 1)
                    px, py = axe[int(t * (len(axe) - 1))]
                    plume(
                        px,
                        py,
                        a1 + (a2 - a1) * t**0.8,
                        6.8 + 3.6 * t,
                        1.4 - 0.45 * t,
                        (noir, "#262238")[i % 2],
                        rgba("#8E8AB4", 150),
                    )
                for i in range(n - 6):
                    t = i / (n - 7) * 0.62
                    px, py = axe[int(t * (len(axe) - 1))]
                    plume(
                        px,
                        py,
                        a1 + (a2 - a1) * t**0.8,
                        4.0,
                        1.25,
                        (brun, "#544650")[i % 2],
                        rgba("#E2CEC4", 130),
                    )
                remplir(
                    ruban(axe, (2.6, 1.9, 1.1, 0.24)),
                    degrade(
                        axe[0][0],
                        axe[0][1],
                        axe[-1][0],
                        axe[-1][1],
                        "#4E6E7E",
                        "#2A2A44",
                        noir,
                    ),
                )
            corps = trace(
                (-8.0, -1.8),
                (-6.0, -4.2, -1.4, -3.6),
                (3.8, -2.6, 6.8, 0.8),
                (2.2, 3.4, -2.6, 3.2),
                (-7.2, 2.6, -8.0, -1.8),
            )
            remplir(corps, degrade(0, -4, 0, 3, vert, "#26263E", noir))
            with decoupe(corps):
                for j in range(4):
                    for i in range(9):
                        plume(
                            5.4 - 1.6 * i + 0.8 * (j % 2),
                            -3.0 + 1.6 * j,
                            176,
                            2.2,
                            0.7,
                            mix("#26263E", ("#3E7E7E", "#6E4A8E")[(i + j) % 2], 0.4),
                            rgba("#A4D2D2", 70),
                        )
            # Sac gulaire écarlate
            sac = trace(
                (-9.6, -1.0),
                (-14.6, -0.6, -14.4, 3.6),
                (-13.6, 8.4, -9.4, 8.0),
                (-5.0, 7.0, -5.6, 1.8),
                (-7.4, -0.8, -9.6, -1.0),
            )
            remplir(sac, radial(-11.2, 1.4, 8, "#FF9A7E", "#F2322E", "#A80E22"))
            halo(-11.8, 1.6, 1.7, 1.4, "#FFFFFF", 170)
            for k in range(4):
                courbe(
                    -9.0 + 0.9 * k,
                    0.4,
                    -9.0 + 0.9 * k,
                    4,
                    -9.8 + 0.7 * k,
                    7.2,
                    rgba("#7E0A1E", 90),
                    0.2,
                )
            tete = trace(
                (-6.2, -3.4),
                (-7.4, -6.0, -10.0, -5.4),
                (-12.0, -4.6, -11.8, -2.8),
                (-11.4, -1.0, -9.0, -0.4),
                (-6.8, 0.2, -5.6, -1.4),
            )
            remplir(tete, degrade(0, -6, 0, 0, vert, "#26263E", noir))
            bec = trace(
                (-11.6, -4.0),
                (-16.0, -3.6, -19.4, -2.9),
                (-20.9, -2.4, -20.4, -0.9),
                (-19.6, -1.9, -18.0, -2.0),
                (-14.0, -2.2, -11.4, -2.0),
            )
            remplir(bec, degrade(-20, 0, -11, 0, "#5E5A6E", "#B4AEBE"))
            courbe(-19.4, -2.4, -15, -3.0, -11.6, -3.0, "#3A3448", 0.16)
            ovale(-9.8, -3.7, 0.62, 0.6, "#0B0812")
            ovale(-9.98, -3.88, 0.2, 0.2, "#FFFFFF")

    # 1.5 -- Maneaba -----------------------------------------------------------

    def maneaba(x, base, e):
        """Maison commune : grand toit de palmes sur piliers de corail."""
        with repere(x, base, e):
            ovale(0, 0.4, 24, 1.8, rgba("#6E2E4E", 120))
            remplir(rect(-18, -7, 36, 7), degrade(0, -7, 0, 0, "#3E1E3E", "#8E4A4E"))
            remplir(
                rect(-19, -0.5, 38, 1.2), degrade(-19, 0, 19, 0, "#FFE9C4", "#C8968E")
            )
            for k, c in enumerate(
                (
                    "#E2463E",
                    "#1E8AA8",
                    "#FFC83E",
                    "#3E9E6E",
                    "#F2722E",
                    "#8E4AA8",
                    "#FFFFFF",
                )
            ):  # assemblée
                px = -13.4 + 4.4 * k
                remplir(
                    trace(
                        (px - 1.2, -0.4),
                        (px - 0.9, -2.8),
                        (px + 0.9, -2.8),
                        (px + 1.2, -0.4),
                    ),
                    c,
                )
                ovale(px, -3.6, 0.8, 0.92, "#6E3E2C")
            for k in range(8):
                px = -18 + 5.14 * k
                remplir(
                    rect(px - 0.62, -6.6, 1.24, 6.8),
                    degrade(px - 0.6, 0, px + 0.6, 0, "#FFFBEE", "#F2DCC4", "#B99098"),
                )
            toit = trace(
                (-22.6, -4.4),
                (-13.4, -17.4),
                (-9.6, -21.6),
                (10.4, -21.6),
                (14.4, -17.4),
                (23.0, -4.4),
                (0, -5.8, -22.6, -4.4),
            )
            remplir(
                toit, degrade(-20, 0, 22, 0, "#FFDE9A", "#E2A25E", "#A8623E", "#6E3A3A")
            )
            with decoupe(toit):
                for j in range(9):  # rangs de palmes tressées
                    y = -21.6 + 2.0 * j
                    frange = QPainterPath()
                    n = 46 if detail else 18
                    for i in range(n):
                        px = -23.5 + 47.0 * i / n
                        frange.moveTo(px, y)
                        frange.lineTo(px + 0.24 * (1 if px > 0 else -1), y + 1.7)
                    trait(frange, rgba("#6E3A2A", 84), 0.24)
                    courbe(
                        -24,
                        y + 2.2,
                        0,
                        y + 1.4,
                        24,
                        y + 2.2,
                        rgba("#5E2A2E", 130),
                        0.24,
                    )
                    courbe(
                        -24,
                        y + 2.55,
                        0,
                        y + 1.75,
                        24,
                        y + 2.55,
                        rgba("#FFF0C4", 90),
                        0.17,
                    )
                remplir(
                    trace((-13.4, -17.4), (-9.6, -21.6), (-14, -21.6), (-24, -4)),
                    rgba("#FFF2C4", 70),
                )
            ligne(-9.9, -21.7, 10.7, -21.7, "#7E4A36", 0.9)
            for k in range(9):
                ligne(-8.8 + 2.3 * k, -22.6, -8.4 + 2.3 * k, -20.8, "#C98E5A", 0.36)
            trait(
                trace((-22.6, -4.4), (0, -5.8, 23.0, -4.4), ferme=False),
                "#FFE2A8",
                0.44,
            )

    # 1.6 -- Plage -------------------------------------------------------------

    def plage():
        alea = random.Random(90)
        sable = trace(
            (-2, 78.6),
            (16, 75.4, 36, 76.2),
            (52, 76.6, 60, 70.6),
            (72, 66.6, 103, 67.6),
            (103, 96),
            (-2, 96),
        )
        trait(
            trace(
                (-2, 77.8),
                (16, 74.6, 36, 75.4),
                (52, 75.8, 59.4, 69.8),
                (72, 65.8, 103, 66.8),
                ferme=False,
            ),
            rgba("#FFFFFF", 220),
            0.9,
        )
        remplir(sable, degrade(0, 67, 0, 95, "#FFE9BE", "#FFDCA4", "#F2B484"))
        with decoupe(sable):
            for _ in range(nombre(260)):
                x, y = alea.uniform(0, 100), alea.uniform(67, 95)
                r = alea.uniform(0.08, 0.24)
                ovale(
                    x,
                    y,
                    r * 1.5,
                    r,
                    rgba(alea.choice(("#FFFFFF", "#C8805A", "#E2A070")), 150),
                )

    def danseur(x, y, e, homme, sens, graine):
        """Danse de la frégate : bras déployés, tête tournée d'un coup sec."""
        peau, ombre = ("#8E5236", "#5E3226") if homme else ("#A8684A", "#6E3E30")
        alea = random.Random(graine)
        with repere(x, y, e, 0, sens):
            halo(0, 0.5, 8, 1.1, "#7E3A3E", 190)
            for px, d in ((-1.6, -0.5), (1.6, 0.5)):
                remplir(
                    ruban(
                        lisser([(px, -9), (px + d * 0.6, -4.4), (px + d, -0.6)], 6),
                        (1.3, 0.95, 0.6),
                    ),
                    degrade(px - 1, 0, px + 1, 0, peau, ombre),
                )
                ovale(px + d * 1.6, -0.3, 1.1, 0.5, peau)
            torse = trace(
                (-3.0, -21.4),
                (0, -22.6, 3.0, -21.4),
                (2.9, -18, 2.3, -13.4),
                (-2.3, -13.4),
                (-2.9, -18, -3.0, -21.4),
            )
            remplir(torse, degrade(-3, 0, 3, 0, peau, peau, ombre))
            if homme:  # natte fine ceinte d'une tresse
                natte = trace(
                    (-3.0, -15.0),
                    (0, -14.2, 3.0, -15.0),
                    (3.9, -9, 3.6, -4.6),
                    (0, -3.8, -3.6, -4.6),
                    (-3.9, -9, -3.0, -15.0),
                )
                remplir(natte, degrade(-4, 0, 4, 0, "#FFF6DC", "#F2D9A8", "#C99A6E"))
                with decoupe(natte):
                    for k in range(8):
                        ligne(
                            -4,
                            -14.6 + 1.4 * k,
                            4,
                            -14.6 + 1.4 * k,
                            rgba("#A86E46", 120),
                            0.16,
                        )
                    for k in range(4):
                        remplir(
                            trace(
                                (-3.6 + 1.9 * k, -6.4),
                                (-2.7 + 1.9 * k, -8.0),
                                (-1.8 + 1.9 * k, -6.4),
                            ),
                            "#5E2A2E",
                        )
                for k in range(3):
                    courbe(
                        -3.2,
                        -14.8 + 0.5 * k,
                        0,
                        -14.0 + 0.5 * k,
                        3.2,
                        -14.8 + 0.5 * k,
                        ("#2A1620", "#FFFFFF", "#2A1620")[k],
                        0.42,
                    )
            else:  # riri de lanières sombres et corsage de fibres
                jupe = trace(
                    (-2.7, -14.6),
                    (0, -13.8, 2.7, -14.6),
                    (4.6, -9, 5.6, -4.4),
                    (0, -2.8, -5.6, -4.4),
                    (-4.6, -9, -2.7, -14.6),
                )
                remplir(jupe, degrade(-5, 0, 5, 0, "#5E3A3E", "#3A2030"))
                with decoupe(jupe):
                    for k in range(26):
                        t = -1 + 2 * k / 25
                        courbe(
                            t * 2.6,
                            -14.8,
                            t * 4.4,
                            -9,
                            t * 5.8 + alea.uniform(-0.3, 0.3),
                            -2.8,
                            ("#8E5A4E", "#2A1624", "#B47E5E")[k % 3],
                            0.26,
                        )
                for k in range(9):
                    ovale(
                        -2.8 + 0.7 * k,
                        -14.5 + 0.5 * math.sin(math.pi * k / 8),
                        0.44,
                        0.44,
                        "#FFFFFF" if k % 2 else "#E2463E",
                    )
                haut = trace(
                    (-3.0, -20.6),
                    (0, -19.6, 3.0, -20.6),
                    (2.8, -16.9),
                    (0, -16.2, -2.8, -16.9),
                )
                remplir(haut, "#E2463E")
                for k in range(6):
                    ligne(
                        -2.6 + 1.04 * k, -20.2, -2.5 + 1.0 * k, -16.8, "#FFC83E", 0.24
                    )
            for s in (-1, 1):  # bras en ailes, brassards et doigts
                axe = lisser(
                    [
                        (s * 2.7, -20.7),
                        (s * 7.4, -21.6 + 0.7 * s),
                        (s * 12.0, -20.4 + 1.6 * s),
                    ],
                    8,
                )
                remplir(
                    ruban(axe, (1.1, 0.85, 0.55)), degrade(0, -23, 0, -19, peau, ombre)
                )
                hx, hy = axe[-1]
                for k in range(3):
                    ligne(hx, hy, hx + s * 1.5, hy + 0.5 * (k - 1) - 0.1, peau, 0.36)
                for px in (4.6, 9.8):
                    yy = -21.3 + (0.45 * s if px < 6 else 1.15 * s)
                    ovale(s * px, yy, 0.62, 1.05, "#FFD23E")
                    for k in range(4):
                        ligne(
                            s * px,
                            yy + 0.8,
                            s * (px + 0.34 * (k - 1.5)),
                            yy + 2.3,
                            ("#FFF3D6", "#3E9E5A")[k % 2],
                            0.24,
                        )
            for s in (-1, 1):  # guirlandes croisées
                for k in range(9):
                    t = k / 8
                    ovale(
                        s * (-2.5 + 4.9 * t),
                        -21.2 + 6.4 * t,
                        0.42,
                        0.42,
                        ("#FFFFFF", "#FFC83E", "#F2722E")[k % 3],
                    )
            remplir(rect(-0.8, -23.6, 1.6, 2.2), ombre)
            ovale(0, -25.4, 1.95, 2.35, peau)
            remplir(
                trace(
                    (-2.0, -25.2),
                    (-2.3, -28.4, 0, -28.2),
                    (2.3, -28.4, 2.0, -25.2),
                    (1.2, -26.6, 0, -26.8),
                    (-1.2, -26.6, -2.0, -25.2),
                ),
                "#1E1218",
            )
            if not homme:
                for s in (-1, 1):
                    remplir(
                        trace(
                            (s * 1.4, -27.4),
                            (s * 3.2, -25, s * 2.7, -21.2),
                            (s * 1.8, -22, s * 1.6, -25),
                        ),
                        "#1E1218",
                    )
            for k in range(9):  # couronne végétale
                a = math.radians(196 + 18.5 * k)
                bx, by = 2.1 * math.cos(a), -26.3 + 1.6 * math.sin(a)
                remplir(
                    trace(
                        (bx - 0.45, by),
                        (bx + 1.5 * math.cos(a), by + 1.9 * math.sin(a)),
                        (bx + 0.45, by),
                    ),
                    ("#FFF3D6", "#FFC83E")[k % 2],
                )
                ovale(bx, by, 0.5, 0.46, ("#E2463E", "#3E9E5A")[k % 2])
            for s in (-0.55, 0.95):
                ovale(s, -25.5, 0.25, 0.22, "#140A10")
                courbe(s - 0.42, -26.1, s, -26.4, s + 0.42, -26.1, "#1E1218", 0.18)
            remplir(
                trace(
                    (-0.5, -24.2), (0.3, -23.9, 1.1, -24.2), (0.3, -23.2, -0.5, -24.2)
                ),
                "#FFFFFF",
            )

    def bernard(x, y, e):
        """Bernard-l'ermite dans son turbo."""
        rouge, clair = "#E2562E", "#FFA46E"
        with repere(x, y, e):
            halo(0.6, 0.4, 7, 0.8, "#7E3A3E", 170)
            for k in range(4):
                courbe(
                    -1.0 - 0.8 * k,
                    -1.8,
                    -3.4 - 1.0 * k,
                    -3.4,
                    -3.0 - 1.4 * k,
                    0.1,
                    rouge,
                    0.72,
                )
            coquille = trace(
                (-2.6, -0.6),
                (-3.4, -5.4, 1.4, -7.4),
                (6.6, -8.2, 7.8, -3.4),
                (8.2, 0.0, 4.6, 0.4),
                (0, 0.6, -2.6, -0.6),
            )
            remplir(coquille, radial(1.4, -5, 8, "#FFFBEA", "#F2C89A", "#A8624E"))
            with decoupe(coquille):
                for k, r in enumerate((6.2, 4.6, 3.1, 1.7)):
                    arc = QPainterPath()
                    arc.addEllipse(QPointF(3.2 + 0.3 * k, -3.4), r, r * 0.84)
                    trait(arc, rgba("#A8523E", 170), 0.36)
                for k in range(9):
                    a = k * 0.7
                    ovale(
                        3.4 + 3.8 * math.cos(a),
                        -3.4 + 3.1 * math.sin(a),
                        0.34,
                        0.3,
                        "#C8623E",
                    )
            corps = trace(
                (-0.6, -0.6),
                (-1.6, -4.0, -4.4, -3.6),
                (-6.4, -2.8, -5.4, -0.9),
                (-3.0, 0.3, -0.6, -0.6),
            )
            remplir(corps, degrade(0, -4, 0, 0, clair, rouge))
            for px, l in ((-4.6, 2.6), (-3.5, 2.9)):
                ligne(px, -3.2, px - 0.4, -3.2 - l, clair, 0.34)
                ovale(px - 0.4, -3.4 - l, 0.52, 0.52, "#140A10")
                ovale(px - 0.55, -3.55 - l, 0.17, 0.17, "#FFFFFF")
            for px, py, s in ((-7.6, -1.5, 1.0), (-5.4, -0.4, 0.74)):
                with repere(px, py, s, -14):
                    remplir(
                        trace(
                            (1.6, -0.4),
                            (0.4, -2.4, -2.0, -1.9),
                            (-3.4, -1.3),
                            (-1.4, -0.6),
                            (-3.2, 0.3),
                            (-1.4, 1.2, 0.8, 0.9),
                        ),
                        degrade(0, -2, 0, 1, clair, rouge),
                    )
            for a in (-150, -128):
                courbe(
                    -5.2,
                    -2.6,
                    -7,
                    -5,
                    -5.2 + 6 * math.cos(math.radians(a)),
                    -2.6 + 6 * math.sin(math.radians(a)),
                    rouge,
                    0.16,
                )

    def vasque():
        """Mare de platier : bénitier, corail et poissons-papillons."""
        alea = random.Random(4)
        bord = trace(
            (71, 95),
            (70, 88.4, 77, 86.6),
            (84, 83.0, 92, 85.0),
            (99, 85.6, 103, 83.6),
            (103, 96),
            (71, 96),
        )
        trait(bord, "#FFF6DC", 1.2)
        remplir(bord, degrade(0, 84, 0, 95, "#7EF0DC", "#1EB4C4", "#0F7EA8"))
        with decoupe(bord):
            for _ in range(nombre(26)):
                courbe(
                    x := alea.uniform(70, 99),
                    y := alea.uniform(85, 94),
                    x + 1.2,
                    y - 0.6,
                    x + 2.6,
                    y,
                    rgba("#FFFFFF", 110),
                    0.24,
                )
            for cx, r, c in ((99, 3.2, "#F2628E"), (73.4, 2.0, "#FF9E5E")):
                for i in range(9):
                    a = math.radians(-165 + 18.5 * i)
                    courbe(
                        cx,
                        95,
                        cx + 0.4 * r * math.cos(a),
                        95 - 0.6 * r,
                        cx + r * math.cos(a),
                        95 + 1.3 * r * math.sin(a),
                        c,
                        0.6,
                    )
                    ovale(
                        cx + r * math.cos(a),
                        95 + 1.3 * r * math.sin(a),
                        0.42,
                        0.42,
                        mix(c, "#FFFFFF", 0.5),
                    )
            # Bénitier au manteau bleu
            with repere(86.4, 94.2, 1.0):
                remplir(
                    trace((-6.6, -1.6), (-5, 2.4, 0, 2.4), (5, 2.4, 6.6, -1.6)),
                    degrade(-6, 0, 6, 0, "#FFF6E2", "#D9B9A8"),
                )
                manteau = trace(
                    (-6.8, -1.2),
                    (-5.8, -3.6, -4.4, -2.0),
                    (-3.2, -4.6, -1.8, -2.4),
                    (-0.2, -5.0, 1.2, -2.5),
                    (2.8, -4.6, 4.0, -2.0),
                    (5.8, -3.6, 6.8, -1.2),
                    (4.4, 1.0, 3.2, -0.6),
                    (1.6, 1.4, 0.4, -0.4),
                    (-1.4, 1.4, -2.6, -0.5),
                    (-4.4, 1.0, -6.8, -1.2),
                )
                remplir(manteau, degrade(0, -4, 0, 1, "#6EE2FF", "#1E6EE2", "#4E2EA8"))
                for k in range(13):
                    ovale(
                        -5.4 + 0.9 * k,
                        -1.6 + 0.7 * math.sin(2.1 * k),
                        0.27,
                        0.27,
                        ("#B4FFF0", "#FFE46E")[k % 2],
                    )
                courbe(-4.6, -1.1, 0, -0.2, 4.6, -1.1, "#1A1450", 0.42)
            for x, y, e, s in ((79.4, 90.4, 0.72, 1), (94.4, 89.4, 0.8, -1)):
                with repere(x, y, e, 0, s):
                    remplir(
                        trace((2.0, 0), (3.6, -1.5), (3.2, 0), (3.6, 1.5)), "#FFFFFF"
                    )
                    forme = trace(
                        (-3.6, 0.2),
                        (-2.4, -0.4),
                        (-1.2, -2.6, 0.8, -2.3),
                        (2.4, -1.4, 2.6, 0),
                        (2.4, 1.4, 0.8, 2.2),
                        (-1.2, 2.4, -2.4, 0.7),
                    )
                    remplir(
                        forme, degrade(-3, 0, 3, 0, "#FFFFFF", "#FFE23E", "#FFB41E")
                    )
                    with decoupe(forme):
                        ligne(-1.6, -2.6, -1.5, 2.6, "#1A1428", 0.62)
                        for k in range(4):
                            ligne(
                                -0.4 + 0.7 * k,
                                -2.4,
                                0.4 + 0.7 * k,
                                2.4,
                                rgba("#A84E1E", 120),
                                0.14,
                            )
                    ovale(-1.6, -0.3, 0.27, 0.27, "#FFFFFF")

    def natte():
        """Bordure de natte en pandanus : tressage, vagues et frégates."""
        remplir(rect(-1, 94.6, 102, 7), "#F2D9A8")
        tresse = QPainterPath()
        for i in range(70):
            tresse.moveTo(-6 + 1.6 * i, 94.6)
            tresse.lineTo(-1 + 1.6 * i, 100.4)
            tresse.moveTo(-1 + 1.6 * i, 94.6)
            tresse.lineTo(-6 + 1.6 * i, 100.4)
        trait(tresse, rgba("#B4824E", 90), 0.16)
        for y in (94.6, 99.5):
            remplir(rect(-1, y, 102, 0.6), "#5E2A2E")
        for i in range(10):
            x = 5 + 10 * i
            remplir(
                trace(
                    (x - 2.9, 96.3),
                    (x - 1.4, 95.2, x - 0.2, 97.0),
                    (x + 1.2, 95.2, x + 2.9, 96.3),
                    (x + 1.4, 96.5, x + 0.5, 98.0),
                    (x + 0.9, 99.2),
                    (x, 98.4),
                    (x - 0.9, 99.2),
                    (x - 0.4, 98.0),
                    (x - 1.4, 96.5, x - 2.9, 96.3),
                ),
                "#3A1A28",
            )
            for k in range(2):
                trait(
                    trace(
                        (x + 3.2, 96.7 + 1.1 * k),
                        (x + 4.1, 95.7 + 1.1 * k, x + 5.0, 96.7 + 1.1 * k),
                        (x + 5.9, 97.7 + 1.1 * k, x + 6.8, 96.7 + 1.1 * k),
                        ferme=False,
                    ),
                    ("#C8322E", "#1E5E9E")[k],
                    0.42,
                )

    # 1.7 -- Drapeau -----------------------------------------------------------

    def drapeau():
        l, h = 21.0, 10.5
        or_ = "#F8D000"
        with cadre_drapeau(l, h):
            painter.fillRect(QRectF(0, 0, l, h), QColor("#C81010"))
            with repere(0, 0, l / 600):
                for i in range(17):
                    a = math.radians(180 + 180 * i / 16)
                    remplir(
                        trace(
                            (
                                300 + 50 * math.cos(a - 0.11),
                                162 + 50 * math.sin(a - 0.11),
                            ),
                            (300 + 92 * math.cos(a), 162 + 92 * math.sin(a)),
                            (
                                300 + 50 * math.cos(a + 0.11),
                                162 + 50 * math.sin(a + 0.11),
                            ),
                        ),
                        or_,
                    )
                ovale(300, 162, 50, 50, or_)
                remplir(
                    trace(
                        (306, 28),
                        (280, 16, 256, 18),
                        (238, 26, 218, 27),
                        (234, 36, 262, 26),
                        (274, 28, 286, 38),
                        (268, 34, 262, 42),
                        (244, 43),
                        (240, 48),
                        (262, 47, 276, 53),
                        (300, 58, 336, 44),
                        (366, 40),
                        (344, 38),
                        (372, 33),
                        (340, 32),
                        (352, 24, 357, 15),
                        (374, 14, 384, 9),
                        (346, 3, 330, 12),
                        (318, 20, 306, 28),
                    ),
                    or_,
                )
                painter.fillRect(QRectF(0, 172, 600, 130), QColor("#1A2F6E"))
                for k in range(3):
                    pts = [
                        (x, 158 + 48 * k - 6 * math.cos(2 * math.pi * x / 126))
                        for x in range(-6, 610, 9)
                    ]
                    remplir(
                        trace(*pts, *[(x, y + 25) for x, y in pts[::-1]]), "#FFFFFF"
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
        lagon()
        pirogue(21.6, 69.6, 0.94)
        volee(((33, 33, 0.7), (30, 36, 0.5), (38, 31, 0.5)), "#5E2E6E")
        plage()
        palmier(
            98.4,
            76,
            94.4,
            43,
            1.25,
            5,
            ("#2E6E5A", "#3E8E5E", "#5EA45E"),
            jour="#FFE08E",
        )
        maneaba(78.6, 75.0, 0.86)
        palmier(
            1.0, 84, 6.4, 45, 1.3, 9, ("#2E6E5A", "#3E8E5E", "#5EA45E"), jour="#FFE08E"
        )
        fregate(61, 31.0, 0.9, 3)
        danseur(23.4, 90.4, 0.84, False, 1, 3)
        danseur(63.0, 90.0, 0.84, False, -1, 5)
        danseur(43.4, 92.4, 1.0, True, 1, 4)
        bernard(10.4, 92.6, 0.8)
        vasque()
        natte()
        assombrir_bords("#3A0E4E", 95)
        drapeau()
    finally:
        painter.restore()
