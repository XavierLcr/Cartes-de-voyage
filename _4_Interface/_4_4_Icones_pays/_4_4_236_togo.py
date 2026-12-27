################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.236 – Togo                                                               #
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


def draw_togo_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    Au Koutammakou, pays des Batammariba, les takienta de terre et leurs greniers
    coiffés de paille montent la garde sous un grand baobab. Une porteuse en wax
    croise un joueur de tambour, un touraco violet s'est posé sur une branche de
    cacaoyer et le lion des armoiries se repose dans l'herbe, au-dessus d'une
    frise tissée comme un kente éwé.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (49.0, 20.0)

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

    def brume(y, h, couleur, alpha):
        """Voile horizontal, plus dense en bas."""
        painter.fillRect(
            QRectF(-1, y, 102, h),
            degrade(0, y, 0, y + h, rgba(couleur, 0), rgba(couleur, alpha)),
        )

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

    def oeil(x, y, r, iris, cerne="#14101A"):
        ovale(x, y, r * 1.25, r * 1.2, cerne)
        ovale(x, y, r, r, iris)
        ovale(x, y, r * 0.55, r * 0.58, "#0B0810")
        ovale(x - r * 0.35, y - r * 0.38, r * 0.27, r * 0.27, "#FFFFFF")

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

    # 1.2 -- Ciel et mont Agou -------------------------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 62),
            degrade(0, 0, 0, 56, "#1E7AC4", "#5EB4DE", "#C4E4D9", "#FFEFC0", "#FFD48E"),
        )
        halo(*SOLEIL, 52, 40, "#FFF8D2", 240)
        rayons(*SOLEIL, 28, 112, "#FFFFFF", 36)
        ovale(*SOLEIL, 5.4, 5.4, "#FFFFF2")
        alea = random.Random(27)
        for x, y, l, h in ((33, 10, 8, 2.4), (68, 8, 9, 2.8), (30, 31, 8, 2.0)):
            nuage(x, y, l, h, "#FFFFFF", "#FFF2DC", "#9EC0D9", alea, 28)

    def mont_agou():
        alea = random.Random(986)
        for pts, c1, c2 in (
            (
                [
                    (-4, 47),
                    (10, 41),
                    (22, 33.6),
                    (32, 30.6),
                    (42, 35),
                    (54, 40),
                    (68, 37.6),
                    (80, 41),
                    (104, 38),
                ],
                "#8EB8C4",
                "#B4CEB4",
            ),
            (
                [
                    (-4, 52),
                    (12, 46),
                    (26, 43),
                    (40, 47),
                    (56, 44),
                    (72, 47.4),
                    (88, 44),
                    (104, 48),
                ],
                "#5E9E84",
                "#94BE72",
            ),
        ):
            crete = lisser(pts, 8)
            remplir(
                trace(*crete, (104, 64), (-4, 64)),
                degrade(0, pts[2][1] - 4, 0, 60, c1, c2),
            )
            for x, y in crete[::2]:
                ovale(
                    x,
                    y + 0.6,
                    alea.uniform(1.0, 2.2),
                    alea.uniform(0.7, 1.3),
                    mix(c1, "#FFFFFF", alea.uniform(0, 0.16)),
                )
        brume(47, 9, "#FFF2CC", 170)

    def savane():
        alea = random.Random(60)
        for y, c1, c2 in (
            (53, "#B4C85E", "#8EAE4A"),
            (60, "#D9CC6A", "#A8A44A"),
            (68, "#C9B45A", "#6E7E3E"),
        ):
            pts = lisser(
                [(-4 + i * 12, y + alea.uniform(-0.9, 0.9)) for i in range(10)], 7
            )
            remplir(
                trace(*pts, (106, 102), (-4, 102)), degrade(0, y - 1, 0, y + 22, c1, c2)
            )
            herbes(
                120, (-1, y, 101, y + 7), 1.5, ("#F2E48E", "#7EA444", "#C9A44E"), alea
            )
        remplir(
            trace(
                (57.6, 66),
                (63, 66),
                (60, 78, 47, 86),
                (40, 90, 36, 101),
                (18, 101),
                (28, 88, 42, 82),
                (55, 76, 57.6, 66),
            ),
            degrade(0, 66, 0, 98, "#E9A06A", "#C2683E"),
        )
        for _ in range(nombre(60)):
            t = alea.random()
            ovale(
                58 - 34 * t + alea.uniform(-4, 4) * (0.4 + t),
                68 + 28 * t,
                0.42,
                0.2,
                rgba(alea.choice(("#8E4A30", "#FFD2A4")), 150),
            )

    # 1.3 -- Baobab ------------------------------------------------------------

    def baobab(x, y, e):
        alea = random.Random(5)
        with repere(x, y, e):
            halo(0, 0.4, 12, 1.4, "#4A3A2E", 170)
            for pts, l in (
                ([(-8, -20.6), (-11.6, -22.6), (-14, -26)], (1.7, 1.2, 0.4)),
                ([(9, -20.2), (12.4, -21.8), (15, -26)], (1.7, 1.2, 0.4)),
                ([(-9, -21.6), (-9.6, -25), (-8.6, -29)], (1.4, 0.9, 0.3)),
                ([(10, -20.6), (9.4, -25), (10.4, -29)], (1.4, 0.9, 0.3)),
            ):
                branche(pts, l, "#6E4E54", "#A88476", "#E9C4A0")
            # Tronc et maîtresses branches d'un seul tenant
            tronc = trace(
                (-6.4, 0.4),
                (-4.8, -4, -5.0, -9),
                (-5.0, -15, -10.4, -21.4),
                (-9.0, -22.2),
                (-5.6, -19.6, -3.2, -18.4),
                (-3.8, -23, -6.0, -29.6),
                (-4.9, -29.8),
                (-2.2, -24, -0.2, -19.6),
                (2.4, -24, 3.0, -30.6),
                (4.1, -30.6),
                (4.4, -24, 3.6, -18.6),
                (6.6, -19.0, 10.2, -21.8),
                (11.4, -20.8),
                (6.0, -15, 5.2, -9),
                (5.0, -4, 7.0, 0.4),
                (3.4, -0.4, 0.4, 0.4),
                (-3, -0.4, -6.4, 0.4),
            )
            remplir(
                tronc,
                degrade(-6, 0, 6.6, 0, "#F2D2AE", "#C09A86", "#8E6A6E", "#5E444E"),
            )
            with decoupe(tronc):
                for k in range(13):
                    px = -5.4 + k * 0.95
                    courbe(
                        px,
                        0.6,
                        px * 0.72,
                        -9,
                        px * 1.3,
                        -26,
                        rgba(("#5E444E", "#FFE9CC")[k % 2], 110),
                        0.32,
                    )
            boules = [
                (-14, -26.4, 2.8),
                (-10, -29.4, 3.0),
                (-5.6, -31.6, 3.4),
                (0, -32.6, 3.2),
                (4.4, -31.8, 3.3),
                (10.4, -29.6, 3.2),
                (15, -26.6, 2.9),
                (-11.6, -24.4, 2.0),
                (12, -24.2, 2.0),
                (-1, -28, 2.4),
                (7, -27.4, 2.2),
            ]
            for bx, by, r in boules:
                feuillu(
                    bx,
                    by,
                    r * 1.24,
                    r * 0.74,
                    "#3E6E3E",
                    "#7EA444",
                    "#E4E27E",
                    alea,
                    0.7,
                )
            for bx, by in (
                (-12.4, -23),
                (-9.4, -26.4),
                (7.4, -26.2),
                (13.4, -23.4),
            ):  # pains de singe
                ligne(bx, by, bx, by + 1.7, "#5E444E", 0.16)
                ovale(bx, by + 2.4, 0.5, 0.95, "#A8984A")

    # 1.4 -- Takienta, maisons-tours -------------------------------------------

    def tour_de_terre(x, base, l, h, toit=0.0, graine=1):
        alea = random.Random(graine)
        d = l * 0.5
        mur = trace(
            (x - d * 1.08, base),
            (x - d * 0.96, base - h),
            (x, base - h - 0.6, x + d * 0.96, base - h),
            (x + d * 1.08, base),
            (x, base + 0.9, x - d * 1.08, base),
        )
        remplir(
            mur, degrade(x - d, 0, x + d, 0, "#D98A5A", "#F2AE78", "#B4643E", "#743A34")
        )
        with decoupe(mur):
            for k in range(int(h * 1.5)):  # enduit lissé à la main
                y = base - k * 0.68
                courbe(
                    x - d * 1.1,
                    y,
                    x,
                    y + 0.8,
                    x + d * 1.1,
                    y,
                    rgba(("#8E4A34", "#FFD2A4")[k % 2], 70),
                    0.17,
                )
            for k in range(int(l * 1.5)):  # scarifications gravées
                px = x - d + k * 0.7
                ligne(
                    px,
                    base - h * 0.58,
                    px + 0.36,
                    base - h * 0.5,
                    rgba("#6E3430", 160),
                    0.13,
                )
                ligne(
                    px + 0.36,
                    base - h * 0.5,
                    px,
                    base - h * 0.42,
                    rgba("#6E3430", 160),
                    0.13,
                )
        courbe(
            x - d * 0.98,
            base - h,
            x,
            base - h - 1.1,
            x + d * 0.98,
            base - h,
            "#FFC890",
            0.5,
        )
        if toit:
            r = d * 1.62
            sommet = base - h - toit
            paille = trace(
                (x - r, base - h + 0.8),
                (x - r * 0.5, base - h - toit * 0.56, x, sommet),
                (x + r * 0.5, base - h - toit * 0.56, x + r, base - h + 0.8),
                (x, base - h + 2.1, x - r, base - h + 0.8),
            )
            remplir(
                paille,
                degrade(x - r, 0, x + r, 0, "#D9AE62", "#FFE6A4", "#C08A4A", "#6E4A38"),
            )
            brins = QPainterPath()
            for k in range(26 if detail else 14):
                t = -1 + 2 * k / (25 if detail else 13)
                brins.moveTo(x, sommet)
                brins.quadTo(
                    x + t * r * 0.5,
                    base - h - toit * 0.5,
                    x + t * r * 1.03,
                    base - h + 0.9 + 1.5 * (1 - t * t) + alea.uniform(-0.3, 0.4),
                )
            trait(brins, rgba("#7E5438", 150), 0.17)
            for f in (0.36, 0.7):
                courbe(
                    x - r * f * 0.8,
                    base - h - toit * (1 - f) + 0.2,
                    x,
                    base - h - toit * (1 - f) + 1.3 * f,
                    x + r * f * 0.8,
                    base - h - toit * (1 - f) + 0.2,
                    rgba("#8E5E3A", 190),
                    0.3,
                )
            remplir(
                trace(
                    (x - 0.5, sommet + 0.8), (x, sommet - 1.4), (x + 0.5, sommet + 0.8)
                ),
                "#A8743E",
            )

    def takienta(x, base, e):
        with repere(x, base, e):
            halo(0, 0.8, 24, 2.0, "#4A2E2A", 180)
            tour_de_terre(-10, -1.6, 7, 14.6, 7.0, 5)
            tour_de_terre(8.6, -1.6, 7.4, 13.4, 0, 6)
            mur = trace(
                (-18, 0.2),
                (-17.6, -8.8),
                (0, -9.6, 17.6, -8.8),
                (18, 0.2),
                (0, 1.2, -18, 0.2),
            )
            moellons(
                mur,
                (-19, -10, 19, 1.4),
                1000,
                1.4,
                ("#C8764A", "#D0804E", "#C06E44"),
                "#9E5638",
                3,
            )
            tour_de_terre(-17.6, 0.4, 8.4, 13.0, 8.4, 1)
            tour_de_terre(17.4, 0.4, 8.8, 13.8, 8.8, 2)
            tour_de_terre(-5.4, 0.8, 7.2, 11.4, 0, 3)
            tour_de_terre(6.2, 0.8, 7.6, 12.0, 8.0, 4)
            # Porte, cornes et silex protecteurs
            remplir(
                trace((-2.0, 0.9), (-2.0, -4.4), (0.4, -7.2, 2.6, -4.4), (2.6, 0.9)),
                "#FFC890",
            )
            remplir(
                trace((-1.5, 0.9), (-1.5, -4.2), (0.4, -6.2, 2.1, -4.2), (2.1, 0.9)),
                degrade(0, -6, 0, 1, "#3A1E26", "#6E3A30"),
            )
            for s in (-1, 1):
                courbe(
                    0.3 + s * 0.4,
                    -7.4,
                    0.3 + s * 2.0,
                    -7.6,
                    0.3 + s * 1.7,
                    -9.4,
                    "#FFF6E2",
                    0.42,
                )
            # Échelle taillée menant à la terrasse
            ligne(10.8, 0.9, 12.6, -11.6, "#6E4434", 0.9)
            for k in range(8):
                ligne(
                    10.7 + 0.22 * k,
                    -0.4 - 1.5 * k,
                    11.7 + 0.22 * k,
                    -0.6 - 1.5 * k,
                    "#E9B47E",
                    0.34,
                )
            for px, h in ((-10.6, 3.0), (-13.0, 2.2), (15.6, 2.4)):  # autels coniques
                remplir(
                    trace(
                        (px - 1.1, 2.2),
                        (px - 0.7, 2.2 - h * 0.9, px, 2.2 - h),
                        (px + 0.7, 2.2 - h * 0.9, px + 1.1, 2.2),
                    ),
                    degrade(px - 1, 0, px + 1, 0, "#F2AE78", "#8E4A34"),
                )
                ovale(px, 2.2 - h, 0.36, 0.24, "#FFF6E2")

    # 1.5 -- Porteuse et tambourinaire -----------------------------------------

    def wax(zone, fond, tons, pas=2.3):
        x1, y1, x2, y2 = zone
        remplir(rect(x1, y1, x2 - x1, y2 - y1), fond)
        for j in range(int((y2 - y1) / pas) + 2):
            for i in range(int((x2 - x1) / pas) + 2):
                cx, cy = x1 + (i + 0.5 * (j % 2)) * pas, y1 + j * pas
                corolle(cx, cy, pas * 0.46, 8, 0, tons[(i + j) % 2], tons[2], 0.4, 0.1)
                ovale(cx, cy, pas * 0.13, pas * 0.13, fond)

    def porteuse(x, y, e):
        peau, ombre = "#7E4A34", "#52302A"
        with repere(x, y, e):
            halo(0.6, 0.4, 5.6, 1.0, "#4A2E2A", 190)
            for px, d in ((-1.3, -0.5), (1.4, 0.3)):
                remplir(ruban([(px, -3), (px + d, 0)], (1.2, 0.9)), ombre)
                ovale(px + d - 0.4, 0.1, 1.0, 0.4, "#C8323A")
            jupe = trace(
                (-2.4, -14.2),
                (-4.0, -8, -3.4, -2.0),
                (0, -1.0, 3.8, -2.2),
                (4.2, -8, 2.4, -14.2),
            )
            with decoupe(jupe):
                wax((-5, -15, 5, 0), "#1E4E9E", ("#FFC02E", "#F26A2E", "#FFFFFF"))
                remplir(
                    trace((0.6, -15), (1.8, -8, 1.2, 0), (2.2, 0), (2.8, -8, 1.6, -15)),
                    rgba("#0E1E4E", 90),
                )
            remplir(
                trace(
                    (-2.7, -14.0),
                    (0, -13.2, 2.8, -14.2),
                    (2.9, -12.6),
                    (0, -11.6, -2.9, -12.4),
                ),
                "#FFC02E",
            )
            haut = trace(
                (-2.9, -20.6),
                (0, -21.6, 2.9, -20.6),
                (3.0, -17, 2.5, -13.6),
                (0, -12.8, -2.5, -13.6),
                (-3.0, -17, -2.9, -20.6),
            )
            with decoupe(haut):
                wax(
                    (-4, -22, 4, -12), "#F2A41E", ("#1E4E9E", "#C8323A", "#FFF6E2"), 1.9
                )
            # Une main sur la hanche, l'autre au bassin
            remplir(
                ruban(
                    lisser([(-2.6, -20), (-5.6, -17.4), (-2.8, -14.2)], 6),
                    (1.5, 1.2, 0.9),
                ),
                peau,
            )
            remplir(
                ruban(
                    lisser([(2.6, -20), (5.9, -22.6), (4.4, -29.2)], 7), (1.5, 1.2, 0.8)
                ),
                peau,
            )
            for px, py in ((-2.9, -20.0), (2.9, -20.2)):
                ovale(px, py, 1.3, 1.15, "#F2A41E")
            for k in range(3):
                ligne(
                    4.4 - 0.03 * k,
                    -27.2 + 0.5 * k,
                    5.6 - 0.03 * k,
                    -27.0 + 0.5 * k,
                    ("#FFD23E", "#C8323A", "#2FA07A")[k],
                    0.32,
                )
            remplir(rect(-0.75, -22.6, 1.5, 2), ombre)
            for r, c in ((1.7, "#C8323A"), (1.3, "#FFFFFF"), (0.9, "#2FA07A")):
                courbe(-r, -21.2, 0, -20.2 + r * 0.42, r, -21.2, c, 0.34)
            ovale(0, -24.6, 1.8, 2.2, peau)
            halo(0.7, -24.4, 1.0, 1.3, "#C98A66", 130)
            foulard = trace(
                (-1.9, -25.0),
                (-2.2, -28.2, 0, -28.4),
                (2.2, -28.2, 1.9, -25.0),
                (0, -26.8, -1.9, -25.0),
            )
            remplir(foulard, degrade(-2, 0, 2, 0, "#C8323A", "#F26A2E"))
            plume(1.7, -26.8, -10, 2.8, 1.3, "#F26A2E", "#FFC02E")
            for s in (-0.7, 0.7):
                ovale(s, -24.7, 0.26, 0.2, "#1E1014")
                courbe(s - 0.42, -25.3, s, -25.6, s + 0.42, -25.3, "#1E1014", 0.17)
                ovale(s * 2.7, -23.8, 0.3, 0.42, "#FFD23E")
            courbe(-0.7, -23.4, 0, -22.7, 0.7, -23.4, "#FFFFFF", 0.4)
            # Bassin émaillé chargé de mangues et d'ananas
            for px, py, r, c in (
                (-3.0, -31.0, 1.2, "#FFB02E"),
                (-1.0, -31.6, 1.35, "#F2622E"),
                (1.2, -31.4, 1.3, "#A8C83E"),
                (3.0, -31.0, 1.2, "#FFC83E"),
                (0.2, -32.8, 1.2, "#FFC83E"),
                (-2.0, -32.6, 1.0, "#E2443A"),
            ):
                ovale(
                    px,
                    py,
                    r,
                    r * 0.92,
                    radial(
                        px - r * 0.3,
                        py - r * 0.3,
                        r * 1.3,
                        mix(c, "#FFFFFF", 0.5),
                        c,
                        mix(c, "#5E1E1E", 0.3),
                    ),
                )
            remplir(
                trace((1.6, -31.4), (1.4, -35.4, 2.6, -35.4), (3.8, -35.2, 3.4, -31.4)),
                "#E9A22E",
            )
            for a in (-130, -110, -90, -70, -50):
                plume(2.6, -35, a, 2.4, 0.7, "#4E9E4E", "#C4E27E")
            cuve = trace(
                (-5.0, -30.8),
                (0, -29.8, 5.0, -30.8),
                (4.2, -28.2, 2.6, -28.0),
                (0, -27.6, -2.6, -28.0),
                (-4.2, -28.2, -5.0, -30.8),
            )
            remplir(cuve, degrade(-5, 0, 5, 0, "#FFFFFF", "#E2ECF2", "#94A8BE"))
            courbe(-5.0, -30.8, 0, -29.8, 5.0, -30.8, "#1E4E9E", 0.4)
            for k in range(3):
                corolle(-2.4 + 2.4 * k, -29.0, 0.6, 5, 0, "#E2263A", "#FFD23E", 0.6)

    def tambourinaire(x, y, e):
        peau, ombre = "#5E3628", "#3E2420"
        with repere(x, y, e):
            halo(-1, 0.4, 7.4, 1.1, "#4A2E2A", 190)
            for pts in (
                [(0.2, -10), (0.0, -5), (-0.4, -0.4)],
                [(2.6, -10), (3.4, -5), (3.6, -0.4)],
            ):
                remplir(ruban(lisser(pts, 5), (2.8, 2.4, 1.9)), "#F2E9D9")
                ovale(pts[2][0] - 0.5, 0, 1.3, 0.46, ombre)
            tunique = trace(
                (-1.6, -20.6),
                (1.4, -21.8, 4.4, -20.6),
                (5.6, -14, 5.2, -7.6),
                (1.4, -6.6, -2.2, -7.8),
                (-2.4, -14, -1.6, -20.6),
            )
            remplir(tunique, "#FFF6E2")
            with decoupe(tunique):
                for k in range(11):
                    remplir(
                        rect(-2.8 + k * 0.84, -22, 0.36, 16),
                        ("#1E4E9E", "#1E7A4E", "#1E4E9E", "#C8323A")[k % 4],
                    )
                remplir(
                    tunique,
                    degrade(-2, 0, 5.6, 0, rgba("#FFFFFF", 40), rgba("#3A1E3E", 90)),
                )
            remplir(trace((0.4, -21.4), (1.5, -17.6), (2.6, -21.4)), "#FFC02E")
            # Tambour cerclé
            fut = trace(
                (-7.0, -12.4),
                (-7.6, -6, -5.8, -0.2),
                (-3.4, 0.2, -1.0, -0.2),
                (0.8, -6, 0.2, -12.4),
            )
            remplir(fut, degrade(-7.5, 0, 0.6, 0, "#E2443A", "#C8323A", "#6E1428"))
            with decoupe(fut):
                for k in range(8):
                    px = -7.2 + k * 1.05
                    courbe(
                        px,
                        -13,
                        px * 1.02 - 0.1,
                        -6,
                        px * 0.72 - 1,
                        0.4,
                        rgba("#FFD98A", 170),
                        0.24,
                    )
                for yb, c in ((-9.6, "#FFC02E"), (-5.6, "#1E7A4E"), (-1.8, "#FFC02E")):
                    courbe(-8, yb, -3.4, yb + 1.3, 1.2, yb, c, 0.85)
            ovale(-3.4, -12.4, 3.65, 1.25, "#8E5A3A")
            ovale(-3.4, -12.6, 3.25, 1.0, "#FFF2DA")
            for k in range(8):
                ovale(
                    -3.4 + 3.6 * math.cos(k * 0.785),
                    -12.3 + 1.3 * math.sin(k * 0.785),
                    0.3,
                    0.42,
                    "#3A2420",
                )
            for pts, b in (
                (
                    [(-1.2, -19.8), (-5.2, -18.6), (-5.6, -15.2)],
                    ((-5.6, -15.2), (-3.6, -12.8)),
                ),
                (
                    [(4.0, -19.8), (4.8, -23.4), (1.0, -25.2)],
                    ((1.0, -25.2), (-2.4, -23.0)),
                ),
            ):
                axe = lisser(pts, 6)
                remplir(ruban(axe, (1.7, 1.3, 0.95)), peau)
                ligne(*b[0], *b[1], "#E9C48E", 0.42)
                ovale(*b[0], 0.7, 0.62, peau)
            for px in (-1.2, 4.1):
                ovale(px, -20.0, 1.3, 1.1, "#FFF6E2")
            remplir(rect(0.6, -22.8, 1.5, 2), ombre)
            ovale(1.2, -24.8, 1.85, 2.2, peau)
            halo(0.6, -24.6, 1.0, 1.2, "#A86E50", 120)
            remplir(
                trace(
                    (-0.8, -25.6),
                    (-0.8, -28.2, 1.4, -28.0),
                    (3.6, -27.8, 3.1, -25.4),
                    (1.2, -26.6, -0.8, -25.6),
                ),
                "#1E7A4E",
            )
            for k in range(5):
                ovale(-0.2 + k * 0.72, -26.6, 0.24, 0.28, "#FFC02E")
            for s in (0.3, 1.7):
                ovale(s, -24.9, 0.25, 0.2, "#140C10")
            courbe(0.2, -23.6, 0.9, -22.8, 1.8, -23.6, "#FFFFFF", 0.42)
            for k, a in enumerate((-160, -130, -40)):
                courbe(
                    -3.4 + 5 * math.cos(math.radians(a)),
                    -13 + 4 * math.sin(math.radians(a)),
                    -3.4 + 6 * math.cos(math.radians(a + 6)),
                    -13 + 5 * math.sin(math.radians(a + 6)),
                    -3.4 + 5.4 * math.cos(math.radians(a + 14)),
                    -13 + 4.6 * math.sin(math.radians(a + 14)),
                    rgba("#FFFFFF", 190),
                    0.24,
                )

    # 1.6 -- Lion des armoiries ------------------------------------------------

    def lion(x, y, e):
        sable, miel, brun = "#FFD98E", "#E2A24E", "#9A5A2E"
        with repere(x, y, e):
            halo(2, 0.6, 21, 1.8, "#3E3A2A", 190)
            queue = lisser([(20, -4), (25, -5), (26, -11), (22.6, -13.6)], 8)
            remplir(ruban(queue, (1.8, 1.5, 1.2, 1.0)), miel)
            for a in range(-170, -60, 18):
                plume(23.0, -13.4, a, 4.2, 1.5, "#6E3A26", "#A8623A")
            corps = trace(
                (-4, -14.6),
                (4, -17.4, 11, -14.4),
                (20.4, -12.4, 22, -5),
                (22.6, 0.4, 17, 0.6),
                (-3, 0.6),
                (-7, -6, -4, -14.6),
            )
            remplir(corps, degrade(0, -17, 0, 0, sable, miel, "#B97A3E"))
            with decoupe(corps):
                pelage(
                    [(-3, -10), (8, -9), (20, -5)],
                    6.0,
                    0.9,
                    1,
                    0.3,
                    ("#FFE9B4", "#D2944A"),
                    0.13,
                    4,
                    210,
                )
                halo(9, -2, 5.4, 4.4, "#8E5630", 120)
            cuisse = trace(
                (11.4, -6),
                (12, -12.6, 17.4, -11.8),
                (22.4, -10.4, 21.6, -3.4),
                (21.2, 0.6, 15, 0.6),
                (10.4, 0.4, 11.4, -6),
            )
            remplir(cuisse, radial(15.4, -10, 11, "#F9CC80", miel, "#C88A48"))
            remplir(
                trace(
                    (19, 0.7),
                    (20.4, -2.8, 14, -2.5),
                    (9.4, -2.6, 7.0, -1.8),
                    (5.4, -0.6, 6.6, 0.8),
                ),
                degrade(6, 0, 19, 0, sable, miel),
            )
            for k in range(3):
                ligne(6.9 + k * 0.7, -0.9, 6.8 + k * 0.7, 0.4, brun, 0.17)
            for px, py, c in ((-13.4, -1.0, miel), (-10.4, 0.1, sable)):
                remplir(
                    trace(
                        (px - 1.6, py + 0.9),
                        (px - 2.6, py - 1.5, px + 0.4, py - 1.6),
                        (px + 6, py - 2.6, px + 10, py - 6.6),
                        (px + 15, py - 5, px + 14, py - 0.6),
                        (px + 8, py + 1.6, px - 1.6, py + 0.9),
                    ),
                    degrade(px, py - 4, px + 4, py + 1.4, c, mix(c, brun, 0.28)),
                )
                for k in range(3):
                    ligne(
                        px - 1.2 + k * 0.72,
                        py - 0.2,
                        px - 1.4 + k * 0.72,
                        py + 1.1,
                        brun,
                        0.18,
                    )
            # Crinière : mèches de l'extérieur vers le visage
            hx, hy = -5.6, -16.4
            alea = random.Random(1960)
            for r, l, w, tons in (
                (7.2, 7.0, 1.9, ("#5E2E22", "#743A28", "#4E261E")),
                (6.0, 6.6, 1.8, ("#8E4A2A", "#7E4026", "#9E562E")),
                (4.7, 6.0, 1.7, ("#B4662E", "#A2582C", "#C47434")),
                (3.4, 5.0, 1.6, ("#DC9240", "#CC8038", "#E9A650")),
            ):
                n = 34
                for k in range(n):
                    a = 360 * k / n + alea.uniform(-8, 8)
                    ar = math.radians(a)
                    bas = max(0, math.sin(ar))
                    plume(
                        hx + (r - 1.6) * math.cos(ar),
                        hy + (r - 1.6) * math.sin(ar) * 1.06,
                        a + 26 * math.cos(ar),
                        l * (alea.uniform(0.78, 1.06) + 0.45 * bas),
                        w,
                        alea.choice(tons),
                        rgba("#FFD98E", 60),
                    )
            for s in (-1, 1):
                ovale(hx + s * 4.2, hy - 4.4, 1.6, 1.5, miel)
                ovale(hx + s * 4.1, hy - 4.2, 0.95, 0.95, "#6E3A2E")
            tete = trace(
                (hx, hy - 5.4),
                (hx + 4.8, hy - 5.4, hx + 4.4, hy - 0.8),
                (hx + 3.6, hy + 2.6, hx + 2.4, hy + 4.6),
                (hx, hy + 6.6, hx - 2.4, hy + 4.6),
                (hx - 3.6, hy + 2.6, hx - 4.4, hy - 0.8),
                (hx - 4.8, hy - 5.4, hx, hy - 5.4),
            )
            remplir(tete, radial(hx - 0.6, hy - 2, 8.4, "#FFEBBC", sable, miel))
            with decoupe(tete):
                for s in (-1, 1):
                    remplir(
                        trace(
                            (hx + s * 0.8, hy - 2.4),
                            (hx + s * 1.8, hy + 0.6),
                            (hx + s * 1.5, hy + 2.6),
                            (hx + s * 0.9, hy + 1.6),
                        ),
                        rgba("#B4763A", 150),
                    )
                    halo(hx + s * 4.2, hy + 1.6, 1.8, 3.6, "#A8622E", 120)
                courbe(
                    hx,
                    hy - 5,
                    hx + 0.2,
                    hy - 3,
                    hx,
                    hy - 1.6,
                    rgba("#B4763A", 130),
                    0.4,
                )
            ovale(hx, hy + 5.0, 1.8, 1.4, "#FFF6E2")
            for s in (-1, 1):
                ovale(hx + s * 1.15, hy + 3.2, 1.65, 1.35, "#FFF6E2")
                amande = trace(
                    (hx + s * 0.95, hy - 0.5),
                    (hx + s * 2.0, hy - 2.1, hx + s * 3.3, hy - 1.3),
                    (hx + s * 2.1, hy + 0.2, hx + s * 0.95, hy - 0.5),
                )
                remplir(amande, "#F2A41E")
                trait(amande, "#3A1E1A", 0.36)
                ovale(hx + s * 2.1, hy - 0.95, 0.46, 0.5, "#1E1014")
                ovale(hx + s * 2.1 - 0.17, hy - 1.15, 0.16, 0.16, "#FFFFFF")
                courbe(
                    hx + s * 0.8,
                    hy - 1.6,
                    hx + s * 2.0,
                    hy - 3.0,
                    hx + s * 3.4,
                    hy - 2.2,
                    "#FFF6E2",
                    0.42,
                )
                for k in range(3):
                    ovale(
                        hx + s * (0.8 + 0.5 * k),
                        hy + 2.9 + 0.36 * (k % 2),
                        0.13,
                        0.13,
                        "#6E3A2E",
                    )
                    courbe(
                        hx + s * 1.8,
                        hy + 3.2 + 0.3 * k,
                        hx + s * 4,
                        hy + 2.8 + 0.7 * k,
                        hx + s * 6.4,
                        hy + 3.4 + 1.0 * k,
                        rgba("#FFFFFF", 210),
                        0.12,
                    )
            remplir(
                trace(
                    (hx - 1.35, hy + 1.2),
                    (hx, hy + 0.7, hx + 1.35, hy + 1.2),
                    (hx + 0.6, hy + 2.5, hx, hy + 2.6),
                    (hx - 0.6, hy + 2.5, hx - 1.35, hy + 1.2),
                ),
                "#5E2E30",
            )
            ligne(hx, hy + 2.5, hx, hy + 3.6, "#5E2E30", 0.27)
            for s in (-1, 1):
                courbe(
                    hx,
                    hy + 3.6,
                    hx + s * 0.9,
                    hy + 4.5,
                    hx + s * 2.0,
                    hy + 3.9,
                    "#5E2E30",
                    0.27,
                )

    # 1.7 -- Touraco violet et cacaoyer ----------------------------------------

    def cabosse(x, y, l, angle, c):
        with repere(x, y, 1, angle):
            ligne(0, -0.8, 0, 0.6, "#6E4A34", 0.5)
            corps = trace(
                (0, 0),
                (l * 0.42, l * 0.06, l * 0.36, l * 0.5),
                (l * 0.3, l * 0.84, 0, l),
                (-l * 0.3, l * 0.84, -l * 0.36, l * 0.5),
                (-l * 0.42, l * 0.06, 0, 0),
            )
            remplir(
                corps,
                degrade(
                    -l * 0.36,
                    0,
                    l * 0.36,
                    0,
                    mix(c, "#FFFFFF", 0.42),
                    c,
                    mix(c, "#5E1E1E", 0.46),
                ),
            )
            with decoupe(corps):
                for t in (-0.62, -0.3, 0, 0.3, 0.62):
                    courbe(
                        0,
                        0,
                        t * l * 0.6,
                        l * 0.5,
                        0,
                        l,
                        rgba(mix(c, "#4A1E1E", 0.6), 170),
                        l * 0.03,
                    )
                    courbe(
                        l * 0.02,
                        0,
                        t * l * 0.6 + l * 0.05,
                        l * 0.5,
                        0,
                        l,
                        rgba("#FFF2C4", 110),
                        l * 0.02,
                    )

    def cacaoyer():
        branche(
            [(-3, 49), (7, 53.6), (18, 54.4), (28, 51.6), (35, 47.6)],
            (3.4, 2.9, 2.2, 1.3, 0.4),
            "#3A2620",
            "#7E5644",
            "#DCA87C",
        )
        branche(
            [(1, 51), (4, 62), (3, 72), (5, 84), (3, 96)],
            (2.6, 3.0, 3.3, 3.8, 4.6),
            "#3A2620",
            "#7E5644",
            "#DCA87C",
        )
        for x, y, a, l in (
            (30, 50.6, 40, 8.4),
            (34, 48, -8, 7.4),
            (25, 52.8, 78, 9.0),
            (32.4, 48.6, -62, 6.4),
            (5, 64, 38, 8.0),
            (4, 80, 8, 8.4),
            (0, 58, 150, 7),
        ):
            feuille(x, y, a, l, l * 0.36, ("#2E7E46", "#4E9E4A")[int(x) % 2], "#CBE58A")
        for x, y, l, a, c in (
            (8.6, 55, 8.2, 6, "#F2A41E"),
            (14.2, 55.6, 9.0, -5, "#E2622E"),
            (19.6, 55.2, 7.0, 6, "#A8B43E"),
            (5.8, 71, 7.6, -22, "#F2B42E"),
            (5.6, 76, 5.4, 34, "#C8443A"),
        ):
            cabosse(x, y, l, a, c)
        for x, y in ((11.4, 55.4), (16.8, 56), (22.6, 54.4), (6.0, 68)):
            corolle(x, y, 0.75, 5, 18, "#FFE4EC", "#E2567E", 0.5)

    def touraco(x, y, e, sens):
        violet, nuit, reflet = "#3E2E9E", "#231A66", "#7E72E2"
        with repere(x, y, e, 0, sens):
            for i in range(6):
                plume(
                    7.2,
                    -2.0 + 0.4 * i,
                    26 + 4 * i,
                    13.4 - 0.5 * i,
                    2.3,
                    (violet, nuit)[i % 2],
                    rgba(reflet, 170),
                )
            corps = trace(
                (-7.6, -12.4),
                (-9.2, -6.4, -5.4, -1.6),
                (-1.4, 2.2, 4.8, 1.0),
                (8.4, 0.2, 8.8, -2.4),
                (6.4, -9.6, 0.4, -13.0),
                (-4.6, -16, -7.6, -12.4),
            )
            remplir(corps, degrade(-8, -12, 6, 2, reflet, violet, nuit))
            with decoupe(corps):
                pelage(
                    [(-7.6, -10), (-6, -5), (-1, -1)],
                    3.6,
                    1.1,
                    0.4,
                    1,
                    (reflet, "#5E50C4", violet),
                    0.16,
                    3,
                    130,
                )
            # Primaires cramoisies sous l'aile
            for i in range(5):
                plume(
                    2.4 + 0.4 * i,
                    -4.6 + 0.6 * i,
                    30 + 3 * i,
                    9.4 - 0.5 * i,
                    1.7,
                    ("#D2143E", "#A80E34")[i % 2],
                    rgba("#FF8E9E", 170),
                )
            aile = trace(
                (-3.4, -12.0),
                (3.4, -12.4, 7.8, -6.4),
                (10, -3.6, 11.0, -1.2),
                (6, 0.4, 1.0, -2.2),
                (-4.2, -5.6, -3.4, -12.0),
            )
            remplir(aile, degrade(-3, -12, 9, 0, "#5E50C4", violet, nuit))
            with decoupe(aile):
                for j in range(3):
                    for i in range(6):
                        plume(
                            -3.0 + j * 2.5 + i * 0.55,
                            -10.8 + i * 1.5 + 0.3 * j,
                            32,
                            4.6,
                            1.6,
                            ("#4A3CB4", "#5646C2", "#382A8E")[(i + j) % 3],
                            rgba("#A8A0F2", 150),
                        )
            # Cou, tête, calotte cramoisie, bec jaune et rouge
            cou = trace(
                (-8.0, -9.0),
                (-10.6, -16.4, -9.8, -20.6),
                (-8.6, -23.4, -5.6, -22.4),
                (-3.0, -21, -3.4, -17.6),
                (-3.6, -15, -2.6, -12.6),
                (-3.0, -8.6, -5.4, -7.0),
                (-7.4, -6.6, -8.0, -9.0),
            )
            remplir(cou, degrade(-10, 0, -2, 0, reflet, "#5E50C4", violet))
            pelage(
                [(-7.4, -13), (-6.2, -9.4), (-4.6, -7.0)],
                1.8,
                1.1,
                0.4,
                1,
                (reflet, "#5E50C4", violet),
                0.16,
                5,
                60,
            )
            remplir(
                trace(
                    (-9.6, -20.6),
                    (-8.8, -24.4, -5.6, -23.8),
                    (-2.2, -22.8, -2.6, -18.8),
                    (-3.6, -20.6, -5.2, -20.8),
                    (-7.4, -21.4, -9.6, -20.6),
                ),
                degrade(-9, -24, -3, -19, "#F23E5E", "#C8143E"),
            )
            remplir(
                trace(
                    (-9.0, -22.6),
                    (-10.8, -22.4, -12.4, -20.0),
                    (-13.0, -18.2, -12.2, -17.2),
                    (-10.8, -18.6, -8.9, -18.4),
                    (-8.4, -20.6, -9.0, -22.6),
                ),
                degrade(-13, 0, -8.6, 0, "#E2263A", "#FF8A2E", "#FFD93E"),
            )
            courbe(-12.4, -18.2, -10.6, -19.4, -9.0, -19.0, "#8E1E2E", 0.2)
            ovale(-7.4, -20.0, 1.15, 0.95, "#C8143E")
            oeil(-7.4, -20.0, 0.6, "#8E4A1E")
            courbe(-7.2, -18.6, -5.4, -18.2, -4.2, -17.0, "#FFFFFF", 0.42)
            for px in (-1.6, 1.4):
                ligne(px, 0.8, px - 0.4, 2.8, "#2A2230", 0.6)
                for k in (-1.0, 0, 1.0):
                    courbe(
                        px - 0.4, 2.6, px + k, 2.6, px + k * 1.1, 3.9, "#2A2230", 0.42
                    )

    def kente():
        """Bandes tissées à la manière éwé."""
        tons = ("#FFCE00", "#006A4E", "#D21034", "#1E1A3E", "#FFFFFF", "#F2801E")
        for i in range(18):
            x = -1.2 + i * 5.8
            if i % 2 == 0:
                for k in range(6):
                    remplir(rect(x, 94 + k * 1.1, 5.8, 1.12), tons[(k + i // 2) % 4])
                for k in range(5):
                    remplir(
                        rect(x + 0.3 + k * 1.1, 96.2, 0.6, 2.2),
                        tons[(k + i // 2 + 2) % 6],
                    )
            else:
                remplir(rect(x, 94, 5.8, 7), tons[(i // 2) % 3])
                for k in range(3):
                    l = 2.5 - k * 0.8
                    remplir(
                        trace(
                            (x + 2.9 - l, 97.2),
                            (x + 2.9, 97.2 - l),
                            (x + 2.9 + l, 97.2),
                            (x + 2.9, 97.2 + l),
                        ),
                        tons[(i // 2 + 1 + k * 2) % 6],
                    )
            ligne(x, 94, x, 101, "#1E1A3E", 0.24)
        remplir(rect(-1, 93.6, 102, 0.6), "#1E1A3E")

    # 1.8 -- Drapeau -----------------------------------------------------------

    def drapeau():
        l, h = 20.0, 12.4
        with cadre_drapeau(l, h):
            for k in range(5):
                painter.fillRect(
                    QRectF(0, h * k / 5, l, h / 5 + 0.02),
                    QColor(("#006A4E", "#FFCE00")[k % 2]),
                )
            painter.fillRect(QRectF(0, 0, h * 0.6, h * 0.6), QColor("#D21034"))
            remplir(etoile(h * 0.3, h * 0.31, h * 0.2), "#FFFFFF")

    # 1.9 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        volee(((58, 25, 0.7), (61.4, 23.6, 0.55), (55, 24, 0.5)), "#3E5E7E")
        mont_agou()
        savane()
        baobab(88, 63, 1.0)
        takienta(59, 65.4, 0.94)
        cacaoyer()
        touraco(16.6, 50.6, 0.98, 1)
        porteuse(33.4, 91.6, 0.98)
        tambourinaire(52.6, 91.8, 0.96)
        herbes(
            150,
            (56, 84, 101, 94),
            3.0,
            ("#F2E48E", "#7EA444", "#4E7E3A"),
            random.Random(8),
        )
        lion(78.6, 91.4, 0.96)
        herbes(
            90,
            (8, 88, 30, 95),
            3.0,
            ("#D9E27E", "#7EA444", "#3E6E3A"),
            random.Random(9),
        )
        kente()
        assombrir_bords("#2A1E3A", 90)
        drapeau()
    finally:
        painter.restore()
