################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.044 – Cameroun                                                           #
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


def draw_cameroon_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    Le Cameroun doit son nom à une crevette : vers 1472, des marins portugais, émerveillés par
    celles qui pullulaient dans l'estuaire du Wouri, le baptisèrent Rio dos Camarões, « rivière des
    crevettes ». Juste retour des choses : on couronne Sa Majesté la crevette, sur un trône de
    perles comme celui des rois bamouns. Deux grenouilles goliath, les plus grosses du monde,
    capables de déplacer des pierres de deux kilos, portent le palanquin ; un lion indomptable en
    maillot tient le parasol. Au fond, le mont Cameroun, l'aiguille de Rhumsiki et une grande case
    bamiléké. Frise en ndop, l'étoffe indigo.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (30.0, 22.0)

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

    def palmier(
        x,
        pied,
        hx,
        hy,
        e,
        graine,
        tons,
        tronc=("#5A3F3E", "#C98F6E"),
        jour="#E8C878",
        noix="#8A5A36",
    ):
        """Cocotier : stipe courbe annelé, palmes retombantes, noix."""
        axe = lisser([(x, pied), (x + (hx - x) * 0.25, (pied + hy) / 2), (hx, hy)], 9)
        remplir(ruban(axe, (0.75 * e, 0.42 * e)), tronc[0])
        remplir(ruban(axe, (0.75 * e, 0.42 * e), -1, -0.2), tronc[1])
        anneaux = QPainterPath()
        for px, py in axe[1::2]:
            anneaux.moveTo(px - 0.5 * e, py)
            anneaux.lineTo(px + 0.5 * e, py + 0.12)
        trait(anneaux, rgba(tronc[0], 170), 0.14)
        alea = random.Random(graine)
        for dx, dy in (
            (-7, 3.4),
            (-7.4, -1),
            (-4.4, -4.4),
            (0.4, -5.4),
            (4.8, -4.2),
            (7.6, -0.6),
            (6.6, 3.8),
            (-3, 5.2),
            (3.4, 5.6),
        ):
            nervure = trace(
                (hx, hy),
                (
                    hx + dx * e * 0.5,
                    hy + min(0, dy) * e - 2.8 * e,
                    hx + dx * e,
                    hy + dy * e,
                ),
                ferme=False,
            )
            couleur = alea.choice(tons)
            n = 15 if detail else 8
            folioles = (QPainterPath(), QPainterPath())
            for i in range(1, n):
                p = nervure.pointAtPercent(i / n)
                for s in (0, 1):
                    folioles[s].moveTo(p)
                    folioles[s].lineTo(
                        p.x() + (2 * s - 1) * 0.8 * e + dx * 0.08 * e,
                        p.y() + 2.1 * e * (1 - i / n * 0.45),
                    )
            trait(folioles[0], couleur, 0.36 * e)
            trait(folioles[1], mix(couleur, jour, 0.4), 0.36 * e)
            trait(nervure, mix(couleur, jour, 0.5), 0.26 * e)
        if noix:
            for ox, oy in ((-0.7, 0.6), (0.6, 0.8), (0, 1.3)):
                ovale(hx + ox * e, hy + oy * e, 0.62 * e, 0.68 * e, noix)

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

    # 1.2 -- Volcan, aiguille et grande case -----------------------------------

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
            QRectF(0, 0, 100, 64),
            degrade(0, 0, 0, 58, "#2E9EC6", "#8EDAD2", "#FFF2BE", "#FFD28E"),
        )
        rayons(30, 22, 16, 90, "#FFFFFF", 36)
        halo(30, 22, 30, 24, "#FFFBD2", 220)
        ovale(30, 22, 4.2, 4.2, "#FFFFF2")
        alea = random.Random(5)
        for x, y, l, h in (
            (78.0, 7.6, 10.0, 2.8),
            (8.0, 28.0, 9.0, 2.6),
            (96.0, 22.0, 8.0, 2.4),
        ):
            nuage(x, y, l, h, "#FFFFFF", "#FFF0D2", "#B2DEDA", alea, 16)

    def reliefs():
        alea = random.Random(9)
        montagne(
            [
                (-6, 52),
                (2, 44),
                (12, 34),
                (18, 31.0),
                (23, 32.0),
                (32, 38),
                (44, 48),
                (56, 56),
            ],
            62,
            "#7EB68E",
            "#3E7E7A",
            alea,
        )
        halo(19.6, 28.0, 5.0, 3.0, "#FFFFFF", 170)
        halo(23.6, 24.6, 6.4, 2.6, "#FFFFFF", 130)
        # Aiguille de Rhumsiki
        pic = trace(
            (60, 60),
            (64.0, 50.0),
            (66.0, 44.0),
            (67.4, 34.0),
            (68.8, 29.6),
            (70.2, 29.0),
            (71.2, 33.0),
            (72.4, 42.0),
            (75.0, 49.0),
            (80, 60),
        )
        remplir(pic, degrade(62, 0, 76, 0, "#E2B28E", "#B27E72", "#7E5262"))
        with decoupe(pic):
            for k in range(9):
                courbe(
                    69.6 + 0.2 * k,
                    28,
                    66 + 1.0 * k,
                    46,
                    60 + 2.4 * k,
                    62,
                    rgba("#5E3E52", 120),
                    0.3,
                )
        remplir(
            trace(
                (-3, 58),
                (14, 53.0, 30, 56.6),
                (52, 60.6, 70, 56.0),
                (88, 53.4, 104, 57.0),
                (104, 68),
                (-3, 68),
            ),
            degrade(0, 54, 0, 67, "#8ECE6E", "#3E9A5E"),
        )
        for _ in range(nombre(46)):
            x, y = alea.uniform(-1, 101), alea.uniform(57, 64)
            feuillu(x, y, 2.6, 1.6, "#2E7E52", "#5EB65E", "#C6E67A", alea, 0.8)
        palmier(3.4, 66.0, 1.6, 45.0, 0.7, 4, ("#1E6E4E", "#3EA25E", "#A6DE6E"))
        palmier(57.6, 64.0, 58.6, 46.0, 0.6, 7, ("#1E6E4E", "#3EA25E", "#A6DE6E"))

    def grande_case():
        """Case bamiléké : bambou, piliers sculptés, toits de paille coniques."""
        alea = random.Random(7)
        halo(90, 66.4, 15, 1.6, "#3E2A32", 150)
        remplir(
            rect(79.0, 47.4, 23.0, 19.0), degrade(79, 0, 102, 0, "#D2A26A", "#8E5E42")
        )
        for k in range(20):
            ligne(79.6 + 1.2 * k, 47.4, 79.6 + 1.2 * k, 66.4, rgba("#5E3A32", 110), 0.2)
        for y in (51.4, 57.6):  # treillis de losanges
            for k in range(9):
                remplir(
                    trace(
                        (80.4 + 2.7 * k, y - 1.3),
                        (81.7 + 2.7 * k, y),
                        (80.4 + 2.7 * k, y + 1.3),
                        (79.1 + 2.7 * k, y),
                    ),
                    ("#FFF0CE", "#7E2E2E")[k % 2],
                )
        remplir(rect(87.6, 54.0, 5.6, 12.4), "#3E1E2A")
        trait(rect(87.6, 54.0, 5.6, 12.4), "#FFE2AE", 0.6)
        for x in (80.4, 85.2, 95.6):  # piliers sculptés
            remplir(
                rect(x - 0.9, 47.0, 1.8, 19.4),
                degrade(x - 0.9, 0, x + 0.9, 0, "#A2623E", "#5E3230"),
            )
            for k in range(5):
                remplir(
                    trace(
                        (x, 48.4 + 3.6 * k),
                        (x + 0.8, 50.0 + 3.6 * k),
                        (x, 51.6 + 3.6 * k),
                        (x - 0.8, 50.0 + 3.6 * k),
                    ),
                    "#FFD27E",
                )
        for x, y, l, h in ((99.0, 47.0, 9.0, 18.0), (86.6, 48.6, 11.6, 26.0)):
            toit = trace(
                (x - l, y),
                (x - 0.66 * l, y - 0.6 * h, x, y - h),
                (x + 0.66 * l, y - 0.6 * h, x + l, y),
                (x, y + 2.8, x - l, y),
            )
            remplir(toit, degrade(x - l, 0, x + l, 0, "#F2CE8E", "#BE8E56", "#7E5644"))
            with decoupe(toit):
                for _ in range(nombre(70)):
                    u = alea.uniform(-1, 1)
                    courbe(
                        x,
                        y - h,
                        x + 0.6 * u * l,
                        y - 0.55 * h,
                        x + u * l,
                        y + 2.6,
                        rgba(alea.choice(("#FFF2C2", "#6E4636")), 120),
                        0.24,
                    )
            for k in range(24):
                u = -1 + 2 * k / 23
                ligne(
                    x + u * l,
                    y + 1.2 - 1.2 * u * u,
                    x + u * l,
                    y + 2.4 - 1.2 * u * u + alea.uniform(0, 0.8),
                    "#A2703E",
                    0.5,
                )

    def sol():
        remplir(
            trace(
                (-3, 66),
                (30, 63.6, 60, 64.6),
                (84, 65.2, 104, 64.8),
                (104, 96),
                (-3, 96),
            ),
            degrade(0, 64, 0, 86, "#E28E5E", "#C2603E", "#9E4636"),
        )
        alea = random.Random(3)
        for _ in range(nombre(130)):
            ovale(
                alea.uniform(-1, 101),
                alea.uniform(66, 87),
                alea.uniform(0.2, 0.9),
                alea.uniform(0.08, 0.2),
                rgba(alea.choice(("#FFC68E", "#6E2E2E")), 110),
            )
        # Le Wouri
        remplir(
            trace(
                (-3, 87.4),
                (20, 85.4, 46, 87.0),
                (74, 88.8, 104, 85.8),
                (104, 96),
                (-3, 96),
            ),
            degrade(0, 86, 0, 93, "#4ECEC6", "#1E8E9E"),
        )
        trait(
            trace((-3, 87.4), (20, 85.4, 46, 87.0), (74, 88.8, 104, 85.8), ferme=False),
            "#FFFFFF",
            0.6,
        )
        vagues(88, 93, ("#FFFFFF", "#8EEEE2"), alea, 40)

    # 1.3 -- Sa Majesté la crevette --------------------------------------------

    def parasol():
        """Parasol d'apparat, rayé et frangé."""
        with repere(49.0, 14.0, 1.0, 9):
            toile = trace(
                (-17.0, 4.0),
                (-14.0, -6.0, 0, -7.0),
                (14.0, -6.0, 17.0, 4.0),
                (0, 6.6, -17.0, 4.0),
            )
            with decoupe(toile):
                for k in range(8):
                    a, b = -17.0 + 4.25 * k, -12.75 + 4.25 * k
                    remplir(
                        trace(
                            (0, -7.4),
                            (0.8 * a, -4.0, a, 7),
                            (b, 7),
                            (0.8 * b, -4.0, 0, -7.4),
                        ),
                        ("#1E8E5E", "#FFD23E", "#E2303E", "#FFD23E")[k % 4],
                    )
                halo(-6, -3, 8, 4, "#FFFFFF", 110)
            for k in range(23):
                x = -16.6 + 1.51 * k
                y = 4.0 + 1.3 * (1 - (x / 17.0) ** 2)
                ligne(x, y - 0.8, x, y + 1.4, "#FFF2CE" if k % 2 else "#E2303E", 0.6)
            ovale(0, -7.6, 1.3, 1.2, "#FFD23E")

    def manche():
        """Hampe du parasol, tenue par le lion."""
        ligne(19.4, 61.4, 47.2, 19.0, "#7E4E32", 1.0)
        ligne(19.2, 61.0, 47.0, 18.6, "#E2B26E", 0.3)

    def trone():
        """Trône perlé des rois bamouns : dossier à deux gardiens, cauris."""
        dos = trace(
            (37.6, 60.0),
            (37.0, 40.0, 39.0, 34.0),
            (42.0, 29.6, 51.0, 29.4),
            (60.0, 29.6, 63.0, 34.0),
            (65.0, 40.0, 64.4, 60.0),
        )
        remplir(dos, degrade(37, 0, 65, 0, "#2E5EC2", "#1E3E9E", "#16286E"))
        with decoupe(dos):
            for j in range(9):
                for k in range(8):
                    x, y = 37.4 + 3.9 * k + 1.95 * (j % 2), 31.4 + 3.5 * j
                    remplir(
                        trace((x, y - 1.4), (x + 1.5, y), (x, y + 1.4), (x - 1.5, y)),
                        ("#E2404E", "#FFC62E", "#FFFFFF")[(j + k) % 3],
                    )
                    remplir(
                        trace((x, y - 0.6), (x + 0.6, y), (x, y + 0.6), (x - 0.6, y)),
                        "#1E3E9E",
                    )
        trait(dos, "#FFF6E2", 0.9)
        for k in range(17):  # cauris
            q = dos.pointAtPercent(0.02 + 0.72 * k / 16)
            ovale(q.x(), q.y(), 0.8, 0.8, "#FFF6E2")
            ovale(q.x(), q.y(), 0.24, 0.5, "#8E6E5E")
        remplir(
            trace((35.4, 58.0), (66.6, 58.0), (65.2, 67.4), (36.8, 67.4)),
            degrade(0, 58, 0, 67, "#F2404E", "#A21E3E"),
        )
        for k in range(9):
            x = 38.0 + 3.25 * k
            remplir(
                trace((x, 60.0), (x + 1.5, 62.8), (x, 65.6), (x - 1.5, 62.8)), "#FFD23E"
            )
            remplir(
                trace((x, 61.4), (x + 0.8, 62.8), (x, 64.2), (x - 0.8, 62.8)), "#1E3E9E"
            )
        ligne(35.2, 58.0, 66.8, 58.0, "#FFF6E2", 1.0)

    def crevette():
        """Couronnée, cape de ndop, sceptre à l'étoile."""
        cape = trace(
            (47.6, 37.0),
            (39.0, 44.0, 40.0, 64.6),
            (47.0, 68.0, 56.0, 64.8),
            (56.0, 48.0, 57.0, 38.0),
        )
        remplir(cape, degrade(40, 0, 57, 0, "#1E2A6E", "#2E46A2"))
        with decoupe(cape):
            for j in range(8):
                for k in range(6):
                    x, y = 39.6 + 3.2 * k + 1.6 * (j % 2), 39.0 + 3.6 * j
                    trait(
                        trace((x - 1.0, y), (x, y - 1.0), (x + 1.0, y), (x, y + 1.0)),
                        "#FFFFFF",
                        0.26,
                    )
        trait(cape, "#FFFFFF", 0.4)
        # Longues antennes
        for a, b, c, d in ((63.0, 14.0, 84.0, 26.0), (60.0, 20.0, 80.0, 40.0)):
            trait(trace((58.0, 33.0), (a + 4.0, b, c, d), ferme=False), "#FF9E8E", 0.6)
        # Corps annelé, queue en éventail
        axe = lisser(
            [
                (54.0, 37.6),
                (50.4, 43.0),
                (49.4, 50.0),
                (52.4, 56.4),
                (58.0, 59.0),
                (63.4, 57.4),
            ],
            10,
        )
        for a, w in ((-66, 1.7), (-40, 2.0), (-12, 2.0), (14, 1.7)):
            plume(63.0, 57.2, a, 8.0, w, "#FF7E6E", "#C2404E")
        larg = (5.6, 6.2, 6.0, 5.0, 3.8, 2.3)
        corps = ruban(axe, larg)
        remplir(corps, degrade(44, 0, 64, 0, "#FFB29E", "#FF7E6E", "#E2525E"))
        with decoupe(corps):
            for i in range(17, len(axe) - 1, 6):
                (xa, ya), (xb, yb) = axe[i - 1], axe[i + 1]
                d = math.hypot(xb - xa, yb - ya) or 1
                nx, ny = -(yb - ya) / d, (xb - xa) / d
                x, y = axe[i]
                courbe(
                    x - 7 * nx,
                    y - 7 * ny,
                    x + 2.6 * (xb - xa) / d,
                    y + 2.6 * (yb - ya) / d,
                    x + 7 * nx,
                    y + 7 * ny,
                    "#C23E4E",
                    0.5,
                )
                courbe(
                    x - 7 * nx + 0.6,
                    y - 7 * ny + 0.8,
                    x + 2.6 * (xb - xa) / d + 0.4,
                    y + 2.6 * (yb - ya) / d + 0.8,
                    x + 7 * nx,
                    y + 7 * ny + 0.8,
                    rgba("#FFFFFF", 130),
                    0.4,
                )
        for k in range(4):  # pattes nageuses
            x, y = 55.6 + 0.4 * k, 45.4 + 2.7 * k
            courbe(x, y, x + 2.4, y + 0.2, x + 3.0, y + 2.6, "#FF8E7E", 0.9)
        # Tête et rostre
        tete = trace(
            (46.6, 39.0),
            (44.6, 31.0, 51.0, 27.0),
            (57.0, 24.4, 61.6, 28.0),
            (66.0, 27.4, 69.6, 24.6),
            (67.6, 30.4, 63.6, 32.4),
            (64.0, 37.0, 60.0, 40.4),
            (53.0, 45.0, 46.6, 39.0),
        )
        remplir(tete, radial(53, 30, 16, "#FFD2BE", "#FF9282", "#E2525E"))
        for k in range(3):
            remplir(
                trace(
                    (62.8 + 1.8 * k, 27.8 - 0.8 * k),
                    (63.6 + 1.8 * k, 25.8 - 0.9 * k),
                    (64.4 + 1.8 * k, 27.2 - 0.9 * k),
                ),
                "#FF9282",
            )
        for x, y in ((55.0, 32.6), (60.6, 32.2)):
            ovale(x, y, 2.5, 2.7, "#FFFFFF")
            ovale(x + 0.5, y + 0.1, 1.4, 1.7, "#2A1426")
            ovale(x + 0.9, y - 0.6, 0.5, 0.56, "#FFFFFF")
        ovale(51.6, 36.4, 1.4, 0.9, rgba("#FF4E6E", 130))
        remplir(
            trace(
                (55.0, 36.8),
                (58.0, 38.4, 61.0, 36.4),
                (60.0, 40.2, 57.4, 40.0),
                (55.4, 39.6, 55.0, 36.8),
            ),
            "#7E1A36",
        )
        ovale(57.8, 39.2, 1.2, 0.6, "#FF8E9E")
        # Collier, couronne, sceptre
        for k in range(6):
            ovale(
                48.0 + 1.9 * k,
                42.4 + 1.1 * math.sin(math.pi * k / 5),
                0.9,
                0.9,
                ("#FFD23E", "#2E5EC2")[k % 2],
            )
        with repere(53.4, 26.6, 1.0, -14):
            remplir(
                trace(
                    (-5.0, 0.6),
                    (-5.8, -6.4),
                    (-2.8, -3.4),
                    (0, -8.0),
                    (2.8, -3.4),
                    (5.8, -6.4),
                    (5.0, 0.6),
                    (0, 1.8, -5.0, 0.6),
                ),
                degrade(0, -8, 0, 1, "#FFEE8E", "#F2AE2E"),
            )
            for x, y in ((-5.8, -6.6), (0, -8.2), (5.8, -6.6)):
                ovale(x, y, 0.9, 0.9, "#E2303E")
            for k in (-1, 0, 1):
                ovale(3.0 * k, -1.0, 0.7, 0.8, ("#1E8E5E", "#E2303E", "#2E5EC2")[k + 1])
        ligne(68.0, 62.0, 70.6, 40.0, "#F2AE2E", 0.9)
        remplir(etoile(70.8, 37.6, 3.0), "#FFD23E")
        membre([(58.6, 42.6), (64.0, 45.4), (69.8, 47.0)], (1.3, 1.0, 0.8), "#FF8E7E")
        membre([(59.0, 46.0), (64.0, 49.4), (69.4, 50.0)], (1.2, 0.9, 0.7), "#F2706A")

    # 1.4 -- Les porteurs et le lion -------------------------------------------

    def palanquin():
        halo(51, 88.0, 40, 2.0, "#5E1E2A", 120)
        remplir(
            rect(17.6, 67.2, 72.0, 2.0), degrade(0, 67, 0, 69.2, "#C2824E", "#7E4632")
        )
        remplir(
            rect(33.6, 65.8, 34.8, 2.4), degrade(0, 65.8, 0, 68.2, "#FFD27E", "#C28A3E")
        )
        for k in range(12):
            x = 35.0 + 2.9 * k
            remplir(
                trace((x - 1.45, 69.2), (x + 1.45, 69.2), (x, 72.6)),
                ("#1E8E5E", "#E2303E", "#FFD23E")[k % 3],
            )
            ovale(x, 72.8, 0.44, 0.44, "#FFF6E2")

    def goliath(x, y, sens):
        """Grenouille géante debout, le brancard sur l'épaule."""
        vert, fonce, ventre = "#7E8E46", "#4E5E3A", "#E2D28E"
        with repere(x, y, 1.0, 0, sens):
            for s in (-1, 1):  # cuisses et palmes
                membre(
                    [(3.0 * s, -5.4), (7.6 * s, -5.0), (5.0 * s, -0.6)],
                    (3.8, 3.0, 1.4),
                    fonce if s < 0 else "#66763E",
                )
                for k in (-1, 0, 1):
                    plume(
                        5.0 * s,
                        -0.4,
                        (4 if s > 0 else 176) + 16 * k,
                        4.6,
                        0.9,
                        "#66763E",
                    )
            remplir(
                trace(
                    (-7.0, -5.0),
                    (-8.6, -13.0, -4.8, -17.6),
                    (0, -19.6, 4.8, -17.6),
                    (8.6, -13.0, 7.0, -5.0),
                    (0, -0.6, -7.0, -5.0),
                ),
                degrade(-8, 0, 8, 0, "#A2AE5A", vert, fonce),
            )
            remplir(
                trace(
                    (-4.6, -5.0),
                    (-5.6, -12.0, -3.0, -15.0),
                    (0, -16.2, 3.0, -15.0),
                    (5.6, -12.0, 4.6, -5.0),
                    (0, -2.2, -4.6, -5.0),
                ),
                ventre,
            )
            # Tête large
            remplir(
                trace(
                    (-8.4, -20.0),
                    (-8.0, -26.4, 0, -26.6),
                    (8.0, -26.4, 8.4, -20.0),
                    (6.0, -15.0, 0, -15.0),
                    (-6.0, -15.0, -8.4, -20.0),
                ),
                radial(-2, -25, 13, "#B2BE62", vert, fonce),
            )
            courbe(-7.4, -19.6, 0, -16.2, 7.4, -19.6, "#2E2A26", 0.6)
            for s in (-1, 1):
                ovale(4.6 * s, -25.6, 2.9, 2.9, "#8E9E4E")
                ovale(4.6 * s, -25.8, 2.2, 2.3, "#FFE27E")
                ovale(4.6 * s, -25.6, 1.5, 0.95, "#1E1620")
                ovale(4.6 * s + 0.6, -26.2, 0.44, 0.4, "#FFFFFF")
                ovale(1.0 * s, -22.4, 0.3, 0.24, "#2E2A26")
            alea = random.Random(6)
            for _ in range(22):
                a, d = alea.uniform(0, 6.28), alea.uniform(0.5, 1)
                ovale(
                    6.6 * d * math.cos(a),
                    -21.6 + 2.6 * d * math.sin(a),
                    0.4,
                    0.3,
                    rgba(fonce, 170),
                )
            for u, v in ((-9.6, -24.0), (9.8, -23.0)):  # gouttes d'effort
                remplir(
                    trace(
                        (u, v - 1.4), (u + 1.0, v, u, v + 0.8), (u - 1.0, v, u, v - 1.4)
                    ),
                    "#8EE2F2",
                )
            # Coiffe de plumes bamiléké
            for k in range(13):
                plume(
                    0.34 * (k - 6),
                    -26.6,
                    -148 + 9.7 * k,
                    6.6,
                    1.1,
                    ("#F23E5E", "#FF7E8E")[k % 2],
                )
            for k in range(9):
                plume(
                    0.4 * (k - 4),
                    -26.4,
                    -138 + 12 * k,
                    4.2,
                    0.9,
                    ("#FFC62E", "#FFE27E")[k % 2],
                )
            for k in range(-2, 3):
                ovale(
                    1.0 * k,
                    -26.3 + 0.12 * k * k,
                    0.56,
                    0.56,
                    "#2E5EC2" if k % 2 else "#FFF6E2",
                )

    def bras_goliath(x, y, sens):
        with repere(x, y, 1.0, 0, sens):
            for s in (-1, 1):
                membre(
                    [(6.2 * s, -10.6), (10.0 * s, -11.4), (7.0 * s, -15.2)],
                    (2.4, 1.8, 1.2),
                    "#7E8E46" if s < 0 else "#66763E",
                )
                for k in (-1, 0, 1):
                    ligne(7.0 * s, -15.2, 7.0 * s + 1.0 * k, -16.6, "#8E9E4E", 0.7)

    def lion():
        """Lion indomptable : maillot vert, short rouge, chaussettes jaunes."""
        with repere(11.2, 88.4):
            halo(0, 0.2, 9, 1.3, "#5E1E2A", 170)
            queue = lisser(
                [(-3.0, -15.0), (-9.0, -13.0), (-11.0, -20.0), (-8.6, -25.0)], 8
            )
            remplir(ruban(queue, (0.9, 0.8, 0.6)), "#E2A24E")
            ovale(-8.4, -26.0, 1.5, 2.0, "#8E4626")
            membre(
                [(-2.2, -14.0), (-4.4, -7.4), (-3.4, -1.6)], (2.8, 2.2, 1.6), "#E2A24E"
            )
            membre([(-4.2, -6.4), (-3.4, -2.0)], (2.2, 1.9), "#FFD23E")
            membre([(2.4, -14.0), (6.6, -9.8), (3.8, -4.6)], (2.8, 2.3, 1.6), "#F2B65E")
            membre([(6.0, -8.8), (3.9, -4.8)], (2.2, 1.9), "#FFD23E")
            remplir(
                trace((-6.0, -1.8), (-2.0, -2.6), (-1.0, 0.4), (-6.4, 0.4)), "#2E2A3E"
            )
            remplir(
                trace((1.4, -4.6), (5.4, -3.4), (4.8, -0.8), (0.0, -2.8)), "#2E2A3E"
            )
            remplir(
                trace(
                    (-5.2, -17.6),
                    (5.0, -17.6),
                    (7.0, -11.4),
                    (1.6, -9.4),
                    (0.0, -12.0),
                    (-1.6, -9.0),
                    (-6.4, -9.8),
                ),
                degrade(0, -18, 0, -9, "#F2404E", "#C21E36"),
            )
            maillot = trace(
                (-5.4, -16.4),
                (-6.0, -24.0, -4.6, -29.6),
                (4.6, -29.6),
                (6.0, -24.0, 5.2, -16.4),
                (0, -15.2, -5.4, -16.4),
            )
            remplir(maillot, degrade(-5, 0, 5, 0, "#2EAE72", "#1E8E5E", "#146E4E"))
            remplir(etoile(0, -21.6, 2.4), "#FFD23E")
            membre(
                [(-4.8, -27.6), (-8.2, -23.0), (-4.6, -18.6)],
                (2.0, 1.6, 1.3),
                "#E2A24E",
            )
            membre([(-4.8, -27.6), (-7.0, -24.8)], (2.3, 2.1), "#1E8E5E")
            membre(
                [(4.8, -27.6), (9.4, -24.6), (8.6, -29.4)], (2.0, 1.6, 1.5), "#F2B65E"
            )
            membre([(4.8, -27.6), (7.8, -25.8)], (2.3, 2.1), "#146E4E")
            # Crinière et tête
            for rayon, n, w, c1, c2 in (
                (10.0, 20, 2.2, "#7E3A22", "#9E4E2A"),
                (8.4, 18, 2.0, "#B2622E", "#CE7E36"),
                (6.6, 16, 1.6, "#E29A42", "#F2B24E"),
            ):
                for k in range(n):
                    plume(
                        0,
                        -36.0,
                        360 * k / n + 9 * (rayon < 9),
                        rayon,
                        w,
                        (c1, c2)[k % 2],
                    )
            for s in (-1, 1):
                ovale(4.6 * s, -41.4, 1.9, 1.9, "#E2A24E")
                ovale(4.6 * s, -41.2, 1.1, 1.1, "#8E4632")
            remplir(
                trace(
                    (-5.0, -37.4),
                    (-5.0, -42.4, 0, -42.4),
                    (5.0, -42.4, 5.0, -37.4),
                    (4.6, -31.4, 0, -30.8),
                    (-4.6, -31.4, -5.0, -37.4),
                ),
                radial(-1, -40, 9, "#FFDE9E", "#F2B65E", "#D2924A"),
            )
            for s in (-1, 1):
                ovale(1.4 * s, -34.4, 1.9, 1.6, "#FFF2D6")
                ovale(2.2 * s, -38.0, 1.35, 1.5, "#FFFFFF")
                ovale(2.2 * s + 0.4, -38.1, 0.72, 0.95, "#1E1220")
                ovale(2.2 * s + 0.66, -38.6, 0.24, 0.28, "#FFFFFF")
                courbe(
                    2.2 * s - 1.3,
                    -40.0,
                    2.2 * s,
                    -41.2,
                    2.2 * s + 1.3,
                    -40.0,
                    "#8E4626",
                    0.5,
                )
            remplir(
                trace(
                    (-1.8, -33.6),
                    (0, -32.8, 1.8, -33.6),
                    (1.4, -30.6, 0, -30.6),
                    (-1.4, -30.6, -1.8, -33.6),
                ),
                "#8E1E36",
            )
            remplir(
                trace(
                    (-1.4, -36.4),
                    (1.4, -36.4),
                    (0.4, -34.8, 0, -34.6),
                    (-0.4, -34.8, -1.4, -36.4),
                ),
                "#5E2A2A",
            )

    def ballon(x, y, r_):
        ovale(
            x,
            y,
            r_,
            r_,
            radial(
                x - 0.3 * r_, y - 0.4 * r_, 1.7 * r_, "#FFFFFF", "#F2F2F6", "#B2B6C6"
            ),
        )
        remplir(etoile(x, y, 0.5 * r_, 0.8, 5), "#1E1E2E")
        for k in range(5):
            a = math.radians(-90 + 72 * k)
            ligne(
                x + 0.5 * r_ * math.cos(a),
                y + 0.5 * r_ * math.sin(a),
                x + 0.94 * r_ * math.cos(a),
                y + 0.94 * r_ * math.sin(a),
                "#1E1E2E",
                0.1 * r_,
            )

    def supportrices():
        """Crevettes du Wouri venues acclamer leur reine."""
        for k, x in enumerate((41.0, 50.0, 60.0, 69.0, 92.4)):
            with repere(x, 90.4 + 0.6 * (k % 2), 0.9, 0, 1 if k % 2 else -1):
                trait(
                    trace((1.0, -4.6), (4.6, -7.6, 6.4, -4.6), ferme=False),
                    "#FF9E8E",
                    0.3,
                )
                remplir(
                    ruban(
                        lisser([(0.4, -4.0), (-0.8, -1.8), (-0.4, 1.4)], 8),
                        (1.8, 1.9, 1.5),
                    ),
                    "#FF8E7E",
                )
                for y in (-1.4, 0.2):
                    courbe(-2.6, y, -0.6, y + 0.8, 1.2, y, "#D2505E", 0.3)
                remplir(
                    trace(
                        (-1.4, -4.0),
                        (-1.0, -6.4, 1.2, -6.0),
                        (3.6, -6.0),
                        (2.6, -3.6, 0.4, -2.8),
                        (-1.2, -2.8, -1.4, -4.0),
                    ),
                    "#FF9E8E",
                )
                ovale(1.0, -4.8, 0.72, 0.8, "#FFFFFF")
                ovale(1.2, -4.8, 0.36, 0.46, "#1E1220")
                ligne(0.6, -1.4, 3.4, -4.0, "#FF8E7E", 0.5)
                ligne(3.4, -2.6, 3.4, -11.8, "#7E4E32", 0.3)
            trait(
                trace((x - 2.4, 91.6), (x, 92.6, x + 2.4, 91.6), ferme=False),
                "#FFFFFF",
                0.4,
            )
            u, v = x + (3.1 if k % 2 else -3.1), 79.8 + 0.6 * (k % 2)
            for j, c in enumerate(("#007A5E", "#CE1126", "#FCD116")):
                remplir(rect(u + 1.3 * j, v, 1.32, 2.7), c)
            remplir(etoile(u + 1.95, v + 1.35, 0.5), "#FCD116")

    # 1.5 -- Frise et drapeau --------------------------------------------------

    def frise():
        """Ndop : réserves blanches sur indigo."""
        painter.fillRect(QRectF(-1, 92.9, 102, 8), QColor("#1E2A6E"))
        for k in range(9):
            x = 12.6 * k
            for q in (2.9, 1.9, 0.9):
                trait(
                    trace(
                        (x, 96.7 - q),
                        (x + 1.3 * q, 96.7),
                        (x, 96.7 + q),
                        (x - 1.3 * q, 96.7),
                    ),
                    "#FFFFFF",
                    0.4,
                )
            u = x + 6.3
            for s in (-1, 1):
                remplir(
                    trace(
                        (u, 96.7), (u - 1.6, 96.7 + 2.8 * s), (u + 1.6, 96.7 + 2.8 * s)
                    ),
                    "#FFFFFF",
                )
                remplir(
                    trace(
                        (u, 96.7 + 0.9 * s),
                        (u - 0.9, 96.7 + 2.5 * s),
                        (u + 0.9, 96.7 + 2.5 * s),
                    ),
                    "#1E2A6E",
                )
                for w in (-1.7, 1.7):
                    ovale(u + 1.7 * s, 96.7 + 0.4 * w, 0.3, 0.3, "#FFFFFF")
        ligne(-1, 92.9, 101, 92.9, "#E2303E", 0.7)

    def drapeau():
        h = 12.4
        l = 1.5 * h
        with cadre_drapeau(l, h):
            for k, c in enumerate(("#007A5E", "#CE1126", "#FCD116")):
                remplir(rect(k * l / 3, 0, l / 3 + 0.02, h), c)
            remplir(etoile(l / 2, h / 2 + 0.2, 1.75), "#FCD116")

    # 1.6 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        reliefs()
        grande_case()
        sol()
        trone()
        crevette()
        goliath(30.2, 83.6, 1)
        goliath(78.6, 84.0, -1)
        palanquin()
        bras_goliath(30.2, 83.6, 1)
        bras_goliath(78.6, 84.0, -1)
        manche()
        parasol()
        lion()
        ballon(21.6, 86.6, 2.3)
        supportrices()
        assombrir_bords("#3E1E3E", 40)
        frise()
        drapeau()
    finally:
        painter.restore()
