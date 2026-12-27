################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.069 – République dominicaine                                             #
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


def draw_dominican_republic_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    Fin d'après-midi à Saint-Domingue : la cathédrale Santa María la Menor, la plus
    ancienne des Amériques, un couple danse le merengue et un diable cojuelo de La
    Vega parade en costume de miroirs. Au large de Samaná, une baleine à bosse
    bondit devant les mogotes de Los Haitises ; l'esclave palmiste, oiseau
    national, se pose parmi les roses de Bayahibe, au-dessus d'une frise de larimar.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (47.0, 30.0)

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

    def fronde(x, y, angle, l, couleur, reflet, courbure=0.12, ampleur=0.34, n=13):
        """Feuille plumeuse : fougère, flamboyant, palme."""
        with repere(x, y, 1, angle):
            axe = trace((0, 0), (l * 0.5, -l * courbure, l, l * courbure), ferme=False)
            n = n if detail else max(5, n // 2)
            pennes = QPainterPath()
            for i in range(1, n + 1):
                p = axe.pointAtPercent(i / (n + 0.6))
                w = l * ampleur * math.sin(math.pi * (0.16 + 0.76 * i / n))
                e = l * 0.32 / n
                for s in (-1, 1):
                    bx, by = p.x() + w * 0.5, p.y() + s * w
                    mx, my = p.x() + w * 0.2, p.y() + s * w * 0.55
                    pennes.moveTo(p)
                    pennes.quadTo(mx - e, my, bx, by)
                    pennes.quadTo(mx + e * 2, my, p.x() + e, p.y())
            remplir(pennes, couleur)
            trait(axe, reflet, 0.012 * l + 0.04)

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

    def moellons(contour, zone, l, h, tons, joint, graine, alpha=255):
        """Appareil de pierres irrégulier, limité à un contour."""
        x1, y1, x2, y2 = zone
        alea = random.Random(graine)
        with decoupe(contour):
            remplir(contour, joint)
            y = y1
            while y < y2:
                ht = h * alea.uniform(0.85, 1.15)
                x = x1 - alea.random() * l
                while x < x2:
                    lg = l * alea.uniform(0.6, 1.35)
                    painter.fillRect(
                        QRectF(x + 0.05, y + 0.05, lg - 0.1, ht - 0.1),
                        rgba(alea.choice(tons), alpha),
                    )
                    x += lg
                y += ht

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

    # 1.2 -- Ciel --------------------------------------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 60),
            degrade(0, 0, 0, 56, "#2A62C0", "#5EA0E0", "#B4D2E9", "#FFDDB0", "#FFC08A"),
        )
        halo(*SOLEIL, 50, 36, "#FFF6CE", 240)
        rayons(*SOLEIL, 30, 112, "#FFFBE2", 38)
        ovale(*SOLEIL, 5.6, 5.6, "#FFFFEE")
        alea = random.Random(1844)
        for x, y, l, h in ((37, 10, 10, 2.8), (78, 9, 12, 3.2), (12, 30, 8, 2.2)):
            nuage(x, y, l, h, "#FFFFFF", "#FFE6CE", "#A4B2DA", alea, 28)

    # 1.3 -- Baie de Samaná ----------------------------------------------------

    def samana():
        alea = random.Random(1492)
        for x, l, h, c in (
            (4, 9, 8, 1),
            (15, 8, 6.4, 0),
            (24, 7, 8.6, 1),
            (33, 7, 5.4, 0),
            (41, 6, 4.0, 1),
            (48, 6, 3.0, 0),
        ):  # mogotes
            m = trace(
                (x - l * 0.62, 55),
                (x - l * 0.7, 55 - h * 0.7, x - l * 0.2, 55 - h * 0.96),
                (x + l * 0.1, 55 - h * 1.1, x + l * 0.36, 55 - h * 0.8),
                (x + l * 0.7, 55 - h * 0.5, x + l * 0.62, 55),
            )
            remplir(
                m,
                degrade(
                    x - l * 0.6,
                    0,
                    x + l * 0.6,
                    0,
                    *(
                        ("#5E9E8E", "#8EC48E", "#F2D29A")
                        if x < 47
                        else ("#D9C48E", "#6E9E86")
                    )
                ),
            )
            with decoupe(m):
                touffes = QPainterPath()
                for _ in range(nombre(46)):
                    px, py, a = (
                        x + alea.uniform(-0.6, 0.6) * l,
                        55 - alea.random() * h,
                        alea.uniform(0.3, 0.7),
                    )
                    touffes.moveTo(px - a, py)
                    touffes.quadTo(px, py - 1.6 * a, px + a, py)
                trait(touffes, rgba("#2F6E66", 120), 0.24)
                remplir(rect(x - l, 54.0, 2 * l, 1.2), rgba("#FFF0CE", 130))
        remplir(
            rect(-1, 54.6, 102, 24),
            degrade(0, 54, 0, 78, "#FFE2B4", "#6ED2CE", "#1E9CBE", "#146EA8"),
        )
        reflets(47, 55, 72, ("#FFFFFF", "#FFE9B0"), alea, 100, 1.4)
        vagues(56, 78, ("#FFFFFF", "#BFF2EE", "#146EA8"), alea, 230, -2, 66)

    def baleine(x, y, e):
        """Baleine à bosse en plein saut."""
        dos, flanc, ventre = "#22365E", "#46689A", "#F2F6FA"
        with repere(x, y, e):
            ovale(3, 0.6, 14, 1.8, rgba("#E9FFFF", 130))
            nageoire = trace(
                (-4.4, -14.4),
                (-12.4, -13.6, -17.6, -19.4),
                (-19.4, -21.6, -18.2, -22.2),
                (-13.4, -20.4, -9.6, -20.4),
                (-6.0, -20.0, -3.4, -18.6),
            )
            remplir(nageoire, degrade(-19, 0, -4, 0, "#F6FAFF", "#B9CCE4", flanc))
            for k in range(6):
                ovale(-17.6 + 2.1 * k, -20.9 + 0.36 * k, 0.55, 0.42, "#DCE8F4")
            corps = trace(
                (-1.0, 1.0),
                (-3.4, -7, -6.4, -13.4, -9.8, -19.6),
                (-12.6, -24.6, -13.6, -28.4, -12.6, -30.0),
                (-10.6, -31.4, -5.6, -29.0, -1.0, -25.0),
                (5.6, -19.6, 10.0, -9.6, 12.0, 1.0),
            )
            remplir(corps, degrade(-9, -14, 7, -18, ventre, "#C9D9EA", flanc, dos))
            with decoupe(corps):
                for k in range(13):  # sillons de la gorge
                    t = k / 12
                    trait(
                        trace(
                            (-13.4 + 2.2 * t, -30.4 + 0.5 * t),
                            (-9.4 + 5.4 * t, -20, -5.6 + 7.0 * t, -10),
                            (-3.4 + 5.0 * t, -4, -1.0 + 4.0 * t, 2),
                            ferme=False,
                        ),
                        rgba("#6E8AB4", 160),
                        0.24,
                    )
                remplir(
                    trace(
                        (-13.4, -31),
                        (-8.4, -29.2, -3.0, -23.0),
                        (3.0, -15, 5.4, 2),
                        (14, 2),
                        (14, -32),
                    ),
                    degrade(-6, -28, 10, -14, "#5E82B4", flanc, dos),
                )
                for k in range(3):
                    courbe(
                        -6 + 2.4 * k,
                        -28 + 2.6 * k,
                        3 + 1.8 * k,
                        -18 + 2 * k,
                        7 + 1.6 * k,
                        0,
                        rgba("#9EC0E2", 90),
                        0.4,
                    )
            trait(
                trace((-12.8, -29.4), (-8.4, -28.0, -3.8, -22.6), ferme=False),
                rgba("#0E1A3A", 170),
                0.32,
            )
            ovale(-3.4, -21.8, 0.42, 0.4, "#0B1026")
            for px, py in (
                (-11.4, -30.2),
                (-9.6, -29.9),
                (-7.8, -29.0),
                (-6.0, -27.8),
                (-9.0, -28.8),
                (-7.2, -27.4),
                (-10.8, -29.2),
            ):
                ovale(px, py, 0.36, 0.32, "#8EB0D6")
            remplir(
                trace(
                    (2.4, -14.6),
                    (9.4, -15.4, 15.4, -20.6),
                    (16.8, -20.6),
                    (15.0, -14.4, 9.8, -11.0),
                    (6.0, -9.0, 3.4, -10.4),
                ),
                degrade(2, 0, 17, 0, dos, "#7E9CC4", "#F6FAFF"),
            )
            alea = random.Random(6)
            for k in range(nombre(30)):  # gerbe
                px = alea.uniform(-8, 18)
                halo(
                    px,
                    -alea.random() * 3.4 * (1 - abs(px - 5) / 16) + 0.4,
                    alea.uniform(0.9, 2.2),
                    alea.uniform(0.7, 1.7),
                    "#FFFFFF",
                    210,
                )
            for _ in range(nombre(60)):
                px = alea.uniform(-13, 23)
                ovale(
                    px,
                    -alea.random() ** 1.4 * 13 * (1 - abs(px - 5) / 20),
                    alea.uniform(0.1, 0.32),
                    alea.uniform(0.12, 0.4),
                    "#FFFFFF",
                )

    # 1.4 -- Cathédrale et ville coloniale -------------------------------------

    PIERRE = ("#FFEFC6", "#F2CE8E", "#CF9C66", "#96684E")

    def palmier_royal(x, pied, h, e):
        remplir(
            trace(
                (x - 0.42 * e, pied),
                (x - 0.72 * e, pied - h * 0.4, x - 0.3 * e, pied - h),
                (x + 0.3 * e, pied - h),
                (x + 0.72 * e, pied - h * 0.4, x + 0.42 * e, pied),
            ),
            degrade(x - 0.6 * e, 0, x + 0.6 * e, 0, "#FFF6E2", "#C9B8A8", "#8E7A80"),
        )
        y = pied - h
        remplir(
            trace(
                (x - 0.36 * e, y + 0.3),
                (x - 0.44 * e, y - 1.6 * e),
                (x + 0.44 * e, y - 1.6 * e),
                (x + 0.36 * e, y + 0.3),
            ),
            "#5EA24E",
        )
        y -= 1.5 * e
        for a, l in (
            (-172, 6.4),
            (-150, 6.9),
            (-124, 6.4),
            (-90, 5.8),
            (-56, 6.4),
            (-30, 6.9),
            (-8, 6.4),
            (24, 5.0),
            (156, 5.0),
        ):
            fronde(
                x,
                y,
                a,
                l * e,
                "#2F8E4E",
                "#A4D878",
                -0.2 if abs(a) > 90 else 0.2,
                0.2,
                15,
            )

    def cathedrale(x, base, e):
        clair, moyen, ambre, ombre = PIERRE
        with repere(x, base, e):
            # Nef et bas-côtés crénelés
            for s in (-1, 1):
                corps = rect(-20 if s < 0 else 10, -19.6, 10, 19.6)
                remplir(
                    corps,
                    degrade(
                        -20 if s < 0 else 10,
                        0,
                        -10 if s < 0 else 20,
                        0,
                        clair if s < 0 else moyen,
                        moyen if s < 0 else ambre,
                    ),
                )
                moellons(
                    corps,
                    (-20, -19.6, 20, 0),
                    2.0,
                    1.05,
                    PIERRE[:3],
                    rgba(ombre, 90),
                    4 + s,
                    80,
                )
                for k in range(5):
                    remplir(
                        rect((-20 if s < 0 else 10) + 0.3 + k * 2.0, -20.8, 1.3, 1.3),
                        moyen,
                    )
                fx = s * 14.8
                remplir(
                    trace(
                        (fx - 1.4, -7),
                        (fx - 1.4, -12.6),
                        (fx, -16.4, fx + 1.4, -12.6),
                        (fx + 1.4, -7),
                    ),
                    clair,
                )
                remplir(
                    trace(
                        (fx - 0.95, -7.4),
                        (fx - 0.95, -12.4),
                        (fx, -15.4, fx + 0.95, -12.4),
                        (fx + 0.95, -7.4),
                    ),
                    "#4E3A54",
                )
                ligne(fx, -14, fx, -7.4, clair, 0.22)
                contrefort = trace(
                    (s * 20.6 - 1.4, 0),
                    (s * 20.6 - 1.2, -17),
                    (s * 20.6 + 1.2, -17),
                    (s * 20.6 + 1.4, 0),
                )
                remplir(
                    contrefort,
                    degrade(s * 20.6 - 1.4, 0, s * 20.6 + 1.4, 0, clair, ambre),
                )
            # Façade plateresque
            facade = trace(
                (-10.4, 0),
                (-10.4, -24.0),
                (-5.6, -24.0),
                (0, -29.4),
                (5.6, -24.0),
                (10.4, -24.0),
                (10.4, 0),
            )
            remplir(facade, degrade(-10.4, 0, 10.4, 0, clair, moyen, ambre))
            moellons(
                facade,
                (-10.6, -30, 10.6, 0),
                2.2,
                1.1,
                PIERRE[:3],
                rgba(ombre, 90),
                12,
                90,
            )
            trait(
                trace(
                    (-10.6, -24.0),
                    (-5.6, -24.0),
                    (0, -29.4),
                    (5.6, -24.0),
                    (10.6, -24.0),
                    ferme=False,
                ),
                clair,
                0.8,
            )
            ligne(0, -29.6, 0, -32.6, "#6E4A3E", 0.3)
            ligne(-0.9, -31.6, 0.9, -31.6, "#6E4A3E", 0.3)
            ovale(0, -25.6, 1.2, 1.2, clair)
            ovale(0, -25.6, 0.78, 0.78, "#4E3A54")
            for s in (-1, 1):  # candélabres et niches
                px = s * 8.2
                remplir(
                    rect(px - 1.9, -23.4, 3.8, 23.4),
                    degrade(px - 1.9, 0, px + 1.9, 0, clair, moyen, ambre),
                )
                for k in range(3):
                    y = -3.4 - 6.6 * k
                    remplir(
                        trace(
                            (px - 0.95, y),
                            (px - 0.95, y - 3.0),
                            (px, y - 4.8, px + 0.95, y - 3.0),
                            (px + 0.95, y),
                        ),
                        ombre,
                    )
                    ovale(px, y - 2.6, 0.4, 0.46, clair)
                    remplir(
                        trace(
                            (px - 0.5, y),
                            (px - 0.34, y - 2.2),
                            (px + 0.34, y - 2.2),
                            (px + 0.5, y),
                        ),
                        clair,
                    )
                    remplir(rect(px - 2.1, y - 5.6, 4.2, 0.5), clair)
                remplir(
                    rect(px - 1.0, -26.6, 2.0, 2.8),
                    degrade(px - 1, 0, px + 1, 0, clair, ambre),
                )
                remplir(
                    trace((px - 1.3, -26.4), (px, -29.6), (px + 1.3, -26.4)), "#C8704E"
                )
            # Grand arc et portail jumeau
            remplir(
                trace(
                    (-6.1, -9.4),
                    (-6.1, -14.0),
                    (-5.6, -20.6, 0, -20.6),
                    (5.6, -20.6, 6.1, -14.0),
                    (6.1, -9.4),
                ),
                clair,
            )
            remplir(
                trace(
                    (-5.4, -9.4),
                    (-5.4, -14.0),
                    (-5.0, -19.6, 0, -19.6),
                    (5.0, -19.6, 5.4, -14.0),
                    (5.4, -9.4),
                ),
                degrade(0, -20, 0, -9, ombre, ambre),
            )
            remplir(rect(-6.1, -22.8, 12.2, 1.3), degrade(-6, 0, 6, 0, clair, moyen))
            for k in range(11):
                ovale(-5.4 + 1.08 * k, -22.2, 0.32, 0.36, ambre)
            for s in (-1, 1):
                px = s * 2.75
                remplir(
                    trace(
                        (px - 2.4, 0),
                        (px - 2.4, -12.0),
                        (px - 2.4, -16.8, px, -16.8),
                        (px + 2.4, -16.8, px + 2.4, -12.0),
                        (px + 2.4, 0),
                    ),
                    clair,
                )
                remplir(
                    trace(
                        (px - 1.85, 0),
                        (px - 1.85, -11.8),
                        (px - 1.85, -16.0, px, -16.0),
                        (px + 1.85, -16.0, px + 1.85, -11.8),
                        (px + 1.85, 0),
                    ),
                    degrade(0, -16, 0, 0, "#3A2430", "#6E3E34"),
                )
                remplir(
                    trace(
                        (px - 1.85, -11.4),
                        (px - 1.85, -11.8),
                        (px - 1.85, -16.0, px, -16.0),
                        (px + 1.85, -16.0, px + 1.85, -11.8),
                        (px + 1.85, -11.4),
                    ),
                    "#5E84A8",
                )
                for k in range(4):
                    for q in (-0.9, 0.5):
                        remplir(
                            rect(px + q - 0.2, -10.4 + 2.5 * k, 0.8, 1.8),
                            rgba("#C98A5A", 140),
                        )
            remplir(rect(-0.42, -13, 0.84, 13), clair)
            remplir(rect(-22.4, -0.5, 44.8, 1.0), degrade(-22, 0, 22, 0, clair, moyen))
            remplir(rect(-13, 0.4, 26, 0.8), clair)

    def ville():
        remplir(
            trace((54, 66), (60, 60.6, 70, 60.6), (103, 60.0), (103, 74), (50, 74)),
            degrade(0, 60, 0, 74, "#F2DDBE", "#D9B49A"),
        )
        for x, l, h, c in (
            (56.2, 5.2, 7.0, "#E8765A"),
            (97.4, 6.4, 10.4, "#6EB4C4"),
            (61.2, 4.2, 9.0, "#F6D05E"),
        ):
            remplir(
                rect(x, 61.6 - h, l, h),
                degrade(x, 0, x + l, 0, mix(c, "#FFFFFF", 0.3), c),
            )
            remplir(rect(x - 0.3, 61.2 - h, l + 0.6, 0.7), "#C8603E")
            for k in range(2):
                px = x + l * (0.28 + 0.46 * k)
                remplir(rect(px - 0.6, 63.0 - h, 1.2, 2.2), "#FFFFFF")
                remplir(rect(px - 0.4, 63.2 - h, 0.8, 2.0), "#3E5E7E")
                remplir(rect(px - 0.9, 65.2 - h, 1.8, 0.3), "#5E3E3E")

    def place():
        alea = random.Random(1512)
        sol = trace(
            (-2, 77),
            (12, 73.4, 30, 74.4),
            (45, 75.4, 51.4, 69.8),
            (54, 66.2, 60, 66.0),
            (103, 66.0),
            (103, 96),
            (-2, 96),
        )
        remplir(sol, degrade(0, 66, 0, 95, "#FFE9C8", "#E9C4A0", "#B98A84"))
        with decoupe(sol):
            y = 66.0
            while y < 95:  # dalles
                h = 0.8 + (y - 65) * 0.11
                x = -3 - alea.random() * 3 * h
                while x < 102:
                    l = h * alea.uniform(2.0, 3.0)
                    painter.fillRect(
                        QRectF(x, y, l - 0.16, h - 0.14),
                        rgba(
                            alea.choice(("#FFF6E2", "#D9A88E", "#F2D2AE", "#A87E7E")),
                            80,
                        ),
                    )
                    x += l
                y += h
        trait(
            trace(
                (-2, 77),
                (12, 73.4, 30, 74.4),
                (45, 75.4, 51.4, 69.8),
                (54, 66.2, 60, 66.0),
                ferme=False,
            ),
            rgba("#FFFBEE", 200),
            0.44,
        )

    # 1.5 -- Merengue ----------------------------------------------------------

    def couple(x, y, e):
        with repere(x, y, e):
            halo(0, 0.5, 10, 1.4, "#5E2E3E", 190)
            # Cavalier : chemise blanche, pantalon noir, chapeau
            peau = "#8E5A3E"
            for pts in (
                [(-3.0, -14), (-4.6, -7.4), (-5.4, -0.6)],
                [(-1.6, -14), (-1.0, -7.2), (-1.8, -0.6)],
            ):
                remplir(
                    ruban(lisser(pts, 6), (1.7, 1.2, 0.85)),
                    degrade(-6, 0, 0, 0, "#3E3A5A", "#221E36"),
                )
                remplir(
                    trace(
                        (pts[2][0] - 0.9, 0.2),
                        (pts[2][0] - 0.8, -0.9),
                        (pts[2][0] + 0.8, -0.9),
                        (pts[2][0] + 2.2, 0.2),
                    ),
                    "#FFFFFF",
                )
            remplir(
                trace(
                    (-5.4, -23.4),
                    (-2.8, -24.8, 0.0, -23.4),
                    (0.6, -18, 0.2, -13.4),
                    (-2.4, -12.6, -4.8, -13.4),
                    (-5.4, -18, -5.4, -23.4),
                ),
                degrade(-5.4, 0, 0.4, 0, "#FFFFFF", "#FFFFFF", "#C9BCD9"),
            )
            ligne(-4.8, -13.6, 0.2, -13.6, "#C8182E", 0.8)
            for k in (-3.9, -1.4):
                ligne(k, -23.4, k, -14.2, rgba("#A89CC4", 130), 0.16)
            # Danseuse : robe à volants aux couleurs du drapeau
            teint = "#A86E4A"
            for pts in (
                [(2.4, -10), (3.0, -5), (1.6, -0.6)],
                [(4.6, -10), (6.4, -5.4), (7.2, -1.0)],
            ):
                remplir(ruban(lisser(pts, 6), (1.0, 0.7, 0.45)), teint)
                remplir(
                    trace(
                        (pts[2][0] - 0.9, 0.3),
                        (pts[2][0] - 0.5, -0.6),
                        (pts[2][0] + 0.8, -0.6),
                        (pts[2][0] + 1.3, 0.3),
                    ),
                    "#C8182E",
                )
            robe = trace(
                (1.8, -16.6),
                (1.2, -11, -1.6, -6.4),
                (0.6, -4.0, 3.4, -5.0),
                (7.0, -2.2, 11.0, -4.4),
                (13.8, -5.0, 14.6, -8.0),
                (8.4, -10.4, 6.2, -16.6),
            )
            remplir(robe, degrade(0, 0, 14, 0, "#1E4AA8", "#0E2E72"))
            with decoupe(robe):
                for k, c in ((0, "#FFFFFF"), (1, "#CE1126"), (2, "#FFFFFF")):
                    trait(
                        trace(
                            (-2.4, -7.6 - 2.0 * k),
                            (3.6, -5.2 - 2.0 * k, 9, -5.4 - 2.2 * k),
                            (13, -6.4 - 2.2 * k, 15.6, -9.4 - 2.2 * k),
                            ferme=False,
                        ),
                        c,
                        0.9,
                    )
                for a, b in ((3.0, 2.0), (4.0, 6.4), (5.0, 10.6)):
                    courbe(
                        a, -16.4, (a + b) / 2, -10, b, -3.4, rgba("#081A4A", 150), 0.34
                    )
            for k in range(14):
                t = k / 13
                ovale(
                    -1.4 + 15.6 * t,
                    -5.6 + 1.9 * math.sin(math.pi * t) - 2.0 * t,
                    0.75,
                    0.5,
                    "#FFFFFF",
                )
            remplir(
                trace(
                    (1.4, -22.6),
                    (4, -23.8, 6.4, -22.4),
                    (6.6, -19, 6.0, -16.2),
                    (4, -15.6, 2.0, -16.2),
                    (1.6, -19, 1.4, -22.6),
                ),
                degrade(1.4, 0, 6.4, 0, "#E2263A", "#A80E26"),
            )
            # Visages
            for hx, c, sens in ((-2.2, peau, 1), (3.5, teint, -1)):
                remplir(rect(hx - 0.7, -26.0, 1.4, 2.6), mix(c, "#2A1220", 0.25))
                ovale(hx, -27.6, 1.9, 2.3, c)
            cheveux = trace(
                (1.4, -27.4),
                (0.8, -31.0, 4.0, -31.0),
                (7.0, -30.8, 6.6, -27.2),
                (8.4, -24.4, 7.8, -21.6),
                (6.4, -22.0, 5.6, -24.6),
                (4.9, -26.0, 5.0, -28.0),
                (3.4, -29.6, 1.4, -27.4),
            )
            remplir(cheveux, degrade(1, 0, 8, 0, "#4E2E2E", "#1E1220"))
            corolle(6.3, -28.8, 1.25, 7, 10, "#F27AB4", "#FFE0EE", 0.42)
            ovale(6.3, -28.8, 0.32, 0.32, "#FFD04A")
            remplir(
                trace(
                    (-4.4, -28.2),
                    (-4.2, -29.6),
                    (-0.2, -29.6),
                    (-0.0, -28.2),
                    (-2.2, -28.9),
                ),
                "#1E1220",
            )
            ovale(-2.2, -29.4, 3.5, 0.72, degrade(-6, 0, 1.4, 0, "#FFF6E2", "#D9BE96"))
            remplir(
                trace(
                    (-4.0, -29.4),
                    (-3.9, -32.0, -2.2, -31.6),
                    (-0.5, -32.0, -0.4, -29.4),
                ),
                degrade(-4, 0, 0, 0, "#FFFBF0", "#E2CCA8"),
            )
            ligne(-4.0, -29.8, -0.4, -29.8, "#1E4AA8", 0.6)
            for hx, sens in ((-2.2, 1), (3.5, -1)):
                for s in (-0.7, 0.75):
                    ovale(hx + s + 0.3 * sens, -27.7, 0.25, 0.22, "#180E16")
                    courbe(
                        hx + s - 0.4 + 0.3 * sens,
                        -28.4,
                        hx + s + 0.3 * sens,
                        -28.7,
                        hx + s + 0.4 + 0.3 * sens,
                        -28.4,
                        "#241018",
                        0.17,
                    )
                remplir(
                    trace(
                        (hx - 0.6 + 0.3 * sens, -26.4),
                        (hx + 0.3 * sens, -26.1, hx + 0.7 + 0.3 * sens, -26.4),
                        (hx + 0.3 * sens, -25.3, hx - 0.6 + 0.3 * sens, -26.4),
                    ),
                    "#FFFFFF",
                )
                courbe(
                    hx - 0.6 + 0.3 * sens,
                    -26.4,
                    hx + 0.3 * sens,
                    -25.3,
                    hx + 0.7 + 0.3 * sens,
                    -26.4,
                    "#B02E3E",
                    0.24,
                )
            # Bras : mains jointes à gauche, main dans le dos
            for pts, l, c in (
                ([(1.8, -22.0), (-0.4, -20.4), (-1.0, -22.6)], (0.75, 0.6, 0.5), teint),
                (
                    [(-0.4, -22.6), (2.6, -19.8), (5.2, -19.4)],
                    (1.25, 1.1, 0.9),
                    "#F4F0FA",
                ),
            ):
                remplir(ruban(lisser(pts, 7), l), c)
            ovale(5.6, -19.4, 0.8, 0.62, peau)
            ovale(-1.0, -22.8, 0.65, 0.6, teint)
            remplir(
                ruban(
                    lisser([(-5.0, -22.4), (-8.4, -21.8), (-9.6, -25.4)], 7),
                    (1.35, 1.15, 0.9),
                ),
                degrade(0, -26, 0, -20, "#FFFFFF", "#DCD2EA"),
            )
            ovale(-9.7, -26.2, 0.85, 0.85, peau)

    # 1.6 -- Diable cojuelo ----------------------------------------------------

    def diable(x, y, e):
        """Diablo cojuelo de La Vega : masque cornu, cape et miroirs."""
        alea = random.Random(27)
        vifs = ("#FFD23E", "#1EB4A8", "#F2622E", "#FFFFFF", "#8E3AC8", "#4ED26E")
        with repere(x, y, e):
            halo(0, 0.5, 11, 1.4, "#5E2E3E", 200)
            cape = trace(
                (-3, -26),
                (-10, -20, -12.6, -4),
                (-8, -1.4, -4, -3),
                (0, -1.0, 4, -3),
                (8, -1.4, 12.6, -4),
                (10, -20, 3, -26),
            )
            remplir(cape, degrade(-12, 0, 12, 0, "#8E1EA0", "#5E1284"))
            trait(
                trace(
                    (-12.6, -4),
                    (-8, -1.4, -4, -3),
                    (0, -1.0, 4, -3),
                    (8, -1.4, 12.6, -4),
                    ferme=False,
                ),
                "#FFD23E",
                0.7,
            )
            for s in (-1, 1):  # jambes à volants
                jambe = trace(
                    (s * 0.4, -12), (s * 0.7, -2.0), (s * 5.4, -2.0), (s * 5.0, -12)
                )
                remplir(
                    jambe,
                    degrade(min(0, s * 5), 0, max(0, s * 5), 0, "#E2263A", "#B01230"),
                )
                for k in range(5):
                    for q in range(6):
                        ovale(
                            s * (0.9 + 0.86 * q),
                            -10.8 + 2.1 * k,
                            0.56,
                            0.72,
                            vifs[(k + q) % 6],
                        )
                remplir(
                    trace(
                        (s * 1.2, 0.3), (s * 1.4, -2.0), (s * 4.6, -2.0), (s * 6.4, 0.3)
                    ),
                    "#FFD23E",
                )
            tunique = trace(
                (-5.0, -25),
                (0, -26.4, 5.0, -25),
                (5.4, -18, 6.2, -10.6),
                (0, -8.6, -6.2, -10.6),
                (-5.4, -18, -5.0, -25),
            )
            remplir(tunique, degrade(-6, 0, 6, 0, "#F2344A", "#C81436", "#8E0E30"))
            with decoupe(tunique):
                for j in range(5):  # miroirs cousus
                    for i in range(5):
                        px, py = -4.6 + 2.3 * i, -23.4 + 3.0 * j
                        remplir(
                            trace(
                                (px, py - 1.05),
                                (px + 0.9, py),
                                (px, py + 1.05),
                                (px - 0.9, py),
                            ),
                            "#FFD23E",
                        )
                        remplir(
                            trace(
                                (px, py - 0.72),
                                (px + 0.6, py),
                                (px, py + 0.72),
                                (px - 0.6, py),
                            ),
                            "#D9F6FF",
                        )
                        ligne(px - 0.25, py + 0.15, px + 0.2, py - 0.3, "#FFFFFF", 0.17)
            for k in range(15):  # grelots et rubans
                px = -6.0 + 0.86 * k
                py = -10.6 + 1.0 * math.sin(math.pi * k / 14)
                ligne(px, py, px + alea.uniform(-0.3, 0.3), py + 2.2, vifs[k % 6], 0.5)
                ovale(px, py, 0.44, 0.44, "#FFD98A")
            for pts, s in (
                ([(-4.6, -23.4), (-9.4, -21.0), (-11.6, -27.0)], -1),
                ([(4.6, -23.4), (9.0, -19.6), (12.4, -22.0)], 1),
            ):
                axe = lisser(pts, 8)
                manche = ruban(axe, (1.8, 2.0, 1.5))
                remplir(manche, "#E2263A")
                for k in range(3, len(axe) - 1, 2):
                    ovale(axe[k][0], axe[k][1], 0.62, 1.3, vifs[k // 2 % 6])
                ovale(pts[2][0], pts[2][1], 1.1, 1.1, "#FFFFFF")
            # Fouet et vessie gonflée
            courbe(12.4, -22.4, 16.4, -26, 14.0, -30.6, "#7E4A2E", 0.36)
            ovale(
                13.8,
                -31.8,
                1.6,
                2.0,
                radial(13.2, -32.6, 2.6, "#FFF6E2", "#F2B48E", "#C8704E"),
            )
            # Masque : cornes hérissées, crocs, yeux exorbités
            for s in (-1, 1):
                corne = trace(
                    (s * 2.0, -33.4),
                    (s * 6.6, -34.0, s * 8.0, -39.6),
                    (s * 8.4, -43.6, s * 5.6, -45.4),
                    (s * 6.4, -40.6, s * 4.2, -38.6),
                    (s * 2.6, -37.2, s * 0.6, -36.2),
                )
                remplir(
                    corne, degrade(s * 1, 0, s * 8, 0, "#FFD23E", "#F2622E", "#C8182E")
                )
                for k in range(6):
                    t = k / 5
                    bx, by = (
                        s * (4.6 + 3.2 * math.sin(math.pi * 0.55 * (0.3 + t))),
                        -34.6 - 9.4 * t,
                    )
                    remplir(
                        trace(
                            (bx - 0.5, by + 0.4),
                            (bx + s * 1.7, by - 1.0),
                            (bx + 0.4, by - 0.9),
                        ),
                        "#FFF6E2",
                    )
                oreille = trace(
                    (s * 4.0, -31.4),
                    (s * 7.4, -33.0, s * 8.6, -31.4),
                    (s * 7.0, -28.8, s * 4.4, -28.0),
                )
                remplir(oreille, degrade(0, -33, 0, -28, "#1EB4A8", "#0E6E7E"))
            visage = trace(
                (0, -36.6),
                (4.8, -36.2, 5.0, -31.4),
                (5.2, -27.4, 3.4, -25.6),
                (1.8, -23.2, 0, -23.2),
                (-1.8, -23.2, -3.4, -25.6),
                (-5.2, -27.4, -5.0, -31.4),
                (-4.8, -36.2, 0, -36.6),
            )
            remplir(visage, radial(-1.4, -32, 9, "#3EDCC4", "#1E9EA0", "#0E5E78"))
            for s in (-1, 1):
                remplir(
                    trace(
                        (s * 0.6, -33.2),
                        (s * 2.4, -36.2, s * 4.8, -34.4),
                        (s * 3.2, -33.4, s * 0.6, -32.2),
                    ),
                    "#FFD23E",
                )
                ovale(s * 2.3, -31.8, 1.5, 1.4, "#FFFFFF")
                ovale(s * 2.1, -31.7, 0.95, 0.95, "#F2322E")
                ovale(s * 2.0, -31.6, 0.46, 0.5, "#140A18")
                ovale(s * 3.5, -28.6, 0.9, 0.7, rgba("#F2622E", 200))
            remplir(
                trace(
                    (-1.1, -29.6),
                    (0, -32.0, 1.1, -29.6),
                    (1.9, -28.4, 0, -28.2),
                    (-1.9, -28.4, -1.1, -29.6),
                ),
                "#0E5E78",
            )
            for s in (-1, 1):
                ovale(s * 0.62, -28.8, 0.36, 0.26, "#06283A")
            gueule = trace(
                (-3.6, -27.6),
                (0, -26.4, 3.6, -27.6),
                (3.0, -23.8, 0, -23.8),
                (-3.0, -23.8, -3.6, -27.6),
            )
            remplir(gueule, "#7E0E28")
            with decoupe(gueule):
                for k in range(8):
                    px = -3.2 + 0.9 * k
                    remplir(
                        trace(
                            (px - 0.42, -27.8),
                            (px, -25.8 if k not in (1, 6) else -24.4),
                            (px + 0.42, -27.8),
                        ),
                        "#FFFBEE",
                    )
                    remplir(
                        trace((px - 0.42, -23.4), (px, -24.7), (px + 0.42, -23.4)),
                        "#FFFBEE",
                    )
            trait(gueule, "#F2344A", 0.42)

    # 1.7 -- Roses de Bayahibe et oiseau national ------------------------------

    def rose(x, y, r, angle=0):
        corolle(x, y, r, 7, angle, "#F58CC0", "#FFD6EA", 0.52, 0, 0.92)
        corolle(x, y, r * 0.66, 5, angle + 25, "#FFA9D2", "#FFE6F2", 0.52, 0, 0.92)
        for k in range(17):
            a = k * 2.4
            d = r * 0.055 * math.sqrt(k)
            ovale(
                x + d * 1.15 * math.cos(a),
                y + d * math.sin(a),
                r * 0.062,
                r * 0.062,
                ("#F2A41E", "#FFD23E", "#E84E7E")[k % 3],
            )

    def rosier():
        alea = random.Random(9)
        for x, y, rx, ry in ((2, 90, 7, 6), (12, 91.4, 7, 5), (22, 93, 5, 3.4)):
            ovale(x, y, rx, ry, "#1E5E46")
        for _ in range(nombre(46)):
            x = alea.uniform(-1, 26)
            y = 94 - alea.random() * (12 - 0.36 * x)
            feuille(
                x,
                y,
                alea.uniform(-160, -20),
                alea.uniform(2.8, 4.4),
                1.15,
                alea.choice(("#2F8E50", "#1E7A4A", "#4EA85A")),
                "#B4E08A",
            )
        for x, y, r, a in (
            (4.0, 84.4, 3.3, 10),
            (13.6, 87.4, 3.0, 40),
            (3.0, 91.0, 2.5, 70),
            (21.4, 90.6, 2.4, 0),
            (10.6, 92.4, 1.9, 25),
        ):
            rose(x, y, r, a)

    def cigua(x, y, e):
        """Esclave palmiste, gorge blanche rayée de brun."""
        olive, sombre, creme = "#7E7250", "#4A3E3A", "#FFF6E2"
        alea = random.Random(31)
        with repere(x, y, e):
            for i in range(4):
                plume(
                    3.4 - 0.2 * i,
                    -3.0,
                    58 + 6 * i,
                    10.4,
                    1.05,
                    (sombre, "#6E6246")[i % 2],
                    rgba("#D9CC8E", 130),
                )
            corps = trace(
                (-0.4, -15.4),
                (4.4, -13.4, 5.2, -7.4),
                (5.4, -2.4, 3.2, -0.6),
                (0.4, 0.8, -2.6, -1.2),
                (-6.0, -4.4, -5.4, -9.0),
                (-4.8, -13.0, -4.0, -15.0),
            )
            remplir(corps, degrade(-6, 0, 5, 0, creme, creme, "#D9C8A8", olive))
            with decoupe(corps):
                for _ in range(nombre(76)):  # flammèches brunes
                    px, py = alea.uniform(-5.6, 3), alea.uniform(-15, -0.4)
                    courbe(
                        px, py, px + 0.25, py + 0.8, px + 0.1, py + 1.7, sombre, 0.34
                    )
            aile = trace(
                (0.8, -12.4),
                (5.4, -12.4, 6.2, -6.4),
                (7.2, -1.6, 7.8, 2.8),
                (4.4, 0.4, 2.2, -3.4),
                (-0.6, -8.4, 0.8, -12.4),
            )
            remplir(aile, degrade(0, -12, 8, 2, "#A89A62", olive, sombre))
            for i in range(6):
                plume(
                    3.4 + 0.42 * i,
                    -7.4 + 0.7 * i,
                    68 - 2 * i,
                    8.6 - 0.9 * i,
                    0.72,
                    (olive, "#6E7A3E")[i % 2],
                    rgba("#E2D89A", 170),
                )
            tete = trace(
                (-0.8, -20.4),
                (3.0, -19.8, 3.0, -16.6),
                (2.6, -13.6, -1.0, -13.4),
                (-5.0, -13.2, -5.4, -16.4),
                (-5.2, -20.4, -0.8, -20.4),
            )
            remplir(tete, degrade(-5, 0, 3, 0, "#7E6E5E", sombre))
            for _ in range(nombre(26)):
                px, py = alea.uniform(-4.4, 1.6), alea.uniform(-15.8, -13.4)
                ligne(px, py, px + 0.1, py + 1.0, creme, 0.24)
            remplir(
                trace(
                    (-4.9, -18.2),
                    (-7.4, -17.8, -8.8, -16.0),
                    (-6.8, -15.8, -4.8, -15.8),
                ),
                degrade(-9, 0, -5, 0, "#FFD98A", "#D99A4E"),
            )
            courbe(-8.4, -16.2, -6.6, -16.8, -4.9, -16.6, "#7E4E2E", 0.17)
            oeil(-3.0, -17.5, 0.72, "#C8502E")
            for px in (-1.4, 1.0):
                ligne(px, -0.8, px - 0.1, 1.2, "#4E444E", 0.44)
                for k in (-0.8, 0, 0.8):
                    ligne(px - 0.1, 1.2, px - 0.1 + k, 1.7, "#4E444E", 0.32)

    def larimar():
        """Frise de cabochons de larimar sertis d'argent."""
        alea = random.Random(296)
        remplir(rect(-1, 94, 102, 7), degrade(0, 94, 0, 100, "#0E3E7E", "#0A2A5E"))
        for y in (94, 99.7):
            remplir(rect(-1, y, 102, 0.42), "#E9F2FA")
        for i in range(12):
            x = 4.4 + 8.4 * i
            painter.setBrush(QBrush(degrade(0, 94.8, 0, 99.4, "#FFFFFF", "#A8B9CC")))
            painter.drawEllipse(QPointF(x, 97.1), 3.0, 2.15)
            pierre = QPainterPath()
            pierre.addEllipse(QPointF(x, 97.1), 2.55, 1.76)
            remplir(pierre, radial(x - 0.8, 96.4, 3.4, "#BFF2FA", "#4EC0E2", "#1E8EC4"))
            with decoupe(pierre):
                for k in range(6):
                    px, py = x + alea.uniform(-2.4, 2.4), 97.1 + alea.uniform(-1.6, 1.6)
                    courbe(
                        px - 1.6,
                        py + alea.uniform(-0.7, 0.7),
                        px,
                        py + alea.uniform(-0.8, 0.8),
                        px + 1.6,
                        py + alea.uniform(-0.7, 0.7),
                        rgba("#FFFFFF", 180),
                        0.2,
                    )
            halo(x - 0.9, 96.3, 0.9, 0.5, "#FFFFFF", 230)
            for a in range(4):
                plume(x + 4.2, 97.1, 90 * a + 45, 1.3, 0.4, "#F58CC0")
            ovale(x + 4.2, 97.1, 0.42, 0.42, "#FFD23E")

    # 1.8 -- Drapeau -----------------------------------------------------------

    def drapeau():
        l, h = 19.5, 13.0
        bleu, rouge = "#002D62", "#CE1126"
        with cadre_drapeau(l, h):
            painter.fillRect(QRectF(0, 0, l, h), QColor("#FFFFFF"))
            a, b = l * 13 / 30, h * 0.4
            for x, y, c in (
                (0, 0, bleu),
                (l - a, 0, rouge),
                (0, h - b, rouge),
                (l - a, h - b, bleu),
            ):
                painter.fillRect(QRectF(x, y, a, b), QColor(c))
            with repere(l / 2, h / 2, h / 13):  # armoiries
                for s, c in ((-1, "#1E7A3E"), (1, "#2F8E3E")):
                    for k in range(6):
                        ang = math.radians(90 - s * (20 + 24 * k))
                        ovale(
                            1.22 * math.cos(ang),
                            0.05 + 1.12 * math.sin(ang),
                            0.26,
                            0.2,
                            c,
                        )
                ecu = trace(
                    (-0.75, -0.8),
                    (0.75, -0.8),
                    (0.8, 0.4, 0, 0.95),
                    (-0.8, 0.4, -0.75, -0.8),
                )
                remplir(ecu, "#FFFFFF")
                with decoupe(ecu):
                    for x, y, c in (
                        (-0.8, -0.8, bleu),
                        (0.2, -0.8, rouge),
                        (-0.8, 0.2, rouge),
                        (0.2, 0.2, bleu),
                    ):
                        remplir(rect(x, y, 0.6, 0.7), c)
                remplir(rect(-0.22, -0.3, 0.44, 0.44), "#D9A43E")
                courbe(-1.0, -1.1, 0, -1.6, 1.0, -1.1, bleu, 0.34)
                courbe(-1.1, 1.2, 0, 1.6, 1.1, 1.2, rouge, 0.34)

    # 1.9 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        samana()
        baleine(27, 70.4, 0.98)
        ville()
        palmier_royal(58.6, 63.4, 22, 0.9)
        palmier_royal(98.6, 64, 25, 0.95)
        cathedrale(79, 65.6, 0.92)
        volee(((60, 24, 0.7), (64, 22, 0.5), (56, 27, 0.5)), "#5E5E8E")
        place()
        couple(46, 92.4, 0.98)
        diable(80.6, 92.2, 0.96)
        cigua(9.8, 82.6, 0.94)
        rosier()
        larimar()
        assombrir_bords("#1E1450", 90)
        drapeau()
    finally:
        painter.restore()
