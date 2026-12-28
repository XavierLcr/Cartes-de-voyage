################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.020 – Bahamas                                                            #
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


def draw_bahamas_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    Aux Exumas, des cochons nagent à la rencontre des bateaux ; nul ne sait vraiment comment
    ils sont arrivés là. Vue à fleur d'eau : en haut, le phare rayé et les flamants ; en
    bas, un mérou de Nassau stupéfait par quatre pattes qui pédalent, au-dessus d'une
    conque géante. Frise en franges de papier, comme les costumes du Junkanoo.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (50.0, 13.0)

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

    def frondaison(boules, tons, alea, finesse=1.0):
        """Couronne d'arbre : masses bosselées, puis feuilles tournées vers le jour."""
        masses = []
        for x, y, r in boules:
            lobes = [(x, y, r * 0.8)]
            for i in range(5):
                a = i * 1.257 + alea.uniform(-0.4, 0.4)
                lobes.append(
                    (
                        x + r * 0.56 * math.cos(a),
                        y + r * 0.46 * math.sin(a),
                        r * alea.uniform(0.44, 0.62),
                    )
                )
            for lx, ly, lr in lobes:
                ovale(lx, ly, lr, lr * 0.9, tons[0])
            masses.append((x, y, r, lobes))
        for x, y, r, lobes in masses:
            ux, uy = vers_soleil(x, y)
            lots = [QPainterPath() for _ in tons]
            for _ in range(nombre(r * r * 13 / finesse)):
                lx, ly, lr = alea.choice(lobes)
                a, d = alea.uniform(0, 2 * math.pi), math.sqrt(alea.random()) * 1.12
                px, py = lx + d * lr * math.cos(a), ly + d * lr * math.sin(a) * 0.9
                dx, dy = (px - x) / r, (py - y) / r
                v = (
                    0.47
                    + 0.44 * (dx * ux * 0.8 - dy * 0.75)
                    + alea.uniform(-0.15, 0.15)
                )
                lot = lots[max(0, min(len(tons) - 1, int(v * len(tons))))]
                b, l = (
                    math.atan2(dy, dx) + alea.uniform(-0.9, 0.9),
                    alea.uniform(0.25, 0.55) * finesse,
                )
                lot.moveTo(px, py)
                lot.lineTo(px + l * math.cos(b), py + l * math.sin(b) * 0.8 + 0.12)
            for lot, ton in zip(lots, tons):
                trait(lot, ton, 0.36 * finesse)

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

    # 1.2 -- Ciel et îlots -----------------------------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 40),
            degrade(0, 0, 0, 38, "#1E9EE6", "#5ED2F2", "#C2F6E8", "#FFF6BE"),
        )
        x, y = SOLEIL
        rayons(x, y, 22, 84, "#FFFFFF", 90)
        halo(x, y, 19, 19, "#FFFFD2", 235)
        ovale(x, y, 5.6, 5.6, "#FFFBC2")
        alea = random.Random(242)
        nuage(12.0, 28.0, 9.0, 6.4, "#FFFFFF", "#FFF6EE", "#A8DCEE", alea, 26)
        nuage(66.0, 24.0, 6.6, 4.6, "#FFFFFF", "#FFF6EE", "#A8DCEE", alea, 22)
        volee([(34, 25, 0.9), (38, 22.4, 1.0), (41, 26, 0.7)], "#2E6E9E")

    def phare(x, y, e):
        """Phare à bandes rouges et blanches."""
        with repere(x, y, e):
            tour = trace((-3.6, 0), (-2.3, -23), (2.3, -23), (3.6, 0))
            remplir(tour, "#FFFFFF")
            with decoupe(tour):
                for k in range(4):
                    remplir(rect(-5, -22 + 6.0 * k, 10, 3.0), "#E2283E")
                remplir(
                    rect(-5, -24, 10, 25),
                    degrade(
                        -3.6,
                        0,
                        3.6,
                        0,
                        rgba("#FFFFFF", 90),
                        rgba("#FFFFFF", 0),
                        rgba("#5E1E5E", 110),
                    ),
                )
            for yy in (-3.2, -15.0):
                remplir(rect(-0.6, yy, 1.2, 1.8), "#3E4E7E")
            remplir(rect(-3.3, -24.0, 6.6, 1.1), "#FFFFFF")
            remplir(
                rect(-1.8, -28.0, 3.6, 4.0), degrade(-2, 0, 2, 0, "#FFF6A2", "#FFC23E")
            )
            for d in (-1.8, -0.6, 0.6, 1.8):
                ligne(d, -28, d, -24, "#5E2E4E", 0.24)
            remplir(trace((-2.4, -28), (0, -31.4, 2.4, -28)), "#C21E3E")
            ovale(0, -30.6, 0.5, 0.5, "#C21E3E")

    def flamant(x, y, e, sens, baisse=False):
        with repere(x, y, e, 0, sens):
            ligne(-0.4, -7, -0.6, 0, "#F26E8E", 0.5)
            remplir(
                ruban([(0.9, -7), (1.4, -3.8), (-0.6, -3.4)], (0.3, 0.26, 0.24)),
                "#F26E8E",
            )
            remplir(
                trace(
                    (-4.6, -7.4),
                    (-2.0, -11.6, 1.6, -10.2),
                    (3.4, -9.2, 2.6, -7.4),
                    (0.2, -5.4, -4.6, -7.4),
                ),
                degrade(0, -11, 0, -6, "#FFA8B2", "#FF6E8E", "#E2446E"),
            )
            cou = (
                [(2.4, -8.8), (5.0, -9.6), (3.4, -13.4), (4.6, -16.0)]
                if not baisse
                else [(2.4, -8.8), (5.6, -8.6), (6.6, -4.6), (5.8, -1.6)]
            )
            remplir(ruban(lisser(cou, 7), (0.9, 0.6, 0.5, 0.6)), "#FF7E98")
            px, py = cou[-1]
            s = -1 if baisse else 1
            ovale(px + 0.2, py, 0.95, 0.8, "#FF7E98")
            remplir(
                trace(
                    (px + 0.8, py - 0.4),
                    (px + 2.4, py, px + 2.2 * s, py + 1.6),
                    (px + 1.0, py + 0.9, px + 0.5, py + 0.5),
                ),
                "#FFE2C2",
            )
            ovale(px + 0.4, py - 0.1, 0.2, 0.2, "#2E1E2E")

    def lagon():
        """Surface de l'eau jusqu'à l'horizon, et les deux îlots."""
        alea = random.Random(3)
        remplir(
            rect(-1, 37.6, 102, 17),
            degrade(0, 37.6, 0, 53, "#0E9ED2", "#2ED6DA", "#8EF6E2"),
        )
        vagues(38.2, 53, ("#FFFFFF", "#C2FFF2", "#0E9EC2"), alea, 170)
        remplir(
            trace(
                (58, 41.4),
                (68, 37.4, 80, 37.0),
                (92, 36.6, 102, 38.0),
                (102, 43.0),
                (76, 44.2, 58, 41.4),
            ),
            degrade(0, 37, 0, 43, "#FFFFFF", "#FFF2D2", "#F6D8B2"),
        )
        trait(
            trace((58, 41.4), (76, 44.2, 102, 43.0), ferme=False),
            rgba("#FFFFFF", 220),
            0.6,
        )
        remplir(
            trace(
                (74, 38.6),
                (78, 34.8, 86, 35.4),
                (94, 33.4, 102, 35.0),
                (102, 38.8),
                (88, 39.8, 74, 38.6),
            ),
            "#2EA25E",
        )
        boules = [
            (76.6, 36.8, 1.7),
            (80.0, 35.6, 2.1),
            (94.0, 35.4, 2.3),
            (98.4, 34.6, 2.5),
            (90.6, 36.6, 1.7),
        ]
        frondaison(boules, ("#127056", "#2EA25E", "#7ED26E", "#D2F28E"), alea, 0.9)
        phare(86.4, 38.4, 0.94)
        for x, pied, hx, hy, e, g in (
            (96.6, 37.4, 94.8, 22.6, 0.94, 4),
            (75.4, 38.4, 73.0, 26.4, 0.84, 9),
        ):
            palmier(
                x,
                pied,
                hx,
                hy,
                e,
                g,
                ("#12705A", "#2EA25E", "#9EDE6E"),
                ("#7E5A4E", "#D2A27E"),
                "#FFF2A2",
            )
        remplir(
            trace(
                (-1, 38.4),
                (6, 36.2, 16, 36.8),
                (23, 37.4, 27, 39.0),
                (12, 40.4, -1, 39.6),
            ),
            degrade(0, 36, 0, 40, "#FFFFFF", "#FFEBC6"),
        )
        flamant(15.0, 38.0, 0.62, -1, True)
        flamant(4.4, 39.2, 0.7, 1)

    # 1.3 -- Cochons nageurs ---------------------------------------------------

    def cochon(x, y, e, tons, taches, surface=False):
        """Nage vers la droite, groin hors de l'eau ; la surface est en y = 0."""
        clair, moyen, ombre, groin = tons
        with repere(x, y, e):
            corps = trace(
                (-20.4, 1.6),
                (-23.6, -6.4, -17.0, -10.4),
                (-8.0, -15.0, 1.6, -12.8),
                (5.6, -12.2, 7.6, -14.8),
                (10.6, -20.4, 17.0, -20.4),
                (20.4, -20.2, 22.4, -17.8),
                (24.6, -17.2, 27.0, -18.0),
                (28.8, -17.6, 29.0, -14.8),
                (29.0, -12.4, 27.4, -11.8),
                (24.6, -11.2, 22.6, -9.4),
                (19.0, -6.4, 17.0, 0.6),
                (13.4, 9.6, 3.0, 10.8),
                (-9.0, 12.4, -15.4, 9.0),
                (-19.6, 6.4, -20.4, 1.6),
            )

            def patte(points, l, c):
                m = ruban(lisser(points, 8), l)
                m.addEllipse(QPointF(*points[0]), l[0], l[0])
                m.setFillRule(Qt.FillRule.WindingFill)
                remplir(m, c)
                (xa, ya), (xb, yb) = points[-2], points[-1]
                a = math.degrees(math.atan2(yb - ya, xb - xa))
                with repere(xb, yb, 1, a):  # sabot fendu
                    remplir(
                        trace(
                            (-0.4, -1.4),
                            (2.0, -1.5),
                            (2.8, -0.2),
                            (0.6, 0.0),
                            (2.8, 0.2),
                            (2.0, 1.5),
                            (-0.4, 1.4),
                        ),
                        "#5E3E4E",
                    )

            robe = degrade(0, -20, 0, 11, clair, moyen, ombre)
            fond = mix(ombre, "#7E3E8E", 0.3)
            if not surface:
                patte([(12.4, 5.6), (18.8, 9.8), (18.4, 16.6)], (3.6, 2.5, 1.5), fond)
                patte([(-9.0, 7.6), (-5.4, 14.6), (-9.6, 20.4)], (4.2, 2.8, 1.5), fond)
            # Oreille du fond, queue en tire-bouchon
            remplir(
                trace(
                    (13.4, -19.0),
                    (16.4, -25.6, 20.6, -24.4),
                    (20.6, -20.0, 17.6, -17.8),
                ),
                ombre,
            )
            queue = lisser(
                [
                    (-19.6, -6.0),
                    (-22.6, -7.0),
                    (-25.2, -9.4),
                    (-24.4, -12.0),
                    (-22.2, -11.0),
                    (-23.2, -8.2),
                    (-27.0, -8.4),
                ],
                8,
            )
            remplir(ruban(queue, (0.9, 0.7, 0.35)), moyen)
            remplir(corps, robe)
            with decoupe(corps):
                for px, py, rx, ry in taches:
                    tache = QPainterPath()
                    for dx, dy, q in (
                        (0, 0, 1.0),
                        (0.5, 0.35, 0.7),
                        (-0.45, -0.3, 0.72),
                    ):
                        tache.addEllipse(
                            QPointF(px + dx * rx, py + dy * ry), q * rx, q * ry
                        )
                    tache.setFillRule(Qt.FillRule.WindingFill)
                    remplir(tache, "#4E3344")
                halo(14.0, -10.0, 4.4, 3.4, "#FFFFFF", 80)
            if not surface:
                patte([(6.0, 7.0), (9.6, 13.8), (5.0, 19.4)], (4.0, 2.8, 1.6), robe)
                patte(
                    [(-14.6, 5.4), (-18.6, 12.2), (-25.0, 14.4)], (4.6, 3.0, 1.6), robe
                )
            # Groin, bouche, œil et oreille
            ovale(28.0, -14.9, 1.75, 3.0, groin)
            for d in (-1.1, 1.0):
                ovale(28.4, -14.9 + d, 0.55, 0.72, "#8E3E5E")
            courbe(26.8, -11.8, 22.2, -10.8, 19.6, -13.6, "#8E3E5E", 0.6)
            courbe(19.0, -14.4, 19.4, -13.4, 20.2, -13.4, "#8E3E5E", 0.44)
            ovale(20.2, -16.9, 1.35, 1.5, "#FFFFFF")
            ovale(20.5, -16.9, 0.95, 1.12, "#2A1826")
            ovale(20.8, -17.3, 0.36, 0.36, "#FFFFFF")
            courbe(18.6, -18.6, 20.0, -19.6, 21.4, -18.8, "#8E3E5E", 0.36)
            halo(17.4, -13.6, 1.9, 1.4, "#FF4E7E", 130)
            remplir(
                trace(
                    (8.6, -16.6),
                    (5.4, -22.8, 8.4, -26.6),
                    (13.6, -24.6, 15.4, -18.6),
                    (12.4, -14.8, 8.6, -16.6),
                ),
                degrade(8, -26, 14, -16, clair, moyen, ombre),
            )
            remplir(
                trace(
                    (9.6, -17.8), (7.6, -22.0, 9.2, -24.4), (12.4, -22.6, 13.6, -18.6)
                ),
                groin,
            )

    # 1.4 -- Sous la surface ---------------------------------------------------

    def ligne_d_eau(x):
        return 52.6 + 0.7 * math.sin(0.21 * x) + 0.35 * math.sin(0.53 * x + 1.0)

    def contour_eau():
        return trace(
            (-1, 101), *[(x, ligne_d_eau(x)) for x in range(-1, 103, 2)], (102, 101)
        )

    def eau_profonde():
        alea = random.Random(18)
        eau = contour_eau()
        remplir(eau, degrade(0, 52, 0, 92, "#4EE6DA", "#1EB6D2", "#127EB6", "#0E5A9A"))
        with decoupe(eau):
            for k in range(9):  # lumière du jour
                x = -6 + 13.4 * k
                remplir(
                    trace(
                        (x, 50),
                        (x + alea.uniform(3, 6), 50),
                        (x - 6 + alea.uniform(0, 4), 94),
                        (x - 17, 94),
                    ),
                    degrade(0, 52, 0, 92, rgba("#FFFFFF", 96), rgba("#FFFFFF", 0)),
                )
            # Fond de sable
            sable = trace(
                (-1, 101),
                (-1, 85.0),
                (18, 82.0, 40, 85.6),
                (62, 88.6, 80, 85.4),
                (92, 83.4, 102, 85.4),
                (102, 101),
            )
            remplir(sable, degrade(0, 82, 0, 94, "#F2FFE2", "#B2EAD6", "#6EC2C6"))
            with decoupe(sable):
                for j in range(6):
                    y = 85.6 + 1.5 * j
                    for k in range(13):
                        x = -4 + 9 * k + 4 * (j % 2)
                        courbe(
                            x, y, x + 3.5, y - 1.0, x + 7, y, rgba("#5EB6C2", 130), 0.3
                        )

    def coraux():
        alea = random.Random(27)

        def corail(x, y, h, c, angle, niveau=0):
            xb, yb = x + h * math.cos(math.radians(angle)), y + h * math.sin(
                math.radians(angle)
            )
            ligne(x, y, xb, yb, c, 0.2 * h**0.8 + 0.5)
            if niveau < (3 if detail else 2):
                for d in (-26, 24):
                    corail(
                        xb, yb, 0.72 * h, c, angle + d + alea.uniform(-8, 8), niveau + 1
                    )

        corail(5.0, 90.4, 4.2, "#F24E8E", -84)
        corail(95.4, 90.6, 4.2, "#FF8E3E", -96)
        for x, y, r in ((13.4, 90.6, 3.4), (88.0, 91.6, 2.6)):  # corail cerveau
            dome = trace(
                (x - r, y),
                (x - r, y - 1.5 * r, x, y - 1.5 * r),
                (x + r, y - 1.5 * r, x + r, y),
            )
            remplir(
                dome, degrade(0, y - 1.3 * r, 0, y, "#FFE27E", "#E2A23E", "#A8623E")
            )
            with decoupe(dome):
                for k in range(6):
                    courbe(
                        x - r,
                        y - 0.28 * r * k,
                        x + (0.5 if k % 2 else -0.5) * r,
                        y - 0.28 * r * k - 0.6 * r,
                        x + r,
                        y - 0.28 * r * k,
                        "#A8623E",
                        0.28,
                    )
        for k, (x, h) in enumerate(
            ((0.6, 13), (2.6, 9), (98.6, 13), (100.6, 9))
        ):  # herbes marines
            courbe(
                x,
                92,
                x + (2 if k < 2 else -2),
                92 - 0.5 * h,
                x + (0.4 if k < 2 else -0.4),
                92 - h,
                "#2EA27E",
                0.9,
            )

    def merou(x, y, e):
        """Mérou de Nassau, l'œil rond levé vers les pattes."""
        with repere(x, y, e, 12):
            remplir(
                trace(
                    (-3.4, -7.4),
                    (0, -13.4),
                    (2.4, -9.8),
                    (5.0, -13.0),
                    (7.0, -9.2),
                    (9.8, -11.0),
                    (11.4, -6.0),
                    (4, -4),
                ),
                degrade(0, -13, 0, -5, "#FFB26E", "#B2623E"),
            )
            remplir(
                trace(
                    (13.0, -1.6),
                    (20.6, -7.0, 21.0, -5.4),
                    (18.8, 0, 21.0, 6.0),
                    (18.0, 6.4, 13.0, 2.4),
                ),
                degrade(13, 0, 21, 0, "#D28A5E", "#8E4A3E"),
            )
            remplir(
                trace((4.0, 5.4), (6.0, 11.0, 9.6, 10.4), (10.4, 7.0, 10.6, 3.6)),
                "#B2623E",
            )
            corps = trace(
                (-13.4, -1.8),
                (-10.6, -7.6, -3.0, -9.0),
                (7.0, -10.4, 14.4, -2.2),
                (14.4, 2.6),
                (7.0, 8.4, -2.4, 7.2),
                (-8.6, 6.4, -11.4, 3.4),
                (-13.0, 2.8, -13.4, -1.8),
            )
            remplir(corps, degrade(0, -9, 0, 8, "#FFE2B2", "#F2B27E", "#FFF2DE"))
            with decoupe(corps):
                for k, (px, l) in enumerate(
                    ((-3.6, 1.5), (0.4, 1.7), (4.6, 1.6), (8.4, 1.4), (12.0, 1.1))
                ):
                    remplir(
                        ruban(
                            lisser([(px, -10.4), (px + 1.2, -3), (px - 0.2, 6.4)], 6),
                            (l, 1.2 * l, 0.3 * l),
                        ),
                        rgba("#9E4E36", 225),
                    )
                remplir(
                    ruban(
                        lisser([(-13, -4.6), (-8, -6.6), (-3.0, -5.4)], 6),
                        (0.6, 0.9, 0.6),
                    ),
                    rgba("#9E4E36", 225),
                )
            remplir(
                trace((-1.4, 1.4), (3.6, 1.2, 5.4, 4.0), (4.2, 6.4, -0.6, 4.6)),
                degrade(-1, 0, 5, 0, "#FFC28E", "#D2825E"),
            )
            for k in range(4):
                ligne(0, 2.6, 4.2, 3.0 + 0.7 * k, "#9E4E36", 0.2)
            ovale(-12.0, 1.0, 1.5, 2.2, "#7E2E3E")  # bouche bée
            trait(
                trace(
                    (-13.0, -0.8),
                    (-14.2, 1.0, -12.4, 3.2),
                    (-10.0, 2.6, -10.8, -0.2),
                    (-11.6, -1.4, -13.0, -0.8),
                ),
                "#D2825E",
                0.6,
            )
            ovale(-7.6, -3.0, 2.3, 2.3, "#FFFFFF")
            ovale(-8.1, -3.9, 1.3, 1.3, "#241832")
            ovale(-8.5, -4.4, 0.42, 0.42, "#FFFFFF")

    def petit_poisson(x, y, e, sens, c1, c2):
        with repere(x, y, e, 0, sens):
            remplir(trace((-2.4, 0), (-4.2, -1.8), (-3.8, 0), (-4.2, 1.8)), c2)
            remplir(
                trace((3.0, 0), (0.6, -2.4, -2.6, 0), (0.6, 2.4, 3.0, 0)),
                degrade(0, -1.4, 0, 1.4, c1, c1, c2),
            )
            ovale(1.7, -0.3, 0.42, 0.42, "#FFFFFF")
            ovale(1.8, -0.3, 0.24, 0.26, "#1E1428")

    def conque(x, y, e):
        """Conque reine, lèvre rose déployée."""
        with repere(x, y, e, -8):
            halo(0, 3.4, 11, 1.6, "#2E7E9E", 200)
            coquille = trace(
                (-11.6, 1.8),
                (-9.0, -0.6),
                (-8.6, -3.4),
                (-6.0, -3.6),
                (-5.0, -6.8),
                (-2.4, -5.8),
                (-0.6, -9.2),
                (1.6, -6.6),
                (4.6, -8.8),
                (5.6, -5.0),
                (10.8, -3.6, 11.6, 1.0),
                (9.0, 4.6, 0, 4.4),
                (-7.0, 4.4, -11.6, 1.8),
            )
            remplir(coquille, degrade(0, -9, 0, 4, "#FFF6DE", "#F6C68E", "#C27E5E"))
            with decoupe(coquille):
                for k in range(6):
                    courbe(
                        -9 + 3.1 * k,
                        -8,
                        -7.6 + 3.1 * k,
                        -2,
                        -9.6 + 3.1 * k,
                        4,
                        rgba("#A85E4E", 150),
                        0.34,
                    )
            levre = trace(
                (-6.0, 2.6),
                (-1.0, -3.4, 6.0, -2.8),
                (11.2, -2.0, 11.8, 1.6),
                (8.0, 5.0, 0.4, 4.4),
                (-3.6, 4.2, -6.0, 2.6),
            )
            remplir(levre, degrade(-4, 0, 11, 0, "#FF5E8E", "#FF9EB2", "#FFE2D6"))
            remplir(
                trace((-4.4, 2.6), (0.4, -1.6, 6.4, -0.8), (3.4, 2.6, -4.4, 2.6)),
                "#C22E62",
            )

    def etoile_de_mer(x, y, r, angle):
        remplir(
            etoile(x, y, r, 0.46, 5, angle),
            degrade(x, y - r, x, y + r, "#FFB24E", "#F2622E"),
        )
        for k in range(5):
            t = math.radians(angle + 72 * k)
            for q in (0.25, 0.5, 0.72):
                ovale(
                    x + q * r * math.cos(t),
                    y + q * r * math.sin(t),
                    0.09 * r,
                    0.09 * r,
                    "#FFF2C2",
                )

    def bulles():
        alea = random.Random(5)
        for _ in range(nombre(34)):
            x, y = alea.choice(((19, 72), (45, 70), (58, 64), (75, 62))), 0
            px, py, r = (
                x[0] + alea.gauss(0, 4),
                x[1] + alea.uniform(-12, 7),
                alea.uniform(0.3, 0.9),
            )
            if py > 55:
                ovale(px, py, r, r, rgba("#FFFFFF", 70))
                cercle = QPainterPath()
                cercle.addEllipse(QPointF(px, py), r, r)
                trait(cercle, rgba("#FFFFFF", 200), 0.16)

    def surface():
        """Ménisque brillant et éclaboussures."""
        bord = trace(*[(x, ligne_d_eau(x)) for x in range(-1, 103, 2)], ferme=False)
        trait(bord, rgba("#0E8EB2", 150), 1.7)
        trait(bord, "#E2FFFA", 0.9)
        alea = random.Random(8)
        for xc, l in ((12, 3), (55, 4), (31, 14)):  # éclaboussures
            for _ in range(nombre(11)):
                px = xc + alea.uniform(-l, l)
                ovale(
                    px,
                    ligne_d_eau(px) - alea.uniform(-0.3, 2.4),
                    alea.uniform(0.2, 0.6),
                    alea.uniform(0.2, 0.6),
                    "#FFFFFF",
                )

    def frise():
        """Franges de papier crépon superposées."""
        remplir(rect(-1, 93.2, 102, 8), "#FFC72C")
        for y, l, tons in (
            (93.2, 3.0, ("#00778B", "#00A2B2")),
            (95.6, 3.0, ("#F2387E", "#FF6EA2")),
            (98.0, 3.0, ("#1A1428", "#3E2E52")),
        ):
            for k in range(68):
                x = -1 + 1.5 * k
                h = l * (0.86 + 0.14 * math.sin(2.1 * k))
                remplir(
                    trace(
                        (x, y),
                        (x + 1.4, y),
                        (x + 1.5, y + h),
                        (x + 0.75, y + h - 0.5),
                        (x, y + h),
                    ),
                    tons[k % 2],
                )
        remplir(rect(-1, 93.2, 102, 0.6), "#FFF6D2")

    def drapeau():
        """Triangle noir, bandes aigue-marine et or."""
        l, h = 22.0, 11.0
        with cadre_drapeau(l, h):
            remplir(rect(0, 0, l, h), "#00778B")
            remplir(rect(0, h / 3, l, h / 3), "#FFC72C")
            remplir(trace((0, 0), (0.866 * h, h / 2), (0, h)), "#000000")

    # 1.5 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        lagon()
        cochon(
            75.0,
            48.0,
            0.48,
            ("#D28E62", "#A8603E", "#6E3A32", "#E2A27E"),
            ((-9, -8, 4.4, 3.4),),
            True,
        )
        eau_profonde()
        cochon(
            34.0,
            53.4,
            1.06,
            ("#FFD6D2", "#FFA8AE", "#E2728E", "#FF8EA2"),
            (
                (-12, -7.4, 4.6, 4.2),
                (-0.6, -10.4, 3.0, 3.6),
                (-4.6, 5.4, 3.6, 2.8),
                (16.6, -20, 3.0, 2.2),
            ),
        )
        remplir(
            contour_eau(),
            degrade(0, 52, 0, 78, rgba("#5EE2F2", 40), rgba("#2E9EE2", 52)),
        )
        coraux()
        petit_poisson(90.0, 62.0, 0.9, -1, "#FFD23E", "#2E5EC2")
        petit_poisson(94.6, 66.4, 0.8, -1, "#FFD23E", "#2E5EC2")
        petit_poisson(88.0, 68.0, 0.7, -1, "#FFD23E", "#2E5EC2")
        petit_poisson(9.0, 76.0, 0.9, 1, "#FF8EB2", "#8E3EC2")
        petit_poisson(14.4, 79.4, 0.7, 1, "#FF8EB2", "#8E3EC2")
        conque(33.0, 88.0, 1.0)
        etoile_de_mer(52.4, 90.4, 3.0, -80)
        merou(73.0, 76.0, 0.98)
        bulles()
        surface()
        assombrir_bords("#0E3E7E", 80)
        frise()
        drapeau()
    finally:
        painter.restore()
