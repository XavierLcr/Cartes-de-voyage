################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.068 – Dominique                                                          #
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


def draw_dominica_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    L'île Nature : deux cascades jumelles, à la façon de Trafalgar Falls, tombent
    de la forêt humide sous le panache du Boiling Lake. Un cachalot sonde devant
    Roseau, une pirogue kalinago glisse dans la baie et une danseuse en wòb dwiyèt
    s'avance. Le sisserou, perroquet impérial et oiseau national, domine la scène
    parmi les fleurs du bwa kwaib ; une frise en madras la borde.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (38.0, 21.0)
    MADRAS = ("#C8182E", "#F2B41E", "#1E3E9E", "#1E8A5A", "#F27A2E", "#FFF6E2")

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

    def oeil(x, y, r, iris, cerne="#14101A"):
        ovale(x, y, r * 1.25, r * 1.2, cerne)
        ovale(x, y, r, r, iris)
        ovale(x, y, r * 0.55, r * 0.58, "#0B0810")
        ovale(x - r * 0.35, y - r * 0.38, r * 0.27, r * 0.27, "#FFFFFF")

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

    def rocher(x, y, rx, ry, clair, moyen, sombre, alea):
        """Bloc de pierre : arêtes irrégulières, facettes, fissures et grain."""
        n = 11
        pts = []
        for i in range(n):
            a = i * 2 * math.pi / n + alea.uniform(-0.16, 0.16)
            k = alea.uniform(0.86, 1.08)
            pts.append(
                (
                    x + rx * k * math.cos(a),
                    y
                    + ry * k * (math.sin(a) if math.sin(a) < 0 else 0.8 * math.sin(a)),
                )
            )
        bloc = trace(*pts)
        ux = vers_soleil(x, y)[0]
        remplir(
            bloc,
            degrade(
                x + ux * rx,
                y - ry,
                x - ux * rx * 0.6,
                y + ry * 0.8,
                moyen,
                mix(moyen, sombre, 0.55),
                sombre,
            ),
        )
        with decoupe(bloc):
            cx, cy = x + rx * 0.12 * ux, y - ry * 0.12
            for i in range(n):
                (xa, ya), (xb, yb) = pts[i], pts[(i + 1) % n]
                v = ((xa + xb) / 2 - x) / rx * ux - ((ya + yb) / 2 - y) / ry * 0.9
                if v > 0.35:
                    remplir(
                        trace(
                            (xa, ya),
                            (xb, yb),
                            (cx + (xb - cx) * 0.42, cy + (yb - cy) * 0.42),
                            (cx + (xa - cx) * 0.5, cy + (ya - cy) * 0.5),
                        ),
                        rgba(
                            clair, 130 + 90 * min(1, v - 0.35) + alea.uniform(-25, 25)
                        ),
                    )
                elif v < -0.4:
                    remplir(trace((xa, ya), (xb, yb), (cx, cy)), rgba(sombre, 80))
            for _ in range(nombre(rx * ry * 1.6)):
                ovale(
                    x + alea.uniform(-rx, rx),
                    y + alea.uniform(-ry, ry),
                    alea.uniform(0.06, 0.2),
                    alea.uniform(0.05, 0.13),
                    rgba(alea.choice((clair, sombre)), 120),
                )
            for _ in range(2):
                i = alea.randrange(n)
                trait(
                    trace(
                        *zigzag(
                            *pts[i],
                            x + alea.uniform(-0.4, 0.4) * rx,
                            y + alea.uniform(-0.2, 0.5) * ry,
                            5,
                            0.08 * rx,
                            alea
                        ),
                        ferme=False
                    ),
                    rgba(sombre, 190),
                    0.12,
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

    # 1.2 -- Ciel --------------------------------------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 60),
            degrade(0, 0, 0, 56, "#1E7CC4", "#5EB4E2", "#B4E2EC", "#FFF2CE", "#FFE4B4"),
        )
        halo(*SOLEIL, 48, 34, "#FFFBDC", 235)
        rayons(*SOLEIL, 30, 118, "#FFFFF0", 42)
        ovale(*SOLEIL, 4.9, 4.9, "#FFFFF4")
        alea = random.Random(1978)
        for x, y, l, h in ((55, 9, 9, 2.6), (91, 7, 10, 2.8), (10, 27, 9, 2.4)):
            nuage(x, y, l, h, "#FFFFFF", "#FFF4DE", "#9EC0DC", alea, 28)

    # 1.3 -- Montagnes et forêt humide -----------------------------------------

    def crete(points, base, tons, graine, r):
        """Versant boisé : pente fondue, houppiers serrés le long des lignes de relief."""
        alea = random.Random(graine)
        axe = lisser(points, 8)
        x1, x2 = points[0][0], points[-1][0]
        versant = trace(*axe, (x2, base), (x1, base))
        haut = min(y for _, y in axe)
        remplir(versant, degrade(0, haut, 0, base, tons[2], tons[1], tons[0]))
        with decoupe(versant):
            creux = [
                i
                for i in range(1, len(axe) - 1)
                if axe[i][1] >= axe[i - 1][1] and axe[i][1] > axe[i + 1][1]
            ]
            for i in creux:  # vallons à l'ombre
                x, y = axe[i]
                for s in (-1, 1):
                    remplir(
                        trace(
                            (x, y - 1),
                            (x + s * 2.4, (y + base) / 2, x + s * 9, base + 1),
                            (x, base + 1),
                        ),
                        rgba(tons[0], 46),
                    )
            lots = [QPainterPath() for _ in range(4)]
            for _ in range(nombre(620 / r)):  # houppiers serrés
                x, y = alea.choice(axe)
                p = alea.random() ** 1.2
                y += p * (base - y)
                a = r * alea.uniform(0.5, 1.0) * (0.7 + 0.6 * p)
                lot = lots[alea.choice((0, 1, 2, 2, 3))]
                lot.moveTo(x - a, y)
                lot.quadTo(x - 0.9 * a, y - 1.1 * a, x, y - 1.1 * a)
                lot.quadTo(x + 0.9 * a, y - 1.1 * a, x + a, y)
            for lot, c in zip(lots, tons):
                trait(lot, rgba(c, 150), 0.26 * r)
        cime = QPainterPath()
        cime.setFillRule(Qt.FillRule.WindingFill)
        for x, y in axe[:: 1 if detail else 3]:
            a = r * alea.uniform(0.4, 0.75)
            cime.addEllipse(QPointF(x, y + 0.15 * a), a, 0.8 * a)
        remplir(cime, tons[2])

    def montagnes():
        crete(
            [
                (20, 50),
                (30, 38),
                (36, 34),
                (43, 27.6),
                (49, 33),
                (56, 26),
                (64, 21),
                (72, 28),
                (82, 20),
                (92, 25),
                (103, 18),
            ],
            62,
            ("#4E9AA0", "#6EB4AC", "#8ECABC", "#B4E0C8"),
            1,
            1.0,
        )
        for k in range(7):  # vapeur du Boiling Lake
            halo(
                64.6 + 0.8 * k,
                20 - 2.0 * k,
                1.5 + 0.55 * k,
                1.5 + 0.4 * k,
                "#FFFFFF",
                200 - 20 * k,
            )
        for x, y, l in ((48, 41, 20), (74, 37, 26), (96, 36, 16)):
            halo(x, y, l, 5, "#F2FFF6", 170)
        crete(
            [
                (26, 57),
                (33, 46.6),
                (41, 38.6),
                (47, 35.6),
                (56, 37.4),
                (66, 32),
                (77, 36),
                (90, 30),
                (103, 35),
            ],
            70,
            ("#1E6E6A", "#2F8E6E", "#5EB47A", "#A4DC8E"),
            2,
            1.3,
        )

    def cascade(x, y1, y2, l, graine):
        alea = random.Random(graine)
        nappe = trace(
            (x - l * 0.62, y1),
            (x + l * 0.62, y1),
            (x + l * 0.7, (y1 + y2) / 2),
            (x + l * 1.1, y2),
            (x - l * 1.1, y2),
            (x - l * 0.7, (y1 + y2) / 2),
        )
        halo(x, (y1 + y2) / 2, 3.2 * l, (y2 - y1) * 0.62, "#E9FFFF", 90)
        remplir(nappe, degrade(0, y1, 0, y2, "#FFFFFF", "#D2F2F6", "#FFFFFF"))
        with decoupe(nappe):
            filets = (QPainterPath(), QPainterPath())
            for _ in range(nombre(70)):
                t = alea.uniform(-1, 1)
                ya = alea.uniform(y1 - 2, y2)
                lot = filets[alea.randrange(2)]
                lot.moveTo(x + t * l * 0.66, ya)
                lot.lineTo(x + t * l * 0.8, ya + alea.uniform(2, 7))
            trait(filets[0], rgba("#7EC4D9", 150), 0.24)
            trait(filets[1], "#FFFFFF", 0.3)
        for _ in range(nombre(24)):
            halo(
                x + alea.gauss(0, 1.3) * l,
                y2 + alea.uniform(-1.4, 0.8),
                alea.uniform(0.8, 1.9),
                alea.uniform(0.5, 1.2),
                "#FFFFFF",
                150,
            )

    def trafalgar():
        alea = random.Random(5)
        paroi = trace(
            (38, 67),
            (42.6, 57, 43.0, 48),
            (43.6, 42.4, 49.4, 42.2),
            (55.0, 42.8, 60.4, 41.8),
            (66.4, 41.6, 66.8, 48),
            (67.6, 58, 73, 67),
            (56, 69.4, 38, 67),
        )
        remplir(paroi, degrade(40, 40, 70, 66, "#2F7E66", "#1E5A54", "#143E48"))
        with decoupe(paroi):
            for _ in range(nombre(46)):
                x, y = alea.uniform(41, 69), alea.uniform(42, 66)
                remplir(
                    trace(
                        (x - 1.2, y),
                        (x, y - 0.9),
                        (x + 1.3, y - 0.1),
                        (x + 0.5, y + 1.6),
                        (x - 0.7, y + 1.3),
                    ),
                    rgba(alea.choice(("#6E8E7E", "#123440", "#8EB08E")), 80),
                )
        cascade(49.2, 42.6, 63.6, 1.45, 8)
        cascade(60.4, 42.2, 64.4, 1.05, 9)
        for x, y, rx, ry in (
            (40.0, 49, 3.6, 2.8),
            (43.4, 44.0, 3.4, 2.4),
            (49.4, 41.0, 3.2, 1.9),
            (54.8, 42.4, 3.1, 2.1),
            (60.6, 40.4, 3.4, 1.9),
            (66.0, 43.6, 3.4, 2.5),
            (69.6, 49, 3.4, 2.9),
            (40.0, 56, 3.2, 2.9),
            (55.0, 51.0, 1.9, 2.6),
            (69.4, 56, 3.2, 3.0),
            (36.4, 61, 3.8, 2.8),
            (41.8, 62.6, 3.0, 2.6),
            (55.2, 60, 2.1, 2.2),
            (68.8, 62.4, 3.2, 2.6),
            (74, 61.6, 4.0, 3.0),
            (33.4, 65.2, 3.4, 2.0),
            (38.4, 66, 2.8, 1.7),
        ):
            feuillu(x, y, rx, ry, "#145A4E", "#2F9A5E", "#B4E07A", alea, 0.85)
        for x, y, rx, ry in (
            (44.6, 67.4, 2.4, 1.5),
            (53.8, 66.8, 2.0, 1.2),
            (56.4, 67.8, 2.6, 1.5),
            (66.0, 67.2, 2.4, 1.4),
            (72, 66.6, 2.6, 1.7),
            (49.6, 68.6, 1.5, 0.9),
        ):
            rocher(x, y, rx, ry, "#C4CFC4", "#7E9490", "#34505A", alea)
        for x, y, a, l in (
            (44.8, 47.6, 24, 5),
            (53, 46.4, 150, 4.6),
            (57.2, 46, 40, 4.4),
            (64.6, 49, 160, 4.8),
            (45.0, 56, 10, 4.6),
            (64, 58, 170, 4.6),
        ):
            fronde(x, y, a, l, "#3E9E56", "#B4E07A")
        for k, c in enumerate(
            ("#E2483E", "#F2A43E", "#F6E05E", "#5EC46E", "#3E8EDC", "#8E5EC8")
        ):  # arc-en-ciel
            arc = QPainterPath()
            r = 14.6 - 0.62 * k
            arc.arcMoveTo(QRectF(55 - r, 60 - r, 2 * r, 2 * r), 34)
            arc.arcTo(QRectF(55 - r, 60 - r, 2 * r, 2 * r), 34, 116)
            trait(arc, rgba(c, 74), 0.62)

    # 1.4 -- Mer des Caraïbes --------------------------------------------------

    def baie():
        alea = random.Random(1493)
        mer = trace(
            (-2, 52),
            (26, 52),
            (30, 57, 32.4, 65),
            (36, 67.4, 41, 67.2),
            (47, 69.6, 53, 68.6),
            (62, 69.8, 68, 68.2),
            (84, 69.6, 103, 68.6),
            (103, 96),
            (-2, 96),
        )
        remplir(
            mer,
            degrade(
                0, 51, 0, 94, "#BFEFE6", "#4EC8CE", "#1E96B8", "#14689E", "#114A80"
            ),
        )
        trait(
            trace(
                (30.6, 58),
                (31.6, 61.6, 32.4, 65),
                (36, 67.4, 41, 67.2),
                (47, 69.6, 53, 68.6),
                (62, 69.8, 68, 68.2),
                (84, 69.6, 103, 68.6),
                ferme=False,
            ),
            rgba("#F2FFF6", 200),
            0.4,
        )
        crete(
            [(-3, 47), (4, 45.6), (10, 47.4), (18, 49.6), (27, 51.6)],
            53,
            ("#2F7E72", "#4E9E7A", "#7EC48A", "#C4E89E"),
            7,
            0.8,
        )
        couleurs = (
            "#F2C84E",
            "#E8765A",
            "#FFFFFF",
            "#6EC4D2",
            "#F29EB4",
            "#FFE9B4",
            "#8ED29E",
        )
        for i in range(12):  # Roseau, maisons créoles
            x, y = 0.4 + i * 2.05, 52.6 - 0.12 * i + (1.1 if i % 2 else 0)
            c = couleurs[i % 7]
            remplir(
                rect(x, y - 2.0, 1.75, 2.2),
                degrade(
                    x, 0, x + 1.75, 0, mix(c, "#FFFFFF", 0.3), mix(c, "#3A2A4E", 0.12)
                ),
            )
            remplir(
                trace(
                    (x - 0.25, y - 1.95),
                    (x + 0.4, y - 3.2),
                    (x + 1.35, y - 3.2),
                    (x + 2.0, y - 1.95),
                ),
                ("#C8463A", "#3E7E8E", "#A83A3E")[i % 3],
            )
            for k in (0.35, 1.05):
                remplir(rect(x + k, y - 1.5, 0.4, 0.75), "#3E4A6E")
        remplir(
            trace(
                (-2, 53.6),
                (14, 53.2, 27, 52.6),
                (30, 53.6, 26, 54.4),
                (12, 55.4, -2, 55.4),
            ),
            "#F2E2BE",
        )
        with decoupe(mer):
            reflets(30, 53, 72, ("#FFFFFF", "#FFF3C8"), alea, 90, 1.2)
            vagues(54.6, 93, ("#FFFFFF", "#B4F0EA", "#114A80"), alea, 330)

    def cachalot(x, y, e):
        """Queue d'un cachalot qui sonde, embruns et ronds dans l'eau."""
        with repere(x, y, e):
            for k in range(3):
                ovale(0, 0.4, 9 - 2.4 * k, 1.5 - 0.4 * k, rgba("#E9FFFF", 70 + 30 * k))
            remplir(
                trace(
                    (-2.4, 0.4), (-1.8, -6, -1.0, -11), (1.2, -11), (1.8, -6, 2.8, 0.4)
                ),
                degrade(-2.4, 0, 2.6, 0, "#6E86A8", "#3A4E74", "#1E2C50"),
            )
            caudale = trace(
                (0, -9.6),
                (-3.4, -11.6, -7.6, -11.4),
                (-10.6, -11.6, -12.6, -15.4),
                (-8.0, -16.8, -3.8, -15.8),
                (-1.2, -15.0, 0, -13.2),
                (1.2, -15.0, 3.8, -15.8),
                (8.0, -17.4, 12.8, -16.2),
                (10.8, -12.0, 7.6, -11.6),
                (3.4, -11.6, 0, -9.6),
            )
            remplir(caudale, degrade(-12, 0, 12, 0, "#7E98B8", "#465E88", "#24345C"))
            trait(
                trace(
                    (-12.4, -15.4),
                    (-8.0, -16.6, -3.8, -15.6),
                    (-1.2, -14.8, 0, -13.0),
                    ferme=False,
                ),
                rgba("#E2F2FF", 190),
                0.26,
            )
            for s in (-1, 1):
                courbe(0, -10.6, s * 5, -13, s * 9.4, -13.8, rgba("#16244A", 120), 0.24)
            alea = random.Random(3)
            for _ in range(nombre(46)):  # ruissellement
                px = alea.uniform(-10, 10)
                py = -11 + alea.random() * 9
                ligne(
                    px, py, px, py + alea.uniform(0.3, 1.1), rgba("#FFFFFF", 190), 0.18
                )
            for k in range(9):
                ovale(-4 + k, 0.1 + 0.3 * (k % 2), 0.9, 0.42, "#FFFFFF")

    def pirogue(x, y, e):
        """Pirogue kalinago taillée dans un gommier."""
        peau = "#A8663E"
        with repere(x, y, e):
            halo(0, 0.7, 13, 1.0, "#0F3E6E", 190)
            for px, c in ((-5.4, "#C8322E"), (-0.4, "#FFF3DC"), (4.6, "#F2B41E")):
                remplir(
                    trace(
                        (px - 1.0, -1.4),
                        (px - 1.1, -5.0),
                        (px + 0.9, -5.0),
                        (px + 1.0, -1.4),
                    ),
                    c,
                )
                ovale(px, -6.2, 0.9, 1.05, peau)
                remplir(
                    trace(
                        (px - 0.95, -6.0),
                        (px - 1.1, -7.7, px, -7.6),
                        (px + 1.1, -7.6, px + 0.95, -6.2),
                        (px, -7.0, px - 0.95, -6.0),
                    ),
                    "#1E1620",
                )
                courbe(px - 0.7, -4.6, px - 2.4, -3.6, px - 2.6, -2.4, peau, 0.42)
                courbe(px + 0.6, -4.6, px - 0.6, -4.2, px - 1.8, -4.6, peau, 0.42)
                ligne(px - 1.6, -5.4, px - 3.2, 0.6, "#8A5A36", 0.26)
                remplir(
                    trace(
                        (px - 2.8, -0.8),
                        (px - 2.3, 0.6, px - 3.0, 2.0),
                        (px - 3.9, 1.8),
                        (px - 3.8, 0.2, px - 2.8, -0.8),
                    ),
                    "#C98E5A",
                )
            coque = trace(
                (-12.6, -3.4),
                (-6, -1.4, 0, -1.4),
                (7, -1.4, 11.6, -3.0),
                (10.4, 0.6, 6, 1.0),
                (-6.4, 1.0),
                (-11.0, 0.4, -12.6, -3.4),
            )
            remplir(coque, degrade(0, -3, 0, 1, "#E2A262", "#A8623A", "#5E3230"))
            trait(
                trace(
                    (-12.6, -3.4),
                    (-6, -1.4, 0, -1.4),
                    (7, -1.4, 11.6, -3.0),
                    ferme=False,
                ),
                "#FFD9A0",
                0.3,
            )
            for k in range(7):
                px = -7.4 + 2.4 * k
                trait(
                    trace((px - 0.8, 0.2), (px, -0.8), (px + 0.8, 0.2), ferme=False),
                    "#FFE4B0",
                    0.2,
                )

    # 1.5 -- Danseuse en wòb dwiyèt --------------------------------------------

    def madras(forme, zone, pas, graine):
        """Étoffe à carreaux de madras, limitée à une forme."""
        x1, y1, x2, y2 = zone
        alea = random.Random(graine)
        with decoupe(forme):
            remplir(forme, "#E8502E")
            for sens in (0, 1):
                p = x1 if sens == 0 else y1
                while p < (x2 if sens == 0 else y2):
                    l = pas * alea.uniform(0.3, 1.0)
                    c = rgba(alea.choice(MADRAS), 150)
                    remplir(
                        (
                            rect(p, y1, l, y2 - y1)
                            if sens == 0
                            else rect(x1, p, x2 - x1, l)
                        ),
                        c,
                    )
                    p += pas * alea.uniform(0.7, 1.4)
                p = x1 if sens == 0 else y1
                while p < (x2 if sens == 0 else y2):
                    a, b = ((p, y1), (p, y2)) if sens == 0 else ((x1, p), (x2, p))
                    ligne(*a, *b, rgba("#FFF6E2", 200), pas * 0.09)
                    p += pas * 1.1

    def danseuse(x, y, e):
        peau, ombre = "#7E4A32", "#5A3024"
        with repere(x, y, e):
            halo(0, 0.6, 12, 1.5, "#123A3E", 190)
            for px in (-1.6, 2.0):
                ovale(px, 0, 1.3, 0.5, peau)
            # Jupon de dentelle puis jupe déployée
            jupon = trace(
                (-2.6, -15),
                (-6, -7, -12.6, -2.0),
                (-9, 0.6, -5.4, -0.6),
                (0, 1.4, 5.0, -0.6),
                (8.4, 0.4, 11.4, -2.4),
                (6, -8, 2.6, -15),
            )
            remplir(jupon, degrade(-12, 0, 12, 0, "#FFFFFF", "#FFFFFF", "#D9CCDC"))
            for k in range(17):
                ovale(
                    -11.2 + 1.38 * k,
                    -1.0 + 0.8 * math.sin(k * 0.62),
                    0.8,
                    0.5,
                    "#FFFFFF",
                )
            jupe = trace(
                (-2.6, -16.6),
                (-5.6, -9.4, -13.4, -5.4),
                (-10.4, -2.4, -6.0, -3.4),
                (0, -0.8, 5.4, -3.2),
                (9.4, -2.4, 12.4, -5.4),
                (5.8, -9.8, 2.6, -16.6),
            )
            madras(jupe, (-14, -17, 13, 0), 2.5, 4)
            with decoupe(jupe):
                for a, b in (
                    (-1.6, -9.6),
                    (-0.8, -4.4),
                    (0.2, 0.6),
                    (1.0, 5.4),
                    (1.8, 9.4),
                ):
                    courbe(
                        a,
                        -16.4,
                        (a + b) * 0.42,
                        -9,
                        b,
                        -1.4,
                        rgba("#4E0E1E", 110),
                        0.62,
                    )
                remplir(
                    jupe,
                    degrade(
                        -12,
                        0,
                        12,
                        0,
                        rgba("#FFFFFF", 50),
                        rgba("#FFFFFF", 0),
                        rgba("#3A0E2A", 110),
                    ),
                )
            # Bras : l'un tient la jupe, l'autre se lève
            for pts in (
                [(-2.4, -22.6), (-6.8, -19.0), (-10.4, -12.4)],
                [(2.4, -22.6), (6.8, -24.2), (9.6, -29.0)],
            ):
                axe = lisser(pts, 7)
                remplir(
                    ruban(axe, (1.1, 0.85, 0.62)), degrade(0, -30, 0, -12, peau, ombre)
                )
                hx, hy = pts[2]
                ovale(hx, hy, 0.85, 0.85, peau)
                ligne(
                    axe[-3][0] - 0.7,
                    axe[-3][1] - 0.1,
                    axe[-3][0] + 0.7,
                    axe[-3][1] + 0.1,
                    "#FFC93E",
                    0.42,
                )
            for k in (-0.5, 0.1, 0.7):
                ligne(9.6, -29.2, 9.8 + k * 1.2, -30.8, peau, 0.34)

            # Chemise blanche à volants et rubans
            corsage = trace(
                (-3.0, -23.8),
                (0, -22.6, 3.0, -23.8),
                (2.8, -19.6),
                (2.5, -15.8),
                (0, -15.0, -2.5, -15.8),
                (-2.8, -19.6),
            )
            remplir(corsage, degrade(-3, 0, 3, 0, "#FFFFFF", "#FFFFFF", "#D2C4DA"))
            for s in (-1, 1):
                manche = trace(
                    (s * 2.2, -24.0),
                    (s * 5.0, -24.4, s * 5.2, -21.4),
                    (s * 4.2, -20.2, s * 2.4, -20.6),
                )
                remplir(manche, "#FFFFFF" if s < 0 else "#EAE0F0")
                for k in range(4):
                    ovale(s * (2.8 + 0.7 * k), -20.6 - 0.2 * k, 0.55, 0.42, "#FFFFFF")
            for k in range(8):
                ovale(
                    -2.9 + 0.83 * k,
                    -23.5 + 0.9 * math.sin(math.pi * k / 7),
                    0.6,
                    0.42,
                    "#FFFFFF",
                )
                ovale(
                    -2.9 + 0.83 * k,
                    -23.4 + 0.9 * math.sin(math.pi * k / 7),
                    0.2,
                    0.2,
                    "#C8182E",
                )
            foulard = trace(
                (-3.2, -23.4), (0.4, -21.6, 2.4, -16.0), (-0.4, -16.6, -2.7, -18.6)
            )
            madras(foulard, (-4, -24, 3, -15), 1.4, 6)
            remplir(
                trace(
                    (-2.7, -16.4),
                    (0, -15.5, 2.7, -16.4),
                    (2.7, -15.4),
                    (0, -14.5, -2.7, -15.4),
                ),
                "#C8182E",
            )
            # Tête et coiffe nouée
            remplir(rect(-0.9, -25.6, 1.8, 2.4), ombre)
            for k in range(7):
                ovale(
                    -1.35 + 0.45 * k,
                    -23.5 + 0.5 * math.sin(math.pi * k / 6),
                    0.3,
                    0.3,
                    "#FFC93E",
                )
            ovale(0, -27.4, 2.15, 2.6, peau)
            halo(-0.7, -26.8, 1.2, 1.4, "#C8805A", 140)
            coiffe = trace(
                (-2.3, -27.6),
                (-3.2, -31.0, -0.8, -31.8),
                (0.2, -34.6, 2.4, -34.2),
                (1.6, -32.4, 1.9, -31.6),
                (3.4, -30.4, 2.3, -27.6),
                (1.2, -29.2, 0, -29.3),
                (-1.2, -29.2, -2.3, -27.6),
            )
            madras(coiffe, (-4, -35, 4, -27), 1.3, 9)
            trait(
                trace(
                    (-2.3, -27.8),
                    (-1.2, -29.2, 0, -29.3),
                    (1.2, -29.2, 2.3, -27.8),
                    ferme=False,
                ),
                "#F2B41E",
                0.4,
            )
            for s in (-0.8, 0.8):
                ovale(s, -27.4, 0.36, 0.26, "#FFFFFF")
                ovale(s + 0.05, -27.4, 0.2, 0.22, "#180E12")
                courbe(s - 0.5, -28.1, s, -28.5, s + 0.5, -28.1, "#241014", 0.2)
                ovale(s * 2.7, -26.0, 0.3, 0.6, "#FFC93E")
            remplir(
                trace((-0.9, -26.0), (0, -25.6, 0.9, -26.0), (0, -24.8, -0.9, -26.0)),
                "#FFFFFF",
            )
            courbe(-0.9, -26.0, 0, -24.8, 0.9, -26.0, "#A82E3A", 0.3)

    # 1.6 -- Sisserou, perroquet impérial --------------------------------------

    def sisserou(x, y, e):
        violet, nuit, mauve = "#6E3A9E", "#2E1A5E", "#B48AE0"
        vert, vertf, vertc = "#2E9A4E", "#125A40", "#8EDC6E"
        with repere(x, y, e):
            for i in range(8):  # queue rousse à pointe bleu-vert
                a = 62 + 5.4 * i
                with repere(3.6 - 0.25 * i, -3.4, 1, a):
                    penne = trace(
                        (0, 0),
                        (5, -1.6, 15.4, -1.5),
                        (17.6, 0),
                        (15.4, 1.5, 5, 1.6, 0, 0),
                    )
                    remplir(
                        penne,
                        degrade(0, 0, 17.6, 0, vertf, "#8E3A3E", "#6E2A46", "#3EB4AE"),
                    )
                    ligne(1, 0, 16.4, 0, rgba("#FFD2B4", 90), 0.16)
            corps = trace(
                (-0.6, -29.6),
                (4.8, -27.4, 6.8, -18.6),
                (8.4, -9.4, 5.0, -2.0),
                (2.0, 1.6, -2.6, 0.4),
                (-9.4, -3.4, -10.4, -12.4),
                (-10.6, -19.4, -8.4, -23.6),
                (-6, -29, -0.6, -29.6),
            )
            remplir(corps, degrade(-10, 0, 7, 0, violet, nuit))
            with decoupe(corps):  # poitrine violette, plumes ourlées de sombre
                for j in range(17):
                    for i in range(12):
                        px = -11.2 + 1.36 * i + 0.68 * (j % 2)
                        py = -27.6 + 1.6 * j
                        t = min(1, max(0, (px + 11) / 15))
                        plume(px, py, 100 - 2.4 * i, 2.9, 1.12, nuit)
                        plume(
                            px,
                            py,
                            100 - 2.4 * i,
                            2.5,
                            0.84,
                            mix(
                                mix(violet, mauve, 0.62 - 0.5 * t),
                                "#8E2E8E",
                                0.2 * (j % 3 == 0),
                            ),
                        )
            # Aile repliée
            epaule = trace(
                (-0.4, -21.6),
                (5.4, -23.4, 8.0, -15.4),
                (10.6, -6, 11.0, 5.4),
                (6.4, 2.6, 3.0, -3.0),
                (-2.6, -11.4, -0.4, -21.6),
            )
            remplir(epaule, degrade(-2, -20, 10, 2, vert, vertf))
            for i in range(8):  # rémiges
                t = i / 7
                plume(
                    6.8 - 4.8 * t,
                    -11.0 + 2.0 * t,
                    72 + 5 * t,
                    17.0 - 7.6 * t,
                    1.35,
                    (vertf, "#1E7A4A")[i % 2],
                    rgba(vertc, 150),
                )
            with decoupe(epaule):
                for j in range(9):
                    for i in range(6):
                        px, py = 7.4 - 1.75 * i + 0.8 * (j % 2), -21.4 + 1.9 * j
                        plume(px, py, 78, 3.5, 1.25, vertf)
                        plume(
                            px,
                            py,
                            78,
                            3.0,
                            0.98,
                            mix(vert, vertc, max(0, 0.7 - 0.1 * j - 0.05 * i)),
                            rgba(vertf, 90),
                        )
            remplir(
                trace(
                    (2.0, -8.4),
                    (4.8, -8.8, 6.0, -5.4),
                    (4.4, -3.6, 2.6, -5.2),
                    (1.6, -6.8, 2.0, -8.4),
                ),
                "#D2283E",
            )
            # Tête
            tete = trace(
                (-1.6, -34.4),
                (3.6, -33.6, 4.2, -27.8),
                (3.8, -23.0, -1.4, -22.2),
                (-7.4, -21.6, -9.4, -25.4),
                (-10.8, -30.4, -7.4, -33.4),
                (-4.8, -35.2, -1.6, -34.4),
            )
            remplir(tete, radial(-5.4, -31, 11, "#7E6ED2", "#4E3A9E", nuit))
            with decoupe(tete):
                for j in range(9):
                    for i in range(9):
                        px, py = -8.4 + 1.6 * i + 0.8 * (j % 2), -34.0 + 1.5 * j
                        plume(
                            px,
                            py,
                            56 + 4 * j,
                            2.3,
                            0.86,
                            (
                                mix("#4E4AA8", "#8E7EE2", 0.62 - 0.08 * i)
                                if (i + j) % 3
                                else "#3A3A8E"
                            ),
                            rgba(nuit, 120),
                        )
            # Bec
            remplir(
                trace(
                    (-8.6, -26.2),
                    (-10.8, -24.4, -11.4, -22.2),
                    (-9.8, -21.6, -7.8, -23.0),
                ),
                "#4A4250",
            )
            remplir(
                trace(
                    (-8.4, -31.8),
                    (-13.6, -31.8, -14.4, -26.6),
                    (-14.4, -24.4, -13.2, -22.6),
                    (-12.6, -25.0, -10.4, -25.6),
                    (-8.6, -26.0, -7.8, -28.0),
                ),
                degrade(-14, 0, -8, 0, "#A89CA0", "#6E6470", "#4A4250"),
            )
            courbe(-9.4, -31.0, -12.6, -30.6, -13.4, -26.8, rgba("#FFFFFF", 150), 0.34)
            ovale(-9.0, -30.4, 0.42, 0.34, "#241C2A")
            ovale(-5.6, -29.4, 1.75, 1.6, "#5E4A5E")
            oeil(-5.6, -29.4, 1.05, "#F2722E")
            # Pattes
            for px in (-3.8, 0.4):
                for k in range(3):
                    remplir(
                        ruban(
                            lisser(
                                [
                                    (px + 0.9 * k, -1.4),
                                    (px - 0.3 + 0.9 * k, 0.6),
                                    (px + 0.1 + 0.9 * k, 2.0),
                                ],
                                5,
                            ),
                            (0.62, 0.66, 0.34),
                        ),
                        ("#8E8490", "#6E6470")[k % 2],
                    )

    # 1.7 -- Bwa kwaib et premier plan -----------------------------------------

    def fleur_kwaib(x, y, e, angle):
        """Fleur papilionacée écarlate du bwa kwaib."""
        with repere(x, y, e, angle):
            ovale(0, 0, 0.42, 0.42, "#3E7E3E")
            remplir(
                trace(
                    (0, 0),
                    (1.0, -2.2, 3.4, -1.9),
                    (4.2, -0.9, 3.2, 0.0),
                    (1.4, 0.7, 0, 0),
                ),
                degrade(0, -2, 4, 0, "#F2402E", "#C8142E"),
            )
            remplir(
                trace(
                    (0, 0),
                    (1.2, 1.9, 3.6, 1.5),
                    (4.6, 0.7, 3.5, 0.1),
                    (1.6, -0.6, 0, 0),
                ),
                degrade(0, 0, 4, 2, "#FF6E4A", "#D21E2E"),
            )
            courbe(0.3, 0, 2.2, 0.1, 4.6, -0.2, "#8E0E22", 0.2)
            for k in (-0.2, 0.2):
                courbe(3.2, 0, 4.4, k, 5.2, k * 3 - 0.5, "#FFE4B4", 0.12)

    def rameau(points, largeurs, n, graine, e=1.0):
        alea = random.Random(graine)
        branche(points, largeurs, "#4E3440", "#8E6452", "#C89A78", graine)
        axe = lisser(points, 9)
        for i in range(n):
            x, y = axe[int((i + 0.7) / (n + 0.6) * (len(axe) - 1))]
            s = 1 if i % 2 else -1
            fronde(
                x,
                y,
                s * alea.uniform(40, 74) + 90 * (s < 0) * 0,
                alea.uniform(4.4, 6.2) * e,
                "#2F9A56",
                "#B4E88A",
                0.1,
                0.3,
                11,
            )
            for _ in range(3):
                fleur_kwaib(
                    x + alea.uniform(-0.8, 0.8) * e,
                    y + alea.uniform(-0.5, 0.5) * e,
                    alea.uniform(0.62, 0.84) * e,
                    alea.uniform(20, 160) * s,
                )

    def sous_bois():
        alea = random.Random(15)
        remplir(
            trace(
                (-2, 83),
                (14, 79.6, 30, 82),
                (50, 78.6, 68, 80.4),
                (86, 76, 102, 77),
                (102, 96),
                (-2, 96),
            ),
            degrade(0, 77, 0, 95, "#7EC45E", "#2F8E56", "#125A4E"),
        )
        herbes(
            420,
            (-1, 82, 101, 95),
            3.0,
            ("#A4DC6E", "#3EA05A", "#1E6E50", "#D9F08E"),
            alea,
            0.1,
        )
        for x, y, a, l in (
            (3, 93, -118, 13),
            (4, 94, -88, 14),
            (6, 94, -60, 13),
            (8, 95, -34, 12),
            (0, 92, -146, 10),
        ):
            fronde(x, y, a, l, "#1E8A54", "#A4E07E", 0.16, 0.26, 15)
        for x, y in ((14.4, 88.4), (19.6, 91.6)):  # balisiers
            courbe(x, 95, x - 0.4, y, x, y - 7, "#2F7E46", 0.5)
            for k in range(5):
                s = 1 if k % 2 else -1
                remplir(
                    trace(
                        (x, y - 6.6 + 1.3 * k),
                        (
                            x + s * 1.6,
                            y - 6.6 + 1.3 * k,
                            x + s * 3.2,
                            y - 8.6 + 1.3 * k,
                        ),
                        (x + s * 1.8, y - 5.2 + 1.3 * k, x, y - 5.2 + 1.3 * k),
                    ),
                    degrade(x - 2, 0, x + 2, 0, "#E2263E", "#F2622E"),
                )
                trait(
                    trace(
                        (x + s * 0.4, y - 6.4 + 1.3 * k),
                        (
                            x + s * 1.7,
                            y - 6.4 + 1.3 * k,
                            x + s * 3.1,
                            y - 8.4 + 1.3 * k,
                        ),
                        ferme=False,
                    ),
                    "#FFD23E",
                    0.22,
                )

    def frise():
        bande = rect(-1, 94, 102, 7)
        alea = random.Random(27)
        with decoupe(bande):
            remplir(bande, "#E8502E")
            for i in range(18):  # chaîne répétée
                for d, l, c in (
                    (0, 1.5, "#C8182E"),
                    (1.9, 0.5, "#FFF6E2"),
                    (2.7, 1.1, "#F2B41E"),
                    (4.2, 0.8, "#1E3E9E"),
                    (5.2, 0.4, "#1E8A5A"),
                ):
                    remplir(rect(-1 + 6 * i + d, 94, l, 7), rgba(c, 190))
            for y, l, c in (
                (94.6, 0.8, "#1E3E9E"),
                (95.8, 0.4, "#FFF6E2"),
                (96.6, 1.1, "#F2B41E"),
                (98.1, 0.5, "#1E8A5A"),
                (98.9, 0.9, "#C8182E"),
            ):
                remplir(rect(-1, y, 102, l), rgba(c, 165))
            fils = QPainterPath()
            for _ in range(nombre(150)):
                x = alea.uniform(0, 100)
                fils.moveTo(x, 94)
                fils.lineTo(x, 100.4)
            trait(fils, rgba("#FFFFFF", 34), 0.12)
        remplir(rect(-1, 93.7, 102, 0.5), "#FFF6E2")

    # 1.8 -- Drapeau -----------------------------------------------------------

    def drapeau():
        l, h = 21.0, 10.5
        k = l / 48
        with cadre_drapeau(l, h):
            painter.fillRect(QRectF(0, 0, l, h), QColor("#046A38"))
            for d, c in ((-3, "#FFCD00"), (-1, "#000000"), (1, "#FFFFFF")):
                painter.fillRect(QRectF(0, h / 2 + d * k, l, 2 * k), QColor(c))
            for d, c in ((-3, "#FFCD00"), (-1, "#000000"), (1, "#FFFFFF")):
                painter.fillRect(QRectF(l / 2 + d * k, 0, 2 * k, h), QColor(c))
            with repere(l / 2, h / 2, k):
                ovale(0, 0, 6, 6, "#D50032")
                for i in range(10):
                    a = math.radians(36 * i - 90)
                    remplir(
                        etoile(4.55 * math.cos(a), 4.55 * math.sin(a), 0.82), "#046A38"
                    )
                ligne(-1.7, 2.9, 1.4, 2.7, "#9C4A00", 0.42)
                remplir(
                    trace(
                        (-0.4, -2.2),
                        (-1.8, -0.4, -0.2, 2.6),
                        (1.0, 2.8),
                        (0.8, 0, 0.4, -2.0),
                    ),
                    "#9063CD",
                )
                remplir(
                    trace((0.3, -2.0), (1.6, -0.6, 1.6, 3.4), (0.6, 2.4, 0.1, 0.2)),
                    "#046A38",
                )
                ovale(0, -2.5, 0.8, 0.72, "#9063CD")
                remplir(trace((-0.6, -2.8), (-1.4, -2.4), (-0.7, -2.1)), "#FFCD00")

    # 1.9 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        montagnes()
        trafalgar()
        baie()
        cachalot(12, 65.6, 0.72)
        pirogue(27.4, 73.4, 0.74)
        volee(((24, 36, 0.7), (28, 34, 0.5), (20, 39, 0.5)), "#3E6E8E")
        sous_bois()
        rameau(
            [(103, 74), (90, 70.6), (78, 71.0), (64, 73.6)], (2.2, 1.6, 1.2, 0.5), 5, 3
        )
        sisserou(81, 69.4, 1.12)
        rameau([(103, 88), (94, 86.4), (84, 88.4)], (1.3, 0.9, 0.3), 4, 5, 0.92)
        danseuse(43.4, 92.0, 0.98)
        frise()
        assombrir_bords("#0A3A4E", 90)
        drapeau()
    finally:
        painter.restore()
