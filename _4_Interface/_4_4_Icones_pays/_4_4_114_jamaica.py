################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.114 – Jamaïque                                                           #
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


def draw_jamaica_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    Fin d'après-midi en Jamaïque : un colibri à tête noire, le « doctor bird »,
    butine un gaïac en fleur au-dessus des cascades de Dunn's River. Les Blue
    Mountains bleuissent derrière une plage où un musicien rasta joue de la guitare
    près de sa case colorée ; ackees mûrs, bougainvillées et une frise aux couleurs
    du drapeau complètent le tableau.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (30.0, 31.0)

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

    def palmier(
        x,
        pied,
        hx,
        hy,
        e,
        graine,
        tons,
        tronc=("#5A3F3E", "#C98F6E"),
        jour="#E8C878",
        noix="#8A5A36",
    ):
        """Cocotier : stipe courbe annelé, palmes retombantes, noix."""
        axe = lisser([(x, pied), (x + (hx - x) * 0.25, (pied + hy) / 2), (hx, hy)], 9)
        remplir(ruban(axe, (0.75 * e, 0.42 * e)), tronc[0])
        remplir(ruban(axe, (0.75 * e, 0.42 * e), -1, -0.2), tronc[1])
        anneaux = QPainterPath()
        for px, py in axe[1::2]:
            anneaux.moveTo(px - 0.5 * e, py)
            anneaux.lineTo(px + 0.5 * e, py + 0.12)
        trait(anneaux, rgba(tronc[0], 170), 0.14)
        alea = random.Random(graine)
        for dx, dy in (
            (-7, 3.4),
            (-7.4, -1),
            (-4.4, -4.4),
            (0.4, -5.4),
            (4.8, -4.2),
            (7.6, -0.6),
            (6.6, 3.8),
            (-3, 5.2),
            (3.4, 5.6),
        ):
            nervure = trace(
                (hx, hy),
                (
                    hx + dx * e * 0.5,
                    hy + min(0, dy) * e - 2.8 * e,
                    hx + dx * e,
                    hy + dy * e,
                ),
                ferme=False,
            )
            couleur = alea.choice(tons)
            n = 15 if detail else 8
            folioles = (QPainterPath(), QPainterPath())
            for i in range(1, n):
                p = nervure.pointAtPercent(i / n)
                for s in (0, 1):
                    folioles[s].moveTo(p)
                    folioles[s].lineTo(
                        p.x() + (2 * s - 1) * 0.8 * e + dx * 0.08 * e,
                        p.y() + 2.1 * e * (1 - i / n * 0.45),
                    )
            trait(folioles[0], couleur, 0.36 * e)
            trait(folioles[1], mix(couleur, jour, 0.4), 0.36 * e)
            trait(nervure, mix(couleur, jour, 0.5), 0.26 * e)
        if noix:
            for ox, oy in ((-0.7, 0.6), (0.6, 0.8), (0, 1.3)):
                ovale(hx + ox * e, hy + oy * e, 0.62 * e, 0.68 * e, noix)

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

    # 1.2 -- Ciel, mer et Blue Mountains ---------------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 62),
            degrade(0, 0, 0, 58, "#1E4EB8", "#2EA2D8", "#8EE0D2", "#FFE48E", "#FFAE5E"),
        )
        halo(*SOLEIL, 48, 34, "#FFF6AE", 235)
        rayons(*SOLEIL, 34, 118, "#FFFCD2", 48)
        ovale(*SOLEIL, 6.0, 6.0, "#FFFEEA")
        alea = random.Random(1962)
        for x, y, l, h in ((44, 9, 12, 2.9), (10, 25, 9, 2.0), (92, 30, 10, 2.2)):
            nuage(x, y, l, h, "#FFFFFF", "#FFECC4", "#7EB8DA", alea, 28)

    def blue_mountains():
        for pts, tons, y in (
            (
                [
                    (19, 59.4),
                    (27, 56.4),
                    (36, 51.4),
                    (46, 47.4),
                    (56, 40.6),
                    (66, 36.0),
                    (76, 38.4),
                    (90, 33.6),
                    (104, 37),
                ],
                ("#6E8EDA", "#7EA8E2", "#B4D6EA"),
                36,
            ),
            (
                [
                    (28, 59.8),
                    (36, 57.4),
                    (46, 53.0),
                    (56, 49.4),
                    (66, 45.4),
                    (76, 48),
                    (88, 43.4),
                    (104, 46),
                ],
                ("#3E6EBE", "#4E92C4", "#8EC8D2"),
                45,
            ),
            (
                [
                    (35, 60.4),
                    (43, 58.6),
                    (52, 55.2),
                    (62, 53.0),
                    (74, 55),
                    (88, 51.6),
                    (104, 53),
                ],
                ("#2E6E8E", "#3E9288", "#5EB888"),
                53,
            ),
        ):
            crete = lisser(pts, 6)
            forme = trace(*crete, (104, 61), (pts[0][0], 61))
            remplir(forme, degrade(0, y, 0, 61, *tons))
            with decoupe(forme):
                for k in range(1, len(pts) - 1):  # versants à l'ombre et arêtes claires
                    x, yy = pts[k]
                    remplir(
                        trace(
                            (x, yy - 1),
                            (x + 1.6, yy + 5, x + 6.4, 62),
                            (x + 13, 62),
                            (x + 9, yy + 4, x, yy - 1),
                        ),
                        rgba(tons[0], 95),
                    )
                    courbe(
                        x,
                        yy,
                        x - 1.6,
                        yy + 5,
                        x - 6.4,
                        yy + 11,
                        rgba("#F2FFF0", 70),
                        0.5,
                    )
                    courbe(
                        x + 4,
                        yy + 1.4,
                        x + 3.6,
                        yy + 5,
                        x - 0.6,
                        yy + 9,
                        rgba("#F2FFF0", 45),
                        0.4,
                    )
        halo(66, 58, 40, 3.6, "#F2FFE9", 120)

    def mer():
        alea = random.Random(65)
        remplir(
            rect(-1, 54.6, 70, 26),
            degrade(0, 54, 0, 78, "#FFE7A0", "#6EDCCE", "#1EB4C8", "#1484B4"),
        )
        reflets(SOLEIL[0], 55, 74, ("#FFFFFF", "#FFF4B4", "#FFDE86"), alea, 180, 1.6)
        vagues(55.6, 75, ("#FFFFFF", "#CFF9F0", "#1890B4"), alea, 170, -1, 68)
        voilier(41, 60.0, 0.6, "#FFFFFF", "#FED100", "#C8263A", "#FFFFFF")

    # 1.3 -- Cascades de Dunn's River ------------------------------------------

    def cascades():
        """Terrasses de travertin où l'eau rebondit de coussin en coussin."""
        alea = random.Random(180)
        berge = trace(
            (50, 97),
            (53.0, 88),
            (54, 79),
            (54.6, 72),
            (58, 66),
            (60, 60),
            (68, 55.6),
            (82, 53.6),
            (102, 53),
            (102, 97),
        )
        remplir(berge, degrade(0, 53, 0, 95, "#3EA05E", "#1E7450", "#0E4E44"))
        with decoupe(berge):
            for _ in range(nombre(330)):
                x, y = alea.uniform(54, 101), alea.uniform(54, 95)
                r = alea.uniform(0.8, 1.7)
                courbe(
                    x - r,
                    y + 0.6,
                    x,
                    y - r,
                    x + r,
                    y + 0.6,
                    alea.choice(("#5EBE5E", "#1E7E4E", "#A8E06E", "#0E5E48")),
                    0.6,
                )
        # Chaque rang : gauche, droite, hauteur, nombre de coussins
        rangs = (
            (74.0, 82.0, 59.4, 1),
            (70.6, 83.0, 63.0, 2),
            (69.6, 86.8, 67.2, 2),
            (66.4, 87.0, 71.6, 3),
            (65.6, 90.6, 76.2, 3),
            (62.0, 90.4, 80.8, 4),
            (59.6, 93.4, 85.6, 4),
        )
        for x1, x2, y, n in rangs:
            pas = (x2 - x1) / n
            for i in sorted(range(n), key=lambda k: (k * 7 + n) % 5):
                cx = x1 + pas * (i + 0.5) + alea.uniform(-0.5, 0.5)
                cy = y + alea.uniform(-0.9, 0.9)
                r = pas * alea.uniform(0.54, 0.68)
                h = alea.uniform(5.0, 6.2)
                pente = alea.uniform(-0.3, 0.6)
                pierre = trace(
                    (cx - r, cy + h),
                    (cx - r * 1.12, cy, cx - r * 0.66, cy - 0.5),
                    (cx - r * 0.1, cy - 1.0 - pente, cx + r * 0.66, cy - 0.5),
                    (cx + r * 1.12, cy, cx + r, cy + h),
                )
                remplir(
                    pierre,
                    degrade(cx - r, 0, cx + r, 0, "#F2D8AC", "#C49E7A", "#7E6666"),
                )
                nappe = trace(
                    (cx - r * 0.78, cy + h),
                    (cx - r * 0.98, cy + 0.3, cx - r * 0.6, cy - 0.3),
                    (cx - r * 0.1, cy - 0.7 - pente, cx + r * 0.6, cy - 0.3),
                    (cx + r * 0.98, cy + 0.3, cx + r * 0.78, cy + h),
                )
                remplir(
                    nappe,
                    degrade(0, cy - 1, 0, cy + h, "#FFFFFF", "#E2FAFA", "#8EDCE6"),
                )
                filets = max(4, nombre(int(r * 5)))
                for k in range(filets):  # filets qui suivent l'arrondi
                    t = -0.9 + 1.8 * k / (filets - 1)
                    courbe(
                        cx + r * 0.62 * t,
                        cy - 0.1,
                        cx + r * 0.93 * t,
                        cy + 0.6,
                        cx + r * 0.82 * t,
                        cy + h * alea.uniform(0.4, 0.98),
                        rgba(("#5EC4D8", "#FFFFFF", "#A8E6EE")[k % 3], 210),
                        alea.uniform(0.18, 0.42),
                    )
                if i:  # rochers émergeant entre deux nappes
                    rocher(
                        x1 + pas * i,
                        y + 3.4,
                        1.1,
                        0.95,
                        "#F6DEB4",
                        "#B8907A",
                        "#6E5662",
                        alea,
                    )
            halo((x1 + x2) / 2, y + 4.9, (x2 - x1) * 0.52, 0.9, "#FFFFFF", 200)
        for x, y, r in (
            (72.4, 60.4, 2.3),
            (69.4, 65.0, 2.5),
            (66.0, 70.0, 2.6),
            (63.2, 75.6, 2.8),
            (60.0, 81.0, 2.9),
            (57.4, 86.6, 3.0),
            (84.4, 59.6, 2.5),
            (86.6, 64.6, 2.7),
            (89.6, 70.0, 2.9),
            (92.6, 75.8, 3.0),
            (93.8, 81.6, 3.1),
            (97.0, 87.4, 3.4),
        ):
            feuillu(x, y, r, r * 0.86, "#0E5E48", "#2E9A56", "#A8E06E", alea, 0.5)
        bassin = trace(
            (44, 97), (47, 91.4, 58, 89.8), (76, 88.2, 92, 90.4), (99, 91.8, 100, 97)
        )
        remplir(bassin, degrade(0, 89, 0, 96, "#C4FAF2", "#3EC8CE", "#148EA8"))
        with decoupe(bassin):
            vagues(90.4, 96, ("#FFFFFF", "#A8F2EC", "#1494AC"), alea, 60, 44, 100)
        halo(76, 90.2, 18, 1.4, "#FFFFFF", 235)

    # 1.4 -- Plage, case et musicien -------------------------------------------

    def plage():
        alea = random.Random(876)
        remplir(
            trace(
                (-2, 74),
                (12, 70.0, 28, 71.6),
                (42, 73.6, 54, 71.8),
                (62, 72),
                (62, 97),
                (-2, 97),
            ),
            degrade(0, 70, 0, 95, "#FFF4C8", "#FBDD94", "#E2B26A"),
        )
        courbe(-2, 74.2, 14, 69.8, 28, 71.6, rgba("#FFFFFF", 230), 0.95)
        courbe(28, 71.6, 42, 73.6, 55, 71.7, rgba("#FFFFFF", 230), 0.95)
        for _ in range(nombre(90)):
            x, y = alea.uniform(-1, 52), alea.uniform(74, 94)
            ovale(x, y, 0.3, 0.14, rgba(alea.choice(("#FFFFFF", "#C8924E")), 170))

    def case(x, base, e):
        with repere(x, base, e):
            ovale(1, 0.4, 12, 1.1, rgba("#8E6A3E", 130))
            for px in (-7.6, -2.6, 2.6, 7.6):
                ligne(px, -2.0, px, 0.4, "#6E4A3A", 0.7)
            remplir(
                rect(-8.6, -10.4, 17.2, 8.6),
                degrade(-8.6, 0, 8.6, 0, "#5EE2C8", "#2EBEA8", "#148A8E"),
            )
            for k in range(8):
                ligne(
                    -8.6,
                    -9.4 + 1.05 * k,
                    8.6,
                    -9.4 + 1.05 * k,
                    rgba("#0E6E72", 110),
                    0.15,
                )
            for px in (-5.4, 5.4):
                remplir(rect(px - 1.7, -8.4, 3.4, 3.8), "#FFF6D2")
                remplir(rect(px - 1.3, -8.0, 2.6, 3.0), "#2A4E72")
                for s in (-1, 1):
                    remplir(rect(px + s * 2.35 - 0.65, -8.4, 1.3, 3.8), "#F2503E")
            remplir(rect(-1.5, -8.4, 3.0, 6.6), "#FED100")
            remplir(rect(-1.1, -8.0, 2.2, 6.2), "#C8263A")
            ovale(0.7, -4.8, 0.2, 0.2, "#FED100")
            remplir(
                trace((-10.6, -9.8), (-7.0, -15.4), (7.0, -15.4), (10.6, -9.8)),
                degrade(-10, 0, 10, 0, "#FF8E5E", "#E2463E", "#9E2244"),
            )
            for k in range(15):
                ligne(
                    -6.8 + 0.97 * k,
                    -15.4,
                    -10.2 + 1.46 * k,
                    -9.8,
                    rgba("#7E1A36", 120),
                    0.17,
                )
            remplir(rect(-9.4, -2.2, 18.8, 0.7), "#FFF6D2")
            for px in (-9.2, -4.6, 4.6, 9.2):
                ligne(px, -10, px, -2, "#FFF6D2", 0.42)
            for k in range(3):
                remplir(
                    rect(-2.0 - 0.3 * k, -1.7 + 0.7 * k, 4.0 + 0.6 * k, 0.62), "#E2B878"
                )
            for k, c in enumerate(("#007749", "#FED100", "#C8263A")):  # fanions
                for j in range(4):
                    px = -7.6 + 1.5 * (k + 3 * j) + (0.6 if j > 1 else 0)
                    if abs(px) < 9:
                        remplir(
                            trace((px - 0.6, -10.2), (px + 0.6, -10.2), (px, -8.9)), c
                        )

    def musicien(x, y, e):
        """Guitariste coiffé d'un bonnet de laine, dreadlocks au vent."""
        peau, ombre = "#7E4A30", "#54303A"
        alea = random.Random(77)
        with repere(x, y, e):
            halo(0, 0.4, 9, 1.2, "#8E5E36", 200)
            # Tambour servant de siège
            remplir(
                trace(
                    (-3.8, -9.4),
                    (-3.2, -4.6, -3.8, 0),
                    (0, 0.9, 3.8, 0),
                    (3.2, -4.6, 3.8, -9.4),
                ),
                degrade(-3.8, 0, 3.8, 0, "#D9925A", "#A85E3A", "#6E3A32"),
            )
            for k, c in enumerate(("#C8263A", "#FED100", "#007749")):
                courbe(
                    -3.7 + 0.05 * k,
                    -1.8 - 0.9 * k,
                    0,
                    -0.9 - 0.9 * k,
                    3.7 - 0.05 * k,
                    -1.8 - 0.9 * k,
                    c,
                    0.8,
                )
            ovale(0, -9.4, 3.9, 0.95, "#FFF0D2")
            for pts, c in (
                ([(1.6, -10.4), (8.6, -10.2), (7.6, -1.2)], "#3E62A8"),
                ([(-1.6, -10.2), (-7.0, -8.4), (-6.0, -1.0)], "#5E86CE"),
            ):
                axe = lisser(pts, 9)
                pinceau = degrade(0, -11, 0, -1, c, mix(c, "#1A2050", 0.4))
                ovale(pts[0][0], pts[0][1] + 0.1, 2.2, 1.7, pinceau)
                remplir(ruban(axe, (3.4, 3.0, 2.2)), pinceau)
                px, py = pts[2]
                remplir(
                    trace(
                        (px - 1.0, py - 0.4),
                        (px + 1.0, py - 0.4),
                        (px + 1.2, py + 0.9),
                        (px - 2.6, py + 1.2),
                        (px - 2.4, py + 0.4),
                    ),
                    peau,
                )
            torse = trace(
                (-3.6, -21.4),
                (0, -22.6, 3.6, -21.4),
                (3.6, -15, 3.2, -9.6),
                (0, -8.6, -3.2, -9.6),
                (-3.6, -15, -3.6, -21.4),
            )
            remplir(torse, "#007749")
            with decoupe(torse):
                remplir(rect(-4, -17.6, 8, 2.6), "#FED100")
                remplir(rect(-4, -15.0, 8, 2.6), "#C8263A")
                remplir(rect(-4, -12.4, 8, 5), "#241E22")
                halo(2.8, -15, 2, 8, "#1A1020", 110)
            remplir(rect(-0.95, -24, 1.9, 2.6), ombre)
            for k in range(18):  # dreadlocks
                t = -1 + 2 * k / 17
                px = 2.2 * t
                courbe(
                    px,
                    -27.4,
                    px * 1.7 + 0.8,
                    -24.0,
                    px * 1.75 + 0.6 + alea.uniform(-0.4, 0.4),
                    -18.8 - 1.8 * (1 - abs(t)) + alea.uniform(-0.8, 0.8),
                    ("#2A1A20", "#4E3230")[k % 2],
                    0.62,
                )
            visage = trace(
                (-2.2, -26.8),
                (-2.2, -23.6, 0, -22.8),
                (2.2, -23.6, 2.2, -26.8),
                (2.2, -29.2, 0, -29.2),
                (-2.2, -29.2, -2.2, -26.8),
            )
            remplir(visage, degrade(-2.2, 0, 2.2, 0, "#A86A46", peau, ombre))
            for s in (-0.9, 0.9):
                courbe(s - 0.45, -26.4, s, -26.0, s + 0.45, -26.4, "#140C10", 0.27)
                courbe(s - 0.5, -27.4, s, -27.8, s + 0.5, -27.4, "#140C10", 0.27)
            courbe(0.05, -26.0, 0.45, -25.3, -0.1, -25.2, ombre, 0.22)
            remplir(
                trace(
                    (-0.95, -24.7), (0, -23.7, 0.95, -24.7), (0, -24.4, -0.95, -24.7)
                ),
                "#FFFFFF",
            )
            remplir(
                trace(
                    (-0.7, -23.6),
                    (0, -23.9, 0.7, -23.6),
                    (0.4, -21.8, 0, -21.6),
                    (-0.4, -21.8, -0.7, -23.6),
                ),
                "#2A1A20",
            )
            bonnet = trace(
                (-2.7, -27.6),
                (-4.0, -32.8, 0.6, -33.4),
                (4.6, -33.0, 2.8, -27.6),
                (0, -28.6, -2.7, -27.6),
            )
            remplir(bonnet, "#007749")
            with decoupe(bonnet):
                for k, c in enumerate(
                    ("#C8263A", "#FED100", "#007749", "#FED100", "#C8263A")
                ):
                    courbe(
                        -4.4,
                        -28.0 - 1.2 * k,
                        0,
                        -29.4 - 1.2 * k,
                        4.6,
                        -28.0 - 1.2 * k,
                        c,
                        1.25,
                    )
            # Guitare
            with repere(-0.4, -12.8, 1, -20):
                caisse = trace(
                    (-7.0, 0),
                    (-7.0, -3.4, -3.6, -3.4),
                    (-1.6, -3.4, -0.6, -2.0),
                    (0.6, -2.6, 2.0, -2.5),
                    (4.4, -2.2, 4.4, 0),
                    (4.4, 2.2, 2.0, 2.5),
                    (0.6, 2.6, -0.6, 2.0),
                    (-1.6, 3.4, -3.6, 3.4),
                    (-7.0, 3.4, -7.0, 0),
                )
                remplir(caisse, radial(-3, -1, 8, "#FFD98E", "#E9A04E", "#A85E30"))
                trait(caisse, "#6E3626", 0.32)
                ovale(-0.4, 0, 1.15, 1.15, "#3A1E22")
                remplir(rect(4.0, -0.5, 10.6, 1.0), "#6E3A2A")
                remplir(rect(14.2, -0.85, 2.8, 1.7), "#4E2A26")
                for d in (-0.3, -0.1, 0.1, 0.3):
                    ligne(-4.8, d, 15.4, d, "#FFFBEA", 0.09)
                for k in range(6):
                    ligne(5.4 + 1.4 * k, -0.5, 5.4 + 1.4 * k, 0.5, "#F6DCA8", 0.12)
                remplir(rect(-5.2, -1.0, 0.7, 2.0), "#6E3626")
            for pts in (
                [(-3.4, -20.4), (-7.0, -16.0), (-2.8, -11.6)],
                [(3.4, -20.4), (8.0, -17.6), (8.4, -15.8)],
            ):
                remplir(
                    ruban(lisser(pts[:2] + [pts[2]], 8), (2.2, 1.9, 1.3)),
                    degrade(0, -21, 0, -11, "#A86A46", peau),
                )
                ovale(*pts[2], 1.0, 0.85, peau)
            for s, px in ((-1, -3.4), (1, 3.4)):
                remplir(
                    trace(
                        (px - s * 0.6, -21.6),
                        (px + s * 1.0, -20.8),
                        (px + s * 1.9, -18.2),
                        (px - s * 0.2, -17.4),
                    ),
                    "#007749",
                )

    def note(x, y, e, c):
        with repere(x, y, e, 8):
            ovale(0, 0, 1.0, 0.75, c)
            ligne(0.85, -0.1, 0.85, -4.0, c, 0.32)
            remplir(
                trace((0.7, -4.0), (2.2, -3.4, 2.2, -1.6), (1.7, -2.7, 0.7, -2.9)), c
            )

    # 1.5 -- Colibri, gaïac et ackees ------------------------------------------

    def gaiac():
        """Rameau de lignum vitae : fleurs bleu mauve à cinq pétales."""
        branche(
            [(103, 9), (95, 14), (88, 15.6), (80, 19)],
            (1.8, 1.2, 0.8, 0.4),
            "#4E3E3A",
            "#8E7460",
            "#D2B88E",
            3,
        )
        branche(
            [(103, 34), (97, 32), (92, 32.6)],
            (1.2, 0.9, 0.4),
            "#4E3E3A",
            "#8E7460",
            "#D2B88E",
            5,
        )
        for x, y, a in (
            (96, 13.4, -130),
            (91.6, 15, 70),
            (86, 16.4, -100),
            (81, 18.6, 140),
            (99, 11, 60),
            (80.6, 18.8, 210),
            (97, 32, -60),
            (93, 32.4, 150),
            (99.4, 33, 70),
            (92.4, 32.6, 215),
        ):
            for d in (1.4, 3.4):
                px, py = x + d * math.cos(math.radians(a)), y + d * math.sin(
                    math.radians(a)
                )
                for s in (-1, 1):
                    with repere(px, py, 1, a + s * 62):
                        remplir(
                            trace(
                                (0, 0),
                                (1.0, -1.3, 2.6, -0.5),
                                (3.0, 0.4, 2.2, 1.0),
                                (1.0, 1.3, 0, 0),
                            ),
                            degrade(0, -1, 0, 1, "#A8E07E", "#2E8E52"),
                        )
                        ligne(0.2, 0, 2.4, 0.2, rgba("#E2FAC4", 170), 0.13)
        for x, y, r in (
            (90.0, 12.6, 2.1),
            (86.0, 19.2, 2.0),
            (83.0, 15.6, 1.8),
            (96.4, 17.6, 2.0),
            (94.6, 29.6, 1.9),
            (98.6, 28.6, 1.8),
            (95.8, 35.2, 1.7),
            (78.6, 20.6, 1.7),
        ):
            corolle(x, y, r, 5, 12 * x, "#7E8EF2", "#D2C8FF", 0.42, 0.05)
            for k in range(8):
                a = math.tau * k / 8
                ligne(
                    x,
                    y,
                    x + r * 0.42 * math.cos(a),
                    y + r * 0.42 * math.sin(a),
                    "#FFFFFF",
                    0.13,
                )
                ovale(
                    x + r * 0.45 * math.cos(a),
                    y + r * 0.45 * math.sin(a),
                    0.2,
                    0.2,
                    "#FFD23E",
                )

    def colibri(x, y, e):
        """Trochilus polytmus : gorge d'émeraude, bec rouge, deux longs brins."""
        nuit, vert, clair = "#161428", "#0E9A62", "#7EF2A4"
        with repere(x, y, e):
            for k, (cx, cy, fx, fy) in enumerate(
                ((-15.0, 13.0, -13.6, 29.0), (-19.0, 10.6, -22.4, 24.6))
            ):  # brins de la queue
                axe = lisser(
                    [(-6.0, 4.4), (cx * 0.72, cy * 0.72), (cx, cy + 4), (fx, fy)], 12
                )
                remplir(ruban(axe, (1.0, 0.62, 0.62, 0.8)), (nuit, "#2E2A4A")[k])
                for i in range(4, len(axe) - 2, 2):
                    qx, qy = axe[i]
                    courbe(
                        qx,
                        qy,
                        qx + 0.3,
                        qy + 0.4,
                        qx + 0.62 * (-1) ** i,
                        qy + 0.7,
                        nuit,
                        0.2,
                    )
            # Aile arrière
            for k in range(11):
                plume(
                    -0.6 - 0.2 * k,
                    -3.0,
                    -128 + 7.2 * k,
                    17.6 - 0.9 * k,
                    1.1,
                    rgba(("#4E4A72", "#6E6A96")[k % 2], 200),
                    rgba("#C4C0E6", 120),
                )
            corps = trace(
                (6.0, -7.0),
                (3.4, -9.6, -1.6, -6.4),
                (-6.6, -2.2, -7.8, 3.4),
                (-7.4, 6.6, -4.4, 6.0),
                (2.4, 3.6, 5.6, -1.0),
                (7.6, -4.4, 6.0, -7.0),
            )
            remplir(corps, degrade(-3, -6, 5, 3, "#0A6E52", vert, "#3ED27E", clair))
            with decoupe(corps):
                for j in range(9):  # écailles irisées
                    for i in range(8):
                        px, py = (
                            5.6 - 1.55 * j + 0.72 * i - 1.0,
                            -7.4 + 1.3 * j + 0.95 * i - 1.4,
                        )
                        courbe(
                            px - 0.6,
                            py - 0.1,
                            px - 0.1,
                            py + 0.8,
                            px + 0.7,
                            py + 0.3,
                            rgba(("#B4FFC4", "#0A5E4A", "#5EF2B4")[(i + j) % 3], 170),
                            0.27,
                        )
                halo(1.6, -0.6, 3.4, 2.6, "#D9FFB4", 120)
            for k in range(7):
                plume(
                    -4.4 + 0.3 * k,
                    3.4 + 0.2 * k,
                    122 + 6 * k,
                    6.4,
                    0.7,
                    (nuit, "#2E2A4A")[k % 2],
                )
            # Tête noire à deux huppes
            tete = trace(
                (2.0, -8.4),
                (2.6, -13.4, 7.0, -13.2),
                (10.8, -12.8, 10.8, -9.6),
                (10.2, -6.4, 6.4, -5.8),
                (2.6, -5.6, 2.0, -8.4),
            )
            remplir(tete, degrade(2, -13, 9, -6, "#3E3A5E", nuit))
            for a, l in ((158, 6.4), (172, 5.8), (146, 5.0)):
                plume(4.0, -11.0, a, l, 0.62, nuit)
            for k in range(6):
                courbe(
                    5.4 + 0.7 * k,
                    -6.0 - 0.1 * k,
                    5.4 + 0.7 * k,
                    -4.9,
                    6.2 + 0.7 * k,
                    -4.7 - 0.24 * k,
                    clair,
                    0.42,
                )
            remplir(
                trace(
                    (10.4, -11.0), (15.6, -11.8, 21.0, -10.9), (15.6, -10.4, 10.6, -9.4)
                ),
                degrade(10, 0, 21, 0, "#FF5E4E", "#C8202E", "#3A1428"),
            )
            ovale(8.0, -10.2, 0.85, 0.85, "#0A0812")
            ovale(8.3, -10.5, 0.3, 0.3, "#FFFFFF")
            # Aile avant
            for k in range(13):
                plume(
                    -0.6 + 0.3 * k,
                    -4.6 + 0.2 * k,
                    -110 + 7.4 * k - 40,
                    21.0 - 0.95 * k,
                    1.3,
                    (nuit, "#3A3660")[k % 2],
                    rgba("#A8A4DA", 130),
                )
            for k in range(7):
                plume(
                    -0.4 + 0.7 * k,
                    -4.4 + 0.24 * k,
                    -142 + 9 * k,
                    6.6,
                    1.1,
                    ("#0E8A5E", "#3EC87E")[k % 2],
                    rgba("#D2FFD2", 130),
                )

    def ackee():
        branche(
            [(-3, 86), (3, 84.6), (9, 86.4)],
            (1.4, 1.0, 0.5),
            "#5E3E36",
            "#9A6E52",
            "#D9B07E",
            2,
        )
        for x, y, a, l in (
            (1, 85, -70, 7.4),
            (4, 84.8, -28, 7.6),
            (8.4, 86, 24, 6.4),
            (0, 85.6, 100, 6.4),
            (6.4, 85.4, -110, 6.4),
        ):
            feuille(x, y, a, l, 1.35, "#1E8A4E", "#A8E07E")
        for x, y, r, ouvert in ((3.4, 90.0, 3.3, True), (10.4, 90.6, 2.7, False)):
            ligne(x, y - r, x - 0.4, y - r - 1.6, "#5E3E36", 0.42)
            for k in (-1, 1, 0):
                c = ("#F2463E", "#FF7A4E", "#E2303E")[k + 1]
                remplir(
                    trace(
                        (x + k * r * 0.42, y - r),
                        (
                            x + k * r * 0.42 + r * 0.8,
                            y - r * 0.2,
                            x + k * r * 0.36 + r * 0.1,
                            y + r,
                        ),
                        (
                            x + k * r * 0.42 - r * 0.8,
                            y - r * 0.2,
                            x + k * r * 0.42,
                            y - r,
                        ),
                    ),
                    degrade(x - r, y - r, x + r, y + r, "#FFB46E", c, "#A8182E"),
                )
            if ouvert:  # trois loges béantes, chair crème et graine noire
                for a in (-96, 18, 146):
                    with repere(x, y + 0.2, 1, a):
                        remplir(
                            trace(
                                (-0.4, 0),
                                (0.6, -1.9, 2.4, -1.4),
                                (3.5, 0, 2.4, 1.4),
                                (0.6, 1.9, -0.4, 0),
                            ),
                            degrade(0, -1.6, 0, 1.6, "#FF8A56", "#C8263A"),
                        )
                        ovale(1.25, 0, 1.15, 0.95, "#FFF2B4")
                        ovale(0.9, -0.25, 0.5, 0.3, "#FFFFFF")
                        ovale(2.45, 0, 0.58, 0.68, "#161018")
                        ovale(2.6, -0.24, 0.16, 0.16, "#FFFFFF")

    def frise():
        remplir(rect(-1, 94.2, 102, 7), "#1A1614")
        remplir(rect(-1, 94.2, 102, 0.55), "#FED100")
        remplir(rect(-1, 99.7, 102, 0.5), "#FED100")
        for i in range(12):
            x = 9.0 * i - 1.0
            for k in range(3):
                c = ("#007749", "#FED100", "#C8263A")[k]
                remplir(
                    trace(
                        (x + 0.9 * k, 95.2),
                        (x + 2.6 + 0.9 * k, 97.2),
                        (x + 0.9 * k, 99.2),
                        (x + 0.75 + 0.9 * k, 99.2),
                        (x + 3.35 + 0.9 * k, 97.2),
                        (x + 0.75 + 0.9 * k, 95.2),
                    ),
                    c,
                )
            cx = x + 6.9
            for k in range(12):
                with repere(cx, 97.2, 1, 30 * k):
                    remplir(trace((0.95, -0.24), (1.9, 0), (0.95, 0.24)), "#FED100")
            ovale(cx, 97.2, 0.9, 0.9, ("#007749", "#C8263A")[i % 2])
            ovale(cx, 97.2, 0.36, 0.36, "#FED100")

    # 1.6 -- Drapeau -----------------------------------------------------------

    def drapeau():
        l, h = 22.0, 11.0
        with cadre_drapeau(l, h):
            painter.fillRect(QRectF(0, 0, l, h), QColor("#007749"))
            for s in (0, l):
                remplir(trace((s, 0), (l / 2, h / 2), (s, h)), "#1A1614")
            for a, b in (
                ((-l * 0.1, -h * 0.1), (l * 1.1, h * 1.1)),
                ((-l * 0.1, h * 1.1), (l * 1.1, -h * 0.1)),
            ):
                ligne(*a, *b, "#FFB81C", h / 6)

    # 1.7 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        mer()
        blue_mountains()
        volee(((20, 42, 0.6), (16, 44, 0.45), (50, 28, 0.5)), "#2E5E8E")
        plage()
        case(13.4, 77.4, 0.78)
        palmier(28.6, 77.0, 31.6, 47.4, 0.9, 5, ("#0E7E4E", "#2EA85A", "#6ECB5E"))
        cascades()
        musicien(33.6, 91.6, 0.98)
        for x, y, e, c in (
            (46.4, 66, 0.72, "#FED100"),
            (49.6, 61, 0.6, "#FFFFFF"),
            (44.0, 57.6, 0.52, "#C8263A"),
        ):
            note(x, y, e, c)
        gaiac()
        colibri(66.4, 33.4, 0.94)
        ackee()
        frise()
        assombrir_bords("#0E2A5E", 80)
        drapeau()
    finally:
        painter.restore()
