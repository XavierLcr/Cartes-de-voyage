################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.138 – Malaisie                                                           #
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


def draw_malaysia_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    Matin de fête aux portes de Kuala Lumpur : les 272 marches arc-en-ciel des grottes de
    Batu grimpent vers leur falaise calcaire à côté du Murugan doré de 42,7 mètres, les
    tours Petronas percent la canopée et un « wau bulan », cerf-volant lune du Kelantan,
    prend le vent. Au premier plan, une femelle tapir de Malaisie et son petit, rayé comme
    une pastèque jusqu'à six mois environ, passent devant une rafflésie, plus grande fleur
    du monde. La frise imite un songket broché d'or.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (29, 35)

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

    # 1.2 -- Ciel et ville -----------------------------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 70),
            degrade(0, 0, 0, 62, "#0E62B2", "#3EA2DE", "#9EE2EA", "#FFF2C2", "#FFD28E"),
        )
        x, y = SOLEIL
        halo(x, y, 40, 34, "#FFF2B2", 200)
        rayons(x, y, 24, 84, "#FFFFFF", 46)
        halo(x, y, 14, 14, "#FFFBD6", 240)
        ovale(x, y, 5.6, 5.6, radial(x, y, 5.6, "#FFFFFF", "#FFFBD8", "#FFDC7E"))
        alea = random.Random(1957)
        for px, py, l, h in (
            (12, 26, 8, 2.6),
            (63, 10, 9, 3.0),
            (92, 6, 10, 3.2),
            (4, 45, 9, 2.6),
        ):
            nuage(px, py, l, h, "#FFFFFF", "#FFEFD8", "#A2CEE8", alea, 24)

    def tours_petronas(x, y, e):
        """Les jumelles et leur passerelle, aux 41e et 42e étages."""
        clair, acier, ombre = "#F6FFFF", "#9EC6DA", "#4E7EA6"
        with repere(x, y, e):
            halo(0, -22, 14, 26, "#FFFFFF", 120)
            for s in (-1, 1):
                cx = 6.4 * s
                haut = 0.0
                for l, h in (
                    (4.2, 25.0),
                    (3.5, 5.4),
                    (2.8, 4.2),
                    (2.0, 3.0),
                    (1.3, 2.2),
                ):
                    remplir(
                        rect(cx - l, -haut - h, 2 * l, h),
                        degrade(cx - l, 0, cx + l, 0, clair, acier, "#7EAAC6", ombre),
                    )
                    n = int(h / 0.86)
                    for k in range(n):
                        yy = -haut - h + 0.86 * k + 0.4
                        ligne(cx - l, yy, cx + l, yy, rgba("#2E5E8E", 130), 0.3)
                    for k in range(-2, 3):
                        ligne(
                            cx + 0.4 * k * l,
                            -haut - h,
                            cx + 0.4 * k * l,
                            -haut,
                            rgba("#FFFFFF" if k < 1 else "#2E5E8E", 120),
                            0.14,
                        )
                    haut += h
                    remplir(rect(cx - 1.06 * l, -haut - 0.3, 2.12 * l, 0.6), clair)
                remplir(
                    trace(
                        (cx - 0.7, -haut),
                        (cx - 0.12, -haut - 7.4),
                        (cx + 0.12, -haut - 7.4),
                        (cx + 0.7, -haut),
                    ),
                    degrade(cx - 0.7, 0, cx + 0.7, 0, clair, ombre),
                )
                ovale(cx, -haut - 3.0, 0.75, 0.7, clair)
            for yy in (-17.4, -15.8):
                ligne(-2.6, yy, 2.6, yy, "#D8F2FA", 1.0)
                ligne(-2.6, yy + 0.5, 2.6, yy + 0.5, ombre, 0.24)
            for s in (-1, 1):
                ligne(0, -15.6, 2.6 * s, -10.4, "#D8F2FA", 0.4)
            remplir(
                rect(-13, -4.4, 26, 5), degrade(0, -4.4, 0, 0, "#E2F2F6", "#8EB2CA")
            )

    def wau_bulan(x, y, e, angle):
        """Cerf-volant lune, découpé et brodé de rinceaux."""
        rouge, or_, vert, nuit = "#D8203E", "#FFD24E", "#1E8E6E", "#3E1238"
        courbe(
            x + 1.0 * e,
            y + 3 * e,
            x + 6,
            y + 34,
            x + 15.4,
            y + 58.0,
            rgba("#FFFFFF", 200),
            0.16,
        )
        with repere(x, y, e, angle):
            ligne(0, -9.4, 0, 12.0, "#8E5A32", 0.6)
            lune = trace(
                (-8.6, 3.4),
                (-7.0, 13.6, 0, 13.8),
                (7.0, 13.6, 8.6, 3.4),
                (5.4, 9.0, 0, 9.0),
                (-5.4, 9.0, -8.6, 3.4),
            )
            voile = trace(
                (-13.6, -2.6),
                (-7.0, -8.0, 0, -8.0),
                (7.0, -8.0, 13.6, -2.6),
                (7.0, 2.0, 0, 2.2),
                (-7.0, 2.0, -13.6, -2.6),
            )
            tete = trace(
                (0, -12.6), (2.0, -9.6, 1.5, -7.6), (-1.5, -7.6), (-2.0, -9.6, 0, -12.6)
            )
            for forme in (lune, voile, tete):
                remplir(forme, degrade(-10, -8, 10, 12, "#FF5E4E", rouge, "#9E1242"))
                trait(forme, or_, 0.7)
            with decoupe(voile):
                for s in (-1, 1):
                    corolle(6.0 * s, -3.0, 2.3, 6, 0, or_, "#FFF2C2", 0.4)
                    corolle(6.0 * s, -3.0, 1.2, 6, 30, vert, "#8EF2B2", 0.4)
                    for k in range(3):
                        courbe(
                            8.4 * s,
                            -3 + 0.2 * k,
                            (10.0 + k) * s,
                            -5.4 + 2.4 * k,
                            (11.6 + 0.2 * k) * s,
                            -2.8,
                            or_,
                            0.26,
                        )
                        feuille(
                            2.6 * s,
                            -2.8,
                            -90 + 60 * k * s + 90 * s,
                            1.9,
                            0.9,
                            vert,
                            or_,
                        )
            corolle(0, -3.0, 2.0, 8, 0, "#FFFFFF", or_, 0.36)
            ovale(0, -3.0, 0.6, 0.6, rouge)
            for k in range(9):
                a = math.pi * (0.14 + 0.09 * k)
                px, py = 7.4 * math.cos(a), 3.6 + 7.9 * math.sin(a)
                corolle(px, py, 0.95, 5, 20 * k, or_ if k % 2 else "#FFFFFF", vert, 0.4)
            for px, py in ((-13.6, -2.6), (13.6, -2.6), (-8.6, 3.4), (8.6, 3.4)):
                for k in range(6):
                    courbe(
                        px,
                        py,
                        px + 0.3 * (k - 2.5),
                        py + 2.4,
                        px + 0.6 * (k - 2.5) - 0.6,
                        py + 5.0,
                        ("#FF8E9E", or_, "#D8203E")[k % 3],
                        0.3,
                    )
                ovale(px, py, 0.5, 0.5, nuit)

    # 1.3 -- Grottes de Batu ---------------------------------------------------

    def falaise():
        alea = random.Random(400)
        contour = trace(
            (57.4, 74),
            (59.0, 52, 61.0, 44),
            (62.6, 36, 66.4, 31.4),
            (70.4, 24, 76, 22.6),
            (83, 15.6, 90, 17.0),
            (97, 14.4, 104, 12.0),
            (104, 74),
        )
        remplir(
            contour, degrade(58, 0, 100, 0, "#FFF2DC", "#E2C6AE", "#C29E96", "#8E7486")
        )
        with decoupe(contour):
            for _ in range(nombre(120)):  # coulures du calcaire
                x, y = alea.uniform(58, 102), alea.uniform(14, 64)
                courbe(
                    x,
                    y,
                    x + alea.uniform(-0.6, 0.6),
                    y + 3,
                    x + alea.uniform(-0.4, 0.8),
                    y + alea.uniform(4, 9),
                    rgba(
                        alea.choice(("#7E5E6E", "#FFFFFF", "#D88E5E", "#5E4A62")), 120
                    ),
                    alea.uniform(0.2, 0.7),
                )
            for x, y, rx, ry in ((88, 25, 4.6, 3.4), (97.4, 31, 3.0, 4.4)):
                ovale(x, y, rx, ry, rgba("#4E3A56", 150))
                ovale(x + 0.4, y + 1.0, 0.8 * rx, 0.7 * ry, rgba("#2A1E3A", 150))
        # Grotte-cathédrale
        remplir(
            trace((63.0, 43.0), (62.8, 33.6, 68.8, 31.0), (75.4, 30.6, 76.0, 43.0)),
            degrade(0, 31, 0, 43, "#2A1A3E", "#4E2E56", "#C2726E"),
        )
        for k in range(7):
            x = 64.8 + 1.7 * k
            remplir(
                trace(
                    (x - 0.6, 34.6 - 1.7 * math.sin(math.pi * (k + 0.8) / 7.6)),
                    (x, 37.4 - 0.7 * (k % 3)),
                    (x + 0.6, 34.6 - 1.7 * math.sin(math.pi * (k + 0.8) / 7.6)),
                ),
                "#D8B6A6",
            )
        for x, y, rx, ry in (
            (62, 46, 3.4, 3.0),
            (66.4, 30, 3.6, 2.4),
            (72, 24.4, 5.0, 2.8),
            (80, 20.4, 5.4, 3.2),
            (89, 16.4, 6.0, 3.2),
            (98, 13.4, 6.0, 3.6),
            (82, 30.6, 3.4, 2.2),
            (79.6, 39, 3.0, 2.8),
            (94, 39, 4.0, 3.0),
            (100, 44, 4.4, 4.4),
        ):
            feuillu(x, y, rx, ry, "#0E5E4A", "#2E8E4E", "#9ED85E", alea, 0.6)

    def escalier():
        """272 marches repeintes en 2018."""
        tons = (
            "#E2283E",
            "#FF8E2E",
            "#FFD23E",
            "#3EB26E",
            "#2EA2D8",
            "#5E4EC2",
            "#E24E9E",
            "#3ED2C2",
        )
        n = 34 if detail else 17

        def cote(t):  # t = 0 en bas, 1 en haut
            return 69.6 - 27.0 * t, 60.6 + 3.8 * t, 77.8 - 3.0 * t

        for k in range(n):
            y1, a1, b1 = cote(k / n)
            y2, a2, b2 = cote((k + 1) / n)
            c = tons[(k * 8 // n + (k // 2) * 3) % 8]
            remplir(
                trace((a1, y1), (a2, y2), (b2, y2), (b1, y1)),
                degrade(
                    a1, 0, b1, 0, mix(c, "#FFFFFF", 0.25), c, mix(c, "#2A1A4E", 0.25)
                ),
            )
            ligne(a1, y1, b1, y1, rgba("#2A1A4E", 110), 0.16)
            ligne(a2, y2 + 0.1, b2, y2 + 0.1, rgba("#FFFFFF", 130), 0.12)
        for j in range(4):
            (y1, a1, b1), (y2, a2, b2) = cote(0), cote(1)
            xa, xb = a1 + (b1 - a1) * j / 3, a2 + (b2 - a2) * j / 3
            ligne(xa, y1 - 0.8, xb, y2 - 0.6, "#FFFFFF", 0.62 if j in (0, 3) else 0.4)
        for t, u, h, b in (
            (0.10, 0.2, "#FFC23E", "#C22E6E"),
            (0.18, 0.78, "#FFFFFF", "#2E5EA2"),
            (0.34, 0.44, "#3EB28E", "#5E2E6E"),
            (0.5, 0.86, "#FF7E4E", "#3E3E6E"),
            (0.62, 0.2, "#FFFFFF", "#C23E3E"),
            (0.78, 0.6, "#FFD23E", "#2E6E5E"),
        ):
            y, a, c = cote(t)
            passant(
                a + (c - a) * u,
                y - 0.1,
                0.62 - 0.26 * t,
                h,
                b,
                "#8E5A3E",
                "#2A1A2E",
                False,
            )
        # Porche d'entrée
        for x in (59.6, 78.8):
            remplir(
                rect(x - 1.5, 61.0, 3.0, 9.0),
                degrade(x - 1.5, 0, x + 1.5, 0, "#FFE28E", "#FF9E5E", "#C24E6E"),
            )
            for k, c in enumerate(("#2EA2D8", "#E2283E", "#3EB26E", "#FFD23E")):
                l = 2.0 - 0.4 * k
                remplir(rect(x - l, 59.4 - 1.5 * k, 2 * l, 1.7), c)
                for i in (-1, 0, 1):
                    ovale(x + 0.6 * l * i, 60.2 - 1.5 * k, 0.24, 0.34, "#FFF6D6")
            ovale(x, 53.6, 0.6, 0.8, "#FFC23E")

    def murugan(x, y, e):
        """Statue dorée de Murugan, la lance « vel » à la main."""
        clair, or_, brun, ombre = "#FFF6B2", "#FFC62E", "#D88E1E", "#8E4E1E"
        with repere(x, y, e):
            remplir(
                rect(-7.4, -3.4, 14.8, 4.0),
                degrade(-7, 0, 7, 0, "#FFF6EA", "#D8B6B2", "#8E6E86"),
            )
            remplir(
                rect(-6.0, -5.4, 12.0, 2.2), degrade(-6, 0, 6, 0, "#E2566E", "#A82E5E")
            )
            for k in range(9):
                ovale(-5.2 + 1.3 * k, -4.3, 0.42, 0.52, or_)
            ligne(-6.9, -5.4, -6.9, -36.4, ombre, 0.9)  # lance
            ligne(-7.05, -5.4, -7.05, -36.4, clair, 0.34)
            remplir(
                trace(
                    (-6.9, -43.4),
                    (-4.4, -39.4, -5.2, -37.2),
                    (-6.9, -35.4),
                    (-8.6, -37.2),
                    (-9.4, -39.4, -6.9, -43.4),
                ),
                degrade(-9, 0, -5, 0, clair, or_, brun),
            )
            for s in (-1, 1):  # écharpe tombante
                remplir(
                    trace(
                        (3.6 * s, -22),
                        (6.4 * s, -16, 5.0 * s, -5.6),
                        (3.6 * s, -5.6),
                        (3.8 * s, -14, 2.6 * s, -20),
                    ),
                    degrade(-6, 0, 6, 0, or_, brun),
                )
            jupe = trace(
                (-3.4, -21.6),
                (-4.9, -14, -4.0, -5.4),
                (-0.3, -5.4),
                (0, -12),
                (0.3, -5.4),
                (4.0, -5.4),
                (4.9, -14, 3.4, -21.6),
            )
            remplir(jupe, degrade(-4.4, 0, 4.4, 0, clair, or_, brun))
            for k in range(6):
                for s in (-1, 1):
                    courbe(
                        0.5 * s,
                        -19.4 + 2.2 * k,
                        2.4 * s,
                        -17.6 + 2.2 * k,
                        4.3 * s,
                        -19.0 + 2.2 * k,
                        rgba(ombre, 190),
                        0.26,
                    )
            remplir(
                trace((-1.1, -21), (-0.9, -9), (0, -7.6), (0.9, -9), (1.1, -21)),
                degrade(0, -21, 0, -8, clair, brun),
            )
            torse = trace(
                (-4.6, -32.0),
                (-4.2, -26, -3.3, -21.2),
                (3.3, -21.2),
                (4.2, -26, 4.6, -32.0),
                (2, -33.6, 0, -33.6),
                (-2, -33.6, -4.6, -32.0),
            )
            remplir(torse, degrade(-4.6, 0, 4.6, 0, clair, or_, brun))
            for r in (1.6, 2.6, 3.6):
                trait(
                    trace((-r, -32.6), (0, -32.6 + 1.9 * r, r, -32.6), ferme=False),
                    ombre,
                    0.34,
                )
            remplir(rect(-3.5, -22.4, 7.0, 1.4), "#E2566E")
            ovale(0, -21.7, 0.8, 0.8, clair)
            ombre_bras = degrade(-8, 0, 8, 0, clair, or_, brun)
            remplir(
                ruban(
                    lisser(
                        [(-4.0, -31.4), (-6.4, -28.0), (-7.2, -24.6), (-6.9, -21.6)], 6
                    ),
                    (1.4, 1.2, 0.95, 0.8),
                ),
                ombre_bras,
            )
            ovale(-6.9, -21.4, 1.0, 0.9, or_)
            remplir(
                ruban(
                    lisser([(4.0, -31.4), (7.0, -27.6), (6.4, -23.8), (3.6, -22.4)], 6),
                    (1.4, 1.2, 0.95, 0.8),
                ),
                ombre_bras,
            )
            for px in (-5.4, 5.4):
                ovale(px, -29.4, 1.1, 0.42, "#E2566E")
            remplir(rect(-1.1, -34.8, 2.2, 2.2), brun)
            ovale(0, -36.6, 2.3, 2.7, degrade(-2.2, 0, 2.2, 0, clair, or_, brun))
            for s in (-1, 1):
                ovale(2.3 * s, -36.2, 0.5, 0.9, brun)
                trait(
                    trace(
                        (0.4 * s, -36.9), (0.95 * s, -37.3, 1.5 * s, -36.9), ferme=False
                    ),
                    ombre,
                    0.24,
                )
            trait(
                trace((-0.7, -35.2), (0, -34.7, 0.7, -35.2), ferme=False), ombre, 0.26
            )
            ligne(0, -36.6, 0, -35.9, ombre, 0.2)
            remplir(
                trace(
                    (-2.5, -38.2),
                    (-2.0, -41.6, -0.8, -43.6),
                    (0, -45.6),
                    (0.8, -43.6),
                    (2.0, -41.6, 2.5, -38.2),
                    (0, -39.0, -2.5, -38.2),
                ),
                degrade(-2.4, 0, 2.4, 0, clair, or_, brun),
            )
            for k in range(3):
                courbe(
                    -2.2 + 0.4 * k,
                    -39.6 - 1.4 * k,
                    0,
                    -40.2 - 1.4 * k,
                    2.2 - 0.4 * k,
                    -39.6 - 1.4 * k,
                    "#E2566E" if k % 2 == 0 else ombre,
                    0.4,
                )

    # 1.4 -- Jungle, tapirs et rafflésie ---------------------------------------

    def canopee():
        alea = random.Random(33)
        for y, tons, r in (
            (60.4, ("#5EA28E", "#8EC29A", "#D8E8B2"), 3.0),
            (64.6, ("#1E7A5A", "#3EA25E", "#B2DE6E"), 3.8),
        ):
            remplir(rect(-1, y, 63, 14), tons[0])
            x = -2.0
            while x < 62:
                feuillu(
                    x,
                    y + alea.uniform(-0.6, 0.8),
                    r * alea.uniform(0.9, 1.3),
                    0.7 * r,
                    *tons,
                    alea,
                    0.7
                )
                x += 1.2 * r

    def clairiere():
        alea = random.Random(9)
        remplir(
            trace(
                (-2, 101),
                (-2, 70.0),
                (20, 67.6, 46, 69.2),
                (74, 70.4, 103, 68.8),
                (103, 101),
            ),
            degrade(0, 68, 0, 94, "#D2E86E", "#7EC24E", "#2E8E4A", "#0E5A42"),
        )
        halo(34, 75, 30, 3.0, "#FFFFB2", 170)
        herbes(
            440,
            (-1, 70, 101, 95),
            3.2,
            ("#1E7A42", "#A8DE5E", "#4EA64E", "#E2F28E"),
            alea,
            0.25,
        )

    def tapir(x, y, e, petit=False):
        noir, brun, reflet = "#181626", "#3A3450", "#8E86A6"
        alea = random.Random(6 if petit else 3)
        if petit:
            noir, brun, reflet = "#4A2626", "#8E5236", "#D89A66"
        with repere(x, y, e):
            halo(-1, 0.4, 20, 1.6, "#0A3A2A", 230)
            for pts in (
                [(-1.6, -9), (-0.2, -5.4), (-1.4, -2.6), (-0.8, -0.4)],
                [(11.4, -9), (12.6, -5.8), (10.8, -3.0), (11.4, -0.4)],
            ):
                remplir(
                    ruban(lisser(pts, 6), (2.8, 2.0, 1.3, 1.5)),
                    mix(noir, "#0A0A18", 0.45),
                )
            corps = trace(
                (-21.6, -6.4),
                (-21.0, -10.8, -17.2, -13.6),
                (-14.4, -16.8, -11.2, -17.4),
                (-7.0, -20.0, -2, -20.2),
                (6, -23.0, 13, -20.4),
                (19.0, -17.8, 19.2, -11.4),
                (18.8, -7.6, 16.4, -6.0),
                (8, -4.2, 0, -5.0),
                (-6, -4.8, -8.8, -7.0),
                (-11, -8.4, -13.8, -7.8),
                (-16.6, -7.0, -18.2, -6.0),
                (-19.0, -4.0, -20.4, -3.6),
                (-22.0, -3.8, -21.6, -6.4),
            )
            for pts in (
                [(-6.0, -11), (-6.6, -6.4), (-5.4, -3.2), (-6.2, -0.2)],
                [(15.2, -11), (16.6, -6.6), (14.6, -3.4), (15.4, -0.2)],
            ):
                remplir(
                    ruban(lisser(pts, 6), (3.6, 2.7, 1.6, 1.8)),
                    degrade(pts[1][0] - 2.4, 0, pts[1][0] + 2.4, 0, brun, noir),
                )
                for k in range(3):
                    ovale(pts[3][0] - 1.4 + 0.9 * k, 0.1, 0.62, 0.5, reflet)
            remplir(corps, degrade(0, -21, 0, -4, reflet, brun, noir, noir))
            with decoupe(corps):
                if petit:
                    for ligne_y, d in (
                        (-18.4, 0.0),
                        (-15.6, 0.7),
                        (-12.8, 0.2),
                        (-10.0, 0.9),
                        (-7.4, 0.4),
                    ):
                        for k in range(8):
                            px = -8 + 3.3 * k + 1.6 * d
                            py = ligne_y + 0.03 * (px - 5) ** 2 - 0.8
                            ligne(
                                px,
                                py,
                                px + (2.1 if ligne_y > -17 and k % 3 else 0.5),
                                py + 0.1,
                                "#FFE9C2",
                                0.95,
                            )
                    for k in range(7):
                        ovale(
                            -19 + 1.7 * k,
                            -9.4 - 0.7 * k + 1.2 * (k % 2),
                            0.32,
                            0.32,
                            "#FFE9C2",
                        )
                else:
                    selle = trace(
                        (0.6, -25),
                        (-3.2, -13, 1.6, -3),
                        (13.6, -3),
                        (15.2, -8.6, 13.2, -12.4),
                        (15.0, -16.4, 15.6, -25),
                    )
                    remplir(
                        selle, degrade(0, -21, 0, -4, "#FFFFFF", "#F2F2F6", "#B2AEC6")
                    )
                    for _ in range(nombre(70)):
                        px, py = alea.uniform(-1, 15), alea.uniform(-21, -5)
                        courbe(
                            px,
                            py,
                            px + 0.7,
                            py + 0.2,
                            px + 1.3,
                            py + 0.7,
                            rgba("#8E8AAA", 90),
                            0.15,
                        )
                for _ in range(nombre(60)):
                    px, py = alea.uniform(-21, -3), alea.uniform(-19, -5)
                    courbe(
                        px,
                        py,
                        px + 0.6,
                        py + 0.3,
                        px + 1.1,
                        py + 0.9,
                        rgba(reflet, 90),
                        0.14,
                    )
            if not petit:  # reprise des cuisses sur la selle
                remplir(
                    trace(
                        (13.2, -12.4),
                        (15.4, -14.6, 17.4, -13.0),
                        (18.6, -8, 17.8, -5.0),
                        (13.2, -5.0),
                        (12.0, -9, 13.2, -12.4),
                    ),
                    degrade(13, 0, 18, 0, brun, noir),
                )

            for px, py, a, c in (
                (-10.0, -17.0, 10, mix(noir, brun, 0.4)),
                (-11.6, -16.8, -12, brun),
            ):
                with repere(px, py, 1, a):
                    remplir(
                        trace(
                            (-1.3, 0.8), (-1.7, -2.6, 0, -3.6), (1.7, -2.6, 1.3, 0.8)
                        ),
                        c,
                    )
                    trait(
                        trace((-1.0, -2.6), (0, -3.9, 1.0, -2.6), ferme=False),
                        "#FFFFFF",
                        0.42,
                    )
            ovale(-14.4, -13.0, 0.75, 0.75, "#0A0812")
            ovale(-14.6, -13.25, 0.26, 0.26, "#FFFFFF")
            courbe(-15.4, -14.2, -14.4, -14.8, -13.4, -13.9, reflet, 0.3)
            ovale(-21.2, -5.4, 0.34, 0.5, "#0A0812")
            trait(
                trace((-18.6, -6.2), (-16.4, -7.6, -15.4, -9.0), ferme=False),
                "#0A0812",
                0.34,
            )
            for k in range(3):
                courbe(
                    -20.6 + 0.8 * k,
                    -8.6 - 0.8 * k,
                    -19.4 + 0.8 * k,
                    -8.2 - 0.8 * k,
                    -18.8 + 0.8 * k,
                    -7.2 - 0.7 * k,
                    rgba(reflet, 160),
                    0.22,
                )

    def rafflesie(x, y, e):
        rouge, clair, sombre = "#D8323E", "#FF7E5E", "#7E1232"
        alea = random.Random(1818)
        with repere(x, y, e):
            halo(0, 3.4, 12, 3.2, "#0A3A2A", 230)
            painter.scale(1, 0.72)
            for k in range(5):
                with repere(0, 0, 1, 72 * k + 18):
                    petale = trace(
                        (-2.4, -3.0),
                        (-6.8, -7.4, -3.6, -10.8),
                        (0, -13.0, 3.6, -10.8),
                        (6.8, -7.4, 2.4, -3.0),
                    )
                    remplir(petale, degrade(0, -3, 0, -12, sombre, rouge, clair))
                    with decoupe(petale):
                        for _ in range(16):
                            ovale(
                                alea.uniform(-4.6, 4.6),
                                alea.uniform(-11.6, -4),
                                alea.uniform(0.3, 0.75),
                                alea.uniform(0.3, 0.6),
                                "#FFE2C2",
                            )
                    trait(petale, rgba(sombre, 170), 0.24)
            ovale(0, 0, 5.2, 5.2, radial(-1, -1.4, 6, clair, rouge, sombre))
            ovale(0, 0, 3.5, 3.5, radial(0, 0, 3.6, "#3E0A22", "#6E1230", "#A8283E"))
            ovale(0, 0.2, 2.3, 2.1, "#FF9E5E")
            for k in range(11):
                a = math.tau * k / 11
                ligne(
                    1.5 * math.cos(a),
                    0.1 + 1.3 * math.sin(a),
                    1.8 * math.cos(a),
                    -0.6 + 1.5 * math.sin(a),
                    "#8E1E32",
                    0.36,
                )
            for k in range(18):
                a = math.tau * k / 18
                ovale(4.4 * math.cos(a), 4.4 * math.sin(a), 0.32, 0.32, "#FFE2C2")

    def premier_plan():
        for x, y, a, l in (
            (-2, 74, -58, 22),
            (-3, 80, -30, 23),
            (-2, 90, -48, 18),
            (-4, 68, -72, 18),
        ):
            feuille(x, y, a, l, 4.2, "#1E7E4E", "#A8E27E")
        for x, y, r, c in (
            (7.4, 86.0, 2.6, "#FF3E4E"),
            (4.0, 77.4, 2.2, "#FF5E6E"),
        ):  # hibiscus, fleur nationale
            corolle(x, y, r, 5, 12, c, "#9E1232", 0.75)
            ligne(x, y, x + 1.1 * r, y - 0.8 * r, "#FFE28E", 0.44)
            for k in range(4):
                ovale(
                    x + (0.7 + 0.13 * k) * r,
                    y - (0.52 + 0.1 * k) * r,
                    0.24,
                    0.24,
                    "#FFC23E",
                )

    def frise():
        """Songket : pousses de bambou et fleurs brochées d'or."""
        painter.fillRect(
            QRectF(0, 93.2, 100, 6.8), degrade(0, 93, 0, 100, "#A8123E", "#6E0E3A")
        )
        or_ = "#FFD25E"
        for y in (93.2, 99.4):
            painter.fillRect(QRectF(0, y, 100, 0.6), QColor(or_))
        for k in range(21):
            x = 5.0 * k
            for s in (-1, 1):
                base = 96.6 + 2.8 * s
                remplir(
                    trace((x - 1.5, base), (x, base - 2.1 * s), (x + 1.5, base)), or_
                )
                remplir(
                    trace((x - 0.7, base), (x, base - 1.1 * s), (x + 0.7, base)),
                    "#8E1240",
                )
            xm = x + 2.5
            corolle(xm, 96.6, 1.55, 8, 0, or_, "#FFF6CE", 0.36)
            ovale(xm, 96.6, 0.42, 0.42, "#A8123E")
            ovale(x, 96.6, 0.3, 0.3, "#FFF2C2")

    def drapeau():
        """Jalur Gemilang : 14 bandes, croissant et étoile à 14 branches."""
        l, h = 25.0, 12.5
        with cadre_drapeau(l, h):
            for k in range(14):
                painter.fillRect(
                    QRectF(0, k * h / 14, l, h / 14 + 0.03),
                    QColor("#CC0001" if k % 2 == 0 else "#FFFFFF"),
                )
            painter.fillRect(QRectF(0, 0, l / 2, 8 * h / 14), QColor("#010066"))
            croissant(
                0.205 * l, 0.285 * h, 0.215 * h, 0.075 * h, 0, 0.185 * h, "#FFCC00"
            )
            remplir(etoile(0.315 * l, 0.285 * h, 0.175 * h, 0.5, 14, 0), "#FFCC00")

    # 1.5 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        tours_petronas(46.6, 63.0, 0.86)
        canopee()
        falaise()
        escalier()
        murugan(88.0, 69.8, 0.82)
        volee([(33, 27, 0.8), (37, 25, 0.6), (30, 23.6, 0.6)], "#1E4E7E")
        clairiere()
        wau_bulan(42.6, 12.8, 0.72, -20)
        passant(57.6, 74.6, 1.0, "#FFC23E", "#2E4E9E", "#A86E4A", "#1E1420", False)
        tapir(33.0, 86.6, 1.08)
        tapir(68.0, 89.0, 0.56, True)
        rafflesie(88.6, 83.6, 0.86)
        premier_plan()
        assombrir_bords("#062A3A", 100)
        frise()
        drapeau()
    finally:
        painter.restore()
