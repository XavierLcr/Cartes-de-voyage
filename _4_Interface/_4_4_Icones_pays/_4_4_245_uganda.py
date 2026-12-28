################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.245 – Ouganda                                                            #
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


def draw_uganda_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    À Ishasha, les lions font la sieste dans les figuiers. Dessous passe un boda-boda, la
    moto-taxi ougandaise, chargé de bananes vertes à cuire et d'une passagère de marque : la
    grue royale du drapeau. Au fond, les neiges du Rwenzori, tout près de l'équateur.
    Frise inspirée des paniers tressés.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (30.0, 33.0)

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

    # 1.2 -- Matin d'or au pied du Rwenzori ------------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 58),
            degrade(0, 0, 0, 56, "#2E9EC2", "#8ED2C2", "#FFF2A2", "#FFD26E"),
        )
        x, y = SOLEIL
        rayons(x, y, 24, 92, "#FFFBD2", 95)
        halo(x, y, 24, 22, "#FFFBC2", 240)
        ovale(x, y, 7.6, 7.6, "#FFFDE2")
        alea = random.Random(5109)
        nuage(34.0, 9.6, 6.6, 3.0, "#FFFFFF", "#FFF2C2", "#D2C28E", alea, 22)
        nuage(6.4, 27.0, 5.0, 2.3, "#FFFFFF", "#FFF2C2", "#D2C28E", alea, 18)

    def rwenzori():
        alea = random.Random(3)
        montagne(
            [
                (-6, 46),
                (4, 35),
                (10, 41),
                (19, 31.6),
                (24, 38),
                (33, 33.4),
                (40, 41),
                (48, 36),
                (56, 42),
                (66, 37.4),
                (74, 45),
                (88, 40),
                (106, 50),
            ],
            60,
            "#8E9EC8",
            "#5E6EA8",
            alea,
            ("#FFFFFF", "#C2D2F2"),
            42.0,
            0.9,
        )
        brume(42, 14, "#EAF6E2", 235)

    def savane():
        alea = random.Random(1894)
        for y0, c1, c2 in ((53.4, "#C2D26E", "#8EB24E"), (57.6, "#E8D86E", "#A8B24A")):
            remplir(
                trace(
                    (-1, 101),
                    (-1, y0 + 1),
                    (20, y0 - 1.6, 44, y0 + 0.4),
                    (70, y0 + 2.0, 101, y0 - 0.6),
                    (101, 101),
                ),
                degrade(0, y0, 0, y0 + 12, c1, c2),
            )
        for x, y, r in (
            (5, 54.8, 2.2),
            (11, 53.8, 1.6),
            (30, 54.4, 1.8),
            (47, 55.0, 2.4),
            (73, 55.4, 2.4),
            (97, 54.6, 2.8),
        ):  # acacias
            ligne(x, y + 0.6, x, y - 0.8 * r, "#6E5A3E", 0.5)
            feuillu(
                x,
                y - 1.1 * r,
                1.5 * r,
                0.5 * r,
                "#4E7E3E",
                "#7EA84E",
                "#D2D26E",
                alea,
                0.7,
            )
        # Piste de latérite
        piste = trace(
            (-1, 101),
            (-1, 76.0),
            (30, 72.4, 60, 73.6),
            (84, 74.6, 101, 71.6),
            (101, 101),
        )
        remplir(piste, degrade(0, 72, 0, 93, "#F29E5E", "#D26A3E", "#A8442E"))
        with decoupe(piste):
            for _ in range(nombre(90)):
                x, y = alea.uniform(0, 100), alea.uniform(75, 94)
                l = 0.06 * (y - 50) * alea.uniform(0.5, 1.8)
                courbe(
                    x - l,
                    y,
                    x,
                    y - 0.24 * l,
                    x + l,
                    y,
                    rgba(alea.choice(("#FFC28E", "#8E3A2A", "#FFB27A")), 130),
                    0.3,
                )
        herbes(
            170, (-1, 69, 101, 76), 3.6, ("#8EA23E", "#E8D86E", "#5E8E3E"), alea, 0.3
        )

    def borne_equateur(x, y, e):
        """Anneau de béton de Kayabwe, sur la ligne de l'équateur."""
        with repere(x, y, e):
            halo(0, 0.6, 9, 1.2, "#5E5A2E", 170)
            remplir(
                rect(-4.6, -1.6, 9.2, 2.2),
                degrade(-4.6, 0, 4.6, 0, "#FFFFFF", "#C2C2CE"),
            )
            anneau = QPainterPath()
            anneau.addEllipse(QPointF(0, -8.8), 6.6, 6.6)
            trait(anneau, "#A8AABC", 2.9)
            anneau_2 = QPainterPath()
            anneau_2.addEllipse(QPointF(-0.25, -9.0), 6.6, 6.6)
            trait(anneau_2, "#FFFFFF", 2.3)
            ligne(0, -15.4, 0, -2.2, "#1E5EB2", 0.6)
            formes = {
                "E": (((2, 0), (0, 0), (0, 4), (2, 4)), ((0, 2), (1.6, 2))),
                "Q": (
                    (
                        (0.6, 0),
                        (1.5, 0),
                        (2.1, 0.8),
                        (2.1, 3.2),
                        (1.5, 4),
                        (0.6, 4),
                        (0, 3.2),
                        (0, 0.8),
                        (0.6, 0),
                    ),
                    ((1.3, 2.9), (2.3, 4.4)),
                ),
                "U": (((0, 0), (0, 3.2), (0.6, 4), (1.5, 4), (2.1, 3.2), (2.1, 0)),),
                "A": (((0, 4), (1.1, 0), (2.2, 4)), ((0.45, 2.7), (1.75, 2.7))),
                "T": (((0, 0), (2.2, 0)), ((1.1, 0), (1.1, 4))),
                "O": (
                    (
                        (0.6, 0),
                        (1.5, 0),
                        (2.1, 0.8),
                        (2.1, 3.2),
                        (1.5, 4),
                        (0.6, 4),
                        (0, 3.2),
                        (0, 0.8),
                        (0.6, 0),
                    ),
                ),
                "R": (
                    ((0, 4), (0, 0), (1.7, 0.1), (2, 1.0), (1.6, 2.0), (0, 2.1)),
                    ((1.0, 2.1), (2.1, 4)),
                ),
            }
            for k, signe in enumerate("EQUATOR"):
                with repere(-0.2, -9.0, 1, -66 + 22 * k):
                    for points in formes[signe]:
                        trait(
                            trace(
                                *[
                                    (-0.55 + 0.5 * px, -7.55 + 0.46 * py)
                                    for px, py in points
                                ],
                                ferme=False
                            ),
                            "#D2283A",
                            0.34,
                        )

    # 1.3 -- Le figuier aux lions ----------------------------------------------

    def figuier_fond():
        """Feuillage du second plan."""
        alea = random.Random(12)
        frondaison(
            (
                (70, 5, 9),
                (84, 3, 11),
                (97, 8, 10),
                (58, 1, 8),
                (98, 22, 7),
                (47, -2, 6),
            ),
            ("#1E5A3A", "#2E7A42", "#4E9A46", "#8EC24E"),
            alea,
            1.5,
        )

    def figuier():
        """Tronc et branches maîtresses."""
        clair, moyen, sombre = "#E2C29A", "#A88A6E", "#6E5648"
        remplir(
            trace((80.6, 70), (81.0, 86, 73.0, 95), (101, 95), (92.8, 86, 91.6, 70)),
            degrade(76, 0, 99, 0, sombre, moyen, clair, moyen, sombre),
        )
        for points, largeurs in (
            (
                [(87, 52), (90.4, 36), (86, 23.6), (72, 19.4), (58, 17.6)],
                (4.4, 3.2, 2.5, 1.9, 0.7),
            ),
            (
                [
                    (86.6, 94),
                    (85.4, 74),
                    (87.4, 56),
                    (80, 43.0),
                    (62, 37.2),
                    (40, 35.2),
                    (22, 32.6),
                    (12, 28.4),
                ],
                (7.8, 6.0, 6.2, 4.0, 3.0, 2.5, 1.7, 0.6),
            ),
        ):
            axe = lisser(points, 12)
            remplir(ruban(axe, largeurs), sombre)
            remplir(ruban(axe, largeurs, -0.92, 0.5), moyen)
            remplir(ruban(axe, largeurs, 0.05, 0.86), rgba(clair, 150))
        alea = random.Random(9)
        for _ in range(nombre(44)):
            x, y = alea.uniform(81, 91), alea.uniform(56, 90)
            courbe(
                x,
                y,
                x + 0.7,
                y + 2,
                x - 0.2,
                y + alea.uniform(2.6, 6),
                rgba("#4E3A36", 130),
                0.36,
            )
        for x, y in (
            (74, 42.8),
            (76.4, 44.6),
            (72.2, 42.0),
            (90.2, 60.6),
            (83.2, 62.0),
            (91.4, 63.6),
        ):  # figues au tronc
            ovale(
                x,
                y,
                1.05,
                1.15,
                radial(x - 0.3, y - 0.4, 1.8, "#FFC27E", "#E26E4E", "#A83E3E"),
            )

    def feuillage_avant():
        alea = random.Random(27)
        for x, y, a in (
            (12.4, 28.2, 200),
            (15.0, 29.2, 150),
            (17.6, 30.4, 215),
            (13.6, 29.0, 100),
            (20.0, 31.6, 140),
            (23.4, 32.4, 230),
            (10.6, 27.8, 175),
        ):
            feuille(x, y, a, 5.4, 1.9, "#3E9A46" if a % 2 else "#6EB64E", "#C2E27E")
        for x, y, an in ((58.6, 17.6, 190), (60.0, 17.4, 140), (59.4, 18.0, 235)):
            feuille(x, y, an, 4.8, 1.6, "#3E9A46" if an % 2 else "#6EB64E", "#C2E27E")
        frondaison(
            ((95, 33, 5), (99, 41, 5), (95, 14, 5)),
            ("#1E5A3A", "#2E7A42", "#5EAA46", "#A2D25E"),
            alea,
            1.5,
        )

    PELAGE_LION = ("#FFDC9E", "#EDB45E", "#C27E3A", "#8E522A")

    def patte_lion(points, largeurs, c):
        m = ruban(lisser(points, 9), largeurs)
        m.addEllipse(QPointF(*points[0]), largeurs[0], largeurs[0])
        x, y = points[-1]
        m.addEllipse(QPointF(x - 0.3, y), 1.22 * largeurs[-1], 1.0 * largeurs[-1])
        m.setFillRule(Qt.FillRule.WindingFill)
        remplir(m, c)
        for k in range(3):
            courbe(
                x - 1.1 + 0.75 * k,
                y + 0.2,
                x - 1.2 + 0.75 * k,
                y + 0.9,
                x - 0.9 + 0.75 * k,
                y + 1.5,
                "#7E4A2A",
                0.26,
            )

    def lion(x, y, e):
        """Lion affalé sur sa branche, pattes pendantes."""
        clair, dore, roux, brun = PELAGE_LION
        robe = degrade(0, -15, 0, 12, clair, dore, roux, brun)
        with repere(x, y, e):
            # Queue
            queue = ruban(
                lisser([(28, -7), (33.4, -1), (31.6, 8), (34.4, 15)], 10),
                (1.5, 1.0, 0.8, 0.6),
            )
            remplir(queue, degrade(0, -7, 0, 15, dore, roux))
            for a in (-30, -10, 10, 30):
                plume(34.2, 14.2, 82 + a, 5.0, 1.1, "#5E3426")
            corps = trace(
                (2, 3.6),
                (-1, -6, 6, -11.6),
                (14, -15.4, 22, -13.0),
                (30.6, -10.4, 30.4, -1.6),
                (28, 4.4, 20, 3.8),
                (10, 4.6, 2, 3.6),
            )
            remplir(corps, robe)
            with decoupe(corps):
                halo(13, -13.0, 12, 4.0, "#FFF2CE", 170)
                courbe(19.4, 3.4, 17.0, -4.6, 24.6, -6.4, rgba(brun, 120), 0.5)
            patte_lion([(20.6, -0.4), (20.0, 7.4), (18.0, 13.0)], (5.0, 3.1, 2.1), robe)
            # Crinière et tête posée sur la branche
            for r, c1, c2, n in (
                (12.6, "#6E3A26", "#8E4E2A", 26),
                (10.4, "#9E5A2E", "#BE7636", 22),
                (8.4, "#C8823C", "#E2A24E", 18),
            ):
                for k in range(n):
                    plume(
                        0.86 * r * 0.4 * math.cos(math.tau * k / n),
                        -4.2 + 0.34 * r * math.sin(math.tau * k / n),
                        360 * k / n + 4 * (k % 3),
                        0.74 * r,
                        0.24 * r,
                        c1 if k % 2 else c2,
                    )
            for s in (-1, 1):
                ovale(5.2 * s, -9.6, 2.1, 2.0, roux)
                ovale(5.0 * s, -9.3, 1.2, 1.2, "#6E3A2A")
            tete = trace(
                (-6.0, -5.0),
                (-5.6, -10.4, 0, -10.6),
                (5.6, -10.4, 6.0, -5.0),
                (6.0, -1.4, 4.0, 0.6),
                (3.0, 2.6, 0, 2.7),
                (-3.0, 2.6, -4.0, 0.6),
                (-6.0, -1.4, -6.0, -5.0),
            )
            remplir(tete, degrade(0, -10.6, 0, 3, clair, dore, "#D89A4E"))
            remplir(
                trace((-1.5, -8.0), (1.5, -8.0), (1.8, -2.0), (-1.8, -2.0)),
                rgba("#FFF2CE", 120),
            )
            for s in (-1, 1):
                ovale(1.7 * s, 0.0, 2.2, 1.7, "#FFF4DA")
                courbe(1.5 * s, -4.9, 3.0 * s, -3.4, 4.6 * s, -5.2, "#4E2A22", 0.62)
                courbe(
                    1.4 * s,
                    -7.0,
                    3.0 * s,
                    -7.8,
                    4.4 * s,
                    -7.0,
                    rgba("#8E522A", 180),
                    0.5,
                )
                for k in range(3):
                    ovale(
                        (1.4 + 0.7 * k) * s, 0.1 + 0.35 * (k % 2), 0.16, 0.16, "#8E522A"
                    )
            remplir(
                trace(
                    (-1.6, -2.6),
                    (0, -3.1, 1.6, -2.6),
                    (0.6, -1.0, 0, -0.9),
                    (-0.6, -1.0, -1.6, -2.6),
                ),
                "#7E3A34",
            )
            ligne(0, -1.0, 0, 0.2, "#6E3A2A", 0.36)
            for s in (-1, 1):
                courbe(0, 0.2, 1.0 * s, 1.5, 2.6 * s, 0.4, "#6E3A2A", 0.42)
            patte_lion(
                [(8.6, 3.0), (11.6, 8.0), (10.6, 14.6)],
                (3.6, 2.9, 2.1),
                degrade(0, 0, 0, 16, dore, roux),
            )
            patte_lion(
                [(-7.4, 4.0), (-10.6, 8.0), (-10.0, 13.6)],
                (3.2, 2.8, 2.1),
                degrade(0, 0, 0, 16, dore, roux),
            )

    def lionne(x, y, e):
        """Lionne endormie, menton sur la branche du haut."""
        clair, dore, roux, brun = PELAGE_LION
        robe = degrade(0, -12, 0, 8, clair, dore, roux)
        with repere(x, y, e):
            queue = ruban(lisser([(24, -4), (28, 1), (26.4, 8)], 10), (1.2, 0.9, 0.7))
            remplir(queue, roux)
            ovale(26.4, 9.0, 1.2, 1.7, "#5E3426")
            corps = trace(
                (-2, 3.0),
                (-1, -6.4, 8, -9.6),
                (18, -11.6, 24, -6.6),
                (27, -2.4, 24, 2.6),
                (12, 4.0, -2, 3.0),
            )
            remplir(corps, robe)
            patte_lion([(19.0, -0.4), (18.6, 5.0), (17.0, 9.6)], (4.0, 2.6, 1.8), robe)
            patte_lion([(4.0, 0.0), (3.6, 5.4), (2.0, 10.4)], (3.4, 2.4, 1.7), robe)
            for s in (-1, 1):
                ovale(-3.4 + 4.2 * s, -7.8, 1.9, 1.9, roux)
                ovale(-3.4 + 4.1 * s, -7.6, 1.1, 1.1, "#6E3A2A")
            tete = trace(
                (-8.4, -4.0),
                (-8.0, -8.4, -3.4, -8.6),
                (1.2, -8.4, 1.6, -4.0),
                (1.4, -0.6, -0.4, 1.0),
                (-1.4, 2.6, -3.4, 2.6),
                (-5.4, 2.6, -6.4, 1.0),
                (-8.2, -0.6, -8.4, -4.0),
            )
            remplir(tete, degrade(0, -8.6, 0, 3, clair, dore, "#D89A4E"))
            for s in (-1, 1):
                ovale(-3.4 + 1.3 * s, 0.4, 1.7, 1.3, "#FFF4DA")
                courbe(
                    -3.4 + 1.2 * s,
                    -3.8,
                    -3.4 + 2.5 * s,
                    -2.6,
                    -3.4 + 3.8 * s,
                    -4.0,
                    "#4E2A22",
                    0.5,
                )
            remplir(
                trace(
                    (-4.7, -1.8),
                    (-3.4, -2.2, -2.1, -1.8),
                    (-2.9, -0.5, -3.4, -0.5),
                    (-3.9, -0.5, -4.7, -1.8),
                ),
                "#7E3A34",
            )
            for s in (-1, 1):
                courbe(
                    -3.4, 0.4, -3.4 + 0.8 * s, 1.5, -3.4 + 2.0 * s, 0.7, "#6E3A2A", 0.36
                )

    # 1.4 -- Le boda-boda ------------------------------------------------------

    def regime(x, y, e, angle=0.0):
        """Régime de matoke, bananes vertes recourbées vers le haut."""
        with repere(x, y, e, angle):
            ligne(0, -8.4, 0, 7.0, "#6E7E3E", 1.3)
            for j in range(5):
                yy = 5.6 - 2.9 * j
                large = (3.4, 4.6, 5.2, 4.8, 3.8)[j]
                for k in (0, 6, 1, 5, 2, 4, 3):
                    t = -1 + k / 3
                    doigt = ruban(
                        lisser(
                            [
                                (0.55 * large * t, yy + 1.0),
                                (large * t, yy - 0.4),
                                (1.06 * large * t, yy - 3.8),
                            ],
                            6,
                        ),
                        (0.7, 1.05, 0.4),
                    )
                    c = mix("#C2E25E", "#4E9A3A", 0.25 + 0.55 * abs(t) + 0.05 * (j % 2))
                    remplir(
                        doigt,
                        degrade(
                            large * t - 1,
                            0,
                            large * t + 1,
                            0,
                            c,
                            mix(c, "#1E5A2E", 0.4),
                        ),
                    )
                    ovale(1.06 * large * t, yy - 3.9, 0.34, 0.34, "#3E4A2A")

    def roue(x, y, r):
        pneu = QPainterPath()
        pneu.addEllipse(QPointF(x, y), r - 0.9, r - 0.9)
        trait(pneu, "#2A2430", 2.1)
        jante = QPainterPath()
        jante.addEllipse(QPointF(x, y), r - 2.2, r - 2.2)
        trait(jante, "#C2CADA", 0.6)
        for k in range(12):
            a = math.tau * k / 12
            ligne(
                x,
                y,
                x + (r - 2.3) * math.cos(a),
                y + (r - 2.3) * math.sin(a),
                "#A8B2C6",
                0.24,
            )
        ovale(x, y, 1.7, 1.7, "#5E6276")
        ovale(x, y, 0.8, 0.8, "#E2E6F0")

    def grue_royale(x, y, e):
        """Grue royale en passagère, aigrette d'or."""
        with repere(x, y, e):
            for d in (0.6, 2.4):
                ligne(d, -0.6, d - 0.8, 3.0, "#2A2430", 0.6)
            for k in range(5):
                plume(
                    5.0 - 0.4 * k,
                    -4.0 + 0.6 * k,
                    34 + 9 * k,
                    8.6,
                    1.3,
                    "#7E2E2A" if k % 2 else "#A83E32",
                )
            corps = trace(
                (-4.4, -5.6),
                (-3.0, -10.0, 2.0, -9.0),
                (8.0, -7.0, 9.0, -1.4),
                (4.0, 1.6, 0, 0.4),
                (-4.0, -1.0, -4.4, -5.6),
            )
            remplir(corps, degrade(0, -9, 0, 1, "#C2C8D6", "#8E98B0", "#5E6684"))
            for k in range(4):
                plume(
                    0.4 + 0.5 * k,
                    -5.6 + 1.0 * k,
                    26 + 5 * k,
                    7.0,
                    1.4,
                    ("#FFFFFF", "#FFF2CE", "#F2CE7E", "#E2B25E")[k],
                    "#D2B27E",
                )
            cou = ruban(
                lisser([(-2.6, -6.6), (-5.0, -11.4), (-3.4, -16.4), (-4.6, -19.6)], 9),
                (2.6, 1.5, 1.05, 1.3),
            )
            remplir(cou, degrade(0, -20, 0, -6, "#E2E6EE", "#A8B0C6", "#7E88A4"))
            for k in range(23):
                a = -150 + 6.2 * k
                t = math.radians(a)
                ligne(
                    -4.0,
                    -21.4,
                    -4.0 + 6.6 * math.cos(t),
                    -21.4 + 6.0 * math.sin(t),
                    "#FFD23E" if k % 2 else "#FFB21E",
                    0.42,
                )
                ovale(
                    -4.0 + 6.6 * math.cos(t),
                    -21.4 + 6.0 * math.sin(t),
                    0.32,
                    0.32,
                    "#FFF2A2",
                )
            ovale(-4.8, -20.6, 2.6, 2.1, "#1E1A24")
            remplir(
                trace(
                    (-5.8, -21.4),
                    (-3.0, -21.8, -2.6, -19.8),
                    (-3.4, -18.6, -5.2, -18.9),
                ),
                "#FFFFFF",
            )
            ovale(-3.4, -21.4, 0.8, 0.5, "#E2283A")
            remplir(trace((-7.0, -21.2), (-11.0, -20.0), (-6.9, -19.4)), "#3E3A46")
            ovale(-5.6, -20.8, 0.74, 0.74, "#BEE8F2")
            ovale(-5.7, -20.8, 0.4, 0.42, "#14101A")
            ovale(-4.6, -17.4, 0.6, 1.2, "#E2283A")

    def pilote(x, y):
        """Chauffeur au gilet jaune, les yeux levés vers les pattes du lion."""
        peau, ombre = "#8A5238", "#5E3428"
        # Bras du second plan
        remplir(
            ruban(
                lisser(
                    [(x - 0.6, y - 14.0), (x - 8.0, y - 8.8), (x - 14.4, y - 7.4)], 8
                ),
                (2.2, 1.7, 1.3),
            ),
            ombre,
        )
        dos = trace(
            (x - 3.8, y),
            (x - 5.4, y - 9.0, x - 4.0, y - 16.0),
            (x, y - 18.6, x + 4.0, y - 16.0),
            (x + 6.6, y - 8.0, x + 5.4, y + 1.0),
        )
        remplir(dos, degrade(x - 5, 0, x + 6, 0, "#FFE24E", "#FFC41E", "#E2921E"))
        with decoupe(dos):
            ligne(x - 6, y - 6.2, x + 7, y - 5.6, "#F2F6FA", 1.6)
            ligne(x + 1.6, y - 18, x + 2.6, y + 1, "#F2F6FA", 1.3)
        remplir(
            trace(
                (x - 2.0, y - 20.4),
                (x + 2.2, y - 20.4),
                (x + 2.8, y - 16.2),
                (x, y - 14.8, x - 2.8, y - 16.2),
            ),
            ombre,
        )
        # Tête renversée vers la branche
        with repere(x - 1.0, y - 23.6, 1.12, 16):
            ovale(3.6, 0.6, 1.1, 1.5, ombre)
            visage = trace(
                (-4.8, -2.4),
                (-5.2, 1.2, -4.4, 3.2),
                (-3.2, 5.4, -0.4, 5.2),
                (3.4, 4.4, 4.0, 0.4),
                (4.2, -4.0, 0, -5.0),
                (-4.0, -5.2, -4.8, -2.4),
            )
            remplir(visage, degrade(-5, 0, 4, 0, "#A86A4A", peau, ombre))
            casque = trace(
                (-5.6, -2.0),
                (-6.0, -7.6, 0, -7.8),
                (5.6, -7.8, 5.4, -0.6),
                (4.4, 1.0, 3.6, 0.8),
                (3.0, -1.6, 1.8, -2.4),
                (-2.0, -3.0, -5.6, -2.0),
            )
            remplir(casque, radial(-2, -6, 9, "#FF9E8E", "#E23A3A", "#9E1E2E"))
            courbe(-5.2, -3.4, 0, -4.6, 5.2, -2.6, "#FFFFFF", 0.7)
            for px, w in ((-3.4, 1.2), (0.0, 1.45)):
                ovale(px, -0.4, w, 1.6, "#FFFFFF")
                ovale(px - 0.2, -1.1, 0.72, 0.82, "#1E1216")
                ovale(px - 0.4, -1.4, 0.26, 0.26, "#FFFFFF")
            ovale(-2.4, 1.6, 0.8, 0.6, ombre)
            ovale(-1.9, 3.3, 1.0, 1.15, "#4E1420")
        # Jambe et chaussure
        jambe = ruban(
            lisser([(x + 1.0, y + 0.4), (x - 10.0, y + 2.6), (x - 6.0, y + 13.0)], 10),
            (3.5, 2.8, 1.9),
        )
        jambe.addEllipse(QPointF(x + 1.0, y + 0.4), 3.5, 3.5)
        jambe.setFillRule(Qt.FillRule.WindingFill)
        remplir(jambe, degrade(0, y - 3, 0, y + 13, "#4E7EC2", "#2E4E8E", "#1E326A"))
        remplir(
            trace(
                (x - 7.8, y + 12.2),
                (x - 4.2, y + 12.4),
                (x - 4.0, y + 15.4),
                (x - 10.2, y + 15.4),
                (x - 10.4, y + 13.6, x - 7.8, y + 12.2),
            ),
            "#F2F2F6",
        )
        # Bras du premier plan
        bras = ruban(
            lisser([(x + 1.0, y - 13.4), (x - 5.6, y - 6.4), (x - 13.0, y - 6.8)], 10),
            (2.5, 1.8, 1.3),
        )
        bras.addEllipse(QPointF(x + 1.0, y - 13.4), 2.5, 2.5)
        bras.setFillRule(Qt.FillRule.WindingFill)
        remplir(bras, degrade(x - 13, 0, x + 3, 0, "#A86A4A", peau))
        manche = ruban(lisser([(x + 1.2, y - 13.8), (x - 3.2, y - 9.0)], 6), (3.0, 2.6))
        manche.addEllipse(QPointF(x + 1.2, y - 13.8), 3.0, 3.0)
        manche.setFillRule(Qt.FillRule.WindingFill)
        remplir(manche, "#2E9E6E")
        ovale(x - 13.6, y - 6.8, 1.7, 1.5, peau)

    def boda_boda(x, y, e):
        """Moto-taxi, régimes de bananes et passagère."""
        with repere(x, y, e):
            halo(4, 0.6, 32, 2.0, "#5E2A26", 230)
            for k in range(4):  # poussière
                halo(31 + 3.0 * k, -2.4 - 0.7 * k, 4.6, 3.4, "#FFD2A2", 130)
            regime(27.4, -12.0, 1.02, -10)
            regime(27.0, -26.0, 0.98, -10)
            roue(-17.4, -8.0, 8.0)
            roue(16.4, -8.0, 8.0)
            # Cadre, moteur, réservoir
            ligne(-17.4, -8.0, -12.6, -22.4, "#8E96AA", 1.5)
            ligne(-17.0, -8.0, -12.2, -22.4, "#F2F6FA", 0.5)
            ligne(-11.6, -18.0, -3.4, -6.0, "#2A2430", 1.5)
            ligne(-3.4, -6.0, 16.4, -8.0, "#2A2430", 1.4)
            ligne(7.0, -16.0, 16.4, -8.0, "#5E6276", 1.1)
            moteur = QPainterPath()
            moteur.addRoundedRect(QRectF(-7.4, -13.6, 11.0, 8.6), 1.8, 1.8)
            remplir(moteur, degrade(0, -14, 0, -5, "#C2CADA", "#7E869E", "#4E566E"))
            for k in range(5):
                ligne(-6.6, -12.6 + 1.0 * k, -1.0, -12.6 + 1.0 * k, "#4E566E", 0.34)
            ovale(0.4, -8.2, 2.3, 2.3, "#E2E6F0")
            ovale(0.4, -8.2, 1.3, 1.3, "#8E96AA")
            trait(
                trace((-2.0, -5.4), (6, -3.2), (21, -4.8), ferme=False), "#8E96AA", 1.7
            )
            trait(
                trace((-2.0, -5.7), (6, -3.5), (21, -5.1), ferme=False), "#FFFFFF", 0.5
            )
            reservoir = trace(
                (-12.4, -17.0),
                (-13.0, -22.4, -6.4, -22.6),
                (0.4, -22.4, 2.6, -17.6),
                (-4.0, -14.4, -12.4, -17.0),
            )
            remplir(
                reservoir, degrade(0, -22.6, 0, -15, "#FF9E8E", "#E2323A", "#9E1E2E")
            )
            courbe(-10.8, -19.8, -6.4, -21.4, -1.4, -19.4, rgba("#FFFFFF", 210), 0.6)
            selle = trace(
                (1.6, -17.4),
                (4.0, -20.2, 10, -19.4),
                (23, -19.4),
                (23.6, -16.8),
                (8.0, -15.6),
                (1.6, -17.4),
            )
            remplir(selle, "#2A2430")
            trait(
                trace((-24.6, -13.2), (-20.0, -18.2, -12.4, -15.0), ferme=False),
                "#E2323A",
                1.6,
            )
            ovale(-14.4, -21.4, 2.5, 2.4, "#8E96AA")
            ovale(-15.0, -21.4, 1.9, 2.0, "#FFF6C2")
            halo(-17.0, -21.4, 5, 4.4, "#FFF6B2", 150)
            ligne(-12.2, -22.4, -9.4, -26.6, "#5E6276", 0.9)
            ligne(-10.6, -26.8, -6.0, -26.4, "#2A2430", 1.3)
            ligne(-9.8, -26.4, -11.4, -30.4, "#5E6276", 0.5)
            ovale(-11.8, -31.0, 1.8, 1.3, "#5E6276")
            ovale(-11.8, -31.0, 1.3, 0.9, "#C2E8F2")
            # Chargement
            grue_royale(27.0, -33.4, 0.95)
            regime(15.0, -27.0, 1.02, 8)
            regime(20.4, -29.0, 0.96, -4)
            regime(12.4, -12.4, 1.05, 6)
            regime(21.0, -13.0, 1.08, -4)
            for a in (
                ((8.6, -21.4), (18, -17.6), (31.4, -21.0)),
                ((9.4, -31.0), (19, -27.6), (30.4, -30.6)),
            ):
                trait(trace(a[0], (*a[1], *a[2]), ferme=False), "#2E5EB2", 0.7)
            pilote(5.0, -19.6)

    def plantes_avant():
        """Feuilles de bananier au premier plan."""
        for x, y, a, l in ((-2, 95, -62, 21), (-3, 96, -34, 17), (2, 97, -84, 15)):
            feuille(x, y, a, l, 3.5, "#5EAA46", "#C2E27E")

    def frise():
        """Triangles en escalier des paniers tressés."""
        remplir(rect(-1, 93.2, 102, 8), "#F6DCA2")
        for k in range(-1, 18):
            x = 6.2 * k
            for j in range(5):
                y = 93.9 + 1.22 * j
                for d, c in ((0.0, "#2A1E26"), (3.1, "#D2442E")):
                    w = 0.62 * (j + 0.5) if d == 0 else 0.62 * (4.5 - j)
                    remplir(rect(x + d - w + 1.5, y, 2 * w, 1.24), c)
            remplir(rect(x + 1.2, 96.9, 0.6, 1.3), "#FFC92E")
        for j in range(6):
            ligne(-1, 93.9 + 1.22 * j, 101, 93.9 + 1.22 * j, rgba("#8E5A2E", 110), 0.14)
        remplir(rect(-1, 92.9, 102, 0.8), "#2A1E26")

    def drapeau():
        """Six bandes et grue royale."""
        l, h = 18.9, 12.6
        with cadre_drapeau(l, h):
            for k in range(6):
                remplir(
                    rect(0, k * h / 6, l, h / 6 + 0.05),
                    ("#000000", "#FCDC04", "#D90000")[k % 3],
                )
            with repere(l / 2, h / 2, h / 6):
                ovale(0, 0, 0.94, 0.94, "#FFFFFF")
                trait(trace((0.04, 0.32), (0.06, 0.72), ferme=False), "#1A1418", 0.07)
                trait(
                    trace((0.04, 0.4), (-0.3, 0.42), (-0.32, 0.56), ferme=False),
                    "#1A1418",
                    0.06,
                )
                trait(
                    trace((-0.16, 0.78), (0.06, 0.7), (0.24, 0.76), ferme=False),
                    "#1A1418",
                    0.06,
                )
                remplir(
                    trace(
                        (0.02, -0.1),
                        (0.5, -0.12, 0.62, 0.3),
                        (0.5, 0.5, 0.36, 0.54),
                        (0.36, 0.2, 0.02, -0.1),
                    ),
                    "#D90000",
                )
                remplir(
                    trace(
                        (-0.24, -0.36),
                        (-0.4, 0.06, -0.1, 0.26),
                        (0.14, 0.42, 0.3, 0.38),
                        (0.34, 0.0, 0.06, -0.14),
                        (-0.12, -0.24, -0.02, -0.54),
                    ),
                    "#6E6E76",
                )
                trait(
                    trace((-0.04, -0.56), (-0.36, -0.2, -0.2, 0.12), ferme=False),
                    "#1A1418",
                    0.09,
                )
                ovale(-0.06, -0.62, 0.14, 0.14, "#1A1418")
                remplir(
                    trace((-0.16, -0.62), (-0.34, -0.56), (-0.16, -0.52)), "#1A1418"
                )
                remplir(
                    trace(
                        (-0.16, -0.72),
                        (-0.2, -0.88),
                        (0.0, -0.8),
                        (0.16, -0.88),
                        (0.1, -0.7),
                    ),
                    "#FCDC04",
                )
                ovale(-0.1, -0.46, 0.05, 0.1, "#D90000")
                ovale(0.02, -0.62, 0.05, 0.06, "#FFFFFF")

    # 1.5 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        rwenzori()
        savane()
        borne_equateur(8.4, 71.4, 0.98)
        figuier_fond()
        figuier()
        lionne(66.6, 16.6, 0.8)
        lion(35.4, 31.4, 0.92)
        feuillage_avant()
        boda_boda(38.6, 91.0, 0.9)
        plantes_avant()
        assombrir_bords("#3E2A1E", 80)
        frise()
        drapeau()
    finally:
        painter.restore()
