################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.171 – Îles Mariannes du Nord                                             #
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


def draw_northern_mariana_islands_icon(
    painter: QPainter, centre: QPointF, taille: float
):
    """
    Vue à la fois au-dessus et au-dessous de l'eau. En haut, les pierres latte
    de la maison de Taga, un flamboyant où se tient un ptilope des Mariannes
    et une pirogue à voile carolinienne devant Bird Island. En bas, le récif,
    puis la fosse des Mariannes, où le bathyscaphe Trieste descend parmi les
    créatures lumineuses.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (56.0, 13.0)
    MER = 45.0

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

    def fronde(x, y, angle, l, couleur, reflet, courbure=0.12, ampleur=0.34, n=13):
        """Feuille plumeuse : fougère, flamboyant, palme."""
        with repere(x, y, 1, angle):
            axe = trace((0, 0), (l * 0.5, -l * courbure, l, l * courbure), ferme=False)
            n = n if detail else max(5, n // 2)
            pennes = QPainterPath()
            for i in range(1, n + 1):
                p = axe.pointAtPercent(i / (n + 0.6))
                w = l * ampleur * math.sin(math.pi * (0.16 + 0.76 * i / n))
                e = l * 0.32 / n
                for s in (-1, 1):
                    bx, by = p.x() + w * 0.5, p.y() + s * w
                    mx, my = p.x() + w * 0.2, p.y() + s * w * 0.55
                    pennes.moveTo(p)
                    pennes.quadTo(mx - e, my, bx, by)
                    pennes.quadTo(mx + e * 2, my, p.x() + e, p.y())
            remplir(pennes, couleur)
            trait(axe, reflet, 0.012 * l + 0.04)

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

    def assombrir_bords(couleur, alpha, x=52, y=46):
        bords = QRadialGradient(QPointF(x, y), 78)
        bords.setColorAt(0.6, rgba(couleur, 0))
        bords.setColorAt(1.0, rgba(couleur, alpha))
        painter.fillRect(QRectF(0, 0, 100, 100), QBrush(bords))

    # 1.2 -- Ciel et îles ------------------------------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, MER + 4),
            degrade(
                0, 0, 0, MER, "#0E6FC0", "#38A5E4", "#94DCF2", "#E6F7EE", "#FFF1D2"
            ),
        )
        halo(*SOLEIL, 42, 28, "#FFFCEA", 240)
        rayons(*SOLEIL, 24, 80, "#FFFFFF", 28)
        ovale(*SOLEIL, 3.6, 3.6, "#FFFFF6")
        alea = random.Random(4)
        for x, y, l, h in ((36, 31, 10, 3.4), (70, 34, 9, 2.8), (33, 12, 6, 1.6)):
            nuage(x, y, l, h, "#FFFFFF", "#FFF4E2", "#A6CDE8", alea, 26)

    def bird_island():
        alea = random.Random(9)
        x1, base = 49.0, MER + 0.4
        # Côte de Saipan, au loin
        pts = lisser(
            [(62, 45), (70, 41), (78, 39.6), (88, 35), (96, 36.4), (104, 33)], 8
        )
        remplir(
            trace(*pts, (104, 46), (62, 46)),
            degrade(0, 33, 0, 46, "#5FA09A", "#A9CFB4"),
        )
        # Îlot calcaire
        roc = trace(
            (x1 - 11, base),
            *zigzag(x1 - 11, base, x1 - 8.4, 37.4, 5, 0.4, alea)[1:],
            *zigzag(x1 - 8.4, 37.4, x1 + 1, 34.6, 6, 0.4, alea)[1:],
            *zigzag(x1 + 1, 34.6, x1 + 9.4, 38.4, 6, 0.4, alea)[1:],
            *zigzag(x1 + 9.4, 38.4, x1 + 11.4, base, 5, 0.4, alea)[1:]
        )
        remplir(
            roc,
            degrade(x1 - 11, 0, x1 + 11, 0, "#C9AE8E", "#F2DEB9", "#FFF6DC", "#D9BE9A"),
        )
        with decoupe(roc):
            for _ in range(nombre(60)):
                x, y = alea.uniform(x1 - 11, x1 + 11), alea.uniform(38, 45)
                remplir(
                    trace(
                        (x, y),
                        (x + 0.9, y + 0.6),
                        (x + 0.5, y + 2.6),
                        (x - 0.4, y + 1.6),
                    ),
                    rgba(alea.choice(("#8E7A6E", "#FFFFFF", "#B59A7E")), 150),
                )
            remplir(rect(x1 - 12, base - 1.1, 24, 1.2), rgba("#5E5A66", 170))
        for i in range(12):
            t = i / 11
            feuillu(
                x1 - 8.2 + 17 * t,
                37.6 - 2.6 * math.sin(math.pi * t),
                1.9,
                1.35,
                "#1F6B4A",
                "#3E9A56",
                "#BFE07A",
                alea,
                0.55,
            )
        volee(
            [
                (
                    x1 + alea.uniform(-13, 13),
                    alea.uniform(27, 34),
                    alea.uniform(0.3, 0.55),
                )
                for _ in range(9)
            ],
            "#33507A",
        )

    def surface():
        remplir(
            rect(-1, MER, 102, 8),
            degrade(0, MER, 0, MER + 7, "#1E90C8", "#35C4D8", "#7FEBE0"),
        )
        alea = random.Random(12)
        vagues(MER + 0.3, MER + 5.4, ("#FFFFFF", "#D9FFFA", "#1470AE"), alea, 260)
        reflets(SOLEIL[0], MER + 0.2, MER + 4.6, ("#FFFFFF", "#FFF9DC"), alea, 90)

    def pirogue(x, y, e):
        """Proa carolinienne : voile en pince de crabe et balancier."""
        with repere(x, y, e):
            halo(0, 0.5, 9, 0.8, "#0E5A94", 170)
            ligne(-5, 1.4, 5.4, 1.4, "#8E5A3A", 0.5)
            for bx in (-2, 2):
                courbe(bx, -0.6, bx + 0.2, 0.2, bx, 1.3, "#6E4636", 0.24)
            voile = trace(
                (-6.2, -2.2),
                (-3, -9, 1.0, -14, 5.2, -18.6),
                (5.4, -12, 5.8, -7, 7.4, -2.6),
                (2.6, -4.2, -2, -3.8, -6.2, -2.2),
            )
            remplir(voile, degrade(-6, 0, 8, 0, "#FFF6DC", "#FFE1A6", "#F2A95E"))
            with decoupe(voile):
                for i in range(1, 6):
                    courbe(
                        -6.2,
                        -2.2,
                        0,
                        -5 - 1.8 * i,
                        5.2 + 0.36 * (6 - i),
                        -18.6 + 2.6 * (6 - i),
                        rgba("#C97A44", 120),
                        0.12,
                    )
                remplir(
                    trace(
                        (-7, -3.4),
                        (0, -9.4, 5, -17),
                        (5.4, -14.4),
                        (1, -7.4, -5.6, -1.8),
                    ),
                    rgba("#D9402F", 210),
                )
            trait(
                trace((-6.4, -2.1), (-3, -9, 1.0, -14, 5.3, -18.8), ferme=False),
                "#6E4636",
                0.3,
            )
            trait(
                trace((-6.4, -2.1), (-2, -3.8, 2.6, -4.2, 7.6, -2.5), ferme=False),
                "#6E4636",
                0.3,
            )
            ligne(0.4, -0.8, 1.4, -13.0, "#5A3A30", 0.3)
            remplir(
                trace(
                    (-7.6, -2.0),
                    (-6, -0.8, -4, -0.7, 0, -0.7),
                    (4, -0.7, 6, -0.8, 7.6, -2.0),
                    (6.4, 0.5, 4, 0.8, 0, 0.8),
                    (-4, 0.8, -6.4, 0.5, -7.6, -2.0),
                ),
                degrade(0, -1, 0, 1, "#C8322E", "#5A1E2A"),
            )
            for px, c in ((-3.0, "#8E5A40"), (3.4, "#7A4A36")):
                passant(px, -0.5, 0.85, c, "#FFD04A", c, "#1E1420")

    # 1.3 -- Pierres latte -----------------------------------------------------

    def latte(x, base, h, l, graine):
        """Haligi (pilier) et tasa (coupe) de calcaire corallien."""
        alea = random.Random(graine)
        pilier = trace(
            (x - l * 0.62, base),
            (x - l * 0.52, base - h * 0.4, x - l * 0.4, base - h),
            (x + l * 0.4, base - h),
            (x + l * 0.52, base - h * 0.4, x + l * 0.66, base),
        )
        coupe = trace(
            (x - l * 1.02, base - h - l * 0.92),
            (
                x - l * 1.1,
                base - h - l * 0.2,
                x - l * 0.62,
                base - h + l * 0.16,
                x,
                base - h + l * 0.18,
            ),
            (
                x + l * 0.62,
                base - h + l * 0.16,
                x + l * 1.1,
                base - h - l * 0.2,
                x + l * 1.02,
                base - h - l * 0.92,
            ),
            (
                x + l * 0.6,
                base - h - l * 1.14,
                x - l * 0.6,
                base - h - l * 1.14,
                x - l * 1.02,
                base - h - l * 0.92,
            ),
        )
        halo(x + l * 0.4, base + 0.2, l * 1.6, 0.7, "#23402E", 170)
        for forme, c in (
            (pilier, ("#6E6A70", "#A9A296", "#DDD2B8")),
            (coupe, ("#7A7478", "#BDB4A2", "#F6ECD0")),
        ):
            z = forme.boundingRect()
            remplir(forme, degrade(z.left(), 0, z.right(), 0, *c))
            with decoupe(forme):
                for _ in range(nombre(l * h * 3.4)):
                    px, py = alea.uniform(z.left(), z.right()), alea.uniform(
                        z.top(), z.bottom()
                    )
                    r = alea.uniform(0.08, 0.34)
                    ovale(
                        px,
                        py,
                        r,
                        r * 0.75,
                        rgba(
                            alea.choice(("#4E4A54", "#FFFBEA", "#6F8A5A", "#8E877E")),
                            130,
                        ),
                    )
                remplir(
                    rect(z.left(), z.bottom() - 0.7, z.width(), 0.8),
                    rgba("#3E3A48", 120),
                )
        trait(
            trace(
                (x - l * 0.98, base - h - l * 0.92),
                (
                    x - l * 0.6,
                    base - h - l * 1.12,
                    x + l * 0.6,
                    base - h - l * 1.12,
                    x + l * 0.98,
                    base - h - l * 0.92,
                ),
                ferme=False,
            ),
            rgba("#FFFFFF", 190),
            0.24,
        )

    def cap():
        """Pointe de Tinian : prairie, lattes de Taga, cocotiers."""
        alea = random.Random(21)
        for x, hx, h, g in ((3.4, 1.6, 21, 3), (30.4, 32.8, 14, 6)):
            palmier(
                x,
                43,
                hx,
                43 - h,
                0.78,
                g,
                ("#1F6B45", "#2F8A50", "#176048"),
                ("#6E4E46", "#DDB58E"),
                "#EAF3A0",
            )
        cote = trace(
            (-1, 39),
            (10, 38.4, 26, 39.4),
            (34, 40.4, 38, 43, 40, 48),
            (41, 56),
            (-1, 56),
        )
        remplir(cote, degrade(0, 38, 0, 52, "#7CC26A", "#3E8E54", "#C9A97E"))
        herbes(260, (-1, 39.6, 36, 46), 1.4, ("#BFE27A", "#5FAE5A", "#2F7A4C"), alea)
        for x, b, h, l, g in (
            (10.4, 41.4, 9.4, 2.5, 1),
            (17.0, 40.8, 8.4, 2.3, 2),
            (23.0, 40.6, 7.8, 2.1, 3),
            (13.6, 44.4, 11.4, 3.0, 4),
            (22.0, 44.0, 10.2, 2.8, 5),
            (29.4, 43.6, 9.4, 2.5, 6),
        ):
            latte(x, b, h, l, g)
        herbes(150, (-1, 43.6, 37, 47), 1.3, ("#C9E88A", "#6FBA5E", "#2F7A4C"), alea)

    # 1.4 -- Flamboyant et ptilope ---------------------------------------------

    def ramure():
        alea = random.Random(13)
        for pts, larg in (
            ([(104, 33), (94, 30), (84, 29), (74, 31.4)], (1.9, 1.5, 1.1, 0.4)),
            ([(104, 13), (95, 11), (87, 6), (79, 5)], (1.4, 1.0, 0.7, 0.25)),
            ([(96, 30.4), (92, 23), (86, 19)], (1.0, 0.7, 0.25)),
        ):
            branche(pts, larg, "#3E2A34", "#7E5448", "#D99A72")
        for x, y, a, l in (
            (74, 31, 150, 9),
            (77, 31, 100, 8),
            (84, 29.4, 80, 8),
            (86, 19, 190, 8),
            (87, 19.4, 120, 7),
            (80, 5, 170, 9),
            (82, 5.4, 110, 8),
            (88, 6.6, 80, 9),
            (95, 11, 90, 9),
            (99, 12, 60, 8),
            (92, 24, 170, 8),
            (97, 31, 90, 8),
            (101, 32, 60, 8),
            (90, 7, -100, 7),
            (100, 4, 150, 8),
        ):
            fronde(
                x, y, a, l, alea.choice(("#1F6B45", "#2F8A50", "#3E9A5A")), "#D8EB9A"
            )
        for x, y, r in (
            (74, 32.6, 2.3),
            (78.4, 31.6, 2.0),
            (71.6, 30.0, 1.7),
            (86, 20.6, 2.2),
            (83.4, 18, 1.8),
            (79.4, 6.4, 2.4),
            (83.6, 4.6, 2.2),
            (76.4, 3.8, 1.7),
            (88.6, 9.0, 2.3),
            (94, 9.4, 2.4),
            (98.6, 13.8, 2.5),
            (99.4, 6.4, 2.4),
            (95.4, 25, 2.2),
            (99.6, 27.6, 2.4),
            (93.6, 34, 2.2),
            (99, 36, 2.5),
            (91.6, 2.6, 2.2),
        ):
            for k in range(4):
                a = k * 1.7 + x
                corolle(
                    x + r * 0.62 * math.cos(a),
                    y + r * 0.55 * math.sin(a),
                    r * 0.72,
                    5,
                    a * 40,
                    alea.choice(("#F2402E", "#FF6A3E", "#D9242E")),
                    "#FFC04A",
                    0.44,
                    0,
                    0.92,
                    0.1,
                )

    def ptilope(x, y, e):
        """Ptilope des Mariannes : calotte rose, tête grise, dos vert, ventre orange."""
        with repere(x, y, e):
            for i in range(4):
                plume(
                    5.0,
                    -3.0,
                    38 + i * 7,
                    8.6 - i * 0.5,
                    1.15,
                    ("#2F6A5A", "#8FA9B0", "#C9D6D9", "#9AB4BA")[i],
                    "#4E6A72",
                )
            corps = trace(
                (-5.6, -11.4),
                (-7.0, -7.6, -5.4, -3.0, -1.6, -1.2),
                (1.6, 0.0, 5.0, -0.8, 7.0, -3.0),
                (6.4, -7.0, 3.6, -11.0, 0.4, -13.6),
            )
            remplir(
                corps,
                degrade(-6, -12, 3, 0, "#C9D6E4", "#8E5A9E", "#F28A2E", "#FFC04A"),
            )
            with decoupe(corps):
                plumes(
                    [(-5.8, -11), (-6.4, -8), (-5.4, -5)],
                    [(-1.4, -12), (-0.6, -8), (0, -5)],
                    4,
                    7,
                    70,
                    1.5,
                    0.52,
                    ("#DCE6EE", "#A9BCCB", "#FFFFFF"),
                    "#5E7A8E",
                )
                halo(-2.4, -5.4, 3.4, 1.5, "#7A2E8E", 190)
                halo(-0.4, -2.4, 4.6, 2.0, "#FF8A1E", 200)
            aile = trace(
                (-1.0, -13.2),
                (3.4, -12.6, 7.4, -7.6, 8.4, -2.4),
                (5.4, -1.4, 1.4, -3.4, -0.4, -6.4),
                (-1.8, -8.8, -2.0, -11.6, -1.0, -13.2),
            )
            remplir(aile, degrade(-1, -13, 8, -3, "#9BD05A", "#3E9A5A", "#1C6A56"))
            with decoupe(aile):
                plumes(
                    [(-0.8, -13), (3.4, -11.4), (7, -6)],
                    [(-1.2, -8), (1.8, -4.4), (6, -2.4)],
                    5,
                    7,
                    lambda s, t: 48 + 14 * s,
                    2.4,
                    0.72,
                    ("#B4DC6A", "#2F8A5A", "#E4F29A"),
                    rgba("#17503E", 120),
                )
            trait(
                trace((-1.0, -13.2), (3.4, -12.6, 7.4, -7.6, 8.4, -2.4), ferme=False),
                rgba("#F4FFC8", 200),
                0.2,
            )
            tete = trace(
                (-6.6, -14.6),
                (-6.8, -17.4, -4.2, -18.8, -2.0, -17.8),
                (0.4, -16.6, 1.2, -14.4, 0.8, -12.6),
                (-1.0, -10.6, -4.4, -10.4, -5.6, -11.6),
                (-6.4, -12.6, -6.6, -13.6, -6.6, -14.6),
            )
            remplir(tete, degrade(-6, -18, 0, -11, "#F2F6FA", "#C3D0DC", "#93A9BA"))
            remplir(
                trace(
                    (-6.7, -15.6),
                    (-6.4, -18.6, -3.0, -19.2, -1.6, -17.6),
                    (-3.0, -16.6, -5.0, -16.4, -6.7, -15.6),
                ),
                degrade(-6, -19, -2, -16, "#FF7FB4", "#D91E7A"),
            )
            remplir(
                trace(
                    (-6.4, -15.0),
                    (-8.4, -14.6, -9.0, -13.6, -8.8, -12.8),
                    (-7.8, -13.2, -6.8, -13.2, -6.2, -13.2),
                ),
                degrade(-9, 0, -6, 0, "#E9D67A", "#8EB45A"),
            )
            oeil(-4.4, -14.8, 0.6, "#F2A02E")
            for s in (0, 1.7):
                for a in (-0.6, 0, 0.6):
                    ligne(0.2 + s, -0.9, 0.1 + s + a, 0.5, "#B5304E", 0.34)

    # 1.5 -- Sous la surface ---------------------------------------------------

    def eau_profonde():
        ligne_eau = [
            (
                -1 + i * 2.55,
                MER + 5.2 + 0.7 * math.sin(i * 0.72) + 0.35 * math.sin(i * 1.7),
            )
            for i in range(41)
        ]
        fond = trace(*ligne_eau, (103, 101), (-1, 101))
        remplir(
            fond,
            degrade(
                0,
                MER + 4,
                0,
                101,
                "#5FE4E0",
                "#22A8CC",
                "#0F5E9E",
                "#0A2F66",
                "#061638",
                "#02060F",
            ),
        )
        with decoupe(fond):
            for i in range(9):  # rais de lumière
                x = 14 + i * 10.5
                remplir(
                    trace(
                        (x, MER + 4),
                        (x + 3.4, MER + 4),
                        (x + 9 - i * 1.6, MER + 28),
                        (x + 1 - i * 1.6, MER + 28),
                    ),
                    degrade(
                        0, MER + 4, 0, MER + 26, rgba("#EFFFFA", 95), rgba("#EFFFFA", 0)
                    ),
                )
        remplir(
            trace(*ligne_eau, *[(x, y + 0.75) for x, y in ligne_eau[::-1]]),
            rgba("#E9FFFB", 215),
        )
        trait(
            trace(*[(x, y + 1.5) for x, y in ligne_eau], ferme=False),
            rgba("#FFFFFF", 110),
            0.3,
        )

    def parois():
        """Tombant du récif puis versants de la fosse."""
        alea = random.Random(34)
        gauche = [
            (-1, 52.6),
            *zigzag(4, 53, 22, 55.6, 9, 0.5, alea),
            *zigzag(22, 55.6, 26.6, 62, 5, 0.6, alea)[1:],
            *zigzag(26.6, 62, 24, 71, 6, 0.8, alea)[1:],
            *zigzag(24, 71, 33, 84, 9, 1.0, alea)[1:],
            *zigzag(33, 84, 41, 95, 8, 1.0, alea)[1:],
            *zigzag(41, 95, 54, 98, 7, 0.4, alea)[1:],
        ]
        droite = [
            (101, 53.4),
            *zigzag(96, 53.6, 84, 56, 6, 0.5, alea),
            *zigzag(84, 56, 79.6, 64, 5, 0.6, alea)[1:],
            *zigzag(79.6, 64, 81.4, 74, 6, 0.8, alea)[1:],
            *zigzag(81.4, 74, 71, 87, 9, 1.0, alea)[1:],
            *zigzag(71, 87, 64, 96.6, 7, 0.8, alea)[1:],
            *zigzag(64, 96.6, 54, 98, 5, 0.3, alea)[1:],
        ]
        for pts, coin, s in ((gauche, (-1, 101), 1), (droite, (101, 101), -1)):
            paroi = trace(*pts, (54, 101), coin)
            remplir(
                paroi,
                degrade(
                    0,
                    52,
                    0,
                    101,
                    "#D9B98E",
                    "#4E8A9A",
                    "#1F4A7A",
                    "#12284E",
                    "#0A1430",
                    "#060A1A",
                ),
            )
            with decoupe(paroi):
                for _ in range(nombre(150)):
                    y = 53 + 48 * alea.random()
                    x = alea.uniform(-1, 46) if s > 0 else alea.uniform(56, 101)
                    l, h = alea.uniform(1.4, 5), alea.uniform(1, 3.4)
                    k = max(0, 1 - (y - 52) / 44)
                    remplir(
                        trace(
                            (x, y),
                            (x + s * l, y + h * 0.4),
                            (x + s * l * 0.8, y + h),
                            (x - s * l * 0.2, y + h * 0.7),
                        ),
                        rgba(
                            mix(
                                "#0A1636",
                                alea.choice(("#FFE3B4", "#3E8AA0", "#8E6A8A")),
                                k,
                            ),
                            60 + 60 * k,
                        ),
                    )
            trait(
                trace(*pts[1:], ferme=False),
                degrade(
                    0,
                    52,
                    0,
                    98,
                    rgba("#FFF6DC", 230),
                    rgba("#7FD0E0", 150),
                    rgba("#3E6AA8", 100),
                ),
                0.26,
            )
        # Coraux du platier
        for x0, x1, y0 in ((0, 24, 54.6), (83, 100, 55.4)):
            for _ in range(nombre(44)):
                x = alea.uniform(x0, x1)
                y = y0 + alea.uniform(-0.8, 3.0)
                c = alea.choice(
                    ("#FF7A8E", "#FFB04A", "#C77AE8", "#FFE06A", "#5FE0B0", "#F25E5E")
                )
                t, r = alea.randrange(3), alea.uniform(0.9, 2.1)
                if t == 0:
                    for k in range(7):
                        a = math.radians(-165 + k * 25)
                        courbe(
                            x,
                            y,
                            x + r * 0.6 * math.cos(a),
                            y + r * 0.8 * math.sin(a),
                            x + r * math.cos(a),
                            y + r * 1.2 * math.sin(a),
                            c,
                            0.34,
                        )
                elif t == 1:
                    ovale(x, y, r * 0.9, r * 0.7, c)
                    for k in range(4):
                        courbe(
                            x - r * 0.6 + k * r * 0.4,
                            y - r * 0.5,
                            x - r * 0.5 + k * r * 0.34,
                            y,
                            x - r * 0.6 + k * r * 0.4,
                            y + r * 0.5,
                            mix(c, "#3A1E4E", 0.35),
                            0.14,
                        )
                else:
                    remplir(
                        trace(
                            (x - r, y - r * 0.9),
                            (x, y - r * 0.4, x + r, y - r * 0.9),
                            (x + r * 0.3, y + r * 0.2, x + 0.2, y + r),
                            (x - 0.2, y + r),
                            (x - r * 0.3, y + r * 0.2, x - r, y - r * 0.9),
                        ),
                        c,
                    )

    def poisson(x, y, e, c1, c2, sens):
        with repere(x, y, e, 0, sens):
            remplir(trace((-1.4, 0), (-2.6, -1.0), (-2.4, 0), (-2.6, 1.0)), c2)
            remplir(
                trace(
                    (-1.6, 0),
                    (-0.6, -1.4, 1.0, -1.2, 1.8, 0),
                    (1.0, 1.2, -0.6, 1.4, -1.6, 0),
                ),
                c1,
            )
            ligne(0.2, -0.95, 0.2, 0.95, c2, 0.34)
            ovale(1.1, -0.25, 0.17, 0.17, "#0E1A2E")

    def tortue(x, y, e, angle):
        with repere(x, y, e, angle):
            for pts in (
                ((-2.2, -1.2), (-6.4, -5.4, -7.6, -4.6), (-6.4, -1.4, -2.6, 0.4)),
                ((-1.6, 1.4), (-4.4, 5.0, -5.8, 4.6), (-5.0, 2.0, -2.4, 0.4)),
                ((3.0, -0.8), (5.6, -2.6, 6.4, -1.8), (5.2, 0, 3.2, 0.4)),
            ):
                remplir(trace(*pts), degrade(-7, 0, 6, 0, "#4E8A6A", "#A9C98A"))
            ovale(-5.0, -0.4, 1.4, 1.0, "#8FB87A")
            ovale(-5.5, -0.7, 0.2, 0.2, "#0E1A2E")
            cara = trace(
                (-4.0, 0.4),
                (-3.4, -3.0, 2.0, -3.6, 4.2, 0.2),
                (2.4, 1.8, -2.4, 2.0, -4.0, 0.4),
            )
            remplir(cara, degrade(0, -3, 0, 2, "#C9974E", "#6E5A3A"))
            with decoupe(cara):
                for px, py in (
                    (-1.8, -0.6),
                    (0.2, -1.0),
                    (2.2, -0.6),
                    (-0.8, 0.8),
                    (1.2, 0.8),
                    (-0.8, -2.4),
                    (1.4, -2.4),
                ):
                    trait(
                        trace(
                            *(
                                (
                                    px + 1.05 * math.cos(k * 1.047),
                                    py + 0.85 * math.sin(k * 1.047),
                                )
                                for k in range(6)
                            )
                        ),
                        "#4A3A26",
                        0.18,
                    )

    # 1.6 -- Fosse et bathyscaphe ----------------------------------------------

    def trieste(x, y, e):
        """Le bathyscaphe Trieste : flotteur zébré et sphère d'acier."""
        with repere(x, y, e):
            faisceau = trace((0.6, 9.4), (-9, 30), (13, 30), (2.2, 9.4))
            remplir(
                faisceau, degrade(0, 9, 0, 28, rgba("#FFF6C4", 170), rgba("#FFF6C4", 0))
            )
            halo(0, 0, 17, 9, "#3E8AD0", 90)
            coque = trace(
                (-12.6, 0),
                (-12.4, -3.4, -10, -4.2, -7.4, -4.2),
                (7.4, -4.2),
                (10.4, -4.2, 12.6, -3.0, 12.6, 0),
                (12.6, 3.0, 10.4, 4.0, 7.4, 4.0),
                (-7.4, 4.0),
                (-10, 4.0, -12.4, 3.4, -12.6, 0),
            )
            remplir(
                coque, degrade(0, -4, 0, 4, "#FFFFFF", "#D3DEE9", "#7F95AE", "#4E6280")
            )
            with decoupe(coque):
                for i in range(9):
                    px = -10.2 + i * 2.5
                    courbe(px, -4.4, px + 1.5, 0, px, 4.4, "#1E2A44", 0.62)
                for i in range(26):
                    ovale(-12 + i * 0.95, -3.4, 0.08, 0.08, "#5E738E")
            remplir(
                rect(0.8, -6.6, 4.4, 2.5), degrade(1, 0, 5, 0, "#E9EFF5", "#93A6BC")
            )  # kiosque
            remplir(rect(1.4, -8.2, 1.6, 1.7), "#B4C3D3")
            for px in (1.0, 2.2, 3.4, 4.6):
                ligne(px, -6.6, px, -7.8, "#C9D6E2", 0.12)
            ligne(1.0, -7.8, 5.0, -7.8, "#C9D6E2", 0.14)
            for s in (-1, 1):  # propulseurs
                ovale(s * 9.4, 4.8, 1.1, 0.6, "#6E839C")
                ligne(s * 9.4 + 1.2, 4.1, s * 9.4 + 1.2, 5.5, "#C9D6E2", 0.2)
            remplir(trace((-1.4, 4.0), (3.4, 4.0), (2.6, 5.2), (-0.4, 5.2)), "#5E738E")
            ovale(
                1.2,
                7.2,
                2.5,
                2.5,
                radial(0.3, 6.2, 3.6, "#FFFFFF", "#A9BACB", "#3E5270"),
            )
            ovale(2.2, 7.8, 0.72, 0.72, "#1E2A44")
            ovale(2.2, 7.8, 0.5, 0.5, "#FFE68A")
            halo(2.2, 7.8, 2.2, 2.2, "#FFF0A8", 220)
            alea = random.Random(3)
            for _ in range(16):
                ovale(
                    -6 + alea.uniform(-2, 2),
                    -5.6 - alea.random() * 9,
                    0.2,
                    0.2,
                    rgba("#D9F6FF", 150),
                )

    def baudroie(x, y, e, sens):
        with repere(x, y, e, 0, sens):
            courbe(2.0, -3.0, 4.6, -7.4, 7.2, -4.4, "#5E6A8E", 0.24)
            halo(7.2, -4.0, 3.6, 3.6, "#8FF6E0", 210)
            ovale(7.2, -4.0, 0.5, 0.5, "#F4FFF6")
            remplir(trace((-5.0, 0), (-8, -2.6), (-7.2, 0), (-8, 2.4)), "#2A2E4E")
            corps = trace(
                (5.6, -0.6),
                (4.4, -3.8, -1.4, -4.6, -5.0, -0.8),
                (-5.4, 0, -5.0, 0.8),
                (-2.0, 4.6, 3.2, 4.4, 5.8, 2.6),
                (3.4, 2.4, 2.0, 1.0, 5.6, -0.6),
            )
            remplir(corps, radial(4.6, -1.2, 11, "#6E7AA6", "#33395E", "#161A34"))
            for i in range(6):
                t = i / 5
                remplir(
                    trace(
                        (5.2 - 2.4 * t, -0.3 + 1.1 * t),
                        (5.5 - 2.4 * t, -0.2 + 1.1 * t),
                        (5.2 - 2.2 * t, 1.1 + 0.6 * t),
                    ),
                    "#F4FFF6",
                )
                remplir(
                    trace(
                        (5.4 - 2.4 * t, 2.5 - 0.5 * t),
                        (5.7 - 2.4 * t, 2.5 - 0.5 * t),
                        (5.5 - 2.3 * t, 1.2 + 0.1 * t),
                    ),
                    "#F4FFF6",
                )
            ovale(3.0, -1.9, 0.52, 0.52, "#FFF3B4")
            ovale(3.1, -1.9, 0.26, 0.26, "#0A0C1A")
            remplir(
                trace((-1.6, 0.4), (-3.6, -0.4, -4.0, 1.4), (-3.0, 2.0, -1.4, 1.4)),
                "#4A5280",
            )

    def meduse(x, y, e, c):
        halo(x, y, 5 * e, 5 * e, c, 120)
        remplir(
            trace(
                (x - 2.2 * e, y),
                (x - 2.2 * e, y - 3.0 * e, x + 2.2 * e, y - 3.0 * e, x + 2.2 * e, y),
                (x + 1.1 * e, y - 0.5 * e, x, y),
                (x - 1.1 * e, y - 0.5 * e, x - 2.2 * e, y),
            ),
            rgba(c, 190),
        )
        remplir(
            trace(
                (x - 1.3 * e, y - 0.7 * e),
                (
                    x - 1.2 * e,
                    y - 2.1 * e,
                    x + 0.6 * e,
                    y - 2.1 * e,
                    x + 0.7 * e,
                    y - 1.0 * e,
                ),
            ),
            rgba("#FFFFFF", 120),
        )
        for i in range(6):
            px = x - 1.8 * e + i * 0.72 * e
            trait(
                trace(
                    (px, y - 0.1),
                    (
                        px + 0.7 * e,
                        y + 1.8 * e,
                        px - 0.7 * e,
                        y + 3.4 * e,
                        px + 0.2 * e,
                        y + (4.6 + (i % 3)) * e,
                    ),
                    ferme=False,
                ),
                rgba(c, 170),
                0.14,
            )

    def abysses():
        alea = random.Random(55)
        for _ in range(nombre(150)):  # neige marine et plancton lumineux
            x, y = alea.uniform(26, 80), alea.uniform(62, 98)
            c = alea.choice(("#8FF6E0", "#7FC4FF", "#FFFFFF", "#C79AFF"))
            r = alea.uniform(0.07, 0.2)
            ovale(x, y, r, r, rgba(c, alea.uniform(70, 200)))
        meduse(37, 70, 0.8, "#FF8AD0")
        meduse(73.4, 78, 0.62, "#8FD0FF")
        meduse(31.4, 60.6, 0.46, "#C79AFF")
        baudroie(45, 88.4, 0.86, 1)
        # Liparis des Mariannes, le poisson le plus profond connu de la fosse
        for x, y, e, s in (
            (61.6, 93.6, 1.0, -1),
            (54.4, 95.4, 0.72, 1),
            (66.4, 90.0, 0.66, -1),
        ):
            with repere(x, y, e, 0, s):
                halo(0, 0, 4.4, 1.8, "#FFD9E4", 90)
                remplir(
                    trace(
                        (3.0, 0),
                        (2.8, -1.3, 1.2, -1.5, 0, -1.0),
                        (-2, -0.6, -4, -0.3, -5.2, 0.2),
                        (-4, 0.5, -2, 0.7, 0, 1.0),
                        (1.4, 1.4, 2.9, 1.0, 3.0, 0),
                    ),
                    degrade(-5, 0, 3, 0, rgba("#FFD9E4", 150), "#FFF0F2"),
                )
                ovale(2.0, -0.4, 0.17, 0.17, "#1A1426")
                courbe(1.0, 0.3, 0.4, 1.4, -0.4, 1.6, "#FFE9EE", 0.26)
        for _ in range(nombre(16)):  # holothuries et vers du fond
            x = alea.uniform(46, 64)
            ovale(x, 97.6 - abs(x - 54) * 0.05, 0.5, 0.2, rgba("#C79AFF", 170))

    # 1.7 -- Drapeau -----------------------------------------------------------

    def drapeau():
        l, h = 21.0, 10.5
        with cadre_drapeau(20.8, 10.4):
            painter.scale(10.4 / h, 10.4 / h)
            painter.fillRect(QRectF(0, 0, l, h), QColor("#0033A1"))
            with repere(l / 2, h / 2, h / 280):
                for i in range(40 if detail else 20):  # mwarmwar, couronne de fleurs
                    a = i * 2 * math.pi / (40 if detail else 20)
                    haut = math.sin(a) < 0.35
                    ovale(
                        98 * math.cos(a),
                        6 + 92 * math.sin(a),
                        13,
                        13,
                        "#FFFFFF" if haut or i % 2 else "#DCDCDC",
                    )
                    if detail:
                        ovale(
                            98 * math.cos(a),
                            6 + 92 * math.sin(a),
                            5,
                            5,
                            "#FDE300" if haut else "#B1B4B3",
                        )
                for i in range(26):
                    a = math.radians(200 + i * 5.6)
                    ovale(90 * math.cos(a), 6 + 84 * math.sin(a), 5, 5, "#E1261C")
                for i in range(20):
                    a = math.radians(28 + i * 6.5)
                    ovale(90 * math.cos(a), 6 + 84 * math.sin(a), 5, 5, "#C16B13")
                for d in (-168, -128, -52, -12, 40, 140):
                    a = math.radians(d)
                    x, y = 100 * math.cos(a), 6 + 94 * math.sin(a)
                    ligne(x, y, x + 6, y + 34, "#76BC21", 6)
                    ligne(
                        x,
                        y,
                        x + 24 * math.cos(a),
                        y + 24 * math.sin(a) - 8,
                        "#F7A9DC",
                        15,
                    )
                remplir(
                    trace(
                        (-28, 110),
                        (-22, 0),
                        (-36, -20),
                        (-38, -48),
                        (32, -48),
                        (32, -20),
                        (22, 0),
                        (30, 110),
                    ),
                    "#B1B4B3",
                )
                remplir(
                    trace(
                        (14, 110),
                        (12, 0),
                        (20, -20),
                        (20, -48),
                        (32, -48),
                        (32, -20),
                        (22, 0),
                        (30, 110),
                    ),
                    "#2D2A26",
                )
                remplir(etoile(0, 20, 56), "#2D2A26")
                remplir(etoile(0, 20, 51), "#FFFFFF")

    def bandeau(x, y, l, h, couleur):
        painter.fillRect(QRectF(x, y, l, h), QColor(couleur))

    def aplat(couleur, *points):
        p = QPainterPath(QPointF(*points[0]))
        for point in points[1:]:
            p.lineTo(*point)
        p.closeSubpath()
        painter.fillPath(p, QColor(couleur))

    def astre(x, y, r, couleur, n=5, creux=0.382, angle=-90):
        """Étoile à n branches."""
        points = []
        for i in range(2 * n):
            a, d = math.radians(angle + i * 180 / n), r * (creux if i % 2 else 1)
            points.append((x + d * math.cos(a), y + d * math.sin(a)))
        aplat(couleur, *points)

    def etats_unis(l, h):
        """Bannière étoilée : treize bandes, cinquante étoiles."""
        for i in range(13):
            bandeau(0, i * h / 13, l, h / 13 + 0.05, "#FFFFFF" if i % 2 else "#BF0A30")
        cl, ch = 0.4 * l, 7 * h / 13
        bandeau(0, 0, cl, ch, "#00205B")
        for j in range(9):
            for i in range(6 - j % 2):
                x = cl * (1 + 2 * i + j % 2) / 12
                astre(x, ch * (j + 1) / 10, 0.031 * h, "#FFFFFF")

    def drapeau_national():
        """Drapeau de l'État dont dépend le territoire, à côté du sien."""
        l, h = 19.76, 10.4
        with cadre_drapeau(l, h, 26.4):
            etats_unis(l, h)

    # 1.8 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        bird_island()
        surface()
        pirogue(63.6, 48.6, 0.92)
        cap()
        eau_profonde()
        parois()
        abysses()
        trieste(53, 74, 0.94)
        for x, y, e, c1, c2, s in (
            (31, 54.6, 0.9, "#FFD23E", "#2A3A5E", 1),
            (34.6, 57, 0.9, "#FFD23E", "#2A3A5E", 1),
            (30.4, 58.6, 0.8, "#FFD23E", "#2A3A5E", 1),
            (74, 55, 1.0, "#FF7A3E", "#FFFFFF", -1),
            (70, 57.4, 0.9, "#FF7A3E", "#FFFFFF", -1),
            (12, 60.4, 0.8, "#6FE4FF", "#1E4A8E", 1),
            (88, 62, 0.9, "#C77AE8", "#FFE06A", -1),
        ):
            poisson(x, y, e, c1, c2, s)
        tortue(43, 58.4, 0.92, -10)
        ramure()
        ptilope(83, 27.6, 1.0)
        assombrir_bords("#04122E", 85)
        drapeau()
        drapeau_national()
    finally:
        painter.restore()
