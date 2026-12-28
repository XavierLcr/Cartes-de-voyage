################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.211 – Sint Maarten                                                       #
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


def draw_sint_maarten_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    Plage de Maho : la piste de l'aéroport commence juste derrière le sable, et les avions passent à moins
    de trente mètres des baigneurs. Tout s'envole, un pélican (l'oiseau national) guide la manœuvre
    avec ses bâtons, et un vacancier continue sa sieste. Frise en madras, jumelle de Saint-Martin.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (90.0, 10.0)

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

    # 1.2 -- Ciel, lagon et plage de Maho --------------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 62),
            degrade(0, 0, 0, 58, "#0E76C2", "#3EB2E6", "#9EE2EE", "#F2FBE2"),
        )
        x, y = SOLEIL
        rayons(x, y, 20, 110, "#FFFFFF", 55)
        halo(x, y, 20, 18, "#FFFBD2", 240)
        ovale(x, y, 4.6, 4.6, "#FFF6C2")
        alea = random.Random(10)
        for cx, cy, l, h in (
            (10.0, 46.0, 10.0, 4.6),
            (88.0, 50.0, 11.0, 4.4),
            (30.0, 53.0, 6.0, 2.2),
            (66.0, 54.0, 7.0, 2.4),
        ):
            nuage(cx, cy, l, h, "#FFFFFF", "#FFFBF0", "#8EC6DE", alea, 22)

    def lagon():
        alea = random.Random(1954)
        remplir(
            rect(-1, 57.4, 102, 16),
            degrade(0, 57.4, 0, 73, "#0E6EB2", "#1EAEC6", "#7EE6DA"),
        )
        vagues(57.8, 70, ("#FFFFFF", "#0E7EB2", "#C2FFF2"), alea, 190)
        remplir(
            trace((101, 58.4), (88, 55.6, 76, 57.8), (76, 58.6), (101, 60.6)),
            degrade(0, 55, 0, 60, "#6EB26E", "#2E7E5E"),
        )
        for x, e in ((82.6, 0.5), (87.4, 0.6), (93.4, 0.5)):
            palmier(
                x,
                57.6,
                x + 0.6,
                57.6 - 10 * e,
                e,
                int(x),
                ("#1E7E52", "#3EA25E", "#5EB66E"),
                noix=None,
            )
        for x, l in ((12, 5.0), (47, 3.4)):  # voiliers au mouillage
            voilier(x, 60.6, l / 6, "#FFFFFF", "#FF7E5E", "#1E4E8E", "#0E5E8E")
        plage = trace(
            (-1, 70.4),
            (24, 67.6, 48, 70.0),
            (76, 73.0, 101, 68.6),
            (101, 101),
            (-1, 101),
        )
        remplir(plage, degrade(0, 68, 0, 93, "#FFFBEA", "#FFE9BE", "#F2CC94"))
        for d, a in ((0.0, 255), (1.1, 120)):
            trait(
                trace(
                    (-1, 70.4 + d),
                    (24, 67.6 + d, 48, 70.0 + d),
                    (76, 73.0 + d, 101, 68.6 + d),
                    ferme=False,
                ),
                rgba("#FFFFFF", a),
                1.1 - 0.4 * d,
            )
        with decoupe(plage):
            for _ in range(nombre(170)):
                x, y = alea.uniform(0, 100), alea.uniform(72, 93)
                ovale(
                    x,
                    y,
                    alea.uniform(0.1, 0.4),
                    alea.uniform(0.06, 0.18),
                    rgba(alea.choice(("#D2A26E", "#FFFFFF", "#E2B682")), 190),
                )
            for k in range(9):  # rides de sable
                y = 74.4 + 2.2 * k
                courbe(
                    -1,
                    y,
                    50,
                    y + (1.2 if k % 2 else -1.0),
                    101,
                    y,
                    rgba("#E2B67E", 90),
                    0.4,
                )

    # 1.3 -- Le gros-porteur ---------------------------------------------------

    def reacteur(x, y, r):
        ovale(
            x,
            y,
            r,
            r,
            degrade(x - r, y - r, x + r, y + r, "#FFFFFF", "#C2D2E2", "#6E86A8"),
        )
        ovale(x, y, 0.82 * r, 0.82 * r, radial(x, y, r, "#3E4E6E", "#1A2440"))
        for k in range(16 if detail else 8):
            a = math.tau * k / (16 if detail else 8)
            courbe(
                x,
                y,
                x + 0.5 * r * math.cos(a + 0.35),
                y + 0.5 * r * math.sin(a + 0.35),
                x + 0.78 * r * math.cos(a),
                y + 0.78 * r * math.sin(a),
                "#8EA2C2",
                0.3,
            )
        ovale(x, y, 0.24 * r, 0.24 * r, "#E2EAF2")
        courbe(
            x - 0.12 * r, y, x, y - 0.24 * r, x + 0.14 * r, y - 0.02 * r, "#1A2440", 0.3
        )

    def roues(x, y, n, r):
        for k in range(n):
            px = x + (k - (n - 1) / 2) * 2.1 * r
            remplir(
                rect(px - 0.8 * r, y - r, 1.6 * r, 2 * r),
                degrade(px - r, 0, px + r, 0, "#1A1826", "#4E4A5E", "#1A1826"),
            )

    def avion(x, y, e, roulis):
        """Quadriréacteur vu de face, train sorti, phares allumés."""
        blanc, gris, bleu = "#FFFFFF", "#B2C6DA", "#1E4E9E"
        with repere(x, y, e, roulis):
            # Empennage
            for s in (-1, 1):
                remplir(
                    trace(
                        (3.0 * s, -5.0),
                        (18.4 * s, -9.4),
                        (18.6 * s, -8.6),
                        (3.0 * s, -2.8),
                    ),
                    degrade(0, -9, 0, -3, blanc, gris),
                )
            remplir(
                trace((-1.3, -7), (-0.5, -26.0), (0.5, -26.0), (1.3, -7)),
                degrade(-1, 0, 1, 0, "#E2304A", "#A8143A"),
            )
            # Voilure et volets
            for s in (-1, 1):
                remplir(
                    trace(
                        (6.0 * s, 1.0),
                        (26 * s, -2.2),
                        (45.6 * s, -8.0),
                        (47.0 * s, -11.0),
                        (46.8 * s, -7.0),
                        (26 * s, 1.0),
                        (6.0 * s, 7.4),
                    ),
                    degrade(0, -8, 0, 7, blanc, "#DCE8F2", "#7E9ABE"),
                )
                remplir(
                    trace(
                        (8.0 * s, 6.2),
                        (26 * s, 0.9),
                        (38 * s, -2.6),
                        (37 * s, -1.0),
                        (26 * s, 3.0),
                        (9.0 * s, 9.0),
                    ),
                    degrade(0, -2, 0, 9, "#A2B6D2", "#5E7AA8"),
                )
                trait(
                    trace(
                        (6.0 * s, 1.4), (26 * s, -1.9), (45.6 * s, -7.7), ferme=False
                    ),
                    blanc,
                    0.4,
                )
                ovale(46.8 * s, -9.6, 0.7, 0.7, "#E2304A" if s > 0 else "#2ED27E")
                for px, py, r in ((31.4, 5.0, 4.3), (17.6, 9.4, 4.8)):
                    remplir(
                        trace(
                            ((px - 0.8) * s, py - r - 3.0),
                            ((px + 0.8) * s, py - r - 3.4),
                            ((px + 0.7) * s, py),
                            ((px - 0.7) * s, py),
                        ),
                        "#8EA2C2",
                    )
                    reacteur(px * s, py, r)
                # Train principal
                ligne(8.0 * s, 8, 9.4 * s, 18.2, "#6E7E9A", 1.5)
                ligne(6.6 * s, 9, 9.0 * s, 15.4, "#A2B2CA", 0.7)
                roues(9.4 * s, 19.6, 2, 1.7)
            ligne(0, 9, 0, 17.0, "#8E9EBA", 1.3)
            roues(0, 18.0, 2, 1.3)
            # Fuselage
            fuselage = QPainterPath()
            fuselage.addEllipse(QPointF(0, 0), 10.2, 10.6)
            remplir(fuselage, radial(3.0, -4.0, 15, blanc, blanc, "#DCE8F4", "#8EA6CA"))
            with decoupe(fuselage):
                remplir(
                    trace((-12, 3.0), (0, 7.4, 12, 3.0), (12, 12), (-12, 12)),
                    degrade(0, 3, 0, 11, "#2E76D2", bleu),
                )
                trait(trace((-12, 2.6), (0, 7.0, 12, 2.6), ferme=False), "#FFB22E", 1.0)
                halo(0, 1.6, 4.4, 3.0, "#C2D2E6", 150)
            for s in (-1, 1):  # pare-brise
                for a, b, h1, h2 in ((0.35, 3.4, -5.6, -5.2), (3.8, 6.6, -5.1, -4.0)):
                    vitre = trace(
                        (a * s, h1),
                        (b * s, h2),
                        ((b + 0.7) * s, h2 + 2.7),
                        (a * s, h1 + 2.8),
                    )
                    remplir(vitre, degrade(0, h1, 0, h1 + 3, "#2E4672", "#141E3A"))
                    ligne(
                        (a + 0.5) * s, h1 + 0.8, (a + 1.3) * s, h1 + 0.8, "#A2CAE6", 0.3
                    )
            for px, py, r in (
                (-6.6, 5.0, 5.0),
                (6.6, 5.0, 5.0),
                (0, 13.6, 4.2),
            ):  # phares
                halo(px, py, r, r, "#FFFBD2", 240)
                ovale(px, py, 0.2 * r, 0.2 * r, "#FFFFFF")

    def souffle():
        for x, y, l in (
            (22, 45.6, 9),
            (66, 57.0, 8),
            (32, 62.4, 9),
            (84, 44.6, 8),
            (12, 56.0, 7),
        ):
            trait(
                trace(
                    (x, y),
                    (x + 0.5 * l, y - 1.2, x + 0.8 * l, y),
                    (x + l, y + 0.8, x + l, y - 0.8),
                    (x + 0.94 * l, y - 1.6, x + 0.86 * l, y - 0.8),
                    ferme=False,
                ),
                rgba("#FFFFFF", 215),
                0.44,
            )

    def objets_volants():
        # Chapeau de paille
        with repere(19.6, 53.4, 1.0, 24):
            ovale(0, 0, 5.0, 1.5, degrade(-5, 0, 5, 0, "#D29E4E", "#FFE29E"))
            remplir(
                trace(
                    (-2.6, -0.2),
                    (-2.6, -3.6, 0, -3.6),
                    (2.6, -3.6, 2.6, -0.2),
                    (0, 0.8, -2.6, -0.2),
                ),
                degrade(-3, 0, 3, 0, "#D29E4E", "#FFE9B2"),
            )
            remplir(
                trace(
                    (-2.65, -1.3),
                    (0, -0.4, 2.65, -1.3),
                    (2.6, -0.2),
                    (0, 0.7, -2.6, -0.2),
                ),
                "#E2304A",
            )
        # Parasol retourné
        with repere(10.4, 35.4, 0.86, 28):
            ligne(0, 0, 0, 13.6, "#F2F2F6", 0.7)
            for k in range(6):
                a, b = -8 + 16 * k / 6, -8 + 16 * (k + 1) / 6
                remplir(
                    trace(
                        (0, -4.4),
                        (0.9 * a, -3.4, a, 1.2),
                        ((a + b) / 2, 0.2, b, 1.2),
                        (0.9 * b, -3.4, 0, -4.4),
                    ),
                    "#FFD23E" if k % 2 else "#F2386E",
                )
        # Ballon, tong, journal
        ovale(40.6, 60.6, 2.5, 2.5, "#FFFFFF")
        for k in range(3):
            with repere(40.6, 60.6, 1, 120 * k + 20):
                remplir(
                    trace(
                        (0, 0),
                        (1.4, -1.6, 2.4, -0.7),
                        (2.6, 0.2, 2.4, 0.7),
                        (1.2, 0.4, 0, 0),
                    ),
                    ("#E2304A", "#1E8EE2", "#FFC92E")[k],
                )
        with repere(24.6, 60.8, 1, -38):
            remplir(
                trace(
                    (-2.2, 0),
                    (-2.2, -1.1, 0, -0.8),
                    (2.4, -1.2, 2.4, 0),
                    (2.4, 1.2, 0, 0.8),
                    (-2.2, 1.1, -2.2, 0),
                ),
                "#2EB2A2",
            )
            trait(
                trace((0.2, -0.7), (1.4, 0), (0.2, 0.7), ferme=False), "#FFF2C2", 0.34
            )

    def panneau():
        """L'avertissement de la clôture."""
        for x in (4.4, 13.4):
            ligne(x, 72, x, 89.6, "#8E9AAE", 0.9)
        remplir(rect(1.4, 65.6, 15.0, 11.4), "#FFFFFF")
        remplir(rect(2.0, 66.2, 13.8, 3.2), "#E2203E")
        lettres("DANGER", 3.6, 66.9, 1.9, "#FFFFFF", 0.36)
        with repere(6.0, 72.8, 0.95, -8):  # pictogramme avion
            remplir(
                trace(
                    (-2.8, -0.6),
                    (1.8, -0.9),
                    (3.2, 0.0),
                    (1.8, 0.5),
                    (0.6, 0.5),
                    (-0.8, 2.6),
                    (-1.6, 2.6),
                    (-0.8, 0.5),
                    (-2.4, 0.4),
                    (-3.6, -1.8),
                    (-2.8, -1.8),
                ),
                "#1A1A2E",
            )
        ovale(11.6, 71.4, 0.7, 0.7, "#1A1A2E")  # et baigneur emporté
        trait(
            trace((11.2, 72.4), (13.2, 73.8), (14.8, 73.2), ferme=False), "#1A1A2E", 0.7
        )
        trait(trace((13.2, 73.8), (14.6, 75.0), ferme=False), "#1A1A2E", 0.6)
        trait(trace((11.4, 72.6), (10.2, 73.8), ferme=False), "#1A1A2E", 0.5)

    def lettres(texte, x, y, h, c, ep):
        formes = {
            "A": (((0, 4), (1.1, 0), (2.2, 4)), ((0.45, 2.7), (1.75, 2.7))),
            "D": (
                ((0, 0), (1.2, 0), (2.1, 1.0), (2.1, 3.0), (1.2, 4), (0, 4), (0, 0)),
            ),
            "E": (((2, 0), (0, 0), (0, 4), (2, 4)), ((0, 2), (1.6, 2))),
            "G": (
                (
                    (2.1, 0.7),
                    (1.5, 0),
                    (0.6, 0),
                    (0, 0.8),
                    (0, 3.2),
                    (0.6, 4),
                    (1.5, 4),
                    (2.1, 3.3),
                    (2.1, 2.2),
                    (1.2, 2.2),
                ),
            ),
            "N": (((0, 4), (0, 0), (2, 4), (2, 0)),),
            "R": (
                ((0, 4), (0, 0), (1.5, 0), (2, 0.6), (2, 1.5), (1.5, 2.1), (0, 2.1)),
                ((1.1, 2.1), (2.1, 4)),
            ),
        }
        for signe in texte:
            for points in formes[signe]:
                trait(
                    trace(
                        *[(x + px * h / 4, y + py * h / 4) for px, py in points],
                        ferme=False
                    ),
                    c,
                    ep,
                )
            x += 0.78 * h

    # 1.4 -- Baigneurs ---------------------------------------------------------

    def dormeur(x, y, e):
        """Sieste imperturbable sur la chaise longue."""
        peau, ombre = "#E2A27E", "#B2715A"
        with repere(x, y, e):
            halo(2, 0.2, 23, 1.8, "#8E5E3E", 190)
            for px, d in ((-13, -1.6), (13.6, 1.4)):
                ligne(px, -5.6, px + d, 0, "#B2743E", 1.1)
                ligne(px + 2.6, -5.6, px + 2.6 - d, 0, "#D29E5E", 1.1)
            remplir(
                trace(
                    (-23.0, -15.6),
                    (-20.8, -16.6),
                    (-9.6, -7.2),
                    (21.0, -7.2),
                    (21.0, -5.2),
                    (-10.6, -5.2),
                ),
                degrade(0, -16, 0, -5, "#FFFFFF", "#D2E6F2"),
            )
            for k in range(9):
                remplir(rect(-7.6 + 3.2 * k, -7.2, 1.6, 2.0), "#1E8EC2")
            # Jambes croisées
            for pts, c in (
                ([(1.4, -10.0), (10.0, -9.4), (19.6, -8.8)], (peau, ombre)),
                ([(1.4, -10.8), (10.0, -14.0), (18.6, -10.6)], ("#F2BC96", peau)),
            ):
                remplir(
                    ruban(lisser(pts, 8), (2.7, 1.9, 1.2)), degrade(0, -14, 0, -7, *c)
                )
            for px, py, a in ((20.0, -9.4, 0), (19.0, -11.4, -8)):
                with repere(px, py, 1, a):
                    remplir(
                        trace(
                            (-1.4, 1.2),
                            (-1.0, -1.0),
                            (0.4, -4.0, 1.6, -3.4),
                            (2.0, -1.0, 1.2, 1.3),
                        ),
                        peau,
                    )
            # Torse, short
            torse = trace(
                (-15.6, -13.6),
                (-13.0, -17.4, -8.6, -15.8),
                (-3.6, -17.2, -0.6, -13.8),
                (2.4, -12.6, 3.0, -9.6),
                (2.0, -7.2, -2.0, -7.2),
                (-9.0, -7.2, -12.8, -9.6),
            )
            remplir(torse, degrade(0, -17, 0, -7, "#F2BC96", peau, ombre))
            remplir(
                trace(
                    (-2.4, -14.4),
                    (0.6, -13.6, 5.6, -13.6),
                    (7.4, -11.0, 6.8, -7.6),
                    (-1.6, -7.2),
                    (-0.4, -10.8, -2.4, -14.4),
                ),
                degrade(0, -14, 0, -7, "#FF7E3E", "#E2503E"),
            )
            for px, py in ((0.6, -11.8), (3.6, -11.6), (2.0, -9.2), (5.2, -9.0)):
                corolle(px, py, 1.0, 5, 30 * px, "#FFFFFF", "#FFE23E", 0.6)
            # Bras sous la nuque, l'autre avec le verre
            nuque = ruban(
                lisser([(-11.6, -13.4), (-16.6, -11.4), (-20.0, -15.0)], 8),
                (1.9, 1.5, 1.1),
            )
            nuque.addEllipse(QPointF(-11.6, -13.4), 1.9, 1.9)
            nuque.setFillRule(Qt.FillRule.WindingFill)
            remplir(nuque, ombre)
            ovale(
                -17.0, -18.4, 3.5, 3.6, degrade(-20, 0, -14, 0, ombre, peau, "#F2BC96")
            )
            remplir(
                trace(
                    (-20.4, -17.4),
                    (-21.0, -22.6, -16.4, -22.2),
                    (-14.6, -21.6, -14.4, -20.2),
                    (-17.4, -20.6, -18.2, -18.4),
                    (-19.0, -16.4, -20.4, -17.4),
                ),
                "#5E3A2E",
            )
            remplir(
                trace(
                    (-16.8, -20.0),
                    (-13.2, -19.4),
                    (-13.4, -17.4),
                    (-15.6, -17.2),
                    (-17.0, -18.0),
                ),
                "#1A1A2E",
            )
            ligne(-16.2, -19.4, -15.0, -19.2, "#7EA2D2", 0.3)
            courbe(-16.4, -16.4, -15.6, -15.0, -14.2, -15.4, "#8E3E36", 0.44)
            remplir(
                trace(
                    (-14.0, -18.0),
                    (-12.4, -16.9, -13.0, -16.4),
                    (-13.8, -16.1, -14.4, -16.6),
                ),
                "#F2B48E",
            )
            bras = ruban(
                lisser([(-9.8, -13.6), (-7.8, -10.6), (-5.6, -11.0), (-3.0, -16.8)], 8),
                (1.7, 1.5, 1.4, 1.0),
            )
            bras.addEllipse(QPointF(-9.8, -13.6), 1.7, 1.7)
            bras.setFillRule(Qt.FillRule.WindingFill)
            trait(bras.simplified(), ombre, 0.6)
            remplir(bras, degrade(0, -17, 0, -9, "#FFD2AE", "#F2BC96"))
            verre = trace((-4.4, -21.6), (-1.0, -21.6), (-1.5, -16.6), (-3.9, -16.6))
            remplir(verre, degrade(0, -21, 0, -16.6, "#FFE23E", "#FF8E2E", "#F2385E"))
            trait(verre, "#FFFFFF", 0.3)
            ligne(-2.4, -20.0, -0.4, -24.4, "#2EB2A2", 0.4)
            ovale(-4.3, -21.8, 1.0, 1.0, "#FFB22E")
            ovale(-2.8, -17.2, 1.2, 1.1, peau)
            for px, py, h in (
                (-13.0, -24.4, 1.8),
                (-10.4, -27.6, 2.4),
                (-7.0, -31.6, 3.0),
            ):  # zzz
                trait(
                    trace(
                        (px, py - h),
                        (px + h, py - h),
                        (px, py),
                        (px + h, py),
                        ferme=False,
                    ),
                    "#1E4E9E",
                    0.22 * h + 0.14,
                )

    def baigneuse(x, y, e):
        """Elle retient sa capeline, robe au vent."""
        peau, ombre = "#8E5A3E", "#5E3632"
        with repere(x, y, e):
            halo(0, 0.2, 6, 1.0, "#8E5E3E", 190)
            for d in (-1.4, 1.6):
                remplir(
                    ruban([(d, -9), (d * 1.1, -0.8)], (1.2, 0.8)),
                    degrade(-2, 0, 3, 0, peau, ombre),
                )
                ovale(1.1 * d - 0.6, -0.4, 1.3, 0.6, peau)
            robe = trace(
                (-2.4, -18.6),
                (2.4, -18.6),
                (3.0, -13.4),
                (7.4, -11.0, 10.4, -11.8),
                (9.8, -8.0, 6.6, -6.2),
                (2.0, -5.8, -3.6, -7.4),
                (-3.8, -12.0, -2.4, -18.6),
            )
            remplir(robe, degrade(-4, 0, 10, 0, "#FFE23E", "#FFB62E", "#F28E2E"))
            with decoupe(robe):
                for k in range(3):
                    courbe(
                        0.4 + 0.8 * k,
                        -13,
                        3 + 1.6 * k,
                        -9.6,
                        5.6 + 1.6 * k,
                        -7.0 - 1.6 * k,
                        rgba("#D2662E", 170),
                        0.4,
                    )
            remplir(
                ruban(
                    lisser([(2.0, -18.0), (5.6, -21.0), (3.6, -25.4)], 8),
                    (1.1, 0.95, 0.7),
                ),
                ombre,
            )
            remplir(rect(-0.9, -20.4, 1.8, 2.4), ombre)
            for k in range(4):  # cheveux
                courbe(
                    1.0,
                    -23.6 + 0.8 * k,
                    5.6,
                    -23.4 + 1.2 * k,
                    8.4 - 0.7 * k,
                    -21.0 + 1.0 * k,
                    "#241628",
                    1.3,
                )
            ovale(0, -22.8, 2.9, 3.1, degrade(-3, 0, 3, 0, "#A86E4A", peau, ombre))
            ovale(-1.2, -23.0, 0.5, 0.56, "#1A1018")
            ovale(1.0, -23.0, 0.5, 0.56, "#1A1018")
            ovale(-0.2, -21.2, 0.85, 0.7, "#6E1626")
            with repere(0.2, -25.0, 1, 10):
                ovale(
                    0,
                    0,
                    6.8,
                    1.7,
                    degrade(-7, 0, 7, 0, "#FFFFFF", "#FFE2EE", "#F2A2C2"),
                )
                remplir(
                    trace(
                        (-2.8, -0.4),
                        (-2.8, -4.0, 0, -4.0),
                        (2.8, -4.0, 2.8, -0.4),
                        (0, 0.5, -2.8, -0.4),
                    ),
                    degrade(-3, 0, 3, 0, "#FFFFFF", "#F2C2D6"),
                )
                trait(
                    trace((-2.7, -0.7), (0, 0.2, 2.7, -0.7), ferme=False),
                    "#F2387E",
                    1.0,
                )
            remplir(
                ruban(
                    lisser([(-2.0, -18.0), (-6.4, -20.4), (-4.4, -25.6)], 8),
                    (1.1, 0.95, 0.7),
                ),
                peau,
            )
            ovale(-4.3, -26.0, 0.9, 0.9, peau)

    def enfant(x, y, e):
        """Il saute les bras en l'air."""
        peau, ombre = "#C2845A", "#8E5440"
        ovale(x, y + 0.2, 3.0 * e, 0.6 * e, rgba("#8E5E3E", 130))
        with repere(x, y - 3.4 * e, e):
            for pts in (
                [(-1.0, -5.4), (-3.4, -3.0), (-2.4, 0.4)],
                [(1.0, -5.4), (3.6, -3.8), (4.4, -0.6)],
            ):
                remplir(
                    ruban(lisser(pts, 7), (1.2, 1.0, 0.7)),
                    degrade(-3, 0, 4, 0, peau, ombre),
                )
            remplir(
                trace((-2.2, -8.0), (2.2, -8.0), (2.8, -4.4), (0, -5.0), (-2.6, -4.4)),
                "#1E6ED2",
            )
            remplir(
                trace((-2.4, -12.6), (2.4, -12.6), (2.2, -7.6), (-2.2, -7.6)),
                degrade(-2, 0, 2, 0, peau, ombre),
            )
            for s in (-1, 1):
                remplir(
                    ruban(
                        lisser(
                            [(2.0 * s, -12.0), (4.6 * s, -14.6), (5.4 * s, -19.0)], 7
                        ),
                        (0.95, 0.85, 0.6),
                    ),
                    peau if s < 0 else ombre,
                )
                ovale(5.5 * s, -19.4, 0.8, 0.8, peau)
            ovale(0, -15.6, 2.7, 2.8, degrade(-3, 0, 3, 0, "#D29A6E", peau, ombre))
            remplir(
                trace(
                    (-2.8, -15.4),
                    (-3.2, -19.2, 0, -19.2),
                    (3.2, -19.2, 2.8, -15.4),
                    (0.4, -17.6, -2.8, -15.4),
                ),
                "#2A1A24",
            )
            for s in (-1, 1):
                ovale(1.0 * s, -15.4, 0.42, 0.5, "#1A1018")
            remplir(
                trace((-1.2, -14.4), (1.2, -14.4), (0, -12.4, -1.2, -14.4)), "#8E1E2E"
            )

    def pelican(x, y, e):
        """Pélican brun placeur d'avions, sur son poteau."""
        brun, clair, nuit = "#6E5A5E", "#A8968E", "#3E3240"
        with repere(x, y, e):
            halo(0, 14.2, 4.6, 0.8, "#8E5E3E", 190)
            remplir(
                rect(-2.4, 0.4, 4.8, 14),
                degrade(-2.4, 0, 2.4, 0, "#8E6A4E", "#C29E72", "#6E4E3E"),
            )
            ovale(0, 0.4, 2.4, 0.7, "#D2B282")
            for s in (-1, 1):  # ailes levées, bâtons lumineux
                halo(13.4 * s, -30.4, 4.0, 5.4, "#FF9E2E", 210)
                ligne(12.6 * s, -23.4, 13.2 * s, -26.4, "#241A2A", 1.3)
                ligne(13.2 * s, -26.4, 14.4 * s, -33.4, "#FF6E1E", 1.8)
                ligne(13.2 * s, -26.6, 14.3 * s, -33.0, "#FFE27E", 0.7)
                bras = lisser(
                    [(4.0 * s, -12.0), (9.0 * s, -15.6), (12.2 * s, -22.6)], 9
                )
                for k in range(9):
                    px, py = bras[int((len(bras) - 1) * (0.1 + 0.9 * k / 8))]
                    a = 88 - 8.0 * k
                    plume(
                        px,
                        py,
                        a if s > 0 else 180 - a,
                        8.0 - 0.3 * k,
                        1.15,
                        nuit if k % 2 else brun,
                        clair,
                    )
                for k in range(8):
                    px, py = bras[int((len(bras) - 1) * (0.06 + 0.92 * k / 7))]
                    a = 82 - 8.0 * k
                    plume(
                        px,
                        py,
                        a if s > 0 else 180 - a,
                        4.0,
                        1.1,
                        mix(brun, clair, 0.3 + 0.35 * (k % 2)),
                        None,
                    )
                remplir(ruban(bras, (1.8, 1.4, 1.1)), clair)
                remplir(
                    trace(
                        (0.6 * s, -0.2),
                        (1.8 * s, -1.4),
                        (3.4 * s, 0.4),
                        (2.4 * s, 0.9),
                        (1.6 * s, 0.5),
                        (0.8 * s, 0.9),
                    ),
                    "#5E5A72",
                )
            corps = trace(
                (-3.0, -19.0),
                (-3.4, -14.6, -5.8, -11.4),
                (-7.4, -4.6, -3.6, -1.0),
                (0, 0.6, 3.6, -1.0),
                (7.4, -4.6, 5.8, -11.4),
                (3.4, -14.6, 3.0, -19.0),
            )
            remplir(corps, degrade(-6, 0, 6, 0, nuit, brun, clair, brun))
            cou = trace(
                (-2.7, -24.0),
                (-3.4, -17.0, -3.0, -11.0),
                (0, -8.6, 3.0, -11.0),
                (3.4, -17.0, 2.7, -24.0),
            )
            remplir(cou, degrade(-3, 0, 3, 0, "#E2DAD2", "#FFFFFF", "#D2C6C6"))
            ovale(
                0, -24.6, 3.5, 3.6, radial(0.6, -26, 5, "#FFF2B2", "#FFFFFF", "#E2D6D2")
            )
            # Gilet orange
            remplir(
                trace(
                    (-5.4, -11.2),
                    (-2.8, -13.4),
                    (-1.0, -4.0),
                    (-1.6, -0.4),
                    (-4.6, -1.4),
                    (-7.0, -5.6, -5.4, -11.2),
                ),
                degrade(-7, 0, 0, 0, "#F2661E", "#FFA22E"),
            )
            remplir(
                trace(
                    (5.4, -11.2),
                    (2.8, -13.4),
                    (1.0, -4.0),
                    (1.6, -0.4),
                    (4.6, -1.4),
                    (7.0, -5.6, 5.4, -11.2),
                ),
                degrade(0, 0, 7, 0, "#FFA22E", "#F2661E"),
            )
            for s in (-1, 1):
                ligne(1.5 * s, -4.4, 6.0 * s, -5.6, "#FFFBD2", 0.9)
            # Bec
            remplir(
                trace(
                    (-2.1, -23.6),
                    (0, -25.0, 2.1, -23.6),
                    (2.4, -16.4, 0.4, -8.8),
                    (0, -8.0),
                    (-0.4, -8.8),
                    (-2.4, -16.4, -2.1, -23.6),
                ),
                degrade(-2, 0, 2, 0, "#C28E5E", "#FFD29E", "#B27E56"),
            )
            ligne(0, -23.6, 0, -9.0, "#8E5E46", 0.34)
            for s in (-1, 1):
                ovale(2.2 * s, -25.2, 1.05, 1.1, "#FFFBE2")
                ovale(2.1 * s, -25.6, 0.55, 0.62, "#1A1018")
                ovale(
                    3.9 * s,
                    -24.8,
                    1.1,
                    1.9,
                    degrade(0, -27, 0, -23, "#2ED2B2", "#0E8E8E"),
                )
            trait(
                trace(
                    (-3.9, -26.2),
                    (-3.4, -30.0, 0, -30.0),
                    (3.4, -30.0, 3.9, -26.2),
                    ferme=False,
                ),
                "#2E2A3E",
                0.9,
            )

    def lantanas():
        alea = random.Random(27)
        for x, y in ((1.0, 91.6), (6.4, 93.4), (12.0, 93.6)):
            for k in range(5):
                feuille(
                    x,
                    y,
                    -150 + 30 * k,
                    5.4,
                    1.5,
                    alea.choice(("#2E8E4E", "#4EAE5E")),
                    "#C2F29E",
                )
            for k in range(12):
                a, d = alea.uniform(0, math.tau), 1.9 * math.sqrt(alea.random())
                corolle(
                    x + d * math.cos(a),
                    y - 3.0 + 0.7 * d * math.sin(a),
                    0.72,
                    5,
                    40 * k,
                    "#FF7E2E" if d > 1.1 else "#FFD23E",
                    "#FFF29E",
                    0.6,
                )

    # 1.5 -- Frise et drapeaux -------------------------------------------------

    def frise():
        """Madras aux couleurs du drapeau."""
        fond, bande = "#BA1C2C", "#173D89"
        remplir(rect(-1, 92.9, 102, 8), fond)
        for k in range(11):
            x = 10 * k
            remplir(rect(x - 2.4, 92.9, 4.8, 8), rgba(bande, 215))
            for d, l, c in (
                (-3.5, 0.5, "#FFD23E"),
                (3.0, 0.5, "#FFD23E"),
                (-0.5, 1.0, "#FFFFFF"),
                (4.6, 0.8, "#FF7E5E"),
            ):
                remplir(rect(x + d, 92.9, l, 8), rgba(c, 215))
        remplir(rect(-1, 95.0, 102, 3.0), rgba(bande, 130))
        for y, h, c in (
            (94.1, 0.4, "#FFD23E"),
            (96.2, 0.6, "#FFFFFF"),
            (98.5, 0.4, "#FFD23E"),
        ):
            remplir(rect(-1, y, 102, h), rgba(c, 190))
        if detail:
            for k in range(200):
                ligne(0.5 * k, 92.9, 0.5 * k, 100, rgba("#2E0E2E", 40), 0.14)
        ligne(-1, 92.9, 101, 92.9, "#FFFFFF", 0.5)

    def sint_maarten(l, h):
        """Armoiries : le palais de justice de Philipsburg."""
        remplir(rect(0, 0, l, h / 2), "#BA0C0C")
        remplir(rect(0, h / 2, l, h / 2), "#173D89")
        remplir(trace((0, 0), (0.444 * l, h / 2), (0, h)), "#FFFFFF")
        x, y = 0.162 * l, 0.5 * h
        ovale(x, y - 0.17 * h, 0.09 * h, 0.05 * h, "#F7D417")
        ecu = trace(
            (x - 0.14 * h, y - 0.14 * h),
            (x + 0.14 * h, y - 0.14 * h),
            (x + 0.13 * h, y + 0.06 * h),
            (x + 0.1 * h, y + 0.11 * h, x, y + 0.13 * h),
            (x - 0.1 * h, y + 0.11 * h, x - 0.13 * h, y + 0.06 * h),
        )
        remplir(ecu, "#8EC2E6")
        trait(ecu, "#DA4A2E", 0.24)
        remplir(rect(x - 0.075 * h, y - 0.03 * h, 0.15 * h, 0.1 * h), "#FFFFFF")
        remplir(
            trace(
                (x - 0.06 * h, y - 0.03 * h),
                (x, y - 0.1 * h),
                (x + 0.06 * h, y - 0.03 * h),
            ),
            "#FFFFFF",
        )
        ligne(x, y + 0.02 * h, x, y + 0.07 * h, "#5E7E9E", 0.14)
        trait(
            trace(
                (x - 0.2 * h, y + 0.0 * h),
                (x - 0.17 * h, y + 0.18 * h, x, y + 0.18 * h),
                (x + 0.17 * h, y + 0.18 * h, x + 0.2 * h, y + 0.0 * h),
                ferme=False,
            ),
            "#F7D417",
            0.4,
        )

    def drapeau():
        """Drapeau de Sint Maarten, puis des Pays-Bas."""
        l, h = 15.6, 10.4
        with cadre_drapeau(l, h):
            sint_maarten(l, h)
        with cadre_drapeau(l, h, 21.2):
            for k, c in enumerate(("#AD1D25", "#FFFFFF", "#21468B")):
                painter.fillRect(QRectF(0, k * h / 3, l, h / 3), QColor(c))

    # 1.6 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        lagon()
        avion(55.0, 32.4, 1.02, -3)
        souffle()
        objets_volants()
        panneau()
        enfant(54.4, 77.4, 0.86)
        baigneuse(67.0, 89.4, 0.9)
        dormeur(35.6, 91.4, 0.9)
        lantanas()
        pelican(86.4, 79.8, 0.8)
        assombrir_bords("#0E3E6E", 60)
        frise()
        drapeau()
    finally:
        painter.restore()
