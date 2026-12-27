################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.119 – Kaurik                                                             #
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


def draw_kaurik_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    Crépuscule d'altitude sur la vallée de la Pare Chu, dans l'Himalaya du Spiti :
    les murs de l'ancien village de Kaurik, détruit par le séisme de 1975, veillent
    près d'un chorten et de ses drapeaux de prière. Un gypaète barbu plane devant
    la Voie lactée, un bouquetin se dresse sur son éperon, et un mur de pierres
    mani s'éclaire de lampes à beurre parmi les pavots bleus et l'argousier.
    Aucun drapeau : le territoire est revendiqué par l'Inde et par la Chine.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (63.0, 15.0)  # la lune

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

    def assombrir_bords(couleur, alpha, x=52, y=46):
        bords = QRadialGradient(QPointF(x, y), 78)
        bords.setColorAt(0.6, rgba(couleur, 0))
        bords.setColorAt(1.0, rgba(couleur, alpha))
        painter.fillRect(QRectF(0, 0, 100, 100), QBrush(bords))

    # 1.2 -- Ciel de nuit ------------------------------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 62),
            degrade(
                0,
                0,
                0,
                58,
                "#080E36",
                "#152463",
                "#3E3C8E",
                "#8E5EA0",
                "#E08E94",
                "#FFC49A",
            ),
        )
        alea = random.Random(3690)
        with repere(44, 16, 1, -34):  # Voie lactée
            for k in range(17):
                halo(
                    -56 + 7 * k,
                    alea.uniform(-1.4, 1.4),
                    9,
                    alea.uniform(4.4, 7.0),
                    alea.choice(("#8E9AF2", "#C49AE8", "#6E8EE2")),
                    62,
                )
            for _ in range(nombre(360)):
                px, py = alea.uniform(-62, 62), alea.gauss(0, 3.4)
                r = alea.uniform(0.05, 0.16)
                ovale(
                    px,
                    py,
                    r,
                    r,
                    rgba(
                        alea.choice(("#FFFFFF", "#FFE9CE", "#CFDCFF")),
                        alea.uniform(110, 240),
                    ),
                )
            for k in range(9):
                halo(
                    -40 + 9.4 * k + alea.uniform(-2, 2),
                    alea.uniform(-1.4, 1.4),
                    5.4,
                    1.3,
                    "#1A1E54",
                    90,
                )
        etoiles(210, 46, alea)
        for x, y, r in (
            (12, 9, 0.75),
            (83, 8, 0.85),
            (92, 24, 0.6),
            (38, 27, 0.55),
            (76, 28, 0.5),
        ):  # grandes étoiles
            halo(x, y, 3.2 * r, 3.2 * r, "#CFE0FF", 150)
            for a in (0, 90):
                with repere(x, y, 1, a):
                    remplir(
                        trace(
                            (-2.4 * r, 0), (0, -0.16 * r), (2.4 * r, 0), (0, 0.16 * r)
                        ),
                        "#FFFFFF",
                    )
        halo(*SOLEIL, 22, 22, "#C9D4FF", 150)
        halo(*SOLEIL, 9, 9, "#FFF6E2", 170)
        croissant(*SOLEIL, 4.4, -1.9, -0.9, 3.9, "#FFF6DC")

    # 1.3 -- Himalaya et versants arides ---------------------------------------

    def cimes():
        alea = random.Random(4600)
        montagne(
            [
                (-6, 48),
                (4, 40),
                (12, 44),
                (23, 33),
                (31, 39),
                (38, 36),
                (46, 42),
                (54, 31),
                (62, 37),
                (71, 27),
                (80, 36),
                (88, 32),
                (95, 38),
                (105, 34),
            ],
            66,
            "#A884B4",
            "#5E4A8E",
            alea,
            ("#FFE9E9", "#A39AD8"),
            45,
        )
        halo(50, 56, 60, 9, "#FFC9AE", 130)

    def versant(points, base, tons, graine, ravines):
        """Pente minérale ravinée, avec ses cônes d'éboulis."""
        alea = random.Random(graine)
        axe = lisser(points, 8)
        x1, x2 = points[0][0], points[-1][0]
        forme = trace(*axe, (x2, base), (x1, base))
        haut = min(y for _, y in axe)
        remplir(forme, degrade(0, haut, 0, base, *tons))
        with decoupe(forme):
            for k in range(ravines):
                x, y = axe[int((k + alea.uniform(0.2, 0.8)) / ravines * (len(axe) - 1))]
                h = (base - y) * alea.uniform(0.5, 1.0)
                l = alea.uniform(1.0, 2.6)
                d = alea.uniform(-2.4, 2.4)
                remplir(
                    trace(
                        (x, y - 0.4),
                        (x + 0.3 * l + 0.4 * d, y + h * 0.5, x + l + d, y + h),
                        (x - l * 0.3 + d, y + h * 0.94),
                        (x - 0.4 * l + 0.3 * d, y + h * 0.5, x, y - 0.4),
                    ),
                    rgba("#1E1650", 74),
                )
                courbe(
                    x,
                    y,
                    x - 0.5 * l + 0.3 * d,
                    y + h * 0.5,
                    x - l * 0.4 + d,
                    y + h,
                    rgba("#FFD9C4", 82),
                    0.22,
                )
            strates = QPainterPath()
            for k in range(9):
                y = haut + (base - haut) * (k + alea.random()) / 9
                strates.moveTo(x1, y)
                strates.cubicTo(
                    x1 + (x2 - x1) * 0.3,
                    y + alea.uniform(-2, 2),
                    x1 + (x2 - x1) * 0.7,
                    y + alea.uniform(-2, 2),
                    x2,
                    y + alea.uniform(-1, 1),
                )
            trait(strates, rgba("#FFE2CE", 44), 0.42)
            for _ in range(nombre(90)):
                x, y = alea.choice(axe)
                y += alea.random() * (base - y)
                r = alea.uniform(0.16, 0.5)
                ovale(x, y, r, 0.6 * r, rgba(alea.choice(("#FFD9C4", "#241A54")), 95))
        trait(trace(*axe, ferme=False), rgba("#FFDCC8", 120), 0.26)

    # 1.4 -- Village abandonné -------------------------------------------------

    def ruine(x, base, l, h, graine):
        """Maison éventrée : murs chaulés, encadrements noirs, plus de toit."""
        alea = random.Random(graine)
        crete_ = [(x, base - h * alea.uniform(0.7, 1.0))]
        n = max(4, int(l * 1.5))
        for i in range(1, n):
            crete_.append(
                (x + l * i / n, base - h * alea.choice((1.0, 0.96, 0.84, 0.7, 0.9)))
            )
            crete_.append(
                (x + l * (i + 0.3) / n, crete_[-1][1] + alea.uniform(-0.2, 0.2))
            )
        crete_.append((x + l, base - h * alea.uniform(0.6, 1.0)))
        fond = trace(
            (x + 0.5, base),
            (x + 0.5, base - h * 0.72),
            (x + l - 0.5, base - h * 0.8),
            (x + l - 0.5, base),
        )
        remplir(fond, "#4E3E74")
        mur = trace((x, base), *crete_, (x + l + 0.15, base))
        remplir(mur, degrade(x, 0, x + l, 0, "#C4B4CE", "#F2E2E2", "#FFF0E4"))
        with decoupe(mur):
            for _ in range(nombre(26)):
                px, py = x + alea.random() * l, base - alea.random() * h
                painter.fillRect(
                    QRectF(px, py, alea.uniform(0.3, 0.8), 0.24),
                    rgba(alea.choice(("#8E7090", "#A8866E")), 110),
                )
            remplir(rect(x, base - h * 0.16, l, h * 0.2), rgba("#A87A6E", 130))
            for i in range(max(1, int(l / 2.3))):
                px, py = x + 1.2 + i * 2.2, base - h * 0.55
                remplir(
                    trace(
                        (px - 0.62, py + 0.8),
                        (px - 0.46, py - 0.86),
                        (px + 0.46, py - 0.86),
                        (px + 0.62, py + 0.8),
                    ),
                    "#4E2436",
                )
                remplir(rect(px - 0.3, py - 0.6, 0.6, 1.2), "#1A1440")
                remplir(rect(px - 0.66, py - 1.1, 1.32, 0.26), "#C8523E")
        for k in range(2):  # poutres nues
            px = x + l * alea.uniform(0.2, 0.7)
            ligne(
                px,
                base - h * 0.78,
                px + alea.uniform(0.8, 1.6),
                base - h * 0.78 - alea.uniform(0.5, 1.1),
                "#5E3A46",
                0.24,
            )

    def hameau():
        alea = random.Random(1975)
        for x, b, l, h, g in (
            (3, 53.6, 5.4, 3.6, 1),
            (10, 52.4, 4.6, 4.2, 2),
            (16.4, 52.8, 6.0, 3.6, 3),
            (24.6, 53.6, 4.4, 3.2, 4),
            (6.4, 56.8, 6.4, 4.0, 5),
            (14.6, 56.4, 5.4, 4.8, 6),
            (21.8, 57.0, 7.0, 3.8, 7),
            (30.8, 57.4, 4.6, 3.0, 8),
        ):
            ruine(x, b, l, h, g)
        for _ in range(nombre(70)):  # gravats
            x = alea.uniform(1, 38)
            y = 57.4 + alea.uniform(-0.3, 1.9)
            r = alea.uniform(0.2, 0.62)
            remplir(
                trace(
                    (x - r, y),
                    (x - 0.4 * r, y - 0.8 * r),
                    (x + 0.6 * r, y - 0.7 * r),
                    (x + r, y),
                ),
                alea.choice(("#D9C2CE", "#8E7298", "#B498A8")),
            )

    def chorten(x, base, e):
        with repere(x, base, e):
            ovale(1, 0.1, 7, 0.8, rgba("#120E3A", 130))
            c = degrade(-5, 0, 5, 0, "#B4A8D2", "#FFFFFF", "#FFE9DC")
            for l, y, h in (
                (5.0, -1.5, 1.5),
                (4.2, -2.7, 1.2),
                (3.6, -6.0, 3.3),
                (4.2, -6.7, 0.7),
            ):
                remplir(rect(-l, y, 2 * l, h), c)
            for k in range(3):
                remplir(
                    rect(-2.8 + 2.0 * k, -5.4, 1.5, 2.1),
                    ("#C8523E", "#E9A43E", "#3E7EB4")[k],
                )
            remplir(
                trace((-2.9, -6.7), (-4.0, -10.6, 0, -10.9), (4.0, -10.6, 2.9, -6.7)), c
            )
            remplir(
                trace((-0.8, -7.4), (-0.8, -8.6), (0, -9.7, 0.8, -8.6), (0.8, -7.4)),
                "#8E2E3E",
            )
            remplir(rect(-1.3, -11.8, 2.6, 1.1), "#FFE2B4")
            remplir(
                trace((-1.1, -11.8), (-0.28, -16.6), (0.28, -16.6), (1.1, -11.8)),
                degrade(-1, 0, 1, 0, "#C8802E", "#FFD87E"),
            )
            for k in range(7):
                ligne(
                    -1.0 + 0.11 * k,
                    -12.2 - 0.62 * k,
                    1.0 - 0.11 * k,
                    -12.2 - 0.62 * k,
                    "#A85E2A",
                    0.15,
                )
            ovale(0, -16.9, 1.1, 0.3, "#FFD87E")
            croissant(0, -17.9, 0.6, 0, -0.5, 0.56, "#FFF3CE")
            ovale(0, -18.1, 0.3, 0.3, "#FFC93E")

    def lungta(x1, y1, cx, cy, x2, y2, n, e):
        """Guirlande de drapeaux de prière."""
        corde = trace((x1, y1), (cx, cy, x2, y2), ferme=False)
        trait(corde, "#FFF1DC", 0.13)
        for i in range(n):
            p = corde.pointAtPercent((i + 0.5) / n)
            d = 0.35 * math.sin(i * 1.7)
            remplir(
                trace(
                    (p.x() - 0.72 * e, p.y()),
                    (p.x() + 0.72 * e, p.y()),
                    (
                        p.x() + (0.8 + d) * e,
                        p.y() + 0.9 * e,
                        p.x() + (0.66 + d) * e,
                        p.y() + 1.7 * e,
                    ),
                    (p.x() + (-0.72 + d) * e, p.y() + 1.8 * e),
                ),
                ("#3E8EE2", "#FFFFFF", "#E23E3E", "#3EB46E", "#FFC93E")[i % 5],
            )

    # 1.5 -- Rivière Pare Chu --------------------------------------------------

    def riviere():
        alea = random.Random(20)
        lit = trace(
            (40, 60.6),
            (52, 58.8, 62, 60.4),
            (72, 64, 103, 66),
            (103, 96),
            (-2, 96),
            (-2, 66),
            (24, 65, 40, 60.6),
        )
        remplir(lit, degrade(0, 59, 0, 95, "#C89EB4", "#8E729E", "#4E4080"))
        with decoupe(lit):
            for _ in range(nombre(230)):  # galets
                p = alea.random()
                x, y, r = (
                    alea.uniform(0, 100),
                    61 + 32 * p,
                    0.16 + 0.55 * p * alea.random(),
                )
                ovale(
                    x,
                    y,
                    r,
                    0.55 * r,
                    rgba(alea.choice(("#FFE2DC", "#2E2464", "#A88EC0")), 120),
                )
            eau = degrade(0, 59, 0, 92, "#FFD2B4", "#9EC4EA", "#3E8EC4", "#1E4E8E")
            bras = (
                trace(
                    (49, 59.4),
                    (57, 63, 47, 66.6),
                    (33, 71, 40, 78),
                    (46, 85, 30, 96),
                    (62, 96),
                    (68, 84, 58, 78),
                    (49, 72, 60, 66.4),
                    (64, 62.4, 55, 59.4),
                ),
                trace(
                    (56, 64.6),
                    (72, 66, 70, 71),
                    (67, 77, 80, 84),
                    (86, 90, 84, 96),
                    (94, 96),
                    (93, 86, 80, 78.4),
                    (74, 74, 78, 70),
                    (79, 65.4, 60, 63.4),
                ),
                trace(
                    (49, 66.6),
                    (32, 69.6, 21, 74),
                    (10, 78, -2, 78),
                    (-2, 80.4),
                    (14, 81, 26, 76.4),
                    (34, 73.6, 46, 75),
                    (50, 70),
                ),
            )
            for b in bras:
                trait(b, "#D9B4C6", 0.7)
            for b in bras:
                remplir(b, eau)
            for b in bras:
                with decoupe(b):
                    reflets(
                        57, 60, 95, ("#FFFFFF", "#DCE6FF", "#FFE2C4"), alea, 90, 2.2
                    )
                    vagues(60, 95, ("#FFFFFF", "#7EB4E2", "#1E3E8E"), alea, 110)

    # 1.6 -- Gypaète barbu -----------------------------------------------------

    def gypaete(x, y, e, angle):
        nuit, gris, roux = "#241E3E", "#6E6890", "#E89A52"
        with repere(x, y, e, angle):
            for i in range(9):  # queue en losange
                a = 90 + (i - 4) * 8
                plume(
                    0,
                    4.4,
                    a,
                    10.6 - 0.75 * abs(i - 4),
                    1.15,
                    (nuit, "#3A3458")[i % 2],
                    rgba("#A49CC8", 130),
                )
            for s in (-1, 1):
                axe = lisser(
                    [(0, -0.6), (s * 7, -4.4), (s * 15, -3.4), (s * 24, 1.6)], 10
                )
                n = 24
                for i in range(n):
                    t = i / (n - 1)
                    px, py = axe[int(t * (len(axe) - 1))]
                    k = max(0, t - 0.5) * 2
                    a = 90 - s * (4 + 58 * k)
                    plume(
                        px,
                        py,
                        a,
                        6.0 + 2.4 * k,
                        1.35 - 0.3 * k,
                        (nuit, "#3A3458")[i % 2],
                        rgba("#A49CC8", 140),
                    )
                for i in range(16):
                    t = i / 15 * 0.82
                    px, py = axe[int(t * (len(axe) - 1))]
                    plume(
                        px,
                        py - 0.3,
                        90 - s * (4 + 34 * t),
                        3.4,
                        1.2,
                        (gris, "#544E78")[i % 2],
                        rgba("#FFE9D2", 130),
                    )
                remplir(
                    ruban(axe, (1.9, 1.7, 1.2, 0.3)),
                    degrade(0, -5, 0, 1, "#8E86B0", gris, nuit),
                )
            corps = trace(
                (-2.4, -3.0),
                (0, -4.2, 2.4, -3.0),
                (3.0, 1, 1.6, 6.0),
                (0, 7.4, -1.6, 6.0),
                (-3.0, 1, -2.4, -3.0),
            )
            remplir(corps, degrade(0, -4, 0, 7, "#FFC98A", roux, "#A85E3E"))
            with decoupe(corps):
                for j in range(6):
                    for i in range(5):
                        plume(
                            -2.4 + 1.2 * i + 0.6 * (j % 2),
                            -3.4 + 1.6 * j,
                            90,
                            1.9,
                            0.62,
                            mix(roux, "#FFE2B4", 0.6 - 0.1 * j),
                            rgba("#8E4A2E", 90),
                        )
            # Tête de profil : masque noir, « barbe » et bec crochu
            cou = trace(
                (2.0, -2.6),
                (2.0, -5.6, 1.4, -7.4),
                (0.6, -9.4, -1.6, -9.0),
                (-3.4, -8.6, -3.6, -7.0),
                (-3.4, -5.4, -2.2, -4.4),
                (-2.4, -3.4, -2.2, -2.4),
            )
            remplir(cou, degrade(0, -9, 0, -2, "#FFFBF0", "#FFE9C8", "#FFC98A"))
            remplir(
                trace(
                    (-3.4, -7.6),
                    (-5.0, -7.9, -6.4, -6.6),
                    (-7.0, -5.6, -6.4, -4.7),
                    (-5.8, -5.5, -3.2, -5.6),
                ),
                degrade(-7, 0, -3, 0, "#5E5878", "#A8A2C0"),
            )
            remplir(
                trace(
                    (-0.4, -8.0),
                    (-2.4, -8.8, -4.2, -7.7),
                    (-4.0, -6.4, -3.0, -5.6),
                    (-1.9, -6.0, -1.3, -7.0),
                ),
                "#1A162E",
            )
            for k in range(4):
                courbe(
                    -3.6 + 0.3 * k,
                    -5.8,
                    -3.9 + 0.3 * k,
                    -4.8,
                    -4.4 + 0.34 * k,
                    -4.0,
                    "#1A162E",
                    0.26,
                )
            ovale(-1.9, -7.4, 0.52, 0.5, "#F2503E")
            ovale(-1.9, -7.4, 0.3, 0.3, "#FFE9C8")
            ovale(-1.95, -7.4, 0.18, 0.18, "#120E1E")

    # 1.7 -- Bouquetin ---------------------------------------------------------

    def eperon():
        alea = random.Random(8)
        roc = trace(
            (50, 95),
            (54, 88, 60, 85.4),
            (64, 80.6, 71, 80.8),
            (80, 78.6, 89, 80.4),
            (97, 79, 103, 81),
            (103, 96),
            (50, 96),
        )
        remplir(roc, degrade(52, 80, 96, 96, "#A88AB0", "#6E5690", "#2E2460"))
        with decoupe(roc):
            for _ in range(nombre(80)):
                x, y, r = (
                    alea.uniform(52, 102),
                    alea.uniform(80, 96),
                    alea.uniform(0.6, 2.6),
                )
                remplir(
                    trace(
                        (x - r, y),
                        (x - 0.4 * r, y - 0.7 * r),
                        (x + 0.8 * r, y - 0.4 * r),
                        (x + r, y + 0.4 * r),
                        (x - 0.2 * r, y + 0.7 * r),
                    ),
                    rgba(alea.choice(("#E9C9D2", "#1E1650", "#8E72A4")), 80),
                )
        trait(
            trace(
                (50, 95),
                (54, 88, 60, 85.4),
                (64, 80.6, 71, 80.8),
                (80, 78.6, 89, 80.4),
                (97, 79, 103, 81),
                ferme=False,
            ),
            rgba("#FFE6DC", 190),
            0.4,
        )

    def bouquetin(x, y, e):
        brun, sombre, clair = "#8E644E", "#46304A", "#F2D9BE"
        with repere(x, y, e):
            halo(1, 0.4, 13, 1.2, "#120C38", 210)
            for pts, l, c in (
                (
                    [(9.0, -12), (10.4, -7), (8.4, -3.4), (8.8, -0.4)],
                    (2.6, 1.3, 0.72, 0.7),
                    sombre,
                ),
                (
                    [(-4.6, -11), (-3.6, -6.4), (-3.6, -3), (-3.4, -0.4)],
                    (1.8, 1.05, 0.72, 0.7),
                    sombre,
                ),
            ):
                remplir(ruban(lisser(pts, 7), l), c)
                remplir(
                    trace(
                        (pts[3][0] - 0.8, 0.3),
                        (pts[3][0] - 0.7, -0.8),
                        (pts[3][0] + 0.7, -0.8),
                        (pts[3][0] + 0.8, 0.3),
                    ),
                    "#1E142E",
                )
            corps = trace(
                (-8.4, -15.4),
                (-8.4, -20.4, -3.6, -20.2),
                (2, -18.8, 7.4, -20.0),
                (12.4, -20.4, 12.4, -14.8),
                (12.2, -10.6, 8.2, -9.6),
                (1, -8.0, -4.6, -8.8),
                (-8.4, -9.8, -8.4, -15.4),
            )
            remplir(corps, degrade(0, -20, 0, -8, "#C89872", brun, "#6E4A48", sombre))
            with decoupe(corps):
                halo(3, -18, 6.4, 3.6, clair, 220)  # selle claire
                pelage(
                    [(-7, -15), (1, -15), (11, -15)],
                    4.8,
                    1.5,
                    1,
                    0.5,
                    ("#C89A76", "#7E5850", "#A87A5E"),
                    0.12,
                    4,
                    200,
                )
            courbe(11.8, -18.6, 13.6, -18.4, 13.4, -15.6, sombre, 0.9)
            for pts, l in (
                (
                    [(10.2, -14), (11.6, -8.4), (10.8, -4), (11.6, -0.4)],
                    (3.6, 1.7, 0.82, 0.78),
                ),
                (
                    [(-6.8, -13), (-7.0, -7.4), (-6.6, -3.4), (-6.8, -0.4)],
                    (2.4, 1.3, 0.8, 0.76),
                ),
            ):
                patte = ruban(lisser(pts, 7), l)
                remplir(patte, degrade(0, -14, 0, 0, brun, "#6E4A48", sombre))
                px = pts[3][0]
                ligne(px - 0.5, -5.6, px - 0.4, -1.6, rgba(clair, 170), 0.3)
                remplir(
                    trace(
                        (px - 0.95, 0.4),
                        (px - 0.8, -0.9),
                        (px + 0.8, -0.9),
                        (px + 0.95, 0.4),
                    ),
                    "#1E142E",
                )
            encolure = trace(
                (-2.4, -20.0),
                (-5.0, -23.6, -6.4, -27.4),
                (-10.0, -26.6, -11.4, -22.6),
                (-10.6, -15.4, -8.6, -10.4),
                (-3.2, -11.4, -2.4, -20.0),
            )
            remplir(encolure, degrade(-11, 0, -2, 0, "#6E4A48", brun, "#B4866A"))
            pelage(
                [(-5.4, -23), (-6.4, -18), (-6.8, -13)],
                2.2,
                1.7,
                -0.1,
                1,
                ("#D9AC84", "#5E3E46"),
                0.15,
                6,
                110,
            )
            # Cornes annelées
            for dx, dy, c1, c2 in (
                (1.5, 0.3, "#5E4A5E", "#3A2C46"),
                (0, 0, "#D9BC9E", "#7E6068"),
            ):
                axe = lisser(
                    [
                        (-8.6 + dx, -28.4 + dy),
                        (-8.0 + dx, -34.0 + dy),
                        (-3.0 + dx, -39.0 + dy),
                        (4.0 + dx, -38.4 + dy),
                        (8.8 + dx, -32.6 + dy),
                        (9.2 + dx, -28.0 + dy),
                    ],
                    9,
                )
                larg = (1.6, 1.5, 1.3, 1.05, 0.7, 0.2)
                remplir(ruban(axe, larg), degrade(-9, -30, 8, -36, c1, c2))
                remplir(ruban(axe, larg, -1, -0.45), rgba("#FFF0DC", 60))
                for k in range(2, len(axe) - 8, 2):
                    (xa, ya), (xb, yb) = axe[k - 1], axe[k + 1]
                    d = math.hypot(xb - xa, yb - ya) or 1
                    nx, ny = -(yb - ya) / d, (xb - xa) / d
                    w = 1.62 * (1 - 0.8 * k / len(axe)) + 0.1
                    ligne(
                        axe[k][0] - nx * w,
                        axe[k][1] - ny * w,
                        axe[k][0] + nx * w * 0.7,
                        axe[k][1] + ny * w * 0.7,
                        rgba("#2A1C38", 170),
                        0.3,
                    )
            # Barbe, tête, oreille
            remplir(
                trace(
                    (-14.0, -21.6),
                    (-14.4, -18.0, -12.6, -14.6),
                    (-11.4, -17.4, -10.6, -21.4),
                ),
                degrade(0, -21, 0, -15, brun, sombre),
            )
            for k in range(5):
                courbe(
                    -13.4 + 0.55 * k,
                    -21,
                    -13.4 + 0.5 * k,
                    -18.4,
                    -12.7 + 0.1 * k,
                    -15.4 + 0.2 * k,
                    rgba("#1E142E", 130),
                    0.16,
                )
            tete = trace(
                (-6.4, -27.6),
                (-7.6, -30.0, -10.2, -29.4),
                (-13.4, -27.4, -16.6, -23.6),
                (-17.6, -21.8, -16.2, -21.0),
                (-13.6, -20.8, -11.0, -21.8),
                (-6.8, -22.8, -6.4, -27.6),
            )
            remplir(tete, degrade(-17, 0, -6, 0, "#D9B08E", "#A87A5E", brun))
            with decoupe(tete):
                pelage(
                    [(-9, -27.6), (-12, -25), (-14.6, -22.8)],
                    1.6,
                    1.0,
                    0.8,
                    0.5,
                    ("#E9C8A4", "#6E4A48"),
                    0.11,
                    7,
                    80,
                )
                halo(-15.8, -21.8, 2.4, 1.6, clair, 190)
            remplir(
                trace(
                    (-7.2, -27.0),
                    (-4.4, -29.4, -2.4, -27.6),
                    (-3.8, -25.4, -6.8, -25.6),
                ),
                degrade(-7, 0, -2, 0, "#5E3E46", "#C8967A"),
            )
            ovale(-11.4, -26.6, 0.72, 0.62, "#F2B44E")
            ligne(-11.9, -26.6, -10.9, -26.6, "#140E20", 0.42)
            courbe(-12.3, -27.0, -11.4, -27.6, -10.5, -26.9, sombre, 0.24)
            ovale(-16.5, -22.6, 0.42, 0.3, "#2A1C2E")
            courbe(-16.4, -21.4, -15.0, -21.4, -13.8, -22.0, "#46303A", 0.18)

    # 1.8 -- Mur de mani, pavots bleus et argousier ----------------------------

    def pierre_mani(x, y, l, h, graine):
        alea = random.Random(graine)
        bloc = trace(
            (x - l, y),
            (x - l * 0.96, y - h * 0.7),
            (x - l * 0.7, y - h, x, y - h * 0.98),
            (x + l * 0.8, y - h * 1.04, x + l * 0.98, y - h * 0.6),
            (x + l, y),
        )
        remplir(bloc, degrade(x - l, y - h, x + l, y, "#A49AC0", "#6E6496", "#443A72"))
        trait(bloc, rgba("#E9DCF2", 120), 0.16)
        couleurs = ("#FFFFFF", "#8ED2F2", "#FFE07E", "#8EE2A4", "#F29EA4", "#D9B4F2")
        n = max(3, int(l * 1.5))
        for i in range(n):  # syllabes gravées
            px, py, s = x - l * 0.78 + 1.56 * l * i / (n - 1), y - h * 0.68, h * 0.2
            c = couleurs[(i + graine) % 6]
            signe = trace((px - s, py), (px + s, py), ferme=False)
            signe.moveTo(px - 0.3 * s, py)
            signe.quadTo(px - 1.2 * s, py + 1.3 * s, px, py + 1.4 * s)
            signe.quadTo(px + 1.3 * s, py + 1.2 * s, px + 0.5 * s, py)
            if alea.random() < 0.6:
                signe.moveTo(px + 0.1 * s, py + 1.4 * s)
                signe.quadTo(px + 0.7 * s, py + 2.0 * s, px - 0.4 * s, py + 2.3 * s)
            signe.moveTo(px - 0.6 * s, py - 0.8 * s)
            signe.quadTo(px, py - 1.3 * s, px + 0.6 * s, py - 0.8 * s)
            trait(signe, c, 0.05 + 0.1 * s)

    def lampe(x, y, e):
        halo(x, y - 1.6 * e, 7 * e, 6 * e, "#FFB44E", 130)
        remplir(
            trace(
                (x - 0.95 * e, y - 1.1 * e),
                (x + 0.95 * e, y - 1.1 * e),
                (x + 0.7 * e, y - 0.4 * e, x + 0.2 * e, y - 0.3 * e),
                (x + 0.2 * e, y - 0.1 * e),
                (x + 0.6 * e, y),
                (x - 0.6 * e, y),
                (x - 0.2 * e, y - 0.1 * e),
                (x - 0.2 * e, y - 0.3 * e),
                (x - 0.7 * e, y - 0.4 * e, x - 0.95 * e, y - 1.1 * e),
            ),
            degrade(x - e, 0, x + e, 0, "#FFE9A8", "#D98A2E"),
        )
        remplir(
            trace(
                (x - 0.36 * e, y - 1.2 * e),
                (x - 0.5 * e, y - 1.9 * e, x, y - 2.8 * e),
                (x + 0.5 * e, y - 1.9 * e, x + 0.36 * e, y - 1.2 * e),
            ),
            "#FFF3B4",
        )
        ovale(x, y - 1.35 * e, 0.24 * e, 0.4 * e, "#FF9E3E")

    def mur_mani():
        remplir(
            trace((-2, 95), (-2, 82), (12, 80.6, 27, 83), (33, 86, 35, 95)),
            degrade(0, 81, 0, 95, "#5E4E8E", "#2A205C"),
        )
        for x, y, l, h, g in (
            (3.4, 95, 5.6, 4.4, 1),
            (14.8, 95, 5.4, 4.2, 2),
            (26, 95, 5.6, 4.0, 3),
            (-0.6, 90.8, 4.6, 4.2, 4),
            (8.8, 90.9, 4.8, 4.0, 5),
            (19.0, 90.9, 5.0, 4.0, 6),
            (27.8, 91.1, 3.6, 3.2, 7),
            (3.2, 86.8, 4.4, 3.8, 8),
            (12.4, 87.1, 4.4, 3.6, 9),
            (21.4, 87.1, 4.2, 3.6, 10),
            (7.4, 83.4, 4.0, 3.2, 11),
            (16.2, 83.6, 4.2, 3.2, 12),
        ):
            pierre_mani(x, y, l, h, g)
        for x, y, e in (
            (7.0, 80.3, 1.0),
            (11.6, 82.0, 0.8),
            (16.4, 80.5, 1.05),
            (22.6, 83.6, 0.9),
            (1.8, 83.2, 0.85),
        ):
            lampe(x, y, e)

    def pavot(x, y, r, pied, angle):
        courbe(x, y, x + 0.8, (y + pied) / 2, x + 0.3, pied, "#5E8E7E", 0.3)
        for k in range(5):
            py = y + (pied - y) * (k + 1) / 6
            ligne(x + 0.4, py, x + (0.9 if k % 2 else -0.2), py - 0.3, "#A4C8B4", 0.1)
        feuille(
            x + 0.4,
            y + (pied - y) * 0.7,
            -30 if angle > 0 else 200,
            3.0,
            0.6,
            "#4E8272",
            "#A4D2B4",
        )
        corolle(x, y, r, 5, angle, "#3E7EE2", "#B4DCFF", 0.56, 0, 0.9)
        for k in range(9):
            a = k * 0.7
            ovale(
                x + r * 0.24 * math.cos(a),
                y + r * 0.2 * math.sin(a),
                r * 0.08,
                r * 0.08,
                "#FFD04A",
            )
        ovale(x, y, r * 0.13, r * 0.13, "#8EC46E")

    def argousier():
        """Rameaux d'argousier chargés de baies orange."""
        alea = random.Random(77)
        for pts in (
            [(102, 96), (95, 90), (90, 85.4)],
            [(98, 96), (97, 89), (99, 83)],
            [(94, 96), (87, 92.4), (81, 90.6)],
        ):
            axe = lisser(pts, 9)
            remplir(ruban(axe, (0.62, 0.42, 0.14)), "#5E4660")
            for i in range(2, len(axe)):
                x, y = axe[i]
                for s in (-1, 1):
                    a = math.degrees(
                        math.atan2(axe[i][1] - axe[i - 1][1], axe[i][0] - axe[i - 1][0])
                    ) + s * alea.uniform(34, 62)
                    plume(
                        x,
                        y,
                        a,
                        alea.uniform(2.2, 3.4),
                        0.36,
                        alea.choice(("#8EB4A8", "#5E8E8A", "#C4DCCE")),
                    )
                for _ in range(3):
                    px, py = x + alea.uniform(-0.9, 0.9), y + alea.uniform(-0.7, 0.7)
                    ovale(px, py, 0.6, 0.55, "#E8701E")
                    ovale(px - 0.16, py - 0.18, 0.26, 0.22, "#FFC46E")

    def chale():
        """Frise tissée à la manière des châles du Kinnaur."""
        remplir(rect(-1, 94.4, 102, 7), "#3A1440")
        for y, c, h in (
            (94.4, "#FFD04A", 0.4),
            (95.0, "#E23E6E", 0.5),
            (99.2, "#3EB48E", 0.5),
            (99.9, "#FFD04A", 0.4),
        ):
            remplir(rect(-1, y, 102, h), c)
        couleurs = ("#E23E6E", "#FFB43E", "#3EB48E", "#4E9EE2")
        for i in range(18):
            x = 2.8 + 5.7 * i
            for q, c in (
                (1.0, couleurs[i % 4]),
                (0.72, "#FFF3DC"),
                (0.46, couleurs[(i + 2) % 4]),
            ):
                remplir(
                    trace(
                        (x - 2.0 * q, 97.4),
                        (x, 97.4 - 1.65 * q),
                        (x + 2.0 * q, 97.4),
                        (x, 97.4 + 1.65 * q),
                    ),
                    c,
                )
            for s in (-1, 1):
                remplir(
                    trace(
                        (x + 2.85 - 0.62, 97.4 + s * 1.6),
                        (x + 2.85, 97.4 + s * 0.3),
                        (x + 2.85 + 0.62, 97.4 + s * 1.6),
                    ),
                    couleurs[(i + 1) % 4],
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
        cimes()
        versant(
            [(56, 61), (64, 55), (74, 50), (86, 44), (103, 37)],
            74,
            ("#A87AA0", "#6E5290", "#3A2E70"),
            3,
            13,
        )
        versant(
            [(-3, 38), (8, 43), (20, 46), (34, 52), (44, 58), (50, 62)],
            74,
            ("#B48298", "#7E5C90", "#443678"),
            5,
            13,
        )
        remplir(
            trace((-2, 53.4), (14, 52, 32, 54.6), (42, 57, 46, 60.6), (24, 68, -2, 68)),
            degrade(0, 52, 0, 66, "#C899A4", "#7E6298"),
        )
        hameau()
        riviere()
        chorten(43.6, 63.0, 0.78)
        ligne(24.4, 58.8, 24.4, 41.6, "#FFF1DC", 0.24)
        lungta(43.6, 49.4, 34, 52.4, 24.4, 42.0, 13, 0.78)
        lungta(43.6, 49.4, 49, 56.4, 53.6, 57.6, 7, 0.78)
        gypaete(26, 22.4, 0.84, 8)
        eperon()
        bouquetin(77, 80.8, 1.02)
        argousier()
        mur_mani()
        for x, y, r, p, a in (
            (36.4, 80.6, 2.3, 95, 12),
            (40.8, 85.4, 2.0, 95, 40),
            (32.4, 85.6, 1.9, 95, -20),
            (46.0, 89.4, 1.7, 95, 5),
            (51.4, 90.4, 1.5, 95, 60),
        ):
            pavot(x, y, r, p, a)
        chale()
        assombrir_bords("#080430", 120)
    finally:
        painter.restore()
