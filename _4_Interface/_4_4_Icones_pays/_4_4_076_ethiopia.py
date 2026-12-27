################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.076 – Éthiopie                                                           #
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


def draw_ethiopia_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    Dans la lumière du matin, l'église Saint-Georges de Lalibela, taillée d'un
    bloc en forme de croix au fond de sa fosse, reçoit une procession de prêtres
    aux ombrelles brodées. Les monts du Simien et les chutes du Nil Bleu ferment
    l'horizon ; un gélada mâle, poitrail écarlate, est assis parmi les
    marguerites du Meskel.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (72.0, 20.0)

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

    # 1.2 -- Ciel et Simien ----------------------------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 56),
            degrade(0, 0, 0, 50, "#1454A8", "#4A9ADC", "#B4DCE6", "#FFEFC0", "#FFD092"),
        )
        halo(*SOLEIL, 52, 36, "#FFF8D2", 235)
        rayons(*SOLEIL, 28, 112, "#FFFFFF", 32)
        ovale(*SOLEIL, 4.8, 4.8, "#FFFFF0")
        alea = random.Random(1187)
        for x, y, l, h in ((39, 9, 10, 2.8), (90, 9, 10, 2.8), (52, 23, 7, 1.8)):
            nuage(x, y, l, h, "#FFFFFF", "#FFF0D2", "#A4BCDC", alea, 28)

    def simien():
        """Escarpements : tables et aiguilles de basalte étagées."""
        alea = random.Random(4550)
        for y, c1, c2, amp in (
            (33, "#A9B4D4", "#E2D2D2", 5),
            (38, "#8EA08E", "#D9CDA4", 6),
            (43.4, "#8E9A5E", "#C99E6A", 5),
        ):
            x, pts = -4.0, []
            while x < 106:  # plateaux coupés de falaises
                l, h = alea.uniform(6, 13), alea.uniform(-amp, amp * 0.4)
                pts += [
                    (x, y + h + 1.2),
                    (x + 0.8, y + h),
                    (x + l * 0.6, y + h + alea.uniform(-0.6, 0.6)),
                    (x + l * 0.7, y + h + 2.4),
                ]
                x += l
            massif = trace(*pts, (106, 62), (-4, 62))
            remplir(massif, degrade(0, y - amp, 0, y + 12, c1, c2))
            with decoupe(massif):
                for _ in range(56 if detail else 28):
                    px, py = pts[alea.randrange(len(pts))]
                    px += alea.uniform(-3, 3)
                    h = alea.uniform(3, 10)
                    remplir(
                        trace(
                            (px, py + 0.6),
                            (px + 1.1, py + 1.2),
                            (px + 1.7, py + h),
                            (px - 0.7, py + h * 0.9),
                        ),
                        rgba(
                            alea.choice(
                                (mix(c1, "#2E2A5A", 0.42), mix(c2, "#FFFFFF", 0.35))
                            ),
                            95,
                        ),
                    )
            brume(y + 3, 7, "#FFEBCB", 110)

    def chutes():
        """Tis Isat, les chutes du Nil Bleu."""
        alea = random.Random(6)
        falaise = trace((-2, 43), (10, 42, 21, 43.4), (23, 56), (-2, 57))
        remplir(falaise, degrade(0, 43, 0, 57, "#7E6A54", "#4A4450"))
        with decoupe(falaise):
            for x, l in ((2, 2.0), (6.6, 2.7), (11.6, 1.9), (16, 1.4), (19.6, 0.8)):
                remplir(
                    trace(
                        (x - l * 0.7, 42), (x + l * 0.7, 42), (x + l, 58), (x - l, 58)
                    ),
                    degrade(x - l, 0, x + l, 0, "#A9D2E4", "#FFFFFF", "#D2ECF4"),
                )
                for k in range(5):
                    ligne(
                        x - l * 0.5 + k * l * 0.24,
                        42,
                        x - l * 0.7 + k * l * 0.34,
                        57,
                        rgba("#6EB0CE", 130),
                        0.15,
                    )
        for x in range(-1, 24, 3):
            feuillu(
                x,
                42.6 + alea.uniform(-0.4, 0.4),
                1.8,
                1.0,
                "#2E6A44",
                "#5E9E4E",
                "#C2DA74",
                alea,
                0.6,
            )
        for k in range(15):
            halo(k * 1.6 - 1, 56 + 0.6 * math.sin(k * 2.1), 2.4, 1.5, "#FFFFFF", 180)

    def plateau():
        alea = random.Random(30)
        pts = lisser(
            [
                (-3, 55),
                (16, 52.6),
                (34, 47),
                (52, 44.6),
                (74, 46),
                (90, 48.6),
                (103, 47),
            ],
            8,
        )
        remplir(
            trace(*pts, (103, 102), (-3, 102)),
            degrade(0, 45, 0, 101, "#C9A05E", "#C27E52", "#A85A44", "#7E3E3E"),
        )
        for _ in range(nombre(190)):
            x, y = alea.uniform(-1, 101), alea.uniform(50, 100)
            ovale(
                x,
                y,
                alea.uniform(0.8, 3.0),
                alea.uniform(0.24, 0.8),
                rgba(alea.choice(("#E2B07A", "#8E4A3E", "#D9945E", "#A9A85A")), 110),
            )
        # Acacias parasols et toukouls
        for x, y, e in (
            (84, 50.4, 0.86),
            (92.6, 53, 1.1),
            (29, 51.6, 0.8),
            (99, 50.6, 0.8),
        ):
            halo(x, y, 4 * e, 0.6, "#5E2E34", 140)
            branche(
                [(x, y), (x + 0.3 * e, y - 3 * e), (x - 0.4 * e, y - 5.4 * e)],
                (0.9 * e, 0.6 * e, 0.5 * e),
                "#4A2E30",
                "#7E5648",
                "#C9A07E",
            )
            for d in (-2.4, 2.4):
                courbe(
                    x,
                    y - 3.4 * e,
                    x + d * 0.5 * e,
                    y - 5 * e,
                    x + d * e,
                    y - 6 * e,
                    "#5E3E3A",
                    0.32 * e,
                )
            for dx, dy, r in ((-3, -6.4, 2.3), (0, -7.2, 2.8), (3.2, -6.4, 2.4)):
                feuillu(
                    x + dx * e,
                    y + dy * e,
                    r * 1.24 * e,
                    r * 0.46 * e,
                    "#3E6E44",
                    "#7EA04E",
                    "#DCE28A",
                    alea,
                    0.6,
                )
        for x, y, e in ((87.6, 57, 1.0), (95.4, 59.4, 1.16), (81, 54, 0.8)):
            halo(x, y + 0.2, 4 * e, 0.6, "#5E2E34", 150)
            remplir(
                rect(x - 2.4 * e, y - 2.6 * e, 4.8 * e, 2.8 * e),
                degrade(x - 2.4 * e, 0, x + 2.4 * e, 0, "#9A6048", "#E9B888"),
            )
            remplir(rect(x - 0.6 * e, y - 2.0 * e, 1.2 * e, 2.2 * e), "#4A2A2E")
            remplir(
                trace(
                    (x - 3.4 * e, y - 2.4 * e),
                    (x, y - 6.0 * e),
                    (x + 3.4 * e, y - 2.4 * e),
                    (x, y - 1.7 * e, x - 3.4 * e, y - 2.4 * e),
                ),
                degrade(x - 3 * e, 0, x + 3 * e, 0, "#8E6E4A", "#E2C07E"),
            )

    # 1.3 -- Église Saint-Georges ----------------------------------------------

    CX, CY, ECH, HAUT = 45.0, 71.0, 2.6, 5.4

    def projeter(u, v, z):
        """Perspective cavalière : plan (u, v), hauteur z, en mètres stylisés."""
        return CX + (u - v) * ECH, CY + (u + v) * ECH * 0.54 - z * ECH

    def pan(a, b, z1, z2):
        return trace(
            projeter(*a, z1), projeter(*b, z1), projeter(*b, z2), projeter(*a, z2)
        )

    def croix(r, d):
        """Contour d'une croix grecque de rayon r et de demi-largeur d."""
        return [
            (-d, -r),
            (d, -r),
            (d, -d),
            (r, -d),
            (r, d),
            (d, d),
            (d, r),
            (-d, r),
            (-d, d),
            (-r, d),
            (-r, -d),
            (-d, -d),
        ]

    def fosse():
        alea = random.Random(12)
        a, b = -5.6, 10.6
        coins = [(a, a), (b, a), (b, b), (a, b)]
        bord = trace(*[projeter(*c, HAUT) for c in coins])
        halo(CX, CY - 7, 46, 28, "#5E2A30", 130)
        remplir(bord, "#4A2430")
        with decoupe(bord):
            remplir(
                trace(*[projeter(*c, 0) for c in coins]),
                degrade(0, CY - 14, 0, CY + 14, "#B9744E", "#D99A6A", "#C27E54"),
            )
            for (p, q), tons in (
                (((a, a), (b, a)), ("#D98E62", "#B4603F", "#7E3A34")),
                (((a, a), (a, b)), ("#A8563E", "#8E4438", "#5E2A30")),
            ):
                mur = pan(p, q, 0, HAUT)
                x1, y1 = projeter(*p, HAUT)
                remplir(mur, degrade(0, y1, 0, y1 + HAUT * ECH * 1.4, *tons))
                with decoupe(mur):
                    for _ in range(
                        56 if detail else 26
                    ):  # traces de taille et suintements
                        t, z = alea.random(), alea.uniform(0.6, HAUT)
                        x, y = projeter(
                            p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t, z
                        )
                        ligne(
                            x,
                            y,
                            x + alea.uniform(-0.2, 0.2),
                            y + alea.uniform(1, 4.4),
                            rgba(alea.choice(("#F2B684", "#4A1E28", "#8EA05A")), 110),
                            alea.uniform(0.2, 0.7),
                        )
                    for t in (0.24, 0.5, 0.76):  # niches d'ermites
                        x, y = projeter(
                            p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t, 1.4
                        )
                        remplir(
                            trace(
                                (x - 0.9, y + 1.0),
                                (x - 0.9, y - 1.0),
                                (x, y - 2.2, x + 0.9, y - 1.0),
                                (x + 0.9, y + 1.0),
                            ),
                            "#3A1826",
                        )
            # Ombre portée au sol
            ombre = [projeter(u + 1.0, v + 1.6, 0) for u, v in croix(4.3, 1.6)]
            remplir(trace(*ombre), rgba("#4A1E30", 90))
        trait(bord, "#F2BE8A", 0.62)

    def saint_georges():
        r, d = 4.2, 1.5
        for k, m in enumerate((0.42, 0.24, 0.0)):  # emmarchement
            z = 0.16 * (k + 1)
            pts = croix(r + m, d + m)
            remplir(
                trace(*[projeter(*p, z) for p in pts]),
                ("#A8563E", "#C27850", "#D9946A")[k],
            )
        pts = croix(r, d)
        aretes = [(pts[i], pts[(i + 1) % 12]) for i in range(12)]
        faces = []
        for a, b in aretes:
            nu, nv = b[1] - a[1], -(b[0] - a[0])
            if nu > 0.01 or nv > 0.01:
                faces.append((a[0] + a[1] + b[0] + b[1], a, b, nu > 0.01))
        for _, a, b, droite in sorted(faces):
            mur = pan(a, b, 0.4, HAUT)
            haut = projeter(*a, HAUT)[1]
            tons = (
                ("#F7BC82", "#E08E5A", "#B4603F")
                if droite
                else ("#C8744C", "#A8543E", "#7E3A34")
            )
            remplir(mur, degrade(0, haut, 0, haut + HAUT * ECH, *tons))
            with decoupe(mur):
                alea = random.Random(int(a[0] * 10 + b[1] * 3))
                for _ in range(14 if detail else 6):
                    t = alea.random()
                    x, y = projeter(
                        a[0] + (b[0] - a[0]) * t,
                        a[1] + (b[1] - a[1]) * t,
                        alea.uniform(1, HAUT),
                    )
                    ligne(
                        x,
                        y,
                        x,
                        y + alea.uniform(1, 4),
                        rgba(alea.choice(("#FFE0A8", "#5E2A30", "#A9A85A")), 100),
                        0.42,
                    )
            for z in (HAUT - 0.12, 3.3, 1.9):  # corniches horizontales
                ligne(
                    *projeter(*a, z),
                    *projeter(*b, z),
                    "#FFD9A4" if droite else "#D98E62",
                    0.42
                )
                ligne(
                    *projeter(*a, z - 0.2),
                    *projeter(*b, z - 0.2),
                    rgba("#4A1E28", 130),
                    0.24
                )
            # Fenêtres : arcs en accolade en haut, faux jours en bas
            large = abs(a[0] - b[0]) + abs(a[1] - b[1])
            for t in ((0.5,) if large < 2.9 else (0.3, 0.7)):

                def p(dt, z):
                    s = t + dt / large
                    return projeter(
                        a[0] + (b[0] - a[0]) * s, a[1] + (b[1] - a[1]) * s, z
                    )

                remplir(
                    trace(
                        p(-0.36, 3.6),
                        p(-0.36, 4.3),
                        (*p(-0.3, 4.75), *p(0, 4.95)),
                        (*p(0.3, 4.75), *p(0.36, 4.3)),
                        p(0.36, 3.6),
                    ),
                    "#FFD9A4" if droite else "#D98E62",
                )
                remplir(
                    trace(
                        p(-0.24, 3.66),
                        p(-0.24, 4.3),
                        p(0, 4.7),
                        p(0.24, 4.3),
                        p(0.24, 3.66),
                    ),
                    "#2E1424",
                )
                remplir(
                    trace(p(-0.32, 2.2), p(-0.32, 2.95), p(0.32, 2.95), p(0.32, 2.2)),
                    "#4A2230",
                )
                trait(
                    trace(p(-0.32, 2.2), p(-0.32, 2.95), p(0.32, 2.95), p(0.32, 2.2)),
                    "#FFD9A4" if droite else "#D98E62",
                    0.22,
                )
            if a[0] == r and b[0] == r or a[1] == r and b[1] == r:

                def q(dt, z):
                    s = 0.5 + dt / large
                    return projeter(
                        a[0] + (b[0] - a[0]) * s, a[1] + (b[1] - a[1]) * s, z
                    )

                remplir(
                    trace(q(-0.62, 0.4), q(-0.62, 2.0), q(0.62, 2.0), q(0.62, 0.4)),
                    "#FFD9A4",
                )
                remplir(
                    trace(q(-0.44, 0.4), q(-0.44, 1.8), q(0.44, 1.8), q(0.44, 0.4)),
                    "#2E1424",
                )
        # Toit : trois croix grecques emboîtées
        for k, (m, c1, c2) in enumerate(
            (
                (1.0, "#F7C88E", "#D98E5E"),
                (0.86, "#A8543E", "#8E443A"),
                (0.8, "#F2B87E", "#D28454"),
                (0.56, "#A8543E", "#8E443A"),
                (0.5, "#F7C88E", "#D98E5E"),
                (0.26, "#A8543E", "#8E443A"),
                (0.2, "#FFDCA8", "#E9A872"),
            )
        ):
            z = HAUT + (0.12 if k % 4 == 2 else 0)
            dm = (
                d * m
                if k < 2
                else d * (0.62 if k < 4 else 0.36 if k < 6 else 0.17)
                + (0.09 if k % 2 else 0)
            )
            sommet = [
                projeter(*p, z)
                for p in croix(r * m, dm if k > 1 else d - (0.0 if k == 0 else 0.3))
            ]
            remplir(trace(*sommet), degrade(CX - 14, 0, CX + 14, 0, c1, c2))
        trait(trace(*[projeter(*p, HAUT) for p in pts]), "#FFE4B4", 0.36)

    def rebord():
        """Bord proche de la fosse, avec l'épaisseur de la roche."""
        a, b = -5.6, 10.6
        for p, q in (((a, b), (b, b)), ((b, b), (b, a))):
            (x1, y1), (x2, y2) = projeter(*p, HAUT), projeter(*q, HAUT)
            remplir(
                trace((x1, y1), (x2, y2), (x2, y2 + 1.3), (x1, y1 + 1.3)), "#E9AE7A"
            )
            ligne(x1, y1, x2, y2, "#FFDCA8", 0.42)

    # 1.4 -- Procession --------------------------------------------------------

    def pretre(x, y, e, ombrelle, croix_=False):
        """Prêtre en shamma blanche, turban et ombrelle à franges."""
        with repere(x, y, e):
            halo(0.6, 0.1, 2.6, 0.5, "#4A1E30", 170)
            remplir(
                trace(
                    (-1.3, 0),
                    (-1.5, -3.4, -0.9, -5.0),
                    (0.9, -5.0),
                    (1.5, -3.4, 1.3, 0),
                ),
                degrade(-1.4, 0, 1.4, 0, "#D9D2E2", "#FFFFFF"),
            )
            remplir(
                trace((-0.95, -4.9), (0.2, -3.4, 1.2, -1.2), (1.35, -1.8, 0.95, -4.9)),
                ombrelle,
            )
            ovale(0, -5.7, 0.72, 0.84, "#6E4030")
            remplir(
                trace(
                    (-0.8, -5.9),
                    (-0.9, -7.2, 0, -7.2),
                    (0.9, -7.2, 0.8, -5.9),
                    (0, -6.3, -0.8, -5.9),
                ),
                "#FFFFFF",
            )
            if croix_:
                ligne(1.8, 0, 1.8, -8.4, "#C98A2E", 0.24)
                for a in range(4):
                    b = math.radians(a * 90)
                    ovale(
                        1.8 + 0.7 * math.cos(b),
                        -9.2 + 0.7 * math.sin(b),
                        0.42,
                        0.42,
                        "#FFD23E",
                    )
                ovale(1.8, -9.2, 0.36, 0.36, "#FFF3B0")
            else:
                ligne(1.4, -2.6, 1.4, -8.4, "#5E3A2E", 0.17)
                dome = trace(
                    (-1.8, -7.9),
                    (-1.2, -10.4, 1.4, -10.6),
                    (4.0, -10.4, 4.6, -7.9),
                    (3.0, -8.3, 1.4, -7.9),
                    (-0.2, -8.3, -1.8, -7.9),
                )
                remplir(
                    dome,
                    degrade(
                        -1.8,
                        0,
                        4.6,
                        0,
                        mix(ombrelle, "#1A0E2A", 0.24),
                        ombrelle,
                        mix(ombrelle, "#FFFFFF", 0.4),
                    ),
                )
                for k in range(4):
                    courbe(
                        1.4,
                        -10.5,
                        -0.4 + k * 1.2,
                        -9.8,
                        -1.0 + k * 1.6,
                        -8.0,
                        "#FFD98A",
                        0.13,
                    )
                for k in range(9):
                    ligne(-1.7 + k * 0.78, -8.0, -1.7 + k * 0.78, -7.4, "#FFD23E", 0.2)
                ovale(1.4, -10.8, 0.24, 0.3, "#FFD23E")

    def diacre(x, y, e):
        """Grand prêtre au premier plan : croix de procession et livre."""
        with repere(x, y, e):
            halo(1, 0.4, 9, 1.4, "#3A1628", 200)
            robe = trace(
                (-4.4, -21),
                (-6.0, -12, -6.4, 0),
                (0, 1.2, 6.4, 0),
                (6.0, -12, 4.4, -21),
                (0, -23.4, -4.4, -21),
            )
            remplir(robe, degrade(-6, 0, 6, 0, "#C9C2DC", "#FFFFFF", "#F2EEF7"))
            with decoupe(robe):
                for k in range(5):
                    courbe(
                        -3 + k * 1.4,
                        -20,
                        -4 + k * 1.9,
                        -9,
                        -4.4 + k * 2.2,
                        1,
                        rgba("#8E86B4", 110),
                        0.3,
                    )
                remplir(rect(-7, -2.4, 14, 1.4), "#C8323A")
                for k in range(13):
                    remplir(
                        trace(
                            (-6.6 + k * 1.05, -1.7),
                            (-6.1 + k * 1.05, -2.3),
                            (-5.6 + k * 1.05, -1.7),
                            (-6.1 + k * 1.05, -1.1),
                        ),
                        "#FFD23E",
                    )
            chape = trace(
                (-4.6, -21),
                (-7.6, -15, -8.0, -5.4),
                (-5.6, -4.2, -3.2, -4.8),
                (-2.4, -14, 0, -20.4),
                (2.4, -14, 3.2, -4.8),
                (5.6, -4.2, 8.0, -5.4),
                (7.6, -15, 4.6, -21),
                (0, -23.4, -4.6, -21),
            )
            remplir(chape, degrade(-8, 0, 8, 0, "#5E1E5E", "#A8327E", "#C8468E"))
            with decoupe(chape):
                for k in range(26 if detail else 12):
                    px, py = -7 + (k * 3.7) % 14, -20 + (k * 2.9) % 15
                    for a in range(4):
                        b = math.radians(a * 90)
                        ovale(
                            px + 0.4 * math.cos(b),
                            py + 0.4 * math.sin(b),
                            0.24,
                            0.24,
                            "#FFD23E",
                        )
            trait(
                trace(
                    (-3.2, -4.8),
                    (-2.4, -14, 0, -20.4),
                    (2.4, -14, 3.2, -4.8),
                    ferme=False,
                ),
                "#FFD23E",
                0.6,
            )
            trait(
                trace((-8.0, -5.4), (-5.6, -4.2, -3.2, -4.8), ferme=False),
                "#FFD23E",
                0.6,
            )
            trait(
                trace((8.0, -5.4), (5.6, -4.2, 3.2, -4.8), ferme=False), "#FFD23E", 0.6
            )
            for pts in (
                [(-4.6, -19), (-7.0, -14.4), (-3.2, -12.4)],
                [(4.6, -19), (7.6, -16.4), (6.8, -13.4)],
            ):
                axe = lisser(pts, 6)
                remplir(ruban(axe, (2.4, 2.2, 1.7)), "#A8327E")
                ovale(*pts[2], 0.95, 0.95, "#7E4A36")
            remplir(
                trace((-4.2, -14.6), (-0.6, -15.4), (0.2, -11.6), (-3.4, -10.8)),
                degrade(-4, 0, 0, 0, "#7E2A2A", "#C8503E"),
            )
            ligne(-2.6, -14.2, -1.4, -11.8, "#FFD23E", 0.24)
            ligne(-3.0, -12.7, -1.0, -13.2, "#FFD23E", 0.24)
            # Tête, barbe et turban
            ovale(0, -25.4, 2.4, 2.9, "#7E4A36")
            halo(0.8, -25.0, 1.5, 1.9, "#C98A62", 150)
            remplir(
                trace(
                    (-2.0, -24.4),
                    (-1.6, -20.4, 0, -20.2),
                    (1.6, -20.4, 2.0, -24.4),
                    (0.8, -23.0, 0, -23.2),
                    (-0.8, -23.0, -2.0, -24.4),
                ),
                "#E9E2EA",
            )
            for s in (-0.9, 0.9):
                ovale(s, -25.7, 0.28, 0.22, "#1A0E14")
                courbe(s - 0.5, -26.5, s, -26.9, s + 0.5, -26.5, "#E9E2EA", 0.24)
            turban = trace(
                (-2.7, -26.6),
                (-3.4, -31.4, 0, -31.6),
                (3.4, -31.4, 2.7, -26.6),
                (0, -28.4, -2.7, -26.6),
            )
            remplir(turban, degrade(-3, 0, 3, 0, "#D2CCE2", "#FFFFFF"))
            for k in range(3):
                courbe(-2.8, -28 - k, 0, -29.6 - k, 2.8, -28 - k, "#B4ACD0", 0.24)
            # Croix de Lalibela
            ligne(6.9, 0.4, 6.9, -31, "#8E5A2E", 0.62)
            ligne(6.75, 0.4, 6.75, -31, "#E2AE62", 0.17)
            or_ = degrade(3, 0, 11, 0, "#C98A1E", "#FFF3A8", "#E9A82E")
            with repere(6.9, -36.4, 1.06):
                anneau = QPainterPath()
                anneau.setFillRule(Qt.FillRule.OddEvenFill)
                anneau.addEllipse(QPointF(0, 0), 4.0, 4.4)
                anneau.addEllipse(QPointF(0, 0), 3.0, 3.4)
                remplir(anneau, or_)
                for a in range(4):
                    with repere(0, 0, 1, a * 90):
                        remplir(
                            trace(
                                (-0.55, 0),
                                (-0.6, -1.7),
                                (-1.5, -2.3),
                                (-1.0, -3.2),
                                (0, -5.6),
                                (1.0, -3.2),
                                (1.5, -2.3),
                                (0.6, -1.7),
                                (0.55, 0),
                            ),
                            or_,
                        )
                        ovale(0, -5.6, 0.5, 0.5, "#FFE27A")
                        remplir(
                            trace((-0.36, -2.6), (0, -3.6), (0.36, -2.6), (0, -2.0)),
                            "#8E5414",
                        )
                for a in range(12):
                    b = math.radians(15 + a * 30)
                    ovale(4.4 * math.cos(b), 4.8 * math.sin(b), 0.36, 0.36, "#FFE27A")
                ovale(0, 0, 0.9, 0.9, "#C8323A")
                ovale(-0.2, -0.24, 0.3, 0.3, "#FFC4B4")

    # 1.5 -- Gélada ------------------------------------------------------------

    def gelada(x, y, e):
        """Mâle assis : crinière de cape, triangle rouge sur la poitrine."""
        fonce, brun, blond = "#4A3230", "#8E6448", "#E2BC8A"
        with repere(x, y, e):
            halo(0, 0.8, 15, 2.0, "#2A0E1E", 210)
            queue = lisser([(9, -3), (14, -2.4), (16.4, -7), (15.4, -10.4)], 8)
            remplir(ruban(queue, (1.6, 1.3, 1.2, 0.8)), brun)
            pelage(
                [(15.8, -8), (15.6, -11), (15.2, -13)],
                1.0,
                2.2,
                0,
                -1,
                (fonce, brun, blond),
                0.36,
                2,
                40,
            )
            corps = trace(
                (-9.6, -2),
                (-11.4, -13, -6.6, -21),
                (0, -26, 6.6, -21),
                (11.4, -13, 9.6, -2),
                (0, 1.6, -9.6, -2),
            )
            remplir(corps, degrade(-10, 0, 10, 0, fonce, brun, "#A87C58", fonce))
            for pts in (
                [(-6.0, -5), (-9.6, -3.4), (-6.0, -0.4)],
                [(6.0, -5), (9.6, -3.4), (6.0, -0.4)],
            ):
                remplir(ruban(lisser(pts, 6), (6.0, 5.0, 2.4)), fonce)
            for s in (-1, 1):
                pied = trace(
                    (s * 2.4, -1.4), (s * 6.8, -1.8), (s * 7.4, 0.6), (s * 2.0, 0.8)
                )
                remplir(pied, "#2E1E24")
            for s in (-1, 1):  # avant-bras posés
                remplir(
                    ruban(
                        lisser([(s * 5.4, -9), (s * 5.6, -4.4), (s * 3.4, -1.2)], 6),
                        (3.4, 2.7, 1.9),
                    ),
                    "#3A2628",
                )
                ovale(s * 3.2, -0.8, 1.4, 1.1, "#241820")
                for k in (-0.8, -0.2, 0.4):
                    ligne(s * 3.2 + k, -0.4, s * 3.2 + k * 1.3, 1.0, "#241820", 0.5)
            # Longue cape de mèches, du bas vers les épaules
            for rang in range(8):
                y0 = -7.0 - 1.9 * rang
                demi = 9.4 * (1 - ((y0 + 11) / 15) ** 2) ** 0.5
                n = 17 if detail else 11
                for i in range(n):
                    x0 = -demi + 2 * demi * (i + 0.5 * (rang % 2)) / (n - 0.5)
                    if abs(x0) > 2.4 or rang > 5:
                        plume(
                            x0,
                            y0,
                            90 - 2.6 * x0,
                            6.6 - 0.24 * rang,
                            1.5,
                            (blond, brun, "#C99A6A", fonce, brun)[(i * 2 + rang) % 5],
                            rgba("#FFF0D4", 90),
                        )
            # Cœur saignant
            plastron = trace(
                (0, -18.6),
                (4.6, -16.4, 3.4, -11.6),
                (2.0, -8.0, 0, -6.0),
                (-2.0, -8.0, -3.4, -11.6),
                (-4.6, -16.4, 0, -18.6),
            )
            halo(0, -12.6, 5.0, 7.0, "#F2DCC4", 220)
            remplir(plastron, radial(0, -14, 8, "#FF6A5E", "#E2263A", "#A81230"))
            for k in range(17 if detail else 9):
                a = -math.pi / 2 + 2 * math.pi * k / (17 if detail else 9)
                ovale(
                    3.4 * math.cos(a) * (1 - 0.3 * math.sin(a)),
                    -12.6 + 5.8 * math.sin(a),
                    0.36,
                    0.36,
                    "#FFD2C4",
                )
            ligne(0, -17, 0, -8, rgba("#7E0E24", 150), 0.3)

            # Tête : favoris, mufle court et sourcil clair
            for k in range(50 if detail else 28):
                a = math.radians(-200 + 220 * k / (49 if detail else 27))
                plume(
                    5.0 * math.cos(a),
                    -25 + 4.6 * math.sin(a),
                    math.degrees(a),
                    5.0,
                    1.1,
                    (blond, brun, "#C99A6A", fonce)[k % 4],
                    rgba("#FFFFFF", 60),
                )
            for s in (-1, 1):
                for k in range(9):
                    plume(
                        s * (3.4 + 0.2 * k),
                        -24 + 0.7 * k,
                        90 - s * (62 - 5 * k),
                        6.0,
                        1.1,
                        (blond, "#C99A6A", brun)[k % 3],
                        rgba("#FFFFFF", 60),
                    )
            ovale(0, -25.2, 4.6, 4.8, fonce)
            face = trace(
                (-3.4, -26.4),
                (-3.2, -29.6, 0, -29.6),
                (3.2, -29.6, 3.4, -26.4),
                (3.2, -22.8, 2.4, -20.6),
                (1.4, -19.0, 0, -19.0),
                (-1.4, -19.0, -2.4, -20.6),
                (-3.2, -22.8, -3.4, -26.4),
            )
            remplir(face, radial(0, -24, 7, "#A87E74", "#6E4A4A", "#3A2430"))
            for s in (-1, 1):
                remplir(
                    trace(
                        (s * 0.5, -27.4),
                        (s * 1.7, -28.4, s * 3.0, -27.2),
                        (s * 1.8, -26.8, s * 0.5, -27.4),
                    ),
                    "#F2CDB4",
                )
                ovale(s * 1.6, -26.2, 0.66, 0.6, "#C8843E")
                ovale(s * 1.6, -26.2, 0.36, 0.38, "#0E080C")
                ovale(s * 1.6 - 0.2, -26.4, 0.13, 0.13, "#FFFFFF")
                courbe(
                    s * 1.2,
                    -25.0,
                    s * 1.9,
                    -23.4,
                    s * 1.7,
                    -21.6,
                    rgba("#2A1620", 150),
                    0.24,
                )
                ovale(s * 0.6, -21.7, 0.42, 0.3, "#160A10")
            courbe(-1.7, -20.2, 0, -19.7, 1.7, -20.2, "#1E0E16", 0.3)

    # 1.6 -- Marguerites du Meskel ---------------------------------------------

    def meskel(x, y, r, pied):
        trait(
            trace((x, y), (x + 0.6, (y + pied) / 2, x, pied), ferme=False),
            "#5E8A44",
            0.32,
        )
        corolle(x, y, r, 8, x * 17, "#FFD21E", "#F2A01E", 0.42, 0.3, 0.82)
        ovale(x, y, r * 0.3, r * 0.26, "#C8641E")
        ovale(x - 0.05 * r, y - 0.05 * r, r * 0.17, r * 0.14, "#FFB43E")

    def fleurs():
        alea = random.Random(28)
        herbes(250, (-1, 90, 101, 102), 2.6, ("#8EAE54", "#C9C86A", "#4E8048"), alea)
        for k in range(34 if detail else 24):
            x, y = (k * 29.7) % 101, 90.6 + 8.6 * ((k * 0.618) % 1)
            if not (62 < x < 92 and y < 96):
                meskel(x, y, alea.uniform(1.4, 2.2), 102)

    # 1.7 -- Drapeau -----------------------------------------------------------

    def drapeau():
        l, h = 21.0, 10.5
        with cadre_drapeau(l, h):
            for i, c in enumerate(("#078930", "#FCDD09", "#DA121A")):
                painter.fillRect(QRectF(0, i * h / 3, l, h / 3 + 0.05), QColor(c))
            ovale(l / 2, h / 2, h / 3, h / 3, "#0F47AF")
            k = h / 600 * 1.6667
            pts = [
                (
                    l / 2 + 96 * k * math.cos(math.radians(-90 + 144 * i)),
                    h / 2 + 96 * k * math.sin(math.radians(-90 + 144 * i)),
                )
                for i in range(5)
            ]
            trait(trace(*pts), "#FCDD09", 8 * k)
            for i in range(5):
                a = math.radians(-54 + 72 * i)
                ligne(
                    l / 2 + 44 * k * math.cos(a),
                    h / 2 + 44 * k * math.sin(a),
                    l / 2 + 96 * k * math.cos(a),
                    h / 2 + 96 * k * math.sin(a),
                    "#FCDD09",
                    4 * k,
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
        simien()
        volee(((50, 17, 0.7), (53.4, 15.6, 0.55), (47, 15.8, 0.5)), "#4A5A8E")
        chutes()
        plateau()
        fosse()
        saint_georges()
        rebord()
        pretre(22.0, 69.6, 0.7, "#2F4EB4", True)
        pretre(66.4, 70.6, 0.74, "#C8323A")
        pretre(70.4, 68.6, 0.7, "#1F7A5E")
        pretre(62, 47.8, 0.74, "#E2A01E")
        pretre(66.8, 50.2, 0.8, "#A8327E")
        pretre(71.8, 52.8, 0.86, "#2F4EB4")
        pretre(33.0, 86.2, 1.04, "#C8323A")
        pretre(58.4, 86.8, 1.06, "#1F7A5E")
        diacre(13, 94.6, 1.0)
        gelada(80, 96, 1.04)
        fleurs()
        assombrir_bords("#240E2E", 95)
        drapeau()
    finally:
        painter.restore()
