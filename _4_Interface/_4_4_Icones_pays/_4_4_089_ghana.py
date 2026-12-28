################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.089 – Ghana                                                              #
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


def draw_ghana_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    La légende du kente : deux amis de Bonwire auraient appris à tisser en regardant
    l'araignée Ananse, la plus rusée des contes ashanti. Sa toile donne ses couleurs à la
    longue bande qui file du métier ; derrière, la porte de l'Étoile noire et les pirogues
    de l'Atlantique ; la frise est imprimée de symboles adinkra.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (35.0, 37.0)
    KENTE = ("#FFC61E", "#0E8E4E", "#D81E2E", "#1A1622", "#FF8A1E", "#1E4EB2")

    # 1.1 -- Outils ------------------------------------------------------------

    def nombre(n):
        """Nombre d'éléments de texture, adapté à la taille."""
        return max(4, int(n * densite))

    def rgba(couleur, alpha=255):
        q = QColor(couleur)
        q.setAlpha(max(0, min(255, int(alpha))))
        return q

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

    # 1.2 -- Ciel d'or et océan ------------------------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 56),
            degrade(0, 0, 0, 54, "#E2562E", "#F6923E", "#FFC65E", "#FFE89E", "#FFF6CE"),
        )
        halo(*SOLEIL, 48, 36, "#FFF6B8", 235)
        rayons(*SOLEIL, 34, 130, "#FFFBD2", 80)
        ovale(*SOLEIL, 11.0, 11.0, "#FFFBE2")
        alea = random.Random(1957)
        for x, y, l, h in ((58, 9.4, 10, 1.4), (90, 14.0, 9, 1.4), (70, 22.4, 6, 0.8)):
            nuage(x, y, l, h, "#FFF6DC", "#FFD29E", "#E28A5E", alea, 26)
        volee(((62, 29.0, 0.6), (66, 27.4, 0.5), (59, 31.4, 0.46)), "#A8523E")

    def ocean():
        alea = random.Random(6)
        remplir(
            rect(-1, 51.0, 102, 12),
            degrade(0, 51, 0, 62, "#FFE8A8", "#6EC2C2", "#2E8EB2"),
        )
        vagues(51.6, 62, ("#FFFFFF", "#FFF2C2", "#1E7EA2"), alea, 130)
        for x, y, e, s, c in (
            (57.8, 58.4, 0.62, 1, "#D81E2E"),
            (10.6, 56.0, 0.5, 1, "#1E4EB2"),
        ):
            pirogue(x, y, e, s, c)

    def pirogue(x, y, e, sens, c):
        """Grande pirogue de pêche peinte, pavoisée."""
        with repere(x, y, e, 0, sens):
            halo(0, 0.6, 9, 0.9, "#1E5E7E", 200)
            ligne(-1.0, -1.4, -1.0, -8.0, "#6E3E32", 0.34)
            remplir(
                trace(
                    (-0.8, -8.0),
                    (2.4, -8.6, 4.8, -7.4),
                    (4.8, -5.2),
                    (2.4, -6.2, -0.8, -5.4),
                ),
                c,
            )
            etoile_ = etoile(1.9, -6.8, 0.8)
            remplir(etoile_, "#FFE27E")
            for px, t in ((-4.6, "#FFC61E"), (3.4, "#FFFFFF"), (5.4, "#D81E2E")):
                remplir(
                    trace(
                        (px - 0.7, -1.2),
                        (px - 0.7, -3.2, px, -3.2),
                        (px + 0.7, -3.2, px + 0.7, -1.2),
                    ),
                    t,
                )
                ovale(px, -4.0, 0.62, 0.7, "#4E2E2A")
            coque = trace(
                (-9.4, -2.6),
                (0, -0.8, 9.0, -3.8),
                (7.0, 0.6, 4.6, 0.6),
                (-6.6, 0.6),
                (-8.6, 0.2, -9.4, -2.6),
            )
            remplir(coque, c)
            with decoupe(coque):
                courbe(-9.4, -0.9, 0, 0.6, 9.0, -2.0, "#FFFFFF", 0.6)
                for k in range(8):
                    remplir(
                        trace(
                            (-6.8 + 1.7 * k, 0.4),
                            (-6.2 + 1.7 * k, -0.7),
                            (-5.6 + 1.7 * k, 0.4),
                        ),
                        "#FFC61E",
                    )

    def porte_de_l_etoile_noire(x, y, e):
        """Monument de l'indépendance, à Accra."""
        clair, moyen, ombre = "#FFFBEA", "#F6DEB8", "#C29A8A"
        with repere(x, y, e):
            halo(0, 0.6, 19, 1.4, "#8E4E3E", 170)
            for x1, l, h in ((-16, 11, 10.4), (5, 11, 10.4), (-6.0, 12, 14.6)):
                mur = trace((x1, 0), (x1, -h), (x1 + l, -h), (x1 + l, 0))
                remplir(mur, degrade(x1, 0, x1 + l, 0, clair, moyen, ombre))
                m, q = x1 + l / 2, 0.27 * l
                remplir(
                    trace(
                        (m - q, 0),
                        (m - q, -h * 0.46),
                        (m - q, -h * 0.7, m, -h * 0.7),
                        (m + q, -h * 0.7, m + q, -h * 0.46),
                        (m + q, 0),
                    ),
                    degrade(0, -h * 0.7, 0, 0, "#C27E5E", "#FFD88E"),
                )
                trait(
                    trace(
                        (m - q, 0),
                        (m - q, -h * 0.46),
                        (m - q, -h * 0.7, m, -h * 0.7),
                        (m + q, -h * 0.7, m + q, -h * 0.46),
                        (m + q, 0),
                        ferme=False,
                    ),
                    "#FFFFFF",
                    0.4,
                )
                remplir(rect(x1 - 0.5, -h - 0.7, l + 1.0, 0.9), clair)
                remplir(rect(x1, -h + 0.9, l, 0.4), ombre)
            remplir(
                rect(-4.6, -17.2, 9.2, 2.0),
                degrade(-4.6, 0, 4.6, 0, clair, moyen, ombre),
            )
            remplir(
                rect(-3.0, -18.8, 6.0, 1.7), degrade(-3, 0, 3, 0, clair, moyen, ombre)
            )
            remplir(etoile(0, -23.6, 5.4), "#16121E")
            trait(etoile(0, -23.6, 5.4), "#FFE8A2", 0.3)
            for k, d in enumerate(((0.5, 0, 0.5, 1), None, None, None)):
                if d:
                    ligne(-3.2, -12.9, -3.2, -11.3, "#8E4E3E", 0.36)
            for px, segs in (
                (-1.7, ((0.9, 0.5), (0, 0.5), (0, 0), (0.9, 0), (0.9, 1))),
                (0.2, ((1, 0), (0.1, 0), (0, 0.45), (0.9, 0.5), (0.9, 1), (0, 1))),
                (2.1, ((0, 0), (1, 0), (0.4, 1))),
            ):
                trait(
                    trace(
                        *[(px + 1.2 * a, -12.9 + 1.6 * b) for a, b in segs], ferme=False
                    ),
                    "#8E4E3E",
                    0.36,
                )

    def terre():
        alea = random.Random(12)
        contour = trace(
            (-2, 100),
            (-2, 59.4),
            (20, 58.0, 44, 60.8),
            (58, 62.8, 64, 58.6),
            (78, 56.0, 102, 57.0),
            (102, 100),
        )
        remplir(contour, degrade(0, 56, 0, 92, "#FFCE7E", "#E8924E", "#B2522E"))
        with decoupe(contour):
            for _ in range(nombre(120)):
                px, py = alea.uniform(0, 100), alea.uniform(59, 93)
                ovale(
                    px,
                    py,
                    alea.uniform(0.3, 1.2),
                    alea.uniform(0.1, 0.24),
                    rgba(alea.choice(("#FFE2A2", "#A84A2E")), 110),
                )

    # 1.3 -- Cacaoyer et toile d'Ananse ----------------------------------------

    def cabosse(x, y, r, angle, c1, c2, c3):
        with repere(x, y, r, angle):
            contour = trace(
                (0, -1.5),
                (0.9, -1.1, 0.75, 0.3),
                (0.5, 1.3, 0, 1.9),
                (-0.5, 1.3, -0.75, 0.3),
                (-0.9, -1.1, 0, -1.5),
            )
            remplir(contour, degrade(-0.8, 0, 0.8, 0, c1, c2, c3))
            for d in (-0.4, 0, 0.4):
                courbe(
                    0.4 * d, -1.3, 1.5 * d, 0, 0.4 * d, 1.6, rgba("#7E2E1E", 140), 0.12
                )

    def cacaoyer():
        branche(
            [(2.0, 84), (4.6, 66), (3.0, 48), (6.6, 34), (4.0, 20)],
            (2.7, 2.2, 1.9, 1.5, 1.0),
            "#5E3232",
            "#9E5E42",
            "#DE9A62",
        )
        branche(
            [(5.6, 38), (14, 30), (25, 25.4), (38, 24.0)],
            (1.3, 1.0, 0.7, 0.3),
            "#5E3232",
            "#9E5E42",
            "#DE9A62",
            2,
        )
        alea = random.Random(47)
        for x, y, a, l in (
            (12, 29.6, -110, 8),
            (18, 27.2, 70, 6),
            (24, 25.2, -70, 8),
            (30, 24.4, -120, 7),
            (36, 24.0, -35, 8),
            (38, 24, 20, 7),
            (3, 24, 200, 8),
            (4, 20.6, -60, 7),
            (5, 30, 160, 8),
            (31, 24.6, 60, 5.4),
        ):
            feuille(
                x,
                y,
                a,
                l,
                0.36 * l,
                alea.choice(("#2E8E4E", "#5EAE4E", "#1E6E4A")),
                "#C2E27E",
            )
        for x, y, r, a, t in (
            (8.0, 46.4, 2.7, -14, 0),
            (7.4, 60.0, 2.9, -10, 1),
            (0.6, 56.0, 2.6, 16, 2),
            (1.4, 40.4, 2.3, 14, 1),
            (7.8, 72.6, 2.6, -12, 2),
        ):
            cabosse(
                x,
                y,
                r,
                a,
                *(
                    ("#FFE27E", "#FFB22E", "#D8722E"),
                    ("#FFAE6E", "#E2502E", "#9E2A2E"),
                    ("#D8E27E", "#8EB23E", "#4E7E3E"),
                )[t]
            )

    def toile(x, y):
        """Toile dont les fils prennent les couleurs du kente."""
        n = 14
        portees = (
            20.6,
            19.4,
            21.0,
            22.0,
            21.4,
            20.0,
            21.6,
            23.0,
            24.0,
            22.6,
            20.4,
            18.0,
            18.6,
            20.0,
        )
        angles = [360 * k / n + 6 for k in range(n)]

        def fil(k, r):
            t = math.radians(angles[k % n])
            return x + r * portees[k % n] / 21 * math.cos(t), y + 0.96 * r * portees[
                k % n
            ] / 21 * math.sin(t)

        for k, xb, yb in (
            (6, 6.0, 61.0),
            (7, 6.0, 45.0),
            (8, 6.4, 35.4),
            (9, 21.0, 26.6),
            (10, 32.0, 24.4),
        ):  # attaches
            xa, ya = fil(k, 20)
            ligne(xa, ya, xb, yb, "#8E3E2E", 0.42)
            ligne(xa, ya, xb, yb, "#FFFFFF", 0.22)
        for k in range(5):  # fils de couleur tirés vers le métier
            courbe(
                53.0 + 0.2 * k,
                47.0 + 1.7 * k,
                61,
                54.6 + 1.0 * k,
                69.6,
                53.9 + 0.2 * k,
                KENTE[k],
                0.3,
            )
        for k in range(n):
            xa, ya = fil(k, 21)
            ligne(x, y, xa, ya, "#8E3E2E", 0.42)
            ligne(x, y, xa, ya, "#FFFFFF", 0.22)
        for j in range(10):
            r = 3.6 + 1.78 * j
            c = KENTE[(j * 2 + j // 3) % 6]
            for k in range(n):
                (xa, ya), (xb, yb) = fil(k, r), fil(k + 1, r)
                cx, cy = 0.5 * (xa + xb), 0.5 * (ya + yb)
                cx, cy = x + 0.9 * (cx - x), y + 0.9 * (cy - y)
                courbe(xa, ya, cx, cy, xb, yb, c, 0.52)
        for k in range(0, n, 2):  # rosée
            xa, ya = fil(k, 14.3)
            ovale(xa, ya, 0.5, 0.5, "#FFFFFF")

    def ananse(x, y, e):
        """L'araignée conteuse, coiffée de kente."""
        brun, clair, nuit = "#6E2E3E", "#C2624E", "#3A1A32"
        with repere(x, y, e):
            for s in (-1, 1):  # huit pattes rayées
                for xa, ya, xb, yb, xc, yc in (
                    (2.6, -1.6, 6.8, -8.6, 9.6, -5.0),
                    (3.2, -0.4, 9.2, -4.4, 12.2, 0.4),
                    (3.0, 1.0, 8.6, 1.6, 11.0, 7.0),
                    (2.2, 2.0, 5.0, 5.6, 5.6, 10.4),
                ):
                    axe = lisser([(s * xa, ya), (s * xb, yb), (s * xc, yc)], 10)
                    remplir(
                        ruban(axe, (0.95, 0.72, 0.3)),
                        degrade(0, ya - 6, 0, yc + 2, clair, brun, nuit),
                    )
                    for i in (5, 9, 13):
                        (xm, ym), (xn, yn) = axe[i], axe[i + 1]
                        d = math.hypot(xn - xm, yn - ym)
                        ligne(
                            xm - 0.72 * (yn - ym) / d,
                            ym + 0.72 * (xn - xm) / d,
                            xm + 0.72 * (yn - ym) / d,
                            ym - 0.72 * (xn - xm) / d,
                            "#FFC61E",
                            0.42,
                        )
            ovale(
                0, -4.6, 4.7, 4.4, radial(-1.4, -6.6, 7, clair, brun, nuit)
            )  # abdomen
            for k in range(3):  # chevrons d'or
                trait(
                    trace(
                        (-2.6 + 0.4 * k, -7.2 + 1.5 * k),
                        (0, -5.8 + 1.5 * k),
                        (2.6 - 0.4 * k, -7.2 + 1.5 * k),
                        ferme=False,
                    ),
                    ("#FFC61E", "#0E8E4E", "#FFC61E")[k],
                    0.56,
                )
            ovale(
                0, 1.4, 4.2, 3.9, radial(-1.2, -0.4, 6, "#D87A5A", brun, nuit)
            )  # tête
            for s in (-1, 1):
                ovale(1.55 * s, 0.9, 1.45, 1.6, "#FFFFFF")
                ovale(1.55 * s + 0.15, 1.25, 0.86, 1.0, "#1E121E")
                ovale(1.55 * s - 0.15, 0.8, 0.34, 0.34, "#FFFFFF")
                ovale(3.1 * s, -0.8, 0.52, 0.52, "#1E121E")
                ovale(3.1 * s - 0.1, -0.95, 0.18, 0.18, "#FFFFFF")
                courbe(0.8 * s, -1.0, 1.6 * s, -1.7, 2.5 * s, -1.1, nuit, 0.36)
                ovale(2.7 * s, 2.9, 0.75, 0.5, rgba("#FF8E6E", 170))
            remplir(
                trace(
                    (-1.5, 3.2),
                    (0, 3.9, 1.5, 3.2),
                    (1.0, 4.8, 0, 4.8),
                    (-1.0, 4.8, -1.5, 3.2),
                ),
                "#FFFFFF",
            )
            # Toque tissée
            toque = trace(
                (-2.7, -1.5),
                (-2.5, -4.2),
                (0, -5.0, 2.5, -4.2),
                (2.7, -1.5),
                (0, -2.4, -2.7, -1.5),
            )
            remplir(toque, "#FFC61E")
            with decoupe(toque):
                for k in range(6):
                    remplir(rect(-3 + 1.1 * k, -5.2, 0.55, 2.0), KENTE[1 + k % 3])
                    remplir(
                        rect(-2.5 + 1.1 * k, -3.2, 0.55, 2.0), KENTE[1 + (k + 1) % 3]
                    )
                courbe(-2.7, -1.9, 0, -2.9, 2.7, -1.9, "#1A1622", 0.3)

    # 1.4 -- Bande de kente et tisserand ---------------------------------------

    def etoffe():
        """Longue bande qui s'élargit vers le premier plan, un motif par carreau."""
        (ax, a1, a2), (bx, b1, b2) = (74.0, 73.2, 77.4), (-3.0, 76.6, 91.6)

        def p(u, v):
            t = u / (2.6 - 1.6 * u)  # raccourci de la perspective
            x = ax + (bx - ax) * t
            haut, bas = a1 + (b1 - a1) * t, a2 + (b2 - a2) * t
            return x, haut + (bas - haut) * v + 2.6 * math.sin(math.pi * t) * (
                0.5 + 0.5 * v
            )

        def carreau(u1, u2, v1, v2, c):
            remplir(trace(p(u1, v1), p(u2, v1), p(u2, v2), p(u1, v2)), c)

        ombre = [p(k / 12, 1) for k in range(13)]
        remplir(
            trace(*ombre, *[(a, b + 0.03 * (74 - a)) for a, b in ombre[::-1]]),
            rgba("#5E2A2A", 120),
        )
        jaune, vert, rouge, noir, orange, bleu = KENTE
        n = 15
        for i in range(n):
            u1, u2 = i / n, (i + 1) / n + 0.002
            d = (u2 - u1) / 6
            if i % 2:  # rayures de chaîne
                for k, c in enumerate(
                    (vert, jaune, rouge, jaune, noir, jaune, rouge, jaune, vert)
                ):
                    carreau(u1, u2, k / 9, (k + 1) / 9 + 0.004, c)
            elif i % 4 == 0:  # damier et barres
                carreau(u1, u2, 0, 1, noir)
                for a in range(6):
                    for b in range(6):
                        if (a + b) % 2 == 0:
                            carreau(
                                u1 + a * d,
                                u1 + (a + 1) * d,
                                b / 6,
                                (b + 1) / 6,
                                (jaune, orange, rouge)[(a + b // 2) % 3],
                            )
            else:  # losange à degrés
                carreau(u1, u2, 0, 1, bleu)
                for q, c in ((3, jaune), (2, rouge), (1, vert)):
                    for a in range(6):
                        h = (min(a, 5 - a) + 1 + q - 3) / 6
                        if h > 0:
                            carreau(
                                u1 + a * d,
                                u1 + (a + 1) * d + 0.001,
                                0.5 - h,
                                0.5 + h,
                                c,
                            )
        for v in (0, 1):
            trait(
                trace(*[p(k / 12, v) for k in range(13)], ferme=False),
                "#FFE88E" if v == 0 else "#7E1E2A",
                0.3,
            )

    def poteau(x, y1, y2, l):
        remplir(
            rect(x - l / 2, y1, l, y2 - y1),
            degrade(x - l / 2, 0, x + l / 2, 0, "#E8B27E", "#A8623E", "#6E3A32"),
        )

    def tisserand(x, y, e):
        peau, clair, sombre = "#6E3E2C", "#A86A46", "#44221E"
        with repere(x, y, e):
            halo(-1, 0.4, 17, 1.6, "#6E2E2A", 210)
            # Métier, montants du fond et traverse
            poteau(-11.4, -35, -0.6, 0.9)
            poteau(9.4, -35, -0.6, 0.9)
            for k, c in enumerate(KENTE[:5]):  # bobines suspendues
                px = -7.4 + 3.2 * k
                ligne(px, -35, px, -27.8, "#FFF2D2", 0.16)
                remplir(rect(px - 0.8, -28.0, 1.6, 2.2), c)
                for d in (-28.2, -26.0):
                    remplir(rect(px - 1.0, d, 2.0, 0.5), "#8E5236")
            # Siège et jambe du fond
            remplir(
                rect(-1.6, -8.4, 9.0, 1.4),
                degrade(0, -8.4, 0, -7, "#D2925E", "#7E4636"),
            )
            for px in (0, 6.0):
                poteau(px, -7.2, 0, 1.1)
            remplir(
                trace(
                    (-7.6, -9.0),
                    (-10.0, -4.6, -10.0, -1.2),
                    (-12.2, -0.8, -12.4, 0.1),
                    (-7.6, 0.1),
                    (-7.2, -4.4, -4.8, -7.4),
                ),
                sombre,
            )
            # Torse nu d'un côté, drapé de l'autre
            torse = trace(
                (-1.8, -21.2),
                (-3.0, -16.0, -1.8, -9.0),
                (6.4, -9.0),
                (7.8, -15.0, 5.6, -20.6),
                (4.0, -23.2, 1.4, -23.0),
                (-0.8, -22.8, -1.8, -21.2),
            )
            remplir(torse, degrade(-2, 0, 7, 0, clair, peau, sombre))
            drape = trace(
                (5.8, -20.4),
                (4.6, -23.0, 2.6, -22.8),
                (1.4, -17, -2.2, -13.4),
                (-2.4, -10.6, -7.6, -10.6),
                (-10.0, -10.4, -9.6, -7.0),
                (-9.0, -3.6, -9.2, -1.6),
                (-6.0, -0.8, -4.6, -1.8),
                (-4.0, -5.6, -1.6, -6.4),
                (4, -6.0, 7.2, -7.4),
                (8.6, -14.0, 5.8, -20.4),
            )
            remplir(drape, "#FFC61E")
            with decoupe(drape):
                for j in range(9):
                    for k in range(9):
                        px, py = -10.6 + 2.2 * k, -23.4 + 2.6 * j
                        if (j + k) % 2:
                            for q in range(4):
                                remplir(
                                    rect(px, py + 0.65 * q, 2.2, 0.34),
                                    KENTE[1 + (q + j) % 3],
                                )
                        else:
                            remplir(
                                rect(px, py, 2.2, 2.6),
                                ("#D81E2E", "#0E8E4E", "#FF8A1E")[(j + 2 * k) % 3],
                            )
                            remplir(rect(px + 0.6, py + 0.7, 1.0, 1.2), "#1A1622")
                remplir(
                    drape,
                    degrade(
                        -9,
                        -20,
                        8,
                        -6,
                        rgba("#FFFFFF", 60),
                        rgba("#FFFFFF", 0),
                        rgba("#4E1A2E", 130),
                    ),
                )
                courbe(2.6, -22.8, 1.4, -17, -2.6, -13.4, "#7E1E2A", 0.3)
            # Peignes et lisses, devant
            for px in (-13.6, -10.2):
                for k in range(8):
                    ligne(px + 0.3 * k, -23.0, px + 0.3 * k, -13.0, "#FFFFFF", 0.13)
                for yy in (-23.2, -13.2):
                    remplir(rect(px - 0.3, yy, 2.8, 0.7), "#8E5236")
                ligne(px + 1.1, -35, px + 1.1, -23, "#FFF2D2", 0.2)
            # Bras et navette
            bras = ruban(
                lisser([(0.4, -20.0), (-0.4, -14.0), (-7.4, -14.6)], 10),
                (1.6, 1.3, 0.9),
            )
            bras.addEllipse(QPointF(0.4, -20.0), 1.65, 1.65)
            bras.setFillRule(Qt.FillRule.WindingFill)
            remplir(bras, degrade(0, -21, 0, -12, clair, peau, sombre))
            remplir(
                trace(
                    (-12.0, -14.9), (-9, -16.2, -6.0, -14.9), (-9, -13.6, -12.0, -14.9)
                ),
                degrade(0, -16, 0, -14, "#FFD8A2", "#A8623E"),
            )
            remplir(rect(-10.0, -15.3, 2.0, 0.8), "#D81E2E")
            ovale(-7.8, -14.7, 1.15, 0.95, peau)
            for k in range(3):
                ligne(-8.4, -15.2 + 0.45 * k, -7.6, -15.2 + 0.45 * k, clair, 0.26)
            ligne(-3.2, -15.7, -3.0, -12.9, "#FFC61E", 0.5)
            # Tête de profil, coiffe
            remplir(
                trace(
                    (0.2, -26.0),
                    (3.4, -26.0),
                    (4.0, -22.2),
                    (0.6, -21.4),
                    (-0.4, -22.4),
                ),
                degrade(0, 0, 4, 0, peau, sombre),
            )
            visage = trace(
                (4.4, -30.0),
                (4.6, -26.8, 2.4, -25.2),
                (0.4, -24.0, -1.2, -24.6),
                (-1.9, -25.0, -1.7, -26.0),
                (-2.2, -26.4),
                (-1.9, -27.0),
                (-2.9, -27.7),
                (-1.9, -29.4),
                (-1.9, -32.4, 1.4, -32.4),
                (4.4, -32.2, 4.4, -30.0),
            )
            remplir(visage, degrade(-3, 0, 4.6, 0, clair, peau, sombre))
            remplir(
                trace(
                    (-2.1, -29.6),
                    (-2.4, -33.6, 1.6, -33.6),
                    (5.4, -33.2, 4.7, -28.6),
                    (3.8, -30.6, 1.0, -30.6),
                    (-0.8, -30.6, -2.1, -29.6),
                ),
                degrade(0, -34, 0, -29, "#FF6E4E", "#D81E2E"),
            )
            courbe(-2.1, -29.9, 1.4, -31.3, 4.7, -29.2, "#FFC61E", 0.66)
            ovale(2.6, -28.0, 0.62, 0.9, sombre)
            courbe(-1.5, -28.6, -0.9, -28.3, -0.3, -28.7, "#160C10", 0.36)
            courbe(-1.6, -29.6, -0.9, -30.0, -0.1, -29.6, "#160C10", 0.24)
            courbe(-1.6, -25.9, -0.8, -25.2, 0.1, -25.8, "#FFFFFF", 0.34)
            # Traverse de devant
            remplir(
                rect(-15.0, -36.0, 27.0, 1.2),
                degrade(0, -36, 0, -34.8, "#F2C28E", "#8E5236"),
            )

    def frise():
        """Symboles adinkra : cœur, chemin sinueux, fougère, cornes de bélier."""
        remplir(rect(-1, 93.2, 102, 8), "#FFC61E")
        for y in (93.2, 99.4):
            remplir(rect(-1, y, 102, 0.6), "#1A1622")
        for k in range(12):
            x, y, c = 4.4 + 8.3 * k, 96.7, "#1A1622"
            if k % 4 == 0:
                remplir(
                    trace(
                        (x, y + 1.8),
                        (x - 3.0, y - 0.4, x - 1.9, y - 1.6),
                        (x - 0.8, y - 2.5, x, y - 0.9),
                        (x + 0.8, y - 2.5, x + 1.9, y - 1.6),
                        (x + 3.0, y - 0.4, x, y + 1.8),
                    ),
                    c,
                )
            elif k % 4 == 1:
                trait(
                    trace(
                        (x - 2.4, y + 1.5),
                        (x - 2.4, y - 1.4),
                        (x - 0.8, y - 1.4),
                        (x - 0.8, y + 1.5),
                        (x + 0.8, y + 1.5),
                        (x + 0.8, y - 1.4),
                        (x + 2.4, y - 1.4),
                        (x + 2.4, y + 1.5),
                        ferme=False,
                    ),
                    c,
                    0.62,
                )
            elif k % 4 == 2:
                ligne(x, y - 1.9, x, y + 1.9, c, 0.44)
                for j in range(5):
                    for s in (-1, 1):
                        ligne(
                            x,
                            y + 1.5 - 0.75 * j,
                            x + s * (1.9 - 0.28 * j),
                            y + 0.7 - 0.75 * j,
                            c,
                            0.42,
                        )
            else:
                for s in (-1, 1):
                    for t in (-1, 1):
                        trait(
                            trace(
                                (x, y),
                                (x + 2.6 * s, y + 0.1 * t, x + 2.2 * s, y + 1.4 * t),
                                (x + 1.8 * s, y + 2.3 * t, x + 0.9 * s, y + 1.2 * t),
                                ferme=False,
                            ),
                            c,
                            0.54,
                        )

    def drapeau():
        l, h = 19.5, 13.0
        with cadre_drapeau(l, h):
            for k, c in enumerate(("#CE1126", "#FCD116", "#006B3F")):
                remplir(rect(0, k * h / 3, l, h / 3), c)
            remplir(etoile(l / 2, h / 3 + 2.4, 2.4), "#000000")

    # 1.5 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        ocean()
        porte_de_l_etoile_noire(81.0, 57.6, 0.98)
        terre()
        cacaoyer()
        toile(35.0, 47.0)
        ananse(35.0, 47.4, 1.0)
        etoffe()
        tisserand(84.4, 90.8, 1.06)
        assombrir_bords("#6E1E2E", 70)
        frise()
        drapeau()
    finally:
        painter.restore()
