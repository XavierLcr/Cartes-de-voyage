################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.105 – Islande                                                            #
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


def draw_iceland_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    Aux îles Vestmann, à la fin de l'été, les bébés macareux trompés par les lumières du
    village sont recueillis dans des cartons puis lancés du haut des falaises vers
    l'océan. Le volcan Eldfell veille derrière les maisons, un macareux adulte rapporte
    des lançons ; la frise reprend les jacquards des lopapeysa.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (63.0, 25.0)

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

    def feuillu(x, y, rx, ry, fond, moyen, clair, alea, finesse=1.0):
        """Masse de feuillage en petites touches, éclairée du côté du soleil."""
        ux = vers_soleil(x, y)[0]
        ovale(x, y, rx, ry, fond)
        lots = [[], [], []]
        for _ in range(int(rx * ry * 3.2 * densite) + 6):
            a, d = alea.uniform(0, 2 * math.pi), math.sqrt(alea.random()) * 1.07
            dx, dy = d * math.cos(a), d * math.sin(a)
            v = dx * ux * 0.8 - dy * 0.75 + alea.uniform(-0.4, 0.4)
            t = finesse * alea.uniform(0.75, 1.3)
            lots[2 if v > 0.62 else 1 if v > -0.15 else 0].append(
                (QPointF(x + dx * rx, y + dy * ry), 0.62 * t, 0.42 * t)
            )
        for touches, couleur in zip(lots, (fond, moyen, clair)):
            painter.setBrush(QColor(couleur))
            for touche in touches:
                painter.drawEllipse(*touche)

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

    # 1.2 -- Ciel, océan et glacier --------------------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 60),
            degrade(0, 0, 0, 47, "#1E66C2", "#62B2EA", "#CFE8EA", "#FFE0A8"),
        )
        halo(*SOLEIL, 46, 30, "#FFF3B4", 245)
        rayons(*SOLEIL, 34, 120, "#FFFBE0", 60)
        ovale(*SOLEIL, 5.2, 5.2, "#FFFFF0")
        alea = random.Random(1973)
        for x, y, l, h in ((40, 9, 9, 2.2), (88, 12, 9, 2.4), (36, 27, 7, 1.4)):
            nuage(x, y, l, h, "#FFFFFF", "#FFF0D8", "#A8C6E8", alea, 28)

    def ocean():
        alea = random.Random(12)
        montagne(
            (
                (36, 47),
                (45, 42),
                (51, 38.0),
                (57, 36.4),
                (63, 38.0),
                (72, 42.4),
                (84, 47),
            ),
            48,
            "#FFF6EC",
            "#A9BCE6",
            alea,
        )
        for x1, x2 in ((36, 48), (69, 84)):
            remplir(trace((x1, 48), ((x1 + x2) / 2, 44.6, x2, 48)), "#6E8EC2")
        remplir(
            rect(-1, 47, 102, 52),
            degrade(0, 47, 0, 94, "#4E9ED2", "#1E7EBC", "#125EA2", "#0E3E7E"),
        )
        vagues(47.4, 94, ("#FFFFFF", "#8ED2EE", "#0E4E92"), alea, 330, -1, 102)
        reflets(SOLEIL[0], 47.4, 72, ("#FFFBE2", "#FFE29E"), alea, 130, 1.7)

    # 1.3 -- Heimaey -----------------------------------------------------------

    def eldfell():
        alea = random.Random(23)
        remplir(
            trace(
                (-2, 60),
                (-2, 46),
                (10, 43, 22, 47),
                (36, 51, 47, 56.6),
                (30, 60, -2, 60),
            ),
            degrade(0, 44, 0, 59, "#A8CE66", "#5E9E4E"),
        )
        cone = trace(
            (-8, 54),
            (4, 42.6),
            (10.6, 32.4),
            (13.4, 29.6, 16.6, 31.6),
            (19.6, 29.8, 22.0, 33.0),
            (28, 43.0),
            (40, 54.6),
            (16, 57.4, -8, 54),
        )
        remplir(cone, degrade(-2, 0, 38, 0, "#6E3440", "#B2553E", "#F0A66E"))
        with decoupe(cone):
            for _ in range(nombre(150)):
                y = alea.uniform(32, 55)
                t = alea.uniform(-1, 1)
                x = 16.4 + t * (4 + 0.9 * (y - 31))
                courbe(
                    x,
                    y,
                    x + 0.8 * t,
                    y + 1.4,
                    x + 1.8 * t,
                    y + 2.8,
                    rgba(
                        alea.choice(("#FFD0A0", "#5E2A38", "#D8784E", "#8E3E3E")), 130
                    ),
                    0.4,
                )
            ovale(16.4, 31.4, 5.0, 1.4, "#5E2E3A")
            for k in range(9):  # herbe gagnant le pied du cône
                feuillu(
                    -3 + 5.6 * k,
                    54.4 + 0.5 * math.sin(k),
                    4.2,
                    1.6,
                    "#5E9E4E",
                    "#8EC25A",
                    "#D2E67E",
                    alea,
                    0.8,
                )
        x = 0.4
        for rang, y in enumerate((53.6, 57.0)):
            x = 0.6 + 1.6 * rang
            while x < 36 + 3 * rang:
                l, h = alea.uniform(2.3, 3.4), alea.uniform(1.7, 2.5)
                c = alea.choice(
                    ("#FFFFFF", "#F2503E", "#FFC94E", "#5EAEDC", "#FFF2D2", "#7ECBA2")
                )
                toit = alea.choice(("#C2363E", "#2E6EA8", "#3E8E62", "#4E4E6E"))
                remplir(
                    rect(x, y - h, l, h),
                    degrade(x, 0, x + l, 0, mix(c, "#4E4E7E", 0.2), c),
                )
                remplir(
                    trace(
                        (x - 0.3, y - h), (x + l / 2, y - h - 1.4), (x + l + 0.3, y - h)
                    ),
                    toit,
                )
                for k in range(2):
                    remplir(
                        rect(x + 0.5 + 1.1 * k, y - 0.7 * h, 0.55, 0.7),
                        "#FFE68E" if alea.random() < 0.6 else "#4E6E92",
                    )
                x += l + alea.uniform(0.3, 1.1)
        trait(
            trace((-2, 59.4), (20, 60.4, 40, 58.0), (45, 57.2, 47, 56.6), ferme=False),
            rgba("#FFFFFF", 220),
            0.6,
        )

    def orgues(contour, x1, x2, y1, y2, alea, pas=1.5):
        """Falaise d'orgues basaltiques."""
        remplir(contour, degrade(x1, 0, x2, 0, "#8E86A2", "#565272", "#2E2C4A"))
        with decoupe(contour):
            x = x1
            while x < x2:
                l = pas * alea.uniform(0.7, 1.3)
                c = alea.choice(("#7A7494", "#4A4666", "#686284", "#3A3856"))
                h = y1 + alea.uniform(0, 3)
                remplir(
                    rect(x, h, l, y2 - h),
                    degrade(
                        x,
                        0,
                        x + l,
                        0,
                        mix(c, "#FFE6C2", 0.22),
                        c,
                        mix(c, "#141430", 0.4),
                    ),
                )
                for _ in range(3):
                    y = alea.uniform(h, y2)
                    ligne(x, y, x + l, y + 0.2, rgba("#1E1C38", 150), 0.18)
                x += l

    def ilot():
        alea = random.Random(8)
        contour = trace(
            (82.6, 62),
            (84.0, 52),
            (84.8, 43),
            (87.4, 36.6),
            (92, 34.4),
            (97, 36.2),
            (102, 40),
            (102, 62),
        )
        orgues(contour, 82, 102, 36, 63, alea, 1.2)
        remplir(
            trace(
                (84.8, 42.6),
                (86.4, 36.4, 92, 33.4),
                (98, 34.6, 102, 38.6),
                (102, 41.0),
                (96, 38.4, 92, 38.8),
                (88, 39, 84.8, 42.6),
            ),
            degrade(84, 0, 102, 0, "#C8E272", "#5E9E4E"),
        )
        for _ in range(nombre(60)):
            ovale(alea.uniform(85, 101), alea.uniform(42, 58), 0.24, 0.2, "#FFFFFF")
        halo(92, 62.2, 13, 1.7, "#FFFFFF", 240)

    # 1.4 -- Falaise -----------------------------------------------------------

    def falaise():
        alea = random.Random(77)
        mur = trace(
            (58, 72), (70.4, 73.6), (72.6, 80), (73.6, 88), (76.4, 98), (52, 98)
        )
        orgues(mur, 54, 77, 73, 98, alea, 1.8)
        halo(76, 94, 7, 2.2, "#FFFFFF", 230)
        pre = trace(
            (-2, 98),
            (-2, 66.4),
            (18, 63.0, 40, 66.6),
            (60, 70.0, 70.8, 72.8),
            (72.6, 74.6, 69.8, 77.0),
            (64, 78.6, 62.6, 84),
            (61.8, 90, 58, 98),
        )
        remplir(pre, degrade(0, 65, 0, 96, "#BCDC64", "#7DB84E", "#3E8648"))
        with decoupe(pre):
            for x, y, l in (
                (8, 74, 12),
                (34, 72, 13),
                (54, 80, 9),
                (20, 86, 14),
                (44, 92, 11),
            ):
                halo(x, y, l, 2.4, "#E6F08A", 110)
            herbes(
                420,
                (-2, 67, 71, 96),
                3.4,
                ("#D6EA74", "#5E9E46", "#3E7E3E", "#A2CE56"),
                alea,
                0.35,
            )
        for x, y in (
            (6.6, 84),
            (35, 86),
            (31.6, 91.6),
            (64.0, 76.4),
            (3.6, 92),
            (58.4, 86.4),
            (43.6, 76),
        ):  # armérie maritime
            for dx, dy in ((0, 0), (-1.5, 0.6), (1.4, 0.5), (0.5, 1.2)):
                courbe(
                    x + dx,
                    y + dy,
                    x + dx - 0.3,
                    y + dy + 1.4,
                    x + dx * 0.5,
                    y + 3.2,
                    "#5E9E46",
                    0.22,
                )
                ovale(x + dx, y + dy, 0.95, 0.72, "#F27EB2")
                ovale(x + dx - 0.2, y + dy - 0.2, 0.44, 0.3, "#FFC2DC")

    def perchoir():
        """Rocher herbu du premier plan."""
        alea = random.Random(3)
        bloc = trace(
            (71, 98),
            (73.4, 91.6),
            (78, 88.8),
            (85, 87.8),
            (94, 88.2),
            (102, 86.4),
            (102, 98),
        )
        orgues(bloc, 70, 103, 87, 98, alea, 2.6)
        halo(75, 95, 7, 1.8, "#FFFFFF", 220)
        remplir(
            trace(
                (73.4, 91.8),
                (77, 87.4, 86, 87.4),
                (95, 87.8, 102, 85.6),
                (102, 89.4),
                (95, 92.2, 88, 91.0),
                (80, 90.8, 73.4, 91.8),
            ),
            degrade(0, 87, 0, 92, "#C8E272", "#5E9E46"),
        )
        herbes(46, (75, 88, 101, 91), 2.2, ("#D6EA74", "#5E9E46", "#A2CE56"), alea, 0.3)

    # 1.5 -- Macareux ----------------------------------------------------------

    def bebe_macareux(x, y, e, angle, battement=1.0):
        """Poussin prêt pour le large : face grise, bec encore sombre."""
        noir, gris = "#2A3048", "#8E98AE"
        with repere(x, y, e, angle):
            # Aile du fond, queue et pattes
            remplir(
                trace(
                    (-0.6, -2.4),
                    (-1.6, -8.0 * battement, -7.4, -11.0 * battement),
                    (-7.2, -5.2 * battement, -4.6, -1.0),
                ),
                degrade(0, -11, 0, 0, "#5E6884", "#3A4260"),
            )
            remplir(trace((-6.0, 0.4), (-10.4, 0.2), (-9.4, 2.6), (-5.4, 2.6)), noir)
            for dy in (0, 0.8):
                courbe(
                    -4.4, 3.0 + 0.4 * dy, -6.4, 4.4 + dy, -8.4, 4.6 + dy, "#D8A27E", 0.6
                )
            corps = trace(
                (-7.0, 0.8),
                (-4.4, -3.8, 1.6, -3.8),
                (6.6, -3.2, 6.0, 0.4),
                (4.2, 4.2, -1.4, 4.0),
                (-5.0, 3.6, -7.0, 0.8),
            )
            remplir(corps, degrade(0, -4, 0, 4, "#4A5474", noir))
            remplir(
                trace(
                    (-5.4, 1.6),
                    (0, 0.4, 5.8, 0.6),
                    (4.0, 4.1, -1.4, 3.9),
                    (-4.4, 3.4, -5.4, 1.6),
                ),
                "#FFFFFF",
            )
            ovale(6.4, -2.0, 3.0, 2.8, noir)
            ovale(7.1, -1.7, 2.1, 1.9, gris)
            remplir(
                trace((8.6, -2.9), (12.0, -1.6), (11.6, -0.9), (8.6, -0.3)),
                degrade(0, -3, 0, 0, "#5E5E72", "#2E2E42"),
            )
            ovale(7.4, -2.2, 0.62, 0.64, "#12101C")
            ovale(7.2, -2.45, 0.22, 0.22, "#FFFFFF")
            # Aile proche
            aile = trace(
                (2.4, -2.6),
                (2.4, -8.0 * battement, -2.0, -13.4 * battement),
                (-3.6, -13.6 * battement, -4.0, -12.0 * battement),
                (-5.6, -6.0 * battement, -3.0, -0.8),
                (0, 0.6, 2.4, -2.6),
            )
            remplir(aile, degrade(3, 0, -5, 0, "#5A648A", noir))
            with decoupe(aile):
                for k in range(6):
                    courbe(
                        1.6 - 0.9 * k,
                        -1.8,
                        0.4 - 0.9 * k,
                        -6 * battement,
                        -2.4 - 0.4 * k,
                        -12.4 * battement,
                        rgba("#A8B4D2", 130),
                        0.26,
                    )

    def macareux(x, y, e, sens):
        """Adulte au bec multicolore, chargé de lançons."""
        noir, nuit = "#161A2C", "#444E74"
        with repere(x, y, e, 0, sens):
            halo(0, 0.4, 9, 1.4, "#141430", 200)
            for px in (-1.6, 3.2):  # palmes
                ligne(px, -2.4, px + 0.4, -0.4, "#E8682E", 1.1)
                remplir(
                    trace(
                        (px - 0.3, -0.9),
                        (px - 1.8, 0.9),
                        (px + 0.2, 0.5),
                        (px + 1.3, 1.1),
                        (px + 2.2, 0.4),
                        (px + 3.6, 0.6),
                        (px + 1.0, -1.0),
                    ),
                    degrade(0, -1, 0, 1, "#FF9A3E", "#D8501E"),
                )
            remplir(
                trace((-6.0, -6.6), (-10.6, -1.8), (-8.4, -1.2), (-4.0, -3.2)), noir
            )
            corps = trace(
                (-6.4, -4.4),
                (-9.0, -12.0, -5.0, -19.0),
                (-3.4, -22.8, 1.4, -22.8),
                (6.6, -21.4, 7.4, -13.0),
                (7.6, -4.4, 2.0, -2.0),
                (-3.6, -1.0, -6.4, -4.4),
            )
            remplir(corps, degrade(-8, 0, 7, 0, nuit, noir))
            ventre = trace(
                (0.2, -18.6),
                (6.4, -20.2, 7.4, -13.0),
                (7.6, -4.4, 2.0, -2.0),
                (-3.4, -1.2, -4.2, -6.4),
                (-4.4, -13.6, 0.2, -18.6),
            )
            remplir(ventre, degrade(-4, 0, 7, 0, "#CBD4EA", "#FFFFFF", "#FFF6E6"))
            with decoupe(ventre):
                pelage(
                    [(-2.6, -14), (0.6, -9), (3.4, -5), (5.4, -12)],
                    2.6,
                    1.3,
                    0.1,
                    1.0,
                    ("#DDE4F2", "#FFFFFF", "#C8D2E8"),
                    0.24,
                    3,
                    60,
                )
            aile = trace(
                (-3.6, -18.6),
                (-9.6, -13.4, -10.0, -4.2),
                (-9.6, -1.8, -7.6, -3.4),
                (-1.6, -8.4, -0.6, -16.0),
                (-1.0, -19.4, -3.6, -18.6),
            )
            remplir(aile, degrade(-10, 0, 0, 0, nuit, "#242A44", noir))
            for k in range(5):
                courbe(
                    -3.4 + 0.5 * k,
                    -15.2 + 1.0 * k,
                    -7.4 + 0.7 * k,
                    -11.0 + 1.2 * k,
                    -8.6 + 0.6 * k,
                    -5.0 + 0.6 * k,
                    rgba("#8E9AC6", 170),
                    0.3,
                )
            # Tête : calotte noire, joue blanche
            tete = trace(
                (-3.4, -21.0),
                (-4.8, -30.8, 2.4, -31.2),
                (8.0, -31.0, 8.0, -25.6),
                (7.8, -21.0, 4.4, -20.4),
                (0, -19.6, -3.4, -21.0),
            )
            remplir(tete, degrade(-4, 0, 7, 0, nuit, noir))
            remplir(
                trace(
                    (-1.4, -24.8),
                    (-0.8, -29.8, 4.2, -29.6),
                    (7.8, -29.0, 7.8, -25.4),
                    (7.4, -21.6, 3.4, -21.8),
                    (-0.6, -21.8, -1.4, -24.8),
                ),
                degrade(-1, 0, 8, 0, "#C6CEE2", "#FFFFFF"),
            )
            courbe(-0.9, -26.4, 0.8, -26.8, 2.4, -26.6, rgba("#6E7A9E", 170), 0.34)
            # Lançons en travers du bec
            for k in range(6):
                px = 9.0 + 0.72 * k
                courbe(
                    px,
                    -24.6,
                    px + 0.5,
                    -22.0,
                    px - 0.5 + 0.34 * k,
                    -18.8 + 0.35 * (k % 3),
                    "#6E8EB8",
                    0.95,
                )
                courbe(
                    px,
                    -24.6,
                    px + 0.5,
                    -22.0,
                    px - 0.5 + 0.34 * k,
                    -18.8 + 0.35 * (k % 3),
                    "#E6F2FF",
                    0.5,
                )
            # Bec
            bec = trace(
                (6.8, -29.0),
                (12.4, -29.6, 14.8, -24.0),
                (12.0, -21.4, 7.2, -21.6),
                (6.2, -25.2, 6.8, -29.0),
            )
            remplir(bec, degrade(7, -29, 14, -22, "#FF6E3E", "#F2402E", "#B8242E"))
            with decoupe(bec):
                remplir(
                    trace((6, -30), (9.0, -30), (8.0, -25.4, 9.2, -21), (6, -21)),
                    "#5E7296",
                )
                courbe(9.2, -30, 8.3, -25.4, 9.4, -21, "#FFD24E", 0.8)
                for k in range(2):
                    courbe(
                        11.0 + 1.3 * k,
                        -30,
                        10.2 + 1.3 * k,
                        -25.4,
                        11.0 + 1.3 * k,
                        -21,
                        "#FFB25E",
                        0.3,
                    )
                courbe(6.6, -24.6, 10.4, -24.8, 14.8, -23.9, "#7E1626", 0.3)
            ovale(7.2, -23.8, 0.9, 1.1, "#FFB23E")
            # Œil cerclé de rouge
            remplir(trace((3.3, -28.0), (4.6, -29.9), (5.9, -28.0)), "#5E7296")
            ovale(4.6, -27.2, 1.15, 1.1, "#E2402E")
            ovale(4.6, -27.2, 0.8, 0.78, "#120E1A")
            ovale(4.35, -27.5, 0.27, 0.27, "#FFFFFF")

    # 1.6 -- Enfants en lopapeysa ----------------------------------------------

    def enfant(x, y, e, sens, pull, clair, bas, cheveux, mains, tresses):
        peau, rose = "#FFD8BC", "#F28E7E"
        ombre = mix(peau, "#A84E4E", 0.28)
        with repere(x, y, e, 0, sens):
            halo(0, 0.3, 6.2, 1.0, "#1E4A32", 190)
            for s in (-1, 1):  # pantalon et bottes
                remplir(
                    trace(
                        (0.2 * s, -10), (0.5 * s, -3.2), (2.9 * s, -3.2), (3.2 * s, -10)
                    ),
                    degrade(-3, 0, 3, 0, mix(bas, "#0E1A3E", 0.25), bas),
                )
                remplir(
                    trace(
                        (0.4 * s, -4.4),
                        (0.5 * s, 0.4),
                        (3.0 * s, 0.4, 4.0 * s, 0.4),
                        (3.8 * s, -1.2, 3.1 * s, -1.6),
                        (3.1 * s, -4.4),
                    ),
                    degrade(-4, 0, 4, 0, "#D89A1E", "#FFC93E"),
                )
            # Bras
            for (hx, hy), s in zip(mains, (-1, 1)):
                ex, ey = (2.8 * s + hx) / 2 + 0.7 * s, (-17.0 + hy) / 2 + 0.9
                axe = lisser([(2.5 * s, -17.0), (ex, ey), (hx, hy)], 8)
                remplir(
                    ruban(axe, (1.5, 1.3, 1.05)),
                    mix(pull, "#0E1A3E", 0.12 if s < 0 else 0.0),
                )
                remplir(ruban(axe[-5:], (1.2, 1.15)), clair)
                ovale(hx + 0.3 * s, hy - 0.6, 0.95, 0.95, peau)
            torse = trace(
                (-3.0, -18.4),
                (0, -19.6, 3.0, -18.4),
                (4.2, -14, 3.6, -8.8),
                (0, -8.0, -3.6, -8.8),
                (-4.2, -14, -3.0, -18.4),
            )
            remplir(
                torse,
                degrade(
                    -4,
                    0,
                    4,
                    0,
                    mix(pull, "#0E1A3E", 0.25),
                    pull,
                    mix(pull, "#FFFFFF", 0.14),
                ),
            )
            with decoupe(torse):  # empiècement jacquard
                for j, r in enumerate((2.4, 3.5, 4.6, 5.7, 6.7)):
                    n = 9 + 3 * j
                    for k in range(n):
                        t = math.radians(4 + 172 * (k + 0.5) / n)
                        px, py = 1.16 * r * math.cos(t), -20.4 + r * math.sin(t)
                        if j % 2:
                            remplir(
                                trace(
                                    (px - 0.42, py),
                                    (px, py - 0.5),
                                    (px + 0.42, py),
                                    (px, py + 0.5),
                                ),
                                clair,
                            )
                        else:
                            remplir(
                                trace(
                                    (px - 0.45, py + 0.34),
                                    (px, py - 0.5),
                                    (px + 0.45, py + 0.34),
                                ),
                                "#FFFFFF" if j else clair,
                            )
                for k in range(9):
                    remplir(
                        trace((-4.2 + k, -9.0), (-3.7 + k, -9.9), (-3.2 + k, -9.0)),
                        clair,
                    )
            remplir(rect(-1.4, -20.4, 2.8, 1.7), clair)
            # Cheveux derrière, visage, frange
            if tresses:
                for s in (-1, 1):
                    axe = lisser(
                        [
                            (2.6 * s, -22.6),
                            (4.6 * s - 1.0, -20.6),
                            (4.6 * s - 2.0, -17.6),
                        ],
                        6,
                    )
                    remplir(
                        ruban(axe, (0.9, 0.95, 0.5)),
                        degrade(0, -23, 0, -17, cheveux, mix(cheveux, "#8E4E1E", 0.3)),
                    )
                    ovale(4.6 * s - 2.0, -17.4, 0.55, 0.45, "#F2503E")
            ovale(0, -23.0, 3.15, 3.2, degrade(-3, 0, 3, 0, ombre, peau))
            remplir(
                trace(
                    (-3.2, -22.6),
                    (-3.4, -26.4, 0, -26.4),
                    (3.4, -26.4, 3.2, -22.6),
                    (2.4, -24.8, 0.2, -25.0),
                    (-2.2, -24.8, -3.2, -22.6),
                ),
                cheveux,
            )
            for px in (-0.8, 1.7):
                ovale(px, -23.1, 0.42, 0.52, "#22304E")
                ovale(px - 0.12, -23.32, 0.15, 0.15, "#FFFFFF")
                courbe(
                    px - 0.6,
                    -24.2,
                    px,
                    -24.6,
                    px + 0.6,
                    -24.2,
                    mix(cheveux, "#6E3A1E", 0.4),
                    0.22,
                )
            for px in (-1.8, 2.4):
                ovale(px, -21.9, 0.72, 0.46, rgba(rose, 170))
            courbe(0.3, -22.6, 0.8, -22.2, 0.4, -21.9, rgba("#C26E5E", 190), 0.24)
            remplir(
                trace(
                    (-0.7, -21.4), (0.4, -21.1, 1.5, -21.4), (0.5, -19.7, -0.7, -21.4)
                ),
                "#8E2436",
            )
            remplir(
                trace(
                    (-0.5, -21.35),
                    (0.4, -21.1, 1.3, -21.35),
                    (0.4, -20.7, -0.5, -21.35),
                ),
                "#FFFFFF",
            )
            # Bonnet à pompon
            remplir(
                trace(
                    (-3.4, -24.6),
                    (-3.6, -29.6, 0, -29.6),
                    (3.6, -29.6, 3.4, -24.6),
                    (0, -26.2, -3.4, -24.6),
                ),
                degrade(-3, 0, 3, 0, mix(pull, "#0E1A3E", 0.3), pull),
            )
            courbe(-3.4, -24.9, 0, -26.7, 3.4, -24.9, clair, 1.3)
            for k in range(5):
                remplir(
                    trace(
                        (-2.4 + 1.2 * k - 0.4, -27.0),
                        (-2.4 + 1.2 * k, -27.9),
                        (-2.4 + 1.2 * k + 0.4, -27.0),
                    ),
                    "#FFFFFF",
                )
            ovale(0, -29.9, 1.3, 1.2, clair)

    def carton(x, y, e):
        """Carton percé de trous, avec un poussin impatient."""
        with repere(x, y, e):
            remplir(
                trace((-6.0, -8.0), (-3.6, -9.8), (7.6, -9.8), (6.0, -8.0)), "#7E5232"
            )
            with repere(1.4, -9.6, 1):  # poussin
                remplir(
                    trace((-3.0, 2.6), (-3.8, -3.6, 0, -4.2), (3.8, -3.6, 3.0, 2.6)),
                    "#2A3048",
                )
                ovale(0.7, -1.4, 2.2, 1.9, "#8E98AE")
                remplir(trace((2.3, -2.3), (5.2, -1.3), (2.4, -0.4)), "#3A3A50")
                ovale(1.1, -1.9, 0.55, 0.58, "#12101C")
                ovale(0.95, -2.1, 0.2, 0.2, "#FFFFFF")
                for d in (-0.8, 0, 0.7):
                    courbe(d - 0.4, -3.8, d - 0.8, -4.8, d - 0.2, -5.4, "#5E6884", 0.24)
            remplir(
                rect(-6, -8, 12, 8),
                degrade(-6, 0, 6, 0, "#A8723E", "#D8A262", "#E8BC80"),
            )
            remplir(trace((-6, -8), (-9.0, -6.2), (-8.6, -5.0), (-6, -6.6)), "#C28E52")
            remplir(trace((6, -8), (9.0, -6.6), (8.6, -5.4), (6, -6.6)), "#F2CC92")
            for px in (-3.6, -1.2, 1.2, 3.6):
                ovale(px, -5.4, 0.55, 0.55, "#6E4426")
            remplir(rect(-0.8, -8, 1.6, 8), rgba("#FFF2CE", 120))

    # 1.7 -- Frise et drapeau --------------------------------------------------

    def frise():
        """Maille jacquard : flocons, chevrons et losanges."""
        fond, blanc, bleu = "#22406E", "#F6F2E8", "#6EB2DC"
        remplir(rect(-1, 94.0, 102, 8), fond)
        u = 0.62
        for k in range(86):
            x = -1 + 1.2 * k
            for y, c in ((94.2, blanc), (99.2, blanc)):
                remplir(
                    trace(
                        (x, y),
                        (x + 0.6, y + 0.7),
                        (x + 1.2, y),
                        (x + 1.2, y + 0.4),
                        (x + 0.6, y + 1.1),
                        (x, y + 0.4),
                    ),
                    c if k % 2 else bleu,
                )
        for k in range(13):
            x = 1.0 + 8.2 * k
            for i, j in (
                (0, 0),
                (1, 1),
                (-1, 1),
                (1, -1),
                (-1, -1),
                (2, 0),
                (-2, 0),
                (0, 2),
                (0, -2),
                (3, 1),
                (-3, 1),
                (3, -1),
                (-3, -1),
                (3, 2),
                (-3, 2),
                (3, -2),
                (-3, -2),
                (2, 2),
                (-2, 2),
                (2, -2),
                (-2, -2),
            ):
                remplir(
                    trace(
                        (x + u * (i - 0.5), 97.2 + u * (j - 0.42)),
                        (x + u * i, 97.2 + u * (j + 0.1)),
                        (x + u * (i + 0.5), 97.2 + u * (j - 0.42)),
                        (x + u * (i + 0.5), 97.2 + u * (j + 0.14)),
                        (x + u * i, 97.2 + u * (j + 0.62)),
                        (x + u * (i - 0.5), 97.2 + u * (j + 0.14)),
                    ),
                    blanc,
                )
            for j, l in ((-2, 0), (-1, 1), (0, 2), (1, 1), (2, 0)):
                for i in range(-l, l + 1):
                    if (i + j) % 2 == 0:
                        ovale(
                            x + 4.1 + u * i,
                            97.2 + u * j,
                            0.3,
                            0.27,
                            "#E2503E" if abs(i) + abs(j) < 2 else bleu,
                        )

    def drapeau():
        l, h = 20.0, 14.4
        u = l / 25
        with cadre_drapeau(l, h):
            remplir(rect(0, 0, l, h), "#02529C")
            for ep, c in ((4, "#FFFFFF"), (2, "#DC1E35")):
                remplir(rect(0, (9 - ep / 2) * u, l, ep * u), c)
                remplir(rect((9 - ep / 2) * u, 0, ep * u, h), c)

    # 1.8 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        ocean()
        eldfell()
        ilot()
        volee(((80, 28, 0.7), (77, 31, 0.55), (84, 24.6, 0.6)), "#2E3A5E")
        falaise()
        bebe_macareux(90.0, 21.0, 0.44, -14, 0.7)
        bebe_macareux(69.6, 45.4, 0.98, -16)
        enfant(
            48.6,
            89.4,
            1.3,
            1,
            "#2E6EB8",
            "#FFF4DE",
            "#4E5E92",
            "#FFD36E",
            ((-6.4, -26.2), (8.8, -26.2)),
            True,
        )
        enfant(
            20.0,
            91.4,
            1.3,
            1,
            "#C2404A",
            "#FFF4DE",
            "#3E5E7E",
            "#C8783E",
            ((-5.6, -11.4), (5.6, -11.4)),
            False,
        )
        carton(20.0, 83.4, 1.2)
        perchoir()
        macareux(87.4, 90.0, 1.22, -1)
        frise()
        assombrir_bords("#0E1E4E", 75)
        drapeau()
    finally:
        painter.restore()
