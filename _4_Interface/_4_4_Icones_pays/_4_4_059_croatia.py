################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.059 – Croatie                                                            #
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


def draw_croatia_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    Les lacs de Plitvice dévalent leurs barrages de mousse, en bas, jusqu'à une passerelle de
    rondins. Les dalmatiens, race de Dalmatie, naissent tout blancs : ici, un chiot ressort de la
    cascade sans ses taches ! Son frère les repêche à l'épuisette, le canard en a gardé
    quelques-unes et papa n'en revient pas. Il porte une cravate, mot qui vient de « croate ». Au
    couchant : les remparts et les toits orange de Dubrovnik, l'église Saint-Marc de Zagreb et ses
    blasons de tuiles et, au loin, l'arène de Pula, qui porta en 2003 une cravate de 808 mètres.
    Frise de licitars, les cœurs en pain d'épices glacé.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (47.0, 26.0)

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

    def frondaison(boules, tons, alea, finesse=1.0):
        """Couronne d'arbre : masses bosselées, puis feuilles tournées vers le jour."""
        masses = []
        for x, y, r in boules:
            lobes = [(x, y, r * 0.8)]
            for i in range(5):
                a = i * 1.257 + alea.uniform(-0.4, 0.4)
                lobes.append(
                    (
                        x + r * 0.56 * math.cos(a),
                        y + r * 0.46 * math.sin(a),
                        r * alea.uniform(0.44, 0.62),
                    )
                )
            for lx, ly, lr in lobes:
                ovale(lx, ly, lr, lr * 0.9, tons[0])
            masses.append((x, y, r, lobes))
        for x, y, r, lobes in masses:
            ux, _ = vers_soleil(x, y)
            lots = [QPainterPath() for _ in tons]
            for _ in range(nombre(r * r * 13 / finesse)):
                lx, ly, lr = alea.choice(lobes)
                a, d = alea.uniform(0, 2 * math.pi), math.sqrt(alea.random()) * 1.12
                px, py = lx + d * lr * math.cos(a), ly + d * lr * math.sin(a) * 0.9
                dx, dy = (px - x) / r, (py - y) / r
                v = (
                    0.47
                    + 0.44 * (dx * ux * 0.8 - dy * 0.75)
                    + alea.uniform(-0.15, 0.15)
                )
                lot = lots[max(0, min(len(tons) - 1, int(v * len(tons))))]
                b, l = (
                    math.atan2(dy, dx) + alea.uniform(-0.9, 0.9),
                    alea.uniform(0.25, 0.55) * finesse,
                )
                lot.moveTo(px, py)
                lot.lineTo(px + l * math.cos(b), py + l * math.sin(b) * 0.8 + 0.12)
            for lot, ton in zip(lots, tons):
                trait(lot, ton, 0.36 * finesse)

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

    # 1.2 -- Le couchant sur l'Adriatique --------------------------------------

    def membre(points, largeurs, couleur):
        """Bras, patte ou tuyau, articulations arrondies."""
        p = ruban(lisser(points, 8), largeurs)
        for k, q in enumerate(points):
            r = largeurs[round(k * (len(largeurs) - 1) / (len(points) - 1))]
            p.addEllipse(QPointF(*q), r, r)
        p.setFillRule(Qt.FillRule.WindingFill)
        remplir(p, couleur)

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 40),
            degrade(0, 0, 0, 34, "#4E9EDE", "#A2D6E6", "#FFE6BE", "#FFC282"),
        )
        halo(47, 26, 30, 20, "#FFF6CE", 230)
        ovale(47, 26, 4.2, 4.2, "#FFFFF2")
        alea = random.Random(3)
        nuage(60.0, 10.0, 8.0, 2.6, "#FFFFFF", "#FFEAD2", "#B2CAE6", alea, 16)
        nuage(88.0, 14.0, 9.0, 2.8, "#FFFFFF", "#FFE2C2", "#B2CAE6", alea, 16)
        volee([(55, 19, 0.8), (58.4, 17.4, 0.7), (72, 15.6, 0.7)], "#4E6E8E")

    def mer():
        painter.fillRect(
            QRectF(-1, 33, 102, 40),
            degrade(0, 33, 0, 66, "#FFD29E", "#7EC2D2", "#2E92BE", "#1E6EA6"),
        )
        for pts, c in (
            ([(50, 33.4), (58, 31.6), (70, 32.2), (84, 30.4), (104, 28.6)], "#8E9EC6"),
            ([(38, 33.4), (42, 32.4), (46, 33.4)], "#A2AECE"),
        ):
            remplir(trace(*lisser(pts, 6), (pts[-1][0], 34), (pts[0][0], 34)), c)
        alea = random.Random(5)
        vagues(35, 66, ("#FFFFFF", "#C2EEF2", "#1A5E96"), alea, 150, 36, 103)
        reflets(47, 34, 60, ("#FFFFF2", "#FFE6A2"), alea, 110, 0.8)

    def cap_de_pula():
        """Presqu'île d'Istrie, socle de l'arène."""
        pente = lisser(
            [
                (57.0, 35.4),
                (63.0, 33.0),
                (70.0, 30.8),
                (84.0, 30.6),
                (94.0, 32.4),
                (104, 32.0),
            ],
            6,
        )
        remplir(
            trace(*pente, (104, 37.0), (80, 36.4), (66, 36.6), (57.0, 35.4)),
            degrade(0, 30, 0, 37, "#9EB26A", "#5E8E62"),
        )
        courbe(57.6, 35.8, 68, 37.4, 80, 36.6, "#FFF2D2", 0.4)
        alea = random.Random(16)
        for x, y in (
            (62.0, 34.4),
            (65.2, 33.4),
            (88.6, 32.6),
            (91.6, 33.0),
            (95.4, 33.4),
            (99.4, 33.0),
        ):
            feuillu(x, y, 1.5, 1.0, "#3E6E4E", "#6E9E52", "#D2DE7E", alea, 0.8)

    def galere(x, y, e):
        """Voilier à la voile en damier."""
        with repere(x, y, e):
            halo(0, 1.6, 5.0, 0.8, "#0E3E6E", 150)
            remplir(
                trace((-4.6, -0.4), (4.8, -0.6), (3.2, 1.7), (-3.0, 1.7)),
                degrade(0, -1, 0, 2, "#A2623E", "#5E3436"),
            )
            ligne(0, -0.4, 0, -9.6, "#5E3436", 0.4)
            voile = trace(
                (-3.4, -8.6),
                (0, -9.4, 3.4, -8.6),
                (4.6, -5.0, 3.4, -1.6),
                (0, -2.8, -3.4, -1.6),
                (-2.2, -5.0, -3.4, -8.6),
            )
            remplir(voile, "#FFFFFF")
            with decoupe(voile):
                for i in range(5):
                    for j in range(5):
                        if (i + j) % 2 == 0:
                            remplir(
                                rect(-3.4 + 1.56 * i, -9.4 + 1.6 * j, 1.56, 1.6),
                                "#EE2A3E",
                            )
            remplir(trace((0, -9.6), (2.4, -10.4), (0, -11.0)), "#EE2A3E")

    class Arene:
        """Cylindre elliptique : angle de 0 (bord gauche) à 180 (bord droit), hauteur v de 0 (haut) à 1 (pied)."""

        X, HAUT, BAS, RX = 60.0, 20.6, 43.6, 33.0

        @classmethod
        def point(cls, angle, v, dos=False):
            a = math.radians(angle)
            ry = 4.4 + 2.6 * v
            return cls.X - cls.RX * math.cos(a), cls.HAUT + v * (cls.BAS - cls.HAUT) + (
                -ry if dos else ry
            ) * math.sin(a)

        @classmethod
        def bande(cls, v1, v2, a1=0.0, a2=180.0, dos=False, n=40):
            haut = [cls.point(a1 + (a2 - a1) * k / n, v1, dos) for k in range(n + 1)]
            bas = [cls.point(a1 + (a2 - a1) * k / n, v2, dos) for k in range(n + 1)]
            return trace(*haut, *bas[::-1])

    def baies_courbes(n, v1, v2, part, dos, couleur, cintre=True):
        """Rangée de baies qui suit la courbe du mur."""
        p = QPainterPath()
        for k in range(n):
            a = 180 * (k + 0.5) / n
            d = 90 * part / n
            (xa, ya), (xb, yb) = Arene.point(a - d, v2, dos), Arene.point(
                a + d, v2, dos
            )
            (xc, yc), (xd, yd) = Arene.point(
                a + d, v1 + 0.34 * (v2 - v1), dos
            ), Arene.point(a - d, v1 + 0.34 * (v2 - v1), dos)
            xm, ym = Arene.point(a, v1 - 0.16 * (v2 - v1), dos)
            p.addPath(
                trace((xa, ya), (xb, yb), (xc, yc), (xm, ym, xd, yd))
                if cintre
                else trace(
                    (xa, ya),
                    (xb, yb),
                    Arene.point(a + d, v1, dos),
                    Arene.point(a - d, v1, dos),
                )
            )
        remplir(p, couleur)

    def arene():
        pierre, clair, ombre = "#F2E2C2", "#FFFBEC", "#B29EA2"
        # Intérieur : mur du fond et gradins
        remplir(
            Arene.bande(0.0, 0.62, dos=True),
            degrade(27, 0, 93, 0, clair, "#D2BEAE", ombre),
        )
        baies_courbes(22, 0.28, 0.6, 0.56, True, "#8E8292")
        baies_courbes(22, 0.07, 0.2, 0.5, True, "#A2C6DE", False)
        # Mur de face
        mur = Arene.bande(0.0, 1.0)
        remplir(mur, degrade(27, 0, 93, 0, ombre, pierre, clair, pierre))
        if detail:
            with decoupe(mur):
                alea = random.Random(9)
                joints = QPainterPath()
                for _ in range(nombre(60)):
                    a, v = alea.uniform(2, 178), alea.random()
                    (x, y), (xb, yb) = Arene.point(a, v), Arene.point(
                        min(179, a + 1.6), v
                    )
                    joints.moveTo(x, y)
                    joints.lineTo(xb, yb)
                trait(joints, rgba("#A28E8E", 120), 0.2)
        baies_courbes(17, 0.06, 0.18, 0.5, False, "#7EB2D6", False)
        for v1, v2 in ((0.26, 0.54), (0.64, 0.95)):
            baies_courbes(17, v1, v2, 0.62, False, "#5E4E72")
            baies_courbes(17, v1 + 0.03, v2, 0.42, False, "#8E7A92")
        for v in (0.0, 0.215, 0.58, 1.0):
            trait(
                trace(*[Arene.point(180 * k / 40, v) for k in range(41)], ferme=False),
                "#FFFFFF" if v < 0.9 else ombre,
                0.5,
            )

    def cravate():
        """La cravate géante, vue de loin."""
        rouge = ("#FF4E56", "#E2203A", "#A20E2E")
        remplir(
            Arene.bande(0.36, 0.7),
            degrade(27, 0, 93, 0, rouge[2], rouge[1], rouge[0], rouge[1]),
        )
        remplir(
            trace((56.4, 44.0), (64.0, 44.0), (68.0, 60.0), (60.6, 68.0), (53.0, 60.0)),
            degrade(52, 0, 69, 0, rouge[2], rouge[1], rouge[0]),
        )
        remplir(
            trace(
                (53.4, 35.0),
                (60, 37.4, 66.6, 35.0),
                (64.2, 45.4),
                (60, 47.0, 55.8, 45.4),
            ),
            degrade(53, 0, 67, 0, rouge[1], rouge[0], rouge[1]),
        )

    # 1.3 -- Les villes --------------------------------------------------------

    def maison(x, y, l, h, toit, lumiere):
        """Maison à toit de tuiles vue d'un peu haut ; le soleil vient de la gauche."""
        remplir(rect(x, y - h, 0.6 * l, h), mix("#FFF2D6", "#FFFFFF", 0.4 * lumiere))
        remplir(rect(x + 0.6 * l, y - h, 0.4 * l, h), "#D2B2A6")
        remplir(
            trace(
                (x - 0.12 * l, y - h + 0.1),
                (x + 0.12 * l, y - 1.62 * h),
                (x + 0.78 * l, y - 1.62 * h),
                (x + 0.6 * l, y - h + 0.1),
            ),
            toit,
        )
        remplir(
            trace(
                (x + 0.6 * l, y - h + 0.1),
                (x + 0.78 * l, y - 1.62 * h),
                (x + 1.1 * l, y - h + 0.1),
            ),
            mix(toit, "#8E2E3E", 0.4),
        )
        for u in (0.12, 0.38):
            remplir(rect(x + u * l, y - 0.7 * h, 0.11 * l, 0.36 * h), "#7E5E76")

    def clocher(x, y, h, coiffe="dome"):
        """Tour carrée coiffée d'une coupole ou d'une flèche."""
        remplir(rect(x - 1.1, y - h, 1.3, h), "#FFFAEA")
        remplir(rect(x + 0.2, y - h, 0.9, h), "#D2B6AA")
        for k in range(2):
            remplir(rect(x - 0.7, y - h + 1.0 + 2.6 * k, 0.6, 1.3), "#7E5E76")
        ligne(x - 1.4, y - h, x + 1.4, y - h, "#FFFFFF", 0.4)
        if coiffe == "dome":
            remplir(
                trace(
                    (x - 1.2, y - h),
                    (x - 1.2, y - h - 2.2, x, y - h - 2.5),
                    (x + 1.2, y - h - 2.2, x + 1.2, y - h),
                ),
                degrade(x - 1.2, 0, x + 1.2, 0, "#9EBEC2", "#5E7E92"),
            )
        else:
            remplir(
                trace((x - 1.2, y - h), (x, y - h - 4.6), (x + 1.2, y - h)),
                degrade(x - 1.2, 0, x + 1.2, 0, "#FFA25E", "#C2563E"),
            )
        ligne(
            x,
            y - h - 2.4,
            x,
            y - h - (3.8 if coiffe == "dome" else 5.6),
            "#FFE29E",
            0.24,
        )

    def coupole(x, y, r_):
        """Grande église : tambour, coupole et lanternon."""
        remplir(
            rect(x - 1.7 * r_, y - 1.4 * r_, 3.4 * r_, 1.6 * r_),
            degrade(x - 1.7 * r_, 0, x + 1.7 * r_, 0, "#FFFAEA", "#D2B6AA"),
        )
        remplir(
            trace(
                (x - 1.8 * r_, y - 1.4 * r_),
                (x, y - 2.1 * r_),
                (x + 1.8 * r_, y - 1.4 * r_),
            ),
            "#F2864E",
        )
        remplir(
            rect(x - 0.9 * r_, y - 2.7 * r_, 1.8 * r_, 1.1 * r_),
            degrade(x - r_, 0, x + r_, 0, "#FFFFFF", "#D2B6AA"),
        )
        for d in (-0.5, 0, 0.5):
            remplir(
                rect(x + d * r_ - 0.12 * r_, y - 2.5 * r_, 0.24 * r_, 0.7 * r_),
                "#7E5E76",
            )
        remplir(
            trace(
                (x - 1.05 * r_, y - 2.7 * r_),
                (x - r_, y - 4.0 * r_, x, y - 4.1 * r_),
                (x + r_, y - 4.0 * r_, x + 1.05 * r_, y - 2.7 * r_),
            ),
            degrade(x - r_, 0, x + r_, 0, "#AECACE", "#5E7E92"),
        )
        remplir(rect(x - 0.2 * r_, y - 4.6 * r_, 0.4 * r_, 0.6 * r_), "#FFFAEA")
        ligne(x, y - 4.6 * r_, x, y - 5.3 * r_, "#FFE29E", 0.24)

    def tour_ronde(x, y, l, h):
        """Grosse tour ronde à couronne crénelée."""
        remplir(
            rect(x - l, y - h, 2 * l, h),
            degrade(x - l, 0, x + l, 0, "#F2DEBE", "#FFF6E2", "#D2B6A2", "#A2868E"),
        )
        remplir(
            rect(x - 1.14 * l, y - h - 0.5, 2.28 * l, 1.5),
            degrade(x - l, 0, x + l, 0, "#FFF2D6", "#FFFFF2", "#C2A69E"),
        )
        n = 6
        for k in range(n):
            remplir(
                rect(
                    x - 1.14 * l + 2.28 * l * (k + 0.12) / n,
                    y - h - 1.5,
                    1.7 * l / n,
                    1.1,
                ),
                mix("#FFFAEA", "#C2A69E", k / n),
            )
        for u, v in ((-0.4, 0.5), (0.3, 0.3)):
            remplir(rect(x + u * l, y - v * h - 0.6, 0.4, 1.3), "#6E4E66")

    def dubrovnik():
        """La vieille ville serrée dans ses remparts, posée sur son rocher."""
        alea = random.Random(14)
        for k in range(17):
            rocher(
                55.6 + 3.0 * k,
                59.4 + 0.9 * (k % 2) + 0.03 * k,
                3.2,
                3.6,
                "#FFF2D6",
                "#D2AE96",
                "#7E6A86",
                alea,
            )
        remplir(
            trace((56, 58), (58, 46), (66, 40.6), (104, 39.0), (104, 58)), "#C2766A"
        )
        remplir(
            trace(
                (56.4, 56.0),
                (56.6, 47.0),
                (65.4, 39.6),
                (67.6, 40.4),
                (60.6, 47.4),
                (60.4, 56.0),
            ),
            degrade(56, 0, 66, 0, "#FFF6E2", "#D2B6A2"),
        )
        for k in range(7):
            remplir(rect(57.0 + 1.3 * k, 45.8 - 1.02 * k, 0.8, 1.0), "#FFFAEA")
        toits = ("#FF9A52", "#F27A3E", "#FFB26A", "#E8683A", "#FF8A46")
        for rang in range(7):
            y, l = 42.4 + 2.05 * rang + 0.02 * rang * rang, 2.7 + 0.2 * rang
            x = 66.0 - 1.1 * rang + alea.uniform(-0.4, 0.4)
            if rang == 2:
                clocher(68.6, 46.8, 8.6)
                coupole(86.0, 47.4, 2.1)
            if rang == 4:
                coupole(75.0, 50.4, 1.7)
                clocher(96.0, 50.4, 11.0)
            while x < 102:
                lg = l * alea.uniform(0.85, 1.2)
                maison(
                    x,
                    y - alea.uniform(-0.2, 0.5) - 0.02 * (x - 60),
                    lg,
                    alea.uniform(1.7, 2.4),
                    alea.choice(toits),
                    alea.random(),
                )
                if alea.random() < 0.1:
                    remplir(
                        trace(
                            (x + lg, y),
                            (x + lg - 0.5, y - 2.4, x + lg + 0.3, y - 4.2),
                            (x + lg + 1.1, y - 2.4, x + lg + 0.7, y),
                        ),
                        "#2E6E52",
                    )
                x += 1.02 * lg
        # Remparts : chemin de ronde, créneaux, tours
        mur = trace((57.0, 60.0), (57.0, 53.4), (80, 55.4), (104, 54.6), (104, 61.0))
        remplir(mur, degrade(0, 53, 0, 61, "#FFF6E2", "#E6CCAE", "#B2929A"))
        if detail:
            with decoupe(mur):
                for _ in range(nombre(90)):
                    x, y = alea.uniform(57, 101), alea.uniform(55, 61)
                    ligne(
                        x, y, x + alea.uniform(0.6, 1.2), y, rgba("#8E6E7E", 110), 0.16
                    )
        for k in range(30):
            x = 57.6 + 1.5 * k
            y = 53.4 + 2.0 * (x - 57) / 23 if x < 80 else 55.4 - 0.8 * (x - 80) / 24
            remplir(rect(x, y - 0.8, 0.9, 1.0), "#FFFAEA")
        for x, h in ((70.0, 7.4), (84.0, 7.0), (96.4, 7.6)):
            remplir(
                rect(x - 1.7, 60.6 - h, 3.4, h),
                degrade(x - 1.7, 0, x + 1.7, 0, "#FFFAEA", "#F2DCBE", "#B2969A"),
            )
            for d in (-1.7, -0.5, 0.7):
                remplir(rect(x + d, 59.8 - h, 1.0, 1.0), "#FFFAEA")
            remplir(rect(x - 0.3, 62.8 - h, 0.6, 1.5), "#6E4E66")
        tour_ronde(58.2, 60.8, 3.0, 11.0)

    def saint_marc(x, y, e):
        """Saint-Marc de Zagreb : toit de tuiles vernissées aux deux grands blasons."""
        with repere(x, y, e):
            halo(0, 0.2, 14, 1.4, "#1E4E3E", 170)
            # Clocher
            remplir(rect(6.6, -18.0, 3.0, 18.0), "#FFFAEE")
            remplir(rect(9.6, -18.0, 2.2, 18.0), "#D2BEB6")
            for yy in (-16.4, -12.4):
                remplir(rect(7.5, yy, 1.1, 2.0), "#7E5E76")
            ligne(6.2, -18.0, 12.2, -18.0, "#FFFFFF", 0.6)
            remplir(
                trace(
                    (6.4, -18.0),
                    (6.2, -20.8, 8.4, -21.6),
                    (8.6, -22.6),
                    (7.4, -23.6, 9.0, -25.0),
                    (9.2, -27.6),
                    (9.4, -25.0),
                    (11.0, -23.6, 9.8, -22.6),
                    (10.0, -21.6),
                    (12.2, -20.8, 12.0, -18.0),
                ),
                degrade(6, 0, 12, 0, "#6E8E8A", "#2E4A56"),
            )
            # Nef et chœur
            remplir(
                rect(-11.0, -6.4, 19.0, 6.4),
                degrade(0, -6.4, 0, 0, "#FFFFFA", "#F2E2CE"),
            )
            remplir(rect(8.0, -5.4, 4.6, 5.4), "#E2CEC2")
            remplir(
                trace((7.6, -5.2), (8.4, -9.2), (11.6, -9.2), (13.0, -5.2)), "#A24E4E"
            )
            toit = trace((-11.8, -6.0), (-10.4, -14.2), (7.4, -14.2), (8.8, -6.0))
            remplir(toit, "#FFF2E2")
            with decoupe(toit):
                for i in range(9):  # tuiles en chevrons
                    for j in range(26):
                        xa, ya = -12.2 + 0.84 * j, -14.4 + 0.96 * i + 0.48 * (j % 2)
                        c = ("#A23A4E", "#FFF2E2", "#3E5EA2")[i % 3]
                        if c != "#FFF2E2":
                            remplir(
                                trace(
                                    (xa, ya),
                                    (xa + 0.42, ya + 0.42),
                                    (xa + 0.84, ya),
                                    (xa + 0.84, ya + 0.6),
                                    (xa + 0.42, ya + 1.02),
                                    (xa, ya + 0.6),
                                ),
                                c,
                            )
                for gx in (-5.6, 2.4):
                    remplir(
                        trace(
                            (gx - 2.7, -13.4),
                            (gx + 2.7, -13.4),
                            (gx + 2.7, -9.6),
                            (gx + 2.4, -7.6, gx, -6.8),
                            (gx - 2.4, -7.6, gx - 2.7, -9.6),
                        ),
                        "#FFFFFF",
                    )
                # Royaume triunitaire : damier, têtes de léopard, étoile
                g = trace(
                    (-8.0, -13.1),
                    (-3.2, -13.1),
                    (-3.2, -9.6),
                    (-3.4, -7.8, -5.6, -7.1),
                    (-7.8, -7.8, -8.0, -9.6),
                )
                with decoupe(g):
                    remplir(rect(-5.6, -13.1, 2.4, 3.2), "#3E8ED2")
                    remplir(rect(-8.2, -9.9, 5.2, 3.0), "#3E8ED2")
                    for i in range(4):
                        for j in range(5):
                            remplir(
                                rect(-8.0 + 0.6 * i, -13.1 + 0.64 * j, 0.6, 0.64),
                                "#EE2A3E" if (i + j) % 2 == 0 else "#FFFFFF",
                            )
                    for u, w in ((-4.9, -12.4), (-3.9, -12.4), (-4.4, -11.2)):
                        ovale(u, w, 0.36, 0.42, "#FFD23E")
                    remplir(rect(-8.2, -9.2, 5.2, 0.9), "#EE2A3E")
                # Zagreb : château blanc sur fond rouge
                d = trace(
                    (0.0, -13.1),
                    (4.8, -13.1),
                    (4.8, -9.6),
                    (4.6, -7.8, 2.4, -7.1),
                    (0.2, -7.8, 0.0, -9.6),
                )
                remplir(d, "#EE2A3E")
                remplir(rect(0.8, -10.4, 3.2, 1.6), "#FFFFFF")
                for u in (0.8, 2.0, 3.2):
                    remplir(rect(u, -11.8, 0.8, 1.6), "#FFFFFF")
                remplir(rect(2.1, -9.7, 0.6, 0.9), "#EE2A3E")
            ligne(-11.8, -6.0, 8.8, -6.0, "#C2A69E", 0.5)
            ligne(-10.4, -14.2, 7.4, -14.2, "#8E4A56", 0.5)
            # Portail gothique et fenêtres
            remplir(
                trace((-3.6, 0), (-3.6, -6.4), (-1.6, -9.4), (0.4, -6.4), (0.4, 0)),
                "#FFF6E2",
            )
            for u, l, h in ((-1.6, 1.2, 4.6), (-7.6, 0.7, 4.4), (4.6, 0.7, 4.4)):
                yb = 0 if u == -1.6 else -0.9
                remplir(
                    trace(
                        (u - l, yb),
                        (u - l, yb - 0.6 * h),
                        (u - 0.8 * l, yb - 0.86 * h, u, yb - h),
                        (u + 0.8 * l, yb - 0.86 * h, u + l, yb - 0.6 * h),
                        (u + l, yb),
                    ),
                    "#7E4E52" if l > 1 else "#6E7EA2",
                )

    # 1.4 -- Les lacs de Plitvice ----------------------------------------------

    def hauteur(rive, x):
        """Hauteur du barrage à l'abscisse x."""
        for (xa, ya), (xb, yb) in zip(rive, rive[1:]):
            if xa <= x <= xb:
                return ya + (yb - ya) * (x - xa) / max(0.01, xb - xa)
        return rive[0][1] if x < rive[0][0] else rive[-1][1]

    def chute(rive, x, l, pied, alea):
        """Rideau d'eau qui s'effiloche ; écume au pied."""
        n = max(2, int(l / 0.7))
        haut = [
            (x + l * (k / 6 - 0.5), hauteur(rive, x + l * (k / 6 - 0.5)) - 0.3)
            for k in range(7)
        ]
        y = haut[3][1]
        remplir(
            trace(*haut, (x + 0.6 * l, pied), (x - 0.6 * l, pied)),
            degrade(0, y, 0, pied, "#FFFFFF", "#D6F8F6", "#9EE6E8"),
        )
        for k in range(n):
            u = (k + 0.5) / n - 0.5
            xa = x + u * l
            plume(
                xa,
                hauteur(rive, xa) - 0.3,
                90 - 10 * u,
                (pied - y) * alea.uniform(0.65, 1.02),
                0.3,
                "#FFFFFF" if k % 2 else "#A6E6EE",
            )
        for k in range(n + 2):
            ovale(
                x + l * (1.4 * k / (n + 1) - 0.7),
                pied + alea.uniform(-0.5, 0.4),
                alea.uniform(0.6, 1.2),
                alea.uniform(0.4, 0.8),
                "#FFFFFF",
            )

    def terrasse(points, pied, graine, seche=(0, 0)):
        """Un lac émeraude retenu par un barrage moussu en lobes ; seche = partie sans cascade."""
        alea = random.Random(graine)
        rive = lisser(points, 8)
        x2, y2 = rive[-1]
        vert = ("#2E6E42", "#5EA246", "#C2DE5E")
        remplir(
            trace(*rive, (x2 + 2.0, pied + 1.4), (-3, pied + 1.4)),
            degrade(0, y2 - 2, 0, pied, "#8EA652", "#5E7E46", "#2E5E4A"),
        )
        for _ in range(int(x2 / 2.2)):
            x = alea.uniform(-1, x2 - 0.5)
            y = hauteur(rive, x)
            rocher(
                x,
                y + alea.uniform(0.3, 0.9) * (pied - y),
                alea.uniform(1.3, 2.6),
                alea.uniform(1.1, 2.0),
                "#EECE9A",
                "#A2824E",
                "#4E5E3E",
                alea,
            )
        for _ in range(int(x2 / 1.5)):
            x = alea.uniform(-1, x2 + 0.5)
            y = hauteur(rive, x)
            feuillu(
                x,
                y + alea.uniform(0.2, 0.95) * (pied - y),
                alea.uniform(1.0, 2.2),
                alea.uniform(0.8, 1.7),
                *vert,
                alea,
                0.8
            )
        # Lac, plus clair au fond, plus profond contre le barrage
        niveau = min(y for _, y in rive) - 3.0
        fond = [(x, niveau + 0.25 * math.sin(0.5 * x + graine)) for x, _ in rive[:-3]]
        lac_ = trace(*fond, (x2 + 0.6, y2 - 2.0), *rive[::-1])
        remplir(lac_, degrade(0, y2 - 6, 0, y2 + 0.4, "#9EF2DE", "#36CEC6", "#0E92A6"))
        with decoupe(lac_):
            for _ in range(nombre(int(x2 / 1.6))):
                x = alea.uniform(-1, x2 - 1)
                y = alea.uniform(niveau + 0.4, hauteur(rive, x) - 0.5)
                ligne(x, y, x + alea.uniform(0.8, 2.4), y, rgba("#FFFFFF", 170), 0.18)
        # Cascades de largeurs inégales, touffes entre elles
        x = alea.uniform(-1.4, 0)
        while x < x2 - 1.2:
            l = min(alea.choice((1.5, 2.2, 3.4, 4.6, 5.4)), x2 - 0.4 - x)
            c = x + l / 2
            if l > 1 and not seche[0] < c < seche[1]:
                chute(rive, c, l, pied - alea.choice((0, 0, 0.8)), alea)
            ecart = alea.uniform(1.0, 2.8)
            for q in range(int(ecart / 0.9) + 1):
                xb = x + l + 0.3 + 0.9 * q
                feuillu(
                    xb,
                    hauteur(rive, xb) + 0.4,
                    alea.uniform(0.7, 1.2),
                    alea.uniform(0.6, 1.0),
                    *vert,
                    alea,
                    0.8
                )
            x += l + ecart

    def berge(points, graine, tons=("#2E7E46", "#5EB24E", "#D2E65E")):
        """Buissons au bord de l'eau."""
        alea = random.Random(graine)
        for x, y, r_ in points:
            feuillu(x, y, r_, 0.72 * r_, *tons, alea, 0.8)

    def foret():
        """Versant boisé, touché d'or par l'automne."""
        alea = random.Random(21)
        remplir(
            trace(
                (-3, 24),
                (10, 22),
                (18, 29.6),
                (38, 30.4),
                (42, 35),
                (46, 48),
                (56, 62),
                (57, 76),
                (-3, 76),
            ),
            degrade(0, 22, 0, 74, "#5E9E52", "#2E7E4E", "#1E5E4A"),
        )
        for x, y, h in (
            (1.0, 33.0, 15.0),
            (5.4, 33.0, 12.6),
            (12.8, 33.0, 13.6),
            (17.0, 33.6, 9.0),
        ):  # sapins
            for k in range(4):
                t = k / 4
                l = 0.24 * h * (1 - 0.72 * t)
                remplir(
                    trace(
                        (x - l, y - h * t),
                        (x, y - h * (t + 0.42)),
                        (x + l, y - h * t),
                        (x, y - h * (t - 0.03)),
                    ),
                    mix("#1E5E4E", "#4E8E5A", t),
                )
        frondaison(
            [(9.0, 31.0, 3.4), (0.0, 33.4, 3.0)],
            ("#C2662E", "#E28E3E", "#FFC24E", "#FFE68E"),
            alea,
            0.9,
        )
        frondaison(
            [(17.4, 32.2, 2.6), (40.6, 35.4, 2.8), (41.6, 40.4, 3.0)],
            ("#2E6E46", "#5E9E46", "#A2C24E", "#E2E67E"),
            alea,
            0.9,
        )

    def lisieres():
        """Bosquets au bout de chaque terrasse, devant la mer."""
        alea = random.Random(22)
        vert, dore = ("#1E5E46", "#3E8E4A", "#8EBE4E", "#DEEA7E"), (
            "#B25E2E",
            "#E28E3E",
            "#FFC24E",
            "#FFE68E",
        )
        frondaison([(44.6, 45.4, 3.0), (47.0, 50.0, 3.4)], vert, alea, 0.9)
        frondaison([(50.4, 55.4, 3.2)], dore, alea, 0.9)
        frondaison(
            [(52.6, 60.4, 3.2), (55.6, 65.4, 3.6), (57.0, 71.0, 3.4)], vert, alea, 0.9
        )

    def rive_droite():
        """Crête boisée entre le lac et la mer."""
        alea = random.Random(23)
        crete = lisser([(54, 70), (62, 65.4), (74, 63.6), (88, 64.4), (104, 62.6)], 8)
        remplir(
            trace((54, 80), *crete, (104, 80)),
            degrade(0, 62, 0, 78, "#6EAE52", "#2E7E4E", "#1E5E4A"),
        )
        frondaison(
            [
                (61.6, 67.4, 3.0),
                (68.0, 66.4, 2.8),
                (100.0, 65.0, 3.4),
                (93.6, 66.4, 2.8),
            ],
            ("#1E5E46", "#3E8E4A", "#8EBE4E", "#DEEA7E"),
            alea,
            0.9,
        )
        for x, y, c in (
            (74, 70, 0),
            (79, 69, 1),
            (72, 73, 1),
            (64, 73, 0),
            (97, 72, 0),
            (92, 71.4, 1),
            (67.4, 71.6, 1),
        ):  # genêts et lavandes
            for _ in range(nombre(16)):
                u, w = x + alea.gauss(0, 1.5), y + alea.gauss(0, 0.9)
                ligne(u, w, u + alea.uniform(-0.3, 0.3), w - 1.3, "#3E8E4A", 0.2)
                ovale(
                    u,
                    w - 1.4,
                    0.42,
                    0.46,
                    alea.choice((("#FFE23E", "#FFC22E"), ("#A27EEE", "#D2A2F6"))[c]),
                )

    def lac():
        """Le dernier lac, turquoise et transparent."""
        remplir(
            trace(
                (-3, 74.0),
                (20, 74.6),
                (56, 74.0),
                (70, 75.4, 104, 74.4),
                (104, 95),
                (-3, 95),
            ),
            degrade(0, 74, 0, 93, "#8EF2DE", "#2ECAC6", "#1296AE", "#0E6E92"),
        )
        alea = random.Random(24)
        for x, y, q in ((6, 91.4, 2.4), (22, 92.0, 2.0), (39, 91.6, 2.6)):
            halo(x, y, 2.4 * q, 0.9 * q, "#0E4E72", 90)
        for k in range(3):  # truites
            x, y = 40.0 + 5.4 * k, 77.6 + 0.9 * (k % 2)
            remplir(
                trace(
                    (x - 2.0, y),
                    (x - 0.4, y - 1.0, x + 1.4, y),
                    (x + 2.6, y - 0.8),
                    (x + 2.6, y + 0.8),
                    (x + 1.4, y),
                    (x - 0.4, y + 0.9, x - 2.0, y),
                ),
                rgba("#0E5E7E", 130),
            )
        vagues(76, 93, ("#FFFFFF", "#C2FAF2", "#0E7E9E"), alea, 110)

    def passerelle():
        """Chemin de rondins sur l'eau, comme dans le parc."""
        alea = random.Random(25)
        for x, y in ((50, 90.6), (64, 89.6), (78, 88.8), (92, 88.0)):
            remplir(rect(x - 0.8, y, 1.6, 6), "#5E3E36")
        remplir(trace((44.6, 87.4), (104, 82.4), (104, 89.0), (43.0, 92.6)), "#6E4636")
        n = 34
        for k in range(n):
            x, x_ = 44.4 + 1.82 * k, 43.0 + 1.86 * k
            ya, yb = 87.2 - 0.084 * (x - 44.4), 92.0 - 0.06 * (x_ - 43.0)
            c = alea.choice(("#D2A272", "#C28E5E", "#E2B682", "#B27E52"))
            remplir(
                trace((x, ya), (x + 1.5, ya - 0.12), (x_ + 1.6, yb - 0.1), (x_, yb)), c
            )
            ligne(x + 0.3, ya + 0.5, x_ + 0.4, yb - 0.4, rgba("#FFE6BE", 130), 0.22)
        ligne(43.0, 92.3, 104, 88.6, "#8E5E42", 0.7)

    # 1.5 -- Les dalmatiens ----------------------------------------------------

    def taches(contour, zone, n, r1, r2, graine, evite=()):
        """Taches rondes, bien séparées, hors des cercles à éviter."""
        alea = random.Random(graine)
        x1, y1, x2, y2 = zone
        posees = []
        with decoupe(contour):
            for _ in range(40 * n):
                x, y, r = (
                    alea.uniform(x1, x2),
                    alea.uniform(y1, y2),
                    alea.uniform(r1, r2),
                )
                if (
                    len(posees) < n
                    and all(
                        math.hypot(x - a, y - b) > r + q + 0.4 for a, b, q in posees
                    )
                    and all(math.hypot(x - a, y - b) > r + q for a, b, q in evite)
                ):
                    posees.append((x, y, r))
                    ovale(x, y, r, 0.86 * r, "#2A2434")

    def oreille(s, c1, c2):
        remplir(
            trace(
                (2.6 * s, -4.0),
                (5.6 * s, -5.6, 6.6 * s, -1.8),
                (6.8 * s, 1.8, 5.0 * s, 2.6),
                (3.4 * s, 1.2, 3.4 * s, -1.6),
            ),
            degrade(2 * s, 0, 7 * s, 0, c1, c2),
        )

    def tete_chiot(humeur, graine, propre=False):
        """Bouille ronde ; propre = sans une tache. Origine au milieu du visage."""
        noir, blanc = "#2A2434", "#FFFFFF"
        for s in (-1, 1):
            oreille(s, *(("#FFFFFF", "#D2DCEC") if propre else (noir, "#4E465E")))
            if propre:
                trait(
                    trace(
                        (3.0 * s, -4.4),
                        (5.6 * s, -5.6, 6.6 * s, -1.8),
                        (6.8 * s, 1.8, 5.0 * s, 2.6),
                        ferme=False,
                    ),
                    "#9EB2CE",
                    0.3,
                )
        tete = trace(
            (-4.4, 0),
            (-4.6, -5.4, 0, -5.4),
            (4.6, -5.4, 4.4, 0),
            (3.8, 4.6, 0, 4.6),
            (-3.8, 4.6, -4.4, 0),
        )
        remplir(tete, degrade(-4, 0, 4, 0, "#E6ECF6", blanc, blanc))
        if not propre:
            taches(
                tete,
                (-4, -5, 4, 3),
                6,
                0.4,
                0.8,
                graine,
                ((-1.7, -0.7, 1.7), (1.7, -0.7, 1.7), (0, 1.4, 1.5), (0, 3.0, 1.6)),
            )
        for s in (-1, 1):
            x = 1.75 * s
            if humeur == "rire":
                courbe(x - 0.9, -0.4, x, -1.7, x + 0.9, -0.4, noir, 0.44)
            else:
                ovale(x, -0.7, 0.92, 1.15, noir)
                ovale(x + 0.28, -1.1, 0.36, 0.42, blanc)
                ovale(x - 0.3, -0.1, 0.18, 0.2, blanc)
            if humeur == "gene":
                ligne(x - 0.8 * s, -3.2, x + 0.7 * s, -2.6, noir, 0.36)
                ovale(2.9 * s, 1.3, 0.9, 0.56, "#FF9EAE")
        ovale(0, 1.1, 0.95, 0.66, noir)
        ovale(-0.3, 0.9, 0.28, 0.16, blanc)
        if humeur == "gene":
            courbe(-1.3, 2.9, -0.6, 2.2, 0, 2.8, noir, 0.36)
            courbe(0, 2.8, 0.7, 3.4, 1.4, 2.6, noir, 0.36)
        else:
            remplir(
                trace(
                    (-1.6, 2.0),
                    (0, 2.5, 1.6, 2.0),
                    (1.4, 4.0, 0, 4.0),
                    (-1.4, 4.0, -1.6, 2.0),
                ),
                "#D2264E",
            )
            ovale(0, 3.5, 0.8, 0.4, "#FF8E9E")

    def corps_chiot(graine, propre=False):
        """Assis de face ; origine aux pattes, hauteur 9."""
        blanc, ombre = "#FFFFFF", "#D6DEEE"
        membre(
            [(3.6, -1.0), (6.4, -1.6), (7.6, -4.2)],
            (0.9, 0.75, 0.45),
            ombre if propre else blanc,
        )
        corps = trace(
            (-4.0, 0), (-5.0, -4.6, -2.4, -9.0), (2.4, -9.0), (5.0, -4.6, 4.0, 0)
        )
        remplir(corps, degrade(-4.4, 0, 4.4, 0, ombre, blanc, blanc, "#E6ECF6"))
        if not propre:
            taches(corps, (-4, -8, 4, -1), 8, 0.5, 0.95, graine, ((0, -4.4, 2.4),))
        for s in (-1, 1):
            ovale(3.4 * s, -0.7, 2.0, 1.2, "#EEF2FA")
        for s in (-1, 1):
            membre([(1.3 * s, -6.0), (1.4 * s, -0.8)], (1.15, 1.1), blanc)
            courbe(
                2.4 * s, -5.6, 2.6 * s, -3.0, 2.5 * s, -0.6, rgba("#9EB2CE", 150), 0.26
            )
            ovale(1.4 * s, -0.4, 1.3, 0.85, blanc)
            for d in (-0.4, 0.4):
                ligne(1.4 * s + d, -0.5, 1.4 * s + d, 0.2, "#B2BED6", 0.22)

    def chiot_lave():
        """Tout blanc et bien gêné, ruisselant sur sa pierre."""
        alea = random.Random(6)
        halo(0, 1.0, 9, 2.2, "#0E4E72", 170)
        rocher(-0.4, 2.0, 8.4, 2.8, "#C2CE8E", "#7E8E5E", "#3E5E4E", alea)
        feuillu(-5.6, 1.6, 2.0, 1.0, "#2E7E46", "#6EB24E", "#D2E65E", alea, 0.8)
        corps_chiot(1, True)
        remplir(
            trace(
                (-2.4, -8.6),
                (0, -7.4),
                (2.4, -8.6),
                (2.4, -6.2),
                (0, -7.0),
                (-2.4, -6.2),
            ),
            "#E2304A",
        )
        ovale(0, -7.4, 0.8, 0.8, "#FF6E76")
        with repere(0, -12.4, 1.0, -7):
            tete_chiot("gene", 1, True)
        for x, y in (
            (-7.4, -9.4),
            (-6.2, -5.0),
            (7.6, -10.6),
            (6.6, -7.2),
            (-7.0, -14.4),
            (4.4, -18.6),
            (-3.6, -19.0),
        ):
            remplir(
                trace(
                    (x, y - 1.1),
                    (x + 0.8, y + 0.3, x, y + 0.5),
                    (x - 0.8, y + 0.3, x, y - 1.1),
                ),
                "#E2FCFF",
            )

    def chiot_pecheur():
        """Hilare, il repêche les taches à l'épuisette."""
        halo(0, 0.4, 8, 1.4, "#4E2E2E", 170)
        corps_chiot(8)
        remplir(
            trace(
                (-2.4, -8.8),
                (0, -7.6),
                (2.4, -8.8),
                (2.4, -6.4),
                (0, -7.2),
                (-2.4, -6.4),
            ),
            "#E2304A",
        )
        with repere(0.4, -12.6, 1.0, 6):
            tete_chiot("rire", 5)

    def epuisette():
        """Manche tenu à deux pattes, filet plein de taches."""
        ligne(3.4, -6.0, -13.4, -7.6, "#8E5A3A", 0.9)
        ligne(3.4, -6.2, -13.4, -7.8, "#E2B27E", 0.34)
        poche = trace(
            (-20.4, -8.0), (-20.4, -2.0, -16.6, -1.8), (-12.6, -2.0, -13.0, -7.6)
        )
        remplir(poche, rgba("#FFFFFF", 90))
        for x, y, q in ((-17.8, -3.4, 1.1), (-15.4, -3.8, 0.95), (-16.6, -5.2, 0.85)):
            ovale(x, y, q, 0.85 * q, "#2A2434")
        with decoupe(poche):
            for k in range(12):
                ligne(-22 + 1.2 * k, -9, -19 + 1.2 * k, -1, rgba("#FFFFFF", 210), 0.2)
                ligne(-19 + 1.2 * k, -9, -22 + 1.2 * k, -1, rgba("#FFFFFF", 210), 0.2)
        cercle = QPainterPath()
        cercle.addEllipse(QPointF(-16.7, -7.8), 3.8, 1.1)
        trait(cercle, "#E2304A", 0.6)
        membre([(-2.0, -6.6), (-4.4, -5.6), (-5.0, -6.8)], (1.1, 1.0, 1.0), "#FFFFFF")
        membre([(2.0, -6.6), (3.2, -5.0), (1.8, -6.2)], (1.1, 1.0, 1.0), "#FFFFFF")

    def taches_flottantes():
        """Les taches perdues qui filent au gré du courant."""
        alea = random.Random(17)
        for x, y, q in (
            (38.6, 80.6, 1.3),
            (42.4, 84.0, 1.0),
            (36.8, 86.0, 1.4),
            (17.4, 81.4, 1.2),
            (41.0, 88.4, 1.1),
            (31.0, 90.2, 1.3),
            (19.6, 89.6, 1.0),
        ):
            for k in range(3):
                courbe(
                    x - (2.6 - 0.4 * k) * q,
                    y + (0.7 + 0.5 * k) * q,
                    x,
                    y + (1.2 + 0.5 * k) * q,
                    x + (2.6 - 0.4 * k) * q,
                    y + (0.7 + 0.5 * k) * q,
                    rgba("#FFFFFF", 200 - 50 * k),
                    0.22,
                )
            for _ in range(4):
                ovale(
                    x + alea.uniform(-0.5, 0.5) * q,
                    y + alea.uniform(-0.14, 0.14) * q,
                    alea.uniform(0.7, 1.1) * q,
                    alea.uniform(0.44, 0.6) * q,
                    "#2A2434",
                )
            ovale(x - 0.4 * q, y - 0.24 * q, 0.4 * q, 0.13 * q, rgba("#FFFFFF", 150))

    def canard(x, y, e):
        """Canard blanc ravi de ses nouvelles taches."""
        with repere(x, y, e):
            halo(0, 1.4, 8.0, 1.6, "#0E4E72", 160)
            corps = trace(
                (-7.4, -3.4),
                (-5.4, -1.8, -3.0, -3.0),
                (0, -4.4, 2.6, -3.0),
                (5.6, -1.6, 4.6, 0.6),
                (3.0, 2.2, 0, 2.0),
                (-5.6, 2.2, -6.6, -0.8),
            )
            remplir(corps, degrade(0, -4, 0, 2, "#FFFFFF", "#D6E2F2"))
            taches(corps, (-6, -3.4, 4, 1.4), 6, 0.6, 0.95, 4)
            plume(-3.4, -1.0, 168, 4.6, 1.3, "#F2F6FC")
            membre([(3.0, -1.6), (3.4, -5.0), (4.0, -7.4)], (1.5, 1.2, 1.4), "#FFFFFF")
            ovale(4.2, -8.0, 2.3, 2.1, "#FFFFFF")
            ovale(3.2, -4.6, 0.62, 0.66, "#2A2434")
            ovale(3.0, -9.0, 0.62, 0.5, "#2A2434")
            remplir(
                trace((6.0, -8.8), (7.6, -8.4, 9.0, -8.6), (9.0, -7.0, 6.0, -6.8)),
                "#FFA22E",
            )
            courbe(6.0, -7.7, 7.4, -7.0, 8.8, -8.2, "#C2662E", 0.24)
            courbe(4.0, -8.3, 4.8, -9.3, 5.6, -8.3, "#2A2434", 0.36)
            for u in (-6.0, 0.0, 5.0):
                courbe(u - 2.0, 1.7, u, 2.5, u + 2.0, 1.7, "#FFFFFF", 0.34)

    def dalmatien():
        """Le père, cravate au cou, la mâchoire décrochée. Origine aux pattes, hauteur 40."""
        blanc, ombre, noir = "#FFFFFF", "#CED6EA", "#2A2434"
        halo(-1, 0.4, 15, 2.4, "#5E6E8E", 170)
        membre([(-8.0, -2.0), (-14.0, -1.6), (-17.6, -6.0)], (1.7, 1.3, 0.7), ombre)
        corps = trace(
            (-10.6, -0.4),
            (-14.4, -8.0, -9.0, -14.4),
            (-6.0, -18.0, -5.4, -26.0),
            (4.4, -26.6),
            (8.0, -18.0, 7.0, -8.0),
            (6.6, -0.4),
        )
        remplir(corps, degrade(-12, 0, 8, 0, ombre, blanc, blanc, "#E6ECF6"))
        taches(corps, (-13, -24, 8, -1), 17, 0.8, 1.8, 4)
        # Patte arrière, pattes avant
        cuisse = trace(
            (-11.4, -0.4),
            (-13.6, -9.0, -6.4, -10.4),
            (0.6, -10.0, -0.6, -2.6),
            (-1.0, -0.4),
        )
        remplir(cuisse, degrade(-12, 0, 0, 0, "#DEE4F2", blanc))
        trait(
            trace((-6.4, -10.4), (0.6, -10.0, -0.6, -2.6), ferme=False),
            rgba("#8E9ABE", 170),
            0.4,
        )
        taches(cuisse, (-12, -10, 0, -2), 5, 0.8, 1.5, 6)
        ovale(-1.6, -0.6, 3.4, 1.5, blanc)
        patte = [(4.6, -15.0), (5.0, -8.0), (5.2, -1.6)]
        membre(patte, (2.6, 2.0, 1.8), blanc)
        ovale(6.0, -0.7, 2.6, 1.5, blanc)
        for x in (5.4, 6.8):
            ligne(x, -0.8, x, 0.4, ombre, 0.34)
        for x, y in ((4.2, -10.6), (5.8, -6.4), (4.2, -4.4)):
            ovale(x, y, 0.9, 0.8, noir)
        # Cravate
        pan = trace(
            (-0.8, -24.0), (1.4, -24.0), (3.0, -13.0), (0.6, -9.6), (-1.8, -13.0)
        )
        remplir(pan, degrade(-2, 0, 3, 0, "#FF4E56", "#C2163A"))
        with decoupe(pan):
            for k in range(5):
                ligne(-4, -21.4 + 3.2 * k, 4, -23.4 + 3.2 * k, "#FFFFFF", 0.6)
        # Tête : oreilles noires, crâne blanc, museau large
        for s in (-1, 1):
            remplir(
                trace(
                    (3.6 * s, -38.6),
                    (8.6 * s, -39.4, 9.2 * s, -33.0),
                    (9.2 * s, -27.4, 6.8 * s, -26.6),
                    (4.8 * s, -28.4, 4.8 * s, -33.0),
                ),
                degrade(4 * s, 0, 9 * s, 0, noir, "#4E465E"),
            )
        tete = trace(
            (-5.8, -34.0),
            (-6.0, -40.4, 0, -40.4),
            (6.0, -40.4, 5.8, -34.0),
            (5.4, -30.6, 4.6, -28.6),
            (3.4, -25.4, 0, -25.4),
            (-3.4, -25.4, -4.6, -28.6),
            (-5.4, -30.6, -5.8, -34.0),
        )
        remplir(tete, degrade(-6, 0, 6, 0, "#DEE4F2", blanc, blanc, "#E6ECF6"))
        taches(
            tete,
            (-5.6, -40, 5.6, -27),
            9,
            0.5,
            1.1,
            12,
            ((-2.5, -35.4, 4.0), (2.5, -35.4, 4.0), (0, -30.4, 2.8), (0, -27.4, 3.4)),
        )
        ovale(0, -31.0, 1.9, 1.3, noir)
        ovale(-0.6, -31.5, 0.6, 0.3, "#FFFFFF")
        ovale(0, -27.3, 2.1, 1.9, noir)
        ovale(0, -27.2, 1.75, 1.55, "#8E1E3E")
        ovale(0, -26.3, 1.3, 0.66, "#FF7E8E")
        for s in (-1, 1):  # yeux écarquillés vers le chiot tout blanc
            x = 2.6 * s
            ovale(x, -34.4, 2.0, 2.4, "#B2BEDA")
            ovale(x, -34.3, 1.8, 2.15, "#FFFFFF")
            ovale(x - 0.5, -34.0, 1.0, 1.25, noir)
            ovale(x - 0.8, -34.5, 0.34, 0.4, "#FFFFFF")
            courbe(x - 1.3, -38.2, x, -39.4, x + 1.3, -38.2, noir, 0.5)
        # Nœud, puis patte qui l'ajuste
        remplir(
            trace((-2.2, -25.8), (2.6, -25.8), (1.7, -22.4), (-1.2, -22.4)), "#F2304A"
        )
        membre(
            [(-4.4, -20.0), (-6.4, -15.6), (-1.8, -20.0)], (2.2, 1.9, 1.7), "#F2F5FC"
        )
        ovale(-1.0, -21.4, 2.1, 1.8, blanc)
        for x, y in ((-6.0, -17.2), (-3.4, -17.6)):
            ovale(x, y, 0.8, 0.7, noir)
        for d in (-0.6, 0.6):
            ligne(-0.6 + d, -22.6, -0.4 + d, -21.4, ombre, 0.3)

    # 1.6 -- Frise et drapeau --------------------------------------------------

    def frise():
        """Licitars : cœurs rouges glacés de blanc, fleurettes et petit miroir."""
        painter.fillRect(
            QRectF(-1, 92.9, 102, 8), degrade(0, 93, 0, 100, "#FFFBF2", "#F2DEC2")
        )
        for k in range(-1, 11):
            x = 10 * k + 5
            with repere(x, 96.6):
                for q, c in ((1.0, "#C2122E"), (0.8, "#EE2A42")):
                    remplir(
                        trace(
                            (0, 3.1 * q),
                            (-5.4 * q, -0.6 * q, -3.0 * q, -2.8 * q),
                            (-1.2 * q, -3.8 * q, 0, -1.4 * q),
                            (1.2 * q, -3.8 * q, 3.0 * q, -2.8 * q),
                            (5.4 * q, -0.6 * q, 0, 3.1 * q),
                        ),
                        c,
                    )
                for i in range(14):  # perles de glaçage
                    t = 2 * math.pi * i / 14
                    ovale(
                        3.0 * math.sin(t) ** 3 * 1.02,
                        -(
                            2.5 * math.cos(t)
                            - 0.9 * math.cos(2 * t)
                            - 0.4 * math.cos(3 * t)
                        )
                        * 1.0
                        - 0.3,
                        0.3,
                        0.3,
                        "#FFFFFF",
                    )
                for i in range(5):
                    a = math.radians(72 * i - 90)
                    ovale(
                        0.8 * math.cos(a),
                        -0.5 + 0.8 * math.sin(a),
                        0.46,
                        0.46,
                        "#FFFFFF",
                    )
                ovale(0, -0.5, 0.4, 0.4, "#FFD23E")
            with repere(x + 5, 96.7):
                for a in (0, 90, 180, 270):
                    plume(0, 0, a + 45, 2.0, 0.55, "#3E8E4E")
                ovale(0, 0, 0.7, 0.7, "#2E56B2")
        ligne(-1, 92.9, 101, 92.9, "#C2122E", 0.7)

    def drapeau():
        """Rouge, blanc, bleu ; damier surmonté de sa couronne de cinq blasons."""
        h = 11.2
        l = 2 * h
        with cadre_drapeau(l, h):
            for k, c in enumerate(("#FF0000", "#FFFFFF", "#171796")):
                remplir(rect(-1, k * h / 3, l + 2, h / 3 + 0.02), c)
            x, y, u = l / 2, 0.33 * h, 0.077 * h
            ecu = trace(
                (x - 2.55 * u, y),
                (x + 2.55 * u, y),
                (x + 2.55 * u, y + 3.3 * u),
                (x + 2.4 * u, y + 5.4 * u, x, y + 5.6 * u),
                (x - 2.4 * u, y + 5.4 * u, x - 2.55 * u, y + 3.3 * u),
            )
            trait(ecu, "#FF0000", 0.24)
            remplir(ecu, "#FFFFFF")
            with decoupe(ecu):
                for i in range(5):
                    for j in range(6):
                        if (i + j) % 2 == 0:
                            remplir(
                                rect(
                                    x + (i - 2.5) * 1.02 * u,
                                    y + 1.1 * j * u,
                                    1.02 * u,
                                    1.1 * u,
                                ),
                                "#FF0000",
                            )
            for k, (c, m) in enumerate(
                (
                    ("#2EA2DE", "#FFD23E"),
                    ("#171796", "#FF0000"),
                    ("#2EA2DE", "#FFD23E"),
                    ("#171796", "#FFD23E"),
                    ("#2EA2DE", "#FF0000"),
                )
            ):
                with repere(
                    x + (k - 2) * 1.22 * u,
                    y - 0.2 * u + 0.12 * u * (k - 2) ** 2,
                    1,
                    9 * (k - 2),
                ):
                    remplir(
                        trace(
                            (-0.62 * u, 0),
                            (-0.7 * u, -1.5 * u),
                            (0, -2.1 * u),
                            (0.7 * u, -1.5 * u),
                            (0.62 * u, 0),
                        ),
                        "#FFFFFF",
                    )
                    remplir(
                        trace(
                            (-0.52 * u, -0.1 * u),
                            (-0.58 * u, -1.4 * u),
                            (0, -1.9 * u),
                            (0.58 * u, -1.4 * u),
                            (0.52 * u, -0.1 * u),
                        ),
                        c,
                    )
                    ovale(0, -0.9 * u, 0.3 * u, 0.3 * u, m)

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
        cap_de_pula()
        with repere(63.4, 21.4, 0.22):
            arene()
            cravate()
        dubrovnik()
        galere(49.4, 42.6, 0.8)
        foret()
        saint_marc(27.0, 32.4, 0.92)
        terrasse(
            [
                (-3, 38.6),
                (5, 40.0),
                (12, 38.4),
                (20, 40.6),
                (28, 38.8),
                (35, 40.8),
                (39.6, 39.2),
            ],
            48.6,
            31,
        )
        berge(
            (
                (0.6, 35.0, 1.8),
                (4.0, 34.6, 1.5),
                (13.0, 35.2, 1.6),
                (37.0, 35.0, 2.0),
                (39.6, 37.0, 1.9),
            ),
            5,
        )
        terrasse(
            [
                (-3, 51.4),
                (7, 53.4),
                (15, 51.0),
                (25, 53.8),
                (34, 51.6),
                (42, 54.0),
                (47.0, 52.0),
            ],
            62.0,
            32,
        )
        berge(
            ((0.0, 47.6, 1.8), (17.0, 48.4, 1.7), (19.6, 48.8, 1.3), (44.0, 48.8, 1.9)),
            6,
        )
        terrasse(
            [
                (-3, 64.8),
                (6, 67.0),
                (16, 64.6),
                (27, 67.4),
                (38, 65.0),
                (48, 67.4),
                (55.0, 65.0),
            ],
            75.4,
            33,
            (18.5, 37.5),
        )
        berge(
            ((8.6, 61.8, 1.7), (30.0, 62.0, 1.9), (33.0, 62.4, 1.4), (51.0, 62.2, 2.0)),
            7,
        )
        rive_droite()
        lisieres()
        lac()
        halo(8.0, 75.6, 13.0, 1.6, "#FFFFFF", 230)
        halo(46.4, 75.6, 10.0, 1.6, "#FFFFFF", 230)
        berge(
            (
                (20.6, 75.4, 2.2),
                (24.4, 75.8, 1.8),
                (28.6, 75.4, 2.4),
                (33.0, 75.8, 2.0),
                (36.4, 75.6, 1.6),
            ),
            8,
        )
        berge(
            (
                (58.0, 74.6, 2.2),
                (62.0, 75.2, 1.8),
                (66.0, 75.0, 2.2),
                (71.0, 75.6, 1.7),
                (76.0, 75.2, 2.2),
                (81.0, 75.4, 1.8),
                (98.0, 74.8, 2.4),
                (102.0, 75.2, 2.0),
            ),
            9,
        )
        taches_flottantes()
        with repere(27.6, 84.0, 1.16):
            chiot_lave()
        canard(8.4, 88.0, 0.86)
        passerelle()
        with repere(88.6, 88.4, 0.8):
            dalmatien()
        with repere(65.0, 90.0, 1.16):
            chiot_pecheur()
            epuisette()
        assombrir_bords("#1E3E6E", 40)
        frise()
        drapeau()
    finally:
        painter.restore()
