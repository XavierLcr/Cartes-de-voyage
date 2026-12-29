################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.003 – Aksai Chin                                                         #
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


def draw_aksai_chin_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    En 1875, le géologue Frederic Drew raconte sa traversée de ce désert, vers 5 000 mètres
    d'altitude : il a cru y voir un océan sans limites semé d'îles étranges, avec leur image
    renversée dessous. Un mirage. Ici, une antilope tibétaine s'y précipite, des bouées plein les
    cornes, et des pikas suivent avec le matelas gonflable. Le renard tibétain, lui, en revient.
    Zone disputée : pas de drapeau. Frise en cubes de sel.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (17.0, 13.0)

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

    def zigzag(x0, y0, x1, y1, n, ecart, alea):
        """Ligne brisée irrégulière d'un point à un autre."""
        d = math.hypot(x1 - x0, y1 - y0) or 1
        nx, ny = -(y1 - y0) / d, (x1 - x0) / d
        pts = [(x0, y0)]
        for i in range(1, n):
            t, k = i / n + alea.uniform(-0.3, 0.3) / n, alea.uniform(-ecart, ecart)
            pts.append((x0 + (x1 - x0) * t + nx * k, y0 + (y1 - y0) * t + ny * k))
        return pts + [(x1, y1)]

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

    def montagne(
        sommets, base, jour, ombre, alea, neige=None, limite=0.0, rugosite=1.0
    ):
        """
        Massif à facettes : cols et sommets alternés de gauche à droite, chaque pic
        masquant en partie les plus hauts. neige = (jour, ombre), au-dessus de la
        ligne moyenne limite.
        """
        pics = [
            i
            for i, (x, y) in enumerate(sommets)
            if all(sommets[k][1] >= y for k in (i - 1, i + 1) if 0 <= k < len(sommets))
        ]
        for i in sorted(pics, key=lambda i: sommets[i][1]):
            x, y = sommets[i]
            haut = base - y
            cote = -1 if SOLEIL[0] > x else 1  # côté à l'ombre
            bords, pentes = {}, {}
            for s in (-1, 1):
                j = i + s
                xc, yc = (
                    sommets[j]
                    if 0 <= j < len(sommets)
                    else (x + s * haut * 0.4, y + haut * 0.5)
                )
                pentes[s] = max(0.45, min(1.5, abs(xc - x) / max(0.5, yc - y)))
                d = math.hypot(xc - x, yc - y)
                pts = zigzag(x, y, xc, yc, max(3, int(d / 1.2)), 0.3 * rugosite, alea)
                xb = xc + s * 0.75 * pentes[s] * (base - yc)
                bords[s] = (
                    pts
                    + zigzag(
                        xc,
                        yc,
                        xb,
                        base,
                        max(3, int((base - yc) / 1.6)),
                        0.4 * rugosite,
                        alea,
                    )[1:]
                )
            contour = trace(*bords[-1][::-1], *bords[1][1:])
            m = max(4, int(haut / 3.4))
            derive, arete = alea.uniform(-0.1, 0.1) * haut, [(x, y)]
            for k in range(1, m + 1):
                t = k / m
                pli = (
                    (0.03 + 0.1 * t)
                    * haut
                    * alea.uniform(0.4, 1.1)
                    * (1 if k % 2 else -1)
                )
                arete.append((x + derive * t + pli, y + haut * t))
            facettes = []
            for k in range(1, m):
                xk, yk = arete[k]
                s = 1 if k % 2 else -1
                l = (base - yk) * alea.uniform(0.3, 0.75)
                bout = (xk + s * pentes[s] * l * alea.uniform(0.8, 1.1), yk + l)
                facettes.append(
                    (
                        s == cote,
                        trace(
                            (xk, yk),
                            *zigzag(xk, yk, *bout, 4, 0.3 * rugosite, alea)[1:],
                            arete[k + 1]
                        ),
                    )
                )
            for _ in range(nombre(haut * 0.9)):  # couloirs et arêtes secondaires
                s, t = alea.choice((-1, 1)), alea.uniform(0.05, 0.9)
                u, l = alea.uniform(0.1, 0.95), haut * alea.uniform(0.05, 0.16)
                xa, ya = x + s * u * pentes[s] * haut * t, y + haut * t
                facettes.append(
                    (
                        s == cote,
                        trace(
                            (xa, ya),
                            (xa + s * pentes[s] * l, ya + l),
                            (xa + s * pentes[s] * l * 0.45, ya + l * 1.15),
                        ),
                    )
                )

            def relief(c_jour, c_ombre):
                remplir(contour, c_jour)
                remplir(trace(*bords[cote], *arete[::-1]), c_ombre)
                for a_l_ombre, f in facettes:
                    remplir(
                        f,
                        (
                            rgba(mix(c_ombre, c_jour, 0.3), 170)
                            if a_l_ombre
                            else rgba(mix(c_ombre, c_jour, 0.12), 185)
                        ),
                    )

            with decoupe(contour):
                relief(jour, ombre)
                if neige and y < limite:
                    x0, x1 = x - 2 * haut, x + 2 * haut
                    dents, xd, k = [(x0, limite)], x0, 0
                    while xd < x1:
                        k += 1
                        xd += alea.uniform(0.5, 2.4)
                        onde = 1.6 * math.sin(xd * 0.37 + i) + 1.1 * math.sin(xd * 0.9)
                        dents.append(
                            (
                                xd,
                                limite
                                + (
                                    onde
                                    + (1.5 if k % 2 else -1.5) * alea.random() ** 1.5
                                )
                                * rugosite,
                            )
                        )
                    with decoupe(trace((x0, y - 2), (x1, y - 2), *dents[::-1])):
                        relief(*neige)
            lisere = bords[-cote][: max(3, len(bords[-cote]) * 2 // 3)]
            trait(
                trace(*lisere, ferme=False),
                rgba(mix(neige[0] if neige else jour, "#FFFFFF", 0.4), 150),
                0.18,
            )

    def brume(y, h, couleur, alpha):
        """Voile horizontal, plus dense en bas."""
        painter.fillRect(
            QRectF(-1, y, 102, h),
            degrade(0, y, 0, y + h, rgba(couleur, 0), rgba(couleur, alpha)),
        )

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

    def assombrir_bords(couleur, alpha, x=52, y=46):
        bords = QRadialGradient(QPointF(x, y), 78)
        bords.setColorAt(0.6, rgba(couleur, 0))
        bords.setColorAt(1.0, rgba(couleur, alpha))
        painter.fillRect(QRectF(0, 0, 100, 100), QBrush(bords))

    # 1.2 -- Le haut plateau ---------------------------------------------------

    def membre(points, largeurs, couleur):
        """Patte ou bras, articulation arrondie."""
        p = ruban(lisser(points, 8), largeurs)
        p.addEllipse(QPointF(*points[0]), largeurs[0], largeurs[0])
        p.addEllipse(QPointF(*points[-1]), largeurs[-1], largeurs[-1])
        p.setFillRule(Qt.FillRule.WindingFill)
        remplir(p, couleur)

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 60),
            degrade(0, 0, 0, 50, "#2A3EA2", "#5E6ED2", "#A89EE6", "#EAC8E6", "#FFE8DC"),
        )
        x, y = SOLEIL
        rayons(x, y, 14, 95, "#FFFFFF", 20)
        halo(x, y, 26, 26, "#FFFFFF", 200)
        ovale(x, y, 5.0, 5.0, "#FFFFFF")
        alea = random.Random(2)
        for cx, cy, l in (
            (50.0, 8.0, 17.0),
            (80.0, 15.0, 13.0),
            (36.0, 21.0, 9.0),
            (93.0, 6.0, 9.0),
        ):  # cirrus d'altitude
            for _ in range(5):
                d = alea.uniform(-0.5, 0.5) * l
                halo(
                    cx + d,
                    cy + 0.16 * d + alea.uniform(-0.7, 0.7),
                    0.7 * l,
                    alea.uniform(0.5, 1.1),
                    "#FFFFFF",
                    120,
                )

    def reliefs():
        alea = random.Random(12)
        montagne(
            [(-6, 40), (4, 31.0), (11, 37.0), (19, 32.4), (27, 40), (34, 44)],
            50,
            "#D29EA8",
            "#8E6EA2",
            alea,
            ("#FFFFFF", "#C2B6EA"),
            35.0,
            0.8,
        )
        montagne(
            [(84, 44), (91, 36.4), (96, 39.6), (105, 32.0), (112, 40)],
            50,
            "#D29EA8",
            "#8E6EA2",
            alea,
            ("#FFFFFF", "#C2B6EA"),
            38.0,
            0.8,
        )
        montagne(
            [(-6, 46), (3, 41.6), (10, 45.0), (20, 42.0), (31, 47.6)],
            51,
            "#E2A892",
            "#A2729A",
            alea,
            None,
            0,
            0.8,
        )
        brume(38, 13, "#FFF0EA", 220)

    def sol_de_sel():
        """Croûte blanche craquelée en polygones, en perspective."""
        painter.fillRect(
            QRectF(-1, 49.5, 102, 45),
            degrade(0, 49.5, 0, 94, "#FFF2EE", "#FFFFFF", "#F0EAFA", "#D2CCF0"),
        )
        alea = random.Random(31)
        ys, y, pas = [], 51.0, 0.9
        while y < 97:
            ys.append((y, pas))
            y += pas
            pas *= 1.3
        creux, jour = QPainterPath(), QPainterPath()
        precedent = []
        for j, (y, p) in enumerate(ys):
            l = 2.6 * p
            n = int(110 / l) + 3
            rang = []
            for i in range(n):
                x = 50 + (i - n / 2 + 0.5 * (j % 2)) * l
                rang.append(
                    (
                        x + alea.uniform(-0.16, 0.16) * l,
                        y
                        + (0.26 if i % 2 else -0.26) * p
                        + alea.uniform(-0.1, 0.1) * p,
                    )
                )
            for i, (px, py) in enumerate(rang):
                for lot, d in ((creux, 0.0), (jour, 0.13 * p)):
                    if i:
                        lot.moveTo(rang[i - 1][0], rang[i - 1][1] + d)
                        lot.lineTo(px, py + d)
                    if precedent and i % 2 == 0:
                        qx, qy = min(precedent, key=lambda q: abs(q[0] - px))
                        lot.moveTo(px, py + d)
                        lot.lineTo(qx, qy + d)
            precedent = rang[1::2]
        trait(jour, "#FFFFFF", 0.5)
        trait(creux, rgba("#9E92D2", 170), 0.24)

    # 1.3 -- Le mirage ---------------------------------------------------------

    def palmier_reve(x, y, h, sens):
        """Cocotier simplifié, d'une plage qui n'existe pas."""
        with repere(x, y, h / 10, 0, sens):
            axe = lisser([(0, 0), (0.6, -5.0), (2.6, -9.6)], 6)
            remplir(ruban(axe, (0.62, 0.4)), "#A8664E")
            for k, a in enumerate((198, 232, 268, 306, 338, 14, 164)):
                with repere(2.6, -9.8, 1, a):
                    remplir(
                        trace((0, 0), (2.8, -1.9, 6.0, 0.5), (2.8, -0.2, 0, 0.5)),
                        ("#1E9A6E", "#4ECA82")[k % 2],
                    )
            for dx in (-0.4, 0.5):
                ovale(2.6 + dx, -9.2, 0.6, 0.6, "#7E4A32")

    def iles():
        """Origine sur la ligne d'eau : île aux palmiers, îlot enneigé, voilier."""
        remplir(
            trace((-15.0, 0), (-9.0, -2.6, 0, -2.5), (9.0, -2.6, 14.0, 0)),
            degrade(0, -2.6, 0, 0, "#FFE8A2", "#F2BE6E"),
        )
        palmier_reve(-7.0, -2.0, 12.0, -1)
        palmier_reve(-4.4, -2.2, 9.4, 1)
        ligne(5.0, -2.0, 6.0, -8.4, "#FFFFFF", 0.44)
        dome = trace(
            (0.8, -7.4),
            (2.0, -11.6, 6.3, -11.2),
            (10.6, -10.4, 10.8, -6.2),
            (6.0, -8.2, 0.8, -7.4),
        )
        remplir(dome, "#FFFFFF")
        with decoupe(dome):
            for k in (0, 2, 4):
                remplir(
                    trace((6.3, -11.4), (0.4 + 2.1 * k, -5.6), (2.5 + 2.1 * k, -5.6)),
                    "#F2465E",
                )
        remplir(
            trace(
                (6.4, -2.4),
                (11.0, -2.4),
                (12.4, -4.4),
                (12.9, -4.2),
                (11.2, -1.5),
                (6.4, -1.5),
            ),
            "#F2465E",
        )
        remplir(
            trace(
                (25.0, 0),
                (26.0, -5.2),
                (28.4, -4.0),
                (30.0, -9.4),
                (32.6, -8.6),
                (33.6, -4.6),
                (36.4, -5.2),
                (38.0, 0),
            ),
            degrade(25, 0, 38, 0, "#B28EC2", "#7E62A2"),
        )
        remplir(
            trace(
                (29.3, -7.0),
                (30.0, -9.4),
                (32.6, -8.6),
                (33.0, -6.8),
                (31.8, -7.4),
                (30.8, -6.4),
            ),
            "#FFFFFF",
        )
        remplir(trace((16.4, -0.9), (23.0, -0.9), (21.8, 0.4), (17.4, 0.4)), "#FFFFFF")
        remplir(trace((19.8, -1.4), (20.2, -7.4), (23.2, -1.4)), "#FF8E4E")
        remplir(trace((19.4, -1.4), (19.6, -6.4), (16.8, -1.4)), "#FFFFFF")

    def ocean_reve():
        mer = trace(
            (-31, 0),
            (44, 0),
            (44, 6.0),
            (24, 8.2),
            (6, 8.8),
            (-13, 7.2),
            (-10, 6.4),
            (-26, 5.2),
            (-20, 4.0),
            (-37, 2.9),
            (-26, 1.8),
            (-34, 0.8),
        )
        remplir(
            mer,
            degrade(
                0,
                0,
                0,
                8.8,
                "#1E8ED2",
                "#2EC2DA",
                rgba("#8EEAE6", 210),
                rgba("#E2FFFA", 60),
            ),
        )
        iles()
        with decoupe(mer):  # images renversées
            with repere(0, 0.2, 1):
                painter.scale(1, -0.62)
                painter.setOpacity(0.5)
                iles()

    def mirage():
        """L'air chaud fait onduler l'image par tranches."""
        halo(60, 41, 44, 19, "#EAFFFA", 150)
        if not detail:
            with repere(60, 42.6):
                ocean_reve()
            return
        y, h = 21.5, 0.65
        while y < 53:
            with decoupe(rect(0, y, 101, h + 0.03)):
                with repere(60 + 0.4 * math.sin(1.5 * y), 42.6):
                    ocean_reve()
            y += h
        alea = random.Random(6)
        for _ in range(nombre(46)):  # vibrations de l'air
            x, yy, l = alea.uniform(26, 98), alea.uniform(29, 52), alea.uniform(1.5, 5)
            courbe(
                x,
                yy,
                x + l / 2,
                yy + alea.choice((-0.5, 0.5)),
                x + l,
                yy,
                rgba("#FFFFFF", 130),
                0.22,
            )

    # 1.4 -- Les vacanciers ----------------------------------------------------

    def bouee(x, y, rx, ry, c1, c2, devant):
        """Anneau gonflable ; moitié avant (devant = True) ou arrière."""
        anneau = QPainterPath()
        anneau.addEllipse(QPointF(x, y), rx, ry)
        trou = QPainterPath()
        trou.addEllipse(QPointF(x, y - 0.12 * ry), 0.56 * rx, 0.46 * ry)
        anneau = anneau.subtracted(trou)
        zone = rect(x - 2 * rx, y - (0.1 if devant else 3) * ry, 4 * rx, 2.93 * ry)
        with decoupe(zone):
            remplir(anneau, c1)
            with decoupe(anneau):
                for k in range(6):
                    a = math.radians(60 * k + 12)
                    remplir(
                        trace(
                            (x, y),
                            (x + 3 * rx * math.cos(a), y + 3 * ry * math.sin(a)),
                            (
                                x + 3 * rx * math.cos(a + 0.5),
                                y + 3 * ry * math.sin(a + 0.5),
                            ),
                        ),
                        c2,
                    )
                painter.fillRect(
                    QRectF(x - rx, y - ry, 2 * rx, 2 * ry),
                    degrade(
                        0,
                        y - ry,
                        0,
                        y + ry,
                        rgba("#FFFFFF", 90),
                        rgba("#FFFFFF", 0),
                        rgba("#3E1E6E", 80),
                    ),
                )

    def antilope():
        """Mâle de chiru en plein bond, vers la droite. Origine au milieu du corps."""
        dos, clair, noir = "#C28A62", "#FFF2E2", "#3E2A3A"
        fourrure = degrade(0, -8, 0, 5, "#E8B486", dos, "#F2D6BA", clair)
        # Pattes du côté opposé
        membre([(8.0, 1.0), (13.0, 2.6), (12.4, 7.6)], (1.9, 1.0, 0.62), "#9E6E5A")
        membre([(-7.0, 0.6), (-12.8, 3.8), (-16.4, 9.4)], (2.7, 1.1, 0.62), "#9E6E5A")
        ovale(12.3, 8.3, 0.85, 0.7, noir)
        ovale(-16.9, 9.9, 0.85, 0.7, noir)
        # Queue
        remplir(
            trace((-9.4, -2.4), (-13.6, -5.6, -13.4, -7.6), (-10.0, -7.4, -8.4, -3.8)),
            clair,
        )
        # Cornes, bouées enfilées dessus
        bouees = (
            (11.2, -23.6, 5.4, "#FFFFFF", "#F2465E"),
            (10.2, -27.0, 4.4, "#FFD23E", "#2EB2D2"),
        )
        for x, y, r, c1, c2 in bouees:
            with repere(x, y, 1, -14):
                bouee(0, 0, r, 0.42 * r, c1, c2, False)
        for d, c in ((1.5, "#5E4656"), (0.0, noir)):
            corne = lisser(
                [
                    (12.4 + d, -15.0),
                    (11.0 + d, -21.0),
                    (8.8 + d, -27.6),
                    (8.6 + 1.3 * d, -33.0),
                ],
                9,
            )
            remplir(ruban(corne, (0.86, 0.66, 0.46, 0.1)), c)
            for px, py in corne[2:17:2]:
                ligne(
                    px - 0.7, py + 0.14, px + 0.7, py - 0.14, rgba("#B29EAE", 190), 0.2
                )
        avant = [(8.6, 1.2), (15.2, 0.4), (17.8, 4.8)], (2.3, 1.15, 0.66)
        arriere = [(-6.4, 0.2), (-10.4, 5.2), (-14.8, 12.0)], (3.3, 1.3, 0.68)
        membre(*avant, "#E2AE86")
        membre(*arriere, "#D29E78")
        corps = trace(
            (-9.6, -1.0),
            (-9.4, -5.6, -4.0, -5.4),
            (1.0, -5.0, 4.6, -5.8),
            (8.4, -7.0, 9.6, -11.6),
            (10.0, -15.0, 12.6, -15.8),
            (15.0, -16.2, 17.0, -13.8),
            (20.0, -12.0, 20.6, -10.8),
            (20.8, -9.4, 18.6, -9.2),
            (16.0, -8.8, 14.8, -8.6),
            (14.2, -4.0, 11.6, 0.4),
            (8.0, 4.8, 1.0, 3.8),
            (-3.0, 3.4, -5.6, 3.6),
            (-9.8, 3.4, -9.6, -1.0),
        )
        remplir(corps, fourrure)
        with decoupe(corps):
            remplir(
                trace(
                    (14.4, -13.6),
                    (17.0, -14.6),
                    (22, -12),
                    (22, -8),
                    (17.6, -8.8),
                    (16.8, -11.4),
                ),
                noir,
            )  # masque sombre
            halo(-4, 4.4, 9, 3.4, clair, 230)
            halo(12.6, -3.4, 3.4, 6.0, clair, 190)
        pelage(
            [(-8.6, -2.0), (-2.0, -3.4), (5.0, -3.0), (9.0, -6.0), (11.0, -10.0)],
            1.7,
            1.5,
            -0.95,
            0.35,
            (rgba("#8E5A4A", 70), rgba("#FFE8CA", 110)),
            0.14,
            4,
            70,
        )
        # Oreille, œil, sourire
        remplir(
            trace((11.0, -14.0), (6.6, -15.6, 5.6, -13.4), (7.6, -11.4, 11.0, -12.8)),
            dos,
        )
        remplir(
            trace((10.2, -13.6), (7.6, -14.4, 6.8, -13.3), (8.0, -12.4, 10.2, -13.1)),
            "#F2B6A2",
        )
        ovale(14.4, -13.0, 1.4, 1.5, "#FFFFFF")
        ovale(14.8, -13.1, 0.86, 1.0, "#1E1422")
        ovale(15.1, -13.5, 0.3, 0.32, "#FFFFFF")
        courbe(13.0, -15.2, 14.2, -16.0, 15.6, -15.0, noir, 0.4)
        ovale(20.0, -11.0, 0.7, 0.5, "#120A14")
        remplir(
            trace(
                (15.6, -9.5),
                (17.6, -9.4, 19.6, -9.8),
                (19.0, -7.0, 16.8, -7.2),
                (15.6, -7.6, 15.6, -9.5),
            ),
            "#8E2A42",
        )
        remplir(
            trace(
                (16.6, -8.0),
                (18.4, -8.6, 20.6, -7.0),
                (20.8, -5.6, 19.2, -5.8),
                (17.4, -6.4, 16.6, -8.0),
            ),
            "#FF7E92",
        )
        # Pattes du côté visible
        membre(*avant, degrade(8.0, 0, 12.0, 0, rgba("#E2AE86", 0), "#E2AE86"))
        remplir(
            trace((13.4, -0.4), (15.6, -0.3), (18.5, 4.6), (17.2, 5.0), (15.0, 1.4)),
            noir,
        )
        ovale(18.1, 5.6, 0.95, 0.78, noir)
        membre(*arriere, degrade(-6.0, -2.0, -9.0, 3.4, rgba("#D29E78", 0), "#D29E78"))
        ovale(-15.3, 12.6, 0.95, 0.78, noir)
        for x, y, r, c1, c2 in bouees:
            with repere(x, y, 1, -14):
                bouee(0, 0, r, 0.42 * r, c1, c2, True)

    def pikas():
        """Trois pikas portent un matelas gonflable, à la queue leu leu."""
        for k, x in enumerate((-7.6, 0.0, 7.6)):
            for dx, d in ((-1.6, -0.6), (1.4, 0.7)):
                membre([(x + dx, -1.6), (x + dx + d, -0.3)], (0.8, 0.55), "#7E5642")
            ovale(
                x,
                -3.1,
                3.1,
                2.5,
                degrade(0, -5.6, 0, -0.6, "#D2A07A", "#A8745A", "#F2DAC2"),
            )
            ovale(x + 2.3, -4.7, 2.0, 1.9, "#D2A07A")
            for dx in (1.2, 2.9):
                ovale(x + dx, -6.3, 0.95, 1.0, "#8E5E4E")
                ovale(x + dx, -6.2, 0.52, 0.58, "#F2B6A2")
            ovale(x + 2.9, -5.0, 0.42, 0.48, "#1E1422")
            ovale(x + 3.05, -5.2, 0.14, 0.15, "#FFFFFF")
            ovale(x + 4.2, -4.4, 0.32, 0.26, "#1E1422")
            for dx in (-0.6, 1.0):
                membre([(x + dx, -4.6), (x + dx - 0.2, -7.4)], (0.62, 0.5), "#A8745A")
        matelas = QPainterPath()
        matelas.addRoundedRect(QRectF(-13.0, -10.0, 26.0, 2.9), 1.4, 1.4)
        remplir(matelas, "#2EB2D2")
        with decoupe(matelas):
            for k in range(7):
                remplir(rect(-13 + 4 * k, -10, 2, 3), "#FFFFFF")
            painter.fillRect(
                QRectF(-13, -10, 26, 3),
                degrade(
                    0,
                    -10,
                    0,
                    -7.1,
                    rgba("#FFFFFF", 120),
                    rgba("#FFFFFF", 0),
                    rgba("#2E2A7E", 90),
                ),
            )
        oreiller = QPainterPath()
        oreiller.addRoundedRect(QRectF(8.6, -11.4, 4.8, 3.4), 1.6, 1.6)
        remplir(oreiller, degrade(0, -11.4, 0, -8, "#FFE28E", "#F2A83E"))

    def renard():
        """Renard tibétain assis, face carrée, bouée canard autour du ventre. Pieds à 0."""
        roux, gris, creme, brun = "#D88E56", "#B2A2A2", "#FFF4E4", "#6E4A46"
        ovale(1, 0.2, 16, 2.0, rgba("#5E4E9E", 90))
        # Queue
        queue = trace(
            (8.0, -5.0),
            (17.0, -7.0, 17.6, -13.6),
            (18.0, -18.6, 14.8, -19.4),
            (21.4, -21.0, 22.0, -12.6),
            (22.4, -1.2, 9.0, -0.4),
        )
        remplir(queue, degrade(8, 0, 22, 0, gris, "#D2B8A6", roux))
        with decoupe(queue):
            ovale(15.6, -19.0, 4.6, 4.2, creme)
        # Corps
        bouee(0, -9.6, 14.6, 5.0, "#FFD23E", "#FFC21E", False)
        corps = trace(
            (-6.4, -22.0),
            (-11.6, -12.0, -10.6, -4.0),
            (-10.0, 0.3, -4.0, 0.2),
            (4.0, 0.2),
            (10.0, 0.3, 10.6, -4.0),
            (11.6, -12.0, 6.4, -22.0),
        )
        remplir(corps, degrade(-11, 0, 11, 0, gris, roux, "#E8A66E", roux, gris))
        with decoupe(corps):
            remplir(
                trace(
                    (-4.6, -23),
                    (-5.4, -10.0, -3.0, -2.0),
                    (0, 0.4, 3.0, -2.0),
                    (5.4, -10.0, 4.6, -23),
                ),
                creme,
            )
        # Pattes avant
        for s in (-1, 1):
            membre(
                [(3.4 * s, -9.0), (3.6 * s, -4.0), (3.4 * s, -1.6)],
                (1.9, 1.6, 1.6),
                degrade(3.4 * s - 2, 0, 3.4 * s + 2, 0, "#E8A66E", roux),
            )
            ovale(3.5 * s, -0.9, 2.3, 1.2, "#E8A66E")
            for d in (-0.7, 0.7):
                ligne(3.5 * s + d, -1.2, 3.5 * s + d, -0.2, brun, 0.22)
        # Bouée canard
        bouee(0, -9.6, 14.6, 5.0, "#FFD23E", "#FFC21E", True)
        with repere(-12.6, -11.0):
            remplir(
                trace(
                    (-1.6, 1.6),
                    (-4.0, -2.0, -2.2, -5.4),
                    (-1.0, -9.4, 2.4, -8.0),
                    (4.6, -6.4, 3.4, -3.4),
                    (3.0, -1.0, 4.4, 1.4),
                ),
                degrade(-4, 0, 4, 0, "#FFE87E", "#FFC21E"),
            )
            remplir(
                trace((-2.4, -6.6), (-6.0, -6.6, -5.8, -5.2), (-4.0, -3.8, -2.0, -4.6)),
                "#F27E2E",
            )
            ovale(-0.6, -6.6, 0.86, 0.96, "#FFFFFF")
            ovale(-0.9, -6.5, 0.5, 0.56, "#1E1422")
        # Écharpe
        remplir(
            trace(
                (-8.0, -22.6),
                (0, -17.4, 8.0, -22.6),
                (8.6, -19.6),
                (0, -14.0, -8.6, -19.6),
            ),
            degrade(-8, 0, 8, 0, "#E2465E", "#B21E46"),
        )
        remplir(
            trace((3.4, -18.4), (7.0, -19.4), (8.4, -11.4), (4.6, -10.8)),
            degrade(0, -19, 0, -11, "#C2284E", "#F2667A"),
        )
        for k in range(4):
            ligne(4.8 + 1.1 * k, -11.0, 4.9 + 1.1 * k, -9.8, "#FFD8C2", 0.36)
        # Tête carrée
        with repere(0, -29.0):
            for s in (-1, 1):
                remplir(
                    trace(
                        (5.4 * s, -6.4),
                        (7.6 * s, -13.0, 10.2 * s, -12.6),
                        (12.2 * s, -9.6, 11.0 * s, -4.6),
                    ),
                    roux,
                )
                remplir(
                    trace(
                        (7.0 * s, -7.0),
                        (8.4 * s, -11.0, 9.8 * s, -10.8),
                        (10.8 * s, -8.6, 10.2 * s, -5.8),
                    ),
                    "#8E5A52",
                )
            tete = trace(
                (-11.6, -4.6),
                (-9.0, -9.0, -3.4, -8.6),
                (0, -8.2, 3.4, -8.6),
                (9.0, -9.0, 11.6, -4.6),
                (14.4, 0.6, 13.6, 5.0),
                (12.0, 9.6, 6.0, 9.8),
                (0, 10.4, -6.0, 9.8),
                (-12.0, 9.6, -13.6, 5.0),
                (-14.4, 0.6, -11.6, -4.6),
            )
            remplir(tete, degrade(0, -9, 0, 10, "#D88E56", "#E8AE7A", "#E2CEBE"))
            with decoupe(tete):
                for s in (-1, 1):
                    remplir(
                        trace(
                            (14.6 * s, -1.0),
                            (8.0 * s, 0.6, 5.6 * s, 4.0),
                            (4.8 * s, 9.0, 6.0 * s, 11.0),
                            (15 * s, 11),
                        ),
                        degrade(0, -1, 0, 10, "#D2C6C6", creme),
                    )
                remplir(
                    trace(
                        (-4.4, 3.0),
                        (-3.6, 0.6, 0, 0.4),
                        (3.6, 0.6, 4.4, 3.0),
                        (6.4, 8.0, 4.0, 11),
                        (-4.0, 11),
                        (-6.4, 8.0, -4.4, 3.0),
                    ),
                    creme,
                )
            pelage(
                [(-12.4, 3.0), (-9.4, 7.0), (-7.0, 8.6)],
                1.2,
                1.7,
                -0.6,
                0.8,
                (rgba("#9E8A8E", 170),),
                0.18,
                3,
                26,
            )
            pelage(
                [(12.4, 3.0), (9.4, 7.0), (7.0, 8.6)],
                1.2,
                1.7,
                0.6,
                0.8,
                (rgba("#9E8A8E", 170),),
                0.18,
                3,
                26,
            )
            # Chanfrein, truffe, bouche en trait
            remplir(
                trace(
                    (-2.6, -3.0),
                    (0, -4.0, 2.6, -3.0),
                    (3.0, 1.6, 2.4, 3.4),
                    (-2.4, 3.4),
                    (-3.0, 1.6, -2.6, -3.0),
                ),
                "#E2A06A",
            )
            remplir(
                trace(
                    (-2.1, 2.6),
                    (0, 1.9, 2.1, 2.6),
                    (1.6, 4.5, 0, 4.7),
                    (-1.6, 4.5, -2.1, 2.6),
                ),
                "#2A1A26",
            )
            ovale(-0.7, 3.0, 0.5, 0.26, "#8E7A8E")
            ligne(0, 4.6, 0, 6.2, "#2A1A26", 0.4)
            ligne(-3.6, 6.4, 3.6, 6.4, "#2A1A26", 0.5)
            # Yeux mi-clos, impassibles
            for s in (-1, 1):
                globe = trace(
                    (3.2 * s, 0.4),
                    (3.4 * s, -1.4),
                    (8.6 * s, -1.4),
                    (8.8 * s, 0.0),
                    (6.2 * s, 2.0, 3.2 * s, 0.4),
                )
                remplir(globe, "#FFF6E2")
                with decoupe(globe):
                    ovale(5.9 * s, -0.8, 1.7, 1.8, "#C28A2E")
                    ovale(5.9 * s, -0.8, 0.8, 1.2, "#1E1422")
                    ovale(5.9 * s - 0.5, -0.9, 0.34, 0.3, "#FFFFFF")
                remplir(
                    trace(
                        (2.6 * s, -0.9),
                        (3.0 * s, -3.4),
                        (8.8 * s, -3.6),
                        (9.4 * s, -1.0),
                    ),
                    "#C27A4A",
                )
                ligne(2.8 * s, -1.1, 9.2 * s, -1.2, "#2A1A26", 0.6)
                ligne(3.4 * s, -4.9, 8.2 * s, -5.0, brun, 0.7)
            for s in (-1, 1):  # moustaches
                for d in (-0.5, 0.6):
                    courbe(
                        4.4 * s,
                        5.2 + d,
                        8.0 * s,
                        4.8 + 1.4 * d,
                        11.0 * s,
                        5.4 + 2.2 * d,
                        rgba("#FFFFFF", 220),
                        0.16,
                    )

    def nuee_de_sel(x, y, e, graine):
        """Sel soulevé par les sabots."""
        alea = random.Random(graine)
        for _ in range(9):
            r = e * alea.uniform(0.8, 1.9)
            halo(
                x + e * alea.uniform(-3.4, 3.4),
                y + e * alea.uniform(-1.4, 0.4),
                1.5 * r,
                1.1 * r,
                "#FFFFFF",
                235,
            )
        for _ in range(nombre(12)):
            ovale(
                x + e * alea.uniform(-4.5, 4.5),
                y - e * alea.uniform(0, 3.4),
                0.24,
                0.24,
                "#FFFFFF",
            )

    # 1.5 -- Frise -------------------------------------------------------------

    def frise():
        """Cristaux de sel : cubes en perspective."""
        painter.fillRect(QRectF(-1, 92.9, 102, 8), QColor("#4E46A2"))
        c, h = 2.5, 1.45
        for j in range(3):
            for i in range(-1, 22):
                x = 5.0 * i + (2.5 if j % 2 else 0)
                y = 94.0 + j * (h + 1.5)
                vif = (i + 2 * j) % 4 == 0
                haut, gauche, droite = (
                    ("#A2F2EA", "#3EBECA", "#1E86A8")
                    if vif
                    else ("#FFFFFF", "#D2C8F2", "#9A8ED6")
                )
                remplir(trace((x - c, y), (x, y - h), (x + c, y), (x, y + h)), haut)
                remplir(
                    trace((x - c, y), (x, y + h), (x, y + h + 1.5), (x - c, y + 1.5)),
                    gauche,
                )
                remplir(
                    trace((x + c, y), (x, y + h), (x, y + h + 1.5), (x + c, y + 1.5)),
                    droite,
                )
        ligne(-1, 92.9, 101, 92.9, "#F2465E", 0.8)

    # 1.6 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        reliefs()
        sol_de_sel()
        mirage()
        halo(24, 82, 17, 2.2, "#6E5EB2", 120)
        nuee_de_sel(7.0, 80.0, 1.1, 3)
        with repere(25.0, 64.6, 1.06, -8):
            antilope()
        halo(33, 90.6, 15, 1.4, "#6E5EB2", 130)
        with repere(33.0, 90.4, 1.0):
            pikas()
        with repere(78.0, 91.0, 0.98):
            renard()
        assombrir_bords("#3E2A7E", 46)
        frise()
    finally:
        painter.restore()
