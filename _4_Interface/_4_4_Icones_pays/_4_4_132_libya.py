################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.132 – Libye                                                              #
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


def draw_libya_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    Crépuscule sur le Sahara libyen : un mouflon à manchettes, le « waddan », domine
    une paroi peinte de l'Acacus tandis qu'un Touareg conduit son dromadaire vers le
    lac de Gaberoun, au pied des dunes d'Oubari. L'arc de Septime Sévère de Leptis
    Magna s'élève au bord de la Méditerranée ; un rameau de grenadier fleurit
    au-dessus d'une frise de motifs amazighs.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (36.0, 33.0)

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

    def etoiles(n, bas, alea):
        """Ciel étoilé, plus clairsemé vers l'horizon."""
        for _ in range(nombre(n)):
            x, y = alea.uniform(0, 100), bas * alea.random() ** 1.4
            r = alea.uniform(0.07, 0.2) if alea.random() < 0.9 else 0.3
            ovale(
                x,
                y,
                r,
                r,
                rgba(
                    alea.choice(("#FFFFFF", "#FFF1CE", "#CFE3FF")),
                    (1 - 0.75 * y / bas) * alea.uniform(120, 255),
                ),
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

    def palmier(
        x,
        pied,
        hx,
        hy,
        e,
        graine,
        tons,
        tronc=("#5A3F3E", "#C98F6E"),
        jour="#E8C878",
        noix="#8A5A36",
    ):
        """Cocotier : stipe courbe annelé, palmes retombantes, noix."""
        axe = lisser([(x, pied), (x + (hx - x) * 0.25, (pied + hy) / 2), (hx, hy)], 9)
        remplir(ruban(axe, (0.75 * e, 0.42 * e)), tronc[0])
        remplir(ruban(axe, (0.75 * e, 0.42 * e), -1, -0.2), tronc[1])
        anneaux = QPainterPath()
        for px, py in axe[1::2]:
            anneaux.moveTo(px - 0.5 * e, py)
            anneaux.lineTo(px + 0.5 * e, py + 0.12)
        trait(anneaux, rgba(tronc[0], 170), 0.14)
        alea = random.Random(graine)
        for dx, dy in (
            (-7, 3.4),
            (-7.4, -1),
            (-4.4, -4.4),
            (0.4, -5.4),
            (4.8, -4.2),
            (7.6, -0.6),
            (6.6, 3.8),
            (-3, 5.2),
            (3.4, 5.6),
        ):
            nervure = trace(
                (hx, hy),
                (
                    hx + dx * e * 0.5,
                    hy + min(0, dy) * e - 2.8 * e,
                    hx + dx * e,
                    hy + dy * e,
                ),
                ferme=False,
            )
            couleur = alea.choice(tons)
            n = 15 if detail else 8
            folioles = (QPainterPath(), QPainterPath())
            for i in range(1, n):
                p = nervure.pointAtPercent(i / n)
                for s in (0, 1):
                    folioles[s].moveTo(p)
                    folioles[s].lineTo(
                        p.x() + (2 * s - 1) * 0.8 * e + dx * 0.08 * e,
                        p.y() + 2.1 * e * (1 - i / n * 0.45),
                    )
            trait(folioles[0], couleur, 0.36 * e)
            trait(folioles[1], mix(couleur, jour, 0.4), 0.36 * e)
            trait(nervure, mix(couleur, jour, 0.5), 0.26 * e)
        if noix:
            for ox, oy in ((-0.7, 0.6), (0.6, 0.8), (0, 1.3)):
                ovale(hx + ox * e, hy + oy * e, 0.62 * e, 0.68 * e, noix)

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

    # 1.2 -- Ciel, mer et dunes ------------------------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 60),
            degrade(0, 0, 0, 56, "#2E2E8E", "#7E4EB4", "#E2668E", "#FF9E6A", "#FFD68A"),
        )
        halo(*SOLEIL, 50, 36, "#FFE48E", 225)
        rayons(*SOLEIL, 30, 118, "#FFF2BE", 40)
        etoiles(18, 13, random.Random(1951))
        ovale(*SOLEIL, 5.8, 5.8, "#FFF9DC")
        alea = random.Random(3)
        for x, y, l, h in ((44, 11, 12, 2.4), (88, 13, 11, 2.3), (10, 29, 9, 1.8)):
            nuage(x, y, l, h, "#FFD8BE", "#FF9E96", "#7E4EA8", alea, 26)

    def mer():
        alea = random.Random(146)
        remplir(
            rect(34, 52.4, 67, 11),
            degrade(0, 52, 0, 61, "#FFC48E", "#8E86C8", "#3E5EAE"),
        )
        vagues(53, 60, ("#FFE9CC", "#B8B4E6", "#2E4A9A"), alea, 80, 40, 101)

    def dune(points, base, jour, ombre, graine):
        """Dune à crête vive : versant éclairé, versant d'ombre et rides de vent."""
        alea = random.Random(graine)
        crete = lisser(points, 8)
        forme = trace((points[0][0], base), *crete, (points[-1][0], base))
        remplir(forme, degrade(0, min(y for _, y in crete), 0, base, *jour))
        i = min(range(len(crete)), key=lambda k: crete[k][1])
        x, y = crete[i]
        with decoupe(forme):
            d = base - y
            remplir(
                trace(
                    (x, y - 0.2),
                    *crete[i:],
                    (points[-1][0], base),
                    (x + 0.5 * d, base),
                    (x - 0.42 * d, y + 0.72 * d, x + 0.42 * d, y + 0.42 * d, x, y - 0.2)
                ),
                degrade(x, 0, points[-1][0], 0, *ombre),
            )
            for _ in range(nombre((points[-1][0] - points[0][0]) * 1.5)):
                px, py = alea.uniform(points[0][0], points[-1][0]), alea.uniform(
                    y + 3, base
                )
                l = alea.uniform(2, 6)
                courbe(
                    px,
                    py,
                    px + l / 2,
                    py - 0.7,
                    px + l,
                    py + 0.1,
                    rgba(alea.choice(("#FFF2C4", "#B85A4E")), 80),
                    0.22,
                )

    def dunes():
        dune(
            [(-4, 56), (8, 48.6), (18, 43.6), (27, 48.4), (42, 55), (54, 57)],
            66,
            ("#FFC886", "#F29A5E"),
            ("#B8587A", "#D9785E"),
            1,
        )
        dune(
            [(-8, 64), (0, 56.4), (7, 53.0), (17, 58), (30, 62), (44, 63)],
            78,
            ("#FFB66E", "#E2824E"),
            ("#A84A6E", "#C8644E"),
            2,
        )
        dune(
            [(26, 65), (40, 60), (49, 57.6), (60, 60.6), (74, 62), (102, 61)],
            82,
            ("#FFCE92", "#F2A464"),
            ("#D27A72", "#E9A06E"),
            3,
        )

    def lac():
        alea = random.Random(27)
        eau = trace(
            (2, 68.6),
            (12, 65.6, 26, 66.2),
            (42, 66.6, 47, 68.8),
            (44, 72.8, 28, 73.2),
            (8, 73.8, 2, 68.6),
        )
        trait(eau, "#8EA85E", 1.2)
        remplir(eau, degrade(0, 66, 0, 73, "#FFC49A", "#8E7EC0", "#2E5E9E"))
        with decoupe(eau):
            reflets(SOLEIL[0], 66.4, 73, ("#FFFDE6", "#FFE2A0"), alea, 60, 1.0)
            vagues(66.6, 73, ("#FFE9D2", "#4E6EB4"), alea, 50, 2, 47)
        for x, p, hx, hy, e in (
            (5.4, 68.4, 4.0, 55.6, 0.44),
            (9.0, 67.8, 10.8, 53.0, 0.5),
            (44.6, 68.8, 46.6, 57.4, 0.42),
            (15.0, 66.8, 14.8, 57.8, 0.36),
        ):
            palmier(
                x,
                p,
                hx,
                hy,
                e,
                int(x * 10),
                ("#2E5E52", "#4E8A56", "#7EAE5E"),
                ("#4E3240", "#A86E5A"),
                "#FFCE8A",
                "#C85A2E",
            )
        for _ in range(nombre(70)):
            x = alea.choice((alea.uniform(1, 13), alea.uniform(36, 48)))
            y = 68.8 + alea.uniform(-0.8, 0.8)
            ligne(
                x,
                y,
                x + alea.uniform(-0.4, 0.4),
                y - alea.uniform(1.2, 2.8),
                alea.choice(("#5E8A52", "#A8BE6A", "#3E6E52")),
                0.24,
            )

    # 1.3 -- Arc de Septime Sévère ---------------------------------------------

    def arc_severe(x, base, e):
        """Tétrapyle de Leptis Magna, vu d'angle : face au jour et face à l'ombre."""
        jour, moyen, nuit = "#FFE2B0", "#E9AE82", "#8E5A78"
        with repere(x, base, e):
            halo(0, 0.6, 20, 1.6, "#6E3A4E", 190)
            for k in range(3):
                remplir(
                    trace(
                        (-15.6 + 0.8 * k, 1.0 - 0.9 * k),
                        (0, 2.0 - 0.9 * k),
                        (15.0 - 0.8 * k, 0.6 - 0.9 * k),
                        (15.0 - 0.8 * k, -0.3 - 0.9 * k),
                        (0, 1.0 - 0.9 * k),
                        (-15.6 + 0.8 * k, 0.1 - 0.9 * k),
                    ),
                    (moyen, "#F2C496", jour)[k],
                )
            for s, l, tons in (
                (-1, 13.4, (jour, "#FFD29A", moyen)),
                (1, 12.6, ("#C8867E", "#A86E80", nuit)),
            ):

                def p(
                    u, v
                ):  # u = distance à l'arête, v = hauteur ; fuite vers l'horizon
                    k = 1 - 0.012 * u
                    return (s * u, -v * k - 0.045 * u)

                face = trace(p(0, 0), p(0, 27.6), p(l, 27.6), p(l, 0))
                remplir(
                    face,
                    degrade(0, 0, s * l, 0, tons[1], tons[0] if s < 0 else tons[2]),
                )
                with decoupe(face):
                    for v in range(1, 14):
                        ligne(*p(0, 2 * v), *p(l, 2 * v), rgba("#7E4A5E", 60), 0.14)
                    alea = random.Random(8 + s)
                    for _ in range(nombre(36)):
                        u, v = alea.uniform(0, l), alea.uniform(0, 27)
                        ligne(*p(u, v), *p(u, v + 1.6), rgba("#7E4A5E", 60), 0.14)
                # Baie en plein cintre
                u1, u2 = l * 0.30, l * 0.80
                um = (u1 + u2) / 2
                baie = trace(
                    p(u1, 0),
                    p(u1, 12.6),
                    (*p(u1 + 0.1, 17.6), *p(um, 17.8)),
                    (*p(u2 - 0.1, 17.6), *p(u2, 12.6)),
                    p(u2, 0),
                )
                trait(baie, tons[0] if s < 0 else "#D9A092", 1.2)
                remplir(
                    baie,
                    (
                        degrade(0, -18, 0, 0, "#4E2A5E", "#8E4A6E", "#D97E6E")
                        if s < 0
                        else degrade(0, -18, 0, 0, "#3A2050", "#6E3A66")
                    ),
                )
                for u in (l * 0.07, l * 0.93):  # colonnes engagées
                    (x1, y1), (x2, y2) = p(u, 0.4), p(u, 18.6)
                    remplir(
                        trace(
                            (x1 - 0.85, y1),
                            (x2 - 0.7, y2),
                            (x2 + 0.7, y2),
                            (x1 + 0.85, y1),
                        ),
                        degrade(
                            x1 - 0.85,
                            0,
                            x1 + 0.85,
                            0,
                            *(
                                (jour, "#FFF2D2", moyen)
                                if s < 0
                                else ("#D9A092", "#B87A82", nuit)
                            )
                        ),
                    )
                    remplir(
                        trace(
                            (x2 - 0.7, y2),
                            (x2 - 1.25, y2 - 1.7),
                            (x2 + 1.25, y2 - 1.7),
                            (x2 + 0.7, y2),
                        ),
                        jour if s < 0 else "#D9A092",
                    )
                # Entablement, frontons brisés, attique
                for v, h, c in (
                    (20.6, 1.0, jour),
                    (22.2, 0.6, "#FFF2D2"),
                    (27.6, 1.1, jour),
                ):
                    c = c if s < 0 else "#C88A88"
                    (x1, y1), (x2, y2) = p(-0.0, v), p(l + 0.7, v)
                    remplir(trace((x1, y1), (x2, y2), (x2, y2 - h), (x1, y1 - h)), c)
                for u in (l * 0.05, l * 0.75):
                    a, b, c = (
                        p(u, 22.6),
                        p(u + l * 0.22, 22.6),
                        p(u + (l * 0.20 if u > l / 2 else l * 0.02), 26.4),
                    )
                    remplir(trace(a, c, b), "#FFF2D2" if s < 0 else "#D9A092")
                for k in range(9):
                    q = p(l * (0.08 + 0.105 * k), 19.6)
                    ovale(q[0], q[1], 0.36, 0.42, rgba("#7E4A5E", 150))
            ligne(0, 1.0, 0, -28.6, "#FFF6DC", 0.32)

    def colonnade():
        for k in range(5):
            x = 80.6 + 4.4 * k
            h = (9.0, 14.6, 15.4, 11.0, 16.2)[k]
            remplir(
                rect(x - 0.95, 71.4 - h, 1.9, h),
                degrade(x - 0.95, 0, x + 0.95, 0, "#FFE2B0", "#E9AE82", "#8E5A78"),
            )
            remplir(rect(x - 1.4, 70.8, 2.8, 1.0), "#FFE2B0")
            if h > 14:
                remplir(
                    trace(
                        (x - 0.95, 71.4 - h),
                        (x - 1.6, 69.6 - h),
                        (x + 1.6, 69.6 - h),
                        (x + 0.95, 71.4 - h),
                    ),
                    "#FFF2D2",
                )

    # 1.4 -- Sable et caravane -------------------------------------------------

    def sable():
        alea = random.Random(97)
        remplir(
            trace(
                (-2, 72.6),
                (18, 71.0, 38, 74.6),
                (62, 78.6, 102, 70.6),
                (102, 96),
                (-2, 96),
            ),
            degrade(0, 71, 0, 95, "#FFD092", "#EE9E5E", "#C86E4E", "#8E4452"),
        )
        for _ in range(nombre(160)):
            x, y = alea.uniform(-2, 100), alea.uniform(74, 94)
            l = alea.uniform(2, 7)
            courbe(
                x,
                y,
                x + l / 2,
                y - 0.8,
                x + l,
                y,
                rgba(alea.choice(("#FFEBC0", "#A84E4E")), 95),
                0.26,
            )

    def dromadaire(x, y, e):
        robe, clair, sombre = "#E2B07E", "#FFE4BC", "#9E6652"
        with repere(x, y, e):
            halo(0, 0.6, 17, 1.4, "#6E2E46", 200)
            for pts in (
                [(-6.6, -14), (-7.4, -7), (-5.6, -0.4)],
                [(8.4, -14), (9.6, -7.6), (7.4, -0.4)],
            ):
                remplir(ruban(lisser(pts, 7), (2.6, 1.3, 1.0)), sombre)
                ovale(pts[2][0] - 0.3, -0.2, 1.3, 0.6, "#6E4246")
            courbe(12.4, -20, 14.4, -16, 13.4, -11.6, robe, 0.6)
            ovale(13.4, -10.8, 0.62, 1.3, sombre)
            corps = trace(
                (-9.6, -17.6),
                (-8.0, -22.6, -3.4, -22.6),
                (-0.8, -29.0, 3.0, -29.2),
                (6.4, -28.4, 8.4, -22.8),
                (13.0, -21.6, 13.0, -16.4),
                (11.6, -12.4, 5.4, -12.6),
                (0, -11.0, -5.4, -11.6),
                (-9.6, -12.8, -9.6, -17.6),
            )
            remplir(corps, degrade(0, -28, 0, -11, clair, robe, sombre))
            for pts in (
                [(-7.6, -14.6), (-9.6, -7.6), (-8.8, -0.4)],
                [(10.2, -16), (11.6, -8.6), (10.6, -0.4)],
            ):
                remplir(
                    ruban(lisser(pts, 7), (3.4, 1.5, 1.15)),
                    degrade(0, -15, 0, 0, robe, clair),
                )
                ovale(pts[2][0] - 0.4, -0.2, 1.5, 0.7, "#7E4E4A")
            cou = trace(
                (-7.0, -21.6),
                (-11.4, -19.4, -13.6, -23.4),
                (-15.0, -27.2, -14.6, -32.6),
                (-14.2, -35.0, -12.0, -34.6),
                (-11.4, -30.4, -11.2, -26.4),
                (-10.8, -23.6, -8.0, -24.4),
                (-5.6, -23.4),
                (-5.0, -14.6),
                (-9.0, -14.8, -9.8, -18.4),
            )
            remplir(cou, degrade(-15, 0, -5, 0, clair, robe))
            for k in range(8):
                courbe(
                    -14.6 + 0.24 * k,
                    -28 + 0.95 * k,
                    -14.9 + 0.3 * k,
                    -26.6 + 0.9 * k,
                    -14.2 + 0.4 * k,
                    -25.4 + 0.9 * k,
                    sombre,
                    0.3,
                )
            tete = trace(
                (-11.6, -34.4),
                (-12.4, -37.4, -15.0, -36.8),
                (-18.0, -36.2, -20.0, -34.0),
                (-21.0, -32.6, -19.8, -31.8),
                (-17.4, -31.4, -15.4, -32.0),
                (-12.8, -31.4, -11.6, -34.4),
            )
            remplir(tete, degrade(-20, 0, -12, 0, clair, robe))
            remplir(
                trace(
                    (-12.6, -36.4),
                    (-11.4, -38.6, -10.8, -37.2),
                    (-11.2, -36.0, -12.2, -35.4),
                ),
                robe,
            )
            ovale(-15.0, -34.9, 0.55, 0.5, "#241018")
            ovale(-15.15, -35.1, 0.17, 0.17, "#FFFFFF")
            courbe(-15.9, -35.6, -15.0, -36.1, -14.1, -35.4, sombre, 0.26)
            ovale(-19.4, -33.6, 0.34, 0.24, "#5E2E36")
            courbe(-19.8, -32.4, -18.0, -32.5, -16.6, -33.2, "#5E2E36", 0.2)
            # Selle, sacs brodés et pompons
            tapis = trace(
                (-2.6, -24.4),
                (3.0, -30.6, 7.8, -24.4),
                (9.0, -16.6),
                (3, -14.6, -3.6, -16.6),
            )
            remplir(tapis, degrade(0, -29, 0, -15, "#E23E4E", "#A81E46"))
            with decoupe(tapis):
                for k, c in enumerate(("#FFD26A", "#1E3E8E", "#FFF2DC", "#2E8A7E")):
                    courbe(
                        -5,
                        -23.6 + 2.2 * k,
                        3,
                        -21.6 + 2.2 * k,
                        10,
                        -23.6 + 2.2 * k,
                        c,
                        0.72,
                    )
            for k in range(13):
                px = -3.4 + 1.0 * k
                ligne(
                    px,
                    -16.4 + 1.0 * math.sin(math.pi * k / 12),
                    px,
                    -14.4 + 1.0 * math.sin(math.pi * k / 12),
                    ("#FFD26A", "#1E3E8E", "#FFF2DC")[k % 3],
                    0.36,
                )
            remplir(
                trace(
                    (-0.4, -27.6),
                    (0.6, -33.4),
                    (1.5, -33.4),
                    (1.4, -29.6),
                    (5.0, -29.4),
                    (6.0, -33.0),
                    (7.2, -32.6),
                    (6.4, -26.6),
                ),
                degrade(0, -33, 0, -27, "#8E3A2E", "#5E2430"),
            )
            for a, b in (
                ((-19.0, -34.6), (-17.6, -31.6)),
                ((-13.6, -36.8), (-13.0, -32.0)),
                ((-18.4, -33.4), (-13.0, -34.2)),
            ):
                ligne(*a, *b, "#C8264E", 0.42)
            for k in range(4):
                ovale(
                    -13.9 + 0.5 * k,
                    -25.6 + 1.1 * k,
                    0.52,
                    0.66,
                    ("#FFD26A", "#1E8E9E", "#E23E4E", "#FFF2DC")[k],
                )

    def touareg(x, y, e):
        indigo, nuit, peau = "#2E3EA8", "#1A1E5E", "#A86A4A"
        with repere(x, y, e):
            halo(0, 0.4, 6.4, 1.0, "#6E2E46", 200)
            for px in (-1.2, 1.3):
                ovale(px - 0.4, 0, 1.3, 0.5, "#8E4A2E")
            robe = trace(
                (-2.9, -21),
                (0, -22, 2.9, -21),
                (4.2, -13, 5.2, -1.2),
                (0, 0.6, -5.4, -1.2),
                (-4.4, -13, -2.9, -21),
            )
            remplir(robe, degrade(-5, 0, 5, 0, "#6E86EA", indigo, nuit))
            with decoupe(robe):
                for t in (-2.4, -0.6, 1.4, 3.0):
                    courbe(t * 0.6, -20, t * 1.1, -10, t * 1.7, 0, rgba(nuit, 130), 0.3)
                remplir(
                    trace(
                        (-1.7, -20.4),
                        (1.5, -20.4),
                        (1.7, -14.4),
                        (0, -13.0),
                        (-1.9, -14.4),
                    ),
                    "#FFFFFF",
                )
                for k in range(4):
                    courbe(
                        -1.2,
                        -19.2 + 1.3 * k,
                        0,
                        -18.4 + 1.3 * k,
                        1.1,
                        -19.2 + 1.3 * k,
                        "#FFD26A",
                        0.24,
                    )
            trait(
                trace((2.7, -20.4), (0, -14, -3.6, -9.4), ferme=False), "#C8264E", 0.72
            )
            for pts in (
                [(-2.7, -20.2), (-5.8, -16.0), (-6.2, -11.6)],
                [(2.7, -20.2), (6.4, -18.4), (8.6, -20.8)],
            ):
                remplir(
                    ruban(lisser(pts, 7), (2.2, 2.5, 2.5)),
                    degrade(0, -21, 0, -11, "#6E86EA", indigo),
                )
                ovale(pts[2][0], pts[2][1] + 0.2, 0.85, 0.85, peau)
            # Takouba au fourreau
            with repere(-4.2, -8.4, 1, 64):
                remplir(
                    rect(-4.6, -0.5, 13.0, 1.0),
                    degrade(0, -0.5, 0, 0.5, "#E23E4E", "#7E1636"),
                )
                for k in range(4):
                    remplir(rect(-3.6 + 3.2 * k, -0.6, 0.7, 1.2), "#FFD26A")
                remplir(rect(-5.4, -1.4, 0.8, 2.8), "#FFE2A4")
                remplir(rect(-7.6, -0.36, 2.4, 0.72), "#3A1E2E")
            ligne(-6.4, -26.4, -6.0, 0.2, "#7E4A32", 0.5)
            # Chèche
            voile = trace(
                (-2.9, -22.4),
                (-3.2, -26.0, -2.6, -28.0),
                (0, -29.6, 2.6, -28.0),
                (3.2, -26.0, 2.9, -22.4),
                (2.2, -19.4, 0, -18.4),
                (-2.2, -19.4, -2.9, -22.4),
            )
            remplir(voile, degrade(-3, 0, 3, 0, "#8E9EF2", "#3E4EBE", nuit))
            remplir(
                trace(
                    (-2.0, -25.2),
                    (0, -26.2, 2.0, -25.2),
                    (2.0, -23.9),
                    (0, -23.3, -2.0, -23.9),
                ),
                peau,
            )
            for s in (-0.9, 0.9):
                ovale(s, -24.6, 0.34, 0.3, "#1A0E14")
                courbe(s - 0.55, -25.2, s, -25.6, s + 0.55, -25.2, "#1A0E14", 0.27)
            turban = trace(
                (-2.8, -25.4),
                (-4.0, -27.6, -3.0, -29.6),
                (0, -32.0, 3.0, -29.6),
                (4.0, -27.6, 2.8, -25.4),
                (0, -27.2, -2.8, -25.4),
            )
            remplir(turban, degrade(-4, 0, 4, 0, "#8E9EF2", "#3E4EBE", nuit))
            for k in range(4):
                courbe(
                    -3.4 + 0.2 * k,
                    -26.6 - 0.9 * k,
                    0,
                    -28.4 - 0.8 * k,
                    3.4 - 0.2 * k,
                    -26.8 - 0.8 * k,
                    rgba("#C4CEFF", 150),
                    0.24,
                )
            for k in range(4):
                courbe(
                    -2.4,
                    -22.6 + 0.9 * k,
                    0,
                    -21.4 + 0.9 * k,
                    2.4,
                    -22.6 + 0.9 * k,
                    rgba(nuit, 140),
                    0.24,
                )

    # 1.5 -- Paroi de l'Acacus et mouflon à manchettes -------------------------

    def paroi():
        alea = random.Random(12000)
        roc = trace(
            (61.4, 96),
            (62.0, 90),
            (60.6, 85.6),
            (64.4, 82.6),
            (65.2, 79.0),
            (71.4, 77.6),
            (77, 75.8),
            (86, 76.4),
            (93, 74.6),
            (102, 75.6),
            (102, 96),
        )
        remplir(roc, degrade(62, 78, 100, 96, "#FFC88E", "#D9824E", "#8E4452"))
        with decoupe(roc):
            for _ in range(nombre(26)):
                x, y = alea.uniform(60, 98), alea.uniform(76, 94)
                l = alea.uniform(3, 9)
                remplir(
                    trace(
                        (x, y),
                        (x + l, y + alea.uniform(-0.8, 0.8)),
                        (x + l * 0.8, y + alea.uniform(1, 2.4)),
                        (x + l * 0.1, y + alea.uniform(0.8, 2)),
                    ),
                    rgba(alea.choice(("#FFE2B4", "#A84E4A", "#F2A66A")), 70),
                )
            for _ in range(nombre(10)):
                x, y = alea.uniform(62, 98), alea.uniform(77, 86)
                trait(
                    trace(
                        *zigzag(
                            x,
                            y,
                            x + alea.uniform(-3, 3),
                            y + alea.uniform(5, 9),
                            6,
                            0.5,
                            alea,
                        ),
                        ferme=False
                    ),
                    rgba("#5E2436", 130),
                    0.2,
                )
        # Peintures : girafe, danseurs et bovidé
        ocre, blanc = "#A82E2A", "#FFF6E2"
        with repere(73.4, 92.6, 0.82):
            for px, d in ((-2.4, -0.4), (-1.2, 0.2), (1.8, -0.2), (3.0, 0.4)):
                ligne(px, -4, px + d, 0, ocre, 0.55)
            remplir(
                trace(
                    (-3.4, -5.6),
                    (-2.4, -7.0),
                    (1.0, -7.4),
                    (3.0, -13.6),
                    (2.8, -14.8),
                    (5.6, -14.2),
                    (5.4, -13.4),
                    (4.2, -13.2),
                    (3.4, -6.4),
                    (2.8, -3.8),
                    (-3.0, -3.8),
                ),
                ocre,
            )
            for px, py in (
                (-2, -5),
                (-0.4, -6),
                (1, -5),
                (2.0, -7.4),
                (2.8, -9.6),
                (3.2, -11.8),
                (2.4, -4.8),
            ):
                ovale(px, py, 0.4, 0.4, blanc)
            courbe(-3.4, -5.6, -5.2, -5.4, -5.2, -3.4, ocre, 0.34)
        for x, s in ((82, 1), (87.4, -1), (92.8, 1)):
            with repere(x, 91.6, 0.8, 0, s):
                ovale(0, -7.4, 0.85, 0.85, blanc)
                for pts in (
                    [(0, -6.6), (0.2, -3.4)],
                    [(0.2, -3.4), (-1.6, -1.8), (-1.4, 0)],
                    [(0.2, -3.4), (2.0, -2.0), (3.2, -0.8)],
                    [(0, -5.8), (-2.2, -6.4), (-3.0, -8.2)],
                    [(0, -5.8), (2.2, -5.0), (3.4, -6.4)],
                ):
                    trait(trace(*pts, ferme=False), blanc, 0.72)
                ligne(3.0, -8.6, 4.0, -4.0, blanc, 0.3)

    def mouflon(x, y, e):
        roux, clair, sombre = "#C8804E", "#F6CC96", "#7E4238"
        alea = random.Random(6)
        with repere(x, y, e):
            halo(1, 0.4, 12, 1.0, "#5E2436", 210)
            for pts in (
                [(-4.6, -9), (-3.6, -5), (-4.4, -0.2)],
                [(7.6, -9), (9.2, -5), (7.6, -0.2)],
            ):
                remplir(ruban(lisser(pts, 7), (2.4, 1.2, 0.95)), sombre)
                ovale(pts[2][0] - 0.3, -0.1, 0.95, 0.55, "#2A1420")
            courbe(10.8, -15.4, 13.0, -14.0, 12.4, -10.6, sombre, 1.1)
            corps = trace(
                (-8.6, -14.0),
                (-8.6, -19.0, -4.0, -18.6),
                (2, -17.2, 7.2, -18.0),
                (11.8, -17.4, 11.4, -12.4),
                (10.6, -8.0, 6.0, -8.4),
                (0, -7.0, -4.6, -8.0),
                (-8.6, -9.6, -8.6, -14.0),
            )
            remplir(corps, degrade(0, -19, 0, -7, clair, roux, "#A8623E", "#F6CC96"))
            with decoupe(corps):
                pelage(
                    [(-4, -14), (3, -13), (9, -13)],
                    3.8,
                    1.2,
                    1.0,
                    0.4,
                    (clair, sombre),
                    0.12,
                    5,
                    120,
                )
            for pts, l in (
                ([(-6.8, -11), (-7.6, -5.6), (-7.0, -0.2)], (3.4, 1.4, 1.05)),
                (
                    [(9.0, -12), (8.0, -7.0), (10.6, -4.0), (10.0, -0.2)],
                    (4.8, 2.8, 1.3, 1.05),
                ),
            ):
                ovale(pts[0][0], pts[0][1], l[0] / 2, l[0] / 2, roux)
                remplir(
                    ruban(lisser(pts, 7), l), degrade(0, -12, 0, 0, roux, roux, clair)
                )
                ovale(pts[-1][0] - 0.35, -0.1, 1.05, 0.62, "#2A1420")
            cou = trace(
                (-4.4, -18.4),
                (-6.6, -22.6, -9.4, -23.6),
                (-12.8, -22.0, -12.4, -17.6),
                (-11.4, -13.4, -8.8, -11.6),
                (-5.4, -11.8, -4.4, -18.4),
            )
            remplir(cou, degrade(-12, 0, -4, 0, clair, roux))
            # Manchettes : longue frange de la gorge aux genoux
            for k in range(64):
                t = k / 63
                px, py = -12.2 + 5.0 * t, -20.4 + 10.4 * t
                courbe(
                    px,
                    py,
                    px - 0.8 + alea.uniform(-0.4, 0.4),
                    py + 2.6,
                    px - 0.2 + alea.uniform(-0.9, 0.7),
                    py + 5.0 + alea.uniform(-0.8, 1.0),
                    (clair, "#E2A868", roux, "#FFE9C4")[k % 4],
                    0.42,
                )
            for k in range(22):
                px = -8.4 + 0.14 * k
                courbe(
                    px,
                    -8.4 + 0.08 * k,
                    px - 0.4,
                    -6,
                    px - 0.3 + alea.uniform(-0.4, 0.4),
                    -2.8 + alea.uniform(-0.6, 0.6),
                    (clair, "#E2A868", roux)[k % 3],
                    0.36,
                )
            # Tête et cornes
            for d, c in ((0.9, ("#7E5A4E", "#5E3E42")), (0, ("#E2C09A", "#A87E66"))):
                corne = lisser(
                    [
                        (-10.4 + d, -25.0),
                        (-8.6 + d * 1.6, -30.6),
                        (-2.6 + d * 1.6, -31.6),
                        (0.8 + d, -27.0),
                        (-0.6 + d * 0.6, -23.6),
                    ],
                    9,
                )
                forme = ruban(corne, (2.7, 2.6, 2.2, 1.4, 0.3))
                remplir(forme, degrade(-10, -31, 0, -24, *c))
                with decoupe(forme):
                    for i in range(3, len(corne) - 3, 2):
                        (ax, ay), (bx, by) = corne[i], corne[i + 1]
                        r = math.hypot(bx - ax, by - ay) or 1
                        nx, ny = -(by - ay) / r * 1.5, (bx - ax) / r * 1.5
                        ligne(
                            ax - nx,
                            ay - ny,
                            ax + nx,
                            ay + ny,
                            rgba("#4E2A34", 130),
                            0.2,
                        )
            remplir(
                trace(
                    (-8.8, -23.6),
                    (-6.0, -25.4, -4.6, -23.6),
                    (-6.4, -22.2, -8.6, -22.4),
                ),
                roux,
            )
            tete = trace(
                (-8.4, -22.2),
                (-8.6, -25.4, -11.4, -25.4),
                (-13.8, -24.8, -15.4, -21.4),
                (-17.0, -19.0, -16.4, -17.8),
                (-15.4, -16.8, -13.6, -17.4),
                (-10.8, -18.0, -8.4, -22.2),
            )
            remplir(tete, degrade(-16, 0, -8, 0, clair, "#E2A068", roux))
            ovale(-12.2, -22.9, 0.72, 0.62, "#FFCE5E")
            remplir(rect(-12.75, -23.05, 1.1, 0.3), "#1A0E14")
            courbe(-13.2, -23.6, -12.2, -24.1, -11.2, -23.4, sombre, 0.27)
            ovale(-16.2, -18.7, 0.36, 0.28, "#3A1A22")
            courbe(-16.0, -17.6, -14.8, -17.8, -13.8, -18.6, "#5E2E30", 0.22)

    # 1.6 -- Grenadier et frise amazighe ---------------------------------------

    def fleur_grenadier(x, y, r, angle):
        with repere(x, y, 1, angle):
            for a, l in ((-34, 1.0), (34, 1.0), (-16, 1.15), (16, 1.15), (0, 1.2)):
                plume(
                    0,
                    0,
                    a,
                    r * l,
                    r * 0.36,
                    ("#FF6E3E", "#FF8E4E", "#F2502E")[abs(a) % 3],
                    "#C83426",
                )
            remplir(
                trace(
                    (-r * 0.75, -r * 0.24),
                    (-r * 0.1, -r * 0.52, r * 0.55, -r * 0.42),
                    (r * 0.36, 0),
                    (r * 0.55, r * 0.42),
                    (-r * 0.1, r * 0.52, -r * 0.75, r * 0.24),
                ),
                degrade(0, -r * 0.4, 0, r * 0.4, "#E23A2E", "#A81E2E"),
            )
            for k in (-0.3, 0, 0.3):
                ovale(r * (0.7 + 0.1 * abs(k)), k * r, 0.2, 0.2, "#FFE27E")

    def grenadier():
        branche(
            [(-3, 95), (4, 89.6), (11, 87.6), (17.6, 83.6)],
            (1.7, 1.1, 0.8, 0.4),
            "#5E3A3E",
            "#9A6A52",
            "#D9A87E",
            8,
        )
        for x, y, a, l in (
            (2, 91, -70, 5.4),
            (6, 89, -118, 5.2),
            (9.4, 88, -48, 5.4),
            (12.6, 87, 30, 5.2),
            (15, 85.4, -112, 4.6),
            (17.6, 83.6, -40, 4.8),
            (17.2, 84, 24, 4.4),
            (4, 90, 40, 4.6),
        ):
            feuille(x, y, a, l, 0.75, "#3E8A4E", "#B4DC7E")
        fleur_grenadier(8.0, 83.4, 3.0, -76)
        fleur_grenadier(17.8, 88.4, 2.7, 40)
        with repere(1.4, 84.4, 1):  # grenade ouverte
            ovale(0, 0, 3.1, 3.0, "#C8263A")
            halo(-1.0, -1.0, 1.6, 1.4, "#FFB49A", 190)
            for a in (-116, -90, -64):
                plume(0, -2.6, a, 1.9, 0.5, "#A81E2E")
            ouverture = trace(
                (0.2, -1.8),
                (2.4, -0.8, 1.6, 1.8),
                (0.2, 2.2, -0.6, 0.4),
                (-0.8, -1.0, 0.2, -1.8),
            )
            remplir(ouverture, "#FFE9C4")
            for px, py in (
                (0.3, -0.9),
                (1.1, -0.5),
                (0.2, 0.1),
                (1.0, 0.4),
                (0.5, 1.0),
                (1.3, 1.1),
            ):
                ovale(px, py, 0.42, 0.42, "#E2203E")
                ovale(px - 0.1, py - 0.12, 0.13, 0.13, "#FFFFFF")

    def frise():
        remplir(rect(-1, 94.2, 102, 7), "#8E2A2E")
        for y, c, h in (
            (94.2, "#FFE2A4", 0.45),
            (94.9, "#241E3E", 0.3),
            (99.2, "#241E3E", 0.3),
            (99.6, "#FFE2A4", 0.5),
        ):
            remplir(rect(-1, y, 102, h), c)
        for i in range(12):
            x = 9.1 * i + 0.4
            remplir(trace((x - 2.2, 98.9), (x, 95.4), (x + 2.2, 98.9)), "#FFE2A4")
            remplir(trace((x - 1.4, 98.6), (x, 96.4), (x + 1.4, 98.6)), "#241E3E")
            remplir(trace((x - 0.7, 98.3), (x, 97.2), (x + 0.7, 98.3)), "#F2A43E")
            cx = x + 4.55
            ligne(cx, 95.6, cx, 98.8, "#FFE2A4", 0.42)  # yaz, l'homme libre
            for v in (-1, 1):
                trait(
                    trace(
                        (cx - 1.2, 97.2 + v * 1.6),
                        (cx - 1.2, 97.2 + v * 0.6, cx, 97.2 + v * 0.5),
                        (cx + 1.2, 97.2 + v * 0.6, cx + 1.2, 97.2 + v * 1.6),
                        ferme=False,
                    ),
                    "#FFE2A4",
                    0.42,
                )

    # 1.7 -- Drapeau -----------------------------------------------------------

    def drapeau():
        l, h = 22.0, 11.0
        with cadre_drapeau(l, h):
            painter.fillRect(QRectF(0, 0, l, h), QColor("#000000"))
            painter.fillRect(QRectF(0, 0, l, h / 4), QColor("#E70013"))
            painter.fillRect(QRectF(0, h * 0.75, l, h / 4), QColor("#239E46"))
            with repere(0, 0, l / 960):
                ovale(480, 240, 60, 60, "#FFFFFF")
                ovale(492.13, 240, 52.13, 52.13, "#000000")
                remplir(
                    trace(
                        (509.2, 240),
                        (589.9, 213.8),
                        (540, 282.4),
                        (540, 197.6),
                        (589.9, 266.2),
                    ),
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
        mer()
        volee(((52, 26, 0.6), (55, 24, 0.45), (22, 30, 0.5)), "#4E2E6E")
        dunes()
        lac()
        colonnade()
        sable()
        arc_severe(64.6, 72.6, 0.96)
        dromadaire(41.0, 91.6, 0.84)
        touareg(21.8, 92.0, 0.94)
        paroi()
        mouflon(87.6, 76.8, 0.76)
        with repere(-0.6, 19.0, 0.8):
            grenadier()
        frise()
        assombrir_bords("#2A1450", 90)
        drapeau()
    finally:
        painter.restore()
