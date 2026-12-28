################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.014 – Aruba                                                              #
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


def draw_aruba_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    Aruba côté désert : devant la mer turquoise, une famille de shocos, les chouettes
    des terriers, monte la garde entre cactus et rochers de Casibari. Un divi-divi
    couché par l'alizé, deux perruches prikichi, un lézard bleu, les pignons
    d'Oranjestad et le phare California ; la frise aligne des carreaux fleuris.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (58.0, 13.0)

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

    def frondaison(boules, tons, alea, finesse=1.0):
        """Couronne d'arbre : masses bosselées, puis feuilles tournées vers le jour."""
        masses = []
        for x, y, r in boules:
            lobes = [(x, y, r * 0.8)]
            for i in range(5):
                a = i * 1.257 + alea.uniform(-0.4, 0.4)
                lobes.append(
                    (
                        x + r * 0.56 * math.cos(a),
                        y + r * 0.46 * math.sin(a),
                        r * alea.uniform(0.44, 0.62),
                    )
                )
            for lx, ly, lr in lobes:
                ovale(lx, ly, lr, lr * 0.9, tons[0])
            masses.append((x, y, r, lobes))
        for x, y, r, lobes in masses:
            ux, uy = vers_soleil(x, y)
            lots = [QPainterPath() for _ in tons]
            for _ in range(nombre(r * r * 13 / finesse)):
                lx, ly, lr = alea.choice(lobes)
                a, d = alea.uniform(0, 2 * math.pi), math.sqrt(alea.random()) * 1.12
                px, py = lx + d * lr * math.cos(a), ly + d * lr * math.sin(a) * 0.9
                dx, dy = (px - x) / r, (py - y) / r
                v = (
                    0.47
                    + 0.44 * (dx * ux * 0.8 - dy * 0.75)
                    + alea.uniform(-0.15, 0.15)
                )
                lot = lots[max(0, min(len(tons) - 1, int(v * len(tons))))]
                b, l = (
                    math.atan2(dy, dx) + alea.uniform(-0.9, 0.9),
                    alea.uniform(0.25, 0.55) * finesse,
                )
                lot.moveTo(px, py)
                lot.lineTo(px + l * math.cos(b), py + l * math.sin(b) * 0.8 + 0.12)
            for lot, ton in zip(lots, tons):
                trait(lot, ton, 0.36 * finesse)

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

    def rocher(x, y, rx, ry, clair, moyen, sombre, alea):
        """Bloc de pierre : arêtes irrégulières, facettes, fissures et grain."""
        n = 11
        pts = []
        for i in range(n):
            a = i * 2 * math.pi / n + alea.uniform(-0.16, 0.16)
            k = alea.uniform(0.86, 1.08)
            pts.append(
                (
                    x + rx * k * math.cos(a),
                    y
                    + ry * k * (math.sin(a) if math.sin(a) < 0 else 0.8 * math.sin(a)),
                )
            )
        bloc = trace(*pts)
        ux = vers_soleil(x, y)[0]
        remplir(
            bloc,
            degrade(
                x + ux * rx,
                y - ry,
                x - ux * rx * 0.6,
                y + ry * 0.8,
                moyen,
                mix(moyen, sombre, 0.55),
                sombre,
            ),
        )
        with decoupe(bloc):
            cx, cy = x + rx * 0.12 * ux, y - ry * 0.12
            for i in range(n):
                (xa, ya), (xb, yb) = pts[i], pts[(i + 1) % n]
                v = ((xa + xb) / 2 - x) / rx * ux - ((ya + yb) / 2 - y) / ry * 0.9
                if v > 0.35:
                    remplir(
                        trace(
                            (xa, ya),
                            (xb, yb),
                            (cx + (xb - cx) * 0.42, cy + (yb - cy) * 0.42),
                            (cx + (xa - cx) * 0.5, cy + (ya - cy) * 0.5),
                        ),
                        rgba(
                            clair, 130 + 90 * min(1, v - 0.35) + alea.uniform(-25, 25)
                        ),
                    )
                elif v < -0.4:
                    remplir(trace((xa, ya), (xb, yb), (cx, cy)), rgba(sombre, 80))
            for _ in range(nombre(rx * ry * 1.6)):
                ovale(
                    x + alea.uniform(-rx, rx),
                    y + alea.uniform(-ry, ry),
                    alea.uniform(0.06, 0.2),
                    alea.uniform(0.05, 0.13),
                    rgba(alea.choice((clair, sombre)), 120),
                )
            for _ in range(2):
                i = alea.randrange(n)
                trait(
                    trace(
                        *zigzag(
                            *pts[i],
                            x + alea.uniform(-0.4, 0.4) * rx,
                            y + alea.uniform(-0.2, 0.5) * ry,
                            5,
                            0.08 * rx,
                            alea
                        ),
                        ferme=False
                    ),
                    rgba(sombre, 190),
                    0.12,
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

    # 1.2 -- Ciel et mer -------------------------------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 60),
            degrade(0, 0, 0, 44, "#0E62D2", "#2EA2F2", "#8ED8F6", "#E2F6EE"),
        )
        halo(*SOLEIL, 44, 34, "#FFFBD2", 235)
        rayons(*SOLEIL, 34, 118, "#FFFFF0", 54)
        ovale(*SOLEIL, 5.4, 5.4, "#FFFFF2")
        alea = random.Random(1986)
        for x, y, l, h in (
            (86, 11, 12, 3.4),
            (36, 25, 9, 2.4),
            (4, 33, 9, 2.6),
            (97, 28, 9, 2.4),
        ):
            nuage(x, y, l, h, "#FFFFFF", "#F2FAFF", "#9ECBEE", alea, 34)

    def mer():
        alea = random.Random(297)
        remplir(
            rect(-1, 42.6, 102, 22),
            degrade(0, 42.6, 0, 60, "#0E72C2", "#12A8D2", "#3ED8D2", "#B2F6E2"),
        )
        vagues(43, 58, ("#FFFFFF", "#8EF2EA", "#0E7EBE"), alea, 170, -1, 101)
        reflets(SOLEIL[0], 43, 57, ("#FFFFFF", "#E2FFF6"), alea, 90, 1.8)
        # Pointe du phare
        cap = trace(
            (74, 45.4),
            (79, 40.6, 86, 39.6),
            (94, 38.4, 102, 38.8),
            (102, 47),
            (86, 47.2, 74, 45.4),
        )
        remplir(cap, degrade(0, 38, 0, 47, "#F2D29A", "#D29A6E", "#A8705E"))
        remplir(
            trace(
                (78, 42.0),
                (84, 39.2, 90, 39.2),
                (96, 38.2, 102, 38.6),
                (102, 40.6),
                (90, 41.4, 78, 42.0),
            ),
            "#9EB858",
        )
        courbe(73, 45.8, 86, 47.6, 102, 47.2, rgba("#FFFFFF", 230), 0.6)

    def phare(x, y, e):
        """Phare California, tour de pierre claire."""
        with repere(x, y, e):
            remplir(
                trace(
                    (-7.6, 0.4),
                    (-7.6, -2.6),
                    (-6.6, -3.2),
                    (6.6, -3.2),
                    (7.6, -2.6),
                    (7.6, 0.4),
                ),
                degrade(-7, 0, 7, 0, "#FFFFFF", "#E2D2C2", "#A8928E"),
            )
            for k in range(5):
                remplir(
                    trace(
                        (-6.0 + 2.7 * k, 0.4),
                        (-6.0 + 2.7 * k, -1.2),
                        (-5.3 + 2.7 * k, -2.4, -4.6 + 2.7 * k, -1.2),
                        (-4.6 + 2.7 * k, 0.4),
                    ),
                    "#6E6A8E",
                )
            tour = trace((-3.0, -3.0), (-2.2, -21.6), (2.2, -21.6), (3.0, -3.0))
            remplir(tour, degrade(-3, 0, 3, 0, "#FFFFFF", "#F2E2CE", "#A8928E"))
            moellons(
                tour,
                (-3, -21, 3, -3),
                1.5,
                1.1,
                ("#FFFFFF", "#E8D8C6", "#C8B2A6"),
                rgba("#FFFFFF", 0),
                3,
                110,
            )
            for y1 in (-7.4, -12.4, -17.4):
                remplir(
                    trace(
                        (-0.6, y1),
                        (-0.6, y1 - 1.3),
                        (0, y1 - 2.2, 0.6, y1 - 1.3),
                        (0.6, y1),
                    ),
                    "#4E5A82",
                )
            remplir(
                rect(-3.2, -22.6, 6.4, 1.1), degrade(-3, 0, 3, 0, "#FFFFFF", "#B8A29A")
            )
            for k in range(7):
                ligne(-3.0 + k, -22.6, -3.0 + k, -24.0, "#5E6A8A", 0.2)
            ligne(-3.0, -24.0, 3.0, -24.0, "#5E6A8A", 0.24)
            remplir(
                rect(-1.5, -26.0, 3.0, 3.5),
                degrade(-1.5, 0, 1.5, 0, "#E2FAFF", "#FFE88E", "#8EBEDA"),
            )
            remplir(
                trace((-2.0, -25.8), (-1.6, -28.4, 0, -28.8), (1.6, -28.4, 2.0, -25.8)),
                degrade(-2, 0, 2, 0, "#F2705A", "#A83A3E"),
            )
            ligne(0, -28.6, 0, -30.2, "#5E4A5A", 0.24)

    def kitesurf(x, y):
        aile = trace(
            (x - 5.4, y - 19.4),
            (x - 4.4, y - 25.6, x + 1.6, y - 26.0),
            (x + 6.4, y - 25.6, x + 6.8, y - 20.6),
            (x + 4.4, y - 23.2, x + 1.0, y - 23.2),
            (x - 3.0, y - 23.0, x - 5.4, y - 19.4),
        )
        remplir(
            aile,
            degrade(x - 5, 0, x + 7, 0, "#FF4E6E", "#FFC23E", "#FF7E3E", "#E23A8E"),
        )
        for a, b in ((-2.6, -23.6), (1.2, -24.0), (4.6, -23.4)):
            ligne(
                x + a,
                y + b - 1.4,
                x + a * 0.92,
                y + b + 0.6,
                rgba("#FFFFFF", 220),
                0.36,
            )
        for px, py in ((-5.2, -19.6), (6.6, -20.8), (1.0, -23.2)):
            ligne(x + px, y + py, x + 0.9, y - 3.4, rgba("#FFFFFF", 190), 0.12)
        remplir(
            trace(
                (x - 2.0, y + 0.3), (x, y - 0.4), (x + 2.4, y - 0.7), (x + 0.2, y + 0.7)
            ),
            "#FFE24E",
        )
        ligne(x - 0.4, y - 0.2, x - 0.9, y - 1.8, "#8E4E32", 0.44)
        ligne(x + 0.9, y - 0.4, x - 0.6, y - 1.8, "#8E4E32", 0.44)
        ligne(x - 0.8, y - 1.8, x - 1.4, y - 3.6, "#E22E4E", 0.8)
        ligne(x - 1.3, y - 3.4, x + 0.8, y - 3.3, "#8E4E32", 0.34)
        ovale(x - 1.6, y - 4.4, 0.5, 0.52, "#6E3A26")
        for k in range(7):
            courbe(
                x - 1.6,
                y + 0.4,
                x - 3.0 - 0.5 * k,
                y - 0.3 * k,
                x - 4.2 - 0.5 * k,
                y + 0.6 - 0.14 * k,
                rgba("#FFFFFF", 210),
                0.26,
            )

    # 1.3 -- Façades d'Oranjestad ----------------------------------------------

    def maison(x, l, h, mur, vif, pignon):
        """Maison à pignon hollandais, posée en y = 0."""
        ombre = mix(mur, "#4E2A5E", 0.34)
        m = x + l / 2
        if pignon == "volutes":
            haut = trace(
                (x, -h),
                (x + 0.02 * l, -h - 1.8, x + 0.18 * l, -h - 1.7),
                (x + 0.12 * l, -h - 3.4, x + 0.3 * l, -h - 3.4),
                (x + 0.32 * l, -h - 5.4, m, -h - 5.6),
                (x + 0.68 * l, -h - 5.4, x + 0.7 * l, -h - 3.4),
                (x + 0.88 * l, -h - 3.4, x + 0.82 * l, -h - 1.7),
                (x + 0.98 * l, -h - 1.8, x + l, -h),
            )
        elif pignon == "gradins":
            haut = trace(
                (x, -h),
                (x, -h - 1.2),
                (x + 0.16 * l, -h - 1.2),
                (x + 0.16 * l, -h - 2.6),
                (x + 0.32 * l, -h - 2.6),
                (x + 0.32 * l, -h - 4.0),
                (x + 0.68 * l, -h - 4.0),
                (x + 0.68 * l, -h - 2.6),
                (x + 0.84 * l, -h - 2.6),
                (x + 0.84 * l, -h - 1.2),
                (x + l, -h - 1.2),
                (x + l, -h),
            )
        else:
            haut = trace((x - 0.3, -h), (m, -h - 4.6), (x + l + 0.3, -h))
        remplir(haut, degrade(x, 0, x + l, 0, mur, ombre))
        trait(haut, "#FFFFFF", 0.44)
        remplir(rect(x, -h, l, h + 0.4), degrade(x, 0, x + l, 0, mur, ombre))
        ovale(m, -h - 2.0, 0.62, 0.72, "#FFFFFF")
        ovale(m, -h - 2.0, 0.4, 0.5, "#3E4A7E")
        for y in (-h, -h / 2):
            remplir(rect(x - 0.2, y - 0.3, l + 0.4, 0.6), "#FFFFFF")
        n = 3 if l > 7 else 2
        for k in range(n):
            c = x + l * (k + 0.5) / n
            for y, t in ((-h / 2 - 0.9, 0.5), (0.2, 0.56)):
                haute = h * t * 0.62
                baie = trace(
                    (c - 0.7, y),
                    (c - 0.7, y - haute),
                    (c, y - haute - 1.0, c + 0.7, y - haute),
                    (c + 0.7, y),
                )
                trait(baie, "#FFFFFF", 0.44)
                remplir(baie, "#2E4A7E" if y < 0 else "#4E3A5E")
                if y < 0:
                    for s in (-1, 1):
                        remplir(
                            rect(
                                c + 1.02 * s - 0.24, y - haute - 0.2, 0.48, haute + 0.2
                            ),
                            vif,
                        )
        for k in range(n + 1):
            ligne(
                x + 0.2 + (l - 0.4) * k / n,
                0.2,
                x + 0.2 + (l - 0.4) * k / n,
                -h / 2,
                "#FFFFFF",
                0.34,
            )

    def oranjestad():
        with repere(0, 56.4, 1.0):
            halo(54, 0.4, 24, 1.4, "#8E7A6E", 140)
            maison(33.4, 6.0, 9.6, "#FFD24E", "#2E8E7E", "triangle")
            maison(39.4, 8.2, 11.4, "#FF7E8E", "#FFFFFF", "volutes")
            maison(47.6, 6.4, 9.8, "#5ED2C2", "#E2505E", "gradins")
            maison(54.0, 8.4, 11.8, "#FFF2D2", "#2E72C2", "volutes")
            maison(62.4, 6.2, 9.6, "#9EDA6E", "#C8405E", "triangle")
            maison(68.6, 7.4, 10.8, "#C88EE2", "#FFE27E", "gradins")

    def plage():
        alea = random.Random(54)
        sable = trace(
            (-2, 70),
            (-2, 55),
            (18, 54.2, 36, 55.6),
            (60, 57.4, 78, 55.4),
            (92, 53.6, 102, 53.0),
            (102, 70),
        )
        trait(
            trace(
                (-2, 54.6),
                (18, 53.8, 36, 55.2),
                (60, 57.0, 78, 55.0),
                (92, 53.2, 102, 52.6),
                ferme=False,
            ),
            rgba("#FFFFFF", 235),
            1.0,
        )
        remplir(sable, degrade(0, 53, 0, 68, "#FFFDF2", "#FFF0CE", "#F2D2A2"))
        for x, y, c in ((97.4, 57.0, "#FFC23E"), (32.6, 59.4, "#FF5E7E")):  # parasols
            ligne(x, y + 2.6, x, y - 1.6, "#A87A5E", 0.24)
            dome = trace(
                (x - 2.4, y - 0.6),
                (x - 1.8, y - 2.9, x, y - 3.0),
                (x + 1.8, y - 2.9, x + 2.4, y - 0.6),
                (x, y - 1.2, x - 2.4, y - 0.6),
            )
            remplir(dome, degrade(x - 2.4, 0, x + 2.4, 0, "#FFFFFF", c, c))
            halo(x + 0.6, y + 2.7, 2.4, 0.5, "#A87A5E", 130)
        for _ in range(nombre(60)):
            ovale(
                alea.uniform(-1, 101),
                alea.uniform(57, 66),
                0.16,
                0.1,
                rgba("#C89A72", 170),
            )

    # 1.4 -- Cunucu : terre rouge, rochers, cactus -----------------------------

    def cactus(x, y, e, graine):
        """Cadushi : cierges côtelés en candélabre."""
        alea = random.Random(graine)
        with repere(x, y, e):
            for px, h, dx in (
                (-3.4, 9, -0.5),
                (3.3, 11, 0.6),
                (-1.7, 14.6, -0.2),
                (1.7, 12.6, 0.2),
                (0, 17.4, 0),
            ):
                axe = lisser([(0.4 * px, 0.3), (px, -0.3 * h), (px + dx, -h)], 8)
                tige = ruban(axe, (0.9, 1.05, 1.0, 0.8))
                remplir(
                    tige, degrade(px - 1, 0, px + 1, 0, "#A8D26E", "#4E8E52", "#1E5A4A")
                )
                ovale(px + dx, -h, 0.82, 0.9, "#6EAE5A")
                for t in (-0.45, 0.1, 0.6):
                    trait(
                        ruban(axe, (0.9, 1.05, 1.0, 0.8), t, t),
                        rgba("#1E4E42", 120),
                        0.16,
                    )
                for _ in range(nombre(12)):
                    px2, py2 = axe[alea.randrange(4, len(axe))]
                    d = alea.uniform(-0.9, 0.9)
                    ligne(
                        px2 + d,
                        py2,
                        px2 + 1.35 * d,
                        py2 - 0.4,
                        rgba("#FFF6D2", 220),
                        0.12,
                    )
            for px, h in ((-1.9, 14.8), (0, 17.8)):
                corolle(px, -h - 0.4, 1.0, 6, 20, "#FF8EBE", "#FFFFFF", 0.4, 0.5, 0.7)

    def figuier(x, y, e):
        """Raquettes de tuna et leurs fleurs jaunes."""
        with repere(x, y, e):
            for px, py, r, a in (
                (0, -2.4, 2.4, 0),
                (-2.8, -5.4, 2.0, -34),
                (2.6, -5.8, 2.1, 30),
                (-0.2, -6.8, 1.9, 4),
                (4.2, -9.0, 1.5, 20),
                (-4.6, -8.4, 1.5, -24),
            ):
                with repere(px, py, 1, a):
                    ovale(
                        0,
                        0,
                        0.74 * r,
                        1.12 * r,
                        degrade(-r, 0, r, 0, "#B2DA72", "#5E9E56", "#2E6A4E"),
                    )
                    for k in range(7):
                        t = math.radians(51 * k)
                        ovale(
                            0.42 * r * math.cos(t),
                            0.7 * r * math.sin(t),
                            0.12,
                            0.12,
                            "#FFF6D2",
                        )
            for px, py in ((4.8, -10.8), (-5.4, -10.0), (-0.2, -8.9)):
                corolle(px, py, 1.0, 6, 0, "#FFB82E", "#FFF08E", 0.5, 0.1, 0.7)

    def cunucu():
        alea = random.Random(2)
        # Rochers de Casibari
        for x, y, rx, ry in (
            (3, 56, 7.4, 6.6),
            (13.6, 58.4, 6.6, 5.0),
            (8.4, 49.6, 5.4, 4.2),
            (0.4, 47.0, 4.4, 3.6),
            (15.6, 53.0, 3.4, 2.4),
            (6.2, 44.4, 3.0, 2.2),
        ):
            rocher(x, y, rx, ry, "#FFE8CA", "#D8A88A", "#7E5668", alea)
        sol = trace(
            (-2, 97),
            (-2, 60.6),
            (14, 60.0, 30, 64.2),
            (50, 68.6, 70, 66.0),
            (88, 63.4, 102, 64.6),
            (102, 97),
        )
        remplir(sol, degrade(0, 60, 0, 95, "#F2B07A", "#E28456", "#BE5A42", "#8E3E3E"))
        with decoupe(sol):
            for _ in range(nombre(260)):
                p = alea.random()
                x, y = alea.uniform(-1, 101), 62 + 33 * p
                ovale(
                    x,
                    y,
                    0.16 + 0.5 * p * alea.random(),
                    0.1 + 0.28 * p * alea.random(),
                    rgba(
                        alea.choice(("#FFD2A2", "#8E3E3A", "#F2A272", "#A84E3E")), 190
                    ),
                )
            for _ in range(26):
                x, y = alea.uniform(-1, 101), alea.uniform(64, 94)
                courbe(
                    x - 5,
                    y,
                    x,
                    y - 0.8,
                    x + 5,
                    y + 0.1,
                    rgba(alea.choice(("#FFD2A2", "#A84E3E")), 110),
                    0.4,
                )
        herbes(
            90, (-2, 64, 102, 95), 3.0, ("#E2C86E", "#9EA84E", "#FFE29A"), alea, -0.5
        )
        cactus(3.6, 65.6, 0.98, 4)
        cactus(48.0, 69.4, 0.5, 6)

    # 1.5 -- Divi-divi ---------------------------------------------------------

    def divi_divi():
        alea = random.Random(12)
        halo(74, 84.2, 21, 1.8, "#5E1E2E", 190)
        branche(
            [
                (93.4, 85.0),
                (92.0, 77.0),
                (94.6, 69.4),
                (89.6, 62.6),
                (79.4, 60.6),
                (69.0, 58.4),
                (60.4, 55.0),
            ],
            (2.9, 1.9, 1.75, 1.6, 1.2, 0.8, 0.4),
            "#4E2E36",
            "#9E6E5E",
            "#E8BE9A",
            7,
        )
        for x1, y1, x2, y2 in (
            (93, 85, 98, 86),
            (92.4, 84.8, 88, 86.2),
            (93, 84, 95.4, 87),
        ):
            ligne(x1, y1 - 0.4, x2, y2, "#6E4642", 1.1)
        for pts in (
            [(84, 61.4), (77, 56.8), (70, 54.0)],
            [(76, 60.0), (68, 61.4), (60, 60.4)],
            [(88, 62.6), (81, 57.6), (75, 55.6)],
        ):
            branche(pts, (0.8, 0.55, 0.25), "#4E2E36", "#9E6E5E", "#E8BE9A", 3)
        boules = [
            (83.6, 58.0, 2.4),
            (79.6, 56.6, 3.0),
            (75.0, 55.6, 3.6),
            (70.0, 55.0, 4.2),
            (64.6, 54.6, 4.9),
            (59.4, 54.4, 5.0),
            (54.8, 55.6, 4.2),
            (60.0, 58.6, 4.0),
            (66.4, 58.6, 3.4),
            (51.6, 57.6, 2.8),
        ]
        frondaison(boules, ("#1E5240", "#2E7E46", "#6EB44E", "#C8E26E"), alea, 1.15)
        for k in range(nombre(70)):  # mèches couchées par l'alizé
            x = alea.uniform(49, 84)
            y = 56.4 + alea.uniform(-4.6, 4.4) * (1 - 0.6 * (x - 49) / 35)
            courbe(
                x,
                y,
                x - 1.8,
                y - 0.7,
                x - 3.8,
                y + 0.1,
                rgba(alea.choice(("#D2EA7E", "#8ECA56", "#2E7E46")), 230),
                0.3,
            )

    def prikichi(x, y, e, sens):
        """Conure à joues jaunes."""
        with repere(x, y, e, 0, sens):
            for k in range(3):
                plume(
                    -1.6,
                    1.8,
                    112 - 7 * k,
                    8.0 - k,
                    0.85,
                    ("#2E8E4A", "#3E9ED2", "#6EC84E")[k],
                )
            corps = trace(
                (2.6, -4.8),
                (4.0, -1.6, 2.6, 1.4),
                (0.8, 3.8, -1.8, 3.0),
                (-3.2, 0.6, -1.6, -2.8),
                (-0.8, -4.4, -0.6, -5.6),
            )
            remplir(corps, degrade(3, 0, -3, 0, "#E2F27E", "#7ED24E", "#2E9E4A"))
            remplir(
                trace(
                    (-0.4, -3.2),
                    (1.8, -1.2, 0.2, 1.4),
                    (-1.4, 3.4, -3.2, 4.8),
                    (-3.4, 0.4, -0.4, -3.2),
                ),
                degrade(1, -3, -3, 4, "#5EC24E", "#1E8E52", "#2E72D2"),
            )
            ovale(
                1.2,
                -6.0,
                2.3,
                2.15,
                degrade(0, -8, 0, -4, "#4EB84E", "#FFC23E", "#FFA83E"),
            )
            remplir(
                trace(
                    (-0.8, -6.6),
                    (-0.4, -8.4, 1.4, -8.3),
                    (2.8, -8.0, 3.2, -6.9),
                    (1.2, -7.4, -0.8, -6.6),
                ),
                "#3EA8A8",
            )
            remplir(
                trace((3.0, -7.0), (4.8, -6.8, 4.4, -4.6), (3.8, -4.9, 3.0, -5.1)),
                "#3A2E3A",
            )
            oeil(1.9, -6.4, 0.42, "#FFE27E", "#FFF6E2")

    # 1.6 -- Shocos ------------------------------------------------------------

    def shoco(x, y, e, angle=-9):
        """Chouette des terriers d'Aruba, debout sur ses longues pattes."""
        clair, brun, fonce = "#FFF4DE", "#B87A4E", "#6E3E32"
        with repere(x, y, e):
            halo(0, 0.4, 10, 1.4, "#5E1E2E", 210)
            alea = random.Random(5)
            for s in (-1, 1):  # longues pattes emplumées
                remplir(
                    trace(
                        (1.2 * s, -10), (1.5 * s, -1.2), (3.2 * s, -1.2), (4.4 * s, -10)
                    ),
                    degrade(1 * s, 0, 4 * s, 0, clair, "#D9B08A"),
                )
                for a in (-34, 0, 34):
                    with repere(2.4 * s, -1.4, 1, a):
                        remplir(
                            ruban([(0, 0), (0, 1.1), (0, 2.1)], (0.55, 0.5, 0.3)),
                            "#D9A87E",
                        )
                        remplir(trace((-0.3, 1.9), (0.3, 1.9), (0, 3.0)), "#2A1A22")
            for k in range(5):  # queue
                plume(
                    -1.6 + 0.8 * k,
                    -9,
                    90 + 5 * (2 - k),
                    6.0,
                    1.0,
                    (brun, fonce)[k % 2],
                    "#4E2A26",
                )
            corps = trace(
                (0, -28.4),
                (7.6, -27.6, 8.0, -19.0),
                (8.0, -11.4, 3.6, -7.8),
                (0, -6.4, -3.6, -7.8),
                (-8.0, -11.4, -8.0, -19.0),
                (-7.6, -27.6, 0, -28.4),
            )
            remplir(corps, degrade(0, -28, 0, -7, "#E2BE94", clair, clair))
            with decoupe(corps):
                for j in range(9):  # barres du ventre
                    yy = -21.2 + 1.6 * j
                    for i in range(-4, 5):
                        xx = 1.75 * i + (0.87 if j % 2 else 0)
                        courbe(
                            xx - 0.72,
                            yy,
                            xx,
                            yy + 0.75,
                            xx + 0.72,
                            yy,
                            rgba("#A8623E", 225 - 12 * j),
                            0.46,
                        )
            for s in (-1, 1):  # ailes tachetées
                aile = trace(
                    (3.6 * s, -27.4),
                    (9.4 * s, -26.0, 9.2 * s, -17.0),
                    (8.8 * s, -10.4, 4.4 * s, -5.0),
                    (5.6 * s, -13.0, 5.4 * s, -18.6),
                    (5.2 * s, -23.6, 3.6 * s, -27.4),
                )
                remplir(aile, degrade(4 * s, 0, 9 * s, 0, "#D29A66", brun, fonce))
                with decoupe(aile):
                    for _ in range(nombre(34)):
                        px, py = alea.uniform(3.6, 9.4) * s, alea.uniform(-26.5, -7)
                        ovale(px, py, 0.46, 0.34, rgba(clair, 235))
                    for k in range(5):
                        courbe(
                            (8.8 - 0.3 * k) * s,
                            -15.4 + 1.3 * k,
                            6.6 * s,
                            -12 + 1.2 * k,
                            4.4 * s,
                            -6.4 + 0.3 * k,
                            rgba("#4E2A26", 160),
                            0.24,
                        )
            for k in range(3):  # poitrine tachetée
                for i in range(-3 + k % 2, 4):
                    ovale(
                        1.7 * i - 0.85 * (k % 2),
                        -25.0 + 1.1 * k + 0.05 * i * i,
                        0.62,
                        0.46,
                        rgba("#A8623E", 210),
                    )
            with repere(0, -30.6, 1.0, angle):
                tete = trace(
                    (0, -7.0),
                    (6.6, -7.0, 8.0, -1.4),
                    (8.4, 3.6, 4.4, 5.6),
                    (0, 7.0, -4.4, 5.6),
                    (-8.4, 3.6, -8.0, -1.4),
                    (-6.6, -7.0, 0, -7.0),
                )
                remplir(tete, degrade(-8, 0, 8, 0, "#D9A06A", brun, fonce))
                with decoupe(tete):
                    for _ in range(nombre(70)):
                        px, py = alea.uniform(-8, 8), alea.uniform(-7, -2.6)
                        ovale(px, py, 0.34, 0.24, rgba(clair, 235))
                for s in (-1, 1):  # disques faciaux et sourcils
                    ovale(
                        3.3 * s,
                        0.4,
                        3.9,
                        3.7,
                        degrade(0, -3, 0, 4, "#F6E0C0", "#D2A47E"),
                    )
                    for k in range(14):
                        t = math.radians(26 * k)
                        ligne(
                            3.3 * s + 2.3 * math.cos(t),
                            0.4 + 2.2 * math.sin(t),
                            3.3 * s + 3.5 * math.cos(t),
                            0.4 + 3.3 * math.sin(t),
                            rgba("#A8704E", 170),
                            0.2,
                        )
                    remplir(
                        trace(
                            (0.2 * s, 0.2),
                            (0.8 * s, -3.4, 7.0 * s, -4.4),
                            (5.0 * s, -2.0, 2.0 * s, -1.4),
                            (0.9 * s, -0.8, 0.2 * s, 0.2),
                        ),
                        "#FFFFFF",
                    )
                    ovale(3.2 * s, 0.6, 2.35, 2.3, "#2A1418")
                    ovale(
                        3.2 * s,
                        0.6,
                        2.05,
                        2.0,
                        radial(3.2 * s, 0.9, 2.1, "#FFF27E", "#FFD21E", "#F2981E"),
                    )
                    ovale(3.2 * s, 0.6, 1.05, 1.05, "#100A12")
                    ovale(3.2 * s - 0.6, -0.2, 0.5, 0.5, "#FFFFFF")
                    courbe(1.0 * s, -0.9, 3.2 * s, -2.2, 5.5 * s, -0.5, "#4E2A26", 0.5)
                    courbe(
                        0.9 * s,
                        3.6,
                        2.2 * s,
                        4.6,
                        3.8 * s,
                        4.4,
                        rgba("#FFFFFF", 190),
                        0.5,
                    )
                remplir(
                    trace(
                        (-0.9, 1.0),
                        (0, 0.1, 0.9, 1.0),
                        (0.8, 2.8, 0, 4.0),
                        (-0.8, 2.8, -0.9, 1.0),
                    ),
                    degrade(-1, 0, 1, 0, "#F6E6A2", "#B2A05E"),
                )

    def terrier(x, y):
        """Deux petits à l'entrée du terrier."""
        alea = random.Random(21)
        butte = trace(
            (x - 13, y + 1.6),
            (x - 10.4, y - 7.4, x - 1.0, y - 9.4),
            (x + 8.8, y - 9.0, x + 13, y + 1.6),
        )
        remplir(butte, degrade(0, y - 9, 0, y + 2, "#FFC896", "#D27A52", "#A84E42"))
        with decoupe(butte):
            for _ in range(nombre(90)):
                ovale(
                    x + alea.uniform(-13, 13),
                    y + alea.uniform(-9, 1),
                    alea.uniform(0.14, 0.44),
                    alea.uniform(0.1, 0.24),
                    rgba(alea.choice(("#FFE2BE", "#8E3E3A")), 180),
                )
        trou = trace(
            (x - 7.0, y + 1.2),
            (x - 7.2, y - 5.8, x, y - 6.2),
            (x + 7.2, y - 5.8, x + 7.0, y + 1.2),
        )
        remplir(trou, degrade(0, y - 6, 0, y + 1, "#2A0E1A", "#5E2A2E"))
        with decoupe(trou):
            for px, py, a in ((x - 2.7, y - 0.6, 8), (x + 2.8, y - 0.2, -10)):
                with repere(px, py, 0.92, a):
                    ovale(0, 3.0, 2.9, 3.4, "#E2BE94")
                    ovale(
                        0, 0, 3.0, 2.7, degrade(0, -2.7, 0, 2.7, "#D29A66", "#F6E0C0")
                    )
                    for s in (-1, 1):
                        ovale(1.2 * s, 0, 1.2, 1.16, "#2A1418")
                        ovale(1.2 * s, 0, 1.0, 0.98, "#FFD21E")
                        ovale(1.2 * s, 0, 0.55, 0.55, "#100A12")
                        ovale(1.2 * s - 0.3, -0.36, 0.24, 0.24, "#FFFFFF")
                        courbe(
                            0.3 * s, -1.0, 1.2 * s, -1.9, 2.3 * s, -1.2, "#FFFFFF", 0.4
                        )
                    remplir(trace((-0.4, 0.5), (0.4, 0.5), (0, 1.6)), "#F2DE96")
        herbes(
            30,
            (x - 13, y - 1, x + 13, y + 3),
            3.0,
            ("#E2C86E", "#9EA84E", "#FFE29A"),
            alea,
            -0.5,
        )

    # 1.7 -- Lézard bleu et fleurs ---------------------------------------------

    def lezard(x, y, e):
        """Cododo, lézard bleu tacheté propre à l'île."""
        with repere(x, y, e, 0, -1):
            halo(-2, 1.4, 12, 1.0, "#5E1E2E", 180)
            axe = lisser(
                [
                    (-21, -0.4),
                    (-15, 1.0),
                    (-9, -0.9),
                    (-3, -0.7),
                    (3, -1.4),
                    (6.6, -3.0),
                    (9.4, -3.8),
                ],
                9,
            )
            for x1, y1, x2, y2, x3, y3 in (
                (3.4, -0.9, 5.6, 0.2, 5.0, 1.6),
                (-2.6, -0.2, -0.6, 0.6, -2.2, 1.6),
            ):
                courbe(x1, y1, x2, y2, x3, y3, "#1E6EA8", 0.9)
                for a in (-0.7, 0, 0.7):
                    ligne(x3, y3, x3 + 0.9 + 0.2 * a, y3 + 0.3 * a, "#1E6EA8", 0.28)
            corps = ruban(axe, (0.1, 0.55, 1.0, 1.7, 1.75, 1.25, 1.35, 0.5))
            remplir(corps, degrade(0, -5, 0, 1.4, "#8EF2F2", "#2EB2E2", "#1E6EC2"))
            with decoupe(corps):
                for k in range(34):
                    px, py = axe[min(len(axe) - 1, 14 + k)]
                    ovale(
                        px,
                        py - 0.6 + 0.9 * (k % 3 - 1),
                        0.3,
                        0.26,
                        rgba("#FFFFFF", 235),
                    )
            for x1, y1, x2, y2, x3, y3 in (
                (4.4, -1.2, 7.4, -0.6, 7.6, 1.5),
                (-3.6, -0.4, -6.0, 0.4, -5.2, 1.7),
            ):
                courbe(x1, y1, x2, y2, x3, y3, "#3EC2E8", 1.0)
                for a in (-0.7, 0, 0.7):
                    ligne(x3, y3, x3 + 1.0, y3 + 0.4 * a, "#3EC2E8", 0.3)
            oeil(8.4, -4.2, 0.42, "#FFD23E")
            courbe(10.0, -3.4, 9.2, -2.9, 8.0, -2.9, "#0E3E72", 0.18)

    def wanglo(x, y, e):
        alea = random.Random(int(x))
        with repere(x, y, e):
            for k in range(7):
                a = -160 + 23 * k
                t = math.radians(a)
                x2, y2 = 5.0 * math.cos(t), 5.0 * math.sin(t)
                courbe(0, 0, 0.3 * x2, y2, x2, y2, "#4E7E3E", 0.36)
                for j in range(3):
                    feuille(
                        x2 * (0.4 + 0.2 * j),
                        y2 * (0.6 + 0.12 * j),
                        a + (50 if j % 2 else -50),
                        1.8,
                        0.5,
                        "#6EA84E",
                        "#C8E28E",
                    )
            for px, py, r in (
                (-4.0, -3.4, 1.9),
                (0.2, -5.6, 2.1),
                (4.2, -3.6, 1.9),
                (-1.6, -2.2, 1.6),
                (2.0, -1.8, 1.6),
            ):
                corolle(
                    px,
                    py,
                    r,
                    5,
                    alea.uniform(0, 72),
                    "#FFC21E",
                    "#FFF27E",
                    0.62,
                    0.0,
                    0.88,
                )
                ovale(px, py, 0.34 * r, 0.3 * r, "#F28E1E")

    # 1.8 -- Frise et drapeau --------------------------------------------------

    def frise():
        """Carreaux fleuris aux couleurs des façades."""
        remplir(rect(-1, 93.9, 102, 8), "#FFFDF4")
        remplir(rect(-1, 93.9, 102, 0.6), "#1E8EC2")
        p = 6.1
        tons = (
            ("#FF7E6E", "#FFF2D2"),
            ("#2EB8B8", "#FFF2D2"),
            ("#FFC23E", "#FFFFFF"),
            ("#3E72D2", "#FFF2D2"),
        )
        for k in range(18):
            x, (fond, clair) = -1.4 + p * k, tons[k % 4]
            remplir(rect(x + 0.2, 94.9, p - 0.4, 6), fond)
            c = x + p / 2
            for a in range(8):
                t = math.radians(45 * a)
                with repere(c, 97.6, 1, 45 * a):
                    remplir(
                        trace((0.3, 0), (1.1, -0.62, 2.2, 0), (1.1, 0.62, 0.3, 0)),
                        clair,
                    )
                if a % 2:
                    ovale(
                        c + 2.75 * math.cos(t) * 1.06,
                        97.6 + 2.35 * math.sin(t),
                        0.42,
                        0.42,
                        clair,
                    )
            ovale(c, 97.6, 0.62, 0.62, "#FFE24E" if k % 4 != 2 else "#FF7E6E")

    def drapeau():
        l, h = 21.0, 14.0
        with cadre_drapeau(15.6, 10.4):
            painter.scale(10.4 / h, 10.4 / h)
            remplir(rect(0, 0, l, h), "#418FDE")
            for k in (12, 14):
                remplir(rect(0, k * h / 18, l, h / 18), "#FBE122")
            remplir(etoile(3.1, 3.1, 2.7, 0.26, 4), "#FFFFFF")
            remplir(etoile(3.1, 3.1, 2.05, 0.26, 4), "#EF3340")

    def bandeau(x, y, l, h, couleur):
        painter.fillRect(QRectF(x, y, l, h), QColor(couleur))

    def pays_bas(l, h):
        """Drapeau des Pays-Bas."""
        for i, c in enumerate(("#AE1C28", "#FFFFFF", "#21468B")):
            bandeau(0, i * h / 3, l, h / 3 + 0.05, c)

    def drapeau_national():
        """Drapeau de l'État dont dépend le territoire, à côté du sien."""
        l, h = 15.6, 10.4
        with cadre_drapeau(l, h, 21.2):
            pays_bas(l, h)

    # 1.9 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        mer()
        kitesurf(79.0, 49.6)
        phare(92.4, 39.4, 0.78)
        plage()
        oranjestad()
        cunucu()
        divi_divi()
        prikichi(91.6, 59.4, 0.92, -1)
        prikichi(84.6, 57.4, 0.86, 1)
        figuier(96.0, 90.8, 0.94)
        terrier(43.6, 85.6)
        shoco(20.4, 88.4, 1.22)
        wanglo(4.4, 92.2, 0.92)
        wanglo(62.0, 93.0, 0.72)
        lezard(74.0, 90.4, 0.86)
        frise()
        assombrir_bords("#0E2E6E", 70)
        drapeau()
        drapeau_national()
    finally:
        painter.restore()
