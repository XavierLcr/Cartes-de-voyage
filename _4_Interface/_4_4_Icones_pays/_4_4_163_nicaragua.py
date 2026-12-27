################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.163 – Nicaragua                                                          #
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


def draw_nicaragua_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    Les volcans jumeaux d'Ometepe, Concepción et Maderas, émergent du lac
    Nicaragua derrière la cathédrale de Granada. Un guardabarranco, oiseau
    national à la queue en raquettes, se tient sur un sacuanjoche, le
    frangipanier dont la fleur est l'emblème du pays ; une calèche passe sur
    la place.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (88.0, 21.0)
    HORIZON = 46.0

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

    # 1.2 -- Ciel et lac -------------------------------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, HORIZON + 1),
            degrade(
                0, 0, 0, HORIZON, "#0E5AA8", "#2F93D2", "#86CDE8", "#FFE9C0", "#FFC98A"
            ),
        )
        halo(*SOLEIL, 52, 36, "#FFF3D0", 235)
        rayons(*SOLEIL, 26, 100, "#FFFFFF", 24)
        ovale(*SOLEIL, 4.2, 4.2, radial(*SOLEIL, 4.2, "#FFFFFF", "#FFF7CE"))
        alea = random.Random(15)
        for x, y, l, h in ((60, 21.5, 7, 2.4), (9, 33, 9, 3.4)):
            nuage(x, y, l, h, "#FFFFFF", "#FFEAD0", "#93B6DA", alea, 26)

    def volcan(x, y, l, base, jour, ombre, foret, graine, cratere):
        """Cône régulier ; ravines rayonnant depuis le cratère."""
        alea = random.Random(graine)

        def point(k, t):
            xs, xb = x + cratere * k, x + l * k
            return (
                xs + (xb - xs) * t**1.45,
                y + 0.35 * abs(k) ** 2 * (1 - t) + (base - y) * t**0.86,
            )

        ts = [i / 20 for i in range(21)]
        gauche, droite = [point(-1, t) for t in ts], [point(1, t) for t in ts]
        cone = trace(*gauche[::-1], *droite)
        remplir(
            cone,
            degrade(x - l * 0.6, 0, x + l * 0.7, 0, ombre, mix(ombre, jour, 0.4), jour),
        )
        with decoupe(cone):
            k = -1.0
            while k < 1:
                pas = alea.uniform(0.07, 0.15)
                phase, amp = alea.uniform(0, 6), alea.uniform(0.01, 0.03)
                deb = alea.randint(0, 5)
                a = [point(k + amp * math.sin(7 * t + phase) * t, t) for t in ts]
                b = [point(k + pas * 0.5, t) for t in ts]
                c = [point(k + pas, t) for t in ts]
                remplir(
                    trace(*a[deb:], *b[deb:][::-1]),
                    rgba(mix(ombre, "#101A40", 0.4), 95 - 45 * k),
                )
                remplir(
                    trace(*b[deb:], *c[deb:][::-1]),
                    rgba("#FFE0A6", 28 + 40 * max(0, k)),
                )
                k += pas
            for _ in range(nombre(l * 26)):  # forêt sèche au pied, cendres au sommet
                k, t = alea.uniform(-1, 1), 0.36 + 0.64 * alea.random() ** 0.6
                px, py = point(k, t)
                ovale(
                    px,
                    py,
                    0.3 + 0.35 * t,
                    0.2 + 0.2 * t,
                    rgba(
                        foret[1] if alea.random() < 0.45 + 0.35 * k else foret[0], 170
                    ),
                )
        trait(trace(*droite, ferme=False), rgba("#FFF3CC", 200), 0.24)

    def ometepe():
        volcan(
            37,
            13.4,
            34,
            HORIZON + 1,
            "#B9927A",
            "#3E4A7C",
            ("#2F6A5E", "#8DB06A"),
            4,
            1.9,
        )
        # Panache de la Concepción
        alea = random.Random(33)
        liste = []
        for i in range(26 if detail else 14):
            t = i / (26 if detail else 14)
            liste.append(
                (
                    37.4 + 21 * t**1.15 + alea.uniform(-0.6, 0.6),
                    12.0 - 5.4 * t**0.8 + alea.uniform(-1.1, 1.1) * (0.2 + t),
                    0.7 + 1.9 * t * alea.uniform(0.7, 1.1),
                )
            )
        bouffees(liste, "#FFFFFF", "#FFE2C0", "#A9A4C8")
        halo(37, 13.6, 3, 0.8, "#FFD9A8", 200)
        volcan(
            75,
            28,
            21,
            HORIZON + 1,
            "#8EA07A",
            "#35607A",
            ("#1F6A58", "#8DB06A"),
            9,
            2.8,
        )
        nuage(75, 29.6, 8, 2.6, "#FFFFFF", "#FFEFD8", "#A6BEDC", alea, 22)
        remplir(
            trace(
                (4, HORIZON + 0.8),
                (20, HORIZON - 0.9, 40, HORIZON - 0.8),
                (60, HORIZON - 1.6, 98, HORIZON + 0.8),
            ),
            "#3E8A5E",
        )
        brume(38, 8.6, "#FFE0B4", 120)

    def lac():
        remplir(
            rect(-1, HORIZON, 102, 56),
            degrade(
                0,
                HORIZON,
                0,
                100,
                "#FFDFA8",
                "#7FCBD0",
                "#2F9CC0",
                "#1B7FAE",
                "#136A98",
                "#0D5078",
            ),
        )
        alea = random.Random(8)
        vagues(
            HORIZON + 0.6, 100, ("#FFFFFF", "#D9F6F0", "#1470A2", "#FFE7B8"), alea, 520
        )
        reflets(
            SOLEIL[0], HORIZON + 0.4, 72, ("#FFFFFF", "#FFF3C8", "#FFDFA0"), alea, 230
        )
        # Isletas de Granada
        for x, y, l in (
            (50, 53.4, 3.4),
            (57.6, 56.8, 4.2),
            (47, 60.4, 3.0),
            (68, 52.6, 2.8),
        ):
            halo(x, y + 0.6, l * 1.5, 0.8, "#0E5A86", 170)
            ovale(x, y, l, 0.7, "#6E5A50")
            for i in range(6):
                feuillu(
                    x + (i - 2.5) * l * 0.28,
                    y - 0.7,
                    l * 0.27,
                    l * 0.22,
                    "#1C5A48",
                    "#3A8A54",
                    "#B4D46A",
                    alea,
                    0.5,
                )
            palmier(
                x - l * 0.2,
                y - 0.6,
                x - l * 0.5,
                y - 4.4,
                0.3,
                int(x),
                ("#1F6B45", "#2F8A50"),
                ("#7A5A4A", "#D9B08A"),
                "#E9F0A0",
                None,
            )
            remplir(rect(x + l * 0.1, y - 1.7, 1.4, 1.2), "#F7E4C2")
            remplir(
                trace(
                    (x + l * 0.1 - 0.3, y - 1.7),
                    (x + l * 0.1 + 0.7, y - 2.5),
                    (x + l * 0.1 + 1.7, y - 1.7),
                ),
                "#C8553A",
            )
        for x, y, e, c in (
            (62.6, 62.4, 1.0, "#E8502E"),
            (52.6, 66.6, 1.3, "#2A6AB0"),
        ):  # pangas
            ovale(x, y + 0.4 * e, 4.2 * e, 0.4 * e, rgba("#0E4A74", 150))
            remplir(
                trace(
                    (x - 3.8 * e, y - 1.0 * e),
                    (x + 3.4 * e, y - 0.9 * e),
                    (x + 4.4 * e, y - 1.6 * e),
                    (x + 3.4 * e, y + 0.4 * e),
                    (x - 3.2 * e, y + 0.4 * e),
                ),
                c,
            )
            ligne(
                x - 3.8 * e, y - 1.0 * e, x + 4.2 * e, y - 1.2 * e, "#FFF3DC", 0.26 * e
            )
            for s in (-2.4, 1.6):
                ligne(x + s * e, y - 1 * e, x + s * e, y - 3.4 * e, "#6E4A3E", 0.16 * e)
            remplir(
                trace(
                    (x - 3.0 * e, y - 3.3 * e),
                    (x - 0.4 * e, y - 4.1 * e, x + 2.3 * e, y - 3.3 * e),
                ),
                "#FFF3DC",
            )
            for i in range(3):
                passant(
                    x + (-1.6 + 1.3 * i) * e,
                    y - 0.6 * e,
                    0.42 * e,
                    ("#FFD04A", "#FFFFFF", "#E8486A")[i],
                    "#2A3A5E",
                )

    # 1.3 -- Cathédrale de Granada ---------------------------------------------

    OCRE, OCRE_OMBRE, BLANC, BLANC_OMBRE = "#FFC24A", "#C9782E", "#FFFBEE", "#C9C3D6"

    def pan(x, y, l, h):
        """Mur ocre éclairé depuis la droite."""
        remplir(rect(x, y, l, h), degrade(x, 0, x + l, 0, OCRE_OMBRE, OCRE, "#FFD678"))

    def pilastre(x, y, l, h):
        remplir(rect(x, y, l, h), degrade(x, 0, x + l, 0, BLANC_OMBRE, BLANC))
        remplir(rect(x - 0.18, y, l + 0.36, 0.34), BLANC)
        remplir(rect(x - 0.18, y + h - 0.42, l + 0.36, 0.42), BLANC)

    def corniche(x, y, l, e=0.5):
        remplir(
            rect(x - 0.4, y - e, l + 0.8, e),
            degrade(0, y - e, 0, y, BLANC, BLANC_OMBRE),
        )
        ligne(x - 0.3, y + 0.12, x + l + 0.3, y + 0.12, rgba("#7A3A2E", 130), 0.18)

    def baie(x, y, l, h, vitre="#5A2E3A"):
        """Ouverture en plein cintre, encadrée de blanc."""
        for d, c in ((0.28, BLANC), (0, vitre)):
            remplir(
                trace(
                    (x - l / 2 - d, y),
                    (x - l / 2 - d, y - h + l / 2),
                    (x - l / 2 - d, y - h - d, x, y - h - d),
                    (x + l / 2 + d, y - h - d, x + l / 2 + d, y - h + l / 2),
                    (x + l / 2 + d, y),
                ),
                c,
            )

    def dome(x, y, r, nervures=7):
        """Coupole de tuiles rouges à nervures blanches et lanternon."""
        calotte = trace(
            (x - r, y),
            (x - r * 1.08, y - r * 0.95, x - r * 0.45, y - r * 1.3, x, y - r * 1.34),
            (x + r * 0.45, y - r * 1.3, x + r * 1.08, y - r * 0.95, x + r, y),
        )
        remplir(
            calotte,
            degrade(x - r, 0, x + r, 0, "#6E1A28", "#C8322E", "#F2664A", "#E24A38"),
        )
        for i in range(nervures):
            s = -1 + 2 * i / (nervures - 1)
            courbe(
                x + s * r,
                y,
                x + s * r * 1.02,
                y - r * 0.95,
                x,
                y - r * 1.34,
                rgba(BLANC, 200),
                0.06 * r + 0.05,
            )
        remplir(
            rect(x - r * 0.2, y - r * 1.72, r * 0.4, r * 0.42),
            degrade(x - r * 0.2, 0, x + r * 0.2, 0, BLANC_OMBRE, BLANC),
        )
        remplir(
            trace(
                (x - r * 0.27, y - r * 1.7), (x, y - r * 2.3, x + r * 0.27, y - r * 1.7)
            ),
            "#D9402F",
        )
        ligne(x, y - r * 1.95, x, y - r * 2.75, "#FFF3CC", 0.05 * r + 0.06)
        ligne(
            x - r * 0.16,
            y - r * 2.5,
            x + r * 0.16,
            y - r * 2.5,
            "#FFF3CC",
            0.05 * r + 0.06,
        )

    def clocher(x, base):
        l = 7.6
        pan(x, base - 25, l, 25)
        for y, h in ((base - 13, 13), (base - 25, 11.4)):
            for px in (x, x + l - 1.0):
                pilastre(px, y, 1.0, h)
        corniche(x, base - 13, l)
        corniche(x, base - 25, l, 0.7)
        baie(x + l / 2, base, 2.6, 6.2)
        ovale(x + l / 2, base - 9.6, 1.2, 1.2, BLANC)
        ovale(x + l / 2, base - 9.6, 0.82, 0.82, "#5A2E3A")
        baie(x + l / 2, base - 14.4, 2.3, 6.0)
        ovale(x + l / 2, base - 21.6, 1.15, 1.15, BLANC)
        ovale(x + l / 2, base - 21.6, 0.85, 0.85, "#FFF3CC")
        for a in (-90, 20):
            r = math.radians(a)
            ligne(
                x + l / 2,
                base - 21.6,
                x + l / 2 + 0.6 * math.cos(r),
                base - 21.6 + 0.6 * math.sin(r),
                "#3A2030",
                0.14,
            )
        # Beffroi ajouré
        pan(x + 0.9, base - 33, l - 1.8, 7.3)
        for px in (x + 0.9, x + l - 1.7):
            pilastre(px, base - 33, 0.8, 7.3)
        baie(x + l / 2, base - 25.8, 2.5, 5.8, "#3A2030")
        remplir(
            trace(
                (x + l / 2 - 0.8, base - 26.8),
                (x + l / 2 - 0.6, base - 29.4, x + l / 2, base - 29.6),
                (x + l / 2 + 0.6, base - 29.4, x + l / 2 + 0.8, base - 26.8),
            ),
            degrade(x + l / 2 - 1, 0, x + l / 2 + 1, 0, "#8E5A2E", "#FFD67A"),
        )
        corniche(x + 0.9, base - 33, l - 1.8, 0.7)
        dome(x + l / 2, base - 33.6, 2.6)

    def cathedrale(base):
        halo(23, base + 0.4, 24, 1.8, "#5A2E3A", 160)
        # Nef latérale et grande coupole
        pan(28, base - 14, 17.6, 14)
        corniche(28, base - 14, 17.6, 0.6)
        for i in range(4):
            x = 32.4 + i * 3.7
            pilastre(x - 2.3, base - 13.6, 0.7, 13.6)
            baie(x, base - 6.4, 1.5, 4.6)
            baie(x, base - 0.0, 1.5, 4.0, "#7A3E32")
        pilastre(44.8, base - 13.6, 0.8, 13.6)
        remplir(
            rect(33.4, base - 19, 9.0, 4.6), degrade(33, 0, 43, 0, OCRE_OMBRE, OCRE)
        )
        for i in range(4):
            baie(35 + i * 2.0, base - 15.2, 0.9, 2.7)
        corniche(33.4, base - 19, 9.0)
        dome(37.9, base - 19.4, 4.5, 9)
        # Façade : fronton entre les deux clochers
        pan(9.6, base - 22, 13, 22)
        remplir(
            trace(
                (9.2, base - 22.4),
                (12.4, base - 23, 13, base - 26.6, 16.1, base - 27),
                (19.2, base - 26.6, 19.8, base - 23, 23, base - 22.4),
            ),
            degrade(9, 0, 23, 0, OCRE_OMBRE, OCRE),
        )
        trait(
            trace(
                (9.2, base - 22.4),
                (12.4, base - 23, 13, base - 26.6, 16.1, base - 27),
                (19.2, base - 26.6, 19.8, base - 23, 23, base - 22.4),
                ferme=False,
            ),
            BLANC,
            0.6,
        )
        ligne(16.1, base - 27, 16.1, base - 30, BLANC, 0.3)
        ligne(15.2, base - 29, 17.0, base - 29, BLANC, 0.3)
        baie(16.1, base - 21.4, 2.2, 3.6)
        corniche(9.6, base - 13, 13)
        corniche(9.6, base - 20.4, 13, 0.4)
        for x in (10.0, 13.0, 18.4, 21.4):
            pilastre(x, base - 12.8, 0.8, 12.8)
        baie(16.1, base, 3.3, 9.0, "#5A2430")
        remplir(rect(16.0, base - 8, 0.2, 8), "#C98A4A")
        for x in (12.3, 19.9):
            baie(x, base, 1.1, 5.0)
        for x in (12.2, 16.1, 20.0):
            baie(x, base - 14.2, 1.7, 4.6)
        clocher(2.4, base)
        clocher(22.4, base)
        for k in range(3):
            remplir(
                rect(1.2 - k * 0.7, base + k * 0.6, 31 + k * 1.4, 0.65),
                degrade(
                    0, base + k * 0.6, 0, base + 0.65 + k * 0.6, "#F7E9D4", "#B9A0A0"
                ),
            )

    def place():
        remplir(
            trace(
                (-1, 72),
                (30, 71.4, 52, 72.4),
                (64, 74, 70, 80),
                (76, 90, 74, 101),
                (-1, 101),
            ),
            degrade(0, 72, 0, 101, "#F0CFA2", "#D9A47C", "#A06A5C"),
        )
        alea = random.Random(14)
        joints = QPainterPath()
        for i in range(12):  # dallage
            y = 74.4 + 27 * (i / 11) ** 1.5
            joints.moveTo(-1, y)
            joints.quadTo(35, y + 0.6, 76, y + 0.8)
        for i in range(-6, 22):
            joints.moveTo(24 + (i * 4 - 24) * 0.55, 74)
            joints.lineTo(24 + (i * 4 - 24) * 1.7, 101)
        with decoupe(
            trace(
                (-1, 74.2), (52, 74), (64, 75.6, 70, 81), (76, 90, 74, 101), (-1, 101)
            )
        ):
            trait(joints, rgba("#8E5A4E", 90), 0.16)
        for x, h, g in ((47.6, 15, 2), (54.4, 11.6, 6), (1.4, 12.4, 9)):
            halo(x + 1, 74.4, 3, 0.6, "#5A2E3A", 150)
            palmier(
                x,
                74.6,
                x + (1 if x > 10 else -0.4),
                74.6 - h,
                0.72 if x > 10 else 0.6,
                g,
                ("#1F6B45", "#2F8A50", "#4AA35A"),
                ("#6E4E46", "#DDB58E"),
                "#F0F3A0",
            )

    def flaneurs():
        for x, y, e, h_, b in (
            (8, 77.4, 0.8, "#E8486A", "#FFF3DC"),
            (10.4, 77.0, 0.75, "#FFFFFF", "#2A3A5E"),
            (36, 77.6, 0.85, "#2F8AC0", "#E9D3A8"),
            (39, 78, 0.8, "#FFD04A", "#FFD04A"),
            (27.6, 76.6, 0.7, "#FFFFFF", "#8E3A4A"),
        ):
            passant(x, y, e, h_, b, "#8E5A3E", None, h_ == b)

    def caleche(x, y, e):
        """Coche de Granada : cheval bai et capote ouverte."""
        with repere(x, y, e):
            halo(0, 0.4, 13, 1.1, "#4A2430", 170)
            # Cheval, vers la gauche
            for dx, a in ((-9.6, -0.9), (-8.4, 0.5), (-3.8, -0.4), (-2.8, 0.8)):
                trait(
                    trace((dx, -3.6), (dx + a * 0.4, -1.8), (dx + a, 0), ferme=False),
                    "#5A3026",
                    0.6,
                )
            remplir(
                trace(
                    (-10.6, -5.6),
                    (-8, -6.4, -5, -6.2, -2.6, -6.0),
                    (-1.6, -5, -2.2, -3.2, -3, -2.8),
                    (-5.6, -2.8, -8, -2.6, -9.8, -3.2),
                    (-11, -4, -11, -5, -10.6, -5.6),
                ),
                degrade(-11, -6, -2, -3, "#C47A4A", "#7A4030"),
            )
            remplir(
                trace(
                    (-10.8, -4.4),
                    (-11.8, -7.0, -12.4, -8.4),
                    (-13.8, -7.6, -14.6, -7.0),
                    (-15, -7.6, -14.4, -8.2),
                    (-13.2, -9.6, -12.0, -10.0),
                    (-10, -8.6, -8.6, -5.8),
                ),
                degrade(-14, 0, -9, 0, "#D98E5A", "#8E4A34"),
            )
            trait(
                trace((-11.6, -9.6), (-9.8, -8, -8.6, -6), ferme=False), "#2A1A20", 0.5
            )
            courbe(-2.4, -5.8, -1.0, -5, -1.4, -2.6, "#2A1A20", 0.6)
            ligne(-14.2, -7.4, -6.0, -6.4, "#E8486A", 0.16)
            ligne(-9, -4.6, 1, -4.2, "#7A5038", 0.24)
            # Voiture
            for cx, r in ((2.4, 1.9), (8.4, 2.4)):
                trait(
                    trace(
                        (cx + r, -r),
                        (cx + r, -2 * r, cx, -2 * r),
                        (cx - r, -2 * r, cx - r, -r),
                        (cx - r, 0, cx, 0),
                        (cx + r, 0, cx + r, -r),
                    ),
                    "#D8342E",
                    0.32,
                )
                for k in range(6):
                    a = k * math.pi / 6
                    ligne(
                        cx - r * math.cos(a),
                        -r - r * math.sin(a),
                        cx + r * math.cos(a),
                        -r + r * math.sin(a),
                        "#D8342E",
                        0.14,
                    )
            remplir(
                trace(
                    (1.0, -4.4),
                    (3, -3.6, 8, -3.6, 9.6, -4.6),
                    (10.2, -6.4),
                    (4.4, -5.6),
                    (3.6, -4.6),
                    (1.0, -5.0),
                ),
                degrade(0, -6, 0, -3.6, "#2F6AC0", "#17306E"),
            )
            passant(4.8, -3.8, 0.82, "#FFFFFF", "#2A3A5E", "#8E5A3E", "#F7E4A8")
            passant(7.6, -4.0, 0.82, "#E8486A", "#8E2F5A", "#C98A5E")
            remplir(
                trace(
                    (3.2, -8.8),
                    (5, -10.4, 9.6, -10.6, 11.4, -8.4),
                    (10.4, -8.2, 8, -9.0, 3.2, -8.8),
                ),
                "#FFF3DC",
            )
            for a, b in ((9.8, 11.0), (4.4, 3.6)):
                ligne(a, -5, b, -8.6, "#5A3026", 0.14)

    # 1.4 -- Guardabarranco sur le sacuanjoche ---------------------------------

    def guardabarranco(x, y, e):
        """Motmot à sourcils bleus, perché, tourné vers la gauche."""
        with repere(x, y, e):
            # Queue : deux longues hampes nues terminées en raquettes
            for i in range(4):
                plume(
                    4.6 + i * 0.4,
                    -2.6,
                    74 - i * 5,
                    11 - i * 1.2,
                    0.85,
                    mix("#1C7F9E", "#38C0C8", i / 3),
                    "#0E3A4E",
                )
            for xb, yb, a in ((4.6, 13.0, 92), (9.0, 12.0, 78)):
                courbe(5.4, 4, 5.8, 9, xb, yb, "#123A5A", 0.26)
                with repere(xb, yb, 1, a):
                    raquette = trace(
                        (-0.6, 0),
                        (0.6, -1.9, 3.8, -2.0, 5.6, -0.5),
                        (6.0, 0, 5.6, 0.5),
                        (3.8, 2.0, 0.6, 1.9, -0.6, 0),
                    )
                    remplir(
                        raquette,
                        degrade(0, 0, 6, 0, "#5FE4E0", "#1FA0D0", "#14306A", "#0C1430"),
                    )
                    ligne(0, 0, 5.4, 0, "#0C2044", 0.16)
            corps = trace(
                (-6.4, -18.6),
                (-7.2, -15, -7.0, -10.4, -4.4, -6.2),
                (-2.4, -3.0, 0.8, -1.2, 3.8, -1.4),
                (6.6, -2.4, 7.2, -5.4, 6.4, -8.4),
                (5.4, -13, 2.6, -17, 0, -20.4),
            )
            remplir(corps, degrade(-7, -16, 6, -4, "#F7A25A", "#D9703A", "#8E4A34"))
            with decoupe(corps):
                plumes(
                    [(-6.6, -17), (-6.8, -12), (-4.0, -5.6)],
                    [(-1.4, -15), (-0.4, -9), (3, -3.4)],
                    5,
                    10,
                    62,
                    2.1,
                    0.66,
                    ("#8FC98A", "#E8844A", "#FFC98A"),
                )
                remplir(
                    trace(
                        (-5.6, -19),
                        (-5.2, -14, -4.2, -11, -3.4, -10.4),
                        (-2.2, -12, -2.0, -15, -2.2, -19),
                    ),
                    "#101827",
                )
                for s, x1 in ((-1, -5.0), (1, -2.4)):
                    courbe(
                        x1,
                        -18.4,
                        x1 + 0.1,
                        -14,
                        -3.4 - s * -0.35,
                        -10.6,
                        "#3FE0E8",
                        0.42,
                    )
            for i in range(6):  # rémiges turquoise bordées de noir
                plume(
                    1.2 + 0.7 * i,
                    -9.0 + i * 0.7,
                    66 - i * 2,
                    9.6 - i * 0.7,
                    0.85,
                    ("#1FB0D0", "#0E7FB0")[i % 2],
                    "#0C1C34",
                )
            aile = trace(
                (-1.0, -17.4),
                (3.4, -16, 7.0, -10.4, 7.0, -4.8),
                (5.2, -3.8, 2.4, -4.8, 0.6, -7.8),
                (-1.6, -11, -2.0, -15, -1.0, -17.4),
            )
            remplir(aile, degrade(-1, -17, 7, -5, "#8FCB5A", "#3E9A5E", "#1C6A5E"))
            with decoupe(aile):
                plumes(
                    [(-0.8, -17), (3.4, -14.6), (6.4, -9)],
                    [(-1.2, -11), (1.4, -6.6), (5, -4.6)],
                    5,
                    8,
                    lambda s, t: 62 + 8 * s,
                    2.7,
                    0.8,
                    ("#A9D86A", "#2F8A5E", "#D9F08E"),
                    rgba("#17503E", 120),
                )
            trait(
                trace((-1.0, -17.4), (3.4, -16, 7.0, -10.4, 7.0, -4.8), ferme=False),
                rgba("#F0FFC0", 200),
                0.24,
            )
            # Tête : calotte verte, sourcil turquoise, masque noir
            tete = trace(
                (-8.6, -22.0),
                (-8.6, -25.4, -5.6, -26.8, -2.8, -26.0),
                (0.4, -25.0, 1.4, -22, 0.6, -19),
                (-1.0, -17.2, -5.0, -17.2, -7.0, -18.6),
                (-8.2, -19.6, -8.6, -20.8, -8.6, -22.0),
            )
            remplir(tete, degrade(-8, -26, 1, -18, "#B4D86A", "#5AA05A", "#2A6E52"))
            remplir(
                trace(
                    (-8.8, -21.8),
                    (-6.4, -23.0, -3.0, -23.0, 0.2, -21.0),
                    (-2.4, -20.2, -6.0, -20.2, -8.4, -20.4),
                ),
                "#0E1424",
            )
            remplir(
                trace(
                    (-8.4, -22.4),
                    (-7.4, -25.2, -3.4, -25.8, 0.6, -22.4),
                    (-2.4, -24.0, -6.0, -24.0, -8.4, -22.4),
                ),
                degrade(-8, 0, 1, 0, "#7FF6F0", "#2FC4DC", "#1C8EC0"),
            )
            remplir(
                trace(
                    (-7.6, -20.2),
                    (-5.0, -19.6, -2.6, -19.8, -0.8, -20.4),
                    (-2.6, -18.8, -5.6, -18.6, -7.6, -20.2),
                ),
                "#4FD8E0",
            )
            oeil(-5.0, -21.7, 0.72, "#8E2A1C", "#05070E")
            remplir(
                trace(
                    (-8.2, -22.6),
                    (-11.6, -23.2, -15.4, -21.8, -17.4, -19.0),
                    (-14.6, -20.0, -11.4, -20.2, -8.0, -20.2),
                ),
                degrade(0, -23, 0, -19.4, "#4A5468", "#141A28"),
            )
            courbe(-16.8, -19.6, -12.6, -21.6, -8.4, -21.4, "#8E9AAE", 0.14)
            for s in (0, 2.0):  # pattes
                for a in (-0.7, 0, 0.7):
                    ligne(-0.8 + s, -1.9, -1.0 + s + a, -0.1, "#4A4A54", 0.42)

    def sacuanjoche(x, y, r, angle):
        corolle(x, y, r, 5, angle, "#FFFFFF", "#FFC21E", 0.5, 0.12, 0.92, 0.22)
        ovale(x, y, r * 0.11, r * 0.1, "#F08A1E")

    def frangipanier():
        for pts, larg in (
            (
                [(104, 87), (95, 82.6), (86, 78.8), (77, 77.8), (69, 80.6)],
                (2.5, 2.1, 1.7, 1.3, 0.9),
            ),
            ([(92, 81), (95, 74), (99, 70), (104, 68)], (1.3, 1.1, 0.95, 0.9)),
            ([(78, 78), (73, 74), (68.6, 72.8)], (1.1, 0.95, 0.8)),
            ([(80, 78.4), (74, 84), (71, 90.6)], (1.1, 0.9, 0.75)),
        ):
            branche(pts, larg, "#4A3A44", "#8E7470", "#D9BFA6")
        for x, y, a, l, w in (
            (69, 80.6, 172, 11, 2.3),
            (69, 80.6, 140, 10, 2.2),
            (69, 73, 196, 10, 2.2),
            (69, 73, 232, 8, 2.0),
            (69, 73, 158, 8, 2.0),
            (97, 71.6, -104, 11, 2.4),
            (99, 70, -66, 11, 2.4),
            (100, 70, 30, 10, 2.2),
            (96, 84, 74, 12, 2.5),
            (71, 90.6, 170, 11, 2.3),
            (71, 90.6, 128, 11, 2.4),
            (71, 90.6, 84, 10, 2.3),
            (99, 86, 48, 12, 2.5),
        ):
            feuille(
                x,
                y,
                a,
                l,
                w,
                ("#2A7A4E", "#3E9A5A", "#1F6248")[int(l + a) % 3],
                "#D9F0A0",
            )
        for x, y, r, a in (
            (65.6, 83.4, 3.0, 10),
            (70.6, 82.8, 2.6, 50),
            (65.8, 77.4, 2.8, 30),
            (66.6, 70.6, 2.8, 5),
            (71.6, 72.0, 2.4, 40),
            (98, 74.6, 3.2, 20),
            (94.6, 69.4, 2.9, 55),
            (100.4, 67.4, 2.7, 0),
            (95.6, 92.6, 3.4, 33),
            (99.6, 87.4, 3.0, 12),
            (68, 94.6, 3.4, 62),
            (74.6, 95.4, 3.0, 22),
            (71.4, 89.4, 2.8, 44),
            (63.6, 91.4, 2.7, 0),
        ):
            sacuanjoche(x, y, r, a)
        for x, y, a in ((74.4, 71.0, -60), (76.6, 89.2, 60), (92.4, 72.4, -120)):
            plume(x, y, a, 3.0, 0.6, "#FFF0C4", "#E8B04A")

    # 1.5 -- Drapeau -----------------------------------------------------------

    def drapeau():
        l, h = 19.5, 13.0
        with cadre_drapeau(l, h):
            painter.fillRect(QRectF(0, 0, l, h), QColor("#0067C6"))
            painter.fillRect(QRectF(0, h / 3, l, h / 3), QColor("#FFFFFF"))
            with repere(l / 2, h / 2, h / 600):
                # Couronne de lettres dorées, évoquée par de petits traits
                for i in range(44 if detail else 22):
                    a = math.radians(i * 360 / (44 if detail else 22))
                    ligne(
                        82 * math.cos(a),
                        82 * math.sin(a),
                        91 * math.cos(a),
                        91 * math.sin(a),
                        "#C8A400",
                        6,
                    )
                triangle = trace((0, -71), (-61, 35), (61, 35))
                with decoupe(triangle):
                    remplir(triangle, degrade(0, -70, 0, 20, "#CFEFFF", "#FFFFFF"))
                    for i, c in enumerate(
                        (
                            "#8A2BE2",
                            "#2A5AE0",
                            "#2FB0E8",
                            "#3FB04A",
                            "#FFE000",
                            "#FF8A1E",
                            "#E8202A",
                        )
                    ):
                        painter.setBrush(Qt.BrushStyle.NoBrush)
                        trait(
                            trace(
                                (-44 + i * 3.4, 12),
                                (
                                    -44 + i * 3.4,
                                    -52 + i * 4.6,
                                    44 - i * 3.4,
                                    -52 + i * 4.6,
                                    44 - i * 3.4,
                                    12,
                                ),
                                ferme=False,
                            ),
                            c,
                            3.6,
                        )
                    painter.fillRect(QRectF(-62, 14, 124, 24), QColor("#1F8AD0"))
                    for i in range(5):
                        cx = -42 + i * 21
                        remplir(
                            trace((cx - 16, 18), (cx, -8), (cx + 16, 18)),
                            ("#2F8A3E", "#3FA84E")[i % 2],
                        )
                    ligne(0, 4, 0, -34, "#C8A400", 2.6)
                    remplir(
                        trace((-7, -26), (-8, -40, 4, -42), (9, -36, 7, -26)), "#D8202A"
                    )
                trait(triangle, "#C8A400", 5)

    # 1.6 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        ometepe()
        lac()
        place()
        cathedrale(73.4)
        flaneurs()
        caleche(38, 88.6, 1.0)
        frangipanier()
        guardabarranco(83.4, 78.4, 1.08)
        sacuanjoche(77.6, 80.4, 3.0, 48)
        sacuanjoche(91.6, 82.6, 2.8, 15)
        assombrir_bords("#0A1A3A", 90)
        drapeau()
    finally:
        painter.restore()
