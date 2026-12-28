################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.052 – Île Christmas                                                      #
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


def draw_christmas_island_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    Aux premières pluies, des dizaines de millions de crabes rouges quittent la forêt pour
    pondre dans la mer ; on leur a construit un pont au-dessus de la route. Le 4x4 patiente,
    un enfant en ciré compte les marcheurs, et le paille-en-queue doré, oiseau du drapeau,
    passe devant l'arc-en-ciel. Frise de crabes et de vagues.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (12.0, 30.0)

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

    def feuillu(x, y, rx, ry, fond, moyen, clair, alea, finesse=1.0):
        """Masse de feuillage en petites touches, éclairée du côté du soleil."""
        ux = vers_soleil(x, y)[0]
        ovale(x, y, rx, ry, fond)
        lots = [[], [], []]
        for _ in range(int(rx * ry * 3.2 * densite) + 6):
            a, d = alea.uniform(0, 2 * math.pi), math.sqrt(alea.random()) * 1.07
            dx, dy = d * math.cos(a), d * math.sin(a)
            v = dx * ux * 0.8 - dy * 0.75 + alea.uniform(-0.4, 0.4)
            t = finesse * alea.uniform(0.75, 1.3)
            lots[2 if v > 0.62 else 1 if v > -0.15 else 0].append(
                (QPointF(x + dx * rx, y + dy * ry), 0.62 * t, 0.42 * t)
            )
        for touches, couleur in zip(lots, (fond, moyen, clair)):
            painter.setBrush(QColor(couleur))
            for touche in touches:
                painter.drawEllipse(*touche)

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

    def fronde(x, y, angle, l, couleur, reflet, courbure=0.12, ampleur=0.34, n=13):
        """Feuille plumeuse : fougère, flamboyant, palme."""
        with repere(x, y, 1, angle):
            axe = trace((0, 0), (l * 0.5, -l * courbure, l, l * courbure), ferme=False)
            n = n if detail else max(5, n // 2)
            pennes = QPainterPath()
            for i in range(1, n + 1):
                p = axe.pointAtPercent(i / (n + 0.6))
                w = l * ampleur * math.sin(math.pi * (0.16 + 0.76 * i / n))
                e = l * 0.32 / n
                for s in (-1, 1):
                    bx, by = p.x() + w * 0.5, p.y() + s * w
                    mx, my = p.x() + w * 0.2, p.y() + s * w * 0.55
                    pennes.moveTo(p)
                    pennes.quadTo(mx - e, my, bx, by)
                    pennes.quadTo(mx + e * 2, my, p.x() + e, p.y())
            remplir(pennes, couleur)
            trait(axe, reflet, 0.012 * l + 0.04)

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

    def union_jack(l, h, bleu="#012169", rouge="#C8102E"):
        """Drapeau britannique dans le rectangle (0, 0, l, h)."""

        def barre(x1, y1, x2, y2, couleur, epaisseur):
            painter.strokePath(
                trace((x1, y1), (x2, y2), ferme=False),
                QPen(
                    QColor(couleur),
                    epaisseur,
                    Qt.PenStyle.SolidLine,
                    Qt.PenCapStyle.FlatCap,
                ),
            )

        painter.save()
        painter.setClipRect(QRectF(0, 0, l, h), Qt.ClipOperation.IntersectClip)
        painter.fillRect(QRectF(0, 0, l, h), QColor(bleu))
        for y1, y2 in ((0, h), (h, 0)):
            barre(0, y1, l, y2, "#FFFFFF", h * 0.2)
        triangles = QPainterPath()
        for a, b in (
            ((0, 0), (0, h / 2)),
            ((l / 2, 0), (l, 0)),
            ((l, h), (l, h / 2)),
            ((l / 2, h), (0, h)),
        ):
            triangles.addPath(trace((l / 2, h / 2), a, b))
        with decoupe(triangles):
            for y1, y2 in ((0, h), (h, 0)):
                barre(0, y1, l, y2, rouge, h * 0.133)
        for couleur, e in (("#FFFFFF", h / 3), (rouge, h / 5)):
            barre(l / 2, 0, l / 2, h, couleur, e)
            barre(0, h / 2, l, h / 2, couleur, e)
        painter.restore()

    def assombrir_bords(couleur, alpha, x=52, y=46):
        bords = QRadialGradient(QPointF(x, y), 78)
        bords.setColorAt(0.6, rgba(couleur, 0))
        bords.setColorAt(1.0, rgba(couleur, alpha))
        painter.fillRect(QRectF(0, 0, 100, 100), QBrush(bords))

    # 1.2 -- Éclaircie après la pluie ------------------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 62),
            degrade(0, 0, 100, 40, "#FFE8A2", "#A2E2DA", "#4EB2D2", "#2E7EB6"),
        )
        x, y = SOLEIL
        halo(x, y, 26, 24, "#FFFBD2", 240)
        rayons(x, y, 22, 120, "#FFFFFF", 70)
        ovale(x, y, 6.0, 6.0, "#FFFCE2")
        for k, c in enumerate(
            ("#FF5E5E", "#FF9E3E", "#FFE24E", "#5EDA7E", "#4EA2F2", "#A26EE2")
        ):  # arc-en-ciel
            r = 57 - 1.5 * k
            arc = QPainterPath()
            arc.addEllipse(QPointF(62, 66), r, 0.98 * r)
            trait(arc, rgba(c, 120), 1.6)
        alea = random.Random(1643)
        nuage(56.0, 25.0, 9.0, 5.0, "#FFFFFF", "#E2F2F6", "#8EB6D2", alea, 24)
        nuage(97.0, 21.0, 10.0, 6.0, "#FFFFFF", "#D2E6F2", "#7EA6CA", alea, 24)
        pluie = QPainterPath()
        for _ in range(nombre(60)):
            px, py = alea.uniform(66, 101), alea.uniform(22, 50)
            pluie.moveTo(px, py)
            pluie.lineTo(px - 0.7, py + 2.4)
        trait(pluie, rgba("#FFFFFF", 150), 0.18)

    def cote():
        """Océan Indien et terrasses calcaires."""
        alea = random.Random(135)
        remplir(
            rect(-1, 46, 60, 31), degrade(0, 46, 0, 70, "#1E8EC2", "#1EB6CA", "#7EE8DA")
        )
        vagues(46.6, 72, ("#FFFFFF", "#C2F6F2", "#127EA8"), alea, 120, -1, 50)
        reflets(12, 46.6, 60, ("#FFFFFF", "#FFF6C2"), alea, 26, 5)
        falaise = trace(
            (26, 72),
            (27.4, 60),
            (25.6, 54),
            (29, 47.6),
            (33.4, 46.0),
            (34.0, 41.6),
            (40, 39.0),
            (50, 37.6),
            (60, 38.0),
            (60, 72),
        )
        remplir(falaise, degrade(26, 0, 58, 0, "#F2E2CE", "#A89E9E", "#6E7282"))
        with decoupe(falaise):
            for _ in range(nombre(34)):
                x, y = alea.uniform(26, 48), alea.uniform(44, 64)
                courbe(
                    x, y, x + 0.5, y + 2, x - 0.2, y + 4.6, rgba("#5E5E72", 130), 0.34
                )
        trait(trace((24.6, 70.4), (28, 69.4, 34, 70.4), ferme=False), "#FFFFFF", 1.0)

    def foret():
        """Forêt pluviale : masses de feuillage et palmes."""
        alea = random.Random(63)
        tons = ("#0E4E46", "#1E7E52", "#5EB64E", "#C2E86E")
        frondaison(
            [
                (36, 42, 4.0),
                (42, 38, 4.8),
                (50, 36, 5.6),
                (60, 33, 6.8),
                (71, 31, 7.6),
                (83, 29, 8.4),
                (95, 27, 9.0),
            ],
            tons,
            alea,
        )
        remplir(
            trace(
                (31, 74),
                (33.6, 66),
                (31.4, 60),
                (34.6, 54),
                (33.0, 49),
                (38, 42),
                (50, 38),
                (62, 34),
                (102, 29),
                (102, 76),
            ),
            degrade(0, 38, 0, 74, "#1E6E4E", "#0E4E46", "#0A3A3E"),
        )
        for px, py, r in (
            (32.6, 53, 2.2),
            (32.4, 58.6, 2.6),
            (32.0, 64.4, 2.8),
            (33.0, 69.0, 2.6),
        ):
            feuillu(px, py, r, 0.9 * r, *tons[:3], alea, 0.8)
        frondaison(
            [
                (39, 49, 4.4),
                (48, 46, 5.4),
                (59, 46, 6.0),
                (71, 45, 6.8),
                (84, 44, 7.4),
                (97, 43, 8.0),
            ],
            tons,
            alea,
        )
        for x, y, a, l in (
            (60, 50, -120, 13),
            (64, 49, -70, 12),
            (78, 48, -110, 14),
            (82, 48, -58, 13),
            (96, 50, -124, 13),
            (50, 52, -100, 10),
        ):
            fronde(x, y, a, l, "#2E9E56", "#B2E86E")

    def paille_en_queue(x, y, e, angle):
        """Forme dorée du paille-en-queue, propre à l'île."""
        clair, or_, ambre = "#FFF6B2", "#FFD23E", "#E29A1E"
        with repere(x, y, e, angle):
            for dy, c in ((-0.4, "#FFE88E"), (0.5, "#FFF6D2")):  # longues rectrices
                courbe(-7, 0.4 + dy, -16, 2.6 + dy, -27, -0.6 + 3 * dy, c, 0.5)
            remplir(
                trace(
                    (0.0, -0.6),
                    (-3.0, -7.0, -2.0, -14.0),
                    (1.6, -17.4, 7.0, -18.6),
                    (4.6, -12.0, 5.4, -1.0),
                ),
                degrade(0, -18, 0, 0, ambre, "#E8B22E"),
            )
            for k in range(4):
                courbe(
                    -0.4 + 1.3 * k,
                    -2.4,
                    -0.8 + 1.3 * k,
                    -9.0,
                    0.6 + 1.5 * k,
                    -14.8 - 0.8 * k,
                    rgba("#9E5E1E", 150),
                    0.26,
                )
            remplir(
                ruban(
                    lisser([(3.8, -3.6), (3.2, -9.4), (6.0, -16.6)], 7), (0.5, 0.9, 0.5)
                ),
                "#241A2E",
            )
            remplir(
                trace(
                    (-9.4, 0.6),
                    (-4, -3.4, 3.4, -2.8),
                    (7.0, -4.0, 9.0, -2.4),
                    (10.6, -0.6, 8.6, 0.8),
                    (3.0, 3.8, -9.4, 0.6),
                ),
                degrade(0, -3, 0, 3, clair, or_, ambre),
            )
            aile = trace(
                (-3.0, 0.4),
                (-8.0, 5.6, -7.0, 12.6),
                (-6.0, 17.6, -1.6, 20.0),
                (0.6, 12.0, 4.6, 0.6),
                (1.0, -1.6, -3.0, 0.4),
            )
            remplir(aile, degrade(0, 0, 0, 20, clair, or_, ambre))
            with decoupe(aile):
                for k in range(5):
                    courbe(
                        -7 + 1.8 * k,
                        18,
                        -4 + 1.3 * k,
                        8,
                        -2 + 1.1 * k,
                        1.6,
                        rgba("#C27E1E", 130),
                        0.26,
                    )
                remplir(
                    ruban(
                        lisser([(3.0, 1.6), (-2.0, 7.0), (-3.0, 18.0)], 7),
                        (0.7, 1.0, 0.8),
                    ),
                    "#241A2E",
                )
            remplir(
                trace((9.2, -2.0), (12.0, -1.8, 14.0, 0.4), (11.0, 0.6, 9.0, 0.2)),
                "#F2622E",
            )
            ovale(7.4, -1.6, 0.66, 0.66, "#1E1426")
            remplir(
                trace((5.4, -1.6), (7.0, -2.8, 9.0, -1.9), (7.2, -1.9, 5.4, -1.6)),
                "#1E1426",
            )
            ovale(7.6, -1.8, 0.2, 0.2, "#FFFFFF")

    # 1.3 -- Route, 4x4 et pont à crabes ---------------------------------------

    def route():
        remplir(
            trace(
                (-1, 101),
                (-1, 74),
                (18, 70),
                (40, 69),
                (66, 69),
                (84, 70),
                (102, 72),
                (102, 101),
            ),
            degrade(0, 69, 0, 94, "#6EB64E", "#3E8E4A", "#1E5E42"),
        )
        remplir(
            trace((42, 66), (58, 66), (76, 94), (24, 94)),
            degrade(0, 66, 0, 94, "#8E8AA2", "#5E5A76"),
        )
        for y1, y2, w in ((68, 71, 0.4), (74, 79, 0.7), (83, 91, 1.1)):
            remplir(
                trace(
                    (50 - 0.8 * w, y1), (50 + 0.8 * w, y1), (50 + w, y2), (50 - w, y2)
                ),
                "#F2EEDE",
            )
        for s in (-1, 1):
            ligne(50 + 7.4 * s, 66, 50 + 24.6 * s, 94, "#E2DECE", 0.5)

    def quatre_quatre(x, y, e):
        with repere(x, y, e):
            halo(0, 0.4, 14, 1.8, "#1E1E3E", 230)
            for s in (-1, 1):
                remplir(rect(7.8 * s - 2.0, -5.0, 4.0, 5.4), "#1E1A2A")
            remplir(
                trace((-7.6, -12.6), (-6.4, -19.0), (6.4, -19.0), (7.6, -12.6)),
                degrade(-7, 0, 7, 0, "#FFFFFF", "#E2E6F2", "#A2A8C2"),
            )
            vitre = trace((-6.4, -12.8), (-5.4, -18.0), (5.4, -18.0), (6.4, -12.8))
            remplir(vitre, degrade(0, -18, 0, -12, "#4E8EB2", "#8ECADA"))
            with decoupe(vitre):
                for px, c, p in (
                    (-2.8, "#2E7E5E", "#E2AE86"),
                    (2.8, "#F2622E", "#A86E4E"),
                ):
                    remplir(
                        trace(
                            (px - 2.0, -12),
                            (px - 1.6, -14.4, px, -14.4),
                            (px + 1.6, -14.4, px + 2.0, -12),
                        ),
                        c,
                    )
                    ovale(px, -15.5, 1.3, 1.45, p)
                    remplir(
                        trace((px - 1.5, -15.8), (px, -17.8, px + 1.5, -15.8)),
                        "#3E2A2E",
                    )
                    courbe(px - 0.5, -15.0, px, -14.5, px + 0.5, -15.0, "#5E2A2E", 0.24)
            caisse = trace(
                (-10.0, -2.4),
                (-10.4, -10.0),
                (-8.4, -12.8),
                (8.4, -12.8),
                (10.4, -10.0),
                (10.0, -2.4),
            )
            remplir(caisse, degrade(-10, 0, 10, 0, "#FFFFFF", "#F2F4FA", "#A2A8C2"))
            remplir(rect(-5.0, -10.0, 10, 4.4), "#3E3E56")
            for k in range(5):
                ligne(-4.0 + 2 * k, -9.6, -4.0 + 2 * k, -6.0, "#C2C6D6", 0.4)
            for s in (-1, 1):
                halo(7.4 * s, -7.8, 4.4, 4.0, "#FFF6B2", 190)
                ovale(7.4 * s, -7.8, 1.6, 1.6, "#FFFFF2")
            remplir(rect(-10.6, -4.4, 21.2, 2.4), "#3E3E56")
            remplir(rect(-2.2, -4.1, 4.4, 1.6), "#FFD23E")

    def arche(t):
        """Bord avant du tablier : t de 0 (côté mer) à 1 (côté forêt)."""
        return 9 + 82 * t, 79.0 - 36.0 * (1 - abs(2 * t - 1) ** 2.2)

    def pont():
        n = 40
        avant = [arche(k / n) for k in range(n + 1)]
        arriere = [(x + 1.6, y - 6.4) for x, y in avant]
        dessous = [
            (x + (50 - x) * 0.04, y + 2.2 * min(1, 0.14 * min(k, n - k)))
            for k, (x, y) in enumerate(avant)
        ]
        # Pieds métalliques du fond et de l'avant
        for t, h in ((0.2, 78), (0.36, 74.6), (0.64, 74.6), (0.8, 78)):
            x, y = arche(t)
            remplir(
                rect(x + 0.4, y, 1.3, h - y),
                degrade(x, 0, x + 1.4, 0, "#D2DAE2", "#6E7A92"),
            )
            ovale(x + 1.0, h, 1.6, 0.4, "#5E6A82")
        remplir(
            trace(*avant, *arriere[::-1]), degrade(0, 38, 0, 80, "#E2D6BE", "#B29E8E")
        )
        with decoupe(trace(*avant, *arriere[::-1])):  # grillage antidérapant
            for k in range(64 if detail else 30):
                x, y = arche(k / 63 if detail else k / 29)
                ligne(x, y, x + 1.6, y - 6.4, rgba("#7E6E72", 150), 0.24)
            for d in (1.6, 3.2, 4.8):
                trait(
                    trace(*[(x + 0.25 * d, y - d) for x, y in avant], ferme=False),
                    rgba("#7E6E72", 150),
                    0.2,
                )
        remplir(
            trace(*avant, *dessous[::-1]),
            degrade(9, 0, 91, 0, "#4EA28E", "#2E7E7E", "#1E5E6A"),
        )
        trait(trace(*avant, ferme=False), "#A2E2CA", 0.4)

    ROUGES = ("#F23A2E", "#D21E2A", "#FF5E3E")

    def foule(places):
        """Petits crabes regroupés par teinte, pour rester légers à dessiner."""
        corps, pattes, taches = (
            [QPainterPath() for _ in ROUGES],
            [QPainterPath() for _ in ROUGES],
            QPainterPath(),
        )
        for i, (x, y, r, angle) in enumerate(places):
            k = i % len(ROUGES)
            c, s = math.cos(math.radians(angle)), math.sin(math.radians(angle))

            def p(u, v):
                return QPointF(x + r * (u * c - v * s), y + r * (u * s + v * c))

            for cote in (-1, 1):
                for a, b in ((-0.35, -0.2), (0.0, 0.35), (0.35, 0.85)):
                    pattes[k].moveTo(p(0.7 * cote, a))
                    pattes[k].lineTo(p(1.45 * cote, a - 0.35))
                    pattes[k].lineTo(p(1.9 * cote, b + 0.35))
                pattes[k].moveTo(p(0.7 * cote, -0.4))
                pattes[k].lineTo(p(1.15 * cote, -1.0))
                corps[k].addEllipse(p(1.05 * cote, -1.25), 0.42 * r, 0.42 * r)
                taches.addEllipse(p(0.32 * cote, -0.62), 0.16 * r, 0.16 * r)
            corps[k].addEllipse(p(0, 0), 1.0 * r, 0.74 * r)
        epaisseur = 0.2 * sum(r for _, _, r, _ in places) / len(places) + 0.05
        for k, c in enumerate(ROUGES):
            corps[k].setFillRule(Qt.FillRule.WindingFill)
            trait(pattes[k], mix(c, "#7E0E1E", 0.25), epaisseur)
            remplir(corps[k], c)
        remplir(taches, "#1E0E16")

    def traversee():
        alea = random.Random(100)
        places = []
        for k in range(66 if detail else 40):
            t = 0.02 + 0.96 * (k + alea.uniform(-0.3, 0.3)) / (66 if detail else 40)
            t = min(0.98, max(0.02, t))
            (x1, y1), (x2, y2) = arche(t - 0.01), arche(t + 0.01)
            d = (0.9, 3.0, 5.0)[k % 3]
            places.append(
                (
                    0.5 * (x1 + x2) + 0.25 * d,
                    0.5 * (y1 + y2) - d,
                    alea.uniform(1.0, 1.3),
                    math.degrees(math.atan2(y2 - y1, x2 - x1)),
                )
            )
        foule(sorted(places, key=lambda q: q[1]))

    def panneau(x, y, e):
        """Losange jaune : passage de crabes."""
        with repere(x, y, e):
            ovale(0, 0.2, 2.4, 0.5, rgba("#1E3E3E", 150))
            remplir(
                rect(-0.6, -21, 1.2, 21), degrade(-0.6, 0, 0.6, 0, "#E2E6EE", "#7E869E")
            )
            losange = trace((0, -31), (8.4, -22.4), (0, -13.8), (-8.4, -22.4))
            remplir(losange, degrade(0, -31, 0, -14, "#FFE24E", "#FFB81E"))
            trait(
                trace((0, -29.6), (7.0, -22.4), (0, -15.2), (-7.0, -22.4)),
                "#1E1A2A",
                0.6,
            )
            for s in (-1, 1):
                for a, b in ((-0.8, 0.0), (0.1, 1.2), (0.9, 2.3)):
                    trait(
                        trace(
                            (1.6 * s, -21.6 + a),
                            (3.4 * s, -22.4 + a),
                            (4.2 * s, -21.4 + b),
                            ferme=False,
                        ),
                        "#1E1A2A",
                        0.44,
                    )
                courbe(1.6 * s, -22.4, 3.4 * s, -23.4, 2.6 * s, -25.0, "#1E1A2A", 0.6)
                ovale(2.4 * s, -25.4, 0.95, 0.8, "#1E1A2A")
            ovale(0, -21.6, 2.3, 1.6, "#1E1A2A")

    # 1.4 -- Premier plan ------------------------------------------------------

    def grand_crabe(x, y, e):
        """Chef de file : pinces levées, yeux sur tiges."""
        vif, moyen, sombre = "#FF6E4E", "#E22A2E", "#9E1226"
        with repere(x, y, e):
            halo(0, 9.0, 21, 2.2, "#16382E", 230)
            for s in (-1, 1):
                for points in (
                    [(7.0, 3.0), (14.0, 0.4), (17.6, 9.4)],
                    [(6.6, 3.6), (15.4, -3.0), (21.4, 6.0)],
                    [(6.0, 1.6), (15.0, -7.0), (23.4, 1.0)],
                ):
                    pts = [(px * s, py) for px, py in points]
                    (ax, ay), (bx, by), (cx, cy) = pts
                    remplir(
                        ruban([(ax, ay), (bx, by)], (1.5, 1.3)),
                        degrade(0, -6, 0, 8, moyen, sombre),
                    )
                    ovale(bx, by, 1.4, 1.4, vif)
                    remplir(
                        ruban([(bx, by), (cx, cy)], (1.35, 0.35)),
                        degrade(0, -4, 0, 9, vif, sombre),
                    )
            for s in (-1, 1):  # pinces
                bras = ruban(
                    lisser([(7.0 * s, 0.6), (13.2 * s, -4.0), (12.4 * s, -10.6)], 8),
                    (2.0, 2.2, 1.8),
                )
                remplir(bras, degrade(0, -10, 0, 2, vif, moyen, sombre))
                with repere(12.4 * s, -10.8, 1, -6 * s, s):
                    paume = trace(
                        (-2.6, 0.8),
                        (-4.6, -4.4, -3.4, -8.0),
                        (-2.8, -11.6, 0.6, -13.4),
                        (-0.6, -9.4, 0.8, -7.0),
                        (3.6, -7.4, 4.6, -11.6),
                        (6.4, -7.0, 4.4, -2.6),
                        (2.6, 1.6, -2.6, 0.8),
                    )
                    remplir(paume, degrade(-4, 0, 6, 0, "#FF9E6E", vif, moyen))
                    trait(
                        trace((-2.8, -7.6), (-2.2, -10.6, 0.2, -12.4), ferme=False),
                        "#FFE2C2",
                        0.4,
                    )
                    for px, py in (
                        (-1.6, -3.4),
                        (0.8, -2.4),
                        (-0.4, -5.6),
                        (2.2, -4.4),
                    ):
                        ovale(px, py, 0.4, 0.4, "#FFC2A2")
            carapace = trace(
                (-10.6, -1.6),
                (-10.4, -8.4, 0, -8.8),
                (10.4, -8.4, 10.6, -1.6),
                (9.4, 5.6, 0, 6.2),
                (-9.4, 5.6, -10.6, -1.6),
            )
            remplir(carapace, degrade(0, -9, 0, 6, "#FF8E5E", moyen, sombre))
            with decoupe(carapace):
                for s in (-1, 1):
                    remplir(
                        trace(
                            (0.6 * s, -8.0),
                            (5.4 * s, -8.4, 7.4 * s, -5.0),
                            (5.6 * s, -2.4, 2.4 * s, -3.8),
                            (0.8 * s, -4.6, 0.6 * s, -8.0),
                        ),
                        rgba("#6E0E20", 170),
                    )
                halo(-5, -6.0, 3.6, 1.6, "#FFE2C2", 170)
            for s in (-1, 1):
                ligne(3.2 * s, -7.8, 3.6 * s, -12.0, moyen, 1.1)
                ovale(3.7 * s, -13.2, 2.2, 2.3, "#FFFFFF")
                ovale(3.7 * s - 0.4, -13.2, 1.25, 1.4, "#1E0E16")
                ovale(3.7 * s - 0.8, -13.8, 0.45, 0.45, "#FFFFFF")
                ovale(6.2 * s, 0.6, 1.4, 0.8, rgba("#FFB2A2", 150))
            remplir(
                trace(
                    (-3.4, 0.2),
                    (0, 1.8, 3.4, 0.2),
                    (2.4, 4.2, 0, 4.2),
                    (-2.4, 4.2, -3.4, 0.2),
                ),
                "#5E0A1C",
            )
            remplir(
                trace((-1.6, 3.4), (0, 2.0, 1.6, 3.4), (0, 4.4, -1.6, 3.4)), "#FF8E8E"
            )

    def enfant(x, y, e):
        """Ciré jaune, bottes et bras tendu vers le pont."""
        peau, ombre = "#D29A6E", "#9E6A4E"
        with repere(x, y, e):
            halo(0, 0.4, 6, 1.0, "#16382E", 220)
            for px in (-1.9, 1.9):
                remplir(
                    trace(
                        (px - 1.5, -6.6),
                        (px + 1.5, -6.6),
                        (px + 1.5, 0.4),
                        (px - 2.6, 0.4),
                        (px - 2.6, -1.0, px - 1.5, -1.6),
                    ),
                    degrade(px - 2, 0, px + 2, 0, "#5EB6E2", "#1E6EA8"),
                )

            def manche(points):
                m = ruban(lisser(points, 8), (1.9, 1.7, 1.3))
                m.addEllipse(QPointF(*points[0]), 1.9, 1.9)
                m.setFillRule(Qt.FillRule.WindingFill)
                remplir(m, degrade(-10, 0, 6, 0, "#FFE86E", "#FFC61E", "#D28E1E"))

            manche([(3.4, -15.6), (6.6, -12.4), (4.8, -8.6)])
            ovale(4.7, -8.2, 1.2, 1.1, peau)
            cire = trace(
                (-3.6, -17.6),
                (-5.4, -11, -5.6, -5.6),
                (0, -4.2, 5.6, -5.6),
                (5.4, -11, 3.6, -17.6),
                (0, -19.0, -3.6, -17.6),
            )
            remplir(cire, degrade(-5, 0, 5, 0, "#FFEE8E", "#FFC92E", "#D2921E"))
            ligne(0, -17.4, 0, -5.0, "#C2821E", 0.3)
            for k in range(3):
                ovale(1.0, -15.0 + 3.0 * k, 0.5, 0.5, "#FFFFFF")
            manche([(-3.4, -15.8), (-7.0, -17.4), (-10.4, -20.8)])
            ovale(-10.8, -21.2, 1.2, 1.1, peau)
            ligne(-11.0, -21.6, -12.6, -23.6, peau, 0.8)
            ovale(
                0,
                -21.6,
                5.0,
                5.0,
                degrade(-5, 0, 5, 0, "#FFEE8E", "#FFC92E", "#D2921E"),
            )
            ovale(-0.6, -21.0, 3.7, 3.8, degrade(-4, 0, 3, 0, "#E8B68A", peau, ombre))
            remplir(
                trace(
                    (-4.2, -22.0),
                    (-3.6, -25.0, -0.4, -24.8),
                    (2.8, -25.0, 3.0, -22.0),
                    (0.4, -23.6, -4.2, -22.0),
                ),
                "#2A1A22",
            )
            for d in (-2.0, 0.9):
                ovale(d, -21.0, 0.66, 0.8, "#1E1018")
                ovale(d - 0.2, -21.3, 0.22, 0.22, "#FFFFFF")
            remplir(
                trace(
                    (-2.0, -19.4),
                    (-0.6, -18.9, 0.8, -19.4),
                    (0.2, -17.6, -0.6, -17.6),
                    (-1.4, -17.6, -2.0, -19.4),
                ),
                "#8E2632",
            )
            for d in (-3.0, 1.8):
                ovale(d, -19.6, 0.75, 0.5, rgba("#FF6E5E", 130))

    def cohorte():
        alea = random.Random(52)
        places = []
        for rang, (y, pas) in enumerate(
            ((75.6, 5.2), (79.2, 6.2), (83.4, 7.4), (88.4, 8.8))
        ):
            for k in range(int(104 / pas)):
                x = -1 + pas * (k + 0.5 * (rang % 2)) + alea.uniform(-0.9, 0.9)
                if abs(x - 49) > (12, 16, 21, 23)[rang] and not (
                    abs(x - 87) < 6.6 and rang > 1
                ):
                    places.append(
                        (
                            x,
                            y + alea.uniform(-0.8, 0.8),
                            1.05 + 0.32 * rang,
                            alea.uniform(-14, 14),
                        )
                    )
        foule(places)

    def feuilles_mouillees():
        for x, y, a, l, c in (
            (-1, 92, -62, 14, "#1E7E4E"),
            (-1, 94, -34, 13, "#3EA24E"),
            (101, 92, -118, 14, "#1E7E4E"),
            (101, 94, -146, 13, "#3EA24E"),
        ):
            feuille(x, y, a, l, 0.2 * l, c, "#C2F28E")
            for q in (0.4, 0.62):
                t = math.radians(a)
                ovale(
                    x + q * l * math.cos(t),
                    y + q * l * math.sin(t),
                    0.55,
                    0.55,
                    rgba("#FFFFFF", 210),
                )

    def frise():
        """Crabes rouges au-dessus des vagues."""
        remplir(rect(-1, 93.2, 102, 8), "#FFF2D2")
        vague = [(-1, 101), (-1, 98.4)]
        for k in range(26):
            vague += [(1.0 + 4 * k, 96.6 + 0.0 * k, 3.0 + 4 * k, 98.4)]
        remplir(trace(*vague, (103, 101)), "#1E9EC2")
        remplir(rect(-1, 93.2, 102, 0.6), "#1E9EC2")
        foule([(5.0 + 10.0 * k, 96.6, 1.45, 0) for k in range(10)])

    def ile_christmas(l, h):
        """Oiseau doré, Croix du Sud et carte de l'île."""
        oiseau = (
            "160.7,3.7 165.0,6.7 174.3,17.0 176.0,21.0 176.3,30.7 178.0,35.0 179.7,36.7 184.7,36.3 "
            "188.7,38.3 186.7,38.7 183.0,43.0 175.0,45.0 160.7,53.0 151.3,56.3 145.3,57.7 "
            "131.3,57.7 128.0,56.3 131.3,56.7 129.0,55.7 132.3,56.0 139.7,56.7 152.3,54.3 "
            "161.7,49.7 167.0,44.0 168.0,40.0 166.7,37.0 164.0,34.3 152.7,27.7 147.7,22.3 "
            "147.7,21.7 149.7,21.7 156.0,23.0 161.3,25.0 168.7,29.3 169.0,23.3 162.0,10.0"
        )
        ile = (
            "109.3,39.0 111.3,39.0 112.3,47.7 110.0,48.3 107.3,52.0 106.0,62.0 103.0,62.3 "
            "102.0,61.3 100.3,54.3 93.0,52.7 89.3,52.7 87.7,54.3 86.3,53.7 90.0,48.3 88.7,46.0 "
            "89.0,43.3 93.3,46.3 99.0,46.7 103.3,44.7 107.0,39.3"
        )
        remplir(rect(0, 0, l, h), "#012169")
        remplir(trace((0, 0), (l, 0), (l, h)), "#0DB02B")
        remplir(
            trace(
                *[
                    tuple(float(v) * h / 100 for v in xy.split(","))
                    for xy in oiseau.split()
                ]
            ),
            "#F7D116",
        )
        ovale(l / 2, h / 2, 0.18 * h, 0.18 * h, "#F7D116")
        remplir(
            trace(
                *[
                    tuple(float(v) * h / 100 for v in xy.split(","))
                    for xy in ile.split()
                ]
            ),
            "#0DB02B",
        )
        for x, y, r in (
            (0.35, 0.325, 0.058),
            (0.125, 0.57, 0.058),
            (0.567, 0.495, 0.058),
            (0.355, 0.865, 0.058),
        ):
            remplir(etoile(x * h, y * h, r * h, 4 / 9, 7), "#FFFFFF")
        remplir(etoile(0.44 * h, 0.63 * h, 0.042 * h), "#FFFFFF")

    def australie(l, h):
        """Drapeau australien."""
        remplir(rect(0, 0, l, h), "#012169")
        union_jack(l / 2, h / 2, "#012169", "#E4002B")
        remplir(etoile(l / 4, 0.75 * h, 0.15 * h, 4 / 9, 7), "#FFFFFF")
        for x, y in (
            (3 / 4, 5 / 6),
            (5 / 8, 7 / 16),
            (3 / 4, 1 / 6),
            (31 / 36, 89 / 240),
        ):
            remplir(etoile(x * l, y * h, h / 14, 4 / 9, 7), "#FFFFFF")
        remplir(etoile(0.8 * l, 13 / 24 * h, h / 24), "#FFFFFF")

    def drapeau():
        """Drapeau de l'île, puis drapeau australien."""
        with cadre_drapeau(20.8, 10.4):
            ile_christmas(20.8, 10.4)
        with cadre_drapeau(20.8, 10.4, 26.4):
            australie(20.8, 10.4)

    # 1.5 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        cote()
        foret()
        paille_en_queue(72.0, 17.6, 0.86, -8)
        route()
        quatre_quatre(50.0, 77.0, 0.92)
        pont()
        traversee()
        cohorte()
        panneau(12.0, 90.0, 0.92)
        enfant(87.0, 90.4, 1.02)
        grand_crabe(48.6, 83.4, 0.86)
        feuilles_mouillees()
        assombrir_bords("#0E3E4E", 90)
        frise()
        drapeau()
    finally:
        painter.restore()
