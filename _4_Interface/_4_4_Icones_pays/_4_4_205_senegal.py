################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.205 – Sénégal                                                            #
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


def draw_senegal_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    Au bord du lac Rose, un champion de lutte sénégalaise s'échauffe avec un baobab entier, l'arbre
    national. La légende raconte justement que le baobab a été arraché puis replanté à l'envers, les
    racines en l'air. Amulettes de cuir au cou et aux bras, comme avant chaque combat, et tambour sabar
    pour l'encourager ; un car rapide de Dakar s'est arrêté, moutons sur le toit, pour voir ça.
    Buttes de sel au bord de l'eau ; frise de pagne tissé.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (39.0, 13.0)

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

    # 1.2 -- Le lac Rose -------------------------------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 60),
            degrade(0, 0, 0, 54, "#0E86C2", "#4EBCD6", "#BEE8DA", "#FFF2CE"),
        )
        x, y = SOLEIL
        rayons(x, y, 26, 130, "#FFFBE2", 70)
        halo(x, y, 24, 22, "#FFF6C2", 240)
        ovale(x, y, 5.6, 5.6, "#FFFDE8")
        alea = random.Random(1960)
        for cx, cy, l, h in (
            (12.0, 34.0, 9.0, 3.0),
            (60.0, 46.0, 8.0, 2.4),
            (96.0, 47.0, 8.0, 2.8),
        ):
            nuage(cx, cy, l, h, "#FFFFFF", "#FFF2DE", "#9ECEDC", alea, 24)

    def lac():
        """Une algue microscopique rosit l'eau, bien plus salée que la mer."""
        alea = random.Random(35)
        remplir(
            trace(
                (-1, 53.6),
                (14, 50.0, 30, 52.4),
                (48, 50.2, 66, 52.6),
                (84, 50.4, 101, 52.4),
                (101, 57),
                (-1, 57),
            ),
            degrade(0, 50, 0, 57, "#FFE6B2", "#E2B27E"),
        )
        for _ in range(30):
            x = alea.uniform(-1, 101)
            feuillu(
                x,
                54.0 + alea.uniform(-0.5, 0.6),
                alea.uniform(1.0, 2.2),
                alea.uniform(0.7, 1.3),
                "#3E7E52",
                "#6EA856",
                "#C2D67E",
                alea,
                0.6,
            )
        remplir(
            rect(-1, 55.0, 102, 22),
            degrade(0, 55, 0, 76, "#FFC2CE", "#F78EB2", "#EE6E9E", "#F7A2AE"),
        )
        vagues(55.6, 75, ("#FFFFFF", "#FFDCE6", "#D24E86"), alea, 230)
        reflets(39, 55.4, 74, ("#FFFFFF", "#FFF2E2"), alea, 60, 1.6)
        for x, y, e in ((44.0, 58.6, 0.62), (70.0, 59.6, 0.72)):  # pirogues à sel
            remplir(
                trace(
                    (x - 7 * e, y - 1.6 * e),
                    (x, y + 0.6 * e, x + 7 * e, y - 1.6 * e),
                    (x + 4 * e, y + 1.8 * e),
                    (x - 4 * e, y + 1.8 * e),
                ),
                "#5E3246",
            )
            remplir(
                trace(
                    (x - 4 * e, y - 0.5 * e), (x, y - 3.6 * e, x + 3.4 * e, y - 0.5 * e)
                ),
                "#FFFFFF",
            )
            passant(
                x + 5 * e, y - 0.6 * e, e, "#FFD23E", "#2E6EA8", "#5E342C", "#E2464E"
            )

    def rive():
        """Sable, buttes de sel et trou laissé par le baobab."""
        alea = random.Random(21)
        sable = trace(
            (-1, 73.0), (20, 71.4, 40, 74.0), (66, 76.6, 101, 72.4), (101, 95), (-1, 95)
        )
        remplir(sable, degrade(0, 71, 0, 93, "#FFE2A6", "#F6BE76", "#D28E56"))
        for x, y, l, h in (
            (56.4, 76.0, 5.4, 6.4),
            (66.0, 76.6, 6.6, 8.2),
            (94.6, 75.0, 7.0, 8.6),
        ):
            butte = trace(
                (x - l, y),
                (x - 0.4 * l, y - 0.8 * h, x, y - h),
                (x + 0.4 * l, y - 0.8 * h, x + l, y),
                (x, y + 1.0, x - l, y),
            )
            remplir(butte, degrade(x - l, 0, x + l, 0, "#FFFFFF", "#FFF6FA", "#D2B2D6"))
            with decoupe(butte):
                for _ in range(nombre(26)):
                    ovale(
                        x + alea.uniform(-l, l),
                        y - alea.uniform(0, h),
                        0.26,
                        0.18,
                        rgba(alea.choice(("#FFFFFF", "#BE9ECA")), 170),
                    )
        with decoupe(sable):
            for _ in range(nombre(160)):
                ovale(
                    alea.uniform(0, 100),
                    alea.uniform(75, 93),
                    0.26,
                    0.15,
                    rgba(alea.choice(("#A85E3A", "#FFF6DA")), 150),
                )
        # Le trou, encore tout frais
        ovale(14.0, 85.4, 12.4, 3.9, "#B26E42")
        for k in range(17):
            a = math.radians(k * 360 / 17)
            rx, ry = alea.uniform(1.3, 2.4), alea.uniform(0.9, 1.5)
            ovale(
                14.0 + 11.2 * math.cos(a),
                85.2 + 3.2 * math.sin(a),
                rx,
                ry,
                alea.choice(("#C27E4A", "#A86238", "#8E4E32")),
            )
        ovale(14.0, 85.4, 9.4, 2.5, degrade(0, 83, 0, 88, "#3E1E22", "#7E4430"))

    # 1.3 -- Le car rapide -----------------------------------------------------

    def mouton(x, y, e, sens):
        """Mouton blanc du Sahel, oreilles tombantes, ébahi."""
        with repere(x, y, e, 0, sens):
            for px in (-2.6, -1.6, 1.4, 2.4):
                ligne(px, -2.6, px, 0, "#6E5E6E", 0.8)
            ovale(0, -4.4, 4.4, 2.9, degrade(0, -7, 0, -2, "#FFFFFF", "#DCD2E2"))
            for k in range(9):
                a = math.radians(180 + 22 * k)
                ovale(3.6 * math.cos(a), -4.4 + 2.2 * math.sin(a), 1.2, 1.1, "#FFFFFF")
            remplir(ruban([(3.0, -5.0), (4.4, -8.4)], (1.7, 1.3)), "#FFFFFF")
            with repere(4.9, -9.4, 1, -34):
                ovale(0.9, 0, 2.5, 1.5, "#F2E6EA")
                ovale(3.0, 0.2, 0.7, 0.9, "#C28E9E")
                ovale(0.6, -0.7, 0.72, 0.78, "#FFFFFF")
                ovale(0.8, -0.8, 0.38, 0.42, "#1E1220")
            remplir(
                trace((3.8, -9.6), (1.2, -9.4, 0.8, -6.6), (2.8, -6.8, 4.4, -8.6)),
                "#D2C2D2",
            )
            courbe(3.8, -10.4, 2.0, -12.6, 0.8, -10.4, "#8E6E5E", 0.75)

    def visage(x, y, r, peau, foulard):
        """Passager à la fenêtre, le nez en l'air."""
        ovale(x, y, r, 1.12 * r, peau)
        remplir(
            trace(
                (x - 1.08 * r, y - 0.1 * r),
                (x - 1.1 * r, y - 1.6 * r, x, y - 1.6 * r),
                (x + 1.1 * r, y - 1.6 * r, x + 1.08 * r, y - 0.1 * r),
                (x, y - 1.0 * r, x - 1.08 * r, y - 0.1 * r),
            ),
            foulard,
        )
        for s in (-1, 1):
            ovale(
                x + 0.42 * r * s + 0.1 * r, y - 0.02 * r, 0.3 * r, 0.34 * r, "#FFFFFF"
            )
            ovale(
                x + 0.42 * r * s + 0.2 * r, y - 0.14 * r, 0.16 * r, 0.18 * r, "#1E1220"
            )
        ovale(x + 0.12 * r, y + 0.62 * r, 0.24 * r, 0.3 * r, "#5E1626")

    def car_rapide():
        """Jaune et bleu, couvert de peintures ; origine sous la roue arrière."""
        ovale(12, 0.6, 19, 1.6, rgba("#7E3E3E", 120))
        for x, s in ((8.0, 1), (17.0, 1)):
            mouton(x, -19.4, 0.92, s)
        ligne(-3.0, -20.6, 21.0, -20.6, "#8E4E3E", 0.5)
        for k in range(9):
            ligne(-3.0 + 3 * k, -20.6, -3.0 + 3 * k, -18.8, "#8E4E3E", 0.4)
        caisse = trace(
            (-4.4, -2.4),
            (-4.4, -17.6),
            (-4.4, -19.2, -2.6, -19.2),
            (20.4, -19.2),
            (22.6, -19.0, 23.6, -16.8),
            (25.2, -11.4),
            (28.0, -10.4, 28.4, -8.0),
            (28.6, -2.4),
        )
        remplir(caisse, "#FFC82E")
        with decoupe(caisse):
            remplir(rect(-5, -20, 36, 2.4), "#FFFFFF")
            remplir(
                rect(-5, -8.4, 36, 8), degrade(0, -8.4, 0, -2, "#1E6EC2", "#0E4A9A")
            )
            for y, c in ((-9.6, "#E2363E"), (-8.7, "#FFFFFF")):
                remplir(rect(-5, y, 36, 0.8), c)
            for k in range(5):  # rosaces peintes à la main
                corolle(-1.6 + 6.4 * k, -5.2, 1.9, 8, 10, "#FFD23E", "#FFFFFF", 0.36)
                ovale(-1.6 + 6.4 * k, -5.2, 0.6, 0.6, "#E2363E")
                if k < 4:
                    remplir(
                        trace(
                            (1.6 + 6.4 * k, -6.7),
                            (2.4 + 6.4 * k, -5.2),
                            (1.6 + 6.4 * k, -3.7),
                            (0.8 + 6.4 * k, -5.2),
                        ),
                        "#FFFFFF",
                    )
            remplir(rect(-5, -3.0, 36, 1.0), "#E2363E")
            for k in range(12):
                ovale(-4 + 3 * k, -10.6, 0.42, 0.42, "#E2363E")
        for k, (peau, foulard) in enumerate(
            (("#6E3E30", "#E2464E"), ("#8A5240", "#2EA86E"), ("#5E342C", "#FFFFFF"))
        ):
            x = -2.6 + 7.0 * k
            vitre = rect(x, -17.0, 5.8, 5.6)
            remplir(vitre, "#2E4E72")
            with decoupe(vitre):
                visage(x + 2.9, -12.8, 2.3, peau, foulard)
                remplir(
                    trace(
                        (x + 0.4, -17), (x + 1.4, -17), (x - 0.4, -11), (x - 1.4, -11)
                    ),
                    rgba("#FFFFFF", 90),
                )
            trait(vitre, "#FFFFFF", 0.5)
        pare_brise = trace((18.6, -17.0), (21.6, -17.0), (23.6, -11.4), (18.6, -11.4))
        remplir(pare_brise, "#A2DCEA")
        with decoupe(pare_brise):
            visage(20.4, -12.8, 2.0, "#6E3E30", "#FFFFFF")
        trait(pare_brise, "#FFFFFF", 0.5)
        ovale(27.4, -7.0, 0.9, 1.3, "#FFF6C2")
        for x in (1.6, 21.6):
            remplir(
                trace(
                    (x - 4.0, -1.6),
                    (x - 3.6, -6.0, x, -6.0),
                    (x + 3.6, -6.0, x + 4.0, -1.6),
                ),
                "#1E1A32",
            )
            ovale(x, -2.0, 3.0, 3.0, "#2A2230")
            ovale(x, -2.0, 1.7, 1.7, "#E2DCE6")
            ovale(x, -2.0, 0.8, 0.8, "#E2363E")

    # 1.4 -- Le baobab ---------------------------------------------------------

    def baobab():
        """Dressé sur sa base, racines comprises, d'une seule silhouette ; origine au collet."""
        clair, moyen, sombre = "#FFDEC2", "#C89A8A", "#7A4E62"
        alea = random.Random(1444)
        racines = (
            ((-5.0, -6), (-8.4, 1), (-12.0, 5.4), (-14.0, 10.6)),
            ((-2.6, -6), (-4.2, 3), (-7.0, 8.4), (-6.4, 13.4)),
            ((0.2, -6), (0.4, 4), (-0.8, 10), (1.0, 15.0)),
            ((3.0, -6), (4.6, 3), (7.4, 8.2), (7.0, 13.2)),
            ((5.4, -6), (8.8, 1), (12.4, 4.8), (14.4, 9.6)),
        )
        maitresses = (
            ((-5.6, -21), (-8.4, -28), (-13.4, -33.0), (-18.0, -40.0)),
            ((-2.8, -21), (-4.8, -32), (-8.4, -40), (-10.4, -49.0)),
            ((0.2, -21), (0.6, -32), (2.0, -42), (0.6, -52.0)),
            ((3.0, -21), (5.6, -32), (9.6, -39), (11.4, -48.0)),
            ((5.6, -21), (9.0, -27), (14.4, -32), (18.6, -39.0)),
        )
        bois, axes = QPainterPath(), []
        bois.setFillRule(Qt.FillRule.WindingFill)
        bois.addPath(
            ruban(
                lisser([(0, 1), (0, -8), (0, -16), (0, -24), (0, -31)], 8),
                (7.4, 9.6, 10.0, 9.0, 6.4),
            )
        )
        for lot, largeurs in (
            (racines, (3.4, 2.4, 1.0, 0.16)),
            (maitresses, (3.6, 3.0, 1.5, 0.5)),
        ):
            for pts in lot:
                axe = lisser(pts, 9)
                axes.append((axe, largeurs))
                bois.addPath(ruban(axe, largeurs))
                for x, y in pts[2:3]:  # une fourche par branche
                    for d in (-1, 1):
                        s = 1 if lot is racines else -1
                        bois.addPath(
                            ruban(
                                lisser(
                                    [
                                        (x, y),
                                        (x + 1.8 * d, y + 2.0 * s),
                                        (x + 3.6 * d, y + 5.6 * s),
                                    ],
                                    6,
                                ),
                                (0.7, 0.5, 0.14),
                            )
                        )
        remplir(
            bois,
            degrade(
                -12,
                0,
                12,
                0,
                clair,
                mix(clair, moyen, 0.7),
                moyen,
                mix(moyen, sombre, 0.5),
                sombre,
            ),
        )
        with decoupe(bois):
            for (
                axe,
                largeurs,
            ) in axes:  # chaque branche garde son arrondi jusque dans le tronc
                remplir(ruban(axe[11:], largeurs, 0.45, 1.0), rgba(sombre, 80))
                remplir(ruban(axe[11:], largeurs, -1.0, -0.6), rgba(clair, 120))
            for k in range(9):
                x = -7.4 + 1.85 * k
                courbe(
                    1.0 * x,
                    1,
                    1.3 * x + alea.uniform(-0.5, 0.5),
                    -13,
                    0.9 * x,
                    -29,
                    rgba(sombre, 95),
                    0.34,
                )

    def feuillage(vers):
        """Houppier par touffes, dans le repère du dessin, avec ses fruits pendants."""
        alea = random.Random(2)
        touffes = (
            (-20.4, -40.6, 4.4),
            (-15.0, -39.4, 3.8),
            (-16.6, -45.6, 4.4),
            (-10.4, -44.4, 4.0),
            (-11.4, -51.0, 4.8),
            (-5.0, -48.6, 4.4),
            (-4.6, -54.4, 4.6),
            (1.0, -50.6, 4.6),
            (3.0, -56.0, 4.6),
            (6.6, -48.8, 4.2),
            (9.6, -53.6, 4.6),
            (12.4, -46.0, 4.4),
            (16.4, -49.0, 4.2),
            (16.0, -41.0, 3.8),
            (21.0, -41.4, 4.2),
        )
        boules = [(*vers(u, v), r) for u, v, r in touffes]
        frondaison(
            boules, ("#1E5E46", "#2E7E4A", "#5EA84E", "#A2CE5E", "#E2EE96"), alea, 1.1
        )
        for u, v, l in (
            (14.6, -37.6, 4.6),
            (19.4, -40.0, 4.0),
            (19.6, -45.4, 3.6),
        ):  # pains de singe
            x, y = vers(u, v)
            ligne(x, y, x, y + l, "#5E3E3E", 0.36)
            ovale(
                x,
                y + l + 2.0,
                1.35,
                2.3,
                degrade(x - 1.4, 0, x + 1.4, 0, "#D2BE7E", "#A8925E", "#6E5E46"),
            )

    def calao(x, y):
        """Calao à bec rouge, accroché au tronc et très contrarié."""
        with repere(x, y, 1.0, -7):
            plume(-2.0, -2.6, 158, 9.4, 1.3, "#2E2432")
            plume(-2.0, -2.2, 164, 8.8, 0.7, "#FFFFFF")
            corps = trace(
                (-3.4, -2.0),
                (-3.4, -6.8, 0.4, -8.6),
                (1.6, -11.2),
                (4.6, -11.0),
                (4.2, -6.6, 2.6, -3.4),
                (0.8, 0.2, -3.4, -2.0),
            )
            remplir(corps, degrade(-3, 0, 4, 0, "#C2B6C2", "#FFFFFF"))
            ovale(2.8, -11.4, 2.7, 2.5, "#FFFFFF")
            remplir(
                trace((0.4, -12.0), (1.4, -14.6, 4.4, -13.6), (2.8, -13.0, 0.4, -12.0)),
                "#3E3242",
            )
            for pts in (
                [(4.2, -13.0), (9.0, -14.6), (12.4, -11.4)],
                [(4.4, -10.6), (8.0, -9.8), (10.4, -6.8)],
            ):
                remplir(ruban(lisser(pts, 8), (1.25, 0.95, 0.1)), "#E2363E")
            remplir(trace((4.2, -12.0), (7.6, -12.0), (4.4, -10.8)), "#7E1626")
            ovale(3.2, -11.9, 1.15, 1.2, "#FFE27E")
            ovale(3.4, -11.9, 0.62, 0.68, "#1E1220")
            courbe(2.0, -13.6, 3.4, -13.4, 4.6, -12.6, "#1E1220", 0.5)
            aile = trace(
                (-3.6, -5.4),
                (-6.0, -10.6, -10.4, -13.0),
                (-10.0, -8.4, -6.2, -4.0),
                (-3.0, -2.0, 0.6, -4.0),
                (0.4, -7.0, -3.6, -5.4),
            )
            remplir(aile, "#2E2432")
            for a, b in ((-8.0, -9.8), (-6.2, -7.4), (-4.0, -5.0), (-1.8, -4.6)):
                ovale(a, b, 0.62, 0.62, "#FFFFFF")
            for px in (-1.0, 0.8):
                ligne(px, -1.4, px + 0.2, 0.6, "#5E4E5E", 0.6)

    # 1.5 -- Le champion -------------------------------------------------------

    def membre(points, largeurs, couleur):
        """Bras ou jambe, articulation arrondie."""
        p = ruban(lisser(points, 8), largeurs)
        p.addEllipse(QPointF(*points[0]), largeurs[0], largeurs[0])
        p.setFillRule(Qt.FillRule.WindingFill)
        remplir(p, couleur)

    def grigri(x, y, e=1.0, angle=0.0):
        """Amulette de cuir cousue."""
        with repere(x, y, e, angle):
            remplir(rect(-1.1, -1.1, 2.2, 2.2), "#B2362E")
            trait(rect(-1.1, -1.1, 2.2, 2.2), "#5E1A22", 0.36)
            ovale(0, 0, 0.42, 0.42, "#FFF2D2")

    def lutteur():
        """Colosse bien campé ; origine entre les pieds."""
        peau, ombre, clair = "#7A4634", "#4A2630", "#B67656"
        ovale(0, 0.8, 18, 2.4, rgba("#7E3E3E", 130))
        for s, c in (
            (-1, degrade(-15, 0, -3, 0, clair, peau, ombre)),
            (1, degrade(3, 0, 15, 0, ombre, peau, peau)),
        ):
            membre(
                [(5.0 * s, -20), (9.6 * s, -11.4), (9.4 * s, -1.6)], (5.6, 4.3, 2.7), c
            )
            ovale(10.6 * s, -0.4, 4.0, 1.7, peau if s > 0 else clair)
            for k in range(3):
                ovale(
                    (11.6 + 1.0 * k) * s,
                    0.4 - 0.35 * k,
                    0.8,
                    0.7,
                    mix(peau, clair, 0.3 if s > 0 else 0.8),
                )
            courbe(7.2 * s, -9.4, 9.8 * s, -8.0, 12.2 * s, -9.8, rgba(ombre, 170), 0.5)
            ligne(6.0 * s, -5.0, 12.6 * s, -5.0, "#E2363E", 1.0)
            grigri(9.4 * s, -4.8, 0.9)
        # Torse
        torse = trace(
            (-8.2, -21),
            (-9.2, -28.0, -13.0, -36.0),
            (-13.8, -41.6, -7.4, -42.4),
            (0, -43.4),
            (7.4, -42.4),
            (13.8, -41.6, 13.0, -36.0),
            (9.2, -28.0, 8.2, -21),
            (0, -18, -8.2, -21),
        )
        remplir(torse, degrade(-13, 0, 13, 0, clair, peau, peau, ombre))
        for s in (-1, 1):
            courbe(
                0.4 * s, -33.0, 5.6 * s, -30.2, 10.4 * s, -35.0, rgba(ombre, 200), 0.62
            )
            ovale(6.6 * s, -33.4, 0.7, 0.55, ombre)
            courbe(
                1.0 * s, -40.6, 5.0 * s, -41.6, 8.8 * s, -40.6, rgba(ombre, 130), 0.5
            )
            for y in (-29.0, -26.2):
                courbe(
                    0.7 * s,
                    y,
                    2.6 * s,
                    y + 1.0,
                    4.4 * s,
                    y - 0.2,
                    rgba(ombre, 150),
                    0.45,
                )
        ligne(0, -33.6, 0, -24.4, rgba(ombre, 170), 0.5)
        # Pagne noué
        pagne = trace(
            (-9.0, -24.0),
            (0, -21.6, 9.0, -24.0),
            (11.4, -17.6),
            (8.6, -13.8, 3.4, -13.2),
            (4.2, -7.4),
            (0, -6.0, -4.2, -7.4),
            (-3.4, -13.2),
            (-8.6, -13.8, -11.4, -17.6),
        )
        remplir(pagne, "#1E8E5E")
        with decoupe(pagne):
            for k in range(-4, 5):
                remplir(
                    trace(
                        (3.0 * k - 0.9, -26),
                        (3.0 * k + 0.5, -26),
                        (3.6 * k + 0.6, -4),
                        (3.6 * k - 1.0, -4),
                    ),
                    "#FFD23E" if k % 2 else "#E2363E",
                )
            for k in range(5):
                ligne(
                    -12, -20.4 + 3.4 * k, 12, -20.4 + 3.4 * k, rgba("#FFFFFF", 120), 0.4
                )
            painter.fillRect(QRectF(3.6, -26, 9, 22), rgba("#2E1A4E", 60))
        remplir(
            ruban(lisser([(-9.2, -24.2), (0, -21.8), (9.2, -24.2)], 8), (1.4, 1.4)),
            "#FFFFFF",
        )
        for k in range(6):
            grigri(-6.8 + 2.72 * k, -22.4 - 0.05 * (k - 2.5) ** 2 * 2, 0.8)
        # Cordons croisés
        for s in (-1, 1):
            courbe(9.4 * s, -41.0, 1.0 * s, -33.0, -8.6 * s, -27.0, "#5E1A22", 0.8)
        for x, y, a in (
            (5.4, -37.6, -40),
            (-5.4, -37.6, 40),
            (0.0, -33.6, 45),
            (5.0, -29.4, 34),
            (-5.0, -29.4, -34),
        ):
            grigri(x, y, 1.0, a)
        tete_de_champion()

    def tete_de_champion():
        peau, ombre, clair = "#7A4634", "#4A2630", "#B67656"
        remplir(
            trace(
                (-4.6, -41.4),
                (-4.0, -45.6),
                (4.0, -45.6),
                (4.6, -41.4),
                (0, -39.6, -4.6, -41.4),
            ),
            ombre,
        )
        with repere(0, -48.4, 1):
            for s in (-1, 1):
                ovale(5.9 * s, 0.4, 1.2, 1.7, peau)
            ovale(0, 0, 6.0, 6.5, degrade(-6, 0, 6, 0, clair, peau, peau, ombre))
            remplir(
                trace(
                    (-5.7, -1.6),
                    (-6.2, -7.4, 0, -7.4),
                    (6.2, -7.4, 5.7, -1.6),
                    (4.4, -4.6, 0, -4.6),
                    (-4.4, -4.6, -5.7, -1.6),
                ),
                "#241620",
            )
            remplir(
                trace(
                    (-5.8, -2.8),
                    (0, -6.2, 5.8, -2.8),
                    (5.9, -4.4),
                    (0, -7.8, -5.9, -4.4),
                ),
                "#FFFFFF",
            )
            for k in range(5):
                ovale(
                    -4.2 + 2.1 * k,
                    -4.6 - 0.9 * (1 - abs(k - 2) / 2),
                    0.55,
                    0.55,
                    "#E2363E",
                )
            for s in (-1, 1):
                ovale(2.4 * s, -0.4, 1.35, 1.5, "#FFFFFF")
                ovale(2.4 * s, -0.7, 0.86, 0.98, "#1E1220")
                ovale(2.4 * s - 0.3, -1.1, 0.28, 0.3, "#FFFFFF")
                ovale(4.0 * s, 1.7, 1.2, 0.8, rgba("#D2705E", 90))
                trait(
                    trace((1.0 * s, -2.7), (2.6 * s, -3.6, 4.2 * s, -2.5), ferme=False),
                    "#1E1220",
                    0.62,
                )
            courbe(-1.4, 1.5, 0, 2.3, 1.4, 1.5, ombre, 0.7)
            bouche = trace(
                (-3.5, 2.6),
                (0, 3.4, 3.5, 2.6),
                (3.0, 5.2, 0, 5.3),
                (-3.0, 5.2, -3.5, 2.6),
            )
            remplir(bouche, "#FFFFFF")
            trait(bouche, ombre, 0.4)
            trait(
                trace((-3.2, 3.9), (0, 4.5, 3.2, 3.9), ferme=False),
                rgba("#8E6E7E", 200),
                0.28,
            )
            for x, y in ((-7.6, -4.4), (7.8, -3.2)):  # sueur
                remplir(
                    trace(
                        (x, y - 1.5),
                        (x + 1.1, y + 0.6, x, y + 0.8),
                        (x - 1.1, y + 0.6, x, y - 1.5),
                    ),
                    "#BEEEFA",
                )

    def bras():
        """Coudes ouverts, paumes sous le tronc."""
        peau, ombre, clair = "#7A4634", "#4A2630", "#B67656"
        for s, c in (
            (-1, degrade(-19, 0, -7, 0, clair, peau)),
            (1, degrade(7, 0, 19, 0, peau, peau, ombre)),
        ):
            membre(
                [(10.0 * s, -38.4), (16.4 * s, -45.4), (12.6 * s, -56.4)],
                (4.6, 3.9, 2.6),
                c,
            )
            courbe(
                12.0 * s,
                -43.4,
                14.0 * s,
                -45.6,
                13.6 * s,
                -48.6,
                rgba(ombre, 150),
                0.45,
            )
            ligne(11.8 * s, -44.8, 17.4 * s, -40.6, "#E2363E", 1.1)
            grigri(14.6 * s, -42.8, 0.95, 36 * s)
            main = peau if s > 0 else clair
            ovale(12.4 * s, -57.6, 3.4, 2.2, main)
            for k in range(4):
                ligne(
                    (10.4 + 1.5 * k) * s, -57.8, (10.2 + 1.6 * k) * s, -61.0, main, 1.25
                )
            ligne(9.8 * s, -57.0, 7.8 * s, -58.4, main, 1.3)

    # 1.6 -- La joueuse de sabar -----------------------------------------------

    def sabar():
        """Tambour à chevilles, rubans blancs."""
        fut = trace(
            (-4.6, 0),
            (-3.0, -7.0, -4.8, -15.0),
            (4.8, -15.0),
            (3.0, -7.0, 4.6, 0),
            (0, 1.4, -4.6, 0),
        )
        remplir(fut, degrade(-5, 0, 5, 0, "#E2464E", "#B21E32", "#6E0E2A"))
        with decoupe(fut):
            for y in (-12.0, -8.0, -4.0):
                remplir(rect(-6, y, 12, 1.5), "#FFF2E2")
                for k in range(5):
                    remplir(
                        trace(
                            (-4.4 + 2.2 * k, y + 0.1),
                            (-3.6 + 2.2 * k, y + 0.75),
                            (-4.4 + 2.2 * k, y + 1.4),
                            (-5.2 + 2.2 * k, y + 0.75),
                        ),
                        "#B21E32",
                    )
        for x in (-3.4, 0.0, 3.4):
            courbe(x, -14.4, x + 0.8, -9.0, x - 0.3, -4.6, "#FFFFFF", 0.7)
            ligne(x, -13.0, 1.3 * x, -14.8, "#D2A26E", 1.0)
        ovale(0, -15.2, 5.0, 1.5, "#8E5A42")
        ovale(0, -15.6, 4.7, 1.3, "#FFF0D2")

    def joueuse():
        """Grand boubou jaune et foulard noué ; origine aux pieds."""
        peau, ombre, clair = "#6E3E30", "#45242C", "#A2664C"
        ovale(0, 0.4, 9.6, 1.5, rgba("#7E3E3E", 120))
        boubou = trace(
            (-3.6, -31.4),
            (-7.6, -30.4, -8.6, -22.0),
            (-9.8, -8.0, -10.0, -0.6),
            (0, 1.6, 10.0, -0.6),
            (9.8, -8.0, 8.6, -22.0),
            (7.6, -30.4, 3.6, -31.4),
            (0, -29.6, -3.6, -31.4),
        )
        remplir(boubou, degrade(-10, 0, 10, 0, "#FFE27E", "#FFC22E", "#E28A1E"))
        with decoupe(boubou):
            for x, y in (
                (-5.6, -22),
                (0.4, -18.6),
                (6.0, -23),
                (-6.8, -12.0),
                (5.6, -12.6),
                (-1.0, -8.4),
                (-7.0, -3.4),
                (7.4, -4.0),
                (1.8, -26.0),
            ):
                corolle(x, y, 2.4, 6, 12, "#1E6EC2", "#FFFFFF", 0.42)
                ovale(x, y, 0.7, 0.7, "#E2363E")
            for x in (-4.0, 3.6):
                courbe(0.5 * x, -20, x, -10, 1.2 * x, 1, rgba("#A84E1E", 90), 0.6)
            remplir(rect(-11, -1.6, 22, 1.2), "#1E6EC2")
        remplir(ruban([(0, -29.0), (0, -33.4)], (1.9, 1.7)), ombre)
        for k in range(7):
            t = -1 + k / 3
            ovale(
                3.2 * t,
                -28.8 - 1.4 * t * t,
                0.62,
                0.62,
                "#E2363E" if k % 2 else "#FFFFFF",
            )
        # Tête
        ovale(0, -37.4, 4.5, 5.0, degrade(-5, 0, 5, 0, clair, peau, ombre))
        foulard = trace(
            (-4.9, -38.4),
            (-6.0, -44.0, -2.0, -45.0),
            (-5.0, -48.6, -1.0, -49.6),
            (0.4, -47.6, 1.2, -46.6),
            (4.0, -50.0, 6.2, -47.0),
            (5.6, -45.4, 4.2, -44.6),
            (5.8, -42.4, 4.9, -38.4),
            (0, -42.6, -4.9, -38.4),
        )
        remplir(foulard, degrade(-5, -48, 5, -38, "#3E9EE2", "#1E6EC2", "#0E3E86"))
        courbe(-4.8, -40.6, 0, -44.0, 4.8, -40.6, "#FFD23E", 0.7)
        courbe(-1.6, -45.0, 0.6, -46.0, 3.6, -45.0, rgba("#FFFFFF", 150), 0.5)
        for s in (-1, 1):
            ovale(1.8 * s - 0.2, -37.6, 0.95, 1.0, "#FFFFFF")
            ovale(1.8 * s - 0.6, -37.8, 0.55, 0.65, "#1E1220")
            courbe(
                1.8 * s - 1.2,
                -39.2,
                1.8 * s - 0.2,
                -40.0,
                1.8 * s + 0.9,
                -39.2,
                "#1E1220",
                0.4,
            )
            ovale(4.6 * s, -35.0, 0.6, 1.1, "#FFD23E")
        courbe(-0.8, -35.9, -0.1, -35.4, 0.6, -35.9, ombre, 0.45)
        remplir(
            trace(
                (-2.4, -34.9),
                (0, -34.2, 2.2, -34.9),
                (1.4, -32.6, -0.1, -32.6),
                (-1.6, -32.6, -2.4, -34.9),
            ),
            "#7E1626",
        )
        remplir(
            trace(
                (-2.2, -34.85),
                (0, -34.2, 2.0, -34.85),
                (1.4, -33.8, -0.1, -33.7),
                (-1.6, -33.8, -2.2, -34.85),
            ),
            "#FFFFFF",
        )

    def bras_de_joueuse():
        peau, clair = "#6E3E30", "#A2664C"
        # Main levée avec la baguette
        membre([(9.4, -28.8), (11.4, -31.4), (9.0, -38.6)], (2.0, 1.6, 1.1), peau)
        remplir(
            trace(
                (4.0, -31.3),
                (10.4, -34.6, 12.8, -31.6),
                (12.4, -25.6, 7.2, -21.6),
                (5.6, -26.0, 4.0, -31.3),
            ),
            degrade(4, 0, 13, 0, "#FFC22E", "#E28A1E"),
        )
        ligne(8.6, -37.6, 12.0, -48.4, "#F2D2A2", 0.95)
        ovale(9.0, -39.0, 1.6, 1.5, peau)
        # Main à plat sur la peau du tambour
        membre([(-9.0, -25.6), (-10.8, -22.0), (-11.6, -17.4)], (2.0, 1.6, 1.1), peau)
        remplir(
            trace(
                (-4.0, -31.3),
                (-10.0, -30.0, -12.4, -21.6),
                (-10.4, -19.4, -7.4, -20.6),
                (-5.4, -25.0, -4.0, -31.3),
            ),
            degrade(-13, 0, -4, 0, "#FFE27E", "#FFC22E"),
        )
        ovale(-12.0, -16.8, 2.2, 1.1, clair)

    # 1.7 -- Frise et drapeau --------------------------------------------------

    def frise():
        """Pagne tissé : losanges et damiers indigo."""
        remplir(rect(-1, 92.9, 102, 8), "#1E2E72")
        c = 100 / 9
        for k in range(10):
            x = c * k
            for r, coul in (
                (3.3, "#FFFFFF"),
                (2.6, "#E2662E"),
                (1.8, "#FFD23E"),
                (1.0, "#1E2E72"),
            ):
                remplir(
                    trace(
                        (x - 1.15 * r, 96.5),
                        (x, 96.5 - r),
                        (x + 1.15 * r, 96.5),
                        (x, 96.5 + r),
                    ),
                    coul,
                )
            m = x + c / 2
            for i in range(5):
                for j in range(5):
                    if (i + j) % 2 == 0 and abs(i - 2) + abs(j - 2) < 4:
                        remplir(
                            rect(m - 1.75 + 0.7 * i, 94.75 + 0.7 * j, 0.7, 0.7),
                            "#FFFFFF" if j != 2 else "#2EA86E",
                        )
        ligne(-1, 92.9, 101, 92.9, "#FFD23E", 0.6)

    def drapeau():
        """Vert, or, rouge, étoile verte."""
        l, h = 18.9, 12.6
        with cadre_drapeau(l, h):
            for k, c in enumerate(("#00853F", "#FDEF42", "#E31B23")):
                painter.fillRect(QRectF(k * l / 3, 0, l / 3 + 0.05, h), QColor(c))
            remplir(etoile(l / 2, h / 2 + 0.2, 2.1), "#00853F")

    # 1.8 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        lac()
        rive()
        with repere(3.6, 77.6, 0.92):
            car_rapide()

        angle = math.radians(83)

        def vers(u, v):
            """Du repère de l'arbre à celui du dessin."""
            return 31.4 + u * math.cos(angle) - v * math.sin(
                angle
            ), 27.4 + u * math.sin(angle) + v * math.cos(angle)

        with repere(31.4, 27.4, 1, 83):
            baobab()
        feuillage(vers)
        alea = random.Random(12)
        for _ in range(nombre(34)):  # la terre retombe
            x, y = 24.0 + alea.gauss(0, 5), alea.uniform(32, 84)
            ovale(
                x,
                y,
                alea.uniform(0.3, 0.8),
                alea.uniform(0.25, 0.6),
                alea.choice(("#8E4E32", "#A86238", "#C27E4A")),
            )
        calao(50.6, 18.4)
        with repere(48.0, 90.4, 1.0):
            lutteur()
            bras()
        with repere(86.4, 91.0, 0.94):
            joueuse()
        with repere(74.4, 91.4, 0.98):
            sabar()
        with repere(86.4, 91.0, 0.94):
            bras_de_joueuse()
        assombrir_bords("#5E2E4E", 50)
        frise()
        drapeau()
    finally:
        painter.restore()
