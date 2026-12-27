################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.195 – Saint-Christophe-et-Niévès                                         #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


import math
import random

from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import (
    QBrush,
    QColor,
    QLinearGradient,
    QPainter,
    QPainterPath,
    QPen,
    QPolygonF,
    QRadialGradient,
    QTransform,
)


# 1 -- Fonction de création du dessin ------------------------------------------


def draw_saint_kitts_and_nevis_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    Le soleil se lève près de Nevis Peak, coiffé de son éternel nuage. Le train
    du sucre franchit une ravine sur son viaduc, au pied de la forteresse de
    Brimstone Hill ; un singe vert savoure une mangue dans un flamboyant, fleur
    nationale, et des pélicans bruns, oiseaux nationaux, passent au large.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    HORIZON = 47.0
    SOLEIL = (67.0, 38.5)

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
        pen = QPen(QColor(couleur), epaisseur)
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

    def bouffees(liste, vif, chaud, ombre):
        """Nuage : silhouette à l'ombre, puis volutes gagnées par la lumière."""
        silhouette = QPainterPath()
        silhouette.setFillRule(Qt.FillRule.WindingFill)
        for x, y, r in liste:
            silhouette.addEllipse(QPointF(x, y), r, r * 0.86)
        remplir(silhouette, ombre)
        painter.save()
        painter.setClipPath(silhouette, Qt.ClipOperation.IntersectClip)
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
                rgba("#FFB79C", 40),
                rgba(ombre, 150),
            ),
        )
        painter.restore()

    def feuillu(x, y, rx, ry, fond, moyen, clair, alea, finesse=1.0):
        """Masse de feuillage en petites touches, éclairée du côté du soleil."""
        ux, uy = vers_soleil(x, y)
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

    # 1.2 -- Ciel --------------------------------------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, HORIZON + 1),
            degrade(
                0,
                0,
                0,
                HORIZON,
                "#0F2E6B",
                "#2C60A4",
                "#6E86C2",
                "#D497B4",
                "#FFAE8A",
                "#FFD08A",
                "#FFEDB4",
            ),
        )
        sx, sy = SOLEIL
        halo(sx, sy, 50, 34, "#FFC078", 200)
        for i in range(24):
            a = math.radians(i * 15 + 6)
            d = 0.025 + 0.02 * (i % 3)
            remplir(
                trace(
                    (sx, sy),
                    (sx + 80 * math.cos(a - d), sy + 80 * math.sin(a - d)),
                    (sx + 80 * math.cos(a + d), sy + 80 * math.sin(a + d)),
                ),
                rgba("#FFF0C0", 20),
            )
        halo(sx, sy, 15, 15, "#FFF6CC", 240)
        ovale(sx, sy, 5.4, 5.4, degrade(0, sy - 5, 0, sy + 5, "#FFFFF0", "#FFE27E"))

        # Cumulus des alizés, alignés sur l'horizon
        alea = random.Random(195)
        for cx, cy, l, h, n in (
            (10, 41, 13, 3.4, 26),
            (82, 41, 10, 2.6, 26),
            (50, 11.5, 9, 1.9, 22),
            (31, 29.5, 7, 1.3, 14),
        ):
            liste = []
            for _ in range(n if detail else n // 2):
                t = alea.uniform(-1, 1)
                k = 1 - t * t
                liste.append(
                    (cx + t * l, cy - alea.random() * h * k, 0.7 + k * h * 0.5)
                )
            liste.sort(key=lambda b: b[1] + b[2] * 0.4)
            bouffees(liste, "#FFF6DE", "#FFD0B4", "#B79FCB")

    # 1.3 -- Nevis Peak --------------------------------------------------------

    def nevis():
        def flanc(k, t):
            """Point du cône : k de gauche à droite, t du sommet à la base."""
            xs, xb = 44 + 4.6 * k, 5 + 84 * k
            ys = 20.6 - 0.9 * math.sin(math.pi * k)
            return xs + (xb - xs) * t**1.38, ys + (HORIZON + 0.8 - ys) * t**0.8

        ts = [i / 22 for i in range(23)]
        alea = random.Random(46)
        gauche = [flanc(0, t) for t in ts]
        droite = [flanc(1, t) for t in ts]
        gauche, droite = (
            [(x, y - alea.uniform(0, 0.34)) for x, y in pts] for pts in (gauche, droite)
        )
        cone = trace(*gauche[::-1], *droite)
        remplir(cone, degrade(8, 0, 86, 0, "#33467F", "#3F5B8C", "#4F7C8C", "#8E9B82"))

        painter.save()
        painter.setClipPath(cone, Qt.ClipOperation.IntersectClip)
        # Crêtes et ravins qui rayonnent depuis le sommet
        cretes = [0.0]
        while cretes[-1] < 1:
            cretes.append(cretes[-1] + alea.uniform(0.05, 0.095))
        lignes = []
        for k in cretes:
            phase, ampleur = alea.uniform(0, 6), alea.uniform(0.004, 0.016)
            onde = lambda t: ampleur * math.sin(7 * t + phase) * t
            lignes.append([flanc(k + onde(t), t) for t in ts])
        for i, (r0, r1) in enumerate(zip(lignes, lignes[1:])):
            k0, debut = cretes[i], alea.randint(0, 7)
            part = alea.uniform(0.3, 0.62)
            creux = [
                (a + (c - a) * part, b + (d - b) * part + 0.5 * t)
                for (a, b), (c, d), t in zip(r0, r1, ts)
            ]
            remplir(
                trace(*r0[debut:], *creux[debut:][::-1]), rgba("#FFC58C", 14 + 70 * k0)
            )
            remplir(
                trace(*creux[debut:], *r1[debut:][::-1]), rgba("#1B2A5E", 96 - 40 * k0)
            )
            trait(
                trace(*r0[debut + 3 : 17], ferme=False),
                rgba("#FFD9A0", 14 + 80 * k0),
                0.15,
            )
        # Forêt humide, puis pentes cultivées plus claires vers la mer
        for _ in range(nombre(1500)):
            k, t = alea.random(), alea.random() ** 0.6
            x, y = flanc(k, t)
            clair = k + alea.uniform(-0.3, 0.3) > 0.72
            couleur = (
                ("#7FA886" if clair else "#2B5A78")
                if t < 0.6
                else ("#B9BE7C" if clair else "#2F7274")
            )
            ovale(x, y, 0.2 + 0.32 * t, 0.13 + 0.2 * t, rgba(couleur, 165))
        # Brume dorée au pied
        painter.fillRect(
            QRectF(0, 34, 100, 15),
            degrade(
                0,
                34,
                0,
                HORIZON,
                rgba("#FFC796", 0),
                rgba("#FFC796", 60),
                rgba("#FFD6A2", 175),
            ),
        )
        painter.restore()
        trait(trace(*droite[1:], ferme=False), rgba("#FFEBB8", 220), 0.26)

        # Rivage : sable, cocotiers et maisons de Charlestown
        remplir(rect(6, HORIZON - 0.1, 78, 0.9), "#F6D7A0")
        for _ in range(nombre(80)):
            x = alea.uniform(8, 82)
            r = alea.uniform(0.35, 0.8)
            ovale(
                x,
                HORIZON - 0.3,
                r * 1.4,
                r * 0.8,
                alea.choice(("#2F6A66", "#44806A", "#275A62")),
            )
        for i in range(13):
            x = 47 + i * 1.25 + alea.uniform(-0.3, 0.3)
            h = alea.uniform(0.7, 1.2)
            remplir(
                rect(x, HORIZON - h, 0.95, h + 0.2),
                alea.choice(("#FFF3DC", "#F7B7A0", "#F9DE92", "#A9D8D0")),
            )
            remplir(
                trace(
                    (x - 0.15, HORIZON - h),
                    (x + 0.48, HORIZON - h - 0.6),
                    (x + 1.1, HORIZON - h),
                ),
                "#B5524A",
            )

        # Nuage qui coiffe le sommet : « Nieves », les neiges
        liste = []
        for _ in range(62 if detail else 26):
            t = alea.gauss(0, 0.42)
            x = 46.4 + t * 17
            y = (
                22.6
                + abs(t) * 3.2
                + alea.uniform(-2.0, 1.3) * (1.1 - min(1, abs(t)) * 0.7)
            )
            liste.append(
                (x, y, alea.uniform(1.3, 3.1) * (1.15 - min(1, abs(t)) * 0.62))
            )
        liste.sort(key=lambda b: b[1] + b[2] * 0.3)
        halo(46, 24, 19, 6, "#FFE1C4", 150)
        bouffees(liste, "#FFFBEA", "#FFDCC2", "#AB9ACB")
        for x, y, l in ((25, 27.6, 12), (56, 28.4, 11), (33, 30, 9)):
            halo(x + l / 2, y, l * 0.6, 0.9, "#FFF0DE", 150)

    # 1.4 -- Mer des Caraïbes --------------------------------------------------

    def mer():
        remplir(
            rect(-1, HORIZON + 0.7, 102, 40),
            degrade(
                0, HORIZON, 0, 74, "#F7C08E", "#7DB5AC", "#2E95A2", "#14738D", "#0D5578"
            ),
        )
        alea = random.Random(12)
        sx = SOLEIL[0]
        for _ in range(nombre(420)):
            p = alea.random() ** 1.3
            y = HORIZON + 1.1 + p * 24
            x, l = alea.uniform(-3, 103), 0.7 + p * 5 * alea.uniform(0.4, 1.2)
            courbe(
                x - l / 2,
                y,
                x,
                y - 0.25 * p,
                x + l / 2,
                y,
                rgba(
                    alea.choice(("#C9F0DC", "#FFD2A4", "#0D5B78", "#0A4668")),
                    alea.randint(60, 150),
                ),
                0.1 + 0.3 * p,
            )
        for _ in range(nombre(200)):
            p = alea.random()
            y = HORIZON + 1 + p * 19
            x, l = sx + alea.gauss(0, 1.3 + p * 4), alea.uniform(0.3, 1 + p * 2.4)
            ligne(
                x - l,
                y,
                x + l,
                y,
                rgba(alea.choice(("#FFFBE0", "#FFE79C", "#FFCB7E")), 225 - 90 * p),
                0.14 + 0.28 * p,
            )

    def voilier(x, y, e):
        ovale(x, y + 0.3 * e, 2.6 * e, 0.34 * e, rgba("#0A4668", 130))
        for h in (0.6, 1.6, 2.6):
            ligne(
                x - 0.9 * e,
                y + h * e,
                x + 1.1 * e,
                y + h * e,
                rgba("#FFF1DC", 120),
                0.2 * e,
            )
        ligne(x, y - 0.4 * e, x, y - 6.6 * e, "#6B4A44", 0.18 * e)
        remplir(
            trace(
                (x + 0.25 * e, y - 6.4 * e),
                (x + 2.0 * e, y - 3.4 * e, x + 2.5 * e, y - 1.1 * e),
                (x + 0.25 * e, y - 1.0 * e),
            ),
            "#FFF6E2",
        )
        remplir(
            trace(
                (x - 0.25 * e, y - 5.7 * e),
                (x - 1.6 * e, y - 3.0 * e, x - 1.9 * e, y - 1.1 * e),
                (x - 0.25 * e, y - 1.0 * e),
            ),
            "#F7B79C",
        )
        remplir(
            trace(
                (x - 2.3 * e, y - 0.7 * e),
                (x + 2.6 * e, y - 0.8 * e),
                (x + 1.7 * e, y + 0.35 * e),
                (x - 1.6 * e, y + 0.35 * e),
            ),
            "#B53A3E",
        )
        ligne(x - 2.3 * e, y - 0.7 * e, x + 2.6 * e, y - 0.8 * e, "#FFF3DC", 0.24 * e)

    # 1.5 -- Forteresse de Brimstone Hill --------------------------------------

    def muraille(contour, graine, haut, bas):
        """Pierre volcanique sombre et joints de chaux, dorée du côté du soleil."""
        r = contour.boundingRect()
        remplir(
            contour, degrade(r.left(), 0, r.right(), 0, "#4B4660", "#6A5B6E", "#B98A7E")
        )
        if detail:
            alea = random.Random(graine)
            painter.save()
            painter.setClipPath(contour, Qt.ClipOperation.IntersectClip)
            clairs, sombres, joints = QPainterPath(), QPainterPath(), QPainterPath()
            y, rang = haut, 0
            while y < bas:
                x = r.left() - 0.6 * (rang % 2)
                while x < r.right():
                    l = alea.uniform(0.8, 1.6)
                    v = alea.random()
                    if v < 0.3:
                        clairs.addRect(QRectF(x, y, l, 0.72))
                    elif v > 0.66:
                        sombres.addRect(QRectF(x, y, l, 0.72))
                    joints.addRect(QRectF(x, y, 0.09, 0.72))
                    x += l
                joints.addRect(QRectF(r.left(), y, r.width(), 0.09))
                y += 0.72
                rang += 1
            remplir(clairs, rgba("#FFD0A4", 46))
            remplir(sombres, rgba("#1E1B38", 80))
            remplir(joints, rgba("#F3D9BE", 62))
            painter.restore()

    def canon(x, y, e):
        remplir(
            trace(
                (x - 1.1 * e, y),
                (x + 0.5 * e, y),
                (x + 0.2 * e, y - 0.6 * e),
                (x - 0.8 * e, y - 0.6 * e),
            ),
            "#6B3F34",
        )
        ligne(x - 0.7 * e, y - 0.75 * e, x + 1.9 * e, y - 1.15 * e, "#20202F", 0.55 * e)
        ligne(x - 0.5 * e, y - 0.95 * e, x + 1.9 * e, y - 1.32 * e, "#F6B98A", 0.13 * e)
        ovale(x - 0.5 * e, y + 0.05 * e, 0.34 * e, 0.34 * e, "#2A2233")

    def brimstone():
        alea = random.Random(1690)
        colline = trace(
            (-2, 34),
            (3, 34.4),
            (28, 35),
            (32, 38.5, 35.5, 41),
            (37.5, 47, 42, 53),
            (46, 58, 50, 66),
            (-2, 72),
        )
        remplir(colline, degrade(0, 34, 0, 66, "#3F7D62", "#1F5A56", "#123F4C"))
        # Falaises de roche nue
        for pts in (
            ((2, 36), (9, 36.2), (8, 41), (4.6, 43.6), (1.4, 41)),
            ((24, 36.6), (31, 38.4), (33.4, 41), (28, 41.4), (25, 40)),
            ((29, 48), (37, 48.6), (41, 54), (34, 55), (30.5, 52)),
        ):
            zone = trace(*pts)
            remplir(zone, degrade(pts[0][0], 0, pts[2][0], 0, "#5F5870", "#C99884"))
            for _ in range(7):
                x, y = alea.choice(pts)
                ligne(
                    x,
                    y,
                    x + alea.uniform(-2, 2),
                    y + alea.uniform(1.5, 4),
                    rgba("#2F2B45", 130),
                    0.18,
                )
        for y0, n, r in (
            (38, 16, 1.7),
            (42.5, 15, 2.1),
            (47.5, 15, 2.5),
            (53, 15, 2.9),
            (59, 16, 3.3),
        ):
            for i in range(n):
                x = -2 + i * 3.1 + alea.uniform(-1, 1)
                limite = 33.5 + (y0 - 38) * 0.68
                if x > limite or (14 < x < 24 and y0 < 42):
                    continue
                if alea.random() < 0.16:
                    continue
                feuillu(
                    x,
                    y0 + alea.uniform(-1.4, 1.4),
                    r * 1.25,
                    r,
                    "#174B4C",
                    "#2F7657",
                    "#A9BE6A",
                    alea,
                    0.8,
                )

        # Quelques flamboyants en fleur et cocotiers à flanc de colline
        for x, y, e in ((6.5, 49.6, 1.0), (28.5, 53.4, 1.1), (14.6, 56.6, 1.15)):
            for dx, dy, r in ((-2.2, 0.5, 1.2), (2.3, 0.4, 1.2), (0.0, -0.4, 1.6)):
                feuillu(
                    x + dx * e,
                    y + dy * e,
                    r * 1.5 * e,
                    r * 0.85 * e,
                    "#9E2230",
                    "#E2402E",
                    "#FF9A54",
                    alea,
                    0.62,
                )
        # Citadelle
        murs = trace((2.4, 36), (4, 28.2), (14.5, 27), (25.4, 28.4), (27.6, 36.2))
        # Casernes au-dessus du rempart
        remplir(rect(7, 24.6, 8.6, 3.4), degrade(7, 0, 15.6, 0, "#8A7484", "#E6B394"))
        remplir(trace((6.4, 24.7), (8.2, 22.6), (14.4, 22.6), (16.2, 24.7)), "#A2484A")
        ligne(8.2, 22.6, 14.4, 22.6, "#FFC79A", 0.22)
        for i in range(4):
            remplir(rect(8 + i * 1.9, 25.4, 0.8, 1.5), "#2B2540")
        muraille(murs, 3, 26.8, 37)
        for i in range(9):  # merlons entre les embrasures
            x = 4.1 + i * 2.4
            y = 28.1 - 1.1 * math.sin(math.pi * (i + 0.4) / 9)
            remplir(
                rect(x, y - 1.15, 1.6, 1.5),
                degrade(x, 0, x + 1.6, 0, "#6A5B6E", "#D9A78E"),
            )
            ligne(x, y - 1.15, x + 1.6, y - 1.15, "#FFDCB0", 0.18)
        trait(trace((25.4, 28.4), (27.6, 36.2), ferme=False), "#FFE0B0", 0.3)
        # Poterne et rampe d'accès
        porte = trace(
            (14.4, 36.2),
            (14.4, 33.2),
            (14.4, 31.6, 15.9, 31.4),
            (17.4, 31.6, 17.4, 33.2),
            (17.4, 36.2),
        )
        remplir(porte, "#1E1A30")
        trait(porte, "#E9BFA0", 0.34)
        remplir(
            trace((14, 36.2), (17.8, 36.2), (25.4, 43), (20.2, 43)),
            degrade(14, 0, 25, 0, "#A98A86", "#F0C7A2"),
        )
        for i in range(9):
            y = 36.7 + i * 0.7
            t = (y - 36.2) / 6.8
            ligne(14 + 6.2 * t, y, 17.8 + 7.6 * t, y, rgba("#5B4358", 190), 0.16)
        # Mât et petit pavillon
        ligne(21.6, 27.8, 21.6, 19.2, "#F0E2D0", 0.26)
        for pts, c in (
            (((21.7, 19.4), (25.6, 19.7), (21.7, 22)), "#009739"),
            (((25.6, 19.7), (25.5, 22.4), (21.7, 22)), "#C8102E"),
        ):
            remplir(trace(*pts), c)
        for pts, c in (
            (
                (
                    (21.7, 21.3),
                    (24.5, 19.6),
                    (25.6, 19.7),
                    (25.57, 20.5),
                    (23.0, 22.1),
                    (21.7, 22),
                ),
                "#FFCD00",
            ),
            (
                (
                    (21.7, 21.6),
                    (24.95, 19.65),
                    (25.6, 19.7),
                    (25.58, 20.2),
                    (22.5, 22.06),
                    (21.7, 22),
                ),
                "#000000",
            ),
        ):
            remplir(trace(*pts), c)

        # Bastion avancé et ses canons tournés vers le large
        bastion = trace((17.5, 47), (18.6, 42.4), (32.6, 43.2), (35.4, 48.4))
        muraille(bastion, 8, 42, 49)
        for i in range(6):
            x = 18.8 + i * 2.5
            remplir(
                rect(x, 41.5 + i * 0.13, 1.5, 1.3),
                degrade(x, 0, x + 1.5, 0, "#6A5B6E", "#D9A78E"),
            )
            ligne(x, 41.5 + i * 0.13, x + 1.5, 41.5 + i * 0.13, "#FFDCB0", 0.18)
        for x, y in ((20.9, 42.9), (25.9, 43.2), (30.9, 43.5)):
            canon(x, y, 0.86)

    def moulin():
        """Tour de moulin à sucre en ruine, au bord de l'eau."""
        tour = trace(
            (38.4, 56.8),
            (39.4, 50.4),
            (40.4, 50.0),
            (41.3, 50.6),
            (42.6, 50.2),
            (43.6, 56.8),
        )
        muraille(tour, 5, 50, 57)
        remplir(
            trace((40.3, 56.8), (40.3, 54.6), (41, 53.6, 41.7, 54.6), (41.7, 56.8)),
            "#1E1A30",
        )
        remplir(rect(40.6, 51.6, 0.9, 1.1), "#1E1A30")
        trait(trace((42.6, 50.2), (43.6, 56.8), ferme=False), "#FFE0B0", 0.26)

    # 1.6 -- Le train du sucre et son viaduc -----------------------------------

    # Plan vertical de la voie : x = distance, y = hauteur (rail à y = 0).
    voie = QTransform()
    QTransform.quadToQuad(
        QPolygonF([QPointF(0, -16), QPointF(100, -16), QPointF(100, 0), QPointF(0, 0)]),
        QPolygonF([QPointF(6, 61), QPointF(86, 54.2), QPointF(86, 64), QPointF(6, 80)]),
        voie,
    )

    def v_remplir(path, couleur):
        remplir(voie.map(path), couleur)

    def v_ligne(x1, y1, x2, y2, couleur, epaisseur):
        a, b = voie.map(QPointF(x1, y1)), voie.map(QPointF(x2, y2))
        k = 1.19 / (1 + 0.00939 * max(-8, (x1 + x2) / 2))
        ligne(a.x(), a.y(), b.x(), b.y(), couleur, epaisseur * k)

    def viaduc():
        fer, fer_clair, fer_sombre = "#41566B", "#E8A884", "#1E2F45"
        for u in (6, 25, 44, 63, 82):  # piles en treillis
            for dx, c in ((2.2, fer_sombre), (0, fer)):
                for s in (-1, 1):
                    v_ligne(u + dx + s * 0.9, 4, u + dx + s * 3.0, 24, c, 0.62)
                for i in range(5):
                    y0, y1 = 4 + i * 4, 8 + i * 4
                    w0, w1 = 0.9 + 0.105 * (y0 - 4), 0.9 + 0.105 * (y1 - 4)
                    v_ligne(u + dx - w0, y0, u + dx + w1, y1, c, 0.26)
                    v_ligne(u + dx + w0, y0, u + dx - w1, y1, c, 0.26)
                    v_ligne(u + dx - w1, y1, u + dx + w1, y1, c, 0.34)
            v_ligne(u + 0.9, 4, u + 3.0, 24, rgba(fer_clair, 200), 0.18)
        # Poutre en treillis et tablier
        v_remplir(rect(-9, 1.2, 112, 0.7), fer)
        v_remplir(rect(-9, 4.0, 112, 0.6), fer)
        for i in range(56):
            u = -9 + i * 2
            v_ligne(u, 1.6, u + 1, 4.2, fer, 0.3)
            v_ligne(u + 1, 4.2, u + 2, 1.6, fer, 0.3)
        v_remplir(rect(-9, 0.15, 112, 1.1), "#6B4B45")
        for i in range(94):
            v_remplir(rect(-9 + i * 1.2, 0.15, 0.55, 1.1), "#3B2B36")
        v_ligne(-9, 0.1, 103, 0.1, "#FFD9AC", 0.3)
        v_ligne(-9, 1.3, 103, 1.3, rgba("#F2B08C", 190), 0.16)

    def bogies(u0, u1):
        v_remplir(rect(u0 + 0.6, -1.5, u1 - u0 - 1.2, 0.9), "#232636")
        for u in (u0 + 2.2, u0 + 4.4, u1 - 4.4, u1 - 2.2):
            for r, c in ((0.95, "#181A28"), (0.55, "#7C7486"), (0.2, "#181A28")):
                roue = QPainterPath()
                roue.addEllipse(QPointF(u, -0.85), r * 0.82, r)
                v_remplir(roue, c)

    def voiture(u0, u1, caisse, ombre, accent, graine):
        """Voiture à deux niveaux : salon vitré et pont-promenade ouvert."""
        alea = random.Random(graine)
        l = u1 - u0
        bogies(u0, u1)
        v_remplir(rect(u0, -8.0, l, 6.6), degrade(0, 60, 0, 80, caisse, caisse, ombre))
        v_remplir(rect(u0, -2.5, l, 0.5), accent)
        v_remplir(rect(u0, -1.9, l, 0.5), ombre)
        # Baies cintrées, éclairées de l'intérieur
        n = 5
        pas = (l - 1.2) / n
        for i in range(n):
            x, w = u0 + 0.6 + i * pas + 0.35, pas - 0.7
            for m, c in ((0.28, "#FFF6E4"), (0.0, "#FFD98C")):
                v_remplir(
                    trace(
                        (x - m, -3.2 + m),
                        (x - m, -5.8),
                        (x - m, -7.2 - m, x + w / 2, -7.2 - m),
                        (x + w + m, -7.2 - m, x + w + m, -5.8),
                        (x + w + m, -3.2 + m),
                    ),
                    c,
                )
            v_remplir(rect(x, -4.3, w, 1.1), "#C97C52")
            tete_ = QPainterPath()
            tete_.addEllipse(QPointF(x + w * alea.uniform(0.3, 0.7), -4.7), 0.42, 0.62)
            v_remplir(tete_, alea.choice(("#5A3328", "#8A5138", "#3B2430")))
            v_ligne(x + w / 2, -7.0, x + w / 2, -3.3, rgba("#FFF6E4", 210), 0.16)
        # Voyageurs du pont supérieur
        for i in range(8):
            x = u0 + 1.2 + i * (l - 2.4) / 7 + alea.uniform(-0.25, 0.25)
            v_remplir(
                rect(x - 0.62, -10.9, 1.24, 2.6),
                alea.choice(
                    ("#F25C54", "#FFF3DC", "#F7B733", "#2FA8A0", "#5B7FD0", "#E98AB0")
                ),
            )
            tete_ = QPainterPath()
            tete_.addEllipse(QPointF(x, -11.6), 0.46, 0.7)
            v_remplir(tete_, alea.choice(("#5A3328", "#8A5138", "#C98A62", "#3B2430")))
            if alea.random() < 0.45:
                v_remplir(
                    trace(
                        (x - 0.85, -11.95),
                        (x - 0.4, -12.9, x, -12.9),
                        (x + 0.4, -12.9, x + 0.85, -11.95),
                    ),
                    "#F4DFA8",
                )
        # Garde-corps, poteaux et toit à lambrequin
        v_remplir(rect(u0, -8.7, l, 0.8), "#FFF6E4")
        v_ligne(u0, -10.3, u1, -10.3, "#FFF6E4", 0.34)
        for i in range(int(l / 0.75)):
            v_ligne(
                u0 + 0.2 + i * 0.75, -8.6, u0 + 0.2 + i * 0.75, -10.3, "#FFF6E4", 0.16
            )
        for i in range(6):
            x = u0 + 0.2 + i * (l - 0.4) / 5
            v_ligne(x, -8.6, x, -14.2, "#FFF6E4", 0.3)
        toit = trace(
            (u0 - 0.35, -14.0),
            (u0 - 0.2, -15.5, u0 + 1.2, -15.7),
            (u1 - 1.2, -15.7),
            (u1 + 0.2, -15.5, u1 + 0.35, -14.0),
        )
        v_remplir(toit, "#FFF9EC")
        v_remplir(rect(u0 - 0.35, -14.4, l + 0.7, 0.5), accent)
        festons = QPainterPath()
        for i in range(int(l / 0.9) + 1):
            x = u0 - 0.35 + i * 0.9
            festons.addPath(trace((x, -14.0), (x + 0.45, -12.9, x + 0.9, -14.0)))
        v_remplir(festons, caisse)
        v_ligne(u0 + 0.8, -15.7, u1 - 0.8, -15.7, "#FFE7B8", 0.26)

    def locomotive():
        bleu, bleu_ombre, jaune = "#1C5FA8", "#103C78", "#FFC93C"
        bogies(0.3, 12)
        v_remplir(
            rect(0, -11.2, 12, 9.8), degrade(0, 62, 0, 80, "#2D78C4", bleu, bleu_ombre)
        )
        v_remplir(rect(0, -5.4, 12, 1.2), jaune)
        v_remplir(rect(0, -3.8, 12, 0.4), "#FFF6E4")
        # Cabine et capot ajouré
        v_remplir(rect(0.8, -10.2, 1.7, 3.9), "#FFE3A0")
        v_remplir(rect(3.1, -10.2, 1.7, 8.4), "#17508F")
        v_remplir(rect(3.3, -10.0, 1.3, 3.2), "#FFE3A0")
        for i in range(9):
            v_ligne(
                6.0 + i * 0.62, -10.0, 6.0 + i * 0.62, -6.4, rgba("#0A2A58", 210), 0.26
            )
        v_remplir(
            trace(
                (-0.3, -11.1),
                (0.2, -12.4, 1.4, -12.5),
                (11, -12.5),
                (12, -12.4, 12.2, -11.1),
            ),
            "#FFF6E4",
        )
        v_remplir(rect(7.5, -13.5, 1.6, 1.1), "#2B2F42")

        # Face avant, tournée vers nous
        def face(a, y):
            """a : 0 au ras du flanc, 1 au bord gauche ; y : hauteur du plan."""
            p = voie.map(QPointF(0, y))
            t = a * 5.0 / 66
            return p.x() - a * 5.0, p.y() + (HORIZON - p.y()) * t

        def plaque(a0, y0, a1, y1, couleur):
            remplir(
                trace(face(a0, y0), face(a1, y0), face(a1, y1), face(a0, y1)), couleur
            )

        plaque(0, -11.2, 1, -1.4, degrade(1, 0, 6, 0, "#174E92", "#2D78C4"))
        plaque(0, -5.4, 1, -4.2, jaune)
        plaque(0.08, -10.2, 0.46, -6.8, "#FFEBB4")
        plaque(0.54, -10.2, 0.92, -6.8, "#FFEBB4")
        plaque(-0.02, -2.6, 1.05, -1.0, "#C8332F")
        remplir(
            trace(
                face(0, -11.1), face(1.04, -11.1), face(0.9, -12.3), face(0.1, -12.5)
            ),
            "#FFF6E4",
        )
        for a in (0.2, 0.8):
            x, y = face(a, -3.3)
            halo(x, y, 3.4, 3.4, "#FFF0B0", 150)
            ovale(x, y, 0.62, 0.72, "#FFFDEB")
        x, y = face(0.5, -11.8)
        halo(x, y, 2.6, 2.6, "#FFF0B0", 150)
        ovale(x, y, 0.5, 0.55, "#FFFDEB")

    def train():
        for u0, u1, c, o, a, g in (
            (70.2, 88, "#7E5CB8", "#4C3788", "#FFC93C", 4),
            (51.2, 69, "#F6B42E", "#B8741E", "#D9483B", 3),
            (32.2, 50, "#F0604A", "#A83238", "#FFF6E4", 2),
            (13.2, 31, "#16A3A0", "#0B6272", "#FFC93C", 1),
        ):
            voiture(u0, u1, c, o, a, g)
        locomotive()

    # 1.7 -- Ravine ------------------------------------------------------------

    def ravine():
        """Vallon boisé que franchit le viaduc, et son torrent."""
        terre = trace(
            (-2, 66),
            (40, 64),
            (50, 65.5, 58, 70),
            (66, 72.5, 74, 69),
            (82, 62, 102, 57),
            (102, 102),
            (-2, 102),
        )
        remplir(terre, degrade(0, 62, 0, 100, "#3C8564", "#1D5F55", "#0C3640"))
        alea = random.Random(77)
        for y0, r in ((68, 1.7), (71.5, 2.1), (75.5, 2.6), (80.5, 3.2)):
            t = (y0 - 68) / 14
            for i in range(int(108 / (r * 1.7))):
                x = -2 + i * r * 1.7 + alea.uniform(-1, 1)
                y = y0 + alea.uniform(-1, 1)
                if (
                    y < 70.5 + (2.5 if 58 < x < 74 else -3)
                    or abs(x - 60 + t * 6) < 3 + t
                ):
                    continue
                feuillu(
                    x,
                    y,
                    r * 1.3,
                    r,
                    mix("#2B6F5C", "#124547", t),
                    mix("#4E9668", "#276B52", t),
                    mix("#D3CB7C", "#9DBB62", t),
                    alea,
                    0.7 + 0.35 * t,
                )
        for i in range(9):
            x = 80 + i * 2.7
            y = 64.5 - i * 0.95 + alea.uniform(-0.6, 0.6)
            for k in range(3):
                feuillu(
                    x + alea.uniform(-1, 1),
                    y + k * 3.2,
                    2.9,
                    2.3,
                    "#23655A",
                    "#418C63",
                    "#D3CB7C",
                    alea,
                    0.8,
                )
        axe = lisser(
            [
                (66, 71),
                (62.5, 73.5),
                (56.5, 76.5),
                (54.5, 81),
                (59.5, 86),
                (58, 92),
                (49, 103),
            ],
            8,
        )
        largeurs = (0.5, 1.0, 1.5, 2.3, 3.2, 4.6, 7.0)
        eau = ruban(axe, largeurs)
        remplir(ruban(axe, [l * 1.22 + 0.3 for l in largeurs]), "#0D3A42")
        remplir(eau, degrade(0, 71, 0, 100, "#FFD9A6", "#8CCDBE", "#2D9AA2", "#0F6B85"))
        painter.save()
        painter.setClipPath(eau, Qt.ClipOperation.IntersectClip)
        for _ in range(nombre(130)):
            x, y = alea.choice(axe)
            k = 0.4 + (y - 70) / 14
            x += alea.uniform(-1.8, 1.8) * k
            y += alea.uniform(-0.8, 0.8)
            courbe(
                x - k,
                y,
                x,
                y + 0.3 * k,
                x + k,
                y - 0.1,
                rgba(alea.choice(("#FFF6DE", "#FFD9A6", "#0D5A74")), 150),
                0.12 + 0.1 * k,
            )
        painter.restore()
        for x, y, r in (
            (55.5, 82.6, 1.2),
            (60.8, 82.2, 1.0),
            (53.8, 87.6, 1.7),
            (64.2, 88.8, 1.9),
            (58.6, 90.4, 1.2),
            (50.2, 94.6, 2.1),
        ):
            ovale(x, y + r * 0.5, r * 1.6, r * 0.4, rgba("#FFFFFF", 165))
            roc = trace(
                (x - r * 1.2, y + r * 0.5),
                (x - r * 1.1, y - r * 0.3),
                (x - r * 0.4, y - r * 0.85),
                (x + r * 0.5, y - r * 0.75),
                (x + r * 1.15, y - r * 0.1),
                (x + r * 1.25, y + r * 0.5),
                (x, y + r * 0.8, x - r * 1.2, y + r * 0.5),
            )
            remplir(roc, "#3E4A5E")
            remplir(
                trace(
                    (x - r * 0.4, y - r * 0.85),
                    (x + r * 0.5, y - r * 0.75),
                    (x + r * 1.15, y - r * 0.1),
                    (x + r * 0.3, y + r * 0.1),
                ),
                "#D69C84",
            )
            remplir(
                trace(
                    (x + r * 1.15, y - r * 0.1),
                    (x + r * 1.25, y + r * 0.5),
                    (x + r * 0.4, y + r * 0.7),
                    (x + r * 0.3, y + r * 0.1),
                ),
                "#8A7280",
            )

    def cocotier(x, pied, hx, hy, e, graine):
        axe = lisser([(x, pied), (x + (hx - x) * 0.25, (pied + hy) / 2), (hx, hy)], 9)
        remplir(ruban(axe, (0.75 * e, 0.42 * e)), "#5A3F3E")
        remplir(ruban(axe, (0.75 * e, 0.42 * e), -1, -0.2), "#C98F6E")
        for px, py in axe[1::2]:
            ligne(px - 0.5 * e, py, px + 0.5 * e, py + 0.12, rgba("#2B2230", 150), 0.14)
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
            couleur = alea.choice(("#14504A", "#1F6B50", "#2F8055"))
            n = 15 if detail else 8
            for i in range(1, n):
                p = nervure.pointAtPercent(i / n)
                for s in (-1, 1):
                    ligne(
                        p.x(),
                        p.y(),
                        p.x() + s * 0.8 * e + dx * 0.08 * e,
                        p.y() + 2.1 * e * (1 - i / n * 0.45),
                        couleur if s < 0 else mix(couleur, "#E8C878", 0.4),
                        0.36 * e,
                    )
            trait(nervure, mix(couleur, "#F0D488", 0.45), 0.26 * e)
        for ox, oy in ((-0.7, 0.6), (0.6, 0.8), (0, 1.3)):
            ovale(hx + ox * e, hy + oy * e, 0.62 * e, 0.68 * e, "#8A5A36")

    def feuille(x, y, angle, l, large, couleur, nervure):
        """Grande feuille tropicale à nervures pennées."""
        painter.save()
        painter.translate(x, y)
        painter.rotate(angle)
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
            rgba("#FFE39A", 34),
        )
        courbe(0, 0, l * 0.5, -large * 0.08, l * 0.95, 0, rgba(nervure, 200), 0.26)
        if detail:
            for i in range(1, 8):
                k = i / 8.4
                w = large * 0.8 * math.sin(math.pi * (0.16 + 0.8 * k))
                for s in (-1, 1):
                    courbe(
                        l * k,
                        0,
                        l * (k + 0.05),
                        s * w * 0.5,
                        l * (k + 0.13),
                        s * w * 0.92,
                        rgba(nervure, 105),
                        0.16,
                    )
        painter.restore()

    def sous_bois():
        """Premier plan de la ravine, devant les piles du viaduc."""
        alea = random.Random(31)
        cocotier(33, 101, 36.5, 87.2, 0.92, 5)
        for x, y, r in (
            (43.5, 84.5, 2.6),
            (47.5, 88.5, 2.7),
            (42, 90.5, 3.0),
            (69.5, 86.5, 2.6),
            (75.5, 89.5, 3.2),
            (26, 97, 4.2),
            (33, 99, 4.0),
            (39.5, 97.5, 3.6),
            (44, 101, 3.8),
            (66, 97, 3.8),
            (72, 94.5, 4.4),
            (69, 101, 4.2),
            (78, 99, 5.0),
            (86, 97, 5.4),
            (95, 99, 6.0),
        ):
            feuillu(x, y, r * 1.2, r, "#0B3038", "#1C5B4B", "#7FA955", alea, 1.15)
        for x, y, a, l, w, c in (
            (39, 102, -118, 12, 2.6, "#1B6A4E"),
            (42, 103, -78, 13, 2.7, "#2A8257"),
            (45, 103, -44, 11, 2.4, "#175C4A"),
            (66, 103, -128, 11, 2.5, "#1B6A4E"),
            (69, 104, -92, 13, 2.8, "#2A8257"),
            (74, 104, -58, 11, 2.5, "#175C4A"),
        ):
            feuille(x, y, a, l, w, c, "#C9DE86")

    # 1.8 -- Canne à sucre -----------------------------------------------------

    def cannes():
        """Champ de canne en fleur, d'où le train tire son nom."""
        alea = random.Random(1834)
        remplir(
            trace((-2, 90), (12, 88.5, 24, 93), (31, 97, 34, 102), (-2, 102)),
            degrade(0, 88, 0, 101, "#2A6B45", "#0C3136"),
        )
        tiges = [
            (alea.uniform(-2, 30), alea.uniform(98, 104), alea.uniform(0.85, 1.15))
            for _ in range(26 if detail else 14)
        ]
        for x, pied, k in sorted(tiges, key=lambda t: t[1]):
            cime = pied - 14.5 * k + max(0, x - 14) * 0.24
            dx = alea.uniform(-0.8, 1.0)
            teinte = alea.choice(("#A9B24C", "#C7B65A", "#8E9E46", "#B98A6A"))
            axe = lisser(
                [(x, pied), (x + dx * 0.4, (pied + cime) / 2), (x + dx, cime)], 6
            )
            remplir(ruban(axe, (0.52, 0.4)), mix(teinte, "#1E3B38", 0.45))
            remplir(ruban(axe, (0.52, 0.4), -1, 0.05), teinte)
            for px, py in axe[1::2]:
                ligne(px - 0.5, py, px + 0.5, py, "#4A4A34", 0.24)
            for i in range(5):
                courbe(
                    x + alea.uniform(-0.6, 0.6),
                    pied + 0.4,
                    x + alea.uniform(-1.6, 1.6),
                    pied - 1.4,
                    x + alea.uniform(-3, 3),
                    pied - alea.uniform(0.4, 2.2),
                    alea.choice(("#1E5C44", "#2F7A4A", "#0F3B38")),
                    0.4,
                )
            # Longues feuilles retombantes
            for i in range(7):
                a = math.radians(alea.uniform(-165, -15))
                l = alea.uniform(5, 9)
                y0 = cime + alea.uniform(0, 5)
                fx, fy = x + dx + math.cos(a) * l, y0 + math.sin(a) * l * 0.45 + 2.4
                mx, my = (
                    x + dx + math.cos(a) * l * 0.45,
                    y0 + math.sin(a) * l * 0.95 - 0.6,
                )
                c = alea.choice(("#2F7A4A", "#4F9A50", "#8FB955", "#1E5C44", "#C6CE6A"))
                remplir(
                    trace(
                        (x + dx, y0),
                        (mx, my - 0.35, fx, fy),
                        (mx, my + 0.45, x + dx, y0 + 0.5),
                    ),
                    c,
                )
            # Plumets argentés
            if alea.random() < 0.42 and x < 25:
                haut = cime - alea.uniform(4.5, 7)
                courbe(
                    x + dx, cime, x + dx, haut + 2, x + dx + 0.8, haut, "#C9B98A", 0.22
                )
                for _ in range(nombre(46)):
                    t = alea.random()
                    px, py = x + dx + 0.7 * (1 - t), haut + t * 4.6
                    e = 0.35 + 1.0 * math.sin(math.pi * (0.15 + 0.75 * t))
                    s = alea.choice((-1, 1))
                    courbe(
                        px,
                        py,
                        px + s * e * 0.7,
                        py - 0.2,
                        px + s * e,
                        py + 0.8,
                        rgba(alea.choice(("#FFF0DE", "#F7CDB8", "#D9A9B4")), 190),
                        0.2,
                    )

    # 1.9 -- Flamboyant --------------------------------------------------------

    def fronde(x, y, angle, l, couleur, reflet):
        """Feuille du flamboyant, plumeuse comme une fougère."""
        painter.save()
        painter.translate(x, y)
        painter.rotate(angle)
        axe = trace((0, 0), (l * 0.5, -l * 0.12, l, l * 0.12), ferme=False)
        n = 13 if detail else 6
        pennes = QPainterPath()
        for i in range(1, n + 1):
            p = axe.pointAtPercent(i / (n + 0.6))
            w = l * 0.34 * math.sin(math.pi * (0.16 + 0.76 * i / n))
            e = l * 0.024
            for s in (-1, 1):
                bx, by = p.x() + w * 0.5, p.y() + s * w
                mx, my = p.x() + w * 0.2, p.y() + s * w * 0.55
                pennes.moveTo(p)
                pennes.quadTo(mx - e, my, bx, by)
                pennes.quadTo(mx + e * 2, my, p.x() + e, p.y())
        remplir(pennes, couleur)
        trait(axe, reflet, 0.16)
        painter.restore()

    def fleur(x, y, r, angle):
        """Fleur de flamboyant : quatre pétales écarlates, un étendard moucheté."""
        painter.save()
        painter.translate(x, y)
        painter.rotate(angle)
        for i in range(5):
            painter.save()
            painter.rotate(i * 72)
            petale = trace(
                (0, -0.06 * r),
                (0.3 * r, -0.1 * r),
                (0.42 * r, -0.62 * r, 1.02 * r, -0.56 * r, 1.08 * r, -0.05 * r),
                (1.04 * r, 0.5 * r, 0.44 * r, 0.6 * r, 0.3 * r, 0.1 * r),
                (0, 0.06 * r),
            )
            if i:
                remplir(petale, degrade(0, 0, r, 0, "#A80F22", "#E8271F", "#FF6A3A"))
            else:
                remplir(petale, degrade(0, 0, r, 0, "#F29A2E", "#FFD48A", "#FF9A62"))
                if detail:
                    for dy in (-0.26, -0.08, 0.1, 0.28):
                        courbe(
                            0.34 * r,
                            dy * 0.4 * r,
                            0.6 * r,
                            dy * 1.1 * r,
                            0.92 * r,
                            dy * r,
                            rgba("#D21F22", 210),
                            0.05 * r,
                        )
            trait(petale, rgba("#7E0A1C", 120), 0.045 * r)
            painter.restore()
        if detail:
            for i in range(8):
                a = math.radians(100 + i * 23)
                l = r * (0.62 + 0.1 * (i % 3))
                courbe(
                    0,
                    0,
                    l * 0.4 * math.cos(a) + 0.12 * r,
                    l * 0.5 * math.sin(a),
                    l * math.cos(a),
                    l * math.sin(a),
                    "#C9152A",
                    0.05 * r,
                )
                ovale(l * math.cos(a), l * math.sin(a), 0.07 * r, 0.05 * r, "#FFD98A")
        ovale(0, 0, 0.13 * r, 0.13 * r, "#7E0A1C")
        painter.restore()

    def branche(points, largeurs, graine):
        axe = lisser(points, 9)
        remplir(ruban(axe, largeurs), "#4A3238")
        remplir(ruban(axe, largeurs, 0.0, 1), "#7E5448")
        remplir(ruban(axe, largeurs, 0.5, 0.95), "#D99A72")
        alea = random.Random(graine)
        for _ in range(nombre(26)):
            i = alea.randint(0, len(axe) - 4)
            x, y = axe[i]
            xb, yb = axe[min(len(axe) - 1, i + alea.randint(3, 8))]
            d = alea.uniform(-0.8, 0.8) * min(largeurs)
            ligne(x, y + d, xb, yb + d, rgba("#2A1B26", 130), 0.14)

    def ramure():
        """Couronne en fleur qui encadre le lever de soleil."""
        alea = random.Random(1967)
        branche(
            [(103, 30), (96, 18), (86, 10.5), (74, 7.6), (64, 8.6)],
            (1.9, 1.5, 1.1, 0.8, 0.25),
            1,
        )
        branche([(103, 14), (94, 6), (84, 1), (78, -2)], (1.5, 1.1, 0.8, 0.6), 2)
        branche([(101, 26), (96.6, 32), (95, 40)], (1.0, 0.7, 0.3), 3)
        grappes = (
            (65, 8, 2.5),
            (71, 3.5, 3.4),
            (73, 9.8, 2.8),
            (79.5, 5.5, 3.8),
            (82, 12.4, 3.2),
            (87.5, 3, 3.8),
            (89.5, 11, 3.8),
            (95.5, 6, 4.2),
            (94.5, 16.5, 3.9),
            (100, 13, 4.0),
            (100.5, 23.5, 3.7),
            (94.6, 25, 2.9),
            (97, 33.5, 3.0),
            (101, 40, 2.6),
        )
        for x, y, r in grappes:  # feuillage plumeux derrière les fleurs
            for _ in range(5 if detail else 3):
                fronde(
                    x + alea.uniform(-1, 1),
                    y + alea.uniform(-1, 1),
                    alea.uniform(20, 160),
                    alea.uniform(5.5, 8.5),
                    alea.choice(("#1F6A4E", "#3B8C55", "#17544A", "#6FAE5A")),
                    "#C5DB80",
                )
        for x, y, r in grappes:
            # Masse écarlate, puis fleurs ouvertes et boutons
            for couleur, k, n in (
                ("#7E0F26", 1.12, 15),
                ("#B81A26", 1.0, 15),
                ("#E8352A", 0.85, 12),
            ):
                for _ in range(n):
                    a, d = alea.uniform(0, 6.28), math.sqrt(alea.random()) * r * k
                    ovale(
                        x + d * math.cos(a) - (1.12 - k) * 2,
                        y + d * math.sin(a) * 0.8 - (1.12 - k) * 2,
                        alea.uniform(0.5, 1.0),
                        alea.uniform(0.35, 0.7),
                        couleur,
                    )
            for _ in range(4):
                a = alea.uniform(0.3, 2.8)
                bx, by = x + r * 1.15 * math.cos(a), y + r * 0.95 * math.sin(a)
                courbe(x, y, bx, by - 1, bx, by, "#5B7F3E", 0.16)
                ovale(bx, by, 0.36, 0.5, alea.choice(("#C8D26A", "#E8553A", "#A9B84E")))
            n = 7 if r > 3.3 else 5
            for i in range(n):
                a = i * 2.4 + alea.uniform(-0.3, 0.3)
                d = r * 0.86 * math.sqrt((i + 0.4) / n)
                fleur(
                    x + math.cos(a) * d,
                    y + math.sin(a) * d * 0.8,
                    alea.uniform(1.25, 1.95),
                    alea.uniform(-180, 180),
                )

    # 1.10 -- Singe vert -------------------------------------------------------

    def pelage(points, l0, l1, dx, dy, couleurs, epaisseur, graine, n):
        """Poils courts plantés autour d'une ligne, couchés dans une direction."""
        if not detail:
            return
        alea = random.Random(graine)
        axe = lisser(points, 10)
        for _ in range(nombre(n)):
            x, y = alea.choice(axe)
            x += alea.uniform(-l0, l0)
            y += alea.uniform(-l0, l0) * 0.6
            k = alea.uniform(0.6, 1.2) * l1
            courbe(
                x,
                y,
                x + dx * k * 0.6 + 0.1,
                y + dy * k * 0.4,
                x + dx * k,
                y + dy * k,
                alea.choice(couleurs),
                epaisseur,
            )

    def singe():
        dos, dos_clair, dos_ombre = "#8C7F4A", "#D9BC6A", "#4C4A3C"
        ventre, ventre_ombre = "#F3E3C0", "#B9A590"
        noir, or_ = "#2A2430", "#FFE2A2"

        painter.save()
        painter.translate(85, 87.4)

        # Queue qui pend sous la branche
        queue = lisser(
            [
                (5.6, -3.2),
                (9.0, -0.4),
                (9.2, 4.4),
                (6.6, 8.4),
                (7.4, 12.4),
                (10.2, 13.6),
            ],
            9,
        )
        remplir(ruban(queue, (1.15, 1.1, 1.0, 0.95, 0.85, 0.5)), dos_ombre)
        remplir(ruban(queue, (1.15, 1.1, 1.0, 0.95, 0.85, 0.5), -0.1, 0.9), dos)
        remplir(ruban(queue, (1.15, 1.1, 1.0, 0.95, 0.85, 0.5), 0.45, 0.95), dos_clair)

        # Membres du second plan
        for points, larg in (
            ([(-3.4, -8.6), (-7.0, -5.4), (-7.6, -0.9)], (1.6, 1.25, 0.9)),
            ([(-3.0, -17.2), (-6.6, -13.0), (-9.8, -15.4)], (1.5, 1.2, 0.8)),
        ):
            remplir(ruban(lisser(points, 8), larg), ventre_ombre)
            remplir(
                ruban(lisser(points, 8), larg, 0.2, 1), mix(ventre_ombre, ventre, 0.6)
            )
        remplir(
            trace(
                (-6.8, -0.9),
                (-8.6, -1.6, -11.0, -0.2),
                (-10.6, 0.7, -8.6, 0.5),
                (-6.8, 0.5),
            ),
            noir,
        )

        # Corps
        corps = trace(
            (1.8, -20),
            (6.8, -18.6, 9.4, -12, 9.0, -6),
            (8.8, -2.4, 6.6, -0.1, 3.4, 0.2),
            (-3.6, 0.2),
            (-5.2, -4, -5.4, -9, -4.6, -13),
            (-4.2, -16.6, -3.2, -18.8, -1.8, -20),
        )
        remplir(corps, degrade(-5, 0, 9.4, 0, dos_clair, dos, dos, dos_ombre))
        remplir(
            trace(
                (-1.6, -19.4),
                (-3.4, -18, -4.5, -15, -4.8, -12),
                (-5.3, -8, -4.8, -3.4, -3.6, 0.1),
                (0.8, 0.1),
                (1.6, -6, 1.8, -13, 0.4, -18),
            ),
            degrade(-5, 0, 2, 0, "#FFF5DC", ventre, ventre_ombre),
        )
        pelage(
            [(3, -18.6), (6.6, -14), (7.8, -8), (6.8, -3)],
            2.0,
            1.6,
            0.35,
            0.95,
            (dos_clair, dos_ombre, "#A8965A", "#6E6742"),
            0.15,
            1,
            190,
        )
        pelage(
            [(-2.4, -17), (-3.6, -11), (-3, -4)],
            1.3,
            1.3,
            -0.1,
            1,
            ("#FFFFFF", "#D9C4A2", "#E9D6B0"),
            0.13,
            2,
            80,
        )

        # Jambe, cuisse repliée et pied du premier plan
        jambe = lisser([(-3.4, -8.2), (-3.9, -4.6), (-3.4, -1.0)], 8)
        remplir(ruban(jambe, (1.7, 1.25, 0.95)), dos_ombre)
        remplir(ruban(jambe, (1.7, 1.25, 0.95), -0.4, 1), "#A99A72")
        remplir(ruban(jambe, (1.7, 1.25, 0.95), 0.3, 1), ventre)
        cuisse = trace(
            (8.4, -4.4),
            (8.2, -9.6, 0.6, -12.6, -3.4, -10.4),
            (-5.6, -9, -5.2, -6.4, -3.0, -5.8),
            (0.2, -4.8, 1.2, -2, 2.4, 0.2),
            (6.6, 0.4, 8.4, -1.6, 8.4, -4.4),
        )
        remplir(cuisse, degrade(-4, -11, 7, 0, dos_clair, dos, dos_ombre))
        trait(
            trace((8.0, -8.0), (3.4, -12.4, -3.4, -10.4), ferme=False),
            rgba(or_, 160),
            0.2,
        )
        pelage(
            [(6.4, -6), (2, -8.8), (-2.4, -8.6)],
            1.7,
            1.5,
            0.8,
            0.5,
            (dos_clair, dos_ombre, "#A8965A"),
            0.15,
            3,
            95,
        )
        remplir(
            trace(
                (-2.5, -1.2),
                (-4.6, -1.9, -7.4, -0.4),
                (-7.0, 0.8, -4.6, 0.6),
                (-2.3, 0.7),
            ),
            noir,
        )
        for i in range(3):
            ligne(-6.6 + i * 1.0, -0.55, -6.9 + i * 1.0, 0.35, "#5C5260", 0.16)

        # Mangue et bras du premier plan
        mangue = trace(
            (-10.2, -18.6),
            (-7.6, -20.4, -5.6, -18, -6.6, -15.6),
            (-7.4, -13.8, -10.6, -13.6, -11.2, -15.6),
            (-11.6, -17, -11, -18.2, -10.2, -18.6),
        )
        remplir(
            mangue,
            degrade(-11, -19, -6, -14, "#FFD23F", "#FF9A2E", "#E2432E", "#8E9E3A"),
        )
        ovale(-9.6, -17.2, 0.6, 0.95, rgba("#FFF6C8", 190))
        ligne(-8.6, -19.4, -8.2, -20.5, "#5A3F2E", 0.3)
        feuille(-8.2, -20.4, -28, 3.2, 0.7, "#4F9A50", "#D3E48E")
        for i in range(4):
            x0, y0 = -11.0 + 0.42 * i, -16.6 + 0.86 * i
            courbe(
                x0 - 0.35,
                y0 + 0.2,
                x0 + 0.5,
                y0 - 0.3,
                x0 + 1.15,
                y0 + 0.05,
                noir,
                0.62,
            )
        bras = lisser(
            [(3.6, -18.8), (2.6, -15.6), (0.8, -11.8), (-2.6, -11.9), (-6.4, -14.6)], 9
        )
        painter.save()
        painter.translate(0.3, 0.5)
        remplir(ruban(bras, (0.3, 2.1, 1.6, 1.2, 0.8)), rgba("#3A3030", 90))
        painter.restore()
        remplir(ruban(bras, (0.3, 2.1, 1.6, 1.2, 0.8)), dos)
        remplir(ruban(bras, (0.3, 2.1, 1.6, 1.2, 0.8), 0.25, 1), dos_clair)
        pelage(
            [(2.2, -16), (0.8, -12.4)],
            1.0,
            1.2,
            -0.3,
            0.9,
            (dos_clair, dos_ombre),
            0.14,
            4,
            36,
        )
        remplir(
            trace(
                (-5.8, -15.6),
                (-7.0, -16.6, -8.3, -16.3),
                (-8.6, -15.0, -7.4, -14.0),
                (-6.0, -13.6, -5.6, -14.4),
            ),
            noir,
        )
        for i in range(3):
            courbe(
                -7.6 + i * 0.2,
                -16.0 + i * 0.62,
                -8.6,
                -15.9 + i * 0.6,
                -8.9 + i * 0.12,
                -15.5 + i * 0.56,
                noir,
                0.42,
            )

        # Tête, tournée vers nous
        painter.translate(-1.4, -23.6)
        painter.rotate(-5)
        for s in (-1, 1):
            ovale(s * 4.9, -0.9, 1.35, 1.6, noir)
            ovale(s * 4.95, -0.8, 0.78, 1.0, "#6E545C")
        crane = trace(
            (0, -5.5),
            (3.2, -5.5, 5.1, -3.4, 5.1, -0.8),
            (5.0, 2.4, 3.2, 5.0, 0, 5.3),
            (-3.2, 5.0, -5.0, 2.4, -5.1, -0.8),
            (-5.1, -3.4, -3.2, -5.5, 0, -5.5),
        )
        remplir(crane, degrade(-4, -5, 4, 4, "#E4C672", "#A59350", dos_ombre))
        pelage(
            [(-3.2, -3), (0, -4.4), (3.2, -3)],
            1.0,
            1.1,
            0.0,
            -1,
            (dos_clair, "#6E6742", "#F0D88A"),
            0.13,
            5,
            70,
        )
        for s in (-1, 1):  # favoris en éventail
            clair = "#FFF6DA" if s < 0 else "#E6D2AC"
            pointes = [(s * 2.0, -1.6)]
            for i in range(9):
                a = math.radians(-32 + i * 15)
                pointes.append((s * (1.6 + 4.7 * math.cos(a)), 0.6 + 4.9 * math.sin(a)))
                b = a + math.radians(7.5)
                pointes.append((s * (1.6 + 3.7 * math.cos(b)), 0.6 + 3.9 * math.sin(b)))
            remplir(trace(*pointes, (s * 0.8, 4.4)), clair)
            if detail:
                for i in range(9):
                    a = math.radians(-28 + i * 14)
                    ligne(
                        s * (1.8 + 1.6 * math.cos(a)),
                        0.6 + 1.7 * math.sin(a),
                        s * (1.6 + 3.9 * math.cos(a)),
                        0.6 + 4.1 * math.sin(a),
                        rgba("#B79C74", 150),
                        0.12,
                    )
        trait(
            trace(
                (-3.5, -1.3),
                (-2.8, -3.5, -0.9, -3.4, 0, -2.4),
                (0.9, -3.4, 2.8, -3.5, 3.5, -1.3),
                ferme=False,
            ),
            "#FFF6DA",
            0.8,
        )
        masque = trace(
            (0, -2.2),
            (1.2, -3.1, 3.2, -2.5, 3.2, -0.5),
            (3.2, 1.3, 2.2, 1.7, 2.1, 3.0),
            (1.9, 4.8, 0.9, 5.2, 0, 5.2),
            (-0.9, 5.2, -1.9, 4.8, -2.1, 3.0),
            (-2.2, 1.7, -3.2, 1.3, -3.2, -0.5),
            (-3.2, -2.5, -1.2, -3.1, 0, -2.2),
        )
        remplir(masque, degrade(-3, -2, 3, 5, "#544A58", "#2F2834", "#1B1722"))
        halo(-0.3, 3.2, 1.7, 1.5, "#85747E", 150)
        ligne(0, -0.9, 0, 1.6, rgba("#8E7C86", 150), 0.5)
        for s in (-1, 1):
            x = s * 1.55
            ovale(x, -0.35, 1.08, 0.96, "#100C16")
            g = QRadialGradient(QPointF(x, -0.15), 0.85)
            g.setColorAt(0, QColor("#FFC25A"))
            g.setColorAt(1, QColor("#9A4F16"))
            ovale(x, -0.32, 0.78, 0.78, g)
            ovale(x, -0.32, 0.4, 0.42, "#0D0912")
            ovale(x - 0.28, -0.62, 0.2, 0.2, "#FFFFFF")
            courbe(x - 1.0, -0.7, x, -1.65, x + 1.0, -0.7, "#0D0912", 0.3)
            courbe(s * 0.16, 2.5, s * 0.45, 2.2, s * 0.58, 2.66, "#0D0912", 0.22)
        courbe(-1.15, 3.7, 0, 4.7, 1.15, 3.7, "#0D0912", 0.24)
        trait(
            trace((-5.0, -1.6), (-4.6, -4.4, -2.4, -5.6, 0, -5.6), ferme=False),
            rgba(or_, 220),
            0.24,
        )
        painter.restore()

    # 1.11 -- Pélicans et drapeau ----------------------------------------------

    def pelican(x, y, e, battement):
        """Pélican brun en vol plané, bec vers la droite."""
        painter.save()
        painter.translate(x, y)
        painter.scale(e, e)
        h = battement
        remplir(
            trace(
                (0.6, -0.6),
                (1.6, -3.4 * h, 0.2, -5.6 * h, -1.6, -7.4 * h),
                (-2.4, -4.6 * h, -2.6, -2.4 * h, -1.6, -0.4),
            ),
            "#3A3148",
        )
        remplir(
            trace(
                (-5.4, 0.7),
                (-3, -1.1, 0.5, -1.7, 2.4, -1.0),
                (2.9, -2.6, 4.4, -3.0, 5.1, -2.1),
                (5.4, -1.3, 4.6, -0.8, 4.1, -0.5),
                (3.4, 1.0, 0.8, 1.6, -1.6, 1.3),
                (-3.4, 1.3, -4.4, 1.1, -5.4, 0.7),
            ),
            degrade(-5, 0, 5, 0, "#4A3F55", "#7A6670", "#C99E86"),
        )
        ovale(4.4, -2.0, 0.85, 0.72, "#FFF1D2")
        ovale(4.62, -2.1, 0.17, 0.17, "#1A1520")
        remplir(
            trace((5.0, -2.3), (7.2, -1.2, 9.6, 0.2), (8.4, 0.7, 6.4, 0.2, 4.9, -1.3)),
            "#B9764A",
        )
        ligne(5.0, -2.1, 9.5, 0.2, "#FFDC9A", 0.24)
        aile = trace(
            (2.2, -0.8),
            (1.4, -3.6 * h, -2.6, -6.2 * h, -8.6, -7.0 * h),
            (-7.6, -6.0 * h),
            (-9.0, -5.8 * h),
            (-7.2, -4.9 * h),
            (-8.0, -4.5 * h),
            (-5.8, -3.7 * h),
            (-6.0, -3.0 * h),
            (-3.6, -2.0 * h, -3.4, 0.1),
        )
        remplir(aile, degrade(-8, 0, 2, 0, "#2B2438", "#5F4F60", "#A07F78"))
        for k in (0.35, 0.55, 0.75):
            courbe(
                1.4 - k * 3,
                -0.6,
                -1 - k * 4,
                -3 * h,
                -3.5 - k * 4.6,
                -(3.0 + k * 3.4) * h,
                rgba("#F6C9A0", 110),
                0.16,
            )
        trait(
            trace(
                (2.2, -0.9),
                (1.4, -3.7 * h, -2.6, -6.3 * h, -8.6, -7.1 * h),
                ferme=False,
            ),
            rgba("#FFE0B0", 210),
            0.24,
        )
        painter.restore()

    def drapeau():
        l, h = 19.5, 13.0
        painter.save()
        painter.translate(3, 3)
        fond = QPainterPath()
        fond.addRoundedRect(QRectF(0, 0, l, h), 1.3, 1.3)
        trait(fond, "#FFF1D6", 1.5)
        painter.setClipPath(fond, Qt.ClipOperation.IntersectClip)
        painter.fillRect(QRectF(0, 0, l, h), QColor("#C8102E"))
        remplir(trace((0, 0), (l, 0), (0, h)), "#009739")
        for couleur, epaisseur in (("#FFCD00", 5.46), ("#000000", 3.9)):
            painter.strokePath(
                trace((-l * 0.2, h * 1.2), (l * 1.2, -h * 0.2), ferme=False),
                QPen(QColor(couleur), epaisseur),
            )
        for cx, cy in ((l * 0.313, h * 0.703), (l * 0.697, h * 0.319)):
            etoile = []
            for i in range(10):
                a = math.radians(-90 - 33.7 + i * 36)
                r = 1.82 if i % 2 == 0 else 0.7
                etoile.append((cx + r * math.cos(a), cy + r * math.sin(a)))
            remplir(trace(*etoile), "#FFFFFF")
        painter.restore()

    # 1.12 -- Composition ------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        mer()
        nevis()
        voilier(57, 51.5, 0.62)
        voilier(76, 52.5, 0.8)
        voilier(50, 49.6, 0.36)
        brimstone()
        moulin()
        ravine()
        viaduc()
        train()
        sous_bois()
        cannes()
        for x, y, e, h in (
            (42, 15.5, 0.62, 1.0),
            (31.5, 19.4, 0.4, -0.55),
            (54, 19, 0.32, 0.9),
        ):
            pelican(x, y, e, h)
        branche(
            [(103, 90.5), (94, 88.6), (82, 88.8), (72, 87.4), (65, 84.4)],
            (2.6, 1.9, 1.5, 1.0, 0.3),
            4,
        )
        singe()
        ramure()

        # Bords légèrement assombris.
        bords = QRadialGradient(QPointF(52, 46), 78)
        bords.setColorAt(0.6, rgba("#000000", 0))
        bords.setColorAt(1.0, rgba("#041228", 105))
        painter.fillRect(QRectF(0, 0, 100, 100), QBrush(bords))
        drapeau()
    finally:
        painter.restore()
