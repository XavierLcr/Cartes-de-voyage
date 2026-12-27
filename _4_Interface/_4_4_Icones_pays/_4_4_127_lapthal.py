################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.127 – Lapthal                                                            #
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


def draw_lapthal_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    Aube sur les alpages de Lapthal, à plus de quatre mille mètres : une panthère
    des neiges veille sur un rocher tandis qu'une caravane bhotiya mène ses chèvres
    bâtées le long d'un torrent, face à la Nanda Devi rosie. Des lotus de Brahma
    ouvrent leurs voiles au premier plan, sur une frise de tapis de laine. La zone
    étant disputée entre l'Inde et la Chine, aucun drapeau n'est représenté.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (20.0, 25.0)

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

    # 1.2 -- Aube et massif de la Nanda Devi -----------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 62),
            degrade(0, 0, 0, 58, "#3E4AA8", "#8A74D2", "#E89ACB", "#FFB99A", "#FFE2AE"),
        )
        halo(*SOLEIL, 54, 40, "#FFF0B8", 230)
        rayons(*SOLEIL, 30, 122, "#FFF8D6", 44)
        etoiles(14, 10, random.Random(7816))
        ovale(*SOLEIL, 5.6, 5.6, "#FFFEEE")
        alea = random.Random(12)
        for x, y, l, h in ((45, 11, 12, 2.6), (90, 9, 11, 2.7), (8, 40, 10, 2.0)):
            nuage(x, y, l, h, "#FFF2E6", "#FFC4B4", "#8E7ACA", alea, 28)

    def massif():
        alea = random.Random(7434)
        montagne(
            [
                (-6, 44),
                (4, 38),
                (12, 43),
                (24, 34),
                (33, 40),
                (41, 31),
                (50, 27),
                (59, 13.6),
                (64, 19),
                (69, 16.6),
                (78, 29),
                (88, 25),
                (96, 33),
                (106, 29),
            ],
            62,
            "#C89AC4",
            "#6E5EA8",
            alea,
            ("#FFE4D6", "#B49ADC"),
            48,
        )
        halo(60, 20, 16, 9, "#FF9E8E", 95)
        montagne(
            [
                (-6, 53),
                (8, 47),
                (18, 51),
                (30, 46),
                (44, 52),
                (58, 47),
                (74, 51),
                (88, 44),
                (106, 48),
            ],
            64,
            "#9A7EB0",
            "#564E90",
            alea,
            ("#FBE0E4", "#A08ED0"),
            47.6,
        )
        halo(50, 61, 60, 6, "#FFE9D2", 170)

    # 1.3 -- Alpage et torrent -------------------------------------------------

    def alpage():
        alea = random.Random(4200)
        sol = trace(
            (-2, 60.4),
            (14, 57.6, 32, 60.0),
            (52, 62.6, 70, 59.6),
            (88, 57.0, 102, 58.6),
            (102, 96),
            (-2, 96),
        )
        remplir(sol, degrade(0, 58, 0, 95, "#E9D08E", "#B9BC6A", "#6E9A5A", "#2E6254"))
        for pts, c in (
            ([(-2, 66), (26, 61, 54, 67), (80, 72, 102, 65)], "#F6E2A4"),
            ([(-2, 79), (30, 72, 62, 78), (86, 82, 102, 76)], "#8EB46A"),
        ):
            remplir(trace(pts[0], *pts[1:], (102, 96), (-2, 96)), rgba(c, 80))
        lit = lisser(
            [
                (46, 60.6),
                (40, 63.6),
                (52, 67.2),
                (47, 72.6),
                (30, 78.4),
                (22, 86),
                (24, 97),
            ],
            12,
        )
        larg = (0.7, 1.7, 2.9, 4.6, 7.0, 10.4, 15.0)
        remplir(
            ruban(lit, [w * 1.24 + 0.7 for w in larg]),
            degrade(0, 60, 0, 96, "#E2CDB4", "#A89A96"),
        )
        remplir(
            ruban(lit, larg),
            degrade(0, 60, 0, 96, "#FFE4D2", "#8ED2E2", "#3E9CC4", "#2264A0"),
        )
        with decoupe(ruban(lit, larg)):
            for _ in range(nombre(150)):
                i = alea.randrange(len(lit) - 6)
                (x1, y1), (x2, y2) = lit[i], lit[i + 5]
                t = i / len(lit)
                d = alea.uniform(-1, 1) * (0.6 + 9.5 * t**1.6)
                courbe(
                    x1 + d,
                    y1,
                    (x1 + x2) / 2 + d + alea.uniform(-0.5, 0.5),
                    (y1 + y2) / 2,
                    x2 + d,
                    y2,
                    rgba(alea.choice(("#FFFFFF", "#D2F6FA", "#1E6EAA")), 200),
                    0.16 + 0.34 * t,
                )
        for i in range(6, len(lit), 5):
            x, y = lit[i]
            u = i / len(lit) * (len(larg) - 1)
            w = (
                larg[int(u)]
                + (larg[min(len(larg) - 1, int(u) + 1)] - larg[int(u)]) * (u % 1)
                + 0.5
            )
            for s in (-1, 1):
                r = 0.4 + 1.1 * i / len(lit)
                rocher(
                    x + s * w,
                    y,
                    r * alea.uniform(0.8, 1.4),
                    r * 0.7,
                    "#F2DCCB",
                    "#A8969E",
                    "#5A4E6E",
                    alea,
                )
        herbes(
            330,
            (-1, 64, 101, 94),
            2.2,
            ("#F6E6A0", "#8EAA5A", "#3E7E56", "#D9C878"),
            alea,
            0.4,
        )
        for _ in range(nombre(60)):
            x, y = alea.uniform(0, 100), alea.uniform(68, 93)
            ovale(
                x,
                y,
                0.24,
                0.2,
                alea.choice(("#FFFFFF", "#F28AC4", "#8E7AF2", "#FFD84E")),
            )

    def tente(x, y, e, c):
        with repere(x, y, e):
            ovale(0.6, 0.2, 7.4, 0.8, rgba("#3E4A4A", 130))
            remplir(
                trace(
                    (-6.6, 0),
                    (-3.4, -3.4, -1.6, -7.0),
                    (3.4, -6.4),
                    (4.6, -3.0, 6.8, 0),
                ),
                degrade(-6, 0, 6, 0, c, mix(c, "#E9CDBE", 0.5), "#9A88A8"),
            )
            remplir(
                trace((-6.6, 0), (-3.4, -3.4, -1.6, -7.0), (-0.4, -3.4, 0.4, 0)),
                mix(c, "#FFFFFF", 0.35),
            )
            remplir(trace((-3.6, 0), (-1.8, -5.4), (-1.2, 0)), "#4E3A56")
            for a, b in (((-1.6, -7.0), (-8.4, 0.6)), ((3.4, -6.4), (8.8, 0.6))):
                ligne(*a, *b, "#6E5668", 0.13)
            ligne(-1.6, -8.2, -1.6, -6.8, "#6E4A42", 0.36)
            courbe(-8.0, -1.0, -5, -0.6, -4.4, -2.0, "#C8403E", 0.42)

    # 1.4 -- Caravane bhotiya --------------------------------------------------

    def chevre(x, y, e, toison, sac, corne="#6E5A5E"):
        """Chèvre de bât : toison longue et doubles sacoches de laine."""
        alea = random.Random(int(x * 10))
        ombre = mix(toison, "#3A2A4E", 0.45)
        with repere(x, y, e):
            ovale(0.4, 0.2, 6.4, 0.7, rgba("#2E4A44", 140))
            for px, d in ((-3.6, 0.5), (3.0, 0.5), (-2.6, -0.2), (4.0, -0.2)):
                ligne(
                    px,
                    -3.4,
                    px + d,
                    -0.2,
                    ombre if d > 0 else mix(ombre, toison, 0.4),
                    0.85,
                )
                ovale(px + d + 0.1, -0.1, 0.55, 0.36, "#2A1E2E")
            corps = trace(
                (-5.4, -5.6),
                (-5.6, -8.9, -2.6, -9.0),
                (1.4, -8.6, 3.8, -9.4),
                (5.6, -9.0, 5.6, -6.2),
                (5.2, -3.0, 2.0, -2.5),
                (-2, -2.2, -4.4, -2.6),
                (-5.6, -3.4, -5.4, -5.6),
            )
            remplir(
                corps, degrade(0, -9, 0, -2, mix(toison, "#FFFFFF", 0.3), toison, ombre)
            )
            for k in range(17):  # franges de laine
                px = -4.8 + 0.6 * k
                courbe(
                    px,
                    -4.4,
                    px - 0.2,
                    -2.6,
                    px + alea.uniform(-0.3, 0.3),
                    -1.5,
                    mix(toison, ombre, alea.random()),
                    0.42,
                )
            courbe(-5.2, -8.0, -6.6, -8.8, -6.4, -7.2, toison, 0.9)
            cou = trace(
                (3.0, -8.6),
                (4.8, -11.6),
                (6.8, -11.4),
                (6.6, -7.6),
                (5.2, -5.4),
                (3.6, -5.8),
            )
            remplir(cou, degrade(3, 0, 7, 0, toison, mix(toison, "#FFFFFF", 0.25)))
            for px in (5.0, 5.8):
                trait(
                    trace((px, -13.0), (px - 1.6, -15.4, px - 3.2, -15.8), ferme=False),
                    corne,
                    0.62,
                )
            remplir(
                trace(
                    (4.6, -11.0),
                    (5.0, -13.6, 6.8, -13.2),
                    (8.6, -12.0, 9.3, -10.8),
                    (9.2, -9.8, 7.8, -9.8),
                    (6.0, -9.6, 4.6, -11.0),
                ),
                mix(toison, "#FFFFFF", 0.2),
            )
            courbe(7.6, -9.8, 7.4, -8.6, 6.8, -7.8, toison, 0.5)
            remplir(trace((5.2, -12.6), (3.4, -12.8, 3.0, -11.6), (4.4, -11.4)), ombre)
            ovale(7.0, -11.8, 0.3, 0.28, "#1E121E")
            # Sacoches
            for px in (-3.4, 0.4):
                remplir(
                    trace(
                        (px, -8.8),
                        (px + 3.4, -8.8),
                        (px + 3.6, -4.4),
                        (px + 1.7, -3.7, px - 0.2, -4.4),
                    ),
                    sac,
                )
                for k in range(3):
                    remplir(
                        rect(px + 0.02, -8.0 + 1.2 * k, 3.4, 0.36),
                        ("#FFF2DC", "#241E3A", "#FFC83E")[k],
                    )
            courbe(-3.4, -8.8, 0.2, -9.9, 3.8, -8.8, "#4E2E2A", 0.5)
            ovale(6.2, -7.8, 0.52, 0.58, "#FFC83E")

    def berger(x, y, e):
        peau = "#C98A62"
        with repere(x, y, e):
            ovale(0.4, 0.2, 3.8, 0.7, rgba("#2E4A44", 150))
            for px, d in ((-0.9, -0.7), (0.9, 1.2)):
                ligne(px, -5, px + d, -0.4, "#E9DCCB", 1.3)
                ovale(px + d + 0.4, -0.2, 1.05, 0.5, "#4E2E2A")
            manteau = trace(
                (-2.0, -12.8),
                (0.2, -13.6, 2.2, -12.8),
                (2.9, -8.6, 3.2, -3.9),
                (0.2, -3.1, -3.0, -3.8),
                (-2.8, -8.6, -2.0, -12.8),
            )
            remplir(manteau, degrade(-3, 0, 3, 0, "#FFF2DC", "#D9BFA4", "#8E7282"))
            remplir(
                trace(
                    (-2.7, -8.2),
                    (0.2, -7.4, 2.8, -8.2),
                    (2.9, -7.0),
                    (0.2, -6.2, -2.8, -7.0),
                ),
                "#B8283E",
            )
            courbe(0.6, -13.0, 1.4, -10.6, 0.9, -8.0, "#8E5A4A", 0.24)
            remplir(
                ruban(
                    lisser([(1.8, -12.0), (3.6, -10.0), (5.0, -10.4)], 6),
                    (1.4, 1.2, 0.9),
                ),
                degrade(0, -12, 0, -9, "#F6E2C8", "#B89C94"),
            )
            ligne(5.6, -14.6, 5.0, 0.1, "#7E5236", 0.44)
            ovale(5.3, -10.5, 0.6, 0.6, peau)
            ovale(0.3, -15.2, 1.55, 1.85, peau)
            for k in (0.1, 1.1):
                courbe(k, -15.3, k + 0.3, -15.6, k + 0.6, -15.3, "#2A1620", 0.2)
            remplir(
                trace(
                    (-0.2, -14.4), (0.7, -14.9, 1.6, -14.4), (0.7, -14.1, -0.2, -14.4)
                ),
                "#F6EDE6",
            )
            remplir(
                trace(
                    (-1.7, -15.6),
                    (-2.0, -18.0, 0.3, -18.2),
                    (2.6, -18.0, 2.1, -15.9),
                    (0.3, -16.5, -1.7, -15.6),
                ),
                degrade(-2, 0, 2, 0, "#FFFFFF", "#D9C8D2"),
            )
            for k in range(3):
                courbe(
                    -1.7,
                    -16.2 - 0.6 * k,
                    0.2,
                    -17.0 - 0.5 * k,
                    2.1,
                    -16.4 - 0.5 * k,
                    rgba("#A890A8", 180),
                    0.16,
                )

    def fileuse(x, y, e):
        """Femme bhotiya filant la laine, coiffe blanche brodée."""
        peau = "#D29A70"
        with repere(x, y, e):
            ovale(0.4, 0.2, 4.6, 0.7, rgba("#2E4A44", 150))
            robe = trace(
                (-1.9, -12.4),
                (0, -13.2, 1.9, -12.4),
                (2.4, -8.4, 4.2, -0.9),
                (0, 0.4, -4.2, -0.9),
                (-2.4, -8.4, -1.9, -12.4),
            )
            remplir(robe, degrade(-4, 0, 4, 0, "#4E3E6E", "#2E2650", "#1E1838"))
            for k, c in enumerate(("#E2364E", "#FFC83E", "#2EA898")):
                courbe(
                    -3.9 + 0.1 * k,
                    -2.0 - 0.75 * k,
                    0,
                    -0.8 - 0.75 * k,
                    3.9 - 0.1 * k,
                    -2.0 - 0.75 * k,
                    c,
                    0.38,
                )
            remplir(
                trace(
                    (-2.2, -8.8),
                    (0, -8.0, 2.2, -8.8),
                    (2.3, -7.6),
                    (0, -6.8, -2.3, -7.6),
                ),
                "#FFFFFF",
            )
            for k in range(3):
                courbe(
                    -1.0 - 0.1 * k,
                    -12.4,
                    0,
                    -11.2 + 0.7 * k,
                    1.0 + 0.1 * k,
                    -12.4,
                    ("#FFC83E", "#E2364E", "#4ED2C4")[k],
                    0.32,
                )
            for pts in (
                [(-1.7, -11.6), (-3.4, -9.4), (-1.6, -9.0)],
                [(1.7, -11.6), (3.9, -11.2), (4.2, -13.8)],
            ):
                remplir(ruban(lisser(pts, 6), (1.3, 1.1, 0.8)), "#3E3260")
                ovale(*pts[2], 0.52, 0.52, peau)
            ligne(4.2, -14.2, 4.0, -5.4, "#FFFFFF", 0.13)
            remplir(
                trace((3.5, -6.2), (4.0, -8.0), (4.5, -6.2), (4.0, -4.6)), "#F6E2C8"
            )
            ligne(4.0, -5, 4.0, -3.6, "#8E5A3A", 0.24)
            remplir(
                trace(
                    (-1.8, -14.6),
                    (-2.6, -11.4, -1.6, -9.6),
                    (1.6, -9.6),
                    (2.6, -11.4, 1.8, -14.6),
                ),
                "#F2E2E2",
            )
            ovale(0, -14.7, 1.4, 1.7, peau)
            for s in (-0.55, 0.55):
                courbe(s - 0.3, -14.8, s, -14.5, s + 0.3, -14.8, "#2A1620", 0.19)
            courbe(-0.4, -13.8, 0, -13.5, 0.4, -13.8, "#B8364A", 0.2)
            ovale(0, -15.5, 0.17, 0.17, "#E2264E")
            remplir(
                trace(
                    (-1.5, -14.2),
                    (-2.2, -17.2, 0, -17.2),
                    (2.2, -17.2, 1.5, -14.2),
                    (1.2, -15.9, 0, -16.0),
                    (-1.2, -15.9, -1.5, -14.2),
                ),
                "#FFFFFF",
            )
            for k in range(6):
                ovale(
                    -1.35 + 0.54 * k,
                    -15.9 - 0.34 * math.sin(math.pi * k / 5),
                    0.2,
                    0.2,
                    ("#E2364E", "#FFC83E")[k % 2],
                )

    # 1.5 -- Panthère des neiges -----------------------------------------------

    def eperon():
        alea = random.Random(5)
        roc = trace(
            (46, 96),
            (47.4, 88.4),
            (52.6, 85.6),
            (56, 82.0),
            (63, 81.0),
            (72, 80.0),
            (84, 80.6),
            (92, 79.0),
            (102, 80.4),
            (102, 96),
        )
        remplir(roc, degrade(0, 79, 0, 96, "#D9BFBE", "#8E7E98", "#4A4068"))
        with decoupe(roc):
            for _ in range(nombre(34)):
                x, y = alea.uniform(46, 100), alea.uniform(80, 95)
                l = alea.uniform(2, 6)
                remplir(
                    trace(
                        (x, y),
                        (x + l, y - alea.uniform(0.4, 1.4)),
                        (x + l * 0.8, y + alea.uniform(1, 2.6)),
                        (x + l * 0.1, y + alea.uniform(0.6, 2)),
                    ),
                    rgba(alea.choice(("#FFE4D2", "#3E3460", "#B8A0AE")), 70),
                )
            for _ in range(nombre(24)):
                x, y = alea.uniform(46, 100), alea.uniform(82, 95)
                trait(
                    trace(
                        *zigzag(
                            x,
                            y,
                            x + alea.uniform(-5, 5),
                            y + alea.uniform(2, 5),
                            4,
                            0.5,
                            alea,
                        ),
                        ferme=False
                    ),
                    rgba("#322A52", 150),
                    0.18,
                )
            for _ in range(nombre(60)):
                x = alea.uniform(47, 101)
                ovale(
                    x,
                    alea.uniform(82, 94),
                    alea.uniform(0.3, 1.1),
                    alea.uniform(0.16, 0.42),
                    rgba(alea.choice(("#C4C46A", "#E89A5A", "#8EA86A")), 150),
                )
        for x, y in ((57, 90.6), (89, 90)):  # ammonites prises dans la roche
            ovale(x, y, 2.3, 2.1, "#6E5E80")
            axe = [
                (
                    x + (2.0 - 0.052 * k) * math.cos(0.36 * k),
                    y + (1.8 - 0.047 * k) * math.sin(0.36 * k),
                )
                for k in range(37)
            ]
            trait(trace(*axe, ferme=False), "#E2CDBE", 0.42)
            for k in range(0, 20):
                a = 0.36 * k * 0.9
                ligne(
                    x + 1.45 * math.cos(a),
                    y + 1.3 * math.sin(a),
                    x + 2.05 * math.cos(a),
                    y + 1.85 * math.sin(a),
                    "#A89AA4",
                    0.16,
                )

    def rosette(x, y, r, a, alea):
        ovale(x, y, r * 0.7, r * 0.58, rgba("#8E86A0", 120))
        for k in range(5):
            b = a + k * 1.257 + alea.uniform(-0.2, 0.2)
            courbe(
                x + r * math.cos(b - 0.42),
                y + r * 0.82 * math.sin(b - 0.42),
                x + r * 1.18 * math.cos(b),
                y + r * math.sin(b),
                x + r * math.cos(b + 0.42),
                y + r * 0.82 * math.sin(b + 0.42),
                "#3A3450",
                r * 0.36,
            )

    def panthere(x, y, e):
        blanc, gris, ombre, nuit = "#FFFFFF", "#DAD4E0", "#9A90B0", "#3A3450"
        alea = random.Random(31)
        robe = degrade(0, -18, 0, 0, blanc, "#EAE4EA", gris, ombre)
        with repere(x, y, e):
            halo(2, 0.6, 21, 1.8, "#241E48", 200)
            queue = lisser(
                [(15, -4.6), (22, -5.6), (25.6, 0.6), (23.4, 7.6), (25.6, 12.4)], 11
            )
            forme = ruban(queue, (3.4, 3.8, 3.8, 3.4, 2.4))
            remplir(forme, degrade(0, -6, 0, 13, "#F2EEF4", gris, ombre))
            with decoupe(forme):
                for i in range(5, len(queue) - 1, 4):
                    px, py = queue[i]
                    qx, qy = queue[i + 1]
                    a = math.degrees(math.atan2(qy - py, qx - px))
                    with repere(px, py, 1, a):
                        courbe(0, -2.4, 1.0, 0, 0, 2.4, nuit, 0.95)
            ovale(*queue[-1], 1.35, 1.35, nuit)
            corps = trace(
                (-9, -1.0),
                (-11.6, -8, -7.4, -13.4),
                (-2, -17.6, 6, -16.4),
                (14.4, -15.8, 17.8, -9.6),
                (19.6, -3.6, 16.4, -0.2),
                (4, 1.0, -9, -0.2),
            )
            remplir(corps, robe)
            with decoupe(corps):
                for px, py, r in (
                    (-3.4, -12.6, 1.3),
                    (1.0, -14.2, 1.35),
                    (5.4, -13.6, 1.5),
                    (9.8, -13.0, 1.45),
                    (-1.0, -9.8, 1.4),
                    (3.4, -10.4, 1.55),
                    (7.2, -9.4, 1.4),
                    (13.6, -11.2, 1.35),
                    (-4.4, -7.8, 1.2),
                    (0.8, -6.0, 1.3),
                    (4.6, -5.8, 1.2),
                    (16.2, -8.0, 1.1),
                    (3.0, -16.4, 0.9),
                    (8, -16.0, 0.9),
                ):
                    rosette(px, py, r, alea.uniform(0, 6), alea)
                pelage(
                    [(-6, -12), (4, -15), (14, -11)],
                    3.4,
                    1.4,
                    1.2,
                    0.5,
                    (blanc, ombre),
                    0.12,
                    6,
                    150,
                )
            cuisse = trace(
                (6.4, -1.2),
                (5.2, -7.6, 10.4, -10.4),
                (16.6, -11.4, 18.0, -5.4),
                (18.4, -0.8, 14.0, -0.2),
                (8, 0.8, 1.6, 0.4),
                (0.4, -1.6, 2.6, -2.2),
            )
            remplir(cuisse, degrade(8, -10, 12, 0, blanc, "#EFEAF0", gris))
            with decoupe(cuisse):
                for px, py, r in (
                    (9.8, -7.0, 1.4),
                    (13.6, -7.4, 1.35),
                    (11.8, -3.6, 1.3),
                    (15.6, -4.0, 1.1),
                    (7.6, -3.4, 1.0),
                ):
                    rosette(px, py, r, alea.uniform(0, 6), alea)
            trait(
                trace((6.4, -1.6), (5.4, -7.4, 10.2, -10.2), ferme=False),
                rgba(ombre, 170),
                0.24,
            )
            for k in range(3):
                courbe(
                    1.9 + 0.9 * k,
                    0.3,
                    1.7 + 0.9 * k,
                    -0.6,
                    2.4 + 0.9 * k,
                    -1.4,
                    ombre,
                    0.2,
                )
            for pts, c in (
                ([(-4.6, -7.0), (-8.2, -3.0), (-13.8, -1.4)], gris),
                ([(-7.6, -8.4), (-12.0, -3.4), (-18.2, -0.8)], blanc),
            ):  # pattes avant
                axe = lisser(pts, 9)
                patte = ruban(axe, (6.0, 4.0, 3.1))
                ovale(pts[0][0], pts[0][1], 3.1, 3.3, c)
                remplir(patte, degrade(0, -9, 0, 1, c, "#EAE4EA", gris))
                with decoupe(patte):
                    for k in range(4, len(axe) - 2, 3):
                        px, py = axe[k]
                        for d in (-0.9, 0.9):
                            ovale(px + d * 0.7, py + d, 0.56, 0.38, nuit)
                px, py = pts[2]
                remplir(
                    trace(
                        (px + 1.6, py - 1.6),
                        (px - 1.2, py - 2.4, px - 2.9, py - 0.6),
                        (px - 3.4, py + 1.5, px - 1.4, py + 1.6),
                        (px + 1.0, py + 1.8, px + 2.0, py + 1.2),
                    ),
                    degrade(0, py - 2, 0, py + 2, blanc, gris),
                )
                for k in range(3):
                    courbe(
                        px - 2.3 + 1.0 * k,
                        py + 1.5,
                        px - 2.5 + 1.0 * k,
                        py + 0.5,
                        px - 1.9 + 1.0 * k,
                        py - 0.2,
                        ombre,
                        0.22,
                    )
            plastron = trace(
                (-15.4, -12.4),
                (-14.4, -5.4, -9.6, -3.4),
                (-4.4, -5.0, -3.6, -12.0),
                (-9, -16, -15.4, -12.4),
            )
            remplir(plastron, degrade(0, -15, 0, -3, "#F6F2F6", blanc, gris))
            for k in range(11):
                plume(
                    -13.6 + 0.9 * k,
                    -7.6 - 0.12 * (k - 5) ** 2 + 1.6,
                    78 + 2.4 * k,
                    3.0,
                    0.75,
                    (blanc, "#EAE4EE")[k % 2],
                )
            # Tête de trois quarts
            with repere(-10.0, -15.4, 1.06, -4):
                for s in (-1, 1):
                    remplir(
                        trace(
                            (s * 2.2, -4.2),
                            (s * 3.4, -7.0, s * 5.4, -5.6),
                            (s * 6.4, -4.0, s * 5.0, -2.0),
                        ),
                        degrade(0, -7, 0, -2, gris, blanc),
                    )
                    remplir(
                        trace(
                            (s * 3.0, -4.2),
                            (s * 3.9, -5.8, s * 4.9, -5.0),
                            (s * 5.4, -3.8, s * 4.5, -2.8),
                        ),
                        "#6E6286",
                    )
                tete = trace(
                    (0, -5.6),
                    (3.2, -5.6, 4.9, -2.6),
                    (6.0, -0.2, 5.2, 1.6),
                    (4.0, 3.9, 2.3, 4.6),
                    (0, 5.8, -2.3, 4.6),
                    (-4.0, 3.9, -5.2, 1.6),
                    (-6.0, -0.2, -4.9, -2.6),
                    (-3.2, -5.6, 0, -5.6),
                )
                remplir(tete, degrade(0, -5.6, 0, 5, "#EFEAF0", blanc, "#F2EEF4"))
                with decoupe(tete):
                    for px, py, r in (
                        (0, -4.4, 0.42),
                        (-1.2, -3.9, 0.4),
                        (1.2, -3.9, 0.4),
                        (-2.4, -3.4, 0.42),
                        (2.4, -3.4, 0.42),
                        (-0.6, -3.0, 0.32),
                        (0.6, -3.0, 0.32),
                        (-3.6, -2.2, 0.4),
                        (3.6, -2.2, 0.4),
                        (-4.4, 0.6, 0.38),
                        (4.4, 0.6, 0.38),
                        (-4.2, 1.9, 0.34),
                        (4.2, 1.9, 0.34),
                        (-1.7, -2.7, 0.3),
                        (1.7, -2.7, 0.3),
                    ):
                        ovale(px, py, r, r * 0.8, nuit)
                    for s in (-1, 1):
                        halo(s * 1.6, 2.8, 2.4, 1.8, "#FFFFFF", 230)
                        courbe(s * 1.2, 0.2, s * 1.1, 1.0, s * 0.95, 1.6, ombre, 0.3)
                for s in (-1, 1):
                    remplir(
                        trace(
                            (s * 0.95, -0.3),
                            (s * 2.1, -1.9, s * 3.5, -1.3),
                            (s * 3.0, 0.3, s * 0.95, -0.3),
                        ),
                        nuit,
                    )
                    ovale(s * 2.25, -0.85, 0.78, 0.66, "#B8E2C4")
                    ovale(s * 2.2, -0.85, 0.34, 0.4, "#141022")
                    ovale(s * 2.2 - 0.26, -1.08, 0.18, 0.18, "#FFFFFF")
                remplir(
                    trace(
                        (-0.95, 1.5),
                        (0, 1.1, 0.95, 1.5),
                        (0.6, 2.4, 0, 2.6),
                        (-0.6, 2.4, -0.95, 1.5),
                    ),
                    "#E28A9A",
                )
                ligne(0, 2.6, 0, 3.2, nuit, 0.2)
                for s in (-1, 1):
                    courbe(0, 3.2, s * 0.9, 4.0, s * 1.9, 3.4, nuit, 0.22)
                    for k in range(3):
                        ovale(
                            s * (1.3 + 0.5 * k), 2.4 + 0.34 * (k % 2), 0.13, 0.13, nuit
                        )
                        courbe(
                            s * (1.5 + 0.4 * k),
                            2.6,
                            s * 4.6,
                            2.0 + 0.7 * k,
                            s * 7.2,
                            2.6 + 1.1 * k,
                            rgba("#FFFFFF", 235),
                            0.13,
                        )

    # 1.6 -- Lotus de Brahma et tapis ------------------------------------------

    def lotus_brahma(x, y, r, pied, angle):
        """Saussurea obvallata : bractées diaphanes autour d'un capitule pourpre."""
        courbe(x, y + r * 0.6, x - 0.4, (y + pied) / 2, x + 0.2, pied, "#6E8E5E", 0.95)
        for k in range(5):
            s = 1 if k % 2 else -1
            feuille(
                x,
                y + r * 0.9 + (pied - y - r * 0.9) * (0.25 + 0.15 * k),
                -90 + s * (48 + 7 * k),
                4.6,
                0.75,
                "#5E9A62",
                "#C4E2A0",
            )
        with repere(x, y, 1, angle):
            for k, a in enumerate((-64, 64, -40, 40, -14, 14)):  # bractées arrière
                with repere(0, r * 0.7, 1, a):
                    remplir(
                        trace(
                            (0, 0),
                            (-r * 0.8, -r * 0.7, -r * 0.42, -r * 1.7),
                            (0, -r * 2.2),
                            (r * 0.8, -r * 1.0, 0, 0),
                        ),
                        degrade(
                            0,
                            -r * 2.2,
                            0,
                            0,
                            "#FFFFF2",
                            ("#F2EFC0", "#E6E9AE")[k % 2],
                            "#A8C47E",
                        ),
                    )
                    courbe(
                        0, -0.2, -r * 0.1, -r, 0, -r * 2.0, rgba("#A8B47E", 170), 0.13
                    )
            alea = random.Random(int(x))
            for _ in range(26):
                a, d = alea.uniform(0, 6.28), alea.random() ** 0.5
                ovale(
                    r * 0.62 * d * math.cos(a),
                    -r * 0.28 + r * 0.42 * d * math.sin(a),
                    r * 0.15,
                    r * 0.17,
                    alea.choice(("#6E1E6E", "#9A3E9E", "#4A1458", "#C878C4")),
                )
            for a, l in (
                (-52, 1.25),
                (52, 1.25),
                (-22, 0.95),
                (22, 0.95),
                (0, 0.85),
            ):  # bractées avant
                with repere(0, r * 0.86, 1, a):
                    remplir(
                        trace(
                            (0, 0),
                            (-r * 0.72, -r * 0.3, -r * 0.4, -r * l),
                            (0, -r * l * 1.3),
                            (r * 0.72, -r * 0.6, 0, 0),
                        ),
                        degrade(0, -r * l * 1.3, 0, 0, "#FFFFF8", "#EFF0C4", "#9ABC76"),
                    )
                    for d in (-0.2, 0, 0.2):
                        courbe(
                            0,
                            -0.1,
                            d * r,
                            -r * 0.5,
                            d * r * 1.3,
                            -r * l * 1.05,
                            rgba("#A8B47E", 150),
                            0.11,
                        )

    def tapis():
        """Bordure de « dan », tapis de laine noué par les Bhotiya."""
        remplir(rect(-1, 94.2, 102, 7), "#8E1E32")
        for y, c, h in (
            (94.2, "#F6E2C0", 0.45),
            (94.9, "#241E3A", 0.35),
            (99.2, "#241E3A", 0.35),
            (99.6, "#F6E2C0", 0.5),
        ):
            remplir(rect(-1, y, 102, h), c)
        for i in range(12):
            x = 9.1 * i
            for a, c in (
                (2.1, "#241E3A"),
                (1.7, "#F6E2C0"),
                (1.2, "#2E7E8E"),
                (0.6, "#FFC83E"),
            ):
                pas = a / 3
                remplir(
                    trace(
                        (x - a, 97.2),
                        (x - a, 97.2 - pas),
                        (x - 2 * pas, 97.2 - pas),
                        (x - 2 * pas, 97.2 - 2 * pas),
                        (x - pas, 97.2 - 2 * pas),
                        (x - pas, 97.2 - a),
                        (x + pas, 97.2 - a),
                        (x + pas, 97.2 - 2 * pas),
                        (x + 2 * pas, 97.2 - 2 * pas),
                        (x + 2 * pas, 97.2 - pas),
                        (x + a, 97.2 - pas),
                        (x + a, 97.2 + pas),
                        (x + 2 * pas, 97.2 + pas),
                        (x + 2 * pas, 97.2 + 2 * pas),
                        (x + pas, 97.2 + 2 * pas),
                        (x + pas, 97.2 + a),
                        (x - pas, 97.2 + a),
                        (x - pas, 97.2 + 2 * pas),
                        (x - 2 * pas, 97.2 + 2 * pas),
                        (x - 2 * pas, 97.2 + pas),
                        (x - a, 97.2 + pas),
                    ),
                    c,
                )
            for s in (-1, 1):
                remplir(
                    trace(
                        (x + 4.55, 97.2),
                        (x + 4.55 + s * 1.5, 95.8),
                        (x + 4.55 + s * 1.5, 98.6),
                    ),
                    ("#F6E2C0", "#FFC83E")[s > 0],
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
        massif()
        volee(((40, 24, 0.7), (44, 22, 0.5), (37, 27, 0.5)), "#5E4E8E")
        alpage()
        tente(10, 64.4, 0.7, "#FFF2E2")
        tente(20.4, 63.4, 0.52, "#F6D9C0")
        fileuse(15.0, 69.6, 0.56)
        for x, y, e, t, s in (
            (58.0, 63.6, 0.5, "#E9DCD2", "#C8364A"),
            (65.2, 63.4, 0.52, "#6E4E4A", "#2E7E8E"),
            (72.8, 63.4, 0.55, "#FFF6EA", "#C8364A"),
            (81.0, 63.4, 0.58, "#4E4256", "#E29A2E"),
            (90.0, 63.8, 0.62, "#F2E2D2", "#2E7E8E"),
        ):
            chevre(x, y, e, t, s)
        berger(50.6, 65.0, 0.66)
        eperon()
        panthere(75.4, 82.6, 0.98)
        for x, y, r, p, a in (
            (8.4, 80.4, 4.0, 94.6, -6),
            (17.0, 86.4, 3.0, 94.6, 7),
            (2.4, 88.4, 2.4, 94.6, -10),
            (38.6, 87.0, 2.8, 94.6, 5),
        ):
            lotus_brahma(x, y, r, p, a)
        tapis()
        assombrir_bords("#241452", 90)
    finally:
        painter.restore()
