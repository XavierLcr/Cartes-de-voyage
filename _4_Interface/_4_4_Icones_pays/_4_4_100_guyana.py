################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.100 – Guyana                                                             #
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


def draw_guyana_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    Matin doré au Guyana : les chutes Kaieteur plongent d'un seul jet dans leur
    gorge, barrées d'un arc-en-ciel. Un hoazin huppé — le « faisan de Canje » — se
    pose au-dessus de la tour rouge et blanche du marché de Stabroek, face au grand
    toit de palmes de l'Umana Yana ; un jaguar traverse à la nage la rivière couleur
    de thé, entre les nénuphars géants où veille une rainette dorée.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (43.6, 19.0)

    # 1.1 -- Outils ------------------------------------------------------------

    def nombre(n):
        """Nombre d'éléments de texture, adapté à la taille."""
        return max(4, int(n * densite))

    def rgba(couleur, alpha=255):
        q = QColor(couleur)
        q.setAlpha(max(0, min(255, int(alpha))))
        return q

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

    # 1.2 -- Ciel et plateau de Pakaraima --------------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 52),
            degrade(0, 0, 0, 48, "#1E5EC0", "#3EA8E2", "#A2E4E6", "#FFF0B0", "#FFD486"),
        )
        halo(*SOLEIL, 50, 32, "#FFF8B8", 235)
        rayons(*SOLEIL, 36, 122, "#FFFDDC", 54)
        ovale(*SOLEIL, 5.8, 5.8, "#FFFFEE")
        alea = random.Random(1966)
        for x, y, l, h in ((36, 7.6, 10, 2.6), (8, 27, 11, 2.8), (62, 28, 9, 2.0)):
            nuage(x, y, l, h, "#FFFFFF", "#FFF0CC", "#7EBEDC", alea, 30)

    def sous_bois(forme, zone, tons, n, r, graine):
        """Canopée : fond dégradé puis arcs clairs et sombres."""
        alea = random.Random(graine)
        x1, y1, x2, y2 = zone
        remplir(forme, degrade(0, y1, 0, y2, *tons[:3]))
        with decoupe(forme):
            for _ in range(nombre(n)):
                x, y = alea.uniform(x1, x2), alea.uniform(y1, y2)
                t = r * alea.uniform(0.7, 1.3)
                courbe(
                    x - t,
                    y + 0.5 * t,
                    x,
                    y - t,
                    x + t,
                    y + 0.5 * t,
                    alea.choice(tons[3:]),
                    0.5 * r,
                )

    def plateau():
        for pts, tons in (
            (
                (
                    (-2, 40),
                    (8, 36.4),
                    (12, 33.6),
                    (26, 33.2),
                    (30, 37),
                    (44, 38.4),
                    (58, 37.4),
                    (64, 32.4),
                    (80, 31.6),
                    (85, 35.6),
                    (102, 34.4),
                ),
                ("#8EC4DE", "#B8E2DA"),
            ),
            (
                (
                    (-2, 42),
                    (14, 39.4),
                    (34, 41.0),
                    (54, 40.6),
                    (72, 38.6),
                    (88, 40.4),
                    (102, 38.4),
                ),
                ("#5EA8A8", "#8ED2A8"),
            ),
        ):
            remplir(
                trace((-2, 50), *lisser(pts, 5), (102, 50)),
                degrade(0, 32, 0, 46, *tons),
            )
        halo(46, 42, 60, 4, "#FFFCE2", 170)

    # 1.3 -- Chutes Kaieteur ---------------------------------------------------

    def gorge():
        alea = random.Random(226)
        # Paroi en amphithéâtre
        paroi = trace(
            (-2, 76),
            (-2, 44),
            (20, 42.6, 37, 44.4),
            (51, 44.4),
            (68, 42.6, 102, 44),
            (102, 76),
        )
        remplir(
            paroi, degrade(0, 43, 0, 72, "#F2B47A", "#C87450", "#7E4448", "#3E3444")
        )
        with decoupe(paroi):
            for k in range(nombre(60)):
                x = 8 + 74 * (k + alea.random()) / nombre(60)
                y = 43 + alea.uniform(0, 3)
                remplir(
                    rect(x, y, alea.uniform(0.6, 2.2), 30),
                    rgba(
                        alea.choice(("#FFD9A0", "#6E3A44", "#A85A48", "#4E2E40")), 105
                    ),
                )
            for k in range(6):
                y = 48 + 4.2 * k
                for j in range(12):
                    x = 8 + 6.4 * j + alea.uniform(-2, 2)
                    courbe(
                        x,
                        y,
                        x + 2.4,
                        y + alea.uniform(-0.6, 0.6),
                        x + 5,
                        y + 0.2,
                        rgba("#3E2438", 150),
                        0.36,
                    )
            halo(44, 58, 13, 18, "#2E2436", 120)
        # Canopée du plateau et rivière Potaro
        for contour, zone, graine in (
            (
                (
                    (26, 45),
                    (27, 42.0),
                    (34, 41.4, 44, 39.8),
                    (54, 41.4, 61, 42.0),
                    (62, 45),
                ),
                (28, 39, 60, 48),
                5,
            ),
            (
                (
                    (-2, 50),
                    (-2, 40.6),
                    (10, 38.8, 22, 40.4),
                    (32, 40.8, 38.4, 43.6),
                    (37.2, 45.8),
                    (22, 45.2, 8, 47.4),
                    (-2, 50),
                ),
                (-2, 39, 39, 49),
                3,
            ),
            (
                (
                    (102, 50),
                    (102, 40.2),
                    (88, 38.8, 74, 40.0),
                    (60, 40.6, 50, 43.6),
                    (51, 45.8),
                    (66, 45.0, 82, 47.2),
                    (102, 50),
                ),
                (50, 39, 102, 49),
                4,
            ),
        ):
            sous_bois(
                trace(*contour),
                zone,
                ("#8ED25E", "#3EA254", "#1E6E4E", "#C4EE7E", "#1E7E4E", "#5EC25E"),
                3.2 * (zone[2] - zone[0]),
                1.0,
                graine,
            )
        remplir(
            trace(
                (45.0, 40.6),
                (46.0, 40.6),
                (43.6, 41.8, 47.4, 42.8),
                (50.0, 43.6, 51.4, 44.8),
                (37.0, 44.8),
                (38.6, 43.6, 41.6, 42.8),
                (42.6, 41.8, 45.0, 40.6),
            ),
            degrade(0, 40, 0, 45, "#FFF6D2", "#F2C47E", "#C8803E"),
        )

    def cascade():
        alea = random.Random(741)
        x1, x2, haut, bas = 37.0, 51.2, 44.2, 71.0
        n = 18
        bords = [x1 + (x2 - x1) * k / n for k in range(n + 1)]
        nappe = trace(
            (x1, haut),
            *[(x, haut + 0.5 * math.sin(1.9 * x)) for x in bords],
            (x2, haut),
            (x2 + 0.7, 60, x2 + 1.0, bas),
            (x1 - 1.0, bas),
            (x1 - 0.7, 60, x1, haut)
        )
        remplir(
            nappe, degrade(0, haut, 0, bas, "#F2BE72", "#FFEBC4", "#FFFFFF", "#F2FCFF")
        )
        with decoupe(nappe):
            for k in range(nombre(90)):
                x = x1 + (x2 - x1) * alea.random()
                y = haut + (bas - haut) * alea.random() ** 1.4
                l = alea.uniform(3, 11)
                d = 0.06 * (x - 44)
                courbe(
                    x,
                    y,
                    x + d * 0.5,
                    y + l * 0.5,
                    x + d,
                    y + l,
                    rgba(
                        alea.choice(
                            ("#FFFFFF", "#C4E6EE", "#E2B878", "#FFFFFF", "#8ECCDA")
                        ),
                        215,
                    ),
                    alea.uniform(0.16, 0.6),
                )
            for k in range(26):
                x = x1 + (x2 - x1) * (k + 0.5) / 26
                courbe(
                    x,
                    haut,
                    x,
                    haut + 2,
                    x + 0.02 * (x - 44),
                    haut + alea.uniform(3, 7),
                    rgba(("#A8642E", "#FFF2C8")[k % 2], 170),
                    0.34,
                )
        # Brume et arc-en-ciel
        for x, y, rx, ry, a in (
            (44, 70, 17, 6, 245),
            (36, 67, 9, 6, 170),
            (53, 67.4, 9, 6, 170),
            (44, 63, 11, 7, 120),
        ):
            halo(x, y, rx, ry, "#FFFFFF", a)
        with decoupe(trace((16, 74), (16, 44), (74, 44), (74, 74))):
            for k, c in enumerate(
                ("#F2504E", "#FF9E3E", "#FFE24E", "#5EC86E", "#3E9EE2", "#7E5EC8")
            ):
                r = 21.0 - 0.72 * k
                trait(
                    trace(
                        (44 - r, 74),
                        (44 - r, 74 - r * 0.55, 44 - r * 0.55, 74 - r, 44, 74 - r),
                        (44 + r * 0.55, 74 - r, 44 + r, 74 - r * 0.55, 44 + r, 74),
                        ferme=False,
                    ),
                    rgba(c, 135),
                    0.78,
                )

    def versants():
        tons = ("#5EB452", "#1E7E4C", "#0E4E42", "#A8E06A", "#0E5E44", "#3EA254")
        sous_bois(
            trace(
                (-2, 76),
                (-2, 51),
                (8, 49.6, 15, 53.4),
                (22, 58, 26, 64),
                (30, 69.6, 34, 72.4),
                (30, 76),
            ),
            (-2, 50, 34, 75),
            tons,
            190,
            1.2,
            7,
        )
        sous_bois(
            trace(
                (102, 76),
                (102, 50.4),
                (88, 48.4, 78, 51.4),
                (68, 56, 63, 63.4),
                (58.4, 69.6, 54, 72.4),
                (58, 76),
            ),
            (54, 49, 102, 75),
            tons,
            230,
            1.2,
            8,
        )

    # 1.4 -- Rives : Umana Yana et marché de Stabroek --------------------------

    def umana_yana(x, y, e):
        """Grand carbet conique des Wai-Wai, à Georgetown."""
        alea = random.Random(1972)
        with repere(x, y, e):
            halo(0, 0.2, 13, 1.3, "#0E3A2E", 190)
            remplir(
                rect(-9.4, -4.6, 18.8, 4.6), degrade(-9, 0, 9, 0, "#8E5E3A", "#4E3232")
            )
            for k in range(9):
                ligne(-9 + 2.25 * k, -4.8, -9 + 2.25 * k, 0.1, "#E2B47A", 0.52)
            remplir(rect(-1.6, -4.4, 3.2, 4.4), "#FFD98E")
            toit = trace(
                (-12.6, -3.2),
                (-7.4, -9.6, -2.4, -20.2),
                (-1.0, -23.6),
                (0, -25.2),
                (1.0, -23.6),
                (2.4, -20.2),
                (7.4, -9.6, 12.6, -3.2),
                (0, -1.8, -12.6, -3.2),
            )
            remplir(toit, degrade(-12, 0, 12, 0, "#FFE2A0", "#D9A25E", "#8E5E42"))
            with decoupe(toit):
                for k in range(6):
                    yy = -21 + 3.5 * k
                    larg = 1.6 + 2.0 * k
                    courbe(
                        -larg - 1,
                        yy + 0.4,
                        0,
                        yy + 1.6,
                        larg + 1,
                        yy + 0.4,
                        rgba("#7E4A32", 130),
                        0.36,
                    )
                for _ in range(nombre(90)):
                    t = alea.uniform(-1, 1)
                    yy = alea.uniform(-21, -4)
                    s = 0.3 + (yy + 22) / 22
                    courbe(
                        9.5 * t * s * 0.7,
                        yy,
                        9.5 * t * s * 0.82,
                        yy + 1.2,
                        9.5 * t * s,
                        yy + 2.8,
                        rgba(alea.choice(("#FFF2C4", "#8E5636", "#6E4232")), 150),
                        0.24,
                    )

    def marche(x, y, e):
        """Marché de Stabroek : halles de fonte et tour-horloge."""
        rouge, sombre, blanc = "#D2303E", "#8E1E3A", "#FFF9F0"
        with repere(x, y, e):
            halo(0, 0.4, 19, 1.4, "#0E3A2E", 190)
            for s in (-1, 1):  # halles
                for k in range(2):
                    px = s * (6.6 + 6.4 * k)
                    remplir(
                        rect(px - 3.2, -6.4, 6.4, 6.6),
                        degrade(px - 3, 0, px + 3, 0, blanc, "#E2D2D8"),
                    )
                    remplir(
                        trace((px - 3.7, -6.2), (px, -9.8), (px + 3.7, -6.2)),
                        degrade(px - 3, 0, px + 3, 0, rouge, sombre),
                    )
                    remplir(
                        trace((px - 2.2, -6.6), (px, -8.8), (px + 2.2, -6.6)), blanc
                    )
                    for j in range(5):
                        ligne(
                            px - 1.4 + 0.7 * j,
                            -6.6,
                            px - 1.4 + 0.7 * j,
                            -7.0 - 0.9 * (1 - abs(j - 2) / 2),
                            rouge,
                            0.15,
                        )
                    for j in range(3):
                        remplir(
                            trace(
                                (px - 2.8 + 2.0 * j, 0),
                                (px - 2.8 + 2.0 * j, -3.4),
                                (px - 2.0 + 2.0 * j, -4.8, px - 1.2 + 2.0 * j, -3.4),
                                (px - 1.2 + 2.0 * j, 0),
                            ),
                            "#4E2A42",
                        )
                    ligne(px - 3.2, -5.4, px + 3.2, -5.4, rouge, 0.42)
            # Tour
            remplir(
                rect(-3.0, -22.0, 6.0, 22.2),
                degrade(-3, 0, 3, 0, "#FFFFFF", blanc, "#CFC0CE"),
            )
            for px in (-3.0, 3.0):
                ligne(px, -22, px, 0, rouge, 0.62)
            for yy in (-5.6, -10.0, -16.4, -21.8):
                ligne(-3.2, yy, 3.2, yy, rouge, 0.62)
            for s in (-1, 1):
                ligne(-2.7 * s, -10.2, 2.7 * s, -5.8, rgba(rouge, 220), 0.3)
            remplir(
                trace((-1.6, 0.2), (-1.6, -3.2), (0, -5.2, 1.6, -3.2), (1.6, 0.2)),
                "#4E2A42",
            )
            ovale(0, -13.2, 2.35, 2.35, rouge)
            ovale(0, -13.2, 1.95, 1.95, "#FFFFFF")
            for k in range(12):
                a = math.tau * k / 12
                ligne(
                    1.5 * math.cos(a),
                    -13.2 + 1.5 * math.sin(a),
                    1.8 * math.cos(a),
                    -13.2 + 1.8 * math.sin(a),
                    "#2A1A2E",
                    0.16,
                )
            ligne(0, -13.2, 0.75, -14.0, "#2A1A2E", 0.26)
            ligne(0, -13.2, -0.3, -11.8, "#2A1A2E", 0.18)
            for px in (-1.4, 0, 1.4):
                remplir(rect(px - 0.42, -20.8, 0.84, 3.2), "#6E3A52")
            remplir(rect(-4.4, -23.0, 8.8, 1.1), rouge)  # galerie
            for k in range(9):
                ligne(-4.2 + 1.05 * k, -24.6, -4.2 + 1.05 * k, -22.8, rouge, 0.2)
            ligne(-4.3, -24.6, 4.3, -24.6, rouge, 0.3)
            remplir(
                rect(-2.5, -26.4, 5.0, 3.6), degrade(-2.5, 0, 2.5, 0, blanc, "#CFC0CE")
            )
            for px in (-1.5, 0, 1.5):
                remplir(rect(px - 0.45, -26.0, 0.9, 2.6), "#5E2E46")
            remplir(
                trace((-3.6, -26.2), (-1.0, -29.4, 0, -33.6), (1.0, -29.4, 3.6, -26.2)),
                degrade(-3.4, 0, 3.4, 0, "#FF6A5E", rouge, sombre),
            )
            ligne(0, -33.4, 0, -35.4, "#FFD25E", 0.3)

    def riviere():
        alea = random.Random(94)
        remplir(
            rect(-1, 71.6, 102, 26),
            degrade(
                0, 71, 0, 95, "#FFE6B0", "#E2A058", "#A85E36", "#5E3434", "#2E2230"
            ),
        )
        halo(44, 72, 26, 4, "#FFFFFF", 200)
        for s in (-1, 1):  # berges
            berge = trace(
                (44 + 60 * s, 71),
                (44 + 40 * s, 70.6, 44 + 14 * s, 71.4),
                (44 + 30 * s, 72.4, 44 + 36 * s, 73.8),
                (44 + 48 * s, 74.6, 44 + 60 * s, 75.4),
            )
            remplir(berge, degrade(0, 70, 0, 75, "#F6D890", "#C48E52"))
        reflets(SOLEIL[0], 73, 94, ("#FFFFFF", "#FFE9A8", "#FFCF6E"), alea, 170, 1.9)
        vagues(75, 94, ("#FFE2A8", "#F2BE78", "#4E2A32"), alea, 130, -1, 101)

    # 1.5 -- Rivière : jaguar, nénuphars géants, rainette ----------------------

    def tache(x, y, r, a):
        with repere(x, y, r, a):
            for k in range(4):
                b = math.radians(90 * k)
                ovale(0.82 * math.cos(b), 0.72 * math.sin(b), 0.4, 0.34, "#3A1E24")
            ovale(0, 0, 0.52, 0.42, rgba("#B8642E", 190))

    def jaguar(x, y, e):
        """Animal national, ici nageant tête haute."""
        fauve, or_, creme, nuit = "#E9A03E", "#FFD078", "#FFF4DC", "#3A1E24"
        with repere(x, y, e):
            halo(-3, 1.2, 24, 2.4, "#2E1826", 200)
            # Queue et dos émergés
            remplir(
                ruban(
                    lisser(
                        [(-22.4, 1.8), (-23.4, -1.8), (-25.2, -5.2), (-23.0, -8.6)], 9
                    ),
                    (1.9, 1.9, 1.9, 1.7),
                ),
                degrade(0, -9, 0, 1, fauve, "#C87A32"),
            )
            ovale(-23.0, -8.6, 0.95, 0.95, nuit)
            for px, py in ((-23.7, -2.4), (-24.6, -5.0)):
                courbe(px - 0.9, py + 0.4, px, py - 0.2, px + 0.9, py - 0.4, nuit, 0.6)
            dos = trace(
                (-19.4, 1.0),
                (-18.6, -5.4, -12.6, -6.4),
                (-6.4, -5.0, -2.6, -6.6),
                (2.4, -10.0, 6.4, -9.6),
                (9.6, -5, 9.0, 1.4),
                (-5, 2.2, -19.4, 1.0),
            )
            remplir(dos, degrade(0, -9, 0, 1.6, or_, fauve, "#A85E2E"))
            with decoupe(dos):
                for k, (px, py, r) in enumerate(
                    (
                        (-16.4, -2.6, 1.25),
                        (-13.4, -4.6, 1.2),
                        (-12.6, -1.2, 1.35),
                        (-9.4, -3.6, 1.35),
                        (-8.4, -0.2, 1.2),
                        (-5.4, -2.6, 1.4),
                        (-3.4, -5.0, 1.15),
                        (-1.6, -1.4, 1.4),
                        (1.2, -4.4, 1.35),
                        (2.4, -0.6, 1.3),
                        (3.8, -7.2, 1.1),
                    )
                ):
                    tache(px, py, r, 24 * k)
                halo(-6, 1.4, 15, 1.3, "#FFE2A8", 130)
            with repere(8.4, -7.6, 1.42, 3):
                for s in (-1, 1):
                    ovale(4.3 * s, -4.5, 1.85, 1.75, fauve)
                    ovale(4.3 * s, -4.3, 1.1, 1.05, "#6E3A32")
                tete = trace(
                    (0, -5.7),
                    (3.4, -5.7, 5.0, -2.7),
                    (6.1, -0.2, 5.4, 1.8),
                    (4.4, 4.2, 2.6, 5.0),
                    (0, 6.2, -2.6, 5.0),
                    (-4.4, 4.2, -5.4, 1.8),
                    (-6.1, -0.2, -5.0, -2.7),
                    (-3.4, -5.7, 0, -5.7),
                )
                remplir(tete, degrade(0, -5.6, 0, 5, or_, fauve, "#F2B868"))
                with decoupe(tete):
                    for s in (-1, 1):
                        halo(1.7 * s, 3.2, 2.7, 2.1, creme, 250)
                        halo(2.3 * s, -2.4, 1.5, 0.8, creme, 220)
                        for px, py, r in (
                            (0.7, -4.6, 0.36),
                            (1.9, -4.2, 0.4),
                            (3.1, -3.6, 0.42),
                            (0.5, -3.4, 0.3),
                            (1.5, -3.2, 0.3),
                            (4.4, -1.4, 0.42),
                            (4.8, 0.4, 0.4),
                            (4.3, 1.9, 0.38),
                            (3.4, 0.9, 0.3),
                            (3.5, 3.0, 0.32),
                        ):
                            ovale(px * s, py, r, r * 0.8, nuit)
                        courbe(
                            1.0 * s, -0.6, 0.8 * s, 0.6, 1.0 * s, 1.5, "#A85E2E", 0.3
                        )
                for s in (-1, 1):
                    remplir(
                        trace(
                            (0.9 * s, -0.2),
                            (2.1 * s, -2.1, 3.7 * s, -1.4),
                            (3.1 * s, 0.4, 0.9 * s, -0.2),
                        ),
                        nuit,
                    )
                    ovale(2.3 * s, -0.8, 0.84, 0.7, "#D9E25E")
                    ovale(2.25 * s, -0.8, 0.36, 0.42, "#140A12")
                    ovale(2.25 * s - 0.28, -1.06, 0.2, 0.2, "#FFFFFF")
                remplir(
                    trace(
                        (-1.15, 1.6),
                        (0, 1.1, 1.15, 1.6),
                        (0.7, 2.7, 0, 2.9),
                        (-0.7, 2.7, -1.15, 1.6),
                    ),
                    "#D2606E",
                )
                ligne(0, 2.9, 0, 3.5, nuit, 0.22)
                for s in (-1, 1):
                    courbe(0, 3.5, 1.0 * s, 4.4, 2.1 * s, 3.7, nuit, 0.25)
                    for k in range(3):
                        ovale(
                            s * (1.4 + 0.55 * k), 2.7 + 0.34 * (k % 2), 0.14, 0.14, nuit
                        )
                        courbe(
                            s * (1.6 + 0.4 * k),
                            2.9,
                            s * 4.8,
                            2.2 + 0.7 * k,
                            s * 7.6,
                            2.6 + 1.1 * k,
                            rgba("#FFFFFF", 235),
                            0.14,
                        )
            # Ligne d'eau et sillage
            for k in range(5):
                courbe(
                    -20 + 1.4 * k,
                    1.6 + 0.8 * k,
                    -4,
                    3.4 + 1.0 * k,
                    17 - 1.4 * k,
                    1.2 + 0.85 * k,
                    rgba(("#FFF2C8", "#5E3232")[k % 2], 220 - 30 * k),
                    0.62 - 0.07 * k,
                )
            for s, px in ((-1, 0.5), (1, 16.8)):
                courbe(px, 0.6, px + 2 * s, 2.0, px + 6.4 * s, 2.4, "#FFFFFF", 0.42)

    def feuille_geante(x, y, r):
        """Feuille de Victoria amazonica au rebord relevé."""
        h = r * 0.34
        ovale(x + 0.3, y + 0.55 + 0.1 * r, r * 1.03, h * 1.05, rgba("#1E1020", 130))
        remplir(
            trace(
                (x - r, y),
                (x - r * 0.97, y + 0.12 * r + h * 0.9, x, y + 0.13 * r + h),
                (x + r * 0.97, y + 0.12 * r + h * 0.9, x + r, y),
            ),
            degrade(x - r, 0, x + r, 0, "#D2607E", "#A83A5E", "#5E2446"),
        )
        ovale(x, y, r, h, degrade(x - r, 0, x + r, 0, "#A8E07A", "#4EB45E", "#1E7E52"))
        ovale(
            x,
            y + 0.03 * r,
            r * 0.93,
            h * 0.9,
            degrade(x - r, y - h, x + r, y + h, "#C4EE8E", "#5EBE62", "#2E9256"),
        )
        for k in range(14):
            a = math.tau * k / 14
            ligne(
                x,
                y,
                x + r * 0.9 * math.cos(a),
                y + h * 0.87 * math.sin(a),
                rgba("#F2FFC4", 150),
                0.16,
            )
        for t in (0.35, 0.65):
            for k in range(14):
                a, b = math.tau * k / 14, math.tau * (k + 1) / 14
                m = (a + b) / 2
                courbe(
                    x + r * t * math.cos(a),
                    y + h * t * math.sin(a),
                    x + r * (t + 0.1) * math.cos(m),
                    y + h * (t + 0.1) * math.sin(m),
                    x + r * t * math.cos(b),
                    y + h * t * math.sin(b),
                    rgba("#F2FFC4", 110),
                    0.12,
                )

    def victoria(x, y, r):
        """Fleur nationale : blanche la première nuit, rose la suivante."""
        with repere(x, y, r):
            for n, l, ouverture, c in (
                (11, 1.5, 84, ("#FFFFFF", "#FFC4D9")),
                (9, 1.4, 62, ("#FFFFFF", "#FFE2EC")),
                (7, 1.25, 38, ("#FFFFFF", "#FFF2F4")),
                (5, 1.05, 20, ("#FFFFFF", "#FFDCE6")),
            ):
                for k in sorted(range(n), key=lambda i: -abs(i - (n - 1) / 2)):
                    a = -ouverture + 2 * ouverture * k / (n - 1)
                    with repere(0, 0, 1, a):
                        remplir(
                            trace(
                                (0, 0.12),
                                (-0.36, -0.55 * l, -0.1, -0.96 * l),
                                (0, -1.03 * l, 0.1, -0.96 * l),
                                (0.36, -0.55 * l, 0, 0.12),
                            ),
                            degrade(0, -l, 0, 0.1, c[0], c[0], c[1]),
                        )
                        courbe(
                            0,
                            -0.1,
                            0.05,
                            -0.5 * l,
                            0,
                            -0.86 * l,
                            rgba("#E28EB0", 100),
                            0.03,
                        )
            ovale(0, -0.2, 0.2, 0.16, "#FFD86E")

    def rainette(x, y, e):
        with repere(x, y, e):
            halo(0, 0.2, 3.6, 0.6, "#1E4E32", 170)
            for s in (-1, 1):
                axe = lisser(
                    [(1.4 * s, -1.0), (3.2 * s, -2.0), (2.8 * s, -0.2), (3.8 * s, 0.1)],
                    6,
                )
                remplir(ruban(axe, (1.0, 0.8, 0.55, 0.5)), "#F2A82E")
            remplir(
                trace(
                    (-2.0, -0.2),
                    (-2.4, -2.6, 0, -3.0),
                    (2.4, -2.6, 2.0, -0.2),
                    (0, 0.6, -2.0, -0.2),
                ),
                degrade(0, -3, 0, 0, "#FFE24E", "#FFC22E", "#E2902E"),
            )
            remplir(
                trace(
                    (-2.0, -2.6),
                    (-2.2, -4.6, 0, -4.7),
                    (2.2, -4.6, 2.0, -2.6),
                    (0, -1.4, -2.0, -2.6),
                ),
                degrade(0, -4.6, 0, -2, "#FFEE7E", "#FFC22E"),
            )
            courbe(-1.4, -2.6, 0, -1.9, 1.4, -2.6, "#8E5220", 0.2)
            for s in (-1, 1):
                ovale(1.35 * s, -4.3, 0.75, 0.75, "#FFD23E")
                ovale(1.4 * s, -4.3, 0.52, 0.55, "#1A0E14")
                ovale(1.25 * s, -4.5, 0.17, 0.17, "#FFFFFF")

    # 1.6 -- Hoazin ------------------------------------------------------------

    def hoazin(x, y, e):
        """Oiseau national : huppe hérissée, face bleue, ailes rousses déployées."""
        brun, roux, creme, bronze = "#5E3A32", "#C8622E", "#FFE2B0", "#8E5A3A"
        with repere(x, y, e):
            for k in range(8):  # queue bordée de crème
                a = 34 + 6.2 * k
                l = 21.0 - 0.3 * (k - 3.5) ** 2
                plume(6.0, 3.0, a, l, 2.7, creme)
                plume(6.0, 3.0, a, l - 2.4, 2.6, (brun, "#4A2C30")[k % 2], bronze)
            for k in range(12):  # aile levée
                plume(
                    2.0,
                    -5.0,
                    -100 + 9.4 * k,
                    19.6 - 0.62 * abs(k - 4),
                    2.5,
                    (roux, "#E2843E", "#A84A2A")[k % 3],
                    "#FFD9A0",
                )
            for k in range(10):
                plume(2.0, -4.6, -96 + 10 * k, 10.6, 2.1, (brun, bronze)[k % 2], creme)
            for px in (-1.6, 1.8):
                ligne(px, 6.6, px - 0.2, 10.6, "#4E3A42", 0.8)
                for s in (-1.3, 0, 1.3):
                    courbe(
                        px - 0.2,
                        10.4,
                        px + 0.6 * s,
                        10.4,
                        px + s,
                        11.6,
                        "#4E3A42",
                        0.52,
                    )
            corps = trace(
                (-5.4, -14.0),
                (-6.4, -9.8, -8.2, -6.0),
                (-9.8, 0.4, -5.2, 5.2),
                (0.4, 9.6, 6.8, 6.4),
                (10.6, 3.6, 8.6, -1.8),
                (6.4, -6.8, 0.4, -9.6),
                (-0.8, -11.4, -1.0, -14.4),
            )
            remplir(corps, degrade(-8, 0, 9, 0, "#FFE6B8", "#F2B468", roux, "#8E3E2A"))
            with decoupe(corps):
                for k in range(26):
                    px, py = -7.4 + 0.62 * (k % 13) + 0.3 * (k // 13), -11.4 + 1.15 * (
                        k % 13
                    ) + 4.4 * (k // 13)
                    courbe(
                        px,
                        py,
                        px + 0.5,
                        py + 1.0,
                        px + 0.2,
                        py + 2.2,
                        rgba(("#FFF6DC", "#B8642E")[k % 2], 190),
                        0.32,
                    )
                halo(2, 7.0, 7, 2.4, "#7E2E2A", 130)
            for k in range(9):  # aile repliée
                plume(
                    -1.4 + 0.6 * k,
                    -7.4 + 0.72 * k,
                    34 + 3.4 * k,
                    13.0 - 0.6 * k,
                    2.1,
                    (brun, "#4A2C30", bronze)[k % 3],
                    creme,
                )
            for k in range(6):
                courbe(
                    -0.8 + 1.1 * k,
                    -8.4 + 0.8 * k,
                    1.0 + 1.1 * k,
                    -7.2 + 0.9 * k,
                    1.2 + 1.2 * k,
                    -5.0 + 0.9 * k,
                    creme,
                    0.42,
                )
            # Huppe, tête, face bleue nue
            for k in range(13):
                a = -152 + 9.6 * k
                plume(
                    -2.4,
                    -17.6,
                    a,
                    9.8 - 0.14 * (k - 6) ** 2 + 0.6 * (k % 2),
                    0.85,
                    (roux, "#F29A4E", brun)[k % 3],
                    "#FFE2A8",
                )
            remplir(
                trace(
                    (-6.6, -16.0),
                    (-6.4, -20.4, -2.6, -20.4),
                    (0.6, -20.2, 0.4, -16.4),
                    (0, -13.4, -3.0, -12.8),
                    (-6.2, -12.8, -6.6, -16.0),
                ),
                degrade(-6.6, 0, 0.4, 0, "#E29A56", "#C87A42", brun),
            )
            ovale(
                -4.3,
                -16.8,
                2.3,
                1.95,
                degrade(-6.4, -18, -2.4, -15, "#8ED2F2", "#3E8ED2", "#2E5EA8"),
            )
            oeil(-4.2, -17.0, 1.0, "#D2303E", "#BEE6FA")
            remplir(
                trace(
                    (-6.2, -17.2),
                    (-8.8, -17.0, -9.8, -14.6),
                    (-8.0, -14.8, -6.0, -15.0),
                ),
                degrade(-9.6, 0, -6, 0, "#6E6A7A", "#3A3444"),
            )
            courbe(-6.2, -15.9, -7.8, -15.8, -9.2, -15.2, "#B8B4C4", 0.16)

    def branche_basse():
        branche(
            [(104, 52), (92, 47.6), (80, 47.0), (68, 49.4), (62, 47.8)],
            (3.0, 2.3, 1.7, 1.0, 0.4),
            "#4E3432",
            "#8E6448",
            "#D9B07E",
            9,
        )
        for x, y, a, l in (
            (64, 48.2, 160, 6.4),
            (66, 49.0, 70, 6.0),
            (69.6, 48.8, 120, 6.4),
            (97, 49.6, 60, 7.0),
            (98.6, 49.6, -40, 7.4),
            (92.4, 48.2, 100, 6.0),
            (62.6, 47.8, -140, 5.6),
        ):
            feuille(x, y, a, l, 1.5, "#2E9A4E", "#C4F28E")

    def frise():
        """Vannerie amérindienne : losanges tressés et chevrons."""
        remplir(rect(-1, 94.4, 102, 7), "#3A1E20")
        for y in (94.4, 99.6):
            remplir(rect(-1, y, 102, 0.5), "#F2C06E")
        for i in range(15):
            x = 7.2 * i
            for k, c in enumerate(
                ("#F2C06E", "#3A1E20", "#D2503A", "#3A1E20", "#FFE9B4")
            ):
                r = 1.0 - 0.2 * k
                remplir(
                    trace(
                        (x - 2.9 * r, 97.25),
                        (x, 97.25 - 2.05 * r),
                        (x + 2.9 * r, 97.25),
                        (x, 97.25 + 2.05 * r),
                    ),
                    c,
                )
            for s in (-1, 1):
                for j in range(3):
                    yy = 97.25 + s * (0.55 + 0.62 * j)
                    ligne(
                        x + 3.6 - 0.36 - 0.42 * j,
                        yy,
                        x + 3.6 + 0.36 + 0.42 * j,
                        yy,
                        ("#D2503A", "#F2C06E")[j % 2],
                        0.36,
                    )

    # 1.7 -- Drapeau -----------------------------------------------------------

    def drapeau():
        l, h = 20.0, 12.0
        with cadre_drapeau(l, h):
            painter.fillRect(QRectF(0, 0, l, h), QColor("#009E49"))
            remplir(trace((0, 0), (l, h / 2), (0, h)), "#FFFFFF")
            remplir(trace((0, 0.42), (l - 1.4, h / 2), (0, h - 0.42)), "#FCD116")
            remplir(trace((0, 0), (l / 2, h / 2), (0, h)), "#1A1614")
            remplir(trace((0, 0.47), (l / 2 - 0.78, h / 2), (0, h - 0.47)), "#CE1126")

    # 1.8 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        plateau()
        volee(((26, 33, 0.6), (22, 30.6, 0.5), (56, 33.6, 0.5)), "#2E6E8E")
        gorge()
        cascade()
        versants()
        riviere()
        umana_yana(12.4, 73.6, 0.82)
        marche(83.0, 74.2, 0.78)
        branche_basse()
        hoazin(80.0, 35.8, 0.98)
        jaguar(25.6, 84.0, 0.86)
        for x, y, r in (
            (55, 80.6, 5.4),
            (94, 80.8, 6.0),
            (72.6, 83.2, 7.4),
            (55.4, 89.4, 7.6),
            (91.0, 89.6, 9.0),
            (4.0, 91.6, 6.4),
            (73.6, 92.2, 5.2),
        ):
            feuille_geante(x, y, r)
        victoria(64.6, 88.6, 4.5)
        victoria(96.4, 85.6, 3.2)
        victoria(9.4, 92.6, 2.7)
        rainette(88.0, 89.4, 1.15)
        frise()
        assombrir_bords("#12304E", 80)
        drapeau()
    finally:
        painter.restore()
