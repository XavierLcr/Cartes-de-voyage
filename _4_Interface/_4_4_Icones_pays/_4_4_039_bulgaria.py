################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.039 – Bulgarie                                                           #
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


def draw_bulgaria_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    En hiver, les koukeri bulgares, hommes déguisés en monstres à longs poils et couverts de
    cloches, dansent de village en village pour faire fuir les mauvais esprits. Fin mai, c'est la
    Vallée des roses, autour de Kazanlak, qui se cueille dès l'aube, avant la chaleur. Ici les deux
    se croisent : le monstre le plus effrayant du pays fond devant une rose tendue par une
    fillette. Au fond, le Grand Balkan, le monastère de Rila et ses arcades rayées. Frise de
    broderie bulgare.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (62.0, 28.0)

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

    # 1.2 -- L'aube sur la vallée des roses ------------------------------------

    def membre(points, largeurs, couleur):
        """Bras, patte ou tuyau, articulations arrondies."""
        p = ruban(lisser(points, 8), largeurs)
        for k, q in enumerate(points):
            r = largeurs[round(k * (len(largeurs) - 1) / (len(points) - 1))]
            p.addEllipse(QPointF(*q), r, r)
        p.setFillRule(Qt.FillRule.WindingFill)
        remplir(p, couleur)

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 60),
            degrade(0, 0, 0, 50, "#8E8EE2", "#D2A2E6", "#FFBED2", "#FFE6C6"),
        )
        halo(62, 28, 46, 34, "#FFF6E2", 220)
        ovale(62, 28, 6.4, 6.4, "#FFFFFA")
        alea = random.Random(6)
        nuage(41.0, 10.0, 8.0, 2.4, "#FFF6FA", "#FFE2E6", "#D2A6E2", alea, 14)
        nuage(86.0, 13.0, 9.0, 2.8, "#FFF6FA", "#FFE2E6", "#D2A6E2", alea, 16)
        montagne(
            [
                (-4, 40),
                (8, 30),
                (18, 24),
                (28, 31),
                (40, 27),
                (52, 36),
                (66, 32),
                (78, 24),
                (90, 28),
                (104, 34),
            ],
            52,
            "#B2A2E2",
            "#8E7ACA",
            alea,
            "#FFFFFF",
            0.32,
            0.8,
        )
        montagne(
            [(-4, 47), (10, 41), (26, 44), (44, 40), (60, 45), (80, 40), (104, 45)],
            56,
            "#8EA2C2",
            "#6E7EAE",
            alea,
        )
        brume(46, 9, "#FFE6EA", 200)

    def monastere():
        """Rila : arcades noir et blanc, étages de bois et coupoles."""
        ecru, noir, rouge = "#FFFAF0", "#4E4662", "#C2425E"
        # Tour de Hrelyo
        remplir(
            rect(92.0, 32.0, 6.4, 24), degrade(92, 0, 98.4, 0, "#F2DECE", "#D2AEAE")
        )
        for k in range(7):
            remplir(rect(92.0, 33.4 + 3.2 * k, 6.4, 0.7), "#B27A82")
        remplir(trace((91.2, 32.0), (95.2, 27.4), (99.2, 32.0)), rouge)
        remplir(
            trace((93.8, 41.0), (93.8, 37.6), (95.2, 36.0, 96.6, 37.6), (96.6, 41.0)),
            noir,
        )
        # Corps de logis : deux étages d'arcades sous un toit débordant
        remplir(rect(56.0, 40.4, 38.0, 15.6), degrade(56, 0, 94, 0, ecru, "#F2DEDA"))
        for y, h, n in ((41.2, 6.0, 13), (48.0, 8.0, 10)):
            pas = 38.0 / n
            for k in range(n):
                x = 56.0 + pas * (k + 0.5)
                r = 0.40 * pas
                baie = trace(
                    (x - r, y + h),
                    (x - r, y + 0.45 * h),
                    (x - r, y + 0.14 * h, x, y + 0.14 * h),
                    (x + r, y + 0.14 * h, x + r, y + 0.45 * h),
                    (x + r, y + h),
                )
                remplir(baie, degrade(0, y, 0, y + h, "#6E5A86", "#A27E9A"))
                for i in range(9):  # claveaux noirs et blancs
                    a, b = math.radians(180 + 20 * i), math.radians(200 + 20 * i)
                    claveau = [
                        (
                            x + q * r * math.cos(c),
                            y + (0.44 + 0.3 * q * math.sin(c)) * h,
                        )
                        for q, c in ((0.98, a), (0.98, b), (1.24, b), (1.24, a))
                    ]
                    remplir(trace(*claveau), noir if i % 2 == 0 else "#FFFFFF")
            ligne(56, y + h + 0.3, 94, y + h + 0.3, rouge, 0.6)
        remplir(
            trace((54.0, 40.8), (57.0, 37.0), (92.6, 37.0), (95.4, 40.8)),
            degrade(0, 37, 0, 41, "#E27A72", "#B24A5E"),
        )
        for k in range(5):
            remplir(rect(60.4 + 7.0 * k, 35.4, 1.4, 3.0), ecru)
        # Église : murs rayés rouge et blanc, coupoles
        remplir(rect(64.0, 46.0, 21.0, 11.0), "#FFFFFF")
        for k in range(5):
            remplir(rect(64.0, 47.0 + 2.1 * k, 21.0, 1.0), "#E26A72")
        for k in range(4):
            x = 66.8 + 5.1 * k
            remplir(
                trace(
                    (x - 1.9, 57),
                    (x - 1.9, 52.0),
                    (x - 1.9, 49.4, x, 49.4),
                    (x + 1.9, 49.4, x + 1.9, 52.0),
                    (x + 1.9, 57),
                ),
                noir,
            )
            remplir(
                trace(
                    (x - 1.4, 57),
                    (x - 1.4, 52.2),
                    (x - 1.4, 50.2, x, 50.2),
                    (x + 1.4, 50.2, x + 1.4, 52.2),
                    (x + 1.4, 57),
                ),
                "#FFD28E",
            )
        for x, y, e in ((67.6, 46.2, 0.8), (81.6, 46.2, 0.8), (74.6, 45.2, 1.35)):
            with repere(x, y, e):
                remplir(
                    rect(-2.4, -3.6, 4.8, 3.8),
                    degrade(-2.4, 0, 2.4, 0, "#FFFFFF", "#E2CED6"),
                )
                for d in (-1.5, 0, 1.5):
                    remplir(rect(d - 0.4, -3.0, 0.8, 2.2), noir)
                remplir(
                    trace((-2.9, -3.5), (-2.8, -6.6, 0, -7.2), (2.8, -6.6, 2.9, -3.5)),
                    degrade(-3, 0, 3, 0, "#A2AECE", "#6E7AA6"),
                )
                ligne(0, -7.0, 0, -9.4, "#FFD25E", 0.4)
                ligne(-0.8, -8.6, 0.8, -8.6, "#FFD25E", 0.4)

    def rose(x, y, r, c="#F2629A", sens=0):
        """Rose ouverte : pétales en spirale."""
        if not detail and r < 2:  # en miniature, deux taches suffisent
            ovale(x, y, 1.05 * r, 1.0 * r, c)
            ovale(x, y - 0.1 * r, 0.6 * r, 0.5 * r, mix(c, "#FFFFFF", 0.3))
            return
        with repere(x, y, r, sens):
            for k in range(5):
                a = math.radians(72 * k - 90)
                ovale(
                    0.52 * math.cos(a),
                    0.52 * math.sin(a),
                    0.62,
                    0.58,
                    mix(c, "#8E1E5E", 0.12 + 0.05 * (k % 2)),
                )
            for k in range(5):
                a = math.radians(72 * k - 54)
                ovale(
                    0.32 * math.cos(a),
                    0.32 * math.sin(a),
                    0.48,
                    0.44,
                    mix(c, "#FFFFFF", 0.2 + 0.1 * (k % 2)),
                )
            ovale(0, 0, 0.42, 0.4, mix(c, "#8E1E5E", 0.2))
            if detail or r > 2:
                courbe(-0.26, 0.04, 0, -0.34, 0.26, 0.02, mix(c, "#FFFFFF", 0.5), 0.13)
                courbe(-0.12, 0.14, 0.06, -0.06, 0.18, 0.2, mix(c, "#FFFFFF", 0.4), 0.1)

    def rosiers():
        """Rangs de rosiers qui filent vers le monastère."""
        remplir(
            rect(-1, 54.6, 102, 40),
            degrade(0, 54, 0, 93, "#B2D28E", "#7EB262", "#4E8E4E"),
        )
        alea = random.Random(11)
        fuite = (58.0, 48.0)
        for k in range(-9, 10):  # allées claires
            xb = 50 + 17 * k
            remplir(
                trace(
                    (fuite[0] + 0.12 * (xb - fuite[0]), 54.6),
                    (xb - 2.4, 94),
                    (xb + 2.4, 94),
                ),
                rgba("#F2D2A2", 120),
            )
        teintes = ("#F2629A", "#FF8EB6", "#E2427E", "#FFB2CE")
        for rang in range(11):
            t = (rang / 10) ** 1.5
            y = 56.2 + 34 * t
            e = 0.34 + 1.5 * t
            k = -int(60 / (4.4 * e)) - 1
            while k * 4.4 * e < 62:
                x = 50 + (k + 0.5 * (rang % 2)) * 4.4 * e + alea.uniform(-0.3, 0.3) * e
                k += 1
                if not -4 < x < 104:
                    continue
                ovale(x, y + 0.5 * e, 2.5 * e, 1.5 * e, mix("#6EA25E", "#2E6E46", t))
                ovale(
                    x - 0.3 * e,
                    y - 0.1 * e,
                    2.0 * e,
                    1.1 * e,
                    mix("#8EBE72", "#4E9652", t),
                )
                for _ in range(nombre(4) if rang < 6 else 4):
                    xa, ya = (
                        x + alea.uniform(-1.9, 1.9) * e,
                        y + alea.uniform(-1.1, 0.7) * e,
                    )
                    if rang < 6:
                        ovale(xa, ya, 0.5 * e, 0.44 * e, alea.choice(teintes))
                    else:
                        rose(
                            xa, ya, 0.84 * e, alea.choice(teintes), alea.uniform(0, 72)
                        )

    # 1.3 -- Le koukeri et la fillette -----------------------------------------

    def meches(points, l, w, couleurs, graine, n, tombe=0.0):
        """Rangée de longues mèches effilées qui pendent sous une ligne."""
        alea = random.Random(graine)
        axe = lisser(points, 12)
        lots = [QPainterPath() for _ in couleurs]
        for lot in lots:
            lot.setFillRule(Qt.FillRule.WindingFill)
        for k in range(n):
            x, y = axe[int((k + 0.5) / n * (len(axe) - 1))]
            lg, d = l * alea.uniform(0.75, 1.2), tombe * (
                2 * (k + 0.5) / n - 1
            ) + alea.uniform(-0.6, 0.6)
            x, y = x + alea.uniform(-0.4, 0.4) * w, y + alea.uniform(-0.12, 0.12) * l
            lots[k % len(lots)].addPath(
                trace(
                    (x - 0.3 * w, y - 0.1 * l),
                    (x - 1.5 * w, y + 0.45 * lg, x + d, y + lg),
                    (x + 1.3 * w + 0.6 * d, y + 0.4 * lg, x + 0.3 * w, y - 0.1 * l),
                )
            )
        for lot, c in zip(lots, couleurs):
            remplir(lot, c)

    def cloche(x, y, r, angle=0.0):
        """Grosse cloche de cuivre."""
        with repere(x, y, r, angle):
            ovale(0, 1.05, 0.26, 0.26, "#6E3A2E")
            remplir(
                trace(
                    (-0.42, -0.9),
                    (-0.5, -1.2, 0, -1.2),
                    (0.5, -1.2, 0.42, -0.9),
                    (0.6, 0.1, 1.0, 0.9),
                    (0, 1.16, -1.0, 0.9),
                    (-0.6, 0.1, -0.42, -0.9),
                ),
                degrade(-1, 0, 1, 0, "#B2662E", "#FFD27A", "#D28E3E", "#8E4A2A"),
            )
            courbe(-0.84, 0.56, 0, 0.8, 0.84, 0.56, "#8E4A2A", 0.12)

    def corps_poilu(tons, h, l, graine):
        """Manteau de longs poils, en étages de mèches, du bas vers le haut."""
        etages = 12
        remplir(
            trace(
                (-l, -1.6),
                (-1.04 * l, -0.5 * h, -0.66 * l, -0.9 * h),
                (-0.4 * l, -1.06 * h, 0, -1.06 * h),
                (0.4 * l, -1.06 * h, 0.66 * l, -0.9 * h),
                (1.04 * l, -0.5 * h, l, -1.6),
            ),
            degrade(-l, 0, l, 0, tons[0], tons[1], tons[1], tons[0]),
        )
        for k in range(etages):
            t = k / (etages - 1)
            y = -5.0 - (h - 5.6) * t
            demi = l * (1.0 - 0.42 * t**2.2)
            c = [mix(a, "#FFFFFF", 0.2 * t) for a in tons]
            meches(
                [(-demi, y + 1.4 + 2.4 * t), (0, y - 0.7), (demi, y + 1.4 + 2.4 * t)],
                6.4,
                0.62,
                (c[0], c[1], c[2], c[1], c[2]),
                graine + k,
                30,
                1.6,
            )

    def koukeri():
        """Géant à longs poils crème, penché vers la rose, les yeux clos. Origine aux pieds."""
        tons = ("#D2AA92", "#F2DCC2", "#FFF8EC")
        halo(0, 0.6, 20, 2.8, "#2E5E3E", 190)
        for x in (-6.4, 6.0):
            remplir(
                trace(
                    (x - 4.0, 0.6),
                    (x - 4.0, -2.6, x, -2.8),
                    (x + 5.0, -2.6, x + 5.4, 0.6),
                ),
                "#6E3A3E",
            )
        # Bras du fond, main sur le cœur ensuite
        corps_poilu(tons, 37.0, 14.6, 30)
        # Ceinture de cloches
        remplir(
            ruban(
                lisser([(-13.0, -18.4), (0, -16.4), (13.0, -18.4)], 8), (1.1, 1.2, 1.1)
            ),
            "#8E2E46",
        )
        for k, (x, r) in enumerate(
            ((-10.8, 2.7), (-4.2, 3.3), (3.2, 3.3), (10.2, 2.7))
        ):
            cloche(
                x,
                -13.6 + 0.04 * abs(x) - (0.8 if abs(x) > 8 else 0),
                r,
                (-6, 4, -4, 8)[k],
            )

    def masque():
        """Grand masque rouge à cornes ; origine au milieu du visage."""
        rouge, sombre, noir = "#E2344E", "#A21E46", "#3A2236"
        # Coiffe pointue de poils et de pompons
        remplir(
            trace((-8.0, -5.0), (-6.4, -18.0, 0.6, -25.6), (7.0, -18.0, 8.0, -5.0)),
            "#F2DCC2",
        )
        for k in range(7):
            y, d = -7.0 - 2.5 * k, 7.6 - 0.98 * k
            meches(
                [(-d, y), (0, y - 1.0), (d, y)],
                4.4,
                0.5,
                ("#F2DCC2", "#FFF8EC", "#E2C2AA"),
                60 + k,
                19,
                1.0,
            )
        for y, d, c in (
            (-9.6, 6.6, "#2E9EC2"),
            (-15.4, 4.6, "#FFC23E"),
            (-20.6, 2.4, "#E2427E"),
        ):
            n = max(3, int(d * 1.7))
            for i in range(n):
                u = 2 * i / (n - 1) - 1
                ovale(
                    d * u,
                    y - 0.9 * (1 - u * u),
                    0.86,
                    0.86,
                    mix(c, "#FFFFFF", 0.3 * (i % 2)),
                )
        ovale(0.6, -26.0, 2.0, 2.0, "#E2344E")
        ovale(0.0, -26.6, 0.7, 0.6, "#FF9EAE")
        # Cornes
        for s in (-1, 1):
            axe = lisser(
                [
                    (6.4 * s, -5.0),
                    (12.0 * s, -6.8),
                    (15.0 * s, -12.0),
                    (13.0 * s, -17.0),
                ],
                8,
            )
            remplir(
                ruban(axe, (2.1, 1.8, 1.2, 0.2)),
                degrade(6 * s, 0, 15 * s, 0, "#8E5A4E", "#FFE6C2"),
            )
            for i in (7, 11, 15, 19):
                (xa, ya), (xb, yb) = axe[i], axe[i + 1]
                d = math.hypot(xb - xa, yb - ya)
                w = 1.5 - 0.05 * i
                ligne(
                    xa - w * (yb - ya) / d,
                    ya + w * (xb - xa) / d,
                    xa + w * (yb - ya) / d,
                    ya - w * (xb - xa) / d,
                    "#A2725E",
                    0.34,
                )
        # Visage de bois peint
        face = trace(
            (-8.4, -3.4),
            (-8.4, -9.4, 0, -9.4),
            (8.4, -9.4, 8.4, -3.4),
            (8.6, 4.0, 5.0, 7.6),
            (0, 10.4, -5.0, 7.6),
            (-8.6, 4.0, -8.4, -3.4),
        )
        remplir(face, degrade(-8, 0, 8, 0, sombre, rouge, "#FF5E62"))
        for s in (-1, 1):  # joues peintes
            ovale(5.6 * s, 0.8, 1.9, 1.5, "#FF9EA6")
            for k in range(3):
                ovale(5.6 * s + (k - 1) * 1.0, 0.8, 0.26, 0.26, "#FFFFFF")
        for s in (-1, 1):  # yeux clos de bonheur
            ovale(3.5 * s, -3.0, 2.5, 2.3, "#FFF8EC")
            courbe(3.5 * s - 1.7, -3.0, 3.5 * s, -1.0, 3.5 * s + 1.7, -3.0, noir, 0.64)
            for d in (-1.2, 0, 1.2):
                ligne(
                    3.5 * s + d,
                    -2.2 + 0.2 * (d == 0),
                    3.5 * s + 1.4 * d,
                    -1.2 + 0.4 * (d == 0),
                    noir,
                    0.36,
                )
            remplir(
                trace(
                    (1.2 * s, -5.8),
                    (3.6 * s, -8.6, 6.8 * s, -7.2),
                    (4.0 * s, -6.8, 1.6 * s, -4.9),
                ),
                "#FFFFFF",
            )
        # Bouche pleine de crocs, tout sourire
        bouche = trace(
            (-5.2, 3.2), (0, 5.0, 5.2, 3.2), (4.6, 7.8, 0, 8.0), (-4.6, 7.8, -5.2, 3.2)
        )
        remplir(bouche, noir)
        with decoupe(bouche):
            for k in range(7):
                x = -4.5 + 1.5 * k
                remplir(
                    trace(
                        (x - 0.72, 2.0),
                        (x + 0.72, 2.0),
                        (x + 0.6, 5.0),
                        (x, 5.9),
                        (x - 0.6, 5.0),
                    ),
                    "#FFFFFF",
                )
            ovale(0, 8.4, 2.6, 1.6, "#FF7A8E")
        # Nez, le plus près possible de la rose
        remplir(
            trace(
                (-1.2, -3.0),
                (0, -3.6, 1.2, -3.0),
                (2.9, 1.0, 2.4, 2.0),
                (0, 3.6, -2.4, 2.0),
                (-2.9, 1.0, -1.2, -3.0),
            ),
            degrade(-2, 0, 3, 0, "#C22A46", "#FF7E72"),
        )
        for s in (-1, 1):
            ovale(1.1 * s, 2.1, 0.52, 0.34, noir)
        ovale(-0.4, -0.4, 0.5, 0.9, rgba("#FFFFFF", 150))
        # Barbe de laine
        meches(
            [(-7.2, 4.6), (-4.6, 8.0), (0, 9.4), (4.6, 8.0), (7.2, 4.6)],
            7.0,
            0.66,
            ("#FFFFFF", "#F2E2CE", "#FFFFFF"),
            90,
            26,
            1.6,
        )

    def fillette():
        """Costume bulgare, bras tendu avec sa rose. Origine aux pieds, hauteur 28, tournée vers la gauche."""
        peau, cheveux, rouge, noir = "#FFD2B2", "#6E3A2E", "#E2304A", "#3A2A46"
        halo(0, 0.5, 9, 1.7, "#2E5E3E", 180)
        for x in (-2.2, 2.0):
            remplir(rect(x - 1.1, -5.4, 2.2, 5.0), "#FFFFFF")
            for k in range(3):
                ligne(x - 1.1, -4.6 + 1.3 * k, x + 1.1, -4.6 + 1.3 * k, rouge, 0.34)
            remplir(
                trace(
                    (x - 2.4, 0.5),
                    (x - 2.4, -1.4, x - 0.2, -1.6),
                    (x + 1.4, -1.6, x + 1.4, 0.5),
                ),
                "#8E4A3A",
            )
        # Bras du fond : panier de roses
        membre([(3.0, -15.4), (6.2, -12.2), (6.8, -9.6)], (1.7, 1.6, 1.1), "#F2E6EE")
        # Jupe et tablier
        remplir(
            trace((-2.8, -11.6), (3.4, -11.6), (6.8, -4.4), (0.4, -3.6, -6.4, -4.4)),
            degrade(-6, 0, 7, 0, noir, "#5E4672"),
        )
        remplir(
            trace((-2.4, -11.4), (2.0, -11.4), (3.2, -4.6), (-0.6, -4.2, -4.2, -4.8)),
            rouge,
        )
        for k, c in enumerate(("#FFC23E", "#FFFFFF", "#2E9E7E", "#FFC23E")):
            ligne(
                -2.7 - 0.36 * k,
                -10.0 + 1.4 * k,
                2.3 + 0.24 * k,
                -10.0 + 1.4 * k,
                c,
                0.44,
            )
        remplir(
            trace((-2.9, -17.6), (3.2, -17.6), (3.6, -11.4), (-3.0, -11.4)), "#FFFFFF"
        )
        remplir(trace((-2.0, -17.4), (-0.6, -17.4), (-0.4, -11.4), (-2.8, -11.4)), noir)
        remplir(trace((1.4, -17.4), (2.8, -17.4), (3.5, -11.4), (1.0, -11.4)), noir)
        remplir(rect(-3.1, -12.2, 6.8, 1.3), "#FFC23E")
        # Tête de trois quarts, nez levé, tresses
        membre([(3.4, -20.6), (5.0, -16.4), (4.6, -12.6)], (1.2, 1.1, 0.8), cheveux)
        remplir(rect(-0.9, -19.0, 2.0, 2.4), "#F2B696")
        ovale(0.4, -22.8, 5.0, 5.0, cheveux)
        ovale(-0.5, -22.2, 4.4, 4.4, peau)
        remplir(
            trace(
                (-4.4, -24.2),
                (-3.4, -27.4, 0.6, -27.4),
                (4.6, -27.0, 4.6, -22.6),
                (2.6, -25.4, -4.4, -24.2),
            ),
            cheveux,
        )
        for x in (-2.7, 0.7):
            ovale(x, -22.4, 0.66, 0.86, noir)
            ovale(x - 0.2, -22.7, 0.24, 0.28, "#FFFFFF")
            ovale(x + (-0.7 if x < 0 else 1.0), -20.7, 0.8, 0.5, rgba("#FF6E7E", 150))
        ovale(-1.5, -21.3, 0.42, 0.32, "#F2A682")
        remplir(
            trace(
                (-2.4, -20.2),
                (-1.2, -19.9, 0.2, -20.2),
                (-0.2, -18.6, -1.2, -18.6),
                (-2.2, -18.7, -2.4, -20.2),
            ),
            "#C22A4E",
        )
        for k in range(7):  # couronne de roses
            u = k / 6
            rose(
                -4.4 + 9.0 * u,
                -25.0 - 2.7 * math.sin(math.pi * (0.1 + 0.8 * u)),
                1.15,
                ("#F2629A", "#FFFFFF", "#FF8EB6")[k % 3],
                20 * k,
            )
        # Bras tendu
        membre(
            [(-2.4, -16.0), (-6.0, -16.4), (-8.6, -18.8)], (1.8, 1.7, 1.2), "#FFFFFF"
        )
        ligne(-7.6, -19.6, -9.0, -17.8, rouge, 0.6)
        membre([(-8.6, -18.9), (-10.0, -20.2)], (0.8, 0.9), peau)

    def panier(x, y):
        with repere(x, y):
            alea = random.Random(5)
            anse = trace(
                (-3.8, 0), (-3.4, -7.2, 0, -7.2), (3.4, -7.2, 3.8, 0), ferme=False
            )
            trait(anse, "#A2623A", 0.7)
            for k in range(9):
                rose(
                    alea.uniform(-3.4, 3.4),
                    alea.uniform(-1.6, 0.2),
                    1.5,
                    alea.choice(("#F2629A", "#FF8EB6", "#FFB2CE")),
                    30 * k,
                )
            fond = trace((-4.4, 0), (4.4, 0), (3.4, 5.0), (0, 5.8, -3.4, 5.0))
            remplir(fond, degrade(-4, 0, 4, 0, "#A2623A", "#E2AE6E"))
            with decoupe(fond):
                for k in range(4):
                    for i in range(8):
                        ligne(
                            -4.6 + 1.2 * i + 0.6 * (k % 2),
                            0.9 + 1.4 * k,
                            -4.0 + 1.2 * i + 0.6 * (k % 2),
                            0.9 + 1.4 * k,
                            "#8E4A2E",
                            0.4,
                        )

    def bras_poilu(points, graine):
        """Manche à longs poils."""
        tons = ("#DEBEA6", "#F2DCC2", "#FFF8EC")
        membre(points, (3.2, 3.0, 2.2), tons[1])
        for k, d in enumerate((1.8, 0.0, -1.9)):
            meches([(x, y + d) for x, y in points], 4.4, 0.5, tons, graine + k, 21)

    def abeille(x, y, e, sens=1):
        with repere(x, y, e, -12, sens):
            for a in (-60, -100):
                plume(0, -0.8, a, 2.6, 0.9, rgba("#FFFFFF", 210))
            ovale(0, 0, 1.8, 1.25, "#FFC22E")
            for d in (-0.7, 0.4):
                ligne(d, -1.1, d, 1.1, "#4E2A3E", 0.5)
            ovale(1.7, -0.1, 0.75, 0.75, "#4E2A3E")

    def coeurs():
        """Petits cœurs qui montent : le monstre est conquis."""
        for x, y, e, a in (
            (25.4, 45.0, 1.0, -14),
            (20.4, 38.6, 1.35, 12),
            (17.0, 31.0, 0.9, -8),
        ):
            with repere(x, y, e, a):
                remplir(
                    trace(
                        (0, 1.9),
                        (-3.2, -0.4, -1.8, -1.7),
                        (-0.7, -2.3, 0, -0.9),
                        (0.7, -2.3, 1.8, -1.7),
                        (3.2, -0.4, 0, 1.9),
                    ),
                    "#F2427E",
                )
                ovale(-1.0, -0.9, 0.4, 0.3, "#FFC2D6")

    # 1.4 -- Frise et drapeau --------------------------------------------------

    def frise():
        """Broderie bulgare au point de croix : rosettes rouges, vertes et noires sur lin."""
        painter.fillRect(QRectF(-1, 92.9, 102, 8), QColor("#FFF8EC"))
        u = 0.5
        motif = (
            "......R......",
            ".....RRR.....",
            "..K.RRYRR.K..",
            ".KGRRYKYRRGK.",
            "KGRRYKRKYRRGK",
            ".KGRRYKYRRGK.",
            "..K.RRYRR.K..",
            ".....RRR.....",
            "......R......",
        )
        couleurs = {"R": "#D2203E", "K": "#3A2236", "Y": "#FFC23E", "G": "#2E8E5E"}
        lots = {c: QPainterPath() for c in couleurs}
        for k in range(-1, 15):
            for j, rang in enumerate(motif):
                for i, c in enumerate(rang):
                    if c in lots:
                        lots[c].addRect(
                            QRectF(7.4 * k + i * u, 94.4 + j * u, u + 0.02, u + 0.02)
                        )
            lots["R"].addRect(QRectF(7.4 * k + 6.7, 95.9, u, u))
            lots["R"].addRect(QRectF(7.4 * k + 6.7, 97.0, u, u))
        for c, p in lots.items():
            remplir(p, couleurs[c])
        for y in (93.7, 99.4):
            ligne(-1, y, 101, y, "#D2203E", 0.4)
        ligne(-1, 92.9, 101, 92.9, "#8E1E3E", 0.7)

    def drapeau():
        h = 12.6
        with cadre_drapeau(21.0, h):
            for k, c in enumerate(("#FFFFFF", "#00966E", "#D62612")):
                remplir(rect(-1, k * h / 3, 23, h / 3 + 0.02), c)

    # 1.5 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        monastere()
        rosiers()
        with repere(30.0, 90.4, 1.06):
            koukeri()
        with repere(38.4, 45.6, 1.0, 9):
            masque()
        bras_poilu([(18.0, 56.0), (13.6, 65.0), (22.0, 68.4)], 7)
        ovale(24.0, 68.6, 2.7, 2.5, "#C22A46")
        bras_poilu([(42.0, 58.0), (49.0, 64.6), (53.4, 61.0)], 9)
        ovale(54.4, 60.4, 2.5, 2.3, "#C22A46")
        with repere(72.0, 90.4, 1.16):
            fillette()
        ligne(60.4, 67.0, 54.0, 53.0, "#3E8E4E", 0.8)
        feuille(58.0, 61.8, 20, 3.6, 1.2, "#4EA25A", "#2E7E46")
        rose(53.4, 51.4, 4.2)
        panier(80.2, 85.6)
        ovale(80.1, 78.8, 1.3, 1.1, "#FFD2B2")
        coeurs()
        abeille(84.6, 57.6, 0.8, -1)
        abeille(91.0, 66.4, 0.9)
        assombrir_bords("#4E2A7E", 38)
        frise()
        drapeau()
    finally:
        painter.restore()
