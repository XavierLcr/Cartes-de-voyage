################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.035 – Brésil                                                             #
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


def draw_brazil_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    Retourné acrobatique sur la plage de Copacabana, l'année où le Brésil prépare sa Coupe du
    monde féminine (2027). Dans le but, un paresseux, habitant bien réel des forêts de Rio ;
    un toucan arbitre, un capybara coiffé pour le carnaval bat le surdo. Au fond, le Christ
    du Corcovado et le Pain de Sucre ; en frise, les vagues du calçadão.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (40.0, 13.0)

    # Étoiles du drapeau : x, y, rayon, en modules (drapeau de 20 x 14)
    ETOILES = (
        (11.08, 5.9, 0.13),
        (7.45, 7.83, 0.13),
        (8.59, 8.84, 0.13),
        (7.14, 6.35, 0.13),
        (12.45, 8.21, 0.13),
        (10.0, 8.55, 0.13),
        (12.59, 8.52, 0.105),
        (12.38, 8.8, 0.105),
        (11.75, 9.26, 0.105),
        (10.0, 7.55, 0.105),
        (11.04, 9.35, 0.105),
        (8.66, 7.12, 0.105),
        (8.18, 8.18, 0.105),
        (10.4, 7.86, 0.105),
        (7.02, 8.14, 0.105),
        (8.07, 8.52, 0.085),
        (11.73, 8.91, 0.085),
        (11.75, 9.61, 0.085),
        (11.34, 9.03, 0.085),
        (9.64, 7.87, 0.085),
        (10.77, 8.95, 0.085),
        (12.94, 8.25, 0.085),
        (12.09, 8.98, 0.085),
        (10.95, 6.81, 0.085),
        (7.79, 7.62, 0.06),
        (9.82, 8.11, 0.06),
        (10.0, 9.73, 0.04),
    )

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

    # 1.2 -- La baie de Rio ----------------------------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 50),
            degrade(0, 0, 0, 48, "#0A62C2", "#2E9EE2", "#8EDAF2", "#E2F8E2", "#FFF6C2"),
        )
        x, y = SOLEIL
        rayons(x, y, 28, 100, "#FFFFFF", 80)
        halo(x, y, 26, 24, "#FFF2A2", 245)
        ovale(x, y, 9.4, 9.4, "#FFEE9E")
        alea = random.Random(1931)
        for cx, cy, l, h in (
            (17.0, 27.0, 6.6, 3.0),
            (92.0, 25.0, 7.0, 3.2),
            (55.0, 14.4, 4.4, 2.0),
        ):
            nuage(cx, cy, l, h, "#FFFFFF", "#FFFFFF", "#A2D2EE", alea, 22)

    def corcovado():
        alea = random.Random(710)
        for sommets, c in (
            (
                (
                    (-2, 41),
                    (8, 35.6),
                    (20, 38),
                    (30, 33),
                    (48, 37),
                    (60, 40),
                    (80, 37),
                    (102, 40),
                ),
                "#8EC6C2",
            ),
        ):
            remplir(trace((-2, 50), *sommets, (102, 50)), c)
        contour = trace(
            (-2, 50),
            (-2, 41.0),
            (8, 40.0, 16, 36.4),
            (24, 33.0, 30.6, 28.0),
            (35.0, 24.0, 36.6, 22.4),
            (43.4, 22.4),
            (45.4, 24.6, 46.8, 30.0),
            (48.6, 37.0, 55, 41.0),
            (60, 44.0, 64, 50),
        )
        remplir(contour, degrade(0, 22, 0, 50, "#4EA84E", "#1E7E4E", "#0E5A4A"))
        with decoupe(contour):
            paroi = trace(
                (43.0, 22.0),
                (45.4, 24.6, 46.8, 30.0),
                (48.6, 37.0, 55, 41.0),
                (50, 41.0),
                (43.6, 36.6, 42.4, 30.0),
            )
            remplir(paroi, degrade(42, 0, 52, 0, "#C2A88E", "#8E7672", "#6E5E6A"))
            for k in range(5):
                courbe(
                    43.0 + 0.7 * k,
                    24 + 1.2 * k,
                    44.0 + 0.8 * k,
                    31 + 1.4 * k,
                    47.0 + 1.6 * k,
                    38.4 + 0.6 * k,
                    rgba("#4E3E52", 110),
                    0.3,
                )
            for _ in range(nombre(460)):
                x = alea.uniform(-1, 60)
                y = alea.uniform(23, 47)
                r = alea.uniform(0.5, 1.1)
                if x < 41.6 or y > 40:
                    ovale(
                        x,
                        y,
                        r,
                        0.8 * r,
                        rgba(
                            alea.choice(
                                ("#7EC656", "#2E8E4E", "#0E5E46", "#4EA84E", "#A2D85E")
                            ),
                            190,
                        ),
                    )

    def christ(x, y, e):
        """Christ rédempteur, bras ouverts sur la ville."""
        jour, pierre, ombre = "#FFFFFF", "#EAE6DA", "#A8A8A8"
        with repere(x, y, e):
            remplir(
                trace((-2.6, 3.4), (-2.2, 0), (2.2, 0), (2.6, 3.4)),
                degrade(-2.6, 0, 2.6, 0, "#7E7A82", "#5E5A66", "#3E3A4A"),
            )
            for s in (-1, 1):  # manches et mains
                remplir(
                    trace(
                        (0, -10.4),
                        (4.4 * s, -10.0),
                        (7.2 * s, -9.7),
                        (8.4 * s, -9.9),
                        (8.5 * s, -9.0),
                        (7.2 * s, -8.8),
                        (6.2 * s, -7.0),
                        (3.4 * s, -7.4, 1.0 * s, -5.4),
                    ),
                    degrade(0, -10.4, 0, -6, jour, pierre, ombre),
                )
                courbe(1.2 * s, -8.0, 3.6 * s, -7.8, 6.0 * s, -8.4, "#A8A8A8", 0.2)
            robe = trace(
                (-2.0, 0.2),
                (-2.2, -6.0, -1.9, -9.6),
                (0, -11.0, 1.9, -9.6),
                (2.2, -6.0, 2.0, 0.2),
            )
            remplir(robe, degrade(-2, 0, 2, 0, jour, pierre, "#C2C0BA", ombre))
            for k in range(5):
                courbe(
                    -1.3 + 0.6 * k,
                    -7.6 + 0.4 * k,
                    -1.2 + 0.62 * k,
                    -4,
                    -1.4 + 0.7 * k,
                    0,
                    "#A2A2A6",
                    0.18,
                )
            courbe(1.6, -9.0, 0.2, -5.6, -1.7, -4.2, "#8E8E96", 0.3)
            remplir(
                trace(
                    (-1.35, -9.9), (-1.75, -13.6, 0, -13.8), (1.75, -13.6, 1.35, -9.9)
                ),
                degrade(-1.6, 0, 1.6, 0, "#D8D4CA", "#A8A6A8"),
            )
            remplir(
                trace(
                    (-0.9, -12.4),
                    (0, -13.4, 0.9, -12.4),
                    (1.0, -10.8, 0, -9.9),
                    (-1.0, -10.8, -0.9, -12.4),
                ),
                degrade(-1, 0, 1, 0, jour, pierre),
            )
            remplir(
                trace(
                    (-0.9, -11.4),
                    (0, -11.0, 0.9, -11.4),
                    (0.8, -10.2, 0, -9.6),
                    (-0.8, -10.2, -0.9, -11.4),
                ),
                "#C6C2BC",
            )
            for s in (-1, 1):
                ligne(0.22 * s, -12.1, 0.62 * s, -12.05, "#6E6E7E", 0.2)
            ligne(0, -12.0, 0, -11.5, "#8E8E98", 0.16)

    def pain_de_sucre():
        """Pain de Sucre, Morro da Urca et téléphérique."""
        alea = random.Random(1912)
        rocher_ = trace(
            (57.6, 50),
            (59.0, 44.0, 60.6, 35.0),
            (62.6, 21.4, 68.4, 20.4),
            (74.4, 20.6, 77.4, 33.0),
            (79.0, 41.0, 82.0, 50),
        )
        remplir(
            rocher_, degrade(58, 0, 81, 0, "#E8CAA2", "#B28E7E", "#7E6472", "#5E4E66")
        )
        with decoupe(rocher_):
            for _ in range(nombre(36)):
                x = alea.uniform(60, 79)
                y = alea.uniform(22, 42)
                d = (x - 68.5) * 0.05
                courbe(
                    x,
                    y,
                    x + d,
                    y + 3,
                    x + 2.2 * d,
                    y + alea.uniform(4, 9),
                    rgba(alea.choice(("#4E3E56", "#FFE8C2", "#5E8E5E")), 90),
                    alea.uniform(0.2, 0.7),
                )
            for k in range(9):
                ovale(
                    63.6 + 1.2 * k,
                    21.6 + 0.12 * (k - 4) ** 2,
                    1.2,
                    0.9,
                    "#2E8E4E" if k % 2 else "#5EAE4E",
                )
            for _ in range(nombre(150)):
                x = alea.uniform(57, 82)
                y = alea.uniform(41.6 + 1.6 * math.sin(0.7 * x), 50)
                ovale(
                    x,
                    y,
                    alea.uniform(0.6, 1.2),
                    alea.uniform(0.5, 1.0),
                    alea.choice(("#1E7E4E", "#4EA84E", "#0E5E46", "#7EC656")),
                )
        urca = trace((74, 50), (77, 40.4, 84, 37.4), (92, 34.6, 102, 38.0), (102, 50))
        remplir(urca, degrade(0, 35, 0, 50, "#5EB24E", "#1E7E4E", "#0E5A4A"))
        with decoupe(urca):
            for _ in range(nombre(150)):
                ovale(
                    alea.uniform(74, 101),
                    alea.uniform(36, 49),
                    alea.uniform(0.5, 1.1),
                    alea.uniform(0.4, 0.9),
                    rgba(alea.choice(("#8ECE56", "#2E8E4E", "#0E5E46")), 180),
                )
        for d in (0, 0.8):
            courbe(69.4, 20.4 + d, 80, 30.6 + d, 92.0, 35.4 + d, "#3E3A56", 0.26)
        remplir(rect(67.6, 18.9, 3.2, 1.8), "#FFFFFF")
        remplir(rect(67.2, 18.4, 4.0, 0.7), "#E2483E")
        ligne(79.0, 28.6, 79.0, 30.6, "#3E3A56", 0.36)
        cabine = QPainterPath()
        cabine.addRoundedRect(QRectF(76.2, 30.2, 5.6, 3.7), 1.3, 1.3)
        trait(cabine, "#FFFFFF", 0.5)
        remplir(cabine, degrade(0, 30.2, 0, 34, "#FFE23E", "#F2A21E"))
        remplir(rect(76.8, 30.9, 4.4, 1.5), "#2E5E9E")
        for k in range(3):
            ovale(77.7 + 1.3 * k, 31.9, 0.42, 0.5, ("#F2CAA2", "#8E5A3E", "#C2845E")[k])

    def ville():
        """Maisons colorées du morne, immeubles du front de mer."""
        alea = random.Random(47)
        for j in (3, 2, 1, 0):
            for k in range(9 - j):
                x, y = -1.4 + 3.3 * k + 1.5 * (j % 2), 46.6 - 2.5 * j + alea.uniform(
                    -0.3, 0.3
                )
                c = alea.choice(
                    (
                        "#FFB23E",
                        "#F2607E",
                        "#4EC2B2",
                        "#FFE26E",
                        "#5E9EE2",
                        "#FF8E5E",
                        "#FFFFFF",
                        "#B27ED2",
                    )
                )
                remplir(
                    rect(x, y - 2.5, 3.0, 5.2),
                    degrade(x, 0, x + 3, 0, c, mix(c, "#5E3E6E", 0.28)),
                )
                ligne(x - 0.1, y - 2.5, x + 3.1, y - 2.5, mix(c, "#FFFFFF", 0.6), 0.3)
                remplir(rect(x + 0.5, y - 1.7, 0.8, 1.0), "#4E3E6E")
                remplir(rect(x + 1.8, y - 1.7, 0.7, 1.0), "#FFF2B2")
        for k in range(14):
            x, h = 27.4 + 2.3 * k, alea.uniform(3.4, 6.2)
            remplir(
                rect(x, 49.6 - h, 2.1, h + 1),
                degrade(x, 0, x + 2.1, 0, "#FFFFFF", "#E8E6EE", "#A8B2CE"),
            )
            for j in range(int(h / 0.95)):
                ligne(
                    x + 0.3,
                    50.1 - h + 0.95 * j,
                    x + 1.7,
                    50.1 - h + 0.95 * j,
                    "#6E8EB8",
                    0.3,
                )

    def mer_et_plage():
        alea = random.Random(1970)
        remplir(
            rect(-1, 49.4, 102, 12),
            degrade(0, 49.4, 0, 59, "#0E7EC2", "#16AAD2", "#6EE2D8"),
        )
        vagues(50.2, 56, ("#FFFFFF", "#8EEAEA", "#0E6EB2"), alea, 110)
        plage = trace(
            (-1, 101),
            (-1, 58.4),
            (12, 56.2, 26, 57.6),
            (42, 59.2, 58, 57.0),
            (76, 55.2, 101, 58.0),
            (101, 101),
        )
        trait(plage, "#FFFFFF", 1.7)
        remplir(
            plage, degrade(0, 56, 0, 93, "#D2AE7E", "#FFEABA", "#FFDC9E", "#EEB87A")
        )
        with decoupe(plage):
            for _ in range(nombre(130)):
                y = alea.uniform(61, 94)
                x, l = alea.uniform(0, 100), 0.03 * (y - 40)
                courbe(
                    x - l,
                    y,
                    x,
                    y + 0.5 * l,
                    x + l,
                    y,
                    rgba(alea.choice(("#C28E5E", "#FFFBE2", "#D8A468")), 130),
                    0.26,
                )

    def parasol(x, y, e, c1, c2):
        with repere(x, y, e, 8):
            halo(1.6, 0.4, 7.0, 1.2, "#9E6A4E", 150)
            ligne(0, 0, 0, -10.6, "#FFFFFF", 0.6)
            toile = trace(
                (-7.4, -8.4),
                (-5.6, -14.6, 0, -14.8),
                (5.6, -14.6, 7.4, -8.4),
                (5.6, -9.4, 3.7, -8.6),
                (1.9, -9.6, 0, -8.7),
                (-1.9, -9.6, -3.7, -8.6),
                (-5.6, -9.4, -7.4, -8.4),
            )
            remplir(toile, c1)
            with decoupe(toile):
                for a, b in ((-7.4, -3.7), (0, 3.7)):
                    remplir(trace((0, -14.8), (a, -8.0), (b, -8.0)), c2)
                halo(4, -9, 6, 4, "#3E1E4E", 70)

    # 1.3 -- Le but et son gardien ---------------------------------------------

    def but():
        """Cage de plage et son filet."""
        fond = trace((79.6, 54.6), (101, 53.0), (101, 82.4), (79.6, 78.6))
        remplir(
            trace((74.4, 82.0), (79.6, 78.6), (101, 82.4), (101, 90)),
            rgba("#B2784E", 60),
        )
        with decoupe(trace((74.4, 52.2), (101, 49.2), (101, 90), (74.4, 82.4))):
            for k in range(15):
                ligne(
                    79.6 + 1.75 * k, 50, 79.6 + 1.75 * k, 84, rgba("#FFFFFF", 200), 0.22
                )
            for k in range(15):
                ligne(
                    79.6,
                    54.6 + 1.75 * k,
                    102,
                    53.0 + 2.1 * k,
                    rgba("#FFFFFF", 200),
                    0.22,
                )
                ligne(
                    74.4,
                    52.6 + 2.05 * k,
                    79.6,
                    54.6 + 1.72 * k,
                    rgba("#FFFFFF", 200),
                    0.22,
                )
            for k in range(1, 4):
                ligne(
                    74.4 + 1.3 * k,
                    52.4,
                    74.4 + 1.3 * k,
                    82.0 - 0.8 * k,
                    rgba("#FFFFFF", 200),
                    0.22,
                )
        trait(
            trace((79.6, 54.6), (79.6, 78.6), (101, 82.4), ferme=False), "#D2DEE8", 0.5
        )
        halo(74.4, 82.6, 3.4, 0.8, "#8E5A3E", 190)
        for c, ep, d in (("#A2AEC2", 2.0, 0.0), ("#FFFFFF", 1.3, -0.25)):
            trait(
                trace(
                    (74.4 + d, 82.4), (74.4 + d, 52.2 + d), (102, 49.1 + d), ferme=False
                ),
                c,
                ep,
            )

    def griffes(x, y, s):
        """Trois griffes recourbées par-dessus la barre."""
        for k in range(3):
            trait(
                trace(
                    (x - 1.3 + 1.3 * k, y + 1.6),
                    (
                        x - 1.3 + 1.3 * k + 0.2 * s,
                        y - 2.6,
                        x - 1.3 + 1.3 * k + 1.0 * s,
                        y - 0.4,
                    ),
                    ferme=False,
                ),
                "#6E5A52",
                1.0,
            )
            trait(
                trace(
                    (x - 1.4 + 1.3 * k, y + 1.4),
                    (
                        x - 1.4 + 1.3 * k + 0.2 * s,
                        y - 2.6,
                        x - 1.4 + 1.3 * k + 0.9 * s,
                        y - 0.5,
                    ),
                    ferme=False,
                ),
                "#F2E2C2",
                0.6,
            )

    def paresseux(x, y, e):
        """Gardien suspendu à la barre, un gant tendu, sans se presser."""
        clair, poil, brun, nuit = "#D8C6A6", "#AE9674", "#7E6650", "#4E3E3A"

        def membre(points, largeurs, c):
            m = ruban(lisser(points, 9), largeurs)
            for (px, py), l in ((points[0], largeurs[0]), (points[-1], largeurs[-1])):
                m.addEllipse(QPointF(px, py), l, l)
            m.setFillRule(Qt.FillRule.WindingFill)
            remplir(m, c)
            axe = lisser(points, 9)
            pelage(
                axe[1:-1],
                0.7 * min(largeurs),
                1.5,
                0.35,
                1,
                (clair, brun, "#C2AE8A"),
                0.26,
                4,
                60,
            )

        with repere(x, y, e):
            for s in (-1, 1):  # pattes arrière ballantes
                membre(
                    [(4.4 * s, 20.6), (7.6 * s, 24.4), (6.0 * s, 29.4)],
                    (3.6, 3.0, 2.2),
                    degrade(0, 18, 0, 31, poil, brun),
                )
                for k in range(3):
                    courbe(
                        (4.8 + 1.1 * k) * s,
                        30.8,
                        (4.6 + 1.2 * k) * s,
                        33.0,
                        (5.8 + 1.2 * k) * s,
                        33.8,
                        "#F2E2C2",
                        0.66,
                    )
            membre(
                [(6.0, 8.6), (11.4, 1.6), (9.4, -9.4)],
                (3.6, 2.9, 2.2),
                degrade(0, -10, 0, 10, clair, poil),
            )
            corps = trace(
                (-6.4, 5.0),
                (-10.4, 12.0, -8.6, 19.6),
                (-6.4, 26.0, 0, 26.0),
                (6.4, 26.0, 8.6, 19.6),
                (10.4, 12.0, 6.4, 5.0),
                (0, 1.0, -6.4, 5.0),
            )
            remplir(corps, degrade(0, 3, 0, 26, "#C2AC88", poil, brun))
            ovale(0, 15.6, 5.6, 7.6, rgba("#E8D8BA", 150))
            pelage(
                [
                    (-7.4, 8),
                    (-8.8, 14),
                    (-7.4, 21),
                    (0, 24.6),
                    (7.4, 21),
                    (8.8, 14),
                    (7.4, 8),
                ],
                1.1,
                2.0,
                0.1,
                1,
                (clair, brun, "#C2AE8A"),
                0.3,
                6,
                190,
            )
            membre(
                [(-5.8, 8.8), (-12.0, 7.6), (-13.0, 0.4)],
                (3.6, 2.9, 2.2),
                degrade(-16, 0, -4, 0, clair, poil),
            )
            # Gant de gardien
            with repere(-13.2, -2.6, 0.92, -12):
                for k in range(4):
                    doigt = ruban(
                        [
                            (-2.4 + 1.65 * k, 0),
                            (-3.0 + 2.05 * k, -5.0 - 0.7 * (k in (1, 2))),
                        ],
                        (1.0, 0.95),
                    )
                    doigt.addEllipse(
                        QPointF(-3.0 + 2.05 * k, -5.0 - 0.7 * (k in (1, 2))), 0.95, 0.95
                    )
                    doigt.setFillRule(Qt.FillRule.WindingFill)
                    remplir(doigt, "#FF7E2E")
                pouce = ruban([(2.2, 1.6), (5.0, -0.8)], (1.1, 1.0))
                pouce.addEllipse(QPointF(5.0, -0.8), 1.0, 1.0)
                pouce.setFillRule(Qt.FillRule.WindingFill)
                remplir(pouce, "#E2601E")
                paume = QPainterPath()
                paume.addRoundedRect(QRectF(-3.5, -1.8, 7.0, 6.0), 1.8, 1.8)
                remplir(paume, degrade(-3.5, 0, 3.5, 0, "#FFA24E", "#FF7E2E"))
                ovale(0, 1.0, 2.0, 1.8, "#FFFFFF")
                remplir(rect(-3.3, 3.6, 6.6, 1.7), "#1E4EB2")
            # Tête et sourire
            tete = trace(
                (-7.6, -0.6),
                (-7.8, -8.0, 0, -8.2),
                (7.8, -8.0, 7.6, -0.6),
                (7.0, 6.6, 0, 6.8),
                (-7.0, 6.6, -7.6, -0.6),
            )
            remplir(tete, degrade(0, -8, 0, 7, "#A88E6E", poil, brun))
            pelage(
                [(-6.8, 1), (-6.4, -5), (0, -7.4), (6.4, -5), (6.8, 1)],
                0.7,
                1.7,
                0,
                1,
                (clair, brun, "#C2AE8A"),
                0.28,
                9,
                90,
            )
            remplir(
                trace(
                    (-6.0, -0.4),
                    (-5.4, -5.2, 0, -5.0),
                    (5.4, -5.2, 6.0, -0.4),
                    (5.6, 5.4, 0, 5.6),
                    (-5.6, 5.4, -6.0, -0.4),
                ),
                degrade(0, -5, 0, 5.6, "#FFF2D8", "#EED8B2"),
            )
            for s in (-1, 1):
                remplir(
                    trace(
                        (1.3 * s, -1.6),
                        (3.4 * s, -3.4, 6.6 * s, 0.6),
                        (6.6 * s, 2.8, 5.0 * s, 2.2),
                        (2.4 * s, 1.8, 1.3 * s, -1.6),
                    ),
                    "#6E5246",
                )
                ovale(3.2 * s, -0.7, 1.25, 1.35, "#1A1216")
                ovale(2.8 * s, -1.2, 0.44, 0.44, "#FFFFFF")
                remplir(
                    trace(
                        (1.8 * s, -1.0),
                        (3.2 * s, -3.0, 4.6 * s, -0.7),
                        (3.2 * s, -1.5, 1.8 * s, -1.0),
                    ),
                    "#8E6E5A",
                )
                ovale(4.6 * s, 3.0, 1.1, 0.7, rgba("#FF8E7E", 120))
            ovale(0, 1.3, 1.9, 1.3, nuit)
            ovale(-0.4, 0.9, 0.7, 0.34, "#8E7A76")
            courbe(-3.8, 2.7, 0, 5.4, 3.8, 2.7, nuit, 0.56)

    def toucan(x, y, e):
        """Toucan toco arbitre, sifflet au cou."""
        with repere(x, y, e):
            remplir(trace((3.0, -3.4), (8.6, 2.4), (6.6, 4.4), (1.0, -0.6)), "#241E2E")
            for d in (-1.2, 1.0):
                ligne(d, -1.2, d, 0.2, "#5E8EB2", 0.9)
                for a in (-0.8, 0, 0.8):
                    ligne(d, 0.0, d + a - 0.3, 0.9, "#5E8EB2", 0.5)
            corps = trace(
                (-1.6, -13.8),
                (3.4, -14.6, 4.2, -10.0),
                (6.6, -4.4, 4.4, -1.6),
                (1.6, 0.6, -2.4, -1.4),
                (-6.0, -4.0, -4.8, -9.6),
                (-4.4, -13.4, -1.6, -13.8),
            )
            remplir(corps, degrade(-5, 0, 6, 0, "#4E465E", "#241E2E", "#120E1A"))
            remplir(
                trace(
                    (-3.4, -12.2),
                    (1.6, -12.2, 1.4, -8.4),
                    (0.8, -5.4, -2.6, -5.8),
                    (-5.4, -6.8, -4.6, -10.0),
                ),
                degrade(0, -12, 0, -5.6, "#FFFFFF", "#FFF2D2"),
            )
            courbe(-4.0, -6.4, -1.6, -4.4, 0.8, -6.2, "#E2283E", 0.7)
            bec = trace(
                (-3.6, -13.2),
                (-10.6, -15.6, -14.8, -8.4),
                (-15.2, -6.6, -14.2, -6.2),
                (-10.0, -9.2, -4.2, -8.8),
            )
            remplir(bec, degrade(0, -14.4, 0, -7, "#FFD23E", "#FF9A1E", "#F2601E"))
            remplir(
                trace(
                    (-12.8, -11.0),
                    (-14.4, -9.4, -14.8, -8.4),
                    (-15.2, -6.6, -14.2, -6.2),
                    (-13.0, -7.2, -12.0, -7.7),
                    (-11.8, -9.4, -12.8, -11.0),
                ),
                "#241E2E",
            )
            courbe(-4.2, -10.4, -9.4, -11.4, -13.6, -7.6, "#B2421E", 0.3)
            remplir(
                trace(
                    (-3.6, -13.2),
                    (-4.4, -13.4),
                    (-5.0, -11.0, -4.8, -8.9),
                    (-4.0, -8.8),
                ),
                "#241E2E",
            )
            ovale(-1.5, -11.7, 1.35, 1.25, "#FF9A2E")
            ovale(-1.5, -11.7, 0.85, 0.85, "#2E7ED2")
            ovale(-1.6, -11.7, 0.5, 0.54, "#0E0A14")
            ovale(-1.8, -12.0, 0.2, 0.2, "#FFFFFF")
            ovale(-1.4, -3.9, 1.3, 1.2, "#C2CEDE")
            remplir(rect(-3.8, -5.0, 2.6, 1.1), "#F2F6FA")
            ovale(-1.4, -3.9, 0.5, 0.46, "#3E3A56")

    # 1.4 -- La joueuse et son public ------------------------------------------

    def membre_humain(points, largeurs, c):
        m = ruban(lisser(points, 10), largeurs)
        m.addEllipse(QPointF(*points[0]), largeurs[0], largeurs[0])
        m.addEllipse(QPointF(*points[-1]), largeurs[-1], largeurs[-1])
        m.setFillRule(Qt.FillRule.WindingFill)
        remplir(m, c)

    def rubans_bonfim(x, y, angle, l):
        """Bracelets porte-bonheur de Bahia."""
        with repere(x, y, 1, angle):
            for k, c in enumerate(("#E2283E", "#FFE23E", "#1E9E5E")):
                ligne(-l, -0.8 + 0.8 * k, l, -0.8 + 0.8 * k, c, 0.62)

    def joueuse(x, y, e):
        """Retourné : dos au but, le pied droit à la verticale."""
        clair, peau, ombre = "#D8986A", "#B8744A", "#8A4E3A"
        with repere(x, y, e):
            halo(51, 89.6, 17, 2.0, "#8E5236", 210)
            # Bras et jambe du second plan
            membre_humain(
                [(61.0, 68.0), (70.4, 74.4), (74.6, 82.0)], (2.2, 1.8, 1.3), ombre
            )
            for a in (-0.9, 0.1, 1.1):
                membre_humain(
                    [(74.8 + 0.5 * a, 82.6), (75.6 + 1.1 * a, 85.4)],
                    (0.62, 0.52),
                    ombre,
                )
            membre_humain(
                [(43.4, 68.4), (35.0, 62.4), (33.0, 73.2)],
                (4.2, 3.1, 1.9),
                degrade(0, 60, 0, 75, clair, peau, ombre),
            )
            remplir(
                trace(
                    (34.9, 72.8),
                    (36.0, 76.4, 33.6, 77.2),
                    (30.6, 81.6, 28.2, 81.2),
                    (26.8, 80.2, 28.6, 77.6),
                    (30.8, 75.6, 31.2, 72.4),
                ),
                degrade(28, 76, 35, 78, peau, ombre),
            )
            rubans_bonfim(33.0, 72.0, 8, 2.0)
            # Maillot
            tronc = trace(
                (61.4, 61.8),
                (55.0, 59.0, 47.6, 61.2),
                (47.0, 73.8),
                (54.6, 75.6, 62.0, 72.2),
                (65.4, 67.4, 61.4, 61.8),
            )
            remplir(
                tronc,
                degrade(0, 60, 0, 75.4, "#FFF27E", "#FFDC1E", "#FFC41E", "#DE8E1E"),
            )
            with decoupe(tronc):
                for k in range(3):
                    courbe(
                        48.4 + 0.8 * k,
                        60.6 + 4.4 * k,
                        50.6 + 0.8 * k,
                        62 + 4.0 * k,
                        52.8,
                        61.4 + 4.6 * k,
                        rgba("#C27E1E", 110),
                        0.4,
                    )
            trait(
                trace((60.8, 61.4), (66.0, 66.6, 62.0, 72.4), ferme=False),
                "#0E9E5A",
                1.3,
            )
            with repere(53.6, 67.0, 0.94, 94):
                trait(
                    trace((-3.0, -2.0), (-1.8, -3.2), (-1.8, 3.2), ferme=False),
                    "#0E8A4A",
                    1.3,
                )
                zero = QPainterPath()
                zero.addEllipse(QPointF(1.8, 0), 1.9, 3.1)
                trait(zero, "#0E8A4A", 1.3)
            # Jambe de frappe
            membre_humain(
                [(44.6, 64.8), (41.0, 54.4), (43.6, 43.8)],
                (4.3, 3.1, 1.9),
                degrade(38, 0, 47, 0, clair, peau, ombre),
            )
            remplir(
                trace(
                    (41.8, 45.0),
                    (39.8, 42.2, 41.8, 40.6),
                    (44.2, 37.8, 46.4, 34.2),
                    (48.6, 33.0, 49.0, 35.4),
                    (48.6, 39.2, 45.6, 44.6),
                ),
                degrade(41, 38, 48, 42, clair, peau, ombre),
            )
            for k in range(4):
                ovale(
                    46.7 + 0.72 * k,
                    33.9 + 0.5 * k,
                    0.72,
                    0.66,
                    clair if k < 2 else peau,
                )
            rubans_bonfim(43.4, 45.4, -8, 2.1)
            # Short
            short = trace(
                (48.8, 60.8),
                (47.6, 57.0),
                (43.4, 56.2, 38.4, 58.4),
                (38.8, 61.8, 40.4, 63.4),
                (37.8, 63.2, 36.4, 63.0),
                (35.4, 67.4, 37.0, 71.8),
                (42.0, 74.6, 48.8, 74.4),
                (50.6, 67, 48.8, 60.8),
            )
            remplir(short, degrade(0, 57, 0, 74, "#4E8EF2", "#1E5ED2", "#163E9E"))
            courbe(39.0, 58.4, 43.2, 57.2, 47.4, 57.8, "#FFFFFF", 0.6)
            courbe(36.7, 63.4, 35.9, 67.4, 37.2, 71.4, "#FFFFFF", 0.6)
            courbe(40.6, 63.6, 43.4, 65.6, 47.2, 65.0, rgba("#0E2A72", 160), 0.4)
            # Tête : cheveux, visage tourné vers le ballon
            membre_humain([(61.4, 66.8), (66.0, 64.4)], (2.3, 2.1), ombre)
            with repere(68.6, 62.0, 1.08, 56):
                alea = random.Random(10)
                boucles = (
                    (3.6, -3.4, 5.4),
                    (0.0, -5.4, 4.4),
                    (6.6, 0.8, 4.4),
                    (6.2, -7.0, 4.2),
                    (9.6, -2.8, 4.2),
                    (4.6, 4.6, 2.8),
                    (2.6, -8.8, 3.0),
                )
                for bx, by, br in boucles:
                    ovale(bx, by, br, br, "#2E1822")
                for bx, by, br in boucles:
                    for k in range(16 if detail else 7):  # mèches en spirale
                        a, d = 2.4 * k + alea.uniform(-0.3, 0.3), 0.92 * br * math.sqrt(
                            (k + 0.5) / 16
                        )
                        px, py = bx + d * math.cos(a), by + d * math.sin(a)
                        q = alea.uniform(0.6, 0.85)
                        c = mix(
                            "#7E4836",
                            "#3E2028",
                            min(1, max(0, 0.5 + 0.07 * (px - 3) - 0.05 * py)),
                        )
                        trait(
                            trace(
                                (px - q, py + 0.3 * q),
                                (
                                    px - 0.8 * q,
                                    py - 1.3 * q,
                                    px + 0.5 * q,
                                    py - 0.8 * q,
                                ),
                                (
                                    px + 1.2 * q,
                                    py + 0.2 * q,
                                    px + 0.2 * q,
                                    py + 0.7 * q,
                                ),
                                ferme=False,
                            ),
                            c,
                            0.42,
                        )
                visage = trace(
                    (-5.0, -3.2),
                    (-5.7, 0.8, -4.8, 3.4),
                    (-3.8, 6.4, -1.0, 6.6),
                    (3.0, 6.0, 4.4, 1.6),
                    (5.0, -3.4, 3.6, -5.4),
                    (-3.4, -7.0, -5.0, -3.2),
                )
                remplir(visage, degrade(-5, 0, 5, 0, "#E2A272", "#C8845A", "#A2603E"))
                ovale(4.2, 0.8, 1.2, 1.6, "#A2603E")
                ovale(4.7, 2.7, 0.5, 0.5, "#FFD23E")
                for px, w in ((-3.2, 1.15), (0.6, 1.4)):
                    ovale(px, -0.4, w, 1.6, "#FFFFFF")
                    ovale(px - 0.3, -0.7, 0.86, 1.1, "#3E2218")
                    ovale(px - 0.6, -1.2, 0.36, 0.36, "#FFFFFF")
                    courbe(
                        px - w - 0.1,
                        -1.4,
                        px,
                        -2.5,
                        px + w + 0.2,
                        -1.2,
                        "#2A1620",
                        0.42,
                    )
                    courbe(
                        px - 1.2, -3.1, px + 0.1, -4.0, px + 1.4, -3.3, "#3E2218", 0.5
                    )
                courbe(-1.9, 0.6, -2.9, 2.0, -1.7, 2.1, "#8A4E3A", 0.34)
                sourire = trace(
                    (-4.0, 2.9),
                    (-1.6, 3.7, 1.4, 2.7),
                    (0.6, 5.6, -1.7, 5.5),
                    (-3.6, 5.2, -4.0, 2.9),
                )
                remplir(sourire, "#8E1E3A")
                with decoupe(sourire):
                    remplir(rect(-5, 2.4, 8, 1.6), "#FFFFFF")
                ovale(2.6, 2.4, 1.1, 0.7, rgba("#FF6E5E", 110))
                remplir(
                    trace(
                        (-5.2, -3.0),
                        (-3.6, -5.4, 0.4, -4.8),
                        (3.4, -4.4, 4.8, -2.4),
                        (5.4, -4.2),
                        (3.4, -6.4, 0.2, -6.8),
                        (-4.0, -7.2, -5.2, -4.6),
                    ),
                    "#0E9E5A",
                )
                for bx, by, br in (
                    (-2.6, -7.0, 1.9),
                    (0.4, -7.8, 2.2),
                    (3.2, -7.2, 2.2),
                ):
                    ovale(bx, by, br, br, "#2A1620")
                    trait(
                        trace(
                            (bx - 0.8, by), (bx, by - 1.4, bx + 0.8, by), ferme=False
                        ),
                        "#5E3430",
                        0.4,
                    )
            # Bras tendu vers le sable
            membre_humain(
                [(59.4, 70.6), (65.0, 77.6), (62.4, 85.6)],
                (2.4, 1.9, 1.4),
                degrade(58, 0, 67, 0, clair, peau, ombre),
            )
            for a in (-1.2, -0.3, 0.6, 1.4):
                membre_humain(
                    [(62.2 + 0.5 * a, 86.0), (61.6 + 1.3 * a, 88.8)], (0.68, 0.56), peau
                )
            rubans_bonfim(62.7, 84.2, 12, 1.5)
            manche = trace(
                (56.6, 70.4),
                (58.6, 66.8, 62.6, 68.8),
                (65.2, 72.2, 66.0, 75.0),
                (63.2, 77.0, 61.0, 77.4),
                (58.2, 74.6, 56.6, 70.4),
            )
            remplir(manche, degrade(57, 68, 64, 76, "#FFE23E", "#FFC41E", "#DE8E1E"))
            courbe(61.2, 77.0, 63.6, 76.6, 65.8, 74.8, "#0E9E5A", 0.8)

    def ballon(x, y, r, dx, dy):
        """Ballon et son sillage."""
        for k, (c, a) in enumerate(
            (("#FFFFFF", 190), ("#FFE23E", 220), ("#FFFFFF", 170))
        ):
            d = -2.0 + 2.0 * k
            remplir(
                trace(
                    (dx + 0.6 * d, dy + 0.4 * d),
                    (
                        dx + 2.0 + 0.3 * d,
                        dy - 7.6 + 0.7 * d,
                        x - 0.6,
                        y + 0.8 * d - 0.5,
                    ),
                    (x - 0.4, y + 0.8 * d + 0.7),
                    (
                        dx + 2.8 + 0.3 * d,
                        dy - 6.6 + 0.7 * d,
                        dx + 0.6 * d,
                        dy + 0.4 * d,
                    ),
                ),
                rgba(c, a),
            )
        boule = QPainterPath()
        boule.addEllipse(QPointF(x, y), r, r)
        remplir(
            boule,
            radial(x - 0.4 * r, y - 0.5 * r, 1.9 * r, "#FFFFFF", "#F6F8FF", "#A8B8D8"),
        )
        with decoupe(boule):

            def pentagone(px, py, q, a):
                return [
                    (
                        px + q * math.cos(math.radians(a + 72 * k)),
                        py + q * math.sin(math.radians(a + 72 * k)),
                    )
                    for k in range(5)
                ]

            coeur = pentagone(x + 0.05 * r, y, 0.36 * r, 14)
            remplir(trace(*coeur), "#1E2A5E")
            for k, (px, py) in enumerate(coeur):
                a = 14 + 72 * k
                u, v = math.cos(math.radians(a)), math.sin(math.radians(a))
                ligne(px, py, x + 0.72 * r * u, y + 0.72 * r * v, "#1E2A5E", 0.3)
                remplir(
                    trace(
                        *pentagone(x + 1.0 * r * u, y + 1.0 * r * v, 0.36 * r, a + 180)
                    ),
                    "#1E2A5E",
                )
        trait(boule, "#3E4E82", 0.3)

    def capybara(x, y, e):
        """Capybara de fanfare, coiffe de plumes et surdo."""
        with repere(x, y, e):
            halo(2, 0.6, 20, 1.8, "#8E5236", 210)
            # Coiffe de carnaval
            for k in range(9):
                a = -170 + 17.5 * k
                c = ("#0EA85E", "#FFD21E", "#F2387E", "#1E8EE2", "#FF7E1E")[k % 5]
                l = 15.4 - 0.24 * (k - 4.0) ** 2
                plume(
                    2.6,
                    -29.4,
                    a,
                    l,
                    2.1,
                    degrade(
                        0, 0, l, 0, mix(c, "#3E1E5E", 0.25), c, mix(c, "#FFFFFF", 0.45)
                    ),
                    mix(c, "#FFFFFF", 0.7),
                )
                t = math.radians(a)
                ovale(
                    2.6 + 0.8 * l * math.cos(t),
                    -29.4 + 0.8 * l * math.sin(t),
                    0.85,
                    0.85,
                    "#FFF6CE",
                )
            corps = trace(
                (-9.0, 0.4),
                (-17.6, 0.4, -17.4, -8.0),
                (-17.0, -17.4, -9.0, -20.8),
                (-5.4, -23.4, -3.4, -27.6),
                (-1.6, -32.2, 4.0, -31.8),
                (8.6, -31.4, 13.6, -29.2),
                (16.6, -27.8, 16.4, -23.8),
                (16.2, -19.6, 12.4, -19.4),
                (8.4, -18.8, 6.6, -16.4),
                (6.2, -11.4, 5.2, -7.0),
                (5.6, -3.0, 6.0, -0.8),
                (8.8, -0.6, 8.8, 0.8),
                (1.4, 1.0),
                (-1.0, -3.4),
                (-2.0, 0.6),
            )
            remplir(
                corps, degrade(0, -32, 0, 1, "#D8965A", "#B8703E", "#8E4E32", "#6E3A2E")
            )
            with decoupe(corps):
                courbe(
                    -13.6, -1.0, -14.0, -12.0, -5.6, -11.6, rgba("#5E2E28", 150), 0.6
                )
                courbe(-5.6, -11.6, -1.4, -9.0, -2.6, -3.4, rgba("#5E2E28", 150), 0.6)
                halo(-8.0, -17.0, 8.0, 4.0, "#F2B87A", 120)
                halo(15.0, -24.0, 3.8, 4.8, "#5E2E28", 170)
            remplir(
                trace(
                    (-1.4, -27.6),
                    (-2.4, -31.6, 0.4, -32.0),
                    (2.4, -31.2, 1.8, -28.4),
                    (0.2, -26.8, -1.4, -27.6),
                ),
                "#8E4E32",
            )
            ovale(0.4, -29.4, 0.95, 1.2, "#5E2E28")
            ovale(6.4, -27.4, 1.35, 1.35, "#2E1618")
            ovale(6.0, -27.9, 0.44, 0.44, "#FFFFFF")
            courbe(4.9, -29.0, 6.2, -30.2, 7.7, -29.4, "#7E4430", 0.5)
            ovale(14.9, -26.0, 0.7, 0.95, "#2E1618")
            courbe(16.0, -22.2, 12.6, -21.2, 9.8, -22.8, "#4E2426", 0.5)
            ovale(9.4, -23.8, 1.4, 0.9, rgba("#FF7E6E", 110))
            # Bandeau
            remplir(
                trace(
                    (-2.0, -30.2),
                    (1.2, -34.8, 6.8, -31.0),
                    (6.6, -29.4),
                    (1.6, -32.4, -1.4, -28.6),
                ),
                "#FFD21E",
            )
            for k in range(4):
                ovale(
                    -0.4 + 1.9 * k,
                    -31.4 - 0.9 * math.sin(0.4 + 0.9 * k),
                    0.62,
                    0.62,
                    ("#F2387E", "#0EA85E")[k % 2],
                )
            # Surdo
            for px in (12.4, 21.6):
                ligne(px, -1.0, px + (0.6 if px > 15 else -0.6), 1.2, "#8E92AE", 0.8)
            fut = trace((9.4, -12.4), (24.6, -12.4), (24.6, -0.8), (17, 2.0, 9.4, -0.8))
            remplir(fut, degrade(9.4, 0, 24.6, 0, "#2EC27E", "#0E9E5A", "#0A6A4A"))
            with decoupe(fut):
                for k in range(7):
                    remplir(
                        trace(
                            (9.4 + 2.55 * k, -10.6),
                            (10.7 + 2.55 * k, -6.0),
                            (9.4 + 2.55 * k, -1.4),
                            (8.1 + 2.55 * k, -6.0),
                        ),
                        "#FFD21E",
                    )
                    ligne(
                        9.4 + 2.55 * k,
                        -12,
                        9.4 + 2.55 * k,
                        1,
                        rgba("#FFFFFF", 150),
                        0.2,
                    )
            trait(
                trace((9.4, -0.8), (17, 2.0, 24.6, -0.8), ferme=False), "#E8ECF6", 1.2
            )
            ovale(17, -12.4, 7.9, 2.3, "#A2AEC2")
            ovale(17, -12.7, 7.5, 2.0, "#FFFBF2")
            # Patte et mailloche
            ligne(10.4, -17.6, 18.4, -14.8, "#8E5A3E", 0.9)
            ovale(19.0, -14.7, 1.8, 1.6, radial(18.6, -15.2, 2.6, "#FFFFFF", "#F2387E"))
            membre_humain(
                [(2.6, -14.6), (6.8, -12.8), (10.8, -17.0)],
                (3.0, 2.3, 1.6),
                degrade(0, -19, 0, -10, "#C27A48", "#A2603A"),
            )
            for k in range(3):
                trait(
                    trace(
                        (16.8 + 2.8 * k, -17.8 - 0.3 * k),
                        (17.2 + 3.2 * k, -19.4 - 0.4 * k),
                        ferme=False,
                    ),
                    "#FFFFFF",
                    0.6,
                )

    def ipe():
        """Branche d'ipê jaune en fleur."""
        branche(
            [(102, 6.0), (93, 5.4), (85, 2.4), (78, 2.0)],
            (0.9, 0.7, 0.4, 0.2),
            "#4E3632",
            "#7E5A48",
            "#C29A72",
            4,
        )
        alea = random.Random(27)
        for bx, by, r in (
            (80.4, 1.6, 2.6),
            (86.4, 3.4, 3.4),
            (92.6, 1.8, 3.2),
            (96.6, 7.6, 3.8),
            (90.4, 7.6, 2.2),
        ):
            for k in range(9 if detail else 6):
                a, d = 2.4 * k, r * math.sqrt((k + 0.4) / 9)
                corolle(
                    bx + d * math.cos(a),
                    by + d * math.sin(a),
                    alea.uniform(1.3, 1.7),
                    5,
                    alea.uniform(0, 72),
                    alea.choice(("#FFD21E", "#FFE84E", "#FFBE1E")),
                    "#F28E1E",
                    0.62,
                )

    def frise():
        """Vagues noires et blanches du calçadão."""
        fond = rect(-1, 93.2, 102, 8)
        remplir(fond, "#FBF6EA")
        with decoupe(fond):
            for j in range(-1, 4):
                haut = [
                    (
                        -2 + 0.5 * k,
                        94.0
                        + 3.4 * j
                        + 1.9 * math.sin(math.tau * (-2 + 0.5 * k) / 12.5),
                    )
                    for k in range(209)
                ]
                bas = [
                    (
                        -2 + 0.5 * k,
                        95.3
                        + 3.4 * j
                        + 1.9 * math.sin(math.tau * (-2 + 0.5 * k) / 12.5 - 0.62),
                    )
                    for k in range(209)
                ]
                remplir(trace(*haut, *bas[::-1]), "#1E1A26")
            if detail:
                for k in range(60):
                    ligne(
                        -1 + 1.7 * k, 93, -1.6 + 1.7 * k, 101, rgba("#8E8A92", 90), 0.1
                    )
                for k in range(5):
                    ligne(
                        -1,
                        94.4 + 1.4 * k,
                        101,
                        94.4 + 1.4 * k,
                        rgba("#8E8A92", 90),
                        0.1,
                    )
        remplir(rect(-1, 92.9, 102, 0.8), "#0E9E5A")

    def drapeau():
        """Losange d'or, ciel de Rio et devise."""
        h = 12.6
        m = h / 14
        with cadre_drapeau(20 * m, h):
            remplir(rect(0, 0, 20 * m, h), "#009440")
            remplir(
                trace(
                    (1.7 * m, 7 * m),
                    (10 * m, 1.7 * m),
                    (18.3 * m, 7 * m),
                    (10 * m, 12.3 * m),
                ),
                "#FFCB00",
            )
            globe = QPainterPath()
            globe.addEllipse(QPointF(10 * m, 7 * m), 3.5 * m, 3.5 * m)
            remplir(globe, "#302681")
            with decoupe(globe):
                arc = QPainterPath()
                arc.addEllipse(QPointF(8 * m, 14 * m), 8.25 * m, 8.25 * m)
                trait(arc, "#FFFFFF", 0.5 * m)
            if detail:
                for k, signe in enumerate("ORDEM E PROGRESSO"):
                    a = math.radians(-97.5 + 2.62 * k + 0.09 * k)
                    if signe != " ":
                        with repere(
                            8 * m + 8.25 * m * math.cos(a),
                            14 * m + 8.25 * m * math.sin(a),
                            1,
                            math.degrees(a) + 90,
                        ):
                            trait(
                                rect(-0.1 * m, -0.14 * m, 0.2 * m, 0.28 * m),
                                "#009440",
                                0.07 * m,
                            )
            for x, y, r in ETOILES:
                remplir(etoile(x * m, y * m, 1.25 * r * m), "#FFFFFF")

    # 1.5 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        corcovado()
        christ(40.0, 20.6, 1.0)
        pain_de_sucre()
        ville()
        mer_et_plage()
        parasol(33.0, 62.6, 0.62, "#F2387E", "#FFFFFF")
        parasol(63.4, 62.0, 0.56, "#1E8EE2", "#FFE23E")
        ipe()
        but()
        toucan(85.4, 50.4, 0.96)
        paresseux(89.6, 60.6, 0.84)
        griffes(97.6, 49.9, 1)
        capybara(8.8, 90.4, 0.84)
        joueuse(6.8, 14.4, 0.84)
        ballon(59.6, 34.0, 4.3, 47.6, 42.2)
        assombrir_bords("#0E3E6E", 60)
        frise()
        drapeau()
    finally:
        painter.restore()
