################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.016 – Australie                                                          #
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


def draw_australia_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    Le kangourou et l'émeu tiennent les armoiries du pays : on les a choisis, dit-on, parce qu'ils
    reculent très mal, et qu'une nation doit aller de l'avant. Les voici donc nez à bec tout en
    haut du pont de Sydney, incapables de faire marche arrière ! Derrière eux, l'embouteillage : un
    koala endormi sur la queue du kangourou, un quokka qui se prend en photo, les poussins rayés de
    l'émeu (chez les émeus, c'est le père qui les élève). Un kookaburra, l'oiseau rieur, n'en peut
    plus et un crocodile, serviette au cou, espère une chute. Soleil couchant sur Uluru et l'Opéra
    de Sydney ; Grande Barrière de corail en bas. Frise de mimosa doré, la fleur nationale.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (50.0, 27.0)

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

    def union_jack(l, h, bleu="#012169", rouge="#C8102E"):
        """Drapeau britannique dans le rectangle (0, 0, l, h)."""

        def barre(x1, y1, x2, y2, couleur, epaisseur):
            painter.strokePath(
                trace((x1, y1), (x2, y2), ferme=False),
                QPen(
                    QColor(couleur),
                    epaisseur,
                    Qt.PenStyle.SolidLine,
                    Qt.PenCapStyle.FlatCap,
                ),
            )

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
            triangles.addPath(trace((l / 2, h / 2), a, b))
        with decoupe(triangles):
            for y1, y2 in ((0, h), (h, 0)):
                barre(0, y1, l, y2, rouge, h * 0.133)
        for couleur, e in (("#FFFFFF", h / 3), (rouge, h / 5)):
            barre(l / 2, 0, l / 2, h, couleur, e)
            barre(0, h / 2, l, h / 2, couleur, e)
        painter.restore()

    def assombrir_bords(couleur, alpha, x=52, y=46):
        bords = QRadialGradient(QPointF(x, y), 78)
        bords.setColorAt(0.6, rgba(couleur, 0))
        bords.setColorAt(1.0, rgba(couleur, alpha))
        painter.fillRect(QRectF(0, 0, 100, 100), QBrush(bords))

    # 1.2 -- Le couchant -------------------------------------------------------

    def membre(points, largeurs, couleur):
        """Bras, patte ou tuyau, articulations arrondies."""
        p = ruban(lisser(points, 8), largeurs)
        for k, q in enumerate(points):
            r = largeurs[round(k * (len(largeurs) - 1) / (len(points) - 1))]
            p.addEllipse(QPointF(*q), r, r)
        p.setFillRule(Qt.FillRule.WindingFill)
        remplir(p, couleur)

    def meches(points, l, w, couleurs, graine, n, tombe=0.0):
        """Rangée de longues mèches effilées qui pendent sous une ligne."""
        alea = random.Random(graine)
        axe = lisser(points, 12)
        lots = [QPainterPath() for _ in couleurs]
        for lot in lots:
            lot.setFillRule(Qt.FillRule.WindingFill)
        for k in range(n):
            x, y = axe[int((k + 0.5) / n * (len(axe) - 1))]
            lg, d = l * alea.uniform(0.75, 1.2), tombe * (
                2 * (k + 0.5) / n - 1
            ) + alea.uniform(-0.6, 0.6)
            x, y = x + alea.uniform(-0.4, 0.4) * w, y + alea.uniform(-0.12, 0.12) * l
            lots[k % len(lots)].addPath(
                trace(
                    (x - 0.3 * w, y - 0.1 * l),
                    (x - 1.5 * w, y + 0.45 * lg, x + d, y + lg),
                    (x + 1.3 * w + 0.6 * d, y + 0.4 * lg, x + 0.3 * w, y - 0.1 * l),
                )
            )
        for lot, c in zip(lots, couleurs):
            remplir(lot, c)

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 66),
            degrade(0, 0, 0, 64, "#E2406E", "#FF6E5A", "#FFA24E", "#FFD27A"),
        )
        halo(50, 27, 46, 36, "#FFE68E", 230)
        rayons(50, 27, 26, 90, "#FFF2B2", 34)
        ovale(50, 27, 23.4, 23.4, rgba("#FFF2B2", 120))
        ovale(50, 27, 21.4, 21.4, radial(46, 22, 27, "#FFFFF0", "#FFF6BE", "#FFDC72"))
        alea = random.Random(4)
        for x, y, l, h in (
            (10.0, 26.0, 11.0, 3.0),
            (79.0, 9.6, 9.0, 2.4),
            (93.0, 36.0, 10.0, 2.6),
            (2.0, 41.0, 9.0, 2.2),
        ):
            nuage(x, y, l, h, "#FFF2CE", "#FFB28E", "#D25E86", alea, 14)

    def uluru():
        """Le grand rocher rouge du désert, au pied du pont."""
        roche = trace(
            (8.0, 62.6),
            (9.6, 57.6, 12.6, 54.6),
            (15.4, 52.4, 20.0, 52.2),
            (30.0, 51.4, 40.0, 52.6),
            (45.6, 53.4, 48.0, 57.0),
            (50.0, 59.6, 51.0, 62.6),
        )
        halo(30, 61, 27, 5, "#7E1E3E", 110)
        remplir(
            roche,
            degrade(8, 0, 51, 0, "#B2323A", "#F2623A", "#FF8646", "#E24E3A", "#9E2A42"),
        )
        alea = random.Random(8)
        with decoupe(roche):
            for k in range(17):
                x = 9.6 + 2.5 * k + alea.uniform(-0.6, 0.6)
                l = alea.uniform(0.5, 1.2)
                y = 52.6 + alea.uniform(0.6, 2.4)
                remplir(
                    trace(
                        (x, y),
                        (x + 0.8 * l, y + 4.0, x + 0.4 * l, 63),
                        (x + 1.7 * l, 63),
                        (x + 1.8 * l, y + 3.4, x, y),
                    ),
                    rgba("#7E1E42", 150),
                )
                courbe(
                    x + 2.0 * l,
                    y + 0.6,
                    x + 2.4 * l,
                    y + 4,
                    x + 2.2 * l,
                    62.6,
                    rgba("#FFC27E", 170),
                    0.24,
                )
        # Sable rouge et touffes de spinifex
        remplir(
            trace(
                (-1, 61.4),
                (20, 60.8, 50, 61.4),
                (80, 61.8, 101, 61.0),
                (101, 66),
                (-1, 66),
            ),
            degrade(0, 61, 0, 66, "#E2703E", "#FFB25A"),
        )
        for _ in range(nombre(70)):
            x, y = alea.uniform(-1, 100), alea.uniform(61.4, 63.6)
            ovale(
                x,
                y,
                alea.uniform(0.4, 0.9),
                0.32,
                alea.choice(("#FFE28E", "#C2A24E", "#8E8E4A")),
            )

    # 1.3 -- Le pont de Sydney -------------------------------------------------

    def haut(x):
        """Membrure supérieure de l'arche."""
        return 40.0 + 17.0 * ((x - 50) / 48) ** 2

    def bas(x):
        return 45.0 + 27.0 * ((x - 50) / 48) ** 2

    def treillis(dx, dy, clair, sombre, ep):
        """Une des deux arches : membrures, montants et diagonales."""
        n = 26
        xs = [2 + 96 * k / n for k in range(n + 1)]
        fin = QPainterPath()
        for k, x in enumerate(xs):
            fin.moveTo(x + dx, haut(x) + dy)
            fin.lineTo(x + dx, bas(x) + dy)
            if k < n:
                x2 = xs[k + 1]
                a, b = (haut(x), bas(x2)) if x < 50 else (bas(x), haut(x2))
                fin.moveTo(x + dx, a + dy)
                fin.lineTo(x2 + dx, b + dy)
        trait(fin, sombre, 0.42 * ep)
        for f in (haut, bas):
            p = trace(*[(x + dx, f(x) + dy) for x in xs], ferme=False)
            trait(p, sombre, 1.3 * ep)
            trait(p.translated(0, -0.28), clair, 0.5 * ep)

    def pylone(x):
        """Tour de granit aux deux bouts du pont."""
        remplir(
            rect(x - 4.2, 51.0, 5.6, 32),
            degrade(0, 50, 0, 80, "#FFE2BE", "#E2AE92", "#8E6E8E"),
        )
        remplir(
            rect(x + 1.4, 51.0, 2.8, 32), degrade(0, 50, 0, 80, "#C28E86", "#7E5E82")
        )
        remplir(rect(x - 4.8, 49.6, 9.6, 1.8), "#FFEED2")
        remplir(
            rect(x - 3.6, 47.6, 7.2, 2.2),
            degrade(x - 4, 0, x + 4, 0, "#FFE2BE", "#C28E86"),
        )
        for y in (54.0, 59.4):
            remplir(
                trace(
                    (x - 2.4, y + 3.6),
                    (x - 2.4, y + 0.6),
                    (x - 1.4, y - 0.6, x - 0.4, y + 0.6),
                    (x - 0.4, y + 3.6),
                ),
                "#8E5E72",
            )

    def pont():
        treillis(1.3, -1.5, "#C28EA6", "#8E6E9A", 0.8)
        # Suspentes, puis tablier et ses autos bloquées elles aussi
        fils = QPainterPath()
        for k in range(27):
            x = 2 + 96 * k / 26
            if bas(x) < 62:
                fils.moveTo(x, bas(x))
                fils.lineTo(x, 63.4)
        trait(fils, "#4E5E92", 0.3)
        alea = random.Random(6)
        x = 11.0
        while x < 90:
            c = alea.choice(("#FFFFFF", "#E2304A", "#2EB2D2", "#FFD23E", "#3EAE7E"))
            remplir(
                trace(
                    (x, 63.4),
                    (x, 62.3),
                    (x + 0.6, 62.1),
                    (x + 1.0, 61.3),
                    (x + 2.1, 61.3),
                    (x + 2.6, 62.1),
                    (x + 3.2, 62.4),
                    (x + 3.2, 63.4),
                ),
                c,
            )
            remplir(rect(x + 1.05, 61.55, 1.0, 0.6), "#3E4E7E")
            for d in (0.75, 2.45):
                ovale(x + d, 63.3, 0.42, 0.42, "#2E2A4E")
            x += alea.uniform(3.6, 5.4)
        remplir(rect(-1, 63.2, 102, 2.6), degrade(0, 63, 0, 66, "#6E86B2", "#2E3E72"))
        ligne(-1, 63.4, 101, 63.4, "#FFD2A2", 0.36)
        # Passerelle du sommet et son garde-corps
        xs = [2 + 96 * k / 40 for k in range(41)]
        garde = QPainterPath()
        for x in xs:
            garde.moveTo(x, haut(x) - 0.6)
            garde.lineTo(x, haut(x) - 4.0)
        trait(garde, "#7E6E9E", 0.24)
        for d in (4.0, 2.5):
            trait(trace(*[(x, haut(x) - d) for x in xs], ferme=False), "#8E7EAE", 0.3)
        treillis(0, 0, "#AEC6E6", "#3E5288", 1.0)
        trait(trace(*[(x, haut(x) - 0.5) for x in xs], ferme=False), "#2E3E72", 1.9)
        trait(trace(*[(x, haut(x) - 1.0) for x in xs], ferme=False), "#FFD2A2", 0.6)

    # 1.4 -- L'Opéra et la baie ------------------------------------------------

    def baie():
        painter.fillRect(
            QRectF(-1, 65.0, 102, 18),
            degrade(0, 65, 0, 82, "#FFBE7A", "#F29E92", "#6EC2C6", "#1EB6C2"),
        )
        alea = random.Random(5)
        vagues(66, 82, ("#FFFFFF", "#FFE6A2", "#2E8EB2"), alea, 150)
        reflets(47, 66, 80, ("#FFFFF2", "#FFE68E"), alea, 90, 1.4)

    def coque(pointe, pied, ventre, talon, clair, ombre):
        """Une voile de l'Opéra : arête avant creuse, dos bombé, nervures en éventail."""
        (xp, yp), (xa, ya), (xv, yv), (xt, yt) = pointe, pied, ventre, talon
        voile = trace(
            pointe,
            (
                0.4 * xp + 0.6 * xv,
                0.6 * yp + 0.4 * yv,
                0.5 * xv + 0.5 * xt,
                1.1 * yv - 0.1 * yt,
                xt,
                yt,
            ),
            pied,
            (0.62 * xa + 0.38 * xp, 0.42 * ya + 0.58 * yp, xp, yp),
        )
        remplir(voile, degrade(xp, yp, xt, yt, "#FFFFFF", clair, ombre))
        with decoupe(voile):
            for k in range(9):
                t = k / 8
                xb, yb = xp + (xt - xp) * t, yp + (yt - yp) * t - 5.0 * math.sin(
                    math.pi * t
                )
                ligne(
                    xa,
                    ya,
                    xa + 1.3 * (xb - xa),
                    ya + 1.3 * (yb - ya),
                    rgba("#A26E8E", 74),
                    0.2,
                )
        # Verrière sombre sous l'arête
        remplir(
            trace(
                pointe,
                (0.62 * xa + 0.38 * xp, 0.42 * ya + 0.58 * yp, xa, ya),
                (
                    xa - 0.12 * (xa - xp) - 0.4,
                    ya,
                    0.55 * xa + 0.45 * xp,
                    0.36 * ya + 0.64 * yp,
                    xp,
                    yp,
                ),
            ),
            "#8E4E5E",
        )
        trait(
            trace(
                pointe,
                (0.62 * xa + 0.38 * xp, 0.42 * ya + 0.58 * yp, xa, ya),
                ferme=False,
            ),
            "#FFFFFF",
            0.34,
        )

    def opera():
        """Les voiles blanches sur leur socle ; origine au bas gauche du quai."""
        halo(22, 1.0, 27, 2.6, "#1E4E7E", 150)
        for a in (
            (((49.6, -11.4), (47.6, -4.8), (44.4, -10.6), (42.0, -4.0))),
            ((42.6, -15.0), (39.6, -5.0), (33.6, -14.6), (28.6, -4.0)),
            ((18.0, -27.4), (24.0, -5.0), (31.4, -18.6), (35.4, -4.0)),
            ((11.4, -20.0), (16.6, -5.0), (22.0, -14.4), (24.6, -4.0)),
            ((4.6, -14.6), (9.6, -5.0), (14.6, -11.2), (17.4, -4.0)),
        ):
            coque(*a, "#FFEEDC", "#D2A2BE")
        remplir(
            trace(
                (5.0, -4.8),
                (50.0, -4.8),
                (51.0, 0.4),
                (-1.0, 0.4),
                (-1.0, -1.8),
                (4.0, -1.8),
            ),
            degrade(0, -5, 0, 0.4, "#F2BE9E", "#B27E92"),
        )
        for k in range(20):
            remplir(
                rect(7.0 + 2.1 * k, -3.9, 1.3, 1.5), "#7E4E6E" if k % 3 else "#FFE28E"
            )
        ligne(-1.0, -1.7, 51, -1.7, "#FFE6CE", 0.4)
        alea = random.Random(7)
        for k in range(14):
            passant(
                0.6 + 3.3 * k + alea.uniform(-0.8, 0.8),
                -0.1,
                0.42,
                alea.choice(("#E2304A", "#FFFFFF", "#2EB2D2", "#FFD23E")),
                "#3E3E6E",
            )

    def crocodile():
        """Gueule grande ouverte vers le ciel, serviette au cou. Origine à la charnière, au ras de l'eau."""
        vert, sombre, clair = "#6E9A4E", "#3E5E46", "#C2D27A"
        halo(2, 1.6, 20, 2.6, "#0E4E72", 150)
        dos = trace(
            *lisser(
                [
                    (-17.0, 2.0),
                    (-15.0, -1.6),
                    (-9.0, -4.4),
                    (-3.0, -6.0),
                    (1.0, -4.0),
                    (1.0, 2.0),
                ],
                8,
            )
        )
        remplir(dos, degrade(0, -6, 0, 2, clair, vert, sombre))
        for k in range(6):
            x = -14.8 + 2.1 * k
            y = -2.2 - 0.62 * k
            remplir(trace((x - 1.0, y + 0.6), (x, y - 1.4), (x + 1.1, y + 0.2)), sombre)
        # Mâchoire du bas, intérieur, mâchoire du haut
        remplir(
            trace(
                (-2.0, -4.4),
                (8, -2.0, 19.4, -2.2),
                (20.6, -0.6, 19.0, 0.8),
                (6, 2.4, -3.0, 2.0),
            ),
            degrade(0, -4, 0, 2, vert, sombre),
        )
        remplir(
            trace(
                (-1.0, -5.0),
                (12.4, -12.0),
                (6.0, -7.0, 14.0, -2.0),
                (6, -1.2, -1.0, -1.6),
            ),
            degrade(0, -10, 10, 0, "#A21E46", "#E24E72"),
        )
        remplir(
            trace((1.0, -2.6), (6, -5.6, 14.4, -3.6), (14.6, -1.8, 2.0, -1.4)),
            "#FF9EA2",
        )
        haut_ = trace(
            (-4.4, -4.6),
            (-4.0, -8.0, -1.4, -8.6),
            (5.0, -10.4, 11.4, -15.4),
            (14.0, -17.6, 16.0, -15.8),
            (17.0, -14.2, 15.6, -13.0),
            (7.0, -8.6, 0.0, -4.2),
        )
        remplir(haut_, degrade(0, -14, 4, -4, clair, vert, sombre))
        for k in range(7):  # dents
            t = k / 6
            x, y = 2.6 + 12.0 * t, -5.7 - 7.0 * t
            remplir(
                trace((x - 0.62, y + 0.1), (x + 0.62, y - 0.52), (x + 0.42, y + 1.7)),
                "#FFFFF2",
            )
            x, y = 4.6 + 13.4 * t, -2.4 + 0.1 * t
            remplir(
                trace((x - 0.6, y + 0.3), (x + 0.6, y + 0.3), (x - 0.1, y - 1.7)),
                "#FFFFF2",
            )
        ovale(14.2, -16.0, 0.5, 0.36, sombre)
        # Œil plein d'espoir, tourné vers le sommet
        ovale(-1.0, -9.2, 2.2, 2.0, vert)
        ovale(-0.7, -9.5, 1.5, 1.5, "#FFFBD2")
        ovale(-0.3, -9.9, 0.76, 0.9, "#1E1A2E")
        ovale(-0.1, -10.3, 0.26, 0.28, "#FFFFFF")
        courbe(-3.0, -10.4, -1.6, -12.0, 0.6, -11.6, sombre, 0.5)
        # Serviette à carreaux nouée au cou
        linge = trace((-6.6, -4.4), (-1.6, -3.2), (0.4, 2.6), (-3.8, 3.4), (-7.4, 1.8))
        remplir(linge, "#FFFFFF")
        with decoupe(linge):
            for k in range(8):
                ligne(-8 + 1.3 * k, -6, -8.8 + 1.3 * k, 5, rgba("#E2304A", 170), 0.6)
                ligne(-9, -4.6 + 1.3 * k, 2, -3.4 + 1.3 * k, rgba("#E2304A", 170), 0.6)
        remplir(trace((-6.8, -4.6), (-9.6, -7.0), (-9.8, -4.0)), "#FFFFFF")
        remplir(trace((-6.8, -4.4), (-10.2, -3.4), (-8.6, -1.6)), "#FFD2D6")

    def couvert():
        """Une patte griffue brandit la fourchette."""
        ligne(-12.6, -3.0, -11.4, -11.4, "#F2F6FF", 0.8)
        for d in (-0.9, 0, 0.9):
            ligne(-11.4 + d, -11.8, -11.1 + d, -14.4, "#F2F6FF", 0.42)
        courbe(-12.4, -11.6, -11.4, -10.4, -10.4, -11.4, "#F2F6FF", 0.6)
        membre([(-12.0, 2.6), (-14.4, -0.8), (-12.4, -4.2)], (1.6, 1.3, 1.3), "#5E8A4E")
        for k in range(3):
            ovale(-12.9 + 0.7 * k, -4.9 + 0.7 * k, 1.1, 0.62, "#8EB25E")

    # 1.5 -- La Grande Barrière ------------------------------------------------

    def corail(x, y, h, c, sorte):
        clair = mix(c, "#FFFFFF", 0.45)
        if sorte == 0:  # corail branchu
            for a, l in ((-34, 0.8), (-14, 1.0), (8, 0.9), (30, 0.78)):
                u, w = math.sin(math.radians(a)), math.cos(math.radians(a))
                xb, yb = x + h * l * u, y - h * l * w
                ligne(x, y, xb, yb, c, 0.15 * h)
                for s in (-1, 1):
                    xm, ym = x + 0.6 * h * l * u, y - 0.6 * h * l * w
                    ligne(
                        xm, ym, xm + 0.2 * h * (u + s * 0.8), ym - 0.3 * h, c, 0.1 * h
                    )
                    ovale(
                        xm + 0.2 * h * (u + s * 0.8),
                        ym - 0.31 * h,
                        0.07 * h,
                        0.07 * h,
                        clair,
                    )
                ovale(xb, yb, 0.09 * h, 0.09 * h, clair)
        elif sorte == 1:  # massif rond
            ovale(
                x,
                y,
                0.95 * h,
                0.8 * h,
                radial(
                    x - 0.3 * h, y - 0.5 * h, 1.3 * h, clair, c, mix(c, "#1E1E5E", 0.35)
                ),
            )
            for k in range(5):
                courbe(
                    x - 0.75 * h + 0.3 * k * h,
                    y - 0.1 * h,
                    x - 0.6 * h + 0.3 * k * h,
                    y - 0.62 * h,
                    x - 0.4 * h + 0.3 * k * h,
                    y - 0.16 * h,
                    rgba(clair, 170),
                    0.08 * h,
                )
        else:  # éventail
            for k in range(9):
                a = math.radians(-62 + 15.5 * k)
                ligne(x, y, x + h * math.sin(a), y - h * math.cos(a), c, 0.13 * h)
            for q in (0.45, 0.72, 0.95):
                p = trace(
                    *[
                        (
                            x + q * h * math.sin(math.radians(a)),
                            y - q * h * math.cos(math.radians(a)),
                        )
                        for a in range(-62, 63, 12)
                    ],
                    ferme=False
                )
                trait(p, clair if q > 0.9 else c, 0.09 * h)

    def poisson(x, y, e, sens):
        """Poisson-clown."""
        with repere(x, y, e, 0, sens):
            remplir(trace((-2.0, 0), (-3.6, -1.4), (-3.3, 0), (-3.6, 1.4)), "#FF8A2E")
            corps = trace(
                (-2.4, 0),
                (-0.6, -2.1, 1.6, -1.2),
                (3.2, -0.3, 2.7, 0.4),
                (1.0, 2.1, -2.4, 0),
            )
            remplir(corps, degrade(0, -1.6, 0, 1.4, "#FFA23E", "#F2621E"))
            with decoupe(corps):
                for u in (-1.5, 0.9):
                    ligne(u, -2, u + 0.1, 2, "#2E1E3E", 1.1)
                    ligne(u, -2, u + 0.1, 2, "#FFFFFF", 0.7)
            ovale(2.0, -0.3, 0.42, 0.44, "#FFFFFF")
            ovale(2.1, -0.3, 0.24, 0.26, "#1E1A2E")

    def tortue(x, y, e):
        """Tortue verte en plein vol."""
        with repere(x, y, e, -8):
            peau, bord = "#C2D27A", "#5E7E4E"
            for pts, w in (
                ([(3.0, 1.0), (5.0, 3.6), (3.6, 6.4)], (1.3, 1.1, 0.4)),
                ([(-4.4, 0.6), (-7.0, 2.4), (-8.6, 2.2)], (0.9, 0.8, 0.4)),
                ([(3.4, -1.0), (4.6, -4.4), (1.4, -7.0)], (1.4, 1.2, 0.4)),
            ):
                membre(pts, w, peau)
            membre([(4.6, -0.2), (7.4, -0.4)], (1.2, 1.4), peau)
            ovale(8.0, -0.5, 1.9, 1.5, peau)
            ovale(8.8, -0.8, 0.56, 0.6, "#1E2E2E")
            ovale(8.95, -1.0, 0.2, 0.2, "#FFFFFF")
            courbe(8.8, 0.2, 9.4, 0.4, 9.8, -0.1, bord, 0.24)
            dos = trace(
                (-6.2, 0.8),
                (-5.0, -3.4, 0.4, -3.4),
                (4.8, -3.2, 5.6, -0.2),
                (4.0, 2.6, -1.0, 2.6),
                (-5.0, 2.6, -6.2, 0.8),
            )
            remplir(dos, degrade(0, -3.4, 0, 2.6, "#D2A24E", "#8E6A3E", "#5E4E3E"))
            with decoupe(dos):
                for u in (-3.6, -0.6, 2.4):
                    trait(
                        trace(
                            (u - 1.3, -0.4),
                            (u - 0.6, -2.0),
                            (u + 0.9, -2.0),
                            (u + 1.6, -0.4),
                            (u + 0.8, 1.0),
                            (u - 0.6, 1.0),
                        ),
                        "#FFE2A2",
                        0.24,
                    )

    def recif():
        """Vue sous la surface : corail, poissons-clowns et tortue."""
        onde = [(x, 81.4 + 0.5 * math.sin(0.42 * x)) for x in range(-2, 104, 2)]
        remplir(
            trace(*onde, (103, 95), (-2, 95)),
            degrade(0, 81, 0, 94, "#5EE6DE", "#1EB2C6", "#0E6EA2"),
        )
        for x in (12, 30, 47, 66, 84):
            remplir(
                trace((x, 81.6), (x + 4, 81.6), (x - 1.6, 94), (x - 8, 94)),
                rgba("#FFFFFF", 34),
            )
        trait(trace(*onde, ferme=False), "#FFFFFF", 0.5)
        trait(
            trace(*[(x, y + 0.8) for x, y in onde], ferme=False),
            rgba("#FFFFFF", 130),
            0.3,
        )
        remplir(
            trace(
                (-1, 92.0),
                (12, 90.0, 26, 91.6),
                (44, 93.0, 58, 91.6),
                (76, 89.4, 101, 91.6),
                (101, 95),
                (-1, 95),
            ),
            "#FFD2A2",
        )
        for x, y, h, c, s in (
            (3.0, 92.6, 5.6, "#FF5E8E", 0),
            (9.0, 92.8, 3.0, "#FFB23E", 1),
            (15.4, 92.8, 5.4, "#A25EDE", 2),
            (22.0, 93.0, 2.6, "#FF7E5E", 1),
            (27.6, 93.0, 4.6, "#FFD23E", 0),
            (34.6, 93.2, 2.4, "#E25EA2", 1),
            (62.0, 93.0, 4.4, "#FF6E4E", 0),
            (68.0, 93.0, 2.8, "#8E6EE2", 1),
            (73.6, 92.6, 5.0, "#FF5E8E", 2),
            (80.4, 92.8, 3.0, "#3ECE9E", 1),
            (86.4, 92.8, 5.2, "#FFB23E", 0),
            (92.6, 92.8, 2.8, "#FF7E9E", 1),
            (98.0, 92.6, 5.6, "#A25EDE", 0),
        ):
            corail(x, y, h, c, s)
        tortue(47.0, 87.4, 0.86)
        poisson(34.0, 86.6, 0.86, 1)
        poisson(65.0, 85.6, 0.8, -1)
        poisson(71.0, 87.0, 0.62, -1)
        poisson(91.6, 86.2, 0.8, -1)

    # 1.6 -- Le nez à bec ------------------------------------------------------

    def kangourou():
        """De profil, tourné vers la droite, une main sur la hanche. Origine sous le pied."""
        roux, vif, brun, creme = "#CE6A3E", "#F29A5E", "#8E3E32", "#FFE6C8"
        # Oreille du fond, puis queue posée sur l'arche
        for pts, c, i in (
            (
                ((2.6, -28.2), (3.4, -32.4, 6.4, -35.6), (7.6, -31.6, 5.4, -27.8)),
                brun,
                0,
            ),
            (
                ((0.4, -27.4), (-1.6, -32.0, 0.0, -36.0), (3.6, -33.0, 3.8, -28.2)),
                roux,
                1,
            ),
        ):
            remplir(trace(*pts), c)
            if i:
                remplir(
                    trace(
                        (1.2, -28.4),
                        (-0.4, -32.0, 0.4, -34.4),
                        (2.8, -32.0, 2.9, -28.6),
                    ),
                    "#FFC2AE",
                )
        queue = [(-6.0, -7.4), (-9.6, -2.6), (-14.4, 1.0), (-19.6, 3.7), (-22.8, 5.2)]
        membre(queue, (3.8, 2.6, 1.9, 1.4, 0.9), brun)
        membre([(x + 0.1, y - 0.4) for x, y in queue], (3.4, 2.1, 1.5, 1.0, 0.6), roux)
        corps = trace(
            *lisser(
                [
                    (1.0, -23.6),
                    (-1.8, -21.6),
                    (-5.2, -17.4),
                    (-8.0, -12.4),
                    (-9.0, -7.6),
                    (-7.0, -4.0),
                    (-1.0, -3.4),
                    (4.4, -5.0),
                    (6.8, -9.0),
                    (6.4, -13.2),
                    (5.4, -17.2),
                    (5.0, -20.6),
                    (4.4, -23.4),
                ],
                8,
            )
        )
        remplir(corps, degrade(-9, -14, 7, -10, brun, roux, vif))
        with decoupe(corps):
            remplir(
                trace(
                    *lisser(
                        [
                            (4.0, -24.0),
                            (2.8, -19.0),
                            (2.6, -14.0),
                            (1.6, -9.0),
                            (3.0, -4.0),
                            (9.0, -4.0),
                            (9.0, -24.0),
                        ],
                        8,
                    )
                ),
                degrade(1.6, 0, 7, 0, rgba(creme, 210), creme),
            )
        pelage(
            [(-8.4, -9.0), (-7.4, -13.4), (-4.4, -18.4), (-1.0, -22.0)],
            0.4,
            1.2,
            -0.3,
            0.9,
            (brun, "#B25A38"),
            0.16,
            3,
            90,
        )
        # Poche et son bébé, puis cuisse et long pied
        petit()
        cuisse = trace(
            *lisser(
                [
                    (-8.6, -7.6),
                    (-5.6, -11.8),
                    (-0.4, -11.2),
                    (3.2, -7.6),
                    (2.6, -4.2),
                    (-2.0, -2.4),
                    (-7.0, -3.6),
                    (-8.6, -7.6),
                ],
                8,
            )
        )
        remplir(cuisse, radial(-3.6, -9.0, 8.6, vif, roux, "#AE5236"))
        membre([(1.8, -6.0), (-2.8, -2.4)], (2.3, 1.5), roux)
        remplir(
            trace(
                (-4.8, -2.4),
                (-4.2, -4.0, -2.0, -3.8),
                (2.0, -2.8, 6.6, -1.6),
                (8.2, -1.0, 7.8, 0.0),
                (2.0, 0.6, -4.4, 0.0),
            ),
            degrade(-4, 0, 8, 0, roux, brun),
        )
        for d in (5.2, 6.6):
            courbe(d, -1.8, d + 0.5, -0.9, d + 0.2, 0.0, "#5E2A2E", 0.3)
        # Cou et tête, museau pointé, sourcil têtu
        tete = trace(
            *lisser(
                [
                    (-0.6, -21.6),
                    (0.2, -25.6),
                    (1.4, -28.0),
                    (3.6, -28.9),
                    (5.8, -28.0),
                    (7.6, -26.6),
                    (9.4, -26.2),
                    (10.0, -25.0),
                    (9.0, -23.6),
                    (6.8, -22.9),
                    (5.4, -21.4),
                    (4.2, -19.6),
                ],
                8,
            )
        )
        remplir(tete, degrade(0, -29, 5, -20, vif, roux, "#BE5E3A"))
        with decoupe(tete):
            halo(8.2, -23.4, 3.4, 1.9, creme, 255)
            halo(5.6, -20.4, 2.2, 2.4, creme, 200)
        ovale(9.5, -25.4, 1.0, 0.8, "#2E1A26")
        ovale(9.3, -25.7, 0.34, 0.2, "#FFFFFF")
        courbe(6.6, -23.5, 8.0, -23.1, 9.3, -23.9, "#5E2A2E", 0.36)
        ovale(5.3, -26.3, 1.15, 1.2, "#FFFFFF")
        ovale(5.8, -26.2, 0.72, 0.86, "#1E1420")
        ovale(6.0, -26.6, 0.24, 0.26, "#FFFFFF")
        remplir(
            trace(
                (3.6, -28.2),
                (5.2, -28.2, 7.0, -26.8),
                (6.6, -26.6, 5.2, -27.4, 3.7, -27.2),
            ),
            brun,
        )
        # Bras sur la hanche
        bras = [(1.6, -18.6), (-3.6, -15.8), (-1.0, -12.2)]
        membre(bras, (2.1, 1.5, 1.1), "#A24A34")
        membre([(x + 0.2, y - 0.3) for x, y in bras], (1.8, 1.2, 0.85), "#DE7E4A")
        ovale(-0.6, -11.8, 1.2, 1.1, brun)
        for d in (-0.6, 0.1, 0.8):
            ligne(-0.5 + 0.6 * d, -11.8, 0.1 + 0.9 * d, -10.4, brun, 0.5)

    def petit():
        """Le bébé, accoudé au bord de la poche, s'ennuie ferme."""
        remplir(
            trace(
                (1.6, -11.0),
                (4.6, -9.8, 7.6, -11.4),
                (8.8, -6.2, 4.6, -4.6),
                (1.2, -5.0, 1.6, -11.0),
            ),
            degrade(1, 0, 8, 0, "#E2B28E", "#FFDCB2"),
        )
        with repere(5.4, -12.8, 0.92):
            for s in (-1, 1):
                with repere(1.5 * s, -2.0, 1, 16 * s):
                    ovale(0, -2.0, 1.0, 2.4, "#CE6A3E")
                    ovale(0, -1.8, 0.54, 1.7, "#FFC2AE")
            remplir(
                trace(
                    (-2.7, -0.6),
                    (-2.6, -3.3, 0, -3.3),
                    (2.6, -3.3, 2.7, -0.6),
                    (2.0, 2.2, 0, 2.3),
                    (-2.0, 2.2, -2.7, -0.6),
                ),
                radial(-0.4, -1.4, 3.8, "#F2A668", "#CE6A3E"),
            )
            ovale(0, 1.0, 1.35, 1.05, "#FFE6C8")
            ovale(0, 0.4, 0.62, 0.46, "#2E1A26")
            for s in (-1, 1):
                ovale(1.25 * s, -0.7, 0.72, 0.84, "#1E1420")
                ovale(1.25 * s + 0.2, -0.95, 0.24, 0.26, "#FFFFFF")
                remplir(
                    rect(1.25 * s - 0.85, -1.75, 1.7, 0.75), "#DE7E4A"
                )  # paupières lourdes
            courbe(-0.5, 1.6, 0, 1.4, 0.6, 1.7, "#5E2A2E", 0.24)
        courbe(1.5, -10.9, 4.6, -9.6, 7.8, -11.3, "#A24A34", 0.5)
        for x in (3.0, 7.0):
            ovale(x, -10.6, 0.9, 0.66, "#CE6A3E")

    def emeu():
        """Tourné vers la gauche, ébouriffé de colère. Origine sous le pied avant."""
        os_, bleu = "#5E4A56", "#7EC6E2"
        for pts in (
            [(6.6, -12.0), (9.4, -5.6), (7.4, 1.0)],
            [(1.4, -12.0), (3.6, -6.2), (0.8, -0.8)],
        ):
            x, y = pts[2]
            membre(pts, (1.7, 0.95, 0.75), os_)
            for a, b in ((-3.4, 0.7), (-2.0, 1.2), (1.4, 0.8)):
                ligne(x, y, x + a, y + b, os_, 0.95)
        # Plumage : étages de longues plumes
        corps = trace(
            *lisser(
                [
                    (-3.8, -21.4),
                    (1.0, -24.0),
                    (7.0, -23.6),
                    (12.6, -20.0),
                    (15.4, -14.6),
                    (13.0, -11.6),
                    (7.0, -10.6),
                    (1.0, -11.0),
                    (-3.6, -14.0),
                    (-5.4, -18.0),
                    (-3.8, -21.4),
                ],
                8,
            )
        )
        remplir(corps, degrade(0, -24, 0, -10, "#A27E62", "#6E4E46", "#3E2A36"))
        tons = ("#5E3E3A", "#7E5A48", "#A27E5E", "#8E6650")
        for pts, l, n, g in (
            ([(-3.4, -14.6), (3.0, -13.0), (9.0, -13.0), (14.6, -14.6)], 4.4, 26, 1),
            ([(-4.4, -17.4), (3.0, -16.4), (9.0, -16.2), (14.4, -17.0)], 4.6, 26, 2),
            ([(-4.0, -20.0), (3.0, -19.8), (9.0, -19.6), (13.0, -19.4)], 4.6, 24, 3),
            ([(-2.6, -22.2), (2.0, -23.2), (7.0, -22.8), (11.4, -20.8)], 4.4, 20, 4),
        ):
            meches(pts, l, 0.46, tons, g, n, 1.8)
        pelage(
            [(-1.0, -22.6), (4.0, -23.4), (9.6, -21.8), (13.4, -18.0)],
            0.7,
            1.8,
            0.75,
            0.5,
            ("#D2AE86", "#B28E6A"),
            0.2,
            6,
            80,
        )
        # Cou, peau bleue, tête et houppe
        cou = [(-1.6, -18.4), (-4.8, -21.0), (-5.6, -24.6), (-6.4, -28.0)]
        membre(cou, (3.6, 2.3, 1.6, 1.7), "#5E4246")
        meches(
            [(-6.0, -20.0), (-3.6, -20.2), (-0.4, -20.0)], 4.6, 0.42, tons, 9, 14, 1.4
        )
        meches(
            [(-3.4, -19.4), (0.0, -21.4), (3.4, -21.2)], 5.0, 0.46, tons, 12, 14, 1.4
        )
        meches(
            [(-6.6, -23.4), (-5.0, -23.0), (-3.0, -22.6)],
            4.0,
            0.36,
            tons[:2],
            11,
            11,
            1.2,
        )
        membre([(-6.4, -23.0), (-6.6, -26.0), (-6.4, -27.4)], (0.7, 1.1, 0.9), bleu)
        pelage(
            [(-5.0, -22.6), (-5.0, -25.6), (-5.2, -28.0)],
            0.5,
            1.4,
            0.7,
            0.7,
            ("#2E1E2A", "#5E4246"),
            0.2,
            7,
            60,
        )
        ovale(-6.6, -28.6, 2.7, 2.2, "#4E363E")
        ovale(-7.2, -28.2, 1.9, 1.5, bleu)
        for k in range(9):
            a = math.radians(-150 + 14 * k)
            ligne(
                -6.0 + 1.6 * math.cos(a),
                -29.6 + 1.1 * math.sin(a),
                -5.6 + 3.6 * math.cos(a),
                -29.8 + 3.0 * math.sin(a),
                "#2E1E2A",
                0.42,
            )
        remplir(
            trace(
                (-8.2, -29.4), (-10.2, -29.2, -11.6, -27.4), (-10.0, -27.0, -8.2, -27.2)
            ),
            degrade(0, -29.4, 0, -27, "#6E5E72", "#3E2E46"),
        )
        courbe(-8.2, -28.0, -9.8, -28.0, -11.2, -27.4, "#1E1420", 0.26)
        ovale(-7.4, -29.2, 1.1, 1.1, "#FF8A2E")
        ovale(-7.75, -29.15, 0.58, 0.68, "#1E1420")
        ovale(-7.9, -29.45, 0.22, 0.24, "#FFFFFF")
        remplir(
            trace(
                (-5.8, -31.0),
                (-7.4, -30.9, -9.0, -29.5),
                (-8.6, -29.2, -7.2, -30.0, -5.8, -29.9),
            ),
            "#2E1E2A",
        )

    def poussin(x, e, graine):
        """Poussin rayé, à la queue leu leu derrière son père."""
        with repere(x, haut(x) - 1.0, e, 8 + 2 * graine):
            for d, r in ((-0.6, 0.0), (1.5, 0.2)):
                ligne(d + 0.4, -3.6, d, r - 0.2, "#7E5E56", 0.5)
                ligne(d, r - 0.2, d - 1.1, r + 0.1, "#7E5E56", 0.44)
            corps = trace(
                *lisser(
                    [
                        (-2.8, -4.6),
                        (-1.0, -6.6),
                        (2.2, -6.4),
                        (4.0, -4.4),
                        (2.0, -2.6),
                        (-1.4, -2.7),
                        (-2.8, -4.6),
                    ],
                    8,
                )
            )
            remplir(corps, "#FFF2D2")
            with decoupe(corps):
                for k in range(4):
                    courbe(
                        -3.4,
                        -6.2 + 1.2 * k,
                        0.6,
                        -7.0 + 1.3 * k,
                        4.6,
                        -5.6 + 1.0 * k,
                        "#6E4236",
                        0.5,
                    )
            membre([(-1.8, -5.2), (-2.4, -8.0)], (1.1, 0.9), "#FFF2D2")
            ovale(-2.6, -8.7, 1.7, 1.5, "#FFF2D2")
            for a, b in ((-1.9, -9.8), (-1.3, -9.2), (-2.8, -10.0), (-1.5, -8.2)):
                ovale(a, b, 0.24, 0.24, "#6E4236")
            remplir(trace((-3.9, -9.2), (-5.7, -8.4), (-3.9, -7.9)), "#5E4256")
            ovale(-3.2, -9.0, 0.56, 0.62, "#1E1420")
            ovale(-3.35, -9.2, 0.2, 0.2, "#FFFFFF")

    def koala(x, y, e):
        """Endormi, les bras autour de la queue du kangourou comme d'une branche."""
        gris, clair, sombre = "#A2A6B6", "#D6DAE6", "#6E6E86"
        with repere(x, y, e, 12):
            ovale(0, 1.4, 4.6, 4.8, radial(-1.4, -0.6, 6.8, clair, gris, sombre))
            ovale(0, 2.4, 2.6, 3.2, "#F2F4FA")
            for s in (-1, 1):
                membre([(3.0 * s, 4.0), (4.4 * s, 6.2)], (1.9, 1.4), gris)
            with repere(0, -4.6, 1, -10):
                alea = random.Random(12)
                for s in (-1, 1):
                    ovale(4.3 * s, -2.6, 2.5, 2.4, gris)
                    for k in range(26):
                        a = math.radians(360 * k / 26 + alea.uniform(-5, 5))
                        plume(
                            4.3 * s + 1.7 * math.cos(a),
                            -2.6 + 1.6 * math.sin(a),
                            math.degrees(a) + alea.uniform(-14, 14),
                            alea.uniform(1.0, 1.6),
                            0.3,
                            alea.choice((clair, gris, "#B6BACA")),
                        )
                    ovale(4.4 * s, -2.4, 1.5, 1.4, "#FFE2E2")
                ovale(
                    0, -0.6, 4.5, 4.0, radial(-1.2, -2.4, 6.2, clair, gris, "#8E90A6")
                )
                for s in (-1, 1):
                    courbe(
                        2.1 * s - 1.0,
                        -0.9,
                        2.1 * s,
                        0.2,
                        2.1 * s + 1.0,
                        -0.9,
                        "#2E2A3E",
                        0.44,
                    )
                ovale(
                    0, 0.5, 1.15, 1.75, degrade(0, -1.2, 0, 2.2, "#5E5A6E", "#2E2A3E")
                )
                ovale(-0.3, -0.4, 0.34, 0.5, "#A2A2B6")
                courbe(-0.9, 2.6, 0, 3.0, 0.9, 2.5, "#3E3A4E", 0.3)

    def bras_koala(x, y, e):
        """Les deux bras noués par-dessus la queue du kangourou."""
        with repere(x, y, e, 12):
            for s in (-1, 1):
                membre(
                    [(3.2 * s, -0.4), (4.5 * s, 3.0), (2.4 * s, 5.4)],
                    (1.5, 1.5, 1.2),
                    "#6E6E86",
                )
                membre(
                    [(3.2 * s, -0.6), (4.4 * s, 2.8), (2.4 * s, 5.2)],
                    (1.2, 1.2, 0.95),
                    "#AEB2C2",
                )
                for d in (-0.6, 0, 0.6):
                    ligne(2.2 * s + d, 5.4, 2.0 * s + d, 6.5, "#3E3A4E", 0.32)

    def ronflements(x, y):
        for k in range(3):
            with repere(x - 1.9 * k, y - 3.4 * k, 0.7 + 0.28 * k, -10 - 6 * k):
                z = trace((-1, -1.2), (1, -1.2), (-1, 1.2), (1.1, 1.2), ferme=False)
                trait(z, "#7E2E6E", 1.0)
                trait(z, "#FFFFFF", 0.5)

    def quokka(x, e):
        """Le marsupial le plus souriant du monde se prend en photo."""
        poil, vif, sombre = "#A27A56", "#D2A67A", "#6E4A3E"
        with repere(x, haut(x) - 0.8, e, -8):
            membre([(3.6, -1.4), (6.4, -0.6), (9.2, 1.4)], (1.0, 0.7, 0.4), sombre)
            ovale(0, -4.4, 4.0, 4.6, radial(-1.2, -6.2, 6.4, vif, poil, sombre))
            ovale(0, -3.6, 2.3, 3.2, "#FFE6C6")
            for s in (-1, 1):
                ovale(2.2 * s, -0.4, 2.0, 0.9, sombre)
            membre([(2.6, -6.2), (4.2, -4.4), (2.2, -3.4)], (1.0, 0.9, 0.8), "#8E664A")
            # Perche à selfie
            ligne(-3.6, -5.2, -9.4, -17.0, "#3E3E6E", 0.6)
            with repere(-9.8, -18.4, 1, 14):
                remplir(rect(-1.9, -3.2, 3.8, 6.4), "#2E2E4E")
                remplir(
                    rect(-1.45, -2.6, 2.9, 5.0),
                    degrade(0, -2.6, 0, 2.4, "#7EE6F2", "#FFE68E"),
                )
            membre(
                [(-2.6, -6.2), (-4.4, -5.0), (-4.6, -7.4)], (1.0, 0.9, 0.85), "#8E664A"
            )
            for s in (-1, 1):
                ovale(2.9 * s, -13.2, 1.5, 1.5, poil)
                ovale(2.9 * s, -13.0, 0.85, 0.85, "#FFC2AE")
            remplir(
                trace(
                    (-4.2, -9.8),
                    (-4.2, -13.6, 0, -13.6),
                    (4.2, -13.6, 4.2, -9.8),
                    (3.6, -6.2, 0, -6.2),
                    (-3.6, -6.2, -4.2, -9.8),
                ),
                radial(-1.0, -11.6, 6.0, vif, poil, "#8E664A"),
            )
            ovale(0, -8.4, 2.3, 1.7, "#FFE6C6")
            ovale(0, -9.6, 0.95, 0.66, "#2E1A26")
            remplir(
                trace(
                    (-1.8, -8.4),
                    (0, -7.8, 1.8, -8.4),
                    (1.4, -6.6, 0, -6.6),
                    (-1.4, -6.6, -1.8, -8.4),
                ),
                "#A21E46",
            )
            remplir(rect(-0.6, -8.15, 1.2, 0.6), "#FFFFFF")
            for s in (-1, 1):
                ovale(2.0 * s, -10.9, 0.82, 0.95, "#1E1420")
                ovale(2.0 * s + 0.26, -11.2, 0.3, 0.32, "#FFFFFF")
                ovale(3.0 * s, -9.0, 0.7, 0.44, rgba("#FF7E6E", 150))

    # 1.7 -- Le kookaburra sur l'eucalyptus ------------------------------------

    def fleur_gommier(x, y, r):
        """Pompon rouge d'eucalyptus."""
        for k in range(18):
            a = math.radians(20 * k)
            xb, yb = x + r * math.cos(a), y + r * math.sin(a)
            ligne(x, y, xb, yb, "#F2304E", 0.3)
            ovale(xb, yb, 0.22, 0.22, "#FFE26E")
        ovale(x, y, 0.36 * r, 0.36 * r, "#C2D27A")

    def eucalyptus():
        branche(
            [(104, 21.0), (96, 24.6), (88, 25.4), (81, 24.0)],
            (1.3, 1.0, 0.8, 0.3),
            "#7E4E5E",
            "#D2A29E",
            "#FFE2CE",
            5,
        )
        branche(
            [(99, 23.4), (95, 27.6), (89, 30.4)],
            (0.7, 0.5, 0.2),
            "#7E4E5E",
            "#D2A29E",
            "#FFE2CE",
            6,
        )
        alea = random.Random(10)
        tons = (("#2E7E6A", "#5EB28E"), ("#3E8E62", "#8ECE8E"), ("#1E6E5E", "#4EA282"))
        for x, y, a, l in (
            (81.6, 24.0, 160, 5.4),
            (82.4, 24.4, 112, 6.0),
            (84.6, 25.0, 82, 6.2),
            (86.8, 25.4, 104, 5.4),
            (89.6, 30.2, 128, 5.0),
            (90.6, 29.8, 88, 5.6),
            (93.0, 28.8, 70, 5.4),
            (95.0, 27.4, 98, 6.0),
            (98.0, 25.0, 74, 6.6),
            (100.4, 23.4, 104, 6.0),
            (99.0, 22.8, -58, 6.4),
            (101, 21.6, -96, 6.8),
        ):
            c, v = alea.choice(tons)
            with repere(x, y, 1, a):
                remplir(
                    trace((0, 0), (0.4 * l, -1.5, l, 0.5), (0.45 * l, 0.75, 0, 0)),
                    degrade(0, -1, 0, 0.8, v, c),
                )
                courbe(0, 0, 0.45 * l, -0.4, 0.94 * l, 0.42, rgba("#FFFFFF", 110), 0.14)
        fleur_gommier(97.6, 27.6, 1.9)
        fleur_gommier(82.6, 26.0, 1.6)

    def kookaburra():
        """Hilare, le bec grand ouvert, une aile sur le ventre. Origine aux pattes, tourné vers la gauche."""
        creme, brun, bleu = "#FFF6E6", "#6E4636", "#3EB6E2"
        queue = trace(
            (2.4, -2.6),
            (5.4, 1.6, 6.6, 7.4),
            (4.4, 8.4, 3.0, 7.8),
            (1.8, 3.0, 0.4, -1.0),
        )
        remplir(queue, degrade(0, -2, 0, 8, "#C2623E", "#8E3E32"))
        with decoupe(queue):
            for k in range(4):
                ligne(0, 1.6 + 1.9 * k, 8, 0.4 + 1.9 * k, "#3E2230", 0.6)
        remplir(
            trace(
                (0.6, -13.0),
                (4.6, -12.0, 5.6, -6.4),
                (5.4, -3.0, 3.4, -1.4),
                (3.4, -8.0, 0.6, -13.0),
            ),
            brun,
        )
        corps = trace(
            *lisser(
                [
                    (-3.4, -9.6),
                    (-5.0, -5.6),
                    (-3.8, -1.6),
                    (-0.4, -0.2),
                    (3.0, -1.6),
                    (4.8, -5.4),
                    (4.2, -9.6),
                    (2.0, -12.4),
                    (-1.6, -12.4),
                    (-3.4, -9.6),
                ],
                8,
            )
        )
        remplir(corps, degrade(-5, 0, 5, 0, "#FFFFFF", creme, "#D2B6AE"))
        for d in (-1.4, 0.8):
            ligne(d, -0.6, d - 0.4, 0.8, "#8E6E5E", 0.6)
            for u in (-0.8, 0, 0.8):
                ligne(d - 0.4, 0.7, d - 0.4 + u, 1.3, "#8E6E5E", 0.42)
        # Aile du fond levée, tête renversée
        with repere(-1.4, -13.2, 0.94, 16):
            remplir(
                trace(
                    (-2.6, 2.2),
                    (-5.0, -2.0, -2.6, -4.6),
                    (0.4, -7.0, 3.6, -4.6),
                    (5.8, -2.0, 3.8, 2.0),
                    (0.6, 4.4, -2.6, 2.2),
                ),
                degrade(-4, -5, 4, 2, "#FFFFFF", creme),
            )
            remplir(
                trace(
                    (-1.6, -5.4),
                    (1.2, -7.0, 3.8, -4.4),
                    (5.4, -2.2, 4.4, 0.4),
                    (3.0, -3.6, -1.6, -5.4),
                ),
                brun,
            )
            remplir(
                trace(
                    (-2.6, -1.6),
                    (0.6, -2.4, 4.9, -0.2),
                    (4.6, 1.0),
                    (0.6, -0.8, -2.6, -0.6),
                ),
                brun,
            )
            remplir(
                trace(
                    (-2.4, -1.4),
                    (-6.0, -2.0, -7.8, -3.4),
                    (-5.2, 0.2, -6.4, 3.4),
                    (-4.6, 3.2, -2.2, 2.4),
                ),
                "#C21E46",
            )
            remplir(
                trace((-2.6, 0.6), (-5.0, 0.4, -5.9, 1.8), (-4.8, 2.8, -2.4, 2.2)),
                "#FF7E8E",
            )
            remplir(
                trace(
                    (-2.4, -2.6),
                    (-6.0, -5.0, -10.4, -5.2),
                    (-10.6, -4.6),
                    (-6.6, -2.2, -2.8, -0.8),
                ),
                degrade(0, -5, 0, -1, "#7E6A72", "#3E2E3E"),
            )
            remplir(
                trace(
                    (-2.6, 1.8),
                    (-5.4, 2.6, -8.4, 5.2),
                    (-8.2, 5.8),
                    (-4.8, 5.0, -1.6, 3.4),
                ),
                degrade(0, 2, 0, 5.4, "#FFDCB2", "#D29E7E"),
            )
            courbe(-2.2, -2.2, -1.0, -3.8, 0.4, -2.2, "#1E1420", 0.6)
        # Aile du dessus, main sur le ventre
        aile = trace(
            *lisser(
                [
                    (2.0, -11.6),
                    (4.8, -8.6),
                    (4.4, -4.6),
                    (0.6, -3.2),
                    (-3.2, -4.4),
                    (-3.0, -6.0),
                    (0.4, -6.2),
                    (1.0, -9.0),
                    (2.0, -11.6),
                ],
                8,
            )
        )
        remplir(aile, degrade(0, -12, 0, -3, brun, "#8E5E46"))
        with decoupe(aile):
            for k in range(5):
                ovale(3.6 - 1.2 * k, -7.8 + 0.7 * k, 0.9, 0.5, bleu)
                courbe(
                    4.4 - 1.5 * k,
                    -5.8,
                    3.6 - 1.5 * k,
                    -4.4,
                    2.6 - 1.5 * k,
                    -3.2,
                    rgba("#FFE6CE", 150),
                    0.24,
                )

    def etincelles(x, y):
        """Choc des deux entêtés, au bout des nez."""
        for a, l in ((-88, 3.0), (-122, 2.4), (92, 2.4), (58, 1.8)):
            u, w = math.cos(math.radians(a)), math.sin(math.radians(a))
            p = trace(
                (x + 2.6 * u, y + 2.6 * w),
                (x + (2.6 + l) * u, y + (2.6 + l) * w),
                ferme=False,
            )
            trait(p, "#7E2E6E", 0.84)
            trait(p, "#FFFFFF", 0.4)

    # 1.8 -- Frise et drapeau --------------------------------------------------

    def frise():
        """Mimosa doré et feuilles longues, vert et or."""
        painter.fillRect(
            QRectF(-1, 92.9, 102, 8), degrade(0, 93, 0, 100, "#1E6E56", "#0E4E46")
        )
        alea = random.Random(20)
        for k in range(-1, 12):
            x = 9.0 * k + 3.0
            for s in (-1, 1):
                with repere(x + 4.6, 96.6, 1, 90 + 62 * s):
                    remplir(
                        trace((0, 0), (1.6, -1.5, 4.8, 0.3), (1.8, 0.8, 0, 0)),
                        "#5EB27E" if s > 0 else "#8ECE8E",
                    )
            for u, w, r in (
                (-1.9, 0.6, 1.25),
                (1.7, 0.9, 1.2),
                (-0.7, -1.2, 1.3),
                (1.4, -1.0, 1.15),
                (0, 0.6, 1.5),
            ):
                ovale(
                    x + u,
                    96.6 + w,
                    r,
                    r,
                    radial(
                        x + u - 0.3 * r,
                        96.6 + w - 0.4 * r,
                        1.4 * r,
                        "#FFF6A2",
                        "#FFD23E",
                        "#E29E1E",
                    ),
                )
                if detail:
                    for _ in range(12):
                        a = alea.uniform(0, 2 * math.pi)
                        ovale(
                            x + u + r * math.cos(a),
                            96.6 + w + r * math.sin(a),
                            0.2,
                            0.2,
                            "#FFE26E",
                        )
        ligne(-1, 92.9, 101, 92.9, "#FFD23E", 0.7)

    def drapeau():
        """Union Jack, étoile du Commonwealth et Croix du Sud."""
        l, h = 22.4, 11.2
        with cadre_drapeau(l, h):
            remplir(rect(0, 0, l, h), "#012169")
            union_jack(l / 2, h / 2, "#012169", "#E4002B")
            remplir(etoile(l / 4, 0.75 * h, 0.15 * h, 4 / 9, 7), "#FFFFFF")
            for fx, fy in (
                (3 / 4, 5 / 6),
                (5 / 8, 7 / 16),
                (3 / 4, 1 / 6),
                (31 / 36, 89 / 240),
            ):
                remplir(etoile(fx * l, fy * h, h / 14, 4 / 9, 7), "#FFFFFF")
            remplir(etoile(0.8 * l, 13 / 24 * h, h / 24), "#FFFFFF")

    # 1.9 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        uluru()
        baie()
        pont()
        pylone(5.6)
        pylone(94.4)
        with repere(17.4, 80.6, 1.0):
            couvert()
            crocodile()
        with repere(54.0, 81.0, 0.92):
            opera()
        recif()
        for x, e, g in ((90.2, 0.8, 3), (84.6, 0.9, 2), (78.4, 1.0, 1)):
            poussin(x, e, g)
        with repere(61.8, haut(61.8) - 1.4):
            emeu()
        quokka(12.4, 0.86)
        koala(24.6, 37.4, 0.86)
        with repere(40.6, haut(40.6) - 1.1):
            kangourou()
        bras_koala(24.6, 37.4, 0.86)
        ronflements(19.0, 28.6)
        etincelles(50.6, 13.2)
        eucalyptus()
        with repere(92.0, 23.6, 0.98):
            kookaburra()
        assombrir_bords("#6E1E4E", 40)
        frise()
        drapeau()
    finally:
        painter.restore()
