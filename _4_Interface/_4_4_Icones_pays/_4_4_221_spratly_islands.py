################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.221 – Îles Spratleys                                                     #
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


def draw_spratly_islands_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    Un bernard-l'ermite rentre à l'aube d'un anniversaire sur l'îlot d'en face et trouve un autre
    locataire dans sa coquille. Clin d'œil à une histoire que l'on raconte vraiment : en 1975, la
    garnison d'un îlot des Spratleys partit fêter un anniversaire sur l'île voisine ; à son retour, la
    place était prise. Les bernard-l'ermite, eux, déménagent de coquille en coquille toute leur vie.
    Archipel disputé : ni drapeau ni pays, seulement des crustacés ; frise de coquillages.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (60.0, 36.0)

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

    def assombrir_bords(couleur, alpha, x=52, y=46):
        bords = QRadialGradient(QPointF(x, y), 78)
        bords.setColorAt(0.6, rgba(couleur, 0))
        bords.setColorAt(1.0, rgba(couleur, alpha))
        painter.fillRect(QRectF(0, 0, 100, 100), QBrush(bords))

    # 1.2 -- L'aube sur le lagon -----------------------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 48),
            degrade(0, 0, 0, 44, "#3E5EB6", "#9EA2E2", "#FFBEC6", "#FFE6B6"),
        )
        alea = random.Random(1975)
        etoiles(36, 16, alea)
        x, y = SOLEIL
        rayons(x, y, 26, 130, "#FFF6D2", 80)
        halo(x, y, 28, 24, "#FFE9A2", 245)
        ovale(x, y, 6.4, 6.4, "#FFFCE2")
        for cx, cy, l, h in (
            (49.0, 9.0, 10.0, 3.0),
            (86.0, 17.0, 9.0, 3.0),
            (6.0, 33.0, 6.0, 1.8),
        ):
            nuage(cx, cy, l, h, "#FFFFFF", "#FFDCD2", "#A28ED2", alea, 24)

    def mer():
        alea = random.Random(12)
        remplir(
            rect(-1, 42.0, 102, 40),
            degrade(0, 42, 0, 76, "#FFD6BE", "#8EDCD6", "#3EC2C6", "#1EA2B6"),
        )
        reflets(60, 42.6, 70, ("#FFFFFF", "#FFF2C2", "#FFD6AE"), alea, 120, 1.7)
        vagues(43, 74, ("#FFFFFF", "#C2F6EE", "#1E8EAE"), alea, 210)
        for x, y, rx, ry in (
            (30.0, 58.6, 12.0, 1.7),
            (88.0, 52.0, 13.0, 1.4),
        ):  # patates de corail sous l'eau
            halo(x, y, rx, ry, "#1E7E9E", 130)

    def oiseau(x, y, e, sens, chapeau):
        """Fou brun qui danse."""
        with repere(x, y, e, 0, sens):
            for px in (-0.7, 0.9):
                ligne(px, -1.4, px + 0.5, 0, "#FFC23E", 0.42)
            remplir(
                trace(
                    (-3.4, -2.2),
                    (-1.8, -5.0, 0.8, -5.4),
                    (2.0, -7.0, 2.2, -8.0),
                    (3.8, -7.6),
                    (3.4, -3.0, 0.8, -1.2),
                    (-1.6, -0.6, -3.4, -2.2),
                ),
                "#7E4A46",
            )
            remplir(
                trace((0.4, -1.3), (2.8, -2.0, 3.0, -4.6), (1.2, -4.0, -0.6, -1.6)),
                "#FFFFFF",
            )
            ovale(2.9, -8.2, 1.4, 1.35, "#7E4A46")
            remplir(trace((3.8, -8.8), (6.4, -7.6), (3.8, -7.4)), "#FFE27E")
            ovale(3.2, -8.5, 0.32, 0.34, "#FFFFFF")
            remplir(trace((1.8, -9.2), (3.0, -12.6), (4.0, -9.4)), chapeau)
            ovale(3.0, -12.6, 0.5, 0.5, "#FFFFFF")
            remplir(
                trace((-1.0, -4.8), (-5.0, -7.0, -6.2, -10.4), (-1.8, -8.6, 1.0, -4.6)),
                "#5E3236",
            )

    def ilot_de_la_fete():
        """L'îlot voisin, sa fête qui n'en finit pas."""
        halo(25, 38, 24, 15, "#FFE28E", 130)
        remplir(
            trace(
                (3, 46.4),
                (14, 42.4, 26, 42.8),
                (38, 42.4, 48, 46.4),
                (26, 48.4, 3, 46.4),
            ),
            degrade(0, 42, 0, 48, "#FFF2CE", "#F2C28E"),
        )
        trait(
            trace((3, 46.6), (26, 49.0, 48, 46.6), ferme=False),
            rgba("#FFFFFF", 190),
            0.6,
        )
        tons = ("#1E6E5E", "#2E8E5E", "#7EBE5E")
        palmier(9.6, 44.6, 6.8, 25.6, 0.86, 4, tons, ("#7E4E4E", "#C28E6E"))
        palmier(41.4, 44.8, 43.6, 24.4, 0.9, 9, tons, ("#7E4E4E", "#C28E6E"))
        for a, b, creux in (
            ((7.4, 28.4), (43.0, 27.6), 34.8),
            ((8.2, 32.6), (42.6, 32.0), 38.6),
        ):  # guirlandes
            fil = lisser([a, ((a[0] + b[0]) / 2, creux), b], 12)
            trait(trace(*fil, ferme=False), "#6E4A6E", 0.24)
            for k, (x, y) in enumerate(fil[1:-1:2]):
                c = ("#FFE27E", "#FF7E8E", "#7EE2D2", "#FFFFFF")[k % 4]
                halo(x, y + 0.7, 1.9, 1.9, c, 150)
                ovale(x, y + 0.7, 0.62, 0.72, c)
        # Le gâteau
        remplir(rect(20.4, 41.6, 10.0, 0.9), "#8E5A4A")
        for px in (21.4, 28.8):
            remplir(rect(px, 42.4, 0.7, 2.6), "#8E5A4A")
        for y, l, c in ((41.6, 7.6, "#FF9EB2"), (39.0, 5.2, "#FFFFFF")):
            remplir(
                rect(25.4 - l / 2, y - 2.6, l, 2.6),
                degrade(25.4 - l / 2, 0, 25.4 + l / 2, 0, c, mix(c, "#B26E9E", 0.3)),
            )
            for k in range(5):
                ovale(
                    25.4 - l / 2 + l * (k + 0.5) / 5,
                    y - 2.4,
                    0.13 * l,
                    0.62,
                    "#FFFFFF" if c != "#FFFFFF" else "#FF6E8E",
                )
        for k in range(3):
            remplir(rect(23.6 + 1.6 * k, 34.4, 0.5, 2.0), "#5EC2E2")
            halo(23.85 + 1.6 * k, 33.6, 1.5, 1.7, "#FFE27E", 200)
            ovale(23.85 + 1.6 * k, 33.7, 0.36, 0.66, "#FFA83E")
        oiseau(15.4, 45.6, 0.92, 1, "#E2465E")
        oiseau(35.6, 45.6, 0.92, -1, "#5E7EE2")

    # 1.3 -- La plage ----------------------------------------------------------

    def plage():
        alea = random.Random(5)
        remplir(
            trace(
                (-1, 71.0),
                (16, 66.6, 40, 68.4),
                (68, 65.0, 101, 62.6),
                (101, 95),
                (-1, 95),
            ),
            "#FFFFFF",
        )
        sable = trace(
            (-1, 72.4), (16, 68.0, 40, 69.8), (68, 66.4, 101, 64.0), (101, 95), (-1, 95)
        )
        remplir(sable, degrade(0, 65, 0, 93, "#FFF2D6", "#FBDCAE", "#E2AE82"))
        with decoupe(sable):
            for _ in range(nombre(170)):
                ovale(
                    alea.uniform(0, 100),
                    alea.uniform(66, 93),
                    0.28,
                    0.17,
                    rgba(alea.choice(("#C2865E", "#FFFFFF", "#FF9E8E")), 170),
                )
            for k in range(8):  # traces de pattes, de la barque jusqu'ici
                x, y = 50.0 - 1.3 * k, 72.4 + 1.3 * k
                for s in (-1, 1):
                    for j in range(3):
                        ligne(
                            x + 1.7 * s + 0.7 * j * s,
                            y + 0.5 * j,
                            x + 2.0 * s + 0.7 * j * s,
                            y + 0.5 * j + 0.5,
                            rgba("#B2764E", 170),
                            0.34,
                        )

    def barque():
        """Une demi-noix de coco et sa pagaie, au mouillage."""
        with repere(50.6, 57.0, 0.94, -5):
            ovale(0, 1.7, 7.4, 1.0, rgba("#0E6E86", 150))
            coque = trace(
                (-5.6, -3.4),
                (-5.4, 1.8, 0, 2.0),
                (5.4, 1.8, 5.6, -3.4),
                (0, -1.6, -5.6, -3.4),
            )
            remplir(coque, degrade(-5.6, 0, 5.6, 0, "#6E3E32", "#A8683E", "#7E4636"))
            with decoupe(coque):
                for k in range(8):
                    courbe(
                        -5 + 1.4 * k,
                        -3.0,
                        -4.2 + 1.2 * k,
                        0,
                        -2.0 + 0.6 * k,
                        2.2,
                        rgba("#4E2626", 110),
                        0.28,
                    )
            for a, b in ((-8.6, -3.4), (3.0, 8.8)):
                trait(
                    trace((a, 1.8), ((a + b) / 2, 2.8, b, 1.8), ferme=False),
                    rgba("#FFFFFF", 220),
                    0.5,
                )
            ovale(0, -3.4, 5.6, 1.3, "#FFFFFF")
            ovale(0, -3.2, 4.6, 0.9, "#E2D2BE")
            ligne(1.0, -2.6, -5.6, -8.4, "#C28E5E", 0.7)
            with repere(-6.0, -8.8, 1, 222):
                ovale(1.2, 0, 2.4, 1.1, "#C28E5E")

    def etoile_de_mer(x, y, r, angle, c):
        pts = []
        for k in range(10):
            a = math.radians(angle + 36 * k)
            d = r if k % 2 == 0 else 0.46 * r
            pts.append((x + d * math.cos(a), y + 0.8 * d * math.sin(a)))
        p = trace(*pts)
        trait(p, c, 0.9)
        remplir(p, c)
        for k in range(5):
            a = math.radians(angle + 72 * k)
            for d in (0.3, 0.62):
                ovale(
                    x + d * r * math.cos(a),
                    y + 0.8 * d * r * math.sin(a),
                    0.26,
                    0.24,
                    mix(c, "#FFFFFF", 0.6),
                )

    # 1.4 -- La coquille -------------------------------------------------------

    def coquille():
        """Turbo géant, façon maison : lucarne et paillasson ; origine au sol."""
        ovale(2, 0.4, 22, 2.6, rgba("#8E563E", 120))
        clair, ton, ombre = "#FFFFFF", "#F6D2BE", "#B2727E"
        raies = ("#E2826E", "#C25E6E")
        spires = (
            (21.6, -38.6, 3.6),
            (17.4, -33.4, 6.4),
            (10.8, -26.0, 10.4),
            (0.0, -16.6, 17.0),
        )
        remplir(trace((19.6, -40.4), (25.6, -44.4), (24.6, -37.0)), ton)
        for i, (x, y, r) in enumerate(spires):
            tour = QPainterPath()
            tour.addEllipse(QPointF(x, y), r, 0.985 * r)
            halo(x - 0.1 * r, y + 0.08 * r, 1.12 * r, 1.12 * r, ombre, 120 if i else 0)
            remplir(
                tour,
                radial(
                    x - 0.35 * r, y - 0.5 * r, 1.75 * r, clair, ton, "#E2A29A", ombre
                ),
            )
            with decoupe(tour):
                for k in range(5):  # flammes brunes de la coquille
                    a = math.radians(-196 + 44 * k)
                    xa, ya = x + r * math.cos(a), y + r * math.sin(a)
                    courbe(
                        xa,
                        ya,
                        x + 0.72 * r * math.cos(a + 0.34),
                        y + 0.72 * r * math.sin(a + 0.34),
                        x + 0.5 * r * math.cos(a + 0.1),
                        y + 0.5 * r * math.sin(a + 0.1),
                        rgba(raies[k % 2], 190),
                        0.13 * r,
                    )
                for d in (0.62, 0.8):
                    p = QPainterPath()
                    p.addEllipse(
                        QPointF(x + 0.05 * r, y + 0.06 * r), d * r * 1.06, d * r * 1.04
                    )
                    trait(p, rgba("#A85E6E", 80), 0.3)
            courbe(
                x - 0.62 * r,
                y - 0.46 * r,
                x - 0.3 * r,
                y - 0.88 * r,
                x + 0.16 * r,
                y - 0.84 * r,
                rgba("#FFFFFF", 220),
                0.07 * r,
            )
        # Lucarne allumée
        p = QPainterPath()
        p.addEllipse(QPointF(10.6, -20.0), 3.3, 3.3)
        trait(p, "#FFF6E2", 1.4)
        remplir(p, radial(10.6, -20, 3.6, "#FFF6B2", "#FFC24E"))
        ligne(10.6, -23.3, 10.6, -16.7, "#FFF6E2", 0.6)
        ligne(7.3, -20.0, 13.9, -20.0, "#FFF6E2", 0.6)

    def entree():
        """L'ouverture nacrée."""
        levre = trace(
            (-6.0, -28.4),
            (-19.6, -28.0, -20.4, -13.0),
            (-20.6, -1.0, -10.0, 0.4),
            (0.4, 0.0, 1.4, -11.0),
            (1.8, -23.0, -6.0, -28.4),
        )
        remplir(
            levre, degrade(-20, 0, 2, 0, "#FFFFFF", "#FFE2E6", "#E2B6D2", "#C2D6F2")
        )
        trait(levre, "#C27E86", 0.5)
        creux = trace(
            (-7.0, -24.6),
            (-16.4, -24.4, -17.0, -13.0),
            (-17.2, -3.0, -9.6, -1.8),
            (-2.4, -2.0, -1.8, -11.4),
            (-1.6, -20.0, -7.0, -24.6),
        )
        remplir(creux, radial(-8, -12, 15, "#FFDE9E", "#E29A6E", "#7E3E5E"))

    def paillasson():
        p = trace((-22.6, -0.6), (-6.6, -0.6), (-4.8, 3.2), (-25.2, 3.2))
        remplir(p, "#A8623E")
        trait(p, "#6E3A32", 0.4)
        for k in range(11):
            ligne(-24.6 + 1.9 * k, 3.2, -24.9 + 1.9 * k, 4.0, "#6E3A32", 0.4)
        with repere(-14.8, 1.3, 1):  # un cœur en guise de bienvenue
            remplir(
                trace(
                    (0, 1.2),
                    (-2.6, -0.2, -1.6, -1.1),
                    (-0.6, -1.7, 0, -0.6),
                    (0.6, -1.7, 1.6, -1.1),
                    (2.6, -0.2, 0, 1.2),
                ),
                "#FFE2C2",
            )

    # 1.5 -- Les bernard-l'ermite ----------------------------------------------

    def membre(points, largeurs, couleur):
        """Bras ou jambe, articulation arrondie."""
        p = ruban(lisser(points, 8), largeurs)
        p.addEllipse(QPointF(*points[0]), largeurs[0], largeurs[0])
        p.setFillRule(Qt.FillRule.WindingFill)
        remplir(p, couleur)

    def pince(x, y, e, angle, tons):
        """Pince entrouverte, tournée dans la direction de l'angle."""
        clair, ton, ombre = tons
        with repere(x, y, e, angle):
            remplir(
                trace(
                    (2.6, 1.2),
                    (6.0, 3.6, 9.4, 0.8),
                    (9.6, 3.6, 7.4, 5.0),
                    (3.4, 6.0, 0.2, 3.2),
                ),
                ombre,
            )
            remplir(
                trace(
                    (-1.4, 0),
                    (-1.6, -4.4, 3.4, -4.8),
                    (8.4, -4.8, 10.2, -0.4),
                    (6.4, -1.6, 4.4, 0.8),
                    (3.6, 3.6, 0.6, 3.4),
                    (-1.4, 2.8, -1.4, 0),
                ),
                degrade(0, -5, 0, 4, clair, ton, ombre),
            )
            for a, b in ((1.4, -2.8), (3.4, -3.2), (2.2, -0.8)):
                ovale(a, b, 0.42, 0.36, rgba("#FFFFFF", 200))

    def oeil_pedoncule(x, y, xh, yh, r, tons, regard, paupiere=0.0):
        clair, ton, ombre = tons
        ligne(x, y, xh, yh, ton, 1.7)
        ovale(xh, yh, r + 0.4, r + 0.5, ombre)
        ovale(xh, yh, r, 1.06 * r, "#FFFFFF")
        ovale(xh + regard[0] * r, yh + regard[1] * r, 0.52 * r, 0.6 * r, "#1E1426")
        ovale(
            xh + regard[0] * r - 0.2 * r,
            yh + regard[1] * r - 0.24 * r,
            0.18 * r,
            0.2 * r,
            "#FFFFFF",
        )
        if paupiere:
            with decoupe(rect(xh - r - 1, yh - r - 1, 2 * r + 2, 1 + 2 * r * paupiere)):
                ovale(xh, yh, r + 0.4, r + 0.5, ton)

    def fetard():
        """Tout nu sans sa coquille, ou presque ; origine au sol."""
        tons = clair, ton, ombre = ("#FFB28E", "#F2623E", "#B2323E")
        ovale(-3, 0.6, 18, 1.8, rgba("#8E563E", 120))
        # Abdomen mou, dans un caleçon à pois
        queue = ruban(
            lisser(
                [
                    (-3.0, -10.0),
                    (-10.0, -11.0),
                    (-17.0, -8.6),
                    (-19.4, -3.6),
                    (-15.6, -1.4),
                    (-12.4, -3.4),
                ],
                8,
            ),
            (6.6, 6.6, 5.4, 3.4, 2.2, 0.9),
        )
        remplir(queue, degrade(0, -16, 0, 0, "#FFC2C6", "#E8829A"))
        for x, l in ((-17.4, 4.6), (-19.6, 3.0)):
            courbe(
                x,
                -8.6,
                x - 1.2,
                -5.0,
                x + 0.4,
                -5.0 + 0.7 * l,
                rgba("#B24E72", 130),
                0.45,
            )
        calecon = ruban(
            lisser([(-3.4, -10.2), (-9.0, -11.2), (-14.6, -10.0)], 8), (7.4, 7.6, 6.9)
        )
        remplir(calecon, "#FFFFFF")
        with decoupe(calecon):
            for x, y in (
                (-6.0, -15.4),
                (-9.6, -17.2),
                (-9.0, -12.8),
                (-12.6, -14.4),
                (-15.6, -15.8),
                (-6.6, -9.6),
                (-11.0, -9.6),
                (-14.6, -10.6),
                (-8.4, -6.0),
                (-12.4, -5.6),
                (-15.6, -6.6),
            ):
                ovale(x, y, 1.0, 1.0, "#E2365E")
            trait(
                trace((-14.2, -18.6), (-12.8, -10.0, -15.0, -1.0), ferme=False),
                "#E2365E",
                1.5,
            )
        # Pattes
        for s, c in ((-1, ombre), (1, ton)):
            for k, (dx, h) in enumerate(((6.0, -8.4), (8.8, -9.2), (11.4, -8.0))):
                if s < 0 and k == 2:
                    continue
                membre(
                    [(3.6 * s + 0.4, -6.6), (dx * s, h), ((dx + 1.0) * s, 0.2)],
                    (1.6, 1.25, 0.4),
                    c,
                )
                ovale(dx * s, h + 0.2, 1.3, 1.3, clair if s > 0 else ton)
        carapace = trace(
            (0, -18.6),
            (6.0, -18.6, 7.2, -12.6),
            (7.6, -5.6, 3.0, -3.8),
            (0, -3.0, -3.0, -3.8),
            (-7.6, -5.6, -7.2, -12.6),
            (-6.0, -18.6, 0, -18.6),
        )
        remplir(carapace, degrade(-7, 0, 7, 0, ombre, ton, clair, ton))
        for x, y in (
            (-4.4, -14.4),
            (4.6, -14.6),
            (-3.4, -16.2),
            (3.2, -16.4),
            (5.6, -9.4),
            (-5.2, -9.6),
        ):
            ovale(x, y, 0.4, 0.36, rgba("#FFFFFF", 200))
        for s in (-1, 1):
            courbe(
                1.6 * s, -17.6, 6.0 * s, -24.0, 12.6 * s, -23.0 - 2.4 * s, ombre, 0.45
            )
        # Stupeur
        bouche = QPainterPath()
        bouche.addEllipse(QPointF(0.6, -9.4), 2.4, 3.2)
        remplir(bouche, "#6E1230")
        with decoupe(bouche):
            ovale(0.6, -6.6, 1.9, 1.4, "#FF8E9E")
        oeil_pedoncule(-2.6, -17.0, -3.6, -23.4, 3.1, tons, (0.34, 0.06))
        oeil_pedoncule(2.8, -17.0, 4.0, -23.6, 3.1, tons, (0.34, 0.06))
        for s in (-1, 1):
            trait(
                trace(
                    (2.0 * s - 0.2 + 0.4, -28.2),
                    (4.0 * s + 0.4, -29.8, 6.2 * s + 0.4, -28.0),
                    ferme=False,
                ),
                ombre,
                0.8,
            )

    def chapeau_de_fete():
        with repere(-4.6, -26.6, 1, -20):
            cone = trace((-3.0, 0), (0, -9.6), (3.0, 0), (0, 1.1, -3.0, 0))
            remplir(cone, "#3EB2C2")
            with decoupe(cone):
                for k in range(4):
                    ligne(-4, -0.6 - 2.8 * k, 4, -2.6 - 2.8 * k, "#FFE27E", 0.9)
            for k in range(6):
                a = math.radians(200 + 28 * k)
                ligne(
                    0,
                    -9.6,
                    1.9 * math.cos(a),
                    -9.6 + 1.9 * math.sin(a),
                    "#FF6E8E",
                    0.55,
                )

    def bras_du_fetard():
        """Un ballon dans une pince ; l'autre laisse échapper la part de gâteau."""
        tons = clair, ton, ombre = ("#FFB28E", "#F2623E", "#B2323E")
        courbe(-14.8, -23.0, -12.4, -31.0, -16.0, -38.0, "#FFFFFF", 0.4)
        with repere(-16.4, -44.2, 1, -8):
            ovale(
                0, 0, 5.4, 6.4, radial(-1.8, -2.4, 9, "#FFD6E2", "#FF6E9E", "#C22E72")
            )
            remplir(trace((-0.9, 7.2), (0, 6.0), (0.9, 7.2)), "#C22E72")
            courbe(-3.2, -1.4, -3.0, -4.0, -1.0, -4.8, rgba("#FFFFFF", 220), 0.8)
        membre([(-5.6, -13.0), (-11.0, -14.6), (-13.6, -20.0)], (2.1, 1.8, 1.4), ombre)
        pince(-13.2, -20.4, 0.86, -112, (ton, ton, ombre))
        membre(
            [(5.8, -13.0), (11.2, -13.0), (14.0, -17.4)],
            (2.3, 2.0, 1.6),
            degrade(5, 0, 15, 0, ton, clair),
        )
        pince(13.8, -18.0, 1.12, -52, tons)
        # La part de gâteau tombe
        with repere(17.6, -5.6, 0.92, 24):
            remplir(
                trace((-3.4, -1.0), (3.6, -2.4), (3.6, 1.8), (-3.4, 3.2)), "#FFD6A2"
            )
            remplir(trace((-3.4, 0.6), (3.6, -0.8), (3.6, 0.2), (-3.4, 1.6)), "#FF6E8E")
            remplir(
                trace((-3.4, -1.0), (3.6, -2.4), (2.4, -3.8), (-3.4, -2.6)), "#FFFFFF"
            )
            ovale(1.2, -3.9, 0.95, 0.9, "#E2283E")
        for x, y in ((14.8, -10.6), (17.8, -11.4), (20.8, -9.8)):
            ligne(x, y, x - 0.2, y - 2.2, rgba("#8E563E", 170), 0.4)

    def squatteur():
        """Bien au chaud, bonnet de nuit et tisane ; même repère que la coquille."""
        tons = clair, ton, ombre = ("#A2C6FF", "#4E7EDE", "#2E4296")
        for x, y in ((-15.6, -2.4), (-12.6, -1.6)):
            membre(
                [(-10.0, -7.0), (x - 1.0, y - 4.6), (x - 2.6, y + 1.6)],
                (1.7, 1.3, 0.4),
                ombre,
            )
        tete = trace(
            (-9.6, -17.4),
            (-4.0, -17.0, -3.4, -11.4),
            (-3.4, -4.6, -9.6, -3.8),
            (-16.0, -4.6, -15.8, -11.4),
            (-15.2, -17.0, -9.6, -17.4),
        )
        remplir(tete, degrade(-16, 0, -3, 0, clair, ton, ombre))
        for x, y in ((-13.6, -13.6), (-6.4, -13.6), (-13.0, -8.4), (-6.0, -8.6)):
            ovale(x, y, 0.4, 0.36, rgba("#FFFFFF", 200))
        oeil_pedoncule(-12.0, -15.6, -13.0, -20.6, 2.7, tons, (-0.38, 0.12), 0.42)
        oeil_pedoncule(-7.4, -15.6, -6.8, -20.8, 2.7, tons, (-0.38, 0.12), 0.42)
        courbe(-13.0, -8.8, -9.8, -5.4, -6.4, -9.2, "#1E1E56", 0.8)
        courbe(-7.0, -9.8, -6.0, -9.6, -5.8, -8.4, "#1E1E56", 0.6)
        # Bonnet de nuit
        bonnet = trace(
            (-15.4, -22.0),
            (-13.6, -29.4, -7.4, -28.4),
            (-0.6, -27.4, 1.6, -20.0),
            (-1.4, -23.0, -4.4, -22.4),
            (-9.8, -24.6, -15.4, -22.0),
        )
        remplir(bonnet, "#FFFFFF")
        with decoupe(bonnet):
            for k in range(6):
                ligne(-15.4 + 3.4 * k, -20, -11.8 + 3.0 * k, -31, "#E2465E", 1.1)
        trait(
            trace((-15.6, -22.4), (-9.8, -25.0, -4.2, -22.6), ferme=False),
            "#FFFFFF",
            1.7,
        )
        ovale(1.8, -19.4, 1.6, 1.6, "#FFFFFF")

    def pinces_du_squatteur():
        tons = clair, ton, ombre = ("#A2C6FF", "#4E7EDE", "#2E4296")
        membre([(-5.0, -8.4), (-1.4, -5.6), (-3.4, -3.4)], (1.9, 1.6, 1.3), ombre)
        pince(-3.6, -3.6, 0.72, 168, (ton, ton, ombre))
        membre(
            [(-14.4, -9.4), (-19.4, -7.4), (-21.6, -11.0)],
            (2.1, 1.8, 1.4),
            degrade(-23, 0, -13, 0, clair, ton),
        )
        pince(-21.4, -10.6, 0.86, -104, tons)
        # Tasse fumante
        with repere(-26.6, -16.4, 1.06, -6):
            remplir(
                trace(
                    (-2.6, -2.8),
                    (2.6, -2.8),
                    (2.2, 2.4, 0, 2.6),
                    (-2.2, 2.4, -2.6, -2.8),
                ),
                degrade(-2.6, 0, 2.6, 0, "#FFFFFF", "#E2D6EA"),
            )
            ovale(0, -2.8, 2.6, 0.7, "#C27E3E")
            trait(
                trace((2.4, -1.8), (4.8, -1.6, 2.2, 1.2), ferme=False), "#FFFFFF", 0.7
            )
            for x in (-0.9, 0.9):
                trait(
                    trace(
                        (x, -4.4),
                        (x + 1.4, -6.0, x, -7.4),
                        (x - 1.2, -8.8, x + 0.4, -10.2),
                        ferme=False,
                    ),
                    rgba("#FFFFFF", 220),
                    0.5,
                )

    # 1.6 -- Frise -------------------------------------------------------------

    def frise():
        """Coquilles Saint-Jacques et étoiles de mer."""
        remplir(rect(-1, 92.9, 102, 8), degrade(0, 93, 0, 100, "#1E6E8E", "#124E72"))
        c = 100 / 8
        for k in range(9):
            x = c * k
            coul = ("#FFB2A2", "#FFE2B2")[k % 2]
            eventail = trace(
                (x - 0.8, 98.9),
                (x - 4.2, 96.8, x - 3.2, 95.2),
                (x - 1.8, 93.6, x, 93.7),
                (x + 1.8, 93.6, x + 3.2, 95.2),
                (x + 4.2, 96.8, x + 0.8, 98.9),
            )
            remplir(eventail, coul)
            for a in (-2.6, -1.3, 0, 1.3, 2.6):
                ligne(
                    x + 0.14 * a,
                    98.6,
                    x + a,
                    94.4 + 0.12 * a * a,
                    mix(coul, "#A83E5E", 0.5),
                    0.34,
                )
            remplir(rect(x - 1.4, 98.5, 2.8, 0.9), coul)
            etoile_de_mer(x + c / 2, 96.5, 2.3, -90, "#FF8E5E")
        ligne(-1, 92.9, 101, 92.9, "#FFE27E", 0.6)

    # 1.7 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        mer()
        ilot_de_la_fete()
        plage()
        barque()
        etoile_de_mer(95.0, 90.4, 2.2, -100, "#B26EDE")
        with repere(75.0, 88.6, 0.96):
            coquille()
            entree()
            paillasson()
            squatteur()
            pinces_du_squatteur()
        with repere(26.0, 89.6, 1.0):
            fetard()
            chapeau_de_fete()
            bras_du_fetard()
        assombrir_bords("#3E2E6E", 50)
        frise()
    finally:
        painter.restore()
