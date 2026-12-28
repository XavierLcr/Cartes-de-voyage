################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.200 – Saint-Martin                                                       #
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


def draw_saint_martin_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    Légende de la frontière (1648) : un Français et un Hollandais auraient tracé la limite en faisant
    le tour de l'île à pied, l'un au vin, l'autre au genièvre. Le second s'est endormi : le premier
    passe sur la pointe des pieds avec sa machine à tracer. Derrière, la baie de Marigot et le fort
    Louis. Frise en madras, jumelle de Sint Maarten.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (33.0, 34.0)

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

    def herbes(n, zone, hauteur, couleurs, alea, penche=0.0):
        """Brins d'herbe de plus en plus hauts vers le premier plan."""
        x1, y1, x2, y2 = zone
        lots = {}
        for _ in range(nombre(n)):
            p = alea.random() ** 0.8
            x, y = alea.uniform(x1, x2), y1 + p * (y2 - y1)
            h = hauteur * (0.25 + 0.75 * p) * alea.uniform(0.6, 1.3)
            lot = lots.setdefault((alea.choice(couleurs), int(p * 3)), QPainterPath())
            lot.moveTo(x, y)
            lot.quadTo(
                x + (penche + alea.uniform(-0.15, 0.15)) * h * 0.4,
                y - h * 0.6,
                x + (penche + alea.uniform(-0.45, 0.45)) * h,
                y - h,
            )
        for (c, k), lot in lots.items():
            trait(lot, c, 0.12 + 0.06 * k)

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

    def passant(x, y, e, haut, bas, peau="#8A5A3E", coiffe=None, robe=False):
        """Petit personnage debout, vu de loin."""
        ovale(x + 0.5 * e, y, 1.0 * e, 0.22 * e, rgba("#1A1230", 90))
        if robe:
            remplir(
                trace(
                    (x - 0.5 * e, y - 2.3 * e),
                    (x + 0.5 * e, y - 2.3 * e),
                    (x + 0.85 * e, y),
                    (x - 0.85 * e, y),
                ),
                bas,
            )
        else:
            for s in (-1, 1):
                ligne(
                    x + s * 0.2 * e,
                    y - 1.6 * e,
                    x + s * 0.34 * e,
                    y - 0.15 * e,
                    bas,
                    0.42 * e,
                )
        remplir(
            trace(
                (x - 0.62 * e, y - 3.0 * e),
                (x, y - 3.5 * e, x + 0.62 * e, y - 3.0 * e),
                (x + 0.5 * e, y - 1.5 * e),
                (x - 0.5 * e, y - 1.5 * e),
            ),
            haut,
        )
        for s in (-1, 1):
            courbe(
                x + s * 0.55 * e,
                y - 2.95 * e,
                x + s * 0.95 * e,
                y - 2.3 * e,
                x + s * 0.62 * e,
                y - 1.7 * e,
                haut,
                0.28 * e,
            )
        ovale(x, y - 3.75 * e, 0.42 * e, 0.48 * e, peau)
        if coiffe:
            remplir(
                trace(
                    (x - 0.48 * e, y - 3.75 * e),
                    (
                        x - 0.5 * e,
                        y - 4.45 * e,
                        x + 0.5 * e,
                        y - 4.45 * e,
                        x + 0.48 * e,
                        y - 3.75 * e,
                    ),
                    (x, y - 4.0 * e, x - 0.48 * e, y - 3.75 * e),
                ),
                coiffe,
            )

    def voilier(
        x, y, e, grand="#FFF6E2", foc="#F7B79C", coque="#B53A3E", eau="#0A4668"
    ):
        ovale(x, y + 0.3 * e, 2.6 * e, 0.34 * e, rgba(eau, 130))
        for h in (0.6, 1.6, 2.6):
            ligne(
                x - 0.9 * e,
                y + h * e,
                x + 1.1 * e,
                y + h * e,
                rgba(grand, 120),
                0.2 * e,
            )
        ligne(x, y - 0.4 * e, x, y - 6.6 * e, "#6B4A44", 0.18 * e)
        remplir(
            trace(
                (x + 0.25 * e, y - 6.4 * e),
                (x + 2.0 * e, y - 3.4 * e, x + 2.5 * e, y - 1.1 * e),
                (x + 0.25 * e, y - 1.0 * e),
            ),
            grand,
        )
        remplir(
            trace(
                (x - 0.25 * e, y - 5.7 * e),
                (x - 1.6 * e, y - 3.0 * e, x - 1.9 * e, y - 1.1 * e),
                (x - 0.25 * e, y - 1.0 * e),
            ),
            foc,
        )
        remplir(
            trace(
                (x - 2.3 * e, y - 0.7 * e),
                (x + 2.6 * e, y - 0.8 * e),
                (x + 1.7 * e, y + 0.35 * e),
                (x - 1.6 * e, y + 0.35 * e),
            ),
            coque,
        )
        ligne(x - 2.3 * e, y - 0.7 * e, x + 2.6 * e, y - 0.8 * e, "#FFF3DC", 0.24 * e)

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

    # 1.2 -- Matin doré sur la baie de Marigot ---------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 60),
            degrade(0, 0, 0, 52, "#2E9ED2", "#8ED6D6", "#FFEBB2", "#FFC67E"),
        )
        x, y = SOLEIL
        rayons(x, y, 22, 110, "#FFFFFF", 62)
        halo(x, y, 26, 22, "#FFF6C2", 250)
        ovale(x, y, 5.0, 5.0, "#FFFBE2")
        alea = random.Random(1648)
        for cx, cy, l, h in (
            (10.0, 33.0, 8.0, 4.0),
            (38.0, 16.0, 9.0, 4.2),
            (66.0, 12.0, 6.0, 2.8),
        ):
            nuage(cx, cy, l, h, "#FFFFFF", "#FFF2D2", "#E2B29E", alea, 22)
        volee([(24, 25, 1.0), (28.4, 22.6, 0.8), (20.6, 28, 0.7)], "#5E6E8E")

    def baie():
        alea = random.Random(971)
        remplir(
            rect(-1, 46.6, 102, 20),
            degrade(0, 46.6, 0, 66, "#5EC2CE", "#1EA2B6", "#4ED2C2"),
        )
        vagues(47.0, 66, ("#FFFFFF", "#0E82A2", "#FFF2B2"), alea, 150)
        reflets(33, 47, 64, ("#FFFBD2", "#FFE28E"), alea, 26, 7)
        for x, y, e, c in (
            (8.4, 52.0, 1.0, "#FF8E5E"),
            (20.0, 49.6, 0.66, "#FFD25E"),
            (45.0, 49.4, 0.6, "#F25E6E"),
        ):
            voilier(x, y, e, "#FFFFFF", c, "#1E4E8E", "#0E6E8E")

    def morne():
        """Morne du fort Louis."""
        relief = trace(
            (40, 50),
            (47, 44.6, 52, 34.0),
            (56, 26.6, 63, 26.4),
            (74, 26.2, 80, 36),
            (88, 34, 101, 41),
            (101, 62),
            (40, 62),
        )
        remplir(relief, degrade(44, 26, 84, 58, "#A2CE6E", "#5EA65E", "#2E7E62"))
        alea = random.Random(17)
        with decoupe(relief):
            for _ in range(16):
                x, y = alea.uniform(48, 98), alea.uniform(33, 50)
                feuillu(
                    x,
                    y,
                    alea.uniform(2.4, 4.2),
                    alea.uniform(1.4, 2.3),
                    "#2E7E56",
                    "#4E9E5A",
                    "#A2CE6E",
                    alea,
                    0.8,
                )
            trait(
                trace((60, 29), (66, 34, 57, 38), (50, 42, 60, 48), ferme=False),
                "#F2DCA6",
                0.9,
            )
        pierre = degrade(52, 0, 72, 0, "#FFEBC2", "#D2B28E", "#A28A7E")
        remplir(
            trace((51.6, 29.6), (52.6, 23.4), (71.8, 23.4), (73.4, 30.4), (63, 32.2)),
            pierre,
        )
        for k in range(10):
            remplir(
                rect(52.6 + 2.0 * k, 22.2, 1.2, 1.6), "#E2C69E" if k < 6 else "#B2988A"
            )
        trait(
            trace((52.2, 26.0), (63, 26.8), (72.4, 26.0), ferme=False),
            rgba("#8E6E62", 150),
            0.3,
        )
        for x in (56.0, 60.4, 64.8):
            remplir(rect(x, 24.6, 1.3, 1.0), "#5E4A52")
        ligne(62.4, 23.0, 62.4, 11.6, "#F2F2F6", 0.5)
        for k, c in enumerate(("#1E3E8E", "#FFFFFF", "#D2203E")):
            a, b = 62.6 + 2.3 * k, 62.6 + 2.3 * (k + 1)
            remplir(
                trace(
                    (a, 12.0 + 0.4 * (k % 2)),
                    ((a + b) / 2, 11.6 + 0.8 * (k % 2), b, 12.4 - 0.4 * (k % 2)),
                    (b, 16.8 - 0.4 * (k % 2)),
                    ((a + b) / 2, 16.0 + 0.8 * (k % 2), a, 16.4 + 0.4 * (k % 2)),
                ),
                c,
            )

    def case(x, y, l, h, mur, ombre, volet, etage):
        """Case créole à lambrequins et galerie."""
        remplir(rect(x, y - h, l, h), degrade(x, 0, x + l, 0, mur, mur, ombre))
        niveaux = 2 if etage else 1
        for n in range(niveaux):
            base = y - n * h / niveaux
            for k in range(3):
                px = x + l * (0.12 + 0.3 * k)
                remplir(
                    rect(
                        px,
                        base - 0.72 * h / niveaux,
                        0.16 * l,
                        (0.72 if k == 1 else 0.5) * h / niveaux,
                    ),
                    volet,
                )
                ligne(
                    px + 0.08 * l,
                    base - 0.7 * h / niveaux,
                    px + 0.08 * l,
                    base - 0.26 * h / niveaux,
                    rgba("#FFFFFF", 150),
                    0.16,
                )
        if etage:
            ligne(x - 0.3, y - 0.5 * h, x + l + 0.3, y - 0.5 * h, "#FFFFFF", 0.5)
            for k in range(9):
                ligne(
                    x + l * k / 8,
                    y - 0.5 * h,
                    x + l * k / 8,
                    y - 0.64 * h,
                    "#FFFFFF",
                    0.2,
                )
            ligne(x - 0.2, y - 0.65 * h, x + l + 0.2, y - 0.65 * h, "#FFFFFF", 0.3)
        remplir(
            trace(
                (x - 0.8, y - h),
                (x + 0.24 * l, y - h - 3.0),
                (x + 0.76 * l, y - h - 3.0),
                (x + l + 0.8, y - h),
            ),
            degrade(x, 0, x + l, 0, "#F27E5E", "#D24E3E", "#A23A3E"),
        )
        bord = QPainterPath()
        for k in range(int(l / 0.8) + 2):
            bord.addEllipse(QPointF(x - 0.4 + 0.8 * k, y - h + 0.1), 0.4, 0.5)
        remplir(bord, "#FFFFFF")

    def bourg():
        remplir(
            trace((38, 62.6), (56, 59.4, 101, 59.6), (101, 68), (30, 68)), "#EBD2A2"
        )
        for x, y, l, h, mur, ombre, volet, etage in (
            (47.0, 61.0, 7.4, 6.0, "#FFE27E", "#E2A24E", "#1E8E9E", False),
            (55.6, 60.8, 8.6, 9.6, "#FF9E8E", "#D26E6E", "#FFF2DC", True),
            (65.4, 60.6, 7.0, 6.4, "#8EDCCE", "#4EA2A2", "#F27E3E", False),
            (73.6, 60.6, 8.6, 9.0, "#FFFFFF", "#D2D2DC", "#2E7EC2", True),
            (92.4, 60.8, 9.0, 7.0, "#C2A2E2", "#8E6EB2", "#FFF2DC", False),
        ):
            case(x, y, l, h, mur, ombre, volet, etage)
        for x, y, c in (
            (84.0, 60.6, "#FF5E3E"),
            (88.4, 61.0, "#FF7E3E"),
            (42.0, 62.6, "#FF5E3E"),
        ):  # flamboyants
            ligne(x, y + 1.4, x, y - 4, "#7E5646", 0.8)
            feuillu(
                x,
                y - 5.4,
                4.6,
                2.4,
                "#C2342E",
                c,
                "#FFB25E",
                random.Random(int(x)),
                0.9,
            )
        for x, c in ((53.4, "#F2F2F6"), (87.0, "#FFD25E")):
            passant(x, 65.0, 1.1, c, "#2E4E8E", "#8E5A3E")

    # 1.3 -- Le partage --------------------------------------------------------

    def pre():
        herbe = trace(
            (-1, 66.6),
            (24, 62.6, 52, 64.8),
            (76, 66.4, 101, 63.8),
            (101, 101),
            (-1, 101),
        )
        remplir(herbe, degrade(0, 63, 0, 93, "#C6E27E", "#7EC262", "#3E9A5A"))
        alea = random.Random(23)
        coin = trace(
            (101, 73.0),
            (78, 74.6, 62, 79.6),
            (46, 85.4, 24, 90.0),
            (16, 91.8, 8, 93),
            (8, 101),
            (101, 101),
        )
        remplir(
            coin, degrade(0, 74, 0, 94, "#FFEFB6", "#F2CE82", "#DCAA62")
        )  # la petite part
        herbes(
            nombre(150),
            (0, 67, 100, 92),
            1.8,
            ("#4EA25A", "#A2D26E", "#E2F29E"),
            alea,
            0.3,
        )
        axe = lisser([(103, 72.6), (78, 74.8), (62, 79.4), (44, 85.2), (23, 90.0)], 12)
        cumul, bout, dehors = 0.0, [axe[0]], False
        for a, b in zip(axe, axe[1:]):  # tirets de craie
            cumul += math.hypot(b[0] - a[0], b[1] - a[1])
            bout.append(b)
            if cumul > (1.9 if dehors else 4.6):
                if not dehors:
                    trait(trace(*bout, ferme=False), rgba("#8E7E4E", 110), 2.5)
                    trait(
                        trace(*[(p, q - 0.2) for p, q in bout], ferme=False),
                        "#FFFFFF",
                        1.9,
                    )
                cumul, bout, dehors = 0.0, [b], not dehors

    def borne(x, y):
        """Borne du traité, datée de 1648."""
        halo(x + 0.6, y, 7, 1.0, "#2E5E3E", 190)
        for l, bas, haut in ((5.4, 0.0, 1.2), (4.7, 1.2, 5.8)):
            remplir(
                rect(x - l, y - haut, 2 * l, haut - bas),
                degrade(x - l, 0, x + l, 0, "#FFFBF2", "#F2EADC", "#B2A29E"),
            )
        fut = trace(
            (x - 2.5, y - 5.8),
            (x - 1.7, y - 16.4),
            (x, y - 18.6),
            (x + 1.7, y - 16.4),
            (x + 2.5, y - 5.8),
        )
        remplir(fut, degrade(x - 2.5, 0, x + 2.5, 0, "#FFFFFF", "#E2D6CA", "#A2928E"))
        remplir(
            trace((x - 1.7, y - 16.4), (x, y - 18.6), (x + 1.7, y - 16.4)), "#FFD25E"
        )
        ligne(x - 4.7, y - 5.8, x + 4.7, y - 5.8, "#FFFFFF", 0.4)
        y += 3.0
        c = "#4E3E4E"
        trait(
            trace(
                (x - 3.0, y - 7.6), (x - 2.4, y - 8.2), (x - 2.4, y - 5.0), ferme=False
            ),
            c,
            0.5,
        )
        trait(
            trace(
                (x + 0.1, y - 8.0), (x - 1.0, y - 7.6, x - 1.1, y - 6.0), ferme=False
            ),
            c,
            0.5,
        )
        trait(ellipse(x - 0.45, y - 5.8, 0.66, 0.8), c, 0.5)
        trait(
            trace(
                (x + 1.8, y - 5.0),
                (x + 1.8, y - 8.1),
                (x + 0.8, y - 6.0),
                (x + 2.2, y - 6.0),
                ferme=False,
            ),
            c,
            0.5,
        )
        trait(ellipse(x + 3.0, y - 7.4, 0.5, 0.62), c, 0.46)
        trait(ellipse(x + 3.0, y - 5.8, 0.6, 0.8), c, 0.46)

    def ellipse(x, y, rx, ry):
        p = QPainterPath()
        p.addEllipse(QPointF(x, y), rx, ry)
        return p

    def machine(x, y):
        """Machine à tracer : trémie de craie et roue."""
        remplir(
            trace(
                (x - 5.4, y - 9.0),
                (x + 3.4, y - 9.0),
                (x + 1.8, y - 3.6),
                (x - 3.2, y - 3.6),
            ),
            degrade(x - 5, 0, x + 3, 0, "#FFB24E", "#D2662E"),
        )
        remplir(
            trace(
                (x - 5.0, y - 9.0),
                (x - 3, y - 11.8, x - 0.6, y - 11.2),
                (x + 2.4, y - 11.4, x + 3.0, y - 9.0),
            ),
            "#FFFFFF",
        )
        ligne(x - 5.6, y - 9.0, x + 3.6, y - 9.0, "#8E3E2E", 0.9)
        ovale(x, y - 2.8, 2.9, 2.9, "#5E3A36")
        ovale(x, y - 2.8, 2.1, 2.1, "#F2E2C2")
        for k in range(6):
            a = math.tau * k / 6
            ligne(
                x,
                y - 2.8,
                x + 2.3 * math.cos(a),
                y - 2.8 + 2.3 * math.sin(a),
                "#8E5E46",
                0.5,
            )
        ovale(x, y - 2.8, 0.6, 0.6, "#5E3A36")
        for dx, dy, r in ((-3.4, -0.4, 0.8), (-4.6, -1.0, 0.5), (3.4, -0.2, 0.7)):
            ovale(x + dx, y + dy, r, 0.7 * r, rgba("#FFFFFF", 220))

    def membre(points, largeurs, couleur):
        """Bras ou jambe, articulation arrondie."""
        p = ruban(lisser(points, 8), largeurs)
        p.addEllipse(QPointF(*points[0]), largeurs[0], largeurs[0])
        p.setFillRule(Qt.FillRule.WindingFill)
        remplir(p, couleur)

    def botte(x, y, angle):
        """Botte à revers, pointe vers la droite."""
        with repere(x, y, 1, angle):
            remplir(
                trace(
                    (-1.8, -7.0),
                    (1.8, -7.0),
                    (1.5, -1.6),
                    (4.8, -1.0, 4.8, 0.5),
                    (-1.6, 0.5),
                ),
                degrade(-2, 0, 5, 0, "#6E3E2E", "#A8663E", "#7E4A32"),
            )
            remplir(
                trace((-2.9, -9.2), (2.9, -9.2), (2.2, -6.2), (-2.2, -6.2)),
                degrade(-3, 0, 3, 0, "#8E5236", "#D28E56"),
            )
            ligne(-1.8, 0.5, -0.3, 0.5, "#3E2226", 0.8)

    def francais(x, y, e):
        """Sur la pointe des pieds, un doigt sur les lèvres."""
        peau, rose, bleu, nuit = "#FFD2AE", "#E29A7E", "#2E6ED2", "#1E3E8E"
        with repere(x, y, e, 0, -1):
            halo(1, 0.4, 13, 1.4, "#2E5E3E", 200)
            ligne(8.6, -19.4, 18.4, -6.4, "#8E5E46", 1.2)  # mancheron
            # Jambes
            membre(
                [(-1.6, -16), (-5.0, -11.4), (-7.4, -7.0)], (3.0, 2.7, 2.0), "#A82E3E"
            )
            botte(-9.2, -0.6, 28)
            membre(
                [(1.2, -16), (6.4, -14.2), (6.0, -8.8)],
                (3.2, 3.0, 2.2),
                degrade(0, -18, 0, -8, "#F25E5E", "#C2384A"),
            )
            botte(6.4, -1.4, -6)
            # Cape, bouteille
            remplir(
                trace(
                    (-2.6, -28.6),
                    (-9.6, -23, -12.6, -13.4),
                    (-9.4, -14.2, -8.0, -12.6),
                    (-4.4, -14, -2.0, -13.4),
                ),
                degrade(-12, 0, 0, 0, "#A8203E", "#E2425E"),
            )
            # Pourpoint
            torse = trace(
                (-3.6, -28.4),
                (0, -30.0, 3.4, -28.0),
                (5.2, -23, 4.4, -18.6),
                (5.6, -15.4),
                (0, -13.4, -5.4, -15.4),
                (-4.2, -19),
                (-5.0, -24, -3.6, -28.4),
            )
            remplir(torse, degrade(-5, 0, 5, 0, nuit, bleu, "#5E9EF2"))
            trait(trace((1.4, -28), (2.6, -22, 1.8, -15), ferme=False), "#FFD25E", 0.6)
            for k in range(5):
                ovale(3.0, -26.4 + 2.2 * k, 0.36, 0.36, "#FFE9A2")
            remplir(
                trace(
                    (-4.4, -19.2),
                    (0, -17.4, 4.5, -19.0),
                    (4.7, -17.0),
                    (0, -15.4, -4.6, -17.2),
                ),
                "#FFFBF2",
            )
            with repere(-3.4, -15.0, 1, -24):  # vin à la ceinture
                remplir(
                    trace(
                        (-1.4, 1.0),
                        (-1.4, -4.4),
                        (-1.3, -5.8, -0.6, -6.4),
                        (-0.6, -9.2),
                        (0.6, -9.2),
                        (0.6, -6.4),
                        (1.3, -5.8, 1.4, -4.4),
                        (1.4, 1.0),
                    ),
                    degrade(-1.4, 0, 1.4, 0, "#1E4A3E", "#4E9E6E", "#1E4A3E"),
                )
                remplir(rect(-1.4, -3.8, 2.8, 2.8), "#FFF2D2")
                ovale(0, -2.4, 0.7, 0.8, "#8E1E4E")
                remplir(rect(-0.6, -10.0, 1.2, 1.4), "#D2A26E")
            # Bras qui pousse
            membre(
                [(0.6, -26.2), (3.0, -20.8), (8.6, -19.6)],
                (2.3, 1.9, 1.2),
                degrade(0, -27, 0, -19, "#4E8EEA", nuit),
            )
            ovale(8.0, -19.6, 1.5, 1.5, "#FFFFFF")
            ovale(9.4, -19.4, 1.3, 1.2, peau)
            # Chevelure, tête
            remplir(
                trace(
                    (-1.0, -37.6),
                    (-6.6, -37.4, -5.8, -31.0),
                    (-7.0, -28.6, -5.2, -26.2),
                    (-2.8, -26.6, -2.0, -28.4),
                    (0.6, -31),
                ),
                degrade(-6, 0, 0, 0, "#5E2E26", "#A2583A"),
            )
            remplir(
                trace(
                    (-3.4, -28.8),
                    (0.6, -30.6, 4.6, -28.4),
                    (4.4, -25.6, 1.4, -26.0),
                    (-2.0, -25.4, -3.4, -28.8),
                ),
                "#FFFFFF",
            )
            ovale(0.8, -33.2, 3.9, 4.0, degrade(-3, 0, 5, 0, rose, peau, "#FFE2C6"))
            remplir(trace((4.2, -34.6), (6.4, -33.0, 5.4, -32.2), (4.2, -32.0)), peau)
            ovale(2.7, -34.4, 0.86, 1.0, "#FFFFFF")
            ovale(3.0, -34.3, 0.5, 0.66, "#241626")
            courbe(1.7, -36.0, 2.8, -36.8, 3.9, -36.0, "#5E2E26", 0.5)
            courbe(4.6, -31.4, 2.8, -31.8, 1.0, -33.0, "#5E2E26", 0.7)
            remplir(trace((2.4, -29.8), (4.0, -30.0), (3.4, -27.6)), "#5E2E26")
            ovale(3.8, -30.6, 0.6, 0.44, "#C24E4E")
            ovale(1.6, -31.8, 0.9, 0.6, rgba("#F27E6E", 150))
            # Chapeau à panache
            remplir(
                trace(
                    (-2.8, -37.4), (-2.2, -41.6, 1.0, -41.2), (4.2, -41.4, 4.2, -37.2)
                ),
                degrade(-3, 0, 4, 0, "#3E2A3E", "#7E5A6E"),
            )
            remplir(
                trace(
                    (-7.4, -38.6),
                    (-3.0, -34.8, 1.0, -36.2),
                    (5.4, -36.0, 8.6, -39.4),
                    (8.0, -35.4, 3.0, -34.9),
                    (-4.0, -33.4, -7.4, -38.6),
                ),
                degrade(-7, 0, 8, 0, "#2E1E32", "#6E4A5E"),
            )
            trait(
                trace((-2.7, -37.6), (0.8, -36.6, 4.2, -37.6), ferme=False),
                "#FFD25E",
                0.8,
            )
            for k in range(9):
                plume(
                    -1.6 - 1.05 * k,
                    -39.6 - 0.9 * math.sin(k / 2.4) + 0.12 * k * k / 2,
                    205 - 13 * k,
                    4.6,
                    1.5,
                    "#FFFFFF" if k % 2 else "#FFE2E2",
                    None,
                )
            # Doigt sur les lèvres
            membre(
                [(2.6, -26.6), (7.6, -23.2), (6.2, -27.8)],
                (2.1, 1.7, 1.1),
                degrade(0, -29, 0, -23, "#5E9EF2", bleu),
            )
            ovale(6.2, -27.5, 1.4, 1.1, "#FFFFFF")
            ovale(5.8, -28.9, 1.35, 1.3, peau)
            ligne(5.4, -29.2, 4.9, -31.9, "#FFDCBE", 0.95)
            for a in (-24, 4, 32):  # « chut ! »
                t = math.radians(a)
                ligne(
                    8.6 + 1.2 * math.cos(t),
                    -32.6 + 1.2 * math.sin(t),
                    8.6 + 3.2 * math.cos(t),
                    -32.6 + 3.2 * math.sin(t),
                    "#FFFFFF",
                    0.6,
                )

    def hollandais(x, y, e):
        """Endormi contre le cocotier, chapeau sur les yeux."""
        peau, rose, orange, brique = "#FFCDAA", "#E2907A", "#FF9A2E", "#D2622E"
        with repere(x, y, e, 0, -1):
            halo(6, 0.6, 20, 1.8, "#9E6E3E", 210)
            # Jambes, sabots
            for pts, c in (
                ([(0.6, -4.0), (8.6, -5.0), (16.4, -2.4)], "#4E3A4E"),
                ([(0.6, -4.4), (8.0, -9.4), (14.4, -3.0)], "#6E526A"),
            ):
                membre(pts, (3.6, 3.0, 1.8), c)
            for px, py, a in ((19.4, -2.6, -44), (17.0, -2.6, -70)):
                with repere(px, py, 1.2, a):
                    ligne(-0.8, -3.6, -0.8, -0.8, "#FFFFFF", 2.5)
                    remplir(
                        trace(
                            (-2.2, 1.6),
                            (-2.8, 0, -2.2, -1.5),
                            (-0.6, -0.9, 0.8, -1.9),
                            (3.4, -2.6, 5.2, -4.0),
                            (5.8, -1.0, 4.0, 1.0),
                            (3.4, 1.6, 2.2, 1.6),
                            (1.8, 1.0, 0.6, 1.0),
                            (0.2, 1.7, -2.2, 1.6),
                        ),
                        degrade(0, -3, 0, 2, "#FFE88E", "#F2B24E", "#C2823A"),
                    )
                    courbe(-1.8, -1.3, -0.6, -0.5, 0.7, -1.5, "#A8662E", 0.4)
            # Pourpoint orange, bedaine
            ventre = trace(
                (-8.6, -16.8),
                (-4.4, -19.0, -1.0, -16.0),
                (5.0, -12.4, 4.4, -5.6),
                (3.6, -0.6, -1.4, 0),
                (-8.4, 0.4, -9.4, -5.0),
                (-10.4, -11, -8.6, -16.8),
            )
            remplir(ventre, degrade(-9, 0, 5, 0, brique, orange, "#FFC25E"))
            trait(
                trace((-2.6, -16.4), (4.2, -11.0, 2.4, -2.6), ferme=False), brique, 0.5
            )
            for px, py in ((-0.6, -14.6), (1.4, -12.2), (2.6, -9.2)):
                ovale(px, py, 0.5, 0.5, "#FFF2C2")
            # Bras posé, main sur le ventre
            membre(
                [(-6.4, -14.0), (-4.6, -7.4), (1.6, -8.0)],
                (2.5, 2.1, 1.3),
                degrade(0, -15, 0, -7, "#FFB24E", brique),
            )
            ovale(1.0, -8.0, 1.6, 1.7, "#FFFFFF")
            ovale(2.8, -8.0, 1.6, 1.3, peau)
            # Fraise, tête penchée
            with repere(-5.0, -18.4, 1, 10):
                for k in range(15):
                    a = math.tau * k / 15
                    ovale(
                        4.6 * math.cos(a),
                        1.4 * math.sin(a),
                        1.3,
                        1.0,
                        "#FFFFFF" if k % 2 else "#DCE2F2",
                    )
                ovale(0, 0, 4.4, 1.3, "#FFFFFF")
            ovale(-4.6, -22.8, 4.1, 4.2, degrade(-9, 0, 0, 0, rose, peau, "#FFE2C6"))
            remplir(
                trace(
                    (-8.6, -22.6),
                    (-9.0, -18.6, -4.6, -17.4),
                    (0.2, -17.6, -0.4, -21.6),
                    (-2.0, -20.2, -4.0, -21.2),
                    (-7.0, -20.4, -8.6, -22.6),
                ),
                degrade(-9, 0, 0, 0, "#C25E2E", "#FF9E4E"),
            )
            ovale(-2.2, -19.9, 1.1, 0.9, "#7E2A2E")
            remplir(
                trace((-1.2, -23.4), (1.8, -22.0, 0.4, -20.8), (-1.2, -20.8)), "#F29A82"
            )
            with repere(-4.4, -24.4, 1, 14):  # chapeau noir rabattu
                remplir(
                    trace((-4.4, 0), (-3.8, -6.0), (3.6, -6.0), (4.4, 0)),
                    degrade(-4, 0, 4, 0, "#2A2236", "#5E5270"),
                )
                ovale(0, 0, 7.6, 1.5, degrade(-7, 0, 7, 0, "#2A2236", "#5E5270"))
                remplir(
                    trace(
                        (-4.3, -0.6),
                        (0, 0.7, 4.3, -0.6),
                        (4.1, -2.4),
                        (0, -1.2, -4.1, -2.4),
                    ),
                    "#FF8E2E",
                )
                remplir(rect(-1.2, -2.0, 2.4, 1.9), "#FFE27E")
                remplir(rect(-0.6, -1.5, 1.2, 0.9), "#5E5270")

    def cruche(x, y, e, angle):
        """Cruchon de genièvre en grès."""
        with repere(x, y, e, angle):
            remplir(
                trace(
                    (-2.4, 0),
                    (-3.0, -4.6, -1.0, -6.6),
                    (-0.9, -8.0),
                    (0.9, -8.0),
                    (1.0, -6.6),
                    (3.0, -4.6, 2.4, 0),
                ),
                degrade(-3, 0, 3, 0, "#A8723E", "#E2B276", "#8E5A3A"),
            )
            courbe(1.0, -7.4, 3.6, -7.0, 2.5, -4.6, "#8E5A3A", 0.6)
            remplir(rect(-1.2, -8.8, 2.4, 1.1), "#7E4A32")
            ovale(0, -3.0, 1.5, 1.5, "#FFF2D2")
            remplir(etoile(0, -3.0, 1.1, 0.4, 5, 0), "#2E5E9E")

    def sommeil():
        for x, y, h in ((74.6, 67.0, 2.4), (72.0, 60.0, 3.2), (72.4, 51.0, 4.2)):
            for c, ep in (("#FFFFFF", 0.22 * h + 0.9), ("#2E4E8E", 0.2 * h + 0.1)):
                trait(
                    trace((x, y - h), (x + h, y - h), (x, y), (x + h, y), ferme=False),
                    c,
                    ep,
                )

    def sucrier(x, y, e):
        """Sucrier à ventre jaune, posé sur le chapeau."""
        with repere(x, y, e, 0, -1):
            remplir(
                trace((-2.2, -2.6), (-6.4, -1.4), (-6.0, -0.4), (-1.6, -1.2)), "#2E2A3A"
            )
            for d in (-0.4, 0.8):
                ligne(d, -0.8, d + 0.1, 0.4, "#3E3440", 0.4)
            remplir(
                trace(
                    (-2.8, -3.0),
                    (-1.6, -6.2, 1.0, -5.8),
                    (3.0, -3.4, 1.4, -1.0),
                    (-0.8, 0.2, -2.8, -3.0),
                ),
                degrade(-2, -6, 2, 0, "#FFE23E", "#FFC21E"),
            )
            remplir(
                trace((-0.4, -5.6), (-3.8, -5.0, -4.6, -1.2), (-1.8, -1.6, -0.2, -3.2)),
                "#3E3A4A",
            )
            ligne(-2.8, -2.6, -1.8, -3.2, "#FFFFFF", 0.5)
            ovale(1.2, -6.4, 2.0, 1.9, "#2E2A3A")
            trait(
                trace((-0.4, -7.2), (1.2, -8.0, 2.8, -7.1), ferme=False),
                "#FFFFFF",
                0.56,
            )
            ovale(1.8, -6.5, 0.4, 0.4, "#FFFFFF")
            ovale(1.9, -6.5, 0.26, 0.26, "#0E0A14")
            remplir(
                trace((2.6, -6.8), (4.6, -6.4, 5.2, -4.8), (3.8, -5.4, 2.6, -5.4)),
                "#1E1A26",
            )

    def hibiscus():
        alea = random.Random(5)
        for x, y, r, c in (
            (3.0, 86.0, 4.4, "#F2304E"),
            (9.4, 90.0, 3.6, "#FF7E3E"),
            (0.6, 78.0, 3.2, "#FF9EB2"),
        ):
            for k in range(6):
                feuille(
                    x,
                    y,
                    60 * k + alea.uniform(-14, 14),
                    1.75 * r,
                    0.6 * r,
                    alea.choice(("#2E8E4E", "#1E7646", "#4EAE5E")),
                    "#A2E28E",
                )
        for x, y, r, c in (
            (3.0, 86.0, 4.4, "#F2304E"),
            (9.4, 90.0, 3.6, "#FF7E3E"),
            (0.6, 78.0, 3.2, "#FF9EB2"),
        ):
            corolle(x, y, r, 5, 18, mix(c, "#FFFFFF", 0.1), "#8E1438", 0.72)
            ligne(x, y, x + 0.7 * r, y - 0.75 * r, "#FFE28E", 0.14 * r)
            for k in range(6):
                t = 0.45 + 0.11 * k
                ovale(
                    x + 0.7 * r * t + 0.1 * r * (-1) ** k,
                    y - 0.75 * r * t,
                    0.07 * r,
                    0.07 * r,
                    "#FFC21E",
                )

    # 1.4 -- Frise et drapeau --------------------------------------------------

    def frise():
        """Madras ensoleillé."""
        remplir(rect(-1, 92.9, 102, 8), "#F28E1E")
        for k in range(11):
            x = 10 * k
            remplir(rect(x - 2.4, 92.9, 4.8, 8), rgba("#FFD23E", 230))
            for d, l, c in (
                (-3.5, 0.6, "#D22E3E"),
                (3.0, 0.6, "#D22E3E"),
                (-0.5, 1.0, "#1E5EA2"),
                (4.6, 0.8, "#FFFFFF"),
            ):
                remplir(rect(x + d, 92.9, l, 8), rgba(c, 215))
        remplir(rect(-1, 95.0, 102, 3.0), rgba("#1E7EB2", 120))
        for y, h, c in (
            (94.1, 0.4, "#D22E3E"),
            (96.2, 0.6, "#FFF2B2"),
            (98.5, 0.4, "#D22E3E"),
        ):
            remplir(rect(-1, y, 102, h), rgba(c, 200))
        if detail:
            for k in range(200):
                ligne(0.5 * k, 92.9, 0.5 * k, 100, rgba("#6E2E0E", 36), 0.14)
        ligne(-1, 92.9, 101, 92.9, "#FFFFFF", 0.5)

    def drapeau():
        """L'île n'a pas de drapeau local officiel : le tricolore seul."""
        l, h = 18.9, 12.6
        with cadre_drapeau(l, h):
            for k, c in enumerate(("#002654", "#FFFFFF", "#CE1126")):
                painter.fillRect(QRectF(k * l / 3, 0, l / 3, h), QColor(c))

    # 1.5 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        baie()
        morne()
        bourg()
        pre()
        borne(62.4, 77.4)
        palmier(
            91.0,
            88.0,
            83.0,
            31.0,
            1.9,
            7,
            ("#1E7E4E", "#3EA25A", "#A2D26E"),
            jour="#FFE9A2",
        )
        francais(39.4, 87.0, 0.98)
        machine(20.0, 90.4)
        hollandais(80.4, 90.0, 0.98)
        cruche(93.6, 91.6, 0.9, 6)
        sucrier(83.8, 60.4, 0.86)
        sommeil()
        hibiscus()
        assombrir_bords("#6E3E2E", 60)
        frise()
        drapeau()
    finally:
        painter.restore()
