################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.125 – Kirghizistan                                                       #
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


def draw_kyrgyzstan_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    Galop dans les alpages kirghizes : un cavalier coiffé du kalpak blanc s'élance
    avec son lévrier taïgan devant les yourtes du lac Song-Köl. Les falaises rouges
    de Djety-Ögouz, la tour Bourana et les Tian Shan enneigés composent l'horizon ;
    un joueur de komouz l'accompagne parmi les edelweiss, au-dessus d'une frise de
    feutre chyrdak. Le drapeau est celui adopté fin 2023, aux rayons droits.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (37.0, 26.0)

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

    # 1.2 -- Ciel et Tian Shan -------------------------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 60),
            degrade(0, 0, 0, 54, "#1E5EC4", "#5EA4EA", "#B9E0F4", "#F6F2DC", "#FFE6B8"),
        )
        halo(*SOLEIL, 50, 36, "#FFFBE0", 235)
        rayons(*SOLEIL, 30, 114, "#FFFFF0", 40)
        ovale(*SOLEIL, 5.2, 5.2, "#FFFFF6")
        alea = random.Random(1991)
        for x, y, l, h in ((52, 9, 10, 2.8), (88, 11, 12, 3.2), (12, 28, 8, 2.1)):
            nuage(x, y, l, h, "#FFFFFF", "#FFF6E6", "#A4C4E6", alea, 28)

    def tian_shan():
        alea = random.Random(7439)
        montagne(
            [
                (-6, 40),
                (3, 33),
                (11, 39),
                (20, 30),
                (29, 38),
                (38, 34),
                (45, 40),
                (55, 27),
                (63, 35),
                (71, 23),
                (81, 34),
                (90, 29),
                (105, 37),
            ],
            58,
            "#86A0CE",
            "#4E66AC",
            alea,
            ("#FFFFFF", "#AFC4F0"),
            42,
        )
        halo(50, 55, 62, 7, "#FFFBEA", 150)

    def djety_ogouz():
        """Les « sept taureaux » : falaises de grès rouge ravinées."""
        alea = random.Random(7)
        for k, (x, l, h) in enumerate(
            (
                (31, 6.4, 9),
                (25, 7.0, 11.4),
                (18.6, 7.4, 13.0),
                (12, 7.4, 14.6),
                (5.6, 7.4, 15.8),
                (-1, 8, 16.6),
                (36.6, 5.4, 6.6),
            )
        ):
            base = 60.6
            bloc = trace(
                (x - l * 0.62, base),
                (x - l * 0.6, base - h * 0.7, x - l * 0.34, base - h * 0.92),
                (x - l * 0.05, base - h * 1.1, x + l * 0.3, base - h * 0.94),
                (x + l * 0.62, base - h * 0.72, x + l * 0.7, base),
            )
            remplir(
                bloc,
                degrade(
                    x - l * 0.6, 0, x + l * 0.7, 0, "#A83A2E", "#E2683E", "#FFA466"
                ),
            )
            with decoupe(bloc):
                for j in range(7):
                    px = x - l * 0.5 + l * 1.05 * j / 6
                    courbe(
                        x + (px - x) * 0.6,
                        base - h,
                        px,
                        base - h * 0.5,
                        px + alea.uniform(-0.6, 0.6),
                        base,
                        rgba("#7E1E26", 110),
                        alea.uniform(0.24, 0.6),
                    )
                    courbe(
                        x + (px - x) * 0.6 + 0.4,
                        base - h,
                        px + 0.5,
                        base - h * 0.5,
                        px + 0.6,
                        base,
                        rgba("#FFD2A0", 100),
                        0.2,
                    )
                for j in range(6):
                    y = base - h * (j + alea.random()) / 6
                    courbe(
                        x - l,
                        y,
                        x,
                        y - 0.7,
                        x + l,
                        y + 0.2,
                        rgba(alea.choice(("#FFE2BE", "#8E2A2A")), 90),
                        0.34,
                    )
            for j in range(4):
                px = x + l * alea.uniform(-0.3, 0.4)
                py = base - h * (1.0 - 0.5 * abs(px - x) / l)
                remplir(
                    trace((px - 0.42, py + 0.3), (px, py - 1.7), (px + 0.42, py + 0.3)),
                    "#2E6E54",
                )

    def lac():
        alea = random.Random(3016)
        remplir(
            rect(-1, 57.4, 102, 12),
            degrade(0, 57, 0, 69, "#BFEAF2", "#4EB4DE", "#1E7EC0"),
        )
        remplir(
            trace(
                (40, 58.0),
                (56, 55.8, 74, 56.8),
                (90, 55.4, 102, 56.4),
                (102, 58.6),
                (40, 58.6),
            ),
            degrade(0, 55, 0, 58, "#9EC89E", "#6EA886"),
        )
        reflets(40, 58, 68, ("#FFFFFF", "#FFF6CE"), alea, 100, 1.6)
        vagues(58.4, 69, ("#FFFFFF", "#D2F2FA", "#1A5EA4"), alea, 170, 28, 102)
        for x, l in ((71, 9), (55, 6)):  # reflets des sommets
            remplir(trace((x - l, 58.6), (x, 66), (x + l, 58.6)), rgba("#FFFFFF", 44))

    def burana(x, base, e):
        """Minaret tronqué du XIe siècle, à bandes de brique décorative."""
        brique = ("#FFD9A4", "#E2A066", "#B06A48", "#74423E")
        with repere(x, base, e):
            ovale(1.4, 0.3, 7, 0.9, rgba("#2A4E36", 130))
            socle = trace(
                (-5.4, 0),
                (-5.2, -5.6),
                (-3.4, -6.4),
                (3.4, -6.4),
                (5.2, -5.6),
                (5.4, 0),
            )
            remplir(socle, degrade(-5.4, 0, 5.4, 0, *brique))
            for px, w in ((-3.4, 1.0), (0, 1.5), (3.4, 1.0)):
                remplir(
                    trace(
                        (px - w, -0.6),
                        (px - w, -3.8),
                        (px, -5.6, px + w, -3.8),
                        (px + w, -0.6),
                    ),
                    rgba("#74423E", 130),
                )
            fut = trace(
                (-3.9, -6.2),
                (-3.1, -23.4),
                (-2.6, -24.6),
                (-1.4, -24.0),
                (-0.4, -24.8),
                (0.9, -24.2),
                (2.2, -24.9),
                (3.1, -23.8),
                (3.9, -6.2),
            )
            remplir(fut, degrade(-3.9, 0, 3.9, 0, *brique))
            with decoupe(fut):
                for k in range(9):
                    y = -7.4 - 1.95 * k
                    courbe(-4, y, 0, y + 0.6, 4, y, rgba("#74423E", 150), 0.24)
                    if k % 2 == 0:
                        for j in range(13):
                            px = -3.9 + 0.62 * j
                            remplir(
                                trace(
                                    (px, y - 0.7),
                                    (px + 0.31, y - 1.2),
                                    (px + 0.62, y - 0.7),
                                    (px + 0.31, y - 0.2),
                                ),
                                rgba("#7E4438", 130),
                            )
                    else:
                        for j in range(3):
                            courbe(
                                -4,
                                y - 0.4 - 0.4 * j,
                                0,
                                y + 0.2 - 0.4 * j,
                                4,
                                y - 0.4 - 0.4 * j,
                                rgba("#FFECC8", 100),
                                0.13,
                            )
            remplir(
                trace((-0.6, -8.6), (-0.6, -10.4), (0, -11.4, 0.6, -10.4), (0.6, -8.6)),
                "#4E2A34",
            )

    # 1.3 -- Alpage et yourtes -------------------------------------------------

    def alpage():
        alea = random.Random(31)
        remplir(
            trace(
                (-2, 61.0),
                (18, 59.6, 36, 62.6),
                (52, 66.8, 70, 65.4),
                (88, 63.4, 102, 64.4),
                (102, 96),
                (-2, 96),
            ),
            degrade(0, 60, 0, 95, "#CBE482", "#7EBE5A", "#3E8E4E", "#1E5E42"),
        )
        for pts, c in (
            ([(-2, 74), (24, 69, 48, 73), (76, 78, 102, 71)], "#D9EE94"),
            ([(-2, 84), (30, 79, 60, 83), (84, 86, 102, 80)], "#8ECB62"),
        ):
            remplir(trace(pts[0], *pts[1:], (102, 96), (-2, 96)), rgba(c, 80))
        herbes(
            420,
            (-1, 66, 101, 94),
            3.0,
            ("#D9EE94", "#5EAA4E", "#2F7E4A", "#F2F6B4"),
            alea,
            0.4,
        )
        for _ in range(nombre(46)):  # fleurs d'alpage
            x, y = alea.uniform(0, 100), alea.uniform(72, 93)
            r = 0.2 + 0.018 * (y - 66)
            ovale(
                x,
                y,
                r,
                0.8 * r,
                alea.choice(("#FFD23E", "#FFFFFF", "#F27AB4", "#8E6EE2")),
            )

    def yourte(x, y, e, c="#FFFFFF"):
        rouge = "#C8263A"
        with repere(x, y, e):
            ovale(1.4, 0.3, 11, 1.1, rgba("#1E4E36", 120))
            murs = trace((-8.6, 0), (-9.0, -6.4), (9.0, -6.4), (8.6, 0))
            remplir(murs, degrade(-9, 0, 9, 0, c, mix(c, "#E9DCD0", 0.6), "#A898A8"))
            toit = trace(
                (-9.6, -6.0),
                (-7.6, -11.4, -2.4, -13.4),
                (2.4, -13.4),
                (7.6, -11.4, 9.6, -6.0),
                (0, -5.0, -9.6, -6.0),
            )
            remplir(toit, degrade(-9, 0, 9, 0, c, mix(c, "#EDE0D2", 0.6), "#A898A8"))
            with decoupe(toit):
                for k in range(-4, 5):  # sangles et motifs
                    courbe(
                        k * 0.5, -13.6, k * 1.4, -11, k * 2.2, -5, rgba(rouge, 180), 0.3
                    )
                courbe(-9.8, -7.6, 0, -6.5, 9.8, -7.6, rouge, 0.8)
                for k in range(13):
                    ovale(
                        -8.6 + 1.43 * k,
                        -7.3 + 0.42 * math.sin(math.pi * k / 12),
                        0.28,
                        0.28,
                        "#FFE2A4",
                    )
            remplir(rect(-8.8, -3.6, 17.6, 0.9), rouge)
            for k in range(12):
                remplir(
                    trace(
                        (-8.4 + 1.5 * k, -2.7),
                        (-7.8 + 1.5 * k, -3.5),
                        (-7.2 + 1.5 * k, -2.7),
                    ),
                    "#FFF2DC",
                )
            remplir(rect(-1.9, -6.2, 3.8, 6.2), rouge)
            remplir(rect(-1.4, -5.6, 2.8, 5.6), "#8E4A2E")
            for k in (-0.7, 0.7):
                remplir(
                    trace((k - 0.4, -2.8), (k, -4.2), (k + 0.4, -2.8), (k, -1.4)),
                    "#FFC83E",
                )
            ovale(0, -13.4, 2.5, 0.62, "#8E3A2E")
            for k in (-1.2, 0, 1.2):
                courbe(k, -13.0, 0, -14.6, -k, -13.0, "#C8763E", 0.24)

    def bete(x, y, e, c, sens, mouton=False):
        with repere(x, y, e, 0, sens):
            for dx in (-3.4, -2.2, 2.4, 3.6):
                ligne(dx, -3.6, dx + 0.2, 0, "#3A2A34" if mouton else c, 0.72)
            if mouton:
                ovale(0, -4.6, 4.4, 2.5, c)
                for k in range(7):
                    ovale(-3.6 + 1.2 * k, -5.6, 1.1, 1.0, mix(c, "#FFFFFF", 0.4))
                ovale(5.0, -5.6, 1.4, 1.0, "#3A2A34")
            else:
                remplir(
                    trace(
                        (-5, -5.4),
                        (-4.6, -8, 0, -7.4),
                        (4, -7.6, 5.4, -9.4),
                        (7.0, -12, 8.0, -11.8),
                        (10.4, -9.4),
                        (9.6, -8.4),
                        (7.6, -9.4),
                        (6.8, -6.4, 5.2, -4.4),
                        (0, -3.6, -5, -5.4),
                    ),
                    c,
                )
                courbe(-5, -7, -6.8, -5, -6.2, -2.4, mix(c, "#1A1020", 0.5), 0.9)
                courbe(4.2, -8.4, 5.2, -11.0, 7.2, -12.0, mix(c, "#1A1020", 0.5), 0.9)

    # 1.4 -- Cavalier au galop -------------------------------------------------

    def kalpak(e, sens=1):
        """Ak-kalpak de feutre blanc, brodé de noir, posé sur l'origine."""
        with repere(0, 0, e):
            coiffe = trace(
                (-2.2, 0),
                (-2.0, -4.0, -0.6, -6.4),
                (0, -7.0, 0.6, -6.4),
                (2.0, -4.0, 2.2, 0),
            )
            remplir(coiffe, degrade(-2.2, 0, 2.2, 0, "#FFFFFF", "#FBF6EE", "#C9BCCB"))
            for t in (-1, 0, 1):
                courbe(0, -6.6, t * 1.5, -3.6, t * 1.7, 0, "#241E2E", 0.2)
            for s in (-1, 1):
                trait(
                    trace(
                        (s * 0.95, -0.6),
                        (s * 0.1, -2.0, s * 0.95, -3.0),
                        (s * 1.6, -2.4, s * 0.9, -1.8),
                        ferme=False,
                    ),
                    "#241E2E",
                    0.24,
                )
            bord = trace(
                (-3.3, -0.4),
                (-2.4, -1.5, 0, -1.3),
                (2.4, -1.5, 3.3, -0.4),
                (1.6, 0.7, 0, 0.6),
                (-1.6, 0.7, -3.3, -0.4),
            )
            remplir(bord, degrade(0, -1.4, 0, 0.7, "#241E2E", "#3E3648"))
            courbe(-3.0, -0.5, 0, -1.5, 3.0, -0.5, "#FFFFFF", 0.17)
            ovale(0, -7.0, 0.42, 0.42, "#241E2E")
            ligne(0, -6.8, 0.9 * sens, -4.8, "#241E2E", 0.24)

    def galop(x, y, e):
        """Cheval et cavalier lancés vers la gauche."""
        with repere(x, y, e, 0, -1):
            ovale(0, 1.4, 21, 1.4, rgba("#123E30", 130))
            for k in range(11):  # poussière
                halo(
                    -20 - 1.6 * k,
                    0.4 - 0.5 * (k % 4),
                    2.4 + 0.2 * k,
                    1.5 + 0.12 * k,
                    "#FFF6DC",
                    130 - 8 * k,
                )
            robe, clair, noir = "#C87A42", "#F2B87A", "#3A2226"
            for pts, c in (
                ([(-8, -13), (-12.4, -9.0), (-14.6, -5.4), (-19.0, -2.4)], "#7E4430"),
                ([(8, -13), (13.4, -10.4), (15.0, -6.0), (18.6, -3.4)], "#7E4430"),
                ([(-9.6, -14.4), (-15.4, -11.4), (-18.6, -7.4), (-23.6, -6.6)], robe),
                ([(9.4, -14.6), (15.4, -14.0), (19.4, -10.4), (23.6, -11.4)], robe),
            ):
                jambe = lisser(pts, 8)
                remplir(
                    ruban(jambe, (2.6, 1.35, 0.78, 0.66)),
                    degrade(pts[0][0], 0, pts[3][0], 0, c, c, "#F6EDE2"),
                )
                xb, yb = pts[-1]
                s = 1 if xb > 0 else -1
                remplir(
                    trace(
                        (xb - s * 0.4, yb - 0.8),
                        (xb + s * 1.3, yb - 0.6),
                        (xb + s * 1.5, yb + 0.7),
                        (xb - s * 0.3, yb + 0.7),
                    ),
                    "#241820",
                )
            queue = trace(
                (-11.8, -19.8),
                (-16, -23.0, -21, -20.6),
                (-25.4, -18.6, -29.6, -20.6),
                (-26.4, -16.4, -21.6, -16.0),
                (-16.4, -15.6, -12.4, -16.4),
            )
            remplir(queue, degrade(-29, 0, -12, 0, "#5E3A32", noir))
            for k in range(4):
                courbe(
                    -12.4,
                    -19 + 0.7 * k,
                    -19,
                    -21 + 1.3 * k,
                    -27 + k,
                    -19.6 + 0.7 * k,
                    rgba("#C89A7A", 120),
                    0.2,
                )
            corps = trace(
                (-12.8, -16),
                (-12.8, -20.6, -8.6, -21.2),
                (-3, -20.0, 3, -20.4),
                (7, -21.2, 10.4, -24.4),
                (13.4, -28.0, 16.6, -29.6),
                (18.4, -30.6, 19.8, -29.6),
                (22.6, -27.0, 25.0, -23.0),
                (25.8, -21.2, 24.6, -20.4),
                (22.8, -20.0, 21.4, -21.6),
                (20.4, -22.6, 19.2, -22.6),
                (16.4, -18.0, 12.2, -13.6),
                (9.0, -10.8, 3.4, -11.8),
                (-3, -12.6, -8.6, -11.4),
                (-12.4, -11.6, -12.8, -16),
            )
            remplir(corps, degrade(-6, -10, 8, -28, "#7E4430", robe, clair))
            with decoupe(corps):
                halo(-9, -18.6, 4.4, 2.6, "#FFDCA8", 150)
                halo(0, -11, 12, 2.4, "#4E2426", 130)
                for k in range(3):
                    courbe(
                        9.4 + 1.1 * k,
                        -20 + 1.6 * k,
                        10.6 + 1.0 * k,
                        -17.4 + k,
                        10 + 0.8 * k,
                        -14.4,
                        rgba("#7E4430", 120),
                        0.3,
                    )
            remplir(
                trace((16.6, -29.2), (15.4, -31.4, 16.4, -32.6), (18.2, -30.0)), robe
            )
            remplir(
                trace(
                    (18.6, -29.0),
                    (20.4, -28.6, 23.4, -24.4),
                    (22.6, -23.4),
                    (19.6, -26.6, 18.0, -27.4),
                ),
                "#F6EDE2",
            )
            for i in range(13):  # crinière au vent
                t = i / 12
                px, py = 17.0 - 8.4 * t, -30.2 + 7.6 * t
                courbe(
                    px,
                    py,
                    px - 3.0,
                    py - 2.6 + 0.6 * math.sin(i),
                    px - 6.0 + 0.8 * t,
                    py - 1.0 + 0.8 * math.sin(2 * i),
                    (noir, "#5E3A32")[i % 2],
                    0.76,
                )
            ovale(19.6, -26.9, 0.58, 0.54, "#140A10")
            ovale(19.75, -27.1, 0.18, 0.18, "#FFFFFF")
            ovale(24.0, -22.2, 0.42, 0.34, "#3A1A20")
            courbe(24.6, -20.7, 23.4, -21.0, 22.4, -21.8, "#5E2A26", 0.22)
            for a, b in (
                ((19.8, -29.0), (17.8, -24.0)),
                ((22.8, -25.6), (21.0, -21.8)),
                ((18.8, -26.4), (21.8, -23.8)),
            ):
                ligne(*a, *b, "#C8263A", 0.44)
                ovale((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, 0.34, 0.34, "#FFD87E")
            for k in range(6):
                ovale(9.8 + 0.7 * k, -15.4 - 1.35 * k, 0.42, 0.42, "#FFD87E")
            trait(
                trace((8.8, -14.4), (12.4, -17.0, 13.6, -22.6), ferme=False),
                "#C8263A",
                0.42,
            )
            # Tapis de feutre
            tapis = trace(
                (-7.4, -21.0),
                (-1, -21.6, 5.2, -20.8),
                (5.6, -13.6),
                (-1, -12.2, -8.0, -13.6),
            )
            remplir(tapis, "#C8263A")
            trait(tapis, "#FFF2DC", 0.56)
            for k in range(3):
                corne(-4.8 + 3.6 * k, -16.0, 0.46, "#FFF2DC")
            # Cavalier penché, chapan bleu
            jambe = trace(
                (-2.4, -20),
                (3.0, -18.6, 5.0, -14.0),
                (3.4, -9.8),
                (6.0, -8.8),
                (5.6, -7.6),
                (0.6, -8.0),
                (1.0, -13),
                (-3.0, -15),
            )
            remplir(jambe, degrade(0, -20, 0, -8, "#4E3630", "#241A22"))
            chapan = trace(
                (-1.2, -33.6),
                (2.4, -34.6, 5.4, -32.6),
                (6.2, -27, 4.2, -21.6),
                (1.6, -17.4, -1.6, -17.6),
                (-7.0, -17.6, -9.8, -20.6),
                (-6.0, -26, -1.2, -33.6),
            )
            remplir(chapan, degrade(-8, -18, 5, -32, "#1E3E8E", "#2E62C4", "#5E96EA"))
            with decoupe(chapan):
                trait(
                    trace((3.6, -33.6), (3.4, -26, 1.4, -17.4), ferme=False),
                    "#FFD87E",
                    0.56,
                )
                for px, py in ((-3.0, -26), (-5.4, -20.8), (-0.6, -29.4)):
                    corne(px, py, 0.42, "#FFD87E")
            remplir(
                trace(
                    (-7.0, -22.6),
                    (-1, -20.4, 5.2, -22.6),
                    (5.0, -21.0),
                    (-1, -18.8, -7.8, -21.0),
                ),
                "#C8263A",
            )
            # Bras : rênes en main, fouet levé
            remplir(
                ruban(
                    lisser([(-1.0, -32.0), (-6.4, -34.6), (-7.0, -40.4)], 7),
                    (1.9, 1.7, 1.2),
                ),
                degrade(0, -40, 0, -31, "#5E96EA", "#2350A8"),
            )
            ovale(-7.0, -41.2, 1.0, 1.0, "#D99E74")
            ligne(-7.6, -40.4, -5.8, -45.4, "#8E4A2E", 0.5)
            courbe(-5.8, -45.4, -10.4, -48.4, -14.4, -44.0, "#4E2E2A", 0.3)
            remplir(
                ruban(
                    lisser([(4.0, -31.4), (7.4, -28.0), (11.8, -26.6)], 7),
                    (1.8, 1.5, 1.0),
                ),
                degrade(0, -32, 0, -25, "#5E96EA", "#2350A8"),
            )
            ovale(12.4, -26.4, 0.95, 0.85, "#D99E74")
            courbe(12.6, -26.0, 17, -22.0, 21.4, -22.6, "#C8263A", 0.26)
            # Tête
            with repere(4.4, -35.0, 1.06, 10):
                peau = "#D99E74"
                remplir(rect(-1.0, -1.2, 1.9, 2.4), mix(peau, "#5E2E1E", 0.35))
                visage = trace(
                    (-2.0, -3.6),
                    (-2.0, -5.8, 0.4, -6.0),
                    (2.3, -5.8, 2.3, -3.8),
                    (2.9, -3.0, 2.2, -2.6),
                    (2.2, -1.0, 1.3, -0.1),
                    (0.2, 0.6, -0.9, 0.0),
                    (-2.0, -1.2, -2.0, -3.6),
                )
                remplir(
                    visage,
                    degrade(-2, 0, 2.6, 0, mix(peau, "#8E4E36", 0.35), peau, "#F2C49A"),
                )
                ovale(1.4, -3.5, 0.27, 0.27, "#241418")
                courbe(0.8, -4.2, 1.5, -4.6, 2.2, -4.2, "#241418", 0.27)
                remplir(
                    trace((0.7, -1.7), (1.5, -2.3, 2.4, -1.8), (1.6, -1.4, 0.7, -1.7)),
                    "#241418",
                )
                courbe(1.0, -1.1, 1.5, -0.9, 1.9, -1.2, "#A84E3E", 0.24)
                ovale(-0.9, -3.2, 0.5, 0.7, mix(peau, "#8E4E36", 0.3))
                remplir(
                    trace((-2.0, -3.4), (-2.3, -5.4), (-0.6, -5.4), (-1.3, -3.8)),
                    "#241418",
                )
                with repere(0.2, -5.2, 1, -4):
                    kalpak(1.06, -1)

    def corne(x, y, e, c):
        """Motif kochkor muïuz : double corne de bélier."""
        with repere(x, y, e):
            for s in (-1, 1):
                trait(
                    trace(
                        (0, 2.2),
                        (0, -0.6),
                        (s * 0.2, -3.2, s * 2.2, -3.0),
                        (s * 4.0, -2.6, s * 3.6, -0.9),
                        (s * 3.0, 0.4, s * 1.9, -0.4),
                        ferme=False,
                    ),
                    c,
                    0.86,
                )

    def taigan(x, y, e):
        """Lévrier des Tian Shan en pleine course, tourné vers la gauche."""
        fauve, clair, sombre = "#4A4250", "#8E8698", "#241E2C"
        with repere(x, y, e, 0, -1):
            ovale(0, 1.6, 15, 1.0, rgba("#123E30", 120))
            for pts, c in (
                ([(-7.4, -9), (-10.0, -4.6), (-13.6, -3.0), (-17.4, 0.2)], sombre),
                ([(7.4, -8), (11.4, -5.0), (14.6, -2.6), (18.0, -2.0)], sombre),
                ([(-8.4, -9.6), (-12.6, -6.6), (-16.0, -4.6), (-20.4, -3.6)], fauve),
                ([(8.6, -8.6), (13.6, -7.4), (17.0, -5.4), (20.8, -5.8)], fauve),
            ):
                remplir(ruban(lisser(pts, 7), (2.0, 0.95, 0.55, 0.5)), c)
                ovale(pts[3][0] + 0.3, pts[3][1], 0.95, 0.5, c)
            queue = lisser(
                [(-10, -11), (-15.6, -12.4), (-20, -15.4), (-19.0, -18.0)], 8
            )
            remplir(ruban(queue, (0.8, 0.55, 0.42, 0.24)), fauve)
            for i in range(2, len(queue) - 1):
                plume(*queue[i], 172 - 5 * i, 3.4, 0.62, (clair, fauve, sombre)[i % 3])
            corps = trace(
                (-10.6, -10.4),
                (-8, -14.6, -2.4, -13.0),
                (3, -12.4, 6.6, -14.0),
                (9.4, -15.8, 11.6, -18.2),
                (13.2, -19.8, 15.4, -19.0),
                (19, -17.6, 22.4, -15.8),
                (23.0, -14.8, 21.6, -14.2),
                (18, -13.8, 15.4, -14.0),
                (13.4, -12.4, 12.0, -8.6),
                (9.4, -4.6, 5.4, -6.2),
                (1, -9.8, -3.4, -9.0),
                (-8.6, -6.6, -10.6, -10.4),
            )
            remplir(corps, degrade(0, -18, 0, -5, clair, fauve, sombre))
            with decoupe(corps):
                pelage(
                    [(-8, -11), (0, -11), (8, -11)],
                    2.4,
                    1.2,
                    -1,
                    0.2,
                    (clair, sombre),
                    0.12,
                    3,
                    120,
                )
                halo(8.6, -6.6, 3.4, 2.4, "#D9CEDC", 170)
            oreille = trace(
                (12.4, -18.6),
                (10.0, -20.0, 7.4, -18.2),
                (5.4, -16.4, 5.0, -14.6),
                (8.0, -15.0, 11.0, -16.2),
            )
            remplir(oreille, sombre)
            for k in range(6):
                plume(
                    9.6 - 0.9 * k,
                    -17.0 + 0.36 * k,
                    150 - 4 * k,
                    3.0,
                    0.42,
                    (clair, sombre)[k % 2],
                )
            ovale(14.9, -17.3, 0.46, 0.44, "#F2B44E")
            ovale(14.95, -17.3, 0.26, 0.28, "#0E0B14")
            ovale(22.4, -15.4, 0.55, 0.46, "#0E0B14")
            courbe(21.6, -14.6, 19.4, -14.9, 17.4, -15.4, sombre, 0.2)
            trait(
                trace((11.4, -14.4), (13.4, -14.6, 14.2, -16.4), ferme=False),
                "#C8263A",
                0.62,
            )

    # 1.5 -- Joueur de komouz --------------------------------------------------

    def musicien(x, y, e):
        peau = "#D99E74"
        with repere(x, y, e):
            halo(0, 0.6, 12, 1.4, "#123E30", 200)
            # Tapis chyrdak
            tapis = trace((-13.4, 1.4), (-11.4, -2.4), (11.4, -2.4), (13.4, 1.4))
            remplir(tapis, "#C8263A")
            trait(tapis, "#FFF2DC", 0.5)
            for k in range(5):
                corne(-8.8 + 4.4 * k, -0.6, 0.4, "#FFF2DC")
            # Jambes croisées
            for s in (-1, 1):
                remplir(
                    ruban(
                        lisser([(s * 1.6, -5.0), (s * 7.6, -3.6), (s * 1.4, -1.2)], 8),
                        (2.6, 2.2, 1.5),
                    ),
                    degrade(-8, 0, 8, 0, "#4E4662", "#2A2438"),
                )
            for s in (-1, 1):
                remplir(
                    trace(
                        (s * 0.4, -2.2),
                        (s * 3.4, -2.6, s * 4.0, -0.6),
                        (s * 2.0, 0.2, s * 0.2, -0.4),
                    ),
                    "#1E1622",
                )
            manteau = trace(
                (-3.8, -17.6),
                (0, -19.0, 3.8, -17.6),
                (4.8, -11, 5.6, -4.4),
                (0, -2.8, -5.6, -4.4),
                (-4.8, -11, -3.8, -17.6),
            )
            remplir(manteau, degrade(-5, 0, 5, 0, "#2E7E5E", "#1E5E4A", "#123E36"))
            with decoupe(manteau):
                for s in (-1, 1):
                    trait(
                        trace(
                            (s * 1.2, -18.6), (s * 0.8, -12, s * 1.6, -3), ferme=False
                        ),
                        "#FFD87E",
                        0.5,
                    )
                    corne(s * 3.4, -7.4, 0.42, "#FFD87E")
            remplir(trace((-1.0, -18.4), (0, -14.6), (1.0, -18.4)), "#FFFFFF")
            # Visage barbu et kalpak
            remplir(rect(-0.8, -19.8, 1.6, 2.2), mix(peau, "#5E2E1E", 0.35))
            ovale(0, -21.6, 2.0, 2.4, peau)
            for s in (-0.75, 0.75):
                courbe(s - 0.42, -21.7, s, -22.1, s + 0.42, -21.7, "#241418", 0.24)
                courbe(s - 0.5, -22.5, s, -22.9, s + 0.5, -22.5, "#F2EAEA", 0.28)
            remplir(
                trace(
                    (-1.9, -21.2),
                    (-1.0, -20.0, 0, -20.4),
                    (1.0, -20.0, 1.9, -21.2),
                    (1.9, -18.4, 0, -16.2),
                    (-1.9, -18.4, -1.9, -21.2),
                ),
                "#F6F0F0",
            )
            courbe(-0.55, -19.8, 0, -19.4, 0.55, -19.8, "#B04A3E", 0.27)
            with repere(0, -23.2, 1):
                kalpak(1.05)
            # Komouz
            with repere(-0.6, -9.4, 1, -24):
                remplir(
                    trace(
                        (-7.0, 0),
                        (-6.4, -2.6, -3.0, -2.4),
                        (0.4, -2.0, 2.6, -0.5),
                        (2.6, 0.5),
                        (0.4, 2.0, -3.0, 2.4),
                        (-6.4, 2.6, -7.0, 0),
                    ),
                    degrade(0, -2.6, 0, 2.6, "#F2BE7E", "#C98244", "#7E4426"),
                )
                remplir(rect(2.0, -0.45, 9.6, 0.9), "#A8623A")
                remplir(
                    trace((11.4, -0.62), (14.0, -0.9), (14.0, 0.9), (11.4, 0.62)),
                    "#7E4426",
                )
                for d in (-0.26, 0, 0.26):
                    ligne(-5.4, d, 13.0, d, "#FFFBEA", 0.09)
                for d in (-1.3, 1.3):
                    ligne(12.8, 0, 12.8, d, "#4E2A24", 0.32)
            for pts, l in (
                ([(-3.6, -16.6), (-6.4, -11.4), (-2.8, -8.0)], (1.6, 1.5, 1.0)),
                ([(3.6, -16.6), (8.0, -14.6), (7.4, -12.6)], (1.6, 1.4, 0.95)),
            ):
                remplir(
                    ruban(lisser(pts, 7), l),
                    degrade(0, -17, 0, -8, "#3E9470", "#1E5E4A"),
                )
                ovale(pts[2][0] + 0.4, pts[2][1] - 0.1, 0.95, 0.82, peau)

    def edelweiss(x, y, r, pied):
        courbe(x, y, x + 0.5, (y + pied) / 2, x, pied, "#8EB48E", 0.3)
        for k in range(3):
            feuille(
                x + 0.2,
                y + (pied - y) * (0.4 + 0.2 * k),
                (-150, -30, 200)[k],
                2.0,
                0.4,
                "#9EC49E",
                "#E2F2DC",
            )
        for i in range(9):
            a = i * 40 + 7
            plume(
                x,
                y,
                a,
                r * (1.0 if i % 2 else 0.8),
                r * 0.2,
                ("#FFFFFF", "#E9EEEA")[i % 2],
                "#C4D2C4",
            )
        for k in range(6):
            a = k * math.pi / 3
            ovale(
                x + 0.24 * r * math.cos(a),
                y + 0.22 * r * math.sin(a),
                r * 0.13,
                r * 0.13,
                "#F2D25E",
            )
        ovale(x, y, r * 0.14, r * 0.14, "#FFEDA4")

    def chyrdak():
        """Frise de feutre en mosaïque positive-négative."""
        remplir(rect(-1, 94.4, 102, 7), "#C8263A")
        for y in (94.4, 99.5):
            remplir(rect(-1, y, 102, 0.55), "#FFF2DC")
        for i in range(11):
            x = 9.1 * i
            remplir(
                trace((x, 95), (x + 9.1, 95), (x + 4.55, 99.5)),
                "#241E3E" if i % 2 else "#1E5E9E",
            )
            corne(x + 4.55, 96.9, 0.62, "#FFF2DC")
            with repere(x + 9.1, 97.6, 1, 180):
                corne(0, 0, 0.62, "#FFD23E")

    # 1.6 -- Drapeau -----------------------------------------------------------

    def drapeau():
        l, h = 20.0, 12.0
        jaune = "#FFFF00"
        with cadre_drapeau(l, h):
            painter.fillRect(QRectF(0, 0, l, h), QColor("#FF0000"))
            with repere(l / 2, h / 2, l / 550.47):
                for i in range(40):  # quarante rayons droits
                    with repere(0, 0, 1, 9 * i + 4.5):
                        remplir(
                            trace((60, -4.6), (66, -4.4, 98.8, 0), (66, 4.4, 60, 4.6)),
                            jaune,
                        )
                ovale(0, 0, 61, 61, jaune)
                anneau = QPainterPath()
                anneau.addEllipse(QPointF(0, 0), 51, 51)
                trait(anneau, "#FF0000", 5)
                with decoupe(anneau):
                    for s in (-1, 1):  # toundouk
                        for k in range(4):
                            courbe(
                                s * (52 - 12 * k),
                                44 + 6 * k,
                                s * (2 - 14 * k),
                                2 - 7 * k,
                                s * (-52 + 4 * k),
                                -2 - 15 * k,
                                "#FF0000",
                                4.4,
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
        tian_shan()
        lac()
        djety_ogouz()
        volee(((48, 22, 0.7), (52, 20, 0.5), (45, 25, 0.5)), "#3E5E96")
        alpage()
        burana(90, 68.0, 0.94)
        yourte(32.4, 67.4, 0.44, "#FFF6E6")
        yourte(42.0, 72.4, 0.62)
        for x, y, e, c, s in (
            (21.6, 66.0, 0.28, "#7E4430", 1),
            (26.0, 68.4, 0.32, "#FFF3E2", -1),
            (20.6, 69.6, 0.34, "#3A2A34", 1),
            (31.0, 71.6, 0.34, "#A8623A", 1),
        ):
            bete(x, y, e, c, s)
        for x, y, e, s in (
            (72, 71.0, 0.27, 1),
            (75.4, 72.2, 0.3, -1),
            (69.6, 72.8, 0.3, 1),
            (78.6, 70.8, 0.27, 1),
        ):
            bete(x, y, e, "#FFF6E9", s, True)
        taigan(38.6, 90.6, 0.62)
        galop(72.4, 90.4, 0.96)
        musicien(13.6, 91.0, 1.0)
        for x, y, r, p in (
            (95.8, 83.4, 3.1, 94.6),
            (90.4, 88.4, 2.6, 94.6),
            (98.0, 89.6, 2.3, 94.6),
            (30.2, 88.2, 2.5, 94.6),
            (34.6, 91.4, 1.9, 94.6),
            (85.0, 91.8, 1.9, 94.6),
        ):
            edelweiss(x, y, r, p)
        chyrdak()
        assombrir_bords("#0E2E5E", 85)
        drapeau()
    finally:
        painter.restore()
