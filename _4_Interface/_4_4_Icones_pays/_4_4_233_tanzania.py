################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.233 – Tanzanie                                                           #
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


def draw_tanzania_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    Aube sur la savane, sous les neiges du Kilimandjaro : la grande migration
    défile parmi les acacias, une montgolfière flotte au-dessus du Serengeti et
    des guerriers massaïs sautent l'adumu. Une girafe masaï, animal emblème du
    pays, broute au premier plan devant un rollier à longs brins ; une frise
    d'animaux s'inspire de la peinture tingatinga.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (24.0, 34.0)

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

    def oeil(x, y, r, iris, cerne="#14101A"):
        ovale(x, y, r * 1.25, r * 1.2, cerne)
        ovale(x, y, r, r, iris)
        ovale(x, y, r * 0.55, r * 0.58, "#0B0810")
        ovale(x - r * 0.35, y - r * 0.38, r * 0.27, r * 0.27, "#FFFFFF")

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

    # 1.2 -- Ciel et Kilimandjaro ----------------------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 60),
            degrade(0, 0, 0, 56, "#1E4E9E", "#5E8ED2", "#E2C0C4", "#FFC07E", "#FF9A4E"),
        )
        halo(*SOLEIL, 54, 40, "#FFEFB4", 240)
        rayons(*SOLEIL, 30, 116, "#FFF9E0", 34)
        ovale(*SOLEIL, 6.2, 6.2, "#FFFFEA")
        alea = random.Random(5895)
        for x, y, l, h in ((37, 9, 9, 2.4), (86, 10, 11, 3.0)):
            nuage(x, y, l, h, "#FFF6EA", "#FFCDA4", "#B49CC4", alea, 28)

    def kilimandjaro():
        alea = random.Random(19341)
        mawenzi = trace(
            (74, 52),
            (82, 45, 86, 38),
            (87.6, 34.6),
            (89.4, 36.6),
            (90.6, 33.8),
            (92.4, 37.4),
            (96, 44, 106, 50),
            (106, 60),
            (74, 60),
        )
        remplir(mawenzi, degrade(76, 0, 104, 0, "#A886A8", "#6E6AA8"))
        kibo = trace(
            (10, 54),
            (28, 48, 41, 33),
            (45, 27, 48, 24.4),
            (52, 23.0, 57, 23.6),
            (62, 22.6, 66, 24.6),
            (69, 27, 74, 34),
            (84, 46, 104, 53),
            (104, 60),
            (10, 60),
        )
        remplir(kibo, degrade(20, 0, 96, 0, "#D9A8A8", "#9A84B4", "#5E68AE"))
        with decoupe(kibo):
            for _ in range(60 if detail else 30):
                t = alea.uniform(-1, 1)
                y = alea.uniform(29, 48)
                x = 57 + t * (y - 14) * 1.15
                k, l, h = (x - 57) / 30, alea.uniform(0.8, 2.2), alea.uniform(4, 11)
                remplir(
                    trace(
                        (x, y),
                        (x + k * h * 0.7 - l * 0.4, y + h * 0.6),
                        (x + k * h * 1.3 - l, y + h),
                        (x + k * h * 1.4 + l * 0.5, y + h * 0.94),
                        (x + k * h * 0.8 + l * 0.5, y + h * 0.5),
                    ),
                    rgba(alea.choice(("#4E4E94", "#F2C4B4", "#7E6AA4")), 80),
                )
            bas = [(38, 36)]
            for i, dy in enumerate(
                (
                    0.0,
                    3.6,
                    -0.6,
                    2.6,
                    5.6,
                    1.0,
                    4.0,
                    0.2,
                    6.4,
                    2.0,
                    4.6,
                    0.4,
                    5.0,
                    1.2,
                    3.0,
                    6.0,
                    0.8,
                    3.4,
                )
            ):
                t = i / 17
                bas.append((42 + 31 * t, 30.6 - 2.0 * math.sin(math.pi * t) + dy))
            neige = trace((40, 18), (76, 18), (76, 34), *reversed(bas))
            remplir(
                neige, degrade(42, 0, 74, 0, "#FFF6EE", "#FFFFFF", "#D2DAF7", "#9CB0E4")
            )
            with decoupe(neige):
                for _ in range(26 if detail else 14):
                    x, y = alea.uniform(43, 73), alea.uniform(24, 32)
                    k = (x - 57) / 12
                    remplir(
                        trace(
                            (x, y),
                            (x + k * 2 - 0.5, y + 3),
                            (x + k * 3.4, y + 5.4),
                            (x + k * 2.2 + 0.7, y + 2.8),
                        ),
                        rgba("#9CB0E4" if x > 54 else "#FFD9C4", 120),
                    )
        for x, y, l, h in ((50, 45, 17, 2.2), (76, 43.4, 13, 2.0), (28, 48, 12, 1.8)):
            nuage(
                x, y, l, h, "#FFFFFF", "#FFDCC0", "#C4B4DA", random.Random(int(x)), 32
            )
        brume(48, 12, "#FFCF9E", 180)

    def montgolfiere(x, y, r):
        ballon = trace(
            (x, y - r),
            (x + r * 1.24, y - r, x + r * 1.1, y + r * 0.24),
            (x + r * 0.7, y + r * 0.9, x + r * 0.26, y + r * 1.3),
            (x - r * 0.26, y + r * 1.3),
            (x - r * 0.7, y + r * 0.9, x - r * 1.1, y + r * 0.24),
            (x - r * 1.24, y - r, x, y - r),
        )
        remplir(ballon, "#1EB53A")
        with decoupe(ballon):
            remplir(rect(x - 2 * r, y - r * 0.44, 4 * r, r * 0.8), "#FCD116")
            remplir(rect(x - 2 * r, y - r * 0.3, 4 * r, r * 0.52), "#1A1A1E")
            remplir(rect(x - 2 * r, y + r * 0.36, 4 * r, r), "#00A3DD")
            remplir(
                ballon,
                degrade(
                    x - r,
                    0,
                    x + r,
                    0,
                    rgba("#FFFFFF", 110),
                    rgba("#FFFFFF", 0),
                    rgba("#3A1E5E", 110),
                ),
            )
        remplir(rect(x - r * 0.2, y + r * 1.56, r * 0.4, r * 0.3), "#6E4430")
        for s in (-1, 1):
            ligne(
                x + s * r * 0.24,
                y + r * 1.3,
                x + s * r * 0.18,
                y + r * 1.58,
                "#6E4430",
                0.1,
            )

    # 1.3 -- Savane ------------------------------------------------------------

    def acacia(x, y, e, alea):
        halo(x + 1.0 * e, y + 0.2, 6 * e, 0.8 * e, "#5E3A3A", 140)
        branche(
            [(x, y), (x + 0.5 * e, y - 3.6 * e), (x - 0.3 * e, y - 7.0 * e)],
            (1.1 * e, 0.8 * e, 0.5 * e),
            "#3A2434",
            "#7E5244",
            "#D9A070",
        )
        for d in (-4.4, -2.2, 2.6, 4.8):
            courbe(
                x + 0.2 * e,
                y - 4.2 * e,
                x + d * 0.44 * e,
                y - 6.4 * e,
                x + d * e,
                y - 8.0 * e,
                "#54363A",
                0.34 * e,
            )
        for dx, dy, r in (
            (-4.6, -8.2, 2.7),
            (-1.8, -9.0, 3.2),
            (1.8, -9.3, 3.3),
            (5.0, -8.3, 2.8),
            (0, -8.0, 3.0),
        ):
            feuillu(
                x + dx * e,
                y + dy * e,
                r * 1.3 * e,
                r * 0.44 * e,
                "#3E5E3E",
                "#7E9A46",
                "#EBD884",
                alea,
                0.6,
            )

    def savane():
        alea = random.Random(61)
        for y, c1, c2, g in (
            (52, "#E2A85E", "#D28E48", 1),
            (56.4, "#F2C46E", "#D9984A", 2),
            (64, "#E9B65E", "#B97A3E", 3),
        ):
            a = random.Random(g)
            pts = lisser([(-4 + i * 9, y + a.uniform(-1.0, 0.8)) for i in range(13)], 7)
            remplir(
                trace(*pts, (106, 102), (-4, 102)),
                degrade(0, y - 1, 0, y + (12 if g < 3 else 34), c1, c2),
            )
            herbes(
                150,
                (-1, y + 0.6, 101, y + 7),
                1.0 + 0.3 * g,
                ("#FFE69A", "#C98A3E", "#A9A84E"),
                alea,
            )
        for x, y, e in (
            (6, 56.6, 0.62),
            (38, 55.4, 0.5),
            (64, 57.4, 0.66),
            (52.6, 54, 0.36),
            (95, 58, 0.8),
        ):
            acacia(x, y, e, alea)

    def gnou(x, y, e, sens):
        noir = "#3A2E3E"
        with repere(x, y, e, 0, sens):
            for dx, d in ((-1.9, -0.5), (-1.4, 0.4), (1.3, -0.5), (1.9, 0.5)):
                ligne(dx, -1.7, dx + d, 0, noir, 0.3)
            remplir(
                trace(
                    (-2.4, -2.0),
                    (-2.4, -3.2, -0.8, -3.3),
                    (0.8, -4.2, 1.9, -3.8),
                    (2.6, -3.0, 2.2, -1.7),
                    (0, -1.3, -2.4, -2.0),
                ),
                "#5E4E5A",
            )
            remplir(
                trace((1.7, -3.7), (2.8, -3.5), (3.7, -1.8), (3.1, -1.5), (2.0, -2.2)),
                noir,
            )
            courbe(2.6, -3.4, 3.4, -4.4, 2.6, -4.7, "#1E1624", 0.18)
            courbe(1.6, -3.6, 1.7, -2.6, 2.3, -1.6, "#1E1624", 0.3)
            courbe(-2.4, -2.9, -3.1, -2.0, -2.8, -0.9, "#1E1624", 0.22)

    def migration():
        for i in range(27):
            t = i / 26
            x = 34 + 66 * t + 0.8 * math.sin(i * 2.7)
            y = 60.4 - 2.4 * math.sin(math.pi * t * 1.2) + 0.7 * math.sin(i * 1.9)
            gnou(x, y, 0.6 + 0.12 * math.sin(i * 3.1), 1)
            halo(x - 1.6, y + 0.1, 2.0, 0.7, "#FFE4B0", 130)
        for x, y, e in ((47, 64.4, 0.96), (55, 65.2, 1.04)):  # zèbres
            with repere(x, y, e):
                for dx in (-1.8, -1.3, 1.3, 1.9):
                    ligne(dx, -1.7, dx, 0, "#FFFFFF", 0.34)
                corps = trace(
                    (-2.4, -1.9),
                    (-2.6, -3.5, -0.8, -3.5),
                    (1.0, -3.3, 1.8, -3.7),
                    (2.8, -5.2, 3.2, -5.4),
                    (4.3, -4.3),
                    (3.8, -4.0),
                    (3.0, -4.0, 2.5, -2.0),
                    (0, -1.3, -2.4, -1.9),
                )
                remplir(corps, "#FFFFFF")
                with decoupe(corps):
                    for k in range(15):
                        ligne(
                            -2.6 + k * 0.48, -5.6, -2.9 + k * 0.48, -1, "#1E1A24", 0.19
                        )
                courbe(-2.4, -3.0, -3.2, -2.0, -2.8, -0.9, "#1E1A24", 0.2)

    # 1.4 -- Guerriers massaïs -------------------------------------------------

    def massai(x, sol, saut, e, c, lance=True):
        """Saut de l'adumu, corps droit comme une lance."""
        peau = "#4A2A26"
        with repere(x, sol, e):
            halo(0, 0.2, 3.4 - 0.2 * saut, 0.6, "#4A2A2E", 190)
            painter.translate(0, -saut)
            for d in (-0.62, 0.62):
                remplir(
                    ruban(
                        lisser([(d, -6.6), (d * 1.1, -3.4), (d * 0.9, -0.2)], 5),
                        (0.95, 0.72, 0.42),
                    ),
                    peau,
                )
                ovale(
                    d * 0.9 + 0.1,
                    0.1 + 0.2 * (saut > 0),
                    0.4,
                    0.55 if saut else 0.26,
                    "#2E1A1A",
                )
                ligne(d * 1.4 - 0.2, -1.4, d * 0.6 + 0.2, -1.4, "#FFFFFF", 0.28)
            for s in (-1, 1):
                remplir(
                    ruban(
                        lisser([(s * 1.4, -12.4), (s * 2.1, -9.6), (s * 1.9, -6.8)], 5),
                        (0.85, 0.66, 0.42),
                    ),
                    peau,
                )
                ligne(s * 2.3, -9.8, s * 1.7, -9.7, "#FFD23E", 0.3)
            shuka = trace(
                (-1.5, -13.0),
                (0, -13.6, 1.5, -13.0),
                (2.2, -9, 2.0, -4.6),
                (0, -3.8, -2.0, -4.6),
                (-2.2, -9, -1.5, -13.0),
            )
            remplir(shuka, c)
            with decoupe(shuka):
                for k in range(6):
                    ligne(
                        -2.2 + k * 0.85,
                        -14,
                        -2.4 + k * 0.92,
                        -4,
                        rgba("#14122E", 170),
                        0.2,
                    )
                    ligne(
                        -2.6,
                        -12.4 + k * 1.6,
                        2.6,
                        -12.0 + k * 1.6,
                        rgba("#14122E", 130),
                        0.18,
                    )
            for r, cc in (
                (1.55, "#FFFFFF"),
                (1.25, "#2F6AD2"),
                (0.95, "#FFC83E"),
                (0.7, "#E2263A"),
            ):
                ovale(0, -13.0, r, r * 0.42, cc)
            remplir(rect(-0.4, -14.2, 0.8, 1.2), peau)
            ovale(0, -15.2, 0.95, 1.15, peau)
            remplir(
                trace(
                    (-0.95, -15.4),
                    (-0.9, -16.6, 0, -16.6),
                    (0.9, -16.6, 0.95, -15.4),
                    (0, -16.0, -0.95, -15.4),
                ),
                "#A83A2A",
            )
            ligne(-0.9, -15.6, 0.9, -15.6, "#FFFFFF", 0.17)
            for s in (-1, 1):
                ovale(s * 1.0, -14.8, 0.17, 0.46, "#FFC83E")
            if lance:
                ligne(2.2, -0.4 + saut * 0.4, 2.0, -17.4, "#6E4434", 0.24)
                remplir(trace((1.7, -17.2), (2.0, -20.6), (2.3, -17.2)), "#E2E8F0")

    # 1.5 -- Girafe masaï ------------------------------------------------------

    def girafe(x, y, e, sens):
        creme, miel, brun = "#FFE8BC", "#EDBD78", "#8E4A2A"
        alea = random.Random(33)
        cou = trace(
            (-16.4, -66),
            (-15.4, -56, -13.6, -46),
            (-12.6, -39, -11.6, -33),
            (-11.0, -28, -8.0, -25),
            (2, -26),
            (5.6, -35),
            (-1.6, -39, -4.8, -47),
            (-8.8, -57, -11.4, -68),
        )
        corps = trace(
            (-11.4, -33),
            (-11.0, -25, -5.4, -22.8),
            (1.0, -20.8, 6.6, -22.6),
            (12.6, -24, 12.6, -29),
            (12.0, -34, 5.6, -35.4),
            (-1, -39, -5, -40),
        )
        avant = trace(
            (-11.3, -31),
            (-10.4, -22, -9.9, -16.4),
            (-10.6, -14.6, -9.9, -12.6),
            (-9.8, -6, -9.7, -1),
            (-7.5, -1),
            (-7.2, -7, -7.0, -12.6),
            (-6.3, -14.6, -6.7, -16.4),
            (-5.2, -20, -2.4, -26),
            (-5, -34),
        )
        arriere = trace(
            (2.6, -28),
            (6.0, -21, 8.0, -17),
            (8.2, -14.6, 9.4, -12.4),
            (8.8, -6, 8.5, -1),
            (10.6, -1),
            (11.2, -7, 11.9, -12.6),
            (12.6, -14.6, 11.6, -17),
            (12.8, -22, 12.6, -30),
            (8, -34),
        )

        def tacher(contour, points):
            """Taches lobées comme des feuilles de vigne."""
            with decoupe(contour):
                for px, py, r in points:
                    n, a0 = 6, alea.uniform(0, 1)
                    bords = [
                        (a0 + k * math.tau / n, r * alea.uniform(0.62, 0.8))
                        for k in range(n)
                    ]
                    creux = [
                        (px + q * math.cos(a), py + q * math.sin(a)) for a, q in bords
                    ]
                    lobes = []
                    for k in range(n):
                        a, q = a0 + (k + 0.5) * math.tau / n, r * alea.uniform(
                            1.3, 1.62
                        )
                        lobes.append(
                            (
                                px + q * math.cos(a),
                                py + q * math.sin(a),
                                *creux[(k + 1) % n],
                            )
                        )
                    remplir(
                        trace(creux[0], *lobes),
                        alea.choice((brun, "#7E3E26", "#9A5630")),
                    )

        with repere(x, y, e, 0, sens):
            halo(0, 0.6, 14, 1.8, "#4A2A2E", 200)
            # Pattes du fond
            for contour, px in (
                (
                    trace(
                        (-6.6, -27),
                        (-5.6, -20, -5.2, -14),
                        (-5.4, -6, -5.5, -1),
                        (-3.8, -1),
                        (-3.4, -8, -3.2, -14),
                        (-2.6, -20, -0.6, -26),
                    ),
                    -4.6,
                ),
                (
                    trace(
                        (3.6, -26),
                        (5.2, -20, 5.4, -14),
                        (5.0, -6, 4.8, -1),
                        (6.5, -1),
                        (7.2, -8, 7.6, -14),
                        (8.4, -20, 9.6, -26),
                    ),
                    5.7,
                ),
            ):
                remplir(contour, degrade(0, -26, 0, 0, "#A8683E", "#D9A268"))
                tacher(
                    contour,
                    [
                        (px + 1.0 * (-1) ** k + 0.5, -22 + 2.7 * k, 1.2 - 0.07 * k)
                        for k in range(6)
                    ],
                )
                remplir(
                    trace(
                        (px - 0.9, -1.2),
                        (px + 0.9, -1.2),
                        (px + 1.1, 0.4),
                        (px - 1.2, 0.4),
                    ),
                    "#3A2428",
                )
            trait(trace((12.0, -31), (14.6, -26, 13.4, -18.4), ferme=False), miel, 0.7)
            for k in range(6):
                courbe(
                    13.4,
                    -19,
                    13.0 + 0.3 * k,
                    -15.4,
                    12.2 + 0.5 * k,
                    -12.4,
                    "#2E1A20",
                    0.42,
                )
            # Une seule silhouette, éclairée d'un bloc
            silhouette = QPainterPath()
            silhouette.setFillRule(Qt.FillRule.WindingFill)
            for contour in (cou, corps, avant, arriere):
                silhouette.addPath(contour)
            remplir(
                silhouette,
                degrade(-15, -46, 12, -30, "#FFF6DC", creme, miel, "#D9A05E"),
            )
            with decoupe(silhouette):
                halo(1.4, -22.4, 7, 2.2, "#B9784A", 130)
                halo(-3.2, -28, 2.0, 7, "#B9784A", 80)
            taches = []
            for j in range(13):  # le long du cou
                t = j / 12
                y_ = -64.4 + 31 * t
                g, d = -16.0 + 4.4 * t, -11.4 + 13.6 * t**1.9
                r = 1.1 + 0.42 * t
                n = max(2, round((d - g) / (2.15 * r)))
                for k in range(n):
                    taches.append(
                        (
                            g + (d - g) * (k + 0.5 + 0.2 * (-1) ** j) / n,
                            y_ + 0.7 * (-1) ** k,
                            r,
                        )
                    )
            for j in range(5):
                for i in range(6):
                    taches.append(
                        (
                            -8.2 + i * 3.9 + 1.95 * (j % 2),
                            -34.6 + j * 3.2 + 0.2 * i,
                            1.72,
                        )
                    )
            for px, n in (
                (-8.6, 5),
                (10.2, 5),
            ):  # de plus en plus petites vers les sabots
                for k in range(n):
                    taches.append(
                        (px + 0.75 * (-1) ** k, -18.6 + 2.9 * k, 1.15 - 0.1 * k)
                    )
            tacher(silhouette, taches)
            # Crinière rousse
            for k in range(46 if detail else 24):
                t = k / (45 if detail else 23)
                px = (1 - t) ** 2 * -11.4 + 2 * t * (1 - t) * -8.4 + t * t * -4.2
                py = -68 + 21.6 * t
                ligne(
                    px - 0.3,
                    py + 0.5,
                    px + 1.25,
                    py - 0.7,
                    ("#8E4A2A", "#C8743E", "#5E2E22")[k % 3],
                    0.44,
                )
            for px in (-8.6, 9.6):
                remplir(
                    trace(
                        (px - 1.2, -1.5),
                        (px + 1.1, -1.5),
                        (px + 1.4, 0.6),
                        (px - 1.6, 0.6),
                    ),
                    "#3A2428",
                )
                ligne(px, -0.9, px - 0.1, 0.6, "#8E6A5E", 0.17)
            # Tête : ossicônes, oreilles, longs cils
            for px, c in ((-13.4, "#C98E54"), (-15.2, creme)):
                ligne(px, -69.6, px + 0.5, -74, c, 0.95)
                ovale(px + 0.55, -74.3, 0.8, 0.75, "#3A2428")
            plume(-12.2, -69.4, -26, 5.0, 1.9, creme, "#C98E54")
            plume(-15.6, -69.8, -158, 2.7, 1.3, miel)
            tete = trace(
                (-11.2, -67.6),
                (-11.6, -71.4, -14.8, -71.2),
                (-18.4, -70.8, -20.6, -66.6),
                (-22.6, -64.4, -23.0, -62.8),
                (-23.0, -60.6, -20.8, -60.8),
                (-17.4, -61.6, -14.8, -63.4),
                (-11.8, -64, -11.2, -67.6),
            )
            remplir(tete, degrade(-20, -70, -13, -61, "#FFF6DA", creme, miel))
            with decoupe(tete):
                halo(-22, -62, 2.8, 2.0, "#B98A72", 190)
                for px, py in (
                    (-13.6, -66),
                    (-15.6, -64.6),
                    (-17.6, -64),
                    (-13.4, -68.8),
                ):
                    ovale(px, py, 0.8, 0.6, "#A8623A")
            ovale(-16.6, -68.0, 0.98, 0.9, "#1E1014")
            ovale(-16.9, -68.3, 0.3, 0.3, "#FFFFFF")
            for k in range(5):
                ligne(-17.4 + k * 0.36, -68.7, -18.1 + k * 0.36, -69.5, "#1E1014", 0.17)
            ovale(-21.9, -63.4, 0.34, 0.24, "#3A2428")
            courbe(-22.8, -61.8, -21.0, -62.2, -19.4, -62.9, "#5E3A34", 0.22)

    # 1.6 -- Rollier à longs brins ---------------------------------------------

    def rollier(x, y, e, sens):
        lilas, turq, bleu, roux = "#C98ED9", "#2FD0E2", "#1E4EC8", "#B9744A"
        with repere(x, y, e, 0, sens):
            for d in (0, 1.0):
                courbe(
                    6.4 + d, 2.4, 12 + d, 8.0, 17 + d, 15.4 - d * 1.4, "#1E3A9E", 0.32
                )
            for i in range(5):
                plume(
                    4.6,
                    0.4 + 0.3 * i,
                    40 + 3 * i,
                    11.6 - 0.7 * i,
                    1.4,
                    (turq, "#1C8ED9")[i % 2],
                    rgba("#D9FFFF", 130),
                )
            corps = trace(
                (-6.2, -9.4),
                (-7.6, -4.4, -4.4, -0.2),
                (-0.6, 2.6, 4.4, 1.6),
                (6.4, 0.6, 6.4, -1.0),
                (4.0, -7.4, -1.0, -12.0),
                (-4.6, -13, -6.2, -9.4),
            )
            remplir(corps, degrade(-4, -12, 3, 2, "#E2B4EE", lilas, "#5EC4E2", turq))
            with decoupe(corps):
                pelage(
                    [(-6, -9), (-5, -5), (-2, -1)],
                    3.0,
                    1.0,
                    0.3,
                    1,
                    ("#FFFFFF", "#A86EC4", "#F2D2FA"),
                    0.13,
                    3,
                    130,
                )
            aile = trace(
                (-1.6, -11.0),
                (4.4, -9.0, 8.0, -3.4),
                (10.6, 0.6, 11.4, 3.4),
                (6.4, 2.0, 1.6, -1.8),
                (-2.4, -5.4, -1.6, -11.0),
            )
            remplir(aile, degrade(-1, -11, 11, 3, roux, "#8E5440", bleu, "#14245E"))
            with decoupe(aile):
                for i in range(6):
                    plume(
                        -0.6 + i * 0.7,
                        -9.6 + i * 0.6,
                        44,
                        5.4,
                        1.3,
                        (roux, "#D9986E")[i % 2],
                        rgba("#FFE0BC", 120),
                    )
                for i in range(7):
                    plume(
                        -0.4 + 0.5 * i,
                        -5.0 + 0.5 * i,
                        38 + i,
                        11.0 - 0.8 * i,
                        1.35,
                        (turq, bleu, "#2F7AE2")[i % 3],
                        rgba("#FFFFFF", 90),
                    )
            tete = trace(
                (-8.0, -13.4),
                (-8.4, -17.4, -4.6, -18.0),
                (-0.8, -18.0, -0.2, -14.2),
                (0.2, -11.6, -1.8, -10.0),
                (-5.0, -8.2, -7.0, -10.4),
                (-7.8, -11.8, -8.0, -13.4),
            )
            remplir(
                tete, degrade(0, -18, 0, -9, "#7ED2A4", "#C9E2B4", "#F2E4EE", lilas)
            )
            remplir(
                trace(
                    (-8.0, -14.6),
                    (-5.4, -15.4, -0.8, -13.4),
                    (-3.4, -13.0, -7.8, -13.4),
                ),
                "#3A2A34",
            )
            courbe(-7.9, -15.4, -5.0, -16.6, -1.2, -14.8, "#FFFFFF", 0.5)
            remplir(
                trace(
                    (-7.8, -15.0),
                    (-11.0, -14.8, -13.0, -12.6),
                    (-10.4, -12.6, -7.7, -12.8),
                ),
                degrade(-13, 0, -8, 0, "#1E1A24", "#5E5664"),
            )
            oeil(-5.0, -14.2, 0.55, "#8E5A34")
            for px in (-1.6, 0.8):
                ligne(px, 1.4, px - 0.3, 3.0, "#C98A4A", 0.42)
                for k in (-0.8, 0, 0.8):
                    courbe(px - 0.3, 2.8, px + k, 2.8, px + k, 3.8, "#C98A4A", 0.32)

    def premier_plan():
        alea = random.Random(5)
        herbes(
            300,
            (-1, 84, 101, 95),
            3.4,
            ("#FFE28E", "#D29A48", "#A8983E", "#F2C464"),
            alea,
        )
        branche(
            [(-3, 76), (8, 78.4), (18, 77.4), (30, 80.4), (38, 78.6)],
            (2.0, 1.7, 1.4, 0.9, 0.3),
            "#3A2230",
            "#7E4E3E",
            "#DCA470",
        )
        branche(
            [(18, 77.4), (22, 73), (28, 71)],
            (0.9, 0.6, 0.2),
            "#3A2230",
            "#7E4E3E",
            "#DCA470",
        )
        for x, y, a in (
            (6, 77.6, -70),
            (12, 77.8, 60),
            (24, 79, 70),
            (30, 79.8, -50),
            (35, 79.4, 50),
            (27, 71.4, -100),
            (24, 72.4, 30),
        ):
            ligne(
                x,
                y,
                x + 2.6 * math.cos(math.radians(a)),
                y + 2.6 * math.sin(math.radians(a)),
                "#F7E9D0",
                0.22,
            )
            for k in range(5):
                t = 0.3 + 0.17 * k
                for s in (-1, 1):
                    plume(
                        x + 3.4 * t * math.cos(math.radians(a + 30)),
                        y + 3.4 * t * math.sin(math.radians(a + 30)),
                        a + 30 + s * 62,
                        1.1,
                        0.5,
                        "#6E9A44",
                    )

    def tingatinga():
        """Frise d'animaux stylisés, aplats vifs et points."""
        remplir(rect(-1, 93.6, 102, 8), "#FFC02E")
        for y in (93.6, 99.6):
            remplir(rect(-1, y, 102, 0.6), "#1A1420")
            for i in range(52):
                ovale(
                    i * 2,
                    y + (1.1 if y < 96 else -0.55),
                    0.3,
                    0.3,
                    ("#E2263A", "#FFFFFF", "#1E8E4E")[i % 3],
                )
        for i in range(8):
            x = 6.4 + i * 12.6
            c = ("#1E5EC8", "#E2263A", "#1E8E4E", "#8E2AA0")[i % 4]
            noir = "#1A1420"
            if i % 4 == 0:  # éléphant
                remplir(
                    trace(
                        (x - 3.6, 98.8),
                        (x - 4.2, 95.4, x - 0.6, 95.2),
                        (x + 2.6, 94.6, x + 3.4, 96.4),
                        (x + 4.4, 97.4, x + 4.0, 98.9),
                        (x + 3.4, 98.9),
                        (x + 3.3, 97.6, x + 2.4, 97.4),
                        (x + 2.2, 98.9),
                        (x + 1.0, 98.9),
                        (x + 0.6, 97.8),
                        (x - 1.6, 97.8),
                        (x - 1.9, 98.9),
                    ),
                    c,
                )
                ovale(x + 1.2, 96.3, 0.95, 1.0, mix(c, "#FFFFFF", 0.45))
                ovale(x + 2.6, 96.0, 0.17, 0.17, "#FFFFFF")
            elif i % 4 == 1:  # pintade
                remplir(
                    trace(
                        (x - 3.4, 98.0),
                        (x - 2.6, 94.8, x + 0.6, 95.8),
                        (x + 1.8, 96.2, x + 2.2, 94.9),
                        (x + 3.0, 94.6, x + 3.1, 95.3),
                        (x + 3.2, 98.6, x - 0.6, 98.6),
                        (x - 2.4, 98.6, x - 3.4, 98.0),
                    ),
                    noir,
                )
                remplir(trace((x + 3.0, 95.0), (x + 4.0, 95.3), (x + 3.0, 95.5)), c)
                for d in (-0.6, 0.6):
                    ligne(x + d, 98.4, x + d, 99.2, c, 0.24)
            elif i % 4 == 2:  # poisson
                remplir(
                    trace(
                        (x - 2.6, 97), (x, 94.3, x + 2.8, 97), (x, 99.6, x - 2.6, 97)
                    ),
                    c,
                )
                remplir(
                    trace(
                        (x - 2.3, 97), (x - 4.2, 95.4), (x - 3.7, 97), (x - 4.2, 98.6)
                    ),
                    c,
                )
                ovale(x + 1.7, 96.6, 0.3, 0.3, "#FFFFFF")
            else:  # léopard
                remplir(
                    trace(
                        (x - 3.4, 98.9),
                        (x - 3.8, 95.8, x - 1.0, 96.0),
                        (x + 1.8, 96.0),
                        (x + 2.2, 94.7, x + 3.4, 95.0),
                        (x + 4.4, 95.8, x + 3.2, 96.8),
                        (x + 2.6, 98.9),
                        (x + 1.7, 98.9),
                        (x + 1.2, 97.6),
                        (x - 1.6, 97.6),
                        (x - 2.4, 98.9),
                    ),
                    c,
                )
                courbe(x - 3.3, 96.2, x - 4.6, 95.2, x - 4.4, 94.7, c, 0.42)
                ovale(x + 3.2, 95.5, 0.17, 0.17, "#FFFFFF")
            for k in range(6):
                ovale(x - 2.0 + k * 0.72, 96.7 + 0.42 * (-1) ** k, 0.2, 0.2, "#FFFFFF")
            for a in (-110, -70):
                plume(x + 6.3, 98.9, a, 3.8, 1.0, "#1E8E4E", "#D9F29A")
            corolle(x + 6.3, 95.6, 0.95, 6, 0, "#E2263A", "#FFFFFF", 0.5)

    # 1.7 -- Drapeau -----------------------------------------------------------

    def drapeau():
        l, h = 19.5, 13.0
        with cadre_drapeau(l, h):
            remplir(trace((0, 0), (l, 0), (0, h)), "#1EB53A")
            remplir(trace((l, 0), (l, h), (0, h)), "#00A3DD")
            for e, c in ((19 / 48 * h, "#FCD116"), (13 / 48 * h, "#000000")):
                d = e / 2 / math.hypot(l, h)
                remplir(
                    trace(
                        (-l - h * d, 2 * h - l * d),
                        (2 * l - h * d, -h - l * d),
                        (2 * l + h * d, -h + l * d),
                        (-l + h * d, 2 * h + l * d),
                    ),
                    c,
                )

    # 1.8 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        kilimandjaro()
        montgolfiere(41, 19, 3.0)
        volee(((31, 23.4, 0.7), (34.4, 22, 0.55), (28, 22.2, 0.5)), "#5E3E6E")
        savane()
        migration()
        massai(42.6, 84.6, 0, 1.0, "#E2263A")
        massai(47.6, 86.4, 6.4, 1.08, "#C81E5E", False)
        massai(53.0, 85.4, 0, 1.04, "#E2443A")
        massai(58, 87.4, 3.4, 1.08, "#8E1E8E", False)
        girafe(83, 92.0, 1.02, 1)
        premier_plan()
        rollier(17, 73.8, 0.98, 1)
        tingatinga()
        assombrir_bords("#2E1240", 95)
        drapeau()
    finally:
        painter.restore()
