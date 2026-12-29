################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.053 – Île Clipperton                                                     #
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


def draw_clipperton_island_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    Clipperton, atoll français perdu dans le Pacifique Nord, n'a aucun habitant, mais des dizaines
    de milliers de fous masqués, l'une des plus grandes colonies du monde, et des millions de
    crabes terrestres orange. Le fou masqué prend ici son nom au sérieux : cape, chapeau et
    rapière, il croise le fer avec le champion des crabes. Son poussin l'encourage, la foule des
    crabes aussi. Au couchant, le lagon et le rocher de Clipperton, seul relief de l'île. Frise de
    rapières croisées et de coquillages ; drapeau français, seul en usage.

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

    def pelage(points, ecart, l, dx, dy, couleurs, epaisseur, graine, n):
        """Poils courts plantés autour d'une ligne, couchés dans une direction."""
        if not detail:
            return
        alea = random.Random(graine)
        axe = lisser(points, 10)
        lots = [QPainterPath() for _ in couleurs]
        for _ in range(nombre(n)):
            x, y = alea.choice(axe)
            x += alea.uniform(-ecart, ecart)
            y += alea.uniform(-ecart, ecart) * 0.7
            k = alea.uniform(0.6, 1.2) * l
            lot = alea.choice(lots)
            lot.moveTo(x, y)
            lot.quadTo(x + dx * k * 0.6 + 0.1, y + dy * k * 0.4, x + dx * k, y + dy * k)
        for lot, c in zip(lots, couleurs):
            trait(lot, c, epaisseur)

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

    # 1.2 -- Le couchant -------------------------------------------------------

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
            QRectF(0, 0, 100, 54),
            degrade(0, 0, 0, 52, "#2A1E5E", "#7E2E8E", "#E24E7E", "#FF8E4E", "#FFD25E"),
        )
        x, y = SOLEIL
        rayons(x, y, 22, 100, "#FFE28E", 44)
        halo(x, y, 34, 28, "#FFE27E", 230)
        ovale(x, y, 12.4, 12.4, degrade(0, 33, 0, 56, "#FFF6C2", "#FFD24E"))
        for x, y, l, h in (
            (78.0, 17.0, 15.0, 0.9),
            (62.0, 21.6, 10.0, 0.7),
            (92.0, 25.0, 10.0, 0.8),
            (30.0, 25.6, 13.0, 0.8),
            (8.0, 31.0, 12.0, 0.8),
            (66.0, 9.0, 9.0, 0.6),
        ):
            ovale(x, y, l, h, rgba("#FFB28E", 150))
            ovale(x + 0.2 * l, y - 0.7 * h, 0.6 * l, 0.6 * h, rgba("#FFE2B2", 170))
        volee(
            [
                (24, 34, 1.1),
                (30, 31.4, 0.8),
                (69, 28, 0.9),
                (18, 38.6, 0.7),
                (44, 26, 0.7),
                (76, 33, 0.7),
            ],
            "#4E1E5E",
        )

    def lagon():
        painter.fillRect(
            QRectF(0, 50, 100, 14),
            degrade(0, 50, 0, 62, "#FFB24E", "#E25E7E", "#7E3E9E"),
        )
        reflets(52, 50.4, 62, ("#FFF6C2", "#FFD25E"), random.Random(4), 260, 1.3)
        vagues(51, 62, ("#FFE2A2", "#A23E8E", "#FF9E7E"), random.Random(6), 220)
        # Rocher volcanique et son phare
        remplir(
            trace((80.2, 38.0), (81.0, 29.0), (83.0, 29.0), (83.8, 38.0)),
            degrade(80, 0, 84, 0, "#FFD2B2", "#B26E8E"),
        )
        remplir(rect(80.4, 28.2, 3.2, 1.0), "#FFE2C2")
        remplir(rect(81.2, 26.2, 1.6, 2.0), "#FFF6C2")
        remplir(trace((80.7, 26.3), (82.0, 24.0), (83.3, 26.3)), "#E2345E")
        roc = trace(
            (66.0, 53.6),
            (68.0, 48.0),
            (69.6, 49.0),
            (71.4, 41.4),
            (73.2, 43.0),
            (75.4, 35.6),
            (77.4, 37.6),
            (79.4, 32.6),
            (82.0, 35.6),
            (84.4, 33.8),
            (86.6, 39.0),
            (88.8, 37.6),
            (91.0, 44.0),
            (93.4, 43.0),
            (96.0, 49.0),
            (98.4, 53.6),
        )
        remplir(roc, degrade(66, 0, 98, 0, "#B24E7E", "#6E2E72", "#3E1E56"))
        with decoupe(roc):
            for a, b, c, d in (
                (71.4, 41.4, 70.6, 54),
                (75.4, 35.6, 76.4, 54),
                (79.4, 32.6, 80.6, 54),
                (84.4, 33.8, 85.6, 54),
                (88.8, 37.6, 90.0, 54),
                (93.4, 43, 93.6, 54),
            ):
                remplir(
                    trace((a, b), (a + 1.9, b + 5), (c + 2.8, d), (c, d)),
                    rgba("#1E0E3E", 90),
                )
                ligne(a, b, c - 0.4, d, rgba("#FFB28E", 150), 0.36)
        # Cocotiers lointains
        for x, hx, hy, e in (
            (7.0, 9.6, 40.0, 0.8),
            (13.0, 12.0, 42.6, 0.66),
            (19.0, 21.0, 44.0, 0.6),
        ):
            palmier(
                x,
                54.6,
                hx,
                hy,
                e,
                3,
                ("#3E1E56", "#5E2E6E", "#8E3E7E"),
                ("#3E1E56", "#7E3E6E"),
                "#E27E7E",
                "#3E1E56",
            )
        remplir(
            trace((-2, 53.4), (12, 52.2, 27, 53.8), (30, 54.6), (-2, 55.4)), "#7E3E72"
        )

    def plage():
        remplir(
            trace(
                (-2, 59.4),
                (26, 56.6, 52, 58.4),
                (78, 60.0, 102, 56.6),
                (102, 95),
                (-2, 95),
            ),
            degrade(0, 57, 0, 93, "#FFC28E", "#F29E8E", "#D27E92", "#9E5686"),
        )
        ovale(52, 84.6, 44, 9.0, rgba("#FFE2B2", 120))
        alea = random.Random(3)
        for _ in range(nombre(120)):
            x, y = alea.uniform(0, 100), alea.uniform(74, 92)
            ovale(
                x,
                y,
                alea.uniform(0.3, 1.1),
                0.24,
                rgba(alea.choice(("#FFFFFF", "#8E4672", "#FFE2B2")), 150),
            )

    # 1.3 -- Les crabes --------------------------------------------------------

    ORANGE = ("#FFC24E", "#FF8A2E", "#E2521E", "#A22E2E")

    def supporter(x, y, e, k):
        """Crabe de la foule, pinces en l'air."""
        clair, vif, rouge, fonce = ORANGE
        c = (vif, "#FF9E3E", "#F2702E")[k % 3]
        d = 0.7 * math.sin(2.1 * k)
        with repere(x, y, e):
            ovale(0, 1.8, 3.6, 0.6, rgba("#5E1E4E", 90))
            for s in (-1, 1):
                for j in range(3):
                    ligne(2.0 * s, 0.4, (3.4 + 0.5 * j) * s, 1.8 - 0.5 * j, rouge, 0.5)
                ligne(2.2 * s, -0.4, 3.4 * s, -2.8 + d * s, rouge, 0.7)
                for a in (-0.5, 0.5):
                    plume(3.4 * s, -2.8 + d * s, -90 + 40 * a, 2.4, 0.62, c)
                ligne(0.8 * s, -1.4, 1.0 * s, -3.0, fonce, 0.36)
                ovale(1.0 * s, -3.2, 0.62, 0.66, "#FFFFFF")
                ovale(1.0 * s, -3.1, 0.32, 0.36, "#2A0E2E")
            ovale(0, 0, 2.9, 1.9, c)
            ovale(-0.3, -0.7, 2.0, 0.8, clair)
            if k % 2:
                ovale(0, 0.7, 0.7, 0.5, "#6E1626")
            else:
                courbe(-0.8, 0.5, 0, 1.3, 0.8, 0.5, "#6E1626", 0.34)

    def foule():
        k = 0
        for rang, (y, e, pas) in enumerate(
            ((60.4, 0.62, 5.2), (64.0, 0.82, 6.7), (68.6, 1.04, 8.6))
        ):
            x = -1.0 + 2.4 * rang
            while x < 102:
                supporter(x, y + 0.7 * math.sin(1.7 * k), e, k)
                x += pas
                k += 1

    def rapiere(x1, y1, x2, y2, garde, m=0.17):
        """Lame de (x1, y1) à la pointe (x2, y2)."""
        xg, yg = x1 + m * (x2 - x1), y1 + m * (y2 - y1)
        ligne(x1, y1, xg, yg, "#5E2E3E", 1.5)
        ligne(xg, yg, x2, y2, "#5E5A7E", 1.1)
        ligne(xg, yg, x2, y2, "#FFFFFF", 0.6)
        a = math.degrees(math.atan2(y2 - y1, x2 - x1))
        with repere(xg, yg, 1, a):
            ovale(0, 0, 1.3, 3.0, garde)
            ovale(0.4, 0, 0.7, 2.2, mix(garde, "#FFFFFF", 0.5))

    def champion():
        """Grand crabe orange dressé sur ses pattes."""
        clair, vif, rouge, fonce = ORANGE
        ovale(77.0, 91.0, 21, 1.8, rgba("#5E1E4E", 150))
        # Pattes
        for s in (-1, 1):
            for kx, ky, px in (
                (13.0, 69.0, 21.4),
                (14.6, 74.0, 17.4),
                (12.6, 79.0, 11.6),
            ):
                membre(
                    [
                        (77 + 8.0 * s, 77.0),
                        (77 + kx * s, ky),
                        (77 + (px + 0.4) * s, 84.0),
                        (77 + (px - 0.6) * s, 90.4),
                    ],
                    (1.9, 1.7, 1.2, 0.4),
                    degrade(0, 68, 0, 90, vif, rouge, fonce),
                )
        # Grande pince levée, à droite
        membre(
            [(88.0, 71.0), (94.0, 66.0), (92.6, 58.0)],
            (2.4, 2.2, 2.0),
            degrade(0, 56, 0, 72, vif, rouge),
        )
        with repere(92.0, 56.6, 1.0, 10):
            remplir(
                trace(
                    (-4.4, 0.6),
                    (-7.0, -7.0, -2.0, -14.0),
                    (-1.4, -9.0, 0.4, -6.0),
                    (2.4, -9.4, 5.0, -11.4),
                    (7.4, -4.0, 3.6, 1.0),
                    (0, 3.4, -4.4, 0.6),
                ),
                degrade(-5, 0, 6, 0, clair, vif, rouge),
            )
        # Carapace
        corps = trace(
            (61.6, 73.0),
            (62.0, 63.0, 77.0, 62.6),
            (92.0, 63.0, 92.4, 73.0),
            (92.0, 83.6, 77.0, 84.0),
            (62.0, 83.6, 61.6, 73.0),
        )
        remplir(corps, radial(72, 66, 22, clair, vif, rouge))
        halo(72, 66, 9, 3, "#FFF2B2", 170)
        for x, y in (
            (67, 80),
            (71, 81.4),
            (83, 81.4),
            (87, 80),
            (88.4, 70),
            (65.4, 70),
        ):
            ovale(x, y, 0.8, 0.6, rgba(fonce, 110))
        # Yeux au bout des tiges, sourcils décidés
        for s in (-1, 1):
            ligne(77 + 3.6 * s, 65.0, 77 + 4.2 * s, 59.4, rouge, 1.7)
            ovale(77 + 4.2 * s, 58.4, 3.5, 3.6, "#FFFFFF")
            ovale(77 + 4.2 * s - 1.0, 58.6, 1.7, 1.9, "#2A0E2E")
            ovale(77 + 4.2 * s - 1.5, 57.8, 0.6, 0.6, "#FFFFFF")
            remplir(
                trace(
                    (77 + 0.8 * s, 57.0),
                    (77 + 3.0 * s, 54.0, 77 + 8.0 * s, 54.2),
                    (77 + 8.0 * s, 56.0),
                    (77 + 3.4 * s, 55.8, 77 + 0.8 * s, 57.0),
                ),
                fonce,
            )
        # Bouche
        remplir(
            trace(
                (72.4, 73.4),
                (77.0, 75.6, 81.6, 73.4),
                (80.8, 78.8, 77.0, 78.8),
                (73.2, 78.8, 72.4, 73.4),
            ),
            "#6E1626",
        )
        remplir(
            trace(
                (73.4, 74.0),
                (77.0, 75.6, 80.6, 74.0),
                (80.2, 75.8, 77.0, 76.6),
                (73.8, 75.8, 73.4, 74.0),
            ),
            "#FFFFFF",
        )
        # Bras armé
        membre(
            [(65.6, 72.0), (59.4, 71.0), (60.4, 62.8)],
            (2.3, 2.1, 1.8),
            degrade(58, 0, 66, 0, clair, vif),
        )
        rapiere(61.6, 63.0, 49.8, 46.8, "#2E9EC2", 0.24)
        with repere(60.8, 60.8, 1.0, -22):
            remplir(
                trace(
                    (-3.0, 1.6),
                    (-4.6, -2.0, -2.0, -4.4),
                    (-1.0, -2.0, 0.4, -1.4),
                    (1.6, -3.0, 3.4, -3.8),
                    (4.8, 0.6, 2.4, 2.8),
                    (0, 3.6, -3.0, 1.6),
                ),
                degrade(-4, 0, 4, 0, clair, vif, rouge),
            )

    # 1.4 -- Le fou masqué -----------------------------------------------------

    def cape():
        """Noire dehors, rouge dedans, soulevée par le vent."""
        remplir(
            trace(
                (37.0, 53.0),
                (26.0, 50.0, 17.0, 54.0),
                (8.0, 58.0, 1.0, 54.0),
                (4.0, 64.0, 1.6, 72.0),
                (8.0, 72.0, 10.4, 80.0),
                (16.0, 77.0, 21.0, 83.0),
                (30.0, 78.0, 38.0, 60.0),
            ),
            degrade(2, 0, 38, 0, "#D21E3E", "#A2163A", "#6E0E2E"),
        )
        remplir(
            trace(
                (38.0, 52.0),
                (27.0, 47.6, 17.0, 52.0),
                (8.0, 56.0, 1.0, 54.0),
                (7.0, 60.0, 17.0, 57.6),
                (28.0, 55.0, 38.0, 60.0),
            ),
            degrade(0, 48, 0, 60, "#4E4672", "#2A2246", "#1A1430"),
        )
        for a, b, c in ((14.0, 58.6, 74.0), (22.0, 57.6, 78.0), (30.0, 57.4, 72.0)):
            courbe(a, b, a - 5.0, 0.5 * (b + c), a - 1.0, c, rgba("#4E0626", 130), 0.8)

    def fou():
        """Fou masqué en garde, son masque est naturel."""
        blanc, ombre, noir = "#FFFFFF", "#D2C6E2", "#2A2246"
        ovale(32.0, 91.0, 17, 1.6, rgba("#5E1E4E", 150))
        # Pattes palmées, en fente
        for pts, px in (
            ([(29.0, 76.0), (22.6, 82.0), (20.0, 89.0)], 20.0),
            ([(36.0, 76.0), (42.6, 81.0), (43.0, 89.0)], 43.0),
        ):
            membre(pts, (1.7, 1.4, 1.2), "#7E8EA6")
            remplir(
                trace(
                    (px - 1.6, 88.4),
                    (px + 4.6, 89.0),
                    (px + 7.4, 91.4),
                    (px + 4.0, 90.8),
                    (px + 1.6, 91.8),
                    (px - 1.0, 90.8),
                    (px - 3.0, 91.4),
                ),
                degrade(0, 88, 0, 92, "#8E9EB6", "#5E6E8E"),
            )
        # Queue
        for a in (146, 156, 166):
            plume(26.0, 74.0, a, 13.0, 1.5, noir, "#5E5682")
        # Corps
        corps = trace(
            (41.6, 50.0),
            (46.4, 58.0, 44.0, 68.0),
            (41.0, 79.0, 31.0, 79.4),
            (22.0, 79.0, 22.6, 70.0),
            (24.0, 58.0, 31.6, 49.0),
        )
        remplir(corps, degrade(22, 0, 46, 0, ombre, blanc, blanc, "#FFE6D2"))
        # Aile arrière repliée sur la hanche
        remplir(
            trace(
                (30.0, 57.0),
                (21.0, 62.0, 19.0, 71.0),
                (17.6, 77.0, 14.6, 80.6),
                (23.0, 79.0, 28.0, 73.0),
                (33.0, 66.0, 30.0, 57.0),
            ),
            degrade(15, 0, 32, 0, noir, noir, "#4E4672"),
        )
        remplir(
            trace((31.4, 56.0), (24.0, 60.0, 22.6, 67.0), (28.0, 70.0, 31.6, 64.0)),
            blanc,
        )
        # Cou et tête
        cou = trace(
            (31.0, 53.0),
            (31.6, 47.0, 31.0, 42.0),
            (30.4, 34.4, 37.6, 34.0),
            (45.0, 34.0, 45.0, 41.0),
            (44.6, 46.0, 43.2, 53.0),
            (37.0, 57.0, 31.0, 53.0),
        )
        remplir(cou, degrade(30, 0, 46, 0, ombre, blanc, "#FFF2E6"))
        # Masque et ses rubans
        for dy, l in ((0, 0), (1.6, -1.6)):
            trait(
                trace(
                    (32.0, 40.0),
                    (28.0, 38.0 + dy, 25.6 + l, 41.0 + dy),
                    (24.0 + l, 43.0 + dy, 21.6 + l, 41.0 + 2 * dy),
                    ferme=False,
                ),
                noir,
                1.4,
            )
        masque = trace(
            (31.0, 38.4),
            (38.0, 35.4, 46.0, 36.6),
            (48.4, 38.0, 48.6, 41.0),
            (48.4, 44.6, 45.4, 45.4),
            (42.0, 44.0, 38.6, 43.6),
            (34.0, 43.0, 31.0, 41.4),
        )
        remplir(masque, noir)
        # Bec jaune
        remplir(
            trace((45.4, 38.0), (53.0, 38.4, 58.4, 43.4), (52.6, 45.4, 45.4, 45.0)),
            degrade(0, 38, 0, 46, "#FFE65E", "#F2B22E", "#D2822E"),
        )
        courbe(45.6, 42.0, 52.0, 42.4, 57.8, 43.5, "#8E4E1E", 0.44)
        # Yeux
        for x, l in ((38.6, 2.3), (43.8, 1.9)):
            ovale(x, 39.6, l, 2.1, "#FFFFFF")
            ovale(x + 0.7, 39.7, 1.15, 1.25, "#F2A21E")
            ovale(x + 0.8, 39.7, 0.65, 0.75, "#14101E")
            ovale(x + 0.4, 39.2, 0.3, 0.3, "#FFFFFF")
        remplir(trace((35.6, 37.6), (38.6, 36.4), (41.6, 39.0), (38.6, 37.8)), noir)
        remplir(trace((45.6, 38.8), (46.0, 36.4), (41.8, 37.4)), noir)
        # Chapeau plat à bord large
        ovale(38.0, 34.8, 13.0, 2.5, "#14101E")
        ovale(
            38.0,
            34.1,
            12.4,
            2.0,
            degrade(26, 0, 50, 0, "#5E568E", "#2A2246", "#1A1430"),
        )
        calotte = trace(
            (31.4, 33.8),
            (31.6, 27.6, 33.0, 27.4),
            (38.0, 26.2, 43.0, 27.4),
            (44.4, 27.6, 44.6, 33.8),
            (38.0, 35.6, 31.4, 33.8),
        )
        remplir(calotte, degrade(31, 0, 45, 0, "#5E568E", "#2A2246", "#1A1430"))
        remplir(
            trace(
                (31.3, 32.0),
                (38.0, 33.8, 44.7, 32.0),
                (44.6, 34.0),
                (38.0, 35.7, 31.4, 34.0),
            ),
            "#D21E3E",
        )
        # Attache de la cape
        trait(trace((31.0, 52.6), (37.0, 56.4, 43.2, 52.8), ferme=False), noir, 1.8)
        ovale(39.6, 54.6, 1.3, 1.3, "#FFD25E")
        # Aile armée
        rapiere(46.4, 63.4, 66.6, 38.8, "#FFC23E")
        aile = trace(
            (32.0, 56.6),
            (35.0, 53.0, 38.6, 58.0),
            (42.0, 62.6, 47.0, 60.6),
            (49.6, 61.4, 48.4, 64.6),
            (42.0, 69.4, 36.0, 66.0),
            (31.4, 62.0, 32.0, 56.6),
        )
        remplir(aile, degrade(32, 54, 49, 66, blanc, "#F2ECFA", ombre))
        for k in range(4):
            plume(46.0 - 2.2 * k, 63.6 + 0.8 * k, 24 + 20 * k, 4.4, 0.9, noir)

    def noix():
        """Demi-noix de coco posée sur le sable."""
        ovale(77.4, 91.3, 6.6, 0.9, rgba("#5E1E4E", 150))
        with repere(77.0, 87.6, 1, -7):
            coque = trace((-5.4, -0.6), (-5.2, 4.2, 0, 4.2), (5.2, 4.2, 5.4, -0.6))
            remplir(coque, degrade(-5, 0, 5, 0, "#B27E4E", "#8E5A3A", "#5E3A2E"))
            with decoupe(coque):
                for k in range(11):
                    courbe(
                        -5.4 + 1.08 * k,
                        -1.0,
                        -4.6 + 0.92 * k,
                        2.4,
                        -1.4 + 0.28 * k,
                        4.6,
                        rgba("#3E2222", 110),
                        0.3,
                    )
            ovale(0, -0.6, 5.5, 2.0, "#7E4E36")
            ovale(0, -0.6, 4.8, 1.6, "#FFFFFF")
            ovale(0, -0.3, 3.5, 1.0, degrade(0, -1.4, 0, 0.8, "#D2C6D6", "#F6F2FA"))

    def etincelle(x, y):
        halo(x, y, 6, 6, "#FFFFFF", 220)
        remplir(etoile(x, y, 6.4, 0.24, 8), "#FFF27E")
        remplir(etoile(x, y, 3.8, 0.3, 8, -67), "#FFFFFF")

    def poussin():
        """Boule de duvet, déjà masquée."""
        with repere(9.6, 91.6):
            ovale(0, 0, 6.0, 0.9, rgba("#5E1E4E", 130))
            for s in (-1, 1):
                remplir(
                    trace(
                        (1.0 * s, -0.8), (3.4 * s, -1.0), (4.0 * s, 0.4), (0.8 * s, 0.4)
                    ),
                    "#7E8EA6",
                )
                membre(
                    [(4.0 * s, -7.6), (7.0 * s, -10.6), (6.4 * s, -14.0)],
                    (1.7, 1.4, 0.9),
                    "#F2ECFA",
                )
            ovale(0, -6.0, 5.6, 5.6, "#FFFFFF")
            pelage(
                [(-5.0, -6.0), (-3.6, -2.0), (0, -0.8), (3.6, -2.0), (5.0, -6.0)],
                0.8,
                1.7,
                0.0,
                0.8,
                ("#FFFFFF", "#D2C6E2", "#F2ECFA"),
                0.36,
                2,
                60,
            )
            ovale(0, -13.0, 4.8, 4.6, "#FFFFFF")
            for a in (-116, -92, -66):
                plume(0, -16.6, a, 2.8, 0.6, "#FFFFFF")
            remplir(
                trace(
                    (-4.8, -14.6),
                    (0, -16.0, 4.8, -14.6),
                    (5.0, -12.0, 3.0, -11.4),
                    (0, -12.4, -3.0, -11.4),
                    (-5.0, -12.0, -4.8, -14.6),
                ),
                "#2A2246",
            )
            for s in (-1, 1):
                ovale(2.0 * s, -13.4, 1.25, 1.25, "#FFFFFF")
                ovale(2.0 * s + 0.4, -13.6, 0.7, 0.76, "#14101E")
            remplir(
                trace(
                    (-1.4, -11.8),
                    (0, -12.8, 1.4, -11.8),
                    (1.0, -8.8, 0, -8.8),
                    (-1.0, -8.8, -1.4, -11.8),
                ),
                "#F2B22E",
            )
            ovale(0, -10.6, 0.8, 1.0, "#A22E3E")

    # 1.5 -- Frise et drapeau --------------------------------------------------

    def frise():
        """Rapières croisées et coquilles Saint-Jacques."""
        painter.fillRect(QRectF(-1, 92.9, 102, 8), QColor("#1E1A4E"))
        pas = 100 / 9
        for k in range(-1, 10):
            x = pas * (k + 0.5)
            for s in (-1, 1):
                ligne(x - 2.9 * s, 99.3, x + 2.9 * s, 94.3, "#FFD25E", 0.5)
                ligne(
                    x - 2.9 * s - 0.1, 97.6, x - 1.1 * s - 0.1 * s, 98.9, "#FF8A2E", 0.6
                )
            xc = pas * k
            coquille = trace(
                (xc - 0.8, 99.2),
                (xc - 3.4, 97.4, xc - 2.6, 95.4),
                (xc - 1.4, 94.0, xc, 94.2),
                (xc + 1.4, 94.0, xc + 2.6, 95.4),
                (xc + 3.4, 97.4, xc + 0.8, 99.2),
            )
            remplir(coquille, "#FF8A2E")
            for d in (-1.7, -0.6, 0.6, 1.7):
                ligne(xc + 0.2 * d, 98.8, xc + d, 95.2, "#FFE2B2", 0.3)
        ligne(-1, 92.9, 101, 92.9, "#FFD25E", 0.8)

    def drapeau():
        """Drapeau français."""
        l, h = 18.9, 12.6
        with cadre_drapeau(l, h):
            for k, c in enumerate(("#002654", "#FFFFFF", "#CE1126")):
                painter.fillRect(QRectF(k * l / 3, 0, l / 3, h), QColor(c))

    # 1.6 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        lagon()
        plage()
        foule()
        cape()
        champion()
        noix()
        fou()
        etincelle(54.6, 53.4)
        poussin()
        assombrir_bords("#2A0E3E", 60)
        frise()
        drapeau()
    finally:
        painter.restore()
