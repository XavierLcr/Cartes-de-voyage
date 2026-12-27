################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.102 – Îles Heard-et-MacDonald                                            #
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


def draw_heard_island_and_mcdonald_island_icon(
    painter: QPainter, centre: QPointF, taille: float
):
    """
    Aucun habitant, mais un volcan en activité sous la glace : le pic Mawson, au
    sommet de Big Ben, rougeoie au-dessus de l'océan Austral. Un éléphant de mer rugit
    sur le sable noir, un gorfou macaroni a pris une vieille marmite de phoquiers pour
    nid, et le grand albatros plane ; la frise fait défiler la colonie.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (11.0, 45.0)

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

    def oeil(x, y, r, iris, cerne="#14101A"):
        ovale(x, y, r * 1.25, r * 1.2, cerne)
        ovale(x, y, r, r, iris)
        ovale(x, y, r * 0.55, r * 0.58, "#0B0810")
        ovale(x - r * 0.35, y - r * 0.38, r * 0.27, r * 0.27, "#FFFFFF")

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

    # 1.2 -- Ciel austral et océan ---------------------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 60),
            degrade(0, 0, 0, 52, "#1A2A7E", "#4A5EBE", "#B27EC2", "#FF9E8E", "#FFE29E"),
        )
        halo(*SOLEIL, 50, 30, "#FFE2A2", 240)
        rayons(*SOLEIL, 32, 110, "#FFF6D2", 46)
        ovale(*SOLEIL, 5.0, 5.0, "#FFFFEE")
        alea = random.Random(53)
        for x, y, l, h in ((45, 41, 9, 1.7), (30, 6.6, 9, 2.0), (4, 32, 8, 1.6)):
            nuage(x, y, l, h, "#FFE8DA", "#FFB8A8", "#8E72B8", alea, 28)
        # Nuages lenticulaires sous le vent du volcan
        for x, y, l, c in (
            (91, 13.4, 10, "#8E7EC2"),
            (90.4, 12.2, 9.4, "#E2A8C2"),
            (89.6, 11.0, 7.6, "#FFDCD2"),
            (94, 19.6, 6.4, "#A28EC8"),
            (93.6, 18.8, 5.6, "#FFC8C2"),
        ):
            ovale(x, y, l, 1.25, c)

    def ocean():
        alea = random.Random(1853)
        remplir(
            rect(-1, 49, 102, 26),
            degrade(0, 49, 0, 70, "#5E6EB2", "#2E6EA2", "#1E8EA8"),
        )
        vagues(49.4, 70, ("#FFE2D2", "#8ECEDC", "#1E3E7E"), alea, 230, -1, 101)
        reflets(SOLEIL[0], 49.4, 68, ("#FFF6D2", "#FFC89E"), alea, 110, 1.8)

    def iceberg():
        remplir(
            trace((24, 51.6), (24.6, 46.6), (31, 46.0), (37, 47.2), (38, 51.6)),
            degrade(24, 0, 38, 0, "#FFF2E2", "#B8D8F2", "#6E9ED2"),
        )
        remplir(trace((24.6, 46.6), (31, 46.0), (37, 47.2), (30, 47.5)), "#FFFFFF")
        for x in (27, 30.4, 33.6):
            ligne(x, 47.6, x - 0.4, 51.4, rgba("#5E9ED8", 150), 0.26)
        halo(31, 51.8, 8, 0.7, "#FFFFFF", 170)

    # 1.3 -- Big Ben et le pic Mawson ------------------------------------------

    def panache():
        alea = random.Random(2745)
        halo(69, 10, 12, 9, "#FF9E5E", 170)
        for c, k, dx, dy in (
            ("#5E4E92", 1.1, 0.8, 0.8),
            ("#C28EB2", 0.92, 0, 0),
            ("#FFD8C2", 0.56, -0.7, -0.6),
        ):
            for i in range(12 if detail else 7):
                t = i / (11 if detail else 6)
                x, y, r = 69 - 13 * t, 10.6 - 7.4 * t**0.8, 0.9 + 2.5 * t
                for _ in range(3):
                    ovale(
                        x + (0.4 * dx + alea.uniform(-0.5, 0.5)) * r,
                        y + (0.4 * dy + alea.uniform(-0.4, 0.4)) * r,
                        0.7 * r * k,
                        0.6 * r * k,
                        rgba(c, 215),
                    )

    def big_ben():
        alea = random.Random(47)
        sommets = (
            (26, 60),
            (34, 53),
            (42, 48),
            (49, 40),
            (55, 31),
            (60, 26.4),
            (64.6, 19.6),
            (68, 12.2),
            (70.4, 12.2),
            (74, 19.4),
            (80, 25.4),
            (87, 31),
            (95, 41),
            (106, 47),
        )
        montagne(sommets, 63, "#FFEAE2", "#8EA2DA", alea)
        masse = trace(*sommets, (106, 64), (26, 64))
        with decoupe(masse):
            for pts in (
                ((46, 64), (50, 50), (53, 44), (55, 52), (58, 64)),
                ((62, 64), (64, 44), (67, 36), (69, 47), (73, 64)),
                ((78, 64), (82, 46), (85, 41), (88, 50), (93, 64)),
                ((30, 64), (36, 57), (39, 54), (43, 64)),
                ((59, 33), (62, 27), (63.4, 30), (62, 37)),
                ((74, 34), (76, 26), (79, 31), (78, 38)),
            ):
                bord = [pts[0]]
                for a, b in zip(pts, pts[1:]):
                    bord += zigzag(*a, *b, 5, 0.5, alea)[1:]
                remplir(
                    trace(*bord),
                    degrade(
                        pts[0][0], 0, pts[-1][0], 0, "#8E6E82", "#4E4066", "#362E56"
                    ),
                )
            for _ in range(nombre(120)):  # crevasses des glaciers
                x, y = alea.uniform(30, 102), alea.uniform(30, 62)
                courbe(
                    x,
                    y,
                    x + 1.2,
                    y + 0.6,
                    x + 2.4,
                    y,
                    rgba(alea.choice(("#5E8EDA", "#FFFFFF")), 150),
                    0.26,
                )
            # Lave
            for pts, w in (
                (((69.2, 12), (68.4, 17), (70.2, 21), (68.6, 27), (70.0, 33)), 0.95),
                (((69.6, 12), (71.4, 17), (73.0, 22), (72.6, 26)), 0.7),
                (((68.6, 13), (66.4, 18), (65.4, 23)), 0.6),
            ):
                axe = lisser(pts, 8)
                for k, c, a in (
                    (3.4, "#FF7E3E", 70),
                    (1.8, "#F2461E", 220),
                    (0.9, "#FFB23E", 255),
                    (0.36, "#FFF6B2", 255),
                ):
                    remplir(
                        ruban(axe, (0.7 * w * k, w * k, 0.8 * w * k, 0.1)), rgba(c, a)
                    )
        ovale(69.2, 12.2, 1.6, 0.6, "#FFE27E")
        for _ in range(nombre(26)):  # projections
            t, d = math.radians(alea.uniform(-150, -30)), alea.uniform(1, 6)
            ovale(
                69.2 + d * math.cos(t),
                11.8 + d * math.sin(t),
                0.24,
                0.24,
                alea.choice(("#FFD25E", "#FF7E2E")),
            )
        x = 10.6
        while x < 102:  # front de glace dans la mer
            l, h = alea.uniform(1.2, 3.4), alea.uniform(1.0, 3.4) * min(1, (x - 6) / 16)
            falaise = trace(
                (x, 64.2),
                (x, 63.6 - h),
                (x + 0.55 * l, 63.2 - h - alea.uniform(0, 0.7)),
                (x + l + 0.1, 63.6 - 0.86 * h),
                (x + l + 0.1, 64.2),
            )
            remplir(
                falaise, degrade(0, 63.2 - h, 0, 64.2, "#FFFFFF", "#B2DCF8", "#5EA8E2")
            )
            ligne(x + l, 63.6 - 0.8 * h, x + l, 64.0, rgba("#4E8ED2", 190), 0.24)
            x += l
        trait(trace((10, 64.4), (102, 64.4), ferme=False), rgba("#FFFFFF", 220), 0.5)

    # 1.4 -- Plage de sable noir -----------------------------------------------

    def plage():
        alea = random.Random(9)
        sol = trace(
            (-2, 98), (-2, 72.6), (16, 68.6, 34, 69.4), (60, 70.4, 102, 63.4), (102, 98)
        )
        trait(
            trace((-2, 72.0), (16, 67.8, 34, 68.6), (60, 69.6, 102, 62.8), ferme=False),
            rgba("#FFFFFF", 235),
            1.6,
        )
        remplir(sol, degrade(0, 65, 0, 95, "#8E7A92", "#5A4E6E", "#3A3450"))
        with decoupe(sol):
            for x0, x1, y in (
                (-2, 24, 72.6),
                (20, 56, 70.8),
                (52, 102, 67.6),
            ):  # écume qui se retire
                courbe(
                    x0,
                    y + 0.4,
                    (x0 + x1) / 2,
                    y + 2.4,
                    x1,
                    y - 0.8,
                    rgba("#FFF2EA", 170),
                    0.6,
                )
            for _ in range(nombre(260)):
                y = 69 + 26 * alea.random() ** 0.8
                r = 0.2 + 0.034 * (y - 66)
                ovale(
                    alea.uniform(-1, 101),
                    y,
                    r,
                    0.6 * r,
                    rgba(alea.choice(("#C2AEBE", "#2A2644", "#7E6E8E")), 190),
                )
            for x, y, l in (
                (30, 76, 8),
                (6, 78, 7),
                (49, 79.4, 6),
                (24, 93.6, 9),
                (50, 94, 7),
            ):  # coussins d'azorelle
                halo(x, y + 0.8, 1.2 * l, 1.6, "#1E1A3A", 150)
                remplir(
                    trace(
                        (x - l, y + 0.8),
                        (x - 0.8 * l, y - 2.8, x, y - 2.9),
                        (x + 0.8 * l, y - 2.8, x + l, y + 0.8),
                    ),
                    degrade(x - l, 0, x + l, 0, "#D8D26E", "#7EAE4E", "#3E7E52"),
                )
                for _ in range(nombre(8 * l)):
                    t = alea.uniform(-0.85, 0.85)
                    ovale(
                        x + l * t,
                        y + 0.5 - 2.7 * (1 - t * t) * alea.random(),
                        0.42,
                        0.3,
                        alea.choice(("#E8EA8E", "#5E9E4A", "#A8CE5E")),
                    )

    def colonie():
        """Manchots royaux et gorfous au bord de l'eau."""
        alea = random.Random(77)
        places = sorted(
            (69.8 + 5.4 * alea.random(), alea.uniform(3, 52))
            for _ in range(34 if detail else 22)
        )
        for y, x in places:
            e = 0.16 + 0.022 * (y - 69)
            s = alea.choice((-1, 1))
            with repere(x, y, 1.6 * e, 0, s):
                halo(0, 0.2, 3.6, 0.8, "#1E1A3A", 150)
                remplir(
                    trace(
                        (-2.2, 0),
                        (-3.4, -7, -1.0, -11.4),
                        (1.0, -12.0),
                        (3.2, -7, 1.9, 0),
                    ),
                    "#262A4A",
                )
                remplir(
                    trace((-0.4, -0.2), (-1.2, -6, 0.6, -10.0), (2.8, -7, 1.7, -0.2)),
                    "#FFF6EA",
                )
                ovale(0.2, -12.2, 1.7, 1.8, "#1E1E36")
                remplir(trace((1.6, -13.0), (4.0, -12.2), (1.6, -11.8)), "#E2603E")
                ovale(-0.4, -11.4, 0.9, 0.7, "#FFB23E")

    # 1.5 -- Gorfous macaronis -------------------------------------------------

    def gorfou(x, y, e, sens, ailes=0.0, pieds=True):
        noir, nuit, blanc = "#20223E", "#3E4A7E", "#FFFDF6"
        with repere(x, y, e, 0, sens):
            if pieds:
                halo(0, 0.3, 6.4, 1.0, "#161230", 200)
                remplir(trace((-3.2, -2.0), (-5.6, 0.6), (-2.6, -0.4)), noir)
                for px in (-1.7, 1.9):
                    for d in (-0.9, 0, 0.9):
                        remplir(
                            trace(
                                (px - 0.4, -1.0),
                                (px + 1.2 * d - 0.3, 0.7),
                                (px + 1.2 * d + 0.5, 0.7),
                                (px + 0.5, -1.0),
                            ),
                            "#FF9EA2",
                        )
            for s in (-1, 1):  # ailerons
                with repere(3.6 * s, -11.6, 1, (-s) * (16 + ailes)):
                    remplir(
                        trace(
                            (-0.9, -0.6),
                            (-1.6 + 0.4 * s, 4, -0.8 + 0.6 * s, 8.4),
                            (0.4 * s, 9.4, 0.8 + 0.6 * s, 8.2),
                            (1.8 + 0.4 * s, 4, 0.9, -0.6),
                        ),
                        degrade(-1.4, 0, 1.4, 0, nuit, noir),
                    )
                    courbe(1.1 * s, 0.4, 1.7 * s, 4, 1.2 * s, 8.2, "#FFFFFF", 0.26)
            corps = trace(
                (-3.0, -0.6),
                (-5.6, -5, -4.4, -10.4),
                (-3.6, -14.6, -1.8, -15.6),
                (1.8, -15.6),
                (3.8, -14.6, 4.6, -10.4),
                (5.8, -5, 3.2, -0.6),
                (0, 0.4, -3.0, -0.6),
            )
            remplir(corps, degrade(-5, 0, 5, 0, nuit, noir))
            remplir(
                trace(
                    (-2.4, -0.8),
                    (-4.4, -5, -3.4, -10),
                    (-2.8, -13.0, 0.2, -13.6),
                    (3.4, -13.0, 3.9, -10),
                    (4.9, -5, 2.8, -0.8),
                    (0.2, 0.1, -2.4, -0.8),
                ),
                degrade(-4, 0, 5, 0, "#D8DCF2", blanc, blanc),
            )
            remplir(
                trace(
                    (-3.0, -14.0),
                    (-3.6, -20.6, 0.4, -20.8),
                    (4.4, -20.6, 3.8, -14.4),
                    (2.4, -12.6, 0.4, -13.0),
                    (-1.8, -12.6, -3.0, -14.0),
                ),
                degrade(-3, 0, 4, 0, nuit, noir),
            )
            # Aigrettes d'or
            for k, (dx, dy) in enumerate(
                ((-5.4, -0.6), (-6.2, 0.8), (-6.0, 2.4), (-5.0, 3.6), (-4.2, 1.6))
            ):
                c = ("#FFC21E", "#FFE25E", "#FF9E1E", "#FFD23E", "#FFF2A2")[k]
                courbe(1.6, -19.4, -1.4, -20.4 + 0.3 * k, 1.0 + dx, -18.6 + dy, c, 0.62)
            for k in range(4):
                courbe(
                    1.4,
                    -19.6,
                    3.0 + 0.4 * k,
                    -20.6 + 0.4 * k,
                    4.4 + 0.3 * k,
                    -18.8 + 0.7 * k,
                    ("#FFC21E", "#FFE25E")[k % 2],
                    0.5,
                )
            oeil(1.5, -17.2, 0.9, "#E2402E", "#3A1420")
            remplir(
                trace((2.8, -18.0), (5.2, -18.4, 6.8, -16.0), (5.4, -16.2, 3.0, -15.0)),
                degrade(0, -18.4, 0, -15, "#FF8E5E", "#B23A2E"),
            )
            courbe(3.0, -16.4, 5.0, -16.8, 6.6, -16.1, "#7E2226", 0.2)
            courbe(2.8, -15.0, 2.6, -15.6, 2.9, -16.8, "#FFAEAE", 0.4)

    def marmite(x, y, e):
        """Chaudron à graisse des phoquiers, avec son locataire."""
        gorfou(x + 0.4, y - 5.2 * e, 0.86 * e, 1, 46, False)
        with repere(x, y, e):
            halo(0, 0.4, 11, 1.6, "#161230", 200)
            remplir(
                trace(
                    (-8.0, -9.6),
                    (-9.0, -1.6, -4.0, 0.4),
                    (4.0, 0.4),
                    (9.0, -1.6, 8.0, -9.6),
                    (0, -7.4, -8.0, -9.6),
                ),
                degrade(-8, 0, 8, 0, "#E29262", "#A2563E", "#4E2A3A"),
            )
            alea = random.Random(6)
            for _ in range(nombre(50)):
                t = alea.uniform(-1, 1)
                ovale(
                    6.8 * t,
                    alea.uniform(-7.4, -0.6),
                    alea.uniform(0.3, 0.9),
                    0.36,
                    rgba(alea.choice(("#FFB87E", "#5E2E36", "#C2724A")), 120),
                )
            courbe(-8.6, -9.6, 0, -7.0, 8.6, -9.6, "#F2AE7E", 1.0)
            courbe(-8.6, -9.0, 0, -6.4, 8.6, -9.0, "#6E3638", 0.4)
            for s in (-1, 1):
                courbe(7.9 * s, -7.0, 10.6 * s, -6.4, 7.8 * s, -4.2, "#6E3A3E", 0.8)
        herbes(
            30,
            (x - 9, y - 1.0, x + 9, y + 1.6),
            3.4,
            ("#A8CE5E", "#5E9E4A", "#E2DE8E"),
            random.Random(4),
            0.3,
        )

    # 1.6 -- Éléphant de mer ---------------------------------------------------

    def elephant_de_mer(x, y, e):
        clair, moyen, sombre = "#F2BE9E", "#A87264", "#54384E"
        alea = random.Random(18)
        with repere(x, y, e):
            halo(6, 0.6, 32, 2.6, "#120E2A", 210)
            # Queue et corps
            corps = trace(
                (-14, 0.6),
                (-19.6, -6, -18.0, -15),
                (-17.6, -20, -15.0, -24.0),
                (-7, -35.6),
                (-3.4, -34.4, -1.6, -29.6),
                (2.0, -23.6, 11, -22.4),
                (23, -21.4, 30, -12),
                (34, -6, 38, 0.8),
            )
            remplir(corps, degrade(-19, -20, 30, 0, clair, "#C28E7C", moyen, sombre))
            with decoupe(corps):
                halo(14, 2, 26, 8, "#3E2644", 150)
                halo(8, -21, 15, 4.4, "#FFD8BE", 120)
                for k in range(11):  # plis du cou et des flancs
                    t = k / 10
                    px, py = -3.6 + 15 * t, -31.6 + 9.4 * min(1, 1.7 * t)
                    courbe(
                        px,
                        py,
                        px - 7.6 + 2 * t,
                        py + 7.6,
                        px - 11.4 + 9 * t,
                        py + 17.0 - 1.0 * t,
                        rgba("#5E3A4A", 175),
                        0.5,
                    )
                    courbe(
                        px + 0.7,
                        py + 0.2,
                        px - 6.8 + 2 * t,
                        py + 7.8,
                        px - 10.6 + 9 * t,
                        py + 17.0 - 1.0 * t,
                        rgba("#FFD2B2", 100),
                        0.4,
                    )
                for _ in range(nombre(46)):  # cicatrices de combat
                    px, py = alea.uniform(-17, -4), alea.uniform(-24, -2)
                    ligne(
                        px,
                        py,
                        px + alea.uniform(-1.2, 1.2),
                        py + alea.uniform(0.8, 2.6),
                        rgba(alea.choice(("#FFE2CE", "#D88E7E")), 190),
                        0.3,
                    )
                for _ in range(nombre(120)):
                    px, py = alea.uniform(-16, 34), alea.uniform(-26, 0)
                    ligne(px, py, px + 1.1, py + 0.4, rgba("#3E2A3E", 70), 0.2)
            # Nageoire avant
            remplir(
                trace(
                    (-6, -9.6),
                    (0.8, -8, 1.6, -3),
                    (3.6, 0.4, 0.4, 1.2),
                    (-6, 1.8, -9.4, 0.4),
                    (-8.6, -4, -6, -9.6),
                ),
                degrade(-9, 0, 3, 0, "#C28E7C", "#7E5458", "#54384E"),
            )
            for k in range(5):
                ligne(-7.6 + 1.9 * k, -0.6, -8.0 + 2.0 * k, 1.0, "#2A1C30", 0.4)
            # Gueule béante
            remplir(
                trace(
                    (-13.4, -28.0),
                    (-17.4, -35.0),
                    (-23.0, -34.4),
                    (-24.4, -29.8),
                    (-23.2, -24.6),
                    (-20.4, -22.4),
                    (-15.0, -23.6),
                ),
                degrade(-24, 0, -13, 0, "#FF9E9E", "#D2486A", "#6E1838"),
            )
            remplir(
                trace(
                    (-14.4, -27.0),
                    (-18.6, -28.0, -22.2, -25.0),
                    (-20.6, -23.0, -15.6, -24.0),
                ),
                "#FF8E9A",
            )
            # Mâchoire inférieure
            remplir(
                trace(
                    (-12.6, -28.0),
                    (-14.8, -25.0, -18.6, -24.4),
                    (-21.6, -24.4, -23.6, -26.0),
                    (-25.2, -24.4, -23.8, -22.4),
                    (-20.6, -19.0, -15.4, -18.6),
                    (-10, -20, -9.4, -26),
                ),
                degrade(-24, 0, -10, 0, clair, "#C28E7C"),
            )
            for px, py in ((-22.8, -25.4), (-20.0, -24.4)):
                remplir(
                    trace(
                        (px - 0.6, py + 0.3), (px - 0.1, py - 2.3), (px + 0.6, py + 0.3)
                    ),
                    "#FFFBE8",
                )
            # Crâne et trompe
            tete = trace(
                (-3.0, -30.0),
                (-3.8, -37.6, -10.4, -39.4),
                (-14.2, -40.2, -16.4, -43.0),
                (-20.6, -47.0, -25.0, -43.6),
                (-29.6, -40.0, -28.2, -35.0),
                (-27.2, -31.0, -24.2, -31.4),
                (-22.0, -32.0, -21.0, -34.4),
                (-18.8, -34.6, -16.8, -32.6),
                (-14.0, -29.8, -12.4, -26.6),
                (-6.6, -25.0, -3.0, -30.0),
            )
            remplir(tete, degrade(-28, -40, -3, -30, "#FFD2B2", "#D29E88", "#A87264"))
            with decoupe(tete):
                halo(-23, -33, 7, 3.4, "#7E4452", 130)
                halo(-23.6, -42.6, 4.6, 2.6, "#FFF2E2", 170)
                for k in range(4):  # bourrelets de la trompe
                    courbe(
                        -17.4 - 1.9 * k,
                        -43.4 - 0.6 * (k % 2),
                        -19.0 - 1.9 * k,
                        -39.4,
                        -18.2 - 1.8 * k,
                        -35.4,
                        rgba("#7E4A52", 170),
                        0.42,
                    )
            ovale(-26.6, -34.6, 0.9, 1.2, "#4E2A3A")
            remplir(trace((-20.6, -34.4), (-20.0, -31.8), (-19.2, -34.3)), "#FFFBE8")
            for k in range(5):  # moustaches
                courbe(
                    -21.6 + 0.8 * k,
                    -34.0,
                    -22.6 + 1.2 * k,
                    -31.6,
                    -22.4 + 1.8 * k,
                    -30.0,
                    rgba("#3E2A36", 200),
                    0.16,
                )
            ovale(-11.4, -35.4, 1.9, 1.8, "#6E4450")
            oeil(-11.5, -35.4, 1.35, "#4E2A2E", "#120E1A")
            courbe(-13.8, -37.6, -11.4, -38.6, -9.2, -36.6, "#7E4A52", 0.5)
            for k in range(6):  # souffle
                halo(
                    -27.6 - 1.6 * k,
                    -27.6 - 0.7 * k,
                    2.2 + 0.7 * k,
                    1.5 + 0.4 * k,
                    "#FFF2EA",
                    120 - 10 * k,
                )

    def bebe_phoque(x, y, e, sens):
        with repere(x, y, e, 0, sens):
            halo(0, 0.4, 11, 1.3, "#120E2A", 190)
            remplir(
                trace((9, -2.0), (13.4, -4.4), (12.6, -1.6), (13.6, 0.6), (9, 0.2)),
                "#4E3E5A",
            )
            remplir(
                trace(
                    (-6.4, 0.4),
                    (-9.4, -8.0, -4.6, -8.4),
                    (1, -8.2, 5, -5.2),
                    (9, -3.4, 10.4, -1.4),
                    (10, 0.6, 7, 0.6),
                ),
                degrade(0, -8, 0, 0, "#B8A2B2", "#7E6A82", "#4E3E5A"),
            )
            remplir(
                trace((-2.4, -2.6), (-0.6, 0.8), (3.2, 0.8), (1.2, -2.4)), "#5E4C66"
            )
            ovale(-6.2, -7.2, 4.0, 3.7, degrade(-10, 0, -2, 0, "#C8B2BE", "#7E6A82"))
            ovale(-7.6, -5.8, 1.9, 1.35, "#E2D0D2")
            ovale(-7.8, -6.6, 0.62, 0.42, "#1E1626")
            for s in (-1, 1):
                oeil(-7.5 + 2.1 * s, -8.0, 0.95, "#2E1E2A", "#120E1A")
                for k in range(3):
                    courbe(
                        -7.6 + 0.9 * s,
                        -5.8,
                        -7.6 + 2.2 * s,
                        -5.8 + 0.3 * k,
                        -7.6 + 3.2 * s,
                        -5.4 + 0.6 * k,
                        rgba("#FFFFFF", 190),
                        0.12,
                    )

    # 1.7 -- Grand albatros ----------------------------------------------------

    def albatros(x, y, e, angle):
        noir = "#262A46"
        with repere(x, y, e, angle):
            for s, l in ((1, 21.0), (-1, 24.0)):
                aile = trace(
                    (0.8 * s, -1.5),
                    (0.22 * l * s, -4.8, 0.42 * l * s, -4.6),
                    (0.75 * l * s, -3.8, l * s, 2.4),
                    (0.72 * l * s, -0.8, 0.45 * l * s, -0.6),
                    (0.2 * l * s, -0.4, 1.4 * s, 2.6),
                )
                remplir(aile, degrade(0, -4.8, 0, 2, "#FFFFFF", "#F2E2E8", "#B2AED2"))
                with decoupe(aile):
                    remplir(
                        trace(
                            (0.66 * l * s, -6),
                            (0.78 * l * s, 4),
                            (1.1 * l * s, 6),
                            (1.1 * l * s, -6),
                        ),
                        degrade(0.64 * l * s, 0, l * s, 0, "#4E5682", noir),
                    )
                    courbe(
                        1.6 * s, 2.9, 0.4 * l * s, -0.9, 0.78 * l * s, -0.4, noir, 0.9
                    )
                    for k in range(9):
                        px = (0.12 + 0.068 * k) * l * s
                        ligne(px, -2.4, px + 0.4 * s, 1.4, rgba("#6E72A8", 130), 0.2)
            remplir(
                trace((-2.4, 0.8), (-4.4, 5.2), (0.4, 4.6), (1.4, 1.2)),
                degrade(0, 1, 0, 5, "#F2EAF2", "#8E8EB8"),
            )
            remplir(
                trace(
                    (-2.6, 0.2),
                    (-2.2, -3.0, 1.0, -2.9),
                    (4.2, -2.6, 4.0, 0.4),
                    (3.2, 3.6, -0.4, 3.6),
                    (-2.4, 2.8, -2.6, 0.2),
                ),
                degrade(-2, -2, 3, 3, "#FFFFFF", "#E2D8EA"),
            )
            ovale(3.6, -1.0, 2.1, 1.85, degrade(2, -2, 5, 1, "#FFFFFF", "#EADFEA"))
            remplir(
                trace(
                    (5.0, -2.0),
                    (7.6, -1.9, 9.0, -0.2),
                    (9.2, 0.9, 8.4, 1.0),
                    (7.4, -0.2, 5.2, 0.2),
                ),
                degrade(5, 0, 9, 0, "#FFC2B2", "#F28E8E"),
            )
            ovale(4.2, -1.4, 0.4, 0.42, "#120E1A")

    # 1.8 -- Frise et drapeau --------------------------------------------------

    def frise():
        """La colonie en marche entre glaciers et cônes de lave."""
        remplir(rect(-1, 94.0, 102, 8), degrade(0, 94, 0, 100, "#1A2A6E", "#2E4E9E"))
        remplir(rect(-1, 94.0, 102, 0.5), "#FFB23E")
        remplir(rect(-1, 99.4, 102, 1), "#F2FAFF")
        p = 11.4
        for k in range(10):
            x = 0.4 + p * k
            remplir(trace((x - 2.8, 99.4), (x, 95.2), (x + 2.8, 99.4)), "#8EC2EE")
            remplir(trace((x, 95.2), (x + 2.8, 99.4), (x + 0.3, 99.4)), "#5E8ED2")
            remplir(
                trace(
                    (x - 0.95, 96.6),
                    (x, 95.2),
                    (x + 0.95, 96.6),
                    (x + 0.4, 96.3),
                    (x + 0.1, 97.6),
                    (x - 0.3, 96.4),
                ),
                "#FF6E2E",
            )
            for j in range(3):
                px = x + 3.8 + 1.9 * j
                remplir(
                    trace(
                        (px - 0.62, 99.2),
                        (px - 0.9, 97.0, px, 96.4),
                        (px + 0.9, 97.0, px + 0.62, 99.2),
                    ),
                    "#10143A",
                )
                remplir(
                    trace(
                        (px - 0.1, 99.1),
                        (px - 0.3, 97.6, px + 0.3, 97.2),
                        (px + 0.75, 97.8, px + 0.5, 99.1),
                    ),
                    "#FFFFFF",
                )
                ovale(px, 96.3, 0.52, 0.56, "#10143A")
                remplir(
                    trace((px + 0.4, 96.0), (px + 1.0, 96.4), (px + 0.4, 96.6)),
                    "#FF8E3E",
                )
                courbe(px + 0.2, 95.9, px - 0.4, 95.6, px - 0.9, 96.1, "#FFD23E", 0.3)

    def drapeau():
        l, h = 22.0, 11.0
        with cadre_drapeau(l, h):
            remplir(rect(0, 0, l, h), "#00008B")
            union_jack(l / 2, h / 2, "#00008B", "#FF0000")
            remplir(etoile(l / 4, 0.75 * h, 0.15 * h, 4 / 9, 7), "#FFFFFF")
            for fx, fy in (
                (3 / 4, 5 / 6),
                (5 / 8, 7 / 16),
                (3 / 4, 1 / 6),
                (31 / 36, 89 / 240),
            ):
                remplir(etoile(fx * l, fy * h, h / 14, 4 / 9, 7), "#FFFFFF")
            remplir(etoile(0.8 * l, 13 / 24 * h, h / 24), "#FFFFFF")

    # 1.9 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        ocean()
        panache()
        big_ben()
        with repere(-19.4, 7.4, 1.0):
            iceberg()
        plage()
        colonie()
        albatros(33.0, 25.6, 0.96, -9)
        elephant_de_mer(70.0, 92.4, 0.92)
        marmite(10.6, 90.8, 0.92)
        gorfou(26.6, 91.0, 1.0, 1, 0)
        gorfou(37.6, 92.0, 0.92, -1, 34)
        bebe_phoque(51.8, 93.4, 0.62, 1)
        frise()
        assombrir_bords("#160E3E", 80)
        drapeau()
    finally:
        painter.restore()
