################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.057 – Îles Cook                                                          #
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


def draw_cook_islands_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    Légende d'Ina, gravée jusque sur le billet de trois dollars du pays : partie rejoindre son bien-aimé
    à dos de requin, elle eut soif et cassa sa noix de coco sur la tête de sa monture, qui en garde une
    bosse. Derrière, les pics de Rarotonga ; frise de tivaevae, le patchwork fleuri des îles.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (60.0, 41.0)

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

    def union_jack(l, h, bleu="#012169", rouge="#C8102E"):
        """Drapeau britannique dans le rectangle (0, 0, l, h)."""

        def barre(x1, y1, x2, y2, couleur, epaisseur):
            painter.strokePath(
                trace((x1, y1), (x2, y2), ferme=False),
                QPen(
                    QColor(couleur),
                    epaisseur,
                    Qt.PenStyle.SolidLine,
                    Qt.PenCapStyle.FlatCap,
                ),
            )

        painter.save()
        painter.setClipRect(QRectF(0, 0, l, h), Qt.ClipOperation.IntersectClip)
        painter.fillRect(QRectF(0, 0, l, h), QColor(bleu))
        for y1, y2 in ((0, h), (h, 0)):
            barre(0, y1, l, y2, "#FFFFFF", h * 0.2)
        triangles = QPainterPath()
        for a, b in (
            ((0, 0), (0, h / 2)),
            ((l / 2, 0), (l, 0)),
            ((l, h), (l, h / 2)),
            ((l / 2, h), (0, h)),
        ):
            triangles.addPath(trace((l / 2, h / 2), a, b))
        with decoupe(triangles):
            for y1, y2 in ((0, h), (h, 0)):
                barre(0, y1, l, y2, rouge, h * 0.133)
        for couleur, e in (("#FFFFFF", h / 3), (rouge, h / 5)):
            barre(l / 2, 0, l / 2, h, couleur, e)
            barre(0, h / 2, l, h / 2, couleur, e)
        painter.restore()

    def assombrir_bords(couleur, alpha, x=52, y=46):
        bords = QRadialGradient(QPointF(x, y), 78)
        bords.setColorAt(0.6, rgba(couleur, 0))
        bords.setColorAt(1.0, rgba(couleur, alpha))
        painter.fillRect(QRectF(0, 0, 100, 100), QBrush(bords))

    # 1.2 -- Aube rose sur Rarotonga -------------------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 60),
            degrade(0, 0, 0, 55, "#5E6ECE", "#C28EDA", "#FFAEB6", "#FFDCAE", "#FFF6D2"),
        )
        x, y = SOLEIL
        rayons(x, y, 24, 110, "#FFFFFF", 72)
        halo(x, y, 25, 22, "#FFF6C2", 245)
        ovale(x, y, 5.0, 5.0, "#FFFFF2")
        alea = random.Random(3)
        for cx, cy, l, h in (
            (52.0, 11.0, 10.0, 4.4),
            (88.0, 16.0, 11.0, 4.8),
            (10.0, 30.0, 8.0, 3.2),
        ):
            nuage(cx, cy, l, h, "#FFFFFF", "#FFE2DC", "#A28ECE", alea, 22)

    def rarotonga():
        alea = random.Random(15)
        montagne(
            (
                (60, 56),
                (69, 42),
                (73, 45),
                (79, 30),
                (84, 36),
                (89.4, 22.6),
                (95, 33),
                (101, 27),
                (110, 44),
            ),
            57,
            "#5EA28E",
            "#3E4E8E",
            alea,
            None,
            0,
            0.9,
        )
        remplir(
            rect(60, 42, 42, 14),
            degrade(0, 42, 0, 55, rgba("#FFD2BE", 0), rgba("#FFD2BE", 150)),
        )
        avant = trace(
            (62, 57), (70, 49.6, 80, 50), (90, 45, 101, 47), (101, 58), (62, 58)
        )
        remplir(avant, degrade(62, 0, 101, 0, "#5EB27E", "#2E7E72"))
        with decoupe(avant):
            for _ in range(12):
                feuillu(
                    alea.uniform(66, 100),
                    alea.uniform(49, 56),
                    alea.uniform(2.4, 4.0),
                    alea.uniform(1.2, 1.9),
                    "#2E7E6A",
                    "#4EA26E",
                    "#C2DA7E",
                    alea,
                    0.8,
                )
        remplir(
            trace((58, 56.8), (78, 54.6, 101, 55.2), (101, 58), (58, 58)), "#FFF2D2"
        )
        for x, h, e in ((68, 9, 0.62), (73.4, 11, 0.7), (95, 12, 0.8)):
            palmier(
                x,
                56,
                x + 1.6,
                56 - h,
                e,
                int(x),
                ("#1E7E5E", "#3EA25E", "#7EC26E"),
                noix=None,
            )

    def ocean():
        alea = random.Random(1987)
        remplir(
            rect(-1, 55.0, 102, 46),
            degrade(0, 55, 0, 92, "#F2C2C6", "#5ECECE", "#1EAEBE", "#0E7EA6"),
        )
        vagues(55.6, 74, ("#FFFFFF", "#2E92B2", "#FFE2D2"), alea, 170)
        reflets(60, 56, 72, ("#FFFFF2", "#FFE2A2"), alea, 24, 8)
        remplir(
            trace((-1, 56.0), (5, 53.4, 13, 55.6), (16, 57, -1, 57.6)), "#FFF2D2"
        )  # motu
        for x, h, e in ((3.0, 11, 0.8), (8.4, 9, 0.66)):
            palmier(
                x,
                55.6,
                x + 1.4,
                55.6 - h,
                e,
                int(9 * x),
                ("#1E6E5E", "#2E8E5E", "#6EB26E"),
                noix=None,
            )

    # 1.3 -- Ina et le requin --------------------------------------------------

    def membre(points, largeurs, couleur):
        """Bras ou jambe, articulation arrondie."""
        p = ruban(lisser(points, 8), largeurs)
        p.addEllipse(QPointF(*points[0]), largeurs[0], largeurs[0])
        p.setFillRule(Qt.FillRule.WindingFill)
        remplir(p, couleur)

    def requin():
        """Vu de profil, tourné vers la droite du repère ; de fort mauvaise humeur."""
        dos, flanc, ventre = "#3E6E9E", "#6EA2C6", "#F6FBFF"
        # Caudale, pectorale du fond, dorsale
        remplir(
            trace(
                (-28.4, -3.6),
                (-34.0, -8.0, -41.0, -17.6),
                (-39.6, -7.0, -35.0, -1.4),
                (-37.0, 4.0, -40.0, 7.6),
                (-33.4, 5.0, -28.4, 1.2),
            ),
            degrade(-40, 0, -28, 0, "#2E5A8A", dos),
        )
        remplir(
            trace((15.6, 6.6), (14.0, 14, 7.0, 18.6), (6.0, 12, 8.4, 7.0)), "#3E6A96"
        )
        remplir(
            trace(
                (-1.0, -12.4), (-6.0, -21.4, -13.6, -25.0), (-12.4, -16.6, -14.6, -9.0)
            ),
            degrade(-14, -24, -2, -10, "#2E5A8A", dos),
        )
        contour = [
            (36.4, -3.4),
            (31.6, -8.8),
            (22.4, -12.8),
            (7.0, -14.2),
            (-9.0, -11.4),
            (-23.0, -5.8),
            (-31.0, -2.6),
            (-31.0, 0.4),
            (-22.0, 3.8),
            (-8.0, 8.8),
            (8.0, 11.0),
            (20.0, 9.8),
            (28.6, 6.4),
            (34.6, 1.0),
        ]
        corps = trace(*lisser([*contour, contour[0]], 8))
        remplir(corps, degrade(0, -14, 0, 10, dos, flanc, "#8EBAD6"))
        with decoupe(corps):
            remplir(
                trace(
                    (38, -1.0),
                    (30, 2.2, 24, 1.6),
                    (8, 1.4, -8, 3.6),
                    (-20, 2.4, -32, 0),
                    (-32, 14),
                    (38, 14),
                ),
                degrade(0, 0, 0, 11, ventre, "#C2DAEE"),
            )
            halo(6, -12.4, 20, 3.4, "#C2E6F6", 110)
        for k in range(5):  # ouïes
            courbe(
                15.6 - 1.7 * k,
                -5.6 + 0.2 * k,
                14.0 - 1.7 * k,
                -1.4,
                15.0 - 1.7 * k,
                3.0 - 0.2 * k,
                "#2E5682",
                0.5,
            )
        # Gueule dépitée
        gueule = trace(
            (34.0, 1.0),
            (31.0, -0.4, 28.4, 1.2),
            (25.6, 2.4, 23.4, 5.4),
            (27.6, 5.4, 30.6, 4.2),
            (33.2, 3.0, 34.0, 1.0),
        )
        remplir(gueule, "#6E1E36")
        with decoupe(gueule):
            dents = QPainterPath()
            for k in range(8):
                a = 24.0 + 1.35 * k
                b = 4.6 - 0.52 * k if k < 6 else 1.6
                dents.addPath(
                    trace((a - 0.7, b - 1.2), (a + 0.7, b - 1.7), (a + 0.2, b + 0.5))
                )
            remplir(dents, "#FFFFFF")
        trait(gueule, "#2E4A72", 0.34)
        ovale(33.6, -3.8, 0.6, 0.34, "#2E4A72")
        # Yeux qui louchent vers le choc
        ovale(25.6, -4.6, 2.7, 2.8, "#FFFFFF")
        ovale(26.2, -6.0, 1.2, 1.25, "#141024")
        ovale(26.6, -6.4, 0.4, 0.4, "#FFFFFF")
        paupiere = trace(
            (22.4, -5.0),
            (22.6, -8.0, 25.4, -7.9),
            (28.4, -7.6, 28.6, -5.6),
            (26.4, -7.4, 22.4, -5.0),
        )
        remplir(paupiere, "#2E5A8A")
        remplir(
            trace((23.4, -2.2), (24.6, -0.2, 23.2, 0.6), (21.8, 0.0, 23.4, -2.2)),
            "#7EE2FF",
        )  # larme

        # Pectorale proche
        aile = trace(
            (17.0, 4.0),
            (15.0, 13.0, 4.6, 20.6),
            (2.4, 21.0, 3.0, 18.6),
            (4.2, 10.0, 7.4, 4.8),
        )
        remplir(aile, degrade(4, 20, 14, 4, "#2E5A8A", "#5E92BE"))

    def bosse():
        """Celle de la première noix, déjà pansée."""
        remplir(
            trace(
                (16.6, -12.6),
                (17.2, -18.8, 20.9, -18.8),
                (24.6, -18.6, 25.4, -11.0),
                (21, -10.6, 16.6, -12.6),
            ),
            degrade(0, -18.6, 0, -11.6, "#FF8EA6", "#C28EB6", "#4C7CAA"),
        )
        for a, c in ((-40, "#FFE9C6"), (40, "#FFF6E2")):
            with repere(20.9, -15.6, 1, a):
                remplir(rect(-3.0, -0.95, 6.0, 1.9), c)
                trait(rect(-3.0, -0.95, 6.0, 1.9), "#D29E7E", 0.2)

    def ina():
        """À califourchon, la noix brandie à deux mains."""
        peau, ombre, clair = "#B2744A", "#7E463A", "#DCA070"
        rouge = degrade(3, -26, 16, -12, "#FF5E5E", "#D21E4E")
        # Chevelure au vent
        remplir(
            trace(
                (13.0, -35.4),
                (4.0, -35.4, 3.4, -28.0),
                (2.6, -22.0, -5.6, -20.6),
                (-1.0, -17.4, 4.0, -19.0),
                (0.6, -15.6, -3.0, -15.6),
                (4.4, -12.6, 8.6, -18.0),
                (12.0, -23, 13.0, -28),
            ),
            degrade(-5, 0, 13, 0, "#3E2A4E", "#1A1226"),
        )
        # Jambe et bras du fond
        membre([(11.6, -26.0), (19.6, -26.4), (28.0, -21.4)], (1.7, 1.4, 1.0), ombre)
        # Paréo
        buste = trace(
            (8.6, -26.8),
            (11.0, -27.4, 13.8, -26.2),
            (15.0, -23.0, 13.4, -20.0),
            (13.6, -16.0, 15.6, -13.0),
            (9.0, -10.6, 2.4, -12.8),
            (3.2, -17.4, 6.4, -20.6),
            (7.0, -24.0, 8.6, -26.8),
        )
        epaules = trace(
            (8.4, -26.0),
            (8.8, -29.0, 11.6, -29.0),
            (14.6, -28.8, 14.4, -25.6),
            (11.0, -25.0, 8.4, -26.0),
        )
        remplir(epaules, degrade(8, 0, 15, 0, ombre, peau, clair))
        cuisse = [(7.0, -14.0), (15.6, -12.4), (14.2, -3.6)]
        remplir(buste, rouge)
        membre(cuisse, (3.6, 2.7, 1.4), degrade(6, 0, 17, 0, peau, clair))
        remplir(
            trace(
                (12.9, -4.6),
                (15.6, -4.4),
                (16.2, -2.4, 19.0, -1.6),
                (19.0, -0.4),
                (12.9, -0.8),
            ),
            clair,
        )
        pan = trace(
            (2.4, -13.0),
            (3.0, -18.0, 8.0, -18.6),
            (14.4, -18.0, 17.0, -14.6),
            (15.6, -9.6, 10.6, -8.6),
            (5.0, -8.6, 2.4, -13.0),
        )
        remplir(pan, rouge)
        with decoupe(pan):
            for px, py, r in (
                (6.0, -15.4, 2.0),
                (11.4, -12.0, 2.2),
                (14.6, -16.0, 1.7),
                (5.2, -10.4, 1.7),
            ):
                corolle(px, py, r, 5, 30 * px, "#FFFFFF", "#FFD25E", 0.66)
        with decoupe(buste):
            corolle(10.8, -22.8, 1.7, 5, 10, "#FFFFFF", "#FFD25E", 0.66)
        # Tête
        remplir(ruban([(11.6, -27.0), (12.6, -30.4)], (1.5, 1.4)), ombre)
        ovale(13.6, -32.6, 3.9, 4.1, degrade(9, 0, 18, 0, ombre, peau, clair))
        remplir(
            trace(
                (9.6, -31.4),
                (8.8, -37.6, 13.6, -37.2),
                (17.0, -37.0, 17.4, -34.0),
                (13.6, -35.4, 11.8, -33.2),
                (11.0, -31.0, 9.6, -31.4),
            ),
            "#1A1226",
        )
        for px in (13.6, 16.4):
            ovale(px, -32.8, 0.95, 1.1, "#FFFFFF")
            ovale(px + 0.3, -32.5, 0.58, 0.74, "#1A1018")
            courbe(px - 1.0, -34.4, px, -35.0, px + 1.0, -34.4, "#1A1226", 0.4)
        remplir(trace((15.2, -32.2), (16.4, -31.0, 15.2, -30.8), (14.6, -31.0)), ombre)
        remplir(
            trace(
                (13.0, -30.4),
                (15.0, -29.6, 16.8, -30.4),
                (16.0, -28.2, 14.6, -28.4),
                (13.2, -28.8, 13.0, -30.4),
            ),
            "#8E1E32",
        )
        remplir(
            trace(
                (13.2, -30.3),
                (15.0, -29.6, 16.6, -30.3),
                (15.8, -29.3, 14.8, -29.3),
                (13.8, -29.5, 13.2, -30.3),
            ),
            "#FFFFFF",
        )
        for k in range(7):  # 'ei katu, couronne de fleurs
            t = k / 6
            corolle(
                9.4 + 8.6 * t,
                -34.6 - 2.6 * math.sin(math.pi * (0.16 + 0.8 * t)),
                1.25,
                5,
                25 * k,
                ("#FFFFFF", "#FFC93E", "#FF6E9E")[k % 3],
                "#FFE27E" if k % 3 != 1 else "#E2603E",
                0.66,
            )
        noix()
        membre(
            [(12.0, -25.0), (19.0, -23.4), (26.4, -18.4)],
            (1.9, 1.6, 1.1),
            degrade(12, 0, 27, 0, peau, clair),
        )
        ovale(27.0, -18.0, 1.4, 1.3, clair)
        ovale(29.2, -20.6, 1.3, 1.2, peau)

    def noix():
        """La coco éclate sur le crâne."""
        with repere(4.6, -1.0, 0.88):
            morceaux()

    def morceaux():
        for a in range(12):
            t = math.radians(-172 + 15 * a)
            r1, r2 = 5.0, 8.6 + 1.8 * (a % 2)
            remplir(
                trace(
                    (28.6 + r1 * math.cos(t - 0.1), -14.6 + r1 * math.sin(t - 0.1)),
                    (28.6 + r2 * math.cos(t), -14.6 + r2 * math.sin(t)),
                    (28.6 + r1 * math.cos(t + 0.1), -14.6 + r1 * math.sin(t + 0.1)),
                ),
                "#FFF2A2" if a % 2 else "#FFFFFF",
            )
        lait = QPainterPath()
        alea = random.Random(12)
        for _ in range(26):
            t = alea.uniform(-3.0, -0.1)
            d = alea.uniform(4.4, 10)
            q = alea.uniform(0.24, 0.7)
            lait.addEllipse(
                QPointF(28.6 + d * math.cos(t), -14.0 + 0.9 * d * math.sin(t)),
                q,
                1.2 * q,
            )
        lait.setFillRule(Qt.FillRule.WindingFill)
        remplir(lait, "#FFFFFF")
        for s, a in ((-1, -16), (1, 18)):  # deux moitiés
            with repere(28.6 + 2.1 * s, -15.2, 1, a):
                coque = trace(
                    (0, -3.8),
                    (4.4 * s, -3.8, 4.2 * s, 0),
                    (4.0 * s, 3.8, 0, 3.8),
                    (-0.7 * s, 1.9),
                    (0.5 * s, 0.4),
                    (-0.7 * s, -1.5),
                )
                remplir(coque, degrade(0, -4, 4 * s, 3, "#A8703E", "#5E3426"))
                trait(
                    trace(
                        (0, -3.6),
                        (-0.7 * s, -1.5),
                        (0.5 * s, 0.4),
                        (-0.7 * s, 1.9),
                        (0, 3.6),
                        ferme=False,
                    ),
                    "#FFFFFF",
                    0.9,
                )
                for q in range(4):
                    courbe(
                        0.9 * s,
                        -2.8 + 1.7 * q,
                        2.4 * s,
                        -2.4 + 1.6 * q,
                        3.7 * s,
                        -1.6 + 1.2 * q,
                        rgba("#3E2220", 130),
                        0.24,
                    )

    def etoiles_du_choc(x, y):
        for a, r, c in (
            (-168, 14, "#FFD23E"),
            (-138, 15.4, "#FF6E9E"),
            (-104, 15.0, "#FFD23E"),
        ):
            t = math.radians(a)
            px, py = x + r * math.cos(t), y + r * math.sin(t)
            e = etoile(px, py, 1.9, 0.45, 5, a)
            trait(e, "#FFFFFF", 0.7)
            remplir(e, c)

    def deferlante():
        """Eau du premier plan, translucide sur le ventre du requin."""
        crete = [
            (-1, 77.0),
            (5, 72.6, 12, 73.8),
            (18, 75.4, 24, 73.0),
            (34, 69.4, 44, 73.0),
            (52, 76.6, 62, 72.8),
            (72, 69.4, 82, 73.4),
            (91, 77, 101, 72.4),
        ]
        nappe = trace(*crete, (101, 101), (-1, 101))
        remplir(
            nappe,
            degrade(
                0, 70, 0, 93, rgba("#7EEEDE", 175), rgba("#1EA6BE", 235), "#0E6E9E"
            ),
        )
        with decoupe(nappe):
            alea = random.Random(9)
            for k in range(5):
                y = 78 + 3.4 * k
                trait(
                    trace(
                        (-1, y + 1),
                        (12, y - 2.2, 25, y),
                        (38, y + 2.2, 50, y),
                        (62, y - 2.2, 75, y),
                        (88, y + 2.2, 101, y - 1),
                        ferme=False,
                    ),
                    rgba("#FFFFFF", 120 - 14 * k),
                    0.8,
                )
            for _ in range(nombre(70)):
                x, y = alea.uniform(0, 100), alea.uniform(76, 92)
                ligne(
                    x,
                    y,
                    x + alea.uniform(1, 4),
                    y,
                    rgba(alea.choice(("#FFFFFF", "#0E5E8E", "#A2FFF2")), 130),
                    0.34,
                )
            recif()
        trait(trace(*crete, ferme=False), "#FFFFFF", 0.9)
        ecume, ombre = QPainterPath(), QPainterPath()
        alea = random.Random(57)
        for x0, y0, n, large in (
            (15.0, 72.6, 22, 7),
            (84.0, 72.6, 12, 5),
            (46.0, 74.4, 12, 6),
        ):
            for _ in range(n):
                x, y, r = (
                    x0 + alea.gauss(0, 0.5) * large,
                    y0 - 3.4 * alea.random() ** 2,
                    alea.uniform(0.6, 1.6),
                )
                ombre.addEllipse(QPointF(x + 0.3, y + 0.5), r, r)
                ecume.addEllipse(QPointF(x, y), 0.92 * r, 0.9 * r)
        for _ in range(nombre(60)):
            t, d = alea.uniform(-2.9, -0.3), alea.uniform(6, 15)
            q = alea.uniform(0.16, 0.5)
            ecume.addEllipse(QPointF(13 + d * math.cos(t), 74 + d * math.sin(t)), q, q)
        for p, c in ((ombre, "#A2DEE6"), (ecume, "#FFFFFF")):
            p.setFillRule(Qt.FillRule.WindingFill)
            remplir(p, c)

    def recif():
        """Coraux et poissons du lagon."""
        for x, y, e, c, a0 in (
            (6, 95, 1.2, "#FF7E8E", -90),
            (15, 96, 0.9, "#FFB25E", -80),
            (93, 95, 1.3, "#FF8E5E", -96),
            (83, 96, 0.9, "#D27EE2", -90),
            (46, 97, 0.8, "#FF7E8E", -90),
        ):
            corail = QPainterPath()
            for k in range(5):
                a = math.radians(a0 - 52 + 26 * k)
                l = (9.4 - 1.1 * abs(k - 2)) * e
                bout = (x + l * math.cos(a), y + l * math.sin(a))
                corail.addPath(
                    ruban(
                        lisser(
                            [
                                (x, y),
                                (
                                    x + 0.5 * l * math.cos(a + 0.2),
                                    y + 0.5 * l * math.sin(a + 0.2),
                                ),
                                bout,
                            ],
                            5,
                        ),
                        (1.1 * e, 0.8 * e, 0.6 * e),
                    )
                )
                corail.addEllipse(QPointF(*bout), 0.8 * e, 0.8 * e)
                mi = (x + 0.6 * l * math.cos(a + 0.2), y + 0.6 * l * math.sin(a + 0.2))
                corail.addPath(
                    ruban(
                        [
                            mi,
                            (
                                mi[0] + 0.34 * l * math.cos(a - 0.7),
                                mi[1] + 0.34 * l * math.sin(a - 0.7),
                            ),
                        ],
                        (0.7 * e, 0.5 * e),
                    )
                )
            corail.setFillRule(Qt.FillRule.WindingFill)
            remplir(corail, mix(c, "#1E9EB6", 0.12))
        for x, y, e, s, c, d in (
            (28, 85.4, 1.2, 1, "#FFD23E", "#2E4E9E"),
            (35.4, 88.6, 1.0, 1, "#FFD23E", "#2E4E9E"),
            (60.0, 86.4, 1.2, -1, "#FF7E3E", "#FFFFFF"),
            (67.6, 83.6, 0.9, -1, "#FF7E3E", "#FFFFFF"),
            (72.4, 89.0, 1.0, -1, "#FF7E3E", "#FFFFFF"),
        ):
            with repere(x, y, e, 4, s):
                remplir(trace((-2.0, 0), (-4.4, -1.9), (-3.8, 0), (-4.4, 1.9)), c)
                corps = trace((-2.6, 0), (0, -3.6, 3.2, 0), (0, 3.6, -2.6, 0))
                remplir(corps, c)
                with decoupe(corps):
                    for px in (-1.1, 0.9):
                        remplir(rect(px, -3, 0.8, 6), d)
                ovale(2.1, -0.4, 0.34, 0.34, "#12101E")

    # 1.4 -- Frise et drapeau --------------------------------------------------

    def frise():
        """Tivaevae : fleurs découpées, symétriques, cousues sur fond uni."""
        c = 100 / 10
        for k in range(11):
            x = c * k
            fond, motif, coeur_ = (
                ("#6E2E9E", "#FFC93E", "#FF6E9E"),
                ("#E22E6E", "#FFF2DC", "#FFC93E"),
            )[k % 2]
            remplir(rect(x - c / 2, 92.9, c, 8), fond)
            for q in range(8):
                with repere(x, 96.5, 1, 45 * q):
                    if q % 2:
                        remplir(
                            trace((0.6, 0), (2.4, -1.5, 4.6, 0), (2.4, 1.5, 0.6, 0)),
                            motif,
                        )
                        remplir(
                            trace((1.6, 0), (2.7, -0.5, 3.7, 0), (2.7, 0.5, 1.6, 0)),
                            fond,
                        )
                    else:
                        remplir(
                            trace((0, 0), (1.4, -1.4, 3.0, 0), (1.4, 1.4, 0, 0)), motif
                        )
            ovale(x, 96.5, 0.95, 0.95, coeur_)
            ligne(x + c / 2, 92.9, x + c / 2, 100, "#FFFFFF", 0.24)
        ligne(-1, 92.9, 101, 92.9, "#FFFFFF", 0.5)

    def drapeau():
        l, h = 25.2, 12.6
        with cadre_drapeau(l, h):
            painter.fillRect(QRectF(0, 0, l, h), QColor("#012169"))
            union_jack(l / 2, h / 2)
            for k in range(15):
                a = math.radians(-90 + 24 * k)
                remplir(
                    etoile(
                        0.75 * l + 0.34 * h * math.cos(a),
                        0.5 * h + 0.34 * h * math.sin(a),
                        0.075 * h,
                        0.382,
                        5,
                        -90 + 24 * k,
                    ),
                    "#FFFFFF",
                )

    # 1.5 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        rarotonga()
        ocean()
        with repere(52.0, 65.6, 0.98, 4, -1):
            requin()
            ina()
            bosse()
        etoiles_du_choc(24.0, 49.0)
        deferlante()
        assombrir_bords("#3E2E6E", 60)
        frise()
        drapeau()
    finally:
        painter.restore()
