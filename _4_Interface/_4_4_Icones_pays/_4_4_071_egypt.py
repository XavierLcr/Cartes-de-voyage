################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.071 – Égypte                                                             #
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


def draw_egypt_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    Fin de journée à Gizeh : les trois pyramides et le Sphinx se dressent
    au-dessus du Nil où glissent les felouques. Un chamelier fait halte, le
    masque d'or de Toutânkhamon veille parmi papyrus et lotus bleus, un ibis
    sacré pêche sur la rive et une frise de hiéroglyphes ferme la scène.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (60.0, 24.0)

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

    def palmier(
        x,
        pied,
        hx,
        hy,
        e,
        graine,
        tons,
        tronc=("#5A3F3E", "#C98F6E"),
        jour="#E8C878",
        noix="#8A5A36",
    ):
        """Cocotier : stipe courbe annelé, palmes retombantes, noix."""
        axe = lisser([(x, pied), (x + (hx - x) * 0.25, (pied + hy) / 2), (hx, hy)], 9)
        remplir(ruban(axe, (0.75 * e, 0.42 * e)), tronc[0])
        remplir(ruban(axe, (0.75 * e, 0.42 * e), -1, -0.2), tronc[1])
        anneaux = QPainterPath()
        for px, py in axe[1::2]:
            anneaux.moveTo(px - 0.5 * e, py)
            anneaux.lineTo(px + 0.5 * e, py + 0.12)
        trait(anneaux, rgba(tronc[0], 170), 0.14)
        alea = random.Random(graine)
        for dx, dy in (
            (-7, 3.4),
            (-7.4, -1),
            (-4.4, -4.4),
            (0.4, -5.4),
            (4.8, -4.2),
            (7.6, -0.6),
            (6.6, 3.8),
            (-3, 5.2),
            (3.4, 5.6),
        ):
            nervure = trace(
                (hx, hy),
                (
                    hx + dx * e * 0.5,
                    hy + min(0, dy) * e - 2.8 * e,
                    hx + dx * e,
                    hy + dy * e,
                ),
                ferme=False,
            )
            couleur = alea.choice(tons)
            n = 15 if detail else 8
            folioles = (QPainterPath(), QPainterPath())
            for i in range(1, n):
                p = nervure.pointAtPercent(i / n)
                for s in (0, 1):
                    folioles[s].moveTo(p)
                    folioles[s].lineTo(
                        p.x() + (2 * s - 1) * 0.8 * e + dx * 0.08 * e,
                        p.y() + 2.1 * e * (1 - i / n * 0.45),
                    )
            trait(folioles[0], couleur, 0.36 * e)
            trait(folioles[1], mix(couleur, jour, 0.4), 0.36 * e)
            trait(nervure, mix(couleur, jour, 0.5), 0.26 * e)
        if noix:
            for ox, oy in ((-0.7, 0.6), (0.6, 0.8), (0, 1.3)):
                ovale(hx + ox * e, hy + oy * e, 0.62 * e, 0.68 * e, noix)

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

    # 1.2 -- Ciel et désert ----------------------------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 62),
            degrade(0, 0, 0, 56, "#1E56A8", "#5E9ED2", "#E2D9C0", "#FFD48E", "#FFB366"),
        )
        halo(*SOLEIL, 54, 40, "#FFF3C4", 240)
        rayons(*SOLEIL, 30, 114, "#FFFFFF", 34)
        ovale(*SOLEIL, 5.6, 5.6, "#FFFFF0")
        alea = random.Random(1922)
        for x, y, l, h in ((38, 9, 9, 2.0), (86, 12, 12, 2.6), (8, 27, 8, 1.8)):
            nuage(x, y, l, h, "#FFFFFF", "#FFE9C0", "#D2B4B4", alea, 26)

    def montgolfiere(x, y, r, c1, c2):
        ballon = trace(
            (x, y - r),
            (x + r * 1.24, y - r, x + r * 1.1, y + r * 0.24),
            (x + r * 0.7, y + r * 0.9, x + r * 0.26, y + r * 1.3),
            (x - r * 0.26, y + r * 1.3),
            (x - r * 0.7, y + r * 0.9, x - r * 1.1, y + r * 0.24),
            (x - r * 1.24, y - r, x, y - r),
        )
        remplir(ballon, c1)
        with decoupe(ballon):
            for k in (-2, 0, 2):
                remplir(
                    trace(
                        (x, y - r),
                        (
                            x + k * r * 0.5 - r * 0.26,
                            y - r * 0.2,
                            x + k * r * 0.12 - r * 0.05,
                            y + r * 1.4,
                        ),
                        (x + k * r * 0.12 + r * 0.05, y + r * 1.4),
                        (x + k * r * 0.5 + r * 0.26, y - r * 0.2, x, y - r),
                    ),
                    c2,
                )
            remplir(
                ballon,
                degrade(
                    x - r,
                    0,
                    x + r,
                    0,
                    rgba("#5E2A5E", 110),
                    rgba("#FFFFFF", 50),
                    rgba("#5E2A5E", 70),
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
                0.08,
            )

    def pyramide(x, base, l, h, graine, revetement=False):
        """Assises de calcaire, face au soleil et face à l'ombre."""
        alea = random.Random(graine)
        arete = x + l * 0.16
        jour = trace((x - l / 2, base), (x, base - h), (arete, base + l * 0.03))
        ombre = trace((arete, base + l * 0.03), (x, base - h), (x + l / 2, base))
        # Soleil à droite de la première, au-dessus des autres : la face large reste claire
        remplir(jour, degrade(x - l / 2, 0, arete, 0, "#E2AE6A", "#F7D08E", "#FFE2A8"))
        remplir(ombre, degrade(x, 0, x + l / 2, 0, "#B9784E", "#8E5648"))
        n = int(h / 0.62)
        for face, c, a in ((jour, "#A86E42", 120), (ombre, "#5E3440", 110)):
            with decoupe(face):
                assises, joints = QPainterPath(), QPainterPath()
                for k in range(1, n):
                    y = base - k * 0.62
                    assises.moveTo(x - l / 2, y)
                    assises.lineTo(x + l / 2, y)
                    if detail:
                        for _ in range(int(l * (1 - k / n) * 0.55)):
                            px = x + (alea.random() - 0.5) * l * (1 - k / n)
                            joints.moveTo(px, y)
                            joints.lineTo(px, y + 0.62)
                trait(assises, rgba(c, a), 0.13)
                trait(joints, rgba(c, a), 0.1)
                for _ in range(nombre(int(l * 1.4))):
                    k = alea.random()
                    px, py = x + (alea.random() - 0.5) * l * k, base - h * (1 - k)
                    remplir(
                        rect(px, py, alea.uniform(0.6, 1.6), 0.6),
                        rgba(alea.choice(("#FFF0C8", "#9A6240")), 110),
                    )
        if revetement:  # parement conservé au sommet de Khéphren
            with decoupe(trace((x - l / 2, base), (x, base - h), (x + l / 2, base))):
                yb = base - h * 0.76
                dents = [
                    (
                        x - l * 0.14 + i * l * 0.028,
                        yb + (0.9 if i % 2 else -0.5) + alea.uniform(-0.3, 0.3),
                    )
                    for i in range(11)
                ]
                coiffe = trace(
                    (x, base - h - 1), (x - l * 0.2, yb), *dents, (x + l * 0.2, yb)
                )
                remplir(
                    coiffe,
                    degrade(x - 2, 0, x + 3.4, 0, "#FFF6DC", "#F2D9AA", "#B98A6E"),
                )
        trait(
            trace((x, base - h), (arete, base + l * 0.03), ferme=False),
            rgba("#FFF0C8", 200),
            0.2,
        )

    def plateau():
        alea = random.Random(5)
        for y, c1, c2, g in (
            (47, "#F2BE7A", "#E2A25E", 1),
            (51, "#F7CE8E", "#D9964E", 2),
        ):
            a = random.Random(g)
            pts = lisser([(-4 + i * 9, y + a.uniform(-1.4, 1.2)) for i in range(13)], 7)
            remplir(
                trace(*pts, (106, 72), (-4, 72)), degrade(0, y - 1, 0, y + 14, c1, c2)
            )
        rides = QPainterPath()
        for _ in range(nombre(150)):
            x, y = alea.uniform(-2, 100), alea.uniform(49, 64)
            rides.moveTo(x, y)
            rides.quadTo(x + 1.6, y - 0.6, x + 3.4, y)
        trait(rides, rgba("#B9743E", 100), 0.17)

    def caravane():
        for k, x in enumerate((66, 69.6, 73.2, 76.8)):
            with repere(x, 52.0, 0.34, 0, 1):
                for px in (-2.4, -1.6, 1.8, 2.6):
                    ligne(px, -4, px, 0, "#5E3430", 0.5)
                remplir(
                    trace(
                        (-3.4, -4),
                        (-3.2, -6.4, 0, -8.4),
                        (3.0, -6.4, 3.4, -4.2),
                        (0, -3.2, -3.4, -4),
                    ),
                    "#7E4A3A",
                )
                courbe(3.0, -5.0, 5.4, -4.6, 5.4, -8.0, "#7E4A3A", 0.95)
                ovale(6.0, -8.2, 1.1, 0.55, "#7E4A3A")
                ovale(
                    0, -9.6, 0.9, 1.6, ("#FFFFFF", "#D9303E", "#2F6AB4", "#FFFFFF")[k]
                )

    # 1.3 -- Grand Sphinx ------------------------------------------------------

    def sphinx(x, base, e):
        clair, moyen, sombre = "#FFE0A8", "#DCA266", "#9A6248"
        with repere(x, base, e):
            halo(2, 0.6, 27, 2.0, "#6E3E30", 170)
            # Corps couché, strates érodées
            corps = trace(
                (-24, 0),
                (-26, -8, -21, -10.6),
                (-14, -12.6, -6, -11.4),
                (-2, -11.4, 1.4, -13.4),
                (7, -13, 8.6, -8),
                (10, -5.4, 11, -4.6),
                (24, -4.4),
                (26.4, -3.6, 26, 0),
            )
            remplir(corps, degrade(0, -13, 0, 0, clair, moyen, sombre))
            with decoupe(corps):
                for k in range(9):
                    y = -12 + k * 1.35
                    courbe(
                        -26,
                        y + 1,
                        -8,
                        y - 0.6 + 0.7 * math.sin(k * 2),
                        12,
                        y + 0.6,
                        rgba("#7E4A3A" if k % 2 else "#FFF3CE", 130),
                        0.5,
                    )
                for k in range(6):
                    ligne(
                        11 + k * 2.4, -4.4, 11 + k * 2.4, 0, rgba("#7E4A3A", 120), 0.2
                    )
                courbe(-20, -2, -16, -9, -9, -3, rgba("#7E4A3A", 150), 0.5)
                ligne(8, -2.3, 26, -2.3, rgba("#7E4A3A", 130), 0.24)
            for k in range(3):
                courbe(
                    24.6 + k * 0.5,
                    -3.8 + k * 0.3,
                    25.6 + k * 0.3,
                    -2.4,
                    25 + k * 0.4,
                    -0.4,
                    "#7E4A3A",
                    0.24,
                )
            # Némès : ailes de la coiffe, bandes
            nemes = trace(
                (-3.6, -10.4),
                (-5.6, -14, -4.8, -18.6),
                (-3.8, -24.4, 2.4, -25.2),
                (8.6, -25.0, 10.0, -19.6),
                (11.2, -14.8, 9.0, -10.8),
                (6.6, -9.6),
                (-0.8, -9.6),
            )
            remplir(nemes, degrade(-5, 0, 11, 0, sombre, moyen, clair))
            with decoupe(nemes):
                for k in range(13):
                    y = -24 + k * 1.15
                    courbe(
                        -7,
                        y + 2.4,
                        2.6,
                        y - 1.0,
                        12,
                        y + 2.0,
                        rgba("#8E5640", 150),
                        0.32,
                    )
            # Visage tourné vers le soleil levant, nez brisé
            visage = trace(
                (-0.8, -20.4),
                (-0.6, -22.4, 3.4, -22.4),
                (7.6, -22.2, 7.8, -20.0),
                (8.0, -15.8, 6.8, -13.4),
                (5.4, -11.4, 3.6, -11.4),
                (1.6, -11.6, 0.2, -13.8),
                (-0.9, -16.4, -0.8, -20.4),
            )
            remplir(visage, degrade(-1, 0, 8, 0, "#B97A52", "#E9B478", "#FFE4B0"))
            with decoupe(visage):
                for s in (1.4, 5.6):
                    courbe(s - 1.1, -19.6, s, -20.4, s + 1.2, -19.5, "#7E4A3A", 0.3)
                    remplir(
                        trace(
                            (s - 1.0, -18.4),
                            (s, -19.2, s + 1.0, -18.4),
                            (s, -17.9, s - 1.0, -18.4),
                        ),
                        "#7E4A3A",
                    )
                remplir(
                    trace((3.0, -18.6), (4.1, -18.6), (4.6, -15.8), (2.6, -15.8)),
                    "#C98A5E",
                )
                ovale(3.6, -15.8, 1.1, 0.46, "#8E5640")
                courbe(2.0, -14.1, 3.6, -13.5, 5.4, -14.2, "#7E4A3A", 0.42)
                for k in range(3):
                    courbe(
                        -1,
                        -21 + k * 3.2,
                        3,
                        -21.6 + k * 3.2,
                        8,
                        -20.8 + k * 3.2,
                        rgba("#8E5640", 70),
                        0.24,
                    )
            for s in (-1.4, 8.3):
                ovale(s, -17.4, 0.7, 1.4, "#C98A5E")

    # 1.4 -- Nil, felouques et palmeraie ---------------------------------------

    def nil():
        alea = random.Random(30)
        remplir(
            trace(
                (-1, 66), (30, 64.4, 60, 66), (84, 67, 101, 65), (101, 102), (-1, 102)
            ),
            degrade(
                0, 65, 0, 98, "#FFDFA0", "#6EC0C4", "#1F8EB4", "#125E94", "#0C3E70"
            ),
        )
        vagues(66.6, 92, ("#FFF6D8", "#9CDCD9", "#0F5488"), alea, 250)
        reflets(SOLEIL[0], 66.4, 88, ("#FFFFEE", "#FFEFB0", "#FFD48A"), alea, 110, 9)

    def rive():
        alea = random.Random(9)
        for i in range(27):
            x = -2 + i * 4.0
            feuillu(
                x,
                65.0 + alea.uniform(-0.3, 0.5),
                2.3,
                alea.uniform(1.0, 2.0),
                "#2E6A44",
                "#5E9E4A",
                "#C2D26A",
                alea,
                0.5,
            )
        for x, h, e in (
            (2, 14, 0.8),
            (6.4, 10.6, 0.66),
            (62, 9.4, 0.58),
            (65.4, 12, 0.66),
            (91, 11, 0.66),
            (95.6, 15, 0.82),
            (99.4, 11, 0.7),
        ):
            palmier(
                x,
                65.6,
                x + alea.uniform(-1.4, 1.4),
                65.6 - h,
                e,
                int(x * 3),
                ("#1F5E44", "#3E8E4A", "#9CC45A", "#F2E08A"),
                "#6E4A3E",
                "#E2AE7A",
            )

    def felouque(x, y, e, sens):
        with repere(x, y, e, 0, sens):
            halo(0, 0.8, 9, 0.8, "#0C3E70", 160)
            for k in range(6):
                ligne(
                    -1.8 + alea_fel(k),
                    1.6 + k * 0.7,
                    3.4 + alea_fel(k + 3),
                    1.6 + k * 0.7,
                    rgba("#FFF9E4", 150 - 20 * k),
                    0.34,
                )
            ligne(-0.8, 0, -1.4, -10.4, "#6E4430", 0.4)
            ligne(-6.4, -5.0, 5.6, -21.6, "#8E5E3E", 0.32)
            voile = trace(
                (-6.2, -5.2),
                (1.6, -12.4, 5.4, -21.4),
                (8.4, -11.4, 7.0, -1.8),
                (0.6, -2.0, -6.2, -5.2),
            )
            remplir(voile, degrade(-5, 0, 8, 0, "#E2CDB4", "#FFFBEC", "#FFFFFF"))
            with decoupe(voile):
                for k in range(5):
                    courbe(
                        5.4 - 0.6 * k,
                        -21 + 0.8 * k,
                        5.6 - 1.4 * k,
                        -10,
                        5.0 - 2.0 * k,
                        -1.8,
                        rgba("#B9A08E", 130),
                        0.17,
                    )
            coque = trace(
                (-7.6, -1.8),
                (-2, -0.4, 4, -0.6),
                (6.6, -0.8, 8.6, -2.2),
                (7.8, 0.6, 5.4, 1.2),
                (-1, 1.5, -5.4, 1.0),
                (-7.2, 0.2, -7.6, -1.8),
            )
            remplir(coque, degrade(0, -2, 0, 1.4, "#FFFFFF", "#D9E2E6", "#4E7E9E"))
            courbe(-7.2, -0.9, 0, 0.5, 8.2, -1.2, "#2F8E9E", 0.42)
            for px, c in ((-4.0, "#FFFFFF"), (2.4, "#3E7EB4")):
                ovale(px, -2.9, 0.5, 0.6, "#9A6244")
                remplir(
                    trace(
                        (px - 0.7, -0.6),
                        (px - 0.6, -2.4),
                        (px + 0.6, -2.4),
                        (px + 0.7, -0.6),
                    ),
                    c,
                )

    def alea_fel(k):
        return math.sin(k * 2.3) * 1.2

    # 1.5 -- Chamelier ---------------------------------------------------------

    def chameau(x, y, e, sens):
        clair, moyen, sombre = "#F2CE94", "#CF9A60", "#8E5A42"
        with repere(x, y, e, 0, sens):
            halo(0, 0.4, 13, 1.4, "#5E3430", 190)
            for pts, c in (
                ([(-6.4, -13), (-5.4, -7.4), (-6.6, 0)], sombre),
                ([(6.2, -13), (5.2, -7.4), (6.0, 0)], sombre),
                ([(-8.6, -13), (-9.0, -7.0), (-8.6, 0)], moyen),
                ([(8.6, -13), (8.2, -7), (9.2, 0)], moyen),
            ):
                jambe = lisser(pts, 6)
                remplir(
                    ruban(jambe, (2.9, 1.5, 1.2)),
                    degrade(
                        pts[0][0] - 1.4,
                        0,
                        pts[0][0] + 1.4,
                        0,
                        mix(c, "#FFF0CE", 0.35),
                        c,
                    ),
                )
                ovale(pts[1][0], pts[1][1], 1.0, 0.95, c)
                ovale(pts[2][0] - 0.3, 0.1, 1.4, 0.6, c)
            corps = trace(
                (-11, -14),
                (-11.6, -18.6, -7.4, -19.4),
                (-4.6, -19.4, -2.4, -25.4),
                (0, -28.0, 2.6, -25.4),
                (5.0, -19.6, 8.4, -19.4),
                (11.8, -18.4, 11.2, -13.6),
                (9.6, -10.4, 5.4, -11.4),
                (0, -9.4, -6.4, -10.8),
                (-10, -10.6, -11, -14),
            )
            remplir(corps, degrade(-4, -27, 3, -10, "#FFE9BC", clair, moyen, sombre))
            cou = lisser(
                [(-7.0, -15.6), (-13.4, -14.4), (-16.4, -20.6), (-15.6, -26.6)], 9
            )
            remplir(
                ruban(cou, (7.0, 4.4, 2.7, 2.2)),
                degrade(-17, -22, -9, -14, "#FFE9BC", clair, moyen),
            )
            pelage(
                [(-11, -14), (-14.6, -16), (-15.8, -23)],
                1.8,
                1.2,
                0.3,
                1,
                ("#FFF0CE", sombre),
                0.16,
                4,
                70,
            )
            tete = trace(
                (-14.4, -28.6),
                (-15.6, -30.0, -17.4, -29.4),
                (-19.8, -28.6, -22.0, -27.2),
                (-22.8, -25.8, -21.4, -25.2),
                (-19.0, -24.6, -17.0, -25.0),
                (-14.4, -25.4, -14.4, -28.6),
            )
            remplir(tete, degrade(-20, -29, -15, -25, "#FFE9BC", clair, moyen))
            remplir(
                trace((-14.8, -28.8), (-13.6, -30.4, -13.0, -29.2), (-13.8, -28.2)),
                moyen,
            )
            ovale(-17.6, -27.6, 0.55, 0.5, "#1E1218")
            ovale(-17.75, -27.75, 0.17, 0.17, "#FFFFFF")
            courbe(-18.4, -28.2, -17.6, -28.6, -16.8, -28.0, "#5E3A2E", 0.24)
            courbe(-22.0, -26.0, -20.4, -26.2, -19.0, -26.0, "#5E3A2E", 0.2)
            ovale(-21.6, -26.8, 0.24, 0.17, "#5E3A2E")
            trait(
                trace((-19.4, -28.6), (-19.0, -26.6, -19.2, -24.9), ferme=False),
                "#D9303E",
                0.36,
            )
            trait(
                trace((-19.0, -26.8), (-16.6, -26.2, -14.4, -27.6), ferme=False),
                "#D9303E",
                0.36,
            )
            for k in range(5):
                ovale(
                    -16.9 + k * 0.62,
                    -25.0 + 0.36 * k * (1 if k < 3 else 0.7),
                    0.34,
                    0.34,
                    ("#FFD23E", "#2FA0C4", "#E2307A")[k % 3],
                )
            courbe(11.0, -16, 13.4, -13.4, 12.4, -9.4, moyen, 0.6)
            for k in range(4):
                courbe(
                    12.4, -9.8, 12.2 + k * 0.2, -8.6, 11.9 + k * 0.4, -7.4, sombre, 0.26
                )
            # Tapis de selle, glands et cavalier
            tapis = trace(
                (-6.4, -20.4),
                (-3.4, -24.4, 0, -26.8),
                (3.6, -24.4, 6.4, -20.4),
                (7.4, -14.4),
                (0, -12.4, -7.4, -14.4),
            )
            remplir(tapis, "#B91E3A")
            with decoupe(tapis):
                for k, c in enumerate(
                    ("#FFC83E", "#1F6EA0", "#FFF3D6", "#2E8E5E", "#FFC83E")
                ):
                    courbe(
                        -8,
                        -21.4 + k * 1.7,
                        0,
                        -20.0 + k * 1.7,
                        8,
                        -21.4 + k * 1.7,
                        c,
                        0.62,
                    )
                for k in range(9):
                    px = -6 + k * 1.5
                    remplir(
                        trace(
                            (px, -17.6),
                            (px + 0.6, -16.8),
                            (px, -16.0),
                            (px - 0.6, -16.8),
                        ),
                        "#FFF3D6",
                    )
            for k in range(12):
                px = -7 + k * 1.27
                py = -14.2 + 1.3 * math.sin(math.pi * k / 11)
                ligne(
                    px, py, px, py + 1.5, ("#FFC83E", "#E2307A", "#2FA0C4")[k % 3], 0.4
                )
            remplir(
                trace(
                    (-3.8, -22.0),
                    (-3.4, -33.6, -1.4, -34.6),
                    (1.4, -34.8, 3.0, -33.0),
                    (4.6, -27, 4.8, -20.6),
                    (0.4, -19.4, -3.8, -22.0),
                ),
                degrade(-4, 0, 5, 0, "#FFFFFF", "#E9F0F6", "#9CB4CE"),
            )
            for k in range(4):
                courbe(
                    -1.8 + k * 1.3,
                    -32.6,
                    -2.2 + k * 1.6,
                    -27,
                    -2.6 + k * 1.9,
                    -21,
                    rgba("#7E9ABC", 150),
                    0.24,
                )
            remplir(
                ruban(
                    lisser([(-2.2, -32), (-5.0, -28.6), (-7.4, -27.4)], 6),
                    (1.7, 1.5, 1.2),
                ),
                "#F7FAFC",
            )
            ovale(-7.9, -27.2, 0.7, 0.65, "#8E5A3E")
            courbe(-8.0, -27.0, -13, -23.4, -19.0, -25.4, "#8E3A34", 0.17)
            ovale(-0.4, -36.8, 1.6, 1.85, "#9A6244")
            turban = trace(
                (-2.4, -37.2),
                (-3.0, -40.0, -0.2, -40.2),
                (2.6, -40.0, 2.0, -37.2),
                (1.0, -38.2, -1.0, -38.2),
                (-1.8, -38.0, -2.4, -37.2),
            )
            remplir(turban, degrade(-3, 0, 2, 0, "#FFFFFF", "#D9E2EC"))
            courbe(-2.4, -38.2, -0.2, -39.6, 2.0, -38.6, "#A9BCD2", 0.24)
            remplir(
                trace((1.4, -38.4), (3.4, -36.2, 2.8, -33.0), (1.6, -34.0, 1.4, -36.4)),
                "#EDF2F7",
            )
            ovale(-1.1, -36.9, 0.22, 0.17, "#1A1014")
            remplir(
                trace(
                    (-1.7, -35.8),
                    (-0.4, -34.6, 0.9, -35.8),
                    (0.6, -34.8, -0.4, -34.4),
                    (-1.4, -34.8, -1.7, -35.8),
                ),
                "#3A2420",
            )

    # 1.6 -- Masque de Toutânkhamon --------------------------------------------

    def masque(x, y, e):
        """Or battu, lapis-lazuli, vautour et cobra au front, barbe tressée."""
        or1, or2, or3, lapis = "#FFF3A8", "#F2BE3E", "#B9761E", "#1F3E9E"
        with repere(x, y, e):
            halo(0, 2, 22, 24, "#FFE08A", 90)
            halo(0, 22, 19, 2.6, "#1A1030", 200)

            def bandes(contour, trace_bande, n):
                remplir(contour, degrade(-16, 0, 16, 0, or3, or2, or1, or2, or3))
                with decoupe(contour):
                    for k in range(n):
                        trait(trace_bande(k), lapis, 0.85)
                        trait(trace_bande(k), rgba("#7EA4F2", 130), 0.17)

            for s in (-1, 1):  # lappets et ailes du némès
                aile = trace(
                    (s * 6.0, -17.0),
                    (s * 14.4, -12.4, s * 15.6, 1.4),
                    (s * 15.4, 5.0, s * 12.6, 6.4),
                    (s * 8, 7, s * 6.0, 4.0),
                )
                bandes(
                    aile,
                    lambda k, s=s: trace(
                        (s * 4.4, -15.0 + k * 2.0),
                        (s * 11.4, -15.4 + k * 2.1, s * 17, -7.6 + k * 1.9),
                        ferme=False,
                    ),
                    11,
                )
                trait(aile, or3, 0.24)
                pan = trace(
                    (s * 6.4, 4.0), (s * 12.0, 6.0), (s * 9.8, 20.4), (s * 4.6, 20.4)
                )
                bandes(
                    pan,
                    lambda k, s=s: trace(
                        (s * 3.6, 5.6 + k * 1.75),
                        (s * 8, 6.2 + k * 1.75, s * 13, 5.4 + k * 1.75),
                        ferme=False,
                    ),
                    9,
                )
                trait(pan, or3, 0.24)
            # Collier ousekh
            collier = trace(
                (-7.4, 11.0), (0, 15.4, 7.4, 11.0), (10.4, 20.6), (0, 24.6, -10.4, 20.6)
            )
            remplir(collier, or2)
            with decoupe(collier):
                for k, c in enumerate(
                    ("#1F3E9E", "#2FA08E", "#D94A3A", "#1F3E9E", "#38A8C4", "#FFF3A8")
                ):
                    courbe(
                        -12,
                        11.6 + k * 1.7,
                        0,
                        16.4 + k * 1.75,
                        12,
                        11.6 + k * 1.7,
                        c,
                        1.05,
                    )
                    if detail:
                        for i in range(17):
                            t = i / 16
                            px = -11 + 22 * t
                            py = 11.6 + k * 1.7 + 4 * t * (1 - t) * 2.4
                            ligne(px, py - 0.5, px, py + 0.5, rgba(or1, 200), 0.14)
            # Calotte et bandeau
            calotte = trace(
                (-9.0, -7.0),
                (-9.4, -18.6, 0, -19.4),
                (9.4, -18.6, 9.0, -7.0),
                (6.6, -10.4, 0, -10.8),
                (-6.6, -10.4, -9.0, -7.0),
            )
            bandes(
                calotte,
                lambda k: trace(
                    (-10, -11.0 - k * 1.55),
                    (0, -14.0 - k * 1.7, 10, -11.0 - k * 1.55),
                    ferme=False,
                ),
                6,
            )
            # Visage
            visage = trace(
                (-8.4, -6.0),
                (-8.4, -11.0, 0, -11.2),
                (8.4, -11.0, 8.4, -6.0),
                (8.8, 2.0, 5.8, 7.0),
                (3.4, 10.8, 0, 10.9),
                (-3.4, 10.8, -5.8, 7.0),
                (-8.8, 2.0, -8.4, -6.0),
            )
            remplir(
                visage,
                radial(2.4, -4.0, 15, "#FFFBD0", "#FFDB6E", "#EDB23A", "#A8641E"),
            )
            remplir(
                trace(
                    (-8.6, -7.0),
                    (-7.0, -11.4, 0, -11.5),
                    (7.0, -11.4, 8.6, -7.0),
                    (6.4, -10.0, 0, -10.2),
                    (-6.4, -10.0, -8.6, -7.0),
                ),
                degrade(-8, 0, 8, 0, or3, or1, or3),
            )
            for s in (-1, 1):
                oreille = trace(
                    (s * 8.2, -4.6),
                    (s * 11.0, -6.6, s * 11.0, -2.6),
                    (s * 10.8, 1.6, s * 8.8, 2.0),
                )
                remplir(oreille, degrade(s * 8, 0, s * 11, 0, "#EDB23A", or1))
                courbe(s * 9.0, -3.8, s * 10.6, -4.4, s * 9.6, 0, or3, 0.32)
                ovale(s * 9.4, 1.1, 0.4, 0.4, "#5E3414")
                # Yeux d'obsidienne, fards de lapis
                trait(
                    trace((s * 1.7, -5.6), (s * 4.0, -7.4, s * 7.6, -5.4), ferme=False),
                    lapis,
                    0.85,
                )
                trait(
                    trace((s * 5.6, -2.7), (s * 7.4, -2.8, s * 8.6, -3.4), ferme=False),
                    lapis,
                    0.75,
                )
                amande = trace(
                    (s * 1.4, -2.4),
                    (s * 3.6, -5.0, s * 6.4, -2.7),
                    (s * 3.8, -1.2, s * 1.4, -2.4),
                )
                remplir(amande, "#FFFDF4")
                trait(amande, lapis, 0.62)
                ovale(s * 3.8, -2.95, 1.08, 1.08, "#120C18")
                ovale(s * 3.8 - 0.3, -3.3, 0.27, 0.27, "#FFFFFF")
                halo(s * 5.4, 2.2, 2.2, 2.0, "#FFFFFF", 90)
            remplir(
                trace(
                    (-0.75, -4.0),
                    (0.75, -4.0),
                    (1.0, 0.8),
                    (1.9, 2.4),
                    (0, 3.5, -1.9, 2.4),
                    (-1.0, 0.8),
                ),
                degrade(-1.8, 0, 1.8, 0, "#D2922E", "#FFF3A8", "#C98426"),
            )
            for s in (-0.8, 0.8):
                ovale(s, 2.7, 0.36, 0.22, "#8E5218")
            remplir(
                trace(
                    (-2.7, 5.7),
                    (-1.0, 4.6, 0, 5.1),
                    (1.0, 4.6, 2.7, 5.7),
                    (0, 8.0, -2.7, 5.7),
                ),
                degrade(0, 4.8, 0, 7.4, "#E2A030", "#FFE99A", "#C98426"),
            )
            courbe(-2.8, 5.7, 0, 6.3, 2.8, 5.7, "#8E5218", 0.26)
            # Barbe postiche
            barbe = trace((-1.4, 10.6), (1.4, 10.6), (2.0, 20.4), (0, 22.0, -2.0, 20.4))
            remplir(barbe, degrade(-2, 0, 2, 0, or3, or1, or3))
            with decoupe(barbe):
                for k in range(8):
                    trait(
                        trace(
                            (-2.4, 11.2 + k * 1.3),
                            (0, 12.4 + k * 1.3),
                            (2.4, 11.2 + k * 1.3),
                            ferme=False,
                        ),
                        lapis,
                        0.5,
                    )
            # Nekhbet et Ouadjet
            remplir(
                ruban(
                    lisser(
                        [(-1.4, -11.0), (-1.9, -13.6), (-2.7, -15.6), (-1.7, -16.7)], 7
                    ),
                    (1.3, 1.2, 1.0, 0.8),
                ),
                degrade(-3, 0, -1, 0, or1, or3),
            )
            remplir(
                trace(
                    (-2.2, -17.2),
                    (-1.0, -17.3, -0.5, -16.0),
                    (-1.2, -16.4, -2.0, -16.2),
                ),
                "#3A4AA8",
            )
            cobra = trace(
                (0.4, -11.0),
                (0.2, -14, 0.8, -15.6),
                (0.6, -18.0, 1.9, -18.2),
                (3.3, -18.0, 3.1, -15.6),
                (3.6, -13.4, 2.4, -11.0),
            )
            remplir(cobra, degrade(0.3, 0, 3.3, 0, or2, or1, or3))
            for k, c in enumerate((lapis, "#D94A3A", lapis)):
                ligne(1.0, -15.0 + k * 1.1, 2.8, -15.0 + k * 1.1, c, 0.42)
            for s in (1.45, 2.35):
                ovale(s, -17.2, 0.2, 0.2, "#120C18")

    # 1.7 -- Rive au premier plan ----------------------------------------------

    def papyrus(x, base, h, penche, e):
        trait(
            trace(
                (x, base),
                (x + penche * 0.3, base - h * 0.6, x + penche, base - h),
                ferme=False,
            ),
            "#4E8E4A",
            0.5 * e,
        )
        trait(
            trace(
                (x - 0.1, base),
                (x + penche * 0.3 - 0.1, base - h * 0.6, x + penche - 0.1, base - h),
                ferme=False,
            ),
            "#A9D46A",
            0.16 * e,
        )
        rais = QPainterPath()
        for k in range(27 if detail else 15):
            a = math.radians(-176 + 172 * k / (26 if detail else 14))
            l = 4.6 * e * (0.86 + 0.14 * math.sin(k * 2.1))
            px, py = x + penche, base - h
            rais.moveTo(px, py)
            rais.quadTo(
                px + l * 0.6 * math.cos(a),
                py + l * 0.75 * math.sin(a),
                px + l * math.cos(a),
                py + l * math.sin(a) + 0.7 * e,
            )
            if k % 2:
                ovale(
                    px + l * math.cos(a),
                    py + l * math.sin(a) + 0.7 * e,
                    0.24 * e,
                    0.24 * e,
                    "#D9A84A",
                )
        trait(rais, "#7EB04A", 0.24 * e)

    def lotus(x, y, r):
        halo(x, y + r * 0.4, r * 1.5, r * 0.5, "#0C2E58", 150)
        for k, (l, c) in enumerate(
            ((1.25, "#3E6AD9"), (1.1, "#6E9AF2"), (0.85, "#A9C9FF"))
        ):
            n = 7 - k
            for i in range(n):
                a = -166 + 152 * i / (n - 1)
                plume(x, y, a, r * l, r * 0.34, c, rgba("#FFFFFF", 150))
        for i in range(7):
            a = math.radians(-150 + 20 * i)
            ligne(
                x,
                y - 0.1,
                x + r * 0.42 * math.cos(a),
                y + r * 0.42 * math.sin(a),
                "#FFD23E",
                0.16 * r,
            )

    def nenuphar(x, y, rx):
        ovale(x, y + 0.2, rx, rx * 0.3, "#1F5E48")
        ovale(x, y, rx, rx * 0.28, degrade(x - rx, 0, x + rx, 0, "#8ECC5A", "#3E9450"))
        remplir(
            trace(
                (x, y), (x + rx * 1.05, y + rx * 0.02), (x + rx * 0.9, y + rx * 0.18)
            ),
            "#15608E",
        )
        for k in range(5):
            a = 0.7 + k * 1.05
            ligne(
                x,
                y,
                x + rx * 0.86 * math.cos(a),
                y + rx * 0.24 * math.sin(a),
                rgba("#E2F7B0", 130),
                0.13,
            )

    def ibis(x, y, e, sens):
        with repere(x, y, e, 0, sens):
            for px in (-0.8, 1.2):
                ligne(px, -4.6, px + 0.3, 1.4, "#2A2030", 0.42)
            for i in range(5):
                plume(
                    4.6,
                    -7.0 + 0.2 * i,
                    26 + 12 * i,
                    4.6,
                    0.9,
                    ("#14121E", "#3A3A5A")[i % 2],
                )
            corps = trace(
                (-4.4, -9.2),
                (-4.4, -5.6, -0.6, -4.4),
                (3.4, -4.0, 6.0, -6.0),
                (4.0, -9.4, -0.4, -11.0),
                (-3.4, -11.6, -4.4, -9.2),
            )
            remplir(corps, degrade(0, -11, 0, -4, "#FFFFFF", "#F2F4FA", "#B9C2D9"))
            for k in range(4):
                courbe(
                    -1.8 + k,
                    -9.8 + 0.5 * k,
                    1.4 + k * 0.7,
                    -8.4 + 0.4 * k,
                    4.6,
                    -6.4 + 0.2 * k,
                    "#B9C2D9",
                    0.2,
                )
            cou = lisser([(-3.4, -9.6), (-6.2, -12.4), (-5.4, -15.6), (-7.0, -17.6)], 7)
            remplir(ruban(cou, (2.4, 1.3, 1.1, 1.3)), "#1A1624")
            ovale(-7.3, -17.8, 1.15, 0.95, "#1A1624")
            trait(
                trace((-8.2, -17.9), (-11.6, -17.4, -13.0, -13.4), ferme=False),
                "#1A1624",
                0.62,
            )
            ovale(-7.6, -18.0, 0.2, 0.2, "#FFFFFF")

    def berge():
        alea = random.Random(44)
        sol = trace(
            (-2, 80),
            (10, 78, 26, 80),
            (40, 82, 49, 87),
            (54, 90, 58, 95),
            (58, 102),
            (-2, 102),
        )
        remplir(sol, degrade(0, 79, 0, 97, "#F2C27A", "#D29A58", "#8E5E44"))
        herbes(150, (-1, 80, 52, 94), 2.0, ("#A9BE5A", "#6E9E4A", "#E2D27E"), alea)
        remplir(
            trace((64, 93), (80, 88, 102, 90), (102, 102), (62, 102)),
            degrade(0, 88, 0, 98, "#8EAE54", "#3E7A48"),
        )

    def frise():
        """Hiéroglyphes peints : oiseaux, œil, ankh, scarabée, eau, vase."""
        remplir(rect(-1, 94.0, 102, 8), degrade(0, 94, 0, 101, "#FFEBC0", "#E9C48A"))
        for y in (94.0, 99.4):
            remplir(rect(-1, y, 102, 0.62), "#1F3E9E")
            for i in range(52):
                remplir(
                    rect(i * 2 - 1, y + 0.14, 0.9, 0.34),
                    ("#FFC83E", "#D94A3A", "#2FA08E")[i % 3],
                )
        for i in range(17):
            x = 2.4 + i * 6.0
            y = 97.0
            c = ("#1F3E9E", "#B9382A", "#1F7A6A", "#3A2A24")[i % 4]
            k = i % 6
            if k == 0:  # ankh
                trait(
                    trace(
                        (x, y), (x - 1.3, y - 2.4, x, y - 2.4), (x + 1.3, y - 2.4, x, y)
                    ),
                    c,
                    0.46,
                )
                ligne(x, y, x, y + 2.0, c, 0.5)
                ligne(x - 1.1, y + 0.2, x + 1.1, y + 0.2, c, 0.5)
            elif k == 1:  # oudjat
                courbe(x - 2.0, y - 1.3, x, y - 2.4, x + 2.0, y - 1.2, c, 0.42)
                trait(
                    trace(
                        (x - 1.8, y - 0.2),
                        (x, y - 1.6, x + 1.8, y - 0.2),
                        (x, y + 0.8, x - 1.8, y - 0.2),
                    ),
                    c,
                    0.36,
                )
                ovale(x, y - 0.35, 0.56, 0.56, c)
                courbe(x + 0.2, y + 0.4, x + 0.6, y + 2.2, x - 1.3, y + 1.9, c, 0.36)
                ligne(x - 0.9, y + 0.3, x - 1.0, y + 1.6, c, 0.36)
            elif k == 2:  # oiseau
                remplir(
                    trace(
                        (x - 1.7, y - 1.7),
                        (x - 0.8, y - 2.4, x - 0.3, y - 1.4),
                        (x + 1.2, y - 0.6, x + 2.1, y + 1.3),
                        (x + 0.4, y + 0.9, x - 0.7, y + 0.6),
                        (x - 1.4, y - 0.2, x - 1.1, y - 1.1),
                    ),
                    c,
                )
                for d in (-0.2, 0.5):
                    ligne(x + d, y + 0.6, x + d, y + 1.9, c, 0.24)
                ovale(x - 1.0, y - 1.7, 0.15, 0.15, "#FFEBC0")
            elif k == 3:  # eau
                for j in range(3):
                    trait(
                        trace(
                            *[
                                (
                                    x - 2 + 0.5 * m,
                                    y - 1.4 + 1.4 * j + (0.4 if m % 2 else -0.4),
                                )
                                for m in range(9)
                            ],
                            ferme=False
                        ),
                        c,
                        0.34,
                    )
            elif k == 4:  # scarabée
                ovale(x, y + 0.3, 1.15, 1.45, c)
                ovale(x, y - 1.3, 0.75, 0.5, c)
                ligne(x, y - 0.8, x, y + 1.7, "#FFEBC0", 0.17)
                for s in (-1, 1):
                    for a in (-0.7, 0.3, 1.2):
                        courbe(
                            x + s,
                            y + a,
                            x + s * 1.7,
                            y + a - 0.4,
                            x + s * 1.9,
                            y + a + 0.3,
                            c,
                            0.26,
                        )
            else:  # roseau et pain
                remplir(
                    trace(
                        (x - 1.3, y + 1.9),
                        (x - 1.8, y - 1.0, x - 0.8, y - 2.3),
                        (x - 0.4, y - 0.6, x - 0.9, y + 1.9),
                    ),
                    c,
                )
                remplir(
                    trace(
                        (x + 0.1, y + 1.7),
                        (x + 0.1, y + 0.2, x + 1.1, y + 0.2),
                        (x + 2.1, y + 0.2, x + 2.1, y + 1.7),
                    ),
                    c,
                )
                ovale(x + 1.1, y - 1.2, 0.8, 0.8, c)

    # 1.8 -- Drapeau -----------------------------------------------------------

    def drapeau():
        l, h = 19.5, 13.0
        with cadre_drapeau(l, h):
            for i, c in enumerate(("#CE1126", "#FFFFFF", "#000000")):
                painter.fillRect(QRectF(0, i * h / 3, l, h / 3 + 0.05), QColor(c))
            # Aigle de Saladin
            painter.translate(l / 2, h / 2)
            ocre = "#C09300"
            for s in (-1, 1):
                for k in range(5):
                    remplir(
                        trace(
                            (s * (0.5 + 0.2 * k), -1.0 - 0.06 * k),
                            (s * (0.72 + 0.2 * k), -1.2 - 0.05 * k),
                            (s * (0.66 + 0.18 * k), 1.0 - 0.02 * k),
                            (s * (0.5 + 0.17 * k), 1.0),
                        ),
                        ocre,
                    )
            remplir(
                trace((-0.5, -1.1), (0.5, -1.1), (0.55, 0.7), (0, 1.2), (-0.55, 0.7)),
                ocre,
            )
            for k, c in enumerate(("#CE1126", "#FFFFFF", "#1A1A1A")):
                remplir(rect(-0.3 + k * 0.2, -0.6, 0.2, 1.1), c)
            ovale(0, -1.5, 0.42, 0.42, ocre)
            remplir(trace((-0.3, -1.6), (-0.8, -1.45), (-0.3, -1.3)), ocre)
            remplir(
                trace((-1.2, 1.3), (0, 1.6, 1.2, 1.3), (1.2, 1.8), (0, 2.1, -1.2, 1.8)),
                ocre,
            )

    # 1.9 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        montgolfiere(80, 22, 2.6, "#E2443A", "#FFD23E")
        montgolfiere(90, 29, 1.7, "#2F8EC4", "#FFFFFF")
        montgolfiere(47, 21, 1.5, "#F2A02E", "#8E3AA0")
        plateau()
        pyramide(88, 53, 23, 15, 3)
        pyramide(60, 52, 38, 25.6, 2, True)
        pyramide(27, 53, 45, 28.6, 1)
        caravane()
        volee(((70, 20, 0.6), (73, 18.8, 0.5), (67.4, 19, 0.45)), "#6E4A5E")
        sphinx(38, 62.6, 0.82)
        rive()
        nil()
        felouque(59, 73.4, 0.66, 1)
        felouque(47, 69.4, 0.4, -1)
        berge()
        papyrus(97, 95, 21, 1.4, 1.1)
        papyrus(94, 95, 26, -0.8, 1.2)
        papyrus(99.6, 95, 15, 1.0, 1.0)
        papyrus(68, 95, 14, -1.6, 0.9)
        papyrus(65.6, 95, 9, -1.0, 0.8)
        chameau(24, 90.8, 0.98, 1)
        ibis(51, 89, 0.86, -1)
        nenuphar(59.4, 91.6, 3.0)
        lotus(60, 90.6, 2.3)
        masque(81, 72.6, 0.94)
        frise()
        assombrir_bords("#2E143E", 95)
        drapeau()
    finally:
        painter.restore()
