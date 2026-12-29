################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.041 – Burundi                                                            #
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


def draw_burundi_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    La danse rituelle au tambour royal, inscrite au patrimoine de l'Unesco : les tambourinaires en
    demi-cercle, le tambour central au milieu, et le soliste qui bondit, genoux contre la poitrine. Ça
    tape si fort que la vache ankole, le panier et son couvercle sautent avec lui. Derrière, les
    collines et le lac Tanganyika ; frise de vannerie.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (55.0, 14.0)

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

    # 1.2 -- Collines et lac ---------------------------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 60),
            degrade(0, 0, 0, 46, "#1E8EB6", "#6ECEDA", "#C2EEDC", "#FFF6CE"),
        )
        x, y = SOLEIL
        rayons(x, y, 26, 120, "#FFFFFF", 62)
        halo(x, y, 22, 20, "#FFF29E", 245)
        ovale(x, y, 4.8, 4.8, "#FFFCE2")
        alea = random.Random(1962)
        for cx, cy, l, h in ((11.0, 27.0, 8.0, 3.0), (80.0, 19.0, 9.0, 3.2)):
            nuage(cx, cy, l, h, "#FFFFFF", "#F6FAEA", "#9ECEDA", alea, 24)

    def lac():
        """Le Tanganyika, et les monts du Congo sur l'autre rive."""
        alea = random.Random(673)
        montagne(
            (
                (-6, 44),
                (8, 37.4),
                (20, 40),
                (34, 35.4),
                (50, 39.4),
                (66, 35.0),
                (82, 39),
                (96, 36),
                (108, 44),
            ),
            46,
            "#9ECADA",
            "#6EA6C6",
            alea,
            rugosite=0.6,
        )
        remplir(
            rect(-1, 43.4, 102, 15),
            degrade(0, 43, 0, 53, "#B2EEF2", "#3EB2D2", "#1E8EBE"),
        )
        reflets(55, 44, 52, ("#FFFFFF", "#FFF6BE", "#D2FAFA"), alea, 34, 13)

    def collines():
        alea = random.Random(27834)
        for pts, c1, c2 in (
            (
                ((-1, 52), (12, 43.6, 27, 50.6), (32, 53, 37, 56), (37, 70), (-1, 70)),
                "#8ED27E",
                "#3EA26A",
            ),
            (
                (
                    (101, 50.0),
                    (88, 42.4, 74, 48.6),
                    (64, 53, 57, 56),
                    (57, 70),
                    (101, 70),
                ),
                "#9EDA76",
                "#3E9E5E",
            ),
            (
                (
                    (-1, 58),
                    (24, 52.0, 50, 56),
                    (78, 59, 101, 54.6),
                    (101, 76),
                    (-1, 76),
                ),
                "#BEE67E",
                "#5EB256",
            ),
        ):
            forme = trace(*pts)
            remplir(forme, degrade(0, 44, 0, 68, c1, c2))
            with decoupe(forme):
                for k in range(7):  # cultures en terrasses
                    y = 48 + 3.0 * k
                    courbe(-2, y + 4, 24, y - 5, 52, y + 3, rgba("#2E8652", 90), 0.4)
                    courbe(50, y + 3, 80, y - 6, 102, y + 2, rgba("#2E8652", 90), 0.4)
        for x, y, e in (
            (5.0, 50.4, 0.8),
            (12.6, 48.4, 0.7),
            (96.6, 48.6, 0.8),
            (22, 50.6, 0.66),
        ):
            bananier(x, y, e, alea)
        for x, y in ((9.0, 51.2), (17.4, 50.4), (92.0, 48.6)):
            remplir(rect(x - 1.7, y - 1.6, 3.4, 2.2), "#C2764E")
            remplir(rect(x - 0.4, y - 1.2, 0.8, 1.8), "#5E3432")
            remplir(
                trace(
                    (x - 2.5, y - 1.4),
                    (x - 0.8, y - 2.8, x, y - 4.6),
                    (x + 0.8, y - 2.8, x + 2.5, y - 1.4),
                ),
                degrade(x - 2, 0, x + 2, 0, "#C29E56", "#FFE29E"),
            )

    def bananier(x, y, e, alea):
        with repere(x, y, e):
            remplir(ruban([(0, 0), (0.3, -5.6)], (0.9, 0.6)), "#8EA24E")
            for a in (-172, -140, -110, -74, -44, -12):
                feuille(
                    0.3,
                    -5.4,
                    a + alea.uniform(-6, 6),
                    5.6,
                    1.5,
                    alea.choice(("#4EA64E", "#6EBE4E", "#2E8E52")),
                    "#A2DA76",
                )

    def place():
        """Terre rouge battue par les danseurs."""
        alea = random.Random(2014)
        sol = trace(
            (-1, 66.6), (24, 61.6, 52, 62.4), (82, 63.0, 101, 65.4), (101, 95), (-1, 95)
        )
        remplir(sol, degrade(0, 62, 0, 94, "#F2AE72", "#DA7E4E", "#B2563E"))
        with decoupe(sol):
            halo(38, 84, 46, 10, "#FFCE8E", 150)
            for _ in range(nombre(150)):
                r = alea.uniform(0.14, 0.5)
                ovale(
                    alea.uniform(0, 100),
                    alea.uniform(64, 93),
                    r,
                    0.5 * r,
                    rgba(alea.choice(("#FFDEAE", "#9E4636", "#FFC28E")), 170),
                )
        herbes(80, (-1, 63, 101, 67), 2.6, ("#4E9E4E", "#7EC256", "#CEE67E"), alea, 0.1)

    # 1.3 -- Tambours et tambourinaires ----------------------------------------

    def membre(points, largeurs, couleur):
        """Bras ou jambe, articulation arrondie."""
        p = ruban(lisser(points, 8), largeurs)
        p.addEllipse(QPointF(*points[0]), largeurs[0], largeurs[0])
        p.setFillRule(Qt.FillRule.WindingFill)
        remplir(p, couleur)

    def tambour(x, y, e, royal=False):
        """Tronc évidé, peau de vache tendue par des chevilles."""
        with repere(x, y, e):
            ovale(1.6, 0.2, 9.6, 1.9, rgba("#6E2A2A", 110))
            fut = trace(
                (-9.0, -24.0),
                (-8.6, -12.0, -5.2, -7.0),
                (-4.6, -5.0, -6.2, 0),
                (0, 2.2, 6.2, 0),
                (4.6, -5.0, 5.2, -7.0),
                (8.6, -12.0, 9.0, -24.0),
            )
            remplir(
                fut, degrade(-9, 0, 9, 0, "#6E3A2A", "#B2704A", "#DA9E6A", "#8E4E36")
            )
            if royal:
                with decoupe(fut):  # aux couleurs du pays
                    painter.fillRect(
                        QRectF(-10, -17.4, 20, 5.0),
                        degrade(-9, 0, 9, 0, "#8E1624", "#E22E3A", "#A81E2C"),
                    )
                    painter.fillRect(
                        QRectF(-10, -12.4, 20, 2.0),
                        degrade(-9, 0, 9, 0, "#C2BEC6", "#FFFFFF", "#D2CED6"),
                    )
                    painter.fillRect(
                        QRectF(-10, -10.4, 20, 5.0),
                        degrade(-9, 0, 9, 0, "#126E32", "#2EB24E", "#1A8638"),
                    )
                    for k in (-1, 0, 1):
                        remplir(etoile(5.0 * k, -14.9, 1.7, 0.56, 6), "#FFFFFF")
            peau = QPainterPath()
            peau.moveTo(-9.3, -25.4)
            for k in range(9):
                a, b = -9.3 + 2.066 * k, -9.3 + 2.066 * (k + 1)
                creux = 1.0 - ((a + b) / 2 / 9.3) ** 2
                peau.lineTo((a + b) / 2, -20.4 + 1.6 * creux)
                peau.lineTo(b, -22.6 + 1.6 * (1.0 - (b / 9.3) ** 2))
            peau.lineTo(9.3, -25.4)
            peau.closeSubpath()
            remplir(peau, degrade(-9, 0, 9, 0, "#C2A28A", "#FFF2DE", "#D2B296"))
            for k in range(9):
                b = -8.27 + 2.066 * k
                py = -20.8 + 1.6 * (1.0 - (b / 9.3) ** 2)
                ligne(b, py - 1.2, b * 1.06, py + 0.3, "#5E2E22", 0.62)
            ovale(0, -25.4, 9.3, 2.6, "#FFF6E6")
            ovale(0, -25.3, 7.9, 1.95, degrade(-8, 0, 8, 0, "#EAD6BE", "#FFFAF0"))

    def tete(regard, bouche=1.0):
        """Visage de face, bandeau de perles ; origine au menton."""
        peau, ombre, clair = "#8E5640", "#5E342C", "#B8785A"
        remplir(ruban([(0, 2.4), (0, -2.0)], (2.0, 1.9)), ombre)
        for s in (-1, 1):
            ovale(4.5 * s, -4.6, 0.9, 1.3, peau)
        ovale(0, -5.0, 4.6, 5.2, degrade(-4.6, 0, 4.6, 0, ombre, peau, clair))
        remplir(
            trace(
                (-4.7, -5.6),
                (-5.2, -11.2, 0, -11.2),
                (5.2, -11.2, 4.7, -5.6),
                (4.0, -8.0, 0, -8.0),
                (-4.0, -8.0, -4.7, -5.6),
            ),
            "#2A1A20",
        )
        trait(trace((-4.6, -7.2), (0, -9.0, 4.6, -7.2), ferme=False), "#FFFFFF", 1.3)
        for k in range(7):
            t = -1 + k / 3
            ovale(
                4.2 * t, -8.1 + 0.8 * t * t, 0.45, 0.45, ("#E22E3A", "#1EA64A")[k % 2]
            )
        for s in (-1, 1):
            ovale(1.8 * s, -5.3, 1.05, 1.15, "#FFFFFF")
            ovale(1.8 * s + 0.42 * regard, -5.2, 0.62, 0.74, "#1E1218")
            courbe(
                1.8 * s - 1.1, -6.9, 1.8 * s, -7.5, 1.8 * s + 1.1, -6.9, "#2A1A20", 0.42
            )
        courbe(-0.7, -3.4, 0, -2.9, 0.7, -3.4, ombre, 0.5)
        remplir(
            trace(
                (-2.2, -2.3),
                (0, -1.6, 2.2, -2.3),
                (1.7, -2.3 + 2.2 * bouche, 0, -2.3 + 2.2 * bouche),
                (-1.7, -2.3 + 2.2 * bouche, -2.2, -2.3),
            ),
            "#7E1E2A",
        )
        remplir(
            trace(
                (-2.0, -2.25),
                (0, -1.6, 2.0, -2.25),
                (1.6, -1.3, 0, -1.1),
                (-1.6, -1.3, -2.0, -2.25),
            ),
            "#FFFFFF",
        )

    def baguette(x1, y1, x2, y2):
        ligne(x1, y1, x2, y2, "#6E3E26", 1.0)
        ligne(x1, y1, x2, y2, "#EABE7E", 0.6)

    def toge(l, h):
        """Drapé rouge, blanc et vert, noué sur l'épaule."""
        forme = trace(
            (-l, -h + 1.4),
            (-0.6 * l, -h - 0.6, 0, -h - 0.4),
            (0.6 * l, -h - 0.6, l, -h + 1.4),
            (0.86 * l, -0.4 * h, 0.96 * l, 1.0),
            (0, 2.4, -0.96 * l, 1.0),
            (-0.86 * l, -0.4 * h, -l, -h + 1.4),
        )
        remplir(forme, degrade(-l, 0, l, 0, "#C2BECC", "#FFFFFF", "#FFFFFF"))
        with decoupe(forme):
            remplir(
                trace(
                    (-l - 1, -h - 2),
                    (-0.2 * l, -h - 2),
                    (l + 1, -0.3 * h),
                    (l + 1, 3),
                    (0.5 * l, 3),
                ),
                degrade(-l, 0, l, 0, "#A81E2C", "#E22E3A"),
            )
            remplir(
                trace(
                    (0.0 * l, -h - 2),
                    (0.36 * l, -h - 2),
                    (l + 1, -0.64 * h),
                    (l + 1, -0.4 * h),
                ),
                "#1EA64A",
            )
            remplir(
                trace((-l - 1, -h + 1), (0.3 * l, 3), (-l - 1, 3)),
                degrade(-l, 0, l, 0, "#126E32", "#2EB24E"),
            )
            for k in range(3):
                courbe(
                    -0.7 * l + 0.5 * k * l,
                    -h + 1,
                    -0.2 * l + 0.4 * k * l,
                    -0.5 * h,
                    0.1 * l + 0.36 * k * l,
                    2,
                    rgba("#2A1A2E", 50),
                    0.4,
                )

    def tambourinaire(x, y, e, phase):
        """Debout derrière son tambour, une baguette en l'air."""
        peau, ombre = "#8E5640", "#5E342C"
        with repere(x, y, e, 0, phase):
            membre(
                [(-5.6, -34.0), (-10.4, -30.0), (-5.6, -27.4)], (1.8, 1.5, 1.1), ombre
            )
            baguette(-6.0, -27.8, 0.6, -25.6)
            with repere(0, -20, 1):
                toge(6.4, 16)
            with repere(0, -38.4, 1):
                tete(phase * (1 if x < 60 else -1), 0.8)
            membre(
                [(5.6, -34.2), (10.6, -36.4), (10.4, -43.0)],
                (1.9, 1.6, 1.1),
                degrade(4, 0, 12, 0, peau, "#B8785A"),
            )
            baguette(10.8, -42.0, 6.4, -50.4)
            ovale(10.4, -43.4, 1.35, 1.35, "#B8785A")
            tambour(0, 0, 1)

    def soliste():
        """En plein vol ; origine au bassin."""
        peau, ombre, clair = "#8E5640", "#5E342C", "#B8785A"
        # Pans du drapé qui volent
        for s, c in ((-1, "#1EA64A"), (1, "#E22E3A")):
            remplir(
                trace(
                    (3.0 * s, 0.6),
                    (8.0 * s, 1.4, 11.4 * s, -1.6),
                    (11.4 * s, 2.0, 9.4 * s, 5.0),
                    (6.0 * s, 4.6, 2.0 * s, 3.4),
                ),
                c,
            )
        # Bras
        for s in (-1, 1):
            membre(
                [(6.0 * s, -13.0), (12.0 * s, -14.4), (13.0 * s, -21.6)],
                (2.0, 1.75, 1.2),
                ombre if s < 0 else degrade(6, 0, 14, 0, peau, clair),
            )
            baguette(13.6 * s, -20.6, 7.6 * s, -31.0)
            ovale(13.0 * s, -22.0, 1.5, 1.5, peau if s < 0 else clair)
        toge(6.8, 15.4)
        with repere(0, -17.2, 1.08):
            tete(1, 1.15)
        # Jambes repliées, genoux contre la poitrine
        for s in (-1, 1):
            membre([(2.8 * s, 1.4), (5.0 * s, -5.0)], (2.7, 2.6), ombre)
            membre(
                [(5.2 * s, -5.2), (5.9 * s, 0.6), (3.8 * s, 6.0)],
                (2.6, 2.1, 1.3),
                (
                    degrade(3, 0, 9, 0, peau, clair)
                    if s > 0
                    else degrade(-8, 0, -3, 0, ombre, peau)
                ),
            )
            remplir(
                trace(
                    (2.4 * s, 4.9),
                    (4.6 * s, 4.6),
                    (6.4 * s, 6.6, 7.4 * s, 8.4),
                    (6.0 * s, 9.8, 4.0 * s, 8.6),
                    (2.2 * s, 7.4, 2.4 * s, 4.9),
                ),
                peau,
            )
            for k in range(3):
                ovale((4.9 + 0.95 * k) * s, 9.0 - 0.15 * k, 0.55, 0.5, clair)
            for k in range(5):  # grelots de cheville
                ovale(
                    (2.6 + 0.6 * k) * s,
                    4.6 + 0.12 * k,
                    0.5,
                    0.5,
                    "#FFD24E" if k % 2 else "#FFF2B2",
                )

    # 1.4 -- Tout le monde saute -----------------------------------------------

    def vache():
        """Ankole aux cornes immenses, surprise en plein bond."""
        roux, clair, ombre, creme = "#B2502E", "#E2905A", "#6E2C26", "#FFE6C2"
        for a, b, c in (
            ((-5.0, 2.0), (-9.6, 5.6), (-5.0, 9.4)),
            ((8.6, 1.0), (6.0, 7.4), (11.0, 9.8)),
        ):
            membre([a, b, c], (2.8, 1.7, 1.1), ombre)
            ovale(c[0] + 0.2, c[1] + 0.4, 1.4, 1.1, "#3A2228")
        remplir(
            ruban(
                lisser([(11.8, -5.0), (16.4, -8.0), (15.6, -14.0)], 8), (1.0, 0.7, 0.6)
            ),
            roux,
        )
        for a in (-130, -104, -76):
            plume(15.6, -13.6, a, 4.6, 0.9, ombre)
        corps = trace(
            *lisser(
                [
                    (-10.6, -4.0),
                    (-7.0, -9.4),
                    (1.0, -8.6),
                    (9.6, -9.4),
                    (13.4, -3.6),
                    (10.6, 3.6),
                    (2.0, 5.0),
                    (-7.0, 5.0),
                    (-10.6, -4.0),
                ],
                8,
            )
        )
        remplir(corps, degrade(0, -10, 0, 6, clair, roux, ombre))
        for px, py, rx, ry in (
            (2.0, -3.4, 3.0, 2.0),
            (6.4, 0.4, 1.8, 1.4),
            (-1.6, 1.0, 1.5, 1.2),
        ):
            ovale(px, py, rx, ry, creme)
        for a, b, c in (
            ((-7.0, 1.0), (-13.4, 2.6), (-10.4, 8.4)),
            ((9.6, 0.6), (9.0, 8.0), (14.4, 8.6)),
        ):
            membre([a, b, c], (3.3, 2.0, 1.2), degrade(0, 0, 0, 9, roux, "#C2683E"))
            ovale(c[0] + 0.2, c[1] + 0.5, 1.6, 1.2, "#3A2228")
        membre(
            [(-6.4, -3.0), (-11.0, -8.6), (-13.6, -13.6)],
            (5.6, 4.8, 3.9),
            degrade(-16, 0, -2, 0, clair, roux),
        )
        trait(
            trace((-14.6, -6.4), (-9.4, -4.4, -6.2, -11.0), ferme=False), "#5E2E2E", 1.0
        )
        remplir(
            trace((-12.6, -5.4), (-10.6, -5.4), (-9.6, -1.6), (-13.6, -1.6)),
            degrade(-14, 0, -10, 0, "#FFE27E", "#D2922E"),
        )
        ovale(-11.6, -1.4, 0.7, 0.6, "#8E5A1E")
        # Tête de face
        with repere(-14.6, -15.0, 1.0, 6):
            for s in (-1, 1):
                corne = ruban(
                    lisser(
                        [
                            (2.4 * s, -4.6),
                            (9.0 * s, -8.4),
                            (12.0 * s, -17.0),
                            (8.0 * s, -26.4),
                        ],
                        10,
                    ),
                    (1.9, 2.3, 1.7, 0.25),
                )
                remplir(
                    corne,
                    degrade(0, -4, 0, -26, "#C2A27E", "#FFF6E2", "#EAD2AE", "#5E4642"),
                )
                remplir(
                    trace(
                        (3.0 * s, -3.0),
                        (7.6 * s, -5.0, 9.4 * s, -2.2),
                        (6.6 * s, -0.2, 3.0 * s, -1.0),
                    ),
                    roux,
                )
                remplir(
                    trace(
                        (4.0 * s, -2.6),
                        (7.0 * s, -3.8, 8.2 * s, -2.2),
                        (6.2 * s, -1.0, 4.0 * s, -1.4),
                    ),
                    "#FFB29E",
                )
            face = trace(
                (0, -5.4),
                (4.6, -5.4, 4.4, -0.6),
                (4.0, 3.6, 3.4, 6.0),
                (3.6, 9.6, 0, 9.6),
                (-3.6, 9.6, -3.4, 6.0),
                (-4.0, 3.6, -4.4, -0.6),
                (-4.6, -5.4, 0, -5.4),
            )
            remplir(face, degrade(-5, 0, 5, 0, roux, clair, roux))
            remplir(
                trace((0, -4.6), (1.5, 0, 0.9, 4.4), (-0.9, 4.4), (-1.5, 0, 0, -4.6)),
                creme,
            )
            ovale(0, 6.8, 3.9, 3.2, "#FFCEB2")
            for s in (-1, 1):
                ovale(1.4 * s, 5.8, 0.55, 0.7, "#7E3A36")
                ovale(2.7 * s, -0.8, 1.6, 1.8, "#FFFFFF")
                ovale(2.7 * s - 0.4, -0.6, 0.85, 1.05, "#2A1A20")
                ovale(2.7 * s - 0.65, -1.0, 0.3, 0.32, "#FFFFFF")
            ovale(0, 8.3, 1.25, 0.95, "#8E2E36")

    def panier(x, y, e):
        """Agaseke : le couvercle pointu saute lui aussi."""
        with repere(x, y, e):
            ovale(0, 6.6, 6.4, 1.2, rgba("#6E2A2A", 90))
            forme = trace(
                (-4.4, -4.6),
                (-6.4, 0, -4.4, 3.6),
                (0, 5.0, 4.4, 3.6),
                (6.4, 0, 4.4, -4.6),
            )
            remplir(forme, degrade(-6, 0, 6, 0, "#D2A26E", "#FFF2D2", "#E2BE8E"))
            with decoupe(forme):
                for k in range(7):
                    remplir(
                        trace((-7 + 2 * k, 1.6), (-6 + 2 * k, -2.4), (-5 + 2 * k, 1.6)),
                        "#6E2A36" if k % 2 else "#2A1E2A",
                    )
            ovale(0, -4.6, 4.4, 1.2, "#8E5A3E")
            with repere(1.6, -8.6, 1, 14):
                toit = trace(
                    (-5.0, 0),
                    (-1.6, -2.6, 0, -8.6),
                    (1.6, -2.6, 5.0, 0),
                    (0, 1.8, -5.0, 0),
                )
                remplir(toit, degrade(-5, 0, 5, 0, "#D2A26E", "#FFF2D2", "#E2BE8E"))
                with decoupe(toit):
                    for k in range(5):
                        remplir(
                            trace(
                                (-5 + 2 * k, 0.8), (-4 + 2 * k, -2.6), (-3 + 2 * k, 0.8)
                            ),
                            "#6E2A36" if k % 2 else "#2A1E2A",
                        )

    def elans():
        """Petits traits de vitesse sous les pieds et les sabots."""
        for x, y, l in (
            (31.4, 58.0, 2.8),
            (35.0, 58.6, 3.0),
            (38.6, 58.0, 2.8),
            (69.4, 65.0, 4.0),
            (75.0, 66.0, 4.4),
            (81.4, 66.4, 4.4),
            (87.4, 65.6, 4.0),
        ):
            ligne(x, y, x, y + l, rgba("#FFFFFF", 235), 0.7)
        ovale(78, 82.0, 15, 2.6, rgba("#6E2A2A", 120))

    def cafeier():
        """Rameau de café mûr, première richesse du pays."""
        branche(
            [(101, 1.0), (92, 3.0), (82, 2.0), (74, 4.6)],
            (0.7, 0.6, 0.45, 0.2),
            "#5E3A2E",
            "#8E5E42",
            "#B28A62",
            7,
        )
        for x, y, a, l in (
            (97, 2.0, 60, 9.0),
            (91, 3.0, 118, 9.4),
            (86, 2.4, 60, 9.0),
            (80, 2.4, 124, 8.0),
            (75, 4.4, 150, 7.0),
            (95, 1.4, -30, 8.0),
        ):
            feuille_de_cafe(x, y, a, l)
        for x, y in (
            (93.6, 4.6),
            (95.6, 5.0),
            (94.4, 6.6),
            (88.0, 4.6),
            (89.8, 5.2),
            (83.0, 3.8),
            (84.6, 4.8),
            (77.6, 4.8),
        ):
            ovale(
                x,
                y,
                1.15,
                1.15,
                radial(x - 0.3, y - 0.4, 1.8, "#FF8E6E", "#E22E3A", "#9E1626"),
            )

    def feuille_de_cafe(x, y, angle, l):
        """Feuille vernissée, nervures arquées."""
        with repere(x, y, 1, angle):
            limbe = trace(
                (0, 0),
                (0.3 * l, -0.32 * l, 0.62 * l, -0.2 * l),
                (0.86 * l, -0.12 * l, l, 0),
                (0.86 * l, 0.12 * l, 0.62 * l, 0.2 * l),
                (0.3 * l, 0.32 * l, 0, 0),
            )
            remplir(
                limbe,
                degrade(0, -0.24 * l, 0, 0.24 * l, "#5EBE5E", "#2E8E4E", "#1E6E46"),
            )
            with decoupe(limbe):
                for k in range(4):
                    for s in (-1, 1):
                        q = (0.14 + 0.18 * k) * l
                        courbe(
                            q,
                            0,
                            q + 0.12 * l,
                            0.06 * l * s,
                            q + 0.17 * l,
                            0.22 * l * s,
                            rgba("#A2E27E", 150),
                            0.26,
                        )
            ligne(0, 0, 0.94 * l, 0, "#A2E27E", 0.36)

    # 1.5 -- Frise et drapeau --------------------------------------------------

    def frise():
        """Vannerie : triangles opposés et chevrons."""
        remplir(rect(-1, 92.9, 102, 8), "#FFF0D2")
        c = 100 / 12
        for k in range(13):
            x = c * k
            remplir(trace((x - 3.4, 99.9), (x, 95.9), (x + 3.4, 99.9)), "#2A1E2A")
            remplir(trace((x - 1.5, 99.9), (x, 98.1), (x + 1.5, 99.9)), "#F2A24E")
            m = x + c / 2
            remplir(trace((m - 3.4, 93.1), (m, 97.1), (m + 3.4, 93.1)), "#B22E36")
            remplir(trace((m - 1.5, 93.1), (m, 94.9), (m + 1.5, 93.1)), "#FFF0D2")
        ligne(-1, 92.9, 101, 92.9, "#8E2632", 0.6)

    def drapeau():
        """Sautoir blanc, rouge en haut et en bas, vert de chaque côté."""
        l, h = 21.0, 12.6
        with cadre_drapeau(l, h):
            painter.fillRect(QRectF(0, 0, l, h), QColor("#CE1126"))
            for x in (0, l):
                remplir(trace((x, 0), (l / 2, h / 2), (x, h)), "#1EB53A")
            ligne(-1, -0.6, l + 1, h + 0.6, "#FFFFFF", 1.8)
            ligne(-1, h + 0.6, l + 1, -0.6, "#FFFFFF", 1.8)
            ovale(l / 2, h / 2, 3.7, 3.7, "#FFFFFF")
            for x, y in ((0, -1.75), (-1.65, 1.1), (1.65, 1.1)):
                remplir(etoile(l / 2 + x, h / 2 + y, 1.32, 0.577, 6), "#1EB53A")
                remplir(etoile(l / 2 + x, h / 2 + y, 1.0, 0.577, 6), "#CE1126")

    # 1.6 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        lac()
        collines()
        place()
        for x, y, e, phase in (
            (56.0, 73.6, 0.56, 1),
            (95.4, 76.6, 0.6, -1),
            (17.6, 74.6, 0.6, 1),
            (5.8, 80.0, 0.7, 1),
        ):
            tambourinaire(x, y, e, phase)
        elans()
        tambour(35.0, 90.6, 1.04, royal=True)
        with repere(35.0, 47.4, 1.1):
            soliste()
        with repere(80.0, 53.6, 1.02):
            vache()
        panier(56.6, 84.6, 0.9)
        cafeier()
        assombrir_bords("#1E4E4E", 55)
        frise()
        drapeau()
    finally:
        painter.restore()
