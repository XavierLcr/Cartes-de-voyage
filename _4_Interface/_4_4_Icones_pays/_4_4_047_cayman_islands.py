################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.047 – Îles Caïmans                                                       #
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


def draw_cayman_islands_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    À Grand Cayman, il existe un village nommé Hell, « l'Enfer », pour son champ de calcaire noir hérissé
    de pointes ; on vient y faire tamponner ses cartes postales au bureau de poste. Le facteur est donc
    tout trouvé, et l'iguane bleu, qui ne vit que sur cette île, lèche les timbres. Le paradis est juste
    à côté : la plage de Seven Mile. Frise de tortues vertes.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (74.0, 12.0)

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

    def union_jack(l, h, bleu="#012169", rouge="#C8102E"):
        """Drapeau britannique dans le rectangle (0, 0, l, h)."""

        def barre(x1, y1, x2, y2, couleur, epaisseur):
            painter.strokePath(
                trace((x1, y1), (x2, y2), ferme=False),
                QPen(
                    QColor(couleur),
                    epaisseur,
                    Qt.PenStyle.SolidLine,
                    Qt.PenCapStyle.FlatCap,
                ),
            )

        painter.save()
        painter.setClipRect(QRectF(0, 0, l, h), Qt.ClipOperation.IntersectClip)
        painter.fillRect(QRectF(0, 0, l, h), QColor(bleu))
        for y1, y2 in ((0, h), (h, 0)):
            barre(0, y1, l, y2, "#FFFFFF", h * 0.2)
        triangles = QPainterPath()
        for a, b in (
            ((0, 0), (0, h / 2)),
            ((l / 2, 0), (l, 0)),
            ((l, h), (l, h / 2)),
            ((l / 2, h), (0, h)),
        ):
            triangles.addPath(trace((l / 2, h / 2), a, b))
        with decoupe(triangles):
            for y1, y2 in ((0, h), (h, 0)):
                barre(0, y1, l, y2, rouge, h * 0.133)
        for couleur, e in (("#FFFFFF", h / 3), (rouge, h / 5)):
            barre(l / 2, 0, l / 2, h, couleur, e)
            barre(0, h / 2, l, h / 2, couleur, e)
        painter.restore()

    def assombrir_bords(couleur, alpha, x=52, y=46):
        bords = QRadialGradient(QPointF(x, y), 78)
        bords.setColorAt(0.6, rgba(couleur, 0))
        bords.setColorAt(1.0, rgba(couleur, alpha))
        painter.fillRect(QRectF(0, 0, 100, 100), QBrush(bords))

    # 1.2 -- Le paradis, au fond -----------------------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 60),
            degrade(0, 0, 0, 46, "#0E86D6", "#46BCEE", "#AEEAF2", "#FFFBE2"),
        )
        x, y = SOLEIL
        rayons(x, y, 26, 120, "#FFFFFF", 70)
        halo(x, y, 21, 19, "#FFF6A2", 245)
        ovale(x, y, 4.8, 4.8, "#FFFDE6")
        alea = random.Random(345)
        for cx, cy, l, h in ((57.0, 23.0, 8.0, 3.0), (93.0, 24.0, 8.0, 2.8)):
            nuage(cx, cy, l, h, "#FFFFFF", "#F2FBFF", "#96CEEA", alea, 24)

    def plage():
        """Seven Mile Beach, sable blanc et mer turquoise."""
        alea = random.Random(7)
        remplir(
            rect(-1, 36, 102, 16),
            degrade(0, 36, 0, 50, "#1E7ED2", "#1EB6DE", "#5EE2DE", "#B6F6E6"),
        )
        reflets(76, 36.6, 46, ("#FFFFFF", "#D2FAFF", "#FFFBD2"), alea, 40, 16)
        voilier(66.0, 38.4, 0.5)
        remplir(
            trace(
                (101, 45.4),
                (84, 45.2, 66, 48.6),
                (52, 51.4, 40, 51.0),
                (40, 60),
                (101, 60),
            ),
            "#E2FAEE",
        )
        remplir(
            trace(
                (101, 46.4),
                (84, 46.2, 66, 49.6),
                (52, 52.4, 40, 52.0),
                (40, 62),
                (101, 62),
            ),
            degrade(0, 46, 0, 58, "#FFFDF2", "#FFEEC6"),
        )
        # Parasol et transat
        remplir(
            trace((83.0, 51.6), (91.0, 49.4), (91.4, 50.2), (83.4, 52.4)), "#FF7E5E"
        )
        remplir(
            trace((90.6, 50.0), (93.4, 46.6), (94.0, 47.0), (91.4, 50.4)), "#FF7E5E"
        )
        ligne(83.6, 52.0, 83.4, 53.4, "#8E5A3E", 0.4)
        ligne(90.8, 50.2, 91.0, 52.0, "#8E5A3E", 0.4)
        ligne(87.4, 51.4, 85.0, 41.4, "#FFFFFF", 0.5)
        with repere(85.0, 41.2, 1, -13):
            for k in range(6):
                a, b = -7.2 + 2.4 * k, -4.8 + 2.4 * k
                remplir(
                    trace(
                        (0, -4.6),
                        (0.8 * a, -4.0, a, 0.4),
                        ((a + b) / 2, 1.2, b, 0.4),
                        (0.8 * b, -4.0, 0, -4.6),
                    ),
                    "#FFD23E" if k % 2 else "#FF4E6E",
                )
        palmier(
            98.0,
            58,
            93.0,
            23.6,
            0.95,
            5,
            ("#1E8E5E", "#3EB25E", "#8EDA62"),
            ("#8E623E", "#D2A26E"),
        )

    def rochers():
        """Le champ de l'Enfer : des aiguilles de calcaire noir."""
        alea = random.Random(666)
        for y, n, h, c1, c2, c3 in (
            (60, 30, 8.0, "#5E6276", "#3E4256", "#8E96AA"),
            (70, 24, 9.0, "#4A4E62", "#2A2C3E", "#7E869E"),
            (80, 20, 8.0, "#3A3C50", "#1E1E2E", "#6E7690"),
        ):
            remplir(rect(-1, y - 1.4, 102, 40), degrade(0, y, 0, y + 14, c1, c2))
            for k in range(n + 1):
                x = 100 * k / n + alea.uniform(-1.4, 1.4)
                aiguille(
                    x,
                    y + alea.uniform(-0.4, 3.0),
                    alea.uniform(2.2, 4.4),
                    h * alea.uniform(0.45, 1.0),
                    alea.uniform(-1.2, 1.2),
                    c1,
                    c2,
                    c3,
                )
        for _ in range(nombre(90)):
            x, y = alea.uniform(0, 100), alea.uniform(62, 92)
            ovale(
                x,
                y,
                alea.uniform(0.3, 1.1),
                alea.uniform(0.16, 0.4),
                rgba("#12121E", 150),
            )

    def aiguille(x, y, l, h, penche, moyen, sombre, clair):
        """Éperon à trois facettes."""
        haut = (x + penche, y - h)
        remplir(
            trace(
                (x - l, y),
                (x - 0.5 * l, y - 0.42 * h),
                (x - 0.3 * l + 0.4 * penche, y - 0.5 * h),
                haut,
                (x + 0.34 * l + 0.4 * penche, y - 0.56 * h),
                (x + 0.6 * l, y - 0.3 * h),
                (x + l, y),
                (x, y + 1.4),
            ),
            degrade(0, y - h, 0, y, moyen, sombre),
        )
        remplir(
            trace(
                haut,
                (x + 0.34 * l + 0.4 * penche, y - 0.56 * h),
                (x + 0.6 * l, y - 0.3 * h),
                (x + l, y),
                (x + 0.1 * l, y),
            ),
            rgba(clair, 150),
        )
        remplir(
            trace(
                (x - 0.5 * l, y - 0.42 * h),
                (x - 0.3 * l + 0.4 * penche, y - 0.5 * h),
                (x - 0.4 * l, y),
            ),
            rgba(clair, 90),
        )

    # 1.3 -- Le bureau de poste de l'Enfer -------------------------------------

    LETTRES = {
        "H": ((0, 0, 0, 2), (1, 0, 1, 2), (0, 1, 1, 1)),
        "E": ((0, 0, 0, 2), (0, 0, 1, 0), (0, 1, 0.8, 1), (0, 2, 1, 2)),
        "L": ((0, 0, 0, 2), (0, 2, 1, 2)),
        "P": ((0, 0, 0, 2), (0, 0, 1, 0), (1, 0, 1, 1), (0, 1, 1, 1)),
        "O": ((0, 0, 0, 2), (1, 0, 1, 2), (0, 0, 1, 0), (0, 2, 1, 2)),
        "S": ((0, 0, 1, 0), (0, 0, 0, 1), (0, 1, 1, 1), (1, 1, 1, 2), (0, 2, 1, 2)),
        "T": ((0, 0, 1, 0), (0.5, 0, 0.5, 2)),
        "F": ((0, 0, 0, 2), (0, 0, 1, 0), (0, 1, 0.8, 1)),
        "I": ((0.5, 0, 0.5, 2),),
        "C": ((0, 0, 0, 2), (0, 0, 1, 0), (0, 2, 1, 2)),
    }

    def enseigne(texte, x, y, corps, couleur, ep):
        """Lettres bâton, centrées en x."""
        pas = 1.62 * corps
        x0 = x - ((len(texte) - 1) * pas + corps) / 2
        for k, lettre in enumerate(texte):
            for x1, y1, x2, y2 in LETTRES[lettre]:
                ligne(
                    x0 + k * pas + x1 * corps,
                    y + y1 * corps,
                    x0 + k * pas + x2 * corps,
                    y + y2 * corps,
                    couleur,
                    ep,
                )

    def poste():
        """Petite case en bois rouge, toit de tôle et fronton."""
        remplir(
            rect(1.0, 40.0, 41.0, 31.0),
            degrade(1, 0, 42, 0, "#A8202E", "#E23E3E", "#C22E36"),
        )
        for k in range(12):
            ligne(1.0, 42.4 + 2.4 * k, 42.0, 42.4 + 2.4 * k, rgba("#7E1626", 120), 0.3)
        # Fenêtre du guichet
        remplir(rect(6.0, 45.0, 31.0, 22.0), "#FFF2D2")
        remplir(
            rect(7.6, 46.6, 27.8, 20.0), degrade(0, 46, 0, 66, "#3E1A2E", "#7E2E36")
        )
        for k in range(4):  # casiers
            for j in range(3):
                px, py = 24.2 + 2.8 * k, 48.0 + 3.6 * j
                remplir(rect(px, py, 2.3, 3.0), "#5E2632")
                remplir(
                    rect(px + 0.3, py + 1.0, 1.7, 1.8),
                    ("#FFFFFF", "#7ED2E2", "#FFE27E", "#FFAE9E")[(k + 2 * j) % 4],
                )
        # Toit
        remplir(
            trace((-3, 41.6), (3.0, 33.0), (40.0, 33.0), (46.0, 41.6)),
            degrade(0, 33, 0, 42, "#E6EEF2", "#96AABE"),
        )
        for k in range(13):
            ligne(3.0 + 3.08 * k, 33.2, -3 + 4.08 * k, 41.4, rgba("#5E7690", 130), 0.36)
        ligne(-3, 41.6, 46, 41.6, "#6E8298", 0.8)
        # Fronton
        for px in (9.0, 34.0):
            ligne(px, 24.0, px, 36.0, "#8E5A3E", 1.2)
        remplir(rect(4.6, 21.0, 33.8, 13.6), "#7E1626")
        remplir(rect(5.4, 21.8, 32.2, 12.0), "#FFFBEA")
        enseigne("HELL", 21.5, 23.2, 2.9, "#E22E36", 1.35)
        enseigne("POST", 13.0, 30.5, 1.2, "#1E3E7E", 0.55)
        enseigne("OFFICE", 26.8, 30.5, 1.2, "#1E3E7E", 0.55)
        for k in range(5):  # flammes au sommet
            flamme(9.5 + 6.0 * k, 21.2, 1.0 + 0.24 * (k % 2))

    def flamme(x, y, e):
        with repere(x, y, e):
            remplir(
                trace(
                    (-1.7, 0),
                    (-2.4, -2.4, -0.6, -3.6),
                    (-0.4, -4.6, 0.4, -5.6),
                    (0.4, -4.0, 1.4, -3.4),
                    (2.6, -1.8, 1.7, 0),
                ),
                degrade(0, -5.6, 0, 0, "#FFC23E", "#FF5E2E"),
            )
            remplir(
                trace((-0.9, 0), (-1.0, -1.6, 0.1, -2.6), (1.2, -1.4, 0.9, 0)),
                "#FFEE9E",
            )

    def comptoir():
        remplir(
            rect(3.0, 66.4, 37.0, 2.6), degrade(0, 66.4, 0, 69, "#F2C27E", "#B2744A")
        )
        remplir(
            rect(5.0, 69.0, 33.0, 15.0),
            degrade(5, 0, 38, 0, "#8E1A2A", "#C22E36", "#9E2230"),
        )
        for k in range(5):
            remplir(rect(6.6 + 6.3 * k, 70.6, 4.8, 11.8), rgba("#FFFFFF", 26))
        # Cartes postales : plages de rêve
        carte(8.6, 64.6, 1.0, -12)
        carte(31.4, 64.8, 0.9, 10)
        # Encreur
        remplir(rect(20.0, 65.2, 6.4, 1.5), "#2A2C3E")
        remplir(rect(20.6, 64.8, 5.2, 0.7), "#8E2E9E")

    def carte(x, y, e, angle):
        with repere(x, y, e, angle):
            remplir(rect(-3.8, -2.6, 7.6, 5.2), "#FFFFFF")
            remplir(rect(-3.3, -2.1, 6.6, 1.9), "#6ECEF2")
            remplir(rect(-3.3, -0.4, 6.6, 1.1), "#1EA6BE")
            remplir(rect(-3.3, 0.7, 6.6, 1.4), "#FFEEBE")
            ovale(1.8, -1.1, 0.6, 0.6, "#FFE27E")
            ligne(-1.8, 1.4, -1.4, -0.9, "#8E5A3E", 0.36)
            for a in (-160, -110, -60, -10):
                plume(-1.4, -0.9, a, 1.5, 0.34, "#2E9E5E")

    # 1.4 -- Le facteur et son assistant ---------------------------------------

    def membre(points, largeurs, couleur):
        """Bras ou jambe, articulation arrondie."""
        p = ruban(lisser(points, 8), largeurs)
        p.addEllipse(QPointF(*points[0]), largeurs[0], largeurs[0])
        p.setFillRule(Qt.FillRule.WindingFill)
        remplir(p, couleur)

    def facteur():
        """Diable au sourire commercial, chemisette bleue de postier ; origine au comptoir."""
        peau, ombre, clair = "#E2362E", "#9E1A2A", "#FF7E5E"
        # Queue en crochet
        trait(
            trace(
                (-6.0, -3.0),
                (-12.4, -2.0, -11.4, -9.6),
                (-10.8, -13.4, -13.0, -14.6),
                ferme=False,
            ),
            ombre,
            1.1,
        )
        remplir(
            trace((-12.6, -13.4), (-15.8, -13.8), (-13.8, -18.4), (-10.6, -15.2)), ombre
        )
        # Bras gauche, tampon levé
        membre([(-5.4, -10.4), (-10.0, -8.0), (-9.4, -3.6)], (2.2, 1.8, 1.3), ombre)
        # Chemisette
        remplir(
            trace(
                (-7.0, 1), (-7.4, -9.0, -4.4, -12.2), (4.4, -12.2), (7.4, -9.0, 7.0, 1)
            ),
            degrade(-7, 0, 7, 0, "#4E8ED2", "#A6D6F6", "#7EBAEA"),
        )
        ligne(0, -11.4, 0, 1, rgba("#2E5E9E", 150), 0.34)
        for py in (-8.4, -5.0, -1.6):
            ovale(0.8, py, 0.36, 0.36, "#FFFFFF")
        remplir(trace((-6.4, -11.0), (-4.6, -12.2), (6.6, 1), (4.2, 1)), "#8E5A36")

        # Tête
        remplir(ruban([(0, -11.0), (0, -14.4)], (2.0, 1.8)), ombre)
        for s in (-1, 1):
            remplir(
                trace(
                    (4.2 * s, -17.6),
                    (7.4 * s, -19.6, 8.2 * s, -21.4),
                    (8.2 * s, -17.0, 4.6 * s, -15.6),
                ),
                peau,
            )
        ovale(0, -17.8, 5.3, 5.7, degrade(-5, 0, 5, 0, ombre, peau, clair))
        remplir(
            trace(
                (-2.4, -13.4),
                (0, -14.2, 2.4, -13.4),
                (1.2, -11.4, 0.3, -9.0),
                (-1.2, -11.2, -2.4, -13.4),
            ),
            "#2A1420",
        )
        for s in (-1, 1):
            ovale(2.1 * s, -18.4, 1.35, 1.5, "#FFFFFF")
            ovale(2.1 * s + 0.6, -18.2, 0.75, 0.9, "#2A1420")
            ligne(0.7 * s, -20.2, 3.8 * s, -21.0, "#2A1420", 0.62)
            remplir(
                trace(
                    (0, -15.8),
                    (1.8 * s, -16.6, 3.2 * s, -17.0),
                    (2.4 * s, -15.2, 0, -15.0),
                ),
                "#2A1420",
            )
        ovale(0, -16.7, 0.9, 0.85, ombre)
        remplir(
            trace(
                (-2.2, -15.0),
                (0, -14.4, 2.2, -15.0),
                (1.4, -13.0, 0, -13.0),
                (-1.4, -13.0, -2.2, -15.0),
            ),
            "#FFFFFF",
        )
        # Casquette, percée pour les cornes
        remplir(
            trace(
                (-5.4, -21.0),
                (-6.2, -24.6),
                (0, -27.4, 6.2, -24.6),
                (5.4, -21.0),
                (0, -22.6, -5.4, -21.0),
            ),
            degrade(-6, 0, 6, 0, "#1E3E7E", "#4E7EC2"),
        )
        remplir(
            trace(
                (-5.6, -21.4),
                (0, -23.2, 5.6, -21.4),
                (5.4, -19.8),
                (0, -21.4, -5.4, -19.8),
            ),
            "#14264E",
        )
        ovale(0, -23.8, 1.4, 1.2, "#FFD23E")
        for s in (-1, 1):
            remplir(
                trace(
                    (3.0 * s, -25.0),
                    (3.4 * s, -29.0, 7.0 * s, -30.4),
                    (7.0 * s, -26.8, 5.6 * s, -24.0),
                ),
                degrade(0, -30, 0, -24, "#FFF6E2", "#E2A26E"),
            )

    def tampon(x, y):
        """Le cachet de la poste fait foi."""
        remplir(
            trace(
                (x - 1.0, y - 4.4),
                (x + 1.0, y - 4.4),
                (x + 0.6, y - 1.4),
                (x - 0.6, y - 1.4),
            ),
            "#8E5A36",
        )
        ovale(x, y - 4.6, 1.4, 1.1, "#C2824E")
        remplir(rect(x - 2.2, y - 1.6, 4.4, 1.7), "#5E3626")
        remplir(rect(x - 2.2, y - 0.2, 4.4, 0.5), "#8E2E9E")

    def timbre(x, y, e, angle):
        """Dentelé, une petite flamme dessus."""
        with repere(x, y, e, angle):
            remplir(rect(-2.6, -3.1, 5.2, 6.2), "#FFFFFF")
            for k in range(5):
                for s in (-1, 1):
                    ovale(-2.1 + 1.05 * k, 3.1 * s, 0.34, 0.34, "#FFFFFF")
                    ovale(2.6 * s, -2.5 + 1.25 * k, 0.34, 0.34, "#FFFFFF")
            remplir(rect(-2.0, -2.5, 4.0, 5.0), "#7E2A6E")
            flamme(0, 2.0, 0.76)

    def bras_au_timbre():
        peau, clair = "#E2362E", "#FF7E5E"
        membre(
            [(5.4, -10.2), (11.4, -8.0), (16.4, -11.4)],
            (2.4, 1.9, 1.3),
            degrade(4, 0, 17, 0, peau, clair),
        )
        remplir(
            trace((2.4, -12.2), (7.4, -13.0, 10.0, -8.6), (8.2, -5.4), (3.2, -7.0)),
            degrade(2, 0, 10, 0, "#8EC6F0", "#C2E2FA"),
        )
        ovale(17.2, -11.8, 1.7, 1.5, clair)
        ligne(17.6, -12.6, 19.2, -13.2, clair, 0.9)
        ligne(17.6, -11.2, 19.2, -11.6, clair, 0.9)

    def iguane():
        """Iguane bleu assis, la langue déroulée ; origine aux pattes avant."""
        bleu, clair, sombre, pale = "#3E8EC2", "#9EDAEA", "#1E4E8E", "#CEF2F2"
        ovale(12, 1.4, 25, 2.8, rgba("#0A0A16", 130))
        # Queue annelée
        axe = lisser(
            [
                (11.0, -7.0),
                (17.0, -3.0),
                (26.0, 0.4),
                (35.0, -1.6),
                (37.4, -10.0),
                (32.0, -14.0),
                (28.6, -10.4),
            ],
            12,
        )
        queue = ruban(axe, (6.4, 5.4, 4.2, 3.1, 2.2, 1.4, 0.4))
        remplir(queue, degrade(14, 0, 38, 0, bleu, bleu, "#2E6EA8"))
        with decoupe(queue):
            for k in range(17, len(axe) - 2, 5):
                (xa, ya), (xb, yb) = axe[k], axe[k + 1]
                t = math.atan2(yb - ya, xb - xa) + math.pi / 2
                ligne(
                    xa - 5 * math.cos(t),
                    ya - 5 * math.sin(t),
                    xa + 5 * math.cos(t),
                    ya + 5 * math.sin(t),
                    rgba(sombre, 170),
                    1.0,
                )
        # Crête
        dos = lisser(
            [(-2.6, -31.0), (2.6, -26.0), (7.0, -19.0), (13.6, -11.6), (20.6, -6.4)], 8
        )
        for k in range(1, len(dos) - 1, 2):
            (xa, ya), (xb, yb) = dos[k], dos[k + 1]
            t = math.degrees(math.atan2(yb - ya, xb - xa)) - 76
            plume(
                xa - 0.4,
                ya + 1.2,
                t,
                6.0 - 0.09 * k,
                0.95,
                "#FFB25E" if k % 4 == 1 else "#FF8E4E",
            )
        # Corps dressé
        corps = trace(
            *lisser(
                [
                    (-3.0, -27.0),
                    (2.4, -26.6),
                    (7.4, -18.4),
                    (15.0, -10.6),
                    (20.0, -3.6),
                    (13.6, 0.8),
                    (4.0, -0.6),
                    (-3.4, -9.0),
                    (-5.0, -19.0),
                    (-3.0, -27.0),
                ],
                8,
            )
        )
        remplir(corps, degrade(-5, -10, 12, -18, pale, clair, bleu))
        with decoupe(corps):
            alea = random.Random(5)
            for _ in range(nombre(150)):
                px, py = alea.uniform(-5, 20), alea.uniform(-27, 1)
                ovale(px, py, 0.55, 0.42, rgba(alea.choice((sombre, "#FFFFFF")), 80))
            for k in range(4):
                courbe(
                    0.6 + 3.4 * k,
                    -22.0 + 5.0 * k,
                    -1.0 + 3.4 * k,
                    -14.0 + 4.0 * k,
                    1.0 + 3.6 * k,
                    -5.0 + 2.0 * k,
                    rgba(sombre, 56),
                    1.1,
                )
        membre(
            [(12.4, -4.6), (7.4, -6.0), (9.6, 0.4)],
            (4.0, 2.8, 1.5),
            degrade(5, 0, 16, 0, clair, bleu),
        )
        for k in range(4):
            ligne(8.6, 0.3, 4.2 + 1.7 * k, 1.8, clair, 0.95)
        # Pattes avant
        membre(
            [(1.4, -15.0), (4.4, -8.0), (0.6, 0.2)],
            (2.7, 1.9, 1.3),
            degrade(-2, 0, 6, 0, clair, bleu),
        )
        for k in range(4):
            ligne(0.6, 0.2, -3.2 + 1.7 * k, 1.8, clair, 0.9)
        # Fanon et tête
        remplir(
            trace((-8.0, -29.6), (-8.6, -20.4, -3.6, -17.6), (0.0, -22.0, 0.4, -28.0)),
            degrade(-8, 0, 0, 0, "#FFC28E", "#FF9E5E"),
        )
        langue = ruban(
            lisser([(-10.4, -29.6), (-15.0, -28.0), (-18.6, -29.6), (-21.0, -33.4)], 8),
            (1.0, 1.0, 1.2, 1.35),
        )
        remplir(langue, "#FF6E9E")
        for a, px, py in ((-58, 1.2, -34.8), (-42, 2.6, -32.6), (-28, 2.8, -30.2)):
            plume(px, py, a, 4.4, 0.95, "#FFB25E" if a == -42 else "#FF8E4E")
        tete = trace(
            (3.4, -30.0),
            (3.8, -36.6, -2.0, -37.6),
            (-6.4, -38.0, -9.4, -35.0),
            (-13.0, -34.0, -13.4, -31.4),
            (-13.0, -29.0, -8.6, -28.4),
            (-2.6, -26.4, 3.4, -30.0),
        )
        remplir(tete, degrade(-13, -30, 4, -35, pale, clair, bleu))
        trait(
            trace((-13.2, -30.6), (-8.6, -29.6, -3.8, -31.0), ferme=False), sombre, 0.6
        )
        ovale(-12.0, -32.4, 0.4, 0.34, sombre)
        ovale(-0.4, -29.4, 1.9, 1.7, radial(-0.8, -29.9, 2.6, "#FFFFFF", clair, bleu))
        ovale(-5.2, -34.4, 2.0, 2.0, "#FF7E4E")
        ovale(-5.7, -34.4, 1.15, 1.3, "#1E1420")
        ovale(-6.0, -34.9, 0.42, 0.42, "#FFFFFF")
        trait(trace((-7.4, -35.6), (-5.4, -37.6, -3.2, -35.8), ferme=False), bleu, 0.8)

    def courrier():
        """Paquets de cartes déjà timbrées, sur le rocher."""
        for k in range(5):
            with repere(44.6 + 0.4 * (k % 2), 90.6 - 1.0 * k, 1, 3 * (-1) ** k):
                remplir(rect(-4.6, -0.6, 9.2, 1.1), "#FFFFFF" if k % 2 else "#E2EEF6")
        carte(44.6, 84.0, 1.05, -6)

    # 1.5 -- Frise et drapeaux -------------------------------------------------

    def frise():
        """Tortues vertes nageant dans le lagon."""
        remplir(rect(-1, 92.9, 102, 8), degrade(0, 93, 0, 100, "#2EC2D2", "#0E7EB2"))
        for k in range(7):
            x = 7.2 + 14.3 * k
            with repere(x, 96.5, 1.0):
                for s in (-1, 1):
                    remplir(
                        trace(
                            (2.2, 1.0 * s),
                            (3.4, 3.2 * s, 0.4, 3.4 * s),
                            (0.8, 2.2 * s, 0.6, 1.4 * s),
                        ),
                        "#8EDA8E",
                    )
                    remplir(
                        trace(
                            (-2.0, 1.0 * s),
                            (-3.8, 1.6 * s, -4.4, 2.6 * s),
                            (-3.0, 2.6 * s, -1.4, 1.6 * s),
                        ),
                        "#8EDA8E",
                    )
                ovale(4.1, 0, 1.3, 1.0, "#8EDA8E")
                ovale(0, 0, 3.4, 2.4, "#1E6E4E")
                ovale(0, 0, 2.8, 1.85, "#4EAE5E")
                remplir(etoile(0, 0, 1.4, 0.86, 6), "#FFE27E")
            m = x + 7.15
            for q in (-1, 0, 1):
                courbe(
                    m - 1.8,
                    96.5 + 1.8 * q,
                    m,
                    95.5 + 1.8 * q,
                    m + 1.8,
                    96.5 + 1.8 * q,
                    "#D2FAF2",
                    0.5,
                )
        ligne(-1, 92.9, 101, 92.9, "#FFFDF2", 0.5)

    def drapeaux():
        """Pavillon des îles, puis celui du Royaume-Uni."""
        l, h = 20.8, 10.4
        with cadre_drapeau(l, h):
            painter.fillRect(QRectF(0, 0, l, h), QColor("#012169"))
            with decoupe(rect(0, 0, l / 2, h / 2)):
                union_jack(l / 2, h / 2)
            with repere(15.6, 5.5, 0.92):
                ovale(0, -3.5, 1.15, 0.6, "#4EAE5E")
                remplir(trace((-0.4, -3.9), (0, -4.9), (0.4, -3.9)), "#F2B23E")
                ecu = trace(
                    (-2.2, -2.8),
                    (2.2, -2.8),
                    (2.2, 0.4),
                    (2.0, 2.2, 0, 3.0),
                    (-2.0, 2.2, -2.2, 0.4),
                )
                remplir(ecu, "#FFFFFF")
                with decoupe(ecu):
                    painter.fillRect(QRectF(-3, -3, 6, 2.2), QColor("#CE1126"))
                    ligne(-1.2, -1.8, 1.2, -1.8, "#FFD23E", 0.8)
                    for k in range(3):
                        trait(
                            trace(
                                *[
                                    (-2.4 + 0.4 * q, 0.0 + 1.0 * k + 0.22 * (-1) ** q)
                                    for q in range(13)
                                ],
                                ferme=False
                            ),
                            "#2E6EC2",
                            0.42,
                        )
                    for px, py in ((-1.0, 0.2), (1.0, 0.2), (0, 1.6)):
                        remplir(etoile(px, py, 0.62), "#1EA64A")
                trait(
                    trace((-3.0, 2.4), (0, 4.8, 3.0, 2.4), ferme=False), "#F2D27E", 0.8
                )
        with cadre_drapeau(l, h, 26.4):
            union_jack(l, h)

    # 1.6 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        plage()
        rochers()
        poste()
        with repere(19.0, 66.8, 0.86):
            facteur()
        comptoir()
        tampon(10.9, 65.0)
        with repere(19.0, 66.8, 0.86):
            bras_au_timbre()
        with repere(61.0, 87.6, 0.96):
            iguane()
        timbre(38.0, 56.0, 1.0, 14)
        courrier()
        assombrir_bords("#0E2E5E", 50)
        frise()
        drapeaux()
    finally:
        painter.restore()
