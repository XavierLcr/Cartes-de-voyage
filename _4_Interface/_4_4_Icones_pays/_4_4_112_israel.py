################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.112 – Israël                                                             #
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


def draw_israel_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    La mer Morte est si salée qu'on y flotte assis, journal en main, à plus de 400 m sous
    le niveau de la mer, entre des champignons de sel blanc. Un bouquetin de Nubie et une
    huppe fasciée, l'oiseau national, profitent du lever du soleil ; derrière se dressent
    le plateau de Massada et la cascade d'Ein Gedi ; la frise imite une mosaïque antique.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (43.0, 25.0)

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

    # 1.2 -- Aube, montagnes et Massada ----------------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 50),
            degrade(0, 0, 0, 44, "#2E4EB8", "#7E6ED2", "#E88EC2", "#FFB28E", "#FFE8A2"),
        )
        halo(*SOLEIL, 48, 32, "#FFE27E", 235)
        rayons(*SOLEIL, 32, 120, "#FFF6C8", 62)
        ovale(*SOLEIL, 5.4, 5.4, "#FFFBE2")
        alea = random.Random(430)
        for x, y, l, h in ((70, 9, 11, 1.5), (34, 7, 7, 1.0), (84, 19, 8, 1.1)):
            nuage(x, y, l, h, "#FFD2B2", "#FFA2A8", "#A872C2", alea, 26)
        volee(((57, 14, 0.7), (60.6, 11.8, 0.6), (54.4, 11.0, 0.5)), "#7E4E92")

    def moab():
        """L'autre rive, encore dans l'ombre."""
        alea = random.Random(31)
        montagne(
            [
                (20, 40),
                (30, 36.4),
                (40, 38.0),
                (50, 35.0),
                (62, 37.4),
                (74, 34.0),
                (86, 36.4),
                (104, 33.4),
            ],
            49,
            "#C88EC8",
            "#9E6EBE",
            alea,
            limite=0,
        )
        montagne(
            [(20, 44), (34, 41.6), (48, 43.0), (60, 40.4), (76, 42.4), (104, 40.0)],
            49,
            "#A86EB2",
            "#7E52A2",
            alea,
            limite=0,
        )
        brume(46.6, 2.4, "#FFE2C2", 170)

    def massada():
        alea = random.Random(73)
        table = trace(
            (-2, 56),
            (-2, 25.6),
            (6, 25.0, 14, 25.8),
            (22, 25.0, 28.6, 26.2),
            (29.2, 28.6),
            (31.6, 29.0),
            (32.2, 32.2),
            (34.8, 32.6),
            (35.4, 36.4),
            (37.4, 41.0, 42.0, 44.4),
            (45.4, 46.4, 50, 47.8),
            (50, 56),
        )
        remplir(
            table, degrade(0, 25, 0, 50, "#FFC282", "#E88E5E", "#B85E56", "#8E4A62")
        )
        with decoupe(table):
            for _ in range(nombre(90)):  # falaises ravinées
                x, y = alea.uniform(-2, 40), alea.uniform(26, 44)
                l = alea.uniform(2, 8)
                courbe(
                    x,
                    y,
                    x + alea.uniform(-0.6, 0.6),
                    y + l / 2,
                    x + 0.05 * l,
                    y + l,
                    rgba(
                        alea.choice(("#8E3E52", "#FFE2A8", "#A85252", "#FFD292")), 120
                    ),
                    alea.uniform(0.2, 0.7),
                )
            for y in (30.2, 34.6, 38.4):
                courbe(-2, y, 18, y + 1.4, 42, y + 0.4, rgba("#FFE2B2", 90), 0.5)
            for k in range(7):  # éboulis en éventail
                x = -2 + 7.4 * k
                remplir(
                    trace(
                        (x + 3.6, 38 + 0.8 * k),
                        (x + 5.4, 44, x + 9.6, 50),
                        (x - 2.4, 50),
                        (x + 1.8, 44, x + 3.6, 38 + 0.8 * k),
                    ),
                    degrade(
                        x - 2, 0, x + 9, 0, rgba("#C2666A", 150), rgba("#FFBE82", 190)
                    ),
                )
        # Chemin du Serpent
        chemin = lisser(
            [
                (30, 47.6),
                (24, 45.6),
                (30, 43.0),
                (22, 40.6),
                (27, 37.8),
                (20, 35.0),
                (24, 31.8),
                (20.6, 27.0),
            ],
            6,
        )
        trait(trace(*chemin, ferme=False), rgba("#FFF2C8", 170), 0.28)
        # Forteresse et palais en terrasses
        for x, l, h in (
            (1.6, 3.4, 1.9),
            (6.4, 2.4, 1.3),
            (10.4, 4.4, 1.6),
            (17, 2.6, 2.6),
            (22, 4.8, 1.8),
        ):
            remplir(
                rect(x, 25.6 - h, l, h + 0.4),
                degrade(x, 0, x + l, 0, "#C27E62", "#FFDEA2"),
            )
            remplir(rect(x + 0.4 * l, 25.6 - 0.5 * h, 0.5, 0.5 * h + 0.2), "#7E3E52")
        for x, y in ((28.9, 28.8), (32.0, 32.4)):
            for k in range(4):
                remplir(rect(x + 0.2 + 0.7 * k, y - 2.0, 0.34, 2.2), "#FFF2D2")
            remplir(rect(x - 0.1, y - 2.5, 3.0, 0.6), "#FFDEA2")

    def cascade():
        """Ein Gedi, l'oasis."""
        alea = random.Random(24)
        paroi = trace(
            (104, 12),
            (97, 13.4),
            (95.4, 17.0),
            (91.4, 18.4),
            (90.6, 25.6),
            (87.2, 29.0),
            (87.8, 38.0),
            (84.0, 43.0),
            (82.6, 57.4),
            (92, 58.6, 104, 58.2),
        )
        remplir(paroi, degrade(83, 0, 102, 0, "#FFCA8E", "#E89A6E", "#A85E62"))
        with decoupe(paroi):
            for _ in range(nombre(60)):
                x, y, l = (
                    alea.uniform(84, 102),
                    alea.uniform(13, 60),
                    alea.uniform(2, 7),
                )
                courbe(
                    x,
                    y,
                    x + alea.uniform(-0.7, 0.7),
                    y + l / 2,
                    x,
                    y + l,
                    rgba(alea.choice(("#8E4252", "#FFE8BE", "#B8625E")), 130),
                    alea.uniform(0.2, 0.7),
                )
            remplir(
                trace(
                    (94.4, 18.6),
                    (96.2, 17.4, 97.6, 18.6),
                    (97.2, 38, 98.6, 60),
                    (92.4, 60),
                    (94.6, 38, 94.4, 18.6),
                ),
                degrade(0, 18, 0, 60, "#FFFFFF", "#C8F2FA", "#FFFFFF"),
            )
            for k in range(8):
                courbe(
                    94.8 + 0.34 * k,
                    18.6,
                    94.8 + 0.34 * k,
                    38,
                    93.0 + 0.72 * k,
                    60,
                    rgba(("#5EC2DE", "#FFFFFF")[k % 2], 200),
                    0.24,
                )
        for x, y, rx, ry in (
            (92.2, 20.4, 2.0, 3.2),
            (100, 18.6, 2.4, 4.4),
            (91.4, 32, 2.0, 4.0),
            (100.4, 36, 2.2, 6.0),
            (89.0, 45, 2.4, 3.2),
        ):
            feuillu(x, y, rx, ry, "#1E6E4E", "#4EAE52", "#C2E872", alea, 0.7)
        halo(95.6, 58.6, 9, 2.4, "#FFFFFF", 235)
        for _ in range(nombre(26)):  # embruns
            ovale(
                alea.uniform(89, 101),
                alea.uniform(57.4, 60),
                alea.uniform(0.4, 1.2),
                alea.uniform(0.3, 0.6),
                rgba("#FFFFFF", 220),
            )

    # 1.3 -- Mer Morte ---------------------------------------------------------

    def mer():
        alea = random.Random(34)
        remplir(
            rect(-1, 47.6, 102, 48),
            degrade(0, 47.6, 0, 92, "#4E9EC8", "#3ECAD0", "#5EE2D6", "#B2F6E2"),
        )
        halo(43, 52, 12, 7, "#FFF2B2", 190)
        vagues(48, 88, ("#FFFFFF", "#C2FAEE", "#2EA2BE"), alea, 170)
        reflets(43, 48.4, 74, ("#FFF6C2", "#FFE28E", "#FFFFFF"), alea, 60, 7)

    def champignon(x, y, r, alea):
        """Concrétion de sel, entourée d'eau claire."""
        for k, a in ((1.9, 70), (1.55, 110), (1.25, 170)):
            ovale(x, y + 0.24 * r, k * r, 0.34 * k * r, rgba("#E2FFF6", a))
        remplir(
            trace(
                (x - 0.78 * r, y),
                (x - 0.5 * r, y + 0.22 * r, x - 0.7 * r, y + 0.46 * r),
                (x, y + 0.66 * r, x + 0.7 * r, y + 0.46 * r),
                (x + 0.5 * r, y + 0.22 * r, x + 0.78 * r, y),
            ),
            degrade(0, y, 0, y + 0.5 * r, "#A2C2DE", "#6ECED6"),
        )
        ovale(x, y + 0.08 * r, r, 0.32 * r, "#B8CCE6")
        ovale(x, y, r, 0.3 * r, "#FFFFFF")
        ovale(x + 0.1 * r, y + 0.04 * r, 0.76 * r, 0.19 * r, "#FFE8DE")
        for _ in range(nombre(int(9 * r))):
            t = alea.uniform(0, math.tau)
            d = alea.uniform(0.7, 1.02)
            ovale(
                x + d * r * math.cos(t),
                y + 0.3 * d * r * math.sin(t),
                0.09 * r,
                0.06 * r,
                alea.choice(("#FFFFFF", "#FFFFFF", "#D2E2F4")),
            )

    def sel():
        alea = random.Random(9)
        for x, y, r in (
            (30, 51.6, 1.6),
            (53, 53.0, 2.0),
            (62, 50.8, 1.4),
            (74, 53.6, 2.2),
            (8, 57.6, 2.6),
            (22, 58.4, 1.8),
            (6, 69.6, 4.2),
            (56, 78.6, 5.0),
            (36, 84.0, 4.6),
        ):
            champignon(x, y, r, alea)

    def palmeraie():
        tons = ("#1E6E4E", "#3E9E52", "#B2DE6E")
        alea = random.Random(5)
        for x, y in ((-1, 49.6), (6, 49.4), (13, 49.6)):
            feuillu(x, y, 3.6, 1.1, "#1E6E4E", "#4EAE52", "#C2E872", alea, 0.6)
        for x, y, hx, hy, e, g in (
            (3.4, 50.2, 4.0, 42.0, 0.56, 3),
            (11.4, 50.4, 10.6, 40.6, 0.62, 6),
            (17.6, 50.0, 18.4, 43.8, 0.5, 8),
        ):
            palmier(x, y, hx, hy, e, g, tons, noix="#C25E2E")

    def flotteur(x, y, e):
        """Baigneur qui lit son journal, allongé sur l'eau."""
        peau, ombre, clair = "#E8A87E", "#B8704E", "#FFD2A8"
        with repere(x, y, e):
            ovale(0.6, 1.2, 15.0, 2.9, rgba("#1E8EA8", 110))
            ovale(0.6, 0.7, 13.6, 2.2, rgba("#E2FFF6", 120))
            # Bouée de fortune : il n'en faut pas, le sel suffit
            corps = trace(
                (-9.4, -2.6),
                (-8.6, -5.0, -5.4, -4.8),
                (-1.6, -4.6, 1.6, -3.4),
                (5.0, -5.4, 7.6, -3.6),
                (9.6, -2.4, 11.4, -2.6),
                (11.2, -4.6, 12.6, -5.0),
                (13.8, -4.6, 13.2, -2.4),
                (12.6, -0.4, 10.6, -0.2),
                (4.0, 1.6, -3.4, 1.2),
                (-8.4, 1.0, -9.4, -2.6),
            )
            remplir(corps, degrade(0, -5, 0, 1.4, clair, peau, ombre))
            with decoupe(corps):
                remplir(
                    trace((0.2, -6), (6.2, -6), (5.6, 2), (-1.2, 2)),
                    degrade(0, -5, 0, 1, "#FF6E5E", "#C22E52"),
                )
                for k in range(3):
                    ligne(1.2 + 1.8 * k, -6, 0.2 + 1.9 * k, 2, "#FFE8B2", 0.4)
            for k in range(5):  # orteils
                ovale(
                    11.5 + 0.44 * k, -4.9 + 0.05 * k * k, 0.36 - 0.03 * k, 0.42, clair
                )
            # Tête et chapeau de paille
            ovale(-9.8, -5.6, 2.3, 2.6, degrade(-12, 0, -7, 0, ombre, peau, clair))
            courbe(-9.2, -4.2, -8.4, -3.8, -7.9, -4.6, "#7E3A3E", 0.32)
            ovale(-7.6, -5.5, 0.5, 0.5, clair)
            for px in (-9.3, -8.1):
                ovale(px, -6.0, 0.62, 0.48, "#22283E")
            ligne(-9.3, -6.1, -8.1, -6.1, "#22283E", 0.24)
            ovale(-9.8, -7.4, 4.5, 1.05, "#D29A4E")
            ovale(-9.8, -7.7, 4.4, 0.9, "#FFDC8E")
            remplir(
                trace(
                    (-12.2, -7.7),
                    (-12.4, -10.8, -9.8, -10.8),
                    (-7.2, -10.8, -7.4, -7.7),
                    (-9.8, -7.0, -12.2, -7.7),
                ),
                degrade(-12, 0, -7, 0, "#D29A4E", "#FFE29E"),
            )
            courbe(-12.1, -8.1, -9.8, -7.4, -7.5, -8.1, "#E2465E", 0.6)
            # Journal grand ouvert
            remplir(
                trace(
                    (-5.6, -11.4),
                    (-1.8, -12.6, 0.4, -11.4),
                    (0.6, -3.8),
                    (-2.0, -4.8, -5.4, -3.6),
                ),
                degrade(-5.6, 0, 0.6, 0, "#FFFFFF", "#D8D2D8"),
            )
            remplir(
                trace(
                    (0.4, -11.4),
                    (3.0, -12.6, 6.8, -11.6),
                    (6.6, -3.8),
                    (3.0, -4.8, 0.6, -3.8),
                ),
                degrade(0.4, 0, 6.8, 0, "#D2CCD6", "#FFFFFF"),
            )
            for k, lu in enumerate(
                (0.7, 1.0, 0.8, 1.0, 0.6, 1.0, 0.9)
            ):  # deux colonnes
                for px in (-4.9, -2.3):
                    ligne(
                        px,
                        -10.7 + 0.86 * k,
                        px + 2.0 * lu,
                        -10.9 + 0.86 * k,
                        rgba("#5E566E", 190),
                        0.24,
                    )
            remplir(
                trace(
                    (1.2, -11.2),
                    (3.4, -11.8),
                    (6.0, -11.2),
                    (6.0, -10.3),
                    (3.4, -10.9),
                    (1.2, -10.3),
                ),
                "#3A3448",
            )
            remplir(
                rect(1.2, -9.7, 4.8, 2.7), degrade(0, -9.7, 0, -7, "#FFC27E", "#5EAEC8")
            )
            remplir(
                trace((1.2, -7.0), (2.6, -8.8), (3.8, -7.6), (4.8, -8.4), (6.0, -7.0)),
                "#7E5E8E",
            )
            for k in range(3):
                ligne(
                    1.2,
                    -6.3 + 0.74 * k,
                    6.0 - 0.7 * k,
                    -6.3 + 0.74 * k,
                    rgba("#5E566E", 190),
                    0.24,
                )
            courbe(-8.4, -2.4, -7.8, -4.4, -5.4, -5.4, ombre, 1.5)
            courbe(-8.4, -2.6, -7.8, -4.6, -5.4, -5.6, peau, 1.1)
            for mx in (-5.2, 6.4):
                ovale(mx, -5.8, 0.9, 0.8, clair)
            for dx, dy, l in ((-10.6, 1.0, 4.4), (0.4, 2.2, 8.0), (9.6, 0.7, 5.0)):
                courbe(
                    dx - l / 2,
                    dy,
                    dx,
                    dy + 0.8,
                    dx + l / 2,
                    dy,
                    rgba("#FFFFFF", 230),
                    0.34,
                )

    def baigneuse(x, y, e):
        with repere(x, y, e):
            ovale(0.4, 0.9, 11, 1.9, rgba("#E2FFF6", 130))
            ligne(-2.0, -1.0, -3.4, -14.0, "#FFF2D2", 0.44)  # ombrelle
            dome = trace(
                (-12.0, -11.4),
                (-10.6, -18.4, -3.6, -19.0),
                (4.0, -18.6, 5.0, -11.8),
                (2.8, -13.0, 0.8, -11.8),
                (-1.2, -13.0, -3.5, -11.6),
                (-5.8, -12.8, -7.8, -11.5),
                (-9.8, -12.6, -12.0, -11.4),
            )
            remplir(dome, degrade(-12, 0, 5, 0, "#E2465E", "#FF8E6E"))
            with decoupe(dome):
                for a, b in ((-7.8, -3.5), (0.8, 5.2)):
                    remplir(trace((-3.6, -19), (a, -11), (b, -11)), "#FFF6E2")
            corps = trace(
                (-6.4, -0.2),
                (-5.6, -2.8, -2.4, -2.4),
                (2.4, -2.6, 5.6, -1.6),
                (8.2, -3.0, 9.0, -1.0),
                (8.4, 0.8, 0, 1.0),
                (-5.6, 0.9, -6.4, -0.2),
            )
            remplir(corps, degrade(0, -3, 0, 1, "#C27E5E", "#8E4E42"))
            with decoupe(corps):
                remplir(rect(-3.6, -4, 5.6, 6), "#FFC23E")
            ovale(-7.4, -3.4, 2.0, 2.2, "#A8664E")
            remplir(
                trace(
                    (-9.6, -2.4),
                    (-10.0, -6.0, -7.2, -5.9),
                    (-5.2, -5.8, -5.6, -4.2),
                    (-8.0, -4.4, -8.2, -1.8),
                ),
                "#3A2436",
            )
            courbe(-3, -1.4, -2.6, -2.8, -2.1, -3.8, "#C27E5E", 0.9)

    # 1.4 -- Bouquetin de Nubie ------------------------------------------------

    def rebord():
        alea = random.Random(17)
        sol = trace(
            (-2, 98),
            (-2, 86.6),
            (6, 84.6, 16, 87.2),
            (28, 90.4, 44, 91.4),
            (56, 91.6, 61, 87.4),
            (64, 85.0, 72, 85.8),
            (88, 84.2, 102, 85.4),
            (102, 98),
        )
        remplir(sol, degrade(0, 84, 0, 98, "#FFDCA8", "#E8A272", "#B86A5E"))
        with decoupe(sol):
            for _ in range(nombre(70)):
                x, y = alea.uniform(-2, 102), alea.uniform(85, 96)
                courbe(
                    x,
                    y,
                    x + 2,
                    y - 0.4,
                    x + alea.uniform(3, 7),
                    y + 0.2,
                    rgba(alea.choice(("#FFF6DC", "#A8565A", "#FFE8C2")), 130),
                    0.3,
                )
        trait(
            trace(
                (-2, 86.8),
                (6, 84.8, 16, 87.4),
                (28, 90.6, 44, 91.6),
                (56, 91.8, 61, 87.6),
                ferme=False,
            ),
            rgba("#FFFFFF", 235),
            0.8,
        )
        for _ in range(nombre(30)):  # croûte de sel
            x = alea.uniform(-1, 56)
            y = 86.2 + 5.2 * min(1, max(0, (x - 6) / 34)) + alea.uniform(-0.4, 0.8)
            ovale(x, y, alea.uniform(0.4, 1.2), alea.uniform(0.2, 0.5), "#FFFFFF")

    def corne(clair, moyen, sombre):
        axe = lisser(
            [
                (-17.6, -36.6),
                (-19.4, -43.6),
                (-16.6, -51.4),
                (-9.4, -56.6),
                (-0.8, -56.4),
                (5.2, -51.6),
                (7.0, -45.4),
            ],
            9,
        )
        largeurs = (1.95, 1.85, 1.65, 1.35, 0.95, 0.5, 0.12)
        teinte = degrade(-20, 0, 7, 0, clair, moyen, sombre)
        n = len(axe)
        noeuds = []
        for k in range(3, n - 10, 3):
            (x1, y1), (x2, y2) = axe[k - 1], axe[k + 1]
            d = math.hypot(x2 - x1, y2 - y1) or 1
            noeuds.append((*axe[k], (y2 - y1) / d, -(x2 - x1) / d, 1.95 - 1.25 * k / n))
        for x, y, nx, ny, w in noeuds:  # bourrelets du bord extérieur
            with repere(
                x + 0.86 * nx * w,
                y + 0.86 * ny * w,
                1,
                math.degrees(math.atan2(ny, nx)),
            ):
                ovale(0, 0, 0.46 * w, 0.66, mix(moyen, clair, 0.55))
        remplir(ruban(axe, largeurs), teinte)
        remplir(ruban(axe, largeurs, 0.25, 1), rgba(sombre, 80))
        for x, y, nx, ny, w in noeuds:
            a, b, c, d = (
                x + 1.16 * nx * w,
                y + 1.16 * ny * w,
                x - 0.75 * nx * w,
                y - 0.75 * ny * w,
            )
            ux, uy = -0.5 * ny, 0.5 * nx
            courbe(
                a + ux,
                b + uy,
                x + 2.0 * ux,
                y + 2.0 * uy,
                c + ux,
                d + uy,
                rgba(sombre, 190),
                0.3,
            )
            courbe(a, b, x + ux, y + uy, c, d, rgba("#FFE8C2", 120), 0.3)

    def bouquetin(x, y, e):
        clair, moyen, ombre, brun, creme = (
            "#F6CE9A",
            "#D29A66",
            "#96604A",
            "#3E2830",
            "#FFF2DA",
        )
        alea = random.Random(12)
        with repere(x, y, e):
            halo(2, 0.3, 17, 1.6, "#5E2A42", 200)
            for jambe in (
                trace(
                    (5.4, -17),
                    (10.0, -15.0),
                    (9.6, -11.6, 9.2, -9.4),
                    (8.4, -2.0),
                    (9.0, 0),
                    (5.8, 0),
                    (6.2, -2.0),
                    (6.6, -9.0),
                    (5.4, -12.0, 3.4, -14),
                ),
                trace(
                    (-10.6, -15),
                    (-5.0, -14),
                    (-7.8, -9.0),
                    (-10.8, -6.8),
                    (-11.6, -1.8),
                    (-11.2, 0),
                    (-14.2, 0),
                    (-13.8, -1.8),
                    (-13.2, -7.6),
                    (-11.4, -10.6),
                ),
            ):
                remplir(jambe, degrade(0, -16, 0, 0, "#A86E50", "#8E5648"))
                with decoupe(jambe):
                    for h, c in (
                        (5.0, "#D8BEAC"),
                        (3.4, "#33222C"),
                        (2.4, "#D8BEAC"),
                        (1.5, "#22161E"),
                    ):
                        remplir(rect(-16, -h, 28, h + 0.2), c)
            with repere(1.9, 0.5):
                corne("#A8806A", "#86604E", "#4E343A")
            # Queue, corps, tête et pattes proches d'un seul tenant
            remplir(
                trace(
                    (14.2, -23.4),
                    (17.4, -23.6, 17.8, -19.8),
                    (16.4, -18.4, 14.6, -19.6),
                ),
                brun,
            )
            silhouette = trace(
                (-15.4, -36.4),
                (-13.0, -33.0, -11.4, -27.4, -6.0, -26.2),
                (-1.0, -24.8, 5.0, -26.0, 10.0, -25.2),
                (14.6, -24.4, 16.4, -21.0, 15.6, -17.0),
                (15.2, -14.4, 13.4, -12.6, 14.5, -9.4),
                (13.5, -2.0),
                (14.2, 0),
                (10.8, 0),
                (11.3, -2.0),
                (11.7, -8.8),
                (10.2, -11.6, 8.4, -12.6, 7.0, -14.4),
                (3.0, -12.2, -1.0, -11.8, -4.4, -12.6),
                (-4.9, -7.4),
                (-5.6, -2.0),
                (-4.9, 0),
                (-8.3, 0),
                (-7.8, -2.0),
                (-8.0, -7.6),
                (-8.8, -11.6, -10.4, -13.8, -11.8, -16.6),
                (-13.4, -20.4, -13.0, -24.0, -14.4, -27.4),
                (-15.4, -29.2, -16.4, -29.4, -17.6, -29.4),
                (-20.0, -29.0, -21.4, -27.6, -23.4, -27.6),
                (-25.8, -27.8, -25.6, -30.2),
                (-24.4, -32.4, -21.8, -34.2, -20.4, -36.8),
                (-18.4, -39.0, -15.4, -36.4),
            )
            remplir(
                silhouette, degrade(-20, -32, 14, -8, clair, "#E8B27E", moyen, ombre)
            )
            with decoupe(silhouette):
                halo(1, -24.6, 13, 3.4, "#FFE8BE", 200)
                halo(2, -11.4, 10, 3.2, creme, 235)
                remplir(
                    trace(
                        (-11.0, -16.0),
                        (-5.0, -11.8, 2.0, -13.2),
                        (6.0, -14.0, 9.4, -17.4),
                        (6.6, -12.8, 2.0, -12.1),
                        (-6.0, -11.0, -11.0, -16.0),
                    ),
                    rgba("#6E4440", 190),
                )  # flanc
                halo(9.4, -19.6, 5.4, 5.8, "#FFDCAE", 130)
                courbe(5.4, -23.0, 4.2, -18.4, 7.6, -14.6, rgba(ombre, 170), 0.5)
                courbe(-5.0, -24.2, -9.0, -19.6, -6.2, -14.0, rgba(ombre, 150), 0.5)
                for px, y1, y2 in (
                    (-6.5, -12.4, -5.6),
                    (12.8, -9.4, -5.4),
                ):  # pattes rayées
                    remplir(
                        trace(
                            (px - 1.4, y1),
                            (px + 0.5, y1 + 3.4),
                            (px + 0.1, y2),
                            (px - 1.6, y2),
                            (px - 1.9, y1 + 3.4),
                        ),
                        rgba(brun, 215),
                    )
                for px in (-6.6, 12.4):
                    remplir(rect(px - 2.4, -5.2, 5.0, 1.6), creme)
                    remplir(rect(px - 2.4, -3.6, 5.0, 1.2), brun)
                    remplir(rect(px - 2.4, -2.4, 5.0, 1.0), creme)
                    remplir(rect(px - 2.8, -1.4, 5.6, 1.6), "#2A1C26")
                for _ in range(nombre(110)):  # poil ras
                    px, py = alea.uniform(-15, 15), alea.uniform(-30, -12)
                    courbe(
                        px,
                        py,
                        px + 0.6,
                        py + 0.1,
                        px + 1.3,
                        py + 0.5,
                        rgba(alea.choice((ombre, creme, "#FFDCAE")), 90),
                        0.18,
                    )
                halo(-23.4, -28.6, 2.4, 1.7, creme, 200)
            # Barbiche, oreille, œil
            remplir(
                trace(
                    (-21.8, -28.4),
                    (-21.6, -24.0, -19.4, -20.6),
                    (-18.6, -24.4, -17.4, -29.0),
                    (-19.6, -29.6, -21.8, -28.4),
                ),
                degrade(0, -29.2, 0, -24.6, "#DDAA78", "#6E4440", brun),
            )
            remplir(
                trace(
                    (-15.6, -35.4),
                    (-12.4, -38.0, -10.0, -35.4),
                    (-12.4, -33.4, -15.4, -34.2),
                ),
                degrade(-15, 0, -10, 0, ombre, moyen),
            )
            remplir(
                trace(
                    (-14.6, -35.2),
                    (-12.6, -36.6, -11.2, -35.4),
                    (-12.8, -34.4, -14.6, -35.2),
                ),
                "#F2C2A2",
            )
            corne("#D8B48E", "#AE8466", "#5E3E3C")
            ovale(-19.4, -34.0, 1.3, 1.15, creme)
            ovale(-19.5, -34.0, 0.98, 0.95, "#E89A2E")
            ovale(-19.5, -34.0, 0.74, 0.36, "#1A1018")
            ovale(-19.8, -34.4, 0.24, 0.24, "#FFFFFF")
            courbe(-20.9, -34.6, -19.6, -35.8, -18.2, -34.6, brun, 0.36)
            ovale(-24.8, -29.8, 0.5, 0.34, brun)
            courbe(-25.0, -28.7, -23.4, -28.3, -22.0, -28.9, "#6E3E3E", 0.3)

    # 1.5 -- Huppe et anémones -------------------------------------------------

    def huppe(x, y, e):
        rose, clair, ombre, noir = "#F2A26A", "#FFD2A2", "#C2664E", "#22202E"
        with repere(x, y, e):
            halo(-1, 0.3, 7, 0.9, "#5E2A42", 180)
            remplir(
                trace(
                    (-6.6, -5.0),
                    (-12.0, -1.6, -17.4, 1.0),
                    (-15.6, 2.8),
                    (-9.0, 0.0, -4.6, -3.0),
                ),
                noir,
            )
            remplir(
                trace((-12.4, -1.5), (-14.6, -0.3), (-12.6, 1.4), (-10.4, 0.2)),
                "#FFFFFF",
            )
            for px in (-0.6, 1.6):
                ligne(px, -2.8, px + 0.3, 0, "#6E5A62", 0.6)
                for d in (-0.9, 0.2, 1.1):
                    ligne(px + 0.3, 0, px + 0.3 + d, 0.3, "#6E5A62", 0.36)
            for k in range(9):  # huppe en éventail
                a = -158 + 14.6 * k
                with repere(3.0 + 0.16 * k, -18.6, 1, a):
                    l = 7.6 - 0.16 * abs(k - 3) ** 1.6
                    remplir(
                        trace(
                            (0, -0.3),
                            (0.5 * l, -1.4, l, -0.5),
                            (1.05 * l, 0, l, 0.5),
                            (0.5 * l, 1.4, 0, 0.3),
                        ),
                        degrade(0, 0, l, 0, rose, "#FFB87E", "#FFF2DA", "#FFF2DA"),
                    )
                    remplir(
                        trace(
                            (0.8 * l, -0.94),
                            (0.9 * l, -0.8, l, -0.5),
                            (1.05 * l, 0, l, 0.5),
                            (0.9 * l, 0.8, 0.8 * l, 0.94),
                            (0.86 * l, 0, 0.8 * l, -0.94),
                        ),
                        noir,
                    )
            remplir(
                trace(
                    (5.4, -18.0), (10.4, -18.2, 15.0, -14.4), (10.0, -16.6, 5.4, -16.2)
                ),
                degrade(5, 0, 15, 0, "#8E7276", "#3A3240"),
            )
            corps = trace(
                (6.0, -17.2),
                (5.8, -20.0, 3.0, -20.0),
                (0.4, -19.8, 0.0, -16.6),
                (-0.4, -13.8, -3.0, -11.6),
                (-7.0, -8.4, -8.4, -4.2),
                (-5.4, -2.0, -1.0, -1.8),
                (3.8, -2.0, 5.2, -6.6),
                (6.4, -10.8, 4.8, -13.4),
                (4.4, -15.0, 6.0, -16.4),
            )
            remplir(corps, degrade(6, -16, -7, -4, clair, rose, ombre))
            with decoupe(corps):
                halo(-1, -2.0, 6, 2.2, "#FFF2DA", 220)
            aile = trace(
                (-0.4, -12.6),
                (-4.6, -11.0, -8.6, -6.6),
                (-11.0, -3.8, -11.8, -1.6),
                (-7.4, -2.6, -3.0, -3.8),
                (1.0, -5.2, 2.0, -8.6),
                (2.2, -11.4, -0.4, -12.6),
            )
            remplir(aile, noir)
            with decoupe(aile):
                for k in range(5):
                    courbe(
                        3.4 - 2.5 * k,
                        -4.0 + 0.5 * k,
                        -1.2 - 2.4 * k,
                        -6.6 + 0.9 * k,
                        -1.6 - 2.5 * k,
                        -13.0 + 1.6 * k,
                        "#FFF6E8",
                        0.95,
                    )
            ovale(3.8, -17.3, 0.84, 0.84, "#1A121A")
            ovale(4.05, -17.6, 0.26, 0.26, "#FFFFFF")

    def anemones():
        alea = random.Random(2013)
        fleurs = (
            (4.6, 80.6, 3.4),
            (27.6, 86.0, 2.7),
            (33.4, 82.4, 3.2),
            (39.6, 87.4, 2.6),
            (59.4, 85.6, 2.8),
            (54.0, 89.2, 2.4),
            (97.0, 82.6, 3.0),
        )
        for x, y, r in fleurs:
            pied = min(y + 11, 94)
            courbe(x, y, x + 0.6, (y + pied) / 2, x - 0.4, pied, "#3E7E46", 0.6)
            for k in range(7):  # feuillage découpé
                a = math.radians(-172 + 27 * k + alea.uniform(-8, 8))
                l = alea.uniform(2.6, 4.2)
                px, py = x - 0.4 + l * math.cos(a), pied + 0.9 * l * math.sin(a)
                courbe(
                    x - 0.4,
                    pied,
                    (x + px) / 2,
                    py,
                    px,
                    py,
                    ("#2E7E46", "#6EB84E")[k % 2],
                    0.6,
                )
                for s in (-1, 1):
                    ligne(
                        (x + px) / 2,
                        0.4 * pied + 0.6 * py,
                        (x + px) / 2 + 0.8 * s,
                        py - 0.4,
                        ("#2E7E46", "#6EB84E")[k % 2],
                        0.4,
                    )
        for x, y, r in fleurs:
            corolle(
                x, y, r, 7, alea.uniform(0, 50), "#E2142E", "#FFE8E2", 0.5, 0.1, 0.8
            )
            ovale(x, y, 0.34 * r, 0.28 * r, "#FFF2EE")
            for k in range(12):
                t = math.tau * k / 12
                ovale(
                    x + 0.3 * r * math.cos(t),
                    y + 0.25 * r * math.sin(t),
                    0.055 * r,
                    0.05 * r,
                    "#2A1A3E",
                )
            ovale(x, y, 0.17 * r, 0.14 * r, "#22163A")

    # 1.6 -- Frise et drapeau --------------------------------------------------

    def frise():
        """Mosaïque antique : grenades et grappes de raisin."""
        grenade = (
            "..r.r..",
            "...r...",
            "..rRr..",
            ".rRRRr.",
            "rRoRoRr",
            "rRRoRRr",
            ".rRRRr.",
            "..rrr..",
        )
        grappe = (
            "vv.f.vv",
            ".vvfvv.",
            "bBbBbBb",
            ".BbBbB.",
            ".bBbBb.",
            "..BbB..",
            "..bBb..",
            "...B...",
        )
        losange = ("..", "..", "..", "gg", "gg", "..", "..", "..")
        couleurs = {
            "r": "#A81E3A",
            "R": "#E8465E",
            "o": "#FFD26E",
            "v": "#5E9E52",
            "f": "#2E5E3E",
            "b": "#4E3E92",
            "B": "#7E72D2",
            "g": "#E2A23E",
        }
        lignes = [g + l + r + l for g, l, r in zip(grenade, losange, grappe)]
        remplir(rect(-1, 93.6, 102, 8), "#A88E7E")
        c, alea = 0.72, random.Random(6)
        lots = {}
        for j in range(8):
            for i in range(140):
                t = lignes[j][i % len(lignes[j])]
                teinte = (
                    couleurs.get(t)
                    or ("#FFF2DA", "#F6E2C2", "#FFFAEC", "#EED6B2")[alea.randrange(4)]
                )
                lots.setdefault(teinte, QPainterPath()).addRect(
                    QRectF(-0.4 + c * i, 94.3 + c * j, 0.62, 0.62)
                )
        for teinte, tesselles in lots.items():
            remplir(tesselles, teinte)
        remplir(rect(-1, 93.5, 102, 0.62), "#1E4E9E")
        for k in range(70):
            remplir(rect(-0.4 + 1.44 * k, 93.5, 0.62, 0.62), "#FFFAEC")

    def drapeau():
        l, h = 18.0, 18.0 * 8 / 11
        k = l / 1100
        with cadre_drapeau(l, h):
            remplir(rect(0, 0, l, h), "#FFFFFF")
            for y in (75, 600):
                remplir(rect(0, y * k, l, 125 * k), "#0038B8")
            for s in (-1, 1):  # étoile de David
                triangle = trace(
                    *[
                        (k * (550 + dx), k * (400 + s * dy))
                        for dx, dy in ((-126.2, 72.9), (126.2, 72.9), (0, -145.7))
                    ]
                )
                trait(triangle, "#0038B8", 27.5 * k)

    # 1.7 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        moab()
        massada()
        mer()
        cascade()
        palmeraie()
        sel()
        baigneuse(14.6, 62.4, 0.52)
        flotteur(39.4, 71.0, 1.14)
        rebord()
        bouquetin(79.0, 88.6, 1.06)
        anemones()
        huppe(12.4, 90.6, 1.04)
        frise()
        assombrir_bords("#3E1E5E", 75)
        drapeau()
    finally:
        painter.restore()
