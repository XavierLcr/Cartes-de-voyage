################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.238 – Tonga                                                              #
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


def draw_tonga_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    De juillet à octobre, les baleines à bosse viennent mettre bas dans les eaux des Tonga :
    l'une d'elles jaillit devant l'île, son baleineau à ses côtés. Sur la côte, les
    souffleurs de Mapu'a 'a Vaea lancent leurs geysers d'écume, et la porte de corail du
    Ha'amonga 'a Maui, dressée vers 1200, laisse passer le soleil. Au premier plan, les
    célèbres « cochons pêcheurs » de Tongatapu fouillent le récif à marée basse. La frise
    est un ngatu, étoffe d'écorce battue et peinte.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (17, 51.4)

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

    def croissant(x, y, r, dx, dy, r2, couleur):
        """Disque de rayon r, échancré par un disque de rayon r2 décalé de (dx, dy)."""
        with repere(x, y, r / 100):  # grande échelle : contours nets
            plein, creux = QPainterPath(), QPainterPath()
            plein.addEllipse(QPointF(0, 0), 100, 100)
            creux.addEllipse(
                QPointF(dx * 100 / r, dy * 100 / r), r2 * 100 / r, r2 * 100 / r
            )
            remplir(plein.subtracted(creux), couleur)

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

    # 1.2 -- Matin du Pacifique ------------------------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 58),
            degrade(0, 0, 0, 54, "#0A3E9E", "#0E7ECC", "#3EC2D8", "#C2F2D2", "#FFE8A6"),
        )
        x, y = SOLEIL
        halo(x, y, 56, 40, "#FFF2B2", 200)
        rayons(x, y, 26, 110, "#FFFFFF", 40)
        halo(x, y, 14, 14, "#FFFBD8", 245)
        ovale(x, y, 2.9, 2.9, radial(x, y, 2.9, "#FFFFFF", "#FFF6BE", "#FFCE4E"))
        alea = random.Random(1845)
        for px, py, l, h in (
            (84, 11, 14, 7.4),
            (92, 33, 11, 5.6),
            (34, 11.6, 8, 4.0),
            (71, 27, 6, 2.8),
        ):
            nuage(px, py, l, h, "#FFFFFF", "#FFF2D2", "#6EB6E2", alea)

    def fregate(x, y, e, a):
        with repere(x, y, e, a):
            remplir(
                trace(
                    (-0.6, 0.2),
                    (-3.4, -2.6, -8.0, -2.2),
                    (-11.4, -1.6, -13.4, 1.4),
                    (-10.6, -0.4, -7.4, -0.2),
                    (-3.6, 0.2, -0.8, 1.6),
                    (-0.2, 4.0, -1.4, 7.4),
                    (0, 5.2),
                    (1.4, 7.4),
                    (0.2, 4.0, 0.8, 1.6),
                    (3.6, 0.2, 7.4, -0.2),
                    (10.6, -0.4, 13.4, 1.4),
                    (11.4, -1.6, 8.0, -2.2),
                    (3.4, -2.6, 0.6, 0.2),
                    (0.5, -1.6, 0, -2.2),
                    (-0.5, -1.6, -0.6, 0.2),
                ),
                "#16285E",
            )
            ligne(0, -2.0, 0, -3.6, "#A2AEC2", 0.3)
            ovale(0, -0.4, 0.5, 0.9, "#E2323E")

    def ocean():
        alea = random.Random(5)
        remplir(
            rect(-1, 53, 102, 42),
            degrade(
                0, 53, 0, 92, "#A2EED2", "#1EA8C2", "#0A66B2", "#0A4E9E", "#2EC2C8"
            ),
        )
        reflets(17, 53.6, 66, ("#FFFFFF", "#FFF2B2", "#FFE08E"), alea, 120, 1.4)
        vagues(55, 90, ("#8EF2EA", "#FFFFFF", "#0A3E8E", "#3EC2D8"), alea, 400)

    def ile():
        """Côte de corail soulevé, boisée, et ses souffleurs."""
        alea = random.Random(9)
        for px, py, r in (
            (76, 51.6, 1.8),
            (80, 51.0, 2.2),
            (84.6, 50.8, 2.4),
            (89.4, 50.6, 2.2),
            (94, 50.4, 2.6),
            (99.6, 50.2, 2.8),
        ):
            feuillu(px, py, 1.8 * r, r, "#0E6E52", "#2E9E5A", "#8ED86E", alea, 0.6)
        remplir(
            trace(
                (68, 58.4),
                (72, 54.4),
                (78, 53.0),
                (86, 52.6),
                (95, 52.2),
                (103, 52.0),
                (103, 58.4),
            ),
            degrade(0, 52, 0, 58, "#E2D2AE", "#9E8E92", "#4E5A7E"),
        )
        for _ in range(nombre(44)):
            x = alea.uniform(72, 102)
            ligne(
                x,
                alea.uniform(53.8, 55.6),
                x + alea.uniform(-0.3, 0.3),
                58,
                rgba(alea.choice(("#3E4A6E", "#FFF2D2")), 120),
                0.24,
            )
        for x, h, e in (
            (74.6, 6, 0.6),
            (78.6, 9, 0.8),
            (83.4, 13, 1.0),
            (88.4, 10, 0.9),
            (93.2, 16, 1.15),
            (98.2, 12, 1.0),
        ):
            souffleur(x, 56.8, h, e, alea)
        ligne(67, 58.5, 103, 58.5, "#FFFFFF", 0.7)

    def souffleur(x, y, h, e, alea):
        halo(x, y - 0.6 * h, 2.6 * e, 0.7 * h, "#FFFFFF", 170)
        remplir(
            trace(
                (x - 0.5 * e, y),
                (x - 0.4 * e, y - 0.6 * h, x - 1.6 * e, y - h),
                (x - 0.4 * e, y - 0.9 * h),
                (x + 0.1 * e, y - 1.1 * h),
                (x + 0.6 * e, y - 0.9 * h),
                (x + 1.8 * e, y - 0.96 * h),
                (x + 0.5 * e, y - 0.6 * h, x + 0.6 * e, y),
            ),
            degrade(0, y - h, 0, y, "#FFFFFF", "#EAFBFF", "#A2E2EE"),
        )
        for d in (-1.0, 0, 1.0):
            ovale(x + d * e, y + 0.1, 1.2 * e, 0.55 * e, "#FFFFFF")
        for _ in range(nombre(18)):
            t = alea.random()
            ovale(
                x + alea.gauss(0, 0.7 + 1.1 * t) * e,
                y - h * (0.4 + 0.72 * t),
                0.2,
                0.24,
                "#FFFFFF",
            )

    def haamonga(x, y, e):
        """Trilithe de corail : deux montants de plus de 5 m et leur linteau encastré."""
        alea = random.Random(1200)
        clair, gris, ombre = "#FFEBC2", "#A89E98", "#54587A"
        with repere(x, y, e):
            halo(1, 0.5, 17, 1.8, "#0E4E4A", 170)
            for contour, c in (
                (
                    trace(
                        (-10.6, 0.4),
                        (-10.2, -9),
                        (-10.0, -16.4),
                        (-4.6, -16.2),
                        (-4.4, -8),
                        (-4.0, 0.4),
                    ),
                    degrade(-10.6, 0, -4, 0, gris, "#8E8890", clair),
                ),
                (
                    trace(
                        (4.0, 0.4),
                        (4.4, -8),
                        (4.6, -16.2),
                        (10.2, -16.4),
                        (10.4, -9),
                        (10.8, 0.4),
                    ),
                    degrade(4, 0, 10.8, 0, clair, gris, ombre),
                ),
                (
                    trace(
                        (-7.4, -17.8),
                        (0, -18.4),
                        (7.6, -17.8),
                        (7.4, -13.0),
                        (0, -12.8),
                        (-7.2, -13.0),
                    ),
                    degrade(0, -18, 0, -12.8, "#FFF2D2", gris, "#6E6E86"),
                ),
            ):
                remplir(contour, c)
                with decoupe(contour):
                    r = contour.boundingRect()
                    for _ in range(nombre(60)):  # corail rongé
                        px, py = alea.uniform(r.left(), r.right()), alea.uniform(
                            r.top(), r.bottom()
                        )
                        ovale(
                            px,
                            py,
                            alea.uniform(0.14, 0.44),
                            alea.uniform(0.12, 0.36),
                            rgba(alea.choice((ombre, "#FFF6DE", "#7E9E7E")), 130),
                        )
                trait(contour, rgba("#3E4468", 130), 0.2)
            for px in (-9.6, -6.4, 6.0, 9.6, 2.4):
                for k in range(4):
                    courbe(
                        px,
                        0.6,
                        px + 0.4 * (k - 1.5),
                        -0.8,
                        px + 0.9 * (k - 1.5),
                        -1.8,
                        "#3E9E56",
                        0.3,
                    )

    def rivage():
        alea = random.Random(12)
        remplir(
            trace(
                (-2, 76),
                (-2, 57.6),
                (10, 56.2, 22, 57.6),
                (28.4, 58.6, 31.6, 61.2),
                (27, 65.2, 18, 67.2),
                (7, 69.4, -2, 76),
            ),
            degrade(0, 56, 0, 72, "#D2EE86", "#7ECC5E", "#3E9E56", "#1E7E56"),
        )
        remplir(
            trace(
                (-2, 80),
                (-2, 70.6),
                (8, 67.4, 18, 66.0),
                (28, 64.2, 31.6, 61.0),
                (33.4, 63.4, 26.4, 67.2),
                (12, 71.8, -2, 80),
            ),
            degrade(0, 62, 0, 78, "#FFF6DC", "#FFE2AC", "#E8C28E"),
        )
        herbes(
            110, (-1, 58, 28, 65.4), 1.6, ("#2E8E52", "#B2E26E", "#5EB65A"), alea, 0.2
        )

    def kalia(x, y, e):
        """Kalia, grande pirogue double à voile en pince de crabe."""
        with repere(x, y, e):
            for k in range(5):
                ligne(
                    -7 + 0.8 * k,
                    1.0 + 0.8 * k,
                    8 - 0.8 * k,
                    1.0 + 0.8 * k,
                    rgba("#FFF2CE", 130 - 22 * k),
                    0.4,
                )
            ligne(-0.6, -1.4, 1.6, -15.4, "#6E4232", 0.5)
            voile = trace(
                (-6.8, -1.9),
                (-4.0, -11, 5.4, -19.4),
                (4.0, -13, 8.6, -7.0),
                (2.0, -4.0, -6.8, -1.9),
            )
            remplir(voile, degrade(-6, 0, 8, 0, "#FFF2D2", "#F2CE94", "#D89A5E"))
            with decoupe(voile):
                for k in range(6):
                    courbe(
                        -6.8,
                        -1.9,
                        -1 + 1.2 * k,
                        -8 + 0.4 * k,
                        4.4 + 0.8 * k,
                        -18 + 2.2 * k,
                        rgba("#A8683E", 130),
                        0.2,
                    )
                remplir(etoile(1.6, -9.6, 1.6, 0.45, 4), "#A82E32")
            trait(
                trace((-6.8, -1.9), (-4.0, -11, 5.4, -19.4), ferme=False),
                "#6E4232",
                0.44,
            )
            trait(
                trace((-6.8, -1.9), (2.0, -4.0, 8.6, -7.0), ferme=False),
                "#6E4232",
                0.44,
            )
            for dy, c1, c2 in ((-0.7, "#8E5A3E", "#5E3632"), (0, "#C27E4A", "#7E4636")):
                remplir(
                    trace(
                        (-9.4, -2.2 + dy),
                        (-6, -0.6 + dy, 0, -0.6 + dy),
                        (6, -0.6 + dy, 9.6, -2.4 + dy),
                        (7.6, 0.8 + dy, 5, 0.9 + dy),
                        (-5, 0.9 + dy),
                        (-8.0, 0.6 + dy, -9.4, -2.2 + dy),
                    ),
                    degrade(0, -2, 0, 1, c1, c2),
                )
            remplir(rect(-3.6, -2.4, 6.2, 0.9), "#A8683E")
            remplir(
                trace((-2.0, -2.4), (-1.4, -4.4), (0.4, -4.4), (1.0, -2.4)), "#D8A86A"
            )

    # 1.3 -- Baleines à bosse --------------------------------------------------

    def nageoire(axe, larg, dessus, dessous, bosses):
        """Longue pectorale au bord d'attaque bosselé."""
        axe = lisser(axe, 9)
        remplir(ruban(axe, larg), dessous)
        remplir(ruban(axe, larg, -1, 0.1), dessus)
        n = len(axe)
        for k in range(bosses):
            i = 5 + int((n - 8) * k / bosses)
            x, y = axe[i]
            xa, ya = axe[i - 1]
            d = math.hypot(x - xa, y - ya) or 1
            w = larg[min(len(larg) - 1, int(i / n * len(larg)))]
            ovale(
                x + (y - ya) / d * 0.88 * w,
                y - (x - xa) / d * 0.88 * w,
                0.62,
                0.62,
                dessus,
            )

    def baleine(x, y, e, alea, sens=1):
        nuit, bleu, clair, blanc = "#14204E", "#2E4E8E", "#6E9ACC", "#F2FAFF"
        with repere(x, y, e, 0, sens):
            # Pectorale lointaine, tendue vers la droite
            nageoire(
                [(6.6, -27.0), (14.0, -34.0), (22.0, -38.0), (31.0, -44.4)],
                (3.4, 3.2, 2.6, 0.5),
                "#3E5E9E",
                "#C2D8F2",
                7,
            )
            dos = trace(
                (17.0, 1.2),
                (16.6, -8.0),
                (18.0, -10.0, 17.6, -12.4),
                (15.6, -11.6, 14.6, -13.4),
                (12.0, -22, 5.6, -32.0),
                (-1.0, -41, -7.0, -46.6),
                (-11.0, -50.6, -14.6, -50.0),
                (-17.4, -49.6, -17.8, -47.4),
                (-20.8, -42.6, -20.0, -35.0),
                (-18.6, -23.0, -11.6, -10.4),
                (-8.4, -4, -8.0, 1.2),
            )
            remplir(dos, degrade(-16, -30, 12, -18, clair, bleu, nuit, nuit))
            with decoupe(dos):
                # Ventre plissé
                gorge = trace(
                    (-17.8, -47.8),
                    (-12.4, -43.0, -8.2, -35.4),
                    (-6.0, -30, -2.4, -22.0),
                    (2.0, -12, 3.0, 6),
                    (-14, 6),
                    (-26, -30),
                    (-22, -46),
                )
                remplir(
                    gorge, degrade(-20, -30, 0, -20, blanc, blanc, "#D2E6FA", "#8EB2E2")
                )
                with decoupe(gorge):
                    for k in range(15):
                        t = k / 14
                        trait(
                            trace(
                                (-18.4 + 4.6 * t, -48 + 4.6 * t),
                                (-23.0 + 15.6 * t, -35 + 2 * t, -14.0 + 13.4 * t, -14),
                                (-10.0 + 11.4 * t, -5, -9.6 + 11.4 * t, 6),
                                ferme=False,
                            ),
                            rgba("#3E62A2", 190),
                            0.34,
                        )
                        trait(
                            trace(
                                (-18.1 + 4.6 * t, -48 + 4.6 * t),
                                (-22.6 + 15.6 * t, -35 + 2 * t, -13.6 + 13.4 * t, -14),
                                (-9.6 + 11.4 * t, -5, -9.2 + 11.4 * t, 6),
                                ferme=False,
                            ),
                            rgba("#FFFFFF", 210),
                            0.24,
                        )
                halo(1.4, -36, 3.4, 12, "#8EC2EE", 130)
                halo(12, -18, 3, 11, "#4E7EBE", 170)
                for _ in range(nombre(70)):  # cicatrices et balanes
                    px, py = alea.uniform(-10, 17), alea.uniform(-46, 2)
                    ovale(
                        px,
                        py,
                        alea.uniform(0.1, 0.3),
                        alea.uniform(0.1, 0.26),
                        rgba("#DCEEFF", 130),
                    )
                for k in range(7):  # eau ruisselante
                    px = 15.4 - 2.4 * k
                    courbe(
                        px - 4,
                        -24 - 2.4 * k,
                        px,
                        -16 - 1.4 * k,
                        px + 0.6,
                        2,
                        rgba("#C2EEFF", 90),
                        0.4,
                    )
            # Gueule, tubercules, œil
            trait(
                trace(
                    (-16.6, -49.2),
                    (-10.4, -44.0, -6.6, -37.0),
                    (-5.6, -34.6, -3.6, -34.2),
                    ferme=False,
                ),
                "#0E163E",
                0.6,
            )
            for px, py in (
                (-13.4, -48.8),
                (-11.0, -47.4),
                (-8.6, -45.2),
                (-6.4, -42.8),
                (-10.0, -44.6),
                (-7.6, -41.6),
                (-12.6, -46.6),
            ):
                ovale(px, py, 0.62, 0.56, nuit)
                ovale(px - 0.16, py - 0.18, 0.3, 0.26, "#7EA2D8")
            for px, py in ((-18.6, -45.6), (-19.8, -42.6), (-18.0, -47.4)):
                ovale(px, py, 0.6, 0.56, "#C2D8F2")
            ovale(-3.0, -32.4, 1.0, 0.84, "#0A1030")
            ovale(-3.0, -32.4, 0.66, 0.6, "#1A1218")
            ovale(-3.24, -32.66, 0.24, 0.24, "#FFFFFF")
            courbe(-4.4, -32.8, -3.2, -34.0, -1.8, -33.0, "#7EA2D8", 0.3)
            # Pectorale proche, déployée vers la gauche
            ovale(
                -12.4,
                -25.3,
                3.55,
                3.55,
                degrade(0, -28.6, 0, -21.8, "#7E9ECE", "#7E9ECE", "#F6FBFF", "#F6FBFF"),
            )
            nageoire(
                [(-12.0, -25.4), (-20.0, -23.0), (-29.0, -25.0), (-38.4, -31.6)],
                (3.6, 3.7, 3.0, 0.5),
                "#F6FBFF",
                "#7E9ECE",
                8,
            )

    def gerbe(x, y, e, graine):
        """Couronne d'écume et gouttes projetées."""
        alea = random.Random(graine)
        with repere(x, y, e):
            halo(3, -2, 30, 11, "#FFFFFF", 190)
            for k in range(26):
                t = -1 + 2 * k / 25
                h = (5 + 9 * abs(t) ** 0.8) * alea.uniform(0.6, 1.25)
                bx = 4 + 15 * t
                px, py = bx + 9 * t * alea.uniform(0.7, 1.2), -h
                remplir(
                    trace(
                        (bx - 1.8, 1),
                        (bx + 0.4 * (px - bx) - 0.9, 0.55 * py, px, py),
                        (bx + 0.4 * (px - bx) + 1.5, 0.5 * py, bx + 1.8, 1),
                    ),
                    rgba(alea.choice(("#FFFFFF", "#E2F8FF", "#A8E8F2")), 225),
                )
            for _ in range(nombre(90)):
                t = alea.uniform(-1, 1)
                ovale(
                    4 + 27 * t,
                    -alea.uniform(1, 20) * (0.4 + 0.7 * abs(t)),
                    alea.uniform(0.14, 0.5),
                    alea.uniform(0.14, 0.54),
                    rgba("#FFFFFF", 235),
                )
            for k in range(14):
                px = -14 + 2.7 * k
                ovale(
                    px,
                    1.0 + 0.7 * math.sin(2.1 * k),
                    alea.uniform(2.0, 3.4),
                    alea.uniform(0.9, 1.5),
                    "#FFFFFF",
                )
            for k in range(12):
                px = -16 + 3.2 * k
                ovale(
                    px,
                    2.4 + 0.5 * math.sin(1.7 * k),
                    alea.uniform(1.6, 2.8),
                    0.6,
                    rgba("#C2F2F6", 220),
                )
            for k in range(3):
                trait(
                    trace(
                        (-20 - 5 * k, 1.4 + k),
                        (4, 7.4 + 2.2 * k, 27 + 5 * k, 1.2 + k),
                        ferme=False,
                    ),
                    rgba("#FFFFFF", 170 - 45 * k),
                    0.5,
                )

    # 1.4 -- Récif et cochons pêcheurs -----------------------------------------

    def recif():
        alea = random.Random(31)
        platier = trace(
            (-2, 101),
            (-2, 80.4),
            (12, 77.4, 28, 80.0),
            (46, 83.0, 62, 85.4),
            (82, 88.0, 103, 86.0),
            (103, 101),
        )
        remplir(
            platier, degrade(0, 78, 0, 95, "#6EEADC", "#5ED8CC", "#FFE8B8", "#F2CE94")
        )
        with decoupe(platier):
            for _ in range(nombre(70)):
                x, y = alea.uniform(-2, 100), alea.uniform(80, 95)
                l = alea.uniform(1.4, 5)
                courbe(x, y, x + 0.5 * l, y - 0.7, x + l, y, rgba("#FFFFFF", 130), 0.22)
            for x, y, r, c in (
                (58, 91.4, 2.6, "#FF7E8E"),
                (64, 90.6, 1.9, "#FFB24E"),
                (93, 91.0, 2.8, "#C27EE2"),
                (88, 92.4, 1.9, "#FF7E8E"),
                (2.6, 90.6, 2.4, "#FFB24E"),
            ):  # coraux
                for k in range(7):
                    a = math.radians(-160 + 23 * k)
                    courbe(
                        x,
                        y + 0.4 * r,
                        x + 0.5 * r * math.cos(a),
                        y + 0.4 * r * math.sin(a),
                        x + r * math.cos(a),
                        y + 1.1 * r * math.sin(a),
                        c,
                        0.24 * r,
                    )
                    ovale(
                        x + r * math.cos(a),
                        y + 1.1 * r * math.sin(a),
                        0.2 * r,
                        0.2 * r,
                        mix(c, "#FFFFFF", 0.4),
                    )
        trait(
            trace(
                (-2, 80.4),
                (12, 77.4, 28, 80.0),
                (46, 83.0, 62, 85.4),
                (82, 88.0, 103, 86.0),
                ferme=False,
            ),
            rgba("#FFFFFF", 230),
            0.6,
        )

    def cochon(x, y, e, robe, sens=1, taches=True, graine=1):
        """Cochon fouillant le récif, les pattes dans l'eau."""
        clair, ombre = mix(robe, "#FFE8D2", 0.45), mix(robe, "#3E1A32", 0.45)
        alea = random.Random(graine)
        with repere(x, y, e, 0, sens):
            halo(1, 0.4, 14, 1.4, "#1E7E8E", 170)
            for px in (-7.2, 5.6):
                remplir(
                    trace(
                        (px - 1.2, -6), (px + 1.5, -6), (px + 1.0, 0.2), (px - 0.8, 0.2)
                    ),
                    ombre,
                )
            queue = lisser(
                [
                    (-10.4, -11.4),
                    (-12.2, -12.6),
                    (-12.6, -10.8),
                    (-11.6, -10.6),
                    (-12.0, -12.4),
                ],
                6,
            )
            trait(trace(*queue, ferme=False), ombre, 0.6)
            corps = trace(
                (-10.8, -10.6),
                (-10.0, -15.0, -3, -15.2),
                (3.0, -15.6, 7.0, -13.8),
                (9.0, -14.2, 11.0, -12.0),
                (12.6, -9.6, 15.4, -7.4),
                (17.2, -6.6, 16.8, -4.6),
                (16.2, -3.2, 14.2, -3.6),
                (11.8, -3.4, 9.6, -4.6),
                (8.0, -3.4, 5.4, -3.4),
                (0, -1.8, -6.4, -3.6),
                (-11.8, -5.0, -10.8, -10.6),
            )
            remplir(corps, degrade(-2, -16, 2, -2, clair, robe, robe, ombre))
            with decoupe(corps):
                if taches:
                    for px, py, rx, ry in (
                        (-6, -12, 3.4, 2.6),
                        (2.0, -8, 2.6, 3.0),
                        (-8.6, -5.6, 2.2, 2.0),
                        (7.0, -13, 1.9, 1.6),
                    ):
                        ovale(px, py, rx, ry, rgba("#3A2232", 225))
                halo(-1, -14.6, 9, 2.0, "#FFF2E2", 150)
                for _ in range(nombre(90)):  # soies
                    px, py = alea.uniform(-11, 13), alea.uniform(-15, -3)
                    ligne(
                        px,
                        py,
                        px - 0.6,
                        py + 0.6,
                        rgba(alea.choice((clair, ombre)), 130),
                        0.14,
                    )
            remplir(
                trace(
                    (15.0, -7.6),
                    (17.4, -7.2, 17.4, -5.2),
                    (17.0, -3.2, 15.4, -3.6),
                    (14.6, -5.4, 15.0, -7.6),
                ),
                mix(robe, "#FFA2A2", 0.55),
            )
            ovale(16.4, -6.0, 0.24, 0.4, "#5E2A3E")
            ovale(16.3, -4.7, 0.24, 0.36, "#5E2A3E")
            courbe(14.6, -3.7, 12.8, -4.0, 11.6, -5.2, ombre, 0.3)
            ovale(11.6, -9.4, 0.5, 0.5, "#1E1020")
            ovale(11.75, -9.6, 0.17, 0.17, "#FFFFFF")
            remplir(
                trace(
                    (7.6, -13.6), (10.4, -14.8, 12.0, -10.2), (9.4, -8.8, 7.0, -10.8)
                ),
                degrade(7, -14, 12, -9, clair, ombre),
            )
            remplir(
                trace(
                    (8.4, -12.6), (10.2, -13.2, 11.2, -10.4), (9.4, -9.8, 8.0, -11.0)
                ),
                rgba("#FFA2A2", 150),
            )
            for px in (-9.4, 7.8):
                remplir(
                    trace(
                        (px - 1.9, -7.4),
                        (px - 1.7, -4.0, px - 0.9, -2.2),
                        (px - 0.8, 0.4),
                        (px + 1.1, 0.4),
                        (px + 1.2, -2.2),
                        (px + 1.9, -4.4, px + 2.1, -7.4),
                    ),
                    degrade(
                        0,
                        -7.2,
                        0,
                        0.4,
                        rgba(robe, 0),
                        robe,
                        mix(robe, ombre, 0.5),
                        ombre,
                    ),
                )
                for d in (-0.3, 0.6):
                    ligne(px + d, -0.5, px + d, 0.3, "#3A2232", 0.24)
            for px in (-9.2, -7.0, 5.8, 8.0):  # ronds dans l'eau
                trait(
                    trace((px - 2.0, 0.2), (px, 1.2, px + 2.2, 0.2), ferme=False),
                    rgba("#FFFFFF", 230),
                    0.3,
                )
            for k in range(5):
                ovale(
                    16.2 + 0.7 * k,
                    -1.4 - 0.9 * (k % 3),
                    0.24,
                    0.28,
                    rgba("#FFFFFF", 240),
                )

    def crabe(x, y, e):
        with repere(x, y, e):
            for s in (-1, 1):
                for k in range(3):
                    courbe(
                        1.0 * s,
                        -0.4,
                        (2.0 + 0.4 * k) * s,
                        -1.4 + 0.5 * k,
                        (2.6 + 0.3 * k) * s,
                        0.4 + 0.3 * k,
                        "#C2322E",
                        0.3,
                    )
                courbe(1.0 * s, -1.0, 2.4 * s, -1.6, 2.2 * s, -2.8, "#E2463E", 0.44)
                croissant(2.2 * s, -3.2, 0.9, 0, -0.7, 0.6, "#FF6A4E")
                ligne(0.5 * s, -1.4, 0.6 * s, -2.2, "#C2322E", 0.2)
                ovale(0.6 * s, -2.3, 0.24, 0.24, "#1E1020")
            ovale(0, -0.5, 1.6, 1.05, degrade(0, -1.6, 0, 0.6, "#FF8E5E", "#D83A32"))

    def palmes():
        """Cocotiers de la rive."""
        tons = ("#0E6E4E", "#2E9E52", "#5EC25E")
        palmier(3.0, 66, 6.4, 36, 1.5, 3, tons)
        palmier(28.8, 62.6, 27.4, 44.8, 0.86, 5, tons)

    def frise():
        """Ngatu : rayons, triangles et étoiles au noir et au brun."""
        ecru, brun, noir = "#FFF0D0", "#A8502E", "#2A1618"
        painter.fillRect(QRectF(0, 92.6, 100, 7.4), QColor(ecru))
        for y, h, c in ((92.6, 0.5, noir), (99.3, 0.7, noir)):
            painter.fillRect(QRectF(0, y, 100, h), QColor(c))
        for k in range(50 if detail else 25):
            pas = 2.0 if detail else 4.0
            remplir(
                trace((pas * k, 93.1), (pas * (k + 0.5), 94.1), (pas * (k + 1), 93.1)),
                brun,
            )
            remplir(
                trace((pas * k, 99.4), (pas * (k + 0.5), 98.5), (pas * (k + 1), 99.4)),
                brun,
            )
        for k in range(10):
            x = 10 * k
            if k % 2:
                painter.fillRect(QRectF(x, 94.3, 10, 4.0), QColor(noir))
                for s in (-1, 1):
                    remplir(
                        trace(
                            (x + 5, 96.3),
                            (x + 5 + 4.6 * s, 94.5),
                            (x + 5 + 4.6 * s, 98.1),
                        ),
                        ecru,
                    )
                    for j in range(3):
                        ligne(
                            x + 5 + (1.6 + j) * s,
                            96.3 - 0.5 - 0.4 * j,
                            x + 5 + (1.6 + j) * s,
                            96.3 + 0.5 + 0.4 * j,
                            brun,
                            0.32,
                        )
                for s in (-1, 1):
                    remplir(
                        trace(
                            (x + 5, 96.3),
                            (x + 3.0, 96.3 + 1.9 * s),
                            (x + 7.0, 96.3 + 1.9 * s),
                        ),
                        brun,
                    )
            else:
                corolle(x + 5, 96.3, 1.9, 8, 11, noir, brun, 0.3, 0.8)
                ovale(x + 5, 96.3, 0.5, 0.5, ecru)
                for s in (-1, 1):
                    for j in range(4):
                        ligne(
                            x + 5 + (2.6 + 0.6 * j) * s,
                            94.5,
                            x + 5 + (2.6 + 0.6 * j) * s,
                            98.1,
                            (noir, brun)[j % 2],
                            0.26,
                        )

    def drapeau():
        l, h = 23.4, 11.7
        with cadre_drapeau(l, h):
            painter.fillRect(QRectF(0, 0, l, h), QColor("#C10000"))
            painter.fillRect(QRectF(0, 0, 0.418 * l, 0.5 * h), QColor("#FFFFFF"))
            cx, cy, a, b = 0.2085 * l, 0.25 * h, 0.187 * l, 0.0625 * l
            painter.fillRect(QRectF(cx - a / 2, cy - b / 2, a, b), QColor("#C10000"))
            painter.fillRect(QRectF(cx - b / 2, cy - a / 2, b, a), QColor("#C10000"))

    # 1.5 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        fregate(62, 14, 0.52, -10)
        fregate(35, 27, 0.36, 8)
        ocean()
        ile()
        rivage()
        palmes()
        kalia(39.6, 69.2, 0.56)
        haamonga(17.0, 61.0, 0.92)
        baleine(90.0, 75.4, 0.36, random.Random(2))
        gerbe(90.0, 75.4, 0.4, 6)
        baleine(63.6, 76.0, 1.02, random.Random(1))
        gerbe(63.6, 76.6, 1.0, 5)
        recif()
        cochon(20.4, 90.2, 1.02, "#E29A72", 1, True, 1)
        cochon(51.4, 91.6, 0.54, "#C2703E", -1, False, 2)
        crabe(39.8, 91.6, 0.66)
        cochon(73.0, 91.8, 0.5, "#4E3A46", 1, False, 3)
        assombrir_bords("#0A1E5E", 80)
        frise()
        drapeau()
    finally:
        painter.restore()
