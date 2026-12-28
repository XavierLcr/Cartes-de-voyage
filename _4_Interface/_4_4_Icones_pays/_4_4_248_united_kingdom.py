################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.248 – Royaume-Uni                                                        #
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


def draw_united_kingdom_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    Une histoire vraie : le soir du 30 décembre 1952, le bus n° 78 roulait sur Tower Bridge
    quand le pont se mit à s'ouvrir ; le chauffeur, Albert Gunter, accéléra et sauta
    par-dessus le vide. Big Ben, la Tour de Londres, un de ses corbeaux et un Beefeater venu
    fermer les portes assistent au saut ; la frise réunit les fleurs des quatre nations.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (55.6, 42.6)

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

    # 1.2 -- Crépuscule et pleine lune -----------------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 64),
            degrade(
                0,
                0,
                0,
                62,
                "#141C5E",
                "#2E2E8E",
                "#6A3EA8",
                "#C25AA8",
                "#FF9A92",
                "#FFD08E",
            ),
        )
        alea = random.Random(78)
        etoiles(70, 34, alea)
        halo(*SOLEIL, 46, 34, "#FFB2A2", 190)
        rayons(*SOLEIL, 30, 120, "#FFE6D2", 34)
        for x, y, l, h in (
            (46, 8.6, 9, 1.0),
            (91, 13, 10, 1.4),
            (6, 25.4, 8, 1.0),
            (97, 30.4, 7, 0.9),
            (68, 21.4, 7, 0.8),
        ):
            nuage(x, y, l, h, "#FFB6B2", "#E27EB2", "#6E4AA2", alea, 26)

    def lune():
        x, y = SOLEIL
        halo(x, y, 21, 21, "#FFF2D2", 235)
        r = 12.6
        disque = QPainterPath()
        disque.addEllipse(QPointF(x, y), r, r)
        remplir(disque, radial(x - 3, y - 3, 17, "#FFFFF6", "#FFF6D2", "#FFE2A8"))
        with decoupe(disque):  # mers lunaires
            for dx, dy, rx, ry in (
                (-5.0, -4.6, 3.4, 2.6),
                (-7.6, 1.6, 2.6, 3.6),
                (4.4, -7.4, 3.0, 1.8),
                (7.6, -2.0, 2.2, 2.8),
                (1.6, 8.4, 4.0, 2.0),
                (-2.0, 5.0, 1.8, 1.4),
            ):
                ovale(x + dx, y + dy, rx, ry, rgba("#EEC28E", 105))
            for dx, dy, q in (
                (-2.0, -9.4, 0.8),
                (9.4, 4.4, 1.0),
                (-9.8, -3.8, 0.7),
                (6.0, 5.4, 0.7),
            ):
                ovale(x + dx, y + dy, q, q, rgba("#FFFFFF", 150))

    # 1.3 -- Londres au loin ---------------------------------------------------

    def lointains():
        """Rive opposée : dôme de Saint-Paul et toits dans la brume."""
        alea = random.Random(1666)
        c = "#8E4E9E"
        x = 40.0
        while x < 74:
            l, h = alea.uniform(1.4, 2.8), alea.uniform(2.2, 5.0)
            remplir(rect(x, 61.6 - h, l, h), mix(c, "#6E3E92", alea.random()))
            for k in range(3):
                ligne(
                    x + 0.4 + 0.6 * k,
                    61.0 - h * 0.7,
                    x + 0.4 + 0.6 * k,
                    61.3 - h * 0.7,
                    "#FFD27E",
                    0.24,
                )
            x += l * 0.94
        with repere(66.6, 61.6, 1):
            remplir(rect(-3.0, -4.6, 6.0, 4.6), c)
            remplir(rect(-2.1, -6.6, 4.2, 2.2), "#A25EA8")
            remplir(
                trace((-2.3, -6.4), (-2.2, -9.2, 0, -9.6), (2.2, -9.2, 2.3, -6.4)),
                degrade(-2.3, 0, 2.3, 0, "#C27EBE", "#8E4E9E"),
            )
            remplir(rect(-0.4, -10.8, 0.8, 1.4), c)
            ligne(0, -12.0, 0, -10.6, c, 0.24)

    def pinacle(x, y, h, l, c1, c2):
        remplir(
            trace((x - l / 2, y), (x, y - h), (x + l / 2, y)),
            degrade(x - l / 2, 0, x + l / 2, 0, c1, c2),
        )
        ovale(x, y - h, 0.14 * l + 0.1, 0.14 * l + 0.14, "#FFE27E")

    def westminster():
        """Palais de Westminster et la tour de Big Ben, illuminés."""
        clair, moyen, sombre = "#FFE6A2", "#EDAE5E", "#9E5E52"
        remplir(
            rect(-1, 52.6, 11.6, 9.6),
            degrade(0, 52, 0, 62, "#D88E5E", "#F2BE6E", "#FFE29A"),
        )
        for k in range(9):
            px = -0.4 + 1.36 * k
            remplir(rect(px + 0.42, 54.4, 0.5, 2.6), "#7E3E52")
            remplir(rect(px + 0.42, 58.0, 0.5, 2.8), "#7E3E52")
            remplir(
                rect(px - 0.22, 51.4, 0.44, 10.8),
                degrade(px - 0.22, 0, px + 0.22, 0, clair, sombre),
            )
            pinacle(px, 51.6, 1.8, 0.6, clair, sombre)
        ligne(-1, 57.4, 10.6, 57.4, sombre, 0.3)
        remplir(
            trace((-1, 52.6), (-1, 50.4), (8.8, 50.4), (10.4, 52.6)),
            degrade(0, 50, 0, 53, "#5E5AA2", "#3E3A7E"),
        )
        with repere(15.2, 62.0, 0.9):  # tour de l'horloge
            w = 3.1
            remplir(
                rect(-w, -28, 2 * w, 28), degrade(-w, 0, w, 0, clair, moyen, "#B26E52")
            )
            for k in range(6):
                px = -w + 0.62 + 0.99 * k
                ligne(px, -27, px, -1, rgba(sombre, 190), 0.3)
            for y in (-22.4, -17.4, -12.4, -7.4, -2.4):
                remplir(
                    rect(-w, y, 2 * w, 0.7),
                    degrade(-w, 0, w, 0, "#FFF2C2", moyen, sombre),
                )
                for k in range(5):
                    remplir(rect(-w + 0.86 + 0.99 * k, y - 2.6, 0.46, 1.7), "#7E3E4E")
            for s in (-1, 1):
                remplir(
                    rect(w * s - 0.45, -28.6, 0.9, 28.6),
                    degrade(w * s - 0.45, 0, w * s + 0.45, 0, clair, sombre),
                )
            remplir(
                rect(-3.7, -36.2, 7.4, 8.0),
                degrade(-3.7, 0, 3.7, 0, "#FFF2C2", "#F2BE6E", "#B26E52"),
            )
            remplir(rect(-4.0, -28.6, 8.0, 0.8), "#FFE29A")
            remplir(rect(-4.0, -36.8, 8.0, 0.8), "#FFE29A")
            halo(0, -32.2, 6.4, 6.4, "#FFF2B2", 200)
            ovale(0, -32.2, 3.15, 3.15, "#1E2E6E")
            ovale(0, -32.2, 2.85, 2.85, "#FFE28E")
            ovale(0, -32.2, 2.55, 2.55, "#FFFBEA")
            for k in range(12):
                t = math.radians(30 * k)
                ligne(
                    2.0 * math.cos(t),
                    -32.2 + 2.0 * math.sin(t),
                    2.4 * math.cos(t),
                    -32.2 + 2.4 * math.sin(t),
                    "#1E2E6E",
                    0.26,
                )
            ligne(
                0, -32.2, -1.5, -33.0, "#1E2E6E", 0.46
            )  # neuf heures et demie passées
            ligne(0, -32.2, -1.1, -30.4, "#1E2E6E", 0.34)
            for s in (-1, 1):
                pinacle(3.7 * s, -36.6, 2.2, 0.8, clair, sombre)
            remplir(
                trace((-3.4, -36.8), (-2.5, -39.4), (2.5, -39.4), (3.4, -36.8)),
                degrade(-3, 0, 3, 0, "#7E8EDA", "#4E56A2", "#2E2E72"),
            )
            remplir(
                rect(-2.3, -41.4, 4.6, 2.0),
                degrade(-2.3, 0, 2.3, 0, "#FFE6A2", "#D88E5E"),
            )
            for k in range(4):
                remplir(rect(-1.8 + 1.0 * k, -41.0, 0.55, 1.6), "#FFFBE2")
            remplir(
                trace((-2.6, -41.4), (0, -48.0), (2.6, -41.4)),
                degrade(-2.6, 0, 2.6, 0, "#7E8EDA", "#4E56A2", "#2E2E72"),
            )
            for k in range(3):
                ligne(
                    -1.8 + 0.6 * k,
                    -43.0 - 1.4 * k,
                    1.8 - 0.6 * k,
                    -43.0 - 1.4 * k,
                    "#FFD86E",
                    0.22,
                )
            ligne(0, -50.0, 0, -47.6, "#FFD86E", 0.3)
            ovale(0, -48.4, 0.36, 0.36, "#FFF2B2")

    def tour_de_londres():
        """La Tour Blanche, sur sa butte."""
        alea = random.Random(1078)
        remplir(
            trace((80, 64), (84, 59.6, 92, 59.4), (98, 59.4, 102, 60.4), (102, 64)),
            degrade(0, 59, 0, 64, "#6EA26E", "#3E6E6E"),
        )
        with repere(93.0, 60.4, 1):
            murs = trace((-6.4, 0), (-6.4, -13.4), (6.4, -13.4), (6.4, 0))
            remplir(murs, degrade(-6.4, 0, 6.4, 0, "#FFF2D2", "#F2D2B2", "#B28EA2"))
            with decoupe(murs):
                for _ in range(nombre(70)):
                    px, py = alea.uniform(-6, 6), alea.uniform(-13, 0)
                    ligne(
                        px,
                        py,
                        px + 0.6,
                        py,
                        rgba(alea.choice(("#FFFFFF", "#A87E8E")), 120),
                        0.24,
                    )
            for k in range(9):
                remplir(rect(-6.4 + 1.5 * k, -14.4, 0.8, 1.2), "#F2D2B2")
            for k in range(4):
                px = -3.6 + 2.4 * k
                for y, h in ((-10.6, 2.0), (-6.4, 2.4)):
                    remplir(
                        trace(
                            (px - 0.5, y + h),
                            (px - 0.5, y + 0.5),
                            (px, y - 0.4, px + 0.5, y + 0.5),
                            (px + 0.5, y + h),
                        ),
                        "#6E3E5E",
                    )
            for px, l, b in (
                (-6.4, 2.6, -16.4),
                (6.2, 2.8, -16.4),
                (-1.6, 2.0, -16.0),
                (2.0, 2.0, -16.0),
            ):
                remplir(
                    rect(px - l / 2, b, l, (-b if abs(px) > 5 else 3.0)),
                    degrade(
                        px - l / 2, 0, px + l / 2, 0, "#FFF6DE", "#F2D2B2", "#A27E9A"
                    ),
                )
                remplir(rect(px - l / 2 - 0.2, b - 0.4, l + 0.4, 0.6), "#FFF2D2")
                remplir(rect(px - 0.3, b + 1.0, 0.6, 1.4), "#6E3E5E")
                remplir(
                    trace(
                        (px - l / 2 - 0.1, b - 0.4),
                        (px - l / 2 - 0.1, b - 2.2, px, b - 3.0),
                        (px + l / 2 + 0.1, b - 2.2, px + l / 2 + 0.1, b - 0.4),
                    ),
                    degrade(
                        px - l / 2, 0, px + l / 2, 0, "#8EA2E2", "#5E62AE", "#3A3678"
                    ),
                )
                ligne(px, b - 4.4, px, b - 2.6, "#FFD86E", 0.24)
                ovale(px, b - 3.2, 0.3, 0.3, "#FFE8A2")
            remplir(rect(-1.0, -3.2, 2.0, 3.2), "#5E3452")
            ligne(0.2, -23.6, 0.2, -14, "#F2E2D2", 0.24)
            with repere(0.3, -23.4, 1):
                union_jack(4.4, 2.4)

    def tamise():
        alea = random.Random(30)
        remplir(
            rect(-1, 61.4, 102, 40),
            degrade(
                0, 61, 0, 94, "#FFB692", "#E27EA2", "#9E56AE", "#4E4AA8", "#222E7E"
            ),
        )
        vagues(62, 95, ("#FFE2C2", "#FF9EAE", "#2E2E7E"), alea, 230)
        for x, l in (
            (33, 5.0),
            (78, 5.0),
            (15.2, 2.6),
            (5, 5.0),
            (93, 5.0),
        ):  # dorures du pont et de la ville
            for _ in range(nombre(26)):
                y = alea.uniform(62, 84)
                px, d = x + alea.gauss(0, l * 0.4), alea.uniform(0.6, 2.6)
                ligne(
                    px - d,
                    y,
                    px + d,
                    y,
                    rgba(
                        alea.choice(("#FFE29A", "#FFC25E", "#FFF6D2")),
                        190 - 6 * (y - 62),
                    ),
                    alea.uniform(0.18, 0.5),
                )
        reflets(55.6, 62, 92, ("#FFF9E2", "#FFFFFF", "#FFE2B2"), alea, 100, 1.5)

    # 1.4 -- Tower Bridge ------------------------------------------------------

    def treillis(x1, y1, x2, y2, h, n, c, ep):
        """Poutre à croisillons entre deux points."""
        for d in (0, h):
            ligne(x1, y1 + d, x2, y2 + d, c, ep * 1.7)
        for k in range(n):
            a, b = k / n, (k + 1) / n
            xa, xb = x1 + (x2 - x1) * a, x1 + (x2 - x1) * b
            ya, yb = y1 + (y2 - y1) * a, y1 + (y2 - y1) * b
            ligne(xa, ya, xb, yb + h, c, ep)
            ligne(xa, ya + h, xb, yb, c, ep)
            ligne(xb, yb, xb, yb + h, c, ep)

    def travee(x1, x2, creux, y2):
        """Travée suspendue : chaîne à croisillons, suspentes et tablier."""
        bleu, clair = "#4E9EDE", "#C2EEFF"
        remplir(
            rect(min(x1, x2), 56.6, abs(x2 - x1), 2.2),
            degrade(0, 56.6, 0, 58.8, "#8ED2F6", "#3E72C2", "#2A3E92"),
        )
        n = 16
        points = []
        for k in range(n + 1):
            t = k / n
            u = (t - creux) / (1 - creux) if t > creux else (creux - t) / creux
            y = 54.6 - (17.6 * u**1.9 if t < creux else (54.6 - y2) * u**1.5)
            points.append((x1 + (x2 - x1) * t, y))
        for px, py in points[1:-1]:
            ligne(px, py + 1.2, px, 56.8, rgba(clair, 220), 0.22)
        haut = [(px, py) for px, py in points]
        bas = [
            (px, py + 0.5 + 1.5 * math.sin(math.pi * k / n))
            for k, (px, py) in enumerate(points)
        ]
        remplir(trace(*haut, *bas[::-1]), rgba("#2E5EB2", 150))
        for (xa, ya), (xb, yb), (xc, yc), (xd, yd) in zip(haut, haut[1:], bas, bas[1:]):
            ligne(xa, ya, xd, yd, clair, 0.18)
            ligne(xb, yb, xc, yc, clair, 0.18)
        for l in (haut, bas):
            trait(trace(*l, ferme=False), bleu, 0.75)
            trait(trace(*l, ferme=False), clair, 0.3)
        for px, py in haut[::2]:
            halo(px, py, 1.3, 1.3, "#FFF2B2", 200)
            ovale(px, py, 0.3, 0.3, "#FFFFF2")
        for k in range(int(abs(x2 - x1) / 1.4)):  # garde-corps
            px = min(x1, x2) + 0.5 + 1.4 * k
            ligne(px, 55.6, px, 56.8, clair, 0.2)
        ligne(x1, 55.6, x2, 55.6, clair, 0.32)
        ligne(x1, 57.7, x2, 57.7, "#FFE29A", 0.3)

    def pile(x):
        """Pile de granit et son avant-bec."""
        alea = random.Random(int(x))
        contour = trace(
            (x - 8.0, 57.4),
            (x + 8.0, 57.4),
            (x + 8.0, 66.0),
            (x + 9.6, 69.0),
            (x, 70.6, x - 9.6, 69.0),
            (x - 8.0, 66.0),
        )
        ovale(x, 69.4, 11, 1.3, rgba("#2A2A72", 150))
        remplir(contour, degrade(x - 9, 0, x + 9, 0, "#FFDEA2", "#D8A28E", "#7E5E92"))
        with decoupe(contour):
            for j in range(5):
                y = 59.6 + 2.0 * j
                ligne(x - 10, y, x + 10, y, rgba("#6E4278", 160), 0.26)
                for k in range(7):
                    px = x - 8.6 + 2.8 * k + 1.4 * (j % 2)
                    ligne(px, y, px, y + 2.0, rgba("#6E4278", 140), 0.22)
            remplir(
                rect(x - 10, 65.4, 20, 6),
                degrade(0, 65, 0, 70, rgba("#3A3A82", 0), rgba("#3A3A82", 210)),
            )
            for _ in range(nombre(24)):
                ligne(
                    x + alea.uniform(-9, 8),
                    alea.uniform(58, 66),
                    x + alea.uniform(-8, 9),
                    alea.uniform(58, 66),
                    rgba("#FFF2D2", 12),
                    0.3,
                )
        remplir(
            rect(x - 8.7, 56.6, 17.4, 1.5),
            degrade(x - 8.7, 0, x + 8.7, 0, "#FFF2C2", "#F2BE8E", "#A2729A"),
        )
        for k in range(6):
            ligne(
                x - 6 + 2.4 * k,
                70.6,
                x - 3.4 + 2.4 * k,
                70.6,
                rgba("#FFF2D2", 200),
                0.3,
            )

    def ogive(x, y, l, h, c):
        """Baie en arc brisé, appuyée en y."""
        remplir(
            trace(
                (x - l / 2, y),
                (x - l / 2, y - h * 0.62),
                (x - l / 2, y - h * 0.86, x, y - h),
                (x + l / 2, y - h * 0.86, x + l / 2, y - h * 0.62),
                (x + l / 2, y),
            ),
            c,
        )

    def tour(x):
        clair, moyen, sombre, lueur = "#FFF0B8", "#F2BC72", "#9E5E6A", "#FFFBE2"
        ardoise = ("#8E9EEA", "#5262B2", "#2E3078")
        with repere(x, 57, 1):
            # Toit, lucarnes et flèche
            toit = trace(
                (-4.4, -31.6),
                (-2.6, -37.6, -1.2, -39.6),
                (1.2, -39.6),
                (2.6, -37.6, 4.4, -31.6),
            )
            remplir(toit, degrade(-4.4, 0, 4.4, 0, *ardoise))
            with decoupe(toit):
                for k in range(9):
                    ligne(
                        -5,
                        -32.4 - 0.9 * k,
                        5,
                        -32.4 - 0.9 * k,
                        rgba("#1E2262", 130),
                        0.2,
                    )
            remplir(rect(-1.5, -40.4, 3.0, 0.9), "#FFD86E")
            for k in range(4):
                ligne(-1.3 + 0.87 * k, -41.2, -1.3 + 0.87 * k, -40.2, "#FFE8A2", 0.22)
            remplir(
                trace((-0.9, -40.4), (0, -45.0), (0.9, -40.4)),
                degrade(-0.9, 0, 0.9, 0, *ardoise),
            )
            ligne(0, -47.2, 0, -44.6, "#FFD86E", 0.3)
            ligne(-0.6, -46.2, 0.6, -46.2, "#FFD86E", 0.26)
            # Corps
            corps = rect(-4.6, -31.6, 9.2, 31.6)
            remplir(corps, degrade(-4.6, 0, 4.6, 0, clair, moyen, "#C8806E"))
            remplir(
                corps,
                degrade(
                    0,
                    -32,
                    0,
                    0,
                    rgba("#6E3E92", 95),
                    rgba("#FFF2B2", 0),
                    rgba("#FFF2B2", 90),
                ),
            )
            with decoupe(corps):
                alea = random.Random(1894 + int(x))
                for _ in range(nombre(46)):
                    px, py = alea.uniform(-4.4, 4.0), alea.uniform(-31, 0)
                    ligne(
                        px,
                        py,
                        px + 0.7,
                        py,
                        rgba(alea.choice(("#FFFFFF", sombre)), 90),
                        0.22,
                    )
            remplir(
                trace((-2.6, -31.0), (0, -36.4), (2.6, -31.0)),
                degrade(-2.6, 0, 2.6, 0, "#FFF6D2", moyen, sombre),
            )
            ogive(0, -31.4, 1.4, 3.2, "#6E3A5E")
            pinacle(0, -36.0, 1.4, 0.5, clair, sombre)
            for y, h, n in ((-24.6, 4.8, 3), (-16.8, 5.2, 3)):
                for k in range(n):
                    px = (k - (n - 1) / 2) * 2.1
                    ogive(px, y, 1.6, h, "#FFF2C2")
                    ogive(
                        px,
                        y,
                        1.15,
                        h - 0.4,
                        degrade(0, y - h, 0, y, "#5E3A7E", "#8E4E7E"),
                    )
                    ligne(px, y - h + 0.6, px, y, "#FFE29A", 0.16)
            ogive(0, -1.0, 6.2, 10.6, "#FFF2C2")
            ogive(
                0,
                -1.0,
                5.2,
                9.8,
                degrade(0, -11, 0, -1, "#6E3E7E", "#A2566E", "#FFB26E"),
            )
            for k in (-1, 0, 1):
                ligne(1.3 * k, -9.0 + 0.8 * abs(k), 1.3 * k, -1.0, "#FFE29A", 0.24)
            ligne(-2.6, -5.0, 2.6, -5.0, "#FFE29A", 0.24)
            for y in (-30.2, -23.2, -15.2, -12.2, -0.9):
                remplir(
                    rect(-4.8, y, 9.6, 0.7),
                    degrade(-4.8, 0, 4.8, 0, "#FFFBE2", "#FFD89A", sombre),
                )
            # Tourelles d'angle
            for s in (-1, 1):
                px = 4.7 * s
                remplir(
                    rect(px - 1.15, -33.0, 2.3, 33.0),
                    degrade(px - 1.15, 0, px + 1.15, 0, lueur, moyen, sombre),
                )
                for y in (-30.2, -23.2, -15.2, -8.0, -0.9):
                    remplir(
                        rect(px - 1.35, y, 2.7, 0.7),
                        degrade(
                            px - 1.35, 0, px + 1.35, 0, "#FFFBE2", "#FFD89A", sombre
                        ),
                    )
                for y in (-27.6, -20.4, -12.6, -5.4):
                    ogive(px, y + 1.4, 0.6, 2.6, "#6E3A5E")
                remplir(rect(px - 1.5, -33.8, 3.0, 0.9), "#FFE8A8")
                remplir(
                    trace((px - 1.2, -33.8), (px, -39.4), (px + 1.2, -33.8)),
                    degrade(px - 1.2, 0, px + 1.2, 0, *ardoise),
                )
                ligne(px, -41.0, px, -39.0, "#FFD86E", 0.26)
                ovale(px, -39.5, 0.3, 0.3, "#FFF2B2")

    def passerelles():
        for y, c in ((27.4, "#9EDCFA"), (30.6, "#6EBAF0")):
            remplir(rect(38.6, y, 34.0, 2.4), rgba("#2E4EA2", 165))
            treillis(38.6, y, 72.6, y, 2.4, 17, c, 0.2)
            ligne(38.6, y, 72.6, y, "#FFFFFF", 0.34)
        for k in range(9):
            px = 40.6 + 3.76 * k
            halo(px, 30.2, 1.4, 1.4, "#FFF2B2", 210)
            ovale(px, 30.2, 0.32, 0.32, "#FFFFF2")

    def bascule(x, angle, sens):
        """Demi-tablier qui se lève autour de sa charnière."""
        with repere(x, 57.2, 1, angle, sens):
            dessous = trace((0, 0.6), (13.8, 0.6), (13.8, 1.3), (6, 2.2, 0, 4.6))
            remplir(dessous, degrade(0, 0, 0, 4.6, "#6EBAF0", "#3E62B2", "#2A3282"))
            for k in range(8):
                ligne(
                    1.4 + 1.6 * k,
                    0.8,
                    0.6 + 1.6 * k,
                    3.6 - 0.34 * k,
                    rgba("#C2EEFF", 200),
                    0.24,
                )
            remplir(
                rect(0, -0.5, 14.0, 1.2), degrade(0, -0.5, 0, 0.7, "#C2BEDA", "#5E5A92")
            )
            for k in range(10):
                ligne(0.6 + 1.45 * k, -1.9, 0.6 + 1.45 * k, -0.4, "#E2F6FF", 0.2)
            ligne(0, -1.9, 13.9, -1.9, "#E2F6FF", 0.34)
            remplir(rect(13.4, -0.8, 0.8, 1.8), "#FFD23E")

    def pont():
        travee(27.4, -4, 0.66, 44)
        travee(83.6, 112, 0.7, 44)
        for x in (33, 78):
            pile(x)
        bascule(39.4, -25, 1)
        bascule(71.8, 9, -1)
        passerelles()
        for x in (33, 78):
            tour(x)

    # 1.5 -- Le bus n° 78 ------------------------------------------------------

    def tete(x, y, r, cheveux, peau="#FFD2AE", coiffe=None):
        """Voyageur stupéfait, bouche ouverte."""
        remplir(
            trace(
                (x - 1.25 * r, y + 2.4 * r),
                (x - 1.2 * r, y + 1.0 * r, x, y + 0.9 * r),
                (x + 1.2 * r, y + 1.0 * r, x + 1.25 * r, y + 2.4 * r),
            ),
            coiffe or "#3E4E9E",
        )
        ovale(x, y - 0.1 * r, 1.0 * r, 1.12 * r, cheveux)
        ovale(x + 0.14 * r, y + 0.14 * r, 0.8 * r, 0.92 * r, peau)
        for d in (-0.22, 0.5):
            ovale(x + d * r, y - 0.06 * r, 0.15 * r, 0.2 * r, "#2A1A2E")
        ovale(x + 0.16 * r, y + 0.6 * r, 0.22 * r, 0.3 * r, "#8E1E32")
        if coiffe:
            remplir(
                trace(
                    (x - 1.2 * r, y - 0.5 * r),
                    (x - 0.9 * r, y - 1.7 * r, x + 0.1 * r, y - 1.6 * r),
                    (x + 1.1 * r, y - 1.5 * r, x + 1.3 * r, y - 0.5 * r),
                ),
                coiffe,
            )

    def roue(x, y, r):
        ovale(x, y, r, r, "#1E1A32")
        ovale(x, y, 0.66 * r, 0.66 * r, "#C21E2E")
        ovale(x, y, 0.36 * r, 0.36 * r, "#FFD23E")
        for k in range(6):
            t = math.radians(60 * k)
            ovale(
                x + 0.5 * r * math.cos(t),
                y + 0.5 * r * math.sin(t),
                0.07 * r,
                0.07 * r,
                "#FFE8C2",
            )

    def bus(x, y, e, angle):
        rouge, clair, sombre, creme = "#EE1E2E", "#FF6E5A", "#A80E2E", "#FFEBC2"
        with repere(x, y, e, angle):
            for k, (yy, l) in enumerate(
                ((-9.0, 7.0), (-6.4, 10.0), (-3.6, 8.0), (-1.2, 5.0))
            ):  # sillage
                remplir(
                    trace(
                        (-9.6, yy - 0.24),
                        (-9.6, yy + 0.24),
                        (-9.6 - l, yy + 1.4 + 0.05 * l),
                    ),
                    rgba("#FFFFFF", 235 - 30 * k),
                )
            remplir(
                trace((9.0, -2.4), (25, -4.4), (25, 2.4), (9.0, -1.6)),
                degrade(9, 0, 24, 0, rgba("#FFF6B2", 190), rgba("#FFF6B2", 0)),
            )
            caisse = trace(
                (-9.0, -1.0),
                (-9.3, -5.2),
                (-9.1, -8.4),
                (-8.9, -10.3, -7.2, -10.4),
                (5.6, -10.4),
                (7.6, -10.3, 7.9, -8.6),
                (8.1, -5.4),
                (8.1, -3.9),
                (9.2, -3.7),
                (9.3, -1.0),
            )
            remplir(
                caisse, degrade(0, -10.4, 0, -1, clair, rouge, rouge, "#C8142E", sombre)
            )
            with decoupe(caisse):
                remplir(
                    rect(-10, -10.5, 20, 0.7),
                    degrade(0, -10.5, 0, -9.8, "#FFFFFF", "#D8C2D2"),
                )
                remplir(rect(-10, -5.9, 18.1, 0.42), creme)
                remplir(rect(-10, -4.75, 18.1, 0.34), creme)
                remplir(rect(-10, -1.5, 20, 0.6), "#7E0E2A")
            # Étage
            passagers = (
                ("#5E2E1E", "#FFD2AE", "#2E6E4E"),
                ("#E8E2EE", "#FFD8BE", "#8E3E9E"),
                ("#2A1A2E", "#A8683E", None),
                ("#C8641E", "#FFDCC2", "#1E3E8E"),
                ("#2A1A2E", "#F2BE96", None),
            )
            for k, (c, peau, coiffe) in enumerate(passagers):
                px = -8.3 + 3.06 * k
                vitre = QPainterPath()
                vitre.addRoundedRect(QRectF(px, -9.3, 2.7, 2.9), 0.4, 0.4)
                remplir(vitre, degrade(0, -9.3, 0, -6.4, "#FFF6C2", "#FFD26E"))
                with decoupe(vitre):
                    tete(px + 1.35, -7.7, 0.86, c, peau, coiffe)
                trait(vitre, "#FFF2D8", 0.22)
            remplir(
                trace((6.9, -9.1), (7.35, -8.9), (7.55, -6.5), (6.9, -6.5)), "#FFEBA8"
            )
            # Rez-de-chaussée
            for k, (c, peau, coiffe) in enumerate(
                (
                    ("#E2A23E", "#FFDCC2", None),
                    ("#3A2A2E", "#FFD2AE", "#5E5A6E"),
                    ("#8E3E1E", "#FFD8BE", "#C22E5E"),
                    ("#2A1A2E", "#8E5636", None),
                )
            ):
                px = -8.3 + 3.06 * k
                vitre = QPainterPath()
                vitre.addRoundedRect(QRectF(px, -4.2, 2.7, 2.0), 0.3, 0.3)
                remplir(vitre, degrade(0, -4.2, 0, -2.2, "#FFF6C2", "#FFD26E"))
                with decoupe(vitre):
                    tete(px + 1.35, -3.0, 0.78, c, peau, coiffe)
                trait(vitre, "#FFF2D8", 0.2)
            # Cabine et chauffeur
            cabine = trace((4.4, -4.3), (7.7, -4.3), (7.8, -2.5), (4.4, -2.5))
            remplir(cabine, degrade(0, -4.3, 0, -2.4, "#FFF6C2", "#FFD26E"))
            with decoupe(cabine):
                tete(5.7, -3.2, 0.74, "#6E4A2E", "#FFD2AE", "#1E2E6E")
                ligne(6.7, -2.4, 7.4, -3.3, "#2A1A2E", 0.24)
            trait(cabine, "#FFF2D8", 0.22)
            remplir(
                rect(8.05, -3.5, 1.05, 2.5),
                degrade(8, 0, 9.2, 0, "#C2C8DA", "#FFFFFF", "#7E86A8"),
            )
            for k in range(4):
                ligne(8.25 + 0.22 * k, -3.2, 8.25 + 0.22 * k, -1.3, "#3A3E5E", 0.08)
            ovale(9.2, -2.0, 0.55, 0.55, "#FFFBD8")
            halo(9.4, -2.0, 1.9, 1.9, "#FFF6B2", 230)
            # Bandeau : numéro et destination
            trace_mot("LONDON", -7.2, -5.42, 0.62, "#FFFFFF", 0.14, 1.5)
            remplir(rect(3.6, -5.75, 2.6, 1.3), "#1A1630")
            for i, chiffre in enumerate(
                (
                    ((0, 0), (1, 0), (0.35, 1)),
                    (
                        (0.5, 0.46),
                        (0.1, 0.24),
                        (0.5, 0),
                        (0.9, 0.24),
                        (0.5, 0.46),
                        (0.0, 0.76),
                        (0.5, 1),
                        (1.0, 0.76),
                        (0.5, 0.46),
                    ),
                )
            ):
                trait(
                    trace(
                        *[
                            (4.15 + 0.92 * i + 0.56 * a, -5.52 + 0.84 * b)
                            for a, b in chiffre
                        ],
                        ferme=False
                    ),
                    "#FFFFFF",
                    0.2,
                )
            for px in (-5.4, 5.7):
                remplir(
                    trace(
                        (px - 1.75, -0.9),
                        (px - 1.7, -2.5, px, -2.5),
                        (px + 1.7, -2.5, px + 1.75, -0.9),
                    ),
                    "#5E0A22",
                )
                roue(px, -0.7, 1.35)
            courbe(-8.6, -9.4, -7.8, -10.1, -6, -10.05, "#FFFFFF", 0.3)

    LETTRES = {
        "D": ((0, 0), (0.6, 0), (1, 0.3), (1, 0.7), (0.6, 1), (0, 1), (0, 0)),
        "L": ((0, 0), (0, 1), (0.9, 1)),
        "N": ((0, 1), (0, 0), (1, 1), (1, 0)),
        "O": (
            (0.25, 0),
            (0.75, 0),
            (1, 0.25),
            (1, 0.75),
            (0.75, 1),
            (0.25, 1),
            (0, 0.75),
            (0, 0.25),
            (0.25, 0),
        ),
    }

    def trace_mot(mot, x, y, h, c, ep, pas):
        for k, lettre in enumerate(mot):
            trait(
                trace(
                    *[
                        (x + h * (pas * k + 0.8 * a), y + h * b)
                        for a, b in LETTRES[lettre]
                    ],
                    ferme=False
                ),
                c,
                ep,
            )

    # 1.6 -- Barge de la Tamise ------------------------------------------------

    def barge(x, y, e):
        """Voilier traditionnel à voiles rousses, la cause de l'ouverture du pont."""
        roux = ("#FF9A5A", "#D8502E", "#8E2A32")
        with repere(x, y, e):
            halo(0, 0.7, 14, 1.6, "#1E1E62", 230)
            for k in range(7):  # reflet des voiles
                d = 6.0 - 0.6 * k
                ligne(
                    -1.4 - d,
                    2.0 + 0.85 * k,
                    -1.4 + d,
                    2.0 + 0.85 * k,
                    rgba("#E8623E", 190 - 22 * k),
                    0.5,
                )
            ligne(3, -20.6, 3, -2, "#5E3438", 0.55)
            ligne(-8.8, -10.6, -8.8, -2, "#5E3438", 0.4)
            ligne(9.0, -2.6, 13.0, -4.0, "#5E3438", 0.4)
            voile = trace(
                (2.7, -3.2),
                (2.7, -13.4),
                (-2.4, -15.2, -6.6, -15.8),
                (-5.4, -9.4, -7.2, -3.6),
                (-2.2, -2.2, 2.7, -3.2),
            )
            remplir(voile, degrade(-7, 0, 3, 0, *roux))
            with decoupe(voile):
                for k in range(3):
                    courbe(
                        -7.4,
                        -6.6 - 3.0 * k,
                        -2,
                        -5.0 - 3.0 * k,
                        3,
                        -5.8 - 2.6 * k,
                        rgba("#7E1E2E", 130),
                        0.24,
                    )
            ligne(2.8, -3.0, -6.6, -15.8, "#4E2A32", 0.34)
            remplir(
                trace(
                    (2.7, -14.0),
                    (2.8, -20.2),
                    (-1.0, -18.4, -6.0, -16.4),
                    (-2.0, -15.6, 2.7, -14.0),
                ),
                degrade(-6, 0, 3, 0, "#FFB26E", "#E2622E", "#A2323A"),
            )
            remplir(
                trace(
                    (3.5, -14.6),
                    (7.6, -9.4, 12.4, -4.0),
                    (7.2, -2.8, 3.6, -3.4),
                    (4.8, -9, 3.5, -14.6),
                ),
                degrade(3, 0, 12, 0, "#FFB26E", "#D8502E", "#A2323A"),
            )
            remplir(
                trace(
                    (-9.0, -3.0),
                    (-9.0, -10.2),
                    (-11.0, -9.6, -12.4, -9.8),
                    (-12.0, -6, -12.6, -3.2),
                ),
                degrade(-12, 0, -9, 0, *roux),
            )
            coque = trace(
                (-12.4, -2.8),
                (-4, -1.9, 9.6, -3.2),
                (10.2, -1.2, 9.0, 0.9),
                (-11.4, 0.9),
                (-12.6, -0.6, -12.4, -2.8),
            )
            remplir(coque, degrade(0, -3, 0, 1, "#4E4A8E", "#2A2658", "#1A1638"))
            trait(
                trace((-12.4, -2.7), (-4, -1.8, 9.6, -3.1), ferme=False),
                "#FFE2A2",
                0.44,
            )
            remplir(
                trace((-3.4, -2.2), (1.4, -2.3), (0.4, 0.7), (-2.8, 0.7)), "#C8462E"
            )
            remplir(rect(-7.4, -4.0, 3.0, 1.9), "#8E4E3E")
            remplir(rect(-6.6, -3.6, 0.7, 0.8), "#FFE28E")
            remplir(rect(-5.5, -3.6, 0.7, 0.8), "#FFE28E")
            halo(9.0, -4.4, 2.0, 2.0, "#FFE28E", 235)
            ovale(9.0, -4.2, 0.42, 0.52, "#FFFBD2")
            for k in range(5):
                courbe(
                    -13 + 5.4 * k,
                    1.3,
                    -11 + 5.4 * k,
                    0.5,
                    -9.4 + 5.4 * k,
                    1.3,
                    "#FFEEF2",
                    0.32,
                )

    # 1.7 -- Berge et rempart --------------------------------------------------

    def berge():
        alea = random.Random(1066)
        contour = trace(
            (26, 100),
            (30, 92.6),
            (40, 88.0, 54, 87.4),
            (72, 86.6, 84, 84.4),
            (93, 82.8, 102, 83.4),
            (102, 100),
        )
        remplir(contour, degrade(0, 83, 0, 95, "#6EAE72", "#3E7E6E", "#26506E"))
        with decoupe(contour):
            remplir(
                trace(
                    (26, 100), (40, 91.6, 60, 90.4), (84, 88.6, 102, 89.6), (102, 100)
                ),
                rgba("#1E4E6E", 90),
            )
            halo(77, 89, 15, 5.4, "#FFD26E", 170)
            herbes(
                420,
                (34, 86, 102, 95),
                1.7,
                ("#8ED27E", "#5EB272", "#3E8E6A", "#2E6E62"),
                alea,
            )
        trait(
            trace(
                (30, 92.6),
                (40, 88.0, 54, 87.4),
                (72, 86.6, 84, 84.4),
                (93, 82.8, 102, 83.4),
                ferme=False,
            ),
            rgba("#FFE2C2", 170),
            0.34,
        )

    def rempart():
        alea = random.Random(6)
        contour = trace((-2, 100), (-2, 82.4), (35.4, 82.4), (35.4, 88.6), (37.0, 100))
        remplir(contour, degrade(0, 0, 37, 0, "#6E5A92", "#9E7EA2", "#E2B2A2"))
        moellons(
            contour,
            (-2, 82.6, 38, 94),
            3.6,
            1.9,
            ("#A282A8", "#C29EAE", "#8A6E9E", "#D8B2AA"),
            "#4E3A72",
            9,
        )
        for k in range(5):
            px = -3 + 7.8 * k
            remplir(
                rect(px, 81.0, 7.5, 2.0),
                degrade(px, 0, px + 7.5, 0, "#F2D2BE", "#D2AAB2", "#9E7EA2"),
            )
            ligne(px, 81.0, px + 7.5, 81.0, "#FFF2D8", 0.3)
        remplir(
            rect(-2, 82.9, 37.4, 1.0),
            degrade(0, 82.9, 0, 83.9, rgba("#2E1E52", 150), rgba("#2E1E52", 0)),
        )
        for _ in range(nombre(12)):
            ovale(
                alea.uniform(-1, 34),
                alea.uniform(84, 90),
                alea.uniform(0.5, 1.4),
                0.36,
                rgba("#6EA26E", 150),
            )

    def tasse(x, y, e):
        """L'heure du thé n'attend pas."""
        with repere(x, y, e):
            halo(0, 0.1, 4.4, 0.6, "#2E1E52", 200)
            ovale(0, -0.4, 3.6, 0.66, "#B2BEE2")
            ovale(0, -0.6, 3.6, 0.6, "#FFFFFF")
            trait(
                trace(
                    (1.9, -3.3),
                    (4.1, -3.7, 3.7, -2.2),
                    (3.2, -1.3, 1.6, -1.3),
                    ferme=False,
                ),
                "#F2F4FF",
                0.5,
            )
            bol = trace(
                (-2.4, -4.0),
                (2.4, -4.0),
                (2.3, -1.4, 0.9, -0.7),
                (-0.9, -0.7),
                (-2.3, -1.4, -2.4, -4.0),
            )
            remplir(bol, degrade(-2.4, 0, 2.4, 0, "#FFFFFF", "#F6F8FF", "#B2BEE2"))
            with decoupe(bol):
                corolle(-0.2, -2.3, 1.0, 5, 0, "#E2284E", "#FFD23E", 0.6)
                for s in (-1, 1):
                    feuille(
                        -0.2 + 1.0 * s,
                        -2.2,
                        0 if s > 0 else 180,
                        1.1,
                        0.5,
                        "#3E8E5E",
                        "#2A6E4E",
                    )
            ovale(0, -4.0, 2.4, 0.5, "#FFD86E")
            ovale(0, -4.0, 2.1, 0.38, "#A8522E")
            for s, h in ((-0.8, 4.4), (0.5, 5.4)):
                trait(
                    trace(
                        (s, -4.4),
                        (s - 1.0, -4.4 - 0.3 * h, s, -4.4 - 0.55 * h),
                        (s + 0.9, -4.4 - 0.8 * h, s, -4.4 - h),
                        ferme=False,
                    ),
                    rgba("#FFFFFF", 150),
                    0.44,
                )

    # 1.8 -- Corbeau de la Tour ------------------------------------------------

    def petit_corbeau(x, y, e, sens):
        """Un de ses compagnons, perché."""
        with repere(x, y, e, 0, sens):
            for d in (-0.2, 0.4):
                ligne(d, 0, d, -0.9, "#1A1638", 0.2)
            remplir(
                trace(
                    (-3.0, 0.0),
                    (-1.2, -2.6, 0.9, -3.6),
                    (1.2, -4.8, 2.2, -4.6),
                    (2.8, -4.6, 3.9, -3.9),
                    (2.8, -3.7, 2.4, -3.4),
                    (2.2, -1.2, 0.2, -0.8),
                    (-1.2, -0.7, -3.0, 0.0),
                ),
                "#1A1638",
            )

    def corbeau_en_vol(x, y, e, sens):
        with repere(x, y, e, -10, sens):
            remplir(
                trace(
                    (-2.6, 0.5),
                    (-1.0, -0.5, 1.2, -0.5),
                    (2.0, -0.9, 3.4, -0.1),
                    (2.0, 0.4, 0.6, 0.6),
                    (-1.0, 0.7, -2.6, 0.5),
                ),
                "#1A1638",
            )
            remplir(
                trace(
                    (-0.7, 0),
                    (-0.9, -2.8, -2.6, -4.2),
                    (-1.4, -4.0),
                    (-0.9, -4.5),
                    (0.0, -3.9),
                    (0.9, -2.2, 0.9, 0),
                ),
                "#241E4E",
            )
            remplir(
                trace(
                    (-0.6, 0.3),
                    (-1.8, 1.8, -3.4, 2.2),
                    (-2.4, 2.6),
                    (-2.0, 3.1),
                    (-0.6, 2.4),
                    (0.6, 1.4, 0.8, 0.3),
                ),
                "#1A1638",
            )

    def corbeau(x, y, e):
        noir, nuit, bleu, mauve = "#100E22", "#1E1C42", "#4E62C8", "#8E6EDA"
        with repere(x, y, e):
            halo(-3, 0.3, 14, 1.4, "#1E1242", 230)
            # Pattes baguées
            for px, c in ((-1.0, "#17142E"), (3.0, "#2A264E")):
                ligne(px, -4.6, px + 0.6, -0.6, c, 0.95)
                for a, l in ((0.0, 3.0), (0.62, 2.4), (-0.6, 2.2), (math.pi, 1.9)):
                    ligne(
                        px + 0.6,
                        -0.6,
                        px + 0.6 + l * math.cos(a),
                        -0.1 + 0.5 * math.sin(a),
                        c,
                        0.6,
                    )
            ligne(3.12, -2.9, 3.3, -1.9, "#FF4E3E", 1.2)
            # Silhouette d'un seul tenant
            corps = trace(
                (11.0, -21.6),
                (9.6, -24.2, 6.6, -23.4),
                (3.8, -22.4, 2.0, -19.4),
                (-1.6, -15.2, -6.0, -12.0),
                (-11.4, -8.4, -14.0, -4.6),
                (-19.4, -0.2),
                (-18.6, 1.0),
                (-17.6, 0.9),
                (-16.8, 2.0),
                (-15.4, 1.6),
                (-10.4, -2.4, -7.0, -3.4),
                (-3.4, -2.4, -2.4, -4.2),
                (0.8, -2.2, 3.8, -4.4),
                (7.8, -6.6, 8.8, -10.6),
                (9.6, -13.6, 11.4, -15.4),
                (12.6, -17.0, 12.4, -19.2),
            )
            remplir(corps, degrade(-12, -14, 10, -4, "#4A4496", nuit, noir, "#1E1A3E"))
            with decoupe(corps):
                halo(3.4, -19.4, 6, 6, bleu, 190)
                halo(8.4, -9.0, 4.6, 6.6, mauve, 120)
            # Aile repliée, rémiges en éventail
            for k in range(6):
                t = k / 5
                xa, ya = -1.0 - 2.0 * t, -10.6 + 3.0 * t
                xb, yb = -17.0 + 5.4 * t, -1.6 - 0.9 * t
                remplir(
                    trace(
                        (xa, ya - 1.6),
                        (0.5 * (xa + xb) - 0.6, 0.5 * (ya + yb) - 2.4, xb, yb),
                        (0.5 * (xa + xb) + 1.0, 0.5 * (ya + yb) + 1.3, xa, ya + 1.0),
                    ),
                    degrade(
                        xb,
                        yb,
                        xa,
                        ya,
                        "#2A2866",
                        mix("#1A1838", bleu, 0.16 + 0.1 * (k % 2)),
                    ),
                )
                courbe(
                    xa,
                    ya - 0.3,
                    0.5 * (xa + xb),
                    0.5 * (ya + yb) - 0.5,
                    xb,
                    yb,
                    rgba("#8EA2FF", 150),
                    0.18,
                )
            aile = trace(
                (4.0, -16.6),
                (6.4, -12.4, 3.0, -8.8),
                (-1.0, -5.6, -6.0, -6.2),
                (-9.6, -6.4, -11.4, -5.2),
                (-7.4, -11.4, -1.0, -15.0),
                (1.6, -16.6, 4.0, -16.6),
            )
            remplir(
                aile,
                degrade(-10, -14, 5, -6, "#7E9EFF", "#4E52B8", "#26225A", "#17142E"),
            )
            with decoupe(aile):
                for j in range(5):  # couvertures en écailles
                    for k in range(9):
                        px, py = 4.6 - 1.7 * k + 0.85 * (
                            j % 2
                        ), -14.4 + 1.75 * j + 0.62 * k * (0.9 - 0.12 * j)
                        trait(
                            trace(
                                (px + 0.9, py - 0.7),
                                (px + 0.3, py + 0.9, px - 0.9, py + 0.7),
                                ferme=False,
                            ),
                            rgba("#A8B6FF" if (j + k) % 3 else "#C2A2FF", 175),
                            0.24,
                        )
            # Barbe et nuque hirsutes
            alea = random.Random(13)
            for _ in range(nombre(60)):
                t, u = alea.random(), alea.random()
                px, py = 5.2 + 5.6 * u - 1.6 * t, -20.4 + 9.6 * t + 1.6 * u
                courbe(
                    px,
                    py,
                    px - 0.3,
                    py + 1.0,
                    px - 0.9 - 0.4 * t,
                    py + 1.9,
                    rgba(alea.choice((bleu, mauve, "#A2B2FF", noir)), 165),
                    0.26,
                )
            for k in range(6):
                px, py = 11.6 - 0.62 * k, -16.2 + 1.5 * k
                remplir(
                    trace(
                        (px + 0.5, py - 1.0),
                        (px + 0.5, py + 0.8, px - 0.7, py + 1.8),
                        (px - 1.4, py),
                    ),
                    "#17142E",
                )
            # Liseré de lune
            trait(
                trace((8.7, -9.4), (7.6, -6.6, 4.4, -4.8), ferme=False),
                rgba("#FFD8A2", 200),
                0.3,
            )
            trait(
                trace(
                    (10.8, -22.2),
                    (9.2, -24.0, 6.6, -23.3),
                    (4.0, -22.4, 2.2, -19.6),
                    ferme=False,
                ),
                rgba("#D8D2FF", 210),
                0.32,
            )
            # Bec ouvert
            remplir(
                trace((10.8, -20.8), (15.4, -21.9), (14.8, -19.0), (11.4, -17.4)),
                "#D2486A",
            )
            remplir(
                trace(
                    (11.4, -18.4),
                    (14.4, -18.8, 16.6, -20.3),
                    (14.9, -17.5, 11.4, -16.8),
                ),
                degrade(11, -19, 14, -16, "#7E7AB2", "#26224E"),
            )
            remplir(
                trace(
                    (10.2, -22.3),
                    (14.0, -24.7, 17.4, -23.4),
                    (18.3, -22.9, 18.5, -21.7),
                    (16.8, -22.2, 15.2, -21.6),
                    (13.2, -20.9, 11.4, -19.8),
                ),
                degrade(12, -24.6, 14, -20, "#B2B0E2", "#5E5A92", "#26224E"),
            )
            remplir(
                trace(
                    (9.6, -22.3), (12.0, -23.5, 13.4, -23.1), (12.2, -22.1, 10.6, -20.8)
                ),
                "#26224E",
            )
            # Œil vif
            ovale(8.7, -20.7, 1.3, 1.24, "#8EA2F2")
            ovale(8.75, -20.7, 1.06, 1.04, "#A2623E")
            ovale(8.8, -20.7, 0.84, 0.84, "#120E20")
            ovale(9.1, -21.05, 0.32, 0.32, "#FFFFFF")

    # 1.9 -- Beefeater et corgi ------------------------------------------------

    def lanterne(x, y, e):
        laiton = degrade(-1.6, 0, 1.6, 0, "#FFF2A2", "#E8A83E", "#8E4E2E")
        with repere(x, y, e):
            halo(0, 3.6, 9, 9, "#FFC24E", 215)
            courbe(-1.1, 1.0, 0, -1.4, 1.1, 1.0, "#FFD86E", 0.3)
            remplir(trace((-1.7, 1.9), (0, 0.2), (1.7, 1.9)), laiton)
            remplir(
                rect(-1.4, 1.9, 2.8, 3.6),
                degrade(-1.4, 0, 1.4, 0, "#FFF6B2", "#FFFFF0", "#FFE28E"),
            )
            remplir(trace((0, 2.6), (0.8, 3.7, 0, 4.6), (-0.8, 3.7, 0, 2.6)), "#FF9A2E")
            for px in (-1.4, 0, 1.4):
                ligne(px, 1.9, px, 5.5, "#B2722E", 0.26)
            remplir(rect(-1.8, 5.4, 3.6, 0.8), laiton)

    def beefeater(x, y, e):
        rouge, clair, sombre, or_, marine = (
            "#E2182E",
            "#FF5A4A",
            "#9E0E2E",
            "#FFCB4E",
            "#1E2258",
        )
        peau, ombre = "#FFD2AE", "#D8926E"
        with repere(x, y, e):
            halo(1, 0.3, 9, 1.2, "#1A1242", 230)
            # Bas rouges et souliers à cocarde
            for s in (-1, 1):
                remplir(
                    trace(
                        (0.4 * s, -10.6),
                        (4.0 * s, -10.6),
                        (4.2 * s, -6, 3.2 * s, -1.2),
                        (1.1 * s, -1.2),
                        (0.5 * s, -6, 0.4 * s, -10.6),
                    ),
                    degrade(-4, 0, 4, 0, clair, rouge, sombre),
                )
                remplir(
                    trace(
                        (0.8 * s, -1.5),
                        (3.4 * s, -1.5),
                        (5.2 * s, -0.8, 5.0 * s, 0.2),
                        (0.7 * s, 0.2),
                    ),
                    "#1A1630",
                )
                for px, py, r in ((2.5 * s, -1.0, 0.85), (3.0 * s, -8.6, 0.95)):
                    corolle(px, py, r, 6, 0, "#FFFFFF", "#E2182E", 0.4)
                    ovale(px, py, 0.32 * r, 0.32 * r, "#2E4EC2")
            # Basque de la tunique
            basque = trace(
                (-4.2, -17.4),
                (4.2, -17.4),
                (5.2, -13.4, 6.4, -9.6),
                (3.4, -8.6, 0, -8.6),
                (-3.4, -8.6, -6.4, -9.6),
                (-5.2, -13.4, -4.2, -17.4),
            )
            remplir(basque, degrade(-6, 0, 6, 0, "#FF7A4E", rouge, "#C2122E", sombre))
            with decoupe(basque):
                for k in range(-3, 4):
                    ligne(0.75 * k, -17.4, 1.55 * k, -8.6, rgba(sombre, 170), 0.3)
                for yy in (-10.4, -13.4):
                    courbe(-6.6, yy - 0.8, 0, yy + 1.1, 6.6, yy - 0.8, marine, 1.15)
                    courbe(-6.6, yy - 0.8, 0, yy + 1.1, 6.6, yy - 0.8, or_, 0.62)
            # Buste
            buste = trace(
                (-4.2, -17.0),
                (-4.7, -21, -4.9, -24.4),
                (-3.4, -26.8, 0, -26.8),
                (3.4, -26.8, 4.9, -24.4),
                (4.7, -21, 4.2, -17.0),
            )
            remplir(buste, degrade(-5, 0, 5, 0, "#FF7A4E", rouge, "#C2122E", sombre))
            with decoupe(buste):
                for s in (-1, 1):
                    ligne(3.4 * s, -27, 3.1 * s, -17, marine, 0.9)
                    ligne(3.4 * s, -27, 3.1 * s, -17, or_, 0.46)
            with repere(0, -21.0, 1):  # couronne, rose, chardon et trèfle
                remplir(
                    trace(
                        (-1.7, -1.3),
                        (-2.0, -3.0),
                        (-0.9, -2.2),
                        (0, -3.5),
                        (0.9, -2.2),
                        (2.0, -3.0),
                        (1.7, -1.3),
                    ),
                    or_,
                )
                ligne(-1.7, -1.2, 1.7, -1.2, "#FFF2B2", 0.4)
                corolle(0, 0.7, 1.15, 5, 0, "#FFFFFF", "#FFB2BE", 0.62)
                ovale(0, 0.7, 0.36, 0.36, or_)
                for s in (-1, 1):
                    feuille(
                        0.9 * s,
                        1.4,
                        30 if s > 0 else 150,
                        1.7,
                        0.7,
                        "#6EC27E",
                        "#2E7E4E",
                    )
            remplir(rect(-4.4, -17.7, 8.8, 1.1), marine)
            remplir(rect(-1.0, -17.9, 2.0, 1.5), or_)
            remplir(rect(-0.5, -17.5, 1.0, 0.7), marine)
            # Trousseau de clés
            anneau = QPainterPath()
            anneau.addEllipse(QPointF(7.6, -13.6), 1.5, 1.5)
            trait(anneau, "#FFD86E", 0.42)
            for a, l in ((68, 4.2), (92, 4.8), (116, 4.0)):
                with repere(
                    7.6 + 1.5 * math.cos(math.radians(a)),
                    -13.6 + 1.5 * math.sin(math.radians(a)),
                    1,
                    a,
                ):
                    ligne(0, 0, l, 0, "#FFE8A2", 0.42)
                    ligne(l - 0.3, 0, l - 0.3, 0.9, "#FFE8A2", 0.4)
                    ligne(l - 1.1, 0, l - 1.1, 0.7, "#FFE8A2", 0.4)
            # Bras à crevés dorés
            lanterne(-11.8, -22.4, 1.0)
            for axe in (
                [(-3.9, -24.4), (-6.8, -20.6), (-10.4, -23.0)],
                [(3.9, -24.4), (7.0, -20.4), (7.4, -15.8)],
            ):
                ligne_bras = lisser(axe, 10)
                manche = ruban(ligne_bras, (1.75, 1.75, 1.2))
                manche.addEllipse(QPointF(*axe[0]), 1.8, 1.8)
                manche.setFillRule(Qt.FillRule.WindingFill)
                remplir(manche, degrade(0, -26, 0, -17, clair, rouge, "#B2102E"))
                with decoupe(manche):
                    for k in (5, 10, 15):
                        (xa, ya), (xb, yb) = ligne_bras[k - 1], ligne_bras[k + 1]
                        d = math.hypot(xb - xa, yb - ya)
                        nx, ny = 2.2 * (yb - ya) / d, -2.2 * (xb - xa) / d
                        for c, ep in ((marine, 1.0), (or_, 0.56)):
                            ligne(
                                ligne_bras[k][0] - nx,
                                ligne_bras[k][1] - ny,
                                ligne_bras[k][0] + nx,
                                ligne_bras[k][1] + ny,
                                c,
                                ep,
                            )
            ovale(-10.5, -23.0, 0.8, 1.35, "#FFFFFF")
            ovale(7.4, -15.6, 1.5, 0.8, "#FFFFFF")
            ovale(-11.7, -23.3, 1.2, 1.15, peau)
            ovale(7.5, -14.6, 1.2, 1.2, peau)
            for k in range(3):
                ligne(-12.4 + 0.6 * k, -23.0, -12.3 + 0.6 * k, -22.4, ombre, 0.2)
                ligne(6.9 + 0.55 * k, -14.4, 6.9 + 0.55 * k, -13.8, ombre, 0.2)
            # Fraise
            for c, dy in (("#AEB8DE", 0.3), ("#FFFFFF", 0)):
                for k in range(24):
                    t = math.tau * k / 24
                    ovale(
                        4.1 * math.cos(t), -26.5 + dy + 1.35 * math.sin(t), 0.6, 0.5, c
                    )
                ovale(0, -26.5 + dy, 4.2, 1.5, c)
            for k in range(24):
                t = math.tau * (k + 0.5) / 24
                ligne(
                    2.0 * math.cos(t),
                    -26.5 + 0.6 * math.sin(t),
                    4.3 * math.cos(t),
                    -26.5 + 1.5 * math.sin(t),
                    "#AEB8DE",
                    0.2,
                )
            # Visage à barbe blanche, levé vers le bus
            visage = trace(
                (-2.7, -32.4),
                (2.7, -32.4),
                (3.0, -29.6, 2.4, -28.0),
                (1.4, -26.2, 0, -26.2),
                (-1.4, -26.2, -2.4, -28.0),
                (-3.0, -29.6, -2.7, -32.4),
            )
            for s in (-1, 1):
                ovale(2.75 * s, -30.0, 0.55, 0.75, peau if s < 0 else ombre)
            remplir(visage, degrade(-3, 0, 3, 0, "#FFE2C2", peau, ombre))
            remplir(
                trace(
                    (-2.9, -30.0),
                    (-2.2, -28.8, -1.2, -29.1),
                    (0, -29.6, 1.2, -29.1),
                    (2.2, -28.8, 2.9, -30.0),
                    (3.4, -27.0, 1.6, -25.6),
                    (0, -24.4, -1.6, -25.6),
                    (-3.4, -27.0, -2.9, -30.0),
                ),
                degrade(0, -30, 0, -25, "#FFFFFF", "#DCE0F2"),
            )
            for s in (-1, 1):
                courbe(0.9 * s, -25.4, 1.7 * s, -26.2, 2.2 * s, -27.4, "#B2BADA", 0.22)
                remplir(
                    trace(
                        (0, -28.9),
                        (1.2 * s, -29.6, 2.3 * s, -28.4),
                        (1.2 * s, -28.3, 0, -28.4),
                    ),
                    "#FFFFFF",
                )
                ovale(1.05 * s, -30.7, 0.62, 0.7, "#FFFFFF")
                ovale(1.05 * s - 0.2, -30.95, 0.36, 0.4, "#2A3A6E")
                courbe(0.5 * s, -31.9, 1.1 * s, -32.4, 1.8 * s, -31.9, "#FFFFFF", 0.4)
                ovale(1.9 * s, -29.5, 0.55, 0.4, rgba("#FF6E6E", 130))
            ovale(0, -29.6, 0.6, 0.5, "#F2A27E")
            ovale(0, -27.6, 0.72, 0.86, "#7E1A2E")
            ovale(0, -27.2, 0.46, 0.34, "#F2788A")
            # Chapeau Tudor à rubans
            remplir(
                trace(
                    (-3.3, -32.4),
                    (-4.1, -36.0, -2.4, -36.6),
                    (0, -37.2, 2.4, -36.6),
                    (4.1, -36.0, 3.3, -32.4),
                ),
                degrade(-4, 0, 4, 0, "#5E5A92", "#26224A", "#120E22"),
            )
            ovale(0, -32.5, 5.0, 0.95, "#17132E")
            courbe(-4.8, -32.6, 0, -33.6, 4.8, -32.6, "#5E5A92", 0.26)
            for k in range(7):
                c = ("#E2182E", "#FFFFFF", "#2E62D8")[k % 3]
                px = -3.3 + 1.1 * k
                for d in (-0.3, 0.3):
                    ovale(
                        px + d, -33.5 - 0.25 * math.sin(math.pi * k / 6), 0.42, 0.6, c
                    )

    def corgi(x, y, e):
        roux, clair, sombre, blanc = "#F2923E", "#FFC27A", "#B2562E", "#FFF8EE"
        with repere(x, y, e):
            halo(0, 0.3, 8, 1.1, "#1A1242", 220)
            for s in (-1, 1):  # cuisses
                ovale(
                    4.0 * s, -2.7, 2.5, 2.9, degrade(-6, 0, 6, 0, clair, roux, sombre)
                )
                ovale(4.5 * s, -0.4, 1.9, 0.75, blanc)
            corps = trace(
                (-3.6, -10), (-5.0, -5, -3.6, -0.2), (3.6, -0.2), (5.0, -5, 3.6, -10)
            )
            remplir(corps, degrade(-4.5, 0, 4.5, 0, clair, roux, sombre))
            remplir(
                trace(
                    (-2.4, -10),
                    (-3.4, -5.4, -1.8, -1.0),
                    (0, -0.4, 1.8, -1.0),
                    (3.4, -5.4, 2.4, -10),
                ),
                degrade(-3, 0, 3, 0, "#FFFFFF", blanc, "#E2D2DA"),
            )
            for s in (-1, 1):  # pattes avant
                remplir(
                    trace(
                        (0.4 * s, -4.4),
                        (2.5 * s, -4.8),
                        (2.6 * s, -1.2),
                        (3.0 * s, -0.2, 2.4 * s, 0.2),
                        (0.4 * s, 0.2),
                    ),
                    degrade(-2.8, 0, 2.8, 0, "#FFFFFF", blanc, "#DCCAD6"),
                )
                for d in (1.0, 1.7):
                    ligne(d * s, -0.6, d * s, 0.1, "#B29EB2", 0.2)
            for k in range(5):  # jabot
                px = -1.8 + 0.9 * k
                courbe(
                    px, -8.0 + 0.4 * (k % 2), px + 0.2, -7.0, px, -6.0, "#DCCAD6", 0.24
                )
            # Tête : oreilles, crâne et masque d'un seul tenant
            tete_ = trace(
                (0, -17.4),
                (1.5, -17.6, 2.4, -16.8),
                (3.6, -20.4, 5.9, -22.4),
                (6.9, -18.6, 5.2, -14.4),
                (5.8, -11.4, 3.0, -9.6),
                (1.4, -8.4, 0, -8.4),
                (-1.4, -8.4, -3.0, -9.6),
                (-5.8, -11.4, -5.2, -14.4),
                (-6.9, -18.6, -5.9, -22.4),
                (-3.6, -20.4, -2.4, -16.8),
                (-1.5, -17.6, 0, -17.4),
            )
            remplir(tete_, degrade(-6, -20, 6, -9, clair, roux, "#D2703A"))
            for s in (-1, 1):
                remplir(
                    trace(
                        (3.3 * s, -16.8),
                        (4.0 * s, -19.4, 5.5 * s, -21.0),
                        (6.0 * s, -18.0, 4.7 * s, -15.4),
                    ),
                    "#FFC2B2",
                )
            with decoupe(tete_):
                remplir(
                    trace(
                        (-0.5, -17.8),
                        (0.5, -17.8),
                        (0.8, -14.4, 2.4, -12.8),
                        (4.6, -11.8, 4.4, -8),
                        (-4.4, -8),
                        (-4.6, -11.8, -2.4, -12.8),
                        (-0.8, -14.4, -0.5, -17.8),
                    ),
                    blanc,
                )
            for s in (-1, 1):
                ovale(2.1 * s, -14.0, 0.86, 0.96, "#2A1626")
                ovale(2.1 * s - 0.3, -14.4, 0.32, 0.32, "#FFFFFF")
                courbe(1.5 * s, -15.6, 2.2 * s, -16.0, 2.9 * s, -15.4, "#FFE2BE", 0.34)
            remplir(
                trace(
                    (-1.1, -12.5),
                    (0, -13.2, 1.1, -12.5),
                    (0.8, -11.3, 0, -11.2),
                    (-0.8, -11.3, -1.1, -12.5),
                ),
                "#1E1226",
            )
            ovale(-0.3, -12.4, 0.3, 0.16, "#8E86A2")
            remplir(
                trace(
                    (-1.8, -10.6),
                    (0, -10.0, 1.8, -10.6),
                    (1.4, -8.6, 0, -8.5),
                    (-1.4, -8.6, -1.8, -10.6),
                ),
                "#7E1A32",
            )
            remplir(
                trace(
                    (-0.9, -9.8),
                    (0, -9.6, 0.9, -9.8),
                    (1.1, -7.6, 0, -7.4),
                    (-1.1, -7.6, -0.9, -9.8),
                ),
                "#FF7E92",
            )
            trait(
                trace(
                    (-2.2, -10.9),
                    (-1.0, -9.8, 0, -11.0),
                    (1.0, -9.8, 2.2, -10.9),
                    ferme=False,
                ),
                "#3A1A2E",
                0.26,
            )
            # Collier et médaille
            courbe(-3.4, -8.9, 0, -6.6, 3.4, -8.9, "#2E4EC2", 0.8)
            ovale(0, -6.8, 0.85, 0.85, "#FFCB4E")
            ovale(-0.2, -7.0, 0.3, 0.3, "#FFF6C2")

    # 1.10 -- Fleurs des quatre nations ----------------------------------------

    def rose_(x, y, r):
        """Rose Tudor."""
        for k in range(5):
            feuille(x, y, 90 + 36 + 72 * k, 1.32 * r, 0.44 * r, "#3E9E5E", "#1E6E4E")
        corolle(x, y, r, 5, -90, "#E2182E", "#A80E2E", 0.78)
        corolle(x, y, 0.62 * r, 5, -90, "#FFFFFF", "#FFD8DC", 0.76)
        ovale(x, y, 0.2 * r, 0.2 * r, "#FFCB3E")

    def chardon(x, y, r):
        for s in (-1, 1):
            feuille(
                x, y + 0.9 * r, -90 + 62 * s, 1.3 * r, 0.4 * r, "#4EA26E", "#1E6E4E"
            )
        for k in range(9):
            t = -1 + k / 4
            remplir(
                trace(
                    (x + 0.36 * r * t, y - 0.1 * r),
                    (x + 0.62 * r * t - 0.1 * r, y - 0.7 * r),
                    (x + 0.86 * r * t, y - (1.24 - 0.2 * abs(t)) * r),
                    (x + 0.62 * r * t + 0.12 * r, y - 0.6 * r),
                ),
                ("#C24EDA", "#E28EF2")[k % 2],
            )
        ovale(
            x,
            y + 0.3 * r,
            0.6 * r,
            0.62 * r,
            degrade(x - 0.6 * r, 0, x + 0.6 * r, 0, "#A2DE8E", "#4EA26E", "#1E6E4E"),
        )
        for j in range(3):
            for k in range(3 - j % 2):
                px = x + (k - (2 - j % 2) / 2) * 0.36 * r
                ligne(
                    px,
                    y + 0.02 * r + 0.24 * r * j,
                    px,
                    y + 0.14 * r + 0.24 * r * j,
                    "#1E5E46",
                    0.08 * r,
                )

    def jonquille(x, y, r):
        corolle(x, y, r, 6, -90, "#FFE24E", "#FFC21E", 0.6, 0.4)
        ovale(x, y, 0.46 * r, 0.46 * r, "#E2721E")
        ovale(x, y, 0.38 * r, 0.38 * r, "#FF9E2E")
        ovale(x, y + 0.03 * r, 0.22 * r, 0.22 * r, "#C2521E")

    def trefle(x, y, r):
        ligne(x, y, x + 0.3 * r, y + 1.0 * r, "#2E8E4E", 0.16 * r)
        for a in (-90, 30, 150):
            with repere(x, y, r, a + 90):
                remplir(
                    trace(
                        (0, 0.05),
                        (-0.86, -0.4, -0.56, -0.86),
                        (-0.2, -1.14, 0, -0.78),
                        (0.2, -1.14, 0.56, -0.86),
                        (0.86, -0.4, 0, 0.05),
                    ),
                    degrade(-0.6, -1, 0.6, 0, "#8EE28E", "#2EA25E"),
                )
                ligne(0, 0, 0, -0.7, "#C2F2B2", 0.07)

    def massif():
        alea = random.Random(4)
        for x, y, h, r in (
            (37.0, 95, 5.8, 1.7),
            (41.0, 95, 8.6, 1.9),
            (44.6, 95, 5.2, 1.5),
        ):
            courbe(x, y, x + 0.4, y - 0.5 * h, x, y - h, "#2E7E5E", 0.5)
            for s in (-1, 1):
                feuille(
                    x + 0.1, y - 0.45 * h, -90 + 58 * s, 2.6, 0.9, "#4E9E72", "#1E6E52"
                )
            chardon(x, y - h, r)
        for x, y, h, r in (
            (49.4, 95, 6.6, 1.9),
            (53.4, 95, 4.8, 1.8),
            (57.0, 95, 7.0, 2.0),
            (60.0, 95, 4.0, 1.6),
        ):
            for s in (-1, 1):
                trait(
                    trace(
                        (x, y),
                        (x + 0.5 * s, y - 0.5 * h, x + 1.3 * s, y - 0.8 * h),
                        ferme=False,
                    ),
                    "#3E8E5E",
                    0.55,
                )
            courbe(x, y, x + 0.3, y - 0.5 * h, x, y - h, "#5EAE6E", 0.44)
            jonquille(x, y - h, r)
        for x, y, r in (
            (2.6, 89.4, 2.3),
            (7.8, 91.2, 2.0),
            (13.0, 89.6, 2.3),
            (31.4, 90.0, 2.1),
            (27.0, 91.4, 1.7),
        ):
            for _ in range(4):
                feuille(
                    x, y, alea.uniform(0, 360), 1.7 * r, 0.7 * r, "#2E7E5E", "#1A5E4E"
                )
            rose_(x, y, r)
        for x, y, r in (
            (95.6, 91.2, 1.3),
            (98.4, 92.4, 1.5),
            (99.0, 89.4, 1.1),
            (78.0, 92.2, 1.2),
            (75.6, 92.8, 1.0),
            (62.4, 92.6, 1.1),
        ):
            trefle(x, y, r)

    def frise():
        """Tartan et fleurs des quatre nations."""
        remplir(rect(-1, 93.2, 102, 8), "#C8142E")
        with decoupe(rect(-1, 93.9, 102, 8)):
            for k in range(9):
                x = -1 + 12.6 * k
                for d, l, c, a in (
                    (0, 2.6, "#0E2A5E", 210),
                    (2.9, 0.5, "#FFD23E", 230),
                    (3.8, 1.4, "#0E5E4E", 200),
                    (5.5, 0.4, "#FFFFFF", 230),
                    (-0.9, 0.4, "#FFFFFF", 230),
                    (9.0, 0.5, "#0E2A5E", 200),
                ):
                    remplir(rect(x + d, 93.6, l, 7), rgba(c, a))
            for y, h, c, a in (
                (95.0, 1.0, "#0E2A5E", 120),
                (96.4, 0.3, "#FFD23E", 170),
                (97.4, 1.2, "#0E5E4E", 120),
                (99.2, 0.3, "#FFFFFF", 170),
            ):
                remplir(rect(-1, y, 102, h), rgba(c, a))
            for k in range(9):
                x, y = 6.9 + 12.6 * k - 12.6 * 0.04 * 0, 97.0
                ovale(x, y, 2.95, 2.95, "#FFD86E")
                ovale(x, y, 2.65, 2.65, "#FFF6E2")
                (rose_, chardon, jonquille, trefle)[k % 4](
                    x, y + (0.2, 0.3, 0, 0.2)[k % 4], (1.9, 1.7, 2.2, 1.9)[k % 4]
                )
        remplir(rect(-1, 93.2, 102, 0.7), "#FFD86E")

    def drapeau():
        with cadre_drapeau(22, 11):
            union_jack(22, 11)

    # 1.11 -- Composition ------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        lune()
        lointains()
        westminster()
        tour_de_londres()
        tamise()
        pont()
        petit_corbeau(46.0, 27.3, 0.62, 1)
        petit_corbeau(50.4, 27.3, 0.56, -1)
        petit_corbeau(66.8, 27.3, 0.58, -1)
        corbeau_en_vol(65.4, 11.6, 0.72, -1)
        corbeau_en_vol(91.4, 25.4, 0.62, -1)
        bus(56.6, 51.0, 1.12, -9)
        barge(53.4, 79.6, 0.86)
        rempart()
        berge()
        tasse(31.2, 81.2, 0.86)
        corbeau(20.0, 81.2, 1.0)

        beefeater(87.0, 91.4, 0.9)
        corgi(68.8, 91.8, 0.74)
        massif()
        assombrir_bords("#1A1450", 90)
        frise()
        drapeau()
    finally:
        painter.restore()
