################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.126 – Laos                                                               #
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


def draw_laos_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    Matin au « pays du million d'éléphants » : une éléphante et son petit se
    baignent dans les vasques turquoise de Kuang Si. Le Pha That Luang doré, les
    toits plongeants du Vat Xieng Thong, les pitons de Vang Vieng survolés d'une
    montgolfière et une jarre de la plaine des Jarres entourent la quête matinale
    des moines ; fleurs de dok champa et frise de soie tissée au premier plan.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (66.0, 27.0)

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

    # 1.2 -- Ciel et pitons karstiques -----------------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 64),
            degrade(0, 0, 0, 60, "#3E5EC0", "#8E96E2", "#F2B6CE", "#FFD6A4", "#FFF0C4"),
        )
        halo(*SOLEIL, 50, 36, "#FFF6CC", 235)
        rayons(*SOLEIL, 30, 112, "#FFFCE6", 40)
        ovale(*SOLEIL, 5.4, 5.4, "#FFFEF2")
        alea = random.Random(1353)
        for x, y, l, h in ((45, 9, 11, 2.7), (90, 9, 12, 2.8), (33, 24, 8, 1.8)):
            nuage(x, y, l, h, "#FFFFFF", "#FFE2D2", "#AE9ED8", alea, 28)

    def piton(x, base, l, h, tons, graine):
        """Piton calcaire aux flancs verticaux, coiffé de jungle."""
        alea = random.Random(graine)
        roc = trace(
            (x - l * 0.6, base),
            (x - l * 0.5, base - h * 0.62),
            (x - l * 0.42, base - h * 0.98, x - l * 0.06, base - h),
            (x + l * 0.34, base - h * 0.98, x + l * 0.46, base - h * 0.56),
            (x + l * 0.62, base),
        )
        remplir(
            roc,
            (
                degrade(x - l * 0.5, 0, x + l * 0.6, 0, tons[2], tons[1], tons[0])
                if x > SOLEIL[0]
                else degrade(x - l * 0.5, 0, x + l * 0.6, 0, tons[0], tons[1], tons[2])
            ),
        )
        with decoupe(roc):
            for _ in range(nombre(h * 1.5)):
                px, py = (
                    x + alea.uniform(-0.45, 0.45) * l,
                    base - alea.uniform(0.1, 0.72) * h,
                )
                courbe(
                    px,
                    py,
                    px + alea.uniform(-0.3, 0.3),
                    py + 1.4,
                    px + alea.uniform(-0.2, 0.2),
                    py + alea.uniform(2, 4),
                    rgba(alea.choice(("#FFF0DC", tons[0])), 90),
                    0.3,
                )
            for _ in range(nombre(l * h * 1.5)):
                v = alea.random() ** 1.7
                px, py = x + alea.uniform(-0.62, 0.62) * l, base - h * (1.0 - v)
                courbe(
                    px - 0.6,
                    py + 0.3,
                    px,
                    py - 0.8,
                    px + 0.6,
                    py + 0.3,
                    tons[3 + (alea.random() < 0.42)],
                    0.6,
                )

    def pitons():
        loin = ("#8E8AC4", "#A8A2D4", "#C4B4DC", "#8E9EC8", "#B4B8DC")
        for x, l, h, g in (
            (30, 12, 21, 1),
            (40, 10, 15, 2),
            (57, 9, 13, 3),
            (74, 11, 18, 4),
            (98, 14, 24, 5),
        ):
            piton(x, 60, l, h, loin, g)
        pres = ("#5E6E96", "#8E94A8", "#D2BCB0", "#3E7E70", "#7EB07E")
        for x, l, h, g in (
            (22, 13, 24, 6),
            (86, 12, 25, 7),
            (94, 9, 16, 8),
            (79, 8, 14, 9),
        ):
            piton(x, 61, l, h, pres, g)
        halo(55, 58, 55, 6, "#FFF6DC", 190)

    def montgolfiere(x, y, e, c1, c2, c3):
        with repere(x, y, e):
            toile = trace(
                (0, 5.4),
                (-2.4, 2.4, -4.4, 0.8, -4.4, -1.6),
                (-4.4, -4.4, -2.4, -6.0, 0, -6.0),
                (2.4, -6.0, 4.4, -4.4, 4.4, -1.6),
                (4.4, 0.8, 2.4, 2.4, 0, 5.4),
            )
            remplir(
                toile,
                degrade(
                    -4.4,
                    0,
                    4.4,
                    0,
                    mix(c1, "#FFFFFF", 0.35),
                    c1,
                    mix(c1, "#30104A", 0.35),
                ),
            )
            with decoupe(toile):
                for k, w in ((-1, 2.9), (1, 2.9)):
                    trait(
                        trace((0, -6), (k * w * 1.1, -2.6, k * 0.7, 5.2), ferme=False),
                        c2,
                        0.95,
                    )
                trait(trace((-5, -1.8), (0, -0.4, 5, -1.8), ferme=False), c3, 0.9)
            for k in (-0.5, 0.5):
                ligne(k, 4.6, k, 6.8, "#4E3A3E", 0.13)
            remplir(rect(-0.75, 6.6, 1.5, 1.1), "#A8623A")

    # 1.3 -- Pha That Luang et Vat Xieng Thong ---------------------------------

    def stupa_or(x, base, e):
        or_ = ("#FFF6B8", "#FFD04E", "#E29A26", "#9E5A22")
        with repere(x, base, e):

            def fleche(px, b, l, h):
                remplir(
                    trace(
                        (px - l, b),
                        (px - l * 0.8, b - h * 0.24),
                        (px - l * 0.34, b - h * 0.34),
                        (px - l * 0.62, b - h * 0.5, px - l * 0.2, b - h * 0.66),
                        (px, b - h),
                        (px + l * 0.2, b - h * 0.66),
                        (px + l * 0.62, b - h * 0.5, px + l * 0.34, b - h * 0.34),
                        (px + l * 0.8, b - h * 0.24),
                        (px + l, b),
                    ),
                    degrade(px - l, 0, px + l, 0, *or_[1:]),
                )

            for l, y, h in ((15.6, 0, 3.6), (12.4, -3.4, 3.4)):
                remplir(rect(-l, y - h, 2 * l, h), degrade(-l, 0, l, 0, *or_))
                ligne(-l, y - h + 0.3, l, y - h + 0.3, "#FFF6C4", 0.42)
                ligne(-l, y - 0.6, l, y - 0.6, "#A8622A", 0.3)
                for k in range(int(l * 1.5)):  # merlons en pétales de lotus
                    px = -l + 0.67 + 1.334 * k
                    remplir(
                        trace(
                            (px - 0.6, y - h + 0.1),
                            (px - 0.5, y - h - 0.8, px, y - h - 1.5),
                            (px + 0.5, y - h - 0.8, px + 0.6, y - h + 0.1),
                        ),
                        degrade(-l, 0, l, 0, *or_),
                    )
            remplir(
                trace((-2.6, 0), (-2.6, -4.6), (0, -7.6), (2.6, -4.6), (2.6, 0)),
                degrade(-2.6, 0, 2.6, 0, *or_[:3]),
            )
            remplir(
                trace((-1.1, 0), (-1.1, -3.2), (0, -4.8, 1.1, -3.2), (1.1, 0)),
                "#8E3A2E",
            )
            for k in range(9):
                fleche(-10.4 + 2.6 * k, -6.6, 0.85, 6.4)
            dome = trace(
                (-8.6, -7.2),
                (-8.2, -11.6, -4.0, -12.4),
                (-2.9, -13.2),
                (-3.4, -14.4),
                (-3.1, -17.6, -1.5, -20.4),
                (-1.0, -22.0),
                (-0.42, -27.6),
                (0, -31.6),
                (0.42, -27.6),
                (1.0, -22.0),
                (1.5, -20.4),
                (3.1, -17.6, 3.4, -14.4),
                (2.9, -13.2),
                (4.0, -12.4),
                (8.2, -11.6, 8.6, -7.2),
            )
            remplir(dome, degrade(-7, 0, 7, 0, *or_))
            with decoupe(dome):
                for t in (-0.55, 0.5):
                    courbe(
                        t * 14, -7, t * 9, -12, t * 5, -12.6, rgba("#A8622A", 150), 0.24
                    )
                    courbe(
                        t * 6, -14, t * 5, -18, t * 2, -21, rgba("#A8622A", 140), 0.2
                    )
                for y in (-13.0, -14.2, -21.2, -23.0, -25.0, -27.0):
                    ligne(-5, y, 5, y, rgba("#A8622A", 170), 0.26)
                for k in range(9):
                    remplir(
                        trace(
                            (-8.4 + 2.1 * k, -7.2),
                            (-7.35 + 2.1 * k, -10.0),
                            (-6.3 + 2.1 * k, -7.2),
                        ),
                        rgba("#FFF6C4", 120),
                    )
            for k in range(8):
                fleche(-7.7 + 2.2 * k, -6.4, 0.6, 3.6)
            halo(-3, -16, 4, 9, "#FFFFFF", 90)

    def xieng_thong(x, base, e):
        """Le vat et ses toits étagés qui plongent presque jusqu'au sol."""
        or_, tuile = "#FFC83E", ("#C8683E", "#8E3E36", "#5A2432")
        with repere(x, base, e):
            remplir(
                rect(-13, -1.4, 26, 1.6),
                degrade(-13, 0, 13, 0, "#FFFFFF", "#F2E6E2", "#B8A6BC"),
            )
            remplir(rect(-8.8, -9, 17.6, 7.7), "#4E1E2A")
            for k in range(6):  # colonnes laquées d'or
                px = -7.6 + 3.04 * k
                remplir(
                    rect(px - 0.5, -9, 1.0, 7.7),
                    degrade(px - 0.5, 0, px + 0.5, 0, "#FFE89A", or_, "#A8622A"),
                )
            for px in (-3.0, 0.05, 3.1):
                remplir(
                    trace(
                        (px - 0.85, -1.4),
                        (px - 0.85, -4.8),
                        (px, -6.4, px + 0.85, -4.8),
                        (px + 0.85, -1.4),
                    ),
                    "#E2A83E",
                )
                ligne(px, -1.6, px, -5.2, "#7E3A26", 0.2)
            for k, (haut, bas, large) in enumerate(
                ((-23.6, -12.4, 9.0), (-20.8, -8.6, 11.2), (-17.6, -4.2, 13.8))
            ):
                toit = trace(
                    (0, haut),
                    (large * 0.30, haut + (bas - haut) * 0.62, large, bas),
                    (large - 1.0, bas + 1.1),
                    (large * 0.34, haut + (bas - haut) * 0.86, 0, haut + 4.6),
                    (
                        -large * 0.34,
                        haut + (bas - haut) * 0.86,
                        -large + 1.0,
                        bas + 1.1,
                    ),
                    (-large, bas),
                    (-large * 0.30, haut + (bas - haut) * 0.62, 0, haut),
                )
                remplir(toit, degrade(-large, 0, large, 0, *tuile))
                with decoupe(toit):
                    for j in range(26):
                        px = -large + 2 * large * j / 25
                        ligne(px * 0.5, haut, px, bas + 2, rgba("#FFB48E", 70), 0.13)
                for s in (-1, 1):
                    trait(
                        trace(
                            (0, haut),
                            (
                                s * large * 0.30,
                                haut + (bas - haut) * 0.62,
                                s * large,
                                bas,
                            ),
                            ferme=False,
                        ),
                        or_,
                        0.5,
                    )
                    courbe(
                        s * large,
                        bas,
                        s * (large + 0.9),
                        bas - 0.1,
                        s * (large + 1.1),
                        bas - 1.4,
                        or_,
                        0.42,
                    )
                courbe(0, haut, 0.4, haut - 1.6, -0.6, haut - 3.0, or_, 0.42)
            fronton = trace(
                (0, -13.4),
                (3.2, -8.6, 7.4, -6.4),
                (6.6, -5.6),
                (3, -7.0, 0, -7.1),
                (-3, -7.0, -6.6, -5.6),
                (-7.4, -6.4),
                (-3.2, -8.6, 0, -13.4),
            )
            remplir(fronton, degrade(-7, 0, 7, 0, "#FFE89A", or_, "#C8803A"))
            corolle(0, -9.4, 1.5, 12, 0, "#8E2A2E", "#FFF6C4", 0.3, 0.5)
            for s in (-1, 1):
                for k in range(3):
                    courbe(
                        s * (1.8 + 1.2 * k),
                        -8.0 + 0.4 * k,
                        s * (2.6 + 1.2 * k),
                        -8.8 + 0.5 * k,
                        s * (3.0 + 1.2 * k),
                        -7.4 + 0.4 * k,
                        "#8E2A2E",
                        0.22,
                    )
            for s in (-1, 1):  # lions gardiens et marches
                remplir(rect(s * 3.2 - 0.6, -1.2, 1.2, 1.5), "#FFFFFF")
            for k in range(3):
                remplir(
                    rect(-2.6 - 0.4 * k, -0.9 + 0.4 * k, 5.2 + 0.8 * k, 0.42),
                    ("#FFFFFF", "#E9DCE2", "#CDBCCB")[k],
                )

    # 1.4 -- Kuang Si ----------------------------------------------------------

    def terre():
        alea = random.Random(626)
        remplir(
            trace(
                (-2, 60),
                (30, 58.4, 62, 60.6),
                (84, 61.6, 102, 60.0),
                (102, 96),
                (-2, 96),
            ),
            degrade(0, 59, 0, 94, "#C8DE7E", "#82BC58", "#3E8A4E", "#1E5A48"),
        )
        for _ in range(nombre(24)):
            x = alea.choice(
                (alea.uniform(26, 31), alea.uniform(57, 70), alea.uniform(95, 101))
            )
            feuillu(
                x,
                60.4 + alea.uniform(-0.6, 1.0),
                1.9,
                1.6,
                "#1E5E4A",
                "#4E9E56",
                "#D2E27E",
                alea,
                0.5,
            )
        herbes(
            200, (54, 64, 101, 93), 2.4, ("#D9EE94", "#5EAA4E", "#2F7E4A"), alea, 0.2
        )

    def rideau(x1, x2, y1, y2, alea, bombe=0.0):
        """Nappe d'eau tombante, faite de filets de largeurs inégales."""
        n = max(4, int((x2 - x1) / 0.62))
        haut, bas = [], []
        for i in range(n + 1):
            t = i / n
            px = x1 + (x2 - x1) * t
            haut.append(
                (px, y1 + bombe * math.sin(math.pi * t) * 0.6 + alea.uniform(0, 0.3))
            )
            bas.append(
                (px, y2 + bombe * math.sin(math.pi * t) * 0.6 - alea.uniform(0, 0.5))
            )
        nappe = trace(*haut, *reversed(bas))
        remplir(nappe, degrade(0, y1, 0, y2, "#FFFFFF", "#D9F8FB", "#A8E9F0"))
        for (ax, ay), (bx, by) in zip(haut, bas):
            c = alea.choice(("#FFFFFF", "#7ED2E2", "#FFFFFF", "#4EB4C8"))
            ligne(
                ax + 0.3,
                ay + 0.2,
                bx + 0.3,
                by - alea.uniform(0, 0.3) * (y2 - y1),
                rgba(c, 190),
                alea.uniform(0.16, 0.42),
            )

    def kuang_si():
        alea = random.Random(29)
        falaise = trace(
            (-2, 40.6),
            (6, 38.6, 12, 40.6),
            (20, 41.6, 23.6, 47),
            (27, 53, 25.6, 60),
            (29.6, 66, 27, 74),
            (-2, 78),
        )
        remplir(falaise, degrade(0, 40, 0, 74, "#4E8E56", "#2E6E50", "#1E4E46"))
        with decoupe(falaise):
            for _ in range(nombre(620)):
                px, py = alea.uniform(-1, 29), alea.uniform(39, 75)
                courbe(
                    px - 0.7,
                    py + 0.4,
                    px,
                    py - 0.9,
                    px + 0.7,
                    py + 0.4,
                    alea.choice(("#8EC25E", "#3E8A52", "#C4E07E")),
                    0.5,
                )
        for x1, x2, y1, y2 in (
            (10.4, 13.2, 41.0, 48.0),
            (3.2, 5.0, 46.4, 53.6),
            (19.0, 20.8, 47.2, 55.0),
            (7.8, 15.4, 46.8, 54.0),
            (1.0, 8.4, 52.4, 61.0),
            (16.2, 23.4, 53.6, 61.4),
            (5.6, 18.6, 52.8, 61.4),
        ):
            rideau(x1, x2, y1, y2, alea)
            for _ in range(3):  # touffes accrochées aux ressauts
                px = alea.uniform(x1, x2)
                for d in (-0.9, 0, 0.9):
                    courbe(
                        px,
                        y1 + 1.0,
                        px + d * 0.6,
                        y1 - 0.4,
                        px + d * 1.5,
                        y1 + 0.3,
                        ("#8EC25E", "#2E7A4E")[d == 0],
                        0.5,
                    )
        halo(12, 61, 14, 3.4, "#FFFFFF", 210)
        # Vasques de travertin
        vasques = (
            trace(
                (-2, 60.6),
                (10, 58.8, 24, 61.4),
                (30, 63.6, 27.6, 66.2),
                (14, 68.8, -2, 66.6),
            ),
            trace(
                (-2, 65.6),
                (16, 65.2, 30, 66.6),
                (41, 69.0, 38.6, 73.4),
                (20, 77.0, -2, 74.4),
            ),
            trace(
                (-2, 72.6),
                (20, 71.4, 40, 73.4),
                (60, 76.2, 63, 83),
                (66, 90, 58, 96),
                (-2, 96),
            ),
        )
        for i, v in enumerate(vasques):
            trait(v, ("#D2C8A4", "#E2D6B0", "#F2E6C4")[i], 1.9)
            trait(v, "#8E8A6E", 0.3)
            remplir(
                v,
                degrade(0, 60 + 6 * i, 0, 70 + 12 * i, "#D2FFF6", "#5EE0DA", "#1EA8B8"),
            )
            with decoupe(v):
                y1 = (61, 67, 74)[i]
                vagues(
                    y1,
                    y1 + (5, 7, 20)[i],
                    ("#FFFFFF", "#A8F2EC", "#1E94AC"),
                    alea,
                    (30, 50, 150)[i],
                    -1,
                    (30, 41, 66)[i],
                )
        rideau(-1, 25, 66.6, 69.6, alea, 1.2)
        rideau(-1, 35, 74.6, 77.6, alea, 1.5)
        halo(12, 69.8, 13, 1.1, "#FFFFFF", 190)
        halo(17, 77.8, 18, 1.2, "#FFFFFF", 190)

    # 1.5 -- Éléphants au bain -------------------------------------------------

    def elephant(x, y, e, petit=False, sens=-1):
        clair, gris, sombre = "#C2B4BE", "#8E8096", "#4E4262"
        with repere(x, y, e, 0, sens):
            for pts, l in (
                ([(-2.6, -12), (-2.0, -6), (-2.6, -0.2)], (5.4, 4.0, 4.0)),
                ([(7.6, -12), (7.0, -6), (7.6, -0.2)], (5.6, 4.0, 3.8)),
            ):
                remplir(ruban(lisser(pts, 6), l), sombre)
            courbe(15.0, -20, 18.4, -16, 17.6, -9.4, gris, 0.8)
            for k in range(5):
                courbe(
                    17.6,
                    -10,
                    17.2 + 0.3 * k,
                    -7.6,
                    16.6 + 0.6 * k,
                    -6.0,
                    "#2E2444",
                    0.3,
                )
            corps = trace(
                (-10, -20),
                (-7, -27.4, 2, -27.8),
                (12.6, -27.6, 15.0, -19.4),
                (16.0, -12, 13.4, -8),
                (2, -4.6, -8, -8),
                (-11, -13, -10, -20),
            )
            remplir(corps, degrade(0, -28, 0, -6, clair, gris, "#6E6284"))
            with decoupe(corps):
                alea = random.Random(12)
                for _ in range(nombre(60)):
                    px, py = alea.uniform(-8, 14), alea.uniform(-26, -7)
                    courbe(
                        px,
                        py,
                        px + 0.8,
                        py + 0.5,
                        px + 1.7,
                        py + alea.uniform(-0.2, 0.4),
                        rgba(sombre, 80),
                        0.14,
                    )
                halo(4, -26.6, 9, 2.2, "#FFF0DC", 130)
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
                    degrade(pts[0][0] - 3, 0, pts[0][0] + 5, 0, clair, gris, "#6E6284"),
                )
                px = pts[-1][0]
                for k in range(4):
                    courbe(
                        px - 2.0,
                        -3.8 - k * 1.3,
                        px,
                        -3.4 - k * 1.3,
                        px + 2.0,
                        -3.9 - k * 1.3,
                        rgba(sombre, 110),
                        0.18,
                    )
            if petit:
                trompe = lisser(
                    [
                        (-15.4, -20.6),
                        (-18.6, -14.6),
                        (-20.6, -9.0),
                        (-23.6, -8.0),
                        (-25.0, -10.4),
                    ],
                    8,
                )
            else:
                trompe = lisser(
                    [
                        (-15.4, -20.6),
                        (-19.6, -15.8),
                        (-23.8, -15.6),
                        (-26.4, -19.8),
                        (-25.6, -25.6),
                        (-22.6, -28.4),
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
            if not petit:
                alea = random.Random(5)
                for k in range(nombre(70)):  # gerbe d'eau
                    t = alea.random()
                    a = math.radians(alea.uniform(-78, -16))
                    d = 3 + 17 * t
                    px, py = (
                        -22.2 + d * math.cos(a) * 0.95,
                        -29.4 + d * math.sin(a) * 0.8 + 8.5 * t * t,
                    )
                    ovale(
                        px,
                        py,
                        0.6 - 0.24 * t,
                        0.86 - 0.34 * t,
                        rgba(alea.choice(("#FFFFFF", "#C4F6F6", "#8EE2EA")), 230),
                    )
            tete = trace(
                (-8.4, -24),
                (-9.0, -30.0, -13.0, -30.4),
                (-15.2, -32.4, -17.8, -30.2),
                (-20.6, -27.6, -20.0, -21.4),
                (-19.6, -17.6, -16.4, -16.2),
                (-13.0, -12.4, -9.4, -14.6),
                (-7.0, -18, -8.4, -24),
            )
            remplir(tete, radial(-16.6, -26, 12, "#DCD0D8", clair, gris))
            for k in range(7):
                courbe(
                    -12.4 - 0.8 * k,
                    -31.0 + 0.1 * abs(k - 3),
                    -12.6 - 0.9 * k,
                    -32.4,
                    -13.2 - 0.9 * k,
                    -33.0,
                    sombre,
                    0.16,
                )
            halo(-17.6, -20.0, 2.6, 4.0, "#E9B4B4", 120)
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
            r = 1.35 if petit else 1.0
            ovale(-17.0, -23.4, 0.72 * r, 0.66 * r, "#241A34")
            ovale(-17.2, -23.6, 0.24 * r, 0.24 * r, "#FFFFFF")
            courbe(-18.2, -24.2, -17.0, -25.0, -15.8, -24.0, sombre, 0.26)
            courbe(-17.4, -16.2, -16.0, -15.0, -14.0, -15.6, sombre, 0.3)

    def remous(x, y, l):
        for k in range(3):
            for s in (-1, 1):
                courbe(
                    x,
                    y + 0.9 + 0.7 * k,
                    x + s * l * 0.7,
                    y + 0.9 + 0.7 * k,
                    x + s * (l + 1.6 * k),
                    y - 0.2 + 0.5 * k,
                    rgba("#FFFFFF", 220 - 60 * k),
                    0.42,
                )

    # 1.6 -- Quête des moines --------------------------------------------------

    def moine(x, y, e, enfant=False):
        peau, safran, ombre = "#D29A6E", "#FF9A1E", "#C85A12"
        with repere(x, y, e):
            ovale(0.4, 0.2, 2.9, 0.5, rgba("#1E4A3A", 150))
            for px in (-0.7, 0.9):
                ligne(px, -1.6, px, -0.2, peau, 0.62)
                ovale(px - 0.3, 0, 0.72, 0.3, peau)
            robe = trace(
                (-1.6, -10.6),
                (-2.6, -6, -2.2, -1.4),
                (0, -0.8, 2.2, -1.4),
                (2.6, -6, 1.7, -10.6),
                (0, -11.4, -1.6, -10.6),
            )
            remplir(robe, degrade(-2.4, 0, 2.4, 0, "#FFC04E", safran, ombre))
            with decoupe(robe):
                for k in range(5):
                    courbe(
                        1.9 - 0.3 * k,
                        -10.6,
                        -0.4 - 0.4 * k,
                        -6,
                        -1.6 + 0.7 * k,
                        -1,
                        rgba(ombre, 170),
                        0.2,
                    )
            remplir(
                trace((1.0, -11.0), (2.2, -9.6, 1.9, -6.0), (0.9, -6.0)),
                rgba(ombre, 170),
            )
            remplir(
                ruban(
                    lisser([(-1.2, -9.8), (-2.2, -8.0), (-2.5, -6.8)], 5),
                    (0.95, 0.8, 0.62),
                ),
                peau,
            )
            remplir(
                trace((-3.9, -7.4), (-3.8, -5.0, -2.5, -4.9), (-1.2, -5.0, -1.1, -7.4)),
                degrade(-3.9, 0, -1, 0, "#7E5A5E", "#3A2232"),
            )
            remplir(trace((-3.9, -7.4), (-2.5, -8.4, -1.1, -7.4)), "#E2B45E")
            ovale(-0.1, -12.7, 1.45, 1.7, peau)
            remplir(
                trace(
                    (-1.4, -13.0),
                    (-1.2, -14.6, 0, -14.6),
                    (1.6, -14.4, 1.35, -12.4),
                    (0.8, -13.6, -1.4, -13.0),
                ),
                mix(peau, "#4E3A3A", 0.3),
            )
            ovale(0.7, -12.4, 0.3, 0.45, mix(peau, "#8E4A2E", 0.4))
            courbe(-1.2, -12.6, -0.85, -12.4, -0.5, -12.6, "#3A1E1E", 0.17)
            courbe(-1.1, -11.7, -0.8, -11.5, -0.5, -11.7, "#8E3E2E", 0.15)

    def donatrice(x, y, e):
        """Femme agenouillée en sinh de soie, panier de riz gluant devant elle."""
        peau = "#E2AE82"
        with repere(x, y, e):
            ovale(0.4, 0.3, 5.2, 0.7, rgba("#1E4A3A", 150))
            jupe = trace(
                (-1.2, -5.2),
                (-2.6, -2.4, -2.4, 0),
                (4.4, 0.4),
                (5.6, -0.8, 4.4, -2.2),
                (2.6, -4.2, 1.7, -5.4),
            )
            remplir(jupe, degrade(-2, 0, 5, 0, "#8E2A8E", "#5E1E72", "#3A1452"))
            trait(trace((-2.4, -0.5), (4.6, -0.1), ferme=False), "#FFC83E", 0.72)
            for k in range(6):
                ovale(-1.7 + 1.1 * k, -0.5, 0.24, 0.24, "#C8264E")
            buste = trace(
                (-1.3, -9.2),
                (0.2, -9.9, 1.6, -9.2),
                (1.9, -7, 1.8, -5.0),
                (-1.3, -5.0),
                (-1.6, -7, -1.3, -9.2),
            )
            remplir(buste, degrade(-1.5, 0, 1.9, 0, "#FFF6E6", "#E2C4CE"))
            with decoupe(buste):
                trait(
                    trace((1.8, -9.6), (0.2, -7.4, -1.6, -5.4), ferme=False),
                    "#E2366E",
                    1.4,
                )
                trait(
                    trace((1.1, -9.9), (-0.4, -7.7, -2.0, -6.2), ferme=False),
                    "#FFC83E",
                    0.24,
                )
            remplir(
                ruban(
                    lisser([(0.6, -8.8), (-1.6, -7.4), (-3.4, -8.4)], 6),
                    (1.0, 0.9, 0.6),
                ),
                peau,
            )
            ovale(-3.7, -8.7, 0.46, 0.46, peau)
            ovale(-3.9, -9.3, 0.42, 0.34, "#FFFFFF")
            ovale(0, -11.3, 1.4, 1.65, peau)
            remplir(
                trace(
                    (-1.3, -11.8),
                    (-1.2, -13.3, 0.2, -13.2),
                    (1.9, -13.0, 1.6, -10.6),
                    (1.0, -10.2),
                    (0.8, -12.0, -1.3, -11.8),
                ),
                "#241420",
            )
            ovale(1.6, -12.8, 0.95, 0.9, "#241420")
            ovale(1.3, -13.6, 0.4, 0.34, "#FFF6E6")
            courbe(-1.1, -11.2, -0.8, -11.0, -0.5, -11.2, "#3A1E1E", 0.17)
            courbe(-1.0, -10.4, -0.7, -10.2, -0.4, -10.4, "#C8364E", 0.18)
            remplir(
                trace((-6.2, -2.6), (-5.8, 0.1), (-3.6, 0.1), (-3.2, -2.6)),
                degrade(-6, 0, -3, 0, "#F2C47A", "#A8703A"),
            )
            for k in range(3):
                ligne(
                    -6.1 + 0.1 * k,
                    -2.0 + 0.7 * k,
                    -3.3 - 0.1 * k,
                    -2.0 + 0.7 * k,
                    "#8E5A2E",
                    0.15,
                )
            ovale(-4.7, -2.7, 1.4, 0.6, "#FFFFFF")

    # 1.7 -- Jarre de pierre, dok champa et soie -------------------------------

    def jarre(x, y, e):
        alea = random.Random(77)
        with repere(x, y, e):
            halo(0.6, 0.4, 7.4, 1.2, "#143E34", 210)
            panse = trace(
                (-3.6, -11.6),
                (-5.4, -6, -4.6, -0.4),
                (0, 1.0, 4.6, -0.4),
                (5.4, -6, 3.6, -11.6),
            )
            remplir(panse, degrade(-5, 0, 5, 0, "#E2D2C0", "#A89A98", "#5E5468"))
            with decoupe(panse):
                for _ in range(nombre(70)):
                    ovale(
                        alea.uniform(-5, 5),
                        alea.uniform(-11, 1),
                        alea.uniform(0.15, 0.6),
                        alea.uniform(0.1, 0.36),
                        rgba(alea.choice(("#FFF6E2", "#4E4860", "#8EA06E")), 90),
                    )
                courbe(-2.6, -11, -1.4, -7, -2.4, -3, rgba("#3A3048", 150), 0.2)
            ovale(0, -11.6, 3.8, 1.3, "#E9DCCB")
            ovale(0, -11.5, 2.7, 0.85, "#3A3048")

    def champa(x, y, r, angle=0, bouton=False):
        if bouton:
            with repere(x, y, 1, angle):
                remplir(
                    trace(
                        (0, 0),
                        (r * 0.5, -r * 0.34, r * 1.3, 0),
                        (r * 0.5, r * 0.34, 0, 0),
                    ),
                    degrade(0, 0, r * 1.3, 0, "#FFD23E", "#FFF6DC", "#F2A0B4"),
                )
        else:
            corolle(x, y, r, 5, angle, "#FFFFFF", "#FFC21E", 0.44, 0.1, 0.92, 0.12)

    def rameau():
        for pts, w in (
            ([(103, 95), (94, 89), (88, 85.6)], (1.7, 1.1, 0.8)),
            ([(98, 92), (95.6, 84.6), (96.6, 80)], (1.0, 0.8, 0.6)),
        ):
            branche(pts, w, "#5E4648", "#8E6E62", "#C4A488", 5)
        for x, y, a, l in (
            (88.6, 86, 196, 7.4),
            (88.4, 86, 156, 6.8),
            (89.4, 86.4, 128, 6.2),
            (96.6, 80.6, -122, 7.0),
            (96.8, 80.6, -52, 6.4),
            (96.4, 81, -160, 6.4),
            (90, 86.4, -120, 5.6),
            (97.6, 88, 20, 6),
        ):
            feuille(x, y, a, l, 1.35, "#2E8A52", "#A8E07E")
        for x, y, r, a in (
            (91.4, 82.6, 2.5, 10),
            (94.6, 86.4, 2.7, 40),
            (89.6, 88.6, 2.3, 60),
            (96.8, 77.6, 2.4, 20),
            (99.0, 82.4, 2.4, 50),
        ):
            champa(x, y, r, a)
        for x, y, a in ((93.4, 79.4, -70), (87.0, 84.4, 200), (99.4, 78.4, -40)):
            champa(x, y, 1.6, a, True)

    def soie():
        """Bordure de sinh : losanges brochés et motifs en crochets."""
        remplir(rect(-1, 94.2, 102, 7), "#6E1452")
        for y, c, h in (
            (94.2, "#FFC83E", 0.5),
            (94.9, "#E2366E", 0.3),
            (99.3, "#E2366E", 0.3),
            (99.7, "#FFC83E", 0.5),
        ):
            remplir(rect(-1, y, 102, h), c)
        for i in range(13):
            x = 8.33 * i
            for a, c in (
                (2.0, "#FFC83E"),
                (1.5, "#2A1E6E"),
                (0.95, "#2EB4A8"),
                (0.42, "#FFF6DC"),
            ):
                remplir(
                    trace(
                        (x - a * 1.25, 97.2),
                        (x, 97.2 - a),
                        (x + a * 1.25, 97.2),
                        (x, 97.2 + a),
                    ),
                    c,
                )
            for s in (-1, 1):
                for v in (-1, 1):
                    trait(
                        trace(
                            (x + 4.17 + s * 0.3, 97.2 + v * 0.3),
                            (x + 4.17 + s * 0.3, 97.2 + v * 1.5),
                            (x + 4.17 + s * 1.5, 97.2 + v * 1.5),
                            (x + 4.17 + s * 1.5, 97.2 + v * 0.7),
                            (x + 4.17 + s * 0.9, 97.2 + v * 0.7),
                            ferme=False,
                        ),
                        "#FFD87E",
                        0.32,
                    )

    # 1.8 -- Drapeau -----------------------------------------------------------

    def drapeau():
        l, h = 20.0, 13.333
        with cadre_drapeau(l, h):
            painter.fillRect(QRectF(0, 0, l, h), QColor("#CE1126"))
            painter.fillRect(QRectF(0, h / 4, l, h / 2), QColor("#002868"))
            ovale(l / 2, h / 2, h * 0.2, h * 0.2, "#FFFFFF")

    # 1.9 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        pitons()
        montgolfiere(33, 33, 0.72, "#E2463E", "#FFC83E", "#2E7EC8")
        montgolfiere(82, 20, 0.95, "#8E3EB4", "#FFD84E", "#2EB4A8")
        volee(((55, 20, 0.6), (58, 18, 0.45), (52, 22, 0.45)), "#6E5E9E")
        terre()
        stupa_or(45, 63.6, 0.92)
        xieng_thong(83, 68.6, 0.98)
        kuang_si()
        for x, y in ((66.4, 78.2), (72.0, 77.6), (77.6, 77.0), (83.0, 76.5)):
            moine(x, y, 0.8)
        donatrice(61.0, 80.6, 0.86)
        elephant(48.8, 91.2, 0.4, True)
        remous(48.8, 91.0, 7)
        elephant(25.0, 89.4, 0.86)
        remous(24.4, 89.0, 16)
        jarre(75.6, 91.4, 0.78)
        rameau()
        soie()
        assombrir_bords("#2E1452", 85)
        drapeau()
    finally:
        painter.restore()
