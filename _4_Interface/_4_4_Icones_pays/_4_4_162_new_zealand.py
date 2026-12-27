################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.162 – Nouvelle-Zélande                                                   #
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


def draw_new_zealand_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    Crépuscule sur Milford Sound : Mitre Peak se reflète dans le fjord sous la
    Croix du Sud, une pirogue de guerre maorie, le waka taua, glisse devant les
    cascades. Sur la rive, un kiwi fouille parmi les fougères argentées et leurs
    crosses, sous un pōhutukawa en fleur.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (27.0, 41.0)
    RIVE = 50.0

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

    def brume(y, h, couleur, alpha):
        """Voile horizontal, plus dense en bas."""
        painter.fillRect(
            QRectF(-1, y, 102, h),
            degrade(0, y, 0, y + h, rgba(couleur, 0), rgba(couleur, alpha)),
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

    def oeil(x, y, r, iris, cerne="#14101A"):
        ovale(x, y, r * 1.25, r * 1.2, cerne)
        ovale(x, y, r, r, iris)
        ovale(x, y, r * 0.55, r * 0.58, "#0B0810")
        ovale(x - r * 0.35, y - r * 0.38, r * 0.27, r * 0.27, "#FFFFFF")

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

    def union_jack(l, h, bleu="#012169", rouge="#C8102E"):
        """Drapeau britannique dans le rectangle (0, 0, l, h)."""

        def barre(x1, y1, x2, y2, couleur, epaisseur):
            painter.strokePath(
                trace((x1, y1), (x2, y2), ferme=False),
                QPen(
                    QColor(couleur),
                    epaisseur,
                    Qt.PenStyle.SolidLine,
                    Qt.PenCapStyle.FlatCap,
                ),
            )

        painter.save()
        painter.setClipRect(QRectF(0, 0, l, h), Qt.ClipOperation.IntersectClip)
        painter.fillRect(QRectF(0, 0, l, h), QColor(bleu))
        for y1, y2 in ((0, h), (h, 0)):
            barre(0, y1, l, y2, "#FFFFFF", h * 0.2)
        triangles = QPainterPath()
        for a, b in (
            ((0, 0), (0, h / 2)),
            ((l / 2, 0), (l, 0)),
            ((l, h), (l, h / 2)),
            ((l / 2, h), (0, h)),
        ):
            triangles.addPath(trace((l / 2, h / 2), a, b))
        with decoupe(triangles):
            for y1, y2 in ((0, h), (h, 0)):
                barre(0, y1, l, y2, rouge, h * 0.133)
        for couleur, e in (("#FFFFFF", h / 3), (rouge, h / 5)):
            barre(l / 2, 0, l / 2, h, couleur, e)
            barre(0, h / 2, l, h / 2, couleur, e)
        painter.restore()

    def assombrir_bords(couleur, alpha, x=52, y=46):
        bords = QRadialGradient(QPointF(x, y), 78)
        bords.setColorAt(0.6, rgba(couleur, 0))
        bords.setColorAt(1.0, rgba(couleur, alpha))
        painter.fillRect(QRectF(0, 0, 100, 100), QBrush(bords))

    # 1.2 -- Ciel austral ------------------------------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, RIVE + 1),
            degrade(
                0,
                0,
                0,
                RIVE,
                "#0B1240",
                "#232B72",
                "#5A3F92",
                "#B4568F",
                "#F0836E",
                "#FFC27A",
            ),
        )
        alea = random.Random(64)
        etoiles(330, 34, alea)
        # Voie lactée
        for i in range(16):
            t = i / 15
            halo(38 + 52 * t, 24 - 25 * t + 1.5 * math.sin(i), 9, 4.2, "#CFC2FF", 26)
        sx, sy = SOLEIL
        halo(sx, sy, 44, 22, "#FFB070", 210)
        halo(sx, sy, 16, 11, "#FFE9B4", 235)
        ovale(sx, sy, 3.6, 3.6, "#FFF9DC")
        for x, y, l in ((40, 28, 15), (14, 31, 14), (66, 33, 12), (30, 22.5, 9)):
            remplir(
                trace(
                    (x - l, y),
                    (x - l * 0.3, y - 1.3, x + l * 0.4, y - 0.9, x + l, y + 0.1),
                    (x + l * 0.4, y + 0.7, x - l * 0.4, y + 0.8, x - l, y),
                ),
                degrade(
                    x - l,
                    0,
                    x + l,
                    0,
                    rgba("#FFB08A", 0),
                    rgba("#FFA088", 210),
                    rgba("#C8608E", 0),
                ),
            )
        # Croix du Sud et ses deux pointeurs
        for x, y, r in (
            (47, 6.4, 0.42),
            (43.2, 11.4, 0.42),
            (50.4, 10.4, 0.32),
            (46.6, 17.0, 0.5),
            (48.8, 13.2, 0.2),
            (35.0, 15.0, 0.46),
            (31.0, 13.6, 0.4),
        ):
            halo(x, y, r * 5.4, r * 5.4, "#BFD4FF", 190)
            remplir(etoile(x, y, r * 2.6, 0.16, 4), "#FFFFFF")

    # 1.3 -- Fjord -------------------------------------------------------------

    def monts():
        alea = random.Random(16)
        montagne(
            [(20, 48), (27, 43.6), (32, 45.4), (38, 40), (45, 46), (52, 48)],
            RIVE,
            "#C97A86",
            "#6E4A88",
            alea,
            None,
            0,
            0.7,
        )
        montagne(
            [(60, 46), (68, 34), (72, 36), (80, 26), (86, 31), (96, 22), (106, 30)],
            RIVE,
            "#B06A86",
            "#4A356E",
            alea,
            ("#FFD9CC", "#9A84C0"),
            31,
            0.9,
        )
        montagne(
            [
                (30, 50),
                (38, 41),
                (41.6, 41.4),
                (52.6, 17.4),
                (57.6, 25.6),
                (60, 24.4),
                (68, 38.6),
                (71, 37.6),
                (82, 51),
            ],
            RIVE,
            "#D98476",
            "#33285E",
            alea,
            ("#FFE4D2", "#8E7CBC"),
            24.6,
            1.0,
        )
        montagne(
            [(-14, 24), (-5, 16), (0.6, 20), (6, 17.6), (13, 33), (16, 32), (25, 50.6)],
            RIVE,
            "#7E5A84",
            "#241F4E",
            alea,
            None,
            0,
            1.0,
        )
        montagne(
            [(82, 50.6), (90, 38), (93.6, 39.6), (99, 30), (110, 24)],
            RIVE,
            "#7A4E7A",
            "#241D4A",
            alea,
            None,
            0,
            1.0,
        )

    def cascade(x, y1, y2, l, alea):
        for k, c in ((1.0, rgba("#BFC8F4", 160)), (0.6, rgba("#FFFFFF", 210))):
            remplir(
                trace(
                    (x - 0.2 * l * k, y1),
                    (x - l * 0.3 * k, (y1 + y2) / 2, x - l * k, y2),
                    (x + l * k, y2),
                    (x + l * 0.4 * k, (y1 + y2) / 2, x + 0.25 * l * k, y1),
                ),
                c,
            )
        fils = QPainterPath()
        for _ in range(nombre(16)):
            t = alea.uniform(-0.7, 0.7) * l
            y = alea.uniform(y1 + 1, y2 - 1)
            fils.moveTo(x + t * 0.5, y)
            fils.lineTo(x + t * 0.6, y + alea.uniform(1, 3))
        trait(fils, rgba("#8E9AE0", 170), 0.12)
        halo(x, y2, l * 3.4, 1.2, "#FFFFFF", 200)

    def fjord():
        remplir(
            rect(-1, RIVE, 102, 40),
            degrade(
                0, RIVE, 0, 84, "#F29A78", "#A85C92", "#4A3A86", "#1E2560", "#121840"
            ),
        )
        # Reflet des sommets
        painter.save()
        painter.setClipRect(QRectF(0, RIVE, 100, 34), Qt.ClipOperation.IntersectClip)
        painter.translate(0, RIVE * 1.62)
        painter.scale(1, -0.62)
        painter.setOpacity(0.5)
        monts()
        painter.restore()
        alea = random.Random(7)
        vagues(RIVE + 0.6, 84, ("#FFC79A", "#8E7CD0", "#1A1E56", "#D880A0"), alea, 520)
        reflets(SOLEIL[0], RIVE + 0.4, 78, ("#FFF3C4", "#FFD08A", "#FFA878"), alea, 230)
        brume(RIVE - 5, 6, "#FFC6A6", 120)
        ligne(-1, RIVE + 0.1, 101, RIVE + 0.1, rgba("#FFE0B4", 130), 0.16)

    # 1.4 -- Waka taua ---------------------------------------------------------

    def waka(x, y, e):
        with repere(x, y, e):
            halo(0, 1.6, 22, 2.0, "#0B1038", 200)
            # Taurapa, poupe sculptée haute et ajourée
            poupe = trace(
                (-17.4, 0),
                (-19.2, -3, -20.0, -8, -20.8, -12.6),
                (-18.6, -12.2, -17.2, -8.6, -15.4, -1.2),
            )
            remplir(poupe, degrade(-21, 0, -15, 0, "#E8694A", "#8E2A30"))
            for i in range(5):
                ovale(-19.5 + i * 0.78, -10.6 + i * 2.0, 0.42, 0.6, "#3A1230")
            for i in range(9):
                courbe(
                    -20.6,
                    -12.2,
                    -21.6 - i * 0.12,
                    -13 + i * 0.8,
                    -23.4 + 0.1 * i,
                    -12.4 + i * 1.3,
                    "#FFF3E0",
                    0.2,
                )
            # Rameurs, plumes blanches et manteaux
            for i in range(10):
                cx = -13.0 + i * 2.75
                c = ("#7A4A34", "#8E5A3E", "#6E4030")[i % 3]
                remplir(
                    trace(
                        (cx - 0.9, -0.4),
                        (cx - 0.8, -3.2, cx + 0.5, -3.5),
                        (cx + 1.1, -2.8, cx + 1.0, -0.4),
                    ),
                    ("#E9D3A8", "#B5523E", "#D9B07A")[i % 3],
                )
                for k in range(3):
                    ligne(
                        cx - 0.7 + k * 0.55,
                        -2.6,
                        cx - 0.8 + k * 0.6,
                        -0.8,
                        rgba("#3A1E30", 160),
                        0.1,
                    )
                ovale(cx + 0.45, -4.2, 0.62, 0.72, c)
                ovale(cx + 0.2, -4.75, 0.5, 0.36, "#1A1226")
                courbe(cx + 0.1, -4.9, cx - 0.3, -5.6, cx - 0.1, -6.3, "#FFFFFF", 0.2)
                ligne(cx + 0.7, -2.7, cx + 2.0, -1.8, c, 0.42)
                ligne(cx + 1.6, -3.0, cx + 2.9, 1.0, "#F0C07A", 0.24)
                remplir(
                    trace(
                        (cx + 2.6, 0.2),
                        (cx + 3.3, 0.8, cx + 3.3, 2.0),
                        (cx + 2.6, 1.4, cx + 2.6, 0.2),
                    ),
                    "#F0C07A",
                )
            # Coque et frise de spirales
            coque = trace(
                (-17.8, -1.2),
                (-10, 0.2, 10, 0.2),
                (15, -0.4, 18.4, -2.0),
                (17.4, 0.4, 14, 1.9, 9, 1.9),
                (-12, 1.9),
                (-16.4, 1.7, -17.8, -1.2),
            )
            remplir(coque, degrade(0, -1, 0, 2, "#D9523E", "#7A1E2C"))
            trait(
                trace(
                    (-17.4, -0.9), (-10, 0.5, 10, 0.5), (15, 0, 18, -1.6), ferme=False
                ),
                "#FFE9C4",
                0.3,
            )
            if detail:
                for i in range(17):
                    cx = -14.4 + i * 1.75
                    trait(
                        trace(
                            (cx - 0.5, 1.2),
                            (cx - 0.6, 0.6, cx, 0.7),
                            (cx + 0.4, 0.9, cx + 0.05, 1.15),
                            ferme=False,
                        ),
                        "#FFD9A4",
                        0.14,
                    )
            # Tauihu, proue à grandes volutes
            remplir(
                trace(
                    (15.4, -0.6),
                    (18, -2.6, 20.4, -4.4, 24.6, -4.8),
                    (24.4, -3.2, 20.4, -0.4, 16.4, 0.6),
                ),
                degrade(15, 0, 24, 0, "#A8323A", "#F0785A"),
            )
            for cx, cy, r in ((18.4, -1.9, 1.0), (20.8, -3.1, 0.85), (22.8, -4.0, 0.6)):
                for k in (1.0, 0.55):
                    painter.setBrush(Qt.BrushStyle.NoBrush)
                    trait(
                        trace(
                            (cx + r * k, cy),
                            (cx + r * k, cy - r * k, cx, cy - r * k),
                            (cx - r * k, cy - r * k, cx - r * k, cy),
                            (cx - r * k, cy + r * k * 0.7, cx, cy + r * k * 0.7),
                            ferme=False,
                        ),
                        "#FFE3BC" if k == 1 else "#5E1428",
                        0.2,
                    )
            for i in range(4):  # antennes emplumées
                courbe(
                    23.6,
                    -4.4,
                    26.0,
                    -6.0 - i,
                    26.6 + i * 0.7,
                    -4.2 - i * 1.5,
                    "#FFF3E0",
                    0.13,
                )
                ovale(26.6 + i * 0.7, -4.2 - i * 1.5, 0.24, 0.24, "#FFFFFF")

    # 1.5 -- Rive de fougères --------------------------------------------------

    def fougere_argentee(x, y, angle, l, sombre, moyen, clair):
        """Fronde de ponga, revers d'argent : pennes dentées de part et d'autre."""
        with repere(x, y, 1, angle):
            axe = lisser(
                [(0, 0), (l * 0.35, -l * 0.07), (l * 0.7, -l * 0.04), (l, l * 0.06)], 10
            )
            n = 24 if detail else 11
            lots = {clair: QPainterPath(), moyen: QPainterPath()}
            nervures = QPainterPath()
            for i in range(2, n + 1):
                t = i / (n + 1)
                px, py = axe[int(t * (len(axe) - 1))]
                w = (
                    l
                    * 0.36
                    * math.sin(math.pi * min(1, 0.12 + 0.88 * t)) ** 0.8
                    * (1.05 - 0.35 * t)
                )
                for s, c in ((-1, clair), (1, moyen)):
                    bx, by = px + w * 0.42, py + s * w
                    lot = lots[c]
                    lot.moveTo(px - l * 0.012, py)
                    m = 6 if detail else 2
                    e = l * 0.03
                    for k in range(1, m + 1):  # dents
                        u = k / m
                        lot.lineTo(
                            px + (bx - px) * (u - 0.09) - e * 1.25 * (1 - u * 0.8),
                            py + (by - py) * (u - 0.09),
                        )
                        lot.lineTo(
                            px + (bx - px) * u - e * 0.4 * (1 - u), py + (by - py) * u
                        )
                    for k in range(m - 1, -1, -1):
                        u = k / m
                        lot.lineTo(
                            px + (bx - px) * (u + 0.09) + e * 1.25 * (1 - u * 0.8),
                            py + (by - py) * (u + 0.05),
                        )
                        lot.lineTo(
                            px + (bx - px) * u + e * 0.5 * (1 - u), py + (by - py) * u
                        )
                    nervures.moveTo(px, py)
                    nervures.lineTo(px + (bx - px) * 0.93, py + (by - py) * 0.93)
            for c, lot in lots.items():
                remplir(lot, c)
            trait(nervures, rgba(sombre, 150), 0.09)
            trait(trace(*axe, ferme=False), sombre, 0.36)

    def crosse(x, pied, cx, cy, r, tours=2.3):
        """Koru : crosse de fougère encore enroulée."""
        spirale = []
        n = 60 if detail else 34
        for i in range(n + 1):
            t = i / n
            a = math.pi * 0.0 - t * tours * 2 * math.pi
            k = r * (1 - 0.86 * t)
            spirale.append((cx + k * math.cos(a), cy + k * math.sin(a)))
        tige = lisser(
            [(x, pied), (x + (cx + r - x) * 0.45, (pied + cy) / 2 + 2), (cx + r, cy)],
            12,
        )
        axe = tige + spirale[1:]
        larg = (0.26 * r, 0.25 * r, 0.22 * r, 0.17 * r, 0.12 * r, 0.05 * r)
        remplir(ruban(axe, larg), "#143A3C")
        remplir(
            ruban(axe, larg, -0.8, 0.85),
            degrade(
                cx - r, cy - r, cx + r, cy + r * 2, "#C9E58A", "#5AA05A", "#1F5F50"
            ),
        )
        remplir(ruban(axe, larg, 0.25, 0.75), rgba("#F4FFC4", 150))
        ecailles = QPainterPath()
        for i in range(3, len(axe) - 4, 2):
            px, py = axe[i]
            dx, dy = axe[i + 1][0] - px, axe[i + 1][1] - py
            d = math.hypot(dx, dy) or 1
            e = 0.3 * r * (1 - 0.75 * i / len(axe))
            ecailles.moveTo(px + dy / d * e, py - dx / d * e)
            ecailles.lineTo(
                px + dy / d * e * 1.75 - dx / d * e * 0.5,
                py - dx / d * e * 1.75 - dy / d * e * 0.5,
            )
        trait(ecailles, "#8E5A3A", 0.07 * r)

    def rive():
        alea = random.Random(52)
        sol = trace(
            (-1, 80),
            (14, 77.6, 30, 80.4, 46, 86),
            (60, 90.6, 80, 88, 101, 80),
            (101, 101),
            (-1, 101),
        )
        remplir(sol, degrade(0, 78, 0, 101, "#3E4A4E", "#1F2A3A", "#121A2C"))
        with decoupe(sol):
            for _ in range(nombre(560)):  # mousse et litière
                x, y = alea.uniform(-1, 101), alea.uniform(78, 101)
                ovale(
                    x,
                    y,
                    alea.uniform(0.2, 0.9),
                    alea.uniform(0.12, 0.45),
                    rgba(
                        alea.choice(
                            ("#3E7A5A", "#6FA060", "#8E5A44", "#2A4A4C", "#C98A5A")
                        ),
                        130,
                    ),
                )
            herbes(
                420, (-1, 80, 101, 101), 1.9, ("#2A5E50", "#4A8A5A", "#8FBF6A"), alea
            )
        for x, y, a, l, t in (
            (-3, 84, -62, 17, 0),
            (3, 80, -100, 13, 1),
            (100, 86, -112, 24, 0),
            (101, 96, -146, 25, 1),
            (96, 92, -84, 26, 1),
            (88, 103, -118, 19, 0),
        ):
            c = (("#2A5E58", "#9CB8B4", "#E9F4EE"), ("#1C4A44", "#6E9A8E", "#B9D6C6"))[
                t
            ]
            fougere_argentee(x, y, a, l, *c)

    # 1.6 -- Kiwi --------------------------------------------------------------

    def kiwi(x, y, e):
        brun = ("#C98E62", "#7A4A3A", "#3A2230")
        with repere(x, y, e):
            halo(2, 0.8, 16, 2.0, "#080C1E", 220)
            for dx, pied, c in (
                (-1.4, -3.4, "#8E6A62"),
                (3.0, 5.4, "#C99A82"),
            ):  # pattes puissantes
                trait(
                    trace((dx, -4.6), (dx + 0.9, -2.4), (pied, 0), ferme=False), c, 1.3
                )
                for a in (-1.6, 1.6, 2.9, 3.6):
                    courbe(pied, 0, pied + a * 0.5, -0.5, pied + a, 0.55, c, 0.7)
                    ligne(pied + a, 0.55, pied + a * 1.16, 0.72, "#2A1A24", 0.34)
            corps = trace(
                (-13.4, -8.4),
                (-14.0, -14.4, -8.6, -19.6, -1.6, -19.4),
                (3.6, -19.2, 6.6, -17.6, 9.6, -18.0),
                (11.4, -20.8, 16.6, -20.6, 17.8, -16.8),
                (18.4, -14.2, 16.6, -12.4, 14.0, -12.0),
                (11.6, -11.4, 10.4, -9.4, 9.0, -7.4),
                (6.0, -3.6, -1.6, -2.4, -6.6, -3.2),
                (-10.6, -4.0, -13.0, -5.6, -13.4, -8.4),
            )
            remplir(corps, degrade(-8, -19, 4, -2, *brun))
            # Plumes hirsutes, comme un pelage
            alea = random.Random(20)
            for couche, (c, n, w) in enumerate(
                (
                    ("#3A2230", 300, 0.24),
                    ("#6E4234", 340, 0.2),
                    ("#A86E4C", 300, 0.17),
                    ("#E2AE7E", 150, 0.13),
                )
            ):
                lot = QPainterPath()
                for _ in range(nombre(n)):
                    a, d = alea.uniform(0, 2 * math.pi), math.sqrt(alea.random())
                    px, py = -2.4 + 11.4 * d * math.cos(a), -10.8 + 7.9 * d * math.sin(
                        a
                    )
                    if couche > 1 and py > -8 - alea.random() * 3:
                        continue
                    dx = -0.75 - 0.03 * (px + 2)
                    dy = 0.55 + 0.1 * (py + 11) + 0.02 * abs(px)
                    l = alea.uniform(1.2, 2.6)
                    lot.moveTo(px, py)
                    lot.quadTo(
                        px + dx * l * 0.5, py + dy * l * 0.3, px + dx * l, py + dy * l
                    )
                trait(lot, c, w)
            pelage(
                [(8, -16.4), (12, -18.6), (16, -17.6)],
                1.7,
                1.1,
                -0.8,
                0.4,
                ("#3A2230", "#A86E4C", "#D9A070"),
                0.12,
                7,
                170,
            )
            pelage(
                [(7, -13), (12, -14), (15.6, -13.6)],
                1.7,
                1.0,
                -0.6,
                0.6,
                ("#3A2230", "#7A4A3A", "#A86E4C"),
                0.12,
                8,
                130,
            )
            # Long bec sensible, vibrisses et petit œil
            bec = lisser([(16.6, -15.6), (21, -12.2), (25.4, -7.4), (28.4, -2.8)], 9)
            remplir(ruban(bec, (1.15, 0.72, 0.5, 0.34)), "#A87A62")
            remplir(ruban(bec, (1.15, 0.72, 0.5, 0.34), -0.95, 0.25), "#FFE6C2")
            trait(ruban(bec[2:], (0.1, 0.05), 0, 1), "#7A5446", 0.1)
            ovale(28.0, -3.4, 0.2, 0.3, "#5A3A3A")
            for i in range(9):
                courbe(
                    16.4,
                    -15.4 + 0.2 * i,
                    18.4,
                    -17.4 + 0.75 * i,
                    20.6,
                    -18.2 + 1.35 * i,
                    rgba("#FFE0B8", 190),
                    0.09,
                )
            oeil(13.6, -16.6, 0.52, "#3A1E1A", "#1A0E14")
            trait(
                trace((-11.6, -15), (-8.4, -19.0, -4, -19.7, -0.8, -19.5), ferme=False),
                rgba("#FFC890", 170),
                0.3,
            )

    # 1.7 -- Pōhutukawa --------------------------------------------------------

    def pompon(x, y, r, alea):
        """Fleur du pōhutukawa : une houppe d'étamines écarlates."""
        for c, n, k in (
            ("#7A0E26", 34, 1.0),
            ("#C41E30", 40, 0.96),
            ("#F0463E", 30, 0.86),
            ("#FF8A6A", 12, 0.74),
        ):
            lot, pts = QPainterPath(), []
            for _ in range(n if detail else n // 2):
                a = alea.uniform(-math.pi, math.pi)
                l = r * k * alea.uniform(0.72, 1.05)
                bx, by = x + l * math.cos(a), y + l * math.sin(a) * 0.86
                lot.moveTo(x + 0.12 * l * math.cos(a), y + 0.12 * l * math.sin(a))
                lot.quadTo(
                    x + 0.6 * l * math.cos(a + 0.12),
                    y + 0.55 * l * math.sin(a + 0.12),
                    bx,
                    by,
                )
                pts.append((bx, by))
            trait(lot, c, 0.05 * r + 0.04)
            if k < 0.9 and detail:
                for bx, by in pts:
                    ovale(bx, by, 0.15, 0.13, "#FFD23E")
        ovale(x, y, r * 0.16, r * 0.14, "#FFD98A")

    def pohutukawa():
        alea = random.Random(12)
        for pts, larg in (
            ([(104, 4), (92, 7), (80, 5.4), (70, 9)], (1.7, 1.2, 0.8, 0.25)),
            ([(104, 16), (96, 15), (88, 21), (84, 28)], (1.3, 1.0, 0.6, 0.2)),
            ([(91, 7), (85, 12), (77, 15.6)], (0.8, 0.6, 0.2)),
            ([(97, 15), (98, 25), (95.4, 33)], (0.7, 0.5, 0.2)),
        ):
            branche(pts, larg, "#1C1430", "#5A3A50", "#C9806E")
        for _ in range(nombre(120)):
            a, d = alea.uniform(0, 2 * math.pi), alea.random() ** 0.5
            x, y = 90 + 19 * d * math.cos(a), 11 + 15 * d * math.sin(a)
            if x < 72 + max(0, y - 12) * 0.9:
                continue
            feuille(
                x,
                y,
                alea.uniform(0, 360),
                alea.uniform(2.6, 4.0),
                0.72,
                alea.choice(("#1C4A4A", "#2F6A5A", "#4E8A68", "#143440")),
                "#B9D6A0",
            )
        for x, y, r in (
            (71, 9, 2.5),
            (77, 5.4, 2.9),
            (76.6, 14.6, 2.7),
            (83, 10.6, 3.1),
            (84.4, 3.6, 2.7),
            (84.6, 19.6, 2.7),
            (90.4, 8.2, 3.2),
            (91, 15.6, 3.0),
            (92.6, 1.6, 2.9),
            (90, 24.6, 2.8),
            (97.6, 11.6, 3.3),
            (97, 20.6, 3.1),
            (99.6, 3.8, 3.0),
            (95.4, 30.4, 2.8),
            (101, 27, 2.8),
            (84.4, 27.6, 2.1),
        ):
            pompon(x, y, r, alea)

    # 1.8 -- Drapeau -----------------------------------------------------------

    def drapeau():
        l, h = 21.0, 10.5
        with cadre_drapeau(l, h):
            painter.fillRect(QRectF(0, 0, l, h), QColor("#012169"))
            union_jack(l / 2, h / 2)
            k = h / 600
            for x, y, r1, r2 in (
                (900, 120, 45.4, 30),
                (1018.8, 223.3, 40.4, 25),
                (761.4, 259.5, 45.4, 30),
                (900, 480, 50.4, 35),
            ):
                remplir(etoile(x * k, y * k, r1 * 1.0515 * k), "#FFFFFF")
                remplir(etoile(x * k, y * k, r2 * 1.0515 * k), "#C8102E")

    # 1.9 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        monts()
        alea = random.Random(3)
        cascade(16.4, 33.6, RIVE - 0.2, 1.0, alea)
        cascade(9.6, 26.4, RIVE - 0.2, 0.8, alea)
        fjord()
        volee(((62, 30, 0.6), (65.4, 28.4, 0.75), (69, 30.6, 0.5)), "#1A1640")
        waka(55, 67.4, 0.86)
        rive()
        for x, p, cx, cy, r in (
            (66, 101, 60.6, 80.4, 3.2),
            (72, 102, 72.0, 72.0, 4.3),
            (45, 101, 42.4, 90.4, 2.0),
            (80, 102, 81.8, 84.0, 2.7),
        ):
            crosse(x, p, cx, cy, r)
        kiwi(22, 95.4, 1.14)
        pohutukawa()
        assombrir_bords("#060820", 120)
        drapeau()
    finally:
        painter.restore()
