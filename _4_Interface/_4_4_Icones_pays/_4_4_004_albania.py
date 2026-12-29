################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.004 – Albanie                                                            #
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


def draw_albania_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    Pause-café pour l'aigle à deux têtes du drapeau : une tasse par bec. Le bar est l'un des quelque
    170 000 bunkers semés dans le pays au temps de la dictature, dont beaucoup ont trouvé une seconde
    vie. Derrière, Berat, « la ville aux mille fenêtres », et les montagnes albanaises ; frise de qilim
    rouge et noir.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (62.0, 12.0)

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

    def moellons(contour, zone, l, h, tons, joint, graine, alpha=255):
        """Appareil de pierres irrégulier, limité à un contour."""
        x1, y1, x2, y2 = zone
        alea = random.Random(graine)
        with decoupe(contour):
            remplir(contour, joint)
            y = y1
            while y < y2:
                ht = h * alea.uniform(0.85, 1.15)
                x = x1 - alea.random() * l
                while x < x2:
                    lg = l * alea.uniform(0.6, 1.35)
                    painter.fillRect(
                        QRectF(x + 0.05, y + 0.05, lg - 0.1, ht - 0.1),
                        rgba(alea.choice(tons), alpha),
                    )
                    x += lg
                y += ht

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

    # 1.2 -- Berat et les Alpes ------------------------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 60),
            degrade(0, 0, 0, 52, "#3E9EDC", "#8ED2EE", "#D6F2EA", "#FFF6D6"),
        )
        x, y = SOLEIL
        rayons(x, y, 24, 120, "#FFFFFF", 66)
        halo(x, y, 21, 19, "#FFF2A2", 240)
        ovale(x, y, 4.6, 4.6, "#FFFBDE")
        alea = random.Random(1912)
        for cx, cy, l, h in ((42.0, 9.0, 7.0, 2.8), (88.0, 13.0, 9.0, 3.6)):
            nuage(cx, cy, l, h, "#FFFFFF", "#FFF6E6", "#9EC2DE", alea, 24)

    def alpes():
        alea = random.Random(27)
        montagne(
            (
                (28, 48),
                (40, 27),
                (47, 34),
                (57, 21.6),
                (66, 33),
                (76, 24),
                (84, 32),
                (94, 20.6),
                (104, 36),
                (110, 48),
            ),
            58,
            "#A8BEB2",
            "#5E829A",
            alea,
            ("#FFFFFF", "#C2D6EA"),
            31,
            1.0,
        )
        remplir(
            rect(-1, 38, 102, 22),
            degrade(0, 38, 0, 58, rgba("#F2F6E6", 0), rgba("#F6F6DE", 170)),
        )

    def berat():
        """La ville aux mille fenêtres, étagée sous sa citadelle."""
        colline = trace(
            (-1, 27.0),
            (8, 22.6, 20, 24.0),
            (34, 26.4, 42, 40.0),
            (47, 50, 54, 58),
            (54, 62),
            (-1, 62),
        )
        remplir(colline, degrade(0, 24, 0, 60, "#7EA66E", "#4E8662"))
        alea = random.Random(9)
        with decoupe(colline):
            for _ in range(26):
                feuillu(
                    alea.uniform(0, 48),
                    alea.uniform(26, 58),
                    alea.uniform(1.8, 3.2),
                    alea.uniform(1.2, 2.0),
                    "#2E6E52",
                    "#4E9A5E",
                    "#BEDA7E",
                    alea,
                    0.8,
                )
        mur = trace(
            (1, 26.4),
            (1, 21.0),
            (3, 21.0),
            (3, 22.2),
            (5, 22.2),
            (5, 21.0),
            (7, 21.0),
            (7, 22.4),
            (15, 22.8),
            (15, 20.0),
            (17, 20.0),
            (17, 21.4),
            (19, 21.4),
            (19, 20.0),
            (21, 20.0),
            (21, 24.6),
            (27, 26.4),
            (27, 28.6),
            (1, 28.0),
        )
        moellons(
            mur,
            (0, 19, 28, 30),
            1.8,
            0.9,
            ("#E2CCA2", "#D2B88E", "#EED8B2"),
            "#A28A6A",
            4,
        )
        for x, y, e, n in (
            (6, 36.0, 0.9, 4),
            (15.4, 35.0, 0.94, 5),
            (25.4, 36.4, 0.94, 4),
            (33.6, 40.0, 0.8, 4),
            (2.6, 43.4, 1.0, 5),
            (13.0, 43.2, 1.06, 5),
            (24.2, 44.0, 1.06, 5),
            (35.0, 47.0, 0.98, 5),
            (7.0, 51.6, 1.16, 5),
            (19.4, 51.8, 1.16, 5),
            (31.6, 53.0, 1.12, 5),
            (42.4, 54.6, 0.94, 4),
        ):
            maison(x, y, e, n)

    def maison(x, y, e, n):
        """Façade blanche percée de grandes fenêtres."""
        with repere(x, y, e):
            l = 1.05 * n
            remplir(
                rect(-l + 0.6, -2.4, 2 * l - 1.2, 3.0),
                degrade(-l, 0, l, 0, "#C2B29E", "#EADCC6"),
            )
            remplir(
                rect(-l, -5.8, 2 * l, 3.6), degrade(-l, 0, l, 0, "#DCE2E6", "#FFFFFF")
            )
            remplir(
                trace(
                    (-l - 0.7, -5.6), (-l + 1.2, -7.6), (l - 1.2, -7.6), (l + 0.7, -5.6)
                ),
                degrade(0, -7.6, 0, -5.6, "#D2764E", "#A8543E"),
            )
            for k in range(n):
                px = -l + 0.55 + 2.0 * k * (l - 0.55) / n
                remplir(rect(px, -5.2, 1.25, 2.3), "#5E3E36")
                remplir(rect(px + 0.2, -5.0, 0.85, 1.9), "#7EA2BE")

    def prairie():
        alea = random.Random(173)
        pre = trace(
            (-1, 57.6), (20, 55.6, 44, 57.0), (70, 58.8, 101, 55.0), (101, 95), (-1, 95)
        )
        remplir(pre, degrade(0, 56, 0, 94, "#BEE27E", "#7EC25E", "#3E8E52"))
        for x, y, e, c, motif in (
            (9.0, 62.0, 0.6, "#E23E3E", 1),
            (40.0, 60.6, 0.5, "#F2C23E", 0),
            (97.0, 61.0, 0.6, "#E2563E", 1),
            (4.0, 72.6, 0.9, "#5EAEDC", 2),
        ):
            petit_bunker(x, y, e, c, motif)
        for _ in range(nombre(90)):  # coquelicots et marguerites
            x, y = alea.uniform(0, 100), 58 + 34 * alea.random()
            r = 0.16 + 0.012 * (y - 56)
            ovale(
                x,
                y,
                r,
                0.8 * r,
                alea.choice(("#FF4E3E", "#FFFFFF", "#FFE25E", "#FF6E5E")),
            )
        herbes(
            190, (-1, 60, 101, 94), 3.0, ("#3E8E4E", "#6EB256", "#CEEA8E"), alea, 0.15
        )

    def petit_bunker(x, y, e, couleur, motif):
        """Champignon de béton repeint."""
        with repere(x, y, e):
            ovale(0, 1.0, 9.0, 1.4, rgba("#2E5E42", 110))
            coque = trace((-8.0, 1.0), (-8.0, -7.6, 0, -8.0), (8.0, -7.6, 8.0, 1.0))
            remplir(
                coque,
                degrade(
                    -8,
                    0,
                    8,
                    -4,
                    mix(couleur, "#3E2E5E", 0.34),
                    couleur,
                    mix(couleur, "#FFFFFF", 0.3),
                ),
            )
            with decoupe(coque):
                if motif == 1:
                    for px, py, r in (
                        (-4.6, -4.4, 1.2),
                        (0.0, -6.2, 1.3),
                        (4.4, -4.6, 1.2),
                        (-6.6, -0.6, 1.0),
                        (6.6, -0.8, 1.0),
                    ):
                        ovale(px, py, r, 0.86 * r, "#FFFFFF")
                elif motif == 2:
                    for k in range(5):
                        corolle(
                            -5.6 + 2.8 * k,
                            -4.6 + 0.5 * (k - 2) ** 2,
                            1.4,
                            6,
                            0,
                            "#FFFFFF",
                            "#FFE25E",
                            0.5,
                        )
            remplir(
                trace(
                    (-3.6, -2.8),
                    (0, -3.6, 3.6, -2.8),
                    (3.6, -1.0),
                    (0, -1.6, -3.6, -1.0),
                ),
                "#1E1E2E",
            )

    # 1.3 -- Le bunker-café ----------------------------------------------------

    def bunker():
        """Coupole de béton, fleurie à la peinture ; la meurtrière sert de comptoir."""
        ovale(74, 87.4, 33, 3.6, rgba("#1E4E36", 130))
        coque = trace(
            (43.4, 87.6),
            (43.0, 82.6),
            (45.4, 82.0),
            (46.0, 48.0, 74.0, 46.4),
            (101.0, 48.0, 102.4, 82.0),
            (105, 82.6),
            (105, 87.6),
        )
        remplir(
            coque, degrade(46, 60, 100, 54, "#8E96A6", "#C2C8CE", "#E6E8E6", "#B2B8C2")
        )
        alea = random.Random(67)
        with decoupe(coque):
            for _ in range(nombre(320)):
                r = alea.uniform(0.1, 0.34)
                ovale(
                    alea.uniform(43, 101),
                    alea.uniform(46, 88),
                    r,
                    0.7 * r,
                    rgba(alea.choice(("#FFFFFF", "#7E8696", "#9EA6B2")), 130),
                )
            for a, b in ((56, 0), (80, 1)):
                trait(
                    trace(
                        *zigzag(a, 48 + b, a - 5 + 9 * b, 58, 6, 0.7, alea), ferme=False
                    ),
                    rgba("#6E7686", 160),
                    0.3,
                )
            for x, y, r, c, d in (
                (52.4, 66.0, 3.6, "#FF5E7E", "#FFE25E"),
                (50.4, 77.0, 3.0, "#FFC23E", "#E2563E"),
                (58.0, 79.6, 3.3, "#5E9EF2", "#FFFFFF"),
                (68.0, 81.6, 2.8, "#FF8E3E", "#FFE27E"),
                (78.0, 80.2, 3.4, "#E24E9E", "#FFE27E"),
                (88.0, 81.0, 3.0, "#FFD23E", "#FF7E3E"),
                (96.6, 76.0, 3.6, "#3EBEA2", "#FFFFFF"),
                (95.0, 64.0, 2.8, "#FF6E5E", "#FFE27E"),
            ):
                corolle(x, y, r, 7, 20 * x, c, mix(c, "#FFFFFF", 0.4), 0.42)
                ovale(x, y, 0.3 * r, 0.3 * r, d)
            painter.fillRect(
                QRectF(43, 80, 62, 9),
                degrade(0, 80, 0, 88, rgba("#3E4E6E", 0), rgba("#3E4E6E", 110)),
            )
        remplir(
            trace((43.0, 82.6), (74, 86.0, 105, 82.6), (105, 87.6), (43.4, 87.6)),
            degrade(43, 0, 101, 0, "#7E8698", "#C2C8CE", "#9EA6B2"),
        )

    def comptoir():
        """Meurtrière élargie, auvent rayé, machine à expresso."""
        baie = rect(56.6, 57.0, 35.0, 15.0)
        remplir(baie, degrade(0, 57, 0, 72, "#4E2E32", "#8E4E3A"))
        with decoupe(baie):
            halo(75, 60, 18, 12, "#FFC25E", 210)
            ligne(80, 62.4, 93, 62.4, "#5E3626", 0.8)
            for k in range(5):
                remplir(
                    rect(81.0 + 2.2 * k, 60.4, 1.4, 1.9),
                    ("#FFFFFF", "#FF7E5E", "#FFE27E", "#7ECEDC", "#FFFFFF")[k],
                )
            cafetier(70.4, 74.0)
        # Machine à expresso
        remplir(
            rect(80.4, 64.8, 10.4, 6.6), degrade(0, 64.8, 0, 71.4, "#F2F6FA", "#A2AEBE")
        )
        remplir(rect(79.8, 63.6, 11.6, 1.7), "#D2303E")
        remplir(rect(82.0, 68.0, 7.2, 3.4), "#3E4656")
        for px in (83.6, 87.4):
            remplir(rect(px - 0.8, 67.6, 1.6, 1.0), "#C2CAD6")
            remplir(
                trace(
                    (px - 0.9, 69.6),
                    (px + 0.9, 69.6),
                    (px + 0.6, 71.3),
                    (px - 0.6, 71.3),
                ),
                "#FFFFFF",
            )
        trait(
            trace(
                (85.6, 63.4),
                (84.6, 61.8, 85.6, 60.2),
                (86.6, 58.8, 85.6, 57.2),
                ferme=False,
            ),
            rgba("#FFFFFF", 200),
            0.6,
        )
        remplir(
            rect(54.6, 71.6, 39.0, 2.0), degrade(0, 71.6, 0, 73.6, "#E2A25E", "#A8683E")
        )
        # Auvent
        for k in range(10):
            x1, x2 = 54.6 + 3.9 * k, 54.6 + 3.9 * (k + 1)
            a1, a2 = 57.4 + 3.32 * k, 57.4 + 3.32 * (k + 1)
            remplir(
                trace(
                    (a1, 51.6), (a2, 51.6), (x2, 57.6), ((x1 + x2) / 2, 60.2, x1, 57.6)
                ),
                "#E22E36" if k % 2 == 0 else "#FFFFFF",
            )
        painter.fillRect(QRectF(54.6, 57.0, 39, 0.5), rgba("#5E1E2E", 70))

    def membre(points, largeurs, couleur):
        """Bras ou jambe, articulation arrondie."""
        p = ruban(lisser(points, 8), largeurs)
        p.addEllipse(QPointF(*points[0]), largeurs[0], largeurs[0])
        p.setFillRule(Qt.FillRule.WindingFill)
        remplir(p, couleur)

    def cafetier(x, y):
        """Le patron, moustache et qeleshe, le bonnet de feutre blanc."""
        peau, ombre, clair = "#E2A67E", "#B2705A", "#FFD0A6"
        with repere(x, y, 0.92):
            membre([(4.0, -6.8), (7.4, -4.4), (5.0, -2.4)], (1.9, 1.6, 1.1), "#F2F2F6")
            remplir(
                trace(
                    (-6.0, 0),
                    (-6.4, -7.0, -3.0, -8.4),
                    (3.0, -8.4),
                    (6.4, -7.0, 6.0, 0),
                ),
                "#FFFFFF",
            )
            for s in (-1, 1):
                remplir(
                    trace(
                        (1.6 * s, -8.4),
                        (3.6 * s, -8.4),
                        (6.0 * s, -6.6, 5.2 * s, 0),
                        (2.6 * s, 0),
                    ),
                    "#7E1E2E",
                )
            remplir(ruban([(0, -7.4), (0, -10.0)], (1.7, 1.6)), ombre)
            ovale(0, -12.0, 3.9, 4.1, degrade(-4, 0, 4, 0, ombre, peau, clair))
            for s in (-1, 1):
                ovale(3.8 * s, -11.8, 0.8, 1.1, peau)
                courbe(
                    1.5 * s - 0.9,
                    -12.4,
                    1.5 * s,
                    -13.5,
                    1.5 * s + 0.9,
                    -12.4,
                    "#2E1A1E",
                    0.5,
                )
                remplir(
                    trace(
                        (0, -10.8),
                        (2.2 * s, -11.4, 3.8 * s, -9.4),
                        (2.0 * s, -9.0, 0, -9.8),
                    ),
                    "#5E5660",
                )
            ovale(0, -11.3, 0.9, 0.8, ombre)
            courbe(-1.2, -9.2, 0, -8.4, 1.2, -9.2, "#8E2E36", 0.5)
            remplir(
                trace(
                    (-3.9, -13.4),
                    (-4.0, -18.2, 0, -18.2),
                    (4.0, -18.2, 3.9, -13.4),
                    (0, -14.6, -3.9, -13.4),
                ),
                degrade(-4, 0, 4, 0, "#DCDCE6", "#FFFFFF"),
            )
            # Bras qui sert
            membre(
                [(-4.4, -6.6), (-8.6, -4.6), (-13.0, -6.6)], (2.1, 1.7, 1.2), "#FFFFFF"
            )
            ovale(-13.6, -6.9, 1.4, 1.2, clair)

    def ardoise(x, y):
        """KAFE, à la craie."""
        remplir(
            trace(
                (x - 5.4, y),
                (x - 4.4, y - 13.0),
                (x + 4.4, y - 13.0),
                (x + 5.4, y),
                (x + 4.0, y),
                (x + 3.6, y - 1.6),
                (x - 3.6, y - 1.6),
                (x - 4.0, y),
            ),
            "#B2744A",
        )
        remplir(
            trace(
                (x - 4.2, y - 2.6),
                (x - 3.5, y - 12.0),
                (x + 3.5, y - 12.0),
                (x + 4.2, y - 2.6),
            ),
            "#24363E",
        )
        lettres = QPainterPath()
        for pts in (
            ((-2.9, -11), (-2.9, -8.6)),
            ((-1.8, -11), (-2.9, -9.8), (-1.8, -8.6)),
            ((-1.3, -8.6), (-0.6, -11), (0.1, -8.6)),
            ((-1.05, -9.4), (-0.15, -9.4)),
            ((1.7, -11), (0.7, -11), (0.7, -8.6)),
            ((0.7, -9.8), (1.5, -9.8)),
            ((3.2, -11), (2.3, -11), (2.3, -8.6), (3.2, -8.6)),
            ((2.3, -9.8), (3.0, -9.8)),
        ):
            lettres.moveTo(x + pts[0][0], y + pts[0][1])
            for px, py in pts[1:]:
                lettres.lineTo(x + px, y + py)
        trait(lettres, "#FFFFFF", 0.44)
        remplir(
            trace(
                (x - 1.7, y - 6.8),
                (x - 1.5, y - 3.8, x, y - 3.8),
                (x + 1.5, y - 3.8, x + 1.7, y - 6.8),
            ),
            "#FFE27E",
        )
        trait(
            trace(
                (x + 1.6, y - 6.2), (x + 2.8, y - 5.8, x + 1.3, y - 4.6), ferme=False
            ),
            "#FFE27E",
            0.4,
        )

    # 1.4 -- L'aigle à deux têtes ----------------------------------------------

    def tasse(x, y, sens):
        """Petite tasse blanche au liseré rouge, bien fumante."""
        with repere(x, y, 1, 0, sens):
            trait(
                trace(
                    (2.2, -1.6),
                    (4.2, -1.6, 3.6, 0.2),
                    (3.2, 1.0, 1.9, 0.8),
                    ferme=False,
                ),
                "#FFFFFF",
                0.7,
            )
            remplir(
                trace((-2.7, -2.2), (-2.4, 2.0, 0, 2.0), (2.4, 2.0, 2.7, -2.2)),
                degrade(-2.7, 0, 2.7, 0, "#FFFFFF", "#CEDAEA"),
            )
            ovale(0, -2.2, 2.7, 0.75, "#FFFFFF")
            ovale(0, -2.1, 2.2, 0.5, "#4E261E")
            ligne(-2.35, -0.6, 2.35, -0.6, "#E22E36", 0.44)

    def tabouret():
        for a, b in (
            ((-3.4, -17.0), (-6.4, 0)),
            ((3.4, -17.0), (6.4, 0)),
            ((0, -17.0), (0, 0.8)),
        ):
            ligne(*a, *b, "#8E5A3E", 1.2)
        ligne(-5.4, -6.0, 5.4, -6.0, "#C28A5E", 1.0)
        ovale(0, -17.0, 7.0, 1.8, "#7E1E2E")
        ovale(0, -17.8, 7.0, 1.8, "#E23E4E")

    def aigle():
        """De face, une tête de chaque côté, comme sur le drapeau."""
        noir, bleu, clair = "#16162A", "#34406E", "#6E82BE"
        ovale(0, 0.8, 11, 1.7, rgba("#1E4E36", 130))
        remplir(
            trace(
                (-3.4, -16.0),
                (-5.0, -8.0, -4.4, -3.0),
                (-2.4, -5.0),
                (-1.4, -1.4),
                (0, -4.0),
                (1.4, -1.4),
                (2.4, -5.0),
                (4.4, -3.0),
                (5.0, -8.0, 3.4, -16.0),
            ),
            degrade(0, -16, 0, -2, noir, bleu),
        )
        tabouret()
        # Serres
        for s in (-1, 1):
            for a in (60, 90, 120):
                t = math.radians(a)
                ligne(
                    2.8 * s,
                    -18.6,
                    2.8 * s + 2.6 * math.cos(t),
                    -18.6 + 2.4 * math.sin(t),
                    "#FFB23E",
                    0.9,
                )
        # Cous et corps
        for s in (-1, 1):
            remplir(
                ruban(
                    lisser([(1.0 * s, -34.0), (2.6 * s, -41.6), (6.6 * s, -47.4)], 8),
                    (5.2, 3.7, 3.3),
                ),
                degrade(0, -48, 0, -34, bleu, noir),
            )
        corps = trace(
            (0, -40.6),
            (6.4, -40.0, 8.0, -33.0),
            (9.4, -23.6, 4.4, -18.4),
            (0, -15.8, -4.4, -18.4),
            (-9.4, -23.6, -8.0, -33.0),
            (-6.4, -40.0, 0, -40.6),
        )
        remplir(corps, degrade(-8, 0, 8, 0, noir, bleu, noir))
        with decoupe(corps):
            for r in range(6):
                for k in range(-4, 5):
                    courbe(
                        2.2 * k - 1.0 + 1.1 * (r % 2),
                        -36.4 + 2.9 * r,
                        2.2 * k + 1.1 * (r % 2),
                        -34.6 + 2.9 * r,
                        2.2 * k + 1.0 + 1.1 * (r % 2),
                        -36.4 + 2.9 * r,
                        rgba(clair, 170),
                        0.36,
                    )
        for s in (-1, 1):
            with repere(0, 0, 1, 0, s):
                # Aile qui tient la tasse
                for k in range(6):
                    a = 96 - 13 * k
                    plume(
                        9.6 + 0.9 * k,
                        -29.4 - 0.7 * k,
                        a,
                        10.4 - 0.9 * k,
                        1.5,
                        bleu if k % 2 else noir,
                    )
                aile = ruban(
                    lisser(
                        [(5.4, -36.6), (10.0, -30.0), (15.6, -31.4), (17.4, -38.0)], 8
                    ),
                    (3.0, 3.2, 2.6, 1.5),
                )
                remplir(aile, degrade(5, 0, 18, 0, noir, bleu, clair))
                # Tête
                for a, l in ((140, 4.2), (164, 5.0), (188, 5.0), (212, 4.6)):
                    plume(6.4, -49.4, a, l, 1.3, bleu)
                remplir(
                    trace(
                        (4.4, -49.0),
                        (4.6, -53.0, 8.4, -53.2),
                        (11.6, -53.2, 12.4, -50.4),
                        (12.6, -47.0, 10.6, -45.4),
                        (6.0, -44.2, 4.4, -49.0),
                    ),
                    radial(9.6, -50.6, 6.4, clair, bleu, noir),
                )
                remplir(
                    trace(
                        (11.6, -51.2),
                        (13.6, -51.8, 14.6, -50.0),
                        (15.4, -48.4, 14.4, -45.6),
                        (13.6, -47.4, 11.0, -47.4),
                    ),
                    degrade(11, -51, 14, -46, "#FFE27E", "#FFC23E", "#D2822E"),
                )
                courbe(10.6, -48.6, 12.4, -48.2, 13.6, -48.4, "#A85E1E", 0.4)
                ovale(12.6, -50.2, 0.34, 0.26, "#A85E1E")
                tasse(17.4, -43.0, 1)
                for q in range(3):
                    plume(
                        18.4, -37.6, -100 + 26 * q, 4.4, 0.95, bleu if q % 2 else noir
                    )
        # La première savoure, la seconde lorgne la tasse voisine
        courbe(-10.8, -49.8, -9.6, -48.4, -8.2, -49.8, "#FFFFFF", 0.7)
        ovale(9.6, -49.8, 1.6, 1.7, "#FFFFFF")
        ovale(9.0, -49.6, 0.86, 1.0, "#16162A")
        ligne(7.4, -52.2, 11.6, -51.2, clair, 0.9)
        courbe(-11.2, -51.2, -9.4, -52.8, -7.4, -51.6, clair, 0.7)
        for px in (-17.6, 17.6):
            trait(
                trace(
                    (px, -46.4),
                    (px - 1.2, -48.2, px, -50.0),
                    (px + 1.2, -51.8, px, -53.6),
                    ferme=False,
                ),
                rgba("#FFFFFF", 235),
                0.7,
            )

    # 1.5 -- Frise et drapeau --------------------------------------------------

    def frise():
        """Qilim : losanges à crochets, rouge et noir."""
        remplir(rect(-1, 92.9, 102, 8), "#C21E2E")
        c = 100 / 8
        for k in range(9):
            x = c * k
            remplir(
                trace((x - 5.4, 96.5), (x, 93.2), (x + 5.4, 96.5), (x, 99.8)), "#1A1622"
            )
            remplir(
                trace((x - 3.9, 96.5), (x, 94.1), (x + 3.9, 96.5), (x, 98.9)), "#FFF2DC"
            )
            remplir(
                trace((x - 2.7, 96.5), (x, 94.9), (x + 2.7, 96.5), (x, 98.1)), "#C21E2E"
            )
            remplir(etoile(x, 96.5, 1.1, 0.5, 4), "#FFC93E")
            m = x + c / 2
            for s in (-1, 1):
                trait(
                    trace(
                        (m - 1.8, 96.5 + 2.8 * s),
                        (m - 1.8, 96.5 + 1.0 * s),
                        (m + 1.8, 96.5 + 1.0 * s),
                        (m + 1.8, 96.5 + 2.8 * s),
                        ferme=False,
                    ),
                    "#FFC93E",
                    0.5,
                )
                remplir(etoile(m, 96.5 + 2.5 * s, 0.8, 0.5, 4), "#FFF2DC")
        ligne(-1, 92.9, 101, 92.9, "#FFF2DC", 0.5)

    def drapeau():
        """Aigle noir à deux têtes sur fond rouge."""
        l, h = 17.64, 12.6
        with cadre_drapeau(l, h):
            painter.fillRect(QRectF(0, 0, l, h), QColor("#FF0000"))
            with repere(l / 2, 0.5 * h, h / 100):
                noir = "#000000"
                for s in (-1, 1):
                    with repere(0, 0, 1, 0, s):
                        remplir(
                            trace(
                                (-1, -14),
                                (1, -28),
                                (5, -38, 11, -42),
                                (17, -44, 19, -38.6),
                                (24, -38.4, 24.6, -32.6),
                                (21.4, -35.2, 19, -34.6),
                                (21.6, -32.4, 21.4, -29.4),
                                (18, -32.4, 15, -31),
                                (12, -26, 14, -16),
                                (12, 4),
                                (-1, 8),
                            ),
                            noir,
                        )
                        for q in range(9):  # neuf plumes par aile
                            a = -72 + 17 * q
                            plume(14, -8, a, 28 - 0.35 * abs(q - 3) ** 1.6, 2.9, noir)
                        remplir(
                            trace(
                                (6, -14),
                                (14, -24, 20, -22),
                                (26, -14, 22, 0),
                                (16, 12, 6, 12),
                            ),
                            noir,
                        )
                        remplir(
                            ruban([(4, 14), (13, 19), (21, 20)], (4.0, 2.6, 1.6)), noir
                        )
                        for a in (-34, 4, 42, 84):
                            plume(20, 20, a, 8, 1.3, noir)
                remplir(
                    trace(
                        (-9, -12), (9, -12), (13, 6, 4, 26), (-4, 26), (-13, 6, -9, -12)
                    ),
                    noir,
                )
                for q in range(7):
                    plume(0, 18, 54 + 12 * q, 27 - 1.1 * abs(q - 3), 2.7, noir)

    # 1.6 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        alpes()
        berat()
        prairie()
        bunker()
        comptoir()
        ardoise(92.4, 90.8)
        with repere(27.0, 90.4, 1.04):
            aigle()
        assombrir_bords("#1E3E4E", 50)
        frise()
        drapeau()
    finally:
        painter.restore()
