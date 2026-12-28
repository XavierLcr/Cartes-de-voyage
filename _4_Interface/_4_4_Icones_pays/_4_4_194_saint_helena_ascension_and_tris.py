################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.194 – Sainte-Hélène, Ascension et Tristan da Cunha                       #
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


def draw_saint_helena_ascension_and_tris_icon(
    painter: QPainter, centre: QPointF, taille: float
):
    """
    Jonathan, tortue géante née vers 1832, est le plus vieil animal terrestre connu : pour
    son anniversaire, on lui a servi un gâteau de légumes. Un pluvier de Sainte-Hélène,
    l'oiseau du drapeau, est de la fête. Au loin, les 699 marches de l'échelle de Jacob
    et Napoléon, mort en exil sur l'île en 1821 ; frise en écailles de tortue.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (51.0, 31.0)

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

    # 1.2 -- Fin d'après-midi sur l'Atlantique ---------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 42),
            degrade(0, 0, 0, 39, "#5E6EC2", "#A28ED2", "#FFB2A2", "#FFD88E"),
        )
        x, y = SOLEIL
        rayons(x, y, 24, 90, "#FFF2C2", 80)
        halo(x, y, 22, 20, "#FFF6B2", 235)
        ovale(x, y, 7.0, 7.0, "#FFF8CE")
        alea = random.Random(1502)
        nuage(66.0, 14.0, 9.0, 4.0, "#FFF6DE", "#FFCAB2", "#C28EBE", alea, 24)
        nuage(37.0, 22.0, 6.0, 2.8, "#FFF6DE", "#FFCAB2", "#C28EBE", alea, 20)

    def ocean():
        alea = random.Random(47)
        remplir(
            rect(-1, 38.4, 102, 20),
            degrade(0, 38.4, 0, 54, "#FFC28E", "#B282B2", "#4E6EB2"),
        )
        vagues(38.8, 54, ("#FFF2C2", "#FFD2A2", "#4E5EA2"), alea, 130, 22, 82)
        reflets(51, 38.8, 52, ("#FFFBD2", "#FFE28E"), alea, 40, 5)

    def trois_mats(x, y, e):
        with repere(x, y, e):
            for k in range(3):
                ligne(
                    -6 + k,
                    1.6 + 0.6 * k,
                    6 - k,
                    1.6 + 0.6 * k,
                    rgba("#3E3E7E", 150),
                    0.34,
                )
            for px, h, l in ((-3.8, 10.4, 2.0), (0.2, 12.4, 2.4), (4.0, 9.8, 1.9)):
                ligne(px, 0, px, -h, "#5E3A3E", 0.4)
                for j in range(3):
                    yy = -h + 0.8 + (h - 2.4) * j / 3
                    w = l * (0.62 + 0.2 * j)
                    q = (h - 2.4) / 3 - 0.4
                    remplir(
                        trace(
                            (px - w, yy),
                            (px + w, yy),
                            (px + 1.24 * w, yy + 0.7 * q, px + 1.05 * w, yy + q),
                            (px, yy + 0.7 * q, px - 1.05 * w, yy + q),
                            (px - 0.7 * w, yy + 0.6 * q, px - w, yy),
                        ),
                        degrade(px - w, 0, px + w, 0, "#FFFFFF", "#FFEBCA", "#E2B2A2"),
                    )
            remplir(trace((5.4, -1.8), (9.4, -3.4), (4.4, -8.0)), "#FFF2DA")
            ligne(5.0, -1.2, 9.8, -3.6, "#5E3A3E", 0.34)
            remplir(
                trace(
                    (-7.0, -2.4),
                    (-5.4, -1.0),
                    (5.0, -1.0),
                    (7.0, -1.8),
                    (5.6, 1.6),
                    (-5.4, 1.6),
                ),
                degrade(0, -2, 0, 2, "#7E4A3E", "#3E2632"),
            )
            ligne(-6.0, -0.1, 6.0, -0.1, "#FFD26E", 0.34)

    # 1.3 -- Vallée de Jamestown -----------------------------------------------

    def versants():
        alea = random.Random(699)
        gauche = trace(
            (-1, 17.0),
            (6, 16.6),
            (12, 18.0),
            (18, 25.0),
            (23, 33.6),
            (28, 40.4),
            (34, 48.0),
            (40, 60),
            (-1, 62),
        )
        droite = trace(
            (101, 21.0),
            (94, 21.4),
            (86, 22.4),
            (80, 28.0),
            (75, 36.4),
            (70, 43.0),
            (64, 49.6),
            (58, 60),
            (101, 62),
        )
        for contour, c in (
            (gauche, ("#D2A27E", "#A86E6E", "#6E4A6E")),
            (droite, ("#E2AE7E", "#B2766A", "#7E4E6A")),
        ):
            remplir(contour, degrade(0, 16, 0, 60, *c))
            with decoupe(contour):
                for k in range(
                    9
                ):  # arêtes de lave, une face au soleil et une à l'ombre
                    x = (31.0 - 5.0 * k) if c[0] == "#D2A27E" else (62.0 + 5.4 * k)
                    s = 1 if x < 50 else -1
                    haut = 12 + 2.2 * (k % 3)
                    bas = x + s * alea.uniform(1.0, 3.0)
                    remplir(
                        trace(
                            (x - 2.6 * s, haut),
                            (x - 1.2 * s, 34, bas, 60),
                            (bas + 3.4 * s, 60),
                            (x + 1.8 * s, 34, x - 2.6 * s, haut),
                        ),
                        rgba("#FFD2A2", 62),
                    )
                    remplir(
                        trace(
                            (x - 2.6 * s, haut),
                            (x - 1.2 * s, 34, bas, 60),
                            (bas - 2.6 * s, 60),
                            (x - 3.4 * s, 36, x - 2.6 * s, haut),
                        ),
                        rgba("#4E2E5E", 70),
                    )
                for _ in range(nombre(26)):  # coulées et buissons secs
                    x, y = alea.uniform(0, 100), alea.uniform(18, 56)
                    s = 1 if x < 50 else -1
                    courbe(
                        x,
                        y,
                        x + 1.6 * s,
                        y + 2.4,
                        x + 2.6 * s,
                        y + 6,
                        rgba(alea.choice(("#5E3A5E", "#FFD8A8", "#7E4A5E")), 110),
                        alea.uniform(0.2, 0.7),
                    )
                for _ in range(nombre(60)):
                    x, y = alea.uniform(0, 100), alea.uniform(20, 58)
                    ovale(
                        x,
                        y,
                        alea.uniform(0.4, 1.3),
                        alea.uniform(0.3, 0.7),
                        rgba(alea.choice(("#8E9E5E", "#6E7E56", "#B2A86A")), 200),
                    )

    def echelle_de_jacob():
        """Escalier droit de 699 marches."""
        (xa, ya), (xb, yb) = (33.0, 55.0), (9.6, 19.0)
        la, lb = 2.6, 1.3
        remplir(
            trace((xa - la, ya), (xb - lb, yb), (xb + lb, yb), (xa + la, ya)),
            degrade(xa - 2, 0, xb + 2, 0, "#FFF2DA", "#E2C6B2"),
        )
        n = 46 if detail else 20
        for k in range(n):
            t = (k / n) ** 0.92
            x, y, l = xa + (xb - xa) * t, ya + (yb - ya) * t, la + (lb - la) * t
            ligne(x - l, y, x + l, y, "#8E5E6E", 0.36 - 0.16 * t)
        for s in (-1, 1):
            ligne(xa + s * la, ya - 1.6, xb + s * lb, yb - 1.0, "#5E3A52", 0.3)
            for k in range(12):
                t = k / 11
                x, y = xa + (xb - xa) * t + s * (la + (lb - la) * t), ya + (yb - ya) * t
                ligne(x, y, x, y - 1.6 + 0.6 * t, "#5E3A52", 0.24)
        for t, c in ((0.36, "#2E8EC2"), (0.58, "#FFFFFF"), (0.8, "#E2383E")):
            passant(
                xa + (xb - xa) * t,
                ya + (yb - ya) * t,
                1.25 - 0.4 * t,
                c,
                "#3E3252",
                "#A8705A",
            )

    def jamestown():
        """Façades géorgiennes et clocher de Saint-James."""
        for k, (x, l, h, c) in enumerate(
            (
                (36.6, 4.6, 5.0, "#8ECAE2"),
                (41.4, 5.0, 6.0, "#FFE28E"),
                (54.4, 5.2, 5.8, "#F2A2A2"),
                (59.8, 4.6, 4.8, "#A2DAB2"),
                (64.4, 4.4, 4.2, "#FFF2DE"),
            )
        ):
            y = 53.4
            remplir(
                rect(x, y - h, l, h + 6),
                degrade(
                    x, 0, x + l, 0, mix(c, "#FFFFFF", 0.3), c, mix(c, "#6E3E7E", 0.2)
                ),
            )
            remplir(
                trace(
                    (x - 0.4, y - h),
                    (x + 0.6, y - h - 1.7),
                    (x + l - 0.6, y - h - 1.7),
                    (x + l + 0.4, y - h),
                ),
                "#A84A52",
            )
            for j in range(2):
                for q in range(3):
                    remplir(
                        rect(
                            x + 0.55 + (l - 0.9) * q / 3,
                            y - h + 0.8 + 2.2 * j,
                            0.8,
                            1.3,
                        ),
                        "#4E4A7E" if (k + j + q) % 3 else "#FFF6B2",
                    )
            ligne(x, y - h, x + l, y - h, "#FFFFFF", 0.3)
        remplir(
            rect(47.0, 47.0, 6.8, 12),
            degrade(47, 0, 54, 0, "#FFFFFF", "#FFF2E2", "#D2B2C2"),
        )
        remplir(trace((46.6, 47.2), (50.4, 44.0), (54.2, 47.2)), "#7E5A7E")
        remplir(
            rect(48.9, 41.4, 3.0, 8), degrade(48.9, 0, 51.9, 0, "#FFFFFF", "#E2CAD2")
        )
        remplir(
            trace((48.6, 41.6), (50.4, 34.6), (52.2, 41.6)),
            degrade(48, 0, 52, 0, "#FFFFFF", "#C2A2C2"),
        )
        ovale(50.4, 43.4, 0.8, 0.8, "#4E4A7E")

    def napoleon(x, y, e):
        """L'exilé, bicorne et redingote grise, tourné vers le large."""
        with repere(x, y, e, 0, -1):
            halo(0, 0.2, 4.4, 0.7, "#5E3A52", 200)
            for px in (-1.0, 1.2):
                remplir(rect(px - 0.9, -5.4, 1.8, 5.0), "#FFFFFF")
                remplir(
                    trace(
                        (px - 1.0, -3.4),
                        (px + 1.0, -3.4),
                        (px + 1.0, -0.4),
                        (px + 1.9, 0.2),
                        (px - 1.0, 0.2),
                    ),
                    "#241A2E",
                )
            redingote = trace(
                (-2.4, -14.6),
                (-3.8, -9, -3.8, -3.2),
                (-0.8, -3.6),
                (0, -8.0),
                (1.6, -3.6),
                (3.4, -3.2),
                (3.2, -9, 2.6, -14.6),
                (0, -16.0, -2.4, -14.6),
            )
            remplir(redingote, degrade(-3, 0, 3, 0, "#5E627E", "#8E94A8", "#C2C2CA"))
            remplir(
                trace((0.0, -15.0), (2.2, -14.4), (2.0, -8.2), (0.2, -8.0)), "#FFFFFF"
            )
            remplir(
                ruban(
                    lisser([(-1.6, -13.8), (-2.2, -10.4), (1.2, -10.8)], 6),
                    (1.2, 1.0, 0.8),
                ),
                "#7E829A",
            )
            ovale(0.6, -17.0, 1.9, 2.1, "#F2CAA8")
            remplir(trace((2.2, -17.4), (3.1, -16.4), (2.1, -16.2)), "#F2CAA8")
            ovale(1.5, -17.2, 0.26, 0.32, "#241A2E")
            remplir(
                trace(
                    (-4.0, -18.0),
                    (-2.6, -21.6, 0.6, -21.4),
                    (3.6, -21.6, 4.8, -17.8),
                    (0.6, -19.2, -4.0, -18.0),
                ),
                "#1E1628",
            )
            for k, c in enumerate(("#2E5EC2", "#FFFFFF", "#E2283E")):
                ovale(1.4, -19.9, 0.95 - 0.3 * k, 0.95 - 0.3 * k, c)

    # 1.4 -- Jonathan, son gâteau et ses invités -------------------------------

    def pelouse():
        alea = random.Random(1882)
        contour = trace(
            (-1, 101),
            (-1, 58.0),
            (14, 55.4, 32, 56.4),
            (52, 57.4, 70, 55.6),
            (88, 54.2, 102, 56.6),
            (102, 101),
        )
        remplir(
            contour, degrade(0, 55, 0, 92, "#D2DE72", "#7EBE5A", "#3E8E52", "#2A6A52")
        )
        with decoupe(contour):
            for k in range(9):  # tonte en bandes
                x = -14 + 15 * k
                remplir(
                    trace((x + 9, 54), (x + 15, 54), (x + 9, 96), (x - 1, 96)),
                    rgba("#F2F29E", 40),
                )
        for x, y, r in (
            (2.0, 56.4, 3.0),
            (8.4, 55.6, 2.6),
            (94.0, 54.4, 3.0),
            (99.6, 55.4, 3.4),
        ):
            feuillu(x, y, r, 0.85 * r, "#2E6A52", "#5EA24E", "#D2D26E", alea, 0.8)
        herbes(
            150, (-1, 87.0, 101, 94), 2.6, ("#2E7E4E", "#5EAE52", "#C2DE72"), alea, 0.2
        )
        for _ in range(nombre(34)):  # pâquerettes
            x, y = alea.uniform(0, 100), alea.uniform(62, 92)
            corolle(x, y, 0.34 + 0.016 * (y - 60), 7, 0, "#FFFFFF", "#FFC92E", 0.6)

    def patte(points, largeurs, c, griffes=True):
        m = ruban(lisser(points, 8), largeurs)
        m.addEllipse(QPointF(*points[0]), largeurs[0], largeurs[0])
        m.setFillRule(Qt.FillRule.WindingFill)
        remplir(m, c)
        x, y = points[-1]
        l = largeurs[-1]
        remplir(
            trace(
                (x - l, y - 0.6),
                (x + l, y - 0.6),
                (x + 1.25 * l, y + 1.2, x + 0.9 * l, y + 1.4),
                (x - l, y + 1.4),
                (x - 1.2 * l, y + 0.8, x - l, y - 0.6),
            ),
            c,
        )
        if griffes:
            for k in range(4):
                ovale(x - 0.5 * l + 0.48 * l * k, y + 1.0, 0.72, 0.62, "#E2D2BE")
            alea = random.Random(int(abs(10 * x)))
            with decoupe(m):
                for _ in range(nombre(34)):  # écailles
                    t = alea.random()
                    px, py = (
                        points[0][0] + (x - points[0][0]) * t + alea.uniform(-l, l),
                        points[0][1] + (y - points[0][1]) * t,
                    )
                    ovale(px, py, 0.72, 0.54, rgba("#4E4248", 120))
                    ovale(px - 0.14, py - 0.14, 0.46, 0.32, rgba("#C2B2A2", 120))

    def jonathan(x, y, e):
        clair, gris, brun, nuit = "#E8D2AE", "#A8927E", "#6E5A5A", "#3E3240"
        peau = degrade(0, -36, 0, 2, "#C2B2A2", "#8E7E78", "#5E5058")
        with repere(x, y, e):
            halo(2, 1.2, 34, 2.8, "#1E4A3E", 230)
            patte(
                [(9.0, -9.0), (13.0, -5.0), (12.0, -0.4)],
                (6.0, 5.2, 4.2),
                "#5E5058",
                False,
            )
            patte(
                [(-9.4, -9.0), (-10.6, -4.4), (-9.6, -0.4)],
                (6.0, 5.0, 4.2),
                "#5E5058",
                False,
            )
            remplir(
                ruban(
                    lisser([(-25.0, -10.0), (-29.6, -7.6), (-31.4, -4.0)], 6),
                    (2.4, 1.6, 0.3),
                ),
                "#7E6E6A",
            )
            # Cou tendu vers le gâteau
            cou = ruban(
                lisser(
                    [(19.0, -14.4), (28.0, -17.0), (33.4, -25.0), (37.4, -31.0)], 10
                ),
                (6.4, 5.4, 4.0, 3.9),
            )
            remplir(cou, degrade(24, -28, 36, -14, "#C2B2A2", "#8E7E78", "#5E5058"))
            with decoupe(cou):
                for k in range(13):
                    t = k / 12
                    px, py = 20 + 17 * t, -11.0 - 19 * t**1.25
                    d = 1.7 * (k % 2)
                    courbe(
                        px - 5.6 + 1.6 * t + d,
                        py - 5.2 + d,
                        px - 2.4,
                        py - 0.4,
                        px + 3.8 - 0.6 * d,
                        py + 3.2 - 0.5 * d,
                        rgba("#4E4248", 150 - 40 * (k % 2)),
                        0.36 - 0.1 * (k % 2),
                    )
            patte([(17.0, -9.4), (22.0, -5.6), (20.4, -0.6)], (7.0, 6.0, 4.8), peau)
            patte([(-17.4, -9.4), (-19.8, -4.6), (-18.8, -0.6)], (7.4, 6.2, 5.0), peau)
            # Carapace
            dome = trace(
                (-28.0, -10.4),
                (-30.4, -24.0, -20.4, -34.6),
                (-10.0, -43.4, 3.6, -42.2),
                (18.0, -40.8, 24.4, -28.8),
                (28.4, -20.0, 28.0, -12.0),
                (20.0, -8.4, 11.0, -9.6),
                (-6.0, -6.2, -28.0, -10.4),
            )
            remplir(dome, radial(-6, -36, 46, "#FFEBC2", clair, gris, brun, nuit))
            plaques = (
                (
                    (-27.0, -20.0),
                    (-20.6, -31.0),
                    (-13.4, -25.0),
                    (-15.0, -15.0),
                    (-26.0, -14.6),
                ),
                (
                    (-13.4, -25.0),
                    (-7.4, -34.0),
                    (1.6, -28.0),
                    (0.6, -14.8),
                    (-15.0, -15.0),
                ),
                (
                    (1.6, -28.0),
                    (9.0, -35.0),
                    (15.8, -26.4),
                    (14.0, -15.2),
                    (0.6, -14.8),
                ),
                (
                    (15.8, -26.4),
                    (21.4, -31.6),
                    (26.4, -22.0),
                    (26.2, -16.0),
                    (14.0, -15.2),
                ),
                (
                    (-20.6, -31.0),
                    (-15.4, -38.4),
                    (-5.4, -41.6),
                    (-7.4, -34.0),
                    (-13.4, -25.0),
                ),
                (
                    (-7.4, -34.0),
                    (-5.4, -41.6),
                    (8.4, -41.8),
                    (9.0, -35.0),
                    (1.6, -28.0),
                ),
                (
                    (9.0, -35.0),
                    (8.4, -41.8),
                    (17.4, -37.4),
                    (21.4, -31.6),
                    (15.8, -26.4),
                ),
            )
            with decoupe(dome):
                for points in plaques:
                    cx, cy = (
                        sum(p[0] for p in points) / 5,
                        sum(p[1] for p in points) / 5,
                    )
                    for q, c, ep in (
                        (1.0, rgba("#4E3A42", 210), 0.7),
                        (0.78, rgba("#6E5650", 130), 0.3),
                        (0.58, rgba("#6E5650", 120), 0.28),
                        (0.38, rgba("#6E5650", 110), 0.26),
                    ):
                        trait(
                            trace(
                                *[
                                    (cx + q * (px - cx), cy + q * (py - cy))
                                    for px, py in points
                                ]
                            ),
                            c,
                            ep,
                        )
                    halo(cx - 0.8, cy - 1.0, 3.0, 2.4, "#FFF6DE", 90)
                for k in range(11):  # plaques du bord
                    ligne(
                        -25.6 + 5.1 * k,
                        -15.0,
                        -26.4 + 5.4 * k,
                        -7.0,
                        rgba("#4E3A42", 200),
                        0.5,
                    )
                halo(0, -8.0, 28, 3.6, "#2E2232", 150)
            trait(
                trace(
                    (-28.0, -10.4),
                    (-6.0, -6.2, 11.0, -9.6),
                    (20.0, -8.4, 28.0, -12.0),
                    ferme=False,
                ),
                rgba("#FFE8BE", 150),
                0.5,
            )
            # Tête, œil plissé, sourire et chapeau pointu
            with repere(39.4, -34.0, 1.12, -4):
                tete = trace(
                    (-6.0, 2.0),
                    (-6.8, -4.8, -0.8, -6.0),
                    (5.2, -6.6, 8.2, -3.2),
                    (9.6, -0.8, 8.4, 1.4),
                    (6.6, 4.2, 1.0, 4.4),
                    (-4.6, 5.0, -6.0, 2.0),
                )
                remplir(tete, degrade(0, -6, 0, 5, "#D2C2AE", "#A2928A", "#6E5E62"))
                courbe(8.6, 0.6, 5.0, 2.6, 0.4, 0.6, nuit, 0.5)
                courbe(0.4, 0.6, -0.4, 0.0, -0.2, -0.7, nuit, 0.36)
                ovale(7.4, -2.6, 0.32, 0.42, nuit)
                ovale(3.0, -2.6, 1.7, 1.6, "#5E4E54")
                ovale(3.1, -2.5, 1.2, 1.2, "#1E1622")
                ovale(3.5, -2.9, 0.42, 0.42, "#FFFFFF")
                remplir(
                    trace((1.0, -2.7), (2.8, -5.0, 5.0, -2.8), (3.0, -3.7, 1.0, -2.7)),
                    "#B2A296",
                )
                for d in (0.0, 0.8, 1.6):
                    courbe(
                        -1.0 - 0.7 * d,
                        -3.6 + d,
                        -2.0 - 0.7 * d,
                        -2.4 + d,
                        -1.2 - 0.7 * d,
                        -1.0 + d,
                        rgba("#4E4248", 170),
                        0.26,
                    )
                ovale(0.6, 2.0, 1.2, 0.7, rgba("#FF8E7E", 110))
                with repere(-1.0, -5.4, 1, -14):
                    cone = trace(
                        (-3.6, 0.4), (0, -10.6), (3.6, 0.4), (0, 1.7, -3.6, 0.4)
                    )
                    remplir(cone, degrade(-3, 0, 3, 0, "#5ED2E2", "#1E9EC2", "#1E6EA2"))
                    with decoupe(cone):
                        for px, py in (
                            (-1.6, -1.6),
                            (1.4, -2.0),
                            (0, -4.4),
                            (-0.6, -7.0),
                            (2.4, 0.0),
                            (0.7, -8.6),
                        ):
                            ovale(px, py, 0.72, 0.72, "#FFE24E")
                    for k in range(8):
                        t = math.tau * k / 8
                        ovale(
                            0.9 * math.cos(t),
                            -10.8 + 0.9 * math.sin(t),
                            0.8,
                            0.8,
                            "#F2487E",
                        )

    def pluvier(x, y, e):
        """Pluvier de Sainte-Hélène, perché sur la carapace."""
        with repere(x, y, e):
            for a, b in ((-0.6, -1.0), (1.0, 1.4)):
                ligne(a, -4.6, b, 0, "#5E4A4E", 0.42)
                ligne(b - 0.4, 0, b + 1.4, 0.1, "#5E4A4E", 0.4)
            corps = trace(
                (-8.6, -5.4),
                (-4.4, -9.6, 0.4, -9.0),
                (1.8, -12.6, 4.6, -12.8),
                (7.8, -12.8, 7.8, -9.8),
                (7.2, -5.0, 2.4, -3.8),
                (-2.4, -3.2, -8.6, -5.4),
            )
            remplir(corps, degrade(0, -12, 0, -3, "#FFFFFF", "#FFF6EA", "#F2C6A2"))
            remplir(
                trace(
                    (-8.8, -5.2),
                    (-4.4, -10.0, 1.2, -9.2),
                    (2.0, -6.4, -1.4, -5.8),
                    (-4.6, -5.0, -8.8, -5.2),
                ),
                degrade(-8, 0, 2, 0, "#6E4E42", "#A87E62"),
            )
            for k in range(3):
                courbe(
                    -7.0 + 1.6 * k,
                    -5.8,
                    -3.8 + 1.4 * k,
                    -7.0,
                    -1.4 + 0.9 * k,
                    -8.2,
                    "#5E3E3A",
                    0.24,
                )
            remplir(
                trace((2.4, -11.6), (4.4, -14.2, 7.4, -11.6), (5.0, -12.2, 2.4, -11.6)),
                "#A87E62",
            )
            remplir(
                trace((1.6, -10.4), (4.4, -11.4, 7.7, -10.4), (4.6, -9.6, 2.2, -7.4)),
                "#241A22",
            )
            remplir(trace((7.4, -10.6), (10.6, -9.6), (7.4, -9.4)), "#241A22")
            ovale(5.4, -10.6, 0.66, 0.66, "#FFFFFF")
            ovale(5.5, -10.6, 0.42, 0.46, "#140C14")
            with repere(4.4, -13.0, 0.42, 6):
                remplir(trace((-3.2, 0.4), (0, -8.6), (3.2, 0.4)), "#FFC92E")
                for py in (-1.4, -4.2):
                    ligne(-3, py, 3, py - 1.0, "#E2383E", 0.9)

    def gateau(x, y, e):
        """Gâteau de salades, carottes, concombres, tomates et bananes."""
        alea = random.Random(190)
        with repere(x, y, e):
            halo(0, 0.6, 14, 1.8, "#1E4A3E", 230)
            remplir(
                trace((-1.6, -4), (1.6, -4), (3.4, 0.4), (-3.4, 0.4)),
                degrade(-3, 0, 3, 0, "#FFFFFF", "#C2C6DE"),
            )
            ovale(0, 0.3, 5.4, 1.0, "#E2E6F2")
            ovale(0, -4.6, 13.4, 2.2, "#C2C6DE")
            ovale(0, -5.1, 13.4, 2.1, "#FFFFFF")

            def etage(yb, l, h):
                remplir(
                    rect(-l, yb - h, 2 * l, h),
                    degrade(-l, 0, l, 0, "#C2EA7E", "#7EC24E", "#3E8E46"),
                )
                ovale(0, yb, l, 0.16 * l, "#4E9E46")
                m = int(l * 1.5)
                for k in range(m):  # tranches de concombre
                    px = -l + 1.0 + (2 * l - 2.0) * k / (m - 1)
                    py = yb - 0.45 * h + 0.10 * l * (1 - (px / l) ** 2)
                    ovale(px, py, 1.25, 1.35, "#2E7E3E")
                    ovale(px, py, 1.0, 1.1, "#E2F6B2")
                    for a in range(5):
                        ovale(
                            px + 0.46 * math.cos(1.257 * a),
                            py + 0.5 * math.sin(1.257 * a),
                            0.16,
                            0.2,
                            "#A2CE6E",
                        )
                for k in range(m + 3):  # collerette de laitue
                    px = -l - 0.4 + (2 * l + 0.8) * k / (m + 2)
                    py = yb - h + 0.13 * l * (1 - (px / l) ** 2)
                    ovale(px, py, 1.5, 1.05, ("#A2E25E", "#5EB64E")[k % 2])

            etage(-5.6, 10.4, 6.4)
            ovale(0, -12.0, 10.4, 1.7, "#8ED25E")
            for k in range(9):  # tomates cerises
                t = math.pi * (0.06 + 0.88 * k / 8)
                px, py = -9.0 * math.cos(t), -12.4 + 1.5 * math.sin(t)
                ovale(
                    px,
                    py,
                    1.15,
                    1.15,
                    radial(px - 0.4, py - 0.5, 1.7, "#FF9E7E", "#F23A2E", "#B2142A"),
                )
            etage(-12.4, 6.6, 5.4)
            ovale(0, -17.8, 6.6, 1.2, "#8ED25E")
            for k in range(6):  # rondelles de banane
                px = -5.0 + 2.0 * k
                ovale(px, -17.2 + 0.5 * (1 - (px / 6) ** 2), 1.1, 0.8, "#FFF2B2")
                ovale(px, -17.2 + 0.5 * (1 - (px / 6) ** 2), 0.4, 0.3, "#E2C26E")
            for px, h in ((-3.8, 7.2), (0, 8.8), (3.8, 7.2)):  # bougies en carotte
                for a in (-24, 0, 24):
                    feuille(
                        px,
                        -18.0 - h + 0.8,
                        -90 + 2.2 * a,
                        1.8,
                        0.34,
                        "#3E9E46",
                        "#A2DE6E",
                    )
                remplir(
                    trace(
                        (px - 1.15, -18.0 - h + 1.4),
                        (px, -18.0 - h, px + 1.15, -18.0 - h + 1.4),
                        (px + 0.85, -17.6),
                        (px - 0.85, -17.6),
                    ),
                    degrade(px - 1, 0, px + 1, 0, "#FFB25E", "#FF7E1E", "#D2561E"),
                )
                for q in range(3):
                    ligne(
                        px - 0.8,
                        -16.6 - h + 1.9 * q + 1,
                        px + 0.1,
                        -16.4 - h + 1.9 * q + 1,
                        "#D2561E",
                        0.22,
                    )
                halo(px, -21.4 - h, 3.4, 4.0, "#FFE27E", 210)
                remplir(
                    trace(
                        (px, -23.8 - h),
                        (px + 1.5, -20.8 - h, px, -19.4 - h),
                        (px - 1.5, -20.8 - h, px, -23.8 - h),
                    ),
                    degrade(0, -24 - h, 0, -19 - h, "#FFF6A2", "#FF9E2E"),
                )

    def ballons():
        for x, y, r, c in (
            (95.6, 47.0, 3.7, "#F2487E"),
            (89.6, 43.4, 3.5, "#FFC92E"),
            (97.0, 38.6, 3.3, "#2EA2D2"),
        ):
            courbe(x, y + r, x - 0.4, 64, 86.0, 84.0, "#FFFFFF", 0.24)
            remplir(
                trace(
                    (x - 0.7, y + 1.32 * r), (x + 0.7, y + 1.32 * r), (x, y + 1.05 * r)
                ),
                mix(c, "#5E1E4E", 0.3),
            )
            ovale(
                x,
                y,
                r,
                1.16 * r,
                radial(
                    x - 0.4 * r,
                    y - 0.5 * r,
                    1.9 * r,
                    mix(c, "#FFFFFF", 0.65),
                    c,
                    mix(c, "#5E1E5E", 0.35),
                ),
            )

    def frise():
        """Écailles hexagonales, blond et brun."""
        remplir(rect(-1, 93.2, 102, 8), "#4E3236")
        for j in range(3):
            for k in range(17):
                x, y = 0.4 + 6.2 * k + 3.1 * (j % 2), 94.2 + 2.7 * j
                for q, c in (
                    (1.0, ("#E2B26E", "#C28A4E", "#F2D29A")[(k + j) % 3]),
                    (0.6, "#7E4E3E"),
                    (0.36, "#F6DCA8"),
                ):
                    remplir(
                        trace(
                            *[
                                (
                                    x + 1.92 * q * math.cos(math.radians(60 * a)),
                                    y + 1.36 * q * math.sin(math.radians(60 * a)),
                                )
                                for a in range(6)
                            ]
                        ),
                        c,
                    )
        remplir(rect(-1, 93.0, 102, 0.8), "#FFC92E")

    def sainte_helene(l, h):
        """Pavillon bleu à l'écu : pluvier, falaises et trois-mâts."""
        remplir(rect(0, 0, l, h), "#012169")
        union_jack(l / 2, h / 2)
        x, y = 0.75 * l, 0.5 * h
        ecu = trace(
            (x - 0.165 * h, y - 0.2 * h),
            (x, y - 0.24 * h, x + 0.165 * h, y - 0.2 * h),
            (x + 0.18 * h, y + 0.12 * h, x, y + 0.225 * h),
            (x - 0.18 * h, y + 0.12 * h, x - 0.165 * h, y - 0.2 * h),
        )
        remplir(ecu, "#8EB2DE")
        with decoupe(ecu):
            remplir(rect(x - 2, y - 0.3 * h, 4, 0.23 * h), "#F2D049")
            remplir(
                trace(
                    (x - 0.2 * h, y - 0.05 * h),
                    (x - 0.04 * h, y - 0.0 * h),
                    (x - 0.06 * h, y + 0.1 * h),
                    (x - 0.2 * h, y + 0.2 * h),
                ),
                "#B38C79",
            )
            remplir(
                trace(
                    (x - 0.2 * h, y + 0.11 * h),
                    (x, y + 0.08 * h, x + 0.2 * h, y + 0.11 * h),
                    (x + 0.2 * h, y + 0.3 * h),
                    (x - 0.2 * h, y + 0.3 * h),
                ),
                "#DCEAF6",
            )
            for d in (0.0, 0.055, 0.11):
                remplir(
                    rect(x + (d - 0.008) * h, y - 0.04 * h, 0.036 * h, 0.09 * h),
                    "#C2A23E",
                )
            remplir(
                trace(
                    (x - 0.03 * h, y + 0.05 * h),
                    (x + 0.15 * h, y + 0.05 * h),
                    (x + 0.12 * h, y + 0.1 * h),
                    (x, y + 0.1 * h),
                ),
                "#3E3A5E",
            )
        ovale(x - 0.005 * h, y - 0.142 * h, 0.05 * h, 0.028 * h, "#1E1A22")
        ovale(x - 0.05 * h, y - 0.17 * h, 0.022 * h, 0.02 * h, "#1E1A22")
        ligne(x - 0.005 * h, y - 0.12 * h, x - 0.005 * h, y - 0.09 * h, "#1E1A22", 0.1)

    def drapeau():
        """Pavillon du territoire, puis Union Jack."""
        with cadre_drapeau(20.8, 10.4):
            sainte_helene(20.8, 10.4)
        with cadre_drapeau(20.8, 10.4, 26.4):
            union_jack(20.8, 10.4)

    # 1.5 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        ocean()
        trois_mats(40.8, 42.2, 0.68)
        versants()
        jamestown()
        echelle_de_jacob()
        napoleon(88.0, 22.6, 0.72)
        pelouse()
        ballons()
        jonathan(34.0, 88.6, 0.88)
        pluvier(27.0, 52.2, 0.78)
        gateau(85.0, 89.8, 0.98)
        assombrir_bords("#3E1E5E", 80)
        frise()
        drapeau()
    finally:
        painter.restore()
