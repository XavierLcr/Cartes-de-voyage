################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.254 – Vatican                                                            #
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


def draw_vatican_city_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    Habemus papam : la fumée blanche s'élève de la cheminée de la chapelle Sixtine, sous
    l'œil des goélands qui, en 2013 comme en 2025, ont volé la vedette au conclave, avec
    même un poussin en 2025. Un garde suisse en tenue de gala veille, hallebarde en main,
    devant la place Saint-Pierre où la foule attend, entre l'obélisque et la colonnade du
    Bernin. La frise évoque les pavements de marbre des Cosmates.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (42.0, 20.6)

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

    def frondaison(boules, tons, alea, finesse=1.0):
        """Couronne d'arbre : masses bosselées, puis feuilles tournées vers le jour."""
        masses = []
        for x, y, r in boules:
            lobes = [(x, y, r * 0.8)]
            for i in range(5):
                a = i * 1.257 + alea.uniform(-0.4, 0.4)
                lobes.append(
                    (
                        x + r * 0.56 * math.cos(a),
                        y + r * 0.46 * math.sin(a),
                        r * alea.uniform(0.44, 0.62),
                    )
                )
            for lx, ly, lr in lobes:
                ovale(lx, ly, lr, lr * 0.9, tons[0])
            masses.append((x, y, r, lobes))
        for x, y, r, lobes in masses:
            ux, uy = vers_soleil(x, y)
            lots = [QPainterPath() for _ in tons]
            for _ in range(nombre(r * r * 13 / finesse)):
                lx, ly, lr = alea.choice(lobes)
                a, d = alea.uniform(0, 2 * math.pi), math.sqrt(alea.random()) * 1.12
                px, py = lx + d * lr * math.cos(a), ly + d * lr * math.sin(a) * 0.9
                dx, dy = (px - x) / r, (py - y) / r
                v = (
                    0.47
                    + 0.44 * (dx * ux * 0.8 - dy * 0.75)
                    + alea.uniform(-0.15, 0.15)
                )
                lot = lots[max(0, min(len(tons) - 1, int(v * len(tons))))]
                b, l = (
                    math.atan2(dy, dx) + alea.uniform(-0.9, 0.9),
                    alea.uniform(0.25, 0.55) * finesse,
                )
                lot.moveTo(px, py)
                lot.lineTo(px + l * math.cos(b), py + l * math.sin(b) * 0.8 + 0.12)
            for lot, ton in zip(lots, tons):
                trait(lot, ton, 0.36 * finesse)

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

    # 1.2 -- Ciel du soir et fumée blanche -------------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 66),
            degrade(
                0,
                0,
                0,
                58,
                "#2E56B2",
                "#6E8EDE",
                "#C2A8DC",
                "#FFB8A2",
                "#FFD892",
                "#FFF0C2",
            ),
        )
        halo(*SOLEIL, 46, 34, "#FFE9A2", 235)
        rayons(*SOLEIL, 32, 125, "#FFF9DC", 60)
        ovale(*SOLEIL, 4.4, 4.4, "#FFFDEA")
        alea = random.Random(254)
        for x, y, l, h in (
            (28.0, 9.0, 8.0, 1.8),
            (6.0, 30.0, 8.0, 2.0),
            (69.0, 30.0, 6.0, 1.2),
        ):
            nuage(x, y, l, h, "#FFF2DE", "#FFC2AE", "#B28ECE", alea, 24)
        volee(
            ((47.0, 11.0, 0.6), (49.8, 8.6, 0.5), (45.0, 7.8, 0.45), (66.4, 18.4, 0.5)),
            "#4E4A8E",
        )

    def pins():
        alea = random.Random(12)
        for x in range(-2, 104, 5):
            feuillu(
                x,
                55.6,
                4.2,
                alea.uniform(2.4, 4.0),
                "#3E5A5E",
                "#5E8662",
                "#C2B86E",
                alea,
                0.7,
            )
        for x, y in (
            (25.4, 45.6),
            (80.6, 45.0),
            (87.4, 47.4),
        ):  # pins parasols des jardins
            branche(
                [(x, 56), (x + 0.4, 51), (x, y)],
                (0.5, 0.4, 0.3),
                "#5E3E42",
                "#A2705E",
                "#E2A882",
            )
            frondaison(
                ((x - 2.6, y, 1.9), (x + 0.2, y - 0.8, 2.3), (x + 2.8, y, 1.9)),
                ("#2E5A52", "#4E8652", "#8EB85E", "#E2DC86"),
                alea,
                0.6,
            )

    def fumee():
        """Fumée blanche aux bords fondus, élargie et couchée par la brise."""
        alea = random.Random(2025)
        axe = lisser(
            [
                (87.0, 49.6),
                (87.4, 45.0),
                (85.2, 38.4),
                (88.6, 30.4),
                (84.8, 21.4),
                (89.6, 11.6),
                (84.4, 1.0),
                (90.0, -6.0),
            ],
            10,
        )
        bouffee = []
        for i, (x, y) in enumerate(axe):
            t = i / len(axe)
            r = 1.0 + 8.2 * t**0.85
            for _ in range(3 if detail else 1):
                bouffee.append(
                    (
                        x + alea.uniform(-0.62, 0.62) * r,
                        y + alea.uniform(-0.3, 0.3) * r,
                        r * alea.uniform(0.62, 1.05),
                    )
                )
        for dx, dy, k, couleur, alpha in (
            (0.34, 0.26, 1.08, "#9E8EC8", 150),
            (0.0, 0.0, 1.0, "#F6EEF6", 205),
            (-0.3, -0.22, 0.62, "#FFFFFF", 225),
        ):
            for x, y, r in bouffee[:: 1 if k > 0.9 else 2]:
                halo(x + dx * r, y + dy * r, k * r, 0.86 * k * r, couleur, alpha)
        for x, y, r in bouffee[3::5]:  # creux et bosses des volutes
            halo(x + 0.3 * r, y + 0.34 * r, 0.62 * r, 0.42 * r, "#A898CE", 120)
            halo(x - 0.16 * r, y - 0.06 * r, 0.62 * r, 0.46 * r, "#FFFFFF", 235)

    # 1.3 -- Basilique Saint-Pierre --------------------------------------------

    def baie(x, y, l, h, fond, cintre=True):
        if cintre:
            remplir(
                trace(
                    (x - l / 2, y),
                    (x - l / 2, y - 0.66 * h),
                    (x - l / 2, y - h, x, y - h),
                    (x + l / 2, y - h, x + l / 2, y - 0.66 * h),
                    (x + l / 2, y),
                ),
                fond,
            )
        else:
            remplir(rect(x - l / 2, y - h, l, h), fond)

    def colonne(x, pied, haut, w, tons):
        """Base, fût et chapiteau, jusqu'à l'entablement."""
        remplir(
            rect(x - w, haut, 2 * w, pied - haut), degrade(x - w, 0, x + w, 0, *tons)
        )
        remplir(rect(x - 1.35 * w, pied - 0.9 * w, 2.7 * w, 0.9 * w), tons[1])
        remplir(
            trace(
                (x - 1.5 * w, haut),
                (x + 1.5 * w, haut),
                (x + 0.95 * w, haut + 1.7 * w),
                (x - 0.95 * w, haut + 1.7 * w),
            ),
            tons[0],
        )
        ligne(
            x - 1.1 * w, haut + 1.0 * w, x + 1.1 * w, haut + 1.0 * w, tons[2], 0.22 * w
        )

    def statue(x, y, e, clair, ombre):
        remplir(
            trace(
                (x - 0.42 * e, y),
                (x - 0.5 * e, y - 1.5 * e, x - 0.2 * e, y - 2.0 * e),
                (x + 0.2 * e, y - 2.0 * e),
                (x + 0.55 * e, y - 1.4 * e, x + 0.42 * e, y),
            ),
            degrade(x - 0.5 * e, 0, x + 0.5 * e, 0, clair, ombre),
        )
        ovale(x, y - 2.3 * e, 0.24 * e, 0.3 * e, clair)
        ligne(x + 0.2 * e, y - 1.7 * e, x + 0.62 * e, y - 2.2 * e, clair, 0.2 * e)

    def coupole(x, y, r, e, tons, plomb):
        """Tambour à colonnes jumelées, dôme à nervures, lanternon et croix."""
        clair, moyen, ombre = tons
        remplir(
            rect(x - r * 1.02, y - 8.2 * e, r * 2.04, 8.4 * e),
            degrade(x - r, 0, x + r, 0, clair, moyen, ombre),
        )
        for k in range(7):
            a = -1 + k / 3
            px = x + r * 0.94 * math.sin(a * 1.35)
            w = 0.62 * e * math.cos(a * 1.2)
            if k < 6:
                b = a + 1 / 6
                bx = x + r * 0.94 * math.sin(b * 1.35)
                baie(bx, y - 1.0 * e, 1.7 * e * math.cos(b * 1.2), 5.0 * e, "#5E4E7E")
            for d in (-0.6, 0.6):
                colonne(
                    px + d * w * 1.5,
                    y - 0.4 * e,
                    y - 7.2 * e,
                    0.46 * w,
                    (clair, moyen, ombre),
                )
        remplir(
            rect(x - r * 1.1, y - 8.6 * e, r * 2.2, 1.5 * e),
            degrade(x - r, 0, x + r, 0, clair, moyen, ombre),
        )
        remplir(
            rect(x - r * 1.02, y - 10.0 * e, r * 2.04, 1.5 * e),
            degrade(x - r, 0, x + r, 0, moyen, ombre),
        )
        base, haut = y - 9.8 * e, y - 9.8 * e - 1.28 * r
        dome = trace(
            (x - r, base),
            (
                x - 1.0 * r,
                base - 0.72 * r,
                x - 0.62 * r,
                haut + 0.14 * r,
                x - 0.17 * r,
                haut,
            ),
            (x + 0.17 * r, haut),
            (x + 0.62 * r, haut + 0.14 * r, x + 1.0 * r, base - 0.72 * r, x + r, base),
        )
        remplir(dome, degrade(x - r, 0, x + r, 0, *plomb))
        with decoupe(dome):
            for k in range(-4, 5):
                a = math.sin(k * 0.36) * 1.03
                trait(
                    trace(
                        (x + a * r, base),
                        (
                            x + a * 1.0 * r,
                            base - 0.72 * r,
                            x + a * 0.62 * r,
                            haut + 0.14 * r,
                            x + a * 0.17 * r,
                            haut,
                        ),
                        ferme=False,
                    ),
                    rgba("#FFF2DC", 200),
                    0.05 * r,
                )
            for rang, h in enumerate((0.26, 0.56, 0.82)):
                for k in range(-4, 4):
                    a = (
                        math.sin((k + 0.5) * 0.36)
                        * 1.03
                        * (1.0 - 0.32 * h * h - 0.08 * rang)
                    )
                    ovale(
                        x + a * r,
                        base - h * r,
                        (0.055 - 0.012 * rang) * r,
                        (0.07 - 0.012 * rang) * r,
                        "#4E4A7E",
                    )
        remplir(rect(x - 0.24 * r, haut - 0.12 * r, 0.48 * r, 0.14 * r), clair)
        remplir(
            rect(x - 0.15 * r, haut - 0.5 * r, 0.3 * r, 0.4 * r),
            degrade(x - 0.15 * r, 0, x + 0.15 * r, 0, clair, ombre),
        )
        for d in (-0.075, 0.075):
            baie(x + d * r, haut - 0.12 * r, 0.075 * r, 0.32 * r, "#5E4E7E")
        remplir(
            trace(
                (x - 0.2 * r, haut - 0.5 * r),
                (x, haut - 0.86 * r),
                (x + 0.2 * r, haut - 0.5 * r),
            ),
            degrade(x - 0.2 * r, 0, x + 0.2 * r, 0, *plomb),
        )
        ovale(x, haut - 0.9 * r, 0.075 * r, 0.075 * r, "#FFD25E")
        ligne(x, haut - 0.92 * r, x, haut - 1.22 * r, "#FFD25E", 0.035 * r)
        ligne(
            x - 0.09 * r,
            haut - 1.12 * r,
            x + 0.09 * r,
            haut - 1.12 * r,
            "#FFD25E",
            0.035 * r,
        )

    def basilique(x, y, e):
        clair, moyen, ombre, creux = "#FFF6E0", "#F6DCBA", "#C89E9E", "#5E4668"
        tons, plomb = (clair, moyen, ombre), (
            "#E2ECF6",
            "#A8BCDC",
            "#7E8EC2",
            "#5A5E9E",
        )
        with repere(x, y, e):
            coupole(0, -17.0, 9.6, 1.0, tons, plomb)
            for s in (-1, 1):
                coupole(14.4 * s, -17.0, 3.1, 0.4, tons, plomb)
            for k in range(4):  # parvis
                remplir(
                    rect(-24 - 1.1 * k, 0.0 + 0.62 * k, 48 + 2.2 * k, 0.7),
                    (moyen, "#E2BEA8")[k % 2],
                )
            remplir(
                rect(-22, -18.0, 44, 18.0),
                degrade(-22, 0, 22, 0, clair, moyen, "#E2BCA8"),
            )
            remplir(
                rect(-22, -12.2, 44, 12.2),
                degrade(-22, 0, 22, 0, "#F2CEA8", "#E2B49A", "#C2929A"),
            )
            for px in (
                -13.8,
                -9.4,
                -6.3,
                -2.6,
                2.6,
                6.3,
                9.4,
                13.8,
            ):  # ombres portées des colonnes
                remplir(rect(px + 0.5, -11.8, 1.0, 11.8), rgba("#8E5E7E", 95))
            # Portes, loges et fenêtres
            for px, l in (
                (-19.4, 3.4),
                (-11.2, 2.6),
                (-7.9, 1.8),
                (-4.3, 2.4),
                (0, 3.4),
                (4.3, 2.4),
                (7.9, 1.8),
                (11.2, 2.6),
                (19.4, 3.4),
            ):
                grande = abs(px) > 15
                baie(
                    px,
                    0,
                    l,
                    7.6 if grande else 5.4,
                    degrade(0, -7, 0, 0, creux, "#8E5E6E"),
                    grande or px == 0,
                )
                baie(
                    px,
                    -7.6 if not grande else -8.6,
                    0.74 * l,
                    3.2,
                    creux,
                    abs(px) in (0, 4.3, 11.2),
                )
                remplir(
                    rect(px - 0.55 * l, -7.7 if not grande else -8.7, 1.1 * l, 0.5),
                    clair,
                )
                baie(px, -14.3, 0.62 * l, 1.8, creux, False)
            remplir(
                trace((-1.9, -7.8), (1.9, -7.8), (1.7, -5.2), (0, -4.7, -1.7, -5.2)),
                degrade(0, -8, 0, -5, "#E2283E", "#A8142E"),
            )  # tenture
            ligne(-1.8, -7.5, 1.8, -7.5, "#FFD25E", 0.3)
            # Ordre colossal
            for px in (-21.2, -17.4, 17.4, 21.2):
                remplir(
                    rect(px - 0.55, -12.2, 1.1, 12.2),
                    degrade(px - 0.6, 0, px + 0.6, 0, clair, moyen, ombre),
                )
                remplir(rect(px - 0.8, -12.2, 1.6, 1.0), clair)
            for px in (-13.8, -9.4, -6.3, -2.6, 2.6, 6.3, 9.4, 13.8):
                colonne(px, 0, -12.2, 0.62, tons)
            remplir(
                rect(-22.6, -13.6, 45.2, 1.5),
                degrade(-22, 0, 22, 0, clair, moyen, ombre),
            )
            ligne(-22.6, -12.5, 22.6, -12.5, rgba(creux, 130), 0.16)
            remplir(trace((-7.6, -13.4), (0, -16.8), (7.6, -13.4)), clair)
            remplir(trace((-5.6, -13.7), (0, -16.1), (5.6, -13.7)), "#E2B8A2")
            ovale(0, -14.6, 0.8, 0.7, clair)
            remplir(
                rect(-22.8, -18.4, 45.6, 0.9),
                degrade(-22, 0, 22, 0, clair, moyen, ombre),
            )
            for k in range(13):
                if abs(k - 6) != 6:
                    statue(-19.8 + 3.3 * k, -18.3, 1.25, clair, ombre)
            for s in (-1, 1):  # horloges
                ovale(20.4 * s, -19.6, 1.7, 1.6, clair)
                ovale(20.4 * s, -19.6, 1.15, 1.1, "#4E5A9E")
                ligne(20.4 * s, -19.6, 20.4 * s, -20.4, "#FFE28E", 0.2)
                ligne(20.4 * s, -19.6, 20.4 * s + 0.5, -19.4, "#FFE28E", 0.2)

    # 1.4 -- Place, colonnade, obélisque et foule ------------------------------

    def place():
        remplir(
            rect(-1, 57, 102, 44),
            degrade(0, 58, 0, 95, "#F6D0AE", "#D2A6A8", "#8E7EA8", "#5E5A8E"),
        )
        for r in (10, 21, 32):  # ellipse de travertin
            cercle = QPainterPath()
            cercle.addEllipse(QPointF(54, 72.0), 1.5 * r, 0.4 * r)
            trait(cercle, rgba("#FFF2DC", 170), 0.4 + 0.012 * r)
        for k in range(16):
            a = math.radians(22.5 * k + 11)
            ligne(
                54 + 3 * math.cos(a),
                72 + 0.8 * math.sin(a),
                54 + 48 * math.cos(a),
                72 + 12.8 * math.sin(a),
                rgba("#FFF2DC", 150),
                0.44,
            )
        alea = random.Random(41)
        for _ in range(nombre(150)):  # petits pavés
            x, t = alea.uniform(-1, 101), alea.random()
            ligne(
                x,
                62 + 32 * t,
                x + 0.6 + 1.2 * t,
                62 + 32 * t,
                rgba("#6E5E92", 90),
                0.16 + 0.1 * t,
            )

    def colonnade(cote):
        """Bras de la colonnade du Bernin, qui s'ouvre vers nous."""
        clair, moyen, ombre = "#FFF2DC", "#F2D2B2", "#B28EA2"
        n = 17
        pts = []
        for k in range(n + 1):
            t = k / n
            a = math.pi * (0.06 + 0.5 * t)
            pts.append(
                (
                    54 + cote * (24.6 + 30.0 * math.sin(a) ** 1.2 * t**0.35),
                    60.6 + 11.6 * t**1.7,
                    8.4 + 8.2 * t**1.5,
                )
            )
        haut = [(x, y - h) for x, y, h in pts]
        fond = trace(*[(x, y) for x, y, _ in pts], *haut[::-1])
        remplir(fond, degrade(0, 52, 0, 72, "#7E5E86", "#5E4676"))
        for d, tons in (
            (0.5, ("#C2A2A8", "#A8869E", "#7E6292")),
            (0.0, (clair, moyen, ombre)),
        ):  # deux files
            for (x1, y1, h1), (x2, y2, h2) in zip(pts, pts[1:]):
                x, y, h = x1 + (x2 - x1) * d, y1 + (y2 - y1) * d, h1 + (h2 - h1) * d
                colonne(x, y - 0.03 * h * (1 if d else 0), y - h, 0.055 * h, tons)
        for bas, sommet, c in (
            (-0.02, 0.17, clair),
            (0.17, 0.24, "#FFFBEE"),
            (0.24, 0.3, moyen),
        ):
            remplir(
                trace(
                    *[(x, y - h * (1 + bas)) for x, y, h in pts],
                    *[(x, y - h * (1 + sommet)) for x, y, h in pts[::-1]]
                ),
                c,
            )
        trait(
            trace(*[(x, y - 1.05 * h) for x, y, h in pts], ferme=False),
            rgba(ombre, 170),
            0.2,
        )
        for x, y, h in pts[::2]:
            statue(x, y - 1.28 * h, 0.17 * h, clair, ombre)

    def fontaine(x, y, e):
        with repere(x, y, e):
            halo(0, 0.4, 5.6, 1.4, "#4E3E76", 170)
            remplir(
                trace((-4.6, -1.4), (4.6, -1.4), (4.0, 0.4), (0, 1.2, -4.0, 0.4)),
                degrade(-4, 0, 4, 0, "#FFF6E2", "#C2A2AE"),
            )
            ovale(0, -1.4, 4.6, 0.8, "#8ED2EE")
            remplir(rect(-0.5, -4.6, 1.0, 3.6), "#E2C2B2")
            remplir(
                trace((-2.4, -4.8), (2.4, -4.8), (1.0, -3.8), (-1.0, -3.8)), "#FFF2DC"
            )
            for s in (-1, 1):
                for k in range(3):
                    courbe(
                        0.2 * s * k,
                        -5.0,
                        (0.8 + 0.6 * k) * s,
                        -8.4 + 0.9 * k,
                        (1.5 + 1.0 * k) * s,
                        -1.8,
                        rgba("#FFFFFF", 215),
                        0.32,
                    )
            ligne(0, -4.8, 0, -8.4, "#FFFFFF", 0.4)

    def obelisque(x, y, e):
        with repere(x, y, e):
            remplir(
                trace((-1, 0.4), (1, 0.4), (15.0, 5.4), (12.4, 5.8)),
                rgba("#3E2E6E", 90),
            )  # ombre portée
            for k in range(3):
                remplir(
                    rect(-4.0 + 0.7 * k, 0.6 - 1.0 * k, 8.0 - 1.4 * k, 1.1),
                    ("#E2C6B6", "#FFF2DC")[k % 2],
                )
            remplir(
                rect(-1.9, -6.6, 3.8, 5.4),
                degrade(-2, 0, 2, 0, "#FFF2DC", "#E2BEA2", "#B28E9E"),
            )
            remplir(rect(-2.3, -7.2, 4.6, 0.8), "#FFF2DC")
            for s in (-1, 1):
                ovale(1.2 * s, -7.5, 0.5, 0.4, "#A8722E")
            remplir(
                trace((-1.55, -7.8), (-1.0, -28.6), (0, -30.6), (0, -7.8)),
                degrade(-1.5, 0, 0, 0, "#FFD8B2", "#F2A886"),
            )
            remplir(
                trace((1.55, -7.8), (1.0, -28.6), (0, -30.6), (0, -7.8)),
                degrade(0, 0, 1.5, 0, "#C87E76", "#9E5E72"),
            )
            ovale(0, -31.4, 0.6, 0.6, "#C28A3E")
            ligne(0, -31.8, 0, -34.6, "#FFD25E", 0.3)
            ligne(-0.8, -33.6, 0.8, -33.6, "#FFD25E", 0.3)

    def foule():
        alea = random.Random(100)
        gens = []
        for _ in range(nombre(420)):
            t = alea.random() ** 0.8
            x, y = alea.uniform(26 - 14 * t, 82 + 14 * t), 62.6 + 24 * t
            if (
                abs(x - 54) < 3.4
                and 68 < y < 75
                or abs(x - 54 + 14.4) < 4
                and 67 < y < 72
                or abs(x - 54) < 0.9 + 2.2 * t
            ):
                continue
            gens.append((y, x, 0.24 + 0.34 * t))
        for y, x, r in sorted(gens):
            c = alea.choice(
                (
                    "#E2485E",
                    "#3E6EC2",
                    "#FFFFFF",
                    "#FFC23E",
                    "#3E9E8E",
                    "#7E4E9E",
                    "#2E3A6E",
                    "#F2A2B2",
                )
            )
            ovale(x + 1.4 * r, y + 0.5 * r, 1.7 * r, 0.5 * r, rgba("#3E2E6E", 75))
            remplir(rect(x - 0.8 * r, y - 2.2 * r, 1.6 * r, 2.6 * r), c)
            ovale(
                x,
                y - 2.8 * r,
                0.72 * r,
                0.8 * r,
                alea.choice(("#F2C2A2", "#D8A07E", "#8E5E46")),
            )
        for x, y, c in (
            (44.4, 80.0, ("#009246", "#FFFFFF", "#CE2B37")),
            (49.4, 85.4, ("#FFE000", "#FFE000", "#FFFFFF")),
            (47.6, 70.0, ("#FFE000", "#FFE000", "#FFFFFF")),
        ):
            ligne(x, y, x, y - 4.6, "#6E4E52", 0.2)
            for k in range(3):
                remplir(
                    trace(
                        (x + 1.1 * k, y - 4.6 + 0.2 * (k % 2)),
                        (x + 1.1 * k + 1.1, y - 4.6 + 0.2 * ((k + 1) % 2)),
                        (x + 1.1 * k + 1.1, y - 2.6 + 0.2 * ((k + 1) % 2)),
                        (x + 1.1 * k, y - 2.6 + 0.2 * (k % 2)),
                    ),
                    c[k],
                )

    # 1.5 -- Toit de la Sixtine, cheminée et goélands --------------------------

    def toit_de_la_sixtine():
        alea = random.Random(1481)
        pan = trace((58, 101), (62.6, 82.4), (103, 74.4), (103, 101))
        remplir(pan, degrade(0, 76, 0, 96, "#F29E6E", "#C8644E", "#8E3E4E"))
        with decoupe(pan):
            for rang in range(6):  # tuiles canal
                for k in range(21):
                    x = 56.6 + 2.5 * k - 1.0 * rang
                    y = 84.0 - 0.198 * (x - 58) + 3.4 * rang
                    c = mix(
                        alea.choice(("#F2A276", "#E2845E", "#D8704E", "#F6B68A")),
                        "#7E2E4A",
                        0.09 * rang,
                    )
                    remplir(
                        trace(
                            (x - 0.95, y - 0.3),
                            (x, y - 1.5, x + 0.95, y - 0.7),
                            (x + 0.7, y + 3.4),
                            (x - 1.25, y + 3.8),
                        ),
                        degrade(
                            x - 1,
                            0,
                            x + 1,
                            0,
                            mix(c, "#FFE2B2", 0.35),
                            c,
                            mix(c, "#5E1E3E", 0.45),
                        ),
                    )
                    courbe(
                        x - 1.25,
                        y + 3.8,
                        x - 0.2,
                        y + 2.7,
                        x + 0.7,
                        y + 3.4,
                        rgba("#5E1E3E", 170),
                        0.3,
                    )
        faite = trace((62.0, 83.4), (62.6, 81.0), (103, 73.0), (103, 75.8))
        remplir(faite, degrade(0, 74, 0, 83, "#FFE2C2", "#D8987E"))
        for k in range(12):
            x = 65.4 + 3.4 * k
            ligne(
                x,
                80.5 - 0.198 * (x - 62.6),
                x + 0.3,
                83.0 - 0.196 * (x - 62.6),
                rgba("#8E4A4E", 170),
                0.2,
            )

    def cheminee(x, y, e):
        cuivre, clair, sombre = "#C8764E", "#FFC29A", "#6E3444"
        with repere(x, y, e):
            for bx, by in ((-9.0, 1.6), (9.4, -2.0)):  # haubans
                ligne(0, -17.0, bx, by, rgba("#5E4A5E", 200), 0.18)
            remplir(
                trace((-3.0, 1.0), (-2.6, -2.6), (2.6, -2.6), (3.0, 0.2)),
                degrade(-3, 0, 3, 0, "#E2D2D2", "#8E7E96"),
            )
            remplir(
                rect(-1.5, -24.0, 3.0, 22.0),
                degrade(-1.5, 0, 1.5, 0, clair, cuivre, sombre),
            )
            for h in (-7.0, -13.0, -19.0):
                remplir(
                    rect(-1.8, h, 3.6, 0.7), degrade(-1.8, 0, 1.8, 0, clair, sombre)
                )
            for k in range(5):
                ligne(
                    -1.0, -4.0 - 3.6 * k, 0.6, -5.6 - 3.6 * k, rgba("#6EC2A8", 90), 0.4
                )  # vert-de-gris
            remplir(
                rect(-2.3, -28.4, 4.6, 5.0),
                degrade(-2.3, 0, 2.3, 0, clair, cuivre, sombre),
            )
            ovale(0, -28.4, 2.3, 0.7, sombre)
            ovale(0, -28.4, 1.7, 0.45, "#2E1A2E")
            ligne(-2.3, -24.0, 2.3, -24.0, sombre, 0.3)

    def goeland(x, y, e):
        """Goéland leucophée, posé de profil."""
        gris, noir, jaune = "#8E9CB8", "#1E1A2A", "#FFC62E"
        with repere(x, y, e):
            halo(0.6, 0.4, 8, 0.9, "#5E1E3E", 170)
            for d in (0, 2.0):
                ligne(0.2 + d, -5.0, 0.4 + d, -0.4, jaune, 0.62)
                remplir(
                    trace(
                        (0.7 + d, -0.6),
                        (-2.0 + d, 0.2),
                        (-1.2 + d, 0.6),
                        (1.0 + d, 0.3),
                    ),
                    "#F2A82E",
                )
            # Primaires et queue
            remplir(
                trace((7.0, -9.4), (13.0, -7.0), (12.4, -5.6), (5.0, -6.0)), "#FFFFFF"
            )
            remplir(
                trace((4.6, -10.6), (11.0, -9.4, 16.6, -5.2), (11.4, -6.0, 5.0, -6.8)),
                noir,
            )
            for px, py in ((15.2, -5.9), (13.0, -7.0), (10.8, -7.9)):
                ovale(px, py, 0.55, 0.28, "#FFFFFF")
            # Corps, cou et tête d'un seul contour
            corps = trace(
                (-7.6, -21.0),
                (-7.2, -23.6, -4.4, -23.7),
                (-1.6, -23.6, -1.2, -20.8),
                (-1.0, -17.4, 1.6, -15.0),
                (6.0, -12.4, 9.6, -8.6),
                (6.0, -4.4, 1.0, -4.4),
                (-4.4, -4.4, -5.9, -9.4),
                (-6.8, -13.6, -5.4, -17.4),
                (-5.4, -18.6, -7.6, -21.0),
            )
            remplir(
                corps, degrade(-7, 0, 9, 0, "#FFFFFF", "#FFFFFF", "#F2EEF6", "#C2BEDC")
            )
            with decoupe(corps):
                halo(2, -4.6, 8, 2.6, "#8E82BE", 150)
                for k in range(8 if detail else 0):
                    courbe(
                        -5.0 + 0.7 * k,
                        -8.6 + 0.4 * k,
                        -4.0 + 0.7 * k,
                        -7.2 + 0.4 * k,
                        -2.8 + 0.8 * k,
                        -7.0 + 0.4 * k,
                        rgba("#C2BEDC", 150),
                        0.16,
                    )
            aile = trace(
                (-0.6, -14.8),
                (3.6, -15.2, 7.6, -11.6),
                (10.4, -9.4, 13.4, -7.6),
                (8.6, -5.8, 4.0, -6.4),
                (-2.6, -7.4, -2.6, -11.6),
                (-2.6, -14.2, -0.6, -14.8),
            )
            remplir(aile, degrade(-2, -15, 6, -5, "#C2CEE2", gris, "#6E7A9E"))
            with decoupe(aile):
                for rang in range(3):
                    for k in range(8):
                        px, py = (
                            -1.8 + 1.5 * k + 0.6 * rang,
                            -12.6 + 0.74 * k + 1.9 * rang,
                        )
                        courbe(
                            px - 0.9,
                            py,
                            px + 0.1,
                            py + 1.5,
                            px + 1.2,
                            py + 0.6,
                            rgba("#5E6A92", 150),
                            0.2,
                        )
            trait(
                trace(
                    (13.4, -7.6),
                    (8.6, -5.8, 4.0, -6.4),
                    (0.6, -6.9, -1.2, -8.4),
                    ferme=False,
                ),
                "#FFFFFF",
                0.4,
            )
            # Bec jaune à point rouge
            remplir(
                trace(
                    (-7.2, -21.9),
                    (-9.8, -22.2, -11.6, -20.6),
                    (-11.9, -19.7),
                    (-11.0, -19.9),
                    (-9.2, -20.0, -7.3, -20.3),
                ),
                degrade(0, -22, 0, -20, "#FFE27E", jaune, "#E2902E"),
            )
            ovale(-10.4, -20.35, 0.42, 0.34, "#E2342E")
            ligne(-11.2, -20.9, -7.4, -21.1, "#A8622E", 0.14)
            ovale(-5.2, -21.8, 0.62, 0.6, "#E2502E")
            ovale(-5.2, -21.8, 0.46, 0.46, "#FFE89E")
            ovale(-5.24, -21.8, 0.24, 0.26, noir)
            ligne(-6.0, -22.5, -4.6, -22.5, rgba("#6E6A8E", 190), 0.2)

    def touffe(cx, cy, rx, ry, n, l, couleur, alea):
        """Boule de duvet au contour ébouriffé."""
        pas = math.tau / n
        segments = []
        for k in range(1, n + 1):
            t, q = pas * k, l * alea.uniform(0.6, 1.25)
            m = t - 0.4 * pas
            segments.append(
                (
                    cx + (rx + q) * math.cos(m),
                    cy + (ry + q) * math.sin(m),
                    cx + rx * math.cos(t),
                    cy + ry * math.sin(t),
                )
            )
        remplir(trace((cx + rx, cy), *segments), couleur)

    def poussin(x, y, e):
        """Petit goéland en duvet gris moucheté."""
        alea = random.Random(8)
        clair, gris, sombre = "#F6EEE6", "#CFC2C6", "#8E8098"
        with repere(x, y, e):
            halo(0.2, 0.3, 4.8, 0.7, "#5E1E3E", 170)
            for d in (-0.4, 1.3):
                ligne(d, -1.8, d, -0.2, "#B2929A", 0.56)
                ligne(d - 1.0, 0, d + 0.3, 0, "#B2929A", 0.44)
            touffe(
                1.0,
                -4.2,
                3.7,
                2.9,
                26,
                0.9,
                degrade(-3, -7, 4, -1, clair, gris, sombre),
                alea,
            )
            touffe(3.0, -4.4, 2.0, 1.4, 14, 0.7, rgba(sombre, 150), alea)
            touffe(
                -1.6,
                -8.0,
                2.5,
                2.4,
                22,
                0.8,
                degrade(-4, -10, 1, -5, "#FFFFFF", clair, gris),
                alea,
            )
            for px, py, k in (
                (-0.6, -9.6, 1.0),
                (0.2, -8.2, 0.8),
                (-2.0, -9.8, 0.7),
                (-0.4, -6.9, 0.7),
                (0.4, -5.2, 0.9),
                (2.0, -5.8, 1.0),
                (3.4, -4.6, 0.9),
                (1.4, -3.6, 0.8),
                (2.6, -3.0, 0.7),
            ):
                ovale(px, py, 0.42 * k, 0.32 * k, rgba("#4E4662", 220))
            remplir(
                trace((-3.7, -8.6), (-5.0, -8.6, -6.0, -7.6), (-5.0, -7.2, -3.7, -7.2)),
                degrade(-6, 0, -3.7, 0, "#F2A2A2", "#5E4A5E"),
            )
            ligne(-5.6, -7.7, -3.6, -7.9, "#2E2234", 0.14)
            ovale(-2.6, -8.4, 0.58, 0.6, "#1E1A2A")
            ovale(-2.8, -8.62, 0.2, 0.2, "#FFFFFF")

    # 1.6 -- Garde suisse ------------------------------------------------------

    BLEU, JAUNE, ROUGE = "#2446B2", "#FFC62E", "#E2283E"

    def galons(contour, bandes, fond=ROUGE):
        """Étoffe rouge recouverte de bandes libres bleues et jaunes."""
        remplir(contour, fond)
        with decoupe(contour):
            for k, (points, w) in enumerate(bandes):
                axe = lisser(points, 7)
                c = (BLEU, JAUNE)[k % 2]
                remplir(
                    ruban(axe, (0.8 * w, w, 0.8 * w)),
                    degrade(
                        points[0][0] - w,
                        0,
                        points[0][0] + w,
                        0,
                        mix(c, "#FFFFFF", 0.28),
                        c,
                        mix(c, "#1E0E3E", 0.3),
                    ),
                )

    def terrasse():
        remplir(
            trace((-2, 101), (-2, 88.0), (62.0, 88.0), (62.0, 101)),
            degrade(0, 88, 0, 96, "#FFF0DA", "#E2C2B2", "#A8869E"),
        )
        for x1, x2 in ((8, 5), (20, 19), (32, 33), (44, 47), (56, 61)):
            ligne(x1, 88.0, x2, 94, rgba("#A8869E", 170), 0.24)
        ligne(-2, 91.0, 62, 91.0, rgba("#A8869E", 150), 0.24)
        ligne(-2, 88.0, 62.0, 88.0, "#FFFFFF", 0.3)

    def hallebarde(x, y, h):
        acier, clair, sombre = "#A8B4CE", "#F2F8FF", "#5E6688"
        remplir(
            rect(x - 0.5, y - h, 1.0, h),
            degrade(x - 0.5, 0, x + 0.5, 0, "#C88E5E", "#8E5638", "#5E3232"),
        )
        with repere(x, y - h, 1.0):
            remplir(
                trace((-0.95, 1.8), (-0.4, -9.4, 0, -14.4), (0.4, -9.4, 0.95, 1.8)),
                degrade(-1, 0, 1, 0, clair, acier, sombre),
            )
            hache = trace(
                (0.6, -4.8),
                (3.0, -5.0, 5.6, -7.0),
                (7.2, -3.0, 5.4, 1.4),
                (3.0, -0.6, 0.6, -0.8),
            )
            remplir(hache, degrade(0, 0, 6, 0, sombre, acier, clair))
            trait(
                trace((5.6, -7.0), (7.2, -3.0, 5.4, 1.4), ferme=False), "#FFFFFF", 0.3
            )
            ovale(3.2, -2.8, 0.55, 0.55, "#7E4E5E")
            remplir(
                trace((-0.6, -4.2), (-3.4, -4.4, -5.4, -2.2), (-3.0, -2.0, -0.6, -1.0)),
                degrade(-5, 0, 0, 0, clair, acier, sombre),
            )
            for d in (-0.7, 0, 0.7):
                courbe(
                    d,
                    2.0,
                    1.4 * d,
                    4.0,
                    1.7 * d,
                    6.4,
                    (JAUNE, ROUGE, JAUNE)[int(d * 1.5) + 1],
                    0.8,
                )
            remplir(rect(-1.0, 1.2, 2.0, 1.4), JAUNE)

    def garde(x, y, e):
        peau, ombre, acier = "#F2C2A2", "#C88672", "#6E7898"
        with repere(x, y, e):
            halo(1, 0, 13, 1.8, "#4E2E5E", 220)
            # Épée au côté
            ligne(-9.6, -29.4, -15.0, -8.0, "#3A3044", 0.9)
            ligne(-9.6, -29.6, -8.6, -33.6, "#E2B23E", 0.9)
            ligne(-12.0, -30.6, -7.4, -29.0, "#E2B23E", 0.7)
            for s in (-1, 1):  # souliers, guêtres rayées
                remplir(
                    trace(
                        (1.6 * s, 0.4),
                        (1.5 * s, -2.6),
                        (5.2 * s, -2.8),
                        (6.6 * s, -1.6, 8.6 * s, -0.6),
                        (8.8 * s, 0.5),
                    ),
                    degrade(0, -3, 0, 0.5, "#4E465E", "#1A1422"),
                )
                mollet = trace(
                    (1.6 * s, -2.2),
                    (1.2 * s, -9.0, 1.5 * s, -16.4),
                    (6.3 * s, -16.4),
                    (6.9 * s, -9.0, 5.2 * s, -2.2),
                )
                galons(
                    mollet,
                    [
                        (
                            [
                                (px * s, -17),
                                ((px * 1.12) * s, -9),
                                ((0.62 * px + 1.3) * s, -2),
                            ],
                            0.52,
                        )
                        for px in (1.9, 3.1, 4.3, 5.5)
                    ],
                )
            for s in (-1, 1):  # culotte bouffante
                culotte = trace(
                    (0.1 * s, -31.0),
                    (8.0 * s, -31.0),
                    (11.6 * s, -25.0, 9.4 * s, -17.6),
                    (8.4 * s, -15.2, 6.6 * s, -15.0),
                    (1.6 * s, -15.0),
                    (0.3 * s, -17.0, 0.1 * s, -22.0),
                )
                galons(
                    culotte,
                    [
                        ([(a * s, -32), (b * s, -23.6), (c * s, -14.6)], 0.78)
                        for a, b, c in (
                            (0.9, 1.0, 1.8),
                            (2.7, 3.4, 3.0),
                            (4.5, 5.8, 4.2),
                            (6.3, 8.2, 5.4),
                            (7.9, 10.4, 6.6),
                        )
                    ],
                )
                remplir(
                    rect(min(1.4 * s, 6.9 * s), -15.9, 5.5, 1.3),
                    degrade(0, -16, 0, -14.6, JAUNE, "#D8902E"),
                )
                courbe(
                    0.4 * s, -30, 0.8 * s, -22, 1.6 * s, -16, rgba("#4E0E2E", 130), 0.4
                )
            # Bras gauche, le long du corps
            manche = trace(
                (-6.4, -46.4),
                (-12.2, -45.8, -12.8, -39.0),
                (-13.0, -35.4, -11.4, -33.4),
                (-11.6, -29.4, -11.0, -26.4),
                (-7.8, -26.4),
                (-7.2, -31.0, -7.2, -35.0),
                (-6.0, -38.0, -6.4, -46.4),
            )
            galons(
                manche,
                [
                    ([(a, -47), (b, -39.4), (c, -33.6), (d, -26)], 0.62)
                    for a, b, c, d in (
                        (-7.0, -7.0, -7.7, -8.2),
                        (-7.8, -8.7, -8.8, -9.0),
                        (-8.6, -10.4, -9.9, -9.9),
                        (-9.4, -12.1, -11.0, -10.7),
                    )
                ],
            )
            ligne(-11.4, -33.4, -7.2, -34.0, JAUNE, 0.7)
            remplir(rect(-11.5, -27.4, 4.0, 1.7), "#FFFFFF")
            remplir(
                trace(
                    (-11.0, -25.9),
                    (-12.2, -22.6, -10.6, -20.6),
                    (-9.0, -19.8, -8.0, -21.4),
                    (-7.2, -23.8, -7.8, -25.9),
                ),
                degrade(-12, 0, -7, 0, "#FFFFFF", "#D2CCE2"),
            )
            for k in range(3):
                courbe(
                    -10.8 + 0.85 * k,
                    -23.0,
                    -10.7 + 0.8 * k,
                    -21.8,
                    -10.1 + 0.7 * k,
                    -20.8,
                    "#A89EC2",
                    0.24,
                )
            # Pourpoint et basques
            pourpoint = trace(
                (-6.8, -47.0),
                (0, -48.6, 6.8, -47.0),
                (8.6, -41.0, 6.6, -33.6),
                (8.4, -31.0, 9.0, -27.6),
                (0, -25.6, -9.0, -27.6),
                (-8.4, -31.0, -6.6, -33.6),
                (-8.6, -41.0, -6.8, -47.0),
            )
            galons(
                pourpoint,
                [
                    (
                        [
                            (1.15 * k, -49),
                            (1.36 * k, -41),
                            (1.12 * k, -33.6),
                            (1.6 * k, -25),
                        ],
                        0.66,
                    )
                    for k in (-6, -5, -4, -3, -2, -1, 0, 1, 2, 3, 4, 5, 6)
                ],
            )
            for h in (-44.4, -41.6, -38.8, -36.0):
                ovale(0, h, 0.46, 0.46, "#FFE9A2")
            ceinture = trace(
                (-6.9, -34.6),
                (0, -33.0, 6.9, -34.6),
                (7.0, -32.4),
                (0, -30.8, -7.0, -32.4),
            )
            remplir(ceinture, degrade(-7, 0, 7, 0, "#FFFFFF", "#F2E9DC", "#C2B2C2"))
            remplir(rect(-1.5, -34.0, 3.0, 2.6), "#FFD25E")
            remplir(rect(-0.9, -33.5, 1.8, 1.6), "#A8722E")
            # Fraise
            for k in range(15):
                t = -1 + k / 7
                ovale(
                    5.1 * t,
                    -47.9 + 1.3 * (1 - t * t),
                    0.95,
                    1.25,
                    ("#FFFFFF", "#E2DCEE")[k % 2],
                )
            # Visage
            remplir(rect(-1.8, -51.0, 3.6, 3.0), ombre)
            visage = trace(
                (-3.9, -56.0),
                (-3.9, -51.6, -2.3, -49.7),
                (-1.1, -48.5, 0, -48.5),
                (1.1, -48.5, 2.3, -49.7),
                (3.9, -51.6, 3.9, -56.0),
                (3.4, -59.0, 0, -59.0),
                (-3.4, -59.0, -3.9, -56.0),
            )
            for s in (-1, 1):
                ovale(3.95 * s, -54.0, 0.65, 1.1, ombre)
            remplir(visage, degrade(-4, 0, 4, 0, peau, "#FFD6BA", peau, ombre))
            for s in (-1, 1):
                ovale(2.3 * s, -52.6, 0.95, 0.6, rgba("#F2705E", 80))
                ovale(1.7 * s, -54.7, 0.72, 0.5, "#FFFFFF")
                ovale(1.76 * s, -54.7, 0.42, 0.46, "#3E5E8E")
                ovale(1.76 * s, -54.7, 0.2, 0.24, "#1A1422")
                courbe(0.9 * s, -55.0, 1.7 * s, -55.6, 2.6 * s, -54.9, "#5E3A32", 0.24)
                courbe(0.8 * s, -56.2, 1.8 * s, -56.8, 3.0 * s, -56.0, "#7E4E32", 0.44)
            courbe(0.2, -54.6, 0.8, -53.0, -0.2, -52.7, rgba(ombre, 230), 0.3)
            courbe(-1.3, -51.0, 0, -50.4, 1.3, -51.0, "#B2484E", 0.4)
            # Morion d'acier et plumes d'autruche rouges
            for k, (points, c) in enumerate(
                (
                    (
                        ((1.0, -62.4), (3.8, -69.4), (6.8, -70.0), (8.6, -66.0)),
                        "#B2122A",
                    ),
                    (
                        ((0.6, -62.4), (-3.6, -70.6), (-9.6, -70.6), (-12.0, -64.6)),
                        "#C2142E",
                    ),
                    (
                        ((0.8, -62.6), (1.6, -71.0), (4.6, -73.8), (7.6, -71.6)),
                        "#E2283E",
                    ),
                    (
                        ((0.6, -62.6), (-1.4, -72.0), (-6.4, -74.4), (-10.0, -70.4)),
                        "#F2384E",
                    ),
                )
            ):
                axe = lisser(points, 9)
                n = len(axe) - 1
                remplir(ruban(axe, (0.5, 1.5, 1.7, 1.2)), c)
                for i in range(3, n + 1):  # barbes souples
                    px, py = axe[i]
                    xb, yb = axe[i - 1]
                    d = math.hypot(px - xb, py - yb) or 1
                    ux, uy = (px - xb) / d, (py - yb) / d
                    l = 2.6 * math.sin(math.pi * min(0.86, 0.12 + 0.8 * i / n)) + 0.6
                    for s in (-1, 1):
                        nx, ny = -uy * s, ux * s
                        courbe(
                            px,
                            py,
                            px + 0.7 * l * nx + 0.3 * l * ux,
                            py + 0.7 * l * ny + 0.3 * l * uy,
                            px + 0.8 * l * nx + 1.0 * l * ux,
                            py + 0.8 * l * ny + 1.0 * l * uy + 0.4,
                            mix(c, ("#FFB2A2", "#6E0A22")[(i + k) % 2], 0.3),
                            0.62,
                        )
                trait(trace(*axe, ferme=False), rgba("#FFC2B2", 170), 0.24)
            calotte = trace(
                (-4.6, -57.6), (-4.6, -63.6, 0, -64.0), (4.6, -63.6, 4.6, -57.6)
            )
            remplir(calotte, degrade(-4.6, 0, 4.6, 0, "#E2ECFA", acier, "#3E4666"))
            remplir(
                trace(
                    (-0.75, -58.0), (-1.0, -63.8, 0, -67.0), (1.0, -63.8, 0.75, -58.0)
                ),
                degrade(-0.8, 0, 0.8, 0, "#F6FAFF", acier, "#3E4666"),
            )
            bord = trace(
                (-8.0, -60.6),
                (-4.4, -57.6, 0, -57.4),
                (4.4, -57.6, 8.0, -60.6),
                (5.6, -56.0, 0, -55.4),
                (-5.6, -56.0, -8.0, -60.6),
            )
            remplir(bord, degrade(-8, 0, 8, 0, "#F6FAFF", "#A8B4CE", acier, "#3E4666"))
            trait(
                trace(
                    (-8.0, -60.6),
                    (-4.4, -57.6, 0, -57.4),
                    (4.4, -57.6, 8.0, -60.6),
                    ferme=False,
                ),
                "#FFD25E",
                0.36,
            )

    def bras_a_la_hallebarde(x, y, e):
        with repere(x, y, e):
            haut = trace(
                (5.6, -46.6),
                (11.4, -46.4, 13.2, -40.6),
                (14.2, -36.0, 12.2, -33.6),
                (9.0, -32.2, 7.6, -34.6),
                (6.4, -39.0, 5.6, -46.6),
            )
            galons(
                haut,
                [
                    ([(a, -47.4), (b, -40.6), (c, -32.6)], 0.68)
                    for a, b, c in (
                        (6.4, 7.4, 8.4),
                        (7.4, 9.0, 9.6),
                        (8.5, 10.7, 10.8),
                        (9.8, 12.4, 11.9),
                        (11.0, 13.8, 13.0),
                    )
                ],
            )
            avant = trace(
                (8.0, -33.4),
                (10.0, -30.8, 12.6, -31.6),
                (15.6, -34.4, 17.0, -37.4),
                (14.4, -39.4),
                (12.0, -36.8, 9.4, -36.0),
            )
            galons(
                avant,
                [
                    (
                        [
                            (8.0 + a, -35.6 + b),
                            (11.8 + a, -34.8 + b),
                            (15.0 + 0.8 * a, -39.0 + b),
                        ],
                        0.52,
                    )
                    for a, b in ((0.2, 0.2), (0.6, 1.5), (1.1, 2.8), (1.5, 4.1))
                ],
            )
            remplir(
                trace((14.0, -39.6), (17.4, -37.0), (18.0, -38.2), (14.7, -40.8)),
                "#FFFFFF",
            )
            gant = trace(
                (14.6, -40.4),
                (14.2, -43.6, 16.4, -44.2),
                (19.0, -44.4, 19.6, -42.0),
                (19.6, -39.2, 17.6, -38.2),
            )
            remplir(gant, degrade(14, 0, 20, 0, "#FFFFFF", "#F2EEF6", "#C2BAD8"))
            for k in range(3):
                courbe(
                    16.2,
                    -43.0 + 1.2 * k,
                    17.8,
                    -43.4 + 1.2 * k,
                    19.3,
                    -42.6 + 1.2 * k,
                    "#A89EC2",
                    0.24,
                )

    # 1.7 -- Frise et drapeau --------------------------------------------------

    def frise():
        """Pavement cosmatesque : disques de porphyre et de serpentine sertis de marbre."""
        marbre, porphyre, vert, or_ = "#FFF2DE", "#9E2A42", "#1E6E5A", "#E2A83E"
        remplir(rect(-1, 93.6, 102, 8), marbre)
        remplir(rect(-1, 93.2, 102, 0.6), or_)
        for k in range(52):  # triangles du liseré
            x = -1 + 2 * k
            remplir(
                trace((x, 95.0), (x + 1, 94.0), (x + 2, 95.0)), (porphyre, vert)[k % 2]
            )
            remplir(
                trace((x, 99.4), (x + 1, 100.4), (x + 2, 99.4)), (vert, porphyre)[k % 2]
            )
        for k in range(13):
            x, c, d = 2.0 + 8.0 * k, (porphyre, vert)[k % 2], (vert, porphyre)[k % 2]
            for i in range(12):
                a = math.radians(30 * i)
                ovale(
                    x + 1.75 * math.cos(a),
                    97.2 + 1.75 * math.sin(a),
                    0.36,
                    0.36,
                    (or_, d)[i % 2],
                )
            ovale(x, 97.2, 1.32, 1.32, c)
            ovale(x - 0.35, 96.8, 0.5, 0.36, rgba("#FFFFFF", 80))
            remplir(
                trace((x + 4, 95.5), (x + 5.5, 97.2), (x + 4, 98.9), (x + 2.5, 97.2)),
                or_,
            )
            remplir(
                trace((x + 4, 96.2), (x + 4.9, 97.2), (x + 4, 98.2), (x + 3.1, 97.2)), d
            )

    def cle(x, y, angle, metal, ombre):
        """Clé de saint Pierre : anneau en bas, panneton en haut."""
        with repere(x, y, 1, angle):
            anneau = QPainterPath()
            anneau.addEllipse(QPointF(0, 2.0), 0.72, 0.72)
            trait(anneau, ombre, 0.52)
            trait(anneau, metal, 0.36)
            ligne(0, 1.3, 0, -2.6, ombre, 0.5)
            ligne(0, 1.3, 0, -2.6, metal, 0.34)
            remplir(
                trace(
                    (0.1, -2.5),
                    (1.1, -2.5),
                    (1.1, -1.1),
                    (0.75, -1.1),
                    (0.75, -1.6),
                    (0.45, -1.6),
                    (0.45, -1.1),
                    (0.1, -1.1),
                ),
                metal,
            )
            ovale(0, -2.7, 0.3, 0.3, metal)

    def drapeau():
        c = 14.6
        with cadre_drapeau(c, c):
            remplir(rect(0, 0, c / 2, c), "#FFF200")
            remplir(rect(c / 2, 0, c / 2, c), "#FFFFFF")
            x, y = 0.75 * c, 0.52 * c
            courbe(x - 1.2, y + 1.6, x - 1.0, y + 2.6, x, y + 2.6, "#C2142E", 0.22)
            courbe(x + 1.2, y + 1.6, x + 1.0, y + 2.6, x, y + 2.6, "#C2142E", 0.22)
            ligne(x, y + 0.2, x, y + 3.4, "#C2142E", 0.24)
            ovale(x, y + 3.6, 0.3, 0.4, "#C2142E")
            cle(x, y, 40, "#FFC62E", "#8E5E1E")
            cle(x, y, -40, "#C2C6CE", "#5E6272")
            tiare = trace(
                (x - 0.95, y - 1.5),
                (x - 1.25, y - 3.0, x, y - 3.9),
                (x + 1.25, y - 3.0, x + 0.95, y - 1.5),
                (x, y - 1.1, x - 0.95, y - 1.5),
            )
            remplir(tiare, "#F2ECE2")
            for h, w in ((-1.7, 0.95), (-2.35, 0.95), (-3.0, 0.72)):
                courbe(x - w, y + h, x, y + h + 0.36, x + w, y + h, "#FFC62E", 0.34)
            trait(tiare, "#A8742E", 0.12)
            ligne(x, y - 3.9, x, y - 4.7, "#E2A22E", 0.16)
            ligne(x - 0.26, y - 4.4, x + 0.26, y - 4.4, "#E2A22E", 0.16)

    # 1.8 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        pins()
        fumee()
        basilique(54.0, 60.0, 0.94)
        place()
        colonnade(-1)
        colonnade(1)
        fontaine(39.6, 70.4, 0.72)
        obelisque(54.0, 74.0, 0.76)
        foule()
        terrasse()
        toit_de_la_sixtine()
        cheminee(87.0, 77.6, 1.0)
        goeland(74.6, 79.6, 0.98)
        poussin(64.0, 81.9, 0.86)
        garde(18.4, 91.0, 0.86)
        hallebarde(33.0, 91.4, 57.0)
        bras_a_la_hallebarde(18.4, 91.0, 0.86)
        frise()
        assombrir_bords("#2A1A5E", 85)
        drapeau()
    finally:
        painter.restore()
