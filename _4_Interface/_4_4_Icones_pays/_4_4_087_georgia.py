################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.087 – Géorgie                                                            #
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


def draw_georgia_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    Automne en Géorgie : au-dessus de la brume, le pilier de Katskhi porte une petite
    église à quarante mètres du sol, qu'un moine rejoint par une échelle. Derrière,
    le Caucase et les tours de Svanétie ; devant, un couple danse le kartuli près
    d'une table de khinkali et de khatchapuri. Frise : la nappe bleue géorgienne.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (80.0, 15.0)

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

    def brume(y, h, couleur, alpha):
        """Voile horizontal, plus dense en bas."""
        painter.fillRect(
            QRectF(-1, y, 102, h),
            degrade(0, y, 0, y + h, rgba(couleur, 0), rgba(couleur, alpha)),
        )

    def frondaison(boules, tons, alea, finesse=1.0):
        """Couronne d'arbre : masses bosselées, puis feuilles tournées vers le jour."""
        masses = []
        for x, y, r in boules:
            lobes = [(x, y, r * 0.8)]
            for i in range(5):
                a = i * 1.257 + alea.uniform(-0.4, 0.4)
                lobes.append(
                    (
                        x + r * 0.56 * math.cos(a),
                        y + r * 0.46 * math.sin(a),
                        r * alea.uniform(0.44, 0.62),
                    )
                )
            for lx, ly, lr in lobes:
                ovale(lx, ly, lr, lr * 0.9, tons[0])
            masses.append((x, y, r, lobes))
        for x, y, r, lobes in masses:
            ux, uy = vers_soleil(x, y)
            lots = [QPainterPath() for _ in tons]
            for _ in range(nombre(r * r * 13 / finesse)):
                lx, ly, lr = alea.choice(lobes)
                a, d = alea.uniform(0, 2 * math.pi), math.sqrt(alea.random()) * 1.12
                px, py = lx + d * lr * math.cos(a), ly + d * lr * math.sin(a) * 0.9
                dx, dy = (px - x) / r, (py - y) / r
                v = (
                    0.47
                    + 0.44 * (dx * ux * 0.8 - dy * 0.75)
                    + alea.uniform(-0.15, 0.15)
                )
                lot = lots[max(0, min(len(tons) - 1, int(v * len(tons))))]
                b, l = (
                    math.atan2(dy, dx) + alea.uniform(-0.9, 0.9),
                    alea.uniform(0.25, 0.55) * finesse,
                )
                lot.moveTo(px, py)
                lot.lineTo(px + l * math.cos(b), py + l * math.sin(b) * 0.8 + 0.12)
            for lot, ton in zip(lots, tons):
                trait(lot, ton, 0.36 * finesse)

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

    # 1.2 -- Ciel et Caucase ---------------------------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 60),
            degrade(0, 0, 0, 48, "#2E6EC8", "#7EB8EA", "#D8ECF0", "#FFE9C8"),
        )
        halo(*SOLEIL, 46, 34, "#FFF4C2", 240)
        rayons(*SOLEIL, 34, 122, "#FFFFE4", 58)
        ovale(*SOLEIL, 5.4, 5.4, "#FFFFF0")
        alea = random.Random(1991)
        for x, y, l, h in ((36, 10, 8, 2.0), (94, 29, 9, 2.0), (30, 24.6, 7, 1.5)):
            nuage(x, y, l, h, "#FFFFFF", "#FFF0DC", "#A8C6E2", alea, 28)

    def caucase():
        alea = random.Random(5047)
        montagne(
            (
                (-4, 42),
                (6, 31),
                (13, 35),
                (24, 25.4),
                (32, 34),
                (40, 30),
                (47, 36),
                (56, 33),
                (66, 37),
                (76, 30.6),
                (84, 35),
                (93, 29.4),
                (104, 38),
            ),
            50,
            "#A8B8DE",
            "#6E7EB8",
            alea,
            ("#FFFFFF", "#C2D2F2"),
            37.5,
        )
        brume(50, 13, "#FFF6E6", 150)

    def collines():
        alea = random.Random(26)
        for contour, c1, c2 in (
            (
                trace(
                    (-2, 72),
                    (-2, 46),
                    (12, 42.6, 26, 46.4),
                    (42, 50.4, 56, 49.0),
                    (78, 45.0, 102, 47.0),
                    (102, 72),
                ),
                "#B8A84E",
                "#8E7A3E",
            ),
            (
                trace(
                    (-2, 80),
                    (-2, 60),
                    (16, 56.6, 36, 60.6),
                    (60, 65, 80, 59.4),
                    (92, 57.0, 102, 57.6),
                    (102, 80),
                ),
                "#C88A3A",
                "#8E5A36",
            ),
        ):
            remplir(contour, degrade(0, 43, 0, 72, c1, c2))
        tons = (
            ("#8E3E2E", "#C85E2E", "#F2923E", "#FFCB5E"),
            ("#6E4A2A", "#B8862E", "#EAB83E", "#FFE88A"),
            ("#2E5A3E", "#4E8246", "#8EAE4E", "#D8D66E"),
        )
        lots = {0: [], 1: [], 2: []}
        for k in range(44):
            x = 32 + 69 * alea.random()
            if 48 < x < 70 and k % 2:
                continue
            lots[k % 3].append((x, 52.6 + 9.6 * alea.random(), alea.uniform(1.5, 2.6)))
        for k, boules in lots.items():
            frondaison(sorted(boules, key=lambda b: b[1]), tons[k], alea, 1.25)

    def tour_svane(x, y, l, h):
        """Tour-maison de Svanétie, couronnée de mâchicoulis."""
        corps = trace(
            (x - l, y), (x - 0.8 * l, y - h), (x + 0.8 * l, y - h), (x + l, y)
        )
        moellons(
            corps,
            (x - l, y - h, x + l, y),
            1.2,
            0.62,
            ("#E8D2B0", "#C8AE92", "#B0927E", "#D8BE9C"),
            "#8E7266",
            int(x * 7),
        )
        remplir(
            trace(
                (x + 0.2 * l, y),
                (x + 0.16 * l, y - h),
                (x + 0.8 * l, y - h),
                (x + l, y),
            ),
            rgba("#4E3452", 95),
        )
        couronne = rect(x - 1.06 * l, y - h - 0.3 * l - 1.4, 2.12 * l, 1.5 + 0.3 * l)
        remplir(couronne, degrade(x - l, 0, x + l, 0, "#F2DEBC", "#C2A48C", "#8E7272"))
        for k in range(4):
            px = x - 0.78 * l + 0.52 * l * k
            remplir(
                trace(
                    (px - 0.16 * l, y - h + 0.1),
                    (px - 0.16 * l, y - h - 0.7),
                    (px, y - h - 1.2, px + 0.16 * l, y - h - 0.7),
                    (px + 0.16 * l, y - h + 0.1),
                ),
                "#4E3A4A",
            )
        remplir(
            trace(
                (x - 1.2 * l, y - h - 0.3 * l - 1.3),
                (x, y - h - 0.9 * l - 1.9),
                (x + 1.2 * l, y - h - 0.3 * l - 1.3),
            ),
            degrade(x - l, 0, x + l, 0, "#A88E82", "#5E4A56"),
        )
        for t in (0.3, 0.55, 0.8):
            remplir(rect(x - 0.12 * l, y - t * h, 0.24 * l, 0.9), "#3E2A3A")

    def svanetie():
        alea = random.Random(4)
        remplir(
            trace(
                (-2, 76), (-2, 57), (10, 53.6, 24, 57.4), (34, 60.6, 40, 66), (40, 76)
            ),
            degrade(0, 54, 0, 74, "#C2BE5E", "#A88A42"),
        )
        for x, y, l, h in (
            (21.4, 58.6, 1.9, 12.4),
            (30.6, 61.6, 1.9, 11.0),
            (4.6, 57.6, 2.2, 14.0),
            (13.0, 60.0, 2.5, 17.4),
        ):
            tour_svane(x, y, l, h)
        for x, y, l, h, c in (
            (8.6, 61.0, 3.2, 3.2, "#B85A3E"),
            (18.0, 62.2, 3.0, 2.8, "#A84E3A"),
            (26.4, 63.0, 2.9, 2.6, "#C2664A"),
            (0.6, 60.6, 3.0, 3.0, "#A84E3A"),
        ):
            remplir(
                rect(x - l, y - h, 2 * l, h + 0.4),
                degrade(x - l, 0, x + l, 0, "#EAD6B6", "#A8907E"),
            )
            remplir(
                trace(
                    (x - l - 0.6, y - h + 0.1),
                    (x - 0.4 * l, y - h - 2.0),
                    (x + 0.4 * l, y - h - 2.0),
                    (x + l + 0.6, y - h + 0.1),
                ),
                degrade(
                    x - l, 0, x + l, 0, mix(c, "#FFFFFF", 0.2), mix(c, "#3E1E2E", 0.25)
                ),
            )
            for d in (-0.5, 0.4):
                remplir(rect(x + d * l - 0.4, y - 0.66 * h, 0.8, 1.1), "#4E3A4A")
        frondaison(
            [
                (35, 64.6, 2.6),
                (15.6, 65.0, 1.9),
                (22.6, 65.4, 2.1),
                (5.0, 64.6, 2.0),
                (30.4, 66.0, 2.2),
            ],
            ("#8E3E2E", "#C85E2E", "#F2923E", "#FFCB5E"),
            alea,
            1.1,
        )

    # 1.3 -- Pilier de Katskhi -------------------------------------------------

    def pilier():
        alea = random.Random(40)
        gauche = [
            (54.6, 84),
            (54.0, 76),
            (53.2, 68),
            (54.4, 60.4),
            (52.0, 53),
            (50.6, 45.6),
            (51.8, 39.4),
            (51.2, 34.6),
            (53.0, 31.0),
        ]
        droite = [
            (68.4, 30.6),
            (70.6, 34.4),
            (69.6, 40),
            (71.2, 47),
            (69.2, 54),
            (68.6, 61),
            (69.8, 68),
            (68.8, 76),
            (69.6, 84),
        ]
        bord = []
        for pts in (gauche, droite):
            for a, b in zip(pts, pts[1:]):
                bord += zigzag(*a, *b, 5, 0.42, alea)[:-1]
            bord.append(pts[-1])
        roche = trace(bord[0], *bord[1:])
        remplir(
            roche, degrade(50, 0, 71, 0, "#7E7488", "#A89A9A", "#DCCDB6", "#FFF0D0")
        )
        with decoupe(roche):
            for _ in range(nombre(190)):  # strates et fissures
                x, y = alea.uniform(50, 71), alea.uniform(32, 82)
                c = alea.choice(("#5E5268", "#FFF8E2", "#8E7E86", "#C89A6E"))
                if alea.random() < 0.55:
                    ligne(
                        x,
                        y,
                        x + alea.uniform(-0.3, 0.3),
                        y + alea.uniform(1.2, 4.4),
                        rgba(c, 135),
                        alea.uniform(0.2, 0.5),
                    )
                else:
                    courbe(x - 1.6, y, x, y + 0.5, x + 1.8, y - 0.1, rgba(c, 120), 0.3)
            for x1, y1, x2, y2 in (
                (57.4, 31, 58.6, 58),
                (64.8, 31, 63.4, 52),
                (60.6, 54, 61.8, 82),
                (66.4, 58, 66.0, 80),
            ):
                trait(
                    trace(*zigzag(x1, y1, x2, y2, 12, 0.8, alea), ferme=False),
                    rgba("#4E4258", 190),
                    0.42,
                )
            for y in (39.6, 47.4, 54.6, 61.4, 69):
                courbe(50, y, 60, y + 1.6, 72, y - 0.5, rgba("#5E5268", 110), 0.6)
            for x, y, rx, ry in (
                (53.4, 48, 1.7, 1.1),
                (68.0, 55.4, 1.6, 1.0),
                (56.0, 63.4, 1.6, 0.9),
                (67.4, 41.6, 1.2, 0.8),
            ):
                feuillu(x, y, rx, ry, "#5E7A3E", "#9EAE4E", "#F2C85E", alea, 0.7)

    def sommet():
        """Église Saint-Maxime, cellule et arbres sur la plate-forme."""
        alea = random.Random(9)
        remplir(
            trace(
                (50.4, 32.4),
                (51.4, 30.2),
                (60, 29.0, 69.4, 29.8),
                (71.0, 32.0),
                (60, 33.4, 50.4, 32.4),
            ),
            degrade(0, 29, 0, 33, "#B8C85E", "#6E8A3E"),
        )
        for x, h in ((52.6, 5.4), (54.8, 6.6)):  # cyprès
            remplir(
                trace(
                    (x - 0.9, 30.6),
                    (x - 1.1, 30.4 - 0.5 * h, x, 30.4 - h),
                    (x + 1.1, 30.4 - 0.5 * h, x + 0.9, 30.6),
                ),
                degrade(x - 1, 0, x + 1, 0, "#2E5A42", "#6E9E52"),
            )
        remplir(rect(57.0, 25.0, 7.0, 5.6), degrade(57, 0, 64, 0, "#C8AA90", "#FFF2D4"))
        moellons(
            rect(57.0, 25.0, 7.0, 5.6),
            (57, 25, 64, 30.6),
            1.2,
            0.7,
            ("#FFF0D2", "#E2C8A8", "#D2B494"),
            rgba("#FFFFFF", 0),
            4,
            130,
        )
        remplir(
            trace((56.2, 25.3), (60.5, 22.0), (64.8, 25.3)),
            degrade(56, 0, 65, 0, "#A8422E", "#F2805A"),
        )
        remplir(
            trace((59.6, 30.6), (59.6, 28.2), (60.5, 27.0, 61.4, 28.2), (61.4, 30.6)),
            "#4E2E36",
        )
        remplir(rect(60.0, 24.6, 1.0, 1.2), "#4E3A5E")
        remplir(
            rect(59.4, 19.6, 2.2, 3.0), degrade(59.4, 0, 61.6, 0, "#C8AA90", "#FFF2D4")
        )
        remplir(rect(60.2, 20.2, 0.6, 1.5), "#4E3A5E")
        remplir(
            trace((58.8, 19.8), (60.5, 16.2), (62.2, 19.8)),
            degrade(58.8, 0, 62.2, 0, "#A8422E", "#F2805A"),
        )
        ligne(60.5, 16.4, 60.5, 13.6, "#E2A83E", 0.36)
        ligne(59.6, 14.8, 61.4, 14.8, "#E2A83E", 0.36)
        remplir(
            rect(64.8, 27.0, 4.0, 3.4), degrade(64.8, 0, 68.8, 0, "#D8B894", "#FFEFCC")
        )
        remplir(trace((64.2, 27.2), (66.8, 25.4), (69.4, 27.2)), "#C85E42")
        remplir(rect(66.2, 28.0, 1.2, 1.2), "#4E3A5E")

    def echelle_et_moine():
        pts = [(64.6, 81), (64.4, 68), (65.2, 54), (64.8, 42), (65.6, 31)]
        axe = lisser(pts, 14)
        for d in (-0.85, 0.85):
            trait(
                trace(
                    (axe[0][0] + d, axe[0][1]),
                    *[(x + d, y) for x, y in axe[1:]],
                    ferme=False
                ),
                "#4E3A4E",
                0.34,
            )
        n = 62 if detail else 24
        for k in range(n):
            x, y = axe[int(k * (len(axe) - 1) / (n - 1))]
            ligne(x - 0.85, y, x + 0.85, y, "#5E4658", 0.24)
        with repere(65.0, 50.0, 1.0):  # moine en soutane noire
            remplir(
                trace((-1.5, 2.6), (-1.7, -2.4), (0, -3.6, 1.7, -2.4), (1.6, 2.6)),
                degrade(-1.6, 0, 1.6, 0, "#1E1826", "#4E4462"),
            )
            ligne(-1.2, -2.0, -1.0, -4.6, "#2A2234", 0.8)
            ligne(1.2, -1.6, 1.0, -3.2, "#3E3450", 0.8)
            ligne(-0.8, 2.4, -0.7, 4.0, "#1E1826", 0.8)
            ligne(0.8, 2.4, 0.8, 3.2, "#1E1826", 0.8)
            ovale(0, -4.2, 1.05, 1.1, "#E2AE8A")
            remplir(
                trace(
                    (-1.1, -4.4),
                    (-1.1, -6.4),
                    (1.1, -6.4),
                    (1.1, -4.4),
                    (0, -5.0, -1.1, -4.4),
                ),
                "#1E1826",
            )
        # Panier hissé par une corde
        ligne(70.6, 30.4, 73.6, 29.6, "#6E4A36", 0.5)
        ligne(73.4, 29.6, 73.4, 58.6, "#8E6E56", 0.2)
        remplir(
            trace((71.8, 58.6), (75.0, 58.6), (74.6, 61.2), (72.2, 61.2)),
            degrade(72, 0, 75, 0, "#B87A42", "#F2C27E"),
        )
        for k, c in enumerate(("#E2303E", "#FFC23E", "#8EBE4E")):
            ovale(72.6 + 0.8 * k, 58.4, 0.6, 0.6, c)
        courbe(71.8, 58.6, 73.4, 55.4, 75.0, 58.6, "#8E6E56", 0.24)

    # 1.4 -- Premier plan : brume et prairie -----------------------------------

    def prairie():
        alea = random.Random(77)
        for x, y, rx, ry, a in (
            (42, 70, 20, 4.6, 190),
            (62, 73, 24, 6, 225),
            (84, 69.4, 22, 4.8, 200),
            (12, 72, 18, 4, 160),
        ):
            halo(x, y, rx, ry, "#FFFBF0", a)
        sol = trace(
            (-2, 97), (-2, 74.6), (18, 71.4, 40, 75.6), (64, 79.6, 102, 73.4), (102, 97)
        )
        remplir(sol, degrade(0, 72, 0, 95, "#C2D25E", "#8EB04A", "#5E8A42"))
        with decoupe(sol):
            herbes(
                330,
                (-2, 75, 102, 95),
                2.8,
                ("#E8E67E", "#7EA644", "#4E7E3E", "#B8CC5A"),
                alea,
                0.2,
            )
            for _ in range(nombre(60)):  # feuilles mortes
                x, y = alea.uniform(-1, 101), alea.uniform(76, 94)
                with repere(x, y, 0.8, alea.uniform(0, 360)):
                    remplir(
                        trace((-0.8, 0), (0, -0.6, 0.9, 0), (0, 0.6, -0.8, 0)),
                        alea.choice(("#F2923E", "#E25E2E", "#FFCB5E")),
                    )

    # 1.5 -- Danseurs du kartuli -----------------------------------------------

    def visage(x, y, r, peau, sens, moustache=False):
        ovale(x, y, r, 1.14 * r, peau)
        halo(x + 0.4 * r * sens, y + 0.35 * r, 0.6 * r, 0.4 * r, "#F28A6E", 130)
        for d in (-0.1, 0.62):
            ovale(x + d * r * sens, y - 0.1 * r, 0.11 * r, 0.14 * r, "#2A1A22")
            courbe(
                x + (d - 0.22) * r * sens,
                y - 0.4 * r,
                x + d * r * sens,
                y - 0.56 * r,
                x + (d + 0.22) * r * sens,
                y - 0.4 * r,
                "#2A1A22",
                0.1 * r,
            )
        courbe(
            x + 0.28 * r * sens,
            y,
            x + 0.46 * r * sens,
            y + 0.24 * r,
            x + 0.24 * r * sens,
            y + 0.28 * r,
            "#B87456",
            0.1 * r,
        )
        if moustache:
            for s in (-1, 1):
                courbe(
                    x + 0.28 * r * sens,
                    y + 0.4 * r,
                    x + (0.28 * sens + 0.36 * s) * r,
                    y + 0.42 * r,
                    x + (0.28 * sens + 0.6 * s) * r,
                    y + 0.62 * r,
                    "#2A1A22",
                    0.2 * r,
                )
        courbe(
            x + 0.02 * r * sens,
            y + 0.62 * r,
            x + 0.28 * r * sens,
            y + 0.8 * r,
            x + 0.52 * r * sens,
            y + 0.62 * r,
            "#B83E4A",
            0.13 * r,
        )

    def danseur(x, y, e, sens):
        """Homme en tchokha, sur la pointe, un genou levé."""
        noir, bleu, reflet, peau = "#1E1A2E", "#2E2A4A", "#5E5A8E", "#EDBB96"
        with repere(x, y, e, 0, sens):
            halo(0, 0.3, 6, 0.9, "#3E4A2A", 190)
            remplir(
                ruban(
                    lisser([(-0.8, -12), (-2.2, -6.0), (-1.6, -0.6)], 8),
                    (1.9, 1.3, 0.8),
                ),
                noir,
            )
            remplir(trace((-2.5, -1.6), (-0.8, -1.6), (0.0, 0.3), (-1.8, 0.3)), noir)
            # Pan de la tchokha, puis genou levé
            pan = trace(
                (-2.8, -16.4),
                (-6.0, -11.6, -9.6, -7.6),
                (-4.6, -5.6, 1.6, -7.0),
                (7.0, -8.0, 9.6, -10.6),
                (5.6, -13.4, 2.8, -16.4),
            )
            remplir(pan, degrade(-9, 0, 9, 0, bleu, reflet, bleu))
            for k in range(4):
                courbe(
                    -1.8 + 1.3 * k,
                    -15.6,
                    -3.4 + 2.4 * k,
                    -11,
                    -5.4 + 3.6 * k,
                    -7.2 - 0.4 * k,
                    rgba(noir, 170),
                    0.32,
                )
            courbe(-9.6, -7.6, -4.6, -5.6, 1.6, -7.0, "#E8C46A", 0.4)
            courbe(1.6, -7.0, 7.0, -8.0, 9.6, -10.6, "#E8C46A", 0.4)
            remplir(
                ruban(
                    lisser([(5.4, -10.6), (7.6, -8.4), (5.4, -3.4)], 8),
                    (1.4, 1.35, 0.8),
                ),
                noir,
            )
            with repere(5.3, -3.2, 1, 30):
                remplir(trace((-0.8, -0.8), (0.8, -0.8), (2.4, 0.9), (-0.7, 0.9)), noir)
            # Buste
            for pts, larg in (
                ([(-2.6, -22.4), (-7.4, -23.6), (-11.6, -22.0)], (1.3, 1.3, 1.9)),
            ):
                remplir(
                    ruban(lisser(pts, 8), larg), degrade(-12, 0, -2, 0, reflet, bleu)
                )
                ovale(-12.4, -21.9, 0.85, 0.75, peau)
            buste = trace(
                (-3.6, -23.2),
                (0, -24.8, 3.6, -23.2),
                (3.8, -19.4, 2.8, -16.0),
                (-2.8, -16.0),
                (-3.8, -19.4, -3.6, -23.2),
            )
            remplir(buste, degrade(-3.6, 0, 3.6, 0, reflet, bleu))
            remplir(trace((-1.1, -24.2), (1.1, -24.2), (0, -17.6)), "#D8323E")
            for s in (-1, 1):  # cartouchières
                for k in range(5):
                    px, py = (1.15 + 0.42 * k) * s, -21.4 - 0.12 * k
                    ligne(px, py, px, py + 1.3, "#F2DCA2", 0.27)
            remplir(rect(-2.9, -16.8, 5.8, 1.0), "#C8923E")
            with repere(0.6, -16.0, 1, 24):  # poignard kindjal
                remplir(
                    trace(
                        (-0.5, -2.0),
                        (0.5, -2.0),
                        (0.5, 0.2),
                        (0.45, 4.2),
                        (0, 5.4),
                        (-0.45, 4.2),
                        (-0.5, 0.2),
                    ),
                    degrade(-0.5, 0, 0.5, 0, "#FFF4D2", "#A8A2B2"),
                )
            remplir(
                ruban(
                    lisser([(3.0, -22.6), (6.6, -20.2), (2.2, -19.2)], 8),
                    (1.3, 1.4, 1.3),
                ),
                degrade(1, 0, 7, 0, bleu, reflet),
            )
            ovale(1.4, -19.2, 0.85, 0.75, peau)
            remplir(rect(-0.8, -25.4, 1.6, 1.6), "#D8A07C")
            visage(0.2, -27.2, 2.05, peau, 1, True)
            toque = trace(
                (-2.6, -27.8),
                (-3.4, -31.8, 0.1, -32.2),
                (3.6, -31.8, 2.9, -28.0),
                (0.2, -29.2, -2.6, -27.8),
            )
            remplir(toque, degrade(-3, 0, 3, 0, "#5E524E", "#2A2226"))
            pelage(
                [(-2.4, -30.4), (0.1, -31.4), (2.6, -30.4)],
                1.5,
                0.7,
                0.2,
                0.6,
                ("#8E7E76", "#1E181C", "#5E524E"),
                0.24,
                2,
                50,
            )

    def danseuse(x, y, e, sens):
        """Femme en longue robe : elle semble glisser sur l'herbe."""
        blanc, ombre, rouge, or_, peau = (
            "#FFFFFF",
            "#D8D6EC",
            "#C8283E",
            "#E8B84A",
            "#F6CDB0",
        )
        with repere(x, y, e, 0, sens):
            halo(0, 0.3, 8, 1.0, "#3E4A2A", 190)
            voile = trace(
                (-1.4, -30.2),
                (-6.0, -25, -5.8, -16),
                (-6.6, -9.0, -9.4, -4.8),
                (-3.6, -8, -1.2, -17),
                (0, -24, 1.0, -29.6),
            )
            remplir(voile, rgba("#FFFFFF", 175))
            robe = trace(
                (-2.2, -17.6),
                (-3.4, -10, -7.4, -0.8),
                (0, 1.2, 7.4, -0.8),
                (3.4, -10, 2.2, -17.6),
            )
            remplir(robe, degrade(-7, 0, 7, 0, blanc, blanc, ombre))
            with decoupe(robe):
                for k in range(5):
                    courbe(
                        -1.6 + 0.8 * k,
                        -17,
                        -2.8 + 1.5 * k,
                        -8,
                        -5.4 + 2.8 * k,
                        0,
                        rgba("#A8A6CC", 130),
                        0.32,
                    )
                remplir(trace((-0.8, -17.6), (0.8, -17.6), (1.7, 1), (-1.7, 1)), rouge)
                for k in range(7):
                    ovale(0, -15.8 + 2.5 * k, 0.42 + 0.06 * k, 0.6 + 0.06 * k, or_)
                for yy, c in ((-1.6, or_), (-2.5, rouge)):
                    courbe(-7.4, yy + 0.7, 0, yy + 2.0, 7.4, yy + 0.7, c, 0.5)
            for pts, larg, main in (
                (
                    [(2.0, -23.0), (6.4, -21.2), (8.6, -26.0)],
                    (1.1, 1.3, 0.8),
                    (8.8, -26.8),
                ),
                (
                    [(-2.0, -23.0), (-6.0, -20.0), (-9.8, -20.4)],
                    (1.1, 1.3, 0.8),
                    (-10.5, -20.6),
                ),
            ):
                px, py = pts[2]
                manche = ruban(
                    lisser(
                        [(px, py + 0.2), (px - 0.7, py + 4), (px + 0.5, py + 8.4)], 7
                    ),
                    (0.7, 1.0, 1.1),
                )
                remplir(manche, degrade(0, py, 0, py + 8, blanc, ombre))
                courbe(
                    px - 0.7,
                    py + 8.3,
                    px + 0.5,
                    py + 8.9,
                    px + 1.7,
                    py + 8.3,
                    rouge,
                    0.6,
                )
                remplir(ruban(lisser(pts, 8), larg), degrade(-9, 0, 9, 0, blanc, ombre))
                ovale(*main, 0.7, 0.75, peau)
            buste = trace(
                (-2.4, -23.4),
                (0, -24.6, 2.4, -23.4),
                (2.8, -20.6, 2.1, -17.2),
                (-2.1, -17.2),
                (-2.8, -20.6, -2.4, -23.4),
            )
            remplir(buste, degrade(-2.4, 0, 2.4, 0, blanc, ombre))
            remplir(
                trace((-1.0, -24.0), (1.0, -24.0), (0.6, -17.4), (-0.6, -17.4)), rouge
            )
            for k in range(4):
                ovale(0, -23.0 + 1.5 * k, 0.4, 0.4, or_)
            remplir(rect(-2.3, -18.0, 4.6, 0.9), or_)
            remplir(rect(-0.65, -25.6, 1.3, 1.6), "#E2AC8E")
            visage(0.1, -27.2, 1.85, peau, 1)
            cheveux = "#3A2230"
            remplir(
                trace(
                    (-1.9, -26.6),
                    (-2.3, -30.0, 0.1, -29.8),
                    (2.4, -30.0, 2.0, -26.8),
                    (1.4, -28.6, 0.1, -28.7),
                    (-1.4, -28.4, -1.9, -26.6),
                ),
                cheveux,
            )
            for s in (-1, 1):  # longues tresses
                tresse = lisser(
                    [
                        (1.8 * s, -27.0),
                        (2.5 * s, -23.2),
                        (1.9 * s, -18.8),
                        (2.6 * s, -13.6),
                    ],
                    6,
                )
                remplir(ruban(tresse, (0.55, 0.6, 0.5, 0.2)), cheveux)
                for px, py in tresse[2::3]:
                    ligne(px - 0.5, py, px + 0.5, py + 0.4, rgba("#8E5E5E", 200), 0.16)
            remplir(
                trace(
                    (-2.1, -28.8),
                    (-2.0, -30.8),
                    (0.1, -31.6, 2.1, -30.8),
                    (2.2, -28.8),
                    (0.1, -29.6, -2.1, -28.8),
                ),
                degrade(-2, 0, 2, 0, rouge, "#8E1230"),
            )
            courbe(-2.1, -28.9, 0.1, -29.7, 2.2, -28.9, or_, 0.4)

    # 1.6 -- Table géorgienne --------------------------------------------------

    def table():
        """Khinkali, khatchapuri d'Adjarie et tchourtchkhela."""
        plateau = trace(
            (69.4, 86.8),
            (74, 85.0, 86, 85.0),
            (98, 85.0, 104, 86.8),
            (104, 97),
            (68, 97),
        )
        halo(86, 94, 22, 3, "#2E3A2A", 170)
        remplir(plateau, degrade(0, 85, 0, 95, "#4E7EE2", "#1E3EA2"))
        with decoupe(plateau):
            for k in range(9):
                remplir(etoile(70.6 + 4.1 * k, 91.4, 0.9, 0.5, 8), "#FFFFFF")
            courbe(68, 88.9, 86, 87.7, 104, 88.9, "#FFFFFF", 0.36)
        # Khatchapuri en barque, œuf au centre
        ovale(79.0, 86.4, 6.6, 1.5, "#E8E2EE")
        ovale(79.0, 86.1, 6.2, 1.3, "#FFFFFF")
        pain = trace(
            (72.6, 85.0),
            (75.0, 82.0, 79, 81.8),
            (83.0, 82.0, 85.4, 85.0),
            (82.6, 87.0, 79, 87.0),
            (75.4, 87.0, 72.6, 85.0),
        )
        remplir(pain, degrade(0, 82, 0, 87, "#F2B65E", "#C87A36"))
        ovale(79, 84.2, 4.4, 1.75, "#FFF0A8")
        ovale(79, 84.1, 3.9, 1.45, "#FFE27A")
        ovale(79.1, 84.0, 1.7, 0.95, "#FFFFFF")
        ovale(79.1, 83.8, 1.0, 0.72, "#FF9A1E")
        ovale(78.8, 83.6, 0.3, 0.2, "#FFF0B8")
        # Khinkali
        ovale(93.4, 86.6, 6.4, 1.5, "#E8E2EE")
        ovale(93.4, 86.3, 6.0, 1.3, "#FFFFFF")
        for px, py, r in (
            (90.2, 84.6, 2.3),
            (96.4, 84.6, 2.3),
            (93.3, 85.3, 2.5),
            (93.3, 81.6, 2.1),
        ):
            forme = trace(
                (px - r, py + 0.7 * r),
                (px - 1.1 * r, py - 0.5 * r, px - 0.24 * r, py - 0.8 * r),
                (px - 0.4 * r, py - 1.4 * r, px, py - 1.4 * r),
                (px + 0.4 * r, py - 1.4 * r, px + 0.24 * r, py - 0.8 * r),
                (px + 1.1 * r, py - 0.5 * r, px + r, py + 0.7 * r),
                (px, py + 1.05 * r, px - r, py + 0.7 * r),
            )
            remplir(forme, degrade(0, py - r, 0, py + r, "#FFFBEE", "#EBD6B6"))
            for k in range(-3, 4):
                courbe(
                    px + 0.05 * k * r,
                    py - 0.84 * r,
                    px + 0.24 * k * r,
                    py - 0.4 * r,
                    px + 0.27 * k * r,
                    py + 0.6 * r,
                    rgba("#B8946E", 170),
                    0.17,
                )
        # Tchourtchkhela suspendues
        ligne(87.0, 73.4, 100.6, 72.6, "#6E4A36", 0.6)
        ligne(100.4, 72.4, 100.4, 87, "#6E4A36", 0.7)
        for k, c in enumerate(("#7E2242", "#C8722E", "#5E1E3E", "#D8923A")):
            x = 88.4 + 3.1 * k
            ligne(x, 73.2, x, 74.8, "#F2E2C2", 0.2)
            for j in range(5):
                ovale(x, 75.4 + 1.12 * j, 0.78 - 0.05 * abs(j - 2), 0.74, c)
                ovale(x - 0.24, 75.1 + 1.12 * j, 0.22, 0.24, rgba("#FFFFFF", 120))

    # 1.7 -- Frise et drapeau --------------------------------------------------

    def frise():
        """Nappe bleue : poissons, cerfs stylisés et rosaces blanches."""
        remplir(rect(-1, 94.0, 102, 8), degrade(0, 94, 0, 100, "#2E4EB2", "#1E2E7E"))
        for y in (94.2, 99.6):
            for k in range(52):
                ovale(-1 + 2 * k, y + 0.3, 0.32, 0.32, "#FFFFFF")
        p = 12.6
        for k in range(9):
            x = 0.8 + p * k
            for a in range(8):
                with repere(x, 97.2, 1, 45 * a):
                    remplir(
                        trace((0.5, 0), (1.2, -0.6, 2.0, 0), (1.2, 0.6, 0.5, 0)),
                        "#FFFFFF",
                    )
            ovale(x, 97.2, 0.46, 0.46, "#FFFFFF")
            with repere(x + p / 2, 97.2, 1, 0, 1 if k % 2 else -1):
                remplir(
                    trace(
                        (3.0, 0),
                        (1.2, -1.7, -1.4, -0.4),
                        (-3.1, -1.5),
                        (-2.6, 0),
                        (-3.1, 1.5),
                        (-1.4, 0.4),
                        (1.2, 1.7, 3.0, 0),
                    ),
                    "#FFFFFF",
                )
                ovale(1.8, -0.2, 0.26, 0.26, "#1E2E7E")
                for d in (-0.5, 0.2, 0.9):
                    courbe(d, -0.7, d - 0.4, 0, d, 0.7, "#1E2E7E", 0.2)

    def drapeau():
        l, h = 21.0, 14.0
        rouge = "#FF0000"
        with cadre_drapeau(l, h):
            remplir(rect(0, 0, l, h), "#FFFFFF")
            remplir(rect(0.4 * l + 0.7, 0, 0.133 * l, h), rouge)
            remplir(rect(0, 0.4 * h, l, 0.2 * h), rouge)
            for x in (4.54, 16.46):
                for y in (2.8, 11.2):
                    for a in range(4):
                        with repere(x, y, 1, 90 * a):
                            remplir(
                                trace(
                                    (-0.36, 0.36),
                                    (-0.3, -0.6, -0.5, -1.42),
                                    (0, -1.3, 0.5, -1.42),
                                    (0.3, -0.6, 0.36, 0.36),
                                ),
                                rouge,
                            )

    # 1.8 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        caucase()
        collines()
        svanetie()
        pilier()
        echelle_et_moine()
        sommet()
        prairie()
        danseuse(43.4, 92.0, 0.98, -1)
        danseur(18.6, 92.0, 1.02, 1)
        table()
        frise()
        assombrir_bords("#3E2E5E", 75)
        drapeau()
    finally:
        painter.restore()
