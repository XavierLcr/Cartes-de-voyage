################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.249 – États-Unis                                                         #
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


def draw_united_states_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    La statue de la Liberté, déjà grande voyageuse (elle est arrivée de France en 214 caisses),
    prend le volant pour les cent ans de la Route 66, un bison à ses côtés. À New York, son
    socle vide annonce « Back soon » ; à l'ouest l'attendent Monument Valley et le Golden Gate.
    Pygargue à tête blanche en éclaireur ; frise en patchwork.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (58.0, 30.0)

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

    # 1.2 -- Ciel de carte postale, de New York au Pacifique -------------------

    def lettres(texte, x, y, h, c, ep):
        """Capitales et chiffres en lignes brisées."""
        formes = {
            "A": (((0, 4), (1.1, 0), (2.2, 4)), ((0.45, 2.7), (1.75, 2.7))),
            "B": (
                (
                    (0, 0),
                    (1.6, 0.2),
                    (1.8, 1.0),
                    (1.4, 1.9),
                    (0, 1.9),
                    (1.7, 2.1),
                    (2.0, 3.0),
                    (1.6, 3.9),
                    (0, 4),
                    (0, 0),
                ),
            ),
            "C": (
                (
                    (2.1, 0.7),
                    (1.5, 0),
                    (0.6, 0),
                    (0, 0.8),
                    (0, 3.2),
                    (0.6, 4),
                    (1.5, 4),
                    (2.1, 3.3),
                ),
            ),
            "E": (((2, 0), (0, 0), (0, 4), (2, 4)), ((0, 2), (1.6, 2))),
            "K": (((0, 0), (0, 4)), ((2, 0), (0, 2.3), (2, 4))),
            "L": (((0, 0), (0, 4), (2, 4)),),
            "M": (((0, 4), (0, 0), (1.2, 2.2), (2.4, 0), (2.4, 4)),),
            "N": (((0, 4), (0, 0), (2, 4), (2, 0)),),
            "O": (
                (
                    (0.6, 0),
                    (1.5, 0),
                    (2.1, 0.8),
                    (2.1, 3.2),
                    (1.5, 4),
                    (0.6, 4),
                    (0, 3.2),
                    (0, 0.8),
                    (0.6, 0),
                ),
            ),
            "S": (
                (
                    (2, 0.6),
                    (1.4, 0),
                    (0.6, 0),
                    (0, 0.7),
                    (0.3, 1.6),
                    (1.7, 2.3),
                    (2, 3.2),
                    (1.4, 4),
                    (0.6, 4),
                    (0, 3.4),
                ),
            ),
            "T": (((0, 0), (2.2, 0)), ((1.1, 0), (1.1, 4))),
            "Y": (((0, 0), (1.1, 1.9), (2.2, 0)), ((1.1, 1.9), (1.1, 4))),
            "1": (((0.3, 0.9), (1.2, 0), (1.2, 4)),),
            "6": (
                (
                    (1.8, 0.2),
                    (0.4, 1.4),
                    (0, 2.8),
                    (0.5, 3.9),
                    (1.5, 4),
                    (2, 3.1),
                    (1.6, 2.1),
                    (0.7, 2.0),
                    (0.1, 2.6),
                ),
            ),
            "8": (
                (
                    (1, 1.9),
                    (0.2, 1.3),
                    (0.3, 0.3),
                    (1, 0),
                    (1.7, 0.3),
                    (1.8, 1.3),
                    (1, 1.9),
                    (0, 2.8),
                    (0.3, 3.8),
                    (1, 4),
                    (1.7, 3.8),
                    (2, 2.8),
                    (1, 1.9),
                ),
            ),
        }
        for signe in texte:
            for points in formes.get(signe, ()):
                trait(
                    trace(
                        *[(x + px * h / 4, y + py * h / 4) for px, py in points],
                        ferme=False
                    ),
                    c,
                    ep,
                )
            x += 0.76 * h if signe != " " else 0.42 * h

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 48),
            degrade(0, 0, 0, 47, "#0E6EA8", "#3EB2C2", "#C2E2BE", "#FFD88E", "#FFA25E"),
        )
        x, y = SOLEIL
        rayons(x, y, 26, 96, "#FFF6CE", 95)
        halo(x, y, 28, 26, "#FFF6BE", 235)
        ovale(x, y, 13.0, 13.0, "#FFF8D2")
        alea = random.Random(66)
        for cx, cy, l, h in (
            (33.0, 10.0, 6.4, 3.0),
            (72.0, 26.0, 5.0, 2.2),
            (31.0, 27.0, 4.6, 2.0),
        ):
            nuage(cx, cy, l, h, "#FFFFFF", "#FFE8C2", "#E2A28E", alea, 20)

    def immeuble(x, l, haut, c, alea, base=47.5):
        remplir(
            rect(x, haut, l, base - haut),
            degrade(x, 0, x + l, 0, mix(c, "#2E2E6E", 0.3), c, mix(c, "#FFE2B2", 0.4)),
        )
        for j in range(int((base - haut - 1.4) / 1.3)):
            for k in range(max(2, int(l / 0.95))):
                if alea.random() < 0.62:
                    ligne(
                        x + 0.55 + 0.95 * k,
                        haut + 1.0 + 1.3 * j,
                        x + 0.55 + 0.95 * k,
                        haut + 1.6 + 1.3 * j,
                        alea.choice(("#FFE28E", "#FFF6CE", "#3E4E8E")),
                        0.36,
                    )

    def new_york():
        """One World Trade Center, Empire State et Chrysler Building."""
        alea = random.Random(1931)
        for x, l, haut in (
            (-1, 4, 36),
            (3.4, 3, 33.6),
            (12.6, 3.4, 34.4),
            (19.6, 3.4, 33.4),
            (22.6, 3.0, 36.6),
            (25.2, 3.6, 34.8),
            (28.4, 3.4, 38.6),
        ):
            immeuble(x, l, haut, "#8E9EC2", alea)
        remplir(
            trace((-0.4, 47), (0.2, 25.4), (3.6, 25.4), (4.6, 47)),
            degrade(0, 0, 4.6, 0, "#5E7EB2", "#A2CAD8", "#FFE8C2"),
        )
        remplir(trace((0.2, 25.4), (2.4, 47), (4.6, 47)), rgba("#FFFFFF", 60))
        ligne(1.9, 25.4, 1.9, 19.6, "#5E7EB2", 0.4)
        # Empire State Building
        for x, l, haut in ((5.6, 8.0, 37.0), (6.6, 6.0, 28.0), (7.6, 4.0, 24.6)):
            immeuble(x, l, haut, "#7E8AB8", alea)
        remplir(trace((8.4, 24.8), (8.8, 22.6), (10.4, 22.6), (10.8, 24.8)), "#A2AACA")
        remplir(trace((9.1, 22.8), (9.6, 16.4), (10.1, 22.8)), "#5E6EA2")
        # Chrysler Building
        immeuble(14.6, 4.8, 30.0, "#8E92BE", alea)
        remplir(
            trace((14.8, 30.2), (15.4, 25.4, 17.0, 19.0), (18.6, 25.4, 19.2, 30.2)),
            degrade(14.8, 0, 19.2, 0, "#7E8EB2", "#F2F6FA", "#FFE2B2"),
        )
        for k in range(4):
            y, w = 29.8 - 1.5 * k, 1.9 - 0.42 * k
            trait(
                trace((17 - w, y), (17, y - 3.0 + 0.3 * k, 17 + w, y), ferme=False),
                "#4E5E92",
                0.3,
            )

    def baies():
        alea = random.Random(1937)
        remplir(
            rect(-1, 44.6, 34, 14),
            degrade(0, 44.6, 0, 55, "#FFD29E", "#5EB2BE", "#1E6E9E"),
        )
        vagues(45.2, 54, ("#FFF6D2", "#8EDCD2", "#1E5E92"), alea, 60, 0, 32)
        remplir(
            rect(70, 44.6, 32, 14),
            degrade(0, 44.6, 0, 55, "#FFD29E", "#4EAEC2", "#1E669E"),
        )
        vagues(45.2, 54, ("#FFF6D2", "#8EDCD2", "#1E5E92"), alea, 60, 72, 101)

    def socle_vide():
        """Liberty Island sans sa statue : « Back soon »."""
        x = 21.4
        ovale(x, 51.6, 6.8, 1.5, "#5E9E5E")
        remplir(
            trace((x - 5.4, 51.4), (x - 4.6, 48.4), (x + 4.6, 48.4), (x + 5.4, 51.4)),
            degrade(x - 5, 0, x + 5, 0, "#8E7E8E", "#E2CEB2", "#FFE8C2"),
        )
        remplir(
            trace((x - 3.5, 48.6), (x - 2.9, 40.4), (x + 2.9, 40.4), (x + 3.5, 48.6)),
            degrade(x - 3.5, 0, x + 3.5, 0, "#A28E92", "#E8D6BA", "#FFF2D2"),
        )
        remplir(rect(x - 3.5, 39.4, 7.0, 1.3), "#FFF2D8")
        remplir(rect(x - 3.6, 46.6, 7.2, 0.7), "#FFF2D8")
        for k in range(4):
            remplir(rect(x - 2.2 + 1.24 * k, 42.2, 0.74, 3.2), "#7E6A7E")
        for d in (-1.6, 1.6):
            ligne(x + d, 39.6, x + d, 35.6, "#7E4E3A", 0.6)
        with repere(x, 33.6, 1, -4):
            remplir(rect(-4.4, -3.3, 8.8, 6.6), "#7E4E3A")
            remplir(rect(-3.9, -2.8, 7.8, 5.6), "#FFFBEA")
            lettres("BACK", -3.05, -2.2, 2.0, "#C2203E", 0.44)
            lettres("SOON", -3.05, 0.3, 2.0, "#1E3E8E", 0.44)

    def butte(x, base, l, h):
        """West Mitten Butte, la « moufle » de Monument Valley."""
        alea = random.Random(3)
        talus = trace(
            (x - 1.7 * l, base),
            (x - 1.0 * l, base - 0.32 * h, x - 0.52 * l, base - 0.44 * h),
            (x + 0.74 * l, base - 0.44 * h),
            (x + 1.2 * l, base - 0.3 * h, x + 1.9 * l, base),
        )
        remplir(
            talus, degrade(x - l, 0, x + 1.4 * l, 0, "#FFA66E", "#D2664A", "#9E3E4A")
        )
        with decoupe(talus):
            for k in range(5):
                y = base - 0.37 * h + 0.085 * h * k
                courbe(
                    x - 2 * l,
                    y + 1.2,
                    x,
                    y - 0.5,
                    x + 2 * l,
                    y + 1.2,
                    rgba("#7E2E3E", 80),
                    0.3,
                )
        mur = trace(
            (x - 0.52 * l, base - 0.42 * h),
            (x - 0.47 * l, base - 0.86 * h),
            (x - 0.38 * l, base - 0.96 * h),
            (x - 0.12 * l, base - 0.95 * h),
            (x - 0.1 * l, base - h),
            (x + 0.24 * l, base - 0.99 * h),
            (x + 0.3 * l, base - 0.92 * h),
            (x + 0.42 * l, base - 0.9 * h),
            (x + 0.45 * l, base - 0.52 * h),
            (x + 0.56 * l, base - 0.52 * h),
            (x + 0.58 * l, base - 0.82 * h),
            (x + 0.68 * l, base - 0.84 * h),
            (x + 0.74 * l, base - 0.42 * h),
        )
        remplir(
            mur,
            degrade(x - 0.5 * l, 0, x + 0.74 * l, 0, "#FFB27E", "#D66C4C", "#963E4A"),
        )
        with decoupe(mur):
            for _ in range(nombre(16)):
                u, y = x + alea.uniform(-0.45, 0.7) * l, base - h * alea.uniform(
                    0.62, 0.92
                )
                ligne(
                    u,
                    y,
                    u + 0.1,
                    y + alea.uniform(0.1, 0.3) * h,
                    rgba(alea.choice(("#7E2E3E", "#FFCE9E")), 130),
                    alea.uniform(0.2, 0.5),
                )
            ligne(
                x - l, base - 0.8 * h, x + l, base - 0.78 * h, rgba("#FFD2A2", 130), 0.4
            )

    def golden_gate():
        rouge, ombre = "#E8502E", "#A82E32"
        remplir(trace((86, 47), (92, 43.4, 101, 42.6), (101, 48), (84, 48)), "#A88A5E")
        cables = trace(
            (101, 32.6),
            (97.6, 38.0, 92.6, 25.0),
            (90.6, 40.6, 82.6, 34.6),
            (80.6, 41, 77, 43.4),
            ferme=False,
        )
        tablier = trace((101, 41.6), (74, 44.4), (74, 45.2), (101, 43.4))
        for k in range(27):
            p = cables.pointAtPercent(0.02 + 0.92 * k / 26)
            ligne(
                p.x(), p.y(), p.x(), 41.6 + (101 - p.x()) * 0.104, rgba(rouge, 190), 0.2
            )
        trait(cables, rouge, 0.56)
        for x, haut, bas, w, e in (
            (82.6, 34.0, 47.6, 1.0, 0.5),
            (92.6, 24.0, 51.0, 1.8, 0.95),
        ):
            remplir(rect(x - w - 0.6 * e, bas - 0.8, 2 * w + 1.2 * e, 1.4), "#F2DEC2")
            for s in (-1, 1):
                remplir(
                    rect(x + s * w - 0.5 * e, haut, e, bas - haut),
                    degrade(
                        x + s * w - 0.5 * e,
                        0,
                        x + s * w + 0.5 * e,
                        0,
                        "#FF7E4E",
                        rouge,
                        ombre,
                    ),
                )
            for k in range(5):
                y = haut + 0.5 + (bas - haut) * (0.0, 0.16, 0.33, 0.5, 0.78)[k]
                remplir(rect(x - w, y, 2 * w, 1.1 * e), ombre if k % 2 else rouge)
        remplir(tablier, degrade(0, 41, 0, 45, "#FF7E4E", rouge, ombre))

    # 1.3 -- Le désert et la Route 66 ------------------------------------------

    def desert():
        alea = random.Random(1926)
        contour = trace(
            (-1, 101),
            (-1, 55.6),
            (10, 53.6, 24, 53.0),
            (40, 50.0, 56, 49.4),
            (76, 49.6, 88, 52.4),
            (96, 53.6, 101, 53.0),
            (101, 101),
        )
        remplir(
            contour, degrade(0, 49, 0, 93, "#FFC27E", "#F2905A", "#D2603E", "#8E3246")
        )
        with decoupe(contour):
            for _ in range(nombre(150)):
                y = 52 + 42 * alea.random() ** 1.1
                x, l = alea.uniform(-2, 102), 0.05 * (y - 46) * alea.uniform(0.6, 2.2)
                courbe(
                    x - l,
                    y,
                    x,
                    y - 0.3 * l,
                    x + l,
                    y,
                    rgba(alea.choice(("#FFDCA2", "#A83E46", "#FFB27E")), 130),
                    alea.uniform(0.15, 0.4),
                )
            remplir(
                trace((43, 49), (57, 49), (104, 94), (-4, 94)),
                degrade(0, 49, 0, 94, "#A88A92", "#6E5A72", "#4A3E5A"),
            )
            for s in (-1, 1):
                remplir(
                    trace(
                        (50 + 6.4 * s, 49),
                        (50 + 6.6 * s, 49),
                        (50 + 51.4 * s, 94),
                        (50 + 49.0 * s, 94),
                    ),
                    "#FFF6E2",
                )
            for d in (-0.9, 0.9):
                remplir(
                    trace(
                        (50 + 0.1 * d, 49),
                        (50 + 0.2 * d, 49),
                        (50 + 1.5 * d, 94),
                        (50 + 0.7 * d, 94),
                    ),
                    "#FFC92E",
                )
        for x, y, r in (
            (3.0, 57.6, 1.7),
            (12.0, 56.4, 1.3),
            (98.4, 57.4, 1.8),
            (1.0, 76.0, 2.4),
            (99.0, 78.6, 2.6),
            (7.4, 66.0, 1.6),
        ):
            feuillu(x, y, r, 0.62 * r, "#5E6E4E", "#8EA25E", "#D2D28E", alea, 0.8)

    def panneau_66(x, y, e):
        """Écusson de la Route 66."""
        ligne(x, y + 3, x, 90.6, "#8E8A9E", 1.1)
        ligne(x - 0.25, y + 3, x - 0.25, 90.6, "#F2F2F6", 0.3)
        halo(x, 90.8, 3.4, 0.7, "#6E2A3E", 190)
        demi = (
            (50, 2.0),
            (65, 9, 79, 1.6),
            (98, 21),
            (88, 40, 95, 56),
            (102, 88, 72, 89.4),
            (58, 90, 50, 98),
        )
        ecu = trace(
            (50, 2.0),
            (65, 9, 79, 1.6),
            (98, 21),
            (87, 38, 95.6, 56),
            (102, 87, 72, 89.4),
            (58, 90, 50, 98),
            (42, 90, 28, 89.4),
            (-2, 87, 4.4, 56),
            (13, 38, 2, 21),
            (21, 1.6),
            (35, 9, 50, 2.0),
        )
        with repere(x - 7.6 * e, y - 7.6 * e, 0.152 * e):
            trait(ecu, "#241A2E", 9)
            remplir(ecu, "#FFFFFF")
            trait(ecu, "#FFFFFF", 3)
            trait(ecu, "#241A2E", 2)
            for d in (0, 44):
                trait(
                    trace((34.6 + d, 25), (13 + d, 44, 14.6 + d, 61), ferme=False),
                    "#241A2E",
                    8.2,
                )
                anneau = QPainterPath()
                anneau.addEllipse(QPointF(28.4 + d, 62), 13.8, 12.6)
                trait(anneau, "#241A2E", 8.2)

    def enseigne(x, y):
        """Enseigne de motel, flèche à ampoules."""
        halo(x, 91.0, 4.4, 0.8, "#6E2A3E", 190)
        for d in (-1.8, 1.8):
            remplir(
                rect(x + d - 0.45, y + 20, 0.9, 91 - y - 20),
                degrade(x + d - 0.45, 0, x + d + 0.45, 0, "#FFFFFF", "#8E92AE"),
            )
        fleche = trace(
            (x + 2.6, y + 12),
            (x + 6.6, y + 8.4, x + 6.6, y + 2.4),
            (x + 6.2, y - 6.0, x - 2.6, y - 5.8),
            (x - 7.0, y - 5.4, x - 8.0, y - 1.4),
            (x - 10.4, y - 2.0),
            (x - 7.6, y + 4.4),
            (x - 3.0, y - 0.4),
            (x - 5.4, y - 0.8),
            (x - 4.8, y - 3.0, x - 2.4, y - 2.9),
            (x + 3.6, y - 3.0, x + 3.6, y + 2.4),
            (x + 3.4, y + 5, x + 2.6, y + 6),
        )
        trait(fleche, "#FFF6E2", 0.9)
        remplir(fleche, degrade(x - 9, 0, x + 6, 0, "#FFC92E", "#FF8E2E"))
        for t in range(10):
            a = math.radians(-4 - 16.0 * t)
            px, py = (x - 0.6 + 5.2 * math.cos(a), y + 1.0 + 5.3 * math.sin(a))
            ovale(px, py, 0.46, 0.46, "#FFFFFF")
        panneau = QPainterPath()
        panneau.addRoundedRect(QRectF(x - 3.4, y - 0.6, 6.8, 26.0), 3.2, 3.2)
        trait(panneau, "#FFF6E2", 1.0)
        remplir(panneau, degrade(x - 3.4, 0, x + 3.4, 0, "#2EBEC2", "#0E7E9E"))
        for k, signe in enumerate("MOTEL"):
            yy = y + 2.9 + 4.9 * k
            ovale(x, yy, 2.25, 2.25, "#FFFBEA")
            lettres(
                signe,
                x - (0.78 if signe == "M" else 0.68),
                yy - 1.3,
                2.6,
                "#D2204A",
                0.52,
            )
        halo(x, y - 6.8, 4.4, 4.4, "#FFF2A2", 200)
        remplir(etoile(x, y - 6.8, 2.7, 0.36, 8), "#FFFBEA")
        remplir(etoile(x, y - 6.8, 1.9, 0.36, 8), "#F2387E")

    # 1.4 -- La décapotable et ses passagers -----------------------------------

    def pygargue(x, y, e):
        """Pygargue à tête blanche, ailes déployées."""
        brun, clair, nuit = "#5E3A2E", "#A8744E", "#3A2226"
        with repere(x, y, e, -6):
            for k in range(7):  # queue
                plume(
                    4.6,
                    2.2,
                    14 + 7.0 * k,
                    8.4 - 0.25 * abs(k - 3),
                    1.0,
                    "#FFFFFF" if k % 2 else "#EDE2DA",
                    "#C2B2B8",
                )
            for s in (-1, 1):
                bras = [(1.4 * s, -0.8), (6.4 * s, -5.6), (11.4 * s, -6.8)]
                for k in range(8):  # rémiges primaires
                    a = -62 + 17.5 * k
                    plume(
                        11.0 * s,
                        -6.2,
                        a if s > 0 else 180 - a,
                        9.2 - 0.32 * k,
                        0.98,
                        nuit if k % 2 else brun,
                        "#8E6650",
                    )
                axe = lisser(bras, 9)
                for k in range(10):  # secondaires
                    px, py = axe[int((len(axe) - 1) * (0.06 + 0.92 * k / 9))]
                    a = 82 - 1.5 * k
                    plume(
                        px,
                        py,
                        a if s > 0 else 180 - a,
                        7.2,
                        1.15,
                        brun if k % 2 else nuit,
                        "#8E6650",
                    )
                for k in range(11):  # couvertures
                    px, py = axe[int((len(axe) - 1) * (0.04 + 0.95 * k / 10))]
                    a = 78 - 1.5 * k
                    plume(
                        px,
                        py - 0.4,
                        a if s > 0 else 180 - a,
                        4.0,
                        1.0,
                        mix(brun, clair, 0.35 + 0.4 * (k % 2)),
                        None,
                    )
                remplir(ruban(axe, (1.7, 1.3, 0.9)), degrade(0, -8, 0, 1, clair, brun))
            corps = trace(
                (-4.4, -2.6),
                (-1.0, -4.0, 2.0, -2.6),
                (5.4, -0.4, 6.0, 3.2),
                (3.0, 4.6, 0, 3.4),
                (-3.4, 1.4, -4.4, -2.6),
            )
            remplir(corps, degrade(0, -4, 0, 4, clair, brun, nuit))
            for px in (0.6, 2.4):
                ligne(px, 3.2, px - 0.6, 5.0, "#FFB21E", 0.8)
                for a in (-0.8, 0, 0.8):
                    courbe(
                        px - 0.6,
                        4.8,
                        px - 0.9 + a,
                        5.4,
                        px - 0.8 + a,
                        6.2,
                        "#FFB21E",
                        0.42,
                    )
            tete = trace(
                (0.4, -3.4),
                (-2.4, -6.4, -5.6, -5.4),
                (-8.6, -4.6, -8.2, -2.4),
                (-7.0, -0.4, -4.6, -0.2),
                (-2.4, 0.8, -0.6, 1.4),
                (0.6, -0.6, 0.4, -3.4),
            )
            remplir(tete, degrade(0, -6, 0, 1, "#FFFFFF", "#FFFFFF", "#D8CAD2"))
            remplir(
                trace(
                    (-7.6, -4.2), (-10.4, -4.4, -11.2, -1.2), (-9.6, -2.2, -7.4, -1.5)
                ),
                degrade(0, -4.4, 0, -1.2, "#FFD23E", "#FF9E1E"),
            )
            ligne(-7.4, -2.2, -9.4, -2.6, "#B2621E", 0.2)
            ovale(-6.4, -3.5, 0.62, 0.6, "#FFD23E")
            ovale(-6.5, -3.5, 0.34, 0.36, "#1A1014")
            ligne(-7.6, -4.3, -5.4, -4.3, "#8E7A82", 0.36)

    def bison(x, y, e):
        """Bison de face, chapeau de cow-boy sur la tignasse."""
        alea = random.Random(2016)
        with repere(x, y, e):
            epaules = trace(
                (-12.4, 34),
                (-14.6, 14, -11.0, 2.0),
                (-7, -9.0, 0, -9.0),
                (7, -9.0, 11.0, 2.0),
                (14.6, 14, 12.4, 34),
            )
            remplir(epaules, "#7E4E34")
            rangs = 17 if detail else 9
            for j in range(rangs):  # cape de laine, mèches en rangs serrés
                t = j / (rangs - 1)
                demi, py = 7.6 + 5.2 * math.sin(min(1.57, 2.6 * t)), -3.0 + 34.0 * t
                m = 12 if detail else 8
                for k in range(m):
                    d = -1 + 2 * (k + 0.5 * (j % 2)) / (m - 0.5)
                    px, q = d * demi + alea.uniform(-0.4, 0.4), alea.uniform(1.5, 2.0)
                    ton = mix(
                        "#D09A60",
                        "#7A4A34",
                        0.62 * t + 0.3 * abs(d) + alea.uniform(-0.1, 0.1),
                    )
                    ovale(
                        px,
                        py + alea.uniform(-0.4, 0.4),
                        q,
                        1.15 * q,
                        degrade(0, py - q, 0, py + q, ton, mix(ton, "#5E3428", 0.42)),
                    )
            for s in (-1, 1):
                corne = trace(
                    (6.0 * s, -4.4),
                    (12.6 * s, -3.0, 12.2 * s, -11.6),
                    (14.8 * s, -4.4, 11.4 * s, -1.0),
                    (9.0 * s, 0.6, 6.2 * s, -0.6),
                )
                remplir(corne, degrade(0, -11, 0, 0, "#4E3E46", "#C2AE9E", "#F2E2C2"))
                remplir(
                    trace(
                        (6.4 * s, 0.4),
                        (10.0 * s, -0.6, 11.4 * s, 2.6),
                        (9.0 * s, 4.4, 6.2 * s, 3.0),
                    ),
                    "#5E3A2C",
                )
            for k in range(9):  # barbe
                d = -4.0 + k
                remplir(
                    trace(
                        (d - 1.3, 12),
                        (d + 1.3, 12),
                        (d * 0.5 + 0.3, 22.4 - 0.34 * d * d),
                    ),
                    "#3A2220" if k % 2 else "#4E2E28",
                )
            tete = trace(
                (-7.0, -6.0),
                (-8.2, 1.6, -6.4, 6.4),
                (-5.4, 9.0, -5.2, 12.0),
                (-4.6, 16.4, 0, 16.4),
                (4.6, 16.4, 5.2, 12.0),
                (5.4, 9.0, 6.4, 6.4),
                (8.2, 1.6, 7.0, -6.0),
            )
            remplir(tete, degrade(0, -6, 0, 16, "#A86E48", "#8A5439", "#5E3830"))
            ovale(0, 12.4, 4.6, 3.3, degrade(0, 9, 0, 16, "#5E4648", "#2E1E24"))
            for s in (-1, 1):
                ovale(1.9 * s, 11.6, 0.95, 0.66, "#140C12")
                ovale(3.7 * s, 3.6, 1.65, 1.75, "#2E1A1C")
                ovale(3.6 * s, 3.6, 1.2, 1.35, "#1A0E10")
                ovale(3.2 * s, 3.0, 0.48, 0.48, "#FFFFFF")
                courbe(1.9 * s, 1.6, 3.8 * s, 0.6, 5.4 * s, 2.0, "#4E2E28", 0.6)
            courbe(-3.0, 13.5, 0, 15.8, 3.0, 13.5, "#F2C2B2", 0.42)
            for _ in range(46):  # tignasse
                a, d = alea.uniform(0, math.tau), math.sqrt(alea.random())
                px, py = 7.4 * d * math.cos(a), -4.6 + 4.6 * d * math.sin(a)
                r = alea.uniform(1.4, 2.1)
                ovale(
                    px,
                    py,
                    r,
                    r,
                    radial(px - 0.4, py - 0.6, 1.5 * r, "#6E4636", "#3E2624"),
                )
            # Chapeau
            remplir(
                trace(
                    (-12.6, -9.4),
                    (-9.0, -6.2, 0, -6.4),
                    (9.0, -6.2, 12.6, -9.4),
                    (13.0, -11.6, 9.4, -10.6),
                    (0, -8.4, -9.4, -10.6),
                    (-13.0, -11.6, -12.6, -9.4),
                ),
                degrade(-12, 0, 12, 0, "#C2925E", "#F2D2A2", "#D2A26E"),
            )
            remplir(
                trace(
                    (-6.4, -9.4),
                    (-6.6, -16.6, -4.4, -17.4),
                    (-2.0, -18.0, 0, -16.2),
                    (2.0, -18.0, 4.4, -17.4),
                    (6.6, -16.6, 6.4, -9.4),
                    (0, -7.4, -6.4, -9.4),
                ),
                degrade(-6, 0, 6, 0, "#D2A26E", "#FFE8C2", "#C2925E"),
            )
            remplir(
                trace(
                    (-6.5, -9.3),
                    (-6.6, -11.6),
                    (0, -9.7, 6.6, -11.6),
                    (6.5, -9.3),
                    (0, -7.3, -6.5, -9.3),
                ),
                "#C2203E",
            )
            remplir(etoile(0, -9.4, 1.25), "#FFD23E")

    def liberte(x, y, e):
        """Miss Liberty au volant, torche levée et lunettes de star."""
        blanc, clair, vert, ombre, nuit = (
            "#E2FAEA",
            "#B2E8D2",
            "#74C4AE",
            "#3E9A8E",
            "#24686E",
        )
        with repere(x, y, e):
            # Bras droit levé et torche
            halo(-11.4, -22.6, 7.6, 8.0, "#FFE27E", 235)
            flamme = trace(
                (-11.4, -31.4),
                (-6.8, -25.6, -8.6, -20.4),
                (-11.4, -18.6, -14.2, -20.4),
                (-16.0, -25.6, -11.4, -31.4),
            )
            remplir(flamme, degrade(0, -31, 0, -19, "#FFF2A2", "#FFC92E", "#FF8E1E"))
            remplir(
                trace(
                    (-11.6, -27.4),
                    (-9.2, -23.4, -10.0, -20.4),
                    (-12.4, -20.0, -13.0, -21.6),
                    (-13.4, -24.4, -11.6, -27.4),
                ),
                "#FFFBE2",
            )
            bras = ruban(
                lisser([(-6.4, 12.6), (-9.4, 3.6), (-11.0, -5.0), (-11.2, -12.6)], 10),
                (3.1, 2.4, 1.8, 1.5),
            )
            bras.addEllipse(QPointF(-6.4, 12.6), 3.1, 3.1)
            bras.setFillRule(Qt.FillRule.WindingFill)
            remplir(bras, degrade(-13, 0, -5, 0, clair, vert, ombre))
            remplir(
                trace((-12.6, -16.8), (-10.2, -16.8), (-10.6, -7.8), (-12.0, -7.8)),
                degrade(-12.6, 0, -10.2, 0, blanc, vert, ombre),
            )
            remplir(
                trace((-14.8, -19.6), (-8.0, -19.6), (-9.6, -16.6), (-13.2, -16.6)),
                degrade(-15, 0, -8, 0, blanc, vert, ombre),
            )
            remplir(rect(-15.2, -20.4, 7.6, 1.0), clair)
            for k in range(4):
                ovale(
                    -12.8 + 0.1 * k,
                    -13.6 + 1.15 * k,
                    1.35,
                    0.72,
                    mix(clair, vert, 0.25 * k),
                )
            manche = trace(
                (-4.4, 9.4),
                (-8.0, 5.0, -8.6, 0.6),
                (-12.8, 4.0, -13.0, 9.4),
                (-12.6, 14.0, -8.8, 18.4),
                (-4.0, 17.0),
            )
            remplir(manche, degrade(-13, 0, -4, 0, clair, vert, ombre))
            for k in range(4):
                courbe(
                    -9.0 - 0.6 * k,
                    2.6 + 1.6 * k,
                    -10.0,
                    8.0 + k,
                    -7.4 + 0.3 * k,
                    14.0 + 0.8 * k,
                    rgba(nuit, 130),
                    0.34,
                )
            # Tunique à plis
            remplir(
                trace((-2.4, 4), (2.4, 4), (3.2, 10), (-3.2, 10)),
                degrade(-3, 0, 3, 0, vert, ombre),
            )
            robe = trace(
                (-9.0, 28),
                (-9.6, 14.0, -5.6, 10.4),
                (-2.6, 8.6),
                (0, 11.4, 2.8, 8.6),
                (6.8, 9.4, 9.2, 13.0),
                (11.0, 20.0, 10.0, 28),
            )
            remplir(robe, degrade(-9, 0, 10, 0, clair, vert, ombre))
            with decoupe(robe):
                for k in range(9):
                    courbe(
                        5.6 - 0.2 * k,
                        8.4 + 0.4 * k,
                        1.0 - 1.4 * k,
                        12.0 + 1.4 * k,
                        -7.0 - 0.6 * k,
                        15.0 + 2.6 * k,
                        nuit if k % 2 else blanc,
                        0.4,
                    )
            # Chevelure, visage, diadème à sept rayons
            for s in (-1, 1):
                remplir(
                    trace(
                        (0, -6.4),
                        (6.6 * s, -6.6, 6.2 * s, 0.0),
                        (6.6 * s, 4.0, 4.0 * s, 5.4),
                        (3.0 * s, 3.0),
                        (3.4 * s, -2.0),
                    ),
                    degrade(-6, 0, 6, 0, vert, ombre, nuit),
                )
            for k in range(7):
                a = math.radians(-164 + 24.7 * k)
                u, v = math.cos(a), math.sin(a)
                remplir(
                    trace(
                        (5.0 * u - 0.72 * v, -4.4 + 4.0 * v + 0.72 * u),
                        (13.4 * u, -4.4 + 11.4 * v),
                        (5.0 * u + 0.72 * v, -4.4 + 4.0 * v - 0.72 * u),
                    ),
                    degrade(-8, 0, 8, 0, clair, vert, ombre),
                )
            remplir(
                trace(
                    (-6.0, -3.0),
                    (-6.4, -9.4, 0, -9.8),
                    (6.4, -9.4, 6.0, -3.0),
                    (3.6, -6.6, 0, -6.6),
                    (-3.6, -6.6, -6.0, -3.0),
                ),
                degrade(-6, 0, 6, 0, blanc, vert, ombre),
            )
            for k in range(7):
                a = math.radians(-152 + 20.6 * k)
                ovale(5.0 * math.cos(a), -4.6 + 3.6 * math.sin(a), 0.42, 0.5, nuit)
            visage = trace(
                (-4.5, -3.6),
                (-3.4, -6.6, 0, -6.6),
                (3.4, -6.6, 4.5, -3.6),
                (4.8, 1.0, 3.4, 4.0),
                (1.8, 6.8, 0, 6.8),
                (-1.8, 6.8, -3.4, 4.0),
                (-4.8, 1.0, -4.5, -3.6),
            )
            remplir(visage, degrade(-4.6, 0, 4.6, 0, blanc, clair, vert))
            for s in (-1, 1):  # bandeaux ondulés
                for k in range(3):
                    courbe(
                        0.4 * s,
                        -6.2 + 0.2 * k,
                        (3.6 + 0.5 * k) * s,
                        -6.0 + 0.4 * k,
                        (4.5 + 0.5 * k) * s,
                        -1.8 + 1.6 * k,
                        ombre,
                        0.4,
                    )
            remplir(
                trace((-0.2, -1.0), (1.1, 2.0), (0.3, 2.6), (-0.7, 2.3)),
                rgba(ombre, 150),
            )
            remplir(
                trace(
                    (-1.9, 4.0),
                    (-0.8, 3.3, 0, 3.7),
                    (0.8, 3.3, 1.9, 4.0),
                    (0, 5.5, -1.9, 4.0),
                ),
                "#2E8A82",
            )
            courbe(-2.1, 3.9, 0, 4.7, 2.2, 3.7, nuit, 0.24)
            for s in (-1, 1):  # lunettes papillon
                verre = trace(
                    (0.6 * s, -1.4),
                    (2.2 * s, -2.4, 5.6 * s, -3.0),
                    (5.2 * s, 0.8, 2.9 * s, 1.1),
                    (0.8 * s, 1.1, 0.6 * s, -1.4),
                )
                trait(verre, "#E2204A", 0.8)
                remplir(verre, degrade(0, -2.6, 0, 1.1, "#241A3E", "#6E3E7E"))
                ligne(1.7 * s - 0.5, 0.2, 2.6 * s + 0.2, -1.2, "#FFFFFF", 0.34)
            ligne(-0.8, -1.2, 0.8, -1.2, "#E2204A", 0.6)

    def chrome(y1, y2):
        return degrade(
            0,
            y1,
            0,
            y2,
            "#FFFFFF",
            "#C2D8EA",
            "#5E7096",
            "#FFE2C2",
            "#FFFFFF",
            "#8E9EBE",
        )

    def arriere():
        """Poussière, ailerons et banquette."""
        alea = random.Random(59)
        halo(50, 90.6, 42, 3.4, "#2A1E3A", 235)
        for s in (-1, 1):
            for k in range(8):
                r = 2.0 + 0.45 * k
                halo(
                    50 + s * (30.5 + 1.7 * k),
                    88.6 - 0.75 * k + alea.uniform(-1, 1),
                    1.5 * r,
                    r,
                    "#FFE2BE",
                    150,
                )
            remplir(
                trace(
                    (50 + 23.0 * s, 64),
                    (50 + 25.4 * s, 54.0, 50 + 27.2 * s, 47.0),
                    (50 + 29.6 * s, 54, 50 + 30.0 * s, 65),
                ),
                degrade(0, 47, 0, 64, "#FFB2CE", "#E25E92", "#B23A72"),
            )
            ligne(50 + 27.2 * s, 47.4, 50 + 25.2 * s, 57.0, "#FFFFFF", 0.4)
        banquette = QPainterPath()
        banquette.addRoundedRect(QRectF(25.6, 52.4, 48.8, 14), 3, 3)
        remplir(banquette, degrade(0, 52, 0, 62, "#FFFFFF", "#F2DED2", "#B29AA8"))
        for k in range(11):
            ligne(29 + 4.2 * k, 53.4, 29 + 4.2 * k, 63, "#C2AAB2", 0.3)

    def volant():
        cercle = QPainterPath()
        cercle.addEllipse(QPointF(64.6, 60.4), 6.2, 4.9)
        trait(cercle, "#8E2A52", 1.5)
        trait(cercle, "#FFF6EA", 1.0)
        main = ruban(
            lisser([(68.6, 51.6), (71.8, 55.4), (68.4, 56.9)], 8), (2.6, 2.1, 1.5)
        )
        main.addEllipse(QPointF(68.6, 51.6), 2.6, 2.6)
        main.setFillRule(Qt.FillRule.WindingFill)
        remplir(main, degrade(65.4, 0, 73, 0, "#5EB2A2", "#3E9A8E", "#2E7E7E"))
        for k in range(4):
            ovale(
                66.2 + 0.95 * k,
                56.4 + 0.18 * k,
                0.72,
                1.05,
                mix("#B2E8D2", "#74C4AE", 0.25 * k),
            )

    def pare_brise():
        vitre = trace(
            (23.4, 64),
            (25.6, 55.4, 30.2, 51.0),
            (50, 48.8, 69.8, 51.0),
            (74.4, 55.4, 76.6, 64),
            (50, 60.0, 23.4, 64),
        )
        remplir(vitre, rgba("#E2FAFF", 46))
        with decoupe(vitre):
            for x, l in ((30, 4.4), (37, 1.6), (62, 3.0), (67.5, 1.4)):
                remplir(
                    trace((x + 6, 48), (x + 6 + l, 48), (x - 2 + l, 65), (x - 2, 65)),
                    rgba("#FFFFFF", 74),
                )
        trait(vitre, "#6E7E9E", 1.3)
        trait(vitre, "#F6FAFF", 0.8)

    def cadillac():
        """Décapotable rose de 1959, chromes et doubles phares."""
        for s in (-1, 1):
            pneu = QPainterPath()
            pneu.addRoundedRect(QRectF(50 + 24.6 * s - 4.0, 79, 8.0, 12.4), 2.0, 2.4)
            remplir(pneu, degrade(0, 82, 0, 91.4, "#1E1826", "#3E3648", "#1A1420"))
            for k in range(4):
                ligne(
                    50 + 24.6 * s - 2.6 + 1.75 * k,
                    86,
                    50 + 24.6 * s - 2.6 + 1.75 * k,
                    91.2,
                    "#5E566A",
                    0.34,
                )
        caisse = trace(
            (19.4, 85),
            (17.6, 77, 18.4, 69.4),
            (19.4, 63.2, 25.6, 62.4),
            (31.0, 62.2, 34.0, 64.2),
            (41.0, 60.8, 50, 60.6),
            (59.0, 60.8, 66.0, 64.2),
            (69.0, 62.2, 74.4, 62.4),
            (80.6, 63.2, 81.6, 69.4),
            (82.4, 77, 80.6, 85),
        )
        remplir(
            caisse, degrade(0, 60.6, 0, 85, "#FFD2E2", "#FF9EC0", "#F0689A", "#B23A76")
        )
        with decoupe(caisse):
            halo(50, 63.4, 17, 3.0, "#FFFFFF", 190)
            for s in (-1, 1):
                halo(50 + 25 * s, 64.0, 6.4, 1.8, "#FFFFFF", 200)
                courbe(
                    50 + 16.4 * s,
                    63.6,
                    50 + 17.4 * s,
                    69,
                    50 + 13.0 * s,
                    74.4,
                    rgba("#A22E6A", 170),
                    0.5,
                )
                courbe(
                    50 + 3.0 * s,
                    60.6,
                    50 + 4.4 * s,
                    67,
                    50 + 4.6 * s,
                    74.4,
                    rgba("#FFFFFF", 170),
                    0.34,
                )
                courbe(
                    50 + 9.0 * s,
                    61.4,
                    50 + 10.4 * s,
                    67,
                    50 + 9.4 * s,
                    74.4,
                    rgba("#A22E6A", 90),
                    0.34,
                )
        # Écusson en V
        trait(
            trace((45.2, 68.6), (50, 72.6), (54.8, 68.6), ferme=False), "#8E6A2E", 1.2
        )
        trait(
            trace((45.2, 68.4), (50, 72.4), (54.8, 68.4), ferme=False), "#FFE28E", 0.8
        )
        remplir(
            trace(
                (48.4, 66.4),
                (51.6, 66.4),
                (51.4, 69.4, 50, 70.2),
                (48.6, 69.4, 48.4, 66.4),
            ),
            "#C2203E",
        )
        # Calandre à pointes de diamant
        calandre = trace(
            (21.6, 75.0), (50, 73.6, 78.4, 75.0), (78.0, 83.0), (22.0, 83.0)
        )
        remplir(calandre, degrade(0, 74, 0, 83, "#2E2240", "#5E4E6E"))
        for j in range(3):
            for k in range(27):
                px, py = 23.4 + 2.045 * k, 76.3 + 2.1 * j - 0.7 * (
                    1 - ((23.4 + 2.045 * k - 50) / 28) ** 2
                )
                ovale(px, py, 0.62, 0.56, "#C2D2E8")
                ovale(px - 0.14, py - 0.16, 0.3, 0.26, "#FFFFFF")
        trait(trace((21.4, 75.0), (50, 73.6, 78.6, 75.0), ferme=False), "#F6FAFF", 0.8)
        # Doubles phares
        for s in (-1, 1):
            logement = QPainterPath()
            logement.addRoundedRect(
                QRectF(50 + 24.0 * s - 7.4, 67.0, 14.8, 7.6), 3.8, 3.8
            )
            remplir(logement, chrome(67, 74.6))
            for d in (-3.5, 3.5):
                px = 50 + 24.0 * s + d
                halo(px, 70.8, 6.0, 5.6, "#FFF6B2", 130)
                ovale(px, 70.8, 3.1, 3.1, "#5E6E8E")
                ovale(
                    px,
                    70.8,
                    2.6,
                    2.6,
                    radial(
                        px - 0.6, 70.0, 3.4, "#FFFFFF", "#FFFBD2", "#FFE28E", "#C2A26E"
                    ),
                )
                for q in (-1.0, 0, 1.0):
                    ligne(px + q, 69.0, px + q, 72.6, rgba("#B2924E", 120), 0.18)
        # Pare-chocs
        choc = trace(
            (16.6, 80.8),
            (15.4, 88.0, 21.6, 88.2),
            (34.0, 88.2),
            (38.6, 85.6),
            (61.4, 85.6),
            (66.0, 88.2),
            (78.4, 88.2),
            (84.6, 88.0, 83.4, 80.8),
            (76, 80.0),
            (65.4, 82.4),
            (34.6, 82.4),
            (24, 80.0),
        )
        remplir(choc, chrome(80, 88.4))
        trait(choc, rgba("#4E5E82", 150), 0.24)
        for s in (-1, 1):
            px = 50 + 24.6 * s
            ovale(px, 84.0, 3.5, 3.3, "#5E6E8E")
            ovale(px, 84.0, 3.1, 2.9, "#F6FAFF")
            ovale(
                px,
                84.0,
                2.1,
                2.0,
                radial(px - 0.5, 83.2, 2.6, "#FFF2B2", "#FFB23E", "#E2702E"),
            )
            ovale(50 + 30.6 * s, 61.0, 1.7, 1.4, "#6E7E9E")
            ovale(50 + 30.6 * s, 60.9, 1.35, 1.05, "#F2FAFF")
        plaque = QPainterPath()
        plaque.addRoundedRect(QRectF(41.6, 81.2, 16.8, 6.6), 0.9, 0.9)
        trait(plaque, "#5E6E8E", 0.8)
        remplir(plaque, "#FFFBEA")
        lettres("NY 1886", 42.9, 83.0, 3.0, "#1E3E8E", 0.58)

    def frise():
        """Patchwork aux étoiles."""
        remplir(rect(-1, 93.2, 102, 8), "#FFF2DA")
        p = 6.2
        for k in range(17):
            x, y, u = -0.7 + p * k, 93.95, p / 4
            c, d = (("#C2203E", "#FFF2DA"), ("#1E3E8E", "#FFE2A2"))[k % 2]
            remplir(rect(x, y, p - 0.12, p - 0.12), d)
            remplir(rect(x + u, y + u, 2 * u, 2 * u), c)
            for i in range(4):
                with repere(x + 2 * u, y + 2 * u, 1, 90 * i):
                    remplir(trace((-u, -u), (-u, -2 * u), (0, -u)), c)
                    remplir(trace((u, -u), (u, -2 * u), (0, -u)), c)
            remplir(etoile(x + 2 * u, y + 2 * u, 1.1), d)
        remplir(rect(-1, 92.9, 102, 0.9), "#1E3E8E")

    def drapeau():
        """Treize bandes, cinquante étoiles."""
        h = 12.0
        l = 1.9 * h
        with cadre_drapeau(l, h):
            for k in range(13):
                remplir(
                    rect(0, k * h / 13, l, h / 13 + 0.04),
                    "#FFFFFF" if k % 2 else "#BF0A30",
                )
            remplir(rect(0, 0, 0.76 * h, 7 * h / 13), "#002868")
            for j in range(9):
                for k in range(6 - j % 2):
                    remplir(
                        etoile(
                            (0.063 + 0.126 * k + 0.063 * (j % 2)) * h,
                            0.054 * (j + 1) * h,
                            0.031 * h,
                        ),
                        "#FFFFFF",
                    )

    # 1.5 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        new_york()
        golden_gate()
        baies()
        socle_vide()
        butte(74.4, 51.0, 8.0, 18.5)
        desert()
        panneau_66(9.4, 64.6, 1.0)
        pygargue(83.0, 14.6, 0.86)
        arriere()
        enseigne(92.0, 61.0)
        bison(38.2, 34.6, 0.92)
        liberte(61.6, 37.4, 0.98)
        volant()
        pare_brise()
        cadillac()
        assombrir_bords("#3E1E4E", 70)
        frise()
        drapeau()
    finally:
        painter.restore()
