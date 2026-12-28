################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.224 – Suriname                                                           #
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


def draw_suriname_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    Dimanche matin à Paramaribo, ville de bois classée à l'UNESCO : une mosquée et une
    synagogue y voisinent paisiblement, près d'une cathédrale tout en bois. Une dame en
    koto et foulard angisa empesé tient un bouquet de fajalobi, la fleur nationale ; une
    pirogue de Marrons descend le fleuve ; un twatwa s'entraîne aux concours de chant du
    dimanche. Au premier plan, la dendrobate bleue des forêts de Sipaliwini ; la frise
    reprend les entrelacs peints du tembe.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (45.0, 16.0)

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

    def zigzag(x0, y0, x1, y1, n, ecart, alea):
        """Ligne brisée irrégulière d'un point à un autre."""
        d = math.hypot(x1 - x0, y1 - y0) or 1
        nx, ny = -(y1 - y0) / d, (x1 - x0) / d
        pts = [(x0, y0)]
        for i in range(1, n):
            t, k = i / n + alea.uniform(-0.3, 0.3) / n, alea.uniform(-ecart, ecart)
            pts.append((x0 + (x1 - x0) * t + nx * k, y0 + (y1 - y0) * t + ny * k))
        return pts + [(x1, y1)]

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

    def branche(points, largeurs, sombre, moyen, clair, graine=1):
        """Branche ou tronc, éclairé d'un côté, avec quelques fibres."""
        axe = lisser(points, 9)
        remplir(ruban(axe, largeurs), sombre)
        remplir(ruban(axe, largeurs, 0.0, 1), moyen)
        remplir(ruban(axe, largeurs, 0.5, 0.95), clair)
        if not detail:
            return
        alea = random.Random(graine)
        fibres = QPainterPath()
        for _ in range(nombre(10 + 1.5 * len(axe))):
            i = alea.randint(0, len(axe) - 4)
            x, y = axe[i]
            xb, yb = axe[min(len(axe) - 1, i + alea.randint(3, 8))]
            d = alea.uniform(-0.7, 0.7) * min(largeurs[0], largeurs[-1])
            fibres.moveTo(x + d, y + d)
            fibres.lineTo(xb + d, yb + d)
        trait(fibres, rgba(sombre, 130), 0.14)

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

    def rocher(x, y, rx, ry, clair, moyen, sombre, alea):
        """Bloc de pierre : arêtes irrégulières, facettes, fissures et grain."""
        n = 11
        pts = []
        for i in range(n):
            a = i * 2 * math.pi / n + alea.uniform(-0.16, 0.16)
            k = alea.uniform(0.86, 1.08)
            pts.append(
                (
                    x + rx * k * math.cos(a),
                    y
                    + ry * k * (math.sin(a) if math.sin(a) < 0 else 0.8 * math.sin(a)),
                )
            )
        bloc = trace(*pts)
        ux = vers_soleil(x, y)[0]
        remplir(
            bloc,
            degrade(
                x + ux * rx,
                y - ry,
                x - ux * rx * 0.6,
                y + ry * 0.8,
                moyen,
                mix(moyen, sombre, 0.55),
                sombre,
            ),
        )
        with decoupe(bloc):
            cx, cy = x + rx * 0.12 * ux, y - ry * 0.12
            for i in range(n):
                (xa, ya), (xb, yb) = pts[i], pts[(i + 1) % n]
                v = ((xa + xb) / 2 - x) / rx * ux - ((ya + yb) / 2 - y) / ry * 0.9
                if v > 0.35:
                    remplir(
                        trace(
                            (xa, ya),
                            (xb, yb),
                            (cx + (xb - cx) * 0.42, cy + (yb - cy) * 0.42),
                            (cx + (xa - cx) * 0.5, cy + (ya - cy) * 0.5),
                        ),
                        rgba(
                            clair, 130 + 90 * min(1, v - 0.35) + alea.uniform(-25, 25)
                        ),
                    )
                elif v < -0.4:
                    remplir(trace((xa, ya), (xb, yb), (cx, cy)), rgba(sombre, 80))
            for _ in range(nombre(rx * ry * 1.6)):
                ovale(
                    x + alea.uniform(-rx, rx),
                    y + alea.uniform(-ry, ry),
                    alea.uniform(0.06, 0.2),
                    alea.uniform(0.05, 0.13),
                    rgba(alea.choice((clair, sombre)), 120),
                )
            for _ in range(2):
                i = alea.randrange(n)
                trait(
                    trace(
                        *zigzag(
                            *pts[i],
                            x + alea.uniform(-0.4, 0.4) * rx,
                            y + alea.uniform(-0.2, 0.5) * ry,
                            5,
                            0.08 * rx,
                            alea
                        ),
                        ferme=False
                    ),
                    rgba(sombre, 190),
                    0.12,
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

    # 1.2 -- Ciel et palmiers royaux -------------------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 62),
            degrade(0, 0, 0, 56, "#1484C8", "#3EB6D6", "#A2E6D6", "#FFF0B2", "#FFCE8E"),
        )
        halo(*SOLEIL, 48, 38, "#FFF2B2", 235)
        rayons(*SOLEIL, 30, 125, "#FFFFFF", 52)
        ovale(*SOLEIL, 5.2, 5.2, "#FFFEEC")
        alea = random.Random(224)
        for x, y, l, h in (
            (32.0, 25.6, 8.0, 3.4),
            (60.4, 9.4, 8.0, 3.0),
            (6.0, 27.0, 9.0, 4.0),
            (97.0, 32.0, 9.0, 4.2),
        ):
            nuage(x, y, l, h, "#FFFFFF", "#FFEBCE", "#9ECFE0", alea, 26)
        volee(((52, 25, 0.6), (55.4, 23.4, 0.5), (57.6, 25.8, 0.45)), "#2E6E8E")

    def palmeraie():
        alea = random.Random(3)
        for x in range(-2, 104, 6):
            feuillu(
                x + alea.uniform(-1, 1),
                52.6,
                4.6,
                alea.uniform(3.4, 5.4),
                "#1E6A52",
                "#3E9E56",
                "#A2D662",
                alea,
                0.8,
            )
        for x, hy, e in (
            (29.4, 32.4, 0.62),
            (58.0, 29.6, 0.7),
            (80.4, 31.0, 0.66),
            (88.0, 28.4, 0.72),
        ):
            palmier(
                x,
                54,
                x + 0.5,
                hy,
                e,
                int(10 * x),
                ("#1E6E4E", "#3E9E52", "#6EC256"),
                ("#8E8276", "#E2D6C2"),
                noix=None,
            )

    # 1.3 -- Mosquée, synagogue et cathédrale ----------------------------------

    def fenetre(x, y, l, h, vitre="#3E4E6E", cadre="#FFFFFF"):
        """Baie cintrée à petits bois."""
        baie = trace(
            (x - l / 2, y),
            (x - l / 2, y - 0.62 * h),
            (x - l / 2, y - h, x, y - h),
            (x + l / 2, y - h, x + l / 2, y - 0.62 * h),
            (x + l / 2, y),
        )
        remplir(baie, vitre)
        trait(baie, cadre, 0.13 * l)
        ligne(x, y, x, y - 0.9 * h, cadre, 0.09 * l)
        ligne(x - l / 2, y - 0.45 * h, x + l / 2, y - 0.45 * h, cadre, 0.09 * l)

    def mosquee(x, y, e):
        creme, ombre, bronze = "#FFF6E2", "#D2BEB2", "#5E4A4E"
        with repere(x, y, e):

            def minaret(px, haut, w):
                remplir(
                    rect(px - w, -haut, 2 * w, haut),
                    degrade(px - w, 0, px + w, 0, "#FFFFFF", creme, ombre),
                )
                for h in (0.52, 0.78):
                    remplir(
                        trace(
                            (px - 1.9 * w, -haut * h - 0.7),
                            (px + 1.9 * w, -haut * h - 0.7),
                            (px + 1.2 * w, -haut * h + 0.4),
                            (px - 1.2 * w, -haut * h + 0.4),
                        ),
                        degrade(px - 2 * w, 0, px + 2 * w, 0, "#FFFFFF", ombre),
                    )
                    ligne(
                        px - 1.8 * w,
                        -haut * h - 1.3,
                        px + 1.8 * w,
                        -haut * h - 1.3,
                        "#C8A27E",
                        0.18,
                    )
                remplir(
                    trace(
                        (px - 1.2 * w, -haut),
                        (px - 1.9 * w, -haut - 1.4 * w, px, -haut - 3.4 * w),
                        (px + 1.9 * w, -haut - 1.4 * w, px + 1.2 * w, -haut),
                    ),
                    degrade(px - w, 0, px + w, 0, "#FFB25E", "#D8702E"),
                )
                ligne(px, -haut - 3.2 * w, px, -haut - 4.6 * w, "#8E6A3E", 0.2)

            for px in (-6.0, 6.0):
                minaret(px, 15.6, 0.62)
            remplir(rect(-3.4, -11.0, 6.8, 2.6), degrade(-3, 0, 3, 0, "#FFFFFF", ombre))
            dome = trace(
                (-3.6, -10.8),
                (-5.0, -14.0, -2.6, -16.2),
                (-1.0, -17.4, 0, -18.4),
                (1.0, -17.4, 2.6, -16.2),
                (5.0, -14.0, 3.6, -10.8),
            )
            remplir(dome, degrade(-4, 0, 4, 0, "#A8867E", bronze, "#3E3040"))
            for k in range(-3, 4):
                courbe(
                    0, -18.2, 1.5 * k, -15.4, 1.1 * k, -10.9, rgba("#E2C2A2", 120), 0.14
                )
            ligne(0, -18.2, 0, -19.8, "#E2A83E", 0.24)
            croissant(0, -20.4, 0.8, 0.0, -0.36, 0.66, "#F2B83E")
            remplir(
                rect(-7.4, -8.8, 14.8, 8.8),
                degrade(0, -9, 0, 0, "#FFFFFF", creme, ombre),
            )
            ligne(-7.6, -8.8, 7.6, -8.8, "#D8B28E", 0.5)
            for k in range(6):
                fenetre(-5.9 + 2.36 * k, -4.7, 1.5, 3.2, "#6E5E72", "#FFFFFF")
                fenetre(-5.9 + 2.36 * k, -0.2, 1.5, 3.4, "#4E3E52", "#FFFFFF")
            ligne(-7.6, -4.3, 7.6, -4.3, "#D8B28E", 0.36)
            for px in (-8.4, 8.4):
                minaret(px, 20.4, 0.86)

    def synagogue(x, y, e):
        with repere(x, y, e):
            remplir(
                trace((-10.4, -9.0), (-6.4, -14.4), (6.4, -14.4), (10.4, -9.0)),
                degrade(-10, 0, 10, 0, "#A2AEBE", "#8290A6", "#5E6A86"),
            )
            for k in range(4):
                ligne(
                    -9.7 + 1.0 * k,
                    -9.9 - 1.24 * k,
                    9.7 - 1.0 * k,
                    -9.9 - 1.24 * k,
                    rgba("#4E5A76", 130),
                    0.16,
                )
            remplir(
                rect(-9.6, -9.0, 19.2, 9.0),
                degrade(-9, 0, 9, 0, "#FFFFFF", "#F6F2EE", "#D2CEDC"),
            )
            for k in range(8):
                ligne(
                    -9.6, -1.0 - 1.0 * k, 9.6, -1.0 - 1.0 * k, rgba("#A8A6BE", 90), 0.12
                )
            for px in (-8.2, -6.0, 6.0, 8.2):
                fenetre(px, -4.9, 1.3, 2.9)
                fenetre(px, -0.7, 1.3, 2.6)
            remplir(rect(-4.4, -8.6, 8.8, 8.6), "#C8C4D6")
            for px in (-2.2, 0, 2.2):
                fenetre(px, -4.9, 1.2, 2.7)
            remplir(rect(-0.9, -3.6, 1.8, 3.6), "#4E3A4A")
            for px in (-3.9, -1.35, 1.35, 3.9):
                remplir(
                    rect(px - 0.42, -8.8, 0.84, 8.8),
                    degrade(
                        px - 0.42, 0, px + 0.42, 0, "#FFFFFF", "#FFFFFF", "#B2AEC6"
                    ),
                )
                remplir(rect(px - 0.62, -9.1, 1.24, 0.5), "#FFFFFF")
            remplir(trace((-5.2, -9.0), (0, -12.4), (5.2, -9.0)), "#FFFFFF")
            remplir(trace((-3.7, -9.4), (0, -11.8), (3.7, -9.4)), "#DCD8E8")
            ovale(0, -10.3, 0.85, 0.85, "#3E4E6E")
            remplir(etoile(0, -10.3, 0.72, 0.577, 6), "#FFFFFF")
            remplir(rect(-10.0, -0.4, 20.0, 0.8), "#B25E4A")

    def cathedrale(x, y, e):
        """Basilique Saint-Pierre-et-Saint-Paul, entièrement en cèdre."""
        jaune, clair, ombre, bleu, nuit = (
            "#FFDE8A",
            "#FFF2BE",
            "#D8A65E",
            "#6E86A6",
            "#3A4A6A",
        )
        with repere(x, y, e):
            nef = trace((-6.4, 0), (-6.4, -16.0), (0, -22.6), (6.4, -16.0), (6.4, 0))
            remplir(nef, degrade(-6, 0, 6, 0, clair, jaune, ombre))
            with decoupe(nef):
                for k in range(24):
                    ligne(-6.4, -0.9 * k, 6.4, -0.9 * k, rgba("#B2823E", 80), 0.1)
            trait(
                trace((-6.6, -16.0), (0, -22.8), (6.6, -16.0), ferme=False), bleu, 0.6
            )
            for px, h in ((-1.5, 1.6), (0, 2.3), (1.5, 1.6)):
                fenetre(px, -17.4, 0.9, h, nuit, clair)
            ovale(0, -12.2, 2.9, 2.9, bleu)
            ovale(0, -12.2, 2.45, 2.45, "#FFF6DA")
            for k in range(12):
                a = math.radians(30 * k)
                ovale(
                    1.7 * math.cos(a), -12.2 + 1.7 * math.sin(a), 0.42, 0.42, "#3E6EA2"
                )
            ovale(0, -12.2, 0.9, 0.9, "#3E6EA2")
            ovale(0, -12.2, 0.42, 0.42, "#FFDE8A")
            ligne(-6.4, -8.3, 6.4, -8.3, bleu, 0.44)
            for k in range(8):  # galerie
                fenetre(-5.2 + 1.49 * k, -6.4, 0.8, 1.4, nuit, clair)
            remplir(
                trace((-4.8, 0), (-4.8, -5.0), (0, -7.0), (4.8, -5.0), (4.8, 0)), clair
            )
            trait(trace((-5.0, -4.9), (0, -7.1), (5.0, -4.9), ferme=False), bleu, 0.4)
            for px, l, h in ((-3.2, 2.0, 3.9), (0, 2.5, 5.0), (3.2, 2.0, 3.9)):
                fenetre(px, 0, l, h, "#7E2E32" if px == 0 else nuit, bleu)
            for s in (-1, 1):
                cx = 8.9 * s
                remplir(
                    rect(cx - 2.8, -27.0, 5.6, 27.0),
                    degrade(cx - 2.8, 0, cx + 2.8, 0, clair, jaune, ombre),
                )
                for k in range(29):
                    ligne(
                        cx - 2.8, -0.9 * k, cx + 2.8, -0.9 * k, rgba("#B2823E", 80), 0.1
                    )
                for px in (cx - 2.7, cx + 2.7):
                    remplir(rect(px - 0.32, -27.4, 0.64, 27.4), bleu)
                for h in (-8.4, -15.0, -21.0, -27.2):
                    remplir(rect(cx - 3.2, h - 0.35, 6.4, 0.7), bleu)
                fenetre(cx, -1.4, 2.4, 5.6, nuit, clair)
                for base, haut in ((-9.4, 4.6), (-15.9, 4.0), (-22.0, 4.2)):
                    for d in (-1.1, 1.1):
                        fenetre(cx + d, base, 1.4, haut, nuit, clair)
                for px in (cx - 2.7, cx, cx + 2.7):  # pinacles
                    remplir(
                        trace((px - 0.5, -27.4), (px, -30.0), (px + 0.5, -27.4)), bleu
                    )
                remplir(
                    trace((cx - 2.1, -27.4), (cx, -39.0), (cx + 2.1, -27.4)),
                    degrade(cx - 2, 0, cx + 2, 0, "#E8EEF6", "#A8B8CC", "#5E7290"),
                )
                ligne(cx, -28, cx, -38.4, rgba("#5E7290", 150), 0.16)
                ligne(cx, -38.6, cx, -41.2, "#E2A83E", 0.3)
                ligne(cx - 0.8, -40.2, cx + 0.8, -40.2, "#E2A83E", 0.3)

    def maison(x, y, l, h, toit, volet, lucarne=True):
        """Maison coloniale : socle de brique, bardage blanc, galerie et volets."""
        remplir(
            trace(
                (x - 0.6, y - h),
                (x + 0.14 * l, y - 1.42 * h),
                (x + 0.86 * l, y - 1.42 * h),
                (x + l + 0.6, y - h),
            ),
            degrade(0, y - 1.4 * h, 0, y - h, mix(toit, "#FFD2A2", 0.3), toit),
        )
        if lucarne:
            cx = x + l / 2
            remplir(
                trace(
                    (cx - 1.7, y - h),
                    (cx - 1.7, y - 1.26 * h),
                    (cx, y - 1.52 * h),
                    (cx + 1.7, y - 1.26 * h),
                    (cx + 1.7, y - h),
                ),
                "#FFFFFF",
            )
            trait(
                trace(
                    (cx - 2.0, y - 1.22 * h),
                    (cx, y - 1.54 * h),
                    (cx + 2.0, y - 1.22 * h),
                    ferme=False,
                ),
                toit,
                0.5,
            )
            fenetre(cx, y - 1.06 * h, 1.2, 1.9, volet, "#FFFFFF")
        remplir(
            rect(x, y - h, l, h),
            degrade(x, 0, x + l, 0, "#FFFFFF", "#FFF8EC", "#DCD6E2"),
        )
        for k in range(1, int(h / 0.8)):
            ligne(x, y - 0.8 * k, x + l, y - 0.8 * k, rgba("#A8A2BE", 80), 0.1)
        remplir(rect(x, y - 0.16 * h, l, 0.16 * h), "#B2523E")
        n = max(2, int(l / 3.0))
        for i in range(n):
            cx = x + l * (i + 0.5) / n
            for base in (0.2, 0.62):
                hf = 0.26 * h
                remplir(rect(cx - 0.55, y - base * h - hf, 1.1, hf), "#3E3A4E")
                for s in (-1, 1):
                    remplir(
                        rect(
                            cx + (0.6 if s > 0 else -1.15), y - base * h - hf, 0.55, hf
                        ),
                        volet,
                    )
        remplir(rect(x - 0.4, y - 0.57 * h, l + 0.8, 0.34), "#D8CEDA")
        for i in range(n + 1):
            px = x + 0.1 + (l - 0.2) * i / n
            ligne(px, y - 0.98 * h, px, y - 0.1 * h, "#FFFFFF", 0.34)
        ligne(x, y - 0.68 * h, x + l, y - 0.68 * h, "#FFFFFF", 0.24)

    def front_de_fleuve():
        maison(-1.0, 56.4, 12.0, 12.6, "#8E3E3A", "#1E7E5E")
        maison(12.4, 56.4, 9.0, 10.4, "#5E5A72", "#2E6EA2")
        maison(20.6, 56.4, 7.0, 12.0, "#8E3E3A", "#1E7E5E")
        mosquee(36.0, 56.4, 0.9)
        synagogue(52.4, 56.4, 0.82)
        cathedrale(70.6, 56.6, 0.94)
        maison(83.0, 56.4, 11.0, 11.4, "#8E3E3A", "#1E7E5E")
        maison(95.0, 56.4, 9.0, 13.0, "#5E5A72", "#C8622E")
        remplir(
            rect(-1, 56.2, 102, 1.6), degrade(0, 56, 0, 58, "#E2B28E", "#A2624E")
        )  # quai
        alea = random.Random(17)
        for x in (30.0, 44.2, 81.8):
            feuillu(x, 55.4, 1.7, 1.5, "#1E6A4E", "#4EAE52", "#C2E86E", alea, 0.5)
        for x, haut, bas in (
            (26.6, "#E2384E", "#2E3A6E"),
            (42.8, "#FFFFFF", "#3E3A4E"),
            (48.6, "#FFC23E", "#5E2E5E"),
            (63.0, "#3EB2A2", "#2E3A6E"),
            (66.0, "#F2508E", "#FFFFFF"),
        ):
            passant(x, 57.0, 0.72, haut, bas, "#7E4E36", "#1E1218")

    # 1.4 -- Fleuve et pirogue -------------------------------------------------

    def fleuve():
        alea = random.Random(9)
        remplir(
            rect(-1, 57.6, 102, 30),
            degrade(0, 57, 0, 82, "#F2DC9E", "#9ECEA6", "#3E9E96", "#1E6E7E"),
        )
        for x, l, c in (
            (5, 10, "#FFFFFF"),
            (17, 8, "#FFFFFF"),
            (37, 12, "#FFF6E2"),
            (52.4, 15, "#FFFFFF"),
            (70.6, 16, "#FFDE8A"),
            (90, 9, "#FFFFFF"),
        ):  # reflets
            for k in range(9):
                w = l * (0.5 - 0.03 * k) * alea.uniform(0.6, 1)
                ligne(
                    x - w,
                    58.6 + 0.95 * k,
                    x + w,
                    58.6 + 0.95 * k,
                    rgba(c, 120 - 11 * k),
                    0.4,
                )
        reflets(45, 58, 80, ("#FFF9D2", "#FFFFFF", "#FFE28E"), alea, 110, 1.2)
        vagues(58, 84, ("#FFFFFF", "#1E7E86", "#FFF2BE"), alea, 190)

    def pagayeur(x, y, e, haut, bas, coiffe, sens=1):
        peau, ombre = "#7E4A32", "#4E2A22"
        with repere(x, y, e, 0, sens):
            remplir(
                trace(
                    (-2.0, 0.4),
                    (-2.4, -2.4, -0.6, -2.8),
                    (2.4, -2.8, 3.4, -0.8),
                    (3.2, 0.6),
                ),
                bas,
            )
            remplir(
                trace(
                    (-1.7, -2.0),
                    (-2.1, -5.4, -1.0, -6.4),
                    (0.6, -7.0, 1.7, -6.0),
                    (2.0, -4.0, 1.5, -2.0),
                ),
                haut,
            )
            ovale(0.7, -8.3, 1.3, 1.5, peau)
            remplir(
                trace(
                    (-0.7, -8.4),
                    (-0.8, -10.4, 0.8, -10.3),
                    (2.2, -10.2, 2.0, -8.9),
                    (0.8, -9.5, -0.7, -8.4),
                ),
                coiffe,
            )
            ligne(2.5, -8.0, 6.4, 1.8, "#C88E52", 0.46)
            remplir(trace((5.7, 0.8), (7.2, 0.4), (8.4, 4.0), (6.8, 4.6)), "#E2A83E")
            trait(trace((1.3, -5.6), (3.2, -5.4), (3.0, -7.0), ferme=False), ombre, 0.8)
            trait(trace((0.6, -5.2), (2.6, -3.0), (4.2, -3.6), ferme=False), peau, 0.85)

    def pirogue(x, y, e):
        """Korjaal des Marrons, à la proue relevée et peinte de tembe."""
        with repere(x, y, e):
            halo(0, 2.4, 22, 1.6, "#0E3E4E", 190)
            for px, haut, bas, c in (
                (-9.6, "#F2B22E", "#C8283E", "#2E6EC2"),
                (-3.0, "#E2384E", "#2E7E6E", "#FFD23E"),
                (4.0, "#2E8EC2", "#F2A22E", "#E2384E"),
            ):
                pagayeur(px, 0.6, 1.0, haut, bas, c)
            for px in (9.4, 11.6):  # régime de bananes et ballots
                ovale(px, -0.6, 1.5, 1.2, ("#C89E6E", "#8EBE3E")[px > 10])
            coque = trace(
                (-21.0, -3.6),
                (-16.4, -0.4, -10, -0.2),
                (4, 0.0),
                (12, -0.2, 18.4, -4.0),
                (21.6, -6.4),
                (19.8, 0.6, 12.4, 2.6),
                (0, 3.6, -11.6, 2.6),
                (-18.0, 1.4, -21.0, -3.6),
            )
            remplir(coque, degrade(0, -4, 0, 3, "#B2683E", "#7E3E2E", "#4E2228"))
            with decoupe(coque):
                for px, c in (
                    (14.4, "#FFD23E"),
                    (15.8, "#C8283E"),
                    (17.2, "#FFFFFF"),
                    (18.6, "#2E6EC2"),
                    (20.0, "#FFD23E"),
                ):
                    ligne(px, -7, px - 2.0, 3, c, 0.8)
                for k in range(12):
                    px = -15 + 2.5 * k
                    remplir(
                        trace((px - 0.9, 1.0), (px, 0.2), (px + 0.9, 1.0), (px, 1.8)),
                        ("#FFD23E", "#FFFFFF", "#E2384E")[k % 3],
                    )
            trait(
                trace(
                    (-21.0, -3.6),
                    (-16.4, -0.4, -10, -0.2),
                    (4, 0.0),
                    (12, -0.2, 18.4, -4.0),
                    (21.6, -6.4),
                    ferme=False,
                ),
                "#E2A86E",
                0.44,
            )
            for k in range(4):
                courbe(
                    -18 + 8 * k,
                    3.6 + 0.4 * (k % 2),
                    -13 + 8 * k,
                    4.6,
                    -9 + 8 * k,
                    3.4,
                    rgba("#FFFFFF", 190),
                    0.3,
                )

    # 1.5 -- Twatwa en cage ----------------------------------------------------

    def branche_au_twatwa():
        alea = random.Random(30)
        branche(
            [(104, 3.4), (96, 5.6), (88, 4.2), (79, 6.4), (73, 5.2)],
            (1.8, 1.3, 0.9, 0.4),
            "#4E3232",
            "#8E624A",
            "#D2A272",
        )
        for x, y, a in (
            (74, 5.0, 170),
            (78, 6.4, 130),
            (80, 5.6, -130),
            (84, 5.0, 100),
            (87, 4.4, -110),
            (92, 5.0, 60),
            (95, 5.6, -70),
            (98, 5.0, 110),
            (76, 5.6, -150),
            (90, 4.6, -40),
        ):
            feuille(
                x,
                y,
                a + alea.uniform(-10, 10),
                alea.uniform(5.4, 7.4),
                1.7,
                alea.choice(("#1E7E4E", "#3EA652", "#6EC25A")),
                "#D2F2A2",
            )
        x, y, e = 90.4, 26.0, 0.94
        ligne(x, 4.6, x, 11.6, "#5E3E32", 0.3)
        with repere(x, y, e):
            bois, clair = "#A8622E", "#F2C27E"
            remplir(rect(-5.8, -13.4, 11.6, 13.0), rgba("#FFF6D2", 90))
            for px in range(-5, 6):  # barreaux du fond
                ligne(1.05 * px, -13.4, 1.05 * px, -0.6, rgba("#7E4E36", 90), 0.12)
            ligne(-5.4, -3.6, 5.4, -3.6, bois, 0.6)  # perchoir
            # Twatwa mâle : noir, gros bec clair
            for d in (-0.4, 0.8):
                ligne(d, -4.4, d + 0.1, -3.4, "#6E5E62", 0.34)
            remplir(
                trace((1.6, -6.0), (4.4, -4.0, 5.0, -1.8), (3.6, -2.2), (0.6, -4.4)),
                "#0E0C16",
            )
            corps = trace(
                (-3.0, -8.4),
                (-2.6, -11.2, -0.4, -11.0),
                (1.6, -10.8, 1.6, -8.6),
                (3.0, -7.0, 2.6, -5.2),
                (1.4, -3.4, -0.8, -3.9),
                (-3.0, -4.8, -2.8, -7.0),
            )
            remplir(corps, degrade(-3, -10, 3, -4, "#4A4668", "#1E1A2A", "#0E0C16"))
            remplir(
                trace(
                    (-2.2, -10.3), (-4.4, -10.0, -5.0, -8.2), (-3.6, -7.4, -2.4, -7.6)
                ),
                degrade(0, -10, 0, -7.4, "#FFFFFF", "#F2E2C2", "#C2A886"),
            )
            courbe(-4.9, -8.3, -3.6, -8.9, -2.3, -8.8, "#6E5642", 0.16)
            ovale(-1.3, -9.5, 0.44, 0.44, "#FFFFFF")
            ovale(-1.36, -9.5, 0.28, 0.28, "#0E0C16")
            remplir(
                trace((0.0, -7.6), (2.6, -7.6, 3.2, -4.4), (1.2, -4.6, 0.0, -7.6)),
                "#38344E",
            )
            ovale(0.9, -6.4, 0.34, 0.6, "#FFFFFF")
            for px in range(-5, 6):
                ligne(1.05 * px, -13.4, 1.05 * px, -0.6, clair, 0.17)
            for h in (-13.4, -0.6):
                remplir(
                    rect(-6.0, h - 0.4, 12.0, 0.8),
                    degrade(-6, 0, 6, 0, clair, bois, "#6E3A26"),
                )
            for s in (-1, 1):
                remplir(
                    rect(5.6 * s - 0.4, -13.8, 0.8, 13.8),
                    degrade(5.6 * s - 0.4, 0, 5.6 * s + 0.4, 0, clair, bois),
                )
            remplir(
                trace((-6.6, -13.4), (-3.6, -16.6), (3.6, -16.6), (6.6, -13.4)),
                degrade(-6, 0, 6, 0, "#F2508E", "#E2384E", "#8E1E3E"),
            )
            ligne(-5.4, -14.6, 5.4, -14.6, "#FFD25E", 0.4)
        for px, py, k in (
            (82.0, 13.0, 1.0),
            (79.0, 9.8, 0.75),
            (76.0, 12.6, 0.6),
        ):  # notes
            with repere(px, py, k, -8):
                ovale(-0.7, 1.4, 0.8, 0.6, "#C8283E")
                ligne(0.0, 1.3, 0.0, -2.0, "#C8283E", 0.3)
                courbe(0.0, -2.0, 1.6, -1.6, 1.2, 0.0, "#C8283E", 0.42)

    # 1.6 -- Dame en koto ------------------------------------------------------

    def imprime(x, y, r, k):
        c = ("#E2284E", "#1E8EA2", "#F2508E")[k % 3]
        corolle(x, y, r, 6, 25 * k, c, "#FFFFFF", 0.52)
        ovale(x, y, 0.28 * r, 0.28 * r, "#FFF2B2")

    def fajalobi(x, y, r, alea):
        """Ombelle d'ixora rouge à quatre pétales."""
        ovale(x, y, 0.94 * r, 0.8 * r, "#8E142E")
        for k in range(int(20 * min(1.4, r / 2.4)) if detail else 9):
            a, d = k * 2.4, r * math.sqrt((k + 0.4) / 20) * 0.95
            corolle(
                x + d * math.cos(a),
                y + 0.82 * d * math.sin(a),
                0.36 * r,
                4,
                alea.uniform(0, 90),
                alea.choice(("#F2302E", "#FF5A3E", "#E21E3E")),
                "#FFB25E",
                0.5,
                0.5,
            )

    def dame(x, y, e):
        or_, jaune, ambre, dentelle = "#FFC21E", "#FFDC5E", "#E2882E", "#FFFFFF"
        peau, ombre, jour = "#8A5236", "#5E3226", "#B87650"
        alea = random.Random(11)
        with repere(x, y, e):
            halo(1, 0, 20, 2.0, "#0E3E2E", 220)
            # Ample jupe à plis
            jupe = trace(
                (-6, -31),
                (-10.4, -22, -14.0, -9.0),
                (-15.6, -4.0, -17.0, -0.6),
                (-13.4, 1.4, -10.0, 0.2),
                (-6.6, 1.8, -3.2, 0.5),
                (0.4, 1.9, 3.6, 0.5),
                (7.0, 1.8, 10.4, 0.2),
                (13.8, 1.2, 17.0, -0.6),
                (15.6, -4.0, 14.0, -9.0),
                (10.4, -22, 6, -31),
            )
            remplir(jupe, degrade(-15, 0, 16, 0, jaune, or_, jaune, or_, ambre))
            with decoupe(jupe):
                for a, b in (
                    (-13.6, -4.4),
                    (-7.0, -2.4),
                    (0.6, 0.4),
                    (7.6, 2.8),
                    (13.0, 4.8),
                ):  # plis
                    remplir(
                        trace(
                            (b, -30),
                            (b * 1.4 + 0.2 * a, -16, a - 1.6, 2),
                            (a + 1.4, 2),
                            (b * 1.4 + 0.3 * a, -16, b + 0.4, -30),
                        ),
                        rgba("#B2561E", 105),
                    )
                    courbe(
                        b + 0.8,
                        -30,
                        b * 1.4 + 0.3 * a + 1.0,
                        -16,
                        a + 2.4,
                        2,
                        rgba("#FFF6C2", 150),
                        0.4,
                    )
                k = 0
                for py in (-24.6, -19.6, -14.4, -9.4):
                    w = 5.8 + 0.42 * (31 + py)
                    n = 3 + int(w / 3.4)
                    for i in range(n):
                        k += 1
                        imprime(
                            -w + 2 * w * (i + 0.5 * (k % 2) * 0.4 + 0.3) / n,
                            py + 0.5 * math.sin(i),
                            1.35,
                            k + i,
                        )
                for h, c, ep in (
                    (-5.6, "#1E8EA2", 0.8),
                    (-4.3, "#E2284E", 0.8),
                ):  # galons
                    courbe(-18, h + 1.4, 0, h + 3.0, 18, h + 1.4, c, ep)
                for i in range(27):
                    px = -17 + 1.3 * i
                    ovale(
                        px,
                        -0.4 + 0.5 * math.cos(0.09 * px) + 0.3 * math.sin(px),
                        0.86,
                        1.0,
                        dentelle,
                    )
            # Avant-bras gauche, main qui relève la jupe
            remplir(
                trace(
                    (-12.6, -34.0),
                    (-14.6, -29.0, -13.4, -23.4),
                    (-11.8, -22.2, -10.8, -23.6),
                    (-11.0, -29.0, -9.0, -33.4),
                ),
                degrade(-14, 0, -9, 0, jour, peau, ombre),
            )
            ovale(-12.0, -22.6, 1.6, 1.7, peau)
            for k in range(3):
                courbe(
                    -12.8 + 0.7 * k,
                    -22.4,
                    -12.9 + 0.7 * k,
                    -21.4,
                    -12.4 + 0.7 * k,
                    -20.8,
                    ombre,
                    0.22,
                )
            ligne(-13.6, -25.2, -11.0, -24.8, "#FFE28E", 0.6)
            # Yaki : large casaque à volant
            yaki = trace(
                (-3.2, -47.4),
                (-9.4, -46.8, -11.8, -40.0),
                (-13.6, -35.0, -14.4, -30.4),
                (-12.0, -29.0, -9.4, -30.0),
                (-6.6, -27.4, -3.4, -28.4),
                (0, -26.6, 3.4, -28.4),
                (6.6, -27.4, 9.4, -30.0),
                (12.0, -29.0, 14.4, -30.4),
                (13.6, -35.0, 11.8, -40.0),
                (9.4, -46.8, 3.2, -47.4),
            )
            remplir(
                trace(
                    (-14.4, -30.6),
                    (-9.4, -28.6),
                    (0, -25.0),
                    (9.4, -28.6),
                    (14.4, -30.6),
                    (10, -34),
                    (-10, -34),
                ),
                rgba("#8E3E1E", 120),
            )
            remplir(yaki, degrade(-13, 0, 13, 0, jaune, or_, jaune, or_, ambre))
            with decoupe(yaki):
                for a, b in ((-10.0, -5.6), (-5.0, -2.4), (5.0, 2.4), (10.2, 5.6)):
                    remplir(
                        trace(
                            (b, -47),
                            (a - 0.7, -36, a - 0.9, -26),
                            (a + 0.9, -26),
                            (a + 0.5, -36, b + 0.3, -47),
                        ),
                        rgba("#B2561E", 95),
                    )
                for i, (px, py) in enumerate(
                    (
                        (-9.6, -39.6),
                        (-6.4, -43.4),
                        (-7.6, -34.6),
                        (-11.4, -33.8),
                        (-3.0, -38.4),
                        (-3.4, -32.2),
                        (0.6, -42.0),
                        (1.0, -35.0),
                        (3.6, -31.4),
                        (4.6, -39.2),
                        (7.0, -35.0),
                        (6.6, -43.6),
                        (10.2, -39.0),
                        (11.2, -33.4),
                    )
                ):
                    imprime(px, py, 1.25, i)
            ourlet = trace(
                (-14.2, -30.6),
                (-12.0, -29.2, -9.4, -30.2),
                (-6.6, -27.6, -3.4, -28.6),
                (0, -26.8, 3.4, -28.6),
                (6.6, -27.6, 9.4, -30.2),
                (12.0, -29.2, 14.2, -30.6),
                ferme=False,
            )
            trait(ourlet, dentelle, 1.1)
            trait(ourlet, "#1E8EA2", 0.36)
            # Avant-bras droit et bouquet de fajalobi
            remplir(
                trace(
                    (9.6, -32.4),
                    (14.2, -31.4, 15.6, -36.0),
                    (15.9, -38.4, 15.2, -39.6),
                    (13.2, -39.8),
                    (12.4, -36.0, 9.2, -35.6),
                ),
                degrade(9, 0, 16, 0, jour, peau, ombre),
            )
            for k, (dx, dy) in enumerate(
                ((-1.6, -6.6), (0.4, -7.8), (2.4, -6.4), (0.6, -5.0))
            ):
                ligne(14.2, -39.0, 14.2 + dx, -39.0 + dy, "#1E7E4E", 0.4)
            for a in (-160, -120, -60, -20):
                feuille(
                    14.2, -42.4, a, 5.2, 1.4, ("#1E7E4E", "#3EA652")[a > -90], "#D2F2A2"
                )
            for px, py, r in (
                (11.8, -46.0, 2.2),
                (17.2, -46.2, 2.2),
                (14.4, -48.4, 2.5),
                (14.6, -44.4, 1.9),
            ):
                fajalobi(px, py, r, alea)
            ovale(14.3, -39.8, 1.75, 1.6, peau)
            for k in range(3):
                courbe(
                    12.9,
                    -40.6 + 0.8 * k,
                    14.2,
                    -40.2 + 0.8 * k,
                    15.4,
                    -40.7 + 0.8 * k,
                    ombre,
                    0.2,
                )
            ligne(13.0, -37.4, 15.8, -37.0, "#FFE28E", 0.6)
            # Cou et collier
            remplir(
                trace(
                    (-1.9, -51.4),
                    (1.9, -51.4),
                    (2.1, -48.4, 3.8, -47.2),
                    (0, -44.2, -3.8, -47.2),
                    (-2.1, -48.4, -1.9, -51.4),
                ),
                degrade(-3, 0, 3, 0, peau, ombre),
            )
            for r, c in ((0, "#FFE27E"), (1.1, "#E2284E")):
                for k in range(9):
                    t = -1 + k / 4
                    ovale((2.8 + 0.5 * r) * t, -46.0 + r - 1.5 * t * t, 0.44, 0.44, c)
            # Visage
            visage = trace(
                (-4.4, -55.4),
                (-4.4, -51.8, -2.6, -50.0),
                (-1.2, -48.7, 0, -48.7),
                (1.2, -48.7, 2.6, -50.0),
                (4.4, -51.8, 4.4, -55.4),
                (4.4, -60, 0, -60),
                (-4.4, -60, -4.4, -55.4),
            )
            remplir(visage, degrade(-4.4, 0, 4.6, 0, jour, "#9E6242", peau, ombre))
            for s in (-1, 1):
                ovale(4.5 * s, -53.8, 0.7, 1.1, peau)
                anneau = QPainterPath()
                anneau.addEllipse(QPointF(4.8 * s, -51.6), 0.9, 1.1)
                trait(anneau, "#FFD23E", 0.34)
                ovale(2.4 * s, -52.6, 1.1, 0.7, rgba("#E2624E", 85))
                ovale(1.9 * s, -54.7, 0.86, 0.6, "#FFFFFF")
                ovale(1.95 * s, -54.65, 0.5, 0.56, "#2E1614")
                ovale(1.95 * s - 0.16, -54.85, 0.16, 0.16, "#FFFFFF")
                courbe(0.95 * s, -55.0, 1.9 * s, -55.9, 2.9 * s, -54.9, "#2A1412", 0.3)
                courbe(0.9 * s, -56.5, 2.0 * s, -57.4, 3.2 * s, -56.4, "#3A1C18", 0.4)
            courbe(-0.7, -53.0, 0, -52.5, 0.7, -53.0, ombre, 0.32)
            courbe(0.3, -55.2, 0.5, -54, 0.4, -53.2, rgba(jour, 170), 0.26)
            remplir(
                trace(
                    (-1.9, -51.6),
                    (0, -51.0, 1.9, -51.6),
                    (1.4, -50.0, 0, -49.9),
                    (-1.4, -50.0, -1.9, -51.6),
                ),
                "#A8283E",
            )
            remplir(
                trace(
                    (-1.4, -51.3),
                    (0, -50.8, 1.4, -51.3),
                    (0.9, -50.6, 0, -50.55),
                    (-0.9, -50.6, -1.4, -51.3),
                ),
                "#FFFFFF",
            )
            # Angisa empesé, plié en éventail
            for pts, c in (
                (((-4.2, -58.0), (-10.4, -62.4), (-8.0, -65.6), (-1.0, -61.0)), ambre),
                (((4.2, -58.0), (10.8, -62.0), (8.6, -65.8), (1.0, -61.0)), ambre),
                (((-3.6, -59.0), (-7.2, -67.4), (-3.0, -69.0), (0.6, -61.0)), or_),
                (((3.6, -59.0), (7.6, -67.0), (3.6, -69.2), (-0.6, -61.0)), or_),
                (((-2.8, -60.0), (-2.4, -70.0), (2.4, -70.2), (2.8, -60.0)), jaune),
            ):
                pan = trace(*pts)
                remplir(pan, c)
                trait(pan, "#C8641E", 0.24)
                mx, my = (pts[1][0] + pts[2][0]) / 2, (pts[1][1] + pts[2][1]) / 2
                ligne(pts[1][0], pts[1][1], pts[2][0], pts[2][1], "#E2284E", 0.6)
                imprime(0.68 * mx, my + 2.4, 1.0, int(mx + 9))
            bandeau = trace(
                (-4.9, -55.8),
                (-5.8, -60.6, -2.6, -62.2),
                (0, -63.4, 2.6, -62.2),
                (5.8, -60.6, 4.9, -55.8),
                (3.0, -58.2, 0, -58.2),
                (-3.0, -58.2, -4.9, -55.8),
            )
            remplir(bandeau, degrade(-5, 0, 5, 0, jaune, or_, ambre))
            with decoupe(bandeau):
                courbe(-5.4, -57.6, 0, -61.0, 5.4, -57.6, rgba("#B2561E", 140), 0.3)
                for px, py, k in ((-3.4, -59.4, 0), (0, -60.6, 1), (3.4, -59.4, 2)):
                    imprime(px, py, 0.95, k)

    # 1.7 -- Dendrobate bleue --------------------------------------------------

    def doigts(x, y, liste, couleur, ventouse):
        for a, l in liste:
            t = math.radians(a)
            bx, by = x + l * math.cos(t), y + l * math.sin(t)
            courbe(
                x,
                y,
                x + 0.5 * l * math.cos(t),
                y + 0.5 * l * math.sin(t) - 0.5,
                bx,
                by,
                couleur,
                0.85,
            )
            ovale(bx, by, 0.85, 0.62, ventouse)
            ovale(bx - 0.2, by - 0.2, 0.26, 0.16, "#D2F0FF")

    def membre(points, largeurs, couleurs):
        axe = lisser(points, 8)
        remplir(ruban(axe, largeurs), couleurs[1])
        reflet = (0.05, *[0.5 * l for l in largeurs], 0.05)
        dessus = [(px - 0.25 * largeurs[0], py - 0.12 * largeurs[0]) for px, py in axe]
        remplir(ruban(dessus, reflet), rgba(couleurs[0], 170))

    def grenouille(x, y, e):
        clair, azur, roi, nuit = "#7ED8FF", "#1EA2FF", "#1258E2", "#0E2A9E"
        alea = random.Random(1968)
        with repere(x, y, e):
            halo(-1, 0.8, 17, 2.0, "#0A2E2E", 220)
            # Membres éloignés
            membre(
                [(-6.4, -8.6), (-9.8, -5.6), (-10.8, -1.6)],
                (1.7, 1.4, 1.0),
                (roi, nuit),
            )
            doigts(-10.8, -1.2, ((178, 3.2), (152, 3.0), (205, 2.4)), nuit, roi)
            doigts(9.4, -0.2, ((14, 4.4), (2, 5.2), (-10, 4.2)), nuit, roi)
            # Corps et tête d'un seul contour
            corps = trace(
                (-15.4, -14.0),
                (-15.0, -17.0, -12.0, -17.7),
                (-10.6, -19.8, -7.8, -18.9),
                (-5.4, -18.0, -3.4, -18.1),
                (3.4, -18.7, 8.6, -12.6),
                (12.4, -8.2, 11.6, -4.0),
                (10.0, -0.4, 4.0, -0.9),
                (-2.4, -1.6, -6.4, -5.6),
                (-9.0, -8.8, -11.4, -10.4),
                (-14.8, -11.6, -15.4, -14.0),
            )
            remplir(corps, radial(-3.6, -15.4, 17, clair, azur, roi, nuit))
            with decoupe(corps):
                remplir(
                    trace(
                        (-15, -11.6),
                        (-9, -9.4, -5, -4.4),
                        (0, -0.4, 9, -0.6),
                        (9, 2),
                        (-15, 2),
                    ),
                    rgba("#0E1E7E", 120),
                )
                halo(1.6, -15.2, 6.6, 2.4, "#E2F6FF", 210)
                for px, py, rx, ry, a in (
                    (-6.0, -15.4, 1.5, 1.0, 20),
                    (-2.4, -16.4, 1.3, 0.9, -10),
                    (0.9, -14.6, 1.7, 1.15, 24),
                    (4.4, -14.2, 1.15, 0.85, 40),
                    (-3.0, -12.4, 1.2, 0.9, -20),
                    (3.2, -10.8, 1.5, 1.05, 30),
                    (7.4, -10.6, 1.2, 0.85, 50),
                    (-0.4, -9.8, 0.9, 0.7, 0),
                    (-9.0, -17.2, 0.6, 0.45, 0),
                    (9.6, -7.0, 0.9, 0.7, 60),
                    (-12.8, -16.4, 0.5, 0.4, 0),
                    (-6.0, -10.2, 0.8, 0.6, 30),
                    (0.6, -5.6, 0.8, 0.6, 10),
                    (-3.4, -7.0, 0.6, 0.5, 0),
                    (4.4, -6.6, 0.7, 0.5, 0),
                ):
                    with repere(
                        px, py, 1, a
                    ):  # taches noires, uniques à chaque individu
                        remplir(
                            trace(
                                (-rx, 0),
                                (-0.8 * rx, -1.2 * ry, 0.1 * rx, -ry),
                                (1.2 * rx, -0.8 * ry, rx, 0.2 * ry),
                                (0.6 * rx, 1.3 * ry, -0.2 * rx, 0.9 * ry),
                                (-1.1 * rx, 0.8 * ry, -rx, 0),
                            ),
                            "#0C1234",
                        )
                for _ in range(nombre(60)):
                    ovale(
                        alea.uniform(-12, 11),
                        alea.uniform(-17, -2),
                        0.13,
                        0.13,
                        rgba("#D2F0FF", 130),
                    )
                courbe(-3.4, -17.5, 3.0, -17.7, 7.6, -12.8, rgba("#FFFFFF", 170), 0.42)
            courbe(-15.2, -13.4, -12.4, -11.9, -8.6, -12.6, nuit, 0.34)
            courbe(-8.6, -12.6, -7.8, -13.0, -7.8, -13.8, nuit, 0.28)
            ovale(-14.4, -15.4, 0.24, 0.2, nuit)
            # Œil
            ovale(-10.0, -16.4, 2.25, 2.15, "#0E3AB2")
            ovale(-10.0, -16.4, 1.9, 1.85, "#0A0A18")
            courbe(-11.3, -15.5, -10.0, -14.6, -8.7, -15.5, rgba("#5E8EE2", 200), 0.24)
            ovale(-10.7, -17.1, 0.66, 0.6, "#FFFFFF")
            ovale(-9.3, -15.7, 0.28, 0.26, "#A2D8FF")
            # Patte arrière repliée
            cuisse = trace(
                (11.4, -6.6),
                (6.0, -10.4, 1.4, -6.8),
                (-0.6, -4.4, 1.4, -2.6),
                (6.0, -0.8, 11.0, -2.4),
                (12.6, -4.2, 11.4, -6.6),
            )
            remplir(cuisse, degrade(2, -9, 8, -1, "#4EBEFF", "#1668EE", nuit))
            for px, py, r in (
                (4.2, -6.0, 0.62),
                (7.2, -5.6, 0.8),
                (9.6, -4.4, 0.55),
                (5.6, -3.6, 0.5),
                (2.6, -4.4, 0.42),
            ):
                ovale(px, py, r, 0.75 * r, "#0C1234")
            courbe(2.0, -6.8, 5.6, -9.2, 10.0, -6.8, rgba("#D2F0FF", 190), 0.4)
            membre(
                [(1.6, -3.4), (6.4, -1.6), (11.6, -1.0)],
                (1.5, 1.4, 1.1),
                ("#4EBEFF", "#1450CE"),
            )
            ovale(11.4, -1.0, 1.4, 1.1, "#1450CE")
            doigts(
                11.2, -0.4, ((172, 7.4), (180, 9.0), (188, 6.0)), "#1450CE", "#4EBEFF"
            )
            # Patte avant
            ovale(-3.6, -8.6, 2.6, 2.8, degrade(-6, -11, -2, -6, "#4EBEFF", "#1668EE"))
            membre(
                [(-3.4, -8.4), (-1.6, -4.8), (-4.6, -1.0)],
                (2.2, 1.6, 1.0),
                ("#4EBEFF", "#1558DE"),
            )
            for px, py, r in ((-3.0, -8.8, 0.62), (-2.2, -5.4, 0.46)):
                ovale(px, py, r, 0.8 * r, "#0C1234")
            doigts(
                -4.8,
                -0.6,
                ((180, 3.8), (160, 3.4), (200, 3.0), (222, 2.0)),
                "#1558DE",
                "#4EBEFF",
            )

    def rocher_moussu():
        alea = random.Random(66)
        remplir(
            trace(
                (40, 100),
                (42, 88.6, 50, 85.4),
                (62, 81.4, 78, 82.0),
                (92, 82.0, 103, 78.6),
                (103, 100),
            ),
            degrade(0, 80, 0, 96, "#5E6E6E", "#2E4252"),
        )
        for x, y, rx, ry in (
            (52, 90.4, 8, 5.0),
            (68, 89, 11, 6.4),
            (88, 88.6, 13, 7.4),
        ):
            rocher(x, y, rx, ry, "#A8B2A2", "#6E7E7A", "#34444E", alea)
        mousse = trace(
            (44, 88.6),
            (52, 83.4, 62, 83.0),
            (76, 80.8, 88, 82.0),
            (96, 81.4, 103, 78.4),
            (103, 86.0),
            (96, 88.4, 90, 85.6),
            (84, 90.0, 78, 86.4),
            (72, 90.4, 66, 87.0),
            (60, 91.0, 56, 87.4),
            (50, 91.6, 44, 88.6),
        )
        remplir(mousse, degrade(0, 80, 0, 90, "#A2D64E", "#4E9E42", "#1E6A42"))
        herbes(190, (46, 83.6, 101, 88.6), 1.5, ("#C2EE6E", "#6EBE4A", "#2E7E42"), alea)

    def broussaille():
        """Broméliacées et fougères derrière la grenouille."""
        alea = random.Random(8)
        for x, y, r in ((97, 72, 8), (90, 76, 6), (101, 82, 7)):
            feuillu(x, y, r, 0.8 * r, "#0E4A42", "#1E7E4E", "#5EB852", alea, 1.0)
        for a, l in ((-150, 19), (-128, 22), (-108, 20), (-168, 15)):
            fronde(98, 78, a, l, ("#1E7E4E", "#3EA652")[l > 19], "#C2EE8E", 0.16, 0.3)
        for k in range(11):  # broméliacée
            a = -172 + 16.4 * k
            with repere(94.4, 78.6, 1, a):
                l = 9.6 - 0.24 * (k - 5) ** 2 * 0.5
                lame = trace((0, -0.9), (0.5 * l, -1.7, l, 0.0), (0.5 * l, 1.5, 0, 0.9))
                remplir(
                    lame,
                    degrade(
                        0,
                        0,
                        l,
                        0,
                        *(
                            (
                                ("#FFC23E", "#FF5E4E", "#E21E4E")
                                if k % 2
                                else ("#F2803E", "#D8203E", "#A81448")
                            )
                        )
                    ),
                )
                ligne(0.6, 0, 0.9 * l, 0, rgba("#FFE2A2", 150), 0.16)
        for k in range(7):
            ovale(
                94.4 + 1.3 * math.cos(0.9 * k),
                78.0 + 0.8 * math.sin(0.9 * k),
                0.6,
                0.6,
                ("#FFE27E", "#FFFFFF")[k % 2],
            )

    def rive():
        alea = random.Random(21)
        remplir(
            trace(
                (-2, 100),
                (-2, 75.4),
                (12, 73.4, 24, 77.0),
                (36, 80.8, 46, 86.4),
                (52, 92, 54, 100),
            ),
            degrade(0, 74, 0, 95, "#B2DE62", "#5EB24E", "#1E7646"),
        )
        herbes(
            200,
            (-2, 77, 46, 94),
            2.6,
            ("#CDF27E", "#6EC252", "#2E8646", "#1E6A42"),
            alea,
            0.15,
        )

    def buisson_fajalobi():
        alea = random.Random(42)
        for x, y, a, l in (
            (43, 92, -150, 8),
            (44, 92, -120, 9),
            (46, 92, -90, 9.4),
            (48, 92, -60, 9),
            (50, 93, -30, 8),
            (41, 93, -170, 7),
            (46, 93, -105, 7),
            (47, 93, -70, 7),
            (37.4, 93, -130, 6),
        ):
            feuille(
                x,
                y,
                a,
                l,
                1.9,
                alea.choice(("#1E7E4E", "#2E9652", "#4EAE56")),
                "#D2F2A2",
            )
        for x, y, r in (
            (40.0, 87.4, 2.7),
            (46.4, 83.0, 3.1),
            (51.4, 88.2, 2.6),
            (45.4, 90.2, 2.3),
        ):
            fajalobi(x, y, r, alea)

    # 1.8 -- Frise et drapeau --------------------------------------------------

    def frise():
        """Tembe : rubans entrelacés, dessus puis dessous."""
        encre = "#1E1A3A"
        remplir(rect(-1, 93.2, 102, 8), encre)
        remplir(rect(-1, 93.0, 102, 0.8), "#FFD23E")
        pas = 7.2
        for k in range(16):
            x = -4 + pas * k
            remplir(
                trace(
                    (x + 0.5 * pas, 95.3),
                    (x + 0.5 * pas + 1.5, 97.2),
                    (x + 0.5 * pas, 99.1),
                    (x + 0.5 * pas - 1.5, 97.2),
                ),
                ("#2EA27E", "#2E7ED2")[k % 2],
            )
            ovale(x + 0.5 * pas, 97.2, 0.62, 0.62, "#FFFFFF")

        def onde(x0, x1, sens):
            return [
                (
                    x0 + (x1 - x0) * i / 14,
                    97.2
                    + sens
                    * 2.4
                    * math.sin(math.pi * (x0 + (x1 - x0) * i / 14 + 4) / pas),
                )
                for i in range(15)
            ]

        for k in range(
            -1, 16
        ):  # à chaque croisement, l'un des deux rubans passe dessus
            x0 = -4 + pas * (k - 0.5)
            ordre = ((1, "#F2384E"), (-1, "#FFD23E"))
            for sens, c in ordre if k % 2 else ordre[::-1]:
                axe = onde(x0, x0 + pas, sens)
                remplir(ruban(axe, (1.05, 1.05)), encre)
                remplir(ruban(axe, (0.78, 0.78)), c)
                trait(trace(*axe, ferme=False), rgba("#FFFFFF", 200), 0.22)

    def drapeau():
        l, h = 21.0, 14.0
        with cadre_drapeau(l, h):
            remplir(rect(0, 0, l, h), "#377E3F")
            remplir(rect(0, 0.2 * h, l, 0.6 * h), "#FFFFFF")
            remplir(rect(0, 0.3 * h, l, 0.4 * h), "#B40A2D")
            remplir(etoile(l / 2, 0.52 * h, 0.2 * h), "#ECC81D")

    # 1.9 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        palmeraie()
        front_de_fleuve()
        fleuve()
        pirogue(42.4, 67.4, 0.56)
        branche_au_twatwa()
        rive()
        broussaille()
        rocher_moussu()
        grenouille(74.0, 85.2, 1.16)
        buisson_fajalobi()
        dame(18.4, 91.4, 0.86)
        frise()
        assombrir_bords("#0E2A4E", 85)
        drapeau()
    finally:
        painter.restore()
