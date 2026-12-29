################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.206 – Serbie                                                             #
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


def draw_serbia_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    Sava Savanović, le vampire le plus célèbre de Serbie, cherche un logement : en 2012, son vieux
    moulin s'est écroulé, et la commune a conseillé aux villageois de garder de l'ail dans leurs poches.
    Le voici avec sa valise devant la petite maison de la Drina, posée sur un rocher depuis 1968, l'orteil
    dans une eau courante que les vampires, dit-on, ne savent pas franchir. Les habitants ont prévu les tresses d'ail, et la trompette de Guča.
    Au fond, la forteresse de Golubac ; framboises au premier plan ; frise de kilim de Pirot.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (69.0, 21.0)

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

    def zigzag(x0, y0, x1, y1, n, ecart, alea):
        """Ligne brisée irrégulière d'un point à un autre."""
        d = math.hypot(x1 - x0, y1 - y0) or 1
        nx, ny = -(y1 - y0) / d, (x1 - x0) / d
        pts = [(x0, y0)]
        for i in range(1, n):
            t, k = i / n + alea.uniform(-0.3, 0.3) / n, alea.uniform(-ecart, ecart)
            pts.append((x0 + (x1 - x0) * t + nx * k, y0 + (y1 - y0) * t + ny * k))
        return pts + [(x1, y1)]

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

    # 1.2 -- Clair de lune -----------------------------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 56),
            degrade(0, 0, 0, 52, "#131A4E", "#2E3A86", "#5E5EB2", "#B28EC6"),
        )
        alea = random.Random(2012)
        etoiles(120, 44, alea)
        x, y = SOLEIL
        halo(x, y, 40, 36, "#D6DCFF", 170)
        ovale(
            x, y, 14.6, 14.6, radial(x - 3, y - 4, 20, "#FFFEF0", "#FFF2C6", "#F2D69E")
        )
        for dx, dy, r in (
            (-6.0, -4.0, 2.6),
            (3.6, -8.2, 1.7),
            (8.4, -1.0, 2.0),
            (-9.0, 3.6, 1.6),
            (-1.6, -9.6, 1.1),
        ):
            ovale(x + dx, y + dy, r, 0.92 * r, rgba("#DCBE92", 130))
        for cx, cy, l, h in (
            (39.0, 15.0, 8.0, 2.6),
            (95.0, 11.0, 7.0, 2.2),
            (31.0, 31.0, 7.0, 2.0),
        ):
            nuage(cx, cy, l, h, "#D2D6F6", "#9E9EDA", "#4A4A92", alea, 22)

    def chauve_souris(x, y, e, angle=0.0):
        with repere(x, y, e, angle):
            for s in (-1, 1):
                remplir(
                    trace(
                        (0, -0.6),
                        (2.0 * s, -2.6, 4.4 * s, -2.2),
                        (7.0 * s, -1.6, 7.6 * s, 1.2),
                        (6.2 * s, 0.0, 5.2 * s, 1.0),
                        (4.4 * s, 0.2, 3.2 * s, 1.4),
                        (1.8 * s, 0.6, 0, 1.6),
                    ),
                    "#1A1436",
                )
                remplir(
                    trace((0.1 * s, -1.4), (1.0 * s, -2.8), (1.3 * s, -0.8)), "#1A1436"
                )
            ovale(0, 0, 1.3, 1.6, "#1A1436")
            for s in (-1, 1):
                ovale(0.5 * s, -0.5, 0.26, 0.3, "#FFE27E")

    def monts():
        """Les pentes boisées de la Tara, et l'épicéa de Serbie, mince comme une flèche."""
        remplir(
            trace(
                (-1, 40),
                (12, 34.6, 26, 40.0),
                (40, 43.6, 52, 39.0),
                (70, 32.4, 101, 38.0),
                (101, 60),
                (-1, 60),
            ),
            degrade(0, 34, 0, 56, "#6E6EBA", "#4E4E9A"),
        )
        alea = random.Random(68)
        for y0, h, tons, n in (
            (46.6, 5.4, ("#2E3A7E", "#3E4E96"), 44),
            (51.4, 7.0, ("#1E2C62", "#2E4482"), 42),
        ):
            remplir(rect(-1, y0, 102, 8), tons[0])
            for k in range(n):
                x = -2 + 104 * k / (n - 1) + alea.uniform(-0.9, 0.9)
                t = h * alea.uniform(0.7, 1.3)
                y = y0 + 1.4
                remplir(
                    trace(
                        (x - 0.24 * t, y),
                        (x - 0.1 * t, y - 0.5 * t, x, y - t),
                        (x + 0.1 * t, y - 0.5 * t, x + 0.24 * t, y),
                    ),
                    tons[0],
                )
                remplir(
                    trace(
                        (x + 0.24 * t, y),
                        (x + 0.1 * t, y - 0.5 * t, x, y - t),
                        (x + 0.03 * t, y - 0.4 * t, x + 0.05 * t, y),
                    ),
                    tons[1],
                )

    def golubac():
        """Neuf tours accrochées à leur rocher."""
        remplir(
            trace((18, 53), (22, 45, 27, 41.0), (31, 33.6, 36, 34.0), (43, 35, 49, 53)),
            degrade(20, 0, 48, 0, "#2E3266", "#565C9E"),
        )
        tours = (
            (23.4, 51.6, 3.6, 7.4, 1),
            (27.8, 47.6, 3.4, 8.6, 1),
            (31.6, 43.0, 3.2, 7.6, 1),
            (35.4, 38.4, 3.6, 7.8, 0),
            (39.6, 42.6, 3.8, 9.2, 0),
            (43.8, 49.2, 4.0, 9.0, 1),
        )
        for (xa, ya, _, ha, _), (xb, yb, _, hb, _) in zip(tours, tours[1:]):
            remplir(
                trace(
                    (xa, ya - 0.5 * ha),
                    (xb, yb - 0.5 * hb),
                    (xb, yb + 2.6),
                    (xa, ya + 2.6),
                ),
                "#8E8ABA",
            )
            for k in range(4):
                t = (k + 0.5) / 4
                remplir(
                    rect(
                        xa + (xb - xa) * t - 0.3,
                        ya - 0.5 * ha + (yb - 0.5 * hb - ya + 0.5 * ha) * t - 0.6,
                        0.6,
                        0.9,
                    ),
                    "#8E8ABA",
                )
        for x, y, l, h, toit in tours:
            remplir(
                rect(x - l / 2, y - h, l, h + 2.8),
                degrade(x - l / 2, 0, x + l / 2, 0, "#5E5A92", "#A8A2CE", "#E2DCEE"),
            )
            if toit:
                remplir(
                    trace(
                        (x - 0.66 * l, y - h),
                        (x, y - h - 1.25 * l),
                        (x + 0.66 * l, y - h),
                    ),
                    degrade(x - l / 2, 0, x + l / 2, 0, "#4E2A56", "#A8566E"),
                )
            else:
                for k in range(3):
                    remplir(
                        rect(x - l / 2 + k * 0.4 * l, y - h - 0.8, 0.22 * l, 0.9),
                        "#C2BCDE",
                    )
            remplir(rect(x - 0.42, y - 0.72 * h, 0.84, 1.5), "#FFD27E")
            remplir(rect(x - 0.36, y - 0.3 * h, 0.72, 1.2), "#4A4682")

    # 1.3 -- La Drina et la maison ---------------------------------------------

    def riviere():
        alea = random.Random(9)
        remplir(
            rect(-1, 52.8, 102, 42),
            degrade(0, 53, 0, 93, "#9E96D2", "#4E6EBA", "#2E5AA6", "#1E3E82"),
        )
        reflets(69, 54.0, 92, ("#FFFBE0", "#FFF2C2", "#DCD6FF"), alea, 200, 2.4)
        vagues(54, 92, ("#C2D2F6", "#6E8ED2", "#1E3272"), alea, 260)

    def rocher_drina():
        alea = random.Random(5)
        ovale(70, 73.6, 24, 3.0, rgba("#122A62", 150))
        for x, y, rx, ry in (
            (55.4, 70.4, 6.4, 4.2),
            (86.0, 70.6, 7.4, 4.6),
            (64, 66.0, 10.6, 7.6),
            (77.6, 66.4, 10.4, 7.6),
            (70.6, 64.0, 11.0, 7.4),
        ):
            rocher(x, y, rx, ry, "#D2CEEA", "#8682B2", "#3E3E76", alea)
        for x, l in ((56, 9), (72, 13), (86, 8)):
            courbe(x - l, 73.6, x, 75.6, x + l, 73.6, rgba("#FFFFFF", 170), 0.5)

    def ail(x, y, e, n=4, angle=0.0):
        """Tresse d'ail."""
        with repere(x, y, e, angle):
            ligne(0, -1.6, 0, 2.6 * n, "#C2A872", 0.7)
            for k in range(n):
                for s in (-1, 1):
                    a, b = 1.25 * s, 1.0 + 2.5 * k + 0.6 * (s > 0)
                    remplir(
                        trace(
                            (a - 0.5 * s, b - 1.9),
                            (a + 1.9, b - 0.9, a + 1.5, b + 0.6),
                            (a, b + 1.9, a - 1.5, b + 0.6),
                            (a - 1.9, b - 0.9, a - 0.5 * s, b - 1.9),
                        ),
                        "#FFFDF2",
                    )
                    courbe(a - 0.2, b - 1.2, a + 0.3, b, a, b + 1.1, "#D2A6C2", 0.3)
            for a in (-2.2, 0, 2.2):
                ligne(0, 2.6 * n - 0.6, a * 0.7, 2.6 * n + 2.2, "#E2CE9E", 0.35)

    def maison():
        """Cabane de bois à galerie ; origine au milieu du plancher."""
        for x, y in ((-10.6, 5.6), (-4.0, 3.0), (4.4, 3.0), (11.6, 5.6)):  # pilotis
            remplir(
                rect(x - 0.7, 0, 1.4, y),
                degrade(x - 0.7, 0, x + 0.7, 0, "#3E2436", "#8E5E52"),
            )
        remplir(
            rect(-13.6, -0.4, 27.6, 1.8), degrade(0, -0.4, 0, 1.4, "#C28E6A", "#6E4246")
        )
        mur = rect(-3.0, -15.6, 14.6, 15.2)
        remplir(mur, degrade(-3, 0, 12, 0, "#7E4A42", "#A86A4E", "#C28A5E"))
        with decoupe(mur):
            for k in range(8):
                ligne(
                    -4, -14.2 + 2.0 * k, 13, -14.2 + 2.0 * k, rgba("#4E2A36", 170), 0.3
                )
        halo(4.6, -8.4, 9, 8, "#FFC25E", 130)
        fenetre = rect(1.4, -11.8, 6.4, 7.0)
        remplir(fenetre, degrade(0, -12, 0, -5, "#FFF2AE", "#FFC24E"))
        trait(fenetre, "#FFF2DE", 0.8)
        ligne(4.6, -11.8, 4.6, -4.8, "#FFF2DE", 0.5)
        ligne(1.4, -8.4, 7.8, -8.4, "#FFF2DE", 0.5)
        for x in (-0.6, 8.2):
            remplir(rect(x, -12.0, 1.6, 7.4), "#3E7E6E")
        for k in range(4):  # géraniums
            ovale(2.2 + 1.6 * k, -4.0, 1.0, 0.8, "#E2465E" if k % 2 else "#4E9A5E")
        remplir(rect(1.2, -3.6, 7.0, 0.9), "#6E3E3E")
        remplir(rect(-13.2, -15.6, 1.1, 15.4), "#8E5E52")

    def toit_et_galerie():
        remplir(rect(-13.8, -6.2, 11.0, 0.8), "#D2A27A")
        for k in range(6):
            remplir(rect(-13.0 + 2.0 * k, -5.6, 0.7, 5.4), "#A8725A")
        toit = trace(
            (-16.4, -14.4),
            (-9.0, -24.6),
            (9.6, -24.6),
            (15.0, -14.4),
            (0, -13.2, -16.4, -14.4),
        )
        remplir(toit, degrade(-16, 0, 15, 0, "#4E2640", "#8E3E4E", "#B65E56"))
        with decoupe(toit):
            for i in range(5):
                y = -23.0 + 2.1 * i
                for k in range(20):
                    x = -17 + 1.8 * k + 0.9 * (i % 2)
                    courbe(
                        x, y, x + 0.9, y + 1.5, x + 1.8, y, rgba("#2E1230", 120), 0.35
                    )
        ligne(-9.0, -24.6, 9.6, -24.6, "#E29A7E", 0.7)
        remplir(rect(5.0, -28.4, 3.0, 5.0), degrade(5, 0, 8, 0, "#6E4A62", "#C2A2A8"))
        for k, (dx, dy, r) in enumerate(
            ((0.2, -30.4, 1.4), (1.6, -33.0, 1.9), (0.6, -36.4, 2.5))
        ):
            halo(6.5 + dx, dy, 1.6 * r, 1.4 * r, "#F2F2FF", 170)
        for x, y, n in ((-9.0, -4.4, 2), (-0.4, -13.0, 3), (10.2, -13.0, 3)):
            ail(x, y, 0.82, n)

    def trompettiste():
        """Il joue sans relâche sur la galerie."""
        peau, ombre = "#F6BE96", "#D28A6E"
        remplir(
            trace(
                (-3.0, 0), (-3.6, -7.4, -1.6, -8.2), (1.6, -8.2), (3.6, -7.4, 3.0, 0)
            ),
            "#FFFFFF",
        )
        for s in (-1, 1):  # gilet brodé
            remplir(
                trace(
                    (0.7 * s, -8.0),
                    (2.0 * s, -8.2),
                    (3.7 * s, -7.0, 3.1 * s, 0),
                    (0.9 * s, 0),
                    (1.4 * s, -4.4, 0.7 * s, -8.0),
                ),
                "#A81E36",
            )
            courbe(1.0 * s, -7.6, 1.6 * s, -4.4, 1.2 * s, -0.4, "#FFD25E", 0.36)
        ovale(0, -11.2, 2.8, 3.0, degrade(-3, 0, 3, 0, ombre, peau))
        for s in (-1, 1):  # joues gonflées
            ovale(1.7 * s - 0.4, -10.2, 1.1, 1.0, "#F69A86")
            courbe(
                1.2 * s - 1.1,
                -11.8,
                1.2 * s - 0.4,
                -12.6,
                1.2 * s + 0.3,
                -11.8,
                "#3E2030",
                0.42,
            )
        remplir(
            trace(
                (-3.0, -12.4),
                (-3.2, -15.2, 0, -14.8),
                (3.2, -15.2, 3.0, -12.4),
                (0, -13.4, -3.0, -12.4),
            ),
            "#5E6A56",
        )
        # Trompette pointée vers la rive
        ligne(-0.6, -9.6, -9.0, -11.4, "#FFD23E", 0.8)
        trait(
            trace(
                (-3.0, -10.6),
                (-3.2, -8.0, -5.6, -8.6),
                (-7.0, -9.2, -6.6, -10.8),
                ferme=False,
            ),
            "#E2A21E",
            0.55,
        )
        remplir(
            trace(
                (-8.2, -11.8),
                (-10.4, -12.6, -12.4, -15.0),
                (-13.2, -11.8, -12.0, -9.2),
                (-10.2, -10.6, -8.2, -10.6),
            ),
            degrade(-12, -15, -11, -9, "#FFF2A2", "#FFC22E", "#C27E1E"),
        )
        ovale(-12.6, -12.1, 0.8, 2.9, "#8E5216")
        for x, y in ((-3.6, -10.0), (-5.4, -10.4)):
            ovale(x, y, 0.95, 0.9, peau)
        trait(trace((3.2, -7.0), (2.6, -4.6, -3.4, -9.2), ferme=False), "#FFFFFF", 1.4)

    def note(x, y, e, angle):
        with repere(x, y, e, angle):
            for c, w in (("#2E1A5E", 1.5), ("#FFE27E", 0.7)):
                trait(
                    trace(
                        (-1.4, 2.0), (-1.4, -3.0), (2.6, -4.0), (2.6, 1.2), ferme=False
                    ),
                    c,
                    w,
                )
                for px, py in ((-2.2, 2.2), (1.8, 1.4)):
                    ovale(px, py, 1.3 + 0.3 * (w > 1), 1.0 + 0.3 * (w > 1), c)

    # 1.4 -- Le vampire --------------------------------------------------------

    def rive():
        alea = random.Random(17)
        talus = trace(
            (-1, 70.0),
            (14, 69.0, 27, 74.0),
            (38, 79.0, 40.0, 84.0),
            (42, 89.0, 47, 95),
            (-1, 95),
        )
        remplir(
            trace(
                (-1, 73.0),
                (18, 71.0, 32, 77.0),
                (42, 82.0, 44.0, 88.0),
                (46, 91.0, 52, 95),
                (-1, 95),
            ),
            rgba("#CEDCFF", 90),
        )
        remplir(talus, degrade(0, 69, 0, 93, "#5E8E7E", "#2E5E62", "#1E3E4E"))
        herbes(
            190, (-1, 72, 34, 94), 3.4, ("#7EB292", "#3E7A6E", "#24505A"), alea, 0.15
        )

    def ruine():
        """Ce qui reste du moulin."""
        with repere(5.6, 71.0, 1.0):
            mur = trace(
                (-7, 2),
                (-7, -14.0),
                (-4.6, -15.6),
                (-3.4, -11.6),
                (-0.6, -12.4),
                (0.6, -8.4),
                (3.4, -9.0),
                (4.6, -4.0),
                (7.4, -4.4),
                (8.0, 2),
            )
            moellons(
                mur,
                (-7, -16, 9, 3),
                2.8,
                1.8,
                ("#8E8AB6", "#A8A2CA", "#6E6A9E"),
                "#3E3A6E",
                4,
            )
            remplir(
                trace((-6.6, -14.2), (3.0, -18.0), (3.6, -16.8), (-6.2, -12.8)),
                "#6E4652",
            )
            remplir(
                trace((-2.0, -11.8), (7.0, -15.2), (7.4, -14.2), (-1.6, -10.6)),
                "#543444",
            )
            with repere(9.6, -4.0, 1, 14):  # la roue, de guingois
                for r in (6.2, 4.6):
                    p = QPainterPath()
                    p.addEllipse(QPointF(0, 0), r, r)
                    trait(p, "#6E4652", 0.9)
                for k in range(8):
                    if k != 6:
                        a = math.radians(45 * k)
                        ligne(
                            0, 0, 6.6 * math.cos(a), 6.6 * math.sin(a), "#8E5E5E", 0.7
                        )
                        ligne(
                            6.0 * math.cos(a) - 1.2 * math.sin(a),
                            6.0 * math.sin(a) + 1.2 * math.cos(a),
                            6.0 * math.cos(a) + 1.2 * math.sin(a),
                            6.0 * math.sin(a) - 1.2 * math.cos(a),
                            "#A87A6A",
                            1.0,
                        )

    def membre(points, largeurs, couleur):
        """Bras ou jambe, articulation arrondie."""
        p = ruban(lisser(points, 8), largeurs)
        p.addEllipse(QPointF(*points[0]), largeurs[0], largeurs[0])
        p.setFillRule(Qt.FillRule.WindingFill)
        remplir(p, couleur)

    def opanak(x, y, angle):
        """Chaussure de cuir à la pointe recourbée."""
        with repere(x, y, 1, angle):
            remplir(
                trace(
                    (-2.6, -2.2),
                    (1.4, -2.4),
                    (4.6, -1.8, 6.4, -0.6),
                    (8.4, -0.8, 8.0, -3.4),
                    (9.8, -1.0, 7.4, 0.8),
                    (3.0, 1.4, -2.6, 0.9),
                    (-3.4, -0.6, -2.6, -2.2),
                ),
                degrade(0, -2.4, 0, 1.2, "#D2885A", "#8E4A3A"),
            )
            for k in range(3):
                ligne(
                    0.6 + 1.4 * k, -2.0 + 0.3 * k, 1.0 + 1.4 * k, 0.2, "#5E2A2E", 0.36
                )

    def valise(x, y):
        """Carton bouilli, étiquette au papillon."""
        with repere(x, y, 1, -3):
            trait(
                trace(
                    (-2.6, -10.4),
                    (-2.6, -13.0, 0, -13.0),
                    (2.6, -13.0, 2.6, -10.4),
                    ferme=False,
                ),
                "#4E2432",
                1.0,
            )
            corps = QPainterPath()
            corps.addRoundedRect(QRectF(-7.2, -10.6, 14.4, 10.6), 1.2, 1.2)
            remplir(corps, degrade(-7, 0, 7, 0, "#8E4A3E", "#C27A52", "#D2925E"))
            for px in (-4.8, 4.0):
                remplir(rect(px, -10.6, 1.4, 10.6), "#5E2A36")
            ovale(0, -5.4, 2.7, 2.7, "#FFF2DE")
            with repere(0, -5.2, 0.32):
                chauve_souris(0, 0, 1)

    def cape():
        """Doublure rouge, col dressé."""
        dehors = trace(
            (-3.0, -36.0),
            (-10.0, -34.0, -11.6, -18.0),
            (-13.0, -8.0, -16.0, -1.0),
            (-6.0, 1.6, 2.0, -0.4),
            (6.0, -1.6),
            (8.0, -20.0, 5.6, -35.0),
        )
        remplir(dehors, degrade(-15, 0, 8, 0, "#0E0A26", "#241A4A", "#1A1238"))
        remplir(
            trace(
                (-4.0, -33.0),
                (-7.0, -18.0, -8.6, -1.2),
                (0, 0.6, 5.6, -1.6),
                (7.0, -20.0, 4.6, -34.0),
            ),
            degrade(-8, 0, 6, 0, "#7E0E26", "#C21E3A", "#9E1230"),
        )
        for x in (-4.6, -1.0, 3.0):
            courbe(0.5 * x, -26, 0.9 * x, -12, 1.3 * x, -1.2, rgba("#4E0618", 120), 0.6)

    def vampire():
        """Vieux moustachu en costume serbe, le pied en avant ; origine sous le pied d'appui."""
        peau, ombre, clair = "#C6D6C6", "#86A0A6", "#EAF6E2"
        ovale(-2, 0.4, 13, 1.7, rgba("#0E1E3E", 140))
        cape()
        # Jambes : l'une plie, l'autre teste l'eau du bout de l'orteil
        membre(
            [(-1.4, -17), (-2.4, -9), (-1.6, -2)],
            (3.4, 2.8, 1.9),
            degrade(-5, 0, 2, 0, "#3E3252", "#6E5E86"),
        )
        opanak(-1.6, -1.0, 0)
        ligne(-3.4, -4.4, 0.4, -4.0, "#E2363E", 1.3)
        membre(
            [(1.6, -17), (8.4, -13.4), (13.4, -6.4)],
            (3.4, 2.8, 1.7),
            degrade(1, 0, 13, 0, "#6E5E86", "#A294BA"),
        )
        ligne(11.0, -9.4, 14.0, -7.4, "#E2363E", 1.3)
        opanak(14.6, -5.0, 38)
        # Chemise, gilet et ceinture tissée
        remplir(
            trace(
                (-5.4, -15),
                (-6.2, -27.0, -4.6, -32.4),
                (0, -34.4, 4.6, -32.4),
                (6.0, -27.0, 5.2, -15),
                (0, -13.4, -5.4, -15),
            ),
            "#FFFFFF",
        )
        for s in (-1, 1):
            remplir(
                trace(
                    (1.0 * s, -31.8),
                    (4.4 * s, -33.0),
                    (6.2 * s, -27.0, 5.4 * s, -16),
                    (1.6 * s, -16),
                    (2.6 * s, -24.0, 1.0 * s, -31.8),
                ),
                degrade(-6, 0, 6, 0, "#2E1A3E", "#5E2E4E"),
            )
            trait(
                trace((1.5 * s, -31.0), (3.2 * s, -24.0, 2.2 * s, -17.4), ferme=False),
                "#FFD25E",
                0.6,
            )
            for y in (-28.0, -24.6, -21.2):
                ovale(4.2 * s, y, 0.75, 0.75, "#FFD25E")
        remplir(rect(-5.6, -18.0, 11.0, 3.4), "#C21E3A")
        for k in range(5):
            remplir(
                trace(
                    (-4.6 + 2.2 * k, -17.6),
                    (-3.7 + 2.2 * k, -16.3),
                    (-4.6 + 2.2 * k, -15.0),
                    (-5.5 + 2.2 * k, -16.3),
                ),
                "#FFFFFF" if k % 2 else "#2E6E9E",
            )

    def bras_du_vampire():
        """Une main tient la valise, l'autre relève la cape."""
        peau = "#C6D6C6"
        membre(
            [(-4.8, -30.0), (-9.6, -23.0), (-12.6, -15.0)],
            (2.8, 2.4, 1.6),
            degrade(-13, 0, -3, 0, "#C2BEE2", "#FFFFFF"),
        )
        ovale(-12.9, -13.6, 1.7, 1.6, peau)
        membre(
            [(4.8, -30.0), (9.6, -26.4), (11.6, -31.4)],
            (2.8, 2.3, 1.5),
            degrade(4, 0, 13, 0, "#E6E2F6", "#FFFFFF"),
        )
        remplir(
            trace(
                (10.4, -31.6),
                (10.0, -35.0, 12.0, -35.6),
                (14.4, -35.4, 14.0, -32.4),
                (13.2, -30.6, 10.8, -30.4),
            ),
            peau,
        )
        for x, dx, y in (
            (10.9, -0.9, -37.6),
            (12.0, -0.2, -38.6),
            (13.1, 0.5, -38.2),
            (14.0, 1.2, -36.8),
        ):
            ligne(x, -34.4, x + dx, y, peau, 1.05)
        ligne(10.8, -32.6, 8.8, -34.6, peau, 1.05)

    def tete_de_vampire():
        peau, ombre, clair = "#C6D6C6", "#7E98A2", "#F0FAE8"
        with repere(1.0, -40.2, 1, 5):
            for s in (-1, 1):  # col dressé
                remplir(
                    trace(
                        (0.6 * s, 9.4),
                        (4.0 * s, 8.6),
                        (9.4 * s, 3.0, 9.6 * s, -3.4),
                        (6.6 * s, 2.0, 0.6 * s, 7.0),
                    ),
                    "#C21E3A" if s > 0 else "#1A1238",
                )
            remplir(trace((-2.0, 4), (2.2, 4), (2.6, 9.0), (-2.4, 9.0)), ombre)
            for s in (-1, 1):  # oreilles pointues
                remplir(
                    trace(
                        (4.8 * s, 1.8),
                        (7.4 * s, 0.4, 7.8 * s, -3.6),
                        (5.6 * s, -3.0, 4.8 * s, -1.6),
                    ),
                    peau if s > 0 else ombre,
                )
            ovale(0, 0, 5.6, 6.6, degrade(-6, 0, 6, 0, ombre, peau, clair))
            for s in (-1, 1):
                halo(2.4 * s + 0.4, -0.6, 2.5, 2.3, "#7E5E92", 170)
                ovale(2.3 * s + 0.4, -0.8, 1.5, 1.65, "#FFFFFF")
                ovale(2.3 * s + 1.0, -0.5, 0.82, 0.95, "#C21E3A")
                ovale(2.3 * s + 1.05, -0.5, 0.42, 0.52, "#1A0E1E")
                trait(
                    trace(
                        (0.7 * s + 0.4, -3.7),
                        (2.8 * s + 0.4, -3.5, 4.5 * s + 0.4, -1.8),
                        ferme=False,
                    ),
                    "#5E5A6E",
                    0.85,
                )
            remplir(
                trace((0.6, -0.8), (3.0, 1.8, 1.8, 2.6), (0.2, 3.0, -0.2, 2.2)), ombre
            )
            bouche = trace(
                (-2.4, 4.2),
                (0.4, 3.6, 3.2, 4.2),
                (2.4, 5.8, 0.4, 5.8),
                (-1.6, 5.8, -2.4, 4.2),
            )
            remplir(bouche, "#4E0E1E")
            for px in (-1.3, 2.0):
                remplir(trace((px - 0.5, 4.0), (px + 0.5, 4.0), (px, 6.0)), "#FFFFFF")
            for s in (-1, 1):  # grande moustache grise
                remplir(
                    trace(
                        (0.4, 2.4),
                        (3.6 * s + 0.4, 2.2, 5.0 * s + 0.4, 5.0),
                        (7.4 * s + 0.4, 4.8, 7.4 * s + 0.4, 2.6),
                        (8.6 * s + 0.4, 6.0, 5.2 * s + 0.4, 6.4),
                        (2.6 * s + 0.4, 5.6, 0.4, 3.8),
                    ),
                    "#8E8A9E" if s > 0 else "#6E6A82",
                )
            # Šajkača, le calot serbe
            remplir(
                trace(
                    (-5.9, -2.6),
                    (-6.6, -7.8, -5.2, -10.0),
                    (-1.4, -8.0, 0.6, -8.4),
                    (3.0, -8.6, 6.0, -9.8),
                    (7.2, -6.0, 5.9, -2.6),
                    (0, -5.2, -5.9, -2.6),
                ),
                degrade(-6, 0, 6, 0, "#3E4658", "#6E7A86", "#9EAAAE"),
            )
            trait(
                trace((-4.6, -9.4), (0.6, -5.6, 5.4, -9.2), ferme=False),
                rgba("#2A3044", 200),
                0.5,
            )

    def ondes(x, y):
        """Rides autour de l'orteil."""
        for r in (2.4, 4.6, 7.0):
            p = QPainterPath()
            p.addEllipse(QPointF(x, y), r, 0.3 * r)
            trait(p, rgba("#FFFFFF", 230 - 24 * r), 0.42)

    # 1.5 -- Framboises, frise et drapeau --------------------------------------

    def framboise(x, y, e, angle):
        with repere(x, y, e, angle):
            baie = trace(
                (-2.9, 0), (-3.4, 4.0, 0, 6.6), (3.4, 4.0, 2.9, 0), (0, -1.8, -2.9, 0)
            )
            remplir(baie, "#8E0E32")
            with decoupe(baie):
                for i in range(5):
                    for k in range(5):
                        a, b = -2.9 + 1.45 * k + 0.72 * (i % 2), 0.0 + 1.4 * i
                        ovale(
                            a,
                            b,
                            0.86,
                            0.82,
                            radial(
                                a - 0.25, b - 0.3, 1.1, "#FF9EA8", "#E22E52", "#A81238"
                            ),
                        )
            for k in range(5):
                plume(0, -0.6, 20 + 35 * k + 0, 2.8, 0.62, "#5EA85E")
            ligne(0, -0.8, 0.4, -4.4, "#3E7A4E", 0.6)

    def framboisier():
        branche(
            [(101, 71), (95, 74), (90.6, 79)],
            (0.9, 0.7, 0.4),
            "#1E4E3E",
            "#3E7E4E",
            "#7EB26E",
        )
        for x, y, a, l in (
            (97.6, 73.0, 206, 10.6),
            (95.2, 74.0, 96, 10.0),
            (101, 74.6, 120, 11.0),
            (92.0, 77.4, 168, 9.4),
        ):
            limbe = [
                (0, 0),
                (0.18 * l, -0.24 * l),
                (0.45 * l, -0.33 * l),
                (0.75 * l, -0.2 * l),
                (l, 0),
                (0.75 * l, 0.2 * l),
                (0.45 * l, 0.33 * l),
                (0.18 * l, 0.24 * l),
                (0, 0),
            ]
            with repere(x, y, 1, a):
                remplir(
                    trace(*lisser(limbe, 5)), degrade(0, -3, l, 3, "#2E6E52", "#5EA85E")
                )
                ligne(0, 0, 0.92 * l, 0, "#A2D28E", 0.36)
                for k in range(1, 5):
                    for s in (-1, 1):
                        ligne(
                            0.2 * l * k - 0.4,
                            0,
                            0.2 * l * k + 0.9,
                            0.17 * l * s,
                            rgba("#A2D28E", 170),
                            0.26,
                        )
        for x, y, e, a in (
            (88.4, 80.4, 1.02, 10),
            (95.6, 81.6, 1.12, -8),
            (91.6, 85.6, 0.94, 4),
        ):
            framboise(x, y, e, a)

    def frise():
        """Kilim de Pirot : « bombes » crénelées sur fond rouge."""
        remplir(rect(-1, 92.9, 102, 8), "#C2182E")
        c = 100 / 8
        for k in range(9):
            x = c * k
            for r, coul in (
                (3.2, "#1A1436"),
                (2.6, "#FFFFFF"),
                (1.9, "#1E6E8E"),
                (1.1, "#FFD25E"),
            ):
                m = max(1, round(r / 0.52))
                for i in range(m):  # losange en marches
                    h = r * (i + 1) / m
                    l = 1.35 * r * (1 - i / m)
                    remplir(rect(x - l, 96.5 - h, 2 * l, 2 * h), coul)
            q = x + c / 2
            for s in (-1, 1):
                remplir(
                    trace((q, 96.5), (q + 1.3 * s, 94.4), (q + 1.3 * s, 98.6)),
                    "#FFFFFF",
                )
                remplir(
                    trace(
                        (q + 0.45 * s, 96.5), (q + 1.1 * s, 95.5), (q + 1.1 * s, 97.5)
                    ),
                    "#1A1436",
                )
        for y in (93.3, 99.8):
            for k in range(50):
                remplir(rect(2 * k, y, 1.0, 0.42), "#FFFFFF")
        ligne(-1, 92.9, 101, 92.9, "#FFD25E", 0.6)

    def drapeau():
        """Tricolore aux petites armoiries : aigle à deux têtes couronné."""
        l, h = 18.9, 12.6
        with cadre_drapeau(l, h):
            for k, c in enumerate(("#C6363C", "#0C4076", "#FFFFFF")):
                painter.fillRect(QRectF(0, k * h / 3, l, h / 3 + 0.05), QColor(c))
            with repere(6.75, 0, h / 100):
                ecu = trace(
                    (-18, 34), (18, 34), (18, 64), (18, 82, 0, 84), (-18, 82, -18, 64)
                )
                remplir(ecu, "#C6363C")
                trait(ecu, "#FFFFFF", 1.0)
                for s in (-1, 1):
                    remplir(
                        trace(
                            (0, 46),
                            (3 * s, 38, 6 * s, 36),
                            (9 * s, 36, 9 * s, 39),
                            (6 * s, 41, 6 * s, 45),
                            (15 * s, 40, 16.5 * s, 50),
                            (16 * s, 62, 11 * s, 72),
                            (8 * s, 66, 6 * s, 68),
                            (0, 80),
                        ),
                        "#FFFFFF",
                    )
                    remplir(
                        trace((8.6 * s, 36.6), (12.4 * s, 38.4), (8.4 * s, 39.6)),
                        "#EDB92E",
                    )
                    for y in (50, 57):
                        ligne(9 * s, y, 15 * s, y - 2, "#C2C6D2", 0.9)
                    ligne(6 * s, 72, 10 * s, 77, "#EDB92E", 2.0)
                remplir(trace((-5, 68), (5, 68), (7, 80), (0, 83), (-7, 80)), "#FFFFFF")
                blason = trace(
                    (-7, 48), (7, 48), (7, 60), (7, 67, 0, 68), (-7, 67, -7, 60)
                )
                remplir(blason, "#C6363C")
                remplir(rect(-1.4, 48, 2.8, 19), "#FFFFFF")
                remplir(rect(-7, 55.4, 14, 2.8), "#FFFFFF")
                remplir(
                    trace(
                        (-11, 32), (-17, 20, -9, 17), (0, 12, 9, 17), (17, 20, 11, 32)
                    ),
                    "#EDB92E",
                )
                for px in (-6.5, 0, 6.5):
                    ovale(px, 24, 2.3, 4.4, "#A81E2E")
                remplir(rect(-11, 29, 22, 3.4), "#FFDC7E")
                ovale(0, 11.6, 2.2, 2.2, "#EDB92E")

    # 1.6 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        chauve_souris(43.6, 25.0, 0.8, -12)
        chauve_souris(88.0, 24.0, 0.62, 10)
        monts()
        golubac()
        riviere()
        rocher_drina()
        with repere(71.0, 57.2, 1.0):
            maison()
        with repere(62.6, 57.0, 1.0):
            trompettiste()
        with repere(71.0, 57.2, 1.0):
            toit_et_galerie()
        note(46.6, 38.0, 0.8, -12)
        note(40.6, 33.6, 0.66, 10)
        rive()
        ruine()
        with repere(24.4, 90.0, 1.0):
            vampire()
        valise(11.6, 90.8)
        with repere(24.4, 90.0, 1.0):
            bras_du_vampire()
            tete_de_vampire()
        ondes(45.4, 89.6)
        framboisier()
        assombrir_bords("#0E0A32", 80)
        frise()
        drapeau()
    finally:
        painter.restore()
