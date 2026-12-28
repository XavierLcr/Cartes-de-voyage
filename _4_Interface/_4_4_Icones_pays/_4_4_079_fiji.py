################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.079 – Fidji                                                              #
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


def draw_fiji_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    Le rugby à sept, sport national (premier or olympique du pays, à Rio en 2016) : l'essai passe en vol
    plané au-dessus du cercle de kava, que rien ne dérange. Poteaux en bambou, bures à haut toit de
    chaume, drua sous voile et tagimaucia, la fleur rouge et blanche. Frise de masi, l'étoffe d'écorce.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (44.0, 9.0)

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

    # 1.2 -- Lagon et montagnes de Viti Levu -----------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 60),
            degrade(0, 0, 0, 56, "#1E86D2", "#5EBEEA", "#BEEEF2", "#F6FFE6"),
        )
        x, y = SOLEIL
        rayons(x, y, 22, 110, "#FFFFFF", 66)
        halo(x, y, 18, 16, "#FFFBD2", 240)
        ovale(x, y, 4.2, 4.2, "#FFF6C2")
        alea = random.Random(7)
        for cx, cy, l, h in (
            (61.0, 21.0, 7.0, 3.2),
            (11.0, 30.0, 9.0, 4.6),
            (92.0, 9.0, 9.0, 4.0),
        ):
            nuage(cx, cy, l, h, "#FFFFFF", "#FFFBEA", "#8EC6DE", alea, 22)

    def montagnes():
        alea = random.Random(1970)
        montagne(
            (
                (22, 58),
                (34, 42),
                (41, 46),
                (52, 32),
                (60, 38),
                (71, 23),
                (79, 31),
                (89, 21),
                (97, 30),
                (108, 24),
            ),
            60,
            "#8EC68E",
            "#4E8E9A",
            alea,
            None,
            0,
            0.8,
        )
        remplir(
            rect(20, 40, 82, 20),
            degrade(0, 40, 0, 60, rgba("#DCF6E2", 0), rgba("#DCF6E2", 170)),
        )
        avant = trace(
            (26, 62),
            (38, 50, 50, 51),
            (62, 44, 74, 47),
            (88, 40, 101, 43),
            (101, 66),
            (26, 66),
        )
        remplir(avant, degrade(30, 0, 101, 0, "#A2CE5E", "#5EAA5A", "#2E7E5A"))
        with decoupe(avant):
            for _ in range(20):
                feuillu(
                    alea.uniform(40, 100),
                    alea.uniform(49, 62),
                    alea.uniform(2.4, 4.4),
                    alea.uniform(1.2, 2.0),
                    "#2E7E52",
                    "#4E9E56",
                    "#B2DA6E",
                    alea,
                    0.8,
                )

    def lagon():
        alea = random.Random(33)
        remplir(
            rect(-1, 53.6, 60, 16),
            degrade(0, 53.6, 0, 68, "#1E7EC2", "#1EB6C6", "#8EEEDA"),
        )
        with decoupe(rect(-1, 53.6, 45, 14)):
            vagues(54.0, 67, ("#FFFFFF", "#0E86B2", "#D2FFF2"), alea, 130)
        trait(
            trace((-1, 56.4), (14, 55.8, 30, 56.6), ferme=False),
            rgba("#FFFFFF", 220),
            0.5,
        )  # récif
        remplir(
            trace(
                (-1, 65.4), (18, 64.0, 34, 60.4), (44, 58, 60, 60), (60, 72), (-1, 72)
            ),
            "#FFF2CE",
        )

    def drua(x, y, e):
        """Pirogue double à voile en pince de crabe."""
        with repere(x, y, e):
            for k in range(4):
                ligne(
                    -5 + 1.6 * k,
                    1.6 + 0.8 * k,
                    5 - 1.2 * k,
                    1.6 + 0.8 * k,
                    rgba("#FFFFFF", 150),
                    0.3,
                )
            ligne(0.4, -1, 2.0, -12.6, "#7E5236", 0.6)
            voile = trace(
                (-6.4, -2.6),
                (-6.2, -13, 3.6, -21.6),
                (3.2, -14.6, 8.4, -9.4),
                (1.6, -8.0, -6.4, -2.6),
            )
            remplir(voile, degrade(-6, 0, 8, 0, "#FFF2CE", "#F2C67E", "#D2965A"))
            with decoupe(voile):
                for k in range(6):
                    courbe(
                        -6.4,
                        -2.6,
                        -3 + 1.2 * k,
                        -10 - 1.0 * k,
                        4.4 + 0.8 * k,
                        -21 + 2.4 * k,
                        rgba("#A8663E", 150),
                        0.24,
                    )
                trait(
                    trace((-5.6, -7.0), (0, -11, 6.6, -10.6), ferme=False),
                    "#C2482E",
                    1.0,
                )
            trait(voile, "#7E4A32", 0.4)
            for dy, l, c in ((-0.6, 7.0, "#5E3A32"), (0.8, 8.4, "#8E5A3E")):
                remplir(
                    trace(
                        (-l, dy - 0.9),
                        (0, dy + 0.2, l, dy - 0.9),
                        (0.8 * l, dy + 1.0),
                        (-0.8 * l, dy + 1.0),
                    ),
                    c,
                )
            remplir(
                trace((-2.6, -0.8), (-2.4, -2.6), (0, -3.8), (2.4, -2.6), (2.6, -0.8)),
                "#D2A25E",
            )
            for px in (-4.2, 4.0):
                ovale(px, -2.4, 0.5, 0.6, "#5E3426")
                remplir(rect(px - 0.5, -1.9, 1.0, 1.4), "#F25E3E")

    # 1.3 -- Village et terrain ------------------------------------------------

    def pelouse():
        sol = trace(
            (-1, 70), (18, 66.6, 40, 64.4), (70, 62.4, 101, 64.4), (101, 101), (-1, 101)
        )
        remplir(sol, degrade(0, 63, 0, 93, "#B6E26E", "#6EC25A", "#2E9252"))
        alea = random.Random(12)
        with decoupe(sol):
            for k in range(5):  # bandes de tonte
                remplir(
                    trace(
                        (12 + 22 * k, 62),
                        (22 + 22 * k, 62),
                        (18 + 34 * (k - 0.6), 101),
                        (2 + 34 * (k - 0.6), 101),
                    ),
                    rgba("#FFFFFF", 26),
                )
            ligne(66, 63.4, 80, 93, "#FFFFFF", 1.0)  # ligne d'essai
        herbes(
            nombre(130),
            (0, 68, 100, 92),
            1.6,
            ("#3E9A52", "#8ED25E", "#DCF29E"),
            alea,
            0.3,
        )

    def bure(x, y, e):
        """Maison au haut toit de chaume."""
        with repere(x, y, e):
            ovale(0.6, 0.2, 8.6, 0.9, rgba("#1E5E3E", 130))
            remplir(
                rect(-6.4, -5.0, 12.8, 5.0),
                degrade(-6.4, 0, 6.4, 0, "#FFF6DC", "#F2DCB2", "#C29E82"),
            )
            for k in range(7):
                ligne(
                    -6.0 + 2.0 * k, -4.6, -6.0 + 2.0 * k, 0, rgba("#A2724E", 130), 0.2
                )
            remplir(rect(-1.4, -4.2, 2.8, 4.2), "#5E3A3A")
            toit = trace(
                (-8.2, -4.0),
                (-6.0, -7.6, -3.6, -14.0),
                (0, -14.8, 3.6, -14.0),
                (6.0, -7.6, 8.2, -4.0),
                (0, -3.0, -8.2, -4.0),
            )
            remplir(toit, degrade(-8, 0, 8, 0, "#EAC27E", "#C2925A", "#8E6446"))
            with decoupe(toit):
                brins = QPainterPath()
                for k in range(26 if detail else 12):
                    n = 26 if detail else 12
                    a = -1 + 2 * (k + 0.5) / n
                    brins.moveTo(3.4 * a, -14.4)
                    brins.quadTo(5.6 * a, -8, 8.2 * a, -3.2)
                trait(brins, rgba("#7E522E", 130), 0.18)
            trait(
                trace((-3.9, -14.0), (0, -14.9, 3.9, -14.0), ferme=False),
                "#7E522E",
                1.0,
            )
            for s in (-1, 1):
                ovale(4.3 * s, -14.0, 0.5, 0.5, "#FFFFFF")

    def poteaux():
        """Poteaux de rugby en bambou."""
        ovale(86, 73.0, 11, 1.0, rgba("#1E5E3E", 110))
        for x in (79.0, 93.6):
            ligne(x, 12.6, x, 73, "#7E8E3E", 1.9)
            ligne(x - 0.3, 12.6, x - 0.3, 73, "#DCDC7E", 0.9)
            for k in range(9):
                ligne(x - 0.95, 18 + 6.4 * k, x + 0.95, 18 + 6.4 * k, "#5E6E2E", 0.44)
            remplir(
                rect(x - 1.7, 63.4, 3.4, 9.8),
                degrade(x - 1.7, 0, x + 1.7, 0, "#5EC2EA", "#1E6EB2"),
            )
            remplir(rect(x - 1.7, 66.8, 3.4, 2.4), "#FFFFFF")
        ligne(78.6, 46.6, 94.0, 46.6, "#7E8E3E", 1.9)
        ligne(78.6, 46.3, 94.0, 46.3, "#DCDC7E", 0.9)
        for x in (79.0, 93.6):
            for d in (-0.8, 0, 0.8):
                ligne(x - 1.2, 46.6 + d - 0.5, x + 1.2, 46.6 + d + 0.5, "#A2623E", 0.44)

    # 1.4 -- Personnages -------------------------------------------------------

    def membre(points, largeurs, couleur):
        """Bras ou jambe, articulation arrondie."""
        p = ruban(lisser(points, 8), largeurs)
        p.addEllipse(QPointF(*points[0]), largeurs[0], largeurs[0])
        p.setFillRule(Qt.FillRule.WindingFill)
        remplir(p, couleur)

    def cheveux(boules, c):
        p = QPainterPath()
        for x, y, r in boules:
            p.addEllipse(QPointF(x, y), r, r)
        p.setFillRule(Qt.FillRule.WindingFill)
        remplir(p, c)

    def joueur(x, y, e, angle):
        """L'essai en vol plané, ballon à deux mains."""
        peau, ombre, clair = "#8E5638", "#5E342C", "#B2764A"
        with repere(x, y, e, angle):
            for d, l in ((-6.4, 11), (-1.0, 15), (4.6, 9)):  # vitesse
                trait(
                    trace(
                        (-39 - l, d + 1), (-39 - 0.4 * l, d - 0.6, -39, d), ferme=False
                    ),
                    rgba("#FFFFFF", 230),
                    0.7,
                )
            # Jambe arrière puis avant
            for pts, dy, tons in (
                ([(-13.6, -1.4), (-22.6, -5.6), (-31.0, -4.4)], -1.0, (ombre, ombre)),
                ([(-13.6, 1.4), (-23.0, 3.6), (-32.6, 1.0)], 1.0, (peau, ombre)),
            ):
                membre(pts, (3.5, 2.9, 1.8), degrade(0, -6, 0, 6, *tons))
                (kx, ky), (px, py) = pts[1], pts[2]
                membre(
                    [(0.55 * kx + 0.45 * px, 0.55 * ky + 0.45 * py), (px, py)],
                    (2.5, 2.1),
                    "#1E1A26",
                )
                for t, c in ((0.56, "#FFFFFF"), (0.66, "#FFFFFF")):
                    mx, my = kx + (px - kx) * t, ky + (py - ky) * t
                    ligne(mx + 0.3, my - 2.0, mx - 0.3, my + 2.0, c, 0.7)
                with repere(px, py, 1, 6 * dy):
                    remplir(
                        trace(
                            (1.4, -1.9),
                            (-1.6, -2.2),
                            (-3.2, -2.0, -3.4, 0.4),
                            (-4.6, 4.0, -3.6, 5.6),
                            (-2.0, 5.6, -1.4, 2.6),
                            (1.2, 2.0),
                        ),
                        degrade(-4, 0, 1, 0, "#FFD23E", "#FF8E2E"),
                    )
                    for q in range(3):
                        ligne(
                            -3.9 + 0.1 * q,
                            0.6 + 1.7 * q,
                            -4.9 + 0.1 * q,
                            0.4 + 1.7 * q,
                            "#F2F2F6",
                            0.6,
                        )
            # Short noir
            remplir(
                trace(
                    (-8.6, -5.0),
                    (-15.0, -5.2, -20.6, -7.6),
                    (-22.4, -4.4, -21.4, -1.6),
                    (-20.6, 0.2, -22.2, 1.4),
                    (-22.0, 5.4, -20.0, 6.8),
                    (-14, 5.6, -8.6, 5.0),
                ),
                degrade(0, -6, 0, 6, "#3E3A4E", "#16121E"),
            )
            # Bras du fond
            membre([(2.4, -2.4), (11.4, -1.6), (19.0, 1.4)], (2.7, 2.2, 1.5), ombre)
            # Maillot
            maillot = trace(
                (-9.6, -5.2),
                (-3.0, -6.4, 3.0, -5.4),
                (6.6, -3.4, 5.6, 1.0),
                (4.6, 5.0, 0, 5.4),
                (-5.0, 5.6, -9.6, 5.2),
                (-10.4, 0, -9.6, -5.2),
            )
            remplir(maillot, degrade(0, -6, 0, 6, "#FFFFFF", "#F2F6FA", "#AEBED6"))
            with decoupe(maillot):
                remplir(rect(-10.6, -7, 1.7, 14), "#1E1A26")
                for d in (-3.6, 3.8):
                    courbe(-9, d, -4, d + 0.8, 1, d - 0.4, rgba("#8EA2C2", 150), 0.34)
            with repere(-6.2, -0.4, 0.84, 90):  # cocotier noir
                trait(trace((0, 3.0), (0.8, 0.6, 0, -1.4), ferme=False), "#16121E", 0.8)
                for a in (-168, -140, -104, -70, -38, -10):
                    with repere(0, -1.4, 1, a):
                        remplir(
                            trace((0, 0), (1.6, -1.3, 3.2, 0.5), (1.5, 0.0, 0, 0)),
                            "#16121E",
                        )
            # Tête
            membre([(4.0, -2.6), (7.4, -4.6)], (2.4, 2.1), ombre)
            cheveux(
                [
                    (6.6, -8.2, 2.3),
                    (8.6, -9.8, 2.3),
                    (11.0, -9.8, 2.0),
                    (6.0, -5.8, 2.0),
                    (7.6, -7.0, 3.0),
                ],
                "#1A1220",
            )
            ovale(10.4, -5.8, 3.9, 4.1, degrade(6, 0, 14, 0, ombre, peau, clair))
            cheveux([(8.0, -9.0, 1.7), (10.2, -9.7, 1.6), (12.2, -9.1, 1.2)], "#1A1220")
            ligne(7.0, -8.0, 13.6, -8.4, "#FFFFFF", 0.9)
            ovale(7.2, -5.2, 0.9, 1.2, ombre)
            for px in (10.4, 13.0):
                ovale(px, -6.4, 0.9, 1.0, "#FFFFFF")
                ovale(px + 0.4, -6.3, 0.5, 0.62, "#140C12")
            ovale(12.4, -4.9, 0.9, 0.7, clair)
            remplir(
                trace(
                    (9.6, -4.0),
                    (11.6, -3.4, 13.4, -4.0),
                    (12.8, -1.6, 11.2, -1.8),
                    (9.8, -2.0, 9.6, -4.0),
                ),
                "#6E1626",
            )
            remplir(
                trace(
                    (9.8, -3.9),
                    (11.6, -3.4, 13.2, -3.9),
                    (12.8, -3.0, 11.4, -2.9),
                    (10.2, -3.0, 9.8, -3.9),
                ),
                "#FFFFFF",
            )
            # Ballon
            with repere(23.4, 2.6, 1, 8):
                ovale(
                    0, 0, 5.2, 3.3, radial(-1, -1.6, 6, "#FFFFFF", "#F2F6FA", "#A2B6D2")
                )
                for s in (-1, 1):
                    remplir(
                        trace(
                            (3.0 * s, -2.7),
                            (4.0 * s, 0, 3.0 * s, 2.7),
                            (5.2 * s, 1.6, 5.2 * s, 0),
                            (5.2 * s, -1.6, 3.0 * s, -2.7),
                        ),
                        "#1E8ED2",
                    )
                courbe(-2.6, -0.6, 0, -1.2, 2.6, -0.6, "#3E3A4E", 0.34)
                for k in range(4):
                    ligne(-1.5 + k, -1.5, -1.5 + k, -0.4, "#3E3A4E", 0.26)
            # Bras avant
            membre(
                [(1.6, 1.8), (10.6, 5.4), (19.8, 5.0)],
                (2.9, 2.3, 1.5),
                degrade(0, 1, 0, 7, peau, ombre),
            )
            manche = ruban([(0.2, 1.2), (5.6, 3.6)], (3.3, 2.9))
            manche.addEllipse(QPointF(0.2, 1.2), 3.3, 3.3)
            manche.setFillRule(Qt.FillRule.WindingFill)
            remplir(manche, degrade(0, -2, 0, 6, "#FFFFFF", "#C6D2E6"))
            ligne(6.8, 1.4, 4.6, 6.2, "#1E1A26", 0.9)
            for px, py in ((20.6, 4.8), (20.0, 0.6)):
                ovale(px, py, 1.8, 1.5, peau)
            for k in range(3):
                ligne(20.8, 4.0 + 0.9 * k, 23.0 - 0.3 * k, 3.6 + 1.0 * k, clair, 0.8)

    def natte():
        """Natte de pandanus à franges de laine."""
        tapis = trace(
            (8, 88.4), (12, 81.6), (74, 81.6), (79, 88.4), (80, 92.8), (7, 92.8)
        )
        remplir(tapis, degrade(0, 81, 0, 93, "#F6E2AE", "#E2BE7E"))
        with decoupe(tapis):
            tresse = QPainterPath()
            for k in range(48):
                tresse.moveTo(4 + 1.7 * k, 81)
                tresse.lineTo(-1 + 1.7 * k + 4, 93)
            for k in range(9):
                tresse.moveTo(4, 82 + 1.4 * k)
                tresse.lineTo(82, 82 + 1.4 * k)
            trait(tresse, rgba("#A8763E", 90), 0.22)
        franges = QPainterPath()
        for k in range(52):
            franges.addEllipse(QPointF(12.4 + 1.2 * k, 81.4), 0.62, 0.7)
        remplir(franges, "#F2385E")

    def assis(x, y, e, sens, tissu, ombre_tissu, motif, sulu, poil, pose):
        """Ancien assis en tailleur ; pose : boit, sert, claque ou regarde."""
        peau, ombre, clair = "#8E5A3C", "#5E3630", "#A8704A"
        with repere(x, y, e, 0, sens):
            halo(0, 0.6, 9.4, 1.2, "#8E5E2E", 210)
            # Sulu et pieds
            for s in (-1, 1):
                ovale(3.4 * s, 0.0, 2.4, 1.0, clair)
            remplir(
                trace(
                    (-3.6, -5.6),
                    (-9.8, -4.0, -8.8, -0.8),
                    (-5.4, 0.8, 0, -0.8),
                    (5.4, 0.8, 8.8, -0.8),
                    (9.8, -4.0, 3.6, -5.6),
                ),
                degrade(0, -6, 0, 0, mix(sulu, "#FFFFFF", 0.16), sulu),
            )
            # Chemise bula
            buste = trace(
                (-2.2, -15.2),
                (0, -14.6, 2.2, -15.2),
                (5.0, -14.6, 5.0, -11),
                (4.4, -7, 4.8, -3.6),
                (0, -2.4, -4.8, -3.6),
                (-4.4, -7, -5.0, -11),
                (-5.0, -14.6, -2.2, -15.2),
            )
            remplir(buste, degrade(-5, 0, 5, 0, tissu, tissu, ombre_tissu))
            with decoupe(buste):
                for px, py in (
                    (-3.4, -12.4),
                    (0.6, -10.4),
                    (3.8, -13.0),
                    (-2.6, -7.4),
                    (2.4, -5.8),
                    (-4.8, -4.4),
                ):
                    corolle(px, py, 1.35, 5, 40 * px, motif, tissu, 0.62)
            # Tête
            remplir(rect(-1.1, -17, 2.2, 2.6), ombre)
            cheveux(
                [
                    (-2.6, -20.6, 1.5),
                    (-1.6, -22.2, 1.6),
                    (0, -22.8, 1.7),
                    (1.6, -22.2, 1.6),
                    (2.6, -20.6, 1.5),
                    (-3.0, -19.2, 1.0),
                    (3.0, -19.2, 1.0),
                ],
                poil,
            )
            ovale(0, -19.0, 3.0, 3.3, degrade(-3, 0, 3, 0, clair, peau, ombre))
            remplir(
                trace((-0.4, -19.0), (-1.2, -17.8, 0, -17.7), (1.2, -17.8, 0.4, -19.0)),
                ombre,
            )
            for s in (-1, 1):
                if pose == "regarde":
                    ovale(1.2 * s, -19.6, 0.76, 0.84, "#FFFFFF")
                    ovale(1.2 * s, -20.0, 0.42, 0.44, "#140C12")
                    courbe(0.5 * s, -21.0, 1.3 * s, -21.8, 2.1 * s, -21.0, poil, 0.4)
                else:
                    courbe(
                        0.6 * s, -19.6, 1.3 * s, -19.0, 2.0 * s, -19.6, "#140C12", 0.4
                    )
                    courbe(0.5 * s, -20.6, 1.3 * s, -21.0, 2.1 * s, -20.5, poil, 0.4)
            courbe(-1.2, -17.0, 0, -16.2, 1.2, -17.0, "#4E1A22", 0.4)
            manche = degrade(0, -15, 0, -8, tissu, ombre_tissu)
            if pose == "boit":
                for s in (-1, 1):
                    membre(
                        [(4.0 * s, -13.0), (6.0 * s, -10.6)],
                        (1.9, 1.8),
                        tissu if s < 0 else manche,
                    )
                    membre(
                        [(6.6 * s, -9.6), (5.6 * s, -11.6), (2.8 * s, -14.0)],
                        (1.5, 1.4, 1.0),
                        clair if s < 0 else peau,
                    )
                remplir(
                    trace(
                        (-2.9, -16.8), (-2.7, -12.4, 0, -12.4), (2.7, -12.4, 2.9, -16.8)
                    ),
                    degrade(-3, 0, 3, 0, "#A2724E", "#6E4232", "#3E2222"),
                )
                ovale(0, -16.8, 2.9, 0.8, "#FFE2B2")
                ovale(0, -16.8, 2.4, 0.5, "#A2866A")
                for s in (-1, 1):
                    ovale(2.7 * s, -14.4, 1.1, 1.2, clair)
            elif pose == "sert":
                membre(
                    [(-4.0, -13.0), (-6.4, -7.4), (-3.0, -4.6)], (1.7, 1.4, 0.9), clair
                )
                membre([(-4.0, -13.0), (-5.7, -9.6)], (1.9, 1.8), tissu)
                membre(
                    [(4.0, -13.0), (8.4, -11.0), (13.0, -11.6)], (1.7, 1.4, 0.9), peau
                )
                membre([(4.0, -13.0), (7.6, -11.2)], (1.9, 1.8), manche)
                remplir(
                    trace(
                        (11.6, -13.4),
                        (11.8, -10.2, 14.0, -10.2),
                        (16.2, -10.2, 16.4, -13.4),
                        (14, -12.6, 11.6, -13.4),
                    ),
                    degrade(11.6, 0, 16.4, 0, "#8E5E46", "#3E2222"),
                )
                ovale(14, -13.3, 2.4, 0.6, "#C2A27E")
                ovale(13.0, -11.2, 1.1, 1.0, clair)
            elif pose == "claque":
                for s in (-1, 1):
                    membre(
                        [(4.0 * s, -13.0), (6.2 * s, -8.4), (0.9 * s, -9.4)],
                        (1.7, 1.4, 0.9),
                        clair if s < 0 else peau,
                    )
                    membre(
                        [(4.0 * s, -13.0), (5.8 * s, -10.0)],
                        (1.9, 1.8),
                        tissu if s < 0 else manche,
                    )
                remplir(
                    trace(
                        (-1.2, -8.2),
                        (-1.4, -11.8),
                        (0, -12.6),
                        (1.4, -11.8),
                        (1.2, -8.2),
                    ),
                    clair,
                )
                ligne(0, -8.4, 0, -12.2, ombre, 0.24)
                for a in (-150, -120, -60, -30):
                    t = math.radians(a)
                    ligne(
                        2.6 * math.cos(t),
                        -10.8 + 2.6 * math.sin(t),
                        3.7 * math.cos(t),
                        -10.8 + 3.7 * math.sin(t),
                        "#FFFFFF",
                        0.4,
                    )
            else:
                for s in (-1, 1):
                    membre(
                        [(4.0 * s, -13.0), (6.4 * s, -7.8), (1.8 * s, -6.2)],
                        (1.7, 1.4, 0.9),
                        clair if s < 0 else peau,
                    )
                    membre(
                        [(4.0 * s, -13.0), (5.9 * s, -9.6)],
                        (1.9, 1.8),
                        tissu if s < 0 else manche,
                    )
                remplir(
                    trace((-2.4, -8.2), (-2.2, -5.0, 0, -5.0), (2.2, -5.0, 2.4, -8.2)),
                    degrade(-2, 0, 2, 0, "#8E5E46", "#3E2222"),
                )
                ovale(0, -8.2, 2.4, 0.6, "#C2A27E")

    def tanoa(x, y, e):
        """Bol à kava sculpté dans un seul bloc, cordon à cauris."""
        with repere(x, y, e):
            halo(0, 0.4, 13, 1.2, "#8E5E2E", 230)
            for px in (-7.4, -2.6, 2.6, 7.4):
                remplir(
                    trace(
                        (px - 1.1, -3.4),
                        (px + 1.1, -3.4),
                        (px + 0.7, 0.3),
                        (px - 0.7, 0.3),
                    ),
                    "#5E2E26",
                )
            remplir(
                trace((-11.4, -7.6), (-10.4, -1.6, 0, -1.6), (10.4, -1.6, 11.4, -7.6)),
                degrade(-11, 0, 11, 0, "#C2723E", "#A2522E", "#5E2E26"),
            )
            ovale(0, -7.6, 11.4, 2.3, "#D28A4E")
            ovale(0, -7.5, 9.9, 1.75, degrade(-10, 0, 10, 0, "#C2AA86", "#A2866A"))
            ovale(-3.0, -7.8, 3.4, 0.4, rgba("#FFF6DC", 170))
            trait(
                trace(
                    (0, -3.0), (2.6, 0.4, 7.4, 0.4), (10.6, 0.4, 12.6, 2.2), ferme=False
                ),
                "#F2DCA6",
                0.6,
            )
            for px, py in ((3.0, -0.4), (6.6, 0.4), (10.2, 0.8), (12.8, 2.2)):
                ovale(px, py, 0.8, 0.56, "#FFFFFF")

    def tagimaucia():
        """Grappes rouges à corolles blanches, au bord du lac de Taveuni."""
        trait(trace((-1, 63), (4, 64, 9.4, 69.4), ferme=False), "#5E7E3E", 0.7)
        for x, y, a, l in (
            (-1.0, 64.4, 8, 9),
            (4.4, 65.4, 24, 9),
            (0.0, 66, 62, 10),
            (8.0, 68.4, 14, 7),
            (0, 76, 20, 8),
            (-1, 88, -20, 10),
        ):
            feuille(x, y, a, l, 0.44 * l, "#2E8E4E", "#B2E28E")
        grappe = [
            (2.6, 68.2),
            (6.4, 70.6),
            (10.0, 72.8),
            (1.6, 74.6),
            (5.6, 77.4),
            (8.4, 80.6),
            (2.4, 82.6),
            (5.4, 86.0),
        ]
        for x, y in grappe:
            ligne(x - 0.6, y - 4.6, x, y - 1.4, "#A2283E", 0.4)
        for x, y in grappe:
            for a in (200, 340, 90):
                with repere(x, y, 1, a):
                    remplir(
                        trace((0, 0), (1.4, -1.9, 3.6, 0), (1.4, 1.9, 0, 0)),
                        degrade(0, 0, 3.6, 0, "#C2143A", "#F2385E"),
                    )
            corolle(x, y + 0.4, 1.3, 5, 20, "#FFFFFF", "#FFE2B2", 0.7)
            ovale(x, y + 0.4, 0.3, 0.3, "#F2B23E")

    # 1.5 -- Frise et drapeau --------------------------------------------------

    def frise():
        """Masi : noir, brun et crème."""
        creme, noir, brun = "#F6E6C6", "#2A1C22", "#A2522E"
        remplir(rect(-1, 92.9, 102, 8), creme)
        for y in (93.4, 99.5):
            remplir(rect(-1, y, 102, 0.6), noir)
        haut, bas = QPainterPath(), QPainterPath()
        c = 100 / 14
        for k in range(15):
            x = c * k
            if k % 2:  # rosette à huit pétales
                remplir(rect(x - 0.5 * c, 94.0, c, 5.5), brun)
                corolle(x, 96.75, 2.5, 8, 22.5, creme, creme, 0.5, 0.6)
                ovale(x, 96.75, 0.5, 0.5, noir)
            else:
                for q in range(4):
                    a = x - 0.5 * c + q * c / 4
                    haut.addPath(trace((a, 94.0), (a + c / 4, 94.0), (a + c / 8, 96.4)))
                    bas.addPath(trace((a, 99.5), (a + c / 4, 99.5), (a + c / 8, 97.1)))
        remplir(haut, noir)
        remplir(bas, noir)
        for k in range(0, 15, 2):
            for q in range(3):
                x = c * k + (q - 1) * c / 4
                remplir(
                    trace((x - 0.75, 96.75), (x, 95.3), (x + 0.75, 96.75), (x, 98.2)),
                    brun,
                )
        ligne(-1, 92.9, 101, 92.9, brun, 0.5)

    def drapeau():
        l, h = 25.2, 12.6
        with cadre_drapeau(l, h):
            painter.fillRect(QRectF(0, 0, l, h), QColor("#62B5E5"))
            union_jack(l / 2, h / 2)
            x, y, w = 0.75 * l, 0.24 * h, 0.105 * l
            ecu = trace(
                (x - w, y),
                (x + w, y),
                (x + w, y + 0.3 * h),
                (x + 0.9 * w, y + 0.46 * h, x, y + 0.53 * h),
                (x - 0.9 * w, y + 0.46 * h, x - w, y + 0.3 * h),
            )
            remplir(ecu, "#FFFFFF")
            with decoupe(ecu):
                remplir(rect(x - w, y, 2 * w, 0.14 * h), "#CE1126")
                remplir(rect(x - 0.13 * w, y + 0.14 * h, 0.26 * w, 0.4 * h), "#CE1126")
                remplir(rect(x - w, y + 0.29 * h, 2 * w, 0.045 * h), "#CE1126")
                # Lion, canne, cocotier, bananes, colombe
                remplir(
                    trace(
                        (x - 1.2, y + 1.3),
                        (x - 0.7, y + 0.5),
                        (x + 0.9, y + 0.6),
                        (x + 1.3, y + 1.4),
                        (x + 0.6, y + 1.1),
                        (x - 0.5, y + 1.1),
                    ),
                    "#FFD25E",
                )
                ovale(x - 1.1, y + 0.6, 0.45, 0.45, "#FFD25E")
            for dx in (-0.72, -0.5, -0.3):
                ligne(
                    x + dx * w, y + 0.17 * h, x + dx * w, y + 0.27 * h, "#2E8E4E", 0.26
                )
            ligne(
                x + 0.56 * w, y + 0.2 * h, x + 0.56 * w, y + 0.28 * h, "#7E5236", 0.24
            )
            ovale(x + 0.56 * w, y + 0.19 * h, 0.7, 0.36, "#2E8E4E")
            ovale(x - 0.5 * w, y + 0.4 * h, 0.6, 0.34, "#A2C2DA")
            ovale(x + 0.5 * w, y + 0.39 * h, 0.4, 0.6, "#E2C22E")
            trait(ecu, "#8E1E2E", 0.14)

    # 1.6 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        montagnes()
        lagon()
        drua(8.6, 62.0, 0.86)
        pelouse()
        for x, y, e in ((35.0, 69.4, 0.8), (62.0, 68.0, 0.9)):
            bure(x, y, e)
        for x, pied, hx, hy, e in (
            (50.0, 67.6, 51.0, 50.6, 0.9),
            (72.6, 67.0, 71.0, 47.0, 1.0),
            (99.6, 70.0, 98.0, 34.0, 1.5),
        ):
            palmier(x, pied, hx, hy, e, int(x), ("#1E7E46", "#3EA24E", "#7EC24E"))
        poteaux()
        natte()
        assis(
            33.0,
            84.6,
            0.86,
            1,
            "#1EA2A2",
            "#0E6E7E",
            "#FFF2B2",
            "#5E3E6E",
            "#E2DCE2",
            "claque",
        )
        assis(
            57.0,
            84.6,
            0.86,
            1,
            "#8E4EB2",
            "#5E2E82",
            "#FFD2EE",
            "#2E4E7E",
            "#2E2630",
            "regarde",
        )
        assis(
            20.0,
            91.4,
            1.0,
            1,
            "#F2383E",
            "#B21E3E",
            "#FFFFFF",
            "#3E5E4E",
            "#C2BAC6",
            "sert",
        )
        assis(
            71.4,
            91.4,
            1.0,
            -1,
            "#FF9A2E",
            "#D2622E",
            "#FFFBD2",
            "#4E2E3E",
            "#F2F2F6",
            "boit",
        )
        tanoa(46.0, 91.0, 1.0)
        joueur(48.6, 46.0, 0.98, 9)
        tagimaucia()
        assombrir_bords("#0E4E4E", 60)
        frise()
        drapeau()
    finally:
        painter.restore()
