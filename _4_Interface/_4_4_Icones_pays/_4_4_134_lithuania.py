################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.134 – Lituanie                                                           #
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


def draw_lithuania_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    Couchant sur le lac Galvė : le château de Trakai se mire dans l'eau rose, relié
    à la rive par sa passerelle de bois. La tour de Gediminas veille sur sa colline,
    une cigogne blanche rejoint le pré près d'un nid garni, et une jeune fille
    couronnée de rue fait voler une juosta devant une croix sculptée. Des fleurs de
    rue bordent une frise de ceintures tissées.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (56.0, 27.0)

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

    def moellons(contour, zone, l, h, tons, joint, graine, alpha=255):
        """Appareil de pierres irrégulier, limité à un contour."""
        x1, y1, x2, y2 = zone
        alea = random.Random(graine)
        with decoupe(contour):
            remplir(contour, joint)
            y = y1
            while y < y2:
                ht = h * alea.uniform(0.85, 1.15)
                x = x1 - alea.random() * l
                while x < x2:
                    lg = l * alea.uniform(0.6, 1.35)
                    painter.fillRect(
                        QRectF(x + 0.05, y + 0.05, lg - 0.1, ht - 0.1),
                        rgba(alea.choice(tons), alpha),
                    )
                    x += lg
                y += ht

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

    # 1.2 -- Ciel et rives lointaines ------------------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 60),
            degrade(0, 0, 0, 54, "#3A54B8", "#8E86DA", "#F2A8BE", "#FFBE86", "#FFE29A"),
        )
        halo(*SOLEIL, 50, 36, "#FFF0AE", 230)
        rayons(*SOLEIL, 30, 114, "#FFF8D2", 42)
        ovale(*SOLEIL, 5.6, 5.6, "#FFFDEC")
        alea = random.Random(1009)
        for x, y, l, h in ((42, 10, 12, 2.6), (86, 9, 11, 2.6), (12, 26, 10, 2.2)):
            nuage(x, y, l, h, "#FFF2E4", "#FFC2B0", "#8E7ECA", alea, 28)

    def rives():
        alea = random.Random(3)
        for y, c1, c2, h, n in (
            (51.6, "#9E86B4", "#7E6EA8", 2.6, 90),
            (54.0, "#5E7E7E", "#3E5E6E", 3.6, 90),
        ):
            remplir(rect(-1, y, 102, 3), c2)
            for i in range(n):
                x = 102 * i / n + alea.uniform(-0.5, 0.5)
                hh = h * alea.uniform(0.6, 1.3) * (0.75 + 0.35 * math.sin(x * 0.13 + y))
                remplir(
                    trace(
                        (x - 0.75, y + 0.4),
                        (x - 0.4, y - hh * 0.6, x, y - hh),
                        (x + 0.4, y - hh * 0.6, x + 0.75, y + 0.4),
                    ),
                    alea.choice((c1, c2)),
                )

    def lac():
        alea = random.Random(21)
        remplir(
            rect(-1, 56.2, 102, 24),
            degrade(0, 56, 0, 80, "#FFDCA0", "#F2A0AE", "#9E7EC4", "#4E62B4"),
        )
        reflets(SOLEIL[0], 56.6, 79, ("#FFFFF0", "#FFEAAE", "#FFCE8E"), alea, 200, 1.6)
        vagues(57, 79, ("#FFF2DC", "#FFC8BE", "#5E5EB4"), alea, 180)

    # 1.3 -- Tour de Gediminas -------------------------------------------------

    def colline():
        alea = random.Random(1323)
        mont = trace(
            (70, 62),
            (76, 53, 81, 45.4),
            (84, 41.4, 90, 41.2),
            (97, 41.4, 102, 44),
            (102, 64),
            (70, 64),
        )
        remplir(mont, degrade(0, 41, 0, 63, "#B4CC6A", "#6E9E56", "#2E6654"))
        with decoupe(mont):
            for _ in range(nombre(170)):
                x, y = alea.uniform(71, 101), alea.uniform(46, 63)
                r = alea.uniform(0.7, 1.3)
                courbe(
                    x - r,
                    y + 0.5,
                    x,
                    y - r,
                    x + r,
                    y + 0.5,
                    alea.choice(("#3E7E52", "#8EB85E", "#2A5E52", "#D2D67A")),
                    0.55,
                )
            courbe(76, 62, 86, 55, 92, 42, "#F2DCB4", 0.72)

    def tour_gediminas(x, base, e):
        brique = ("#FFB48E", "#DE6E48", "#A83E3E", "#6E2A40")
        with repere(x, base, e):
            remplir(
                trace(
                    (-14, 0.6),
                    (-14, -4.6),
                    (-11.6, -4.2),
                    (-10.8, -5.8),
                    (-8.4, -5.0),
                    (-7.0, -5.4),
                    (-7.0, 0.6),
                ),
                degrade(-14, 0, -7, 0, "#E9C4B4", "#B88E94"),
            )
            remplir(
                trace((-7.4, 0.8), (-6.4, -3.8), (6.4, -3.8), (7.4, 0.8)),
                degrade(-7, 0, 7, 0, "#F2E2D8", "#C4AAB4", "#7E6A8E"),
            )
            for k, (l, y, h) in enumerate(
                ((5.6, -3.6, 5.4), (5.2, -9.0, 5.0), (4.8, -14.0, 4.6))
            ):
                etage = rect(-l, y - h, 2 * l, h)
                remplir(etage, degrade(-l, 0, l, 0, *brique))
                moellons(
                    etage,
                    (-l, y - h, l, y),
                    1.0,
                    0.5,
                    ("#FFC4A0", "#8E3238", "#C85E42"),
                    rgba("#7E2A34", 30),
                    5 + k,
                    90,
                )
                ligne(-l * 0.42, y, -l * 0.42, y - h, rgba("#6E2A40", 110), 0.24)
                ligne(l * 0.46, y, l * 0.46, y - h, rgba("#6E2A40", 130), 0.24)
                for px in (-l * 0.7, 0, l * 0.72):
                    baie = trace(
                        (px - 0.5, y - h * 0.24),
                        (px - 0.5, y - h * 0.6),
                        (px, y - h * 0.84, px + 0.5, y - h * 0.6),
                        (px + 0.5, y - h * 0.24),
                    )
                    trait(baie, "#FFE2C4", 0.42)
                    remplir(baie, "#4E2440")
                remplir(rect(-l - 0.2, y - h - 0.2, 2 * l + 0.4, 0.5), "#FFC4A0")
            for k in range(6):
                remplir(
                    rect(-4.9 + 1.76 * k, -20.0, 1.0, 1.6),
                    degrade(-5, 0, 5, 0, *brique),
                )
            ligne(0, -19, 0, -29, "#F2E9E2", 0.32)
            for k, c in enumerate(("#FDB913", "#006A44", "#C1272D")):
                y = -28.8 + 1.3 * k
                remplir(
                    trace(
                        (0.2, y),
                        (2.6, y - 0.8, 4.2, y),
                        (5.8, y + 0.7, 7.4, y),
                        (7.4, y + 1.3),
                        (5.8, y + 2.0, 4.2, y + 1.3),
                        (2.6, y + 0.5, 0.2, y + 1.3),
                    ),
                    c,
                )

    # 1.4 -- Château de Trakai -------------------------------------------------

    def tour_ronde(x, base, r, h, toit):
        brique = ("#FFB48E", "#DE6E48", "#A83E3E", "#6E2A40")
        remplir(rect(x - r, base - h, 2 * r, h), degrade(x - r, 0, x + r, 0, *brique))
        remplir(
            rect(x - r, base - h * 0.24, 2 * r, h * 0.24),
            degrade(x - r, 0, x + r, 0, "#F2DCCB", "#B89EA4", "#7E6684"),
        )
        remplir(
            rect(x - r * 1.14, base - h - 0.7, 2.28 * r, 1.1),
            degrade(x - r, 0, x + r, 0, *brique),
        )
        for k in range(3):
            px = x - r * 0.5 + r * 0.5 * k
            remplir(rect(px - 0.2, base - h * 0.72, 0.4, 0.95), "#4E2440")
        remplir(
            trace(
                (x - r * 1.34, base - h - 0.5),
                (x, base - h - toit),
                (x + r * 1.34, base - h - 0.5),
            ),
            degrade(x - r, 0, x + r, 0, "#F27E56", "#C24A42", "#7E2A40"),
        )
        ligne(x, base - h - toit, x, base - h - toit - 1.8, "#5E2A3E", 0.2)

    def trakai(x, base, e):
        brique = ("#FFB48E", "#DE6E48", "#A83E3E", "#6E2A40")
        alea = random.Random(1409)
        with repere(x, base, e):
            remplir(
                trace(
                    (-27, 1.4),
                    (-24, -1.6, -16, -1.4),
                    (0, -2.2, 16, -1.4),
                    (24, -1.6, 28, 1.4),
                    (0, 2.6, -27, 1.4),
                ),
                degrade(0, -2, 0, 2, "#A8BE66", "#4E7E56"),
            )
            for _ in range(nombre(26)):
                px = alea.choice((alea.uniform(-25, -18), alea.uniform(18, 26)))
                feuillu(
                    px,
                    -2.6 + alea.uniform(-0.8, 0.8),
                    1.7,
                    1.9,
                    "#2E5E56",
                    "#5E9256",
                    "#D2D67A",
                    alea,
                    0.6,
                )
            # Donjon et ailes du palais
            for x1, x2, h, t in ((-9.6, -3.0, 13.0, 7.2), (5.0, 12.0, 13.0, 7.2)):
                remplir(rect(x1, -h, x2 - x1, h), degrade(x1, 0, x2, 0, *brique))
                remplir(
                    trace(
                        (x1 - 0.6, -h + 0.1),
                        (x1 + 1.0, -h - t),
                        (x2 - 1.0, -h - t),
                        (x2 + 0.6, -h + 0.1),
                    ),
                    degrade(x1, 0, x2, 0, "#F27E56", "#C24A42", "#7E2A40"),
                )
                for k in range(3):
                    for y in (-10.2, -6.0):
                        px = x1 + (x2 - x1) * (0.2 + 0.3 * k)
                        remplir(
                            trace(
                                (px - 0.42, y + 1.3),
                                (px - 0.42, y - 0.4),
                                (px, y - 1.2, px + 0.42, y - 0.4),
                                (px + 0.42, y + 1.3),
                            ),
                            "#FFE29A" if (k + int(-y)) % 2 else "#4E2440",
                        )
                ligne(x1 + 1.0, -h - t, x2 - 1.0, -h - t, "#FFC4A0", 0.24)
            remplir(rect(-3.6, -21.0, 9.2, 21), degrade(-3.6, 0, 5.6, 0, *brique))
            moellons(
                rect(-3.6, -21, 9.2, 21),
                (-3.6, -21, 5.6, 0),
                1.1,
                0.6,
                ("#FFC4A0", "#8E3238", "#C85E42"),
                rgba("#7E2A34", 30),
                3,
                80,
            )
            for k in range(8):
                remplir(
                    rect(-3.9 + 1.24 * k, -22.0, 0.75, 1.2),
                    degrade(-4, 0, 6, 0, *brique),
                )
            remplir(
                trace((-4.4, -20.8), (-1.6, -29.4), (3.6, -29.4), (6.4, -20.8)),
                degrade(-4, 0, 6, 0, "#F27E56", "#C24A42", "#7E2A40"),
            )
            ligne(-1.6, -29.4, 3.6, -29.4, "#FFC4A0", 0.3)
            for px in (-1.6, 3.6):
                ligne(px, -29.4, px, -31.4, "#5E2A3E", 0.22)
            for y in (-17, -12.4):
                for px in (-1.4, 1.0, 3.4):
                    remplir(
                        trace(
                            (px - 0.5, y + 1.6),
                            (px - 0.5, y - 0.4),
                            (px, y - 1.4, px + 0.5, y - 0.4),
                            (px + 0.5, y + 1.6),
                        ),
                        "#4E2440" if px != 1.0 else "#FFE29A",
                    )
            # Enceinte
            remplir(rect(-19, -5.8, 38, 6.2), degrade(-19, 0, 19, 0, *brique))
            remplir(
                rect(-19, -2.0, 38, 2.4),
                degrade(-19, 0, 19, 0, "#F2DCCB", "#B89EA4", "#7E6684"),
            )
            for k in range(24):
                remplir(
                    rect(-18.8 + 1.62 * k, -6.7, 1.0, 1.0),
                    degrade(-19, 0, 19, 0, *brique),
                )
            for k in range(9):
                remplir(rect(-16 + 4.0 * k, -4.8, 0.5, 1.2), "#4E2440")
            remplir(
                trace(
                    (-4.6, 0.6), (-4.6, -8.8), (-1.0, -12.2), (2.6, -8.8), (2.6, 0.6)
                ),
                degrade(-4.6, 0, 2.6, 0, *brique[:3]),
            )
            remplir(
                trace((-2.6, 0.8), (-2.6, -3.0), (-1.0, -5.2, 0.6, -3.0), (0.6, 0.8)),
                "#4E2440",
            )
            for px in (-3.2, -1.0, 1.2):
                remplir(rect(px - 0.3, -8.0, 0.6, 1.4), "#FFE9CC")
            tour_ronde(-19.4, 0.8, 3.2, 10.4, 7.6)
            tour_ronde(19.6, 0.8, 3.2, 10.4, 7.6)
            tour_ronde(-11.4, 0.8, 2.3, 8.2, 5.6)
            tour_ronde(11.8, 0.8, 2.3, 8.2, 5.6)

    def reflet_chateau(x, base):
        alea = random.Random(6)
        for _ in range(nombre(90)):
            px = x + alea.gauss(0, 8.0)
            y = base + alea.uniform(2.0, 11)
            l = alea.uniform(1, 3.4)
            ligne(
                px - l,
                y,
                px + l,
                y,
                rgba(alea.choice(("#C24A42", "#7E2A4E", "#F27E56")), 100),
                0.34,
            )

    def passerelle():
        bois = ("#FFE2B4", "#C8925E", "#6E4240")
        p = [(46.2, 63.6), (47.4, 67.0), (49.8, 71.6), (54, 78)]
        axe = lisser(p, 8)
        for i in range(0, len(axe), 3):
            x, y = axe[i]
            w = 0.9 + 0.115 * (y - 63)
            for s in (-1, 1):
                ligne(x + s * w, y, x + s * w, y + 1.0 + 0.1 * (y - 62), bois[2], 0.36)
        remplir(ruban(axe, (1.6, 2.5, 3.6, 5.4)), degrade(0, 63, 0, 78, *bois[:2]))
        for i in range(len(axe) - 1):
            x, y = axe[i]
            w = 0.8 + 0.115 * (y - 63)
            ligne(x - w, y, x + w, y + 0.1, rgba(bois[2], 170), 0.2)
        for s in (-1, 1):
            rampe = [
                (x + s * (0.85 + 0.118 * (y - 63)), y - 0.9 - 0.12 * (y - 63))
                for x, y in axe
            ]
            trait(trace(*rampe, ferme=False), bois[1], 0.3)
            for (x, y), (rx, ry) in list(zip(axe, rampe))[::2]:
                ligne(rx, y, rx, ry, bois[1], 0.24)

    def barque(x, y, e):
        with repere(x, y, e):
            halo(0, 0.8, 9, 0.9, "#4E3E7E", 170)
            remplir(
                trace(
                    (-7.4, -2.0),
                    (-5.4, 0.7, -3.4, 0.7),
                    (4.0, 0.7),
                    (6.0, 0.6, 7.6, -2.2),
                    (0, -0.7, -7.4, -2.0),
                ),
                degrade(0, -2, 0, 1, "#E2A062", "#8E4A3A"),
            )
            for px, c in ((-2.0, "#E9ECF6"), (2.4, "#D2364E")):
                remplir(
                    trace(
                        (px - 1.1, -0.9),
                        (px - 0.9, -4.0, px, -4.2),
                        (px + 0.9, -4.0, px + 1.1, -0.9),
                    ),
                    c,
                )
                ovale(px, -5.2, 0.85, 1.0, "#F6CFAE")
                remplir(trace((px - 0.9, -5.3), (px, -7.0, px + 0.9, -5.3)), "#6E4A32")
            ligne(-1.4, -2.8, -6.4, 1.4, "#FFE2B4", 0.27)

    # 1.5 -- Pré, nid et croix sculptée ----------------------------------------

    def pre():
        alea = random.Random(16)
        remplir(
            trace(
                (-2, 77.4),
                (14, 73.6, 34, 76.0),
                (52, 78.8, 68, 77.0),
                (88, 74.0, 102, 75.4),
                (102, 96),
                (-2, 96),
            ),
            degrade(0, 74, 0, 95, "#E2DA82", "#A0BE5E", "#4E8E54", "#1E5A4A"),
        )
        herbes(
            400,
            (-1, 78, 101, 94),
            3.0,
            ("#F2EC9A", "#8EB44E", "#2F7E4A", "#FFE9AE"),
            alea,
            0.3,
        )
        for _ in range(nombre(36)):
            ovale(
                alea.uniform(0, 100),
                alea.uniform(79, 93),
                0.32,
                0.27,
                alea.choice(("#FFFFFF", "#5E7EF2", "#F27A8E", "#FFD84E")),
            )

    def nid(x, base, h, e):
        ligne(x, base, x, base - h, "#7E5A4A", 1.1)
        ligne(x + 0.25, base, x + 0.25, base - h, rgba("#FFD9A4", 150), 0.27)
        alea = random.Random(4)
        with repere(x, base - h, e):
            for k in range(3):  # cigogneaux
                px = -2.6 + 2.6 * k
                ovale(px, -3.4, 1.7, 2.0, ("#FFFFFF", "#EFE9F2")[k % 2])
                courbe(px, -4.6, px + 0.2, -6.4, px + 0.4, -7.0, "#FFFFFF", 1.1)
                ovale(px + 0.5, -7.4, 1.1, 1.0, "#FFFFFF")
                s = (-1, 1, 1)[k]
                remplir(
                    trace(
                        (px + 0.5 + s * 0.8, -8.0),
                        (px + 0.5 + s * 3.4, -8.4),
                        (px + 0.5 + s * 0.8, -7.0),
                    ),
                    "#4E3A46",
                )
                ovale(px + 0.5 + s * 0.3, -7.6, 0.26, 0.26, "#1A1420")
            for _ in range(nombre(90)):
                t = alea.uniform(-1, 1)
                px, py = 6.4 * t, -alea.uniform(0, 3.0) * (1 - 0.4 * abs(t))
                l = alea.uniform(1.4, 3.4)
                a = alea.uniform(-0.5, 0.5)
                ligne(
                    px - l * math.cos(a),
                    py - l * math.sin(a) * 0.5,
                    px + l * math.cos(a),
                    py + l * math.sin(a) * 0.5,
                    alea.choice(("#6E4A3E", "#A87E5A", "#D9B07E", "#4E3438")),
                    0.36,
                )

    def croix(x, base, e):
        """Croix-soleil des « kryždirbiai », sculpteurs de croix lituaniens."""
        bois = ("#F2C48E", "#B87E52", "#6E4038")
        with repere(x, base, e):
            ovale(0.6, 0.2, 3.4, 0.6, rgba("#1E4A3E", 150))
            remplir(rect(-0.75, -27, 1.5, 27), degrade(-0.75, 0, 0.75, 0, *bois))
            for y in (-4, -8, -12):
                remplir(
                    trace((-1.3, y), (0, y - 1.3), (1.3, y), (0, y + 1.3)),
                    degrade(-1.3, 0, 1.3, 0, *bois),
                )
            remplir(rect(-5.6, -23.4, 11.2, 1.4), degrade(0, -23.4, 0, -22, *bois))
            for a in range(0, 360, 20):  # rayons du soleil
                with repere(0, -22.7, 1, a + 10):
                    remplir(
                        trace((2.2, -0.36), (4.6 if a % 40 else 3.8, 0), (2.2, 0.36)),
                        "#F2C48E",
                    )
            cercle = QPainterPath()
            cercle.addEllipse(QPointF(0, -22.7), 2.6, 2.6)
            trait(cercle, bois[1], 0.7)
            corolle(0, -22.7, 1.5, 6, 0, "#FFE2A4", "#B87E52", 0.42, 0.3)
            for s in (-1, 1):
                ovale(s * 6.0, -22.7, 1.0, 1.0, bois[1])
                for v in (-1, 1):
                    courbe(
                        s * 5.4,
                        -22.7,
                        s * 4.2,
                        -22.7 + v * 2.2,
                        s * 2.4,
                        -22.7 + v * 3.4,
                        bois[1],
                        0.42,
                    )
            remplir(
                trace((-3.2, -27.0), (0, -30.4), (3.2, -27.0)),
                degrade(-3, 0, 3, 0, "#E2925E", "#7E4038"),
            )
            ligne(0, -30.2, 0, -33.0, "#4E3A4E", 0.3)
            ligne(-1.0, -32.0, 1.0, -32.0, "#4E3A4E", 0.3)

    # 1.6 -- Cigogne blanche ---------------------------------------------------

    def cigogne(x, y, e):
        blanc, ombre, nuit, corail = "#FFFFFF", "#CFC6DE", "#1E1C30", "#F2503E"
        with repere(x, y, e):
            halo(0.6, 0.4, 9, 1.1, "#1E4A3E", 210)
            # Pattes : l'une posée, l'autre levée
            for pts, c in (
                ([(2.2, -19), (3.2, -10.6), (2.4, -0.4)], corail),
                ([(-0.6, -19), (-4.4, -12.6), (-0.2, -8.2)], "#C83A3E"),
            ):
                trait(trace(*pts, ferme=False), c, 0.8)
                ovale(*pts[1], 0.66, 0.62, c)
            for d in (-2.0, -0.4, 1.4):
                courbe(2.4, -0.6, 2.4 + d * 0.5, -0.5, 2.4 + d, 0.3, corail, 0.62)
            for d in (-1.6, -0.6, 0.6):
                courbe(-0.2, -8.2, -0.4 + d * 0.5, -7.4, -0.2 + d, -6.2, "#C83A3E", 0.5)
            corps = trace(
                (-8.6, -26.4),
                (-6.0, -30.2, 0, -28.8),
                (7.0, -27.0, 13.4, -21.8),
                (9.4, -19.0, 3.4, -18.2),
                (-3.4, -17.2, -7.0, -20.6),
                (-9.6, -23.2, -8.6, -26.4),
            )
            remplir(corps, degrade(0, -30, 0, -17, blanc, "#F6F2FA", ombre))
            with decoupe(corps):
                pelage(
                    [(-5, -22), (0, -20.4), (5, -20)],
                    2.0,
                    1.6,
                    1.0,
                    0.5,
                    (blanc, ombre),
                    0.16,
                    3,
                    80,
                )
            # Rémiges noires
            for k in range(9):
                plume(
                    2.4 - 0.5 * k,
                    -23.6 + 0.4 * k,
                    20 + 1.5 * k,
                    14.6 - 0.75 * k,
                    1.05,
                    (nuit, "#3A3654")[k % 2],
                    rgba("#8E86B0", 130),
                )
            for r, (n, l, w) in enumerate(((7, 6.4, 1.25), (6, 4.6, 1.15))):
                for k in range(n):
                    plume(
                        -3.6 + 1.15 * k + 0.4 * r,
                        -26.8 + 0.62 * k - 0.4 * r,
                        28,
                        l,
                        w,
                        (blanc, "#F0EBF6")[(k + r) % 2],
                        rgba("#A89EC4", 130),
                    )
            # Cou, plastron et tête
            cou = trace(
                (-8.4, -26.8),
                (-7.0, -31.4, -8.4, -35.0),
                (-10.4, -38.4, -9.0, -41.0),
                (-7.4, -43.6, -4.8, -42.0),
                (-3.4, -40.6, -4.6, -38.4),
                (-5.6, -36.4, -4.2, -33.4),
                (-2.6, -30.4, -2.4, -27.6),
                (-5, -23.4, -8.4, -26.8),
            )
            remplir(cou, degrade(-10, 0, -2, 0, blanc, "#F6F2FA", ombre))
            for k in range(8):
                plume(
                    -8.0 + 0.7 * k,
                    -28.4 + 0.1 * k,
                    104 - 6 * k,
                    4.6,
                    0.62,
                    (blanc, "#EAE4F2")[k % 2],
                    rgba("#A89EC4", 90),
                )
            bec = trace(
                (-8.6, -42.0),
                (-14.4, -38.6),
                (-19.4, -34.4),
                (-13.8, -36.8),
                (-8.8, -39.2),
            )
            remplir(bec, degrade(0, -42, 0, -35, "#FF7A5A", corail, "#C8303A"))
            ligne(-8.8, -40.6, -17.8, -35.4, "#A8242E", 0.2)
            ovale(-7.4, -41.2, 0.95, 0.75, nuit)
            ovale(-7.4, -41.25, 0.5, 0.5, "#0A0812")
            ovale(-7.55, -41.4, 0.18, 0.18, "#FFFFFF")

    # 1.7 -- Jeune fille à la juosta -------------------------------------------

    def jeune_fille(x, y, e):
        peau, blond = "#FAD8BA", "#E2A45A"
        with repere(x, y, e):
            # Ceinture tissée qui ondule
            ruban_t = lisser(
                [
                    (-9.0, -29.6),
                    (-14.0, -34.8),
                    (-19.0, -30.2),
                    (-24.0, -35.0),
                    (-28.6, -31.0),
                ],
                11,
            )
            bande = ruban(ruban_t, (1.7, 1.9, 1.9, 1.8, 1.6))
            remplir(bande, "#FFF6E6")
            with decoupe(bande):
                for i in range(1, len(ruban_t) - 1, 2):
                    px, py = ruban_t[i]
                    remplir(
                        trace(
                            (px - 0.85, py),
                            (px, py - 0.85),
                            (px + 0.85, py),
                            (px, py + 0.85),
                        ),
                        ("#C1272D", "#006A44", "#E2951E")[(i // 2) % 3],
                    )
            for k in range(4):
                ligne(-28.4, -31.6 + 0.4 * k, -30.4, -31.0 + 0.7 * k, "#C1272D", 0.24)
            halo(0, 0.4, 9, 1.2, "#1E4A3E", 200)
            for px, py in ((-2.0, -0.2), (2.6, -0.6)):
                ligne(px, -3, px, py, "#FFFFFF", 1.1)
                ovale(px + 0.4, py, 1.35, 0.55, "#5E3A2E")
            jupe = trace(
                (-2.8, -17),
                (-5.8, -9, -8.8, -2.8),
                (-4.6, -0.6, 0.2, -1.4),
                (4.8, -0.4, 8.6, -2.6),
                (5.6, -9, 2.8, -17),
            )
            remplir(jupe, degrade(-8, 0, 8, 0, "#2E9E72", "#127A54", "#0A4E42"))
            with decoupe(jupe):
                for k in range(-6, 7):
                    courbe(
                        k * 0.42,
                        -17,
                        k * 0.86,
                        -9,
                        k * 1.36,
                        0,
                        ("#FDB913", "#C1272D", "#FFFFFF")[k % 3],
                        0.4,
                    )
                for k in range(3):
                    courbe(
                        -9,
                        -4.0 - 2.4 * k,
                        0,
                        -2.2 - 2.4 * k,
                        9,
                        -4.0 - 2.4 * k,
                        "#C1272D",
                        0.36,
                    )
            tablier = trace(
                (-1.9, -16.8),
                (-3.2, -9, -3.6, -3.2),
                (0, -2.0, 3.6, -3.2),
                (3.2, -9, 1.9, -16.8),
            )
            remplir(tablier, degrade(-3, 0, 3, 0, "#FFFFFF", "#EFE4EC"))
            for k, c in enumerate(("#C1272D", "#006A44", "#C1272D")):
                courbe(
                    -3.5 + 0.1 * k,
                    -4.6 - 1.1 * k,
                    0,
                    -3.4 - 1.1 * k,
                    3.5 - 0.1 * k,
                    -4.6 - 1.1 * k,
                    c,
                    0.42,
                )
            for pts in (
                [(-2.8, -24.6), (-6.4, -25.4), (-9.0, -29.0)],
                [(2.8, -24.6), (6.8, -22.4), (6.2, -17.6)],
            ):
                remplir(
                    ruban(lisser(pts, 8), (2.0, 2.3, 1.5)),
                    degrade(0, -29, 0, -17, "#FFFFFF", "#E2D6E8"),
                )
                ovale(*pts[2], 0.9, 0.85, peau)
            corsage = trace(
                (-3.0, -25.4),
                (0, -24.4, 3.0, -25.4),
                (3.0, -21, 2.8, -16.8),
                (0, -15.8, -2.8, -16.8),
                (-3.0, -21, -3.0, -25.4),
            )
            remplir(corsage, degrade(-3, 0, 3, 0, "#D23A4A", "#A81E32", "#6E1230"))
            remplir(trace((-1.1, -25), (1.1, -25), (0, -20.4)), "#FFFFFF")
            for k in range(4):
                ligne(
                    -0.8 + 0.1 * k,
                    -20.6 + 1.1 * k,
                    0.8 - 0.1 * k,
                    -20.6 + 1.1 * k,
                    "#FDB913",
                    0.27,
                )
            remplir(rect(-2.9, -17.4, 5.8, 1.0), "#FDB913")
            for k in range(9):  # perles d'ambre
                ovale(
                    -1.9 + 0.475 * k,
                    -24.6 + 1.3 * math.sin(math.pi * k / 8),
                    0.42,
                    0.42,
                    ("#F29A1E", "#FFC23E")[k % 2],
                )
            remplir(rect(-0.75, -26.8, 1.5, 2.2), mix(peau, "#B87A5E", 0.35))
            for s in (-1, 1):
                axe = lisser([(s * 1.9, -29.4), (s * 3.2, -25.6), (s * 2.7, -20.6)], 9)
                for i, (px, py) in enumerate(axe[::2]):
                    ovale(
                        px,
                        py,
                        0.8 - 0.03 * i,
                        0.68,
                        (blond, mix(blond, "#7E4A2A", 0.3))[i % 2],
                    )
                ovale(s * 2.7, -20.2, 0.6, 0.5, "#C1272D")
            visage = trace(
                (-2.3, -29.8),
                (-2.3, -26.7, 0, -26.0),
                (2.3, -26.7, 2.3, -29.8),
                (2.3, -32.4, 0, -32.4),
                (-2.3, -32.4, -2.3, -29.8),
            )
            remplir(visage, degrade(-2.3, 0, 2.3, 0, "#FFE8D0", peau, "#EDBE9E"))
            for s in (-0.9, 0.9):
                ovale(s, -29.4, 0.3, 0.36, "#2E4A7E")
                ovale(s + 0.08, -29.5, 0.12, 0.12, "#FFFFFF")
                courbe(
                    s - 0.5,
                    -30.6,
                    s,
                    -31.0,
                    s + 0.5,
                    -30.6,
                    mix(blond, "#7E4A2A", 0.4),
                    0.22,
                )
                ovale(s * 1.5, -28.3, 0.52, 0.34, rgba("#F26E7E", 120))
            courbe(-0.7, -27.9, 0, -27.2, 0.7, -27.9, "#C8364A", 0.3)
            remplir(
                trace(
                    (-2.4, -29.4),
                    (-2.9, -33.2, 0, -33.2),
                    (2.9, -33.2, 2.4, -29.4),
                    (1.8, -31.4, 0, -31.8),
                    (-1.8, -31.4, -2.4, -29.4),
                ),
                blond,
            )
            for k in range(13):  # couronne de rue
                t = k / 12
                px, py = -2.7 + 5.4 * t, -31.4 - 1.7 * math.sin(math.pi * t)
                ovale(px, py, 0.62, 0.5, ("#3E8E5E", "#6EB86E")[k % 2])
                if k % 2 == 0:
                    ovale(px, py - 0.4, 0.36, 0.34, "#FFD93E")

    # 1.8 -- Rue officinale et frise -------------------------------------------

    def rue(x, pied, h, sens, graine):
        alea = random.Random(graine)
        courbe(
            x,
            pied,
            x + 0.3 * sens,
            pied - h * 0.5,
            x + 1.2 * sens,
            pied - h,
            "#4E8E6A",
            0.42,
        )
        for k in range(7):
            t = 0.1 + 0.11 * k
            px, py = x + 1.2 * sens * t * t, pied - h * t
            for s in (-1, 1):
                a = -90 + s * alea.uniform(44, 70)
                l = (1 - 0.6 * t) * 3.4
                qx, qy = px + l * math.cos(math.radians(a)), py + l * math.sin(
                    math.radians(a)
                )
                ligne(px, py, qx, qy, "#5EA07E", 0.24)
                for d in (-40, 0, 40):
                    plume(
                        qx,
                        qy,
                        a + d,
                        1.25,
                        0.42,
                        ("#6EB490", "#4E9A7A", "#A8D8B4")[(k + d // 40) % 3],
                    )
        for dx, dy in ((0, 0), (-1.9, 0.9), (1.9, 0.7), (-0.9, -1.5), (1.2, -1.6)):
            px, py = x + 1.2 * sens + dx, pied - h + dy
            ligne(x + 1.0 * sens, pied - h * 0.84, px, py, "#5EA07E", 0.22)
            corolle(px, py, 1.15, 4, alea.uniform(0, 90), "#FFDE3E", "#F2F27E", 0.42)
            ovale(px, py, 0.36, 0.36, "#8EB44E")

    def juostos():
        remplir(rect(-1, 94.2, 102, 7), "#C1272D")
        for y, c, h in (
            (94.2, "#FDB913", 0.5),
            (94.95, "#006A44", 0.45),
            (99.0, "#006A44", 0.45),
            (99.7, "#FDB913", 0.5),
        ):
            remplir(rect(-1, y, 102, h), c)
        creme = "#FFF6E6"
        for i in range(14):
            x, m = 7.7 * i, 97.2
            if i % 2:
                for k in range(8):  # lys stylisés
                    a = math.radians(45 * k)
                    r = 1.75 if k % 2 == 0 else 1.35
                    ligne(x, m, x + r * math.cos(a), m + r * math.sin(a), creme, 0.36)
                    ovale(x + r * math.cos(a), m + r * math.sin(a), 0.32, 0.32, creme)
                ovale(x, m, 0.45, 0.45, "#FDB913")
            else:
                for a, c in ((1.8, creme), (1.25, "#006A44"), (0.65, "#FDB913")):
                    remplir(
                        trace(
                            (x - a * 1.2, m), (x, m - a), (x + a * 1.2, m), (x, m + a)
                        ),
                        c,
                    )
            for s in (-1, 1):
                trait(
                    trace(
                        (x + 3.85 + s * 0.3, m - 1.5),
                        (x + 3.85 + s * 1.1, m),
                        (x + 3.85 + s * 0.3, m + 1.5),
                        ferme=False,
                    ),
                    creme,
                    0.32,
                )

    # 1.9 -- Drapeau -----------------------------------------------------------

    def drapeau():
        l, h = 20.0, 12.0
        with cadre_drapeau(l, h):
            for k, c in enumerate(("#FDB913", "#006A44", "#C1272D")):
                painter.fillRect(QRectF(0, k * h / 3, l, h / 3 + 0.02), QColor(c))

    # 1.10 -- Composition ------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        rives()
        volee(((68, 18, 0.7), (72, 16, 0.5), (65, 20, 0.5)), "#5E4E9E")
        colline()
        tour_gediminas(90, 42.6, 0.86)
        lac()
        trakai(46, 62.6, 0.9)
        reflet_chateau(46, 62.6)
        barque(64.6, 72.6, 0.5)
        passerelle()
        pre()
        nid(5.0, 78.6, 32, 0.76)
        croix(95.4, 88.6, 0.86)
        cigogne(24.6, 91.6, 0.98)
        jeune_fille(79.6, 92.0, 0.98)
        for x, p, h, s, g in (
            (44.4, 94.6, 9.0, 1, 1),
            (38.6, 94.6, 6.6, -1, 2),
            (62.4, 94.6, 6.4, -1, 3),
            (97.4, 94.6, 6.2, -1, 4),
            (8.4, 94.6, 7.0, 1, 5),
        ):
            rue(x, p, h, s, g)
        juostos()
        assombrir_bords("#2A1E5E", 85)
        drapeau()
    finally:
        painter.restore()
