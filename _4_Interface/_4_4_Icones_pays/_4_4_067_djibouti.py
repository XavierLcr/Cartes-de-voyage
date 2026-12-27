################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.067 – Djibouti                                                           #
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


def draw_djibouti_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    Couchant sur Djibouti : les cheminées calcaires du lac Abbé fument au pied des
    volcans, une caravane afar rapporte le sel de la banquise du lac Assal. Sous
    la surface du golfe de Tadjoura glisse un requin-baleine au-dessus du corail,
    tandis qu'un francolin de Djibouti, oiseau endémique, veille sur son rocher.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (60.0, 34.0)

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

    def assombrir_bords(couleur, alpha, x=52, y=46):
        bords = QRadialGradient(QPointF(x, y), 78)
        bords.setColorAt(0.6, rgba(couleur, 0))
        bords.setColorAt(1.0, rgba(couleur, alpha))
        painter.fillRect(QRectF(0, 0, 100, 100), QBrush(bords))

    # 1.2 -- Ciel --------------------------------------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 60),
            degrade(
                0,
                0,
                0,
                56,
                "#2A2A7E",
                "#7E4AA0",
                "#E26A86",
                "#FF9E5E",
                "#FFD27E",
                "#FFEDB4",
            ),
        )
        halo(*SOLEIL, 50, 36, "#FFF2B8", 240)
        rayons(*SOLEIL, 30, 112, "#FFF2C4", 34)
        ovale(*SOLEIL, 6.4, 6.4, "#FFFCE2")
        alea = random.Random(1977)
        for x, y, l, h in (
            (38, 9, 10, 2.2),
            (82, 13, 12, 2.8),
            (48, 20, 7, 1.6),
            (96, 26, 8, 1.9),
        ):
            nuage(x, y, l, h, "#FFE9C4", "#FF9E86", "#7E4A96", alea, 26)

    # 1.3 -- Volcans et cheminées du lac Abbé ----------------------------------

    def volcans():
        alea = random.Random(1978)
        montagne(
            [(58, 47), (66, 44), (72, 46), (80, 40), (88, 45), (95, 41.6), (104, 46)],
            58,
            "#A8587E",
            "#6E3A78",
            alea,
            rugosite=0.8,
        )
        # Ardoukôba, cône noir égueulé
        cone = trace(
            (62, 56),
            (70, 47.6, 73.6, 41.6),
            (75.4, 42.8, 77.4, 42.2),
            (79.2, 41.2, 80.6, 41.8),
            (85, 49, 96, 56),
        )
        remplir(cone, degrade(62, 0, 96, 0, "#C85E62", "#7E3A5E", "#3E2450"))
        with decoupe(cone):
            for k in range(16):
                x = 66 + k * 1.8
                courbe(
                    77 + (x - 77) * 0.25,
                    42,
                    77 + (x - 77) * 0.6,
                    48,
                    x + (x - 77) * 0.3,
                    57,
                    rgba("#FFB47E" if k < 7 else "#241640", 80),
                    0.3,
                )
        ovale(77.1, 42.0, 3.4, 0.55, "#FF8A3E")
        ovale(77.3, 42.2, 2.4, 0.3, "#FFE07E")
        for k in range(6):
            halo(
                77.6 + 1.1 * k,
                40 - 2.1 * k,
                1.6 + 0.6 * k,
                1.1 + 0.42 * k,
                "#FFE2CE",
                130 - 16 * k,
            )

    def travertin(x, base, l, h, graine):
        """Cheminée de calcaire : colonnes soudées, bords rongés, vapeur au sommet."""
        alea = random.Random(graine)
        n = max(3, int(l / 1.7))
        colonnes = []
        for i in range(n):
            t = (i + 0.5) / n * 2 - 1
            colonnes.append(
                (
                    x + t * l * 0.4 + alea.uniform(-0.3, 0.3),
                    h * (1 - 0.6 * abs(t) ** 1.2) * alea.uniform(0.7, 1.06),
                    l / n * alea.uniform(0.85, 1.5),
                )
            )
        colonnes.sort(key=lambda c: -c[1])
        for cx, ch, cl in colonnes:
            g, d = [], []
            m = max(4, int(ch / 1.5))
            for k in range(m + 1):
                t = k / m
                w = cl * (0.34 + 0.86 * t**1.1) * alea.uniform(0.72, 1.24)
                g.append((cx - w, base - ch * (1 - t)))
                d.append(
                    (
                        cx + w * alea.uniform(0.86, 1.1),
                        base - ch * (1 - t) + alea.uniform(-0.2, 0.2),
                    )
                )
            forme = trace(
                (cx + cl * 0.2, base - ch - cl * alea.uniform(0.1, 0.55)), *g, *d[::-1]
            )
            gauche = SOLEIL[0] < cx
            remplir(
                forme,
                degrade(
                    cx - cl,
                    0,
                    cx + cl,
                    0,
                    *(
                        ("#FFD9A0", "#D98A72", "#6E3E6E")
                        if gauche
                        else ("#5E3868", "#B9707A", "#FFD29A")
                    )
                ),
            )
            with decoupe(forme):
                strates, clairs = QPainterPath(), QPainterPath()
                for k in range(int(ch / 0.9)):
                    y = base - k * 0.9 + alea.uniform(-0.2, 0.2)
                    lot = strates if k % 2 else clairs
                    lot.moveTo(cx - 2 * cl, y)
                    lot.quadTo(cx, y + 0.35, cx + 2 * cl, y - 0.15)
                trait(strates, rgba("#4A2458", 95), 0.2)
                trait(clairs, rgba("#FFEBC4", 80), 0.16)
                for _ in range(nombre(ch * 0.5)):
                    ovale(
                        cx + alea.uniform(-1, 1) * cl,
                        base - alea.random() * ch,
                        alea.uniform(0.1, 0.28),
                        alea.uniform(0.14, 0.4),
                        rgba("#3E1E4E", 120),
                    )

    def fumerolles():
        alea = random.Random(40)
        for x, y, d in ((9.6, 33.6, 1), (24.6, 31, 1.2), (36.4, 41, 0.8)):
            for k in range(7):
                halo(
                    x - 0.35 * k * k * 0.3 + alea.uniform(-0.3, 0.3),
                    y - 1.7 * k * d,
                    1.0 + 0.5 * k,
                    1.2 + 0.36 * k,
                    "#FFF1DE",
                    130 - 14 * k,
                )

    def lac_abbe():
        remplir(
            rect(-1, 53.4, 102, 10),
            degrade(0, 53, 0, 62, "#FFC48A", "#E98E86", "#C8788E"),
        )
        fumerolles()
        for x, b, l, h, g in (
            (3, 55.4, 7, 15, 3),
            (47, 54.6, 4.6, 6, 4),
            (17, 55, 6, 13, 9),
            (10, 56.8, 9, 23, 5),
            (34.6, 55.8, 7, 14, 6),
            (25, 57.6, 10, 26, 7),
            (41.4, 56.6, 5, 8.6, 8),
            (-0.4, 58.4, 6, 10, 10),
            (17.4, 58.6, 5, 8, 11),
        ):
            travertin(x, b, l, h, g)
        alea = random.Random(41)
        for i in range(11):  # flamants au loin
            x, y = 30 + i * 2.5 + alea.uniform(-0.5, 0.5), 58.6 + alea.uniform(
                -0.5, 0.5
            )
            ligne(x, y, x, y - 1.3, "#C8466E", 0.13)
            ovale(x, y - 1.6, 0.62, 0.4, "#FF8EA4")
            courbe(x + 0.4, y - 1.7, x + 1.0, y - 2.3, x + 0.5, y - 2.9, "#FF8EA4", 0.2)

    # 1.4 -- Banquise de sel et caravane ---------------------------------------

    def dromadaire(x, y, e, robe, ombre, marche, mene):
        """Dromadaire de bât, tourné vers la droite, chargé de plaques de sel."""
        with repere(x, y, e):
            ovale(1.5, 0.1, 10, 0.7, rgba("#5E3E7E", 100))
            for dx, a, c in (
                (-5.0, 0.9, ombre),
                (3.6, 1.2, ombre),
                (-6.0, -1.2, robe),
                (4.4, -1.1, robe),
            ):
                a = a * marche
                jambe = lisser(
                    [
                        (dx, -8.6),
                        (dx + a * 0.25 - 0.3, -5.0),
                        (dx + a * 0.8, -2.6),
                        (dx + a, -0.3),
                    ],
                    6,
                )
                remplir(ruban(jambe, (1.25, 0.72, 0.42, 0.4)), c)
                ovale(dx + a + 0.25, -0.22, 0.85, 0.34, c)
            corps = trace(
                (-7.4, -9.4),
                (-7.4, -12.4, -5.0, -13.0, -3.4, -14.0),
                (-2.0, -16.0, -0.8, -17.4, 0.4, -17.4),
                (1.8, -17.2, 2.8, -14.8, 4.0, -13.6),
                (5.6, -12.8, 6.8, -12.0, 7.8, -11.0),
                (9.2, -10.2, 10.4, -12.4, 10.8, -14.6),
                (11.2, -16.8, 11.0, -18.6, 11.8, -20.0),
                (12.6, -21.4, 14.4, -21.4, 15.6, -20.6),
                (17.0, -20.2, 17.6, -19.4, 17.4, -18.6),
                (16.6, -17.8, 15.0, -18.2, 13.9, -17.8),
                (13.4, -15, 13.0, -11.4, 10.8, -8.8),
                (9.0, -6.8, 6.8, -6.6, 5.2, -6.8),
                (1.4, -6.0, -3.6, -6.4, -6.0, -7.2),
                (-7.2, -7.8, -7.4, -8.4, -7.4, -9.4),
            )
            remplir(
                corps, degrade(-6, -8, 8, -18, ombre, robe, mix(robe, "#FFF0D0", 0.5))
            )
            with decoupe(corps):
                pelage(
                    [(-5, -12), (0, -15.4), (4, -12.6)],
                    1.8,
                    0.9,
                    -0.3,
                    1,
                    (mix(robe, "#FFF6E0", 0.5), ombre),
                    0.09,
                    2,
                    90,
                )
                halo(-1, -7.4, 8, 2.4, ombre, 170)
            courbe(-7.3, -10.6, -8.6, -8.4, -8.0, -5.8, ombre, 0.36)
            remplir(
                trace(
                    (12.4, -20.9),
                    (11.8, -22.2, 12.6, -22.8),
                    (13.4, -22.0, 13.2, -21.0),
                ),
                robe,
            )
            ovale(14.4, -20.0, 0.28, 0.26, "#1A1018")
            courbe(17.2, -18.9, 16.4, -19.0, 15.6, -18.7, "#5A3430", 0.14)
            # Bât de nattes et plaques de sel ficelées
            remplir(
                trace(
                    (-5.0, -14.6), (0, -19.6, 4.6, -14.4), (4.4, -10.4), (-4.8, -10.2)
                ),
                degrade(0, -18, 0, -10, "#C8502E", "#7E2A3E"),
            )
            for k in range(4):
                ligne(-4.8, -13.8 + k, 4.5, -13.9 + k, rgba("#FFD27E", 170), 0.2)
            for j in range(3):
                for px in (-4.6, 0.2):
                    bloc = rect(px, -15.0 + 2.1 * j, 4.4, 1.8)
                    remplir(
                        bloc,
                        degrade(
                            0, -15 + 2.1 * j, 0, -13.2 + 2.1 * j, "#FFFFFF", "#E2D2E6"
                        ),
                    )
                    trait(bloc, rgba("#A88EB8", 130), 0.12)
            for px in (-2.4, 2.4):
                ligne(px, -15.4, px, -8.6, "#7E4A36", 0.24)
            trait(trace((13.6, -21.2), (13.8, -17.9), ferme=False), "#C8322E", 0.24)
            trait(trace((16.0, -20.6), (15.6, -18.2), ferme=False), "#C8322E", 0.24)
            if mene:
                courbe(16.4, -18.6, 19.6, -13.4, mene[0], mene[1], "#8E4A36", 0.18)

    def guide_afar(x, y, e):
        """Caravanier afar en pagne et écharpe, poignard à la ceinture."""
        peau, blanc = "#5E3426", "#FFF6E6"
        with repere(x, y, e):
            ovale(1, 0.1, 3.4, 0.5, rgba("#5E3E7E", 110))
            for pts in (
                [(-0.4, -6), (-1.4, -3), (-2.2, -0.3)],
                [(0.5, -6), (1.4, -3.2), (1.9, -0.3)],
            ):
                remplir(ruban(lisser(pts, 5), (0.7, 0.5, 0.36)), peau)
                ovale(pts[2][0] + 0.35, -0.1, 0.75, 0.24, "#3A2028")
            remplir(
                trace(
                    (-1.7, -9.2), (1.6, -9.2), (2.1, -3.6), (0.4, -3.0), (-2.2, -3.4)
                ),
                degrade(-2, 0, 2, 0, "#E2D2DC", blanc, blanc),
            )
            for k in (-0.9, 0.2, 1.1):
                courbe(
                    k * 0.6, -9, k * 1.1, -6, k * 1.4, -3.4, rgba("#A88EB0", 150), 0.16
                )
            remplir(
                trace((-1.7, -13.4), (0, -14.0, 1.7, -13.4), (1.5, -9), (-1.6, -9)),
                degrade(-2, 0, 2, 0, "#C8B4C8", blanc),
            )
            remplir(
                trace(
                    (-1.9, -13.6),
                    (0, -14.4, 1.9, -13.6),
                    (2.1, -12.4),
                    (0.4, -10.4, -1.8, -8.4),
                    (-2.3, -9.6),
                    (-0.6, -12, -1.9, -13.6),
                ),
                "#C8322E",
            )
            ligne(-1.7, -9.1, 1.7, -9.1, "#7E4A2E", 0.6)
            courbe(-0.6, -9.6, 1.0, -8.6, 1.4, -7.2, "#D9B45E", 0.44)
            remplir(
                ruban(
                    lisser([(1.4, -13), (3.0, -10.8), (2.6, -8.4)], 6),
                    (0.6, 0.46, 0.36),
                ),
                peau,
            )
            remplir(
                ruban(
                    lisser([(-1.5, -13), (-3.0, -11.4), (-3.4, -9.4)], 6),
                    (0.6, 0.46, 0.36),
                ),
                peau,
            )
            ligne(3.0, -14.6, 2.2, -0.2, "#7E4A2E", 0.3)
            remplir(rect(-0.45, -14.6, 0.9, 1.2), peau)
            ovale(0.15, -15.9, 1.15, 1.4, peau)
            for k in range(9):
                a = math.radians(170 + 23 * k)
                ovale(
                    0.05 + 1.15 * math.cos(a),
                    -16.5 + 1.0 * math.sin(a),
                    0.62,
                    0.6,
                    "#241418",
                )
            ovale(0.7, -15.9, 0.15, 0.14, "#FFFFFF")

    def banquise():
        alea = random.Random(155)
        remplir(
            trace(
                (-2, 60),
                (24, 58.6, 50, 60.2),
                (78, 61.4, 102, 59.4),
                (102, 76),
                (-2, 76),
            ),
            degrade(0, 59, 0, 75, "#FFE6CE", "#FFFFFF", "#F4E4F0", "#D9C2E2"),
        )
        plaques = QPainterPath()  # polygones de sel
        for j in range(5):
            y = 61.4 + j * (1.3 + 0.55 * j)
            l = 3.0 + 1.5 * j
            for i in range(int(106 / l) + 1):
                x = -3 + i * l + (l / 2 if j % 2 else 0)
                h = 0.7 + 0.42 * j
                plaques.addPath(
                    trace(
                        *[
                            (
                                x
                                + l * 0.52 * math.cos(math.radians(60 * k + 30))
                                + alea.uniform(-0.2, 0.2),
                                y + h * math.sin(math.radians(60 * k + 30)),
                            )
                            for k in range(6)
                        ]
                    )
                )
        trait(plaques, rgba("#FFFFFF", 235), 0.36)
        trait(plaques, rgba("#C89EC8", 95), 0.12)
        lagune = trace(
            (62, 63.6),
            (74, 60.6, 88, 61.6),
            (98, 61, 103, 62),
            (103, 66.8),
            (92, 68.6, 78, 67.0),
            (66, 66.6, 62, 63.6),
        )
        remplir(lagune, degrade(0, 61, 0, 68, "#7EE9DC", "#1FB4C4", "#1488B0"))
        trait(lagune, "#FFFFFF", 0.7)
        with decoupe(lagune):
            reflets(74, 61, 68, ("#FFFFFF", "#FFE6A8"), alea, 40, 2.4)

    # 1.5 -- Golfe de Tadjoura, en coupe ---------------------------------------

    def surface(x):
        return 74.4 + 0.5 * math.sin(x * 0.42) + 0.32 * math.sin(x * 0.93 + 1)

    def golfe():
        alea = random.Random(1999)
        ligne_eau = [(x, surface(x)) for x in range(-2, 104, 2)]
        eau = trace((-2, 102), *ligne_eau, (102, 102))
        remplir(eau, degrade(0, 74, 0, 101, "#3ED2D9", "#1498C4", "#0F62A4", "#123A7E"))
        with decoupe(eau):
            for i in range(9):  # faisceaux de lumière
                x = 6 + i * 12 + alea.uniform(-3, 3)
                l = alea.uniform(1.4, 3.6)
                remplir(
                    trace((x, 73), (x + l, 73), (x + l * 2.6 - 9, 102), (x - 10, 102)),
                    degrade(0, 73, 0, 100, rgba("#E2FFF6", 95), rgba("#E2FFF6", 0)),
                )
            for _ in range(nombre(46)):
                r = alea.uniform(0.1, 0.36)
                ovale(
                    alea.uniform(0, 100),
                    alea.uniform(77, 99),
                    r,
                    r,
                    rgba("#FFFFFF", 105),
                )
        trait(trace(*ligne_eau, ferme=False), "#FFFFFF", 0.62)
        trait(
            trace(*[(x, y + 0.8) for x, y in ligne_eau], ferme=False),
            rgba("#BFF6F2", 150),
            0.3,
        )

    def requin_baleine(x, y, e):
        """Requin-baleine vu de profil, tourné vers la gauche."""
        dos, flanc, ventre = "#1E3A66", "#3E6E9E", "#E9F4F6"
        with repere(x, y, e, -3):
            remplir(
                trace(
                    (25.0, -1.6),
                    (30, -5.6, 34.4, -13.4),
                    (35.2, -13.6),
                    (34.6, -6, 31.2, -0.6),
                    (33.4, 3.4, 35.0, 7.0),
                    (31, 5.4, 26.6, 1.2),
                ),
                degrade(0, -13, 0, 7, "#4E82B0", dos),
            )
            remplir(
                trace(
                    (-4.6, 4.0), (-2.4, 7.4, 2.6, 9.6), (4.0, 9.8), (3.4, 6.6, 1.4, 3.8)
                ),
                degrade(0, 3, 0, 10, "#2A4E7E", "#16305A"),
            )
            remplir(
                trace(
                    (5.6, -5.8),
                    (8.4, -9.4, 12.0, -10.8),
                    (12.6, -10.4),
                    (11.8, -7.4, 13.4, -4.6),
                ),
                degrade(0, -11, 0, -4, "#5A90BC", dos),
            )
            remplir(
                trace((18.6, -3.6), (20.4, -5.8, 22.2, -6.2), (22.0, -4, 22.6, -2.6)),
                dos,
            )
            remplir(
                trace((14.4, 2.6), (16.6, 5.4, 19.2, 6.4), (19.2, 3.6, 18.4, 1.8)),
                "#2A4E7E",
            )
            corps = trace(
                (-24.6, -1.0),
                (-24.2, -4.4, -18.0, -6.6, -8.0, -7.0),
                (4.0, -7.4, 16.0, -4.2, 27.4, -1.8),
                (28.6, -0.8, 28.4, 0.6, 27.2, 1.0),
                (16.0, 2.6, 6.0, 5.8, -8.0, 5.8),
                (-18.0, 5.6, -23.4, 3.4, -24.6, -1.0),
            )
            remplir(corps, degrade(0, -7, 0, 6, dos, "#2F5A8C", flanc, ventre))
            with decoupe(corps):
                remplir(
                    trace(
                        (-26, 2.4),
                        (-14, 3.6, 0, 3.4),
                        (14, 2.4, 28, 0.6),
                        (28, 8),
                        (-26, 8),
                    ),
                    degrade(0, 2, 0, 6, rgba(ventre, 0), ventre),
                )
                for y2, d in ((-5.0, 0.6), (-2.6, 0.4), (-0.4, 0.2)):  # carènes
                    courbe(
                        -17,
                        y2 + d,
                        4,
                        y2 - 0.6,
                        27,
                        -0.6 + d,
                        rgba("#8EC4E2", 120),
                        0.24,
                    )
                for i in range(26):  # semis de points et de barres
                    px = -16 + i * 1.62
                    k = 1 - max(0, (px - 6) / 26)
                    if i % 2 == 0:
                        courbe(
                            px,
                            -6.6 * k,
                            px + 0.5,
                            -2.6,
                            px,
                            1.6 * k,
                            rgba("#CFE9F6", 90),
                            0.3,
                        )
                    for j in range(4):
                        py = (-5.6 + 2.2 * j + 0.5 * (i % 2)) * k
                        ovale(
                            px + 0.8,
                            py,
                            0.42 * k + 0.08,
                            0.36 * k + 0.08,
                            rgba("#F2FCFF", 235 - 34 * j),
                        )
                for i in range(nombre(60)):
                    a = random.Random(i)
                    ovale(
                        a.uniform(-24, -15),
                        a.uniform(-6, 1),
                        0.2,
                        0.18,
                        rgba("#F2FCFF", 210),
                    )
                for k in range(5):  # ouïes
                    courbe(
                        -12.6 + 1.4 * k,
                        -3.2,
                        -13.4 + 1.4 * k,
                        -0.4,
                        -12.4 + 1.4 * k,
                        2.4,
                        rgba("#0E2040", 190),
                        0.32,
                    )
            remplir(
                trace((-24.7, -1.4), (-22, 0.4, -18.4, 0.2), (-21, 1.8, -24.2, 0.2)),
                "#0E2040",
            )
            ovale(-19.6, -0.9, 0.62, 0.6, "#0E1428")
            ovale(-19.8, -1.1, 0.2, 0.2, "#FFFFFF")
            remplir(
                trace(
                    (-10.6, 2.6),
                    (-10.2, 7.6, -5.0, 11.6),
                    (-3.0, 12.9),
                    (-2.0, 13.0),
                    (-3.0, 8.4, -5.4, 3.2),
                    (-8, 2.0, -10.6, 2.6),
                ),
                degrade(-10, 2, -3, 13, "#5A90BC", flanc, dos),
            )
            for k in range(8):
                ovale(-8.4 + 0.72 * k, 4.6 + 0.98 * k, 0.26, 0.24, rgba("#F2FCFF", 215))
                ovale(-7.2 + 0.6 * k, 4.2 + 0.96 * k, 0.17, 0.17, rgba("#F2FCFF", 170))

    def poisson(x, y, e, corps, bande, sens=1):
        with repere(x, y, e, 0, sens):
            remplir(trace((2.0, 0), (3.6, -1.5), (3.2, 0), (3.6, 1.5)), bande)
            forme = trace(
                (-2.6, 0.1),
                (-1.0, -2.2, 0.8, -1.8),
                (2.0, -1.0, 2.5, 0),
                (2.0, 1.0, 0.8, 1.7),
                (-1.0, 2.0, -2.6, 0.1),
            )
            remplir(forme, corps)
            with decoupe(forme):
                for k in (-1.1, 0.4, 1.7):
                    ligne(k, -2.4, k + 0.2, 2.4, bande, 0.42)
            ovale(-1.75, -0.25, 0.26, 0.26, "#14101A")

    def recif():
        alea = random.Random(7)
        remplir(
            trace(
                (-2, 102),
                (-2, 93.6),
                (10, 92, 22, 95),
                (36, 98.4, 52, 96.4),
                (68, 95.4, 80, 97.2),
                (92, 93.4, 102, 91.6),
                (102, 102),
            ),
            degrade(0, 92, 0, 101, "#5E4A8E", "#2A2A6E"),
        )
        for x, y, r, c in (
            (4, 94, 3.4, "#E8486E"),
            (13, 95.4, 2.6, "#FF9E4E"),
            (96, 93.4, 3.6, "#F27A4E"),
            (86, 95.8, 2.8, "#D25EB4"),
            (60, 97.4, 2.2, "#FF9E4E"),
            (38, 98.4, 2.2, "#D25EB4"),
        ):
            for i in range(13):  # corail branchu
                a = math.radians(-168 + 13 * i)
                l = r * alea.uniform(0.9, 1.35)
                xb, yb = x + l * math.cos(a), y + l * math.sin(a)
                courbe(
                    x,
                    y + 1,
                    x + 0.4 * l * math.cos(a),
                    y - l * 0.2,
                    xb,
                    yb,
                    mix(c, "#2A1A5E", 0.2),
                    0.62,
                )
                ovale(xb, yb, 0.42, 0.42, mix(c, "#FFFFFF", 0.45))
        for x, y, r, c in (
            (22, 96.8, 2.4, "#8EC46E"),
            (75, 97.2, 2.6, "#F2C84E"),
            (49, 97.6, 2.0, "#4EC4B4"),
        ):  # corail cerveau
            forme = trace(
                (x - r, y + 1), (x - r, y - r, x, y - r), (x + r, y - r, x + r, y + 1)
            )
            remplir(
                forme,
                radial(
                    x - 0.3 * r,
                    y - 0.6 * r,
                    1.7 * r,
                    mix(c, "#FFFFFF", 0.4),
                    c,
                    mix(c, "#1A2A5E", 0.5),
                ),
            )
            with decoupe(forme):
                for k in range(6):
                    courbe(
                        x - r,
                        y - r + 0.7 * k,
                        x + (0.6 if k % 2 else -0.6),
                        y - r + 0.7 * k - 0.6,
                        x + r,
                        y - r + 0.7 * k,
                        rgba("#1A2A5E", 80),
                        0.2,
                    )
        for x, y, e, c, b, s in (
            (68, 90.6, 0.86, "#FFD23E", "#2A2A4E", 1),
            (74, 93, 0.7, "#FFD23E", "#2A2A4E", 1),
            (63, 94, 0.62, "#FFD23E", "#2A2A4E", 1),
            (90, 80, 0.8, "#F2722E", "#FFFFFF", -1),
            (95, 83, 0.66, "#F2722E", "#FFFFFF", -1),
            (30, 93.6, 0.7, "#4ED2F2", "#1E3E9E", -1),
            (24.6, 91.6, 0.56, "#4ED2F2", "#1E3E9E", -1),
        ):
            poisson(x, y, e, c, b, s)

    # 1.6 -- Francolin de Djibouti ---------------------------------------------

    def rocher_noir():
        alea = random.Random(18)
        roc = trace(
            (-2, 73),
            (3, 70.4, 9, 71.4),
            (15, 69.8, 21, 72.0),
            (24.6, 73.4, 23.6, 77),
            (20.0, 80.4, 19.4, 84.6),
            (15.6, 87.6, 14.6, 91.6),
            (9, 95, -2, 97),
        )
        remplir(roc, degrade(0, 70, 22, 88, "#8E5E78", "#54385E", "#2A2450"))
        with decoupe(roc):
            for _ in range(nombre(70)):
                x, y = alea.uniform(-1, 24), alea.uniform(70, 96)
                r = alea.uniform(0.4, 1.7)
                remplir(
                    trace(
                        (x - r, y),
                        (x - 0.3 * r, y - 0.6 * r),
                        (x + r, y - 0.1 * r),
                        (x + 0.4 * r, y + 0.6 * r),
                    ),
                    rgba(alea.choice(("#C88E9A", "#1E1A40", "#6E4A6E")), 70),
                )
            remplir(
                rect(-2, 75, 30, 24),
                degrade(0, 75, 0, 97, rgba("#1498C4", 60), rgba("#0F4A8E", 190)),
            )
        trait(
            trace((-2, 73), (3, 70.4, 9, 71.4), (15, 69.8, 21, 72.0), ferme=False),
            rgba("#FFD2B0", 190),
            0.4,
        )
        herbes(46, (15, 71, 23, 73), 4.2, ("#E9C46E", "#B98E4E", "#FFE4A0"), alea, 0.3)

    def francolin(x, y, e):
        brun, sombre, creme = "#6E4A44", "#33222E", "#FFF1DC"
        alea = random.Random(26)
        with repere(x, y, e):
            halo(0, 0.3, 7, 0.9, "#1A1030", 190)
            for i in range(5):  # queue
                plume(
                    -6.0,
                    -9.4,
                    122 + 9 * i,
                    8.0,
                    1.3,
                    (sombre, brun)[i % 2],
                    rgba(creme, 110),
                )
            for px, d in ((-0.6, 0), (2.0, 0.5)):  # pattes jaunes
                ligne(px, -5.4, px + d, -0.5, "#E9B43E", 0.72)
                for k in (-0.3, 0.9, 1.8):
                    ligne(px + d, -0.5, px + d + k, 0.1, "#D99A2E", 0.42)
                ligne(px + d - 0.1, -2.0, px + d - 0.8, -2.3, "#D99A2E", 0.34)
            corps = trace(
                (-7.4, -9.4),
                (-8.4, -14.6, -3.0, -17.8),
                (0.4, -19.6, 1.6, -23.4),
                (5.2, -23.6, 5.4, -21.0),
                (7.8, -16.4, 6.8, -11.0),
                (5.0, -4.6, -0.6, -4.8),
                (-5.4, -5.4, -7.4, -9.4),
            )
            remplir(corps, degrade(-7, 0, 7, 0, sombre, brun, "#8E6A5E"))
            with decoupe(corps):
                for j in range(14):  # plumage écaillé, flammèches crème
                    for i in range(12):
                        px = -7.6 + i * 1.3 + 0.65 * (j % 2) + alea.uniform(-0.15, 0.15)
                        py = -21.4 + j * 1.24
                        plume(
                            px,
                            py,
                            104 - 3 * i,
                            1.8,
                            0.62,
                            mix(sombre, brun, alea.random()),
                        )
                        ligne(
                            px, py + 0.35, px + 0.03, py + 1.5, creme, 0.24 + 0.014 * j
                        )
            aile = trace(
                (-7.8, -10.0),
                (-7.2, -15.2, -2.0, -16.2),
                (2.0, -15.6, 1.4, -11.2),
                (-0.4, -7.4, -6.6, -7.2),
                (-8.8, -7.4, -7.8, -10.0),
            )
            remplir(aile, degrade(-8, -16, 1, -7, "#8E5E4E", brun, sombre))
            with decoupe(aile):
                for j in range(5):
                    for i in range(6):
                        px, py = 0.4 - i * 1.5 - 0.7 * (j % 2), -15.4 + j * 1.8
                        plume(
                            px,
                            py,
                            132,
                            2.7,
                            0.9,
                            mix("#A8705A", sombre, 0.25 + 0.1 * j),
                            creme,
                        )
            tete = trace(
                (1.4, -21.6),
                (0.6, -26.0, 3.6, -26.4),
                (6.6, -26.2, 6.6, -23.6),
                (6.4, -21.4, 4.6, -20.8),
                (2.4, -20.2, 1.4, -21.6),
            )
            remplir(tete, degrade(1, -26, 6, -21, "#A89A9A", "#6E5A62", sombre))
            remplir(
                trace(
                    (0.9, -24.0),
                    (1.4, -26.8, 3.8, -26.8),
                    (6.4, -26.4, 6.6, -24.6),
                    (4.4, -25.6, 0.9, -24.0),
                ),
                "#B0503A",
            )
            remplir(
                trace((2.2, -23.6), (4.4, -24.8, 6.6, -24.2), (5.0, -23.2, 2.4, -22.6)),
                "#201622",
            )
            remplir(
                trace((6.2, -24.6), (8.4, -24.4, 8.9, -22.8), (7.6, -23.0, 6.3, -22.8)),
                degrade(6, 0, 9, 0, "#3A2A34", "#8E7A72"),
            )
            ligne(6.4, -22.9, 8.0, -23.0, "#E9B43E", 0.34)
            oeil(4.4, -23.9, 0.62, "#8E4A2A")
            for _ in range(nombre(26)):
                px, py = alea.uniform(2, 6), alea.uniform(-22.4, -20.4)
                ligne(px, py, px, py + 0.4, creme, 0.16)

    # 1.7 -- Drapeau -----------------------------------------------------------

    def drapeau():
        l, h = 19.5, 13.0
        with cadre_drapeau(l, h):
            painter.fillRect(QRectF(0, 0, l, h / 2), QColor("#6AB2E7"))
            painter.fillRect(QRectF(0, h / 2, l, h / 2), QColor("#12AD2B"))
            remplir(trace((0, 0), (l * 0.5774, h / 2), (0, h)), "#FFFFFF")
            remplir(etoile(l * 0.2209, h * 0.5141, h * 0.1354), "#D7141A")

    # 1.8 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        volcans()
        lac_abbe()
        volee(((40, 30, 0.8), (44, 28, 0.6), (47, 31, 0.5)), "#7E3A6E")
        banquise()
        dromadaire(32.4, 70.0, 0.56, "#B97E5A", "#7E4A4E", 1.0, (20.6, -16.0))
        dromadaire(44.6, 70.6, 0.62, "#D9A878", "#965E56", -1.0, (19.0, -16.0))
        dromadaire(58.4, 71.4, 0.68, "#C98E62", "#7E4A4E", 1.0, (19.8, -13.0))
        guide_afar(74.0, 72.0, 0.72)
        golfe()
        recif()
        requin_baleine(54, 87.0, 0.86)
        rocher_noir()
        francolin(11.2, 71.4, 0.98)
        assombrir_bords("#160E40", 95)
        drapeau()
    finally:
        painter.restore()
