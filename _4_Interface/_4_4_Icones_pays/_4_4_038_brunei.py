################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.038 – Brunei                                                             #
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


def draw_brunei_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    Le nasique, vedette des mangroves de Brunei : chez le vieux mâle, le nez pend si bas qu'il doit
    l'écarter de la main pour manger ; son petit s'exerce déjà. Derrière, la mosquée Omar Ali
    Saifuddien au dôme d'or, sa barque de pierre et les maisons sur pilotis de Kampong Ayer, où l'on
    se déplace en bateau-taxi. Frise de jong sarat, brocart tissé de fils d'or.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (34.0, 30.0)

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

    # 1.2 -- Lagune dorée ------------------------------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 60),
            degrade(0, 0, 0, 56, "#0E7E9E", "#5EC2B2", "#D2EEB2", "#FFE69E", "#FFD27E"),
        )
        x, y = SOLEIL
        rayons(x, y, 26, 110, "#FFFBDE", 78)
        halo(x, y, 30, 27, "#FFF6B2", 250)
        alea = random.Random(1958)
        for cx, cy, l, h in (
            (60.0, 15.0, 9.0, 3.6),
            (9.0, 30.0, 8.0, 3.0),
            (66.0, 33.0, 7.0, 2.4),
        ):
            nuage(cx, cy, l, h, "#FFFFFF", "#FFF2C2", "#8EBEAE", alea, 22)

    def foret():
        alea = random.Random(6)
        fond = trace(
            (-1, 51),
            (12, 45.4, 26, 49.6),
            (44, 51.6, 60, 48.4),
            (80, 42.4, 101, 45),
            (101, 58),
            (-1, 58),
        )
        remplir(fond, degrade(0, 44, 0, 57, "#6EB27E", "#2E7E6A"))
        with decoupe(fond):
            for _ in range(26):
                feuillu(
                    alea.uniform(-1, 101),
                    alea.uniform(48, 57),
                    alea.uniform(2.4, 4.2),
                    alea.uniform(1.4, 2.4),
                    "#1E6E5E",
                    "#3E9A62",
                    "#D2DE7E",
                    alea,
                    0.8,
                )

    def mosquee(x, y):
        """Omar Ali Saifuddien, marbre blanc et dôme d'or."""
        marbre = ("#E2D6C6", "#FFFFFF", "#FFF6E2")
        with repere(x, y, 1.0):
            # Minaret
            remplir(rect(14.6, -27.0, 3.2, 28), degrade(14.6, 0, 17.8, 0, *marbre))
            for py, l in ((-24.6, 4.6), (-13.0, 4.2), (-27.4, 4.2)):
                remplir(rect(16.2 - l / 2, py, l, 0.9), "#FFFBEE")
            for py in (-21.6, -17.4, -9.6, -5.6):
                remplir(
                    trace(
                        (15.6, py + 2.0),
                        (15.6, py + 0.4),
                        (16.2, py - 0.6, 16.8, py + 0.4),
                        (16.8, py + 2.0),
                    ),
                    "#7EA2AE",
                )
            remplir(rect(15.0, -29.4, 2.4, 2.2), marbre[2])
            dome(16.2, -29.2, 1.7)
            # Corps et arcades
            remplir(rect(-14.0, -9.6, 28.0, 10.6), degrade(-14, 0, 14, 0, *marbre))
            remplir(rect(-14.6, -10.4, 29.2, 1.1), "#FFFBEE")
            for k in range(9):
                px = -12.8 + 2.95 * k
                remplir(
                    trace(
                        (px, 1.0),
                        (px, -4.8),
                        (px, -7.2, px + 1.0, -7.6),
                        (px + 2.0, -7.2, px + 2.0, -4.8),
                        (px + 2.0, 1.0),
                    ),
                    degrade(0, -7, 0, 1, "#5E92A2", "#A2CEC2"),
                )
            for px in (-13.0, 13.0, -8.4, 8.4):
                remplir(rect(px - 1.1, -12.4, 2.2, 2.2), marbre[2])
                dome(px, -12.2, 1.35)
            # Tambour et grand dôme
            remplir(rect(-6.0, -14.6, 12.0, 4.4), degrade(-6, 0, 6, 0, *marbre))
            for k in range(6):
                px = -5.2 + 1.8 * k
                remplir(
                    trace(
                        (px, -10.6),
                        (px, -12.6),
                        (px + 0.65, -13.8, px + 1.3, -12.6),
                        (px + 1.3, -10.6),
                    ),
                    "#7EA2AE",
                )
            remplir(rect(-6.6, -15.2, 13.2, 0.9), "#FFFBEE")
            dome(0, -15.0, 6.2)

    def dome(x, y, r):
        """Bulbe d'or et sa flèche."""
        contour = trace(
            (x - 0.94 * r, y),
            (x - 1.24 * r, y - 0.9 * r, x - 0.5 * r, y - 1.34 * r),
            (x - 0.12 * r, y - 1.56 * r, x, y - 1.92 * r),
            (x + 0.12 * r, y - 1.56 * r, x + 0.5 * r, y - 1.34 * r),
            (x + 1.24 * r, y - 0.9 * r, x + 0.94 * r, y),
        )
        remplir(
            contour,
            degrade(x - r, y - r, x + r, y, "#FFE27E", "#FFFBC2", "#F2B23E", "#B2742E"),
        )
        if r > 3:
            for k in (-2, -1, 0, 1, 2):
                courbe(
                    x + 0.3 * r * k,
                    y,
                    x + 0.42 * r * k,
                    y - 0.9 * r,
                    x + 0.04 * r * k,
                    y - 1.5 * r,
                    rgba("#B2742E", 120),
                    0.22,
                )
        ligne(
            x, y - 1.8 * r, x, y - 1.92 * r - 0.5 * r**0.6, "#F2B23E", 0.12 + 0.07 * r
        )

    def lagune():
        alea = random.Random(28)
        remplir(
            rect(-1, 56.0, 102, 45),
            degrade(0, 56, 0, 93, "#FFE69E", "#8ED6B2", "#2E9E9E", "#0E6278"),
        )
        with decoupe(rect(-1, 56, 102, 20)):  # reflets de la mosquée
            voile = degrade(0, 56, 0, 74, rgba("#FFFFFF", 130), rgba("#FFFFFF", 0))
            remplir(rect(20.4, 56, 28.8, 18), voile)
            remplir(rect(49.6, 56, 3.2, 18), voile)
            halo(35, 70, 6, 7, "#FFD25E", 170)
        vagues(56.6, 92, ("#FFFBDE", "#1E7E8E", "#D2F6CE"), alea, 260)
        reflets(34, 57, 82, ("#FFFFF2", "#FFE27E"), alea, 46, 9)

    def barque_de_pierre(x, y):
        """Réplique d'une barque royale, posée sur la lagune."""
        with repere(x, y, 1.0):
            ovale(0, 1.6, 13.0, 0.9, rgba("#1E5E6E", 120))
            coque = trace(
                (-14.0, -4.0),
                (-11.0, -1.2, -7, -1.2),
                (7, -1.2),
                (11.0, -1.2, 14.0, -4.0),
                (12.6, 0.6, 9.0, 1.8),
                (-9.0, 1.8),
                (-12.6, 0.6, -14.0, -4.0),
            )
            remplir(coque, degrade(0, -4, 0, 2, "#FFFBEE", "#DCC6A2"))
            trait(
                trace(
                    (-12.2, -1.6),
                    (-9, 0.2, -6, 0.2),
                    (6, 0.2),
                    (9, 0.2, 12.2, -1.6),
                    ferme=False,
                ),
                "#D29E4E",
                0.4,
            )
            for px in (-3.8, -1.3, 1.3, 3.8):
                ligne(px, -1.2, px, -5.4, "#FFFBEE", 0.6)
            for py, l in ((-5.0, 5.8), (-7.2, 3.8), (-9.2, 2.0)):
                remplir(
                    trace(
                        (-l, py),
                        (-l + 1.4, py - 0.6, -l + 1.8, py - 2.0),
                        (l - 1.8, py - 2.0),
                        (l - 1.4, py - 0.6, l, py),
                    ),
                    degrade(0, py - 2, 0, py, "#FFD25E", "#C2823E"),
                )
            ligne(0, -11.0, 0, -13.0, "#F2B23E", 0.4)

    def kampong():
        """Kampong Ayer, le village sur l'eau."""
        for x, y, e, mur, toit in (
            (3.0, 57.6, 0.86, "#8ED2E2", "#C24E3E"),
            (11.0, 58.6, 0.92, "#FFD27E", "#2E7E7E"),
            (1.0, 65.0, 1.1, "#FF9E7E", "#4E5E9E"),
            (12.0, 66.4, 1.14, "#A2DEA2", "#D2604E"),
        ):
            with repere(x, y, e):
                for px in (-3.6, -1.2, 1.2, 3.6):
                    ligne(px, -2.0, px, 3.0, "#5E3E3E", 0.5)
                    ligne(px, 3.4, px, 5.4, rgba("#3E4E5E", 110), 0.4)
                remplir(rect(-4.8, -2.2, 9.6, 0.7), "#A8704E")
                remplir(
                    rect(-4.0, -6.0, 8.0, 3.9),
                    degrade(-4, 0, 4, 0, mix(mur, "#5E4E7E", 0.2), mur),
                )
                remplir(
                    trace((-5.0, -5.8), (-2.6, -9.4), (2.6, -9.4), (5.0, -5.8)),
                    degrade(0, -9.4, 0, -5.8, mix(toit, "#FFFFFF", 0.25), toit),
                )
                for px in (-3.0, 1.4):
                    remplir(rect(px, -4.9, 1.5, 1.6), "#3E5E7E")
                remplir(rect(-0.8, -4.9, 1.5, 2.8), "#7E4E3E")

    def bateau_taxi(x, y, e):
        """Les écoliers rentrent à la maison à toute vitesse."""
        with repere(x, y, e, -5):
            for k in range(3):
                courbe(
                    -20 - 3 * k,
                    3.0 + 0.9 * k,
                    -10,
                    0.4,
                    0,
                    2.6,
                    rgba("#FFFFFF", 200 - 50 * k),
                    0.9,
                )
            ligne(-13.6, -5.0, -16.4, 1.6, "#3E3E4E", 1.0)
            remplir(rect(-16.0, -7.4, 3.4, 3.0), "#2E4E8E")
            for k, (c, p) in enumerate(
                (
                    ("#FFC93E", "#B2744E"),
                    ("#FFFFFF", "#D29A6E"),
                    ("#FF6E6E", "#B2744E"),
                    ("#FFFFFF", "#C2865A"),
                )
            ):
                px = -9.6 + 5.0 * k
                remplir(
                    trace(
                        (px - 1.9, -0.6),
                        (px - 1.7, -5.4, px, -5.4),
                        (px + 1.7, -5.4, px + 1.9, -0.6),
                    ),
                    c,
                )
                if k:
                    for s in (-1, 1):
                        ligne(px + 1.3 * s, -4.4, px + 2.3 * s, -8.2, c, 0.9)
                        ovale(px + 2.4 * s, -8.8, 0.62, 0.62, p)
                ovale(px, -7.2, 1.7, 1.8, p)
                remplir(
                    trace(
                        (px - 1.8, -7.0),
                        (px - 1.9, -9.5, px, -9.4),
                        (px + 1.9, -9.5, px + 1.8, -7.4),
                        (px, -8.5, px - 1.8, -7.0),
                    ),
                    "#1E1622",
                )
                for s in (-0.5, 0.8):
                    ovale(px + s, -7.3, 0.24, 0.32, "#1E1622")
                remplir(
                    trace(
                        (px - 0.6, -6.5),
                        (px + 0.2, -6.3, px + 1.0, -6.5),
                        (px + 0.2, -5.2, px - 0.6, -6.5),
                    ),
                    "#8E2E3E",
                )
            coque = trace(
                (-14.0, -2.4),
                (0, -0.8, 12, -2.0),
                (17.0, -2.8, 21.0, -6.0),
                (18.6, 0.4, 13.0, 2.6),
                (-12.0, 2.6),
                (-14.0, 1.0, -14.0, -2.4),
            )
            remplir(coque, degrade(0, -4, 0, 3, "#E2925E", "#8E4A3E"))
            trait(
                trace(
                    (-14.0, -1.9),
                    (0, -0.3, 12, -1.5),
                    (17.0, -2.3, 20.6, -5.4),
                    ferme=False,
                ),
                "#FFE2A2",
                0.7,
            )
        ecume = QPainterPath()
        alea = random.Random(9)
        for _ in range(26):
            ecume.addEllipse(
                QPointF(
                    x + e * alea.uniform(-19, -10), y + 1.6 - 3.4 * alea.random() ** 2
                ),
                alea.uniform(0.4, 1.2),
                alea.uniform(0.4, 1.0),
            )
        ecume.setFillRule(Qt.FillRule.WindingFill)
        remplir(ecume, "#FFFFFF")

    # 1.3 -- Le nasique --------------------------------------------------------

    def membre(points, largeurs, couleur):
        """Bras ou jambe, articulation arrondie."""
        p = ruban(lisser(points, 8), largeurs)
        p.addEllipse(QPointF(*points[0]), largeurs[0], largeurs[0])
        p.setFillRule(Qt.FillRule.WindingFill)
        remplir(p, couleur)

    def doigts(x, y, angle, couleur, ecart=20, l=3.2, n=4):
        """Main ou pied de grimpeur."""
        for k in range(n):
            a = math.radians(angle + ecart * (k - (n - 1) / 2))
            ligne(x, y, x + l * math.cos(a), y + l * math.sin(a), couleur, 1.3)

    def nasique(k, pente):
        """Assis, tourné vers la gauche ; k et pente règlent la longueur et le tombé du nez."""
        roux, feu, creme = "#C2602E", "#F29A4E", "#FFEACB"
        gris, clair, sombre = "#A8A2B2", "#D6D2DC", "#6E687E"
        face = degrade(-12, -40, 4, -32, "#FFC6A2", "#E8906A", "#B2603E")
        a = math.radians(pente)
        bout = (-6.0 + 13.0 * k * math.cos(a), -38.2 + 13.0 * k * math.sin(a))
        # Queue
        remplir(
            ruban(
                lisser([(8.0, -3.0), (15.0, -2.4), (19.0, 3.0), (17.6, 9.0)], 8),
                (1.7, 1.4, 1.0),
            ),
            "#F2EEF2",
        )
        # Bras du fond, qui écarte le nez
        membre(
            [
                (-4.0, -25.0),
                (-12.0, -16.6),
                (-18.6, -18.0),
                (bout[0] - 1.6, bout[1] + 4.4),
            ],
            (2.7, 2.4, 2.1, 1.6),
            degrade(-4, 0, -19, 0, sombre, gris),
        )
        # Corps ventru
        corps = trace(
            *lisser(
                [
                    (-8.4, -2.0),
                    (-12.0, -10.0),
                    (-10.4, -20.0),
                    (-5.6, -28.4),
                    (3.0, -30.6),
                    (9.6, -25.0),
                    (12.8, -14.0),
                    (11.0, -3.0),
                    (2.0, 0.6),
                    (-8.4, -2.0),
                ],
                8,
            )
        )
        remplir(corps, degrade(-12, -10, 13, -14, feu, roux, "#8E3E22"))
        with decoupe(corps):
            halo(-7.0, -13.0, 11.6, 15.6, creme, 255)
            halo(-7.6, -12.0, 8.6, 12.0, "#FFF6E2", 255)
            ovale(9.6, 1.4, 6.0, 5.0, "#F2EEF2")
        pelage(
            [(5.6, -26.0), (9.4, -19.0), (10.4, -9.0)],
            1.7,
            2.0,
            0.3,
            1.0,
            ("#8E3E22", "#D2703A"),
            0.2,
            3,
            70,
        )
        # Jambe
        membre(
            [(6.6, -5.2), (-6.4, -12.6), (-9.0, -1.8)],
            (4.4, 3.2, 1.7),
            degrade(-9, -13, 8, -2, clair, gris, sombre),
        )
        doigts(-9.4, -1.2, 172, clair, 14, 4.6)
        # Collerette et tête
        ovale(-1.0, -30.0, 7.6, 5.2, degrade(-8, 0, 7, 0, creme, feu, roux))
        ovale(-1.4, -37.0, 7.8, 8.0, degrade(-9, -38, 7, -34, feu, roux, "#8E3E22"))
        ovale(3.6, -36.2, 1.5, 2.0, "#D2805A")
        visage = trace(
            *lisser(
                [
                    (-9.0, -37.4),
                    (-7.4, -41.6),
                    (-2.6, -42.0),
                    (0.6, -38.0),
                    (0.4, -32.6),
                    (-3.4, -29.0),
                    (-8.0, -29.8),
                    (-9.6, -33.4),
                    (-9.0, -37.4),
                ],
                7,
            )
        )
        remplir(visage, face)
        pelage(
            [(1.2, -39.0), (1.6, -33.0), (-1.0, -28.6)],
            0.6,
            2.2,
            0.5,
            0.9,
            (feu, "#FFB87A"),
            0.24,
            8,
            50,
        )
        for px, q in ((-7.6, 1), (-2.4, -1)):
            ovale(px, -38.4, 1.4, 1.5, "#FFFFFF")
            ovale(px - 0.4, -37.9, 0.76, 0.86, "#2A1410")
            ovale(px - 0.6, -38.3, 0.26, 0.26, "#FFFFFF")
            trait(
                trace(
                    (px - 1.7, -40.6 + 0.5 * q),
                    (px, -42.4, px + 1.7, -40.6 - 0.5 * q),
                    ferme=False,
                ),
                "#8E3E22",
                0.7,
            )
        # Bouche ouverte, enfin dégagée
        bouche = trace(
            (-6.6, -33.6),
            (-3.4, -34.2, 0.0, -33.6),
            (0.4, -29.4, -3.2, -29.2),
            (-6.6, -29.4, -6.6, -33.6),
        )
        remplir(bouche, "#7E1E2E")
        with decoupe(bouche):
            remplir(rect(-7, -34.8, 8, 2.0), "#FFFFFF")
            ovale(-3.2, -29.2, 2.2, 1.4, "#FF7E7E")
        # Le nez, pendant, tiré sur le côté
        with repere(-6.0, -38.2, k, pente):
            nez = trace(
                (0, -3.0),
                (4.4, -3.6, 8.0, -4.8),
                (13.4, -5.6, 14.0, -0.8),
                (14.2, 4.2, 8.6, 4.4),
                (4.4, 3.8, 0, 3.0),
                (-2.0, 0, 0, -3.0),
            )
            remplir(nez, degrade(0, 5, 0, -5, "#FFD2B2", "#F0A07C", "#C26A46"))
            for py in (-2.2, 1.9):
                ovale(12.2, py, 0.8, 1.05, "#7E3428")
            for px in (2.4, 4.4, 6.4):
                courbe(
                    px,
                    -1.9 - 0.12 * px,
                    px + 0.9,
                    0,
                    px,
                    1.9 + 0.12 * px,
                    rgba("#A24E36", 150),
                    0.34,
                )
            ovale(9.4, 2.4, 1.9, 0.9, rgba("#FFFFFF", 110))
        doigts(bout[0] - 1.6, bout[1] + 3.4, -66, clair, 26, 3.0)
        ovale(bout[0] - 1.6, bout[1] + 3.8, 1.8, 1.6, clair)
        # Bras proche et pomme de palétuvier
        fruit(-6.0, -25.4)
        membre(
            [(5.4, -24.0), (4.0, -16.8), (0.0, -15.2), (-5.4, -21.6)],
            (3.3, 2.8, 2.5, 1.7),
            degrade(6, 0, -6, 0, roux, feu, clair, clair),
        )
        doigts(-5.8, -22.2, -118, clair, 26, 2.8)
        ovale(-5.6, -22.0, 1.8, 1.6, clair)

    def fruit(x, y):
        """Pomme de palétuvier et son calice en étoile."""
        remplir(etoile(x + 0.4, y + 1.6, 4.0, 0.52, 6, -60), "#5E9E3E")
        ovale(
            x,
            y,
            3.0,
            2.8,
            radial(x - 0.8, y - 1.0, 4.4, "#F2F6A2", "#9ED25E", "#4E8E3E"),
        )
        ovale(x - 0.9, y - 1.0, 0.8, 0.6, rgba("#FFFFFF", 170))

    # 1.4 -- La mangrove -------------------------------------------------------

    def mangrove():
        """Palétuvier : branche maîtresse, racines échasses et feuillage."""
        for pts in (
            [(101, 70), (95, 80), (94.0, 95)],
            [(101, 78), (90, 86), (87.0, 95)],
            [(101, 62), (98, 78), (99.4, 95)],
        ):
            branche(pts, (1.4, 1.0, 0.9), "#4E302E", "#8E5E46", "#D29A6E", 5)
        branche(
            [(102, 82.0), (84, 85.6), (62, 86.6), (42, 90.2)],
            (2.7, 2.2, 1.7, 0.8),
            "#4E302E",
            "#8E5E46",
            "#D29A6E",
            6,
        )

    def feuillage():
        alea = random.Random(38)
        branche(
            [(102, 3), (90, 6.0), (76, 4.0)],
            (1.2, 0.8, 0.4),
            "#4E302E",
            "#8E5E46",
            "#D29A6E",
            7,
        )
        branche(
            [(101, 14), (95, 11), (89, 6.4)],
            (0.9, 0.7, 0.4),
            "#4E302E",
            "#8E5E46",
            "#D29A6E",
            8,
        )
        for x, y in ((94.0, 9.6), (84.0, 5.4), (99.0, 14.0)):  # propagules
            remplir(
                ruban(
                    [(x, y), (x + 0.3, y + 4), (x + 0.2, y + 11.0)], (0.7, 0.8, 0.12)
                ),
                degrade(0, y, 0, y + 11, "#A8683E", "#7EB24E", "#5E8E3E"),
            )
        for x, y in (
            (76, 4),
            (81, 4.6),
            (86, 5.6),
            (91, 6.6),
            (96, 4.6),
            (100, 9),
            (97, 12.6),
            (88, 2.4),
            (101, 1),
        ):
            for k in range(4):
                a = alea.uniform(20, 175) if k else alea.uniform(200, 330)
                feuille(
                    x,
                    y,
                    a,
                    alea.uniform(6.0, 8.2),
                    1.9,
                    degrade(
                        0,
                        0,
                        8,
                        0,
                        "#1E7E4E",
                        alea.choice(("#6EC25E", "#A2D25E", "#4EAE62")),
                    ),
                    "#8ECE6E",
                )
        for x, y, a in ((46, 89.4, 200), (43, 90, 150), (45, 89.6, 240)):
            feuille(
                x, y, a, 6.0, 1.6, degrade(0, 0, 6, 0, "#1E7E4E", "#8ECE5E"), "#8ECE6E"
            )

    # 1.5 -- Frise et drapeau --------------------------------------------------

    def frise():
        """Jong sarat : fleurs d'or prises dans un treillis."""
        remplir(rect(-1, 92.9, 102, 8), degrade(0, 93, 0, 100, "#8E1238", "#5E0E2E"))
        c = 100 / 11
        treillis = QPainterPath()
        for k in range(-1, 13):
            for s in (-1, 1):
                treillis.moveTo(c * k - 0.5 * c, 96.5 + 3.8 * s)
                treillis.lineTo(c * k + 0.5 * c, 96.5 - 3.8 * s)
        trait(treillis, rgba("#F2B84E", 200), 0.34)
        for k in range(12):
            x = c * k + 0.5 * c
            for q in range(8):
                plume(
                    x,
                    96.5,
                    45 * q,
                    2.3 if q % 2 else 1.7,
                    0.62,
                    "#FFE28E" if q % 2 else "#F2A83E",
                )
            ovale(x, 96.5, 0.62, 0.62, "#8E1238")
            for s in (-1, 1):
                remplir(etoile(c * k, 96.5 + 2.2 * s, 0.9, 0.4, 4), "#FFE28E")
        ligne(-1, 92.9, 101, 92.9, "#FFE28E", 0.6)

    def drapeau():
        l, h = 25.2, 12.6
        with cadre_drapeau(l, h):
            painter.fillRect(QRectF(0, 0, l, h), QColor("#F7E017"))
            remplir(
                trace((0, 0.07 * h), (l, 0.49 * h), (l, 0.73 * h), (0, 0.31 * h)),
                "#FFFFFF",
            )
            remplir(
                trace((0, 0.31 * h), (l, 0.73 * h), (l, 0.93 * h), (0, 0.51 * h)),
                "#000000",
            )
            rouge = "#CF1126"
            with repere(l / 2, h / 2, h / 100):
                croissant(0, -2, 25, 0, -9, 21, rouge)
                remplir(rect(-1.6, -22, 3.2, 40), rouge)
                for s in (-1, 1):
                    remplir(
                        trace(
                            (0, -10),
                            (8 * s, -17, 17 * s, -12),
                            (12 * s, -8, 8 * s, -4),
                            (4 * s, -3, 0, -2),
                        ),
                        rouge,
                    )
                    remplir(
                        trace(
                            (26 * s, 14),
                            (31 * s, 4, 30 * s, -8),
                            (26 * s, -6),
                            (24 * s, 2, 21 * s, 12),
                        ),
                        rouge,
                    )
                remplir(trace((-7, -19), (0, -29, 7, -19)), rouge)
                remplir(trace((0, -36), (6, -33), (0, -30)), rouge)
                ligne(0, -36, 0, -24, rouge, 1.2)
                remplir(
                    trace((-22, 22), (0, 30, 22, 22), (22, 28), (0, 36, -22, 28)), rouge
                )

    # 1.6 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        foret()
        mosquee(35.0, 56.0)
        lagune()
        barque_de_pierre(37.0, 63.0)
        kampong()
        bateau_taxi(23.0, 80.6, 0.9)
        mangrove()
        with repere(79.6, 85.8, 1.08):
            nasique(1.0, 140)
        with repere(52.6, 88.2, 0.46):
            nasique(0.5, 158)
        feuillage()
        assombrir_bords("#0E3E4E", 70)
        frise()
        drapeau()
    finally:
        painter.restore()
