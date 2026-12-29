################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.005 – Algérie                                                            #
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


def draw_algeria_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    Il neige parfois au Sahara : à Aïn Séfra, « la porte du désert », les dunes orange ont blanchi
    en 2016 et en 2018, et les habitants sont vite sortis faire de la luge. Ici, un dromadaire
    dévale la pente sur un tapis berbère, langue au vent, avec un fennec ravi : l'animal national a
    glissé ses immenses oreilles dans des chaussettes de laine. En bas, un petit fennec termine un
    dromadaire de neige. Derrière : une cité du M'zab et son minaret effilé, les pitons du Hoggar,
    l'arc de Trajan de Timgad ; à gauche, une roche peinte du Tassili n'Ajjer. Frise inspirée des
    bijoux kabyles, argent, émaux et corail.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (84.0, 22.0)
    VISAGES = (
        (49.6, 44.0, 8),
        (70.0, 48.0, 9),
        (72.8, 82.2, 7),
        (94.0, 76.4, 5),
    )  # sans flocons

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

    def pelage(points, ecart, l, dx, dy, couleurs, epaisseur, graine, n):
        """Poils courts plantés autour d'une ligne, couchés dans une direction."""
        if not detail:
            return
        alea = random.Random(graine)
        axe = lisser(points, 10)
        lots = [QPainterPath() for _ in couleurs]
        for _ in range(nombre(n)):
            x, y = alea.choice(axe)
            x += alea.uniform(-ecart, ecart)
            y += alea.uniform(-ecart, ecart) * 0.7
            k = alea.uniform(0.6, 1.2) * l
            lot = alea.choice(lots)
            lot.moveTo(x, y)
            lot.quadTo(x + dx * k * 0.6 + 0.1, y + dy * k * 0.4, x + dx * k, y + dy * k)
        for lot, c in zip(lots, couleurs):
            trait(lot, c, epaisseur)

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

    # 1.2 -- Le Sahara sous la neige -------------------------------------------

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
            QRectF(0, 0, 100, 74),
            degrade(0, 0, 0, 60, "#4A62CE", "#8E92EA", "#EAB2E2", "#FFD6B2", "#FFEEC2"),
        )
        halo(84, 22, 46, 34, "#FFD2EA", 190)
        halo(84, 22, 14, 14, "#FFFFFF", 220)
        ovale(84, 22, 4.6, 4.6, "#FFFFF2")
        alea = random.Random(8)
        for x, y, l, h in ((44, 9.0, 11, 3.4), (70, 13.6, 8, 2.6), (97, 8.0, 9, 3.0)):
            nuage(x, y, l, h, "#FFFFFF", "#FFE2E6", "#A29ADE", alea, 16)

    def piton(x, y, l, h, graine):
        """Cheminée volcanique du Hoggar : orgues verticales, sommet enneigé."""
        alea = random.Random(graine)
        pts = [
            (x - 1.5 * l, y),
            (x - 0.86 * l, y - 0.3 * h),
            (x - 0.66 * l, y - 0.7 * h),
            (x - 0.42 * l, y - 0.9 * h),
            (x - 0.1 * l, y - h),
            (x + 0.24 * l, y - 0.94 * h),
            (x + 0.5 * l, y - 0.74 * h),
            (x + 0.78 * l, y - 0.34 * h),
            (x + 1.5 * l, y),
        ]
        forme = trace(*lisser(pts, 4))
        remplir(forme, degrade(x - l, 0, x + l, 0, "#6E4A9E", "#A2629E", "#F2927E"))
        with decoupe(forme):
            for k in range(nombre(2.6 * l)):
                u = alea.uniform(-1.1, 1.1)
                xa, ya = x + 0.55 * u * l, y - h * alea.uniform(0.5, 1.0)
                yb = ya + h * alea.uniform(0.2, 0.5)
                ligne(
                    xa,
                    ya,
                    xa + 0.3 * u * l * (yb - ya) / h,
                    yb,
                    rgba("#4E2E82" if k % 2 else "#FFC29E", 130),
                    0.36,
                )
            dents = [
                (x - 2 * l, y - 1.2 * h),
                (x + 2 * l, y - 1.2 * h),
                (x + 2 * l, y - 0.62 * h),
            ]
            for k in range(15):
                u = 1.2 - 2.4 * k / 14
                dents.append(
                    (
                        x + u * l,
                        y
                        - h
                        * (
                            0.8
                            - 0.1 * abs(u)
                            + (0.1 if k % 2 else -0.09) * alea.uniform(0.5, 1.2)
                        ),
                    )
                )
            remplir(
                trace(*dents, (x - 2 * l, y - 0.62 * h)),
                degrade(x - l, 0, x + l, 0, "#BEBEF2", "#FFFFFF", "#FFF6E6"),
            )

    def cite_du_mzab():
        """Maisons cubiques en pyramide autour du minaret aux quatre pointes."""
        alea = random.Random(10)
        remplir(
            trace((-6, 60), (4, 44, 18, 38.0), (26, 36, 34, 48), (42, 60)), "#B2624E"
        )
        # Minaret
        remplir(
            trace((15.4, 40.0), (16.8, 22.4), (20.2, 22.4), (21.6, 40.0)),
            degrade(15.4, 0, 21.6, 0, "#B26E5E", "#F2AE72", "#FFDCA2"),
        )
        for x in (16.9, 18.0, 19.1, 20.2):
            remplir(trace((x - 0.36, 22.6), (x, 19.6), (x + 0.36, 22.6)), "#FFDCA2")
            ovale(x, 19.7, 0.24, 0.24, "#FFFFFF")
        remplir(rect(16.6, 22.0, 3.8, 0.7), "#FFFFFF")
        for y in (25.0, 28.6, 32.2):
            for x in (17.6, 19.4):
                remplir(rect(x - 0.36, y, 0.72, 1.3), "#6E3A4E")
        tons = (
            "#F2AE72",
            "#FFD29A",
            "#E28E62",
            "#FFE6C2",
            "#8EC2E6",
            "#F2B2A2",
            "#FFC88A",
        )
        for rang in range(6):
            y = 40.6 + 4.0 * rang
            demi = 5.6 + 4.2 * rang
            x = 18.0 - demi - alea.uniform(0, 1.5)
            while x < 18.0 + demi:
                l, h = alea.uniform(3.6, 5.6), alea.uniform(4.6, 6.8)
                ton = alea.choice(tons)
                remplir(
                    rect(x, y - h, l, h + 2),
                    degrade(
                        x,
                        0,
                        x + l,
                        0,
                        mix(ton, "#6E3E7E", 0.34),
                        ton,
                        mix(ton, "#FFFFFF", 0.2),
                    ),
                )
                remplir(
                    trace(
                        (x - 0.2, y - h + 0.5),
                        (x - 0.1, y - h - 0.8, x + 0.5 * l, y - h - 0.7),
                        (x + l + 0.1, y - h - 0.8, x + l + 0.2, y - h + 0.5),
                    ),
                    "#FFFFFF",
                )
                for k in range(2):
                    if alea.random() < 0.72:
                        remplir(
                            rect(x + l * (0.24 + 0.4 * k), y - 0.62 * h, 0.6, 0.9),
                            "#7E3E5E",
                        )
                if alea.random() < 0.3:
                    remplir(
                        trace(
                            (x + 0.36 * l, y + 2),
                            (x + 0.36 * l, y - 0.1 * h),
                            (x + 0.5 * l, y - 0.34 * h, x + 0.64 * l, y - 0.1 * h),
                            (x + 0.64 * l, y + 2),
                        ),
                        "#5E9EC2",
                    )
                x += l * alea.uniform(0.86, 1.0)

    def arc_de_trajan(x, y, e):
        """Timgad : trois baies, colonnes et frontons courbes, neige sur l'attique."""
        ocre, clair, ombre = "#F2BE7E", "#FFE6B6", "#A2627A"
        with repere(x, y, e):
            for u, h in (
                (-15.0, 6.4),
                (-12.0, 9.4),
                (11.4, 9.4),
                (14.4, 5.0),
            ):  # colonnade en ruine
                remplir(
                    rect(u - 0.7, -h, 1.4, h),
                    degrade(u - 0.7, 0, u + 0.7, 0, ombre, ocre, clair),
                )
                remplir(rect(u - 1.0, -h - 0.4, 2.0, 0.9), clair)
                remplir(
                    trace((u - 1.1, -h - 0.3), (u, -h - 1.9, u + 1.1, -h - 0.3)),
                    "#FFFFFF",
                )
            remplir(
                rect(-9.0, -15.6, 18.0, 15.6),
                degrade(-9, 0, 9, 0, "#C2826E", ocre, clair),
            )
            for u, w, h in ((-5.9, 1.35, 7.0), (0, 2.5, 10.4), (5.9, 1.35, 7.0)):
                baie = trace(
                    (u - w, 0),
                    (u - w, -h + w),
                    (u - w, -h - 0.1 * w, u, -h - 0.1 * w),
                    (u + w, -h - 0.1 * w, u + w, -h + w),
                    (u + w, 0),
                )
                remplir(baie, degrade(0, -h, 0, 0, "#6E4A8E", "#C28EB2"))
                remplir(
                    trace(
                        (u - w, 0),
                        (u - w, -h + w),
                        (u - w, -h - 0.1 * w, u, -h - 0.1 * w),
                        (u - 0.5 * w, -h + 0.6 * w, u - 0.5 * w, 0),
                    ),
                    rgba("#4E2E6E", 120),
                )
            for u in (-5.9, 5.9):
                remplir(rect(u - 1.0, -11.2, 2.0, 2.8), ombre)
                trait(
                    trace((u - 2.2, -12.0), (u, -14.6, u + 2.2, -12.0), ferme=False),
                    clair,
                    0.6,
                )
            for u in (-8.3, -3.4, 3.4, 8.3):
                remplir(
                    rect(u - 0.5, -11.8, 1.0, 11.8),
                    degrade(u - 0.5, 0, u + 0.5, 0, ombre, clair),
                )
            remplir(rect(-9.6, -15.8, 19.2, 1.0), clair)
            remplir(
                trace(
                    (-9.6, -15.6),
                    (-9.0, -17.4, -4, -17.0),
                    (2, -18.0, 5, -17.2),
                    (9.2, -17.4, 9.6, -15.6),
                ),
                "#FFFFFF",
            )

    def dune(crete, tons, bandes, graine):
        """Sable orange, neige retenue dans les rides du vent."""
        corps = trace(*crete, (104, 96), (-4, 96))
        haut = min(y for _, y in crete)
        remplir(corps, degrade(0, haut, 0, 94, *tons))
        alea = random.Random(graine)
        with decoupe(corps):
            for k in range(bandes):
                d = (k / bandes) ** 1.15 * 38
                pts = [
                    (
                        x,
                        y
                        + d
                        + 1.5 * math.sin(0.11 * x + 1.7 * k)
                        + alea.uniform(-0.5, 0.5),
                    )
                    for x, y in crete[:: max(1, len(crete) // 14)]
                ]
                larg = [(0.5 + 0.075 * d) * alea.uniform(0.35, 1.5) for _ in range(9)]
                axe = lisser(pts, 5)
                remplir(
                    ruban([(x + 0.2, y + 0.55) for x, y in axe], larg),
                    rgba("#A24A62", 90),
                )
                remplir(ruban(axe, larg), "#FFFFFF" if k % 3 else "#F2EEFF")
        trait(trace(*crete, ferme=False), "#FFFFFF", 0.9)

    def palmier_blanc(x, pied, hx, hy, e, graine):
        palmier(
            x,
            pied,
            hx,
            hy,
            e,
            graine,
            ("#3E8E5E", "#2E7E62", "#5EAE5E"),
            ("#6E4252", "#C28A6A"),
            "#FFE6A2",
            "#C2662E",
        )
        for dx, dy in (
            (-5.6, -0.6),
            (-3.2, -3.0),
            (0.2, -3.8),
            (3.6, -2.8),
            (5.8, 0.0),
        ):
            courbe(
                hx,
                hy - 0.4 * e,
                hx + 0.5 * dx * e,
                hy + (min(0, dy) - 1.9) * e,
                hx + dx * e,
                hy + dy * e,
                "#FFFFFF",
                0.5 * e,
            )

    def roche_peinte():
        """Abri du Tassili : troupeau, archer et danseurs à l'ocre rouge."""
        contour = trace(
            (-3, 95),
            (-3, 74.0),
            (2, 70.4, 9, 71.4),
            (17, 71.0, 20.6, 76.0),
            (24.0, 82, 22.0, 88),
            (23, 92, 21, 95),
        )
        remplir(contour, degrade(0, 72, 24, 94, "#E2A272", "#D2825E", "#8E4A5E"))
        with decoupe(contour):
            alea = random.Random(4)
            for _ in range(nombre(60)):
                ovale(
                    alea.uniform(0, 23),
                    alea.uniform(72, 94),
                    alea.uniform(0.2, 0.7),
                    0.24,
                    rgba(alea.choice(("#FFD2A2", "#7E3E4E")), 110),
                )
            ocre, blanc = "#8E2430", "#FFF2DE"
            for x, y, e, s, c in (
                (5.0, 81.4, 1.0, 1, ocre),
                (13.4, 79.6, 0.86, 1, blanc),
                (6.4, 88.4, 0.9, -1, blanc),
            ):  # bœufs
                with repere(x, y, e, 0, s):
                    remplir(
                        trace(
                            (-3.0, -1.2),
                            (-1.0, -2.4, 2.0, -1.6),
                            (3.4, -2.2),
                            (4.4, -1.2),
                            (3.2, -0.6),
                            (2.4, 0.6, -1.6, 0.6),
                            (-3.0, 0.4, -3.0, -1.2),
                        ),
                        c,
                    )
                    for u in (-2.2, -1.2, 1.2, 2.0):
                        ligne(u, 0.2, u - 0.2, 2.6, c, 0.44)
                    courbe(3.4, -2.0, 2.6, -3.8, 4.0, -4.4, c, 0.36)
                    courbe(3.8, -1.9, 4.4, -3.6, 5.4, -3.6, c, 0.36)
                    courbe(-3.0, -1.0, -4.0, 0.2, -3.6, 1.6, c, 0.3)
            for x, y, e, c in (
                (14.8, 90.0, 1.0, ocre),
                (18.6, 87.6, 0.84, ocre),
            ):  # archer et danseur
                with repere(x, y, e):
                    ovale(0, -5.0, 0.7, 0.8, c)
                    ligne(0, -4.4, 0.2, -1.8, c, 0.8)
                    ligne(0.2, -1.8, -1.6, 0.4, c, 0.5)
                    ligne(0.2, -1.8, 1.8, 0.0, c, 0.5)
                    ligne(0, -3.8, 2.2, -3.8, c, 0.4)
                    ligne(0, -3.8, -1.8, -4.6, c, 0.4)
            courbe(17.2, 83.4, 19.4, 86.2, 17.4, 89.0, ocre, 0.34)
        remplir(
            trace(
                (-3, 76.0),
                (-3, 73.4),
                (2, 69.6, 9, 70.4),
                (17, 70.0, 20.8, 75.4),
                (21.6, 77.4),
                (18.4, 74.8, 16.0, 75.2),
                (12.0, 73.0, 9.0, 74.6),
                (5.0, 73.4, 2.0, 75.4),
                (-3, 76.0),
            ),
            "#FFFFFF",
        )

    # 1.3 -- La descente -------------------------------------------------------

    def tapis():
        """Tapis à losanges, l'avant relevé comme une luge."""
        rouge, nuit, creme, safran = "#D2263E", "#22265E", "#FFF2DA", "#FFB62E"
        axe = lisser(
            [
                (-22.0, 0.8),
                (-8.0, 1.0),
                (6.0, 0.9),
                (15.6, 0.4),
                (21.6, -2.4),
                (22.8, -7.4),
                (19.4, -9.4),
            ],
            12,
        )
        for k in range(7):  # franges
            courbe(
                -21.6,
                -1.2 + 0.7 * k,
                -23.4,
                -1.6 + 0.7 * k,
                -24.6,
                -2.4 + 0.8 * k,
                creme,
                0.34,
            )
        remplir(ruban(axe, (2.7, 2.7)), rouge)
        for a, b, c in (
            (-1.0, -0.8, nuit),
            (-0.8, -0.66, safran),
            (0.66, 0.8, safran),
            (0.8, 1.0, nuit),
        ):
            remplir(ruban(axe, (2.7, 2.7), a, b), c)
        n = len(axe)
        for i in range(3, n - 2, 6):
            (xa, ya), (x, y), (xb, yb) = axe[i - 1], axe[i], axe[i + 1]
            with repere(x, y, 1, math.degrees(math.atan2(yb - ya, xb - xa))):
                for q, c in ((1.62, nuit), (1.12, creme), (0.62, safran)):
                    remplir(trace((-1.25 * q, 0), (0, -q), (1.25 * q, 0), (0, q)), c)

    def gerbe():
        """Neige et sable soulevés par le tapis."""
        alea = random.Random(13)
        for x, y, r in (
            (-26, 0, 4.4),
            (-31, -2.6, 3.8),
            (-23, 3.2, 4.0),
            (-36, -1.0, 3.0),
            (-28, -5.6, 2.8),
            (17, 4.4, 3.6),
            (22, 3.0, 3.8),
            (26.4, 0.6, 3.0),
            (12, 5.0, 2.8),
            (29.6, -1.8, 2.0),
        ):
            for _ in range(4):
                ovale(
                    x + alea.uniform(-1.4, 1.4),
                    y + alea.uniform(-1.2, 1.2),
                    r * alea.uniform(0.5, 0.8),
                    r * alea.uniform(0.45, 0.7),
                    alea.choice(("#FFFFFF", "#F2F0FF", "#E2E2FA")),
                )
        for _ in range(nombre(70)):
            if alea.random() < 0.6:
                x, y = -26 - abs(alea.gauss(0, 8)), alea.gauss(-4, 4)
            else:
                x, y = 26 + abs(alea.gauss(0, 4)), alea.gauss(-2, 3)
            r = alea.uniform(0.2, 0.7)
            ovale(x, y, r, r, alea.choice(("#FFFFFF", "#FFFFFF", "#FF9E4E")))

    def dromadaire():
        """Baraqué sur son tapis, cou tendu, langue au vent."""
        clair, moyen, fonce, noir = "#FFD69A", "#E2A562", "#A2683E", "#3A2030"
        # Queue au vent, pattes repliées du côté opposé
        membre([(-14.8, -11.4), (-18.6, -13.6), (-22.6, -12.4)], (0.9, 0.7, 0.5), moyen)
        remplir(
            trace(
                (-21.6, -13.0),
                (-25.4, -14.4, -28.4, -11.0),
                (-24.6, -10.0, -22.0, -11.6),
            ),
            fonce,
        )
        corps = trace(
            (-15.6, -7.6),
            (-16.4, -14.4, -10.8, -15.4),
            (-9.0, -16.6, -8.0, -21.0),
            (-5.4, -27.6, -2.2, -20.8),
            (-0.8, -16.4, 4.4, -15.4),
            (10.0, -14.6, 11.2, -10.2),
            (11.0, -3.6, 5.0, -2.0),
            (-6.0, -0.4, -13.0, -1.8),
            (-15.4, -3.4, -15.6, -7.6),
        )
        remplir(corps, degrade(-6, -22, 2, -1, clair, moyen, fonce))
        if detail:
            pelage(
                [(-7.0, -19.4), (-5.0, -22.0), (-3.4, -20.4)],
                0.8,
                1.6,
                -0.7,
                0.5,
                (fonce, clair),
                0.24,
                6,
                60,
            )
            pelage(
                [(-12.0, -11.0), (-4.0, -10.0), (4.0, -9.0)],
                2.4,
                1.7,
                -0.8,
                0.4,
                (rgba(fonce, 120), rgba(clair, 170)),
                0.2,
                7,
                60,
            )
        # Cuisse et jambe arrière, puis avant
        ovale(-9.4, -6.6, 5.8, 5.2, degrade(-14, -11, -5, -2, clair, moyen))
        courbe(-6.4, -11.0, -2.8, -8.0, -4.4, -3.8, rgba(fonce, 170), 0.4)
        membre([(-12.4, -3.2), (-6.0, -2.2), (0.6, -1.8)], (2.0, 1.7, 1.4), moyen)
        remplir(trace((-0.4, -3.2), (3.0, -3.4, 3.6, -0.8), (-0.4, -0.6)), fonce)
        # Encolure
        cou = lisser(
            [(6.0, -10.0), (12.8, -9.4), (17.2, -14.4), (17.0, -22.6), (18.0, -28.6)], 9
        )
        remplir(
            ruban(cou, (5.2, 4.3, 3.3, 2.7, 2.7)), degrade(10, 0, 21, 0, moyen, clair)
        )
        if detail:
            pelage(cou[8:28], 1.0, 2.0, -0.8, 0.7, (fonce, clair), 0.26, 8, 60)
        membre(
            [(6.8, -8.0), (13.0, -3.4), (7.4, -1.6)],
            (3.2, 2.0, 1.5),
            degrade(4, -9, 13, -2, clair, moyen),
        )
        ovale(13.0, -3.2, 1.5, 1.3, fonce)
        # Couverture de selle à pompons
        selle = trace(
            (-1.4, -16.6),
            (1.0, -15.6, 5.6, -15.2),
            (7.0, -11.0, 6.2, -6.0),
            (1.6, -5.0, -3.0, -6.4),
            (-3.4, -11.6, -1.4, -16.6),
        )
        remplir(selle, "#2E8E72")
        with decoupe(selle):
            for k, c in enumerate(("#FFD24E", "#FFF2DA", "#E2344E", "#FFD24E")):
                courbe(
                    -5,
                    -15.2 + 2.7 * k,
                    1.6,
                    -13.0 + 2.7 * k,
                    9,
                    -14.6 + 2.7 * k,
                    c,
                    0.9,
                )
        for k in range(5):
            ovale(
                -2.6 + 2.1 * k,
                -5.8 + (0.7 if 0 < k < 4 else 0),
                0.86,
                0.86,
                ("#E2344E", "#FFD24E")[k % 2],
            )
        # Tête
        with repere(18.2, -30.6, 1.06, -10):
            remplir(
                trace((-2.0, -2.8), (-6.4, -5.2, -7.2, -3.0), (-5.6, -0.8, -2.2, -0.6)),
                moyen,
            )
            # Mâchoire basse, langue qui claque au vent
            remplir(
                trace(
                    (0.4, 1.2),
                    (4.0, 3.2, 8.4, 4.0),
                    (10.6, 4.8, 9.2, 6.6),
                    (5.0, 8.0, 0.4, 5.6),
                    (-2.0, 3.6, 0.4, 1.2),
                ),
                degrade(0, 1, 0, 7, moyen, fonce),
            )
            remplir(trace((1.6, 1.2), (9.4, 1.4), (8.6, 4.6), (4.0, 4.6)), "#7E1E3E")
            remplir(rect(6.4, 3.2, 2.6, 1.3), "#FFFFFF")
            langue = lisser(
                [(6.6, 3.4), (4.0, 6.6), (0.0, 6.0), (-4.0, 8.6), (-8.0, 7.2)], 8
            )
            remplir(ruban(langue, (0.8, 1.3, 1.4, 1.5, 1.4)), "#FF6E8E")
            ovale(-8.2, 7.1, 1.6, 1.4, "#FF6E8E")
            trait(trace(*langue[3:-3], ferme=False), "#D23E66", 0.3)
            tete = trace(
                (-3.4, 1.0),
                (-4.0, -4.0, 0.6, -4.4),
                (3.8, -4.4, 6.4, -2.6),
                (10.4, -2.8, 11.6, -0.6),
                (12.4, 1.4, 10.6, 2.2),
                (7.0, 1.8, 4.0, 2.2),
                (0.6, 4.4, -1.6, 3.6),
                (-3.2, 2.8, -3.4, 1.0),
            )
            remplir(tete, degrade(0, -4, 2, 4, clair, clair, moyen))
            remplir(rect(7.0, 1.7, 3.0, 1.3), "#FFFFFF")
            for u in (8.0, 9.0):
                ligne(u, 1.8, u, 2.9, "#C2A2B2", 0.2)
            ovale(10.4, -0.9, 0.7, 0.34, noir)
            remplir(
                trace((-1.6, -3.8), (-0.4, -6.2, 1.6, -5.6), (2.8, -5.4, 2.4, -3.8)),
                fonce,
            )  # toupet
            # Œil écarquillé
            ovale(2.8, -2.0, 2.2, 2.3, noir)
            ovale(2.8, -2.0, 1.85, 1.95, "#FFFFFF")
            ovale(3.5, -1.7, 0.85, 0.95, noir)
            ovale(3.7, -2.1, 0.3, 0.32, "#FFFFFF")
            for u, v in ((1.4, -4.8), (2.8, -5.2), (4.2, -4.8)):
                ligne(2.8 + 0.72 * (u - 2.8), -3.9, u - 0.3, v, noir, 0.36)
            # Licol à pompons
            courbe(5.8, -2.8, 6.6, 0.0, 5.4, 2.2, "#E2344E", 0.8)
            courbe(5.6, -0.2, 1.0, 1.4, -2.8, -0.4, "#E2344E", 0.7)
            for u, v, c in (
                (6.1, -2.6, "#FFD24E"),
                (6.2, 0.0, "#2E8E72"),
                (-2.6, -0.2, "#FFD24E"),
            ):
                ovale(u, v, 0.8, 0.8, c)

    def oreille(x, y, angle, l, tons):
        """Oreille de fennec : pavillon rose à la base, chaussette rayée à pompon en haut."""
        with repere(x, y, l / 12, angle):
            forme = trace(
                (-1.9, 1.4),
                (-5.4, -4.6, -4.0, -8.6),
                (-3.0, -12.4, -0.6, -14.6),
                (0, -15.2, 0.6, -14.6),
                (3.0, -12.4, 4.0, -8.6),
                (5.4, -4.6, 1.9, 1.4),
            )
            remplir(forme, "#E2A262")
            remplir(
                trace(
                    (-0.9, 1.0),
                    (-3.8, -4.0, -3.0, -8.4),
                    (3.0, -8.4),
                    (3.8, -4.0, 0.9, 1.0),
                ),
                "#FFC2B6",
            )
            for u in (-1.3, 0.0, 1.3):
                courbe(0.6 * u, 0.4, 1.3 * u, -2.6, 1.4 * u, -5.6, "#FFF2DE", 0.5)
            with decoupe(forme):
                remplir(rect(-6, -16, 12, 8.6), tons[0])
                for k in range(3):
                    courbe(
                        -6,
                        -10.0 - 2.4 * k,
                        0,
                        -9.0 - 2.4 * k,
                        6,
                        -10.0 - 2.4 * k,
                        tons[1],
                        1.1,
                    )
            membre([(-3.9, -7.6), (0, -7.0), (3.9, -7.6)], (0.95, 1.0, 0.95), "#FFFFFF")
            for u in (-3.0, -1.8, -0.6, 0.6, 1.8, 3.0):
                ligne(u, -8.0, u, -6.5, "#C2BEDE", 0.24)
            ovale(0, -15.6, 1.8, 1.8, "#FFFFFF")

    def tete_de_fennec():
        """De face. Origine au milieu du visage, demi-largeur 5."""
        sable, creme, noir = "#F2BE82", "#FFF2DE", "#2A1A2A"
        face = trace(
            (-4.6, -1.8),
            (-3.6, -5.0, 0, -5.0),
            (3.6, -5.0, 4.6, -1.8),
            (5.8, 0.6, 5.0, 1.6),
            (2.6, 3.6, 0.9, 5.0),
            (0, 5.8, -0.9, 5.0),
            (-2.6, 3.6, -5.0, 1.6),
            (-5.8, 0.6, -4.6, -1.8),
        )
        remplir(face, degrade(0, -5, 0, 5, "#F2B06E", sable, creme))
        with decoupe(face):
            for s in (-1, 1):
                remplir(
                    trace(
                        (0.4 * s, 1.0), (2.0 * s, 0.6, 6 * s, -0.6), (6 * s, 6), (0, 6)
                    ),
                    creme,
                )
        for s in (-1, 1):
            ovale(2.2 * s, -0.7, 1.15, 1.4, noir)
            ovale(2.2 * s + 0.35, -1.2, 0.42, 0.48, "#FFFFFF")
            courbe(1.2 * s, -3.0, 2.4 * s, -3.6, 3.6 * s, -2.7, "#A2683E", 0.36)
            ovale(3.3 * s, 1.5, 0.85, 0.55, rgba("#FF7E7E", 170))
        remplir(
            trace(
                (-1.1, 2.9),
                (0, 2.5, 1.1, 2.9),
                (0.8, 4.8, 0, 4.8),
                (-0.8, 4.8, -1.1, 2.9),
            ),
            "#A21E3E",
        )
        ovale(0, 2.0, 0.85, 0.62, noir)

    def queue_de_fennec():
        """Elle flotte derrière la bosse."""
        axe = lisser([(-1.6, -3.0), (-7.0, -9.4), (-13.0, -11.0), (-19.0, -8.6)], 8)
        remplir(
            ruban(axe, (1.4, 2.6, 2.8, 0.4)),
            degrade(-19, 0, -3, 0, "#4A2E3E", "#E2A262", "#F2BE82"),
        )

    def fennec():
        """Passager enchanté, bras levés. Origine à l'assise."""
        sable, creme = "#F2BE82", "#FFF2DE"
        membre([(-2.2, -6.6), (-5.8, -8.6), (-7.0, -12.6)], (1.2, 1.0, 0.9), "#DCA268")
        corps = trace(
            (-3.2, 0.4), (-4.2, -4.6, -2.2, -8.4), (2.2, -8.4), (4.2, -4.6, 3.2, 0.4)
        )
        remplir(corps, sable)
        with decoupe(corps):
            ovale(0.4, -3.6, 2.2, 4.4, creme)
        membre([(1.8, -0.8), (5.2, -0.4), (6.2, 2.4)], (1.5, 1.2, 1.0), sable)
        ovale(6.6, 3.2, 1.4, 0.9, creme)
        membre([(2.2, -6.6), (6.4, -7.8), (8.0, -11.8)], (1.2, 1.0, 0.9), sable)
        for x, y in ((-7.2, -13.6), (8.2, -12.8)):
            ovale(x, y, 1.35, 1.35, creme)
        oreille(-2.8, -15.6, -50, 14.6, ("#E2344E", "#FFFFFF"))
        oreille(2.6, -16.2, -6, 14.6, ("#E2344E", "#FFFFFF"))
        with repere(0.2, -12.0, 1.0, 4):
            tete_de_fennec()

    # 1.4 -- Le dromadaire de neige --------------------------------------------

    def bonhomme():
        """Dromadaire de neige : dattes, palme et chèche bleu."""
        halo(0, 0.4, 12, 2.0, "#7E3E6E", 150)
        fronde(-6.6, -5.0, 200, 6.4, "#3E8E5E", "#A2DA8E", 0.1, 0.4, 8)
        ombre = "#B6B6EA"
        boules = (
            (-4.6, -1.6, 2.5, 2.1),
            (3.8, -1.6, 2.5, 2.1),
            (-0.4, -6.0, 6.8, 4.0),
            (-1.4, -11.0, 3.3, 3.2),
            (5.8, -9.6, 2.5, 2.7),
            (7.6, -13.4, 2.0, 2.4),
            (8.6, -17.2, 2.6, 2.4),
            (12.0, -16.2, 2.6, 1.7),
        )
        for x, y, rx, ry in boules:
            ovale(x, y, rx + 0.25, ry + 0.25, ombre)
            ovale(x + 0.12 * rx, y - 0.12 * ry, 0.86 * rx, 0.86 * ry, "#FFFFFF")
        # Chèche indigo, yeux et sourire en dattes
        membre([(6.2, -11.6), (7.8, -10.8), (9.4, -11.8)], (0.9, 1.1, 0.9), "#2E46B2")
        membre([(6.6, -11.4), (5.2, -8.4), (6.0, -5.6)], (0.9, 1.1, 0.9), "#4662D2")
        membre([(6.6, -18.8), (8.4, -20.0), (10.4, -18.8)], (0.8, 1.0, 0.8), "#2E46B2")
        ovale(9.8, -17.4, 0.62, 0.7, "#4A1E2E")
        ovale(10.0, -17.7, 0.2, 0.2, "#FFFFFF")
        ovale(13.8, -16.8, 0.44, 0.36, "#8E3E2E")
        courbe(10.8, -15.0, 12.4, -14.5, 13.8, -15.2, "#8E3E2E", 0.4)

    def petit_fennec():
        """Il pose la dernière datte."""
        sable = "#F2BE82"
        halo(0, 0.4, 7, 1.4, "#7E3E6E", 150)
        remplir(
            ruban(
                lisser([(-1.8, -1.4), (-5.6, -1.6), (-8.2, -4.8)], 7), (1.0, 1.9, 0.5)
            ),
            degrade(-8, 0, -2, 0, "#4A2E3E", sable),
        )
        corps = trace(
            (-3.2, 0), (-3.8, -4.6, -2.0, -7.8), (2.0, -7.8), (3.8, -4.6, 3.2, 0)
        )
        remplir(corps, "#FFB23E")
        ligne(0.2, -7.2, 0.2, -0.6, "#D27E2E", 0.3)
        for x in (-1.8, 1.8):
            ovale(x, 0, 1.6, 0.8, sable)
        membre([(-2.0, -6.0), (-4.6, -4.2), (-4.0, -2.4)], (1.1, 1.0, 0.9), "#F29E2E")
        membre([(2.0, -6.0), (5.0, -6.2), (6.6, -8.8)], (1.1, 1.0, 0.9), "#FFB23E")
        ovale(7.0, -9.6, 1.1, 1.1, sable)
        ovale(7.8, -10.8, 0.6, 1.0, "#7E2E2E")
        oreille(-2.5, -14.2, -26, 10.6, ("#2E9EB2", "#FFE28E"))
        oreille(2.5, -14.2, 26, 10.6, ("#2E9EB2", "#FFE28E"))
        with repere(0, -11.0, 0.94):
            tete_de_fennec()

    # 1.5 -- Frise et drapeau --------------------------------------------------

    def frise():
        """Bijou kabyle : argent, émaux bleu, vert et jaune, sabliers de corail."""
        painter.fillRect(
            QRectF(-1, 92.9, 102, 8), degrade(0, 93, 0, 100, "#F2F6FA", "#B2BECE")
        )
        bleu, vert, jaune, corail = "#1E5AB2", "#1E9A66", "#FFC22E", "#E8402E"
        pas = 100 / 12
        for k in range(-1, 13):
            x = pas * (k + 0.5)
            for s in (-1, 1):
                remplir(
                    trace(
                        (x + 0.6 * s, 94.0), (x + 3.7 * s, 94.0), (x + 2.2 * s, 96.4)
                    ),
                    bleu,
                )
                remplir(
                    trace(
                        (x + 0.6 * s, 99.4), (x + 3.7 * s, 99.4), (x + 2.2 * s, 97.0)
                    ),
                    vert,
                )
                remplir(
                    trace(
                        (x + 1.3 * s, 96.7), (x + 0.4 * s, 95.1), (x + 0.4 * s, 98.3)
                    ),
                    jaune,
                )
            for y in (94.0, 99.4):
                ovale(x + pas / 2, y, 0.3, 0.3, "#FFFFFF")
            for y in (95.0, 98.4):  # sablier de corail
                remplir(
                    trace(
                        (x + pas / 2 - 1.5, y),
                        (x + pas / 2 + 1.5, y),
                        (x + pas / 2, 96.7),
                    ),
                    corail,
                )
        ligne(-1, 92.9, 101, 92.9, "#4E5A7E", 0.6)

    def drapeau():
        """Vert et blanc, croissant et étoile rouges."""
        h = 12.6
        l = 1.5 * h
        with cadre_drapeau(l, h):
            painter.fillRect(QRectF(0, 0, l, h), QColor("#FFFFFF"))
            remplir(rect(-1, -1, l / 2 + 1, h + 2), "#006633")
            croissant(l / 2, h / 2, h / 4, 0.06 * h, 0, h / 5, "#D21034")
            remplir(etoile(l / 2 + 0.098 * h, h / 2, h / 8, 0.382, 5, 0), "#D21034")

    # 1.6 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        for x, y, l, h, g in (
            (50.0, 60.0, 4.6, 15.0, 5),
            (96.0, 62.0, 7.0, 24.0, 3),
            (62.0, 62.0, 7.6, 25.0, 1),
            (79.0, 63.0, 6.6, 20.0, 2),
        ):
            piton(x, y, l, h, g)
        halo(74, 62, 40, 8, "#FFDCC2", 210)
        cite_du_mzab()
        dune(
            lisser(
                [
                    (-4, 62.0),
                    (20, 59.0),
                    (44, 60.4),
                    (70, 62.6),
                    (88, 60.4),
                    (104, 61.4),
                ],
                8,
            ),
            ("#FFAE6E", "#F2824E", "#D2622E"),
            7,
            4,
        )
        palmier_blanc(99.0, 74.0, 97.4, 61.0, 0.86, 2)
        arc_de_trajan(87.0, 73.4, 0.72)
        palmier_blanc(76.4, 76.0, 77.4, 66.0, 0.62, 5)
        pente = lisser(
            [(-4, 54.6), (14, 61.4), (38, 70.4), (58, 77.0), (76, 80.0), (104, 78.6)], 9
        )
        dune(pente, ("#FFA24E", "#F27E3E", "#C24E2E"), 12, 6)
        trait(
            trace(*[(x, y + 0.7) for x, y in pente[4:20]], ferme=False), "#F2824E", 2.2
        )
        trait(
            trace(*[(x, y - 0.6) for x, y in pente[4:20]], ferme=False), "#FFFFFF", 0.6
        )
        with repere(38.6, 69.0, 0.96, 20):
            tapis()
            with repere(1.8, -15.8):
                queue_de_fennec()
            dromadaire()
            with repere(1.8, -15.8):
                fennec()
            gerbe()
        roche_peinte()
        with repere(86.0, 91.4, 0.88):
            bonhomme()
        with repere(72.8, 91.6, 0.84):
            petit_fennec()
        flocons = random.Random(21)
        for _ in range(nombre(110)):
            x, y, r = (
                flocons.uniform(0, 100),
                flocons.uniform(2, 91),
                flocons.uniform(0.18, 0.56),
            )
            if all(math.hypot(x - a, y - b) > d for a, b, d in VISAGES):
                ovale(x, y, r, r, rgba("#FFFFFF", 225))
        assombrir_bords("#4E2A7E", 40)
        frise()
        drapeau()
    finally:
        painter.restore()
