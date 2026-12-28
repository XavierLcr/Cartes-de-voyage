################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.146 – Mayotte                                                            #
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


def draw_mayotte_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    Coupe à travers l'océan, mai 2019 : à la recherche de l'origine de milliers de séismes,
    le navire Marion Dufresne balaie le fond de son sonar et découvre un volcan de 820
    mètres, né en dix mois à cinquante kilomètres à l'est de l'île. Une longue fissure
    nourrit Fani Maoré depuis un réservoir profond : en se vidant, il a fait glisser Mayotte
    de vingt-quatre centimètres vers l'est. Au-dessus, le lagon à double barrière, son
    dugong et sa tortue verte broutant l'herbier, le mont Choungui et un maki sur une
    branche d'ylang-ylang. La frise reprend les tissus « salouva ».

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (58, 8)
    SURFACE = 25.0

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

    # 1.2 -- Ciel, île et navire -----------------------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, SURFACE + 1),
            degrade(0, 0, 0, SURFACE, "#1E8ED8", "#6ECEF2", "#D2F6F2", "#FFF2CE"),
        )
        x, y = SOLEIL
        halo(x, y, 28, 20, "#FFF6CE", 210)
        rayons(x, y, 22, 60, "#FFFFFF", 52)
        ovale(x, y, 3.8, 3.8, radial(x, y, 3.8, "#FFFFFF", "#FFFBD8", "#FFE28E"))
        alea = random.Random(976)
        for px, py, l, h in ((72, 6.0, 6, 1.8), (30.4, 5.6, 5, 1.6)):
            nuage(px, py, l, h, "#FFFFFF", "#FFF6E8", "#A8DCEE", alea, 20)

    def ile():
        alea = random.Random(594)
        sol = trace(
            (-2, SURFACE + 2),
            (-2, 20.4),
            (10, 18.4, 20, 19.6),
            (28, 19.4, 33, 14.6),
            (36.4, 9.6, 38.8, 8.6),
            (41.0, 8.2, 43.0, 12.0),
            (46, 17.6, 52, 20.8),
            (56, 23.4, 58, SURFACE + 2),
        )
        remplir(sol, degrade(0, 8, 0, SURFACE, "#5EA88E", "#3E9E5E", "#A8DE6E"))
        remplir(
            trace(
                (38.8, 8.6),
                (41.0, 8.2, 43.0, 12.0),
                (46, 17.6, 52, 20.8),
                (44, 19.4, 40.4, 13.6),
            ),
            rgba("#E2FFAE", 150),
        )
        remplir(
            trace(
                (38.8, 8.6),
                (36.4, 9.6, 33, 14.6),
                (30, 18, 26, 19.4),
                (35, 18.0, 38.8, 8.6),
            ),
            rgba("#1E5E5E", 120),
        )
        x = -1.0
        while x < 55:
            feuillu(
                x,
                22.6 + 0.02 * max(0, x - 40) ** 1.4,
                2.4,
                1.5,
                "#1E6E52",
                "#3EA25A",
                "#C2EE7E",
                alea,
                0.6,
            )
            x += 2.3
        for k in range(6):  # Mamoudzou
            px = 28.0 + 2.6 * k
            remplir(
                rect(px, 22.4, 1.9, 1.7),
                ("#FFFFFF", "#FFE2A2", "#FFC2B2", "#C2E8F2")[k % 4],
            )
            remplir(
                trace((px - 0.2, 22.5), (px + 0.95, 21.6), (px + 2.1, 22.5)), "#D8583E"
            )
        remplir(rect(37.4, 18.4, 0.9, 5.4), "#FFFFFF")
        ovale(37.85, 18.2, 0.62, 0.56, "#2E9E7E")
        for x, hx, hy, e, g in (
            (49.6, 51.4, 16.0, 0.4, 2),
            (53, 55.6, 17.6, 0.36, 3),
            (26.4, 27.6, 16.8, 0.36, 4),
        ):
            palmier(x, 24.4, hx, hy, e, g, ("#1E6E4E", "#3EA85E", "#B2E86E"))

    def marion_dufresne(x, y, e):
        """Navire océanographique ravitailleur des Terres australes."""
        with repere(x, y, e):
            coque = trace(
                (-15.6, -3.4),
                (10, -3.4),
                (13.6, -4.8, 17.4, -5.6),
                (15.8, -1.4, 13.6, 1.8),
                (-14.4, 1.8),
                (-15.4, 0, -15.6, -3.4),
            )
            remplir(coque, degrade(0, -5, 0, 2, "#2E5EA2", "#1E3E7E"))
            with decoupe(coque):
                remplir(rect(-17, 0.6, 36, 2), "#C22E3E")
            ligne(-15.4, -3.2, 10, -3.2, "#FFFFFF", 0.4)
            for px, py, l, h in (
                (-2.4, -6.4, 11.4, 3.2),
                (-1.2, -9.0, 9.4, 2.8),
                (0.4, -11.4, 7.0, 2.6),
            ):
                remplir(
                    rect(px, py, l, h),
                    degrade(px, 0, px + l, 0, "#FFFFFF", "#F2F6FA", "#B2C2D8"),
                )
                for k in range(int(l / 1.4)):
                    remplir(rect(px + 0.6 + 1.4 * k, py + 0.7, 0.8, 0.8), "#2E5E8E")
            remplir(
                rect(-1.6, -14.0, 2.4, 5.2),
                degrade(-1.6, 0, 0.8, 0, "#FF8E4E", "#E2482E"),
            )
            ligne(4.4, -11, 4.4, -17.4, "#8E9EB2", 0.36)
            ligne(3.0, -15.4, 5.8, -15.4, "#8E9EB2", 0.28)
            ovale(4.4, -17.4, 0.9, 0.4, "#FFFFFF")
            remplir(rect(-14.6, -4.6, 8, 1.3), "#8EA2B8")
            for px, a in ((-12.4, -4.4), (-7.4, 4.0)):  # grues
                ligne(px, -4.2, px, -8.6, "#FFC23E", 0.7)
                ligne(px, -8.6, px + a, -10.8, "#FFC23E", 0.5)
                ligne(px + a, -10.8, px + a, -6.4, "#5E6E8E", 0.14)
            for px in (-9.4, -5):
                courbe(px - 5, 2.4, px, 1.4, px + 5, 2.4, "#FFFFFF", 0.5)

    # 1.3 -- Océan en coupe ----------------------------------------------------

    def ocean():
        painter.fillRect(
            QRectF(0, SURFACE, 100, 101 - SURFACE),
            degrade(
                0, SURFACE, 0, 86, "#6EE2DE", "#1EA2C8", "#125E9E", "#0E2E6E", "#0A1442"
            ),
        )
        for x1, x2, l, a in (
            (6, 0, 4, 90),
            (20, 14, 5, 110),
            (34, 30, 4, 90),
            (46, 46, 4, 70),
            (86, 92, 5, 60),
        ):
            remplir(
                trace(
                    (x1, SURFACE), (x1 + l * 0.6, SURFACE), (x2 + 2.2 * l, 54), (x2, 54)
                ),
                degrade(0, SURFACE, 0, 52, rgba("#FFFFFF", a), rgba("#FFFFFF", 0)),
            )
        alea = random.Random(3500)
        for _ in range(nombre(70)):  # neige marine
            x, y = alea.uniform(36, 100), alea.uniform(42, 84)
            ovale(x, y, 0.16, 0.16, rgba("#C2E8FF", alea.randint(60, 170)))

    def sonar(x, y):
        """Faisceau multifaisceau : le relief apparaît en fausses couleurs."""
        for k in range(9):
            a = -0.52 + 0.13 * k
            c = (
                "#FF5E8E",
                "#FF9E4E",
                "#FFE24E",
                "#8EF27E",
                "#4EF2D2",
                "#4EB2FF",
                "#8E8EFF",
                "#C27EFF",
                "#FF7ED2",
            )[k]
            remplir(
                trace(
                    (x, y),
                    (x + 60 * math.sin(a), y + 60 * math.cos(a) * 0.96),
                    (x + 60 * math.sin(a + 0.12), y + 60 * math.cos(a + 0.12) * 0.96),
                ),
                degrade(0, y, 0, y + 54, rgba(c, 120), rgba(c, 24)),
            )
        for k in range(5):
            r = 10 + 8.5 * k
            trait(
                trace(
                    (x - r * math.sin(0.5), y + r * math.cos(0.5)),
                    (x, y + 1.14 * r, x + r * math.sin(0.5), y + r * math.cos(0.5)),
                    ferme=False,
                ),
                rgba("#FFFFFF", 150 - 22 * k),
                0.3,
            )

    def croute():
        """Lagon, tombant, plaine abyssale, réservoir et fissure."""
        alea = random.Random(25)
        fond = trace(
            (-2, 101),
            (-2, 45.0),
            (8, 43.4, 18, 44.4),
            (26, 45.0, 30, 42.0),
            (32.6, 34.0, 35.6, 33.0),
            (38.8, 32.6, 39.8, 38),
            (42, 54, 48, 64),
            (52, 72, 58, 74.6),
            (78, 77.4, 103, 75.0),
            (103, 101),
        )
        remplir(
            fond,
            degrade(
                0, 34, 0, 94, "#E2C28E", "#B27E6E", "#7E4A62", "#4E2A52", "#2A1640"
            ),
        )
        with decoupe(fond):
            for k in range(13):  # couches de basalte
                y = 49 + 3.9 * k
                pts = [
                    (
                        x,
                        y
                        + 0.36 * max(0, x - 28) * max(0, 1 - 0.09 * k)
                        + 1.1 * math.sin(0.13 * x + k),
                    )
                    for x in range(-2, 108, 6)
                ]
                trait(
                    trace(*lisser(pts, 3), ferme=False),
                    rgba(("#FFD2A2", "#2A1240")[k % 2], 80),
                    0.7,
                )
            for _ in range(nombre(90)):
                x, y = alea.uniform(0, 100), alea.uniform(50, 93)
                remplir(
                    trace(
                        (x, y),
                        (x + 1.4, y - 0.7),
                        (x + 2.2, y + 0.4),
                        (x + 0.8, y + 1.0),
                    ),
                    rgba(alea.choice(("#FFD2B2", "#2A1240", "#8E5E7E")), 90),
                )
            # Dyke de cinquante kilomètres, puis réservoir
            fissure = [
                (20, 82),
                (30, 80.6),
                (40, 83.6),
                (50, 82.0),
                (58, 84.0),
                (66, 81.0),
                (70.4, 76),
            ]
            for ep, c, a in (
                (6.4, "#E2283E", 70),
                (3.6, "#FF6E2E", 130),
                (1.7, "#FFC23E", 255),
                (0.7, "#FFFBD2", 255),
            ):
                trait(trace(*lisser(fissure, 5), ferme=False), rgba(c, a), ep)
            halo(16, 82, 24, 12, "#FF6E2E", 170)
            poche = trace(
                (2, 82),
                (3, 74.6, 13, 75.4),
                (22, 74.0, 29, 79.6),
                (31, 85.6, 21, 88.0),
                (9, 91.0, 4.4, 87.4),
                (1.6, 85, 2, 82),
            )
            remplir(
                poche, radial(15, 81, 14, "#FFFBD2", "#FFC23E", "#FF6E2E", "#D8283E")
            )
            with decoupe(poche):
                for x, y, rx, ry in (
                    (9, 84.4, 6, 2.0),
                    (22, 78.2, 6, 1.6),
                    (21, 85.6, 7, 1.8),
                    (10, 77.8, 5, 1.4),
                ):
                    halo(x, y, rx, ry, "#E2283E", 130)
        # Flèche du déplacement de l'île vers l'est
        for d, c in ((0.3, "#2A1240"), (0.0, "#FFFFFF")):
            remplir(
                trace(
                    (11 + d, 56.6 + d),
                    (21 + d, 56.6 + d),
                    (21 + d, 54.8 + d),
                    (26 + d, 58.0 + d),
                    (21 + d, 61.2 + d),
                    (21 + d, 59.4 + d),
                    (11 + d, 59.4 + d),
                ),
                c,
            )

    def volcan(x, y, e):
        """Fani Maoré : laves en coussins, fontaine et panache."""
        alea = random.Random(2019)
        with repere(x, y, e):
            halo(0, -34, 26, 22, "#FF6E2E", 190)
            for k in range(16):  # panache de fluides
                halo(
                    1.6 * math.sin(0.9 * k),
                    -33 - 1.7 * k,
                    3.4 + 0.45 * k,
                    3.0 + 0.2 * k,
                    "#C2B2D8" if k % 2 else "#7E7EB2",
                    130 - 7 * k,
                )
            cone = trace(
                (-27, 1.6),
                (-17, -5.0, -11.4, -15.4),
                (-7.4, -23.6, -5.0, -29.6),
                (-1.6, -28.2, 0, -28.6),
                (2.4, -28.0, 5.2, -30.0),
                (8.4, -21.6, 12.6, -14.4),
                (18, -4.6, 28, 1.6),
                (0, 4.6, -27, 1.6),
            )
            remplir(cone, degrade(-20, 0, 20, 0, "#7E5E8E", "#4E3A6E", "#2A1E4E"))
            with decoupe(cone):
                for k in range(9):  # courbes de niveau du sonar
                    y0 = -27 + 3.4 * k
                    courbe(
                        -26,
                        y0 + 4,
                        0,
                        y0 - 2.6,
                        27,
                        y0 + 4,
                        rgba(
                            (
                                "#FF5E7E",
                                "#FF9E4E",
                                "#FFE24E",
                                "#A8F26E",
                                "#4EF2A8",
                                "#4EE2F2",
                                "#4E9EFF",
                                "#7E7EFF",
                                "#B26EFF",
                            )[k],
                            190,
                        ),
                        0.62,
                    )
                for _ in range(nombre(90)):
                    px, py = alea.uniform(-24, 24), alea.uniform(-26, 2)
                    r = alea.uniform(0.5, 1.3)
                    ovale(
                        px,
                        py,
                        r,
                        0.7 * r,
                        rgba(alea.choice(("#8E6E9E", "#2A1E4E", "#5E4A7E")), 190),
                    )
                    courbe(
                        px - 0.6 * r,
                        py - 0.2 * r,
                        px,
                        py - 0.6 * r,
                        px + 0.6 * r,
                        py - 0.2 * r,
                        rgba("#D2B2E2", 130),
                        0.16,
                    )
                for pts in (
                    [(0.4, -28.6), (-2.6, -22), (-1.0, -15), (-6.6, -7), (-8.4, 2)],
                    [(1.4, -28.6), (4.0, -21), (3.0, -13), (8.4, -5), (12, 2)],
                    [(0.8, -28), (0.6, -19), (2.0, -10)],
                ):
                    axe = lisser(pts, 6)
                    for l, c, a in (
                        (2.8, "#E2283E", 130),
                        (1.6, "#FF6E2E", 255),
                        (0.7, "#FFE27E", 255),
                    ):
                        remplir(ruban(axe, (l, 0.8 * l, 0.6 * l, 0.05)), rgba(c, a))
            ovale(0.2, -29.0, 5.0, 1.0, "#FF8E2E")
            ovale(0.2, -29.0, 3.6, 0.6, "#FFF2B2")
            for k in range(26):
                a = math.radians(alea.uniform(-135, -45))
                l = alea.uniform(4, 11)
                courbe(
                    0.2,
                    -29,
                    0.2 + 0.7 * l * math.cos(a),
                    -29 + 0.9 * l * math.sin(a),
                    0.2 + 1.2 * l * math.cos(a),
                    -29 + 0.62 * l * math.sin(a),
                    ("#FFF2A2", "#FFB23E", "#FF6E2E")[k % 3],
                    0.5,
                )
            for _ in range(nombre(60)):  # bulles
                px, py = alea.gauss(0, 3.4), alea.uniform(-62, -32)
                r = alea.uniform(0.12, 0.4)
                ovale(px, py, r, r, rgba("#FFFFFF", 150))

    def herbier():
        alea = random.Random(1100)
        for _ in range(nombre(110)):
            x = alea.uniform(-1, 27)
            y = 44.6 + 0.6 * math.sin(0.3 * x)
            h = alea.uniform(1.4, 3.4)
            courbe(
                x,
                y,
                x + 0.3,
                y - 0.6 * h,
                x + alea.uniform(-0.8, 1.2),
                y - h,
                alea.choice(("#1E8E5E", "#4EC26E", "#A8E27E")),
                0.34,
            )
        for k in range(11):  # barrière de corail
            x = 29.4 + 0.95 * k
            y = (
                42.6
                - 9.0 * math.sin(min(1.0, k / 6) * math.pi / 2)
                + (0.9 * (k - 7) ** 1.6 if k > 7 else 0)
            )
            c = ("#FF6E8E", "#FFB24E", "#B26EF2", "#FFE27E", "#FF8E5E")[k % 5]
            for a in (-130, -108, -90, -72, -50):
                r = math.radians(a)
                ligne(
                    x,
                    y + 0.6,
                    x + 2.0 * math.cos(r),
                    y + 0.6 + 2.2 * math.sin(r),
                    c,
                    0.62,
                )
                ovale(
                    x + 2.0 * math.cos(r),
                    y + 0.6 + 2.2 * math.sin(r),
                    0.42,
                    0.42,
                    mix(c, "#FFFFFF", 0.4),
                )

    def dugong(x, y, e):
        """La « vache marine », dont il ne reste que quelques individus dans le lagon."""
        gris, clair, ombre = "#9E9EB2", "#F2E8E2", "#5E5E86"
        alea = random.Random(3)
        with repere(x, y, e, 9):
            remplir(
                trace(
                    (13.6, -1.6),
                    (18.6, -6.4, 23.6, -6.6),
                    (21.0, -2.4, 21.4, 0.2),
                    (22.4, 3.0, 24.6, 5.4),
                    (18.6, 5.4, 13.4, 1.4),
                ),
                degrade(14, 0, 24, 0, gris, ombre),
            )
            corps = trace(
                (-15.8, 3.6),
                (-17.8, 1.0, -15.8, -2.0),
                (-13.8, -5.6, -9.6, -5.4),
                (-1, -7.4, 6, -4.6),
                (12, -2.4, 15.6, -1.0),
                (15.8, 0.6),
                (9, 3.4, 2, 4.4),
                (-5, 5.6, -9.0, 3.8),
                (-10.6, 5.6, -13.0, 5.8),
                (-15.4, 5.6, -15.8, 3.6),
            )
            remplir(corps, degrade(0, -7, 0, 6, clair, gris, ombre))
            with decoupe(corps):
                for _ in range(nombre(60)):
                    px, py = alea.uniform(-15, 14), alea.uniform(-5, 4)
                    ligne(
                        px,
                        py,
                        px + 0.5,
                        py + 0.1,
                        rgba(alea.choice((ombre, "#FFFFFF")), 130),
                        0.16,
                    )
                for k in range(3):
                    courbe(
                        -8.6 + 1.0 * k,
                        -4.6,
                        -7.6 + 1.0 * k,
                        0,
                        -8.4 + 1.0 * k,
                        4,
                        rgba(ombre, 110),
                        0.3,
                    )
            remplir(
                trace(
                    (-6.4, 2.0),
                    (-4.4, 6.6, -0.6, 9.4),
                    (0.6, 7.4, -0.6, 4.4),
                    (-2.0, 1.4, -6.4, 2.0),
                ),
                degrade(-6, 2, 0, 9, clair, gris, ombre),
            )
            remplir(
                trace(
                    (-16.6, 1.0),
                    (-18.2, 3.6, -16.4, 6.0),
                    (-14.2, 6.8, -13.0, 4.8),
                    (-13.4, 1.8, -16.6, 1.0),
                ),
                degrade(-18, 0, -13, 0, clair, gris),
            )
            for px, py in ((-16.4, 3.4), (-15.2, 4.6), (-16.2, 5.0), (-14.6, 3.4)):
                ligne(px, py, px - 0.7, py + 0.5, ombre, 0.14)
            for d in (0, 1.1):
                ovale(-16.2 + d, -0.6 - 0.5 * d, 0.36, 0.3, "#3E3A5E")
            ovale(-12.6, -1.8, 0.66, 0.66, "#1A1630")
            ovale(-12.8, -2.0, 0.22, 0.22, "#FFFFFF")
            courbe(-13.8, -2.8, -12.6, -3.4, -11.4, -2.6, ombre, 0.24)
            courbe(-15.4, 6.2, -12.6, 6.0, -11.6, 4.0, ombre, 0.3)

    def tortue(x, y, e, sens):
        vert, clair, nuit = "#4E9E6E", "#C2E28E", "#1E4E4E"
        with repere(x, y, e, -14, sens):
            for pts in (
                [(-6, 1), (-9.4, 2.2), (-10.8, 5.0), (-7.4, 3.6)],
                [(5, 2), (6.0, 6.0), (2.0, 10.4), (1.4, 4.0)],
            ):
                remplir(trace(*pts), degrade(0, 0, 0, 10, vert, nuit))
            carapace = trace(
                (-8.4, 1.6),
                (-7.4, -5.4, 0.4, -5.8),
                (7.0, -5.6, 8.4, 1.0),
                (0.4, 4.4, -8.4, 1.6),
            )
            remplir(carapace, degrade(0, -6, 0, 3, "#E2D28E", "#A8925E", "#5E5A4E"))
            with decoupe(carapace):
                for px in (-5.6, -1.8, 2.0, 5.8):
                    trait(
                        trace(
                            (px - 2, -4),
                            (px, -6.6),
                            (px + 2, -4),
                            (px + 1.7, 0.4),
                            (px - 1.7, 0.4),
                        ),
                        rgba("#4E3A3E", 170),
                        0.3,
                    )
            trait(trace((-8.4, 1.6), (0.4, 4.4, 8.4, 1.0), ferme=False), clair, 0.6)
            ovale(10.6, -1.0, 2.6, 2.0, degrade(8, -3, 12, 1, clair, vert))
            ovale(11.4, -1.6, 0.44, 0.44, "#101E1E")
            ovale(11.5, -1.75, 0.15, 0.15, "#FFFFFF")

    # 1.4 -- Maki et ylang-ylang -----------------------------------------------

    def ylang(x, y, e, angle):
        with repere(x, y, e, angle):
            for k in range(6):
                a = -62 + 25 * k
                with repere(0, 0, 1, a):
                    remplir(
                        trace(
                            (0, 0),
                            (1.3, 1.8, 0.7, 4.2),
                            (0.9, 5.8, -0.2, 7.0),
                            (-1.1, 4.8, -0.9, 2.4),
                            (-0.8, 1.0, 0, 0),
                        ),
                        degrade(0, 0, 0, 7, "#C2D84E", "#FFE23E", "#FFF6A2"),
                    )
                    ligne(0, 0.6, 0, 5.0, rgba("#A8A22E", 150), 0.16)
            ovale(0, 0, 0.9, 0.8, "#8E9E3E")

    def maki(x, y, e):
        brun, clair, nuit = "#8E6246", "#E2B68A", "#4E2E2E"
        alea = random.Random(18)
        with repere(x, y, e):
            queue = lisser(
                [(5.0, -1.6), (8.0, 2.6), (6.4, 10.0), (8.8, 17.0), (7.2, 23.0)], 8
            )
            remplir(
                ruban(queue, (1.2, 1.5, 1.7, 1.6, 0.8)),
                degrade(4, 0, 10, 0, clair, brun, nuit),
            )
            n = len(queue)
            for k in range(nombre(60)):
                i = alea.randrange(1, n - 1)
                px, py = queue[i][0] + alea.uniform(-1.6, 1.6), queue[i][1]
                courbe(
                    px,
                    py,
                    px + 0.1,
                    py + 0.8,
                    px + 0.4 * (1 if px > queue[i][0] else -1),
                    py + 1.6,
                    rgba(alea.choice((clair, nuit, brun)), 190),
                    0.24,
                )
            corps = trace(
                (-2.6, -10.4),
                (0.6, -14.6, 5.4, -10.6),
                (8.4, -6.6, 6.6, -1.6),
                (4.4, 1.2, 0, 0.2),
                (-2.4, -0.6, -3.4, -4.0),
                (-4.0, -7.6, -2.6, -10.4),
            )
            remplir(corps, degrade(-4, -6, 7, -4, clair, brun, nuit))
            for pts in (
                [(-1.6, -8.6), (-4.6, -5.0), (-4.0, -0.6)],
                [(2.6, -5.0), (-1.4, -4.4), (-0.6, 0.0)],
            ):
                remplir(
                    ruban(lisser(pts, 7), (1.7, 1.2, 0.8)),
                    degrade(-5, 0, 2, 0, clair, brun),
                )
            for px in (-4.0, -0.6):
                for k in range(3):
                    courbe(
                        px - 0.5 + 0.5 * k,
                        -0.2,
                        px - 0.8 + 0.7 * k,
                        0.8,
                        px - 0.6 + 0.5 * k,
                        1.6,
                        nuit,
                        0.5,
                    )
            with decoupe(corps):
                for _ in range(nombre(90)):
                    px, py = alea.uniform(-4, 7), alea.uniform(-13, 0)
                    courbe(
                        px,
                        py,
                        px + 0.4,
                        py + 0.6,
                        px + 0.5,
                        py + 1.3,
                        rgba(alea.choice((clair, nuit, "#C2905E")), 150),
                        0.17,
                    )
            with repere(-3.8, -13.4, 1.02, -8):
                for s in (-1, 1):
                    ovale(3.2 * s, -2.6, 1.3, 1.4, brun)
                    ovale(3.2 * s, -2.4, 0.8, 0.9, "#C2A08E")
                ovale(0, -0.6, 3.9, 3.8, degrade(-4, 0, 4, 0, "#F2D2A8", clair, brun))
                remplir(
                    trace(
                        (-2.6, -3.4),
                        (0, -5.2, 2.6, -3.4),
                        (0.9, -2.6, 0, -0.8),
                        (-0.9, -2.6, -2.6, -3.4),
                    ),
                    nuit,
                )
                face = trace(
                    (0, -2.6),
                    (2.7, -2.4, 2.8, 0.2),
                    (2.0, 1.4, 1.5, 2.6),
                    (0.8, 4.2, 0, 4.2),
                    (-0.8, 4.2, -1.5, 2.6),
                    (-2.0, 1.4, -2.8, 0.2),
                    (-2.7, -2.4, 0, -2.6),
                )
                remplir(face, "#22161E")
                for s in (-1, 1):
                    ovale(2.1 * s, -2.9, 1.0, 0.6, "#FFF2DC")
                    ovale(1.4 * s, -0.6, 0.92, 0.94, "#FF9E2E")
                    ovale(1.4 * s, -0.6, 0.48, 0.54, "#0E080C")
                    ovale(1.4 * s + 0.24, -0.9, 0.2, 0.2, "#FFFFFF")
                ovale(0, 2.4, 0.62, 0.42, "#0A060A")
                trait(
                    trace((-0.9, 3.2), (0, 3.8, 0.9, 3.2), ferme=False), "#8E6E72", 0.22
                )

    def branche_ylang():
        branche(
            [(103, 20.6), (95, 21.4), (87, 20.6), (79.6, 22.4)],
            (1.3, 1.1, 0.8, 0.3),
            "#3E2A32",
            "#7E5A52",
            "#D2A282",
            9,
        )
        for x, y, a, l in (
            (99, 21, 60, 9),
            (94, 21, 118, 8),
            (84, 21.4, 150, 8),
            (82.0, 21.8, 100, 7),
            (100, 20, -40, 7),
            (80.0, 22.4, 176, 7),
        ):
            feuille(x, y, a, l, 2.0, "#1E7E52", "#A2E27E")
        ylang(97.6, 23.4, 0.92, 8)
        ylang(85.6, 22.4, 0.74, -10)

    def frise():
        """Salouva : fleurs et semis cernés de blanc."""
        painter.fillRect(QRectF(0, 93.2, 100, 6.8), QColor("#C2162E"))
        for y, h, c in (
            (93.2, 0.5, "#FFFFFF"),
            (94.0, 0.4, "#FFC82E"),
            (98.6, 0.4, "#FFC82E"),
            (99.5, 0.5, "#FFFFFF"),
        ):
            painter.fillRect(QRectF(0, y, 100, h), QColor(c))
        for k in range(11):
            x = 5 + 9 * k
            for a in range(6):
                with repere(x, 96.5, 1, 60 * a):
                    remplir(
                        trace((0, -0.4), (0.75, -1.2, 0, -2.1), (-0.75, -1.2, 0, -0.4)),
                        "#FFE23E" if a % 2 else "#FFFFFF",
                    )
            ovale(x, 96.5, 0.5, 0.5, "#1E1E3E")
            xm = x + 4.5
            for r, c in ((1.5, "#FFFFFF"), (1.05, "#1E1E3E"), (0.5, "#FFC82E")):
                remplir(
                    trace(
                        (xm - r, 96.5), (xm, 96.5 - r), (xm + r, 96.5), (xm, 96.5 + r)
                    ),
                    c,
                )
            for d in (-2.2, 2.2):
                ovale(xm + d, 95.5, 0.24, 0.24, "#FFFFFF")
                ovale(xm + d, 97.5, 0.24, 0.24, "#FFFFFF")

    LETTRES = {
        "A": ((0, 1), (0.5, 0), (1, 1), (0.8, 0.62), (0.2, 0.62)),
        "E": ((1, 0), (0, 0), (0, 0.5), (0.8, 0.5), (0, 0.5), (0, 1), (1, 1)),
        "M": ((0, 1), (0, 0), (0.5, 0.6), (1, 0), (1, 1)),
        "O": (
            (0.25, 0),
            (0.75, 0),
            (1, 0.25),
            (1, 0.75),
            (0.75, 1),
            (0.25, 1),
            (0, 0.75),
            (0, 0.25),
            (0.25, 0),
        ),
        "T": ((0, 0), (1, 0), (0.5, 0), (0.5, 1)),
        "Y": ((0, 0), (0.5, 0.5), (1, 0), (0.5, 0.5), (0.5, 1)),
    }

    def drapeau():
        """Pavillon local : armoiries aux hippocampes sur fond blanc."""
        l, h = 22.5, 15.0
        with cadre_drapeau(l, h):
            painter.fillRect(QRectF(0, 0, l, h), QColor("#FFFFFF"))
            for k, lettre in enumerate("MAYOTTE"):
                trait(
                    trace(
                        *[
                            (5.6 + 1.66 * k + 1.2 * a, 1.6 + 1.6 * b)
                            for a, b in LETTRES[lettre]
                        ],
                        ferme=False
                    ),
                    "#D22E12",
                    0.42,
                )
            with repere(l / 2, 8.4, 1):
                ecu = trace(
                    (-2.9, -3.9),
                    (2.9, -3.9),
                    (2.9, 2.2),
                    (2.6, 3.0, 0, 3.4),
                    (-2.6, 3.0, -2.9, 2.2),
                )
                remplir(ecu, "#FFFFFF")
                trait(ecu, "#1E1E2E", 0.22)
                for y1, c in ((-3.3, "#14149A"), (-0.35, "#D22E12")):
                    remplir(rect(-2.4, y1, 4.8, 2.95), c)
                for k in range(6):  # engrêlure
                    for y in (-3.3, 2.6):
                        ovale(-2.0 + 0.8 * k, y, 0.32, 0.26, "#FFFFFF")
                    for s in (-1, 1):
                        ovale(2.45 * s, -2.8 + 1.0 * k, 0.24, 0.34, "#FFFFFF")
                croissant(0, -2.2, 0.95, 0, -0.42, 0.86, "#FFFFFF")
                for s in (-1, 1):
                    corolle(0.95 * s, 1.1, 0.85, 6, 0, "#FFD23E", "#FFF2A2", 0.36)
                    with repere(4.6 * s, 0, 1, 0, s):  # hippocampes
                        axe = lisser(
                            [
                                (-0.4, -3.2),
                                (1.0, -2.4),
                                (0.5, -0.6),
                                (1.1, 1.4),
                                (0.2, 3.2),
                                (-0.9, 2.6),
                                (-0.4, 1.9),
                            ],
                            6,
                        )
                        for d, c in ((0.16, "#3E3E4E"), (0.0, "#D8D8DE")):
                            remplir(
                                ruban(
                                    axe,
                                    (
                                        0.6 + d,
                                        0.8 + d,
                                        0.9 + d,
                                        0.6 + d,
                                        0.36 + d,
                                        0.26 + d,
                                        0.14 + d,
                                    ),
                                ),
                                c,
                            )
                        remplir(
                            trace(
                                (-0.2, -3.7), (-1.9, -3.0), (-1.9, -2.7), (-0.2, -2.7)
                            ),
                            "#D8D8DE",
                        )
                        remplir(trace((1.2, -1.4), (2.3, -1.0), (1.4, 0.2)), "#B2B2BE")
                        ovale(0.1, -3.3, 0.18, 0.18, "#1E1E2E")
                trait(
                    trace((-4.4, 4.5), (0, 5.8, 4.4, 4.5), ferme=False), "#3E3E4E", 1.1
                )
                trait(
                    trace((-4.4, 4.5), (0, 5.8, 4.4, 4.5), ferme=False), "#D8D8DE", 0.8
                )

    # 1.5 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        ile()
        ocean()
        sonar(68.0, 26.6)
        croute()
        volcan(70.4, 78.6, 0.92)
        herbier()
        dugong(17.0, 34.4, 0.74)
        tortue(42.0, 47.0, 0.46, 1)
        houle = [
            (x, SURFACE + 0.5 * math.sin(0.42 * x) + 0.24 * math.sin(1.1 * x))
            for x in range(-2, 104, 2)
        ]
        trait(trace(*lisser(houle, 3), ferme=False), "#FFFFFF", 0.62)
        marion_dufresne(68.0, 24.4, 0.66)
        branche_ylang()
        maki(92.4, 20.0, 0.92)
        assombrir_bords("#0A1240", 110)
        frise()
        drapeau()
    finally:
        painter.restore()
