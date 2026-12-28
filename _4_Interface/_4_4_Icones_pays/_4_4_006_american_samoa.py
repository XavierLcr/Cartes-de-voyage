################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.006 – Samoa américaines                                                  #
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


def draw_american_samoa_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    Le 11 avril 2001, l'équipe des Samoa américaines perd trente et un à zéro, record du monde de
    football ; son gardien ressort du tas de ballons le pouce levé. Trente et un ballons, pas un de
    moins, sous les yeux des roussettes pendues à la barre transversale. Derrière, le mont Rainmaker et
    la baie de Pago Pago ; frise de siapo, l'étoffe d'écorce battue.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (90.0, 10.0)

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

    # 1.2 -- Baie de Pago Pago -------------------------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 60),
            degrade(0, 0, 0, 52, "#1E7ED2", "#5EBAF2", "#B2E6F6", "#F2FBEE"),
        )
        x, y = SOLEIL
        rayons(x, y, 24, 120, "#FFFFFF", 66)
        halo(x, y, 20, 19, "#FFF6B2", 245)
        ovale(x, y, 4.8, 4.8, "#FFFBDE")
        alea = random.Random(11)
        for cx, cy, l, h in ((61.0, 11.0, 8.0, 3.4), (10.0, 24.0, 9.0, 3.0)):
            nuage(cx, cy, l, h, "#FFFFFF", "#F2FAFF", "#8EBEE2", alea, 24)

    def rainmaker():
        """Le faiseur de pluie, tout de jungle, coiffé de son nuage."""
        alea = random.Random(31)
        loin = trace(
            (-1, 52),
            (4, 41, 16, 40),
            (30, 37.6, 40, 44),
            (54, 49, 60, 52),
            (60, 56),
            (-1, 56),
        )
        remplir(loin, degrade(0, 38, 0, 56, "#7EC2B2", "#4E9E92"))
        mont = trace(
            (40, 56),
            (52, 49, 58, 38),
            (61, 27.6, 68, 24.4),
            (74, 23.0, 80, 24.2),
            (85, 24.8, 88, 30.4),
            (93, 39, 101, 42),
            (101, 58),
            (40, 58),
        )
        remplir(mont, degrade(48, 50, 96, 30, "#1E6E5E", "#2E8E5E", "#7EC26A"))
        with decoupe(mont):
            for _ in range(26):  # ravines
                x = alea.uniform(56, 98)
                y = 26 + 0.02 * (x - 74) ** 2
                l = alea.uniform(8, 24)
                remplir(
                    trace(
                        (x, y), (x - 0.24 * l + 1.2, y + l), (x - 0.24 * l - 1.4, y + l)
                    ),
                    rgba("#0E4E4E", 90),
                )
            for _ in range(26):
                feuillu(
                    alea.uniform(42, 100),
                    alea.uniform(45, 56),
                    alea.uniform(2.4, 4.4),
                    alea.uniform(1.4, 2.4),
                    "#1E6E56",
                    "#3EA25E",
                    "#BEDE72",
                    alea,
                    0.8,
                )
        nuage(74.0, 25.4, 11.0, 3.0, "#FFFFFF", "#F2FAFF", "#8EB6D6", alea, 24)

    def baie():
        alea = random.Random(5)
        remplir(rect(-1, 54.0, 102, 8), degrade(0, 54, 0, 61, "#2E9ED2", "#5EDED2"))
        vagues(54.4, 60, ("#FFFFFF", "#1E7EB2"), alea, 80)

    def pelouse():
        alea = random.Random(20)
        terrain = trace(
            (-1, 60.6), (30, 58.8, 60, 60.0), (84, 61.0, 101, 59.6), (101, 95), (-1, 95)
        )
        trait(
            trace((-1, 60.2), (30, 58.4, 60, 59.6), (84, 60.6, 101, 59.2), ferme=False),
            "#FFF2D6",
            1.3,
        )
        remplir(terrain, degrade(0, 59, 0, 94, "#8ED65E", "#4EB256", "#2E8E52"))
        with decoupe(terrain):
            for k in range(8):  # tontes
                if k % 2:
                    y1, y2 = 59 + 0.62 * k * k, 59 + 0.62 * (k + 1) ** 2
                    remplir(rect(-1, y1, 102, y2 - y1), rgba("#E2FF9E", 46))
            for x1, y1, x2, y2 in ((-1, 80.2, 101, 80.2), (78, 80.2, 90, 92.6)):
                ligne(x1, y1, x2, y2, "#FFFFFF", 0.9)
        herbes(
            150, (-1, 82, 101, 94), 2.4, ("#1E7E4E", "#5EC25E", "#B2E66E"), alea, 0.1
        )

    # 1.3 -- Trente et un ballons ----------------------------------------------

    def ballon(x, y, r, angle=0.0):
        """Cuir blanc à pentagones noirs."""
        ovale(
            x,
            y,
            r,
            r,
            radial(
                x + 0.34 * r, y - 0.44 * r, 1.7 * r, "#FFFFFF", "#EEF4FF", "#9EAED2"
            ),
        )
        boule = QPainterPath()
        boule.addEllipse(QPointF(x, y), r, r)
        with decoupe(boule):
            coutures, noirs = QPainterPath(), QPainterPath()
            noirs.addPath(etoile(x, y, 0.4 * r, 0.809, 5, angle))
            for k in range(5):
                a = math.radians(angle + 72 * k)
                coutures.moveTo(x + 0.4 * r * math.cos(a), y + 0.4 * r * math.sin(a))
                coutures.lineTo(x + 0.78 * r * math.cos(a), y + 0.78 * r * math.sin(a))
                noirs.addPath(
                    etoile(
                        x + 1.02 * r * math.cos(a),
                        y + 1.02 * r * math.sin(a),
                        0.36 * r,
                        0.809,
                        5,
                        angle + 72 * k + 180,
                    )
                )
            trait(coutures, "#3E4662", 0.09 * r)
            remplir(noirs, "#1E2236")

    def ballons_du_filet(devant):
        """Vingt-quatre dans la cage, en tas, derrière puis devant le gardien."""
        alea = random.Random(2001)
        if devant:
            rangs = (
                (72.0, (15.6, 22.2, 28.8, 35.4, 42.0, 48.6, 55.2, 61.8)),
                (77.4, (12.6, 19.2, 25.8, 32.4, 39.0, 45.6, 52.2, 58.8, 65.0)),
            )
        else:
            rangs = ((61.0, (21.6, 28.4, 49.6, 56.0)), (66.4, (18.6, 52.4, 59.0)))
        for y, colonne in rangs:
            for x in colonne:
                ballon(x, y + alea.uniform(-0.3, 0.3), 3.4, alea.uniform(0, 72))

    def ballons_dehors():
        """Cinq autres sur la pelouse ; le gardien garde les deux derniers."""
        for x, y, r, a in (
            (8.0, 87.4, 3.6, 10),
            (28.0, 88.6, 3.7, 44),
            (43.4, 85.8, 3.4, 5),
            (58.0, 88.4, 3.7, 28),
            (73.0, 85.4, 3.4, 60),
        ):
            ovale(x + 0.6, y + 0.86 * r, 1.1 * r, 0.3 * r, rgba("#0E4E3E", 120))
            ballon(x, y, r, a)

    def cage_fond():
        """Montants arrière et filet."""
        maille = QPainterPath()
        for k in range(23):
            x = 8.0 + 62.0 * k / 22
            maille.moveTo(x, 29.0)
            maille.lineTo(12.0 + 54.0 * k / 22, 70.0)
        for k in range(17):
            y = 29.0 + 41.0 * k / 16
            t = k / 16
            maille.moveTo(8.0 + 4.0 * t, y)
            maille.quadTo(39.0, y + 1.2, 70.0 - 4.0 * t, y)
        trait(maille, rgba("#FFFFFF", 175), 0.24)

    def cage_avant():
        for x in (7.2, 70.8):
            ligne(x, 29.0, x, 80.6, "#B2C2D6", 2.3)
            ligne(x - 0.3, 29.0, x - 0.3, 80.4, "#FFFFFF", 1.5)
        ligne(7.2, 28.4, 70.8, 28.4, "#B2C2D6", 2.3)
        ligne(7.2, 28.1, 70.8, 28.1, "#FFFFFF", 1.5)

    def membre(points, largeurs, couleur):
        """Bras ou jambe, articulation arrondie."""
        p = ruban(lisser(points, 8), largeurs)
        p.addEllipse(QPointF(*points[0]), largeurs[0], largeurs[0])
        p.setFillRule(Qt.FillRule.WindingFill)
        remplir(p, couleur)

    def gant(x, y, angle):
        """Gros gant de gardien, pouce levé."""
        with repere(x, y, 1, angle):
            remplir(
                trace(
                    (-2.6, -1.6),
                    (-2.8, -4.4, 0.4, -4.2),
                    (3.0, -4.0, 2.8, -0.4),
                    (2.6, 2.8, 0, 2.8),
                    (-2.6, 2.6, -2.6, -1.6),
                ),
                degrade(-3, 0, 3, 0, "#E2E8F2", "#FFFFFF"),
            )
            remplir(
                trace((-2.4, -2.4), (-3.2, -7.8, -1.0, -8.2), (0.9, -8.0, 0.6, -3.4)),
                "#FFFFFF",
            )
            for k in range(3):
                ligne(-0.2, -2.4 + 1.6 * k, 2.6, -2.3 + 1.5 * k, "#9EAEC6", 0.34)
            remplir(rect(-2.6, 2.2, 5.0, 1.5), "#E22E3E")

    def gardien(x, y, e):
        """Jaillit du tas, tout sourire."""
        peau, ombre, clair = "#B87A50", "#8A5240", "#E2A876"
        vert, fonce = "#FFC93E", "#E2862E"
        with repere(x, y, e):

            # Buste
            buste = trace(
                (-8.6, 4.0),
                (-9.4, -8.0, -8.0, -13.8),
                (-6.0, -17.4, 0, -17.4),
                (6.0, -17.4, 8.0, -13.8),
                (9.4, -8.0, 8.6, 4.0),
            )
            remplir(buste, degrade(-9, 0, 9, 0, fonce, vert, "#FFE27E"))
            with decoupe(buste):
                for s in (-1, 1):
                    remplir(
                        trace(
                            (9 * s, -14),
                            (4.4 * s, -8),
                            (9 * s, 2),
                            (12 * s, 2),
                            (12 * s, -14),
                        ),
                        "#1E3E8E",
                    )
            trait(
                trace((-1.4, -5.6), (0.6, -7.4), (0.6, 0.0), ferme=False),
                "#1E3E8E",
                1.5,
            )
            # Cou et 'ulafala, collier de pandanus rouge
            remplir(ruban([(0, -15.4), (0, -20.0)], (3.0, 2.7)), ombre)
            remplir(
                trace((-3.6, -17.0), (0, -13.4, 3.6, -17.0), (0, -15.0, -3.6, -17.0)),
                "#1E3E8E",
            )
            for k in range(11):
                a = math.radians(20 + 14 * k)
                with repere(
                    5.6 * math.cos(a), -16.4 + 6.8 * math.sin(a), 1, 20 + 14 * k
                ):
                    remplir(
                        trace((-1.4, -0.7), (1.7, -1.0), (2.0, 0.9), (-1.4, 0.7)),
                        "#E22E2E" if k % 2 else "#FF6E3E",
                    )
            # Tête
            for s in (-1, 1):
                ovale(5.8 * s, -25.0, 1.3, 1.7, peau)
            remplir(
                trace((-6.0, -26.0), (-6.4, -33.4, 0, -33.6), (6.4, -33.4, 6.0, -26.0)),
                "#22161E",
            )
            ovale(0, -24.6, 5.7, 6.4, degrade(-6, 0, 6, 0, ombre, peau, clair))
            remplir(
                trace(
                    (-5.8, -25.4),
                    (-6.0, -32.6, 0, -32.2),
                    (6.0, -32.6, 5.8, -25.4),
                    (4.8, -29.0, 0, -28.8),
                    (-4.8, -29.0, -5.8, -25.4),
                ),
                "#22161E",
            )
            for s in (-1, 1):
                ovale(2.2 * s, -25.4, 1.25, 1.45, "#FFFFFF")
                ovale(2.2 * s + 0.2, -25.2, 0.72, 0.9, "#2A1814")
                ovale(2.2 * s + 0.5, -25.6, 0.24, 0.24, "#FFFFFF")
                courbe(
                    2.2 * s - 1.4,
                    -27.6,
                    2.2 * s,
                    -28.6,
                    2.2 * s + 1.4,
                    -27.6,
                    "#22161E",
                    0.7,
                )
                ovale(3.8 * s, -22.6, 1.2, 0.8, rgba("#FF6E5E", 110))
            remplir(
                trace((-0.4, -24.8), (-1.6, -22.2, 0, -22.2), (1.6, -22.2, 0.4, -24.8)),
                ombre,
            )
            bouche = trace(
                (-3.2, -21.4),
                (0, -20.2, 3.2, -21.4),
                (2.4, -17.8, 0, -17.8),
                (-2.4, -17.8, -3.2, -21.4),
            )
            remplir(bouche, "#7E1E2E")
            remplir(
                trace(
                    (-3.0, -21.3),
                    (0, -20.2, 3.0, -21.3),
                    (2.6, -19.7, 0, -19.4),
                    (-2.6, -19.7, -3.0, -21.3),
                ),
                "#FFFFFF",
            )

            corolle(5.8, -28.6, 2.7, 5, 20, "#FF3E4E", "#FFC2A2", 0.62)
            ovale(5.8, -28.6, 0.6, 0.6, "#FFD23E")
            # Bras au pouce levé
            membre(
                [(6.8, -14.0), (13.4, -10.0), (15.4, -19.0)],
                (3.1, 2.6, 2.1),
                degrade(6, 0, 16, 0, vert, "#FFE27E"),
            )
            gant(15.8, -22.4, 6)
            ballon(0.4, -36.6, 3.5, 14)
            # Bras posé sur le tas
            ballon(-13.6, -3.0, 3.5, 40)
            membre(
                [(-6.8, -14.0), (-12.6, -13.6), (-14.6, -8.6)],
                (3.1, 2.6, 2.0),
                degrade(-16, 0, -6, 0, fonce, vert),
            )
            remplir(
                trace(
                    (-17.2, -8.6),
                    (-17.4, -4.4, -15.6, -3.8),
                    (-13.4, -3.4, -11.8, -4.4),
                    (-11.4, -8.0, -12.4, -9.0),
                ),
                degrade(0, -9, 0, -3, "#FFFFFF", "#D2DCEE"),
            )
            for k in range(3):
                ligne(-15.9 + 1.5 * k, -6.4, -15.8 + 1.4 * k, -4.0, "#9EAEC6", 0.34)
            ligne(-17.0, -9.0, -12.4, -9.4, "#E22E3E", 1.3)

    # 1.4 -- Roussettes et tableau d'affichage ---------------------------------

    def roussette(x, y, e, sens, ouverte):
        """Renard volant, la tête en bas."""
        with repere(x, y, e, 0, sens):
            for px in (-1.2, 1.2):
                ligne(px, 0.0, 0.7 * px, 3.0, "#5E3A32", 0.8)
                ligne(px - 0.5, -0.6, px + 0.5, -0.6, "#3E2622", 0.8)
            if ouverte:
                for s in (-1, 1):
                    aile = trace(
                        (1.4 * s, 3.4),
                        (7.0 * s, 0.6, 12.6 * s, 4.0),
                        (11.4 * s, 6.6, 12.0 * s, 9.6),
                        (9.0 * s, 8.6, 7.4 * s, 11.4),
                        (5.4 * s, 9.4, 3.2 * s, 11.6),
                        (1.4 * s, 10, 1.4 * s, 3.4),
                    )
                    remplir(aile, degrade(0, 2, 0, 12, "#6E4640", "#3E2A32"))
                    for bx, by in ((12.0, 9.4), (7.4, 11.2), (3.2, 11.4)):
                        courbe(
                            2.0 * s, 9.6, 0.6 * bx * s, 6.0, bx * s, by, "#8E6252", 0.34
                        )
            remplir(
                trace(
                    (-2.6, 3.0),
                    (-4.2, 8.0, -2.4, 12.0),
                    (0, 14.0, 2.4, 12.0),
                    (4.2, 8.0, 2.6, 3.0),
                    (0, 1.6, -2.6, 3.0),
                ),
                degrade(-4, 0, 4, 0, "#5E3A32", "#8E5E42"),
            )
            if not ouverte:
                for s in (-1, 1):
                    remplir(
                        trace(
                            (0.3 * s, 3.0),
                            (5.0 * s, 3.4, 4.6 * s, 10.4),
                            (2.4 * s, 12.0, 0.6 * s, 13.0),
                            (0.2 * s, 8, 0.3 * s, 3.0),
                        ),
                        degrade(0, 3, 0, 13, "#6E4640", "#3E2A32"),
                    )
                    courbe(0.8 * s, 3.8, 3.6 * s, 6.0, 1.0 * s, 12.0, "#8E6252", 0.3)
            ovale(0, 12.4, 3.4, 2.0, "#E29A4E")
            for s in (-1, 1):
                remplir(
                    trace(
                        (1.2 * s, 17.0),
                        (3.4 * s, 18.0, 3.4 * s, 20.4),
                        (1.2 * s, 20.0, 0.4 * s, 18.2),
                    ),
                    "#6E4640",
                )
            ovale(0, 15.6, 2.9, 3.1, degrade(-3, 0, 3, 0, "#D28A4E", "#FFCE8E"))
            ovale(0, 13.9, 1.5, 1.2, "#8E5E42")
            ovale(0, 13.2, 0.7, 0.5, "#2A1A1E")
            for s in (-1, 1):
                ovale(1.25 * s, 15.9, 1.0, 1.1, "#FFFFFF")
                ovale(1.25 * s + 0.2, 15.8, 0.62, 0.74, "#2A1418")

    def chiffre(x, y, traces):
        """Chiffre de tableau, en segments (haut, hg, hd, milieu, bg, bd, bas)."""
        segments = (
            (0.4, 0, 4.0, 0),
            (0, 0.4, 0, 3.8),
            (4.4, 0.4, 4.4, 3.8),
            (0.4, 4.2, 4.0, 4.2),
            (0, 4.6, 0, 8.0),
            (4.4, 4.6, 4.4, 8.0),
            (0.4, 8.4, 4.0, 8.4),
        )
        for k, (x1, y1, x2, y2) in enumerate(segments):
            if k in traces:
                ligne(x + x1, y + y1, x + x2, y + y2, rgba("#FF9E2E", 90), 2.0)
                ligne(x + x1, y + y1, x + x2, y + y2, "#FFE25E", 1.1)

    def tableau(x, y):
        """Trente et un à zéro."""
        for px in (x + 3.4, x + 21.0):
            ligne(px, y + 10, px, y + 32.0, "#7E4E3A", 1.7)
            ligne(px - 0.4, y + 10, px - 0.4, y + 32.0, "#C28A5E", 0.6)
        remplir(
            rect(x - 1.0, y - 1.0, 26.6, 16.6),
            degrade(0, y, 0, y + 16, "#D29A62", "#8E5A3E"),
        )
        remplir(rect(x, y, 24.6, 14.6), "#12203A")
        chiffre(x + 2.6, y + 3.0, (0, 2, 3, 5, 6))
        chiffre(x + 6.6, y + 3.0, (2, 5))
        for py in (5.6, 9.0):
            ovale(x + 14.2, y + py, 0.8, 0.8, "#FFE25E")
        chiffre(x + 17.4, y + 3.0, (0, 1, 2, 4, 5, 6))

    def teuila():
        """Gingembre rouge, fleur emblématique des îles."""
        for x, y, a, l in (
            (90, 95, -118, 17),
            (96, 95, -66, 16),
            (86, 95, -146, 13),
            (98, 95, -100, 22),
            (91, 95, -84, 20),
        ):
            feuille(
                x, y, a, l, 2.5, degrade(0, 0, l, 0, "#1E6E4E", "#7ECE62"), "#8ED67E"
            )
        for x, y, e in ((86.4, 77.6, 1.0), (95.0, 72.4, 1.14)):
            courbe(x + 3, 95, x + 2, y + 10, x, y + 4, "#2E8E4E", 0.9)
            for k in range(7):
                t = 1 - k / 7
                for s in (-1, 1):
                    plume(
                        x,
                        y + (5.6 - 1.7 * k) * e,
                        -90 + s * (24 + 34 * t),
                        (3.0 + 2.2 * t) * e,
                        1.15 * e,
                        "#E21E3E" if (k + s) % 2 else "#FF5E5E",
                    )
            plume(x, y - 4.6 * e, -90, 3.4 * e, 1.0 * e, "#FF5E5E")

    # 1.5 -- Frise et drapeaux -------------------------------------------------

    def frise():
        """Siapo : triangles, losanges et points à l'encre brune."""
        remplir(rect(-1, 92.9, 102, 8), "#F2DAB2")
        c = 100 / 8
        for k in range(9):
            x = c * k
            remplir(trace((x - c / 4, 93), (x + c / 4, 93), (x, 96.5)), "#4E2A22")
            remplir(trace((x - c / 4, 100), (x + c / 4, 100), (x, 96.5)), "#4E2A22")
            for s in (-1, 1):
                remplir(
                    trace(
                        (x + s * 0.4, 96.5),
                        (x + s * c / 4, 93.6),
                        (x + s * c / 4, 99.4),
                    ),
                    "#B26236",
                )
                ovale(x + s * 2.2, 96.5, 0.46, 0.46, "#F2DAB2")
            m = x + c / 2
            remplir(
                trace((m - 2.9, 96.5), (m, 93.2), (m + 2.9, 96.5), (m, 99.8)), "#4E2A22"
            )
            for q in range(4):
                plume(m, 96.5, 45 + 90 * q, 1.9, 0.6, "#F2DAB2")
                ovale(
                    m + 1.7 * math.cos(q * math.pi / 2),
                    96.5 + 2.0 * math.sin(q * math.pi / 2),
                    0.3,
                    0.3,
                    "#E2924E",
                )
        ligne(-1, 92.9, 101, 92.9, "#FFF6E2", 0.5)

    def etats_unis(l, h):
        """Bannière étoilée."""
        for i in range(13):
            remplir(
                rect(0, i * h / 13, l, h / 13 + 0.02), "#FFFFFF" if i % 2 else "#BF0A30"
            )
        cl, ch = 0.4 * l, 7 * h / 13
        remplir(rect(0, 0, cl, ch), "#00205B")
        for j in range(9):
            for i in range(6 - j % 2):
                remplir(
                    etoile(cl * (1 + 2 * i + j % 2) / 12, ch * (j + 1) / 10, 0.031 * h),
                    "#FFFFFF",
                )

    def samoa(l, h):
        """Triangle blanc bordé de rouge, pygargue tenant les insignes des chefs."""
        painter.fillRect(QRectF(0, 0, l, h), QColor("#000066"))
        remplir(trace((l, 0), (0, h / 2), (l, h)), "#BD1021")
        remplir(trace((l, 0.06 * h), (0.11 * l, h / 2), (l, 0.94 * h)), "#FFFFFF")
        with repere(0.83 * l, 0.47 * h, h / 100):
            for pts in (
                ((-6, 2), (2, -14, 20, -30), (22, -16, 14, 0), (8, 8)),
                ((-2, 0), (10, -16, 26, -18), (24, -4, 12, 8)),
            ):
                remplir(trace(*pts), "#6E3A1E")
            remplir(
                trace((-10, 0), (0, -8, 12, 0), (14, 8, 4, 12), (-8, 10, -10, 0)),
                "#8E4E26",
            )
            for px, py, rx, ry in ((24, -12, 7, 4), (-11, 1, 5.4, 4.6)):
                ovale(px, py, rx + 1.2, ry + 1.2, "#8E8E9E")
                ovale(px, py, rx, ry, "#FFFFFF")
            remplir(trace((-15, 0), (-21, 3, -18, 7), (-15, 4)), "#F2B21E")
            ligne(-24, 17, 18, 12, "#D29A1E", 3.0)
            remplir(trace((-26, 14), (-15, 13), (-15, 20), (-26, 20)), "#F2C23E")
            ligne(-10, 26, 14, 32, "#F2C23E", 4.0)

    def drapeau():
        """Drapeau du territoire, puis bannière étoilée."""
        with cadre_drapeau(20.8, 10.4):
            samoa(20.8, 10.4)
        with cadre_drapeau(19.76, 10.4, 26.4):
            etats_unis(19.76, 10.4)

    # 1.6 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        rainmaker()
        baie()
        pelouse()
        tableau(73.6, 44.0)
        cage_fond()
        ballons_du_filet(False)
        gardien(38.8, 69.0, 0.98)
        ballons_du_filet(True)
        cage_avant()
        roussette(20.4, 29.6, 0.96, 1, True)
        roussette(63.4, 29.6, 0.98, -1, False)
        ballons_dehors()
        teuila()
        assombrir_bords("#0E3E5E", 50)
        frise()
        drapeau()
    finally:
        painter.restore()
