################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.029 – Bhoutan                                                            #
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


def draw_bhutan_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    La légende veut que Guru Rinpoché soit venu ici sur le dos d'une tigresse volante : à
    l'arrivée s'accroche aujourd'hui le monastère de Taktshang, « la tanière du tigre ».
    Un takin, animal national à tête de chèvre et corps de bœuf, les regarde passer
    entre les pavots bleus et les drapeaux de prière ; frise de nœuds sans fin.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (47.0, 21.0)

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

    def zigzag(x0, y0, x1, y1, n, ecart, alea):
        """Ligne brisée irrégulière d'un point à un autre."""
        d = math.hypot(x1 - x0, y1 - y0) or 1
        nx, ny = -(y1 - y0) / d, (x1 - x0) / d
        pts = [(x0, y0)]
        for i in range(1, n):
            t, k = i / n + alea.uniform(-0.3, 0.3) / n, alea.uniform(-ecart, ecart)
            pts.append((x0 + (x1 - x0) * t + nx * k, y0 + (y1 - y0) * t + ny * k))
        return pts + [(x1, y1)]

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

    # 1.2 -- Aube sur l'Himalaya -----------------------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 80),
            degrade(0, 0, 0, 72, "#1E4E9E", "#4E8ED2", "#FFC2A8", "#FFE2A2", "#FFF6D2"),
        )
        x, y = SOLEIL
        rayons(x, y, 24, 90, "#FFF2C2", 80)
        halo(x, y, 22, 22, "#FFF6C2", 235)
        ovale(x, y, 6.6, 6.6, "#FFF8D2")

    def himalaya():
        alea = random.Random(7570)
        montagne(
            (
                (-6, 44),
                (3, 36.4),
                (9, 41),
                (18, 29.6),
                (26, 38),
                (33, 33.0),
                (41, 41),
                (50, 34.4),
                (58, 42),
                (66, 36),
            ),
            66,
            "#FF9E8E",
            "#7E5EA8",
            alea,
            ("#FFF6E2", "#B2A2DE"),
            47,
            0.8,
        )
        brume(46, 20, "#FFE8CE", 235)
        for y, c, seed in (
            (60.0, "#7EA8B2", 1),
            (67.0, "#3E7E7E", 2),
        ):  # crêtes boisées
            a = random.Random(seed)
            pts = [(-1, y + 2)]
            for k in range(14):
                pts.append((-1 + 4.6 * k, y + a.uniform(-2.4, 1.6)))
            remplir(
                trace((-1, 96), *lisser(pts, 4), (62, 96)),
                degrade(0, y - 2, 0, y + 12, c, mix(c, "#FFF2DE", 0.7)),
            )
            for k in range(22 if detail else 10):
                px = a.uniform(0, 60)
                h = a.uniform(1.6, 3.0)
                remplir(
                    trace((px, y - h - 0.6), (px + 0.7, y + 1.4), (px - 0.7, y + 1.4)),
                    c,
                )
        remplir(
            rect(-1, 66, 64, 30),
            degrade(0, 66, 0, 84, rgba("#FFF2EA", 0), rgba("#FFEAE2", 235), "#FFDCD8"),
        )
        for k in range(nombre(30)):  # mer de nuages
            px, py = alea.uniform(-2, 58), 72 + 0.56 * k
            halo(
                px,
                py,
                alea.uniform(5, 10),
                alea.uniform(1.6, 3.2),
                alea.choice(("#FFFFFF", "#FFFFFF", "#FFC8C2")),
                170,
            )

    def nuee(x, y, e, sens=1, c="#FFFFFF", bord="#F28EA2"):
        """Nuage enroulé, à la manière des peintures bhoutanaises."""
        with repere(x, y, e, 0, sens):
            forme = trace(
                (-9.0, 2.0),
                (-11.0, -1.4, -7.6, -2.6),
                (-7.2, -6.4, -3.4, -5.6),
                (-1.6, -9.4, 2.4, -7.2),
                (6.2, -7.8, 6.2, -3.8),
                (9.8, -3.6, 9.0, -0.4),
                (14.0, -0.6, 17.4, 1.2),
                (9.6, 2.8, 2, 2.6),
                (-4, 2.8, -9.0, 2.0),
            )
            remplir(forme, degrade(0, -8, 0, 3, c, mix(c, "#FFD2C2", 0.6)))
            trait(forme, bord, 0.36)
            for px, py, r in ((-6.0, -0.6, 1.4), (-1.6, -3.4, 1.9), (4.0, -2.8, 1.7)):
                spirale = [
                    (
                        px + r * (1 - k / 13) * math.cos(0.72 * k - 2.4),
                        py + r * (1 - k / 13) * math.sin(0.72 * k - 2.4),
                    )
                    for k in range(12)
                ]
                trait(trace(*spirale, ferme=False), bord, 0.34)

    # 1.3 -- Falaise et monastère de Taktshang ---------------------------------

    def falaise():
        alea = random.Random(1692)
        contour = trace(
            (101, 6),
            (92, 8.6, 84, 12.0),
            (77, 14.0, 72.6, 18.6),
            (68.4, 22.4, 67.6, 28),
            (66, 34, 62.4, 40),
            (60.6, 45, 61.0, 50.4),
            (58.0, 54, 57.4, 60),
            (54.4, 66, 54.8, 73),
            (51.0, 80, 50.0, 95),
            (101, 95),
        )
        remplir(
            contour, degrade(54, 0, 101, 0, "#F6CE9E", "#B28E7E", "#7E6276", "#4E3E62")
        )
        with decoupe(contour):
            for _ in range(nombre(120)):  # pans verticaux
                x, y = alea.uniform(52, 101), alea.uniform(6, 92)
                h = alea.uniform(3, 11)
                l = alea.uniform(0.6, 2.4)
                remplir(
                    trace(
                        (x, y),
                        (x + l, y + 0.2 * h),
                        (x + 0.8 * l, y + h),
                        (x - 0.2 * l, y + 0.9 * h),
                    ),
                    rgba(
                        alea.choice(
                            ("#4E3A5E", "#FFE8BE", "#8E6E6E", "#FFD2A2", "#5E4666")
                        ),
                        alea.uniform(60, 130),
                    ),
                )
            for _ in range(nombre(50)):
                x, y = alea.uniform(54, 101), alea.uniform(8, 92)
                courbe(
                    x,
                    y,
                    x + alea.uniform(-0.8, 0.8),
                    y + 2.6,
                    x + alea.uniform(-0.5, 0.5),
                    y + 5.6,
                    rgba("#3E2E4E", 130),
                    0.3,
                )
        for x, y, r in (
            (73.6, 17.6, 1.8),
            (69.2, 23.0, 1.6),
            (79.0, 13.6, 2.0),
            (88.0, 9.8, 2.2),
            (97.0, 7.2, 2.2),
            (63.4, 38.6, 1.6),
        ):
            feuillu(x, y, r, 0.8 * r, "#2E5E4E", "#5E9A4E", "#D2D26E", alea, 0.8)

    def pin(x, y, h, c="#1E5E4E"):
        for k in range(5):
            t = k / 5
            l = h * (0.1 + 0.2 * (1 - t))
            yy = y - h * t * 0.86
            remplir(
                trace((x - l, yy), (x, yy - 0.42 * h), (x + l, yy), (x, yy - 0.05 * h)),
                mix(c, "#A2C26E", 0.12 * k),
            )

    def batisse(x, y, l, h, etages=2, fenetres=3, fleche=True):
        """Mur blanc en fruit, bandeau rouge, toit d'or à larges débords."""
        mur = trace(
            (x - 0.5 * l, y),
            (x - 0.44 * l, y - h),
            (x + 0.44 * l, y - h),
            (x + 0.5 * l, y),
        )
        remplir(
            mur, degrade(x - l / 2, 0, x + l / 2, 0, "#FFFFFF", "#FFF2E2", "#C2AEC2")
        )
        with decoupe(mur):
            remplir(
                rect(x - l, y - h, 2 * l, 0.27 * h),
                degrade(x - l / 2, 0, x + l / 2, 0, "#C2383A", "#8E1E32", "#5E1430"),
            )
            for k in range(fenetres + 1):
                ovale(
                    x - 0.4 * l + 0.8 * l * k / fenetres,
                    y - 0.87 * h,
                    0.05 * h + 0.16,
                    0.05 * h + 0.16,
                    "#FFD23E",
                )
            for j in range(etages):
                for k in range(fenetres):
                    fx = x + 0.86 * l * ((k + 0.5) / fenetres - 0.5)
                    fy = y - h * (0.60 - 0.36 * j)
                    w, q = 0.11 * l, 0.22 * h
                    remplir(
                        trace(
                            (fx - 1.25 * w, fy - 0.12 * q),
                            (fx + 1.25 * w, fy - 0.12 * q),
                            (fx + w, fy + q),
                            (fx - w, fy + q),
                        ),
                        "#C2622E",
                    )
                    remplir(
                        rect(fx - 0.78 * w, fy + 0.1 * q, 1.56 * w, 0.78 * q), "#3E1E32"
                    )
                    ligne(fx, fy + 0.1 * q, fx, fy + 0.88 * q, "#FFC23E", 0.18)
        for dy, d, c1, c2 in (
            (0.0, 0.70, "#FFE27E", "#D2862E"),
            (0.17, 0.42, "#FFEE9E", "#E29A32"),
        ):
            yy = y - h - dy * h
            remplir(
                trace(
                    (x - d * l, yy + 0.02 * h),
                    (x - 0.6 * d * l, yy - 0.10 * h, x - 0.36 * d * l, yy - 0.2 * h),
                    (x + 0.36 * d * l, yy - 0.2 * h),
                    (x + 0.6 * d * l, yy - 0.10 * h, x + d * l, yy + 0.02 * h),
                    (x, yy + 0.07 * h, x - d * l, yy + 0.02 * h),
                ),
                degrade(0, yy - 0.2 * h, 0, yy + 0.05 * h, c1, c2),
            )
            trait(
                trace(
                    (x - d * l, yy + 0.03 * h),
                    (x, yy + 0.08 * h, x + d * l, yy + 0.03 * h),
                    ferme=False,
                ),
                "#8E3E2E",
                0.3,
            )
        if fleche:
            ligne(x, y - 1.36 * h, x, y - 1.56 * h, "#FFD23E", 0.4)
            ovale(x, y - 1.44 * h, 0.07 * h, 0.05 * h, "#FFE27E")

    def taktshang():
        alea = random.Random(8)
        halo(80, 50, 24, 9, "#FFF2D2", 90)
        corniche = trace(
            (60.0, 62.4),
            (64, 58.6),
            (72, 57.4),
            (80, 56.6),
            (90, 54.0),
            (101, 52.6),
            (101, 64),
            (86, 64.6),
            (72, 66.6),
            (62, 67.4),
        )
        batisse(94.6, 50.6, 11.0, 12.0, 2, 3)
        remplir(corniche, degrade(0, 53, 0, 67, "#B2BE72", "#7E7E5E", "#5E4A5E"))
        batisse(82.4, 57.0, 15.6, 14.6, 2, 4)
        batisse(68.8, 60.4, 11.6, 11.0, 2, 3)
        batisse(76.0, 65.4, 8.4, 6.4, 1, 3, False)
        for k in range(9):  # escalier de la gorge
            remplir(
                rect(83.0 + 1.5 * k, 65.2 - 1.05 * k, 3.0, 1.2),
                "#F2DEC2" if k % 2 else "#C2A2A2",
            )
        for x, y, r in (
            (62.4, 63.6, 1.9),
            (66.4, 65.8, 2.2),
            (71.0, 67.4, 2.0),
            (80.8, 66.8, 1.8),
            (89.0, 63.0, 1.7),
            (97.6, 60.6, 2.4),
        ):
            feuillu(x, y, r, 0.8 * r, "#2E5E4E", "#5E9A4E", "#D2D26E", alea, 0.8)

    def prieres(x1, y1, cx, cy, x2, y2, n):
        """Guirlande de drapeaux de prière : bleu, blanc, rouge, vert, jaune."""
        courbe(x1, y1, cx, cy, x2, y2, "#7E4E5E", 0.26)
        for k in range(n):
            t, u = (k + 0.1) / n, (k + 0.9) / n
            (xa, ya), (xb, yb) = [
                (
                    (1 - v) ** 2 * x1 + 2 * v * (1 - v) * cx + v * v * x2,
                    (1 - v) ** 2 * y1 + 2 * v * (1 - v) * cy + v * v * y2,
                )
                for v in (t, u)
            ]
            c = ("#2E72D2", "#FFFFFF", "#E2333E", "#2EA25E", "#FFC92E")[k % 5]
            h = 0.92 * abs(xb - xa) + 0.7
            b = 0.5 * math.sin(1.7 * k)
            remplir(
                trace(
                    (xa, ya),
                    (xb, yb),
                    (xb + b, yb + h),
                    (0.5 * (xa + xb) + b, 0.5 * (ya + yb) + h + 0.5, xa + b, ya + h),
                ),
                degrade(xa, 0, xb, 0, c, mix(c, "#5E3E6E", 0.22)),
            )
            for j in range(3):
                ligne(
                    xa + 0.24 * (xb - xa) + 0.4 * b,
                    ya + (0.3 + 0.2 * j) * h,
                    xb - 0.24 * (xb - xa) + 0.4 * b,
                    yb + (0.3 + 0.2 * j) * h,
                    rgba("#5E3E5E", 130),
                    0.14,
                )

    # 1.4 -- Tigresse volante et Guru Rinpoché ---------------------------------

    def membre(points, largeurs, couleur):
        m = ruban(lisser(points, 9), largeurs)
        m.addEllipse(QPointF(*points[0]), largeurs[0], largeurs[0])
        m.addEllipse(QPointF(*points[-1]), 1.15 * largeurs[-1], 1.05 * largeurs[-1])
        m.setFillRule(Qt.FillRule.WindingFill)
        remplir(m, couleur)
        return m

    def rayures(axe, largeurs, positions, c="#2E1A2A"):
        """Bandes effilées en travers d'un membre."""
        pts = lisser(axe, 9)
        n = len(pts) - 1
        for t in positions:
            i = max(1, min(n - 1, int(t * n)))
            (x0, y0), (x1, y1), (x2, y2) = pts[i - 1], pts[i], pts[i + 1]
            d = math.hypot(x2 - x0, y2 - y0) or 1
            nx, ny = -(y2 - y0) / d, (x2 - x0) / d
            u = t * (len(largeurs) - 1)
            k = min(int(u), len(largeurs) - 2)
            l = largeurs[k] + (largeurs[k + 1] - largeurs[k]) * (u - k)
            for s in (-1, 1):
                remplir(
                    trace(
                        (x1 + s * l * nx - 0.5 * ny * -1, y1 + s * l * ny - 0.5 * nx),
                        (x1 + 0.15 * s * l * nx, y1 + 0.15 * s * l * ny),
                        (x1 + s * l * nx + 0.6 * ny * -1, y1 + s * l * ny + 0.6 * nx),
                    ),
                    c,
                )

    def tigresse(x, y, e, angle):
        clair, orange, brun, nuit = "#FFC25E", "#F2822E", "#B24A26", "#2E1A2A"
        robe = degrade(0, -14, 0, 10, clair, orange, brun)
        with repere(x, y, e, angle):
            # Queue et membres du fond
            queue = [
                (-18.0, -4.0),
                (-26.0, -6.0),
                (-31.0, -13.4),
                (-27.0, -20.6),
                (-21.6, -19.0),
            ]
            membre(queue, (1.6, 1.5, 1.4, 1.3, 1.1), orange)
            rayures(
                queue, (1.6, 1.5, 1.4, 1.3, 1.1), (0.2, 0.32, 0.44, 0.56, 0.68, 0.8)
            )
            ovale(-21.4, -18.9, 1.5, 1.4, nuit)
            for axe, l in (
                ([(12.0, -3.0), (20.0, -6.4), (28.0, -11.0)], (3.8, 2.7, 1.8)),
                (
                    [(-13.0, 2.0), (-15.0, 9.6), (-22.0, 10.6), (-26.4, 15.6)],
                    (4.8, 3.6, 2.3, 1.6),
                ),
            ):
                membre(axe, l, brun)
                rayures(axe, l, (0.36, 0.54, 0.72))
            # Corps
            corps = trace(
                (15.0, -11.4),
                (7.0, -13.6, -1.0, -11.4),
                (-9.0, -11.4, -15.6, -9.0),
                (-22.6, -6.6, -21.6, 0.6),
                (-20.2, 6.6, -12.4, 5.6),
                (-4.0, 2.6, 3.0, 5.0),
                (12.0, 8.0, 17.0, 1.8),
                (20.0, -4.6, 15.0, -11.4),
            )
            remplir(corps, robe)
            with decoupe(corps):
                halo(-1.0, 6.4, 13.0, 4.0, "#FFF2D8", 235)
                for k, (px, l) in enumerate(
                    (
                        (-17.0, 8.4),
                        (-12.8, 8.0),
                        (-8.6, 7.4),
                        (-4.4, 7.4),
                        (-0.2, 7.8),
                        (4.0, 8.0),
                        (8.4, 8.6),
                    )
                ):
                    remplir(
                        ruban(
                            lisser(
                                [
                                    (px, -14),
                                    (px - 1.4, -14 + 0.55 * l),
                                    (px + 0.8, -14 + 1.4 * l),
                                ],
                                6,
                            ),
                            (1.0, 0.95, 0.1),
                        ),
                        nuit,
                    )
                    remplir(
                        ruban(
                            lisser(
                                [(px + 1.8, 8), (px + 1.0, 4.0), (px + 2.2, 0.4)], 6
                            ),
                            (0.7, 0.6, 0.1),
                        ),
                        rgba(nuit, 220),
                    )
            for axe, l in (
                ([(12.6, 1.0), (21.0, 3.2), (30.4, -1.8)], (4.6, 3.2, 2.0)),
                (
                    [(-15.4, 0.4), (-20.8, 7.6), (-28.4, 5.0), (-34.6, 8.4)],
                    (5.6, 4.0, 2.4, 1.8),
                ),
            ):
                membre(axe, l, degrade(0, -5, 0, 10, orange, "#E2722A", brun))
                rayures(axe, l, (0.34, 0.5, 0.66, 0.8))
                (px, py), s = axe[-1], 1 if axe[-1][0] > 0 else -1
                ovale(px + 0.5 * s, py, 2.5, 2.0, "#FFF2D8")
                for q in (-0.8, 0.1, 1.0):
                    courbe(
                        px + 1.4 * s,
                        py + q,
                        px + 2.2 * s,
                        py + q,
                        px + 2.7 * s,
                        py + 0.8 * q + 0.2,
                        nuit,
                        0.3,
                    )

    def tete_tigresse(x, y, e, angle):
        clair, orange, brun, nuit = "#FFC25E", "#F2822E", "#B24A26", "#2E1A2A"
        with repere(x, y, e, angle):
            for s in (-1, 1):
                ovale(5.4 * s, -6.2, 2.5, 2.5, nuit)
                ovale(5.3 * s, -5.9, 1.7, 1.7, "#FFD8C2")
            tete = trace(
                (0, -7.4),
                (5.0, -7.6, 6.9, -3.6),
                (8.2, -1.6),
                (7.6, -0.8),
                (8.8, 1.8),
                (7.4, 2.4),
                (7.2, 4.6),
                (4.6, 5.0, 3.0, 6.6),
                (1.4, 7.6, 0, 7.4),
                (-1.4, 7.6, -3.0, 6.6),
                (-4.6, 5.0, -7.2, 4.6),
                (-7.4, 2.4),
                (-8.8, 1.8),
                (-7.6, -0.8),
                (-8.2, -1.6),
                (-6.9, -3.6),
                (-5.0, -7.6, 0, -7.4),
            )
            remplir(tete, degrade(0, -8, 0, 7, clair, orange, brun))
            with decoupe(tete):
                for s in (-1, 1):
                    ovale(6.0 * s, 3.8, 3.6, 3.0, "#FFF6E2")
                    ovale(2.9 * s, -3.0, 2.0, 1.3, "#FFF6E2")
                    for px, py, qx, qy, rx, ry in (
                        (9, -2.6, 6.4, -1.8, 4.9, -0.6),
                        (9.4, 0.4, 6.8, 0.8, 5.2, 1.6),
                        (9.0, 3.4, 6.8, 3.2, 5.4, 3.6),
                        (5.0, -8.0, 3.6, -6.0, 3.6, -4.4),
                    ):
                        remplir(
                            ruban(
                                lisser([(px * s, py), (qx * s, qy), (rx * s, ry)], 5),
                                (0.85, 0.6, 0.08),
                            ),
                            nuit,
                        )
                for yy, l in ((-6.6, 2.4), (-5.2, 1.8), (-3.9, 1.1)):
                    remplir(
                        trace(
                            (-l, yy - 0.3),
                            (0, yy + 0.5, l, yy - 0.3),
                            (0, yy + 1.5, -l, yy - 0.3),
                        ),
                        nuit,
                    )
                ovale(0, 4.6, 3.6, 3.0, "#FFFBF0")
            for s in (-1, 1):
                remplir(
                    trace(
                        (1.2 * s, -0.4),
                        (2.6 * s, -2.6, 4.9 * s, -1.3),
                        (3.8 * s, 0.6, 1.2 * s, -0.4),
                    ),
                    nuit,
                )
                ovale(3.05 * s, -0.95, 1.12, 1.0, "#9EDE4E")
                ovale(3.05 * s + 0.2, -0.95, 0.5, 0.72, "#140C16")
                ovale(3.05 * s - 0.16, -1.3, 0.24, 0.24, "#FFFFFF")
            remplir(
                trace(
                    (-1.5, 2.0),
                    (0, 1.4, 1.5, 2.0),
                    (0.9, 3.4, 0, 3.6),
                    (-0.9, 3.4, -1.5, 2.0),
                ),
                "#E25E7E",
            )
            remplir(
                trace(
                    (-2.0, 4.6),
                    (0, 5.2, 2.0, 4.6),
                    (1.4, 7.0, 0, 7.0),
                    (-1.4, 7.0, -2.0, 4.6),
                ),
                "#7E1E32",
            )
            for s in (-1, 1):
                remplir(
                    trace((1.5 * s, 4.7), (0.8 * s, 4.9), (1.15 * s, 6.0)), "#FFFFFF"
                )
            trait(
                trace(
                    (-2.8, 4.0), (-1.4, 5.4, 0, 3.8), (1.4, 5.4, 2.8, 4.0), ferme=False
                ),
                nuit,
                0.36,
            )
            for s in (-1, 1):
                for d in (0, 0.8, 1.6):
                    courbe(
                        2.4 * s,
                        4.2 + 0.4 * d,
                        6.4 * s,
                        3.4 + d,
                        9.6 * s,
                        4.0 + 1.6 * d,
                        rgba("#FFFFFF", 230),
                        0.17,
                    )

    def guru(x, y, e, angle):
        """Guru Rinpoché assis, vajra en main et coiffe de lotus."""
        peau, ombre = "#F2C28E", "#C2825E"
        with repere(x, y, e, angle):
            for r, c in (
                (13.4, "#FFD23E"),
                (12.7, "#2E9E8E"),
                (11.4, "#E2455E"),
                (10.4, "#FFE8A2"),
            ):  # auréole
                ovale(0, -12.4, r, r, c)
            halo(0, -13, 10, 10, "#FFFFFF", 190)
            # Trident posé contre l'épaule
            ligne(-6.6, 0.6, -5.4, -23.0, "#C2822E", 0.62)
            for d in (-1.2, 0, 1.2):
                remplir(
                    trace(
                        (-5.4 + d - 0.3, -23),
                        (-5.4 + 1.3 * d, -26.4 + 0.6 * abs(d)),
                        (-5.4 + d + 0.3, -23),
                    ),
                    "#FFD23E",
                )
            remplir(trace((-6.4, -23.2), (-4.4, -23.2), (-5.4, -21.8)), "#E2333E")
            # Robe
            jambes = trace(
                (-9.0, 0.4),
                (-9.6, -4.6, -4.0, -5.0),
                (4.0, -5.0),
                (9.6, -4.6, 9.0, 0.4),
                (4.4, 2.8, 0, 2.2),
                (-4.4, 2.8, -9.0, 0.4),
            )
            remplir(jambes, degrade(0, -5, 0, 3, "#E2333E", "#A8143A", "#6E0E32"))
            trait(
                trace(
                    (-8.6, 0.9), (-4.4, 3.0, 0, 2.2), (4.4, 3.0, 8.6, 0.9), ferme=False
                ),
                "#FFD23E",
                0.7,
            )
            courbe(-6.4, -1.8, 0, 1.6, 6.4, -1.8, "#6E0E32", 0.4)
            buste = trace(
                (-4.4, -3.6),
                (-6.0, -9, -5.0, -13.0),
                (0, -15.4, 5.0, -13.0),
                (6.0, -9, 4.4, -3.6),
                (0, -2.4, -4.4, -3.6),
            )
            remplir(buste, degrade(-5, 0, 5, 0, "#FFD86E", "#F2A22E", "#C2662E"))
            remplir(trace((-1.8, -14.4), (1.8, -14.4), (0, -9.6)), "#2E72B2")
            remplir(
                trace(
                    (4.8, -13.0),
                    (1.4, -8, -4.6, -4.4),
                    (-2.6, -3.4),
                    (4.0, -6, 5.4, -10),
                ),
                "#C2283E",
            )
            # Bras : vajra levé, coupe au giron
            for pts, l in (
                ([(4.4, -11.8), (8.0, -8.6), (7.4, -12.8)], (1.8, 1.5, 0.9)),
                ([(-4.4, -11.8), (-6.4, -6.8), (-0.8, -5.2)], (1.8, 1.5, 0.9)),
            ):
                membre(pts, l, degrade(0, -13, 0, -4, "#FFC24E", "#D27A2E"))
                ovale(*pts[-1], 1.15, 1.05, peau)
            with repere(7.5, -14.0, 1.0, 24):
                for s in (-1, 1):
                    remplir(
                        trace(
                            (0, 0),
                            (1.3, 1.0 * s, 0.9, 2.2 * s),
                            (0, 3.4 * s),
                            (-0.9, 2.2 * s),
                            (-1.3, 1.0 * s, 0, 0),
                        ),
                        "#FFE27E",
                    )
                ovale(0, 0, 0.6, 0.6, "#D2822E")
            remplir(
                trace(
                    (-1.6, -6.2),
                    (1.8, -6.2),
                    (1.2, -4.2, 0.1, -4.2),
                    (-1.0, -4.2, -1.6, -6.2),
                ),
                "#5E7ED2",
            )
            # Tête
            remplir(rect(-1.1, -16.0, 2.2, 2.4), ombre)
            for s in (-1, 1):
                ovale(3.0 * s, -18.0, 0.7, 1.2, peau)
                ovale(3.1 * s, -16.6, 0.55, 0.55, "#FFD23E")
            remplir(
                trace(
                    (-2.9, -19.2),
                    (-3.0, -22, 0, -22),
                    (3.0, -22, 2.9, -19.2),
                    (2.8, -16, 0, -15.0),
                    (-2.8, -16, -2.9, -19.2),
                ),
                degrade(-3, 0, 3, 0, "#FFDCB2", peau, ombre),
            )
            for s in (-1, 1):
                courbe(0.6 * s, -18.8, 1.4 * s, -18.4, 2.2 * s, -19.0, "#3E1E26", 0.34)
                courbe(0.5 * s, -20.0, 1.4 * s, -20.6, 2.3 * s, -20.1, "#3E1E26", 0.26)
                courbe(0.1 * s, -17.2, 0.9 * s, -17.5, 1.5 * s, -16.8, "#3E1E26", 0.26)
            courbe(-0.7, -16.6, 0, -16.2, 0.7, -16.6, "#B2324E", 0.36)
            remplir(trace((-0.35, -15.6), (0.35, -15.6), (0, -14.6)), "#3E1E26")
            coiffe = trace(
                (-3.4, -20.4),
                (-5.0, -23.0, -3.6, -24.4),
                (-2.6, -23.2),
                (-2.4, -26.8, 0, -28.4),
                (2.4, -26.8, 2.6, -23.2),
                (3.6, -24.4),
                (5.0, -23.0, 3.4, -20.4),
                (0, -22.4, -3.4, -20.4),
            )
            remplir(coiffe, degrade(0, -28, 0, -20, "#FF6E5E", "#D2283E", "#8E1236"))
            trait(
                trace((-3.4, -20.5), (0, -22.5, 3.4, -20.5), ferme=False),
                "#FFD23E",
                0.6,
            )
            ovale(0, -24.0, 1.1, 1.1, "#FFD23E")
            ovale(0, -24.5, 0.8, 0.8, "#FFFFFF")
            remplir(
                trace((-0.4, -28.0), (-0.6, -31, 0.8, -32.2), (1.0, -29.6, 0.4, -28.0)),
                "#FFFFFF",
            )

    # 1.5 -- Premier plan : takin et pavots bleus ------------------------------

    def eperon():
        alea = random.Random(12)
        contour = trace(
            (-1, 96),
            (-1, 86.0),
            (12, 83.6, 24, 85.8),
            (36, 87.6, 48, 86.8),
            (60, 85.0, 76, 85.4),
            (90, 85.0, 102, 82.6),
            (102, 96),
        )
        remplir(contour, degrade(0, 83, 0, 94, "#B2CE62", "#5E9A4E", "#2E6A4E"))
        herbes(
            190, (-1, 84.6, 101, 94), 3.4, ("#2E7E4E", "#7EB24E", "#D2DE72"), alea, 0.3
        )

    def pavot(x, y, r, tige, graine):
        """Pavot bleu de l'Himalaya, fleur nationale."""
        alea = random.Random(graine)
        courbe(x, y, x + 0.8, y + 0.5 * tige, x - 0.4, y + tige, "#4E8E4E", 0.6)
        feuille(x + 0.2, y + 0.7 * tige, 200, 4.2, 0.9, "#5EA24E", "#C2E28E")
        feuille(x + 0.2, y + 0.55 * tige, -24, 4.0, 0.9, "#4E924E", "#C2E28E")
        a = alea.uniform(0, 90)
        for k in range(4):
            with repere(x, y, r, a + 90 * k):
                petale = trace(
                    (0, 0),
                    (0.1, -0.7, 0.72, -0.66),
                    (0.96, -0.3),
                    (1.16, -0.1, 1.0, 0.24),
                    (0.84, 0.66),
                    (0.3, 0.7, 0, 0),
                )
                remplir(petale, radial(0, 0, 1.1, "#D2F6FF", "#5EB6F6", "#2E6EDA"))
                trait(petale, rgba("#1E3E9E", 170), 0.05)
                for d in (-0.35, 0, 0.35):
                    ligne(0.24, 0.6 * d, 0.84, d, rgba("#1E4EB2", 110), 0.03)
        for k in range(12):
            t = math.tau * k / 12
            ligne(
                x,
                y,
                x + 0.36 * r * math.cos(t),
                y + 0.36 * r * math.sin(t),
                "#FFC22E",
                0.14,
            )
            ovale(
                x + 0.38 * r * math.cos(t),
                y + 0.38 * r * math.sin(t),
                0.08 * r,
                0.08 * r,
                "#FF9E1E",
            )
        ovale(x, y, 0.16 * r, 0.16 * r, "#C2DE5E")

    def takin(x, y, e, sens):
        """Tête de chèvre au nez busqué sur un corps de bœuf laineux."""
        or_, miel, brun, nuit = "#FFD88E", "#D29A4E", "#8E5A3A", "#3E2632"
        with repere(x, y, e, 0, sens):
            halo(0, 0.4, 17, 1.6, "#2E4E3E", 220)
            for hx, kx, fx, c in (
                (-8.4, -9.4, -7.6, "#5E3A32"),
                (8.0, 9.8, 9.0, "#6E4636"),
            ):  # pattes du fond
                remplir(ruban([(hx, -9), (kx, -4.4), (fx, -0.6)], (2.6, 1.7, 1.4)), c)
                remplir(rect(fx - 1.5, -1.2, 3.2, 1.4), nuit)
            corps = trace(
                (-14.6, -7.0),
                (-17.4, -14.0, -12.0, -17.6),
                (-5.0, -19.4, 1.0, -20.2),
                (7.0, -23.4, 11.6, -20.6),
                (16.4, -17.4, 14.0, -9.4),
                (12.4, -5.4, 6.0, -5.6),
                (-4.0, -4.6, -14.6, -7.0),
            )
            remplir(corps, degrade(-16, 0, 15, 0, brun, miel, or_))
            with decoupe(corps):
                halo(-2, -4.0, 13, 3.6, "#4E2E32", 200)
            frange = [(-15.0, -9.0)]
            for k in range(15):  # longs poils du ventre
                px = -14.6 + 1.9 * k
                frange += [(px + 0.9, -3.6 - 0.8 * math.sin(1.9 * k)), (px + 1.9, -5.8)]
            remplir(
                trace(*frange, (13.6, -10.0)),
                degrade(0, -10, 0, -4.6, rgba("#8E5A38", 0), "#7E4E34"),
            )
            pelage(
                [(-12, -14), (-4, -15.6), (4, -16.4)],
                2.4,
                2.6,
                -0.4,
                1.0,
                (rgba("#6E4232", 150), rgba("#FFE8B2", 120)),
                0.22,
                5,
                60,
            )
            for hx, kx, fx, c in (
                (-12.0, -13.4, -11.8, brun),
                (11.0, 12.6, 12.2, miel),
            ):
                remplir(
                    ruban([(hx, -10), (kx, -4.8), (fx, -0.6)], (3.4, 2.0, 1.6)),
                    degrade(0, -10, 0, 0, c, "#5E3A32"),
                )
                remplir(
                    trace(
                        (fx - 1.8, 0.4),
                        (fx - 1.6, -1.6),
                        (fx + 1.6, -1.6),
                        (fx + 2.2, 0.4),
                    ),
                    nuit,
                )
            # Tête levée, cornes, nez busqué
            with repere(13.4, -19.4, 1.0, -24):
                for dx, dy, c in ((-1.0, -0.8, "#4E3238"), (0.6, 0.2, "#7E5A4E")):
                    corne = lisser(
                        [
                            (1.6 + dx, -4.2 + dy),
                            (3.2 + dx, -7.6 + dy),
                            (-1.0 + dx, -9.6 + dy),
                            (-5.4 + dx, -8.4 + dy),
                        ],
                        7,
                    )
                    remplir(
                        ruban(corne, (1.5, 1.35, 0.9, 0.15)),
                        degrade(-6, 0, 4, 0, nuit, c),
                    )
                remplir(
                    trace(
                        (-2.6, -3.0), (-7.0, -4.4, -8.2, -1.8), (-5.6, 0.4, -2.2, -0.6)
                    ),
                    degrade(-8, 0, -2, 0, "#5E3A32", miel),
                )
                encolure = trace(
                    (-6.6, -1.0),
                    (-2.0, -5.0, 1.0, -3.0),
                    (3.4, 2.0, 1.6, 7.6),
                    (-2.0, 12.0, -7.0, 9.0),
                )
                remplir(encolure, degrade(-6, 0, 3, 0, or_, miel))
                remplir(
                    trace((4.0, 4.2), (6.6, 5.0), (5.2, 9.6)), "#6E4232"
                )  # barbiche
                tete = trace(
                    (-2.8, -2.2),
                    (-0.2, -5.4, 3.6, -4.2),
                    (7.0, -4.2, 10.6, -1.4),
                    (14.2, 1.2, 13.8, 3.6),
                    (13.0, 5.8, 9.8, 4.9),
                    (6.4, 3.6, 3.2, 4.6),
                    (-3.2, 4.4, -2.8, -2.2),
                )
                remplir(tete, degrade(-3, 0, 13, 0, or_, miel, "#7E4E3A", nuit))
                ovale(12.5, 1.9, 0.6, 0.8, "#140C16")
                courbe(12.6, 4.2, 10.4, 3.2, 8.2, 3.6, "#1E1220", 0.4)
                ovale(3.4, -1.5, 1.25, 1.3, "#FFFFFF")
                ovale(3.7, -1.7, 0.88, 1.0, "#2A1622")
                ovale(3.95, -2.05, 0.32, 0.32, "#FFFFFF")
                courbe(2.0, -3.0, 3.4, -3.8, 4.9, -2.9, "#7E4E32", 0.36)

    def frise():
        """Nœuds sans fin et damier tissé."""
        remplir(rect(-1, 93.2, 102, 8), degrade(0, 93, 0, 100, "#A8143A", "#7E0E36"))
        for y in (93.2, 99.4):
            for k in range(51):
                remplir(rect(-1 + 2 * k, y, 1.0, 0.8), "#FFD23E")
                remplir(rect(2 * k, y, 1.0, 0.8), "#2E72B2")
        for k in range(9):
            x, y = 5.6 + 11.1 * k, 96.7
            with repere(x, y, 0.62, 45):
                for d in (-1.5, 0, 1.5):
                    trait(trace((-2.7, d), (2.7, d), ferme=False), "#FFD86E", 0.72)
                    trait(trace((d, -2.7), (d, 2.7), ferme=False), "#FFD86E", 0.72)
                for sx, sy in ((1, 1), (-1, -1)):
                    trait(
                        trace((2.7 * sx, -1.5 * sy), (2.7 * sx, 0), ferme=False),
                        "#FFD86E",
                        0.72,
                    )
                    trait(
                        trace((-1.5 * sx, 2.7 * sy), (0, 2.7 * sy), ferme=False),
                        "#FFD86E",
                        0.72,
                    )
            for d in (-1.0, 0, 1.0):
                remplir(
                    trace(
                        (x + 5.55, y - 1.7 + 0.0 * d),
                        (x + 5.55 + 1.0, y),
                        (x + 5.55, y + 1.7),
                        (x + 5.55 - 1.0, y),
                    ),
                    "#2EA27E",
                )
            remplir(
                trace(
                    (x + 5.55, y - 0.8),
                    (x + 6.05, y),
                    (x + 5.55, y + 0.8),
                    (x + 5.05, y),
                ),
                "#FFFFFF",
            )

    def drapeau():
        """Dragon-tonnerre blanc sur jaune et orange."""
        l, h = 19.5, 13.0
        dragon = (
            "121.0,12.7 117.7,22.0 119.3,20.7 124.0,21.0 118.3,24.3 122.7,23.0 127.7,24.0 "
            "116.0,26.7 114.3,34.0 117.0,33.3 116.3,31.3 119.0,33.3 119.0,30.7 120.0,30.7 "
            "121.3,33.0 124.7,34.0 124.7,35.7 123.3,34.0 112.7,34.3 111.7,37.3 111.7,34.0 "
            "110.0,33.0 109.0,34.0 110.7,35.7 110.7,39.3 108.7,38.3 107.7,40.0 107.3,38.0 "
            "105.0,38.7 106.7,36.7 103.0,33.7 95.7,34.7 99.7,38.7 93.0,35.3 94.7,38.0 104.0,41.7 "
            "111.0,41.0 112.7,37.0 116.7,35.3 122.3,41.7 121.0,45.0 117.3,47.0 114.0,47.0 "
            "110.3,45.0 104.3,47.7 105.3,50.7 103.3,49.3 102.7,52.0 101.3,50.7 101.7,48.3 99.7,49.0 "
            "100.7,46.3 97.7,46.3 96.3,53.0 92.0,59.7 92.0,61.3 100.0,63.7 103.7,61.7 104.7,59.7 "
            "109.3,59.7 106.0,63.0 109.7,63.0 111.0,64.7 111.3,73.0 109.0,74.7 103.0,74.3 99.7,71.7 "
            "99.7,67.3 92.0,66.0 87.0,62.7 86.0,64.3 85.3,62.3 82.0,63.7 84.7,61.0 82.3,59.3 "
            "86.0,59.7 86.3,57.7 69.0,54.0 63.7,54.7 61.7,57.0 61.7,64.0 63.7,63.7 65.3,59.3 "
            "68.3,59.3 69.0,60.3 67.3,60.7 66.3,63.0 71.3,62.3 74.0,67.7 72.7,70.3 69.3,71.3 "
            "62.0,68.7 61.7,73.7 64.0,77.3 69.3,78.0 70.3,80.7 69.7,84.0 68.7,80.7 66.0,80.0 "
            "67.0,83.0 66.0,87.3 62.3,90.3 58.0,88.0 56.7,84.3 56.7,81.0 60.0,78.0 58.7,75.0 "
            "57.3,76.7 56.7,75.3 54.0,75.7 56.3,73.7 55.0,72.3 57.3,72.3 57.7,71.0 55.0,69.7 "
            "51.0,72.0 44.7,78.7 40.3,79.7 44.0,77.0 43.0,76.7 38.3,79.3 40.7,75.7 30.7,82.7 "
            "21.7,85.0 33.0,78.0 26.0,80.3 24.3,80.0 27.0,78.0 36.7,74.3 30.7,74.0 39.7,72.3 "
            "30.7,69.3 43.0,70.7 41.3,69.7 46.0,69.7 45.7,68.3 48.3,68.0 47.7,66.7 49.7,65.7 "
            "48.0,64.7 51.0,63.3 52.7,58.3 48.7,57.7 53.7,55.3 53.7,52.7 55.3,51.7 55.7,49.0 "
            "52.7,48.3 61.0,46.0 61.7,44.0 64.0,44.0 62.7,41.7 66.3,43.7 72.7,44.3 72.7,41.7 "
            "76.0,46.0 83.7,49.3 81.7,47.0 85.0,47.3 84.7,45.7 80.7,44.3 83.7,43.3 82.3,40.0 "
            "80.7,39.3 80.7,37.7 77.0,39.7 78.3,35.0 75.7,36.0 79.0,33.0 80.3,27.7 72.3,28.3 "
            "73.3,27.0 82.0,25.0 81.7,23.3 87.3,24.7 81.7,22.3 78.3,22.3 77.7,23.7 79.3,24.7 "
            "77.0,24.3 76.7,22.7 78.3,21.0 85.3,22.0 85.7,20.0 83.7,19.7 86.3,18.7 82.3,17.7 "
            "88.7,17.0 91.7,18.7 92.0,17.3 90.3,16.3 92.7,16.3 88.7,15.0 92.0,15.0 101.0,20.3 "
            "108.0,20.3 109.0,22.0 107.7,23.3 108.7,22.3 114.3,23.3 / 86.3,17.3 90.0,19.7 / "
            "93.7,17.3 97.3,20.3 / 93.3,18.3 93.0,20.3 94.7,20.3 / 88.7,19.3 87.3,20.0 89.7,21.0 "
            "90.7,20.7 / 87.3,20.3 87.3,21.7 89.3,22.3 / 106.3,28.3 104.3,30.3 110.7,31.7 "
            "111.7,30.0 109.7,30.3 109.3,28.7 107.3,29.7 / 105.3,31.7 108.3,33.3 109.0,32.7 / "
            "91.3,32.7 93.0,35.0 / 95.0,32.7 93.7,33.0 95.0,34.3 96.3,33.3"
        )
        with cadre_drapeau(l, h):
            remplir(rect(0, 0, l, h), "#FFCD00")
            remplir(trace((l, 0), (l, h), (0, h)), "#FF671F")
            forme = QPainterPath()
            for contour in dragon.split(" / "):
                points = [
                    [float(v) * h / 100 for v in xy.split(",")]
                    for xy in contour.split()
                ]
                forme.moveTo(*points[0])
                for point in points[1:]:
                    forme.lineTo(*point)
                forme.closeSubpath()
            remplir(forme, "#FFFFFF")

    # 1.6 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        himalaya()
        falaise()
        for x, y, h in (
            (60.6, 76.0, 9),
            (56.6, 80.6, 10),
            (64.6, 79.0, 8),
            (98.4, 74.0, 9),
            (52.4, 86.0, 9),
        ):
            pin(x, y, h)
        taktshang()
        nuee(12.0, 72.6, 1.0, 1)
        nuee(44.0, 79.0, 0.9, -1)
        prieres(61.0, 66.0, 34.0, 88.0, -2.0, 67.0, 21)
        nuee(4.0, 54.6, 0.72, 1)
        nuee(52.4, 55.4, 0.5, -1)
        tigresse(32.0, 50.6, 0.84, -12)
        guru(28.6, 41.4, 0.82, -6)
        tete_tigresse(46.6, 37.4, 0.98, -4)
        eperon()
        takin(83.6, 90.8, 0.92, -1)
        for x, y, r, t, g in (
            (6.4, 78.0, 4.4, 14, 1),
            (16.4, 82.6, 3.8, 10, 2),
            (26.2, 85.6, 3.2, 7, 3),
            (57.4, 86.4, 2.8, 6, 5),
        ):
            pavot(x, y, r, t, g)
        assombrir_bords("#2E1E5E", 80)
        frise()
        drapeau()
    finally:
        painter.restore()
