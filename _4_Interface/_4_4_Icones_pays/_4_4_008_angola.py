################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.008 – Angola                                                             #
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


def draw_angola_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    Couchant sur l'Angola : la palanca negra, antilope géante qu'on ne trouve qu'ici,
    encadre le soleil de ses cornes devant le rideau des chutes de Kalandula et les
    Pierres noires de Pungo Andongo. À droite, un touraco à huppe rouge et le
    Penseur, statuette tchokwée ; la frise reprend le tissu samakaka.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (44.0, 31.0)

    # 1.1 -- Outils ------------------------------------------------------------

    def nombre(n):
        """Nombre d'éléments de texture, adapté à la taille."""
        return max(4, int(n * densite))

    def rgba(couleur, alpha=255):
        q = QColor(couleur)
        q.setAlpha(max(0, min(255, int(alpha))))
        return q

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

    def oeil(x, y, r, iris, cerne="#14101A"):
        ovale(x, y, r * 1.25, r * 1.2, cerne)
        ovale(x, y, r, r, iris)
        ovale(x, y, r * 0.55, r * 0.58, "#0B0810")
        ovale(x - r * 0.35, y - r * 0.38, r * 0.27, r * 0.27, "#FFFFFF")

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

    # 1.2 -- Ciel --------------------------------------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 62),
            degrade(0, 0, 0, 50, "#4A1E72", "#A82E72", "#F0563E", "#FF9A36", "#FFD46A"),
        )
        halo(*SOLEIL, 52, 36, "#FFE88A", 235)
        rayons(*SOLEIL, 34, 120, "#FFF0B0", 52)
        ovale(*SOLEIL, 8.2, 8.2, "#FFE27A")
        ovale(
            *SOLEIL,
            7.5,
            7.5,
            radial(SOLEIL[0], SOLEIL[1] - 2, 9, "#FFFBE2", "#FFEA94", "#FFB43E")
        )
        alea = random.Random(1975)
        for x, y, l, h in (
            (66, 12, 12, 1.8),
            (30, 21, 7, 1.1),
            (90, 34, 12, 2.4),
            (62, 27, 6, 1.0),
        ):
            nuage(x, y, l, h, "#FFD98A", "#FF8A5E", "#9E3A76", alea, 26)
        volee(
            ((57, 17, 0.8), (60.6, 15, 0.65), (54.4, 14.2, 0.55), (62.8, 18, 0.5)),
            "#5E1E4E",
        )

    # 1.3 -- Pierres noires de Pungo Andongo -----------------------------------

    def piton(x, l, haut, bas, graine):
        """Monolithe arrondi, strié par la pluie et taché de lichens."""
        alea = random.Random(graine)
        forme = trace(
            (x - l, bas),
            (
                x - 1.06 * l,
                bas - 0.6 * (bas - haut),
                x - 0.98 * l,
                haut + 0.1 * (bas - haut),
                x - 0.36 * l,
                haut + 0.4,
            ),
            (x + 0.1 * l, haut - 0.8, x + 0.56 * l, haut + 0.8),
            (
                x + 1.1 * l,
                haut + 0.16 * (bas - haut),
                x + 1.0 * l,
                bas - 0.5 * (bas - haut),
                x + 1.06 * l,
                bas,
            ),
        )
        remplir(
            forme,
            degrade(x - l, 0, x + l, 0, "#3E2440", "#7E3E4A", "#D2744A", "#FFB064"),
        )
        with decoupe(forme):
            for _ in range(nombre(15 * l)):
                px = x + alea.uniform(-1, 1) * l
                y1 = haut + alea.uniform(0, 0.7) * (bas - haut)
                y2 = y1 + alea.uniform(0.15, 0.5) * (bas - haut)
                c = alea.choice(
                    ("#2E1A34", "#2E1A34", "#4E2A3E", "#F2B45A", "#E2703E", "#A8A24E")
                )
                courbe(
                    px,
                    y1,
                    px + alea.uniform(-0.5, 0.5),
                    (y1 + y2) / 2,
                    px + alea.uniform(-0.6, 0.6),
                    y2,
                    rgba(c, 120),
                    alea.uniform(0.2, 0.6),
                )
            for k in range(5):
                y = haut + (0.2 + 0.16 * k) * (bas - haut)
                courbe(x - l, y, x, y + 1.1, x + l, y - 0.4, rgba("#2E1A34", 80), 0.24)
        courbe(
            x + 0.5 * l,
            haut + 0.7,
            x + 1.06 * l,
            haut + 0.16 * (bas - haut),
            x + 0.98 * l,
            haut + 0.5 * (bas - haut),
            rgba("#FFDE9A", 210),
            0.36,
        )

    def pierres_noires():
        alea = random.Random(14)
        remplir(
            trace((-2, 56), (-2, 40), (12, 37, 30, 42), (40, 45), (40, 58)),
            degrade(0, 38, 0, 56, "#A84A5E", "#6E3A5A"),
        )
        piton(24.4, 3.2, 33.4, 52, 3)
        piton(3.4, 5.4, 25.6, 54, 5)
        piton(18.2, 4.8, 24.8, 54, 9)
        piton(11.0, 5.6, 20.8, 56, 2)
        frondaison(
            [
                (1, 53, 4.0),
                (8, 54.6, 3.8),
                (15, 54.0, 4.0),
                (22.4, 53.4, 3.8),
                (28.6, 52.4, 3.4),
            ],
            ("#2A3A34", "#4E6A36", "#8E9A3E", "#E2B84E"),
            alea,
            1.1,
        )

    # 1.4 -- Chutes de Kalandula -----------------------------------------------

    def levre(x):
        """Hauteur du bord des chutes, en fer à cheval."""
        return 45.4 + 1.7 * math.sin((x - 24) / 11) - 0.085 * max(0, x - 74)

    def chutes():
        alea = random.Random(105)
        xs = [22 + 2 * k for k in range(41)]
        falaise = trace((22, 74), *[(x, levre(x)) for x in xs], (104, 74))
        remplir(falaise, degrade(0, 44, 0, 68, "#7E4A56", "#4E3252", "#5E5A86"))
        with decoupe(falaise):
            # Nappes d'eau, séparées par des éperons de roche
            for x1, x2 in (
                (25, 31.4),
                (32.8, 40.4),
                (42.0, 53.0),
                (54.2, 60.8),
                (62.6, 73.6),
                (75.4, 82.0),
                (83.6, 103),
            ):
                pts = [
                    (x1 + (x2 - x1) * k / 6, levre(x1 + (x2 - x1) * k / 6) - 0.2)
                    for k in range(7)
                ]
                nappe = trace((x1 - 0.7, 72), *pts, (x2 + 0.7, 72))
                remplir(
                    nappe,
                    degrade(0, 44, 0, 68, "#FFF2D2", "#F2E2F2", "#C2D6F6", "#FFFFFF"),
                )
                for _ in range(nombre(6.5 * (x2 - x1))):
                    px = alea.uniform(x1 - 0.4, x2 + 0.4)
                    h1 = levre(px) + alea.uniform(-0.2, 11)
                    h2 = h1 + alea.uniform(4, 13)
                    courbe(
                        px,
                        h1,
                        px + alea.uniform(-0.2, 0.2),
                        (h1 + h2) / 2,
                        px + alea.uniform(-0.5, 0.5),
                        h2,
                        rgba(
                            alea.choice(
                                ("#FFFFFF", "#FFFFFF", "#FFE2B4", "#8EA8DE", "#A88EC2")
                            ),
                            190,
                        ),
                        alea.uniform(0.2, 0.66),
                    )
        # Forêt au bord du plateau
        boules = [
            (
                24 + 3.3 * k,
                levre(24 + 3.3 * k) - 1.6 - 0.7 * (k % 3 == 1),
                1.9 + 0.5 * (k % 2),
            )
            for k in range(24)
        ]
        frondaison(boules, ("#2A4A36", "#4E7A36", "#9EA83E", "#FFD25E"), alea, 0.9)
        for x, h in ((33.4, 3.0), (58.0, 3.4), (74.6, 4.4)):  # langues de verdure
            feuillu(
                x,
                levre(x) + 0.35 * h,
                1.4,
                0.7 * h,
                "#2A4A36",
                "#5E8A3A",
                "#C8B848",
                alea,
                0.8,
            )
        # Embruns
        for x, y, rx, ry, a in (
            (30, 66, 18, 7, 230),
            (52, 67, 20, 8, 235),
            (74, 66, 20, 9, 235),
            (94, 65, 18, 10, 235),
            (64, 60, 16, 6, 120),
            (88, 57, 13, 6, 110),
        ):
            halo(x, y, rx, ry, "#FFF6EE", a)
        for k, c in enumerate(
            ("#FF6E5E", "#FFC84E", "#8EE28E", "#6EB4F2")
        ):  # arc-en-ciel
            trait(
                trace(
                    (60 + 0.8 * k, 66),
                    (70, 40.5 + 1.7 * k, 90 - 0.8 * k, 64),
                    ferme=False,
                ),
                rgba(c, 100),
                0.85,
            )

    # 1.5 -- Savane ------------------------------------------------------------

    def savane():
        alea = random.Random(1909)
        remplir(
            rect(20, 64.6, 82, 12),
            degrade(0, 64.6, 0, 74, "#FFF2EE", "#B8C2EE", "#6E86CE"),
        )  # rivière
        vagues(66, 74, ("#FFFFFF", "#FFE2C8", "#5E6EBE"), alea, 60, 24, 101)
        for x, y, rx, ry, a in (
            (30, 65, 16, 4, 255),
            (50, 65.4, 18, 4, 255),
            (72, 65, 18, 4.4, 255),
            (93, 64.6, 17, 4.6, 255),
        ):
            halo(x, y, rx, ry, "#FFFAF4", a)
        sol = trace(
            (-2, 96),
            (-2, 60.4),
            (12, 60.0, 24, 65.0),
            (40, 73.4, 62, 72.6),
            (84, 72.2, 102, 70.0),
            (102, 96),
        )
        remplir(sol, degrade(0, 61, 0, 95, "#FFC45A", "#F2983E", "#C8602E", "#8E3E2E"))
        courbe(24, 65.0, 40, 73.4, 62, 72.6, rgba("#FFF0B8", 200), 0.5)
        courbe(62, 72.6, 84, 72.2, 102, 70.0, rgba("#FFF0B8", 200), 0.5)
        halo(46, 77, 34, 6, "#FFE896", 170)
        frondaison(
            [
                (20.4, 53.4, 3.4),
                (24.2, 56.6, 3.0),
                (21.0, 59.6, 3.6),
                (25.8, 61.8, 2.8),
                (16, 60.0, 3.4),
            ],
            ("#2A3A34", "#4E6A36", "#8E9A3E", "#E2B84E"),
            alea,
            1.1,
        )
        for x, y, rx, ry in (
            (4, 62.6, 4.0, 2.2),
            (10.6, 62.4, 3.0, 1.7),
            (95, 71.4, 4.4, 1.8),
            (70, 72.8, 3.0, 1.2),
        ):
            feuillu(x, y, rx, ry, "#3E4A2E", "#7E8A36", "#F2C24E", alea, 0.9)
        herbes(
            420,
            (-2, 73, 102, 95),
            4.4,
            ("#FFE28A", "#F2A83E", "#C8642E", "#8E3E2E", "#FFCB5E"),
            alea,
            0.5,
        )

    def termitiere(x, y, e):
        alea = random.Random(33)
        with repere(x, y, e):
            halo(0, 0.4, 6.4, 1.1, "#5E2A2E", 170)
            forme = trace(
                (-4.4, 0.4),
                (-3.8, -4, -2.6, -5.6),
                (-2.2, -9.6, -0.6, -11.6),
                (0.6, -13.4, 1.2, -9.8),
                (2.6, -7.4, 2.8, -4.6),
                (4.6, -2.6, 4.6, 0.4),
            )
            remplir(forme, degrade(-4, 0, 4, 0, "#FFA85A", "#C8623E", "#7E3238"))
            with decoupe(forme):
                for _ in range(nombre(46)):
                    px, py = alea.uniform(-4, 4), alea.uniform(-12, 0)
                    courbe(
                        px,
                        py,
                        px + 0.3,
                        py + 0.8,
                        px - 0.1,
                        py + 1.7,
                        rgba(alea.choice(("#FFD08A", "#6E2A34")), 130),
                        0.24,
                    )

    # 1.6 -- Palanca negra -----------------------------------------------------

    def palanca(x, y, e):
        """Hippotrague géant, tourné vers la droite, un antérieur levé."""
        noir, brun, chaud, blanc = "#1E121E", "#3A1E2A", "#8E3E32", "#FFF6E6"
        with repere(x, y, e):
            halo(0, 0.6, 24, 1.8, "#4E1E2A", 200)

            def patte(contour, sabot, fond):
                remplir(contour, fond)
                sx, sy, a = sabot
                with repere(sx, sy, 1, a):
                    remplir(
                        trace((-1.0, -0.2), (1.0, -0.2), (1.5, 1.5), (-1.2, 1.5)),
                        "#0E080E",
                    )

            # Membres du côté opposé
            patte(
                trace(
                    (-9.4, -16),
                    (-9.6, -9.6),
                    (-7.9, -7.6),
                    (-8.6, -1.4),
                    (-6.8, -1.4),
                    (-5.7, -7.8),
                    (-4.0, -15),
                ),
                (-7.7, -1.4, 0),
                "#2E1826",
            )
            patte(
                trace(
                    (5.0, -15),
                    (5.6, -8.2),
                    (5.4, -1.4),
                    (7.1, -1.4),
                    (7.9, -8.2),
                    (9.6, -15),
                ),
                (6.3, -1.4, 0),
                "#2E1826",
            )
            # Queue
            remplir(
                ruban(
                    lisser(
                        [(-13.4, -22.4), (-16.0, -19.0), (-15.6, -13.0), (-16.6, -8.6)],
                        9,
                    ),
                    (1.0, 0.6, 0.55, 0.5),
                ),
                brun,
            )
            remplir(
                trace(
                    (-15.9, -11.4),
                    (-18.6, -7.0, -17.0, -3.0),
                    (-14.6, -6.4, -14.9, -11.4),
                ),
                noir,
            )
            corps = trace(
                (-13.2, -22.4),
                (-11.4, -26.2, -5.0, -25.4),
                (0.6, -25.0, 4.2, -27.8),
                (8.0, -31.0, 11.4, -36.6),
                (17.4, -34.4),
                (15.6, -29.0, 14.2, -23.6),
                (13.2, -17.6, 9.4, -14.6),
                (4.0, -12.4, -3.0, -13.4),
                (-7.0, -14.0, -10.6, -13.4),
                (-15.6, -16.2, -13.2, -22.4),
            )
            remplir(corps, degrade(-12, -26, 6, -12, chaud, brun, noir, noir))
            with decoupe(corps):
                halo(-6, -26.4, 11, 4.2, "#F2903E", 150)
                halo(6, -29.0, 6, 5.4, "#D2683A", 120)
                ovale(-13.8, -17.8, 1.9, 4.6, blanc)
                courbe(-9.8, -13.2, -3, -11.8, 5.4, -13.4, blanc, 1.9)
                courbe(2.8, -25, 0.4, -20, 3.4, -15.2, rgba("#8E3E32", 110), 0.8)
                courbe(-8.6, -24, -5.2, -19, -7.8, -14.6, rgba("#8E3E32", 100), 0.8)
            pelage(
                [(-12, -24.6), (-5, -25.0), (2, -25.8)],
                1.6,
                1.3,
                -0.7,
                0.55,
                ("#F2A05A", "#5E2A2E", noir),
                0.18,
                8,
                90,
            )
            # Membres du premier plan
            patte(
                trace(
                    (-13.9, -20),
                    (-14.6, -13.6, -12.4, -10.4),
                    (-11.0, -8.4),
                    (-11.8, -1.4),
                    (-9.9, -1.4),
                    (-8.8, -8.6),
                    (-7.0, -12.6, -4.4, -18),
                ),
                (-10.9, -1.4, 0),
                degrade(-14, 0, -5, 0, chaud, brun, noir),
            )
            remplir(
                trace(
                    (-12.6, -21), (-14.0, -14, -10.6, -11.6), (-7.4, -12.6, -3.0, -19)
                ),
                degrade(0, -20, 0, -12, rgba(brun, 0), brun, brun),
            )
            patte(
                trace(
                    (8.2, -19),
                    (13.6, -20.5),
                    (15.2, -15.6, 18.6, -13.6),
                    (19.3, -12.2),
                    (17.4, -7.6),
                    (15.7, -7.9),
                    (16.3, -11.6),
                    (11.0, -12.4, 8.2, -19),
                ),
                (16.5, -7.7, 18),
                degrade(9, 0, 19, 0, noir, brun),
            )
            # Crinière dressée
            alea = random.Random(6)
            for k in range(nombre(60)):
                t = k / max(1, nombre(60) - 1)
                px, py = 0.6 + 11.6 * t, -25.7 - 10.8 * t**1.25
                courbe(
                    px,
                    py + 0.9,
                    px - 0.5,
                    py - 0.6,
                    px - 1.5 - 0.7 * t,
                    py - 1.5 + alea.uniform(-0.4, 0.4),
                    alea.choice((noir, noir, "#5E2A2E", "#D2703E")),
                    0.42,
                )
            # Tête
            with repere(14.4, -34.6, 1.0, 27):
                remplir(
                    trace(
                        (-1.6, -1.6), (-4.6, -4.4, -6.8, -3.2), (-6.0, -0.4, -1.8, 0.8)
                    ),
                    noir,
                )
                remplir(
                    trace(
                        (-2.2, -1.2), (-4.4, -3.2, -6.0, -2.6), (-5.0, -0.8, -2.0, 0.1)
                    ),
                    "#E29A72",
                )
                tete = trace(
                    (-3.0, -1.6),
                    (-1.0, -3.5, 2.0, -2.9),
                    (6.0, -2.1, 9.2, -1.3),
                    (11.0, -0.5, 10.6, 1.3),
                    (9.8, 2.9, 7.4, 2.5),
                    (3.6, 2.7, 1.0, 3.7),
                    (-3.4, 3.4, -3.0, -1.6),
                )
                remplir(tete, degrade(0, -3, 0, 3.4, "#6E2E32", noir, noir))
                with decoupe(tete):
                    remplir(
                        trace(
                            (6.6, 3.4), (7.4, 1.0, 9.0, 0.9), (11.4, 1.0), (11.4, 3.6)
                        ),
                        blanc,
                    )
                    remplir(
                        trace((2.4, -0.7), (4.6, -0.7, 6.6, 0.3), (4.6, 0.5, 2.6, 0.1)),
                        blanc,
                    )
                    courbe(-1.2, 3.2, 1.8, 2.0, 5.6, 2.2, rgba("#8E3E32", 170), 0.5)
                ovale(9.9, -0.2, 0.42, 0.34, "#060306")
                courbe(8.0, 1.7, 9.4, 1.9, 10.5, 1.3, "#3A1E2A", 0.24)
                oeil(1.0, -0.7, 0.72, "#A8562E")
                courbe(-0.1, -1.5, 1.0, -1.9, 2.1, -1.1, "#0E060E", 0.3)
            # Cornes annelées
            for dx, ton in (
                (-1.7, ("#2A1622", "#5E3230")),
                (0, ("#3A1E26", "#C87A4A")),
            ):
                axe = lisser(
                    [
                        (14.8 + dx, -36.6),
                        (16.8 + dx, -43.0),
                        (13.4 + dx, -50.4),
                        (5.0 + dx, -54.6),
                        (-5.6 + dx, -53.0),
                        (-12.4 + dx, -47.4),
                    ],
                    12,
                )
                remplir(ruban(axe, (1.7, 1.5, 1.3, 1.05, 0.7, 0.12)), ton[0])
                remplir(ruban(axe, (1.7, 1.5, 1.3, 1.05, 0.7, 0.12), 0.15, 0.9), ton[1])
                if dx == 0:
                    remplir(
                        ruban(axe, (1.7, 1.5, 1.3, 1.05, 0.7, 0.12), 0.6, 0.95),
                        "#FFCB7E",
                    )
                for i in range(2, 44, 2):
                    (xa, ya), (xb, yb) = axe[i], axe[i + 1]
                    d = math.hypot(xb - xa, yb - ya) or 1
                    r = 1.62 - 0.02 * i
                    nx, ny = -(yb - ya) / d * r, (xb - xa) / d * r
                    ligne(xa - nx, ya - ny, xa + nx, ya + ny, rgba("#1E0E18", 190), 0.3)

    # 1.7 -- Touraco à huppe rouge ---------------------------------------------

    def touraco(x, y, e):
        with repere(x, y, e, 0, -1):
            for k in range(4):
                plume(
                    -3.0,
                    1.4,
                    118 - 5 * k,
                    11.4 - 0.5 * k,
                    1.3,
                    ("#1E5E6E", "#2E8A8E", "#1E6E5E", "#3EA88E")[k],
                    "#0E3A4E",
                )
            corps = trace(
                (4.4, -7.6),
                (6.2, -3.8, 4.2, -0.2),
                (1.6, 3.6, -2.6, 3.4),
                (-4.8, 1.4, -2.8, -2.4),
                (-0.6, -5.8, 0.6, -8.4),
            )
            remplir(corps, degrade(4, -8, -3, 3, "#A8E25E", "#3EA84E", "#1E6E4E"))
            aile = trace(
                (0.2, -4.4),
                (3.2, -3.0, 1.6, 0.4),
                (-1.4, 3.0, -5.4, 4.8),
                (-4.4, -0.8, 0.2, -4.4),
            )
            remplir(
                aile, degrade(1, -4, -4, 4, "#3E9E6E", "#1E6E7E", "#C8203E", "#E2304A")
            )
            for k in range(5):
                courbe(
                    0.4 - 0.5 * k,
                    -2.6 + 1.0 * k,
                    -1.4 - 0.5 * k,
                    -0.6 + 1.0 * k,
                    -4.2 - 0.2 * k,
                    1.8 + 0.5 * k,
                    rgba("#0E4A4E", 170),
                    0.24,
                )
            # Tête blanche, huppe cramoisie, bec jaune
            remplir(
                trace(
                    (-0.9, -8.2),
                    (-2.2, -11.4, 0.4, -14.6),
                    (2.4, -15.8, 4.6, -13.6),
                    (5.4, -12.4, 5.6, -10.6),
                    (2, -9.2, -0.9, -8.2),
                ),
                degrade(0, -15, 3, -8, "#FF6E5E", "#E2203E", "#9E1236"),
            )
            for k in range(5):
                courbe(
                    0.4 + 0.8 * k,
                    -9.6,
                    -0.4 + 0.9 * k,
                    -11.8,
                    0.6 + 0.9 * k,
                    -14.0 + 0.1 * k,
                    rgba("#7E0E2E", 150),
                    0.24,
                )
            ovale(2.9, -9.0, 2.9, 2.4, degrade(0, -11, 0, -7, "#FFFFFF", "#D9E2EE"))
            remplir(
                trace((5.2, -10.6), (7.8, -10.6, 8.4, -8.0), (7.2, -7.6, 5.3, -7.7)),
                degrade(0, -10.6, 0, -7.6, "#FFE24E", "#F2923E"),
            )
            ligne(5.4, -8.8, 8.2, -8.3, "#B85E2E", 0.18)
            oeil(3.6, -9.4, 0.62, "#8E3A2E", "#D2304A")
            for px in (0.4, -1.4):
                courbe(px, 3.0, px + 0.2, 3.9, px + 0.9, 4.5, "#3A2A34", 0.55)

    def branche_touraco():
        alea = random.Random(8)
        branche(
            [(104, 38.0), (95, 39.4), (86, 37.4), (77.6, 38.6)],
            (1.5, 1.1, 0.8, 0.35),
            "#3A1E2A",
            "#7E4236",
            "#F2A05A",
            4,
        )
        branche(
            [(91, 38.8), (87, 42.0), (82, 43.0)],
            (0.7, 0.5, 0.2),
            "#3A1E2A",
            "#7E4236",
            "#F2A05A",
            5,
        )
        for x, y, a in (
            (78, 38.4, 196),
            (80.6, 38.0, 128),
            (82, 43.0, 186),
            (84, 42.6, 96),
            (87, 41.6, 60),
            (96, 39.6, 74),
            (99, 39.0, 110),
            (101, 37.6, 300),
            (98, 38.4, 252),
            (93, 39.2, 50),
        ):
            feuille(
                x,
                y,
                a,
                alea.uniform(4.4, 5.8),
                1.3,
                alea.choice(("#4E8A3A", "#7EA83E", "#2E6A3E")),
                "#E2D26E",
            )

    # 1.8 -- Le Penseur --------------------------------------------------------

    def penseur(x, y, e):
        """Statuette tchokwée assise, la tête entre les mains."""
        clair, moyen, sombre = "#F2A062", "#A84E32", "#4E1E22"
        with repere(x, y, e):
            halo(0, 0.4, 10, 1.4, "#4E1E22", 200)
            remplir(
                trace((-7.0, -2.8), (7.0, -2.8), (7.6, 0.6), (0, 1.5, -7.6, 0.6)),
                degrade(-7, 0, 7, 0, clair, moyen, sombre),
            )
            ligne(-7.0, -2.7, 7.0, -2.7, rgba("#FFD29A", 220), 0.4)
            for k in range(9):
                ligne(-6.0 + 1.5 * k, -1.9, -5.3 + 1.5 * k, 0, rgba(sombre, 170), 0.3)
            # Dos et bassin
            remplir(
                trace(
                    (-3.6, -2.8),
                    (-4.6, -9.6, -4.0, -15.4),
                    (0, -18.4, 4.0, -15.4),
                    (4.6, -9.6, 3.6, -2.8),
                ),
                degrade(0, -17, 0, -3, sombre, "#2E0E16"),
            )
            for s, c in ((1, ("#D27A4A", "#7E3230")), (-1, ("#FFBE80", moyen))):
                with repere(0, 0, 1, 0, s):

                    def membre(points, largeurs, fond):
                        forme = ruban(lisser(points, 8), largeurs)
                        trait(forme, sombre, 0.5)
                        remplir(forme, fond)

                    # Jambe repliée
                    membre(
                        [(0.9, -4.0), (3.2, -7.0), (6.0, -9.4)], (1.2, 1.5, 1.4), c[1]
                    )
                    membre(
                        [(6.2, -9.6), (5.2, -6.2), (4.2, -3.4)],
                        (1.5, 1.2, 0.9),
                        degrade(3.4, 0, 7.4, 0, c[1], c[0]),
                    )
                    remplir(
                        trace(
                            (1.6, -2.7), (1.7, -4.0, 4.0, -4.1), (5.4, -3.6, 5.4, -2.7)
                        ),
                        c[0],
                    )
                    # Bras : coude sur le genou, main contre la tempe
                    membre(
                        [(2.6, -15.6), (6.4, -14.6), (7.0, -11.0)],
                        (1.0, 1.1, 0.9),
                        c[1],
                    )
                    membre(
                        [(6.9, -10.6), (6.3, -14.8), (5.0, -19.0)],
                        (1.1, 0.9, 0.8),
                        degrade(5, 0, 8, 0, c[1], c[0]),
                    )
                    ovale(6.9, -10.8, 1.2, 1.1, c[0])
            # Tête
            tete = trace(
                (0, -26.4),
                (4.4, -26.4, 4.7, -21.4),
                (4.6, -16.6, 0, -14.0),
                (-4.6, -16.6, -4.7, -21.4),
                (-4.4, -26.4, 0, -26.4),
            )
            remplir(tete, degrade(-4.6, 0, 4.6, 0, clair, "#C8683E", sombre))
            coiffe = trace(
                (-4.9, -22.4),
                (-5.4, -27.8, 0, -29.6),
                (5.4, -27.8, 4.9, -22.4),
                (0, -25.6, -4.9, -22.4),
            )
            remplir(coiffe, degrade(-5, 0, 5, 0, "#8E3E2E", "#4E1E22", "#2E1018"))
            for k in range(-3, 4):
                courbe(
                    1.3 * k,
                    -23.9 + 0.13 * k * k,
                    1.5 * k,
                    -26.6,
                    0.7 * k,
                    -29.0 + 0.1 * k * k,
                    rgba("#F2A062", 170),
                    0.24,
                )
            for s in (-1, 1):
                remplir(
                    trace(
                        (0.7 * s, -20.8),
                        (2.2 * s, -22.4, 3.8 * s, -20.8),
                        (2.2 * s, -19.4, 0.7 * s, -20.8),
                    ),
                    degrade(0, -22.2, 0, -19.4, "#FFC88E", "#B85A3A"),
                )
                courbe(0.8 * s, -20.8, 2.2 * s, -20.3, 3.7 * s, -20.8, sombre, 0.3)
                courbe(0.5 * s, -21.9, 2.2 * s, -23.6, 4.0 * s, -21.9, sombre, 0.36)
                for k in range(4):  # doigts
                    x1, y1 = (3.7 + 0.45 * k) * s, -18.0 - 0.45 * k
                    x2, y2 = (3.6 + 0.42 * k) * s, -21.0 - 0.5 * k
                    ligne(x1, y1, x2, y2, sombre, 0.8)
                    ligne(x1, y1, x2, y2, ("#FFCB92", "#E28E5A")[(s + 1) // 2], 0.52)
            remplir(
                trace(
                    (-0.42, -21.6),
                    (0.42, -21.6),
                    (0.95, -18.6),
                    (0, -18.1, -0.95, -18.6),
                ),
                degrade(-1, 0, 1, 0, "#FFC08A", "#8E3E2E"),
            )
            remplir(
                trace((-1.4, -16.8), (0, -17.5, 1.4, -16.8), (0, -16.1, -1.4, -16.8)),
                sombre,
            )

    # 1.9 -- Frise samakaka ----------------------------------------------------

    def frise():
        remplir(rect(-1, 93.6, 102, 8), "#160C12")
        remplir(rect(-1, 93.6, 102, 0.5), "#FFC83E")
        p = 8.4
        for k in range(13):
            x = -1.0 + p * k
            fond = ("#D2202E", "#FFF6E2")[k % 2]
            remplir(rect(x + 0.25, 94.5, p - 0.5, 6), fond)
            a, b = ("#FFF6E2", "#160C12") if k % 2 == 0 else ("#160C12", "#D2202E")
            c = x + p / 2
            for j, t in enumerate((3.6, 2.7, 1.8, 0.9)):
                remplir(
                    trace(
                        (c - t, 97.4),
                        (c, 97.4 - 0.75 * t),
                        (c + t, 97.4),
                        (c, 97.4 + 0.75 * t),
                    ),
                    (a, b, "#FFC83E", b)[j],
                )
            for s in (-1, 1):
                for y in (95.2, 99.6):
                    remplir(
                        trace(
                            (c + 3.7 * s, y - 0.7),
                            (c + 3.7 * s, y + 0.7),
                            (c + 2.3 * s, y),
                        ),
                        b,
                    )

    # 1.10 -- Drapeau ----------------------------------------------------------

    def drapeau():
        l, h = 21.0, 14.0
        with cadre_drapeau(l, h):
            remplir(rect(0, 0, l, h / 2), "#CC092F")
            remplir(rect(0, h / 2, l, h / 2), "#000000")
            jaune = "#FFCB00"
            with repere(9.8, 6.5, 0.0553):
                arc = [
                    (60 * math.cos(math.radians(a)), 60 * math.sin(math.radians(a)))
                    for a in range(-82, 137, 6)
                ]
                trait(trace(arc[0], *arc[1:], ferme=False), jaune, 11)
                for a in range(-70, 135, 25):
                    t = math.radians(a)
                    ligne(
                        62 * math.cos(t),
                        62 * math.sin(t),
                        67 * math.cos(t),
                        67 * math.sin(t),
                        jaune,
                        9,
                    )
                remplir(etoile(7, -24, 22), jaune)
                remplir(
                    trace(
                        (-16, -4),
                        (-12, 8, 4, 18),
                        (76, 76),
                        (70, 84),
                        (-6, 36),
                        (-28, 20, -16, -4),
                    ),
                    jaune,
                )

    # 1.11 -- Composition ------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        pierres_noires()
        chutes()
        savane()
        termitiere(9.0, 76.0, 0.8)
        branche_touraco()
        touraco(88.6, 33.4, 0.94)
        palanca(37.0, 90.6, 1.13)
        penseur(83.4, 91.4, 0.98)
        herbes(
            150,
            (-2, 86, 102, 95),
            5.4,
            ("#FFE28A", "#F2A83E", "#D2743A", "#FFCB5E"),
            random.Random(4),
            0.5,
        )
        frise()
        assombrir_bords("#3E0E3E", 90)
        drapeau()
    finally:
        painter.restore()
