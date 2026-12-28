################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.056 – Comores                                                            #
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


def draw_comoros_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    On croyait le cœlacanthe éteint depuis 66 millions d'années ; aux Comores, les pêcheurs de nuit
    l'appelaient gombessa et le remontaient de temps en temps. En voici un qui fait coucou d'une de ses
    nageoires charnues. Pirogue galawa, mosquée de Moroni, Karthala et ylang-ylang ; le croissant et
    les quatre étoiles sont ceux du drapeau. Frise de poissons fossiles et d'ammonites.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (55.0, 17.0)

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

    def croissant(x, y, r, dx, dy, r2, couleur):
        """Disque de rayon r, échancré par un disque de rayon r2 décalé de (dx, dy)."""
        with repere(x, y, r / 100):  # grande échelle : contours nets
            plein, creux = QPainterPath(), QPainterPath()
            plein.addEllipse(QPointF(0, 0), 100, 100)
            creux.addEllipse(
                QPointF(dx * 100 / r, dy * 100 / r), r2 * 100 / r, r2 * 100 / r
            )
            remplir(plein.subtracted(creux), couleur)

    def vers_soleil(x, y):
        """Direction unitaire du point vers le soleil."""
        dx, dy = SOLEIL[0] - x, SOLEIL[1] - y
        n = math.hypot(dx, dy) or 1
        return dx / n, dy / n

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

    # 1.2 -- Nuit de pêche au large de Moroni ----------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 60),
            degrade(0, 0, 0, 54, "#0A1440", "#16337A", "#2E6EA2", "#7EC2C2"),
        )
        etoiles(150, 46, random.Random(66))
        x, y = SOLEIL
        halo(x, y, 32, 28, "#A2DCF2", 150)
        croissant(x, y, 8.6, 3.6, 0, 7.4, "#FFF6CE")
        for k in range(4):
            remplir(etoile(x + 3.4, y - 5.0 + 3.35 * k, 1.35), "#FFFFFF")

    def karthala():
        """Volcan-bouclier, ceinturé de nuages."""
        cone = trace(
            (-1, 47),
            (12, 40, 26, 34.0),
            (33, 30.6, 40, 31.2),
            (46, 32.6, 52, 31.0),
            (62, 34, 76, 43),
            (88, 48, 101, 50),
            (101, 56),
            (-1, 56),
        )
        remplir(cone, degrade(0, 31, 0, 54, "#3E6EA2", "#1E4676", "#12305E"))
        trait(
            trace(
                (-1, 47),
                (12, 40, 26, 34.0),
                (33, 30.6, 40, 31.2),
                (46, 32.6, 52, 31.0),
                (62, 34, 76, 43),
                (88, 48, 101, 50),
                ferme=False,
            ),
            degrade(
                4,
                0,
                98,
                0,
                rgba("#C2EAF6", 0),
                rgba("#C2EAF6", 150),
                rgba("#C2EAF6", 0),
            ),
            0.4,
        )
        alea = random.Random(2361)
        for x, y, l, h in (
            (25, 41.0, 11, 2.6),
            (62, 42.4, 12, 2.6),
            (45, 38.6, 7, 1.7),
        ):
            nuage(x, y, l, h, "#C2E6F2", "#8EBAD6", "#3E6292", alea, 20)

    def moroni():
        """L'ancienne mosquée du Vendredi et ses arcades, au bord de l'eau."""
        cote = trace(
            (-1, 50), (12, 47.6, 28, 49.6), (40, 51.6, 52, 53.6), (52, 57), (-1, 57)
        )
        remplir(cote, "#0E2A4E")
        for x, h, e in (
            (-0.6, 11, 0.8),
            (31.0, 12, 0.8),
            (36.0, 9, 0.66),
            (45.4, 7, 0.5),
        ):
            palmier(
                x,
                52,
                x + 1.8,
                52 - h,
                e,
                int(7 * x),
                ("#0E3E56", "#1E5E66", "#3E8E82"),
                ("#0E2242", "#2E4E72"),
                "#A2E2E2",
                None,
            )
        blanc = degrade(5, 0, 29, 0, "#F2FAFF", "#BEDCEE", "#7EA2C6")
        remplir(rect(5.0, 45.6, 21.0, 8.6), blanc)
        remplir(rect(7.4, 40.4, 14.6, 5.4), blanc)
        for y, x1, n, pas, l, h in (
            (54.2, 5.8, 7, 2.86, 2.0, 5.6),
            (45.6, 8.0, 6, 2.34, 1.6, 3.6),
        ):
            for k in range(n):
                x = x1 + pas * k
                remplir(
                    trace(
                        (x, y),
                        (x, y - h + l / 2),
                        (x, y - h, x + l / 2, y - h),
                        (x + l, y - h, x + l, y - h + l / 2),
                        (x + l, y),
                    ),
                    degrade(0, y - h, 0, y, "#FFD27E", "#FF9E4E"),
                )
        for y, a, b in ((45.6, 4.4, 26.6), (40.4, 6.8, 22.6)):
            ligne(a, y, b, y, "#FFFFFF", 0.6)
        remplir(
            rect(9.6, 32.0, 3.6, 8.4), degrade(9.6, 0, 13.2, 0, "#FFFFFF", "#8EB2D2")
        )
        remplir(rect(9.0, 37.4, 4.8, 0.8), "#FFFFFF")
        remplir(rect(9.0, 32.0, 4.8, 0.8), "#FFFFFF")
        remplir(
            trace((9.6, 32), (9.4, 28.6, 11.4, 27.4), (13.4, 28.6, 13.2, 32)),
            degrade(9.6, 0, 13.6, 0, "#FFFFFF", "#8EB2D2"),
        )
        ligne(11.4, 27.6, 11.4, 25.6, "#FFE28E", 0.34)
        remplir(rect(10.6, 34.0, 1.6, 2.4), "#FFD27E")
        for x, y in (
            (28.6, 52.4),
            (33.6, 53.0),
            (39.6, 53.2),
            (43.0, 53.8),
        ):  # lampes du village
            halo(x, y, 1.6, 1.3, "#FFC26E", 220)
            ovale(x, y, 0.3, 0.3, "#FFF2C2")

    def mer():
        alea = random.Random(1952)
        remplir(
            rect(-1, 54.0, 102, 47),
            degrade(0, 54, 0, 92, "#4E9EB6", "#1E5E92", "#123E76", "#0A2250"),
        )
        vagues(54.6, 92, ("#A2E2EE", "#0A2A5A", "#5EB2CE"), alea, 230)
        reflets(56, 55, 78, ("#FFFFFF", "#D2F6FF"), alea, 34, 9)
        reflets(13, 55, 64, ("#FFC27E", "#FFE2A2"), alea, 16, 9)

    # 1.3 -- Le gombessa -------------------------------------------------------

    def nageoire(x, y, angle, l, large):
        """Nageoire charnue : pédoncule écailleux, puis éventail de rayons."""
        with repere(x, y, 1, angle, 1):
            eventail = [(0.42 * l, -0.3 * large)]
            n = 9
            for k in range(n + 1):
                a = -0.95 + 1.9 * k / n
                r = l * (1.0 - 0.1 * a * a)
                eventail.append(
                    (0.34 * l + 0.66 * r * math.cos(a), 0.92 * large * math.sin(a))
                )
            eventail.append((0.42 * l, 0.3 * large))
            voile = trace(*eventail)
            remplir(voile, degrade(0.4 * l, 0, l, 0, "#3E66A2", "#8EC2E2"))
            rayons_ = QPainterPath()
            for px, py in eventail[1:-1]:
                rayons_.moveTo(0.5 * l, 0.3 * py)
                rayons_.lineTo(px, py)
            trait(rayons_, rgba("#122E66", 170), 0.3)
            trait(trace(*eventail[1:-1], ferme=False), "#D2F2FF", 0.34)
            pied = trace(
                (-0.12 * l, -0.42 * large),
                (0.3 * l, -0.52 * large, 0.62 * l, -0.2 * large),
                (0.72 * l, 0, 0.62 * l, 0.2 * large),
                (0.3 * l, 0.52 * large, -0.12 * l, 0.42 * large),
                (-0.36 * l, 0, -0.12 * l, -0.42 * large),
            )
            remplir(
                pied, degrade(0, -0.4 * large, 0, 0.4 * large, "#5E8EC6", "#2E5292")
            )
            for px, py in ((0.1, -0.16), (0.28, 0.12), (0.44, -0.08)):
                ovale(px * l, py * large, 0.05 * l, 0.045 * l, "#DCF2FF")

    def coelacanthe():
        """De profil, tourné vers la droite du repère."""
        # Queue à trois lobes
        for s in (-1, 1):
            lobe = trace(
                (-17, 3.0 * s),
                (-23, 11.0 * s, -31.0, 9.0 * s),
                (-33.6, 5.4 * s, -33.0, 1.4 * s),
                (-26, 0.6 * s, -18, 0),
            )
            remplir(lobe, degrade(-33, 0, -18, 0, "#7EB2DA", "#2E5292"))
            raies = QPainterPath()
            for k in range(8):
                raies.moveTo(-20 - 0.9 * k, (4.6 - 0.45 * k) * s)
                raies.lineTo(-24.6 - 1.1 * k, (9.4 - 0.95 * k) * s)
            trait(raies, rgba("#122E66", 150), 0.3)
        remplir(
            trace(
                (-24, -2.2),
                (-35, -3.0),
                (-40.6, -1.8, -40.6, 0),
                (-40.6, 1.8, -35, 3.0),
                (-24, 2.2),
            ),
            degrade(-40, 0, -24, 0, "#A2D2EE", "#3E66A2"),
        )
        for k in range(4):
            ligne(
                -30, -1.2 + 0.8 * k, -39.4, -1.8 + 1.2 * k, rgba("#122E66", 150), 0.26
            )
        # Première dorsale, à épines
        dorsale = trace(
            (6.4, -7.6),
            (6.0, -14.0),
            (3.6, -13.0),
            (2.0, -15.0),
            (-0.2, -13.0),
            (-2.6, -13.6),
            (-3.6, -10.8),
            (-5.0, -10.4),
            (-4.4, -7.4),
        )
        remplir(dorsale, degrade(0, -15, 0, -8, "#8EC2E2", "#3E66A2"))
        for a, b, c, d in (
            (5.4, -8, 6.0, -13.8),
            (3.2, -8, 2.0, -14.8),
            (0.4, -8, -2.4, -13.4),
            (-2.4, -8, -4.8, -10.4),
        ):
            ligne(a, b, c, d, "#DCF2FF", 0.44)
        nageoire(-11.6, -5.0, -128, 9.4, 4.0)
        nageoire(-12.4, 5.0, 122, 9.6, 4.2)
        nageoire(-1.6, 6.6, 104, 10.0, 4.4)
        # Corps
        contour = [
            (-23.6, 3.4),
            (-15, 5.8),
            (-4, 8.0),
            (8, 8.8),
            (17.0, 7.8),
            (23.0, 5.2),
            (25.0, 0.6),
            (23.6, -3.6),
            (18.6, -7.4),
            (9.0, -9.2),
            (-4, -8.8),
            (-15, -6.0),
            (-23.6, -3.4),
        ]
        corps = trace(*lisser([*contour, contour[0]], 8))
        remplir(corps, degrade(0, -9, 0, 9, "#2E4E92", "#4E7EBE", "#7EAEDA"))
        with decoupe(corps):
            ecailles = QPainterPath()
            for i in range(9):
                for j in range(15):
                    px, py = 7.4 - 2.2 * j - 1.1 * (i % 2), -8.4 + 2.1 * i
                    ecailles.moveTo(px, py - 1.0)
                    ecailles.quadTo(px - 1.7, py, px, py + 1.0)
            trait(ecailles, rgba("#1A3672", 120), 0.3)
            alea = random.Random(400)
            taches = QPainterPath()
            for _ in range(34):
                px, py = alea.uniform(-22, 21), alea.uniform(-8, 7.4)
                if px > 13 and abs(py + 2.4) < 4.4:
                    continue
                r = alea.uniform(0.5, 1.5)
                pts = [
                    (
                        px + r * math.cos(math.tau * q / 7) * alea.uniform(0.6, 1.3),
                        py
                        + 0.8 * r * math.sin(math.tau * q / 7) * alea.uniform(0.6, 1.3),
                    )
                    for q in range(7)
                ]
                taches.addPath(trace(*lisser([*pts, pts[0]], 3)))
            taches.setFillRule(Qt.FillRule.WindingFill)
            remplir(taches, "#E6F6FF")
            halo(4, 9, 18, 4.4, "#FFC98E", 120)  # reflet de la lanterne
        trait(trace((9.6, -7.8), (5.4, -1.0, 9.4, 6.8), ferme=False), "#1A3672", 0.6)
        # Tête
        ovale(16.4, -3.0, 3.5, 3.5, "#1A3672")
        ovale(
            16.6, -3.0, 2.9, 2.9, radial(16.6, -3, 3.2, "#FFFBC2", "#E2F27E", "#8ED29E")
        )
        ovale(17.2, -2.8, 1.5, 1.7, "#0A0E22")
        ovale(17.8, -3.6, 0.55, 0.55, "#FFFFFF")
        courbe(12.6, -5.8, 15.6, -8.0, 19.4, -6.0, "#1A3672", 0.7)
        sourire = trace((23.8, 1.8), (20.4, 5.2, 14.4, 3.6), (18.6, 3.2, 23.8, 1.8))
        remplir(sourire, "#6E1E3E")
        trait(trace((24.2, 1.6), (18.6, 3.4, 13.8, 3.2), ferme=False), "#122E66", 0.6)
        courbe(13.2, 2.4, 13.0, 3.4, 13.8, 4.0, "#122E66", 0.5)
        ovale(12.8, 1.6, 1.3, 0.8, rgba("#FF9EA2", 130))
        for px, py in ((22.4, -2.2), (23.6, -0.8)):
            ovale(px, py, 0.36, 0.26, "#122E66")
        nageoire(8.0, 4.6, 62, 15.0, 5.8)  # le coucou

    def salut(x, y):
        """Le geste, en trois arcs."""
        for k, a in enumerate((-108, 118)):
            for r in (7.0, 8.6):
                arc = QPainterPath()
                arc.arcMoveTo(QRectF(x - r, y - r, 2 * r, 2 * r), -a - 16)
                arc.arcTo(QRectF(x - r, y - r, 2 * r, 2 * r), -a - 16, 32)
                trait(arc, rgba("#FFFFFF", 230 - 30 * k), 0.6)

    # 1.4 -- La galawa et son pêcheur ------------------------------------------

    def membre(points, largeurs, couleur):
        """Bras ou jambe, articulation arrondie."""
        p = ruban(lisser(points, 8), largeurs)
        p.addEllipse(QPointF(*points[0]), largeurs[0], largeurs[0])
        p.setFillRule(Qt.FillRule.WindingFill)
        remplir(p, couleur)

    def lanterne(x, y):
        halo(x, y, 24, 21, "#FFA24E", 130)
        halo(x, y, 10, 9.4, "#FFE28E", 230)
        trait(
            trace((x - 1.8, y - 2.8), (x, y - 6.6, x + 1.8, y - 2.8), ferme=False),
            "#8E6A5E",
            0.4,
        )
        remplir(rect(x - 1.9, y - 3.2, 3.8, 0.9), "#5E3E3E")
        remplir(
            trace(
                (x - 1.5, y - 2.4),
                (x - 2.5, y, x - 1.6, y + 2.4),
                (x + 1.6, y + 2.4),
                (x + 2.5, y, x + 1.5, y - 2.4),
            ),
            "#FFF6C2",
        )
        remplir(
            trace(
                (x, y - 1.6),
                (x + 1.3, y + 0.9, x, y + 1.7),
                (x - 1.3, y + 0.9, x, y - 1.6),
            ),
            "#FF9E2E",
        )
        remplir(rect(x - 2.1, y + 2.3, 4.2, 1.5), "#5E3E3E")

    def pecheur(x, y, e):
        """Assis, à la renverse, la bouche ouverte et le kofia qui saute."""
        peau, ombre, clair = "#8E5438", "#4E2A34", "#F2A25E"
        with repere(x, y, e):
            membre([(-1.0, -3.0), (7.4, -9.0), (10.6, -0.4)], (3.0, 2.4, 1.6), ombre)
            membre(
                [(-2.0, -18.6), (-10.0, -19.4), (-11.6, -26.6)], (1.9, 1.6, 1.0), ombre
            )
            for a in (-140, -106, -72, -38):
                t = math.radians(a)
                ligne(
                    -11.8,
                    -27.2,
                    -11.8 + 2.6 * math.cos(t),
                    -27.2 + 2.6 * math.sin(t),
                    ombre,
                    0.85,
                )
            torse = trace(
                (-6.4, -20.0),
                (-2.4, -22.4, 1.8, -20.0),
                (4.0, -15.0, 3.6, -9.0),
                (3.8, -4.0, 2.6, -1.0),
                (-4.6, -1.0),
                (-6.8, -9.6, -6.4, -20.0),
            )
            remplir(torse, degrade(-7, 0, 4, 0, "#1E6E6E", "#2EB29E", "#FFD28E"))
            with decoupe(torse):
                for k in range(5):
                    courbe(
                        -8,
                        -17.4 + 3.6 * k,
                        -1,
                        -15.6 + 3.6 * k,
                        5,
                        -17.4 + 3.6 * k,
                        rgba("#FFFFFF", 150),
                        0.7,
                    )
            kikoi = trace(
                (-5.0, -4.0),
                (2.6, -5.4),
                (8.0, -9.8, 10.4, -7.0),
                (11.4, -3.6, 9.4, 0),
                (-5.4, 0),
            )
            remplir(kikoi, degrade(-5, 0, 11, 0, "#8E1E3E", "#E23E4E", "#FF9E5E"))
            with decoupe(kikoi):
                for k in range(5):
                    ligne(-6 + 4.2 * k, -11, -3 + 4.2 * k, 1, "#FFE2A2", 0.44)
            remplir(ruban([(-2.4, -20.6), (-3.0, -24.4)], (2.5, 2.0)), ombre)
            ovale(-7.4, -28.0, 0.9, 1.2, ombre)
            ovale(-3.4, -28.0, 4.1, 4.4, degrade(-8, 0, 1, 0, ombre, peau, clair))
            remplir(
                trace(
                    (-7.4, -28.4),
                    (-7.8, -33.0, -3.4, -32.8),
                    (0, -32.8, 0.4, -30.6),
                    (-4.0, -31.0, -5.8, -28.8),
                ),
                "#1A1220",
            )
            for px in (-3.0, 0):
                ovale(px, -29.2, 1.3, 1.55, "#FFFFFF")
                ovale(px + 0.4, -29.0, 0.55, 0.7, "#140C14")
                courbe(px - 1.2, -31.6, px, -32.4, px + 1.2, -31.6, "#1A1220", 0.5)
            ovale(-0.4, -27.2, 0.9, 0.7, clair)
            ovale(-1.4, -25.2, 1.2, 1.6, "#5E1222")
            with repere(-6.4, -37.0, 1, -22):  # kofia brodé
                remplir(
                    trace(
                        (-3.6, 1.8),
                        (-3.4, -1.8),
                        (3.4, -1.8),
                        (3.6, 1.8),
                        (0, 2.8, -3.6, 1.8),
                    ),
                    degrade(-3.6, 0, 3.6, 0, "#D2DCF2", "#FFFFFF"),
                )
                ovale(0, -1.8, 3.4, 0.8, "#FFFFFF")
                for k in range(5):
                    remplir(etoile(-2.8 + 1.4 * k, 0.4, 0.75, 0.5, 4), "#E2A23E")
            for px in (-9.8, -4.6):
                ligne(px, -33.8, px - 0.5, -35.2, "#FFFFFF", 0.44)
            membre(
                [(0.4, -18.6), (7.6, -16.4), (10.4, -23.6)],
                (2.1, 1.7, 1.1),
                degrade(0, 0, 11, 0, peau, clair),
            )
            for a in (-142, -108, -74, -40):
                t = math.radians(a)
                ligne(
                    10.6,
                    -24.2,
                    10.6 + 2.8 * math.cos(t),
                    -24.2 + 2.8 * math.sin(t),
                    clair,
                    0.9,
                )

    def galawa(x, y, e):
        """Pirogue à balancier."""
        with repere(x, y, e):
            ovale(0, 5.4, 30, 1.6, rgba("#06122E", 150))
            coque = trace(
                (-29.0, -3.0),
                (-26.0, 0.0, -18, 0.4),
                (18, 0.4),
                (26.0, 0.0, 30.0, -3.8),
                (29.0, 2.4, 22.0, 5.4),
                (-20.0, 5.4),
                (-27.0, 3.2, -29.0, -3.0),
            )
            remplir(coque, degrade(-28, 0, 30, 0, "#5E3438", "#A85E3E", "#F2A25E"))
            trait(
                trace(
                    (-28.4, -2.4),
                    (-25.6, 0.7, -18, 1.1),
                    (18, 1.1),
                    (25.6, 0.7, 29.4, -3.2),
                    ferme=False,
                ),
                "#FFD28E",
                0.6,
            )
            for k in range(9):
                remplir(
                    trace(
                        (-16.4 + 4 * k, 3.4),
                        (-14.6 + 4 * k, 2.0),
                        (-12.8 + 4 * k, 3.4),
                        (-14.6 + 4 * k, 4.6),
                    ),
                    rgba("#FFF2D2", 190),
                )
            for px in (-14.0, 14.0):  # bras du balancier
                trait(
                    trace((px, 0.2), (px + 1.6, 1.4, px + 1.6, 9.4), ferme=False),
                    "#7E4A3A",
                    1.0,
                )
            flotteur = trace(
                (-22.0, 9.0),
                (-19.0, 11.2, -10, 11.2),
                (16, 11.2),
                (22.0, 11.0, 25.0, 8.4),
                (21.0, 13.2, 14.0, 13.4),
                (-14.0, 13.4),
                (-20.0, 13.0, -22.0, 9.0),
            )
            remplir(flotteur, degrade(-22, 0, 25, 0, "#6E3E38", "#D28A56"))
            for k in range(7):
                ligne(
                    -20 + 7 * k,
                    14.0 + 0.4 * (k % 2),
                    -15 + 7 * k,
                    14.0 + 0.4 * (k % 2),
                    rgba("#C2F2FF", 170),
                    0.5,
                )

    def premier_plan():
        """Remous et eau translucide devant le poisson."""
        nappe = trace(
            (56, 72.4),
            (66, 69.6, 76, 71.4),
            (88, 73.6, 101, 70.4),
            (101, 101),
            (50, 101),
            (52, 80, 56, 72.4),
        )
        remplir(
            nappe,
            degrade(
                0, 70, 0, 92, rgba("#2E7EAE", 120), rgba("#12407A", 215), "#0A2250"
            ),
        )
        for rx, a in ((15, 230), (20, 140), (26, 80)):
            trait(
                trace(
                    (79 - rx, 72.0), (79, 72.0 + 0.36 * rx, 79 + rx, 71.6), ferme=False
                ),
                rgba("#E2FBFF", a),
                0.8,
            )
        alea = random.Random(8)
        ecume = QPainterPath()
        for _ in range(26):
            x, r = alea.uniform(66, 92), alea.uniform(0.5, 1.3)
            ecume.addEllipse(QPointF(x, 72.4 - alea.uniform(0, 1.2)), r, 0.8 * r)
        for _ in range(nombre(40)):
            t, d = alea.uniform(-2.7, -0.4), alea.uniform(8, 20)
            q = alea.uniform(0.16, 0.5)
            ecume.addEllipse(
                QPointF(79 + d * math.cos(t), 74 + 0.8 * d * math.sin(t)), q, q
            )
        ecume.setFillRule(Qt.FillRule.WindingFill)
        remplir(ecume, "#F2FDFF")
        for x, y, l in (
            (44, 86.4, 9),
            (52, 83.0, 6),
            (36, 89.6, 12),
            (60, 88.4, 8),
            (24, 87.6, 7),
        ):  # lanterne sur l'eau
            ligne(x, y, x + l, y, rgba("#FFB25E", 170), 0.8)

    def ylang():
        """Rameau d'ylang-ylang, la fleur à parfum."""
        trait(trace((101, 4), (92, 5, 84, 11.4), ferme=False), "#3E6E4E", 0.9)
        for x, y, a, l in (
            (96, 4.4, 150, 11),
            (93, 5.0, -168, 11),
            (90, 6.8, 96, 11),
            (98, 4.2, 74, 13),
            (86, 10.0, 160, 10),
            (101, 12, 160, 10),
        ):
            feuille(x, y, a, l, 0.36 * l, "#1E6E56", "#8EDAA2")
        for x, y, e in ((88.0, 13.4, 1.0), (96.0, 17.4, 1.15), (81.6, 15.4, 0.8)):
            ligne(x, y - 4.4 * e, x, y, "#7E9E4E", 0.5)
            for a, l in (
                (138, 7.4),
                (116, 8.6),
                (96, 9.2),
                (78, 8.8),
                (56, 8.0),
                (34, 6.6),
            ):
                with repere(x, y, e, a):
                    remplir(
                        trace((0, 0), (0.4 * l, -1.7, l, 0.6), (0.5 * l, 1.2, 0, 0)),
                        degrade(0, 0, l, 0, "#FFE22E", "#FFF69E"),
                    )
                    courbe(
                        0.6, 0, 0.5 * l, -0.4, 0.9 * l, 0.4, rgba("#C29E1E", 170), 0.2
                    )
            ovale(x, y, 0.9 * e, 0.8 * e, "#C2C23E")

    # 1.5 -- Frise et drapeau --------------------------------------------------

    def frise():
        """Dalles à fossiles."""
        c = 100 / 7
        alea = random.Random(65)
        for k in range(8):
            x = c * k
            remplir(
                rect(x - c / 2, 92.9, c, 8),
                (
                    degrade(0, 93, 0, 100, "#F2D29E", "#D2A26E")
                    if k % 2
                    else degrade(0, 93, 0, 100, "#E2BE92", "#BE8E66")
                ),
            )
            for _ in range(10):
                ovale(
                    x + alea.uniform(-6.6, 6.6),
                    alea.uniform(93.6, 99.6),
                    0.26,
                    0.2,
                    rgba("#8E5E42", 110),
                )
            brun = "#6E3E2E"
            if k % 2:  # ammonite
                spire = [
                    (
                        x + (0.3 + 0.135 * q) * math.cos(0.52 * q),
                        96.5 + (0.3 + 0.135 * q) * math.sin(0.52 * q),
                    )
                    for q in range(23)
                ]
                trait(trace(*lisser(spire, 3), ferme=False), brun, 0.62)
                for q in range(11, 23):
                    a = 0.52 * q
                    r = 0.3 + 0.135 * q
                    ligne(
                        x + (r - 0.85) * math.cos(a),
                        96.5 + (r - 0.85) * math.sin(a),
                        x + r * math.cos(a),
                        96.5 + r * math.sin(a),
                        brun,
                        0.26,
                    )
            else:  # poisson
                ligne(x - 3.6, 96.5, x + 2.4, 96.5, brun, 0.5)
                aretes = QPainterPath()
                for q in range(7):
                    h = 1.9 - 0.2 * abs(q - 4)
                    for s in (-1, 1):
                        aretes.moveTo(x - 2.6 + 0.72 * q, 96.5)
                        aretes.lineTo(x - 3.2 + 0.72 * q, 96.5 + h * s)
                trait(aretes, brun, 0.34)
                tete = trace(
                    (x + 2.2, 94.6),
                    (x + 5.2, 95.0, 5.4 + x, 96.7),
                    (x + 4.6, 98.4, x + 2.2, 98.4),
                    (x + 3.0, 96.5, x + 2.2, 94.6),
                )
                remplir(tete, brun)
                ovale(x + 3.7, 96.0, 0.5, 0.5, "#F2D29E")
                for s in (-1, 1):
                    remplir(
                        trace(
                            (x - 3.4, 96.5),
                            (x - 5.8, 96.5 + 2.4 * s),
                            (x - 5.0, 96.5 + 0.3 * s),
                        ),
                        brun,
                    )
            ligne(x + c / 2, 92.9, x + c / 2, 100, "#8E5E42", 0.4)
        ligne(-1, 92.9, 101, 92.9, "#FFE9BE", 0.5)

    def drapeau():
        l, h = 21.0, 12.6
        with cadre_drapeau(l, h):
            for k, c in enumerate(("#FFD100", "#FFFFFF", "#EF3340", "#003DA5")):
                painter.fillRect(QRectF(0, k * h / 4, l, h / 4), QColor(c))
            remplir(trace((0, 0), (l / 2, h / 2), (0, h)), "#009639")
            croissant(0.167 * l, h / 2, 0.236 * h, 0.055 * l, 0, 0.216 * h, "#FFFFFF")
            for k in range(4):
                remplir(
                    etoile(0.209 * l, h / 2 + (k - 1.5) * 0.105 * h, 0.052 * h),
                    "#FFFFFF",
                )

    # 1.6 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        karthala()
        moroni()
        mer()
        ylang()
        with repere(80.0, 59.0, 0.98, 58, -1):
            coelacanthe()
        premier_plan()
        trait(
            trace(
                (56.6, 70.0),
                (56.2, 50.0),
                (56.0, 45.0, 53.8, 45.2),
                (52.4, 45.5, 52.4, 47.8),
                ferme=False,
            ),
            "#8E563E",
            0.9,
        )
        lanterne(52.4, 52.6)
        pecheur(27.4, 70.6, 0.98)
        galawa(32.0, 69.6, 0.96)
        salut(63.6, 55.6)
        assombrir_bords("#060E2E", 90)
        frise()
        drapeau()
    finally:
        painter.restore()
