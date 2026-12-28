################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.097 – Guernesey                                                          #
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
)


# 1 -- Fonction de création du dessin ------------------------------------------


def draw_guernsey_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    La Petite Chapelle de Guernesey, bâtie de galets, de coquillages et d'éclats
    de faïence, dans la lumière du matin. Au large, Château Cornet garde le port
    de Saint-Pierre ; au premier plan paît une vache guernesiaise, près d'une
    boîte aux lettres bleue et de lys de Guernesey, fleur nationale.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    HORIZON = 47.0
    SOLEIL = (42.0, 36.5)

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
                "#1F66AE",
                "#4591CE",
                "#8CC5E4",
                "#D3E7DA",
                "#FFE6AE",
                "#FFCB80",
            ),
        )
        sx, sy = SOLEIL
        halo(sx, sy, 46, 32, "#FFEBB0", 215)
        for i in range(24):
            a = math.radians(i * 15 + 4)
            d = 0.025 + 0.02 * (i % 3)
            remplir(
                trace(
                    (sx, sy),
                    (sx + 90 * math.cos(a - d), sy + 90 * math.sin(a - d)),
                    (sx + 90 * math.cos(a + d), sy + 90 * math.sin(a + d)),
                ),
                rgba("#FFFBE0", 30),
            )
        halo(sx, sy, 17, 17, "#FFF3C4", 235)
        halo(sx, sy, 7.4, 7.4, "#FFFFFF", 200)
        ovale(sx, sy, 4.6, 4.6, degrade(0, sy - 5, 0, sy + 5, "#FFFFFF", "#FFF6CC"))

        # Cumulus de la Manche
        alea = random.Random(97)
        for cx, cy, l, h, n in (
            (9, 33.4, 15, 5.4, 34),
            (90, 14.6, 14, 5.4, 34),
            (71, 6.4, 7, 1.9, 16),
            (38.5, 10.6, 7, 1.8, 16),
        ):
            liste = []
            for i in range(n if detail else n // 2):
                e = alea.uniform(-1, 1) * (0.55 + 0.45 * (i % 2))
                k = 1 - e * e
                liste.append(
                    (
                        cx + e * l * 0.86,
                        cy - h * k * alea.uniform(0, 0.8),
                        h * (0.16 + 0.3 * k),
                    )
                )
            liste.sort(key=lambda b: b[1] + b[2] * 0.4)
            halo(cx, cy + h * 0.12, l * 1.25, h * 0.3, "#D5E6F6", 235)
            bouffees(liste, "#FFFFFF", "#FFF1D0", "#8FB3DA")
        for x, y, l in ((31, 25.4, 7), (24, 27.2, 9), (78, 29.4, 8), (12, 20.8, 7)):
            halo(x, y, l, 0.55, "#FFFFFF", 200)

    # 1.3 -- Mer, îles et Château Cornet ---------------------------------------

    def mer():
        # Herm et Jéthou à l'horizon
        for pts, c in (
            (
                (
                    (28, 47.2),
                    (33, 45.9),
                    (38, 45.2),
                    (45, 45.4),
                    (52, 46.2),
                    (60, 47.2),
                ),
                "#A9C3CE",
            ),
            (
                ((40, 47.2), (43, 46.2), (45.5, 44.9), (47.5, 45.6), (50, 47.2)),
                "#7FA6B8",
            ),
        ):
            remplir(trace(*lisser(pts, 6)), c)
        remplir(
            rect(-1, HORIZON, 102, 30),
            degrade(
                0, HORIZON, 0, 68, "#FBE9B4", "#8ECBCB", "#459FBE", "#2479A8", "#175A8C"
            ),
        )
        alea = random.Random(12)
        for _ in range(nombre(330)):
            p = alea.random() ** 1.3
            y = HORIZON + 0.5 + p * 18
            x, l = alea.uniform(-3, 60), 0.6 + p * 4 * alea.uniform(0.4, 1.2)
            courbe(
                x - l / 2,
                y,
                x,
                y - 0.25 * p,
                x + l / 2,
                y,
                rgba(
                    alea.choice(("#D9F5EA", "#BFE6E6", "#125A8A", "#0E4A78")),
                    alea.randint(60, 160),
                ),
                0.1 + 0.26 * p,
            )
        for _ in range(nombre(150)):
            p = alea.random()
            y = HORIZON + 0.4 + p * 14
            x, l = SOLEIL[0] + alea.gauss(0, 1.1 + p * 4), alea.uniform(0.3, 1 + p * 2)
            ligne(
                x - l,
                y,
                x + l,
                y,
                rgba(alea.choice(("#FFFFF0", "#FFF3BE", "#FFE59A")), 235 - 80 * p),
                0.14 + 0.24 * p,
            )

    def cornet():
        """Forteresse de granit ocre posée sur son îlot, face au port."""
        alea = random.Random(1204)
        # Reflet et écume
        halo(19, 52.6, 21, 2.6, "#0D4570", 190)
        pierre = lambda x1, x2: degrade(x1, 0, x2, 0, "#7E6A6C", "#B08B72", "#F2C68E")

        def rempart(x1, y1, x2, y2, bas):
            """Pan de rempart et son arase éclairée."""
            chemin = trace((x1, y1), (x2, y2), (x2 + 0.25, bas), (x1 - 0.25, bas))
            remplir(chemin, pierre(x1 - 3, x2 + 1))
            if detail:
                painter.save()
                painter.setClipPath(chemin, Qt.ClipOperation.IntersectClip)
                for _ in range(nombre((x2 - x1) * (bas - y1) * 2.4)):
                    x, y = alea.uniform(x1, x2), alea.uniform(min(y1, y2), bas)
                    painter.fillRect(
                        QRectF(x, y, alea.uniform(0.3, 0.8), 0.24),
                        rgba(alea.choice(("#FFE0AE", "#5B4A58", "#8F7468")), 105),
                    )
                painter.restore()
            ligne(x1, y1, x2, y2, "#FFE6B8", 0.2)

        # Rochers de l'îlot
        haut = [
            (-2, 50.2),
            (1.5, 49.0),
            (5, 48.6),
            (12, 48.2),
            (20, 47.8),
            (28, 47.7),
            (33, 48.2),
            (36, 49.6),
            (38.6, 51.2),
        ]
        crete = []
        for (xa, ya), (xb, yb) in zip(haut, haut[1:]):
            for k in range(6):
                t = k / 6
                crete.append(
                    (xa + (xb - xa) * t, ya + (yb - ya) * t + alea.uniform(-0.35, 0.45))
                )
        remplir(
            trace((-2, 52), *crete, (39.4, 52)),
            degrade(0, 0, 39, 0, "#3A4258", "#5E5662", "#A78270"),
        )
        for _ in range(nombre(90)):
            x = alea.uniform(-1, 37)
            y = alea.uniform(48.8, 51.4)
            remplir(
                trace(
                    (x, y),
                    (x + alea.uniform(0.5, 1.3), y - 0.5),
                    (x + alea.uniform(0.8, 1.6), y + 0.7),
                ),
                rgba(alea.choice(("#2A3148", "#2A3148", "#C79C80", "#8B7270")), 170),
            )
        for _ in range(nombre(60)):
            x = alea.uniform(-1, 40)
            ligne(
                x,
                51.9 + alea.uniform(-0.2, 0.2),
                x + alea.uniform(0.4, 1.6),
                51.9,
                rgba("#F4FFFA", 200),
                0.2,
            )

        # Citadelle haute, logis et mât
        rempart(17.6, 40.6, 29.4, 40.3, 45.4)
        for i in range(5):
            remplir(rect(19 + i * 2.1, 42.0, 0.5, 0.8), "#4A3B4C")
        rempart(28.6, 43.4, 33.6, 44.6, 48.2)
        for x, y, l, h, c in (
            (12.6, 42.0, 4.6, 3.6, "#D9C3B0"),
            (7.2, 43.4, 5.6, 2.8, "#FFF4E2"),
        ):
            remplir(
                rect(x, y, l, h), degrade(x, 0, x + l, 0, mix(c, "#6E6A8C", 0.45), c)
            )
            remplir(
                trace(
                    (x - 0.3, y + 0.1),
                    (x + 0.5, y - 1.5),
                    (x + l - 0.5, y - 1.5),
                    (x + l + 0.3, y + 0.1),
                ),
                "#6C6378",
            )
            ligne(x + 0.5, y - 1.5, x + l - 0.5, y - 1.5, "#FFDDB0", 0.18)
            for i in range(4):
                remplir(rect(x + 0.6 + i * (l - 1) / 4, y + 0.8, 0.5, 0.8), "#4A4560")
        # Enceinte basse, tour ronde et bastion en éperon
        rempart(1.6, 46.2, 11.6, 45.7, 49.4)
        rempart(14, 45.0, 30.6, 44.7, 48.6)
        for x in (3.2, 5.6, 8.0, 17.8, 20.8, 23.8, 26.8):
            remplir(rect(x, 46.6 if x < 12 else 45.9, 0.6, 0.6), "#4A3B4C")
        tour = trace((14.0, 42.8), (18.2, 42.8), (18.5, 48.6), (13.7, 48.6))
        remplir(
            tour, degrade(13.7, 0, 18.5, 0, "#71606A", "#C79E7C", "#FFD79C", "#D5A67E")
        )
        remplir(
            rect(13.7, 42.2, 4.8, 0.9), degrade(13.7, 0, 18.5, 0, "#8A7470", "#FFE2AE")
        )
        remplir(
            trace((10.8, 45.4), (12.6, 45.2), (14.4, 45.7), (14.7, 49.4), (10.4, 49.6)),
            degrade(10.6, 0, 14.6, 0, "#6B5A66", "#E4B689"),
        )
        for x, y, r in (
            (19.8, 48.2, 1.0),
            (22.2, 48.4, 1.2),
            (25.2, 48.0, 1.0),
            (27.6, 47.9, 1.3),
            (31.4, 48.4, 1.1),
            (8.2, 49.2, 0.9),
        ):
            feuillu(x, y, r * 1.4, r * 0.7, "#3C6150", "#6B9455", "#D2D876", alea, 0.45)
        ligne(23.6, 40.4, 23.6, 34.8, "#FFF3DC", 0.2)
        remplir(rect(23.7, 35.0, 3.0, 1.9), "#FFFFFF")
        remplir(rect(24.95, 35.0, 0.5, 1.9), "#E8112D")
        remplir(rect(23.7, 35.7, 3.0, 0.5), "#E8112D")
        remplir(rect(24.4, 35.86, 1.6, 0.18), "#F9DD16")
        remplir(rect(25.11, 35.3, 0.18, 1.3), "#F9DD16")

        # Brise-lames et phare du port
        remplir(
            trace((35, 49.9), (43.4, 50.5), (43.8, 51.7), (35, 51.7)),
            degrade(35, 0, 44, 0, "#6B6270", "#C9A183"),
        )
        ligne(35, 49.9, 43.4, 50.5, "#FFE6B8", 0.18)
        remplir(
            trace((41.0, 50.4), (41.4, 46.3), (42.8, 46.3), (43.2, 50.5)),
            degrade(41, 0, 43.2, 0, "#B9C3D6", "#FFFFFF"),
        )
        remplir(rect(41.2, 45.9, 1.8, 0.5), "#4A5270")
        remplir(rect(41.6, 44.9, 1.0, 1.0), "#FFE79A")
        remplir(trace((41.3, 45.0), (42.1, 44.0), (42.9, 45.0)), "#4A5270")

    def voilier(x, y, e, voile, coque):
        """Petit voilier et son reflet."""
        ovale(x, y + 0.3 * e, 2.6 * e, 0.34 * e, rgba("#0E4A78", 150))
        for h in (0.7, 1.7, 2.7):
            ligne(
                x - 0.9 * e,
                y + h * e,
                x + 1.1 * e,
                y + h * e,
                rgba(voile, 130),
                0.2 * e,
            )
        ligne(x, y - 0.4 * e, x, y - 7.0 * e, "#5F5566", 0.18 * e)
        remplir(
            trace(
                (x + 0.25 * e, y - 6.8 * e),
                (x + 2.2 * e, y - 3.4 * e, x + 2.7 * e, y - 1.1 * e),
                (x + 0.25 * e, y - 1.0 * e),
            ),
            voile,
        )
        remplir(
            trace(
                (x - 0.25 * e, y - 6.0 * e),
                (x - 1.6 * e, y - 3.0 * e, x - 2.0 * e, y - 1.1 * e),
                (x - 0.25 * e, y - 1.0 * e),
            ),
            mix(voile, "#5A6EA8", 0.3),
        )
        remplir(
            trace(
                (x - 2.4 * e, y - 0.7 * e),
                (x + 2.7 * e, y - 0.8 * e),
                (x + 1.7 * e, y + 0.35 * e),
                (x - 1.6 * e, y + 0.35 * e),
            ),
            coque,
        )
        ligne(x - 2.4 * e, y - 0.7 * e, x + 2.7 * e, y - 0.8 * e, "#FFFFFF", 0.22 * e)

    # 1.4 -- Prairie et arbres -------------------------------------------------

    def prairie():
        alea = random.Random(61)
        bord = lisser(
            [
                (-3, 65.4),
                (6, 63.4),
                (17, 62.6),
                (28, 61.4),
                (40, 60.4),
                (62, 60),
                (103, 58),
            ],
            9,
        )
        pre = trace((-3, 103), *bord, (103, 103))
        remplir(
            pre,
            degrade(
                0, 60, 0, 101, "#C9D66C", "#9CC052", "#69A046", "#3F7C3E", "#245A38"
            ),
        )
        painter.save()
        painter.setClipPath(pre, Qt.ClipOperation.IntersectClip)
        for x, y, rx, ry, c, a in (
            (30, 68, 26, 3.4, "#F4EE92", 130),
            (4, 74, 20, 3.2, "#2F6B3C", 90),
            (44, 88, 26, 4.6, "#D9E37A", 70),
            (10, 98, 30, 6.0, "#143E2E", 120),
        ):
            halo(x, y, rx, ry, c, a)
        painter.restore()

        # Murets de granit et ajoncs en fleur
        muret = [(x, y) for x, y in bord if x < 52]
        remplir(ruban(muret, (1.35, 1.25, 1.1), -1, 1.1), "#4E4C58")
        teintes = [
            mix(c, "#FFFFFF", k)
            for c in ("#8D8792", "#B09F98", "#D6BF9F", "#776F80")
            for k in (0, 0.16)
        ]
        for rang in range(3):
            x = -3.0
            while x < 52:
                l = alea.uniform(0.8, 1.9)
                y = (
                    min(muret, key=lambda m: abs(m[0] - x - l / 2))[1]
                    + 0.62
                    - rang * 0.84
                )
                painter.setBrush(alea.choice(teintes))
                painter.drawRoundedRect(
                    QRectF(x, y - alea.uniform(0, 0.12), l - 0.12, 0.74), 0.28, 0.28
                )
                x += l
        trait(
            trace(*((x, y - 1.1) for x, y in muret), ferme=False),
            rgba("#FFF0C8", 150),
            0.2,
        )
        for x, y, r in (
            (3.5, 63.4, 2.2),
            (9.0, 62.8, 1.5),
            (24.6, 61.4, 1.7),
            (30.4, 60.8, 2.3),
            (35.2, 60.6, 1.6),
        ):
            feuillu(
                x, y, r * 1.35, r * 0.85, "#2E5C38", "#5F8E3C", "#FFD94A", alea, 0.7
            )

    def jonquilles():
        """Touffe de jonquilles au pied du frêne."""
        alea = random.Random(14)
        fleurs = [
            (alea.uniform(77.5, 90), alea.uniform(70, 75.5)) for _ in range(nombre(24))
        ]
        for x, y in sorted(fleurs, key=lambda q: q[1]):
            e = 0.5 + (y - 70) * 0.05
            for dx in (-0.7, 0.1, 0.8):
                courbe(
                    x,
                    y + 2.4 * e,
                    x + dx * 0.3,
                    y + 1.0 * e,
                    x + dx,
                    y + 0.3 * e,
                    "#2F7046" if dx < 0 else "#6BA648",
                    0.3 * e,
                )
            for k in range(6 if detail else 1):
                a = k * math.pi / 3
                ovale(
                    x + 0.62 * e * math.cos(a),
                    y + 0.56 * e * math.sin(a),
                    0.46 * e,
                    0.4 * e,
                    "#FFE45C" if k % 2 else "#FFF08E",
                )
            ovale(x, y, 0.42 * e, 0.38 * e, "#F2992E")

    def vache_au_loin(x, y, e, sens):
        """Silhouette d'une vache qui broute."""
        painter.save()
        painter.translate(x, y)
        painter.scale(e * sens, e)
        halo(0, 0, 6, 0.9, "#1F5434", 170)
        for px, c in (
            (-2.4, "#8C5130"),
            (2.6, "#8C5130"),
            (-3.2, "#CF8A45"),
            (3.4, "#CF8A45"),
        ):
            ligne(px, -3, px, -1.6, c, 0.8)
            ligne(px, -1.5, px, -0.2, "#FFF8EA", 0.6)
        remplir(
            trace(
                (-4, -7),
                (-1, -6.6, 2, -7.2),
                (4.8, -7.2, 4.8, -4.4),
                (4.4, -2.4, 0, -2.2),
                (-4, -2, -4.8, -3.6),
                (-6.4, -2.4, -7, -0.6),
                (-8.4, -0.4, -8.2, -1.6),
                (-6.8, -5.4, -4, -7),
            ),
            degrade(0, -7.4, 0, -1.6, "#FFD796", "#D08C47", "#9A5B34"),
        )
        remplir(
            trace(
                (-1.6, -6.7),
                (0.8, -6.9),
                (0.6, -4.4, 1.2, -2.4),
                (-1.4, -2.4, -0.8, -4.6, -1.6, -6.7),
            ),
            "#FFF8EA",
        )
        ligne(4.7, -6.6, 5.0, -3, "#8C5130", 0.3)
        painter.restore()

    def allee():
        """Dalles irrégulières menant du perron vers nous."""
        gauche = lisser([(72.4, 92.4), (67, 94.4), (59, 97), (50, 103)], 7)
        droite = lisser([(84.4, 89.4), (83.6, 94), (79, 98), (73, 104)], 7)
        n = len(gauche) - 1

        def f(s, t):
            i = min(n - 1, int(t))
            k = t - i
            (ax, ay), (bx, by) = gauche[i], gauche[i + 1]
            (cx, cy), (dx, dy) = droite[i], droite[i + 1]
            x1, y1, x2, y2 = (
                ax + (bx - ax) * k,
                ay + (by - ay) * k,
                cx + (dx - cx) * k,
                cy + (dy - cy) * k,
            )
            return x1 + (x2 - x1) * s / 12, y1 + (y2 - y1) * s / 12

        chemin = trace(*gauche, *droite[::-1])
        remplir(chemin, "#6E6A5A")
        dalles = faience(("#FBEBCF", 6), ("#EBD3B0", 5), ("#DDBFA6", 3), ("#CDB4AE", 2))
        mosaique(f, 0, 12, 0, n, dalles, 71, 2.2)
        remplir(
            chemin, degrade(66, 90, 66, 102, rgba("#FFDC98", 80), rgba("#7A5A5A", 60))
        )
        cordon(gauche, 0.7, 72, 0.9)
        cordon(droite, 0.7, 73, 0.7)

    def armeries():
        """Coussins d'œillets marins au bord de l'allée."""
        alea = random.Random(33)
        for x, y, e in (
            (64.5, 93.6, 0.7),
            (55.4, 95.8, 0.95),
            (45.6, 98.6, 1.15),
            (38.4, 100.6, 1.2),
        ):
            for _ in range(nombre(46)):
                a = math.radians(alea.uniform(-165, -15))
                l = alea.uniform(1.0, 2.6) * e
                courbe(
                    x + alea.uniform(-1, 1) * e,
                    y,
                    x + l * 0.6 * math.cos(a),
                    y + l * 0.7 * math.sin(a),
                    x + l * 1.5 * math.cos(a),
                    y + l * math.sin(a),
                    alea.choice(("#1F5A3C", "#3B8048", "#7FB04A")),
                    0.2 * e,
                )
            for i in range(7):
                a = math.radians(-158 + i * 22 + alea.uniform(-6, 6))
                l = alea.uniform(3.4, 5.0) * e
                fx, fy = x + l * 0.8 * math.cos(a), y + l * math.sin(a)
                courbe(
                    x,
                    y,
                    x + l * 0.3 * math.cos(a),
                    y + l * 0.6 * math.sin(a),
                    fx,
                    fy,
                    "#6FA84C",
                    0.18 * e,
                )
                ovale(fx, fy, 0.95 * e, 0.84 * e, "#CF5088")
                for k in range(16 if detail else 3):
                    b, d = k * 2.4, math.sqrt((k + 0.5) / 16) * 0.86 * e
                    px, py = fx + d * math.cos(b), fy + d * math.sin(b) * 0.86
                    ovale(
                        px,
                        py,
                        0.19 * e,
                        0.17 * e,
                        "#FFD3E4" if py < fy - 0.1 * e else "#F593BC",
                    )

    def herbes():
        """Herbe, trèfle et pâquerettes, de plus en plus grands vers nous."""
        alea = random.Random(18)
        for _ in range(nombre(900)):
            p = alea.random() ** 0.8
            x, y = alea.uniform(-1, 101), 65.5 + p * 36
            h = 0.5 + 2.0 * p * alea.uniform(0.6, 1.3)
            courbe(
                x,
                y,
                x + alea.uniform(-0.2, 0.2) * h,
                y - h * 0.6,
                x + alea.uniform(-0.5, 0.5) * h,
                y - h,
                rgba(
                    alea.choice(
                        ("#D8E57C", "#A9CB58", "#2F6E3C", "#1F5434", "#7DB04A")
                    ),
                    200,
                ),
                0.1 + 0.16 * p,
            )
        for _ in range(nombre(170)):
            p = alea.random()
            x, y = alea.uniform(-1, 101), 66 + p * 35
            r = 0.16 + 0.34 * p
            c = alea.choice(("#FFFFFF", "#FFFFFF", "#FFD84A", "#F6A9C6"))
            if p > 0.45 and c == "#FFFFFF" and detail:
                for k in range(6):
                    a = k * math.pi / 3
                    ovale(
                        x + r * 0.8 * math.cos(a),
                        y + r * 0.55 * math.sin(a),
                        r * 0.42,
                        r * 0.34,
                        c,
                    )
                ovale(x, y, r * 0.42, r * 0.34, "#FFC93A")
            else:
                ovale(x, y, r, r * 0.75, c)

    def frondaison(boules, tons, alea, finesse=1.0):
        """Couronne d'arbre : masses bosselées, puis feuilles tournées vers le jour."""
        masses = []
        for x, y, r in boules:
            lobes = [(x, y, r * 0.8)]
            for i in range(5):
                a = i * 1.257 + alea.uniform(-0.4, 0.4)
                lobes.append(
                    (
                        x + r * 0.56 * math.cos(a),
                        y + r * 0.46 * math.sin(a),
                        r * alea.uniform(0.44, 0.62),
                    )
                )
            for lx, ly, lr in lobes:
                ovale(lx, ly, lr, lr * 0.9, tons[0])
            masses.append((x, y, r, lobes))
        for x, y, r, lobes in masses:
            ux, uy = vers_soleil(x, y)
            lots = [QPainterPath() for _ in tons]
            for _ in range(nombre(r * r * 13 / finesse)):
                lx, ly, lr = alea.choice(lobes)
                a, d = alea.uniform(0, 2 * math.pi), math.sqrt(alea.random()) * 1.12
                px, py = lx + d * lr * math.cos(a), ly + d * lr * math.sin(a) * 0.9
                dx, dy = (px - x) / r, (py - y) / r
                v = (
                    0.47
                    + 0.44 * (dx * ux * 0.8 - dy * 0.75)
                    + alea.uniform(-0.15, 0.15)
                )
                lot = lots[max(0, min(len(tons) - 1, int(v * len(tons))))]
                b, l = (
                    math.atan2(dy, dx) + alea.uniform(-0.9, 0.9),
                    alea.uniform(0.25, 0.55) * finesse,
                )
                lot.moveTo(px, py)
                lot.lineTo(px + l * math.cos(b), py + l * math.sin(b) * 0.8 + 0.12)
            for lot, ton in zip(lots, tons):
                trait(lot, ton, 0.36 * finesse)

    def arbres():
        alea = random.Random(29)
        lointain = [
            (
                71 + i * 2.3,
                57.6 - 2.4 * math.sin(i * 0.9) ** 2 + alea.uniform(-0.8, 0.8),
                alea.uniform(2.2, 3.4),
            )
            for i in range(14)
        ]
        frondaison(
            lointain, ("#5E9688", "#74A98C", "#9CC394", "#C9D99A", "#EDEDB4"), alea
        )

        halo(92, 76, 15, 3.0, "#1F5434", 190)
        # Grand frêne derrière la chapelle : tronc, charpentières, couronne aérée
        charpente = (
            (
                [(90.6, 76), (89.8, 66), (89.4, 54), (88.6, 40), (88, 28)],
                (2.0, 1.45, 1.2, 0.8, 0.3),
            ),
            ([(89.6, 60), (94.6, 50), (98.6, 38)], (1.0, 0.8, 0.3)),
            ([(89.4, 56), (83.4, 48), (80, 38)], (0.9, 0.7, 0.25)),
            ([(88.8, 44), (93.6, 34), (95, 26)], (0.7, 0.5, 0.2)),
            ([(88.6, 42), (84.4, 33), (83.6, 26)], (0.6, 0.45, 0.2)),
        )
        sombres = ("#123F38", "#1B5443", "#2B6E48", "#4C9150", "#8DBB55")
        clairs = ("#1B5443", "#2F774A", "#5A9F50", "#A3C957", "#E9E98A")
        frondaison(
            [
                (96, 30, 5.4),
                (84, 34, 5),
                (91, 45, 6),
                (99, 46, 5),
                (82, 47, 4.6),
                (89, 28, 5),
                (95, 56, 5),
            ],
            sombres,
            alea,
            1.1,
        )
        for pts, larg in reversed(
            charpente
        ):  # le tronc couvre la naissance des branches
            axe = lisser(pts, 8)
            remplir(ruban(axe, larg), "#43343C")
            remplir(ruban(axe, larg, -0.15, 0.95), "#8B6A55")
            remplir(ruban(axe, larg, 0.45, 0.95), "#D9AE82")
        frondaison(
            [
                (90.4, 19.6, 3.4),
                (85.2, 22.4, 3.4),
                (95.8, 21.6, 3.8),
                (100, 26, 3.6),
                (81.2, 27.6, 3.3),
                (87.6, 27.4, 3.0),
                (93.0, 29.0, 3.0),
                (78.2, 33.6, 3.0),
                (98, 34.6, 3.8),
                (84.6, 36.2, 3.0),
                (91.4, 38.4, 3.6),
                (77.4, 40.2, 2.9),
                (82.0, 42.6, 3.0),
                (99.6, 43.4, 3.6),
                (87.4, 46.6, 2.9),
                (95.0, 47.8, 3.4),
                (78.6, 47.4, 2.8),
                (83.6, 52.4, 2.9),
                (100, 53.6, 3.6),
                (93.6, 55.4, 3.0),
                (79.8, 53.8, 2.4),
                (97.4, 60.6, 3.0),
            ],
            clairs,
            alea,
        )
        for _ in range(nombre(26)):  # herbe au pied du tronc
            x, h = alea.uniform(87.4, 93.8), alea.uniform(0.8, 2.3)
            courbe(
                x,
                77.0,
                x,
                77.0 - h * 0.6,
                x + alea.uniform(-0.5, 0.5),
                77.0 - h,
                alea.choice(("#3F7C3E", "#6BA648", "#A9CB58")),
                0.22,
            )
        # Haie fleurie au pied du talus
        for i in range(9):
            x, y = 77 + i * 3.1, 66.4 - i * 0.12 + alea.uniform(-0.4, 0.4)
            frondaison(
                [(x, y, 2.1)],
                ("#174B3C", "#25674A", "#418A4C", "#83B653", "#D2DE78"),
                alea,
                0.8,
            )
            for _ in range(nombre(7)):
                ovale(
                    x + alea.uniform(-1.8, 1.8),
                    y + alea.uniform(-1.4, 1.2),
                    0.3,
                    0.36,
                    alea.choice(("#E23D6D", "#FF87A8", "#B3245E")),
                )

    # 1.5 -- Petite Chapelle : perspective et matériaux ------------------------

    COS, SIN = math.cos(math.pi / 6), math.sin(math.pi / 6)
    OEIL = (-75.6, -94.9)  # position du spectateur (largeur, profondeur)

    def proj(u, w, v):
        """Repère de la chapelle (largeur, profondeur, hauteur) vers l'image."""
        x, z = 18 + u * COS - w * SIN, 120 + u * SIN + w * COS
        return 50 + 120 * x / z, HORIZON + 120 * (39 - v) / z

    def frontal(w):
        """Plan d'un mur parallèle à la façade, à la profondeur w."""
        return lambda s, t: proj(s, w, t)

    def flanc(u):
        """Plan d'un mur du côté gauche ; s croît vers le fond."""
        return lambda s, t: proj(u, s, t)

    def pan(f, *points):
        """Contour donné dans le plan d'un mur."""
        return trace(*(f(*p) for p in points))

    def carre(s0, s1, t0, t1):
        return (s0, t0), (s1, t0), (s1, t1), (s0, t1)

    def dalle(u0, u1, w0, w1, v):
        """Surface horizontale à la hauteur v."""
        return trace(proj(u0, w0, v), proj(u1, w0, v), proj(u1, w1, v), proj(u0, w1, v))

    def baie(s0, s1, bas, naissance, haut, ronde=False):
        """Contour d'une baie en arc brisé ou en plein cintre."""
        d, h = (s1 - s0) / 2, haut - naissance
        arc = []
        for i in range(9):
            k = i / 8
            if ronde:
                a = k * math.pi / 2
                arc.append((d * (1 - math.cos(a)), naissance + h * math.sin(a)))
            else:
                arc.append(
                    (
                        d * (0.16 * k * (1 - k) + k * k),
                        naissance + h * (1.5 * k * (1 - k) + k * k),
                    )
                )
        return [
            (s0, bas),
            *((s0 + x, t) for x, t in arc),
            *((s1 - x, t) for x, t in arc[-2::-1]),
            (s1, bas),
        ]

    tirage = random.Random(1914)

    def faience(*lots):
        """Éclats d'une palette, chaque couleur étant déclinée selon son poids."""
        return [
            mix(c, tirage.choice(("#FFFFFF", "#23264E")), tirage.uniform(0, 0.22))
            for c, poids in lots
            for _ in range(poids)
        ]

    BLEUS = faience(
        ("#F6F3EA", 8),
        ("#2B62BC", 6),
        ("#6C9FE0", 5),
        ("#1B3F8E", 4),
        ("#A6C8EE", 4),
        ("#EFC85A", 1),
    )
    MELES = faience(
        ("#F3EADA", 8),
        ("#3A6DBC", 5),
        ("#8CB4E2", 4),
        ("#DE8F90", 3),
        ("#6BA87C", 3),
        ("#EBC458", 2),
        ("#BC5440", 2),
        ("#CDBBA6", 3),
    )
    VERTS = faience(
        ("#FBF5E8", 9),
        ("#F2A39C", 4),
        ("#6FBA84", 4),
        ("#9CC4F2", 5),
        ("#F3CB58", 3),
        ("#DF7450", 2),
        ("#3F7CCB", 4),
        ("#CDB6E6", 2),
    )
    GALETS = (
        "#FBF1E0",
        "#EEDCC6",
        "#E0CDBB",
        "#CDBDB8",
        "#F7EFE8",
        "#DDBD9E",
        "#B9AAB0",
        "#E8C6AE",
    )

    def mosaique(f, s0, s1, t0, t1, teintes, graine, pas=1.0, libre=None):
        """Éclats scellés en rangs irréguliers ; libre(s, t) réserve les baies."""
        alea = random.Random(graine)
        fin = densite > 0.75
        pas = pas / max(0.4, densite) ** 0.55
        n, m = max(1, round((s1 - s0) / pas)), max(1, round((t1 - t0) / pas))
        ds, dt = (s1 - s0) / n, (t1 - t0) / m
        coins = [
            [
                f(
                    s0 + (i + (alea.uniform(-0.27, 0.27) if 0 < i < n else 0)) * ds,
                    t0 + (j + (alea.uniform(-0.27, 0.27) if 0 < j < m else 0)) * dt,
                )
                for i in range(n + 1)
            ]
            for j in range(m + 1)
        ]
        for j in range(m):
            i = 0
            while i < n:
                l = 2 if i < n - 1 and alea.random() < 0.2 else 1
                if libre is None or libre(s0 + (i + l / 2) * ds, t0 + (j + 0.5) * dt):
                    p = (
                        coins[j][i],
                        coins[j][i + l],
                        coins[j + 1][i + l],
                        coins[j + 1][i],
                    )
                    cx, cy = sum(x for x, _ in p) / 4, sum(y for _, y in p) / 4
                    painter.setBrush(alea.choice(teintes))
                    painter.drawPolygon(
                        QPolygonF(
                            [
                                QPointF(cx + (x - cx) * 0.87, cy + (y - cy) * 0.87)
                                for x, y in p
                            ]
                        )
                    )
                    v = alea.random()
                    if fin and v < 0.09:  # reflet d'émail
                        ovale(
                            cx - 0.12 * pas,
                            cy - 0.16 * pas,
                            0.2 * pas,
                            0.12 * pas,
                            rgba("#FFFFFF", 180),
                        )
                    elif fin and v < 0.2:  # reste de décor peint
                        c = rgba(alea.choice(("#2B62BC", "#1B3F8E", "#C9472F")), 150)
                        ligne(
                            cx - 0.22 * pas,
                            cy + 0.1 * pas,
                            cx + 0.2 * pas,
                            cy - 0.06 * pas,
                            c,
                            0.1,
                        )
                i += l

    def mur(
        f, s0, s1, t0, t1, teintes, graine, jour, contour=None, pas=1.0, libre=None
    ):
        """Mur de mosaïque : mortier, éclats, puis soleil ou ombre."""
        chemin = contour or pan(f, *carre(s0, s1, t0, t1))
        remplir(chemin, "#8B8490")
        painter.save()
        painter.setClipPath(chemin, Qt.ClipOperation.IntersectClip)
        mosaique(f, s0, s1, t0, t1, teintes, graine, pas, libre)
        painter.restore()
        zone = chemin.boundingRect()
        haut, bas = (
            (("#FFE0A0", 64), ("#FFB060", 34))
            if jour
            else (("#2A3A9A", 24), ("#221F5A", 92))
        )
        remplir(
            chemin, degrade(0, zone.top(), 0, zone.bottom(), rgba(*haut), rgba(*bas))
        )

    def galet(x, y, r, jour, alea):
        ovale(
            x, y, r, r * 0.84, mix("#4B4A72", alea.choice(GALETS), 0.28 + 0.72 * jour)
        )
        if detail and r > 0.3:
            ovale(
                x - 0.26 * r,
                y - 0.3 * r,
                0.42 * r,
                0.3 * r,
                rgba("#FFFFFF", 40 + 130 * jour),
            )

    def cordon(points, r, graine, jour):
        """Rang de galets le long d'une ligne brisée, en coordonnées d'image."""
        alea = random.Random(graine)
        reste = 0.0
        for (xa, ya), (xb, yb) in zip(points, points[1:]):
            d = math.hypot(xb - xa, yb - ya)
            while reste < d:
                k = reste / d
                galet(
                    xa + (xb - xa) * k,
                    ya + (yb - ya) * k,
                    r * alea.uniform(0.85, 1.15),
                    jour,
                    alea,
                )
                reste += 1.7 * r
            reste -= d

    def cone(cu, cw, r, v0, v1, graine, pas=0.92, pans=False):
        """Pinacle ou flèche à pans, couverts de galets en rangs serrés."""
        alea = random.Random(graine)
        face = math.atan2(OEIL[1] - cw, OEIL[0] - cu)

        def point(a, k):
            q = r * k
            if pans:
                q *= 0.924 / math.cos(a - round(a * 4 / math.pi) * math.pi / 4)
            return proj(
                cu + q * math.cos(a), cw + q * math.sin(a), v0 + (v1 - v0) * (1 - k)
            )

        base = [point(face + i * 0.15, 1) for i in range(-10, 11)]
        remplir(trace(*base, point(face, 0)), "#69647A")
        pas = pas / max(0.4, densite) ** 0.55
        rangs = max(4, round(math.hypot(v1 - v0, r) / (pas * 0.8)))
        for j in range(rangs):
            k = 1 - j / rangs
            n = max(2, round(2.9 * r * k / pas))
            for i in range(n + 1 - j % 2):
                a = face - 1.45 + 2.9 * (i + 0.5 * (j % 2)) / n
                b = round(a * 4 / math.pi) * math.pi / 4 if pans else a
                jour = 0.5 - 0.5 * (math.cos(b) * COS - math.sin(b) * SIN)
                x, y = point(a + alea.uniform(-0.04, 0.04), k)
                l = pas * (0.27 + 0.25 * math.cos(a - face)) * alea.uniform(0.82, 1.16)
                galet(x, y + alea.uniform(-0.08, 0.08), l, jour, alea)

    def fenetre(f, contour, cadre, treillis=True):
        """Baie à petits losanges, cernée de faïence, où luit un cierge."""
        chemin = pan(f, *contour)
        trait(chemin, "#4A4663", 1.25)
        trait(chemin, cadre, 0.85)
        zone = chemin.boundingRect()
        remplir(
            chemin,
            degrade(0, zone.top(), 0, zone.bottom(), "#1C2448", "#4A3A5C", "#F0A654"),
        )
        if detail and treillis:
            painter.save()
            painter.setClipPath(chemin, Qt.ClipOperation.IntersectClip)
            s0, t0, s1 = *contour[0], contour[-1][0]
            haut = max(t for _, t in contour)
            k = s0 - (haut - t0)
            while k < s1:
                for a, b in ((t0, haut), (haut, t0)):
                    ligne(*f(k, a), *f(k + haut - t0, b), rgba("#E6EDF6", 170), 0.12)
                k += 1.05
            painter.restore()

    def disque(f, s, t, r):
        return pan(
            f,
            *(
                (s + r * math.cos(i * math.pi / 10), t + r * math.sin(i * math.pi / 10))
                for i in range(20)
            ),
        )

    def assiette(f, s, t, r, couleur):
        """Assiette entière scellée dans le mur, à décor de fleur."""
        remplir(disque(f, s, t, r * 1.16), "#4F4A66")
        remplir(disque(f, s, t, r), "#FCF8EE")
        trait(disque(f, s, t, r * 0.78), couleur, r * 0.2)
        if detail:
            for k in range(6):
                a = k * math.pi / 3
                remplir(
                    disque(
                        f,
                        s + r * 0.34 * math.cos(a),
                        t + r * 0.34 * math.sin(a),
                        r * 0.17,
                    ),
                    couleur,
                )
        remplir(disque(f, s, t, r * 0.17), "#EDB94A")

    def coquille(f, s, t, r):
        """Coquille Saint-Jacques scellée dans le mortier."""
        eventail = [
            (s + r * math.sin(a), t + r * 1.12 * math.cos(a))
            for a in (math.radians(-104 + i * 13) for i in range(17))
        ]
        pied = (
            (s + r * 0.42, t - r * 0.72),
            (s + r * 0.42, t - r),
            (s - r * 0.42, t - r),
            (s - r * 0.42, t - r * 0.72),
        )
        chemin = pan(f, *eventail, *pied)
        trait(chemin, "#4F4A66", 0.42)
        (_, haut), (_, bas) = f(s, t + r), f(s, t - r)
        remplir(chemin, degrade(0, haut, 0, bas, "#FFF6E6", "#FFC9A8", "#E88E78"))
        for i in range(1, 16, 2):
            ligne(*f(s, t - r * 0.72), *f(*eventail[i]), rgba("#B4584E", 190), 0.13)

    # 1.6 -- Petite Chapelle : nef et chapelle ronde ---------------------------

    def contrefort(cw, graine):
        """Pilier du flanc gauche, coiffé d'un pinacle de galets."""
        mur(flanc(-15.4), cw - 1.7, cw + 1.7, 0, 21, MELES, graine, True)
        mur(frontal(cw - 1.7), -15.4, -13, 0, 21, BLEUS, graine + 1, False)
        cone(-14.2, cw, 2.7, 21, 32.5, graine + 2)

    def pignon(cw, graine):
        """Petit pignon transversal, son toit de plomb et sa fenêtre."""
        remplir(
            trace(
                proj(-13.8, cw - 5.8, 16.4),
                proj(-13.8, cw, 28.8),
                proj(-4.0, cw, 28.8),
                proj(-12.8, cw - 4.4, 19.2),
            ),
            degrade(*proj(-13, cw - 5, 17), *proj(-6, cw, 29), "#465070", "#7C80A0"),
        )
        ligne(*proj(-13.8, cw, 28.8), *proj(-4.0, cw, 28.8), rgba("#FFE6BC", 170), 0.2)
        f = flanc(-13.8)
        contour = ((cw - 5, 0), (cw - 5, 17), (cw, 28), (cw + 5, 17), (cw + 5, 0))
        mur(f, cw - 5, cw + 5, 0, 28, MELES, graine, True, pan(f, *contour))
        fenetre(f, baie(cw - 1.7, cw + 1.7, 7, 14, 17), "#E58FA6")
        assiette(f, cw, 22, 1.5, "#3A6DBC")
        cordon([f(*p) for p in contour[1:4]], 0.42, graine, 0.95)

    def nef():
        cone(13, 45, 3.0, 22, 38, 11)
        toit = trace(
            proj(-14, 25, 18.4),
            proj(-14, 55.5, 18.4),
            proj(-3, 55.5, 32),
            proj(1, 55, 33),
            proj(1, 25, 33),
        )
        remplir(
            toit, degrade(47.5, 51, 40, 64, "#FFE3B4", "#B5A9B4", "#6A708E", "#4C5472")
        )
        for w in (33, 41, 49):
            ligne(*proj(-14, w, 18.4), *proj(0, w, 33), rgba("#3C4260", 110), 0.16)
        ligne(*proj(0, 25, 33), *proj(0, 55, 33), "#FFF0CC", 0.3)
        contrefort(53.4, 13)
        pignon(46.8, 16)
        contrefort(40.2, 19)
        pignon(33.6, 22)

    def rotonde():
        """Chapelle latérale ronde, au toit de plomb conique."""
        cu, cw, r = -14.6, 20.6, 7.0
        face = math.atan2(OEIL[1] - cw, OEIL[0] - cu)

        def f(s, t, k=1.0):
            a = face + s / r
            return proj(cu + r * k * math.cos(a), cw + r * k * math.sin(a), t)

        cotes = [-10.6 + i * 1.06 for i in range(21)]
        contour = trace(*(f(s, 0) for s in cotes), *(f(s, 15) for s in cotes[::-1]))
        mur(
            f,
            -10.6,
            10.6,
            0,
            15,
            MELES,
            25,
            True,
            contour,
            libre=lambda s, t: s < 7 and not (-4.8 < s < -1.4 and 4 < t < 11),
        )
        zone = contour.boundingRect()
        remplir(
            contour,
            degrade(
                zone.left(),
                0,
                zone.right(),
                0,
                rgba("#FFE0A0", 90),
                rgba("#FFE0A0", 0),
                rgba("#221F52", 60),
                rgba("#221F52", 150),
            ),
        )
        fenetre(f, baie(-4.8, -1.4, 3.6, 9, 11.6, True), "#8CB4E2")
        cordon([f(s, 1.0) for s in cotes], 0.5, 26, 0.6)
        toit = trace(*(f(s, 14.4, 1.14) for s in cotes), proj(cu + 1.6, cw + 0.4, 25.4))
        remplir(
            toit,
            degrade(
                zone.left() - 1,
                0,
                zone.right() + 1,
                0,
                "#FFE3B4",
                "#A7A2B4",
                "#626A88",
                "#3A4160",
            ),
        )
        for i in (4, 9, 14):
            ligne(
                *f(cotes[i], 14.4, 1.14),
                *proj(cu + 1.6, cw + 0.4, 25.4),
                rgba("#2E3554", 120),
                0.16,
            )
        trait(trace(*(f(s, 14.2, 1.14) for s in cotes), ferme=False), "#2E3554", 0.42)

    # 1.7 -- Petite Chapelle : clocher et flèche -------------------------------

    def corniche(d, w0, w1, v):
        """Bandeau sombre d'où pend un rang de coquillages."""
        for f, s0, s1, c in (
            (flanc(-d), w0, w1, "#8E7F86"),
            (frontal(w0), -d, d, "#454565"),
        ):
            remplir(pan(f, *carre(s0, s1, v, v + 1.2)), c)
            (xa, ya), (xb, yb) = f(s0, v + 1.2), f(s1, v + 1.2)
            ligne(xa, ya, xb, yb, "#FFE9C4" if c == "#8E7F86" else "#9A98B8", 0.22)
            n = round((s1 - s0) / (0.95 / max(0.5, densite) ** 0.5))
            for i in range(n + 1):
                x, y = f(s0 + (s1 - s0) * i / n, v - 0.35)
                ovale(x, y, 0.36, 0.56, "#FFF8E8" if c == "#8E7F86" else "#DCE1F0")

    def pyramidion(u, w, clair, sombre):
        """Petit pinacle de couleur posé à l'angle du clocher."""
        (x, y), (_, haut) = proj(u, w, 57.2), proj(u, w, 62.6)
        remplir(trace((x - 1.05, y), (x, haut), (x + 0.1, y + 0.2)), clair)
        remplir(trace((x + 0.1, y + 0.2), (x, haut), (x + 1.05, y)), sombre)
        for k in (0.25, 0.5, 0.75):
            l, v = 1.0 * (1 - k), y + (haut - y) * k
            courbe(x - l, v, x, v + 0.3, x + l, v, rgba("#FFFFFF", 150), 0.14)
        ovale(x, haut, 0.34, 0.34, "#FFF6E0")

    def clocher():
        f, g = flanc(-8), frontal(8)
        mur(f, 8, 24, 13, 41, MELES, 31, True)
        mur(
            g,
            -8,
            8,
            22,
            41,
            BLEUS,
            32,
            False,
            pas=0.9,
            libre=lambda s, t: abs(s) > 3.4 or t > 36,
        )
        # Étage bas : baies jumelles sous leur éventail, panneaux fleuris
        fenetre(f, baie(14, 18, 22, 29.6, 32.4), "#E9C15A")
        assiette(f, 16, 37, 1.9, "#3A6DBC")
        eventail = baie(-3.5, 3.5, 35, 35, 39, True)
        remplir(pan(g, *eventail), "#C9432F")
        for i in range(7):
            a, b = i * math.pi / 7, (i + 1) * math.pi / 7
            remplir(
                pan(
                    g,
                    (0, 35),
                    (3.4 * math.cos(a), 35 + 3.8 * math.sin(a)),
                    (3.4 * math.cos(b), 35 + 3.8 * math.sin(b)),
                ),
                ("#EE7A44", "#F8D9A0", "#D4502F")[i % 3],
            )
        cordon([g(*p) for p in eventail[1:-1]], 0.36, 33, 0.75)
        remplir(pan(g, *carre(-3.8, 3.8, 24, 35.2)), "#F3EADA")
        for s in (-3.35, 0, 3.35):
            for i in range(9 if detail else 4):
                t = 24.4 + i * (1.22 if detail else 2.7)
                remplir(
                    pan(g, *carre(s - 0.4, s + 0.4, t, t + 0.62)),
                    ("#EFB93C", "#2B62BC", "#D4502F")[i % 3],
                )
        for s in (-1.7, 1.7):
            remplir(
                pan(g, *baie(s - 1.1, s + 1.1, 24, 33.6, 34.9, True)),
                degrade(0, 48, 0, 60, "#1C2448", "#4A3A5C", "#F0A654"),
            )
        for c in (-1, 1):  # vases de faïence et leur rameau
            s = c * 5.9
            remplir(pan(g, *carre(s - 1.5, s + 1.5, 27.4, 40)), rgba("#F6F3EA", 235))
            remplir(
                pan(
                    g,
                    (s - 0.7, 28),
                    (s + 0.7, 28),
                    (s + 1.1, 31),
                    (s + 0.4, 32),
                    (s - 0.4, 32),
                    (s - 1.1, 31),
                ),
                "#2B62BC",
            )
            remplir(pan(g, (s - 0.45, 29.2), (s + 0.45, 29.2), (s, 30.8)), "#FFFFFF")
            ligne(*g(s, 32), *g(s, 39), "#4E9A62", 0.26)
            for i in range(5):
                x, y = g(s + (0.75 if i % 2 else -0.75), 33.4 + i * 1.3)
                ligne(x, y, *g(s, 32.8 + i * 1.3), "#4E9A62", 0.2)
                ovale(x, y, 0.4, 0.44, ("#DE5F6E", "#2B62BC", "#EFB93C")[i % 3])
        corniche(8.8, 7.2, 24.6, 41)

        # Étage des cloches : une baie à losanges par face
        f, g = flanc(-7.5), frontal(8.5)
        mur(f, 8.5, 23.5, 42.2, 56, MELES, 34, True)
        mur(g, -7.5, 7.5, 42.2, 56, BLEUS, 35, False, pas=0.9)
        fenetre(f, baie(14, 18, 44.4, 50.6, 53.8), "#8CB4E2")
        fenetre(g, baie(-1.9, 1.9, 44.2, 50.6, 53.8), "#F0A0B0")
        cordon(
            [g(*p) for p in baie(-2.9, 2.9, 44, 50.8, 55, False)[1:-1]], 0.32, 36, 0.8
        )
        for s in (-5.2, 5.2):
            for t, c in ((45.4, "#DE5F6E"), (49.2, "#2B62BC"), (53, "#EFB93C")):
                assiette(g, s, t, 1.15, c)
        corniche(8.3, 7.7, 24.2, 56)
        for d, t0, t1 in ((8, 14, 41), (7.5, 42.2, 56)):  # arête d'angle
            w = 8 if d == 8 else 8.5
            cordon([proj(-d, w, t0), proj(-d, w, t1 - 1)], 0.36, 37, 0.85)

        # Flèche de galets, lucarnes et croix
        pyramidion(-7, 22.6, "#8FC0F0", "#2B62BC")
        cone(0, 16, 7.9, 57.2, 80.6, 38, pans=True)
        fenetre(flanc(-7.5), baie(14.6, 17.4, 57.2, 60.4, 62.8), "#F0A0B0", False)
        fenetre(frontal(8.5), baie(-1.4, 1.4, 57.2, 60.4, 62.8), "#6BB87A", False)
        pyramidion(7, 9, "#8FC0F0", "#2B62BC")
        pyramidion(-7, 9, "#FFE08A", "#D99A2E")
        x, y = proj(0, 16, 80.4)
        ovale(x, y, 0.85, 0.75, "#CDB9B0")
        bras, haut = proj(0, 16, 85.4)[1], proj(0, 16, 88.4)[1]
        for c, e in (("#4F4A66", 1.05), ("#EEDCC6", 0.72)):
            ligne(x, y, x, haut, c, e)
            ligne(x - 1.75, bras + 0.25, x + 1.75, bras - 0.25, c, e)
        cordon([(x, y - 0.6), (x, haut)], 0.32, 39, 0.9)
        cordon([(x - 1.75, bras + 0.25), (x + 1.75, bras - 0.25)], 0.32, 40, 0.9)

    # 1.8 -- Petite Chapelle : porche et perron --------------------------------

    def pilier():
        """Haute pile d'angle entre la rotonde et le porche."""
        mur(flanc(-14.4), 8.6, 13.6, 0, 27, MELES, 41, True)
        mur(frontal(8.6), -14.4, -10.6, 0, 27, BLEUS, 42, False)
        assiette(flanc(-14.4), 11.1, 21.6, 1.6, "#DE5F6E")
        coquille(flanc(-14.4), 11.1, 15.4, 1.6)
        cordon(
            [proj(-14.4, 13.6, 27), proj(-14.4, 8.6, 27), proj(-9.4, 8.6, 27)],
            0.45,
            43,
            0.8,
        )
        cone(-11.9, 11.1, 3.5, 27, 40.5, 44)

    def porche():
        remplir(
            trace(
                proj(-9.4, 0, 23.4),
                proj(0, 0, 31.6),
                proj(0, 8.4, 31.6),
                proj(-9.4, 8.4, 23.4),
            ),
            degrade(*proj(0, 4, 32), *proj(-9, 4, 23), "#E9C9A8", "#7C7C96", "#4C5472"),
        )
        f, g = flanc(-11), frontal(0)
        mur(f, 0, 8.4, 0, 24, MELES, 51, True)
        for t, c in ((20, "#3A6DBC"), (14.6, "#6BA87C"), (9.2, "#DE5F6E")):
            assiette(f, 4.2, t, 1.55, c)
        cordon([f(8.4, 24), f(0, 24)], 0.45, 52, 0.95)
        contour = (
            (-11, 0),
            (-11, 24),
            (-7.4, 24),
            (0, 31.6),
            (7.4, 24),
            (11, 24),
            (11, 0),
        )
        mur(
            g,
            -11,
            11,
            0,
            31.6,
            VERTS,
            53,
            False,
            pan(g, *contour),
            libre=lambda s, t: abs(s) > 5 or t > 20,
        )

        # Intérieur : dallage rouge et or, mur de faïence et porte illuminée
        arc = baie(-5.6, 5.6, 2.2, 12.6, 23)
        chemin = pan(g, *arc)
        remplir(chemin, "#2B1D38")
        painter.save()
        painter.setClipPath(chemin, Qt.ClipOperation.IntersectClip)
        fond = frontal(3.4)
        remplir(
            pan(fond, *carre(-5.6, 5.6, 2.2, 24)),
            degrade(0, 60, 0, 84, "#3A2748", "#8A5348", "#C98650"),
        )
        mosaique(flanc(5.6), 0, 3.4, 2.2, 21, MELES, 54, 1.1)
        remplir(
            pan(flanc(5.6), *carre(0, 3.4, 2.2, 24)),
            degrade(
                0,
                60,
                0,
                84,
                rgba("#2B1D38", 235),
                rgba("#4A2A3C", 170),
                rgba("#8A4A34", 110),
            ),
        )
        for i in range(8):
            for j in range(3):
                remplir(
                    dalle(
                        -5.6 + i * 1.4, -4.2 + i * 1.4, j * 1.14, (j + 1) * 1.14, 2.2
                    ),
                    ("#C8452F", "#F0B848", "#E9DCC4")[(i + 2 * j) % 3],
                )
        mosaique(
            fond,
            -5.6,
            5.6,
            2.2,
            23,
            [rgba(c, 120) for c in VERTS],
            56,
            1.1,
            lambda s, t: abs(s) > 3.4 or t > 15,
        )
        porte = baie(-3.1, 3.1, 2.2, 11.6, 17)
        x, y = fond(0, 9)
        halo(x, y, 8, 10, "#FFB44E", 190)
        trait(pan(fond, *porte), "#B9672F", 1.1)
        remplir(
            pan(fond, *porte),
            degrade(0, y - 7, 0, y + 7, "#FFF7CE", "#FFD675", "#F59A3C"),
        )
        ligne(*fond(0, 5.6), *fond(0, 12.6), "#A4552C", 0.42)
        ligne(*fond(-1.4, 10.4), *fond(1.4, 10.4), "#A4552C", 0.42)
        remplir(pan(fond, *carre(-2, 2, 2.2, 5.4)), "#FFF6E0")
        for s in (-1.5, 1.5):
            ligne(*fond(s, 5.4), *fond(s, 7.4), "#FFFFFF", 0.3)
            ovale(*fond(s, 8.1), 0.3, 0.55, "#FFF3A8")
        painter.restore()

        # Rangs de galets, médaillon et pinacles
        cordon([g(*p) for p in arc], 0.55, 55, 0.8)
        cordon([g(-7.4, 24), g(0, 31.6), g(7.4, 24)], 0.6, 56, 0.85)
        cordon([g(-11, 1), g(-11, 23.6)], 0.42, 57, 0.9)
        assiette(g, 0, 26.6, 1.6, "#2B62BC")
        for s in (-8.4, 8.4):
            assiette(g, s, 20.2, 1.5, "#7A5FA0" if s < 0 else "#3A6DBC")
            coquille(g, s, 14.6, 1.45)
            cordon([g(s * 1.3, 24), g(s * 0.86, 24)], 0.45, 58, 0.75)
        cone(-9.2, 1.8, 2.75, 24, 35.6, 59)
        cone(9.2, 1.8, 2.75, 24, 35.6, 60)

    def muret_du_perron(u0, u1, graine):
        """Murets d'entrée en gradins, couverts de galets."""
        alea = random.Random(graine)
        for w0, w1, v in ((-6.5, 0, 8.6), (-13, -6.5, 4.6)):
            mur(flanc(u0), w0, w1, 0, v, BLEUS, graine, True)
            mur(frontal(w0), u0, u1, 0, v, BLEUS, graine + 1, False)
            assiette(frontal(w0), (u0 + u1) / 2, v - 2.1, 1.25, "#6BA87C")
            remplir(dalle(u0 - 0.3, u1 + 0.3, w0 - 0.3, w1, v), "#69647A")
            n, m = round(6 * max(0.6, densite)), round(8 * max(0.6, densite))
            for j in range(m, -1, -1):
                for i in range(n + 1):
                    x, y = proj(u0 + (u1 - u0) * i / n, w0 + (w1 - w0) * j / m, v + 0.2)
                    galet(
                        x + alea.uniform(-0.1, 0.1),
                        y,
                        0.52 if densite > 0.6 else 0.7,
                        0.9,
                        alea,
                    )

    def perron():
        muret_du_perron(6.8, 11, 61)
        for w0, w1, v in ((-4.6, 0, 2.2), (-9.2, -4.6, 1.1), (-15, -9.2, 0)):
            chemin = dalle(-6.8, 6.8, w0, w1, v)
            remplir(
                chemin,
                degrade(*proj(-6.8, w0, v), *proj(6.8, w1, v), "#E9CFAE", "#B9A29C"),
            )
            if v:
                mur(frontal(w0), -6.8, 6.8, v - 1.1, v, BLEUS, 63, False, pas=0.8)
                ligne(*proj(-6.8, w0, v), *proj(6.8, w0, v), "#FFF0D2", 0.24)
        # Lumière du porche sur les marches
        x, y = proj(0, -4, 2)
        halo(x, y, 8, 3.4, "#FFC870", 150)
        muret_du_perron(-11, -6.8, 65)

    def chapelle():
        # Ombre portée vers nous, plus douce à mesure qu'elle s'éloigne
        for k in (1.0, 0.7, 0.4):
            contour = (
                (-16, 56),
                (-18, 14),
                (-13, -4 - 6 * k),
                (-9, -14 - 9 * k),
                (14 + 5 * k, -13 - 6 * k),
                (15 + 9 * k, 4),
            )
            remplir(
                trace(*lisser([proj(u, w, 0) for u, w in contour], 6)),
                rgba("#143E34", 60),
            )
        nef()
        clocher()
        rotonde()
        pilier()
        porche()
        perron()

    def hortensia(x, y, r, clair, moyen, sombre, alea):
        """Boule de fleurs à quatre pétales, posée sur ses feuilles."""
        for i in range(5):
            a = math.radians(200 + i * 35) + alea.uniform(-0.2, 0.2)
            feuille(
                x + r * 0.5 * math.cos(a),
                y - r * 0.4 * math.sin(a),
                math.degrees(-a),
                r * 1.15,
                r * 0.42,
                "#2F7046",
                "#A9CB72",
            )
        ovale(x, y, r, r * 0.88, sombre)
        for _ in range(nombre(26)):
            a, d = alea.uniform(0, 2 * math.pi), math.sqrt(alea.random()) * 0.92
            dx, dy = d * math.cos(a), d * math.sin(a)
            c = clair if dx * 0.3 - dy + alea.uniform(-0.5, 0.5) > 0.25 else moyen
            px, py = x + dx * r, y + dy * r * 0.88
            for k in range(4) if detail else ():
                b = k * math.pi / 2 + a
                ovale(
                    px + 0.24 * r * 0.6 * math.cos(b),
                    py + 0.24 * r * 0.6 * math.sin(b),
                    r * 0.13,
                    r * 0.12,
                    c,
                )
            if not detail:
                ovale(px, py, r * 0.25, r * 0.22, c)

    def feuille(x, y, angle, l, large, couleur, nervure):
        """Feuille simple à nervure claire."""
        painter.save()
        painter.translate(x, y)
        painter.rotate(angle)
        remplir(
            trace(
                (0, 0),
                (l * 0.25, -large, l * 0.7, -large * 0.8, l, 0),
                (l * 0.7, large * 0.8, l * 0.25, large, 0, 0),
            ),
            couleur,
        )
        remplir(
            trace((0, 0), (l * 0.25, -large, l * 0.7, -large * 0.8, l, 0)),
            rgba("#F4EE92", 50),
        )
        ligne(0, 0, l * 0.9, 0, rgba(nervure, 200), 0.14)
        painter.restore()

    def massif():
        """Hortensias au pied de la nef."""
        alea = random.Random(8)
        bleu, rose = ("#CFE3FF", "#7FA8EC", "#3F62B4"), (
            "#FFE0EC",
            "#F29BBB",
            "#B4487E",
        )
        mauve = ("#EBD9FF", "#B391E6", "#6C4BA8")
        for x, y, rx, ry in (
            (36.4, 78.6, 4, 2.6),
            (41.5, 81.4, 5, 3),
            (47, 84.4, 5, 3),
        ):
            feuillu(x, y, rx, ry, "#1D5038", "#3B8048", "#9CC052", alea, 0.8)
        for x, y, r, t in (
            (35.4, 76.6, 1.7, rose),
            (39.4, 77.8, 1.8, bleu),
            (37.4, 79.6, 1.9, mauve),
            (43.4, 80.2, 1.9, rose),
            (41.0, 82.2, 2.1, bleu),
            (47.4, 82.8, 2.0, mauve),
            (45.0, 84.8, 2.2, bleu),
            (49.4, 86.0, 2.1, rose),
        ):
            hortensia(x, y, r, *t, alea)

    # 1.9 -- Vache guernesiaise ------------------------------------------------

    def pelage(points, ecart, l, dx, dy, couleurs, epaisseur, graine, n):
        """Poils courts plantés autour d'une ligne, couchés dans une direction."""
        if not detail:
            return
        alea = random.Random(graine)
        axe = lisser(points, 10)
        for _ in range(nombre(n)):
            x, y = alea.choice(axe)
            x, y = (
                x + alea.uniform(-ecart, ecart),
                y + alea.uniform(-ecart, ecart) * 0.7,
            )
            k = alea.uniform(0.6, 1.2) * l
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

    def vache():
        robe, clair, sombre = "#D08C47", "#F6C680", "#8C5130"
        blanc, blanc_ombre = "#FFF8EA", "#CBBECA"
        poils = (rgba("#FFE8BC", 150), rgba("#A8683A", 120), rgba("#FFDDA6", 130))
        painter.save()
        painter.translate(23.2, 95.4)
        painter.scale(1.06, 1.06)
        halo(1.5, 0.2, 18, 2.6, "#0F2E24", 210)
        fourrure = degrade(
            0, -20.4, 0, -4.6, "#FFDA9C", clair, robe, "#C07A3E", "#9A5B34"
        )

        def chaussette(points, larg, genou, bas):
            """Modelé, chaussette blanche et sabot d'une patte."""
            axe = lisser(points, 8)
            painter.save()
            painter.setClipPath(ruban(axe, larg), Qt.ClipOperation.IntersectClip)
            x, y = axe[int(len(axe) * genou)]
            halo(x - larg[1] * 0.9, y - 0.6, larg[1] * 1.3, 4.2, "#7A3E28", 130)
            halo(x + larg[1] * 0.9, y - 1.0, larg[1] * 0.9, 3.4, "#FFE3AE", 120)
            meches = [(x - 3, y + 12), (x - 3, y)]
            for i in range(11):
                px = x + (i / 5 - 1) * larg[1]
                meches += [
                    (px - 0.12, y - 0.35 * ((i * 3) % 4) / 3),
                    (px + 0.1, y + 0.3 + 0.75 * ((i * 7) % 5) / 4),
                ]
            remplir(trace(*meches, (x + 3, y), (x + 3, y + 12)), bas)
            painter.restore()
            k = int(len(axe) * genou)
            remplir(
                ruban(axe[k:], (larg[-3], larg[-2], larg[-1]), 0.1, 1),
                rgba("#7E6E92", 110),
            )
            (x, y), l = axe[-1], larg[-1]
            remplir(
                trace(
                    (x - l, y - 0.35),
                    (x + l, y - 0.35),
                    (x + l * 1.2, y + 0.75),
                    (x - l * 1.25, y + 0.75),
                ),
                "#453338",
            )
            ligne(x - l * 0.7, y - 0.05, x - l * 0.9, y + 0.6, "#8A6F68", 0.16)

        def patte(points, larg, fond, genou, bas):
            remplir(ruban(lisser(points, 8), larg), fond)
            chaussette(points, larg, genou, bas)

        # Pattes du second plan, pis
        loin = degrade(0, -10, 0, -3, "#8C5130", "#6F3F2C")
        patte(
            [(-4.6, -9.5), (-4.2, -6.4), (-4.7, -4.4), (-4.3, -1.7), (-4.4, -0.7)],
            (2.0, 1.2, 0.95, 0.66, 0.82),
            loin,
            0.5,
            "#D9CDD4",
        )
        patte(
            [(6.0, -10.5), (4.8, -7.4), (6.2, -4.8), (5.2, -1.7), (5.0, -0.7)],
            (3.0, 1.8, 0.92, 0.68, 0.86),
            loin,
            0.5,
            "#D9CDD4",
        )
        for x in (4.4, 6.6):
            ligne(x, -5.2, x, -4.5, "#D98B88", 0.56)
        remplir(
            trace(
                (3.2, -8.8),
                (2.6, -5.9, 3.6, -5.0, 5.4, -5.0),
                (7.4, -5.0, 8.4, -6.2, 8.2, -8.8),
            ),
            degrade(3, -8, 8, -4.6, "#FFCDBC", "#F2A999", "#C97F86"),
        )

        # Queue
        queue = lisser(
            [(11.0, -18.0), (12.7, -16.8), (13.1, -12.4), (12.7, -8.6), (13.2, -6.0)], 8
        )
        remplir(ruban(queue, (0.7, 0.5, 0.42, 0.4, 0.5)), sombre)
        remplir(ruban(queue, (0.7, 0.5, 0.42, 0.4, 0.5), -1, 0.1), robe)
        remplir(
            trace(
                (12.7, -6.8),
                (11.7, -4.4, 12.4, -2.4, 13.5, -1.2),
                (14.5, -3.0, 14.4, -5.2, 13.7, -6.8),
            ),
            blanc,
        )
        for i in range(5):
            courbe(
                12.9 + i * 0.14,
                -6.2,
                12.4 + i * 0.4,
                -4,
                13.0 + i * 0.22,
                -1.8,
                blanc_ombre,
                0.14,
            )

        # Corps et encolure d'un seul tenant
        ligne_du_dos = (
            (-10.4, -22.6, -8.6, -20.3, -5.6, -19.4),
            (-2.6, -18.6, -0.6, -18.2, 1.6, -18.3),
            (4.2, -18.4, 5.6, -19.3, 7.8, -19.2),
            (9.6, -19.1, 10.9, -18.5, 11.5, -17.3),
        )
        corps = trace(
            (-12.8, -23.6),
            *ligne_du_dos,
            (12.7, -15.2, 12.5, -11.6, 11.5, -9.0),
            (10.2, -7.4, 8.6, -7.2, 7.4, -8.0),
            (5.4, -7.0, 2.0, -6.0, -1.4, -6.5),
            (-4.2, -6.9, -6.2, -7.7, -7.6, -8.7),
            (-10.6, -8.8, -13.6, -11.0, -14.4, -15.0),
            (-16.6, -17.6, -16.6, -21.8, -12.8, -23.6),
        )
        remplir(corps, fourrure)
        proches = (
            (
                [(-7.8, -12.4), (-8.0, -8.4), (-7.8, -5.2), (-8.1, -1.8), (-8.2, -0.7)],
                (1.6, 1.75, 1.08, 0.76, 0.96),
                0.52,
            ),
            (
                [(9.2, -13.4), (9.0, -9.4), (10.6, -5.8), (9.6, -1.9), (9.4, -0.7)],
                (2.2, 2.5, 1.15, 0.8, 1.0),
                0.56,
            ),
        )
        for points, larg, _ in proches:
            remplir(ruban(lisser(points, 8), larg), fourrure)
        painter.save()
        painter.setClipPath(corps, Qt.ClipOperation.IntersectClip)
        # Taches blanches, ventre clair, modelé des hanches et des côtes
        for pts in (
            (
                (-2.2, -19.4),
                (0.8, -18.8),
                (2.0, -15.8),
                (0.4, -12.8),
                (1.6, -9.4),
                (-0.8, -8.6),
                (-3.0, -11.4),
                (-2.0, -14.6),
                (-3.4, -17),
            ),
            ((8.8, -19.6), (11.8, -18.6), (12.2, -15.0), (10.4, -13.8), (8.4, -16.2)),
            (
                (-5.9, -7.8),
                (-3.4, -8.9),
                (0.8, -8.2),
                (4.2, -9.0),
                (6.4, -8.0),
                (6, -5),
                (-5.6, -5),
            ),
        ):
            boucle = lisser([*pts, pts[0]], 8)
            remplir(
                trace(*boucle), degrade(0, -19, 0, -6, blanc, "#F8EADC", blanc_ombre)
            )
        for x, y, rx, ry, c, a in (
            (8.0, -15.6, 3.4, 3.0, "#FFEBBE", 130),
            (4.6, -13.0, 2.0, 5.0, "#7A4426", 90),
            (-6.6, -15.4, 2.6, 3.8, "#FFE7B4", 130),
            (-3.6, -12.4, 1.5, 4.4, "#7A4426", 80),
            (-10.6, -14.0, 1.6, 5.0, "#7A4426", 70),
            (-13.6, -14.4, 3.4, 3.2, "#5E2F24", 170),
            (0, -5.4, 14, 3.4, "#5A3440", 120),
        ):
            halo(x, y, rx, ry, c, a)
        for i in range(4):
            courbe(
                0.4 + i * 1.3,
                -15.2,
                1.3 + i * 1.3,
                -12.4,
                0.6 + i * 1.3,
                -9.6,
                rgba("#7A4426", 26),
                0.5,
            )
        for i in range(4):
            courbe(
                -13.4 + i * 1.0,
                -13.6 + i * 0.5,
                -12.4 + i * 0.9,
                -11.8,
                -12.0 + i * 0.7,
                -10.0 + i * 0.1,
                rgba("#7A4426", 100),
                0.2,
            )
        for axe, ecart, dx, graine, n in (
            ([(-10, -20), (-8.6, -15), (-9.6, -11.6)], 1.6, 0.1, 1, 80),
            ([(-6, -17), (-5, -12), (-6, -10)], 1.4, 0.2, 2, 60),
            ([(3.4, -16.4), (7.0, -13), (10.4, -11)], 1.8, 0.4, 3, 100),
        ):
            pelage(axe, ecart, 0.75, dx, 0.8, poils, 0.1, graine, n)
        painter.restore()

        for points, larg, genou in proches:
            chaussette(points, larg, genou, blanc)
        trait(
            trace(
                (-12.8, -23.6),
                *ligne_du_dos,
                (12.3, -15.9, 12.5, -13.9, 12.3, -12),
                ferme=False,
            ),
            rgba("#FFF6D6", 240),
            0.28,
        )

        # Tête tournée vers nous, une tige de trèfle aux lèvres
        painter.translate(-14.6, -19.8)
        painter.rotate(-5)
        for s in (-1, 1):
            oreille = trace(
                (s * 1.9, -3.1),
                (s * 3.2, -4.4, s * 5.4, -4.0, s * 6.3, -2.3),
                (s * 5.2, -1.2, s * 3.2, -1.1, s * 2.1, -1.9),
            )
            remplir(
                oreille, degrade(s * 2, 0, s * 6, 0, sombre, robe if s < 0 else clair)
            )
            remplir(
                trace(
                    (s * 2.5, -2.7),
                    (s * 3.6, -3.4, s * 5.0, -3.2, s * 5.7, -2.3),
                    (s * 4.8, -1.7, s * 3.4, -1.6, s * 2.6, -2.2),
                ),
                "#E8A894" if s > 0 else "#B9786C",
            )
            for i in range(4):
                ligne(
                    s * (2.7 + i * 0.6),
                    -2.4,
                    s * (3.4 + i * 0.6),
                    -2.9 + 0.1 * i,
                    "#FFF0D8",
                    0.16,
                )
            corne = lisser(
                [(s * 1.4, -4.0), (s * 2.5, -4.9), (s * 2.9, -6.0), (s * 2.2, -6.9)], 6
            )
            remplir(ruban(corne, (0.62, 0.5, 0.36, 0.08)), "#D9C6B4")
            remplir(ruban(corne, (0.62, 0.5, 0.36, 0.08), -0.1 * s, s), "#FFF6E0")
            ligne(*corne[-5], *corne[-1], "#5A4646", 0.26)
        tete = trace(
            (0, -4.6),
            (1.6, -4.7, 2.7, -3.8, 2.75, -2.3),
            (2.8, -0.8, 2.3, 0.7, 1.95, 2.1),
            (1.85, 2.8, 2.35, 3.4, 2.3, 4.3),
            (2.1, 5.5, 1.0, 5.9, 0, 5.9),
            (-1.0, 5.9, -2.1, 5.5, -2.3, 4.3),
            (-2.35, 3.4, -1.85, 2.8, -1.95, 2.1),
            (-2.3, 0.7, -2.8, -0.8, -2.75, -2.3),
            (-2.7, -3.8, -1.6, -4.7, 0, -4.6),
        )
        remplir(tete, degrade(-2.8, 0, 2.8, 0, "#A8683A", robe, clair))
        remplir(
            trace(
                (0, -3.9),
                (1.0, -3.4, 1.3, -2.4, 0.9, -1.2),
                (0.6, 0.2, 0.8, 1.6, 1.5, 2.6),
                (0.6, 3.0, -0.6, 3.0, -1.5, 2.6),
                (-0.8, 1.6, -0.6, 0.2, -0.9, -1.2),
                (-1.3, -2.4, -1.0, -3.4, 0, -3.9),
            ),
            degrade(-1.4, 0, 1.4, 0, "#E2D3CC", blanc),
        )
        mufle = trace(
            (-1.95, 2.9),
            (-1.0, 2.2, 1.0, 2.2, 1.95, 2.9),
            (2.7, 3.8, 2.2, 5.4, 0.9, 5.75),
            (0.3, 5.9, -0.3, 5.9, -0.9, 5.75),
            (-2.2, 5.4, -2.7, 3.8, -1.95, 2.9),
        )
        remplir(mufle, degrade(-2, 2, 2, 6, "#E3A996", "#FFD9C4", "#F0B8A4"))
        for s in (-1, 1):
            remplir(
                trace(
                    (s * 0.75, 3.7),
                    (s * 1.0, 3.1, s * 1.7, 3.2, s * 1.65, 3.8),
                    (s * 1.5, 4.3, s * 1.1, 4.1, s * 0.75, 3.7),
                ),
                "#6B3338",
            )
            x = s * 1.85
            remplir(
                trace(
                    (x - s * 0.75, -1.1),
                    (x - s * 0.3, -2.0, x + s * 0.5, -2.0, x + s * 0.62, -1.2),
                    (x + s * 0.4, -0.5, x - s * 0.4, -0.5, x - s * 0.75, -1.1),
                ),
                "#2A161A",
            )
            ovale(x, -1.3, 0.42, 0.48, "#5C2F20")
            ovale(x + 0.02, -1.28, 0.26, 0.34, "#140A10")
            ovale(x - 0.14, -1.52, 0.15, 0.15, "#FFFFFF")
            trait(
                trace(
                    (x - s * 0.8, -1.2),
                    (x - s * 0.3, -2.2, x + s * 0.55, -2.2, x + s * 0.72, -1.25),
                    ferme=False,
                ),
                "#6F3F2C",
                0.24,
            )
            for i in range(4):
                ligne(
                    x + s * (0.05 + i * 0.2),
                    -1.95 + i * 0.12,
                    x + s * (0.2 + i * 0.32),
                    -2.45 + i * 0.2,
                    "#3A2020",
                    0.11,
                )
        courbe(-1.2, 4.9, 0, 5.4, 1.2, 4.9, "#8A4A4A", 0.2)
        ligne(0, 4.2, 0, 5.1, "#C98A80", 0.14)
        pelage(
            [(-1.3, -4.2), (0, -4.6), (1.3, -4.2)],
            0.4,
            1.3,
            0.1,
            0.8,
            ("#FFD796", robe, "#A8683A"),
            0.15,
            4,
            34,
        )
        trait(
            trace(
                (0.6, -4.7),
                (2.0, -4.6, 2.8, -3.6, 2.85, -2.3),
                (2.9, -0.8, 2.4, 0.7, 2.05, 2.1),
                ferme=False,
            ),
            rgba("#FFF3CC", 220),
            0.2,
        )
        courbe(0.7, 5.1, 2.6, 5.4, 3.7, 6.6, "#5F9A44", 0.24)
        for a, c in (
            (0, "#F6A9C6"),
            (1.2, "#FFD0E2"),
            (2.4, "#E77FA9"),
            (3.6, "#FFD0E2"),
            (4.8, "#F6A9C6"),
        ):
            ovale(4.0 + 0.42 * math.cos(a), 6.9 + 0.4 * math.sin(a), 0.42, 0.42, c)
        painter.restore()

    # 1.10 -- Boîte aux lettres et lys de Guernesey ----------------------------

    def boite_aux_lettres(x, y, e):
        """Les boîtes de l'île sont bleues, et non rouges, depuis 1980."""
        painter.save()
        painter.translate(x, y)
        painter.scale(e, e)
        halo(0.6, 0, 5.4, 1.2, "#0F2E24", 210)
        bleu = degrade(-2.6, 0, 2.6, 0, "#9CCBFF", "#3C83DA", "#1B4FA6", "#0F2F70")
        remplir(
            rect(-2.7, -2.4, 5.4, 2.6), degrade(-2.7, 0, 2.7, 0, "#59607A", "#1A1C2C")
        )
        remplir(rect(-2.35, -17, 4.7, 14.8), bleu)
        for v, l, h in ((-2.9, 2.6, 0.6), (-16.9, 2.75, 0.7), (-17.9, 3.05, 1.1)):
            remplir(rect(-l, v, 2 * l, h), bleu)
            ligne(-l, v, l, v, rgba("#D6EAFF", 170), 0.14)
        remplir(trace((-3.0, -17.8), (-2.8, -20.2, 2.8, -20.2, 3.0, -17.8)), bleu)
        remplir(
            trace(
                (-2.7, -18.1),
                (-2.4, -19.8, 0.2, -19.8, 0.6, -19.4),
                (-0.6, -19.3, -2.0, -19.0, -2.7, -18.1),
            ),
            rgba("#EAF5FF", 150),
        )
        remplir(rect(-1.7, -15.4, 3.4, 0.95), "#0A1838")
        ligne(-1.8, -15.5, 1.8, -15.5, "#BFDFFF", 0.2)
        trait(rect(-1.65, -13.8, 3.3, 9.6), rgba("#0A1F52", 200), 0.2)
        remplir(rect(-1.15, -13.1, 2.3, 2.7), "#FFFDF2")
        for i in range(4):
            ligne(
                -0.85,
                -12.5 + i * 0.52,
                0.85 - 0.3 * (i % 2),
                -12.5 + i * 0.52,
                "#6A7390",
                0.16,
            )
        # Couronne dorée
        remplir(
            trace(
                (-0.95, -7.4),
                (-1.15, -8.9),
                (-0.45, -8.2),
                (0, -9.3),
                (0.45, -8.2),
                (1.15, -8.9),
                (0.95, -7.4),
            ),
            "#F6C84A",
        )
        ligne(-0.95, -7.1, 0.95, -7.1, "#F6C84A", 0.24)
        ovale(1.15, -5.6, 0.2, 0.26, "#F6C84A")
        painter.restore()

    def lys(x, y, e, pied, graine):
        """Nerine sarniensis : pétales recourbés et longues étamines."""
        alea = random.Random(graine)
        tige = lisser(
            [(x, y), (x + (pied - x) * 0.3, y + (103 - y) * 0.5), (pied, 103)], 8
        )
        remplir(ruban(tige, (0.42 * e, 0.6 * e, 0.7 * e)), "#2F6B38")
        remplir(ruban(tige, (0.42 * e, 0.6 * e, 0.7 * e), 0, 1), "#7FB04A")
        fleurs = []
        for i in range(9 if detail else 5):
            a = math.radians(-196 + i * (26.5 if detail else 53))
            d = (2.9 if i % 2 else 3.7) * e
            fleurs.append((x + d * math.cos(a), y + d * math.sin(a) * 0.86, a))
        fleurs += [
            (x - 1.2 * e, y - 1.2 * e, -2.2),
            (x + 1.4 * e, y - 1.0 * e, -0.9),
            (x, y + 0.8 * e, 1.4),
        ]
        for fx, fy, a in fleurs:
            courbe(
                x,
                y + 0.6 * e,
                (x + fx) / 2,
                (y + fy) / 2 + 0.3,
                fx,
                fy,
                "#6B8A3E",
                0.3 * e,
            )
        for fx, fy, a in fleurs:
            for k in range(6):  # tépales étroits qui s'enroulent vers l'arrière
                b = a + math.radians(-125 + k * 50) + alea.uniform(-0.12, 0.12)
                l = alea.uniform(2.1, 2.6) * e
                dx, dy = math.cos(b), math.sin(b)
                tour = 1 if math.sin(b - a) > 0 else -1
                axe = lisser(
                    [
                        (fx, fy),
                        (fx + dx * l * 0.5, fy + dy * l * 0.5),
                        (
                            fx + dx * l * 0.86 - dy * tour * l * 0.14,
                            fy + dy * l * 0.86 + dx * tour * l * 0.14,
                        ),
                        (
                            fx + dx * l * 0.8 - dy * tour * l * 0.42,
                            fy + dy * l * 0.8 + dx * tour * l * 0.42,
                        ),
                    ],
                    4 if detail else 2,
                )
                clair = -dy + 0.4 * dx > 0
                remplir(
                    ruban(axe, (0.12 * e, 0.4 * e, 0.36 * e, 0.06 * e)),
                    "#E9292E" if clair else "#B9172F",
                )
                if detail:
                    remplir(
                        ruban(axe, (0.05 * e, 0.4 * e, 0.34 * e, 0.02 * e), 0.05, 0.9),
                        "#FF6A4E" if clair else "#DB2A32",
                    )
            if detail:
                for k in range(5):  # étamines à anthères crème
                    b = a + math.radians(-18 + k * 9) + alea.uniform(-0.09, 0.09)
                    l = alea.uniform(2.7, 4.1) * e
                    x2, y2 = fx + l * math.cos(b), fy + l * math.sin(b) - 0.5 * e
                    courbe(
                        fx,
                        fy,
                        fx + l * 0.55 * math.cos(b),
                        fy + l * 0.55 * math.sin(b) + 0.1,
                        x2,
                        y2,
                        "#FF7F62",
                        0.12 * e,
                    )
                    ovale(x2, y2, 0.2 * e, 0.14 * e, "#FFF3D0")

    def premier_plan():
        for x, y, a, l in (
            (77, 103, -108, 10),
            (80.5, 103, -72, 12),
            (85, 103, -106, 12),
            (89, 104, -64, 13),
            (93, 104, -102, 12),
            (98, 104, -82, 13),
        ):
            feuille(x, y, a, l, 0.95, "#2A6E40", "#A9CB72")
        boite_aux_lettres(94.6, 87.6, 1.12)
        lys(78.4, 96.6, 0.8, 78.8, 2)
        lys(97.6, 94.6, 0.86, 96.4, 3)
        lys(88, 92.6, 1.05, 87.2, 1)

    # 1.11 -- Mouettes et drapeau ----------------------------------------------

    def mouette(x, y, e, sens):
        """Goéland argenté en vol plané."""
        painter.save()
        painter.translate(x, y)
        painter.scale(e * sens, e)
        remplir(
            trace(
                (0.4, -0.3),
                (1.6, -2.6, 3.6, -4.4, 6.6, -5.2),
                (5.4, -3.0, 3.4, -0.8, 1.0, 0.3),
            ),
            degrade(0, 0, 6, -5, "#A9BCD2", "#D9E3EE"),
        )
        remplir(
            trace(
                (5.0, -4.5), (5.8, -5.0, 6.6, -5.2), (6.0, -4.1, 5.2, -3.1, 4.4, -2.4)
            ),
            "#2E3448",
        )
        remplir(
            trace(
                (-3.6, 0.6),
                (-1.6, -0.9, 1.4, -1.0, 2.8, -0.4),
                (3.5, -0.3, 3.6, 0.3, 2.9, 0.5),
                (1.2, 1.2, -1.4, 1.2, -3.6, 0.6),
            ),
            degrade(0, -1, 0, 1.2, "#FFFFFF", "#CBD8E8"),
        )
        remplir(
            trace(
                (0.9, -0.5),
                (-0.4, -2.8, -3.0, -4.6, -6.6, -4.9),
                (-5.0, -2.6, -3.0, -0.6, -0.6, 0.2),
            ),
            degrade(0, 0, -6, -5, "#D6E0EC", "#FFFFFF"),
        )
        remplir(
            trace(
                (-4.7, -4.4),
                (-5.7, -4.8, -6.6, -4.9),
                (-5.9, -3.8, -5.0, -2.9, -4.2, -2.2),
            ),
            "#2E3448",
        )
        remplir(trace((3.3, -0.2), (4.4, 0.2), (3.3, 0.45)), "#F2B02E")
        ovale(2.75, -0.12, 0.14, 0.14, "#1E2230")
        painter.restore()

    def encadrer(x, y, l, h, motif):
        """Drapeau dans un cartouche arrondi, comme sur les autres pays."""
        painter.save()
        painter.translate(x, y)
        fond = QPainterPath()
        fond.addRoundedRect(QRectF(0, 0, l, h), 1.3, 1.3)
        painter.strokePath(fond, QPen(QColor("#FFF1D6"), 1.5))
        painter.setClipPath(fond, Qt.ClipOperation.IntersectClip)
        motif(l, h)
        painter.restore()

    def bandeau(x, y, l, h, couleur):
        painter.fillRect(QRectF(x, y, l, h), QColor(couleur))

    def aplat(couleur, *points):
        p = QPainterPath(QPointF(*points[0]))
        for point in points[1:]:
            p.lineTo(*point)
        p.closeSubpath()
        painter.fillPath(p, QColor(couleur))

    def union_jack(l, h, bleu="#012169", rouge="#C8102E"):
        """Drapeau britannique dans le rectangle (0, 0, l, h)."""

        def barre(x1, y1, x2, y2, couleur, epaisseur):
            p = QPainterPath(QPointF(x1, y1))
            p.lineTo(x2, y2)
            plat, droit = Qt.PenCapStyle.FlatCap, Qt.PenStyle.SolidLine
            painter.strokePath(p, QPen(QColor(couleur), epaisseur, droit, plat))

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
            triangles.moveTo(l / 2, h / 2)
            triangles.lineTo(*a)
            triangles.lineTo(*b)
            triangles.closeSubpath()
        painter.save()
        painter.setClipPath(triangles, Qt.ClipOperation.IntersectClip)
        for y1, y2 in ((0, h), (h, 0)):
            barre(0, y1, l, y2, rouge, h * 0.133)
        painter.restore()
        for couleur, e in (("#FFFFFF", h / 3), (rouge, h / 5)):
            barre(l / 2, 0, l / 2, h, couleur, e)
            barre(0, h / 2, l, h / 2, couleur, e)
        painter.restore()

    def guernesey(l, h):
        """Croix de Saint-Georges et croix d'or de Guillaume le Conquérant."""
        painter.scale(l / 36, h / 24)
        bandeau(0, 0, 36, 24, "#FFFFFF")
        bandeau(15, 0, 6, 24, "#E8112D")
        bandeau(0, 9, 36, 6, "#E8112D")
        quart = [(9, 14), (10, 13), (17, 13), (17, 20), (16, 21)]
        croix = [*quart, (20, 21), (19, 20), (19, 13), (26, 13), (27, 14)]
        aplat("#F9DD16", *croix, *((36 - x, 24 - y) for x, y in croix))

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
        cornet()
        for x, y, e, voile, coque in (
            (7.5, 58.4, 0.86, "#FFFFFF", "#27437C"),
            (20.6, 56.2, 0.46, "#C9A6EC", "#FFFFFF"),
            (27.4, 57.4, 0.54, "#D9B4F0", "#FFFFFF"),
            (33.6, 55.0, 0.4, "#FFFFFF", "#C8402F"),
        ):
            voilier(x, y, e, voile, coque)
        prairie()
        for x, y, e, sens in ((27.4, 67.0, 0.6, 1), (17.6, 65.2, 0.42, -1)):
            vache_au_loin(x, y, e, sens)
        herbes()
        arbres()
        jonquilles()
        chapelle()
        allee()
        armeries()
        massif()
        vache()
        premier_plan()
        for x, y, e, sens in (
            (33, 21.6, 0.72, 1),
            (47.6, 18.4, 0.5, -1),
            (25.6, 29.4, 0.42, 1),
            (76.6, 21.5, 0.46, -1),
        ):
            mouette(x, y, e, sens)

        # Bords légèrement assombris.
        bords = QRadialGradient(QPointF(50, 46), 78)
        bords.setColorAt(0.62, rgba("#000000", 0))
        bords.setColorAt(1.0, rgba("#06213F", 110))
        painter.fillRect(QRectF(0, 0, 100, 100), QBrush(bords))
        encadrer(3, 3, 15.6, 10.4, guernesey)
        encadrer(21.2, 3, 20.8, 10.4, union_jack)
    finally:
        painter.restore()
