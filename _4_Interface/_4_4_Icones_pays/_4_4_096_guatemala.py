################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.096 – Guatemala                                                          #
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


def draw_guatemala_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    Premier novembre à Sumpango : les barriletes gigantes, cerfs-volants de papier de
    soie hauts comme des maisons, se dressent au-dessus des tombes fleuries d'œillets
    d'Inde pour honorer les morts. Le volcan de Fuego fume derrière, un quetzal laisse
    pendre sa traîne ; la frise reprend les tissages mayas des huipils.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (35.0, 12.0)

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

    # 1.2 -- Ciel et volcans ---------------------------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 74),
            degrade(0, 0, 0, 62, "#1262CE", "#42A6F0", "#B2E4F4", "#FFEFCB"),
        )
        halo(*SOLEIL, 44, 34, "#FFF9CC", 240)
        rayons(*SOLEIL, 34, 120, "#FFFFEA", 56)
        ovale(*SOLEIL, 5.0, 5.0, "#FFFFF2")
        alea = random.Random(1111)
        for x, y, l, h in ((8, 25, 8, 1.8), (94, 60, 8, 1.8)):
            nuage(x, y, l, h, "#FFFFFF", "#FFF4E2", "#A2CCE8", alea, 26)

    def volcans():
        alea = random.Random(3763)
        # Panache du Fuego
        for c, dx, dy, k in (
            ("#8E8AA2", 0.7, 1.0, 1.05),
            ("#CDC8D2", 0, 0, 0.9),
            ("#FFFBF2", -0.7, -0.9, 0.55),
        ):
            for i in range(12 if detail else 7):
                t = i / (11 if detail else 6)
                x, y, r = 28 - 11 * t, 29.6 - 6.4 * t**0.7, 1.0 + 2.5 * t
                for _ in range(3):
                    ovale(
                        x + dx * r * 0.4 + alea.uniform(-0.5, 0.5) * r,
                        y + dy * r * 0.4 + alea.uniform(-0.4, 0.4) * r,
                        0.7 * r * k,
                        0.6 * r * k,
                        rgba(c, 205),
                    )
        for pts, base, jour, ombre in (
            (
                [(-6, 60), (4, 40), (7, 38.6), (10, 40), (24, 60)],
                64,
                "#7E9ECE",
                "#5E7AB2",
            ),
            (
                [(4, 66), (20, 42), (27.4, 30.6), (30, 30.8), (38, 42), (60, 66)],
                68,
                "#7E8EB8",
                "#4E5E92",
            ),
        ):
            cone = (
                trace(
                    pts[0],
                    (*pts[1], *pts[2]),
                    pts[3],
                    (*pts[4], pts[-1][0], pts[-1][1]),
                )
                if len(pts) == 6
                else trace(pts[0], (*pts[1], *pts[2]), (*pts[3], *pts[4]))
            )
            remplir(cone, degrade(pts[0][0], 0, pts[-1][0], 0, ombre, jour, ombre))
            with decoupe(cone):
                sx, sy = pts[2]
                for _ in range(nombre(60)):
                    t = alea.uniform(-1, 1)
                    y = alea.uniform(sy + 1, base - 3)
                    x = sx + 1 + t * 0.8 * (y - sy)
                    courbe(
                        x,
                        y,
                        x + 0.6 * t,
                        y + 1.6,
                        x + 1.8 * t,
                        y + 3.2,
                        rgba(alea.choice(("#D8E2F6", "#3E4A7E")), 120),
                        0.34,
                    )
        for dx in (-0.6, 0.6, 1.6):  # coulées
            courbe(
                28.6 + dx,
                30.9,
                28.0 + 1.8 * dx,
                33,
                28.4 + 2.6 * dx,
                35.4 + dx,
                "#FF5E2E",
                0.44,
            )
        halo(28.6, 30.8, 3, 1.8, "#FFA24E", 210)
        foret = trace(
            (-2, 80), (-2, 58), (14, 55.4, 30, 58.4), (60, 63, 102, 57), (102, 80)
        )
        remplir(foret, degrade(0, 55, 0, 72, "#8EC26E", "#3E8E5A"))
        for k in range(17):
            x = -1 + 6.4 * k
            feuillu(
                x,
                60.4 + 1.6 * math.sin(k),
                4.2,
                1.9,
                "#2E7A4E",
                "#5EA858",
                "#C2DC6E",
                alea,
                0.9,
            )

    # 1.3 -- Cerfs-volants géants ----------------------------------------------

    def barrilete(x, y, r, graine, decor):
        """Mosaïque de papier de soie sur une armature de bambou."""
        n = 24
        tons = (
            "#E2203E",
            "#FFC21E",
            "#1E9E6E",
            "#FF6EA8",
            "#2E5ED8",
            "#FF7E1E",
            "#7E2EB8",
            "#1EC2D2",
        )
        if graine % 2:
            tons = tons[3:] + tons[:3]

        def p(rho, k):
            t = math.tau * k / n - math.pi / 2
            return rho * math.cos(t), rho * math.sin(t)

        with repere(x, y, r / 10):
            for k in range(8):  # perches et pointes
                px, py = p(12.2, 3 * k)
                ligne(0, 0, px, py, "#B8864E", 0.24)
                a, b, c = p(9.8, 3 * k - 1), p(12.0, 3 * k), p(9.8, 3 * k + 1)
                remplir(trace(a, b, c), tons[k % 8])
                ovale(*b, 0.34, 0.34, "#FFFFFF")
            for k in range(72 if detail else 36):  # franges
                t = math.tau * k / (72 if detail else 36)
                ligne(
                    9.8 * math.cos(t),
                    9.8 * math.sin(t),
                    10.9 * math.cos(t + 0.02),
                    10.9 * math.sin(t + 0.02),
                    tons[k % 8],
                    0.34,
                )
            ovale(0, 0, 10, 10, "#1E1A3E")
            for k in range(n):  # pétales du bord
                a, b, c = p(8.4, k), p(10.8, k + 0.5), p(8.4, k + 1)
                remplir(trace(a, (*b, *c)), tons[k % 4])
                a, b, c = p(8.4, k + 0.24), p(9.8, k + 0.5), p(8.4, k + 0.76)
                remplir(trace(a, (*b, *c)), "#FFF6DA")
            ovale(0, 0, 8.3, 8.3, tons[4])
            for k in range(2 * n):  # dents de scie
                a, b, c = p(8.2, k / 2), p(7.0, k / 2 + 0.25), p(8.2, k / 2 + 0.5)
                remplir(trace(a, b, c), ("#FFF6DA", tons[1])[k % 2])
            ovale(0, 0, 6.9, 6.9, "#1E1A3E")
            for k in range(12):  # losanges et disques
                with repere(*p(5.9, 2 * k + 1), 1, 30 * k + 15):
                    remplir(
                        trace((0, -0.86), (1.3, 0), (0, 0.86), (-1.3, 0)),
                        tons[(k + 2) % 8],
                    )
                    remplir(
                        trace((0, -0.46), (0.7, 0), (0, 0.46), (-0.7, 0)), "#FFF6DA"
                    )
                ovale(*p(5.9, 2 * k), 0.42, 0.42, tons[(k + 1) % 8])
            ovale(0, 0, 4.9, 4.9, tons[1])
            for k in range(n):
                a, b, c = p(4.9, k), p(4.0, k + 0.5), p(4.9, k + 1)
                remplir(trace(a, b, c), tons[0])
            ovale(0, 0, 4.0, 4.0, "#FFF6DA")
            decor()
            for k in range(8):
                ligne(*p(4.1, 3 * k), *p(9.9, 3 * k), rgba("#FFF6DA", 150), 0.1)

    def decor_quetzal():
        """Médaillon : un quetzal sous le soleil et la lune."""
        ovale(0, 0, 3.8, 3.8, degrade(0, -3.8, 0, 3.8, "#5ED2F2", "#FFE8A2"))
        ovale(-2.0, -1.9, 0.8, 0.8, "#FFC21E")
        croissant(2.1, -1.9, 0.8, 0.36, -0.1, 0.66, "#FFFFFF")
        for d in (-0.16, 0.2):
            courbe(0.1 + d, 0.6, 1.4 + d, 2.2, 0.5 + 2.4 * d, 3.6, "#0E9E62", 0.34)
        for s in (-1, 1):
            remplir(
                trace(
                    (0.2 * s, -0.6),
                    (1.8 * s, -2.4, 3.2 * s, -0.8),
                    (2.0 * s, 0.2, 0.3 * s, 0.7),
                ),
                degrade(0, -1.6, 0, 0.6, "#1EB87E", "#0E7E5E"),
            )
        ovale(0, 0.1, 0.72, 1.15, "#E2203E")
        ovale(0, -1.2, 0.72, 0.74, "#1EB87E")
        remplir(trace((-0.3, -1.1), (0.3, -1.1), (0, -0.5)), "#FFC21E")
        for s in (-1, 1):
            ovale(0.3 * s, -1.36, 0.13, 0.13, "#1E1A3E")

    def decor_fleur():
        corolle(0, 0, 3.7, 12, 0, "#FF7E1E", "#FFE27A", 0.32, 0.2)
        corolle(0, 0, 2.2, 8, 20, "#E2203E", "#FFC21E", 0.4, 0.2)
        ovale(0, 0, 0.8, 0.8, "#7E2EB8")

    def petit_cerf_volant(x, y, e, angle, c1, c2):
        with repere(x, y, e, angle):
            queue = lisser([(0, 3), (1.8, 6.2), (-1.4, 9.2), (1.0, 12.6)], 8)
            trait(trace(queue[0], *queue[1:], ferme=False), rgba("#FFFFFF", 230), 0.26)
            for k in range(4):
                px, py = queue[5 + 6 * k]
                remplir(
                    trace((px - 1.0, py - 0.6), (px, py), (px - 1.0, py + 0.6)),
                    (c1, c2)[k % 2],
                )
                remplir(
                    trace((px + 1.0, py - 0.6), (px, py), (px + 1.0, py + 0.6)),
                    (c2, c1)[k % 2],
                )
            for k in range(6):
                t, u = math.tau * k / 6, math.tau * (k + 1) / 6
                remplir(
                    trace(
                        (0, 0),
                        (3 * math.cos(t), 3 * math.sin(t)),
                        (3 * math.cos(u), 3 * math.sin(u)),
                    ),
                    (c1, c2, "#FFF6DA")[k % 3],
                )

    # 1.4 -- Cimetière fleuri --------------------------------------------------

    def cimetiere():
        alea = random.Random(2)
        sol = trace(
            (-2, 97), (-2, 69), (24, 66.6, 50, 69), (78, 71, 102, 68), (102, 97)
        )
        remplir(sol, degrade(0, 67, 0, 95, "#A8CC5E", "#7EAE4E", "#4E8646"))
        with decoupe(sol):
            herbes(
                250,
                (-2, 69, 102, 95),
                2.4,
                ("#D8EA7E", "#5E9E4A", "#3E7E42", "#A2CC5A"),
                alea,
                0.1,
            )
        for x, y, e, c in (
            (4, 74.6, 0.84, "#5EC2D8"),
            (30.6, 73.0, 0.72, "#FF8EA8"),
            (41, 72.6, 0.66, "#FFD24E"),
            (92, 73.6, 0.84, "#C89AF2"),
            (22.6, 74.0, 0.7, "#8EDAA2"),
            (99, 79.6, 0.9, "#FF9E6E"),
        ):
            tombe(x, y, e, c)
        for x, y in (
            (38, 80.6),
            (46, 84.6),
            (57.6, 80.0),
            (64.6, 85.6),
            (52.4, 91.4),
            (70.0, 80.6),
            (10.0, 82.4),
            (90, 85.6),
        ):
            tertre(x, y, alea)

    def tombe(x, y, e, c):
        with repere(x, y, e):
            halo(0, 0.4, 5.6, 0.8, "#2E5A3E", 170)
            remplir(
                rect(-4.4, -5.4, 8.8, 5.8),
                degrade(
                    -4.4, 0, 4.4, 0, mix(c, "#FFFFFF", 0.4), c, mix(c, "#3E2E6E", 0.3)
                ),
            )
            remplir(
                trace((-5.0, -5.2), (0, -8.0), (5.0, -5.2)),
                degrade(-5, 0, 5, 0, "#FFFFFF", mix(c, "#FFFFFF", 0.4)),
            )
            remplir(
                trace((-1.6, 0.4), (-1.6, -2.8), (0, -4.8, 1.6, -2.8), (1.6, 0.4)),
                mix(c, "#2E1E4E", 0.6),
            )
            ligne(0, -7.4, 0, -11.6, "#FFFFFF", 0.7)
            ligne(-1.3, -10.3, 1.3, -10.3, "#FFFFFF", 0.7)
            for px in (-3.4, 3.4):
                corolle(px, -0.4, 1.1, 8, 0, "#FF8E1E", "#FFD24E", 0.4)

    def tertre(x, y, alea):
        """Tertre de terre couvert de pétales, avec sa croix."""
        halo(x, y + 0.4, 6, 1.1, "#2E5A3E", 160)
        remplir(
            trace(
                (x - 5.4, y + 0.6),
                (x - 3.0, y - 2.6, x, y - 2.6),
                (x + 3.0, y - 2.6, x + 5.4, y + 0.6),
                (x, y + 1.6, x - 5.4, y + 0.6),
            ),
            degrade(0, y - 2.4, 0, y + 1, "#B8764E", "#7E4636"),
        )
        ligne(x - 3.8, y - 0.6, x - 3.8, y - 5.4, "#4EB8D2", 0.62)
        ligne(x - 5.0, y - 4.2, x - 2.6, y - 4.2, "#4EB8D2", 0.62)
        for _ in range(nombre(34)):
            t, d = alea.uniform(0, math.tau), math.sqrt(alea.random())
            px, py = x + 4.6 * d * math.cos(t), y - 0.6 + 1.5 * d * math.sin(t)
            ovale(
                px,
                py,
                0.5,
                0.42,
                alea.choice(("#FF8E1E", "#FFB82E", "#FFD85E", "#F26E1E")),
            )

    def cordes_et_equipe():
        """Les équipes redressent le grand cerf-volant."""
        for x1, y1, x2, y2 in (
            (44.6, 55.0, 35.4, 71.0),
            (81.0, 54.0, 88.4, 71.4),
            (61.0, 66.0, 61.0, 72.0),
        ):
            ligne(x1, y1, x2, y2, "#F2E2BE", 0.3)
        for x, y, e, haut, bas in (
            (35.0, 74.0, 0.94, "#E2304E", "#FFFFFF"),
            (50.4, 74.0, 0.9, "#2E72D2", "#FFFFFF"),
            (55.4, 74.6, 0.94, "#FFC23E", "#FFFFFF"),
            (60.8, 74.8, 0.96, "#8E3EC2", "#FFFFFF"),
            (66.0, 74.6, 0.94, "#1E9E72", "#FFFFFF"),
            (71.4, 74.2, 0.9, "#FF7E3E", "#FFFFFF"),
            (88.4, 74.4, 0.94, "#E2304E", "#FFFFFF"),
        ):
            passant(x, y, e, haut, bas, "#B8784E", "#FFF2D2")

    # 1.5 -- Quetzal -----------------------------------------------------------

    def quetzal(x, y, e):
        """Mâle resplendissant, longue traîne d'émeraude."""
        vert, vif, sombre = "#12A86E", "#5EEAA2", "#0E6A62"
        branche(
            [(104, y + 9.4), (97, y + 8.8), (90, y + 9.8), (83.6, y + 8.4)],
            (1.4, 1.0, 0.8, 0.3),
            "#3E2A2E",
            "#7E5642",
            "#D2A27A",
            6,
        )
        for px, py, a in (
            (85, y + 8.6, 200),
            (87.4, y + 9.2, 70),
            (96, y + 8.8, 110),
            (99.6, y + 9.0, 60),
            (84.4, y + 8.4, 130),
            (100, y + 8.8, 250),
        ):
            feuille(px, py, a, 5.0, 1.4, "#3E9E4E", "#B8E27E")
        with repere(x, y, e):
            for k, (dx, cx, l) in enumerate(
                ((-1.4, 2.6, 34), (0.4, -2.0, 38), (1.6, 3.4, 31))
            ):  # traîne
                axe = lisser(
                    [
                        (dx * 0.6, 6),
                        (dx + cx, 16),
                        (dx - 0.6 * cx, 26),
                        (dx + 0.9 * cx, 6 + l),
                    ],
                    10,
                )
                remplir(
                    ruban(axe, (0.9, 1.05, 0.95, 0.2)),
                    degrade(0, 6, 0, 6 + l, vert, (vif, "#3EC2D2", vert)[k], sombre),
                )
                trait(trace(axe[0], *axe[1:], ferme=False), rgba("#C2FFD8", 190), 0.2)
            for k in range(3):
                plume(
                    -1.0 + 1.0 * k,
                    5.4,
                    96 - 6 * k,
                    8.4,
                    1.1,
                    ("#FFFFFF", "#22263E", "#FFFFFF")[k],
                    "#8E96AE",
                )
            corps = trace(
                (-3.4, -4.6),
                (-5.4, 1.0, -2.6, 6.2),
                (0, 8.8, 2.6, 6.2),
                (5.2, 1.0, 3.6, -4.6),
            )
            remplir(corps, degrade(-4, 0, 4, 0, "#FF5E5E", "#E2203E", "#9E1236"))
            remplir(
                trace(
                    (-2.4, -6.4),
                    (-4.8, -5.2, -4.9, -2.2),
                    (-4.7, 0.0, -3.8, 0.8),
                    (0, 3.0, 3.8, 0.8),
                    (4.7, 0.0, 4.9, -2.2),
                    (4.8, -5.2, 2.4, -6.4),
                ),
                degrade(-4, 0, 4, 0, vif, vert, sombre),
            )
            for s in (-1, 1):  # ailes
                for k in range(5):
                    plume(
                        (3.7 - 0.1 * k) * s,
                        -3.6 + 1.3 * k,
                        90 + s * (2 + 3 * k),
                        6.0,
                        1.15,
                        (vert, vif, sombre)[k % 3],
                        "#0E5A52",
                    )
            ovale(0, -7.0, 3.4, 3.3, degrade(-3, 0, 3, 0, vif, vert, sombre))
            for k in range(15):  # huppe
                t = math.radians(-172 + 11.6 * k)
                remplir(
                    trace(
                        (2.6 * math.cos(t - 0.16), -7.2 + 2.6 * math.sin(t - 0.16)),
                        (4.5 * math.cos(t), -7.4 + 4.5 * math.sin(t)),
                        (2.6 * math.cos(t + 0.16), -7.2 + 2.6 * math.sin(t + 0.16)),
                    ),
                    (vif, vert)[k % 2],
                )
            remplir(
                trace(
                    (-1.2, -6.8),
                    (0, -7.6, 1.2, -6.8),
                    (0.6, -4.9, 0, -4.6),
                    (-0.6, -4.9, -1.2, -6.8),
                ),
                degrade(-1, 0, 1, 0, "#FFE87E", "#F2A82E"),
            )
            for s in (-1, 1):
                ovale(1.75 * s, -7.7, 0.72, 0.76, "#120E1A")
                ovale(1.6 * s, -7.95, 0.24, 0.24, "#FFFFFF")

    # 1.6 -- Femme et fillette en huipil ---------------------------------------

    def maya(x, y, e, sens, huipil, jupe, panier=False):
        peau, noir = "#C2845A", "#1E1420"
        alea = random.Random(int(x))
        vifs = ("#FFC21E", "#FF6EA8", "#5EE2C2", "#FFFFFF", "#FF7E1E")
        with repere(x, y, e, 0, sens):
            halo(0, 0.3, 6, 0.9, "#1E4A32", 190)
            for s in (-1, 1):
                remplir(
                    trace((0.5 * s, -2), (0.6 * s, 0.4), (2.7 * s, 0.4), (2.2 * s, -2)),
                    "#6E3A2E",
                )
            corte = trace(
                (-3.6, -13.4),
                (-4.6, -6, -4.6, -1.0),
                (0, 0.2, 4.6, -1.0),
                (4.6, -6, 3.6, -13.4),
            )
            remplir(
                corte,
                degrade(
                    -4.6,
                    0,
                    4.6,
                    0,
                    mix(jupe, "#FFFFFF", 0.2),
                    jupe,
                    mix(jupe, "#120E2E", 0.4),
                ),
            )
            with decoupe(corte):
                for k in range(7):  # ikat jaspe
                    yy = -12.0 + 1.7 * k
                    courbe(-5, yy, 0, yy + 1.0, 5, yy, rgba(vifs[k % 5], 210), 0.34)
                    for j in range(7):
                        ligne(
                            -4.2 + 1.4 * j,
                            yy + 0.9,
                            -4.2 + 1.4 * j,
                            yy + 1.7,
                            rgba("#FFFFFF", 150),
                            0.2,
                        )
            haut = trace(
                (-3.2, -22.6),
                (0, -23.8, 3.2, -22.6),
                (4.2, -18, 3.9, -13.0),
                (0, -12.0, -3.9, -13.0),
                (-4.2, -18, -3.2, -22.6),
            )
            # Bras : l'un levé, l'autre le long du corps
            remplir(
                ruban(
                    lisser([(3.0, -21.4), (6.4, -20.0), (7.2, -25.4)], 8),
                    (1.0, 0.9, 0.7),
                ),
                peau,
            )
            ovale(7.3, -26.0, 0.8, 0.85, peau)
            remplir(
                ruban(
                    lisser([(-3.0, -21.4), (-5.6, -17.6), (-3.6, -13.6)], 8),
                    (1.0, 0.9, 0.7),
                ),
                mix(peau, "#4E2A2A", 0.25),
            )
            ovale(-3.4, -13.2, 0.8, 0.75, peau)
            remplir(
                haut,
                degrade(
                    -4,
                    0,
                    4,
                    0,
                    mix(huipil, "#FFFFFF", 0.2),
                    huipil,
                    mix(huipil, "#1E0E2E", 0.35),
                ),
            )
            for s in (-1, 1):  # manches
                remplir(
                    trace(
                        (2.6 * s, -22.8),
                        (5.4 * s, -21.8, 5.6 * s, -18.6),
                        (4.0 * s, -18.0),
                        (2.8 * s, -19.4),
                    ),
                    mix(huipil, "#FFFFFF", 0.1),
                )
                courbe(5.5 * s, -18.7, 4.7 * s, -18.0, 3.9 * s, -18.0, "#FFC21E", 0.4)
            with decoupe(haut):
                for j in range(5):
                    yy = -20.6 + 1.7 * j
                    for k in range(7):
                        px = -3.6 + 1.2 * k
                        c = vifs[(j + k) % 5]
                        if j % 2:
                            remplir(
                                trace(
                                    (px - 0.5, yy),
                                    (px, yy - 0.55),
                                    (px + 0.5, yy),
                                    (px, yy + 0.55),
                                ),
                                c,
                            )
                        else:
                            remplir(
                                trace(
                                    (px - 0.6, yy + 0.4),
                                    (px, yy - 0.5),
                                    (px + 0.6, yy + 0.4),
                                ),
                                c,
                            )
            for k in range(7):  # encolure
                t = math.radians(20 + 23 * k)
                ovale(
                    1.7 * math.cos(t),
                    -23.2 + 1.5 * math.sin(t),
                    0.4,
                    0.4,
                    alea.choice(vifs),
                )
            remplir(rect(-3.9, -14.0, 7.8, 1.5), "#D2203E")
            for k in range(6):
                remplir(rect(-3.6 + 1.3 * k, -13.8, 0.6, 1.1), vifs[k % 5])
            remplir(rect(-0.8, -25.0, 1.6, 2.0), mix(peau, "#4E2A2A", 0.2))
            remplir(
                trace(
                    (-2.6, -27), (-3.2, -22, -3.8, -17.6), (-2.6, -17.2), (-1.6, -24)
                ),
                noir,
            )  # tresse
            remplir(
                trace((-3.8, -17.8), (-4.2, -15.6), (-2.6, -15.8), (-2.6, -17.4)),
                "#FF6EA8",
            )
            ovale(0, -27.2, 2.45, 2.75, peau)
            remplir(
                trace(
                    (-2.5, -26.4),
                    (-3.1, -30.6, 0, -30.6),
                    (3.1, -30.6, 2.5, -26.4),
                    (1.8, -28.8, 0, -29.0),
                    (-1.8, -28.8, -2.5, -26.4),
                ),
                noir,
            )
            for s in (-1, 1):
                ovale(1.0 * s, -27.0, 0.27, 0.32, noir)
                courbe(0.5 * s, -27.9, 1.0 * s, -28.3, 1.6 * s, -27.9, noir, 0.22)
                ovale(1.5 * s, -26.1, 0.5, 0.32, rgba("#E2604E", 150))
                ovale(2.5 * s, -26.3, 0.34, 0.4, "#FFC21E")
            courbe(-0.8, -25.6, 0, -25.0, 0.8, -25.6, "#9E2E3E", 0.3)
            for k in range(9):  # ruban tressé dans les cheveux
                t = math.radians(-168 + 19.5 * k)
                ovale(
                    2.7 * math.cos(t),
                    -27.8 + 2.9 * math.sin(t),
                    0.66,
                    0.56,
                    vifs[k % 5],
                )
            if panier:
                remplir(
                    trace((-4.4, -33.4), (4.4, -33.4), (3.0, -30.2), (-3.0, -30.2)),
                    degrade(-4, 0, 4, 0, "#E8B872", "#9E6238"),
                )
                for k in range(8):
                    ligne(
                        -3.9 + 1.1 * k,
                        -33.2,
                        -2.8 + 0.8 * k,
                        -30.4,
                        rgba("#7E4A2E", 160),
                        0.2,
                    )
                for px, py, r in (
                    (-3.2, -34.4, 1.6),
                    (0, -35.2, 1.9),
                    (3.2, -34.4, 1.6),
                    (-1.6, -36.6, 1.4),
                    (1.7, -36.6, 1.4),
                ):
                    corolle(px, py, r, 10, 0, "#FF8E1E", "#FFD24E", 0.36)
                    ovale(px, py, 0.4 * r, 0.4 * r, "#FFB82E")

    def bougies():
        for x, y, h in (
            (37.4, 92.6, 3.2),
            (40.0, 93.2, 2.4),
            (62.4, 92.8, 3.0),
            (65.0, 93.4, 2.2),
        ):
            halo(x, y - h - 1, 2.4, 2.4, "#FFE28E", 220)
            remplir(
                rect(x - 0.5, y - h, 1.0, h),
                degrade(x - 0.5, 0, x + 0.5, 0, "#FFFFFF", "#D8CCE2"),
            )
            remplir(
                trace(
                    (x - 0.4, y - h - 0.2),
                    (x - 0.5, y - h - 1.1, x, y - h - 1.9),
                    (x + 0.5, y - h - 1.1, x + 0.4, y - h - 0.2),
                ),
                "#FF9E2E",
            )

    # 1.7 -- Frise et drapeau --------------------------------------------------

    def frise():
        """Bande tissée : oiseaux, losanges et zigzags."""
        remplir(rect(-1, 94.0, 102, 8), "#7E1246")
        for y, c in ((94.0, "#FFC21E"), (99.4, "#1EC2B2")):
            remplir(rect(-1, y, 102, 0.45), c)
        for k in range(35):
            remplir(
                trace(
                    (-1 + 3 * k, 95.3),
                    (0.5 + 3 * k, 94.6),
                    (2 + 3 * k, 95.3),
                    (0.5 + 3 * k, 95.0),
                ),
                "#5EE2C2",
            )
        p, u = 9.6, 0.5
        oiseau = ("..aa....", ".aaaa..a", "..aaaaaa", "...aaaa.", "...b.b..")
        for k in range(12):
            x = -0.4 + p * k
            for j, c in enumerate(("#FFC21E", "#7E1246", "#FF6EA8", "#FFFFFF")):
                t = 1.9 - 0.5 * j
                remplir(
                    trace(
                        (x - 1.2 * t, 97.4),
                        (x, 97.4 - t),
                        (x + 1.2 * t, 97.4),
                        (x, 97.4 + t),
                    ),
                    c,
                )
            for j, rang in enumerate(oiseau):
                for i, case in enumerate(rang):
                    if case != ".":
                        remplir(
                            rect(x + 2.9 + u * i, 96.0 + u * j, u + 0.03, u + 0.03),
                            ("#FF7E1E", "#5EE2C2")[k % 2] if case == "a" else "#FFFFFF",
                        )

    def drapeau():
        l, h = 21.0, 13.1
        with cadre_drapeau(l, h):
            for k, c in enumerate(("#4997D0", "#FFFFFF", "#4997D0")):
                remplir(rect(k * l / 3, 0, l / 3 + 0.05, h), c)
            with repere(l / 2, h / 2 + 0.1):
                for s in (-1, 1):  # laurier et fusils
                    ligne(-1.5 * s, 1.5, 1.4 * s, -1.2, "#7E5A3E", 0.22)
                    for k in range(8):
                        t = math.radians(82 - 19 * k)
                        px, py = 2.15 * math.cos(t) * s, 2.0 * math.sin(t)
                        with repere(
                            px,
                            py,
                            1,
                            math.degrees(math.atan2(-math.cos(t), math.sin(t) * s))
                            + 20 * s,
                        ):
                            ovale(0, 0, 0.52, 0.2, "#3E8E3E")
                remplir(
                    trace(
                        (-1.0, -1.1),
                        (0, -0.8, 1.0, -1.2),
                        (0.7, 0, 1.0, 1.0),
                        (0, 0.8, -1.0, 1.1),
                        (-0.8, 0, -1.0, -1.1),
                    ),
                    "#FFF2B2",
                )
                for k in range(3):
                    ligne(-0.5, -0.5 + 0.5 * k, 0.5, -0.55 + 0.5 * k, "#A8925E", 0.12)
                courbe(0.4, -1.5, 1.5, -0.4, 0.9, 1.9, "#1E9E4E", 0.3)
                ovale(0.2, -1.6, 0.42, 0.36, "#1E9E4E")
                ovale(0.5, -1.0, 0.24, 0.4, "#D2203E")

    # 1.8 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        volcans()
        petit_cerf_volant(47.0, 8.0, 0.72, -14, "#E2203E", "#FFC21E")
        petit_cerf_volant(75.0, 7.0, 0.62, 12, "#7E2EB8", "#1EC2D2")
        petit_cerf_volant(9.4, 32.0, 0.5, 10, "#1E9E6E", "#FF7E1E")
        barrilete(13.0, 56.6, 10.6, 3, decor_fleur)
        barrilete(62.4, 41.4, 22.0, 2, decor_quetzal)
        cimetiere()
        cordes_et_equipe()
        quetzal(92.6, 21.0, 0.98)
        maya(22.0, 92.6, 0.92, 1, "#C81E5E", "#2E2E7E", True)
        maya(80.6, 92.8, 0.72, -1, "#7E2EA8", "#1E4E6E")
        bougies()
        frise()
        assombrir_bords("#1E1E5E", 75)
        drapeau()
    finally:
        painter.restore()
