################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.184 – Îles Pitcairn                                                      #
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


def draw_pitcairn_islands_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    La Bounty, toutes voiles dehors, arrive devant les falaises de Pitcairn, où
    ses mutins se cachèrent en 1790. Une longue barque affronte les rouleaux de
    Bounty Bay sous les maisons d'Adamstown. Au premier plan, l'ancre du navire,
    une fauvette de Pitcairn, qui ne vit que sur cette île, et des hibiscus.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (30.0, 30.0)
    HORIZON = 48.0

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

    def plumes(axe_1, axe_2, rangs, n, angle, l, w, couleurs, rachis=None):
        """
        Rangées de plumes imbriquées entre deux lignes (listes de points) ; le premier
        rang est posé en dernier, comme sur une aile.
        """
        a1, a2 = lisser(axe_1, 8), lisser(axe_2, 8)
        for r in range(rangs - 1, -1, -1):
            t = r / max(1, rangs - 1)
            c = mix(couleurs[0], couleurs[1], t)
            for i in range(n):
                s = (i + 0.5 * (r % 2)) / n
                x1, y1 = a1[min(len(a1) - 1, int(s * (len(a1) - 1)))]
                x2, y2 = a2[min(len(a2) - 1, int(s * (len(a2) - 1)))]
                plume(
                    x1 + (x2 - x1) * t,
                    y1 + (y2 - y1) * t,
                    angle(s, t) if callable(angle) else angle,
                    l,
                    w,
                    c if (i + r) % 2 else mix(c, couleurs[2], 0.28),
                    rachis,
                )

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

    # 1.2 -- Ciel --------------------------------------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, HORIZON + 1),
            degrade(
                0, 0, 0, HORIZON, "#17489E", "#4A8ACF", "#A9CDE0", "#FFE2AE", "#FFC98E"
            ),
        )
        halo(*SOLEIL, 50, 34, "#FFF3C8", 235)
        rayons(*SOLEIL, 28, 110, "#FFFFFF", 32)
        ovale(*SOLEIL, 4.8, 4.8, "#FFFFF0")
        alea = random.Random(1790)
        for x, y, l, h in (
            (45, 12, 11, 4.0),
            (86, 12, 15, 5.0),
            (8, 42, 12, 4.8),
            (52, 43, 10, 3.6),
            (33, 45, 8, 2.4),
        ):
            nuage(x, y, l, h, "#FFFFFF", "#FFE9C4", "#A4B4D4", alea, 32)

    def mer():
        alea = random.Random(4)
        remplir(
            rect(-1, HORIZON, 102, 54),
            degrade(
                0,
                HORIZON,
                0,
                100,
                "#8EC4D4",
                "#2F8AB9",
                "#12609E",
                "#0C3E78",
                "#0A2C5A",
            ),
        )
        vagues(HORIZON, 90, ("#FFFFFF", "#7EC9DC", "#0A3A74"), alea, 360)
        reflets(
            SOLEIL[0],
            HORIZON + 0.5,
            76,
            ("#FFFFF0", "#FFF0B4", "#FFD98A"),
            alea,
            130,
            10,
        )

    # 1.3 -- L'île -------------------------------------------------------------

    def ile():
        alea = random.Random(9)
        profil = lisser(
            [
                (56, 50),
                (59, 43),
                (63, 38),
                (66, 30),
                (71, 26),
                (76, 21),
                (82, 19.6),
                (88, 23),
                (94, 24),
                (103, 29),
            ],
            8,
        )
        ile_ = trace(*profil, (103, 66), (74, 66), (60, 57), (55, 51))
        remplir(
            ile_, degrade(56, 0, 102, 0, "#A9824E", "#8E9A4A", "#4E7E46", "#2A5A46")
        )
        with decoupe(ile_):
            # Falaises volcaniques et vallons
            for k in range(15):
                x = 58 + k * 3.1
                y = min(p[1] for p in profil if abs(p[0] - x) < 1.6) + alea.uniform(
                    3, 8
                )
                axe = zigzag(x, y, x + alea.uniform(-4, 1), 60, 8, 1.0, alea)
                remplir(ruban(axe, (0.4, 1.7, 2.4, 1.4)), rgba("#7E4A34", 190))
                remplir(
                    ruban(axe, (0.4, 1.7, 2.4, 1.4), 0.1, 1.0), rgba("#E2A06A", 170)
                )
            for _ in range(nombre(210)):
                x, y = alea.uniform(57, 102), alea.uniform(20, 48)
                ovale(
                    x,
                    y,
                    alea.uniform(0.5, 1.5),
                    alea.uniform(0.35, 0.9),
                    rgba(
                        alea.choice(("#3E7E46", "#7EB04E", "#1F5A44", "#B9CC6A")), 210
                    ),
                )
            remplir(
                trace((55, 53), (70, 50, 80, 58), (103, 60), (103, 68), (55, 68)),
                degrade(0, 50, 0, 66, "#8E5A44", "#4A3240"),
            )
        for i in range(20):  # crête boisée
            x = 66 + i * 1.9
            y = min(p[1] for p in profil if abs(p[0] - x) < 1.4)
            feuillu(x, y + 0.3, 1.8, 1.2, "#2A6446", "#4F944E", "#C9DC7A", alea, 0.5)
        # Adamstown et la colline de la Difficulté
        for x, y, l, c in (
            (72.4, 37.6, 3.0, "#C8443A"),
            (77.4, 35.4, 3.2, "#3E8EB4"),
            (82.6, 38.2, 3.4, "#C8443A"),
            (87.6, 35.8, 3.0, "#5E9A5A"),
            (92.6, 38.4, 3.4, "#C8443A"),
            (80, 42.2, 3.0, "#E2A23E"),
            (88.6, 42.6, 3.2, "#3E8EB4"),
        ):
            remplir(
                rect(x, y - 1.6, l, 1.7), degrade(x, 0, x + l, 0, "#FFFFFF", "#C9CDD9")
            )
            remplir(
                trace(
                    (x - 0.4, y - 1.5),
                    (x + 0.5, y - 2.9),
                    (x + l - 0.5, y - 2.9),
                    (x + l + 0.4, y - 1.5),
                ),
                c,
            )
            for k in (0.5, 1.6):
                remplir(rect(x + k, y - 1.1, 0.5, 0.7), "#3E4E6E")
            feuillu(
                x + l + 0.8, y, 1.1, 0.9, "#2A6446", "#4F944E", "#C9DC7A", alea, 0.5
            )
        trait(
            trace(
                (84, 44),
                (78, 46, 82, 49),
                (87, 51.6, 80, 54),
                (74, 55.4, 73, 58.4),
                ferme=False,
            ),
            "#E9B47E",
            0.8,
        )
        for x, h in ((69.4, 5), (75, 4.6), (90.4, 5), (96.8, 5.6)):
            palmier(
                x,
                40,
                x + alea.uniform(-1, 1),
                40 - h,
                0.42,
                int(x),
                ("#1F5A44", "#3E8E4E", "#9CC95A", "#E2F29A"),
                "#6E4E44",
                "#D9B48E",
            )
        # Débarcadère et hangar à barques
        remplir(rect(77, 56.4, 9.6, 3.0), degrade(77, 0, 86.6, 0, "#FFFFFF", "#D2D6DE"))
        remplir(trace((76.2, 56.6), (78, 53.6), (85.6, 53.6), (87.4, 56.6)), "#C8443A")
        for k in range(3):
            remplir(rect(77.8 + k * 3, 57.2, 2.2, 2.3), "#3E3A52")
        remplir(
            trace((67, 59.4), (103, 58.8), (103, 62.4), (66, 61.4)),
            degrade(0, 59, 0, 62, "#D9D2C6", "#8E8890"),
        )
        for x, y, rx, ry in (
            (57, 54, 3.4, 2.4),
            (62, 58, 4.4, 3.0),
            (66.4, 62, 3.0, 2.0),
            (98, 64, 6, 3.4),
            (90, 63.6, 3.6, 2.2),
            (52.4, 51.4, 1.8, 1.4),
        ):
            rocher(x, y, rx, ry, "#C98E6A", "#7E5250", "#38283C", alea)
            for k in range(8):
                halo(
                    x + (k - 3.5) * rx * 0.3,
                    y + ry * 0.66,
                    rx * 0.3,
                    0.6,
                    "#FFFFFF",
                    200,
                )

    # 1.4 -- La Bounty ---------------------------------------------------------

    def bounty(x, y, e):
        """Trois-mâts carré, tribord amures."""
        with repere(x, y, e):
            halo(0, 1.6, 26, 2.4, "#0A2A5A", 190)
            voile1, voile2, voile3 = "#FFFFFF", "#FFF0D0", "#D9B99A"
            # Beaupré et focs
            ligne(19, -5.4, 31.4, -12.4, "#5E3A2A", 0.7)
            for bx, by, hx, hy in (
                (30.6, -12, 13.4, -38),
                (27, -10, 13.0, -31),
                (23.4, -8, 12.6, -24),
            ):
                foc = trace(
                    (bx, by),
                    ((bx + hx) / 2 + 2.6, (by + hy) / 2 - 1, hx, hy),
                    (hx + 1.0, (by + hy) / 2 + 3, hx + 3.4, by - 1.6),
                    (bx - 3, by - 2.0, bx, by),
                )
                remplir(foc, degrade(hx, 0, bx, 0, voile3, voile2, voile1))
                trait(foc, rgba("#8E6A5E", 140), 0.12)
            # Mâts, vergues et voiles carrées gonflées
            for mx, ht, l0, rangs in (
                (-12.6, -36, 6.0, 3),
                (0.4, -47, 8.6, 4),
                (12.6, -42, 7.8, 4),
            ):
                ligne(mx, -4, mx, ht, "#6E4632", 0.8)
                ligne(mx - 0.2, -4, mx - 0.2, ht, "#C98E5E", 0.2)
                bas = -7.0
                hauteurs = (9.6, 11.0, 7.6, 5.0) if rangs == 4 else (9.0, 9.0, 6.0)
                for r in range(rangs):
                    h = hauteurs[r] * (0.94 if mx > 10 else 1)
                    l1, l2 = l0 * (1 - 0.17 * r), l0 * (1 - 0.17 * (r + 1))
                    y1, y2 = bas, bas - h
                    toile = trace(
                        (mx - l1, y1),
                        (mx - l1 * 1.02 + 1.4, (y1 + y2) / 2, mx - l2, y2),
                        (mx + l2, y2),
                        (mx + l1 * 1.1 + 1.6, (y1 + y2) / 2, mx + l1, y1),
                        (mx + 0.8, y1 - 2.4, mx - l1, y1),
                    )
                    remplir(
                        toile, degrade(mx - l1, y2, mx + l1, y1, voile1, voile2, voile3)
                    )
                    with decoupe(toile):
                        for k in range(1, 7):
                            t = k / 7
                            courbe(
                                mx - l2 + 2 * l2 * t,
                                y2,
                                mx - l1 + 2 * l1 * t + 1.6,
                                (y1 + y2) / 2,
                                mx - l1 + 2 * l1 * t,
                                y1,
                                rgba("#A87E66", 90),
                                0.13,
                            )
                        ligne(
                            mx - l1,
                            y2 + h * 0.3,
                            mx + l1 + 1,
                            y2 + h * 0.3,
                            rgba("#8E6A5E", 90),
                            0.16,
                        )
                        halo(
                            mx - l1 * 0.2,
                            (y1 + y2) / 2,
                            l1 * 0.5,
                            h * 0.34,
                            "#FFFFFF",
                            110,
                        )
                    ligne(
                        mx - l2 - 0.8,
                        y2 - 0.1,
                        mx + l2 + 0.8,
                        y2 - 0.1,
                        "#5E3A2A",
                        0.42,
                    )
                    bas = y2 - 0.5
            brig = trace(
                (-13, -9),
                (-14, -18),
                (-21.4, -21.4),
                (-23.4, -8.4),
                (-18, -7.4, -13, -9),
            )
            remplir(brig, degrade(-23, 0, -13, 0, voile1, voile2, voile3))
            haubans = QPainterPath()
            for mx, ht in ((-12.6, -30), (0.4, -40), (12.6, -36)):
                for d in (-4.4, -3.2, -2.0, 2.0, 3.2, 4.4):
                    haubans.moveTo(mx + d, -4.6)
                    haubans.lineTo(mx, ht + 10)
                for k in range(6):
                    t = k / 8
                    haubans.moveTo(mx - 4.4 * (1 - t), -4.6 + (ht + 14.6) * t)
                    haubans.lineTo(mx - 2.0 * (1 - t), -4.6 + (ht + 14.6) * t)
            for a, b in (
                ((0.4, -47), (12.6, -30)),
                ((12.6, -42), (31, -12.4)),
                ((-12.6, -36), (0.4, -24)),
                ((0.4, -46), (-12.6, -22)),
            ):
                haubans.moveTo(*a)
                haubans.lineTo(*b)
            trait(haubans, rgba("#3E2A34", 190), 0.13)
            # Coque : bordé, préceinte jaune, sabords, tableau arrière
            coque = trace(
                (-21.6, -10.4),
                (-20.0, -4.6, -10, -3.6, 0, -3.6),
                (12, -3.6, 18, -5.6, 21.4, -8.6),
                (20.6, -3.0, 17.6, 0.6, 14.4, 2.2),
                (0, 3.2, -12, 2.8, -17.6, 1.6),
                (-20.6, -2.4, -21.6, -10.4),
            )
            remplir(
                coque, degrade(0, -9, 0, 3, "#3E5E9A", "#2A3E72", "#1A2244", "#6E4A3A")
            )
            with decoupe(coque):
                trait(
                    trace(
                        (-21.6, -6.8),
                        (-14, -1.6, 0, -1.6),
                        (12, -1.6, 21, -6.4),
                        ferme=False,
                    ),
                    "#F2C24A",
                    1.1,
                )
                trait(
                    trace(
                        (-22, -9.0),
                        (-14, -3.0, 0, -3.0),
                        (12, -3.0, 21.4, -8.0),
                        ferme=False,
                    ),
                    "#C98E5E",
                    0.5,
                )
                for k in range(8):
                    px = -14 + k * 4
                    remplir(
                        rect(
                            px - 0.6,
                            -2.3 - 0.012 * px * px * (0.5 if px < 0 else 0.6),
                            1.2,
                            1.1,
                        ),
                        "#14101E",
                    )
                remplir(rect(-22, 1.0, 44, 4), rgba("#0A3E74", 130))
            for k in range(3):
                remplir(rect(-20.4 + k * 1.3, -7.8 + k * 0.5, 0.8, 1.3), "#FFE9A0")
            ovale(21.2, -9.0, 0.8, 1.3, "#F2C24A")
            # Pavillon rouge de poupe et flamme
            ligne(-20.6, -10, -23, -18.6, "#6E4632", 0.36)
            remplir(
                trace(
                    (-23, -18.4),
                    (-26, -19.8, -28.4, -17.6),
                    (-30.4, -16.2, -32, -17.4),
                    (-31.2, -12.6),
                    (-29, -11.6, -27, -13.4),
                    (-25, -14.8, -22, -13.6),
                ),
                degrade(-31, 0, -22, 0, "#E23A3E", "#B9182E", "#E23A3E"),
            )
            remplir(
                trace(
                    (-23, -18.4),
                    (-24.6, -19, -26.2, -18.7),
                    (-25.7, -16.0),
                    (-24, -16.4, -22.5, -15.8),
                ),
                "#1F3E8E",
            )
            ligne(-23, -17.1, -26, -17.3, "#FFFFFF", 0.42)
            ligne(-24.6, -18.8, -24.2, -16.1, "#FFFFFF", 0.42)
            for mx, my in ((0.4, -47), (12.6, -42), (-12.6, -36)):
                courbe(mx, my, mx - 3, my - 1.6, mx - 6, my + 0.2, "#E23A3E", 0.42)
            for k in range(26 if detail else 14):
                t = k / 25
                halo(
                    -20 + 42 * t,
                    2.6 - 0.4 * math.sin(k * 1.7) - 1.6 * max(0, t - 0.8) * 4,
                    2.6,
                    0.9,
                    "#FFFFFF",
                    190,
                )

    # 1.5 -- Longue barque dans les rouleaux -----------------------------------

    def rouleaux():
        alea = random.Random(17)
        for y, x1, x2, amp, c1, c2 in (
            (69, 36, 103, 2.0, "#6ED2D9", "#1A6EA8"),
            (77, 26, 103, 3.4, "#7EE0DC", "#125A94"),
        ):
            pts = lisser(
                [
                    (
                        x1 + (x2 - x1) * i / 10,
                        y
                        - amp
                        * math.sin(math.pi * i / 10)
                        * (1 + 0.3 * math.sin(i * 1.9)),
                    )
                    for i in range(11)
                ],
                7,
            )
            remplir(
                trace(*pts, *[(x, yy + amp * 2.2) for x, yy in reversed(pts)]),
                degrade(0, y - amp, 0, y + amp * 2.2, c1, c2, rgba("#0C3E78", 0)),
            )
            for px, py in pts[:: 1 if detail else 2]:
                for _ in range(2):
                    r = alea.uniform(0.5, 1.3) * amp / 2.6
                    ovale(
                        px + alea.uniform(-1, 1),
                        py + alea.uniform(-0.5, 0.9),
                        r * 1.3,
                        r * 0.8,
                        rgba("#FFFFFF", 225),
                    )
            filets = QPainterPath()
            for _ in range(nombre(46)):
                px, py = pts[alea.randrange(len(pts))]
                filets.moveTo(px, py + 0.6)
                filets.quadTo(
                    px - 0.4,
                    py + amp * 0.5,
                    px + alea.uniform(-1.4, 0.4),
                    py + amp * alea.uniform(0.6, 1.0),
                )
            trait(filets, rgba("#FFFFFF", 90), 0.2)

    def barque(x, y, e, angle):
        with repere(x, y, e, angle):
            for i, c in enumerate(
                ("#E2443A", "#FFC83E", "#FFFFFF", "#2FA06A", "#F27A2E", "#38A9D4")
            ):
                px = -8.4 + i * 3.2
                ligne(px + 0.6, -3.0, px - 3.4, 2.6, "#FFF0D0", 0.3)
                ovale(px - 3.5, 2.6, 0.9, 0.34, "#FFF0D0")
                remplir(
                    trace(
                        (px - 0.9, -1.4),
                        (px - 0.8, -4.2, px + 0.2, -4.4),
                        (px + 1.2, -4.2, px + 1.0, -1.4),
                    ),
                    c,
                )
                ligne(px + 0.6, -3.6, px + 1.5, -2.6, mix(c, "#1A1A3A", 0.2), 0.6)
                ovale(
                    px + 0.3, -5.2, 0.78, 0.88, ("#C98458", "#8E5A3E", "#E2B08A")[i % 3]
                )
                remplir(
                    trace(
                        (px - 0.6, -5.3),
                        (px - 0.4, -6.5, px + 0.4, -6.4),
                        (px + 1.2, -6.2, px + 1.1, -5.4),
                    ),
                    ("#3A241E", "#FFF0D0", "#5E3A2A")[i % 3],
                )
            coque = trace(
                (-13.4, -2.8),
                (-8, -1.0, 0, -1.0),
                (8, -1.0, 13.6, -4.4),
                (12, 0.4, 8.4, 2.4),
                (0, 3.4, -8.6, 2.2),
                (-12, 0.8, -13.4, -2.8),
            )
            remplir(coque, degrade(0, -3, 0, 3, "#FFFFFF", "#E4EAF2", "#8EA4C4"))
            trait(
                trace(
                    (-13.4, -2.8),
                    (-8, -1.0, 0, -1.0),
                    (8, -1.0, 13.6, -4.4),
                    ferme=False,
                ),
                "#1F6E8E",
                0.8,
            )
            courbe(-12.4, -0.6, 0, 1.4, 12.4, -1.8, "#E2443A", 0.4)
            for k in range(16):
                halo(
                    -13 + k * 1.8, 2.8 + 0.4 * math.sin(k * 2), 1.7, 0.8, "#FFFFFF", 215
                )

    # 1.6 -- Ancre de la Bounty ------------------------------------------------

    def terrasse():
        alea = random.Random(25)
        sol = trace(
            (-2, 82),
            (10, 79.6, 24, 82),
            (38, 85, 48, 89),
            (62, 93.6, 78, 92),
            (92, 90.4, 102, 91.6),
            (102, 102),
            (-2, 102),
        )
        remplir(sol, degrade(0, 80, 0, 101, "#8EB45A", "#4E8648", "#2A5A42"))
        herbes(
            420,
            (-1, 82, 101, 102),
            2.6,
            ("#C9DC7A", "#8EC45A", "#3E7E46", "#E9E9A0"),
            alea,
        )

    def ancre(x, y, e, angle):
        with repere(x, y, e):
            halo(1, 0.6, 15, 1.9, "#1A3A30", 190)
            remplir(
                trace((-11, 0.6), (-9, -4.4), (9.6, -4.4), (11.6, 0.6)),
                degrade(-10, 0, 11, 0, "#F7EFE0", "#C9BEB4", "#8E8690"),
            )
            remplir(
                trace((-9, -4.4), (-7.4, -5.6), (8.4, -5.6), (9.6, -4.4)), "#FFFFFF"
            )
            remplir(
                rect(-5.4, -3.6, 10.8, 2.8), degrade(-5, 0, 6, 0, "#E2B45A", "#A8742E")
            )
            for k in range(3):
                ligne(
                    -4.4,
                    -3.0 + k * 0.8,
                    4.4 - 1.2 * (k == 2),
                    -3.0 + k * 0.8,
                    "#6E4420",
                    0.2,
                )
        with repere(x, y - 5.4 * e, e, angle):
            fer = degrade(-9, 0, 9, 0, "#8EA0B4", "#4A566E", "#1E2438")
            remplir(
                ruban(
                    lisser(
                        [
                            (-9.6, -8.4),
                            (-6.8, -2.4),
                            (0, -0.6),
                            (6.8, -2.4),
                            (9.6, -8.4),
                        ],
                        8,
                    ),
                    (0.6, 1.5, 2.1, 1.5, 0.6),
                ),
                fer,
            )
            for s in (-1, 1):
                remplir(
                    trace(
                        (s * 9.9, -10.6),
                        (s * 6.0, -8.4),
                        (s * 7.6, -6.4),
                        (s * 10.4, -6.2),
                    ),
                    fer,
                )
            remplir(
                trace((-1.0, -0.6), (-0.7, -26), (0.7, -26), (1.0, -0.6)),
                degrade(-1, 0, 1, 0, "#9CB0C4", "#4A566E", "#232A40"),
            )
            with repere(0, -23.4, 1, 0):
                remplir(
                    trace(
                        (-8.6, -0.9),
                        (0, -1.6),
                        (8.6, -0.9),
                        (8.6, 0.9),
                        (0, 1.6),
                        (-8.6, 0.9),
                    ),
                    degrade(0, -1.6, 0, 1.6, "#C98E5E", "#7E4E38", "#4A2C2A"),
                )
                for px in (-6, -2.4, 2.4, 6):
                    remplir(rect(px - 0.3, -1.6, 0.6, 3.2), "#3A4258")
            trait(
                trace(
                    (-1.7, -27.8),
                    (-1.7, -30, 1.7, -30, 1.7, -27.8),
                    (1.7, -25.8, -1.7, -25.8, -1.7, -27.8),
                ),
                "#5E6E86",
                0.72,
            )
            for k in range(9 if detail else 5):  # rouille
                ovale(
                    math.sin(k * 5) * 0.4, -3 - k * 2.3, 0.3, 0.5, rgba("#B9683E", 170)
                )

    # 1.7 -- Fauvette de Pitcairn ----------------------------------------------

    def fauvette(x, y, e, sens):
        with repere(x, y, e, 0, sens):
            for i in range(4):
                plume(
                    4.6,
                    -2.0 + 0.2 * i,
                    22 + i * 6,
                    7.6 - 0.4 * i,
                    0.95,
                    ("#FFF6DC", "#9A8A5E", "#C9B98A", "#FFF6DC")[i],
                    rgba("#6E6244", 160),
                )
            corps = trace(
                (-5.4, -7.4),
                (-6.4, -3.4, -3.4, -0.2, 0.6, -0.2),
                (3.6, -0.2, 5.4, -1.4, 6.0, -2.4),
                (4.4, -6.0, 1.4, -8.8, -1.4, -10.2),
            )
            remplir(corps, degrade(-5, -8, 5, -1, "#FFFDEA", "#FFF0BC", "#E2C98A"))
            with decoupe(corps):
                pelage(
                    [(-5, -6), (-4, -3), (0, -1)],
                    2.4,
                    0.9,
                    0.3,
                    1,
                    ("#FFFFFF", "#E2C274"),
                    0.12,
                    4,
                    90,
                )
            aile = trace(
                (-1.6, -9.4),
                (2.6, -8.4, 6.4, -4.8, 8.4, -1.4),
                (4.6, -1.4, 1.0, -2.8, -0.8, -5.0),
                (-2.2, -7.0, -2.4, -8.6, -1.6, -9.4),
            )
            remplir(aile, degrade(-2, -9, 8, -1, "#C9BC8A", "#8E8258", "#5E563E"))
            with decoupe(aile):
                plumes(
                    [(-1.6, -8.6), (-0.4, -6), (1.6, -3.4)],
                    [(2.4, -8), (5, -5), (7.8, -1.8)],
                    5,
                    6,
                    38,
                    2.6,
                    0.72,
                    ("#FFF6D9", "#8E8258", "#C9BC8A"),
                    rgba("#4A4430", 170),
                )
            tete = trace(
                (-7.6, -10.8),
                (-7.8, -13.4, -5.4, -14.4, -3.4, -13.6),
                (-1.4, -12.6, -0.8, -10.6, -1.2, -9.0),
                (-2.6, -7.0, -5.4, -7.2, -6.8, -8.6),
                (-7.4, -9.4, -7.6, -10.2, -7.6, -10.8),
            )
            remplir(tete, degrade(-7, -14, -2, -8, "#E2D6A4", "#FFF3CC", "#FFF9E4"))
            remplir(
                trace(
                    (-7.4, -12.0),
                    (-7.0, -13.8, -5.2, -14.3, -3.4, -13.6),
                    (-1.6, -12.8, -0.9, -10.8, -1.1, -9.4),
                    (-2.4, -11.8, -4.4, -12.6, -7.4, -12.0),
                ),
                "#A89C6A",
            )
            remplir(
                trace((-7.4, -11.4), (-10.6, -10.8), (-7.4, -10.0)),
                degrade(-10, 0, -7, 0, "#4A443E", "#A8945E"),
            )
            courbe(-7.4, -10.7, -9, -10.7, -10.4, -10.8, "#2E2A2A", 0.13)
            oeil(-5.6, -11.2, 0.5, "#5E3A22")
            courbe(-7.2, -11.5, -5.4, -12.2, -3.4, -11.3, "#6E6244", 0.24)
            for px in (-0.8, 1.0):
                ligne(px, -0.4, px - 0.2, 1.4, "#5E5A66", 0.34)
                for k in (-0.7, 0, 0.7):
                    courbe(px - 0.2, 1.2, px + k, 1.2, px + k, 2.0, "#5E5A66", 0.26)

    # 1.8 -- Hibiscus ----------------------------------------------------------

    def hibiscus(x, y, r, angle, c1, c2):
        halo(x, y + r * 0.3, r * 1.3, r * 1.2, "#123A34", 110)
        for k in range(5):
            with repere(x, y, r, angle + k * 72):
                petale = trace(
                    (0, 0),
                    (0.3, -0.62, 0.86, -0.6),
                    (1.04, -0.36, 0.98, -0.1),
                    (1.12, 0.14, 0.94, 0.42),
                    (0.6, 0.6, 0, 0),
                )
                remplir(petale, degrade(0, 0, 1, 0, "#8E0E3A", c1, c2))
                for q in (-0.34, -0.14, 0.08, 0.28):
                    courbe(
                        0.12,
                        q * 0.2,
                        0.5,
                        q * 0.8,
                        0.9,
                        q * 1.1,
                        rgba("#7E0E3A", 100),
                        0.022,
                    )
        courbe(
            x,
            y,
            x + r * 0.5,
            y - r * 0.5,
            x + r * 1.0,
            y - r * 0.62,
            "#FFE27A",
            0.13 * r,
        )
        for k in range(9 if detail else 4):
            t = 0.45 + k * 0.065
            ovale(
                x + r * t,
                y - r * 0.6 * t**0.8 + (0.1 * r if k % 2 else -0.1 * r),
                r * 0.055,
                r * 0.055,
                "#FFC02E",
            )

    def massif():
        alea = random.Random(8)
        branche(
            [(102, 99), (92, 93), (82, 90.6), (70, 91.6), (62, 88)],
            (1.6, 1.3, 1.0, 0.7, 0.3),
            "#3E2A2E",
            "#7E5A48",
            "#D2AE82",
        )
        for x, y, a, l in (
            (101, 95, -140, 9),
            (97, 96, -60, 8),
            (90, 93, -100, 8),
            (86, 92, 50, 8),
            (79, 91, -130, 7),
            (74, 92, 60, 7),
            (69, 91, -70, 6),
            (63, 88.6, -150, 6),
            (95, 99, 170, 9),
            (100, 90, -100, 8),
            (82, 97, 20, 8),
            (65, 90, 80, 5),
        ):
            feuille(
                x,
                y,
                a,
                l,
                l * 0.34,
                alea.choice(("#2E7A48", "#4F9E54", "#1F5E44")),
                "#B4DC8A",
            )
        hibiscus(93.4, 91.0, 5.0, 10, "#E2263E", "#FF6A5E")
        hibiscus(82.4, 95.6, 4.6, -20, "#F2A02E", "#FFE27A")
        hibiscus(100, 98.4, 4.6, 30, "#E2263E", "#FF6A5E")

    # 1.9 -- Drapeau -----------------------------------------------------------

    def drapeau():
        l, h = 21.0, 10.5
        with cadre_drapeau(20.8, 10.4):
            painter.scale(10.4 / h, 10.4 / h)
            painter.fillRect(QRectF(0, 0, l, h), QColor("#012169"))
            union_jack(l / 2, h / 2)
            painter.translate(0.75 * l, 5.5)
            # Lambrequins, casque et brouette au plant de miro
            for s in (-1, 1):
                for k, c in enumerate(("#3E9A4A", "#FFD23E", "#3E9A4A")):
                    courbe(
                        s * 0.3,
                        -2.0,
                        s * (2.4 + 0.3 * k),
                        -2.6 + k * 0.6,
                        s * (2.0 + 0.2 * k),
                        0.2 + k * 0.8,
                        c,
                        0.4,
                    )
            ovale(0, -2.0, 0.72, 0.62, "#C9D2DE")
            ligne(-0.6, -1.9, 0.6, -1.9, "#5E6A7E", 0.16)
            ligne(-1.0, -3.0, 1.0, -3.0, "#8E5A34", 0.42)
            ovale(0.8, -2.8, 0.36, 0.36, "#FFD23E")
            for a in (-130, -90, -50):
                plume(0, -3.1, a, 1.1, 0.34, "#4FAE4E")
            # Écu : ancre et Bible de la Bounty, triangle vert bordé d'or
            ecu = trace(
                (-2.0, -1.2),
                (2.0, -1.2),
                (2.0, 1.4),
                (1.8, 3.0, 0, 3.8),
                (-1.8, 3.0, -2.0, 1.4),
            )
            remplir(ecu, "#2F7ACB")
            with decoupe(ecu):
                remplir(trace((0, -0.9), (2.6, 4), (-2.6, 4)), "#FFD23E")
                remplir(trace((0, -0.2), (2.1, 4), (-2.1, 4)), "#2E9A4A")
            ligne(0, 1.0, 0, 2.9, "#FFD23E", 0.26)
            trait(trace((-0.8, 2.3), (0, 3.3, 0.8, 2.3), ferme=False), "#FFD23E", 0.26)
            remplir(rect(-0.42, 0.5, 0.84, 0.66), "#FFF6DC")
            trait(ecu, "#FFD23E", 0.16)

    def drapeau_national():
        """Drapeau de l'État dont dépend le territoire, à côté du sien."""
        l, h = 20.8, 10.4
        with cadre_drapeau(l, h, 26.4):
            union_jack(l, h)

    # 1.10 -- Composition ------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        mer()
        ile()
        volee(
            ((58, 20, 0.8), (61.6, 18.4, 0.6), (55, 18, 0.55), (65, 21.6, 0.45)),
            "#FFFFFF",
        )
        bounty(27, 61.4, 0.94)
        rouleaux()
        barque(54.4, 71.6, 0.84, -7)
        terrasse()
        ancre(18, 95.6, 1.0, 13)
        massif()
        fauvette(71.4, 89.6, 1.06, 1)
        assombrir_bords("#0A1E44", 95)
        drapeau()
        drapeau_national()
    finally:
        painter.restore()
