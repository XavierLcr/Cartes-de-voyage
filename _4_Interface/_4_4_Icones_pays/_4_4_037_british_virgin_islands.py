################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.037 – Îles Vierges britanniques                                          #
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


def draw_british_virgin_islands_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    Au Soggy Dollar Bar, « le bar du dollar détrempé », sur l'île de Jost Van Dyke : on y vient à
    la nage depuis son bateau et l'on paie avec des billets mouillés, d'où le nom. Le barman est
    donc une pieuvre, bien pratique avec ses huit bras pour secouer les cocktails et étendre les
    billets sur la corde à linge ! Un pirate tout dégoulinant vide sa botte et tend son dollar : il
    arrive de Norman Island, l'île au trésor des Vierges. Un pélican se sert de son bec comme d'un
    verre. À gauche, les énormes rochers de granit des Baths. Frise de lauriers-roses.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (20.0, -10.0)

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

    def zigzag(x0, y0, x1, y1, n, ecart, alea):
        """Ligne brisée irrégulière d'un point à un autre."""
        d = math.hypot(x1 - x0, y1 - y0) or 1
        nx, ny = -(y1 - y0) / d, (x1 - x0) / d
        pts = [(x0, y0)]
        for i in range(1, n):
            t, k = i / n + alea.uniform(-0.3, 0.3) / n, alea.uniform(-ecart, ecart)
            pts.append((x0 + (x1 - x0) * t + nx * k, y0 + (y1 - y0) * t + ny * k))
        return pts + [(x1, y1)]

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

    def voilier(
        x, y, e, grand="#FFF6E2", foc="#F7B79C", coque="#B53A3E", eau="#0A4668"
    ):
        ovale(x, y + 0.3 * e, 2.6 * e, 0.34 * e, rgba(eau, 130))
        for h in (0.6, 1.6, 2.6):
            ligne(
                x - 0.9 * e,
                y + h * e,
                x + 1.1 * e,
                y + h * e,
                rgba(grand, 120),
                0.2 * e,
            )
        ligne(x, y - 0.4 * e, x, y - 6.6 * e, "#6B4A44", 0.18 * e)
        remplir(
            trace(
                (x + 0.25 * e, y - 6.4 * e),
                (x + 2.0 * e, y - 3.4 * e, x + 2.5 * e, y - 1.1 * e),
                (x + 0.25 * e, y - 1.0 * e),
            ),
            grand,
        )
        remplir(
            trace(
                (x - 0.25 * e, y - 5.7 * e),
                (x - 1.6 * e, y - 3.0 * e, x - 1.9 * e, y - 1.1 * e),
                (x - 0.25 * e, y - 1.0 * e),
            ),
            foc,
        )
        remplir(
            trace(
                (x - 2.3 * e, y - 0.7 * e),
                (x + 2.6 * e, y - 0.8 * e),
                (x + 1.7 * e, y + 0.35 * e),
                (x - 1.6 * e, y + 0.35 * e),
            ),
            coque,
        )
        ligne(x - 2.3 * e, y - 0.7 * e, x + 2.6 * e, y - 0.8 * e, "#FFF3DC", 0.24 * e)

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

    # 1.2 -- La baie -----------------------------------------------------------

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
            QRectF(0, 0, 100, 46),
            degrade(0, 0, 0, 43, "#1E86DE", "#5EC2F2", "#C2F2F6", "#FFF6DE"),
        )
        halo(16, -4, 40, 26, "#FFFFFF", 190)
        alea = random.Random(4)
        for x, y, l, h in (
            (30.0, 23.4, 9.0, 2.6),
            (6.0, 33.0, 9.0, 3.0),
            (38.0, 38.6, 11.0, 3.0),
        ):
            nuage(x, y, l, h, "#FFFFFF", "#FFF2E6", "#A2D2EE", alea, 18)

    def baie():
        """Îles à l'horizon, voiliers, eau turquoise et plage."""
        painter.fillRect(
            QRectF(-1, 42, 102, 52),
            degrade(0, 42, 0, 88, "#1E7ECE", "#1EAED2", "#4ED6D2", "#A6F2DA"),
        )
        alea = random.Random(9)
        remplir(
            trace(
                (12, 42.6),
                (17, 38.4, 22, 39.4),
                (27, 35.0, 32, 38.4),
                (36, 37.0, 41, 40.4),
                (45, 40.4, 50, 42.6),
            ),
            degrade(0, 36, 0, 42.6, "#6EC28E", "#2E8E7E"),
        )
        remplir(
            trace((30, 42.8), (38, 40.2, 44, 40.6), (50, 40.4, 54, 42.8)),
            degrade(0, 40, 0, 43, "#9ED67E", "#3EA27E"),
        )
        ligne(14, 42.7, 53, 42.8, "#FFF2CE", 0.34)
        vagues(44, 88, ("#FFFFFF", "#D2FFF2", "#1286B2"), alea, 330)
        for x, y, e, c in (
            (19.6, 46.6, 0.8, "#E2403E"),
            (33.6, 46.0, 0.66, "#2E5EB2"),
            (42.0, 50.0, 1.0, "#F2B23E"),
        ):
            voilier(x, y, e, "#FFFFFF", c, "#FFFFFF", "#0E5E8E")
        plage = trace(
            (104, 78.0),
            (70, 78.4, 48, 81.4),
            (28, 85.4, 14, 90.4),
            (4, 93.0, -3, 93.6),
            (-3, 97),
            (104, 97),
        )
        trait(
            trace(
                (104, 77.4),
                (70, 77.8, 47, 80.6),
                (27, 84.6, 13, 89.6),
                (4, 92.2, -3, 92.8),
                ferme=False,
            ),
            rgba("#FFFFFF", 220),
            1.5,
        )
        remplir(plage, degrade(0, 78, 0, 93, "#FFF6DE", "#FFE6B2"))
        with decoupe(plage):
            for _ in range(nombre(120)):
                ovale(
                    alea.uniform(0, 100),
                    alea.uniform(80, 93),
                    alea.uniform(0.08, 0.22),
                    0.09,
                    alea.choice(("#D2A26E", "#FFFFFF", "#F2BE9E")),
                )

    def galet(x, y, rx, ry, angle, graine):
        """Énorme bloc de granit arrondi."""
        alea = random.Random(graine)
        with repere(x, y, 1, angle):
            bloc = trace(
                (-rx, 0.1 * ry),
                (-1.02 * rx, -0.8 * ry, -0.5 * rx, -ry, 0.05 * rx, -ry),
                (0.75 * rx, -0.98 * ry, 1.04 * rx, -0.5 * ry, rx, 0.15 * ry),
                (0.95 * rx, 0.85 * ry, 0.5 * rx, ry, 0, 0.98 * ry),
                (-0.6 * rx, ry, -0.98 * rx, 0.75 * ry, -rx, 0.1 * ry),
            )
            remplir(
                bloc,
                radial(
                    -0.2 * rx,
                    -0.6 * ry,
                    1.7 * max(rx, ry),
                    "#FFF2E2",
                    "#E2CABE",
                    "#A2908E",
                    "#5E5662",
                ),
            )
            with decoupe(bloc):
                for _ in range(nombre(5 * rx)):
                    u, w = alea.uniform(-rx, rx), alea.uniform(-ry, ry)
                    ovale(
                        u,
                        w,
                        alea.uniform(0.08, 0.3),
                        alea.uniform(0.06, 0.18),
                        rgba(alea.choice(("#5E4E56", "#FFFFFF", "#8E6E6A")), 110),
                    )
                halo(0.5 * rx, 0.7 * ry, 0.9 * rx, 0.6 * ry, "#4E3E52", 110)
                for k in range(2):  # coulures et fissure
                    u = (-0.45 + 0.8 * k) * rx
                    remplir(
                        trace(
                            (u - 0.05 * rx, -ry),
                            (u, 0.1 * ry, u + 0.04 * rx, 0.3 * ry),
                            (u + 0.12 * rx, -0.2 * ry, u + 0.14 * rx, -ry),
                        ),
                        rgba("#6E5A5E", 70),
                    )
                trait(
                    trace(
                        *zigzag(-0.2 * rx, ry, 0.35 * rx, 0.1 * ry, 7, 0.05 * rx, alea),
                        ferme=False
                    ),
                    rgba("#4E3E4E", 150),
                    0.2,
                )

    def rochers():
        halo(6, 72, 18, 4, "#0E6E8E", 130)
        galet(8.4, 46.4, 7.0, 7.0, 10, 5)
        galet(-1.0, 57.0, 8.6, 13.4, -6, 2)
        galet(10.6, 62.4, 8.2, 9.6, 8, 3)
        galet(2.0, 68.0, 7.4, 6.0, 0, 7)
        for x, l in ((-2.0, 10.0), (9.0, 11.0), (1.0, 8.0)):
            courbe(
                x - 0.5 * l, 72.6, x, 73.8, x + 0.5 * l, 72.6, rgba("#FFFFFF", 210), 0.5
            )

    # 1.3 -- Les billets qui sèchent -------------------------------------------

    def dollar(l, h, ondule=0.0):
        """Billet trempé ; origine en haut au milieu."""
        b = trace(
            (-l / 2, 0),
            (-l / 6, 0.4 * ondule, l / 6, -0.4 * ondule, l / 2, 0),
            (l / 2 + 0.2 * ondule, h),
            (
                l / 6,
                h - 0.6 * ondule,
                -l / 6,
                h + 0.6 * ondule,
                -l / 2 + 0.2 * ondule,
                h,
            ),
        )
        remplir(b, degrade(-l / 2, 0, l / 2, h, "#D2F2BE", "#9ED69E", "#6EB286"))
        trait(b, "#2E7E52", 0.24)
        ovale(0.1 * ondule, 0.5 * h, 0.2 * l, 0.36 * h, "#3E9A62")
        with repere(0.1 * ondule, 0.5 * h, 0.036 * l * 1.6):
            trait(
                trace(
                    (1.7, -2.2),
                    (0.6, -3.6, -1.9, -3.2, -1.8, -1.5),
                    (-1.6, 0.3, 1.8, -0.2, 1.9, 1.7),
                    (1.9, 3.4, -0.9, 3.6, -1.9, 2.1),
                    ferme=False,
                ),
                "#F2FFE2",
                1.0,
            )
            ligne(0, -4.6, 0, 4.6, "#F2FFE2", 0.8)
        for u in (-1, 1):
            ovale(u * 0.37 * l, 0.5 * h, 0.05 * l, 0.12 * h, "#3E9A62")

    def goutte(x, y, r_, c="#2EA2E2"):
        remplir(
            trace(
                (x, y - 2.0 * r_),
                (x + 1.5 * r_, y + 0.2 * r_, x + 0.9 * r_, y + r_, x, y + r_),
                (x - 0.9 * r_, y + r_, x - 1.5 * r_, y + 0.2 * r_, x, y - 2.0 * r_),
            ),
            c,
        )
        ovale(x - 0.3 * r_, y + 0.2 * r_, 0.22 * r_, 0.34 * r_, "#FFFFFF")

    def corde():
        """Corde à linge tendue du mât au bar, cinq billets et leurs pinces."""
        ligne(9.0, 22.0, 9.0, 41.0, "#8E6246", 1.0)
        ligne(8.7, 22.0, 8.7, 41.0, "#D2A67E", 0.3)
        ovale(9.0, 21.8, 0.9, 0.7, "#F2D29E")

        def y(x):
            return 23.4 + 2.6 * (1 - ((x - 29.0) / 20.5) ** 2)

        p = trace(*[(x, y(x)) for x in range(9, 51, 3)], ferme=False)
        trait(p, "#FFF6E2", 0.4)
        for k, x in enumerate((14.2, 21.6, 29.0, 36.4, 43.6)):
            with repere(x, y(x) - 0.1, 1.0, (4, -3, 3, -4, 2)[k]):
                dollar(6.4, 3.7, (0.7, -0.8, 0.9, -0.6, 0.8)[k])
                for u in (-2.2, 2.2):
                    remplir(
                        rect(u - 0.3, -0.9, 0.6, 1.8),
                        ("#E2403E", "#FFC62E", "#2E7ED2", "#F27EA2", "#FF8E3E")[k],
                    )
            goutte(x - 1.4 + 0.7 * (k % 3), y(x) + 5.6 + 1.0 * (k % 2), 0.46)
            goutte(x + 1.8, y(x) + 5.0 + 1.4 * ((k + 1) % 2), 0.34)

    # 1.4 -- Le bar ------------------------------------------------------------

    def paillote():
        """Bar de plage : fond garni de bouteilles, toit de palmes, fanions."""
        alea = random.Random(12)
        painter.fillRect(
            QRectF(50, 24, 51, 42),
            degrade(0, 24, 0, 66, "#0E3E56", "#1E6272", "#2E7E82"),
        )
        for y in (40.0, 52.0):
            remplir(rect(50, y, 51, 1.0), "#8E5E42")
            for k in range(17):
                x = 51.8 + 3.0 * k
                h = alea.uniform(4.6, 6.4)
                c = alea.choice(
                    ("#5EC27E", "#F2A23E", "#E25E5E", "#8ED2E2", "#F2E2A2", "#B27EC2")
                )
                remplir(
                    trace(
                        (x - 0.8, y),
                        (x - 0.8, y - 0.6 * h),
                        (x - 0.3, y - 0.7 * h),
                        (x - 0.3, y - h),
                        (x + 0.3, y - h),
                        (x + 0.3, y - 0.7 * h),
                        (x + 0.8, y - 0.6 * h),
                        (x + 0.8, y),
                    ),
                    rgba(c, 200),
                )
                ligne(
                    x - 0.45, y - 0.5 * h, x - 0.45, y - 0.4, rgba("#FFFFFF", 130), 0.2
                )
        for x in (50.4, 98.6):
            remplir(
                rect(x - 0.9, 23, 1.8, 58),
                degrade(x - 0.9, 0, x + 0.9, 0, "#D29E72", "#8E5A3E"),
            )
        toit = trace((45.0, 26.4), (57.0, 8.6), (93.0, 8.6), (104.0, 26.4))
        remplir(toit, degrade(0, 8, 0, 27, "#F2D28E", "#C2924E", "#8E5E36"))
        for rang in range(4):  # palmes en rangs, de l'avant-toit au faîte
            t = rang / 4
            y = 24.6 - 16.0 * t
            lots = {}
            n = nombre(54)
            for k in range(n):
                x = 46.4 + 11.4 * t + (57.0 - 21.0 * t) * (k + 0.5) / n
                c = alea.choice(("#FFE2A2", "#E2B25E", "#C28E46", "#A26E3A"))
                lot = lots.setdefault(c, QPainterPath())
                lot.setFillRule(Qt.FillRule.WindingFill)
                d = alea.uniform(-0.8, 0.8)
                lot.addPath(
                    trace(
                        (x - 0.36, y - 3.6),
                        (x + 0.36, y - 3.6),
                        (x + d + 0.1, y + alea.uniform(2.6, 4.2)),
                        (x + d - 0.1, y + 2.4),
                    )
                )
            for c, lot in lots.items():
                remplir(lot, c)
        remplir(rect(56.4, 7.6, 37.2, 1.8), "#A2703E")
        for k in range(13):  # fanions
            x = 51.4 + 3.9 * k
            remplir(
                trace((x, 29.0), (x + 3.2, 29.0), (x + 1.6, 32.0)),
                ("#FF5E5E", "#FFD23E", "#3EC2A6", "#FFFFFF")[k % 4],
            )
        ligne(50.4, 29.0, 99.0, 29.0, "#FFF6E2", 0.3)

    def comptoir():
        """Planches de couleurs et enseigne au dollar mouillé."""
        halo(74, 82.0, 30, 2.0, "#8E6E4E", 150)
        for k in range(11):
            x = 47.6 + 4.9 * k
            remplir(
                rect(x, 65, 4.7, 16.4),
                degrade(
                    x,
                    0,
                    x + 4.7,
                    0,
                    *(
                        ("#FF9E7E", "#E2705E"),
                        ("#FFE28E", "#F2BE56"),
                        ("#8EE2CE", "#4EB6A6"),
                        ("#FFFFFF", "#DEDED6"),
                    )[k % 4]
                ),
            )
        remplir(
            rect(45.6, 62.6, 56, 3.0), degrade(0, 62.6, 0, 65.6, "#E2B27E", "#A2703E")
        )
        ligne(45.6, 63.0, 101.6, 63.0, "#FFE2B2", 0.3)
        with repere(60.4, 74.4, 1.0, -4):
            remplir(
                trace(
                    (0, -8.0),
                    (6.6, -0.6, 6.0, 6.2, 0, 6.2),
                    (-6.0, 6.2, -6.6, -0.6, 0, -8.0),
                ),
                "#FFFFFF",
            )
            remplir(
                trace(
                    (0, -6.6),
                    (5.4, -0.4, 5.0, 5.4, 0, 5.4),
                    (-5.0, 5.4, -5.4, -0.4, 0, -6.6),
                ),
                degrade(0, -6, 0, 5.4, "#4EC2F2", "#1E72C2"),
            )
            trait(
                trace(
                    (1.9, -1.6),
                    (0.8, -3.0, -2.1, -2.6, -2.0, -0.9),
                    (-1.8, 0.9, 2.0, 0.4, 2.1, 2.3),
                    (2.1, 4.0, -1.0, 4.2, -2.1, 2.7),
                    ferme=False,
                ),
                "#FFFFFF",
                0.9,
            )
            ligne(0, -3.6, 0, 4.9, "#FFFFFF", 0.7)

    # 1.5 -- Le barman ---------------------------------------------------------

    def tentacule(points, w, cote=1, bas=0.34):
        """Bras effilé, ventouses d'un côté."""
        axe = lisser(points, 12)
        for k, c in ((1.12, "#A2264E"), (1.0, "#F2624A")):
            ovale(*points[0], k * w, k * w, c)
            remplir(ruban(axe, (k * w, (k - 0.32) * w, bas * (k - 0.2) * w)), c)
        n = len(axe)
        for i in range(3, n - 2, 4):
            (xa, ya), (xb, yb) = axe[i - 1], axe[i + 1]
            d = math.hypot(xb - xa, yb - ya) or 1
            l = w * (1 - 0.62 * i / n)
            u, v = (
                axe[i][0] - cote * (yb - ya) / d * 0.6 * l,
                axe[i][1] + cote * (xb - xa) / d * 0.6 * l,
            )
            ovale(u, v, 0.4 * l, 0.4 * l, "#FFD2C2")
            ovale(u, v, 0.18 * l, 0.18 * l, "#D2606A")

    def verre(x, y, e, c1, c2, garniture):
        """Verre à cocktail, paille et ombrelle."""
        with repere(x, y, e):
            ligne(1.0, -4.0, 2.6, -8.0, "#FF5E7E", 0.5)
            remplir(
                trace((-2.2, -5.2), (2.2, -5.2), (1.5, 0), (-1.5, 0)),
                degrade(0, -5, 0, 0, c1, c2),
            )
            trait(
                trace((-2.4, -6.2), (-1.5, 0), (1.5, 0), (2.4, -6.2), ferme=False),
                rgba("#FFFFFF", 230),
                0.36,
            )
            if garniture:
                ligne(-0.6, -5.0, -2.0, -8.4, "#E2C29E", 0.24)
                remplir(
                    trace(
                        (-4.8, -7.6), (-3.0, -10.4, 0.6, -8.8), (-2.0, -8.0, -4.8, -7.6)
                    ),
                    "#FFC62E",
                )
            ovale(1.9, -5.6, 1.1, 1.1, "#C2E65E")
            ovale(1.9, -5.6, 0.7, 0.7, "#F2FFC2")

    def shaker(x, y, angle):
        with repere(x, y, 1.0, angle):
            remplir(
                trace((-1.9, 3.4), (-2.4, -1.6), (2.4, -1.6), (1.9, 3.4)),
                degrade(-2.4, 0, 2.4, 0, "#8EA2B2", "#FFFFFF", "#7E92A6"),
            )
            remplir(
                trace((-2.4, -1.8), (-1.2, -4.4), (1.2, -4.4), (2.4, -1.8)),
                degrade(-2.4, 0, 2.4, 0, "#9EB2C2", "#FFFFFF", "#8E9EB2"),
            )
            remplir(rect(-0.9, -5.6, 1.8, 1.3), "#C2CED6")

    def pieuvre():
        """Barman à huit bras, nœud papillon et sourire."""
        tentacule(
            [(78, 57), (85, 55.0), (90.6, 48.6), (91.0, 40.6), (87.4, 37.4)], 2.5, -1
        )
        tentacule(
            [(66, 57), (58.6, 54.0), (54.2, 47.0), (54.6, 39.4), (57.6, 36.0)], 2.5, 1
        )
        tentacule([(80, 59), (89.0, 58.4), (95.4, 52.6), (95.8, 45.6)], 2.3, -1)
        tentacule(
            [(64, 59), (57.0, 60.0), (51.0, 57.6), (46.6, 53.0), (47.6, 49.8)], 2.4, 1
        )
        # Manteau
        corps = trace(
            (62.6, 51.0),
            (57.6, 40.0, 61.0, 27.4, 71.6, 27.0),
            (82.6, 27.0, 86.0, 40.0, 81.0, 51.0),
            (79.6, 55.0, 81.6, 59.0, 82.0, 64.0),
            (61.6, 64.0),
            (62.0, 59.0, 64.0, 55.0, 62.6, 51.0),
        )
        remplir(corps, radial(67, 34, 32, "#FFC28E", "#F9745A", "#D23E52", "#9E2250"))
        with decoupe(corps):
            for x, y, q in (
                (64.0, 36.0, 1.3),
                (67.0, 31.4, 0.9),
                (79.0, 34.4, 1.4),
                (81.0, 40.0, 0.9),
                (76.0, 30.4, 0.8),
                (62.6, 41.4, 0.8),
                (80.0, 58.0, 0.9),
            ):
                ovale(x, y, q, 0.86 * q, rgba("#B22E56", 120))
        for s in (-1, 1):
            x = 71.6 + 4.7 * s
            ovale(x, 44.6, 3.7, 4.0, "#FFFFFF")
            ovale(x - 0.9, 45.0, 2.1, 2.5, "#2E1430")
            ovale(x - 1.6, 43.9, 0.8, 0.9, "#FFFFFF")
            ovale(x + 5.0 * s - 0.4 * s, 49.6, 1.4, 0.9, rgba("#FF5E8E", 150))
            courbe(
                x - 2.6,
                39.6 - 0.4 * s,
                x,
                38.0,
                x + 2.6,
                39.6 + 0.4 * s,
                "#7E1E46",
                0.6,
            )
        remplir(
            trace(
                (68.4, 50.2),
                (71.6, 51.6, 74.8, 50.2),
                (74.0, 54.4, 71.6, 54.2),
                (69.2, 54.4, 68.4, 50.2),
            ),
            "#6E1236",
        )
        ovale(71.8, 53.0, 1.3, 0.8, "#FF8E9E")
        # Calot de marin et nœud papillon
        with repere(73.6, 28.2, 1.0, 10):
            remplir(trace((-5.4, 0.8), (-5.0, -4.0, 5.0, -4.0), (5.4, 0.8)), "#FFFFFF")
            remplir(
                trace(
                    (-6.4, 1.8),
                    (-6.8, -1.0, -6.0, -1.0),
                    (0, 0.6, 6.0, -1.0),
                    (6.8, -1.0, 6.4, 1.8),
                    (0, 3.4, -6.4, 1.8),
                ),
                degrade(0, -1, 0, 3, "#FFFFFF", "#C2D6E6"),
            )
            ligne(-5.6, 0.9, 5.6, 0.9, "#2E5EB2", 0.4)
        for s in (-1, 1):
            remplir(
                trace((71.6, 58.4), (71.6 + 4.6 * s, 56.0), (71.6 + 4.6 * s, 60.8)),
                "#2E2E5E",
            )
        ovale(71.6, 58.4, 1.0, 1.1, "#FFD23E")
        # Ce que tiennent les bras du fond
        shaker(57.4, 34.6, 34)
        for k in range(3):
            courbe(
                51.6 - 0.9 * k,
                30.4 + 1.6 * k,
                50.2 - 0.9 * k,
                33.0 + 1.6 * k,
                51.4 - 0.9 * k,
                35.8 + 1.6 * k,
                "#FFFFFF",
                0.4,
            )
        with repere(95.6, 44.4):
            ovale(0, 0, 3.0, 3.0, "#5EAE3E")
            ovale(0, 0, 2.4, 2.4, "#E2F2A2")
            for k in range(8):
                a = math.radians(45 * k)
                ligne(0, 0, 2.3 * math.cos(a), 2.3 * math.sin(a), "#8EC24E", 0.34)
        with repere(86.4, 38.0, 1.0, -128):  # bouteille qui verse
            remplir(
                trace(
                    (-1.8, 5.4),
                    (-1.8, -0.6),
                    (-0.7, -2.2),
                    (-0.7, -5.0),
                    (0.7, -5.0),
                    (0.7, -2.2),
                    (1.8, -0.6),
                    (1.8, 5.4),
                ),
                degrade(-1.8, 0, 1.8, 0, "#FFB23E", "#E2622E"),
            )
            remplir(rect(-1.8, 0.6, 3.6, 3.2), "#FFF6E2")

    def bras_du_comptoir():
        """Quatre bras posés devant, sur le bois."""
        tentacule([(66, 62), (61.0, 63.6), (57.0, 62.8), (55.6, 60.0)], 2.2, 1)
        tentacule(
            [
                (70, 63),
                (68.0, 67.0),
                (69.4, 71.0),
                (72.6, 71.6),
                (73.2, 68.6),
                (71.2, 68.2),
            ],
            2.3,
            -1,
        )
        tentacule([(77, 63), (79.4, 66.4), (78.6, 70.0), (76.0, 69.6)], 2.1, 1)
        tentacule(
            [(80, 62), (86.0, 63.8), (91.0, 63.2), (93.6, 60.0), (92.0, 57.8)], 2.2, 1
        )
        verre(55.4, 62.8, 1.0, "#FF8EB2", "#E2406E", True)
        verre(61.8, 62.8, 0.8, "#8EE2FF", "#2E8ED2", False)

    # 1.6 -- Les clients -------------------------------------------------------

    def pelican():
        """Son bec sert de verre : cocktail à l'orange, paille et ombrelle."""
        with repere(92.0, 90.4):
            halo(0, 0.4, 8.0, 1.0, "#8E6E4E", 170)
            for u in (-1.6, 1.8):
                ligne(u, -4.0, u - 0.2, 0, "#4E4A56", 0.9)
                remplir(
                    trace((u + 0.6, -0.4), (u - 3.0, 0.7), (u + 0.8, 0.9)), "#4E4A56"
                )
            remplir(
                trace(
                    (-5.0, -10.0),
                    (-4.0, -17.0, 4.6, -16.6, 8.6, -10.0),
                    (10.6, -5.6, 11.6, -4.0),
                    (6.0, -2.0, 0, -2.4),
                    (-5.4, -3.6, -5.0, -10.0),
                ),
                degrade(-5, -16, 8, -3, "#D2B29E", "#A27E72", "#6E5256"),
            )
            for k in range(5):
                courbe(
                    0.4 + 1.8 * k,
                    -13.4 + 1.1 * k,
                    4.0 + 1.6 * k,
                    -10.0 + k,
                    6.4 + 1.2 * k,
                    -6.4 + 0.6 * k,
                    "#4E3A46",
                    0.36,
                )
            membre(
                [(-1.0, -11.6), (0.6, -15.6), (2.4, -20.0), (0.0, -25.0)],
                (2.8, 2.2, 1.7, 2.0),
                "#FFF6E2",
            )
            courbe(2.6, -14.0, 4.4, -18.0, 3.4, -21.6, "#B2624E", 0.9)
            # Demi-bec du haut, levé
            remplir(
                trace(
                    (-2.6, -28.2),
                    (-7.0, -32.0, -13.6, -37.0),
                    (-15.0, -37.8, -14.4, -36.0),
                    (-9.6, -29.0, -3.0, -24.8),
                ),
                degrade(-14, -38, -7, -28, "#FFD29E", "#E29E6E", "#B26E5E"),
            )
            courbe(-4.0, -27.4, -8.0, -31.2, -13.4, -36.2, "#FFF2CE", 0.4)
            ovale(-14.2, -36.6, 0.76, 0.76, "#D2564E")
            # Poche pleine, pendue au demi-bec du bas
            poche = trace(
                (-1.6, -24.6),
                (-8.0, -23.6, -21.0, -24.0),
                (-19.6, -14.0, -12.0, -11.4),
                (-3.4, -10.6, -0.6, -21.0),
            )
            remplir(poche, degrade(0, -24, 0, -11, "#F2B29A", "#D27E6E"))
            with decoupe(
                trace(
                    (-3.4, -23.0),
                    (-10.0, -22.6, -19.4, -23.0),
                    (-18.0, -14.6, -12.0, -12.8),
                    (-5.0, -12.4, -3.4, -23.0),
                )
            ):
                remplir(rect(-20, -23.0, 20, 12), "#FFE6D2")
                remplir(
                    rect(-20, -20.8, 20, 12),
                    degrade(0, -20.8, 0, -12, "#FFD25E", "#FF9E3E", "#F2622E"),
                )
                for u, w in ((-15.6, -20.0), (-6.6, -20.2), (-10.4, -18.0)):
                    with repere(u, w, 1, 18 * u):
                        remplir(rect(-1.1, -1.1, 2.2, 2.2), rgba("#FFFFFF", 180))
                for u, w in (
                    (-13.4, -15.6),
                    (-10.0, -14.6),
                    (-7.0, -16.4),
                    (-15.0, -17.6),
                ):
                    ovale(u, w, 0.3, 0.3, "#FFF6C2")
            for u in (-15.0, -10.6, -6.4):  # plis de la peau
                courbe(
                    u,
                    -23.4,
                    u + 0.4,
                    -17.0,
                    0.6 * u - 4.4,
                    -11.8,
                    rgba("#A24E46", 90),
                    0.24,
                )
            ligne(-15.6, -22.0, -13.4, -30.4, "#E2C29E", 0.34)
            remplir(
                trace(
                    (-18.6, -28.2),
                    (-14.8, -34.0, -8.6, -29.8),
                    (-13.4, -29.4, -18.6, -28.2),
                ),
                degrade(-19, 0, -9, 0, "#FF5E8E", "#FFD23E"),
            )
            remplir(
                trace(
                    (-1.4, -25.2),
                    (-9.0, -24.6, -21.4, -25.0),
                    (-22.6, -24.2, -21.2, -23.2),
                    (-9.0, -22.8, -1.4, -23.0),
                ),
                degrade(0, -25, 0, -23, "#FFC28E", "#B26E5E"),
            )
            # Tête
            ovale(
                -0.6,
                -26.0,
                3.1,
                2.8,
                radial(-1.4, -27.2, 4.6, "#FFFFFF", "#FFF2C2", "#F2D27E"),
            )
            for k in range(4):
                courbe(
                    1.0 + 0.4 * k,
                    -27.8 + 0.8 * k,
                    3.0 + 0.4 * k,
                    -28.8 + 0.8 * k,
                    3.8 + 0.4 * k,
                    -27.8 + 1.0 * k,
                    "#F2D27E",
                    0.4,
                )
            ovale(-1.4, -26.6, 1.15, 1.2, "#FFFFFF")
            ovale(-1.8, -26.7, 0.6, 0.72, "#1E1430")
            ovale(-2.0, -27.0, 0.2, 0.22, "#FFFFFF")

    def filet():
        """Le rhum tombe de haut, sans une goutte à côté."""
        remplir(
            trace(
                (82.0, 41.2),
                (81.0, 41.4, 80.4, 46.0),
                (80.2, 56.0, 80.4, 68.2),
                (81.4, 68.2),
                (81.2, 56.0, 81.4, 46.0),
                (81.6, 42.4, 82.4, 42.0),
            ),
            rgba("#FFC64E", 235),
        )

    def pirate():
        """Sorti de l'eau à l'instant : il vide sa botte et tend son dollar."""
        with repere(28.0, 86.0):
            halo(0, 1.0, 11, 2.0, "#0E7E9E", 130)
            # Pan de veste arrière
            remplir(
                trace(
                    (-6.6, -29.0),
                    (-8.6, -16.0, -8.8, -7.0),
                    (-5.0, -5.6, -3.0, -7.4),
                    (3.0, -7.4),
                    (5.6, -5.6, 8.4, -7.0),
                    (8.4, -16.0, 6.6, -29.0),
                ),
                degrade(-8, 0, 8, 0, "#2E4A8E", "#1E2E62"),
            )
            for s in (-1, 1):  # jambes
                membre(
                    [(2.6 * s, -12.0), (3.0 * s, -5.0), (3.0 * s, 0.4)],
                    (2.7, 2.4, 1.8),
                    "#7E4E4A" if s > 0 else "#8E5A52",
                )
            remplir(trace((4.6, -2.6), (1.2, -2.6), (1.2, 1.0), (4.8, 1.0)), "#2E2230")
            ovale(3.0, -2.6, 2.1, 0.7, "#5E4652")
            membre([(-3.0, -3.0), (-3.0, 1.0)], (1.3, 1.3), "#E2A27E")
            torse = trace((-4.8, -29.4), (4.8, -29.4), (5.4, -12.0), (-5.4, -12.0))
            remplir(torse, "#FFFFFF")
            with decoupe(torse):
                for k in range(5):
                    remplir(rect(-6, -28.4 + 3.6 * k, 12, 1.8), "#E2403E")
            for s in (-1, 1):  # revers
                remplir(
                    trace(
                        (3.0 * s, -30.0),
                        (7.4 * s, -28.6),
                        (8.0 * s, -10.6),
                        (4.2 * s, -9.6),
                        (4.8 * s, -20.0, 3.0 * s, -30.0),
                    ),
                    degrade(0, -30, 0, -9, "#3E5EAE", "#2E3E7E"),
                )
                for k in range(3):
                    ovale(5.6 * s, -24.0 + 4.4 * k, 0.6, 0.6, "#FFD23E")
            remplir(rect(-5.6, -14.0, 11.2, 2.4), "#4E2E2E")
            trait(rect(-1.6, -14.4, 3.2, 3.2), "#FFD23E", 0.7)
            # Bras : la botte à gauche, le billet à droite
            membre(
                [(-6.0, -27.0), (-11.6, -25.0), (-14.0, -31.0)],
                (2.3, 2.1, 1.6),
                "#33509E",
            )
            ovale(-14.4, -32.6, 1.7, 1.7, "#E2A27E")
            membre(
                [(6.0, -27.0), (11.4, -23.6), (15.4, -29.0)], (2.3, 2.1, 1.6), "#2E468E"
            )
            ovale(16.0, -30.6, 1.7, 1.7, "#D2926E")
            # Tête
            remplir(
                trace(
                    (-5.0, -36.0),
                    (-6.6, -31.0, -4.4, -28.4),
                    (0, -23.0, 4.4, -28.4),
                    (6.6, -31.0, 5.0, -36.0),
                ),
                "#6E3A26",
            )
            ovale(
                0,
                -36.2,
                4.7,
                4.9,
                radial(-1.4, -38, 8, "#FFD2AE", "#EEB28E", "#C27E62"),
            )
            barbe = trace(
                (-4.8, -35.6),
                (-5.4, -29.4, -2.6, -28.0),
                (-1.4, -25.6, 0.2, -25.0),
                (2.0, -26.4, 3.0, -28.2),
                (5.4, -29.6, 4.8, -35.6),
                (3.0, -33.0, 0, -33.4),
                (-3.0, -33.0, -4.8, -35.6),
            )
            remplir(barbe, degrade(0, -36, 0, -25, "#A2522E", "#6E321E"))
            remplir(
                trace(
                    (-2.0, -31.8),
                    (0, -31.0, 2.0, -31.8),
                    (1.6, -29.4, 0, -29.4),
                    (-1.6, -29.4, -2.0, -31.8),
                ),
                "#6E1A2A",
            )
            remplir(
                trace(
                    (-1.8, -31.7),
                    (0, -31.0, 1.8, -31.7),
                    (1.6, -30.8, 0, -30.4),
                    (-1.6, -30.8, -1.8, -31.7),
                ),
                "#FFFFFF",
            )
            ovale(0.2, -34.4, 1.2, 0.9, "#E2927A")
            ovale(-1.9, -36.8, 1.15, 1.2, "#FFFFFF")
            ovale(-1.5, -36.7, 0.6, 0.7, "#1E1430")
            ovale(2.0, -36.8, 1.5, 1.4, "#1E1624")
            ligne(-4.4, -38.6, 4.6, -36.2, "#1E1624", 0.4)
            # Tricorne trempé
            remplir(
                trace(
                    (-8.6, -38.2),
                    (-9.4, -42.6, -5.6, -42.0),
                    (-3.0, -47.4, 3.0, -47.0),
                    (4.8, -43.6, 6.0, -42.2),
                    (9.4, -42.6, 8.6, -38.2),
                    (0, -42.4, -8.6, -38.2),
                ),
                degrade(0, -47, 0, -38, "#4E3E5E", "#221A30"),
            )
            trait(
                trace((-8.6, -38.2), (0, -42.4, 8.6, -38.2), ferme=False),
                "#FFD23E",
                0.6,
            )
            ovale(0, -44.0, 1.3, 1.2, "#FFFFFF")
            remplir(rect(-0.7, -43.4, 1.4, 1.1), "#FFFFFF")
            for u in (-0.5, 0.5):
                ovale(u, -44.0, 0.34, 0.38, "#221A30")
            with repere(5.0, -43.4, 1.0, 14):
                remplir(etoile(0, 0, 2.2, 0.46), "#FF8E3E")
            for k in range(3):  # algue
                courbe(
                    -6.4 + 0.8 * k,
                    -41.6,
                    -7.6 + 0.7 * k,
                    -38.0,
                    -6.8 + 0.9 * k,
                    -34.4 - k,
                    ("#3E9E5E", "#6EC25E", "#2E7E52")[k],
                    0.6,
                )
            # Botte retournée, l'eau et le poisson
            with repere(-14.6, -35.0, 1.0, 16):
                remplir(
                    trace(
                        (-1.9, 3.8),
                        (-1.7, -2.0),
                        (-6.4, -2.6, -6.4, -6.0),
                        (0.0, -6.4, 2.0, -5.6),
                        (1.9, 3.8),
                    ),
                    degrade(-3, 0, 2, 0, "#7E5240", "#3E2630"),
                )
                remplir(rect(-2.3, 2.4, 4.6, 1.9), "#A2704E")
            remplir(
                trace(
                    (-17.4, -31.0),
                    (-13.8, -30.2),
                    (-14.4, -22.0, -13.4, -12.0),
                    (-14.0, -4.0, -13.0, 0.6),
                    (-19.0, 0.6),
                    (-17.0, -10.0, -17.4, -31.0),
                ),
                rgba("#6ED2F2", 225),
            )
            courbe(-16.2, -29.0, -15.6, -16.0, -16.4, -1.0, "#FFFFFF", 0.5)
            ovale(-16.0, 0.8, 4.2, 0.9, rgba("#FFFFFF", 220))
            with repere(-15.6, -16.0, 1.0, 76):
                remplir(
                    trace(
                        (2.8, 0),
                        (0.6, -2.0, -1.8, 0),
                        (-3.4, -1.5),
                        (-3.4, 1.5),
                        (-1.8, 0),
                        (0.6, 2.0, 2.8, 0),
                    ),
                    "#FF8E2E",
                )
                ovale(1.5, -0.4, 0.42, 0.42, "#1E1430")
            with repere(20.4, -32.6, 1.0, -8):
                dollar(8.4, 4.8, 1.0)
            for x, y, q in (
                (18.6, -24.6, 0.5),
                (21.6, -22.6, 0.42),
                (23.4, -26.0, 0.36),
                (10.6, -19.0, 0.5),
                (11.4, -15.0, 0.4),
                (-10.0, -19.4, 0.5),
                (8.8, -36.0, 0.44),
                (9.0, -4.6, 0.42),
                (-8.8, -4.0, 0.42),
            ):
                goutte(x, y, q)
            for l in (7.6, 11.0):
                trait(
                    trace(
                        (-l, 0.8), (-0.6 * l, 2.6, 0.6 * l, 2.6, l, 0.8), ferme=False
                    ),
                    rgba("#FFFFFF", 210),
                    0.4,
                )

    def coffre():
        """Trésor de Norman Island, à demi ensablé."""
        with repere(56.0, 90.8, 0.94, -4):
            halo(0, 0.6, 8, 1.1, "#8E6E4E", 170)
            remplir(
                trace((-6.0, -7.0), (-6.6, -11.6, 0, -12.4), (6.6, -11.6, 6.0, -7.0)),
                degrade(0, -12, 0, -7, "#8E5636", "#5E362A"),
            )
            remplir(
                trace((-5.4, -5.4), (-3.6, -8.6, 0, -8.8), (3.6, -8.6, 5.4, -5.4)),
                "#F2B22E",
            )
            alea = random.Random(3)
            for _ in range(16):
                u = alea.uniform(-4.4, 4.4)
                ovale(
                    u,
                    -5.8 - alea.uniform(0, 2.6) * (1 - abs(u) / 5),
                    0.8,
                    0.56,
                    alea.choice(("#FFE27E", "#FFC62E", "#F2A22E")),
                )
            remplir(
                rect(-6.0, -5.6, 12.0, 5.8),
                degrade(0, -5.6, 0, 0.2, "#B2724A", "#7E4A32"),
            )
            for u in (-6.0, -1.1, 4.4):
                remplir(rect(u, -5.6, 1.6 + 0.6 * (u == -1.1), 5.8), "#FFD23E")
            ovale(0, -3.0, 0.6, 0.7, "#4E2E2E")
            for u, w in ((-8.4, 0.2), (8.4, -0.2), (10.0, 0.9)):
                ovale(u, w, 0.9, 0.44, "#FFC62E")

    # 1.7 -- Frise et drapeaux -------------------------------------------------

    def frise():
        painter.fillRect(QRectF(-1, 92.9, 102, 8), QColor("#0E5E62"))
        for k in range(9):
            x = 12.6 * k
            for a, c in (
                (-24, "#4EAE7E"),
                (24, "#3E9E72"),
                (204, "#4EAE7E"),
                (156, "#3E9E72"),
            ):
                feuille(x, 96.6, a, 6.4, 0.9, c, "#C2F2B2")
            corolle(
                x,
                96.6,
                3.0,
                5,
                18 + 30 * k,
                ("#FF8EB2", "#FFFFFF", "#FF6E8E")[k % 3],
                "#FFF2C2",
                0.62,
                0.1,
                1.0,
                0.2,
            )
            ovale(x, 96.6, 0.6, 0.6, "#FFC62E")
            ovale(x + 6.3, 96.6, 0.9, 0.9, "#FFD27E")
        ligne(-1, 92.9, 101, 92.9, "#FFD27E", 0.7)

    def drapeaux():
        """Pavillon des îles, puis celui du Royaume-Uni."""
        l, h = 20.8, 10.4
        with cadre_drapeau(l, h):
            painter.fillRect(QRectF(0, 0, l, h), QColor("#012169"))
            with decoupe(rect(0, 0, l / 2, h / 2)):
                union_jack(l / 2, h / 2)
            ecu = trace(
                (13.4, 2.3),
                (17.8, 2.3),
                (17.8, 6.2),
                (17.4, 7.2, 15.6, 8.0),
                (13.8, 7.2, 13.4, 6.2),
            )
            remplir(ecu, "#00642A")
            trait(ecu, "#FFFFFF", 0.18)
            for s in (-1, 1):  # lampes à huile
                for k in range(5):
                    ovale(15.6 + 1.5 * s, 3.1 + 0.86 * k, 0.42, 0.2, "#FFC62E")
                    ovale(15.6 + 1.5 * s - 0.4, 2.84 + 0.86 * k, 0.12, 0.2, "#E2301E")
            remplir(
                trace((15.2, 3.7), (16.1, 3.7), (16.4, 7.0), (15.0, 7.0)), "#FFFFFF"
            )
            ovale(15.65, 3.2, 0.42, 0.46, "#F2BEA2")
            courbe(15.4, 2.9, 15.8, 2.5, 16.1, 3.3, "#8E4E1E", 0.24)
            trait(
                trace((12.7, 7.4), (15.6, 10.2, 18.5, 7.4), ferme=False),
                "#FFC62E",
                0.74,
            )
        with cadre_drapeau(l, h, 26.4):
            union_jack(l, h)

    # 1.8 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        baie()
        corde()
        rochers()
        paillote()
        pieuvre()
        comptoir()
        bras_du_comptoir()
        filet()
        coffre()
        pelican()
        pirate()
        assombrir_bords("#0E3E5E", 40)
        frise()
        drapeaux()
    finally:
        painter.restore()
