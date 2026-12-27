################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.093 – Grenade                                                            #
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


def draw_grenada_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    Sous la mer de Grenade, dans le premier parc de sculptures sous-marin du monde :
    la ronde d'enfants de béton, main dans la main, que coraux et éponges colorient
    peu à peu. Une tortue luth, un plongeur, un hippocampe et des noix de muscade
    ouvertes sur leur macis rouge, reprises dans la frise.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (46.0, 2.0)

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

    # 1.2 -- Mer ---------------------------------------------------------------

    def mer():
        alea = random.Random(2006)
        painter.fillRect(
            QRectF(0, 0, 100, 100),
            degrade(0, 0, 0, 94, "#C8FBEA", "#4EDCDC", "#16A8CC", "#0E72AE", "#123E86"),
        )
        halo(*SOLEIL, 62, 46, "#FFFFE2", 245)
        for k in range(17):  # faisceaux
            x = -14 + 7.6 * k + alea.uniform(-2, 2)
            l, d = alea.uniform(1.0, 3.2), (x - SOLEIL[0]) * 0.75
            remplir(
                trace(
                    (x - 0.5 * l, -1),
                    (x + 0.5 * l, -1),
                    (x + d + 2.1 * l, 82),
                    (x + d - 2.1 * l, 82),
                ),
                degrade(0, 0, 0, 80, rgba("#FFFFE8", 130), rgba("#FFFFE8", 0)),
            )
        for _ in range(nombre(75)):  # surface vue d'en dessous
            x, y = alea.uniform(-2, 100), alea.uniform(-0.4, 7.4)
            l = alea.uniform(3, 9) * (1.1 - y / 12)
            courbe(
                x,
                y,
                x + l / 2,
                y + alea.uniform(-1.2, 1.2),
                x + l,
                y + alea.uniform(-0.5, 0.5),
                rgba("#FFFFFF", 190 - 16 * y),
                alea.uniform(0.24, 0.6),
            )
        for x, y, rx, ry in (
            (12, 60, 22, 5),
            (88, 57, 24, 6),
            (54, 55, 24, 4),
        ):  # reliefs lointains
            halo(x, y, rx, ry, "#0E5E9E", 170)

    def barque(x, y, e):
        """Coque et nageurs vus d'en dessous."""
        with repere(x, y, e):
            remplir(
                trace((-10, -1.6), (-9, 1.8, -3, 2.0), (5.6, 2.2, 11, -1.6)),
                degrade(0, -1.6, 0, 2.2, "#FFC23E", "#E2503E", "#8E1E3E"),
            )
            ligne(-7.6, 0.8, 7.8, 0.8, "#FFFFFF", 0.4)
            remplir(trace((-8.8, 0.4), (-10.2, 2.8), (-8.0, 2.0)), "#5E1E3E")
            for k in range(6):
                halo(-13 - 2.2 * k, 0.4, 2.4, 1.2, "#FFFFFF", 200 - 25 * k)

    # 1.3 -- Fond de sable -----------------------------------------------------

    def fond():
        alea = random.Random(70)
        for contour, c1, c2 in (
            (
                trace(
                    (-2, 90),
                    (-2, 62),
                    (14, 57.6, 30, 61.6),
                    (52, 65, 72, 60.8),
                    (88, 57.0, 102, 61),
                    (102, 90),
                ),
                "#2E9EBE",
                "#1E6EA2",
            ),
            (
                trace(
                    (-2, 98),
                    (-2, 67),
                    (24, 63.6, 50, 65.0),
                    (78, 63.4, 102, 67),
                    (102, 98),
                ),
                "#A8E2D2",
                "#4E92B2",
            ),
        ):
            remplir(contour, degrade(0, 58, 0, 93, c1, c2))
            halo(48, 74, 48, 14, "#FFFBDC", 120)
        for _ in range(nombre(105)):  # caustiques
            x, y = alea.uniform(-2, 100), 67 + 27 * alea.random()
            l = 1.6 + 0.12 * (y - 62) * alea.uniform(0.6, 1.4)
            courbe(
                x,
                y,
                x + l,
                y + alea.uniform(-1.1, 1.1),
                x + 2 * l,
                y + alea.uniform(-0.4, 0.4),
                rgba("#FFFFEC", 125),
                alea.uniform(0.18, 0.46),
            )

    # 1.4 -- Ronde des enfants -------------------------------------------------

    def corail(x, y, r, c, alea):
        for _ in range(5 if detail else 3):
            ovale(
                x + alea.uniform(-r, r), y + alea.uniform(-r, r), 0.62 * r, 0.56 * r, c
            )
        ovale(x - 0.2 * r, y - 0.3 * r, 0.3 * r, 0.26 * r, rgba("#FFFFFF", 130))

    def enfant(x, y, e, graine, dos=False, robe=False):
        """Statue de béton patinée par la mer."""
        alea = random.Random(graine)
        clair, moyen, sombre = (
            ("#A8CEC8", "#7EB0B4", "#4E7E96")
            if dos
            else ("#F2EBD2", "#BFC0AC", "#78868E")
        )
        vifs = ("#FF7E9E", "#FFA23E", "#C86EE2", "#FFE24E", "#FF5E4E", "#6EE2A2")
        with repere(x, y, e):
            halo(0, 0.4, 4.4, 0.9, "#1E4E7E", 190)
            remplir(
                trace((-3.0, 0.6), (-2.6, -0.9), (2.6, -0.9), (3.0, 0.6)),
                degrade(-3, 0, 3, 0, moyen, sombre),
            )
            for s in (-1, 1):  # jambes
                remplir(
                    trace(
                        (0.15 * s, -7.0),
                        (0.35 * s, -0.8),
                        (1.7 * s, -0.8),
                        (1.9 * s, -7.0),
                    ),
                    degrade(-2, 0, 2, 0, clair, moyen, sombre),
                )
                ovale(1.05 * s, -0.8, 0.95, 0.5, moyen)
            if robe:
                bas = trace(
                    (-1.7, -10.4), (-3.2, -4.6), (0, -3.8, 3.2, -4.6), (1.7, -10.4)
                )
            else:
                bas = trace(
                    (-2.0, -9.4),
                    (-2.3, -5.0),
                    (-0.1, -5.0),
                    (0, -6.6),
                    (0.1, -5.0),
                    (2.3, -5.0),
                    (2.0, -9.4),
                )
            remplir(bas, degrade(-3, 0, 3, 0, clair, moyen, sombre))
            buste = trace(
                (-2.3, -13.2),
                (0, -14.2, 2.3, -13.2),
                (2.4, -11, 2.0, -8.8),
                (-2.0, -8.8),
                (-2.4, -11, -2.3, -13.2),
            )
            remplir(buste, degrade(-2.3, 0, 2.3, 0, clair, moyen, sombre))
            for s in (-1, 1):  # bras tendus vers les voisins
                remplir(
                    ruban(
                        lisser(
                            [(2.0 * s, -12.8), (3.6 * s, -10.4), (5.4 * s, -8.9)], 7
                        ),
                        (0.95, 0.75, 0.6),
                    ),
                    degrade(-5, 0, 5, 0, clair, moyen, sombre),
                )
                ovale(5.5 * s, -8.8, 0.78, 0.7, moyen)
            remplir(rect(-0.7, -14.8, 1.4, 1.5), moyen)
            ovale(0, -16.8, 2.35, 2.65, degrade(-2.3, 0, 2.3, 0, clair, moyen, sombre))
            cheveux = (
                trace(
                    (-2.4, -16.4),
                    (-2.9, -20.0, 0, -20.0),
                    (2.9, -20.0, 2.4, -16.4),
                    (1.5, -18.2, 0, -18.4),
                    (-1.5, -18.2, -2.4, -16.4),
                )
                if not dos
                else trace(
                    (-2.4, -16.0),
                    (-2.9, -20.0, 0, -20.0),
                    (2.9, -20.0, 2.4, -16.0),
                    (0, -14.4, -2.4, -16.0),
                )
            )
            remplir(cheveux, degrade(-2.4, 0, 2.4, 0, moyen, sombre))
            if robe:
                for s in (-1, 1):
                    ovale(2.5 * s, -17.4, 0.85, 1.0, sombre)
            if not dos:  # visage paisible, yeux clos
                for s in (-1, 1):
                    courbe(
                        0.5 * s,
                        -16.8,
                        0.95 * s,
                        -16.4,
                        1.45 * s,
                        -16.8,
                        "#5E6A72",
                        0.24,
                    )
                courbe(0.1, -16.4, 0.4, -15.8, -0.1, -15.7, rgba("#5E6A72", 190), 0.2)
                courbe(-0.6, -15.0, 0, -14.6, 0.6, -15.0, "#5E6A72", 0.24)
            for _ in range(5 if dos else 8):
                px, py = alea.choice(
                    (
                        (alea.uniform(-2, 2), alea.uniform(-13, -5)),
                        (alea.uniform(-1.8, 1.8), alea.uniform(-20, -18)),
                        (alea.uniform(-1.8, 1.8), alea.uniform(-4, -1)),
                    )
                )
                corail(px, py, alea.uniform(0.35, 0.8), alea.choice(vifs), alea)

    def ronde(x, y, rx, ry):
        n = 18
        places = []
        for k in range(n):
            t = math.tau * (k + 0.5) / n
            places.append(
                (
                    y + ry * math.sin(t),
                    x + rx * (0.86 + 0.14 * math.sin(t)) * math.cos(t),
                    k,
                )
            )
        for py, px, k in sorted(places):
            p = (py - (y - ry)) / (2 * ry)
            enfant(px, py, 0.52 + 0.56 * p, 3 * k + 1, p < 0.42, k % 3 == 1)

    # 1.5 -- Tortue luth -------------------------------------------------------

    def tortue(x, y, e, angle):
        """Luth : dos de cuir caréné et longues nageoires."""
        clair, moyen, sombre = "#8EB4D8", "#34506E", "#16243E"
        alea = random.Random(13)

        def points(forme, zone, n):
            with decoupe(forme):
                x1, y1, x2, y2 = zone
                for _ in range(nombre(n)):
                    ovale(
                        alea.uniform(x1, x2),
                        alea.uniform(y1, y2),
                        alea.uniform(0.12, 0.36),
                        alea.uniform(0.1, 0.28),
                        rgba("#F2FAFF", 215),
                    )

        with repere(x, y, e, angle):
            loin = trace(
                (9.0, -4.4), (14.0, -13.0, 10.0, -23.0), (6.4, -17.0, 2.0, -5.4)
            )
            remplir(loin, degrade(0, -22, 0, -4, "#4E7296", "#26405E"))
            points(loin, (2, -22, 13, -4), 30)
            for dy, px in ((-1.6, -14.6), (4.0, -14.0)):  # nageoires arrière
                remplir(
                    trace(
                        (px + 2, dy - 2),
                        (px - 5.6, dy - 3.4 if dy < 0 else dy, px - 7.0, dy + 1.2),
                        (px - 2.0, dy + 2.6, px + 2.4, dy + 1.2),
                    ),
                    degrade(px - 7, 0, px + 2, 0, clair, sombre),
                )
            # Tête
            tete = trace(
                (13.6, -4.4),
                (17.6, -8.4, 22.0, -7.2),
                (26.0, -5.8, 26.0, -2.6),
                (25.6, 0.4, 21.6, 0.8),
                (17.0, 1.6, 13.0, 2.4),
            )
            remplir(tete, degrade(0, -8, 0, 2, "#5E7EA2", moyen, sombre))
            points(tete, (13, -8, 26, 2), 36)
            with decoupe(tete):
                halo(19.4, -6.6, 1.7, 1.1, "#FFA2AE", 255)
            courbe(25.8, -2.0, 23.0, -0.4, 20.4, -1.4, "#0E1626", 0.36)
            ovale(22.4, -4.2, 1.2, 1.1, "#0E1626")
            ovale(22.0, -4.6, 0.4, 0.4, "#FFFFFF")
            # Carapace
            dos = trace(
                (15.6, -3.0),
                (12.0, -10.0, 0, -10.6),
                (-12.0, -10.2, -20.6, 1.0),
                (-11.0, 6.0, 0, 6.0),
                (12.0, 5.6, 15.6, -3.0),
            )
            remplir(dos, degrade(0, -10, 0, 6, "#6E92B8", moyen, sombre))
            with decoupe(dos):
                halo(0, -9.4, 13, 3.0, "#D8F6FF", 190)
            points(dos, (-20, -10, 15, 6), 70)
            for k in range(5):  # carènes
                y1 = -7.4 + 3.0 * k
                courbe(
                    13.6 - 0.5 * abs(k - 1),
                    y1 * 0.72 - 0.8,
                    -2,
                    y1 - 1.3 + 0.2 * k,
                    -19.4,
                    0.9,
                    rgba("#C2E2F6" if k < 3 else "#5E86AE", 200),
                    0.42,
                )
            ventre = trace(
                (15.0, -1.0),
                (12, 6.2, 0, 6.4),
                (-10, 6.2, -20.0, 1.2),
                (-8, 8.2, 2, 8.2),
                (12, 7.6, 15.0, -1.0),
            )
            remplir(ventre, degrade(0, 2, 0, 8, "#F2D8DE", "#B8A6C2"))
            pres = trace(
                (11.6, -0.6),
                (15.0, 7.6, 7.6, 21.0),
                (5.4, 24.4, 3.0, 25.6),
                (2.4, 16.0, 2.6, 8.4),
                (3.2, 2.4, 11.6, -0.6),
            )
            remplir(pres, degrade(12, 0, 2, 24, "#6E92B8", moyen, sombre))
            points(pres, (2, 0, 14, 25), 60)
            courbe(11.6, -0.6, 15.0, 7.6, 7.6, 21.0, rgba("#C2E2F6", 200), 0.4)

    # 1.6 -- Plongeur ----------------------------------------------------------

    def bulles(liste):
        for x, y, r in liste:
            ovale(x, y, r, r, rgba("#FFFFFF", 90))
            bulle = QPainterPath()
            bulle.addEllipse(QPointF(x, y), r, r)
            trait(bulle, rgba("#FFFFFF", 220), 0.14 * r + 0.06)
            ovale(x - 0.35 * r, y - 0.38 * r, 0.24 * r, 0.24 * r, "#FFFFFF")

    def plongeur(x, y, e, angle):
        noir, bleu, peau = "#1E2238", "#FF5E3E", "#8E5A3E"
        with repere(x, y, e, angle):
            for dy, pli in ((-0.6, -2.0), (1.0, 2.2)):  # jambes et palmes
                remplir(
                    ruban(
                        lisser([(-4.0, 0.2), (-9.0, dy), (-13.6, pli)], 8),
                        (1.7, 1.25, 0.8),
                    ),
                    noir,
                )
                remplir(
                    trace(
                        (-13.2, pli - 0.7),
                        (-20.0, pli * 1.7 - 1.6),
                        (-20.8, pli * 1.7 + 0.8),
                        (-13.2, pli + 0.8),
                    ),
                    degrade(-20, 0, -13, 0, "#FFE24E", "#F2A21E"),
                )
            remplir(
                trace(
                    (-4.6, -2.2),
                    (0, -3.2, 5.0, -2.4),
                    (6.0, 0, 5.0, 2.0),
                    (0, 2.8, -4.6, 1.9),
                ),
                degrade(0, -3, 0, 2.6, "#4E5A8E", noir),
            )
            ligne(-3.6, -0.4, 5.0, -0.2, bleu, 0.6)
            remplir(
                ruban([(-3.4, -4.0), (0, -4.2), (4.2, -4.0)], (1.4, 1.5, 1.3)),
                degrade(0, -5.6, 0, -2.6, "#FFE27E", "#E29A1E"),
            )
            ovale(4.4, -4.0, 0.8, 1.3, "#E29A1E")
            remplir(
                ruban(
                    lisser([(4.0, 0.8), (7.4, 3.6), (11.0, 1.8)], 8), (1.15, 0.95, 0.7)
                ),
                noir,
            )
            ovale(11.4, 1.5, 0.8, 0.7, peau)
            remplir(rect(11.6, 0.2, 2.6, 2.0), "#2A2E46")  # appareil photo
            ovale(14.4, 1.2, 0.7, 0.8, "#8EDCF2")
            ovale(7.6, -1.6, 2.0, 1.9, peau)
            remplir(
                trace(
                    (5.8, -1.4),
                    (5.6, -3.9, 7.6, -3.8),
                    (9.3, -3.7, 9.3, -2.4),
                    (7.4, -2.6, 5.8, -1.4),
                ),
                noir,
            )
            remplir(
                trace((7.8, -2.6), (9.9, -2.5), (10.0, -0.9), (8.0, -0.9)), "#FF5E3E"
            )
            remplir(
                trace((8.2, -2.2), (9.6, -2.1), (9.6, -1.2), (8.3, -1.2)), "#C2F6FF"
            )
            courbe(4.6, -4.2, 8.0, -5.6, 9.4, -0.4, "#1E2238", 0.44)
            ovale(9.4, -0.1, 0.6, 0.5, "#3E4462")

    # 1.7 -- Petite faune et noix de muscade -----------------------------------

    def poisson(x, y, e, sens, tons, motif="", angle=0):
        dos, flanc, marque = tons
        with repere(x, y, e, angle, sens):
            remplir(trace((-3.6, 0), (-6.4, -2.6), (-5.6, 0), (-6.4, 2.6)), marque)
            remplir(trace((2.4, -2.2), (-0.4, -5.0, -4.2, -3.6), (-3.4, -1.0)), marque)
            remplir(trace((1.4, 2.2), (-1.0, 4.6, -4.0, 3.4), (-3.4, 1.0)), marque)
            corps = trace(
                (5.0, 0.2),
                (2.6, -3.4, -0.6, -3.2),
                (-3.0, -2.6, -4.2, 0),
                (-3.0, 2.6, -0.6, 3.1),
                (2.6, 3.2, 5.0, 0.2),
            )
            remplir(corps, degrade(0, -3.2, 0, 3.2, dos, flanc))
            with decoupe(corps):
                if motif == "barres":
                    for k in range(4):
                        ligne(2.0 - 1.7 * k, -4, 1.7 - 1.7 * k, 4, marque, 0.66)
                elif motif == "ligne":
                    courbe(5, 0.4, 0, -0.8, -5, 0.2, marque, 0.9)
            ovale(2.9, -0.7, 0.62, 0.62, "#FFFFFF")
            ovale(3.0, -0.7, 0.34, 0.36, "#141026")

    def muscade(x, y, e, angle):
        """Fruit ouvert : chair dorée, noix brune et macis écarlate."""
        with repere(x, y, e, angle):
            for s in (-1, 1):
                coque = trace(
                    (0, 3.6),
                    (4.2 * s, 3.4, 4.6 * s, -0.4),
                    (4.4 * s, -3.6, 1.3 * s, -4.2),
                    (0.7 * s, -1, 0, 3.6),
                )
                remplir(
                    coque, degrade(4.6 * s, 0, 0, 0, "#F2A02E", "#FFD66E", "#FFF6CE")
                )
            ovale(0, -0.5, 2.0, 2.7, degrade(-2, 0, 2, 0, "#8E5232", "#4E2622"))
            for dx, cx in ((-1.5, -2.6), (-0.5, -0.9), (0.6, 1.1), (1.5, 2.6)):
                courbe(0.1 * dx, 2.3, cx, 0, 0.62 * dx, -3.0, "#F2263E", 0.62)
            courbe(-1.7, -0.6, 0, 0.4, 1.7, -0.8, "#F2263E", 0.5)

    def hippocampe(x, y, e):
        clair, moyen, sombre = "#FFE27E", "#FFA83E", "#D2602E"
        with repere(x, y, e):
            axe = lisser(
                [
                    (1.0, -17.4),
                    (3.2, -13.6),
                    (3.4, -8.6),
                    (0.8, -4.0),
                    (-0.4, 0.4),
                    (2.0, 2.8),
                    (3.8, 0.8),
                    (2.0, -0.2),
                ],
                9,
            )
            remplir(
                trace((3.8, -12), (8.0, -11.2, 7.2, -7.0), (5.4, -6.6, 4.4, -6.6)),
                rgba("#FFF2B8", 220),
            )
            corps = ruban(axe, (1.7, 2.3, 2.5, 1.7, 1.0, 0.75, 0.6, 0.3))
            remplir(corps, degrade(0, 0, 6, 0, clair, moyen, sombre))
            with decoupe(corps):
                for k in range(17):
                    px, py = axe[min(len(axe) - 1, 4 + 3 * k)]
                    courbe(
                        px - 3,
                        py - 0.5,
                        px,
                        py + 0.7,
                        px + 3,
                        py - 0.2,
                        rgba(sombre, 170),
                        0.26,
                    )
            remplir(
                trace(
                    (2.6, -20.0),
                    (0.6, -22.4, -1.6, -20.4),
                    (-3.0, -18.8, -6.2, -18.2),
                    (-6.4, -16.8),
                    (-3.0, -16.8, -1.4, -15.8),
                    (1.4, -14.8, 2.8, -16.8),
                ),
                degrade(-6, 0, 3, 0, clair, moyen),
            )
            for k in range(4):
                remplir(
                    trace(
                        (0.0 + 0.8 * k, -20.8 + 0.3 * k),
                        (0.8 + 0.8 * k, -23.0 + 0.5 * k),
                        (1.4 + 0.7 * k, -20.4 + 0.4 * k),
                    ),
                    moyen,
                )
            ovale(-0.6, -18.8, 0.95, 0.95, "#FFFFFF")
            ovale(-0.7, -18.8, 0.52, 0.56, "#141026")

    def gorgone(x, y, h, c1, c2, graine):
        """Éventail de mer."""
        alea = random.Random(graine)

        def rameau(px, py, a, l, w):
            t = math.radians(a)
            x2, y2 = px + l * math.cos(t), py + l * math.sin(t)
            courbe(
                px,
                py,
                (px + x2) / 2 + alea.uniform(-0.4, 0.4),
                (py + y2) / 2,
                x2,
                y2,
                c1 if w > 0.5 else c2,
                w,
            )
            if l > 0.115 * h:
                for d in (-27, 3, 30) if l > 0.2 * h else (-21, 20):
                    rameau(x2, y2, a + d + alea.uniform(-6, 6), 0.76 * l, 0.68 * w)

        rameau(x, y, -92, 0.3 * h, 0.066 * h)

    def eponges(x, y, e, c):
        clair, sombre = mix(c, "#FFFFFF", 0.4), mix(c, "#2E1A5E", 0.4)
        with repere(x, y, e):
            for px, h, r in ((-3.2, 7, 1.5), (3.0, 8.6, 1.6), (0, 12, 1.9)):
                remplir(
                    trace(
                        (px - 0.7 * r, 0.4),
                        (px - r, -h),
                        (px + r, -h),
                        (px + 0.7 * r, 0.4),
                    ),
                    degrade(px - r, 0, px + r, 0, clair, c, sombre),
                )
                ovale(px, -h, r, 0.42 * r, clair)
                ovale(px, -h, 0.68 * r, 0.26 * r, sombre)

    def cerveau(x, y, r, c):
        forme = trace(
            (x - r, y + 0.3 * r),
            (x - 1.05 * r, y - 0.9 * r, x, y - 0.95 * r),
            (x + 1.05 * r, y - 0.9 * r, x + r, y + 0.3 * r),
        )
        remplir(
            forme,
            degrade(
                x - r,
                y - r,
                x + r,
                y,
                mix(c, "#FFFFFF", 0.4),
                c,
                mix(c, "#1E2E5E", 0.4),
            ),
        )
        alea = random.Random(int(x))
        with decoupe(forme):
            for _ in range(nombre(9 * r)):
                px, py = x + alea.uniform(-r, r), y + alea.uniform(-r, 0.3 * r)
                courbe(
                    px,
                    py,
                    px + 0.5,
                    py - 0.6,
                    px + 0.9,
                    py + 0.1,
                    rgba(mix(c, "#1E2E5E", 0.5), 150),
                    0.26,
                )

    def recif():
        gorgone(5.0, 93.0, 21, "#B8429E", "#F28ED8", 5)
        cerveau(13.6, 93.0, 4.2, "#B8C85E")
        eponges(21.6, 93.4, 0.72, "#FF8E3E")
        gorgone(96.0, 93.4, 18, "#E2503E", "#FFA27E", 8)
        eponges(87.4, 93.6, 0.86, "#A86EE2")
        cerveau(79.6, 93.4, 3.2, "#F2B24E")

    # 1.8 -- Frise et drapeau --------------------------------------------------

    def frise():
        """Noix de muscade et leur macis, sur fond vert et or."""
        remplir(rect(-1, 94.0, 102, 8), "#007A5E")
        remplir(rect(-1, 94.0, 102, 0.6), "#FCD116")
        remplir(rect(-1, 99.6, 102, 1), "#CE1126")
        p = 8.6
        for k in range(13):
            x = -1.0 + p * k
            for a in (-160, -20, 160, 20):
                feuille(x + p / 2, 97.2, a, 2.3, 0.62, "#8ED25E", "#D8F2A2")
            muscade(x, 97.4, 0.56, 0)
            remplir(etoile(x + p / 2, 97.2, 0.85), "#FCD116")

    def drapeau():
        l, h = 21.0, 12.6
        rouge, or_, vert = "#CE1126", "#FCD116", "#007A5E"
        b = 1.77
        with cadre_drapeau(l, h):
            remplir(rect(0, 0, l, h), rouge)
            remplir(rect(b, b, l - 2 * b, h - 2 * b), or_)
            for x in (b, l - b):
                remplir(trace((x, b), (l / 2, h / 2), (x, h - b)), vert)
            ovale(l / 2, h / 2, 1.5, 1.5, rouge)
            remplir(etoile(l / 2, h / 2, 1.35), or_)
            for x in (0.3, 0.5, 0.7):
                for y in (0.86, h - 0.84):
                    remplir(etoile(x * l, y, 0.78), or_)
            with repere(3.3, 6.3, 0.62, -14):  # noix de muscade
                remplir(
                    trace(
                        (-1.0, -1.9),
                        (1.7, -1.0, 1.5, 0.8),
                        (0.9, 2.2, -0.4, 1.6),
                        (-1.9, 0.6, -1.0, -1.9),
                    ),
                    or_,
                )
                remplir(
                    trace((-0.1, -0.1), (0.9, 0.4, 0.8, 1.6), (-0.3, 1.2, -0.1, -0.1)),
                    rouge,
                )

    # 1.9 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        mer()
        barque(41.0, 3.4, 1.0)
        fond()
        ronde(50.0, 78.6, 37.0, 11.0)
        plongeur(21.6, 41.0, 0.94, 18)
        bulles(
            (
                (32.0, 38.0, 0.8),
                (33.2, 34.0, 1.1),
                (31.6, 30.0, 0.8),
                (33.4, 26.0, 1.2),
                (32.2, 21.0, 0.9),
                (34.0, 17.0, 1.3),
                (30.8, 24.0, 0.5),
            )
        )
        for x, y, e, s, t, m, a in (
            (48.0, 48.6, 0.52, 1, ("#FFE24E", "#FFF6B2", "#22264E"), "barres", 0),
            (54.0, 51.4, 0.46, 1, ("#FFE24E", "#FFF6B2", "#22264E"), "barres", 4),
            (43.0, 52.4, 0.44, 1, ("#FFE24E", "#FFF6B2", "#22264E"), "barres", -4),
            (12.0, 55.6, 0.72, 1, ("#3E6EF2", "#8ED2FF", "#FFD23E"), "ligne", 6),
            (90.6, 53.0, 0.8, -1, ("#FF7E5E", "#FFD2A2", "#8E3EC2"), "ligne", 4),
            (47.0, 75.4, 0.6, 1, ("#5E3EE2", "#C2A2FF", "#FFC23E"), "", -6),
            (58.6, 79.6, 0.54, -1, ("#1EC2A2", "#C2FFE2", "#F25E9E"), "ligne", 0),
            (6.0, 30.0, 0.5, 1, ("#FF9E3E", "#FFE2A2", "#E2303E"), "", 0),
            (11.6, 33.0, 0.44, 1, ("#FF9E3E", "#FFE2A2", "#E2303E"), "", 0),
        ):
            poisson(x, y, e, s, t, m, a)
        tortue(69.0, 27.0, 1.02, -10)
        recif()
        hippocampe(93.4, 81.0, 0.78)
        muscade(33.6, 93.0, 0.72, -24)
        muscade(66.6, 93.2, 0.66, 30)
        frise()
        assombrir_bords("#0E1E5E", 90)
        drapeau()
    finally:
        painter.restore()
