################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.072 – Salvador                                                           #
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


def draw_el_salvador_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    Au pied du cône noir de l'Izalco, la pyramide maya de Tazumal émerge des
    caféiers et un maquilishuat fleurit de rose. Un surfeur file sur les vagues
    du Pacifique devant le rocher d'El Tunco. Au premier plan, le torogoz,
    oiseau national, s'envole près d'une hampe d'izote, la fleur nationale.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (30.0, 25.0)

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

    def brume(y, h, couleur, alpha):
        """Voile horizontal, plus dense en bas."""
        painter.fillRect(
            QRectF(-1, y, 102, h),
            degrade(0, y, 0, y + h, rgba(couleur, 0), rgba(couleur, alpha)),
        )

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

    def plumes(axe_1, axe_2, rangs, n, angle, l, w, couleurs, rachis=None):
        """
        Rangées de plumes imbriquées entre deux lignes (listes de points) ; le premier
        rang est posé en dernier, comme sur une aile.
        """
        a1, a2 = lisser(axe_1, 8), lisser(axe_2, 8)
        for r in range(rangs - 1, -1, -1):
            t = r / max(1, rangs - 1)
            c = mix(couleurs[0], couleurs[1], t)
            for i in range(n):
                s = (i + 0.5 * (r % 2)) / n
                x1, y1 = a1[min(len(a1) - 1, int(s * (len(a1) - 1)))]
                x2, y2 = a2[min(len(a2) - 1, int(s * (len(a2) - 1)))]
                plume(
                    x1 + (x2 - x1) * t,
                    y1 + (y2 - y1) * t,
                    angle(s, t) if callable(angle) else angle,
                    l,
                    w,
                    c if (i + r) % 2 else mix(c, couleurs[2], 0.28),
                    rachis,
                )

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

    # 1.2 -- Ciel et volcans ---------------------------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 60),
            degrade(0, 0, 0, 54, "#1458B4", "#3E9EE0", "#A9DEEC", "#FFF0C0", "#FFD092"),
        )
        halo(*SOLEIL, 50, 36, "#FFF8D4", 235)
        rayons(*SOLEIL, 28, 112, "#FFFFFF", 32)
        ovale(*SOLEIL, 4.8, 4.8, "#FFFFF0")
        alea = random.Random(503)
        for x, y, l, h in (
            (41, 9, 9, 2.8),
            (91, 11, 11, 3.8),
            (9, 34, 9, 3.0),
            (44, 33, 8, 2.2),
        ):
            nuage(x, y, l, h, "#FFFFFF", "#FFF0CE", "#9CBCE0", alea, 28)

    def volcans():
        alea = random.Random(8)
        # Santa Ana et Cerro Verde, bleutés
        for pts, c1, c2 in (
            (
                ((-4, 50), (8, 44), (20, 38), (30, 37.4), (40, 42), (52, 48), (60, 52)),
                "#7E9EC4",
                "#C4D2D4",
            ),
            (
                ((74, 50), (84, 40), (90, 36.6), (96, 36), (104, 40)),
                "#7E9AC0",
                "#C9D2CE",
            ),
        ):
            crete = lisser([*pts], 7)
            remplir(
                trace(*crete, (crete[-1][0], 62), (crete[0][0], 62)),
                degrade(0, 36, 0, 54, c1, c2),
            )
        # Izalco, cône de cendre presque parfait
        cone = trace(
            (42, 56),
            (58, 40, 66.4, 21.6),
            (68, 20.6, 70, 21.4),
            (72.4, 20.4, 74.2, 21.8),
            (82, 40, 100, 56),
        )
        remplir(cone, degrade(46, 0, 96, 0, "#9A8A98", "#6E6078", "#453C5E", "#332C4E"))
        with decoupe(cone):
            for _ in range(70 if detail else 36):  # coulées et éboulis
                t = alea.uniform(-1, 1)
                y = alea.uniform(22, 46)
                x = 70 + t * (y - 17) * 0.72
                k = (x - 70) / 26
                l, h = alea.uniform(0.6, 1.9), alea.uniform(6, 15)
                remplir(
                    trace(
                        (x, y),
                        (x + k * h * 0.5 - l * 0.4, y + h * 0.6),
                        (x + k * h - l, y + h),
                        (x + k * h * 1.1 + l * 0.5, y + h * 0.94),
                        (x + k * h * 0.56 + l * 0.5, y + h * 0.5),
                    ),
                    rgba(
                        alea.choice(("#2A2442", "#A898A4", "#5E526E", "#C9A890")), 120
                    ),
                )
            halo(56, 42, 10, 16, "#FFE2B4", 90)
        remplir(
            trace(
                (66.4, 21.6), (70, 23.4, 74.2, 21.8), (72.4, 20.4, 70, 21.4), (68, 20.6)
            ),
            "#2A2442",
        )
        bouffees(
            [(71.4, 19.4, 0.9), (72.6, 18, 1.2), (74.6, 16.8, 1.4), (77.2, 16.4, 1.5)],
            "#FFFFFF",
            "#F2E2D9",
            "#A9A4BE",
        )
        brume(48, 11, "#FFF2D6", 150)

    def collines():
        alea = random.Random(12)
        for y, c1, c2, g in (
            (50.6, "#6EAE6E", "#3E8A56", 1),
            (55, "#8EC45E", "#3E8E4A", 2),
        ):
            a = random.Random(g)
            pts = lisser([(-4 + i * 9, y + a.uniform(-1.8, 1.4)) for i in range(13)], 7)
            remplir(
                trace(*pts, (106, 74), (-4, 74)), degrade(0, y - 2, 0, y + 10, c1, c2)
            )
        for i in range(120 if detail else 60):  # rangs de caféiers et cerises
            x, y = 40 + (i * 7.7) % 62, 53.4 + (i % 9) * 1.1
            ovale(x, y, 1.2, 0.8, ("#1F6E44", "#2F8A4A", "#17593E")[i % 3])
            ovale(x - 0.3, y - 0.3, 0.6, 0.3, "#8ECC6A")
            if i % 2:
                ovale(x + 0.5, y + 0.1, 0.26, 0.26, "#E2303A")

    # 1.3 -- Tazumal -----------------------------------------------------------

    def tazumal(x, base, e):
        """Pyramide à degrés, escalier central et temple."""
        alea = random.Random(21)
        with repere(x, base, e):
            halo(2, 0.8, 27, 2.0, "#1F4A34", 170)
            for k, (l, y, h) in enumerate(
                (
                    (23, 0, 3.6),
                    (20, -3.6, 3.4),
                    (17, -7.0, 3.2),
                    (14, -10.2, 3.2),
                    (11, -13.4, 3.0),
                    (8.4, -16.4, 2.8),
                )
            ):
                face = trace((-l, y), (-l + 0.8, y - h), (l - 0.8, y - h), (l, y))
                moellons(
                    face,
                    (-l, y - h, l, y),
                    1.7,
                    0.8,
                    ("#C9B49A", "#B09A86", "#DCC9AA", "#9A8478", "#C2AA8A"),
                    "#6E5A58",
                    30 + k,
                )
                remplir(
                    face,
                    degrade(
                        -l,
                        0,
                        l,
                        0,
                        rgba("#FFF0CE", 110),
                        rgba("#FFF0CE", 0),
                        rgba("#3A2A4E", 130),
                    ),
                )
                ligne(-l + 0.6, y - h, l - 0.6, y - h, "#FFF3D6", 0.42)
                for _ in range(5):
                    px = alea.uniform(-l, l)
                    ovale(
                        px,
                        y - h * alea.random(),
                        alea.uniform(0.6, 1.6),
                        0.36,
                        rgba("#7EA04E", 190),
                    )
            remplir(
                trace((-6.0, 0), (-3.4, -16.4), (3.4, -16.4), (6.0, 0)),
                degrade(-6, 0, 6, 0, "#E9D9B9", "#CDB698", "#8E7A78"),
            )
            for k in range(24):
                t = k / 24
                l = 4.9 - 2.2 * t
                ligne(-l, -16.4 * t - 0.3, l, -16.4 * t - 0.3, "#6E5A58", 0.18)
            for s in (-1, 1):
                remplir(
                    trace(
                        (s * 6.0, 0), (s * 3.4, -16.4), (s * 2.8, -16.4), (s * 5.0, 0)
                    ),
                    "#F2E4C6",
                )
            remplir(
                rect(-5.4, -23.4, 10.8, 4.4), degrade(-5, 0, 5, 0, "#D9C6A4", "#A08C82")
            )
            for px in (-3.4, 0, 3.4):
                remplir(rect(px - 0.9, -22.4, 1.8, 3.3), "#3E3044")
            remplir(rect(-6.2, -24.4, 12.4, 1.2), "#F2E4C6")
            remplir(trace((-4.6, -24.4), (0, -27.6, 4.6, -24.4)), "#6EAE4E")
            for px, py in ((-9, -10.6), (9.6, -7.4), (13, -4)):
                herb = rect(px, py, 0.01, 0.01)
                remplir(herb, "#6EAE4E")

    def maquilishuat(x, y, e):
        """Arbre national aux fleurs roses."""
        alea = random.Random(5)
        with repere(x, y, e):
            halo(1, 0.4, 9, 1.0, "#1F4A34", 170)
            branche(
                [(0, 0), (-0.4, -5), (0.4, -9.4)],
                (1.9, 1.4, 1.0),
                "#4A3440",
                "#7E6064",
                "#C9A89A",
            )
            for pts in (
                [(0, -7), (-4, -11), (-7.4, -13)],
                [(0.2, -8), (3.6, -12), (7.4, -13.4)],
                [(0.3, -9), (0.4, -13), (-0.6, -17)],
            ):
                branche(pts, (0.9, 0.6, 0.2), "#4A3440", "#7E6064", "#C9A89A")
            for px, py, r in (
                (-7, -13.6, 4.4),
                (7, -14, 4.6),
                (-3.4, -17.4, 4.8),
                (3.6, -18, 4.8),
                (0, -13.6, 4.2),
                (0, -21, 4.0),
            ):
                feuillu(px, py, r, r * 0.78, "#C8508E", "#F28EBC", "#FFD9E9", alea, 0.7)
            for _ in range(nombre(36)):
                ovale(
                    alea.uniform(-9, 10), alea.uniform(-0.6, 1.6), 0.4, 0.22, "#F7A8CC"
                )

    # 1.4 -- Pacifique et surf -------------------------------------------------

    def pacifique():
        alea = random.Random(1524)
        plage = trace(
            (-2, 68), (20, 65.6, 44, 67.4), (74, 69.6, 102, 65.6), (102, 102), (-2, 102)
        )
        remplir(plage, degrade(0, 66, 0, 72, "#E9CFA0", "#B99A7E"))
        mer = trace(
            (-2, 71), (24, 68.4, 46, 70), (76, 72, 102, 68.4), (102, 102), (-2, 102)
        )
        remplir(mer, degrade(0, 69, 0, 101, "#7EDCD9", "#2FA4C6", "#1470A8", "#0E4A86"))
        vagues(71, 100, ("#FFFFFF", "#9CE4E2", "#0F5488"), alea, 260)
        for k in range(60 if detail else 30):
            t = k / (60 if detail else 30)
            x = -2 + 104 * t
            y = (
                71
                - 2.0 * math.sin(math.pi * min(1, t * 2.1)) * (t < 0.476)
                + 1.4 * math.sin(math.pi * (t - 0.476) / 0.524) * (t >= 0.476)
            )
            ovale(x, y, alea.uniform(0.8, 1.7), alea.uniform(0.24, 0.5), "#FFFFFF")

    def tunco(x, y, e):
        alea = random.Random(14)
        with repere(x, y, e):
            rocher(0, -4.4, 5.6, 6.4, "#A98A7A", "#6E5660", "#35294A", alea)
            rocher(6.4, -1.4, 3.4, 3.0, "#A98A7A", "#6E5660", "#35294A", alea)
            rocher(-6.0, -0.8, 2.6, 2.0, "#A98A7A", "#6E5660", "#35294A", alea)
            for px, py in ((-1.6, -10), (1.4, -9.8), (0, -10.6)):
                feuillu(px, py, 1.7, 1.0, "#2E7A48", "#5EA852", "#C4E07A", alea, 0.6)
            for k in range(15):
                halo(
                    -9 + k * 1.35, 0.8 + 0.4 * math.sin(k * 2), 1.4, 0.7, "#FFFFFF", 225
                )

    def deferlante():
        """Rouleau vert émeraude et surfeur dans le tube."""
        alea = random.Random(77)
        dos = trace(
            (36, 101),
            (44, 92, 52, 84),
            (60, 76.4, 74, 75.4),
            (88, 74.6, 102, 80),
            (102, 102),
            (36, 102),
        )
        remplir(dos, degrade(0, 75, 0, 101, "#5FE0CC", "#1FA8B4", "#0F6E9E", "#0C4A80"))
        with decoupe(dos):
            for k in range(26 if detail else 14):
                x = 42 + k * 2.4
                courbe(
                    x + 8,
                    74 + 0.3 * k,
                    x + 2,
                    86,
                    x + 7,
                    102,
                    rgba("#D9FFF0" if k % 2 else "#0E5E94", 120),
                    0.34,
                )
            remplir(
                trace((52, 84), (64, 78, 84, 80), (72, 84, 64, 93), (54, 96, 44, 97)),
                rgba("#0C4A80", 90),
            )
        # Lèvre écumante
        for k in range(80 if detail else 40):
            t = k / (80 if detail else 40)
            x = 46 + 58 * t
            y = (
                90
                - 15.0 * math.sin(math.pi * min(1.0, t * 1.24) * 0.5)
                + 4.6 * max(0, t - 0.6)
                + alea.uniform(-0.8, 0.8)
            )
            r = alea.uniform(0.7, 1.9)
            ovale(
                x, y, r * 1.3, r * 0.9, alea.choice(("#FFFFFF", "#FFFFFF", "#D9F6F7"))
            )
        for _ in range(nombre(70)):
            x = alea.uniform(46, 101)
            t = (x - 46) / 58
            y = (
                88
                - 15.0 * math.sin(math.pi * min(1.0, t * 1.24) * 0.5)
                - alea.uniform(0, 4.6)
            )
            ovale(x, y, 0.26, 0.26, "#FFFFFF")

    def surfeur(x, y, e, sens):
        peau, ombre = "#B97A52", "#8E5438"
        with repere(x, y, e, 0, sens):
            planche = trace(
                (-8.4, 1.0),
                (-4, -0.8, 3, -0.2),
                (7.4, 0.4, 9.6, 2.6),
                (3, 3.2, -3, 2.6),
                (-7.0, 2.2, -8.4, 1.0),
            )
            halo(0, 3.0, 9, 1.2, "#FFFFFF", 200)
            remplir(planche, degrade(-8, 0, 9, 0, "#FFD23E", "#FFFFFF", "#F2603E"))
            courbe(-8, 1.1, 0, 0.4, 9.2, 2.5, "#1F4E9E", 0.24)
            for pts, c in (
                ([(-0.6, -5.8), (-4.0, -4.0), (-3.8, 0.2)], ombre),
                ([(0.6, -5.8), (4.4, -4.0), (3.4, 0.8)], peau),
            ):
                axe = lisser(pts, 6)
                remplir(ruban(axe, (2.2, 1.6, 1.0)), c)
                ovale(pts[2][0] + 0.4, pts[2][1] + 0.1, 1.0, 0.42, c)
            remplir(
                trace(
                    (-2.0, -7.2),
                    (2.0, -7.4),
                    (3.8, -4.8),
                    (2.0, -3.4),
                    (0, -5.0),
                    (-2.6, -3.0),
                    (-3.6, -4.8),
                ),
                "#1F5EC4",
            )
            ligne(-3.0, -4.6, -1.4, -6.8, "#FFFFFF", 0.36)
            remplir(
                trace(
                    (-1.8, -7.0),
                    (-2.4, -11, -0.8, -12.4),
                    (1.8, -12.8),
                    (3.0, -10.4, 1.9, -7.0),
                ),
                degrade(-2, 0, 3, 0, ombre, peau, "#D99A6E"),
            )
            for pts, c in (
                ([(-0.4, -12.0), (-4.4, -12.6), (-7.4, -15.0)], ombre),
                ([(1.8, -12.0), (5.2, -11.0), (8.4, -12.8)], peau),
            ):
                axe = lisser(pts, 6)
                remplir(ruban(axe, (1.4, 1.0, 0.7)), c)
                ovale(*pts[2], 0.52, 0.52, c)
            ovale(1.2, -14.4, 1.35, 1.55, peau)
            remplir(
                trace(
                    (-0.4, -14.0),
                    (-0.9, -16.6, 1.2, -16.6),
                    (3.0, -16.4, 2.7, -14.8),
                    (1.2, -15.6, 0.4, -13.4),
                ),
                "#241420",
            )
            for k in range(4):
                courbe(
                    -0.2,
                    -14.8 + k * 0.4,
                    -1.8,
                    -14.4 + k * 0.4,
                    -2.8,
                    -13.4 + k * 0.6,
                    "#241420",
                    0.34,
                )

    # 1.5 -- Torogoz, oiseau national ------------------------------------------

    def torogoz(x, y, e, angle):
        turq, bleu, vert, roux = "#2FD0DC", "#1470C4", "#3FAE7A", "#C8703A"
        with repere(x, y, e, angle):
            # Longues rectrices à raquettes
            for s, (cx, cy, qx, qy) in enumerate(
                ((10, 7.0, 19.0, 9.4), (9, 9.4, 16.0, 14.4))
            ):
                courbe(3.4, 2.4, cx, cy - 2, qx, qy, bleu, 0.36)
                a = math.degrees(math.atan2(qy - cy + 2, qx - cx))
                plume(qx - 0.4, qy - 0.2, a, 5.0, 2.2, "#1BA6DC", "#0E3E8E")
                plume(
                    qx + 2.0,
                    qy - 0.2 + 2.0 * math.tan(math.radians(a)),
                    a,
                    2.7,
                    1.7,
                    "#0F1E4E",
                )
            for i in range(5):
                plume(
                    2.6,
                    1.6 + 0.3 * i,
                    30 + 5 * i,
                    8.0 - 0.5 * i,
                    1.1,
                    (bleu, turq)[i % 2],
                    "#0E3E8E",
                )
            # Ailes déployées
            for axe_, a1, a2, c, n in (
                (
                    [(-1.0, -2.4), (3.0, -9.0), (8.6, -14.6)],
                    76,
                    -34,
                    ("#1E8EBE", "#14509E"),
                    13,
                ),
                (
                    [(-2.4, -2.0), (-6.4, -9.0), (-6.0, -17.0)],
                    64,
                    -62,
                    (turq, "#1C7ED0"),
                    15,
                ),
            ):
                axe = lisser(axe_, 9)
                for i in range(n):
                    t = i / (n - 1)
                    px, py = axe[int(t * (len(axe) - 1))]
                    plume(
                        px,
                        py,
                        a1 + (a2 - a1) * t,
                        7.4 + 2.6 * math.sin(math.pi * t * 0.7),
                        1.7,
                        c[i % 2] if t < 0.86 else "#0F2A5E",
                        rgba("#D9FFFF", 150),
                    )
                for i in range(n - 4):
                    t = i / (n - 5) * 0.8
                    px, py = axe[int(t * (len(axe) - 1))]
                    plume(
                        px,
                        py,
                        a1 + (a2 - a1) * t,
                        4.2,
                        1.5,
                        (vert, "#7ED89A")[i % 2],
                        rgba("#FFFFFF", 110),
                    )
                remplir(
                    ruban(axe, (2.6, 1.8, 0.5)),
                    degrade(axe[0][0], 0, axe[-1][0], 0, vert, turq),
                )
            corps = trace(
                (-8.0, -2.4),
                (-6.4, -5.2, -2.0, -4.6),
                (2.4, -3.8, 5.0, 2.8),
                (1.4, 3.8, -3.0, 3.2),
                (-7.4, 2.0, -8.0, -2.4),
            )
            remplir(corps, degrade(0, -5, 0, 4, vert, "#A9C46A", "#E2A05A", roux))
            with decoupe(corps):
                plumes(
                    [(-6.6, 1.6), (-3, 2.6), (2, 3)],
                    [(-5.6, -3), (-1, -3), (3.4, 0.6)],
                    5,
                    9,
                    26,
                    2.0,
                    0.85,
                    ("#E9B06A", "#C97A44", "#F2C88A"),
                    rgba("#7E3E2A", 90),
                )
            tete = trace(
                (-6.0, -4.6),
                (-7.0, -8.2, -10.2, -7.8),
                (-13.0, -7.2, -12.8, -4.2),
                (-12.0, -1.8, -9.4, -1.0),
                (-7.4, -0.6, -6.0, -1.4),
            )
            remplir(tete, degrade(0, -8, 0, -1, "#3FAE7A", "#7ED89A", "#D9A05E"))
            trait(
                trace((-12.4, -5.6), (-9.6, -8.0, -6.4, -5.4), ferme=False),
                "#7EF2F2",
                1.0,
            )
            remplir(
                trace(
                    (-13.0, -4.4),
                    (-10.4, -5.8, -7.2, -4.2),
                    (-6.6, -3.0, -7.4, -2.6),
                    (-9.8, -3.2, -13.0, -3.4),
                ),
                "#14121E",
            )
            remplir(
                trace(
                    (-12.6, -5.0),
                    (-15.6, -5.0, -18.6, -2.6),
                    (-15.6, -2.4, -12.4, -2.6),
                ),
                degrade(0, -5, 0, -2.4, "#4A4458", "#17141F"),
            )
            courbe(-12.6, -3.7, -15.4, -3.8, -18.2, -2.7, "#8E8A9E", 0.17)
            oeil(-10.0, -4.4, 0.62, "#C8502E", "#14121E")
            remplir(
                trace((-7.8, -0.4), (-6.4, 1.6), (-5.6, 0.4), (-6.4, -0.8)), "#14121E"
            )
            for s in (0, 1.2):
                courbe(-0.6 + s, 3.0, 0.2 + s, 4.0, 1.0 + s, 3.8, "#4A4050", 0.36)

    # 1.6 -- Izote, fleur nationale --------------------------------------------

    def izote(x, y, e):
        alea = random.Random(19)
        with repere(x, y, e):
            for k in range(23):  # feuilles en épée
                a = -178 + 176 * ((k * 7) % 23) / 22
                l = 15.6 + 2.4 * math.sin(k * 2.3)
                feuille(
                    0, 0, a, l, 1.7, ("#1F6E4A", "#2F8E52", "#17563E")[k % 3], "#A9E08A"
                )
            ligne(0, 0, 0.3, -27, "#8EB45A", 1.1)
            fleurs = []
            for k in range(34 if detail else 24):
                t = k / (34 if detail else 24)
                py = -8.4 - 21.6 * t
                l = 7.4 * (1 - t) ** 0.8 + 0.8
                fleurs.append(
                    (
                        l * math.sin(k * 2.4),
                        py + 0.36 * abs(math.sin(k * 2.4)) * l,
                        2.1 - 0.9 * t,
                    )
                )
            for px, py, r in sorted(fleurs, key=lambda f: f[1]):
                courbe(
                    0.1,
                    py - 0.6,
                    px * 0.5,
                    py - r - 0.8,
                    px,
                    py - r * 0.6,
                    "#A9C46A",
                    0.24,
                )
                for a in (52, 90, 128, 70, 110):  # clochettes de cire
                    plume(
                        px,
                        py - r * 0.7,
                        a,
                        r * 1.45,
                        r * 0.62,
                        ("#FFFFFF", "#FFF6E0", "#F4EBD9")[int(a) % 3],
                        rgba("#D9C9B4", 150),
                    )
                ovale(px, py - r * 0.6, r * 0.36, r * 0.3, "#C9DC94")
            for k in range(5):
                ovale(
                    0.3 + 0.5 * math.sin(k * 2),
                    -30 - k * 0.8,
                    0.8 - 0.1 * k,
                    1.0 - 0.1 * k,
                    "#F2F4D9",
                )

    def rive():
        alea = random.Random(2)
        for x, y, rx, ry in ((2, 100, 8, 4), (24, 101.4, 7, 3), (37, 102, 5, 2)):
            rocher(x, y, rx, ry, "#A98A7A", "#6E5660", "#35294A", alea)

    # 1.7 -- Drapeau -----------------------------------------------------------

    def drapeau():
        l, h = 21.0, 11.85
        with cadre_drapeau(l, h):
            for i, c in enumerate(("#0047AB", "#FFFFFF", "#0047AB")):
                painter.fillRect(QRectF(0, i * h / 3, l, h / 3 + 0.05), QColor(c))
            painter.translate(l / 2, h / 2)
            for k in range(26):  # devise circulaire dorée
                a = 0.8 * math.pi + 1.4 * math.pi * k / 25
                ovale(1.76 * math.cos(a), 1.76 * math.sin(a), 0.1, 0.13, "#D9A62E")
            for s in (-1, 1):
                for k in range(9):
                    a = math.radians(90 - s * (12 + 15 * k))
                    ovale(1.42 * math.cos(a), 1.42 * math.sin(a), 0.24, 0.13, "#2E8E3E")
                for d in (0.42, 0.8):
                    ligne(s * d * 0.6, 0.9, s * d, -0.95, "#C98A2E", 0.07)
                    remplir(
                        trace(
                            (s * d, -0.95), (s * (d + 0.3), -0.7), (s * (d - 0.1), 0.2)
                        ),
                        "#0047AB",
                    )
            remplir(trace((0, -1.15), (1.05, 0.72), (-1.05, 0.72)), "#D9A62E")
            remplir(trace((0, -0.84), (0.82, 0.6), (-0.82, 0.6)), "#A9DCF2")
            remplir(
                trace((-0.6, 0.36), (-0.3, 0.02), (0, 0.3), (0.3, 0.02), (0.6, 0.36)),
                "#3E8E3E",
            )
            remplir(rect(-0.76, 0.3, 1.52, 0.3), "#1F6ED2")
            ovale(0, -0.24, 0.13, 0.13, "#E2303A")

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
        volee(((52, 20, 0.7), (55.4, 18.6, 0.55), (49, 18.8, 0.5)), "#3E5E8E")
        collines()
        maquilishuat(47.0, 66.4, 0.86)
        tazumal(23, 65.6, 0.72)
        pacifique()
        tunco(86, 72.6, 0.86)
        deferlante()
        surfeur(66, 88.4, 0.92, -1)
        rive()
        izote(13, 98, 1.06)
        torogoz(47.6, 37.6, 1.02, -8)
        assombrir_bords("#14204A", 95)
        drapeau()
    finally:
        painter.restore()
