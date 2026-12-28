################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.050 – Chili                                                              #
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


def draw_chile_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    Rapa Nui, à l'aube : comme le raconte la tradition, un moaï rejoint son autel en marchant, balancé
    par deux équipes au bout de leurs cordes, tandis qu'une fillette imite son pas. Au loin, les autres
    moaïs, les Torres del Paine et les lasers des télescopes de l'Atacama. Frise mapuche et copihue.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (9.0, 40.0)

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

    def etoile(x, y, r, creux=0.382, n=5, angle=-90.0):
        pts = []
        for i in range(2 * n):
            a, k = math.radians(angle + i * 180 / n), r if i % 2 == 0 else r * creux
            pts.append((x + k * math.cos(a), y + k * math.sin(a)))
        return trace(*pts)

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

    # 1.2 -- Nuit finissante sur l'Atacama et la Patagonie ---------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 56),
            degrade(0, 0, 0, 50, "#141446", "#2E2E7E", "#7E4E9E", "#E2788E", "#FFC27E"),
        )
        alea = random.Random(888)
        # Voie lactée
        axe = lisser([(103, -6), (80, 5), (58, 13), (36, 27), (26, 40)], 14)
        for k, (x, y) in enumerate(axe[::3]):
            r = 11.0 - 0.3 * k
            halo(x, y, 1.3 * r, r, "#A28EE2", 60)
            halo(
                x + alea.uniform(-2, 2),
                y + alea.uniform(-1.6, 1.6),
                0.6 * r,
                0.44 * r,
                "#FFE2EE",
                92,
            )
        for _ in range(nombre(420)):
            x, y = alea.choice(axe)
            x, y = x + alea.gauss(0, 3.6), y + alea.gauss(0, 3.2)
            r = alea.uniform(0.06, 0.2)
            ovale(
                x,
                y,
                r,
                r,
                rgba(
                    alea.choice(("#FFFFFF", "#FFE2C2", "#CFE2FF")),
                    235 - 4.4 * max(0, y),
                ),
            )
        for k, (x, y) in enumerate(axe[4:-8:2]):  # nuages sombres de la galaxie
            halo(
                x + 1.0 * math.sin(k),
                y + 1.2 + 0.9 * math.cos(1.7 * k),
                3.4,
                1.1,
                "#2E1E5E",
                105,
            )
        etoiles(260, 40, alea)
        for x, y, r in (
            (34.4, 6.4, 0.62),
            (34.0, 14.0, 0.66),
            (30.6, 9.4, 0.6),
            (37.6, 10.6, 0.54),
            (36.0, 12.0, 0.34),
        ):  # Croix du Sud
            halo(x, y, 2.4 * r, 2.4 * r, "#CFE2FF", 200)
            remplir(etoile(x, y, 1.9 * r, 0.24, 4), "#FFFFFF")
        x, y = SOLEIL
        halo(x, y, 40, 24, "#FFD27E", 215)
        halo(x, y, 16, 11, "#FFF6CE", 240)

    def atacama():
        """Désert et coupoles du Very Large Telescope."""
        alea = random.Random(1999)
        montagne(
            [
                (-6, 41),
                (2, 38.6),
                (8, 40.6),
                (18, 36.8),
                (26, 39.6),
                (33, 36.2),
                (42, 40.6),
                (52, 38.8),
                (62, 43),
            ],
            47,
            "#E27E5E",
            "#7E3E6E",
            alea,
            None,
            0,
            0.7,
        )
        for x, y, e, a in ((30.4, 37.6, 1.0, 21), (37.4, 39.4, 0.84, 16)):
            remplir(
                trace(
                    (x + 0.6 * e, y - 5.2 * e),
                    (x + 56 * math.sin(math.radians(a)) - 0.2, y - 56),
                    (x + 56 * math.sin(math.radians(a)) + 0.3, y - 56),
                    (x + 1.0 * e, y - 5.2 * e),
                ),
                degrade(0, y - 5, 0, y - 48, "#FFC24E", rgba("#FFC24E", 30)),
            )
            remplir(
                rect(x - 2.6 * e, y - 1.8 * e, 5.2 * e, 2.6 * e),
                degrade(x - 2.6 * e, 0, x + 2.6 * e, 0, "#FFE6C2", "#B28EA8"),
            )
            remplir(
                trace(
                    (x - 2.4 * e, y - 1.8 * e),
                    (x - 2.4 * e, y - 5.0 * e),
                    (x - 1.6 * e, y - 6.0 * e),
                    (x + 1.8 * e, y - 6.0 * e),
                    (x + 2.4 * e, y - 5.0 * e),
                    (x + 2.4 * e, y - 1.8 * e),
                ),
                degrade(
                    x - 2.4 * e, 0, x + 2.4 * e, 0, "#FFF2D8", "#C2A2B6", "#8E6E9E"
                ),
            )
            remplir(rect(x - 0.5 * e, y - 6.0 * e, 1.9 * e, 3.4 * e), "#3A2A5E")
            halo(x + 0.6 * e, y - 5.0 * e, 1.6 * e, 1.6 * e, "#FFD27E", 230)

    def tour(x, l, haut, base, alea):
        """Monolithe de granite des Torres del Paine."""
        h = base - haut
        contour = trace(
            (x - 1.36 * l, base),
            (x - 1.0 * l, haut + 0.5 * h),
            (x - 0.78 * l, haut + 0.26 * h),
            (x - 0.62 * l, haut + 0.1 * h),
            (x - 0.34 * l, haut + 0.06 * h),
            (x - 0.12 * l, haut),
            (x + 0.12 * l, haut + 0.07 * h),
            (x + 0.4 * l, haut + 0.11 * h),
            (x + 0.56 * l, haut + 0.24 * h),
            (x + 0.84 * l, haut + 0.4 * h),
            (x + 0.98 * l, haut + 0.66 * h),
            (x + 1.4 * l, base),
        )
        remplir(
            contour,
            degrade(x - l, 0, x + l, 0, "#FFC292", "#EE8A7E", "#9A5E92", "#4E3E7E"),
        )
        with decoupe(contour):
            for _ in range(nombre(7 + 6 * l)):
                u, y = alea.uniform(-1, 0.95), alea.uniform(haut, base - 0.2 * h)
                w, q = alea.uniform(0.06, 0.16) * l, alea.uniform(0.2, 0.6) * h
                c = (
                    alea.choice(("#FFDCAE", "#C25E7A", "#FFAE86"))
                    if u < 0
                    else alea.choice(("#3E3272", "#B26E9E"))
                )
                remplir(
                    trace(
                        (x + u * l, y),
                        (x + u * l + w, y - 0.02 * h),
                        (x + u * l + 1.1 * w, y + 0.8 * q),
                        (x + u * l + 0.3 * w, y + q),
                    ),
                    rgba(c, 130),
                )

    def torres():
        alea = random.Random(1520)
        montagne(
            [
                (56, 44),
                (62, 34),
                (66, 37),
                (72, 27),
                (78, 34),
                (92, 24),
                (98, 27),
                (104, 22),
                (110, 40),
            ],
            47,
            "#C2628A",
            "#4E3A7E",
            alea,
            None,
            0,
            0.9,
        )
        for x, l, haut in ((69.2, 4.0, 23.4), (78.4, 5.0, 15.0), (89.4, 5.4, 17.2)):
            tour(x, l, haut, 46, alea)
        montagne(
            [
                (54, 46),
                (60, 40.4),
                (65, 42.4),
                (71, 37.0),
                (77, 40.0),
                (83, 35.8),
                (90, 39.4),
                (97, 34.4),
                (104, 42),
            ],
            47,
            "#D27E8E",
            "#5E468A",
            alea,
            ("#FFE6DE", "#A294D2"),
            43.6,
            0.9,
        )

    def ocean():
        alea = random.Random(1722)
        remplir(
            rect(-1, 46.0, 102, 14),
            degrade(0, 46, 0, 58, "#FFB27E", "#B2769E", "#3E5E9E"),
        )
        vagues(46.4, 58, ("#FFE2B2", "#5E5EA8", "#E2A2B2"), alea, 170)
        reflets(9, 46.4, 57, ("#FFF6D2", "#FFD28E"), alea, 70, 1.6)
        halo(82, 47.6, 24, 2.2, "#4EC2C2", 190)
        volee([(50, 30.0, 0.7), (53.4, 28.6, 0.55), (57.4, 31.0, 0.5)], "#2E1E4E")

    # 1.3 -- Rapa Nui ----------------------------------------------------------

    def petit_moai(x, y, e, coiffe=False):
        """Moaï sur son autel, à contre-jour."""
        remplir(
            trace(
                (x - 1.6 * e, y),
                (x - 1.75 * e, y - 3.4 * e),
                (x - 1.0 * e, y - 4.2 * e),
                (x - 1.0 * e, y - 5.0 * e),
                (x - 1.15 * e, y - 7.6 * e),
                (x - 0.8 * e, y - 8.4 * e),
                (x + 0.8 * e, y - 8.4 * e),
                (x + 1.15 * e, y - 7.6 * e),
                (x + 1.0 * e, y - 5.0 * e),
                (x + 1.0 * e, y - 4.2 * e),
                (x + 1.75 * e, y - 3.4 * e),
                (x + 1.6 * e, y),
            ),
            degrade(x - 1.7 * e, 0, x + 1.7 * e, 0, "#D28E6E", "#7E4E6E", "#3E2A56"),
        )
        remplir(
            trace(
                (x - 1.0 * e, y - 7.4 * e),
                (x + 1.0 * e, y - 7.4 * e),
                (x + 0.4 * e, y - 6.6 * e),
                (x + 0.4 * e, y - 5.4 * e),
                (x - 0.3 * e, y - 5.4 * e),
                (x - 0.3 * e, y - 6.6 * e),
            ),
            rgba("#2E1E46", 130),
        )
        if coiffe:
            remplir(
                trace(
                    (x - 1.2 * e, y - 8.2 * e),
                    (x - 1.3 * e, y - 9.8 * e, x, y - 10.0 * e),
                    (x + 1.3 * e, y - 9.8 * e, x + 1.2 * e, y - 8.2 * e),
                ),
                degrade(x - 1.2 * e, 0, x + 1.2 * e, 0, "#E2623E", "#7E2A3E"),
            )

    def ile():
        """Autel, collines herbeuses et piste."""
        alea = random.Random(1250)
        remplir(
            trace((-2, 58), (-2, 52.6), (12, 51.4, 28, 51.8), (38, 52.6, 44, 58)),
            "#4E4A56",
        )
        moellons(
            trace((-2, 55.6), (-2, 52.2), (34, 52.2), (37, 55.6)),
            (-2, 52, 38, 56),
            1.8,
            1.1,
            ("#8E6E72", "#B28E7E", "#6E5668"),
            "#3E2E4A",
            15,
        )
        for k, x in enumerate((1.6, 6.2, 10.8, 15.4, 20.0, 24.4, 28.6, 32.4)):
            petit_moai(
                x, 52.6, (1.14, 1.22, 1.08, 1.26, 1.12, 1.2, 1.04, 0.94)[k], k in (3, 5)
            )
        contour = trace(
            (-1, 101),
            (-1, 56.0),
            (22, 53.6, 46, 56.4),
            (70, 53.0, 101, 55.0),
            (101, 101),
        )
        remplir(
            contour, degrade(0, 54, 0, 93, "#E2BE6E", "#8EA24E", "#4E7E4E", "#2E4E4E")
        )
        with decoupe(contour):
            halo(8, 58, 34, 8, "#FFE29E", 170)
            remplir(
                trace(
                    (82, 53),
                    (70, 60, 62, 66),
                    (50, 76, 36, 93),
                    (70, 93),
                    (72, 76, 78, 66),
                    (84, 60, 90, 53),
                ),
                degrade(0, 54, 0, 93, "#D2906E", "#A8624E", "#7E4648"),
            )
            herbes(
                430,
                (-1, 56, 101, 93),
                2.0,
                ("#C2BE5E", "#6E9A4E", "#3E6E4A", "#F2DC8E"),
                alea,
                0.3,
            )
        for x, y, e, s in (
            (69.4, 85.0, 1.0, 1),
            (62.6, 80.4, 0.84, -1),
            (70.2, 76.8, 0.7, 1),
            (65.6, 73.6, 0.6, -1),
            (72.0, 70.8, 0.5, 1),
            (69.4, 68.2, 0.42, -1),
            (74.4, 66.0, 0.35, 1),
            (72.8, 63.8, 0.28, -1),
            (77.0, 61.6, 0.24, 1),
        ):
            with repere(x, y, e, 5 * s):  # empreintes en D
                remplir(
                    trace(
                        (-4.0, -0.7),
                        (0, -1.1, 4.0, -0.7),
                        (4.6, 1.0, 0, 1.1),
                        (-4.6, 1.0, -4.0, -0.7),
                    ),
                    rgba("#5E2E3E", 175),
                )

    # 1.4 -- Le marcheur de pierre ---------------------------------------------

    def moai(x, y, e, angle):
        clair, moyen, sombre, nuit = "#F2BE92", "#B07E74", "#6E4A66", "#3A2648"
        alea = random.Random(4350)
        halo(x + 3, y + 0.6, 17 * e, 3.0, "#241236", 235)
        with repere(x, y, e, angle):
            jour = degrade(-10, 0, 10, 0, clair, moyen, sombre, nuit)
            corps = trace(
                (-8.8, 0.6),
                (-9.6, -5.0, -10.4, -9.4),
                (-11.4, -15.0, -10.2, -18.4),
                (-8.6, -21.6, -4.8, -22.6),
                (4.8, -22.6),
                (8.6, -21.6, 10.2, -18.4),
                (11.4, -15.0, 10.4, -9.4),
                (9.6, -5.0, 8.8, 0.6),
                (0, 3.0, -8.8, 0.6),
            )
            remplir(corps, jour)
            with decoupe(corps):
                for s in (-1, 1):  # bras plaqués, longues mains sur le ventre
                    trait(
                        trace(
                            (7.2 * s, -19.4),
                            (8.2 * s, -12.0, 6.8 * s, -6.6),
                            (5.0 * s, -3.6, 1.6 * s, -3.2),
                            ferme=False,
                        ),
                        rgba(nuit, 170),
                        0.66,
                    )
                    trait(
                        trace(
                            (6.7 * s, -19.4),
                            (7.6 * s, -12.0, 6.3 * s, -7.0),
                            (4.6 * s, -4.2, 1.6 * s, -3.8),
                            ferme=False,
                        ),
                        rgba("#FFDCB2", 120),
                        0.34,
                    )
                    for k in range(4):
                        courbe(
                            4.6 * s,
                            -5.2 + 0.86 * k,
                            2.8 * s,
                            -4.4 + 0.8 * k,
                            0.9 * s,
                            -4.4 + 0.86 * k,
                            rgba(nuit, 150),
                            0.32,
                        )
                courbe(-4.6, -16.4, -2.6, -14.8, -0.7, -16.2, rgba(nuit, 110), 0.4)
                courbe(4.6, -16.4, 2.6, -14.8, 0.7, -16.2, rgba(nuit, 110), 0.4)
                ovale(0, -7.6, 0.5, 0.6, rgba(nuit, 150))
                halo(1, -22.0, 9, 5.0, nuit, 215)  # ombre du menton
            for s in (-1, 1):  # longues oreilles
                oreille = trace(
                    (6.4 * s, -43.4),
                    (9.4 * s, -43.6, 9.2 * s, -40.4),
                    (8.9 * s, -33.4),
                    (9.0 * s, -28.6, 7.4 * s, -28.8),
                    (5.8 * s, -29.4),
                )
                remplir(oreille, clair if s < 0 else sombre)
                courbe(
                    7.9 * s, -41.6, 8.0 * s, -36, 7.3 * s, -31.0, rgba(nuit, 170), 0.5
                )
            tete = trace(
                (-6.2, -52.2),
                (0, -53.8, 6.2, -52.2),
                (7.4, -49.4, 7.6, -45.0),
                (7.9, -42.6, 7.2, -40.6),
                (6.9, -34.0, 6.6, -29.4),
                (6.2, -23.8, 3.4, -22.2),
                (0, -21.0, -3.4, -22.2),
                (-6.2, -23.8, -6.6, -29.4),
                (-6.9, -34.0, -7.2, -40.6),
                (-7.9, -42.6, -7.6, -45.0),
                (-7.4, -49.4, -6.2, -52.2),
            )
            remplir(
                tete,
                degrade(-7.4, 0, 7.6, 0, "#FFD2A2", "#CE967E", "#8E6272", "#4E3456"),
            )
            with decoupe(tete):
                for s in (-1, 1):  # orbites profondes
                    remplir(
                        trace(
                            (0.8 * s, -42.4),
                            (4.4 * s, -43.2, 7.6 * s, -41.2),
                            (7.4 * s, -37.0, 6.0 * s, -34.4),
                            (2.6 * s, -34.0, 1.4 * s, -36.0),
                        ),
                        degrade(0, -43, 0, -33.6, nuit, rgba(sombre, 40)),
                    )
                remplir(
                    trace(
                        (-8.4, -46.0),
                        (0, -47.4, 8.4, -46.0),
                        (8.4, -43.0),
                        (4.4, -43.8, 1.2, -41.8),
                        (0, -41.2, -1.2, -41.8),
                        (-4.4, -43.8, -8.4, -43.0),
                    ),
                    degrade(-8, 0, 8, 0, "#FFE2B6", "#DCA488", "#A87A82", "#5E4062"),
                )
                courbe(-7.4, -46.6, 0, -48.2, 7.4, -46.6, rgba("#FFF2D2", 90), 0.4)
                for s in (-1, 1):  # joues creuses
                    courbe(
                        5.6 * s,
                        -34.0,
                        4.6 * s,
                        -28.8,
                        5.2 * s,
                        -25.4,
                        rgba(nuit, 60),
                        0.9,
                    )
            # Yeux de corail, l'air de rien
            for s in (-1, 1):
                globe = trace(
                    (1.9 * s, -38.8),
                    (3.8 * s, -41.6, 6.0 * s, -39.4),
                    (4.2 * s, -36.6, 1.9 * s, -38.8),
                )
                trait(globe, nuit, 0.7)
                remplir(globe, "#FFFBF0")
                with decoupe(globe):
                    ovale(3.8 * s - 0.9, -39.0, 1.35, 1.4, "#C2402E")
                    ovale(3.8 * s - 0.9, -39.0, 0.78, 0.82, "#1A0E1E")
                    ovale(3.8 * s - 1.2, -39.5, 0.3, 0.3, "#FFFFFF")
                    remplir(
                        rect(1.0 if s > 0 else -7, -42.4, 6, 2.0), rgba(sombre, 235)
                    )
            # Long nez, lèvres pincées
            remplir(
                trace(
                    (0.6, -42.4),
                    (1.6, -36.0, 2.9, -32.8),
                    (2.6, -31.2, 1.2, -31.4),
                    (0, -30.8),
                ),
                nuit,
            )
            remplir(
                trace(
                    (-1.1, -42.4),
                    (1.0, -42.6),
                    (1.4, -36.0, 2.2, -33.0),
                    (2.0, -31.4, 0.9, -31.9),
                    (0, -31.2, -0.9, -31.9),
                    (-2.6, -31.2, -2.8, -33.0),
                    (-1.8, -36.4, -1.1, -42.4),
                ),
                degrade(-2.8, 0, 2.2, 0, "#FFE6BE", "#E2AE8E", "#9E6E78"),
            )
            for s in (-1, 1):
                courbe(
                    1.0 * s,
                    -32.0,
                    1.7 * s,
                    -32.7,
                    1.8 * s,
                    -31.6,
                    rgba(nuit, 190),
                    0.36,
                )
            remplir(
                trace(
                    (-3.7, -28.0),
                    (-1.6, -29.4, 0, -28.7),
                    (1.6, -29.4, 3.7, -28.0),
                    (0, -26.0, -3.7, -28.0),
                ),
                degrade(-3.7, 0, 3.7, 0, "#F2BA92", "#B27E7A", "#7E566A"),
            )
            courbe(-3.9, -27.8, 0, -28.5, 3.9, -27.8, nuit, 0.5)
            courbe(-3.0, -25.8, 0, -24.6, 3.0, -25.8, rgba(nuit, 110), 0.6)
            # Grain du tuf et lichens
            for _ in range(nombre(150)):
                px, py = alea.uniform(-10, 10), alea.uniform(-52, 1)
                if tete.contains(QPointF(px, py)) or corps.contains(QPointF(px, py)):
                    ovale(
                        px,
                        py,
                        alea.uniform(0.08, 0.32),
                        alea.uniform(0.06, 0.2),
                        rgba(alea.choice(("#FFE6C2", nuit, "#D2C26E")), 95),
                    )
            # Corde nouée autour du front
            for d in (0.0, 1.0, 2.0):
                trait(
                    trace(
                        (-7.7, -49.0 + d), (0, -50.6 + d, 7.7, -49.0 + d), ferme=False
                    ),
                    "#5E3A2A",
                    1.05,
                )
                trait(
                    trace(
                        (-7.7, -49.0 + d), (0, -50.6 + d, 7.7, -49.0 + d), ferme=False
                    ),
                    "#F2D2A2",
                    0.66,
                )
            if detail:
                for k in range(22):
                    px = -7.4 + 0.7 * k
                    py = -49.0 + 0.8 * ((px / 7.7) ** 2 - 1)
                    ligne(px, py - 0.3, px + 0.44, py + 2.3, rgba("#8E5E3E", 200), 0.18)

    def sterne(x, y, e):
        """Manutara, la sterne sacrée, en passagère clandestine."""
        with repere(x, y, e, -8):
            for d in (-0.5, 0.5):
                ligne(d, 0.4, d, -1.6, "#2A1A2E", 0.34)
            remplir(
                trace(
                    (-7.8, -2.6), (-4.4, -4.0), (-7.4, -4.0), (-3.0, -5.4), (-2.0, -2.6)
                ),
                "#241A3A",
            )
            remplir(
                trace(
                    (-4.4, -4.0),
                    (-1.4, -7.0, 2.0, -6.4),
                    (3.4, -4.4, 1.6, -2.2),
                    (-1.4, -0.8, -4.4, -4.0),
                ),
                degrade(0, -6, 0, -1, "#FFFFFF", "#C2B6DE"),
            )
            remplir(
                trace((-6.4, -3.2), (-2.6, -6.8, 1.0, -5.8), (0.8, -3.6, -6.4, -3.2)),
                degrade(0, -7, 0, -3, "#5E4E7E", "#241A3A"),
            )
            ovale(2.6, -6.8, 1.7, 1.55, "#FFFFFF")
            remplir(
                trace(
                    (0.6, -6.0),
                    (0.8, -8.8, 3.0, -8.5),
                    (4.4, -8.0, 4.4, -6.9),
                    (2.6, -7.3, 0.6, -6.0),
                ),
                "#241A3A",
            )
            remplir(trace((4.2, -7.3), (7.4, -6.6), (4.2, -6.2)), "#1A1226")
            ovale(3.3, -7.0, 0.32, 0.34, "#1A1226")
            ovale(3.2, -7.1, 0.12, 0.12, "#FFFFFF")

    def chemin_corde(a, b, creux):
        return trace(a, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 + creux, *b), ferme=False)

    def tireur(x, y, e, sens, peau, pagne, femme=False, fleur="#FFFFFF", effort=0.0):
        """Personne arc-boutée ; (x, y) = main avant, sur la corde."""
        ombre = mix(peau, "#3E1A3E", 0.42)
        lumiere = degrade(
            -9,
            0,
            5,
            0,
            *(
                (mix(peau, "#FFD29E", 0.35), peau, ombre)
                if sens > 0
                else (ombre, peau, mix(peau, "#FFD29E", 0.35))
            )
        )
        with repere(x, y, e, 0, sens):
            halo(0, 13.6, 9.6, 1.2, "#241236", 200)
            # Bras du fond
            remplir(
                ruban(
                    lisser([(-7.6, -3.4), (-3.4, 0.2), (-1.8, 1.9)], 8), (1.2, 1.0, 0.7)
                ),
                ombre,
            )
            for (hx, hy), (gx, gy), (px, py) in (
                ((-6.6, 5.6), (-1.2, 6.4), (-3.6, 12.4)),
                ((-6.0, 5.4), (0.4, 7.6), (1.4, 13.0)),
            ):
                remplir(
                    ruban(lisser([(hx, hy), (gx, gy), (px, py)], 8), (2.1, 1.6, 0.95)),
                    lumiere,
                )
                remplir(
                    trace(
                        (px - 1.0, py - 0.6),
                        (px + 0.8, py - 0.8),
                        (px + 3.0, py + 0.2, px + 2.8, py + 1.0),
                        (px - 1.1, py + 1.0),
                    ),
                    peau,
                )
            torse = trace(
                (-10.6, -3.6),
                (-10.4, 1.4, -8.8, 6.0),
                (-6.4, 7.6, -4.4, 5.6),
                (-4.0, 1.0, -5.8, -4.4),
                (-8.0, -6.4, -10.6, -3.6),
            )
            remplir(torse, lumiere)
            if femme:
                remplir(
                    trace(
                        (-10.7, -2.4),
                        (-8.0, -1.0, -5.0, -2.6),
                        (-4.6, 1.0, -5.0, 1.8),
                        (-7.4, 2.8, -9.9, 1.8),
                    ),
                    degrade(-10, 0, -4, 0, "#FFFBEE", "#E2C6A2"),
                )
            else:
                for k in range(2):  # peintures de fête
                    courbe(
                        -10.2 + 0.3 * k,
                        -0.4 + 1.6 * k,
                        -7.6,
                        0.8 + 1.6 * k,
                        -5.0,
                        -0.6 + 1.6 * k,
                        rgba("#FFF6E2", 220),
                        0.42,
                    )
            jupe = (
                trace(
                    (-9.4, 3.8),
                    (-7.0, 5.2, -4.6, 3.6),
                    (-2.6, 5.0, -1.6, 7.6),
                    (-3.0, 10.0, -5.6, 9.4),
                    (-9.0, 10.0, -9.8, 6.8),
                )
                if femme
                else trace(
                    (-9.4, 4.0),
                    (-7.0, 5.2, -4.4, 3.8),
                    (-3.2, 5.4, -3.0, 7.6),
                    (-6.0, 9.4, -9.2, 7.6),
                )
            )
            remplir(jupe, degrade(0, 3.6, 0, 10, *pagne))
            with decoupe(jupe):
                for k in range(8):
                    ligne(
                        -9.4 + 1.0 * k,
                        3.4,
                        -10.0 + 1.2 * k,
                        10,
                        rgba("#5E2A3A", 110),
                        0.24,
                    )
            courbe(-9.4, 4.0, -7.0, 5.4, -4.5, 3.8, "#C2203E", 0.7)
            # Tête
            remplir(
                trace((-9.4, -4.6), (-6.6, -5.0), (-6.4, -8.0), (-9.4, -8.0)), ombre
            )
            if femme:
                remplir(
                    trace(
                        (-7.2, -12.6),
                        (-12.8, -13.0, -12.4, -7.4),
                        (-12.8, -3.0, -11.4, 0.4),
                        (-9.4, -2.0, -9.2, -6.0),
                    ),
                    degrade(-13, 0, -7, 0, "#4A2E4A", "#1E1226"),
                )
            tete = trace(
                (-10.8, -9.6),
                (-10.6, -12.8, -7.6, -12.6),
                (-5.2, -12.4, -4.9, -10.2),
                (-4.2, -8.9),
                (-4.9, -8.4),
                (-5.0, -6.6, -6.8, -6.0),
                (-10.2, -6.0, -10.8, -9.6),
            )
            remplir(tete, lumiere)
            remplir(
                trace(
                    (-5.6, -11.6),
                    (-8.0, -10.8, -8.8, -8.0),
                    (-10.8, -7.4, -11.0, -9.6),
                    (-11.0, -13.4, -7.6, -13.2),
                    (-5.4, -13.0, -5.0, -11.2),
                ),
                "#241628",
            )
            courbe(-6.4, -9.8, -5.9, -10.3, -5.4, -9.8, "#1A0E1A", 0.36)
            courbe(
                -6.9, -10.9, -6.1, -11.6 - 0.2 * effort, -5.3, -11.2, "#1A0E1A", 0.34
            )
            ovale(-5.7, -7.5, 0.62, 0.4 + 0.3 * effort, "#6E1E2A")
            if femme:  # fleur à l'oreille
                corolle(-8.6, -10.4, 1.5, 5, 20, fleur, "#FFD23E", 0.62)
            else:  # chignon noué d'un ruban d'écorce
                ovale(
                    -9.4,
                    -14.4,
                    2.0,
                    1.8,
                    radial(
                        -8.8 if sens < 0 else -10.0, -15.0, 2.6, "#5E3E56", "#241628"
                    ),
                )
                ligne(-10.9, -12.8, -7.6, -13.6, fleur, 0.9)
            # Bras de devant
            bras = ruban(
                lisser([(-8.0, -2.6), (-3.4, -0.4), (0.2, 0.0)], 8), (1.5, 1.15, 0.8)
            )
            bras.addEllipse(QPointF(-8.0, -2.6), 1.5, 1.5)
            bras.setFillRule(Qt.FillRule.WindingFill)
            remplir(bras, lumiere)
            for k in range(3):
                ovale(
                    0.4 - 0.5 * k,
                    -0.3 + 0.42 * k,
                    0.7,
                    0.52,
                    mix(peau, "#FFD29E", 0.12 * k),
                )

    def equipe(ancre, bout, creux, sens, membres):
        """Une corde, trois tireurs de plus en plus près."""
        corde = chemin_corde(ancre, bout, creux)
        trait(corde, "#4E2E3A", 0.92)
        trait(corde, "#F2D2A2", 0.56)
        if detail:
            for k in range(1, 70):
                p = corde.pointAtPercent(k / 70)
                ligne(
                    p.x() - 0.05 * sens,
                    p.y() - 0.42,
                    p.x() + 0.05 * sens,
                    p.y() + 0.36,
                    "#A8764E",
                    0.16,
                )
        for t, e, peau, pagne, femme, fleur, effort in membres:
            p = corde.pointAtPercent(t)
            tireur(p.x(), p.y(), e, sens, peau, pagne, femme, fleur, effort)

    def fillette(x, y, e, angle):
        """Elle imite le moaï : raide, penchée, l'air pincé."""
        peau, ombre = "#B2744A", "#7E4640"
        halo(x, y + 0.2, 4.4 * e, 0.9 * e, "#241236", 210)
        with repere(x, y, e, angle):
            for s in (-1, 1):
                remplir(
                    ruban([(1.2 * s, -5.4), (1.3 * s, -0.8)], (0.95, 0.7)),
                    degrade(-2, 0, 2, 0, peau, ombre),
                )
                ovale(1.5 * s, -0.4, 1.2, 0.62, peau)
            remplir(
                trace((-2.8, -12.6), (2.8, -12.6), (4.0, -4.6), (0, -3.4, -4.0, -4.6)),
                degrade(-4, 0, 4, 0, "#FF7E5E", "#E23E5E", "#A82A5E"),
            )
            for px, py in (
                (-2.0, -6.6),
                (0.4, -7.6),
                (2.2, -6.2),
                (-0.6, -10.0),
                (1.6, -10.4),
                (-1.9, -9.4),
            ):
                corolle(px, py, 0.72, 5, 20 * px, "#FFF6D2", "#FFD23E", 0.6)
            for s in (-1, 1):  # bras plaqués, mains sur le ventre
                trait(
                    trace(
                        (2.7 * s, -12.0), (4.0 * s, -8.6, 1.1 * s, -7.6), ferme=False
                    ),
                    ombre if s > 0 else peau,
                    1.35,
                )
            remplir(rect(-0.9, -14.0, 1.8, 2.0), ombre)
            remplir(
                trace(
                    (-3.9, -17.6),
                    (-4.6, -21.6, 0, -21.6),
                    (4.6, -21.6, 3.9, -17.6),
                    (5.0, -12.6, 3.0, -11.4),
                    (-3.0, -11.4),
                    (-5.0, -12.6, -3.9, -17.6),
                ),
                "#241628",
            )
            ovale(
                0,
                -16.6,
                3.3,
                3.6,
                degrade(-3, 0, 3, 0, mix(peau, "#FFD29E", 0.35), peau, ombre),
            )
            remplir(
                trace(
                    (-3.4, -17.0),
                    (-3.0, -20.6, 0, -20.4),
                    (3.0, -20.6, 3.4, -17.0),
                    (1.6, -18.6, 0, -18.4),
                    (-1.6, -18.6, -3.4, -17.0),
                ),
                "#241628",
            )
            for s in (-1, 1):
                ovale(1.4 * s, -16.6, 0.58, 0.62, "#FFFFFF")
                ovale(1.4 * s - 0.1, -16.6, 0.4, 0.46, "#1A0E1A")
                ligne(0.6 * s, -17.7, 2.3 * s, -17.8, "#241628", 0.4)
            courbe(-0.9, -14.5, 0, -14.9, 0.9, -14.5, "#8E2A36", 0.44)
            for k in range(5):  # couronne de fleurs
                corolle(
                    -2.8 + 1.4 * k,
                    -19.2 - 0.7 * math.sin(math.pi * k / 4),
                    0.95,
                    5,
                    30 * k,
                    ("#FFFFFF", "#FFD23E", "#FF6E9E")[k % 3],
                    "#FFB62E",
                    0.6,
                )

    def poussiere():
        """Poussière soulevée par la base."""
        alea = random.Random(2012)
        for k in range(9):
            x = 60.4 + 1.1 * k
            halo(
                x,
                88.8 - 0.3 * k + alea.uniform(-0.6, 0.6),
                3.0 - 0.12 * k,
                2.0 - 0.1 * k,
                "#FFD2A2",
                150,
            )

    # 1.5 -- Frise et drapeau --------------------------------------------------

    def frise():
        """Tissage mapuche en gradins et clochettes de copihue."""
        remplir(rect(-1, 92.9, 102, 8), "#8E1430")
        ligne(-1, 92.9, 101, 92.9, "#FFF2D8", 0.5)
        p = 0.72
        for k in range(6):
            x = 20 * k
            for j in range(-4, 5):  # croix étoilée en gradins
                l = (4 - abs(j)) + 0.5 + (1 if abs(j) in (0, 1) else 0)
                remplir(
                    rect(x - l * p, 96.5 + (j - 0.5) * p, 2 * l * p, p + 0.03),
                    "#1E1424",
                )
            for j in range(-2, 3):
                l = 2.5 - abs(j)
                remplir(
                    rect(x - l * p, 96.5 + (j - 0.5) * p, 2 * l * p, p + 0.03),
                    "#FFF2D8",
                )
            remplir(rect(x - 0.5 * p, 96.5 - 0.5 * p, p, p), "#C2203E")
            for s in (-1, 1):
                for j in range(4):  # chevrons
                    remplir(
                        rect(
                            x + s * (5.0 + 0.72 * j) - 0.36, 94.0 + 0.72 * j, 0.74, 0.74
                        ),
                        "#F2B23E",
                    )
                    remplir(
                        rect(
                            x + s * (5.0 + 0.72 * j) - 0.36, 98.3 - 0.72 * j, 0.74, 0.74
                        ),
                        "#F2B23E",
                    )
        for k in range(5):
            x = 10 + 20 * k
            for s in (-1, 1):
                feuille(x, 94.3, 90 - 62 * s, 3.4, 1.0, "#3EA25E", "#C2F29E")
            remplir(
                trace(
                    (x - 0.6, 94.2),
                    (x + 0.6, 94.2),
                    (x + 1.2, 97.2, x + 2.4, 99.0),
                    (x + 1.3, 98.9, x + 0.8, 98.2),
                    (x, 99.8, x - 0.8, 98.2),
                    (x - 1.3, 98.9, x - 2.4, 99.0),
                    (x - 1.2, 97.2, x - 0.6, 94.2),
                ),
                degrade(0, 94, 0, 99.6, "#FFB2C6", "#FF5E8E", "#F2366E"),
            )
            ligne(x, 94.8, x, 98.0, "#FFE2EA", 0.26)

    def drapeau():
        l, h = 18.9, 12.6
        with cadre_drapeau(l, h):
            remplir(rect(0, 0, l, h / 2), "#FFFFFF")
            remplir(rect(0, h / 2, l, h / 2), "#DA291C")
            remplir(rect(0, 0, h / 2, h / 2), "#0032A0")
            remplir(etoile(h / 4, h / 4, h / 8), "#FFFFFF")

    # 1.6 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        torres()
        atacama()
        ocean()
        ile()
        poussiere()
        equipe(
            (38.4, 40.6),
            (9.0, 84.6),
            1.6,
            1,
            (
                (0.34, 0.76, "#A8683E", ("#FFF6E2", "#E2C296"), False, "#FFF2D8", 0.6),
                (0.6, 0.9, "#B2744A", ("#FF8E5E", "#D23E4E"), True, "#FFFFFF", 0.4),
                (0.86, 1.04, "#9E5E3A", ("#FFF6E2", "#E2C296"), False, "#FFD23E", 0.9),
            ),
        )
        equipe(
            (54.8, 38.2),
            (91.0, 84.6),
            6.4,
            -1,
            (
                (0.34, 0.76, "#B2744A", ("#FFD27E", "#E28E3E"), True, "#FF6E9E", 0.0),
                (0.6, 0.9, "#9E5E3A", ("#FFF6E2", "#E2C296"), False, "#FFF2D8", 0.2),
                (0.86, 1.04, "#A8683E", ("#7ED2C2", "#2E8E9E"), True, "#FFFFFF", 0.0),
            ),
        )
        moai(51.6, 88.4, 1.04, -6)
        sterne(46.8, 33.6, 0.86)
        fillette(33.0, 91.4, 0.86, -8)
        assombrir_bords("#1A0E3E", 110)
        frise()
        drapeau()
    finally:
        painter.restore()
