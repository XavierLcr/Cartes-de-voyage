################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.073 – Guinée équatoriale                                                 #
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


def draw_equatorial_guinea_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    La cathédrale Sainte-Isabelle de Malabo se dresse au pied du pic Basilé,
    sur l'île volcanique de Bioko, dont les cascades tombent jusqu'à la plage
    de sable noir. Un fromager géant, l'arbre des armoiries, abrite un drill ;
    plus bas veillent une grenouille goliath et une tortue luth.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (46.0, 21.0)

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

    def brume(y, h, couleur, alpha):
        """Voile horizontal, plus dense en bas."""
        painter.fillRect(
            QRectF(-1, y, 102, h),
            degrade(0, y, 0, y + h, rgba(couleur, 0), rgba(couleur, alpha)),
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

    # 1.2 -- Ciel et pic Basilé ------------------------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 60),
            degrade(0, 0, 0, 54, "#0F5AA8", "#3EA4D9", "#A9E2E2", "#FFF3C4", "#FFDC9A"),
        )
        halo(*SOLEIL, 50, 36, "#FFFADC", 235)
        rayons(*SOLEIL, 28, 112, "#FFFFFF", 34)
        ovale(*SOLEIL, 4.8, 4.8, "#FFFFF2")
        alea = random.Random(240)
        for x, y, l, h in ((37, 9, 9, 2.8), (59, 13, 7, 2.2)):
            nuage(x, y, l, h, "#FFFFFF", "#FFF4DA", "#9CC4DC", alea, 28)

    def pic():
        alea = random.Random(3011)
        for pts, c1, c2 in (
            (
                [(-4, 50), (10, 44), (26, 39), (40, 42), (54, 47), (70, 50)],
                "#7EA8B9",
                "#C4DCD2",
            ),
            (
                [
                    (28, 54),
                    (42, 43),
                    (52, 34),
                    (58, 29.6),
                    (62, 28.8),
                    (66, 30.4),
                    (76, 39),
                    (90, 47),
                    (104, 50),
                ],
                "#4E8A94",
                "#A4CCB4",
            ),
        ):
            crete = lisser(pts, 8)
            contour = trace(*crete, (crete[-1][0], 66), (crete[0][0], 66))
            remplir(contour, degrade(0, 29, 0, 58, c1, c2))
            with decoupe(contour):
                for _ in range(46 if detail else 24):
                    k = alea.randrange(len(crete))
                    x, y = crete[k]
                    h = alea.uniform(5, 15)
                    d = (x - (62 if len(pts) > 6 else 28)) * 0.12
                    remplir(
                        trace(
                            (x, y + 0.6),
                            (x + d - 1.4, y + h),
                            (x + d + 1.6, y + h * 0.9),
                        ),
                        rgba(alea.choice(("#2E6A7E", "#D9EED2", "#3E7E86")), 70),
                    )
        nuage(63, 35.6, 14, 2.4, "#FFFFFF", "#FFFBEA", "#C2DCE0", random.Random(4), 30)
        nuage(43, 43, 11, 2.2, "#FFFFFF", "#FFFBEA", "#C2DCE0", random.Random(6), 28)
        brume(48, 12, "#FFF6DC", 170)

    def foret():
        alea = random.Random(27)
        remplir(rect(-1, 53, 102, 12), "#1F6A50")
        for y, tons, n in (
            (52, ("#3E8A6E", "#6EAE74", "#C2DC94"), 28),
            (56.6, ("#1F6A50", "#3E9458", "#A4D06A"), 30),
        ):
            for i in range(n):
                feuillu(
                    -2 + i * 104 / n + alea.uniform(-1, 1),
                    y + alea.uniform(-1, 1),
                    3.2,
                    alea.uniform(2.4, 4.0),
                    *tons,
                    alea,
                    0.5
                )
        pre = trace((-2, 60), (20, 57, 46, 59), (76, 61, 102, 58), (102, 86), (-2, 86))
        remplir(pre, degrade(0, 58, 0, 78, "#A4D46A", "#5EAE54", "#2A7A4A"))
        remplir(
            trace((19, 66), (24, 66), (36, 82), (18, 82)),
            degrade(0, 66, 0, 82, "#F2DCB4", "#C9A98A"),
        )
        herbes(210, (-1, 62, 47, 79), 1.3, ("#DCF08E", "#7EC45A", "#2F7E48"), alea)
        for x, y, l, c, t in (
            (-1, 65, 5.4, "#F7B9A0", "#C8503E"),
            (38.6, 65.4, 5.4, "#8ED2E2", "#D9603E"),
            (44.4, 66.4, 4.4, "#FFE08E", "#A84436"),
            (39.6, 71.0, 5.6, "#F9A8A0", "#C8503E"),
        ):
            halo(
                x + l / 2, y + 0.3, l * 0.8, 0.5, "#1A4A34", 170
            )  # maisons créoles à galerie
            remplir(
                rect(x, y - 3.6, l, 3.6),
                degrade(x, 0, x + l, 0, mix(c, "#4A3A6E", 0.2), c),
            )
            remplir(
                trace(
                    (x - 0.6, y - 3.5),
                    (x + 0.7, y - 5.6),
                    (x + l - 0.7, y - 5.6),
                    (x + l + 0.6, y - 3.5),
                ),
                t,
            )
            for k in range(4):
                px = x + 0.4 + k * (l - 0.8) / 3
                ligne(px, y - 3.4, px, y, "#FFFFFF", 0.24)
                if k < 3:
                    remplir(rect(px + 0.42, y - 2.6, 0.8, 1.7), "#3E4A74")
            ligne(x, y - 1.0, x + l, y - 1.0, "#FFFFFF", 0.2)
        for x, y, e, c in (
            (21, 69, 0.74, "#E2443A"),
            (25.6, 71.6, 0.9, "#FFC83E"),
            (28.6, 74.4, 1.0, "#2F8AD9"),
            (22.4, 73.6, 0.96, "#FFFFFF"),
        ):
            passant(
                x,
                y,
                e,
                c,
                ("#2F4A8E", "#8E2A6E")[int(x) % 2],
                "#5E3828",
                None,
                c == "#FFC83E",
            )
        for x, h in ((35, 12), (39.4, 9.4), (43, 11), (55, 10)):
            palmier(
                x,
                60.6,
                x + alea.uniform(-1.4, 1.4),
                60.6 - h,
                0.7,
                int(x),
                ("#175A44", "#2F8E50", "#8ECC5A", "#E2F090"),
                "#6E5248",
                "#D9B48E",
            )

    # 1.3 -- Cathédrale de Malabo ----------------------------------------------

    def cathedrale(x, base, e):
        ocre, blanc, ombre = "#F2DCA4", "#FFFFFF", "#B9A088"
        with repere(x, base, e):
            halo(0, 0.6, 17, 1.6, "#0F3A30", 180)
            remplir(
                trace((-6, 0), (-6, -20), (0, -31), (6, -20), (6, 0)),
                degrade(-6, 0, 6, 0, ombre, ocre, "#FFF3CE"),
            )
            for y in (-19.6, -10.6):
                ligne(-6, y, 6, y, blanc, 0.7)
            trait(
                trace((-6.4, -19.6), (0, -31.6), (6.4, -19.6), ferme=False), blanc, 0.85
            )
            for k in range(5):  # crochets du pignon
                for s in (-1, 1):
                    ovale(s * (5.4 - k * 1.2), -21.6 - k * 2.2, 0.42, 0.42, blanc)
            ligne(0, -31, 0, -36, blanc, 0.5)
            ligne(-1.3, -34.4, 1.3, -34.4, blanc, 0.5)
            # Rosace, triplet et portail
            ovale(0, -15, 2.9, 2.9, blanc)
            ovale(0, -15, 2.45, 2.45, "#2F4A86")
            for k in range(12):
                a = k * math.pi / 6
                ligne(0, -15, 2.45 * math.cos(a), -15 + 2.45 * math.sin(a), blanc, 0.2)
                ovale(
                    1.7 * math.cos(a + 0.26),
                    -15 + 1.7 * math.sin(a + 0.26),
                    0.3,
                    0.3,
                    ("#E2443A", "#FFC83E", "#4FC0D9")[k % 3],
                )
            for px in (-2, 0, 2):
                remplir(
                    trace(
                        (px - 0.6, -21.2),
                        (px - 0.6, -23.4),
                        (px, -24.8),
                        (px + 0.6, -23.4),
                        (px + 0.6, -21.2),
                    ),
                    "#3E4A74",
                )
            for l, c in ((3.6, blanc), (2.9, ocre), (2.2, blanc), (1.6, "#5E342E")):
                remplir(
                    trace((-l, 0), (-l, -4.6), (0, -4.6 - l * 1.3), (l, -4.6), (l, 0)),
                    c,
                )
            ligne(0, 0, 0, -6.4, "#2E1A1E", 0.2)
            for s in (-1, 1):  # tours jumelles
                tx = s * 9.6
                remplir(
                    rect(tx - 3.4, -34, 6.8, 34),
                    degrade(tx - 3.4, 0, tx + 3.4, 0, ombre, ocre, "#FFF3CE"),
                )
                for d in (-3.4, 3.4):
                    remplir(rect(tx + d - 0.45, -34.4, 0.9, 34.4), blanc)
                for y in (-10.6, -21, -33.4):
                    remplir(rect(tx - 4, y - 0.5, 8, 0.9), blanc)
                for y0, h in ((-1.6, 6.4), (-12.2, 6.6), (-22.6, 8.6)):
                    for d in (-1.2, 1.2):
                        remplir(
                            trace(
                                (tx + d - 0.95, y0),
                                (tx + d - 0.95, y0 - h + 1.8),
                                (tx + d, y0 - h),
                                (tx + d + 0.95, y0 - h + 1.8),
                                (tx + d + 0.95, y0),
                            ),
                            blanc,
                        )
                        remplir(
                            trace(
                                (tx + d - 0.62, y0 - 0.2),
                                (tx + d - 0.62, y0 - h + 2.0),
                                (tx + d, y0 - h + 0.8),
                                (tx + d + 0.62, y0 - h + 2.0),
                                (tx + d + 0.62, y0 - 0.2),
                            ),
                            "#3E4A74",
                        )
                for d in (-3.2, 3.2):
                    remplir(
                        trace(
                            (tx + d - 0.7, -34), (tx + d, -39.6), (tx + d + 0.7, -34)
                        ),
                        blanc,
                    )
                fleche = trace((tx - 2.8, -34), (tx, -52), (tx + 2.8, -34))
                remplir(
                    fleche,
                    degrade(tx - 2.8, 0, tx + 2.8, 0, "#8E8AA0", "#E4DCE0", "#FFFFFF"),
                )
                with decoupe(fleche):
                    for k in range(8):
                        ligne(
                            tx - 3,
                            -35.6 - k * 2.1,
                            tx + 3,
                            -35.6 - k * 2.1,
                            rgba("#7E7490", 170),
                            0.24,
                        )
                    ligne(tx, -34, tx, -52, rgba("#FFFFFF", 200), 0.3)
                ligne(tx, -51.6, tx, -54.6, "#FFE9A0", 0.34)
                ligne(tx - 0.8, -53.6, tx + 0.8, -53.6, "#FFE9A0", 0.34)

    # 1.4 -- Cascades et plage volcanique --------------------------------------

    def cascades():
        alea = random.Random(9)
        falaise = trace(
            (46, 60), (52, 57.4, 60, 59), (70, 60.4, 76, 58), (76, 78), (46, 78)
        )
        remplir(falaise, degrade(46, 0, 76, 0, "#5E6E5A", "#3E4A4A", "#2A3440"))
        with decoupe(falaise):
            for _ in range(60 if detail else 30):
                x, y = alea.uniform(46, 76), alea.uniform(58, 76)
                remplir(
                    trace(
                        (x, y),
                        (x + 1.3, y + 0.6),
                        (x + 1.0, y + 3.4),
                        (x - 0.4, y + 3.0),
                    ),
                    rgba(
                        alea.choice(("#8E9A7E", "#1E2A34", "#6E8A5E", "#2F6A4A")), 150
                    ),
                )
            for x, y, l in ((52, 58, 1.5), (59, 59, 2.4), (66, 60, 1.4)):
                chute = trace(
                    (x - l * 0.6, y - 2),
                    (x + l * 0.6, y - 2),
                    (x + l, y + 20),
                    (x - l, y + 20),
                )
                remplir(
                    chute, degrade(x - l, 0, x + l, 0, "#A9DCE9", "#FFFFFF", "#C9EEF4")
                )
                for k in range(6):
                    ligne(
                        x - l * 0.5 + k * l * 0.2,
                        y - 2,
                        x - l * 0.8 + k * l * 0.32,
                        y + 19,
                        rgba("#5FB4D2", 130),
                        0.17,
                    )
        for x in (47, 50, 55, 62.6, 70, 74):
            feuillu(
                x,
                58.6 + alea.uniform(-0.6, 0.8),
                2.6,
                1.6,
                "#1F6A50",
                "#3E9458",
                "#B4DC6A",
                alea,
                0.6,
            )
        for k in range(12):
            feuillu(
                46.4 + 1.6 * math.sin(k * 2.2),
                60 + k * 1.3,
                2.4,
                1.6,
                "#1F6A50",
                "#3E9458",
                "#B4DC6A",
                alea,
                0.6,
            )
            feuillu(
                75 + 1.6 * math.sin(k * 1.7),
                60 + k * 1.3,
                2.4,
                1.6,
                "#17563E",
                "#2F8450",
                "#A4D06A",
                alea,
                0.6,
            )
        remplir(
            trace(
                (-2, 80),
                (20, 74, 46, 74.6),
                (70, 75.4, 102, 72.6),
                (102, 102),
                (-2, 102),
            ),
            degrade(0, 73, 0, 90, "#6ED9D2", "#2496B4", "#0F5E8E"),
        )
        vagues(75.6, 92, ("#FFFFFF", "#A9F0E4", "#0C4A7A"), alea, 150)
        for x, y in ((52, 75.4), (59.4, 75.8), (66.4, 76)):
            for k in range(7):
                halo(x - 3 + k, y + 0.5 * math.sin(k * 2), 1.7, 1.1, "#FFFFFF", 210)
        sable = trace(
            (-2, 83),
            (16, 80.6, 34, 83),
            (56, 87, 76, 84),
            (90, 81.6, 102, 82),
            (102, 102),
            (-2, 102),
        )
        for k in range(50 if detail else 26):
            t = k / (50 if detail else 26)
            x = -2 + 104 * t
            y = (
                83 - 1.4 * math.sin(math.pi * t / 0.36)
                if t < 0.36
                else (
                    83 + 2.6 * math.sin(math.pi * (t - 0.36) / 0.5)
                    if t < 0.86
                    else 82.4
                )
            )
            halo(x, y - 0.4, 2.2, 1.0, "#FFFFFF", 230)
        remplir(sable, degrade(0, 81, 0, 101, "#6E6474", "#4A4256", "#2C2638"))
        painter.setBrush(rgba("#C9BCC9", 110))
        for _ in range(nombre(160)):
            painter.drawEllipse(
                QPointF(alea.uniform(0, 100), alea.uniform(85, 100)), 0.2, 0.12
            )

    # 1.5 -- Fromager, l'arbre des armoiries -----------------------------------

    def fromager():
        alea = random.Random(10)
        halo(86, 88, 19, 3, "#0C2430", 210)
        for pts, w in (
            ([(83, 48), (74, 34), (64, 28), (56, 27)], (3.6, 2.2, 1.1, 0.4)),
            ([(85, 46), (81.6, 29), (76, 18)], (3.6, 1.9, 0.6)),
            ([(87, 46), (92, 28), (99, 20)], (3.6, 2.0, 0.8)),
            ([(77.6, 37), (72, 25), (66, 17)], (1.7, 1.1, 0.4)),
            ([(88, 50), (96, 39), (104, 36)], (3.4, 1.8, 0.9)),
        ):
            branche(pts, w, "#6E586E", "#A8909A", "#E9CFB6")
        tronc = trace(
            (66, 90),
            (74, 86.6, 77, 78),
            (80.4, 68, 80.4, 54),
            (80.0, 47, 76.4, 40.6),
            (80.4, 43, 82.6, 38),
            (84.0, 42, 86.0, 42),
            (87.8, 41.6, 89.4, 37),
            (89.6, 42.6, 95.6, 41.4),
            (90.8, 47, 91.4, 56),
            (92, 70, 96, 78),
            (99, 84, 104, 87),
            (104, 92),
            (84, 95, 66, 90),
        )
        remplir(
            tronc, degrade(74, 0, 100, 0, "#F2D9BE", "#C9AE9A", "#8E7680", "#564862")
        )
        with decoupe(tronc):
            for pts, l in (
                ([(68, 91), (77, 85), (80, 72), (81.6, 54)], (0.8, 2.6, 2.0, 0.5)),
                ([(80, 94), (83, 84), (83.6, 70), (84, 50)], (1.2, 2.2, 1.2, 0.3)),
                ([(94, 94), (90.4, 84), (88.6, 70), (88, 50)], (1.6, 2.6, 1.6, 0.4)),
                ([(103, 89), (95, 82), (92, 68), (90, 50)], (1.0, 2.4, 1.6, 0.4)),
            ):
                axe = lisser(pts, 9)  # contreforts
                remplir(ruban(axe, l, -1, 0.2), rgba("#4A3A56", 130))
                remplir(ruban(axe, l, 0.2, 1), rgba("#FFF0DA", 120))
            for k in range(26 if detail else 14):
                y = 40 + k * 1.9
                courbe(76, y + 1, 85, y - 1, 100, y + 1.6, rgba("#6E5664", 70), 0.17)
            halo(80, 60, 3, 22, "#FFF6E0", 110)

        boules = [
            (58, 24, 6.4),
            (66, 16, 7.4),
            (76, 11, 8.4),
            (87, 9, 8.4),
            (97, 13, 8.0),
            (71, 24, 6.0),
            (83, 19, 7.6),
            (94, 24, 7.6),
            (102, 32, 6.4),
            (62, 29.6, 4.4),
        ]
        frondaison(
            boules, ("#1A5244", "#2A7650", "#4A9E56", "#86C55E", "#DCEF94"), alea, 0.62
        )
        lianes = QPainterPath()
        for x, y, l in (
            (60, 31, 11),
            (66, 29, 15),
            (72, 29, 9),
            (94, 32, 16),
            (98, 36, 12),
        ):
            lianes.moveTo(x, y)
            lianes.quadTo(x + 1.0, y + l * 0.6, x - 0.4, y + l)
        trait(lianes, "#3E8450", 0.26)

    # 1.6 -- Drill -------------------------------------------------------------

    def drill(x, y, e, sens):
        """Drill assis : face noire luisante, collerette claire, lèvre rose."""
        fonce, brun, clair = "#3A3236", "#6E6258", "#B9A98E"
        with repere(x, y, e, 0, sens):
            halo(1, 0.6, 14, 1.8, "#100C1A", 210)
            ovale(
                9.4,
                -5.6,
                3.0,
                3.6,
                radial(8.6, -6.4, 5, "#F28EB4", "#C85A9E", "#7E5AB4"),
            )
            corps = trace(
                (-6.4, -17),
                (-2, -21.4, 3.4, -18.4),
                (9.4, -14.4, 10.4, -6.6),
                (10.8, -1.4, 6.4, -0.2),
                (-1, 0.6, -5.4, -0.4),
                (-8.4, -8, -6.4, -17),
            )
            remplir(corps, degrade(-6, -18, 9, 0, "#A8987E", brun, fonce))
            with decoupe(corps):
                pelage(
                    [(-4, -16), (2, -14), (7, -8)],
                    4.6,
                    1.9,
                    0.2,
                    1,
                    (clair, brun, fonce),
                    0.2,
                    3,
                    340,
                )
            for pts, l, c in (
                ([(6.4, -6), (9.0, -3.2), (4.6, -0.6)], (6.4, 5.0, 2.2), brun),
                ([(-4.0, -14), (-6.0, -7), (-5.4, -0.6)], (4.2, 2.8, 1.8), brun),
                ([(0.6, -13), (0.4, -6.4), (1.4, -0.6)], (4.2, 2.8, 1.8), fonce),
            ):
                axe = lisser(pts, 7)
                remplir(ruban(axe, l), degrade(0, pts[0][1], 0, 0, brun, c))
                pelage(
                    [p for p in pts],
                    l[1] * 0.4,
                    1.4,
                    0.1,
                    1,
                    (clair, fonce),
                    0.17,
                    5,
                    70,
                )
                hx, hy = pts[2]
                remplir(
                    trace(
                        (hx - 1.4, hy - 0.8),
                        (hx + 1.0, hy - 0.8),
                        (hx + 1.0, hy + 0.7),
                        (hx - 2.6, hy + 0.8),
                        (hx - 2.6, hy),
                    ),
                    "#2A2228",
                )
                for k in range(3):
                    ligne(
                        hx - 2.5,
                        hy + 0.1 + k * 0.24,
                        hx - 1.4,
                        hy + k * 0.24,
                        "#6E6066",
                        0.1,
                    )
            # Collerette, crâne, masque
            for k in range(46 if detail else 26):
                a = math.radians(-210 + 330 * k / (45 if detail else 25))
                px, py = -4.6 + 4.2 * math.cos(a), -21.4 + 4.6 * math.sin(a)
                plume(
                    px,
                    py,
                    math.degrees(a),
                    3.2,
                    0.9,
                    (clair, "#E9DCC2", brun)[k % 3],
                    rgba("#FFFFFF", 70),
                )
            ovale(-4.6, -22.4, 5.0, 5.0, brun)
            pelage(
                [(-8, -26), (-4, -27), (-0.6, -25)],
                1.2,
                1.7,
                0.4,
                -0.7,
                (clair, fonce, brun),
                0.24,
                9,
                70,
            )
            for s in (0.4,):
                ovale(s, -22.4, 1.2, 1.6, "#8E6E72")
                ovale(s, -22.4, 0.7, 1.0, "#4A3438")
            masque = trace(
                (-8.6, -25.0),
                (-5.6, -27.2, -2.6, -24.8),
                (-1.4, -21.6, -3.4, -18.4),
                (-5.6, -15.0, -9.4, -14.8),
                (-12.6, -15.2, -12.6, -18.2),
                (-11.6, -21.8, -8.6, -25.0),
            )
            remplir(masque, radial(-7.6, -21.6, 9, "#5E5668", "#2A2432", "#120E18"))
            for k in range(3):
                courbe(
                    -8.4 + k * 0.7,
                    -22.4 + 0.3 * k,
                    -10.4 + k * 0.6,
                    -20.4,
                    -11.2 + k * 0.7,
                    -17.6,
                    rgba("#A89CB4", 130),
                    0.24,
                )
            trait(
                trace((-9.6, -24.2), (-6.4, -25.6, -3.0, -23.2), ferme=False),
                "#0C0812",
                0.9,
            )
            for px, py in ((-8.4, -22.9), (-4.9, -22.6)):
                ovale(px, py, 0.72, 0.6, "#C8843E")
                ovale(px - 0.1, py, 0.36, 0.38, "#0A0810")
                ovale(px - 0.25, py - 0.16, 0.13, 0.13, "#FFFFFF")
            for px in (-12.0, -10.7):
                ovale(px, -17.6, 0.4, 0.3, "#050308")
            courbe(-12.4, -15.7, -9.6, -14.6, -5.6, -16.4, "#E2406A", 0.55)
            pelage(
                [(-10, -14.8), (-7.6, -14.8), (-5, -16)],
                0.5,
                1.7,
                -0.1,
                1,
                ("#FFFFFF", "#E9DCC2"),
                0.24,
                4,
                34,
            )

    # 1.7 -- Grenouille goliath ------------------------------------------------

    def goliath(x, y, e, sens):
        noir, vert, clair = "#2A3A34", "#4E6E4E", "#A9B46E"
        with repere(x, y, e, 0, sens):
            halo(0, 0.6, 12, 1.5, "#0C0A18", 210)
            remplir(
                ruban(
                    lisser([(5.6, -1.4), (9.6, -0.6), (13.0, 0.0)], 6), (2.6, 1.5, 0.8)
                ),
                noir,
            )
            remplir(
                trace(
                    (12.2, -0.4),
                    (15.6, -0.9),
                    (15.0, 0.1),
                    (16.0, 0.6),
                    (14.4, 0.9),
                    (14.0, 1.6),
                    (12.0, 0.5),
                ),
                vert,
            )
            corps = trace(
                (-4, -7.6),
                (1.6, -11.4, 7.4, -6.4),
                (10.4, -2.4, 7.4, -0.4),
                (2, 0.8, -3.4, 0),
                (-6.4, -3, -4, -7.6),
            )
            remplir(corps, degrade(0, -10, 0, 0, "#8EA05E", vert, noir))
            cuisse = trace(
                (3.0, -4.6),
                (7.4, -7.4, 10.4, -3.4),
                (10.6, -0.4, 6.4, 0.2),
                (2.6, 0.2, 3.0, -4.6),
            )
            remplir(cuisse, degrade(3, -6, 9, 0, clair, vert, noir))
            ventre = trace((-9.0, -3.6), (-9.4, -0.6, -4.4, -0.2), (0, -0.2, 0.2, -3.4))
            remplir(ventre, degrade(0, -4, 0, 0, "#F2F0B4", "#C9C27A"))
            tete = trace(
                (-10.6, -5.4),
                (-9.4, -9.6, -4.4, -10.2),
                (0.8, -10, 1.0, -6.4),
                (0, -3.4, -4, -3.0),
                (-9.4, -2.6, -10.6, -5.4),
            )
            remplir(tete, degrade(0, -10, 0, -3, "#A9B46E", vert, noir))
            alea = random.Random(6)
            for _ in range(46 if detail else 20):  # peau granuleuse
                px, py = alea.uniform(-9, 9), alea.uniform(-8.6, -2)
                if (px / 10) ** 2 + ((py + 5) / 4.6) ** 2 < 0.9:
                    ovale(
                        px,
                        py,
                        0.36,
                        0.26,
                        rgba(alea.choice((clair, "#1A2824", "#C9D08A")), 180),
                    )
            trait(
                trace((-10.4, -4.9), (-6.4, -3.2, -0.6, -4.6), ferme=False),
                "#141E1C",
                0.3,
            )
            for px, py, r in ((-5.0, -9.2, 1.75), (-9.0, -8.4, 1.0)):
                ovale(px, py, r, r, clair)
                ovale(
                    px, py, r * 0.82, r * 0.82, radial(px, py, r, "#FFD98A", "#C8843E")
                )
                ovale(px, py, r * 0.52, r * 0.44, "#0A0810")
                ovale(px - r * 0.2, py - r * 0.24, r * 0.17, r * 0.17, "#FFFFFF")
            for pts in (
                [(-3.6, -3.0), (-6.4, -1.6), (-7.6, 0.4)],
                [(-0.6, -2.8), (-2.2, -1.2), (-2.2, 0.6)],
            ):
                remplir(ruban(lisser(pts, 6), (2.0, 1.5, 0.9)), vert)
                hx, hy = pts[2]
                for a in (200, 165, 130, 95):
                    ligne(
                        hx,
                        hy,
                        hx + 1.8 * math.cos(math.radians(a)),
                        hy + 0.9 * math.sin(math.radians(a)),
                        vert,
                        0.42,
                    )

    # 1.8 -- Tortue luth -------------------------------------------------------

    def luth(x, y, e, angle):
        with repere(x, y, e, angle):
            halo(0, 1.6, 12, 2.4, "#0A0614", 200)
            for pts, l in (
                ([(-5, 1), (-8.0, 5.4), (-4.4, 9.0)], (2.4, 2.4, 0.3)),
                ([(-5, -2.4), (-8.6, -5.6), (-5.6, -8.6)], (2.2, 2.0, 0.3)),
                ([(8, 2), (10.6, 4.4), (12.4, 4.6)], (1.7, 1.4, 0.3)),
                ([(8, -2.4), (10.6, -4.0), (12.4, -3.6)], (1.5, 1.2, 0.3)),
            ):
                remplir(
                    ruban(lisser(pts, 7), l), degrade(0, -8, 0, 9, "#4A566E", "#232A40")
                )
            ovale(
                -9.4,
                -0.6,
                2.6,
                1.9,
                radial(-10, -1.4, 3.4, "#8E9AB4", "#3A4460", "#1E2438"),
            )
            ovale(-10.6, -1.0, 0.4, 0.36, "#05040A")
            carapace = trace(
                (-7.4, -0.6),
                (-5.4, -5.6, 1.4, -5.2),
                (8.4, -4.4, 12.4, -0.2),
                (8.0, 4.2, 1.0, 4.6),
                (-5.4, 4.6, -7.4, -0.6),
            )
            remplir(carapace, radial(-1, -3, 13, "#8EA0C4", "#4A5A7E", "#232A44"))
            with decoupe(carapace):
                for k in range(-3, 4):  # carènes longitudinales
                    courbe(
                        -7.4,
                        -0.6,
                        1.4,
                        k * 2.0,
                        12.4,
                        -0.2,
                        "#A9BCD9" if k % 2 == 0 else "#2A3450",
                        0.36,
                    )
                alea = random.Random(8)
                for _ in range(46 if detail else 20):
                    ovale(
                        alea.uniform(-6, 10),
                        alea.uniform(-4.6, 4),
                        0.26,
                        0.2,
                        "#E9F0FA",
                    )

    # 1.9 -- Drapeau -----------------------------------------------------------

    def drapeau():
        l, h = 19.5, 13.0
        with cadre_drapeau(l, h):
            for i, c in enumerate(("#3E9A00", "#FFFFFF", "#E32118")):
                painter.fillRect(QRectF(0, i * h / 3, l, h / 3 + 0.05), QColor(c))
            remplir(trace((0, 0), (l / 4, h / 2), (0, h)), "#0073CE")
            painter.translate(l / 2, h / 2)
            for k in range(6):
                x = -1.45 + k * 0.58
                remplir(etoile(x, -1.72 - 0.1 * (1 - (x / 1.45) ** 2), 0.27), "#FFD700")
            ecu = trace(
                (-1.05, -1.3),
                (1.05, -1.3),
                (1.05, 0.7),
                (1.0, 1.24, 0, 1.4),
                (-1.0, 1.24, -1.05, 0.7),
            )
            remplir(ecu, "#DDDDDD")
            trait(ecu, "#3A3A3A", 0.07)
            remplir(
                trace((-0.16, 1.0), (-0.12, -0.3), (0.12, -0.3), (0.16, 1.0)), "#8E5A2E"
            )
            for x, y, r in (
                (-0.42, -0.5, 0.36),
                (0.42, -0.5, 0.36),
                (0, -0.74, 0.42),
                (0, -0.4, 0.34),
            ):
                ovale(x, y, r, r * 0.76, "#009A22")
            trait(trace((-1.4, 1.2), (0, 2.3, 1.4, 1.2), ferme=False), "#FFFFFF", 0.42)
            trait(trace((-1.4, 1.2), (0, 2.3, 1.4, 1.2), ferme=False), "#3A3A3A", 0.09)

    # 1.10 -- Composition ------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        pic()
        foret()
        cathedrale(21, 66, 0.86)
        cascades()
        fromager()
        volee(((48, 30, 0.6), (51, 28.8, 0.5), (45.4, 29, 0.45)), "#3E6E7E")
        luth(54, 93.6, 0.92, 8)
        goliath(17.6, 95.4, 1.06, 1)
        drill(79, 95.4, 1.04, 1)
        assombrir_bords("#0C1A34", 95)
        drapeau()
    finally:
        painter.restore()
