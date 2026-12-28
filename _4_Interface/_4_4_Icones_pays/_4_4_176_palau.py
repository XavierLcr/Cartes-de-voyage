################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.176 – Palaos                                                             #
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


def draw_palau_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    Le lac aux Méduses, mi-air mi-eau : on y nage sans crainte parmi des millions de
    méduses dorées, au-dessus d'une couche de bactéries pourpres qui, vers 15 mètres,
    absorbe toute la lumière. En surface, les îles Chelbacheb rongées à leur base, un
    bai au pignon peint et un phaéton à bec jaune ; la frise reprend les récits
    sculptés des bai.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (45.0, 11.0)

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

    # 1.2 -- Ciel et îles Chelbacheb -------------------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 46),
            degrade(0, 0, 0, 40, "#1478D2", "#3EA8E8", "#9EDDF2", "#FFF2CE"),
        )
        halo(*SOLEIL, 44, 34, "#FFF4C2", 235)
        rayons(*SOLEIL, 30, 120, "#FFFFFF", 48)
        ovale(*SOLEIL, 4.6, 4.6, "#FFFEEC")
        alea = random.Random(81)
        for x, y, l, h in (
            (32.0, 24.0, 8.0, 3.4),
            (57.0, 21.0, 7.0, 2.8),
            (6.0, 25.0, 8.0, 3.6),
        ):
            nuage(x, y, l, h, "#FFFFFF", "#FFF2DC", "#A8CDEA", alea, 26)

    def lagon():
        alea = random.Random(5)
        remplir(
            rect(-1, 29.6, 102, 17),
            degrade(0, 29.6, 0, 45, "#1E7ED2", "#2EB4DA", "#6EE6DC", "#B2F6E2"),
        )
        for x, y, rx, ry in (
            (40, 38.4, 12, 1.1),
            (54, 34.6, 8, 0.7),
            (30, 34.0, 7, 0.6),
        ):  # hauts-fonds
            halo(x, y, rx, ry * 1.8, "#D8FFEE", 210)
        vagues(30, 44, ("#FFFFFF", "#1E8EC8", "#A2F2EA"), alea, 150)
        reflets(45, 30, 44, ("#FFF9D8", "#FFFFFF"), alea, 60, 0.8)

    def ilot(x, y, l, h, graine):
        """Champignon de calcaire : encoche marine à la base, jungle au sommet."""
        alea = random.Random(graine)
        halo(x, y + 0.3, l * 1.15, 0.16 * l + 0.3, "#0E5E8E", 170)
        for k in range(3):
            ligne(
                x - l * (0.8 - 0.14 * k),
                y + 0.5 + 0.55 * k,
                x + l * (0.8 - 0.1 * k),
                y + 0.5 + 0.55 * k,
                rgba("#1E7E7A", 120 - 30 * k),
                0.3,
            )
        pied = trace(
            (x - 0.72 * l, y + 0.1),
            (x - 0.62 * l, y - 0.16 * h, x - 0.96 * l, y - 0.26 * h),
            (x - 1.05 * l, y - 0.44 * h, x - 0.9 * l, y - 0.6 * h),
            (x + 0.9 * l, y - 0.6 * h),
            (x + 1.06 * l, y - 0.44 * h, x + 0.97 * l, y - 0.26 * h),
            (x + 0.62 * l, y - 0.16 * h, x + 0.72 * l, y + 0.1),
        )
        remplir(pied, degrade(x - l, 0, x + l, 0, "#FFF2D2", "#E2CBA8", "#A28E92"))
        with decoupe(pied):
            remplir(
                trace(
                    (x - l * 1.1, y - 0.24 * h),
                    (x, y - 0.12 * h, x + 1.1 * l, y - 0.24 * h),
                    (x + 1.1 * l, y + 0.4),
                    (x - 1.1 * l, y + 0.4),
                ),
                degrade(0, y - 0.22 * h, 0, y, "#4E3E4E", "#8E7A7E"),
            )
            for k in range(nombre(9 * l / 4)):
                px = x + alea.uniform(-1, 1) * l
                courbe(
                    px,
                    y - 0.56 * h,
                    px + alea.uniform(-0.3, 0.3),
                    y - 0.4 * h,
                    px + alea.uniform(-0.2, 0.2),
                    y - 0.24 * h,
                    rgba("#7E6A72", 150),
                    0.14 + 0.02 * l,
                )
        boules = []
        n = max(4, int(1.3 * l))
        for i in range(n):
            t = -0.9 + 1.8 * i / (n - 1)
            boules.append(
                (
                    x + t * l,
                    y - h * (0.52 + 0.3 * (1 - t * t) * alea.uniform(0.7, 1.15)),
                    max(0.8, h * (0.2 + 0.1 * (1 - t * t))),
                )
            )
        frondaison(
            boules,
            ("#0E4A3E", "#1E7E44", "#4EAE46", "#B8E05E"),
            alea,
            max(0.4, min(0.8, l / 9)),
        )

    # 1.3 -- Berges, bai et phaéton --------------------------------------------

    def berges():
        alea = random.Random(23)
        for contour, x1, x2 in (
            (
                trace(
                    (-2, 47),
                    (-2, 26),
                    (6, 24.6, 13, 30.4),
                    (19, 35.6, 22.4, 40.6),
                    (23.6, 43, 23.0, 47),
                ),
                -2,
                23,
            ),
            (
                trace(
                    (102, 47),
                    (102, 36),
                    (82, 35.4, 66, 38.0),
                    (60.4, 39.6, 59.4, 42.6),
                    (59.0, 45, 60, 47),
                ),
                59,
                102,
            ),
        ):
            remplir(contour, degrade(0, 26, 0, 46, "#2E8E46", "#14624A"))
            with decoupe(contour):
                herbes(
                    70, (x1, 36, x2, 46), 2.2, ("#5EBE52", "#1E7E46", "#B2E26E"), alea
                )
        frondaison(
            (
                (1, 27.6, 5.0),
                (8.4, 28.8, 5.0),
                (14.6, 33.4, 4.2),
                (3.4, 34.0, 5.0),
                (11.0, 37.0, 4.2),
                (18.6, 38.4, 3.6),
                (4.0, 40.8, 4.0),
                (22.0, 42.2, 2.0),
            ),
            ("#0B4A3E", "#1A7A44", "#46AE4A", "#BEE662"),
            alea,
            0.9,
        )
        palmier(15.6, 36, 21.4, 22.6, 1.0, 7, ("#12684A", "#2E9E4E", "#5EC04E"))
        frondaison(
            ((98.6, 22.6, 5.4), (92.6, 20.4, 4.2), (100, 30, 5)),
            ("#0B4A3E", "#1A7A44", "#46AE4A", "#BEE662"),
            alea,
            0.9,
        )

    def bai(x, y, e):
        """Maison des hommes : toit de palmes en selle, pignon peint de légendes."""
        ocre, noir, rouge, blanc = "#FFC61E", "#241A1E", "#C8321E", "#FFF6E2"
        with repere(x, y, e):
            halo(13, 0.6, 24, 1.8, "#0E3E2E", 200)
            alea = random.Random(12)
            for k in range(15):  # soubassement de pierres
                rocher(
                    -8 + 2.7 * k,
                    0.4 - 0.02 * k,
                    1.8,
                    0.9,
                    "#C2B8BE",
                    "#8A8290",
                    "#4E4858",
                    alea,
                )
            remplir(
                trace((6.4, -8.6), (34, -7.0), (34, -1.6), (6.4, -0.8)),
                degrade(6, 0, 34, 0, "#D89A1E", "#A86A1E"),
            )
            for k in range(8):  # long côté
                px = 8.0 + 3.4 * k
                remplir(rect(px, -5.8 + 0.09 * k, 2.4, 3.2), noir if k % 2 else ocre)
                ligne(px - 0.5, -6.8, px - 0.5, -1.4, "#6E2A1E", 0.4)
            remplir(
                trace(
                    (-7.6, -2.2),
                    (6.8, -2.2),
                    (34, -2.8),
                    (34, -1.0),
                    (6.8, -0.2),
                    (-7.6, -0.2),
                ),
                degrade(-8, 0, 34, 0, "#B2523A", "#7E3228", "#5E2622"),
            )
            remplir(
                trace((-7.0, -8.6), (6.6, -8.6), (6.6, -2.2), (-7.0, -2.2)), noir
            )  # façade
            for px in (-7.0, -2.4, 2.2):
                remplir(rect(px, -5.2, 4.4, 3.0), ocre)
                remplir(rect(px, -5.6, 4.4, 0.5), rouge)
                for k in range(4):
                    ovale(px + 0.7 + k, -3.7, 0.34, 0.62, noir)
                    ovale(px + 0.7 + k, -3.9, 0.14, 0.2, blanc)
            for px in (-7.0, -2.5, 2.1, 6.2):
                remplir(rect(px, -9.0, 0.6, 7.0), rouge)
            # Pignon peint, en retrait sous l'avancée du toit
            remplir(trace((0, -27.4), (9.6, -7.8), (-9.4, -7.8)), "#3E2A2A")
            pignon = trace((0, -23.8), (7.6, -8.2), (-7.4, -8.2))
            remplir(pignon, blanc)
            with decoupe(pignon):
                for k, c in enumerate((ocre, rouge, ocre, rouge, ocre)):
                    remplir(rect(-8, -8.9 - 2.9 * k, 16, 0.5), c)
                    for i in range(18):
                        ovale(-7.7 + 0.9 * i, -9.2 - 2.9 * k, 0.24, 0.24, noir)
                for k in range(4):  # poissons, oiseaux, pirogues et personnages
                    w, py = 5.6 - 1.45 * k, -10.6 - 2.9 * k
                    n = 5 - k
                    for i in range(n):
                        px = 0 if n == 1 else -w + 2 * w * i / (n - 1)
                        if (i + k) % 3 == 0:
                            remplir(
                                trace(
                                    (px - 0.9, py),
                                    (px, py - 0.9, px + 0.7, py),
                                    (px + 1.2, py - 0.5),
                                    (px + 1.2, py + 0.5),
                                    (px + 0.7, py),
                                    (px, py + 0.9, px - 0.9, py),
                                ),
                                rouge,
                            )
                        elif (i + k) % 3 == 1:
                            ovale(px, py - 0.7, 0.32, 0.34, noir)
                            remplir(
                                trace(
                                    (px - 0.42, py - 0.3),
                                    (px + 0.42, py - 0.3),
                                    (px + 0.3, py + 0.9),
                                    (px - 0.3, py + 0.9),
                                ),
                                noir,
                            )
                            ligne(px - 0.9, py - 0.7, px + 0.9, py + 0.3, noir, 0.2)
                        else:
                            remplir(
                                trace(
                                    (px - 1.0, py + 0.1),
                                    (px, py + 1.0, px + 1.0, py + 0.1),
                                    (px, py + 0.5, px - 1.0, py + 0.1),
                                ),
                                "#B86A1E",
                            )
                            remplir(
                                trace(
                                    (px, py + 0.2), (px, py - 1.0), (px + 0.8, py - 0.1)
                                ),
                                noir,
                            )
            # Toit : pan long, puis bord du pignon
            pan = trace(
                (0, -28.6),
                (12, -22.0, 35, -20.4),
                (36, -6.2),
                (22, -6.0, 10.6, -7.0),
                (5.6, -17, 0, -28.6),
            )
            remplir(pan, degrade(0, -28, 14, -6, "#E8C890", "#B28A62", "#7E5C4E"))
            with decoupe(pan):
                for k in range(nombre(150)):  # chaume
                    t, u = alea.random(), alea.random()
                    px, py = 34 * t + 4 * u, -28 + 6 * math.sqrt(t) + 19 * u
                    ligne(
                        px,
                        py,
                        px + 0.7,
                        py + alea.uniform(1.4, 3.0),
                        rgba(alea.choice(("#6E4E42", "#FFE2AE", "#A2785A")), 190),
                        0.24,
                    )
                for k in range(1, 5):
                    courbe(
                        1.9 * k,
                        -28.6 + 4.2 * k,
                        16,
                        -22 + 3.4 * k,
                        36,
                        -20.4 + 3.0 * k,
                        rgba("#5E4038", 110),
                        0.3,
                    )
            for k in range(30):
                px = 10.8 + 0.86 * k
                ligne(
                    px,
                    -7.0 + 0.4 * math.sin(0.1 * k),
                    px + 0.1,
                    -5.6,
                    ("#8E6A52", "#C8A070")[k % 2],
                    0.34,
                )
            for s in (-1, 1):  # rives jaunes à pois noirs
                remplir(
                    trace((0, -29.4), (10.6 * s, -7.0), (8.8 * s, -7.0), (0, -25.0)),
                    degrade(0, -29, 0, -7, "#FFDE5E", ocre, "#D8901E"),
                )
                for k in range(9):
                    t = (k + 0.7) / 9.4
                    ovale(
                        9.7 * s * t,
                        -27.2 + 20.2 * t,
                        0.34,
                        0.4,
                        noir if k % 2 else rouge,
                    )
            remplir(trace((-1.0, -28.4), (0, -31.6), (1.0, -28.4)), "#6E4E42")

    def phaeton(x, y, e, angle):
        """Phaéton à bec jaune, aux longs brins de queue."""
        noir, ombre = "#1E1A2E", "#C2D2EA"
        with repere(x, y, e, angle):
            for c, bout, l in ((-0.6, 1.8, 24), (0.7, 5.0, 21)):  # brins
                axe = lisser([(5.4, 0.1), (12, 0.1 + 0.4 * c), (l, bout)], 8)
                remplir(ruban(axe, (0.5, 0.42, 0.08)), "#FFFFFF")
            # Aile éloignée
            remplir(
                trace((-1.4, -0.6), (0.4, -7.0, 6.6, -12.4), (6.8, -7.6, 3.6, -0.6)),
                ombre,
            )
            remplir(
                trace((6.6, -12.4), (3.4, -9.6, 1.4, -6.2), (3.0, -7.0, 5.4, -8.4)),
                noir,
            )
            # Corps, tête et queue d'un seul tenant
            corps = trace(
                (-8.0, -0.7),
                (-7.2, -2.2, -5.2, -2.0),
                (-1.4, -2.3, 2.4, -1.2),
                (6.0, -0.5, 10.0, 0.5),
                (6.0, 1.3, 3.0, 1.5),
                (-1.6, 2.6, -5.2, 1.0),
                (-7.4, 0.8, -8.0, -0.7),
            )
            remplir(corps, degrade(0, -2, 0, 2.2, "#FFFFFF", "#FFFFFF", "#B8CCE8"))
            remplir(
                trace((-7.8, -0.9), (-9.8, -0.7, -11.6, 0.5), (-9.6, 0.5, -7.6, 0.3)),
                degrade(-11, 0, -8, 0, "#F2801E", "#FFD23E"),
            )
            ligne(-10.8, 0.15, -7.8, -0.3, "#B8521E", 0.14)
            remplir(
                trace((-7.4, -0.9), (-6.4, -1.8, -5.0, -1.2), (-6.0, -0.9, -7.4, -0.9)),
                noir,
            )
            ovale(-6.6, -0.85, 0.42, 0.42, noir)
            ovale(-6.75, -1.0, 0.14, 0.14, "#FFFFFF")
            # Aile proche
            aile = trace(
                (-2.4, 0.0),
                (-3.4, 5.4, 1.4, 11.0),
                (3.0, 12.6, 5.0, 13.6),
                (4.6, 8.0, 4.4, 0.6),
                (1.0, -0.8, -2.4, 0.0),
            )
            remplir(aile, degrade(-2, 0, 4, 12, "#FFFFFF", "#F2F6FF", "#C8D8F0"))
            remplir(
                trace((5.0, 13.6), (1.6, 12.0, -0.6, 8.2), (1.4, 9.8, 4.6, 10.4)), noir
            )
            remplir(trace((3.4, 1.0), (2.8, 4.0, 0.2, 5.6), (2.8, 5.6, 4.4, 2.0)), noir)
            for k in range(5):
                courbe(
                    -0.8 + 0.9 * k,
                    2.4,
                    -0.8 + k,
                    6,
                    1.0 + 0.7 * k,
                    8.8,
                    rgba("#9EB4D6", 170),
                    0.16,
                )

    # 1.4 -- Lac, falaises noyées et mangrove ----------------------------------

    def houle():
        """Ligne d'eau ondulée."""
        return lisser(
            [
                (x, 44.4 + 0.55 * math.sin(0.42 * x) + 0.3 * math.sin(1.1 * x + 1))
                for x in range(-2, 104, 2)
            ],
            4,
        )

    def fond_du_lac():
        remplir(
            trace(*houle(), (104, 101), (-2, 101)),
            degrade(
                0,
                44,
                0,
                95,
                "#B2F2B8",
                "#4ED2A0",
                "#1EA294",
                "#127A82",
                "#1E4E76",
                "#7E2E9E",
                "#4A1666",
            ),
        )
        for x1, x2, x3, x4, a in (
            (26, 31, 8, 24, 60),
            (37, 45, 30, 48, 74),
            (50, 55, 60, 72, 66),
            (62, 65, 84, 94, 48),
        ):
            remplir(
                trace((x1, 44), (x2, 44), (x4, 86), (x3, 86)),
                degrade(0, 44, 0, 86, rgba("#F6FFD2", a * 2), rgba("#D2FFE2", 0)),
            )
        alea = random.Random(15)
        for k in range(nombre(40)):  # voile de bactéries pourpres
            halo(
                alea.uniform(-4, 104),
                alea.uniform(84.6, 91),
                alea.uniform(8, 18),
                alea.uniform(1.0, 2.2),
                alea.choice(("#E85EC2", "#B23ECE", "#FF8ED2")),
                85,
            )
        brume(90, 5, "#2A0E46", 230)

    def surface():
        alea = random.Random(44)
        ligne_eau = trace(*houle(), ferme=False)
        trait(ligne_eau, rgba("#0E7E7E", 130), 1.5)
        trait(ligne_eau, "#FFFFFF", 0.62)
        for _ in range(nombre(60)):  # miroir sous la surface
            x, y = alea.uniform(-2, 102), 45.6 + 4.4 * alea.random() ** 2
            l = alea.uniform(1, 4)
            courbe(
                x - l,
                y,
                x,
                y + 0.6,
                x + l,
                y,
                rgba(alea.choice(("#FFFFFF", "#E2FFD2", "#1E8E86")), 130),
                0.26,
            )

    def parois():
        alea = random.Random(9)
        for s, contour in (
            (
                1,
                trace(
                    (-2, 45),
                    (13, 45.0),
                    (15.4, 50, 10.6, 56),
                    (12.0, 63, 7.0, 70),
                    (8.6, 80, 3.0, 96),
                    (-2, 96),
                ),
            ),
            (
                -1,
                trace(
                    (102, 45),
                    (88, 45.0),
                    (86.0, 50, 90.6, 55),
                    (89.0, 62, 94.0, 69),
                    (92.4, 80, 97.4, 96),
                    (102, 96),
                ),
            ),
        ):
            remplir(
                contour,
                degrade(0, 45, 0, 95, "#3E8E6E", "#1E5E66", "#2A3A6E", "#3E1656"),
            )
            with decoupe(contour):
                for _ in range(nombre(46)):
                    x = alea.uniform(-1, 15) if s > 0 else alea.uniform(85, 101)
                    y = alea.uniform(46, 92)
                    r = alea.uniform(1.0, 2.6)
                    remplir(
                        trace(
                            (x - r, y),
                            (x - 0.4 * r, y - 0.7 * r),
                            (x + 0.8 * r, y - 0.4 * r),
                            (x + r, y + 0.5 * r),
                            (x, y + 0.7 * r),
                        ),
                        rgba(
                            alea.choice(("#7EC88E", "#0E3E52", "#4EA08A", "#123A5E")),
                            90,
                        ),
                    )
            for _ in range(nombre(24)):  # algues et éponges
                y = alea.uniform(47, 74)
                x = (12.6 - 0.24 * (y - 47)) if s > 0 else (88.4 + 0.24 * (y - 47))
                ovale(
                    x + alea.uniform(-2.0, 0.6) * s,
                    y,
                    alea.uniform(0.4, 1.1),
                    alea.uniform(0.3, 0.8),
                    rgba(
                        alea.choice(("#FF8E5E", "#FFD25E", "#8EDE7E", "#E85E8E")), 215
                    ),
                )
        # Racines échasses des palétuviers
        for x, bas, d, l in (
            (0.6, 62, 3.0, 0.8),
            (5.0, 57, 2.6, 0.7),
            (9.0, 54.4, 3.0, 0.62),
            (13.8, 52.4, 2.6, 0.5),
            (18.4, 50.4, 2.2, 0.42),
            (99.6, 60, -3.0, 0.8),
            (95, 56, -2.8, 0.7),
            (90.2, 53.4, -2.6, 0.55),
        ):
            for dd, k in ((d, 1.0), (-0.7 * d, 0.7), (0.3 * d, 0.55)):
                axe = lisser(
                    [
                        (x, 39.6),
                        (x + 0.8 * dd, 43.2),
                        (x + 1.25 * dd, bas - 5),
                        (x + 1.35 * dd, 44 + (bas - 44) * k),
                    ],
                    8,
                )
                remplir(ruban(axe, (l * k, 0.8 * l * k, 0.6 * l * k, 0.06)), "#4A2E3A")
                remplir(
                    ruban(axe, (l * k, 0.8 * l * k, 0.6 * l * k, 0.06), -0.75, 0.0),
                    "#A8705A",
                )

    # 1.5 -- Méduses dorées ----------------------------------------------------

    def meduse(x, y, e, angle, voile=1.0):
        """Méduse dorée des Palaos : ombrelle lisse, bras courts et trapus."""
        clair, or_, ambre, brun = "#FFF6CE", "#FFD062", "#F29A2E", "#A8541E"
        with repere(x, y, e, angle):
            painter.setOpacity(voile)
            if e >= 0.62:
                halo(0, 0, 11, 11, "#FFE88E", 70)
            ovale(0, 0.5, 4.7, 1.3, mix(ambre, brun, 0.5))
            fin = e >= 0.62 and detail
            for rang, liste in enumerate(
                ((-2.7, -0.9, 0.9, 2.7), (-3.6, -1.8, 0.0, 1.8, 3.6))
            ):
                for i, bx in enumerate(liste):
                    long = (
                        6.3
                        + 0.6 * rang
                        - 0.13 * bx * bx
                        + 0.5 * math.sin(3 * bx + rang)
                    )
                    w = 0.98 if rang else 0.9
                    with repere(0.72 * bx, 0, 1, -3.2 * bx):
                        # Bras en massue, festonné, à l'extrémité trapue
                        n, haut = 5, 0.22 * long
                        profil = [
                            (
                                haut + (long - haut) * k / n,
                                w
                                * (
                                    0.62
                                    + 0.42 * math.sin(math.pi * (0.12 + 0.72 * k / n))
                                ),
                            )
                            for k in range(n + 1)
                        ]
                        gauche = [
                            (-l2 - 0.42, 0.5 * (y1 + y2), -l2, y2)
                            for (y1, _), (y2, l2) in zip(profil, profil[1:])
                        ]
                        droite = [
                            (l1 + 0.42, 0.5 * (y1 + y2), l1, y1)
                            for (y1, l1), (y2, _) in zip(profil, profil[1:])
                        ][::-1]
                        bout = profil[-1][1]
                        bras = trace(
                            (-0.5, -0.4),
                            (-0.5, haut),
                            *gauche,
                            (-0.7 * bout, long + 0.75, -0.1, long + 0.45),
                            (0.6 * bout, long + 0.85, bout, long),
                            *droite,
                            (0.5, haut),
                            (0.5, -0.4)
                        )
                        teintes = (
                            (mix(clair, or_, 0.4), or_, ambre)
                            if rang
                            else (mix(or_, brun, 0.35), mix(ambre, brun, 0.35), brun)
                        )
                        remplir(bras, degrade(-w, 0, w, 0.3 * long, *teintes))
                        if fin:
                            alea = random.Random(100 * rang + i)
                            with decoupe(bras):  # replis charnus
                                for py, l1 in profil:
                                    courbe(
                                        -l1 - 0.3,
                                        py,
                                        -0.4,
                                        py + 0.1,
                                        -0.15,
                                        py - 0.5,
                                        rgba(brun, 120),
                                        0.13,
                                    )
                                    courbe(
                                        l1 + 0.3,
                                        py,
                                        0.4,
                                        py + 0.1,
                                        0.2,
                                        py - 0.5,
                                        rgba(brun, 120),
                                        0.13,
                                    )
                                for _ in range(nombre(16)):
                                    px, py = alea.uniform(-1.1, 1.0), alea.uniform(
                                        haut, long + 0.3
                                    )
                                    ovale(
                                        px,
                                        py,
                                        alea.uniform(0.1, 0.26),
                                        alea.uniform(0.09, 0.18),
                                        rgba(clair, 165 if rang else 60),
                                    )
                                ligne(-0.05, 0, 0.05, 0.8 * long, rgba(clair, 90), 0.24)
            dents = [
                (
                    5.0 - 1.25 * k,
                    0.9 + 0.3 * math.sin(math.pi * k / 8),
                    5.0 - 1.25 * (k + 0.0) - 0.0,
                    0.55,
                )
                for k in range(1, 9)
            ]
            ombrelle = trace(
                (5.0, 0.4),
                *[
                    (a + 0.62, 1.7, a, 0.62 + 0.24 * math.sin(math.pi * (5 - a) / 10))
                    for a, _, _, _ in dents
                ],
                (-5.5, -3.6, -3.1, -5.9, 0, -5.9),
                (3.1, -5.9, 5.5, -3.6, 5.0, 0.4)
            )
            remplir(
                ombrelle,
                radial(
                    -1.2,
                    -2.8,
                    6.6,
                    rgba(clair, 235),
                    rgba(or_, 228),
                    rgba(ambre, 238),
                    mix(ambre, brun, 0.3),
                ),
            )
            if e >= 0.62 and detail:
                with decoupe(ombrelle):
                    for k in range(9):
                        a = -4.4 + 1.1 * k
                        courbe(
                            0.25 * a, -5.4, 1.05 * a, -3.4, a, 1.0, rgba(brun, 80), 0.14
                        )
                    for k in range(8):
                        ovale(-4.3 + 1.23 * k, 0.4, 0.2, 0.26, rgba("#FFFFFF", 210))
                    halo(0, -0.4, 3.4, 2.2, brun, 90)
            remplir(
                trace(
                    (-3.5, -2.6),
                    (-2.8, -5.0, -0.2, -5.3),
                    (-2.0, -4.0, -2.5, -2.2),
                    (-3.1, -1.6, -3.5, -2.6),
                ),
                rgba("#FFFFFF", 190),
            )
            courbe(3.0, -4.3, 4.6, -3.0, 4.7, -0.6, rgba("#FFF6CE", 190), 0.3)

    def essaim():
        alea = random.Random(1002)
        for _ in range(nombre(70)):  # multitude lointaine
            x, y = alea.uniform(12, 90), alea.uniform(50, 85)
            r = alea.uniform(0.3, 0.85)
            ovale(x, y + 0.9 * r, 0.7 * r, 0.8 * r, rgba("#E8A23E", 130))
            ovale(
                x,
                y,
                r,
                0.8 * r,
                rgba(alea.choice(("#FFE28E", "#FFF2BE", "#F2BE4E")), 185),
            )
        for x, y, e, a, v in (
            (30.0, 52.0, 0.26, -12, 0.75),
            (54.0, 50.4, 0.3, 14, 0.8),
            (60.6, 55.4, 0.24, -20, 0.7),
            (78.6, 52.0, 0.36, 18, 0.85),
            (15.0, 63.6, 0.4, 24, 0.85),
            (13.4, 75.6, 0.3, -18, 0.75),
            (34.0, 77.0, 0.36, 10, 0.8),
            (51.6, 79.6, 0.3, -24, 0.75),
            (84.6, 62.0, 0.46, -14, 0.9),
            (90.4, 71.6, 0.32, 22, 0.8),
            (73.6, 85.4, 0.3, 12, 0.75),
            (56.4, 88.4, 0.26, -8, 0.7),
            (8.6, 87.6, 0.34, 16, 0.75),
            (47.4, 58.0, 0.34, 20, 0.85),
            (27.0, 86.8, 0.24, 30, 0.7),
        ):
            meduse(x, y, e, a, v)

    # 1.6 -- Nageuse en apnée --------------------------------------------------

    def nageuse(x, y, e, angle):
        peau, ombre, corail, nuit, turquoise = (
            "#C8865A",
            "#8E5440",
            "#FF4E5E",
            "#1E2A5E",
            "#2EE2D2",
        )
        with repere(x, y, e, angle):
            # Jambe et palme éloignées
            remplir(
                trace(
                    (-14, -1.2),
                    (-20, -2.8, -25.4, -4.4),
                    (-26.0, -2.8),
                    (-20.4, -0.2, -14, 1.6),
                ),
                ombre,
            )
            remplir(
                trace(
                    (-24.6, -5.0),
                    (-31, -8.2, -39.4, -8.8),
                    (-40.4, -6.6),
                    (-32.6, -4.4, -25.4, -2.4),
                ),
                degrade(-25, 0, -40, 0, "#0A6E82", "#0E9EA8", "#4ECEC8"),
            )
            remplir(
                trace((-23.4, -4.6), (-25.6, -5.4), (-26.4, -2.4), (-24.2, -1.8)),
                "#0A4E6A",
            )
            for k in range(8):  # chevelure flottante
                meche = lisser(
                    [
                        (-0.6, -2.6 + 0.4 * k),
                        (-4.6, -5.0 + 0.6 * k),
                        (-8.6, -5.6 + 0.66 * k),
                        (
                            -13.4 + 0.7 * abs(k - 3),
                            -5.2 + 0.7 * k + 0.9 * math.sin(2 * k),
                        ),
                    ],
                    8,
                )
                remplir(
                    ruban(meche, (0.7, 0.75, 0.5, 0.04)), ("#1E1218", "#4A2C30")[k % 2]
                )
            # Bras éloigné, le long du corps
            remplir(
                trace(
                    (-3.0, -1.6),
                    (-7.0, -3.4, -11.4, -3.6),
                    (-15.0, -3.6, -16.4, -2.8),
                    (-15.6, -2.0),
                    (-9, -1.4, -4.0, 0.4),
                ),
                ombre,
            )
            # Torse, hanches et jambe d'un seul contour
            remplir(
                trace(
                    (-12.4, -2.2),
                    (-16, -2.7, -20.0, -1.2),
                    (-24.0, 0.8, -28.6, 1.4),
                    (-28.8, 3.2),
                    (-23.4, 3.6, -19.4, 2.8),
                    (-15.4, 2.8, -12.0, 2.6),
                ),
                degrade(0, -2.6, 0, 3.4, "#E8A878", peau, ombre),
            )
            remplir(
                trace(
                    (-2.0, -1.9),
                    (-7.0, -3.1, -12.0, -2.4),
                    (-15.6, -2.9, -18.6, -1.8),
                    (-19.0, 0.4, -18.2, 2.9),
                    (-14.8, 3.1, -11.4, 2.5),
                    (-7.0, 3.3, -2.8, 2.0),
                ),
                degrade(0, -3, 0, 3.2, "#3E52A2", nuit, "#121A3E"),
            )
            remplir(
                trace(
                    (-2.0, -1.9),
                    (-7.0, -3.1, -12.6, -2.4),
                    (-13.4, 0.2, -12.4, 2.6),
                    (-7.0, 3.3, -2.8, 2.0),
                ),
                degrade(0, -3, 0, 3.2, "#FF8E7E", corail, "#B22A52"),
            )
            courbe(-12.8, -2.2, -13.6, 0.2, -12.6, 2.4, "#FFE27E", 0.5)
            for px, py, r in (
                (-6.4, 0.9, 1.0),
                (-9.8, -0.6, 1.1),
                (-10.4, 1.7, 0.7),
                (-7.4, -1.6, 0.7),
            ):
                corolle(px, py, r, 5, 40 * px, "#FFF2E2", "#FFCB4E", 0.6)
            # Palme proche
            remplir(
                trace(
                    (-27.4, 0.8),
                    (-34, 0.0, -43.0, 3.4),
                    (-44.0, 7.0),
                    (-35.0, 5.4, -28.0, 4.0),
                ),
                degrade(-27, 0, -44, 0, "#14A2B2", turquoise, "#A2FFE8"),
            )
            for k in range(3):
                courbe(
                    -28.6,
                    1.8 + 0.6 * k,
                    -35,
                    2.0 + 0.9 * k,
                    -42.6,
                    4.0 + 1.0 * k,
                    rgba("#0E6E8E", 190),
                    0.24,
                )
            remplir(
                trace((-25.8, 0.6), (-28.0, 0.4), (-28.8, 3.8), (-26.0, 3.6)), "#0E5E7E"
            )
            # Cou, tête de profil
            remplir(trace((-4.0, -1.6), (-1.0, -2.0), (0.6, 1.6), (-3.4, 2.0)), ombre)
            with repere(-1.2, 0.2, 1.3, -6):
                remplir(
                    trace(
                        (-1.4, -1.6),
                        (-1.2, -3.8, 1.2, -3.8),
                        (3.0, -3.7, 3.3, -2.0),
                        (3.9, -0.7, 4.2, -0.2),
                        (4.1, 0.1, 3.5, 0.15),
                        (3.95, 0.5, 3.6, 0.8),
                        (3.9, 1.1, 3.4, 1.35),
                        (3.4, 2.4, 2.2, 2.5),
                        (0.2, 2.4, -0.8, 0.8),
                    ),
                    degrade(0, -3, 1, 2.6, "#F2B488", peau),
                )
                ovale(1.9, 0.7, 0.9, 0.6, rgba("#E85E4E", 90))
                courbe(2.5, 0.9, 3.0, 1.35, 3.6, 0.82, "#8E2E3A", 0.24)
                remplir(
                    trace(
                        (-1.6, 0.9),
                        (-2.8, -3.8, 0.9, -4.4),
                        (2.6, -4.4, 3.1, -3.0),
                        (1.2, -3.1, 0.7, -1.6),
                        (0.4, 0.0, -0.6, 0.9),
                    ),
                    "#1E1218",
                )
                courbe(-1.2, -2.2, 0, -3.9, 2.0, -3.8, "#7E5656", 0.26)
                courbe(1.6, -2.0, -0.2, -1.9, -1.7, -1.2, "#123A6E", 0.5)
                remplir(
                    trace(
                        (1.5, -2.9),
                        (3.0, -3.2, 3.9, -2.4),
                        (4.7, -1.2, 4.3, -0.3),
                        (3.0, 0.2, 1.7, -0.4),
                        (1.1, -1.6, 1.5, -2.9),
                    ),
                    "#FF9E2E",
                )
                remplir(
                    trace(
                        (1.9, -2.5),
                        (3.0, -2.7, 3.6, -2.1),
                        (4.2, -1.2, 3.9, -0.6),
                        (2.9, -0.3, 2.0, -0.7),
                        (1.6, -1.6, 1.9, -2.5),
                    ),
                    "#D2F8FF",
                )
                ovale(3.0, -1.45, 0.52, 0.6, "#FFFFFF")
                ovale(3.14, -1.42, 0.34, 0.44, "#3A1E1A")
                ovale(3.22, -1.58, 0.11, 0.11, "#FFFFFF")
                courbe(2.3, -2.2, 2.9, -2.6, 3.5, -2.1, "#2A161A", 0.2)
                corolle(-0.2, -2.2, 1.35, 5, 10, "#FFFFFF", "#FFC62E", 0.55, 0.2)
            # Bras tendu
            ovale(-3.4, 0.9, 1.6, 1.5, corail)
            bras = trace(
                (-4.4, -0.2),
                (-0.6, 0.6, 3.6, 2.4),
                (6.6, 2.9, 9.4, 2.5),
                (10.2, 1.7, 11.0, 1.7),
                (10.9, 2.2, 10.6, 2.6),
                (12.4, 2.3, 14.0, 2.9),
                (14.0, 3.3, 13.4, 3.4),
                (13.6, 3.8, 12.8, 4.0),
                (11.2, 4.5, 9.4, 4.2),
                (6.4, 4.8, 3.0, 4.2),
                (-1.4, 3.6, -4.2, 2.4),
            )
            remplir(bras, degrade(0, 0, 0, 4.6, "#E8A878", peau, ombre))
            remplir(
                trace(
                    (-4.4, -0.2),
                    (-1.4, 0.3, 1.4, 1.5),
                    (0.9, 2.8, 0.5, 3.9),
                    (-1.8, 3.4, -4.2, 2.4),
                ),
                degrade(0, 0, 0, 4, "#FF8E7E", corail),
            )
            ligne(1.4, 1.5, 0.5, 3.9, "#FFE27E", 0.4)

    def bulles():
        alea = random.Random(6)
        for x, y, r in (
            (49.6, 60.6, 0.8),
            (50.8, 57.6, 0.6),
            (49.0, 55.4, 0.95),
            (51.0, 52.4, 0.7),
            (50.0, 49.2, 1.1),
        ):
            ovale(x, y, r, 0.9 * r, rgba("#FFFFFF", 90))
            courbe(
                x - 0.7 * r,
                y - 0.2 * r,
                x - 0.4 * r,
                y - 0.8 * r,
                x + 0.3 * r,
                y - 0.7 * r,
                "#FFFFFF",
                0.2,
            )
        for _ in range(nombre(70)):
            ovale(
                alea.uniform(12, 90),
                alea.uniform(47, 86),
                0.13,
                0.13,
                rgba("#F6FFD8", 170),
            )

    # 1.7 -- Frise et drapeau --------------------------------------------------

    def frise():
        """Bandeau de pignon : poissons, monnaies anciennes et oiseaux porte-bonheur."""
        noir, ocre, rouge, blanc = "#241A1E", "#FFC61E", "#C8321E", "#FFF6E2"
        remplir(rect(-1, 93.4, 102, 8), ocre)
        remplir(rect(-1, 93.2, 102, 0.8), noir)
        remplir(rect(-1, 94.0, 102, 0.4), rouge)
        for i in range(9):
            x = 2.4 + 12.0 * i
            # Monnaie (udoud)
            for r, c in ((2.3, noir), (1.8, blanc), (1.3, rouge), (0.6, ocre)):
                ovale(x, 97.4, r, r, c)
            x += 6.0
            if i % 2:
                remplir(
                    trace(
                        (x - 2.8, 97.4),
                        (x - 0.4, 94.8, x + 1.7, 97.2),
                        (x + 3.0, 95.8),
                        (x + 2.6, 97.4),
                        (x + 3.0, 99.0),
                        (x + 1.7, 97.6),
                        (x - 0.4, 100, x - 2.8, 97.4),
                    ),
                    noir,
                )
                ovale(x - 1.4, 97.1, 0.34, 0.34, blanc)
                for k in range(3):
                    courbe(
                        x - 0.4 + 0.7 * k,
                        96.4,
                        x + 0.0 + 0.7 * k,
                        97.4,
                        x - 0.4 + 0.7 * k,
                        98.4,
                        ocre,
                        0.24,
                    )
            else:
                remplir(
                    trace(
                        (x + 2.9, 95.6),
                        (x + 1.4, 97.0, x + 0.6, 98.6),
                        (x - 0.6, 99.6, x - 1.8, 98.4),
                        (x - 2.0, 97.2, x - 1.8, 96.4),
                        (x - 3.0, 96.4),
                        (x - 1.8, 95.0, x - 0.8, 95.8),
                        (x - 0.4, 97.0, x + 0.4, 96.8),
                        (x + 1.6, 95.4, x + 2.9, 95.6),
                    ),
                    rouge,
                )
                ovale(x - 1.4, 96.0, 0.26, 0.26, blanc)
                for d in (-0.7, 0.1):
                    ligne(x + d, 98.8, x + d - 0.2, 100, noir, 0.3)

    def drapeau():
        l, h = 21.0, 13.2
        with cadre_drapeau(l, h):
            remplir(rect(0, 0, l, h), "#0099FF")
            ovale(0.4375 * l, h / 2, 0.3 * h, 0.3 * h, "#FFFF00")

    # 1.8 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        lagon()
        ilot(27.6, 31.4, 3.0, 3.4, 4)
        ilot(56.6, 32.0, 3.4, 4.2, 5)
        ilot(47.0, 33.6, 3.6, 4.4, 8)
        ilot(34.4, 37.6, 6.2, 8.4, 6)
        ilot(54.0, 39.6, 4.6, 6.6, 7)
        berges()
        bai(74.6, 41.0, 0.78)
        phaeton(83.6, 10.6, 0.8, 10)
        fond_du_lac()
        parois()
        essaim()
        meduse(24.0, 77.6, 1.12, -14)
        meduse(45.6, 82.0, 0.72, 16)
        nageuse(43.4, 64.4, 0.84, 22)
        meduse(88.4, 82.2, 1.2, 14)
        meduse(68.4, 67.0, 1.92, 8)
        bulles()
        surface()
        frise()
        assombrir_bords("#0A2A4E", 80)
        drapeau()
    finally:
        painter.restore()
