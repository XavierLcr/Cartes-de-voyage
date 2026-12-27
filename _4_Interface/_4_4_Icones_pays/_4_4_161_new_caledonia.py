################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.161 – Nouvelle-Calédonie                                                 #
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


def draw_new_caledonia_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    Le Cœur de Voh se découpe dans la mangrove, face au lagon, au phare Amédée
    et aux grandes cases de bois du centre culturel Tjibaou bordées de pins
    colonnaires. Au premier plan un cagou huppé, oiseau emblème du pays, et une
    flèche faîtière kanak ; les deux drapeaux flottent côte à côte.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (58.0, 13.0)
    HORIZON = 35.0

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

    def assombrir_bords(couleur, alpha, x=52, y=46):
        bords = QRadialGradient(QPointF(x, y), 78)
        bords.setColorAt(0.6, rgba(couleur, 0))
        bords.setColorAt(1.0, rgba(couleur, alpha))
        painter.fillRect(QRectF(0, 0, 100, 100), QBrush(bords))

    # 1.2 -- Ciel et lagon -----------------------------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, HORIZON + 1),
            degrade(
                0, 0, 0, HORIZON, "#0F62B8", "#2C93DC", "#7CCBEE", "#CDEDF0", "#FFF0D0"
            ),
        )
        halo(*SOLEIL, 40, 28, "#FFFBE6", 235)
        rayons(*SOLEIL, 24, 70, "#FFFFFF", 26)
        ovale(*SOLEIL, 3.6, 3.6, "#FFFFF4")
        alea = random.Random(5)
        for x, y, l, h in (
            (82, 27, 13, 5.2),
            (34, 25.4, 10, 3.6),
            (8, 30.6, 9, 3.4),
            (90, 9, 8, 2.4),
        ):
            nuage(x, y, l, h, "#FFFFFF", "#FFF0DC", "#9CC2E2", alea, 30)

    def lagon():
        remplir(
            rect(-1, HORIZON, 102, 24),
            degrade(
                0,
                HORIZON,
                0,
                56,
                "#0E5FA8",
                "#127DBC",
                "#1BB3CC",
                "#4FDCD2",
                "#A6F0DC",
                "#E8F7D8",
            ),
        )
        alea = random.Random(44)
        for _ in range(nombre(46)):  # patates de corail
            x, y = alea.uniform(-2, 102), alea.uniform(40.4, 52)
            e = (y - 36) * 0.1
            ovale(
                x,
                y,
                alea.uniform(1, 3.4) * e,
                alea.uniform(0.2, 0.5) * e,
                rgba(alea.choice(("#0E8FA8", "#1F9E9A", "#2C7F96")), 120),
            )
        vagues(HORIZON + 0.8, 54, ("#FFFFFF", "#D8FBF4", "#0E6FB0"), alea, 380)
        ecume = QPainterPath()  # barrière de corail
        for i in range(nombre(150)):
            x = -2 + 104 * alea.random()
            y = 38.6 + 0.5 * math.sin(x * 0.16) + alea.gauss(0, 0.16)
            ecume.addEllipse(
                QPointF(x, y), alea.uniform(0.3, 1.3), alea.uniform(0.08, 0.24)
            )
        ecume.setFillRule(Qt.FillRule.WindingFill)
        remplir(ecume, rgba("#FFFFFF", 235))
        reflets(SOLEIL[0], HORIZON + 0.5, 46, ("#FFFFFF", "#FFF9DC"), alea, 120)

    def phare():
        """Phare Amédée, tour métallique blanche sur son îlot."""
        x, base = 68.0, 43.4
        halo(x, base + 1.0, 15, 1.7, "#C9FFF0", 230)
        ovale(x, base + 0.2, 11, 1.1, "#FFF3D2")
        alea = random.Random(16)
        for i in range(12):
            xa = x - 7.6 + i * 1.4
            feuillu(
                xa,
                base - 0.9 - alea.random() * 0.5,
                1.5,
                1.1,
                "#1F5A3E",
                "#3A8A4E",
                "#A9D06A",
                alea,
                0.55,
            )
        tour = trace(
            (x - 1.25, base - 0.6),
            (x - 0.86, base - 8, x - 0.72, base - 17),
            (x + 0.72, base - 17),
            (x + 0.86, base - 8, x + 1.25, base - 0.6),
        )
        remplir(tour, degrade(x - 1.2, 0, x + 1.2, 0, "#FFFFFF", "#F4F7FA", "#A6BBD4"))
        for k in range(1, 6):
            painter.fillRect(
                QRectF(x - 0.16, base - 2.8 * k, 0.32, 0.6), QColor("#4A6284")
            )
        painter.fillRect(QRectF(x - 1.25, base - 17.5, 2.5, 0.5), QColor("#E9EEF4"))
        for i in range(6):
            ligne(
                x - 1.2 + i * 0.48,
                base - 17.5,
                x - 1.2 + i * 0.48,
                base - 18.3,
                "#6E86A6",
                0.08,
            )
        ligne(x - 1.25, base - 18.3, x + 1.25, base - 18.3, "#6E86A6", 0.1)
        painter.fillRect(
            QRectF(x - 0.62, base - 19.3, 1.24, 1.9),
            degrade(x - 0.6, 0, x + 0.6, 0, "#BFE6F6", "#FFF6C4", "#6E9AC0"),
        )
        remplir(
            trace((x - 0.85, base - 19.3), (x, base - 21, x + 0.85, base - 19.3)),
            "#E9EEF4",
        )
        ligne(x, base - 20.1, x, base - 21.2, "#6E86A6", 0.12)
        for px, hx, h, g in (
            (63.4, 62.4, 5.4, 3),
            (73.6, 74.6, 4.8, 4),
            (75.6, 77.0, 3.7, 5),
        ):
            palmier(
                px,
                base,
                hx,
                base - h,
                0.34,
                g,
                ("#1F6B45", "#2F8A50", "#176048"),
                ("#7A5A4A", "#D9B08A"),
                "#E9F0A0",
                None,
            )
        # Ponton
        for i in range(7):
            ligne(
                77 + i * 1.1,
                base + 0.6 + i * 0.1,
                77 + i * 1.1,
                base + 1.7 + i * 0.12,
                "#6B4A3C",
                0.16,
            )
        ligne(75.6, base + 0.5, 84, base + 1.3, "#A8754E", 0.42)

    def pin_colonnaire(x, base, h, alea):
        penche = alea.uniform(-0.06, 0.06) * h
        ligne(x, base, x + penche, base - h, "#3E3A3A", 0.22)
        for c, d, n in (
            ("#124238", 0.0, 3.4),
            ("#1F6B48", -0.12, 2.6),
            ("#7DB45E", -0.3, 1.1),
        ):
            lot = QPainterPath()
            for _ in range(nombre(h * n) + 6):
                t = alea.random() ** 0.9
                l = (
                    (0.5 + 0.42 * math.sin(math.pi * min(1, t * 1.06)))
                    * (0.32 if t > 0.94 else 1)
                    * (0.55 + 0.05 * h)
                )
                xa, ya = x + penche * t, base - h * t * 0.985 - 0.2
                s = alea.uniform(-1, 1 if d == 0 else 0.2)
                lot.moveTo(xa + d, ya)
                lot.lineTo(xa + d + s * l, ya - 0.3 * abs(s) * l)
            trait(lot, c, 0.34)

    def case_tjibaou(x, base, l, h, sens, alea):
        """Case de Renzo Piano : coque de lattes d'iroko, ouverte sur le ciel."""
        n = 15 if detail else 8

        def cote(s, k):
            """Montant courbe : s de gauche à droite, k part de la hauteur."""
            top = h * (0.84 + 0.2 * math.cos((s * sens - 0.5) * 1.3)) * k
            return lisser(
                [
                    (x + s * l * 0.34, base),
                    (x + s * l * 0.52, base - top * 0.42),
                    (x + s * l * 0.43, base - top * 0.8),
                    (x + s * l * 0.3, base - top),
                ],
                6,
            )

        rangs = [-1 + 2 * i / (n - 1) for i in range(n)]
        for k, sombre in ((0.95, True), (0.84, False)):
            lisses = [cote(s, k) for s in rangs]
            coque = trace(*lisses[0], *[c[-1] for c in lisses[1:-1]], *lisses[-1][::-1])
            if sombre:
                remplir(
                    coque,
                    degrade(
                        x - l * 0.5,
                        0,
                        x + l * 0.5,
                        0,
                        rgba("#8E5238", 170),
                        rgba("#4E2A30", 190),
                    ),
                )
                continue
            remplir(
                coque,
                degrade(
                    x - l * 0.5,
                    0,
                    x + l * 0.5,
                    0,
                    "#FFD69A",
                    "#E0A062",
                    "#A8623E",
                    "#7A4236",
                ),
            )
            with decoupe(coque):
                lattes = QPainterPath()
                for j in range(int(h * 1.5)):
                    lattes.moveTo(x - l, base - j * 0.66)
                    lattes.quadTo(x, base - j * 0.66 + 0.4, x + l, base - j * 0.66)
                trait(lattes, rgba("#5E3230", 130), 0.14)
        for s in rangs:
            trait(
                trace(*cote(s, 1.0 + alea.uniform(-0.03, 0.05)), ferme=False),
                mix("#FFEBC4", "#5E3230", 0.5 + 0.5 * s),
                0.17,
            )

    def presqu_ile():
        alea = random.Random(31)
        remplir(
            trace(
                (-2, 47),
                (4, 44.6),
                (16, 43.8, 28, 44.6),
                (38, 45.4, 44, 48.2),
                (30, 50.4, 10, 51),
                (-2, 52),
            ),
            degrade(0, 44, 0, 52, "#2E7A50", "#1F5C48"),
        )
        remplir(
            trace((8, 50.8), (26, 50.6, 44, 48.0), (40, 49.8, 22, 51.8, 8, 51.8)),
            "#F6E6BC",
        )
        for x, h in (
            (1.2, 15),
            (3.0, 11.6),
            (6.2, 13.4),
            (37.8, 12.6),
            (39.8, 9.6),
            (41.4, 7.4),
        ):
            pin_colonnaire(x, 46.2 + abs(x - 20) * 0.05, h, alea)
        for x, l, h, s in (
            (12.0, 5.2, 10.4, 1),
            (17.8, 6.0, 13.0, 1),
            (24.4, 6.6, 14.6, 1),
            (30.6, 5.4, 11.2, 1),
            (35.0, 4.0, 8.0, 1),
        ):
            case_tjibaou(x, 47.4, l, h, s, alea)
        for x in range(-1, 44, 2):
            feuillu(
                x + alea.uniform(-0.7, 0.7),
                48.0 + 0.3 * math.sin(x),
                1.9,
                1.25,
                "#174838",
                "#2F7A4A",
                "#A6CB62",
                alea,
                0.6,
            )

    # 1.3 -- Mangrove et Cœur de Voh -------------------------------------------

    def mangrove():
        alea = random.Random(98)
        remplir(
            trace(
                (-1, 54), (20, 51.6, 48, 53), (76, 54.4, 101, 51), (101, 101), (-1, 101)
            ),
            degrade(0, 52, 0, 90, "#3F8A5C", "#2A6E4E", "#174A3E"),
        )
        # Tannes sableuses et bras de mer
        remplir(
            trace(
                (56, 54.6),
                (72, 55.6, 90, 53.6, 101, 53),
                (101, 60),
                (88, 58, 74, 60.4, 56, 54.6),
            ),
            degrade(0, 53, 0, 60, "#F2E0C0", "#C9B49C"),
        )
        bras = lisser(
            [
                (103, 63),
                (90, 61.4),
                (80, 65),
                (72, 62.6),
                (64, 57.6),
                (57, 60.4),
                (50, 56),
                (42, 54.4),
            ],
            9,
        )
        remplir(ruban(bras, (2.6, 1.9, 1.5, 1.1, 0.8, 0.5, 0.2)), "#0F4A4A")
        remplir(
            ruban(bras, (2.2, 1.6, 1.2, 0.85, 0.6, 0.35, 0.1)),
            degrade(100, 0, 44, 0, "#2FA8C4", "#7CDCE0"),
        )
        bras = lisser(
            [(-3, 74), (6, 71), (12, 74.6), (18, 81), (28, 84), (38, 90), (44, 102)], 9
        )
        remplir(ruban(bras, (1.6, 1.5, 1.5, 1.7, 2.0, 2.4, 3.0)), "#0F4A4A")
        remplir(
            ruban(bras, (1.2, 1.1, 1.1, 1.3, 1.6, 2.0, 2.5)),
            degrade(0, 70, 40, 100, "#7CDCE0", "#1F8FB4"),
        )
        # Palétuviers vus d'en haut
        zones = [[], [], []]
        for _ in range(nombre(2600)):
            p = alea.random()
            x, y = alea.uniform(-1, 101), 53.6 + p * 46
            r = (0.24 + 0.62 * p) * alea.uniform(0.7, 1.3)
            zones[alea.randrange(3)].append((QPointF(x, y), r, r * 0.66))
        lit = QPainterPath()
        lit.addRect(QRectF(0, 50, 100, 50))
        masque = QPainterPath()
        masque.setFillRule(Qt.FillRule.WindingFill)
        for axe, w in (
            (
                lisser(
                    [
                        (103, 63),
                        (90, 61.4),
                        (80, 65),
                        (72, 62.6),
                        (64, 57.6),
                        (57, 60.4),
                        (50, 56),
                        (42, 54.4),
                    ],
                    9,
                ),
                (2.0, 1.4, 1.0, 0.7, 0.5, 0.3, 0.1),
            ),
            (bras, (1.0, 0.9, 0.9, 1.1, 1.4, 1.8, 2.2)),
        ):
            masque.addPath(ruban(axe, w))
        masque.addPath(
            trace(
                (58, 55),
                (72, 56, 90, 54, 101, 53),
                (101, 59),
                (88, 57.4, 74, 59.6, 58, 55),
            )
        )
        with decoupe(lit.subtracted(masque)):
            for lot, c in zip(zones, ("#1C5A42", "#46985A", "#8CC465")):
                painter.setBrush(rgba(c, 165))
                for t in lot:
                    painter.drawEllipse(*t)
        # Le cœur : clairière naturelle de sel et de salicornes
        x, y = 41, 67.4
        pts = []
        for i in range(72):
            t = i * math.pi / 36
            u = 16 * math.sin(t) ** 3
            v = (
                13 * math.cos(t)
                - 5 * math.cos(2 * t)
                - 2 * math.cos(3 * t)
                - math.cos(4 * t)
            )
            a = math.radians(-14)
            u, v = u * math.cos(a) - v * math.sin(a), u * math.sin(a) + v * math.cos(a)
            k = 1 + alea.uniform(-0.012, 0.012)
            pts.append((x + 0.96 * u * k, y - 0.62 * v * k))
        contour = trace(*pts)
        trait(contour, rgba("#0C3A34", 150), 1.5)
        trait(contour, "#BFE08A", 0.6)
        remplir(
            contour,
            degrade(
                x - 14,
                y - 8,
                x + 12,
                y + 10,
                "#FFF0D2",
                "#E9CBA4",
                "#C99E86",
                "#A97E7E",
            ),
        )
        with decoupe(contour):
            trait(contour, rgba("#7FA05A", 150), 1.7)
            for _ in range(nombre(330)):
                xa, ya = x + alea.uniform(-16, 16), y + alea.uniform(-11, 12)
                ovale(
                    xa,
                    ya,
                    alea.uniform(0.1, 0.5),
                    alea.uniform(0.07, 0.24),
                    rgba(
                        alea.choice(("#8E6A66", "#FFF9E6", "#9CB070", "#B5806E")), 130
                    ),
                )
            for _ in range(nombre(12)):
                xa, ya = x + alea.uniform(-12, 10), y + alea.uniform(-7, 7)
                courbe(
                    xa,
                    ya,
                    xa + 2,
                    ya - 0.6,
                    xa + alea.uniform(3, 6),
                    ya + 0.4,
                    rgba("#FFFFFF", 120),
                    0.3,
                )

    # 1.4 -- Flèche faîtière ---------------------------------------------------

    def profil_de_fleche():
        """Silhouette du drapeau kanak, centrée sur le disque (rayon 147,48)."""
        p = QPainterPath()
        p.setFillRule(Qt.FillRule.WindingFill)
        p.addPath(
            trace(
                (-59.4, 135.4),
                (0.8, 160, 57.2, 136.9),
                (35.9, 113.9, 25, 104.9),
                (14.4, 96.1, -17, 96.4, -27.7, 104.9),
                (-36.6, 111.9, -62.2, 137.9, -59.4, 135.4),
            )
        )
        for y, rx, ry in ((68, 16.5, 24), (3.5, 20, 12.7), (-55, 20, 20)):
            p.addEllipse(QPointF(0, y), rx, ry)
        p.addPath(
            trace(
                (24, -129.5),
                (25.7, -126.6, 22.1, -120.1),
                (4.7, -88.7, -12.8, -88, -16.1, -85.3),
                (-19.8, -82.3, -21.3, -82.5),
                (-21.1, -85.2, -20.8, -96.2, -20.7, -97.3),
                (-18, -111.9, 4.1, -111.7, 21.5, -126.7),
            )
        )
        for s in (-1, 1):
            p.addPath(
                trace(
                    (s * 34.5, -62),
                    (s * 30.6, -50.8, s * 30, -39.5),
                    (s * 29.1, -21.5, s * 11.8, -21, 0, -21),
                    (0, -31),
                    (s * 8.9, -31, s * 16.6, -32.3, s * 23, -45.5),
                    (s * 26.2, -52, s * 34.5, -62),
                )
            )
            p.addPath(
                trace(
                    (s * 35, 83),
                    (s * 28.7, 75.2, s * 21.3, 57),
                    (s * 17.5, 47.5, s * 8.4, 42, 0, 42),
                    (0, 28),
                    (s * 19, 28, s * 28.2, 35, s * 29.1, 45.4),
                    (s * 31.1, 66.5, s * 35, 83),
                )
            )
            p.addPath(rect(min(0, s * 25), 19, 25, 6))
            p.addPath(rect(min(0, s * 25), -18, 25, 6))
        p.addPath(rect(-3, -147, 6, 252))
        return p

    def fleche_faitiere(x, y, e):
        """Flèche en bois de houp, visage d'ancêtre et conque au sommet."""
        with repere(x, y, e):
            halo(0, 150, 90, 14, "#0A2A2A", 190)
            remplir(
                trace((-30, 260), (-16, 120), (16, 120), (30, 260)),
                degrade(-20, 0, 20, 0, "#7A4632", "#C98A58", "#4A2A2C"),
            )
            p = profil_de_fleche()
            for dx, c in ((5, "#2E1820"), (0, "#8A5236")):
                painter.save()
                painter.translate(dx, dx * 0.4)
                trait(p, c, 9)
                painter.restore()
            remplir(p, degrade(-40, 0, 45, 0, "#F0BE82", "#C98650", "#7A4632"))
            with decoupe(p):
                alea = random.Random(2)
                fibres = QPainterPath()
                for _ in range(nombre(110)):
                    xa, ya = alea.uniform(-60, 60), alea.uniform(-140, 140)
                    fibres.moveTo(xa, ya)
                    fibres.quadTo(xa + 2, ya + 10, xa, ya + alea.uniform(12, 30))
                trait(fibres, rgba("#5A2E26", 90), 1.1)
            ovale(0, -55, 24, 26, "#4A2620")  # visage
            ovale(
                -1.5,
                -56,
                21,
                23,
                degrade(-20, 0, 20, 0, "#F6CB90", "#C98650", "#8A4E38"),
            )
            remplir(trace((-19, -66), (0, -82, 19, -66), (0, -72, -19, -66)), "#5A2E26")
            for s in (-1, 1):
                ovale(s * 8.5 - 1, -58, 5.4, 3.6, "#3A1A1C")
                ovale(s * 8.5 - 1, -58, 3.4, 2.0, "#FFF0CE")
                ovale(s * 8.5 - 1, -58, 1.5, 1.7, "#1A0E12")
            remplir(trace((-3, -60), (1, -60), (6, -46), (-1, -43, -8, -46)), "#E0A268")
            ovale(-1, -38.5, 8.5, 3.6, "#3A1A1C")
            ligne(-8, -38.5, 6, -38.5, "#FFF0CE", 1.4)
            for y in (3.5, 68):
                ovale(-2, y, 9, 6 if y < 10 else 13, "#5A2E26")
                ovale(-3, y - 0.5, 5.6, 3.6 if y < 10 else 9, "#E0A268")

    # 1.5 -- Cagou -------------------------------------------------------------

    def cagou(x, y, e):
        clair, moyen, gris = "#FFFFFF", "#D3DDE9", "#8FA3BF"
        with repere(x, y, e):
            halo(2, 0.6, 14, 1.8, "#08241E", 190)
            # Pattes orangées
            for dx, pied, c in ((3.6, 6.4, "#C9502A"), (-0.6, -2.6, "#F27A36")):
                trait(
                    trace((dx, -8.4), (dx + 1.0, -5.0), (pied, 0), ferme=False), c, 0.95
                )
                for a in (-2.6, -1.5, 1.2):
                    courbe(pied, 0, pied + a * 0.5, -0.3, pied + a, 0.5, c, 0.6)
                ligne(dx + 0.8, -4.9, pied - 0.1, -0.4, rgba("#FFD29A", 170), 0.2)
            # Queue
            for i in range(5):
                plume(
                    9.5,
                    -13.2 + i * 0.7,
                    10 + i * 6,
                    9.6 - i * 0.6,
                    1.3,
                    mix("#A9B9CF", "#5E7090", i / 4),
                    "#4E5E7E",
                )
            # Aigrette dressée
            for i in range(13):
                a = math.radians(-128 + i * 10.4)
                l = 13.8 - 0.06 * (i - 5) ** 2
                bx, by = -7.0 + 0.24 * i, -27.4 + 0.1 * i
                axe = lisser(
                    [
                        (bx, by),
                        (
                            bx + l * 0.5 * math.cos(a - 0.12),
                            by + l * 0.5 * math.sin(a - 0.12),
                        ),
                        (bx + l * math.cos(a + 0.16), by + l * math.sin(a + 0.16)),
                    ],
                    7,
                )
                remplir(
                    ruban(axe, (0.32, 0.72, 0.8, 0.1)),
                    mix("#FFFFFF", "#9DB0CC", (i * 5 % 13) / 13),
                )
                trait(trace(*axe[:-1], ferme=False), rgba("#6E82A4", 130), 0.1)
            corps = trace(
                (-9.4, -21.6),
                (-9.0, -19, -9.6, -17, -9.4, -14.6),
                (-9.0, -9.6, -4.0, -6.4, 1.6, -7.0),
                (6.6, -7.6, 9.6, -10, 11.6, -12.6),
                (8.0, -17.4, 2.4, -19.4, -2.4, -21.6),
                (-3.6, -22.6, -3.8, -23.6, -3.8, -25),
            )
            remplir(corps, degrade(-9, -20, 6, -7, clair, moyen, gris))
            with decoupe(corps):
                plumes(
                    [(-9.4, -20), (-9.6, -15), (-6.6, -9.6)],
                    [(-3.0, -20), (-1.4, -14), (2.4, -8)],
                    5,
                    12,
                    58,
                    2.3,
                    0.7,
                    ("#FFFFFF", "#C6D2E2", "#EFF4FA"),
                )
            # Aile repliée, rémiges barrées
            for i in range(6):
                plume(
                    3.6 + i * 0.5,
                    -15.4 + i * 0.9,
                    24 + i * 3,
                    11.6 - i * 0.8,
                    1.05,
                    ("#4E5E7C", "#6E80A0")[i % 2],
                    "#C6D2E2",
                )
            aile = trace(
                (-3.4, -20.4),
                (3.0, -20.2, 9.4, -16.4, 13.0, -11.6),
                (8.4, -9.4, 2.0, -9.4, -1.8, -12.6),
                (-4.4, -15, -4.8, -18.4, -3.4, -20.4),
            )
            remplir(aile, degrade(-4, -20, 10, -9, "#DCE5F0", "#A6B8D0", "#7488A8"))
            with decoupe(aile):
                plumes(
                    [(-3.2, -20), (3, -19), (9, -15.4)],
                    [(-3.6, -14), (1.4, -10.4), (10, -10.4)],
                    5,
                    8,
                    lambda s, t: 34 + 6 * s,
                    3.4,
                    1.0,
                    ("#E9EFF6", "#8094B4", "#BCCADE"),
                    rgba("#5E7090", 130),
                )
            trait(
                trace(
                    (-3.4, -20.4), (3.0, -20.2, 9.4, -16.4, 13.0, -11.6), ferme=False
                ),
                rgba("#FFFFFF", 200),
                0.26,
            )
            # Tête, bec corail et œil rouge
            remplir(
                trace(
                    (-10.4, -26.4),
                    (-13.6, -26.0, -16.4, -24.6, -17.6, -22.8),
                    (-14.6, -23.2, -12.0, -23.4, -9.8, -23.6),
                ),
                degrade(0, -26.5, 0, -22.8, "#FFA04E", "#E2502A"),
            )
            courbe(-17.2, -23.2, -13.4, -24.4, -10.0, -24.6, "#8E2A1E", 0.18)
            remplir(
                trace(
                    (-10.8, -25.2),
                    (-10.9, -28.0, -7.8, -29.4, -5.2, -28.0),
                    (-2.9, -26.6, -2.6, -24, -2.2, -21.4),
                    (-2.0, -19, -3.4, -17, -5.6, -17.2),
                    (-8.2, -17.4, -9.6, -19, -9.4, -21.4),
                    (-9.6, -22.6, -10.6, -23.2, -10.8, -25.2),
                ),
                degrade(-10, -28, -2, -17, "#FFFFFF", "#F4F7FA", "#D3DDE9", "#C6D2E2"),
            )
            if detail:
                plumes(
                    [(-9.2, -21.4), (-6, -20.8), (-2.8, -21.2)],
                    [(-8.8, -18), (-6, -17.6), (-3.2, -18)],
                    2,
                    7,
                    74,
                    2.0,
                    0.6,
                    ("#F4F7FA", "#DCE5F0", "#FFFFFF"),
                )
            oeil(-8.0, -25.6, 0.86, "#C8322A", "#5E7090")

    # 1.6 -- Premier plan ------------------------------------------------------

    def fleur_d_hibiscus(x, y, r, angle, bord, coeur_):
        corolle(x, y, r, 5, angle, bord, coeur_, 0.62, 0, 0.9, 0.16)
        a = math.radians(angle - 30)
        courbe(
            x,
            y,
            x + r * 0.5 * math.cos(a),
            y + r * 0.5 * math.sin(a),
            x + r * 0.95 * math.cos(a),
            y + r * 0.95 * math.sin(a) - 0.2 * r,
            "#FFE9A0",
            0.09 * r,
        )
        for k in range(7):
            t = 0.62 + 0.05 * k
            ovale(
                x + r * t * math.cos(a) + 0.09 * r * (-1) ** k,
                y + r * t * math.sin(a) - 0.14 * r * t,
                0.055 * r,
                0.055 * r,
                "#FFC93A",
            )

    def premier_plan():
        alea = random.Random(77)
        remplir(
            trace((-1, 101), (-1, 92), (12, 87.4, 28, 95, 40, 99), (52, 101)),
            degrade(0, 88, 0, 100, "#A9583A", "#5E2E30"),
        )
        remplir(
            trace((101, 101), (101, 84), (90, 84.6, 74, 89, 60, 95), (50, 101)),
            degrade(0, 85, 0, 101, "#C46A40", "#6E3432"),
        )
        for _ in range(nombre(70)):  # terre rouge de nickel
            x, y = alea.uniform(52, 101), alea.uniform(88, 101)
            ovale(
                x,
                max(y, 101 - (x - 48) * 0.28),
                alea.uniform(0.2, 0.8),
                alea.uniform(0.12, 0.36),
                rgba(alea.choice(("#E8965E", "#7A3A32", "#F2B27A")), 170),
            )
        for x, y, a, l in (
            (-1, 97, -62, 17),
            (3, 101, -80, 18),
            (22, 102, -64, 14),
            (27, 103, -40, 13),
            (58, 103, -120, 13),
            (62, 104, -84, 14),
            (67, 104, -58, 11),
            (98, 102, -118, 18),
            (101, 100, -98, 20),
            (92, 104, -128, 13),
        ):
            fronde(
                x,
                y,
                a,
                l,
                alea.choice(("#1F6B45", "#2F8A50", "#17553E")),
                "#D8EB9A",
                0.1,
                0.24,
                20,
            )

    def drapeaux():
        l, h = 15.6, 10.4
        with cadre_drapeau(l, h):
            for i, c in enumerate(("#002654", "#FFFFFF", "#ED2939")):
                painter.fillRect(QRectF(i * l / 3, 0, l / 3 + 0.1, h), QColor(c))
        with cadre_drapeau(l, h, 21.2):
            for i, c in enumerate(("#0035AD", "#ED4135", "#009543")):
                painter.fillRect(QRectF(0, i * h / 3, l, h / 3 + 0.05), QColor(c))
            k = h / 450
            x, y = l / 3, h / 2
            ovale(x, y, 150 * k, 150 * k, "#000000")
            ovale(x, y, 145 * k, 145 * k, "#FAE600")
            with repere(x, y, k):
                remplir(profil_de_fleche(), "#000000")

    # 1.7 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        lagon()
        phare()
        voilier(52, 44.6, 0.7, "#FFFFFF", "#FFD04A", "#E8502E", "#0E6FB0")
        voilier(91, 41.4, 0.42, "#FFFFFF", "#F28A5A", "#2A5A9E", "#0E6FB0")
        presqu_ile()
        mangrove()
        premier_plan()
        fleche_faitiere(13.4, 73, 0.142)
        cagou(76.5, 91.8, 1.28)
        for x, y, r, a, b, c in (
            (30.6, 96.4, 3.4, 10, "#F2433E", "#8E1230"),
            (37.4, 98.8, 2.6, 40, "#FF6A4E", "#9E1A34"),
            (3.6, 92.6, 3.0, 70, "#F2433E", "#8E1230"),
            (96, 95.6, 3.0, 20, "#FFC23E", "#C8322A"),
            (54.6, 98.4, 2.5, 55, "#FFC23E", "#C8322A"),
        ):
            fleur_d_hibiscus(x, y, r, a, b, c)
        assombrir_bords("#062A3A", 95)
        drapeaux()
    finally:
        painter.restore()
