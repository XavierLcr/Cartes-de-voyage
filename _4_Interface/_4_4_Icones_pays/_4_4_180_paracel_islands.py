################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.180 – Îles Paracels                                                      #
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


def draw_paracel_islands_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    Les îles Paracels, archipel de mer de Chine méridionale au statut disputé :
    l'atoll et son trou bleu, l'un des plus profonds du monde, vus du ciel. Une
    jonque passe au large, un fou à pieds rouges se pose au premier plan et,
    sous la surface, une tortue verte survole des porcelaines échouées. Sans
    drapeau, faute de souveraineté reconnue.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (77.0, 13.0)
    HORIZON = 27.0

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

    def assombrir_bords(couleur, alpha, x=52, y=46):
        bords = QRadialGradient(QPointF(x, y), 78)
        bords.setColorAt(0.6, rgba(couleur, 0))
        bords.setColorAt(1.0, rgba(couleur, alpha))
        painter.fillRect(QRectF(0, 0, 100, 100), QBrush(bords))

    # 1.2 -- Ciel --------------------------------------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, HORIZON + 1),
            degrade(0, 0, 0, HORIZON, "#0A56B4", "#2F96E2", "#93D8F4", "#FFF4D4"),
        )
        halo(*SOLEIL, 42, 27, "#FFFBE4", 235)
        rayons(*SOLEIL, 26, 90, "#FFFFFF", 32)
        ovale(*SOLEIL, 3.9, 3.9, "#FFFFF6")
        alea = random.Random(1500)
        for x, y, l, h in (
            (14, 21, 14, 7.0),
            (39, 23.6, 10, 4.4),
            (58, 24.6, 8, 3.0),
            (93, 23.6, 12, 5.4),
            (45, 8, 8, 2.4),
        ):
            nuage(x, y, l, h, "#FFFFFF", "#FFF6E0", "#A4CDEE", alea, 34)

    # 1.3 -- Atoll et trou bleu ------------------------------------------------

    def mer():
        alea = random.Random(301)
        remplir(
            rect(-1, HORIZON, 102, 75),
            degrade(0, HORIZON, 0, 101, "#6FC4E4", "#1F86CC", "#0F62B0", "#0A4A94"),
        )
        vagues(HORIZON, 70, ("#E9FAFF", "#5FB9E4", "#0A4A94"), alea, 300)
        reflets(SOLEIL[0], HORIZON + 0.4, 46, ("#FFFFFF", "#FFF6D0"), alea, 90, 9)

    def anneau(k, bosse, graine):
        a = random.Random(graine)
        pts = []
        for i in range(26):
            t = i * 2 * math.pi / 26
            r = k * (1 + bosse * a.uniform(-1, 1))
            pts.append((47 + 47 * r * math.cos(t), 49 + 15.4 * r * math.sin(t)))
        return trace(*lisser([*pts, pts[0]], 6))

    def atoll():
        alea = random.Random(44)
        halo(47, 50, 60, 22, "#2FB4DC", 170)
        for k, b, g, c in (
            (1.10, 0.05, 1, rgba("#2FAED9", 150)),
            (1.03, 0.05, 2, rgba("#57D0DE", 210)),
        ):
            remplir(anneau(k, b, g), c)
        remplir(anneau(0.96, 0.04, 3), "#FFFFFF")
        recif = anneau(0.935, 0.04, 3)
        remplir(
            recif, degrade(0, 34, 0, 65, "#C9EFC9", "#8EDCC0", "#C9E2A4", "#E9D9A0")
        )
        with decoupe(recif):
            for c, n in (
                ("#D9A86E", 150),
                ("#6EB48A", 150),
                ("#F7F0C0", 170),
                ("#B9824E", 90),
            ):
                painter.setBrush(rgba(c, 150))
                for _ in range(nombre(n)):
                    t, r = alea.uniform(0, 6.283), alea.uniform(0.66, 0.96)
                    painter.drawEllipse(
                        QPointF(47 + 47 * r * math.cos(t), 49 + 15.4 * r * math.sin(t)),
                        alea.uniform(0.5, 2.0),
                        alea.uniform(0.16, 0.5),
                    )
            for k, b, g, c in (
                (0.76, 0.06, 5, "#A9F0DC"),
                (0.70, 0.06, 6, "#6EE4DC"),
                (0.60, 0.07, 7, "#3ED2DA"),
            ):
                remplir(anneau(k, b, g), c)
            for _ in range(nombre(80)):  # patates de corail du lagon
                t, r = alea.uniform(0, 6.283), alea.uniform(0.28, 0.64)
                ovale(
                    47 + 47 * r * math.cos(t),
                    49 + 15.4 * r * math.sin(t),
                    alea.uniform(0.3, 1.2),
                    alea.uniform(0.12, 0.42),
                    rgba(alea.choice(("#1F9CB4", "#8E8A4E", "#2FA88E")), 150),
                )
            vagues(38, 62, ("#FFFFFF", "#D9FFF6"), alea, 120, 14, 80)
        # Déferlantes sur le tombant
        for i in range(150 if detail else 60):
            t = i * 2 * math.pi / (150 if detail else 60)
            r = 0.965 + 0.03 * math.sin(7 * t)
            ovale(
                47 + 47 * r * math.cos(t),
                49 + 15.4 * r * math.sin(t),
                alea.uniform(0.6, 1.7),
                alea.uniform(0.16, 0.46),
                rgba("#FFFFFF", 215),
            )

    def trou_bleu(x, y, rx, ry):
        halo(x, y, rx * 1.7, ry * 1.7, "#F7F4C0", 200)
        ovale(x, y, rx * 1.12, ry * 1.13, "#E9E4A8")
        ovale(x, y, rx * 1.05, ry * 1.05, "#5FC9C4")
        ovale(
            x,
            y,
            rx,
            ry,
            radial(
                x, y + ry * 0.3, rx * 1.05, "#020C34", "#052058", "#0A3E8E", "#1F7AC4"
            ),
        )
        trou = QPainterPath()
        trou.addEllipse(QPointF(x, y), rx, ry)
        with decoupe(trou):
            for k in range(5):  # gradins des parois
                t = 1 - k * 0.13
                trait(
                    trace(
                        (x - rx * t, y),
                        (
                            x - rx * t,
                            y - ry * 1.32 * t,
                            x + rx * t,
                            y - ry * 1.32 * t,
                            x + rx * t,
                            y,
                        ),
                        ferme=False,
                    ),
                    rgba("#6EC4EE", 130 - 22 * k),
                    0.34,
                )
            remplir(
                trace(
                    (x + rx * 0.5, y - ry),
                    (x + rx * 0.9, y - ry),
                    (x + rx * 0.1, y + ry),
                    (x - rx * 0.5, y + ry),
                ),
                rgba("#9CE0FF", 34),
            )
        alea = random.Random(9)
        for i in range(46):
            a = i * 2 * math.pi / 46
            ovale(
                x + rx * 1.06 * math.cos(a),
                y + ry * 1.06 * math.sin(a),
                alea.uniform(0.3, 0.8),
                alea.uniform(0.14, 0.32),
                alea.choice(("#C98A5A", "#8E9A4E", "#F2D9A0", "#D97A6E")),
            )

    def ilot(x, y, rx, ry, palmes, graine):
        alea = random.Random(graine)
        ovale(x, y + ry * 0.24, rx * 1.2, ry * 1.4, rgba("#D9FFF0", 180))
        ovale(x, y, rx, ry, degrade(0, y - ry, 0, y + ry, "#FFFBE4", "#F2D9A0"))
        for i in range(int(rx * 2.0)):
            feuillu(
                x + alea.uniform(-0.66, 0.66) * rx,
                y - ry * 0.4 - alea.uniform(0, 0.6),
                1.5,
                1.0,
                "#1F6E4A",
                "#3FA05A",
                "#B4DC7A",
                alea,
                0.5,
            )
        for i in range(palmes):
            px = x + (i - (palmes - 1) / 2) * rx * 1.1 / palmes
            palmier(
                px,
                y - ry * 0.2,
                px + alea.uniform(-1.6, 1.6),
                y - alea.uniform(4.4, 6.6),
                0.42,
                graine + i,
                ("#17604A", "#2F9A56", "#7ECF5E", "#D9F28E"),
                "#7E5E4E",
                "#E2C49A",
            )

    # 1.4 -- Jonque ------------------------------------------------------------

    def jonque(x, y, e, sens=1):
        """Jonque à voiles lattées couleur de rouille."""
        with repere(x, y, e, 0, sens):
            halo(0, 0.8, 16, 1.6, "#0A3A7E", 170)
            for mx, bas, haut, l1, l2, n in (
                (-6.8, -4.6, -17, 3.4, 4.6, 6),
                (0.8, -4.0, -25, 5.6, 7.2, 8),
                (9.2, -5.4, -15.4, 2.6, 4.2, 5),
            ):
                ligne(mx, -2, mx, haut - 1.6, "#5E3A2E", 0.5)
                voile = trace(
                    (mx - l1 * 0.72, bas),
                    (mx - l1 * 0.9, (bas + haut) / 2, mx - l1 * 0.3, haut + 1.8),
                    (mx + l2 * 0.5, haut - 0.6),
                    (mx + l2 * 1.24, (bas + haut) / 2 - 1, mx + l2, bas - 0.6),
                )
                remplir(
                    voile,
                    degrade(
                        mx - l1, haut, mx + l2, bas, "#F7A85A", "#D9603A", "#9A3230"
                    ),
                )
                with decoupe(voile):
                    for k in range(1, n):
                        t = k / n
                        yy = bas + (haut - bas) * t
                        remplir(
                            trace(
                                (mx - l1 * 1.1, yy),
                                (mx + l2 * 1.3, yy - 0.7 - 0.6 * t),
                                (mx + l2 * 1.3, yy + 0.7),
                                (mx - l1 * 1.1, yy + 1.1),
                            ),
                            rgba("#6E1E24", 60),
                        )
                        ligne(
                            mx - l1 * 1.1,
                            yy,
                            mx + l2 * 1.3,
                            yy - 0.7 - 0.6 * t,
                            "#FFD9A0",
                            0.24,
                        )
                remplir(
                    trace(
                        (mx, haut - 1.6),
                        (mx + 2.8, haut - 2.4, mx + 3.4, haut - 1.2),
                        (mx + 1.8, haut - 0.6, mx, haut - 0.6),
                    ),
                    "#FFD23E",
                )
            coque = trace(
                (-14.6, -5.0),
                (-10, -2.8, 0, -2.0),
                (7, -2.2, 10.0, -5.4),
                (15.2, -7.0),
                (14.6, -1.6, 11.4, 1.0),
                (0, 1.8, -10.4, 1.0),
                (-13.4, -1.4, -14.6, -5.0),
            )
            remplir(coque, degrade(0, -6, 0, 1, "#B9724A", "#7E4434", "#3E2230"))
            with decoupe(coque):
                for k in range(4):
                    courbe(
                        -15,
                        -3.6 + k * 1.2,
                        0,
                        -0.6 + k * 0.9,
                        16,
                        -5.0 + k * 1.6,
                        rgba("#2A1624", 120),
                        0.18,
                    )
                for k in range(4):
                    remplir(rect(10.6 + k * 1.1, -4.4, 0.6, 1.0), "#FFD98A")
            trait(
                trace(
                    (-14.6, -5.0),
                    (-10, -2.8, 0, -2.0),
                    (7, -2.2, 10.0, -5.4),
                    (15.2, -7.0),
                    ferme=False,
                ),
                "#FFC98A",
                0.4,
            )
            ovale(-12.0, -2.8, 0.8, 0.66, "#FFFFFF")
            ovale(-12.1, -2.8, 0.36, 0.36, "#14101A")
            for k in range(12):
                halo(-13 + k * 2.3, 1.3, 1.9, 0.5, "#FFFFFF", 200)

    # 1.5 -- Monde sous-marin --------------------------------------------------

    SURFACE = 66.0

    def crete(x):
        return SURFACE + 1.6 * math.sin(x * 0.12 + 0.6) + 0.7 * math.sin(x * 0.31)

    def dessous():
        alea = random.Random(55)
        ligne_eau = [(x, crete(x)) for x in range(-2, 104, 2)]
        eau = trace(*ligne_eau, (103, 102), (-2, 102))
        remplir(
            eau,
            degrade(
                0,
                SURFACE - 2,
                0,
                101,
                "#5FE0DC",
                "#1FB4CC",
                "#0F86B4",
                "#0A568E",
                "#08386E",
            ),
        )
        with decoupe(eau):
            for i in range(9):  # rais de lumière
                x = 8 + i * 12 + alea.uniform(-3, 3)
                remplir(
                    trace((x, 62), (x + 3.4, 62), (x - 6, 102), (x - 15, 102)),
                    degrade(0, 64, 0, 100, rgba("#E9FFF4", 74), rgba("#E9FFF4", 0)),
                )
            fond = lisser(
                [
                    (-2, 91),
                    (14, 93),
                    (30, 90.6),
                    (48, 94),
                    (66, 91.4),
                    (84, 93.6),
                    (103, 90),
                ],
                8,
            )
            remplir(
                trace(*fond, (103, 102), (-2, 102)),
                degrade(0, 90, 0, 101, "#F2E2B0", "#C9B48E", "#7E8E9A"),
            )
            rides = QPainterPath()
            for _ in range(nombre(70)):
                x, y = alea.uniform(0, 100), alea.uniform(93.6, 101)
                rides.moveTo(x, y)
                rides.quadTo(x + 2, y - 0.6, x + 4, y)
            trait(rides, rgba("#FFFFFF", 90), 0.2)
        trait(trace(*ligne_eau, ferme=False), "#FFFFFF", 0.7)
        trait(
            trace(*[(x, y + 0.9) for x, y in ligne_eau], ferme=False),
            rgba("#D9FFF8", 130),
            0.3,
        )

    def tortue(x, y, e, angle):
        with repere(x, y, e, angle):
            for pts, l in (
                ([(5.6, 2.4), (9.6, 5.6), (10.4, 9.6)], (2.0, 1.7, 0.3)),
                ([(6.4, -2.6), (10.0, -3.0), (13.4, -1.4)], (1.6, 1.3, 0.3)),
            ):
                axe = lisser(pts, 7)
                remplir(ruban(axe, l), "#5E8A5E")

            def nageoire(pts, l, c1, c2):
                axe = lisser(pts, 8)
                aile = ruban(axe, l)
                remplir(aile, c1)
                with decoupe(aile):
                    alea = random.Random(2)
                    for _ in range(46 if detail else 16):
                        px, py = axe[alea.randrange(len(axe))]
                        ovale(
                            px + alea.uniform(-1.6, 1.6),
                            py + alea.uniform(-1.6, 1.6),
                            alea.uniform(0.4, 0.8),
                            alea.uniform(0.35, 0.6),
                            c2,
                        )
                trait(aile, "#F2E9A8", 0.2)

            nageoire(
                [(-4.4, -3.0), (-6.6, -9.4), (-1.6, -15.6)],
                (2.2, 2.3, 0.2),
                "#C9D29A",
                "#5E7E4E",
            )
            carapace = trace(
                (-7.4, -0.6),
                (-6.4, -5.6, 0.6, -7.4),
                (7.0, -7.0, 10.4, -1.0),
                (8.0, 4.0, 1.0, 4.8),
                (-5.6, 4.6, -7.4, -0.6),
            )
            remplir(
                carapace, radial(-1, -4, 12, "#E9C97A", "#9A8A44", "#4E6A3E", "#2A4A3A")
            )
            with decoupe(carapace):
                for k in range(5):
                    cx, cy = -5.2 + k * 3.2, -1.6 + 0.12 * (k - 2) ** 2
                    trait(
                        trace(
                            (cx - 1.6, cy),
                            (cx - 0.8, cy - 1.7),
                            (cx + 0.8, cy - 1.7),
                            (cx + 1.6, cy),
                            (cx + 0.8, cy + 1.7),
                            (cx - 0.8, cy + 1.7),
                        ),
                        "#FFF0B0",
                        0.24,
                    )
                    ligne(cx - 0.8, cy - 1.7, cx - 1.4, cy - 5, "#FFF0B0", 0.24)
                    ligne(cx + 0.8, cy + 1.7, cx + 1.2, cy + 5, "#FFF0B0", 0.24)
                    for a in range(6):
                        ligne(
                            cx,
                            cy,
                            cx + 1.1 * math.cos(a),
                            cy + 1.1 * math.sin(a),
                            rgba("#3E3A1E", 90),
                            0.15,
                        )
            trait(carapace, "#FFF3C0", 0.42)
            tete = trace(
                (-6.8, -2.6),
                (-9.0, -4.4, -11.6, -4.2),
                (-14.2, -3.4, -14.2, -1.4),
                (-13.4, 0.4, -11.0, 0.5),
                (-8.6, 0.6, -6.8, 1.4),
            )
            remplir(tete, degrade(0, -4, 0, 1, "#C9D29A", "#8EA06A"))
            with decoupe(tete):
                for px, py in (
                    (-8, -2.6),
                    (-9.6, -3.0),
                    (-11.2, -3.4),
                    (-9, -1),
                    (-10.6, -1.2),
                    (-7.4, -0.4),
                    (-12.6, -3.2),
                ):
                    ovale(px, py, 0.7, 0.55, "#4E6E44")
            ovale(-12.2, -2.0, 0.62, 0.6, "#FFF6D0")
            ovale(-12.3, -2.0, 0.42, 0.44, "#14141A")
            ovale(-12.4, -2.15, 0.13, 0.13, "#FFFFFF")
            courbe(-14.0, -0.8, -12.8, -0.4, -11.6, -0.8, "#3E4A2E", 0.18)
            nageoire(
                [(-3.6, 2.6), (-3.4, 8.2), (2.8, 13.2)],
                (2.4, 2.5, 0.2),
                "#E2E6B4",
                "#6E8E5A",
            )

    def porcelaine(x, y, e, angle, forme):
        """Bleu et blanc d'une cargaison naufragée."""
        bleu = "#1F4EA8"
        with repere(x, y, e, angle):
            halo(0.6, 2.8 if forme else 1.4, 4.2, 0.8, "#4A4A5E", 170)
            if forme == 0:  # plat
                ovale(0, 0, 4.2, 2.9, "#C9D9EE")
                ovale(-0.1, -0.16, 4.05, 2.75, "#FFFFFF")
                for r in (3.7, 2.4):
                    painter.setPen(QPen(QColor(bleu), 0.2))
                    painter.setBrush(Qt.BrushStyle.NoBrush)
                    painter.drawEllipse(QPointF(-0.1, -0.16), r, r * 0.68)
                    painter.setPen(Qt.PenStyle.NoPen)
                for i in range(10):
                    a = i * math.pi / 5
                    ovale(
                        3.05 * math.cos(a),
                        3.05 * 0.68 * math.sin(a) - 0.16,
                        0.34,
                        0.26,
                        bleu,
                    )
                corolle(-0.1, -0.16, 1.7, 6, 0, bleu, "#7FA4E4", 0.6, 0.3, 0.68)
            else:  # vase
                vase = trace(
                    (-1.0, -5.6),
                    (-0.9, -4.0, -1.1, -3.2),
                    (-3.6, -1.6, -2.8, 1.0),
                    (-2.2, 2.4, -1.5, 3.0),
                    (1.5, 3.0),
                    (2.2, 2.4, 2.8, 1.0),
                    (3.6, -1.6, 1.1, -3.2),
                    (0.9, -4.0, 1.0, -5.6),
                )
                remplir(
                    vase,
                    degrade(-3, 0, 3, 0, "#C9D9EE", "#FFFFFF", "#FFFFFF", "#9CB4D9"),
                )
                with decoupe(vase):
                    for yy in (-4.6, -3.0, 1.6, 2.5):
                        courbe(-3.4, yy, 0, yy + 0.5, 3.4, yy, bleu, 0.24)
                    courbe(-2.8, 0.6, -0.8, -3.0, 0.2, -0.6, bleu, 0.3)
                    courbe(0.2, -0.6, 1.2, 1.4, 2.8, -1.4, bleu, 0.3)
                    for px, py in ((-1.3, -1.4), (0.7, 0.4), (1.8, -1.2)):
                        corolle(px, py, 0.72, 5, 0, bleu, "#7FA4E4", 0.6)
                ovale(0, -5.6, 1.15, 0.36, "#FFFFFF")
                ovale(0, -5.6, 0.8, 0.22, "#3E5A8E")

    def corail(x, y, e, c, clair, graine):
        alea = random.Random(graine)
        halo(x, y, 4 * e, 0.9 * e, "#3E4A6E", 150)

        def pousse(px, py, a, l, w, n):
            qx, qy = px + l * math.cos(a), py + l * math.sin(a)
            ligne(px, py, qx, qy, c, w)
            ligne(px - 0.1 * w, py, qx - 0.1 * w, qy, clair, w * 0.36)
            if n:
                for d in (-0.46, 0.4):
                    pousse(
                        qx,
                        qy,
                        a + d + alea.uniform(-0.16, 0.16),
                        l * 0.8,
                        w * 0.74,
                        n - 1,
                    )
            else:
                ovale(qx, qy, w * 0.7, w * 0.7, clair)

        for a in (-2.2, -1.57, -0.9):
            pousse(x, y, a, 2.1 * e, 0.95 * e, 3 if detail else 2)

    def patate(x, y, rx, ry, c, clair):
        remplir(
            trace(
                (x - rx, y),
                (x - rx, y - ry * 1.3, x, y - ry * 1.3),
                (x + rx, y - ry * 1.3, x + rx, y),
            ),
            radial(
                x - rx * 0.3, y - ry * 0.7, rx * 1.5, clair, c, mix(c, "#1A2A5E", 0.5)
            ),
        )
        for k in range(int(rx * 2)):
            px = x - rx * 0.8 + k * 0.8
            h = ry * (1 - ((px - x) / rx) ** 2) ** 0.5
            courbe(
                px,
                y - h * 0.86,
                px + 0.6,
                y - h * 0.5,
                px,
                y - h * 0.16,
                rgba(clair, 170),
                0.18,
            )

    def poisson(x, y, e, sens, c, barres):
        with repere(x, y, e, 0, sens):
            remplir(trace((1.8, 0), (3.2, -1.2), (2.9, 0), (3.2, 1.2)), c)
            corps = trace(
                (-2.4, 0),
                (-1.2, -2.0, 0.4, -1.8),
                (1.6, -1.2, 2.0, 0),
                (1.6, 1.2, 0.4, 1.8),
                (-1.2, 2.0, -2.4, 0),
            )
            remplir(corps, c)
            with decoupe(corps):
                for bx in (-1.0, 0.3, 1.4):
                    remplir(rect(bx - 0.18, -2, 0.42, 4), barres)
            ovale(-1.6, -0.3, 0.26, 0.26, "#0E1420")

    def fonds():
        alea = random.Random(71)
        porcelaine(30, 92.6, 0.9, -14, 0)
        porcelaine(38.4, 91.2, 1.0, 24, 1)
        porcelaine(46.6, 95.4, 1.05, 8, 0)
        porcelaine(56.4, 94.4, 0.86, -66, 1)
        for x, y, rx, ry, c, k in (
            (4, 97.6, 6.4, 4.8, "#C8507E", "#FFB4C4"),
            (14.4, 99.6, 5.0, 3.6, "#E2963E", "#FFE09A"),
            (95.6, 97.4, 7.0, 5.4, "#7E5AC0", "#D9B9FF"),
            (84.4, 100, 4.6, 3.2, "#3FA08E", "#B4F2D0"),
        ):
            patate(x, y, rx, ry, c, k)
        corail(20, 97, 1.0, "#F2604A", "#FFC4A0", 3)
        corail(61, 98.6, 0.8, "#D94A8E", "#FFB9DC", 5)
        for x, y, e, s, c, b in (
            (50, 84.6, 0.7, 1, "#FFD23E", "#1E2A4E"),
            (55.4, 87.6, 0.6, 1, "#FFD23E", "#1E2A4E"),
            (47, 89, 0.55, 1, "#FFD23E", "#1E2A4E"),
            (11, 88.6, 0.62, -1, "#FF8A3E", "#FFFFFF"),
            (16.6, 91, 0.5, -1, "#FF8A3E", "#FFFFFF"),
        ):
            poisson(x, y, e, s, c, b)
        for _ in range(nombre(34)):  # banc argenté
            x, y = 62 + alea.gauss(0, 4.4), 76 + alea.gauss(0, 1.8)
            ovale(x, y, 0.85, 0.26, alea.choice(("#E9FBFF", "#9CD9EE")))

    # 1.6 -- Fou à pieds rouges ------------------------------------------------

    def fou(x, y, e, sens):
        with repere(x, y, e, 0, sens):
            for i in range(5):  # longue queue blanche en pointe
                plume(
                    8.0,
                    -5.0 + 0.3 * i,
                    30 + i * 5,
                    14.6 - abs(i - 2) * 1.8,
                    1.7,
                    ("#FFFFFF", "#D9E2F2")[i % 2],
                    "#B4C2DC",
                )
            for px in (-2.2, 2.0):  # pattes rouges palmées
                ligne(px, -3.0, px - 0.4, 2.2, "#E2302E", 1.15)
                ligne(px - 0.3, -2.6, px - 0.7, 2.0, "#FF8A6E", 0.3)
                remplir(
                    trace(
                        (px - 0.8, 1.6),
                        (px - 4.8, 3.0),
                        (px - 3.6, 4.0, px - 2.0, 3.7),
                        (px - 0.6, 4.6, px + 0.8, 3.6),
                        (px + 0.3, 2.0),
                    ),
                    "#F2453A",
                )
                for k in (-4.0, -2.2, -0.4):
                    ligne(px - 0.5, 2.2, px + k, 3.6, "#A81E2A", 0.22)
            corps = trace(
                (-9.4, -19),
                (-11.4, -12.4, -8.8, -5.4, -3.0, -3.0),
                (2.6, -1.2, 8.4, -2.6, 11.4, -4.8),
                (10.4, -10.4, 5.0, -18.4, -1.4, -22.4),
            )
            remplir(corps, degrade(-9, -16, 6, -2, "#FFFFFF", "#FFFCF0", "#C4D0E6"))
            with decoupe(corps):
                plumes(
                    [(-9, -16), (-8, -9), (-3, -4)],
                    [(-3, -19), (1, -10), (6, -4)],
                    6,
                    9,
                    62,
                    2.4,
                    1.0,
                    ("#FFFFFF", "#EAF0F8", "#FFFBEE"),
                    rgba("#A9B6D2", 120),
                )
            # Rémiges noires croisées sur la queue, couvertures blanches
            for i in range(8):
                plume(
                    6.0 - 0.5 * i,
                    -9.0 + 0.9 * i,
                    37 + 2.2 * i,
                    15.4 - 1.3 * i,
                    1.9,
                    ("#22263A", "#3A4058")[i % 2],
                    rgba("#9AA6C6", 170),
                )
            aile = trace(
                (-3.4, -19.6),
                (3.4, -18.4, 8.4, -12.6, 10.0, -5.6),
                (6.6, -3.6, 1.6, -4.4, -1.6, -8.0),
                (-4.8, -11.6, -5.6, -16.4, -3.4, -19.6),
            )
            remplir(aile, degrade(-4, -19, 9, -4, "#FFFFFF", "#F4F7FC", "#CDD8EA"))
            with decoupe(aile):
                plumes(
                    [(-3.4, -18), (-3, -13), (0, -7)],
                    [(3, -17), (7, -11), (9.4, -5.6)],
                    7,
                    8,
                    48,
                    3.4,
                    1.25,
                    ("#FFFFFF", "#E4EBF6", "#F6F9FD"),
                    rgba("#8E9ABC", 140),
                )
            trait(aile, rgba("#A9B6D2", 170), 0.2)
            # Cou, tête, bec bleu, joue rose
            cou = trace(
                (-9.6, -18.4),
                (-10.6, -23.4, -9.6, -27.0),
                (-9.4, -31.4, -5.8, -32.4),
                (-2.2, -32.4, -1.2, -29.0),
                (-0.6, -25.0, 0.4, -20.8),
                (-4, -15.4, -9.6, -18.4),
            )
            remplir(cou, degrade(-10, 0, 0, 0, "#FFFFFF", "#FFF9E4", "#E2DCD9"))
            halo(-4.6, -30.4, 3.6, 2.2, "#FFDC94", 190)
            bec = trace(
                (-8.7, -31.0),
                (-13.4, -30.0, -18.6, -26.8),
                (-13.8, -26.6, -9.2, -26.6),
                (-8.8, -28.6, -8.7, -31.0),
            )
            remplir(bec, degrade(-18, 0, -9, 0, "#5E86B4", "#9CC9EE", "#B4DCF7"))
            courbe(-9.0, -28.4, -13, -27.9, -18.0, -26.9, "#3E5E8E", 0.22)
            remplir(
                trace(
                    (-8.8, -31.1),
                    (-7.2, -31.4, -6.2, -30.0),
                    (-6.6, -27.8, -9.2, -26.4),
                    (-8.2, -28.4, -8.8, -31.1),
                ),
                "#F7A0AE",
            )
            remplir(
                trace(
                    (-8.8, -31.2),
                    (-7.8, -31.7, -6.8, -31.0),
                    (-7.8, -30.4, -8.8, -30.4),
                ),
                "#6EB4E8",
            )
            ovale(-6.8, -29.8, 0.94, 0.9, "#7EC4EE")
            ovale(-6.8, -29.8, 0.62, 0.62, "#241A22")
            ovale(-7.0, -30.0, 0.2, 0.2, "#FFFFFF")

    def rocher_emerge():
        """Pilier de corail : tête sèche, flancs vivants sous la surface."""
        alea = random.Random(20)
        pilier = trace(
            (70, 67), (66, 74, 69, 80), (65, 88, 66, 97), (84, 99, 102, 97), (102, 65)
        )
        remplir(pilier, degrade(66, 66, 98, 98, "#4A8EA0", "#2E5E86", "#1E3A6A"))
        with decoupe(pilier):
            for _ in range(nombre(80)):
                px, py = alea.uniform(66, 101), alea.uniform(69, 97)
                ovale(
                    px,
                    py,
                    alea.uniform(0.7, 2.2),
                    alea.uniform(0.5, 1.2),
                    rgba(
                        alea.choice(("#5FB0B4", "#1A3462", "#8E7AB0", "#3E7E96")), 150
                    ),
                )
        for px, py, r, c, k in (
            (70, 78, 2.4, "#C8507E", "#FFB4C4"),
            (76, 82, 2.8, "#E2963E", "#FFE09A"),
            (69.4, 89, 2.6, "#7E5AC0", "#D9B9FF"),
            (84, 80.6, 2.6, "#3FA08E", "#B4F2D0"),
            (92, 86, 3.2, "#C8507E", "#FFB4C4"),
            (97, 78, 2.6, "#E2963E", "#FFE09A"),
            (81, 89.4, 2.4, "#3F8ED0", "#B4E4FF"),
        ):
            patate(px, py, r, r * 0.8, c, k)
        corail(88, 79, 0.62, "#F2604A", "#FFC4A0", 13)
        corail(74, 91, 0.7, "#F29A3E", "#FFE4A0", 14)
        rocher(84, 67.4, 15, 5.4, "#E9DCC4", "#A39A9A", "#5E5E7A", alea)
        for k in range(34):
            t = k / 33
            halo(
                67 + 34 * t,
                71.0 - 0.6 * math.sin(math.pi * t) + 0.4 * math.sin(k * 2.2),
                2.2,
                0.85,
                "#FFFFFF",
                200,
            )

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
        volee(((30, 16, 0.7), (33.4, 14.6, 0.55), (27, 14.8, 0.5)), "#2F5E9A")
        jonque(26, 34.6, 0.6)
        atoll()
        trou_bleu(33, 50, 11, 4.2)
        ilot(68, 40.6, 9, 1.7, 4, 11)
        ilot(12.6, 45, 5, 1.2, 2, 21)
        dessous()
        fonds()
        tortue(28, 79.6, 1.05, -6)
        rocher_emerge()
        fou(83, 60.0, 0.98, 1)
        assombrir_bords("#04204E", 95)
    finally:
        painter.restore()
