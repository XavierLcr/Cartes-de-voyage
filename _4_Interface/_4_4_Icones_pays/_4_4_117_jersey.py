################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.117 – Jersey                                                             #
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


def draw_jersey_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    Belle matinée à Jersey : le château de Mont Orgueil domine le port de Gorey, ses
    façades pastel et ses bateaux, tandis que le phare de La Corbière veille à
    l'horizon. Au premier plan, une vache jersiaise couronnée de fleurs, une laitière
    en bonnet traditionnel, un « crapaud » perché sur ses pommes de terre Jersey
    Royal et des orchis lâches ; la frise imite les mailles du fameux tricot.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (70.0, 14.0)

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

    # 1.2 -- Ciel et mer -------------------------------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 56),
            degrade(0, 0, 0, 52, "#1E6EC4", "#4EAAE6", "#A8E0F2", "#FFF4CE"),
        )
        halo(*SOLEIL, 46, 30, "#FFF9C8", 235)
        rayons(*SOLEIL, 34, 120, "#FFFFE9", 52)
        ovale(*SOLEIL, 5.2, 5.2, "#FFFFF2")
        alea = random.Random(1204)
        for x, y, l, h in (
            (41, 11, 11, 3.0),
            (94, 28, 12, 3.0),
            (62, 34, 12, 2.4),
            (6, 28, 9, 2.4),
        ):
            nuage(x, y, l, h, "#FFFFFF", "#FFF6E2", "#8EC4E2", alea, 32)

    def mer():
        alea = random.Random(1781)
        remplir(
            rect(-1, 49.6, 102, 34),
            degrade(0, 49, 0, 82, "#C4F2EE", "#5ED2D2", "#1EA0BE", "#147AA8"),
        )
        reflets(SOLEIL[0], 50, 80, ("#FFFFFF", "#FFF9D2", "#D9FFF4"), alea, 190, 1.8)
        vagues(51, 82, ("#FFFFFF", "#CFF9F2", "#1484AE"), alea, 190, -1, 101)

    # 1.3 -- Phare de La Corbière ----------------------------------------------

    def corbiere(x, y, e):
        alea = random.Random(1874)
        with repere(x, y, e):
            for dx, dy, rx, ry in (
                (-13, 1, 4, 1.8),
                (13.6, 0.6, 5, 2.4),
                (-7, -0.6, 6, 3.8),
                (7, -0.6, 7, 4.2),
                (0, -2, 8, 5.2),
            ):
                rocher(dx, dy, rx, ry, "#FFCFA8", "#C47E6E", "#7E4E62", alea)
            remplir(
                rect(-4.6, -9.6, 9.2, 4.4),
                degrade(-4.6, 0, 4.6, 0, "#FFFFFF", "#E2E6F0", "#A8B0CC"),
            )
            for px in (-2.8, 0, 2.8):
                remplir(rect(px - 0.6, -8.4, 1.2, 1.7), "#5E86AE")
            remplir(
                trace((-2.5, -9.4), (-1.75, -24), (1.75, -24), (2.5, -9.4)),
                degrade(-2.4, 0, 2.4, 0, "#FFFFFF", "#F2F4FA", "#A8B4D2"),
            )
            for yy in (-12.6, -16.6, -20.4):
                remplir(rect(-0.42, yy, 0.84, 1.3), "#4E6E9E")
            remplir(rect(-2.7, -24.8, 5.4, 1.0), "#FFFFFF")
            for k in range(7):
                ligne(-2.6 + 0.87 * k, -26.2, -2.6 + 0.87 * k, -24.6, "#5E6E8E", 0.16)
            ligne(-2.6, -26.2, 2.6, -26.2, "#5E6E8E", 0.22)
            remplir(
                rect(-1.4, -27.6, 2.8, 2.9),
                degrade(-1.4, 0, 1.4, 0, "#FFF6B4", "#FFD24E", "#E2A03E"),
            )
            for px in (-0.7, 0, 0.7):
                ligne(px, -27.6, px, -24.8, "#3E4E72", 0.16)
            remplir(
                trace((-1.9, -27.5), (-1.5, -29.8, 0, -30.0), (1.5, -29.8, 1.9, -27.5)),
                degrade(-1.8, 0, 1.8, 0, "#F25E4E", "#A82A3E"),
            )
            ligne(0, -30, 0, -31.8, "#3E4E72", 0.22)
            for dx in (-14, -7, 1, 9, 15):
                halo(dx, 2.6, 4.4, 0.75, "#FFFFFF", 235)

    # 1.4 -- Mont Orgueil et port de Gorey -------------------------------------

    def mont_orgueil():
        alea = random.Random(1212)
        # Rocher et pentes herbeuses
        colline = trace(
            (-2, 66),
            (-2, 53),
            (5, 50.4),
            (10, 46.0),
            (17, 42.8),
            (26, 40.2),
            (36, 41.0),
            (43, 44.4),
            (49, 48.6),
            (54, 54.6),
            (60, 59.6),
            (62, 66),
        )
        remplir(colline, degrade(0, 40, 0, 66, "#B8CE5E", "#6EA84E", "#3E7E52"))
        with decoupe(colline):
            for k in range(24):
                x = -1 + 2.7 * k + alea.uniform(-1, 1)
                haut = 41 + 0.011 * (x - 28) ** 2 + alea.uniform(1.6, 5)
                rocher(
                    x,
                    haut + 2.4,
                    alea.uniform(1.8, 3.4),
                    alea.uniform(1.6, 3.4),
                    "#F2C49A",
                    "#B87E6E",
                    "#7E5662",
                    alea,
                )
            for _ in range(nombre(110)):
                x, y = alea.uniform(-1, 61), alea.uniform(44, 64)
                r = alea.uniform(0.6, 1.3)
                courbe(
                    x - r,
                    y + 0.5,
                    x,
                    y - r,
                    x + r,
                    y + 0.5,
                    alea.choice(("#D9E26E", "#3E7E4A", "#8EBE5A", "#FFD93E")),
                    0.45,
                )

    def muraille(x1, x2, haut, bas, t=0):
        """Pan de mur crénelé en granite rose ; t = part d'ombre."""
        alea = random.Random(int(10 * x1 + haut))
        clair, moyen, sombre = (
            mix(c, "#5E4A72", t) for c in ("#FFE9C8", "#E9BE98", "#A87E7E")
        )
        mur = rect(x1, haut, x2 - x1, bas - haut)
        remplir(mur, degrade(x1, 0, x2, 0, clair, moyen, sombre))
        n = max(2, round((x2 - x1) / 1.7))
        pas = (x2 - x1) / n
        for k in range(n):
            remplir(
                rect(x1 + pas * k + pas * 0.12, haut - 0.95, pas * 0.62, 1.05),
                degrade(x1, 0, x2, 0, clair, moyen, sombre),
            )
        with decoupe(mur):
            for _ in range(nombre(int((x2 - x1) * (bas - haut) * 0.75))):
                px, py = alea.uniform(x1, x2), alea.uniform(haut, bas)
                remplir(
                    rect(px, py, alea.uniform(0.5, 1.1), 0.36),
                    rgba(
                        alea.choice(("#FFF6E2", "#A8726E", "#D9A07E", "#8E667A")), 130
                    ),
                )
        ligne(x1, haut + 0.05, x2, haut + 0.05, rgba("#FFFBEA", 200), 0.22)
        for k in range(max(1, int((x2 - x1) / 3.6))):
            px = x1 + (x2 - x1) * (k + 0.5) / max(1, int((x2 - x1) / 3.6))
            remplir(
                trace(
                    (px - 0.3, haut + 3.2),
                    (px - 0.3, haut + 1.8),
                    (px, haut + 1.3, px + 0.3, haut + 1.8),
                    (px + 0.3, haut + 3.2),
                ),
                "#4E3650",
            )

    def chateau():
        muraille(20.4, 34.0, 25.6, 36.6, 0.10)
        muraille(17.8, 22.4, 23.4, 36.6)
        muraille(31.6, 37.2, 22.4, 37.4, 0.06)
        muraille(24.6, 29.0, 20.6, 30.0, 0.04)
        muraille(11.6, 19.6, 30.6, 41.0, 0.08)
        muraille(36.4, 42.4, 31.2, 42.2, 0.12)
        muraille(14.8, 39.4, 34.8, 44.4)
        muraille(5.6, 12.6, 37.6, 48.2)
        muraille(41.0, 46.8, 38.0, 47.8, 0.05)
        muraille(8.4, 28.0, 42.4, 50.0, 0.05)
        muraille(27.0, 50.6, 44.6, 51.4, 0.12)
        muraille(49.2, 53.4, 46.4, 55.6)
        remplir(
            trace(
                (29.4, 51.4),
                (29.4, 48.0),
                (29.6, 46.6, 31.0, 46.2),
                (32.4, 46.6, 32.6, 48.0),
                (32.6, 51.4),
            ),
            "#4E3650",
        )

    def gorey():
        """Quai de Gorey : maisons pastel alignées au pied du château."""
        alea = random.Random(1820)
        tons = (
            "#FFF6E0",
            "#F6C6B8",
            "#BEDDEB",
            "#FFE6A0",
            "#D2E8C4",
            "#FFFFFF",
            "#F2B6A0",
            "#CFC8EA",
        )
        x = -1.6
        for k in range(13):
            l = alea.uniform(3.6, 4.7)
            h = alea.uniform(5.4, 7.6)
            base = 64.6
            remplir(
                rect(x, base - h, l, h),
                degrade(x, 0, x + l, 0, tons[k % 8], mix(tons[k % 8], "#8E7EAE", 0.24)),
            )
            remplir(
                trace(
                    (x - 0.25, base - h + 0.1),
                    (x + 0.4, base - h - 1.9),
                    (x + l - 0.4, base - h - 1.9),
                    (x + l + 0.25, base - h + 0.1),
                ),
                degrade(0, base - h - 2, 0, base - h, "#7E8EAE", "#4E5E82"),
            )
            remplir(rect(x + l - 1.3, base - h - 2.9, 0.8, 1.5), "#C87E62")
            for j in range(2):
                px = x + l * (0.27 + 0.46 * j)
                for yy in ((-h + 0.9, -h + 3.2) if h > 6.2 else (-h + 0.9,)):
                    remplir(rect(px - 0.52, base + yy, 1.04, 1.3), "#FFFFFF")
                    remplir(rect(px - 0.36, base + yy + 0.14, 0.72, 1.02), "#3E6288")
            remplir(
                rect(x + l * 0.5 - 0.42, base - 1.9, 0.84, 1.9),
                alea.choice(("#C8323E", "#1E6E8E", "#2E7E52", "#3E3A6E")),
            )
            x += l
        remplir(
            trace((-2, 64.4), (56, 64.4), (62.6, 65.4), (62.6, 68.4), (-2, 68.4)),
            degrade(0, 64, 0, 68, "#F2D9B8", "#B08E86", "#6E5A6E"),
        )
        for k in range(nombre(60)):
            px, py = alea.uniform(-1, 61), alea.uniform(65.2, 68)
            remplir(
                rect(px, py, 1.0, 0.36), rgba(alea.choice(("#FFF0D9", "#7E6272")), 130)
            )
        halo(28, 68.5, 38, 0.8, "#FFFFFF", 190)

    def bateau(x, y, e, coque, voile=None):
        with repere(x, y, e):
            halo(0, 0.5, 5.2, 0.6, "#0E4E72", 150)
            if voile:
                ligne(0, -10.6, 0, -1, "#8E6E5E", 0.32)
                remplir(
                    trace((0.3, -10.2), (4.2, -5.4, 4.4, -2.2), (0.3, -2.0)),
                    degrade(0, 0, 4.4, 0, "#FFFFFF", voile),
                )
                remplir(
                    trace((-0.3, -9.2), (-3.0, -4.8, -3.8, -2.2), (-0.3, -2.0)), voile
                )
            else:
                remplir(rect(-1.4, -3.4, 2.8, 2.2), "#FFFFFF")
                remplir(rect(-1.0, -3.0, 2.0, 0.9), "#3E6E9E")
                ligne(1.4, -5.6, 1.4, -1.4, "#8E6E5E", 0.24)
            remplir(
                trace((-4.6, -1.7), (4.9, -1.9), (3.6, 0.5), (0, 0.9, -3.7, 0.5)),
                degrade(0, -1.8, 0, 0.8, coque, mix(coque, "#141A3E", 0.45)),
            )
            ligne(-4.5, -1.6, 4.8, -1.8, "#FFFFFF", 0.3)

    def mouette(x, y, e, angle):
        with repere(x, y, e, angle):
            for s, tons in ((-1, ("#FFFFFF", "#B8C8DE")), (1, ("#F2F6FC", "#8EA2C4"))):
                aile = trace(
                    (0, -0.6),
                    (3.4 * s, -5.0, 7.4 * s, -4.2),
                    (10.4 * s, -3.4, 13.2 * s, -0.4),
                    (9.4 * s, -2.0, 6.8 * s, -1.6),
                    (3.4 * s, -1.4, 0.4 * s, 1.4),
                )
                remplir(aile, degrade(0, -4, 0, 1, *tons))
                remplir(
                    trace(
                        (13.2 * s, -0.4),
                        (11.4 * s, -2.6, 9.6 * s, -3.4),
                        (9.8 * s, -2.4, 10.0 * s, -1.9),
                    ),
                    "#2E3650",
                )
            remplir(
                trace(
                    (-4.6, 1.6),
                    (-1.6, -1.6, 2.4, -0.9),
                    (4.6, -1.4, 5.0, 0.2),
                    (3.6, 1.8, 0, 1.9),
                    (-3.0, 2.2, -4.6, 1.6),
                ),
                degrade(0, -1, 0, 2, "#FFFFFF", "#C4D2E6"),
            )
            remplir(trace((4.8, -0.4), (6.8, 0.4), (4.8, 0.7)), "#FFB43E")
            ovale(3.9, -0.2, 0.24, 0.24, "#1A1A2E")

    # 1.5 -- Premier plan ------------------------------------------------------

    def falaise():
        alea = random.Random(77)
        pre = trace(
            (-2, 97),
            (-2, 80.6),
            (10, 78.2, 24, 80.2),
            (42, 82.6, 58, 79.6),
            (76, 75.4, 102, 74.6),
            (102, 97),
        )
        remplir(pre, degrade(0, 75, 0, 95, "#C4DE62", "#6EB04E", "#2E7E4E"))
        with decoupe(pre):
            herbes(
                330,
                (-1, 80.4, 101, 96),
                2.4,
                ("#E2F28E", "#3E8E46", "#94CC5A", "#1E6E46"),
                alea,
                0.5,
            )

    def laitiere(x, y, e):
        """Laitière au grand bonnet blanc, bidon de cuivre à la main."""
        peau = "#F6C8A2"
        with repere(x, y, e):
            halo(0, 0.3, 5.4, 0.9, "#1E5E3E", 190)
            for px in (-1.4, 1.4):
                remplir(rect(px - 0.45, -2.6, 0.9, 2.2), "#F2F0F4")
                remplir(
                    trace(
                        (px - 0.6, -0.8),
                        (px + 0.6, -0.8),
                        (px + 1.5, 0.3),
                        (px - 0.6, 0.3),
                    ),
                    "#4E322E",
                )
            jupe = trace(
                (-2.0, -12.4),
                (2.0, -12.4),
                (4.2, -7, 4.8, -2.2),
                (0, -1.0, -4.8, -2.2),
                (-4.2, -7, -2.0, -12.4),
            )
            remplir(jupe, degrade(-4.8, 0, 4.8, 0, "#E2545E", "#B8324E", "#7E1E46"))
            with decoupe(jupe):
                for k in range(9):
                    courbe(
                        -0.44 * 4 + 0.44 * k,
                        -12,
                        -3.4 + 0.85 * k,
                        -7,
                        -4.6 + 1.15 * k,
                        -1.4,
                        rgba("#5E1238", 100),
                        0.24,
                    )
            remplir(
                trace(
                    (-1.7, -12.4),
                    (1.7, -12.4),
                    (2.9, -7.4, 2.8, -3.6),
                    (0, -2.9, -2.8, -3.6),
                    (-2.9, -7.4, -1.7, -12.4),
                ),
                degrade(-2.8, 0, 2.8, 0, "#FFFFFF", "#D2DCEC"),
            )
            corsage = trace(
                (-2.1, -12.2),
                (-2.7, -16.4, -1.9, -17.6),
                (0, -18.2, 1.9, -17.6),
                (2.7, -16.4, 2.1, -12.2),
            )
            remplir(corsage, degrade(-2.4, 0, 2.4, 0, "#4E6EAE", "#2E3E7E"))
            remplir(trace((-1.5, -17.8), (1.5, -17.8), (0, -14.0)), "#FFFFFF")
            for pts in (
                [(-1.9, -17.0), (-4.2, -14.0), (-4.7, -10.4)],
                [(1.9, -17.0), (4.3, -14.6), (4.0, -11.0)],
            ):
                remplir(ruban(lisser(pts, 8), (1.9, 1.6, 1.0)), "#FFFFFF")
                ovale(*pts[2], 0.62, 0.62, peau)
            with repere(-4.8, -9.8, 1):  # bidon jersiais
                courbe(-1.0, -0.4, 0, -2.0, 1.0, -0.4, "#8E5A3E", 0.3)
                remplir(
                    trace(
                        (-0.8, -0.6),
                        (0.8, -0.6),
                        (0.9, 0.6),
                        (1.7, 1.8, 1.8, 3.8),
                        (0, 4.6, -1.8, 3.8),
                        (-1.7, 1.8, -0.9, 0.6),
                    ),
                    degrade(-1.8, 0, 1.8, 0, "#FFE2B4", "#E2A05E", "#8E5236"),
                )
                ovale(0, -0.6, 0.95, 0.32, "#FFF2D9")
            remplir(rect(-0.55, -18.9, 1.1, 1.4), "#E2A884")
            # Cheveux, visage, coiffe à volant
            ovale(0, -21.0, 2.5, 2.7, "#8E5232")
            ovale(0, -20.7, 1.85, 2.15, peau)
            coiffe = trace(
                (-2.5, -19.0),
                (-4.2, -21.4, -3.0, -23.6),
                (-2.6, -26.4, 0, -26.2),
                (2.6, -26.4, 3.0, -23.6),
                (4.2, -21.4, 2.5, -19.0),
                (2.7, -21.6, 1.8, -22.4),
                (0, -23.6, -1.8, -22.4),
                (-2.7, -21.6, -2.5, -19.0),
            )
            remplir(coiffe, degrade(-3, 0, 3, 0, "#FFFFFF", "#F2F4FA", "#C4CCE2"))
            for k in range(9):
                a = math.radians(200 + 17.5 * k)
                courbe(
                    2.2 * math.cos(a),
                    -21.2 + 2.2 * math.sin(a),
                    2.8 * math.cos(a + 0.1),
                    -21.2 + 2.9 * math.sin(a + 0.1),
                    3.2 * math.cos(a),
                    -21.4 + 3.5 * math.sin(a),
                    rgba("#8E9CC4", 120),
                    0.16,
                )
            for s in (-1, 1):
                courbe(1.9 * s, -18.8, 1.2 * s, -17.8, 0.1 * s, -17.6, "#F2F4FA", 0.4)
                ovale(0.72 * s, -20.7, 0.24, 0.3, "#3A2430")
                ovale(1.15 * s, -19.9, 0.42, 0.26, rgba("#F27E7E", 130))
            courbe(-0.6, -19.6, 0, -19.0, 0.6, -19.6, "#B83A4A", 0.24)

    def vache(x, y, e):
        """Jersiaise de face : chanfrein creux, grands yeux noirs, mufle cerclé de crème."""
        fauve, clair, fonce = "#C8844E", "#F2C08A", "#7E4A3A"
        alea = random.Random(1763)
        with repere(x, y, e):
            poitrail = trace(
                (-12.6, 24),
                (-14.6, 12, -9.6, 5.6),
                (-6, 1, 0, 1),
                (6, 1, 9.6, 5.6),
                (14.6, 12, 12.6, 24),
            )
            remplir(poitrail, degrade(-13, 0, 13, 0, "#E2A468", fauve, "#8E5240"))
            with decoupe(poitrail):
                pelage(
                    [
                        (-10, 12),
                        (-7, 18),
                        (-2, 20),
                        (4, 19),
                        (9, 14),
                        (0, 14),
                        (-4, 11),
                        (6, 9),
                    ],
                    2.2,
                    1.6,
                    0.35,
                    1.0,
                    (rgba(fonce, 120), rgba(clair, 170), rgba("#A8643E", 200)),
                    0.24,
                    5,
                    80,
                )
                halo(0, 20, 7, 7, "#FFE4BE", 120)
            # Oreilles
            for s in (-1, 1):
                with repere(8.2 * s, -7.0, 1, 0, s):
                    remplir(
                        trace(
                            (-1.0, -1.8),
                            (4.6, -5.4, 11.0, -2.4),
                            (11.2, 2.4, 6.0, 3.4),
                            (1.6, 3.6, -1.0, 1.8),
                        ),
                        degrade(0, -4, 0, 4, fauve, fonce),
                    )
                    remplir(
                        trace(
                            (0.6, -0.8),
                            (5.0, -3.4, 9.6, -1.4),
                            (9.0, 1.6, 5.4, 2.0),
                            (2.4, 2.0, 0.6, 0.8),
                        ),
                        degrade(0, -3, 0, 2, "#F6C8A8", "#C8846E"),
                    )
                    for k in range(7):
                        courbe(
                            1.2 + 0.9 * k,
                            1.0,
                            1.6 + 0.9 * k,
                            -0.4,
                            2.8 + 0.9 * k,
                            -1.2,
                            "#FFE9D2",
                            0.32,
                        )
                # Cornes courtes, à pointe noire
                corne = trace(
                    (4.4 * s, -12.6),
                    (8.2 * s, -13.2, 8.6 * s, -16.4),
                    (8.8 * s, -19.2, 5.6 * s, -20.8),
                    (11.4 * s, -20.8, 11.6 * s, -15.6),
                    (11.2 * s, -10.6, 6.0 * s, -9.6),
                )
                remplir(
                    corne,
                    degrade(
                        0, -11, 0, -20.6, "#D9B88E", "#FFF6E0", "#F2DEB8", "#4E3A42"
                    ),
                )
            tete = trace(
                (0, -14.2),
                (5.0, -14.4, 7.6, -11.4),
                (9.6, -8.6, 8.6, -4.0),
                (7.6, 1.4, 6.4, 5.0),
                (6.6, 9.6, 4.8, 11.8),
                (0, 14.4, -4.8, 11.8),
                (-6.6, 9.6, -6.4, 5.0),
                (-7.6, 1.4, -8.6, -4.0),
                (-9.6, -8.6, -7.6, -11.4),
                (-5.0, -14.4, 0, -14.2),
            )
            remplir(tete, degrade(-8, -12, 8, 10, "#EAB47A", fauve, "#9E5E42"))
            with decoupe(tete):
                halo(0, -3.4, 3.6, 8.6, "#F9D9AE", 190)
                for s in (-1, 1):
                    halo(6.0 * s, -4.0, 3.4, 3.6, "#5E3430", 175)
                    halo(5.6 * s, 3.6, 2.2, 3.6, "#7E4636", 130)
                pelage(
                    [
                        (-3, -9),
                        (0, -10),
                        (3, -9),
                        (-1.6, -5),
                        (1.6, -5),
                        (0, -1),
                        (-5.4, -8),
                        (5.4, -8),
                    ],
                    1.7,
                    1.2,
                    0.0,
                    1.0,
                    (rgba(fonce, 110), rgba("#FFE4BE", 190), "#B87246"),
                    0.2,
                    6,
                    80,
                )
            # Toupet
            for k in range(15):
                t = -1 + k / 7
                courbe(
                    2.2 * t,
                    -14.2,
                    3.4 * t,
                    -11.6,
                    2.6 * t + alea.uniform(-0.6, 0.6),
                    -9.4 + 1.4 * abs(t),
                    (fonce, "#A8643E", "#E2A86E")[k % 3],
                    0.75,
                )
            for s in (-1, 1):  # yeux et cils
                ovale(5.5 * s, -4.2, 2.05, 1.75, "#F6DCB8")
                ovale(5.5 * s, -4.1, 1.75, 1.6, "#1A1018")
                ovale(5.4 * s, -3.6, 1.1, 0.8, "#4E2A2E")
                ovale(5.5 * s - 0.55, -4.75, 0.56, 0.56, "#FFFFFF")
                ovale(5.5 * s + 0.6, -3.5, 0.24, 0.24, "#FFFFFF")
                for k in range(5):
                    courbe(
                        (4.3 + 0.62 * k) * s,
                        -5.4 - 0.26 * math.sin(math.pi * k / 4),
                        (4.5 + 0.8 * k) * s,
                        -6.2,
                        (4.7 + 0.95 * k) * s,
                        -6.6 + 0.1 * k,
                        "#2A1620",
                        0.24,
                    )
            # Mufle
            ovale(
                0, 8.6, 6.7, 5.1, degrade(-6, 0, 6, 0, "#FFF6E4", "#F6E2C8", "#D2AE96")
            )
            remplir(
                trace(
                    (-5.3, 6.6),
                    (-5.0, 3.8, 0, 3.8),
                    (5.0, 3.8, 5.3, 6.6),
                    (5.0, 9.4, 0, 9.6),
                    (-5.0, 9.4, -5.3, 6.6),
                ),
                degrade(0, 4, 0, 9.6, "#6E5A6A", "#3A2A38", "#241822"),
            )
            halo(-1.4, 5.0, 2.6, 0.75, "#FFFFFF", 130)
            for s in (-1, 1):
                remplir(
                    trace(
                        (1.9 * s, 7.2),
                        (2.4 * s, 5.2, 4.2 * s, 5.6),
                        (4.8 * s, 6.6, 3.8 * s, 7.4),
                        (3.0 * s, 7.0, 1.9 * s, 7.2),
                    ),
                    "#0E080E",
                )
            ligne(0, 7.4, 0, 9.6, "#1A1018", 0.26)
            courbe(-3.8, 10.4, 0, 12.0, 3.8, 10.4, "#7E4A4A", 0.36)
            # Marguerite au coin des lèvres
            courbe(2.8, 11.0, 5.6, 12.4, 8.0, 11.0, "#4E9A4E", 0.42)
            corolle(8.6, 10.2, 1.9, 11, 0, "#FFFFFF", "#E6ECFA", 0.24)
            ovale(8.6, 10.2, 0.66, 0.66, "#FFC72E")
            # Couronne de la Battle of Flowers
            for k in range(11):
                t = -1 + 0.2 * k
                px, py = 7.6 * t, -12.4 - 2.6 * (1 - t * t)
                for s in (-0.5, 0.5):
                    feuille(
                        px,
                        py + 0.6,
                        -90 + 60 * s + 30 * t,
                        2.7,
                        0.75,
                        "#2E8E4E",
                        "#A8E08E",
                    )
            for k in range(9):
                t = -1 + 0.25 * k
                px, py = 7.4 * t, -12.4 - 2.7 * (1 - t * t)
                corolle(
                    px,
                    py,
                    1.75 if k % 2 else 1.45,
                    8,
                    11 * k,
                    ("#FF6E9E", "#FFD23E", "#FFFFFF", "#8E7EF2")[k % 4],
                    ("#FFC4D9", "#FFF0A0", "#E2ECFF", "#D2CCFF")[k % 4],
                    0.36,
                )
                ovale(px, py, 0.5, 0.5, ("#FFD23E", "#E27E2E")[k % 2])
            # Collier et cloche
            with decoupe(poitrail):
                courbe(-14.0, 9.6, 0, 22.6, 14.0, 9.6, "#A82A3E", 1.6)
                courbe(-14.0, 9.6, 0, 22.6, 14.0, 9.6, "#FFD98E", 0.26)
            remplir(
                trace(
                    (-1.0, 16.6),
                    (1.0, 16.6),
                    (1.4, 19.0, 2.5, 20.6),
                    (0, 21.6, -2.5, 20.6),
                    (-1.4, 19.0, -1.0, 16.6),
                ),
                degrade(-2, 0, 2, 0, "#FFF0A8", "#F2BE3E", "#A8702E"),
            )
            ovale(0, 21.0, 0.62, 0.62, "#8E5A2E")

    def crapaud(x, y, e):
        """Le « crapaud », sobriquet des Jersiais."""
        alea = random.Random(4)
        with repere(x, y, e):
            for s in (-1, 1):
                remplir(
                    trace(
                        (3.0 * s, -4.4),
                        (7.6 * s, -5.4, 7.6 * s, -1.6),
                        (7.2 * s, 0.2, 3.4 * s, 0.1),
                    ),
                    degrade(0, -5, 0, 0, "#A8A24E", "#5E6E3E"),
                )
                for k in range(3):
                    ligne(
                        4.8 * s,
                        -0.2,
                        (6.2 + 0.9 * k) * s,
                        0.5 - 0.26 * k,
                        "#5E6E3E",
                        0.52,
                    )
            corps = trace(
                (-4.9, -0.6),
                (-6.0, -4.8, -4.0, -7.4),
                (0, -9.2, 4.0, -7.4),
                (6.0, -4.8, 4.9, -0.6),
                (0, 0.9, -4.9, -0.6),
            )
            remplir(corps, degrade(0, -8, 0, 0, "#C4B85E", "#94944A", "#6E7A42"))
            ovale(0, -2.4, 3.5, 2.7, "#F2EAB8")
            for _ in range(26):
                a = alea.uniform(math.pi, math.tau)
                r = alea.uniform(3.4, 4.7)
                ovale(
                    r * math.cos(a),
                    -4.0 + 0.85 * r * math.sin(a),
                    alea.uniform(0.2, 0.42),
                    alea.uniform(0.18, 0.36),
                    alea.choice(("#6E6A3A", "#E2D98E", "#8E8242")),
                )
            tete = trace(
                (-4.4, -7.0),
                (-4.6, -10.0, -2.0, -10.2),
                (0, -10.6, 2.0, -10.2),
                (4.6, -10.0, 4.4, -7.0),
                (0, -4.6, -4.4, -7.0),
            )
            remplir(tete, degrade(0, -10, 0, -5, "#D2C66A", "#94944A"))
            courbe(-3.9, -7.2, 0, -5.2, 3.9, -7.2, "#4E4E2E", 0.36)
            for s in (-1, 1):
                ovale(2.6 * s, -10.2, 1.5, 1.42, "#B0A854")
                ovale(2.6 * s, -10.3, 1.1, 1.05, "#FFB43E")
                ovale(2.6 * s, -10.3, 0.86, 0.36, "#1A1418")
                ovale(2.6 * s - 0.4, -10.7, 0.24, 0.24, "#FFFFFF")
                ovale(0.55 * s, -8.6, 0.15, 0.15, "#4E4E2E")
                axe = lisser([(3.4 * s, -4.4), (4.6 * s, -2.0), (3.6 * s, 0.2)], 7)
                remplir(ruban(axe, (1.9, 1.4, 1.1)), "#A8A24E")
                for k in range(3):
                    ligne(3.6 * s, 0.1, (2.7 + 0.9 * k) * s, 0.9, "#A8A24E", 0.46)

    def jersey_royal():
        """Pommes de terre primeurs, à la peau fine qui s'effeuille."""
        alea = random.Random(1880)
        for x, y, a in (
            (5.6, 92.0, -20),
            (12.0, 92.6, 12),
            (18.8, 92.4, -14),
            (24.6, 92.8, 24),
            (8.8, 89.0, 10),
            (15.4, 89.0, -8),
            (21.4, 89.4, 18),
        ):
            with repere(x, y, 1, a):
                halo(0.4, 1.8, 3.9, 0.9, "#1E4E32", 150)
                forme = trace(
                    (-3.7, 0.2),
                    (-3.6, -2.4, -0.4, -2.2),
                    (3.6, -2.4, 3.8, 0),
                    (3.5, 2.3, 0.4, 2.1),
                    (-3.2, 2.5, -3.7, 0.2),
                )
                remplir(
                    forme, degrade(0, -2.3, 0, 2.3, "#FFEFB8", "#E9C67E", "#A87E52")
                )
                with decoupe(forme):
                    for _ in range(7):
                        px, py = alea.uniform(-3, 3), alea.uniform(-1.6, 1.6)
                        courbe(
                            px - 0.6,
                            py,
                            px,
                            py + 0.4,
                            px + 0.6,
                            py,
                            rgba("#8E6242", 150),
                            0.2,
                        )
                        remplir(
                            trace(
                                (px, py - 0.8),
                                (px + 0.9, py - 1.1, px + 1.3, py - 0.4),
                                (px + 0.5, py - 0.3, px, py - 0.8),
                            ),
                            rgba("#C8965A", 130),
                        )

    def orchis(x, y, h, penche=0):
        """Orchis lâche, l'« orchidée de Jersey »."""
        alea = random.Random(int(17 * x))
        for a in (-28, 22, -8):
            feuille(x, y, -90 + a + penche, h * 0.46, 0.62, "#3E9A52", "#B4E28E")
        hx = x + h * math.sin(math.radians(penche))
        courbe(x, y, x, y - h * 0.5, hx, y - h, "#6E7E4E", 0.5)
        for k in range(9):
            t = 0.42 + 0.58 * k / 8
            px, py = x + (hx - x) * t * t, y - h * t
            s = (-1) ** k
            r = 1.15 - 0.62 * (k / 8) ** 2
            with repere(px + 0.95 * s * r, py, r, 8 * s + alea.uniform(-8, 8)):
                remplir(
                    trace(
                        (0, 0),
                        (-1.5, 0.1, -1.1, 1.3),
                        (-0.4, 1.5, 0, 0.9),
                        (0.4, 1.5, 1.1, 1.3),
                        (1.5, 0.1, 0, 0),
                    ),
                    degrade(0, 0, 0, 1.4, "#FFFFFF", "#E24EB4", "#A81E8E"),
                )
                for a in (-52, 52):
                    with repere(0, 0, 1, a):
                        remplir(
                            trace((0, 0.1), (-0.5, -0.6, 0, -1.3), (0.5, -0.6, 0, 0.1)),
                            "#C83AA4",
                        )
                ovale(0, -0.45, 0.42, 0.52, "#8E1E7E")

    def frise():
        """Mailles d'un jersey bleu marine : croix de Saint-André, vagues et cœurs."""
        remplir(rect(-1, 94.0, 102, 7), "#16264E")
        motif = ("#...#.....", ".#.#..#.#.", "..#..#####", ".#.#..###.", "#...#..#..")
        for j in range(5):
            for i in range(78):
                x, y = 1.32 * i - 0.6, 95.0 + 1.02 * j
                car = motif[j][i % 10]
                c = (
                    "#2E4A86"
                    if car == "."
                    else ("#FFF6E4" if i % 10 < 5 else "#F2505A")
                )
                ligne(x, y - 0.35, x + 0.6, y + 0.55, c, 0.56)
                ligne(x + 1.2, y - 0.35, x + 0.6, y + 0.55, c, 0.56)
        remplir(rect(-1, 94.0, 102, 0.36), "#FFF6E4")

    # 1.6 -- Drapeau -----------------------------------------------------------

    def drapeau():
        l, h = 20.0, 12.0
        with cadre_drapeau(17.33, 10.4):
            painter.scale(10.4 / h, 10.4 / h)
            painter.fillRect(QRectF(0, 0, l, h), QColor("#FFFFFF"))
            ligne(-l * 0.1, -h * 0.1, l * 1.1, h * 1.1, "#CF142B", l / 15)
            ligne(-l * 0.1, h * 1.1, l * 1.1, -h * 0.1, "#CF142B", l / 15)
            with repere(l / 2, 1.5, 1):
                remplir(
                    trace(
                        (-1.1, 0),
                        (1.1, 0),
                        (1.1, 1.7),
                        (1.0, 2.9, 0, 3.35),
                        (-1.0, 2.9, -1.1, 1.7),
                    ),
                    "#CF142B",
                )
                for k, r in enumerate((1.0, 0.94, 0.72)):  # trois léopards d'or
                    yy = 0.62 + 0.96 * k
                    remplir(
                        trace(
                            (-0.8 * r, yy - 0.2),
                            (0.5 * r, yy - 0.16),
                            (0.62 * r, yy + 0.36),
                            (0.36 * r, yy + 0.36),
                            (0.22 * r, yy + 0.08),
                            (-0.3 * r, yy + 0.08),
                            (-0.4 * r, yy + 0.36),
                            (-0.66 * r, yy + 0.36),
                            (-0.6 * r, yy + 0.04),
                        ),
                        "#FFD100",
                    )
                    ovale(-0.78 * r, yy - 0.16, 0.24 * r, 0.24 * r, "#FFD100")
                    courbe(
                        0.5 * r,
                        yy - 0.1,
                        0.95 * r,
                        yy - 0.2,
                        0.7 * r,
                        yy - 0.42,
                        "#FFD100",
                        0.13,
                    )
                remplir(
                    trace(
                        (-0.9, -0.14),
                        (-1.0, -0.9),
                        (-0.5, -0.5),
                        (0, -1.12),
                        (0.5, -0.5),
                        (1.0, -0.9),
                        (0.9, -0.14),
                    ),
                    "#FFC72C",
                )
                for px, yy in ((-1.0, -0.95), (0, -1.15), (1.0, -0.95)):
                    ovale(px, yy, 0.17, 0.17, "#FFC72C")

    def union_jack(l, h, bleu="#012169", rouge="#C8102E"):
        """Drapeau britannique dans le rectangle (0, 0, l, h)."""

        def barre(x1, y1, x2, y2, couleur, epaisseur):
            p = QPainterPath(QPointF(x1, y1))
            p.lineTo(x2, y2)
            plat, droit = Qt.PenCapStyle.FlatCap, Qt.PenStyle.SolidLine
            painter.strokePath(p, QPen(QColor(couleur), epaisseur, droit, plat))

        painter.save()
        painter.setClipRect(QRectF(0, 0, l, h), Qt.ClipOperation.IntersectClip)
        painter.fillRect(QRectF(0, 0, l, h), QColor(bleu))
        for y1, y2 in ((0, h), (h, 0)):
            barre(0, y1, l, y2, "#FFFFFF", h * 0.2)
        triangles = QPainterPath()
        for a, b in (
            ((0, 0), (0, h / 2)),
            ((l / 2, 0), (l, 0)),
            ((l, h), (l, h / 2)),
            ((l / 2, h), (0, h)),
        ):
            triangles.moveTo(l / 2, h / 2)
            triangles.lineTo(*a)
            triangles.lineTo(*b)
            triangles.closeSubpath()
        painter.save()
        painter.setClipPath(triangles, Qt.ClipOperation.IntersectClip)
        for y1, y2 in ((0, h), (h, 0)):
            barre(0, y1, l, y2, rouge, h * 0.133)
        painter.restore()
        for couleur, e in (("#FFFFFF", h / 3), (rouge, h / 5)):
            barre(l / 2, 0, l / 2, h, couleur, e)
            barre(0, h / 2, l, h / 2, couleur, e)
        painter.restore()

    def drapeau_national():
        """Drapeau de l'État dont dépend le territoire, à côté du sien."""
        l, h = 20.8, 10.4
        with cadre_drapeau(l, h, 22.93):
            union_jack(l, h)

    # 1.7 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        mer()
        corbiere(87.0, 52.6, 0.72)
        mont_orgueil()
        chateau()
        gorey()
        for x, y, e, c, v in (
            (57.4, 59.6, 0.62, "#C8323E", "#FFE2B4"),
            (10, 72.4, 0.86, "#1E6E9E", None),
            (24.6, 74.6, 1.0, "#E2463E", "#BFE6F2"),
            (39, 72.0, 0.86, "#FFC23E", None),
            (52.6, 74.4, 0.92, "#2E8E6E", "#FFFFFF"),
        ):
            bateau(x, y, e, c, v)
        falaise()
        for x, y, e, a in (
            (50, 30, 0.62, -8),
            (57.4, 24.6, 0.5, 10),
            (72, 30, 0.44, -6),
        ):
            mouette(x, y, e, a)
        laitiere(44.6, 91.0, 0.82)
        jersey_royal()
        crapaud(15.0, 87.6, 1.02)
        for x, y, h, a in (
            (2.0, 93.6, 13, -4),
            (28.8, 93.8, 13.6, 5),
            (33.4, 94, 10.6, 9),
            (55.4, 94, 11.0, -6),
        ):
            orchis(x, y, h, a)
        vache(76.6, 72.0, 0.98)
        orchis(97.6, 94, 12.4, 5)
        frise()
        assombrir_bords("#0E3A6E", 70)
        drapeau()
        drapeau_national()
    finally:
        painter.restore()
