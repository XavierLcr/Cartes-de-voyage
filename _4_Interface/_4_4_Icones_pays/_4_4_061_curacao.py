################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.061 – Curaçao                                                            #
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


def draw_curacao_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    Légende de Willemstad : le gouverneur Albert Kikkert, à qui la réverbération des murs blancs donnait
    la migraine, aurait ordonné en 1817 de repeindre la ville en couleurs. Des troupiales, l'oiseau
    orange de l'île, s'en chargent sur le quai de Handelskade. Frise de larahas, l'orange amère de la
    liqueur bleue.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (84.0, 9.0)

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

    # 1.2 -- Plein midi sur la baie Sainte-Anne --------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 66),
            degrade(0, 0, 0, 60, "#0E8ED2", "#4EC2E6", "#C2F2EA", "#FFFBD2"),
        )
        x, y = SOLEIL
        rayons(x, y, 26, 130, "#FFFFFF", 95)
        halo(x, y, 30, 26, "#FFFBD2", 250)
        ovale(x, y, 6.0, 6.0, "#FFFFFF")
        alea = random.Random(1817)
        for cx, cy, l, h in ((49.0, 9.0, 8.0, 3.8), (8.0, 21.0, 8.0, 3.0)):
            nuage(cx, cy, l, h, "#FFFFFF", "#FFFFF6", "#8ECEE2", alea, 22)

    QUAI = 64.0

    def pignon(x, l, yt, forme):
        """Contour d'une façade hollandaise, du pied gauche au pied droit."""
        if forme == "cloche":
            haut = [
                (x, yt),
                (x + 0.02 * l, yt - 2.2, x + 0.2 * l, yt - 2.6),
                (x + 0.32 * l, yt - 3.4, x + 0.31 * l, yt - 6.0),
                (x + 0.33 * l, yt - 9.4, x + 0.5 * l, yt - 9.6),
            ]
            haut += [
                (x + 0.67 * l, yt - 9.4, x + 0.69 * l, yt - 6.0),
                (x + 0.68 * l, yt - 3.4, x + 0.8 * l, yt - 2.6),
                (x + 0.98 * l, yt - 2.2, x + l, yt),
            ]
        elif forme == "gradins":
            haut = [
                (x, yt),
                (x, yt - 2.2),
                (x + 0.16 * l, yt - 2.2),
                (x + 0.16 * l, yt - 4.8),
                (x + 0.32 * l, yt - 4.8),
                (x + 0.32 * l, yt - 7.4),
                (x + 0.68 * l, yt - 7.4),
                (x + 0.68 * l, yt - 4.8),
                (x + 0.84 * l, yt - 4.8),
                (x + 0.84 * l, yt - 2.2),
                (x + l, yt - 2.2),
                (x + l, yt),
            ]
        else:  # volutes et fronton
            haut = [
                (x, yt),
                (x + 0.14 * l, yt - 0.4, x + 0.14 * l, yt - 3.0),
                (x + 0.16 * l, yt - 5.6, x + 0.3 * l, yt - 5.6),
                (x + 0.3 * l, yt - 7.0),
                (x + 0.5 * l, yt - 10.0),
                (x + 0.7 * l, yt - 7.0),
                (x + 0.7 * l, yt - 5.6),
                (x + 0.84 * l, yt - 5.6, x + 0.86 * l, yt - 3.0),
                (x + 0.86 * l, yt - 0.4, x + l, yt),
            ]
        return trace((x, QUAI), *haut, (x + l, QUAI)), trace(*haut, ferme=False)

    def maison(x, l, yt, forme, mur, ombre, volet, etages, travees, peinte=1.0):
        """Façade du Handelskade ; peinte = part déjà recouverte de couleur, depuis la gauche."""
        facade, faite = pignon(x, l, yt, forme)
        remplir(facade, degrade(x, 0, x + l, 0, "#FFFFFF", "#FFFFFF", "#E2EAF6"))
        if peinte > 0:
            with decoupe(facade):
                b = x + l * peinte
                bord = [(x - 1, yt - 12), (b, yt - 12)]
                pas = (QUAI - yt + 12) / 9
                for k in range(9):
                    y = yt - 12 + pas * k
                    bord.append(
                        (
                            b + (1.5 if k % 2 else -0.9) * (peinte < 1),
                            y + 0.5 * pas,
                            b,
                            y + pas,
                        )
                    )
                remplir(
                    trace(*bord, (x - 1, QUAI)),
                    degrade(x, 0, x + l, 0, mix(mur, "#FFFFFF", 0.14), mur, ombre),
                )
        base = QUAI - 8.4
        for k in range(travees):  # arcades
            a, c = x + l * (k + 0.16) / travees, x + l * (k + 0.84) / travees
            remplir(
                trace(
                    (a, QUAI),
                    (a, base + 3),
                    (a, base + 0.6, (a + c) / 2, base + 0.6),
                    (c, base + 0.6, c, base + 3),
                    (c, QUAI),
                ),
                degrade(0, base, 0, QUAI, "#5E4E72", "#3E3458"),
            )
        remplir(rect(x, base - 0.8, l, 0.9), "#FFFFFF")
        for n in range(etages):
            y = yt + 1.0 + n * (base - yt - 1.4) / etages
            h = 0.68 * (base - yt - 1.4) / etages
            for k in range(travees):
                cx, w = x + l * (k + 0.5) / travees, 0.19 * l / travees
                remplir(rect(cx - w - 0.35, y - 0.3, 2 * w + 0.7, h + 0.6), "#FFFFFF")
                remplir(
                    rect(cx - w, y, 2 * w, h),
                    degrade(0, y, 0, y + h, "#4E7EA2", "#8EC6DA"),
                )
                ligne(cx, y, cx, y + h, "#FFFFFF", 0.3)
                ligne(cx - w, y + 0.45 * h, cx + w, y + 0.45 * h, "#FFFFFF", 0.26)
                for s in (-1, 1):
                    remplir(
                        rect(cx + s * (w + 0.75) - 0.42, y - 0.2, 0.84, h + 0.4), volet
                    )
        remplir(rect(x + 0.42 * l, yt - 4.6, 0.16 * l, 2.8), "#4E7EA2")
        trait(rect(x + 0.42 * l, yt - 4.6, 0.16 * l, 2.8), "#FFFFFF", 0.44)
        trait(faite, "#FFFFFF", 1.1)
        trait(faite, rgba("#8EA2C2", 110), 0.2)

    def eclat(x, y, r):
        """Étincelle à quatre branches."""
        halo(x, y, 1.3 * r, 1.3 * r, "#FFFFFF", 250)
        remplir(etoile(x, y, 1.5 * r, 0.12, 4), "#FFFFFF")

    def handelskade():
        for x in (-4.0, 9.0, 23.6, 37.4, 50.6, 64.6, 78.4, 91.4):  # toits de tuiles
            remplir(
                trace((x - 0.6, 36), (x + 3, 27.6), (x + 11.6, 27.6), (x + 15.0, 36)),
                degrade(0, 27, 0, 36, "#F2724E", "#B2423A"),
            )
        maison(-4.0, 13.0, 34.0, "gradins", "#FFC93E", "#E2922E", "#2E7E6E", 3, 2)
        maison(9.0, 14.6, 31.6, "volutes", "#F2604E", "#C23A4A", "#FFF2D2", 3, 3)
        maison(23.6, 13.8, 35.0, "cloche", "#2EA6D2", "#1E6EAE", "#FFE28E", 3, 2)
        maison(37.4, 13.2, 32.4, "gradins", "#5EC27E", "#2E8E6E", "#FFF2D2", 3, 2)
        maison(50.6, 14.0, 33.4, "volutes", "#FF86AE", "#E25E92", "#8E5EC2", 3, 3, 0.5)
        halo(82, 46, 26, 26, "#FFFFFF", 170)
        maison(64.6, 13.8, 31.4, "cloche", "#FFFFFF", "#FFFFFF", "#D2DCEA", 3, 2, 0)
        maison(78.4, 13.0, 34.6, "gradins", "#FFFFFF", "#FFFFFF", "#D2DCEA", 3, 2, 0)
        maison(91.4, 13.0, 32.0, "volutes", "#FFFFFF", "#FFFFFF", "#D2DCEA", 3, 2, 0)
        for x, y, r in (
            (71.4, 30.0, 3.0),
            (85.0, 38.4, 3.6),
            (97.0, 30.0, 2.6),
            (92.0, 50.0, 3.0),
            (76.0, 47.4, 2.4),
        ):
            eclat(x, y, r)

    def baie():
        alea = random.Random(61)
        remplir(
            rect(-1, QUAI, 102, 3.0),
            degrade(0, QUAI, 0, QUAI + 3, "#F2E2C2", "#B2A29E"),
        )
        remplir(
            rect(-1, QUAI + 2.6, 102, 20), degrade(0, 66, 0, 84, "#1E9EC2", "#0E72B2")
        )
        with decoupe(rect(-1, QUAI + 2.6, 102, 20)):
            for x, l, c in (
                (-4, 13, "#FFC93E"),
                (9, 14.6, "#F2604E"),
                (23.6, 13.8, "#7ED2F2"),
                (37.4, 13.2, "#5EC27E"),
                (50.6, 7, "#FF86AE"),
                (57.6, 44, "#FFFFFF"),
            ):
                ondes = QPainterPath()
                for k in range(8):
                    y = QUAI + 3.2 + 1.7 * k
                    w = l * (0.46 - 0.03 * k)
                    d = alea.uniform(-1.2, 1.2)
                    ondes.addPath(
                        trace(
                            (x + l / 2 - w + d, y),
                            (x + l / 2 + d, y - 0.8, x + l / 2 + w + d, y),
                            (x + l / 2 + d, y + 0.9, x + l / 2 - w + d, y),
                        )
                    )
                remplir(ondes, rgba(c, 165))
            vagues(67.4, 83, ("#FFFFFF", "#0E5E9E", "#C2F6F2"), alea, 110)

    def ponton():
        remplir(rect(-1, 81.0, 102, 13), degrade(0, 81, 0, 93, "#E2B682", "#B27E56"))
        remplir(rect(-1, 81.0, 102, 1.2), "#FFE2B2")
        alea = random.Random(8)
        fentes = QPainterPath()
        for k in range(15):
            fentes.moveTo(50 + 6.0 * (k - 7), 82.2)
            fentes.lineTo(50 + 8.6 * (k - 7), 93.4)
        trait(fentes, rgba("#6E4232", 190), 0.44)
        for _ in range(nombre(50)):
            x, y = alea.uniform(0, 100), alea.uniform(83, 92)
            ligne(x, y, x + 0.18 * (x - 50) * 0.12, y + 1.2, rgba("#8E5E42", 130), 0.24)

    # 1.3 -- Peintres à plumes -------------------------------------------------

    def pinceau(x, y, angle, e, c):
        with repere(x, y, e, angle):
            ligne(-5.4, 0, 1.6, 0, "#C28E5E", 0.8)
            remplir(rect(1.4, -0.9, 1.6, 1.8), "#C2CEDA")
            remplir(trace((3.0, -1.1), (5.4, -1.3, 6.6, 0.2), (5.0, 1.3, 3.0, 1.1)), c)

    def troupiale(x, y, e, sens, couleur, vol=False):
        """Orange et noir, œil cerclé de bleu, pinceau au bec."""
        noir, orange, or_ = "#1E1A2A", "#FF8E1E", "#FFB62E"
        with repere(x, y, e, 0, sens):
            if vol:
                for k in range(6):
                    plume(
                        0.4 - 0.7 * k,
                        -4.6,
                        238 - 11 * k,
                        9.0 - 0.7 * k,
                        1.1,
                        noir if k % 2 else "#3E3850",
                        None,
                    )
            remplir(
                trace(
                    (-3.4, -3.0), (-11.0, 1.0), (-10.4, 2.8), (-8.8, 2.4), (-2.0, -0.4)
                ),
                degrade(-11, 0, -2, 0, "#3E3850", noir),
            )
            if not vol:
                for d in (-0.2, 1.5):
                    trait(
                        trace((d, -0.6), (d + 0.2, 1.4), (d + 1.4, 1.6), ferme=False),
                        "#6E7EA2",
                        0.5,
                    )
            corps = trace(
                (-4.2, -4.2),
                (-3.0, -8.4, 1.4, -8.6),
                (5.0, -7.4, 4.4, -3.4),
                (3.6, 0.4, 0, 0.3),
                (-3.4, 0, -4.2, -4.2),
            )
            remplir(corps, degrade(0, -9, 0, 0, or_, orange, "#E26A1E"))
            aile = trace(
                (0.8, -7.4),
                (2.0, -3.0, -3.0, -1.2),
                (-6.0, -0.2, -8.0, 0.6),
                (-6.6, -4.4, -4.0, -6.2),
                (-1.8, -8.0, 0.8, -7.4),
            )
            remplir(aile, degrade(-6, 0, 2, 0, "#3E3850", noir))
            remplir(
                trace(
                    (-0.4, -6.4),
                    (0.6, -4.4, -1.4, -3.0),
                    (-3.6, -2.6),
                    (-2.6, -5.0, -0.4, -6.4),
                ),
                "#FFFFFF",
            )
            bavette = trace(
                (0.4, -9.4),
                (3.4, -8.0, 5.0, -9.4),
                (5.2, -6.4, 3.4, -4.0),
                (2.4, -5.0, 1.6, -4.2),
                (1.4, -7.0, 0.4, -9.4),
            )
            remplir(bavette, noir)
            ovale(2.4, -10.6, 3.1, 3.0, noir)
            remplir(
                trace((4.6, -11.8), (7.0, -11.0, 8.4, -9.6), (6.6, -9.2, 4.6, -9.4)),
                degrade(4.6, 0, 8.4, 0, "#5E6E8E", "#2A2E42"),
            )
            ovale(3.0, -11.0, 1.4, 1.2, "#5EC2F2")
            ovale(3.0, -11.0, 0.85, 0.85, "#FFE27E")
            ovale(3.1, -11.0, 0.5, 0.52, "#0E0A14")
            pinceau(7.6, -9.4, 40 if vol else -24, 0.9, couleur)

    def pot(x, y, e, c, plein=True):
        """Pot de peinture ouvert, coulures."""
        with repere(x, y, e):
            ovale(0.4, 0.2, 5.4, 0.9, rgba("#5E3A32", 150))
            remplir(
                trace((-4.4, -8.0), (4.4, -8.0), (4.2, -0.4), (0, 0.8, -4.2, -0.4)),
                degrade(-4.4, 0, 4.4, 0, "#FFFFFF", "#C6D2E2", "#8E9EBA"),
            )
            remplir(
                trace(
                    (-4.36, -6.0), (4.36, -6.0), (4.26, -2.6), (0, -1.6, -4.26, -2.6)
                ),
                degrade(-4, 0, 4, 0, mix(c, "#FFFFFF", 0.2), c),
            )
            ovale(0, -8.0, 4.4, 1.2, "#E2EAF2")
            ovale(0, -8.0, 3.8, 0.9, c)
            if plein:
                for px, h in ((-2.6, 3.4), (-1.2, 1.8), (2.0, 2.6)):
                    ligne(px, -7.2, px, -7.2 + h, c, 0.9)
            courbe(-4.4, -7.6, -6.4, -3.0, -0.4, -3.6, "#8E9EBA", 0.3)

    def nacelle(x, y):
        """Échafaudage suspendu devant la façade à moitié rose."""
        for d in (-5.2, 5.2):
            ligne(x + d, y - 24, x + d, y, "#8E6A52", 0.3)
        remplir(rect(x - 6.6, y, 13.2, 1.1), "#C2925E")
        ligne(x - 6.0, y - 3.4, x + 6.0, y - 3.4, "#C2925E", 0.4)
        pot(x - 4.0, y, 0.34, "#FF6E9E")

    # 1.4 -- Le gouverneur -----------------------------------------------------

    def membre(points, largeurs, couleur):
        """Bras ou jambe, articulation arrondie."""
        p = ruban(lisser(points, 8), largeurs)
        p.addEllipse(QPointF(*points[0]), largeurs[0], largeurs[0])
        p.setFillRule(Qt.FillRule.WindingFill)
        remplir(p, couleur)

    def douleur(x, y, angle, e):
        """Éclair de migraine."""
        with repere(x, y, e, angle):
            eclair = trace(
                (0, -0.9),
                (3.6, -1.5),
                (3.0, 0.1),
                (7.4, -0.5),
                (2.2, 2.0),
                (2.6, 0.7),
                (0, 0.9),
            )
            trait(eclair, "#FFFFFF", 0.8)
            remplir(eclair, "#F2304E")

    def gouverneur(x, y, e):
        """Kikkert, une poche de glace sur la tête, lunettes noires."""
        bleu, nuit, or_ = "#2E4EA2", "#1A2A62", "#FFC93E"
        peau, rose = "#FFD8BE", "#F2A28E"
        with repere(x, y, e):
            halo(0, 0.4, 11, 1.4, "#5E3A32", 220)
            # Basques de l'habit, jambes, bottes
            remplir(
                trace(
                    (-6.2, -21),
                    (6.2, -21),
                    (8.4, -10.0),
                    (4.4, -9.0),
                    (0, -14),
                    (-4.4, -9.0),
                    (-8.4, -10.0),
                ),
                degrade(-8, 0, 8, 0, nuit, bleu, nuit),
            )
            for s in (-1, 1):
                membre(
                    [(2.4 * s, -18.6), (2.9 * s, -11), (3.0 * s, -6.8)],
                    (3.0, 2.5, 2.1),
                    degrade(-6, 0, 6, 0, "#D2DAEA", "#FFFFFF", "#D2DAEA"),
                )
                remplir(
                    trace(
                        (3.0 * s - 2.5, -9.8),
                        (3.0 * s, -8.9, 3.0 * s + 2.5, -9.8),
                        (3.0 * s + 2.1, -1.2),
                        (3.0 * s + 2.3 + 1.2 * s, -0.4, 3.0 * s + 2.2 + 1.2 * s, 0.5),
                        (3.0 * s - 2.2 + 1.2 * s, 0.5),
                        (3.0 * s - 2.3 + 1.2 * s, -0.4, 3.0 * s - 2.1, -1.2),
                    ),
                    degrade(
                        3.0 * s - 2.4,
                        0,
                        3.0 * s + 2.4,
                        0,
                        "#16121E",
                        "#4E4A62",
                        "#16121E",
                    ),
                )
            # Habit, gilet, écharpe orange
            habit = trace(
                (-3.4, -34.6),
                (0, -35.6, 3.4, -34.6),
                (7.0, -33.6, 7.0, -30),
                (6.2, -24, 6.8, -18.4),
                (0, -16.6, -6.8, -18.4),
                (-6.2, -24, -7.0, -30),
                (-7.0, -33.6, -3.4, -34.6),
            )
            remplir(habit, degrade(-7, 0, 7, 0, nuit, bleu, "#4E72C2"))
            with decoupe(habit):
                remplir(
                    trace((-2.4, -35), (2.4, -35), (2.8, -16), (-2.8, -16)), "#FFFFFF"
                )
                for s in (-1, 1):
                    remplir(
                        trace(
                            (1.0 * s, -35),
                            (4.4 * s, -35),
                            (4.0 * s, -27),
                            (2.6 * s, -18),
                            (2.2 * s, -18),
                        ),
                        "#D2304E",
                    )
                    for k in range(5):
                        ovale(3.5 * s - 0.24 * s * k, -31.6 + 2.7 * k, 0.5, 0.5, or_)
                remplir(
                    trace((-8, -32.6), (-6.4, -35), (8, -21.6), (7.4, -18.4)), "#FF8E1E"
                )
                trait(trace((-8, -32.0), (7.6, -18.6), ferme=False), "#FFC27E", 0.4)
            # Décoration
            remplir(etoile(-3.8, -25.0, 1.7, 0.5, 8), or_)
            ovale(-3.8, -25.0, 0.7, 0.7, "#FFFFFF")
            remplir(
                trace(
                    (-2.4, -35.6),
                    (2.4, -35.6),
                    (2.0, -33.4),
                    (0.6, -31.6),
                    (0, -33.0),
                    (-0.6, -31.6),
                    (-2.0, -33.4),
                ),
                "#FFFFFF",
            )
            # Tête
            ovale(0, -39.8, 4.8, 5.1, degrade(-5, 0, 5, 0, rose, peau, "#FFE6D2"))
            for s in (-1, 1):  # favoris gris
                remplir(
                    trace(
                        (4.9 * s, -42.0),
                        (5.8 * s, -38.4, 3.9 * s, -36.0),
                        (4.3 * s, -38.6, 3.7 * s, -42.2),
                    ),
                    "#DCDCE6",
                )
                ovale(2.8 * s, -37.6, 1.1, 0.7, rgba("#F2604E", 150))
            remplir(
                trace((-0.7, -40.0), (-1.7, -37.9, 0, -37.7), (1.7, -37.9, 0.7, -40.0)),
                rose,
            )
            ligne(-4.6, -41.4, 4.6, -41.4, "#1A1628", 0.6)
            for s in (-1, 1):
                ovale(2.1 * s, -41.0, 1.9, 1.75, "#1A1628")
                remplir(
                    trace(
                        (2.1 * s - 1.2, -41.4),
                        (2.1 * s - 0.2, -42.2),
                        (2.1 * s + 0.4, -42.0),
                        (2.1 * s - 0.8, -40.8),
                    ),
                    rgba("#FFFFFF", 200),
                )
                ligne(0.9 * s, -44.0, 3.3 * s, -43.2, "#8E8EA2", 0.6)
            bouche = trace(
                (-2.4, -35.9),
                (-1.6, -37.0, -0.8, -36.3),
                (0, -37.2, 0.8, -36.3),
                (1.6, -37.0, 2.4, -35.9),
                (0, -34.7, -2.4, -35.9),
            )
            remplir(bouche, "#6E1626")
            with decoupe(bouche):
                remplir(rect(-3, -37.4, 6, 1.4), "#FFFFFF")
            # Poche de glace, nouée
            for s in (-1, 1):
                remplir(
                    trace(
                        (0, -50.6),
                        (1.4 * s, -53.6, 3.6 * s, -54.4),
                        (3.0 * s, -52.6, 0.9 * s, -50.4),
                    ),
                    "#A2DAF2",
                )
            poche = trace(
                (-5.2, -43.6),
                (-9.0, -45.0, -7.0, -48.4),
                (-5.0, -51.0, -0.8, -50.8),
                (0.8, -50.8),
                (5.0, -51.0, 7.0, -48.4),
                (9.0, -45.0, 5.2, -43.6),
                (0, -45.6, -5.2, -43.6),
            )
            remplir(poche, degrade(0, -51, 0, -43, "#D2F2FF", "#7ECAEE", "#4EA2D6"))
            with decoupe(poche):
                for px, py, a in (
                    (-4.8, -46.2, 20),
                    (-1.8, -48.0, -14),
                    (1.6, -47.2, 30),
                    (4.8, -46.6, -24),
                    (-0.4, -45.0, 8),
                    (3.4, -49.2, 6),
                    (-4.4, -49.0, -30),
                ):
                    with repere(px, py, 1, a):
                        glacon = trace(
                            (-1.4, -1.2), (1.4, -1.2), (1.4, 1.2), (-1.4, 1.2)
                        )
                        remplir(
                            glacon, degrade(-1.4, -1.2, 1.4, 1.2, "#FFFFFF", "#C2EAFA")
                        )
                        trait(glacon, "#5EB2DE", 0.28)
            trait(poche, "#FFFFFF", 0.44)
            ligne(-1.2, -50.8, 1.2, -50.8, "#F2304E", 1.0)
            for px, py in ((-6.8, -41.0), (6.9, -42.4), (-7.4, -36.4)):
                remplir(
                    trace(
                        (px, py - 1.5),
                        (px + 1.0, py + 0.2, px, py + 0.6),
                        (px - 1.0, py + 0.2, px, py - 1.5),
                    ),
                    "#5EC2F2",
                )
            # Bras, mains aux tempes, épaulettes
            for s in (-1, 1):
                membre(
                    [(6.0 * s, -32.6), (12.0 * s, -32.0), (7.6 * s, -38.4)],
                    (2.7, 2.2, 1.6),
                    degrade(6 * s, 0, 12 * s, 0, bleu, nuit if s < 0 else "#4E72C2"),
                )
                ovale(7.2 * s, -38.8, 1.8, 1.5, or_)
                ovale(6.4 * s, -40.0, 1.6, 1.5, peau)
                for k in range(3):
                    ligne(
                        6.0 * s, -40.6 + 0.8 * k, 4.2 * s, -41.6 + 1.1 * k, peau, 0.95
                    )
                ovale(6.4 * s, -33.8, 2.7, 1.1, or_)
                for k in range(5):
                    ligne(
                        (4.6 + 0.9 * k) * s,
                        -33.4,
                        (4.8 + 1.0 * k) * s,
                        -31.6,
                        "#E2A22E",
                        0.5,
                    )
        for s in (-1, 1):
            for a, d in ((-150, 12.6), (-116, 13.4)):
                t = math.radians(a if s < 0 else 180 - a)
                douleur(
                    x + d * e * math.cos(t),
                    y - 41 * e + d * e * math.sin(t),
                    a if s < 0 else 180 - a,
                    0.66 * e,
                )

    def bicorne(x, y, e, angle):
        with repere(x, y, e, angle):
            remplir(
                trace(
                    (-7.0, 0),
                    (-4.0, -5.4, 0, -5.8),
                    (4.0, -5.4, 7.0, 0),
                    (0, -1.6, -7.0, 0),
                ),
                degrade(0, -6, 0, 0, "#4E4A6E", "#1A1628"),
            )
            trait(
                trace(
                    (-7.0, 0), (-4.0, -5.4, 0, -5.8), (4.0, -5.4, 7.0, 0), ferme=False
                ),
                "#FFC93E",
                0.5,
            )
            ovale(1.6, -3.4, 1.0, 1.0, "#FF8E1E")
            ovale(1.6, -3.4, 0.5, 0.5, "#FFFFFF")

    # 1.5 -- Frise et drapeaux -------------------------------------------------

    def frise():
        """Larahas, l'orange amère de la liqueur."""
        remplir(rect(-1, 92.9, 102, 8), degrade(0, 93, 0, 100, "#1E5EC2", "#12388E"))
        c = 100 / 11
        for k in range(12):
            x = c * k
            if k % 2:  # tranche
                ovale(x, 96.5, 2.9, 2.9, "#FF9E2E")
                ovale(x, 96.5, 2.45, 2.45, "#FFF2D2")
                for q in range(8):
                    with repere(x, 96.5, 1, 45 * q):
                        remplir(
                            trace((0.3, 0), (2.2, -0.74), (2.5, 0, 2.2, 0.74)),
                            "#FFB23E",
                        )
            else:
                for a in (-150, -30):
                    feuille(x, 94.8, a, 3.9, 1.3, "#5EC26E", "#D2F6A2")
                ovale(
                    x,
                    96.9,
                    2.4,
                    2.4,
                    radial(x - 0.7, 96.0, 3.4, "#FFE27E", "#FFA22E", "#E2701E"),
                )
                ovale(x - 0.8, 96.1, 0.5, 0.4, rgba("#FFFFFF", 200))
        ligne(-1, 92.9, 101, 92.9, "#FFE22E", 0.6)

    def drapeau():
        """Drapeau de Curaçao, puis des Pays-Bas."""
        l, h = 15.6, 10.4
        with cadre_drapeau(l, h):
            painter.fillRect(QRectF(0, 0, l, h), QColor("#002B7F"))
            painter.fillRect(QRectF(0, 0.625 * h, l, 0.125 * h), QColor("#F9E814"))
            remplir(etoile(0.111 * l, 0.166 * h, 0.085 * h), "#FFFFFF")
            remplir(etoile(0.222 * l, 0.334 * h, 0.112 * h), "#FFFFFF")
        with cadre_drapeau(l, h, 21.2):
            for k, c in enumerate(("#AD1D25", "#FFFFFF", "#21468B")):
                painter.fillRect(QRectF(0, k * h / 3, l, h / 3), QColor(c))

    # 1.6 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        handelskade()
        nacelle(57.6, 53.4)
        troupiale(56.0, 51.8, 0.42, 1, "#FF6E9E")
        troupiale(44.0, 26.4, 0.5, 1, "#FF6E9E", True)
        troupiale(20.0, 24.4, 0.5, 1, "#FFC93E", True)
        baie()
        ponton()
        gouverneur(76.4, 91.0, 0.98)
        pot(8.0, 90.6, 1.1, "#FFC22E")
        pot(19.0, 91.6, 1.2, "#FF5E8E")
        pot(31.0, 90.8, 1.1, "#2EB2E2")
        troupiale(18.0, 79.6, 1.5, 1, "#FF5E8E")
        bicorne(22.4, 60.8, 0.92, 8)
        assombrir_bords("#0E4E8E", 50)
        frise()
        drapeau()
    finally:
        painter.restore()
