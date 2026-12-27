################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.234 – Thaïlande                                                          #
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


def draw_thailand_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    Soir de fête en Thaïlande : le Wat Arun, temple de l'Aube, se dresse au bord
    de l'eau tandis que les lanternes montent vers le ciel. Un bateau à longue
    queue file vers les pitons de la baie de Phang Nga, un éléphant paré lève une
    guirlande de jasmin, un combattant aux couleurs du drapeau ondule sous les
    lotus et les grappes d'or du ratchaphruek retombent en bordure.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (60.0, 41.0)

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

    # 1.2 -- Ciel et lanternes -------------------------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 64),
            degrade(0, 0, 0, 60, "#2A2478", "#6A3E9E", "#D2628E", "#FF9E6E", "#FFDC8E"),
        )
        halo(*SOLEIL, 56, 42, "#FFE9A0", 235)
        rayons(*SOLEIL, 30, 110, "#FFF2C4", 30)
        ovale(*SOLEIL, 6.4, 6.4, "#FFFBE2")
        etoiles(46, 24, random.Random(9))
        alea = random.Random(2475)
        for x, y, l, h in ((66, 21, 13, 2.6), (47, 47, 10, 1.8), (90, 34, 10, 2.2)):
            nuage(x, y, l, h, "#FFE9D2", "#FFB08E", "#A85E9E", alea, 28)

    def lanterne(x, y, r):
        """Khom loi, lanterne de papier emportée par l'air chaud."""
        halo(x, y, r * 3.4, r * 3.4, "#FFB04A", 130)
        papier = trace(
            (x - r * 0.62, y + r),
            (x - r * 1.16, y - r * 0.8, x - r * 0.56, y - r * 1.16),
            (x, y - r * 1.5, x + r * 0.56, y - r * 1.16),
            (x + r * 1.16, y - r * 0.8, x + r * 0.62, y + r),
        )
        remplir(
            papier, degrade(0, y - r * 1.3, 0, y + r, "#F27A2E", "#FFB84A", "#FFF6C2")
        )
        for s in (-1, 0, 1):
            courbe(
                x + s * r * 0.24,
                y + r,
                x + s * r * 0.62,
                y - r * 0.4,
                x + s * r * 0.24,
                y - r * 1.24,
                rgba("#C8541E", 120),
                r * 0.08,
            )
        ovale(x, y + r, r * 0.62, r * 0.16, "#C8541E")
        ovale(x, y + r * 0.94, r * 0.26, r * 0.2, "#FFFFF0")

    # 1.3 -- Wat Arun ----------------------------------------------------------

    def prang(x, base, e):
        profil = [
            (11.4, 0),
            (10.9, -2.6),
            (10.0, -3.0),
            (9.4, -6.0),
            (8.5, -6.4),
            (7.7, -9.8),
            (6.9, -10.2),
            (6.1, -14.0),
            (5.3, -14.4),
            (4.5, -18.4),
            (4.9, -18.8),
            (4.8, -19.8),
            (3.7, -20.2),
            (3.3, -24.4),
            (3.7, -24.8),
            (3.5, -25.8),
            (2.6, -26.2),
            (2.7, -30.0),
            (2.3, -34.0),
            (1.4, -37.0),
            (0.6, -38.4),
            (0.34, -39.4),
        ]
        alea = random.Random(1809)
        with repere(x, base, e):
            contour = trace(
                *[(-l, y) for l, y in profil], *[(l, y) for l, y in reversed(profil)]
            )
            remplir(
                contour,
                degrade(-11, 0, 11, 0, "#8E7AA0", "#C9B4B4", "#FFF2DA", "#FFDCAE"),
            )
            with decoupe(contour):
                for t in (-0.72, -0.46, 0.46, 0.72):  # redents
                    trait(
                        trace(*[(l * t, y) for l, y in profil], ferme=False),
                        rgba("#5E4A7E", 130),
                        0.22,
                    )
                    trait(
                        trace(*[(l * t + 0.24, y) for l, y in profil], ferme=False),
                        rgba("#FFF8E6", 150),
                        0.16,
                    )
                for (l1, y1), (l2, y2) in zip(profil, profil[1:]):
                    if y1 - y2 > 1.5:
                        ligne(-l1, y1 - 0.1, l1, y1 - 0.1, rgba("#FFF8E6", 220), 0.42)
                        ligne(-l2, y2 + 0.2, l2, y2 + 0.2, rgba("#5E4A7E", 170), 0.34)
                        rangs = max(1, int((y1 - y2) / 1.1))
                        for j in range(rangs):  # fleurs de porcelaine
                            y = y1 - 0.75 - j * 1.1
                            l = l1 + (l2 - l1) * (y1 - y) / (y1 - y2)
                            n = max(3, int(l * 2.1))
                            for k in range(n + 1):
                                c = ("#E2566E", "#3E9E7E", "#F2B43E", "#4A6EC8")[
                                    (k + j) % 4
                                ]
                                ovale(-l * 0.95 + 1.9 * l * k / n, y, 0.27, 0.27, c)
            # Escalier vertigineux et niches
            marches = trace((-1.5, 0), (-0.85, -18.4), (0.85, -18.4), (1.5, 0))
            remplir(marches, degrade(-1.5, 0, 1.5, 0, "#B9A4AC", "#FFF8E6"))
            for k in range(30):
                ligne(
                    -1.5 + 0.02 * k,
                    -k * 0.62,
                    1.5 - 0.02 * k,
                    -k * 0.62,
                    rgba("#6E5A84", 160),
                    0.12,
                )
            for yn, h in ((-20.2, 3.4), (-26.2, 2.0)):
                remplir(
                    trace(
                        (-h * 0.32, yn),
                        (-h * 0.32, yn - h * 0.6),
                        (0, yn - h * 1.12),
                        (h * 0.32, yn - h * 0.6),
                        (h * 0.32, yn),
                    ),
                    "#F2B43E",
                )
                remplir(
                    trace(
                        (-h * 0.2, yn),
                        (-h * 0.2, yn - h * 0.5),
                        (0, yn - h * 0.86),
                        (h * 0.2, yn - h * 0.5),
                        (h * 0.2, yn),
                    ),
                    "#4A2E5E",
                )
            ligne(0, -39, 0, -43.4, "#FFD25E", 0.3)
            for s in (-1, 1):
                for k in range(3):
                    courbe(
                        0,
                        -39.4 - k * 0.9,
                        s * 1.0,
                        -39.8 - k * 0.9,
                        s * 0.8,
                        -41.0 - k * 0.9,
                        "#FFD25E",
                        0.24,
                    )

    def sala(x, base, e, toit="#E2622E", bord="#1F7A5A"):
        """Pavillon thaï aux toits superposés."""
        with repere(x, base, e):
            remplir(rect(-6, -0.9, 12, 0.9), "#FFF2DA")
            for k in range(5):
                remplir(
                    rect(-4.9 + k * 2.3, -5, 0.6, 4.2),
                    degrade(0, -5, 0, 0, "#C8323A", "#FFD25E"),
                )
            remplir(rect(-4.4, -4.4, 8.8, 3.4), rgba("#4A2444", 150))
            for l, y, h in ((7.4, -4.2, 2.5), (5.6, -6.0, 2.6), (3.8, -7.8, 3.4)):
                pan = trace(
                    (-l, y),
                    (-l * 0.62, y - h * 0.5, -l * 0.42, y - h),
                    (l * 0.42, y - h),
                    (l * 0.62, y - h * 0.5, l, y),
                )
                remplir(pan, toit)
                with decoupe(pan):
                    for k in range(26):
                        ligne(
                            -l + k * l / 12.5,
                            y - h,
                            -l + k * l / 12.5,
                            y,
                            rgba("#8E2A2E", 120),
                            0.12,
                        )
                trait(
                    trace(
                        (-l, y),
                        (-l * 0.62, y - h * 0.5, -l * 0.42, y - h),
                        (l * 0.42, y - h),
                        (l * 0.62, y - h * 0.5, l, y),
                        ferme=False,
                    ),
                    bord,
                    0.42,
                )
                ligne(-l, y, l, y, "#FFD25E", 0.3)
                for s in (-1, 1):
                    courbe(
                        s * l,
                        y,
                        s * (l + 0.8),
                        y - 0.2,
                        s * (l + 0.9),
                        y - 1.2,
                        "#FFD25E",
                        0.32,
                    )
                    courbe(
                        s * l * 0.42,
                        y - h,
                        s * (l * 0.42 + 0.2),
                        y - h - 0.8,
                        s * (l * 0.42 + 0.9),
                        y - h - 1.5,
                        "#FFD25E",
                        0.3,
                    )

    def rive():
        alea = random.Random(12)
        remplir(
            trace(
                (-2, 60), (20, 57.6, 44, 59), (52, 60.4, 55, 62.4), (55, 66), (-2, 66)
            ),
            degrade(0, 58, 0, 66, "#4E7E5A", "#2A5050"),
        )
        prang(17.6, 59.6, 0.42)
        prang(48.4, 60.2, 0.42)
        prang(33, 60.4, 1.0)
        prang(23.4, 61, 0.5)
        prang(42.8, 61, 0.5)
        for x, r in ((2, 3.0), (7, 2.4), (28.6, 1.5), (38, 1.5), (52, 2.0)):
            feuillu(
                x, 61 - r * 0.6, r * 1.2, r, "#1E4A4A", "#3E8E5E", "#C9D27E", alea, 0.8
            )
        sala(13.2, 63.2, 0.62)
        sala(33.2, 63.6, 0.56, "#F2B43E")
        sala(46.6, 63.4, 0.5)
        remplir(
            trace((-2, 63), (55, 63), (56, 65.8), (-2, 65.8)),
            degrade(0, 63, 0, 65.8, "#FFF0DC", "#C99EA8"),
        )
        for k in range(29):
            ligne(-1 + k * 2, 63.2, -1 + k * 2, 65.8, rgba("#8E5E7E", 110), 0.16)

    # 1.4 -- Baie de Phang Nga -------------------------------------------------

    def mer():
        remplir(
            rect(-1, 59, 102, 42),
            degrade(
                0, 59, 0, 94, "#FFC890", "#7EC9B9", "#1E9EA4", "#0E6A8E", "#0A4470"
            ),
        )
        alea = random.Random(77)
        reflets(60, 60, 82, ("#FFF6CC", "#FFD98A"), alea, 46, 4.6)
        vagues(61, 94, ("#D9FFF0", "#5ED2C4", "#0A5A84", "#FFE4B4"), alea, 260, -1, 101)

    def piton(base, contour, alea, touffes):
        """Karst rongé à sa base par la marée."""
        xs = [p[0] for p in contour]
        x1, x2 = min(xs), max(xs)
        ys = min(p[1] for p in contour)
        halo((x1 + x2) / 2, base + 0.4, (x2 - x1) * 0.62, 1.1, "#0A4A6A", 190)
        forme = trace(*lisser([*contour, contour[0]], 5))
        remplir(
            forme, degrade(x1, 0, x2, 0, "#FFDCB4", "#C99A94", "#7E6A8E", "#4E4A78")
        )
        with decoupe(forme):
            for _ in range(int((x2 - x1) * 5)):
                x, y = alea.uniform(x1, x2), alea.uniform(ys, base)
                l, h = alea.uniform(0.2, 0.7), alea.uniform(1.6, 6)
                remplir(
                    trace(
                        (x - l, y),
                        (x + l * 0.5, y - h * 0.2),
                        (x + l, y + h * 0.6),
                        (x, y + h),
                        (x - l * 0.6, y + h * 0.5),
                    ),
                    rgba(alea.choice(("#FFF0D2", "#4A3E6A", "#B9785E", "#3A5A5A")), 90),
                )
            halo((x1 + x2) / 2, base, (x2 - x1) * 0.9, 1.8, "#2A2A54", 190)
        for x, y, rx, ry in touffes:
            feuillu(x, y, rx, ry, "#1E4E44", "#3E8E4E", "#D2DC72", alea, 0.6)

    def pitons():
        alea = random.Random(1974)
        remplir(
            trace(
                (62, 59.4),
                (68, 55, 74, 56),
                (79, 51, 86, 53),
                (94, 49, 102, 52),
                (102, 59.6),
            ),
            rgba("#8E6AA0", 170),
        )
        piton(
            62.6,
            [
                (83.4, 62.6),
                (82.6, 56),
                (84.4, 48),
                (86.8, 43.4),
                (92, 42.4),
                (97, 45),
                (102, 44),
                (103, 62.6),
            ],
            alea,
            (
                (87, 44.6, 3.4, 2.0),
                (92.6, 42.8, 3.8, 2.4),
                (98.6, 44.8, 3.8, 2.2),
                (86, 51.6, 1.5, 1.8),
                (94.6, 52.4, 1.8, 1.4),
            ),
        )
        # Ko Tapu, plus étroit au pied qu'au sommet
        piton(
            64.4,
            [
                (72.2, 64.4),
                (71.0, 60),
                (69.8, 53.6),
                (70.0, 47.8),
                (72.6, 46.4),
                (76.0, 47.4),
                (76.8, 53),
                (75.6, 60),
                (74.9, 64.4),
            ],
            alea,
            ((71.6, 47.6, 1.9, 1.2), (74.8, 47.4, 2.0, 1.3), (76.0, 52.6, 0.9, 1.3)),
        )

    def bateau(x, y, e):
        """Ruea hang yao, le bateau à longue queue."""
        with repere(x, y, e):
            halo(0, 1.2, 17, 1.4, "#0A3E62", 190)
            ligne(12.6, -2.4, 21.4, 1.0, "#5E4A4E", 0.34)
            for k in range(8):
                courbe(
                    20.6,
                    0.9,
                    22 + k * 0.4,
                    -1.6 - 0.3 * (k % 3),
                    23 + k * 0.7,
                    0.6,
                    rgba("#FFFFFF", 200),
                    0.3,
                )
            coque = trace(
                (-19.4, -8.6),
                (-15.4, -2.6, -8, -2.2),
                (4, -1.8, 14, -3.6),
                (13.4, 0.2, 9.6, 1.2),
                (-6, 1.8, -10.4, 0.8),
                (-16, -1.4, -19.4, -8.6),
            )
            remplir(coque, degrade(0, -5, 0, 1.4, "#E9A05E", "#9A4E34", "#4E2434"))
            with decoupe(coque):
                for k, c in enumerate(("#FFFFFF", "#2F62C8", "#E2263A")):
                    courbe(
                        -19,
                        -7.4 + k * 0.7,
                        -14,
                        -1.6 + k * 0.62,
                        -7,
                        -1.4 + k * 0.6,
                        c,
                        0.42,
                    )
                    courbe(
                        -7,
                        -1.4 + k * 0.6,
                        4,
                        -1.0 + k * 0.6,
                        14,
                        -3.0 + k * 0.7,
                        c,
                        0.42,
                    )
            for px in (-5.4, -1.0, 3.6, 8.0):
                ligne(px, -2, px, -7.2, "#6E3A30", 0.28)
            remplir(
                trace(
                    (-7.2, -7.0),
                    (1.4, -9.0, 10, -7.0),
                    (9.6, -6.2),
                    (1.4, -8.0, -6.8, -6.2),
                ),
                degrade(0, -9, 0, -6, "#FFD25E", "#E2622E"),
            )
            for px, c, p in (
                (-3.4, "#2FA0C8", "#C98A66"),
                (1.2, "#E2566E", "#E2AE86"),
                (5.8, "#FFFFFF", "#C98A66"),
            ):
                remplir(
                    trace(
                        (px - 0.9, -2.0),
                        (px - 0.8, -4.2, px, -4.2),
                        (px + 0.8, -4.2, px + 0.9, -2.0),
                    ),
                    c,
                )
                ovale(px, -5.0, 0.62, 0.72, p)
                ovale(px, -5.4, 0.66, 0.42, "#2A1A24")
            remplir(
                trace((10.4, -3.0), (10.4, -6.4, 11.4, -6.6), (12.4, -6.4, 12.3, -3.2)),
                "#3E6A9E",
            )
            remplir(trace((9.8, -7.6), (11.3, -9.2), (12.8, -7.6)), "#E9C98A")
            ovale(11.3, -7.3, 0.66, 0.62, "#B9785A")
            for k, c in enumerate(
                ("#E2263A", "#FFD23E", "#3EB45E", "#F27AB4", "#FFFFFF")
            ):  # guirlandes de Mae Ya Nang
                courbe(
                    -19.0 + k * 0.35,
                    -8.2 + k * 0.5,
                    -20.0 + 0.2 * k,
                    -4.6,
                    -18.6 + k * 0.3,
                    -2.0 - 0.3 * k,
                    c,
                    0.46,
                )
            for k in range(7):
                ovale(
                    -19.3 + 0.32 * k,
                    -8.6 + k * 0.42,
                    0.42,
                    0.42,
                    ("#FF9A1E", "#FFFFFF")[k % 2],
                )

    # 1.5 -- Éléphant paré -----------------------------------------------------

    def elephant(x, y, e):
        clair, gris, sombre = "#C9BCCB", "#94879F", "#54486E"
        rouge, or_ = "#B8122E", "#FFC93E"
        with repere(x, y, e):
            halo(0, 0.4, 18, 1.9, "#14304A", 200)
            for pts, l in (
                ([(-2.6, -12), (-2.0, -6), (-2.6, -0.2)], (5.4, 4.0, 4.0)),
                ([(7.6, -12), (7.0, -6), (7.6, -0.2)], (5.6, 4.0, 3.8)),
            ):
                remplir(ruban(lisser(pts, 6), l), sombre)
            courbe(15.0, -20, 18.0, -14, 16.6, -8.4, gris, 0.8)
            for k in range(5):
                courbe(
                    16.6, -9, 16.2 + 0.3 * k, -6.6, 15.6 + 0.6 * k, -5.0, "#2E2444", 0.3
                )
            corps = trace(
                (-10, -20),
                (-7, -27.4, 2, -27.6),
                (12.6, -27.6, 15.0, -19.4),
                (16.0, -12, 13.4, -8),
                (2, -4.6, -8, -8),
                (-11, -13, -10, -20),
            )
            remplir(corps, degrade(0, -28, 0, -6, clair, gris, "#74688A"))
            for pts, l in (
                ([(-7.2, -15), (-7.4, -7), (-7.0, -0.2)], (6.6, 5.0, 4.8)),
                (
                    [(8.6, -18), (11.0, -14), (12.0, -7), (11.4, -0.2)],
                    (3.0, 8.0, 5.6, 4.8),
                ),
            ):
                axe = lisser(pts, 7)
                remplir(
                    ruban(axe, l),
                    degrade(pts[0][0] - 3, 0, pts[0][0] + 5, 0, clair, gris, "#74688A"),
                )
                px = pts[-1][0]
                for k in range(4):
                    courbe(
                        px - 2.0,
                        -2.8 - k * 1.2,
                        px,
                        -2.4 - k * 1.2,
                        px + 2.0,
                        -2.9 - k * 1.2,
                        rgba(sombre, 110),
                        0.18,
                    )
                for k in range(4):
                    ovale(px - 1.8 + k * 1.1, -0.35, 0.5, 0.42, "#F2E2D4")
                remplir(rect(px - 2.5, -5.2, 5.0, 0.7), or_)
                for k in range(5):
                    ovale(px - 2.0 + k, -4.2, 0.28, 0.34, rouge)
            # Caparaçon brodé
            tapis = trace(
                (-6.4, -26.2),
                (2, -28.6, 10.6, -26.0),
                (12.4, -18, 11.2, -10.4),
                (2.4, -8.2, -6.4, -10.6),
                (-7.6, -18, -6.4, -26.2),
            )
            remplir(tapis, degrade(0, -28, 0, -9, "#E2263E", rouge, "#7E0A2A"))
            with decoupe(tapis):
                for r, c in ((0.9, or_), (1.7, "#2A2E8E"), (2.3, or_)):
                    trait(
                        trace(
                            (-6.6 + r, -30),
                            (-7.7 + r, -18, -6.5 + r, -10.6 - r),
                            (2.4, -8.3 - r, 11.2 - r, -10.5 - r),
                            (12.5 - r, -18, 10.8 - r, -30),
                            ferme=False,
                        ),
                        c,
                        0.42,
                    )
                for px, py, r in (
                    (2.3, -17.6, 3.4),
                    (-3.0, -22, 1.4),
                    (7.4, -22, 1.4),
                    (-3.2, -14, 1.4),
                    (7.8, -14, 1.4),
                ):
                    corolle(px, py, r, 12, 0, or_, or_, 0.34, 0.1)
                    corolle(px, py, r * 0.7, 8, 0, "#FF7A5E", "#FFE9A0", 0.4, 0.1)
                    ovale(px, py, r * 0.2, r * 0.2, "#2A2E8E")
            for k in range(18):
                t = k / 17
                px = -6.2 + 17.2 * t
                ligne(
                    px,
                    -10.6 + 1.7 * math.sin(math.pi * t),
                    px,
                    -8.8 + 1.7 * math.sin(math.pi * t),
                    (or_, "#FFF2C4")[k % 2],
                    0.42,
                )
            # Palanquin doré et parasol à étages
            remplir(
                trace(
                    (-2.4, -27.4),
                    (-3.6, -31),
                    (-2.6, -30.6),
                    (2.2, -30.2, 7.0, -30.6),
                    (8.0, -31),
                    (6.8, -27.4),
                ),
                degrade(-3, 0, 8, 0, "#FFE68E", or_, "#B9701E"),
            )
            for k in range(6):
                ovale(-1.6 + k * 1.55, -28.7, 0.42, 0.6, rouge)
            ligne(2.3, -29, 2.3, -43.4, "#E9A82E", 0.42)
            for l, yb, h in ((6.6, -36.4, 2.6), (4.8, -39.0, 2.2), (3.1, -41.2, 2.2)):
                remplir(
                    trace(
                        (2.3 - l, yb),
                        (2.3 - l * 0.6, yb - h * 0.9, 2.3, yb - h),
                        (2.3 + l * 0.6, yb - h * 0.9, 2.3 + l, yb),
                    ),
                    degrade(2.3 - l, 0, 2.3 + l, 0, "#FFFFFF", "#FFEBC4", "#D9A08E"),
                )
                ligne(2.3 - l, yb, 2.3 + l, yb, or_, 0.42)
                for k in range(int(l * 2) + 1):
                    ligne(2.3 - l + k, yb, 2.3 - l + k, yb + 0.9, or_, 0.24)
            # Cornac
            remplir(
                trace(
                    (-8.8, -27.4),
                    (-9.4, -32.4, -7.6, -32.8),
                    (-5.6, -32.6, -5.8, -27.4),
                ),
                degrade(-9, 0, -5, 0, "#FFFFFF", "#D9CFE4"),
            )
            remplir(
                trace(
                    (-9.6, -27.6),
                    (-7.4, -29.4, -5.4, -28),
                    (-5.6, -25, -7.0, -22.6),
                    (-8.4, -22.8),
                    (-8.0, -25.6),
                    (-9.8, -26.4),
                ),
                "#2A2E8E",
            )
            remplir(
                ruban(
                    lisser([(-7.2, -32), (-9.4, -30), (-11.6, -30.4)], 5),
                    (1.2, 1.0, 0.7),
                ),
                "#FFFFFF",
            )
            ovale(-11.8, -30.5, 0.5, 0.5, "#C98A66")
            ovale(-7.7, -34.2, 1.25, 1.4, "#C98A66")
            remplir(
                trace(
                    (-9.0, -34.6),
                    (-8.8, -36.4, -7.4, -36.2),
                    (-6.2, -36, -6.5, -34.2),
                    (-7.6, -35.2, -9.0, -34.6),
                ),
                rouge,
            )
            ovale(-8.4, -34.2, 0.17, 0.2, "#2A1A24")
            # Trompe levée, défense, tête
            trompe = lisser(
                [
                    (-15.4, -20.6),
                    (-19.6, -15.8),
                    (-23.4, -15.0),
                    (-26.4, -18.4),
                    (-26.6, -23.4),
                    (-24.8, -26.6),
                ],
                8,
            )
            larg = (8.4, 5.2, 3.7, 2.9, 2.3, 1.9)
            remplir(ruban(trompe, larg), degrade(-27, 0, -14, 0, clair, gris))
            with decoupe(ruban(trompe, larg)):
                for k in range(6, len(trompe) - 1, 2):
                    (ax, ay), (bx, by) = trompe[k], trompe[k + 1]
                    d = math.hypot(bx - ax, by - ay) or 1
                    nx, ny = -(by - ay) / d * 2.4, (bx - ax) / d * 2.4
                    ligne(ax - nx, ay - ny, ax + nx, ay + ny, rgba(sombre, 110), 0.19)
            tete = trace(
                (-8.4, -24),
                (-9.6, -30.6, -14.0, -30.2),
                (-15.6, -31.4, -17.6, -29.8),
                (-20.6, -27.6, -20.0, -21.4),
                (-19.6, -17.6, -16.4, -16.2),
                (-13.0, -12.4, -9.4, -14.6),
                (-7.0, -18, -8.4, -24),
            )
            remplir(tete, radial(-16.6, -25, 12, "#DCD0DC", clair, gris))
            defense = trace(
                (-17.4, -17.2),
                (-20.6, -13.4, -25.2, -12.8),
                (-20.6, -11.2, -15.8, -15.0),
            )
            remplir(defense, degrade(-25, 0, -16, 0, "#FFFFFF", "#FFF0D2", "#D9B99A"))
            remplir(
                trace((-17.6, -17.4), (-15.4, -15.2), (-16.4, -14.4), (-18.6, -16.0)),
                or_,
            )
            oreille = trace(
                (-11.4, -27.2),
                (-6.0, -29.6, -3.6, -24.0),
                (-2.6, -18, -6.2, -13.6),
                (-8.2, -13.0, -9.6, -16.4),
                (-11.8, -19, -11.4, -27.2),
            )
            remplir(oreille, degrade(-11, 0, -3, 0, gris, "#A898AC", "#D9A8AE"))
            trait(
                trace(
                    (-10.4, -25.6),
                    (-6.6, -26.6, -5.2, -22.6),
                    (-4.8, -18, -6.8, -15.4),
                    ferme=False,
                ),
                rgba(sombre, 130),
                0.24,
            )
            # Frontal de perles
            front = trace(
                (-10.0, -28.6),
                (-13.8, -32.0, -18.4, -28.8),
                (-18.6, -26.4, -17.6, -24.6),
                (-16.4, -22.6, -15.6, -19.4),
                (-14.4, -23.0, -12.0, -24.6),
                (-10.2, -26, -10.0, -28.6),
            )
            remplir(front, degrade(-19, 0, -10, 0, "#F2485E", rouge))
            trait(front, or_, 0.46)
            corolle(-14.8, -26.6, 1.7, 10, 0, or_, "#FFF2C4", 0.4)
            ovale(-14.8, -26.6, 0.5, 0.5, "#2A2E8E")
            for k in range(4):
                ovale(-15.5 + 0.05 * k, -23.8 + k * 1.1, 0.34, 0.34, "#FFF2C4")
            ovale(-15.6, -18.6, 0.6, 0.9, or_)
            ovale(-17.9, -22.0, 0.72, 0.66, "#241A34")
            ovale(-18.1, -22.2, 0.22, 0.22, "#FFFFFF")
            courbe(-19.0, -22.8, -17.9, -23.5, -16.8, -22.6, sombre, 0.26)
            # Guirlande de jasmin
            for k in range(22):
                a = -math.pi / 2 + k * math.tau / 22
                ovale(
                    -24.4 + 1.9 * math.cos(a),
                    -23.4 + 3.2 * math.sin(a),
                    0.52,
                    0.52,
                    ("#FFFFFF", "#FFF2D2")[k % 2],
                )
            corolle(-24.4, -19.9, 1.0, 9, 0, "#FF7A1E", "#FFD23E", 0.4)
            for k in (-0.5, 0, 0.5):
                ligne(-24.4 + k, -19, -24.4 + k * 1.6, -16.4, "#FFFFFF", 0.34)
                ovale(-24.4 + k * 1.6, -16.2, 0.36, 0.5, "#E2263E")

    def berge():
        alea = random.Random(50)
        terre = trace((102, 80), (84, 81, 66, 86), (54, 88.6, 47, 95), (102, 95))
        remplir(terre, degrade(0, 80, 0, 95, "#A9C462", "#4E8E4E", "#1F5650"))
        with decoupe(terre):
            for _ in range(nombre(90)):
                x = alea.uniform(48, 101)
                y = alea.uniform(82, 95)
                courbe(
                    x,
                    y,
                    x + 0.3,
                    y - 1.0,
                    x + 0.9,
                    y - 1.8,
                    alea.choice(("#D9EC8A", "#7EB45A", "#2A6A4A")),
                    0.22,
                )

    # 1.6 -- Combattant et lotus -----------------------------------------------

    def combattant(x, y, e):
        """Betta aux couleurs du drapeau."""
        rouge, blanc, bleu = "#E2203A", "#FFF6F0", "#2A3AA8"

        def voile(bx, by, a1, a2, r, n, base, onde):
            """Nageoire en éventail, rayon par rayon."""
            bord = []
            for k in range(n * 3 + 1):
                t = k / (n * 3)
                a = math.radians(a1 + (a2 - a1) * t)
                q = r * (
                    0.92 + 0.10 * math.sin(k * math.tau / 3) + onde * math.sin(t * 5)
                )
                bord.append((bx + q * math.cos(a), by + q * math.sin(a)))
            nappe = trace(
                (bx - base * 0.5, by), *lisser(bord, 3), (bx + base * 0.5, by)
            )
            remplir(
                nappe,
                radial(bx, by, r * 1.02, bleu, bleu, blanc, rouge, rouge, "#A80E2E"),
            )
            rayons_ = QPainterPath()
            for k in range(n + 1):
                a = math.radians(a1 + (a2 - a1) * k / n)
                rayons_.moveTo(bx, by)
                rayons_.quadTo(
                    bx + r * 0.5 * math.cos(a + 0.08),
                    by + r * 0.5 * math.sin(a + 0.08),
                    bx + r * 0.98 * math.cos(a),
                    by + r * 0.98 * math.sin(a),
                )
            trait(rayons_, rgba("#FFFFFF", 90), 0.16)

        with repere(x, y, e):
            halo(0, 0, 15, 9, "#7EF2F2", 90)
            voile(4.6, 0, -74, 78, 10.6, 13, 1.2, 0.05)
            voile(1.2, -1.8, -128, -34, 7.6, 9, 4.4, 0.04)
            voile(0.6, 1.8, 20, 128, 8.2, 11, 5.0, 0.05)
            for d in (0, 0.8):
                courbe(
                    -4.6 + d,
                    1.8,
                    -5.0 + d,
                    5.4,
                    -3.0 + d,
                    8.0,
                    (rouge, blanc)[d > 0],
                    0.6,
                )
            corps = trace(
                (-9.6, -0.4),
                (-6.8, -3.2, -2, -2.8),
                (3, -2.4, 5.8, -1.0),
                (5.8, 1.0),
                (2, 2.4, -2.4, 2.6),
                (-7, 2.6, -9.6, -0.4),
            )
            remplir(corps, degrade(-9, 0, 6, 0, "#3A4AC4", bleu, blanc, rouge))
            with decoupe(corps):
                for i in range(8):
                    for j in range(5):
                        trait(
                            trace(
                                (-4.6 + i * 1.25 + 0.6 * (j % 2), -2.4 + j * 1.05),
                                (
                                    -3.8 + i * 1.25 + 0.6 * (j % 2),
                                    -1.9 + j * 1.05,
                                    -4.6 + i * 1.25 + 0.6 * (j % 2),
                                    -1.4 + j * 1.05,
                                ),
                                ferme=False,
                            ),
                            rgba("#FFFFFF", 150),
                            0.17,
                        )
            courbe(-5.6, -2.2, -4.4, 0, -5.8, 2.0, "#14206E", 0.3)
            plume(-4.4, 0.6, 24, 4.0, 1.7, blanc, rouge)
            oeil(-7.6, -0.7, 0.62, "#FFD23E")
            courbe(-9.6, -0.3, -8.9, 0.3, -8.2, 0.3, "#14206E", 0.24)
        for dx, dy, r in ((-11.6, -3, 0.5), (-12.4, -5.4, 0.36), (-11, -7, 0.28)):
            ovale(x + dx * e, y + dy * e, r, r, rgba("#E9FFFF", 190))

    def lotus(x, y, r):
        halo(x, y + r * 0.3, r * 1.6, r * 0.4, "#0A3E62", 150)
        for n, l, c1, c2 in (
            (7, 1.0, "#E2569A", "#FFB4D2"),
            (5, 0.84, "#F27AB4", "#FFD9E9"),
            (3, 0.72, "#FFA8CE", "#FFFFFF"),
        ):
            for k in range(n):
                a = -90 + (k - (n - 1) / 2) * 150 / n
                plume(x, y, a, r * 1.5 * l, r * 0.6, c1, rgba(c2, 220))
        ovale(x, y - r * 0.2, r * 0.26, r * 0.2, "#FFD23E")

    def bassin():
        for x, y, r in (
            (4.4, 78.4, 4.4),
            (14.6, 76.6, 3.4),
            (39.4, 79.6, 3.4),
            (1.4, 92.6, 3.6),
            (43.4, 92, 3.2),
        ):
            remplir(
                trace(
                    (x, y),
                    (x + r * 0.9, y - r * 0.16),
                    (x + r * 1.1, y - r * 0.6, x, y - r * 0.44),
                    (x - r * 1.3, y - r * 0.4, x - r * 1.0, y + r * 0.1),
                    (x - r * 0.7, y + r * 0.5, x + r * 0.2, y + r * 0.42),
                    (x + r * 0.9, y + r * 0.36, x + r * 0.98, y + r * 0.08),
                ),
                degrade(x - r, y - r, x + r, y + r, "#C4E27E", "#4EA45E", "#1E6A5A"),
            )
            for a in range(-150, 200, 40):
                ligne(
                    x,
                    y,
                    x + r * 0.8 * math.cos(math.radians(a)),
                    y + r * 0.3 * math.sin(math.radians(a)),
                    rgba("#E9F7B4", 130),
                    0.13,
                )
        lotus(8.4, 77.4, 2.5)
        lotus(41, 78.6, 1.8)
        lotus(44, 90.8, 1.9)

    # 1.7 -- Ratchaphruek ------------------------------------------------------

    def ratchaphruek():
        """Grappes dorées du cassier, fleur nationale."""
        alea = random.Random(2001)
        branche(
            [(103, 3), (92, 4.4), (82, 3.4), (70, 1.4)],
            (1.9, 1.5, 1.0, 0.4),
            "#3A2240",
            "#7E4E44",
            "#E9A46E",
        )
        for x, y, a in (
            (99, 3.4, 60),
            (90, 4, 112),
            (84, 3.4, 40),
            (76, 2.2, 130),
            (72, 1.6, 164),
        ):
            for k in range(4):
                for s in (-1, 1):
                    px, py = x + (1.6 + 1.9 * k) * math.cos(math.radians(a)), y + (
                        1.6 + 1.9 * k
                    ) * math.sin(math.radians(a))
                    feuille(
                        px,
                        py,
                        a + s * 56,
                        3.4,
                        1.5,
                        ("#2E7E4E", "#4E9E4E")[k % 2],
                        "#C4E27E",
                    )
        for x, y, h in ((97.4, 4, 23), (90.0, 5, 28), (82.4, 4, 20), (75.4, 2.6, 13.6)):
            courbe(x, y, x + 0.7, y + h * 0.5, x, y + h, "#7EA43E", 0.3)
            n = int(h * 1.35)
            for k in range(n):
                t = k / n
                ampl = 2.9 * (1 - t) ** 0.7 + 0.35
                px = (
                    x
                    + 0.5 * math.sin(math.pi * t)
                    + ampl * (1 if k % 2 else -1) * alea.uniform(0.35, 1)
                )
                py = y + 2 + (h - 1.4) * t
                ligne(
                    x + 0.4 * math.sin(math.pi * t), py - 1.0, px, py, "#9EC24E", 0.17
                )
                if t < 0.7:
                    corolle(
                        px,
                        py,
                        1.5 - 0.5 * t,
                        5,
                        alea.uniform(0, 72),
                        "#FFC01E",
                        "#FFF08E",
                        0.62,
                        0.0,
                    )
                    for q in range(3):
                        courbe(
                            px,
                            py,
                            px + 0.3 * (q - 1),
                            py + 0.7,
                            px + 0.55 * (q - 1),
                            py + 1.0,
                            "#C8761E",
                            0.13,
                        )
                else:
                    ovale(px, py, 0.6 - 0.2 * t, 0.72 - 0.2 * t, "#E9D23E")

    def kanok():
        """Frise de flammes kanok, or sur laque rouge."""
        remplir(rect(-1, 94.2, 102, 7), degrade(0, 94, 0, 100, "#A8122E", "#6E0A2A"))
        for y in (94.2, 99.5):
            remplir(rect(-1, y, 102, 0.5), "#FFC93E")
        for i in range(16):
            x = 3 + i * 6.3
            for s in (-1, 1):
                for a, l, w in (
                    (-90 + s * 14, 3.5, 0.95),
                    (-90 + s * 46, 3.1, 0.9),
                    (-90 + s * 78, 2.7, 0.8),
                ):
                    plume(x + s * 0.2, 98.9, a, l, w, "#FFC93E", "#FFF2C4")
                courbe(
                    x + s * 2.2,
                    98.8,
                    x + s * 3.1,
                    98.4,
                    x + s * 2.7,
                    97.6,
                    "#FFC93E",
                    0.3,
                )
            ovale(x, 98.6, 0.6, 0.55, "#2A2E8E")
            ovale(x + 3.15, 95.9, 0.42, 0.42, "#FFC93E")
            ovale(x + 3.15, 98.9, 0.3, 0.3, "#FFF2C4")

    # 1.8 -- Drapeau -----------------------------------------------------------

    def drapeau():
        l, h = 19.5, 13.0
        with cadre_drapeau(l, h):
            painter.fillRect(QRectF(0, 0, l, h), QColor("#A51931"))
            painter.fillRect(QRectF(0, h / 6, l, h * 4 / 6), QColor("#F4F5F8"))
            painter.fillRect(QRectF(0, h / 3, l, h / 3), QColor("#2D2A4A"))

    # 1.9 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        for x, y, r in (
            (46, 8, 1.7),
            (54, 17, 1.3),
            (62, 7, 1.9),
            (69, 30, 1.1),
            (50, 27, 1.0),
            (57.6, 30.6, 0.8),
            (12, 24, 1.8),
            (6, 36, 1.3),
            (20, 33, 1.0),
            (66, 38, 0.7),
            (45.4, 36, 0.8),
            (13, 44, 0.8),
            (79, 38, 0.9),
        ):
            lanterne(x, y, r)
        mer()
        pitons()
        rive()
        bateau(33.4, 71.0, 0.84)
        bassin()
        berge()
        combattant(23, 85.6, 0.84)
        ratchaphruek()
        elephant(77, 91.6, 0.96)
        kanok()
        assombrir_bords("#1E0E4E", 100)
        drapeau()
    finally:
        painter.restore()
