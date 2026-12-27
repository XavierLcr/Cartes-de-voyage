################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.179 – Papouasie-Nouvelle-Guinée                                          #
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


def draw_papua_new_guinea_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    Aube sur le Sepik : un haus tambaran, la maison des esprits, dresse son
    pignon peint au bord du fleuve où file une pirogue à proue de crocodile.
    Au loin fume le Tavurvur. Au premier plan, un paradisier de Raggi, oiseau
    national, déploie ses plumes rouges face à un masque sculpté et à des
    orchidées.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (43.0, 26.0)
    FLEUVE = 58.0
    # Contours du paradisier du drapeau (corps, puis plume), sur 768 × 576
    OISEAU = (
        "475,167 471,169 440,160 423,165 404,186 389,217 401,207 399,217 414,208 "
        "414,217 425,209 423,222 438,209 438,221 454,207 455,221 469,203 473,226 "
        "498,253 506,258 507,247 522,260 524,252 545,271 575,286 568,272 578,276 "
        "565,253 571,253 556,231 561,231 557,215 577,224 580,210 596,217 600,212 "
        "617,239 622,256 620,276 603,299 591,305 560,303 585,315 595,314 615,303 "
        "629,280 628,245 615,217 623,221 621,210 634,220 623,189 629,191 605,160 "
        "612,159 611,156 584,137 595,132 570,125 554,126 536,133 549,119 551,116 "
        "545,111 554,103 546,100 552,89 545,88 548,79 541,79 548,62 526,75 508,96 "
        "502,116 504,136 499,148 489,146 470,132 430,133 473,157 477,162",
        "574,215 616,255 630,278 636,303 632,324 621,337 608,343 585,345 596,349 "
        "612,349 628,342 641,328 646,303 639,277 624,253 604,232 576,211 569,209",
    )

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

    def brume(y, h, couleur, alpha):
        """Voile horizontal, plus dense en bas."""
        painter.fillRect(
            QRectF(-1, y, 102, h),
            degrade(0, y, 0, y + h, rgba(couleur, 0), rgba(couleur, alpha)),
        )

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

    # 1.2 -- Ciel, volcan et montagnes -----------------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, FLEUVE + 1),
            degrade(
                0, 0, 0, FLEUVE, "#1E3E86", "#5A66AE", "#C982A8", "#FFB07E", "#FFE0A0"
            ),
        )
        halo(*SOLEIL, 50, 36, "#FFF0BE", 235)
        rayons(*SOLEIL, 28, 110, "#FFF6D8", 34)
        ovale(*SOLEIL, 5.2, 5.2, "#FFFFEE")
        alea = random.Random(675)
        for x, y, l, h in ((60, 9, 12, 3.4), (90, 19, 12, 4.4), (30, 40, 9, 2.2)):
            nuage(x, y, l, h, "#FFE9CE", "#FFB99A", "#8E6AA4", alea, 28)

    def tavurvur():
        alea = random.Random(8)
        bouffees(
            [
                (17, 30, 3.0),
                (15, 27, 3.8),
                (18.4, 25.4, 3.4),
                (12.4, 24, 4.4),
                (17.4, 21.8, 4.0),
                (9.6, 21.4, 4.4),
                (14.6, 19.6, 3.8),
                (5, 21.6, 4.0),
                (0.4, 20.4, 4.6),
            ],
            "#F7D2BE",
            "#D99AA4",
            "#6A5686",
        )
        cone = trace(
            (-8, 60),
            (4, 52, 11.6, 33.4),
            (14, 31.8),
            (17, 32.8),
            (20, 31.6),
            (22.2, 33.6),
            (29, 50, 46, 60),
        )
        remplir(cone, degrade(4, 0, 34, 0, "#3E3A72", "#6A4E86", "#B9708E"))
        with decoupe(cone):
            ravines = QPainterPath()
            for i in range(22):
                x = 11.6 + i * 0.5
                ravines.moveTo(x, 33)
                ravines.quadTo(
                    x + (x - 17) * 0.8, 42, x + (x - 17) * 3.4 + alea.uniform(-1, 1), 60
                )
            trait(ravines, rgba("#2A2658", 120), 0.26)
            halo(17, 33, 5, 3, "#FF8A4A", 160)
        remplir(
            trace(
                (11.8, 33.4), (17, 35.6, 22.2, 33.6), (20, 31.6), (17, 32.8), (14, 31.8)
            ),
            "#2A2658",
        )
        for y, c, g, amp in (
            (47, "#7E6AA6", 3, 4.6),
            (51, "#56639A", 4, 3.6),
            (54.4, "#3A5E86", 5, 2.6),
        ):
            a = random.Random(g)
            crete = lisser(
                [
                    (-4 + i * 6.8, y + (a.uniform(-amp, amp * 0.6) if i > 3 else amp))
                    for i in range(17)
                ],
                6,
            )
            remplir(
                trace(*crete, (106, 62), (-4, 62)),
                degrade(0, y - 5, 0, y + 8, c, mix(c, "#FFC0A0", 0.5)),
            )
        brume(50, 12, "#FFD2B0", 150)

    # 1.3 -- Fleuve et rive ----------------------------------------------------

    def fleuve():
        alea = random.Random(12)
        remplir(
            rect(-1, FLEUVE, 102, 44),
            degrade(
                0, FLEUVE, 0, 96, "#FFD9A0", "#E99A86", "#8E6A9E", "#3E4E86", "#1E2E5E"
            ),
        )
        vagues(FLEUVE, 98, ("#FFF0C8", "#F7B08E", "#4A4A86", "#2A3266"), alea, 330)
        reflets(
            SOLEIL[0],
            FLEUVE + 0.6,
            90,
            ("#FFFFEE", "#FFF0B4", "#FFD98A"),
            alea,
            150,
            11,
        )

    def rive():
        alea = random.Random(33)
        # Forêt de la rive opposée
        for i in range(30):
            x = i * 3.6 - 2
            feuillu(
                x,
                FLEUVE - 1.4 + alea.uniform(-0.6, 0.6),
                2.8,
                alea.uniform(1.8, 3.4),
                "#1E4A56",
                "#2F6E5E",
                "#8EA86A",
                alea,
                0.5,
            )
        for x, h in (
            (3, 10),
            (8, 13),
            (27, 9),
            (33, 12),
            (49, 11),
            (53, 8.4),
            (98, 14),
        ):
            palmier(
                x,
                FLEUVE + 0.6,
                x + alea.uniform(-1.6, 1.6),
                FLEUVE - h,
                0.62,
                alea.randint(0, 99),
                ("#17404A", "#2A6A56", "#7EA45E", "#D9C27A"),
                "#3A3048",
                "#B98A6E",
            )
        remplir(
            trace(
                (-1, FLEUVE - 0.4),
                (101, FLEUVE - 0.4),
                (101, FLEUVE + 0.8),
                (50, FLEUVE + 1.5, -1, FLEUVE + 0.8),
            ),
            degrade(0, FLEUVE, 0, FLEUVE + 1.4, "#5E7A4A", "#8E6A4E"),
        )
        berge = trace(
            (50, 68),
            (58, 63.4, 72, 62.0),
            (86, 60.8, 101, 61),
            (101, 74),
            (84, 72.8, 72, 72.4),
            (58, 71.6, 50, 68),
        )
        halo(74, 72, 28, 2.6, "#1A2A56", 150)
        remplir(
            berge, degrade(0, 61, 0, 73, "#9CB85A", "#6E8E48", "#8E6A48", "#5E4440")
        )
        herbes(160, (52, 62.4, 101, 71), 1.5, ("#C9D26A", "#7EA04A", "#4A7244"), alea)

    # 1.4 -- Haus tambaran, la maison des esprits ------------------------------

    OCRES = ("#B9382A", "#FFF0D0", "#E2962E", "#241A1E")

    def esprit(x, y, e, k):
        """Visage peint d'ancêtre sur écorce."""
        with repere(x, y, e):
            remplir(
                trace(
                    (0, -3.4),
                    (3.0, -3.0, 3.2, 0),
                    (2.8, 2.6, 0, 4.0),
                    (-2.8, 2.6, -3.2, 0),
                    (-3.0, -3.0, 0, -3.4),
                ),
                OCRES[k % 3],
            )
            remplir(
                trace(
                    (0, -2.8),
                    (2.4, -2.4, 2.6, 0),
                    (2.2, 2.2, 0, 3.3),
                    (-2.2, 2.2, -2.6, 0),
                    (-2.4, -2.4, 0, -2.8),
                ),
                OCRES[3],
            )
            for r, c in (
                (1.0, OCRES[1]),
                (0.72, OCRES[0]),
                (0.44, OCRES[1]),
                (0.22, OCRES[3]),
            ):
                for s in (-1, 1):
                    ovale(s * 1.1, -0.6, r, r * 0.92, c)
            remplir(
                trace((-0.26, -0.8), (0.26, -0.8), (0.56, 1.0), (-0.56, 1.0)), OCRES[2]
            )
            remplir(
                trace((-1.2, 1.7), (0, 2.6, 1.2, 1.7), (0, 1.5, -1.2, 1.7)), OCRES[1]
            )

    def haus_tambaran(x, base, e):
        with repere(x, base, e):
            halo(2, 0.6, 22, 2.4, "#1E2A3E", 190)
            # Flanc et long toit de sagou descendant vers l'arrière
            toit = trace(
                (0, -45),
                (10, -33, 22, -27.4),
                (32, -23.4, 42, -22),
                (42, -4.6),
                (28, -4.0, 15.4, -5.4),
                (8, -20, 0, -45),
            )
            remplir(
                toit,
                degrade(0, -36, 30, -6, "#E2A868", "#A8704A", "#6E4640", "#4A3040"),
            )
            with decoupe(toit):
                chaume = QPainterPath()
                alea = random.Random(5)
                for _ in range(nombre(420)):
                    px = alea.uniform(1, 40)
                    py = alea.uniform(-40, -5)
                    chaume.moveTo(px, py)
                    chaume.lineTo(px + 0.5, py + alea.uniform(1.2, 2.6))
                trait(chaume, rgba("#FFDFA6", 120), 0.15)
                for k in range(7):
                    courbe(
                        1 + k * 1.5,
                        -40 + k * 5,
                        20,
                        -23 + k * 2.6,
                        42,
                        -19 + k * 2.4,
                        rgba("#3E2834", 110),
                        0.3,
                    )
            for px in (18, 25, 32, 39):
                remplir(rect(px - 0.5, -6, 1.0, 6), "#3E2834")
            # Façade triangulaire en surplomb
            facade = trace(
                (0, -45),
                (-5.4, -26, -13.4, -8.6),
                (-13.4, -7),
                (13.4, -7),
                (13.4, -8.6),
                (5.4, -26, 0, -45),
            )
            remplir(facade, degrade(-13, 0, 13, 0, "#7E4634", "#C97E4A", "#8E5240"))
            with decoupe(facade):
                for j, y in enumerate((-9.6, -16.4, -22.4, -27.6, -32.0, -35.6)):
                    h = (6.2, 5.6, 4.9, 4.2, 3.5, 3.0)[j]
                    demi = 13.4 * ((y + 45) / 37) ** 0.92 + 1
                    # Bandes de zigzags entre les rangs de visages
                    remplir(rect(-14, y + 0.2, 28, 1.0), OCRES[1])
                    for i in range(int(demi * 2 / 1.1) + 2):
                        px = -demi + i * 1.1
                        remplir(
                            trace(
                                (px, y + 1.2), (px + 0.55, y + 0.2), (px + 1.1, y + 1.2)
                            ),
                            OCRES[(i % 2) * 3],
                        )
                    n = max(1, round(demi * 2 / (h * 1.05)) - 1)
                    for i in range(n):
                        esprit(
                            (i - (n - 1) / 2) * h * 1.02, y - h * 0.5, h / 7.6, i + j
                        )
            trait(
                trace(
                    (-13.8, -7.6),
                    (-5.6, -26, 0, -45.8),
                    (5.6, -26, 13.8, -7.6),
                    ferme=False,
                ),
                "#F2C27E",
                0.9,
            )
            trait(
                trace((-13.8, -7.6), (-5.6, -26, 0, -45.8), ferme=False), "#6E4238", 0.3
            )
            # Aigle sculpté au faîte
            remplir(
                trace((0, -45.4), (-0.7, -48, 0, -49.6), (0.7, -48, 0, -45.4)),
                "#5E3830",
            )
            for s in (-1, 1):
                remplir(
                    trace(
                        (0, -48.2),
                        (s * 2.6, -50.4, s * 4.2, -47.6),
                        (s * 2.2, -48.4, 0, -46.8),
                    ),
                    "#8E5240",
                )
            # Entrée basse, poteaux sculptés, franges
            remplir(
                rect(-13, -7.2, 26, 7.2), degrade(0, -7, 0, 0, "#241826", "#4A3038")
            )
            for px in (-12.4, -7.4, 7.4, 12.4):
                remplir(
                    rect(px - 0.75, -7.4, 1.5, 7.8),
                    degrade(px - 0.8, 0, px + 0.8, 0, "#6E4238", "#E2A46A"),
                )
                for k in range(4):
                    ligne(
                        px - 0.7,
                        -6.4 + k * 1.7,
                        px + 0.7,
                        -6.0 + k * 1.7,
                        OCRES[k % 3],
                        0.34,
                    )
            franges = QPainterPath()
            for i in range(74):
                px = -13 + i * 0.354
                franges.moveTo(px, -7.2)
                franges.lineTo(px + 0.1, -5.0 + 0.5 * math.sin(i))
            trait(franges, "#E9C27A", 0.2)
            remplir(
                trace((-2.2, 0), (-2.0, -4.6), (0, -6.4), (2.0, -4.6), (2.2, 0)),
                "#120C18",
            )
            halo(0, -1.4, 2.0, 2.0, "#FF9A4A", 170)

    def danseurs():
        """Singsing : coiffes de plumes, peintures et pagnes."""
        for x, y, e in (
            (54.6, 69.0, 1.0),
            (58.4, 70.2, 1.12),
            (93, 69.8, 1.1),
            (97, 70.6, 1.2),
        ):
            with repere(x, y, e):
                halo(0.4, 0.1, 2.0, 0.4, "#1E2A3E", 170)
                for s in (-1, 1):
                    ligne(s * 0.35, -1.6, s * 0.5, 0, "#5E3426", 0.36)
                    ligne(s * 0.5, -3.4, s * 1.4, -2.4, "#6E3E2C", 0.28)
                remplir(
                    trace((-0.62, -3.8), (0.62, -3.8), (0.5, -2.0), (-0.5, -2.0)),
                    "#7E4830",
                )
                remplir(
                    trace((-0.62, -2.2), (0.62, -2.2), (1.0, -0.8), (-1.0, -0.8)),
                    "#D9B04A",
                )
                for k in range(7):
                    plume(
                        0,
                        -4.8,
                        -150 + k * 20,
                        1.9,
                        0.42,
                        ("#E2303A", "#FFD23E", "#FF7A2E")[k % 3],
                    )
                ovale(0, -4.4, 0.55, 0.62, "#6E3E2C")
                remplir(rect(-0.5, -4.7, 1.0, 0.3), "#FFD23E")
                ligne(-0.4, -4.1, 0.4, -4.1, "#E2303A", 0.14)
                ligne(1.4, -5.6, 1.4, 0, "#4A2E2A", 0.16)

    # 1.5 -- Pirogue du Sepik --------------------------------------------------

    def pirogue(x, y, e):
        with repere(x, y, e):
            halo(0, 1.8, 24, 1.6, "#1A2250", 170)
            for px, h in ((-8, 1), (0, 1.05), (8, 0.96)):
                with repere(px, -1.0, 1.5 * h):
                    ligne(-1.6, -5.6, 1.8, 2.4, "#4A2E2A", 0.24)
                    ovale(1.9, 2.4, 0.5, 1.0, "#6E4434")
                    remplir(
                        trace((-0.9, 0), (-0.8, -3.0), (0.8, -3.0), (0.9, 0)), "#5E3426"
                    )
                    remplir(
                        trace((-1.1, 0.4), (-0.9, -1.0), (0.9, -1.0), (1.1, 0.4)),
                        "#C9A04A",
                    )
                    ligne(-0.7, -2.7, -1.5, -4.6, "#6E3E2C", 0.4)
                    ligne(0.7, -2.7, 0.2, -1.4, "#6E3E2C", 0.4)
                    ligne(-0.6, -2.9, 0.5, -1.4, "#FFF0D0", 0.2)
                    ligne(0.6, -2.9, -0.5, -1.4, "#FFF0D0", 0.2)
                    ovale(0, -3.9, 0.7, 0.8, "#5E3426")
                    for k in range(5):
                        plume(
                            0,
                            -4.4,
                            -130 + k * 20,
                            1.5,
                            0.36,
                            ("#FFF0D0", "#E2303A")[k % 2],
                        )
            coque = trace(
                (-19, -1.4),
                (-10, 0.4, 0, 0.4),
                (10, 0.4, 16, -1.0),
                (19, -2.0, 21.6, -3.6),
                (20.6, 0.4, 14, 2.4),
                (0, 3.4, -14, 2.2),
                (-18, 1.4, -19, -1.4),
            )
            remplir(coque, degrade(0, -2, 0, 3, "#A86A44", "#6E4034", "#2E1C2A"))
            # Proue sculptée en tête de crocodile
            remplir(
                trace(
                    (15, -1.4),
                    (18, -4.6, 21, -4.6),
                    (22.4, -3.8, 26, -3.4),
                    (29.4, -3.2, 30.6, -2.2),
                    (26, -1.7, 22, -1.6),
                    (18, 0.6, 15, 1.4),
                ),
                degrade(15, 0, 30, 0, "#8E5240", "#D98E54"),
            )
            remplir(
                trace(
                    (18, 0.2),
                    (22, -1.2, 29.4, -1.2),
                    (28, 0.2, 22, 1.4),
                    (18, 2.4, 16, 2),
                ),
                "#8E5240",
            )
            for k in range(8):
                remplir(
                    trace((21.8 + k, -1.65), (22.3 + k, -0.8), (22.8 + k, -1.65)),
                    "#FFF6DC",
                )
            ovale(20.4, -3.6, 0.8, 0.7, "#FFF0D0")
            ovale(20.6, -3.6, 0.36, 0.36, "#1A1018")
            for k in range(6):
                remplir(
                    trace(
                        (13.4 + k * 0.9, -1.8 - k * 0.3),
                        (13.9 + k * 0.9, -3.0 - k * 0.3),
                        (14.4 + k * 0.9, -2.0 - k * 0.3),
                    ),
                    "#B9704A",
                )
            for k in range(16):
                trait(
                    trace(
                        (-16 + k * 2, 0.6),
                        (-15 + k * 2, 1.8),
                        (-14 + k * 2, 0.6),
                        ferme=False,
                    ),
                    ("#FFF0D0", "#E2962E")[k % 2],
                    0.2,
                )
            trait(
                trace(
                    (-19, -1.4), (-10, 0.4, 0, 0.4), (10, 0.4, 16, -1.0), ferme=False
                ),
                "#F2B47A",
                0.36,
            )

    # 1.6 -- Paradisier de Raggi -----------------------------------------------

    def paradisier(x, y, e, sens):
        with repere(x, y, e, 0, sens):
            alea = random.Random(16)
            # Traîne : longues plumes écarlates en gerbe
            for rang, (n, l0, tons) in enumerate(
                (
                    (44, 33, ("#A8182E", "#D92A2E", "#8E1430")),
                    (44, 29, ("#F2452E", "#FF6A3A", "#D92A2E")),
                    (30, 22, ("#FF8A5A", "#FFB48A", "#F2452E")),
                )
            ):
                for i in range(n if detail else n // 2):
                    t = i / ((n if detail else n // 2) - 1)
                    a = math.radians(-64 + 128 * t + alea.uniform(-4, 4))
                    l = (
                        l0
                        * (0.74 + 0.36 * math.sin(math.pi * (0.12 + 0.8 * t)))
                        * alea.uniform(0.86, 1.06)
                    )
                    x2, y2 = 3 + l * math.cos(a), -5 + l * math.sin(a) + 0.018 * l * l
                    cx, cy = (
                        3 + l * 0.55 * math.cos(a - 0.34),
                        -7 + l * 0.6 * math.sin(a - 0.34) - 2,
                    )
                    c = tons[i % 3]
                    courbe(
                        2 + alea.uniform(-1, 1),
                        -5 + 3 * (t - 0.5),
                        cx,
                        cy,
                        x2,
                        y2,
                        c,
                        0.62 - 0.12 * rang,
                    )
                    if detail:
                        for k in range(3, 9):
                            u = k / 9
                            px = (1 - u) ** 2 * 2 + 2 * u * (1 - u) * cx + u * u * x2
                            py = (1 - u) ** 2 * -5 + 2 * u * (1 - u) * cy + u * u * y2
                            for s in (-1, 1):
                                b = a + s * 0.5
                                ligne(
                                    px,
                                    py,
                                    px + 1.5 * math.cos(b),
                                    py + 1.5 * math.sin(b),
                                    rgba(c, 150),
                                    0.12,
                                )
            for s in (0, 1):  # filets caudaux
                trait(
                    trace(
                        (4, -3),
                        (16 + 3 * s, 4, 20 - 4 * s, 16, 14 + 8 * s, 27),
                        ferme=False,
                    ),
                    "#3A1A22",
                    0.2,
                )
            # Corps brun-marron
            corps = trace(
                (-6.2, -9.6),
                (-8.0, -5.0, -6.6, -0.2, -2.4, 1.8),
                (1.2, 2.8, 4.6, 0.8, 6.4, -2.4),
                (4.2, -6.4, 1.0, -10.4, -2.4, -12.4),
            )
            remplir(corps, degrade(-7, -6, 6, -2, "#B9704A", "#8E4430", "#5E2A28"))
            with decoupe(corps):
                pelage(
                    [(-5, -7), (-3.6, -3), (0, 0)],
                    5,
                    1.0,
                    0.4,
                    1,
                    ("#E2A06E", "#6E3430"),
                    0.1,
                    3,
                    190,
                )
                halo(-6.0, -4.6, 2.0, 4, "#FFC08A", 120)
            aile = trace(
                (-2.0, -10.6),
                (3.4, -8.6, 7.0, -4.4, 9.4, 1.0),
                (5.0, 1.2, 1.0, -0.8, -1.4, -4.4),
                (-2.8, -6.8, -3.0, -9, -2.0, -10.6),
            )
            remplir(aile, degrade(-2, -10, 9, 0, "#C97E50", "#8E4430", "#4A2028"))
            with decoupe(aile):
                for k in range(7):
                    courbe(
                        -1.0 + k * 0.7,
                        -8 + k * 0.7,
                        3 + k * 0.4,
                        -5 + k * 0.6,
                        8.4 - k * 0.6,
                        1,
                        rgba("#FFC08A", 150),
                        0.17,
                    )
            ovale(-0.6, -9.6, 1.6, 0.62, "#FFC93E")
            # Gorge émeraude, collier jaune, tête d'or
            remplir(
                trace(
                    (-7.0, -9.6),
                    (-8.4, -12.4, -7.4, -15.0),
                    (-3.6, -15.4, -1.8, -13.0),
                    (-1.8, -10.4, -4.0, -8.6),
                    (-5.6, -8.2, -7.0, -9.6),
                ),
                "#FFD23E",
            )
            remplir(
                trace(
                    (-7.6, -10.6),
                    (-9.0, -13, -8.2, -15.0),
                    (-5.0, -15.4, -3.6, -13.6),
                    (-3.8, -10.8, -5.6, -9.8),
                    (-6.8, -9.6, -7.6, -10.6),
                ),
                radial(-7.4, -13.2, 4.6, "#8EF6A0", "#1FA85E", "#0C4A3A"),
            )
            tete = trace(
                (-8.6, -14.0),
                (-9.4, -17.4, -7.0, -19.0, -4.8, -18.4),
                (-2.4, -17.6, -1.4, -14.8, -1.8, -12.4),
                (-3.2, -14.4, -5.4, -14.8, -8.6, -14.0),
            )
            remplir(tete, radial(-6.0, -17.4, 6.4, "#FFF6A8", "#FFD23E", "#E99A1E"))
            remplir(
                trace(
                    (-8.8, -14.2),
                    (-9.4, -15.8, -8.6, -16.8),
                    (-7.6, -15.8, -7.2, -14.6),
                ),
                "#12302A",
            )
            remplir(
                trace(
                    (-8.7, -16.4),
                    (-11.4, -16.6, -13.4, -14.8),
                    (-11.0, -14.6, -8.7, -14.5),
                ),
                degrade(0, -16.4, 0, -14.4, "#D9E6F2", "#7E9AB9"),
            )
            trait(
                trace((-8.8, -15.4), (-11.0, -15.4, -13.2, -14.8), ferme=False),
                "#3E5A7A",
                0.14,
            )
            oeil(-6.6, -16.4, 0.66, "#FFE23E", "#3A2A1A")
            for px in (-2.4, 0.2):
                ligne(px, 1.6, px - 0.4, 3.4, "#8E6A66", 0.5)
                for k in range(3):
                    courbe(
                        px - 0.4,
                        3.2,
                        px - 1.4 + k * 0.7,
                        3.4,
                        px - 1.4 + k * 0.7,
                        4.6,
                        "#8E6A66",
                        0.36,
                    )

    # 1.7 -- Masque du Sepik ---------------------------------------------------

    def masque(x, y, e):
        noir, rouge, blanc, ocre = "#2A1A1E", "#B9382A", "#FFF3D6", "#E2962E"
        with repere(x, y, e):
            halo(1, 2, 13, 17, "#0A1430", 130)
            for i in range(27 if detail else 15):  # couronne de plumes de casoar
                t = i / ((27 if detail else 15) - 1)
                a = -172 + 164 * t
                plume(
                    6.4 * math.cos(math.radians(a)),
                    -5 + 7 * math.sin(math.radians(a)),
                    a,
                    7.4 + 1.4 * math.sin(math.pi * t),
                    1.0,
                    ("#2A1A1E", "#5E2E2A", "#C8402E")[i % 3],
                    rgba("#FFD9A0", 110),
                )
            contour = trace(
                (0, -14.4),
                (7.0, -13.4, 7.8, -4.0),
                (7.6, 4.0, 3.4, 11.0),
                (1.6, 14.4, 0, 14.6),
                (-1.6, 14.4, -3.4, 11.0),
                (-7.6, 4.0, -7.8, -4.0),
                (-7.0, -13.4, 0, -14.4),
            )
            remplir(contour, degrade(-8, 0, 8, 0, "#F2A25E", "#B9683E", "#6E3A30"))
            with decoupe(contour):
                for k in range(7):  # volutes emboîtées
                    d = 1 - k * 0.12
                    c = (rouge, blanc, noir, ocre)[k % 4]
                    trait(
                        trace(
                            (0, -13.6 * d),
                            (6.6 * d, -12.6 * d, 7.2 * d, -4.0 * d),
                            (7.0 * d, 4.0 * d, 3.2 * d, 10.4 * d),
                            (0, 13.6 * d),
                            (-3.2 * d, 10.4 * d),
                            (-7.0 * d, 4.0 * d, -7.2 * d, -4.0 * d),
                            (-6.6 * d, -12.6 * d, 0, -13.6 * d),
                        ),
                        c,
                        0.62,
                    )
                for s in (-1, 1):
                    for r, c in ((2.9, noir), (2.5, blanc), (1.9, rouge), (1.4, blanc)):
                        ovale(s * 3.3, -3.6, r, r * 0.8, c)
                    ovale(
                        s * 3.3,
                        -3.6,
                        0.98,
                        0.78,
                        radial(
                            s * 3.3 - 0.3, -3.9, 1.1, "#FFF6DC", "#D9B98A", "#5E4030"
                        ),
                    )
                    courbe(s * 0.9, -7.4, s * 3.6, -8.8, s * 6.4, -5.8, noir, 0.7)
                    courbe(s * 1.6, 3.2, s * 4.6, 2.4, s * 4.9, -0.6, blanc, 0.36)
                    for k in range(5):
                        ovale(s * (2.0 + 0.6 * k), 4.4 - 0.7 * k, 0.24, 0.24, blanc)
            remplir(
                trace(
                    (-0.9, -6.8),
                    (0.9, -6.8),
                    (1.3, 1.0),
                    (2.1, 3.4),
                    (0, 4.9, -2.1, 3.4),
                    (-1.3, 1.0),
                ),
                degrade(-2, 0, 2, 0, "#FFC07E", "#C97844", "#6E3A30"),
            )
            trait(trace((-2.6, 3.6), (0, 6.4, 2.6, 3.6), ferme=False), blanc, 0.5)
            remplir(trace((-2.5, 7.6), (0, 6.2, 2.5, 7.6), (0, 10.0, -2.5, 7.6)), noir)
            for k in range(5):
                remplir(
                    trace(
                        (-1.6 + k * 0.66, 7.1),
                        (-1.3 + k * 0.66, 8.1),
                        (-1.0 + k * 0.66, 7.1),
                    ),
                    blanc,
                )
            for i in range(9):  # cauris
                a = math.radians(200 + i * 17.5)
                ovale(7.3 * math.cos(a), -5 + 8.9 * math.sin(a), 0.6, 0.42, blanc)
            for i in range(17):
                courbe(
                    -3.2 + i * 0.4,
                    12.6,
                    -3.6 + i * 0.45,
                    15,
                    -4.0 + i * 0.5,
                    17.4 + 0.6 * math.sin(i),
                    ("#D9B06A", "#B98A4A")[i % 2],
                    0.3,
                )

    # 1.8 -- Premier plan ------------------------------------------------------

    def orchidee(x, y, r, angle):
        for a in (0, 120, 240):
            plume(x, y, angle + a - 90, r, r * 0.27, "#C83E9E", rgba("#FFD9F2", 160))
        for a in (60, 300):
            plume(
                x,
                y,
                angle + a - 90,
                r * 1.02,
                r * 0.42,
                "#EE6AC0",
                rgba("#FFE9F7", 200),
            )
        with repere(x, y, r, angle):
            remplir(
                trace(
                    (-0.12, 0),
                    (-0.42, 0.3, -0.24, 0.66),
                    (0, 0.84, 0.24, 0.66),
                    (0.42, 0.3, 0.12, 0),
                ),
                "#8E1E7A",
            )
            ovale(0, 0.12, 0.15, 0.17, "#FFE27A")

    def premier_plan():
        alea = random.Random(18)
        for x, y, a, l, g, c in (
            (-3, 101, -66, 24, 5.4, "#17564E"),
            (6, 102, -40, 20, 5.0, "#1F7A56"),
            (102, 101, -118, 24, 5.4, "#17564E"),
            (92, 103, -146, 20, 5.0, "#1F7A56"),
            (40, 104, -110, 15, 4.4, "#1F7A56"),
            (58, 104, -60, 15, 4.4, "#17564E"),
            (24, 104, -86, 13, 4.2, "#2F9A5E"),
            (76, 104, -88, 14, 4.2, "#2F9A5E"),
        ):
            feuille(x, y, a, l, g, c, "#A9DC8A")
        for x, y, a in ((48, 102, -74), (52, 102, -108), (33, 102, -128)):
            fronde(x, y, a, 15, "#17564E", "#7EC96A", alea.uniform(-0.2, 0.2), 1.0, 24)
        trait(trace((90, 102), (88, 92, 80, 88.6), ferme=False), "#5E8A3E", 0.5)
        for x, y, r, a in (
            (91, 93.4, 3.0, 12),
            (85.4, 89.6, 3.0, -10),
            (79.4, 88.4, 2.5, -24),
            (95.6, 97.4, 3.0, 26),
        ):
            orchidee(x, y, r, a)
        branche(
            [(-3, 90), (10, 87.4), (24, 88.6), (42, 85.9), (55, 87.6), (60, 85.4)],
            (1.9, 1.7, 1.5, 1.2, 0.8, 0.3),
            "#3A2430",
            "#7E5240",
            "#E2AC78",
        )

    # 1.9 -- Drapeau -----------------------------------------------------------

    def drapeau():
        l, h = 17.4, 13.05
        with cadre_drapeau(l, h):
            painter.fillRect(QRectF(0, 0, l, h), QColor("#000000"))
            remplir(trace((0, 0), (l, 0), (l, h)), "#C8102E")
            painter.scale(l / 768, h / 576)
            for x, y, r in (
                (192, 176, 34),
                (107.5, 292, 34),
                (269, 284, 34),
                (192, 446, 34),
                (230.4, 380, 17),
            ):
                remplir(etoile(x, y, r), "#FFFFFF")

            for contour in OISEAU:
                points = [tuple(map(float, p.split(","))) for p in contour.split()]
                remplir(trace(*points), "#FFCD00")

    # 1.10 -- Composition ------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        tavurvur()
        volee(((66, 24, 0.7), (69.6, 22.4, 0.55), (62.8, 22.8, 0.5)), "#4A3A6E")
        rive()
        fleuve()
        rive()
        haus_tambaran(72, 67.6, 0.98)
        danseurs()
        pirogue(16.6, 64.2, 0.58)
        premier_plan()
        paradisier(41, 82.0, 1.0, -1)
        masque(75.6, 86.4, 0.82)
        assombrir_bords("#0E1030", 100)
        drapeau()
    finally:
        painter.restore()
