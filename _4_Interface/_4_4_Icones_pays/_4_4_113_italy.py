################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.113 – Italie                                                             #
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


def draw_italy_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    Le grand tour d'Italie en une seule rive, au soleil couchant : la tour de Pise, le
    dôme de Florence et ses cyprès, le Colisée et ses pins parasols, une Vespa sur le quai.
    Une gondole de Venise passe devant, avec deux masques de carnaval, la dame aux plumes
    et la « bauta » au tricorne ; la frise imite les majoliques aux citrons d'Amalfi.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (33.4, 37.0)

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

    # 1.2 -- Ciel et collines de Toscane ---------------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 66),
            degrade(
                0,
                0,
                0,
                60,
                "#1E72C8",
                "#5EB2E6",
                "#BEE2E2",
                "#FFE9B2",
                "#FFC87E",
                "#FFA868",
            ),
        )
        halo(*SOLEIL, 46, 34, "#FFEFA8", 235)
        rayons(*SOLEIL, 36, 125, "#FFFBDC", 72)
        ovale(*SOLEIL, 5.0, 5.0, "#FFFDE6")
        alea = random.Random(1946)
        for x, y, l, h in (
            (40, 9, 10, 2.0),
            (82, 11, 13, 2.8),
            (30, 22, 7, 1.0),
            (60, 20, 8, 1.2),
        ):
            nuage(x, y, l, h, "#FFFFFF", "#FFE2BE", "#E8A8A2", alea, 30)
        volee(
            ((49, 17, 0.8), (52.6, 14.8, 0.7), (46.2, 14.0, 0.6), (55.4, 18.0, 0.6)),
            "#FFFFFF",
        )

    def cypres(x, y, h):
        remplir(rect(x - 0.18, y - 0.8, 0.36, 1.0), "#5E3A2E")
        remplir(
            trace(
                (x - 0.13 * h, y - 0.6),
                (x - 0.17 * h, y - 0.55 * h, x, y - h),
                (x + 0.17 * h, y - 0.55 * h, x + 0.13 * h, y - 0.6),
            ),
            degrade(
                x - 0.13 * h,
                0,
                x + 0.13 * h,
                0,
                *(
                    ("#1E5E4A", "#3E8E4E", "#A8BE5E")
                    if x < SOLEIL[0]
                    else ("#A8BE5E", "#3E8E4E", "#1E5E4A")
                )
            ),
        )

    def collines():
        alea = random.Random(1300)
        for contour, c1, c2 in (
            (
                trace(
                    (-2, 66),
                    (-2, 52),
                    (12, 46.4, 26, 50.0),
                    (44, 53.6, 60, 47.0),
                    (80, 43, 102, 49),
                    (102, 66),
                ),
                "#E8B87E",
                "#B28E7E",
            ),
            (
                trace(
                    (-2, 66),
                    (-2, 56.6),
                    (14, 51.6, 28, 54.4),
                    (42, 57.6, 58, 53),
                    (80, 50, 102, 54),
                    (102, 66),
                ),
                "#D2C45E",
                "#7E9E4E",
            ),
        ):
            remplir(contour, degrade(0, 46, 0, 64, c1, c2))
            with decoupe(contour):
                for k in range(26):  # rangs de vigne
                    x = -4 + 4.4 * k
                    courbe(
                        x,
                        66,
                        x + 1.4,
                        58,
                        x + 5.0 * (x - 33) / 60,
                        50,
                        rgba("#5E7E3E", 45),
                        0.36,
                    )
        # Santa Maria del Fiore
        with repere(27.8, 55.4, 0.94):
            brique, clair, blanc = "#D2562E", "#FF9A5E", "#FFF2DC"
            remplir(rect(-12.4, -5.4, 9.0, 6), degrade(-12, 0, -3, 0, "#C8A28E", blanc))
            remplir(
                trace((-12.8, -5.4), (-11.6, -7.0), (-3.4, -7.0), (-3.4, -5.4)), brique
            )
            remplir(
                rect(-10.4, -14.4, 2.5, 15),
                degrade(-10.4, 0, -7.9, 0, "#C8A28E", blanc),
            )  # campanile
            for k in range(4):
                remplir(rect(-9.6, -13.4 + 3.1 * k, 0.9, 1.6), "#8E5A5E")
                ligne(-10.5, -11.1 + 3.1 * k, -7.8, -11.1 + 3.1 * k, "#7E9E7E", 0.24)
            remplir(rect(-10.7, -14.9, 3.1, 0.6), blanc)
            remplir(rect(-4.8, -7.8, 9.6, 8), degrade(-5, 0, 5, 0, "#D2B29E", blanc))
            for k in range(3):
                ovale(-3 + 3 * k, -6.2, 0.6, 0.6, "#8E5A5E")
            dome = trace(
                (-4.9, -7.8),
                (-4.8, -13.0, -0.7, -14.9),
                (0.7, -14.9),
                (4.8, -13.0, 4.9, -7.8),
            )
            remplir(dome, degrade(-5, 0, 5, 0, "#A83E2E", brique, clair))
            for px in (-3.2, -1.2, 1.2, 3.2):
                courbe(1.02 * px, -7.8, 0.96 * px, -12.4, 0.16 * px, -14.9, blanc, 0.28)
            remplir(rect(-0.6, -17.0, 1.2, 2.2), blanc)
            remplir(trace((-0.8, -17.0), (0, -18.8), (0.8, -17.0)), clair)
            ovale(0, -19.0, 0.34, 0.34, "#FFD24E")
        for x, y, h in (
            (36.8, 58.4, 8),
            (39.4, 57.8, 6.2),
            (17.4, 58, 7),
            (43.0, 58.4, 9.4),
            (45.6, 58, 7),
        ):
            cypres(x, y, h)
        for x in range(-2, 48, 4):
            feuillu(
                x + alea.uniform(-1, 1),
                60.4,
                3.2,
                1.4,
                "#4E7E3E",
                "#8EAE4E",
                "#E2D26E",
                alea,
                0.6,
            )

    # 1.3 -- Tour de Pise ------------------------------------------------------

    def tour_de_pise(x, y, e):
        marbre, ombre, creux = "#FFF8E8", "#B29EA8", "#7E5A66"
        with repere(x, y, e, 4.6):
            l = 5.2
            teinte = degrade(-l, 0, l, 0, ombre, "#E2CEC2", marbre, "#FFE2AE")
            remplir(
                trace(
                    (-l - 0.7, 1.2), (-l - 0.7, -0.6), (l + 0.7, -0.6), (l + 0.7, 1.2)
                ),
                teinte,
            )
            remplir(rect(-l, -7.4, 2 * l, 7.2), teinte)
            for k in range(6):  # arcades aveugles du rez-de-chaussée
                t1, t2 = (math.radians(-78 + 26 * (k + d)) for d in (0.12, 0.88))
                x1, x2 = l * math.sin(t1), l * math.sin(t2)
                m = (x1 + x2) / 2
                remplir(
                    trace(
                        (x1, -0.6),
                        (x1, -5.0),
                        (x1, -6.4, m, -6.5),
                        (x2, -6.4, x2, -5.0),
                        (x2, -0.6),
                    ),
                    rgba(creux, 100),
                )
                ligne(x1 - 0.1, -0.6, x1 - 0.1, -5.2, marbre, 0.3)
            remplir(
                trace((-1.1, -0.6), (-1.1, -3.4), (0, -4.6, 1.1, -3.4), (1.1, -0.6)),
                "#5E3E4E",
            )
            for i in range(6):  # six étages de loggias
                sol = -7.6 - 4.5 * i
                remplir(
                    rect(-l + 0.3, sol - 4.2, 2 * l - 0.6, 4.2),
                    degrade(-l, 0, l, 0, "#5E4658", creux, "#B28E7E"),
                )
                remplir(
                    rect(-l + 1.2, sol - 3.0, 2 * l - 2.4, 3.0),
                    degrade(-l, 0, l, 0, rgba("#8E7282", 190), rgba("#F2D8BE", 190)),
                )
                n = 11
                for k in range(n):
                    t1, t2 = (math.radians(-84 + 168 * (k + d) / n) for d in (0.0, 1.0))
                    x1, x2 = l * math.sin(t1), l * math.sin(t2)
                    m, d = (x1 + x2) / 2, x2 - x1
                    remplir(
                        trace(
                            (x1, sol - 4.2),
                            (x2, sol - 4.2),
                            (x2, sol - 2.6),
                            (x2 - 0.12 * d, sol - 3.6, m, sol - 3.7),
                            (x1 + 0.12 * d, sol - 3.6, x1, sol - 2.6),
                        ),
                        teinte,
                    )
                    ligne(
                        x1,
                        sol - 0.3,
                        x1,
                        sol - 2.8,
                        mix("#C2AEB2", marbre, k / n),
                        0.14 + 0.26 * math.cos(t1),
                    )
                for h, w, c in ((0.0, 0.5, ombre), (0.32, 0.66, marbre)):
                    courbe(-l - 0.3, sol - h, 0, sol - h + 0.7, l + 0.3, sol - h, c, w)
            haut = -7.6 - 27.0
            courbe(-l - 0.3, haut, 0, haut + 0.7, l + 0.3, haut, marbre, 0.8)
            b = 4.0  # beffroi
            remplir(
                rect(-b, haut - 5.0, 2 * b, 5.2),
                degrade(-b, 0, b, 0, ombre, marbre, "#FFE2AE"),
            )
            for px, w in ((-2.7, 0.7), (0, 1.1), (2.7, 0.7)):
                remplir(
                    trace(
                        (px - w, haut - 0.2),
                        (px - w, haut - 2.8),
                        (px, haut - 4.4, px + w, haut - 2.8),
                        (px + w, haut - 0.2),
                    ),
                    creux,
                )
            ovale(0, haut - 2.2, 0.75, 0.75, "#D89A3E")
            remplir(rect(-0.9, haut - 1.8, 1.8, 0.4), "#D89A3E")
            courbe(
                -b - 0.3, haut - 5.0, 0, haut - 4.5, b + 0.3, haut - 5.0, marbre, 0.7
            )
            ligne(0.4, haut - 5.0, 0.4, haut - 9.0, "#8E7A7E", 0.24)
            remplir(
                trace(
                    (0.5, haut - 9.0),
                    (2.4, haut - 9.6, 4.6, haut - 8.6),
                    (4.5, haut - 6.8),
                    (2.4, haut - 7.6, 0.5, haut - 7.0),
                ),
                "#E2283E",
            )

    # 1.4 -- Colisée et pins parasols ------------------------------------------

    def colisee(cx, base, r, e):
        """Cylindre en perspective : t = angle en degrés, h = hauteur en étages."""
        clair, moyen, sombre, creux = "#FFE8B8", "#F0B47E", "#8E5466", "#5A2E40"
        alea = random.Random(80)

        def p(t, h, k=1.0):
            a = math.radians(t)
            return cx + k * r * math.sin(a), base - 4 - (h * e - 4) * (
                0.9 + 0.13 * math.cos(a)
            )

        def arc(t, h, w, k, bas=0.1, haut=0.78):
            naissance = haut - 0.27
            return trace(
                p(t - w, h + bas, k),
                p(t - w, h + naissance, k),
                (*p(t - 0.96 * w, h + haut, k), *p(t, h + haut, k)),
                (*p(t + 0.96 * w, h + haut, k), *p(t + w, h + naissance, k)),
                p(t + w, h + bas, k),
            )

        def etages(debut, fin, niveaux, k, pas=8.0):
            t = debut
            while t <= fin:
                c = math.cos(math.radians(t))
                for s in range(niveaux):
                    remplir(arc(t, s, 0.36 * pas, k), creux)
                    remplir(
                        arc(t + 0.07 * pas, s, 0.25 * pas, k, 0.1, 0.72),
                        degrade(
                            0,
                            p(t, s + 0.8, k)[1],
                            0,
                            p(t, s, k)[1],
                            "#7E3E4A",
                            "#D8825A",
                        ),
                    )
                    for d in (-0.5, 0.5):  # demi-colonnes
                        (xa, ya), (xb, yb) = p(t + d * pas, s + 0.04, k), p(
                            t + d * pas, s + 0.88, k
                        )
                        ligne(xa, ya, xb, yb, rgba("#FFF2CE", 210), 0.24 + 0.55 * c)
                        ligne(
                            xa + 0.3 * c,
                            ya,
                            xb + 0.3 * c,
                            yb,
                            rgba(sombre, 150),
                            0.1 + 0.16 * c,
                        )
                t += pas

        def corniche(t1, t2, h, k):
            points = [p(t1 + (t2 - t1) * i / 24, h, k) for i in range(25)]
            trait(
                trace(*[(x, y + 0.5) for x, y in points], ferme=False),
                rgba(sombre, 190),
                0.5,
            )
            trait(trace(*points, ferme=False), clair, 0.72)

        halo(cx, base + 0.4, r + 5, 1.8, "#4E2A3E", 180)
        # Fond de l'arène, au-delà du mur écroulé
        fond = trace(
            *[p(t, 3.0 + 0.12 * math.sin(t), 0.92) for t in range(10, 81, 5)],
            p(80, 1, 0.92),
            p(10, 1, 0.92)
        )
        remplir(fond, degrade(cx, 0, cx + r, 0, "#C28268", "#8E5668"))
        for t in range(14, 80, 7):
            remplir(arc(t, 2.1, 2.2, 0.92, 0.1, 0.62), "#6E3A4C")
        # Anneau intérieur, deux étages
        k = 0.96
        bord = [p(t, 2.12 + 0.16 * alea.random(), k) for t in range(84, 14, -5)]
        anneau = trace(*[p(t, 0, k) for t in range(15, 85, 5)], *bord)
        remplir(anneau, degrade(cx, 0, cx + r, 0, "#E8AE80", "#C27E66", "#7E4A60"))
        etages(24, 80, 2, k)
        for h in (0.95, 1.95):
            corniche(16, 83, h, k)
        # Grande façade, quatre étages, et son contrefort de brique
        coupe = [
            p(39, 0),
            p(37, 0.7),
            p(34, 1.5),
            p(31.4, 2.3),
            p(29, 3.0),
            p(27.4, 3.5),
            p(26, 4.04),
        ]
        facade = trace(
            *[p(t, 0) for t in range(-86, 38, 4)],
            *coupe,
            *[p(t, 4.04) for t in range(24, -88, -4)]
        )
        remplir(
            facade,
            degrade(cx - r, 0, cx + 0.7 * r, 0, "#FFF0C2", clair, moyen, "#D08E6A"),
        )
        with decoupe(facade):
            for _ in range(nombre(150)):  # travertin rongé
                t, h = alea.uniform(-84, 34), alea.uniform(0, 4)
                x, y = p(t, h)
                ovale(
                    x,
                    y,
                    alea.uniform(0.2, 0.8) * math.cos(math.radians(t)) + 0.1,
                    alea.uniform(0.14, 0.4),
                    rgba(alea.choice(("#C2826A", "#FFF6DA", "#B26E5E")), 110),
                )
            etages(-78, 18, 3, 1.0)
            for t in range(-82, 27, 8):  # attique
                (xa, ya), (xb, yb) = p(t, 3.06), p(t, 3.86)
                c = math.cos(math.radians(t))
                ligne(xa, ya, xb, yb, rgba("#FFF2CE", 210), 0.2 + 0.45 * c)
                if (t + 82) % 16 == 0 and t < 22:
                    a, b = p(t + 3.0, 3.3), p(t + 5.2, 3.62)
                    remplir(rect(a[0], b[1], max(0.3, b[0] - a[0]), a[1] - b[1]), creux)
                for d in (2, 4, 6):
                    x, y = p(t + d, 3.8)
                    ovale(x, y, 0.1 + 0.2 * c, 0.34, sombre)
            contrefort = trace(p(23.4, 0), p(23.4, 4.1), p(26, 4.1), *coupe[::-1])
            remplir(
                contrefort,
                degrade(p(23, 0)[0], 0, p(39, 0)[0], 0, "#E2925E", "#A8583E"),
            )
            for i in range(26):
                y = base - 1.15 * i
                ligne(p(23.4, 1)[0], y, cx + r, y, rgba("#6E2E32", 100), 0.18)
        for h in (0.95, 1.95, 2.95, 4.0):
            corniche(-85, 23.4, h, 1.0)
        trait(trace(*coupe, ferme=False), rgba("#FFE2B2", 190), 0.4)

    def pin_parasol(x, y, h, l, graine):
        """Pin pignon : long tronc et couronne en ombrelle."""
        alea = random.Random(graine)
        tons = ("#1E4E3A", "#2E7646", "#6EA24E", "#D2CE6E")
        branche(
            [(x + 0.6, y), (x - 0.2, y - 0.5 * h), (x, y - 0.86 * h)],
            (0.9, 0.62, 0.5),
            "#5E2E32",
            "#A85E46",
            "#F2A878",
            graine,
        )
        for s in (-1, -0.45, 0.5, 1):
            courbe(
                x,
                y - 0.7 * h,
                x + 0.3 * l * s,
                y - 0.8 * h,
                x + 0.62 * l * s,
                y - 0.98 * h,
                "#7E4238",
                0.5,
            )
        boules = [
            (x + l * d, y - h * (1.02 + 0.10 * (1 - d * d)), 0.27 * l)
            for d in (-0.74, 0.74, -0.38, 0.38, 0.0)
        ]
        for bx, by, r in boules:
            ovale(bx, by + 0.1 * r, 1.4 * r, 0.8 * r, tons[0])
        for bx, by, r in boules:
            feuillu(
                bx,
                by - 0.16 * r,
                1.3 * r,
                0.72 * r,
                tons[1],
                tons[2],
                tons[3],
                alea,
                0.62,
            )

    # 1.5 -- Quai et canal -----------------------------------------------------

    def quai():
        alea = random.Random(697)
        remplir(
            rect(-1, 60.8, 102, 3.0), degrade(0, 60.8, 0, 63.8, "#FFE8C2", "#E2B89A")
        )
        for k in range(34):
            ligne(-1 + 3.1 * k, 62.0, -1.8 + 3.2 * k, 63.8, rgba("#A87A6E", 120), 0.18)
        moellons(
            rect(-1, 63.6, 102, 4.0),
            (-1, 63.6, 101, 68),
            3.4,
            1.3,
            ("#E8CEB2", "#D2B09A", "#F6E2C8", "#C29E90"),
            "#8E6A6E",
            9,
        )
        remplir(rect(-1, 63.3, 102, 0.6), "#FFF6DE")
        remplir(rect(-1, 66.8, 102, 1.2), rgba("#2E6E5E", 170))
        for x, haut, bas, robe in (
            (21.6, "#E2465E", "#FFE2B2", True),
            (40.0, "#FFC93E", "#2E7E8E", True),
            (53.4, "#FFFFFF", "#5E4668", False),
            (56.0, "#3EAE8E", "#FFF2DC", True),
            (71.0, "#FF8E5E", "#3A3452", False),
            (73.6, "#2E62B2", "#E2465E", True),
            (94.0, "#FFFFFF", "#2E7E8E", False),
        ):
            passant(
                x,
                62.9,
                1.7,
                haut,
                bas,
                alea.choice(("#F2BE9A", "#C2886A", "#FFD8BE")),
                alea.choice(("#4E2E2E", "#2A1E2E", "#E8B85E")),
                robe,
            )

    def vespa(x, y, e):
        rouge, clair, sombre = "#E2203A", "#FF7E72", "#8E1230"
        with repere(x, y, e, 0, -1):
            halo(0, 0.2, 8, 0.8, "#5E3A46", 170)
            for px in (-5.0, 5.6):
                ovale(px, -1.7, 1.75, 1.75, "#2A2234")
                ovale(px, -1.7, 0.8, 0.8, "#E2E2EA")
            remplir(
                trace(
                    (-7.6, -3.0),
                    (-7.8, -6.4, -4.4, -6.8),
                    (-1.2, -6.8, -0.6, -4.4),
                    (0, -2.4, 3.0, -2.2),
                    (4.2, -5.0, 3.6, -9.4),
                    (4.9, -9.6),
                    (6.2, -6.0, 6.0, -3.0),
                    (4.0, -0.9),
                    (-2.0, -0.9),
                    (-4.0, -3.6, -7.6, -3.0),
                ),
                degrade(0, -9, 0, -1, clair, rouge, sombre),
            )
            remplir(
                trace(
                    (3.4, -3.0),
                    (4.6, -5.0, 7.0, -4.2),
                    (7.8, -3.2, 7.6, -2.2),
                    (5.6, -3.4, 3.4, -3.0),
                ),
                rouge,
            )
            remplir(
                trace((-6.6, -7.0), (-6.4, -8.0, -3.6, -7.9), (-1.2, -7.8, -1.0, -7.0)),
                "#6E3A2E",
            )
            ligne(4.0, -9.4, 3.0, -11.0, "#C2C6D2", 0.5)
            ligne(2.2, -11.2, 4.0, -10.8, "#2A2234", 0.6)
            ovale(5.0, -10.0, 0.7, 0.75, "#FFF6B2")
            # Conductrice au foulard
            remplir(
                trace(
                    (-5.0, -7.4),
                    (-5.2, -9.4, -2.6, -9.2),
                    (1.6, -8.6, 1.6, -6.2),
                    (1.4, -3.0),
                    (2.6, -2.2),
                    (0, -2.0),
                    (-0.6, -5.8),
                    (-3.6, -6.4),
                ),
                "#2E62B2",
            )
            remplir(
                trace(
                    (-5.0, -8.4), (-5.6, -13.0, -3.0, -14.0), (-0.8, -13.6, -1.2, -8.4)
                ),
                "#FFFFFF",
            )
            remplir(
                ruban(
                    lisser([(-2.8, -12.8), (-0.4, -10.8), (2.6, -11.2)], 6),
                    (0.9, 0.8, 0.5),
                ),
                "#F2BE9A",
            )
            remplir(
                trace(
                    (-2.6, -14.0),
                    (-6.6, -15.6, -9.6, -13.6),
                    (-8.0, -13.0),
                    (-10.2, -11.8),
                    (-6.4, -12.6, -2.8, -12.8),
                ),
                "#FFC93E",
            )
            ovale(-1.8, -15.8, 1.6, 1.8, "#FFD8BE")
            remplir(
                trace(
                    (-0.4, -16.8),
                    (-1.0, -18.6, -2.8, -17.9),
                    (-4.6, -17.0, -3.8, -14.6),
                    (-2.8, -14.2, -2.4, -15.4),
                    (-2.0, -16.8, -0.4, -16.8),
                ),
                "#FFC93E",
            )
            remplir(rect(-1.2, -16.4, 1.3, 0.7), "#2A2234")

    def canal():
        alea = random.Random(421)
        remplir(
            rect(-1, 67.6, 102, 30),
            degrade(0, 67, 0, 95, "#F2B27E", "#5EB2A8", "#1E8EA2", "#125E86"),
        )
        for x1, x2, c in (
            (3, 14, "#FFF0D2"),
            (40, 92, "#E8A070"),
        ):  # reflets de la rive
            for _ in range(nombre(60)):
                x, y = alea.uniform(x1, x2), alea.uniform(68, 82)
                l = alea.uniform(1, 4)
                ligne(x - l, y, x + l, y, rgba(c, 130), 0.36)
        vagues(68, 95, ("#FFFFFF", "#A8EADA", "#0E4E7E", "#FFE2A8"), alea, 260)
        halo(33.4, 72, 10, 5, "#FFF2B2", 200)
        reflets(33.4, 68.4, 94, ("#FFF6C8", "#FFFFFF", "#FFD27E"), alea, 110, 1.5)

    def pieux(liste, c):
        """Paline, les pieux d'amarrage rayés."""
        for x, haut, bas in liste:
            fut = rect(x - 1.0, haut, 2.0, bas - haut)
            remplir(fut, degrade(x - 1, 0, x + 1, 0, "#FFFFFF", "#FFF6E8", "#C8B2B8"))
            with decoupe(fut):
                for k in range(int((bas - haut) / 3.4) + 2):
                    y = haut + 3.4 * k
                    remplir(
                        trace(
                            (x - 1.1, y + 1.5),
                            (x + 1.1, y),
                            (x + 1.1, y + 1.7),
                            (x - 1.1, y + 3.2),
                        ),
                        c,
                    )
            remplir(
                trace(
                    (x - 1.3, haut),
                    (x - 1.2, haut - 1.0),
                    (x + 1.2, haut - 1.0),
                    (x + 1.3, haut),
                ),
                "#E2A23E",
            )
            ovale(x, haut - 1.9, 1.1, 1.2, "#FFD25E")
            for k in range(3):
                courbe(
                    x - 2.6,
                    bas + 0.4 * k,
                    x,
                    bas + 0.8 + 0.4 * k,
                    x + 2.6,
                    bas + 0.4 * k,
                    rgba("#FFFFFF", 170),
                    0.24,
                )

    # 1.6 -- Gondole -----------------------------------------------------------

    def gondole():
        or_ = "#FFC94E"
        halo(52, 91.0, 46, 3.2, "#0A2A4E", 220)
        # Bord intérieur, tapis et sièges
        interieur = trace(
            (14, 76.0),
            (30, 78.4, 48, 78.6),
            (72, 78.4, 90, 72.6),
            (84, 81.6, 70, 83.4),
            (48, 85.4, 28, 83.0),
            (18, 80.4, 14, 76.0),
        )
        remplir(interieur, degrade(0, 74, 0, 84, "#3E2434", "#7E1E32"))
        dossier = trace(
            (58.6, 82),
            (58.2, 74.4, 61.0, 71.6),
            (65.8, 68.6, 70.2, 71.4),
            (72.6, 74.4, 72.0, 82),
        )
        remplir(dossier, degrade(0, 69, 0, 82, "#FFE28E", "#D8923E"))
        remplir(
            trace(
                (60.0, 82),
                (59.8, 75.4, 62.0, 73.2),
                (65.6, 70.8, 69.2, 73.0),
                (71.0, 75.4, 70.6, 82),
            ),
            degrade(0, 71, 0, 82, "#F2445A", "#8E1230"),
        )
        for x, y in (
            (62.8, 75.6),
            (65.6, 74.4),
            (68.2, 75.6),
            (64.2, 78.2),
            (67.0, 78.2),
        ):
            ovale(x, y, 0.34, 0.34, or_)

    def coque():
        or_ = "#FFC94E"
        flanc = trace(
            (9.6, 66.4),
            (11.4, 74.4, 20.0, 78.6),
            (32, 82.2, 50, 82.6),
            (72, 82.6, 86, 77.0),
            (93.4, 73.4, 97.0, 64.0),
            (98.6, 63.2),
            (98.4, 73.8, 90.6, 81.4),
            (80.4, 91.0, 52, 91.0),
            (26, 91.0, 15.4, 83.0),
            (9.0, 76.4, 8.4, 67.0),
        )
        remplir(flanc, degrade(0, 66, 0, 91, "#3E3A56", "#1E1A2A", "#0E0A16"))
        with decoupe(flanc):
            courbe(12, 78, 26, 87.4, 52, 87.6, rgba("#8E9ED2", 150), 0.8)
            courbe(52, 87.6, 80, 87.0, 95, 73, rgba("#8E9ED2", 110), 0.7)
            halo(33, 83.4, 12, 1.6, "#FFD28E", 130)
            for k in range(26):  # rinceaux dorés
                t = k / 25
                x = 36 + 36 * t
                y = 85.0 + 0.7 * math.sin(math.pi * t)
                courbe(
                    x - 0.7,
                    y + 0.5,
                    x,
                    y - (1.1 if k % 2 else -1.5),
                    x + 0.7,
                    y + 0.5,
                    or_,
                    0.24,
                )
            courbe(35, 83.8, 54, 85.4, 73, 83.4, or_, 0.3)
            courbe(35, 86.4, 54, 88.2, 73, 86.2, or_, 0.3)
        trait(
            trace(
                (9.6, 66.4),
                (11.4, 74.4, 20.0, 78.6),
                (32, 82.2, 50, 82.6),
                (72, 82.6, 86, 77.0),
                (93.4, 73.4, 97.0, 64.0),
                ferme=False,
            ),
            "#F2B84E",
            0.44,
        )
        ovale(98.0, 63.6, 1.0, 0.9, or_)
        # Fer de proue : la lame, puis six dents le long de l'étrave
        acier = degrade(3, 0, 13, 0, "#FFFFFF", "#DCE4F0", "#8E9AB8")
        axe = lisser(
            [
                (9.0, 60.0),
                (8.7, 65.0),
                (8.9, 70.0),
                (10.4, 75.4),
                (13.4, 80.4),
                (18.0, 84.8),
            ],
            8,
        )
        for k in range(6):
            px, py = axe[8 + 4 * k]
            remplir(
                trace(
                    (px + 0.4, py - 0.3),
                    (px - 4.2, py + 0.1),
                    (px - 4.7, py + 0.6),
                    (px - 4.2, py + 1.2),
                    (px + 0.6, py + 1.3),
                ),
                degrade(px - 4.7, 0, px, 0, "#FFFFFF", "#B2BED2"),
            )
        remplir(
            trace((9.6, 67.6), (13.2, 67.2), (13.7, 67.8), (13.2, 68.5), (9.6, 68.8)),
            degrade(10, 0, 14, 0, "#B2BED2", "#FFFFFF"),
        )
        remplir(ruban(axe, (1.35, 1.35, 1.3, 1.1, 0.7, 0.15)), acier)
        lame = trace(
            (7.6, 63.0),
            (7.4, 60.4, 5.4, 58.8),
            (3.4, 56.8, 4.2, 54.0),
            (6.0, 51.8, 9.2, 52.2),
            (11.8, 53.0, 11.4, 55.6),
            (10.4, 58.6, 10.3, 63.0),
        )
        remplir(lame, acier)
        courbe(5.0, 56.0, 5.6, 53.4, 8.8, 53.2, "#FFFFFF", 0.4)
        ligne(7.7, 62.4, 10.3, 62.4, rgba("#5E6A8E", 190), 0.3)
        courbe(9.6, 63.4, 9.2, 71, 12.6, 78, rgba("#5E6A8E", 150), 0.26)

    def gondolier(x, y, e):
        peau, ombre, marine, noir, paille = (
            "#F2BE96",
            "#C2825E",
            "#1E2E72",
            "#221C30",
            "#FFDF92",
        )
        with repere(x, y, e):
            halo(0, 0.4, 7, 0.9, "#0E0A16", 190)
            # Rame, côté lointain du corps
            remplir(
                trace(
                    (-17.8, -31.2),
                    (-16.8, -32.0),
                    (17.8, 6.8),
                    (21.8, 12.8),
                    (20.2, 14.2),
                    (15.2, 8.8),
                ),
                degrade(-17, -31, 20, 14, "#FFD29E", "#D8965A", "#8E5236"),
            )
            # Bras du fond
            remplir(
                ruban(
                    lisser([(-3.0, -26.2), (-8.0, -25.4), (-13.0, -27.2)], 8),
                    (1.5, 1.2, 0.8),
                ),
                "#C2CAE2",
            )
            ovale(-13.8, -27.4, 1.15, 1.05, ombre)
            # Jambes
            remplir(
                trace(
                    (0.0, -16.6),
                    (3.8, -16.4),
                    (6.4, -8.6, 6.4, -1.6),
                    (8.0, -0.6),
                    (8.0, 0.2),
                    (3.4, 0.2),
                    (3.4, -7, 0.0, -11.6),
                ),
                degrade(0, 0, 8, 0, "#3A3250", noir),
            )
            remplir(
                trace(
                    (-3.6, -16.4),
                    (1.8, -15.4),
                    (0.6, -9, -2.2, -1.6),
                    (-2.2, 0.2),
                    (-7.2, 0.2),
                    (-7.0, -0.6),
                    (-4.8, -1.6),
                    (-6.0, -9.4, -3.6, -16.4),
                ),
                degrade(-6, 0, 2, 0, "#6E6690", "#3A3250", noir),
            )
            # Marinière
            buste = trace(
                (-4.0, -15.6),
                (0, -14.4, 3.6, -15.6),
                (4.4, -21.6, 2.2, -26.4),
                (0.8, -28.6, -2.4, -28.6),
                (-5.8, -27.8, -5.8, -22.0),
                (-5.2, -18.6, -4.0, -15.6),
            )
            remplir(buste, degrade(-6, 0, 4, 0, "#FFFFFF", "#F2F4FF", "#B2B8D8"))
            with decoupe(buste):
                for k in range(9):
                    courbe(
                        -7,
                        -27.2 + 1.5 * k,
                        -1,
                        -25.9 + 1.5 * k,
                        5,
                        -27.4 + 1.5 * k,
                        marine,
                        0.62,
                    )
            # Ceinture rouge nouée
            remplir(
                trace(
                    (-4.4, -16.8),
                    (0, -15.6, 3.9, -16.8),
                    (3.7, -14.6),
                    (0, -13.6, -4.0, -14.8),
                ),
                degrade(-4, 0, 4, 0, "#F2445A", "#A8142E"),
            )
            remplir(
                trace(
                    (3.0, -15.8),
                    (6.6, -14.6, 8.6, -10.8),
                    (6.6, -10.4),
                    (5.2, -12.8, 2.8, -14.4),
                ),
                "#D81E3A",
            )
            # Bras proche
            ovale(0.4, -25.2, 2.1, 2.2, "#F2F4FF")
            bras = lisser([(0.4, -25.2), (-3.4, -20.8), (-8.4, -21.4)], 8)
            manche = ruban(bras, (2.0, 1.75, 1.15))
            remplir(manche, degrade(-8, 0, 2.4, 0, "#FFFFFF", "#D2D8EE"))
            with decoupe(manche):
                for k in range(2, len(bras) - 1, 3):
                    (xa, ya), (xb, yb) = bras[k - 1], bras[k + 1]
                    d = math.hypot(xb - xa, yb - ya)
                    nx, ny = 2.4 * (yb - ya) / d, -2.4 * (xb - xa) / d
                    ligne(
                        bras[k][0] - nx,
                        bras[k][1] - ny,
                        bras[k][0] + nx,
                        bras[k][1] + ny,
                        marine,
                        0.6,
                    )
            ovale(-9.2, -21.8, 1.3, 1.15, peau)
            for k in range(3):
                courbe(
                    -10.0 + 0.5 * k,
                    -22.6,
                    -10.2 + 0.5 * k,
                    -21.8,
                    -9.7 + 0.5 * k,
                    -21.1,
                    ombre,
                    0.22,
                )
            # Tête
            remplir(
                trace(
                    (-4.4, -30.4),
                    (-1.6, -30.4),
                    (-0.8, -27.8),
                    (-3.2, -26.8),
                    (-5.0, -28.0),
                ),
                ombre,
            )
            remplir(
                trace(
                    (-6.7, -34.6),
                    (-1.6, -34.8),
                    (-0.9, -31.6, -2.4, -29.6),
                    (-4.0, -28.4, -5.8, -28.9),
                    (-6.7, -29.4, -6.6, -30.6),
                    (-7.0, -31.2),
                    (-7.9, -31.6),
                    (-6.9, -33.0),
                ),
                degrade(-7, 0, -1, 0, "#FFD8B2", peau, ombre),
            )
            remplir(
                trace(
                    (-2.4, -34.8),
                    (-0.6, -34.8),
                    (-0.4, -31.0, -2.0, -29.8),
                    (-2.4, -31.4, -3.0, -32.4),
                ),
                "#3A2228",
            )
            ovale(-2.6, -31.8, 0.55, 0.75, peau)
            courbe(-6.4, -32.8, -5.7, -33.4, -5.0, -32.8, "#2A1A20", 0.36)
            ovale(-5.8, -32.1, 0.3, 0.4, "#2A1A20")
            remplir(
                trace(
                    (-6.8, -30.5),
                    (-5.6, -31.1, -4.4, -30.3),
                    (-5.6, -30.2, -6.8, -30.5),
                ),
                "#3A2228",
            )
            remplir(
                trace((-6.3, -30.1), (-5.0, -30.2), (-5.0, -29.0, -5.9, -29.2)),
                "#8E1E32",
            )
            # Canotier
            ovale(-3.8, -34.6, 5.2, 1.05, "#D8A04E")
            ovale(-3.8, -34.9, 5.1, 0.9, paille)
            remplir(
                trace(
                    (-6.8, -35.0),
                    (-6.6, -38.0),
                    (-3.8, -38.6, -1.0, -38.0),
                    (-0.8, -35.0),
                    (-3.8, -34.2, -6.8, -35.0),
                ),
                degrade(-7, 0, -1, 0, "#FFF2C2", paille, "#D8A04E"),
            )
            remplir(
                trace(
                    (-6.8, -35.1),
                    (-6.7, -36.4),
                    (-3.8, -35.8, -0.9, -36.4),
                    (-0.8, -35.1),
                    (-3.8, -34.3, -6.8, -35.1),
                ),
                "#D81E3A",
            )
            remplir(
                trace(
                    (-1.0, -35.6),
                    (2.6, -35.4, 3.8, -31.6),
                    (2.4, -31.8),
                    (1.4, -34.0, -0.9, -34.6),
                ),
                "#D81E3A",
            )

    # 1.7 -- Masques de carnaval -----------------------------------------------

    def dame(x, y, e):
        """Volto de porcelaine et coiffe de plumes."""
        violet, or_, nacre = "#7E2EB2", "#FFC94E", "#FFFBF2"
        with repere(x, y, e):
            for k in range(11):  # plumes
                a = -168 + 15.6 * k
                c = ("#1EAEC2", "#F2407E", "#FFC94E", "#5E4ED2")[k % 4]
                plume(
                    2.2 * math.cos(math.radians(a)),
                    -23.4 + 1.6 * math.sin(math.radians(a)),
                    a,
                    10.6 - 0.12 * (k - 5) ** 2,
                    1.5,
                    c,
                    mix(c, "#FFFFFF", 0.55),
                )
            robe = trace(
                (-10.4, 2), (-9.6, -6.0, -4.0, -9.0), (4.0, -9.0), (9.8, -6.0, 10.6, 2)
            )
            remplir(robe, degrade(0, -9, 0, 2, "#C27EF2", violet, "#4E1A7E"))
            with decoupe(robe):
                remplir(
                    trace((-2.2, -9.4), (2.2, -9.4), (4.8, 2), (-4.8, 2)),
                    degrade(0, -9, 0, 2, "#FFF0B2", or_),
                )
                for k in range(5):
                    courbe(
                        -6.0,
                        -6 + 2 * k,
                        0,
                        -4.6 + 2 * k,
                        6.0,
                        -6 + 2 * k,
                        rgba("#C2722E", 170),
                        0.24,
                    )
                for s in (-1, 1):
                    for k in range(3):
                        courbe(
                            (3.0 + 1.6 * k) * s,
                            -9,
                            (4.6 + 2.0 * k) * s,
                            -4,
                            (5.4 + 2.4 * k) * s,
                            2,
                            rgba("#4E1A7E", 170),
                            0.4,
                        )
            remplir(
                trace(
                    (-3.6, -8.4),
                    (-4.6, -13.4, -3.8, -16.0),
                    (0, -14.8, 3.8, -16.0),
                    (4.6, -13.4, 3.6, -8.4),
                    (0, -6.6, -3.6, -8.4),
                ),
                degrade(-4, 0, 4, 0, "#B25EE8", violet, "#5E1E92"),
            )
            for k in range(4):
                ligne(
                    -1.2 + 0.1 * k,
                    -13.6 + 1.5 * k,
                    1.2 - 0.1 * k,
                    -12.8 + 1.5 * k,
                    or_,
                    0.28,
                )
                ligne(
                    1.2 - 0.1 * k,
                    -13.6 + 1.5 * k,
                    -1.2 + 0.1 * k,
                    -12.8 + 1.5 * k,
                    or_,
                    0.28,
                )
            # Collerette
            for k in range(15):
                a = math.radians(-196 + 15.4 * k)
                ovale(
                    5.0 * math.cos(a),
                    -16.4 + 2.7 * math.sin(a),
                    1.15,
                    1.0,
                    ("#FFFFFF", "#F2D8F2")[k % 2],
                )
            ovale(0, -16.4, 3.8, 1.7, "#E2B8E2")
            # Manches et gants
            for s in (-1, 1):
                ovale(
                    5.0 * s,
                    -12.8,
                    2.5,
                    2.9,
                    degrade(5 * s - 2.5, 0, 5 * s + 2.5, 0, "#C27EF2", violet),
                )
                courbe(3.4 * s, -11.6, 5.0 * s, -10.6, 6.8 * s, -11.8, or_, 0.44)
            remplir(
                ruban(
                    lisser([(5.8, -10.8), (6.4, -6.6), (2.8, -5.4)], 8), (1.2, 1.0, 0.7)
                ),
                nacre,
            )
            ovale(2.2, -5.4, 0.95, 0.8, nacre)
            for a, b, w1, w2 in (
                ((-5.6, -11.0), (-8.6, -8.4), 1.15, 1.0),
                ((-8.6, -8.4), (-8.7, -12.2), 1.0, 0.7),
            ):
                remplir(ruban([a, b], (w1, w2)), nacre)
            ovale(-8.6, -8.4, 1.0, 1.0, nacre)
            courbe(-8.0, -9.4, -7.7, -8.9, -7.2, -8.6, "#D8C2D8", 0.24)
            # Éventail
            for k in range(8):
                a = math.radians(-178 + 17 * k)
                b = math.radians(-178 + 17 * (k + 1))
                remplir(
                    trace(
                        (-8.8, -12.4),
                        (-8.8 + 6.2 * math.cos(a), -12.4 + 6.2 * math.sin(a)),
                        (
                            -8.8 + 6.9 * math.cos((a + b) / 2),
                            -12.4 + 6.9 * math.sin((a + b) / 2),
                            -8.8 + 6.2 * math.cos(b),
                            -12.4 + 6.2 * math.sin(b),
                        ),
                    ),
                    ("#F2407E", "#D81E5E")[k % 2],
                )
                ligne(
                    -8.8,
                    -12.4,
                    -8.8 + 6.2 * math.cos(a),
                    -12.4 + 6.2 * math.sin(a),
                    or_,
                    0.18,
                )
            ovale(-8.7, -12.4, 0.95, 0.9, nacre)
            # Masque
            remplir(
                trace(
                    (-3.5, -23.0),
                    (-3.8, -26.4, 0, -26.6),
                    (3.8, -26.4, 3.5, -23.0),
                    (3.4, -18.6, 0, -17.0),
                    (-3.4, -18.6, -3.5, -23.0),
                ),
                "#2A1A3E",
            )
            visage = trace(
                (-3.0, -22.8),
                (-3.2, -25.4, 0, -25.6),
                (3.2, -25.4, 3.0, -22.8),
                (2.9, -19.2, 0, -17.4),
                (-2.9, -19.2, -3.0, -22.8),
            )
            remplir(visage, degrade(-3, 0, 3, 0, "#FFFFFF", nacre, "#E2D2E2"))
            with decoupe(visage):
                remplir(
                    trace(
                        (0, -26),
                        (4, -26),
                        (4, -20.6),
                        (2.0, -21.0, 1.0, -22.4),
                        (0.4, -23.6, 0, -23.8),
                    ),
                    degrade(0, -26, 0, -20, "#FFF0B2", or_, "#D88A2E"),
                )
                for s in (-1, 1):
                    remplir(
                        trace(
                            (0.3 * s, -22.4),
                            (1.4 * s, -24.2, 2.9 * s, -23.2),
                            (2.4 * s, -21.4, 0.3 * s, -22.4),
                        ),
                        "#1E8EB2" if s < 0 else "#7E2EB2",
                    )
                    remplir(
                        trace(
                            (0.6 * s, -22.4),
                            (1.5 * s, -23.4, 2.4 * s, -22.8),
                            (1.6 * s, -21.8, 0.6 * s, -22.4),
                        ),
                        "#1E1024",
                    )
            courbe(0, -22.4, 0.5, -20.8, 0, -20.5, "#C8B2C2", 0.24)
            remplir(
                trace(
                    (-1.0, -19.4),
                    (-0.4, -20.0, 0, -19.7),
                    (0.4, -20.0, 1.0, -19.4),
                    (0, -18.4, -1.0, -19.4),
                ),
                "#D8143A",
            )
            # Diadème
            remplir(
                trace(
                    (-3.8, -23.6),
                    (-3.4, -27.4, 0, -28.8),
                    (3.4, -27.4, 3.8, -23.6),
                    (2.4, -25.6, 0, -25.6),
                    (-2.4, -25.6, -3.8, -23.6),
                ),
                degrade(0, -29, 0, -24, "#FFF6C8", or_, "#C2722E"),
            )
            for px, py, c in (
                (0, -27.0, "#E2203A"),
                (-1.9, -26.3, "#1EAEC2"),
                (1.9, -26.3, "#1EAEC2"),
            ):
                ovale(px, py, 0.62, 0.7, c)
                ovale(px - 0.2, py - 0.2, 0.2, 0.2, "#FFFFFF")

    def bauta(x, y, e):
        """Tricorne, cape noire et masque blanc au menton saillant."""
        nuit, or_ = "#1E1A30", "#FFC94E"
        with repere(x, y, e):
            remplir(
                trace(
                    (-9.2, 2),
                    (-9.4, -8.6, -5.0, -14.0),
                    (0, -17.0, 5.0, -14.0),
                    (9.4, -8.6, 9.4, 2),
                ),
                degrade(-9, 0, 9, 0, "#4E4678", nuit, "#0E0A1A"),
            )
            remplir(
                trace(
                    (-2.6, 2), (-3.2, -7, -1.8, -13.0), (1.8, -13.0), (3.2, -7, 2.6, 2)
                ),
                degrade(0, -13, 0, 2, "#F2445A", "#8E1230"),
            )
            for k in range(4):
                ovale(0, -8.4 + 2.3 * k, 0.42, 0.42, or_)
            for k in range(4):  # jabot de dentelle
                remplir(
                    trace(
                        (-1.9 + 0.2 * k, -13.8 + 1.4 * k),
                        (1.9 - 0.2 * k, -13.8 + 1.4 * k),
                        (2.4 - 0.2 * k, -12.0 + 1.4 * k),
                        (0, -11.0 + 1.4 * k, -2.4 + 0.2 * k, -12.0 + 1.4 * k),
                    ),
                    ("#FFFFFF", "#E2DCEE")[k % 2],
                )
            remplir(
                trace(
                    (-4.6, -13.0),
                    (-5.4, -22, -3.4, -24.4),
                    (3.4, -24.4),
                    (5.4, -22, 4.6, -13.0),
                    (0, -10.8, -4.6, -13.0),
                ),
                nuit,
            )
            masque = trace(
                (-3.0, -23.8),
                (3.0, -23.8),
                (3.7, -20.8, 2.2, -18.6),
                (2.6, -17.0, 3.9, -14.8),
                (0, -13.4, -3.9, -14.8),
                (-2.6, -17.0, -2.2, -18.6),
                (-3.7, -20.8, -3.0, -23.8),
            )
            remplir(masque, degrade(-3.6, 0, 3.6, 0, "#FFFFFF", "#FFFBF2", "#C8C2DA"))
            for s in (-1, 1):
                remplir(
                    trace(
                        (0.6 * s, -21.0),
                        (1.6 * s, -22.2, 2.8 * s, -21.2),
                        (1.8 * s, -20.2, 0.6 * s, -21.0),
                    ),
                    "#160E1E",
                )
                courbe(0.6 * s, -22.4, 1.7 * s, -23.4, 2.9 * s, -22.3, "#B2AAC8", 0.3)
                courbe(1.0 * s, -18.6, 1.9 * s, -17.0, 3.1 * s, -15.4, "#C8C2DA", 0.24)
            remplir(
                trace(
                    (-0.5, -21.6), (0.5, -21.6), (1.2, -18.6), (0, -17.8, -1.2, -18.6)
                ),
                degrade(-1, 0, 1, 0, "#FFFFFF", "#D8D2E6"),
            )
            tricorne = trace(
                (-8.4, -24.6),
                (-4.4, -22.6, 0, -24.6),
                (4.4, -22.6, 8.4, -24.6),
                (7.4, -28.6, 2.6, -28.8),
                (0, -31.0, -2.6, -28.8),
                (-7.4, -28.6, -8.4, -24.6),
            )
            remplir(tricorne, degrade(0, -31, 0, -23, "#4E4678", nuit))
            trait(
                trace(
                    (-8.4, -24.6),
                    (-4.4, -22.6, 0, -24.6),
                    (4.4, -22.6, 8.4, -24.6),
                    ferme=False,
                ),
                or_,
                0.6,
            )
            for k in range(9):  # plumetis blanc
                t = k / 8
                ovale(
                    -7.4 + 14.8 * t,
                    -25.8 - 3.2 * math.sin(math.pi * t),
                    1.0,
                    0.62,
                    "#FFFFFF",
                )

    # 1.8 -- Frise et drapeau --------------------------------------------------

    def frise():
        """Carreaux de majolique aux citrons."""
        remplir(rect(-1, 93.4, 102, 8), "#1E4EA2")
        c = 6.3
        for k in range(17):
            x = -1.6 + c * k
            remplir(
                rect(x + 0.14, 94.2, c - 0.28, 6.4),
                degrade(0, 94, 0, 100, "#FFFFFF", "#F2F4FA"),
            )
            with repere(x + c / 2, 97.4):
                if k % 2:
                    for a in range(0, 360, 90):
                        with repere(0, 0, 1, a + 45):
                            remplir(
                                trace((0, 0), (1.4, -1.5, 3.4, 0), (1.4, 1.5, 0, 0)),
                                "#1E62C2",
                            )
                            remplir(
                                trace(
                                    (0.7, 0), (1.5, -0.7, 2.6, 0), (1.5, 0.7, 0.7, 0)
                                ),
                                "#8ECEF2",
                            )
                        with repere(0, 0, 1, a):
                            remplir(
                                trace(
                                    (0.6, 0), (1.3, -0.6, 2.4, 0), (1.3, 0.6, 0.6, 0)
                                ),
                                "#FFC93E",
                            )
                    ovale(0, 0, 0.75, 0.75, "#E2622E")
                else:
                    for a, s in ((-28, 1), (208, -1), (90, 1)):
                        feuille(0.1 * s, -1.0, a, 2.9, 0.75, "#2E9A56", "#BEE28E")
                    remplir(
                        trace(
                            (-2.0, 0.5),
                            (-1.7, -1.4, 0, -1.4),
                            (1.5, -1.4, 1.9, 0.2),
                            (2.5, 0.5),
                            (1.9, 0.9),
                            (1.4, 2.3, -0.2, 2.2),
                            (-1.8, 2.2, -2.0, 0.5),
                        ),
                        degrade(-2, -1, 2, 2, "#FFF6A2", "#FFD42E", "#E89E1E"),
                    )
                    ovale(-0.8, -0.3, 0.44, 0.3, rgba("#FFFFFF", 210))
            for s in (-1, 1):  # coins
                for y in (94.2, 100.6):
                    ovale(x + c / 2 + s * (c / 2 - 0.14), y, 0.8, 0.8, "#1E62C2")
        remplir(rect(-1, 93.2, 102, 0.9), "#FFC93E")
        ligne(-1, 94.1, 101, 94.1, "#1E4EA2", 0.24)

    def drapeau():
        l, h = 21.0, 14.0
        with cadre_drapeau(l, h):
            for k, c in enumerate(("#009246", "#FFFFFF", "#CE2B37")):
                remplir(rect(k * l / 3, 0, l / 3 + 0.1, h), c)

    # 1.9 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        collines()
        colisee(66.0, 62.0, 25.0, 7.7)
        pin_parasol(97.0, 62.4, 27.0, 11.0, 4)
        pin_parasol(39.6, 62.0, 17.0, 6.4, 7)
        tour_de_pise(9.8, 62.0, 0.98)
        quai()
        vespa(32.0, 63.3, 0.5)
        canal()
        pieux(((19.0, 58.0, 74.0), (24.4, 61.0, 75.0)), "#D81E3A")
        gondole()
        bauta(62.4, 81.0, 0.86)
        dame(45.6, 81.6, 0.92)
        gondolier(83.6, 78.4, 0.92)
        coque()
        frise()
        assombrir_bords("#3E1A2E", 75)
        drapeau()
    finally:
        painter.restore()
