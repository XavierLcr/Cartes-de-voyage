################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.142 – Îles Marshall                                                      #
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


def draw_marshall_islands_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    Peu avant l'aube, une grande pirogue à balancier file entre les atolls. Son navigateur
    est couché, yeux fermés : les « ri-meto » se repéraient en sentant avec leur corps
    comment les houles se croisent et se courbent autour des îles. Ces houles étaient
    apprises à terre sur des cartes de baguettes, où des cauris marquent les îles : celle
    du premier plan est restée sur sa natte, gardée par un crabe de cocotier, plus gros
    arthropode terrestre du monde. La frise imite les nattes tressées « jaki-ed ».

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (16, 47)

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

    def etoiles(n, bas, alea):
        """Ciel étoilé, plus clairsemé vers l'horizon."""
        for _ in range(nombre(n)):
            x, y = alea.uniform(0, 100), bas * alea.random() ** 1.4
            r = alea.uniform(0.07, 0.2) if alea.random() < 0.9 else 0.3
            ovale(
                x,
                y,
                r,
                r,
                rgba(
                    alea.choice(("#FFFFFF", "#FFF1CE", "#CFE3FF")),
                    (1 - 0.75 * y / bas) * alea.uniform(120, 255),
                ),
            )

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

    # 1.2 -- Nuit d'étoiles et atolls ------------------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 52),
            degrade(0, 0, 0, 50, "#060A32", "#12256E", "#1E5EA2", "#4EB2B8", "#FFE2A2"),
        )
        alea = random.Random(1200)
        with repere(70, 14, 1, -28):  # voie lactée
            for k in range(12):
                halo(
                    -44 + 8 * k,
                    1.6 * math.sin(k),
                    11,
                    4.6 + 1.4 * math.sin(1.7 * k),
                    "#B2C2FF",
                    60,
                )
            for _ in range(nombre(120)):
                r = alea.uniform(0.06, 0.18)
                ovale(
                    alea.uniform(-50, 50),
                    alea.gauss(0, 3.0),
                    r,
                    r,
                    rgba("#FFFFFF", 200),
                )
        etoiles(150, 42, alea)
        for x, y, r in (
            (36, 7, 1.0),
            (90, 9, 1.2),
            (81, 27, 0.9),
            (94, 33, 0.8),
            (30, 27, 0.8),
            (74, 6, 0.8),
        ):
            halo(x, y, 3 * r, 3 * r, "#CFE8FF", 170)
            remplir(etoile(x, y, 1.5 * r, 0.16, 4, 0), "#FFFFFF")
        halo(*SOLEIL, 40, 15, "#FFD28E", 210)
        halo(*SOLEIL, 17, 8, "#FFF2C2", 220)

    def atoll(x, y, l, palmiers, graine):
        alea = random.Random(graine)
        remplir(
            trace(
                (x - l, y + 0.5),
                (x - 0.5 * l, y - 0.7, x, y - 0.6),
                (x + 0.6 * l, y - 0.7, x + l, y + 0.5),
            ),
            "#E2D2B2",
        )
        for k in range(int(l * 0.9)):
            px = x - 0.8 * l + 1.6 * l * (k + 0.5) / int(l * 0.9)
            feuillu(px, y - 0.9, 1.5, 0.8, "#0E2E4E", "#1E4E62", "#3E7E72", alea, 0.4)
        for dx, h, e in palmiers:
            palmier(
                x + dx,
                y - 0.6,
                x + dx + 0.25 * h,
                y - h,
                e,
                graine + int(10 * dx),
                ("#0E2A4A", "#164A5E", "#2E6E6A"),
                ("#1E1E3E", "#5E4E6E"),
                "#8EA27E",
                "#1E1E3E",
            )

    def mer():
        """Les houles se croisent et s'incurvent autour des îles."""
        painter.fillRect(
            QRectF(0, 50, 100, 42),
            degrade(
                0, 50, 0, 86, "#7ED2C2", "#2E92AE", "#125E92", "#0E3A76", "#0E2658"
            ),
        )
        eau = rect(-1, 50.2, 102, 40)
        with decoupe(eau):
            for cx, cy, c, n in ((84, 50, "#8EFFEA", 15), (16, 50, "#FFE9A2", 13)):
                for k in range(2, n + 2):
                    r = 4.6 * k
                    arc = [
                        (
                            cx + r * math.cos(math.pi * j / 24),
                            cy
                            + 0.42 * r * math.sin(math.pi * j / 24)
                            + 0.24 * math.sin(1.4 * j + k),
                        )
                        for j in range(25)
                    ]
                    chemin = trace(*lisser(arc, 2), ferme=False)
                    trait(chemin, rgba(c, max(20, 70 - 3 * k)), 1.2)
                    trait(chemin, rgba(c, max(40, 170 - 8 * k)), 0.26)
        alea = random.Random(3)
        reflets(SOLEIL[0], 51, 70, ("#FFFFFF", "#FFE9B2"), alea, 34, 9)
        for _ in range(nombre(60)):
            x, y = alea.uniform(0, 100), 52 + 30 * alea.random() ** 1.3
            ovale(x, y, 0.13, 0.11, "#E2FFF6")

    # 1.3 -- Pirogue et navigateur couché --------------------------------------

    def corps_couche(x, y, e):
        """Le navigateur, sur le dos, une main dans l'eau."""
        peau, clair, sombre = "#A2623E", "#E2A26E", "#5E2E32"
        with repere(x, y, e):
            for pts, larg in (
                (
                    [(-3.4, -1.7), (-7.0, -4.6), (-10.6, -1.8), (-12.0, -1.6)],
                    (1.7, 1.4, 0.95, 0.8),
                ),
                (
                    [(-3.4, -1.3), (-7.6, -1.6), (-11.4, -1.0), (-14.0, -1.0)],
                    (1.7, 1.4, 1.0, 0.8),
                ),
            ):
                remplir(
                    ruban(lisser(pts, 7), larg),
                    degrade(0, -4, 0, 0, clair, peau, sombre),
                )
            for px in (-12.6, -14.6):
                ovale(px, -1.8, 0.7, 1.3, peau)
            remplir(
                trace((-5.4, -0.2), (-5.0, -3.4, -2.6, -3.4), (0.4, -3.3), (0.4, -0.2)),
                degrade(0, -3.4, 0, 0, "#FF7E4E", "#C22E3E"),
            )
            for k in range(5):
                ligne(-4.6 + 1.1 * k, -3.0, -4.8 + 1.1 * k, -0.4, "#FFE28E", 0.3)
            torse = trace(
                (0, -0.2), (0, -3.3), (3.4, -4.4, 7.4, -3.6), (8.6, -2.8, 8.4, -0.2)
            )
            remplir(torse, degrade(0, -4, 0, 0, clair, peau, sombre))
            courbe(1.4, -2.6, 4, -3.0, 6.4, -2.4, rgba(sombre, 150), 0.24)
            remplir(
                ruban(
                    lisser([(7.2, -2.6), (10.4, -4.6), (13.0, -3.0), (11.6, -1.4)], 7),
                    (1.1, 0.95, 0.8, 0.7),
                ),
                degrade(0, -5, 0, -1, clair, peau),
            )
            ovale(10.6, -2.5, 2.3, 1.9, degrade(0, -4.4, 0, -0.6, clair, peau, sombre))
            remplir(
                trace(
                    (10.8, -4.4),
                    (13.6, -4.2, 13.2, -1.6),
                    (12.4, -0.6, 10.8, -0.6),
                    (12.0, -2.4, 10.8, -4.4),
                ),
                "#2A1622",
            )
            ligne(9.4, -3.3, 9.4, -2.5, "#2A1622", 0.24)
            courbe(8.6, -2.6, 8.1, -2.2, 8.7, -1.9, "#7E2E36", 0.24)
            remplir(trace((10.0, -4.3), (9.3, -5.0), (9.0, -4.0)), clair)
            for k in range(5):
                corolle(
                    10.4 + 0.5 * k,
                    -4.4 + 0.26 * abs(k - 2),
                    0.62,
                    5,
                    20 * k,
                    "#FFFFFF",
                    "#FFC23E",
                    0.5,
                )
            remplir(
                ruban(
                    lisser([(5.6, -1.4), (6.2, 1.4), (5.0, 4.2), (5.6, 6.6)], 7),
                    (1.1, 0.95, 0.8, 0.6),
                ),
                degrade(5, 0, 7, 0, clair, peau),
            )
            ovale(5.7, 7.0, 0.7, 0.8, peau)

    def walap(x, y, e):
        bois, clair, sombre, toile = "#A8663E", "#F2B87A", "#4E2432", "#F2D29A"
        alea = random.Random(1880)
        with repere(x, y, e, -2):
            ovale(0, 3.6, 34, 2.0, rgba("#061A42", 190))
            # Mât, voile de pandanus et haubans
            ligne(2.0, -1, -3.4, -36, sombre, 0.95)
            ligne(1.7, -1, -3.7, -36, clair, 0.3)
            voile = trace(
                (-23.4, -4.4),
                (-9.0, -29, 11.0, -50),
                (13.0, -34, 25.4, -12.6),
                (2, -10.6, -23.4, -4.4),
            )
            remplir(
                voile, degrade(-22, 0, 24, 0, "#FFF6DC", toile, "#E2B27A", "#A87A72")
            )
            with decoupe(voile):
                for k in range(13):
                    courbe(
                        -23.4 + 3.9 * k,
                        -4,
                        -12 + 4.0 * k,
                        -30,
                        8 + 1.9 * k,
                        -52 + 2.6 * k,
                        rgba("#8E5A42", 150),
                        0.24,
                    )
                for k in range(22):
                    ligne(
                        -26, -4 - 2.3 * k, 28, -8 - 2.3 * k, rgba("#8E5A42", 60), 0.16
                    )
            trait(
                trace((-24.0, -4.0), (-9.4, -29, 11.4, -51.4), ferme=False), sombre, 1.0
            )
            trait(
                trace((-24.0, -4.0), (2, -10.2, 26.6, -12.2), ferme=False), sombre, 0.9
            )
            trait(
                trace((-24.0, -4.4), (-9.6, -29.2, 11.2, -51.4), ferme=False),
                clair,
                0.26,
            )
            for k in range(4):
                remplir(
                    trace(
                        (11.4, -51.0 - 0.1 * k),
                        (14.6 + k, -52.4 + 1.1 * k),
                        (11.6, -50.0),
                    ),
                    ("#E2283E", "#FFC23E", "#FFFFFF", "#2E9EC2")[k],
                )
            for px in (-11, -5, 3, 9):
                ligne(-3.2, -34, px, 6.4, rgba("#FFF2D2", 150), 0.14)
            # Coque aux extrémités relevées
            coque = trace(
                (-30.6, -9.2),
                (-27.0, -4.8, -20, -4.0),
                (0, -2.0, 20, -4.0),
                (27.0, -4.8, 30.6, -9.2),
                (29.4, -2.0, 23.4, 2.4),
                (0, 5.2, -23.4, 2.4),
                (-29.4, -2.0, -30.6, -9.2),
            )
            remplir(coque, degrade(-30, 0, 30, 0, "#FFCE8E", bois, "#8E4E3E", sombre))
            with decoupe(coque):
                courbe(-30, 1.4, 0, 4.6, 30, 1.4, "#2A1226", 2.4)
                courbe(-30, -5.0, 0, 0.2, 30, -5.0, "#FFFFFF", 0.42)
                for k in range(19):
                    px = -22.5 + 2.5 * k
                    py = -2.0 - 0.0052 * px * px + 1.2
                    remplir(
                        trace(
                            (px - 0.9, py + 0.8), (px, py - 0.7), (px + 0.9, py + 0.8)
                        ),
                        "#FFFFFF" if k % 2 else "#E2583E",
                    )
            # Balancier, bras et plateforme
            for px in (-10.4, -3.4, 3.4, 10.4):
                trait(
                    trace(
                        (0.72 * px, -3.0), (0.9 * px, 1.6, 1.1 * px, 8.2), ferme=False
                    ),
                    sombre,
                    0.95,
                )
                trait(
                    trace(
                        (0.72 * px - 0.2, -3.0),
                        (0.9 * px - 0.2, 1.6, 1.1 * px - 0.2, 8.2),
                        ferme=False,
                    ),
                    clair,
                    0.26,
                )
            flotteur = trace(
                (-20.6, 7.4),
                (0, 6.2, 20.6, 7.4),
                (17.0, 10.4, 0, 10.6),
                (-17.0, 10.4, -20.6, 7.4),
            )
            remplir(flotteur, degrade(0, 6.4, 0, 10.4, clair, bois, sombre))
            courbe(-19, 10.8, 0, 11.6, 19, 10.8, "#D8FFF6", 0.6)
            pont = trace((-15.0, -4.6), (15.0, -4.6), (17.0, -1.4), (-17.0, -1.4))
            remplir(pont, degrade(0, -4.6, 0, -1.4, "#FFDCA2", "#C28A5A"))
            for k in range(17):
                ligne(
                    -15 + 1.875 * k, -4.6, -17 + 2.125 * k, -1.4, rgba(sombre, 150), 0.2
                )
            ligne(-17, -1.2, 17, -1.2, sombre, 0.5)
            corps_couche(0.4, -2.4, 1.02)
            barreur(23.6, -3.4, 0.9)
            for px, l in ((-31, 6), (31, 7), (-22, 5)):  # écume
                courbe(px - l, 4.0, px, 2.0, px + l, 4.2, "#D8FFF6", 0.5)

    def barreur(x, y, e):
        peau, clair, sombre = "#A2623E", "#E2A26E", "#5E2E32"
        with repere(x, y, e):
            ligne(2.4, -8.8, 7.6, 8.6, "#F2B87A", 0.62)
            remplir(
                trace((6.0, 4.0), (8.6, 7.0, 8.6, 12.4), (6.4, 10.4, 6.0, 4.0)),
                "#C27A4E",
            )
            remplir(
                ruban(
                    lisser([(-0.4, -1.4), (-4.4, -3.6), (-4.6, 0.4)], 7),
                    (1.5, 1.3, 0.8),
                ),
                peau,
            )
            remplir(
                trace((-2.2, 0.4), (-2.6, -2.8, -1.6, -3.2), (1.8, -3.2), (2.4, 0.4)),
                "#2E9EA8",
            )
            remplir(
                trace(
                    (-1.9, -8.6),
                    (-2.2, -5.4, -1.6, -2.6),
                    (1.6, -2.6),
                    (2.2, -5.4, 1.9, -8.6),
                    (0, -9.6, -1.9, -8.6),
                ),
                degrade(-2, 0, 2, 0, clair, peau, sombre),
            )
            for pts in (
                [(-1.6, -8.4), (-3.4, -6.0), (0.4, -5.0), (3.2, -5.6)],
                [(1.7, -8.4), (4.0, -7.4), (3.8, -4.6), (4.2, -2.6)],
            ):
                remplir(ruban(lisser(pts, 6), (0.8, 0.72, 0.62, 0.5)), clair)
            ovale(0, -11.4, 1.8, 2.1, degrade(-1.8, 0, 1.8, 0, clair, peau, sombre))
            remplir(
                trace(
                    (-1.9, -11.4),
                    (-2.2, -14.0, 0, -14.0),
                    (2.2, -14.0, 1.9, -11.0),
                    (0.8, -12.8, -1.9, -11.4),
                ),
                "#2A1622",
            )
            ovale(-0.9, -11.2, 0.24, 0.3, "#1E0E14")
            ovale(0.4, -11.2, 0.24, 0.3, "#1E0E14")
            courbe(-0.9, -10.2, -0.2, -9.8, 0.5, -10.2, "#7E2E36", 0.2)

    # 1.4 -- Plage : carte de baguettes et crabe de cocotier -------------------

    def plage():
        alea = random.Random(17)
        sable = trace(
            (-2, 101),
            (-2, 79.6),
            (14, 75.6, 34, 77.0),
            (58, 78.4, 78, 74.0),
            (92, 71.6, 103, 73.0),
            (103, 101),
        )
        trait(
            trace(
                (-2, 78.8),
                (14, 74.8, 34, 76.2),
                (58, 77.6, 78, 73.2),
                (92, 70.8, 103, 72.2),
                ferme=False,
            ),
            rgba("#E2FFF6", 230),
            1.6,
        )
        remplir(
            sable, degrade(0, 73, 0, 94, "#FFE9C6", "#D8B2A6", "#9E7E92", "#5E4E7A")
        )
        for _ in range(nombre(150)):
            x, y = alea.uniform(0, 100), alea.uniform(79, 93)
            ovale(
                x,
                y,
                alea.uniform(0.1, 0.34),
                alea.uniform(0.08, 0.22),
                rgba(alea.choice(("#FFFFFF", "#7E5E7A", "#FFB29E")), 170),
            )

    def carte_de_baguettes(cx, cy, e):
        """Rebbelib : baguettes de cocotier pour les houles, cauris pour les îles."""
        with repere(cx, cy, e):
            natte = trace((-21.0, 7.6), (-16.4, -8.6), (18.4, -8.6), (22.6, 7.6))
            remplir(
                trace((-21.4, 8.8), (-21.0, 7.6), (22.6, 7.6), (22.8, 8.8)), "#5E3E52"
            )
            remplir(natte, degrade(-20, 0, 22, 0, "#FFF2CE", "#F2D29E", "#C29E86"))
            with decoupe(natte):
                for k in range(44 if detail else 22):
                    x = -24 + (1.1 if detail else 2.2) * k
                    ligne(x, 9, x + 5, -9, rgba("#A8765A", 80), 0.16)
                    ligne(x, -9, x + 5, 9, rgba("#A8765A", 80), 0.16)
                trait(natte, "#7E2E36", 2.6)
                trait(natte, "#2A1622", 1.0)

            def p(u, v):  # repère de la natte, mis en perspective
                return (
                    -18.4 + 38.6 * u + (v - 0.5) * 0.4 + (0.5 - v) * 3.6 * (1 - 2 * u),
                    -7.0 + 13.0 * v,
                )

            baguettes = (
                ((0.03, 0.04), (0.05, 0.98)),
                ((0.03, 0.9), (0.62, 0.02)),
                ((0.05, 0.06), (0.6, 0.96)),
                ((0.30, 0.02), (0.72, 0.98)),
                ((0.36, 0.98), (0.97, 0.06)),
                ((0.56, 0.02), (0.55, 0.98)),
                ((0.60, 0.06), (0.98, 0.72)),
                ((0.97, 0.02), (0.88, 0.98)),
                ((0.03, 0.62), (0.3, 0.98)),
                ((0.72, 0.98), (0.98, 0.5)),
            )
            for a, b in baguettes:
                (x1, y1), (x2, y2) = p(*a), p(*b)
                ligne(x1 + 0.3, y1 + 0.6, x2 + 0.3, y2 + 0.6, rgba("#5E3242", 130), 0.8)
            for a, b in baguettes:
                (x1, y1), (x2, y2) = p(*a), p(*b)
                ligne(x1, y1, x2, y2, "#7E4232", 0.86)
                ligne(x1, y1 - 0.16, x2, y2 - 0.16, "#E2A26A", 0.36)
            for a, c, b in (
                ((0.03, 0.3), (0.24, 0.5), (0.05, 0.72)),
                ((0.62, 0.3), (0.78, 0.5), (0.64, 0.74)),
                ((0.3, 0.2), (0.46, 0.34), (0.56, 0.18)),
                ((0.34, 0.86), (0.46, 0.66), (0.55, 0.84)),
            ):  # houles courbées
                courbe(*p(*a), *p(*c), *p(*b), "#C27A46", 0.4)
            for u, v in (
                (0.045, 0.5),
                (0.26, 0.42),
                (0.33, 0.5),
                (0.46, 0.4),
                (0.555, 0.62),
                (0.68, 0.46),
                (0.79, 0.4),
                (0.93, 0.44),
                (0.62, 0.76),
                (0.16, 0.24),
                (0.87, 0.78),
            ):  # cauris
                x, y = p(u, v)
                ovale(x + 0.16, y + 0.3, 1.0, 0.7, rgba("#5E3242", 150))
                ovale(x, y, 0.98, 0.7, "#FFFFFF")
                ovale(x - 0.2, y - 0.16, 0.5, 0.3, "#FFF2DC")
                ligne(x - 0.6, y + 0.06, x + 0.6, y + 0.06, "#C28E7E", 0.16)

    def crabe_de_cocotier(x, y, e):
        bleu, clair, nuit, orange = "#4E4EA2", "#A2AEF2", "#1E1A4E", "#FF8E4E"
        alea = random.Random(9)
        with repere(x, y, e):
            halo(0, 0.4, 19, 2.0, "#2E1E3E", 220)
            for s in (-1, 1):  # trois paires de pattes marcheuses
                for k in range(3):
                    pts = [
                        (3.6 * s, -5.6 + 0.5 * k),
                        ((9.6 - 0.8 * k) * s, -10.8 + 2.0 * k),
                        ((14.4 - 1.6 * k) * s, -7.0 + 2.0 * k),
                        ((17.0 - 3.0 * k) * s, 0.2 + 0.4 * k),
                    ]
                    remplir(
                        ruban(lisser(pts, 7), (1.5, 1.35, 0.95, 0.25)),
                        degrade(0, -12, 0, 1, clair, bleu, nuit),
                    )
                    for q in (1, 2):
                        ovale(*pts[q], 0.9, 0.8, orange)
                        ovale(pts[q][0] - 0.2, pts[q][1] - 0.2, 0.4, 0.34, "#FFD2A2")
            abdomen = trace(
                (-6.6, -4.6),
                (-8.4, -11, -4.6, -14.6),
                (0, -18.0, 4.6, -14.6),
                (8.4, -11, 6.6, -4.6),
                (0, -1.0, -6.6, -4.6),
            )
            remplir(abdomen, radial(-2, -12, 13, clair, bleu, nuit))
            with decoupe(abdomen):
                for k in range(4):
                    courbe(
                        -8,
                        -13.4 + 2.5 * k,
                        0,
                        -16.8 + 2.7 * k,
                        8,
                        -13.4 + 2.5 * k,
                        rgba(nuit, 210),
                        0.5,
                    )
                    courbe(
                        -8,
                        -12.9 + 2.5 * k,
                        0,
                        -16.2 + 2.7 * k,
                        8,
                        -12.9 + 2.5 * k,
                        rgba(clair, 130),
                        0.24,
                    )
                for _ in range(nombre(50)):
                    ovale(
                        alea.uniform(-7, 7),
                        alea.uniform(-17, -3),
                        0.2,
                        0.18,
                        rgba(alea.choice((orange, "#FFFFFF")), 170),
                    )
            carapace = trace(
                (-4.6, -3.0),
                (-5.6, -7.4, -2.6, -8.8),
                (0, -10.4, 2.6, -8.8),
                (5.6, -7.4, 4.6, -3.0),
                (0, 0.4, -4.6, -3.0),
            )
            remplir(carapace, degrade(0, -10, 0, 0, "#8E8EE2", bleu, nuit))
            courbe(-3.4, -5.0, 0, -6.6, 3.4, -5.0, rgba(clair, 200), 0.34)
            for s, g in ((-1, 1.22), (1, 0.94)):  # pinces
                remplir(
                    ruban(
                        lisser([(3.4 * s, -4.4), (7.4 * s, -5.0), (8.6 * s, -1.4)], 7),
                        (1.6, 1.5, 1.2),
                    ),
                    degrade(0, -6, 0, 0, clair, bleu, nuit),
                )
                with repere(8.6 * s, -1.0, g, 0, s):
                    remplir(
                        trace(
                            (-1.8, -1.6),
                            (0.4, -4.6, 3.4, -2.4),
                            (5.0, -0.6, 4.4, 2.6),
                            (3.2, 0.8, 1.4, 1.0),
                            (-1.4, 1.6, -1.8, -1.6),
                        ),
                        degrade(0, -4, 0, 2.6, clair, bleu, nuit),
                    )
                    remplir(
                        trace(
                            (-1.4, 0.6),
                            (0.4, 1.4, 1.8, 1.5),
                            (3.0, 1.8, 3.9, 3.4),
                            (1.6, 4.2, -0.6, 2.8),
                            (-1.6, 1.8, -1.4, 0.6),
                        ),
                        degrade(0, 0, 0, 4, bleu, nuit),
                    )
                    for k in range(3):
                        ovale(1.8 + 0.8 * k, 1.1 + 0.36 * k, 0.24, 0.24, "#FFFFFF")
            for s in (-1, 1):
                ligne(1.0 * s, -3.4, 1.5 * s, -5.8, orange, 0.62)
                ovale(1.6 * s, -6.2, 0.86, 0.86, "#E2283E")
                ovale(1.7 * s, -6.2, 0.46, 0.5, "#140A1E")
                ovale(1.45 * s, -6.5, 0.2, 0.2, "#FFFFFF")
                courbe(0.8 * s, -3.0, 5.0 * s, -9, 9.8 * s, -14.4, orange, 0.32)
            for k in range(5):
                ligne(-1.2 + 0.6 * k, -2.4, -1.4 + 0.7 * k, -0.4, orange, 0.4)

    def coco(x, y, e):
        with repere(x, y, e):
            halo(0, 2.6, 5, 1.0, "#2E1E3E", 200)
            ovale(
                0, 0, 3.6, 3.2, radial(-1, -1.2, 4.6, "#C28A5E", "#8E5236", "#3E1E2A")
            )
            for k in range(9):
                courbe(
                    -3 + 0.7 * k,
                    -1.6,
                    -2.4 + 0.66 * k,
                    0.4,
                    -2.8 + 0.7 * k,
                    2.2,
                    rgba("#F2C28E", 120),
                    0.18,
                )
            ovale(1.0, -0.4, 1.9, 1.8, "#FFFFFF")
            ovale(1.1, -0.3, 1.4, 1.3, "#E2EEF2")

    def frise():
        """Jaki-ed : bandes tressées brunes et rouges sur pandanus."""
        painter.fillRect(QRectF(0, 93.2, 100, 6.8), QColor("#F2D8A6"))
        brun, rouge = "#3E1E22", "#B22E32"
        for y, h, c in (
            (93.2, 0.6, brun),
            (94.1, 0.3, rouge),
            (98.8, 0.3, rouge),
            (99.4, 0.6, brun),
        ):
            painter.fillRect(QRectF(0, y, 100, h), QColor(c))
        pas = 1.0
        motif = (
            "0110110",
            "1000001",
            "1010101",
            "0101010",
            "1010101",
            "1000001",
            "0110110",
        )
        for k in range(13):
            x0 = 0.5 + 7.7 * k
            with repere(x0 + 3.5, 96.6, 1):
                for i, rang in enumerate(motif if detail else ()):
                    for j, c in enumerate(rang):
                        if c == "1":
                            remplir(
                                rect(
                                    -1.96 + 0.56 * j * pas, -1.96 + 0.56 * i, 0.56, 0.56
                                ),
                                brun if (i + j) % 2 else rouge,
                            )
                if not detail:
                    remplir(trace((-2, 0), (0, -2), (2, 0), (0, 2)), brun)
            for d in (-0.9, 0, 0.9):
                ligne(
                    x0 + 7.3 - 0.5,
                    96.6 + d - 0.5,
                    x0 + 7.3 + 0.5,
                    96.6 + d + 0.5,
                    brun,
                    0.34,
                )
                ligne(
                    x0 + 7.3 + 0.5,
                    96.6 + d - 0.5,
                    x0 + 7.3 - 0.5,
                    96.6 + d + 0.5,
                    rouge,
                    0.34,
                )

    def drapeau():
        """Étoile à 24 branches, une par circonscription ; bandes de l'équateur."""
        l, h = 25.0, 13.16
        with cadre_drapeau(l, h):
            painter.fillRect(QRectF(0, 0, l, h), QColor("#003893"))
            remplir(
                trace((0, 0.952 * h), (l, 0.012 * h), (l, 0.213 * h), (0, 0.968 * h)),
                "#DD7500",
            )
            remplir(
                trace((0, 0.968 * h), (l, 0.213 * h), (l, 0.411 * h), (0, 0.985 * h)),
                "#FFFFFF",
            )
            pts = []
            for k in range(48):
                a = math.pi * k / 24
                r = 0.11 if k % 2 else (0.31 if k % 12 == 0 else 0.222)
                pts.append(
                    (0.192 * l + r * h * math.sin(a), 0.367 * h - r * h * math.cos(a))
                )
            remplir(trace(*pts), "#FFFFFF")

    # 1.5 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        atoll(
            85,
            50.6,
            13,
            ((-7, 6.0, 0.36), (-3, 8.4, 0.46), (2.0, 7.0, 0.42), (6.4, 5.4, 0.34)),
            6,
        )
        atoll(3.0, 50.6, 9, ((-1, 5.6, 0.36), (3.0, 4.6, 0.3)), 9)
        mer()
        walap(46.0, 61.6, 0.98)
        plage()
        coco(5.4, 88.0, 0.9)
        carte_de_baguettes(74.0, 83.4, 1.02)
        crabe_de_cocotier(27.0, 90.6, 0.98)
        assombrir_bords("#04082E", 110)
        frise()
        drapeau()
    finally:
        painter.restore()
