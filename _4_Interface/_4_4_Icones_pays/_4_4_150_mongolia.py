################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.150 – Mongolie                                                           #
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


def draw_mongolia_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    Sous le grand ciel bleu de Mongolie, un joueur de morin khuur, la vièle à tête de
    cheval, charme un cheval de Przewalski, réintroduit dans la steppe depuis les années
    1990. Au loin, l'Altaï, un campement de yourtes, un ovoo et la statue d'acier de
    Gengis Khan, haute de 40 mètres. Sous l'herbe, le grès du Gobi garde les « dinosaures
    combattants » découverts en 1971 : un Vélociraptor et un Protocératops figés en
    pleine lutte, à côté d'un nid d'œufs fossiles.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (50, 15)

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

    def croissant(x, y, r, dx, dy, r2, couleur):
        """Disque de rayon r, échancré par un disque de rayon r2 décalé de (dx, dy)."""
        with repere(x, y, r / 100):  # grande échelle : contours nets
            plein, creux = QPainterPath(), QPainterPath()
            plein.addEllipse(QPointF(0, 0), 100, 100)
            creux.addEllipse(
                QPointF(dx * 100 / r, dy * 100 / r), r2 * 100 / r, r2 * 100 / r
            )
            remplir(plein.subtracted(creux), couleur)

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

    def brume(y, h, couleur, alpha):
        """Voile horizontal, plus dense en bas."""
        painter.fillRect(
            QRectF(-1, y, 102, h),
            degrade(0, y, 0, y + h, rgba(couleur, 0), rgba(couleur, alpha)),
        )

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

    # 1.2 -- Grand ciel bleu et Altaï ------------------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 62),
            degrade(0, 0, 0, 54, "#0A4EB2", "#1E7ED8", "#4EB2F2", "#A2E2FA", "#FFF2CE"),
        )
        x, y = SOLEIL
        halo(x, y, 40, 34, "#FFF6C2", 170)
        rayons(x, y, 22, 82, "#FFFFFF", 30)
        halo(x, y, 14, 14, "#FFF8CE", 240)
        ovale(x, y, 4.8, 4.8, radial(x, y, 4.8, "#FFFFFF", "#FFFBDC", "#FFE27E"))
        alea = random.Random(12)
        for px, py, l, h in (
            (33, 26, 8, 4.6),
            (68, 23, 9, 5.2),
            (92, 13, 11, 6.2),
            (8, 33, 9, 4.4),
        ):
            nuage(px, py, l, h, "#FFFFFF", "#FFF6E2", "#9EC6EE", alea)

    def altai():
        alea = random.Random(4374)
        montagne(
            [
                (-6, 45),
                (2, 38.6),
                (9, 42.4),
                (17, 33.6),
                (25, 41.0),
                (32, 36.4),
                (40, 43.0),
                (48, 39.6),
                (56, 45),
                (64, 42.4),
                (74, 46),
            ],
            52,
            "#8EA8DC",
            "#5470B4",
            alea,
            ("#FFFFFF", "#A8C6F2"),
            41.4,
            0.9,
        )
        brume(43, 9, "#DCF2FF", 190)

    def dunes():
        """Khongoryn Els, les dunes qui chantent."""
        for pts, c1, c2 in (
            (
                [
                    (52, 53),
                    (60, 47.6),
                    (66, 50.0),
                    (73, 45.8),
                    (80, 49.4),
                    (90, 46.4),
                    (103, 49.0),
                ],
                "#FFDC94",
                "#EAA85E",
            ),
            (
                [
                    (44, 54.6),
                    (56, 51.0),
                    (64, 52.8),
                    (76, 50.0),
                    (88, 52.4),
                    (103, 50.2),
                ],
                "#FFE8AE",
                "#F2BC6E",
            ),
        ):
            crete = lisser(pts, 8)
            remplir(trace(*crete, (103, 60), (40, 60)), degrade(0, 46, 0, 58, c1, c2))
            for (xa, ya), (xb, yb) in zip(pts[1::2], pts[2::2]):  # versants à l'ombre
                remplir(
                    trace(
                        (xa, ya),
                        (xa + 1.0, ya + 3, xa - 0.6, ya + 6.0),
                        (xb + 2, yb + 5.0),
                        (xb, yb),
                        (0.5 * (xa + xb), 0.5 * (ya + yb) - 0.2, xa, ya),
                    ),
                    rgba("#C27A4A", 120),
                )

    def steppe():
        alea = random.Random(21)
        remplir(
            trace(
                (-2, 74),
                (-2, 51.4),
                (12, 49.4, 26, 51.0),
                (44, 53.4, 60, 53.8),
                (82, 54.0, 103, 52.0),
                (103, 74),
            ),
            degrade(0, 50, 0, 72, "#C2DC7E", "#86BE56", "#4E9A46", "#2E7A42"),
        )
        for x, y, rx, ry, c in (
            (26, 57, 24, 1.8, "#F2F2A2"),
            (72, 60, 26, 2.0, "#D8EE8E"),
            (44, 65, 30, 2.4, "#A2D862"),
        ):
            halo(x, y, rx, ry, c, 190)
        herbes(
            300,
            (-1, 55, 101, 72),
            2.2,
            ("#3E8E42", "#A8D862", "#66AE4A", "#D8E886"),
            alea,
            0.4,
        )

    # 1.3 -- Statue, yourtes et ovoo -------------------------------------------

    CHEVAL = trace(
        (-17.0, -38.2),
        (-20.4, -36.6, -24.0, -31.0),
        (-26.6, -27.6, -28.0, -25.4),
        (-29.0, -23.4, -27.4, -22.0),
        (-25.6, -21.0, -24.0, -22.2),
        (-21.8, -23.4, -19.6, -25.4),
        (-17.2, -26.6, -16.0, -27.8),
        (-15.4, -24.0, -15.4, -20.4),
        (-15.4, -16.0, -12.0, -13.8),
        (-8, -12.8, -4, -12.0),
        (2, -10.6, 8, -12.2),
        (13, -13.0, 17, -11.0),
        (20.0, -15.6, 20.4, -20.6),
        (20.6, -25.6, 16.8, -27.4),
        (12.4, -29.8, 6.4, -28.0),
        (0, -26.6, -5.4, -28.8),
        (-9.6, -33.2, -12.4, -37.0),
        (-14.6, -39.2, -17.0, -38.2),
    )

    def jambe_avant(d=0.0, bas=0.0):
        return trace(
            (d - 13.8, -18.6),
            (d - 13.8, -12.6, d - 12.0, -9.6),
            (d - 12.1, -7.8, d - 11.4, -6.6),
            (d - 11.3, -4, d - 11.8, bas - 2.4),
            (d - 12.6, bas - 1.4),
            (d - 9.0, bas - 1.4),
            (d - 8.6, bas - 3.4, d - 8.9, -6.4),
            (d - 8.0, -7.8, d - 8.4, -9.6),
            (d - 6.4, -13, d - 5.4, -18.6),
        )

    def jambe_arriere(d=0.0, bas=0.0):
        return trace(
            (d + 8.0, -19),
            (d + 9.0, -13.6, d + 12.6, -11.4),
            (d + 14.8, -9.8, d + 15.4, -8.4),
            (d + 15.4, -5, d + 14.4, bas - 2.4),
            (d + 13.6, bas - 1.4),
            (d + 17.2, bas - 1.4),
            (d + 17.8, -4, d + 18.2, -7.6),
            (d + 19.3, -9.0, d + 19.0, -10.8),
            (d + 20.5, -15, d + 20.4, -20),
        )

    def sabot(x, y, c):
        remplir(
            trace(
                (x - 1.7, y - 1.6),
                (x + 1.7, y - 1.6),
                (x + 2.1, y + 0.3),
                (x - 2.5, y + 0.3),
            ),
            c,
        )

    def statue(x, y, e):
        """Gengis Khan à cheval, 40 m d'acier inoxydable, tourné vers l'est."""
        blanc, acier, ombre, nuit = "#FFFFFF", "#C2D0E2", "#7A8CB4", "#4A5A8E"
        metal = degrade(-20, -44, 16, 0, blanc, acier, ombre, acier, nuit)
        with repere(x, y, e):
            halo(2, 0.8, 26, 2.4, "#1E5E3E", 170)
            # Socle circulaire aux 36 colonnes
            remplir(
                trace((-21, 0), (-20, -2.2), (20, -2.2), (21, 0)),
                degrade(-20, 0, 20, 0, "#FFFFFF", "#D8D2D8", "#8E8EB2"),
            )
            remplir(
                rect(-17, -10.0, 34, 8.0),
                degrade(-17, 0, 17, 0, "#E2DCE2", "#B2AEC6", "#6E72A2"),
            )
            for k in range(13):
                px = 16 * math.sin(math.radians(-78 + 13 * k))
                remplir(rect(px - 0.9, -8.8, 1.3, 6.6), "#4E5688")
                remplir(
                    rect(px + 0.4, -9.4, 0.8, 7.4), "#FFFFFF" if px < 6 else "#C2C2DA"
                )
            remplir(
                trace(
                    (-18.6, -11.4),
                    (0, -12.6, 18.6, -11.4),
                    (18.6, -9.6),
                    (0, -10.6, -18.6, -9.6),
                ),
                degrade(-18, 0, 18, 0, "#FFFFFF", "#D8D6E2", "#8E92BA"),
            )
            ovale(0, -11.8, 13.0, 1.5, "#E8E6F2")
            with repere(0.6, -11.4, 0.92, 0, -1):
                for f in (jambe_avant(3.6), jambe_arriere(-3.6)):
                    remplir(f, nuit)
                remplir(
                    trace(
                        (19.0, -26.2),
                        (24.6, -24.0, 23.8, -14.0),
                        (23.6, -8, 21.4, -5),
                        (20.4, -12, 18.6, -20),
                    ),
                    degrade(18, 0, 25, 0, ombre, acier),
                )
                remplir(CHEVAL, metal)
                for f in (jambe_avant(), jambe_arriere()):
                    remplir(
                        f, degrade(0, -18, 0, 0, rgba(acier, 0), acier, blanc, ombre)
                    )
                for px in (-10.2, -6.6, 11.6, 15.6):
                    sabot(px, 0, ombre)
                with decoupe(CHEVAL):
                    for k in range(6):
                        courbe(
                            -26 + 9 * k,
                            -40,
                            -20 + 9 * k,
                            -26,
                            -24 + 9 * k,
                            -10,
                            rgba(blanc if k % 2 else nuit, 100),
                            0.8,
                        )
                for k in range(11):  # crinière
                    t = k / 10
                    remplir(
                        trace(
                            (-15.6 + 9.4 * t, -38.8 + 9.6 * t),
                            (-14.2 + 9.8 * t, -37.6 + 9.8 * t),
                            (-14.0 + 9 * t, -32.4 + 9.0 * t),
                        ),
                        rgba(nuit if k % 2 else blanc, 210),
                    )
                remplir(trace((-17.4, -37.6), (-17.8, -41.4), (-15.0, -38.6)), acier)
                ovale(-20.6, -32.6, 0.6, 0.5, nuit)
                for a, b in (
                    ((-18.6, -36.8), (-19.6, -26.0)),
                    ((-25.6, -28.6), (-23.2, -22.6)),
                    ((-22.6, -25.4), (-7.6, -30.0)),
                ):
                    ligne(*a, *b, nuit, 0.5)
                # Cavalier
                remplir(
                    trace(
                        (-4.6, -29.6),
                        (-6.4, -22, -4.8, -14.6),
                        (-8.4, -13.4),
                        (-7.8, -11.6),
                        (-1.6, -11.8),
                        (0.6, -20, 3.6, -26.4),
                    ),
                    degrade(-7, 0, 3, 0, blanc, acier, ombre),
                )
                manteau = trace(
                    (-2.6, -48.4),
                    (2.2, -49.4, 4.0, -45.4),
                    (5.6, -38, 7.6, -31.0),
                    (10.4, -25, 10.0, -20.6),
                    (4.4, -23.4, -2.0, -25.6),
                    (-6.0, -27.6, -6.4, -32.0),
                    (-6.0, -42, -2.6, -48.4),
                )
                remplir(manteau, degrade(-6, 0, 9, 0, blanc, acier, ombre, nuit))
                with decoupe(manteau):
                    for k in range(5):
                        courbe(
                            -1.6 + 1.2 * k,
                            -46,
                            0.4 + 1.6 * k,
                            -36,
                            0.6 + 2.6 * k,
                            -22,
                            rgba(nuit if k % 2 else blanc, 130),
                            0.5,
                        )
                remplir(
                    ruban(
                        lisser([(-1.4, -45.0), (-6.4, -42.0), (-10.8, -39.4)], 6),
                        (1.9, 1.5, 0.9),
                    ),
                    degrade(0, -46, 0, -38, blanc, ombre),
                )
                ligne(-13.6, -39.6, -6.6, -38.0, "#FFC83E", 0.9)  # cravache d'or
                remplir(
                    trace(
                        (-3.0, -48.4),
                        (-4.4, -46.6, -3.4, -44.0),
                        (-1.6, -45.0, 0.4, -47.0),
                        (2.2, -49.0, 1.8, -53.0),
                        (-1.0, -54.0, -3.6, -52.6),
                        (-3.8, -51.4),
                        (-4.9, -50.0),
                        (-3.7, -49.7),
                        (-3.9, -48.9),
                    ),
                    degrade(-4, 0, 2, 0, blanc, acier, ombre),
                )
                remplir(
                    trace(
                        (-3.9, -48.9),
                        (-4.6, -46.4, -3.4, -44.0),
                        (-1.4, -45.4, 0.4, -48.4),
                        (-2.0, -47.6, -3.9, -48.9),
                    ),
                    rgba(nuit, 150),
                )
                ligne(-3.3, -51.2, -2.2, -51.3, nuit, 0.44)
                remplir(
                    trace(
                        (-4.4, -51.2),
                        (-2.4, -55.6, 1.0, -55.4),
                        (3.8, -54.6, 2.9, -50.2),
                        (0, -51.8, -4.4, -51.2),
                    ),
                    degrade(-4, 0, 3, 0, "#FFFFFF", ombre, nuit),
                )

    def yourte(x, y, e, porte="#E2622E"):
        """Ger de feutre blanc, sangles bleues et porte peinte."""
        with repere(x, y, e):
            ovale(1.4, 0.3, 10.6, 1.1, rgba("#1E5E3E", 130))
            murs = trace((-8.6, 0), (-8.9, -6.0), (8.9, -6.0), (8.6, 0))
            remplir(murs, degrade(-9, 0, 9, 0, "#FFFFFF", "#FFF2E2", "#B8B2D2"))
            toit = trace(
                (-9.7, -5.6),
                (-6.4, -10.0, -2.2, -11.8),
                (2.2, -11.8),
                (6.4, -10.0, 9.7, -5.6),
                (0, -4.6, -9.7, -5.6),
            )
            remplir(toit, degrade(-9, 0, 9, 0, "#FFFFFF", "#FFF0DC", "#A8A6CE"))
            with decoupe(toit):
                for k in range(-5, 6):
                    courbe(
                        0.4 * k,
                        -12,
                        1.2 * k,
                        -9.4,
                        1.95 * k,
                        -4.8,
                        rgba("#7E8AC2", 150),
                        0.2,
                    )
                courbe(-9.9, -7.0, 0, -5.8, 9.9, -7.0, "#1E6EC8", 0.6)
            for yy in (-3.9, -1.6):
                ligne(-8.8, yy, 8.8, yy, "#1E6EC8", 0.36)
            remplir(rect(-1.9, -5.7, 3.8, 5.8), "#FFC83E")
            remplir(rect(-1.5, -5.2, 3.0, 5.3), porte)
            ligne(0, -5.2, 0, 0, "#8E2A2E", 0.24)
            for s in (-0.75, 0.75):
                remplir(etoile(s, -2.8, 0.62, 0.4, 4), "#FFE28E")
            ovale(0, -11.7, 2.3, 0.5, "#C8622E")
            ligne(0.9, -11.6, 0.9, -14.6, "#3E3E5E", 0.44)

    def ovoo(x, y, e):
        """Cairn sacré et ses écharpes bleues."""
        alea = random.Random(5)
        with repere(x, y, e):
            ovale(0.6, 0.2, 6.4, 0.8, rgba("#1E5E3E", 140))
            for rang in range(5):
                for k in range(7 - rang):
                    px = (k - (6 - rang) / 2) * 1.6 + alea.uniform(-0.2, 0.2)
                    ovale(
                        px,
                        -0.6 - 1.0 * rang,
                        1.05,
                        0.76,
                        alea.choice(("#B2A8B8", "#8E86A2", "#D2C8CC", "#76708E")),
                    )
            ligne(0, -4.6, 0, -12.6, "#7E4E3A", 0.4)
            for k in range(9):
                a = -11.8 + 0.85 * k
                c = (
                    "#1E7EE2",
                    "#5EB2FF",
                    "#0E5AB8",
                    "#FFD23E",
                    "#1E7EE2",
                    "#E2402E",
                    "#5EB2FF",
                    "#1E7EE2",
                    "#38A85E",
                )[k]
                s = 1 if k % 3 else -0.6
                remplir(
                    trace(
                        (0, a),
                        (2.2 * s, a - 0.8, 4.4 * s, a + 0.8 + 0.2 * k),
                        (4.0 * s, a + 1.6 + 0.2 * k),
                        (2.0 * s, a + 0.4, 0, a + 0.8),
                    ),
                    c,
                )

    # 1.4 -- Coupe du désert de Gobi -------------------------------------------

    def sous_sol():
        """Grès rouge de Djadokhta, strates et cailloux."""
        alea = random.Random(1971)
        bord = lisser(
            [
                (-3, 70.6),
                (12, 71.4),
                (30, 70.4),
                (50, 71.6),
                (70, 70.6),
                (88, 71.6),
                (103, 70.6),
            ],
            8,
        )
        sol = trace(*bord, (103, 101), (-3, 101))
        remplir(
            sol,
            degrade(
                0, 70, 0, 94, "#5E3A2A", "#C2562E", "#E27A3E", "#C24E32", "#8E2E32"
            ),
        )
        with decoupe(sol):
            for k, (y, c, a) in enumerate(
                (
                    (74.0, "#8E3E2A", 190),
                    (77.6, "#F29A56", 150),
                    (82.4, "#A83E2C", 130),
                    (87.0, "#F2A25E", 130),
                    (90.8, "#7E2630", 150),
                )
            ):
                pts = [
                    (
                        x,
                        y
                        + 0.7 * math.sin(0.12 * x + 1.7 * k)
                        + 0.4 * math.sin(0.31 * x + k),
                    )
                    for x in range(-4, 105, 4)
                ]
                remplir(ruban(lisser(pts, 3), (0.5, 0.9, 0.6, 1.1, 0.5)), rgba(c, a))
            for _ in range(nombre(260)):  # grains
                x, y = alea.uniform(-1, 101), alea.uniform(73, 95)
                ovale(
                    x,
                    y,
                    alea.uniform(0.08, 0.26),
                    alea.uniform(0.07, 0.18),
                    rgba(
                        alea.choice(("#FFC88E", "#7E2A2A", "#FFE2B2", "#A8462E")), 170
                    ),
                )
            for _ in range(nombre(70)):  # racines
                x = alea.uniform(0, 100)
                l = alea.uniform(0.8, 2.6)
                courbe(
                    x,
                    71.6,
                    x + alea.uniform(-0.6, 0.6),
                    72 + 0.5 * l,
                    x + alea.uniform(-1, 1),
                    72 + l,
                    rgba("#F2D2A2", 150),
                    0.12,
                )
            halo(48, 83, 38, 9, "#FFCE8E", 110)
        trait(trace(*[(a, b + 0.4) for a, b in bord], ferme=False), "#2E6E3A", 1.6)
        herbes(
            330,
            (-1, 70.6, 101, 71.4),
            2.6,
            ("#2E7E3E", "#5EAE4A", "#A8DC66", "#D8EE8E"),
            alea,
            0.3,
        )

    OS, OS_CLAIR, OS_OMBRE = "#FFE8C2", "#FFFBEE", "#A8603E"

    def os_long(x1, y1, x2, y2, w):
        """Os à deux têtes arrondies."""
        d = math.hypot(x2 - x1, y2 - y1) or 1
        nx, ny = -(y2 - y1) / d * 0.6 * w, (x2 - x1) / d * 0.6 * w
        for dx, dy, c, e in ((0.16, 0.22, "#6E2428", 1.12), (0, 0, OS, 1.0)):
            ligne(x1 + dx, y1 + dy, x2 + dx, y2 + dy, c, w * e)
            for x, y in ((x1, y1), (x2, y2)):
                for s in (-1, 1):
                    ovale(
                        x + s * nx + dx, y + s * ny + dy, 0.62 * w * e, 0.62 * w * e, c
                    )
        ligne(
            x1 - 0.3 * nx,
            y1 - 0.12 * w,
            x2 - 0.3 * nx,
            y2 - 0.12 * w,
            rgba(OS_CLAIR, 230),
            0.34 * w,
        )

    def echine(points, taille_os, epine, n=5):
        """Vertèbres et leurs épines le long d'une courbe."""
        axe = lisser(points, n)
        for i in range(len(axe)):
            x, y = axe[i]
            xa, ya = axe[max(0, i - 1)]
            xb, yb = axe[min(len(axe) - 1, i + 1)]
            d = math.hypot(xb - xa, yb - ya) or 1
            nx, ny = (yb - ya) / d, -(xb - xa) / d
            t = i / (len(axe) - 1)
            r = taille_os[0] + (taille_os[1] - taille_os[0]) * t
            h = epine[0] + (epine[1] - epine[0]) * t
            ovale(x + 0.12, y + 0.2, 1.2 * r, 1.1 * r, "#6E2428")
            if h > 0.1:
                ligne(x, y, x + nx * h, y + ny * h, OS, 0.7 * r)
            ovale(x, y, r, 0.9 * r, OS)
            ovale(x - 0.2 * r, y - 0.25 * r, 0.45 * r, 0.4 * r, OS_CLAIR)
        return axe

    def crane(contour, trous, dents=()):
        with repere(0.2, 0.3):
            remplir(contour, "#6E2428")
        r = contour.boundingRect()
        remplir(
            contour,
            degrade(r.left(), r.top(), r.left(), r.bottom(), OS_CLAIR, OS, "#E2B27E"),
        )
        trait(contour, rgba(OS_OMBRE, 200), 0.14)
        for x, y, rx, ry in trous:
            ovale(x, y, rx, ry, "#7E2E2E")
        for x, y, dx, dy in dents:
            remplir(trace((x - 0.17, y), (x + 0.17, y), (x + dx, y + dy)), OS_CLAIR)

    def dinosaures():
        """Les « dinosaures combattants » de Tögrögiin Chiree."""
        # Vélociraptor, à gauche : queue raide, faucille plantée, bras pris dans le bec
        echine(
            [(3.0, 90.0), (12, 90.0), (21, 87.6), (28.4, 84.6)],
            (0.24, 0.62),
            (0.3, 1.1),
            11,
        )
        for k in range(5):
            ligne(
                8 + 3.4 * k,
                90.4 - 0.7 * k,
                15 + 3.0 * k,
                89.2 - 1.0 * k,
                rgba(OS, 190),
                0.16,
            )
        tronc = echine(
            [(28.4, 84.6), (33, 81.6), (37.4, 79.4)], (0.68, 0.6), (1.2, 1.0), 6
        )
        for k in range(7):  # côtes
            x, y = tronc[4 + k]
            trait(
                trace(
                    (x, y), (x + 1.7, y + 2.4, x + 0.5, y + 4.7 - 0.24 * k), ferme=False
                ),
                "#6E2428",
                0.5,
            )
            trait(
                trace(
                    (x, y), (x + 1.6, y + 2.3, x + 0.4, y + 4.5 - 0.24 * k), ferme=False
                ),
                OS,
                0.36,
            )
        echine(
            [(37.4, 79.4), (39.8, 77.6), (39.8, 75.4), (42.0, 74.6)],
            (0.56, 0.42),
            (0.6, 0.3),
            4,
        )
        os_long(29.0, 85.0, 34.8, 87.8, 0.94)
        os_long(34.8, 87.8, 40.6, 84.4, 0.74)
        os_long(40.6, 84.4, 45.0, 85.6, 0.56)
        for dx, dy in ((2.6, 0.9), (2.0, 1.7)):
            ligne(45.0, 85.6, 45.0 + dx, 85.6 + dy, OS, 0.38)
        remplir(
            trace((44.8, 85.8), (46.6, 82.6, 48.8, 83.0), (47.4, 83.6, 46.4, 86.0)),
            OS_CLAIR,
        )  # griffe en faucille
        os_long(29.4, 85.4, 26.4, 90.0, 0.84)
        os_long(26.4, 90.0, 32.0, 92.0, 0.66)
        os_long(32.0, 92.0, 36.0, 91.4, 0.46)
        os_long(38.0, 80.2, 41.6, 82.4, 0.62)
        os_long(41.6, 82.4, 47.2, 80.8, 0.5)
        for dx, dy in ((1.8, -0.6), (2.0, 0.2), (1.5, 0.9)):
            courbe(
                47.2, 80.8, 47.2 + dx, 80.6 + dy, 47.5 + 1.2 * dx, 81.4 + dy, OS, 0.3
            )
        crane(
            trace(
                (41.4, 74.8),
                (42.0, 72.9, 44.2, 73.1),
                (46.4, 74.0, 49.6, 74.0),
                (50.6, 74.4, 50.2, 75.3),
                (47.4, 75.9, 45.0, 76.0),
                (43.2, 76.6, 41.4, 74.8),
            ),
            (
                (43.6, 74.4, 0.62, 0.56),
                (45.6, 74.8, 0.58, 0.34),
                (47.4, 74.8, 0.5, 0.24),
            ),
            [(45.2 + 0.52 * k, 75.8 - 0.06 * k, -0.1, 0.62) for k in range(9)],
        )
        remplir(
            trace(
                (41.8, 75.8),
                (45, 77.6, 49.4, 77.2),
                (49.6, 77.8),
                (45, 78.6, 41.8, 76.8),
            ),
            OS,
        )
        for k in range(8):
            remplir(
                trace(
                    (45.2 + 0.5 * k, 77.5),
                    (45.5 + 0.5 * k, 77.5),
                    (45.3 + 0.5 * k, 76.9),
                ),
                OS_CLAIR,
            )
        # Protocératops, à droite : trapu, collerette et bec crochu
        echine(
            [(75.6, 84.8), (81.6, 86.0), (87.6, 89.4), (93.6, 91.2)],
            (0.82, 0.3),
            (1.9, 0.4),
            6,
        )
        tronc = echine(
            [(59.6, 81.4), (65, 79.6), (71, 81.0), (75.6, 84.8)],
            (0.84, 0.84),
            (1.1, 1.5),
            5,
        )
        for k in range(10):
            x, y = tronc[2 + k]
            l = 6.6 - 0.05 * (k - 4) ** 2 * 1.6
            trait(
                trace((x, y), (x + 2.2, y + 0.55 * l, x - 0.3, y + l), ferme=False),
                "#6E2428",
                0.62,
            )
            trait(
                trace(
                    (x - 0.1, y - 0.1),
                    (x + 2.1, y + 0.55 * l - 0.1, x - 0.4, y + l - 0.1),
                    ferme=False,
                ),
                OS,
                0.46,
            )
        for a, b, c in (
            ((74.6, 85.0), (72.6, 89.6), (77.0, 91.8)),
            ((76.4, 85.4), (79.6, 88.6), (77.6, 92.4)),
        ):
            os_long(*a, *b, 1.2)
            os_long(*b, *c, 0.94)
            for d in (-1, 0, 1):
                ligne(c[0], c[1], c[0] - 1.8, c[1] + 0.4 + 0.44 * d, OS, 0.42)
        for a, b, c in (
            ((61.0, 82.6), (63.6, 87.0), (59.8, 90.6)),
            ((60.4, 82.8), (56.6, 86.6), (58.6, 91.4)),
        ):
            os_long(*a, *b, 1.06)
            os_long(*b, *c, 0.84)
            for d in (-1, 0, 1):
                ligne(c[0], c[1], c[0] - 1.5, c[1] + 0.3 + 0.4 * d, OS, 0.38)
        crane(
            trace(
                (49.0, 81.2),
                (49.4, 78.6, 51.6, 77.8),
                (53.4, 75.4, 55.8, 76.2),
                (59.0, 74.6, 63.0, 72.9),
                (64.6, 73.4, 64.4, 75.8),
                (64.4, 79.6, 61.8, 82.6),
                (59.8, 83.4, 58.4, 81.9),
                (56.2, 82.9, 53.8, 82.0),
                (51.6, 81.8, 50.6, 83.0),
                (49.2, 83.0, 49.0, 81.2),
            ),
            (
                (54.4, 78.6, 1.0, 0.94),
                (51.7, 79.6, 0.42, 0.5),
                (60.6, 77.0, 1.4, 1.1),
                (58.4, 80.2, 0.6, 0.8),
            ),
        )
        remplir(
            trace(
                (50.6, 83.8),
                (53, 85.4, 57.0, 85.2),
                (59.6, 84.4, 59.4, 83.0),
                (56, 83.4, 52.8, 82.9),
                (51.4, 82.8, 50.6, 83.8),
            ),
            degrade(0, 83, 0, 85.4, OS, "#E2B27E"),
        )
        for k in range(9):
            ovale(53.0 + 0.6 * k, 82.7 + 0.04 * k, 0.2, 0.34, OS_CLAIR)

    def nid():
        """Œufs fossiles des Falaises ardentes."""
        halo(12, 81.4, 8, 3.8, "#FFCE8E", 130)
        remplir(
            trace(
                (4.4, 82.6),
                (12, 86.4, 19.6, 82.6),
                (17, 84.8, 12, 85.0),
                (7, 84.8, 4.4, 82.6),
            ),
            "#7E2A2C",
        )
        for k, (x, y, a) in enumerate(
            (
                (7.4, 81.8, -34),
                (10.0, 80.6, -14),
                (13.4, 80.4, 12),
                (16.4, 81.6, 32),
                (9.2, 83.0, -24),
                (12.0, 82.6, 4),
                (14.8, 83.0, 24),
            )
        ):
            with repere(x, y, 1, a):
                ovale(0.2, 0.3, 1.24, 2.1, "#6E2428")
                ovale(
                    0,
                    0,
                    1.2,
                    2.05,
                    radial(-0.5, -0.8, 2.8, "#FFFBEE", "#FFDCB2", "#C88A5E"),
                )
                for d in range(4):
                    courbe(
                        -0.7 + 0.4 * d,
                        -1.0,
                        -0.6 + 0.42 * d,
                        0,
                        -0.7 + 0.4 * d,
                        1.1,
                        rgba("#A8603E", 120),
                        0.12,
                    )
        ligne(12.0, 81.2, 12.8, 82.0, "#7E3E2E", 0.16)
        ligne(12.8, 82.0, 12.2, 82.8, "#7E3E2E", 0.16)

    # 1.5 -- Cheval de Przewalski ----------------------------------------------

    def takhi(x, y, e):
        dos, robe, sable, creme, noir = (
            "#C87A36",
            "#E8A85A",
            "#FBD49A",
            "#FFF4DE",
            "#3A2028",
        )
        alea = random.Random(66)
        with repere(x, y, e):
            halo(2, 0.6, 26, 1.7, "#0E4A2E", 200)
            fonce = degrade(0, -18, 0, 0, "#B2703E", "#7E4632", noir, noir)
            for f, s in (
                (jambe_avant(4.0, -0.8), (-6.2, -0.8)),
                (jambe_arriere(-4.6, -0.8), (11.0, -0.8)),
            ):
                remplir(f, fonce)
                sabot(*s, "#241620")
            # Queue : base claire, crins sombres
            remplir(
                trace(
                    (18.6, -26.6),
                    (24.4, -24.4, 24.4, -15.0),
                    (24.6, -8, 22.4, -3.4),
                    (20.6, -8, 20.6, -14),
                    (20.4, -20, 17.4, -23.4),
                ),
                degrade(0, -26, 0, -4, robe, "#6E3E32", noir, noir),
            )
            for k in range(6 if detail else 3):
                courbe(
                    20.6 + 0.4 * k,
                    -22 + k,
                    22.4 + 0.4 * k,
                    -14,
                    21.4 + 0.4 * k,
                    -5.4 + 0.5 * k,
                    rgba("#A8764E", 140),
                    0.2,
                )
            # Crinière en brosse, derrière l'encolure
            for k in range(30):
                t = k / 29
                px, py = -17.4 + 12.0 * t, -37.6 + 8.6 * t**1.25
                h = 2.7 + 1.0 * math.sin(math.pi * t) + 0.4 * math.sin(3.1 * k)
                remplir(
                    trace(
                        (px - 0.6, py + 1.4),
                        (px + 0.4 + 0.5 * h * t, py - h),
                        (px + 1.0, py + 1.6),
                    ),
                    noir if k % 3 else "#5E3630",
                )
            remplir(CHEVAL, degrade(-2, -34, 3, -10, dos, robe, robe, sable, creme))
            with decoupe(CHEVAL):
                halo(-27.0, -23.6, 5.0, 3.6, creme, 255)
                halo(-16.4, -30.0, 5, 5, dos, 130)
                halo(-13.4, -17.6, 4.0, 5.4, sable, 190)
                halo(-7.4, -22.0, 5.0, 6.0, sable, 130)
                halo(12.6, -22.4, 5.4, 4.8, sable, 170)
                halo(4.0, -20.6, 6, 6, dos, 60)
                halo(1, -10.4, 14, 3.4, creme, 235)
                trait(
                    trace(
                        (-5.6, -28.6),
                        (0, -26.8, 6.4, -28.0),
                        (12.4, -29.8, 17.6, -27.0),
                        ferme=False,
                    ),
                    rgba("#6E3A2A", 220),
                    0.9,
                )  # raie dorsale
                for _ in range(nombre(260)):  # poil court
                    px, py = alea.uniform(-18, 20), alea.uniform(-36, -11)
                    l = alea.uniform(0.5, 1.3)
                    ligne(
                        px,
                        py,
                        px + 0.8 * l,
                        py + 0.7 * l,
                        rgba(alea.choice((dos, creme, "#A8622E")), 90),
                        0.16,
                    )
                courbe(
                    -11.0, -26.0, -7.4, -21.6, -9.4, -15.6, rgba("#A8622E", 110), 0.7
                )
                courbe(8.6, -25, 6.8, -19.0, 9.6, -13.4, rgba("#A8622E", 100), 0.7)
                courbe(
                    -20.0, -26.2, -16.8, -28.0, -16.6, -32.4, rgba("#A8622E", 150), 0.6
                )
            pres = degrade(0, -18.6, 0, 0, rgba(robe, 0), robe, "#8E5236", noir, noir)
            for f, s in ((jambe_avant(), (-10.3, 0)), (jambe_arriere(), (15.4, 0))):
                remplir(f, pres)
                sabot(*s, "#2E1C26")
            for px, py in (
                (-11.6, -9.4),
                (-11.4, -10.8),
                (15.4, -10.6),
                (14.4, -11.8),
            ):  # zébrures des membres
                ligne(px, py, px + 2.6, py - 0.3, rgba(noir, 130), 0.3)
            # Oreilles, œil, naseau, bouche
            for ox, a, c in ((-15.4, 12, "#A8622E"), (-17.4, -8, robe)):
                with repere(ox, -37.6, 1, a):
                    remplir(
                        trace(
                            (-1.1, 0.6), (-1.6, -2.8, 0.1, -4.6), (1.5, -2.6, 1.1, 0.6)
                        ),
                        c,
                    )
                    remplir(
                        trace(
                            (-0.5, 0.2), (-0.8, -2.2, 0.1, -3.4), (0.8, -2.0, 0.5, 0.2)
                        ),
                        "#5E3630",
                    )
            ovale(-20.4, -32.4, 0.98, 0.84, "#5E3426")
            ovale(-20.4, -32.4, 0.74, 0.7, "#180E14")
            ovale(-20.7, -32.7, 0.24, 0.24, "#FFFFFF")
            courbe(-21.8, -32.8, -20.6, -33.9, -19.2, -33.1, "#7E4A2E", 0.34)
            ovale(-26.9, -24.8, 0.6, 0.48, "#6E4A4A")
            courbe(-27.3, -22.9, -25.8, -22.5, -24.4, -23.2, "#8E6A5E", 0.28)

    # 1.6 -- Joueur de morin khuur ---------------------------------------------

    def musicien(x, y, e):
        bleu, clair, nuit, or_, peau = (
            "#1E5EC8",
            "#5EA2F2",
            "#0E2E82",
            "#FFCE4E",
            "#F2B88A",
        )
        with repere(x, y, e):
            halo(0, 0.4, 15, 1.7, "#0E4A2E", 200)
            remplir(
                trace((-12.4, 0.6), (0, -1.8, 12.4, 0.6), (0, 2.4, -12.4, 0.6)),
                "#C82E3A",
            )  # tapis de feutre
            trait(
                trace((-11.0, 0.5), (0, -1.4, 11.0, 0.5), (0, 1.9, -11.0, 0.5)),
                or_,
                0.24,
            )
            # Jambes en tailleur, bottes au bout relevé
            for s in (-1, 1):
                with repere(0, 0, 1, 0, s):
                    remplir(
                        trace(
                            (1.0, -7.6),
                            (7.4, -8.6, 10.8, -4.4),
                            (12.2, -1.2, 8.8, -0.2),
                            (3.0, 0.4, -1.6, -0.8),
                            (-1.4, -4.4, 1.0, -7.6),
                        ),
                        degrade(0, -8, 0, 0, clair, bleu, nuit),
                    )
                    remplir(
                        trace(
                            (-2.0, -1.8),
                            (2.4, -2.6, 5.0, -0.4),
                            (6.6, -0.6, 7.0, -1.6),
                            (7.8, 0.6, 5.0, 1.2),
                            (0.6, 1.4, -2.4, 0.8),
                        ),
                        "#6E2A26",
                    )
            # Del bleu à bordure d'or
            torse = trace(
                (-4.6, -20.6),
                (-6.4, -14, -6.2, -6.4),
                (0, -4.8, 6.2, -6.4),
                (6.4, -14, 4.6, -20.6),
                (0, -22.6, -4.6, -20.6),
            )
            remplir(torse, degrade(-6, 0, 6, 0, clair, bleu, nuit))
            with decoupe(torse):
                for px, py in (
                    (-3.6, -17),
                    (-4.4, -11.6),
                    (3.6, -13.6),
                    (4.6, -17.6),
                    (-0.6, -10.2),
                ):
                    trait(
                        trace(
                            (px - 0.8, py),
                            (px, py - 1.0, px + 0.8, py),
                            (px, py + 1.0, px - 0.8, py),
                        ),
                        rgba(or_, 190),
                        0.2,
                    )
                trait(
                    trace(
                        (-0.4, -21.6), (0.6, -18.4, 5.0, -17.4), (5.6, -14), ferme=False
                    ),
                    or_,
                    0.7,
                )
            remplir(
                trace(
                    (-6.3, -10.2),
                    (0, -8.8, 6.3, -10.2),
                    (6.3, -7.4),
                    (0, -5.8, -6.3, -7.4),
                ),
                degrade(-6, 0, 6, 0, "#FFA23E", "#F2762E", "#C24A2E"),
            )
            # Morin khuur : caisse trapézoïdale, long manche, tête de cheval
            with repere(1.0, -1.6, 1, 7):
                caisse = trace((-3.3, 0), (-2.6, -8.2), (2.6, -8.2), (3.3, 0))
                remplir(caisse, degrade(-3, 0, 3, 0, "#F2A25E", "#C2602E", "#7E2E22"))
                trait(caisse, "#5E1E1E", 0.3)
                trait(
                    trace((-2.5, -1.0), (-2.0, -7.4), (2.0, -7.4), (2.5, -1.0)),
                    rgba(or_, 220),
                    0.2,
                )
                for s in (-1, 1):
                    courbe(1.2 * s, -6.0, 1.9 * s, -4.4, 1.3 * s, -2.8, "#3E1418", 0.36)
                remplir(
                    rect(-0.62, -24.4, 1.24, 17.0),
                    degrade(-0.6, 0, 0.6, 0, "#C2703E", "#6E2A20"),
                )
                for px in (-0.28, 0.28):
                    ligne(px, -23.6, px, -1.2, "#FFF6E2", 0.16)
                remplir(rect(-1.0, -4.0, 2.0, 0.5), "#FFF0D2")
                for s in (-1, 1):
                    ligne(
                        0.5 * s,
                        -22.4 + 0.5 * s,
                        2.9 * s,
                        -22.9 + 0.5 * s,
                        "#6E2A20",
                        0.52,
                    )
                remplir(
                    trace(
                        (-0.7, -24.0),
                        (-1.4, -26.6, 0.2, -28.4),
                        (1.2, -29.6, 1.0, -30.4),
                        (2.4, -29.4, 2.6, -28.0),
                        (3.9, -26.6, 4.6, -25.2),
                        (4.2, -24.2, 3.2, -24.8),
                        (2.2, -25.8, 1.4, -25.8),
                        (0.9, -25.0, 0.7, -24.0),
                    ),
                    degrade(-1, 0, 4, 0, "#2E8E5E", "#5ED28E"),
                )
                trait(
                    trace((-0.9, -24.4), (-1.6, -27.0, 0.4, -29.4), ferme=False),
                    or_,
                    0.5,
                )
                ovale(2.0, -27.9, 0.24, 0.24, "#1E1418")
            # Tête
            with repere(-1.0, -21.0, 1.0, -5):
                remplir(rect(-1.3, -1.8, 2.6, 2.6), "#C2825E")
                remplir(
                    trace(
                        (-2.4, -0.4),
                        (0, 1.0, 2.4, -0.4),
                        (2.0, -1.8),
                        (0, -0.4, -2.0, -1.8),
                    ),
                    or_,
                )
                visage = trace(
                    (-3.5, -5.6),
                    (-3.5, -2.6, -1.9, -1.4),
                    (0, -0.4, 1.9, -1.4),
                    (3.5, -2.6, 3.5, -5.6),
                    (3.2, -8.8, 0, -8.8),
                    (-3.2, -8.8, -3.5, -5.6),
                )
                remplir(visage, degrade(-3.5, 0, 3.5, 0, "#FFD6AE", peau, "#C8805E"))
                for s in (-1, 1):
                    ovale(2.2 * s, -3.6, 0.9, 0.6, rgba("#E2564E", 130))
                    courbe(0.7 * s, -5.1, 1.6 * s, -5.9, 2.5 * s, -5.0, "#2E161E", 0.36)
                    courbe(0.6 * s, -6.5, 1.6 * s, -7.1, 2.7 * s, -6.4, "#2E161E", 0.3)
                courbe(-0.4, -3.9, 0, -3.5, 0.4, -3.9, "#B26A4E", 0.26)
                courbe(-1.4, -2.9, 0, -3.3, 1.4, -2.9, "#2E161E", 0.36)
                remplir(
                    trace((-1.0, -2.5), (0, -1.4, 1.0, -2.5), (0, -2.8, -1.0, -2.5)),
                    "#8E2A36",
                )
                # Toque pointue à revers de fourrure
                remplir(
                    trace(
                        (-3.6, -7.6), (-2.8, -11.4, 0, -13.6), (2.8, -11.4, 3.6, -7.6)
                    ),
                    degrade(-3, 0, 3, 0, "#FF6A4E", "#D8283E", "#8E1432"),
                )
                for k in (-1.3, 0, 1.3):
                    courbe(k * 1.8, -8, k * 1.2, -11, 0, -13.4, rgba(or_, 200), 0.18)
                remplir(
                    trace(
                        (-4.4, -6.8),
                        (-4.6, -9.0, -2.8, -8.9),
                        (0, -9.7, 2.8, -8.9),
                        (4.6, -9.0, 4.4, -6.8),
                        (0, -8.3, -4.4, -6.8),
                    ),
                    degrade(-4, 0, 4, 0, "#8E5E42", "#5E3630", "#3E2028"),
                )
                ovale(0, -13.8, 0.62, 0.62, or_)
            # Bras : main gauche sur le manche, archet à droite
            for pts, main, sens in (
                ([(4.0, -19.4), (8.0, -16.0), (4.6, -14.4)], (3.8, -14.4), 1),
                ([(-4.0, -19.4), (-8.4, -13.8), (-5.4, -8.0)], (-5.0, -7.4), -1),
            ):
                bras = lisser(pts, 8)
                c = degrade(
                    pts[0][0], 0, pts[1][0], 0, bleu, nuit if sens > 0 else clair
                )
                ovale(*pts[0], 1.9, 1.9, bleu)
                remplir(ruban(bras, (1.9, 1.9, 1.5)), c)
                remplir(ruban(bras[-4:], (1.55, 1.6)), or_)
                ovale(*main, 1.1, 1.0, peau)
            ligne(-7.4, -7.0, 9.4, -5.0, "#7E3A26", 0.4)
            ligne(-7.2, -6.4, 9.4, -4.6, "#FFF6E2", 0.24)

    def frise():
        """Méandre mongol « alkhan khee »."""
        painter.fillRect(QRectF(0, 94.0, 100, 6), QColor("#C41E3A"))
        painter.fillRect(QRectF(0, 93.7, 100, 0.6), QColor("#FFC83E"))
        painter.fillRect(QRectF(0, 99.5, 100, 0.5), QColor("#FFC83E"))
        for k in range(11):
            x = -0.6 + 9.4 * k
            for d, c in ((0.24, "#7E1030"), (0, "#FFD25E")):
                trait(
                    trace(
                        (x + d, 98.4 + d),
                        (x + d, 95.4 + d),
                        (x + 4.4 + d, 95.4 + d),
                        (x + 4.4 + d, 97.4 + d),
                        (x + 1.8 + d, 97.4 + d),
                        (x + 1.8 + d, 96.4 + d),
                        ferme=False,
                    ),
                    c,
                    0.62,
                )
                trait(
                    trace(
                        (x + d, 98.4 + d),
                        (x + 6.2 + d, 98.4 + d),
                        (x + 6.2 + d, 95.4 + d),
                        ferme=False,
                    ),
                    c,
                    0.62,
                )
                trait(
                    trace(
                        (x + 6.2 + d, 95.4 + d),
                        (x + 7.8 + d, 95.4 + d),
                        (x + 7.8 + d, 98.4 + d),
                        (x + 9.4 + d, 98.4 + d),
                        ferme=False,
                    ),
                    c,
                    0.62,
                )

    def drapeau():
        """Soyombo d'or sur la bande rouge, « bleu du ciel éternel » au centre."""
        l, h = 23.0, 11.5
        with cadre_drapeau(l, h):
            for k, c in enumerate(("#DA2031", "#0066B2", "#DA2031")):
                painter.fillRect(QRectF(k * l / 3, 0, l / 3 + 0.05, h), QColor(c))
            or_ = "#FFD300"
            with repere(l / 6, h / 2, h / 2):
                for s in (-1, 1):
                    remplir(rect(s * 0.29 - 0.085, -0.1, 0.17, 0.8), or_)
                for y, e in ((0.04, 0.06), (0.51, 0.06), (-0.0, 0.0)):
                    if e:
                        remplir(rect(-0.165, y, 0.33, e), or_)
                remplir(trace((-0.165, -0.1), (0.165, -0.1), (0, 0.0)), or_)
                remplir(trace((-0.165, 0.6), (0.165, 0.6), (0, 0.7)), or_)
                ovale(0, 0.305, 0.17, 0.17, or_)
                trait(
                    trace(
                        (0.0, 0.135),
                        (0.1, 0.22, 0, 0.305),
                        (-0.1, 0.39, 0, 0.475),
                        ferme=False,
                    ),
                    "#DA2031",
                    0.04,
                )
                ovale(-0.02, 0.22, 0.035, 0.035, "#DA2031")
                ovale(0.02, 0.39, 0.035, 0.035, "#DA2031")
                croissant(0, -0.33, 0.185, 0, -0.09, 0.185, or_)
                ovale(0, -0.37, 0.135, 0.135, or_)
                remplir(
                    trace(
                        (0, -0.8),
                        (0.09, -0.68, 0.07, -0.6),
                        (0.06, -0.54, 0, -0.54),
                        (-0.06, -0.54, -0.07, -0.6),
                        (-0.09, -0.68, 0, -0.8),
                    ),
                    or_,
                )

    # 1.7 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        altai()
        dunes()
        steppe()
        yourte(7.6, 57.0, 0.64)
        yourte(74.6, 55.6, 0.36, "#1E6EC8")
        statue(86.4, 57.6, 0.52)
        ovoo(53.6, 58.0, 0.6)
        sous_sol()
        nid()
        dinosaures()
        takhi(30.0, 70.6, 0.86)
        musicien(65.0, 70.2, 0.92)
        assombrir_bords("#1A1E5E", 70)
        frise()
        drapeau()
    finally:
        painter.restore()
