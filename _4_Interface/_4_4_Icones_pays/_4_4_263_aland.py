################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.263 – Åland                                                              #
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


def draw_aland_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    Nuit de la Saint-Jean aux îles Åland : on danse autour du grand mât fleuri
    pendant qu'un pygargue à queue blanche emporte un brochet. Le quatre-mâts
    Pommern rentre au port de Mariehamn dans le soleil de minuit, devant le château
    de Kastelholm, un moulin et des cabanes rouges ; un cerf élaphe et des coucous
    en fleur bordent le pré, sur une frise tissée aux couleurs de l'archipel.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (39.0, 45.0)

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

    # 1.2 -- Ciel et archipel --------------------------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 62),
            degrade(
                0,
                0,
                0,
                56,
                "#2A3E9A",
                "#5E62C4",
                "#B87ECC",
                "#F79AA2",
                "#FFC47E",
                "#FFE9A4",
            ),
        )
        halo(*SOLEIL, 52, 34, "#FFE9A0", 225)
        rayons(*SOLEIL, 30, 116, "#FFF2C0", 40)
        etoiles(20, 14, random.Random(1921))
        ovale(*SOLEIL, 5.4, 5.4, "#FFFCEA")
        alea = random.Random(34)
        for x, y, l, h in ((38, 11, 12, 2.6), (61, 27, 10, 2.0), (8, 31, 9, 2.0)):
            nuage(x, y, l, h, "#FFE4CE", "#FFB6A8", "#7E6EC0", alea, 26)

    def ile(x, y, l, h, graine, c=("#6E5E9E", "#4A4686", "#8E76AE")):
        """Îlot de granit rose coiffé de pins et de bouleaux."""
        alea = random.Random(graine)
        foret = QPainterPath()
        n = max(6, int(l * 1.5))
        for i in range(n):
            t = i / (n - 1)
            px = x - l * 0.44 + l * 0.88 * t
            hh = h * (0.45 + 0.55 * math.sin(math.pi * t)) * alea.uniform(0.7, 1.1)
            foret.addPath(trace((px - 0.62, y), (px, y - hh), (px + 0.62, y)))
        remplir(foret, c[1])
        remplir(
            trace(
                (x - l / 2, y + 0.4),
                (x - l * 0.3, y - h * 0.3, x, y - h * 0.22),
                (x + l * 0.3, y - h * 0.3, x + l / 2, y + 0.4),
            ),
            degrade(0, y - h * 0.3, 0, y + 0.4, c[0], c[2]),
        )
        ligne(x - l * 0.5, y + 0.5, x + l * 0.5, y + 0.5, rgba("#FFE9C8", 150), 0.22)

    def mer():
        alea = random.Random(6700)
        remplir(
            rect(-1, 53, 102, 22),
            degrade(0, 53, 0, 72, "#FFD9A0", "#E79AAE", "#7E76C4", "#3A5AAE"),
        )
        reflets(SOLEIL[0], 53.4, 73, ("#FFFCE4", "#FFE29A", "#FFC27E"), alea, 200, 1.5)
        vagues(54, 73, ("#FFF0D2", "#FFC4B0", "#4A56A8"), alea, 180)
        for k, (x, y, l, h) in enumerate(
            (
                (3, 54.0, 14, 3.4),
                (56, 53.6, 12, 2.6),
                (27, 53.6, 7, 1.7),
                (68, 54.4, 13, 3.6),
            )
        ):
            ile(x, y, l, h, 60 + k)
        ile(47.6, 55.6, 7, 2.6, 71, ("#5E4E8E", "#38407A", "#9E7EAE"))

    # 1.3 -- Quatre-mâts Pommern -----------------------------------------------

    def pommern(x, y, e):
        creme = ("#FFFDF2", "#FFE6C0", "#E8AE9E")
        with repere(x, y, e):
            halo(-1, 1.6, 23, 1.5, "#2A2A5E", 200)
            # Voiles carrées de trois mâts, artimon aurique
            for m, (mx, ht) in enumerate(((-13.0, 27.0), (-3.0, 28.6), (7.0, 27.4))):
                ligne(mx, -2, mx, -ht, "#5E3E3A", 0.42)
                niveaux = 6
                for k in range(niveaux):
                    b = -4.6 - (ht - 6.0) * k / niveaux
                    h = (ht - 6.0) / niveaux - 0.42
                    w1, w2 = 4.7 - 0.52 * k, 4.4 - 0.56 * k
                    voile = trace(
                        (mx - w1, b),
                        (mx - w1 - 0.4, b - h / 2, mx - w2, b - h),
                        (mx + w2, b - h),
                        (mx + w1 + 0.6, b - h / 2, mx + w1, b),
                        (mx, b - 0.9, mx - w1, b),
                    )
                    remplir(voile, degrade(mx - w1, 0, mx + w1, 0, *creme))
                    ligne(mx - w2 - 0.4, b - h, mx + w2 + 0.4, b - h, "#6E4A42", 0.22)
                    for t in (-0.4, 0.1, 0.55):
                        ligne(
                            mx + w2 * t,
                            b - h,
                            mx + w1 * t,
                            b - 0.4,
                            rgba("#C98A86", 110),
                            0.12,
                        )
            ligne(16.0, -2, 16.0, -23.0, "#5E3E3A", 0.38)
            remplir(
                trace(
                    (16.3, -4.6),
                    (16.3, -13.6),
                    (21.6, -16.4),
                    (23.8, -4.2),
                    (20, -3.8, 16.3, -4.6),
                ),
                degrade(16, 0, 24, 0, *creme),
            )
            remplir(
                trace((16.3, -14.4), (16.3, -22.0), (21.0, -17.0)),
                degrade(16, 0, 22, 0, *creme),
            )
            for a, b in (
                ((-14.0, -23.6), (-26.8, -4.8)),
                ((-13.6, -18.4), (-24.0, -4.4)),
                ((-13.4, -13.0), (-21.4, -3.8)),
            ):
                remplir(
                    trace(
                        a,
                        ((a[0] + b[0]) / 2 + 1.4, (a[1] + b[1]) / 2 + 1.8, *b),
                        (
                            (a[0] + b[0]) / 2 + 3.4,
                            (a[1] + b[1]) / 2 + 3.8,
                            a[0] + 0.2,
                            a[1] + 8.6,
                        ),
                    ),
                    degrade(-26, 0, -13, 0, *creme),
                )
            for mx, ht in ((-13, 27), (-3, 28.6), (7, 27.4)):
                for d in (-2.6, 2.6):
                    ligne(mx, -ht + 3, mx + d, -1.8, rgba("#4E3A4E", 130), 0.12)
            # Coque noire à liseré blanc
            coque = trace(
                (-28.4, -5.4),
                (-22.8, -2.9),
                (-10, -1.7, 4, -1.8),
                (14, -1.9, 21.8, -3.4),
                (21.4, -1.2, 19.0, 1.0),
                (-17.4, 1.0),
                (-20.4, -0.6, -22.2, -2.2),
            )
            remplir(coque, degrade(0, -3, 0, 1, "#3E3A5A", "#1A1A34"))
            trait(
                trace(
                    (-22.4, -2.7),
                    (-10, -1.5, 4, -1.6),
                    (14, -1.7, 21.6, -3.2),
                    ferme=False,
                ),
                "#FFF6E2",
                0.34,
            )
            remplir(rect(-17.4, 0.5, 36.6, 0.5), "#B03A44")
            for s in range(9):
                courbe(
                    -18 + 4.4 * s,
                    1.1,
                    -16 + 4.4 * s,
                    0.4,
                    -14 + 4.4 * s,
                    1.1,
                    "#FFFFFF",
                    0.24,
                )
            with repere(16.0, -23.4, 1):  # pavillon d'Åland
                remplir(rect(0.2, 0, 4.4, 2.9), "#0064AD")
                remplir(rect(1.4, 0, 0.9, 2.9), "#FFD300")
                remplir(rect(0.2, 1.0, 4.4, 0.9), "#FFD300")
                remplir(rect(1.65, 0, 0.4, 2.9), "#DA0E15")
                remplir(rect(0.2, 1.25, 4.4, 0.4), "#DA0E15")

    # 1.4 -- Rivage : château, moulin et cabanes -------------------------------

    def cote():
        alea = random.Random(1388)
        remplir(
            trace(
                (57, 70),
                (62, 61.4, 72, 60.4),
                (86, 57.6, 102, 58.6),
                (102, 76),
                (57, 76),
            ),
            degrade(0, 58, 0, 74, "#A8C46E", "#5E9A5E", "#2E6E5E"),
        )
        for _ in range(nombre(26)):
            x = alea.uniform(66, 101)
            y = 60.6 - 0.06 * (x - 66) + alea.uniform(-0.4, 1.0)
            feuillu(x, y - 1.7, 1.9, 1.7, "#2E5E5A", "#4E8A5E", "#B4C46E", alea, 0.36)

    def kastelholm(x, base, e):
        pierre = ("#FFD0B4", "#DE9A92", "#9A6A88", "#6A4E7A")
        with repere(x, base, e):
            for i, (px, l, h, t) in enumerate(
                ((-13.4, 9.6, 8.6, 5.2), (-4.0, 8.6, 14.4, 6.4), (5.2, 14.4, 9.8, 5.0))
            ):
                mur = trace((px, 1), (px + 0.3, -h), (px + l - 0.3, -h), (px + l, 1))
                remplir(mur, degrade(px, 0, px + l, 0, *pierre))
                moellons(
                    mur,
                    (px, -h, l, h + 1),
                    1.4,
                    0.8,
                    ("#FFE2CC", "#C98A8A", "#8E5E80", "#F2B49E"),
                    rgba("#6A4E7A", 90),
                    13 + i,
                    120,
                )
                toit = trace(
                    (px - 0.6, -h + 0.1),
                    (px + 1.0, -h - t),
                    (px + l - 1.0, -h - t),
                    (px + l + 0.6, -h + 0.1),
                )
                if i == 1:
                    toit = trace(
                        (px - 0.6, -h + 0.1),
                        (px + l * 0.36, -h - t),
                        (px + l * 0.64, -h - t),
                        (px + l + 0.6, -h + 0.1),
                    )
                remplir(
                    toit, degrade(px, 0, px + l, 0, "#8E7EB0", "#5A5088", "#3A3462")
                )
                with decoupe(toit):
                    for k in range(6):
                        ligne(
                            px - 1,
                            -h - k * t / 5,
                            px + l + 1,
                            -h - k * t / 5,
                            rgba("#C4B4DC", 80),
                            0.14,
                        )
                for k in range(int(l / 2.6)):
                    fx = px + 1.7 + 2.6 * k
                    for fy in (
                        (-h * 0.66, -h * 0.34)
                        if i != 1
                        else (-h * 0.78, -h * 0.5, -h * 0.22)
                    ):
                        remplir(
                            rect(fx - 0.36, fy - 0.6, 0.72, 1.2),
                            "#FFDE86" if (k + i) % 2 else "#4A3A62",
                        )
            remplir(
                trace((-0.9, 1), (-0.9, -1.8), (0.3, -3.2, 1.5, -1.8), (1.5, 1)),
                "#3E2A48",
            )

    def moulin(x, base, e):
        """Moulin-pivot en bois, familier des îles."""
        with repere(x, base, e):
            for s in (-1, 1):
                ligne(0, -4.4, s * 2.6, 0.2, "#4E3A4A", 0.6)
            ligne(0, -5, 0, 0.2, "#4E3A4A", 0.8)
            remplir(
                rect(-2.7, -11, 5.4, 6.8),
                degrade(-2.7, 0, 2.7, 0, "#E2826A", "#B03E3E", "#6E2844"),
            )
            for k in range(8):
                ligne(
                    -2.4 + 0.7 * k,
                    -11,
                    -2.4 + 0.7 * k,
                    -4.2,
                    rgba("#5E2038", 120),
                    0.12,
                )
            remplir(
                trace((-3.3, -10.8), (0, -14.0), (3.3, -10.8)),
                degrade(-3, 0, 3, 0, "#8E7EA0", "#3E3658"),
            )
            remplir(rect(-0.6, -7.6, 1.2, 1.5), "#FFF6E2")
            for k in range(4):
                with repere(0, -10.4, 1, 22 + 90 * k):
                    ligne(0, 0, 8.6, 0, "#5E4452", 0.34)
                    remplir(rect(1.8, 0.1, 6.6, 1.5), rgba("#FFF2DC", 215))
                    for j in range(6):
                        ligne(1.8 + 1.32 * j, 0.1, 1.8 + 1.32 * j, 1.6, "#8E6E72", 0.13)
            ovale(0, -10.4, 0.6, 0.6, "#4E3A4A")

    def cabane(x, base, e, l=8.0):
        """Cabane rouge de Falun aux angles blancs."""
        with repere(x, base, e):
            remplir(
                rect(0, -4.6, l, 4.8),
                degrade(0, 0, l, 0, "#D9484A", "#B02E3C", "#7E1E38"),
            )
            for k in range(int(l * 1.6)):
                ligne(0.62 * k, -4.6, 0.62 * k, 0.2, rgba("#6E1630", 110), 0.13)
            remplir(
                trace((-0.7, -4.4), (0.9, -8.0), (l - 0.9, -8.0), (l + 0.7, -4.4)),
                degrade(0, 0, l, 0, "#8E7694", "#4E4066"),
            )
            for px in (0.2, l - 0.2):
                ligne(px, -4.4, px, 0.2, "#FFF6EA", 0.42)
            for px in (l * 0.28, l * 0.72):
                remplir(rect(px - 0.8, -3.5, 1.6, 1.7), "#FFF6EA")
                remplir(rect(px - 0.55, -3.25, 0.5, 1.2), "#FFDE86")
                remplir(rect(px + 0.05, -3.25, 0.5, 1.2), "#FFDE86")
            remplir(rect(l * 0.5 - 0.55, -3.0, 1.1, 3.2), "#FFF6EA")

    def ponton():
        remplir(
            trace((58.6, 69.4), (69, 69.0), (69, 70.2), (57.6, 70.8)),
            degrade(0, 69, 0, 71, "#E2B49E", "#8E6A80"),
        )
        for k in range(5):
            ligne(59.4 + 2.2 * k, 70.2, 59.4 + 2.2 * k, 72.2, "#5E4668", 0.42)

    def pre():
        alea = random.Random(24)
        remplir(
            trace(
                (-2, 72.4),
                (16, 69.8, 34, 71.8),
                (54, 74.2, 72, 72.0),
                (88, 70.2, 102, 71.4),
                (102, 96),
                (-2, 96),
            ),
            degrade(0, 70, 0, 95, "#C8D67A", "#7EB45E", "#3E8258", "#1E5250"),
        )
        halo(40, 74, 40, 4.4, "#FFF0A4", 120)
        herbes(
            430,
            (-1, 75, 101, 94),
            3.0,
            ("#E2E694", "#6EAA56", "#2E725A", "#F6E69A"),
            alea,
            0.3,
        )
        for _ in range(nombre(40)):
            x, y = alea.uniform(0, 100), alea.uniform(77, 93)
            ovale(
                x,
                y,
                0.34,
                0.28,
                alea.choice(("#FFFFFF", "#FFD84E", "#C48AE8", "#7EA8F2")),
            )

    # 1.5 -- Mât de la Saint-Jean ----------------------------------------------

    def guirlande(x1, y1, x2, y2, creux, n, taille):
        alea = random.Random(int(x1 * 7 + y2))
        pts = lisser([(x1, y1), ((x1 + x2) / 2, (y1 + y2) / 2 + creux), (x2, y2)], n)
        pas = max(1, len(pts) // n)
        for x, y in pts[::pas]:
            ovale(x, y, taille, taille * 0.8, alea.choice(("#2E7E4E", "#5EAE5A")))
            ovale(
                x + alea.uniform(-0.3, 0.3),
                y - 0.2,
                taille * 0.42,
                taille * 0.42,
                alea.choice(("#FFFFFF", "#FFD84E", "#F2607E", "#8EC2FF")),
            )

    def mat(x, base, e):
        """Midsommarstång d'Åland : couronnes, voiliers, vergues et pantin de girouette."""
        with repere(x, base, e):
            ovale(0, 0.3, 4.6, 1.0, rgba("#1E4A4A", 150))
            remplir(
                trace((-0.95, 0), (-0.38, -68), (0.38, -68), (0.95, 0)),
                degrade(-0.9, 0, 0.9, 0, "#FFFFFF", "#F2E2EA", "#A892B8"),
            )
            for k in range(23):  # ruban en spirale
                y = -1.4 - 2.9 * k
                w = 0.95 - 0.57 * k / 23
                remplir(
                    trace((-w, y), (w, y - 1.3), (w, y - 2.2), (-w, y - 0.9)),
                    ("#0064AD", "#DA0E15", "#FFD300")[k % 3],
                )
            for y, l in ((-24, 10.4), (-37, 8.2), (-49, 6.0)):
                ligne(-l, y, l, y, "#FFFFFF", 0.6)
                for s in (-1, 1):
                    guirlande(0, y - 7.4, s * l, y, 1.6, 15, 0.62)
                    guirlande(0, y + 0.6, s * l, y, 2.8, 12, 0.56)
                    couronne = QPainterPath()
                    couronne.addEllipse(QPointF(s * l, y + 3.0), 2.0, 2.4)
                    trait(couronne, "#2E7E4E", 0.95)
                    for k in range(9):
                        a = 2 * math.pi * k / 9
                        ovale(
                            s * l + 2.0 * math.cos(a),
                            y + 3.0 + 2.4 * math.sin(a),
                            0.38,
                            0.38,
                            ("#FFD84E", "#FFFFFF", "#F2607E")[k % 3],
                        )
                    for d in (-0.5, 0.5):
                        courbe(
                            s * l + d,
                            y + 5.4,
                            s * l + 2.4 * d,
                            y + 7.4,
                            s * l + d,
                            y + 9.2,
                            ("#0064AD", "#DA0E15")[d > 0],
                            0.36,
                        )
            for s in (-1, 1):  # petits voiliers au bout de la vergue haute
                with repere(s * 4.0, -57, 1, 0, s):
                    ligne(-4.0, 0, 0, 0, "#FFFFFF", 0.42)
                    remplir(
                        trace((-1.7, 0), (1.7, 0), (1.1, 1.1), (-1.1, 1.1)), "#DA0E15"
                    )
                    remplir(trace((0, -0.2), (0, -3.6), (1.7, -0.2)), "#FFFDF2")
                    remplir(
                        trace((-0.25, -0.2), (-0.25, -3.0), (-1.4, -0.2)), "#FFD300"
                    )
            # Soleil de lattes puis pantin « fäktargubbe »
            for k in range(12):
                plume(0, -63, 30 * k, 2.7, 0.42, ("#FFD300", "#FFFFFF")[k % 2])
            ovale(0, -63, 0.95, 0.95, "#DA0E15")
            with repere(0, -68, 1):
                for s in (-1, 1):
                    ligne(s * 0.35, -2.0, s * 0.9, 0, "#1E3E7E", 0.62)
                    courbe(
                        s * 0.7,
                        -4.0,
                        s * 2.6,
                        -4.6,
                        s * 3.2,
                        -6.4 if s > 0 else -2.4,
                        "#0064AD",
                        0.6,
                    )
                    with repere(
                        s * 3.3, -6.8 if s > 0 else -2.0, 1, -60 if s > 0 else 120
                    ):
                        remplir(
                            trace((-1.4, -0.5), (1.4, -0.7), (1.4, 0.7), (-1.4, 0.5)),
                            "#FFFDF2",
                        )
                remplir(
                    trace((-0.95, -4.4), (0.95, -4.4), (0.7, -1.8), (-0.7, -1.8)),
                    "#0064AD",
                )
                ovale(0, -5.3, 0.8, 0.9, "#F6CFAE")
                remplir(rect(-1.1, -6.2, 2.2, 0.34), "#1E1E3A")
                remplir(rect(-0.66, -7.6, 1.32, 1.5), "#1E1E3A")

    def visage(x, y, blond, sens):
        ovale(x, y, 1.75, 2.05, "#FAD9BC")
        for s in (-0.6, 0.6):
            ovale(x + s + 0.25 * sens, y - 0.1, 0.22, 0.26, "#2A2A4E")
            ovale(x + s * 1.7 + 0.2 * sens, y + 0.65, 0.42, 0.28, rgba("#F2707E", 120))
        courbe(
            x - 0.55 + 0.25 * sens,
            y + 0.85,
            x + 0.25 * sens,
            y + 1.45,
            x + 0.55 + 0.25 * sens,
            y + 0.85,
            "#C8404E",
            0.25,
        )
        remplir(
            trace(
                (x - 1.9, y + 0.3),
                (x - 2.1, y - 2.5, x, y - 2.5),
                (x + 2.1, y - 2.5, x + 1.9, y + 0.3),
                (x + 1.4, y - 1.2, x, y - 1.2),
                (x - 1.4, y - 1.2, x - 1.9, y + 0.3),
            ),
            blond,
        )

    def couronne_fleurs(x, y, l=1.95):
        for k in range(9):
            t = k / 8
            px, py = x - l + 2 * l * t, y - 1.1 - 0.9 * math.sin(math.pi * t)
            ovale(px, py, 0.44, 0.4, "#2E8A52")
            ovale(px, py - 0.14, 0.28, 0.28, ("#FFFFFF", "#FFD84E", "#F2607E")[k % 3])

    def danseuse(x, y, e, sens, jupe="#C8283E", blond="#F2C46A"):
        with repere(x, y, e, 0, sens):
            ovale(0, 0.3, 6.4, 0.9, rgba("#1E4A4A", 140))
            for px, py in ((-1.5, -0.2), (2.6, -0.7)):
                ligne(px * 0.8, -3, px, py, "#FFFFFF", 0.95)
                ovale(px + 0.5, py, 1.1, 0.48, "#241E3A")
            robe = trace(
                (-1.9, -11.4),
                (-4.4, -6.6, -7.4, -3.2),
                (-3.4, -1.2, 0.6, -1.9),
                (3.6, -1.3, 6.4, -2.2),
                (4.2, -7, 1.9, -11.4),
            )
            remplir(
                robe,
                degrade(
                    -7,
                    0,
                    7,
                    0,
                    mix(jupe, "#FFFFFF", 0.2),
                    jupe,
                    mix(jupe, "#2A1240", 0.42),
                ),
            )
            with decoupe(robe):  # rayures du costume
                for k in range(-5, 6):
                    courbe(
                        k * 0.34,
                        -11.4,
                        k * 0.72,
                        -7,
                        k * 1.36,
                        -1,
                        ("#FFD84E", "#FFFFFF", "#2E62B4")[k % 3],
                        0.3,
                    )
            tablier = trace(
                (-1.0, -11.2),
                (-1.9, -6.6, -2.6, -3.0),
                (0, -2.0, 2.4, -2.8),
                (2.0, -7, 1.3, -11.2),
            )
            remplir(tablier, degrade(-2, 0, 2, 0, "#FFFFFF", "#E9DCEC"))
            for pts in (
                [(-1.7, -16.2), (-5.0, -15.2), (-8.2, -17.0)],
                [(1.7, -16.2), (5.0, -15.2), (8.2, -17.0)],
            ):
                remplir(
                    ruban(lisser(pts, 7), (1.35, 1.35, 0.75)),
                    degrade(0, -18, 0, -14, "#FFFFFF", "#DCCFE4"),
                )
                ovale(*pts[2], 0.66, 0.66, "#FAD9BC")
            remplir(
                trace(
                    (-2.0, -17.0),
                    (0, -16.2, 2.0, -17.0),
                    (1.9, -13.6, 1.8, -11.0),
                    (0, -10.4, -1.8, -11.0),
                    (-1.9, -13.6, -2.0, -17.0),
                ),
                degrade(-2, 0, 2, 0, "#2E62B4", "#1E3E7E"),
            )
            remplir(trace((-0.8, -16.8), (0.8, -16.8), (0, -13.6)), "#FFFFFF")
            remplir(rect(-0.6, -18.2, 1.2, 1.7), "#EEBE9A")
            courbe(1.4, -20, 3.4, -18, 2.4, -14.8, blond, 0.95)
            visage(0, -19.8, blond, sens)
            couronne_fleurs(0, -19.8)

    def danseur(x, y, e, sens):
        with repere(x, y, e, 0, sens):
            ovale(0, 0.3, 4.4, 0.8, rgba("#1E4A4A", 140))
            for pts in (
                [(-0.9, -8), (-1.4, -4), (-1.8, -0.4)],
                [(0.9, -8), (3.2, -5.4), (2.8, -1.6)],
            ):
                remplir(ruban(lisser(pts, 6), (1.35, 1.05, 0.7)), "#FFFFFF")
                ovale(pts[2][0] + 0.5, pts[2][1] + 0.2, 1.15, 0.52, "#241E3A")
            for s in (-1, 1):
                remplir(
                    trace(
                        (s * 0.1, -9.6),
                        (s * 1.9, -9.6),
                        (s * 2.1, -5.4),
                        (s * 0.7, -5.2),
                    ),
                    "#E2C44E",
                )
            for pts in (
                [(-1.9, -15.6), (-5.0, -14.8), (-8.0, -16.8)],
                [(1.9, -15.6), (5.0, -14.8), (8.0, -16.8)],
            ):
                remplir(ruban(lisser(pts, 7), (1.4, 1.3, 0.75)), "#FFFFFF")
                ovale(*pts[2], 0.68, 0.68, "#FAD9BC")
            remplir(
                trace(
                    (-2.3, -16.4),
                    (0, -15.4, 2.3, -16.4),
                    (2.2, -12, 2.1, -9.0),
                    (0, -8.4, -2.1, -9.0),
                    (-2.2, -12, -2.3, -16.4),
                ),
                degrade(-2, 0, 2, 0, "#2E62B4", "#1E3266"),
            )
            for k in range(4):
                ovale(0, -14.8 + 1.5 * k, 0.24, 0.24, "#FFD84E")
            remplir(rect(-0.6, -17.6, 1.2, 1.6), "#EEBE9A")
            visage(0, -19.2, "#B8783E", sens)
            remplir(
                trace(
                    (-2.1, -20.0),
                    (-1.6, -22.4, 0.3, -22.2),
                    (2.0, -22.0, 1.9, -20.2),
                    (0, -20.9, -2.1, -20.0),
                ),
                "#C8283E",
            )

    # 1.6 -- Pygargue à queue blanche et brochet -------------------------------

    def brochet(x, y, e, angle):
        with repere(x, y, e, angle):
            for a, b, c in (
                ((4.8, -1.3), (6.8, -3.4, 8.2, -2.4), (7.8, -0.9)),
                ((4.6, 1.3), (6.4, 3.4, 7.8, 2.4), (7.6, 0.9)),
            ):
                remplir(trace(a, b, c), "#E27A3E")
            corps = trace(
                (-9.6, 0.1),
                (-7.0, -0.7),
                (-4.4, -2.1, 0, -1.9),
                (5, -1.8, 9.0, -0.6),
                (12.6, -2.6),
                (11.4, 0),
                (12.6, 2.6),
                (9.0, 0.6),
                (5, 1.9, 0, 1.9),
                (-4.4, 2.1, -7.0, 0.8),
                (-9.6, 0.5),
            )
            remplir(corps, degrade(0, -2, 0, 2, "#3E6E4E", "#8EAE5A", "#FFF2C8"))
            with decoupe(corps):
                for i in range(15):
                    for j in range(3):
                        ovale(
                            -3.4 + 0.92 * i,
                            -1.1 + 0.8 * j + 0.2 * (i % 2),
                            0.36,
                            0.2,
                            "#EEF2A8",
                        )
                courbe(-4.4, -2, -3.4, 0, -4.4, 2, "#2E5240", 0.3)
            courbe(-9.4, 0.3, -7.6, 0.2, -6.2, 0.7, "#2E4A3A", 0.2)
            ovale(-5.8, -0.6, 0.42, 0.42, "#FFD84E")
            ovale(-5.8, -0.6, 0.22, 0.22, "#101418")

    def aile(axe, n, longueur, a1, a2, tons):
        """Aile déployée : rémiges digitées, deux rangs de couvertures et bord d'attaque."""
        pts = lisser(axe, 12)
        m = len(pts) - 1
        for i in range(n):
            t = i / (n - 1)
            px, py = pts[int(t * m)]
            plume(
                px,
                py,
                a1 + (a2 - a1) * t**1.4,
                longueur * (0.78 + 0.3 * t - 0.1 * (i % 2) * (t > 0.6)),
                1.4 - 0.4 * t,
                tons[i % 2],
                rgba("#E2C4B4", 100),
            )
        for r, (lg, w) in enumerate(((0.52, 1.3), (0.32, 1.1))):
            for i in range(n - 3):
                t = i / (n - 1)
                px, py = pts[int(t * m)]
                plume(
                    px,
                    py,
                    a1 + (a2 - a1) * t**1.4,
                    longueur * lg,
                    w,
                    (tons[2], tons[3])[(i + r) % 2],
                    rgba("#FFE9D2", 110),
                )
        remplir(
            ruban(pts, (1.9, 1.7, 1.2, 0.35)),
            degrade(0, axe[-1][1], 0, axe[0][1], tons[2], tons[4], tons[3]),
        )

    def pygargue(x, y, e):
        tons = ("#3E2E3E", "#54404A", "#8E6E62", "#6E5450", "#C4A284")
        with repere(x, y, e):
            aile(
                [(1.0, -2.0), (8, -9.0), (16, -14.0), (25, -15.0)],
                21,
                9.6,
                78,
                12,
                ("#33263A", "#463542", "#755A58", "#5C4649", "#9E7E70"),
            )
            for i in range(8):  # queue blanche en coin
                a = 6 + 5.6 * (i - 3.5)
                plume(
                    8.0,
                    2.6,
                    a,
                    10.4 - 0.5 * abs(i - 3.5),
                    1.25,
                    ("#FFFFFF", "#EADFEA")[i % 2],
                    "#B8A8C4",
                )
            corps = trace(
                (-8.6, -3.4),
                (-6, -6.4, -1, -5.0),
                (5, -3.4, 10.0, 1.2),
                (10.4, 3.4, 8.0, 4.4),
                (1, 5.8, -4.6, 2.6),
                (-8.0, 0.4, -8.6, -3.4),
            )
            remplir(corps, degrade(0, -6, 0, 5, "#A88672", "#6E5450", "#3E2E3E"))
            with decoupe(corps):
                for j in range(4):
                    for i in range(9):
                        plume(
                            -7.4 + 1.9 * i + 0.9 * (j % 2),
                            -4.2 + 2.0 * j + 0.42 * i,
                            24,
                            2.9,
                            0.85,
                            mix(
                                ("#C4A284", "#8E6E62", "#6E5450", "#54404A")[j],
                                "#FFFFFF",
                                0.08 * (i % 2),
                            ),
                            rgba("#2E1E2E", 110),
                        )
            for px in (1.4, 3.6):  # culottes et serres
                remplir(
                    trace(
                        (px - 1.6, 2.4),
                        (px + 1.6, 2.6),
                        (px + 0.9, 6.0),
                        (px - 0.6, 6.0),
                    ),
                    "#5C4649",
                )
                ligne(px + 0.1, 5.6, px, 7.6, "#FFC83E", 0.95)
            brochet(2.4, 9.0, 1.0, 8)
            for px in (1.5, 3.7):
                for d in (-0.95, 0, 0.95):
                    courbe(px, 7.4, px + d * 1.1, 7.8, px + d, 9.4, "#FFC83E", 0.52)
                    ligne(px + d, 9.2, px + d * 0.8, 10.1, "#241A2E", 0.32)
            tete = trace(
                (-6.4, -5.6),
                (-8.6, -7.4, -11.4, -6.6),
                (-13.6, -5.8, -13.4, -3.8),
                (-13.0, -2.0, -10.6, -1.7),
                (-7.8, -0.8, -6.0, 0.2),
                (-4.6, -2.8, -6.4, -5.6),
            )
            remplir(tete, degrade(0, -7, 0, 0, "#FFF6E4", "#E9D2B4", "#B08E78"))
            with decoupe(tete):
                pelage(
                    [(-11.4, -4.6), (-8.6, -3.6), (-6, -2.6)],
                    3.0,
                    1.3,
                    1.4,
                    0.6,
                    ("#FFFFFF", "#A88672"),
                    0.16,
                    9,
                    70,
                )
            remplir(
                trace(
                    (-12.6, -5.8),
                    (-14.8, -6.4, -17.0, -5.0),
                    (-18.4, -3.8, -17.6, -1.6),
                    (-16.4, -3.0, -14.6, -2.8),
                    (-12.6, -2.6),
                ),
                degrade(0, -6, 0, -2, "#FFE45E", "#F2A82E"),
            )
            courbe(-12.6, -3.7, -14.8, -3.9, -16.4, -3.4, "#A85E1E", 0.24)
            ovale(-14.6, -4.9, 0.3, 0.2, "#8E4E1E")
            ovale(-11.4, -4.7, 0.72, 0.68, "#FFE45E")
            ovale(-11.5, -4.7, 0.38, 0.4, "#140E1A")
            ligne(-12.5, -5.7, -10.4, -5.6, "#5C4649", 0.42)
            aile(
                [(-1.0, -3.0), (0.6, -13.0), (5.0, -21.0), (13.0, -26.6)],
                22,
                11.0,
                62,
                -14,
                tons,
            )

    # 1.7 -- Cerf élaphe -------------------------------------------------------

    def cerf(x, y, e, sens):
        roux, clair, sombre = "#B8623A", "#EEA868", "#6E3234"
        with repere(x, y, e, 0, sens):
            ovale(0, 0.4, 12, 1.1, rgba("#1E4A4A", 150))
            for pts in (
                [(-5.4, -11), (-6.0, -6.4), (-5.2, 0)],
                [(5.0, -11), (5.6, -5.8), (5.2, 0)],
            ):
                remplir(ruban(lisser(pts, 7), (1.9, 0.8, 0.62)), sombre)
                ovale(pts[2][0], -0.2, 0.85, 0.6, "#2A1A26")
            for pts in (
                [(-7.2, -12), (-9.4, -6.8), (-8.4, 0)],
                [(6.8, -11.6), (7.8, -6), (7.6, 0)],
            ):
                remplir(
                    ruban(lisser(pts, 7), (2.7, 0.98, 0.7)),
                    degrade(0, -12, 0, 0, roux, mix(roux, "#FFE2B4", 0.3)),
                )
                ovale(pts[2][0], -0.2, 0.95, 0.66, "#2A1A26")
            for s, d in ((-1, 0.9), (1, 0)):  # ramure
                c = "#8E6650" if d else "#D2A67E"
                base = (12.0 + d, -26.6)
                perche = lisser(
                    [
                        base,
                        (10.4 + 3.4 * d, -31.4),
                        (11.4 + 5.6 * d, -36.0),
                        (15.0 + 5.4 * d, -39.6),
                    ],
                    9,
                )
                remplir(ruban(perche, (0.62, 0.52, 0.42, 0.14)), c)
                for t, dx, dy in (
                    (0.06, 4.0, -1.8),
                    (0.3, 4.2, -2.6),
                    (0.55, 4.0, -3.0),
                    (0.74, 0.4, -4.4),
                ):
                    px, py = perche[int(t * (len(perche) - 1))]
                    k = 1 - 0.36 * d
                    courbe(
                        px,
                        py,
                        px + dx * 0.7 * k,
                        py + 0.2,
                        px + dx * k,
                        py + dy,
                        c,
                        0.52,
                    )
            corps = trace(
                (-9.8, -13.6),
                (-9.8, -18.2, -5.4, -18.4),
                (0, -18.2, 4.4, -18.2),
                (7.4, -19.2, 9.4, -23.4),
                (10.4, -26.8, 12.6, -27.0),
                (15.0, -26.8, 16.4, -24.8),
                (18.6, -22.9),
                (18.8, -21.6, 17.4, -21.4),
                (14.6, -21.4),
                (13.4, -20.4, 12.4, -16.6),
                (11.0, -11.6, 7.6, -9.6),
                (2, -9.2, -3.4, -10.4),
                (-8.6, -9.4, -9.8, -13.6),
            )
            remplir(corps, degrade(-4, -9, 4, -26, sombre, roux, clair))
            with decoupe(corps):
                pelage(
                    [(-8, -14), (0, -14), (7, -14)],
                    4.4,
                    1.3,
                    -1.4,
                    0.2,
                    (clair, sombre),
                    0.13,
                    7,
                    110,
                )
                pelage(
                    [(8.4, -14), (10, -18), (11.4, -22)],
                    3.0,
                    1.5,
                    -0.3,
                    1.6,
                    (sombre, clair),
                    0.18,
                    8,
                    70,
                )
                halo(-9.4, -14.4, 2.2, 2.8, "#FFE9CC", 190)
            remplir(
                trace((-9.4, -16.6), (-11.0, -15.6, -10.6, -13.2), (-9.2, -14)),
                "#FFE2B4",
            )
            remplir(
                trace(
                    (11.0, -26.2), (8.2, -28.4, 6.8, -27.2), (8.0, -25.0, 10.8, -24.9)
                ),
                degrade(7, 0, 11, 0, roux, clair),
            )
            ovale(14.4, -24.9, 0.56, 0.52, "#140E14")
            ovale(14.6, -25.1, 0.18, 0.18, "#FFFFFF")
            ovale(18.2, -22.3, 0.68, 0.6, "#241620")
            courbe(17.8, -21.5, 16.6, -21.6, 15.6, -22.2, sombre, 0.2)

    # 1.8 -- Coucous des prés et frise tissée ----------------------------------

    def coucou(x, pied, h, sens, graine):
        """Primevère officinale : ombelle de clochettes jaunes penchées."""
        alea = random.Random(graine)
        for a, l in ((-150, 4.6), (-30, 4.6), (-118, 4.0), (-62, 4.0)):
            feuille(x, pied, a, l, 1.05, "#4E9A56", "#BEE08A")
        tx, ty = x + 0.5 * sens, pied - h
        courbe(x, pied, x - 0.4 * sens, pied - h / 2, tx, ty, "#A8CE86", 0.52)
        for dx, dy, a in (
            (-1.3, -1.7, 118),
            (1.5, -1.8, 58),
            (0.2, -2.3, 84),
            (-2.7, -0.4, 128),
            (2.9, -0.5, 50),
            (-1.1, 0.7, 104),
            (1.3, 0.8, 74),
        ):
            dx += alea.uniform(-0.25, 0.25) + 0.4 * sens
            dy += alea.uniform(-0.3, 0.3)
            courbe(
                tx, ty, tx + dx * 0.6, ty + dy - 1.0, tx + dx, ty + dy, "#A8CE86", 0.27
            )
            with repere(tx + dx, ty + dy, 0.95, a):
                remplir(
                    trace(
                        (-0.1, -0.2),
                        (0.4, -0.75, 1.7, -0.62),
                        (1.7, 0.62),
                        (0.4, 0.75, -0.1, 0.2),
                    ),
                    degrade(0, -0.7, 0, 0.7, "#EEF6C2", "#9EC06E"),
                )
                for d in (-0.72, 0.72, 0):  # corolle à lobes échancrés
                    remplir(
                        trace(
                            (1.5, d * 0.5 - 0.28),
                            (2.2, d - 0.62, 2.7, d - 0.34),
                            (2.5, d),
                            (2.7, d + 0.34),
                            (2.2, d + 0.62, 1.5, d * 0.5 + 0.28),
                        ),
                        "#FFD81E" if d else "#FFE95E",
                    )
                ovale(2.05, 0, 0.2, 0.2, "#F28A1E")

    def frise():
        remplir(rect(-1, 94.4, 102, 7), "#0064AD")
        for y, c, h in (
            (94.4, "#FFD300", 0.62),
            (95.2, "#DA0E15", 0.3),
            (99.0, "#DA0E15", 0.3),
            (99.5, "#FFD300", 0.7),
        ):
            remplir(rect(-1, y, 102, h), c)
        for i in range(15):
            x = 7.0 * i + 1
            for a, c in ((1.55, "#FFD300"), (1.0, "#DA0E15"), (0.45, "#FFFDF2")):
                remplir(
                    trace((x - a, 97.2), (x, 97.2 - a), (x + a, 97.2), (x, 97.2 + a)), c
                )
            for s in (-1, 1):
                trait(
                    trace(
                        (x + 3.5 + s * 1.5, 95.9),
                        (x + 3.5, 97.2),
                        (x + 3.5 + s * 1.5, 98.5),
                        ferme=False,
                    ),
                    "#FFFDF2",
                    0.42,
                )

    # 1.9 -- Drapeau -----------------------------------------------------------

    def drapeau():
        l, h = 20.0, 13.08
        u = l / 52
        with cadre_drapeau(15.9, 10.4):
            painter.scale(10.4 / h, 10.4 / h)
            painter.fillRect(QRectF(0, 0, l, h), QColor("#0064AD"))
            for c, w in (("#FFD300", 10), ("#DA0E15", 4)):
                painter.fillRect(QRectF((21 - w / 2) * u, 0, w * u, h), QColor(c))
                painter.fillRect(QRectF(0, (17 - w / 2) * u, l, w * u), QColor(c))

    def bandeau(x, y, l, h, couleur):
        painter.fillRect(QRectF(x, y, l, h), QColor(couleur))

    def finlande(l, h):
        """Drapeau finlandais."""
        bandeau(0, 0, l, h, "#FFFFFF")
        bandeau(5 * h / 11, 0, 3 * h / 11, h, "#002F6C")
        bandeau(0, 4 * h / 11, l, 3 * h / 11, "#002F6C")

    def drapeau_national():
        """Drapeau de l'État dont dépend le territoire, à côté du sien."""
        l, h = 17.02, 10.4
        with cadre_drapeau(l, h, 21.5):
            finlande(l, h)

    # 1.10 -- Composition ------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        mer()
        pommern(24, 62.6, 0.86)
        cote()
        moulin(68.6, 62.0, 0.74)
        kastelholm(87, 61.6, 0.92)
        ponton()
        cabane(66.4, 69.4, 0.8)
        cabane(75.4, 70.6, 0.9, 9.0)
        volee(((8, 40, 0.6), (12, 38, 0.45), (55, 40, 0.45)), "#4E3E7E")
        pre()
        mat(52, 85.0, 0.98)
        danseur(37.6, 86.4, 0.74, 1)
        danseuse(66.4, 86.4, 0.74, -1, "#2E7E6E", "#C98A4A")
        danseuse(44.6, 90.6, 0.86, 1)
        danseuse(59.4, 90.6, 0.86, -1, "#D2466E")
        pygargue(82, 33.6, 0.94)
        cerf(14.6, 91.4, 0.9, 1)
        for x, p, h, s, g in (
            (80, 94.4, 9.4, -1, 1),
            (88, 94.6, 12.6, 1, 2),
            (95.6, 94.6, 10.4, -1, 3),
            (29.6, 94.6, 6.8, 1, 4),
            (3.4, 94.6, 6.4, 1, 5),
        ):
            coucou(x, p, h, s, g)
        frise()
        assombrir_bords("#1E1A5E", 90)
        drapeau()
        drapeau_national()
    finally:
        painter.restore()
