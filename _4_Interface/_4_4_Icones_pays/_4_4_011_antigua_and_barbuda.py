################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.011 – Antigua-et-Barbuda                                                 #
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


def draw_antigua_and_barbuda_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    Régate à English Harbour, vue des hauteurs de Shirley Heights, devant l'arsenal de Nelson et
    ses façades georgiennes. Le voilier de tête a trouvé mieux qu'un spinnaker : une frégate
    superbe dont la poche rouge, gonflée comme un ballon pour séduire les femelles, tire tout
    l'équipage ! À la barre, un daim, animal national ; sur le pont, l'ananas noir du pays,
    couronné comme sur les armoiries. Une autre frégate s'est dégonflée et file en zigzag. La
    mangrove de Barbuda abrite l'une des plus grandes colonies de ces oiseaux. Sable rose au
    premier plan, frise en madras.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (30.0, 26.0)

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

    # 1.2 -- La baie au couchant -----------------------------------------------

    def membre(points, largeurs, couleur):
        """Bras, patte ou tuyau, articulations arrondies."""
        p = ruban(lisser(points, 8), largeurs)
        for k, q in enumerate(points):
            r = largeurs[round(k * (len(largeurs) - 1) / (len(points) - 1))]
            p.addEllipse(QPointF(*q), r, r)
        p.setFillRule(Qt.FillRule.WindingFill)
        remplir(p, couleur)

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 44),
            degrade(0, 0, 0, 40, "#4E9EDE", "#A6D6EE", "#FFE6B6", "#FFC28E"),
        )
        rayons(30, 26, 18, 90, "#FFFFFF", 40)
        halo(30, 26, 34, 24, "#FFF6CE", 230)
        ovale(30, 26, 4.4, 4.4, "#FFFFF2")
        alea = random.Random(8)
        for x, y, l, h in (
            (60.0, 9.0, 10.0, 2.8),
            (10.0, 27.4, 9.0, 2.6),
            (92.0, 15.0, 10.0, 3.0),
        ):
            nuage(x, y, l, h, "#FFFFFF", "#FFE2BE", "#EEB6AE", alea, 18)

    def collines():
        """Langues de terre boisées et bras de mer turquoise."""
        alea = random.Random(15)
        painter.fillRect(
            QRectF(-1, 35, 102, 60),
            degrade(0, 35, 0, 90, "#8EDEDE", "#2EBEC6", "#1696B6", "#0E7EAE"),
        )
        remplir(
            trace(
                (20, 36),
                (34, 31.4, 46, 34.0),
                (60, 30.4, 74, 33.4),
                (90, 31.0, 104, 33.0),
                (104, 39),
                (20, 39),
            ),
            degrade(0, 31, 0, 39, "#A6C29E", "#7EAE8E"),
        )
        for pts, tons in (
            (
                (
                    (104, 34.0),
                    (92, 34.4, 82, 38.0),
                    (72, 40.0, 63, 44.6),
                    (74, 47.0, 88, 46.0),
                    (104, 46.4),
                ),
                ("#3E8E5E", "#6EBE6A", "#C2DE7E"),
            ),
            (
                (
                    (-3, 36.0),
                    (8, 33.4, 18, 38.0),
                    (26, 40.6, 36, 44.8),
                    (24, 48.4, 10, 48.0),
                    (-3, 49.0),
                ),
                ("#2E7E56", "#5EAE5E", "#B6DE76"),
            ),
        ):
            p = trace(*pts)
            remplir(p, degrade(0, 34, 0, 48, tons[1], tons[0]))
            with decoupe(p):
                for _ in range(nombre(60)):
                    x, y = alea.uniform(-2, 102), alea.uniform(35, 47)
                    feuillu(x, y, 2.0, 1.3, *tons, alea, 0.7)
            trait(p, rgba("#FFF2CE", 190), 0.4)
        reflets(30, 48, 74, ("#FFFFF2", "#FFE6AE"), alea, 110, 1.3)
        vagues(48, 90, ("#FFFFFF", "#A6F2EE", "#0E7296"), alea, 280)
        for x, y, e, c in (
            (56.6, 41.6, 0.5, "#FFFFFF"),
            (47.0, 43.4, 0.6, "#E2F2FF"),
            (40.4, 48.4, 0.7, "#FFE2C2"),
            (94.6, 53.0, 1.0, "#F2D26E"),
            (86.0, 49.4, 0.6, "#FFFFFF"),
        ):
            voilier(x, y, e, "#FFFFFF", c, "#FFFFFF", "#0E6E8E")

    def arsenal():
        """Nelson's Dockyard : entrepôts à toit pentu, galeries et piliers."""
        halo(15, 50.6, 18, 1.4, "#0E5E6E", 130)
        remplir(rect(-3, 48.8, 36, 1.8), "#E2C6A2")
        for x, l, h, mur, toit in (
            (-2.0, 13.0, 6.6, "#F2BE8E", "#A2524A"),
            (13.4, 10.4, 5.4, "#FFF0CE", "#7E6A72"),
        ):
            remplir(
                rect(x, 48.9 - h, l, h),
                degrade(x, 0, x + l, 0, mur, mix(mur, "#7E4E4E", 0.25)),
            )
            remplir(
                trace(
                    (x - 0.8, 49.0 - h),
                    (x + 2.0, 45.4 - h),
                    (x + l - 2.0, 45.4 - h),
                    (x + l + 0.8, 49.0 - h),
                ),
                degrade(0, 45 - h, 0, 49 - h, mix(toit, "#FFFFFF", 0.25), toit),
            )
            for u in (0.3, 0.68):
                remplir(
                    trace(
                        (x + u * l - 0.8, 48.2 - h),
                        (x + u * l, 46.6 - h),
                        (x + u * l + 0.8, 48.2 - h),
                    ),
                    "#FFF6E2",
                )
            n = int(l / 2.1)
            for k in range(n):
                u = x + (k + 0.5) * l / n
                remplir(
                    trace(
                        (u - 0.55, 48.9),
                        (u - 0.55, 47.2),
                        (u, 46.4, u + 0.55, 47.2),
                        (u + 0.55, 48.9),
                    ),
                    "#4E4E6E",
                )
                remplir(rect(u - 0.4, 49.7 - h, 0.8, 1.5), "#4E4E6E")
            ligne(x, 46.0 - 0.1 * h, x + l, 46.0 - 0.1 * h, "#FFFFFF", 0.36)
        for k in range(5):  # piliers de l'ancienne voilerie
            remplir(
                rect(25.6 + 1.7 * k, 44.8, 0.9, 4.2),
                degrade(25.6 + 1.7 * k, 0, 26.5 + 1.7 * k, 0, "#FFF2DE", "#C2A28E"),
            )
            remplir(rect(25.4 + 1.7 * k, 44.4, 1.3, 0.6), "#FFF6E6")

    # 1.3 -- Les frégates ------------------------------------------------------

    def perchee(x, y, e, sens=1, male=True):
        """Frégate posée : mâle à poche gonflée, ou femelle à gorge blanche."""
        with repere(x, y, e, 0, sens):
            for k in range(3):
                plume(-2.0, -1.0, 128 + 9 * k, 7.0, 0.9, "#1E1A2E")
            remplir(
                trace(
                    (-3.4, 1.0),
                    (-4.6, -5.0, 0.4, -8.4),
                    (3.4, -5.0, 2.6, 0.6),
                    (0, 2.0, -3.4, 1.0),
                ),
                degrade(-4, 0, 3, 0, "#1E1A2E", "#3E3658"),
            )
            for k in range(3):
                courbe(
                    -2.8 + 1.1 * k,
                    -4.4 + 0.4 * k,
                    -3.2 + 1.2 * k,
                    -1.6,
                    -2.4 + 1.2 * k,
                    0.6,
                    "#5E5682",
                    0.26,
                )
            if male:
                remplir(
                    trace(
                        (1.4, -8.6),
                        (5.6, -10.0, 7.0, -5.6),
                        (7.6, 0.6, 3.6, 1.6),
                        (0.0, 1.6, 0.2, -4.0),
                    ),
                    radial(4.6, -6.4, 7.4, "#FF9E8E", "#F23E3E", "#B2162E"),
                )
            else:
                ovale(1.4, -3.6, 1.8, 2.6, "#FFFFFF")
            ovale(1.2, -9.4, 1.8, 1.6, "#2A2440")
            remplir(
                trace(
                    (2.4, -10.2),
                    (5.8, -10.4, 7.4, -9.6),
                    (7.6, -8.2, 7.0, -8.6),
                    (5.0, -9.2, 2.6, -8.6),
                ),
                "#C2BEC6",
            )
            ovale(1.6, -9.8, 0.62, 0.66, "#FFFFFF")
            ovale(1.8, -9.8, 0.34, 0.4, "#14101E")

    def mangrove():
        alea = random.Random(3)
        for k in range(8):  # racines échasses
            x = -2.0 + 3.2 * k
            trait(
                trace((x + 2.0, 80.0), (x - 0.6, 84.0, x - 1.0, 91.0), ferme=False),
                "#7E4E46",
                0.8,
            )
            trait(
                trace((x + 2.0, 80.0), (x + 4.0, 84.0, x + 3.6, 91.0), ferme=False),
                "#9E6A56",
                0.6,
            )
        for x, y, q in (
            (1.0, 80.0, 6.0),
            (11.0, 81.0, 5.6),
            (19.0, 82.0, 4.0),
            (6.0, 75.0, 4.6),
            (-1.0, 73.6, 4.0),
        ):
            feuillu(x, y, q, 0.72 * q, "#1E6246", "#3E9E56", "#B2DE6E", alea, 1.0)
        perchee(5.6, 69.6, 0.92)
        perchee(17.6, 77.0, 0.8, 1, False)
        for x, y, q in ((18.4, 65.0, 0.95), (20.2, 61.8, 0.66)):  # cœurs de la femelle
            coeur(x, y, q)
        perchee(9.8, 80.4, 0.72, 1)

    def coeur(x, y, q):
        remplir(
            trace(
                (x, y + 1.2 * q),
                (x - 2.0 * q, y - 0.2 * q, x - 0.9 * q, y - 1.0 * q),
                (x - 0.2 * q, y - 1.1 * q, x, y - 0.4 * q),
                (x + 0.2 * q, y - 1.1 * q, x + 0.9 * q, y - 1.0 * q),
                (x + 2.0 * q, y - 0.2 * q, x, y + 1.2 * q),
            ),
            "#FF4E6E",
        )

    def aile(points, sens):
        """Aile noire anguleuse, rémiges détachées."""
        (xa, ya), (xb, yb), (xc, yc) = points
        for k in range(9):
            t = k / 8
            x, y = xb + (xc - xb) * t, yb + (yc - yb) * t
            a = math.degrees(math.atan2(yc - yb, xc - xb)) + sens * (58 - 52 * t)
            plume(
                x, y, a, 11.0 - 1.0 * t, 1.7, ("#1E1A2E", "#2E2846")[k % 2], "#4E4672"
            )
        membre(
            [(xa, ya), (xb, yb), (xc, yc)],
            (4.0, 2.7, 0.9),
            degrade(xa, ya, xc, yc, "#2E2846", "#1E1A2E"),
        )

    def fregate():
        """La frégate de tête, poche énorme en guise de spinnaker."""
        aile([(71.0, 36.0), (66.6, 25.0), (74.0, 12.6)], -1)
        for a in (150, 162):  # queue fourchue
            plume(66.0, 41.0, a, 15.0, 1.7, "#1E1A2E")
        remplir(
            trace(
                (63.0, 43.6),
                (62.4, 34.0, 73.0, 28.4),
                (80.0, 30.0, 80.0, 38.0),
                (76.0, 46.4, 63.0, 43.6),
            ),
            degrade(63, 30, 78, 46, "#4E4672", "#2A2440", "#1A1628"),
        )
        aile([(71.0, 38.0), (60.6, 32.0), (52.4, 19.6)], -1)
        # Poche en cœur, tendue à craquer
        poche = trace(
            (79.4, 27.0),
            (89.0, 20.6, 95.6, 29.4),
            (100.0, 40.0, 92.4, 49.0),
            (86.6, 55.6, 80.0, 53.0),
            (69.6, 48.6, 72.0, 37.0),
            (73.4, 29.6, 79.4, 27.0),
        )
        remplir(poche, radial(87, 32, 26, "#FFB29E", "#FF5E52", "#E22A3A", "#A2122E"))
        with decoupe(poche):
            for k in range(5):
                courbe(
                    80.0 + 1.6 * k,
                    26.0,
                    74.0 + 6.6 * k,
                    40.0,
                    81.0 + 0.8 * k,
                    54.0,
                    rgba("#8E0E2A", 90),
                    0.3,
                )
            halo(89, 33, 4.6, 6.4, "#FFFFFF", 190)
            alea = random.Random(5)
            for _ in range(26):
                ovale(
                    74.0 + alea.uniform(-1.4, 2.8),
                    alea.uniform(32, 48),
                    0.4,
                    0.5,
                    rgba("#5E0E26", 170),
                )
        # Tête renversée, bec posé sur le ballon
        membre([(74.4, 33.0), (75.0, 27.0), (78.0, 22.8)], (3.2, 2.4, 2.2), "#2A2440")
        ovale(79.0, 21.8, 3.4, 3.0, radial(78, 20.6, 5, "#5E5682", "#2A2440"))
        remplir(
            trace(
                (81.4, 19.6),
                (88.0, 19.0, 94.0, 21.6),
                (97.4, 23.6, 96.0, 26.6),
                (94.6, 24.6, 92.0, 24.4),
                (86.0, 23.6, 81.2, 24.2),
            ),
            degrade(0, 19, 0, 26, "#F2EEF2", "#A29EAE"),
        )
        courbe(82.0, 22.0, 88.0, 21.8, 94.4, 23.8, "#6E6A7E", 0.3)
        ovale(80.0, 21.0, 1.4, 1.5, "#FFFFFF")
        ovale(80.4, 21.0, 0.78, 0.94, "#14101E")
        ovale(80.7, 20.6, 0.26, 0.28, "#FFFFFF")

    def degonflee():
        """Celle qui a perdu son air, en zigzag comme un ballon lâché."""
        p = trace(
            (27.0, 19.0),
            (33.0, 23.6, 37.4, 19.6),
            (39.0, 15.0, 34.6, 15.0),
            (31.0, 17.0, 35.0, 20.6),
            (43.0, 23.0, 44.0, 14.0),
            (44.6, 8.6, 40.0, 7.8),
            ferme=False,
        )
        for k in range(20):
            q = p.pointAtPercent(k / 20)
            ovale(q.x(), q.y(), 0.32, 0.32, "#FFFFFF")
        for x, y, q in ((41.6, 8.2, 0.9), (43.4, 9.4, 1.2), (44.4, 11.6, 0.8)):
            ovale(x, y, q, 0.86 * q, rgba("#FFFFFF", 220))
        with repere(36.0, 7.4, 0.8, 8, -1):
            plume(-0.4, -0.6, -112, 6.6, 1.3, "#1E1A2E")
            for a in (166, 180):
                plume(-2.0, 0, a, 5.4, 0.7, "#1E1A2E")
            ovale(0, 0, 3.4, 1.9, "#2A2440")
            plume(0.2, 0.2, 104, 6.0, 1.3, "#2E2846")
            ovale(3.6, -1.0, 1.7, 1.6, "#2A2440")
            remplir(
                trace((4.8, -1.8), (7.4, -2.0, 9.0, -1.0), (7.0, -0.6, 4.8, -0.6)),
                "#D2CED6",
            )
            remplir(
                trace(
                    (3.0, 0.2),
                    (4.0, 3.0, 3.0, 5.4),
                    (4.6, 4.4, 5.6, 5.0),
                    (6.0, 2.0, 5.0, -0.2),
                ),
                "#E2303E",
            )
            ovale(4.0, -1.4, 0.8, 0.86, "#FFFFFF")
            ovale(4.1, -1.3, 0.3, 0.32, "#14101E")

    # 1.4 -- Le voilier --------------------------------------------------------

    def yacht():
        """Coque classique, grand-voile et cordages ; origine à la flottaison."""
        halo(0, 1.4, 31, 3.0, "#0A4E6E", 160)
        ligne(4.0, -8.0, 4.0, -51.0, "#8E5E3E", 1.0)
        ligne(3.7, -8.0, 3.7, -51.0, "#E2B27E", 0.3)
        voile = trace(
            (3.0, -50.0), (-9.0, -36.0, -19.6, -13.6), (-8.0, -11.4, 3.0, -13.0)
        )
        remplir(voile, degrade(-18, 0, 4, 0, "#FFFFFF", "#FFF6E2", "#F2D2B2"))
        with decoupe(voile):
            for k in range(6):
                courbe(
                    -22,
                    -16.0 - 6.4 * k,
                    -8,
                    -15.0 - 6.6 * k,
                    4,
                    -18.0 - 6.4 * k,
                    rgba("#B28E7E", 130),
                    0.22,
                )
            trait(
                trace((-22, -20.6), (-8, -19.6, 4, -22.0), ferme=False), "#E2304A", 1.6
            )
            trait(
                trace((-22, -17.6), (-8, -16.6, 4, -19.0), ferme=False), "#1E6EB2", 1.2
            )
        ligne(4.4, -12.4, -20.0, -13.0, "#A2704A", 0.8)
        ligne(4.0, -51.0, 26.0, -8.0, "#FFF6E2", 0.22)
        ligne(4.0, -51.0, -25.0, -7.4, "#FFF6E2", 0.22)
        remplir(
            trace((4.0, -51.4), (8.6, -53.0, 11.6, -50.6), (8.0, -50.0, 4.0, -48.8)),
            "#FFC62E",
        )

    def coque():
        c = trace(
            (-27.0, -8.0),
            (0, -4.6, 30.0, -9.8),
            (26.0, -1.0, 17.0, 2.4),
            (-6.0, 4.4, -20.0, 2.0),
            (-25.0, -1.0, -27.0, -8.0),
        )
        remplir(c, degrade(0, -9, 0, 3, "#FFFFFF", "#F2F6FA", "#A6C6DE"))
        with decoupe(c):
            trait(trace((-28, 1.4), (0, 3.4, 27, -1.4), ferme=False), "#1E3E7E", 2.4)
            courbe(-27, -6.0, 0, -2.6, 29, -7.8, "#E2304A", 0.7)
        for x in (-14.0, -8.0, -2.0):
            ovale(x, -1.6, 0.9, 0.7, "#2E4E7E")
        courbe(-27.0, -8.0, 0, -4.6, 30.0, -9.8, "#B2764A", 0.9)
        alea = random.Random(4)
        for k in range(12):  # moustache d'écume
            ovale(
                20.0 + 1.0 * k,
                3.4 - 0.1 * k + alea.uniform(-0.8, 0.4),
                alea.uniform(0.7, 1.5),
                alea.uniform(0.5, 0.9),
                "#FFFFFF",
            )
        trait(trace((-24, 3.6), (0, 6.0, 25, 2.6), ferme=False), "#FFFFFF", 1.0)
        for k in range(3):
            courbe(
                -24 - 4 * k,
                3.6 + 0.9 * k,
                -34 - 3 * k,
                3.6 + 1.6 * k,
                -40 - 2 * k,
                6.0 + 1.4 * k,
                rgba("#FFFFFF", 200),
                0.6,
            )

    def daim():
        """Le skipper, bois palmés et robe tachetée."""
        with repere(-15.0, -7.0):
            membre([(-1.0, -1.0), (-1.4, 1.0)], (2.0, 1.4), "#8E5A3E")
            for s in (-1, 1):  # bois
                with repere(1.0 * s - 0.4, -21.0, 1.0, 0, s):
                    trait(
                        trace((0.4, 0.4), (3.0, -1.6, 3.6, -5.0), ferme=False),
                        "#8E6246",
                        1.1,
                    )
                    courbe(1.4, -1.2, 0.4, -2.6, 0.8, -4.0, "#8E6246", 0.8)
                    bois = trace(
                        (2.8, -4.4),
                        (3.4, -8.0, 2.8, -11.0),
                        (3.4, -12.6, 4.2, -11.0),
                        (5.0, -13.0, 5.8, -10.8),
                        (7.2, -12.2, 7.4, -9.8),
                        (9.0, -10.4, 8.4, -8.2),
                        (9.8, -7.8, 8.2, -6.4),
                        (6.4, -5.0, 4.4, -4.0),
                    )
                    remplir(bois, degrade(2, -12, 8, -4, "#E2B682", "#A2724E"))
                    trait(bois, "#7E523A", 0.3)
            gilet = trace(
                (-4.4, 0.0),
                (-4.6, -8.0, -3.0, -13.4),
                (3.0, -13.4),
                (4.6, -8.0, 4.4, 0.0),
            )
            remplir(gilet, degrade(-4, 0, 4, 0, "#D28A56", "#B26A42"))
            remplir(
                trace((-1.6, 0.0), (-2.0, -7.0, 0, -12.0), (2.4, -7.0, 2.0, 0.0)),
                "#FFF0DA",
            )
            for x, y in (
                (-3.2, -9.4),
                (-3.4, -6.4),
                (-3.0, -3.4),
                (3.3, -8.4),
                (3.4, -4.6),
            ):
                ovale(x, y, 0.5, 0.42, "#FFFFFF")
            remplir(
                trace(
                    (-3.2, -13.6),
                    (0, -11.2, 3.2, -13.6),
                    (2.4, -11.4, 0, -10.2),
                    (-2.4, -11.4, -3.2, -13.6),
                ),
                "#1E3E7E",
            )
            for s in (-1, 1):
                with repere(2.8 * s, -19.4, 1.0, 14 * s, s):
                    remplir(
                        trace((0, -0.8), (3.0, -2.6, 5.0, -0.8), (3.0, 1.2, 0, 0.8)),
                        "#B26E46",
                    )
                    remplir(
                        trace(
                            (0.8, -0.4), (2.8, -1.6, 4.0, -0.7), (2.6, 0.5, 0.8, 0.3)
                        ),
                        "#F2C2A6",
                    )
            remplir(
                trace(
                    (-3.4, -19.6),
                    (-3.2, -23.0, 0, -23.0),
                    (3.2, -23.0, 3.4, -19.6),
                    (3.2, -16.0, 2.0, -13.6),
                    (0, -12.0, -2.0, -13.6),
                    (-3.2, -16.0, -3.4, -19.6),
                ),
                radial(-1, -21, 9, "#E2A272", "#C27A4E", "#9E5E40"),
            )
            ovale(0, -14.6, 2.0, 1.7, "#FFF0DA")
            ovale(0, -15.4, 1.1, 0.8, "#2E1E26")
            courbe(-1.2, -13.9, 0, -13.0, 1.2, -13.9, "#6E3A36", 0.3)
            for s in (-1, 1):
                ovale(1.7 * s, -18.6, 1.15, 1.25, "#FFFFFF")
                ovale(1.7 * s + 0.36, -18.6, 0.62, 0.8, "#1E1220")
                ovale(1.7 * s + 0.6, -19.0, 0.22, 0.24, "#FFFFFF")
            # Casquette de skipper
            remplir(
                trace((-3.4, -21.8), (-4.0, -25.4, 0, -25.6), (4.0, -25.4, 3.4, -21.8)),
                "#FFFFFF",
            )
            remplir(
                trace(
                    (-3.6, -22.6),
                    (0, -21.8, 3.6, -22.6),
                    (4.6, -21.0, 3.0, -20.8),
                    (0, -20.2, -3.6, -21.2),
                ),
                "#1E3E7E",
            )
            ovale(0, -23.4, 0.8, 0.8, "#FFC62E")
            # Roue
            trait(
                trace(
                    (9.6, -6.0),
                    (9.6, -8.2, 7.8, -8.2),
                    (6.0, -8.2, 6.0, -6.0),
                    (6.0, -3.8, 7.8, -3.8),
                    (9.6, -3.8, 9.6, -6.0),
                ),
                "#8E5636",
                0.7,
            )
            for k in range(8):
                a = math.radians(45 * k)
                ligne(
                    7.8,
                    -6.0,
                    7.8 + 2.7 * math.cos(a),
                    -6.0 + 3.2 * math.sin(a),
                    "#8E5636",
                    0.4,
                )
            membre(
                [(3.4, -11.6), (6.0, -10.6), (7.4, -8.4)], (1.5, 1.2, 1.0), "#C27A4E"
            )
            membre(
                [(-3.4, -11.6), (1.0, -7.4), (6.2, -6.0)], (1.5, 1.2, 1.0), "#D28A56"
            )

    def ananas():
        """Ananas noir couronné, lunettes de soleil, en passager."""
        with repere(14.6, -8.4, 1.06, 6):
            for k in range(9):
                a = -90 + 17 * (k - 4)
                plume(
                    0.12 * (k - 4),
                    -9.6,
                    a,
                    5.6 - 0.24 * abs(k - 4),
                    0.95,
                    ("#2E8E5E", "#5EBE6E")[k % 2],
                )
            fruit = trace(
                (-3.6, -4.8),
                (-3.6, -10.4, 0, -10.4),
                (3.6, -10.4, 3.6, -4.8),
                (3.6, 1.0, 0, 1.0),
                (-3.6, 1.0, -3.6, -4.8),
            )
            remplir(fruit, radial(-1, -7, 9, "#8EA24E", "#4E6E42", "#2A4236"))
            with decoupe(fruit):
                for k in range(-6, 7):
                    ligne(1.5 * k - 6, 2, 1.5 * k + 6, -12, "#22362E", 0.34)
                    ligne(1.5 * k + 6, 2, 1.5 * k - 6, -12, "#22362E", 0.34)
                for j in range(9):
                    for k in range(-3, 4):
                        ovale(
                            1.5 * k + 0.75 * (j % 2),
                            -10.2 + 1.36 * j,
                            0.24,
                            0.24,
                            "#F2C24E",
                        )
            remplir(
                trace(
                    (-3.4, -6.8),
                    (-0.4, -6.8),
                    (-0.6, -5.0, -1.9, -4.8),
                    (-3.2, -5.0, -3.4, -6.8),
                ),
                "#1E1A2E",
            )
            remplir(
                trace(
                    (0.4, -6.8),
                    (3.4, -6.8),
                    (3.2, -5.0, 1.9, -4.8),
                    (0.6, -5.0, 0.4, -6.8),
                ),
                "#1E1A2E",
            )
            ligne(-3.6, -6.8, 3.6, -6.8, "#1E1A2E", 0.5)
            for u in (-2.8, 1.0):
                ligne(u, -6.3, u + 0.7, -5.6, "#FFFFFF", 0.24)
            courbe(-1.4, -2.6, 0, -1.4, 1.4, -2.6, "#FFF2C2", 0.44)
            remplir(
                trace(
                    (-3.0, -10.0),
                    (-3.4, -13.4),
                    (-1.6, -11.8),
                    (0, -14.0),
                    (1.6, -11.8),
                    (3.4, -13.4),
                    (3.0, -10.0),
                ),
                degrade(0, -14, 0, -10, "#FFE67E", "#F2A92E"),
            )
            for u in (-1.6, 0, 1.6):
                ovale(u, -10.8, 0.36, 0.36, "#E2304A")

    def cordages():
        """De l'étrave au harnais de l'oiseau."""
        for a, b in (((73.4, 71.2), (73.0, 45.0)), ((73.4, 71.2), (84.0, 53.8))):
            courbe(
                *a,
                0.5 * (a[0] + b[0]) + 1.2,
                0.5 * (a[1] + b[1]) + 1.0,
                *b,
                "#FFF6E2",
                0.36
            )
        trait(
            trace((71.8, 37.0), (80.0, 41.4, 97.4, 36.0), ferme=False), "#FFF6E2", 0.6
        )
        trait(
            trace((74.6, 47.6), (76.0, 41.0, 74.0, 33.4), ferme=False), "#FFF6E2", 0.6
        )

    def plage():
        """Sable rose de Barbuda, coquillages et plant d'ananas."""
        p = trace((26, 94), (44, 88.6, 64, 88.8), (84, 86.0, 104, 87.6), (104, 95))
        trait(
            trace((24, 93.4), (44, 87.8, 64, 88.0), (84, 85.2, 104, 86.8), ferme=False),
            rgba("#FFFFFF", 220),
            1.1,
        )
        remplir(p, degrade(0, 86, 0, 93, "#FFD6D2", "#FFAEB6"))
        with decoupe(p):
            alea = random.Random(2)
            for _ in range(nombre(150)):
                ovale(
                    alea.uniform(26, 101),
                    alea.uniform(86, 93),
                    0.16,
                    0.12,
                    alea.choice(("#FFFFFF", "#E26E8E", "#FF8E9E")),
                )
        for x, y, a in ((62.0, 91.0, 0), (71.4, 90.2, 40)):
            with repere(x, y, 1.0, a):
                for k in range(5):
                    remplir(
                        trace((0, 1.0), (-1.5 + 0.6 * k, -1.2), (-0.9 + 0.6 * k, -1.2)),
                        ("#FFF2E2", "#FF9E8E")[k % 2],
                    )
        with repere(90.0, 91.6):
            for k in range(9):
                plume(
                    0,
                    0,
                    -168 + 19.5 * k,
                    8.4,
                    1.0,
                    ("#2E7E56", "#5EAE5E")[k % 2],
                    "#C2E29E",
                )
            for k in range(5):
                plume(0, -7.0, -130 + 20 * k, 2.8, 0.5, "#4EAE5E")
            ovale(0, -4.8, 1.9, 2.6, radial(-0.4, -5.6, 3.4, "#7E9246", "#2E4A3A"))
            for k in range(9):
                ovale(
                    -1.1 + 1.1 * (k % 3), -6.4 + 1.5 * (k // 3), 0.26, 0.26, "#F2C24E"
                )

    # 1.5 -- Frise et drapeau --------------------------------------------------

    def frise():
        """Madras du costume national."""
        painter.fillRect(QRectF(-1, 92.9, 102, 8), QColor("#F2A92E"))
        for k in range(12):
            x = 9.0 * k - 2.0
            for u, l, c in (
                (0.0, 2.4, "#D2283E"),
                (3.2, 0.7, "#1E6E4E"),
                (4.6, 0.7, "#1E6E4E"),
                (6.4, 1.2, "#FFF2CE"),
            ):
                painter.fillRect(QRectF(x + u, 92.9, l, 8), QColor(rgba(c, 190)))
        for y, l, c in (
            (93.6, 1.4, "#D2283E"),
            (95.8, 0.5, "#1E6E4E"),
            (96.8, 0.5, "#1E6E4E"),
            (98.2, 1.0, "#FFF2CE"),
        ):
            painter.fillRect(QRectF(-1, y, 102, l), QColor(rgba(c, 170)))
        ligne(-1, 92.9, 101, 92.9, "#FFF2CE", 0.7)

    def drapeau():
        h = 12.4
        l = 1.5 * h
        with cadre_drapeau(l, h):
            remplir(rect(0, 0, l, h), "#CE1126")
            v = trace((0, 0), (l, 0), (l / 2, h))
            with decoupe(v):
                remplir(rect(0, 0, l, 0.44 * h), "#000000")
                with decoupe(rect(0, 0, l, 0.44 * h)):
                    remplir(etoile(l / 2, 0.44 * h, 3.9, 0.56, 16), "#FCD116")
                remplir(rect(0, 0.44 * h, l, 0.24 * h), "#0072C6")
                remplir(rect(0, 0.68 * h, l, 0.34 * h), "#FFFFFF")

    # 1.6 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        collines()
        arsenal()
        degonflee()
        with repere(44.0, 80.6, 1.0, -3):
            yacht()
            daim()
            ananas()
            coque()
        fregate()
        cordages()
        plage()
        mangrove()
        assombrir_bords("#0E3E5E", 40)
        frise()
        drapeau()
    finally:
        painter.restore()
