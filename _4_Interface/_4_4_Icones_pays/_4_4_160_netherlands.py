################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.160 – Pays-Bas                                                           #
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


def draw_netherlands_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    La légende du chat et du berceau : après la terrible inondation de la Sainte-Élisabeth,
    en 1421, un berceau flottait vers la digue ; un chat bondissait d'un bord à l'autre
    pour le garder d'aplomb, et le bébé dormait au sec. L'endroit aurait gardé le nom de
    Kinderdijk, « la digue de l'enfant ». Ses moulins s'alignent au lever du jour ; une
    tjalk passe à la voile et, derrière la digue, les champs de tulipes s'étendent plus
    bas que l'eau. La frise est faite de carreaux de Delft.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (60, 38)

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

    # 1.2 -- Ciel d'après la tempête -------------------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 56),
            degrade(0, 0, 0, 51, "#12406E", "#2A7294", "#6EBAC2", "#FFE4A8", "#FFC27A"),
        )
        x, y = SOLEIL
        halo(x, y + 3, 52, 28, "#FFF0B2", 210)
        rayons(x, y, 26, 84, "#FFF6CE", 44)
        alea = random.Random(1421)
        for px, py, l, h in (
            (38, 16.4, 13, 6.4),
            (82, 13.6, 17, 8.4),
            (59, 23.4, 9, 4.0),
            (95, 29.6, 12, 5.0),
            (12, 33, 10, 4.4),
        ):
            nuage(px, py, l, h, "#FFF8E2", "#FFD2A8", "#4E7E9E", alea)
        halo(x, y, 15, 15, "#FFF4C2", 240)
        ovale(x, y, 5.2, 5.2, radial(x, y, 5.2, "#FFFFFF", "#FFFBD8", "#FFDC7E"))
        volee(
            [
                (30, 27, 0.9),
                (34, 25.4, 0.7),
                (37.4, 28, 0.8),
                (72, 29, 0.7),
                (76, 27.4, 0.8),
            ],
            "#1E4A66",
        )

    def lointains():
        alea = random.Random(8)
        remplir(
            trace(
                (-2, 53),
                (-2, 49.6),
                (20, 48.6, 44, 49.8),
                (70, 48.8, 103, 49.4),
                (103, 53),
            ),
            degrade(0, 48, 0, 53, "#6E9E8E", "#2E6A62"),
        )
        for _ in range(nombre(60)):
            x = alea.uniform(0, 100)
            ovale(
                x,
                49.8,
                alea.uniform(0.6, 1.5),
                alea.uniform(0.4, 0.9),
                alea.choice(("#4E8276", "#3E7268", "#7EA892")),
            )
        for x, h in ((47.0, 5.0), (87.6, 4.2)):  # clochers
            remplir(rect(x - 0.5, 49.6 - h, 1.0, h), "#5E6E76")
            remplir(
                trace((x - 0.6, 49.6 - h), (x, 46.4 - h), (x + 0.6, 49.6 - h)),
                "#3E5262",
            )

    def eau():
        alea = random.Random(11)
        remplir(
            rect(-1, 51, 102, 42),
            degrade(
                0, 51, 0, 90, "#FFE2A2", "#9ECAB2", "#3E90A2", "#1E5E86", "#123E68"
            ),
        )
        reflets(SOLEIL[0], 51.6, 76, ("#FFFBDC", "#FFE8A2", "#FFD27E"), alea, 210, 0.8)
        vagues(54, 92, ("#A2E2DC", "#5EB2C2", "#0E3E66", "#FFF0C2"), alea, 330)

    # 1.3 -- Polder, digue et champs de tulipes --------------------------------

    def polder():
        """Les champs, en contrebas de la digue."""
        alea = random.Random(1637)
        fx, fy = 59, 50.4
        remplir(trace((fx, fy), (103, 50.6), (103, 86)), "#5EA24E")
        tons = (
            "#E8203E",
            "#FFC22E",
            "#FF6EA2",
            "#FF7A2E",
            "#8E3EB2",
            "#FFF2E2",
            "#E8203E",
            "#FFD84E",
        )
        n = len(tons)
        for k, c in enumerate(tons):
            a, b = 52.2 + 26 * (k / n) ** 1.25, 52.2 + 26 * ((k + 0.82) / n) ** 1.25
            bande = trace((fx, fy), (103, a), (103, b))
            remplir(
                bande,
                degrade(
                    fx, 0, 103, 0, mix(c, "#FFE2B2", 0.4), c, mix(c, "#2E1E3E", 0.12)
                ),
            )
            if detail:
                with decoupe(bande):
                    for _ in range(nombre(90)):
                        t = alea.random() ** 0.6
                        y = a + (b - a) * alea.random()
                        px, py = fx + 44 * t, fy + (y - fy) * t
                        ovale(
                            px,
                            py,
                            0.1 + 0.5 * t,
                            0.08 + 0.34 * t,
                            rgba(
                                alea.choice(
                                    (mix(c, "#FFFFFF", 0.45), mix(c, "#5E0E2E", 0.3))
                                ),
                                200,
                            ),
                        )

    def digue():
        alea = random.Random(6)
        corps = trace(
            (57, 50.8),
            (66, 53.0, 76, 60.0),
            (90, 70.0, 103, 83.0),
            (103, 93),
            (83, 93),
            (80, 78, 70, 65.4),
            (63, 56.0, 57, 50.8),
        )
        remplir(corps, degrade(62, 66, 86, 56, "#1E6E52", "#4EA24E", "#B2DA6E"))
        with decoupe(corps):
            herbes(
                260,
                (60, 54, 101, 94),
                2.6,
                ("#1E6E4A", "#8ECC5E", "#4EA24E", "#E2F29A"),
                alea,
                -0.3,
            )
        chemin = trace(
            (57.6, 50.7),
            (67, 53.4, 77, 60.4),
            (91, 70.6, 103, 83.4),
            (103, 87.4),
            (90, 73.4, 76.2, 62.0),
            (66, 54.0, 57.6, 50.7),
        )
        remplir(chemin, degrade(58, 0, 103, 0, "#FFF0C2", "#F2CE94", "#D8A472"))

    def moulin(x, y, e, angle, brique=False, seed=1):
        """Moulin de Kinderdijk : fût octogonal de chaume, calotte orientable, ailes à terre."""
        alea = random.Random(seed)
        clair, moyen, sombre = (
            ("#E28E62", "#B25A42", "#6E3240")
            if brique
            else ("#C29A6A", "#7E5E4E", "#3E3244")
        )
        with repere(x, y, e):
            halo(0, 0.4, 11, 1.2, "#123E3E", 180)
            for s in (-1.6, 1.6):  # queue d'orientation
                ligne(2.4, -20.4, 9.0 + s, 0, "#4E3A3E", 0.42)
            ligne(3.2, -8.6, 8.8, -6.0, "#4E3A3E", 0.36)
            fut = trace(
                (-6.4, 0), (-5.0, -10, -3.3, -20.6), (3.3, -20.6), (5.0, -10, 6.4, 0)
            )
            remplir(fut, degrade(-6, 0, 6, 0, moyen, clair, moyen, sombre))
            with decoupe(fut):
                for px1, px2, c, a in (
                    (-2.6, -1.4, "#FFFFFF", 30),
                    (2.8, 1.5, "#1E1A2E", 80),
                ):
                    remplir(
                        trace(
                            (px1, 0),
                            (px2, -21),
                            (8 if px1 > 0 else -8, -21),
                            (8 if px1 > 0 else -8, 0),
                        ),
                        rgba(c, a),
                    )
                for _ in range(nombre(90)):
                    px, py = alea.uniform(-6, 6), alea.uniform(-20, -1)
                    if brique:
                        ligne(
                            px,
                            py,
                            px + 0.8,
                            py,
                            rgba(alea.choice((clair, sombre, "#FFD2B2")), 130),
                            0.16,
                        )
                    else:
                        ligne(
                            px,
                            py,
                            px * 1.03,
                            py + 1.3,
                            rgba(alea.choice((clair, sombre, "#E2C294")), 130),
                            0.16,
                        )
                if not brique:
                    remplir(
                        rect(-7, -3.4, 14, 3.6),
                        degrade(-6, 0, 6, 0, "#C26A4E", "#A24E42", "#5E2E3E"),
                    )
                    ligne(-7, -3.4, 7, -3.4, "#F2E2CE", 0.3)
            for px, py, c in ((-2.0, -7.6, 1.0), (1.8, -7.6, 1.0), (0, -13.4, 0.86)):
                remplir(rect(px - 0.7 * c, py, 1.4 * c, 1.9 * c), "#FFFFFF")
                remplir(rect(px - 0.5 * c, py + 0.2, 1.0 * c, 1.5 * c), "#FFE28E")
                ligne(px, py + 0.2, px, py + 1.7 * c, "#FFFFFF", 0.15)
            remplir(rect(-1.1, -3.2, 2.2, 3.2), "#FFFFFF")
            remplir(rect(-0.9, -3.0, 1.8, 3.0), "#1E7E5E")
            calotte = trace(
                (-4.0, -20.2),
                (-4.2, -23.6, -1.0, -25.4),
                (2.6, -25.8, 4.4, -20.2),
                (0, -19.6, -4.0, -20.2),
            )
            remplir(
                calotte,
                degrade(
                    -4, 0, 4.4, 0, mix(moyen, "#FFE2B2", 0.3), "#6E5248", "#3A2E40"
                ),
            )
            remplir(
                trace(
                    (-2.0, -20.4), (0, -19.0, 2.0, -20.4), (1.5, -23.0), (-1.5, -23.0)
                ),
                "#E8323E",
            )  # barbe peinte
            trait(
                trace((-1.9, -20.5), (0, -19.3, 1.9, -20.5), ferme=False),
                "#FFFFFF",
                0.34,
            )
            with repere(0, -21.6, 1, angle):  # ailes
                for k in range(4):
                    with repere(0, 0, 1, 90 * k):
                        ligne(0, 0, 0, -19.0, "#5E2E32", 0.62)
                        toile = trace(
                            (0.3, -4.4), (3.0, -4.2), (3.0, -18.6), (0.3, -18.6)
                        )
                        remplir(toile, rgba("#FFF6E2", 150 if k % 2 else 235))
                        remplir(
                            trace(
                                (-0.3, -4.4), (-1.1, -4.8), (-1.1, -18.4), (-0.3, -18.6)
                            ),
                            "#8E4A3E",
                        )
                        for j in range(12 if detail else 6):
                            yy = -4.4 - j * (14.2 / (11 if detail else 5))
                            ligne(0.2, yy, 3.0, yy, "#8E4A3E", 0.17)
                        for px in (1.2, 2.1, 3.0):
                            ligne(px, -4.3, px, -18.6, "#8E4A3E", 0.17)
                ovale(0, 0, 1.0, 1.0, "#FFD24E")
                ovale(0, 0, 0.5, 0.5, "#5E2E32")

    def rive_des_moulins():
        alea = random.Random(19)
        remplir(
            trace(
                (-2, 72),
                (-2, 58.0),
                (14, 57.0, 30, 54.0),
                (46, 51.4, 57, 50.8),
                (46, 53.6, 34, 58.4),
                (18, 65.4, -2, 72),
            ),
            degrade(0, 51, 0, 70, "#D2E27E", "#7EB856", "#2E7E4E"),
        )
        herbes(150, (-1, 58, 24, 68), 1.8, ("#2E7E4E", "#B2DA6E", "#E2EE9A"), alea, 0.2)
        for x, y, e, a, b, s in (
            (51.2, 51.8, 0.2, 40, False, 1),
            (45.6, 52.8, 0.31, 12, True, 2),
            (36.4, 55.4, 0.52, 58, False, 3),
        ):
            moulin(x, y, e, a, b, s)

    def reflet_moulin(x, y, e, c):
        alea = random.Random(int(x))
        for k in range(26):
            t = k / 25
            w = e * (6.4 - 3.4 * t) * alea.uniform(0.7, 1.05)
            ligne(
                x - w,
                y + 24 * e * t,
                x + w,
                y + 24 * e * t + 0.1,
                rgba(c, 90 - 74 * t),
                0.4 * e + 0.1,
            )

    def roseaux(x, y, h, n, alea):
        for _ in range(n):
            px, d = x + alea.uniform(-3, 3), alea.uniform(-2, 2)
            k = h * alea.uniform(0.6, 1.1)
            courbe(
                px,
                y,
                px + 0.2 * d,
                y - 0.6 * k,
                px + d,
                y - k,
                alea.choice(("#3E8E52", "#8EB85E", "#D8C27A", "#2E6E4E")),
                0.34,
            )
            if alea.random() < 0.34:
                with repere(px + d, y - k, 1, 6 * d):
                    remplir(
                        trace(
                            (-0.42, 0.4),
                            (-0.5, -2.4),
                            (0, -3.0),
                            (0.5, -2.4),
                            (0.42, 0.4),
                        ),
                        "#7E4A36",
                    )

    def tjalk(x, y, e):
        """Voilier à fond plat, dérive latérale relevée."""
        with repere(x, y, e):
            for k in range(6):
                ligne(
                    -5 + 0.5 * k,
                    0.9 + 0.8 * k,
                    6 - 0.7 * k,
                    0.9 + 0.8 * k,
                    rgba("#8E4A3E", 130 - 18 * k),
                    0.42,
                )
            remplir(
                trace(
                    (-7.4, -2.6),
                    (-4, -1.4, 0, -1.4),
                    (4.6, -1.6, 7.6, -3.2),
                    (7.4, -0.4, 5.4, 0.5),
                    (-4.4, 0.5),
                    (-7.2, -0.4, -7.4, -2.6),
                ),
                degrade(-7, 0, 7, 0, "#5E3A32", "#A85E36", "#E29A56"),
            )
            trait(
                trace(
                    (-7.4, -2.5),
                    (-4, -1.3, 0, -1.3),
                    (4.6, -1.5, 7.6, -3.1),
                    ferme=False,
                ),
                "#FFE2A2",
                0.34,
            )
            remplir(
                trace((1.0, -1.6), (3.4, -0.2, 2.6, 1.6), (0.4, 1.4, 0.0, -1.4)),
                "#6E3A2E",
            )
            ligne(-1.0, -1.4, -1.0, -16.4, "#5E3A32", 0.44)
            remplir(
                trace((-0.7, -14.0), (4.6, -15.4), (6.0, -8, 6.8, -2.8), (-0.7, -2.0)),
                degrade(-1, 0, 7, 0, "#C2562E", "#E88A46", "#FFB66E"),
            )
            for k in range(3):
                courbe(
                    0.8 + 1.7 * k,
                    -14.2 - 0.3 * k,
                    1.8 + 1.8 * k,
                    -8,
                    1.0 + 2.0 * k,
                    -2.4,
                    rgba("#8E3A2A", 130),
                    0.2,
                )
            remplir(
                trace((-1.3, -14.4), (-4.6, -8, -7.2, -2.8), (-1.3, -2.4)),
                degrade(-7, 0, -1, 0, "#FFB66E", "#D8703A"),
            )
            for k, c in enumerate(("#AE1C28", "#FFFFFF", "#21468B")):
                remplir(
                    trace(
                        (-1.0, -16.6 + 0.6 * k),
                        (1.0, -17.2 + 0.6 * k, 2.8, -16.6 + 0.6 * k),
                        (2.8, -16.0 + 0.6 * k),
                        (1.0, -16.6 + 0.6 * k, -1.0, -16.0 + 0.6 * k),
                    ),
                    c,
                )

    def vache(x, y, e, sens=1):
        """Frisonne pie noire au pré."""
        with repere(x, y, e, 0, sens):
            ovale(0, 0.2, 6, 0.6, rgba("#1E4E3A", 130))
            for px in (-3.7, -2.4, 2.4, 3.6):
                remplir(
                    trace((px - 0.5, -4), (px + 0.6, -4), (px + 0.4, 0), (px - 0.3, 0)),
                    "#D8CEDA" if px in (-2.4, 2.4) else "#FFFFFF",
                )
            corps = trace(
                (-4.8, -8.0),
                (0, -8.8, 4.2, -8.0),
                (5.4, -9.0, 6.8, -9.0),
                (8.6, -8.2, 9.0, -6.0),
                (8.6, -5.2, 7.4, -5.6),
                (6.2, -5.6, 5.0, -3.6),
                (0, -2.6, -4.4, -3.4),
                (-5.6, -5.4, -4.8, -8.0),
            )
            remplir(corps, degrade(0, -9, 0, -3, "#FFFFFF", "#F2EAF2", "#C2B8CE"))
            with decoupe(corps):
                for px, py, rx, ry in (
                    (-3.8, -6.6, 1.9, 2.2),
                    (1.4, -7.6, 2.4, 1.7),
                    (3.6, -4.6, 1.3, 1.4),
                    (7.8, -8.4, 1.3, 1.2),
                ):
                    ovale(px, py, rx, ry, "#241E2E")
            ovale(-1.4, -3.0, 1.0, 0.7, "#FFB2B2")
            ovale(8.6, -5.9, 0.6, 0.5, "#FFC2B8")
            remplir(trace((6.4, -8.8), (5.2, -9.6), (6.0, -8.2)), "#241E2E")

    # 1.4 -- Le chat et le berceau ---------------------------------------------

    def berceau(x, y, e):
        clair, bois, ombre = "#F2B26A", "#B0622E", "#5E2C22"
        alea = random.Random(24)
        with repere(x, y, e, -3):
            for k in range(9):  # reflet
                ligne(
                    -16 + 1.1 * k,
                    1.6 + 1.3 * k,
                    17 - 1.4 * k,
                    1.6 + 1.3 * k,
                    rgba("#8E4A32", 150 - 15 * k),
                    0.8,
                )
            # Intérieur et capote du fond
            remplir(
                trace((-17.4, -10.6), (18.4, -11.6), (17.0, -7), (-16.0, -7)), "#3E1E22"
            )
            capote = trace(
                (5.4, -10.6),
                (5.0, -19.6, 9.0, -23.4),
                (12.6, -25.6, 17.0, -24.0),
                (20.6, -21.6, 20.4, -11.4),
            )
            remplir(capote, degrade(5, -24, 21, -10, clair, bois, ombre))
            remplir(
                trace(
                    (5.4, -10.6), (5.0, -19.6, 9.0, -23.4), (13.4, -21.6, 13.0, -10.8)
                ),
                "#4E2422",
            )
            halo(9.4, -15, 4.6, 7, "#8E4A32", 200)
            for k in range(5):
                courbe(
                    9.4 + 2.2 * k,
                    -23.6 - 0.8 * math.sin(k),
                    14.4 + 1.5 * k,
                    -19,
                    13.4 + 1.7 * k,
                    -11,
                    rgba(ombre, 150),
                    0.24,
                )
            trait(
                trace((5.4, -10.6), (5.0, -19.6, 9.0, -23.4), ferme=False),
                "#FFD29A",
                0.8,
            )
            remplir(
                trace(
                    (14.0, -18.4),
                    (15.4, -20.8, 17.0, -18.6),
                    (18.6, -16.4, 15.8, -14.2),
                    (13.2, -16.4, 14.0, -18.4),
                ),
                "#FFD29A",
            )
            remplir(
                trace(
                    (14.6, -18.0),
                    (15.4, -19.6, 16.6, -18.2),
                    (17.4, -16.6, 15.8, -15.2),
                    (14.0, -16.6, 14.6, -18.0),
                ),
                "#D8323E",
            )
            # Oreiller, bébé endormi
            remplir(
                trace(
                    (3.4, -10.4), (3.4, -14.6, 8.4, -14.4), (13.2, -14.8, 13.0, -10.6)
                ),
                degrade(0, -15, 0, -10, "#FFFFFF", "#D2DCF2"),
            )
            with repere(8.0, -13.4, 1.0, 14):
                remplir(
                    trace(
                        (-3.5, 0.6),
                        (-4.0, -3.8, 0, -4.0),
                        (4.0, -3.8, 3.5, 0.6),
                        (0, 3.4, -3.5, 0.6),
                    ),
                    degrade(-3.5, 0, 3.5, 0, "#FFFFFF", "#E2E8FA"),
                )
                for k in range(9):
                    a = math.radians(-190 + 25 * k)
                    ovale(
                        3.4 * math.cos(a),
                        -0.4 + 3.4 * math.sin(a),
                        0.72,
                        0.68,
                        "#FFFFFF",
                    )
                ovale(
                    0,
                    0,
                    2.8,
                    2.7,
                    radial(-0.8, -0.8, 4.4, "#FFEEDC", "#FFD2B2", "#EAA088"),
                )
                for s in (-1, 1):
                    ovale(1.5 * s, 0.9, 0.72, 0.52, rgba("#FF6E6E", 120))
                    courbe(0.6 * s, 0.0, 1.2 * s, 0.56, 1.9 * s, -0.1, "#6E3E3E", 0.26)
                ovale(0, 0.7, 0.32, 0.24, "#F2A28E")
                courbe(-0.6, 1.5, 0, 2.0, 0.6, 1.5, "#C24E56", 0.28)
                courbe(-0.3, -2.4, 0.6, -2.9, 0.4, -1.9, "#E2A24E", 0.3)
            # Courtepointe façon Delft
            drap = trace(
                (-16.0, -9.8),
                (-13, -13.4, -6, -12.4),
                (0, -12.0, 4.6, -11.6),
                (6.4, -9.8, 6.0, -7.4),
                (-15.6, -7.0),
            )
            remplir(drap, degrade(0, -13, 0, -7, "#FFFFFF", "#EEF4FF", "#B2C6EC"))
            with decoupe(drap):
                for k in range(8):
                    px, py = -14.2 + 2.7 * k, -9.8 - 0.6 * (k % 2)
                    corolle(px, py, 1.15, 5, 20 * k, "#2E5EC2", "#8EB2F2")
                    ovale(px, py, 0.26, 0.26, "#FFFFFF")
                trait(
                    trace(
                        (-16.0, -9.6),
                        (-13, -13.0, -6, -12.0),
                        (0, -11.6, 4.6, -11.2),
                        ferme=False,
                    ),
                    "#1E46A8",
                    0.4,
                )
            remplir(
                trace(
                    (3.0, -12.2),
                    (6.2, -11.6, 6.6, -8),
                    (4.4, -8),
                    (4.4, -10.4, 1.8, -11.6),
                ),
                "#FFFFFF",
            )
            # Bordé sculpté
            bord = trace(
                (-18.6, -10.2),
                (0, -7.6, 20.6, -11.2),
                (20.2, -5, 16.4, 1.4),
                (0, 3.2, -14.6, 1.4),
                (-18.0, -4, -18.6, -10.2),
            )
            remplir(bord, degrade(-18, -8, 18, 2, clair, bois, "#8E4428", ombre))
            with decoupe(bord):
                for k in range(4):
                    courbe(
                        -19,
                        -7.4 + 2.5 * k,
                        0,
                        -4.8 + 2.5 * k,
                        21,
                        -8.2 + 2.5 * k,
                        rgba(ombre, 170),
                        0.24,
                    )
                for _ in range(nombre(60)):
                    px, py = alea.uniform(-17, 18), alea.uniform(-8, 2)
                    ligne(
                        px,
                        py,
                        px + alea.uniform(1, 3),
                        py + 0.1,
                        rgba(alea.choice((ombre, "#FFD29A")), 90),
                        0.14,
                    )
                remplir(
                    trace((-20, 0.4), (0, 2.0, 21, 0.2), (21, 4), (-20, 4)),
                    rgba("#1E5E86", 150),
                )
            for k, s in ((-10.4, 1), (0.6, 1), (11.4, 1)):  # tulipes peintes
                with repere(k, -1.4 - 0.02 * k, 0.9 * s):
                    courbe(0, 1.6, -1.8, 0.8, -2.8, -1.2, "#3E8E52", 0.4)
                    courbe(0, 1.6, 1.8, 0.8, 2.8, -1.2, "#3E8E52", 0.4)
                    ligne(0, 1.8, 0, -0.8, "#3E8E52", 0.34)
                    remplir(
                        trace(
                            (-1.2, -2.8),
                            (-0.5, -2.0),
                            (0, -3.2),
                            (0.5, -2.0),
                            (1.2, -2.8),
                            (1.5, -0.6, 0, -0.4),
                            (-1.5, -0.6, -1.2, -2.8),
                        ),
                        "#FFD24E",
                    )
            trait(
                trace((-18.8, -10.4), (0, -7.8, 20.8, -11.4), ferme=False),
                "#FFD29A",
                1.0,
            )
            trait(
                trace((-18.8, -10.1), (0, -7.5, 20.8, -11.1), ferme=False),
                rgba("#8E4428", 150),
                0.24,
            )
            for px, py in ((-18.8, -11.2), (20.8, -12.2)):
                ovale(px, py, 1.0, 1.0, "#E2924E")
                ovale(px - 0.3, py - 0.3, 0.36, 0.36, "#FFE2B2")
            chat(-7.4, -8.9, 0.98)

    def chat(x, y, e):
        """Chat tigré en équilibre sur le bord."""
        roux, clair, creme, ombre = "#E8883A", "#FFC27A", "#FFF2DE", "#A84A26"
        alea = random.Random(9)
        with repere(x, y, e, 3):
            queue = lisser(
                [
                    (-9.4, -10.6),
                    (-14.0, -12.6),
                    (-15.4, -18.0),
                    (-12.6, -22.4),
                    (-13.6, -26.6),
                    (-16.8, -27.4),
                ],
                8,
            )
            ovale(*queue[-1], 1.1, 1.1, creme)
            remplir(
                ruban(queue, (1.5, 1.45, 1.4, 1.35, 1.2, 1.1)),
                degrade(0, -28, 0, -24.6, creme, clair, "#F2A05A", roux),
            )
            for i in range(6, 34, 5):
                remplir(ruban(queue[i : i + 3], (1.42, 1.42)), rgba(ombre, 210))

            def patte(pts, c, bout):
                axe = lisser(pts, 6)
                ovale(*pts[0], 1.9, 2.2, c)
                remplir(ruban(axe, (1.9, 1.3, 0.95, 0.95)), c)
                ovale(axe[-1][0] + 0.3, axe[-1][1] - 0.3, 1.3, 0.82, bout)

            patte(
                [(-6.4, -7), (-5.0, -4.4), (-5.8, -2.2), (-4.6, -0.4)], ombre, "#E2C2B2"
            )
            patte([(5.4, -7.4), (7.6, -4.6), (8.6, -2.4), (9.6, 0.4)], ombre, "#E2C2B2")
            corps = trace(
                (-10.2, -10.0),
                (-10.8, -5.6, -7.4, -4.4),
                (-3, -4.6, 1.0, -4.6),
                (4.4, -4.0, 7.0, -5.4),
                (9.4, -8.0, 8.8, -12.0),
                (8.0, -15.4, 4.8, -14.6),
                (1.0, -14.2, -2.4, -14.8),
                (-8.4, -15.6, -10.2, -10.0),
            )
            remplir(corps, degrade(-2, -15, 2, -4, clair, roux, roux, ombre))
            with decoupe(corps):
                halo(-1, -4.2, 7, 2.6, creme, 210)
                halo(7.6, -7.6, 3.0, 4.6, creme, 240)
                for k in range(7):  # rayures
                    px = -8.8 + 1.9 * k
                    trait(
                        trace(
                            (px, -15.8),
                            (px + 1.3, -12.6, px - 0.2, -8.8 + 0.4 * (k % 2)),
                            ferme=False,
                        ),
                        rgba(ombre, 215),
                        0.66,
                    )
                for _ in range(nombre(140)):
                    px, py = alea.uniform(-10, 8), alea.uniform(-15, -5)
                    courbe(
                        px,
                        py,
                        px - 0.5,
                        py + 0.3,
                        px - 0.9,
                        py + 0.8,
                        rgba(alea.choice((creme, ombre, clair)), 110),
                        0.14,
                    )
            patte([(-7.4, -9), (-9.6, -5.6), (-8.4, -2.8), (-9.4, -0.6)], roux, creme)
            patte([(4.6, -8.4), (3.6, -5.2), (3.4, -2.6), (3.0, 0.2)], roux, creme)
            for px, py in ((-9.4, -4.2), (-8.9, -2.9), (3.5, -4.4), (3.4, -3.0)):
                ligne(px - 0.9, py, px + 0.9, py + 0.1, rgba(ombre, 200), 0.38)
            # Tête, tournée vers nous
            with repere(8.4, -16.2, 1.06, 5):
                for s in (-1, 1):
                    remplir(
                        trace(
                            (1.0 * s, -3.4),
                            (2.6 * s, -5.8, 4.2 * s, -7.2),
                            (5.0 * s, -4.6, 4.3 * s, -1.6),
                        ),
                        roux if s < 0 else ombre,
                    )
                    remplir(
                        trace(
                            (1.9 * s, -3.6),
                            (2.9 * s, -5.0, 3.8 * s, -5.9),
                            (4.2 * s, -4.2, 3.8 * s, -2.4),
                        ),
                        "#FFB2A2",
                    )
                tete = trace(
                    (0, -4.6),
                    (3.6, -4.8, 4.8, -1.6),
                    (5.4, 1.0, 3.4, 2.8),
                    (1.6, 4.2, 0, 4.1),
                    (-1.6, 4.2, -3.4, 2.8),
                    (-5.4, 1.0, -4.8, -1.6),
                    (-3.6, -4.8, 0, -4.6),
                )
                remplir(tete, degrade(-4, -4, 4, 4, clair, roux, "#D8702E"))
                with decoupe(tete):
                    halo(0, 3.0, 3.6, 2.6, creme, 255)
                    for a, b, c in (
                        (0, -4.8, -2.6),
                        (-1.1, -4.6, -2.8),
                        (1.1, -4.6, -2.8),
                    ):
                        ligne(a, b, a * 0.8, c, ombre, 0.5)
                    for s in (-1, 1):
                        courbe(5.0 * s, -0.4, 4.0 * s, 0.2, 3.3 * s, 0.1, ombre, 0.4)
                        courbe(4.9 * s, 1.0, 3.9 * s, 1.4, 3.2 * s, 1.2, ombre, 0.4)
                for s in (-1, 1):
                    ovale(1.95 * s, -0.5, 1.15, 1.2, "#4E2A1E")
                    ovale(
                        1.95 * s,
                        -0.5,
                        0.96,
                        1.02,
                        radial(1.95 * s, -0.1, 1.1, "#D8F27E", "#5EBE4E", "#1E7E4E"),
                    )
                    ovale(1.95 * s, -0.5, 0.42, 0.8, "#0E0A12")
                    ovale(1.95 * s - 0.34, -0.95, 0.28, 0.28, "#FFFFFF")
                    for k in (-1, 0, 1):
                        courbe(
                            1.3 * s,
                            2.0 + 0.2 * k,
                            3.8 * s,
                            1.6 + 0.6 * k,
                            6.4 * s,
                            1.6 + 1.1 * k,
                            rgba("#FFFFFF", 230),
                            0.13,
                        )
                remplir(trace((-0.62, 1.0), (0.62, 1.0), (0, 1.8)), "#E2626E")
                courbe(0, 1.8, -0.2, 2.7, -1.2, 2.5, "#7E3A2E", 0.24)
                courbe(0, 1.8, 0.2, 2.7, 1.2, 2.5, "#7E3A2E", 0.24)

    def ronds():
        """Remous autour du berceau."""
        for k in range(4):
            trait(
                trace(
                    (28.6 - 3.4 * k, 80.6 + 0.9 * k),
                    (40, 86.6 + 1.7 * k, 54, 86.0 + 1.6 * k),
                    (68, 85.0 + 1.5 * k, 76.6 + 2.6 * k, 80.0 + 1.0 * k),
                    ferme=False,
                ),
                rgba("#E2FFF6", 190 - 42 * k),
                0.36,
            )

    # 1.5 -- Premier plan ------------------------------------------------------

    def tulipe(x, y, h, penche, c1, c2, r=2.6):
        """Tulipe, flammée comme au temps de la tulipomanie."""
        hx, hy = x + penche, y - h
        for s, l in ((-1, 0.72), (1, 0.6)):
            remplir(
                trace(
                    (x, y),
                    (
                        x + 2.8 * s,
                        y - 0.3 * l * h,
                        x + 3.0 * s + 0.3 * penche,
                        y - l * h,
                    ),
                    (x + 0.8 * s, y - 0.4 * l * h, x, y),
                ),
                degrade(x, y - h, x, y, "#8ECE6E", "#2E8E52", "#1E6646"),
            )
        courbe(x, y, x + 0.1 * penche, y - 0.6 * h, hx, hy, "#4EA256", 0.6)
        with repere(hx, hy, r, 4 * penche):
            for s in (-1, 1):
                remplir(
                    trace(
                        (0, 0.2),
                        (1.1 * s, 0.1, 1.05 * s, -1.0),
                        (1.0 * s, -1.7, 0.72 * s, -2.1),
                        (0.2 * s, -1.4, 0, 0.2),
                    ),
                    degrade(
                        0,
                        -2,
                        0,
                        0.2,
                        mix(c1, "#FFFFFF", 0.2),
                        c1,
                        mix(c1, "#3E0E2E", 0.3),
                    ),
                )
            remplir(
                trace(
                    (0, 0.25),
                    (-0.95, 0, -0.8, -1.1),
                    (-0.5, -1.9, 0, -2.3),
                    (0.5, -1.9, 0.8, -1.1),
                    (0.95, 0, 0, 0.25),
                ),
                degrade(
                    0,
                    -2.3,
                    0,
                    0.2,
                    mix(c1, "#FFFFFF", 0.36),
                    c1,
                    mix(c1, "#5E0E2E", 0.2),
                ),
            )
            for k in (-0.44, -0.1, 0.24, 0.5):
                remplir(
                    trace(
                        (k * 0.4, 0.1),
                        (k - 0.1, -1.0),
                        (k * 0.9, -1.9 + 0.5 * abs(k)),
                        (k + 0.1, -0.9),
                    ),
                    rgba(c2, 200),
                )

    def bouquet():
        for x, y, h, p, c1, c2 in (
            (1.4, 92, 25, -0.4, "#E8203E", "#FFF2E2"),
            (6.4, 92, 19, 0.6, "#FFC22E", "#E8502E"),
            (11.4, 92, 14, 1.0, "#FF6EA2", "#FFFFFF"),
            (16.4, 92, 10, 1.2, "#8E3EB2", "#F2C2FF"),
            (98.4, 92, 23, 0.2, "#FF7A2E", "#FFE28E"),
            (93.4, 92, 17, -0.8, "#E8203E", "#FFF2E2"),
            (88.4, 92, 12, -1.0, "#FFF2E2", "#E2203E"),
        ):
            tulipe(x, y, h, p, c1, c2, 2.7)

    def frise():
        """Carreaux de Delft, bleu sur blanc."""
        b1, b2 = "#1E46A8", "#6E92E2"
        painter.fillRect(QRectF(0, 90.4, 100, 9.6), QColor("#C2CEE6"))
        for k in range(11):
            x = 9.4 * k - 1.7
            painter.fillRect(
                QRectF(x + 0.12, 90.6, 9.16, 9.3),
                degrade(x, 90, x + 9, 100, "#FFFFFF", "#F2F6FF", "#DCE6FA"),
            )
            with repere(x + 4.7, 95.3):
                for sx in (-1, 1):
                    for sy in (-1, 1):  # écoinçons « tête de bœuf »
                        remplir(
                            trace(
                                (4.5 * sx, 4.5 * sy),
                                (4.5 * sx, 2.5 * sy),
                                (3.3 * sx, 3.3 * sy),
                                (2.5 * sx, 4.5 * sy),
                            ),
                            b1,
                        )
                        ovale(3.0 * sx, 3.0 * sy, 0.3, 0.3, b2)
                trait(
                    trace(
                        (0, -3.6),
                        (3.6, -3.4, 3.6, 0),
                        (3.6, 3.6, 0, 3.6),
                        (-3.6, 3.6, -3.6, 0),
                        (-3.6, -3.4, 0, -3.6),
                    ),
                    rgba(b2, 150),
                    0.14,
                )
                m = k % 4
                if m == 0:  # moulin
                    remplir(
                        trace((-1.3, 2.4), (-0.7, -0.8), (0.7, -0.8), (1.3, 2.4)), b1
                    )
                    for a in (45, 135, 225, 315):
                        with repere(0, -0.8, 1, a):
                            ligne(0, 0, 0, -2.3, b1, 0.2)
                            remplir(rect(0.05, -2.3, 0.56, 1.7), b2)
                    courbe(-2.6, 2.5, 0, 2.1, 2.6, 2.5, b1, 0.2)
                elif m == 1:  # tulipe
                    ligne(0, 2.6, 0, -0.2, b1, 0.24)
                    for s in (-1, 1):
                        courbe(0, 2.4, 1.6 * s, 1.6, 1.9 * s, -0.2, b1, 0.3)
                    remplir(
                        trace(
                            (-1.1, -2.5),
                            (-0.4, -1.7),
                            (0, -2.8),
                            (0.4, -1.7),
                            (1.1, -2.5),
                            (1.4, -0.2, 0, 0),
                            (-1.4, -0.2, -1.1, -2.5),
                        ),
                        b2,
                    )
                    trait(
                        trace(
                            (-1.1, -2.5),
                            (-0.4, -1.7),
                            (0, -2.8),
                            (0.4, -1.7),
                            (1.1, -2.5),
                            (1.4, -0.2, 0, 0),
                            (-1.4, -0.2, -1.1, -2.5),
                        ),
                        b1,
                        0.17,
                    )
                elif m == 2:  # voilier
                    remplir(trace((-2.4, 0.9), (2.5, 0.9), (1.7, 1.9), (-1.7, 1.9)), b1)
                    ligne(0, 0.9, 0, -2.7, b1, 0.2)
                    remplir(trace((0.2, -2.4), (2.1, -0.8, 2.0, 0.6), (0.2, 0.6)), b2)
                    remplir(
                        trace((-0.2, -2.1), (-1.6, -0.6, -1.8, 0.6), (-0.2, 0.6)), b2
                    )
                    courbe(-2.8, 2.5, 0, 2.1, 2.8, 2.5, b1, 0.18)
                else:  # sabot
                    remplir(
                        trace(
                            (-2.6, 0.2),
                            (-2.2, 1.7, 0, 1.6),
                            (2.4, 1.6, 2.8, 0.2),
                            (2.9, -1.0, 2.2, -1.2),
                            (1.6, -0.1, 0.4, -0.5),
                            (-0.4, -1.3, -1.6, -1.2),
                            (-2.6, -1.1, -2.6, 0.2),
                        ),
                        b2,
                    )
                    trait(
                        trace(
                            (-2.6, 0.2),
                            (-2.2, 1.7, 0, 1.6),
                            (2.4, 1.6, 2.8, 0.2),
                            (2.9, -1.0, 2.2, -1.2),
                            (1.6, -0.1, 0.4, -0.5),
                            (-0.4, -1.3, -1.6, -1.2),
                            (-2.6, -1.1, -2.6, 0.2),
                        ),
                        b1,
                        0.2,
                    )
                    ovale(-1.4, -0.7, 0.9, 0.3, b1)

    def drapeau():
        l, h = 22.5, 15.0
        with cadre_drapeau(l, h):
            for k, c in enumerate(("#AE1C28", "#FFFFFF", "#21468B")):
                painter.fillRect(QRectF(0, k * h / 3, l, h / 3 + 0.05), QColor(c))

    # 1.6 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        alea = random.Random(7)
        ciel()
        lointains()
        eau()
        polder()
        vache(92.6, 57.8, 0.5, -1)
        vache(83.0, 55.2, 0.36)
        digue()
        rive_des_moulins()
        for x, y, e, c in ((36.4, 57.6, 0.52, "#5E4A4E"), (15.0, 70.0, 0.9, "#4E3E4A")):
            reflet_moulin(x, y, e, c)
        moulin(15.0, 65.4, 0.98, 32, True, 4)
        roseaux(22.6, 65.6, 6, nombre(9), alea)
        tjalk(24.0, 74.6, 0.74)
        roseaux(2, 75, 10, nombre(14), alea)
        berceau(51.4, 80.6, 1.02)
        ronds()
        bouquet()
        assombrir_bords("#0E2E4E", 90)
        frise()
        drapeau()
    finally:
        painter.restore()
