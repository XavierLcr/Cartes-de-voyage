################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.178 – Panama                                                             #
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


def draw_panama_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    Un porte-conteneurs franchit les écluses du canal, tiré par ses
    locomotives, entre la jungle et les tours de Panama. Au premier plan, un
    toucan à carène, la fleur du Saint-Esprit, orchidée nationale, une
    grenouille dorée et la bordure en appliqué des molas gunas.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (52.0, 13.0)
    HORIZON = 41.0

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

    def fronde(x, y, angle, l, couleur, reflet, courbure=0.12, ampleur=0.34, n=13):
        """Feuille plumeuse : fougère, flamboyant, palme."""
        with repere(x, y, 1, angle):
            axe = trace((0, 0), (l * 0.5, -l * courbure, l, l * courbure), ferme=False)
            n = n if detail else max(5, n // 2)
            pennes = QPainterPath()
            for i in range(1, n + 1):
                p = axe.pointAtPercent(i / (n + 0.6))
                w = l * ampleur * math.sin(math.pi * (0.16 + 0.76 * i / n))
                e = l * 0.32 / n
                for s in (-1, 1):
                    bx, by = p.x() + w * 0.5, p.y() + s * w
                    mx, my = p.x() + w * 0.2, p.y() + s * w * 0.55
                    pennes.moveTo(p)
                    pennes.quadTo(mx - e, my, bx, by)
                    pennes.quadTo(mx + e * 2, my, p.x() + e, p.y())
            remplir(pennes, couleur)
            trait(axe, reflet, 0.012 * l + 0.04)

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

    # 1.2 -- Ciel et baie ------------------------------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, HORIZON + 1),
            degrade(0, 0, 0, HORIZON, "#0A66B8", "#2FA0DC", "#8ED6EA", "#FFF0C8"),
        )
        halo(*SOLEIL, 46, 32, "#FFF9DC", 225)
        rayons(*SOLEIL, 26, 100, "#FFFFFF", 30)
        ovale(*SOLEIL, 4.0, 4.0, "#FFFFF4")
        alea = random.Random(507)
        for x, y, l, h in (
            (35, 27, 10, 4.6),
            (66, 30, 12, 5.2),
            (94, 16, 11, 5),
            (8, 31, 10, 4.6),
            (42, 8, 6, 2.0),
        ):
            nuage(x, y, l, h, "#FFFFFF", "#FFF4DA", "#9CC4E2", alea, 32)

    def tour(x, base, l, h, c1, c2, sommet=0):
        corps = rect(x, base - h, l, h)
        if sommet == 1:
            corps = trace(
                (x, base), (x, base - h * 0.94), (x + l, base - h), (x + l, base)
            )
        elif sommet == 2:
            corps = trace(
                (x, base),
                (x, base - h * 0.9),
                (x + l * 0.5, base - h * 1.04, x + l, base - h * 0.9),
                (x + l, base),
            )
        remplir(corps, degrade(x, 0, x + l, 0, c1, c2))
        lignes = QPainterPath()
        for j in range(1, int(h / 0.62)):
            lignes.moveTo(x + 0.12, base - j * 0.62)
            lignes.lineTo(x + l - 0.12, base - j * 0.62)
        trait(lignes, rgba("#FFFFFF", 120), 0.13)
        ligne(
            x + l * 0.36, base, x + l * 0.36, base - h * 0.94, rgba("#0E3A6E", 70), 0.12
        )

    def tour_vis(x, base, h):
        """Revolution Tower : étages en rotation autour de l'axe."""
        n = 30
        for i in range(n):
            t = i / (n - 1)
            a = t * 4.6
            y = base - t * h
            l1, l2 = 1.7 * math.cos(a), 1.7 * math.cos(a + math.pi / 2)
            remplir(rect(x - 1.75, y - h / n, 3.5, h / n + 0.04), "#1E7E72")
            for d in (l1, l2):
                remplir(
                    trace(
                        (x + d - 0.55, y),
                        (x + d + 0.55, y),
                        (x + d + 0.5, y - h / n * 0.8),
                        (x + d - 0.5, y - h / n * 0.8),
                    ),
                    mix("#3FC4A4", "#D9FFE9", 0.5 + 0.5 * math.sin(a)),
                )
            ligne(x - 1.75, y, x + 1.75, y, "#0E5A56", 0.08)

    def skyline():
        remplir(
            rect(-1, HORIZON - 1, 102, 9),
            degrade(0, HORIZON - 1, 0, HORIZON + 8, "#BDEBEA", "#5FC2D2", "#2F9ABC"),
        )
        tours = (
            (45.4, 2.2, 9, "#8FB4CC", "#E9F7FA", 0),
            (48, 1.9, 13, "#5F9CC2", "#CFECF6", 1),
            (50.4, 2.4, 10.4, "#C9A98E", "#FFF0D8", 0),
            (53, 1.8, 16, "#4F8EBA", "#D2F0FA", 1),
            (55.2, 2.4, 12, "#7FA8C4", "#EAF9FC", 2),
            (57.8, 2.0, 18.6, "#3F7EAE", "#BFE6F4", 1),
            (60.0, 2.2, 14, "#D9BFA4", "#FFF6E4", 0),
            (62.4, 1.9, 11, "#6FA4C4", "#DDF3F8", 1),
            (70.4, 2.3, 17.4, "#4A88B4", "#C9ECF6", 2),
            (72.9, 2.1, 12.6, "#8FB4CC", "#F2FBFC", 0),
            (75.2, 2.3, 15.4, "#5A96C0", "#D2F0FA", 1),
            (77.8, 2.0, 9.6, "#D2B49A", "#FFF4E0", 0),
            (80, 2.2, 12.8, "#6FA4C4", "#E2F6FA", 1),
            (82.6, 2.4, 8.4, "#8FB4CC", "#F2FBFC", 0),
        )
        for x, l, h, c1, c2, s in tours:
            tour(x, HORIZON, l, h, c1, c2, s)
        tour_vis(67.2, HORIZON, 17.6)
        reflets(
            65,
            HORIZON + 0.6,
            HORIZON + 6,
            ("#FFFFFF", "#E9FBF6"),
            random.Random(5),
            60,
            9,
        )
        # Pont des Amériques
        for x in range(15, 45, 3):
            ligne(x, HORIZON - 1.4, x, HORIZON + 0.8, "#5E7E9A", 0.24)
        ligne(4, HORIZON - 1.5, 47, HORIZON - 1.5, "#4A6A8A", 0.55)
        trait(
            trace(
                (14, HORIZON - 1.4),
                (20, HORIZON - 3.6, 24, HORIZON - 1.4),
                (30, HORIZON - 9.6, 36, HORIZON - 1.4),
                (40, HORIZON - 3.6, 45, HORIZON - 1.4),
                ferme=False,
            ),
            "#4A6A8A",
            0.42,
        )
        for i in range(12):
            x = 24.6 + i
            t = (x - 24) / 12
            ligne(
                x,
                HORIZON - 1.4,
                x,
                HORIZON - 1.4 - 8.2 * 2 * t * (1 - t),
                "#5E7E9A",
                0.13,
            )

    def jungle():
        alea = random.Random(31)
        for y, n, tons in (
            (44.4, 34, ("#2E7A5A", "#4F9E62", "#9CC97A")),
            (48, 38, ("#1A5E48", "#2F8A50", "#8EC95A")),
        ):
            for i in range(n):
                x = i * 104 / n - 2 + alea.uniform(-1, 1)
                if 30 < x < 73 and y > 45:
                    continue
                feuillu(
                    x,
                    y + alea.uniform(-0.8, 0.8),
                    2.9,
                    alea.uniform(1.8, 3.0),
                    *tons,
                    alea,
                    0.5
                )

    # 1.3 -- Écluses -----------------------------------------------------------

    def bassins():
        remplir(
            trace((-1, 47.6), (101, 46.4), (101, 101), (-1, 101)),
            degrade(0, 47, 0, 100, "#D9D6C4", "#B9B4A4", "#8E8A84"),
        )
        # Pelouses et routes de service
        remplir(
            trace((-1, 48.4), (24, 47.4), (-1, 74)),
            degrade(0, 48, 0, 74, "#8EC95A", "#3E8E4A"),
        )
        remplir(
            trace((101, 47.4), (74, 47), (101, 66)),
            degrade(0, 47, 0, 66, "#8EC95A", "#3E8E4A"),
        )
        # Bassin principal, en perspective
        eau = trace((40.4, 47.2), (60.6, 47.2), (84, 101), (9, 101))
        remplir(trace((38.8, 47.0), (62.2, 47.0), (88.4, 101), (4.6, 101)), "#F2EDDC")
        remplir(eau, degrade(0, 47, 0, 100, "#5FA89A", "#2F8E8A", "#14706E", "#0C5458"))
        with decoupe(eau):
            # Parois verticales éclairées à gauche
            remplir(
                trace((40.4, 47.2), (42.0, 47.2), (17, 101), (9, 101)),
                degrade(8, 0, 42, 0, "#6E6A66", "#A9A498"),
            )
            remplir(
                trace((60.6, 47.2), (59.0, 47.2), (76, 101), (84, 101)),
                degrade(59, 0, 84, 0, "#D9D2C0", "#8E8880"),
            )
            vagues(
                78,
                101,
                ("#9CE0D0", "#FFFFFF", "#0A4A50"),
                random.Random(3),
                170,
                14,
                80,
            )
        for s in (0, 1):  # rails des locomotives
            for d in (0.0, 1.0):
                x1 = 38.0 - d * 0.7 if s == 0 else 63.0 + d * 0.7
                x2 = 2.0 - d * 3.4 if s == 0 else 91.0 + d * 3.4
                ligne(x1, 47.4, x2, 101, "#6E6A70", 0.3)
                ligne(x1 + 0.1, 47.4, x2 + 0.16, 101, "#F2F2EA", 0.1)
        for s, (xa, xb) in ((0, (33.6, -12)), (1, (67.4, 106))):
            for i in range(8):
                t = (i / 8) ** 1.6
                x, y = xa + (xb - xa) * t, 47.4 + 53 * t
                h = 1.6 + 6 * t
                ligne(x, y, x, y - h, "#8E8A90", 0.14 + 0.3 * t)
                ovale(x, y - h, 0.4 + 0.7 * t, 0.16 + 0.26 * t, "#FFFFFF")

    def batiment(x, y, e):
        """Tour de contrôle de Miraflores : murs clairs, toit rouge."""
        with repere(x, y, e):
            halo(2, 0.4, 10, 1.1, "#3E4A4A", 140)
            remplir(rect(-7, -5.6, 14, 5.6), degrade(-7, 0, 7, 0, "#D9CDB9", "#FFFBEE"))
            remplir(
                trace((-8, -5.4), (-6, -7.4), (6, -7.4), (8, -5.4)),
                degrade(-8, 0, 8, 0, "#A83A2A", "#F0704A"),
            )
            remplir(
                rect(-3.2, -10.4, 6.4, 3.2), degrade(-3, 0, 3, 0, "#D9CDB9", "#FFFBEE")
            )
            remplir(
                trace((-4.2, -10.2), (-2.4, -12.4), (2.4, -12.4), (4.2, -10.2)),
                degrade(-4, 0, 4, 0, "#A83A2A", "#F0704A"),
            )
            for i in range(7):
                remplir(rect(-6.2 + i * 1.85, -4.4, 1.0, 1.5), "#3E6A8E")
                remplir(rect(-6.2 + i * 1.85, -2.2, 1.0, 1.6), "#4F7E9E")
            for i in range(4):
                remplir(rect(-2.6 + i * 1.4, -9.6, 1.0, 1.4), "#3E6A8E")

    def mule(x, y, e, sens):
        """Locomotive de halage, « mula »."""
        with repere(x, y, e, 0, sens):
            halo(0, 0.3, 4.4, 0.7, "#2A2A34", 170)
            remplir(
                trace(
                    (-3.6, -0.5),
                    (-3.6, -2.4),
                    (-2.8, -3.4),
                    (-0.8, -3.4),
                    (-0.6, -2.3),
                    (0.8, -2.3),
                    (1.0, -3.4),
                    (2.8, -3.4),
                    (3.6, -2.4),
                    (3.6, -0.5),
                ),
                degrade(0, -3.4, 0, -0.5, "#FFFFFF", "#D2DAE2", "#8E9AAA"),
            )
            remplir(rect(-3.6, -1.6, 7.2, 0.46), "#E9A22E")
            for px in (-2.7, 1.2):
                remplir(rect(px, -3.05, 1.5, 0.95), "#1E3E5E")
            for px in (-2.4, 2.4):
                ovale(px, -0.4, 0.55, 0.5, "#2A2A34")

    CONTENEURS = (
        "#E2443A",
        "#2F6FC4",
        "#F2B02E",
        "#2FA06A",
        "#F27A2E",
        "#7F8FA4",
        "#C8324A",
        "#38A9D4",
        "#FFFFFF",
        "#8E4AA8",
    )

    def navire():
        """Porte-conteneurs vu de face, trois quarts avant."""
        alea = random.Random(1914)
        halo(49, 90, 27, 5.4, "#08383E", 200)
        # Château et cheminée, en arrière
        remplir(rect(40.8, 32.2, 17.6, 12), degrade(40, 0, 58, 0, "#C9D2DC", "#FFFFFF"))
        remplir(
            rect(38.8, 31.2, 21.6, 2.4), degrade(39, 0, 60, 0, "#D9E0E8", "#FFFFFF")
        )
        remplir(rect(39.6, 31.7, 20, 1.1), "#1E3E5E")
        for i in range(12):
            ligne(41.4 + i * 1.6, 31.7, 41.4 + i * 1.6, 32.8, "#FFFFFF", 0.14)
        ligne(49.6, 31, 49.6, 25.4, "#8E9AAA", 0.4)
        ligne(47.4, 28.4, 51.8, 28.4, "#8E9AAA", 0.3)
        ovale(49.6, 25.2, 0.5, 0.5, "#E2443A")
        remplir(
            trace(
                (37, 48),
                (62, 48),
                (69, 60.4),
                (62, 64.4, 49.6, 65.4),
                (37, 64.4, 30.2, 60.4),
            ),
            degrade(0, 48, 0, 65, "#8E4A3E", "#B9664A", "#6E3434"),
        )
        # Conteneurs empilés : rangs de plus en plus larges vers l'avant
        for rang, (y, demi, n, etages) in enumerate(
            ((48.6, 12.0, 10, 5), (54.6, 14.6, 10, 5), (61.4, 17.4, 10, 5))
        ):
            l = 2 * demi / n
            h = l * 0.92
            for i in range(n):
                pile = (
                    etages
                    - (1 if alea.random() < 0.4 else 0)
                    - (1 if i in (0, n - 1) else 0)
                )
                for j in range(pile):
                    c = alea.choice(CONTENEURS)
                    x, yy = 49.6 - demi + i * l, y - (j + 1) * h
                    remplir(
                        rect(x + 0.05, yy + 0.05, l - 0.1, h - 0.1),
                        degrade(
                            x,
                            yy,
                            x + l,
                            yy + h,
                            mix(c, "#FFFFFF", 0.22),
                            c,
                            mix(c, "#141A3E", 0.3),
                        ),
                    )
                    if detail:
                        for k in (0.25, 0.5, 0.75):
                            ligne(
                                x + l * k,
                                yy + 0.24,
                                x + l * k,
                                yy + h - 0.24,
                                rgba("#141A3E", 80),
                                0.09,
                            )
            ligne(49.6 - demi, y + 0.1, 49.6 + demi, y + 0.1, rgba("#141A3E", 150), 0.4)
            if rang == 2:
                break
        # Coque : étrave verticale, bordé, bulbe
        coque = trace(
            (30.0, 60.6),
            (31.4, 71, 34.6, 82, 41.4, 90.6),
            (46, 92.6, 53.4, 92.6, 57.8, 90.6),
            (64.6, 82, 67.8, 71, 69.2, 60.6),
            (62, 63.8, 55, 65.4, 49.6, 65.8),
            (44.2, 65.4, 37, 63.8, 30.0, 60.6),
        )
        remplir(
            coque,
            degrade(
                30, 0, 69, 0, "#0E2E5E", "#1E5A9E", "#3E92D4", "#1A4E8E", "#0A2248"
            ),
        )
        with decoupe(coque):
            remplir(
                trace((30, 85.4), (49.6, 88.6, 69, 85.4), (69, 95), (30, 95)),
                degrade(30, 0, 69, 0, "#6E1A22", "#D93A34", "#6E1A22"),
            )
            trait(
                trace((30, 85.2), (49.6, 88.4, 69, 85.2), ferme=False), "#FFFFFF", 0.42
            )
            remplir(
                trace(
                    (49.6, 65), (47.6, 78, 48.4, 93), (50.8, 93), (51.6, 78, 49.6, 65)
                ),
                rgba("#9CD6F7", 90),
            )
            for s in (-1, 1):
                for k in range(4):
                    courbe(
                        49.6 + s * 3,
                        67 + k * 4.6,
                        49.6 + s * 10,
                        66 + k * 4.6,
                        49.6 + s * 19,
                        62 + k * 4.8,
                        rgba("#FFFFFF", 34),
                        0.16,
                    )
                ovale(49.6 + s * 8.6, 70.6, 1.0, 1.2, "#0A1E3E")
                ligne(49.6 + s * 8.6, 70.8, 49.6 + s * 8.8, 74.4, "#8E9AAA", 0.5)
                trait(
                    trace(
                        (49.6 + s * 8.8 - 1.4, 73.4),
                        (49.6 + s * 8.8, 76.4, 49.6 + s * 8.8 + 1.4, 73.4),
                        ferme=False,
                    ),
                    "#8E9AAA",
                    0.5,
                )
        trait(
            trace(
                (30.0, 60.6),
                (37, 63.8, 44.2, 65.4, 49.6, 65.8),
                (55, 65.4, 62, 63.8, 69.2, 60.6),
                ferme=False,
            ),
            "#FFFFFF",
            0.8,
        )
        trait(
            trace(
                (30.6, 60.0),
                (37, 62.8, 44.2, 64.4, 49.6, 64.8),
                (55, 64.4, 62, 62.8, 68.6, 60.0),
                ferme=False,
            ),
            rgba("#FFFFFF", 170),
            0.2,
        )
        # Moustache d'écume
        for s in (-1, 1):
            for k in range(16 if detail else 8):
                t = k / 16
                halo(
                    49.6 + s * (7 + 13 * t),
                    91.6 - 3.0 * t + 0.6 * math.sin(k * 2),
                    2.6 - t,
                    0.9,
                    "#FFFFFF",
                    190 - 90 * t,
                )

    def halage():
        for x, y, e, s, xb, yb in (
            (18.6, 73.0, 1.15, 1, 35.6, 65.0),
            (30.4, 57.0, 0.62, 1, 38.0, 52.0),
            (79.6, 73.0, 1.15, -1, 63.6, 65.0),
            (69.6, 57.4, 0.62, -1, 61.2, 52.0),
        ):
            courbe(
                x + s * 1.4 * e,
                y - 3.0 * e,
                (x + xb) / 2,
                (y + yb) / 2 - 0.6,
                xb,
                yb,
                "#F2F2EA",
                0.18,
            )
            mule(x, y, e, s)

    # 1.4 -- Toucan à carène ---------------------------------------------------

    def toucan(x, y, e, sens):
        noir, jaune = "#12141C", "#FFE23E"
        with repere(x, y, e, 0, sens):
            for i in range(4):
                plume(
                    1.6 + i * 0.3,
                    4.4,
                    72 + i * 5,
                    15 - i * 1.4,
                    2.0,
                    ("#1A1E2A", "#0E1018")[i % 2],
                    rgba("#4A5878", 150),
                )
            halo(2.0, 5.2, 2.2, 1.6, "#E9302E", 230)
            corps = trace(
                (-6.6, -11.4),
                (-9.0, -5.6, -7.4, 1.6, -2.4, 5.4),
                (0.6, 7.4, 4.0, 7.0, 5.2, 4.2),
                (7.4, -1.0, 6.0, -8.6, 1.4, -13.6),
                (-1.6, -16, -5.4, -14.6, -6.6, -11.4),
            )
            remplir(corps, degrade(-8, 0, 7, 0, "#3A4258", noir, "#0A0C12"))
            aile = trace(
                (0.4, -10.6),
                (5.2, -7.4, 7.0, -1.0, 5.6, 5.8),
                (4.6, 7.8, 3.2, 8.4, 2.4, 9.4),
                (-1.0, 4.0, -2.4, -4.4, 0.4, -10.6),
            )
            remplir(aile, degrade(-1, 0, 7, 0, "#3E4A66", "#1A1E2C", "#0E1018"))
            with decoupe(aile):
                for k in range(6):
                    courbe(
                        0.6 + k * 0.4,
                        -8.4 + k * 2.0,
                        3.6 + k * 0.3,
                        -3.6 + k * 1.8,
                        3.4 + k * 0.3,
                        8.4,
                        rgba("#7F92C0", 130),
                        0.17,
                    )
            gorge = trace(
                (-7.6, -15.6),
                (-9.6, -10.6, -9.0, -5.6, -5.6, -3.4),
                (-1.8, -3.4, 0.6, -8.0, 0.2, -13.4),
                (-1.6, -17.4, -5.6, -17.8, -7.6, -15.6),
            )
            remplir(gorge, radial(-6, -12, 9, "#FFF9A8", jaune, "#F2B01E"))
            with decoupe(gorge):
                pelage(
                    [(-7, -14), (-5, -8), (-3, -5)],
                    3,
                    0.8,
                    -0.1,
                    1,
                    ("#FFFBD0", "#E99A1A"),
                    0.09,
                    4,
                    130,
                )
            courbe(-8.0, -5.0, -5.0, -2.6, -1.8, -4.6, "#E2302E", 0.8)
            tete = trace(
                (-7.4, -15.0),
                (-8.0, -19.6, -4.6, -22.0, -1.6, -21.0),
                (1.4, -19.8, 2.4, -16, 1.2, -12.4),
                (0.2, -13.6, -0.6, -16.0, -3.0, -16.6),
                (-5.0, -16.8, -6.4, -16.0, -7.4, -15.0),
            )
            remplir(tete, degrade(-8, -20, 2, -14, "#3A4258", noir))
            # Bec multicolore
            haut = trace(
                (-6.2, -20.4),
                (-12.4, -23.0, -20.2, -21.8, -24.0, -14.4),
                (-23.4, -13.4, -22.6, -13.8, -22.2, -15.0),
                (-17.6, -17.6, -11.4, -17.0, -7.2, -16.4),
            )
            bas = trace(
                (-7.2, -16.4),
                (-11.4, -17.0, -17.6, -17.4, -21.4, -15.4),
                (-17.2, -13.4, -11.0, -13.0, -7.4, -14.0),
            )
            remplir(bas, degrade(-22, 0, -7, 0, "#C8243A", "#3EB0D4", "#5FD08E"))
            remplir(haut, degrade(0, -22.4, 0, -15, "#D9F26A", "#8EDC4A", "#4FBF6A"))
            with decoupe(haut):
                remplir(
                    trace((-25, -12), (-24.6, -18), (-21, -18.6), (-20.6, -12)),
                    "#D9303E",
                )
                remplir(
                    trace(
                        (-8, -19), (-13.4, -20.4, -17.6, -19.4), (-14, -17.6, -8, -17.4)
                    ),
                    rgba("#FF9A2E", 235),
                )
                courbe(-7, -20.9, -14, -23, -21.8, -18.4, rgba("#FFFFFF", 190), 0.5)
                for k in range(5):
                    courbe(
                        -9.6 - k * 2.4,
                        -17.0,
                        -10.0 - k * 2.4,
                        -16.6,
                        -10.4 - k * 2.4,
                        -15.8,
                        "#1E3A2A",
                        0.2,
                    )
            trait(
                trace(
                    (-7.2, -16.4),
                    (-11.4, -17.0, -17.6, -17.5, -22.0, -15.2),
                    ferme=False,
                ),
                "#1E3A2A",
                0.24,
            )
            trait(
                trace((-6.3, -20.4), (-7.2, -18, -7.4, -14.0), ferme=False),
                "#0E1018",
                0.5,
            )
            ovale(-3.6, -18.4, 1.75, 1.6, "#9CE05A")
            ovale(-3.6, -18.4, 1.35, 1.25, "#4FC4C0")
            ovale(-3.6, -18.4, 0.86, 0.84, "#14101A")
            ovale(-3.9, -18.7, 0.28, 0.28, "#FFFFFF")
            for px in (-2.2, 1.0):
                for k in range(3):
                    courbe(
                        px + k * 0.6 - 0.6,
                        5.6,
                        px + k * 0.7 - 1.0,
                        6.6,
                        px + k * 0.6 - 0.6,
                        7.8,
                        "#5F9CC4",
                        0.5,
                    )

    # 1.5 -- Fleur du Saint-Esprit, orchidée nationale -------------------------

    def peristeria(x, y, r):
        """Corolle de cire blanche abritant une colombe."""
        halo(x, y + r * 0.2, r * 1.5, r * 1.4, "#0E3A34", 90)
        for a, l in ((-90, 1.1), (-28, 1.05), (208, 1.05), (36, 1.0), (144, 1.0)):
            with repere(x, y, r, a):
                petale = trace(
                    (0, 0), (0.3, -0.62, 0.9, -0.56, l, 0), (0.9, 0.56, 0.3, 0.62, 0, 0)
                )
                remplir(petale, degrade(0, 0, l, 0, "#E2D9E9", "#FFFFFF", "#FFFDF4"))
                courbe(0.16, 0, 0.5, -0.06, l * 0.88, 0, rgba("#C9BCD9", 180), 0.03)
        ovale(
            x,
            y,
            r * 0.58,
            r * 0.6,
            radial(x - r * 0.1, y - r * 0.2, r * 0.7, "#FFFFFF", "#F7F0F2", "#C9B9CC"),
        )
        ovale(x, y + r * 0.08, r * 0.4, r * 0.42, "#B9A4B4")
        # Colombe
        for s in (-1, 1):
            aile = trace(
                (x, y + r * 0.02),
                (x + s * r * 0.26, y - r * 0.34, x + s * r * 0.5, y - r * 0.1),
                (x + s * r * 0.36, y + r * 0.2, x + s * r * 0.1, y + r * 0.26),
            )
            remplir(aile, degrade(0, y - r * 0.2, 0, y + r * 0.2, "#FFFFFF", "#EADFEA"))
            for k in range(4):
                ovale(
                    x + s * r * (0.2 + 0.06 * k),
                    y - r * 0.05 + 0.05 * r * (k % 2),
                    r * 0.025,
                    r * 0.025,
                    "#A83A6E",
                )
        remplir(
            trace(
                (x - r * 0.11, y + r * 0.3),
                (x - r * 0.14, y - r * 0.12, x, y - r * 0.2),
                (x + r * 0.14, y - r * 0.12, x + r * 0.11, y + r * 0.3),
            ),
            "#FFFFFF",
        )
        ovale(x, y - r * 0.16, r * 0.11, r * 0.11, "#FFFFFF")
        remplir(
            trace(
                (x - r * 0.05, y - r * 0.14),
                (x, y - r * 0.0),
                (x + r * 0.05, y - r * 0.14),
            ),
            "#F2B02E",
        )

    def orchidee():
        for a, l, g, c in (
            (-108, 30, 4.4, "#1E7A4A"),
            (-60, 28, 4.6, "#2F9A56"),
            (-132, 24, 4.0, "#17643E"),
        ):
            feuille(88, 98, a, l, g, c, "#A9E07A")
        trait(trace((89, 99), (87.6, 80, 85.6, 58), ferme=False), "#5E8A3E", 0.9)
        trait(trace((88.8, 99), (87.4, 80, 85.4, 58), ferme=False), "#B9DC7A", 0.26)
        for x, y, r in ((85.4, 55.6, 1.5), (87.4, 58.8, 1.9), (83.6, 61.0, 2.2)):
            ovale(
                x,
                y,
                r * 0.85,
                r,
                radial(x - r * 0.3, y - r * 0.4, r * 1.3, "#FFFFFF", "#DDE9C4"),
            )
        for x, y, r in (
            (90.4, 65.0, 4.4),
            (82.0, 70.4, 4.8),
            (92.2, 76.6, 5.0),
            (82.6, 82.6, 5.2),
        ):
            peristeria(x, y, r)

    # 1.6 -- Grenouille dorée --------------------------------------------------

    def grenouille(x, y, e):
        jaune, sombre = "#FFC81E", "#E08A14"
        with repere(x, y, e):
            halo(0.4, 0.5, 7.4, 1.4, "#0A2E2A", 200)
            for pts in (
                [(4.0, -2.0), (7.6, -4.4), (6.6, -0.6), (9.0, 0.3)],
                [(2.6, -2.0), (6.0, -5.6), (4.2, -0.6), (6.6, 0.6)],
            ):
                axe = lisser(pts, 7)
                remplir(
                    ruban(axe, (1.5, 1.25, 0.8, 0.4)),
                    sombre if pts[0][0] > 3 else jaune,
                )
                for a in (-0.6, 0.1, 0.8):
                    ligne(
                        pts[3][0],
                        pts[3][1],
                        pts[3][0] + 1.1,
                        pts[3][1] + a * 0.6,
                        sombre,
                        0.3,
                    )
            corps = trace(
                (-4.4, -4.4),
                (-1.6, -7.0, 2.4, -5.6, 5.2, -3.0),
                (6.0, -1.0, 3.0, 0.2, 0.0, 0.0),
                (-2.6, 0.0, -4.4, -1.6, -4.4, -4.4),
            )
            remplir(corps, degrade(-4, -6, 3, 0, "#FFF08A", jaune, sombre))
            tete = trace(
                (-7.8, -4.4),
                (-7.0, -7.0, -4.2, -7.6, -2.4, -6.2),
                (-1.4, -4.4, -2.4, -2.4, -4.4, -2.2),
                (-6.4, -2.2, -7.8, -3.0, -7.8, -4.4),
            )
            remplir(tete, degrade(-7, -7, -3, -2, "#FFF6A8", jaune, sombre))
            for px, py, rx, ry in (
                (-0.2, -4.9, 1.1, 0.5),
                (2.2, -3.8, 0.8, 0.5),
                (0.6, -2.8, 0.6, 0.36),
                (3.9, -2.4, 0.5, 0.34),
                (-3.2, -5.9, 0.6, 0.3),
            ):
                ovale(px, py, rx, ry, "#2A1A14")
            for pts in (
                [(-3.0, -2.6), (-4.6, -1.2), (-4.2, 0.4)],
                [(-0.6, -2.0), (-2.0, -0.6), (-1.0, 0.8)],
            ):
                axe = lisser(pts, 6)
                remplir(ruban(axe, (0.95, 0.75, 0.46)), jaune)
                for a in (-0.7, 0, 0.7):
                    ligne(
                        pts[2][0],
                        pts[2][1],
                        pts[2][0] - 0.9,
                        pts[2][1] + a * 0.5,
                        jaune,
                        0.28,
                    )
            ovale(-5.5, -5.7, 0.95, 0.9, "#FFF6B0")
            ovale(-5.6, -5.7, 0.62, 0.62, "#14101A")
            ovale(-5.8, -5.95, 0.2, 0.2, "#FFFFFF")
            courbe(-7.7, -3.9, -6.0, -3.1, -4.0, -3.7, "#8E4A14", 0.18)

    # 1.7 -- Premier plan ------------------------------------------------------

    def feuillages():
        alea = random.Random(12)
        for x, y, a, l, g, c in (
            (-3, 96, -62, 25, 5.4, "#1E7A4A"),
            (4, 98, -26, 22, 5.2, "#2F9A56"),
            (30, 99, -150, 18, 4.6, "#3FAF5E"),
            (20, 100, -58, 13, 3.8, "#17643E"),
            (101, 97, -160, 17, 4.4, "#2F9A56"),
            (70, 99, -130, 12, 3.6, "#1E7A4A"),
            (72, 100, -40, 13, 3.8, "#3FAF5E"),
        ):
            feuille(x, y, a, l, g, c, "#C9F08A")
        for x, y, a in ((-2, 70, -34), (-3, 64, 8), (1, 77, -70)):
            fronde(x, y, a, 17, "#1E7A4A", "#8EDC5A", alea.uniform(-0.2, 0.3), 1.0, 26)
        branche(
            [(-3, 84), (8, 80.4), (19, 81.0), (30, 77.4)],
            (1.9, 1.6, 1.3, 0.5),
            "#4A2E2A",
            "#8E5E40",
            "#E2B47E",
        )
        for x, y, a, l in ((28, 78, -50, 6), (30, 77.4, 10, 6), (24, 79.6, 60, 5)):
            feuille(x, y, a, l, 2.0, "#3FAF5E", "#D9F7A0")

    def mola():
        """Bande en appliqué : labyrinthes, triangles et oiseaux."""
        remplir(rect(-1, 93.2, 102, 8), "#1A1420")
        for y in (93.6, 99.2):
            for i in range(52):
                x = i * 2 - 1
                remplir(
                    trace((x, y + 0.9), (x + 1, y), (x + 2, y + 0.9)),
                    ("#F2B02E", "#E2303A", "#2FB0A4", "#F27A2E")[i % 4],
                )
        for i in range(9):
            x = 0.4 + i * 11.4
            c = ("#E2303A", "#F27A2E", "#D92E7A")[i % 3]
            remplir(rect(x, 94.9, 10.6, 4.0), c)
            for k, cc in enumerate(("#FFD23E", "#1A1420", "#2FB0A4")):
                d = 0.36 * (k + 1)
                trait(rect(x + d, 94.9 + d, 10.6 - 2 * d, 4.0 - 2 * d), cc, 0.2)
            with repere(x + 5.3, 96.95, 0.42, 0, 1 if i % 2 else -1):
                remplir(
                    trace(
                        (-6.4, 0.4),
                        (-4.6, -1.6, -3.0, -1.4),
                        (0, -3.2, 3.4, -0.6),
                        (6.6, -2.6),
                        (5.8, 1.2),
                        (1.6, 3.2, -2.4, 1.6),
                        (-4, 0.6),
                    ),
                    "#FFF3D0",
                )
                remplir(
                    trace((-1.4, 0), (1.0, -1.6, 3.0, 0.2), (1.0, 1.4, -1.4, 0)),
                    "#1A1420",
                )
                ovale(-3.7, -0.4, 0.5, 0.5, "#1A1420")

    # 1.8 -- Drapeau -----------------------------------------------------------

    def drapeau():
        l, h = 19.5, 13.0
        with cadre_drapeau(l, h):
            painter.fillRect(QRectF(0, 0, l, h), QColor("#FFFFFF"))
            painter.fillRect(QRectF(l / 2, 0, l / 2 + 0.1, h / 2), QColor("#DA121A"))
            painter.fillRect(QRectF(0, h / 2, l / 2, h / 2 + 0.1), QColor("#072357"))
            remplir(etoile(l / 4, h / 4 + 0.1, h / 8 * 1.05), "#072357")
            remplir(etoile(3 * l / 4, 3 * h / 4 + 0.1, h / 8 * 1.05), "#DA121A")

    # 1.9 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        skyline()
        volee(((40, 17, 0.7), (43.4, 15.4, 0.55), (37, 15.6, 0.5)), "#2F5E8A")
        jungle()
        bassins()
        batiment(82, 53.6, 0.92)
        navire()
        halage()
        feuillages()
        orchidee()
        toucan(15.4, 73.4, 0.98, -1)
        feuille(46, 94.6, -3, 30, 5.4, "#2F9A56", "#C9F08A")
        grenouille(60, 92.6, 0.94)
        mola()
        assombrir_bords("#06203A", 95)
        drapeau()
    finally:
        painter.restore()
