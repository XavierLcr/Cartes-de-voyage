################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.139 – Maldives                                                           #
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


def draw_maldives_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    Le 17 octobre 2009, le gouvernement des Maldives a tenu un conseil des ministres au
    fond de la mer, en combinaison de plongée, pour alerter sur la montée des eaux : le
    pays culmine à deux mètres et demi. La table est posée sur le sable, on signe un appel
    à réduire les émissions, on vote par signes de plongeur, et une raie manta préside la
    séance. En surface : villas sur pilotis, cocotiers et dhoni à la proue recourbée. La
    frise reprend la laque « laajehun », rouge, noire et jaune.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (52, 10)
    SURFACE = 28.0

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

    # 1.2 -- Ciel, île et villas -----------------------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, SURFACE + 1),
            degrade(0, 0, 0, SURFACE, "#1E7ED2", "#5EC2F2", "#C2F2F2", "#FFF6DC"),
        )
        x, y = SOLEIL
        halo(x, y, 32, 24, "#FFF6CE", 210)
        rayons(x, y, 22, 60, "#FFFFFF", 52)
        ovale(x, y, 4.2, 4.2, radial(x, y, 4.2, "#FFFFFF", "#FFFBD8", "#FFE28E"))
        alea = random.Random(26)
        for px, py, l, h in ((38, 13, 6, 2.0), (74, 7.4, 8, 2.6), (95, 14, 7, 2.2)):
            nuage(px, py, l, h, "#FFFFFF", "#FFF6E8", "#A8DCEE", alea, 22)

    def ile():
        alea = random.Random(1190)
        remplir(
            trace(
                (22, SURFACE + 1),
                (30, SURFACE - 2.0, 40, SURFACE - 1.9),
                (50, SURFACE - 1.8, 57, SURFACE + 1),
            ),
            degrade(0, SURFACE - 2, 0, SURFACE + 1, "#FFFFFF", "#FFE9BE"),
        )
        for x in (30, 33, 36.4, 40, 43.6, 46.8):
            feuillu(
                x, SURFACE - 2.4, 2.2, 1.3, "#1E7E5A", "#3EB26A", "#C2EE7E", alea, 0.5
            )
        for x, hx, hy, e, g in (
            (32, -1.6, -7.4, 0.42, 1),
            (36, 1.0, -9.2, 0.5, 2),
            (40.4, 2.4, -8.0, 0.46, 3),
            (45.4, 3.2, -6.4, 0.4, 4),
        ):
            palmier(
                x,
                SURFACE - 1.8,
                x + hx,
                SURFACE - 1.8 + hy,
                e,
                g,
                ("#1E6E4E", "#3EA85E", "#B2E86E"),
            )

    def villas():
        """Bungalows à toit de palmes, pilotis visibles sous l'eau."""
        alea = random.Random(5)
        for x in (62.4, 74.8, 87.8, 97.6):  # pilotis
            for dx in (0.6, 3.6, 6.6):
                ligne(x + dx, SURFACE - 4, x + dx, SURFACE + 8, "#8E6A52", 0.62)
                ligne(x + dx, SURFACE, x + dx, SURFACE + 8, rgba("#2E9EC2", 130), 0.62)
        remplir(
            rect(56, SURFACE - 4.4, 46, 0.9),
            degrade(0, SURFACE - 4.4, 0, SURFACE - 3.5, "#F2CE9E", "#A8765A"),
        )
        for x in (60.6, 73.0, 86.0, 98.0):
            remplir(
                rect(x + 0.8, SURFACE - 8.4, 7.4, 4.2),
                degrade(x, 0, x + 8, 0, "#FFF6E2", "#E2BE96", "#A87E66"),
            )
            remplir(
                rect(x + 2.0, SURFACE - 7.6, 2.6, 3.4),
                degrade(0, SURFACE - 7.6, 0, SURFACE - 4.2, "#5EB2CE", "#D8FFFA"),
            )
            ligne(x + 3.3, SURFACE - 7.6, x + 3.3, SURFACE - 4.2, "#FFFFFF", 0.2)
            toit = trace(
                (x - 0.6, SURFACE - 7.8),
                (x + 2.6, SURFACE - 10.4, x + 4.4, SURFACE - 14.0),
                (x + 6.4, SURFACE - 10.4, x + 9.6, SURFACE - 7.8),
                (x + 4.5, SURFACE - 7.0, x - 0.6, SURFACE - 7.8),
            )
            remplir(toit, degrade(x, 0, x + 9, 0, "#F2CE8E", "#C28E5A", "#7E5242"))
            with decoupe(toit):
                for _ in range(nombre(34)):
                    px = alea.uniform(x, x + 9)
                    py = alea.uniform(SURFACE - 13, SURFACE - 8)
                    ligne(
                        px,
                        py,
                        px + 0.12 * (px - x - 4.5),
                        py + 1.6,
                        rgba(alea.choice(("#FFEAB8", "#6E4236")), 140),
                        0.16,
                    )

    def dhoni(x, y, e):
        """Barque maldivienne à haute proue recourbée."""
        with repere(x, y, e):
            ligne(1.0, -2, 1.0, -14, "#6E4232", 0.5)
            remplir(
                trace((1.4, -13.6), (9.6, -8, 8.8, -3.0), (4, -3.6, 1.4, -3.2)),
                degrade(1, 0, 9, 0, "#FFFFFF", "#FFE2C2", "#F2A28E"),
            )
            coque = trace(
                (-13.6, -9.4),
                (-11.4, -3.6, -6.4, -2.6),
                (0, -1.6, 11.6, -3.4),
                (10.4, 0.6, 7.6, 1.6),
                (-5.4, 1.6),
                (-11.4, 0.4, -13.6, -9.4),
            )
            remplir(coque, degrade(-13, 0, 11, 0, "#8E4E32", "#D8925A", "#A8623E"))
            courbe(-10.6, -2.6, 0, 0.2, 11, -2.4, "#FFFFFF", 0.44)
            passant(6.0, -2.4, 0.86, "#E2283E", "#2E4E8E", "#8E5A3E", "#1E1420", False)

    # 1.3 -- Lagon -------------------------------------------------------------

    def lagon():
        painter.fillRect(
            QRectF(0, SURFACE, 100, 101 - SURFACE),
            degrade(
                0, SURFACE, 0, 94, "#9EF6EA", "#3ED2DE", "#129EC6", "#0E6AA6", "#123E7E"
            ),
        )
        with decoupe(rect(-1, SURFACE, 102, 70)):
            for x1, x2, l, a in (
                (20, 2, 5, 80),
                (36, 28, 6, 100),
                (52, 54, 8, 120),
                (66, 78, 6, 95),
                (84, 104, 6, 80),
            ):
                remplir(
                    trace(
                        (x1, SURFACE),
                        (x1 + l * 0.6, SURFACE),
                        (x2 + 2.4 * l, 90),
                        (x2, 90),
                    ),
                    degrade(0, SURFACE, 0, 84, rgba("#FFFFFF", a), rgba("#FFFFFF", 0)),
                )
        houle = [
            (x, SURFACE + 0.7 * math.sin(0.42 * x) + 0.3 * math.sin(1.1 * x))
            for x in range(-2, 104, 2)
        ]
        trait(trace(*lisser(houle, 3), ferme=False), "#FFFFFF", 0.7)
        trait(
            trace(*[(x, y + 1.2) for x, y in lisser(houle, 3)], ferme=False),
            rgba("#FFFFFF", 110),
            0.5,
        )
        sable = trace(
            (-2, 101),
            (-2, 80),
            (16, 76.6, 36, 78.4),
            (62, 80.4, 80, 77.4),
            (94, 75.6, 103, 78.6),
            (103, 101),
        )
        remplir(sable, degrade(0, 77, 0, 94, "#F2FAD8", "#B2DED2", "#5EA8BE"))
        with decoupe(sable):
            for k in range(9):
                courbe(
                    -2 + 13 * k,
                    82 + 1.4 * (k % 4),
                    5 + 13 * k,
                    80.4 + 1.4 * (k % 4),
                    12 + 13 * k,
                    82.4 + 1.4 * (k % 4),
                    rgba("#FFFFFF", 150),
                    0.4,
                )

    def bulles(x, y, n, alea, h=20.0):
        for k in range(n):
            t = (k + alea.random()) / n
            r = 0.35 + 0.75 * t * alea.random()
            px, py = (
                x + 1.6 * math.sin(5 * t + x) * (0.4 + t) + alea.uniform(-0.5, 0.5),
                y - h * t,
            )
            if py < SURFACE + 2:
                continue
            ovale(px, py, r, r, rgba("#E2FFFF", 120))
            trait(
                trace((px - r, py), (px - r, py - r, px, py - r), ferme=False),
                "#FFFFFF",
                0.16,
            )

    def raie_manta(x, y, e):
        """Vue par-dessous : ventre blanc, fentes branchiales, taches propres à chaque individu."""
        dos, ventre, ombre = "#1E3E6E", "#FFFFFF", "#9EC2DA"
        alea = random.Random(8)
        with repere(x, y, e, -12):
            courbe(1, 9, 3.4, 16, 0.4, 24, dos, 0.5)
            corps = trace(
                (0, -9.0),
                (5.0, -8.8, 8.6, -6.2),
                (17, -5.6, 25.4, -13.4),
                (27.6, -13.6, 26.4, -10.4),
                (21, 0.6, 8.0, 5.6),
                (4.0, 7.6, 1.0, 11.0),
                (0, 11.6, -1.0, 11.0),
                (-4.0, 7.6, -8.0, 5.6),
                (-21, 1.6, -27.4, -4.4),
                (-28.6, -7.0, -26.0, -6.4),
                (-17, -3.6, -8.6, -6.2),
                (-5.0, -8.8, 0, -9.0),
            )
            remplir(corps, degrade(-26, 0, 26, 0, "#D8EEF6", ventre, ventre, "#C2E2F0"))
            with decoupe(corps):
                for ep, a in ((4.6, 60), (3.0, 110), (1.5, 255)):
                    trait(corps, rgba(dos, a), ep)
                for s in (-1, 1):
                    for k in range(5):
                        courbe(
                            (2.2 + 0.2 * k) * s,
                            -3.4 + 1.5 * k,
                            (4.0 + 0.2 * k) * s,
                            -3.8 + 1.5 * k,
                            (5.6 - 0.24 * k) * s,
                            -2.6 + 1.5 * k,
                            "#5E8EB2",
                            0.4,
                        )
                    halo(16 * s, -3, 7, 4, ombre, 130)
                for _ in range(16):
                    ovale(
                        alea.gauss(0, 2.0),
                        alea.uniform(3, 8),
                        alea.uniform(0.2, 0.55),
                        alea.uniform(0.2, 0.45),
                        dos,
                    )
            for s in (-1, 1):  # nageoires céphaliques
                remplir(
                    trace(
                        (3.4 * s, -8.6),
                        (5.0 * s, -12.0, 3.6 * s, -14.6),
                        (5.4 * s, -14.0, 6.8 * s, -10.6),
                        (6.8 * s, -8.0, 5.6 * s, -7.0),
                    ),
                    degrade(0, -14.6, 0, -7.6, dos, "#4E7EA6", "#F2FAFC"),
                )
                ovale(7.6 * s, -6.6, 0.6, 0.55, "#0A1428")
                ovale(7.7 * s, -6.8, 0.2, 0.2, "#FFFFFF")
            remplir(
                trace((-3.4, -8.0), (0, -9.4, 3.4, -8.0), (0, -6.8, -3.4, -8.0)),
                "#2A5278",
            )

    # 1.4 -- Conseil des ministres ---------------------------------------------

    def ministre(x, y, e, teinte, geste, sens, graine):
        """Buste de plongeur : bouteille, gilet, masque, détendeur."""
        peau, noir, gris = "#A86A48", "#141C36", "#46567E"
        alea = random.Random(graine)
        with repere(x, y, e, 0, sens):
            remplir(
                trace(
                    (2.6, -13),
                    (2.6, -20.4),
                    (4.2, -22.2, 5.8, -20.4),
                    (5.8, -6),
                    (2.6, -6),
                ),
                degrade(2.6, 0, 5.8, 0, "#FFE27E", "#F2B22E", "#A8721E"),
            )
            remplir(rect(3.6, -23.2, 1.2, 1.6), "#8E9EB2")
            buste = trace(
                (-5.6, 1),
                (-6.2, -7, -5.2, -11.6),
                (-3.4, -13.8, 0, -13.8),
                (3.4, -13.8, 5.2, -11.6),
                (6.2, -7, 5.6, 1),
            )
            remplir(buste, degrade(-6, 0, 6, 0, gris, noir, "#0A1028"))
            for s in (-1, 1):  # gilet
                remplir(
                    trace(
                        (1.0 * s, -13.6),
                        (4.6 * s, -12.4),
                        (4.9 * s, -6, 4.6 * s, 1),
                        (1.7 * s, 1),
                        (1.4 * s, -7, 1.0 * s, -13.6),
                    ),
                    degrade(
                        -5,
                        0,
                        5,
                        0,
                        mix(teinte, "#FFFFFF", 0.3),
                        teinte,
                        mix(teinte, "#0A1428", 0.4),
                    ),
                )
                ligne(1.2 * s, -6.4, 4.8 * s, -6.4, noir, 0.7)
            # Tête
            remplir(rect(-1.5, -15.4, 3.0, 2.4), "#7E4A36")
            if graine in (38, 64):  # longue chevelure soulevée par le courant
                for k in range(13):
                    a = math.pi * (0.02 + 0.08 * k)
                    px, py = -3.4 * math.cos(a), -18.6 - 3.6 * math.sin(a)
                    courbe(
                        px,
                        py,
                        px - 2.6 + 0.2 * k,
                        py - 2.4,
                        px - 3.6 + 0.3 * k + alea.uniform(-0.4, 0.4),
                        py - 4.6 + 0.24 * abs(k - 6),
                        "#3E2230" if k % 3 else "#6E4246",
                        1.1,
                    )
            for k in range(11):  # cheveux flottants
                a = math.pi * (0.08 + 0.084 * k)
                px, py = -3.3 * math.cos(a), -18.4 - 3.4 * math.sin(a)
                courbe(
                    px,
                    py,
                    px * 1.1,
                    py - 1.0,
                    px * 1.16 + alea.uniform(-0.5, 0.7),
                    py - 1.9,
                    "#1E1420",
                    0.95,
                )
            teint = ("#C27E56", "#8E5640", "#D29468")[graine % 3]
            ovale(
                0,
                -18.0,
                3.6,
                4.2,
                degrade(
                    -3.6,
                    0,
                    3.6,
                    0,
                    mix(teint, "#FFE2B2", 0.3),
                    teint,
                    mix(teint, "#3E1E2E", 0.4),
                ),
            )
            remplir(
                trace(
                    (-3.6, -19.2),
                    (-3.4, -22.6, 0, -22.6),
                    (3.4, -22.6, 3.6, -19.2),
                    (0, -21.4, -3.6, -19.2),
                ),
                "#1E1420",
            )
            ligne(-3.7, -18.8, 3.7, -18.8, noir, 0.8)
            masque = trace(
                (-3.0, -20.6),
                (0, -21.2, 3.0, -20.6),
                (3.6, -18.8, 2.6, -17.0),
                (1.4, -16.4, 0, -17.6),
                (-1.4, -16.4, -2.6, -17.0),
                (-3.6, -18.8, -3.0, -20.6),
            )
            remplir(masque, degrade(0, -21, 0, -16.6, "#D8FFFF", "#7ED2EA"))
            for s in (-1, 1):
                ovale(1.4 * s, -18.8, 0.7, 0.62, "#FFFFFF")
                ovale(1.4 * s + 0.16, -18.7, 0.36, 0.42, "#1E1420")
            ligne(-2.4, -20.2, -1.4, -17.4, rgba("#FFFFFF", 170), 0.4)
            trait(masque, teinte, 0.62)
            ovale(0, -15.4, 1.35, 0.95, noir)
            ovale(0, -15.4, 0.7, 0.5, "#8E9EB2")
            trait(
                trace(
                    (1.0, -15.2),
                    (5.6, -13.6, 6.4, -17.0),
                    (6.6, -20.4, 4.4, -21.8),
                    ferme=False,
                ),
                noir,
                0.62,
            )
            # Bras
            if geste == "ok":
                pts, main = [
                    (-4.8, -11.6),
                    (-8.8, -7.4),
                    (-9.4, -11.6),
                    (-8.4, -15.0),
                ], (-8.3, -16.0)
            elif geste == "signe":
                pts, main = [(-4.8, -11.6), (-7.6, -6.2), (-5.4, -2.4), (-2.6, -1.8)], (
                    -1.6,
                    -1.9,
                )
            else:
                pts, main = [(-4.8, -11.6), (-8.0, -6.6), (-7.4, -2.2), (-4.6, -0.6)], (
                    -3.8,
                    -0.5,
                )
            bras = ruban(lisser(pts, 7), (1.8, 1.7, 1.4, 1.1))
            bras.addEllipse(QPointF(*pts[0]), 1.8, 1.8)
            bras.setFillRule(Qt.FillRule.WindingFill)
            remplir(bras, degrade(-9, 0, -3, 0, gris, noir))
            px, py = main
            ovale(px, py, 1.1, 1.0, peau)
            if geste == "ok":  # pouce et index joints
                trait(
                    trace(
                        *[
                            (
                                px - 0.9 + 0.75 * math.cos(math.tau * k / 12),
                                py - 1.1 + 0.75 * math.sin(math.tau * k / 12),
                            )
                            for k in range(12)
                        ]
                    ),
                    peau,
                    0.5,
                )
                for k in range(3):
                    ligne(
                        px + 0.1 + 0.42 * k,
                        py - 0.5,
                        px + 0.3 + 0.62 * k,
                        py - 2.9 + 0.3 * k,
                        peau,
                        0.52,
                    )
            elif geste == "signe":
                ligne(px - 0.2, py + 0.9, px + 1.4, py - 2.8, "#FFC23E", 0.42)
            autre = ruban(
                lisser([(4.8, -11.6), (7.6, -6.4), (6.0, -2.0), (2.8, -0.6)], 7),
                (1.8, 1.7, 1.4, 1.1),
            )
            autre.addEllipse(QPointF(4.8, -11.6), 1.8, 1.8)
            autre.setFillRule(Qt.FillRule.WindingFill)
            remplir(autre, degrade(3, 0, 8, 0, noir, gris))
            ovale(2.0, -0.6, 1.1, 0.9, peau)

    def table():
        """Table lestée, nappe et chevalets de séance."""
        remplir(
            trace((12.6, 81.4), (18, 76.6), (84, 76.6), (89.4, 81.4)),
            degrade(0, 76.6, 0, 81.4, "#FFFFFF", "#D8F2F2"),
        )
        nappe = trace(
            (12.6, 81.2),
            (89.4, 81.2),
            (88.4, 89.4),
            (80, 90.6, 70, 89.6),
            (60, 88.6, 51, 90.2),
            (40, 91.2, 30, 89.6),
            (20, 88.6, 13.6, 89.8),
        )
        halo(51, 90.4, 44, 2.0, "#0E4E7E", 200)
        remplir(nappe, degrade(0, 81, 0, 90, "#E2283E", "#B8142E", "#7E0E32"))
        with decoupe(nappe):
            for k in range(13):
                x = 14 + 6.2 * k
                remplir(
                    trace(
                        (x, 81),
                        (x + 1.4, 86, x - 0.6, 92),
                        (x + 2.0, 92),
                        (x + 2.6, 86, x + 1.6, 81),
                    ),
                    rgba("#4E0A2A" if k % 2 else "#FF8E7E", 80),
                )
            ligne(12, 82.2, 90, 82.2, "#FFD25E", 0.5)
        # Écusson au croissant et à l'étoile
        ovale(51, 86.0, 3.0, 3.0, "#FFD25E")
        ovale(51, 86.0, 2.5, 2.5, "#007E3A")
        croissant(50.6, 86.0, 1.6, 0.7, 0, 1.4, "#FFFFFF")
        remplir(etoile(51.7, 86.0, 0.8), "#FFFFFF")
        for x in (25.0, 38.0, 64.0, 77.0):  # chevalets
            remplir(
                trace(
                    (x - 2.9, 80.8), (x - 2.6, 78.2), (x + 2.6, 78.2), (x + 2.9, 80.8)
                ),
                "#FFFFFF",
            )
            for d, l in ((0.8, 1.7), (1.6, 1.2)):
                ligne(x - l, 78.2 + d, x + l, 78.2 + d, "#2E5E8E", 0.3)
        # Appel signé
        with repere(50.0, 78.8, 1, -3):
            remplir(
                trace((-4.0, 1.7), (-3.2, -1.7), (3.6, -1.7), (4.4, 1.7)), "#FFF6D8"
            )
            for k in range(4):
                ligne(
                    -2.8 - 0.14 * k,
                    -1.0 + 0.6 * k,
                    (2.6 if k < 3 else 0.2),
                    -1.0 + 0.6 * k,
                    "#5E6E8E",
                    0.18,
                )
            courbe(1.0, 1.1, 1.8, 0.2, 3.2, 1.0, "#C2203A", 0.24)

    # 1.5 -- Récif -------------------------------------------------------------

    def corail(x, y, e, sorte, c, alea):
        clair, fonce = mix(c, "#FFFFFF", 0.45), mix(c, "#1E1E5E", 0.4)
        with repere(x, y, e):
            if sorte == "branche":
                for k in range(9):
                    a = math.radians(-90 + 13 * (k - 4))
                    l = 7.4 - 0.4 * abs(k - 4)
                    px, py = l * math.cos(a), l * math.sin(a)
                    courbe(0, 0, 0.3 * px, 0.7 * py, px, py, c if k % 2 else fonce, 0.9)
                    for d in (-0.35, 0.35):
                        ligne(
                            0.62 * px,
                            0.7 * py,
                            0.62 * px + 2.0 * math.cos(a + d),
                            0.7 * py + 2.0 * math.sin(a + d),
                            clair if k % 2 else c,
                            0.62,
                        )
                    ovale(px, py, 0.6, 0.6, clair)
            elif sorte == "cerveau":
                forme = trace((-6, 0.6), (-6.6, -5.4, 0, -6.0), (6.6, -5.4, 6, 0.6))
                remplir(forme, degrade(-6, -6, 6, 0, clair, c, fonce))
                with decoupe(forme):
                    for k in range(6):
                        trait(
                            trace(
                                *lisser(
                                    [
                                        (-7 + 2 * i, -5.4 + 1.1 * k + 0.4 * (i % 2))
                                        for i in range(8)
                                    ],
                                    4,
                                ),
                                ferme=False
                            ),
                            rgba(fonce, 170),
                            0.32,
                        )
            else:
                for k in range(13):
                    px = -4.8 + 0.8 * k
                    courbe(
                        px * 0.7,
                        0,
                        px * 0.8 + alea.uniform(-0.6, 0.6),
                        -2.6,
                        px * 1.15,
                        -4.8 - alea.uniform(0, 1.4),
                        c if k % 2 else clair,
                        0.8,
                    )
                    ovale(px * 1.15, -5.4, 0.5, 0.5, "#FFE9F6")

    def poisson(x, y, e, sens, corps, bande, clown=False):
        with repere(x, y, e, 0, sens):
            remplir(trace((-2.6, 0), (-4.4, -1.8), (-3.9, 0), (-4.4, 1.8)), corps)
            forme = trace(
                (3.2, 0),
                (1.6, -2.3, -0.8, -1.8),
                (-2.4, -1.2, -3.0, 0),
                (-2.4, 1.2, -0.8, 1.8),
                (1.6, 2.3, 3.2, 0),
            )
            remplir(trace((1.2, -1.6), (-0.4, -3.2, -1.8, -1.2)), corps)
            remplir(forme, corps)
            with decoupe(forme):
                for px in (1.0, -1.4) if clown else (0.9, -0.4, -1.7):
                    ligne(px, -2.4, px - 0.2, 2.4, bande, 0.9 if clown else 0.6)
            ovale(2.2, -0.4, 0.4, 0.4, "#FFFFFF")
            ovale(2.3, -0.4, 0.22, 0.22, "#0A1028")

    def recif():
        alea = random.Random(350)
        corail(4.6, 92.4, 1.2, "cerveau", "#F2A23E", alea)
        corail(1.6, 84.6, 1.3, "branche", "#FF5E7E", alea)
        corail(10.4, 93.6, 0.86, "anemone", "#A86EF2", alea)
        corail(96.0, 92.6, 1.2, "cerveau", "#5ECE8E", alea)
        corail(97.4, 85.6, 1.3, "branche", "#B25EF2", alea)
        corail(89.6, 93.4, 0.9, "anemone", "#FF7E9E", alea)
        poisson(8.6, 88.0, 0.72, 1, "#FF7E2E", "#FFFFFF", True)
        poisson(13.4, 91.0, 0.56, -1, "#FF7E2E", "#FFFFFF", True)
        poisson(91.4, 88.0, 0.7, -1, "#FF7E2E", "#FFFFFF", True)

    def frise():
        """Laque des atolls : rinceaux incisés rouges et jaunes sur noir."""
        painter.fillRect(QRectF(0, 93.2, 100, 6.8), QColor("#1A0E18"))
        for y, h, c in (
            (93.2, 0.7, "#E2283E"),
            (94.0, 0.24, "#FFC82E"),
            (99.0, 0.24, "#FFC82E"),
            (99.3, 0.7, "#E2283E"),
        ):
            painter.fillRect(QRectF(0, y, 100, h), QColor(c))
        onde = [
            (x, 96.6 + 1.2 * math.sin(math.tau * x / 12.5)) for x in range(-2, 104, 2)
        ]
        trait(trace(*lisser(onde, 3), ferme=False), "#FFC82E", 0.36)
        for k in range(17):
            x = 6.25 * k + 3.1
            s = 1 if k % 2 else -1
            corolle(x, 96.6 - 0.5 * s, 1.35, 7, 10 * k, "#E2283E", "#FFC82E", 0.42)
            ovale(x, 96.6 - 0.5 * s, 0.34, 0.34, "#FFF6CE")
            for d in (-1, 1):
                with repere(x + 2.0 * d, 96.6 + 0.4 * s, 1, 34 * s * d):
                    remplir(
                        trace((-0.9, 0), (0, -0.75, 0.9, 0), (0, 0.75, -0.9, 0)),
                        "#FFC82E" if d > 0 else "#E2283E",
                    )

    def drapeau():
        l, h = 22.5, 15.0
        with cadre_drapeau(l, h):
            painter.fillRect(QRectF(0, 0, l, h), QColor("#D21034"))
            painter.fillRect(QRectF(l / 6, h / 4, 2 * l / 3, h / 2), QColor("#007E3A"))
            croissant(0.532 * l, 0.5 * h, 0.167 * h, 0.075 * h, 0, 0.167 * h, "#FFFFFF")

    # 1.6 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        ile()
        dhoni(21.0, 27.4, 0.62)
        villas()
        lagon()
        raie_manta(53.0, 45.0, 0.98)
        _alea = random.Random(17)
        for _x, _y, _e, _s, _c, _b in (
            (9, 44, 0.8, 1, "#FFD23E", "#1E3E8E"),
            (15, 48.6, 0.7, 1, "#FFD23E", "#1E3E8E"),
            (7, 52, 0.7, 1, "#FFD23E", "#1E3E8E"),
            (90, 49, 0.8, -1, "#4E6EF2", "#FFE27E"),
            (95, 54, 0.7, -1, "#4E6EF2", "#FFE27E"),
            (17, 40, 0.6, 1, "#FFD23E", "#1E3E8E"),
        ):
            poisson(_x, _y, _e, _s, _c, _b)
        for _x, _t, _g, _s in (
            (25.0, "#2EB2A2", "ok", 1),
            (38.0, "#F28E2E", "pose", 1),
            (64.0, "#E24E8E", "pose", -1),
            (77.0, "#5E7EF2", "ok", -1),
            (51.0, "#E2283E", "signe", 1),
        ):
            ministre(_x, 78.0, 0.94, _t, _g, _s, int(_x))
            bulles(_x + 1.4 * _s, 62.6, 8, _alea, 16.0)
        table()
        recif()
        assombrir_bords("#06224E", 100)
        frise()
        drapeau()
    finally:
        painter.restore()
