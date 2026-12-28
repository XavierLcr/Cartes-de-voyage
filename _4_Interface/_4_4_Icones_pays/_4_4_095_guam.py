################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.095 – Guam                                                               #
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


def draw_guam_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    Le ko'ko', râle de Guam mangé jusqu'au dernier par un serpent arrivé en passager
    clandestin, est revenu de l'extinction à l'état sauvage : il parade avec ses poussins
    devant le serpent, noué autour d'une pierre latte. Sur la pointe des Amants, deux
    amoureux de légende ont noué leurs cheveux ; frise de sinahi et de pierres de fronde.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (69.0, 27.0)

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

    # 1.2 -- Aube et baie de Tumon ---------------------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 56),
            degrade(0, 0, 0, 52, "#5A4EC2", "#C25EC2", "#FF7E9E", "#FFB27E", "#FFE8A2"),
        )
        x, y = SOLEIL
        rayons(x, y, 24, 96, "#FFF2C2", 74)
        halo(x, y, 25, 25, "#FFF2B2", 220)
        ovale(x, y, 13, 13, radial(x, y, 13, "#FFFFF2", "#FFFBD2", "#FFE27E"))
        alea = random.Random(2019)
        nuage(12.0, 26.0, 9.0, 4.6, "#FFF2D2", "#FFB2A2", "#D26EA8", alea, 24)
        nuage(40.0, 34.0, 7.0, 3.4, "#FFFBE2", "#FFC2A2", "#E27EA2", alea, 22)
        nuage(95.0, 13.0, 7.0, 4.4, "#FFF2D2", "#FFA8A2", "#C262A8", alea, 24)
        volee([(48, 22, 0.8), (51.6, 19.6, 0.9), (46.0, 26, 0.6)], "#7E3E7E")

    def baie():
        alea = random.Random(671)
        # Hôtels au fond de la baie
        remplir(
            trace((-1, 53), (-1, 47), (8, 45.6, 18, 47.6), (26, 49.0, 34, 53)),
            "#8E5E9E",
        )
        for x, h, l in (
            (0.6, 8.4, 3.6),
            (5.4, 11.0, 3.2),
            (9.8, 8.0, 4.2),
            (15.2, 10.0, 3.0),
            (19.4, 6.6, 3.8),
        ):
            remplir(
                rect(x, 51.4 - h, l, h), degrade(x, 0, x + l, 0, "#A27EC2", "#FFC2A8")
            )
            for j in range(int(h / 1.5)):
                for k in range(3):
                    remplir(
                        rect(x + 0.5 + k * (l - 0.8) / 3, 52.2 - h + 1.4 * j, 0.6, 0.7),
                        "#FFF6C2" if (j * 3 + k) % 4 else "#7E5E9E",
                    )
        remplir(
            rect(-1, 50.8, 102, 18),
            degrade(0, 50.8, 0, 67, "#F28EA2", "#8EAEC8", "#3EC2CA", "#A2F2D8"),
        )
        vagues(51.4, 66, ("#FFF2C2", "#FFC2B2", "#2E8EB2"), alea, 200)
        reflets(52, 51.4, 64, ("#FFF6B2", "#FFE28E"), alea, 40, 7)
        for k in range(3):  # barrière de corail
            courbe(
                -1,
                55.6 + 0.4 * k,
                30,
                54.6 + 0.5 * k,
                62,
                55.8 + 0.4 * k,
                rgba("#FFFFFF", 200 - 60 * k),
                0.4,
            )

    def proa(x, y, e):
        """Pirogue volante : voile triangulaire et balancier."""
        with repere(x, y, e):
            for k in range(3):
                ligne(
                    -5 + k,
                    1.6 + 0.8 * k,
                    5 - 1.4 * k,
                    1.6 + 0.8 * k,
                    rgba("#FFFFFF", 170),
                    0.3,
                )
            ligne(-3.6, 1.0, 4.4, 1.0, "#7E3E3E", 0.7)
            for d in (-1.4, 2.0):
                ligne(d, -0.6, d + 0.4, 1.0, "#7E3E3E", 0.3)
            remplir(
                trace(
                    (-7.0, -1.8),
                    (0, 0.4, 7.0, -1.8),
                    (4.6, 0.9, 0, 0.9),
                    (-4.6, 0.9, -7.0, -1.8),
                ),
                "#C23A3E",
            )
            ligne(-0.6, -0.6, 0.4, -12.0, "#5E2E3E", 0.4)
            remplir(
                trace(
                    (-5.4, -1.8),
                    (0.6, -7.4, 3.8, -15.4),
                    (4.6, -7.0, 4.8, -2.2),
                    (0, -1.0, -5.4, -1.8),
                ),
                degrade(-5, 0, 5, 0, "#FFFFFF", "#FFE2B2", "#E2A27E"),
            )
            for t in (0.35, 0.65):
                ligne(
                    -5.4 + 9.2 * t,
                    -1.8 - 13.6 * t + 1.2,
                    4.8,
                    -2.2 - 2.4 * t,
                    rgba("#B2624E", 140),
                    0.2,
                )

    # 1.3 -- Pointe des Amants -------------------------------------------------

    def falaise():
        alea = random.Random(410)
        contour = trace(
            (62.6, 66),
            (63.6, 60),
            (61.8, 56.4),
            (63.2, 52.0),
            (61.0, 48.4),
            (62.2, 44.6),
            (59.4, 41.6),
            (60.4, 39.2),
            (66, 38.4, 74, 38.6),
            (84, 38.2, 90, 35.4),
            (96, 33.2, 102, 33.8),
            (102, 68),
        )
        remplir(
            contour, degrade(60, 0, 100, 0, "#FFF2D2", "#F2C2A2", "#C27E8E", "#8E4E7E")
        )
        with decoupe(contour):
            for _ in range(nombre(60)):  # cannelures du calcaire
                x = alea.uniform(60, 101)
                y = alea.uniform(40, 58)
                h = alea.uniform(3, 10)
                courbe(
                    x,
                    y,
                    x + alea.uniform(-0.9, 0.9),
                    y + h / 2,
                    x + alea.uniform(-0.6, 0.6),
                    y + h,
                    rgba(alea.choice(("#8E4E6E", "#FFFFF2", "#B26E7E")), 150),
                    alea.uniform(0.2, 0.6),
                )
            remplir(
                trace((65.4, 67), (65.6, 60.4, 68.0, 60.2), (70.4, 60.6, 70.8, 67)),
                degrade(0, 60, 0, 66, "#5E3258", "#A8627E"),
            )  # grotte
            for _ in range(nombre(46)):
                x = alea.uniform(60, 101)
                y = (
                    39.6
                    + 0.004 * (x - 60)
                    - max(0, 0.32 * (x - 84))
                    + alea.uniform(-1.2, 2.6)
                )
                ovale(
                    x,
                    y,
                    alea.uniform(1.0, 2.2),
                    alea.uniform(0.7, 1.4),
                    alea.choice(("#2E7E5E", "#4E9E5E", "#1E5E56", "#7EB25E")),
                )
        for _ in range(nombre(34)):  # végétation de la corniche
            x = alea.uniform(80, 101)
            y = 38.0 - max(0, 0.3 * (x - 84)) + alea.uniform(-0.8, 0.6)
            ovale(
                x,
                y,
                alea.uniform(1.2, 2.2),
                alea.uniform(0.8, 1.6),
                alea.choice(("#2E7E5E", "#4E9E5E", "#1E5E56")),
            )
        for x in range(58, 100, 5):
            ovale(x + 3, 65.4, 3.4, 0.7, rgba("#FFFFFF", 200))
        for x, pied, hx, hy, e, g in (
            (88.0, 37.6, 86.0, 22.6, 1.0, 3),
            (94.4, 35.2, 97.0, 20.6, 1.1, 8),
        ):
            palmier(x, pied, hx, hy, e, g, ("#1E5E5A", "#2E8E62", "#7EBE5E"))

    def amants(x, y, e):
        """Front contre front, cheveux noués ensemble et livrés au vent."""
        nuit = "#241432"
        with repere(x, y, e):
            halo(0, 0.2, 6, 0.8, "#7E3A5E", 200)
            # Chevelures réunies dans un seul nœud
            remplir(
                ruban(
                    lisser(
                        [(4.6, -17.0), (4.4, -21.4), (-2.0, -23.6), (-8.4, -21.8)], 9
                    ),
                    (1.7, 1.7, 1.2, 0.8),
                ),
                nuit,
            )
            remplir(
                ruban(
                    lisser([(-3.4, -17.6), (-5.4, -20.8), (-8.4, -21.8)], 9),
                    (1.8, 1.4, 0.8),
                ),
                "#3A1E42",
            )
            for dy, ph, c in (
                (-0.6, 0, nuit),
                (0.8, 2.4, "#3A1E42"),
                (0.1, 1.2, "#5A2E52"),
            ):
                axe = [
                    (
                        -8.4 - 1.5 * k,
                        -21.8
                        + dy * min(1, k / 3)
                        - 0.18 * k
                        + 0.9 * math.sin(0.9 * k + ph) * min(1, k / 3),
                    )
                    for k in range(11)
                ]
                remplir(ruban(axe, (0.9, 1.0, 0.8, 0.1)), c)
            for a in (-40, 140):  # le nœud
                with repere(-8.4, -21.8, 1, a):
                    ovale(1.5, 0, 1.6, 0.95, nuit)
                    ovale(1.5, 0, 0.75, 0.36, "#FFE8A2")
            corolle(-8.4, -21.8, 1.25, 5, 0, "#FF4E8E", "#FFE27E", 0.6)
            # Lui : pagne rouge
            for px, c in ((2.4, "#8E4E32"), (4.8, "#A8623E")):
                remplir(
                    ruban([(3.6, -8.6), (px + 0.2, -4), (px, -0.2)], (1.2, 0.95, 0.6)),
                    c,
                )
                ovale(px - 0.5, -0.1, 1.1, 0.42, c)
            remplir(
                trace(
                    (1.9, -8.4),
                    (1.9, -13, 2.2, -15.2),
                    (3.8, -16.4, 5.6, -15.0),
                    (6.2, -12, 5.4, -8.4),
                ),
                degrade(2, 0, 6, 0, "#D28E5E", "#A8623E", "#7E3E2E"),
            )
            remplir(
                trace((1.7, -9.4), (5.7, -9.4), (6.2, -5.4), (4.0, -4.6), (1.6, -5.6)),
                degrade(2, 0, 6, 0, "#E23A3E", "#8E1A3E"),
            )
            # Elle : longue robe blanche
            remplir(
                trace(
                    (-1.8, -15.4),
                    (-1.6, -11, -1.8, -9.4),
                    (-0.6, -4, 0.4, -0.2),
                    (-3, 0.5, -7.4, -0.1),
                    (-6.6, -5, -4.6, -9.4),
                    (-5.2, -12, -5.2, -14.6),
                    (-3.8, -16.4, -1.8, -15.4),
                ),
                degrade(-7, 0, 0, 0, "#F2D2E2", "#FFFFFF", "#FFF2D2"),
            )
            trait(
                trace((-4.7, -9.6), (-3.2, -9.0, -1.8, -9.6), ferme=False),
                "#FF4E8E",
                0.8,
            )
            for k in range(5):
                corolle(-6.6 + 1.55 * k, -1.0, 0.55, 5, 0, "#FF7EA8", "#FFE27E", 0.6)
            # Mains jointes
            remplir(
                ruban(
                    lisser([(-3.4, -14.2), (-1.0, -11.2), (0.9, -11.8)], 6),
                    (0.8, 0.65, 0.5),
                ),
                "#D2946A",
            )
            remplir(
                ruban(
                    lisser([(3.6, -14.0), (2.4, -10.8), (0.7, -11.4)], 6),
                    (0.9, 0.75, 0.55),
                ),
                "#B8704A",
            )
            # Visages de profil, front contre front
            for s, c, cx in ((1, "#E2A27A", -2.9), (-1, "#B8704A", 3.3)):
                remplir(rect(cx - 0.6, -17.0, 1.2, 1.8), c)
                with repere(cx, -18.6, 1, 0, s):
                    remplir(
                        trace(
                            (-1.4, -1.6),
                            (0.2, -2.6, 1.5, -1.6),
                            (1.7, -0.6),
                            (2.3, 0.2),
                            (1.7, 0.5),
                            (1.7, 1.3),
                            (0.9, 2.1, -0.4, 1.8),
                            (-1.8, 0.6, -1.4, -1.6),
                        ),
                        c,
                    )
                    courbe(0.7, -0.3, 1.05, 0.0, 1.45, -0.3, nuit, 0.24)
                    remplir(
                        trace(
                            (1.7, -1.4),
                            (0.8, -3.2, -0.8, -2.9),
                            (-2.8, -2.2, -2.2, 0.8),
                            (-1.2, 1.4, -0.9, 0.2),
                            (-0.5, -1.4, 1.7, -1.4),
                        ),
                        nuit if s < 0 else "#3A1E42",
                    )

    # 1.4 -- Rivage, bougainvillée ---------------------------------------------

    def rivage():
        alea = random.Random(77)
        contour = trace(
            (-1, 100),
            (-1, 66.4),
            (16, 63.6, 34, 65.2),
            (56, 67.4, 74, 65.6),
            (90, 64.0, 102, 65.8),
            (102, 100),
        )
        remplir(
            contour, degrade(0, 64, 0, 94, "#FFF6D8", "#FFDCAE", "#F2B28E", "#D28A7E")
        )
        trait(
            trace(
                (-1, 66.0),
                (16, 63.2, 34, 64.8),
                (56, 67.0, 74, 65.2),
                (90, 63.6, 102, 65.4),
                ferme=False,
            ),
            "#FFFFFF",
            0.9,
        )
        with decoupe(contour):
            for _ in range(nombre(90)):
                x, y = alea.uniform(0, 100), alea.uniform(67, 93)
                ovale(
                    x,
                    y,
                    alea.uniform(0.3, 1.4),
                    0.16,
                    rgba(alea.choice(("#FFFFFF", "#C27E6E", "#B2686E")), 130),
                )
            for x, y in ((8, 74), (52, 73), (66, 77)):  # empreintes du ko'ko'
                for a in (-30, 0, 30):
                    t = math.radians(a)
                    ligne(
                        x,
                        y,
                        x + 1.8 * math.cos(t),
                        y + 0.8 * math.sin(t),
                        rgba("#A8625E", 150),
                        0.24,
                    )
        herbes(
            150, (-1, 88.4, 101, 95), 3.6, ("#2E7E5E", "#4EAE5E", "#8ECE5E"), alea, 0.2
        )

    def bougainvillee():
        alea = random.Random(23)
        branche(
            [(-2, 64), (3.4, 52), (9.4, 45.4), (17.4, 43.6)],
            (1.2, 0.8, 0.5, 0.2),
            "#5E2E3E",
            "#8E4E4E",
            "#C27E62",
            5,
        )
        branche(
            [(-2, 47), (3.0, 40), (9.0, 36.6)],
            (0.9, 0.5, 0.2),
            "#5E2E3E",
            "#8E4E4E",
            "#C27E62",
            6,
        )
        touffes = [
            (17.0, 43.4),
            (12.8, 44.8),
            (8.8, 46.8),
            (5.6, 50.4),
            (2.8, 55.6),
            (0.4, 60.6),
            (9.4, 36.6),
            (5.6, 38.6),
            (2.2, 42.0),
            (13.0, 41.0),
            (-0.4, 47.6),
            (6.4, 43.4),
        ]
        for x, y in touffes:
            for _ in range(3):
                feuille(
                    x,
                    y,
                    alea.uniform(0, 360),
                    alea.uniform(3.0, 4.2),
                    1.1,
                    alea.choice(("#2E8E5E", "#4EAE5E", "#1E6E56")),
                    "#A2DE8E",
                )
        for x, y in touffes:
            for _ in range(2):
                bx, by, a = (
                    x + alea.uniform(-1.8, 1.8),
                    y + alea.uniform(-1.6, 1.6),
                    alea.uniform(0, 120),
                )
                for k in range(3):
                    with repere(bx, by, alea.uniform(0.9, 1.15), a + 120 * k):
                        remplir(
                            trace((0, 0), (0.6, -1.7, 2.8, 0), (0.6, 1.7, 0, 0)),
                            degrade(
                                0,
                                0,
                                2.8,
                                0,
                                "#FF8EC2",
                                ("#F22E8E", "#E21E7E", "#FF4E9E")[k],
                            ),
                        )
                        ligne(0.2, 0, 2.0, 0, rgba("#A20E5E", 150), 0.12)
                ovale(bx, by, 0.44, 0.44, "#FFFBE2")

    # 1.5 -- Le ko'ko' et ses poussins -----------------------------------------

    def patte(hanche, cheville, pied, c, e=1.0):
        remplir(ruban([hanche, cheville], (1.5 * e, 0.62 * e)), mix(c, "#3E2A2E", 0.25))
        remplir(ruban([cheville, pied], (0.6 * e, 0.5 * e)), c)
        ovale(*cheville, 0.68 * e, 0.68 * e, c)
        x, y = pied
        for dx, dy in ((4.2, 0.5), (3.8, -0.5), (2.6, 1.1), (-1.8, 0.4)):
            ligne(x, y, x + dx * e, y + dy * e, c, 0.62 * e)

    def koko(x, y, e):
        """Râle de Guam : sourcil blanc, gorge grise, ventre rayé noir et blanc."""
        brun, sombre, clair, gris = "#9E6232", "#5E3428", "#D29A52", "#8E94A8"
        with repere(x, y, e):
            halo(1, 0.6, 17, 1.7, "#8E4A52", 220)
            patte((-3.4, -13.0), (-7.4, -7.6), (-6.0, -0.4), "#8E6656")
            patte((2.6, -12.6), (4.8, -7.4), (9.4, -0.2), "#B27E5E")
            with repere(0, -4.4):
                corps = trace(
                    (15.4, -36.0),
                    (14.2, -40.6, 9.6, -40.8),
                    (5.0, -40.8, 4.2, -35.4),
                    (3.4, -29.6, -2.6, -27.6),
                    (-11.4, -25.6, -17.6, -20.4),
                    (-22.6, -17.6, -26.6, -17.8),
                    (-24.0, -14.0, -18.8, -13.2),
                    (-13.6, -9.4, -5.6, -8.2),
                    (4.6, -7.2, 9.8, -14.0),
                    (13.6, -19.6, 13.0, -27.4),
                    (13.0, -31.0, 15.8, -32.8),
                )
                remplir(corps, degrade(-20, -30, 10, -6, clair, brun, sombre))
                with decoupe(corps):
                    # Gorge et poitrine grises
                    remplir(
                        trace(
                            (16.5, -34.6),
                            (10.0, -33.0, 6.2, -33.6),
                            (4.4, -26, 2.0, -20.4),
                            (8, -14, 18, -14),
                        ),
                        degrade(4, 0, 14, 0, "#6E7288", gris, "#D2D6E2"),
                    )
                    # Ventre rayé
                    ventre = trace(
                        (14.6, -20.6),
                        (7.0, -20.0, 0.8, -21.8),
                        (-6, -17.4, -21.0, -14.6),
                        (-20, -4),
                        (14, -4),
                    )
                    remplir(ventre, "#1E1A28")
                    with decoupe(ventre):
                        for k in range(17):
                            t = k / 16
                            cx, cy = 13.4 - 33 * t, -20.2 + 4.0 * t
                            courbe(
                                cx,
                                cy - 2.6,
                                cx - 2.6,
                                cy + 5.0,
                                cx + 2.6,
                                cy + 14.5,
                                "#FFFFFF",
                                0.62,
                            )
                    # Calotte brune, trait et sourcil
                    remplir(
                        trace(
                            (16, -36.4),
                            (13.4, -42, 8, -42),
                            (2, -42, 2.6, -29.0),
                            (4.8, -31.0, 6.6, -34.2),
                            (10, -37.4, 16, -36.4),
                        ),
                        degrade(4, -41, 14, -34, "#C27E42", "#8E4E2A", "#6E3A26"),
                    )
                    remplir(
                        trace(
                            (15.6, -35.2),
                            (11.4, -36.6, 7.2, -34.8),
                            (6.6, -33.4, 5.6, -31.6),
                            (9.4, -33.2, 15.4, -33.8),
                        ),
                        "#7E4628",
                    )
                    remplir(
                        trace(
                            (15.6, -36.9),
                            (11.4, -39.2, 7.2, -36.6),
                            (5.4, -35.0, 4.6, -32.2),
                            (7.4, -35.6, 10.6, -36.9),
                            (13.2, -37.0, 15.6, -36.0),
                        ),
                        "#FFFFFF",
                    )
                    halo(9.6, -23.4, 2.2, 5.4, "#FFFFFF", 70)
                # Aile
                aile = trace(
                    (4.4, -26.2),
                    (0, -28.4, -6.4, -26.0),
                    (-14.4, -23.0, -20.6, -17.0),
                    (-13.2, -15.2, -6.6, -16.4),
                    (2.6, -17.6, 4.4, -26.2),
                )
                remplir(aile, degrade(0, -28, -6, -15, "#E2B262", "#A86A36", "#6E3E2A"))
                with decoupe(aile):
                    plumes(
                        [(3.6, -25.6), (-4, -25.4), (-13, -20.8)],
                        [(2.6, -18.8), (-6, -17.0), (-15, -16.4)],
                        4,
                        10,
                        158,
                        5.0,
                        1.15,
                        ("#C28A48", "#A86A36", "#D29E56", "#8E5630"),
                        rgba("#4E2A22", 150),
                    )
                trait(
                    trace(
                        (4.4, -26.2),
                        (2.6, -17.6, -6.6, -16.4),
                        (-13.2, -15.2, -20.6, -17.0),
                        ferme=False,
                    ),
                    rgba("#3E1E1E", 170),
                    0.34,
                )
                # Bec
                remplir(
                    trace(
                        (14.8, -36.2),
                        (19.6, -35.6, 24.6, -31.8),
                        (19.8, -32.0, 15.4, -32.8),
                    ),
                    degrade(15, -36, 22, -31, "#A2A8B8", "#5E6478", "#2E3042"),
                )
                ligne(15.4, -34.1, 23.4, -32.0, "#1E1E2E", 0.3)
                ovale(17.2, -34.9, 0.5, 0.24, "#1E1E2E")
                # Œil
                ovale(11.6, -35.1, 1.6, 1.6, "#FFF2D2")
                ovale(11.7, -35.1, 1.36, 1.4, "#B2322E")
                ovale(11.8, -35.1, 0.86, 0.92, "#140C16")
                ovale(12.2, -35.6, 0.38, 0.38, "#FFFFFF")

    def poussin(x, y, e, sens=1, regard=0):
        """Boule de duvet noir."""
        with repere(x, y, e, 0, sens):
            halo(0, 0.2, 3.6, 0.5, "#8E4A52", 200)
            for a, b in ((-0.9, -1.4), (0.9, 1.9)):
                ligne(a, -2.4, b, 0, "#8E6E5E", 0.44)
                ligne(b, 0, b + 1.2, 0.1, "#8E6E5E", 0.4)
            ovale(
                -0.4,
                -4.0,
                3.5,
                2.8,
                radial(0.2, -5.2, 4.6, "#6E6488", "#322A42", "#1A1424"),
            )
            with repere(2.2, -7.2, 1, regard):
                remplir(trace((1.4, -0.9), (4.3, 0.2), (1.6, 0.9)), "#F2A23E")
                ovale(
                    0,
                    0,
                    2.2,
                    2.1,
                    radial(0.3, -0.9, 3.0, "#6E6488", "#322A42", "#1A1424"),
                )
                ovale(0.8, -0.3, 0.62, 0.66, "#FFFFFF")
                ovale(1.0, -0.3, 0.36, 0.42, "#100A16")
            feuille(-0.2, -4.6, 158, 3.0, 1.1, "#5E5478", "#8E84A8")
            for k in range(26):  # duvet
                t = math.radians(100 + 8 * k)
                ligne(
                    -0.4 + 3.2 * math.cos(t),
                    -4.0 + 2.5 * math.sin(t),
                    -0.4 + 3.85 * math.cos(t + 0.1),
                    -4.0 + 3.05 * math.sin(t + 0.1),
                    "#2A2238",
                    0.24,
                )

    # 1.6 -- Pierre latte et serpent noué --------------------------------------

    def serpent(debut, fin):
        """Portion du serpent, de la tête (0) au bout de la queue (18)."""
        corps = lisser(
            [
                (-15.4, -10.4),
                (-14.8, -5.6),
                (-9.0, -3.4),
                (0, -8.2),
                (4.6, -13.6),
                (0, -19.0),
                (-6.4, -24.0),
                (-12.0, -20.8),
                (-11.4, -14.6),
                (0, -10.6),
                (11.4, -14.6),
                (12.0, -20.8),
                (6.4, -24.0),
                (0, -19.0),
                (-4.6, -13.6),
                (0, -8.2),
                (9.0, -3.4),
                (13.4, -2.2),
                (15.6, -5.4),
            ],
            10,
        )
        pas = (len(corps) - 1) / 18
        i, j = int(debut * pas), int(fin * pas)
        axe = corps[i : j + 1]
        a, b = 1.8, 1.8 if fin < 18 else 0.4
        phase = -i % 5
        remplir(ruban(axe, (a + 0.42, b + 0.42)), "#4E2422")
        remplir(ruban(axe, (a, b)), "#C2743A")
        remplir(ruban(axe, (0.8 * a, 0.8 * b), -0.9, 0.1), "#E8A862")
        n = len(axe)
        for k in range(phase, n - 1, 5):
            l = 0.96 * (a + (b - a) * k / n)
            remplir(ruban(axe[k : k + 2], (l, l)), rgba("#7E3A26", 200))

    def pierre_et_serpent(x, y, e):
        alea = random.Random(8)
        with repere(x, y, e):
            halo(0, 0.6, 15, 1.8, "#8E4A52", 230)
            serpent(7.5, 10.5)  # derrière le pilier
            pilier = trace(
                (-7.4, 0.4),
                (-7.0, -8),
                (-6.2, -16),
                (-6.6, -27),
                (6.6, -27),
                (6.0, -15),
                (7.2, -7),
                (7.6, 0.4),
                (0, 1.4, -7.4, 0.4),
            )
            coupe = trace(
                (-13.4, -33.2),
                (-13.2, -38.6, -7.4, -39.8),
                (0, -41.2, 7.6, -39.6),
                (13.2, -38.6, 13.4, -33.0),
                (12.4, -27.4, 6.0, -25.8),
                (0, -25.0, -6.0, -25.8),
                (-12.4, -27.4, -13.4, -33.2),
            )
            for forme, zone in (
                (pilier, (-8, -28, 8, 1)),
                (coupe, (-14, -41, 14, -25)),
            ):
                remplir(
                    forme,
                    degrade(
                        zone[0],
                        0,
                        zone[2],
                        0,
                        "#FFF2E2",
                        "#D2C2C2",
                        "#A296AE",
                        "#7E7296",
                    ),
                )
                with decoupe(forme):
                    for _ in range(nombre(70)):
                        px, py = alea.uniform(zone[0], zone[2]), alea.uniform(
                            zone[1], zone[3]
                        )
                        ovale(
                            px,
                            py,
                            alea.uniform(0.2, 1.0),
                            alea.uniform(0.16, 0.6),
                            rgba(alea.choice(("#5E4662", "#FFFFFF", "#7E5E6E")), 100),
                        )
                    for _ in range(nombre(9)):
                        px, py = alea.uniform(zone[0], zone[2]), alea.uniform(
                            zone[1], zone[3]
                        )
                        courbe(
                            px,
                            py,
                            px + 1.0,
                            py + 2.0,
                            px + 0.2,
                            py + 4.6,
                            rgba("#4E3652", 130),
                            0.24,
                        )
            halo(0, -25.4, 8, 1.8, "#3E2842", 150)
            for px, r in ((-11.4, 1.8), (-7.6, 1.2), (9.4, 1.7)):  # mousse
                ovale(px, -36.6 - 0.3 * r, r, 0.6 * r, rgba("#7EB25E", 190))
            # Le nœud : un brin par-dessus l'autre
            for debut, fin in ((10, 14.5), (0, 4), (4, 8), (14.5, 18)):
                serpent(debut, fin)
            # Tête étourdie
            with repere(-15.6, -11.0, 1.0, -14):
                remplir(
                    trace(
                        (-2.4, 2.4),
                        (-3.4, -1.0, -2.6, -2.8),
                        (0, -5.0, 2.6, -2.8),
                        (3.4, -1.0, 2.4, 2.4),
                        (0, 3.8, -2.4, 2.4),
                    ),
                    "#4E2422",
                )
                remplir(
                    trace(
                        (-2.0, 2.0),
                        (-3.0, -1.0, -2.2, -2.6),
                        (0, -4.5, 2.2, -2.6),
                        (3.0, -1.0, 2.0, 2.0),
                        (0, 3.2, -2.0, 2.0),
                    ),
                    degrade(-3, 0, 3, 0, "#F2BE7E", "#D28A46", "#9E5A2E"),
                )
                for s in (-1, 1):
                    ovale(1.5 * s, -1.4, 1.35, 1.45, "#FFFFFF")
                    spirale = [
                        (
                            1.5 * s + 0.12 * k * math.cos(0.95 * k),
                            -1.4 + 0.12 * k * math.sin(0.95 * k),
                        )
                        for k in range(10)
                    ]
                    trait(trace(*spirale, ferme=False), "#2E1420", 0.26)
                    trait(
                        trace(
                            (1.5 * s - 1.3, -3.0),
                            (1.5 * s, -3.4 + 0.3 * s, 1.5 * s + 1.3, -3.0),
                            ferme=False,
                        ),
                        "#4E2422",
                        0.34,
                    )
                trait(
                    trace(
                        (-1.6, 1.4),
                        (-0.8, 0.8, 0, 1.4),
                        (0.8, 2.0, 1.6, 1.4),
                        ferme=False,
                    ),
                    "#4E2422",
                    0.34,
                )
                courbe(0.4, 1.7, 0.6, 3.2, 0.2, 4.4, "#E2284E", 0.42)
                for s in (-1, 1):
                    ligne(0.2, 4.4, 0.2 + 0.6 * s, 5.2, "#E2284E", 0.28)
            for k in range(4):  # étoiles de l'étourdi
                t = math.radians(-160 + 48 * k)
                remplir(
                    etoile(-16.2 + 5.6 * math.cos(t), -14.6 + 3.0 * math.sin(t), 0.95),
                    "#FFFBD2",
                )

    def frise():
        """Sinahi en croissant et pierres de fronde."""
        remplir(rect(-1, 93.2, 102, 8), "#00297B")
        remplir(rect(-1, 93.2, 102, 0.8), "#C62139")
        remplir(rect(-1, 99.5, 102, 0.8), "#C62139")
        for k in range(11):
            x = 0.0 + 10.0 * k
            remplir(
                trace(
                    (x - 2.4, 95.2),
                    (x - 2.0, 99.0, x, 98.9),
                    (x + 2.0, 99.0, x + 2.4, 95.2),
                    (x + 1.4, 97.2, x, 97.2),
                    (x - 1.4, 97.2, x - 2.4, 95.2),
                ),
                "#FFFBEE",
            )
            ovale(x, 95.6, 0.5, 0.5, "#FFC23E")
            c = x + 5.0
            remplir(
                trace(
                    (c - 2.4, 96.9), (c, 94.0, c + 2.4, 96.9), (c, 99.8, c - 2.4, 96.9)
                ),
                "#FFC23E",
            )
            for d, q in ((-0.9, 0.7), (0, 1.1), (0.9, 0.7)):
                ligne(c + d, 96.9 - q, c + d, 96.9 + q, "#C62139", 0.4)

    def guam(l, h):
        """Sceau en pierre de fronde : cocotier, pirogue et plage."""
        remplir(rect(0, 0, l, h), "#C62139")
        b = 0.045 * h
        remplir(rect(b, b, l - 2 * b, h - 2 * b), "#00297B")
        x, y = l / 2, h / 2

        def amande(k):
            return trace(
                (x, y - 0.27 * h * k),
                (
                    x + 0.12 * h * k,
                    y - 0.19 * h * k,
                    x + 0.17 * h * k,
                    y - 0.06 * h * k,
                ),
                (x + 0.2 * h * k, y + 0.12 * h * k, x, y + 0.27 * h * k),
                (x - 0.2 * h * k, y + 0.12 * h * k, x - 0.17 * h * k, y - 0.06 * h * k),
                (x - 0.12 * h * k, y - 0.19 * h * k, x, y - 0.27 * h * k),
            )

        remplir(amande(1.12), "#C62139")
        sceau = amande(0.96)
        remplir(sceau, "#92DBFC")
        with decoupe(sceau):
            remplir(rect(x - 3, y + 0.06 * h, 6, 0.09 * h), "#0E82DE")
            remplir(
                trace(
                    (x - 3, y + 0.17 * h),
                    (x, y + 0.13 * h, x + 3, y + 0.08 * h),
                    (x + 3, y + 3),
                    (x - 3, y + 3),
                ),
                "#FFD55A",
            )
            remplir(
                trace(
                    (x - 0.1 * h, y + 0.08 * h),
                    (x - 0.05 * h, y + 0.02 * h),
                    (x - 0.02 * h, y + 0.09 * h),
                ),
                "#FFFFFF",
            )
            courbe(
                x + 0.05 * h,
                y + 0.14 * h,
                x - 0.02 * h,
                y + 0.04 * h,
                x,
                y - 0.12 * h,
                "#8A4102",
                0.2,
            )
            for k in range(8):
                t = math.radians(-180 + 26 * k)
                courbe(
                    x,
                    y - 0.12 * h,
                    x + 0.05 * h * math.cos(t),
                    y - 0.12 * h + 0.09 * h * math.sin(t),
                    x + 0.09 * h * math.cos(t),
                    y - 0.09 * h + 0.06 * h * math.sin(t),
                    "#0E8E2E",
                    0.18,
                )
        for k, traits in enumerate(
            (
                ((2, 0), (0, 0), (0, 3), (2, 3), (2, 2)),
                ((0, 0), (0, 3), (2, 3), (2, 0)),
                ((0, 3), (1, 0), (2, 3)),
                ((0, 3), (0, 0), (1, 2), (2, 0), (2, 3)),
            )
        ):
            gx = x + (-0.125 + 0.068 * k) * h
            trait(
                trace(
                    *[
                        (gx + 0.022 * h * a, y - 0.03 * h + 0.018 * h * c)
                        for a, c in traits
                    ],
                    ferme=False
                ),
                "#C62139",
                0.1,
            )

    def etats_unis(l, h):
        """Bannière étoilée."""
        for i in range(13):
            remplir(
                rect(0, i * h / 13, l, h / 13 + 0.02), "#FFFFFF" if i % 2 else "#BF0A30"
            )
        cl, ch = 0.4 * l, 7 * h / 13
        remplir(rect(0, 0, cl, ch), "#00205B")
        for j in range(9):
            for i in range(6 - j % 2):
                remplir(
                    etoile(cl * (1 + 2 * i + j % 2) / 12, ch * (j + 1) / 10, 0.031 * h),
                    "#FFFFFF",
                )

    def drapeau():
        """Drapeau de Guam, puis bannière étoilée."""
        with cadre_drapeau(19.38, 10.4):
            guam(19.38, 10.4)
        with cadre_drapeau(19.76, 10.4, 24.98):
            etats_unis(19.76, 10.4)

    # 1.7 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        baie()
        proa(37.0, 60.4, 0.72)
        falaise()
        amants(73.4, 38.6, 0.86)
        rivage()
        bougainvillee()
        pierre_et_serpent(84.0, 90.4, 0.94)
        koko(33.0, 89.8, 0.98)
        poussin(8.0, 90.6, 1.02)
        poussin(53.4, 90.8, 0.94, 1, -10)
        poussin(61.6, 88.6, 0.86, 1, -30)
        assombrir_bords("#4E1E5E", 90)
        frise()
        drapeau()
    finally:
        painter.restore()
