################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.250 – Îles mineures éloignées des États-Unis                             #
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


def draw_united_states_minor_outlying_isl_icon(
    painter: QPainter, centre: QPointF, taille: float
):
    """
    Au-dessus de l'atoll de Midway vole Wisdom, femelle albatros de Laysan baguée en 1956 et
    plus vieil oiseau sauvage connu. À ses côtés, l'Electra d'Amelia Earhart, disparue en 1937
    en cherchant l'île Howland : la rencontre qu'on aurait aimé voir. En bas, la piste et la
    balise Earhart ; frise en bordure de carte marine.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (30.0, 20.0)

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

    # 1.2 -- Le Pacifique vu du ciel -------------------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 36),
            degrade(0, 0, 0, 34, "#3E5EC2", "#A28EDE", "#FFB2B2", "#FFE2A8"),
        )
        x, y = SOLEIL
        rayons(x, y, 26, 100, "#FFF6D2", 95)
        halo(x, y, 26, 22, "#FFF2B2", 240)
        ovale(x, y, 6.8, 6.8, "#FFFBE2")
        alea = random.Random(1956)
        for cx, cy, l, h in (
            (8.0, 31.6, 11.0, 6.0),
            (52.0, 32.6, 12.0, 5.2),
            (90.0, 32.4, 14.0, 7.4),
            (30.0, 33.6, 9.0, 3.4),
            (71.0, 33.6, 9.0, 3.6),
        ):
            nuage(cx, cy, l, h, "#FFFFFF", "#FFD2C2", "#B28ECE", alea, 34)

    def ocean():
        alea = random.Random(1937)
        mer = trace((-1, 34.6), (50, 32.0, 101, 34.6), (101, 101), (-1, 101))
        remplir(mer, degrade(0, 33, 0, 93, "#7EC2DE", "#2E86CE", "#0E52A8", "#0A2E7E"))
        with decoupe(mer):
            halo(30, 34, 16, 14, "#FFF2C2", 170)
            for _ in range(nombre(230)):
                t = alea.random()
                x, y = alea.uniform(-1, 101), 35 + 58 * t**1.2
                l = 0.4 + 2.2 * t
                courbe(
                    x - l,
                    y,
                    x,
                    y - 0.24 * l,
                    x + l,
                    y,
                    rgba(alea.choice(("#FFFFFF", "#8ED2F2", "#0A3E92")), 100),
                    0.12 + 0.2 * t,
                )

    def anneau(k):
        """Récif de l'atoll, à l'échelle k."""
        x, y = 64.6, 74.6
        p = (
            (-33, 1),
            (-30, -9),
            (-17, -14.6),
            (0, -16.4),
            (17, -14.6),
            (30, -8.6),
            (33.6, 1.6),
            (27, 11.4),
            (11, 15.4),
            (-8, 15.0),
            (-24, 10.6),
        )
        pts = lisser([(x + k * a, y + k * b) for a, b in (*p, p[0])], 8)
        return trace(*pts)

    def ilot(x, y, l, h, graine):
        alea = random.Random(graine)
        remplir(
            trace(
                (x - l, y + 0.4),
                (x - 0.7 * l, y - 1.1 * h, x, y - h),
                (x + 0.8 * l, y - 1.1 * h, x + l, y),
                (x + 0.7 * l, y + 1.2 * h, x, y + h),
                (x - 0.8 * l, y + 1.1 * h, x - l, y + 0.4),
            ),
            "#FFF2CE",
        )
        remplir(
            trace(
                (x - 0.86 * l, y + 0.2),
                (x - 0.6 * l, y - 0.86 * h, x, y - 0.78 * h),
                (x + 0.7 * l, y - 0.86 * h, x + 0.86 * l, y),
                (x + 0.6 * l, y + 0.9 * h, x, y + 0.74 * h),
                (x - 0.7 * l, y + 0.86 * h, x - 0.86 * l, y + 0.2),
            ),
            "#6EB25E",
        )
        for _ in range(nombre(5 * l)):
            a, d = alea.uniform(0, math.tau), math.sqrt(alea.random())
            ovale(
                x + 0.78 * l * d * math.cos(a),
                y + 0.62 * h * d * math.sin(a),
                0.7,
                0.5,
                alea.choice(("#3E8E4E", "#8ECE6E", "#2E7A4E")),
            )

    def atoll():
        """Lagon, barrière de corail, piste et balise."""
        alea = random.Random(28)
        remplir(anneau(1.10), rgba("#2E9ED2", 130))
        trait(anneau(1.03), "#FFFFFF", 1.6)
        remplir(anneau(1.0), degrade(0, 58, 0, 90, "#5EE2D2", "#2ECAD2", "#1EA2CE"))
        trait(anneau(0.955), rgba("#FFE8B2", 220), 1.5)
        with decoupe(anneau(0.92)):
            for _ in range(nombre(60)):  # patates de corail
                x, y = alea.uniform(32, 95), alea.uniform(59, 89)
                ovale(
                    x,
                    y,
                    alea.uniform(0.8, 3.0),
                    alea.uniform(0.4, 1.1),
                    rgba(alea.choice(("#A2F2DE", "#1E8EBE", "#FFE8B2")), 110),
                )
            for k in range(5):
                courbe(
                    38,
                    64 + 5 * k,
                    62,
                    61 + 5.4 * k,
                    90,
                    65 + 5 * k,
                    rgba("#FFFFFF", 90),
                    0.24,
                )
        ilot(56.0, 80.0, 15.0, 5.4, 4)
        ilot(83.0, 76.4, 8.4, 3.0, 9)
        with decoupe(rect(0, 50, 100, 43)):
            remplir(
                trace((44.4, 82.6), (45.6, 84.0), (68.6, 78.4), (67.4, 77.0)), "#8E92A6"
            )
            for k in range(9):
                t = 0.06 + 0.1 * k
                ligne(
                    45 + 23 * t,
                    83.3 - 5.6 * t,
                    45 + 23 * (t + 0.05),
                    83.3 - 5.6 * (t + 0.05),
                    "#FFFFFF",
                    0.34,
                )
        # Balise Earhart
        halo(84.4, 76.2, 3.6, 0.8, "#1E4E4E", 170)
        remplir(
            trace((81.8, 76.2), (82.5, 66.8), (85.9, 66.8), (86.6, 76.2)),
            degrade(81.8, 0, 86.6, 0, "#FFFFFF", "#F2F2F6", "#A8B2CE"),
        )
        remplir(
            trace((82.05, 73.0), (82.28, 69.8), (86.12, 69.8), (86.35, 73.0)),
            degrade(81.8, 0, 86.6, 0, "#F2584E", "#D22E3A", "#8E1E36"),
        )
        remplir(rect(82.0, 66.0, 4.4, 1.0), "#FFFFFF")
        remplir(trace((82.6, 66.2), (84.2, 63.4), (85.8, 66.2)), "#D22E3A")

    # 1.3 -- Deux voyageuses ---------------------------------------------------

    def compagnons():
        """Albatros de l'escorte, au loin."""
        for x, y, e, a in (
            (9.0, 43.0, 0.62, -8),
            (18.0, 38.4, 0.44, 6),
            (50.0, 44.8, 0.5, -4),
        ):
            with repere(x, y, e, a):
                for s in (-1, 1):
                    remplir(
                        trace(
                            (0, -0.8),
                            (4 * s, -4.4, 9.6 * s, -3.0),
                            (5 * s, -2.4, 0, 1.0),
                        ),
                        "#3E3A4E",
                    )
                    remplir(
                        trace(
                            (0, 0.0),
                            (4 * s, -2.8, 7.6 * s, -2.7),
                            (4 * s, -1.8, 0, 1.1),
                        ),
                        "#FFFFFF",
                    )
                remplir(
                    trace(
                        (-3.4, 0.4),
                        (0, -1.6, 3.4, -0.6),
                        (4.6, -0.2),
                        (3.0, 1.0, 0, 1.6),
                        (-3.4, 0.4),
                    ),
                    "#FFFFFF",
                )

    def electra(x, y, e):
        """Lockheed Electra 10E argenté, cap vers la droite."""
        clair, metal, acier, nuit, rouge = (
            "#FFFFFF",
            "#D2DAE8",
            "#8E9ABA",
            "#4E587E",
            "#E2482E",
        )
        with repere(x, y, e, -7):
            # Aile et dérive du second plan
            remplir(
                trace((4, -3.6), (13, -14.0), (17.6, -14.4), (15.0, -3.0)),
                degrade(0, -14, 0, -3, acier, "#C2CCDE"),
            )
            ligne(13.4, -13.8, 17.4, -14.2, rouge, 0.8)
            moteur_loin = QPainterPath()
            moteur_loin.addRoundedRect(QRectF(9.4, -9.6, 8.4, 4.6), 2, 2)
            remplir(moteur_loin, degrade(0, -9.6, 0, -5, metal, acier))
            ovale(18.8, -7.3, 0.9, 5.0, rgba("#FFFFFF", 110))
            remplir(
                trace(
                    (-24.4, -3.4),
                    (-29.0, -11.0, -25.4, -12.4),
                    (-21.0, -12.0, -20.6, -4.0),
                ),
                degrade(0, -12, 0, -3, acier, metal),
            )
            # Fuselage
            fuselage = trace(
                (28.4, -0.6),
                (27.0, -5.4, 19.0, -6.2),
                (14.0, -9.0, 7.6, -9.0),
                (-8.0, -8.0, -26.6, -4.0),
                (-28.4, -2.8, -26.4, -1.6),
                (-10.0, 5.6, 8.0, 5.6),
                (24.0, 5.4, 28.4, -0.6),
            )
            remplir(
                fuselage, degrade(0, -9, 0, 6, clair, metal, "#F2F6FC", acier, nuit)
            )
            with decoupe(fuselage):
                for k in range(9):
                    ligne(-24 + 5.4 * k, -10, -24.6 + 5.4 * k, 8, rgba(nuit, 60), 0.18)
                remplir(
                    trace(
                        (-30, -1.4),
                        (4, 0.0),
                        (30, -1.4),
                        (30, -0.5),
                        (4, 1.0),
                        (-30, -0.5),
                    ),
                    rouge,
                )
            for k in range(5):
                hublot = QPainterPath()
                hublot.addRoundedRect(
                    QRectF(-14.6 + 3.7 * k, -4.8 - 0.16 * k, 2.5, 2.3), 0.8, 0.8
                )
                trait(hublot, clair, 0.5)
                remplir(hublot, "#2E4E8E")
            # Cockpit et pilote
            vitre = trace(
                (9.0, -8.6),
                (11.6, -13.4, 16.4, -12.6),
                (20.4, -11.2, 21.4, -5.8),
                (14.0, -4.0, 9.0, -5.4),
            )
            remplir(vitre, degrade(0, -13, 0, -5, "#A2DEF2", "#4E8EC2"))
            with decoupe(
                trace(
                    (6, -30), (30, -30), (21.4, -5.8), (14.0, -4.0, 9.0, -5.4), (6, -5)
                )
            ):
                buste = trace(
                    (10.6, -4), (10.6, -8.2, 14.4, -8.4), (18.6, -8.2, 18.8, -4)
                )
                remplir(buste, "#7E4A2E")
                remplir(
                    trace((12.4, -8.2), (15.0, -6.4), (17.4, -8.4), (15.0, -9.4)),
                    "#FFF6EA",
                )
                with repere(15.0, -12.4, 0.98, 4):
                    remplir(
                        trace(
                            (-4.4, 1.0),
                            (-4.8, -4.8, 0, -4.9),
                            (4.4, -4.8, 4.3, -0.4),
                            (2.6, 2.4),
                            (-3.4, 3.0),
                        ),
                        "#8E5A36",
                    )
                    remplir(
                        trace(
                            (-2.6, -2.8),
                            (0.8, -4.0, 3.8, -2.2),
                            (4.6, 1.0, 2.8, 2.8),
                            (0.6, 4.4, -1.6, 2.8),
                            (-3.0, 0.6, -2.6, -2.8),
                        ),
                        degrade(-3, 0, 4, 0, "#E8AE88", "#FFDCC2"),
                    )
                    for k in range(6):
                        remplir(
                            trace(
                                (-3.6 + 1.2 * k, -3.8),
                                (-2.6 + 1.2 * k, -1.2 + 0.4 * (k % 2)),
                                (-1.8 + 1.2 * k, -3.8),
                            ),
                            "#A86E42",
                        )
                    for px in (0.2, 2.8):
                        ovale(px, 0.1, 0.42, 0.6, "#2E2230")
                    courbe(-0.2, 1.8, 1.6, 3.4, 3.2, 1.6, "#A83E42", 0.42)
                    trait(
                        trace((-4.4, -3.0), (0, -5.8, 4.2, -3.2), ferme=False),
                        "#5E3A2A",
                        1.0,
                    )
                    for px in (-1.0, 2.0):
                        ovale(px, -4.0, 1.5, 1.2, "#5E3A2A")
                        ovale(px, -4.0, 1.05, 0.8, "#BEECF6")
                bras = ruban(
                    lisser([(18.2, -8.0), (21.4, -11.4), (21.2, -15.6)], 8),
                    (1.3, 1.1, 0.8),
                )
                remplir(bras, "#7E4A2E")
                for a in (-36, -12, 12, 36):
                    with repere(21.2, -16.2, 1, a):
                        ligne(0, 0, 0, -2.0, "#FFDCC2", 0.72)
                ovale(21.2, -16.2, 1.05, 1.05, "#FFDCC2")
            echarpe = ruban(
                lisser([(12.0, -9.0), (7.0, -11.6), (3.0, -10.0), (-2.4, -12.4)], 9),
                (0.9, 1.3, 1.2, 0.6),
            )
            remplir(echarpe, degrade(0, -13, 0, -9, "#FFFFFF", "#E2DCE8"))
            ligne(9.2, -5.4, 21.2, -5.8, clair, 0.7)
            # Aile, moteur et empennage du premier plan
            remplir(
                trace((15.4, 1.6), (4.6, 1.4), (-15.4, 17.0), (-9.6, 19.2)),
                degrade(0, 1, 0, 19, clair, metal, acier),
            )
            remplir(
                trace((15.4, 1.6), (13.0, 1.55), (-11.4, 18.5), (-9.6, 19.2)), rouge
            )
            with repere(-1.6, 9.8, 1, -40):
                for k, signe in enumerate(
                    (
                        ((0, 4), (0, 0), (2, 4), (2, 0)),
                        ((0, 4), (0, 0), (1.7, 0.2), (1.9, 1.2), (0, 2), (2, 4)),
                    )
                ):
                    trait(
                        trace(
                            *[
                                (-5.6 + 3.4 * k + 0.8 * a, -1.4 + 0.7 * b)
                                for a, b in signe
                            ],
                            ferme=False
                        ),
                        nuit,
                        0.5,
                    )
            nacelle = trace(
                (-1.0, 5.6),
                (0, 2.2, 8.0, 2.6),
                (15.6, 2.8, 15.8, 6.6),
                (15.6, 10.4, 8.0, 10.2),
                (0.4, 9.6, -1.0, 5.6),
            )
            remplir(
                nacelle, degrade(0, 2, 0, 10.4, clair, metal, "#F2F6FC", acier, nuit)
            )
            ovale(14.6, 6.5, 1.8, 3.9, nuit)
            for k in range(8):
                a = math.tau * k / 8
                ovale(
                    14.8 + 0.9 * math.cos(a), 6.5 + 2.4 * math.sin(a), 0.46, 0.74, metal
                )
            ovale(17.6, 6.5, 1.5, 7.6, rgba("#FFFFFF", 90))
            for a in (18, 138, 258):
                with repere(17.6, 6.5, 1, a):
                    remplir(
                        trace((-0.3, 0), (-0.9, -4.0, -0.2, -7.0), (0.7, -4.0, 0.3, 0)),
                        rgba("#5E6480", 170),
                    )
            remplir(
                trace((16.2, 5.2), (19.8, 5.6, 19.8, 6.5), (19.8, 7.4, 16.2, 7.8)),
                rouge,
            )
            remplir(
                trace((-19.0, -2.6), (-26.0, -2.4), (-31.6, 1.8), (-25.6, 2.6)),
                degrade(0, -3, 0, 3, clair, acier),
            )
            derive = trace(
                (-23.6, 3.8),
                (-31.4, 3.0, -33.2, -2.0),
                (-34.2, -8.4, -30.0, -9.0),
                (-25.6, -9.0, -24.4, -2.6),
                (-23.4, 1.0, -23.6, 3.8),
            )
            remplir(derive, degrade(-34, 0, -23, 0, clair, metal, acier))
            remplir(
                trace(
                    (-30.0, -9.0),
                    (-25.6, -9.0, -24.4, -2.6),
                    (-25.8, -2.4),
                    (-26.8, -7.0, -30.4, -7.6),
                ),
                rouge,
            )

    def wisdom(x, y, e):
        """Femelle albatros de Laysan, ailes grand ouvertes, bague rouge à la patte."""
        blanc, gris, brun, nuit = "#FFFFFF", "#D2D6E6", "#5E5260", "#2E2834"
        with repere(x, y, e, -10):

            def aile(axe, largeurs, dessous):
                pts = lisser(axe, 14)
                n = len(pts) - 1
                for k in range(26):  # rémiges
                    t = 0.10 + 0.9 * k / 25
                    px, py = pts[int(n * t)]
                    qx, qy = pts[max(0, int(n * t) - 3)]
                    a = math.degrees(math.atan2(py - qy, px - qx))
                    s = 1 if dessous else -1
                    plume(
                        px,
                        py,
                        a + s * (96 - 84 * t**2.4),
                        9.4 - 2.6 * t,
                        1.5,
                        nuit if k % 2 else brun,
                        "#8E7E8E",
                    )
                bras = ruban(pts, largeurs)
                bras.addEllipse(
                    QPointF(*axe[0]), 1.04 * largeurs[0], 0.96 * largeurs[0]
                )
                bras.setFillRule(Qt.FillRule.WindingFill)
                remplir(
                    bras,
                    degrade(axe[0][0], axe[0][1], axe[-1][0], axe[-1][1], brun, nuit),
                )
                for k in range(13):  # couvertures
                    t = 0.06 + 0.066 * k
                    px, py = pts[int(n * t)]
                    qx, qy = pts[max(0, int(n * t) - 3)]
                    a = (
                        math.degrees(math.atan2(py - qy, px - qx))
                        if n * t >= 1
                        else (90 if dessous else -90)
                    )
                    plume(
                        px,
                        py,
                        a + (92 if dessous else -92),
                        4.8 - 2.2 * t,
                        1.3,
                        mix(brun, "#8E7E8E", 0.22 + 0.24 * (k % 2)),
                        None,
                    )

            # Aile du second plan, levée
            aile(
                [(3, -3), (6.4, -15), (5.4, -26), (-2, -36)],
                (3.8, 3.0, 2.2, 0.6),
                False,
            )
            # Queue et pattes
            for k in range(5):
                plume(
                    -15.0,
                    0.6 - 0.4 * k,
                    168 + 7 * k,
                    7.0,
                    1.4,
                    nuit if k % 2 else brun,
                    "#8E7E8E",
                )
            for yy in (4.2, 5.4):
                trait(
                    trace(
                        (-8.0, yy - 0.6),
                        (-14.0, yy + 1.4),
                        (-18.6, yy + 0.6),
                        ferme=False,
                    ),
                    "#D29EA2",
                    0.9,
                )
                remplir(
                    trace(
                        (-18.0, yy + 0.2),
                        (-22.6, yy - 1.0),
                        (-23.0, yy + 1.6),
                        (-18.0, yy + 1.4),
                    ),
                    "#E2B2B2",
                )
            remplir(rect(-14.2, 5.2, 2.2, 2.0), "#E2283E")
            corps = trace(
                (-17.0, 0.6),
                (-10.0, -6.4, 2.0, -7.0),
                (9.0, -7.4, 12.0, -10.6),
                (16.6, -14.6, 21.4, -12.2),
                (25.4, -9.6, 23.0, -5.4),
                (20.0, -1.2, 14.0, 2.6),
                (6.0, 8.0, -4.0, 6.4),
                (-11.0, 5.0, -17.0, 0.6),
            )
            remplir(corps, degrade(0, -13, 0, 8, blanc, blanc, "#F2F2FA", gris))
            with decoupe(corps):
                remplir(
                    trace(
                        (-18, 0),
                        (-9, -8.6, 6, -9.0),
                        (9.0, -7.0, 7.0, -3.4),
                        (2.0, 1.4, -4.0, 0.6),
                        (-11, 0.8, -18, 0),
                    ),
                    degrade(-17, 0, 9, 0, nuit, brun, brun),
                )
            # Aile du premier plan, abaissée
            aile(
                [(1.0, -1.6), (2.4, 9.0), (-3.6, 20.4), (-15, 30.0)],
                (4.6, 3.6, 2.6, 0.6),
                True,
            )
            # Tête, masque sombre et bec rose
            halo(19.8, -8.2, 3.4, 2.4, "#6E6676", 190)
            bec = trace(
                (22.4, -10.8),
                (28.0, -9.6, 32.6, -6.4),
                (33.6, -4.6, 32.0, -3.8),
                (31.2, -5.6),
                (27.0, -5.2, 22.6, -6.0),
            )
            remplir(bec, degrade(22, 0, 34, 0, "#F2B2A2", "#F2C29E", "#A8848E"))
            courbe(22.6, -7.6, 27.0, -7.0, 31.4, -5.4, "#A85E5E", 0.32)
            courbe(20.4, -5.6, 22.0, -4.6, 24.0, -5.6, "#A85E5E", 0.4)
            ovale(19.9, -8.8, 1.35, 1.35, "#1A1420")
            ovale(20.3, -9.3, 0.48, 0.48, blanc)
            for k in range(3):  # rides du grand âge
                courbe(
                    17.0 - 0.3 * k,
                    -9.6 + 0.9 * k,
                    16.0 - 0.3 * k,
                    -8.6 + 0.9 * k,
                    17.0 - 0.1 * k,
                    -7.4 + 0.9 * k,
                    "#A8A2B6",
                    0.26,
                )
            # Lunettes d'aviatrice relevées et foulard
            trait(
                trace((12.6, -11.0), (15.4, -13.2, 17.0, -13.0), ferme=False),
                "#6E3E2A",
                1.0,
            )
            for px, py in ((17.4, -13.4), (20.4, -12.8)):
                ovale(px, py, 1.75, 1.5, "#C28E3E")
                ovale(px, py, 1.25, 1.05, "#A2E2F2")
                ovale(px - 0.4, py - 0.3, 0.4, 0.3, blanc)
            rouge = "#E2383E"
            flot = ruban(
                lisser([(11.6, -7.0), (5.0, -11.6), (-1.0, -10.2), (-7.4, -13.6)], 10),
                (1.2, 1.7, 1.6, 0.8),
            )
            remplir(flot, degrade(-7, 0, 12, 0, "#FF6E5E", rouge))
            remplir(
                ruban(
                    lisser([(11.0, -10.8), (13.6, -5.6), (15.6, 1.6)], 9),
                    (1.5, 1.7, 1.5),
                ),
                degrade(0, -11, 0, 2, "#FF6E5E", rouge, "#A81E36"),
            )

    def frise():
        """Bordure graduée de carte marine."""
        remplir(rect(-1, 93.2, 102, 8), "#FFF6DE")
        for j, y in enumerate((93.9, 98.9)):
            for k in range(27):
                if (k + j) % 2:
                    remplir(rect(-1 + 3.9 * k, y, 3.9, 1.0), "#1E2E5E")
            for d in (0, 1.0):
                ligne(-1, y + d, 101, y + d, "#1E2E5E", 0.16)
        for k in range(9):  # roses des vents et avions de papier
            x = 0.5 + 12.4 * k
            for a in range(4):
                with repere(x, 96.9, 1, 90 * a):
                    remplir(trace((0, -1.75), (0.44, -0.44), (0, 0)), "#D2283A")
                    remplir(trace((0, -1.75), (-0.44, -0.44), (0, 0)), "#1E2E5E")
            for d in range(4):
                ligne(
                    x + 2.6 + 1.0 * d,
                    97.2 - 0.3 * d,
                    x + 3.1 + 1.0 * d,
                    97.05 - 0.3 * d,
                    "#1E2E5E",
                    0.24,
                )
            remplir(
                trace(
                    (x + 9.6, 95.6), (x + 6.6, 96.5), (x + 7.7, 96.8), (x + 8.0, 98.0)
                ),
                "#2E8ED2",
            )
        remplir(rect(-1, 92.9, 102, 0.8), "#1E2E5E")

    def drapeau():
        """Drapeau des États-Unis, seul officiel sur ces îles."""
        h = 12.0
        l = 1.9 * h
        with cadre_drapeau(l, h):
            for k in range(13):
                remplir(
                    rect(0, k * h / 13, l, h / 13 + 0.04),
                    "#FFFFFF" if k % 2 else "#BF0A30",
                )
            remplir(rect(0, 0, 0.76 * h, 7 * h / 13), "#00205B")
            for j in range(9):
                for k in range(6 - j % 2):
                    remplir(
                        etoile(
                            (0.063 + 0.126 * k + 0.063 * (j % 2)) * h,
                            0.054 * (j + 1) * h,
                            0.031 * h,
                        ),
                        "#FFFFFF",
                    )

    # 1.4 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        ocean()
        atoll()
        compagnons()
        electra(69.4, 24.0, 0.92)
        wisdom(31.6, 56.0, 1.04)
        assombrir_bords("#1E1E5E", 70)
        frise()
        drapeau()
    finally:
        painter.restore()
