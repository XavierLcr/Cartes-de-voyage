################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.051 – Chine                                                              #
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


def draw_china_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    Après plus de deux mille ans au garde-à-vous, les guerriers de terre cuite s'offrent une danse
    du dragon sur la Grande Muraille. Aucun n'a le même visage ; le dernier, un peu fragile, porte
    sa tête sous le bras. Un panda mène la troupe avec la perle que le dragon poursuit, et son
    petit s'accroche à la queue. Montagnes d'azurite et de malachite sur soie dorée, à la manière
    des Mille lis de rivières et de montagnes, un rouleau peint au XIIe siècle ; au fond, le temple
    du Ciel ; frise de porcelaine bleue.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (54.0, 13.0)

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

    def brume(y, h, couleur, alpha):
        """Voile horizontal, plus dense en bas."""
        painter.fillRect(
            QRectF(-1, y, 102, h),
            degrade(0, y, 0, y + h, rgba(couleur, 0), rgba(couleur, alpha)),
        )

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

    # 1.2 -- Le paysage de soie ------------------------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 80),
            degrade(0, 0, 0, 66, "#E2A24E", "#F2C672", "#FBE2A8", "#FFF4D6"),
        )
        alea = random.Random(1113)
        for _ in range(nombre(60)):  # trame de la soie
            y = alea.uniform(0, 56)
            x = alea.uniform(-5, 95)
            ligne(
                x,
                y,
                x + alea.uniform(8, 26),
                y,
                rgba(alea.choice(("#FFF6DC", "#C27E32")), 34),
                0.16,
            )
        x, y = SOLEIL
        halo(x, y, 24, 20, "#FFF2C2", 220)
        ovale(x, y, 6.2, 6.2, degrade(0, y - 6, 0, y + 6, "#FF7E4E", "#E2343E"))

    def nuee(x, y, e, sens=1, alpha=255):
        """Nuage de bon augure, en volutes."""
        with repere(x, y, e, 0, sens):
            corps = trace(
                (-9.0, 1.4),
                (-7.0, -1.0, -4.6, -0.2),
                (-4.4, -3.6, -1.0, -3.4),
                (0.6, -5.4, 3.0, -3.6),
                (6.0, -4.0, 5.8, -1.0),
                (9.0, -1.4, 11.4, 1.4),
                (4.0, 0.8, 1.0, 1.7),
                (-4.0, 2.6, -9.0, 1.4),
            )
            remplir(
                corps,
                degrade(
                    0,
                    -5,
                    0,
                    2.4,
                    rgba("#FFFFFF", alpha),
                    rgba("#FFF2DC", alpha),
                    rgba("#F2B28E", alpha),
                ),
            )
            for cx, cy, r in ((-1.4, -1.0, 1.7), (3.0, -1.4, 1.5)):
                spire = [
                    (
                        cx + (r - 0.13 * k) * math.cos(0.62 * k - 2.4),
                        cy + (r - 0.13 * k) * math.sin(0.62 * k - 2.4),
                    )
                    for k in range(11)
                ]
                trait(
                    trace(*lisser(spire, 3), ferme=False),
                    rgba("#E27E5E", 0.85 * alpha),
                    0.36,
                )
            trait(
                trace(
                    (-9.0, 1.4),
                    (-7.0, -1.0, -4.6, -0.2),
                    (-4.4, -3.6, -1.0, -3.4),
                    (0.6, -5.4, 3.0, -3.6),
                    (6.0, -4.0, 5.8, -1.0),
                    (9.0, -1.4, 11.4, 1.4),
                    ferme=False,
                ),
                rgba("#E27E5E", 0.8 * alpha),
                0.32,
            )

    def mont(cretes, base, tons, graine, encre=150):
        """Montagne d'azurite et de malachite : crêtes bombées, plis à l'encre."""
        alea = random.Random(graine)
        for x, y, l in sorted(cretes, key=lambda c: c[1]):
            h = base - y
            pts = lisser(
                [
                    (x - l, base),
                    (x - 0.72 * l, base - 0.34 * h),
                    (x - 0.46 * l, base - 0.52 * h),
                    (x - 0.3 * l, base - 0.84 * h),
                    (x, y),
                    (x + 0.24 * l, base - 0.9 * h),
                    (x + 0.42 * l, base - 0.6 * h),
                    (x + 0.74 * l, base - 0.4 * h),
                    (x + l, base),
                ],
                6,
            )
            forme = trace(*pts)
            remplir(forme, degrade(0, y, 0, base, *tons))
            with decoupe(forme):
                remplir(
                    trace(
                        (x, y - 1),
                        (x + 0.1 * l, base - 0.55 * h, x + 0.3 * l, base),
                        (x + 1.2 * l, base),
                        (x + 1.2 * l, y - 1),
                    ),
                    rgba("#1E3E7E", 42),
                )
                plis = QPainterPath()
                for k in range(9):
                    d = (k - 4) / 4.4
                    t = alea.uniform(0.02, 0.2)
                    x0, y0 = x + 0.34 * d * l * t * 3, y + h * (
                        0.04 + 0.5 * abs(d) ** 1.4
                    )
                    plis.moveTo(x0, y0)
                    plis.quadTo(
                        x0 + 0.18 * d * l,
                        y0 + 0.2 * h,
                        x0 + (0.34 * d + alea.uniform(-0.04, 0.04)) * l,
                        y0 + alea.uniform(0.34, 0.5) * h,
                    )
                trait(plis, rgba("#123E6E", 0.62 * encre), 0.24)
            trait(
                trace(*pts[: len(pts) * 3 // 4], ferme=False),
                rgba("#12385E", encre),
                0.3,
            )

    LOIN = ("#5E9ECE", "#7EC2C2", "#C2DEB2", "#FBE8BE")
    MOYEN = ("#1E66B2", "#2E8EB2", "#4EB298", "#BEDC9E")
    PRES = ("#1E5EAA", "#1E8E92", "#3EA67A", "#8EC87E")

    def montagnes():
        mont(
            (
                (30.0, 25.0, 8.0),
                (72.0, 20.0, 9.0),
                (92.0, 24.0, 10.0),
                (62.0, 27.0, 7.0),
                (4.0, 25.0, 9.0),
            ),
            50,
            LOIN,
            1,
            80,
        )
        brume(30, 34, "#FFF6DC", 200)
        mont(
            (
                (12.0, 28.0, 10.0),
                (24.0, 34.0, 9.0),
                (66.0, 29.6, 9.0),
                (79.0, 25.6, 10.0),
                (96.0, 31.0, 10.0),
                (88.0, 34.0, 8.0),
            ),
            60,
            MOYEN,
            2,
            150,
        )

    def crete(axe, base, tons, graine):
        """Ligne de collines proches, plissées à l'encre."""
        alea = random.Random(graine)
        forme = trace(*axe, (axe[-1][0], base), (axe[0][0], base))
        remplir(forme, degrade(0, min(y for _, y in axe), 0, base, *tons))
        with decoupe(forme):
            plis = QPainterPath()
            for x, y in axe[2::3]:
                d = alea.uniform(-2.2, 2.2)
                plis.moveTo(x, y + 0.8)
                plis.quadTo(x + 0.2 * d, y + 3.0, x + d, y + alea.uniform(4.0, 7.0))
            trait(plis, rgba("#123E6E", 120), 0.26)

    def temple_du_ciel():
        """Trois toits bleus en ombrelle, posés sur leurs terrasses de marbre."""
        for k, l in enumerate((13.0, 11.0, 9.0)):
            remplir(
                rect(-l, -1.5 * (k + 1), 2 * l, 1.5),
                degrade(-l, 0, l, 0, "#FFFFFF", "#F2E6D6", "#C2B2B2"),
            )
            for j in range(int(2.4 * l)):
                ligne(
                    -l + 0.4 + j * 0.83,
                    -1.5 * (k + 1),
                    -l + 0.4 + j * 0.83,
                    -1.5 * (k + 1) - 0.8,
                    "#FFFFFF",
                    0.3,
                )
        y = -4.5
        for l, h, r in ((5.6, 3.4, 7.8), (4.6, 2.0, 6.4), (3.4, 1.8, 5.0)):
            remplir(
                rect(-l, y - h, 2 * l, h),
                degrade(-l, 0, l, 0, "#E2524E", "#C2283E", "#8E1E3E"),
            )
            for k in range(6):
                x = -l + 2 * l * (k + 0.5) / 6
                remplir(
                    rect(x - 0.3 * l / 2.2, y - 0.82 * h, 0.6 * l / 2.2, 0.62 * h),
                    "#FFD27E",
                )
            remplir(rect(-l, y - h, 2 * l, 0.6), "#2E9E8E")
            y -= h
            haut, som = (4.4, 0.07) if r < 5.5 else (2.0, 0.42)
            toit = trace(
                (-r, y + 0.5),
                (-(0.2 + som) * r, y - 0.2, -som * r, y - haut),
                (som * r, y - haut),
                ((0.2 + som) * r, y - 0.2, r, y + 0.5),
                (0, y + 1.5, -r, y + 0.5),
            )
            remplir(toit, degrade(-r, 0, r, 0, "#5E8EE2", "#2E56B2", "#1E3278"))
            with decoupe(toit):
                for k in range(-6, 7):
                    ligne(
                        0.162 * som * k * r,
                        y - haut,
                        0.166 * k * r,
                        y + 1.2,
                        rgba("#A8C6F6", 130),
                        0.2,
                    )
            trait(
                trace((-r, y + 0.5), (0, y + 1.5, r, y + 0.5), ferme=False),
                "#FFD24E",
                0.4,
            )
            y -= haut - 0.3
        ovale(0, y - 0.9, 0.8, 1.0, "#FFC83E")
        ovale(-0.2, y - 1.2, 0.24, 0.3, "#FFFFFF")

    def muraille(points, ep, tours):
        """La Grande Muraille au loin, posée sur les crêtes."""
        axe = lisser(points, 8)
        trait(
            trace(*[(x, y + 1.0 * ep) for x, y in axe], ferme=False),
            "#8E6A5E",
            1.5 * ep,
        )
        trait(
            trace(*[(x, y + 0.4 * ep) for x, y in axe], ferme=False),
            "#D2A67E",
            1.5 * ep,
        )
        trait(trace(*axe, ferme=False), "#FFECC6", 0.6 * ep)
        for x, y in axe[::2]:
            remplir(rect(x - 0.22 * ep, y - 0.75 * ep, 0.44 * ep, 0.6 * ep), "#F2D2A2")
        for x, y, e in tours:
            with repere(x, y, e):
                remplir(
                    rect(-1.9, -4.2, 3.8, 5.6),
                    degrade(-1.9, 0, 1.9, 0, "#FFE2B2", "#D2A67E", "#8E6A62"),
                )
                for k in range(4):
                    remplir(
                        rect(-2.2 + 1.2 * k, -5.2, 0.8, 1.2),
                        degrade(-2, 0, 2, 0, "#FFECC6", "#B28E72"),
                    )
                for d in (-0.95, 0.75):
                    remplir(
                        trace(
                            (d - 0.36, -0.8),
                            (d - 0.36, -2.0),
                            (d, -2.7, d + 0.36, -2.0),
                            (d + 0.36, -0.8),
                        ),
                        "#5E3E4E",
                    )

    def pin():
        """Pin des monts Huangshan : plateaux d'aiguilles."""
        branche(
            [(104, 21.0), (96.0, 15.6), (88.0, 13.4), (80.0, 8.0)],
            (1.8, 1.3, 0.9, 0.3),
            "#4E3036",
            "#7E4E42",
            "#B27E5E",
        )
        branche(
            [(93.0, 14.8), (92.0, 9.0), (95.6, 4.0)],
            (0.9, 0.6, 0.2),
            "#4E3036",
            "#7E4E42",
            "#B27E5E",
        )
        alea = random.Random(8)
        for x, y, l in (
            (80.0, 7.4, 6.4),
            (87.6, 11.6, 6.0),
            (95.6, 3.4, 7.0),
            (98.6, 11.6, 6.6),
        ):
            remplir(
                trace(
                    (x - l, y + 0.7),
                    (x - 0.7 * l, y - 1.6, x - 0.24 * l, y - 1.7),
                    (x + 0.1 * l, y - 3.0, x + 0.46 * l, y - 1.6),
                    (x + 0.86 * l, y - 1.4, x + l, y + 0.7),
                    (x, y + 1.6, x - l, y + 0.7),
                ),
                degrade(0, y - 3, 0, y + 1.4, "#2E9E7E", "#12605E"),
            )
            for c in ("#0E4E56", "#5EC29A"):
                lot = QPainterPath()
                for _ in range(nombre(30)):
                    t = alea.uniform(-0.94, 0.94)
                    px, py = x + t * l, y + 0.5 - 2.2 * (1 - t * t) * alea.random()
                    lot.moveTo(px, py)
                    lot.lineTo(px + 0.7 * t + alea.uniform(-0.2, 0.2), py - 1.1)
                trait(lot, c, 0.2)

    # 1.3 -- Le chemin de ronde ------------------------------------------------

    def tour_de_guet():
        """Tour de brique, à droite, avec son pavillon."""
        remplir(
            rect(82.4, 45.0, 20, 36),
            degrade(82, 0, 101, 0, "#F2C28E", "#C28E6E", "#8E5E5A"),
        )
        moellons(
            rect(82.4, 45.0, 20, 36),
            (82.4, 45.0, 102, 81),
            2.5,
            1.3,
            ("#F2C692", "#D2A078", "#C28E6E", "#E2B286"),
            "#9E6E5E",
            3,
            150,
        )
        painter.fillRect(
            QRectF(82.4, 45.0, 20, 36),
            degrade(
                82,
                0,
                101,
                0,
                rgba("#FFE2B2", 90),
                rgba("#5E2E4E", 0),
                rgba("#5E2E4E", 120),
            ),
        )
        for k in range(5):
            remplir(
                rect(81.6 + 4.6 * k, 41.8, 2.9, 3.6),
                degrade(82, 0, 101, 0, "#FFDCA8", "#B2826A"),
            )
        remplir(rect(81.4, 45.0, 21, 1.1), "#FFE8C2")
        for x in (87.6, 95.4):
            remplir(
                trace(
                    (x - 1.7, 56.0),
                    (x - 1.7, 51.0),
                    (x, 48.4, x + 1.7, 51.0),
                    (x + 1.7, 56.0),
                ),
                "#FFE2B2",
            )
            remplir(
                trace(
                    (x - 1.2, 56.0),
                    (x - 1.2, 51.2),
                    (x, 49.2, x + 1.2, 51.2),
                    (x + 1.2, 56.0),
                ),
                "#4E2E42",
            )

    def rempart():
        """Parapet du fond, dallage et créneaux."""
        fond = rect(-1, 71.0, 102, 9.0)
        remplir(fond, degrade(0, 71, 0, 80, "#E2B68E", "#A87A68"))
        moellons(
            fond,
            (-1, 71.0, 101, 80),
            4.2,
            1.8,
            ("#E8BE94", "#D2A27E", "#C2906E", "#F2D0A2"),
            "#8E6256",
            7,
            190,
        )
        for k in range(13):
            x = -2.4 + 8.4 * k
            remplir(
                rect(x, 66.4, 5.2, 5.0), degrade(0, 66.4, 0, 71.4, "#F2CE9E", "#C2927A")
            )
            remplir(rect(x - 0.3, 65.6, 5.8, 1.2), "#FFECC8")
            ligne(x + 0.2, 69.0, x + 5.0, 69.0, rgba("#8E6256", 170), 0.24)
            ligne(x + 2.6, 66.8, x + 2.6, 69.0, rgba("#8E6256", 170), 0.24)
        remplir(rect(-1, 70.8, 102, 0.9), "#FFECC8")
        sol = rect(-1, 79.6, 102, 14)
        remplir(sol, degrade(0, 79.6, 0, 93, "#B28672", "#E2B894", "#F2CEA6"))
        for y, a in ((81.4, 90), (84.0, 110), (87.4, 130), (91.4, 150)):
            ligne(-1, y, 101, y, rgba("#8E5E56", a), 0.2 + 0.0012 * a)
        for k in range(-14, 15):
            ligne(50 + 6.0 * k, 79.8, 50 + 9.4 * k, 93, rgba("#8E5E56", 105), 0.26)

    # 1.4 -- Les guerriers de terre cuite --------------------------------------

    def membre(points, largeurs, couleur):
        """Bras ou jambe, articulation arrondie."""
        p = ruban(lisser(points, 8), largeurs)
        p.addEllipse(QPointF(*points[0]), largeurs[0], largeurs[0])
        p.setFillRule(Qt.FillRule.WindingFill)
        remplir(p, couleur)

    ARGILE = ("#EAD2B8", "#BE9A86", "#82645E", "#46323C")

    FELURES = (  # une sur la tête, une sur le corps
        (
            ((-2.4, -2.0), (-1.5, -1.6), (-1.7, -0.9)),
            ((6.9, -11.9), (6.3, -11.1), (7.0, -10.5), (6.2, -9.8)),
        ),
        (
            ((1.5, -4.4), (1.0, -3.4), (1.7, -2.8), (1.3, -2.1)),
            ((-4.0, -11.6), (-3.0, -10.8), (-3.4, -9.8), (-2.2, -9.0)),
        ),
        (
            ((2.4, 0.6), (1.6, 0.9), (1.9, 1.6)),
            ((-3.4, -7.4), (-2.6, -6.6), (-3.2, -5.8)),
        ),
        (
            ((-0.3, -2.9), (0.2, -2.2), (-0.3, -1.7), (0.1, -1.0)),
            ((5.4, -12.4), (6.2, -11.6), (5.8, -10.6)),
        ),
        (
            ((-2.6, 0.7), (-1.8, 1.0), (-2.1, 2.0), (-1.5, 2.9)),
            ((1.0, -13.4), (1.8, -12.2), (1.2, -11.2), (2.4, -10.2)),
        ),
    )

    def tete_guerrier(v):
        """Origine au centre du visage ; v choisit coiffure, moustache et humeur."""
        clair, ton, ombre, noir = ARGILE
        coiffe, poil, humeur, large, fente = v
        l = 2.7 * large
        # Chignon ou bonnet
        if coiffe == "bonnet":
            remplir(
                trace(
                    (-l - 0.3, -0.8),
                    (-l - 0.2, -4.6, 0, -4.7),
                    (l + 0.2, -4.6, l + 0.3, -0.8),
                ),
                degrade(-l, 0, l, 0, ombre, ton, ombre),
            )
            remplir(
                trace(
                    (-1.7, -4.2),
                    (-2.4, -6.2, -0.8, -6.6),
                    (0, -5.6),
                    (
                        0.8,
                        -6.6,
                        2.4,
                        -6.2,
                    ),
                    (1.7, -4.2),
                ),
                ombre,
            )
        else:
            x = {"droite": 1.5, "gauche": -1.5, "centre": 0.0}[coiffe]
            ovale(0, -1.6, l + 0.3, 2.9, ombre)
            ovale(x, -4.9, 1.45, 1.35, noir)
            ovale(x - 0.2, -5.1, 1.1, 1.0, ombre)
            remplir(rect(x - 1.3, -4.3, 2.6, 0.7), "#C2464E")
        for s in (-1, 1):
            ovale(s * (l + 0.1), 0.2, 0.6, 1.0, ton)
        remplir(
            trace(
                (-l, -1.6),
                (-l - 0.1, 2.4, -1.5 * large, 3.5),
                (0, 4.4, 1.5 * large, 3.5),
                (l + 0.1, 2.4, l, -1.6),
                (0, -3.0, -l, -1.6),
            ),
            degrade(-l, 0, l, 0, ton, clair, ton),
        )
        for s in (-1, 1):  # yeux et sourcils
            if humeur == "ravi":
                courbe(
                    s * 1.2 - 0.7, 0.1, s * 1.2, -0.8, s * 1.2 + 0.7, 0.1, noir, 0.36
                )
            else:
                ovale(s * 1.2, -0.2, 0.74, 0.62, "#FFF6E2")
                ovale(
                    s * 1.2 + (0.2 if humeur != "tire" else 0), -0.2, 0.36, 0.42, noir
                )
            courbe(s * 0.5, -1.4, s * 1.4, -2.0, s * 2.1, -1.2, ombre, 0.4)
        remplir(
            trace((-0.3, -0.4), (0.3, -0.4), (0.7, 1.2), (0, 1.5, -0.7, 1.2)),
            ombre if humeur == "tire" else mix(ton, ombre, 0.45),
        )
        trait(trace(*FELURES[fente][0], ferme=False), rgba(noir, 210), 0.24)
        # Bouche
        if humeur in ("chante", "ravi"):
            remplir(
                trace(
                    (-1.1, 2.0),
                    (0, 1.7, 1.1, 2.0),
                    (0.9, 3.5, 0, 3.5),
                    (-0.9, 3.5, -1.1, 2.0),
                ),
                "#6E2A32",
            )
            remplir(
                trace((-0.8, 2.0), (0, 1.8, 0.8, 2.0), (0.7, 2.4), (-0.7, 2.4)),
                "#FFF6E2",
            )
        elif humeur == "tire":
            courbe(-1.0, 2.2, 0, 2.9, 1.0, 2.2, noir, 0.3)
            remplir(
                trace(
                    (0.0, 2.5), (1.0, 2.3), (1.1, 3.6, 0.6, 3.6), (0.1, 3.5, 0.0, 2.5)
                ),
                "#E2646E",
            )
        else:
            courbe(-1.0, 2.2, 0.2, 3.0, 1.2, 1.9, noir, 0.36)
        # Moustache, barbiche
        if poil in ("moustache", "les deux"):
            for s in (-1, 1):
                remplir(
                    trace(
                        (0.1 * s, 1.5),
                        (1.2 * s, 1.2, 2.2 * s, 2.0),
                        (2.5 * s, 1.8, 2.7 * s, 1.2),
                        (2.5 * s, 2.8, 1.6 * s, 2.5),
                        (0.8 * s, 2.2, 0.1 * s, 1.5),
                    ),
                    noir,
                )
        if poil == "longue":
            for s in (-1, 1):
                remplir(
                    trace(
                        (0.1 * s, 1.4),
                        (1.8 * s, 1.1, 2.3 * s, 2.6),
                        (2.5 * s, 4.2, 2.1 * s, 6.0),
                        (1.7 * s, 4.4, 1.5 * s, 3.0),
                        (1.0 * s, 2.2, 0.1 * s, 1.4),
                    ),
                    noir,
                )
        if poil in ("barbiche", "les deux"):
            remplir(
                trace(
                    (-0.7, 3.6), (0.7, 3.6), (0.4, 5.0, 0, 5.6), (-0.4, 5.0, -0.7, 3.6)
                ),
                noir,
            )

    def poigne(x, y, teinte):
        """Manchette peinte et poing serré sur la hampe (x = 4,8)."""
        clair, noir = ARGILE[0], ARGILE[3]
        s = 1 if x < 4.8 else -1
        ovale(x - 0.1 * s, y - 0.1, 0.9, 1.12, teinte)
        ovale(4.8, y - 0.3, 1.3, 1.2, clair)
        for k in range(3):
            ovale(5.0, y - 1.0 + 0.72 * k, 1.05, 0.4, mix(clair, "#FFFFFF", 0.2))
            ligne(
                4.2,
                y - 0.64 + 0.72 * k,
                5.9,
                y - 0.64 + 0.72 * k,
                rgba(noir, 130),
                0.16,
            )

    def guerrier(v, pas, bras, decapite=False):
        """Soldat en cuirasse à lamelles, pieds à la hauteur 0, mains sur la hampe (x = 4,8)."""
        clair, ton, ombre, noir = ARGILE
        ovale(0.4, 0.3, 5.0, 0.9, rgba("#5E2E3E", 110))
        # Jambes : une posée, l'autre levée
        fixe, levee = (-1.7, 1.9) if pas > 0 else (1.9, -1.7)
        remplir(
            trace(
                (fixe - 2.4, -0.9),
                (fixe + 3.2, -0.9),
                (fixe + 3.5, 0.7),
                (fixe - 2.7, 0.7),
            ),
            degrade(0, -0.9, 0, 0.7, clair, ton, ombre),
        )
        ligne(fixe - 2.4, -0.7, fixe + 3.2, -0.7, "#FFF2E2", 0.3)
        membre(
            [(fixe, -7.0), (fixe - 0.2, -4.2), (fixe, -1.8)],
            (1.9, 1.5, 1.2),
            degrade(fixe - 2, 0, fixe + 2, 0, ombre, ton),
        )
        remplir(
            trace(
                (fixe - 1.3, -0.8),
                (fixe - 1.4, -2.8),
                (fixe + 1.0, -2.8),
                (fixe + 2.7, -1.8, fixe + 2.7, -0.8),
            ),
            noir,
        )
        genou = levee + 2.2 * (1 if pas > 0 else -1)
        membre(
            [(levee, -7.4), (genou, -5.8), (genou - 0.5, -2.8)],
            (1.95, 1.6, 1.2),
            degrade(genou - 2.4, 0, genou + 2.0, 0, ton, clair),
        )
        with repere(genou - 0.5, -2.4, 1, 16 if pas > 0 else -10):
            remplir(
                trace((-1.3, 1.4), (-1.3, -0.8), (1.1, -0.8), (2.6, 0.4, 2.6, 1.4)),
                noir,
            )
        for x, y in (
            (fixe, -4.4),
            (fixe, -3.5),
            (genou - 0.2, -4.6),
            (genou - 0.3, -3.8),
        ):  # jambières lacées
            ligne(x - 1.4, y, x + 1.3, y + 0.3, rgba(noir, 150), 0.24)
        # Tunique
        remplir(
            trace(
                (-3.4, -11.0),
                (3.4, -11.0),
                (5.0, -5.4),
                (2.6, -4.7),
                (0, -5.5),
                (-2.6, -4.7),
                (-5.0, -5.4),
            ),
            degrade(-5, 0, 5, 0, ombre, ton, clair, ton),
        )
        for x in (-2.8, -1.0, 1.0, 2.8):
            ligne(0.7 * x, -8.0, x, -5.2, rgba(noir, 130), 0.26)
        # Restes de peinture au bas de la tunique
        for xa, ya, xb, yb in (
            (-4.6, -5.7, -3.2, -5.2),
            (-1.9, -5.4, 0.6, -5.8),
            (1.8, -5.4, 2.8, -5.2),
            (3.6, -5.4, 4.5, -5.8),
        ):
            ligne(xa, ya, xb, yb, bras[1], 0.8)
        # Cuirasse
        plastron = trace(
            (-3.7, -13.8),
            (0, -14.8, 3.7, -13.8),
            (4.2, -11.0, 3.8, -8.4),
            (2.0, -7.2),
            (-2.0, -7.2),
            (-3.8, -8.4),
            (-4.2, -11.0, -3.7, -13.8),
        )
        remplir(plastron, degrade(-4, -14, 4, -8, ton, clair, ton, ombre))
        with decoupe(plastron):
            for j in range(5):
                y = -13.6 + 1.42 * j
                ligne(-5, y, 5, y, rgba(noir, 165), 0.3)
                for k in range(-3, 4):
                    x = 1.4 * k + 0.7 * (j % 2)
                    ligne(x, y, x, y + 1.42, rgba(noir, 130), 0.24)
                    ovale(x + 0.7, y + 0.66, 0.24, 0.24, "#FFE2B2")
        # Foulard, trace de peinture d'origine
        teinte = bras[1]
        remplir(
            trace(
                (-2.7, -14.4),
                (0, -13.0, 2.7, -14.4),
                (2.2, -12.6),
                (0, -11.8, -2.2, -12.6),
            ),
            teinte,
        )
        # Bras vers la hampe
        h = bras[0]
        if decapite:
            membre(
                [(-3.2, -13.0), (-6.6, -11.2), (-7.6, -7.0)],
                (1.5, 1.4, 1.1),
                degrade(-9, 0, -2, 0, ton, clair, ton),
            )
        else:
            membre(
                [(-3.2, -12.8), (-0.6, -9.4), (3.7, h + 4.4)],
                (1.5, 1.3, 0.95),
                degrade(-4, -13, 4, -9, ton, clair, ton),
            )
            poigne(3.2, h + 4.5, teinte)
        membre(
            [(3.2, -13.0), (6.5, -10.6), (5.4, h + 0.6)],
            (1.5, 1.3, 0.95),
            degrade(3, 0, 8, 0, clair, ton, ombre),
        )
        poigne(5.2, h + 0.6, teinte)
        trait(trace(*FELURES[v[4]][1], ferme=False), noir, 0.26)
        courbe(6.0, -12.2, 7.0, -11.6, 7.6, -10.6, rgba(noir, 120), 0.22)
        # Tête
        if decapite:
            ovale(0, -14.5, 1.5, 0.7, noir)
            with repere(-4.6, -7.0, 0.94, -10):
                tete_guerrier(v)
            membre(
                [(-7.7, -7.2), (-8.0, -4.2), (-6.4, -2.9)],
                (1.1, 1.1, 0.95),
                degrade(-9, 0, -4, 0, ton, clair),
            )
            courbe(-8.5, -9.0, -7.6, -8.8, -6.6, -9.2, rgba(noir, 130), 0.24)
            courbe(-8.6, -7.8, -7.8, -7.4, -6.8, -7.8, rgba(noir, 130), 0.24)
            ovale(-7.6, -3.4, 1.1, 1.1, teinte)
            for k in range(3):
                ovale(
                    -5.9 + 0.25 * k,
                    -4.9 + 0.9 * k,
                    1.35,
                    0.5,
                    mix(clair, "#FFFFFF", 0.2),
                )
                ligne(
                    -7.0 + 0.25 * k,
                    -4.45 + 0.9 * k,
                    -4.9 + 0.25 * k,
                    -4.45 + 0.9 * k,
                    rgba(noir, 130),
                    0.18,
                )
        else:
            remplir(rect(-1.3, -15.6, 2.6, 2.0), ombre)
            with repere(0, -18.2, 1, 5 * (1 if pas > 0 else -1)):
                tete_guerrier(v)

    # 1.5 -- Le dragon ---------------------------------------------------------

    AXE = lisser(
        [
            (8.4, 23.4),
            (3.8, 29.0),
            (5.2, 39.6),
            (13.6, 49.8),
            (20.4, 47.8),
            (26.2, 42.4),
            (32.0, 44.0),
            (38.0, 50.6),
            (44.0, 49.4),
            (49.8, 42.6),
            (55.2, 38.8),
            (61.0, 36.8),
            (66.0, 38.4),
        ],
        9,
    )
    EPAISSEUR = (0.5, 1.4, 2.6, 3.6, 4.0, 4.1, 4.2, 4.2, 4.2, 4.2, 4.2, 4.3, 4.6)

    def largeur(i):
        t = i / (len(AXE) - 1) * (len(EPAISSEUR) - 1)
        k = min(int(t), len(EPAISSEUR) - 2)
        return EPAISSEUR[k] + (EPAISSEUR[k + 1] - EPAISSEUR[k]) * (t - k)

    def repere_corps(i):
        """Point, tangente et normale (vers le ventre) de l'axe."""
        (xa, ya), (xb, yb) = AXE[max(0, i - 1)], AXE[min(len(AXE) - 1, i + 1)]
        d = math.hypot(xb - xa, yb - ya) or 1
        return *AXE[i], (xb - xa) / d, (yb - ya) / d

    def dragon():
        """Corps de soie rouge, écailles d'or, crête et franges."""
        n = len(AXE)
        for i in range(3, n - 5, 2):  # crête de flammes
            x, y, tx, ty = repere_corps(i)
            l = largeur(i)
            a = math.degrees(math.atan2(-tx, ty)) - 26
            plume(
                x + ty * 0.8 * l,
                y - tx * 0.8 * l,
                a,
                0.9 + 0.86 * l,
                0.27 * l,
                "#FFC23E" if i % 4 == 1 else "#1E9E8E",
            )
        for i in range(6, n - 4):  # franges du ventre
            x, y, tx, ty = repere_corps(i)
            l = largeur(i)
            px, py = x - ty * 0.86 * l, y + tx * 0.86 * l
            ligne(
                px,
                py,
                px - 0.5 * tx - ty * 0.9,
                py + tx * 1.5,
                "#FFF2D2" if i % 2 else "#FFC23E",
                0.5,
            )
        corps = ruban(AXE, EPAISSEUR)
        remplir(corps, "#D21E32")
        remplir(ruban(AXE, EPAISSEUR, -1.0, -0.3), "#F2464A")
        remplir(ruban(AXE, EPAISSEUR, 0.52, 1.0), "#FFC23E")
        remplir(ruban(AXE, EPAISSEUR, 0.86, 1.0), "#E2862E")
        for i in range(5, n - 2, 2):
            x, y, tx, ty = repere_corps(i)
            l = largeur(i)
            for j, u in enumerate((-0.78, -0.34, 0.1)):  # écailles
                px, py = x - ty * u * l + (0.9 * tx if j % 2 else 0), y + tx * u * l + (
                    0.9 * ty if j % 2 else 0
                )
                with repere(px, py, l / 4.2, math.degrees(math.atan2(ty, tx))):
                    remplir(
                        trace(
                            (0.9, -0.95),
                            (-1.3, -0.9, -1.3, 0),
                            (-1.3, 0.9, 0.9, 0.95),
                            (0.1, 0, 0.9, -0.95),
                        ),
                        "#FFB83E" if (i // 2 + j) % 3 else "#FFE28E",
                    )
            ligne(
                x - ty * 0.56 * l,
                y + tx * 0.56 * l,
                x - ty * 0.98 * l,
                y + tx * 0.98 * l,
                rgba("#B2521E", 190),
                0.28,
            )
        # Houppe de la queue
        for k, a in enumerate((-92, -8, -72, -28, -50)):
            plume(
                8.0,
                24.0,
                a,
                6.4 if k > 3 else 5.2,
                1.15,
                ("#FFC23E", "#1E9E8E", "#F2464A")[k % 3],
            )

    def collier(i):
        """Anneau de fourrure blanche, là où s'accroche la hampe."""
        x, y, tx, ty = repere_corps(i)
        l = largeur(i)
        for k in range(9):
            u = -1.06 + 2.12 * k / 8
            ovale(
                x - ty * u * l,
                y + tx * u * l,
                0.95,
                0.95,
                "#FFFFFF" if k % 2 else "#EADCE2",
            )

    def tete_dragon():
        """Tournée vers la droite, la perle en ligne de mire."""
        for rang, (r, l, w) in enumerate(
            ((1.0, 11.4, 1.7), (1.4, 9.0, 1.5), (1.8, 6.6, 1.3))
        ):  # crinière
            for k in range(9):
                a = 96 + 21 * k + 9 * rang
                plume(
                    r * math.cos(math.radians(a)),
                    -1.4 + r * math.sin(math.radians(a)),
                    a,
                    l,
                    w,
                    (
                        ("#0E7E7A", "#1E9E8E"),
                        ("#FFB22E", "#FFD866"),
                        ("#D21E32", "#F2585A"),
                    )[rang][k % 2],
                )
        # Bois
        for d, c in ((1.6, "#B26E1E"), (0.0, "#FFC83E")):
            for pts, w in (
                ([(2.0, -7.4), (-0.6, -12.4), (-6.0, -15.4)], (1.1, 0.9, 0.2)),
                ([(-0.6, -12.0), (0.4, -15.4), (-1.0, -18.0)], (0.8, 0.6, 0.15)),
            ):
                remplir(ruban(lisser([(x + d, y) for x, y in pts], 7), w), c)
        # Mâchoire inférieure, langue
        remplir(
            trace(
                (0.6, 1.0),
                (4.0, 8.6, 11.0, 9.4),
                (15.6, 9.6, 17.0, 6.6),
                (15.4, 5.6),
                (10.0, 6.4, 6.4, 0.4),
            ),
            degrade(0, 1, 0, 9.6, "#F2464A", "#C2182E", "#8E1230"),
        )
        remplir(
            trace(
                (4.6, 0.6),
                (8.0, 6.6, 15.6, 6.2),
                (17.6, 2.0, 15.8, -2.4),
                (10.0, -1.2, 4.6, 0.6),
            ),
            "#5E1230",
        )
        remplir(
            trace(
                (6.4, 2.6),
                (10.0, 6.0, 14.0, 4.8),
                (18.0, 4.0, 20.4, 6.6),
                (19.4, 2.6, 15.0, 2.0),
                (10.0, 1.6, 6.4, 2.6),
            ),
            degrade(6, 0, 20, 0, "#FF7E8E", "#F2465E"),
        )
        for x in (9.4, 11.6, 13.8):
            remplir(trace((x - 0.8, 6.0), (x + 0.1, 3.7), (x + 0.9, 6.1)), "#FFFFFF")
        # Barbe
        for k in range(7):
            plume(
                5.0 + 1.6 * k,
                8.2 + 0.36 * min(k, 3),
                104 - 7 * k,
                5.4 - 0.34 * k,
                0.86,
                "#FFFFFF" if k % 2 else "#E8DCEA",
            )
        # Crâne et museau
        crane = trace(
            (-3.4, 1.4),
            (-6.0, -6.0, 0.0, -9.0),
            (4.6, -10.8, 7.6, -7.4),
            (9.6, -5.4, 12.0, -6.8),
            (14.4, -9.4, 17.6, -7.4),
            (20.4, -5.4, 18.4, -2.6),
            (16.6, -0.6, 13.6, -1.6),
            (9.0, -2.2, 6.4, 1.0),
            (3.0, 4.6, -3.4, 1.4),
        )
        remplir(crane, degrade(0, -10, 2, 4, "#FF6E5E", "#E2283A", "#A8162E"))
        for x, h in ((9.8, 2.3), (12.2, 2.9), (14.8, 2.3)):
            remplir(trace((x - 0.95, -1.9), (x, -1.9 + h), (x + 0.95, -1.7)), "#FFFFFF")
        trait(
            trace(
                (6.4, 1.0),
                (9.0, -2.2, 13.6, -1.6),
                (16.6, -0.6, 18.4, -2.6),
                ferme=False,
            ),
            "#FFC83E",
            1.0,
        )
        # Naseaux en volutes
        ovale(16.4, -6.0, 2.0, 1.7, "#FFC83E")
        ovale(16.8, -5.7, 0.95, 0.8, "#5E1230")
        ovale(12.8, -6.6, 1.1, 0.9, "#FFC83E")
        # Joue
        for k in range(4):
            plume(
                -1.6 + 1.4 * k,
                1.4 + 0.5 * k,
                122 - 12 * k,
                4.4,
                1.0,
                "#1E9E8E" if k % 2 else "#FFC83E",
            )
        # Yeux
        for x, y, r in ((8.4, -8.2, 1.9), (3.6, -5.6, 2.7)):
            ovale(x, y, r + 0.6, r + 0.6, "#FFC83E")
            ovale(x, y, r, r, "#FFFFFF")
            ovale(x + 0.34 * r, y + 0.02 * r, 0.56 * r, 0.6 * r, "#2A1424")
            ovale(x + 0.5 * r, y - 0.24 * r, 0.2 * r, 0.2 * r, "#FFFFFF")
        for k in range(4):  # sourcil de flammes
            plume(
                6.4 - 1.5 * k,
                -8.4 - 0.1 * k,
                -128 - 13 * k,
                4.6,
                0.95,
                "#1E9E8E" if k % 2 else "#5ED2B2",
            )
        # Moustaches
        for pts in (
            [(17.6, -4.4), (22.4, -7.6), (24.6, -3.0), (28.0, -4.6)],
            [(16.4, -3.2), (21.0, -1.0), (23.0, 3.4), (26.8, 2.6)],
        ):
            remplir(ruban(lisser(pts, 8), (0.62, 0.5, 0.36, 0.08)), "#FFC83E")

    def perle(x, y):
        """La perle enflammée que poursuit le dragon."""
        halo(x, y, 9, 9, "#FFF6C2", 235)
        for k in range(9):
            plume(
                x,
                y,
                -90 + 40 * k + 12,
                5.4 if k % 2 else 4.4,
                1.0,
                "#F2582E" if k % 2 else "#FFB83E",
            )
        ovale(
            x,
            y,
            2.7,
            2.7,
            radial(x - 0.8, y - 0.9, 3.8, "#FFFFFF", "#FFF0D2", "#F2B2A2"),
        )
        ovale(x - 0.9, y - 1.0, 0.7, 0.6, "#FFFFFF")

    # 1.6 -- Les pandas --------------------------------------------------------

    def panda():
        """Il court devant, bambou au coin des lèvres. Pieds à la hauteur 0."""
        noir, blanc = "#2A2434", "#FFFFFF"
        ovale(0, 0.3, 9, 1.3, rgba("#5E2E3E", 120))
        membre(
            [(-3.4, -6.4), (-6.6, -4.6), (-7.0, -1.6)],
            (3.6, 3.1, 2.5),
            degrade(-9, 0, -2, 0, noir, "#4E465E"),
        )
        ovale(-7.0, -2.4, 2.9, 2.5, noir)
        ovale(-8.0, -1.3, 3.2, 1.6, noir)
        membre(
            [(3.4, -6.4), (4.6, -4.0), (3.8, -1.8)],
            (3.7, 3.2, 2.6),
            degrade(1, 0, 8, 0, "#4E465E", noir),
        )
        ovale(2.8, -1.4, 3.5, 1.7, noir)
        ovale(0, -10.4, 7.4, 7.0, radial(-2, -12, 10, blanc, "#F6EEF2", "#CABED2"))
        remplir(
            trace((-6.6, -13.8), (0, -11.6, 6.6, -13.8), (5.4, -17.6), (-5.4, -17.6)),
            degrade(-7, 0, 7, 0, noir, "#453E54", noir),
        )
        # Bras gauche, vers le dragon
        membre(
            [(-5.0, -14.8), (-9.0, -15.6), (-11.0, -19.0)],
            (2.8, 2.5, 2.1),
            degrade(-12, 0, -4, 0, "#4E465E", noir),
        )
        ovale(-11.2, -19.6, 2.2, 2.2, noir)
        # Foulard
        remplir(
            trace(
                (-5.4, -16.8),
                (0, -13.6, 5.4, -16.8),
                (4.8, -14.6),
                (0, -11.8, -4.8, -14.6),
            ),
            degrade(-5, 0, 5, 0, "#F2585A", "#C2182E"),
        )
        # Tête
        with repere(-0.6, -21.4, 1, -7):
            for s in (-1, 1):
                ovale(5.7 * s, -5.6, 2.7, 2.7, noir)
                ovale(5.5 * s, -5.2, 1.4, 1.4, "#5E5470")
            ovale(0, 0, 7.8, 6.9, radial(-2.4, -2.6, 11, blanc, "#FBF4F6", "#D2C6DA"))
            for s in (-1, 1):
                with repere(3.0 * s, -0.6, 1, 34 * s):
                    ovale(0, 0, 1.9, 2.6, noir)
                ovale(2.8 * s, -0.9, 1.1, 1.2, blanc)
                ovale(2.8 * s - 0.35, -0.8, 0.66, 0.76, "#120C1A")
                ovale(2.8 * s - 0.55, -1.15, 0.22, 0.24, blanc)
                ovale(4.7 * s, 2.4, 1.4, 0.85, rgba("#FF8E9E", 150))
            remplir(
                trace(
                    (-1.2, 1.5),
                    (0, 1.0, 1.2, 1.5),
                    (0.7, 2.7, 0, 2.8),
                    (-0.7, 2.7, -1.2, 1.5),
                ),
                noir,
            )
            remplir(
                trace(
                    (-2.4, 3.3),
                    (0, 4.3, 2.4, 3.3),
                    (1.8, 6.0, 0, 6.0),
                    (-1.8, 6.0, -2.4, 3.3),
                ),
                "#7E1E32",
            )
            ovale(0, 5.3, 1.3, 0.65, "#FF8E9E")
            # Bambou
            ligne(-1.6, 4.4, -8.4, 7.4, "#4E9A36", 0.9)
            for x, y, a in (
                (-5.2, 5.9, 214),
                (-6.6, 6.6, 108),
                (-8.4, 7.4, 166),
                (-8.0, 7.2, 226),
                (-8.0, 7.2, 118),
            ):
                plume(x, y, a, 4.0, 0.72, "#6EBE46")

    def bras_panda():
        """La patte droite tient la hampe de la perle."""
        membre(
            [(5.2, -15.0), (9.0, -15.4), (9.2, -20.2)],
            (2.8, 2.5, 2.1),
            degrade(4, 0, 12, 0, "#453E54", "#2A2434"),
        )
        ovale(9.2, -20.8, 2.2, 2.2, "#2A2434")
        for k in range(3):
            ovale(8.0 + 1.1 * k, -22.2, 0.6, 0.6, "#453E54")

    def bebe():
        """Petit panda agrippé à la queue."""
        noir, blanc = "#2A2434", "#FFFFFF"
        ovale(0, 1.8, 3.4, 3.6, radial(-1, 0, 5, blanc, "#F6EEF2", "#CABED2"))
        for s in (-1, 1):
            membre(
                [(1.8 * s, 3.8), (2.9 * s, 5.2), (2.6 * s, 6.8)], (1.4, 1.2, 1.0), noir
            )
            membre(
                [(2.0 * s, 0.2), (2.6 * s, -1.6), (1.5 * s, -3.2)],
                (1.3, 1.1, 1.0),
                noir,
            )
            ovale(2.7 * s, -5.6, 1.3, 1.3, noir)
        ovale(0, -2.8, 3.7, 3.2, radial(-1, -4, 5, blanc, "#FBF4F6", "#D2C6DA"))
        for s in (-1, 1):
            ovale(1.45 * s, -2.9, 1.0, 1.25, noir)
            ovale(1.4 * s, -3.1, 0.5, 0.55, blanc)
            ovale(1.5 * s, -3.0, 0.28, 0.32, "#120C1A")
        ovale(0, -1.8, 0.55, 0.38, noir)
        ovale(0, -0.8, 0.5, 0.55, "#7E1E32")

    # 1.7 -- Frise et drapeau --------------------------------------------------

    def frise():
        """Porcelaine bleu et blanc : pivoines et rinceaux."""
        remplir(rect(-1, 92.9, 102, 8), degrade(0, 93, 0, 100, "#FFFFFF", "#EAF2FC"))
        bleu, moyen, pale = "#1E3E9E", "#4E7ED2", "#A8C6F2"
        pas = 100 / 6
        for k in range(-1, 7):
            x, s = pas * k, 1
            trait(
                trace(
                    (x, 96.6),
                    (x + 0.25 * pas, 96.6 + 5.0 * s, x + 0.5 * pas, 96.6),
                    (x + 0.75 * pas, 96.6 - 5.0 * s, x + pas, 96.6),
                    ferme=False,
                ),
                bleu,
                0.42,
            )
            for t, d in ((0.26, s), (0.74, -s)):
                px, py = x + t * pas, 96.6 + 2.4 * d
                for a in (-60, -20, 20, 60):
                    plume(
                        px, py, -90 * d + a, 2.7, 0.62, moyen if abs(a) < 30 else bleu
                    )
            corolle(x + 0.5 * pas, 96.6, 2.6, 8, 0, bleu, pale, 0.5)
            corolle(x + 0.5 * pas, 96.6, 1.5, 6, 20, moyen, "#FFFFFF", 0.56)
            ovale(x + 0.5 * pas, 96.6, 0.42, 0.42, bleu)
        for y in (93.7, 99.6):
            ligne(-1, y, 101, y, bleu, 0.4)
        ligne(-1, 92.9, 101, 92.9, "#C2182E", 0.7)

    def drapeau():
        """Grande étoile, et quatre petites tournées vers elle."""
        l, h = 18.9, 12.6
        u = h / 20
        with cadre_drapeau(l, h):
            painter.fillRect(QRectF(0, 0, l, h), QColor("#EE1C25"))
            remplir(etoile(5 * u, 5 * u, 3 * u), "#FFFF00")
            for x, y in ((10, 2), (12, 4), (12, 7), (10, 9)):
                remplir(
                    etoile(
                        x * u,
                        y * u,
                        u,
                        0.382,
                        5,
                        math.degrees(math.atan2(5 - y, 5 - x)),
                    ),
                    "#FFFF00",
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
        nuee(37.0, 10.0, 0.8)
        nuee(66.0, 15.4, 0.74, -1)
        montagnes()
        muraille(
            [
                (101, 27.6),
                (95.0, 30.4),
                (89.0, 33.6),
                (84.0, 28.0),
                (79.0, 25.0),
                (73.0, 30.8),
                (66.4, 29.0),
                (60.0, 36.0),
                (52.0, 41.0),
            ],
            0.9,
            ((96.0, 29.8, 0.62), (79.0, 25.0, 0.7), (66.4, 28.8, 0.62)),
        )
        brume(36, 26, "#FFF6DC", 245)
        with repere(37.6, 38.6, 0.86):
            temple_du_ciel()
        for x, y, rx, ry in (
            (38, 40, 17, 2.6),
            (12, 45, 16, 3.4),
            (70, 46, 20, 3.4),
            (94, 42, 14, 3.0),
        ):
            halo(x, y, rx, ry, "#FFFAEA", 255)
        colline = lisser(
            [
                (-4, 57.0),
                (3, 58.0),
                (10.0, 62.0),
                (17.0, 60.6),
                (25.6, 55.0),
                (31.0, 58.4),
                (37.0, 62.2),
                (43.6, 60.6),
                (50.4, 54.0),
                (56.0, 58.4),
                (62.0, 59.6),
                (70.0, 54.0),
                (77.0, 57.6),
                (86.0, 60.0),
                (103, 57.0),
            ],
            8,
        )
        crete([(x, y - 1.6) for x, y in colline], 75, PRES, 5)
        muraille(
            colline[::4],
            1.5,
            ((25.6, 55.0, 1.05), (50.4, 54.0, 1.05), (70.0, 54.0, 1.05)),
        )
        crete(
            lisser(
                [
                    (-4, 62.0),
                    (8, 65.6),
                    (19, 62.4),
                    (31, 66.0),
                    (44, 62.0),
                    (56, 65.6),
                    (66, 62.6),
                    (78, 66.0),
                    (90, 62.0),
                ],
                6,
            ),
            75,
            PRES[1:],
            9,
        )
        pin()
        tour_de_guet()
        rempart()
        postes = ((9.4, 14.2), (21.2, 26.0), (33.0, 37.8), (44.8, 49.6), (56.6, 61.4))

        def corps_a(x):
            """Indice de l'axe à l'abscisse x, hors de la queue."""
            return min(range(30, len(AXE)), key=lambda i: abs(AXE[i][0] - x))

        for x, xh in postes:
            i = corps_a(xh)
            for e, c in ((1.3, "#6E2A32"), (0.7, "#E2A24E")):
                ligne(xh, 82.4, xh, AXE[i][1], c, e)
        dragon()
        for x, xh in postes[:4]:
            collier(corps_a(xh))
        with repere(65.4, 38.4, 0.98, -3):
            tete_dragon()
        with repere(5.0, 33.0, 0.9, 10):
            bebe()
        troupe = (
            (("droite", "aucun", "ravi", 1.0, 0), 1, (-12.6, "#3E9EA2"), True),
            (("bonnet", "longue", "chante", 1.0, 1), -1, (-15.0, "#D23E46"), False),
            (("gauche", "les deux", "ravi", 0.9, 2), 1, (-13.4, "#8E4EC2"), False),
            (("centre", "aucun", "tire", 1.02, 3), -1, (-15.0, "#3E9E5E"), False),
            (("droite", "barbiche", "chante", 1.2, 4), 1, (-14.0, "#2E6EC2"), False),
        )
        for (x, _), (v, pas, bras, sans) in zip(postes, troupe):
            with repere(x, 90.0, 1.0):
                guerrier(v, pas, bras, sans)
        with repere(85.4, 91.2, 1.0):
            panda()
        for e, c in ((1.5, "#6E2A32"), (0.9, "#E2A24E")):
            ligne(94.6, 82.0, 93.4, 37.0, c, e)
        perle(93.3, 34.4)
        with repere(85.4, 91.2, 1.0):
            bras_panda()
        assombrir_bords("#6E2E2E", 50)
        frise()
        drapeau()
    finally:
        painter.restore()
