################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.098 – Guinée                                                             #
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


def draw_guinea_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    Les chimpanzés de Bossou cassent des noix de palme avec un marteau et une enclume
    de pierre : celui-ci frappe en cadence avec le balafon à vingt lames du Sosso-Bala,
    sous les yeux d'un petit apprenti. Dans la brume du Fouta-Djalon, une grande chute,
    des cases peules et la Dame de Mali, falaise au profil de femme ; frise de léppi.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (56.0, 17.0)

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

    def zigzag(x0, y0, x1, y1, n, ecart, alea):
        """Ligne brisée irrégulière d'un point à un autre."""
        d = math.hypot(x1 - x0, y1 - y0) or 1
        nx, ny = -(y1 - y0) / d, (x1 - x0) / d
        pts = [(x0, y0)]
        for i in range(1, n):
            t, k = i / n + alea.uniform(-0.3, 0.3) / n, alea.uniform(-ecart, ecart)
            pts.append((x0 + (x1 - x0) * t + nx * k, y0 + (y1 - y0) * t + ny * k))
        return pts + [(x1, y1)]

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

    def brume(y, h, couleur, alpha):
        """Voile horizontal, plus dense en bas."""
        painter.fillRect(
            QRectF(-1, y, 102, h),
            degrade(0, y, 0, y + h, rgba(couleur, 0), rgba(couleur, alpha)),
        )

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

    def passant(x, y, e, haut, bas, peau="#8A5A3E", coiffe=None, robe=False):
        """Petit personnage debout, vu de loin."""
        ovale(x + 0.5 * e, y, 1.0 * e, 0.22 * e, rgba("#1A1230", 90))
        if robe:
            remplir(
                trace(
                    (x - 0.5 * e, y - 2.3 * e),
                    (x + 0.5 * e, y - 2.3 * e),
                    (x + 0.85 * e, y),
                    (x - 0.85 * e, y),
                ),
                bas,
            )
        else:
            for s in (-1, 1):
                ligne(
                    x + s * 0.2 * e,
                    y - 1.6 * e,
                    x + s * 0.34 * e,
                    y - 0.15 * e,
                    bas,
                    0.42 * e,
                )
        remplir(
            trace(
                (x - 0.62 * e, y - 3.0 * e),
                (x, y - 3.5 * e, x + 0.62 * e, y - 3.0 * e),
                (x + 0.5 * e, y - 1.5 * e),
                (x - 0.5 * e, y - 1.5 * e),
            ),
            haut,
        )
        for s in (-1, 1):
            courbe(
                x + s * 0.55 * e,
                y - 2.95 * e,
                x + s * 0.95 * e,
                y - 2.3 * e,
                x + s * 0.62 * e,
                y - 1.7 * e,
                haut,
                0.28 * e,
            )
        ovale(x, y - 3.75 * e, 0.42 * e, 0.48 * e, peau)
        if coiffe:
            remplir(
                trace(
                    (x - 0.48 * e, y - 3.75 * e),
                    (
                        x - 0.5 * e,
                        y - 4.45 * e,
                        x + 0.5 * e,
                        y - 4.45 * e,
                        x + 0.48 * e,
                        y - 3.75 * e,
                    ),
                    (x, y - 4.0 * e, x - 0.48 * e, y - 3.75 * e),
                ),
                coiffe,
            )

    def rocher(x, y, rx, ry, clair, moyen, sombre, alea):
        """Bloc de pierre : arêtes irrégulières, facettes, fissures et grain."""
        n = 11
        pts = []
        for i in range(n):
            a = i * 2 * math.pi / n + alea.uniform(-0.16, 0.16)
            k = alea.uniform(0.86, 1.08)
            pts.append(
                (
                    x + rx * k * math.cos(a),
                    y
                    + ry * k * (math.sin(a) if math.sin(a) < 0 else 0.8 * math.sin(a)),
                )
            )
        bloc = trace(*pts)
        ux = vers_soleil(x, y)[0]
        remplir(
            bloc,
            degrade(
                x + ux * rx,
                y - ry,
                x - ux * rx * 0.6,
                y + ry * 0.8,
                moyen,
                mix(moyen, sombre, 0.55),
                sombre,
            ),
        )
        with decoupe(bloc):
            cx, cy = x + rx * 0.12 * ux, y - ry * 0.12
            for i in range(n):
                (xa, ya), (xb, yb) = pts[i], pts[(i + 1) % n]
                v = ((xa + xb) / 2 - x) / rx * ux - ((ya + yb) / 2 - y) / ry * 0.9
                if v > 0.35:
                    remplir(
                        trace(
                            (xa, ya),
                            (xb, yb),
                            (cx + (xb - cx) * 0.42, cy + (yb - cy) * 0.42),
                            (cx + (xa - cx) * 0.5, cy + (ya - cy) * 0.5),
                        ),
                        rgba(
                            clair, 130 + 90 * min(1, v - 0.35) + alea.uniform(-25, 25)
                        ),
                    )
                elif v < -0.4:
                    remplir(trace((xa, ya), (xb, yb), (cx, cy)), rgba(sombre, 80))
            for _ in range(nombre(rx * ry * 1.6)):
                ovale(
                    x + alea.uniform(-rx, rx),
                    y + alea.uniform(-ry, ry),
                    alea.uniform(0.06, 0.2),
                    alea.uniform(0.05, 0.13),
                    rgba(alea.choice((clair, sombre)), 120),
                )
            for _ in range(2):
                i = alea.randrange(n)
                trait(
                    trace(
                        *zigzag(
                            *pts[i],
                            x + alea.uniform(-0.4, 0.4) * rx,
                            y + alea.uniform(-0.2, 0.5) * ry,
                            5,
                            0.08 * rx,
                            alea
                        ),
                        ferme=False
                    ),
                    rgba(sombre, 190),
                    0.12,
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

    # 1.2 -- Matin de brume ----------------------------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 62),
            degrade(0, 0, 0, 58, "#6ECAC2", "#A8E6C8", "#E2F6CE", "#FFF8D6"),
        )
        x, y = SOLEIL
        rayons(x, y, 22, 92, "#FFFFFF", 84)
        halo(x, y, 24, 24, "#FFFFE2", 240)
        ovale(x, y, 6.4, 6.4, "#FFFDE2")
        volee([(36, 24, 0.9), (40, 21.4, 1.0), (43.4, 25, 0.7)], "#2E7E72")

    def plateaux():
        """Tables de grès du Fouta-Djalon, noyées de brume."""
        for points, c1, c2, yb in (
            (
                (
                    (-1, 60),
                    (-1, 37),
                    (6, 35.6),
                    (20, 36.4),
                    (24, 41),
                    (31, 42.6),
                    (34, 37.8),
                    (46, 37.0),
                    (49, 40),
                    (62, 41.6),
                    (70, 36),
                    (102, 36),
                    (102, 60),
                ),
                "#8ED2BE",
                "#C2EACE",
                38,
            ),
            (
                (
                    (-1, 62),
                    (-1, 45),
                    (10, 43.6),
                    (15, 47),
                    (27, 48.4),
                    (31, 41.4),
                    (39, 39.6),
                    (61, 39.8),
                    (66, 43.6),
                    (71, 50),
                    (84, 52),
                    (102, 50),
                    (102, 64),
                ),
                "#3E9E86",
                "#8ED2AE",
                47,
            ),
        ):
            contour = trace(*points)
            remplir(contour, degrade(0, 34, 0, 62, c1, c2))
            with decoupe(contour):
                alea = random.Random(int(yb))
                for _ in range(nombre(60)):
                    x = alea.uniform(0, 100)
                    y = alea.uniform(38, 54)
                    ligne(
                        x,
                        y,
                        x + alea.uniform(-0.4, 0.4),
                        y + alea.uniform(2, 6),
                        rgba("#1E7066", 70),
                        alea.uniform(0.2, 0.7),
                    )
            brume(yb, 14, "#F2FFE8", 190)

    def chute():
        """Grande chute en deux sauts."""
        alea = random.Random(80)
        paroi = trace(
            (33, 66),
            (34.6, 52, 35.0, 44),
            (38, 40.6, 45, 40.8),
            (54, 40.4, 60.6, 41.4),
            (63.6, 46, 64.4, 54),
            (67, 61, 70, 66),
        )
        remplir(
            paroi, degrade(34, 0, 68, 0, "#2E7E66", "#5E7A62", "#3E6656", "#1E564E")
        )
        with decoupe(paroi):
            for _ in range(nombre(70)):
                x, y = alea.uniform(34, 68), alea.uniform(41, 64)
                courbe(
                    x,
                    y,
                    x + 0.4,
                    y + 2,
                    x - 0.1,
                    y + 4,
                    rgba(alea.choice(("#1E4E46", "#A2C28E", "#8E8E6E")), 150),
                    0.3,
                )
            for x1, x2, y1, y2 in (
                (41.0, 45.4, 40.2, 52.6),
                (47.6, 55.6, 40.2, 53.4),
                (43.6, 58.6, 54.4, 65),
            ):
                nappe = trace((x1, y1), (x2, y1), (x2 + 1.0, y2), (x1 - 1.0, y2))
                remplir(nappe, degrade(0, y1, 0, y2, "#FFFFFF", "#D6F2F2", "#FFFFFF"))
                for _ in range(nombre(7 * (x2 - x1))):
                    x, y = alea.uniform(x1, x2), alea.uniform(y1, y2 - 3)
                    ligne(
                        x,
                        y,
                        x + alea.uniform(-0.2, 0.2),
                        y + alea.uniform(2, 5),
                        rgba(alea.choice(("#7EC2CE", "#FFFFFF")), 170),
                        0.3,
                    )
                for _ in range(nombre(12)):
                    halo(alea.uniform(x1, x2), y2, 2.2, 1.2, "#FFFFFF", 190)
        for x, y, r in (
            (36.6, 41.0, 2.2),
            (39.4, 39.6, 1.9),
            (46.6, 39.6, 1.5),
            (58.4, 39.8, 2.0),
            (61.6, 41.6, 2.4),
            (64.0, 46.4, 2.0),
            (34.8, 46, 2.0),
        ):
            feuillu(x, y, r, 0.9 * r, "#1E6E56", "#3EA25E", "#A2D86E", alea, 0.8)
        halo(51, 64, 19, 5, "#FFFFFF", 235)

    def dame_de_mali():
        """Falaise au profil de femme, tournée vers la vallée."""
        alea = random.Random(1538)
        profil = trace(
            (101, 62),
            (101, 18.6),
            (98.0, 13.6, 92.4, 12.6),
            (85.6, 11.8, 82.0, 15.4),
            (79.8, 18.0, 79.4, 21.6),
            (78.9, 23.0, 78.1, 24.0),
            (76.0, 27.0, 73.6, 29.8),
            (73.8, 31.2, 76.4, 31.3),
            (76.0, 32.4, 74.6, 33.2),
            (74.8, 34.3, 76.1, 34.7),
            (74.7, 35.2, 75.0, 36.3),
            (76.4, 37.0, 76.0, 38.4),
            (75.8, 41.4, 79.2, 41.8),
            (83.4, 41.6, 84.6, 43.8),
            (85.0, 48.6, 81.0, 51.4),
            (75.0, 54.6, 70.0, 62),
        )
        remplir(
            profil, degrade(73, 0, 101, 0, "#F6D8A2", "#D29A6E", "#8E6258", "#5E4650")
        )
        with decoupe(profil):
            for _ in range(nombre(70)):  # strates et fissures
                x, y = alea.uniform(74, 101), alea.uniform(12, 60)
                l = alea.uniform(2, 7)
                courbe(
                    x,
                    y,
                    x + 0.5 * l,
                    y + alea.uniform(-0.3, 0.7),
                    x + l,
                    y + alea.uniform(-0.2, 0.5),
                    rgba(alea.choice(("#5E3E46", "#FFEEC2", "#7E524E")), 130),
                    alea.uniform(0.18, 0.44),
                )
            halo(84.4, 29.6, 5.0, 6.0, "#FFE8B8", 90)
            # Œil clos, narine et joue
            courbe(78.2, 25.6, 80.4, 27.2, 83.2, 25.8, "#4E303A", 0.8)
            courbe(78.0, 22.8, 80.6, 21.2, 84.2, 22.8, "#5E3E42", 0.7)
            courbe(75.6, 30.2, 76.6, 29.0, 77.6, 30.4, "#5E3E42", 0.5)
            courbe(76.0, 34.7, 78.0, 34.9, 79.4, 34.0, "#4E303A", 0.55)
            courbe(79.0, 41.6, 86, 41.4, 89.0, 34.0, rgba("#4E303A", 150), 0.9)
            # Chevelure de forêt
            chevelure = trace(
                (79.8, 18.6),
                (84.6, 19.8, 88.0, 22.8),
                (91.4, 27.0, 90.6, 34.0),
                (90.4, 42, 93.4, 50),
                (94, 58, 96, 64),
                (103, 64),
                (103, 10),
                (80, 10),
            )
            remplir(
                chevelure, degrade(80, 12, 101, 50, "#7EC25E", "#2E8E5A", "#1E6250")
            )
            with decoupe(chevelure):
                for _ in range(nombre(120) if detail else 50):
                    x, y = alea.uniform(80, 101), alea.uniform(11, 60)
                    r = alea.uniform(0.8, 1.9)
                    ovale(
                        x,
                        y,
                        r,
                        0.8 * r,
                        rgba(
                            alea.choice(("#A2DE6E", "#4EB25E", "#1E7056", "#2E9E5E")),
                            200,
                        ),
                    )
        for k in range(9):  # lisière bouclée
            x, y = (
                (80.6, 17.6),
                (82.0, 14.6),
                (85.0, 12.8),
                (88.6, 11.8),
                (92.4, 11.8),
                (96.0, 12.8),
                (99.2, 15.4),
                (84.2, 18.8),
                (87.4, 21.2),
            )[k]
            feuillu(x, y, 2.1, 1.8, "#1E7056", "#3EA25E", "#B2E67E", alea, 0.8)

    def cases_peules():
        alea = random.Random(61)
        pre = trace(
            (-1, 100),
            (-1, 58.4),
            (12, 56.6, 26, 59.6),
            (44, 64.4, 62, 63.6),
            (82, 60.4, 102, 59.0),
            (102, 100),
        )
        remplir(pre, degrade(0, 57, 0, 80, "#A2DC72", "#5EB85E", "#2E8E56"))
        with decoupe(pre):
            for _ in range(nombre(120)):
                x, y = alea.uniform(0, 100), alea.uniform(60, 78)
                ovale(
                    x,
                    y,
                    alea.uniform(1, 3.4),
                    0.36,
                    rgba(alea.choice(("#C2EC82", "#2E8E56", "#7ECC62")), 150),
                )
        for x, y, e in ((22.0, 60.4, 0.62), (9.0, 63.6, 1.0)):
            with repere(x, y, e):
                halo(0, 0.2, 9, 1.2, "#1E5E46", 190)
                remplir(
                    rect(-5.4, -5, 10.8, 5),
                    degrade(-5, 0, 5, 0, "#FFE2B2", "#E2A26E", "#8E5E4E"),
                )
                remplir(
                    trace((-1.3, 0), (-1.3, -4.6), (1.3, -4.6), (1.3, 0)), "#4E2E32"
                )
                for d in (-3.4, 3.4):
                    remplir(etoile(d, -2.0, 0.8, 0.5, 4), "#C2503E")
                toit = trace(
                    (-9.6, -2.6),
                    (-6.0, -10, -0.6, -17.6),
                    (0.6, -17.6),
                    (6.0, -10, 9.6, -2.6),
                    (0, -0.6, -9.6, -2.6),
                )
                remplir(toit, degrade(-9, 0, 9, 0, "#F6D28E", "#C2905A", "#7E5A4A"))
                with decoupe(toit):
                    for j in range(5):  # étages de chaume
                        y1 = -14.6 + 3.0 * j
                        courbe(
                            -10,
                            y1 + 1.0,
                            0,
                            y1 + 3.0,
                            10,
                            y1 + 1.0,
                            rgba("#5E3E3E", 190),
                            0.5,
                        )
                    for _ in range(nombre(70)):
                        px, py = alea.uniform(-9, 9), alea.uniform(-16, -3)
                        ligne(
                            px,
                            py,
                            px * 1.12,
                            py + 2.2,
                            rgba(alea.choice(("#FFF2C2", "#7E5A42")), 150),
                            0.2,
                        )
                ovale(0, -17.6, 1.0, 0.8, "#7E5A42")
        passant(16.6, 65.6, 1.7, "#F2F2FF", "#2E4E9E", "#6E4236", "#FFFFFF")

    # 1.3 -- Palmier à huile et sous-bois --------------------------------------

    def palmier_a_huile():
        palmier(
            68.6,
            66.0,
            67.0,
            43.6,
            1.36,
            14,
            ("#1E6250", "#2E8E56", "#6EBE56"),
            ("#4E3A36", "#A27E5E"),
            "#C2E672",
            "#C2402E",
        )

    def clairiere():
        alea = random.Random(33)
        sol = trace(
            (-1, 100),
            (-1, 77.4),
            (20, 73.6, 44, 76.0),
            (72, 78.4, 102, 74.6),
            (102, 100),
        )
        remplir(sol, degrade(0, 74, 0, 94, "#4E9E56", "#2E7A4E", "#1E5A46"))
        with decoupe(sol):
            halo(38, 88, 26, 7, "#D2B27E", 200)
            halo(80, 88, 24, 6, "#D2B27E", 170)
            for _ in range(nombre(80)):
                x, y = alea.uniform(0, 100), alea.uniform(76, 93)
                ovale(
                    x,
                    y,
                    alea.uniform(0.4, 1.6),
                    0.26,
                    rgba(
                        alea.choice(("#8ECE62", "#1E5A46", "#F2DCA2", "#8E623E")), 160
                    ),
                )
        for x, y, a, l in (
            (-1, 80, -62, 13),
            (-1, 82, -34, 12),
            (0, 79, -84, 12),
            (101, 80, -120, 13),
            (101, 82, -148, 12),
            (100, 78, -98, 11),
        ):
            fronde(x, y, a, l, "#2E8E52", "#A2DC6E")

    # 1.4 -- Chimpanzés casseurs de noix ---------------------------------------

    def membre(points, largeurs, couleur):
        m = ruban(lisser(points, 9), largeurs)
        m.addEllipse(QPointF(*points[0]), largeurs[0], largeurs[0])
        m.setFillRule(Qt.FillRule.WindingFill)
        remplir(m, couleur)

    def tete_chimpanze(x, y, e, angle, regard=(0.2, 0.3), ravi=False):
        peau, creux = "#D2A486", "#9E6E5E"
        with repere(x, y, e, angle):
            for s in (-1, 1):
                ovale(8.4 * s, 0.4, 3.1, 3.7, "#E2B294" if s < 0 else "#B2826E")
                ovale(8.7 * s, 0.6, 1.8, 2.4, creux)
            remplir(
                trace(
                    (-8.0, 0.6),
                    (-9.0, -8.8, 0, -9.0),
                    (9.0, -8.8, 8.0, 0.6),
                    (7.6, 6.0, 4.6, 7.6),
                    (0, 9.4, -4.6, 7.6),
                    (-7.6, 6.0, -8.0, 0.6),
                ),
                degrade(-8, -6, 8, 6, "#6E6476", "#3A3242", "#1E1826"),
            )
            masque = trace(
                (0, -4.4),
                (2.6, -6.6, 5.4, -4.4),
                (7.2, -2.0, 5.4, 0.8),
                (7.4, 3.4, 5.8, 5.8),
                (3.8, 8.8, 0, 8.8),
                (-3.8, 8.8, -5.8, 5.8),
                (-7.4, 3.4, -5.4, 0.8),
                (-7.2, -2.0, -5.4, -4.4),
                (-2.6, -6.6, 0, -4.4),
            )
            remplir(masque, degrade(-6, 0, 6, 0, "#F2CAA8", peau, "#A8786A"))
            halo(-0.6, 4.6, 5.0, 3.6, "#FFE8CE", 190)
            for s in (-1, 1):  # orbites, yeux, arcades
                ovale(2.9 * s, -1.7, 2.1, 1.9, rgba("#7E5250", 170))
                ovale(2.9 * s, -1.6, 1.5, 1.45 if ravi else 1.25, "#FFFBF2")
                ovale(2.9 * s + regard[0], -1.6 + regard[1], 0.98, 1.05, "#7E421E")
                ovale(2.9 * s + regard[0], -1.6 + regard[1], 0.56, 0.62, "#140C12")
                ovale(2.9 * s + regard[0] - 0.36, -2.0 + regard[1], 0.3, 0.3, "#FFFFFF")
                if ravi:
                    courbe(1.3 * s, -4.3, 3.1 * s, -5.6, 4.9 * s, -4.1, "#5E3A3E", 0.6)
                else:
                    courbe(1.0 * s, -3.5, 3.2 * s, -4.9, 5.4 * s, -2.7, "#5E3A3E", 0.7)
            for s in (-1, 1):
                courbe(0.4 * s, 1.7, 1.2 * s, 1.2, 1.3 * s, 2.1, "#5E3438", 0.44)
            if ravi:
                remplir(
                    trace(
                        (-3.4, 3.7),
                        (0, 4.7, 3.4, 3.7),
                        (2.8, 7.3, 0, 7.3),
                        (-2.8, 7.3, -3.4, 3.7),
                    ),
                    "#7E2232",
                )
                remplir(
                    trace((-1.6, 6.6), (0, 5.2, 1.6, 6.6), (0, 7.6, -1.6, 6.6)),
                    "#F27E7E",
                )
            else:
                trait(
                    trace(
                        (-4.4, 4.0),
                        (-2.4, 6.2, 0, 6.2),
                        (2.6, 6.2, 4.6, 3.8),
                        ferme=False,
                    ),
                    "#6E3238",
                    0.6,
                )
                for s in (-1, 1):
                    courbe(4.3 * s, 3.4, 4.9 * s, 3.8, 4.7 * s, 4.6, "#6E3238", 0.4)

    def main(x, y, e, angle, doigts=4):
        """Main sombre aux doigts repliés."""
        with repere(x, y, e, angle):
            ovale(0, 0, 2.2, 1.9, "#6E524E")
            for k in range(doigts):
                ligne(-1.4 + 0.95 * k, -0.6, -1.5 + 1.0 * k, 1.9, "#8E6A60", 0.95)

    def pied(x, y, e, sens):
        with repere(x, y, e, 0, sens):
            remplir(
                trace(
                    (-3.0, 0.4),
                    (-3.4, -2.4, -0.4, -2.8),
                    (3.0, -2.6, 5.0, -0.6),
                    (4.8, 0.7, 2.4, 0.7),
                ),
                degrade(0, -3, 0, 1, "#9E7A6E", "#5E423E"),
            )
            for k in range(4):
                ovale(2.6 + 0.9 * k, 0.2 - 0.14 * k, 0.72, 0.6, "#A8867A")
            ligne(-0.6, -0.4, 1.4, 1.0, "#A8867A", 1.0)

    def enclume(x, y, e):
        alea = random.Random(5)
        with repere(x, y, e):
            halo(0, 0.6, 9, 1.4, "#1E3E36", 210)
            rocher(0, -1.8, 7.2, 3.3, "#E2DCCE", "#A8A29E", "#5E5E6A", alea)
            ovale(0, -4.2, 2.2, 0.7, "#6E6A72")

    def noix(x, y, r, couleur="#C2402E"):
        ovale(
            x,
            y,
            r,
            1.15 * r,
            degrade(
                x - r,
                y - r,
                x + r,
                y + r,
                mix(couleur, "#FFC27E", 0.5),
                couleur,
                "#5E1E22",
            ),
        )
        ovale(x, y - r, 0.5 * r, 0.3 * r, "#4E2A1E")

    def chimpanze(x, y, e):
        """Assis, marteau levé, l'autre main tenant la noix sur l'enclume."""
        poil = ("#6E6476", "#3A3242", "#1E1826")
        with repere(x, y, e):
            halo(1, 0.6, 18, 2.0, "#1E3E36", 230)
            corps = trace(
                (-11.6, -0.6),
                (-14.4, -8, -12.6, -18),
                (-11.0, -28.6, 0.4, -29.6),
                (10.6, -29.0, 12.0, -18),
                (13.8, -8, 11.4, -0.6),
                (0, 1.8, -11.6, -0.6),
            )
            remplir(corps, degrade(-13, -20, 13, -8, *poil))
            with decoupe(corps):
                halo(0, -12, 7.0, 9.0, "#8E7E86", 90)
            pelage(
                [(-11.4, -22), (-12.4, -13), (-10.4, -5)],
                1.6,
                2.4,
                -0.25,
                1.0,
                ("#8E8296", "#2E2636"),
                0.26,
                3,
                90,
            )
            # Jambes repliées de part et d'autre de l'enclume
            for s, c in (
                (-1, degrade(-18, -14, -6, 0, *poil)),
                (1, degrade(6, -14, 18, 0, "#4E4656", "#2A2432", "#1A1420")),
            ):
                membre(
                    [
                        (7.4 * s, -6.4),
                        (14.6 * s, -13.6),
                        (14.4 * s, -7.0),
                        (11.2 * s, -1.6),
                    ],
                    (4.4, 4.0, 3.0, 1.9),
                    c,
                )
                pied(11.0 * s, -0.4, 1.1, s)

    def bras_chimpanze(x, y, e):
        poil = ("#6E6476", "#3A3242", "#1E1826")
        with repere(x, y, e):
            membre(
                [(-9.4, -23.4), (-15.4, -14.6), (-9.4, -7.6), (-2.6, -5.6)],
                (3.8, 3.1, 2.4, 1.6),
                degrade(-16, -20, -4, -8, *poil),
            )
            noix(1.2, -4.0, 1.4)
            main(-1.6, -4.6, 0.95, -62)
            membre(
                [(9.4, -23.4), (17.4, -21.0), (19.6, -28.4), (17.6, -35.0)],
                (3.8, 3.1, 2.4, 1.7),
                degrade(8, -30, 20, -18, "#5E5468", "#322A3A", "#1E1826"),
            )
            with repere(16.6, -39.0, 1, -18):  # marteau de pierre
                rocher(
                    0, 0, 4.4, 3.3, "#F2ECDC", "#B2AAA6", "#6E6A76", random.Random(12)
                )
            main(17.2, -36.8, 1.05, 172)
            for a, l in ((-6, 5.0), (4, 6.4), (14, 5.0)):  # trajectoire du coup
                t = math.radians(118 + a)
                ligne(
                    13.4 + 0.18 * a,
                    -33.0,
                    13.4 + 0.18 * a + l * math.cos(t),
                    -33.0 + l * math.sin(t),
                    rgba("#FFFFFF", 210),
                    0.42,
                )

    def petit(x, y, e):
        """Apprenti émerveillé, une noix entre les mains."""
        poil = ("#7E7486", "#4A4052", "#2A2232")
        with repere(x, y, e):
            halo(0, 0.6, 14, 1.8, "#1E3E36", 220)
            remplir(
                trace(
                    (-9.4, -0.6),
                    (-11.4, -8, -9.2, -15),
                    (-6.4, -21.6, 0, -21.6),
                    (6.4, -21.6, 9.2, -15),
                    (11.4, -8, 9.4, -0.6),
                    (0, 1.4, -9.4, -0.6),
                ),
                degrade(-10, -14, 10, -6, *poil),
            )
            for s in (-1, 1):
                membre(
                    [(6.0 * s, -5.0), (12.0 * s, -10.4), (10.4 * s, -1.6)],
                    (3.6, 3.2, 1.8),
                    degrade(-12, 0, 12, 0, *poil),
                )
                pied(10.0 * s, -0.4, 1.0, s)
            for s in (-1, 1):
                membre(
                    [(7.2 * s, -17.0), (10.4 * s, -10.8), (2.6 * s, -8.8)],
                    (2.9, 2.4, 1.6),
                    degrade(-10, 0, 10, 0, *poil),
                )
            noix(0, -9.4, 2.3)
            for s in (-1, 1):
                main(2.4 * s, -8.6, 0.9, 70 * s, 3)
        tete_chimpanze(x + 0.6 * e, y - 27.4 * e, 1.02 * e, 10, (0.62, -0.1), True)

    # 1.5 -- Griot au balafon --------------------------------------------------

    def griot(x, y, e):
        peau, ombre, clair = "#8E5640", "#5E342E", "#B87A56"
        bleu, nuit = "#3E62C2", "#1E2A72"
        with repere(x, y, e):
            halo(0, 0.6, 24, 2.2, "#1E3E36", 230)
            buste = trace(
                (-10.4, -9),
                (-11.0, -19, -8.4, -26.6),
                (0, -30.6, 8.4, -26.6),
                (11.0, -19, 10.4, -9),
            )
            remplir(buste, degrade(-10, 0, 10, 0, "#6E92E2", bleu, nuit))
            with decoupe(buste):
                for k in range(12):
                    ligne(
                        -10 + 1.8 * k,
                        -31,
                        -10.6 + 1.9 * k,
                        -8,
                        rgba("#E2ECFF", 150),
                        0.22,
                    )
                remplir(
                    trace(
                        (-3.4, -31), (3.4, -31), (2.4, -20.4), (0, -18.8), (-2.4, -20.4)
                    ),
                    "#F2F6FF",
                )
                for j in range(4):
                    remplir(etoile(0, -27.6 + 2.2 * j, 0.9, 0.45, 4), bleu)
            # Tête et bonnet
            remplir(
                trace((-2.0, -33), (2.0, -33), (2.6, -28.4), (0, -26.8), (-2.6, -28.4)),
                ombre,
            )
            visage = trace(
                (-4.3, -37.6),
                (-4.4, -42.4, 0, -42.4),
                (4.4, -42.4, 4.3, -37.6),
                (4.0, -33.0, 0, -31.4),
                (-4.0, -33.0, -4.3, -37.6),
            )
            for s in (-1, 1):
                ovale(4.4 * s, -37.0, 0.9, 1.3, peau)
            remplir(visage, degrade(-4, 0, 4, 0, clair, peau, ombre))
            for s in (-1, 1):
                courbe(1.0 * s, -37.4, 2.0 * s, -38.4, 3.1 * s, -37.4, "#1E0E12", 0.5)
                courbe(0.9 * s, -39.3, 2.0 * s, -40.0, 3.2 * s, -39.2, "#1E0E12", 0.42)
            courbe(-0.8, -35.8, 0, -35.3, 0.8, -35.8, ombre, 0.4)
            remplir(
                trace((-2.2, -34.6), (0, -33.9, 2.2, -34.6), (0, -31.6, -2.2, -34.6)),
                "#FFFFFF",
            )
            bonnet = trace(
                (-4.7, -39.8),
                (-4.8, -45.4, -1.2, -47.4),
                (2.4, -48.4, 4.0, -45.0),
                (4.9, -42.6, 4.7, -39.8),
                (0, -41.6, -4.7, -39.8),
            )
            remplir(bonnet, degrade(-5, 0, 5, 0, "#FFFFFF", "#F2F2FF", "#A8B2DE"))
            with decoupe(bonnet):
                for j in range(3):
                    for k in range(7):
                        remplir(
                            etoile(
                                -4.6 + 1.5 * k + 0.75 * (j % 2),
                                -41.6 - 1.9 * j,
                                0.62,
                                0.45,
                                4,
                            ),
                            bleu if j % 2 else "#E2B23E",
                        )
            # Balafon : calebasses, cadre et vingt lames
            for k in range(10):
                t = k / 9
                r = 2.7 - 1.2 * t
                ovale(
                    -17.4 + 34.6 * t,
                    -4.6 + 0.3 * t,
                    r,
                    1.15 * r,
                    degrade(0, -8, 0, -1, "#F2B25E", "#C2763A", "#6E3A2A"),
                )
                ovale(
                    -17.4 + 34.6 * t - 0.3 * r,
                    -5.4,
                    0.3 * r,
                    0.4 * r,
                    rgba("#FFF2C2", 170),
                )
            for xa, xb in ((-21.4, -19.8), (21.4, 19.8)):
                ligne(xa, 0.4, xb, -12.6, "#6E3E2A", 1.1)
            ligne(-21.6, -0.6, 21.6, -0.6, "#6E3E2A", 0.9)
            ligne(-21.0, -8.2, 21.0, -8.2, "#8E5232", 0.9)
            for k in range(20):
                t = k / 19
                px, h = -19.6 + 39.2 * t, 7.4 - 2.8 * t
                remplir(
                    trace(
                        (px - 0.84, -8.2),
                        (px + 0.84, -8.2),
                        (0.94 * px + 0.76, -8.2 - h),
                        (0.94 * px - 0.76, -8.2 - h),
                    ),
                    degrade(
                        0, -8.2 - h, 0, -8, ("#D2905A", "#C27E4E")[k % 2], "#8E4E32"
                    ),
                )
                ligne(0.97 * px - 0.7, -9.4, 0.97 * px + 0.7, -9.4, "#FFE8B2", 0.28)
                ligne(
                    0.955 * px - 0.66,
                    -7.2 - h,
                    0.955 * px + 0.66,
                    -7.2 - h,
                    "#FFE8B2",
                    0.28,
                )
            # Bras et maillets
            for s, coude, poing, bout in (
                (-1, (-15.0, -19.6), (-9.6, -17.4), (-6.0, -12.6)),
                (1, (15.2, -18.6), (16.4, -27.0), (11.0, -31.6)),
            ):
                membre(
                    [(8.0 * s, -25.0), coude, poing],
                    (2.9, 2.4, 1.3),
                    degrade(-15, 0, 15, 0, clair, peau, ombre),
                )
                manche = ruban(
                    [
                        (7.4 * s, -25.4),
                        (
                            0.5 * (8 * s + coude[0]) + 0.6 * s,
                            0.5 * (-25 + coude[1]) + 0.2,
                        ),
                    ],
                    (3.4, 4.2),
                )
                manche.addEllipse(QPointF(7.4 * s, -25.0), 3.3, 3.3)
                manche.setFillRule(Qt.FillRule.WindingFill)
                remplir(manche, degrade(-14, 0, 14, 0, "#6E92E2", bleu, nuit))
                ligne(*poing, *bout, "#5E3424", 0.6)
                ovale(*bout, 1.35, 1.2, "#E2402E")
                ovale(*poing, 1.55, 1.4, clair if s < 0 else peau)
            for a in (-150, -118, -62, -30):  # la lame vibre
                t = math.radians(a)
                ligne(
                    -6.0 + 2.2 * math.cos(t),
                    -12.6 + 2.2 * math.sin(t),
                    -6.0 + 3.8 * math.cos(t),
                    -12.6 + 3.8 * math.sin(t),
                    "#FFFBD2",
                    0.4,
                )

    def noix_eparses():
        for x, y, r in (
            (50.6, 91.2, 1.3),
            (53.4, 90.0, 1.2),
            (20.6, 91.0, 1.2),
            (47.4, 90.0, 1.1),
        ):
            noix(x, y, r)
        for x, y, a in (
            (24.0, 91.6, 20),
            (44.6, 91.8, -30),
            (56.2, 91.6, 60),
        ):  # coques brisées
            with repere(x, y, 1, a):
                remplir(
                    trace(
                        (-1.5, 0),
                        (-1.2, 1.6, 0, 1.6),
                        (1.2, 1.6, 1.5, 0),
                        (0.6, 0.5),
                        (-0.4, -0.2),
                    ),
                    "#7E3A2A",
                )
                ovale(0, 0.4, 0.8, 0.5, "#FFF6DE")

    def frise():
        """Rayures claires et losanges du léppi indigo."""
        remplir(rect(-1, 93.2, 102, 8), degrade(0, 93, 0, 100, "#1E2E86", "#16205E"))
        for y in (93.9, 94.5, 98.9, 99.5):
            ligne(-1, y, 101, y, "#E2ECFF", 0.26)
        for k in range(13):
            x = 2.0 + 8.0 * k
            for q in (1.7, 0.8):
                trait(
                    trace(
                        (x - 1.25 * q, 96.7),
                        (x, 96.7 - q),
                        (x + 1.25 * q, 96.7),
                        (x, 96.7 + q),
                    ),
                    "#E2ECFF",
                    0.34,
                )
            for d in (-0.5, 0, 0.5):
                ligne(x + 4.0 + d, 95.4, x + 4.0 + d, 98.0, "#8EB2F2", 0.22)

    def drapeau():
        """Bandes rouge, jaune et verte."""
        l, h = 19.5, 13.0
        with cadre_drapeau(l, h):
            for k, c in enumerate(("#CE1126", "#FCD116", "#009460")):
                remplir(rect(k * l / 3, 0, l / 3 + 0.02, h), c)

    # 1.6 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        plateaux()
        chute()
        dame_de_mali()
        brume(46, 16, "#F2FFE8", 200)
        cases_peules()
        palmier_a_huile()
        clairiere()
        griot(78.4, 89.6, 0.94)
        chimpanze(35.0, 90.0, 0.98)
        enclume(36.6, 91.0, 0.9)
        tete_chimpanze(35.4, 54.6, 1.04, -5, (0.3, 0.45))
        bras_chimpanze(35.0, 90.0, 0.98)
        petit(9.8, 90.8, 0.62)
        noix_eparses()
        assombrir_bords("#0E3E3E", 90)
        frise()
        drapeau()
    finally:
        painter.restore()
