################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.220 – Espagne                                                            #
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


def draw_spain_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    Le taureau ne charge pas : il joue de la guitare flamenca pour la danseuse. Les bovins distinguent
    d'ailleurs mal le rouge, c'est le mouvement qui les attire. Derrière, la Sagrada Família, en
    chantier depuis 1882 et coiffée de sa grande croix en 2026, une tour humaine catalane, l'Alhambra
    devant la Sierra Nevada, et Don Quichotte qui charge un moulin de la Manche. Paella au premier
    plan ; frise de trencadís, la mosaïque de tessons chère à Gaudí.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (69.0, 17.0)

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

    # 1.2 -- Le couchant et la sierra ------------------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 64),
            degrade(0, 0, 0, 56, "#C22E5E", "#F2684E", "#FFAE52", "#FFE28E"),
        )
        x, y = SOLEIL
        rayons(x, y, 28, 140, "#FFF2B2", 76)
        halo(x, y, 27, 25, "#FFE67E", 250)
        ovale(x, y, 6.0, 6.0, "#FFFBD6")
        alea = random.Random(1882)
        for cx, cy, l, h in ((30.0, 21.0, 6.4, 2.2), (88.0, 9.0, 8.0, 2.8)):
            nuage(cx, cy, l, h, "#FFF6E2", "#FFC2A2", "#C25E8E", alea, 24)

    def grenade():
        """L'Alhambra, devant la Sierra Nevada enneigée."""
        alea = random.Random(1238)
        montagne(
            (
                (-8, 48),
                (0, 34),
                (6, 30.4),
                (12, 32.6),
                (17, 29.6),
                (25, 37),
                (32, 44),
                (38, 52),
            ),
            54,
            "#D28E9E",
            "#8E5E9A",
            alea,
            ("#FFFFFF", "#E2C6E2"),
            37.0,
            0.9,
        )
        colline = trace(
            (-1, 47.4), (10, 45.4, 20, 49.0), (30, 53, 37, 58), (37, 66), (-1, 66)
        )
        remplir(colline, degrade(0, 46, 0, 62, "#6E9E4E", "#3E6E4A"))
        for x, y, l, h in (
            (-1, 43.0, 9.0, 6.6),
            (7.0, 41.6, 5.0, 8.0),
            (11.4, 44.0, 9.4, 5.6),
            (13.4, 38.6, 5.4, 11.0),
            (20.4, 43.4, 4.4, 7.0),
            (24.4, 47.0, 5.0, 4.6),
        ):
            remplir(
                rect(x, y, l, h),
                degrade(x, 0, x + l, 0, "#B25E4E", "#E8986A", "#F6B682"),
            )
            n = max(2, int(l / 1.3))
            for k in range(n):
                remplir(
                    rect(x + k * l / n + 0.12, y - 0.8, 0.56 * l / n, 0.9), "#E8986A"
                )
            for k in range(max(1, int(l / 2.4))):
                px = x + (k + 0.5) * l / max(1, int(l / 2.4))
                remplir(
                    trace(
                        (px - 0.44, y + 3.6),
                        (px - 0.44, y + 2.5),
                        (px, y + 1.7, px + 0.44, y + 2.5),
                        (px + 0.44, y + 3.6),
                    ),
                    "#6E2E3E",
                )
        for _ in range(38):
            x = alea.uniform(-1, 34)
            feuillu(
                x,
                50.0 + 0.012 * (x - 6) ** 2 + alea.uniform(-0.6, 7),
                alea.uniform(1.6, 2.6),
                alea.uniform(1.2, 1.8),
                "#2E6244",
                "#4E8E4E",
                "#BECE6E",
                alea,
                0.7,
            )
        for x, y, h in ((1.6, 52.0, 6.4), (22.6, 53.0, 6.0), (30.0, 57.0, 5.4)):
            remplir(
                trace(
                    (x - 0.9, y),
                    (x - 1.0, y - 0.6 * h, x, y - h),
                    (x + 1.0, y - 0.6 * h, x + 0.9, y),
                ),
                degrade(x - 1, 0, x + 1, 0, "#1E4E3E", "#4E8252"),
            )

    # 1.3 -- La Manche ---------------------------------------------------------

    def moulin(x, y, e, angle):
        """Tour blanchie à la chaux, toit conique, quatre ailes de bois."""
        with repere(x, y, e):
            remplir(
                trace((-3.4, 0), (-3.0, -7.4), (3.0, -7.4), (3.4, 0)),
                degrade(-3.4, 0, 3.4, 0, "#C2A2B6", "#FFF6E6", "#FFFFFF"),
            )
            remplir(
                trace((-3.5, -7.2), (0, -11.6), (3.5, -7.2), (0, -6.4, -3.5, -7.2)),
                degrade(-3.5, 0, 3.5, 0, "#3E3246", "#7E6272"),
            )
            remplir(rect(-0.8, -2.6, 1.6, 2.6), "#5E3E4E")
            for px in (-1.7, 0, 1.7):
                remplir(rect(px - 0.24, -6.0, 0.48, 0.6), "#5E3E4E")
            with repere(0.9, -8.0, 1, angle):
                for q in range(4):
                    with repere(0, 0, 1, 90 * q):
                        ligne(0, 0, 8.6, 0, "#3E2630", 0.42)
                        remplir(rect(2.0, 0.1, 6.4, 1.7), rgba("#FFF2DA", 120))
                        for k in range(6):
                            ligne(
                                2.0 + 1.28 * k, 0, 2.0 + 1.28 * k, 1.8, "#3E2630", 0.2
                            )
                        for k in (0.6, 1.2, 1.8):
                            ligne(2.0, k, 8.4, k, "#3E2630", 0.2)
            ovale(0.9, -8.0, 0.6, 0.6, "#3E2630")

    def manche():
        alea = random.Random(1605)
        colline = trace(
            (57, 62), (64, 48.6, 74, 43.8), (86, 38.4, 101, 37.6), (101, 68), (57, 68)
        )
        remplir(colline, degrade(0, 38, 0, 60, "#F2C25E", "#D2924E", "#B2744E"))
        with decoupe(colline):
            for k in range(7):
                courbe(
                    56,
                    62 + 1.6 * k,
                    76,
                    43 + 2.8 * k,
                    102,
                    40.4 + 3.2 * k,
                    rgba("#A85E3E", 90),
                    0.4,
                )
            for _ in range(26):
                feuillu(
                    alea.uniform(60, 100),
                    alea.uniform(46, 62),
                    1.2,
                    0.8,
                    "#5E6E3E",
                    "#8E9A4E",
                    "#D2CE7E",
                    alea,
                    0.6,
                )
        moulin(98.6, 38.6, 0.72, 30)
        moulin(89.6, 40.2, 1.16, 14)
        quichotte(72.6, 44.8, 1.12)

    def quichotte(x, y, e):
        """Silhouette : lance baissée, Rossinante efflanquée ; Sancho arrive derrière."""
        n = "#4E1E3E"
        with repere(x, y, e, -20):
            remplir(
                trace(
                    (-3.0, -3.4),
                    (-0.4, -3.0, 2.0, -3.6),
                    (3.4, -5.6),
                    (4.6, -6.4),
                    (6.2, -5.0),
                    (5.8, -4.4),
                    (4.4, -4.8),
                    (3.2, -2.2),
                    (-2.6, -2.0),
                    (-3.6, -2.6),
                ),
                n,
            )
            for a, b, c, d, f, g in (
                (-2.6, -2.4, -3.8, -1.2, -4.8, 0.2),
                (-2.0, -2.2, -2.2, -1.0, -3.4, 0.0),
                (2.6, -2.4, 4.4, -1.8, 4.8, -0.2),
                (2.2, -2.2, 3.4, -1.0, 5.6, -1.0),
            ):
                trait(trace((a, b), (c, d), (f, g), ferme=False), n, 0.5)
            courbe(-3.4, -3.0, -5.4, -3.6, -5.8, -1.8, n, 0.6)
            remplir(trace((-0.6, -3.2), (-0.8, -7.0), (0.9, -7.2), (1.0, -3.2)), n)
            ovale(0.3, -8.2, 0.8, 1.0, n)
            remplir(trace((-1.3, -8.6), (0.3, -10.2, 1.9, -8.6)), n)
            remplir(trace((0.7, -7.6), (1.6, -6.4), (0.4, -7.0)), n)
            ligne(-3.0, -5.0, 10.6, -7.4, n, 0.42)
            ovale(-0.9, -5.4, 1.3, 1.6, n)

    # 1.4 -- La Sagrada Família ------------------------------------------------

    def clocher(x, y1, y2, w, pinacle=True):
        """Flèche parabolique ajourée, couronnée de mosaïque."""

        def demi(t):
            return w * (1 - 0.92 * t**2.3)

        n = 14
        pts = [(x - demi(k / n), y1 + (y2 - y1) * k / n) for k in range(n + 1)] + [
            (x + demi(k / n), y1 + (y2 - y1) * k / n) for k in range(n, -1, -1)
        ]
        fut = trace(*pts)
        remplir(
            fut, degrade(x - w, 0, x + w, 0, "#8E5E7E", "#D2A28E", "#FFECC2", "#E2B692")
        )
        with decoupe(fut):
            for j in range(5):
                u = -0.72 + 0.36 * j
                trait(
                    trace(
                        *[
                            (x + u * demi(k / n), y1 + (y2 - y1) * k / n)
                            for k in range(n + 1)
                        ],
                        ferme=False
                    ),
                    rgba("#FFF6DE", 110),
                    0.2,
                )
            rangs = int(abs(y2 - y1) / 1.35)
            for r in range(1, rangs - 1):
                t = r / rangs
                y = y1 + (y2 - y1) * t
                for j in range(4):
                    u = -0.54 + 0.36 * j
                    px, q = x + u * demi(t), 0.13 * demi(t)
                    remplir(
                        trace(
                            (px - q, y),
                            (px - q, y - 0.8),
                            (px + q, y - 0.66),
                            (px + q, y + 0.14),
                        ),
                        "#6E3E5E" if j < 2 else "#8E5A5E",
                    )
        if pinacle:
            remplir(
                trace(
                    (x - 0.36 * w, y2 + 1.0),
                    (x - 0.2 * w, y2 - 1.6),
                    (x + 0.2 * w, y2 - 1.6),
                    (x + 0.36 * w, y2 + 1.0),
                ),
                "#E2463E",
            )
            ovale(x, y2 - 2.3, 0.4 * w, 0.4 * w, "#FFD23E")
            for a in range(6):
                t = math.radians(60 * a)
                ovale(
                    x + 0.52 * w * math.cos(t),
                    y2 - 2.3 + 0.52 * w * math.sin(t),
                    0.17 * w,
                    0.17 * w,
                    "#FFFFFF",
                )

    def grue(x, y, h, portee):
        """Le chantier continue."""
        c = "#5E3E6E"
        for s in (-0.5, 0.5):
            ligne(x + s, y, x + s, y - h, c, 0.24)
        for k in range(int(h / 1.2)):
            s = 0.5 if k % 2 else -0.5
            ligne(x - s, y - 1.2 * k, x + s, y - 1.2 * (k + 1), c, 0.18)
        s = 1 if portee > 0 else -1
        ligne(x - 3.0 * s, y - h, x + portee, y - h, c, 0.5)
        ligne(x - 3.0 * s, y - h + 0.3, x, y - h - 2.6, c, 0.2)
        ligne(x + 0.8 * portee, y - h, x, y - h - 2.6, c, 0.2)
        remplir(rect(x - 3.4 * s - 0.7, y - h, 1.6, 1.5), c)
        ligne(x + 0.7 * portee, y - h, x + 0.7 * portee, y - h + 5.0, c, 0.18)
        remplir(rect(x + 0.7 * portee - 0.7, y - h + 5.0, 1.4, 0.9), "#FFD23E")

    def sagrada():
        x, sol = 47.0, 63.0
        grue(32.6, 56, 34, 9.0)
        grue(62.6, 56, 27, -7.0)
        # Nef : pignons coiffés de fruits de mosaïque
        for s in (-1, 1):
            remplir(
                rect(min(x + 11 * s, x + 19.4 * s), 50.0, 8.4, 13.4),
                degrade(x - 20, 0, x + 20, 0, "#9E6E86", "#FFE6BE"),
            )
            for k in range(3):
                px = x + (12.4 + 2.8 * k) * s
                remplir(
                    trace((px - 1.4, 51.0), (px, 45.4), (px + 1.4, 51.0)),
                    degrade(px - 1.4, 0, px + 1.4, 0, "#B28292", "#FFECC8"),
                )
                ovale(px, 45.0, 0.75, 0.85, ("#E2463E", "#FFB23E", "#7EB24E")[k])
                remplir(
                    trace(
                        (px - 0.8, 61.0),
                        (px - 0.8, 53.8),
                        (px, 52.0, px + 0.8, 53.8),
                        (px + 0.8, 61.0),
                    ),
                    degrade(0, 52, 0, 61, "#3E7EB2", "#8E4E8E", "#E2745E"),
                )
                ligne(px, 52.6, px, 61, "#FFECC8", 0.24)
        # Tours du fond : Jésus, Marie, évangélistes
        clocher(x, 52, 12.4, 6.0, pinacle=False)
        for s in (-1, 1):
            clocher(x + 7.4 * s, 52, 19.4, 2.5, pinacle=False)
            remplir(
                trace(
                    (x + 7.4 * s, 20.4),
                    (x + 7.4 * s - 1.7, 17.6),
                    (x + 7.4 * s - 0.4, 18.4),
                    (x + 7.4 * s, 16.4),
                    (x + 7.4 * s + 0.4, 18.4),
                    (x + 7.4 * s + 1.7, 17.6),
                ),
                "#FFFFFF",
            )
        clocher(x + 12.2, 54, 23.4, 2.6, pinacle=False)
        halo(x + 12.2, 21.4, 4.2, 4.2, "#FFFBD2", 230)
        remplir(etoile(x + 12.2, 21.4, 2.3, 0.4, 12), "#FFF6A2")
        halo(x, 8.4, 6.4, 6.4, "#FFFFFF", 220)
        remplir(
            trace(
                (x - 0.95, 13.4),
                (x - 0.7, 9.8),
                (x - 3.0, 10.0),
                (x - 3.0, 7.6),
                (x - 0.7, 7.8),
                (x - 0.9, 5.2),
                (x + 0.9, 5.2),
                (x + 0.7, 7.8),
                (x + 3.0, 7.6),
                (x + 3.0, 10.0),
                (x + 0.7, 9.8),
                (x + 0.95, 13.4),
            ),
            degrade(x - 3, 0, x + 3, 0, "#E2D2E6", "#FFFFFF"),
        )
        # Quatre clochers de la façade
        for dx, y2, w in (
            (-9.4, 29.4, 2.5),
            (9.4, 29.4, 2.5),
            (-3.9, 24.8, 2.7),
            (3.9, 24.8, 2.7),
        ):
            clocher(x + dx, 58, y2, w)
        # Cyprès aux colombes
        remplir(
            trace(
                (x - 1.9, 43.4),
                (x - 1.8, 38.0, x, 34.0),
                (x + 1.8, 38.0, x + 1.9, 43.4),
            ),
            degrade(x - 2, 0, x + 2, 0, "#1E5E4E", "#5EA25E"),
        )
        for dx, dy in (
            (-0.8, 41.6),
            (0.7, 40.2),
            (-0.3, 38.4),
            (0.9, 42.6),
            (0.1, 36.6),
        ):
            ovale(x + dx, dy, 0.32, 0.24, "#FFFFFF")
        # Façade de la Nativité : trois porches
        for dx, haut, w in ((-7.8, 45.4, 4.5), (7.8, 45.4, 4.5), (0, 41.6, 5.6)):
            px = x + dx
            pignon = trace(
                (px - w, sol),
                (px - 0.94 * w, 54.0),
                (px - 0.5 * w, 49.6, px, haut),
                (px + 0.5 * w, 49.6, px + 0.94 * w, 54.0),
                (px + w, sol),
            )
            remplir(
                pignon, degrade(px - w, 0, px + w, 0, "#A2708A", "#E8BC9A", "#FFEECA")
            )
            with decoupe(pignon):
                alea = random.Random(int(haut * 10 + dx))
                for _ in range(nombre(60)):  # sculptures et stalactites
                    qx, qy = px + alea.uniform(-w, w), alea.uniform(haut, sol)
                    ovale(
                        qx,
                        qy,
                        0.26,
                        0.5,
                        rgba(alea.choice(("#7E4E6E", "#FFFBEA")), 120),
                    )
            porte = trace(
                (px - 0.5 * w, sol),
                (px - 0.5 * w, 56.4),
                (px - 0.34 * w, 51.4, px, 49.6),
                (px + 0.34 * w, 51.4, px + 0.5 * w, 56.4),
                (px + 0.5 * w, sol),
            )
            remplir(porte, degrade(0, 50, 0, sol, "#5E2E5E", "#2E1A3E"))
            remplir(
                trace((px - 0.3 * w, 55.6), (px, 51.4, px + 0.3 * w, 55.6)),
                degrade(0, 52, 0, 56, "#5EC2E2", "#FFC25E"),
            )
            ligne(px, 55.8, px, sol, "#C28E8E", 0.4)
            for s in (-1, 1):
                ligne(px + 0.62 * w * s, sol, px + 0.62 * w * s, 55.0, "#FFF2D6", 0.5)

    def tour_humaine(x, y, e):
        """Castell : cinq étages, et l'enxaneta qui lève la main au sommet."""
        alea = random.Random(2010)
        with repere(x, y, e):
            ovale(0, 1.6, 9.6, 1.4, rgba("#7E2E3E", 120))
            for r, (n, l) in enumerate(((3, 3.0), (3, 2.7), (2, 1.5), (2, 1.3))):
                for k in range(n):
                    px = -l + 2 * l * k / (n - 1)
                    corps_casteller(px, -5.4 - 5.5 * r, 1.12 - 0.06 * r, alea, True)
            corps_casteller(0, -26.6, 0.78, alea, True)
            ligne(0.7, -29.4, 1.9, -32.8, "#E2A27E", 0.7)
            for a in (-116, -90, -64, -38):
                t = math.radians(a)
                ligne(
                    2.0,
                    -32.8,
                    2.0 + 1.4 * math.cos(t),
                    -32.8 + 1.4 * math.sin(t),
                    "#E2A27E",
                    0.4,
                )
            for n, l, py in (
                (5, 5.6, -1.6),
                (6, 7.6, 0.6),
            ):  # la pinya, qui soutient la base
                for k in range(n):
                    px = -l + 2 * l * k / (n - 1)
                    corps_casteller(px, py + 0.012 * px * px, 1.12, alea, True)

    def corps_casteller(x, y, e, alea, jambes):
        peau, cheveux = alea.choice(("#E8AE86", "#D2946E", "#F2C29E")), alea.choice(
            ("#3E2626", "#6E422E", "#2A1A24")
        )
        with repere(x, y, e):
            if jambes:
                for s in (-1, 1):
                    ligne(0.62 * s, 1.0, 0.5 * s, -1.6, "#FFFFFF", 0.95)
            remplir(
                trace(
                    (-1.1, -1.4),
                    (-1.2, -3.6, -0.7, -3.9),
                    (0.7, -3.9),
                    (1.2, -3.6, 1.1, -1.4),
                ),
                "#D2264E",
            )
            remplir(rect(-1.1, -1.9, 2.2, 0.8), "#241826")
            for s in (-1, 1):
                courbe(1.0 * s, -3.5, 2.0 * s, -3.8, 1.5 * s, -4.8, "#D2264E", 0.6)
            ovale(0, -4.8, 0.95, 1.05, peau)
            remplir(
                trace(
                    (-1.0, -4.8),
                    (-1.0, -6.1, 0, -6.1),
                    (1.0, -6.1, 1.0, -4.8),
                    (0, -5.5, -1.0, -4.8),
                ),
                cheveux,
            )

    def place():
        """Sol d'albero, le sable doré des fêtes andalouses."""
        alea = random.Random(8)
        sol = trace(
            (-1, 63.4), (24, 61.6, 50, 62.4), (76, 63.0, 101, 61.8), (101, 95), (-1, 95)
        )
        remplir(sol, degrade(0, 62, 0, 93, "#FFDC8E", "#F6BE5E", "#DA8E4E"))
        with decoupe(sol):
            halo(48, 82, 50, 11, "#FFF2B2", 150)
            for _ in range(nombre(170)):
                r = alea.uniform(0.12, 0.42)
                ovale(
                    alea.uniform(0, 100),
                    alea.uniform(64, 93),
                    r,
                    0.5 * r,
                    rgba(alea.choice(("#FFF6CE", "#B2623E", "#E29E4E")), 170),
                )
            for _ in range(20):  # pétales d'œillets
                x, y = alea.uniform(2, 98), alea.uniform(68, 92)
                with repere(x, y, 0.8, alea.uniform(0, 360)):
                    remplir(
                        trace((-1.0, 0), (-0.4, -0.8, 1.0, -0.4), (0.8, 0.6, -1.0, 0)),
                        alea.choice(("#E22E4E", "#FF5E6E")),
                    )

    # 1.5 -- La danseuse -------------------------------------------------------

    def membre(points, largeurs, couleur):
        """Bras ou jambe, articulation arrondie."""
        p = ruban(lisser(points, 8), largeurs)
        p.addEllipse(QPointF(*points[0]), largeurs[0], largeurs[0])
        p.setFillRule(Qt.FillRule.WindingFill)
        remplir(p, couleur)

    def volant(points, h, n, c1, c2):
        """Volant froncé : festons serrés, liseré blanc."""
        axe = lisser(points, 12)
        pas = (len(axe) - 1) / n
        for k in range(n):
            (xa, ya), (xb, yb) = (
                axe[int(k * pas)],
                axe[min(len(axe) - 1, int((k + 1) * pas))],
            )
            mx, my = (xa + xb) / 2, (ya + yb) / 2
            lg = math.hypot(xb - xa, yb - ya) or 1
            nx, ny = -(yb - ya) / lg, (xb - xa) / lg
            forme = trace(
                (xa, ya),
                (
                    xa + 1.0 * h * nx - 0.3 * (xb - xa),
                    ya + 1.0 * h * ny - 0.3 * (yb - ya),
                ),
                (
                    mx + 1.36 * h * nx,
                    my + 1.36 * h * ny,
                    xb + 1.0 * h * nx + 0.3 * (xb - xa),
                    yb + 1.0 * h * ny + 0.3 * (yb - ya),
                ),
                (xb, yb),
            )
            remplir(forme, c1 if k % 2 else c2)
            trait(
                trace(
                    (
                        xa + 1.0 * h * nx - 0.3 * (xb - xa),
                        ya + 1.0 * h * ny - 0.3 * (yb - ya),
                    ),
                    (
                        mx + 1.36 * h * nx,
                        my + 1.36 * h * ny,
                        xb + 1.0 * h * nx + 0.3 * (xb - xa),
                        yb + 1.0 * h * ny + 0.3 * (yb - ya),
                    ),
                    ferme=False,
                ),
                "#FFFFFF",
                0.42,
            )
            ovale(mx + 0.62 * h * nx, my + 0.62 * h * ny, 0.42, 0.42, "#FFFFFF")

    def pois(zone, forme, pas, r):
        x1, y1, x2, y2 = zone
        with decoupe(forme):
            for j in range(int((y2 - y1) / pas) + 1):
                for i in range(int((x2 - x1) / pas) + 2):
                    ovale(x1 + pas * (i + 0.5 * (j % 2)), y1 + pas * j, r, r, "#FFFFFF")

    def danseuse():
        """Robe à pois et longue traîne ; origine au pied d'appui."""
        peau, ombre, clair = "#E8A67E", "#B86E56", "#FFCEA6"
        rouge, sombre, vif = "#E2203A", "#9E1030", "#FF5A5E"
        ovale(-3, 1.0, 19, 1.8, rgba("#7E2E3E", 120))
        # Traîne étalée sur le sable
        volant(
            [(-4, -6.0), (-10, -3.4), (-16, -3.0), (-20.4, -5.0)],
            4.4,
            9,
            sombre,
            "#C21A36",
        )
        volant(
            [(-3, -9.0), (-8.4, -6.6), (-14, -6.2), (-18.4, -8.4)],
            3.6,
            8,
            rouge,
            "#C21A36",
        )
        # Chaussure
        remplir(
            trace((3.4, 0.9), (3.2, -1.8, 5.6, -1.9), (9.4, -1.0, 10.2, 0.9)), "#7E0E2A"
        )
        ligne(4.0, -0.2, 4.0, 1.2, "#7E0E2A", 0.8)
        # Jupe moulante, évasée au genou
        jupe = trace(
            (-3.4, -31.6),
            (-7.0, -27.0, -6.6, -21.4),
            (-6.0, -14.0, -9.4, -5.6),
            (0, -2.6, 10.6, -5.2),
            (7.4, -13.0, 6.0, -20.0),
            (5.8, -26.8, 3.4, -31.6),
        )
        remplir(jupe, degrade(-8, 0, 9, 0, sombre, rouge, vif, rouge))
        pois((-10, -31, 11, -3), jupe, 3.0, 0.62)
        with decoupe(jupe):
            for a, b, c in ((-4.6, -6.0, -8.0), (-0.6, -0.4, -1.4), (3.0, 4.2, 6.0)):
                courbe(a, -30, b, -18, c, -3, rgba("#7E0A26", 90), 0.6)
        volant(
            [(-9.0, -11.4), (-2.6, -8.8), (4.0, -8.8), (8.8, -11.0)],
            3.4,
            9,
            rouge,
            "#C21A36",
        )
        volant(
            [(-10.4, -7.4), (-3.0, -4.6), (5.0, -4.6), (10.8, -7.0)],
            3.8,
            10,
            "#D21C38",
            sombre,
        )
        # Bras levé derrière la tête
        membre(
            [(-4.6, -42.0), (-12.6, -49.0), (-9.0, -61.0)],
            (2.1, 1.75, 1.15),
            degrade(-14, 0, -3, 0, peau, clair, peau),
        )
        main_de_danse(-8.2, -62.2, 26)
        # Buste
        buste = trace(
            (-3.5, -31.0),
            (-3.4, -34.6, -5.4, -38.6),
            (-6.0, -42.0, -4.2, -43.4),
            (-1.6, -40.4, 1.4, -40.6),
            (3.8, -41.0, 5.0, -43.4),
            (6.6, -41.6, 5.8, -38.2),
            (3.8, -34.8, 3.5, -31.0),
            (0, -30.0, -3.5, -31.0),
        )
        remplir(
            trace((-4.4, -43.2), (0, -45.4, 5.0, -43.2), (3.6, -39.6, -3.0, -39.6)),
            degrade(-5, 0, 5, 0, ombre, peau, clair),
        )
        remplir(
            ruban([(0.4, -41.6), (0.8, -47.0)], (2.0, 1.7)),
            degrade(-1, 0, 3, 0, ombre, peau),
        )
        remplir(buste, degrade(-6, 0, 6, 0, sombre, rouge, vif))
        pois((-7, -43, 7, -30), buste, 2.5, 0.5)
        remplir(
            trace(
                (-3.6, -31.8),
                (0, -30.8, 3.6, -31.8),
                (3.5, -29.8),
                (0, -28.8, -3.5, -29.8),
            ),
            "#1E1420",
        )
        # Manches à volants
        volant([(-6.6, -44.4), (-7.0, -41.8), (-4.6, -39.8)], 2.2, 4, rouge, sombre)
        # Bras à l'éventail
        membre(
            [(4.8, -42.0), (10.8, -36.4), (15.4, -42.0)],
            (2.0, 1.7, 1.15),
            degrade(3, 0, 16, 0, "#FBC59C", clair, "#F6BC94"),
        )
        volant([(4.0, -39.6), (7.2, -40.6), (6.8, -44.4)], 2.2, 4, vif, rouge)
        eventail(15.8, -43.0)
        ovale(15.7, -42.8, 1.5, 1.3, clair)
        for k in range(3):
            ligne(15.0 + 0.6 * k, -43.4, 15.4 + 0.6 * k, -41.9, ombre, 0.2)
        visage_de_danseuse()

    def main_de_danse(x, y, angle):
        """Poignet cassé, doigts en éventail."""
        peau, ombre = "#E8A67E", "#B86E56"
        with repere(x, y, 1, angle):
            ovale(0, 0, 1.25, 1.45, peau)
            for a, l in ((-128, 3.2), (-104, 3.9), (-82, 3.9), (-58, 3.3)):
                t = math.radians(a)
                courbe(
                    0.4 * math.cos(t),
                    -0.6,
                    l * 0.6 * math.cos(t) - 0.3,
                    l * 0.8 * math.sin(t),
                    l * math.cos(t) + 0.8,
                    l * math.sin(t),
                    peau,
                    0.72,
                )
            courbe(-0.8, 0.2, -2.0, -0.4, -2.2, -1.6, ombre, 0.62)

    def eventail(x, y):
        """Dentelle noire et or."""
        with repere(x, y, 1, 28):
            r, a0, a1, n = 11.4, -158, -22, 12
            for k in range(n):
                t1, t2 = math.radians(a0 + (a1 - a0) * k / n), math.radians(
                    a0 + (a1 - a0) * (k + 1) / n
                )
                tm = (t1 + t2) / 2
                remplir(
                    trace(
                        (0, 0),
                        (r * math.cos(t1), r * math.sin(t1)),
                        (
                            1.13 * r * math.cos(tm),
                            1.13 * r * math.sin(tm),
                            r * math.cos(t2),
                            r * math.sin(t2),
                        ),
                    ),
                    "#FFC93E" if k % 2 else "#F2A62E",
                )
                remplir(
                    trace(
                        (0.72 * r * math.cos(t1), 0.72 * r * math.sin(t1)),
                        (r * math.cos(t1), r * math.sin(t1)),
                        (
                            1.13 * r * math.cos(tm),
                            1.13 * r * math.sin(tm),
                            r * math.cos(t2),
                            r * math.sin(t2),
                        ),
                        (0.72 * r * math.cos(t2), 0.72 * r * math.sin(t2)),
                    ),
                    "#241826" if k % 2 else "#3E2A3E",
                )
                ovale(
                    0.88 * r * math.cos(tm),
                    0.88 * r * math.sin(tm),
                    0.55,
                    0.55,
                    "#FF5A6E",
                )
                ligne(
                    0,
                    0,
                    0.98 * r * math.cos(t1),
                    0.98 * r * math.sin(t1),
                    "#7E4A1E",
                    0.28,
                )
            ligne(
                0,
                0,
                0.98 * r * math.cos(math.radians(a1)),
                0.98 * r * math.sin(math.radians(a1)),
                "#7E4A1E",
                0.5,
            )

    def visage_de_danseuse():
        peau, ombre, clair = "#E8A67E", "#B86E56", "#FFCEA6"
        with repere(1.0, -51.0, 1, 7):
            # Chignon, peigne et œillet
            remplir(
                trace(
                    (-3.8, -5.6), (-5.6, -11.6, -1.0, -11.8), (3.0, -11.6, 2.4, -5.8)
                ),
                degrade(-5, 0, 3, 0, "#E2922E", "#FFDA7E"),
            )
            for k in range(5):
                ligne(
                    -1.4 + 0.4 * (k - 2),
                    -6.4,
                    -1.3 + 1.1 * (k - 2),
                    -10.6,
                    "#A8621E",
                    0.34,
                )
            ovale(-5.0, -0.4, 3.2, 3.2, radial(-5.6, -1.4, 4.4, "#5E3E56", "#1E1420"))
            ovale(-0.4, -1.2, 5.4, 6.0, "#1E1420")
            ovale(0.5, 0, 4.8, 5.6, radial(2.0, -1.4, 8.4, clair, peau, ombre))
            remplir(
                trace(
                    (-4.6, 1.4),
                    (-5.8, -7.2, 0.6, -7.2),
                    (6.0, -7.0, 5.2, -0.8),
                    (4.6, -4.2, 1.6, -4.8),
                    (-2.8, -4.4, -4.6, 1.4),
                ),
                "#1E1420",
            )
            courbe(-3.0, -5.0, -0.4, -6.6, 2.8, -6.0, "#6E4E66", 0.4)
            courbe(4.6, -2.0, 5.6, 0.4, 4.4, 1.6, "#1E1420", 0.7)
            ovale(-4.2, 0.8, 0.85, 1.3, peau)
            trait(
                trace((-4.4, 2.0), (-6.0, 3.4, -4.4, 4.8), (-2.8, 3.4, -4.4, 2.0)),
                "#FFD23E",
                0.5,
            )
            for px, l in ((-0.9, 1.35), (3.1, 1.15)):
                courbe(px - l, -0.9, px, 0.4, px + l, -1.0, "#1E1420", 0.55)
                for k in range(3):
                    ligne(
                        px - 0.6 + 0.7 * k,
                        -0.4 + 0.05 * k,
                        px - 0.8 + 0.9 * k,
                        0.5,
                        "#1E1420",
                        0.26,
                    )
                courbe(px - l, -2.9, px, -3.9, px + l, -3.0, "#1E1420", 0.5)
                ovale(px, -1.5, 0.9 * l, 0.44, rgba("#B24E7E", 110))
            courbe(1.6, -0.4, 2.4, 1.4, 1.4, 1.5, ombre, 0.42)
            remplir(
                trace(
                    (-0.4, 2.7),
                    (0.8, 2.3, 1.4, 2.6),
                    (2.0, 2.3, 3.2, 2.6),
                    (1.6, 4.5, -0.4, 2.7),
                ),
                "#C2162E",
            )
            courbe(0.0, 2.95, 1.6, 3.3, 3.0, 2.85, "#FFFFFF", 0.34)
            ovale(-1.8, 1.8, 1.2, 0.8, rgba("#FF5E5E", 110))
            for k in range(9):  # œillet
                t = math.radians(40 * k)
                ovale(
                    -4.0 + 1.5 * math.cos(t),
                    -4.8 + 1.5 * math.sin(t),
                    1.15,
                    1.05,
                    "#FF3E56" if k % 2 else "#D21A3A",
                )
            ovale(-4.0, -4.8, 1.2, 1.1, "#FF7E86")

    # 1.6 -- Le taureau guitariste ---------------------------------------------

    def cajon():
        """La caisse de percussion du flamenco, qui sert aussi de siège."""
        remplir(
            rect(-9.6, -13.4, 19.2, 13.4),
            degrade(-9.6, 0, 9.6, 0, "#1E7E8E", "#3EBEC2", "#1E7E8E"),
        )
        remplir(
            rect(-8.2, -12.0, 16.4, 11.0), degrade(0, -12, 0, -1, "#FFE2A2", "#F2B262")
        )
        for k in range(5):
            courbe(
                -8.0,
                -10.4 + 2.1 * k,
                0,
                -11.6 + 2.3 * k,
                8.0,
                -10.0 + 2.1 * k,
                rgba("#B2744E", 130),
                0.3,
            )
        for x in (-7.2, 7.2):
            for y in (-1.8, -6.4):
                ovale(x, y, 0.36, 0.36, "#8E5A3E")

    def guitare():
        """Origine à la rosace ; manche vers la droite."""
        caisse = trace(
            *lisser(
                [
                    (-13.0, 0),
                    (-11.4, -6.2),
                    (-5.4, -7.4),
                    (-0.6, -4.8),
                    (4.0, -5.8),
                    (8.0, -4.0),
                    (8.8, 0),
                    (8.0, 4.0),
                    (4.0, 5.8),
                    (-0.6, 4.8),
                    (-5.4, 7.4),
                    (-11.4, 6.2),
                    (-13.0, 0),
                ],
                8,
            )
        )
        trait(caisse, "#5E2A1E", 1.7)
        remplir(caisse, degrade(-13, -6, 9, 6, "#FFC26E", "#F29A42", "#D2742E"))
        ovale(1.2, 0, 2.9, 2.9, "#FFF2D2")
        for k in range(16):
            t = math.radians(22.5 * k)
            ovale(
                1.2 + 2.5 * math.cos(t),
                2.5 * math.sin(t),
                0.3,
                0.3,
                ("#E2203A", "#1E8E6E")[k % 2],
            )
        ovale(1.2, 0, 2.0, 2.0, "#3E1A1E")
        remplir(rect(-8.2, -3.0, 1.5, 6.0), "#5E2A1E")
        remplir(
            rect(3.0, -1.35, 20.0, 2.7), degrade(0, -1.4, 0, 1.4, "#6E3E2E", "#3E1E1E")
        )
        for k in range(9):
            ligne(9.6 + 1.5 * k, -1.35, 9.6 + 1.5 * k, 1.35, "#E2C29E", 0.24)
        remplir(trace((22.6, -1.5), (28.0, -2.1), (28.4, 2.1), (22.6, 1.5)), "#8E4A2E")
        for k in range(3):
            for s in (-1, 1):
                ovale(23.8 + 1.6 * k, 2.5 * s, 0.55, 0.55, "#FFF6E2")
        for k in range(5):
            ligne(
                -7.4, -0.9 + 0.45 * k, 24.0, -0.9 + 0.45 * k, rgba("#FFFBEA", 220), 0.14
            )

    def taureau():
        """Assis, les yeux clos, tout à sa musique ; origine au sol sous la chaise."""
        noir, moyen, clair = "#1C1626", "#342A44", "#5A4A6E"
        ovale(0, 1.0, 18, 2.2, rgba("#7E2E3E", 130))
        cajon()
        # Queue
        trait(trace((11.0, -12.0), (18.6, -10.0, 17.4, -19.0), ferme=False), noir, 1.3)
        for a in (-140, -112, -84, -56):
            plume(17.4, -18.4, a, 4.6, 0.95, moyen)
        # Pattes arrière, sabots au sol
        for s in (-1, 1):
            membre(
                [(5.0 * s, -11.6), (12.0 * s, -11.4), (10.4 * s, -2.0)],
                (5.0, 4.4, 2.4),
                (
                    degrade(4 * s, -16, 14 * s, -4, moyen, noir)
                    if s < 0
                    else degrade(4, -16, 15, -4, clair, moyen, noir)
                ),
            )
            remplir(
                trace(
                    (7.4 * s, 1.0), (7.8 * s, -2.8), (13.0 * s, -2.8), (14.0 * s, 1.0)
                ),
                degrade(0, -3, 0, 1, "#8E7A72", "#4E3E42"),
            )
            ligne(10.7 * s, -2.0, 10.7 * s, 1.0, "#2A1E26", 0.4)
        # Corps, d'un seul contour avec l'encolure
        corps = trace(
            (0, -40.0),
            (9.0, -40.0, 13.4, -32.6),
            (16.4, -25.0, 12.6, -15.0),
            (8.0, -9.4, 0, -9.4),
            (-8.0, -9.4, -12.6, -15.0),
            (-16.4, -25.0, -13.4, -32.6),
            (-9.0, -40.0, 0, -40.0),
        )
        remplir(corps, radial(4.0, -31.0, 25.0, clair, moyen, noir))
        # Foulard à pois, assorti à la robe
        foulard = trace(
            (-9.0, -31.0),
            (0, -25.0, 9.0, -31.0),
            (5.0, -24.0, 0, -21.6),
            (-5.0, -24.0, -9.0, -31.0),
        )
        remplir(foulard, degrade(-9, 0, 9, 0, "#9E1030", "#E2203A", "#FF5A5E"))
        pois((-9, -31, 9, -21), foulard, 2.4, 0.5)
        # Bras du manche, derrière la guitare
        membre(
            [(11.4, -29.0), (17.0, -23.0), (15.0, -27.4)],
            (4.0, 3.2, 2.2),
            degrade(9, 0, 19, 0, moyen, clair),
        )
        with repere(-1.0, -17.6, 0.92, -24):
            guitare()
        remplir(
            trace(
                (11.6, -27.8),
                (13.6, -30.4),
                (17.2, -29.0),
                (16.4, -25.0),
                (12.6, -24.6),
            ),
            degrade(11, 0, 17, 0, "#8E7A72", "#5E4A4E"),
        )
        ligne(14.4, -29.8, 14.0, -25.0, "#2A1E26", 0.4)
        # Bras qui gratte les cordes
        membre(
            [(-11.0, -29.4), (-15.4, -20.6), (-4.6, -18.6)],
            (4.4, 3.6, 2.3),
            degrade(-17, 0, -3, 0, noir, moyen, clair),
        )
        remplir(
            trace(
                (-5.4, -21.0), (-1.4, -20.6), (0.6, -17.6), (-1.6, -15.4), (-5.8, -16.4)
            ),
            degrade(-6, 0, 1, 0, "#5E4A4E", "#A28E84"),
        )
        ligne(-1.6, -17.8, -5.0, -18.6, "#2A1E26", 0.4)
        tete_de_taureau(noir, moyen, clair)

    def tete_de_taureau(noir, moyen, clair):
        with repere(0, -39.0, 1.0, -9):
            for s in (-1, 1):
                corne = ruban(
                    lisser(
                        [
                            (4.4 * s, -6.0),
                            (10.4 * s, -7.0),
                            (14.4 * s, -11.0),
                            (13.4 * s, -16.6),
                        ],
                        10,
                    ),
                    (2.0, 1.9, 1.4, 0.2),
                )
                remplir(
                    corne,
                    degrade(0, -5, 0, -17, "#C2A27E", "#FFF6E2", "#E2D2B2", "#3E2E32"),
                )
                remplir(
                    trace(
                        (5.4 * s, -3.6),
                        (10.6 * s, -5.6, 13.0 * s, -1.6),
                        (9.8 * s, 1.0, 5.4 * s, -0.6),
                    ),
                    moyen,
                )
                remplir(
                    trace(
                        (6.6 * s, -2.9),
                        (10.0 * s, -4.0, 11.6 * s, -1.7),
                        (9.2 * s, -0.2, 6.6 * s, -1.3),
                    ),
                    "#C27E86",
                )
            tete = trace(
                (0, -9.0),
                (7.2, -9.0, 7.0, -2.4),
                (6.6, 3.0, 5.4, 6.0),
                (6.4, 12.6, 0, 12.8),
                (-6.4, 12.6, -5.4, 6.0),
                (-6.6, 3.0, -7.0, -2.4),
                (-7.2, -9.0, 0, -9.0),
            )
            remplir(tete, radial(2.0, -2.0, 15.0, clair, moyen, noir))
            # Toupet bouclé
            for px, py, r in (
                (-3.4, -7.4, 2.0),
                (3.4, -7.4, 2.0),
                (-1.4, -5.8, 2.0),
                (1.6, -5.8, 2.0),
                (0, -8.4, 2.4),
                (-0.1, -4.2, 1.5),
            ):
                ovale(px, py, r, r, noir)
                courbe(
                    px - 0.9 * r * 0.7,
                    py,
                    px,
                    py - 0.8 * r,
                    px + 0.6 * r,
                    py - 0.1,
                    clair,
                    0.34,
                )
            # Yeux clos, sourcils inspirés
            for s in (-1, 1):
                courbe(1.9 * s, 0.8, 3.7 * s, 2.7, 5.4 * s, 0.4, "#FFF2E2", 0.7)
                for k in range(3):
                    ligne(
                        (2.7 + 0.9 * k) * s,
                        1.75 - 0.05 * k,
                        (2.7 + 1.15 * k) * s,
                        2.9 - 0.2 * k,
                        "#FFF2E2",
                        0.32,
                    )
                trait(
                    trace((1.8 * s, -2.6), (3.6 * s, -4.0, 5.6 * s, -1.8), ferme=False),
                    noir,
                    1.1,
                )
            # Mufle
            ovale(0, 9.0, 5.9, 4.1, degrade(0, 5, 0, 13, "#E2B2B2", "#B27E8E"))
            for s in (-1, 1):
                ovale(2.4 * s, 7.8, 1.0, 0.8, "#4E2A3E")
            courbe(-3.0, 10.4, 0, 12.4, 3.0, 10.4, "#4E2A3E", 0.6)
            # L'œillet entre les dents
            courbe(1.4, 11.5, 5.4, 12.4, 8.4, 10.4, "#3E8E4E", 0.8)
            for k in range(7):
                t = math.radians(51 * k)
                ovale(
                    9.2 + 1.2 * math.cos(t),
                    9.8 + 1.2 * math.sin(t),
                    0.95,
                    0.9,
                    "#FF3E56" if k % 2 else "#D21A3A",
                )
            ovale(9.2, 9.8, 0.9, 0.85, "#FF8E92")

    def note(x, y, e, double):
        for c, ep in (("#5E1236", 1.5), ("#FFFFFF", 0.7)):
            with repere(x, y, e, 10):
                for k in range(1 + double):
                    ligne(1.0 + 3.0 * k, 0, 1.0 + 3.0 * k, -5.0, c, ep)
                    ovale(
                        0.1 + 3.0 * k,
                        0.1,
                        1.0 + 0.3 * (ep > 1),
                        0.75 + 0.3 * (ep > 1),
                        c,
                    )
                if double:
                    ligne(1.0, -5.0, 4.0, -5.0, c, ep + 0.4)
                else:
                    courbe(1.0, -5.0, 3.0, -4.2, 2.6, -2.4, c, ep)

    # 1.7 -- Paella, oranger, frise et drapeau ---------------------------------

    def paella(x, y):
        """Riz au safran, langoustines, moules et citron, dans sa grande poêle."""
        alea = random.Random(3)
        ovale(x, y + 2.6, 14, 2.2, rgba("#7E2E3E", 130))
        for s in (-1, 1):
            trait(
                trace(
                    (x + 11.4 * s, y - 1.0),
                    (x + 15.2 * s, y - 1.6, x + 14.8 * s, y + 0.8),
                    (x + 14.0 * s, y + 2.2, x + 11.0 * s, y + 1.4),
                    ferme=False,
                ),
                "#C21A2E",
                1.0,
            )
        remplir(
            trace(
                (x - 12.2, y),
                (x - 11.4, y + 3.4, x, y + 4.4),
                (x + 11.4, y + 3.4, x + 12.2, y),
            ),
            degrade(x - 12, 0, x + 12, 0, "#2A2430", "#6E6678", "#2A2430"),
        )
        ovale(x, y, 12.2, 3.8, "#5A5264")
        ovale(x, y - 0.1, 11.2, 3.2, degrade(0, y - 3, 0, y + 3, "#F2A62E", "#FFD23E"))
        for _ in range(nombre(150)):
            a, d = alea.uniform(0, math.tau), math.sqrt(alea.random())
            ovale(
                x + 10.6 * d * math.cos(a),
                y + 2.8 * d * math.sin(a),
                0.36,
                0.2,
                alea.choice(("#FFE98E", "#E2922E", "#FFF2B2", "#5E9E3E")),
            )
        for px, py, a in (
            (-7.0, -0.6, 10),
            (-3.0, 1.2, -30),
            (6.4, 0.8, 200),
            (1.6, -1.6, 160),
        ):
            with repere(x + px, y + py, 0.9, a):  # langoustines
                trait(
                    trace(
                        (-2.0, 0.8),
                        (-1.6, -1.6, 0.8, -1.4),
                        (2.4, -1.0, 2.2, 0.8),
                        ferme=False,
                    ),
                    "#D23E1E",
                    1.7,
                )
                trait(
                    trace(
                        (-2.0, 0.8),
                        (-1.6, -1.6, 0.8, -1.4),
                        (2.4, -1.0, 2.2, 0.8),
                        ferme=False,
                    ),
                    "#FF7E4E",
                    1.0,
                )
                for k in range(3):
                    ligne(-1.4 + 1.1 * k, -1.4, -1.2 + 1.0 * k, -0.4, "#D23E1E", 0.24)
        for px, py, a in (
            (-9.0, 0.8, 30),
            (3.6, 1.8, -20),
            (8.8, -0.6, 60),
            (-0.8, -0.4, 0),
        ):
            with repere(x + px, y + py, 0.9, a):  # moules
                remplir(
                    trace((-1.5, 0), (-0.4, -1.4, 1.5, 0), (-0.2, 1.3, -1.5, 0)),
                    "#2A2A4E",
                )
                remplir(
                    trace((-1.0, 0), (-0.2, -0.8, 1.0, 0), (0, 0.7, -1.0, 0)), "#FFB25E"
                )
        for px, py in ((-5.0, -2.0), (4.6, -1.8), (0.6, 2.2)):
            remplir(
                trace(
                    (x + px - 1.6, y + py + 0.5),
                    (x + px, y + py - 2.2, x + px + 1.6, y + py + 0.5),
                ),
                "#FFE23E",
            )
            remplir(
                trace(
                    (x + px - 1.1, y + py + 0.4),
                    (x + px, y + py - 1.5, x + px + 1.1, y + py + 0.4),
                ),
                "#FFF8B2",
            )
        for dx in (-5.0, 0.4, 5.4):
            trait(
                trace(
                    (x + dx, y - 3.6),
                    (x + dx - 1.4, y - 5.6, x + dx, y - 7.4),
                    (x + dx + 1.4, y - 9.2, x + dx, y - 11.0),
                    ferme=False,
                ),
                rgba("#FFFFFF", 170),
                0.8,
            )

    def oranger():
        """Rameau d'oranger amer, l'arbre des rues de Séville."""
        branche(
            [(101, 1.0), (93, 3.6), (85, 2.2), (78, 4.4)],
            (0.8, 0.7, 0.5, 0.2),
            "#4E2E2A",
            "#7E5240",
            "#B28A62",
            4,
        )
        for x, y, a, l in (
            (98, 2.0, 74, 8.0),
            (92.4, 3.6, 124, 8.0),
            (89, 3.0, 62, 7.4),
            (84, 2.4, 118, 7.6),
            (80, 3.6, 158, 6.6),
            (95, 2.0, -34, 7.0),
            (86, 1.8, -140, 6.4),
        ):
            feuille_d_oranger(x, y, a, l)
        for x, y, r in ((95.4, 7.4, 3.1), (87.0, 6.8, 2.8)):
            ovale(
                x,
                y,
                r,
                r,
                radial(x - 0.9, y - 1.0, 1.7 * r, "#FFDA6E", "#FF9A2E", "#E2641E"),
            )
            remplir(etoile(x, y - 0.92 * r, 0.7, 0.4, 5), "#3E7E3E")
        for x, y in ((81.6, 5.6), (91.2, 1.6), (99.0, 9.0)):
            corolle(x, y, 1.6, 5, 20, "#FFFFFF", "#FFF6DA", 0.5)
            ovale(x, y, 0.5, 0.5, "#FFD23E")

    def feuille_d_oranger(x, y, angle, l):
        with repere(x, y, 1, angle):
            remplir(
                trace((0, 0), (0.35 * l, -0.3 * l, l, 0), (0.35 * l, 0.3 * l, 0, 0)),
                degrade(0, -0.16 * l, 0, 0.16 * l, "#5EB25E", "#2E7E4A", "#1E5E42"),
            )
            ligne(0, 0, 0.9 * l, 0, "#A2DA7E", 0.32)

    def frise():
        """Trencadís : tessons irréguliers, vagues de couleur."""
        alea = random.Random(1914)
        remplir(rect(-1, 92.9, 102, 8), "#FFF6E6")
        nx, ny = 46, 4
        grille = [
            [
                (
                    -2
                    + 104 * (i + (alea.uniform(-0.26, 0.26) if 0 < j < ny else 0)) / nx,
                    93.1
                    + 7.4 * j / ny
                    + (alea.uniform(-0.4, 0.4) if 0 < j < ny else 0),
                )
                for i in range(nx + 1)
            ]
            for j in range(ny + 1)
        ]
        gammes = (
            ("#1E5EB2", "#2E8ED2", "#5EBEE2"),
            ("#FFC23E", "#FF9A2E", "#FFE27E"),
            ("#E2203A", "#FF5A4E", "#C21A4E"),
            ("#1E9E7E", "#5EC28E", "#0E7E72"),
        )
        for j in range(ny):
            for i in range(nx):
                (a, b), (c, d) = grille[j][i], grille[j][i + 1]
                (e, f), (g, h) = grille[j + 1][i + 1], grille[j + 1][i]
                onde = math.sin(math.tau * i / 11.5) * 1.3 + j
                gamme = gammes[int(onde // 1.3) % 4]
                mx, my = (a + c + e + g) / 4, (b + d + f + h) / 4
                coins = [
                    (mx + 0.86 * (px - mx), my + 0.84 * (py - my))
                    for px, py in ((a, b), (c, d), (e, f), (g, h))
                ]
                if alea.random() < 0.45:
                    remplir(trace(*coins[:3]), alea.choice(gamme))
                    remplir(
                        trace(
                            (coins[0][0] - 0.1, coins[0][1] + 0.3),
                            (coins[2][0] - 0.3, coins[2][1] + 0.1),
                            coins[3],
                        ),
                        alea.choice(gamme),
                    )
                else:
                    remplir(trace(*coins), alea.choice(gamme))
        ligne(-1, 92.9, 101, 92.9, "#C21A2E", 0.6)

    def drapeau():
        """Rojigualda et ses armoiries : écu, couronne, colonnes d'Hercule."""
        l, h = 18.9, 12.6
        with cadre_drapeau(l, h):
            painter.fillRect(QRectF(0, 0, l, h), QColor("#AA151B"))
            painter.fillRect(QRectF(0, h / 4, l, h / 2), QColor("#F1BF00"))
            with repere(6.3, 6.75, 0.029 * h):
                armoiries()

    def armoiries():
        """Repère : écu de 6 de large, centré sur l'abîme."""
        for s in (-1, 1):  # colonnes
            x = 5.0 * s
            remplir(rect(x - 0.7, -3.4, 1.4, 7.0), "#E6E6EA")
            for y in (-4.0, 3.4):
                remplir(rect(x - 1.1, y, 2.2, 0.8), "#C28E1E")
            remplir(rect(x - 1.3, 4.2, 2.6, 1.0), "#2E62B2")
            ligne(x - 1.3, 4.7, x + 1.3, 4.7, "#FFFFFF", 0.26)
            remplir(
                trace(
                    (x - 0.9, -4.0),
                    (x - 1.1, -5.2),
                    (x, -5.8),
                    (x + 1.1, -5.2),
                    (x + 0.9, -4.0),
                ),
                "#C21A2E",
            )
            ligne(x - 1.0, -4.2, x + 1.0, -4.2, "#E2B22E", 0.4)
            trait(
                trace(
                    (x - 1.5 * s, -1.4),
                    (x + 0.4 * s, -2.4, x + 1.7 * s, -1.0),
                    (x - 0.4 * s, 0.8, x + 1.5 * s, 2.2),
                    ferme=False,
                ),
                "#C21A2E",
                0.8,
            )
        ecu = trace(
            (-3.3, -3.6),
            (3.3, -3.6),
            (3.3, 2.6),
            (3.2, 4.8, 0, 5.2),
            (-3.2, 4.8, -3.3, 2.6),
        )
        remplir(ecu, "#C21A2E")
        with decoupe(ecu):
            painter.fillRect(QRectF(0, -4, 4, 4.2), QColor("#F2F2F4"))
            remplir(
                trace(
                    (-2.6, -0.7),
                    (-2.6, -2.4),
                    (-2.1, -2.4),
                    (-2.1, -3.0),
                    (-1.2, -3.0),
                    (-1.2, -2.4),
                    (-0.7, -2.4),
                    (-0.7, -0.7),
                ),
                "#E2B22E",
            )
            remplir(rect(-1.95, -1.6, 0.6, 0.9), "#2E62B2")
            trait(
                trace((1.1, -0.8), (1.5, -1.8), (2.3, -2.0), (2.6, -2.8), ferme=False),
                "#B25EA2",
                0.7,
            )
            ligne(1.7, -1.9, 1.2, -2.7, "#B25EA2", 0.44)
            for k in range(4):
                painter.fillRect(
                    QRectF(-3.3 + 0.85 * k, 0.2, 0.44, 5), QColor("#F2C22E")
                )
            for a in range(4):
                t = math.radians(45 * a)
                ligne(
                    1.65 - 1.3 * math.cos(t),
                    2.0 - 1.4 * math.sin(t),
                    1.65 + 1.3 * math.cos(t),
                    2.0 + 1.4 * math.sin(t),
                    "#E2B22E",
                    0.3,
                )
            trait(rect(0.4, 0.7, 2.5, 2.6), "#E2B22E", 0.3)
            remplir(trace((-1.4, 5.4), (0, 3.5), (1.4, 5.4)), "#F2F2F4")
            ovale(0, 4.7, 0.4, 0.4, "#C21A2E")
        ovale(0, 0.2, 1.15, 1.4, "#C21A2E")
        ovale(0, 0.2, 0.85, 1.1, "#1E4E9E")
        for px, py in ((-0.3, -0.1), (0.3, -0.1), (0, 0.6)):
            ovale(px, py, 0.17, 0.22, "#F2C22E")
        # Couronne royale
        remplir(
            trace(
                (-2.4, -4.0),
                (-3.4, -6.4, -1.4, -6.8),
                (0, -7.4, 1.4, -6.8),
                (3.4, -6.4, 2.4, -4.0),
            ),
            "#C21A2E",
        )
        for x1, x2 in ((-2.4, -2.6), (0, 0), (2.4, 2.6)):
            courbe(x1, -4.2, x2 * 1.2, -6.4, 0, -7.0, "#E2B22E", 0.44)
        remplir(rect(-2.6, -4.6, 5.2, 0.9), "#E2B22E")
        ovale(0, -7.5, 0.5, 0.5, "#E2B22E")
        ligne(0, -8.6, 0, -7.6, "#E2B22E", 0.36)
        ligne(-0.4, -8.2, 0.4, -8.2, "#E2B22E", 0.3)

    # 1.8 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        grenade()
        manche()
        sagrada()
        place()
        tour_humaine(53.0, 70.6, 0.8)
        with repere(78.4, 90.4, 0.91):
            taureau()
        with repere(22.6, 89.4, 0.94):
            danseuse()
        with repere(48.6, 86.8, 0.86):
            paella(0, 0)
        note(62.0, 54.0, 0.8, 1)
        note(94.0, 55.4, 0.84, 0)
        note(60.4, 64.0, 0.7, 0)
        oranger()
        assombrir_bords("#5E1236", 60)
        frise()
        drapeau()
    finally:
        painter.restore()
