################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.077 – Îles Malouines                                                     #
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


def draw_falkland_islands_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    Darwin s'en plaignait déjà : le caracara strié chaparde tout ce qu'il trouve. Celui-ci file avec le
    bonnet rouge d'un visiteur, sous l'œil ravi des manchots papous. À Stanley, la cathédrale, l'arche en
    mâchoires de baleine et les toits de couleur. Ajoncs en fleur ; frise en tricot de laine.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (92.0, 22.0)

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

    def herbes(n, zone, hauteur, couleurs, alea, penche=0.0):
        """Brins d'herbe de plus en plus hauts vers le premier plan."""
        x1, y1, x2, y2 = zone
        lots = {}
        for _ in range(nombre(n)):
            p = alea.random() ** 0.8
            x, y = alea.uniform(x1, x2), y1 + p * (y2 - y1)
            h = hauteur * (0.25 + 0.75 * p) * alea.uniform(0.6, 1.3)
            lot = lots.setdefault((alea.choice(couleurs), int(p * 3)), QPainterPath())
            lot.moveTo(x, y)
            lot.quadTo(
                x + (penche + alea.uniform(-0.15, 0.15)) * h * 0.4,
                y - h * 0.6,
                x + (penche + alea.uniform(-0.45, 0.45)) * h,
                y - h,
            )
        for (c, k), lot in lots.items():
            trait(lot, c, 0.12 + 0.06 * k)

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

    # 1.2 -- Grand vent sur Stanley --------------------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 60),
            degrade(0, 0, 0, 52, "#1E6EB2", "#4EA8DA", "#A2DCEA", "#F2F6DE"),
        )
        x, y = SOLEIL
        rayons(x, y, 20, 100, "#FFFFFF", 48)
        halo(x, y, 22, 20, "#FFFBE2", 235)
        alea = random.Random(1833)
        for cx, cy, l, h in (
            (60.0, 9.0, 7.0, 2.8),
            (34.0, 24.0, 8.6, 3.2),
            (50.0, 34.0, 6.0, 2.0),
        ):
            nuage(cx, cy, l, h, "#FFFFFF", "#FFFBF0", "#8EB6D6", alea, 22)
        for k in range(5):  # rafales
            px, py = (30, 44, 52, 40, 88)[k], (18.6, 27.0, 20.4, 38.6, 6.6)[k]
            trait(
                trace(
                    (px, py),
                    (px + 6, py - 1.2, px + 11, py),
                    (px + 14, py + 0.8, px + 13.6, py - 1.2),
                    (px + 13, py - 2.2, px + 12, py - 1.2),
                    ferme=False,
                ),
                rgba("#FFFFFF", 200),
                0.36,
            )

    def maison(x, y, l, h, toit, mur="#FFFBF0"):
        """Maison de planches au toit de tôle peinte."""
        remplir(
            rect(x, y - h, l, h), degrade(x, 0, x + l, 0, mix(mur, "#5E6E9E", 0.2), mur)
        )
        remplir(
            trace(
                (x - 0.4, y - h),
                (x + 0.16 * l, y - 1.75 * h),
                (x + 0.84 * l, y - 1.75 * h),
                (x + l + 0.4, y - h),
            ),
            degrade(0, y - 1.75 * h, 0, y - h, mix(toit, "#FFFFFF", 0.25), toit),
        )
        remplir(rect(x + 0.24 * l, y - 2.05 * h, 0.1 * l, 0.5 * h), "#A85E4E")
        for k in range(max(2, int(l / 1.5))):
            px = x + l * (k + 0.5) / max(2, int(l / 1.5))
            remplir(rect(px - 0.32, y - 0.72 * h, 0.64, 0.4 * h), "#3E5E8E")

    def baie():
        """Collines, front de mer coloré, eau turquoise et sable blanc."""
        alea = random.Random(1845)
        for pts, tons in (
            (
                (
                    (-4, 42),
                    (16, 37),
                    (34, 41),
                    (52, 36.4),
                    (70, 40),
                    (88, 36),
                    (104, 40),
                ),
                ("#A2AEB6", "#8E9A8E"),
            ),
            (
                ((-4, 47), (20, 43), (46, 46), (70, 42.6), (104, 45)),
                ("#C2BE7E", "#8E9E5E"),
            ),
        ):
            axe = lisser(pts, 9)
            remplir(
                trace(axe[0], *axe[1:], (104, 58), (-4, 58)),
                degrade(0, 36, 0, 54, *tons),
            )
        toits = ("#D2303E", "#2E8E5E", "#1E6EB2", "#E28E2E", "#8E3E6E", "#2EA2A2")
        for k in range(13):
            maison(
                41 + 4.9 * k,
                49.4 + 0.5 * (k % 2),
                3.5 + 0.7 * (k % 3 == 0),
                1.9,
                toits[(5 * k) % 6],
            )
        for k in range(9):
            maison(
                42.4 + 6.9 * k,
                53.0,
                4.6 + 0.8 * (k % 2),
                2.3,
                toits[(5 * k + 2) % 6],
                "#FFFFFF" if k % 3 else "#FFF2C2",
            )
        remplir(
            rect(-1, 52.8, 102, 16),
            degrade(0, 52.8, 0, 66, "#2E7EB2", "#2EB2C2", "#A2EAE2"),
        )
        vagues(53.2, 64, ("#FFFFFF", "#1E7EA8", "#C2F6F2"), alea, 150, 40, 102)
        voilier(63.6, 57.6, 0.72, "#FFFFFF", "#FFD23E", "#D2303E", "#1E5E8E")
        plage = trace(
            (36, 70), (50, 63.6, 66, 64.4), (84, 65.4, 102, 60.4), (102, 80), (36, 80)
        )
        remplir(plage, degrade(0, 60, 0, 74, "#FFFFFF", "#FFF2D2"))
        trait(
            trace((40, 67.8), (52, 63.4, 66, 64.2), (84, 65.2, 102, 60.2), ferme=False),
            "#FFFFFF",
            0.9,
        )

    def cathedrale():
        """Christ Church, sa tour de brique et son toit rouge."""
        alea = random.Random(1892)
        pierre, brique = ("#A89A96", "#C2B2A6", "#8E827E", "#B2A29A"), "#B2503E"
        nef = trace((20, 66), (20, 46.6), (29.4, 37.0), (38.8, 46.6), (38.8, 66))
        moellons(nef, (20, 37, 39, 66), 1.9, 1.05, pierre, "#7E6E6E", 1)
        remplir(nef, degrade(20, 0, 39, 0, rgba("#3E2E4E", 90), rgba("#FFF2D2", 40)))
        trait(
            trace((19.2, 47.4), (29.4, 36.8), (39.6, 47.4), ferme=False), "#8E2E32", 1.5
        )
        trait(
            trace((19.4, 46.8), (29.4, 36.4), (39.4, 46.8), ferme=False), "#DA5E4A", 0.6
        )
        for dx, haut in ((-2.7, 47.4), (0, 45.0), (2.7, 47.4)):
            fen = trace(
                (28.5 + dx, 56),
                (28.5 + dx, haut + 1.6),
                (28.6 + dx, haut + 0.4, 29.4 + dx, haut),
                (30.2 + dx, haut + 0.4, 30.3 + dx, haut + 1.6),
                (30.3 + dx, 56),
            )
            trait(fen, brique, 1.1)
            remplir(fen, degrade(0, haut, 0, 56, "#2E4E8E", "#5E9ED2", "#FFD27E"))
        tour = rect(8.6, 32.0, 11.6, 34.4)
        moellons(tour, (8, 32, 21, 67), 1.9, 1.05, pierre, "#7E6E6E", 2)
        remplir(
            tour, degrade(8.6, 0, 20.2, 0, rgba("#3E2E4E", 100), rgba("#FFF2D2", 70))
        )
        for x in (8.6, 18.6):
            remplir(
                rect(x, 32, 1.6, 34.4), degrade(x, 0, x + 1.6, 0, "#8E3A36", "#D2705A")
            )
        for y in (32.0, 45.4, 57.0):
            remplir(rect(8.0, y, 12.8, 1.3), degrade(8, 0, 20, 0, "#8E3A36", "#D2705A"))
        for dx in (0, 4.0):
            fen = trace(
                (11.0 + dx, 44.6),
                (11.0 + dx, 38.8),
                (11.2 + dx, 37.2, 12.4 + dx, 36.6),
                (13.6 + dx, 37.2, 13.8 + dx, 38.8),
                (13.8 + dx, 44.6),
            )
            trait(fen, brique, 0.9)
            remplir(fen, "#3A2E4A")
            for k in range(5):
                ligne(
                    11.2 + dx,
                    39.4 + 1.1 * k,
                    13.6 + dx,
                    39.4 + 1.1 * k,
                    "#8E7E8E",
                    0.34,
                )
        ovale(14.4, 51.6, 2.9, 2.9, brique)
        ovale(14.4, 51.6, 2.3, 2.3, "#FFFBEE")
        ligne(14.4, 51.6, 14.4, 49.8, "#2E1E3A", 0.4)
        ligne(14.4, 51.6, 15.6, 52.2, "#2E1E3A", 0.4)
        remplir(
            trace((7.2, 32.4), (14.4, 17.6), (14.4, 32.4)),
            degrade(7, 0, 14.4, 0, "#8E2E32", "#B2443E"),
        )
        remplir(
            trace((14.4, 32.4), (14.4, 17.6), (21.6, 32.4)),
            degrade(14.4, 0, 21.6, 0, "#E2705A", "#F28E6E"),
        )
        for k in range(6):
            y = 20.4 + 2.2 * k
            d = 7.2 * (y - 17.6) / 14.8
            ligne(14.4 - d, y, 14.4 + d, y, rgba("#5E1E2A", 80), 0.24)
        ligne(14.4, 17.8, 14.4, 14.6, "#FFD27E", 0.4)

    def cabine(x, y, e):
        """Cabine téléphonique rouge."""
        with repere(x, y, e):
            halo(0, 0.2, 5, 0.9, "#1E2E3E", 170)
            remplir(
                rect(-3.2, -15, 6.4, 15),
                degrade(-3.2, 0, 3.2, 0, "#A8142E", "#E22A3E", "#FF5E5E"),
            )
            remplir(
                trace((-3.5, -15), (-3.0, -17.2, 0, -17.4), (3.0, -17.2, 3.5, -15)),
                "#E22A3E",
            )
            remplir(rect(-2.6, -14.4, 5.2, 1.1), "#FFFBEE")
            remplir(
                rect(-2.4, -12.6, 4.8, 11.0),
                degrade(0, -12.6, 0, -1.6, "#BEE6F2", "#FFF2C2"),
            )
            for k in range(5):
                ligne(
                    -2.4,
                    -12.6 + 2.2 * k + 1.1,
                    2.4,
                    -12.6 + 2.2 * k + 1.1,
                    "#C21E36",
                    0.4,
                )
            for px in (-1.0, 1.0):
                ligne(px, -12.6, px, -1.6, "#C21E36", 0.36)

    def lande():
        """Herbe rase du premier plan, coussins et touffes de tussack."""
        alea = random.Random(1592)
        contour = trace(
            (-1, 101),
            (-1, 64.6),
            (18, 63.6, 38, 67.0),
            (56, 71.0, 72, 73.0),
            (88, 74.0, 101, 72.0),
            (101, 101),
        )
        remplir(
            contour, degrade(0, 64, 0, 93, "#CEDC6E", "#8EBE56", "#4E9450", "#2E6A4A")
        )
        with decoupe(contour):
            remplir(
                trace((25, 64), (31, 64), (46, 74, 60, 93), (22, 93), (28, 76)),
                degrade(0, 64, 0, 93, "#F2DCA8", "#C2A27A"),
            )
            herbes(
                520,
                (-1, 66, 101, 93),
                2.1,
                ("#E2EC8E", "#6EAE4E", "#3E7E46", "#B2D26A"),
                alea,
                0.8,
            )

    def arche(x, y, e):
        """Arche en mâchoires de baleine bleue."""
        with repere(x, y, e):
            for d, c1, c2 in ((3.0, "#D2BE96", "#A88E6E"), (0.0, "#FFF6DE", "#D2B88E")):
                for s in (-1, 1):
                    os = ruban(
                        lisser(
                            [
                                (8.6 * s + d, 0),
                                (8.0 * s + d, -8.6),
                                (4.6 * s + d, -17.4),
                                (-0.7 * s + d, -23.4),
                            ],
                            9,
                        ),
                        (1.3, 1.05, 0.8, 0.4),
                    )
                    trait(os, "#7E6650", 0.4)
                    remplir(
                        os, degrade(8.6 * s + d - 1.4, 0, 8.6 * s + d + 1.4, 0, c1, c2)
                    )
            for s in (-1, 1):
                remplir(
                    rect(8.6 * s - 1.8, -0.8, 6.0, 2.0),
                    degrade(0, -0.8, 0, 1.2, "#D2CED2", "#8E8692"),
                )

    def ajoncs(liste):
        alea = random.Random(77)
        for x, y, r in liste:
            feuillu(x, y, r, 0.8 * r, "#2E5E3E", "#4E8E4E", "#8EB24E", alea, 0.8)
            for _ in range(nombre(5.0 * r)):
                a, d = alea.uniform(0, math.tau), math.sqrt(alea.random())
                px, py = (
                    x + 0.95 * d * r * math.cos(a),
                    y + 0.74 * d * r * math.sin(a) - 0.1 * r,
                )
                for s in (-0.4, 0.4):
                    ovale(px + s, py, 0.52, 0.72, "#FFD21E" if s < 0 else "#FFEA5E")
                ovale(px, py + 0.3, 0.3, 0.36, "#F2A21E")

    # 1.3 -- Le voleur et le volé ----------------------------------------------

    def bonnet(x, y, e, angle):
        """Bonnet rouge à pompon."""
        with repere(x, y, e, angle):
            calotte = trace((-4.2, 0.6), (-4.4, -5.4, 0, -6.2), (4.4, -5.4, 4.2, 0.6))
            remplir(calotte, degrade(-4, 0, 4, 0, "#B2123A", "#F2304A", "#FF6E6E"))
            with decoupe(calotte):
                for j in range(3):
                    for k in range(8):
                        trait(
                            trace(
                                (-4.4 + 1.25 * k, -3.9 + 1.5 * j),
                                (-3.8 + 1.25 * k, -3.2 + 1.5 * j),
                                (-3.2 + 1.25 * k, -3.9 + 1.5 * j),
                                ferme=False,
                            ),
                            "#FFFFFF" if j == 1 else "#FFC2C2",
                            0.3,
                        )
            revers = QPainterPath()
            revers.addRoundedRect(QRectF(-4.7, -0.4, 9.4, 2.4), 1.0, 1.0)
            remplir(revers, degrade(-4.7, 0, 4.7, 0, "#C2D2E2", "#FFFFFF"))
            for k in range(9):
                ligne(-3.9 + 0.98 * k, 0.0, -3.9 + 0.98 * k, 1.6, "#A2B6CE", 0.26)
            ovale(0, -7.6, 2.0, 1.9, radial(0.6, -8.2, 2.6, "#FFFFFF", "#C2D2E2"))

    def caracara(x, y, e, angle):
        """Caracara strié, serres refermées sur son butin."""
        nuit, brun, clair, roux = "#1E1826", "#3E2E36", "#6E564E", "#C2662E"
        with repere(x, y, e, angle):
            # Aile du fond
            bras = lisser([(3.0, -2.4), (6.4, -9.0), (6.0, -15.6)], 9)
            for k in range(8):
                a = -74 - 13.5 * k
                plume(
                    6.0,
                    -15.6,
                    a,
                    11.4 - 0.34 * k,
                    1.05,
                    mix(nuit, "#4E3E4E", 0.4 * (k % 2)),
                    "#6E5E66",
                )
            for k in range(8):
                px, py = bras[int((len(bras) - 1) * (0.06 + 0.9 * k / 7))]
                plume(
                    px,
                    py,
                    176 + 1.0 * k,
                    8.4,
                    1.3,
                    mix(brun, nuit, 0.4 + 0.4 * (k % 2)),
                    "#6E5E66",
                )
            for k in range(8):
                px, py = bras[int((len(bras) - 1) * (0.04 + 0.93 * k / 7))]
                plume(
                    px + 0.4,
                    py,
                    172 + 2.0 * k,
                    4.4,
                    1.15,
                    mix(brun, clair, 0.1 + 0.3 * (k % 2)),
                    None,
                )
            remplir(ruban(bras, (1.2, 1.1, 0.9)), brun)
            # Queue barrée de clair
            for k in range(6):
                a = 184 - 7.5 * k
                plume(-6.4, 0.6, a, 12.4 - 0.2 * abs(k - 2), 1.35, "#E2C2A2", None)
                plume(
                    -6.4,
                    0.6,
                    a,
                    11.0 - 0.2 * abs(k - 2),
                    1.3,
                    brun if k % 2 else nuit,
                    "#6E5E66",
                )
            # Pattes, culottes rousses
            for px, pied in ((3.0, 5.6), (-0.6, -0.4)):
                axe = lisser(
                    [(px, 1.0), (px + 0.3 * (pied - px), 5.6), (pied, 11.4)], 8
                )
                trait(trace(*axe, ferme=False), "#F2B22E", 1.15)
                remplir(
                    ruban(axe[:10], (2.3, 2.0, 0.9)),
                    degrade(0, 1, 0, 6.4, brun, roux, "#E28E3E"),
                )
            # Corps, cou et tête d'un seul tenant
            corps = trace(
                (-7.6, -1.0),
                (-3.0, -4.6, 2.6, -4.2),
                (5.4, -4.6, 6.8, -6.6),
                (8.2, -9.0, 11.2, -8.6),
                (13.8, -8.0, 13.6, -5.2),
                (13.0, -3.6, 11.0, -3.2),
                (8.8, 0.6, 4.4, 3.0),
                (-1.0, 4.8, -5.4, 2.6),
                (-7.6, 1.4, -7.6, -1.0),
            )
            remplir(corps, degrade(0, -8.6, 0, 4, brun, nuit, "#140E1A"))
            with decoupe(corps):
                alea = random.Random(5)
                for _ in range(46 if detail else 18):  # flammèches claires du cou
                    px, py = alea.uniform(1.0, 9.6), alea.uniform(-6.6, 3.0)
                    ligne(px, py, px - 1.1, py + 0.75, rgba("#E2CEB2", 215), 0.24)
            # Aile proche
            bras = lisser([(1.4, -2.6), (-1.6, -9.4), (-7.0, -14.8)], 9)
            for k in range(9):
                a = -104 - 11.6 * k
                plume(
                    -7.0,
                    -14.8,
                    a,
                    13.4 - 0.4 * k,
                    1.15,
                    mix(nuit, brun, 0.9 * (k % 2)),
                    "#7E6A6A",
                )
                plume(-7.0, -14.8, a, 4.8, 0.8, "#E2D2C2", None)
            for k in range(10):
                px, py = bras[int((len(bras) - 1) * (0.04 + 0.92 * k / 9))]
                plume(
                    px,
                    py,
                    160 + 3.4 * k,
                    9.4,
                    1.35,
                    mix(brun, nuit, 0.8 * (k % 2)),
                    "#7E6A6A",
                )
            for k in range(10):
                px, py = bras[int((len(bras) - 1) * (0.03 + 0.94 * k / 9))]
                plume(
                    px + 0.3,
                    py,
                    156 + 3.4 * k,
                    4.8,
                    1.1,
                    mix(brun, clair, 0.35 + 0.35 * (k % 2)),
                    None,
                )
            remplir(ruban(bras, (1.5, 1.2, 1.0)), degrade(0, -15, 0, -2, clair, brun))
            for k in range(5):
                plume(
                    2.0 - 0.5 * k,
                    -3.4 - 0.9 * k,
                    146 + 5 * k,
                    4.6,
                    1.2,
                    mix(brun, clair, 0.15 + 0.3 * (k % 2)),
                    None,
                )
            # Face orangée, bec bleuté, œil coquin
            remplir(
                trace(
                    (11.0, -7.4),
                    (13.0, -8.0, 14.0, -6.6),
                    (14.2, -4.8, 12.8, -4.0),
                    (11.2, -4.2, 11.0, -7.4),
                ),
                degrade(0, -8, 0, -4, "#FFB23E", "#F28E2E"),
            )
            remplir(
                trace((13.0, -7.4), (16.2, -7.4, 16.8, -3.8), (15.4, -4.8, 13.2, -4.4)),
                degrade(13, 0, 17, 0, "#FFE6B2", "#B2C2D2", "#7E8EA2"),
            )
            courbe(12.0, -4.7, 13.8, -4.2, 15.4, -4.9, "#3E1E1A", 0.34)
            ovale(11.6, -6.8, 0.82, 0.82, "#FFF2D2")
            ovale(11.8, -6.7, 0.5, 0.52, "#1A0E12")
            ovale(11.62, -6.95, 0.18, 0.18, "#FFFFFF")
            ligne(10.5, -8.0, 12.7, -7.3, "#1A1018", 0.44)
            # Butin
            bonnet(2.6, 19.4, 1.14, 10)
            for pied, s in ((5.6, 1), (-0.4, -1)):
                for a in (-1.3, 0.1, 1.5):
                    courbe(
                        pied,
                        11.2,
                        pied + 1.2 * a,
                        11.4,
                        pied + a + 0.3 * s,
                        13.8,
                        "#F2B22E",
                        0.85,
                    )
                    ligne(
                        pied + a + 0.3 * s,
                        13.6,
                        pied + 0.85 * a + 0.3 * s,
                        14.8,
                        "#241A2A",
                        0.5,
                    )

    def visiteur(x, y, e):
        """Il court, bras tendus, les cheveux au vent."""
        peau, ombre = "#F2BA92", "#C28266"
        with repere(x, y, e):
            halo(0, 0.2, 12, 1.5, "#1E3E2E", 190)
            # Bras et jambe du fond
            remplir(
                ruban(
                    lisser([(3.6, -23.0), (10.0, -24.4), (15.2, -29.0)], 9),
                    (2.1, 1.7, 1.2),
                ),
                degrade(0, -29, 0, -22, "#E2A21E", "#B2741E"),
            )
            ovale(16.0, -29.8, 1.3, 1.2, ombre)
            for k in range(3):
                ligne(16.2, -30.0, 17.6 - 0.4 * k, -31.6 + 0.9 * k, ombre, 0.62)
            remplir(
                ruban(
                    lisser([(-0.6, -13.6), (-3.6, -7.2), (-10.8, -7.2)], 9),
                    (3.0, 2.3, 1.6),
                ),
                degrade(-11, 0, 0, 0, "#2E4468", "#3E5A86"),
            )
            with repere(-11.4, -7.4, 1, 78):
                remplir(
                    trace((-2.0, -2.0), (1.0, -2.0), (4.0, 0.0, 3.8, 1.2), (-2.2, 1.2)),
                    "#7E4A2E",
                )
                ligne(-2.2, 1.3, 3.8, 1.3, "#2E1E2A", 0.6)
            # Jambe avant
            remplir(
                ruban(
                    lisser([(0.6, -13.6), (7.6, -11.4), (6.4, -3.2)], 9),
                    (3.2, 2.4, 1.7),
                ),
                degrade(0, -14, 9, -3, "#6E8EC2", "#4E6E9E", "#3E5A86"),
            )
            remplir(rect(4.6, -4.0, 3.6, 1.2), "#F2F2F6")
            remplir(
                trace((4.4, -3.0), (8.2, -3.0), (11.6, -1.2, 11.4, 0.4), (4.2, 0.4)),
                "#A8623A",
            )
            ligne(4.2, 0.6, 11.4, 0.6, "#2E1E2A", 0.6)
            # Sac à dos, parka
            remplir(
                trace(
                    (-5.6, -23.6),
                    (-7.0, -22.4, -6.6, -16.4),
                    (-6.0, -14.0, -2.6, -14.6),
                    (-1.0, -23.6),
                    (-3.0, -25.4, -5.6, -23.6),
                ),
                degrade(-7, 0, -1, 0, "#1E7E8E", "#2EB2B2"),
            )
            parka = trace(
                (-1.6, -25.0),
                (-4.0, -19.0, -4.0, -12.6),
                (0, -11.2, 4.6, -12.8),
                (6.6, -18.0, 6.0, -24.0),
                (4.0, -26.6, 0.8, -26.2),
            )
            remplir(parka, degrade(-4, 0, 6, 0, "#E29A1E", "#FFC92E", "#FFE27E"))
            ligne(3.6, -25.4, 3.0, -12.4, "#C27E1E", 0.4)
            courbe(-1.8, -25.0, -0.2, -20, -2.8, -15.4, "#1E5E6E", 0.9)
            # Appareil photo ballotté
            courbe(1.0, -25.6, 6.0, -22.0, 7.8, -20.4, "#2E1E2A", 0.4)
            with repere(8.4, -18.8, 1, -18):
                remplir(rect(-2.0, -1.5, 4.2, 3.0), "#2E2A3A")
                ovale(0.2, 0, 1.2, 1.2, "#7E8EA8")
                ovale(0.2, 0, 0.7, 0.7, "#1A1626")
            # Tête
            remplir(
                trace((0.4, -27.6), (3.6, -27.6), (3.4, -24.6), (0.2, -24.8)), ombre
            )
            remplir(
                trace(
                    (-0.8, -25.6),
                    (2.0, -24.0, 5.2, -25.6),
                    (5.0, -23.8),
                    (2.0, -22.6, -0.8, -24.0),
                ),
                "#D2303E",
            )
            with repere(3.0, -31.2, 1, -14):
                tete = trace(
                    (-3.6, -1.0),
                    (-3.4, -4.4, 0.2, -4.6),
                    (3.4, -4.4, 3.7, -1.2),
                    (5.0, 0.6),
                    (3.8, 1.2),
                    (3.6, 4.2, 0.6, 4.6),
                    (-3.2, 4.4, -3.6, -1.0),
                )
                remplir(tete, degrade(-3.6, 0, 4, 0, ombre, peau, "#FFD6B2"))
                for x1, y1, cx, cy, x2, y2 in (
                    (-3.4, 0.0, -7.4, 0.6, -8.4, -1.4),
                    (-3.4, -1.6, -7.4, -2.4, -8.8, -5.0),
                    (-2.6, -3.0, -5.4, -5.4, -7.6, -8.0),
                    (-0.6, -4.2, -2.6, -7.4, -4.4, -9.6),
                    (1.6, -4.2, 0.6, -7.0, -1.2, -8.8),
                ):  # mèches ébouriffées
                    remplir(
                        ruban(
                            lisser(
                                [
                                    (x1, y1),
                                    (
                                        0.5 * cx + 0.25 * (x1 + x2),
                                        0.5 * cy + 0.25 * (y1 + y2),
                                    ),
                                    (x2, y2),
                                ],
                                7,
                            ),
                            (1.5, 1.3, 0.8, 0.1),
                        ),
                        degrade(x2, y2, x1, y1, "#E28E4E", "#C2663A"),
                    )
                remplir(
                    trace(
                        (3.0, -2.8),
                        (0.4, -3.6, -0.8, -1.4),
                        (-1.8, 1.4, -3.0, 1.6),
                        (-4.2, -1.0, -3.2, -3.4),
                        (-1.0, -5.6, 1.8, -5.2),
                        (3.4, -4.4, 3.0, -2.8),
                    ),
                    "#C2663A",
                )
                ovale(-1.4, 0.8, 0.8, 1.0, ombre)
                ovale(2.1, -0.9, 0.95, 1.1, "#FFFFFF")
                ovale(2.4, -1.1, 0.46, 0.52, "#2E1E2A")
                courbe(0.9, -3.0, 1.9, -3.6, 3.0, -3.0, "#8E3E22", 0.42)
                ovale(2.5, 2.4, 0.95, 1.25, "#7E1E2E")
                ovale(2.5, 3.1, 0.6, 0.4, "#F27E7E")
            # Bras de devant
            bras = ruban(
                lisser([(1.6, -23.4), (8.4, -27.0), (12.0, -34.0)], 9), (2.3, 1.9, 1.3)
            )
            bras.addEllipse(QPointF(1.6, -23.4), 2.3, 2.3)
            bras.setFillRule(Qt.FillRule.WindingFill)
            remplir(bras, degrade(0, -34, 6, -22, "#FFE27E", "#FFC92E", "#E29A1E"))
            ligne(10.6, -33.6, 13.0, -32.8, "#1E7E8E", 0.8)
            ovale(12.6, -35.4, 1.4, 1.4, peau)
            for k in range(4):
                a = math.radians(-128 + 26 * k)
                ligne(
                    12.6,
                    -35.4,
                    12.6 + 3.0 * math.cos(a),
                    -35.4 + 3.0 * math.sin(a),
                    peau,
                    0.68,
                )
            ligne(12.0, -35.0, 10.2, -35.6, peau, 0.68)

    def papou(x, y, e, sens, tete, rire=False, bras=0.0):
        """Manchot papou : bandeau blanc, bec et pattes orange."""
        nuit, bleu = "#1E1E2E", "#4E5672"
        with repere(x, y, e, 0, sens):
            halo(0, 0.2, 7.4, 1.2, "#1E3E2E", 200)
            remplir(
                trace((-3.0, -4.0), (-6.6, -1.0, -7.0, 0.2), (-3.0, 0.4, -1.0, -1.4)),
                nuit,
            )
            for s in (-1, 1):
                remplir(
                    trace(
                        (2.3 * s - 1.4, -1.0),
                        (2.3 * s + 1.4, -1.0),
                        (2.3 * s + 2.6, 0.7),
                        (2.3 * s + 1.2, 0.3),
                        (2.3 * s + 0.3, 0.9),
                        (2.3 * s - 0.6, 0.3),
                        (2.3 * s - 1.8, 0.7),
                    ),
                    "#FF9E2E",
                )
            with repere(3.4, -14.0, 1, -28 - bras):  # aileron du fond
                remplir(
                    trace((-1.0, -0.8), (3.0, 1.0, 2.6, 8.4), (0.4, 9.6, -1.4, 2.0)),
                    nuit,
                )
            corps = trace(
                (-2.0, -19.6),
                (-6.0, -14.0, -6.2, -7.4),
                (-6.2, -1.0, -2.4, -0.4),
                (3.0, -0.2),
                (6.2, -1.4, 5.6, -8.0),
                (5.0, -14.6, 2.6, -19.6),
            )
            remplir(corps, degrade(-6, 0, 6, 0, nuit, bleu, nuit))
            ventre = trace(
                (0.0, -16.6),
                (-3.2, -11.6, -3.0, -6.0),
                (-2.6, -0.8, 1.0, -0.6),
                (5.8, -0.8, 5.2, -8.0),
                (4.6, -13.6, 3.0, -16.8),
            )
            remplir(ventre, degrade(-3, 0, 5.6, 0, "#D2DAEA", "#FFFFFF", "#FFFFFF"))
            with repere(0.6, -19.8, 1, tete):
                crane = trace(
                    (-3.2, 1.8),
                    (-4.0, -4.2, 0.2, -4.6),
                    (3.4, -4.4, 4.0, -1.6),
                    (3.8, 1.2, 2.8, 3.0),
                    (0, 4.0, -3.2, 1.8),
                )
                remplir(crane, degrade(-3, 0, 4, 0, bleu, nuit))
                remplir(
                    trace(
                        (0.6, -4.55),
                        (2.4, -4.0, 2.9, -2.6),
                        (2.2, -1.6, 1.0, -2.4),
                        (-0.2, -3.2, -1.0, -4.3),
                    ),
                    "#FFFFFF",
                )
                if rire:
                    remplir(
                        trace(
                            (3.4, -2.2), (6.4, -3.4, 8.6, -3.6), (6.6, -1.6, 3.7, -0.8)
                        ),
                        degrade(3, 0, 9, 0, "#FF9E2E", "#FF6E2E"),
                    )
                    remplir(
                        trace((3.5, -0.2), (5.8, 0.8, 7.2, 1.6), (5.0, 1.8, 3.2, 1.0)),
                        "#FF9E2E",
                    )
                    remplir(
                        trace((3.6, -0.9), (6.0, -1.6), (5.8, 0.7), (3.5, 0.0)),
                        "#C23E5E",
                    )
                    courbe(1.0, -0.9, 1.7, -1.7, 2.5, -1.0, "#FFFFFF", 0.4)
                else:
                    remplir(
                        trace(
                            (3.5, -1.9), (6.4, -2.0, 8.8, -0.7), (6.4, 0.2, 3.7, 0.4)
                        ),
                        degrade(3, 0, 9, 0, "#FF9E2E", "#FF6E2E"),
                    )
                    courbe(3.8, -0.5, 6.2, -0.7, 8.4, -0.7, "#8E2E1E", 0.24)
                    ovale(1.9, -1.0, 0.74, 0.78, "#FFFFFF")
                    ovale(2.05, -1.1, 0.48, 0.52, "#1A0E12")
                    ovale(1.9, -1.3, 0.16, 0.16, "#FFFFFF")
            with repere(-3.6, -14.4, 1, 14 + bras):
                aile = trace(
                    (-1.4, -0.6),
                    (-2.2, 4.6, -0.6, 10.0),
                    (0.8, 10.4, 1.6, 7.6),
                    (2.4, 2.6, 1.0, -0.8),
                )
                remplir(aile, degrade(-2, 0, 2, 0, nuit, bleu))
                trait(
                    trace((1.0, -0.4), (2.2, 2.8, 1.5, 7.2), ferme=False),
                    rgba("#D2DAEA", 170),
                    0.26,
                )

    def plumes_au_vent():
        for x, y, a in ((57.0, 27.6, 20), (62.0, 45.4, -30), (53.0, 38.0, 70)):
            plume(x, y, a, 3.4, 0.6, "#3E2E36", "#B2A29A")

    # 1.4 -- Frise et drapeaux -------------------------------------------------

    def frise():
        """Tricot de laine : moutons et manchots en jacquard."""
        remplir(rect(-1, 92.9, 102, 8), "#3E8EC2")
        mouton = (
            "..www....",
            ".wwwwkkk.",
            "wwwwwkwk.",
            "wwwwwwk..",
            ".wwwww...",
            ".k...k...",
        )
        manchot = (".kkk..", ".kwkoo", "kkkw..", "kkwww.", "kkwww.", ".kwww.", ".oo.o.")
        p, lots = 0.72, {}
        teintes = {
            "w": "#FFFFFF",
            "k": "#141E3E",
            "o": "#FFA22E",
            "r": "#D2203E",
            "b": "#5EAAD6",
        }

        def maille(i, j, c):
            x, y = p * i, 93.5 + p * j
            lot = lots.setdefault(c, QPainterPath())
            for s in (-1, 1):
                lot.addPath(
                    trace(
                        (x + 0.02 * s, y + 0.3 * p),
                        (x + 0.48 * p * s, y - 0.36 * p),
                        (x + 0.48 * p * s, y + 0.36 * p),
                        (x + 0.02 * s, y + 0.98 * p),
                    )
                )

        grille = {}
        for i in range(-1, 141):
            for j in range(9):
                grille[i, j] = ("w" if i % 4 else "r") if j in (0, 8) else "b"
        for k in range(6):
            for motif, dx, dy in ((mouton, 3, 1), (manchot, 17, 1)):
                for j, rang in enumerate(motif):
                    for i, c in enumerate(rang):
                        if c != ".":
                            grille[24 * k + dx + i, dy + j] = c
        for (i, j), c in grille.items():
            if detail or c != "b":
                maille(i, j, c)
        for c, lot in lots.items():
            remplir(lot, teintes[c])
        ligne(-1, 92.9, 101, 92.9, "#FFFFFF", 0.5)

    def malouines(l, h):
        """Pavillon bleu à l'écu : bélier sur le tussack, nef Desire sur les vagues."""
        remplir(rect(0, 0, l, h), "#012169")
        union_jack(l / 2, h / 2)
        x, y = 0.75 * l, 0.47 * h
        ecu = trace(
            (x - 0.215 * h, y - 0.27 * h),
            (x + 0.215 * h, y - 0.27 * h),
            (x + 0.215 * h, y + 0.06 * h),
            (x + 0.2 * h, y + 0.2 * h, x, y + 0.27 * h),
            (x - 0.2 * h, y + 0.2 * h, x - 0.215 * h, y + 0.06 * h),
        )
        remplir(ecu, "#2E7EF2")
        with decoupe(ecu):
            for k in range(3):
                yy = y + (0.02 + 0.09 * k) * h
                trait(
                    trace(
                        (x - 0.24 * h, yy),
                        (x - 0.12 * h, yy - 0.05 * h, x, yy),
                        (x + 0.12 * h, yy + 0.05 * h, x + 0.24 * h, yy),
                        ferme=False,
                    ),
                    "#FFFFFF",
                    0.045 * h,
                )
            remplir(
                trace(
                    (x - 0.13 * h, y - 0.02 * h),
                    (x, y - 0.06 * h, x + 0.13 * h, y - 0.02 * h),
                    (x, y + 0.01 * h, x - 0.13 * h, y - 0.02 * h),
                ),
                "#3E8E3E",
            )
            remplir(
                trace(
                    (x - 0.1 * h, y + 0.11 * h),
                    (x + 0.1 * h, y + 0.11 * h),
                    (x + 0.07 * h, y + 0.19 * h),
                    (x - 0.07 * h, y + 0.19 * h),
                ),
                "#E2A21E",
            )
            remplir(rect(x - 0.06 * h, y + 0.01 * h, 0.12 * h, 0.08 * h), "#FFC92E")
        ovale(x + 0.01 * h, y - 0.13 * h, 0.115 * h, 0.066 * h, "#F2F2F2")  # bélier
        ovale(x - 0.12 * h, y - 0.17 * h, 0.045 * h, 0.045 * h, "#D2CECE")
        for d in (-0.06, 0.07):
            ligne(x + d * h, y - 0.1 * h, x + d * h, y - 0.045 * h, "#8E8A8E", 0.18)
        trait(ecu, "#FFFFFF", 0.16)
        trait(
            trace(
                (x - 0.21 * h, y + 0.2 * h),
                (x, y + 0.42 * h, x + 0.21 * h, y + 0.2 * h),
                ferme=False,
            ),
            "#F2D29E",
            0.075 * h,
        )

    def drapeau():
        """Pavillon du territoire, puis Union Jack."""
        with cadre_drapeau(20.8, 10.4):
            malouines(20.8, 10.4)
        with cadre_drapeau(20.8, 10.4, 26.4):
            union_jack(20.8, 10.4)

    # 1.5 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        baie()
        cathedrale()
        lande()
        cabine(4.2, 72.4, 0.94)
        arche(32.4, 70.4, 1.06)
        ajoncs(
            ((3.4, 90.6, 6.6), (13.4, 92.6, 5.0), (20.8, 93.0, 3.4), (1.0, 80.4, 4.0))
        )
        plumes_au_vent()
        papou(69.8, 90.6, 1.04, -1, -26, False, 0)
        visiteur(45.4, 90.4, 1.1)
        caracara(74.0, 33.4, 1.08, -10)
        papou(81.4, 88.8, 0.98, -1, -44, False, 8)
        papou(95.4, 91.4, 1.24, -1, -18, True, 26)
        assombrir_bords("#0E2E5E", 70)
        frise()
        drapeau()
    finally:
        painter.restore()
