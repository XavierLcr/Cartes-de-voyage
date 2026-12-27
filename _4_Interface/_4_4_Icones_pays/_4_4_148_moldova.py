################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.148 – Moldavie                                                           #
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


def draw_moldova_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    La Moldavie en coupe : sous les vignes, les tournesols et la falaise d'Orheiul
    Vechi, des dizaines de kilomètres de galeries calcaires où l'on circule en
    voiture entre des murs de bouteilles, comme à Mileștii Mici. Une cigogne apporte
    la grappe de la légende ; la frise mêle tapis à roses et cordons de mărțișor.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (47.0, 12.0)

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

    # 1.2 -- Ciel et falaise d'Orheiul Vechi -----------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 48),
            degrade(0, 0, 0, 42, "#2A7ED8", "#7EC8F2", "#DCF0E6", "#FFECBE"),
        )
        halo(*SOLEIL, 44, 32, "#FFF8C8", 240)
        rayons(*SOLEIL, 34, 116, "#FFFFE8", 58)
        ovale(*SOLEIL, 5.4, 5.4, "#FFFFF2")
        alea = random.Random(1991)
        for x, y, l, h in (
            (33, 10, 6, 1.8),
            (90, 8, 10, 2.8),
            (12, 21.4, 8, 1.8),
            (95, 24, 8, 1.8),
        ):
            nuage(x, y, l, h, "#FFFFFF", "#FFF6E6", "#A2CAE6", alea, 30)

    def orhei():
        alea = random.Random(1359)
        for contour, c1, c2 in (
            (
                trace(
                    (-2, 48),
                    (-2, 32),
                    (20, 28.6, 46, 31.6),
                    (72, 34.6, 102, 30.4),
                    (102, 48),
                ),
                "#B8D292",
                "#7EAE6E",
            ),
            (
                trace((40, 48), (52, 37.6, 72, 36.4), (88, 35.4, 102, 37.2), (102, 48)),
                "#A2CC72",
                "#6EA254",
            ),
        ):
            remplir(contour, degrade(0, 28, 0, 46, c1, c2))
        # Éperon calcaire
        eperon = trace(
            (-2, 48),
            (-2, 25.4),
            (10, 25.0, 22, 26.6),
            (31, 27.4),
            (38, 29.4),
            (46, 34.0),
            (52, 40),
            (56, 48),
        )
        remplir(eperon, degrade(0, 25, 0, 45, "#FFF2D2", "#E2CDAE", "#A8A286"))
        with decoupe(eperon):
            for k in range(12):
                y = 28.4 + 1.6 * k
                courbe(
                    -2,
                    y,
                    24,
                    y + 1.0,
                    54,
                    y + 2.6,
                    rgba(("#9E8A7E", "#FFFBEA")[k % 2], 150),
                    0.4,
                )
            for _ in range(nombre(100)):
                x, y = alea.uniform(-1, 52), alea.uniform(28, 44)
                ligne(
                    x,
                    y,
                    x + alea.uniform(-0.4, 0.4),
                    y + alea.uniform(0.8, 2.6),
                    rgba(alea.choice(("#8E7A72", "#FFFFFF", "#8EA86E")), 130),
                    0.3,
                )
            remplir(
                trace(
                    (-2, 24),
                    (10, 23.6, 22, 25.2),
                    (31, 26),
                    (39, 28.6),
                    (47, 34),
                    (38, 31.0, 30, 29.2),
                    (14, 27.4, -2, 28.2),
                ),
                degrade(0, 24, 0, 30, "#C2DA7E", "#7EAE54"),
            )
            for x, y in (
                (8, 32.6),
                (13.4, 33.4),
                (18.6, 33.0),
                (25.0, 34.8),
                (31.4, 35.4),
            ):  # grottes des moines
                remplir(
                    trace(
                        (x - 0.6, y + 1.2),
                        (x - 0.6, y),
                        (x, y - 0.8, x + 0.6, y),
                        (x + 0.6, y + 1.2),
                    ),
                    "#5E4A5E",
                )
        # Église et clocher
        with repere(31.0, 27.8, 0.78):
            remplir(
                rect(-8.4, -6.0, 10, 6.4), degrade(-8, 0, 2, 0, "#FFFFFF", "#E2DCE2")
            )
            remplir(
                trace((-9.0, -5.8), (-7.6, -8.2), (0.8, -8.2), (2.2, -5.8)),
                degrade(0, -8, 0, -6, "#5EA2C8", "#2E6E9E"),
            )
            for px in (-6.6, -3.8, -1.0):
                remplir(
                    trace(
                        (px - 0.6, -1.6),
                        (px - 0.6, -3.6),
                        (px, -4.6, px + 0.6, -3.6),
                        (px + 0.6, -1.6),
                    ),
                    "#5E6E92",
                )
            for px, h, r in ((-3.6, -8.0, 1.3), (4.0, -11.4, 1.7)):
                if px > 0:
                    remplir(
                        rect(2.0, -11.4, 4.0, 11.8),
                        degrade(2, 0, 6, 0, "#FFFFFF", "#CDCAD8"),
                    )
                    remplir(
                        trace(
                            (3.3, -7.0), (3.3, -9.2), (4, -10.4, 4.7, -9.2), (4.7, -7.0)
                        ),
                        "#5E6E92",
                    )
                    ovale(4, -8.0, 0.5, 0.6, "#E2A83E")
                else:
                    remplir(rect(px - 0.9, h - 1.8, 1.8, 2.0), "#FFFFFF")
                    h -= 1.6
                remplir(
                    trace(
                        (px - r, h),
                        (px - 1.35 * r, h - 1.2 * r, px - 0.3 * r, h - 1.7 * r),
                        (px, h - 2.4 * r),
                        (px + 0.3 * r, h - 1.7 * r),
                        (px + 1.35 * r, h - 1.2 * r, px + r, h),
                    ),
                    degrade(px - r, 0, px + r, 0, "#8ED2F2", "#2E72A8"),
                )
                ligne(px, h - 2.3 * r, px, h - 2.3 * r - 2.0, "#E2A83E", 0.3)
                ligne(
                    px - 0.7,
                    h - 2.3 * r - 1.3,
                    px + 0.7,
                    h - 2.3 * r - 1.3,
                    "#E2A83E",
                    0.3,
                )
        for x, y in ((3.4, 41.6), (20, 40.6), (36, 41.0), (48, 42.4)):
            feuillu(x, y, 5.6, 2.4, "#3E7A46", "#6EA84E", "#CEDF72", alea, 0.9)

    def coteaux():
        """Rangs de vigne et champ de tournesols au loin."""
        alea = random.Random(7)
        champ = trace((50, 49), (62, 41.2, 80, 40.2), (92, 39.6, 102, 40.6), (102, 49))
        remplir(champ, degrade(0, 40, 0, 47, "#F2C23E", "#C8A22E"))
        with decoupe(champ):
            for _ in range(nombre(190)):
                p = alea.random()
                x, y = alea.uniform(52, 101), 40.4 + 7 * p
                ovale(
                    x,
                    y,
                    0.3 + 0.4 * p,
                    0.26 + 0.34 * p,
                    alea.choice(("#FFE24E", "#FFC82E", "#5E8E3A", "#8E5A2E")),
                )
        for x1, x2, y in ((-2, 60, 43.2), (-2, 64, 45.2)):
            for k in range(13):
                px = x1 + (x2 - x1) * k / 12
                feuillu(
                    px,
                    y + 0.3 * math.sin(k),
                    2.7,
                    1.0,
                    "#3E7E3E",
                    "#6EAE46",
                    "#D2E26E",
                    alea,
                    0.8,
                )

    def tournesol(x, y, h, r, penche):
        axe = lisser([(x, y), (x - 0.3 * penche, y - 0.5 * h), (x + penche, y - h)], 8)
        remplir(ruban(axe, (0.5, 0.42, 0.36)), "#5E9E3E")
        feuille(x - 0.1 * penche, y - 0.4 * h, 200, 4.0, 1.3, "#5EA848", "#C2E27E")
        feuille(x, y - 0.56 * h, -24, 3.8, 1.2, "#4E9642", "#C2E27E")
        cx, cy = x + penche, y - h
        corolle(cx, cy, r, 16, 0, "#FFB21E", "#FFE24E", 0.2, 0.8)
        corolle(cx, cy, 0.86 * r, 14, 12, "#FFCB2E", "#FFEE7E", 0.2, 0.8)
        ovale(
            cx,
            cy,
            0.46 * r,
            0.46 * r,
            radial(cx, cy, 0.5 * r, "#A8622E", "#5E2E1E", "#3E1A14"),
        )
        for k in range(14):
            t = 2.4 * k
            ovale(
                cx + 0.11 * r * math.sqrt(k) * math.cos(t),
                cy + 0.11 * r * math.sqrt(k) * math.sin(t),
                0.035 * r,
                0.035 * r,
                "#F2B25E",
            )

    # 1.3 -- Vignes et sous-sol ------------------------------------------------

    def grappe(x, y, e, noire=True):
        tons = (
            ("#4E1E72", "#7E3EA8", "#C29AE2")
            if noire
            else ("#8EA82E", "#C8DA5E", "#F6FFC2")
        )
        with repere(x, y, e):
            for j, n in enumerate((4, 5, 4, 3, 2, 1)):
                for i in range(n):
                    px, py = 1.12 * (i - (n - 1) / 2), 0.98 * j
                    ovale(
                        px,
                        py,
                        0.7,
                        0.7,
                        radial(px - 0.2, py - 0.25, 0.95, tons[2], tons[1], tons[0]),
                    )
            ligne(0, -0.6, 0, -1.8, "#7E5236", 0.34)

    def cep(x, y, e, graine):
        """Pied de vigne palissé, avec ses racines dans la terre noire."""
        alea = random.Random(graine)
        with repere(x, y, e):
            for dx, dy, cx in (
                (-3.4, 7.0, -0.4),
                (2.9, 8.4, 0.9),
                (-0.6, 11.0, 0.5),
                (1.4, 6.0, 1.9),
                (-2.0, 9.6, -1.7),
            ):
                courbe(0, 0, cx, 0.5 * dy, dx, dy, "#C89A72", 0.3)
                courbe(
                    0.7 * dx,
                    0.62 * dy,
                    0.9 * dx + 0.4,
                    0.7 * dy,
                    1.3 * dx,
                    0.78 * dy,
                    "#C89A72",
                    0.18,
                )
            branche(
                [(0, 0.4), (-0.5, -2.4), (0.3, -4.8)],
                (0.85, 0.6, 0.5),
                "#5E3A2E",
                "#8E5E42",
                "#C8926A",
                graine,
            )
            ligne(-4.6, -4.4, 4.6, -4.4, rgba("#8E6E5E", 200), 0.2)
            feuillu(0, -6.4, 4.5, 2.5, "#2E6E3A", "#5EA842", "#C8E25E", alea, 1.05)
            for px, py, n in (
                (-2.7, -5.2, True),
                (2.6, -5.0, True),
                (0.0, -4.7, graine % 2 == 0),
            ):
                grappe(px, py, 0.5, n)

    def sous_sol():
        alea = random.Random(200)
        remplir(
            rect(-1, 53, 102, 44),
            degrade(0, 53, 0, 95, "#F6E2BA", "#E2C292", "#C29A72"),
        )
        for k in range(17):  # bancs de calcaire
            y = 55.6 + 2.5 * k
            courbe(
                -2,
                y,
                50,
                y + alea.uniform(-1.4, 1.4),
                102,
                y + alea.uniform(-0.6, 0.6),
                rgba(("#A87E5E", "#FFF6DC")[k % 2], 130),
                0.34,
            )
        for _ in range(nombre(170)):
            ovale(
                alea.uniform(-1, 101),
                alea.uniform(56, 95),
                alea.uniform(0.1, 0.4),
                alea.uniform(0.08, 0.2),
                rgba(alea.choice(("#A87E5E", "#FFFBEA", "#8E6A5A")), 150),
            )
        for x, y, r, a in (
            (34.3, 86, 1.0, 20),
            (69.5, 62.6, 1.0, -30),
            (34.6, 63.6, 0.9, 200),
            (99.2, 74, 1.0, 10),
        ):  # coquillages fossiles
            with repere(x, y, r, a):
                remplir(
                    trace(
                        (0, 1),
                        (-1.6, 0.2, -1.2, -0.8),
                        (0, -1.6, 1.2, -0.8),
                        (1.6, 0.2, 0, 1),
                    ),
                    "#FFF6DC",
                )
                for d in (-0.7, 0, 0.7):
                    ligne(0, 0.8, d, -0.9, "#A87E5E", 0.18)
        # Tchernoziom
        terre = [(-2, 54.4)] + zigzag(-2, 54.4, 102, 54.0, 60, 0.8, alea)[1:]
        noire = trace(
            (-2, 47.0), (30, 45.8, 60, 46.8), (84, 47.6, 102, 46.4), *terre[::-1]
        )
        remplir(noire, degrade(0, 46, 0, 55, "#4E3230", "#2E1C22", "#5E3E36"))
        with decoupe(noire):
            for _ in range(nombre(120)):
                ovale(
                    alea.uniform(-1, 101),
                    alea.uniform(47.4, 54.6),
                    alea.uniform(0.12, 0.42),
                    alea.uniform(0.1, 0.24),
                    rgba(alea.choice(("#8E6252", "#1E1218", "#C2A286")), 170),
                )
        trait(
            trace((-2, 47.0), (30, 45.8, 60, 46.8), (84, 47.6, 102, 46.4), ferme=False),
            "#6EAE46",
            1.1,
        )
        herbes(
            120,
            (-2, 46.6, 102, 47.6),
            1.7,
            ("#A8D25E", "#4E8E3E", "#D2E87E"),
            alea,
            0.1,
        )

    # 1.4 -- Galeries ----------------------------------------------------------

    def voute(x1, x2, bas, haut):
        m, n = (x1 + x2) / 2, haut + 0.36 * (x2 - x1)
        return trace(
            (x1, bas),
            (x1, n),
            (x1 + 0.04 * (x2 - x1), haut, m, haut),
            (x2 - 0.04 * (x2 - x1), haut, x2, n),
            (x2, bas),
        )

    def salle(x1, x2, bas, haut):
        """Chambre taillée dans la pierre ; renvoie son contour."""
        forme = voute(x1, x2, bas, haut)
        trait(forme, "#FFF6DC", 1.5)
        trait(forme, "#8E6250", 0.5)
        remplir(forme, degrade(0, haut, 0, bas, "#5E3230", "#9E5E42", "#D2925A"))
        return forme

    def bouteilles(pt, n, m, r, graine):
        """Culots de bouteilles couchées ; pt(u, v) place le casier."""
        alea = random.Random(graine)
        for j in range(m):
            for i in range(n):
                x, y = pt((i + 0.5 + 0.25 * (j % 2 * 2 - 1)) / n, (j + 0.5) / m)
                c = alea.choice(("#2E5E3E", "#3E7E4A", "#5E1E32", "#1E3E32", "#7E5A2E"))
                ovale(x, y, r, r, c)
                ovale(x - 0.28 * r, y - 0.3 * r, 0.3 * r, 0.3 * r, rgba("#FFF2C2", 200))

    def lampe(x, y, e, alpha=235):
        halo(x, y, 7 * e, 6 * e, "#FFE28E", alpha)
        remplir(
            trace(
                (x - 0.9 * e, y),
                (x - 0.4 * e, y - 1.0 * e),
                (x + 0.4 * e, y - 1.0 * e),
                (x + 0.9 * e, y),
            ),
            "#3E2A2E",
        )
        ovale(x, y + 0.2 * e, 0.62 * e, 0.6 * e, "#FFFBD9")

    def chai():
        """Foudres de chêne géants."""
        with decoupe(salle(2.4, 32.4, 91.6, 58.6)):
            lampe(17.4, 63.4, 1.2)
            for x, y, r in ((25.4, 72.6, 4.6), (9.8, 71.4, 4.4)):
                foudre(x, y, r)
            remplir(
                rect(0, 77.4, 36, 1.5), degrade(0, 77.4, 0, 79, "#C88A56", "#6E3E32")
            )
            remplir(rect(0, 90.2, 36, 3), degrade(0, 90, 0, 92, "#B87E56", "#6E4238"))
            foudre(11.2, 84.2, 6.3)
            foudre(25.6, 84.8, 5.6)
            passant(18.6, 91.0, 1.2, "#FFFFFF", "#3E2E4E", "#E2AE8A", "#2E2230")

    def foudre(x, y, r):
        for s in (-1, 1):
            remplir(
                trace(
                    (x + 0.34 * r * s, y + 0.86 * r),
                    (x + 0.9 * r * s, y + 0.5 * r),
                    (x + 1.0 * r * s, y + 1.06 * r),
                    (x + 0.34 * r * s, y + 1.06 * r),
                ),
                "#5E3230",
            )
        ovale(x, y, 1.04 * r, 1.04 * r, "#3E1E22")
        ovale(x, y, r, r, "#8E8A96")
        ovale(
            x,
            y,
            0.93 * r,
            0.93 * r,
            radial(x - 0.3 * r, y - 0.4 * r, 1.6 * r, "#FFD292", "#D2925A", "#8E4E32"),
        )
        disque = QPainterPath()
        disque.addEllipse(QPointF(x, y), 0.93 * r, 0.93 * r)
        with decoupe(disque):
            for k in range(-5, 6):
                ligne(
                    x + 0.17 * r * k,
                    y - r,
                    x + 0.17 * r * k,
                    y + r,
                    rgba("#6E3A2E", 170),
                    0.035 * r,
                )
            remplir(
                rect(x - r, y - 0.16 * r, 2 * r, 0.3 * r),
                degrade(0, y - 0.16 * r, 0, y + 0.14 * r, "#F2B26E", "#A8623E"),
            )
            remplir(rect(x - r, y + 0.52 * r, 2 * r, 0.2 * r), "#B8703E")
        grappe(x, y - 0.62 * r, 0.1 * r, True)
        ovale(x, y + 0.32 * r, 0.1 * r, 0.1 * r, "#F2CE6E")
        ligne(x, y + 0.32 * r, x, y + 0.56 * r, "#C8923E", 0.09 * r)

    def rue():
        """Galerie bordée de casiers, avec une voiture qui remonte la rue."""
        vx, vy = 52.0, 73.0

        def cadre(s):
            return voute(vx - 16.2 * s, vx + 16.2 * s, vy + 18.6 * s, vy - 16.8 * s)

        with decoupe(salle(35.8, 68.2, 91.6, 56.2)):
            for k in range(9):
                s = 1.06 * 0.76**k
                c = mix("#8E4E3A", "#FFD28A", k / 9)
                remplir(cadre(s), c if k % 2 else mix(c, "#3E1E22", 0.24))
            halo(vx, vy, 5, 5, "#FFF2C2", 255)
            remplir(
                trace(
                    (vx - 16.2, vy + 19),
                    (vx - 1.2, vy + 1.4),
                    (vx + 1.2, vy + 1.4),
                    (vx + 16.2, vy + 19),
                ),
                degrade(0, vy, 0, 92, "#FFE8B2", "#D29A6A", "#A8683E"),
            )
            ligne(vx, vy + 2, vx, vy + 19, rgba("#FFFBEA", 130), 0.3)
            for k in range(5 if detail else 3):
                s1, s2 = 1.0 * 0.66**k, 1.0 * 0.66 ** (k + 0.84)
                for cote in (-1, 1):

                    def pt(u, v, s1=s1, s2=s2, cote=cote):
                        s = s1 + (s2 - s1) * u
                        return vx + 16.0 * s * cote, vy + (14.6 - 21.0 * v) * s

                    def loge(v1, v2, pt=pt):
                        a, b, c, d = (
                            pt(0, v1),
                            pt(0, v2 - 0.1),
                            pt(1, v2 - 0.1),
                            pt(1, v1),
                        )
                        m = pt(0.5, v2 + 0.03)
                        return trace(a, b, (*m, *c), d)

                    for v1, v2 in ((0.0, 0.47), (0.53, 1.0)):
                        remplir(loge(v1, v2), "#3E1A22")
                        bouteilles(
                            lambda u, v, v1=v1, v2=v2, pt=pt: pt(
                                0.06 + 0.88 * u, v1 + 0.02 + (v2 - v1 - 0.06) * v
                            ),
                            4,
                            5 if k < 3 else 3,
                            0.62 * (s1 + s2) / 2 * (1 if k < 3 else 1.4),
                            10 * k + cote,
                        )
            for k in range(4):
                s = 0.92 * 0.62**k
                lampe(vx, vy - 13.4 * s, 0.86 * s)
            voiture(vx, 90.0, 0.86)

    def voiture(x, y, e):
        """Petite voiture rouge vue de face, phares allumés."""
        with repere(x, y, e):
            halo(0, 0.3, 9, 1.3, "#3E1A22", 220)
            for s in (-1, 1):
                remplir(rect(4.9 * s - 1.1, -2.6, 2.2, 3.1), "#1E161E")
            remplir(
                trace(
                    (-4.8, -6.4),
                    (-4.0, -10.6, -3.0, -10.8),
                    (0, -11.4, 3.0, -10.8),
                    (4.0, -10.6, 4.8, -6.4),
                ),
                degrade(-5, 0, 5, 0, "#FF6E5E", "#C81E32"),
            )
            remplir(
                trace(
                    (-3.9, -6.6),
                    (-3.2, -9.7, -2.6, -9.9),
                    (0, -10.3, 2.6, -9.9),
                    (3.2, -9.7, 3.9, -6.6),
                ),
                degrade(0, -10, 0, -6, "#5E8EC2", "#1E2E5E"),
            )
            for px, c in ((-1.7, "#8E5236"), (1.7, "#E2C25E")):
                ovale(px, -7.6, 0.86, 0.95, "#F2C29A")
                remplir(
                    trace(
                        (px - 0.95, -7.7),
                        (px - 0.8, -9.0, px, -8.9),
                        (px + 0.8, -9.0, px + 0.95, -7.7),
                        (px, -8.3, px - 0.95, -7.7),
                    ),
                    c,
                )
            ligne(-2.9, -7.1, -1.8, -9.6, rgba("#FFFFFF", 130), 0.4)
            caisse = trace(
                (-6.0, -1.0),
                (-6.6, -5.6, -5.0, -6.5),
                (0, -7.4, 5.0, -6.5),
                (6.6, -5.6, 6.0, -1.0),
                (0, -0.4, -6.0, -1.0),
            )
            remplir(caisse, degrade(-6, 0, 6, 0, "#FF7E6E", "#E22E3E", "#A8142E"))
            courbe(-4.6, -5.6, 0, -6.4, 4.6, -5.6, rgba("#FFFFFF", 170), 0.3)
            remplir(
                trace((-2.4, -4.6), (2.4, -4.6), (2.0, -2.6), (-2.0, -2.6)), "#2E1E2A"
            )
            for k in range(4):
                ligne(-2.1, -4.2 + 0.46 * k, 2.1, -4.2 + 0.46 * k, "#D2D2DE", 0.16)
            remplir(
                rect(-6.2, -1.9, 12.4, 1.0),
                degrade(0, -1.9, 0, -0.9, "#FFFFFF", "#A2A2B2"),
            )
            for s in (-1, 1):
                halo(4.2 * s, -4.0, 5.4, 4.6, "#FFF6C2", 235)
                ovale(4.2 * s, -4.0, 1.3, 1.3, "#E2E2EA")
                ovale(4.2 * s, -4.0, 1.0, 1.0, "#FFFFFF")

    def degustation():
        """Salle voûtée où l'on goûte le vin."""
        with decoupe(salle(71.6, 98.0, 91.6, 59.4)):
            for x in (74.0, 82.0, 90.0):
                for y in (66.0, 74.4):
                    loge = voute(x, x + 6.4, y + 7.4, y - 0.4)
                    remplir(loge, "#3E1A22")
                    with decoupe(loge):
                        bouteilles(
                            lambda u, v, x=x, y=y: (
                                x + 0.4 + 5.6 * u,
                                y + 7.2 - 6.4 * v,
                            ),
                            4,
                            5,
                            0.62,
                            int(x + y),
                        )
            lampe(84.8, 63.8, 1.1, 255)
            remplir(rect(70, 90.2, 30, 3), degrade(0, 90, 0, 92, "#C28A5E", "#6E4238"))
            sommeliere(78.6, 91.0, 1.12)
            table(91.4, 91.0)

    def sommeliere(x, y, e):
        """Chemise ie brodée, jupe tissée, un verre de rouge à la main."""
        peau, tresse = "#F2C4A0", "#7E4A2A"
        with repere(x, y, e):
            halo(0, 0.2, 4.4, 0.7, "#3E1A22", 190)
            for s in (-1, 1):
                remplir(
                    trace(
                        (0.4 * s, -1.4), (0.4 * s, 0.2), (2.0 * s, 0.2), (1.5 * s, -1.4)
                    ),
                    "#5E2A22",
                )
            jupe = trace(
                (-2.2, -9.4),
                (-3.6, -5, -3.9, -1.1),
                (0, -0.4, 3.9, -1.1),
                (3.6, -5, 2.2, -9.4),
            )
            remplir(jupe, degrade(-4, 0, 4, 0, "#4E2A4E", "#2A1A32"))
            with decoupe(jupe):
                for yy, c in ((-1.9, "#D2303E"), (-2.9, "#FFC83E"), (-3.7, "#2E9E6E")):
                    courbe(-4, yy, 0, yy + 0.7, 4, yy, c, 0.46)
                remplir(rect(-1.4, -9.6, 2.8, 9.4), "#D2303E")
                for k in range(5):
                    remplir(
                        trace(
                            (-1.2, -8.2 + 1.6 * k),
                            (0, -8.9 + 1.6 * k),
                            (1.2, -8.2 + 1.6 * k),
                            (0, -7.5 + 1.6 * k),
                        ),
                        ("#FFE8B2", "#1E1A32")[k % 2],
                    )
            remplir(
                trace(
                    (-2.0, -14.2),
                    (0, -15.2, 2.0, -14.2),
                    (2.4, -11.6, 2.1, -9.0),
                    (-2.1, -9.0),
                    (-2.4, -11.6, -2.0, -14.2),
                ),
                "#FFFFFF",
            )
            remplir(
                ruban(
                    lisser([(1.7, -13.6), (4.0, -12.2), (6.2, -14.4)], 8),
                    (1.15, 1.2, 0.72),
                ),
                degrade(1, 0, 6, 0, "#FFFFFF", "#E8DEE8"),
            )
            remplir(
                ruban(
                    lisser([(-1.7, -13.6), (-3.8, -11.4), (-2.4, -9.2)], 8),
                    (1.15, 1.2, 0.72),
                ),
                degrade(-4, 0, -1, 0, "#FFFFFF", "#E8DEE8"),
            )
            for k in range(4):  # broderies
                ovale(
                    2.3 + 0.72 * k,
                    -12.9 + (0.36, 0.5, 0.1, -0.5)[k],
                    0.32,
                    0.32,
                    ("#D2303E", "#1E1A32")[k % 2],
                )
                ovale(
                    -2.5 - 0.3 * (k % 3),
                    -12.8 + 0.8 * k,
                    0.32,
                    0.32,
                    ("#D2303E", "#1E1A32")[k % 2],
                )
                ligne(
                    0,
                    -13.8 + 1.1 * k,
                    0,
                    -13.3 + 1.1 * k,
                    ("#D2303E", "#1E1A32")[k % 2],
                    0.6,
                )
            remplir(rect(-2.2, -9.6, 4.4, 0.9), "#D2303E")
            remplir(rect(-0.6, -16.2, 1.2, 1.8), peau)
            ovale(0, -17.6, 1.85, 2.1, peau)
            remplir(
                trace(
                    (-2.0, -17.0),
                    (-2.3, -20.2, 0, -20.1),
                    (2.3, -20.2, 2.0, -17.0),
                    (1.2, -18.8, -0.2, -19.0),
                    (-1.4, -18.6, -2.0, -17.0),
                ),
                tresse,
            )
            remplir(
                ruban(
                    lisser([(-1.7, -17.6), (-2.5, -15.0), (-1.9, -12.0)], 7),
                    (0.62, 0.58, 0.3),
                ),
                tresse,
            )
            for k in range(6):
                ovale(
                    -1.8 + 0.72 * k,
                    -19.4 - 0.36 * math.sin(k * math.pi / 5),
                    0.42,
                    0.42,
                    ("#E2303E", "#FFFFFF", "#FFC83E")[k % 3],
                )
            for s in (-1, 1):
                ovale(0.75 * s, -17.5, 0.2, 0.24, "#2A1A24")
                ovale(1.15 * s, -16.8, 0.36, 0.22, rgba("#F28A7E", 170))
            courbe(-0.5, -16.5, 0, -16.1, 0.5, -16.5, "#C83E4E", 0.22)
            ovale(6.3, -14.6, 0.56, 0.56, peau)  # verre
            ligne(6.5, -14.8, 6.7, -12.6, "#F2FAFF", 0.2)
            ligne(5.9, -12.5, 7.5, -12.6, "#F2FAFF", 0.26)
            coupe = trace(
                (5.2, -19.0), (4.9, -15.2, 6.5, -14.9), (8.0, -15.2, 7.7, -19.0)
            )
            remplir(coupe, rgba("#FFFFFF", 90))
            remplir(
                trace(
                    (5.05, -17.4), (5.0, -15.2, 6.5, -14.9), (7.9, -15.2, 7.85, -17.4)
                ),
                degrade(5, 0, 8, 0, "#E22E4E", "#8E0E32"),
            )
            trait(coupe, rgba("#FFFFFF", 230), 0.18)

    def table(x, y):
        remplir(
            trace(
                (x - 3.6, y),
                (x - 4.4, y - 3.4, x - 3.6, y - 7.0),
                (x + 3.6, y - 7.0),
                (x + 4.4, y - 3.4, x + 3.6, y),
            ),
            degrade(x - 4, 0, x + 4, 0, "#E2A86E", "#A8623E", "#6E3A2E"),
        )
        for yy in (-1.4, -5.6):
            courbe(x - 3.9, y + yy, x, y + yy + 0.6, x + 3.9, y + yy, "#5E5666", 0.7)
        remplir(rect(x - 5.2, y - 7.8, 10.4, 1.0), "#FFF6E6")
        for k in range(9):
            remplir(
                trace(
                    (x - 5.2 + 1.16 * k, y - 6.8),
                    (x - 4.62 + 1.16 * k, y - 5.9),
                    (x - 4.04 + 1.16 * k, y - 6.8),
                ),
                ("#D2303E", "#FFF6E6")[k % 2],
            )
        remplir(
            trace(
                (x - 3.2, y - 7.8),
                (x - 3.2, y - 11.6),
                (x - 3.1, y - 12.8, x - 2.5, y - 13.2),
                (x - 2.5, y - 15.2),
                (x - 1.5, y - 15.2),
                (x - 1.5, y - 13.2),
                (x - 0.9, y - 12.8, x - 0.8, y - 11.6),
                (x - 0.8, y - 7.8),
            ),
            degrade(x - 3.2, 0, x - 0.8, 0, "#5E9E62", "#1E4E32"),
        )
        remplir(rect(x - 3.2, y - 11.2, 2.4, 2.2), "#FFF2D2")
        grappe(x - 2.0, y - 10.8, 0.24, True)
        remplir(
            trace((x + 0.6, y - 7.8), (x + 1.2, y - 10.4, x + 4.4, y - 7.8)), "#FFD23E"
        )
        for px in (1.5, 2.5):
            ovale(x + px, y - 8.4, 0.24, 0.2, "#D2982E")

    # 1.5 -- Cigogne -----------------------------------------------------------

    def aile(x, y, angle, e, ombre):
        blanc = "#D9E2F2" if ombre else "#FFFFFF"
        with repere(x, y, e, angle):
            for k in range(9):
                plume(
                    10.4 - 0.7 * k,
                    0.2,
                    -4 - 8.6 * k,
                    13.0 - 0.56 * k,
                    1.12,
                    ("#22202E", "#3A3748")[k % 2],
                    "#6E6A7E",
                )
            for k in range(8):
                plume(
                    8.4 - 1.08 * k,
                    0.2,
                    -76 - 3.6 * k,
                    8.0,
                    1.1,
                    ("#22202E", "#3A3748")[k % 2],
                    "#6E6A7E",
                )
            for k in range(10):
                plume(
                    11.0 - 1.12 * k,
                    0.4,
                    -40 - 5.8 * k,
                    5.4,
                    1.0,
                    (blanc, mix(blanc, "#A8B8D8", 0.3))[k % 2],
                )
            remplir(
                ruban(
                    lisser([(-0.8, 0), (5.4, 1.2), (11.6, 0), (14.0, -1.2)], 8),
                    (1.9, 1.7, 1.1, 0.2),
                ),
                blanc,
            )

    def cigogne(x, y, e, sens):
        rouge = "#F2502E"
        with repere(x, y, e, 0, sens):
            aile(2.6, -2.0, -58, 0.95, True)
            for dy in (0, 0.9):  # pattes tendues vers l'arrière
                ligne(-7.0, -0.4 + dy, -20.0, 1.8 + dy, rouge, 0.62)
                for a in (-0.7, 0.1, 0.8):
                    ligne(-20.0, 1.8 + dy, -22.4, 2.0 + dy + a, rouge, 0.36)
            for k in range(5):
                plume(-7.0, -0.6, 190 - 7 * k, 5.4, 1.1, ("#FFFFFF", "#D9E2F2")[k % 2])
            remplir(
                ruban(
                    lisser([(4.0, -1.4), (9.0, -2.4), (13.0, -5.0), (16.4, -5.6)], 9),
                    (3.0, 1.9, 1.2, 1.1),
                ),
                degrade(0, -7, 0, 1, "#FFFFFF", "#DDE5F4"),
            )
            remplir(
                trace(
                    (-8.6, -1.2),
                    (-3, -5.0, 3.6, -4.2),
                    (8.6, -3.4, 8.0, -0.6),
                    (4.0, 3.0, -2.4, 2.0),
                    (-6.6, 1.2, -8.6, -1.2),
                ),
                degrade(0, -5, 0, 2.6, "#FFFFFF", "#FFFFFF", "#C8D4EA"),
            )
            ovale(16.8, -5.7, 1.75, 1.5, "#FFFFFF")
            remplir(
                trace((17.8, -6.6), (22, -5.6, 26.6, -3.8), (21.6, -4.2, 17.8, -4.7)),
                degrade(17, 0, 26, 0, "#FF7E3E", "#E23A26"),
            )
            ligne(18.0, -5.5, 25.0, -4.2, rgba("#8E1E1E", 170), 0.16)
            ovale(17.3, -6.0, 0.5, 0.42, "#1E1A26")
            ovale(17.4, -6.15, 0.15, 0.15, "#FFFFFF")
            courbe(24.0, -4.0, 24.4, -3.0, 24.2, -2.2, "#7E5236", 0.4)
            feuille(24.2, -3.0, 150, 4.0, 1.4, "#5EA848", "#C2E27E")
            grappe(24.2, -1.4, 1.02, True)
            aile(0.8, -2.8, -108, 1.04, False)

    # 1.6 -- Frise et drapeau --------------------------------------------------

    def frise():
        """Tapis à roses et cordons rouge et blanc du mărțișor."""
        remplir(rect(-1, 93.4, 102, 8), "#1E1420")
        for y in (93.8, 100.0):
            for k in range(68):
                ligne(
                    -1 + 1.5 * k,
                    y + 0.3,
                    -0.1 + 1.5 * k,
                    y - 0.3,
                    ("#E2202E", "#FFFFFF")[k % 2],
                    0.62,
                )
        p = 9.4
        for k in range(12):
            x = 0.6 + p * k
            for a in (18, 162, -18, -162):
                feuille(x, 97.0, a, 3.5, 0.72, "#4EA252", "#A8D88E")
            corolle(x, 97.0, 2.2, 7, 10, "#E23E5E", "#FF9EB2", 0.6, 0.0, 0.95)
            corolle(x, 97.0, 1.2, 5, 40, "#FF8EA2", "#FFE2E6", 0.6, 0.0, 0.95)
            ovale(x + p / 2, 97.0, 0.62, 0.62, "#FFC83E")
            for s in (-1, 1):
                ovale(x + p / 2, 97.0 + 1.5 * s, 0.4, 0.4, "#FFFFFF")

    def drapeau():
        l, h = 22.0, 11.0
        with cadre_drapeau(l, h):
            for k, c in enumerate(("#0046AE", "#FFD200", "#CC092F")):
                remplir(rect(k * l / 3, 0, l / 3 + 0.05, h), c)
            with repere(l / 2, h / 2, 0.72):  # aigle portant l'écu à l'aurochs
                brun, noir = "#A77B5B", "#3E2A22"
                for s in (-1, 1):
                    aile_h = trace(
                        (0.8 * s, -1.9),
                        (2.2 * s, -3.6, 2.9 * s, -3.0),
                        (3.2 * s, 0.4, 2.2 * s, 2.7),
                        (1.4 * s, 1.6, 0.8 * s, 1.2),
                    )
                    remplir(aile_h, brun)
                    trait(aile_h, noir, 0.16)
                remplir(
                    trace((-0.7, 1.6), (-1.1, 4.2), (0, 3.6), (1.1, 4.2), (0.7, 1.6)),
                    brun,
                )
                remplir(
                    trace(
                        (-0.8, -1.6),
                        (-0.7, -3.8, 0.1, -3.9),
                        (1.0, -3.7),
                        (0.5, -3.1),
                        (0.8, -1.6),
                    ),
                    brun,
                )
                remplir(rect(-1.4, -1.9, 2.8, 1.7), "#CC092F")
                remplir(
                    trace(
                        (-1.4, -0.3),
                        (1.4, -0.3),
                        (1.4, 0.8),
                        (1.2, 1.9, 0, 2.3),
                        (-1.2, 1.9, -1.4, 0.8),
                    ),
                    "#0046AE",
                )
                remplir(
                    trace((-0.55, -0.7), (0.55, -0.7), (0.3, 1.0), (-0.3, 1.0)),
                    "#FFD200",
                )
                for s in (-1, 1):
                    courbe(0.4 * s, -0.6, 1.0 * s, -0.8, 0.8 * s, -1.5, "#FFD200", 0.2)

    # 1.7 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        orhei()
        coteaux()
        sous_sol()
        for x, e, g in (
            (4.4, 0.92, 2),
            (15.4, 0.98, 3),
            (26.6, 0.96, 4),
            (37.8, 1.0, 5),
            (49.2, 0.98, 6),
            (60.6, 1.0, 7),
            (72.0, 0.98, 8),
        ):
            cep(x, 47.4, e, g)
        for x, h, r, d in (
            (82.0, 11.4, 3.3, -0.6),
            (99.0, 13.0, 3.5, -0.4),
            (90.6, 14.6, 4.2, 0.5),
        ):
            tournesol(x, 47.6, h, r, d)
        chai()
        rue()
        degustation()
        cigogne(76.0, 22.4, 0.86, -1)
        frise()
        assombrir_bords("#3E1E2E", 80)
        drapeau()
    finally:
        painter.restore()
