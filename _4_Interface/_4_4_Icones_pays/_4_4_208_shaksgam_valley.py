################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.208 – Vallée de Shaksgam                                                 #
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


def draw_shaksgam_valley_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    En 1937, les cartes gardaient encore un grand blanc au nord du K2 ; l'expédition d'Eric Shipton
    partit le remplir, d'où le titre de son livre, « Blank on the Map ». Ici, l'explorateur
    peint donc le paysage à mesure : à gauche tout est en couleurs, à droite il ne reste que le papier
    et le crayon. Une panthère des neiges à moitié coloriée réclame la suite, un chameau de Bactriane
    porte les pots de peinture. Aiguilles de glace, rivière en tresses ; frise en bord de carte.
    Vallée disputée : pas de drapeau.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (12.0, 13.0)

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

    def rocher(x, y, rx, ry, clair, moyen, sombre, alea):
        """Bloc de pierre : arêtes irrégulières, facettes, fissures et grain."""
        n = 11
        pts = []
        for i in range(n):
            a = i * 2 * math.pi / n + alea.uniform(-0.16, 0.16)
            k = alea.uniform(0.86, 1.08)
            pts.append(
                (
                    x + rx * k * math.cos(a),
                    y
                    + ry * k * (math.sin(a) if math.sin(a) < 0 else 0.8 * math.sin(a)),
                )
            )
        bloc = trace(*pts)
        ux = vers_soleil(x, y)[0]
        remplir(
            bloc,
            degrade(
                x + ux * rx,
                y - ry,
                x - ux * rx * 0.6,
                y + ry * 0.8,
                moyen,
                mix(moyen, sombre, 0.55),
                sombre,
            ),
        )
        with decoupe(bloc):
            cx, cy = x + rx * 0.12 * ux, y - ry * 0.12
            for i in range(n):
                (xa, ya), (xb, yb) = pts[i], pts[(i + 1) % n]
                v = ((xa + xb) / 2 - x) / rx * ux - ((ya + yb) / 2 - y) / ry * 0.9
                if v > 0.35:
                    remplir(
                        trace(
                            (xa, ya),
                            (xb, yb),
                            (cx + (xb - cx) * 0.42, cy + (yb - cy) * 0.42),
                            (cx + (xa - cx) * 0.5, cy + (ya - cy) * 0.5),
                        ),
                        rgba(
                            clair, 130 + 90 * min(1, v - 0.35) + alea.uniform(-25, 25)
                        ),
                    )
                elif v < -0.4:
                    remplir(trace((xa, ya), (xb, yb), (cx, cy)), rgba(sombre, 80))
            for _ in range(nombre(rx * ry * 1.6)):
                ovale(
                    x + alea.uniform(-rx, rx),
                    y + alea.uniform(-ry, ry),
                    alea.uniform(0.06, 0.2),
                    alea.uniform(0.05, 0.13),
                    rgba(alea.choice((clair, sombre)), 120),
                )
            for _ in range(2):
                i = alea.randrange(n)
                trait(
                    trace(
                        *zigzag(
                            *pts[i],
                            x + alea.uniform(-0.4, 0.4) * rx,
                            y + alea.uniform(-0.2, 0.5) * ry,
                            5,
                            0.08 * rx,
                            alea
                        ),
                        ferme=False
                    ),
                    rgba(sombre, 190),
                    0.12,
                )

    def assombrir_bords(couleur, alpha, x=52, y=46):
        bords = QRadialGradient(QPointF(x, y), 78)
        bords.setColorAt(0.6, rgba(couleur, 0))
        bords.setColorAt(1.0, rgba(couleur, alpha))
        painter.fillRect(QRectF(0, 0, 100, 100), QBrush(bords))

    # 1.2 -- Le blanc de la carte ----------------------------------------------

    def ondule(cx, cy, rx, ry, graine, k=1.0):
        """Courbe de niveau, un peu irrégulière."""
        pts = []
        for i in range(25):
            a = 2 * math.pi * i / 24
            d = (
                1
                + 0.08 * math.sin(3 * a + graine)
                + 0.06 * math.sin(5 * a + 2 * graine)
            )
            pts.append((cx + k * d * rx * math.cos(a), cy + k * d * ry * math.sin(a)))
        return trace(*lisser(pts, 5))

    def papier():
        """Feuille quadrillée, relief esquissé au crayon."""
        gris, clair = "#6E6A82", "#B2AABE"
        painter.fillRect(
            QRectF(0, 0, 100, 100),
            degrade(40, 0, 100, 90, "#FFFAEA", "#FBF0D6", "#F2E2C2"),
        )
        grille = QPainterPath()
        for k in range(11):
            grille.moveTo(9.6 * k + 1.4, 0)
            grille.lineTo(9.6 * k + 1.4, 93)
            grille.moveTo(0, 9.6 * k + 3.0)
            grille.lineTo(100, 9.6 * k + 3.0)
        trait(grille, "#DCCFC2", 0.22)
        # Les sommets encore à peindre
        for pts in (
            [(50, 24), (54, 31), (57, 34), (61, 41), (66, 45), (71, 51)],
            [
                (60, 48),
                (65, 38),
                (67.6, 39.6),
                (71, 35.4),
                (75, 38),
                (77.6, 36),
                (83, 43),
                (86, 41),
                (92, 50),
            ],
            [(80, 47), (86.4, 36), (89, 38), (94, 29.4), (98, 35), (101, 38)],
        ):
            trait(trace(*pts, ferme=False), gris, 0.62)
        for pts in (
            [(71, 35.4), (70.4, 39), (72.4, 42), (71, 47)],
            [(94, 29.4), (93, 37), (95.4, 42), (94, 48)],
            [(77.6, 36), (78.6, 40), (77.4, 44)],
        ):
            trait(trace(*pts, ferme=False), clair, 0.4)
        hachures = QPainterPath()
        for x, y, n in ((72.6, 38.4, 5), (94.8, 33.6, 8), (66.4, 41.6, 5)):
            for k in range(n):
                hachures.moveTo(x + 0.55 * k, y + 1.5 * k)
                hachures.lineTo(x + 0.55 * k + 2.6, y + 1.5 * k + 1.8)
        trait(hachures, clair, 0.34)
        for cx, cy, rx, ry, g in (
            (92.0, 62.0, 12.0, 5.4, 1),
            (70.0, 58.4, 8.6, 3.4, 4),
        ):
            for k in (1.0, 0.76, 0.52, 0.28):
                trait(ondule(cx, cy, rx, ry, g, k), clair, 0.36)
        for d in (0.0, 3.0):  # la rivière, deux traits seulement
            trait(
                trace(
                    (54 + d, 62),
                    (70 + d, 66, 74 + d, 76),
                    (78 + d, 86, 101, 90 - d),
                    ferme=False,
                ),
                clair,
                0.4,
            )
        # Rose des vents
        with repere(85.6, 14.4, 1):
            for r in (8.0, 6.9):
                p = QPainterPath()
                p.addEllipse(QPointF(0, 0), r, r)
                trait(p, gris, 0.34)
            for k in range(8):
                with repere(0, 0, 1 if k % 2 == 0 else 0.66, 45 * k):
                    remplir(
                        trace((0, -6.6), (1.3, -1.3), (0, 0)),
                        "#C2463E" if k == 0 else gris,
                    )
                    trait(trace((0, -6.6), (-1.3, -1.3), (0, 0)), gris, 0.3)
            trait(
                trace(
                    (-1.1, -9.0), (-1.1, -11.6), (1.1, -9.0), (1.1, -11.6), ferme=False
                ),
                "#C2463E",
                0.6,
            )

    # 1.3 -- Ce qui est déjà peint ---------------------------------------------

    def zone_peinte():
        """Grand aplat au bord frangé, plus le dernier coup de pinceau."""
        alea = random.Random(1937)
        bord = [
            (56, -2),
            (59, 5),
            (55, 12),
            (58, 19),
            (54.6, 26),
            (56, 40),
            (53.6, 47),
            (57, 54),
            (54, 61),
            (57.6, 68),
            (55, 76),
            (59, 84),
            (56.6, 95),
        ]
        pts = []
        for (xa, ya), (xb, yb) in zip(bord, bord[1:]):
            for k in range(5):
                t = k / 5
                pts.append(
                    (xa + (xb - xa) * t + alea.uniform(-0.9, 0.9), ya + (yb - ya) * t)
                )
        zone = trace((-2, -2), *pts, (56, 96), (-2, 96))
        coup = [(50, 25.6), (62, 24.6), (77, 23.8)]
        for k in range(6):  # poils du pinceau
            coup += [(82.4 - 1.5 * (k % 2) + alea.uniform(-0.6, 0.6), 24.2 + 1.5 * k)]
        zone.addPath(trace(*coup, (70, 33.4), (50, 36.0)))
        zone.setFillRule(Qt.FillRule.WindingFill)
        return zone

    def ciel_et_k2():
        painter.fillRect(
            QRectF(0, 0, 100, 62),
            degrade(0, 0, 0, 56, "#0E3E96", "#2E7ECE", "#8ECEF0", "#EAF6F2"),
        )
        x, y = SOLEIL
        rayons(x, y, 24, 130, "#FFF6CE", 62)
        halo(x, y, 24, 22, "#FFF2B2", 240)
        ovale(x, y, 5.6, 5.6, "#FFFDE8")
        alea = random.Random(8611)
        nuage(13.0, 31.0, 9.0, 2.8, "#FFFFFF", "#F2F6FF", "#92BEE2", alea, 24)
        montagne(
            ((-8, 46), (2, 39), (7, 42), (14, 37.4), (22, 47)),
            60,
            "#C28E7A",
            "#6E5282",
            alea,
            ("#FFFFFF", "#A2BAE6"),
            43.0,
            0.8,
        )
        montagne(
            (
                (16, 47),
                (22.0, 36.4),
                (24.4, 37.6),
                (38.0, 7.4),
                (47.6, 25.0),
                (50.0, 24.0),
                (71, 51),
            ),
            60,
            "#8E7EA2",
            "#3E4482",
            alea,
            ("#FFFFFF", "#8EAEE6"),
            50.0,
            1.1,
        )
        nuage(
            49.0, 14.6, 5.4, 1.8, "#FFFFFF", "#F6F8FF", "#A2C6EA", alea, 18
        )  # panache du sommet
        brume(44, 14, "#EAF2F6", 150)

    def vallee():
        """Aiguilles de glace, puis rivière en tresses sur les graviers."""
        alea = random.Random(26)
        remplir(
            trace(
                (-1, 50.0),
                (10, 48.4, 18, 54.0),
                (26, 58.6, 40, 59.0),
                (56, 58.0, 101, 60.0),
                (101, 95),
                (-1, 95),
            ),
            degrade(0, 50, 0, 93, "#D2A28A", "#E2C2A2", "#C29A7E", "#A27A6A"),
        )
        remplir(
            trace(
                (14, 60), (34, 55.0, 62, 53.0), (82, 51, 101, 53), (101, 62), (14, 62)
            ),
            degrade(0, 53, 0, 62, "#A87E8E", "#C29A8E"),
        )
        for x, h, l in (
            (1, 10, 3.4),
            (6, 13, 3.8),
            (11, 11, 3.4),
            (15.6, 14.6, 4.0),
            (20.6, 11.6, 3.4),
            (25, 9.4, 3.0),
            (29.0, 7.0, 2.4),
            (3.4, 8, 3.2),
            (8.8, 9, 3.2),
            (18.2, 9, 3.2),
            (23.0, 7.4, 2.8),
        ):
            y = 64.0 + 0.4 * alea.random()
            a = x + alea.uniform(-0.6, 0.6)
            remplir(
                trace(
                    (x - l, y),
                    (x - 0.5 * l, y - 0.6 * h, a, y - h),
                    (x + 0.4 * l, y - 0.5 * h, x + l, y),
                    (x, y + 0.8, x - l, y),
                ),
                degrade(x - l, 0, x + l, 0, "#FFFFFF", "#CEEEFA", "#6EB2E2"),
            )
            remplir(
                trace(
                    (a, y - h),
                    (x + 0.4 * l, y - 0.5 * h, x + l, y),
                    (x + 0.2 * l, y + 0.4),
                    (x + 0.1 * l, y - 0.5 * h, a, y - h),
                ),
                rgba("#3E86CE", 120),
            )
        for pts, w in (
            (
                [
                    (60, 60.6),
                    (48, 62.6),
                    (42, 66.4),
                    (50, 71.6),
                    (47, 78),
                    (40, 86),
                    (46, 95),
                ],
                (0.3, 0.9, 1.6, 2.0, 2.4, 3.0, 4.0),
            ),
            (
                [
                    (56, 61.4),
                    (36, 65.0),
                    (30, 69.0),
                    (36, 74.0),
                    (44, 80.0),
                    (54, 86),
                    (60, 95),
                ],
                (0.2, 0.7, 1.2, 1.4, 1.6, 2.0, 2.6),
            ),
        ):
            axe = lisser(pts, 9)
            remplir(ruban(axe, [v * 1.35 for v in w]), "#F2DEC2")
            remplir(ruban(axe, w), "#5EC2CE")
            remplir(ruban(axe, w, -0.2, 0.5), rgba("#FFFFFF", 110))
        for _ in range(nombre(150)):
            p = alea.random()
            ovale(
                alea.uniform(0, 62),
                66 + 27 * p,
                0.3 + 0.5 * p,
                0.2 + 0.3 * p,
                rgba(alea.choice(("#8E6A62", "#FFF2DA", "#B28E7E")), 190),
            )
        for x, y, e in ((3.4, 75.0, 1.0), (45.0, 90.4, 1.2)):
            rocher(x, y, 2.8 * e, 1.7 * e, "#F2D2B2", "#B28A76", "#6E4E5A", alea)

    # 1.4 -- Le chameau aux pots de peinture -----------------------------------

    def pot(x, y, e, couleur):
        """Seau de peinture qui a débordé."""
        with repere(x, y, e):
            remplir(
                trace((-2.6, -5.2), (2.6, -5.2), (2.2, 0), (0, 0.7, -2.2, 0)),
                degrade(-2.6, 0, 2.6, 0, "#FFFFFF", "#D2D6E2", "#8E92AE"),
            )
            remplir(
                trace(
                    (-2.7, -5.2),
                    (2.7, -5.2),
                    (2.5, -3.4),
                    (1.6, -1.6, 1.0, -3.2),
                    (0.2, -0.4, -0.5, -3.0),
                    (-1.4, -2.0, -1.9, -3.2),
                    (-2.4, -3.4),
                ),
                couleur,
            )
            ovale(0, -5.2, 2.7, 0.86, mix(couleur, "#FFFFFF", 0.25))
            trait(
                trace((-2.6, -5.0), (0, -9.4, 2.6, -5.0), ferme=False), "#6E6A7E", 0.36
            )

    def jambe(x, y, dx, ton, clair):
        """Longue patte à gros genou."""
        remplir(
            ruban(
                lisser([(x, y), (x + dx, y + 6.4), (x + 0.4 * dx, y + 12.4)], 8),
                (2.5, 1.5, 1.1),
            ),
            degrade(x - 2, 0, x + 2.4, 0, clair, ton),
        )
        ovale(x + dx, y + 6.6, 1.7, 1.8, ton)
        remplir(
            trace(
                (x + 0.4 * dx - 1.4, y + 11.6),
                (x + 0.4 * dx + 1.2, y + 11.6),
                (x + 0.4 * dx + 2.8, y + 14.0),
                (x + 0.4 * dx - 1.8, y + 14.0),
            ),
            mix(ton, "#3E2430", 0.35),
        )

    def chameau():
        """Chameau de Bactriane, deux bosses et beaucoup de patience ; origine entre les pieds."""
        clair, ton, ombre, brun = "#F6CE92", "#D69C5E", "#9A6244", "#7E4A36"
        ovale(1, 0.4, 19, 2.0, rgba("#5E3E4E", 120))
        for x, dx in ((-9.4, -1.2), (9.0, 0.8)):
            jambe(x, -14, dx, "#8E5A42", "#A26E4E")
        trait(
            trace((-15.6, -22.0), (-19.4, -18.0, -17.6, -11.0), ferme=False), ombre, 1.3
        )
        ovale(-17.4, -10.0, 1.3, 2.4, brun)
        corps = trace(
            (-15.6, -16),
            (-17.6, -24.0, -12.4, -26.4),
            (-11.6, -34.4, -7.2, -34.6),
            (-3.0, -34.4, -2.2, -26.6),
            (0, -25.8, 1.4, -26.8),
            (2.2, -35.2, 6.6, -35.4),
            (10.4, -35.0, 11.2, -26.0),
            (14.0, -22.4, 16.0, -26.0),
            (17.6, -30.0, 17.6, -36.0),
            (17.8, -40.4, 21.6, -40.4),
            (24.6, -40.2, 26.0, -37.4),
            (29.0, -36.4, 28.6, -33.8),
            (27.6, -31.6, 23.8, -32.4),
            (22.8, -30.0, 22.6, -25.0),
            (21.8, -14.6, 12.6, -13.4),
            (4, -11.4, -4, -12.4),
            (-12, -11.6, -15.6, -16),
        )
        remplir(corps, degrade(0, -38, 0, -11, clair, ton, ombre))
        with decoupe(corps):
            for x in (-7.2, 6.6):  # toupet des bosses
                ovale(x, -34.8, 4.0, 4.0, rgba(brun, 200))
            ovale(17.4, -14.8, 7.6, 5.4, rgba(brun, 190))
            ovale(-13.0, -13.4, 5.0, 4.6, rgba(ombre, 170))
        for x, dx in ((-12.4, 1.2), (12.4, -0.6)):
            jambe(x, -14, dx, ton, clair)
        for x, sommet in ((-7.2, -36.4), (6.6, -37.2)):  # toupets
            for k, d in enumerate((-2.6, -1.3, 0, 1.3, 2.6)):
                remplir(
                    trace(
                        (x + d - 1.0, -33.4),
                        (
                            x + d - 0.8,
                            sommet + 0.35 * abs(d),
                            x + 1.35 * d - 0.7,
                            sommet + 0.5 * abs(d) - 0.6,
                        ),
                        (x + d + 0.9, sommet + 1.4, x + d + 1.0, -33.4),
                    ),
                    brun if k % 2 else "#94583E",
                )
        for k, (x, y, l) in enumerate(
            (
                (22.2, -24.6, 5.2),
                (21.4, -20.4, 5.8),
                (19.8, -17.0, 6.0),
                (17.6, -15.0, 5.4),
                (15.2, -14.2, 4.6),
                (12.8, -14.0, 3.8),
            )
        ):  # barbe d'hiver
            remplir(
                trace(
                    (x + 0.6, y - 3.4),
                    (x + 0.8, y + 0.4 * l, x - 1.0, y + l),
                    (x - 2.4, y + 0.3 * l, x - 3.2, y - 2.0),
                ),
                "#94583E" if k % 2 else brun,
            )
        # Tête
        remplir(
            trace(
                (18.0, -38.6), (15.6, -41.0, 17.4, -42.4), (20.0, -41.4, 20.0, -39.6)
            ),
            ombre,
        )
        for k in range(5):
            ovale(18.6 + 0.9 * k, -40.6 - 0.4 * math.sin(k), 1.3, 1.2, brun)
        ovale(23.0, -37.6, 1.3, 1.2, "#FFFFFF")
        ovale(23.4, -37.5, 0.75, 0.85, "#2A1626")
        remplir(
            trace(
                (21.4, -38.4), (23.0, -40.0, 24.6, -38.2), (23.0, -38.6, 21.4, -38.4)
            ),
            ton,
        )
        ovale(27.4, -35.6, 0.5, 0.36, "#5E2E2E")
        trait(
            trace((23.6, -33.4), (26.0, -32.8, 28.2, -34.2), ferme=False),
            "#7E4236",
            0.5,
        )
        trait(
            trace(
                (20.0, -39.4),
                (20.8, -35.4, 23.8, -34.0),
                (25.6, -34.6, 26.2, -37.0),
                ferme=False,
            ),
            "#C2362E",
            0.6,
        )
        # Tapis et chargement
        tapis = trace(
            (-3.4, -27.4),
            (0, -25.6, 2.4, -27.4),
            (4.2, -20.0, 3.6, -14.0),
            (0, -13.0, -4.6, -14.0),
            (-4.8, -20.0, -3.4, -27.4),
        )
        remplir(tapis, "#C2362E")
        with decoupe(tapis):
            for y in (-23.0, -17.0):
                for k in range(5):
                    remplir(
                        trace(
                            (-5 + 2.4 * k, y - 1.4),
                            (-3.8 + 2.4 * k, y),
                            (-5 + 2.4 * k, y + 1.4),
                            (-6.2 + 2.4 * k, y),
                        ),
                        "#FFD25E" if k % 2 else "#FFFFFF",
                    )
            remplir(rect(-6, -14.8, 12, 1.4), "#FFD25E")
        for k, (x, y, a) in enumerate(
            ((-1.8, -27.6, -24), (1.0, -27.8, 8), (-0.4, -29.0, -8))
        ):  # cartes roulées
            with repere(x, y, 1, a):
                remplir(
                    rect(-1.1, -8.0, 2.2, 9.4),
                    degrade(-1.1, 0, 1.1, 0, "#FFFFFF", "#F2E2C2", "#C2AE8E"),
                )
                remplir(rect(-1.2, -4.4, 2.4, 0.9), "#C2463E")
                ovale(0, -8.0, 1.1, 0.4, "#E2CEAA")
        ligne(-9.4, -20.4, 9.0, -20.4, "#6E3E36", 0.9)
        for x, c in ((-7.4, "#2E7ECE"), (-1.0, "#FFFFFF"), (5.8, "#D2743E")):
            pot(x, -11.6, 1.0, c)

    # 1.5 -- L'explorateur -----------------------------------------------------

    def membre(points, largeurs, couleur):
        """Bras ou jambe, articulation arrondie."""
        p = ruban(lisser(points, 8), largeurs)
        p.addEllipse(QPointF(*points[0]), largeurs[0], largeurs[0])
        p.setFillRule(Qt.FillRule.WindingFill)
        remplir(p, couleur)

    def explorateur():
        """Tenue des années trente, tournée vers le blanc ; origine entre les pieds."""
        ovale(0, 0.4, 9, 1.4, rgba("#5E3E4E", 120))
        for s, c in (
            (1, "#6E5A52"),
            (-1, "#9A7E62"),
        ):  # knickers et grosses chaussettes
            membre(
                [(1.8 * s, -17), (3.0 * s, -11.6), (3.0 * s, -8.4)], (3.2, 3.2, 2.2), c
            )
            remplir(
                trace(
                    (1.4 * s, -9.0), (4.8 * s, -9.0), (4.4 * s, -1.6), (1.8 * s, -1.6)
                ),
                "#E2D2B2" if s < 0 else "#B2A28E",
            )
            for y in (-7.4, -5.4):
                ligne(1.8 * s, y, 4.6 * s, y, "#C2463E", 0.7)
            remplir(
                trace(
                    (3.0 * s - 2.1, -2.6),
                    (3.0 * s + 1.4, -2.6),
                    (3.0 * s + 4.2, -1.6, 3.0 * s + 4.0, 0.5),
                    (3.0 * s - 2.2, 0.5),
                ),
                "#5E3230",
            )
        veste = trace(
            (-4.6, -15),
            (-6.0, -25.0, -4.4, -29.4),
            (0, -31.0, 4.4, -29.4),
            (6.0, -25.0, 4.8, -15),
            (0, -13.4, -4.6, -15),
        )
        remplir(veste, degrade(-6, 0, 6, 0, "#5E8A6E", "#3E6A5A", "#264A4A"))
        remplir(trace((-1.6, -30.2), (1.8, -30.2), (0.4, -24.4)), "#FFF6E2")
        remplir(rect(-5.2, -19.4, 10.4, 1.6), "#6E3E2E")
        remplir(rect(-0.9, -19.7, 1.9, 2.2), "#FFD25E")
        for x in (-3.4, 3.0):
            remplir(rect(x - 1.2, -17.0, 2.6, 2.2), rgba("#1E3E3E", 110))

    def tete_explorateur():
        peau, ombre = "#F2B48C", "#C27E66"
        remplir(ruban([(0.2, -29), (0.4, -32.4)], (1.9, 1.8)), ombre)
        with repere(0.6, -36.0, 1, -7):
            ovale(-4.4, 0.6, 1.0, 1.4, ombre)
            ovale(0, 0, 4.6, 5.0, degrade(-5, 0, 5, 0, ombre, peau, "#FFD2AE"))
            remplir(
                trace(
                    (-4.4, 1.0),
                    (-4.4, 5.6, 0.6, 5.8),
                    (4.6, 5.4, 4.6, 1.4),
                    (3.0, 2.8, 1.2, 1.8),
                    (-2.0, 3.4, -4.4, 1.0),
                ),
                "#8E4E32",
            )
            courbe(0.0, 3.4, 1.6, 4.6, 3.2, 3.2, "#FFE2D2", 0.7)
            remplir(
                trace((1.8, -1.0), (4.8, 0.6, 3.6, 1.5), (2.4, 1.7, 1.8, 1.2)),
                "#DE8E6E",
            )
            for px in (0.2, 3.2):
                ovale(px, -0.8, 1.05, 1.15, "#FFFFFF")
                ovale(px + 0.35, -1.1, 0.6, 0.7, "#2A1626")
            # Bonnet et lunettes de glacier relevées
            remplir(
                trace(
                    (-5.0, -1.4),
                    (-5.8, -8.0, 0, -8.2),
                    (5.6, -8.0, 4.9, -1.8),
                    (0, -4.0, -5.0, -1.4),
                ),
                degrade(-5, 0, 5, 0, "#A82E32", "#E2524A"),
            )
            for k in range(5):
                ligne(
                    -3.6 + 1.8 * k,
                    -4.0,
                    -2.8 + 1.4 * k,
                    -7.2,
                    rgba("#7E1626", 130),
                    0.36,
                )
            ovale(0, -8.8, 1.8, 1.7, "#FFF2DE")
            trait(
                trace((-5.0, -3.0), (0, -5.4, 5.0, -3.2), ferme=False), "#4E2E2E", 0.8
            )
            for px in (-0.4, 3.0):
                ovale(px, -4.7, 1.55, 1.3, "#4E2E2E")
                ovale(px, -4.7, 1.1, 0.9, "#5ECEE2")

    def pinceau():
        """Aussi long que lui, chargé de bleu."""
        ligne(-2.6, -11.0, 15.0, -49.6, "#8E4E32", 1.7)
        ligne(-2.9, -11.2, 14.7, -49.8, "#E2A25E", 0.8)
        with repere(15.0, -49.6, 1, 24):
            remplir(
                rect(-2.0, -4.4, 4.0, 5.0),
                degrade(-2, 0, 2, 0, "#F2F2FA", "#A2A6BE", "#6E728E"),
            )
            ligne(-2.0, -2.0, 2.0, -2.0, "#5E627E", 0.3)
            touffe = trace(
                (-2.1, -4.2),
                (-4.0, -8.6, -2.2, -12.0),
                (-1.0, -14.4, 1.2, -15.6),
                (1.2, -13.2, 2.2, -11.0),
                (3.6, -7.6, 2.1, -4.2),
            )
            remplir(touffe, degrade(0, -4, 0, -15, "#6E3E2E", "#2E7ECE", "#4EA2EA"))
            for k in range(4):
                courbe(
                    -1.4 + 0.9 * k,
                    -5.0,
                    -2.2 + 1.3 * k,
                    -9.0,
                    -0.6 + 0.6 * k,
                    -13.0,
                    rgba("#FFFFFF", 110),
                    0.3,
                )

    def bras_explorateur():
        peau = "#F2B48C"
        membre([(4.0, -26.8), (9.2, -25.0), (8.0, -32.0)], (2.5, 2.1, 1.5), "#264A4A")
        membre(
            [(-3.8, -27.0), (-7.0, -20.0), (-0.6, -17.0)],
            (2.6, 2.2, 1.6),
            degrade(-8, 0, 0, 0, "#6E9A7E", "#3E6A5A"),
        )
        ovale(8.0, -33.6, 1.9, 1.8, peau)
        ovale(0.4, -17.0, 1.9, 1.8, peau)

    # 1.6 -- La panthère des neiges --------------------------------------------

    def panthere(couleur):
        """Assise de face, pattes croisées ; en couleurs ou au simple trait."""
        gris = "#7E7A92"

        def forme(p, teinte, ep=0.5):
            remplir(p, teinte if couleur else "#FFFDF2")
            if not couleur:
                trait(p, gris, ep)

        def tache(x, y, r, a=0.0):
            with repere(x, y, 1, a):
                p = QPainterPath()
                p.addEllipse(QPointF(0, 0), r, 0.76 * r)
                trait(
                    p, "#3E3650" if couleur else "#B2AEC2", 0.3 * r if couleur else 0.26
                )
                if couleur:
                    ovale(0, 0, 0.45 * r, 0.32 * r, "#B2A292")

        corps = trace(
            (-6.4, -27),
            (-11.6, -20.0, -12.4, -8.0),
            (-13.4, 0.6, -5.0, 0.8),
            (5.0, 0.8),
            (13.4, 0.6, 12.4, -8.0),
            (11.6, -20.0, 6.4, -27),
        )
        forme(corps, degrade(-12, 0, 12, 0, "#9A90AE", "#CEC4D2", "#C2B8C8"))
        for x, y, r, a in (
            (-9.6, -8.6, 1.9, 20),
            (-9.0, -14.6, 1.7, -30),
            (-7.6, -20.0, 1.5, 10),
            (9.6, -8.6, 1.9, -20),
            (9.0, -14.6, 1.7, 30),
            (7.6, -20.0, 1.5, 0),
            (-11.0, -3.6, 1.6, 0),
            (11.0, -3.6, 1.6, 0),
        ):
            tache(x, y, r, a)
        poitrail = trace(
            (-4.8, -26),
            (-6.4, -14.0, -4.6, -4.0),
            (0, -1.6, 4.6, -4.0),
            (6.4, -14.0, 4.8, -26),
        )
        remplir(poitrail, "#FFFFFF" if couleur else "#FFFDF2")
        for s in (-1, 1):
            pied = QPainterPath()
            pied.addEllipse(QPointF(6.4 * s, -0.4), 4.6, 2.3)
            forme(pied, "#DCD4E0")
            for k in range(3):
                courbe(
                    6.4 * s - 1.7 + 1.7 * k,
                    1.2,
                    6.4 * s - 1.6 + 1.6 * k,
                    0.2,
                    6.4 * s - 1.7 + 1.7 * k,
                    -0.6,
                    gris,
                    0.36,
                )

    def queue_blanche():
        """La queue, énorme, n'a pas encore reçu une goutte de peinture."""
        gris = "#7E7A92"
        axe = lisser(
            [
                (6.0, -3.6),
                (12.4, -3.0),
                (15.2, -8.6),
                (13.4, -15.0),
                (14.4, -20.6),
                (12.0, -24.0),
            ],
            10,
        )
        p = ruban(axe, (2.4, 2.6, 2.7, 2.7, 2.6, 2.2))
        p.addEllipse(QPointF(*axe[-1]), 2.2, 2.2)
        p.setFillRule(Qt.FillRule.WindingFill)
        trait(p, gris, 1.1)
        remplir(p, "#FFFDF2")
        with decoupe(p):
            for i in range(14, len(axe) - 2, 6):
                (xa, ya), (xb, yb) = axe[i], axe[i + 2]
                a = math.degrees(math.atan2(yb - ya, xb - xa))
                with repere(xa, ya, 1, a):
                    courbe(0, -3.4, 1.6, 0, 0, 3.4, "#B2AEC2", 0.5)

    def pattes_panthere():
        for s in (-1, 1):
            membre(
                [(7.6 * s, -21.4), (9.0 * s, -15.0), (3.8 * s, -12.0)],
                (3.4, 2.9, 2.5),
                "#BEB4C6" if s < 0 else "#FFFDF2",
            )
            if s > 0:
                trait(
                    trace((10.8, -20.4), (12.4, -14.0, 5.0, -9.6), ferme=False),
                    "#7E7A92",
                    0.5,
                )
            ovale(3.4 * s, -11.8, 2.8, 2.3, "#E6DEE8" if s < 0 else "#FFFDF2")
            if s > 0:
                patte = QPainterPath()
                patte.addEllipse(QPointF(3.4, -11.8), 2.8, 2.3)
                trait(patte, "#7E7A92", 0.5)
            for k in range(3):
                ligne(
                    3.4 * s - 1.4 + 1.4 * k,
                    -10.4,
                    3.4 * s - 1.3 + 1.3 * k,
                    -11.8,
                    "#7E7A92",
                    0.34,
                )
        for x, y in (
            (-8.6, -20.6),
            (-6.4, -18.4),
            (-10.2, -17.4),
            (-8.0, -15.6),
            (-9.8, -13.6),
            (-6.4, -13.0),
        ):
            ovale(x, y, 0.95, 0.75, "#3E3650")

    def tete_panthere(couleur):
        gris = "#7E7A92"

        def masse(p, teinte):
            remplir(p, teinte if couleur else "#FFFDF2")
            if not couleur:
                trait(p, gris, 0.5)

        with repere(0, -33.0, 1.0, -5):
            for s in (-1, 1):
                p = QPainterPath()
                p.addEllipse(QPointF(7.2 * s, -7.0), 2.9, 2.9)
                masse(p, "#5E566E")
                if couleur:
                    ovale(7.0 * s, -6.5, 1.8, 1.9, "#F2D6D6")
            crane = trace(
                (0, -9.8),
                (6.6, -9.8, 8.6, -5.0),
                (10.8, -1.0, 9.8, 1.6),
                (11.0, 5.0, 7.4, 5.4),
                (5.0, 8.6, 0, 8.6),
                (-5.0, 8.6, -7.4, 5.4),
                (-11.0, 5.0, -9.8, 1.6),
                (-10.8, -1.0, -8.6, -5.0),
                (-6.6, -9.8, 0, -9.8),
            )
            masse(crane, radial(-2, -3, 13, "#F6F0F4", "#D2C8D6", "#9E94B2"))
            for s in (-1, 1):
                for x, y, r in (
                    (1.4, -8.0, 0.75),
                    (3.6, -7.2, 0.8),
                    (0.9, -5.6, 0.62),
                    (5.8, -5.6, 0.8),
                    (2.8, -5.2, 0.6),
                    (8.0, 1.4, 0.7),
                    (7.6, 3.6, 0.6),
                ):
                    ovale(x * s, y, r, 0.72 * r, "#3E3650" if couleur else "#CEC8D6")
                ovale(3.5 * s, -1.6, 2.35, 2.45, "#2E2640" if couleur else gris)
                ovale(
                    3.5 * s,
                    -1.6,
                    1.95,
                    2.05,
                    (
                        radial(3.5 * s, -1.6, 2.2, "#D6F2C2", "#8EC6A2")
                        if couleur
                        else "#FFFDF2"
                    ),
                )
                ovale(3.5 * s - 0.7, -1.4, 0.95, 1.15, "#1E1626" if couleur else gris)
                ovale(3.5 * s - 1.0, -1.9, 0.36, 0.4, "#FFFFFF")
                trait(
                    trace((1.3 * s, -5.1), (3.6 * s, -5.0, 5.8 * s, -3.6), ferme=False),
                    "#5E566E" if couleur else gris,
                    0.6,
                )
                ovale(2.3 * s, 3.4, 2.9, 2.2, "#FFFFFF" if couleur else "#FFFDF2")
                trait(
                    trace((0, 4.6), (1.2 * s, 6.4, 3.4 * s, 5.2), ferme=False),
                    "#8E829E" if couleur else gris,
                    0.45,
                )
                for k in range(3):
                    courbe(
                        4.0 * s,
                        3.0 + 0.7 * k,
                        8.4 * s,
                        2.4 + 1.2 * k,
                        12.6 * s,
                        2.4 + 2.0 * k,
                        "#A29EB2",
                        0.26,
                    )
            remplir(
                trace(
                    (-1.6, 1.0),
                    (0, 0.4, 1.6, 1.0),
                    (1.0, 2.6, 0, 2.9),
                    (-1.0, 2.6, -1.6, 1.0),
                ),
                "#E27E92" if couleur else gris,
            )
            trait(
                trace((-2.0, 6.6), (0, 4.8, 2.0, 6.6), ferme=False),
                "#5E3E52" if couleur else gris,
                0.55,
            )

    def tout_panthere():
        """Coloriée jusqu'au nez, puis plus rien."""
        queue_blanche()
        panthere(False)
        gauche = trace(
            (-20, -50),
            (1.6, -50),
            (-0.6, -41),
            (1.4, -34),
            (-1.2, -27),
            (0.6, -20),
            (-1.6, -12),
            (0.6, -5),
            (-1.0, 4),
            (-20, 4),
        )
        with decoupe(gauche):
            panthere(True)
        pattes_panthere()
        tete_panthere(False)
        with decoupe(gauche):
            tete_panthere(True)

    # 1.7 -- Bord de carte -----------------------------------------------------

    def frise():
        """Échelle graduée, comme au bord des vieilles cartes."""
        remplir(rect(-1, 92.9, 102, 8), "#FFF6E2")
        for k in range(20):
            remplir(rect(5 * k, 95.6 if k % 2 else 94.0, 5, 1.6), "#2A2640")
        trait(rect(-1, 94.0, 102, 3.2), "#2A2640", 0.3)
        for k in range(51):
            ligne(2 * k, 97.2, 2 * k, 98.3 + 0.9 * (k % 5 == 0), "#2A2640", 0.24)
        ligne(-1, 92.9, 101, 92.9, "#C2463E", 0.6)

    # 1.8 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        papier()
        zone = zone_peinte()
        trait(zone, rgba("#3E6EA8", 110), 0.9)
        with decoupe(zone):
            ciel_et_k2()
            vallee()
        with repere(20.6, 90.0, 1.0):
            chameau()
        for x, y, c in ((49.0, 91.6, "#2E7ECE"), (69.6, 91.4, "#8E7EA2")):
            pot(x, y, 0.94, c)
        with repere(59.0, 90.4, 1.0):
            explorateur()
            tete_explorateur()
            pinceau()
            bras_explorateur()
        with repere(82.0, 90.6, 1.0):
            tout_panthere()
        assombrir_bords("#3E2E52", 46)
        frise()
    finally:
        painter.restore()
