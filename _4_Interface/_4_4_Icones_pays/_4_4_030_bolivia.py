################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.030 – Bolivie                                                            #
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


def draw_bolivia_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    À La Paz, depuis 2001, des jeunes déguisés en zèbres dansent sur les passages piétons
    pour calmer la circulation : celui-ci fait traverser une dame en pollera, bébé au dos,
    pendant qu'un minibus attend, lama compris. Au crépuscule s'allument les maisons
    de brique, les cabines du téléphérique et les neiges de l'Illimani ; frise d'aguayo.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (4.0, 30.0)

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

    # 1.2 -- Crépuscule sur l'Illimani -----------------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 60),
            degrade(0, 0, 0, 46, "#141450", "#3A2A86", "#8E3E9E", "#F26E7E", "#FFB26E"),
        )
        etoiles(80, 24, random.Random(3640))
        halo(84, 10.4, 15, 15, "#FFF2D2", 130)
        ovale(84, 10.4, 5.0, 5.0, radial(82.6, 9.0, 7, "#FFFFF2", "#FFF2C2", "#E2C2A2"))
        for x, y, r in ((82.4, 9.0, 0.9), (85.6, 11.8, 1.2), (84.4, 7.4, 0.6)):
            ovale(x, y, r, 0.8 * r, rgba("#C29E8E", 120))

    def illimani():
        alea = random.Random(6438)
        montagne(
            (
                (18, 37),
                (27, 31.4),
                (35, 33.4),
                (44, 20.6),
                (49.4, 24.4),
                (55, 17.4),
                (61, 23.2),
                (67, 19.6),
                (77, 32),
                (85, 30),
                (96, 36),
            ),
            46,
            "#C25E8E",
            "#4E2E7E",
            alea,
            ("#FFE2C2", "#B27EC2"),
            30.6,
            0.8,
        )
        brume(34, 12, "#FF9E8E", 150)

    def colline(points, c1, c2, graine, n, taille):
        """Versant couvert de maisons de brique, fenêtres allumées."""
        alea = random.Random(graine)
        axe = lisser(points, 8)
        contour = trace((-2, 72), *axe, (102, 72))
        haut = min(y for _, y in points)
        remplir(contour, degrade(0, haut, 0, 68, c1, c2))

        def crete(x):
            for (xa, ya), (xb, yb) in zip(axe, axe[1:]):
                if xa <= x <= xb:
                    return ya + (yb - ya) * (x - xa) / max(0.01, xb - xa)
            return 60

        murs = {}
        vitres = QPainterPath()
        rangs = 9
        for j in range(rangs):
            for k in range(nombre(n)):
                x = -1 + 102 * (k + alea.uniform(0, 0.9)) / nombre(n)
                y = crete(x) + 0.6 + j * taille * 1.02 + alea.uniform(-0.5, 0.5)
                if y > 64:
                    continue
                l, h = taille * alea.uniform(0.8, 1.35), taille * alea.uniform(0.8, 1.5)
                c = alea.choice(
                    (
                        "#A84E4E",
                        "#8E3E52",
                        "#C2624E",
                        "#7E3862",
                        "#B2565E",
                        "#6E3464",
                        "#D2825E",
                        "#4E7EA2",
                    )
                )
                murs.setdefault(c, QPainterPath()).addRect(QRectF(x, y - h, l, h + 0.5))
                for q in range(2):
                    if alea.random() < 0.62:
                        vitres.addRect(
                            QRectF(
                                x + l * (0.16 + 0.44 * q),
                                y - 0.72 * h,
                                0.24 * l,
                                0.3 * h,
                            )
                        )
        for c, p in murs.items():
            remplir(p, c)
            trait(p, rgba("#2E1446", 110), 0.12)
        remplir(vitres, "#FFE27E")

    def telepherique():
        """Trois lignes de couleur au-dessus de la ville."""
        for d in (0, 1.0):
            courbe(-2, 41.0 + d, 50, 34.0 + d, 102, 14.0 + d, "#2A1A4E", 0.3)
        remplir(
            trace((93.0, 48), (95.0, 17.0), (96.6, 17.0), (98.6, 48)),
            degrade(93, 0, 98, 0, "#D2C2E2", "#7E6EA8"),
        )
        remplir(rect(92.0, 16.0, 7.6, 1.2), "#E2D6F2")
        for x, y, c in (
            (13.4, 38.8, "#E2283E"),
            (41.4, 33.0, "#FFC92E"),
            (71.4, 24.6, "#2EB27E"),
        ):
            with repere(x, y, 1.02):
                ligne(0, 0, 0, 2.8, "#E2D6F2", 0.5)
                halo(0, 6.4, 7, 6, "#FFE28E", 120)
                cabine = trace(
                    (-3.4, 3.6),
                    (-4.6, 4.2, -4.6, 6.0),
                    (-4.2, 9.4),
                    (-3.6, 10.6, -2.6, 10.6),
                    (2.6, 10.6),
                    (3.6, 10.6, 4.2, 9.4),
                    (4.6, 6.0),
                    (4.6, 4.2, 3.4, 3.6),
                    (0, 2.6, -3.4, 3.6),
                )
                remplir(
                    cabine,
                    degrade(
                        -4, 0, 4, 0, mix(c, "#FFFFFF", 0.3), c, mix(c, "#1E1446", 0.3)
                    ),
                )
                for x1, x2 in ((-3.7, -0.3), (0.3, 3.7)):
                    remplir(
                        rect(x1, 4.7, x2 - x1, 3.1),
                        degrade(0, 4.7, 0, 7.8, "#FFF6C2", "#FFD27E"),
                    )
                for px in (-2.2, 1.6):
                    ovale(px, 6.3, 0.6, 0.66, "#5E2E4E")
                    remplir(rect(px - 0.7, 6.9, 1.4, 0.9), "#5E2E4E")

    # 1.3 -- Chaussée et minibus -----------------------------------------------

    def chaussee():
        remplir(
            rect(-1, 62.0, 102, 34),
            degrade(0, 62, 0, 94, "#4E3A72", "#3E2E62", "#2A2050"),
        )
        remplir(rect(-1, 61.4, 102, 1.3), "#A88EC2")
        for k in range(-6, 13):  # bandes du passage, vues en perspective
            x = 50 + 8.6 * k

            def fuite(px, y):
                return 48 + (px - 48) * (0.46 + 0.54 * (y - 60) / 30)

            remplir(
                trace(
                    (fuite(x, 74.4), 74.4),
                    (fuite(x + 4.9, 74.4), 74.4),
                    (fuite(x + 4.9, 94), 94),
                    (fuite(x, 94), 94),
                ),
                degrade(0, 74, 0, 94, "#D2C6EE", "#FFFFFF"),
            )
        halo(80, 81, 20, 6, "#FFE28E", 130)

    def lettres(texte, x, y, h, c, ep):
        """Capitales en traits droits."""
        formes = {
            "E": (((2, 0), (0, 0), (0, 4), (2, 4)), ((0, 2), (1.6, 2))),
            "L": (((0, 0), (0, 4), (2, 4)),),
            "A": (((0, 4), (1, 0), (2, 4)), ((0.4, 2.7), (1.6, 2.7))),
            "T": (((0, 0), (2, 0)), ((1, 0), (1, 4))),
            "O": (((0, 0), (2, 0), (2, 4), (0, 4), (0, 0)),),
        }
        for signe in texte:
            for points in formes.get(signe, ()):
                trait(
                    trace(
                        *[(x + px * h / 4, y + py * h / 4) for px, py in points],
                        ferme=False
                    ),
                    c,
                    ep,
                )
            x += 0.74 * h if signe != " " else 0.4 * h

    def lama(x, y, e):
        """Tête de lama à pompons, passager du minibus."""
        with repere(x, y, e):
            remplir(
                trace((-2.6, 9), (-2.8, 3), (-3.0, -1), (3.0, -1), (2.8, 3), (2.6, 9)),
                degrade(-3, 0, 3, 0, "#FFFFFF", "#E2D2D2"),
            )
            for s in (-1, 1):
                remplir(
                    trace(
                        (1.2 * s, -4.4),
                        (1.6 * s, -9.0, 3.2 * s, -9.6),
                        (4.2 * s, -6.6, 2.8 * s, -3.4),
                    ),
                    "#F2E2DA",
                )
                remplir(
                    trace(
                        (1.8 * s, -4.8),
                        (2.2 * s, -7.8, 3.0 * s, -8.2),
                        (3.4 * s, -6.2, 2.6 * s, -4.2),
                    ),
                    "#F2A2A8",
                )
                for k in range(3):
                    ovale(
                        3.1 * s,
                        -4.6 + 1.3 * k,
                        0.75,
                        0.75,
                        ("#F2387E", "#FFC92E", "#2EB2A2")[k],
                    )
            remplir(
                trace(
                    (-3.4, -1.6),
                    (-3.6, -5.8, 0, -6.0),
                    (3.6, -5.8, 3.4, -1.6),
                    (3.4, 3.6, 0, 3.8),
                    (-3.4, 3.6, -3.4, -1.6),
                ),
                degrade(-3, 0, 3, 0, "#FFFFFF", "#FFF6EA", "#D2C2C6"),
            )
            for k in range(5):
                ovale(-1.8 + 0.9 * k, -5.8 - 0.4 * (k % 2), 0.9, 0.8, "#FFFFFF")
            ovale(0, 1.4, 2.1, 1.7, "#FFE8D8")
            for s in (-1, 1):
                ovale(1.7 * s, -1.6, 0.86, 0.96, "#241430")
                ovale(1.7 * s - 0.25, -1.95, 0.28, 0.28, "#FFFFFF")
                ligne(1.0 * s, -2.9, 2.4 * s, -2.7, "#241430", 0.24)
            remplir(trace((-0.8, 0.5), (0.8, 0.5), (0, 1.4)), "#5E3E4E")
            trait(
                trace(
                    (-1.1, 2.0), (-0.4, 2.7, 0, 1.4), (0.4, 2.7, 1.1, 2.0), ferme=False
                ),
                "#5E3E4E",
                0.26,
            )

    def minibus(x, y, e):
        """De face, à l'arrêt devant les zèbres."""
        with repere(x, y, e):
            halo(0, 0.4, 16, 1.8, "#140E32", 230)
            for s in (-1, 1):
                remplir(rect(9.0 * s - 2.0, -4.0, 4.0, 4.4), "#14101E")
            caisse = trace(
                (-12.4, -2.4),
                (-12.8, -16),
                (-11.0, -27.0),
                (-10.4, -29.4, -8.0, -29.4),
                (8.0, -29.4),
                (10.4, -29.4, 11.0, -27.0),
                (12.8, -16),
                (12.4, -2.4),
            )
            remplir(caisse, degrade(-12, 0, 12, 0, "#FFFFFF", "#F2F2FF", "#A8A2D2"))
            remplir(
                trace((-12.6, -10.4), (12.6, -10.4), (12.5, -6.6), (-12.5, -6.6)),
                degrade(-12, 0, 12, 0, "#2EB2D2", "#1E7EB2"),
            )
            remplir(rect(-12.5, -11.4, 25, 0.8), "#F2387E")
            remplir(
                trace((-7.4, -32.6), (7.4, -32.6), (7.0, -29.2), (-7.0, -29.2)),
                "#1E1642",
            )
            lettres("EL ALTO", -5.1, -32.0, 2.2, "#FFD23E", 0.42)
            vitre = trace((-11.0, -14.2), (-9.8, -26.6), (9.8, -26.6), (11.0, -14.2))
            remplir(vitre, degrade(0, -27, 0, -14, "#3E4E9E", "#6E72C2"))
            with decoupe(vitre):
                halo(0, -18, 11, 9, "#FFE28E", 130)
                # Chauffeur ébahi
                remplir(
                    trace(
                        (-9.6, -13),
                        (-8.8, -17.6, -5.4, -17.8),
                        (-2.0, -17.6, -1.2, -13),
                    ),
                    "#E2583E",
                )
                ovale(-5.4, -20.6, 2.6, 2.9, "#B2704E")
                remplir(
                    trace(
                        (-8.2, -21.6),
                        (-8.4, -25.0, -5.4, -25.0),
                        (-2.4, -25.0, -2.6, -21.6),
                        (-5.4, -23.0, -8.2, -21.6),
                    ),
                    "#241430",
                )
                for d in (-1.1, 1.1):
                    ovale(-5.4 + d, -20.8, 0.8, 0.9, "#FFFFFF")
                    ovale(-5.4 + d - 0.2, -20.7, 0.4, 0.46, "#241430")
                ovale(-5.4, -18.7, 0.6, 0.8, "#5E1E32")
                trait(
                    trace(
                        (-8.6, -13.6),
                        (-8.2, -16.6, -5.4, -16.6),
                        (-2.6, -16.6, -2.2, -13.6),
                        ferme=False,
                    ),
                    "#1E1642",
                    0.7,
                )
                lama(4.8, -19.4, 0.92)
            trait(vitre, "#1E1642", 0.6)
            ligne(0, -26.4, 0, -14.4, "#1E1642", 0.5)
            remplir(
                trace((-6.4, -24.4), (-9.4, -14.4), (-10.4, -14.4), (-8.4, -24.4)),
                rgba("#FFFFFF", 70),
            )
            for s in (-1, 1):  # phares
                halo(9.4 * s, -8.4, 7, 6, "#FFF2A2", 210)
                ovale(9.4 * s, -8.4, 2.0, 2.0, "#FFFFE2")
                remplir(
                    rect(12.4 * s - (0 if s > 0 else 1.8), -20.6, 1.8, 4.0), "#1E1642"
                )
            remplir(rect(-5.4, -9.4, 10.8, 1.6), "#1E1642")
            remplir(rect(-13.0, -4.6, 26, 2.4), "#5E5A8E")
            remplir(rect(-3.0, -4.3, 6.0, 1.8), "#FFFFFF")

    # 1.4 -- Zèbre danseur et dame à la pollera --------------------------------

    def bandes(points, largeurs, n, c="#1E1830", debut=0.06, fin=0.96):
        """Manche ou jambe blanche, cerclée de noir."""
        axe = lisser(points, 14)
        m = ruban(axe, largeurs)
        m.addEllipse(QPointF(*points[0]), largeurs[0], largeurs[0])
        m.setFillRule(Qt.FillRule.WindingFill)
        xs = [x for x, _ in points]
        remplir(
            m, degrade(min(xs) - 3, 0, max(xs) + 3, 0, "#FFFFFF", "#F2F0FF", "#B8B0DE")
        )
        k_max = len(axe) - 1
        with decoupe(m):
            for k in range(n):
                t = debut + (fin - debut) * k / n
                i = int(t * k_max)
                j = max(i + 1, int((t + 0.44 * (fin - debut) / n) * k_max))
                u = min(0.999, t) * (len(largeurs) - 1)
                l = largeurs[int(u)] + (largeurs[int(u) + 1] - largeurs[int(u)]) * (
                    u - int(u)
                )
                remplir(ruban(axe[i : j + 1], (1.3 * l, 1.5 * l)), c)

    def zebre(x, y, e, angle=0):
        nuit = "#1E1830"
        with repere(x, y, e):
            halo(0, 0.4, 13, 1.6, "#140E32", 230)
        with repere(x, y, e, angle):
            # Queue
            remplir(
                ruban(
                    lisser([(4.4, -16.0), (9.0, -13.6), (10.4, -8.8)], 8),
                    (0.9, 0.8, 0.6),
                ),
                "#F2F0FF",
            )
            remplir(
                trace((9.6, -9.4), (8.4, -5.6, 11.0, -3.0), (13.0, -5.6, 11.4, -9.4)),
                nuit,
            )
            # Jambe d'appui, jambe levée
            bandes([(2.2, -15.6), (3.0, -8.0), (2.2, -1.6)], (3.5, 2.8, 2.2), 6)
            remplir(
                trace((0.0, 0.4), (-0.2, -2.6), (4.4, -2.6), (7.2, -1.8, 7.4, 0.4)),
                nuit,
            )
            bandes(
                [(-2.4, -15.8), (-7.0, -16.4), (-11.0, -16.0)],
                (3.6, 3.4, 3.0),
                3,
                nuit,
                0.16,
                0.94,
            )
            bandes(
                [(-11.8, -15.6), (-11.6, -11.4), (-10.4, -6.4)],
                (3.5, 2.8, 2.1),
                5,
                nuit,
                0.02,
                1.0,
            )
            with repere(-10.2, -5.6, 1, 14):
                remplir(
                    trace(
                        (-2.2, -1.0),
                        (2.2, -1.0),
                        (2.0, 1.2),
                        (-0.6, 3.2, -4.6, 3.0),
                        (-4.6, 1.4, -2.2, 1.0),
                    ),
                    nuit,
                )
            # Bras : l'un en l'air, l'autre tendu vers la dame
            bandes([(-4.6, -27.4), (-11.4, -28.6), (-14.6, -37.6)], (2.7, 2.3, 1.8), 6)
            ovale(-14.9, -39.2, 2.5, 2.6, nuit)
            for a in (-140, -105, -70):
                t = math.radians(a)
                ligne(
                    -14.9,
                    -39.4,
                    -14.9 + 3.6 * math.cos(t),
                    -39.4 + 3.6 * math.sin(t),
                    nuit,
                    1.5,
                )
            # Corps
            corps = trace(
                (-5.4, -14.6),
                (-6.8, -22, -5.4, -28.6),
                (0, -31.4, 5.4, -28.6),
                (6.8, -22, 5.6, -14.6),
                (0, -12.0, -5.4, -14.6),
            )
            remplir(corps, degrade(-6, 0, 6, 0, "#FFFFFF", "#F2F0FF", "#B8B0DE"))
            with decoupe(corps):
                for k in range(6):
                    yy = -28.2 + 2.8 * k
                    for s in (-1, 1):
                        remplir(
                            trace(
                                (7.4 * s, yy - 0.4),
                                (4.0 * s, yy + 0.4, 1.0 * s, yy + 1.9),
                                (4.0 * s, yy + 2.0, 7.4 * s, yy + 1.3),
                            ),
                            nuit,
                        )
            bandes([(4.6, -27.0), (9.6, -22.4), (14.8, -22.2)], (2.7, 2.2, 1.7), 6)
            # Foulard rouge
            remplir(
                trace(
                    (-5.0, -28.6),
                    (0, -26.0, 5.0, -28.6),
                    (4.4, -30.8),
                    (0, -29.0, -4.4, -30.8),
                ),
                "#E2283E",
            )
            remplir(
                trace(
                    (-1.0, -27.6),
                    (1.4, -27.6),
                    (3.0, -22.6),
                    (0.6, -23.4),
                    (-1.8, -22.0),
                ),
                "#C21E3E",
            )
            # Grosse tête de peluche
            with repere(0, -36.6, 1, -5):
                for s in (-1, 1):
                    with repere(5.0 * s, -6.6, 1, 20 * s):
                        remplir(
                            trace(
                                (-2.0, 1.4),
                                (-2.6, -4.0, 0, -7.0),
                                (2.6, -4.0, 2.0, 1.4),
                            ),
                            "#FFFFFF" if s < 0 else "#D2CAEE",
                        )
                        remplir(
                            trace(
                                (-1.1, 0.6),
                                (-1.4, -3.2, 0, -5.2),
                                (1.4, -3.2, 1.1, 0.6),
                            ),
                            "#FF9EB8",
                        )
                        remplir(
                            trace(
                                (-1.7, -4.2),
                                (0, -7.2),
                                (1.7, -4.2),
                                (0, -5.4, -1.7, -4.2),
                            ),
                            nuit,
                        )
                tete = trace(
                    (0, -8.8),
                    (6.6, -8.8, 7.2, -3.4),
                    (7.4, 0.4, 5.8, 3.0),
                    (6.8, 8.6, 0, 8.8),
                    (-6.8, 8.6, -5.8, 3.0),
                    (-7.4, 0.4, -7.2, -3.4),
                    (-6.6, -8.8, 0, -8.8),
                )
                remplir(tete, degrade(-7, 0, 7, 0, "#FFFFFF", "#F8F6FF", "#C2BAE6"))
                with decoupe(tete):
                    for s in (-1, 1):
                        for yy, l in (
                            (-6.6, 4.0),
                            (-3.8, 3.2),
                            (-0.8, 2.6),
                            (1.8, 2.0),
                        ):
                            remplir(
                                trace(
                                    (8.0 * s, yy - 1.1),
                                    ((8.0 - l) * s, yy + 0.3),
                                    (8.0 * s, yy + 0.9),
                                ),
                                nuit,
                            )
                        remplir(
                            trace((0.7 * s, -9.4), (2.6 * s, -9.4), (0.9 * s, -3.2)),
                            nuit,
                        )
                    museau = trace(
                        (-5.6, 3.8),
                        (0, 1.2, 5.6, 3.8),
                        (7.4, 9.4, 0, 9.4),
                        (-7.4, 9.4, -5.6, 3.8),
                    )
                    remplir(museau, "#4E4668")
                for k in range(6):  # crinière
                    remplir(
                        trace(
                            (-2.6 + 0.9 * k, -8.0),
                            (-2.4 + 0.9 * k, -12.2 + 0.5 * abs(k - 2.5)),
                            (-1.2 + 0.9 * k, -8.0),
                        ),
                        nuit if k % 2 else "#FFFFFF",
                    )
                for s in (-1, 1):
                    ovale(3.0 * s, -1.6, 1.9, 2.2, "#FFFFFF")
                    ovale(3.0 * s, -1.4, 1.35, 1.65, nuit)
                    ovale(3.0 * s - 0.45, -2.1, 0.5, 0.55, "#FFFFFF")
                    courbe(1.4 * s, -4.4, 3.2 * s, -5.6, 5.0 * s, -4.0, nuit, 0.44)
                    ovale(1.7 * s, 4.4, 0.62, 0.8, nuit)
                    ovale(5.0 * s, 1.6, 1.1, 0.7, rgba("#FF6E8E", 130))
                remplir(
                    trace(
                        (-3.0, 5.9),
                        (0, 7.1, 3.0, 5.9),
                        (1.8, 8.6, 0, 8.6),
                        (-1.8, 8.6, -3.0, 5.9),
                    ),
                    "#FFFFFF",
                )

    def dame(x, y, e):
        """Cholita paceña : chapeau melon, tresses, pollera, aguayo au dos."""
        peau, ombre, clair = "#C2825A", "#8E5442", "#E2A67A"
        with repere(x, y, e):
            halo(0, 0.4, 12, 1.5, "#140E32", 230)
            for px in (-3.0, 3.0):
                remplir(ruban([(px, -6), (px, -1)], (1.5, 1.1)), peau)
                remplir(
                    trace(
                        (px - 2.2, 0.4),
                        (px - 2.4, -1.6, px, -1.6),
                        (px + 1.7, -1.6, px + 1.7, 0.4),
                    ),
                    "#241430",
                )
            # Aguayo et bébé dans le dos
            ballot = trace(
                (4.0, -30.4), (12.0, -31.6, 12.6, -23.0), (12.2, -15.4, 4.4, -16.4)
            )
            ovale(9.0, -31.0, 2.9, 2.8, clair)
            remplir(
                trace(
                    (6.0, -31.6),
                    (5.6, -35.4, 9.0, -35.2),
                    (12.4, -35.2, 12.0, -31.0),
                    (9.0, -33.0, 6.0, -31.6),
                ),
                "#2EB27E",
            )
            ovale(9.0, -35.4, 0.9, 0.9, "#FFC92E")
            for d in (-1.0, 1.1):
                courbe(
                    9.0 + d - 0.6,
                    -30.9,
                    9.0 + d,
                    -31.6,
                    9.0 + d + 0.6,
                    -30.9,
                    "#241430",
                    0.36,
                )
            courbe(8.4, -29.6, 9.1, -29.0, 9.8, -29.6, "#8E2E42", 0.36)
            remplir(ballot, "#F2387E")
            with decoupe(ballot):
                for k, c in enumerate(
                    ("#FFC92E", "#1E1830", "#2EB2A2", "#F2722E", "#8E3EC2", "#FFFFFF")
                ):
                    remplir(
                        ruban(
                            [(2.0, -29.4 + 2.5 * k), (14.0, -27.4 + 2.5 * k)],
                            (0.55, 0.55),
                        ),
                        c,
                    )
            # Pollera à étages
            jupe = trace(
                (-4.0, -20.4),
                (-8.6, -14, -10.4, -5.0),
                (-6, -3.0, 0, -3.4),
                (6, -3.0, 10.4, -5.0),
                (8.6, -14, 4.0, -20.4),
            )
            remplir(jupe, degrade(-10, 0, 10, 0, "#5EE2C2", "#1EA28E", "#0E5E6E"))
            with decoupe(jupe):
                for yy, dy in ((-15.6, 1.4), (-11.4, 1.7), (-7.2, 1.9)):
                    courbe(-11, yy, 0, yy + dy, 11, yy, "#0E5E6E", 0.5)
                    courbe(
                        -11, yy + 0.8, 0, yy + 0.8 + dy, 11, yy + 0.8, "#FFE27E", 0.3
                    )
                for k in range(9):
                    courbe(
                        -3.6 + 0.9 * k,
                        -20,
                        -5.6 + 1.4 * k,
                        -12,
                        -9.4 + 2.35 * k,
                        -3.6,
                        rgba("#0E5E6E", 130),
                        0.34,
                    )
            # Châle à franges
            chale = trace(
                (-3.0, -31.6),
                (-8.0, -29.6, -8.0, -21.4),
                (-4.0, -18.4, 0, -18.6),
                (4.0, -18.4, 8.0, -21.4),
                (8.0, -29.6, 3.0, -31.6),
            )
            for k in range(15):
                t = k / 14
                px = -8.0 + 16 * t
                py = -21.4 + 3.0 * math.sin(math.pi * t)
                ligne(px, py - 0.6, px * 1.04, py + 1.8, "#FFB2C2", 0.4)
            remplir(chale, degrade(-8, 0, 8, 0, "#FF8EB2", "#F2487E", "#A8245E"))
            for px, py in (
                (-5.0, -23.6),
                (-1.6, -21.4),
                (2.4, -21.4),
                (5.4, -23.8),
                (-4.6, -27.4),
                (4.8, -27.6),
            ):
                corolle(px, py, 1.1, 5, 10 * px, "#FFE2EE", "#FFC92E", 0.6)
            bras = ruban(
                lisser([(-5.6, -28.0), (-9.6, -24.4), (-14.0, -24.0)], 8),
                (2.2, 1.9, 1.1),
            )
            remplir(bras, degrade(-13, 0, -5, 0, "#FFFFFF", "#F2D6E2"))
            ovale(-14.2, -24.0, 1.5, 1.4, clair)
            ovale(0, -29.0, 1.0, 1.0, "#FFC92E")
            ovale(0, -29.0, 0.5, 0.5, "#E2283E")
            # Tête, tresses, chapeau melon
            remplir(rect(-1.4, -33.0, 2.8, 2.6), ombre)
            for s in (-1, 1):
                for k in range(6):
                    ovale(
                        3.6 * s + 0.24 * s * k, -33.6 + 1.7 * k, 1.05, 1.15, "#241430"
                    )
                ovale(4.9 * s, -23.4, 0.9, 0.7, "#FFC92E")
            remplir(
                trace(
                    (-3.7, -36.4),
                    (-3.9, -40.4, 0, -40.4),
                    (3.9, -40.4, 3.7, -36.4),
                    (3.4, -32.4, 0, -31.4),
                    (-3.4, -32.4, -3.7, -36.4),
                ),
                degrade(-4, 0, 4, 0, clair, peau, ombre),
            )
            for s in (-1, 1):
                courbe(0.8 * s, -36.2, 1.7 * s, -37.1, 2.6 * s, -36.2, "#241430", 0.42)
                ovale(2.4 * s, -34.8, 0.9, 0.6, rgba("#F2484E", 130))
                ovale(3.8 * s, -34.4, 0.4, 0.7, "#FFC92E")
            remplir(
                trace((-1.6, -34.2), (0, -33.7, 1.6, -34.2), (0, -32.2, -1.6, -34.2)),
                "#FFFFFF",
            )
            remplir(
                trace(
                    (-3.8, -37.6),
                    (-3.6, -41, 0, -40.6),
                    (3.6, -41, 3.8, -37.6),
                    (0, -39.8, -3.8, -37.6),
                ),
                "#241430",
            )
            with repere(0.6, -40.4, 1, 7):
                remplir(
                    trace((-3.6, 0), (-3.8, -5.0, 0, -5.0), (3.8, -5.0, 3.6, 0)),
                    degrade(-4, 0, 4, 0, "#9E6A4E", "#6E3E3A", "#42222E"),
                )
                ovale(0, 0, 5.8, 1.1, "#6E3E3A")
                remplir(
                    trace(
                        (-3.6, -1.6),
                        (0, -0.7, 3.6, -1.6),
                        (3.6, -0.4),
                        (0, 0.5, -3.6, -0.4),
                    ),
                    "#241430",
                )

    def notes():
        for x, y, e, c in (
            (7.0, 57.0, 1.0, "#FFD23E"),
            (46.0, 48.0, 0.9, "#FF8EB2"),
            (50.4, 43.6, 0.7, "#5EE2D2"),
        ):
            with repere(x, y, e, 10):
                for d in (0, 3.0):
                    ovale(d, 0, 0.95, 0.72, c)
                    ligne(d + 0.8, 0, d + 0.8, -4.4, c, 0.36)
                remplir(
                    trace((0.62, -4.6), (3.98, -5.2), (3.98, -4.0), (0.62, -3.4)), c
                )

    def frise():
        """Bandes et losanges d'aguayo."""
        remplir(rect(-1, 93.2, 102, 8), "#E21E6E")
        for y, h, c in (
            (93.2, 0.6, "#FFC92E"),
            (93.8, 0.5, "#1E1830"),
            (98.9, 0.5, "#1E1830"),
            (99.4, 0.8, "#2EB2A2"),
        ):
            remplir(rect(-1, y, 102, h), c)
        for k in range(15):
            x, y = 1.0 + 7.0 * k, 96.6
            c = ("#FFC92E", "#2EB2A2", "#F27E2E", "#8E3EC2")[k % 4]
            for q, t in (
                (2.0, "#1E1830"),
                (1.6, c),
                (0.9, "#FFFFFF"),
                (0.45, "#E21E6E"),
            ):
                remplir(
                    trace((x - 1.3 * q, y), (x, y - q), (x + 1.3 * q, y), (x, y + q)), t
                )
            for s in (-1, 1):
                remplir(
                    trace(
                        (x + 3.5 - 0.7, y + 1.5 * s),
                        (x + 3.5 + 0.7, y + 1.5 * s),
                        (x + 3.5, y + 0.3 * s),
                    ),
                    "#FFC92E",
                )

    def drapeau():
        """Rouge, jaune, vert et armoiries."""
        h = 13.0
        l = 22 * h / 15
        with cadre_drapeau(l, h):
            for k, c in enumerate(("#D32011", "#F0E53C", "#00702D")):
                remplir(rect(0, k * h / 3, l, h / 3 + 0.02), c)
            x, y = l / 2, h / 2
            for s in (-1, 1):  # drapeaux et fusils des armoiries
                for a, c in ((24, "#D32011"), (44, "#C2281E"), (64, "#D32011")):
                    with repere(x, y + 1.1, 1, a * s):
                        ligne(0, 0, 0, -3.0, "#7E4E1E", 0.14)
                        remplir(
                            trace(
                                (0, -2.8), (0.95 * s, -2.4), (0.8 * s, -0.8), (0, -0.4)
                            ),
                            c,
                        )
            ovale(x, y, 1.15, 1.45, "#2E8EDA")
            ovale(x, y, 0.82, 1.1, "#F6E27E")
            remplir(
                trace(
                    (x - 0.75, y + 0.45),
                    (x, y - 0.6),
                    (x + 0.75, y + 0.45),
                    (x, y + 1.05, x - 0.75, y + 0.45),
                ),
                "#5E9E3E",
            )
            remplir(
                trace(
                    (x - 0.9, y - 1.6),
                    (x, y - 1.25),
                    (x + 0.9, y - 1.6),
                    (x + 0.3, y - 1.05),
                    (x - 0.3, y - 1.05),
                ),
                "#2E1E1E",
            )

    # 1.5 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        illimani()
        colline(
            [
                (-2, 38),
                (12, 43),
                (28, 47),
                (44, 46),
                (58, 45),
                (72, 41),
                (86, 36),
                (102, 31),
            ],
            "#7E3E7E",
            "#5E3272",
            11,
            38,
            2.3,
        )
        telepherique()
        colline(
            [(-2, 48), (10, 52), (26, 56), (48, 57), (66, 55.4), (84, 52), (102, 46)],
            "#6E3470",
            "#4E2E6A",
            12,
            28,
            3.2,
        )
        chaussee()
        minibus(82.6, 76.6, 1.0)
        zebre(28.0, 90.8, 0.98, 3)
        dame(56.4, 91.0, 0.9)
        ovale(43.0, 69.2, 1.9, 1.7, "#1E1830")
        notes()
        assombrir_bords("#140A3E", 100)
        frise()
        drapeau()
    finally:
        painter.restore()
