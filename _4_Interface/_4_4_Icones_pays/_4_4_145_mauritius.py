################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.145 – Île Maurice                                                        #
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


def draw_mauritius_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    Un dodo reçoit au lever du jour, devant la « cascade sous-marine » du Morne Brabant :
    une illusion d'optique, car ce sont le sable et la vase que les courants étirent vers le
    large, et l'eau ne tombe nulle part. À ses pieds, le « Blue Penny », timbre de 1847
    parmi les plus rares du monde, sur les Terres des sept couleurs de Chamarel ; à droite,
    nénuphars géants de Pamplemousses et pigeon rose, sauvé de justesse de l'extinction.
    La frise reprend les fleurs des jupes de séga.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (74, 15)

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

    # 1.2 -- Ciel et Morne Brabant ---------------------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 36),
            degrade(0, 0, 0, 33, "#2E6ED2", "#6EB2F2", "#C2E2F2", "#FFE6C2", "#FFC2A2"),
        )
        x, y = SOLEIL
        halo(x, y, 34, 26, "#FFF2C2", 220)
        rayons(x, y, 24, 90, "#FFFFFF", 46)
        ovale(x, y, 4.8, 4.8, radial(x, y, 4.8, "#FFFFFF", "#FFFBD8", "#FFDC7E"))
        alea = random.Random(1968)
        for px, py, l, h in (
            (40, 9, 8, 2.6),
            (92, 8, 8, 2.4),
            (57, 21, 7, 2.0),
            (6, 24, 8, 2.2),
        ):
            nuage(px, py, l, h, "#FFFFFF", "#FFE6D2", "#A8C2E8", alea, 24)

    def lagon():
        """Vue d'avion : lagon turquoise, puis la « chute » vers le bleu profond."""
        alea = random.Random(1500)
        painter.fillRect(
            QRectF(0, 32.6, 100, 69),
            degrade(0, 32, 0, 92, "#5EA8DE", "#2E8ECE", "#1E5EB2", "#123A8E"),
        )
        platier = trace(
            (-2, 40),
            (14, 36.4, 34, 37.0),
            (60, 37.6, 78, 40.6),
            (94, 44, 103, 50.6),
            (103, 72),
            (92, 67, 78, 64.0),
            (60, 59.4, 44, 62.4),
            (22, 67, -2, 64),
        )
        remplir(
            platier, degrade(0, 37, 0, 66, "#C2FFF2", "#5EE6DE", "#2EC6D2", "#1EA2CE")
        )
        trait(
            trace(
                (-2, 40),
                (14, 36.4, 34, 37.0),
                (60, 37.6, 78, 40.6),
                (94, 44, 103, 50.6),
                ferme=False,
            ),
            "#FFFFFF",
            0.8,
        )
        with decoupe(platier):
            for _ in range(nombre(46)):
                x, y = alea.uniform(0, 100), alea.uniform(40, 63)
                ovale(
                    x,
                    y,
                    alea.uniform(1.0, 3.6),
                    alea.uniform(0.3, 1.0),
                    rgba(alea.choice(("#FFFFFF", "#12929E", "#E2FFE2", "#1E8EB2")), 90),
                )
            for k in range(nombre(46)):  # le sable du lagon converge vers la passe
                s = -1 if k % 2 else 1
                t = alea.random()
                x1, y1 = 60.5 + s * (22 + 22 * t), 51 + 10 * alea.random() + 4 * t
                x2 = 60.5 + s * alea.uniform(2, 13)
                courbe(
                    x1,
                    y1,
                    60.5 + s * 18,
                    y1 - 0.6,
                    x2,
                    61.4 - 0.02 * (13 - abs(x2 - 60.5)) ** 2,
                    rgba(
                        alea.choice(("#FFFFFF", "#F2FFE2", "#A8FFF2")),
                        alea.randint(60, 150),
                    ),
                    alea.uniform(0.2, 0.6),
                )
        # La « cascade » : traînées de sable aspirées vers le large
        gouffre = trace(
            (44, 63.0),
            (52, 57.4, 60, 58.0),
            (69, 57.8, 77, 64.0),
            (75, 74, 83, 88),
            (86, 92, 88, 98),
            (30, 98),
            (36, 88, 42, 78),
            (46, 70, 44, 63.0),
        )
        halo(60, 84, 38, 18, "#0A1E62", 200)
        remplir(
            gouffre,
            degrade(
                0,
                58,
                0,
                94,
                "#9EF2EA",
                "#3EA2DA",
                rgba("#123E9E", 200),
                rgba("#0A1E62", 0),
            ),
        )
        with decoupe(gouffre):
            for k in range(nombre(76)):
                u = (k + alea.random()) / nombre(76)
                x1 = 44.6 + 32 * u
                y1 = 62.6 - 4.4 * math.sin(math.pi * u) + alea.uniform(0, 1)
                x2 = 34 + 52 * u + alea.uniform(-1.4, 1.4)
                l = alea.uniform(0.45, 1.0)
                c = alea.choice(("#FFFFFF", "#D2FFFA", "#8EE6F2", "#4EB2E2"))
                trait(
                    trace(
                        (x1, y1),
                        (
                            x1 + 0.15 * (x2 - x1),
                            y1 + 14,
                            x1 + l * (x2 - x1),
                            y1 + 33 * l,
                        ),
                        ferme=False,
                    ),
                    rgba(c, alea.randint(90, 200)),
                    alea.uniform(0.2, 0.8),
                )
        for k in range(8):  # brisants sur la passe
            u = k / 7
            x, y = 45 + 31 * u, 63.0 - 4.6 * math.sin(math.pi * u)
            courbe(
                x - 1.6,
                y + 0.3,
                x,
                y - 0.6,
                x + 1.6,
                y + 0.3,
                rgba("#FFFFFF", 170),
                0.4,
            )

    def morne():
        alea = random.Random(1835)
        remplir(
            trace(
                (62, 34),
                (70, 30.6, 80, 31.4),
                (90, 28.4, 103, 29.6),
                (103, 36),
                (62, 36),
            ),
            degrade(0, 28, 0, 36, "#A8C2D8", "#8EB2BE"),
        )
        ile = trace(
            (20, 41.4),
            (24, 36.4, 36, 34.8),
            (52, 33.4, 68, 34.6),
            (84, 35.6, 103, 34.4),
            (103, 40.4),
            (88, 41.4, 76, 44.6),
            (64, 49.4, 50, 49.2),
            (30, 49.0, 20, 41.4),
        )
        remplir(
            trace(
                (18.6, 41.6),
                (22.6, 35.6, 36, 34.0),
                (68, 33.6),
                (103, 41.4),
                (88, 42.6, 76.6, 45.8),
                (64, 50.6, 50, 50.4),
                (28.6, 50.2, 18.6, 41.6),
            ),
            "#FFF2D2",
        )
        remplir(ile, degrade(0, 34, 0, 50, "#4E9E62", "#3E9E52", "#7ECA5E"))
        for _ in range(nombre(70)):
            x, y = alea.uniform(26, 98), alea.uniform(37, 47)
            if y < 48 - 0.004 * (x - 50) ** 2 and (x < 72 or y < 39.6):
                feuillu(x, y, 1.6, 0.9, "#1E6E4A", "#3E9E52", "#B2E26E", alea, 0.5)
        contour = trace(
            (33, 41.4),
            (36, 37.0, 38.6, 32.0),
            (39.6, 25.6, 42.4, 20.8),
            (45, 17.6, 50, 17.0),
            (56, 15.8, 60.6, 18.0),
            (64.0, 19.8, 65.6, 25.0),
            (67.0, 31.0, 72.4, 36.0),
            (76, 39.0, 80, 40.4),
            (56, 45.0, 33, 41.4),
        )
        remplir(
            contour, degrade(36, 0, 78, 0, "#7E6E86", "#B28E86", "#EEC29E", "#FFE2B2")
        )
        with decoupe(contour):
            for _ in range(nombre(90)):
                x, y = alea.uniform(36, 72), alea.uniform(17, 34)
                courbe(
                    x,
                    y,
                    x + alea.uniform(-0.6, 0.6),
                    y + 2.4,
                    x + alea.uniform(-0.8, 0.8),
                    y + alea.uniform(3, 7),
                    rgba(
                        alea.choice(("#5E4E72", "#FFF2DC", "#8E5E62", "#4E7E62")), 130
                    ),
                    alea.uniform(0.24, 0.8),
                )
            remplir(
                trace(
                    (30, 46),
                    (34, 36.6, 44, 34.0),
                    (54, 31.6, 62, 33.6),
                    (72, 34.6, 82, 42),
                    (82, 48),
                ),
                degrade(0, 32, 0, 43, "#6EAE62", "#419E54"),
            )
        for x, y, rx, ry in (
            (44, 19.6, 3.0, 1.4),
            (50, 17.2, 3.8, 1.5),
            (56, 17.0, 3.6, 1.5),
            (61.4, 19.6, 2.4, 1.4),
            (40, 36.0, 3.2, 1.8),
            (48, 35.6, 3.6, 2.0),
            (56, 34.8, 3.4, 1.8),
            (64, 35.8, 3.6, 1.9),
            (71, 38.4, 3.2, 1.7),
            (52, 39.6, 4.0, 2.0),
            (61, 40.4, 3.6, 1.8),
            (43, 40.0, 3.4, 1.8),
        ):
            feuillu(x, y, rx, ry, "#1E6E4A", "#3E9E52", "#C2E87E", alea, 0.6)

    # 1.3 -- Chamarel, timbre et nénuphars -------------------------------------

    def chamarel():
        """Dunes de cendres volcaniques aux sept teintes."""
        tons = (
            "#8E3E5E",
            "#C24E3E",
            "#E27A3E",
            "#F2AE4E",
            "#B2624E",
            "#7E4E8E",
            "#5E5EA2",
        )
        alea = random.Random(7)
        base = trace(
            (-2, 101),
            (-2, 73.6),
            (10, 69.0, 22, 71.4),
            (36, 74.6, 48, 80.0),
            (62, 85.4, 78, 85.0),
            (92, 84.0, 103, 86.0),
            (103, 101),
        )
        remplir(base, degrade(0, 68, 0, 95, "#F2AE6E", "#D8704A", "#9E3E52"))
        with decoupe(base):
            for k in range(9):
                y = 71.6 + 3.0 * k
                c = tons[k % 7]
                pts = [
                    (
                        x,
                        y
                        + 0.10 * max(0, x - 18)
                        + 1.5 * math.sin(0.12 * x + 1.7 * k)
                        + 0.6 * math.sin(0.33 * x + k),
                    )
                    for x in range(-2, 106, 6)
                ]
                haut = lisser(pts, 4)
                remplir(trace(*haut, (106, 104), (-2, 104)), rgba(c, 190))
                trait(trace(*haut, ferme=False), rgba("#FFE6C2", 150), 0.36)
            for _ in range(nombre(90)):
                x, y = alea.uniform(0, 100), alea.uniform(74, 94)
                courbe(
                    x,
                    y,
                    x + 2,
                    y + 0.6,
                    x + 4,
                    y + 2.0,
                    rgba(alea.choice(("#4E1E3E", "#FFD2A2")), 80),
                    0.2,
                )

    def blue_penny(x, y, e, angle):
        """Two pence bleu « Post Office », profil de la reine Victoria."""
        bleu, papier = "#1E3E8E", "#E2EAFA"
        with repere(x, y, e, angle):
            remplir(rect(-8.2, -9.4, 17.2, 20.2), rgba("#3E0E2E", 120))
            remplir(rect(-9, -10.4, 17.2, 20.2), "#FFF6E2")
            remplir(
                rect(-8, -9.4, 15.2, 18.2),
                degrade(-8, -9, 7, 9, "#4E7ED2", "#2E56B2", bleu),
            )
            trait(rect(-7.6, -9.0, 14.4, 17.4), papier, 0.24)
            for k in range(20 if detail else 10):
                pas = 0.6 if detail else 1.2
                ligne(-5.6, -6.6 + pas * k, 4.8, -6.6 + pas * k, rgba(papier, 80), 0.14)
            for mot, px, py, a in (
                ("POSTAGE", -4.9, -8.6, 0),
                ("TWO PENCE", -5.4, 6.7, 0),
                ("POST OFFICE", -7.4, 5.4, -90),
                ("MAURITIUS", 6.6, -5.0, 90),
            ):
                with repere(px, py, 1, a):
                    texte(mot, 0, 0, 1.32, papier, 0.2)
            for px in (-7.0, 6.0):
                for py in (-8.4, 7.6):
                    corolle(px + 0.1, py + 0.1, 0.72, 4, 45, papier, papier, 0.4)
            # Profil couronné, tourné vers la gauche
            profil = trace(
                (-1.6, 5.6),
                (-0.4, 3.4, -0.6, 2.4),
                (-2.6, 2.8, -3.2, 1.8),
                (-3.6, 1.2, -3.2, 0.7),
                (-3.9, 0.2, -3.4, -0.3),
                (-4.4, -0.8, -4.1, -1.2),
                (-3.3, -2.2, -3.4, -3.6),
                (-3.0, -5.8, -0.4, -6.0),
                (2.0, -6.1, 3.0, -4.4),
                (4.8, -4.0, 4.6, -2.2),
                (4.0, -0.8, 2.8, -1.0),
                (2.2, 0.8, 2.4, 2.2),
                (2.8, 4.0, 4.2, 5.6),
                (1.2, 7.0, -1.6, 5.6),
            )
            remplir(profil, papier)
            for k in range(5):
                courbe(
                    -2.6 + 0.6 * k,
                    -4.8 - 0.2 * k,
                    0.4 + 0.4 * k,
                    -4.6 + 0.4 * k,
                    2.6 + 0.2 * k,
                    -2.8 + 0.2 * k,
                    "#4E72C2",
                    0.2,
                )
            ligne(-3.0, -3.8, 2.6, -4.6, bleu, 0.34)
            ovale(-2.4, -1.6, 0.28, 0.2, bleu)
            courbe(-2.0, 2.2, -0.6, 2.0, 0.4, 0.8, "#4E72C2", 0.24)

    LETTRES = {
        "A": ((0, 1), (0.5, 0), (1, 1), (0.8, 0.62), (0.2, 0.62)),
        "C": (
            (1, 0.12),
            (0.7, 0),
            (0.25, 0),
            (0, 0.25),
            (0, 0.75),
            (0.25, 1),
            (0.7, 1),
            (1, 0.88),
        ),
        "E": ((1, 0), (0, 0), (0, 0.5), (0.8, 0.5), (0, 0.5), (0, 1), (1, 1)),
        "F": ((1, 0), (0, 0), (0, 0.5), (0.8, 0.5), (0, 0.5), (0, 1)),
        "G": (
            (1, 0.12),
            (0.7, 0),
            (0.25, 0),
            (0, 0.25),
            (0, 0.75),
            (0.25, 1),
            (1, 1),
            (1, 0.55),
            (0.6, 0.55),
        ),
        "I": ((0.5, 0), (0.5, 1)),
        "M": ((0, 1), (0, 0), (0.5, 0.6), (1, 0), (1, 1)),
        "N": ((0, 1), (0, 0), (1, 1), (1, 0)),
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
        "P": ((0, 1), (0, 0), (0.7, 0), (1, 0.25), (0.7, 0.5), (0, 0.5)),
        "R": (
            (0, 1),
            (0, 0),
            (0.7, 0),
            (1, 0.25),
            (0.7, 0.5),
            (0, 0.5),
            (0.5, 0.5),
            (1, 1),
        ),
        "S": (
            (1, 0.12),
            (0.7, 0),
            (0.25, 0),
            (0, 0.22),
            (0.25, 0.48),
            (0.75, 0.52),
            (1, 0.78),
            (0.75, 1),
            (0.25, 1),
            (0, 0.88),
        ),
        "T": ((0, 0), (1, 0), (0.5, 0), (0.5, 1)),
        "U": ((0, 0), (0, 0.75), (0.25, 1), (0.75, 1), (1, 0.75), (1, 0)),
        "W": ((0, 0), (0.25, 1), (0.5, 0.35), (0.75, 1), (1, 0)),
    }

    def texte(mot, x, y, h, c, ep):
        """Petit alphabet en bâtons, sans police de caractères."""
        for lettre in mot:
            if lettre in LETTRES:
                trait(
                    trace(
                        *[(x + 0.58 * h * a, y + h * b) for a, b in LETTRES[lettre]],
                        ferme=False
                    ),
                    c,
                    ep,
                )
            x += 0.82 * h

    def nenuphars():
        """Victoria des bassins de Pamplemousses."""
        bassin = trace((62, 96), (63, 87, 76, 85.6), (88, 80.6, 103, 82.0), (103, 96))
        remplir(bassin, degrade(0, 81, 0, 94, "#8EDCD8", "#2E9EA2", "#0E5E72"))
        trait(
            trace((62, 95), (63, 87, 76, 85.6), (88, 80.6, 103, 82.0), ferme=False),
            "#FFE6C2",
            0.7,
        )
        for x, y, r in ((91.0, 85.6, 9.4), (74.4, 90.0, 7.2), (101, 92.6, 8.0)):
            ovale(x, y + 0.9, r, 0.3 * r, "#7E1E4E")
            ovale(x, y, r, 0.3 * r, "#C2566E")
            ovale(
                x,
                y + 0.1,
                0.94 * r,
                0.26 * r,
                radial(x, y, r, "#C2F28E", "#5EBE5E", "#2E8E52"),
            )
            for k in range(12):
                a = math.tau * k / 12
                ligne(
                    x,
                    y,
                    x + 0.9 * r * math.cos(a),
                    y + 0.25 * r * math.sin(a),
                    rgba("#E2FFBE", 150),
                    0.2,
                )
        with repere(83.4, 89.4, 1):
            for n, r, c1, c2, h in (
                (9, 4.6, "#FF9EC6", "#FFFFFF", 0.0),
                (7, 3.4, "#FFC2DC", "#FFFFFF", -0.6),
            ):
                for k in range(n):
                    a = math.radians(-90 + 150 * ((k + 0.5) / n * 2 - 1) * 0.6)
                    with repere(0, h, 1, math.degrees(a) + 90):
                        remplir(
                            trace(
                                (0, 0), (1.3, -0.5 * r, 0, -r), (-1.3, -0.5 * r, 0, 0)
                            ),
                            degrade(0, 0, 0, -r, c2, c1),
                        )
            ovale(0, -0.9, 1.0, 0.7, "#FFC82E")

    def pigeon_rose(x, y, e, sens):
        rose, brun, clair = "#FFB2B2", "#9E5E52", "#FFE2DC"
        with repere(x, y, e, 0, sens):
            remplir(
                trace((-5, -3.4), (-10.6, 0.4), (-9.2, 1.6), (-3.4, -1.0)), "#C2625E"
            )
            corps = trace(
                (-6.0, -3.0),
                (-4.6, -7.4, 0, -8.0),
                (1.8, -9.0, 2.2, -11.2),
                (2.6, -13.8, 4.8, -13.6),
                (6.8, -13.2, 6.6, -10.8),
                (6.6, -6.8, 4.6, -3.6),
                (2.0, -0.4, -1.8, -0.8),
                (-5.0, -1.0, -6.0, -3.0),
            )
            remplir(corps, degrade(-4, -10, 5, 0, clair, rose, "#E28E92"))
            remplir(
                trace(
                    (1.0, -6.8),
                    (-2, -8.6, -5.6, -4.0),
                    (-8.0, -1.0),
                    (-2.4, -1.4, 0.4, -3.4),
                    (1.8, -5.0, 1.0, -6.8),
                ),
                degrade(-7, 0, 1, 0, "#7E4246", brun, "#C28272"),
            )
            remplir(
                trace((6.4, -12.4), (8.2, -11.7), (6.4, -11.0)),
                degrade(6.4, 0, 8.2, 0, "#E2485E", "#FFF2DC"),
            )
            ovale(5.2, -12.0, 0.62, 0.62, "#E2485E")
            ovale(5.2, -12.0, 0.38, 0.38, "#1A0C14")
            ovale(5.3, -12.2, 0.13, 0.13, "#FFFFFF")
            for px in (-0.4, 1.4):
                ligne(px, -1.2, px + 0.2, 0.8, "#E2485E", 0.44)
                ligne(px - 0.6, 0.9, px + 1.2, 0.9, "#E2485E", 0.36)

    # 1.4 -- Le dodo -----------------------------------------------------------

    def dodo(x, y, e):
        gris, clair, ombre = "#8EA0B8", "#E2E8EE", "#4E5E86"
        alea = random.Random(1598)
        with repere(x, y, e):
            halo(0, 0.6, 15, 1.7, "#4E0E3E", 220)
            # Croupion en plumet
            for k in range(15):
                a = math.radians(-172 + 9.4 * k)
                courbe(
                    -11.4,
                    -17.6,
                    -11.4 + 4.0 * math.cos(a),
                    -17.6 + 4.8 * math.sin(a),
                    -12.2 + 6.4 * math.cos(a) - 1.0,
                    -17.8 + 6.0 * math.sin(a) + 1.8,
                    ("#FFFFFF", "#E2E8F2", "#C2CCE2")[k % 3],
                    1.5,
                )
            # Pattes jaunes robustes
            for px, f in ((-2.2, 0.35), (4.0, 0.0)):
                patte = trace(
                    (px - 1.6, -9),
                    (px - 1.0, -4, px - 1.1, -0.9),
                    (px + 1.2, -0.9),
                    (px + 1.2, -4, px + 1.9, -9),
                )
                remplir(
                    patte,
                    degrade(
                        px - 1.4,
                        0,
                        px + 1.6,
                        0,
                        mix("#FFE27E", "#5E3E4E", f),
                        mix("#F2B23E", "#5E3E4E", f),
                        mix("#B2722E", "#5E3E4E", f),
                    ),
                )
                for k in range(5):
                    ligne(
                        px - 1.0,
                        -7.4 + 1.4 * k,
                        px + 1.2,
                        -7.2 + 1.4 * k,
                        rgba("#8E5A2E", 170),
                        0.2,
                    )
                for dx, dy in ((-2.6, 0.5), (0.3, 1.2), (3.2, 0.6)):
                    remplir(
                        ruban(
                            lisser(
                                [(px, -1.0), (px + 0.6 * dx, -0.3), (px + dx, dy)], 5
                            ),
                            (0.95, 0.85, 0.6),
                        ),
                        mix("#F2B23E", "#5E3E4E", f),
                    )
                    remplir(
                        trace(
                            (px + dx - 0.4, dy - 0.5),
                            (px + dx + 0.9 * (1 if dx > 0 else -1), dy + 0.5),
                            (px + dx - 0.2, dy + 0.5),
                        ),
                        "#4E3242",
                    )
            # Corps, cou et tête d'un seul contour
            corps = trace(
                (-12.6, -14.0),
                (-13.4, -22.4, -5.4, -24.8),
                (0.4, -26.4, 3.4, -29.4),
                (4.8, -33.0, 4.6, -37.2),
                (4.4, -42.4, 8.6, -43.8),
                (13.0, -44.8, 15.0, -41.0),
                (16.0, -38.4, 14.2, -36.4),
                (12.6, -34.4, 12.4, -30.4),
                (13.2, -24.4, 12.4, -18.6),
                (11.4, -9.6, 3.0, -6.6),
                (-3.4, -4.8, -8.4, -7.6),
                (-12.2, -9.6, -12.6, -14.0),
            )
            remplir(corps, degrade(-10, -10, 12, -30, ombre, gris, clair, "#FFF6E8"))
            with decoupe(corps):
                for j in range(9):
                    for i in range(13):
                        px = -12 + 2.1 * i + 1.0 * (j % 2) + alea.uniform(-0.3, 0.3)
                        py = -25 + 2.2 * j + alea.uniform(-0.3, 0.3)
                        courbe(
                            px,
                            py,
                            px + 0.9,
                            py + 1.3,
                            px + 1.9,
                            py + 0.1,
                            rgba(alea.choice((ombre, "#FFFFFF", gris)), 120),
                            0.3,
                        )
                for _ in range(nombre(50)):
                    px, py = alea.uniform(4.6, 14), alea.uniform(-43, -27)
                    courbe(
                        px,
                        py,
                        px + 0.2,
                        py + 0.8,
                        px - 0.2,
                        py + 1.5,
                        rgba(alea.choice((ombre, "#FFFFFF")), 130),
                        0.2,
                    )
                halo(9.6, -21, 5, 8, "#FFFFFF", 110)
            # Petite aile inutile
            aile = trace(
                (1.4, -21.6),
                (-3.4, -23.4, -7.4, -18.6),
                (-9.0, -15.6, -9.4, -12.6),
                (-7.4, -13.6, -6.6, -13.4),
                (-5.8, -11.8, -5.0, -11.4),
                (-4.4, -12.6, -3.6, -12.8),
                (-2.6, -11.6, -1.6, -11.6),
                (2.4, -14.4, 1.4, -21.6),
            )
            remplir(aile, degrade(-9, -12, 1, -21, "#FFFFFF", "#D2DCE8", gris))
            for k in range(4):
                courbe(
                    0.4,
                    -19.8 + 1.0 * k,
                    -3.6,
                    -19.0 + 1.0 * k,
                    -7.6 + 1.6 * k,
                    -14.0 + 0.5 * k,
                    rgba(ombre, 170),
                    0.32,
                )
            # Masque nu et bec crochu
            masque = trace(
                (8.6, -43.0),
                (12.8, -44.0, 14.6, -40.8),
                (15.2, -38.4, 13.6, -36.8),
                (10.6, -36.6, 9.2, -38.2),
                (7.4, -40.4, 8.6, -43.0),
            )
            remplir(masque, degrade(8, -43, 14, -37, "#F2E2D8", "#C2AEB2"))
            haut = trace(
                (13.0, -42.2),
                (18.4, -43.6, 22.6, -40.4),
                (26.6, -39.8, 26.4, -35.4),
                (25.8, -33.0, 24.0, -32.6),
                (24.6, -35.4, 22.4, -36.4),
                (17.4, -37.4, 13.0, -37.6),
            )
            bas = trace(
                (12.8, -38.0),
                (18.4, -37.6, 23.0, -36.2),
                (22.6, -34.0, 18.6, -34.8),
                (14.6, -35.2, 12.8, -38.0),
            )
            remplir(bas, degrade(13, 0, 23, 0, "#E2C27E", "#A8725E"))
            remplir(
                haut, degrade(13, 0, 26, 0, "#FFF2C2", "#E2C27E", "#8E6E62", "#3E2E3E")
            )
            courbe(13.4, -37.8, 18.6, -37.9, 23.2, -36.2, "#5E3E4E", 0.36)
            remplir(
                trace(
                    (17.4, -40.6),
                    (18.8, -41.0, 19.4, -40.2),
                    (18.2, -39.8, 17.4, -40.6),
                ),
                "#5E3E4E",
            )
            ovale(11.4, -40.4, 1.5, 1.5, "#FFF2C2")
            ovale(11.5, -40.4, 1.05, 1.1, "#F2A23E")
            ovale(11.6, -40.4, 0.68, 0.74, "#1A0E1A")
            ovale(11.3, -40.8, 0.26, 0.26, "#FFFFFF")
            courbe(9.8, -42.0, 11.2, -42.8, 12.8, -41.8, ombre, 0.4)
            # Couronne d'hibiscus
            for k in range(3):
                corolle(
                    6.4 + 1.9 * k,
                    -43.0 - 0.9 * math.sin(math.pi * k / 2),
                    1.5,
                    5,
                    25 * k,
                    ("#FF5E8E", "#FFFFFF", "#FF8E3E")[k],
                    "#C2203E",
                    0.72,
                )
                ovale(
                    6.4 + 1.9 * k,
                    -43.0 - 0.9 * math.sin(math.pi * k / 2),
                    0.34,
                    0.34,
                    "#FFE28E",
                )

    def frise():
        """Hibiscus et frangipaniers d'une jupe de séga."""
        painter.fillRect(
            QRectF(0, 93.2, 100, 6.8),
            degrade(
                0, 0, 100, 0, "#E2284E", "#FF6E2E", "#E22E7E", "#7E2EA2", "#E2284E"
            ),
        )
        for y in (93.2, 99.5):
            painter.fillRect(QRectF(0, y, 100, 0.5), QColor("#FFE28E"))
        for k in range(14):
            x = 3.6 + 7.2 * k
            y = 96.6 + 0.5 * (1 if k % 2 else -1)
            for a in (20, 160, 200, 340):
                feuille(x, y, a, 3.3, 0.7, "#FFE28E", "#FFC23E")
            corolle(
                x,
                y,
                2.3,
                5,
                18 * k,
                "#FFFFFF" if k % 2 else "#FFD23E",
                "#FFD23E" if k % 2 else "#FF5E3E",
                0.66,
            )
            ovale(x, y, 0.4, 0.4, "#E2284E")
            ovale(x + 3.6, 96.6, 0.36, 0.36, "#FFFFFF")

    def drapeau():
        l, h = 22.5, 15.0
        with cadre_drapeau(l, h):
            for k, c in enumerate(("#EA2839", "#1A206D", "#FFD500", "#00A551")):
                painter.fillRect(QRectF(0, k * h / 4, l, h / 4 + 0.05), QColor(c))

    # 1.5 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        lagon()
        morne()
        volee([(33, 23, 0.8), (29, 26, 0.6), (36, 27.6, 0.6)], "#3E4E8E")
        chamarel()
        blue_penny(52.0, 84.6, 0.66, 8)
        nenuphars()
        pigeon_rose(92.0, 84.4, 0.92, -1)
        dodo(21.0, 89.6, 1.12)
        assombrir_bords("#0E1E5E", 100)
        frise()
        drapeau()
    finally:
        painter.restore()
