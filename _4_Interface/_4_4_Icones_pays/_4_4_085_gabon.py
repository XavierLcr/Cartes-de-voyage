################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.085 – Gabon                                                              #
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


def draw_gabon_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    Plage sauvage de Loango, là où la forêt touche l'océan : un hippopotame surfe la
    vague pendant que des éléphants de forêt se promènent sur le sable et qu'une
    baleine à bosse saute au large. Au premier plan, un mandrill au visage peint ; la
    frise mêle bois sculpté et masques blancs punu.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (56.0, 17.0)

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

    # 1.2 -- Ciel, forêt et large ----------------------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 50),
            degrade(0, 0, 0, 40, "#1E8EC8", "#6ECBD8", "#FFE8A8", "#FFC27E"),
        )
        halo(*SOLEIL, 50, 34, "#FFF3B4", 240)
        rayons(*SOLEIL, 36, 120, "#FFFFDC", 62)
        ovale(*SOLEIL, 6.0, 6.0, "#FFFFEE")
        alea = random.Random(2002)
        for x, y, l, h in ((82, 9, 11, 2.6), (36, 9, 7, 1.7), (93, 25, 9, 2.0)):
            nuage(x, y, l, h, "#FFFFFF", "#FFE9C4", "#E8AE9A", alea, 30)
        volee(((44, 26, 0.6), (47, 24.4, 0.7), (41.6, 24.8, 0.5)), "#7E5A6E")

    def ocean():
        alea = random.Random(17)
        remplir(
            rect(-1, 35.6, 102, 36),
            degrade(0, 35.6, 0, 66, "#F2C98E", "#4EB2BE", "#1E8EA8", "#147A92"),
        )
        vagues(36, 52, ("#FFFFFF", "#FFE9B8", "#147A9E"), alea, 160, -1, 101)
        reflets(SOLEIL[0], 36, 48, ("#FFFFFF", "#FFF2B8", "#FFD98A"), alea, 90, 1.8)

    def foret():
        """Lisière de la forêt équatoriale, jusqu'au bord de l'eau."""
        alea = random.Random(85)
        remplir(
            trace(
                (-2, 45),
                (-2, 23),
                (10, 22, 20, 27),
                (32, 32, 40, 37.6),
                (30, 41, -2, 45),
            ),
            "#1E5A46",
        )
        for x, h in ((3.4, 24.6), (13.6, 25.6), (23, 29.6), (31, 33.6)):  # fûts clairs
            ligne(x, 42.6 - 0.14 * x, x, h, "#C8B08E", 0.7)
        frondaison(
            [
                (0, 25, 4.4),
                (7, 23.4, 4.6),
                (14, 26, 4.2),
                (20, 29, 3.8),
                (3, 32, 4.4),
                (11, 32.6, 4.4),
                (19, 34.4, 3.6),
                (25.6, 32.6, 3.4),
                (30.4, 35.0, 2.7),
                (34.8, 36.4, 1.8),
                (1, 39, 3.8),
                (9.6, 39.0, 3.6),
                (17.6, 39.4, 3.0),
                (25, 38.4, 2.6),
            ],
            ("#1E5A46", "#2E8450", "#62B04E", "#D2DC68"),
            alea,
            1.2,
        )
        remplir(
            trace((-2, 42), (18, 40.8, 38, 38.2), (46, 38.0), (30, 43.0, -2, 46)),
            degrade(0, 38, 0, 45, "#FFF0C6", "#E8C48E"),
        )

    def baleine(x, y, e):
        """Baleine à bosse en plein saut."""
        with repere(x, y, e, 0, -1):
            for a in range(-168, -10, 13):
                t = math.radians(a)
                courbe(
                    0,
                    0,
                    6.5 * math.cos(t),
                    6.5 * math.sin(t),
                    9.5 * math.cos(t),
                    4.6 * math.sin(t),
                    rgba("#FFFFFF", 215),
                    0.7,
                )
            corps = trace(
                (-4.6, 1.2),
                (-5.4, -9, 1.6, -15.4),
                (5.6, -18.6, 8.2, -17.0),
                (8.6, -13.4, 5.4, -8.0),
                (3.4, -3.6, 4.0, 1.2),
            )
            remplir(corps, degrade(-4, 0, 7, 0, "#2E4660", "#3E5E7E", "#D8E4EA"))
            with decoupe(corps):
                for k in range(6):
                    courbe(
                        8.6 - 0.7 * k,
                        -16,
                        5.0 - 0.7 * k,
                        -8,
                        3.4 - 0.6 * k,
                        1,
                        rgba("#6E8EA6", 210),
                        0.26,
                    )
            remplir(
                trace(
                    (-0.6, -8.4), (-7.0, -10.6, -9.4, -5.6), (-6.0, -6.2, -1.4, -4.8)
                ),
                degrade(-9, 0, 0, 0, "#D8E4EA", "#3E5E7E"),
            )
            ovale(4.2, -13.0, 0.34, 0.34, "#0E1624")
            halo(0, 0.6, 9, 1.8, "#FFFFFF", 255)

    # 1.3 -- La vague ----------------------------------------------------------

    def vague():
        """Rouleau vert translucide, dont la lèvre retombe à droite."""
        alea = random.Random(7)
        face = trace(
            (-2, 73),
            (-2, 55),
            (14, 52.6, 28, 47.2),
            (46, 40.0, 66, 37.6),
            (82, 35.8, 93, 39.4),
            (101, 42.4, 104, 50),
            (104, 73),
        )
        remplir(
            face,
            degrade(
                0, 37, 0, 71, "#C2F6CE", "#5ED6BC", "#1EA6AC", "#127E96", "#2E98A8"
            ),
        )
        with decoupe(face):
            halo(60, 41, 34, 9, "#FFFBC2", 190)
            for k in range(26):  # eau aspirée vers la crête
                x = -8 + 4.4 * k
                c = ("#E8FFF2", "#0E7088", "#9EF0D8")[k % 3]
                courbe(
                    x - 9, 74, x + 2, 60, x + 13, 38, rgba(c, 105), 0.34 + 0.3 * (k % 2)
                )
            for _ in range(nombre(90)):
                x, y = alea.uniform(-1, 101), alea.uniform(46, 70)
                courbe(
                    x, y, x + 1.4, y - 0.9, x + 3.0, y - 1.2, rgba("#FFFFFF", 150), 0.24
                )
        # Lèvre et embruns
        crete = lisser(
            [
                (-3, 55.4),
                (14, 52.4),
                (28, 47.0),
                (46, 40.4),
                (66, 37.4),
                (84, 36.8),
                (95, 40.4),
                (101, 47),
            ],
            12,
        )
        for x, y in crete:
            for _ in range(4 if detail else 2):
                r = alea.uniform(0.4, 1.3) * (0.7 + x / 160)
                ovale(
                    x + alea.uniform(-0.9, 0.9),
                    y + alea.uniform(-1.0, 1.1),
                    r,
                    0.86 * r,
                    rgba(alea.choice(("#FFFFFF", "#FFFFFF", "#D8F6EE")), 235),
                )
        for _ in range(nombre(110)):
            x, y = alea.choice(crete)
            d = abs(alea.gauss(0, 3.0))
            ovale(x - 0.7 * d, y - d, 0.2, 0.2, rgba("#FFFFFF", 225))

    def ecume(y, graine, x1=-2, x2=102, epais=1.0):
        alea = random.Random(graine)
        for _ in range(nombre(2.3 * (x2 - x1) * epais)):
            x = alea.uniform(x1, x2)
            r = alea.uniform(0.5, 1.7) * epais
            yy = y + 0.8 * math.sin(x / 6 + graine) + alea.gauss(0, 0.9) * epais
            ovale(
                x,
                yy,
                r,
                0.7 * r,
                rgba(alea.choice(("#FFFFFF", "#FFFFFF", "#D2F2EE", "#FFF6E0")), 235),
            )

    # 1.4 -- Hippopotame surfeur -----------------------------------------------

    def hippopotame(x, y, e, sens, angle, graine=3):
        """Il glisse dans la vague, gueule grande ouverte."""
        clair, moyen, sombre, rose = "#DDB0B8", "#9A748C", "#5A3E5E", "#F2AEA8"
        alea = random.Random(graine)
        with repere(x, y, e, angle, sens):
            # Gerbe derrière lui
            for k in range(18):
                t = math.radians(-172 + 4.6 * k)
                courbe(
                    -12,
                    0,
                    -12 + 9 * math.cos(t),
                    9 * math.sin(t) - 3,
                    -12 + (15 + 5 * (k % 3)) * math.cos(t),
                    (10 + 4 * (k % 3)) * math.sin(t) + 2,
                    rgba("#FFFFFF", 215),
                    0.8,
                )
            peau = degrade(0, -23, 0, 4, clair, moyen, sombre)
            # Oreille du fond, puis intérieur de la gueule
            with repere(14.6, -21.6, 1, 10):
                ovale(0, -1.2, 1.3, 1.8, mix(sombre, moyen, 0.45))
            remplir(
                trace(
                    (14.0, -7.0),
                    (19, -13.4, 28.0, -12.4),
                    (26.0, -7.4, 27.8, -1.2),
                    (20, 0.6, 14.0, -7.0),
                ),
                degrade(14, 0, 28, 0, "#7E2444", "#D8587A", "#F28E9A"),
            )

            remplir(
                trace(
                    (15.4, -5.4),
                    (20.0, -8.4, 25.6, -5.2),
                    (26.8, -3.4, 25.4, -1.6),
                    (19, -0.6, 15.4, -5.4),
                ),
                degrade(0, -7, 0, -1, "#FFA8A6", "#E2707E"),
            )
            courbe(17.2, -5.2, 21, -6.2, 25.2, -3.6, "#D25E74", 0.3)
            # Corps, tête et mâchoire d'un seul tenant
            corps = trace(
                (-18.6, 4),
                (-21.0, -13.4, -9.0, -17.0),
                (-1.0, -18.8, 5.4, -17.6),
                (8.6, -18.4, 10.6, -20.8),
                (13.0, -23.2, 16.2, -21.6),
                (17.6, -24.0, 20.2, -22.2),
                (21.4, -21.0, 21.6, -19.8),
                (24.4, -19.2, 26.6, -20.2),
                (30.2, -21.6, 32.6, -18.4),
                (34.6, -14.8, 32.6, -11.8),
                (30.4, -9.6, 27.0, -11.6),
                (19.6, -13.0, 14.6, -7.4),
                (17.8, -2.4, 24.2, -1.8),
                (27.4, -3.6, 29.8, -1.4),
                (31.4, 1.4, 28.0, 3.6),
                (21.0, 6.4, 13.0, 4.0),
                (0, 5.0, -18.6, 4),
            )
            remplir(corps, peau)
            with decoupe(corps):
                halo(-5, -17.0, 12, 3.2, "#FFF2E6", 205)
                halo(-2, 0.4, 15, 4.4, rose, 110)
                halo(14.4, -20.6, 5, 2.0, "#FFF2E6", 170)
                halo(29.4, -18.4, 3.8, 2.2, "#FFE6DE", 215)
                halo(30.0, -11.4, 4.4, 1.5, rose, 225)  # lèvres
                halo(24.0, -1.2, 7.4, 1.3, rose, 235)
                halo(10.6, -5.4, 4.6, 6.4, rgba("#FFD8CE"), 70)  # joue
                courbe(20.4, -18.4, 23.4, -16.6, 27.0, -16.8, rgba(sombre, 80), 0.6)
                for px, py, l in (
                    (6.6, -16.6, 1.0),
                    (4.4, -16.8, 0.86),
                    (2.2, -17.0, 0.6),
                ):  # plis du cou
                    courbe(
                        px,
                        py,
                        px - 3.0 * l,
                        py + 7.4,
                        px + 0.8,
                        py + 15.0 * l,
                        rgba(sombre, 150),
                        0.6,
                    )
                    courbe(
                        px + 0.8,
                        py,
                        px - 2.2 * l,
                        py + 7.4,
                        px + 1.6,
                        py + 15.0 * l,
                        rgba("#FFDCD8", 80),
                        0.5,
                    )
            courbe(14.6, -7.4, 13.4, -6.4, 13.2, -4.6, rgba(sombre, 190), 0.5)
            courbe(27.0, -11.6, 19.6, -13.0, 14.6, -7.4, rgba("#4E2440", 170), 0.34)
            # Canines et incisives
            remplir(
                trace(
                    (26.0, -1.8),
                    (26.6, -5.8, 25.4, -8.2),
                    (28.4, -6.4, 28.6, -1.8),
                    (27.4, -1.2, 26.0, -1.8),
                ),
                degrade(25.4, 0, 28.6, 0, "#FFFFF2", "#E2C894"),
            )
            for px, h in ((21.4, 1.6), (23.4, 1.9)):
                remplir(
                    trace(
                        (px - 0.6, -1.7),
                        (px - 0.4, -2.0 - h, px + 0.3, -1.9 - h),
                        (px + 0.8, -2.8, px + 0.7, -1.6),
                    ),
                    "#FFFBE8",
                )
            remplir(
                trace(
                    (26.6, -11.7), (26.9, -8.8, 27.7, -8.2), (28.6, -9.2, 28.6, -11.2)
                ),
                "#FFFBE8",
            )
            # Naseaux, moustaches, oreille et œil
            ovale(30.6, -18.4, 1.15, 0.72, "#3E2440")
            ovale(27.6, -19.4, 0.72, 0.42, "#3E2440")
            courbe(29.0, -18.8, 30.6, -20.0, 32.0, -18.4, rgba("#FFECE6", 190), 0.3)
            for px, py in (
                (28.6, -13.0),
                (30.2, -13.4),
                (31.6, -14.2),
                (29.6, -14.6),
                (31.2, -15.4),
                (24.4, 0.8),
                (26.2, 1.4),
                (27.8, 0.8),
            ):
                ovale(px, py, 0.22, 0.22, sombre)
            with repere(10.4, -20.0, 1, -20):
                ovale(0, -1.5, 1.7, 2.3, moyen)
                ovale(0.15, -1.3, 0.95, 1.5, rose)
                courbe(-1.4, -2.4, -0.4, -4.0, 1.2, -2.9, rgba("#FFECE6", 200), 0.3)
            ovale(18.4, -20.3, 1.9, 1.7, mix(moyen, clair, 0.3))
            ovale(18.6, -20.2, 1.3, 1.24, "#FFF6E6")
            ovale(18.95, -20.1, 0.88, 0.98, "#2A1626")
            ovale(18.6, -20.55, 0.32, 0.32, "#FFFFFF")
            courbe(16.7, -20.6, 18.4, -22.8, 20.5, -20.8, sombre, 0.5)
            courbe(17.0, -18.7, 18.6, -18.0, 20.0, -18.9, rgba(sombre, 150), 0.3)
            for _ in range(nombre(26)):  # gouttes
                ovale(
                    alea.uniform(-16, 26),
                    alea.uniform(-27, -19),
                    0.22,
                    0.28,
                    rgba("#FFFFFF", 235),
                )

    # 1.5 -- Plage et éléphants de forêt ---------------------------------------

    def plage():
        alea = random.Random(30)
        remplir(
            rect(-1, 69.4, 102, 28),
            degrade(0, 69, 0, 94, "#BFE2D8", "#F2DEB0", "#EFC98C", "#D8A468"),
        )
        for y, c, a in ((72.4, "#8ECFCB", 150), (75.6, "#FFFFFF", 170)):
            remplir(
                trace(
                    (-2, y - 3),
                    (-2, y),
                    (18, y + 2.4, 40, y + 0.4),
                    (66, y - 1.6, 102, y + 1.4),
                    (102, y - 3),
                ),
                rgba(c, a),
            )
        for _ in range(nombre(170)):
            x, y = alea.uniform(-1, 101), alea.uniform(77, 94)
            ovale(
                x,
                y,
                alea.uniform(0.1, 0.3),
                alea.uniform(0.07, 0.17),
                rgba(alea.choice(("#FFFFFF", "#B27E4E", "#FFE9BE")), 190),
            )
        for k in range(11):  # traces de pas
            ovale(
                96 - 4.4 * k,
                85.4 + 0.5 * (k % 2) * 2 + 0.24 * k,
                0.8,
                0.34,
                rgba("#A8703E", 130),
            )
        herbes(30, (52, 90, 72, 95), 3.6, ("#7EAE4A", "#B8CC62", "#4E8A46"), alea, -0.4)
        for x, y in ((60.4, 92.8), (67.4, 91.4)):  # liseron de plage
            for dx, dy, a in ((-3.0, 0.5, 190), (2.6, 0.7, -8), (0.4, -0.6, -60)):
                feuille(x, y, a, 3.0, 0.9, "#5EA24A", "#CDE58A")
            corolle(x, y - 0.6, 1.7, 5, 18, "#D85EB4", "#FFE2F2", 0.7, 0.0, 0.8)

    def elephant(x, y, e, sens, petit=False):
        """Éléphant de forêt : oreilles rondes, défenses droites."""
        clair, moyen, sombre, rose = "#DCC8BC", "#A08C8E", "#66525F", "#DCA69E"
        alea = random.Random(7)
        with repere(x, y, e, 0, sens):
            halo(0, 0.2, 19, 1.7, "#8E5A3E", 190)
            peau = degrade(0, -32, 0, 1, clair, moyen, sombre)
            fond = degrade(0, -18, 0, 0, "#6E5A66", "#4E3E4E")
            # Queue et pattes du fond
            courbe(-13.4, -21.6, -17.2, -17.0, -15.8, -10.4, moyen, 0.9)
            for d in (-0.6, 0, 0.6):
                courbe(
                    -15.8, -10.8, -15.9 + d, -9.0, -15.6 + 1.6 * d, -7.4, "#3E2E3E", 0.5
                )
            remplir(
                trace(
                    (-7.0, -13),
                    (-4.4, -6, -4.8, -1.0),
                    (0.6, -1.0),
                    (0.2, -6, 2.4, -13),
                ),
                fond,
            )
            remplir(
                trace(
                    (7.6, -15),
                    (10.6, -7, 10.8, -1.0),
                    (16.2, -1.0),
                    (15.8, -8, 13.6, -17),
                ),
                fond,
            )
            # Corps et pattes proches
            corps = trace(
                (-13.8, -20),
                (-13.4, -27.2, -5.4, -27.6),
                (2.0, -28.8, 9.0, -26.6),
                (13.6, -22.6, 11.8, -15.0),
                (10.4, -8.0, 10.2, 0),
                (3.4, 0),
                (4.0, -6.4, 2.2, -10.8),
                (-2.0, -9.0, -6.2, -11.2),
                (-7.0, -6.0, -6.6, 0),
                (-13.4, 0),
                (-12.6, -5.0, -13.6, -9.6),
                (-15.4, -14.0, -13.8, -20),
            )
            remplir(corps, peau)
            with decoupe(corps):
                halo(-4, -27.0, 10, 3.0, "#FFF4E8", 170)
                halo(-2.4, -10.4, 9, 2.6, "#4E3A4A", 120)
                halo(8, -19, 7, 8, "#4E3A4A", 90)  # ombre de l'oreille
                courbe(-5.6, -19, -8.6, -14.0, -6.2, -10.6, rgba(sombre, 120), 0.4)
                for _ in range(nombre(34)):  # rides
                    px, py = alea.uniform(-13, 10), alea.uniform(-24, -2)
                    courbe(
                        px, py, px + 1.0, py + 0.5, px + 2.1, py, rgba(sombre, 85), 0.2
                    )
                for x1, x2 in ((-13, -6.8), (3.6, 10.2)):
                    for py in (-4.4, -3.2):
                        courbe(
                            x1,
                            py,
                            (x1 + x2) / 2,
                            py + 0.9,
                            x2,
                            py,
                            rgba(sombre, 110),
                            0.26,
                        )
            for px in (-12.0, -10.2, -8.3, 5.2, 7.1, 9.0, 11.9, 13.4, 14.9):  # ongles
                ovale(px, -0.6 if px < 10 else -1.4, 0.78, 0.62, "#EADACC")
            # Tête et trompe ; celle du petit est plus grosse, en proportion
            with repere(*((-3.4, 3.4, 1.22) if petit else (0, 0, 1))):
                teinte = degrade(0, -32, 0, -3, clair, moyen, mix(moyen, sombre, 0.5))
                tete = trace(
                    (7.4, -26.4),
                    (9.6, -32.4, 15.0, -32.0),
                    (19.4, -31.4, 20.6, -27.0),
                    (21.4, -23.6, 23.0, -19.6),
                    (24.8, -14.8, 26.2, -11.2),
                    (27.6, -8.2, 30.2, -8.6),
                    (31.8, -9.0, 32.3, -11.2),
                    (32.7, -12.7, 33.8, -11.8),
                    (35.2, -11.6, 35.0, -9.8),
                    (34.4, -5.6, 30.2, -5.4),
                    (25.0, -5.2, 22.2, -10.2),
                    (20.2, -14.4, 18.8, -17.4),
                    (17.4, -19.0, 15.6, -17.8),
                    (13.2, -16.4, 11.0, -18.2),
                    (7.4, -20.6, 7.4, -26.4),
                )
                if not petit:
                    remplir(
                        trace(
                            (18.6, -18.4),
                            (20.0, -19.2),
                            (20.6, -12.0, 18.9, -8.4),
                            (18.6, -12.6, 18.6, -18.4),
                        ),
                        "#D8C09E",
                    )
                remplir(tete, teinte)
                with decoupe(tete):
                    halo(15.0, -31.0, 5.0, 2.2, "#FFF4E8", 200)
                    halo(21.0, -24.0, 2.0, 5.0, "#FFF4E8", 110)
                    for k in range(12):  # plis de la trompe
                        t = k / 11
                        px, py = (
                            19.4 + 5.4 * t + 2.2 * t * t,
                            -21.0 + 13.6 * t - 0.6 * t * t,
                        )
                        courbe(
                            px,
                            py + 0.9,
                            px + 1.6,
                            py + 0.9,
                            px + 2.9 - 0.6 * t,
                            py - 0.5,
                            rgba(sombre, 135),
                            0.26,
                        )
                courbe(16.0, -17.9, 17.4, -18.6, 18.6, -18.2, rgba(sombre, 200), 0.4)
                if not petit:
                    remplir(
                        trace(
                            (16.0, -19.6),
                            (17.5, -20.4),
                            (19.6, -13.4, 18.3, -6.6),
                            (16.6, -12.0, 16.0, -19.6),
                        ),
                        degrade(16, 0, 19, 0, "#FFFBEA", "#E8CDA0"),
                    )
                    courbe(
                        15.6, -19.4, 16.6, -21.0, 18.0, -20.2, rgba(sombre, 170), 0.5
                    )
                else:
                    for _ in range(nombre(26)):  # duvet
                        t = math.radians(alea.uniform(-150, -40))
                        px, py = 13.8 + 5.4 * math.cos(t), -27.0 + 5.0 * math.sin(t)
                        ligne(
                            px,
                            py,
                            px + 1.3 * math.cos(t),
                            py + 1.3 * math.sin(t),
                            "#7E5A4E",
                            0.24,
                        )
                # Œil
                r = 1.2 if petit else 0.9
                ovale(16.7, -25.4, 1.6 * r, 1.4 * r, mix(moyen, sombre, 0.4))
                ovale(16.8, -25.3, 0.98 * r, 0.96 * r, "#5E3420")
                ovale(16.9, -25.3, 0.62 * r, 0.64 * r, "#160C14")
                ovale(16.6, -25.7, 0.26 * r, 0.26 * r, "#FFFFFF")
                courbe(
                    16.8 - 1.7 * r,
                    -25.6,
                    16.8,
                    -25.4 - 2.0 * r,
                    16.8 + 1.7 * r,
                    -25.2,
                    sombre,
                    0.36,
                )
                for d in (0.2, 0.9):
                    courbe(
                        15.2 + d,
                        -23.7,
                        16.6 + d,
                        -23.1,
                        17.6 + d,
                        -23.8,
                        rgba(sombre, 110),
                        0.2,
                    )
                # Grande oreille arrondie
                oreille = trace(
                    (11.6, -30.2),
                    (5.2, -33.6, 1.4, -28.8),
                    (-1.8, -23.6, 1.6, -18.6),
                    (4.2, -14.6, 7.6, -16.2),
                    (9.6, -17.6, 10.0, -20.4),
                    (10.8, -22.8, 12.4, -24.4),
                    (13.8, -27.6, 11.6, -30.2),
                )
                remplir(
                    oreille, degrade(0, -31, 11, -16, "#F2DED0", "#C2AAA6", "#8E7880")
                )
                with decoupe(oreille):
                    halo(7.6, -23.4, 4.6, 6.0, rose, 130)
                    for x2, y2 in ((1.6, -26.0), (1.6, -21.8), (4.0, -18.0)):
                        courbe(
                            10.8,
                            -26.4,
                            0.5 * (10.8 + x2) + 0.6,
                            0.5 * (y2 - 26.4) - 1.0,
                            x2,
                            y2,
                            rgba(sombre, 105),
                            0.34,
                        )
                trait(oreille, rgba(sombre, 170), 0.32)
                courbe(11.6, -30.2, 5.2, -33.6, 1.4, -28.8, "#FFF2E6", 0.5)

    # 1.6 -- Mandrill ----------------------------------------------------------

    def mandrill(x, y, e):
        """Mâle assis, museau écarlate et joues bleues striées."""
        clair, moyen, sombre = "#C8B26A", "#7E7446", "#3A3A2E"
        alea = random.Random(9)
        with repere(x, y, e):
            halo(0, 0.4, 15, 1.8, "#8E5A3E", 190)
            # Corps, pattes arrière et bras posés sur les genoux
            dos = trace(
                (-12.4, 0.4),
                (-15.6, -13.0, -9.0, -22.4),
                (0, -27.0, 9.0, -22.4),
                (15.6, -13.0, 12.4, 0.4),
                (0, 1.8, -12.4, 0.4),
            )
            remplir(dos, degrade(-13, 0, 13, 0, clair, moyen, sombre))
            halo(0, -8, 7, 9, "#E8DCB0", 220)
            for s in (-1, 1):
                remplir(
                    trace(
                        (4.0 * s, -1.0),
                        (3.6 * s, -9.6, 9.6 * s, -10.2),
                        (14.6 * s, -8.6, 13.6 * s, -0.6),
                        (9.0 * s, 1.4, 4.0 * s, -1.0),
                    ),
                    (
                        degrade(4 * s, 0, 14 * s, 0, moyen, sombre)
                        if s > 0
                        else degrade(-14, 0, -4, 0, clair, moyen)
                    ),
                )
                remplir(
                    trace(
                        (3.4 * s, -0.8),
                        (5.0 * s, -2.2, 9.6 * s, -1.4),
                        (11.0 * s, 0.7, 9.4 * s, 1.1),
                        (4.0 * s, 1.4, 3.4 * s, -0.8),
                    ),
                    "#4E3E46",
                )
                for d in range(3):
                    ligne(
                        (8.2 + 0.8 * d) * s,
                        0.0 + 0.2 * d,
                        (9.2 + 0.7 * d) * s,
                        0.9,
                        "#2E222E",
                        0.2,
                    )
                bras = ruban(
                    lisser([(9.0 * s, -19.0), (12.2 * s, -12.6), (7.4 * s, -7.0)], 9),
                    (3.4, 2.7, 1.6),
                )
                remplir(
                    bras,
                    degrade(
                        0,
                        -20,
                        0,
                        -6,
                        moyen if s > 0 else clair,
                        sombre if s > 0 else moyen,
                    ),
                )
                ovale(6.6 * s, -6.6, 1.9, 1.5, "#4E3E46")
                for d in range(4):
                    ligne(
                        (5.4 + 0.7 * d) * s,
                        -6.0,
                        (5.0 + 0.7 * d) * s,
                        -4.7,
                        "#4E3E46",
                        0.62,
                    )
            pelage(
                [(-10.4, -17), (-12.6, -9), (-11.6, -3)],
                1.8,
                1.7,
                -0.3,
                0.9,
                (clair, sombre, "#E8D68E"),
                0.26,
                4,
                60,
            )
            pelage(
                [(10.4, -17), (12.6, -9), (11.6, -3)],
                1.8,
                1.7,
                0.3,
                0.9,
                (moyen, sombre, "#A89A5A"),
                0.26,
                5,
                60,
            )
            with repere(0, -24.0):
                # Crinière
                for r, c1, c2 in ((11.6, sombre, moyen), (10.4, moyen, clair)):
                    for k in range(46):
                        t = math.radians(-205 + 230 * k / 45)
                        l = r * alea.uniform(0.9, 1.08)
                        remplir(
                            trace(
                                (6 * math.cos(t - 0.13), -1 + 6 * math.sin(t - 0.13)),
                                (l * math.cos(t), -1 + l * 1.02 * math.sin(t)),
                                (6 * math.cos(t + 0.13), -1 + 6 * math.sin(t + 0.13)),
                            ),
                            (c1, c2)[k % 2],
                        )
                ovale(0, -1.4, 8.6, 9.0, degrade(0, -10, 0, 7, moyen, clair))
                for s in (-1, 1):  # favoris blancs
                    for k in range(11):
                        t = math.radians(8 + 7.0 * k)
                        remplir(
                            trace(
                                (5.0 * s, 0.4 + 0.3 * k),
                                (
                                    (8.0 + 3.0 * math.cos(t)) * s,
                                    2.0 + 7.6 * math.sin(t),
                                ),
                                (4.2 * s, 1.8 + 0.4 * k),
                            ),
                            ("#FFFFFF", "#EDE6D8")[k % 2],
                        )
                    ovale(7.8 * s, -2.6, 1.5, 1.9, "#E29A8E")
                    ovale(7.9 * s, -2.6, 0.8, 1.2, "#B0605E")
                for k in range(17):  # barbe d'or
                    px = -3.6 + 0.45 * k
                    courbe(
                        px,
                        6.6,
                        px * 1.05,
                        9.4,
                        px * 0.55,
                        13.0 - 0.32 * abs(k - 8),
                        ("#FFB62E", "#FFD85E", "#F2902E")[k % 3],
                        0.72,
                    )
                # Arcade et yeux
                masque = trace(
                    (0, -7.0),
                    (6.2, -7.4, 6.4, -3.2),
                    (5.6, 0, 5.0, 4.6),
                    (4.0, 8.6, 0, 8.6),
                    (-4.0, 8.6, -5.0, 4.6),
                    (-5.6, 0, -6.4, -3.2),
                    (-6.2, -7.4, 0, -7.0),
                )
                remplir(masque, degrade(0, -7, 0, 8, "#4A3A46", "#5E4A56", "#3A2A38"))
                for s in (-1, 1):  # joues bleues
                    joue = trace(
                        (1.1 * s, -2.2),
                        (4.4 * s, -2.8, 5.0 * s, 1.0),
                        (4.9 * s, 4.6, 3.0 * s, 5.8),
                        (1.5 * s, 5.4, 1.2 * s, 3.4),
                    )
                    remplir(
                        joue,
                        degrade(1 * s, 0, 5 * s, 0, "#A8DAFF", "#4E9EF2", "#2E62D8"),
                    )
                    with decoupe(joue):
                        for k in range(5):
                            courbe(
                                (1.7 + 0.72 * k) * s,
                                -2.8,
                                (2.2 + 0.78 * k) * s,
                                1.4,
                                (1.5 + 0.66 * k) * s,
                                6.0,
                                rgba("#1E3EA8", 200),
                                0.3,
                            )
                    ovale(2.7 * s, -3.8, 1.5, 1.15, "#1E121C")
                    ovale(2.7 * s, -3.7, 1.12, 0.95, "#F2A83E")
                    ovale(2.6 * s, -3.7, 0.55, 0.62, "#120A12")
                    ovale(2.6 * s - 0.35, -4.05, 0.24, 0.24, "#FFFFFF")
                    courbe(1.0 * s, -4.9, 2.9 * s, -6.6, 5.2 * s, -4.4, "#2A1E28", 0.8)
                arete = trace(
                    (-0.9, -4.4),
                    (0, -5.0, 0.9, -4.4),
                    (1.2, 0, 1.5, 3.4),
                    (3.0, 4.6, 2.4, 6.0),
                    (0, 7.2, -2.4, 6.0),
                    (-3.0, 4.6, -1.5, 3.4),
                    (-1.2, 0, -0.9, -4.4),
                )
                remplir(arete, degrade(-2, 0, 2, 0, "#FF7E6E", "#F22E3A", "#B8122E"))
                courbe(-0.4, -3.6, -0.5, 0, -0.7, 3.6, rgba("#FFFFFF", 170), 0.4)
                for s in (-1, 1):
                    ovale(1.1 * s, 5.2, 0.62, 0.52, "#3A0A1A")
                courbe(-2.8, 7.3, 0, 8.3, 2.8, 7.3, "#1E121C", 0.36)

    # 1.7 -- Frise et drapeau --------------------------------------------------

    def frise():
        """Bois d'okoumé sculpté et masques blancs."""
        remplir(rect(-1, 93.8, 102, 8), degrade(0, 93.8, 0, 100, "#8E4A32", "#5E2A26"))
        remplir(rect(-1, 93.8, 102, 0.5), "#F2B87E")
        p = 8.4
        for k in range(13):
            x = -0.4 + p * k
            for s in (-1, 1):
                for j in range(3):
                    t = 2.4 - 0.75 * j
                    remplir(
                        trace(
                            (x + p / 2 + s * (0.3 + t), 97.3),
                            (x + p / 2 + 0.3 * s, 97.3 - t),
                            (x + p / 2 + 0.3 * s, 97.3 + t),
                        ),
                        ("#F2B87E", "#5E2A26", "#E2603E")[j],
                    )
            ovale(x, 97.6, 1.65, 2.1, "#FFF6E6")
            remplir(
                trace(
                    (x - 1.9, 96.6),
                    (x - 2.0, 94.4, x, 94.5),
                    (x + 2.0, 94.4, x + 1.9, 96.6),
                    (x, 95.4, x - 1.9, 96.6),
                ),
                "#1E1218",
            )
            for s in (-1, 1):
                courbe(
                    x + 0.35 * s,
                    97.3,
                    x + 0.8 * s,
                    97.0,
                    x + 1.2 * s,
                    97.4,
                    "#1E1218",
                    0.24,
                )
            ligne(x, 97.0, x, 98.0, "#C8A28E", 0.22)
            ovale(x, 98.8, 0.5, 0.26, "#D22E3E")
            remplir(
                trace((x - 0.3, 96.3), (x, 95.9), (x + 0.3, 96.3), (x, 96.7)), "#D22E3E"
            )

    def drapeau():
        l, h = 19.0, 14.25
        with cadre_drapeau(l, h):
            for k, c in enumerate(("#009E60", "#FCD116", "#3A75C4")):
                remplir(rect(0, k * h / 3, l, h / 3 + 0.05), c)

    # 1.8 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        ocean()
        baleine(80.0, 36.6, 0.86)
        foret()
        vague()
        hippopotame(95.0, 52.0, 0.36, -1, 4, 5)
        ecume(53.6, 14, 85, 103, 0.62)
        hippopotame(58.0, 60.6, 0.88, -1, 4)
        ecume(63.6, 21, 30, 80, 0.95)
        ecume(69.6, 3)
        ecume(66.6, 8, 30, 102, 1.2)
        plage()
        ecume(70.0, 11, -2, 102, 1.35)
        ecume(72.8, 5, -2, 102, 0.7)
        elephant(41.0, 88.8, 0.42, 1, True)
        elephant(86.4, 92.6, 0.8, -1)
        mandrill(18.4, 92.4, 1.1)
        frise()
        assombrir_bords("#3E1E3E", 80)
        drapeau()
    finally:
        painter.restore()
