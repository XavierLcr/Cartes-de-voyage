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
    Mayotte, au-dessus et au-dessous de l'eau. En haut, la plage au baobab, le mont Choungui
    et une Mahoraise en « salouva », le visage couvert de « msindzano », pâte de bois de
    santal ; un maki se repose sur une branche d'ylang-ylang. Sous la surface, un dugong et
    son petit broutent l'herbier du récif avec une tortue verte. Au large, dans le bleu
    profond, le volcan Fani Maoré crache sa lave : né en 2018 au fond de l'océan, il n'a été
    découvert qu'un an plus tard. La frise reprend les tissus « salouva ».

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (66, 9)
    SURFACE = 36.0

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

    # 1.2 -- Ciel, île et plage ------------------------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, SURFACE + 1),
            degrade(0, 0, 0, SURFACE, "#1686D6", "#5EC6F2", "#C2F2F6", "#FFF2CE"),
        )
        x, y = SOLEIL
        halo(x, y, 34, 26, "#FFF6CE", 215)
        rayons(x, y, 24, 80, "#FFFFFF", 50)
        ovale(x, y, 4.6, 4.6, radial(x, y, 4.6, "#FFFFFF", "#FFFBD8", "#FFE28E"))
        alea = random.Random(976)
        for px, py, l, h in (
            (48.0, 6.6, 6.4, 2.0),
            (80, 17.4, 5.4, 1.7),
            (43, 18.6, 4.4, 1.4),
        ):
            nuage(px, py, l, h, "#FFFFFF", "#FFF6E8", "#A8DCEE", alea, 22)

    def ile():
        alea = random.Random(594)
        remplir(
            trace(
                (34, 37),
                (40, 30.6, 48, 30.0),
                (62, 27.4, 74, 30.4),
                (84, 29.0, 103, 32.4),
                (103, 37),
            ),
            degrade(0, 27, 0, 36, "#7EC2B2", "#4EA88E"),
        )
        choungui = trace(
            (36, 37),
            (44, 31.6, 48.6, 25.0),
            (51.6, 17.6, 53.6, 14.8),
            (55.4, 13.0, 57.0, 15.4),
            (59.6, 22.0, 63.6, 27.0),
            (70, 33.0, 78, 37),
        )
        remplir(choungui, degrade(40, 0, 72, 0, "#1E6E5A", "#3EA25E", "#A2DE72"))
        with decoupe(choungui):
            remplir(
                trace(
                    (55.0, 13.8),
                    (53.0, 20, 55.6, 25),
                    (57.0, 31, 54, 37),
                    (30, 37),
                    (44, 20),
                ),
                rgba("#0E4E52", 90),
            )
            for k in range(8):
                courbe(
                    55 + 0.4 * k,
                    15 + 1.6 * k,
                    58 + 1.4 * k,
                    22 + 1.4 * k,
                    60 + 2.6 * k,
                    34,
                    rgba("#E2FFB2", 90),
                    0.36,
                )
        x = 37.0
        while x < 103:
            feuillu(
                x,
                34.2 + 0.4 * math.sin(x),
                2.7,
                1.7,
                "#1E6E52",
                "#3EA25A",
                "#C2EE7E",
                alea,
                0.6,
            )
            x += 2.6
        for x, hx, hy, e, g in ((45.4, 43.6, 25.4, 0.52, 2), (81, 82.8, 26.0, 0.46, 3)):
            palmier(x, 35.4, hx, hy, e, g, ("#1E6E4E", "#3EA85E", "#B2E86E"))

    def barge(x, y, e):
        """La barge qui relie Petite-Terre à Grande-Terre."""
        with repere(x, y, e):
            coque = trace((-13, -3.0), (13, -3.0), (11.4, 1.6), (-11.4, 1.6))
            remplir(coque, degrade(0, -3, 0, 2, "#2E7EC2", "#1E4E92"))
            remplir(rect(-12.6, -3.4, 25.2, 0.7), "#FFFFFF")
            for px, py, l, h in ((-7, -6.6, 14, 3.3), (-5, -9.2, 10, 2.7)):
                remplir(
                    rect(px, py, l, h),
                    degrade(px, 0, px + l, 0, "#FFFFFF", "#F2F6FA", "#B2C8DE"),
                )
                for k in range(int(l / 1.8)):
                    remplir(rect(px + 0.5 + 1.8 * k, py + 0.8, 1.1, 1.1), "#2E5E8E")
            remplir(rect(-5.6, -9.8, 11.2, 0.7), "#FF8E3E")
            for s in (-1, 1):
                ligne(12.6 * s, -3.2, 15.4 * s, -6.4, "#FFC23E", 0.8)
            for px, c in ((-10, "#E2483E"), (9.4, "#FFD23E")):
                remplir(rect(px - 1.3, -4.8, 2.6, 1.4), c)

    def plage():
        alea = random.Random(12)
        sable = trace(
            (-2, 38), (-2, 31.4), (12, 30.6, 24, 32.0), (36, 33.2, 45, 36.6), (45, 38)
        )
        remplir(sable, degrade(0, 30, 0, 38, "#FFF6D8", "#FFE2AE", "#EEC892"))
        for _ in range(nombre(60)):
            x, y = alea.uniform(-1, 36), alea.uniform(33, 36)
            ovale(x, y, 0.2, 0.12, rgba("#C28E5E", 150))

    def baobab(x, y, e):
        alea = random.Random(77)
        with repere(x, y, e):
            for px, py, rx, ry in (
                (-9, -18, 5.4, 2.6),
                (8.6, -18.4, 6.0, 2.8),
                (-1, -20.4, 6.4, 2.8),
            ):
                feuillu(px, py, rx, ry, "#1E6E4A", "#4EA84E", "#C2E86E", alea, 0.8)
            tronc = trace(
                (-5.4, 0.8),
                (-6.8, -5, -4.8, -10.4),
                (-7.0, -14, -11.4, -17.0),
                (-7.4, -15.8, -3.4, -12.8),
                (-2.6, -16, -3.2, -19.4),
                (-1.0, -16.0, 0.2, -12.8),
                (3.0, -15.6, 9.6, -17.6),
                (6.0, -14.4, 4.0, -10.0),
                (6.4, -5, 5.2, 0.8),
                (0, 1.8, -5.4, 0.8),
            )
            remplir(tronc, degrade(-6, 0, 6, 0, "#7E5A5E", "#C29A86", "#F2D2B2"))
            with decoupe(tronc):
                for k in range(9):
                    courbe(
                        -5 + 1.2 * k,
                        1,
                        -5.6 + 1.3 * k,
                        -6,
                        -4 + 1.0 * k,
                        -14,
                        rgba("#6E4A52", 110),
                        0.26,
                    )

    def mahoraise(x, y, e):
        """Salouva, châle « kishali » et masque de msindzano."""
        peau, clair, sombre = "#8E5638", "#C28A5C", "#5A2E28"
        with repere(x, y, e):
            ovale(0, 0.4, 6.4, 0.9, rgba("#8E5E3E", 120))
            for s in (-1, 1):
                ovale(1.5 * s + 0.2, -0.2, 1.3, 0.6, peau)
            salouva = trace(
                (-4.0, -21.8),
                (0, -20.8, 4.0, -21.8),
                (4.6, -16, 4.0, -13.4),
                (5.8, -8, 5.0, -0.6),
                (0, 0.5, -5.0, -0.6),
                (-5.8, -8, -4.0, -13.4),
                (-4.6, -16, -4.0, -21.8),
            )

            def bras(pts, larg):
                m = ruban(lisser(pts, 8), larg)
                m.addEllipse(QPointF(*pts[0]), larg[0], larg[0])
                m.setFillRule(Qt.FillRule.WindingFill)
                remplir(
                    m,
                    degrade(
                        min(p[0] for p in pts) - 1,
                        0,
                        max(p[0] for p in pts) + 1,
                        0,
                        sombre,
                        peau,
                        clair,
                    ),
                )

            bras([(3.6, -23.0), (6.6, -25.4), (8.2, -30.4)], (1.4, 1.2, 0.8))
            with repere(8.3, -31.4, 1, 8):  # main qui salue
                ovale(0, 0, 0.95, 1.1, peau)
                for k in range(4):
                    ligne(-0.6 + 0.4 * k, -0.6, -0.9 + 0.6 * k, -2.1, peau, 0.44)
                ligne(-0.7, 0.2, -1.6, -0.6, peau, 0.44)
            remplir(
                trace(
                    (-3.4, -23.8),
                    (0, -25.6, 3.4, -23.8),
                    (3.8, -21.4),
                    (0, -20.4, -3.8, -21.4),
                ),
                degrade(-4, 0, 4, 0, sombre, peau, clair),
            )
            remplir(salouva, degrade(-5, 0, 5, 0, "#B21E4E", "#F2386E", "#FF7E8E"))
            with decoupe(salouva):
                for j in range(6):
                    for k in range(4):
                        px, py = -4.4 + 2.9 * k + 1.4 * (j % 2), -19.4 + 3.2 * j
                        corolle(px, py, 0.95, 6, 0, "#FFE23E", "#FFFFFF", 0.4)
                for yy in (-1.6, -21.2):
                    remplir(rect(-7, yy, 14, 0.9), "#FFD23E")
                courbe(0.8, -21, 2.6, -10, 1.2, 0, rgba("#7E0E3E", 130), 0.4)
            # Panier de fleurs d'ylang-ylang au bras gauche
            for k in range(9):
                with repere(
                    -8.4 + 0.75 * k, -15.6 - 0.5 * math.sin(k), 0.34, 150 + 9 * k
                ):
                    for a in (-40, 0, 40):
                        with repere(0, 0, 1, a):
                            remplir(
                                trace((0, 0), (1.6, 3, 0, 7), (-1.6, 3, 0, 0)),
                                "#FFE23E" if a else "#FFF6A2",
                            )
            panier = trace(
                (-9.4, -15.6),
                (-2.0, -15.6),
                (-2.4, -12.2, -3.4, -11.4),
                (-8.0, -11.4),
                (-9.0, -12.2, -9.4, -15.6),
            )
            remplir(panier, degrade(-9, 0, -2, 0, "#A86A3E", "#E2AE6E", "#C28A4E"))
            for k in range(3):
                courbe(
                    -9.2 + 0.2 * k,
                    -14.6 + 1.1 * k,
                    -5.7,
                    -14.2 + 1.1 * k,
                    -2.2 - 0.2 * k,
                    -14.6 + 1.1 * k,
                    rgba("#6E3E2E", 160),
                    0.24,
                )
            ligne(-9.6, -15.6, -1.8, -15.6, "#F2CE92", 0.7)
            bras(
                [(-3.6, -23.0), (-6.8, -19.6), (-5.6, -14.6), (-3.8, -12.8)],
                (1.4, 1.2, 0.95, 0.7),
            )
            # Tête, châle et masque de santal
            remplir(
                trace(
                    (-3.7, -30.4),
                    (-4.0, -34.6, 0.2, -34.9),
                    (4.2, -34.6, 3.9, -30.2),
                    (4.0, -26.6, 3.0, -24.4),
                    (0, -22.6, -3.4, -24.0),
                    (-4.2, -27, -3.7, -30.4),
                ),
                degrade(-4, 0, 4, 0, "#B21E4E", "#F2386E", "#FF7E8E"),
            )
            remplir(rect(-1.1, -27.2, 2.2, 3.2), sombre)
            ovale(0.1, -29.6, 2.9, 3.5, peau)
            ovale(
                0.1,
                -29.4,
                2.55,
                3.1,
                degrade(-2.4, 0, 2.6, 0, "#E2B25E", "#FFDC8E", "#FFEDB2"),
            )
            for s in (-1, 1):
                ovale(1.15 * s + 0.1, -29.9, 0.66, 0.5, "#FFFFFF")
                ovale(1.15 * s + 0.2, -29.9, 0.38, 0.44, "#22121A")
                courbe(
                    1.15 * s - 0.65,
                    -30.3,
                    1.15 * s + 0.1,
                    -30.8,
                    1.15 * s + 0.85,
                    -30.3,
                    "#22121A",
                    0.24,
                )
                for k in range(3):  # fleurs blanches peintes sur les joues
                    a = 2.1 * k
                    ovale(
                        1.55 * s + 0.1 + 0.34 * math.cos(a),
                        -28.3 + 0.3 * math.sin(a),
                        0.2,
                        0.2,
                        "#FFFFFF",
                    )
            courbe(0.0, -29.4, -0.3, -28.6, 0.3, -28.5, "#C28A4E", 0.22)
            remplir(
                trace(
                    (-1.0, -27.8), (0.1, -27.4, 1.2, -27.8), (0.1, -26.5, -1.0, -27.8)
                ),
                "#C2283E",
            )
            for k in range(5):
                ovale(
                    -1.6 + 0.85 * k,
                    -32.0 - 0.35 * math.sin(math.pi * k / 4),
                    0.2,
                    0.2,
                    "#FFFFFF",
                )

    # 1.3 -- Sous la surface ---------------------------------------------------

    def ocean():
        painter.fillRect(
            QRectF(0, SURFACE, 100, 101 - SURFACE),
            degrade(
                0, SURFACE, 0, 92, "#7EF2E2", "#2EC2D6", "#1682B8", "#0E4688", "#0A1E56"
            ),
        )
        for x1, x2, l, a in (
            (8, 0, 5, 120),
            (22, 15, 6, 130),
            (38, 33, 5, 110),
            (52, 50, 5, 90),
            (90, 97, 6, 80),
        ):
            remplir(
                trace(
                    (x1, SURFACE), (x1 + 0.6 * l, SURFACE), (x2 + 2.2 * l, 74), (x2, 74)
                ),
                degrade(0, SURFACE, 0, 72, rgba("#FFFFFF", a), rgba("#FFFFFF", 0)),
            )

    def volcan(x, y, e):
        """Fani Maoré, volcan sous-marin."""
        alea = random.Random(2019)
        with repere(x, y, e):
            halo(0, -36, 34, 30, "#FF7E2E", 215)
            for k in range(12):  # nuage de cendres qui monte vers la surface
                r = 3.2 + 0.62 * k
                halo(
                    2.0 * math.sin(0.8 * k),
                    -38 - 1.2 * k,
                    r,
                    0.72 * r,
                    "#5E5E92" if k % 2 else "#A2AED2",
                    170 - 9 * k,
                )
            cone = trace(
                (-31, 4),
                (-18, -5.0, -11.6, -16.4),
                (-7.4, -24.6, -5.4, -30.4),
                (-2.4, -29.2, 0, -29.4),
                (2.8, -29.0, 5.8, -30.8),
                (8.4, -23.6, 12.8, -15.4),
                (19, -4.6, 32, 4),
            )
            remplir(cone, degrade(-22, 0, 22, 0, "#6E5276", "#46305E", "#1E1440"))
            with decoupe(cone):
                for _ in range(nombre(70)):
                    a = alea.uniform(-1, 1)
                    y1 = alea.uniform(-28, -4)
                    l1 = a * (6 + 0.62 * (y1 + 30))
                    courbe(
                        l1,
                        y1,
                        1.1 * l1,
                        y1 + 3,
                        1.36 * l1,
                        y1 + 6,
                        rgba(alea.choice(("#9E7AA2", "#160E32")), 110),
                        0.36,
                    )
                for pts, l0 in (
                    (
                        [
                            (-3.0, -30),
                            (-5.0, -23),
                            (-4.4, -16),
                            (-10.4, -8),
                            (-13.0, -1),
                        ],
                        1.0,
                    ),
                    ([(3.0, -30), (6.0, -22), (5.4, -15), (11.4, -8)], 0.9),
                    ([(0.0, -30), (1.0, -21), (-1.4, -12), (2.0, -4), (0.6, 5)], 1.35),
                ):
                    axe = lisser(pts, 7)
                    for l, c, a in (
                        (2.3, "#E2283E", 120),
                        (1.45, "#FF5E2E", 255),
                        (0.95, "#FFA83E", 255),
                        (0.42, "#FFF2A2", 255),
                    ):
                        remplir(
                            ruban(
                                axe,
                                (
                                    1.3 * l * l0,
                                    l * l0,
                                    0.8 * l * l0,
                                    0.7 * l * l0,
                                    0.12 * l * l0,
                                ),
                            ),
                            rgba(c, a),
                        )
                for _ in range(nombre(16)):  # croûte refroidie qui dérive sur la lave
                    px, py = alea.uniform(-1.6, 2.0), alea.uniform(-26, 2)
                    ovale(px, py, 0.7, 0.34, rgba("#8E1E2E", 190))
            ovale(0.1, -30.0, 5.6, 1.3, "#C2283E")
            ovale(0.1, -30.0, 4.6, 0.9, "#FFC23E")
            for l, h, c in (
                (5.0, 13.4, "#FF5E2E"),
                (3.6, 10.6, "#FF9E2E"),
                (2.1, 7.4, "#FFF2A2"),
            ):  # fontaine de lave
                jet = trace(
                    (-l * 0.6, -29.8),
                    (-0.9 * l, -29.8 - 0.5 * h, -l, -29.8 - 0.72 * h),
                    (-0.6 * l, -29.8 - 0.66 * h),
                    (-0.4 * l, -29.8 - 0.94 * h),
                    (0, -29.8 - 0.74 * h),
                    (0.3 * l, -29.8 - h),
                    (0.6 * l, -29.8 - 0.62 * h),
                    (l, -29.8 - 0.78 * h),
                    (0.9 * l, -29.8 - 0.4 * h, 0.6 * l, -29.8),
                )
                remplir(jet, c)
            for k in range(30):  # gerbes et braises
                a = math.radians(alea.uniform(-160, -20))
                l = alea.uniform(7, 15)
                px, py = l * math.cos(a), -33 + 0.86 * l * math.sin(a)
                r = alea.uniform(0.3, 0.75)
                ovale(px, py, r, r, ("#FFF2A2", "#FFB23E", "#FF6E2E")[k % 3])
            for _ in range(nombre(80)):  # bulles
                px, py = alea.gauss(0, 6.0), alea.uniform(-52.4, -38)
                r = alea.uniform(0.2, 0.7)
                ovale(px, py, r, r, rgba("#E2FAFF", 120))
                ovale(
                    px - 0.3 * r, py - 0.3 * r, 0.3 * r, 0.3 * r, rgba("#FFFFFF", 220)
                )

    def recif():
        """Plateau de sable et d'herbiers, bordé de coraux."""
        alea = random.Random(25)
        plateau = trace(
            (-2, 95),
            (-2, 73.4),
            (14, 71.6, 30, 73.0),
            (42, 73.6, 47, 77.0),
            (51.6, 81.6, 53, 88.0),
            (54, 95),
        )
        remplir(
            plateau, degrade(0, 71, 0, 94, "#FFEFC2", "#F2CE92", "#D2A27E", "#8E6A7E")
        )
        with decoupe(plateau):
            for _ in range(nombre(26)):
                x, y = alea.uniform(-2, 46), alea.uniform(74, 92)
                courbe(x, y, x + 3, y - 0.7, x + 6, y, rgba("#FFFFFF", 110), 0.3)
        remplir(
            trace((50, 95), (56, 89.6, 66, 90.6), (84, 92.0, 103, 89.4), (103, 95)),
            degrade(0, 89, 0, 95, "#3E3A72", "#1E1A46"),
        )
        for _ in range(nombre(170)):  # herbier
            x = alea.uniform(-1, 44)
            y = 73.6 + 7.0 * _ / nombre(170) + 0.02 * max(0, x - 30) ** 2
            h = alea.uniform(2.6, 5.4)
            courbe(
                x,
                y,
                x + 0.4,
                y - 0.6 * h,
                x + alea.uniform(-1.4, 2.0),
                y - h,
                alea.choice(("#1E8E5E", "#3EB26A", "#A8E27E")),
                0.46,
            )

    def corail(x, y, e, c, forme):
        with repere(x, y, e):
            if forme == 0:  # branches
                for a, l in (
                    (-150, 4.6),
                    (-124, 6.4),
                    (-100, 7.4),
                    (-78, 7.0),
                    (-54, 6.2),
                    (-30, 4.6),
                ):
                    r = math.radians(a)
                    bx, by = l * math.cos(r), l * math.sin(r)
                    courbe(
                        0, 0.6, 0.3 * bx, 0.7 * by, bx, by, mix(c, "#5E1E4E", 0.22), 1.7
                    )
                    courbe(0, 0.6, 0.3 * bx, 0.7 * by, bx, by, c, 1.2)
                    ovale(bx, by, 0.95, 0.95, mix(c, "#FFFFFF", 0.45))
            elif forme == 1:  # cerveau
                dome = trace((-5, 1), (-5.4, -5.8, 0, -6.0), (5.4, -5.8, 5, 1))
                remplir(
                    dome,
                    radial(
                        -1.4, -4, 7, mix(c, "#FFFFFF", 0.5), c, mix(c, "#4E1E4E", 0.35)
                    ),
                )
                with decoupe(dome):
                    for k in range(5):
                        courbe(
                            -5,
                            -4.6 + 1.3 * k,
                            0,
                            -6.4 + 1.5 * k,
                            5,
                            -4.6 + 1.3 * k,
                            rgba("#5E1E4E", 120),
                            0.36,
                        )
            else:  # éventail
                for k in range(9):
                    a = math.radians(-150 + 15 * k)
                    courbe(
                        0,
                        1,
                        2.6 * math.cos(a),
                        3.4 * math.sin(a),
                        6 * math.cos(a),
                        6.8 * math.sin(a),
                        c,
                        0.62,
                    )
                for r in (3.0, 4.6, 6.0):
                    trait(
                        trace(
                            *[
                                (
                                    r * math.cos(math.radians(-150 + 15 * k)),
                                    1.13 * r * math.sin(math.radians(-150 + 15 * k)),
                                )
                                for k in range(9)
                            ],
                            ferme=False
                        ),
                        mix(c, "#FFFFFF", 0.3),
                        0.34,
                    )

    def poisson(x, y, e, sens, c1, c2):
        with repere(x, y, e, 0, sens):
            remplir(trace((-2.6, 0), (-4.6, -1.7), (-4.2, 0), (-4.6, 1.7)), c2)
            corps = trace((3.2, 0), (1.0, -2.6, -2.8, 0), (1.0, 2.6, 3.2, 0))
            remplir(corps, c1)
            with decoupe(corps):
                for px in (-1.4, 0.8):
                    remplir(rect(px, -3, 0.8, 6), "#FFFFFF")
            ovale(2.0, -0.4, 0.36, 0.36, "#1A1230")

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
        vert, clair, nuit = "#4E9E6E", "#D2EE9E", "#1E5E56"
        alea = random.Random(41)
        with repere(x, y, e, -12, sens):

            def palme(contour, x1, x2):
                remplir(contour, degrade(x1, 0, x2, 4, clair, vert, nuit))
                with decoupe(contour):
                    for _ in range(nombre(40)):
                        px, py = alea.uniform(-13, 9), alea.uniform(-8, 13)
                        ovale(px, py, 0.6, 0.44, rgba(nuit, 90))

            palme(
                trace((5.6, -2.8), (6.4, -7.4, 1.0, -11.6), (0.4, -7.4, 1.8, -3.6)),
                7,
                0,
            )
            palme(
                trace((-6.4, 1.2), (-10.6, 1.6, -13.0, 4.8), (-9.4, 5.2, -5.4, 3.0)),
                -5,
                -13,
            )
            palme(
                trace(
                    (-7.4, -1.6), (-11.0, -2.8, -13.6, -1.4), (-10.6, 0.8, -7.0, 0.6)
                ),
                -5,
                -13,
            )
            tete = trace(
                (7.0, -2.8),
                (9.6, -4.8, 12.4, -3.6),
                (14.4, -2.2, 13.6, -0.6),
                (11.0, 1.2, 7.2, 1.0),
            )
            remplir(tete, degrade(8, -4, 12, 1, clair, vert))
            carapace = trace(
                (-9.0, 1.0),
                (-7.4, -6.2, 0.4, -6.6),
                (7.6, -6.2, 9.0, 0.0),
                (0.4, 4.6, -9.0, 1.0),
            )
            remplir(carapace, degrade(0, -7, 0, 3, "#F2DE9A", "#B2925A", "#6E5A4E"))
            with decoupe(carapace):
                for px in (-6.2, -2.2, 1.8, 5.8):
                    trait(
                        trace(
                            (px - 2, -4.4),
                            (px, -6.8),
                            (px + 2, -4.4),
                            (px + 1.6, -0.2),
                            (px - 1.6, -0.2),
                        ),
                        rgba("#5E3E3A", 190),
                        0.34,
                    )
                    ligne(px - 1.6, -0.2, px - 2.4, 3, rgba("#5E3E3A", 190), 0.34)
            trait(trace((-9.0, 1.0), (0.4, 4.6, 9.0, 0.0), ferme=False), clair, 0.8)
            palme(
                trace(
                    (3.0, 1.4),
                    (7.6, 1.6, 6.8, 6.4),
                    (4.8, 11.0, -1.6, 13.0),
                    (0.6, 8.6, 0.2, 4.4),
                    (1.0, 2.0, 3.0, 1.4),
                ),
                6,
                -1,
            )
            ovale(11.6, -2.4, 0.62, 0.62, "#101E1E")
            ovale(11.8, -2.6, 0.22, 0.22, "#FFFFFF")
            courbe(13.6, -0.9, 12.4, -0.2, 11.4, -0.5, nuit, 0.24)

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
        with cadre_drapeau(15.6, 10.4):
            painter.scale(15.6 / l, 10.4 / h)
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

    def drapeau_national():
        """Drapeau français, à côté du pavillon local."""
        l, h = 15.6, 10.4
        with cadre_drapeau(l, h, 21.2):
            for k, c in enumerate(("#002654", "#FFFFFF", "#CE1126")):
                painter.fillRect(QRectF(k * l / 3, 0, l / 3 + 0.1, h), QColor(c))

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
        barge(68.6, 35.4, 0.66)
        plage()
        baobab(7.4, 33.4, 0.94)
        mahoraise(28.0, 34.8, 0.54)
        ocean()
        volcan(76.0, 90.4, 1.0)
        recif()
        corail(47.6, 80.0, 0.86, "#FF7EA2", 0)
        corail(51.6, 88.0, 0.74, "#FFB23E", 1)
        corail(41.6, 89.4, 1.2, "#B27EF2", 2)
        corail(7.0, 89.8, 1.2, "#FF8E4E", 0)
        corail(18.4, 91.0, 0.96, "#F25E8E", 1)
        corail(29.6, 90.4, 1.0, "#FFD24E", 0)
        dugong(22.6, 53.4, 1.10)
        dugong(16.4, 68.0, 0.56)
        tortue(55.6, 45.2, 0.86, 1)
        for x, y, e, s in (
            (38.0, 66.4, 0.66, 1),
            (34.0, 70.4, 0.5, 1),
            (45.0, 72.4, 0.5, -1),
            (54.6, 66.0, 0.6, 1),
            (50.0, 61.6, 0.44, 1),
        ):
            poisson(x, y, e, s, "#FF7E2E", "#FFC23E")
        houle = [
            (x, SURFACE + 0.6 * math.sin(0.42 * x) + 0.3 * math.sin(1.1 * x))
            for x in range(-2, 104, 2)
        ]
        trait(trace(*lisser(houle, 3), ferme=False), "#FFFFFF", 0.8)
        branche_ylang()
        maki(92.0, 21.0, 1.06)
        assombrir_bords("#0A1240", 90)
        frise()
        drapeau()
        drapeau_national()
    finally:
        painter.restore()
