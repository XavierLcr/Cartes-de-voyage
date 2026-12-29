################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.026 – Belize                                                             #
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


def draw_belize_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    Le tapir de Baird, animal national du Belize, est un excellent nageur. Il s'offre donc le plus
    beau plongeoir du pays : la pyramide maya de Xunantunich, au-dessus du Grand Trou bleu, un
    gouffre rond de 300 mètres de large au milieu de la barrière de corail. Bombe, et on se bouche
    la trompe ! Maman tapir préfère le tuba, le bébé, rayé comme une pastèque, barbote dans sa
    bouée. Le jury : trois singes hurleurs perchés sur un îlot. À droite, le toucan à carène,
    oiseau national, et l'orchidée noire, fleur nationale. Frise de grecques mayas à degrés.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (64.0, 9.0)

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
            ux, _ = vers_soleil(x, y)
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

    # 1.2 -- Le ciel et la jungle ----------------------------------------------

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
            QRectF(0, 0, 100, 50),
            degrade(0, 0, 0, 42, "#FF9E7A", "#FFCE8A", "#FFF2B6", "#C2F2E2"),
        )
        halo(64, 9, 46, 32, "#FFFBD2", 240)
        rayons(64, 9, 22, 80, "#FFFFFF", 40)
        ovale(64, 9, 5.2, 5.2, "#FFFFF2")
        alea = random.Random(7)
        for x, y, l, h in (
            (44.0, 14.0, 9.0, 2.8),
            (92.0, 33.6, 12.0, 3.4),
            (57.0, 30.4, 10.0, 2.8),
            (6.0, 24.0, 9.0, 2.6),
        ):
            nuage(x, y, l, h, "#FFFFFF", "#FFEAD2", "#F2A6A2", alea, 16)

    def jungle():
        """Collines couvertes de forêt, au fond et à gauche."""
        alea = random.Random(9)
        for pts, c1, c2 in (
            (
                [(-3, 33), (12, 30), (30, 34), (48, 37.6), (64, 38.6)],
                "#7EC2A2",
                "#4E9E82",
            ),
            ([(-3, 38), (14, 37), (34, 39.6), (50, 42.4)], "#3E9E6A", "#1E6E52"),
        ):
            p = lisser(pts, 8)
            remplir(trace(*p, (p[-1][0], 46), (-3, 46)), degrade(0, 30, 0, 46, c1, c2))
        frondaison(
            [
                (1.0, 42.0, 4.4),
                (8.0, 43.4, 3.8),
                (39.6, 45.0, 3.8),
                (45.4, 45.6, 3.0),
                (50.0, 45.6, 2.2),
            ],
            ("#0E5E46", "#2E8E52", "#6EC25E", "#D2EE7E"),
            alea,
            1.0,
        )

    # 1.3 -- Le récif et le Grand Trou bleu ------------------------------------

    def lagon():
        remplir(
            trace((-3, 47.4), (40, 44.4, 104, 41.0), (104, 95), (-3, 95)),
            degrade(0, 42, 0, 93, "#7EF2DE", "#2ED6D2", "#12AEC2", "#0E86AE"),
        )
        alea = random.Random(10)
        for _ in range(9):  # hauts-fonds de sable
            x, y = alea.uniform(0, 100), alea.uniform(50, 92)
            halo(x, y, alea.uniform(6, 13), alea.uniform(1.6, 3.4), "#D2FFF0", 150)
        vagues(46, 93, ("#FFFFFF", "#C2FFF2", "#0E8EA6"), alea, 190)

    def anneau(rx, ry, ep, graine, n):
        """Couronne de coraux autour du gouffre."""
        alea = random.Random(graine)
        for _ in range(nombre(n)):
            a = alea.uniform(0, 2 * math.pi)
            if 1.86 < a < 2.12:  # passe des bateaux
                continue
            q = alea.uniform(-1, 1)
            x, y = 57 + (rx + ep * q) * math.cos(a), 69.6 + (
                ry + 0.5 * ep * q
            ) * math.sin(a)
            t = alea.uniform(0.3, 0.8)
            ovale(
                x,
                y,
                1.3 * t,
                0.7 * t,
                alea.choice(
                    (
                        "#8E8E4E",
                        "#A2A25E",
                        "#6E7E4A",
                        "#C2B26E",
                        "#D28E6A",
                        "#B26E7E",
                        "#5E8E6A",
                    )
                ),
            )
            ovale(x - 0.3 * t, y - 0.24 * t, 0.6 * t, 0.26 * t, rgba("#FFF6C2", 130))

    def trou_bleu():
        """Le gouffre parfaitement rond, vu de biais."""
        halo(57, 69.6, 46, 25, "#C2FFEE", 220)
        remplir(ellipse(57, 69.6, 39.8, 19.6), rgba("#8EB27E", 210))
        anneau(37.0, 17.8, 2.6, 21, 760)
        remplir(ellipse(57, 69.6, 34.4, 15.8), "#8EF2E6")
        remplir(ellipse(57, 69.9, 33.4, 15.2), "#2E9ED2")
        remplir(
            ellipse(57, 70.3, 32.2, 14.5),
            radial(57, 68, 33, "#0E1E5E", "#0E2E7E", "#144E9E", "#1E72BE"),
        )
        alea = random.Random(12)
        with decoupe(ellipse(57, 70.3, 32.2, 14.5)):
            for _ in range(nombre(70)):
                x, y = alea.uniform(26, 88), alea.uniform(57, 84)
                courbe(
                    x,
                    y,
                    x + 1.6,
                    y - 0.4,
                    x + alea.uniform(2, 5),
                    y,
                    rgba("#9EDAFF", 110),
                    0.22,
                )

    def ellipse(x, y, rx, ry):
        p = QPainterPath()
        p.addEllipse(QPointF(x, y), rx, ry)
        return p

    def bateau():
        """Vedette et son sillage, à l'entrée de la passe."""
        remplir(
            trace((11.4, 90.2), (22, 88.8, 34, 84.6), (24, 89.8, 11.0, 91.8)),
            rgba("#FFFFFF", 200),
        )
        remplir(
            trace((11.4, 89.4), (20, 86.6, 30, 82.6), (22, 88.0, 11.0, 90.6)),
            rgba("#FFFFFF", 150),
        )
        with repere(10.0, 90.6, 0.9, -8, -1):
            remplir(
                trace((-6.0, -1.6), (3.4, -1.8), (7.0, -2.8), (4.6, 0.9), (-5.4, 0.9)),
                degrade(0, -2, 0, 1, "#FFFFFF", "#C2D6EA"),
            )
            ligne(-5.8, -0.6, 5.6, -1.0, "#E2304A", 0.5)
            remplir(
                trace((-3.4, -1.6), (-3.0, -4.8), (0.8, -4.8), (2.6, -1.7)), "#FFFFFF"
            )
            remplir(
                trace((-2.6, -2.6), (-2.4, -4.2), (0.5, -4.2), (1.5, -2.6)), "#3E6EA2"
            )

    # 1.4 -- La pyramide -------------------------------------------------------

    def pyramide():
        """El Castillo de Xunantunich : gradins, grand escalier, frise de stuc et temple."""
        pierre, clair, ombre = "#D2BE9A", "#FFF2CE", "#8E7E7A"
        alea = random.Random(14)

        def gradin(x1, x2, y1, y2, t=1.4):
            p = trace((x1 + t, y1), (x2 - t, y1), (x2, y2), (x1, y2))
            remplir(p, degrade(x1, 0, x2, 0, ombre, pierre, clair, pierre))
            if detail:
                with decoupe(p):
                    y = y1 + 1.0
                    while y < y2:
                        ligne(x1, y, x2, y, rgba("#6E5E6A", 90), 0.18)
                        for _ in range(int((x2 - x1) / 2.6)):
                            x = alea.uniform(x1, x2)
                            ligne(x, y, x, y + 1.2, rgba("#6E5E6A", 90), 0.18)
                        y += 1.2
            ligne(x1 + t, y1, x2 - t, y1, clair, 0.5)

        halo(20, 62.4, 30, 5.0, "#C2FFEE", 230)
        remplir(
            trace((-3, 55), (44, 57.0), (47.4, 60.2, 41.0, 62.6), (20, 65.4, -3, 63.8)),
            degrade(0, 56, 0, 65, "#6EBE5E", "#FFE6AE", "#F2CE92"),
        )
        gradin(-3.0, 43.0, 53.4, 60.6)
        gradin(1.0, 39.0, 46.4, 53.8)
        gradin(5.0, 35.0, 40.0, 46.8)
        gradin(8.0, 32.0, 33.6, 40.4)
        # Frise de stuc : masques et motifs du ciel
        remplir(rect(9.0, 34.4, 22.0, 3.6), "#F2DEB2")
        for k in range(7):
            x = 10.7 + 3.1 * k
            remplir(
                trace(
                    (x - 1.1, 37.4),
                    (x - 1.1, 35.0),
                    (x + 1.1, 35.0),
                    (x + 1.1, 37.4),
                    (x + 0.5, 37.4),
                    (x + 0.5, 35.7),
                    (x - 0.5, 35.7),
                    (x - 0.5, 37.4),
                ),
                "#C2563E" if k % 2 else "#2E9E8E",
            )
        # Grand escalier
        esc = trace((15.4, 40.2), (24.6, 40.2), (28.0, 60.8), (12.0, 60.8))
        remplir(esc, degrade(12, 0, 28, 0, "#F2E2BE", "#FFFBE2", "#D2BE9E"))
        with decoupe(esc):
            for k in range(22):
                ligne(
                    11, 40.8 + 0.94 * k, 29, 40.8 + 0.94 * k, rgba("#8E7A72", 150), 0.24
                )
        for a, b in (((15.0, 40.2), (11.4, 60.8)), ((25.0, 40.2), (28.6, 60.8))):
            ligne(*a, *b, "#FFF6DA", 1.0)
        # Temple du sommet et crête
        gradin(11.0, 29.0, 26.4, 34.0, 0.6)
        for x in (13.2, 18.4, 23.6):
            remplir(rect(x, 28.6, 3.2, 5.2), "#5E3E4E")
            remplir(rect(x - 0.4, 28.0, 4.0, 0.8), "#FFF2CE")
        gradin(12.6, 27.4, 21.4, 26.8, 0.8)
        for x in (14.6, 18.6, 22.6):
            remplir(rect(x, 22.8, 2.6, 2.6), "#C2A282")
        for x, y, q in (
            (3.4, 60.4, 3.0),
            (-1.0, 59.0, 3.0),
            (34.6, 60.6, 2.4),
            (41.0, 60.0, 2.6),
            (6.0, 47.0, 1.5),
            (35.8, 47.4, 1.5),
            (9.0, 41.0, 1.2),
            (1.0, 54.4, 1.6),
            (38.0, 54.2, 1.4),
        ):
            feuillu(x, y, q, 0.72 * q, "#1E6E4E", "#4EAE56", "#C2EA6E", alea, 0.9)

    def plongeoir():
        """Planche et échelle, tout en haut."""
        for x in (29.4, 32.0):
            ligne(x, 33.6, x, 25.0, "#D26E3E", 0.6)
        for k in range(5):
            ligne(29.4, 32.4 - 1.6 * k, 32.0, 32.4 - 1.6 * k, "#FFD27E", 0.4)
        p = trace(
            (28.0, 25.0), (40, 24.6, 51.0, 28.6), (51.0, 29.8), (40, 26.2, 28.0, 26.4)
        )
        remplir(p, degrade(28, 0, 51, 0, "#2E9ED2", "#8EE6F2"))
        courbe(28.0, 25.1, 40, 24.7, 51.0, 28.7, "#FFFFFF", 0.4)
        for k in range(3):
            courbe(
                48.4 - 1.0 * k,
                31.4 + 1.4 * k,
                50.4,
                32.2 + 1.5 * k,
                52.6 + 0.8 * k,
                31.2 + 1.4 * k,
                rgba("#FFFFFF", 230),
                0.44,
            )

    # 1.5 -- Les tapirs --------------------------------------------------------

    BRUN, VIF, SOMBRE, CREME = "#7E5E56", "#AE8672", "#4E383E", "#F6E6CE"

    def oreille(x, y, a):
        """Oreille ronde ourlée de blanc."""
        with repere(x, y, 1, a):
            ovale(0, -1.5, 1.5, 2.0, "#FFFFFF")
            ovale(0, -1.2, 1.15, 1.6, SOMBRE)

    def tete_tapir(joie=True, masque=False):
        """Profil droit : front bombé, joue crème, courte trompe tombante. Origine au milieu de la joue."""
        oreille(-3.8, -4.4, -16)
        tete = trace(
            *lisser(
                [
                    (-6.0, 1.0),
                    (-5.6, -3.0),
                    (-3.0, -5.6),
                    (0.6, -5.8),
                    (3.8, -4.0),
                    (6.6, -2.2),
                    (9.6, 0.4),
                    (11.4, 3.8),
                    (11.4, 6.4),
                    (9.6, 7.0),
                    (8.4, 4.8),
                    (6.4, 3.2),
                    (4.6, 3.2),
                    (2.6, 4.6),
                    (-1.6, 5.0),
                    (-5.0, 4.0),
                    (-6.0, 1.0),
                ],
                8,
            )
        )
        remplir(tete, degrade(0, -6, 0, 5, VIF, BRUN, "#6A4C48"))
        with decoupe(tete):
            halo(-1.2, 3.6, 5.4, 3.4, CREME, 255)
            halo(-1.2, 3.6, 4.4, 2.6, CREME, 255)
            ovale(-2.6, 1.7, 0.95, 0.72, SOMBRE)
            for k in range(5):
                courbe(
                    6.6 + 1.1 * k,
                    -2.4 + 1.3 * k,
                    7.4 + 0.8 * k,
                    0.4 + 1.1 * k,
                    6.4 + 0.7 * k,
                    3.4 + 0.5 * k,
                    rgba(SOMBRE, 120),
                    0.24,
                )
        ovale(10.9, 6.2, 0.36, 0.5, SOMBRE)
        ovale(10.0, 6.5, 0.36, 0.5, SOMBRE)
        if joie:
            remplir(
                trace(
                    (1.2, 3.0),
                    (3.4, 3.8, 5.4, 2.8),
                    (4.8, 6.0, 2.6, 5.8),
                    (1.4, 5.2, 1.2, 3.0),
                ),
                "#8E1A36",
            )
            remplir(
                trace(
                    (2.0, 4.6),
                    (3.2, 3.9, 4.6, 4.5),
                    (3.8, 5.8, 2.6, 5.5),
                    (2.1, 5.2, 2.0, 4.6),
                ),
                "#FF7E8E",
            )
        oreille(-1.0, -5.0, 8)
        if masque:
            remplir(trace((-6.0, -2.2), (0, -3.6), (0, -1.6), (-6.0, -0.4)), "#E2304A")
            ovale(1.8, -1.9, 3.1, 2.5, "#E2304A")
            ovale(1.8, -1.9, 2.6, 2.0, "#BEF2FF")
        ovale(1.8, -1.8, 1.25, 1.35, "#FFFFFF")
        ovale(2.2, -1.6, 0.74, 0.86, "#1E1420")
        ovale(2.0, -2.0, 0.28, 0.3, "#FFFFFF")

    def tapir_bombe():
        """En boule, pattes repliées, trompe pincée. Origine au centre du corps."""
        # Pattes du fond
        membre([(-3.6, 5.0), (-0.6, 9.4), (4.4, 8.0)], (2.8, 2.2, 1.6), SOMBRE)
        corps = trace(
            *lisser(
                [
                    (4.0, -7.0),
                    (-1.6, -8.8),
                    (-7.4, -6.6),
                    (-10.6, -1.0),
                    (-9.4, 5.0),
                    (-4.6, 8.4),
                    (1.6, 8.0),
                    (6.0, 4.6),
                    (7.4, -1.0),
                    (4.0, -7.0),
                ],
                8,
            )
        )
        remplir(corps, radial(-2.6, -4.6, 15, VIF, BRUN, "#5E4448"))
        ovale(-10.6, 0.6, 1.3, 0.9, SOMBRE)
        # Maillot rayé
        with decoupe(corps):
            maillot = trace((-12, 0.4), (-2, 5.0, 5.0, 9.6), (-4, 14), (-14, 8))
            remplir(maillot, "#FFFFFF")
            with decoupe(maillot):
                for k in range(6):
                    courbe(
                        -13 + 0.4 * k,
                        1.6 + 2.0 * k,
                        -4,
                        5.4 + 2.0 * k,
                        5,
                        10.8 + 2.0 * k,
                        "#E2304A",
                        1.0,
                    )
        # Cuisse et patte arrière, trois doigts
        ovale(-3.0, 5.0, 4.6, 3.9, radial(-4.2, 3.4, 6.4, VIF, BRUN, "#64484A"))
        membre([(-0.6, 7.0), (3.6, 9.6), (7.6, 6.6)], (2.6, 2.0, 1.8), BRUN)
        for d, w in ((0.6, -1.3), (1.3, 0.1), (0.7, 1.4)):
            ovale(8.0 + d, 6.2 + w, 1.0, 0.72, "#2E2230")
        with repere(6.6, -7.6, 1.12, -12):
            tete_tapir()
        # Patte avant qui pince la trompe
        membre([(4.4, -0.2), (11.4, 4.2), (16.0, -3.6)], (2.5, 1.9, 1.5), SOMBRE)
        membre([(4.4, -0.5), (11.3, 3.8), (15.8, -3.8)], (2.2, 1.6, 1.2), BRUN)
        for u, w, a in ((16.0, -5.4, -20), (17.4, -5.0, 14), (18.6, -4.2, 40)):
            with repere(u, w, 1, a):
                ovale(0, 0, 0.8, 1.25, "#2E2230")
                ovale(-0.2, -0.5, 0.26, 0.3, "#8E7A86")

    def tapir_tuba():
        """Maman nage, masque et tuba."""
        alea = random.Random(16)
        for k in range(3):
            q = 1 + 0.34 * k
            trait(
                ellipse(0, 1.2, 9.4 * q, 2.6 * q), rgba("#C2F2FF", 190 - 50 * k), 0.36
            )
        dos = trace((-12.6, 1.0), (-10.0, -3.6, -4.6, -2.6), (-3.0, 0, -3.6, 1.6))
        remplir(dos, degrade(0, -3, 0, 1.4, VIF, BRUN))
        oreille(-1.8, -4.6, -14)
        # Tuba à rayures, derrière la tête
        tube = lisser([(4.0, 0.8), (-0.6, 0.6), (-1.6, -5.0), (-1.8, -10.4)], 8)
        remplir(ruban(tube, (0.85, 0.85)), "#FF8A2E")
        for k in (0.62, 0.76, 0.9):
            u, w = tube[int(k * len(tube))]
            ligne(u - 0.7, w, u + 0.7, w, "#FFFFFF", 0.7)
        tete = trace(
            *lisser(
                [
                    (-4.6, 1.6),
                    (-4.8, -2.4),
                    (-2.6, -5.0),
                    (1.0, -5.2),
                    (4.2, -3.8),
                    (7.2, -2.2),
                    (9.2, 0.4),
                    (9.4, 2.4),
                    (7.4, 2.6),
                    (6.0, 1.0),
                    (3.0, 1.6),
                ],
                8,
            )
        )
        remplir(tete, degrade(0, -5, 0, 2, VIF, BRUN, "#64484A"))
        with decoupe(tete):
            halo(0.4, 1.2, 4.8, 2.4, CREME, 255)
            for k in range(3):
                courbe(
                    6.0 + 0.9 * k,
                    -3.0 + 1.0 * k,
                    6.6 + 0.8 * k,
                    -0.8 + 0.8 * k,
                    5.8 + 0.7 * k,
                    1.0 + 0.4 * k,
                    rgba(SOMBRE, 130),
                    0.24,
                )
        oreille(0.8, -4.9, 10)
        remplir(trace((-4.6, -2.4), (0.0, -3.4), (0, -1.6), (-4.8, -0.6)), "#FFC23E")
        ovale(1.8, -2.0, 2.7, 2.1, "#FFC23E")
        ovale(1.8, -2.0, 2.25, 1.65, "#D2F6FF")
        courbe(0.9, -1.9, 1.9, -2.9, 2.9, -1.9, "#1E1420", 0.44)
        for _ in range(9):  # souffle
            a = math.radians(alea.uniform(-130, -50))
            q = alea.uniform(2.0, 5.0)
            ovale(
                -1.8 + 0.7 * q * math.cos(a),
                -11.0 + q * math.sin(a),
                0.42,
                0.5,
                "#FFFFFF",
            )
        remplir(
            trace(
                (-13.4, 1.4),
                (-6, 0.4, 0, 1.5),
                (4, 2.2, 8.6, 1.2),
                (4, 3.0, -2, 2.8),
                (-9, 2.8, -13.4, 1.4),
            ),
            "#D2F6FF",
        )

    def bebe_tapir():
        """Rayé et tacheté de blanc, dans une bouée."""
        for k in range(2):
            q = 1 + 0.3 * k
            trait(
                ellipse(0, 1.8, 8.6 * q, 2.8 * q), rgba("#C2F2FF", 190 - 60 * k), 0.36
            )
        anneau_ = ellipse(0, 0.6, 7.6, 3.2)
        remplir(anneau_, degrade(0, -2.6, 0, 3.8, "#FF8A9E", "#F2405E"))
        with decoupe(anneau_):
            for a in (-160, -110, -60, -10, 40, 90, 140):
                u, w = math.cos(math.radians(a)), math.sin(math.radians(a))
                remplir(
                    trace(
                        (0, 0.6),
                        (9 * u - 1.6 * w, 0.6 + 4 * w + 0.7 * u),
                        (9 * u + 1.6 * w, 0.6 + 4 * w - 0.7 * u),
                    ),
                    "#FFFFFF",
                )
        ovale(0, 0.0, 4.6, 1.7, "#1E4E92")
        corps = trace(
            (-4.2, 0.6),
            (-4.8, -4.6, 0, -5.0),
            (4.6, -4.6, 4.0, 0.6),
            (0, 2.0, -4.2, 0.6),
        )
        remplir(corps, degrade(-4, 0, 4, 0, "#9E6A4E", "#7E4E3E"))
        with decoupe(corps):
            for y in (-3.4, -1.8, -0.2):
                for k in range(7):
                    ovale(-4.2 + 1.4 * k + 0.6 * (y == -1.8), y, 0.52, 0.28, "#FFF6DE")
        for s in (-1, 1):
            membre([(3.2 * s, -2.4), (6.0 * s, -0.8)], (1.3, 1.0), "#8E5A44")
            ovale(6.4 * s, -0.4, 0.8, 0.6, "#3E2A32")
        with repere(0.8, -7.4, 0.72):
            for s in (-1, 1):
                oreille(3.6 * s, -4.0, 18 * s)
            t = trace(
                (-5.0, 0.4),
                (-5.2, -5.4, 0, -5.4),
                (5.2, -5.4, 5.0, 0.4),
                (4.0, 4.8, 0, 4.8),
                (-4.0, 4.8, -5.0, 0.4),
            )
            remplir(t, radial(-1.4, -3.0, 8.0, "#C28E6A", "#9E6A4E", "#7E4E3E"))
            with decoupe(t):
                halo(0, 4.4, 4.6, 2.6, CREME, 240)
            for u, w in (
                (-2.4, -4.2),
                (0, -4.6),
                (2.4, -4.2),
                (-3.8, -2.4),
                (3.8, -2.4),
            ):
                ovale(u, w, 0.42, 0.36, "#FFF6DE")
            remplir(
                trace(
                    (-1.8, -0.4),
                    (-2.0, 3.0, -1.2, 4.4),
                    (0, 5.2, 1.2, 4.4),
                    (2.0, 3.0, 1.8, -0.4),
                ),
                degrade(0, -1, 0, 4.6, "#B27E5E", "#8E5A44"),
            )
            for s in (-1, 1):
                ovale(0.5 * s, 3.9, 0.3, 0.36, "#3E2A32")
                ovale(2.7 * s, -1.0, 1.15, 1.3, "#1E1420")
                ovale(2.7 * s + 0.36, -1.45, 0.4, 0.44, "#FFFFFF")

    # 1.6 -- Le jury des singes hurleurs ---------------------------------------

    def ilot():
        halo(88, 57.6, 19, 3.4, "#D2FFF0", 230)
        remplir(
            trace(
                (73.4, 57.0),
                (80, 52.6, 90, 52.4),
                (99, 52.4, 104, 53.4),
                (104, 60.6),
                (88, 61.0, 73.4, 57.0),
            ),
            degrade(0, 52, 0, 60, "#FFF6D2", "#F2D29A"),
        )
        palmier(98.6, 55.6, 95.6, 36.4, 0.96, 6, ("#1E7E5E", "#3EA65E", "#2E8E5E"))
        remplir(rect(76.4, 52.0, 22, 1.7), "#C28E5E")
        remplir(rect(76.4, 53.5, 22, 0.7), "#8E5A42")
        for x in (78.4, 87.0, 95.6):
            remplir(rect(x, 53.8, 1.2, 3.4), "#8E5A42")

    def chiffre(texte):
        """Note en lignes brisées, centrée."""
        formes = {
            "1": (((-0.7, -1.2), (0.2, -2.0), (0.2, 2.0)),),
            "0": (
                (
                    (-0.9, -1.2),
                    (0, -2.0),
                    (0.9, -1.2),
                    (0.9, 1.2),
                    (0, 2.0),
                    (-0.9, 1.2),
                    (-0.9, -1.2),
                ),
            ),
            "9": (
                (
                    (0.9, -0.2),
                    (0, 0.3),
                    (-0.9, -0.4),
                    (-0.9, -1.4),
                    (0, -2.0),
                    (0.9, -1.4),
                    (0.9, 0.9),
                    (0, 2.0),
                    (-0.8, 1.6),
                ),
            ),
        }
        for i, c in enumerate(texte):
            with repere(2.6 * (i - (len(texte) - 1) / 2), 0):
                for f in formes[c]:
                    trait(trace(*f, ferme=False), "#1E2E5E", 0.72)

    def hurleur(x, y, e, note, couleur, regard):
        """Singe hurleur noir, pancarte brandie."""
        noir, gris = "#2E2632", "#5E4E5E"
        with repere(x, y, e):
            membre(
                [(3.0, -1.4), (5.4, 1.0), (4.0, 4.6), (2.0, 4.0)],
                (0.9, 0.8, 0.7, 0.5),
                noir,
            )
            remplir(
                trace(
                    (-3.4, 0.4),
                    (-4.4, -4.6, -2.4, -7.6),
                    (2.4, -7.6),
                    (4.4, -4.6, 3.4, 0.4),
                ),
                degrade(-4, 0, 4, 0, noir, gris, noir),
            )
            for s in (-1, 1):
                membre(
                    [(2.0 * s, -0.8), (4.0 * s, -1.8), (3.6 * s, 1.0)],
                    (1.4, 1.15, 0.85),
                    noir,
                )
            bras = [(2.4, -6.2), (4.6, -9.0), (3.0, -13.4)]
            with repere(0.8, -18.2, 1, -5):
                ligne(0.6, 2.6, 0.9, 6.0, "#C28E5E", 0.7)
                remplir(rect(-3.6, -3.4, 7.2, 6.4), couleur)
                remplir(rect(-3.1, -2.9, 6.2, 5.4), "#FFFFFF")
                with repere(0, -0.2, 0.96):
                    chiffre(note)
            membre(bras, (1.3, 1.0, 0.85), noir)
            membre([(-2.4, -6.0), (-4.6, -4.0), (-3.2, -1.6)], (1.3, 1.0, 0.8), noir)
            with repere(-0.4, -9.4):
                ovale(0, -0.4, 3.5, 3.6, radial(-1, -1.8, 4.8, "#6E5E6E", noir))
                remplir(
                    trace(
                        (-2.5, -0.8),
                        (-2.0, -2.8, 0, -2.2),
                        (2.0, -2.8, 2.5, -0.8),
                        (2.6, 3.4, 0, 3.6),
                        (-2.6, 3.4, -2.5, -0.8),
                    ),
                    "#7E6A72",
                )
                for s in (-1, 1):
                    ovale(1.05 * s, -0.9, 0.86, 0.94, "#FFFFFF")
                    ovale(1.05 * s + 0.36 * regard, -0.95, 0.46, 0.54, "#1E1420")
                ovale(0, 1.9, 1.35, 1.5, "#4E1A2E")
                ovale(0, 2.7, 0.8, 0.5, "#E2627E")
                for s in (-1, 1):
                    ovale(0.4 * s, 0.1, 0.24, 0.18, "#2E2632")

    # 1.7 -- Le toucan et l'orchidée noire -------------------------------------

    def orchidee(x, y, e, angle=0.0):
        """Orchidée noire : labelle sombre veiné, sépales vert pâle en rubans."""
        with repere(x, y, e, angle):
            for a, c in ((58, 1), (90, -1), (122, -1), (20, 1), (160, -1)):
                u, w = math.cos(math.radians(a)), math.sin(math.radians(a))
                p = lisser(
                    [
                        (0, 0),
                        (2.4 * u, 2.6 * w),
                        (3.4 * u + 0.8 * c, 4.8 * w),
                        (3.2 * u - 0.2 * c, 6.4 * w),
                    ],
                    6,
                )
                remplir(ruban(p, (0.3, 0.62, 0.5, 0.08)), "#D2EA8E")
            remplir(
                trace(
                    (-2.6, -0.2),
                    (-3.0, -3.2, 0, -3.4),
                    (3.0, -3.2, 2.6, -0.2),
                    (0, 1.6, -2.6, -0.2),
                ),
                degrade(0, -3.4, 0, 0.8, "#4E1E4E", "#2A1230"),
            )
            for k in range(5):
                u = -1.6 + 0.8 * k
                courbe(u * 0.3, 0.2, u * 0.8, -1.4, u, -2.7, "#E2A2D2", 0.2)
            ovale(0, 0.2, 0.7, 0.5, "#FFF2A2")

    def branche_toucan():
        branche(
            [(104, 17.6), (96, 19.6), (88, 19.0), (80.6, 20.6)],
            (1.5, 1.2, 0.9, 0.4),
            "#5E3E3E",
            "#A2725A",
            "#E2B28E",
            5,
        )
        for x, y, a, l in (
            (99, 18.6, 62, 8.4),
            (95, 19.8, 104, 7.6),
            (102, 18.2, 96, 9.0),
            (81.6, 20.4, 160, 6.6),
            (83.0, 20.0, 118, 6.0),
        ):
            feuille(x, y, a, l, 0.2 * l, "#2E8E5A", "#1E6E4E")
        orchidee(90.4, 23.6, 0.86, 8)
        orchidee(85.4, 24.6, 0.66, -10)

    def toucan():
        """Toucan à carène ; tourné vers la gauche, origine aux pattes."""
        noir = "#241E32"
        remplir(
            trace((2.6, -3.4), (6.4, 1.6), (4.6, 6.4), (2.4, 6.0), (0.6, 0.0)),
            degrade(0, -2, 0, 6, noir, "#3E3652"),
        )
        remplir(trace((1.4, -0.2), (3.0, 1.8), (1.4, 2.4), (0.0, 0.4)), "#E2203A")
        corps = trace(
            *lisser(
                [
                    (-2.4, -12.4),
                    (-4.4, -8.4),
                    (-3.6, -3.4),
                    (-0.6, -0.4),
                    (2.6, -1.4),
                    (4.6, -5.6),
                    (3.6, -10.4),
                    (1.6, -13.4),
                    (-2.4, -12.4),
                ],
                8,
            )
        )
        remplir(corps, degrade(-4, 0, 5, 0, "#4E4662", noir, "#3E3652"))
        remplir(
            trace(
                *lisser(
                    [
                        (-3.0, -13.6),
                        (-4.6, -9.6),
                        (-3.4, -6.4),
                        (-0.6, -6.8),
                        (0.8, -10.0),
                        (0.0, -13.6),
                    ],
                    8,
                )
            ),
            degrade(0, -13, 0, -6, "#FFEE5E", "#FFD22E", "#FF9E3E"),
        )
        ovale(-1.4, -14.0, 3.0, 2.7, noir)
        remplir(
            trace(
                (-3.8, -13.0), (-1.6, -11.8, 0.4, -13.4), (-0.4, -11.0), (-3.2, -11.0)
            ),
            "#FFE24E",
        )
        bec = trace(
            (-3.6, -16.0),
            (-8.0, -17.6, -12.0, -14.6),
            (-13.4, -13.0, -12.6, -11.6),
            (-8.0, -13.0, -3.8, -12.6),
        )
        remplir(
            bec, degrade(-13, 0, -3.6, 0, "#D2203E", "#F27E2E", "#8EDE5E", "#5ECE7E")
        )
        with decoupe(bec):
            remplir(
                trace(
                    (-4.4, -14.2),
                    (-8.4, -15.0, -11.6, -13.0),
                    (-8.4, -13.6, -4.6, -12.8),
                ),
                "#4EB2F2",
            )
            ligne(-4, -13.9, -12.6, -12.9, noir, 0.24)
        ovale(-1.9, -14.6, 1.15, 1.15, "#8EE27E")
        ovale(-1.9, -14.6, 0.62, 0.66, "#1E1420")
        ovale(-2.1, -14.9, 0.22, 0.22, "#FFFFFF")
        for d in (-1.6, 0.4):
            ligne(d, -0.6, d - 0.3, 0.6, "#6EA2D2", 0.7)

    # 1.8 -- Frise et drapeau --------------------------------------------------

    def frise():
        """Grecques à degrés, rouge pompéien, ocre et jade."""
        painter.fillRect(QRectF(-1, 92.9, 102, 8), QColor("#A2323E"))
        for k in range(-1, 10):
            x = 11.0 * k
            # Escalier jade et spirale carrée ocre
            remplir(
                trace(
                    (x, 100),
                    (x, 98.6),
                    (x + 1.1, 98.6),
                    (x + 1.1, 97.3),
                    (x + 2.2, 97.3),
                    (x + 2.2, 96.0),
                    (x + 3.3, 96.0),
                    (x + 3.3, 94.7),
                    (x + 4.4, 94.7),
                    (x + 4.4, 100),
                ),
                "#2EAE92",
            )
            trait(
                trace(
                    (x + 5.6, 99.2),
                    (x + 5.6, 94.5),
                    (x + 10.0, 94.5),
                    (x + 10.0, 98.2),
                    (x + 7.6, 98.2),
                    (x + 7.6, 96.4),
                    (x + 8.8, 96.4),
                    ferme=False,
                ),
                "#FFD27E",
                0.95,
            )
        ligne(-1, 92.9, 101, 92.9, "#FFF2CE", 0.7)
        ligne(-1, 99.8, 101, 99.8, "#FFF2CE", 0.5)

    def drapeau():
        """Bleu bordé de rouge ; armoiries dans un disque blanc ceint de lauriers."""
        h = 12.4
        l = h / 0.6
        with cadre_drapeau(l, h):
            remplir(rect(0, 0, l, h), "#171696")
            for y in (0, 0.9 * h):
                remplir(rect(0, y, l, 0.1 * h), "#D90F19")
            with repere(l / 2, h / 2, h / 100):
                ovale(0, 0, 36, 36, "#FFFFFF")
                for k in range(25):  # couronne de cinquante feuilles
                    a = 360 * k / 25
                    for d in (-24, 24):
                        with repere(
                            31 * math.cos(math.radians(a)),
                            31 * math.sin(math.radians(a)),
                            1,
                            a + 90 + d,
                        ):
                            ovale(2.6, 0, 3.4, 1.3, "#2E9A3A")
                ovale(0, -13, 13, 6.4, "#2E9A3A")
                remplir(rect(-1.4, -10, 2.8, 9), "#7E4E2E")
                for s, c in ((-1, "#A2623E"), (1, "#4E2E22")):
                    ovale(12.5 * s, -8.6, 2.6, 2.8, c)
                    remplir(
                        trace(
                            (9.4 * s, -5.6),
                            (15.6 * s, -5.6),
                            (14.6 * s, 4),
                            (10.2 * s, 4),
                        ),
                        c,
                    )
                    remplir(rect(12.5 * s - 3, 4, 6, 12), "#FFFFFF")
                    trait(rect(12.5 * s - 3, 4, 6, 12), "#8E8EA2", 0.5)
                ecu = trace(
                    (-7.6, -3), (7.6, -3), (7.6, 8), (5, 14, 0, 16), (-5, 14, -7.6, 8)
                )
                remplir(ecu, "#FFE27E")
                with decoupe(ecu):
                    remplir(rect(-8, 6, 16, 12), "#4EA2E2")
                    ligne(-6, 4, -1, -2, "#7E4E2E", 1.1)
                    ligne(1, 4, 6, -2, "#7E4E2E", 1.1)
                    remplir(trace((-4, 10), (4, 10), (2.6, 13), (-2.6, 13)), "#7E4E2E")
                    remplir(trace((0, 9.6), (0, 6.4), (3.4, 9.6)), "#FFFFFF")
                trait(ecu, "#7E4E2E", 0.6)
                remplir(
                    trace((-13, 17), (0, 23, 13, 17), (12, 21), (0, 27, -12, 21)),
                    "#FFD24E",
                )

    # 1.9 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        jungle()
        lagon()
        trou_bleu()
        pyramide()
        plongeoir()
        ilot()
        hurleur(79.6, 51.8, 0.86, "10", "#E2304A", -1)
        hurleur(87.6, 51.8, 0.9, "9", "#2EAE92", -1)
        hurleur(95.4, 51.8, 0.86, "10", "#FFB23E", -1)
        branche_toucan()
        with repere(89.6, 18.4, 0.92):
            toucan()
        with repere(41.0, 75.8, 0.96):
            tapir_tuba()
        with repere(71.6, 74.8, 1.02):
            bebe_tapir()
        with repere(57.6, 41.6, 1.0, -8):
            tapir_bombe()
        bateau()
        assombrir_bords("#0E3E5E", 40)
        frise()
        drapeau()
    finally:
        painter.restore()
