################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.104 – Hongrie                                                            #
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


def draw_hungary_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    Soir de neige aux bains Széchenyi : dans l'eau thermale fumante, deux habitués
    jouent aux échecs sur un damier flottant. Le Parlement de Budapest scintille au
    loin, un puli aux longues cordelettes monte la garde près d'un Rubik's Cube et d'un
    gâteau à la broche ; la frise reprend les fleurs brodées de Kalocsa.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (78.0, 10.0)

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

    # 1.2 -- Ciel d'hiver ------------------------------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 60),
            degrade(0, 0, 0, 52, "#141E6E", "#3A4EB2", "#9E7EC8", "#FFB89E"),
        )
        etoiles(110, 34, random.Random(1896))
        halo(*SOLEIL, 24, 20, "#D8E2FF", 190)
        ovale(*SOLEIL, 5.0, 5.0, degrade(73, 6, 82, 14, "#FFFFFF", "#DCE4FF"))
        for x, y, r in (
            (76.4, 8.6, 1.1),
            (79.8, 11.6, 0.8),
            (77.4, 12.4, 0.5),
            (80.4, 8.0, 0.5),
        ):
            ovale(x, y, r, 0.9 * r, rgba("#A8B6E8", 150))
        alea = random.Random(4)
        for x, y, l, h in ((40, 9, 9, 1.8), (95, 20, 9, 1.8), (6, 27, 8, 1.6)):
            nuage(x, y, l, h, "#E8DAF6", "#C2A8E2", "#5E5AAE", alea, 26)

    def parlement(x, y, e):
        """Façade néogothique illuminée, au bord du Danube."""
        vif, or_, ombre, toit = "#FFF2B8", "#FFC95E", "#C27E4E", "#8E2E4A"
        with repere(x, y, e):
            halo(0, -9, 34, 17, "#FFC27E", 170)
            remplir(
                trace((-27, -7), (-25.4, -10.4), (25.4, -10.4), (27, -7)),
                degrade(0, -10, 0, -7, "#B24E5E", toit),
            )
            remplir(
                rect(-27, -7.4, 54, 7.8), degrade(0, -7.4, 0, 0, vif, or_, "#E89E4E")
            )
            for k in range(37):
                px = -26.4 + 1.466 * k
                for yy, h in ((-6.4, 1.5), (-4.0, 1.3), (-2.0, 1.6)):
                    remplir(rect(px - 0.24, yy, 0.52, h), rgba("#8E4A3E", 215))
                remplir(
                    trace((px - 0.9, -7.3), (px - 0.73, -8.9), (px - 0.56, -7.3)), vif
                )
            for px, l, h in (
                (-24.6, 3.4, 11),
                (24.6, 3.4, 11),
                (-13, 4.4, 12),
                (13, 4.4, 12),
            ):  # pavillons
                remplir(
                    rect(px - l / 2, -h, l, h + 0.4),
                    degrade(px - l / 2, 0, px + l / 2, 0, vif, or_, ombre),
                )
                remplir(
                    trace(
                        (px - 0.56 * l, -h),
                        (px - 0.24 * l, -h - 3.4),
                        (px + 0.24 * l, -h - 3.4),
                        (px + 0.56 * l, -h),
                    ),
                    toit,
                )
                for s in (-1, 1):
                    remplir(
                        trace(
                            (px + s * l / 2 - 0.4, -h + 0.6),
                            (px + s * l / 2, -h - 4.6),
                            (px + s * l / 2 + 0.4, -h + 0.6),
                        ),
                        vif,
                    )
                for j in range(3):
                    for s in (-1, 1):
                        remplir(
                            rect(px + 0.24 * l * s - 0.26, -h + 1.4 + 3 * j, 0.52, 1.7),
                            "#8E4A3E",
                        )
            for s in (-1, 1):  # flèches
                px = 6.8 * s
                remplir(
                    rect(px - 1.1, -15, 2.2, 15.4),
                    degrade(px - 1.1, 0, px + 1.1, 0, vif, or_, ombre),
                )
                remplir(
                    trace((px - 1.2, -14.8), (px, -23.4), (px + 1.2, -14.8)),
                    degrade(px - 1, 0, px + 1, 0, vif, or_),
                )
                for j in range(4):
                    remplir(rect(px - 0.3, -13.6 + 3.2 * j, 0.6, 1.8), "#8E4A3E")
            remplir(rect(-5.0, -13.6, 10, 14), degrade(-5, 0, 5, 0, vif, or_, ombre))
            for k in range(6):
                remplir(
                    trace(
                        (-4.3 + 1.6 * k, -9.6),
                        (-4.3 + 1.6 * k, -12),
                        (-3.9 + 1.6 * k, -13),
                        (-3.5 + 1.6 * k, -12),
                        (-3.5 + 1.6 * k, -9.6),
                    ),
                    "#8E4A3E",
                )
                remplir(rect(-4.2 + 1.6 * k, -7.6, 0.7, 2.4), "#8E4A3E")
            dome = trace((-4.7, -13.6), (-4.9, -19.6, 0, -22), (4.9, -19.6, 4.7, -13.6))
            remplir(dome, degrade(-4.7, 0, 4.7, 0, "#F27E6E", "#B23A4E", "#6E1E46"))
            for k in range(7):
                t = -0.9 + 0.3 * k
                courbe(4.6 * t, -13.6, 4.8 * t, -19.2, 0.3 * t, -21.8, "#FFD88E", 0.26)
            for k in range(8):
                px = -4.7 + 1.343 * k
                remplir(trace((px - 0.3, -13.2), (px, -15.8), (px + 0.3, -13.2)), vif)
            remplir(rect(-0.8, -24, 1.6, 2.4), vif)
            remplir(trace((-0.9, -23.9), (0, -29.6), (0.9, -23.9)), or_)
            ovale(0, -29.6, 0.42, 0.42, vif)

    def danube():
        alea = random.Random(12)
        remplir(
            rect(-1, 45.0, 102, 9),
            degrade(0, 45, 0, 53, "#FFC28E", "#7E72C2", "#3E4E9E"),
        )
        for _ in range(nombre(90)):
            x, y = random.Random(_).gauss(48, 15), alea.uniform(45.3, 51)
            ligne(
                x,
                y,
                x + alea.uniform(1, 3.4),
                y,
                rgba(alea.choice(("#FFE8A8", "#FFC24E", "#FFFFFF")), 200),
                0.26,
            )

    # 1.3 -- Palais des bains --------------------------------------------------

    def baie(x, y, l, h):
        """Arcade blanche à fenêtre éclairée."""
        remplir(
            trace(
                (x - 0.42 * l, y),
                (x - 0.42 * l, y - 0.62 * h),
                (x - 0.42 * l, y - h, x, y - h),
                (x + 0.42 * l, y - h, x + 0.42 * l, y - 0.62 * h),
                (x + 0.42 * l, y),
            ),
            "#FFF9E8",
        )
        remplir(
            trace(
                (x - 0.3 * l, y),
                (x - 0.3 * l, y - 0.6 * h),
                (x - 0.3 * l, y - 0.88 * h, x, y - 0.88 * h),
                (x + 0.3 * l, y - 0.88 * h, x + 0.3 * l, y - 0.6 * h),
                (x + 0.3 * l, y),
            ),
            degrade(0, y - h, 0, y, "#FFF6B8", "#FF9E3E"),
        )
        ligne(x, y, x, y - 0.88 * h, "#B2643E", 0.24)
        ligne(x - 0.3 * l, y - 0.56 * h, x + 0.3 * l, y - 0.56 * h, "#B2643E", 0.24)

    def aile(x1, x2, y, h, n):
        remplir(
            rect(x1, y - h, x2 - x1, h + 0.4),
            degrade(0, y - h, 0, y, "#FFD45E", "#F2AE3E", "#D8883E"),
        )
        l = (x2 - x1) / n
        for k in range(n):
            baie(x1 + (k + 0.5) * l, y - 0.06 * h, 0.8 * l, 0.68 * h)
            remplir(rect(x1 + k * l - 0.4, y - 0.84 * h, 0.8, 0.84 * h), "#FFF6E2")
        remplir(rect(x1 - 0.4, y - 0.9 * h, x2 - x1 + 0.8, 0.7), "#FFF6E2")
        remplir(rect(x1 - 0.6, y - h - 0.5, x2 - x1 + 1.2, 0.9), "#FFFFFF")
        for k in range(2 * n + 1):  # balustrade enneigée
            px = x1 + k * l / 2
            ligne(px, y - h - 0.4, px, y - h - 2.0, "#FFE8B2", 0.5)
        remplir(rect(x1 - 0.6, y - h - 2.8, x2 - x1 + 1.2, 1.0), "#FFFFFF")

    def pavillon(x, y, e):
        with repere(x, y, e):
            halo(0, -12, 18, 18, "#FFCE7E", 120)
            remplir(
                rect(-9.6, -15, 19.2, 15.4),
                degrade(-9.6, 0, 9.6, 0, "#FFE07E", "#F8BA48", "#C27A42"),
            )
            for px in (-6.2, 0, 6.2):
                baie(px, -1.0, 5.0, 10.4)
            for px in (-9.2, -3.1, 3.1, 9.2):
                remplir(
                    rect(px - 0.62, -13.4, 1.24, 13.8),
                    degrade(px - 0.6, 0, px + 0.6, 0, "#FFFFFF", "#E8CCB2"),
                )
                remplir(rect(px - 0.95, -13.8, 1.9, 0.8), "#FFFFFF")
            remplir(rect(-10.4, -15.4, 20.8, 1.2), "#FFF6E2")
            remplir(trace((-6.2, -15.4), (0, -19.4), (6.2, -15.4)), "#FFE8A8")
            trait(
                trace((-6.6, -15.6), (0, -19.8), (6.6, -15.6), ferme=False),
                "#FFFFFF",
                0.9,
            )

            remplir(
                trace(
                    (-7.0, -16.6), (-7.0, -21.4), (7.0, -21.4), (7.0, -16.6), (0, -20.6)
                ),
                degrade(-7, 0, 7, 0, "#FFE07E", "#F2B24E", "#B26E42"),
            )
            for k in range(5):
                ovale(-5.2 + 2.6 * k, -19.9, 0.62, 0.9, "#FFF6B8")
            dome = trace(
                (-7.4, -21.4), (-7.6, -29.4, 0, -31.0), (7.6, -29.4, 7.4, -21.4)
            )
            remplir(dome, degrade(-7.4, 0, 7.4, 0, "#8ED2C2", "#4E929E", "#2A4E7E"))
            with decoupe(dome):
                for k in range(7):
                    t = -0.9 + 0.3 * k
                    courbe(
                        7.4 * t,
                        -21,
                        7.6 * t,
                        -28.6,
                        0.4 * t,
                        -31,
                        rgba("#D8FFF2", 170),
                        0.3,
                    )
                remplir(
                    trace(
                        (-8, -26.4),
                        (-4.6, -24.6, -2, -27.0),
                        (1, -29.0, 3.6, -26.8),
                        (6, -26.0, 9, -28),
                        (9, -34),
                        (-8, -34),
                    ),
                    "#FFFFFF",
                )
            remplir(rect(-7.9, -22.0, 15.8, 1.0), "#FFF6E2")
            remplir(rect(-1.6, -33.6, 3.2, 2.9), "#FFE8A8")
            remplir(trace((-2.1, -33.4), (0, -36.6, 2.1, -33.4)), "#4E929E")
            ligne(0, -35, 0, -39, "#FFE07E", 0.4)

    def parc():
        alea = random.Random(30)
        remplir(rect(-1, 51.4, 102, 8), degrade(0, 51, 0, 57, "#F2EEFF", "#B8C2F2"))
        for k in range(17):  # arbres enneigés
            x = 22.6 + 3.5 * k
            y, r = 53.4 + 0.6 * math.sin(3 * k), alea.uniform(1.9, 2.9)
            ligne(x, y + 0.4, x, y - r, "#4E3E6E", 0.5)
            for j in range(3):
                w = r * (0.95 - 0.26 * j)
                yy = y - 0.5 - 1.3 * j
                remplir(trace((x - w, yy), (x, yy - 2.6), (x + w, yy)), "#2E5E8E")
                remplir(
                    trace(
                        (x - w, yy),
                        (x, yy - 2.6),
                        (x + 0.3 * w, yy - 1.2),
                        (x - 0.2 * w, yy - 0.9),
                    ),
                    "#FFFFFF",
                )
        aile(-2, 24.4, 58.4, 13.4, 6)
        pavillon(88.0, 58.4, 0.94)
        aile(65.0, 79.0, 58.4, 11.4, 3)

    # 1.4 -- Bassin fumant -----------------------------------------------------

    def bassin():
        alea = random.Random(74)
        remplir(
            rect(-1, 58, 102, 38),
            degrade(0, 58, 0, 90, "#D2FFF2", "#5EE2DA", "#1EAECE", "#0E6EB2"),
        )
        remplir(rect(-1, 57.8, 102, 1.1), "#FFFFFF")
        for k in range(14):  # reflets des façades
            x = 2 + 7.4 * k
            for j in range(7):
                l = alea.uniform(1, 3.2)
                ligne(
                    x - l,
                    60 + 1.7 * j,
                    x + l,
                    60 + 1.7 * j,
                    rgba("#FFD87E", 170 - 18 * j),
                    0.5,
                )
        vagues(60, 90, ("#FFFFFF", "#B2FFF2", "#0E86B8"), alea, 210, -1, 101)
        for x, y, e, c in (
            (12, 64.6, 0.6, "#FFC23E"),
            (19, 63.4, 0.52, "#E2304E"),
            (44, 63.0, 0.5, "#FFFFFF"),
            (49.4, 63.6, 0.54, "#2E6ED2"),
            (82, 64.2, 0.58, "#F27EA8"),
            (90, 66.0, 0.66, "#3E9E5E"),
            (7, 69, 0.7, "#8E4EC2"),
        ):
            with repere(x, y, e):  # baigneurs au loin
                remplir(
                    trace((-3.8, 0), (-3.6, -3.4, 0, -3.6), (3.6, -3.4, 3.8, 0)),
                    "#F2B292",
                )
                ovale(0, -6.0, 2.2, 2.5, "#FFC8A8")
                remplir(
                    trace(
                        (-2.4, -6.2),
                        (-2.4, -9.4, 0, -9.4),
                        (2.4, -9.4, 2.4, -6.2),
                        (0, -7.4, -2.4, -6.2),
                    ),
                    c,
                )
                for s in (-1, 1):
                    ovale(0.8 * s, -5.9, 0.28, 0.3, "#3E2A3E")
                halo(0, 0.3, 5.4, 0.8, "#FFFFFF", 230)

    def vapeur(liste):
        for x, y, l, h, a in liste:
            for k in range(3):
                halo(
                    x + 1.6 * k,
                    y - 0.34 * h * k,
                    l * (1 - 0.16 * k),
                    0.5 * h,
                    "#FFFFFF",
                    a - 26 * k,
                )

    # 1.5 -- Partie d'échecs ---------------------------------------------------

    def baigneur(x, y, e, sens, barbe):
        peau, creme, rose, noir = "#F2AE8E", "#FFD8BE", "#E27E6E", "#2A1E2E"
        with repere(x, y, e, 0, sens):
            halo(0, 0.8, 13, 2.2, "#0E5E9E", 130)
            remplir(
                trace(
                    (-10.4, 1.0),
                    (-11.0, -7, -6.4, -9.4),
                    (-2.6, -10.8, 0, -10.8),
                    (4.4, -10.8, 7.0, -9.0),
                    (10.4, -6.4, 9.6, 1.0),
                ),
                degrade(-10, 0, 10, 0, "#D88A78", peau, creme),
            )
            courbe(-5.4, -2.6, -2.6, -0.8, 0.6, -2.6, rgba(rose, 190), 0.4)
            courbe(1.6, -2.6, 4.6, -0.8, 7.2, -2.8, rgba(rose, 190), 0.4)
            courbe(-5.6, -8.6, -2.0, -7.4, 0.8, -8.0, rgba(rose, 170), 0.36)
            remplir(
                trace(
                    (-2.6, -13.4), (-3.2, -10.2), (1, -8.8, 3.6, -10.4), (3.2, -13.4)
                ),
                "#E2967E",
            )
            # Tête de trois quarts
            ovale(-4.2, -16.6, 1.2, 1.6, "#E2967E")
            remplir(
                trace(
                    (-4.4, -20),
                    (-4.8, -13.4, -1.2, -11.6),
                    (1.6, -10.6, 3.8, -12.2),
                    (6.0, -14.6, 5.2, -20.4),
                    (0, -25, -4.4, -20),
                ),
                degrade(-4, 0, 5, 0, peau, creme),
            )
            for px in (-1.4, 4.2):
                ovale(px, -15.6, 1.2, 0.85, rgba("#F2604E", 125))
            for px in (0.4, 3.9):
                ovale(px, -17.8, 0.95, 0.9, "#FFFFFF")
                ovale(px + 0.24, -17.4, 0.52, 0.58, noir)
            if barbe:
                remplir(
                    trace(
                        (-4.4, -17.4),
                        (-3.4, -15.2, -1.0, -15.2),
                        (2.2, -15.8, 5.4, -15.2),
                        (6.2, -10.0, 2.6, -7.4),
                        (-2.8, -8.4, -4.4, -17.4),
                    ),
                    degrade(-4, 0, 6, 0, "#D8DCF2", "#FFFFFF"),
                )
                for k in range(6):
                    courbe(
                        -2.4 + 1.3 * k,
                        -13.4,
                        -2.0 + 1.1 * k,
                        -11,
                        -0.8 + 0.8 * k,
                        -8.8,
                        rgba("#9EA8D2", 170),
                        0.24,
                    )
                for px in (0.4, 3.9):
                    trait(
                        trace(
                            (px - 1.4, -18),
                            (px - 1.4, -19.2, px, -19.2),
                            (px + 1.4, -19.2, px + 1.4, -17.8),
                            (px + 1.4, -16.4, px, -16.4),
                            (px - 1.4, -16.4, px - 1.4, -18),
                        ),
                        "#3E3A5E",
                        0.32,
                    )
            c = "#FFFFFF" if barbe else noir
            for s in (-1, 1):  # moustache
                remplir(
                    trace(
                        (2.4, -14.8),
                        (2.4 + 2.4 * s, -15.4, 2.4 + 4.4 * s, -15.6),
                        (2.4 + 3.6 * s, -12.8, 2.4, -13.6),
                    ),
                    c,
                )
            remplir(
                trace((1.9, -18), (4.2, -16.2, 3.9, -15.2), (2.6, -14.4, 1.4, -15.2)),
                degrade(1, 0, 4, 0, "#F2A28A", "#F2806E"),
            )
            for px in (0.2, 4.0):
                courbe(
                    px - 1.2,
                    -19.6,
                    px,
                    -20.6,
                    px + 1.1,
                    -19.8,
                    c if not barbe else "#C2C8E2",
                    0.6,
                )
            # Bonnet de laine
            laine, bord = ("#2E9E6E", "#FFFFFF") if barbe else ("#E2304E", "#FFE8D2")
            remplir(
                trace(
                    (-4.9, -20.4),
                    (-5.4, -28.4, 0.6, -28.6),
                    (6.4, -28.4, 5.7, -20.8),
                    (0.4, -23.0, -4.9, -20.4),
                ),
                degrade(
                    -5,
                    0,
                    6,
                    0,
                    mix(laine, "#1E1E5E", 0.3),
                    laine,
                    mix(laine, "#FFFFFF", 0.25),
                ),
            )
            for k in range(6):
                courbe(
                    -3.8 + 1.7 * k,
                    -22.4,
                    -3.6 + 1.6 * k,
                    -26.4,
                    -0.6 + 0.6 * k,
                    -28.2,
                    rgba("#FFFFFF", 90),
                    0.3,
                )
            courbe(-5.0, -20.6, 0.4, -23.4, 5.8, -21.0, bord, 1.9)
            ovale(0.6, -29.4, 1.9, 1.8, bord)
            halo(0.2, -29.9, 1.4, 1.0, "#FFFFFF", 220)

    def bras(points, largeurs, main):
        x, y = points[0]
        teinte = degrade(0, y - 3, 0, y + 7, "#FFD8BE", "#F2B294", "#E2967E")
        ovale(x, y, largeurs[0], largeurs[0], teinte)
        remplir(ruban(lisser(points, 9), largeurs), teinte)
        ovale(*main, 1.5, 1.35, "#FFCDB0")

    def damier():
        """Échiquier flottant, en perspective."""

        def p(u, v):
            t = v**0.9
            return 50 + (u - 0.5) * (17.4 + 6.6 * t), 70.4 + 8.0 * t

        halo(50, 80.4, 17, 2.6, "#0E4E8E", 170)
        a, b, c, d = p(-0.07, 0), p(1.07, 0), p(1.07, 1.07), p(-0.07, 1.07)
        remplir(
            trace(d, c, (c[0] - 0.3, c[1] + 1.7), (d[0] + 0.3, d[1] + 1.7)), "#7E3E2E"
        )
        remplir(
            trace((a[0], a[1] - 0.5), (b[0], b[1] - 0.5), c, d),
            degrade(37, 0, 63, 0, "#D88E52", "#9E5636"),
        )
        for i in range(8):
            for j in range(8):
                coins = [
                    p((i + u) / 8, (j + v) / 8)
                    for u, v in ((0, 0), (1, 0), (1, 1), (0, 1))
                ]
                remplir(trace(*coins), ("#FFF2D8", "#5E2E3E")[(i + j) % 2])
        pieces = (
            (0, 1, 1, "t"),
            (6, 0, 1, "r"),
            (3, 1, 1, "d"),
            (4, 2, 1, "p"),
            (7, 2, 1, "p"),
            (1, 3, 1, "p"),
            (2, 2, 0, "p"),
            (5, 3, 0, "t"),
            (3, 4, 0, "p"),
            (0, 5, 0, "p"),
            (6, 5, 0, "d"),
            (4, 6, 0, "p"),
            (1, 6, 0, "r"),
            (7, 6, 0, "p"),
        )
        for i, j, camp, genre in sorted(pieces, key=lambda q: q[1]):
            px, py = p((i + 0.5) / 8, (j + 0.72) / 8)
            c1, c2 = (("#FFFFFF", "#D2B892"), ("#4E3A6E", "#1E1230"))[camp]
            h = {"p": 2.2, "t": 2.8, "d": 3.7, "r": 4.1}[genre] * (0.86 + 0.045 * j)
            halo(px, py + 0.1, 1.3, 0.5, "#2E1230", 190)
            teinte = degrade(px - 0.9, 0, px + 0.9, 0, c1, c2)
            ovale(px, py, 0.98, 0.42, teinte)
            remplir(
                trace(
                    (px - 0.8, py),
                    (px - 0.24, py - 0.4 * h, px - 0.36, py - 0.72 * h),
                    (px + 0.36, py - 0.72 * h),
                    (px + 0.24, py - 0.4 * h, px + 0.8, py),
                ),
                teinte,
            )
            if genre == "t":
                remplir(rect(px - 0.62, py - h, 1.24, 0.34 * h), teinte)
            else:
                ovale(px, py - 0.84 * h, 0.58, 0.58, teinte)
            if genre == "d":
                remplir(
                    trace(
                        (px - 0.7, py - 1.08 * h),
                        (px - 0.3, py - 0.9 * h),
                        (px, py - 1.14 * h),
                        (px + 0.3, py - 0.9 * h),
                        (px + 0.7, py - 1.08 * h),
                        (px + 0.4, py - 0.78 * h),
                        (px - 0.4, py - 0.78 * h),
                    ),
                    teinte,
                )
            if genre == "r":
                ligne(px, py - 0.9 * h, px, py - 1.22 * h, c1, 0.34)
                ligne(px - 0.4, py - 1.1 * h, px + 0.4, py - 1.1 * h, c1, 0.34)

    def partie():
        baigneur(27.4, 80.4, 1.0, 1, False)
        baigneur(73.6, 80.4, 1.0, -1, True)
        damier()
        bras([(34.2, 74.2), (38.0, 77.6), (42.4, 69.6)], (2.7, 2.0, 1.2), (43.2, 68.4))
        for d in (-0.5, 0.4):
            ligne(43.6 + d, 68.6, 44.8 + 0.5 * d, 69.6, "#FFCDB0", 0.8)
        bras([(66.8, 74.2), (62.6, 79.2), (66.4, 71.4)], (2.7, 2.0, 1.2), (67.0, 69.8))
        for d in (0, 1, 2):
            ligne(66.4 + 0.7 * d, 69.8, 66.8 + 0.7 * d, 68.0, "#FFCDB0", 0.8)
        for x, y, l in ((27.4, 81.4, 13), (73.6, 81.4, 13), (50, 82.0, 15)):
            halo(x, y - 0.1, l, 1.7, "#3EC8D6", 255)
            halo(x, y + 0.2, 0.9 * l, 0.9, "#D2FFF6", 190)
            for k in range(3):
                courbe(
                    x - l + 1.4 * k,
                    y + 0.9 * k,
                    x,
                    y + 1.7 + 0.9 * k,
                    x + l - 1.4 * k,
                    y + 0.9 * k,
                    rgba("#FFFFFF", 200 - 50 * k),
                    0.36,
                )

    # 1.6 -- Bord du bassin ----------------------------------------------------

    def margelle():
        alea = random.Random(9)
        bord = trace(
            (-2, 98),
            (-2, 84.4),
            (16, 83.6, 32, 88.6),
            (50, 92.0, 68, 88.6),
            (84, 83.6, 102, 84.4),
            (102, 98),
        )
        remplir(bord, degrade(0, 84, 0, 95, "#E8DEF2", "#B8AEDA"))
        trait(
            trace(
                (-2, 85.0),
                (16, 84.2, 32, 89.2),
                (50, 92.6, 68, 89.2),
                (84, 84.2, 102, 85.0),
                ferme=False,
            ),
            "#FFFFFF",
            2.0,
        )
        with decoupe(bord):
            for _ in range(nombre(90)):
                ovale(
                    alea.uniform(-1, 101),
                    alea.uniform(87, 95),
                    alea.uniform(0.3, 1.6),
                    0.3,
                    rgba("#FFFFFF", 170),
                )

    def puli(x, y, e):
        """Chien de berger aux cordelettes noires."""
        alea = random.Random(21)
        tons = ("#1A1630", "#2E2A4E", "#443F6E", "#6A66A0")

        def cordes(n, x1, x2, y0, l, evase, bombe):
            for k in range(n):
                t = 2 * k / (n - 1) - 1
                px = (x1 + x2) / 2 + (x2 - x1) / 2 * t
                py = y0 + bombe * t * t + alea.uniform(-0.3, 0.3)
                ll = l * alea.uniform(0.88, 1.08)
                bx = px + evase * t + alea.uniform(-0.3, 0.3)
                c = tons[min(3, max(0, int(1.5 + 1.3 * t + alea.uniform(-1, 1))))]
                courbe(
                    px,
                    py,
                    px + 0.3 * evase * t + 0.4 * t,
                    py + 0.4 * ll,
                    bx,
                    py + ll,
                    "#120E22",
                    1.7,
                )
                courbe(
                    px,
                    py,
                    px + 0.3 * evase * t + 0.4 * t,
                    py + 0.4 * ll,
                    bx,
                    py + ll,
                    c,
                    1.2,
                )

        with repere(x, y, e):
            halo(0, 0.4, 14, 1.8, "#4E4A8E", 200)
            remplir(
                trace(
                    (-10, 0), (-12, -9, -7.4, -16), (0, -20, 7.4, -16), (12, -9, 10, 0)
                ),
                "#1A1630",
            )
            # Queue en panache
            for k in range(7):
                courbe(
                    8.0,
                    -9,
                    13 + 0.6 * k,
                    -14 + 1.2 * k,
                    13.4 + 0.3 * k,
                    -6 + 1.0 * k,
                    tons[k % 4],
                    1.2,
                )
            cordes(17, -9.4, 9.4, -8.6, 8.2, 1.6, 0.6)
            cordes(15, -8.6, 8.6, -13.6, 8.4, 1.8, 1.0)
            cordes(13, -7.2, 7.2, -17.4, 8.0, 1.8, 1.6)
            # Collier tricolore
            for k, c in enumerate(("#CE2939", "#FFFFFF", "#477050")):
                courbe(
                    -6.4,
                    -14.6 + 0.7 * k,
                    0,
                    -10.8 + 0.7 * k,
                    6.4,
                    -14.6 + 0.7 * k,
                    c,
                    0.8,
                )
            # Tête
            ovale(0, -22, 7.6, 6.4, "#1A1630")
            cordes(13, -7.0, 7.0, -23.2, 9.2, 1.3, 1.4)
            remplir(
                trace(
                    (-2.6, -18.4),
                    (0, -16.8, 2.6, -18.4),
                    (2.0, -14.4, 0, -14.2),
                    (-2.0, -14.4, -2.6, -18.4),
                ),
                "#5E1230",
            )
            remplir(
                trace(
                    (-1.3, -17.0),
                    (1.3, -17.0),
                    (1.7, -13.0, 0, -12.4),
                    (-1.7, -13.0, -1.3, -17.0),
                ),
                degrade(0, -17, 0, -12, "#F2607E", "#FF9EAE"),
            )
            ligne(0, -16.6, 0, -13.6, "#D2486A", 0.24)
            for s in (-1, 1):  # museau et mèches du front
                for k in range(4):
                    courbe(
                        0.4 * s,
                        -20.6,
                        (2.0 + 0.8 * k) * s,
                        -20.4,
                        (2.4 + 1.1 * k) * s,
                        -16.4 + 0.3 * k,
                        tons[(k + 1) % 4],
                        1.15,
                    )
            cordes(9, -4.4, 4.4, -27.4, 6.6, 1.4, 1.2)
            for s in (-1, 1):
                oeil(2.3 * s, -21.6, 0.95, "#8E5A2E", "#0E0A18")
                for k in range(3):
                    courbe(
                        (1.0 + 0.8 * k) * s,
                        -27.0,
                        (2.4 + 1.0 * k) * s,
                        -26.4,
                        (2.8 + 1.1 * k) * s,
                        -23.0,
                        tons[(k + 2) % 4],
                        1.1,
                    )
            ovale(0, -19.6, 1.6, 1.2, "#0E0A18")
            halo(-0.4, -20.1, 0.7, 0.4, "#FFFFFF", 200)
            for px, py in (
                (-3.4, -28.2),
                (0.2, -28.8),
                (3.6, -27.8),
                (-7.2, -23),
                (7.0, -22.8),
                (-8.4, -13.8),
                (8.6, -13.6),
            ):  # neige
                ovale(px, py, 1.1, 0.6, "#FFFFFF")

    def rubik(x, y, r):
        """Cube d'Ernő Rubik, à demi résolu."""
        couleurs = {
            "r": "#E2203E",
            "b": "#1E5ED2",
            "j": "#FFD21E",
            "v": "#1EA85E",
            "o": "#FF7E1E",
            "w": "#FFFFFF",
        }
        haut, gauche, droite = "wwrwwbwow", "rrgrrrjrr".replace("g", "v"), "bbbwbbobb"
        a, b, c = (-0.87 * r, -0.42 * r), (0.87 * r, -0.42 * r), (0, r)
        halo(x, y + 0.2, 1.3 * r, 0.34 * r, "#4E4A8E", 210)
        s = y - r
        for ox, oy, u, v, face, ton in (
            (x, s - 0.84 * r, (0.87 * r, 0.42 * r), (-0.87 * r, 0.42 * r), haut, 0.0),
            (x + a[0], s + a[1], (0.87 * r, 0.42 * r), c, gauche, 0.1),
            (x, s, b, c, droite, 0.24),
        ):

            def p(i, j, ox=ox, oy=oy, u=u, v=v):
                return ox + (i * u[0] + j * v[0]) / 3, oy + (i * u[1] + j * v[1]) / 3

            remplir(trace(p(0, 0), p(3, 0), p(3, 3), p(0, 3)), "#14121E")
            for i in range(3):
                for j in range(3):
                    m = 0.09
                    q = trace(
                        p(i + m, j + m),
                        p(i + 1 - m, j + m),
                        p(i + 1 - m, j + 1 - m),
                        p(i + m, j + 1 - m),
                    )
                    remplir(q, mix(couleurs[face[i + 3 * j]], "#1E1A4E", ton))

    def kurtoskalacs(x, y, e):
        """Gâteau à la broche caramélisé, encore fumant."""
        with repere(x, y, e):
            halo(0, 0.2, 5.4, 1.0, "#4E4A8E", 200)
            corps = trace(
                (-3.4, -10.4), (-3.7, -0.8), (0, 1.2, 3.7, -0.8), (3.4, -10.4)
            )
            remplir(corps, degrade(-3.6, 0, 3.6, 0, "#FFD28E", "#D8883E", "#8E4A2E"))
            with decoupe(corps):
                for k in range(7):
                    courbe(
                        -4,
                        -9.4 + 1.6 * k,
                        0,
                        -7.0 + 1.6 * k,
                        4,
                        -10.2 + 1.6 * k,
                        "#7E3E26",
                        0.4,
                    )
                    courbe(
                        -4,
                        -8.9 + 1.6 * k,
                        0,
                        -6.5 + 1.6 * k,
                        4,
                        -9.7 + 1.6 * k,
                        "#FFE2A8",
                        0.26,
                    )
                alea = random.Random(8)
                for _ in range(nombre(46)):
                    ovale(
                        alea.uniform(-3.4, 3.4),
                        alea.uniform(-9.4, 0.4),
                        0.18,
                        0.18,
                        "#FFF9E2",
                    )
            ovale(0, -10.4, 3.4, 1.2, "#F2B26E")
            ovale(0, -10.4, 2.1, 0.7, "#6E3626")
            for dx in (-1.2, 1.0):
                courbe(dx, -11.4, dx + 1.8, -13.4, dx, -15.4, rgba("#FFFFFF", 190), 0.5)
                courbe(
                    dx,
                    -15.4,
                    dx - 1.5,
                    -17.0,
                    dx + 0.3,
                    -18.8,
                    rgba("#FFFFFF", 110),
                    0.4,
                )

    def neige():
        alea = random.Random(24)
        for _ in range(nombre(170)):
            r = alea.uniform(0.2, 0.55)
            ovale(
                alea.uniform(-1, 101), alea.uniform(-1, 90), r, r, rgba("#FFFFFF", 215)
            )

    # 1.7 -- Frise et drapeau --------------------------------------------------

    def frise():
        """Fleurs, boutons et piments brodés de Kalocsa."""
        remplir(rect(-1, 94.0, 102, 8), "#FFFDF6")
        for y in (94.0, 99.4):
            remplir(rect(-1, y, 102, 0.5), "#E2203E")
            for k in range(52):
                ovale(1 + 2 * k, y + (0.8 if y < 95 else -0.3), 0.34, 0.24, "#E2203E")
        p = 14.0
        for k in range(9):
            x = -1 + p * k
            courbe(x, 97.1, x + 3.5, 95.0, x + 7, 97.1, "#2E9E4E", 0.36)
            courbe(x + 7, 97.1, x + 10.5, 99.2, x + 14, 97.1, "#2E9E4E", 0.36)
            for dx, dy, a in (
                (3.0, -0.9, -60),
                (4.2, -0.8, 60),
                (9.8, 0.9, 120),
                (11.2, 0.9, -120),
            ):
                with repere(x + dx, 97.0 + dy, 1, a):
                    remplir(
                        trace((0, 0), (1.0, -0.9, 2.0, 0), (1.0, 0.9, 0, 0)), "#2E9E4E"
                    )
            corolle(x, 97.0, 2.1, 8, 0, "#E2203E", "#FF8E9E", 0.5)
            ovale(x, 97.0, 0.72, 0.72, "#FFC21E")
            corolle(x + 7, 97.0, 1.9, 7, 0, "#2E5ED2", "#A2C2FF", 0.5)
            ovale(x + 7, 97.0, 0.6, 0.6, "#FF6EA8")
            remplir(
                trace(
                    (x + 3.5, 97.4),
                    (x + 4.4, 97.3, 4.2 + x, 98.0),
                    (x + 4.0, 99.0, x + 2.6, 99.0),
                    (x + 3.4, 98.4, 3.5 + x, 97.4),
                ),
                "#E2203E",
            )
            corolle(x + 10.6, 96.4, 1.1, 5, 0, "#FF8E1E", "#FFE27E", 0.5)

    def drapeau():
        l, h = 22.0, 11.0
        with cadre_drapeau(l, h):
            for k, c in enumerate(("#CE2939", "#FFFFFF", "#477050")):
                remplir(rect(0, k * h / 3, l, h / 3 + 0.05), c)

    # 1.8 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        parlement(46.0, 46.0, 0.86)
        danube()
        parc()
        bassin()
        vapeur(
            (
                (10, 60, 11, 9, 130),
                (32, 58, 12, 10, 150),
                (58, 58, 13, 10, 150),
                (90, 61, 10, 8, 120),
                (48, 64, 12, 5, 110),
            )
        )
        partie()
        vapeur(((8, 78, 10, 6, 90), (93, 78, 10, 6, 90), (50, 87, 12, 3, 70)))
        margelle()
        puli(12.6, 92.8, 0.92)
        rubik(90.4, 93.2, 5.2)
        kurtoskalacs(78.4, 92.6, 0.86)
        neige()
        frise()
        assombrir_bords("#120E46", 85)
        drapeau()
    finally:
        painter.restore()
