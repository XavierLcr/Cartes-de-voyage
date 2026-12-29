################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.040 – Burkina Faso                                                       #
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


def draw_burkina_faso_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    Séance de cinéma en plein air : Ouagadougou accueille le FESPACO, grand festival du film
    africain, dont le premier prix est l'Étalon d'or de Yennenga. Ce soir le film est si réussi que
    la princesse et son cheval bondissent hors de l'écran ! Au premier rang, on s'est assis sur le
    crocodile : ceux de la mare sacrée de Bazoulé sont si paisibles que l'on s'assoit vraiment
    dessus. Celui-ci verse de vraies larmes de crocodile, et la poule lui tend un mouchoir. Un
    margouillat tourne la manivelle du projecteur. Autour : la grande mosquée de Bobo-Dioulasso,
    hérissée de poutres, et les maisons peintes de Tiébélé, dont les motifs forment la frise.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    NOIR, BLANC, ROUGE = "#2E1C24", "#FFF0D6", "#C24A2E"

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

    def croissant(x, y, r, dx, dy, r2, couleur):
        """Disque de rayon r, échancré par un disque de rayon r2 décalé de (dx, dy)."""
        with repere(x, y, r / 100):  # grande échelle : contours nets
            plein, creux = QPainterPath(), QPainterPath()
            plein.addEllipse(QPointF(0, 0), 100, 100)
            creux.addEllipse(
                QPointF(dx * 100 / r, dy * 100 / r), r2 * 100 / r, r2 * 100 / r
            )
            remplir(plein.subtracted(creux), couleur)

    def etoiles(n, bas, alea):
        """Ciel étoilé, plus clairsemé vers l'horizon."""
        for _ in range(nombre(n)):
            x, y = alea.uniform(0, 100), bas * alea.random() ** 1.4
            r = alea.uniform(0.07, 0.2) if alea.random() < 0.9 else 0.3
            ovale(
                x,
                y,
                r,
                r,
                rgba(
                    alea.choice(("#FFFFFF", "#FFF1CE", "#CFE3FF")),
                    (1 - 0.75 * y / bas) * alea.uniform(120, 255),
                ),
            )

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

    # 1.2 -- La nuit, la mosquée et les maisons peintes ------------------------

    def membre(points, largeurs, couleur):
        """Bras, patte ou tuyau, articulations arrondies."""
        p = ruban(lisser(points, 8), largeurs)
        for k, q in enumerate(points):
            r = largeurs[round(k * (len(largeurs) - 1) / (len(points) - 1))]
            p.addEllipse(QPointF(*q), r, r)
        p.setFillRule(Qt.FillRule.WindingFill)
        remplir(p, couleur)

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 70),
            degrade(0, 0, 0, 62, "#10103E", "#2A2368", "#5E3A86", "#B2567E", "#F2946A"),
        )
        alea = random.Random(21)
        etoiles(120, 40, alea)
        ovale(90.6, 10.4, 4.2, 4.2, "#FFF6D2")
        halo(90.6, 10.4, 11, 11, "#FFE6B2", 90)
        croissant(90.6, 10.4, 4.2, 1.6, -0.6, 3.9, "#E2C29E")

    def sol():
        remplir(
            trace(
                (-3, 62), (30, 59.6, 60, 60), (84, 60.0, 104, 61.6), (104, 95), (-3, 95)
            ),
            degrade(0, 60, 0, 93, "#A24E4A", "#8E3E42", "#5E2A3E"),
        )
        halo(56, 66, 46, 12, "#FFE2B2", 120)
        alea = random.Random(3)
        for _ in range(nombre(150)):
            x, y = alea.uniform(-1, 101), alea.uniform(63, 93)
            ovale(
                x,
                y,
                alea.uniform(0.2, 0.9),
                alea.uniform(0.08, 0.2),
                rgba(alea.choice(("#FFC29E", "#4E1E32", "#D2705A")), 110),
            )

    def mosquee():
        """Grande mosquée de Bobo-Dioulasso : tours coniques hérissées de poutres."""

        def tour(x, base, l, h, rangs):
            t = trace(
                (x - l, base),
                (x - 0.8 * l, base - 0.6 * h, x - 0.2 * l, base - h),
                (x, base - 1.05 * h, x + 0.2 * l, base - h),
                (x + 0.8 * l, base - 0.6 * h, x + l, base),
            )
            remplir(t, degrade(x - l, 0, x + l, 0, "#A25A5A", "#EEA67A", "#FFD2A2"))
            for j in range(rangs):
                u = (j + 0.6) / rangs
                for k in (-0.62, 0.0, 0.62):
                    xx = x + k * l * (1 - 0.74 * u)
                    ligne(
                        xx,
                        base - u * h,
                        xx + 0.9 * (k + 0.3),
                        base - u * h - 0.5,
                        "#4E2A3A",
                        0.42,
                    )

        remplir(rect(2, 36, 30, 24), degrade(0, 36, 0, 60, "#E29A72", "#8E4A52"))
        for k in range(7):
            x = 3.6 + 4.4 * k
            tour(x, 60, 1.9, 26.0 - 1.4 * (k % 2), 7)
        tour(8.6, 60, 4.8, 37.0, 9)
        tour(27.0, 60, 4.4, 41.0, 10)
        for x, y in ((8.6, 22.4), (27.0, 18.6)):
            ovale(x, y - 0.8, 0.8, 1.1, "#FFF6E2")

    def fresque(x, y, l, h, pas, ordre):
        """Bandes géométriques des peintres de Tiébélé."""
        painter.fillRect(QRectF(x, y, l, h), QColor("#A2482E"))
        n = int(l / pas) + 2
        for j, motif in enumerate(ordre):
            w = y + j * pas
            if motif == "t":  # triangles
                painter.fillRect(QRectF(x, w, l, pas), QColor(BLANC))
                for k in range(n):
                    remplir(
                        trace(
                            (x + k * pas - 0.5 * pas, w + pas),
                            (x + k * pas, w),
                            (x + k * pas + 0.5 * pas, w + pas),
                        ),
                        NOIR,
                    )
            elif motif == "l":  # losanges
                painter.fillRect(QRectF(x, w, l, pas), QColor(NOIR))
                for k in range(n):
                    u = x + k * pas
                    remplir(
                        trace(
                            (u, w + 0.08 * pas),
                            (u + 0.44 * pas, w + 0.5 * pas),
                            (u, w + 0.92 * pas),
                            (u - 0.44 * pas, w + 0.5 * pas),
                        ),
                        BLANC,
                    )
                    remplir(
                        trace(
                            (u, w + 0.3 * pas),
                            (u + 0.2 * pas, w + 0.5 * pas),
                            (u, w + 0.7 * pas),
                            (u - 0.2 * pas, w + 0.5 * pas),
                        ),
                        ROUGE,
                    )
            elif motif == "z":  # python sacré
                trait(
                    trace(
                        *[
                            (x + 0.5 * k * pas, w + (0.24 + 0.52 * (k % 2)) * pas)
                            for k in range(2 * n)
                        ],
                        ferme=False
                    ),
                    BLANC,
                    0.26 * pas,
                )
            elif motif == "h":  # hachures
                painter.fillRect(QRectF(x, w, l, pas), QColor(BLANC))
                for k in range(2 * n):
                    ligne(
                        x + 0.5 * k * pas,
                        w + pas,
                        x + 0.5 * k * pas + 0.4 * pas,
                        w,
                        ROUGE if k % 2 else NOIR,
                        0.18 * pas,
                    )
            ligne(x, w, x + l, w, "#6E2A26", 0.12 * pas)

    def maisons():
        """Une case carrée, deux cases rondes à toit de paille."""
        alea = random.Random(6)

        def ronde(x, base, l, h, ordre):
            mur = trace(
                (x - l, base - h),
                (x + l, base - h),
                (x + l, base - 1),
                (x, base + 1.4, x - l, base - 1),
            )
            with decoupe(mur):
                fresque(x - l, base - h, 2 * l, h + 2, 2.9, ordre)
                painter.fillRect(
                    QRectF(x - l, base - h, 2 * l, h + 2),
                    degrade(
                        x - l,
                        0,
                        x + l,
                        0,
                        rgba("#2E1240", 150),
                        rgba("#FFC27E", 40),
                        rgba("#FFD29E", 60),
                        rgba("#2E1240", 120),
                    ),
                )
                remplir(
                    trace(
                        (x - 1.9, base + 2),
                        (x - 1.9, base - 6.4),
                        (x, base - 9.0, x + 1.9, base - 6.4),
                        (x + 1.9, base + 2),
                    ),
                    "#2A1430",
                )
                halo(x, base - 2.6, 2.4, 3.6, "#FFC25E", 200)
            toit = trace(
                (x - l - 2.4, base - h + 1.4),
                (x - 0.4 * l, base - h - 5.0, x, base - h - 9.0),
                (x + 0.4 * l, base - h - 5.0, x + l + 2.4, base - h + 1.4),
                (x, base - h + 3.2, x - l - 2.4, base - h + 1.4),
            )
            remplir(toit, degrade(x - l, 0, x + l, 0, "#7E5252", "#E2B27E", "#C28E62"))
            with decoupe(toit):
                for _ in range(nombre(46)):
                    u = alea.uniform(-1.1, 1.1)
                    ligne(
                        x,
                        base - h - 9.4,
                        x + u * (l + 2.4),
                        base - h + 3,
                        rgba(alea.choice(("#FFE6B2", "#5E3A46")), 120),
                        0.22,
                    )
            ovale(x, base - h - 9.0, 0.8, 0.9, "#FFE6C2")

        ronde(95.8, 66.0, 7.6, 14.5, "ltzht")
        mur = trace((-4, 45.4), (13.6, 45.0), (15.0, 70.4), (-4, 71.6))
        with decoupe(mur):
            fresque(-4, 45, 20, 28, 3.3, "htlzltzh")
            painter.fillRect(
                QRectF(-4, 45, 20, 28),
                degrade(
                    -4,
                    0,
                    15,
                    0,
                    rgba("#2E1240", 130),
                    rgba("#FFC27E", 30),
                    rgba("#FFD29E", 90),
                ),
            )
            remplir(
                trace((3.6, 72), (3.6, 61.6), (6.2, 58.0, 8.8, 61.6), (8.8, 72)),
                "#2A1430",
            )
            halo(6.2, 66.0, 3.0, 5.0, "#FFC25E", 220)
        remplir(trace((-4, 43.8), (14.4, 43.4), (14.6, 45.8), (-4, 46.2)), "#D28A62")
        ronde(22.4, 70.4, 6.4, 13.4, "tlzhl")

    # 1.3 -- L'écran et l'étalon d'or ------------------------------------------

    def ecran():
        """Toile tendue, bordée de perforations comme une pellicule."""
        for x in (31.6, 78.6):
            ligne(x, 14.6, x, 66.0, "#4E2E3E", 1.1)
            ligne(x - 0.3, 14.6, x - 0.3, 66.0, "#B27E6E", 0.3)
        halo(55, 35, 36, 28, "#D2F2FF", 130)
        remplir(rect(32.0, 15.6, 46.2, 39.2), "#1E1626")
        for k in range(13):
            for y in (16.4, 51.8):
                remplir(rect(33.1 + 3.48 * k, y, 2.0, 2.0), "#F2F6FF")
        toile = rect(33.0, 19.4, 44.2, 31.4)
        remplir(toile, degrade(0, 19, 0, 51, "#8ED6F2", "#D2F2F6", "#FFF9E2"))
        with decoupe(toile):
            halo(60, 30, 24, 20, "#FFFFFF", 200)
            ovale(41.6, 26.8, 3.4, 3.4, "#FFFFFF")
            remplir(
                trace(
                    (30, 46.0),
                    (44, 42.6, 56, 45.4),
                    (68, 43.0, 80, 45.6),
                    (80, 53),
                    (30, 53),
                ),
                "#8EC6C2",
            )
            for x, y, e in ((39.4, 46.0, 1.0), (49.6, 45.4, 0.6)):  # baobabs
                with repere(x, y, e):
                    remplir(
                        trace(
                            (-1.4, 0.4),
                            (-0.7, -3.4, -1.3, -7.0),
                            (1.3, -7.0),
                            (0.7, -3.4, 1.4, 0.4),
                        ),
                        "#5EA2AE",
                    )
                    for a in range(-150, -20, 26):
                        u, v = math.cos(math.radians(a)), math.sin(math.radians(a))
                        ligne(0.6 * u, -6.4, 4.0 * u, -6.6 + 4.2 * v, "#5EA2AE", 0.6)
                        ovale(4.2 * u, -6.8 + 4.4 * v, 1.3, 0.8, "#5EA2AE")
            remplir(
                trace((30, 48.6), (50, 46.4, 80, 48.6), (80, 53), (30, 53)), "#6EAEB2"
            )

    def faisceau():
        p = trace((86.0, 65.6), (33.0, 50.8), (33.0, 19.4), (77.2, 19.4))
        remplir(
            p,
            degrade(
                86,
                66,
                52,
                30,
                rgba("#FFF6CE", 190),
                rgba("#FFF6CE", 70),
                rgba("#FFF6CE", 16),
            ),
        )

    def etalon():
        """L'étalon d'or et la princesse Yennenga ; origine au milieu du corps."""
        ombre, moyen, clair = "#C27A1A", "#F2B22E", "#FFE27E"
        alea = random.Random(4)

        def patte(points, sombre):
            c = "#D28E22" if sombre else "#F6BE3E"
            membre(points, (3.0, 1.9, 1.3, 1.1), c)
            (xa, ya), (xb, yb) = points[-2], points[-1]
            with repere(xb, yb, 1, math.degrees(math.atan2(yb - ya, xb - xa))):
                remplir(
                    trace((-0.4, -1.3), (2.0, -1.9), (2.0, 1.7), (-0.4, 1.3)), "#7E4A1E"
                )

        halo(0, 0, 30, 24, "#FFE68E", 120)
        # Queue
        for k in range(9):
            y = -4.4 + 0.5 * k
            trait(
                trace(
                    (-13.0, -3.6),
                    (-20.0 - 0.3 * k, -13.0 + 1.6 * k, -24.0, y),
                    (-27.0, y + 3.0, -30.0 + 0.5 * k, y - 1.0 + 0.5 * k),
                    ferme=False,
                ),
                (ombre, moyen, clair)[k % 3],
                1.3,
            )
        patte([(-10.0, 1.0), (-9.0, 8.0), (-14.6, 12.6), (-17.4, 17.4)], True)
        patte([(9.0, -1.0), (17.6, -4.6), (22.0, 0.4), (20.6, 4.4)], True)
        corps = trace(
            (-14.6, -2.0),
            (-14.0, -8.4, -6.0, -7.8),
            (0, -6.6, 5.0, -8.6),
            (11.0, -10.0, 13.0, -4.4),
            (13.6, 2.0, 7.0, 4.0),
            (0, 5.4, -6.0, 4.2),
            (-13.4, 5.0, -14.6, -2.0),
        )
        membre([(7.4, -3.6), (11.0, -10.0), (14.6, -16.0)], (6.2, 4.4, 3.0), "#F6BE3E")
        remplir(corps, radial(2, -7, 20, clair, "#F9C64A", moyen, ombre))
        remplir(
            trace(
                (3.4, -8.0),
                (8.0, -13.0, 12.0, -18.6),
                (16.6, -15.0),
                (15.0, -8.0, 13.0, -3.4),
                (8.0, -1.0, 3.4, -8.0),
            ),
            degrade(5, -14, 15, -6, "#FFDE7E", "#F2B22E"),
        )
        # Crinière au vent
        for k in range(13):
            t = k / 12
            x, y = 4.6 + 9.0 * t, -9.0 - 10.4 * t
            plume(
                x,
                y,
                196 + 26 * t + alea.uniform(-9, 9),
                alea.uniform(6.0, 9.0),
                1.5,
                (ombre, "#FFF2B2", moyen)[k % 3],
            )
        # Tête
        remplir(trace((14.6, -19.6), (13.4, -23.4), (16.6, -20.6)), "#E2A22E")
        tete = trace(
            (12.0, -18.0),
            (14.0, -21.6, 17.6, -20.4),
            (21.0, -18.4, 25.0, -14.8),
            (27.0, -12.6, 24.8, -11.0),
            (22.0, -10.0, 18.6, -11.8),
            (13.6, -11.6, 12.0, -18.0),
        )
        remplir(tete, radial(17, -19, 11, "#FFEE9E", "#FFCE4E", "#E29E2A"))
        remplir(trace((16.0, -20.0), (16.6, -24.4), (18.8, -19.8)), "#FFCE4E")
        ovale(18.8, -16.6, 1.25, 1.35, "#FFFFFF")
        ovale(19.2, -16.5, 0.72, 0.86, "#2E1620")
        ovale(24.6, -13.2, 0.4, 0.5, "#8E4E1E")
        courbe(21.4, -11.6, 23.4, -11.0, 24.8, -11.8, "#8E4E1E", 0.36)
        for a, b in (
            ((15.6, -19.8), (18.0, -11.8)),
            ((18.0, -11.8), (23.4, -14.8)),
            ((21.0, -18.0), (22.0, -10.8)),
        ):
            ligne(*a, *b, "#C2283E", 0.6)
        # Pattes proches
        patte([(-10.6, -0.4), (-13.4, 6.8), (-19.6, 9.4), (-24.0, 13.6)], False)
        patte([(8.6, 0.0), (15.6, 2.0), (16.4, 8.0), (13.6, 10.4)], False)
        # Tapis de selle et princesse
        tapis = trace((-6.4, -8.4), (3.6, -8.2), (4.6, -0.6), (-7.0, -0.8))
        remplir(tapis, "#C2283E")
        with decoupe(tapis):
            for k in range(5):
                remplir(
                    trace(
                        (-6.6 + 2.5 * k, -1.0),
                        (-5.35 + 2.5 * k, -3.6),
                        (-4.1 + 2.5 * k, -1.0),
                    ),
                    "#FFF2D2",
                )
            ligne(-8, -5.2, 6, -5.0, "#1E6E5E", 1.0)
        membre(
            [(-1.4, -17.4), (-6.0, -14.6), (-9.4, -19.0)], (1.5, 1.2, 1.0), "#6E4232"
        )
        pagne = trace(
            (-4.4, -8.0),
            (-4.0, -13.0, -3.0, -18.8),
            (1.8, -19.0),
            (3.0, -13.0, 3.4, -9.6),
            (6.6, -7.0, 6.4, -2.4),
            (2.4, -1.4),
            (1.6, -5.4, -4.4, -8.0),
        )
        remplir(pagne, "#FFFFFF")
        with decoupe(pagne):  # faso dan fani, cotonnade rayée
            for k in range(8):
                ligne(
                    -6.0 + 1.9 * k,
                    -20.0,
                    -4.4 + 1.9 * k,
                    0,
                    ("#1E6E9E", "#2E9E6E", "#1E3E7E")[k % 3],
                    0.8,
                )
        membre([(4.4, -3.0), (4.0, 1.2), (6.0, 2.0)], (1.4, 1.1, 0.8), "#7E4E3A")
        membre([(1.2, -17.4), (5.6, -13.4), (10.0, -14.6)], (1.5, 1.2, 1.0), "#7E4E3A")
        courbe(10.0, -14.6, 14.0, -12.0, 18.2, -11.8, "#C2283E", 0.4)
        ligne(-0.6, -19.0, -0.4, -22.0, "#7E4E3A", 1.9)
        for k in range(6):  # tresses au vent
            courbe(
                -2.2,
                -26.0 + 0.6 * k,
                -7.0,
                -28.0 + 1.3 * k,
                -10.6 + 0.5 * k,
                -24.0 + 1.5 * k,
                "#2A1620",
                0.9,
            )
            ovale(-10.6 + 0.5 * k, -24.0 + 1.5 * k, 0.6, 0.6, "#FFD23E")
        ovale(-0.4, -25.4, 3.5, 3.4, "#2A1620")
        ovale(
            0.6, -24.6, 3.0, 3.2, radial(0.6, -26, 5, "#AE7252", "#7E4E3A", "#5E3630")
        )
        for x in (0.2, 2.4):
            ovale(x, -25.0, 0.8, 0.9, "#FFFFFF")
            ovale(x + 0.26, -24.9, 0.42, 0.54, "#1E1016")
        remplir(
            trace((0.0, -23.2), (1.4, -22.8, 2.8, -23.4), (1.6, -21.4, 0.0, -23.2)),
            "#FFFFFF",
        )
        trait(
            trace((-2.4, -26.6), (0.4, -28.2, 3.4, -26.8), ferme=False), "#FFD23E", 0.8
        )
        ovale(0.8, -28.0, 0.7, 0.8, "#E2304A")

    def eclats():
        """Étincelles d'or là où le cheval crève l'écran."""
        for x, y, q in (
            (96.4, 24.6, 1.5),
            (84.4, 47.6, 1.4),
            (76.0, 57.4, 1.2),
            (96.0, 33.4, 1.3),
            (93.6, 42.0, 1.0),
            (72.0, 14.0, 1.1),
            (47.0, 57.4, 1.0),
        ):
            remplir(etoile(x, y, q, 0.26, 4), "#FFF6C2")

    # 1.4 -- Le premier rang ---------------------------------------------------

    def crocodile():
        """Banc du premier rang, en larmes."""
        halo(40, 90.4, 38, 2.6, "#2E1226", 190)
        axe = lisser(
            [
                (1.6, 69.0),
                (3.4, 77.0),
                (12.0, 83.4),
                (24.0, 84.2),
                (38.0, 83.4),
                (50.0, 82.6),
                (57.0, 82.0),
            ],
            10,
        )
        for x, s in ((22.0, 1), (47.0, 1)):  # pattes du fond
            membre(
                [(x, 84), (x + 2.6 * s, 88.0), (x + 1.0 * s, 90.0)],
                (3.0, 2.0, 1.2),
                "#2E6256",
            )
        larg = (0.5, 1.8, 3.8, 5.8, 6.6, 6.4, 5.4)
        n = len(axe)
        for i in range(3, n - 3, 3):  # crête
            k = i / (n - 1) * 6
            w = larg[int(k)] + (k - int(k)) * (larg[min(6, int(k) + 1)] - larg[int(k)])
            (xa, ya), (xb, yb) = axe[i - 1], axe[i + 1]
            d = math.hypot(xb - xa, yb - ya) or 1
            nx, ny = (yb - ya) / d, -(xb - xa) / d
            x, y = axe[i][0] + 0.9 * w * nx, axe[i][1] + 0.9 * w * ny
            remplir(
                trace(
                    (x - 1.3 * (xb - xa) / d, y - 1.3 * (yb - ya) / d),
                    (x + 1.7 * nx, y + 1.7 * ny),
                    (x + 1.3 * (xb - xa) / d, y + 1.3 * (yb - ya) / d),
                ),
                "#2E6A56",
            )
        corps = ruban(axe, larg)
        remplir(
            corps, degrade(0, 75, 0, 91, "#8ECE86", "#5EA26E", "#3A7A5E", "#2A5A52")
        )
        with decoupe(corps):
            remplir(
                ruban([(x, y + 6.0) for x, y in axe[15:]], (1.4, 2.4, 2.6)), "#DEE6A6"
            )
            alea = random.Random(8)
            for _ in range(nombre(110)):
                i = alea.randrange(8, n)
                ovale(
                    axe[i][0],
                    axe[i][1] + alea.uniform(-5, 2.6),
                    0.62,
                    0.42,
                    rgba(alea.choice(("#2E6A56", "#A6DE8E")), 150),
                )
        for x in (17.0, 53.0):
            membre(
                [(x, 85), (x - 2.6, 88.4), (x + 0.6, 90.6)], (3.4, 2.4, 1.4), "#4E8E66"
            )
            for k in range(3):
                ligne(x + 0.4, 90.6, x + 2.6, 89.8 + 0.8 * k, "#4E8E66", 0.9)
        # Tête : mâchoire du bas, dents, mâchoire du haut
        remplir(
            trace(
                (54.0, 82.0),
                (64.0, 84.4, 76.0, 83.8),
                (78.0, 84.6, 76.4, 86.4),
                (66.0, 89.0, 54.0, 87.6),
            ),
            degrade(0, 82, 0, 89, "#C2D696", "#8EB67A"),
        )
        remplir(
            trace(
                (58.0, 81.0),
                (66.0, 83.0, 76.4, 82.2),
                (76.0, 84.2),
                (66.0, 85.0, 58.0, 83.6),
            ),
            "#7E1E3A",
        )
        for k in range(7):
            x = 62.0 + 2.1 * k
            remplir(
                trace(
                    (x - 0.6, 84.9 - 0.06 * k), (x + 0.6, 84.9 - 0.06 * k), (x, 83.2)
                ),
                "#FFFFFF",
            )
        haut = trace(
            (52.0, 80.0),
            (52.0, 74.6, 57.0, 74.6),
            (62.0, 73.6, 65.0, 77.0),
            (70.0, 78.4, 74.6, 77.4),
            (78.6, 77.0, 78.8, 80.0),
            (78.6, 82.4, 75.0, 82.0),
            (66.0, 82.4, 60.0, 82.2),
            (54.0, 84.0, 52.0, 80.0),
        )
        remplir(haut, degrade(0, 74, 0, 83, "#9ED68E", "#6EB276", "#3E8262"))
        for k in range(7):
            x = 63.2 + 2.0 * k
            remplir(trace((x - 0.6, 81.7), (x + 0.6, 81.7), (x, 83.5)), "#FFFFFF")
        ovale(76.6, 78.0, 0.6, 0.4, "#1E4A46")
        alea = random.Random(2)
        for _ in range(12):
            ovale(
                alea.uniform(66, 75),
                alea.uniform(79, 80.8),
                0.4,
                0.3,
                rgba("#2E6A56", 150),
            )
        # Yeux mouillés
        for x, y, q in ((60.6, 73.2, 2.5), (55.8, 73.6, 2.7)):
            ovale(x, y, q + 0.5, q + 0.5, "#6EB276")
            ovale(x, y, q, q, "#FFFFFF")
            ovale(x + 0.6, y - 0.6, 0.62 * q, 0.7 * q, "#2E1A2E")
            ovale(x + 0.1, y - 1.3, 0.24 * q, 0.26 * q, "#FFFFFF")
            ovale(x + 1.2, y + 0.3, 0.13 * q, 0.13 * q, "#FFFFFF")
            remplir(
                trace(
                    (x - 0.9 * q, y + 0.4 * q),
                    (x, y + 0.7 * q, x + 0.9 * q, y + 0.4 * q),
                    (x + 0.5 * q, y + 1.05 * q, x, y + q),
                    (x - 0.5 * q, y + 1.05 * q, x - 0.9 * q, y + 0.4 * q),
                ),
                "#8EDEFF",
            )
        ligne(53.0, 70.0, 56.4, 69.0, "#2E6256", 0.7)
        ligne(59.8, 68.8, 63.2, 70.2, "#2E6256", 0.7)
        remplir(
            trace(
                (55.0, 75.4),
                (53.2, 80.0, 53.6, 89.6),
                (57.4, 89.6),
                (56.0, 81.0, 57.2, 75.4),
            ),
            rgba("#8EDEFF", 215),
        )
        courbe(55.6, 76.4, 54.6, 82.0, 55.2, 89.0, "#FFFFFF", 0.4)
        ovale(56.4, 90.4, 6.0, 1.3, "#6EC6EE")
        ovale(55.0, 90.0, 2.4, 0.4, "#FFFFFF")
        for x, y, q in ((50.6, 74.0, 0.6), (49.0, 71.0, 0.5), (51.0, 69.0, 0.4)):
            remplir(
                trace(
                    (x, y - 2 * q),
                    (x + 1.4 * q, y + 0.3 * q, x + 0.8 * q, y + q, x, y + q),
                    (x - 0.8 * q, y + q, x - 1.4 * q, y + 0.3 * q, x, y - 2 * q),
                ),
                "#8EDEFF",
            )

    def poule():
        """Assise sur le museau, mouchoir à l'aile."""
        with repere(74.0, 78.0, 1.0, 0, -1):
            for u in (-0.8, 0.9):
                ligne(u, -2.0, u + 0.3, 0.2, "#F2A22E", 0.5)
            for k in range(5):
                plume(
                    -3.4,
                    -5.0,
                    196 + 16 * k,
                    4.6,
                    1.0,
                    ("#8E3E2E", "#FFFFFF", "#C2623E")[k % 3],
                )
            remplir(
                trace(
                    (-4.6, -6.4),
                    (-3.4, -1.0, 1.0, -1.2),
                    (4.4, -2.0, 4.0, -6.0),
                    (3.8, -9.0, 4.2, -11.6),
                    (1.6, -13.6, 0.4, -10.4),
                    (-1.0, -6.8, -4.6, -6.4),
                ),
                degrade(-4, -10, 4, -1, "#FFFFFF", "#FFF2E2", "#E2C2BE"),
            )
            ovale(2.6, -11.4, 1.9, 1.8, "#FFFFFF")
            for k in range(3):
                ovale(1.4 + 1.1 * k, -13.4 - 0.4 * (k == 1), 0.8, 0.95, "#E2304A")
            remplir(trace((4.2, -11.8), (6.4, -10.9), (4.2, -10.3)), "#F2A22E")
            ovale(4.0, -9.6, 0.5, 0.9, "#E2304A")
            ovale(3.0, -11.8, 0.62, 0.7, "#1E1016")
            ovale(3.2, -12.0, 0.2, 0.22, "#FFFFFF")
            plume(-1.0, -5.4, -10, 7.0, 1.7, "#F2DED2", "#C29E92")
            with repere(6.0, -6.0, 0.94, -4):
                m = trace(
                    (-1.0, -1.4),
                    (1.6, -2.0, 4.0, -1.0),
                    (3.4, 1.0, 4.2, 3.4),
                    (1.0, 2.6, -1.2, 3.2),
                    (-0.4, 0.6, -1.0, -1.4),
                )
                remplir(m, "#FFFFFF")
                with decoupe(m):
                    for k in range(4):
                        ligne(-1.4 + 1.6 * k, -3, -1.4 + 1.6 * k, 5, "#E2405E", 0.36)
                        ligne(-2, -1.6 + 1.5 * k, 5, -1.6 + 1.5 * k, "#E2405E", 0.36)

    def enfant(x, y, peau, habit, genre):
        """Assis sur le crocodile, le nez en l'air."""
        with repere(x, y):
            halo(0, 2.6, 5.4, 2.0, "#1E4A46", 190)
            for s in (-1, 1):  # jambes ballantes
                membre(
                    [(2.7 * s, 1.6), (3.0 * s, 3.6), (2.5 * s, 6.0)],
                    (1.4, 1.1, 0.9),
                    mix(peau, "#2E1420", 0.14),
                )
                ovale(2.7 * s + 0.2, 6.7, 1.5, 0.76, "#F2B23E")
            remplir(
                trace(
                    (-3.0, 0.8),
                    (-2.8, -7.6),
                    (2.8, -7.6),
                    (3.0, 0.8),
                    (0, 1.8, -3.0, 0.8),
                ),
                degrade(0, -8, 0, 1, mix(habit, "#FFFFFF", 0.3), habit),
            )
            for s in (-1, 1):  # cuisses vues de face, assises
                membre([(1.3 * s, -0.2), (2.7 * s, 1.0)], (1.7, 1.8), "#2E3E6E")
                ovale(2.8 * s, 1.5, 1.3, 1.2, mix(peau, "#FFE2C2", 0.14))
            ligne(0, -7.0, 0, -9.0, peau, 1.7)
            if genre == "tresses":
                for s in (-1, 1):
                    for k in range(3):
                        ovale(
                            3.0 * s + 0.4 * s * k, -11.4 + 1.6 * k, 0.9, 0.9, "#2A1620"
                        )
                    ovale(3.9 * s, -7.0, 0.7, 0.7, "#FFD23E")
            for s in (-1, 1):
                ovale(3.0 * s, -11.8, 0.7, 0.9, mix(peau, "#2E1420", 0.2))
            ovale(0, -13.0, 3.3, 3.1, "#2A1620")
            ovale(
                0,
                -11.8,
                3.0,
                3.1,
                radial(
                    1.0,
                    -13.4,
                    5.4,
                    mix(peau, "#FFE2C2", 0.4),
                    peau,
                    mix(peau, "#2E1420", 0.25),
                ),
            )
            if genre == "lunettes":  # lunettes en relief
                remplir(rect(-3.0, -13.6, 6.0, 2.3), "#FFFFFF")
                remplir(rect(-2.5, -13.2, 2.1, 1.5), "#E2304A")
                remplir(rect(0.4, -13.2, 2.1, 1.5), "#2E9EE2")
            else:
                for u in (-1.2, 1.2):
                    ovale(u, -12.4, 0.95, 1.05, "#FFFFFF")
                    ovale(u + 0.34, -12.7, 0.5, 0.62, "#1E1016")
                    courbe(u - 0.7, -14.0, u, -14.9, u + 0.7, -14.0, "#2A1620", 0.28)
            if genre == "tresses":
                remplir(
                    trace(
                        (-1.3, -10.6),
                        (0, -10.2, 1.3, -10.6),
                        (1.0, -9.2, 0, -9.2),
                        (-1.0, -9.2, -1.3, -10.6),
                    ),
                    "#FFFFFF",
                )
            else:
                ovale(0.1, -10.0, 0.8, 0.9, "#6E1A2A")

    def public():
        enfant(24.0, 77.8, "#7E4E3A", "#FF9E3E", "etonne")
        enfant(34.4, 77.2, "#6A4030", "#3EB2A2", "lunettes")
        enfant(44.6, 76.8, "#8E5A42", "#F25E7E", "tresses")
        membre([(21.6, 71.6), (18.6, 69.0), (19.6, 65.4)], (1.3, 1.1, 0.9), "#7E4E3A")
        membre([(26.4, 71.6), (28.6, 74.0), (31.0, 72.6)], (1.3, 1.1, 0.9), "#7E4E3A")
        membre([(32.0, 71.0), (30.6, 74.0), (33.0, 75.4)], (1.3, 1.1, 0.9), "#6A4030")
        membre([(47.2, 70.6), (50.6, 67.6), (50.0, 63.6)], (1.3, 1.1, 0.9), "#8E5A42")
        membre([(42.0, 70.8), (39.8, 73.6), (39.6, 71.0)], (1.3, 1.1, 0.9), "#8E5A42")
        # Cornet de cacahuètes partagé
        remplir(trace((36.8, 69.4), (42.4, 69.4), (39.6, 76.2)), "#FFFFFF")
        for k in range(3):
            remplir(
                trace(
                    (37.2 + 1.8 * k, 69.4),
                    (38.2 + 1.8 * k, 69.4),
                    (39.4 + 0.2 * k, 75.4),
                ),
                "#E2304A",
            )
        for x, y in (
            (37.6, 68.9),
            (39.2, 68.4),
            (40.8, 68.6),
            (42.0, 69.0),
            (39.8, 67.4),
            (38.4, 67.8),
        ):
            ovale(x, y, 1.0, 0.72, "#E2B26E")

    def projecteur():
        """Projecteur à bobines, tourné par un margouillat."""
        halo(91, 89.6, 11, 1.6, "#2E1226", 190)
        for x in (84.6, 88.0, 91.4):
            ligne(88.0, 73.0, x + 0.6 * (x - 88), 89.6, "#5E3A3A", 0.9)
        # Margouillat : tête orange, corps bleu nuit, longue queue
        queue = lisser(
            [(94.6, 85.0), (97.6, 90.0), (101.4, 88.0), (99.6, 82.4), (97.4, 80.6)], 10
        )
        remplir(ruban(queue, (1.8, 1.4, 1.1, 0.8, 0.3)), "#3E5EB2")
        remplir(ruban(queue[14:], (1.4, 1.1, 0.8, 0.3)), "#FF9E3E")
        for s in (-1, 1):
            membre(
                [
                    (93.8 + 0.9 * s, 84.0),
                    (94.0 + 2.6 * s, 86.4),
                    (93.0 + 2.2 * s, 89.4),
                ],
                (1.5, 1.1, 0.7),
                "#4E72C6",
            )
            for k in (-1, 0, 1):
                ligne(
                    93.0 + 2.2 * s, 89.3, 92.0 + 2.2 * s + 1.1 * k, 90.2, "#4E72C6", 0.5
                )
        remplir(
            trace(
                (91.6, 74.0),
                (90.0, 81.0, 92.0, 85.6),
                (95.4, 87.0, 97.0, 84.0),
                (98.0, 78.0, 96.4, 73.0),
            ),
            degrade(91, 0, 97, 0, "#7EAEF2", "#3E5EB2", "#2A3A7E"),
        )
        for x, y in (
            (95.0, 77.0),
            (95.8, 79.6),
            (94.6, 81.6),
            (95.8, 83.6),
            (94.0, 79.0),
        ):
            ovale(x, y, 0.42, 0.42, "#A6D2FF")
        # Boîtier et bobines
        for x in (84.6, 91.4):
            ovale(x, 59.0, 3.5, 3.5, "#2E2A3E")
            ovale(x, 59.0, 2.9, 2.9, "#C2CEDE")
            for k in range(5):
                a = math.radians(72 * k + 12)
                ovale(
                    x + 1.7 * math.cos(a),
                    59.0 + 1.7 * math.sin(a),
                    0.72,
                    0.72,
                    "#2E2A3E",
                )
            ovale(x, 59.0, 0.6, 0.6, "#2E2A3E")
        remplir(rect(83.4, 62.6, 9.4, 9.8), degrade(0, 62, 0, 72, "#7E92B2", "#3E4A6E"))
        ovale(88.6, 67.6, 2.2, 2.2, "#FFD23E")
        ovale(88.6, 67.6, 1.2, 1.2, "#FFF6C2")
        remplir(
            trace((83.6, 63.8), (80.4, 63.2), (80.4, 68.0), (83.6, 67.4)), "#2E2A3E"
        )
        halo(80.6, 65.6, 5.0, 5.0, "#FFF6CE", 230)
        ovale(80.6, 65.6, 0.9, 2.2, "#FFFFE6")
        # Tête et bras du margouillat, devant le boîtier
        membre([(92.6, 76.0), (89.0, 78.8), (88.4, 74.8)], (1.2, 0.9, 0.7), "#6E9EEE")
        ligne(88.6, 72.0, 88.6, 75.0, "#FFD23E", 0.7)
        ovale(88.6, 75.2, 0.9, 0.8, "#E2304A")
        for k in range(4):
            remplir(
                trace(
                    (97.0 + 0.3 * k, 66.0 + 2.0 * k),
                    (99.4, 66.4 + 2.0 * k),
                    (97.4, 68.0 + 2.0 * k),
                ),
                "#E2562E",
            )
        remplir(
            trace(
                (86.8, 71.0),
                (87.0, 69.0, 90.0, 68.0),
                (90.6, 64.4, 94.4, 64.2),
                (98.4, 64.6, 98.2, 69.4),
                (98.0, 74.0, 96.8, 77.4),
                (94.4, 78.6, 91.4, 77.2),
                (91.8, 74.8, 90.0, 74.2),
                (86.6, 73.6, 86.8, 71.0),
            ),
            radial(93, 66, 11, "#FFD27E", "#FF962E", "#E2562E"),
        )
        ovale(92.8, 67.0, 1.8, 1.9, "#FFC25E")
        ovale(92.8, 67.0, 1.4, 1.5, "#FFFFFF")
        ovale(92.2, 66.8, 0.74, 0.92, "#1E1430")
        ovale(92.0, 66.4, 0.24, 0.26, "#FFFFFF")
        courbe(87.4, 71.8, 91.0, 73.2, 94.6, 70.8, "#8E2A1E", 0.36)
        ovale(87.7, 70.0, 0.24, 0.24, "#8E2A1E")

    # 1.5 -- Frise et drapeau --------------------------------------------------

    def frise():
        painter.fillRect(QRectF(-1, 92.9, 102, 8), QColor("#A2482E"))
        for k in range(9):
            x = 12.6 * k - 0.6
            for s in (-1, 1):  # grands triangles emboîtés
                for q, c in ((3.1, NOIR), (2.3, BLANC), (1.5, NOIR), (0.8, ROUGE)):
                    remplir(
                        trace(
                            (x + 3.0 * s - q * s, 96.7 - q),
                            (x + 3.0 * s - q * s, 96.7 + q),
                            (x + 3.0 * s + (q - 3.0) * s + 3.0 * s, 96.7),
                        ),
                        c,
                    )
            for q, c in ((3.0, NOIR), (2.2, BLANC), (1.3, ROUGE), (0.5, BLANC)):
                remplir(
                    trace(
                        (x + 6.3, 96.7 - q),
                        (x + 6.3 + 0.62 * q, 96.7),
                        (x + 6.3, 96.7 + q),
                        (x + 6.3 - 0.62 * q, 96.7),
                    ),
                    c,
                )
        ligne(-1, 92.9, 101, 92.9, BLANC, 0.7)
        ligne(-1, 99.9, 101, 99.9, BLANC, 0.6)

    def drapeau():
        h = 12.4
        l = 1.5 * h
        with cadre_drapeau(l, h):
            remplir(rect(0, 0, l, h / 2 + 0.02), "#EF2B2D")
            remplir(rect(0, h / 2, l, h / 2), "#009E49")
            remplir(etoile(l / 2, h / 2 + 0.2, 2.1), "#FCD116")

    # 1.6 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        mosquee()
        sol()
        maisons()
        ecran()
        faisceau()
        with repere(68.0, 38.6, 0.86, -8):
            etalon()
        eclats()
        crocodile()
        public()
        poule()
        projecteur()
        assombrir_bords("#140A2E", 80)
        frise()
        drapeau()
    finally:
        painter.restore()
