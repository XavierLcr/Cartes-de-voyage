################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.024 – Biélorussie                                                        #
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


def draw_belarus_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    Au pays de la pomme de terre, une grand-mère a commandé « quelques patates » pour râper ses
    draniki, les galettes nationales. Elles arrivent en BelAZ 75710, le plus gros camion-benne du
    monde, construit sur place : 450 tonnes d'un coup ! Au volant, le bison d'Europe de la forêt de
    Biélovèje, couronné de fleurs de lin ; sur le toit, une cigogne a eu le temps de faire son nid.
    Derrière : le château de Mir, ses tours de brique et son étang, puis un champ de lin bleu.
    Frise : l'ornement brodé du drapeau, un soleil levant dessiné en 1917 par la tisserande Matrona
    Markevitch.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (47.0, 8.6)

    ORNEMENT = (
        "0C8 1C1 1C3 3C3 7F2 67A E78 C38 C3C 81C 80E 00E 00F 807 907 "
        "907 B83 383 7C3 7C7 F87 F8F FFF FFF 7FF 7FF 3FE 3FE 1FC 1FC "
        "8F8 8F8 8F0 064 324 78E 78E FDB EDB EDB 78E 78E 304 324 070 "
        "870 8F8 8F8 BDE 3DE 78E 78E F27 F27 F27 78E 78E 3DE 3DE 8F8 "
        "8F8 870 070"
    )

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

    # 1.2 -- Le matin sur l'étang ----------------------------------------------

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
            QRectF(0, 0, 100, 60),
            degrade(0, 0, 0, 52, "#5EAEEA", "#A6DAF6", "#FFF2DA", "#FFDCB2"),
        )
        halo(47, 8.6, 34, 26, "#FFFFFF", 210)
        ovale(47, 8.6, 3.8, 3.8, "#FFFBDA")
        alea = random.Random(6)
        for x, y, l, h in (
            (36.0, 15.6, 8.0, 2.6),
            (62.0, 20.0, 12.0, 3.8),
            (5.0, 24.0, 8.0, 2.6),
            (69.0, 7.0, 10.0, 3.0),
        ):
            nuage(x, y, l, h, "#FFFFFF", "#FFF2E2", "#A6C6EA", alea, 18)

    def tour_mir(x, y, l, h, etages, blanche):
        """Tour carrée puis octogonale : briques, niches blanches, toit de tuiles en pointe."""
        brique, clair, ombre = "#C2543E", "#F2EADE", "#8E3A3A"
        corps, niche = (clair, "#C2B2AE") if blanche else (brique, clair)
        bas = 0.42 * h
        remplir(
            rect(x - l, y - bas, 2 * l, bas),
            degrade(x - l, 0, x + l, 0, mix(brique, "#FFFFFF", 0.12), brique, ombre),
        )
        for k in range(3):
            a = x - 0.66 * l + 0.56 * l * k
            remplir(
                trace(
                    (a, y - 0.12 * h),
                    (a, y - 0.28 * h),
                    (a + 0.12 * l, y - 0.33 * h, a + 0.24 * l, y - 0.28 * h),
                    (a + 0.24 * l, y - 0.12 * h),
                ),
                clair,
            )
        remplir(
            rect(x - 0.86 * l, y - h, 1.72 * l, h - bas),
            degrade(
                x - l,
                0,
                x + l,
                0,
                mix(corps, "#FFFFFF", 0.2),
                corps,
                mix(corps, "#5E3A52", 0.35),
            ),
        )
        for j in range(etages):
            yy = y - bas - (j + 0.24) * (h - bas) / etages
            ht = 0.56 * (h - bas) / etages
            for k in range(3):
                a = x - 0.62 * l + 0.5 * l * k
                remplir(
                    trace(
                        (a, yy),
                        (a, yy - 0.7 * ht),
                        (a + 0.12 * l, yy - ht, a + 0.26 * l, yy - 0.7 * ht),
                        (a + 0.26 * l, yy),
                    ),
                    niche if k != 1 else "#4E4662",
                )
            ligne(
                x - 0.92 * l,
                yy + 0.1 * ht,
                x + 0.92 * l,
                yy + 0.1 * ht,
                clair if not blanche else brique,
                0.12 * l,
            )
        ligne(x - 1.0 * l, y - bas, x + 1.0 * l, y - bas, clair, 0.16 * l)
        ligne(x - 1.0 * l, y - h, x + 1.0 * l, y - h, clair, 0.2 * l)
        remplir(
            trace(
                (x - 1.06 * l, y - h),
                (x - 0.5 * l, y - h - 0.9 * l, x, y - h - 2.5 * l),
                (x + 0.5 * l, y - h - 0.9 * l, x + 1.06 * l, y - h),
            ),
            degrade(x - l, 0, x + l, 0, "#FF9A6A", "#E2624A", "#A23E42"),
        )
        ligne(x, y - h - 2.3 * l, x, y - h - 3.4 * l, "#8E6E3E", 0.2)
        remplir(
            trace(
                (x, y - h - 3.4 * l),
                (x + 0.6 * l, y - h - 3.1 * l),
                (x, y - h - 2.9 * l),
            ),
            "#FFC23E",
        )

    def aile_mir(x1, x2, y, h, t):
        """Corps de logis blanc à grand toit de tuiles."""
        remplir(
            rect(x1, y - h, x2 - x1, h), degrade(0, y - h, 0, y, "#FFFBF2", "#E2D6D2")
        )
        n = max(2, int((x2 - x1) / 1.9))
        for k in range(n):
            for j in range(2):
                remplir(
                    rect(
                        x1 + (x2 - x1) * (k + 0.32) / n,
                        y - h + 0.7 + 0.46 * h * j,
                        0.7,
                        0.26 * h,
                    ),
                    "#7E6A82",
                )
        remplir(
            trace(
                (x1, y - h), (x1 + 0.5, y - h - t), (x2 - 0.5, y - h - t), (x2, y - h)
            ),
            degrade(0, y - h - t, 0, y - h, "#FF9262", "#C2503E"),
        )

    def chateau():
        """Le château de Mir ; origine au ras de l'eau, large de 46."""
        aile_mir(6.0, 17.0, 0, 7.0, 3.4)
        aile_mir(20.0, 33.0, 0, 8.0, 4.0)
        remplir(rect(33.0, -4.6, 12, 4.6), degrade(0, -4.6, 0, 0, "#D26E4E", "#8E3E3E"))
        for k in range(9):
            remplir(rect(33.6 + 1.24 * k, -5.4, 0.8, 1.0), "#D26E4E")
        tour_mir(3.6, 0, 2.5, 10.4, 1, False)
        tour_mir(18.0, 0, 3.4, 17.0, 3, True)
        tour_mir(33.0, 0, 3.0, 17.6, 3, False)
        tour_mir(44.0, 0, 2.6, 12.4, 2, False)

    def etang():
        """Le château se reflète dans l'étang."""
        alea = random.Random(9)
        remplir(
            trace((-3, 47.4), (30, 46.6, 60, 47.4), (104, 46.4), (104, 52), (-3, 52)),
            degrade(0, 46, 0, 52, "#8EC662", "#4E9E5A"),
        )
        for x, y, q in (
            (50.6, 46.4, 2.6),
            (55.4, 46.8, 3.2),
            (60.6, 46.6, 2.6),
            (-0.6, 46.8, 2.6),
            (66.0, 47.0, 2.6),
            (72.0, 46.6, 3.0),
            (78.0, 47.0, 2.6),
        ):
            frondaison(
                [(x, y - 1.0, q)],
                ("#2E7E52", "#4EA656", "#9ED26A", "#E6F29A"),
                alea,
                0.9,
            )
        with repere(1.4, 48.6):
            chateau()
        eau = trace((-3, 48.8), (30, 48.2, 62, 48.8), (104, 48.6), (104, 60), (-3, 60))
        remplir(eau, degrade(0, 48, 0, 60, "#BEE2F2", "#5EAED6"))
        with decoupe(eau):
            painter.save()
            painter.translate(1.4, 49.0)
            painter.scale(1, -0.52)
            chateau()
            painter.restore()
            remplir(
                eau, degrade(0, 48, 0, 60, rgba("#BEE6F6", 120), rgba("#5EB2DA", 190))
            )
            for _ in range(nombre(60)):
                x, y = alea.uniform(-1, 80), alea.uniform(49.2, 58.4)
                ligne(x, y, x + alea.uniform(1.0, 4.0), y, rgba("#FFFFFF", 150), 0.2)

    def champs():
        """Lin en fleur, puis chemin de terre."""
        alea = random.Random(11)
        lin = trace((-3, 57.6), (24, 56.2, 50, 57.4), (104, 56.0), (104, 72), (-3, 72))
        remplir(lin, degrade(0, 56, 0, 70, "#7E9EEA", "#4E72D2", "#5E9E6E"))
        lots = [QPainterPath() for _ in range(3)]
        for _ in range(nombre(420)):
            p = alea.random()
            x, y = alea.uniform(-2, 102), 57.2 + 11 * p
            l = 0.2 + 0.5 * p
            lot = alea.choice(lots)
            lot.moveTo(x, y)
            lot.lineTo(x + l, y + 0.1)
        for lot, c in zip(lots, ("#C2D6FF", "#8EB2FF", "#3E8E5E")):
            trait(lot, c, 0.42)
        remplir(
            trace((-3, 66.0), (30, 64.4, 60, 66.0), (104, 64.6), (104, 95), (-3, 95)),
            degrade(0, 65, 0, 93, "#E2BE7E", "#C2925E", "#8E5E46"),
        )
        for _ in range(nombre(130)):
            x, y = alea.uniform(-1, 100), alea.uniform(67, 92)
            ovale(
                x,
                y,
                alea.uniform(0.3, 1.0),
                alea.uniform(0.12, 0.3),
                rgba(alea.choice(("#FFE6B2", "#8E5E46")), 150),
            )
        herbes(150, (-1, 65.6, 101, 68), 2.4, ("#4E9E5A", "#8EC662", "#C2DE7E"), alea)

    # 1.3 -- Le camion ---------------------------------------------------------

    def roue(x, y, r):
        """Pneu plus haut qu'une maison."""
        halo(x, y + 0.98 * r, 1.3 * r, 0.2 * r, "#4E2E2E", 190)
        n = 26
        crampons = QPainterPath()
        crampons.setFillRule(Qt.FillRule.WindingFill)
        for k in range(n):
            b = 2 * math.pi * k / n
            crampons.addPath(
                trace(
                    *[
                        (x + q * math.cos(b + d), y + q * math.sin(b + d))
                        for q, d in (
                            (0.9 * r, -0.07),
                            (1.04 * r, -0.05),
                            (1.04 * r, 0.05),
                            (0.9 * r, 0.07),
                        )
                    ]
                )
            )
        crampons.addEllipse(QPointF(x, y), 0.99 * r, 0.99 * r)
        remplir(
            crampons,
            degrade(x - r, y - r, x + r, y + r, "#6E6A82", "#3E3A52", "#22203A"),
        )
        ovale(x, y, 0.82 * r, 0.82 * r, "#4E4A66")
        ovale(x, y, 0.6 * r, 0.6 * r, "#2E2A42")
        ovale(
            x,
            y,
            0.54 * r,
            0.54 * r,
            radial(x - 0.2 * r, y - 0.2 * r, 0.9 * r, "#FFE68E", "#FFBE2E", "#D2861E"),
        )
        ovale(x, y, 0.3 * r, 0.3 * r, "#B26E1E")
        ovale(x, y, 0.24 * r, 0.24 * r, "#FFD24E")
        for k in range(10):
            a = 2 * math.pi * k / 10
            ovale(
                x + 0.42 * r * math.cos(a),
                y + 0.42 * r * math.sin(a),
                0.05 * r,
                0.05 * r,
                "#8E5A1E",
            )

    def patate(x, y, rx, angle, c, simple=False):
        """Pomme de terre dodue ; quelques germes en creux."""
        with repere(x, y, 1, angle):
            ovale(0, 0.12 * rx, rx, 0.74 * rx, mix(c, "#5E2E2E", 0.42))
            ovale(0, 0, 0.97 * rx, 0.7 * rx, c)
            if simple:
                return
            ovale(-0.24 * rx, -0.24 * rx, 0.5 * rx, 0.26 * rx, rgba("#FFF2D2", 130))
            for u, w in ((0.62, 0.12), (0.12, 0.42), (-0.62, 0.2)):
                ovale(u * rx, w * rx, 0.075 * rx, 0.05 * rx, "#9E6A46")

    def benne():
        """Benne levée, pleine à ras bord ; origine à la charnière, longue de 46."""
        alea = random.Random(14)
        tons = ("#E2AE6E", "#D29A5E", "#F2C688", "#C28E52")
        for rang in range(3):
            for k in range(13):
                t = k / 12
                patate(
                    6.0 + 38.0 * t + alea.uniform(-0.8, 0.8),
                    -11.0
                    - 2.4 * math.sin(math.pi * t) * (3 - rang) * 0.62
                    - 1.0 * t
                    + 1.7 * rang,
                    alea.uniform(1.7, 2.3),
                    alea.uniform(-40, 40),
                    alea.choice(tons),
                )
        caisse = trace(
            (-6.4, -4.4),
            (0, 0.6),
            (37.0, 0.6),
            (47.0, -15.0),
            (43.4, -14.2),
            (7.0, -11.4),
            (1.0, -11.0),
        )
        remplir(caisse, degrade(0, -14, 0, 1, "#FFDE5E", "#FFC22E", "#E29A1E"))
        for u in (4.0, 11.0, 18.0, 25.0, 32.0):  # nervures
            remplir(
                trace(
                    (u, 0.6),
                    (u + 1.6, 0.6),
                    (u + 3.0, -11.6 - 0.06 * u),
                    (u + 1.4, -11.5 - 0.06 * u),
                ),
                "#D28A1E",
            )
            ligne(u + 0.2, 0.2, u + 1.6, -11.3 - 0.06 * u, "#FFF2A2", 0.3)
        trait(
            trace(
                (1.0, -11.0), (7.0, -11.4), (43.4, -14.2), (47.0, -15.0), ferme=False
            ),
            "#FFF2A2",
            0.9,
        )
        ligne(0, 0.7, 37, 0.7, "#A2621E", 0.8)

    def camion():
        """BelAZ jaune, vu de côté, nez à droite."""
        # Vérin, châssis
        membre([(70.0, 66.0), (74.4, 47.0)], (1.5, 1.2), "#8E9ABA")
        membre([(72.2, 58.0), (74.4, 47.0)], (0.8, 0.8), "#F2F6FF")
        remplir(
            trace(
                (47.6, 61.6),
                (76.0, 61.6),
                (78.0, 56.6),
                (99.0, 56.6),
                (99.6, 74.6),
                (47.6, 70.6),
            ),
            degrade(0, 57, 0, 74, "#5E6E9E", "#2E3A62"),
        )
        # Avant : calandre, phares, escalier
        remplir(
            trace(
                (79.6, 57.0),
                (99.4, 57.0),
                (100.4, 76.0),
                (96.4, 76.0),
                (94.0, 66.0),
                (82.0, 66.0),
            ),
            degrade(80, 0, 100, 0, "#E29A1E", "#FFC22E", "#FFDE6E"),
        )
        for k in range(5):
            ligne(
                95.8 + 0.1 * k,
                59.4 + 2.0 * k,
                99.4 + 0.12 * k,
                59.4 + 2.0 * k,
                "#3E3A52",
                0.8,
            )
        ovale(97.6, 72.0, 1.3, 1.3, "#FFFFFF")
        ovale(97.6, 72.0, 0.9, 0.9, "#FFF2A2")
        remplir(rect(77.0, 55.2, 22.8, 1.8), "#FFD24E")
        trait(trace((81.6, 57.4), (76.8, 72.4), ferme=False), "#FFF2D2", 0.4)
        trait(trace((84.0, 57.4), (79.2, 72.4), ferme=False), "#FFF2D2", 0.4)
        for k in range(8):
            t = k / 7
            ligne(
                81.4 - 4.6 * t,
                58.2 + 13.6 * t,
                83.8 - 4.6 * t,
                58.2 + 13.6 * t,
                "#FFF2D2",
                0.42,
            )
        roue(60.4, 78.2, 10.6)
        roue(88.0, 78.2, 10.6)
        # Cabine
        remplir(
            trace((83.6, 55.4), (83.6, 38.6), (97.6, 38.6), (99.0, 55.4)),
            degrade(83, 0, 99, 0, "#FFC22E", "#FFE27E", "#F2AE2E"),
        )
        remplir(
            trace((85.4, 52.6), (85.4, 41.0), (95.8, 41.0), (96.8, 52.6)),
            degrade(0, 41, 0, 53, "#3E527E", "#7EA6CE"),
        )
        remplir(
            trace((82.0, 39.4), (83.4, 36.8), (98.6, 36.8), (99.8, 39.4)),
            degrade(0, 36.8, 0, 39.4, "#FFF2A2", "#FFC22E"),
        )
        for x in (78.0, 81.0):
            ligne(x, 55.2, x, 49.4, "#FFF2D2", 0.36)
        for y in (49.4, 52.2):
            ligne(77.6, y, 83.6, y, "#FFF2D2", 0.36)

    def bison():
        """Chauffeur hilare, accoudé à la portière. Origine au bas de la fenêtre."""
        brun, vif, sombre = "#7E5038", "#B27E52", "#4A2C2A"
        alea = random.Random(17)
        membre([(-3.6, -1.6), (3.6, -1.6)], (3.6, 3.6), sombre)
        for s in (-1, 1):  # cornes et oreilles
            remplir(
                trace(
                    (4.0 * s, -10.0),
                    (8.4 * s, -9.8, 7.8 * s, -15.0),
                    (7.4 * s, -11.8, 3.6 * s, -12.4),
                ),
                degrade(0, -15, 0, -9, "#3E3242", "#D2C2B2"),
            )
            ovale(5.6 * s, -8.0, 1.8, 0.95, brun)
        tete = trace(
            *lisser(
                [
                    (-5.0, -11.0),
                    (0, -14.0),
                    (5.0, -11.0),
                    (5.4, -6.0),
                    (3.4, -1.6),
                    (2.4, 1.6),
                    (0, 2.8),
                    (-2.4, 1.6),
                    (-3.4, -1.6),
                    (-5.4, -6.0),
                    (-5.0, -11.0),
                ],
                8,
            )
        )
        remplir(tete, radial(0, -9.4, 11, vif, brun, sombre))
        for rang, (y, l) in enumerate(
            ((-9.6, 3.9), (-11.0, 3.4), (-12.4, 2.6))
        ):  # toupet laineux
            for k in range(7):
                x = l * (k / 3 - 1)
                ovale(
                    x + alea.uniform(-0.2, 0.2),
                    y + 0.16 * x * x + alea.uniform(-0.2, 0.2),
                    1.1,
                    1.2,
                    radial(
                        x - 0.3,
                        y - 0.4,
                        1.7,
                        mix(vif, "#FFE2B2", 0.12 * rang),
                        vif,
                        brun,
                    ),
                )
        remplir(
            trace((-1.8, 1.4), (-2.6, 5.4, 0, 7.0), (2.6, 5.4, 1.8, 1.4)),
            degrade(0, 1, 0, 7, sombre, brun),
        )
        ovale(0, -0.4, 3.5, 2.7, "#4E343A")
        ovale(0, -0.9, 3.0, 1.8, "#6E4E52")
        for s in (-1, 1):
            ovale(1.3 * s, -1.3, 0.56, 0.42, "#1E1420")
            ovale(2.4 * s, -5.8, 1.25, 1.35, "#FFFFFF")
            ovale(2.4 * s - 0.4, -5.6, 0.7, 0.82, "#1E1420")
            ovale(2.4 * s - 0.55, -5.95, 0.26, 0.28, "#FFFFFF")
        remplir(
            trace(
                (-2.2, 0.5),
                (0, 1.3, 2.2, 0.5),
                (1.6, 2.6, 0, 2.6),
                (-1.6, 2.6, -2.2, 0.5),
            ),
            "#8E1A36",
        )
        remplir(
            trace((-1.7, 0.75), (0, 1.35, 1.7, 0.75), (1.5, 1.4), (0, 1.8, -1.5, 1.4)),
            "#FFFFFF",
        )
        for k in range(7):  # couronne de lin
            a = math.radians(-164 + 24.6 * k)
            fleur_de_lin(5.2 * math.cos(a), -11.0 + 3.0 * math.sin(a), 1.35, 20 * k)
        # Sabot levé pour saluer
        membre([(-4.4, -0.6), (-9.0, -1.6), (-9.6, -7.0)], (2.0, 1.7, 1.4), brun)
        remplir(
            trace(
                (-11.2, -6.8), (-10.8, -9.4), (-9.8, -8.4), (-9.0, -9.6), (-8.0, -6.8)
            ),
            sombre,
        )

    def fleur_de_lin(x, y, r, angle):
        with repere(x, y, r, angle):
            for k in range(5):
                with repere(0, 0, 1, 72 * k):
                    remplir(
                        trace(
                            (0, 0),
                            (0.5, -0.62, 0.98, -0.3),
                            (1.06, 0, 0.98, 0.3),
                            (0.5, 0.62, 0, 0),
                        ),
                        "#5E8EF2" if k % 2 else "#7EAAFF",
                    )
            ovale(0, 0, 0.26, 0.26, "#FFF2A2")

    def cigogne():
        """Installée sur le toit de la cabine, dans son nid."""
        alea = random.Random(19)
        ligne(0.6, -1.6, 0.6, -6.4, "#E2563E", 0.5)
        remplir(
            trace((3.0, -6.6), (8.0, -5.6, 9.6, -3.4), (5.4, -4.4, 0.6, -4.6)),
            "#2E2A3E",
        )
        remplir(
            trace(
                *lisser(
                    [
                        (-3.4, -8.6),
                        (-1.0, -10.2),
                        (3.0, -8.8),
                        (6.0, -6.4),
                        (2.0, -5.2),
                        (-2.0, -5.6),
                        (-3.4, -8.6),
                    ],
                    8,
                )
            ),
            degrade(0, -10, 0, -5, "#FFFFFF", "#D2DCEE"),
        )
        membre([(-2.0, -8.0), (-3.8, -11.4), (-3.0, -14.0)], (1.5, 0.9, 0.9), "#FFFFFF")
        ovale(-3.2, -14.8, 1.5, 1.3, "#FFFFFF")
        remplir(trace((-4.2, -15.2), (-10.0, -13.0), (-4.2, -13.8)), "#E2563E")
        ovale(-3.6, -15.0, 0.34, 0.38, "#1E1420")
        for _ in range(46):
            x, y = alea.uniform(-4.6, 4.6), alea.uniform(-2.2, 0.2)
            ligne(
                x - alea.uniform(1, 2.4),
                y,
                x + alea.uniform(1, 2.4),
                y + alea.uniform(-0.7, 0.7),
                alea.choice(("#8E6246", "#C29A66", "#6E4636", "#E2BE86")),
                0.3,
            )

    # 1.4 -- L'avalanche -------------------------------------------------------

    def avalanche():
        """La montagne de patates qui roule vers la cuisinière."""
        alea = random.Random(23)
        tons = ("#E2AE6E", "#D29A5E", "#F2C688", "#C28E52", "#EAB87A")
        halo(37, 92, 24, 4, "#4E2E2E", 190)
        profil = lisser(
            [
                (20.0, 93.0),
                (24.0, 87.0),
                (30.0, 80.4),
                (36.0, 73.0),
                (41.0, 66.0),
                (45.0, 58.6),
                (49.4, 54.6),
                (52.6, 62.0),
                (54.6, 74.0),
                (59.0, 86.0),
                (62.0, 93.0),
            ],
            8,
        )
        remplir(trace(*profil), "#8E5E42")

        def haut(x):
            for (xa, ya), (xb, yb) in zip(profil, profil[1:]):
                if xa <= x <= xb:
                    return ya + (yb - ya) * (x - xa) / max(0.01, xb - xa)
            return 93.0

        y = 55.6
        while y < 94:
            x = 20.4 + alea.uniform(0, 2)
            while x < 62:
                if y > haut(x) + 0.4:
                    q = 1.7 + 1.0 * (y - 55) / 38
                    patate(
                        x,
                        y + alea.uniform(-0.5, 0.5),
                        q * alea.uniform(0.85, 1.15),
                        alea.uniform(-50, 50),
                        alea.choice(tons),
                        not detail,
                    )
                x += 3.1 + 0.9 * (y - 55) / 38
            y += 1.9 + 0.5 * (y - 55) / 38
        for a, b, q, w in (
            (38.4, 62.0, 1.8, 20),
            (33.6, 69.4, 1.9, -30),
            (28.8, 74.6, 2.0, 40),
            (42.6, 54.0, 1.7, -10),
            (25.0, 80.6, 1.9, 10),
            (35.0, 57.6, 1.5, 60),
        ):  # patates qui rebondissent
            courbe(
                a + 2.4,
                b - 3.4,
                a + 1.2,
                b - 3.0,
                a + 0.4,
                b - 1.8,
                rgba("#FFFFFF", 200),
                0.4,
            )
            patate(a, b, q, w, tons[2])

    def babouchka():
        """Bouche bée, sa petite râpe à la main. Origine au sol, hauteur 32."""
        peau, rouge, blanc = "#F2BE9A", "#D2203A", "#FFFFFF"
        halo(0, 0.2, 9, 1.4, "#4E2E2E", 190)
        for s in (-1, 1):
            remplir(
                trace((1.4 * s, -1.8), (4.4 * s, -1.8, 4.8 * s, 0.4), (1.0 * s, 0.4)),
                "#8E3A32",
            )
        jupe = trace(
            (-4.6, -15.6),
            (4.6, -15.6),
            (6.6, -8.0, 7.6, -1.4),
            (0, 0.4, -7.6, -1.4),
            (-6.6, -8.0, -4.6, -15.6),
        )
        remplir(jupe, degrade(-7, 0, 7, 0, "#8E1A36", rouge, "#A21E3A"))
        with decoupe(jupe):
            for y in (-3.4, -4.8):
                courbe(-9, y, 0, y + 2.0, 9, y, "#FFD24E" if y < -4 else blanc, 0.5)
        tablier = trace(
            (-3.2, -15.4),
            (3.2, -15.4),
            (4.4, -9.0, 4.4, -3.2),
            (0, -1.8, -4.4, -3.2),
            (-4.4, -9.0, -3.2, -15.4),
        )
        remplir(tablier, degrade(0, -15, 0, -2, blanc, "#E2E6F2"))
        with decoupe(tablier):
            for k in range(7):  # broderie
                u = -4.2 + 1.4 * k
                remplir(
                    trace((u, -6.6), (u + 0.7, -5.6), (u, -4.6), (u - 0.7, -5.6)), rouge
                )
        # Corsage aux manches brodées
        remplir(
            trace(
                (-4.6, -15.4),
                (-5.4, -21.0, -3.4, -23.0),
                (3.4, -23.0),
                (5.4, -21.0, 4.6, -15.4),
            ),
            degrade(-5, 0, 5, 0, "#E2E6F2", blanc, "#E2E6F2"),
        )
        remplir(
            trace(
                (-3.0, -15.4),
                (-3.6, -21.6),
                (-1.6, -22.6),
                (0, -18.6),
                (1.6, -22.6),
                (3.6, -21.6),
                (3.0, -15.4),
            ),
            "#2E3E72",
        )
        for s, coude, main in (
            (-1, (-7.4, -17.4), (-6.6, -12.6)),
            (1, (8.2, -18.0), (9.6, -22.8)),
        ):
            pts = [(4.2 * s, -21.2), coude, main]
            membre(pts, (2.0, 2.0, 1.4), "#D2DAEA")
            membre([(a, b - 0.3) for a, b in pts], (1.7, 1.7, 1.15), blanc)
            t = 0.62
            xm, ym = coude[0] + t * (main[0] - coude[0]), coude[1] + t * (
                main[1] - coude[1]
            )
            ligne(xm - 1.2, ym, xm + 1.2, ym, rouge, 0.8)
            ovale(*main, 1.25, 1.2, peau)
        # Râpe minuscule et la patate qu'elle avait prévue
        with repere(-6.6, -10.4, 1.0, 8):
            remplir(
                trace((-1.3, -2.0), (1.3, -2.0), (1.7, 2.6), (-1.7, 2.6)),
                degrade(-1.6, 0, 1.6, 0, "#F2F6FF", "#A2B2D2"),
            )
            for i in range(3):
                for j in range(4):
                    ovale(-0.8 + 0.8 * i, -1.2 + 1.0 * j, 0.2, 0.2, "#4E5E8E")
            trait(
                trace((-1.0, -2.0), (0, -3.6, 1.0, -2.0), ferme=False), "#8E9ABA", 0.4
            )
        patate(10.0, -24.4, 1.5, -20, "#E2AE6E")
        # Tête et foulard à fleurs
        with repere(0.4, -26.6, 1.06, 5):
            remplir(
                trace(
                    (-5.0, 0.4),
                    (-5.4, -6.4, 0, -6.6),
                    (5.4, -6.4, 5.0, 0.4),
                    (4.0, 4.4, 0, 5.0),
                    (-4.0, 4.4, -5.0, 0.4),
                ),
                radial(-1.4, -3.0, 8.0, "#FF6E6E", rouge, "#9E1432"),
            )
            for x, y in (
                (-3.6, -3.4),
                (3.8, -3.2),
                (-1.6, -5.4),
                (2.0, -5.4),
                (-4.2, 0.0),
                (4.3, 0.2),
            ):
                ovale(x, y, 0.62, 0.62, "#FFFFFF")
                ovale(x, y, 0.26, 0.26, "#FFC23E")
            remplir(
                trace(
                    (-2.2, 3.6),
                    (-4.4, 6.0),
                    (-1.4, 5.8),
                    (0, 4.6),
                    (1.4, 5.8),
                    (4.4, 6.0),
                    (2.2, 3.6),
                ),
                rouge,
            )
            ovale(0.4, 0.2, 3.7, 3.9, peau)
            remplir(
                trace(
                    (-3.0, -1.8),
                    (-1.8, -4.2, 0.4, -3.7),
                    (2.6, -4.2, 3.8, -1.8),
                    (2.0, -3.0, 0.4, -2.9),
                    (-1.6, -3.0, -3.0, -1.8),
                ),
                "#E6E6EE",
            )
            for s in (-1, 1):
                x = 0.6 + 1.5 * s
                ovale(x, -0.5, 1.15, 1.3, "#FFFFFF")
                ovale(x + 0.4, -0.7, 0.52, 0.64, "#3E5E9E")
                ovale(x + 0.42, -0.7, 0.3, 0.38, "#1E1420")
                courbe(x - 0.9, -2.2, x, -2.9, x + 0.9, -2.2, "#B2A6AE", 0.36)
                ovale(0.6 + 2.6 * s, 1.4, 0.8, 0.56, "#FF9A8E")
            ovale(0.8, 0.9, 0.66, 0.56, "#E29A7E")
            ovale(0.7, 2.6, 0.95, 1.0, "#8E1A36")
            ovale(0.7, 3.1, 0.6, 0.36, "#FF7E8E")

    def herisson(x, y, e):
        """Hérisson parti avec sa part, piquée sur le dos."""
        with repere(x, y, e):
            halo(0, 0.2, 5, 0.8, "#4E2E2E", 170)
            alea = random.Random(4)
            ovale(-3.0, -1.4, 2.2, 1.5, "#F2D2A6")
            ovale(-5.0, -1.2, 0.5, 0.44, "#2E1A26")
            ovale(-3.6, -2.0, 0.36, 0.42, "#1E1420")
            ovale(0.6, -2.4, 3.8, 2.8, "#6E4A3E")
            for _ in range(60):
                a = alea.uniform(math.pi * 0.92, math.pi * 2.08)
                q = alea.uniform(0.3, 1.0)
                u, w = 0.8 + 3.6 * q * math.cos(a), -2.0 + 2.8 * q * math.sin(a)
                ligne(
                    u,
                    w,
                    u + 1.1 * math.cos(a),
                    w + 1.1 * math.sin(a) - 0.2,
                    alea.choice(("#4A2E2E", "#A27E62", "#E2C69E")),
                    0.3,
                )
            for u in (-2.0, 2.4):
                ovale(u, 0, 0.9, 0.42, "#D2A67E")
            patate(1.0, -6.0, 1.9, 14, "#F2C688")

    # 1.5 -- Frise et drapeau --------------------------------------------------

    def ornement():
        """Moitié haute puis basse de l'ornement brodé, en grille de 24 sur 126 cases."""
        p = QPainterPath()
        for j, code in enumerate(ORNEMENT.split()):
            v = int(code, 16)
            cases = [bool(v >> k & 1) for k in range(12)]
            ligne_ = cases[::-1] + cases
            i = 0
            while i < 24:
                if ligne_[i]:
                    f = i
                    while f < 24 and ligne_[f]:
                        f += 1
                    for y in (j, -j - 1):
                        p.addRect(QRectF(i - 12, y, f - i, 1.02))
                    i = f
                i += 1
        return p

    def frise(motif):
        painter.fillRect(QRectF(-1, 92.9, 102, 8), QColor("#FFFFFF"))
        for k in range(3):
            painter.save()
            painter.translate(17 + 34 * k, 96.7)
            painter.rotate(90)
            painter.scale(0.262, 34 / 126)
            remplir(motif, "#D2202E")
            painter.restore()
        ligne(-1, 92.9, 101, 92.9, "#D2202E", 0.7)

    def drapeau(motif):
        l, h = 22.4, 11.2
        with cadre_drapeau(l, h):
            remplir(rect(0, 0, l, 2 * h / 3 + 0.02), "#CE1720")
            remplir(rect(0, 2 * h / 3, l, h / 3), "#007C30")
            remplir(rect(0, 0, l / 9, h), "#FFFFFF")
            painter.save()
            painter.translate(l / 18, h / 2)
            painter.scale(l / 9 / 24.4, h / 126)
            remplir(motif, "#CE1720")
            painter.restore()

    # 1.6 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        etang()
        champs()
        for k in range(11):
            fleur_de_lin(
                1.6 + 4.3 * k, 61.4 + 1.7 * (k % 3), 0.86 + 0.1 * (k % 2), 25 * k
            )
        camion()
        with repere(50.0, 63.4, 1.0, -30):
            benne()
        with repere(91.0, 49.4, 0.86):
            bison()
        ligne(85.0, 53.2, 97.4, 53.2, "#FFE27E", 1.2)
        with repere(91.4, 36.8, 0.86):
            cigogne()
        avalanche()
        with repere(12.4, 91.4, 0.98):
            babouchka()
        herisson(75.4, 91.4, 0.92)
        assombrir_bords("#3E2E5E", 38)
        motif = ornement()
        frise(motif)
        drapeau(motif)
    finally:
        painter.restore()
