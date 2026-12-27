################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.177 – Palestine                                                          #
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


def draw_palestine_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    Lumière dorée sur Jérusalem : le dôme du Rocher et ses faïences bleues
    dominent les maisons de pierre, les clochers et les minarets de la vieille
    ville. Au premier plan, la cueillette des olives dans les terrasses, une
    femme en robe brodée de tatreez, un souimanga de Palestine, oiseau
    national, sur un olivier centenaire, et des anémones rouges.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (74.0, 27.0)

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

    def croissant(x, y, r, dx, dy, r2, couleur):
        """Disque de rayon r, échancré par un disque de rayon r2 décalé de (dx, dy)."""
        with repere(x, y, r / 100):  # grande échelle : contours nets
            plein, creux = QPainterPath(), QPainterPath()
            plein.addEllipse(QPointF(0, 0), 100, 100)
            creux.addEllipse(
                QPointF(dx * 100 / r, dy * 100 / r), r2 * 100 / r, r2 * 100 / r
            )
            remplir(plein.subtracted(creux), couleur)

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

    def plumes(axe_1, axe_2, rangs, n, angle, l, w, couleurs, rachis=None):
        """
        Rangées de plumes imbriquées entre deux lignes (listes de points) ; le premier
        rang est posé en dernier, comme sur une aile.
        """
        a1, a2 = lisser(axe_1, 8), lisser(axe_2, 8)
        for r in range(rangs - 1, -1, -1):
            t = r / max(1, rangs - 1)
            c = mix(couleurs[0], couleurs[1], t)
            for i in range(n):
                s = (i + 0.5 * (r % 2)) / n
                x1, y1 = a1[min(len(a1) - 1, int(s * (len(a1) - 1)))]
                x2, y2 = a2[min(len(a2) - 1, int(s * (len(a2) - 1)))]
                plume(
                    x1 + (x2 - x1) * t,
                    y1 + (y2 - y1) * t,
                    angle(s, t) if callable(angle) else angle,
                    l,
                    w,
                    c if (i + r) % 2 else mix(c, couleurs[2], 0.28),
                    rachis,
                )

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

    # 1.2 -- Ciel et collines --------------------------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 62),
            degrade(0, 0, 0, 56, "#2F78B4", "#7DB9D4", "#CFE2D4", "#FFE7B4", "#FFC98A"),
        )
        halo(*SOLEIL, 54, 38, "#FFF3CE", 235)
        rayons(*SOLEIL, 26, 105, "#FFFFFF", 26)
        ovale(*SOLEIL, 5.0, 5.0, "#FFFFF0")
        alea = random.Random(77)
        for x, y, l, h in ((38, 11, 9, 2.2), (57, 18, 7, 1.8), (6, 28, 8, 2.4)):
            nuage(x, y, l, h, "#FFFFFF", "#FFF0D0", "#B9C4D0", alea, 24)
        for y, c1, c2, g in (
            (42, "#A9B8A4", "#D9CFA4", 1),
            (46, "#8FA684", "#C9BE84", 2),
        ):
            a = random.Random(g)
            crete = lisser(
                [(-3 + i * 9, y + a.uniform(-2.2, 1.6)) for i in range(13)], 7
            )
            remplir(
                trace(*crete, (106, 62), (-3, 62)), degrade(0, y - 3, 0, y + 10, c1, c2)
            )
            for _ in range(nombre(110)):
                x = a.uniform(0, 100)
                k = min(len(crete) - 1, int((x + 3) / 108 * len(crete)))
                ovale(
                    x, crete[k][1] + a.uniform(0.6, 7), 0.6, 0.45, rgba("#5E7E5A", 150)
                )

    # 1.3 -- Vieille ville -----------------------------------------------------

    PIERRE = (
        ("#C99E74", "#F7DEB0"),
        ("#D9B184", "#FFEBC4"),
        ("#BF946E", "#EDCB98"),
        ("#D2A67E", "#FFF2D4"),
    )

    def maison(x, base, l, h, alea, toit=0):
        c1, c2 = alea.choice(PIERRE)
        remplir(rect(x, base - h, l, h + 2), degrade(x, 0, x + l, 0, c1, c2))
        if detail:
            joints = QPainterPath()
            for j in range(int(h / 0.7)):
                for i in range(int(l / 1.2)):
                    if alea.random() < 0.4:
                        px, py = x + i * 1.2 + (j % 2) * 0.6, base - h + 0.5 + j * 0.7
                        joints.moveTo(px, py)
                        joints.lineTo(min(px + 0.8, x + l), py)
            trait(joints, rgba("#8E6A54", 90), 0.08)
        if toit == 1:  # coupole
            ovale(
                x + l / 2,
                base - h + 0.1,
                l * 0.36,
                l * 0.3,
                degrade(x, 0, x + l, 0, c1, "#FFFBEA"),
            )
            ligne(
                x + l / 2,
                base - h - l * 0.28,
                x + l / 2,
                base - h - l * 0.28 - 0.7,
                "#8E6A54",
                0.12,
            )
        elif toit == 2:  # tuiles
            remplir(
                trace(
                    (x - 0.3, base - h),
                    (x + l * 0.5, base - h - l * 0.32),
                    (x + l + 0.3, base - h),
                ),
                degrade(x, 0, x + l, 0, "#A8442E", "#F0805A"),
            )
        ligne(x, base - h, x + l, base - h, rgba("#FFFBEA", 200), 0.18)
        n = max(1, int(l / 2.0))
        for i in range(n):
            for j in range(max(1, int(h / 3.2))):
                if alea.random() < 0.8:
                    px, py = x + (i + 0.5) * l / n, base - h + 2.3 + j * 3.0
                    if py < base + 1:
                        remplir(
                            trace(
                                (px - 0.42, py),
                                (px - 0.42, py - 0.9),
                                (px, py - 1.5, px + 0.42, py - 0.9),
                                (px + 0.42, py),
                            ),
                            "#5E4454" if alea.random() < 0.7 else "#3E7A9A",
                        )

    def minaret(x, base, h, l=1.5):
        remplir(
            rect(x - l / 2, base - h, l, h),
            degrade(x - l / 2, 0, x + l / 2, 0, "#B98E6A", "#FFF0CE"),
        )
        for k in (0.55, 0.82):
            remplir(rect(x - l * 0.8, base - h * k - 0.5, l * 1.6, 0.55), "#F7DEB0")
        remplir(
            rect(x - l * 0.34, base - h - 1.8, l * 0.68, 1.9),
            degrade(x - 0.5, 0, x + 0.5, 0, "#C99E74", "#FFF0CE"),
        )
        ovale(
            x,
            base - h - 1.9,
            l * 0.44,
            l * 0.56,
            degrade(x - 0.6, 0, x + 0.6, 0, "#6E8A8E", "#D9E9DC"),
        )
        ligne(x, base - h - 2.4, x, base - h - 3.6, "#C9962E", 0.14)
        croissant(x, base - h - 4.0, 0.36, 0.0, -0.2, 0.32, "#F2C24A")

    def clocher(x, base, h, l=2.6):
        remplir(
            rect(x - l / 2, base - h, l, h),
            degrade(x - l / 2, 0, x + l / 2, 0, "#C99E74", "#FFF2D4"),
        )
        for y in (0.62, 0.86):
            for s in (-0.5, 0.5):
                remplir(
                    trace(
                        (x + s - 0.32, base - h * y + 1.6),
                        (x + s - 0.32, base - h * y + 0.4),
                        (x + s, base - h * y - 0.2, x + s + 0.32, base - h * y + 0.4),
                        (x + s + 0.32, base - h * y + 1.6),
                    ),
                    "#5E4454",
                )
        remplir(
            trace(
                (x - l * 0.6, base - h), (x, base - h - 2.8), (x + l * 0.6, base - h)
            ),
            degrade(x - 1, 0, x + 1, 0, "#8E6A5E", "#D9A07E"),
        )
        ligne(x, base - h - 2.6, x, base - h - 4.6, "#6E4A3E", 0.16)
        ligne(x - 0.5, base - h - 3.9, x + 0.5, base - h - 3.9, "#6E4A3E", 0.16)

    def cypres(x, base, h):
        remplir(
            trace(
                (x - h * 0.11, base),
                (x - h * 0.17, base - h * 0.5, x, base - h),
                (x + h * 0.17, base - h * 0.5, x + h * 0.11, base),
            ),
            degrade(x - h * 0.13, 0, x + h * 0.13, 0, "#1F4A3E", "#3E7A4E", "#9CB85E"),
        )

    def ville_haute():
        alea = random.Random(48)
        x = -2.0
        while x < 102:
            l = alea.uniform(3.4, 6.4)
            maison(x, 54, l, alea.uniform(3, 7.4), alea, alea.choice((0, 0, 1, 0, 2)))
            x += l + alea.uniform(-0.3, 0.4)
        minaret(8.4, 54, 17)
        clocher(79, 54, 13)
        minaret(93, 54, 14.6)
        for x, h in ((3.4, 7), (12.6, 6), (71.4, 7.4), (73.4, 6), (87, 6.6), (98.4, 7)):
            cypres(x, 54, h)

    def dome_du_rocher(x, base):
        """Octogone de marbre et de faïences, tambour, coupole dorée."""
        # Esplanade et arcade
        remplir(
            rect(x - 31, base, 62, 5),
            degrade(0, base, 0, base + 5, "#FFF6E0", "#D9B98E"),
        )
        for i in range(20):
            remplir(rect(x - 30.6 + i * 3.2, base + 2.2, 2.9, 1.0), rgba("#B98E6A", 80))
        for s in (-1, 1):
            for k in range(3):  # arcs de l'esplanade
                px = x + s * (22.4 + k * 2.6)
                remplir(rect(px - 0.24, base - 5, 0.48, 5), "#FFF0D0")
                trait(
                    trace(
                        (px - 1.3, base - 5),
                        (px - 1.2, base - 7, px, base - 7),
                        (px + 1.2, base - 7, px + 1.3, base - 5),
                        ferme=False,
                    ),
                    "#E9CFA4",
                    0.6,
                )
            remplir(rect(x + s * 25 - 4.2, base - 8.0, 8.4, 1.0), "#FFF0D0")
        # Trois faces visibles de l'octogone
        faces = (
            (-18.6, -10.4, ("#2A5E96", "#3E7EB4"), ("#B9B0B4", "#D9D0CC")),
            (-10.4, 10.4, ("#3E8AC4", "#5FB0DA"), ("#EDE4DA", "#FFFBF0")),
            (10.4, 18.6, ("#7FC0DE", "#3E86BA"), ("#FFFDF4", "#D9CCC0")),
        )
        for i, (a, b, bleu, marbre) in enumerate(faces):
            yb = 0 if i == 1 else -0.0
            d = [0, 0] if i == 1 else ([-1.0, 0] if i == 0 else [0, -1.0])
            pan = trace(
                (x + a, base + d[0]),
                (x + b, base + d[1] + yb),
                (x + b, base - 12.6 + d[1] * 0.4),
                (x + a, base - 12.6 + d[0] * 0.4),
            )
            remplir(pan, degrade(x + a, 0, x + b, 0, *bleu))
            with decoupe(pan):
                remplir(
                    rect(x + a, base - 5.2, b - a, 6),
                    degrade(x + a, 0, x + b, 0, *marbre),
                )
                n = 7 if i == 1 else 5
                for k in range(n):
                    px = x + a + (b - a) * (k + 0.5) / n
                    l = (b - a) / n * 0.6
                    # Arcs à claustra, veinage du marbre, frises
                    remplir(
                        trace(
                            (px - l / 2, base - 5.4),
                            (px - l / 2, base - 8.6),
                            (px, base - 10.4, px + l / 2, base - 8.6),
                            (px + l / 2, base - 5.4),
                        ),
                        "#F7EBD0",
                    )
                    remplir(
                        trace(
                            (px - l / 2 + 0.24, base - 5.6),
                            (px - l / 2 + 0.24, base - 8.4),
                            (px, base - 9.8, px + l / 2 - 0.24, base - 8.4),
                            (px + l / 2 - 0.24, base - 5.6),
                        ),
                        "#1F3E74",
                    )
                    if detail:
                        for q in range(4):
                            ligne(
                                px - l / 2 + 0.3,
                                base - 6.2 - q * 0.7,
                                px + l / 2 - 0.3,
                                base - 6.2 - q * 0.7,
                                "#7FC4DE",
                                0.12,
                            )
                        remplir(
                            rect(px - l * 0.62, base - 4.6, l * 1.24, 3.9),
                            rgba("#C9B4A8", 110),
                        )
                        ligne(
                            px, base - 4.5, px, base - 0.8, rgba("#8E7A78", 120), 0.12
                        )
                remplir(rect(x + a, base - 12.8, b - a, 1.5), "#1F4E8E")
                for k in range(int((b - a) * 1.3)):
                    px = x + a + 0.4 + k * 0.77
                    courbe(
                        px,
                        base - 11.7,
                        px + 0.3,
                        base - 12.4,
                        px + 0.5,
                        base - 11.8,
                        "#FFFFFF",
                        0.13,
                    )
                remplir(rect(x + a, base - 11.2, b - a, 0.28), "#FFD98A")
                remplir(rect(x + a, base - 5.3, b - a, 0.32), "#FFD98A")
            trait(
                trace(
                    (x + a, base - 12.6 + d[0] * 0.4),
                    (x + b, base - 12.6 + d[1] * 0.4),
                    ferme=False,
                ),
                "#FFF6E0",
                0.5,
            )
        for px in (-10.4, 10.4):
            ligne(x + px, base, x + px, base - 12.6, rgba("#FFF6E0", 200), 0.3)
        # Porche à colonnes
        remplir(rect(x - 4.4, base - 6.6, 8.8, 1.2), "#F7EBD0")
        remplir(
            trace(
                (x - 2.0, base),
                (x - 2.0, base - 4.6),
                (x, base - 7.6, x + 2.0, base - 4.6),
                (x + 2.0, base),
            ),
            "#F7EBD0",
        )
        remplir(
            trace(
                (x - 1.5, base),
                (x - 1.5, base - 4.4),
                (x, base - 6.8, x + 1.5, base - 4.4),
                (x + 1.5, base),
            ),
            "#3A2A44",
        )
        for px in (-4.0, -2.8, 2.8, 4.0):
            remplir(
                rect(x + px - 0.28, base - 5.4, 0.56, 5.4),
                degrade(x + px - 0.3, 0, x + px + 0.3, 0, "#B9A49A", "#FFFFFF"),
            )
            remplir(rect(x + px - 0.42, base - 5.8, 0.84, 0.5), "#E2B85A")
        # Tambour
        tambour = rect(x - 9.4, base - 18.2, 18.8, 5.4)
        remplir(
            tambour,
            degrade(x - 9.4, 0, x + 9.4, 0, "#1F4E8E", "#4F9CCC", "#A9DCEA", "#4A92C0"),
        )
        with decoupe(tambour):
            for k in range(9):
                px = x + 9.0 * math.sin((k - 4) * 0.36)
                l = 1.25 * math.cos((k - 4) * 0.34)
                remplir(
                    trace(
                        (px - l / 2, base - 13.4),
                        (px - l / 2, base - 15.6),
                        (px, base - 17.0, px + l / 2, base - 15.6),
                        (px + l / 2, base - 13.4),
                    ),
                    "#F7EBD0",
                )
                remplir(
                    trace(
                        (px - l * 0.32, base - 13.6),
                        (px - l * 0.32, base - 15.5),
                        (px, base - 16.4, px + l * 0.32, base - 15.5),
                        (px + l * 0.32, base - 13.6),
                    ),
                    "#1F3E74",
                )
            remplir(rect(x - 10, base - 18.2, 20, 0.9), "#1F4E8E")
            for k in range(30):
                ovale(x - 9.2 + k * 0.64, base - 17.75, 0.16, 0.16, "#FFFFFF")
        ligne(x - 9.6, base - 18.2, x + 9.6, base - 18.2, "#FFE9A8", 0.5)
        # Coupole
        halo(x + 2, base - 25, 18, 14, "#FFE79A", 130)
        dome = trace(
            (x - 9.4, base - 18.4),
            (x - 10.6, base - 24.4, x - 6.4, base - 30.6, x, base - 32.0),
            (x + 6.4, base - 30.6, x + 10.6, base - 24.4, x + 9.4, base - 18.4),
        )
        remplir(
            dome,
            radial(
                x + 4.4,
                base - 27.4,
                15,
                "#FFFFF0",
                "#FFE27A",
                "#F2AE2E",
                "#B9701E",
                "#7E4418",
            ),
        )
        with decoupe(dome):
            for k in range(-7, 8):  # côtes et plaques dorées
                courbe(
                    x + k * 1.34,
                    base - 18.4,
                    x + k * 1.5,
                    base - 26.6,
                    x,
                    base - 32,
                    rgba("#8E5418", 100),
                    0.13,
                )
            for j in range(9):
                y = base - 19.4 - j * 1.4
                courbe(x - 11, y, x, y + 0.7, x + 11, y, rgba("#8E5418", 70), 0.11)
            halo(x + 4.6, base - 27, 3.0, 3.8, "#FFFFFF", 210)
        ligne(x, base - 31.8, x, base - 35.2, "#F2B93E", 0.3)
        ovale(x, base - 33.0, 0.5, 0.5, "#FFE08A")
        croissant(x, base - 36.2, 1.1, 0, -0.42, 0.9, "#FFD04A")

    def ville_basse():
        alea = random.Random(29)
        for base, e in ((62.4, 1.0), (67.4, 1.2)):
            x = -2.0
            while x < 102:
                l = alea.uniform(3.8, 7.0) * e
                h = alea.uniform(3.0, 5.8) * e
                if 13 < x < 60:
                    h = min(h, 4.2 * e)
                maison(x, base, l, h, alea, alea.choice((0, 0, 1, 1, 2, 0)))
                x += l + alea.uniform(-0.3, 0.3)
            for _ in range(5):
                cypres(alea.uniform(0, 100), base + 0.6, alea.uniform(4, 6) * e)
        # Rempart de Soliman
        rempart = trace((-1, 74), (-1, 67.4), (50, 66.8), (101, 67.6), (101, 74))
        moellons(
            rempart,
            (-1, 66, 101, 74),
            2.6,
            1.15,
            ("#E2BE8E", "#D2A67E", "#F2D6A6", "#C99E74", "#EACB9C"),
            "#8E6A54",
            5,
        )
        for i in range(37):
            x = -1 + i * 2.8
            remplir(
                trace(
                    (x, 67.8),
                    (x, 66.2),
                    (x + 0.8, 65.4),
                    (x + 1.6, 66.2),
                    (x + 1.6, 67.8),
                ),
                degrade(x, 0, x + 1.6, 0, "#C99E74", "#FFE9BE"),
            )
        for x in (14, 40, 67):
            remplir(
                trace((x - 2.8, 75), (x - 2.8, 64.6), (x + 2.8, 64.6), (x + 2.8, 75)),
                degrade(x - 2.8, 0, x + 2.8, 0, "#C99E74", "#FFE9BE"),
            )
            for k in range(3):
                remplir(rect(x - 2.7 + k * 2.0, 63.4, 1.4, 1.4), "#EACB9C")
            ligne(x, 67, x, 69.4, "#5E4454", 0.4)

    # 1.4 -- Terrasses et oliviers ---------------------------------------------

    def terrasses():
        alea = random.Random(66)
        for y, c1, c2 in (
            (73.6, "#C9BE7E", "#A89A5E"),
            (79.6, "#D2B47A", "#A8845A"),
            (87, "#C99E6E", "#8E644A"),
        ):
            pts = lisser(
                [
                    (-2, y + 1.4),
                    (22, y - 0.6),
                    (50, y + 1.2),
                    (78, y - 0.8),
                    (102, y + 1),
                ],
                8,
            )
            remplir(
                trace(*pts, (102, 102), (-2, 102)), degrade(0, y - 1, 0, y + 14, c1, c2)
            )
            muret = trace(*pts, *[(x, yy + 2.3) for x, yy in reversed(pts)])
            remplir(muret, "#7E624E")
            for k in range(3):  # murets de pierre sèche
                x = -2.0
                while x < 102:
                    l = alea.uniform(1.0, 2.2)
                    yy = (
                        pts[min(len(pts) - 1, int((x + 2) / 104 * len(pts)))][1]
                        + 0.75 * k
                    )
                    h = alea.uniform(0.58, 0.72)
                    remplir(
                        trace(
                            (x + 0.05, yy + h),
                            (x + 0.1, yy + 0.08),
                            (x + l - 0.14, yy),
                            (x + l - 0.04, yy + h),
                        ),
                        alea.choice(
                            ("#F2DEB8", "#D9BC90", "#C9A67E", "#FFEFD0", "#BFA07E")
                        ),
                    )
                    x += l
            herbes(
                130,
                (-1, y + 3.4, 101, y + 9),
                1.2,
                ("#8EA05A", "#C9C27A", "#5E7E4E"),
                alea,
            )
        for x, y, e in (
            (6, 78.6, 0.9),
            (25, 78.0, 0.8),
            (46, 79.4, 0.85),
            (64, 78.6, 0.8),
        ):
            halo(x, y + 0.2, 4 * e, 0.6, "#5E4A3A", 150)
            ligne(x, y, x + 0.4 * e, y - 2.6 * e, "#6E5A50", 1.1 * e)
            for dx, dy, r in (
                (-1.7, -3.8, 1.9),
                (1.5, -4.0, 2.0),
                (0, -5.4, 2.0),
                (0.2, -3.4, 1.6),
            ):
                feuillu(
                    x + dx * e,
                    y + dy * e,
                    r * 1.2 * e,
                    r * 0.9 * e,
                    "#4E6E54",
                    "#7E9A6E",
                    "#D2DCA6",
                    alea,
                    0.55,
                )

    def rameau(x, y, angle, l, alea, olives=2):
        """Rameau d'olivier : feuilles lancéolées argentées, olives."""
        with repere(x, y, 1, angle):
            courbe(0, 0, l * 0.5, -0.5, l, 0.2, "#6E5A4E", 0.2)
            n = max(5, int(l * 1.25))
            for i in range(n):
                t = (i + 0.6) / n
                for s in (-1, 1):
                    c = alea.choice(
                        ("#5E7E5A", "#8EA87A", "#B9C9A0", "#3E6450", "#DCE4C0")
                    )
                    plume(
                        l * t,
                        -0.4 * math.sin(math.pi * t),
                        s * alea.uniform(28, 58),
                        alea.uniform(1.8, 2.6),
                        0.36,
                        c,
                        rgba("#F2F6DC", 170),
                    )
            for _ in range(olives):
                t, s = alea.uniform(0.2, 0.9), alea.choice((-1, 1))
                c = alea.choice(("#5E7A2E", "#3E2A44", "#7E9A3A"))
                ovale(
                    l * t,
                    s * 0.8,
                    0.56,
                    0.68,
                    radial(l * t - 0.2, s * 0.8 - 0.2, 0.9, mix(c, "#FFFFFF", 0.5), c),
                )

    def olivier():
        alea = random.Random(91)
        halo(86, 97, 19, 3.6, "#4A3A34", 200)
        # Tronc noueux, torsadé, creusé
        tronc = trace(
            (74, 98),
            (79.6, 95, 79.4, 88, 78.6, 82),
            (77.4, 74, 81, 68, 79.0, 61),
            (77.4, 56, 74.4, 53, 72.4, 50.6),
            (76.8, 51.6, 80.6, 54.6, 83.4, 58.4),
            (84.6, 53.6, 86.6, 49, 88, 46),
            (89, 50.6, 88.6, 56, 90.4, 59.4),
            (93.4, 55.6, 97, 53.4, 101.6, 51.6),
            (98.4, 56.6, 95.4, 61, 94.4, 66),
            (93.4, 73, 96.8, 79, 96.0, 85),
            (95.4, 91, 98.4, 95, 102.6, 98),
            (92, 96.4, 84, 99.6, 74, 98),
        )
        remplir(
            tronc, degrade(74, 0, 100, 0, "#D9BC98", "#A98A72", "#6E5650", "#4A3A40")
        )
        with decoupe(tronc):
            for k in range(17):  # torsades de l'écorce
                x0 = 74.6 + k * 1.6
                axe = lisser(
                    [
                        (x0 + 1.4 - 0.1 * k, 99),
                        (x0 * 0.55 + 38.4, 86),
                        (x0 * 0.5 + 43.4 + 1.6 * math.sin(k), 72),
                        (x0 * 0.7 + 25.6, 60),
                        (x0 * 1.2 - 17.6, 49),
                    ],
                    8,
                )
                remplir(
                    ruban(axe, (0.6, 0.36, 0.44, 0.36, 0.14)),
                    rgba("#3E2E38" if k % 2 else "#F2DEBE", 150),
                )
            for x, y, rx, ry in ((84.4, 84, 2.1, 4.0), (89.6, 71.6, 1.5, 2.6)):
                ovale(x, y, rx * 1.35, ry * 1.2, "#8E6E5E")
                ovale(x, y, rx, ry, "#241A24")
            pelage(
                [(79, 90), (82, 74), (81, 62)],
                3,
                2.2,
                0.2,
                1,
                ("#F7E6C8", "#5E4A4A"),
                0.13,
                3,
                90,
            )
        for pts, w in (
            ([(76, 53), (68, 49.4), (60, 50.6), (54, 54)], (1.1, 0.8, 0.5, 0.2)),
            ([(88, 48), (86, 40), (80, 34)], (1.2, 0.8, 0.25)),
            ([(99, 53), (102, 44), (100, 36)], (1.2, 0.9, 0.3)),
            ([(80, 55.4), (74, 45), (66, 40.6)], (1.0, 0.7, 0.2)),
        ):
            branche(pts, w, "#4A3A40", "#8E7060", "#D9BC98")
        for x, y, r in (
            (82, 40, 4.4),
            (92, 41, 5.4),
            (99, 38, 4.6),
            (74, 43.4, 3.8),
            (87, 34.4, 4.0),
            (97, 48, 4.4),
            (69, 47.6, 2.8),
        ):
            feuillu(
                x,
                y,
                r * 1.2,
                r * 0.8,
                rgba("#3E6450", 235),
                "#6E8E66",
                "#C9D6A4",
                alea,
                0.8,
            )
        for i in range(74 if detail else 34):
            t = i / (74 if detail else 34)
            a = t * 2 * math.pi * 5.3
            d = 0.35 + 0.65 * ((i * 0.618) % 1)
            x, y = 84.6 + 18.4 * d * math.cos(a), 41.4 + 9.4 * d * math.sin(a)
            rameau(
                x,
                y,
                math.degrees(a) + alea.uniform(-50, 50),
                alea.uniform(3.4, 5.4),
                alea,
                1,
            )
        for x, y, a, l in (
            (60, 50.6, 168, 6),
            (56, 53, 140, 5.4),
            (63, 50, 100, 5),
            (67, 41, 190, 6),
            (68, 41.4, 150, 5),
            (54.6, 53.8, 172, 5),
            (65, 49.6, 60, 5),
        ):
            rameau(x, y, a, l, alea, 3)

    # 1.5 -- Souimanga, oiseau national ----------------------------------------

    def souimanga(x, y, e, sens):
        with repere(x, y, e, 0, sens):
            for i in range(3):
                plume(4.2, -1.2, 34 + i * 9, 5.4 - i * 0.6, 0.62, "#14182E")
            corps = trace(
                (-4.4, -5.8),
                (-4.8, -2.6, -2.4, -0.2, 0.8, -0.2),
                (3.2, -0.2, 5.0, -1.0, 5.4, -1.6),
                (4.0, -4.6, 1.2, -6.8, -1.2, -8.2),
            )
            remplir(
                corps,
                degrade(-5, -7, 5, -1, "#2FB8B0", "#1E6AA8", "#2A2A6E", "#14142E"),
            )
            with decoupe(corps):
                plumes(
                    [(-4.2, -6), (-4.4, -3), (-2, -1)],
                    [(0, -6), (1, -3.6), (3.4, -1.4)],
                    5,
                    7,
                    40,
                    1.3,
                    0.42,
                    ("#3FE0C0", "#3A4AC0", "#9A6AE8"),
                )
                halo(-2.8, -2.6, 1.3, 0.9, "#FF9A2E", 230)
            aile = trace(
                (-0.8, -7.6),
                (2.6, -6.6, 5.6, -3.4, 7.0, -0.6),
                (4.0, -0.8, 1.0, -2.2, -0.4, -4.0),
                (-1.4, -5.4, -1.4, -6.8, -0.8, -7.6),
            )
            remplir(aile, degrade(-1, -7, 7, -1, "#2A3A6E", "#14182E", "#3A2A4A"))
            for k in range(4):
                courbe(
                    0.2 + k * 0.6,
                    -5.4 + k * 0.7,
                    3 + k * 0.4,
                    -3.6 + k * 0.6,
                    6 - k * 0.3,
                    -1.0,
                    rgba("#7F8FC8", 170),
                    0.13,
                )
            tete = trace(
                (-6.4, -8.6),
                (-6.4, -10.8, -4.2, -11.6, -2.6, -10.8),
                (-1.0, -9.8, -0.8, -8.0, -1.4, -6.6),
                (-2.8, -5.4, -5.0, -5.6, -5.8, -6.8),
                (-6.2, -7.4, -6.4, -8.0, -6.4, -8.6),
            )
            remplir(
                tete,
                radial(-4.6, -9.8, 4.6, "#6FF6D0", "#1FA89A", "#1E4A8E", "#1A1A44"),
            )
            trait(
                trace(
                    (-6.0, -8.8), (-8.4, -9.8, -10.6, -9.0, -11.8, -6.8), ferme=False
                ),
                "#0E0E1A",
                0.42,
            )
            oeil(-4.6, -8.9, 0.4, "#3A2018")
            for s in (0, 1.3):
                ligne(0.4 + s, -0.4, 0.2 + s, 1.0, "#14141E", 0.26)

    # 1.6 -- Cueillette --------------------------------------------------------

    def tatreez(x, y, l, h, c1, c2):
        """Broderie au point de croix : losanges et étoiles."""
        n = max(2, int(l / 1.0))
        for i in range(n):
            cx = x + (i + 0.5) * l / n
            w = l / n * 0.46
            remplir(
                trace((cx, y), (cx + w, y + h / 2), (cx, y + h), (cx - w, y + h / 2)),
                c1 if i % 2 else c2,
            )
            remplir(
                trace(
                    (cx, y + h * 0.28),
                    (cx + w * 0.45, y + h / 2),
                    (cx, y + h * 0.72),
                    (cx - w * 0.45, y + h / 2),
                ),
                "#FFF3DC",
            )

    def cueilleuse(x, y, e):
        with repere(x, y, e):
            halo(0.4, 0.3, 9, 1.4, "#4A3A34", 190)
            robe = trace(
                (-3.2, -19.6),
                (-4.4, -12, -6.4, -5, -7.0, -0.4),
                (-2.4, 0.8, 3.0, 0.8, 7.0, -0.4),
                (6.2, -5, 4.4, -12, 3.2, -19.6),
            )
            remplir(robe, degrade(-6, 0, 7, 0, "#14101E", "#2A1E2E", "#4A3444"))
            with decoupe(robe):
                remplir(rect(-1.9, -20, 3.8, 21), "#A81E32")
                for j in range(10):
                    tatreez(-1.9, -19.6 + j * 2.0, 3.8, 1.7, "#FFB03E", "#1F7A5A")
                for s in (-1, 1):
                    for j in range(6):
                        px = s * (3.0 + j * 0.34)
                        tatreez(
                            px - 0.9, -14.4 + j * 2.4, 1.8, 1.8, "#D9304A", "#FF8A5A"
                        )
                remplir(rect(-8, -2.6, 16, 3), "#A81E32")
                tatreez(-7.4, -2.4, 14.8, 1.8, "#FFB03E", "#1F7A5A")
                for a in (-3.4, 3.6):
                    courbe(
                        a * 0.6, -15, a * 1.1, -8, a * 1.4, 0, rgba("#000000", 120), 0.3
                    )
            # Plastron et bras levés vers les rameaux
            remplir(
                trace((-2.0, -21.4), (2.0, -21.4), (2.4, -16.0), (-2.4, -16.0)),
                "#A81E32",
            )
            for j in range(3):
                tatreez(-2.0, -21.0 + j * 1.6, 4.0, 1.4, "#FFD04A", "#1F7A5A")
            for pts, c in (
                ([(2.6, -20.4), (6.6, -21.4), (9.2, -26.4)], "#3A2A3A"),
                ([(-2.6, -20.4), (-5.8, -17.2), (-4.4, -12.4)], "#1E1626"),
            ):
                axe = lisser(pts, 7)
                remplir(ruban(axe, (1.5, 1.35, 1.25)), c)
                tatreez(
                    axe[-3][0] - 1.0, axe[-3][1] - 0.6, 2.0, 1.2, "#D9304A", "#FFB03E"
                )
            ovale(9.6, -27.2, 0.72, 0.9, "#D9A078")
            ovale(-4.2, -11.4, 0.72, 0.85, "#D9A078")
            # Panier d'olives
            remplir(
                trace((-8.4, -10.6), (-1.2, -10.6), (-2.0, -6.4), (-7.6, -6.4)),
                degrade(-8, 0, -1, 0, "#8E5A34", "#E2B06E"),
            )
            for i in range(5):
                ligne(
                    -8.2 + 0.1 * i,
                    -10 + i * 0.8,
                    -1.4 - 0.12 * i,
                    -10 + i * 0.8,
                    "#6E4228",
                    0.16,
                )
            for i in range(12):
                ovale(
                    -7.8 + i * 0.56,
                    -10.9 - 0.4 * (i % 3),
                    0.5,
                    0.56,
                    ("#6E8A34", "#3E2A44", "#8EA84A")[i % 3],
                )
            # Visage et voile blanc brodé
            remplir(
                trace(
                    (-3.6, -20.0),
                    (-4.6, -24.6, -3.6, -30.0, 0.4, -30.0),
                    (4.0, -29.8, 4.6, -25, 3.4, -20.6),
                    (1.8, -19.2, -1.6, -19.0, -3.6, -20.0),
                ),
                degrade(-4, 0, 4, 0, "#D9D0D9", "#FFFFFF"),
            )
            ovale(0.7, -25.0, 2.0, 2.55, "#D9A078")
            halo(1.6, -24.4, 1.4, 1.8, "#FFD9B0", 170)
            remplir(
                trace(
                    (-1.5, -26.0),
                    (-0.8, -28.4, 2.4, -28.4, 2.8, -26.0),
                    (1.4, -27.2, -0.2, -27.2, -1.5, -26.0),
                ),
                "#2A1A20",
            )
            remplir(
                trace(
                    (-2.2, -25.0),
                    (-2.2, -29.6, 3.4, -29.6, 3.4, -25.4),
                    (2.8, -28.2, -0.8, -28.4, -1.4, -25.4),
                    (-1.6, -22.6, -0.6, -21.8),
                    (-1.8, -21.4, -2.4, -22.8, -2.2, -25.0),
                ),
                "#FFFFFF",
            )
            trait(
                trace(
                    (-1.5, -25.4), (-0.8, -28.4, 2.8, -28.2, 3.3, -25.6), ferme=False
                ),
                "#D9304A",
                0.24,
            )
            for s in (0.1, 1.7):
                ovale(s, -25.2, 0.24, 0.17, "#1E1216")
                courbe(s - 0.4, -25.9, s, -26.2, s + 0.4, -25.9, "#3A2020", 0.16)
            courbe(0.2, -23.7, 0.9, -23.2, 1.6, -23.8, "#A8443E", 0.24)

    def anemone(x, y, r, pied):
        courbe(x, y, x + 0.8, (y + pied) / 2, x - 0.3, pied, "#5E8A4A", 0.13 * r + 0.1)
        for a in (-150, -30, -90):
            plume(x + 0.1, y + (pied - y) * 0.42, a, r * 0.9, r * 0.17, "#6E9A54")
        corolle(x, y, r, 6, x * 13, "#F2303A", "#A8101E", 0.56, 0.0, 0.78)
        ovale(x, y, r * 0.3, r * 0.25, "#FFF3E4")
        ovale(x, y, r * 0.23, r * 0.19, "#1E1430")
        for k in range(9 if detail else 5):
            a = k * 2 * math.pi / (9 if detail else 5)
            ovale(
                x + r * 0.33 * math.cos(a),
                y + r * 0.27 * math.sin(a),
                r * 0.045,
                r * 0.045,
                "#1E1430",
            )

    def fleurs():
        alea = random.Random(15)
        herbes(
            280,
            (-1, 90, 74, 102),
            3.0,
            ("#6E9A54", "#A9BE6A", "#3E6E48", "#D2D68A"),
            alea,
        )
        for x, y, r in (
            (3.4, 91, 2.3),
            (9.6, 95.6, 2.7),
            (15.4, 91.6, 2.0),
            (20.6, 97.0, 2.6),
            (40, 96.4, 2.6),
            (47, 92.8, 2.2),
            (53.4, 97.4, 2.8),
            (60, 93.4, 2.3),
            (66.4, 97.6, 2.6),
            (0.6, 98.6, 2.3),
        ):
            anemone(x, y, r, 103)

    # 1.7 -- Drapeau -----------------------------------------------------------

    def drapeau():
        l, h = 21.0, 10.5
        with cadre_drapeau(l, h):
            for i, c in enumerate(("#000000", "#FFFFFF", "#009639")):
                painter.fillRect(QRectF(0, i * h / 3, l, h / 3 + 0.05), QColor(c))
            remplir(trace((0, 0), (l / 3, h / 2), (0, h)), "#ED2E38")

    # 1.8 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        volee(((62, 12, 0.7), (58, 14, 0.55), (65.6, 14.6, 0.5)), "#5E6E7A")
        ville_haute()
        dome_du_rocher(37, 57.4)
        ville_basse()
        terrasses()
        olivier()
        cueilleuse(33, 95.4, 1.0)
        fleurs()
        souimanga(60.4, 49.6, 0.92, 1)
        assombrir_bords("#2A1A2A", 95)
        drapeau()
    finally:
        painter.restore()
