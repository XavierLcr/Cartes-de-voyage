################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.130 – Lesotho                                                            #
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


def draw_lesotho_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    Le « royaume dans le ciel » au soleil levant : un cavalier basotho enveloppé de
    sa couverture de laine, coiffé du mokorotlo, mène son poney à travers les hautes
    terres. La chute de Maletsunyane plonge dans sa gorge, les huttes peintes du
    litema fument sous les Maloti et un aloès spiralé fleurit au premier plan,
    au-dessus d'une frise reprenant les épis et bandes des couvertures.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (56.0, 24.0)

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

    # 1.2 -- Ciel et Maloti ----------------------------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 60),
            degrade(0, 0, 0, 56, "#1E4EB8", "#5E8EE2", "#C4C8EE", "#FFD6B4", "#FFC07E"),
        )
        halo(*SOLEIL, 50, 36, "#FFF2B4", 235)
        rayons(*SOLEIL, 30, 114, "#FFFBDC", 42)
        ovale(*SOLEIL, 5.4, 5.4, "#FFFEF0")
        alea = random.Random(1966)
        for x, y, l, h in ((41, 9, 11, 2.7), (85, 10, 13, 3.0), (12, 27, 10, 2.1)):
            nuage(x, y, l, h, "#FFFFFF", "#FFE6CC", "#9EA8DE", alea, 28)

    def maloti():
        """Plateaux de basalte en gradins, puis le mont Qiloane en forme de chapeau."""
        alea = random.Random(3482)
        for pts, c in (
            (
                [
                    (-2, 47),
                    (10, 42),
                    (18, 41.6),
                    (30, 45),
                    (46, 42.4),
                    (56, 45),
                    (70, 41),
                    (82, 40.6),
                    (102, 44),
                ],
                ("#A8A0D8", "#C8B4D8", "#E9C8CC"),
            ),
            (
                [
                    (-2, 53),
                    (12, 47.6),
                    (24, 47.2),
                    (36, 51),
                    (52, 49.4),
                    (68, 47),
                    (84, 46.4),
                    (102, 49),
                ],
                ("#7E7EBE", "#A894BE", "#D2B0B4"),
            ),
        ):
            crete = lisser(pts, 5)
            forme = trace((-2, 64), *crete, (102, 64))
            remplir(forme, degrade(0, 41, 0, 62, *c))
            with decoupe(forme):
                for k in range(7):  # coulées empilées
                    y = pts[0][1] + 1.4 + 1.9 * k
                    for _ in range(9):  # gradins interrompus
                        i = alea.randrange(len(crete) - 5)
                        d = 1.5 + 1.9 * k + alea.uniform(-0.5, 0.5)
                        trait(
                            trace(
                                *[
                                    (px, py + d)
                                    for px, py in crete[i : i + alea.randint(3, 6)]
                                ],
                                ferme=False
                            ),
                            rgba(mix(c[0], "#3A3478", 0.4), alea.uniform(30, 80)),
                            alea.uniform(0.3, 0.8),
                        )
                for _ in range(nombre(46)):
                    x, y = alea.uniform(0, 100), alea.uniform(44, 60)
                    remplir(
                        trace(
                            (x, y),
                            (x + 1.4, y + 2.6, x + 3.4, y + 4.6),
                            (x - 0.6, y + 3.4),
                        ),
                        rgba(alea.choice((mix(c[0], "#3A3478", 0.4), "#FFE2D2")), 46),
                    )
        halo(50, 59, 62, 6, "#FFE9C8", 175)
        with repere(-19.0, -8.4, 1.12):
            remplir(
                trace(
                    (60, 64),
                    (68, 56.6, 71.4, 52.4),
                    (72.2, 48.2),
                    (73.0, 46.4),
                    (74.6, 46.2),
                    (75.4, 48.2),
                    (76.2, 52.4),
                    (80, 57, 88, 64),
                ),
                degrade(64, 0, 84, 0, "#C88A92", "#D9A090", "#F6C49A"),
            )
            for k in range(5):
                courbe(
                    70.6 - 1.4 * k,
                    53.4 + 1.7 * k,
                    74,
                    54.4 + 1.7 * k,
                    77.6 + 1.5 * k,
                    53.6 + 1.7 * k,
                    rgba("#6E4A7E", 110),
                    0.3,
                )

    # 1.3 -- Gorge de Maletsunyane ---------------------------------------------

    def gorge():
        alea = random.Random(192)
        fond = trace(
            (-2, 57.6),
            (10, 55.6),
            (17, 57.0),
            (24, 56.4),
            (31, 58.2),
            (40, 57.8),
            (48, 60),
            (50, 96),
            (-2, 96),
        )
        remplir(fond, degrade(0, 56, 0, 92, "#B87E6E", "#7E5268", "#4A3658"))
        with decoupe(fond):
            for _ in range(nombre(80)):  # orgues de basalte
                x, y = alea.uniform(-1, 49), alea.uniform(58, 84)
                l, h = alea.uniform(0.7, 1.8), alea.uniform(4, 13)
                remplir(
                    trace(
                        (x, y),
                        (x + l, y + alea.uniform(-0.6, 0.6)),
                        (x + l * 1.1, y + h),
                        (x - l * 0.1, y + h * 0.95),
                    ),
                    rgba(
                        alea.choice(("#E9A886", "#C88A78", "#5E3E5E", "#3E2E52")), 110
                    ),
                )
            for k in range(6):
                y = 61 + 4.6 * k
                trait(
                    trace(*zigzag(-1, y, 50, y + 1.2, 20, 0.5, alea), ferme=False),
                    rgba("#3A2A4E", 120),
                    0.4,
                )
            for _ in range(nombre(300)):
                x, y = alea.uniform(-1, 49), 58 + 28 * alea.random() ** 0.8
                r = alea.uniform(0.5, 1.0)
                courbe(
                    x - r,
                    y + 0.4,
                    x,
                    y - 0.7,
                    x + r,
                    y + 0.4,
                    alea.choice(("#6E9A5E", "#A8BE6A", "#3E6E56", "#4E7E56")),
                    0.55,
                )
        # Chute d'un seul jet
        chute = trace(
            (19.6, 56.8),
            (22.4, 56.8),
            (23.0, 66, 24.4, 82.0),
            (17.4, 82.0),
            (18.8, 66, 19.6, 56.8),
        )
        remplir(chute, degrade(0, 56, 0, 82, "#FFFFFF", "#F2FBFF", "#C4E9F6"))
        with decoupe(chute):
            for _ in range(nombre(46)):
                x, y = alea.uniform(17.6, 24.2), alea.uniform(56, 78)
                courbe(
                    x,
                    y,
                    x + 0.1,
                    y + 2,
                    x + alea.uniform(-0.2, 0.2),
                    y + 5,
                    rgba(alea.choice(("#7EC4E2", "#A8DCEE", "#FFFFFF")), 200),
                    0.24,
                )
        bassin = trace(
            (8, 84),
            (12, 80.6, 21, 80.6),
            (31, 80.6, 33, 84.4),
            (34, 88, 27, 89.4),
            (22, 91, 24, 97),
            (-2, 97),
            (-2, 91),
            (6, 90, 8, 84),
        )
        trait(bassin, "#4E3E56", 1.3)
        remplir(bassin, degrade(0, 80, 0, 96, "#D2F4F8", "#5EB8D2", "#2E7EAE"))
        with decoupe(bassin):
            vagues(83, 94, ("#FFFFFF", "#C4F0F4", "#2E7EAE"), alea, 70, 0, 34)
        for x, y, rx in (
            (9.4, 84.6, 1.7),
            (32.6, 86.0, 1.6),
            (6.4, 89.0, 2.0),
            (26.4, 90.6, 1.5),
            (14.0, 82.2, 1.0),
        ):
            rocher(x, y, rx, rx * 0.66, "#D9A88E", "#8E6272", "#4A3658", alea)
        halo(21, 81.6, 10, 3.8, "#FFFFFF", 240)
        for a in range(3):  # arc-en-ciel dans les embruns
            for k, c in enumerate(("#FF5E5E", "#FFC83E", "#5ED27E", "#5E9EF2")):
                if a == 0:
                    arc = QPainterPath()
                    r = 9.4 - 0.62 * k
                    arc.arcMoveTo(QRectF(29 - r, 82 - r, 2 * r, 2 * r), 20)
                    arc.arcTo(QRectF(29 - r, 82 - r, 2 * r, 2 * r), 20, 130)
                    trait(arc, rgba(c, 110), 0.62)

    # 1.4 -- Village et prairie ------------------------------------------------

    def prairie():
        alea = random.Random(31)
        bord = [
            (46.6, 96),
            (49.4, 88),
            (45.4, 80),
            (48.0, 72),
            (45.8, 65.0),
            (50, 60.6),
            (62, 59.6),
            (80, 61.0),
            (102, 59.4),
        ]
        remplir(
            trace(*lisser(bord, 6), (102, 96)),
            degrade(0, 59, 0, 95, "#F2DC86", "#C4C45E", "#7E9E4E", "#3E6E4E"),
        )
        with decoupe(trace(*lisser(bord, 6), (102, 96))):
            for k in range(3):
                courbe(
                    44,
                    70 + 8 * k,
                    70,
                    66 + 8 * k,
                    102,
                    71 + 8 * k,
                    rgba("#FFF2B4", 90),
                    1.6,
                )
            sentier = lisser(
                [(66, 62), (60, 66), (72, 71), (66, 78), (56, 86), (58, 97)], 9
            )
            remplir(
                ruban(sentier, (0.8, 1.6, 2.8, 4.2, 6.4, 9)),
                degrade(0, 62, 0, 96, "#FFE6B4", "#E2B27E", "#B88462"),
            )
        herbes(
            330,
            (50, 66, 101, 94),
            2.8,
            ("#FFF0A4", "#A8AE4E", "#5E8A4A", "#E2C868"),
            alea,
            0.5,
        )
        for _ in range(nombre(30)):
            ovale(
                alea.uniform(52, 100),
                alea.uniform(68, 93),
                0.32,
                0.26,
                alea.choice(("#FF8E3E", "#FFFFFF", "#E2466E")),
            )

    def hutte(x, base, e, c, motif):
        """Mokhoro : mur de terre peint de litema, toit de chaume conique."""
        with repere(x, base, e):
            ovale(1.0, 0.2, 7.4, 0.9, rgba("#3E5A3E", 140))
            mur = trace(
                (-5.6, 0), (-5.8, -5.4), (5.8, -5.4), (5.6, 0), (0, 0.7, -5.6, 0)
            )
            remplir(
                mur,
                degrade(
                    -5.8, 0, 5.8, 0, mix(c, "#FFFFFF", 0.35), c, mix(c, "#3A2050", 0.4)
                ),
            )
            with decoupe(mur):
                for s in (-1, 1):
                    for k in range(2):
                        px = s * (2.6 + 2.2 * k)
                        for r, cc in (
                            (1.05, motif),
                            (0.62, "#FFF6E2"),
                            (0.26, "#2A1E3A"),
                        ):
                            remplir(
                                trace(
                                    (px - r, -2.7),
                                    (px, -2.7 - r * 1.5),
                                    (px + r, -2.7),
                                    (px, -2.7 + r * 1.5),
                                ),
                                cc,
                            )
                ligne(-6, -0.5, 6, -0.5, motif, 0.5)
                ligne(-6, -4.9, 6, -4.9, motif, 0.4)
            remplir(
                trace((-1.3, 0.6), (-1.3, -3.4), (0, -4.6, 1.3, -3.4), (1.3, 0.6)),
                "#FFF6E2",
            )
            remplir(
                trace((-0.95, 0.6), (-0.95, -3.3), (0, -4.2, 0.95, -3.3), (0.95, 0.6)),
                "#5E2E32",
            )
            toit = trace(
                (-7.0, -4.6),
                (-3.4, -9.4, 0, -13.2),
                (3.4, -9.4, 7.0, -4.6),
                (0, -3.6, -7.0, -4.6),
            )
            remplir(toit, degrade(-7, 0, 7, 0, "#FFE29A", "#D9A85E", "#8E6242"))
            with decoupe(toit):
                for k in range(22):
                    px = -7 + 14 * k / 21
                    courbe(
                        px * 0.04,
                        -13.2,
                        px * 0.5,
                        -9,
                        px,
                        -3.8,
                        rgba("#7E5236", 120),
                        0.15,
                    )
                for y in (-6.6, -9.2):
                    courbe(
                        -7, y + 0.6, 0, y + 1.8, 7, y + 0.6, rgba("#7E5236", 140), 0.24
                    )
            ovale(0, -13.0, 0.62, 0.7, "#8E6242")

    def fumee(x, y):
        for k in range(9):
            halo(
                x + 0.8 * math.sin(k * 0.9) + 0.24 * k,
                y - 1.5 * k,
                0.9 + 0.2 * k,
                0.9 + 0.12 * k,
                "#FFFFFF",
                170 - 15 * k,
            )

    def mouton(x, y, e, sens=1):
        with repere(x, y, e, 0, sens):
            for px in (-2.4, -1.2, 1.4, 2.6):
                ligne(px, -2, px, 0, "#3A2A34", 0.6)
            ovale(0, -3.4, 3.8, 2.3, "#FFF6E6")
            for k in range(6):
                ovale(-2.9 + 1.1 * k, -4.5 + 0.2 * (k % 2), 1.0, 0.85, "#FFFFFF")
            ovale(4.2, -4.6, 1.2, 0.95, "#3A2A34")

    # 1.5 -- Cavalier basotho --------------------------------------------------

    def poney(x, y, e):
        robe, clair, nuit = "#8E4E32", "#D2915E", "#241620"
        with repere(x, y, e, 0, -1):
            halo(0, 0.6, 18, 1.6, "#2E3E2E", 220)
            for pts in (
                [(-7.8, -13), (-6.4, -7.0), (-8.0, -0.6)],
                [(7.0, -12.4), (8.6, -7.0), (10.6, -1.2)],
            ):
                jambe = lisser(pts, 8)
                remplir(ruban(jambe, (2.6, 1.4, 1.05)), "#54303A")
                ovale(pts[2][0] + 0.4, pts[2][1] + 0.3, 1.1, 0.72, nuit)
            queue = trace(
                (-11.8, -19.0),
                (-15.4, -17.6, -14.8, -10.4),
                (-14.4, -5.4, -15.8, -2.8),
                (-12.4, -4.0, -11.6, -9.6),
                (-11.4, -13.6, -10.6, -16.6),
            )
            remplir(queue, degrade(-15, 0, -11, 0, "#4E303A", nuit))
            for k in range(5):
                courbe(
                    -11.8 + 0.1 * k,
                    -18,
                    -14.2 + 0.4 * k,
                    -12,
                    -13.8 + 0.4 * k,
                    -4.6,
                    rgba("#8E6A6A", 130),
                    0.17,
                )
            corps = trace(
                (-12.2, -15.6),
                (-12.2, -20.2, -8.0, -20.4),
                (-3, -19.0, 3, -19.4),
                (6.8, -20.6, 9.0, -25.4),
                (11.0, -30.2, 14.2, -31.6),
                (16.4, -31.8, 17.2, -30.2),
                (19.0, -27.0, 21.2, -23.4),
                (21.8, -21.8, 20.6, -21.2),
                (18.8, -20.8, 17.6, -22.4),
                (16.4, -23.8, 14.8, -23.8),
                (13.2, -18.6, 10.8, -14.0),
                (8.6, -10.4, 3.4, -11.0),
                (-3, -11.6, -7.6, -10.6),
                (-11.8, -10.6, -12.2, -15.6),
            )
            remplir(corps, degrade(-4, -10, 7, -30, "#5E3030", robe, clair))
            with decoupe(corps):
                halo(-8.6, -18.4, 4, 2.4, "#F2C08E", 150)
                halo(0, -10.6, 11, 2.2, "#3A1A24", 130)
                pelage(
                    [(-9, -14), (0, -13.6), (8, -14)],
                    3.4,
                    1.1,
                    1,
                    0.3,
                    (clair, "#5E3030"),
                    0.11,
                    5,
                    90,
                )
            for pts, blanche in (
                ([(-9.2, -14.6), (-10.8, -8.0), (-10.0, -0.6)], True),
                ([(8.0, -13.4), (7.4, -7.2), (8.2, -0.6)], False),
            ):
                jambe = lisser(pts, 8)
                forme = ruban(jambe, (3.6, 1.5, 1.1))
                remplir(
                    forme,
                    degrade(
                        0, -14, 0, 0, robe, robe, "#FFF6EA" if blanche else "#6E3A32"
                    ),
                )
                ovale(pts[2][0] + 0.35, -0.3, 1.2, 0.8, nuit)
            remplir(
                trace((14.4, -31.2), (13.6, -34.0, 14.8, -34.8), (16.6, -31.6)), robe
            )
            remplir(
                trace(
                    (16.4, -29.4),
                    (17.8, -28.8, 20.4, -24.0),
                    (19.6, -23.2),
                    (17.4, -26.8, 16.0, -27.6),
                ),
                "#FFF6EA",
            )
            for i in range(12):  # crinière
                t = i / 11
                px, py = 14.6 - 7.0 * t, -32.0 + 9.4 * t
                courbe(
                    px,
                    py,
                    px - 2.0,
                    py + 0.6,
                    px - 2.4 - 0.4 * (i % 3),
                    py + 3.4,
                    (nuit, "#4E303A")[i % 2],
                    0.85,
                )
            for k in (-0.5, 0.3, 1.0):
                courbe(15.2, -32.4, 16.6 + k, -31.6, 16.8 + k, -29.4, nuit, 0.52)
            ovale(16.7, -28.3, 0.58, 0.55, "#140A10")
            ovale(16.86, -28.5, 0.18, 0.18, "#FFFFFF")
            ovale(20.4, -22.9, 0.4, 0.33, "#2A1218")
            courbe(20.6, -21.6, 19.6, -21.8, 18.8, -22.6, "#3A1A20", 0.2)
            for a, b in (
                ((16.8, -30.6), (14.8, -24.6)),
                ((19.6, -26.4), (17.8, -22.8)),
                ((16.0, -27.4), (18.8, -24.6)),
            ):
                ligne(*a, *b, "#F2C83E", 0.42)

    def cavalier(x, y, e):
        """Couverture « Seanamarena » : épis de maïs et bandes de laine."""
        peau = "#8A5236"
        bleu, or_, creme = "#1E3E9E", "#FFC83E", "#FFF2DC"
        with repere(x, y, e, 0, -1):
            # Jambe et botte
            remplir(
                ruban(
                    lisser([(0.6, -19.8), (4.4, -15.6), (2.6, -9.6)], 7),
                    (3.0, 2.3, 1.7),
                ),
                "#3E3A5A",
            )
            remplir(
                trace(
                    (1.6, -11.0),
                    (3.7, -10.8),
                    (3.8, -8.4),
                    (6.0, -7.7),
                    (5.9, -6.9),
                    (1.7, -7.0),
                ),
                "#E9ECE6",
            )
            couverture = trace(
                (-0.6, -34.8),
                (2.8, -35.4, 4.6, -33.4),
                (7.4, -28, 7.0, -21.6),
                (6.6, -16.8, 5.0, -12.2),
                (-1, -10.4, -7.0, -11.4),
                (-9.0, -16.6, -7.2, -23.4),
                (-5.4, -30.6, -0.6, -34.8),
            )
            remplir(couverture, degrade(-8, 0, 7, 0, "#16307E", bleu, "#4E76DA"))
            with decoupe(couverture):
                for d, w, c in (
                    (-13.6, 1.0, or_),
                    (-15.0, 0.5, creme),
                    (-22.4, 0.5, creme),
                    (-23.8, 1.0, or_),
                ):  # bandes horizontales
                    courbe(-10, d - 0.4, -1, d + 1.8, 8.4, d - 0.6, c, w)
                for px, py in (
                    (-5.0, -17.6),
                    (-0.6, -16.6),
                    (4.0, -17.6),
                ):  # épis de maïs
                    remplir(
                        trace(
                            (px, py + 2.0),
                            (px - 1.4, py, px, py - 2.6),
                            (px + 1.4, py, px, py + 2.0),
                        ),
                        or_,
                    )
                    for k in range(4):
                        ligne(
                            px - 0.7,
                            py - 1.4 + 0.8 * k,
                            px + 0.7,
                            py - 1.4 + 0.8 * k,
                            "#B8701E",
                            0.17,
                        )
                    for s in (-1, 1):
                        courbe(
                            px,
                            py + 2.2,
                            px + s * 1.9,
                            py + 0.8,
                            px + s * 1.7,
                            py - 1.2,
                            creme,
                            0.42,
                        )
                for px, py in ((-1.6, -28.0), (2.8, -28.6)):
                    remplir(etoile(px, py, 1.3, 0.5, 4), or_)
                trait(
                    trace((4.2, -34), (4.6, -26, 3.0, -10), ferme=False),
                    rgba("#0E1E5A", 140),
                    0.36,
                )
            for k in range(12):  # franges
                px = -6.6 + 1.0 * k
                ligne(
                    px,
                    -11.4 + 0.5 * math.sin(math.pi * k / 11),
                    px - 0.1,
                    -10.0 + 0.5 * math.sin(math.pi * k / 11),
                    creme,
                    0.26,
                )
            ovale(2.9, -32.4, 0.6, 0.6, "#E9ECF2")
            # Main et rênes
            ovale(7.2, -24.0, 1.0, 0.9, peau)
            courbe(7.8, -24.0, 12.0, -21.0, 17.4, -23.2, "#F2C83E", 0.28)
            remplir(rect(0.8, -37.0, 1.9, 2.4), mix(peau, "#2A1018", 0.3))
            visage = trace(
                (-0.6, -39.4),
                (-0.6, -42.0, 1.8, -42.0),
                (3.8, -42.0, 3.9, -39.8),
                (4.5, -38.9, 3.8, -38.6),
                (3.8, -36.8, 2.8, -35.9),
                (1.6, -35.4, 0.6, -36.2),
                (-0.6, -37.4, -0.6, -39.4),
            )
            remplir(
                visage,
                degrade(-0.6, 0, 4, 0, mix(peau, "#2A1018", 0.35), peau, "#B87850"),
            )
            ovale(2.9, -39.5, 0.28, 0.28, "#140A10")
            courbe(2.4, -40.3, 3.1, -40.6, 3.7, -40.2, "#140A10", 0.24)
            courbe(2.6, -37.2, 3.1, -36.9, 3.5, -37.3, "#5E1E24", 0.27)
            ovale(0.6, -39.1, 0.45, 0.65, mix(peau, "#2A1018", 0.25))
            remplir(
                trace((-0.6, -39.2), (-0.9, -41.6), (0.8, -41.4), (0.1, -39.8)),
                "#140A10",
            )
            with repere(1.6, -42.0, 1, -7):
                mokorotlo(1.0)

    def mokorotlo(e):
        """Chapeau conique de paille tressée, couronné de boucles ajourées."""
        with repere(0, 0, e):
            cone = trace(
                (-6.4, 0.8),
                (-3.4, -3.4, -1.0, -6.6),
                (1.0, -6.6),
                (3.4, -3.4, 6.4, 0.8),
                (0, 2.6, -6.4, 0.8),
            )
            remplir(cone, degrade(-6, 0, 6, 0, "#FFF0B4", "#E9BE6A", "#A87442"))
            with decoupe(cone):
                for k in range(6):
                    courbe(
                        -6.6,
                        0.5 - 1.2 * k,
                        0,
                        2.2 - 1.3 * k,
                        6.6,
                        0.5 - 1.2 * k,
                        rgba("#8E5E32", 130),
                        0.17,
                    )
                for k in range(15):
                    px = -5.6 + 0.8 * k
                    ligne(
                        px,
                        0.2 + 1.0 * (1 - (px / 6) ** 2),
                        px + 0.4,
                        1.2 + 1.0 * (1 - (px / 6) ** 2),
                        "#8E3A2E",
                        0.3,
                    )
                    ligne(
                        px + 0.4,
                        0.2 + 1.0 * (1 - (px / 6) ** 2),
                        px,
                        1.2 + 1.0 * (1 - (px / 6) ** 2),
                        "#8E3A2E",
                        0.2,
                    )
            ligne(0, -6.4, 0, -10.2, "#D9A85E", 0.9)
            for s in (-1, 1):
                trait(
                    trace(
                        (s * 0.6, -6.4),
                        (s * 2.6, -8.4, s * 1.4, -10.2),
                        (s * 0.6, -11.0, 0, -10.4),
                        ferme=False,
                    ),
                    "#D9A85E",
                    0.52,
                )
            ovale(0, -10.6, 0.7, 0.62, "#FFF0B4")

    # 1.6 -- Aloès spiralé -----------------------------------------------------

    def aloes(x, y, r):
        """Aloe polyphylla : cinq spirales de feuilles vues de trois quarts."""
        halo(x, y + r * 0.5, r * 1.3, r * 0.42, "#1E3E3A", 220)
        for i in range(54, 0, -1):
            t = i / 54
            a = i * 137.5 + 12
            d = r * t**0.72
            px, py = x + d * 0.40 * math.cos(math.radians(a)), y + d * 0.27 * math.sin(
                math.radians(a)
            )
            l = r * (0.26 + 0.52 * t)
            with repere(px, py, 1):
                angle = math.degrees(
                    math.atan2(
                        0.68 * math.sin(math.radians(a)), math.cos(math.radians(a))
                    )
                )
                with repere(0, 0, 1, angle):
                    w = l * 0.30
                    feuil = trace(
                        (0, -w * 0.8),
                        (l * 0.5, -w * 1.1, l, 0),
                        (l * 0.5, w * 1.1, 0, w * 0.8),
                    )
                    remplir(
                        feuil,
                        degrade(
                            0,
                            0,
                            l,
                            0,
                            mix("#A8D49A", "#2E7E62", t),
                            mix("#C4E6B4", "#4E9E72", t),
                            "#8E4A5E",
                        ),
                    )
                    trait(
                        trace((0, -w * 0.8), (l * 0.5, -w * 1.1, l, 0), ferme=False),
                        rgba("#E9FAD2", 190),
                        0.17,
                    )
        for dx, h, s in ((-0.10, 1.7, -1), (0.12, 2.05, 1)):  # hampes corail
            px, sy = x + dx * r, y - h * r
            courbe(
                px,
                y - r * 0.1,
                px + s * 0.4,
                (y + sy) / 2,
                px + s * 0.8,
                sy,
                "#8E5A4E",
                0.8,
            )
            for bx, by in ((0, 0), (s * 2.2, 2.4), (-s * 1.8, 3.2)):
                qx, qy = px + s * 0.8 + bx, sy + by
                if bx:
                    courbe(
                        px + s * 0.7,
                        sy + 5.4,
                        qx,
                        qy + 3.6,
                        qx,
                        qy + 1.6,
                        "#8E5A4E",
                        0.5,
                    )
                for k in range(13):
                    a = 200 + 140 * ((k * 5) % 13) / 12 if k > 4 else 150 + 60 * k
                    plume(
                        qx,
                        qy + 1.0 - 0.18 * k,
                        a if k > 4 else (165, 15, 195, -15, 90)[k],
                        2.0,
                        0.36,
                        ("#FF6E4E", "#E23E3E", "#FF9A5E")[k % 3],
                    )

    def frise():
        """Bandes d'usure et motifs en coin des couvertures basotho."""
        remplir(rect(-1, 94.2, 102, 7), "#1E3E9E")
        for y, c, h in (
            (94.2, "#FFF2DC", 0.4),
            (94.9, "#FFC83E", 0.45),
            (99.1, "#FFC83E", 0.45),
            (99.8, "#FFF2DC", 0.4),
        ):
            remplir(rect(-1, y, 102, h), c)
        for i in range(13):
            x = 8.2 * i + 0.6
            for s in (-1, 1):
                remplir(
                    trace((x, 97.2), (x + s * 2.9, 95.8), (x + s * 2.9, 98.6)),
                    "#E2364A",
                )
                remplir(
                    trace(
                        (x + s * 0.9, 97.2), (x + s * 2.9, 96.4), (x + s * 2.9, 98.0)
                    ),
                    "#FFF2DC",
                )
            remplir(
                trace(
                    (x + 4.1, 95.6), (x + 5.0, 97.2), (x + 4.1, 98.8), (x + 3.2, 97.2)
                ),
                "#FFC83E",
            )
            remplir(
                trace(
                    (x + 4.1, 96.4), (x + 4.55, 97.2), (x + 4.1, 98.0), (x + 3.65, 97.2)
                ),
                "#241E3A",
            )

    # 1.7 -- Drapeau -----------------------------------------------------------

    def drapeau():
        l, h = 20.0, 13.333
        with cadre_drapeau(l, h):
            painter.fillRect(QRectF(0, 0, l, h), QColor("#FFFFFF"))
            painter.fillRect(QRectF(0, 0, l, h * 0.3), QColor("#001489"))
            painter.fillRect(QRectF(0, h * 0.7, l, h * 0.3), QColor("#009A44"))
            with repere(l / 2, 0, l / 840):  # mokorotlo noir
                noir = "#000000"
                remplir(
                    trace(
                        (-8, 252),
                        (8, 252),
                        (60, 326),
                        (74, 319),
                        (91, 353),
                        (0, 398, -91, 353),
                        (-74, 319),
                        (-60, 326),
                    ),
                    noir,
                )
                anse = trace(
                    (-18, 262),
                    (-52, 190, -20, 182),
                    (0, 178),
                    (20, 182),
                    (52, 190, 18, 262),
                    ferme=False,
                )
                trait(anse, noir, 8)
                remplir(trace((-7, 260), (-7, 184), (7, 184), (7, 260)), noir)
                remplir(trace((-20, 232), (0, 212), (20, 232)), noir)
                for k in range(9):
                    t = -1 + k / 4
                    with repere(66 * t, 361 - 17 * t * t, 1, -26 * t):
                        remplir(
                            trace((-6.6, -4.6), (4.6, -4.6), (6.6, 4.6), (-4.6, 4.6)),
                            "#FFFFFF",
                        )

    # 1.8 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        maloti()
        volee(((44, 22, 0.6), (47, 20, 0.45), (68, 19, 0.45)), "#5E5E9E")
        gorge()
        prairie()
        hutte(88.6, 66.4, 0.86, "#E2925E", "#8E2A3E")
        fumee(88.6, 54.8)
        hutte(96.8, 70.0, 0.92, "#F2C48E", "#1E5E8E")
        hutte(55.4, 64.0, 0.52, "#E9A87E", "#8E2A3E")
        for x, y, e, s in (
            (90.0, 77.4, 0.42, 1),
            (95.6, 80.0, 0.46, -1),
            (89.4, 82.0, 0.46, 1),
            (97.4, 86.0, 0.5, -1),
            (57.8, 69.6, 0.3, 1),
        ):
            mouton(x, y, e, s)
        poney(71.6, 91.6, 1.04)
        cavalier(71.6, 91.6, 1.04)
        aloes(34.6, 88.0, 9.6)
        frise()
        assombrir_bords("#141E5A", 85)
        drapeau()
    finally:
        painter.restore()
