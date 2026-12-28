################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.094 – Guadeloupe                                                         #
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


def draw_guadeloupe_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    Fête des Cuisinières à Pointe-à-Pitre : les cuisinières défilent en grande tenue,
    le panier au bras, au son du gwoka. Derrière la première, un ti-racoun tire par la
    queue un ouassou qui s'agrippe à l'anse. En face, la Soufrière fume au-dessus des
    chutes du Carbet ; la frise aligne marmites, piments et crabes.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (88.0, 9.0)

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

    def voilier(
        x, y, e, grand="#FFF6E2", foc="#F7B79C", coque="#B53A3E", eau="#0A4668"
    ):
        ovale(x, y + 0.3 * e, 2.6 * e, 0.34 * e, rgba(eau, 130))
        for h in (0.6, 1.6, 2.6):
            ligne(
                x - 0.9 * e,
                y + h * e,
                x + 1.1 * e,
                y + h * e,
                rgba(grand, 120),
                0.2 * e,
            )
        ligne(x, y - 0.4 * e, x, y - 6.6 * e, "#6B4A44", 0.18 * e)
        remplir(
            trace(
                (x + 0.25 * e, y - 6.4 * e),
                (x + 2.0 * e, y - 3.4 * e, x + 2.5 * e, y - 1.1 * e),
                (x + 0.25 * e, y - 1.0 * e),
            ),
            grand,
        )
        remplir(
            trace(
                (x - 0.25 * e, y - 5.7 * e),
                (x - 1.6 * e, y - 3.0 * e, x - 1.9 * e, y - 1.1 * e),
                (x - 0.25 * e, y - 1.0 * e),
            ),
            foc,
        )
        remplir(
            trace(
                (x - 2.3 * e, y - 0.7 * e),
                (x + 2.6 * e, y - 0.8 * e),
                (x + 1.7 * e, y + 0.35 * e),
                (x - 1.6 * e, y + 0.35 * e),
            ),
            coque,
        )
        ligne(x - 2.3 * e, y - 0.7 * e, x + 2.6 * e, y - 0.8 * e, "#FFF3DC", 0.24 * e)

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

    # 1.2 -- Ciel d'alizé, Soufrière et chutes du Carbet -----------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 60),
            degrade(0, 0, 0, 54, "#0E8EE2", "#3EB6F2", "#92E2F6", "#E2FBEE"),
        )
        x, y = SOLEIL
        rayons(x, y, 22, 90, "#FFFFFF", 70)
        halo(x, y, 20, 20, "#FFFBD2", 240)
        ovale(x, y, 5.2, 5.2, "#FFF6B2")
        alea = random.Random(971)
        nuage(46.0, 22.0, 6.4, 5.4, "#FFFFFF", "#F2FBFF", "#A2DAF2", alea, 24)
        nuage(96.0, 27.0, 7.0, 5.4, "#FFFFFF", "#F2FBFF", "#A2DAF2", alea, 24)
        volee([(54, 12, 1.0), (58.6, 9.6, 0.8), (62, 13.4, 0.7)], "#1E5E8E")

    def soufriere():
        alea = random.Random(1467)
        for k, (x, y, r) in enumerate(
            ((73.0, 17.4, 2.0), (75.4, 14.4, 2.6), (78.6, 11.6, 3.0), (82.0, 8.8, 2.4))
        ):  # fumerolle
            halo(x, y, 1.7 * r, 1.3 * r, "#FFFFFF", 240 - 34 * k)
        montagne(
            (
                (44, 47),
                (52, 40),
                (57, 41.4),
                (64, 27.6),
                (67.4, 25.4),
                (71.4, 19.0),
                (76.0, 23.0),
                (80.4, 24.4),
                (90, 36),
                (96, 33.6),
                (104, 40),
            ),
            52,
            "#7EC25E",
            "#1E7A5E",
            alea,
            ("#C2A07E", "#7E5E5A"),
            27.0,
            0.7,
        )
        versant = trace(
            (44, 52),
            (52, 44.4, 62, 41.0),
            (72, 38.4, 84, 41.4),
            (94, 43.8, 104, 42),
            (104, 53),
            (44, 53),
        )
        remplir(versant, degrade(0, 38, 0, 53, "#4EAE5E", "#1E7E56", "#0E5E56"))
        with decoupe(versant):
            for _ in range(nombre(170) if detail else 60):  # forêt tropicale
                x, y = alea.uniform(44, 101), alea.uniform(39, 53)
                r = alea.uniform(0.8, 1.9)
                ovale(
                    x,
                    y,
                    r,
                    0.75 * r,
                    rgba(
                        alea.choice(
                            ("#6ECA5E", "#2E9E5E", "#127052", "#4EB666", "#A2DC6E")
                        ),
                        190,
                    ),
                )
        for x, y1, y2, l in (
            (69.6, 30.6, 38.0, 0.9),
            (72.2, 40.2, 48.8, 1.3),
        ):  # les deux grandes chutes
            remplir(
                trace(
                    (x - 1.5 * l, y1 - 0.5),
                    (x + 1.6 * l, y1 - 0.5),
                    (x + 2.2 * l, y2),
                    (x - 2.0 * l, y2),
                ),
                rgba("#2E5E4E", 200),
            )
            remplir(
                trace(
                    (x - 0.5 * l, y1),
                    (x + 0.5 * l, y1),
                    (x + 0.95 * l, y2),
                    (x - 0.85 * l, y2),
                ),
                "#FFFFFF",
            )
            for d in (-0.3, 0.2):
                ligne(x + d * l, y1 + 1, x + 1.5 * d * l, y2 - 0.4, "#A2DEF2", 0.2 * l)
            for d in (-1.2, 0, 1.2):
                ovale(x + d * l, y2, 1.2 * l, 0.6 * l, rgba("#FFFFFF", 210))

    def rade():
        """Petit Cul-de-sac marin et canots saintois."""
        alea = random.Random(12)
        remplir(
            rect(40, 52, 62, 14), degrade(0, 52, 0, 66, "#12A6CE", "#2ED2D6", "#A2F2DE")
        )
        vagues(52.6, 64, ("#FFFFFF", "#C2FBF2", "#0E8EC2"), alea, 110, 42, 101)
        for x, y, e, c, v in (
            (52.6, 57.4, 0.86, "#E23A4E", "#FFFFFF"),
            (94.6, 55.4, 0.6, "#FFC22E", "#FFF2D2"),
        ):
            voilier(x, y, e, v, "#FFD23E", c, "#0E7EA8")

    # 1.3 -- Rue et cases créoles ----------------------------------------------

    def case(x, l, y1, mur, volet, toit, alea):
        """Maison à galerie : balcon de fer, volets et toit de tôle."""
        y0 = 70
        d = x + l
        remplir(
            rect(x, y1, l, y0 - y1),
            degrade(
                x, 0, d, 0, mix(mur, "#FFFFFF", 0.3), mur, mix(mur, "#8E4E7E", 0.2)
            ),
        )
        m = 0.5 * (y1 + y0) - 1.0
        # Fenêtres du haut et portes du bas
        n = 2 if l < 15 else 3
        for k in range(n):
            cx = x + l * (k + 0.5) / n
            w = 0.2 * l / n
            for a, b in ((y1 + 4.4, m - 1.4), (m + 4.6, y0 - 3.0)):
                remplir(rect(cx - w, a, 2 * w, b - a), "#4E3A5E")
                for s in (-1, 1):
                    remplir(
                        rect(
                            cx + s * w if s > 0 else cx - 1.9 * w,
                            a - 0.2,
                            0.9 * w,
                            b - a + 0.4,
                        ),
                        volet,
                    )
                    for q in range(6):
                        yy = a + (b - a) * (q + 0.5) / 6
                        ligne(
                            cx + s * 1.1 * w,
                            yy,
                            cx + s * 1.75 * w,
                            yy,
                            mix(volet, "#1E1E4E", 0.3),
                            0.16,
                        )
                trait(rect(cx - w, a, 2 * w, b - a), "#FFFFFF", 0.3)
        # Balcon ouvragé
        remplir(rect(x - 0.6, m, l + 1.2, 0.8), "#FFFFFF")
        remplir(rect(x - 0.6, m + 0.8, l + 1.2, 1.4), rgba("#4E3A5E", 90))
        for k in range(int(l / 1.1) + 1):
            xx = x + 1.1 * k
            ligne(xx, m - 3.4, xx, m, "#FFFFFF", 0.22)
            ovale(xx + 0.55, m - 1.8, 0.34, 0.5, "#FFFFFF")
        ligne(x - 0.6, m - 3.4, d + 0.6, m - 3.4, "#FFFFFF", 0.46)
        for k in range(n + 1):
            xx = x + 0.3 + (l - 0.6) * k / n
            ligne(xx, y1, xx, y0, "#FFFFFF", 0.5)
        # Toit à lucarne
        remplir(
            trace(
                (x - 1.4, y1 + 0.5),
                (x + 1.0, y1 - 6.4),
                (d - 1.0, y1 - 6.4),
                (d + 1.4, y1 + 0.5),
            ),
            degrade(0, y1 - 6.4, 0, y1, mix(toit, "#FFFFFF", 0.25), toit),
        )
        for k in range(int(l / 1.2)):
            t = (k + 0.5) / int(l / 1.2)
            ligne(
                x + 1 + (l - 2) * t,
                y1 - 6.2,
                x - 1.2 + (l + 2.4) * t,
                y1 + 0.3,
                mix(toit, "#5E1E3E", 0.35),
                0.18,
            )
        c = x + l / 2
        remplir(rect(c - 1.7, y1 - 4.6, 3.4, 3.6), mur)
        remplir(rect(c - 0.8, y1 - 3.8, 1.6, 2.6), volet)
        remplir(trace((c - 2.3, y1 - 4.4), (c, y1 - 6.9), (c + 2.3, y1 - 4.4)), toit)
        frange = [(x - 1.4, y1 + 0.4)]
        for k in range(int(l / 0.9)):  # lambrequin
            a = x - 1.4 + (l + 2.8) * k / int(l / 0.9)
            b = x - 1.4 + (l + 2.8) * (k + 1) / int(l / 0.9)
            frange += [((a + b) / 2, y1 + 1.7), (b, y1 + 0.4)]
        remplir(trace(*frange), "#FFFFFF")

    def rue():
        alea = random.Random(4)
        remplir(
            rect(-1, 63.6, 102, 38),
            degrade(0, 63, 0, 94, "#FFE8BE", "#F6C48E", "#D8906E"),
        )
        remplir(
            rect(44, 63.6, 58, 1.5), degrade(0, 63.6, 0, 65.1, "#FFFFFF", "#C2A89E")
        )  # quai
        case(-3.0, 15.8, 32.0, "#FF8E8E", "#FFFFFF", "#D83E4E", alea)
        case(12.6, 19.4, 29.0, "#8EE2D6", "#FF7E4E", "#E2583E", alea)
        case(32.0, 13.2, 33.4, "#FFDA5E", "#2E7ED2", "#C23A5E", alea)
        remplir(rect(-1, 69.6, 46.6, 1.2), "#FFF6E2")
        for j in range(9):  # pavés
            y = 71 + 0.34 * j * (j + 5) * 0.62
            ligne(-1, y, 101, y, rgba("#A8624E", 80), 0.2)
            for k in range(26):
                x = 50 + (k - 12.5 + 0.5 * (j % 2)) * (4 + 0.75 * j)
                ligne(
                    x,
                    y,
                    x + 0.1 * (x - 50) * 0.3,
                    y + 0.42 * (j + 3),
                    rgba("#A8624E", 70),
                    0.18,
                )
        for _ in range(nombre(90)):  # confettis
            x, y = alea.uniform(0, 100), alea.uniform(74, 93)
            ovale(
                x,
                y,
                0.42,
                0.24,
                alea.choice(("#E2283E", "#FFD23E", "#2E9ED2", "#FFFFFF", "#2EB27E")),
            )

    def guirlandes():
        teintes = ("#E2283E", "#FFD23E", "#1EA25E", "#FFFFFF", "#F26E1E", "#8E3EC2")
        for x1, y1, cx, cy, x2, y2, n in (
            (38.0, 28.0, 70, 45.0, 101, 24.0, 17),
            (43.0, 40.0, 74, 56.0, 101, 38.0, 16),
        ):
            courbe(x1, y1, cx, cy, x2, y2, "#7E3E5E", 0.24)
            for k in range(n):
                t = (k + 0.5) / n
                x = (1 - t) ** 2 * x1 + 2 * t * (1 - t) * cx + t * t * x2
                y = (1 - t) ** 2 * y1 + 2 * t * (1 - t) * cy + t * t * y2
                remplir(
                    trace((x - 1.15, y), (x + 1.15, y), (x + 0.1, y + 2.9)),
                    teintes[k % 6],
                )

    # 1.4 -- Cuisinières -------------------------------------------------------

    def panier(x, y, e):
        """Panier garni : ananas, piments, christophines et poisson."""
        with repere(x, y, e):
            ovale(0, -7.0, 7.4, 1.7, "#6E3A1E")
            # Ananas
            for k in range(7):
                feuille(
                    -3.4,
                    -14.0,
                    -90 + 24 * (k - 3),
                    5.0 - 0.5 * abs(k - 3),
                    0.7,
                    ("#2E9E4E", "#5EC25E")[k % 2],
                    "#1E6E3E",
                )
            ovale(
                -3.4,
                -10.6,
                2.6,
                4.0,
                degrade(-6, 0, -1, 0, "#FFD24E", "#F2A22E", "#B2621E"),
            )
            for k in range(5):
                ligne(
                    -5.8,
                    -13.0 + 1.5 * k,
                    -1.2,
                    -11.6 + 1.5 * k,
                    rgba("#8E4A12", 150),
                    0.2,
                )
                ligne(
                    -5.8,
                    -11.6 + 1.5 * k,
                    -1.2,
                    -13.0 + 1.5 * k,
                    rgba("#8E4A12", 150),
                    0.2,
                )
            for px, py, c in (
                (0.6, -8.4, "#A2D65E"),
                (3.4, -8.2, "#C2E27E"),
            ):  # christophines
                ovale(
                    px,
                    py,
                    1.9,
                    2.3,
                    degrade(0, py - 2, 0, py + 2, mix(c, "#FFFFFF", 0.4), c, "#5E9E3E"),
                )
            for px, py, a, c in (
                (-6.0, -8.4, 205, "#E2283E"),
                (5.6, -7.8, -20, "#FFC22E"),
                (1.8, -10.4, -70, "#E2283E"),
            ):  # piments
                with repere(px, py, 1, a):
                    remplir(
                        trace((0, -0.9), (2.4, -1.3, 4.4, 0.7), (1.8, 1.3, 0, 0.9)),
                        degrade(0, -1, 0, 1, mix(c, "#FFFFFF", 0.35), c),
                    )
                    ligne(-0.9, -0.3, 0.1, 0, "#2E9E4E", 0.5)
            fond = trace(
                (-7.6, -7.0),
                (-7.0, -1.6, -4.4, 0),
                (0, 1.0, 4.4, 0),
                (7.0, -1.6, 7.6, -7.0),
                (0, -4.2, -7.6, -7.0),
            )
            remplir(fond, degrade(-7, 0, 7, 0, "#F2C27E", "#D29A52", "#8E5A2E"))
            with decoupe(fond):
                for j in range(5):
                    for k in range(12):
                        if (j + k) % 2:
                            ovale(
                                -7 + 1.28 * k,
                                -5.0 + 1.3 * j + 0.03 * (k - 5.5) ** 2 * -1,
                                0.62,
                                0.5,
                                rgba("#8E5A2E", 170),
                            )
            trait(
                trace((-7.6, -7.0), (0, -4.2, 7.6, -7.0), ferme=False), "#FFE2A8", 0.9
            )

    def anse():
        """Anse du panier, passée sur la main de la cuisinière."""
        arc = trace(
            (34.6, 63.4),
            (35.2, 57.0, 40.4, 57.0),
            (47.4, 57.0, 48.6, 63.4),
            ferme=False,
        )
        trait(arc, "#B2743E", 1.1)
        trait(arc, "#F2C27E", 0.45)

    def fleurs_robe(contour, zone, pas, petales, coeur, r):
        x1, y1, x2, y2 = zone
        with decoupe(contour):
            for j in range(int((y2 - y1) / pas) + 1):
                for i in range(int((x2 - x1) / pas) + 1):
                    x, y = x1 + pas * (i + 0.5 * (j % 2)), y1 + pas * j
                    for k in range(5):
                        t = math.radians(72 * k + 30 * i)
                        ovale(
                            x + r * math.cos(t),
                            y + r * math.sin(t),
                            0.62 * r,
                            0.62 * r,
                            petales,
                        )
                    ovale(x, y, 0.5 * r, 0.5 * r, coeur)

    def cuisiniere(
        x,
        y,
        e,
        soie,
        sombre,
        fleur,
        coeur,
        peau="#9E5E3E",
        ombre="#6E3A2E",
        bras_leve=True,
    ):
        """Grande robe relevée sur le jupon de dentelle, tablier brodé et coiffe nouée."""
        with repere(x, y, e):
            halo(0, 0.4, 16, 1.6, "#7E3E4E", 210)
            for px in (-6.4, 3.0):  # souliers
                remplir(
                    trace(
                        (px + 2.2, 0.2),
                        (px - 2.4, 0.3),
                        (px - 2.6, -1.0, px - 0.6, -1.6),
                        (px + 2.2, -1.8),
                    ),
                    "#FFFFFF",
                )
            jupon = trace(
                (-5, -20),
                (-11.6, -8, -13.4, -1.6),
                (-10.6, -0.4, -8.4, -1.4),
                (-6, 0, -3.4, -1.0),
                (-1, 0.2, 1.6, -0.9),
                (4.4, 0.2, 7, -1.0),
                (10, 0, 12.4, -1.6),
                (10, -10, 4, -20),
            )
            remplir(jupon, degrade(-13, 0, 12, 0, "#FFFFFF", "#F2F2FF", "#C2BEE2"))
            with decoupe(jupon):
                for k in range(26):
                    ovale(-13 + k, -2.6 + 0.3 * math.sin(k), 0.3, 0.36, "#9E9AD2")
                    ovale(-12.6 + k, -4.6 + 0.3 * math.sin(k), 0.2, 0.24, "#9E9AD2")
            robe = trace(
                (-3.8, -28.4),
                (-9.0, -20, -12.4, -8.4),
                (-8.0, -5.6, -4.6, -7.6),
                (-1.0, -3.4, 5.0, -3.4),
                (11.0, -2.0, 15.8, -2.0),
                (13.0, -18, 3.9, -28.4),
            )
            remplir(
                robe,
                degrade(-12, -10, 15, -4, mix(soie, "#FFFFFF", 0.28), soie, sombre),
            )
            fleurs_robe(robe, (-12, -26, 16, -2), 4.3, fleur, coeur, 0.62)
            for x2, y2, cx in ((-4.6, -7.6, -4.6), (5.0, -3.4, 2.6), (10.4, -2.4, 7.6)):
                courbe(0.24 * x2, -27.4, cx, -18, x2, y2, rgba(sombre, 190), 0.5)
            # Tablier brodé du gril de saint Laurent
            tablier = trace(
                (-3.4, -28.2),
                (-7.6, -20, -8.6, -11.4),
                (-5.8, -9.4, -3.0, -10.2),
                (0, -8.6, 2.6, -10.4),
                (3.6, -19, 2.6, -28.2),
            )
            remplir(tablier, degrade(-8, 0, 3, 0, "#FFFFFF", "#FFFBEE", "#E2D6E8"))
            trait(
                trace(
                    (-8.6, -11.4),
                    (-5.8, -9.4, -3.0, -10.2),
                    (0, -8.6, 2.6, -10.4),
                    ferme=False,
                ),
                "#FFD23E",
                0.7,
            )
            trait(rect(-4.9, -19.4, 4.4, 3.8), "#D22E4E", 0.5)
            for k in range(1, 4):
                ligne(-4.9 + 1.1 * k, -19.4, -4.9 + 1.1 * k, -15.6, "#D22E4E", 0.36)
            ligne(-2.7, -15.6, -2.7, -12.8, "#D22E4E", 0.6)

            def membre(points, largeurs):
                m = ruban(lisser(points, 8), largeurs)
                m.addEllipse(QPointF(*points[0]), largeurs[0], largeurs[0])
                m.setFillRule(Qt.FillRule.WindingFill)
                return m

            # Bras tendu vers la foule
            if bras_leve:
                remplir(
                    membre(
                        [(-4.2, -39.4), (-10.0, -37.2), (-13.4, -44.0)], (1.5, 1.3, 0.9)
                    ),
                    degrade(-13, 0, -4, 0, mix(peau, "#FFD2A2", 0.3), peau),
                )
                main = [(-13.5, -44.2), (-13.9, -46.6)]
                for a in (-118, -100, -82, -64):
                    t = math.radians(a)
                    ligne(
                        -13.7,
                        -45.4,
                        -13.7 + 2.6 * math.cos(t),
                        -45.4 + 2.6 * math.sin(t),
                        mix(peau, "#FFD2A2", 0.3),
                        0.72,
                    )
                ligne(-13.7, -45.0, -12.0, -46.0, mix(peau, "#FFD2A2", 0.3), 0.72)
                remplir(ruban(main, (0.9, 1.15)), mix(peau, "#FFD2A2", 0.3))
            else:
                remplir(
                    membre(
                        [(-4.2, -39.4), (-8.4, -34.0), (-4.6, -29.6)], (1.5, 1.3, 0.9)
                    ),
                    peau,
                )
            # Corsage, fichu et collier d'or
            buste = trace(
                (-3.8, -28.0),
                (-5.2, -34, -5.4, -40.6),
                (0, -42.6, 5.4, -40.6),
                (5.2, -34, 3.9, -28.0),
            )
            remplir(
                buste, degrade(-5, 0, 5, 0, mix(soie, "#FFFFFF", 0.28), soie, sombre)
            )
            fleurs_robe(buste, (-5, -40, 6, -28), 3.4, fleur, coeur, 0.5)
            remplir(
                trace(
                    (-1.7, -46.4),
                    (1.7, -46.4),
                    (2.0, -42.0),
                    (3.8, -41.2),
                    (0, -36.6),
                    (-3.8, -41.2),
                    (-2.0, -42.0),
                ),
                degrade(0, -46, 0, -39, ombre, peau),
            )
            for s in (-1, 1):  # fichu croisé
                remplir(
                    trace(
                        (3.0 * s, -41.8),
                        (6.6 * s, -41.2),
                        (6.2 * s, -37.6),
                        (-0.8 * s, -31.6),
                        (-1.2 * s, -34.0),
                    ),
                    "#FFFFFF" if s < 0 else "#F2EAF6",
                )
            for j, r in ((0, 3.0), (1, 4.1)):
                for k in range(11):
                    t = math.radians(18 + 14.4 * k)
                    ovale(
                        r * math.cos(t),
                        -42.2 + 1.16 * r * math.sin(t),
                        0.5,
                        0.5,
                        "#FFC61E",
                    )
                    ovale(
                        r * math.cos(t) - 0.12,
                        -42.4 + 1.16 * r * math.sin(t),
                        0.16,
                        0.16,
                        "#FFFBD2",
                    )
            # Visage de trois quarts, coiffe à pointes
            visage = trace(
                (-3.9, -50.4),
                (-4.0, -54.4, 0, -54.4),
                (4.0, -54.4, 3.9, -50.4),
                (3.7, -46.2, 0, -44.6),
                (-3.7, -46.2, -3.9, -50.4),
            )
            remplir(
                visage, degrade(-4, 0, 4, 0, mix(peau, "#FFD2A2", 0.34), peau, ombre)
            )
            for s in (-1, 1):
                courbe(1.0 * s, -50.0, 1.95 * s, -51.0, 2.9 * s, -50.0, "#2E161E", 0.5)
                courbe(1.0 * s, -51.9, 2.0 * s, -52.6, 3.0 * s, -51.8, "#2E161E", 0.36)
                ovale(2.6 * s, -48.4, 0.95, 0.6, rgba("#F25E4E", 120))
                for q in range(3):
                    ovale(
                        4.1 * s,
                        -48.4 + 1.1 * q,
                        0.62 - 0.08 * q,
                        0.62 - 0.08 * q,
                        "#FFC61E",
                    )
            courbe(-0.6, -48.7, 0, -48.2, 0.6, -48.7, ombre, 0.34)
            remplir(
                trace(
                    (-1.9, -47.6),
                    (0, -46.9, 1.9, -47.6),
                    (1.2, -45.6, 0, -45.6),
                    (-1.2, -45.6, -1.9, -47.6),
                ),
                "#B21E3E",
            )
            remplir(
                trace(
                    (-1.5, -47.4),
                    (0, -46.8, 1.5, -47.4),
                    (0.8, -46.3, 0, -46.3),
                    (-0.8, -46.3, -1.5, -47.4),
                ),
                "#FFFFFF",
            )
            for bx, by, dx in (
                (-3.4, -61.4, -1.0),
                (0.6, -62.6, 0.2),
                (4.2, -60.4, 1.6),
            ):  # pointes nouées
                remplir(
                    trace(
                        (bx * 0.4 - 1.3, -56.2),
                        (bx - 0.6, -59.4, bx + dx, by),
                        (bx + 1.6, -59.0, bx * 0.4 + 1.6, -56.2),
                    ),
                    degrade(0, -62, 0, -56, "#FFE27E", "#FFB21E", "#D2761E"),
                )
            coiffe = trace(
                (-4.5, -51.4),
                (-5.2, -57.4, 0, -57.8),
                (5.2, -57.4, 4.5, -51.4),
                (0, -54.6, -4.5, -51.4),
            )
            remplir(coiffe, degrade(-5, 0, 5, 0, "#FFE27E", "#FFC22E", "#D2761E"))
            with decoupe(coiffe):
                for k in range(-3, 4):
                    ligne(1.5 * k - 1, -59, 1.5 * k + 0.4, -50, rgba(soie, 210), 0.34)
                for k in range(4):
                    courbe(
                        -5,
                        -52.0 - 1.6 * k,
                        0,
                        -55.4 - 1.6 * k,
                        5,
                        -52.0 - 1.6 * k,
                        rgba("#FFFFFF", 190),
                        0.28,
                    )

    def bras_au_panier(x, y, e, soie, peau="#9E5E3E"):
        with repere(x, y, e):
            m = ruban(
                lisser([(4.4, -39.2), (8.8, -32.4), (14.2, -34.6)], 8), (1.6, 1.4, 0.95)
            )
            m.addEllipse(QPointF(4.4, -39.2), 1.6, 1.6)
            m.setFillRule(Qt.FillRule.WindingFill)
            remplir(m, degrade(4, 0, 15, 0, peau, mix(peau, "#FFD2A2", 0.24)))
            for px, py, rx in ((5.0, -38.4, 2.4), (-5.0, -38.6, 0)):  # manche ballon
                if rx:
                    ovale(
                        px,
                        py,
                        rx,
                        2.7,
                        degrade(0, py - 2, 0, py + 2, mix(soie, "#FFFFFF", 0.3), soie),
                    )
                    ovale(px + 1.1, py + 2.3, 1.9, 0.8, "#FFFFFF")
            ovale(14.4, -34.8, 1.35, 1.2, mix(peau, "#FFD2A2", 0.24))
            for k in range(3):
                ligne(13.6 + 0.6 * k, -35.6, 13.8 + 0.6 * k, -33.8, "#7E4632", 0.18)
            for q in (0.0, 0.8):
                ligne(
                    11.6 + q,
                    -34.8 - 0.2 * q,
                    12.0 + q,
                    -32.8 - 0.2 * q,
                    "#FFC61E",
                    0.42,
                )

    # 1.5 -- Tambouyé, ouassou et ti-racoun ------------------------------------

    def tambouye(x, y, e):
        """Joueur de gwoka, assis à cheval sur le fût."""
        peau, ombre = "#7E4A36", "#4E2A2A"
        with repere(x, y, e):
            halo(0, 0.4, 14, 1.6, "#7E3E4E", 200)
            for s in (-1, 1):
                jambe = ruban(
                    [(2.6 * s, -15.6), (9.6 * s, -13.4), (9.0 * s, -1.4)],
                    (3.0, 2.7, 1.8),
                )
                remplir(jambe, degrade(-10, 0, 10, 0, "#FFFFFF", "#DCE6F6", "#A2AED2"))
                ovale(9.8 * s, -0.6, 2.8, 1.2, "#5E2E2E")
            buste = trace(
                (-5.4, -14),
                (-6.2, -22, -6.4, -26.6),
                (0, -29.4, 6.4, -26.6),
                (6.2, -22, 5.4, -14),
            )
            remplir(buste, degrade(-6, 0, 6, 0, "#FF9E3E", "#F2622E", "#B22E3E"))
            with decoupe(buste):
                for i in range(5):
                    for j in range(5):
                        remplir(
                            etoile(
                                -5 + 2.6 * i + 1.3 * (j % 2), -27 + 3 * j, 0.8, 0.45, 5
                            ),
                            "#FFE27E",
                        )
            ovale(0, -9.0, 8.4, 8.6, degrade(-8, 0, 8, 0, "#C2763E", "#7E3E1E"))
            ovale(
                0, -9.0, 7.0, 7.2, radial(-1, -10, 9, "#FFFBEE", "#F6E2BE", "#D2A87E")
            )
            for k in range(10):
                t = math.tau * k / 10
                ligne(
                    7.0 * math.cos(t),
                    -9 + 7.2 * math.sin(t),
                    8.4 * math.cos(t),
                    -9 + 8.6 * math.sin(t),
                    "#FFF2D2",
                    0.4,
                )
            for s in (-1, 1):
                m = ruban(
                    lisser(
                        [
                            (5.4 * s, -25.4),
                            (9.4 * s, -18.4),
                            (3.2 * s, -11.6 if s > 0 else -13.6),
                        ],
                        8,
                    ),
                    (1.9, 1.5, 1.1),
                )
                m.addEllipse(QPointF(5.4 * s, -25.4), 1.9, 1.9)
                m.setFillRule(Qt.FillRule.WindingFill)
                remplir(m, degrade(-9, 0, 9, 0, "#A2664A", peau, ombre))
                ovale(2.8 * s, -11.2 if s > 0 else -13.2, 1.9, 1.3, "#A2664A")
                ovale(5.4 * s, -25.0, 2.5, 2.5, "#F2722E" if s < 0 else "#C23A3E")
            remplir(rect(-1.5, -30.4, 3, 3), ombre)
            ovale(0, -33.0, 3.7, 4.2, degrade(-4, 0, 4, 0, "#A2664A", peau, ombre))
            for s in (-1, 1):
                courbe(0.8 * s, -33.4, 1.6 * s, -34.2, 2.4 * s, -33.4, "#1E0E16", 0.5)
            remplir(
                trace((-1.7, -31.6), (0, -31.0, 1.7, -31.6), (0, -29.2, -1.7, -31.6)),
                "#FFFFFF",
            )
            ovale(0, -35.6, 7.4, 1.7, "#E2B25E")
            remplir(
                trace(
                    (-3.7, -35.8),
                    (-3.6, -40.2, 0, -40.0),
                    (3.6, -40.2, 3.7, -35.8),
                    (0, -34.8, -3.7, -35.8),
                ),
                degrade(-4, 0, 4, 0, "#FFE8A8", "#E2B25E"),
            )
            trait(
                trace((-3.7, -36.4), (0, -35.3, 3.7, -36.4), ferme=False),
                "#E2283E",
                0.9,
            )

    def ouassou(x, y, e, angle):
        """Grande crevette de rivière : tête à gauche, longues pinces en avant."""
        vif, moyen, ombre = "#FF8E5E", "#F2482E", "#A81E2E"
        with repere(x, y, e, angle):
            for s, points in (
                (-1, [(-5.4, -0.6), (-9.6, -4.2), (-12.6, -1.8)]),
                (1, [(-5.4, 0.6), (-9.2, 3.8), (-12.8, 1.6)]),
            ):
                remplir(ruban(lisser(points, 6), (0.5, 0.55, 0.7)), moyen)
                px, py = points[-1]
                for d in (-0.75, 0.75):
                    remplir(
                        trace(
                            (px + 1.2, py + 0.5 * d),
                            (px - 1.4, py + 2.0 * d, px - 3.6, py + 0.3 * d),
                            (px - 1.6, py + 0.5 * d, px + 1.2, py + 0.1 * d),
                        ),
                        vif if d < 0 else moyen,
                    )
            for k in range(4):
                courbe(
                    -3.6 + 1.5 * k,
                    1.4,
                    -4.4 + 1.6 * k,
                    3.4,
                    -5.4 + 1.9 * k,
                    4.2,
                    ombre,
                    0.34,
                )
            courbe(-6.4, -1.0, -9.0, -8.0, -3.0, -9.6, ombre, 0.24)
            courbe(-6.4, -0.6, -11.4, -6.4, -8.4, -10.4, ombre, 0.24)
            for k in range(5, -1, -1):  # abdomen annelé
                t = k / 5
                ovale(
                    1.6 + 8.0 * t,
                    0.2 + 1.2 * t * t,
                    1.5,
                    2.0 - 0.7 * t,
                    degrade(0, -2, 0, 3, vif, moyen, ombre),
                )
                trait(
                    trace(
                        (1.0 + 8.0 * t, -1.6 + 1.6 * t),
                        (0.4 + 8.0 * t, 0.2 + 1.0 * t, 1.0 + 8.0 * t, 2.0 + 0.2 * t),
                        ferme=False,
                    ),
                    ombre,
                    0.24,
                )
            for a in (-34, -8, 18, 44):
                feuille(10.0, 1.4, a, 3.6, 1.0, moyen if a in (-8, 44) else vif, ombre)
            tete = trace(
                (2.4, -2.0),
                (-2.0, -3.4, -6.6, -1.4),
                (-8.8, -1.4),
                (-6.8, 0.2),
                (-5.2, 2.4, 2.4, 2.2),
            )
            remplir(tete, degrade(0, -3, 0, 3, "#FFB27E", vif, moyen, ombre))
            ovale(-5.2, -2.0, 1.15, 1.15, "#FFFFFF")
            ovale(-4.9, -2.0, 0.62, 0.68, "#1E0E16")

    def ti_racoun(x, y, e):
        """Arc-bouté sur ses pattes de derrière, il tire la queue de l'ouassou."""
        clair, gris, brun, nuit = "#F2E6D2", "#B2A296", "#7E6A68", "#2E2632"
        alea = random.Random(9)
        with repere(x, y, e):
            halo(3, 0.6, 18, 1.8, "#7E3E4E", 220)
            # Queue annelée
            axe = lisser(
                [(9.0, -4.0), (17.0, -1.6), (24.0, -5.4), (24.6, -13.0), (20.6, -16.0)],
                12,
            )
            largeurs = (2.0, 3.0, 3.3, 2.9, 0.9)
            remplir(ruban(axe, largeurs), degrade(0, -16, 0, 1, clair, gris, brun))
            for a in (0.16, 0.34, 0.52, 0.70, 0.88):
                remplir(tranche(axe, largeurs, a, a + 0.085), nuit)
            # Corps en poire, penché en arrière
            corps = trace(
                (-6.6, -1.4),
                (-8.0, -8, -6.2, -14.6),
                (-4.4, -22.6, 1.0, -24.0),
                (8.6, -24.0, 11.4, -15.4),
                (14.6, -7.0, 11.0, -2.0),
                (7.4, 1.2, 2.0, 0.2),
                (-3, 1.0, -6.6, -1.4),
            )
            remplir(corps, degrade(-8, -12, 14, -6, clair, gris, brun, "#5E4E56"))
            with decoupe(corps):
                halo(-3.4, -9.6, 6.4, 9.4, "#FFF6E6", 230)
            pelage(
                [(6.4, -20.6), (9.6, -13.4), (10.6, -7.4), (7.6, -3.6)],
                1.7,
                1.8,
                0.3,
                0.95,
                ("#5E4E56", "#B2A296", "#8E7E7C"),
                0.24,
                11,
                120,
            )
            pelage(
                [(-4.4, -17.4), (-5.4, -10), (-4.6, -4)],
                1.8,
                2.0,
                -0.1,
                1.0,
                ("#FFFFFF", "#D2C2B2"),
                0.24,
                12,
                90,
            )
            for px, a in ((-6.4, 1.0), (7.0, 1.0)):  # pieds
                remplir(
                    trace(
                        (px + 3.4, 0.5),
                        (px + 3.6, -2.6, px + 0.6, -2.8),
                        (px - 3.4, -2.4, px - 4.4, 0.0),
                        (px - 4.0, 0.8, px - 1.8, 0.7),
                    ),
                    nuit,
                )
                for k in range(3):
                    ligne(
                        px - 3.6 + 1.1 * k,
                        -0.6,
                        px - 3.9 + 1.1 * k,
                        0.5,
                        "#8E8290",
                        0.18,
                    )

    def tranche(axe, largeurs, a, b):
        """Anneau sombre de la queue, entre deux fractions de son axe."""
        n = len(axe) - 1
        i, j = int(a * n), max(int(a * n) + 2, int(b * n))

        def largeur(t):
            u = t * (len(largeurs) - 1)
            k = min(int(u), len(largeurs) - 2)
            return largeurs[k] + (largeurs[k + 1] - largeurs[k]) * (u - k)

        return ruban(axe[i : j + 1], (largeur(i / n), largeur(min(j, n) / n)))

    def tete_et_bras(x, y, e):
        clair, gris, brun, nuit = "#F2E6D2", "#B2A296", "#7E6A68", "#2E2632"
        with repere(x, y, e):
            for points, c1, c2 in (
                ([(3.4, -19.4), (-4.0, -15.4), (-11.2, -22.4)], gris, brun),
                ([(-2.6, -19.6), (-8.4, -20.0), (-13.0, -24.4)], clair, gris),
            ):
                m = ruban(lisser(points, 8), (2.7, 2.0, 1.4))
                m.addEllipse(QPointF(*points[0]), 2.7, 2.7)
                m.setFillRule(Qt.FillRule.WindingFill)
                remplir(m, degrade(0, -22, 0, -14, c1, c2))
                px, py = points[-1]
                ovale(px - 0.6, py, 1.8, 1.5, nuit)
                for k in range(4):
                    ligne(
                        px - 1.4,
                        py - 0.9 + 0.6 * k,
                        px - 3.0,
                        py - 1.2 + 0.7 * k,
                        nuit,
                        0.52,
                    )
        with repere(x - 1.6 * e, y - 29.4 * e, e, 7):
            for s in (-1, 1):
                remplir(
                    trace(
                        (2.6 * s, -4.4),
                        (3.6 * s, -9.4, 6.4 * s, -9.8),
                        (8.6 * s, -7.4, 7.2 * s, -2.4),
                    ),
                    "#FFF6E6",
                )
                remplir(
                    trace(
                        (3.6 * s, -4.6),
                        (4.4 * s, -8.0, 6.2 * s, -8.4),
                        (7.4 * s, -6.4, 6.4 * s, -3.0),
                    ),
                    nuit,
                )
            tete = trace(
                (0, -5.8),
                (4.4, -6.0, 6.8, -3.2),
                (8.6, -0.8),
                (8.0, -0.4),
                (9.8, 2.2),
                (8.0, 2.2),
                (8.4, 4.0),
                (5.6, 4.2, 4.0, 5.6),
                (2.4, 7.4, 0, 7.4),
                (-2.4, 7.4, -4.0, 5.6),
                (-5.6, 4.2, -8.4, 4.0),
                (-8.0, 2.2),
                (-9.8, 2.2),
                (-8.0, -0.4),
                (-8.6, -0.8),
                (-6.8, -3.2),
                (-4.4, -6.0, 0, -5.8),
            )
            remplir(tete, degrade(-9, -4, 9, 4, "#E2D2C2", gris, brun))
            for s in (-1, 1):
                remplir(
                    trace(
                        (1.0 * s, -1.4),
                        (3.6 * s, -5.0, 7.4 * s, -1.2),
                        (8.4 * s, 0.6),
                        (5.0 * s, 0.2, 1.0 * s, -1.4),
                    ),
                    "#FFFBF2",
                )  # sourcil
                remplir(
                    trace(
                        (0.9 * s, -0.8),
                        (3.4 * s, -3.2, 6.4 * s, -1.0),
                        (8.0 * s, 0.6, 8.6 * s, 2.6),
                        (5.6 * s, 4.2, 3.0 * s, 2.8),
                        (1.2 * s, 2.0, 0.9 * s, -0.8),
                    ),
                    nuit,
                )  # masque
                remplir(
                    trace(
                        (8.4 * s, 4.0),
                        (5.6 * s, 4.2, 4.0 * s, 5.6),
                        (3.4 * s, 4.4, 4.4 * s, 3.4),
                        (6.4 * s, 3.6, 8.4 * s, 4.0),
                    ),
                    "#FFFBF2",
                )
            remplir(trace((-0.7, -5.4), (0.7, -5.4), (1.0, 2.0), (-1.0, 2.0)), nuit)
            ovale(0, 4.2, 3.2, 2.7, "#FFFBF2")
            for s in (-1, 1):
                ovale(3.7 * s, 0.1, 1.55, 1.6, "#FFFFFF")
                ovale(3.7 * s - 0.5, 0.2, 1.0, 1.15, "#4E2A1E")
                ovale(3.7 * s - 0.55, 0.25, 0.62, 0.76, "#100A12")
                ovale(3.7 * s - 0.85, -0.25, 0.32, 0.32, "#FFFFFF")
            remplir(
                trace(
                    (-1.5, 2.2),
                    (0, 1.4, 1.5, 2.2),
                    (1.2, 3.8, 0, 4.0),
                    (-1.2, 3.8, -1.5, 2.2),
                ),
                "#16101A",
            )
            ovale(-0.5, 2.3, 0.4, 0.22, "#8E8EA2")
            trait(
                trace(
                    (-2.0, 4.8), (-1.0, 5.6, 0, 4.6), (1.0, 5.6, 2.2, 4.4), ferme=False
                ),
                "#2E2632",
                0.34,
            )
            for s in (-1, 1):
                for d in (-0.6, 0.4, 1.4):
                    courbe(
                        2.2 * s,
                        4.2 + 0.3 * d,
                        5.0 * s,
                        3.8 + 0.7 * d,
                        7.6 * s,
                        4.6 + 1.2 * d,
                        rgba("#FFFFFF", 210),
                        0.16,
                    )

    def frise():
        """Marmites, piments et crabes sur fond framboise."""
        remplir(rect(-1, 93.2, 102, 8), "#C21E56")
        remplir(rect(-1, 93.2, 102, 0.7), "#FFD23E")
        remplir(rect(-1, 99.6, 102, 0.6), "#FFD23E")
        for k in range(9):
            x = 5.4 + 11.2 * k
            if k % 3 == 0:  # marmite
                remplir(
                    trace(
                        (x - 2.4, 95.8),
                        (x + 2.4, 95.8),
                        (x + 2.6, 98.8, x + 1.2, 99.0),
                        (x - 1.2, 99.0),
                        (x - 2.6, 98.8, x - 2.4, 95.8),
                    ),
                    "#FFF2D2",
                )
                ligne(x - 3.0, 95.5, x + 3.0, 95.5, "#FFD23E", 0.6)
                ovale(x, 94.8, 0.45, 0.4, "#FFD23E")
            elif k % 3 == 1:  # piment
                remplir(
                    trace(
                        (x - 2.4, 95.4),
                        (x - 0.8, 94.2, x + 0.8, 96.0),
                        (x + 1.8, 97.6, x + 3.2, 98.6),
                        (x - 0.4, 99.6, x - 2.4, 95.4),
                    ),
                    "#FFC22E",
                )
                courbe(x - 2.0, 95.6, x - 3.0, 95.4, x - 3.4, 94.4, "#8EE27E", 0.6)
            else:  # crabe
                for s in (-1, 1):
                    for j in range(3):
                        courbe(
                            x + 1.2 * s,
                            97.0 + 0.4 * j,
                            x + 2.6 * s,
                            96.6 + 0.6 * j,
                            x + 3.0 * s,
                            98.0 + 0.5 * j,
                            "#FF9E5E",
                            0.34,
                        )
                    courbe(
                        x + 1.2 * s,
                        96.6,
                        x + 2.6 * s,
                        96.4,
                        x + 2.2 * s,
                        95.0,
                        "#FF9E5E",
                        0.5,
                    )
                    ovale(x + 1.9 * s, 94.9, 0.75, 0.6, "#FF9E5E")
                ovale(x, 97.4, 1.9, 1.35, "#FF9E5E")
            ovale(x + 5.6, 96.9, 0.5, 0.5, "#FFD23E")

    def lys(x, y, e):
        """Fleur de lys."""
        with repere(x, y, e):
            remplir(
                trace(
                    (0, -4), (1.5, -1.8, 0.45, 1.5), (-0.45, 1.5), (-1.5, -1.8, 0, -4)
                ),
                "#FCDD09",
            )
            for s in (-1, 1):
                remplir(
                    trace(
                        (0.6 * s, 1.5),
                        (0.9 * s, -1.6, 2.4 * s, -1.5),
                        (3.6 * s, -1.0, 2.6 * s, 1.0),
                        (2.5 * s, -0.2, 1.7 * s, 0.1),
                        (1.0 * s, 0.6, 0.9 * s, 1.5),
                    ),
                    "#FCDD09",
                )
                remplir(
                    trace(
                        (0.0, 1.9),
                        (0.8 * s, 1.9),
                        (0.9 * s, 2.7, 1.5 * s, 2.7),
                        (0.5 * s, 3.1, 0, 2.6),
                    ),
                    "#FCDD09",
                )
            remplir(trace((-0.35, 2), (0.35, 2), (0, 4)), "#FCDD09")

    def guadeloupe(l, h):
        """Drapeau régional : soleil et canne à sucre sous trois lys."""
        remplir(rect(0, 0, l, h), "#000000")
        remplir(rect(0, 0, l, h / 3), "#002488")
        for t in (0.19, 0.5, 0.807):
            lys(t * l, 0.17 * h, 0.038 * h)
        for k in range(6):  # canne à sucre
            ligne(
                0.52 * l,
                0.68 * h,
                (0.80 + 0.008 * k) * l,
                (0.915 - 0.022 * k) * h,
                "#0E8E1E",
                0.12,
            )
            courbe(
                0.4 * l,
                0.6 * h,
                0.27 * l,
                (0.56 - 0.01 * k) * h,
                (0.13 + 0.018 * k) * l,
                (0.52 - 0.03 * k + 0.012 * k * k) * h,
                "#0E8E1E",
                0.14,
            )
        x, y, r = 0.5 * l, 0.665 * h, 0.235 * h
        for k in range(30):
            a = math.tau * k / 30
            b, c = a - 0.1, a + 0.12
            remplir(
                trace(
                    (x + r * math.cos(b), y + r * math.sin(b)),
                    (
                        x + 1.24 * r * math.cos(a + 0.02),
                        y + 1.24 * r * math.sin(a + 0.02),
                        x + 1.32 * r * math.cos(a + 0.15),
                        y + 1.32 * r * math.sin(a + 0.15),
                    ),
                    (
                        x + 1.1 * r * math.cos(c),
                        y + 1.1 * r * math.sin(c),
                        x + r * math.cos(c),
                        y + r * math.sin(c),
                    ),
                ),
                "#FCDD09",
            )
        ovale(x, y, 1.02 * r, 1.02 * r, "#FCDD09")

    def france(l, h):
        for k, c in enumerate(("#002654", "#FFFFFF", "#CE1126")):
            painter.fillRect(QRectF(k * l / 3, 0, l / 3, h), QColor(c))

    def drapeau():
        """Drapeau régional, puis drapeau français."""
        with cadre_drapeau(15.6, 10.4):
            guadeloupe(15.6, 10.4)
        with cadre_drapeau(15.6, 10.4, 21.2):
            france(15.6, 10.4)

    # 1.6 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        soufriere()
        rade()
        rue()
        guirlandes()
        cuisiniere(
            6.4,
            82.4,
            0.66,
            "#2E8ED2",
            "#1E4E9E",
            "#FFFFFF",
            "#FFD23E",
            "#7E4A36",
            "#4E2A2A",
            False,
        )
        tambouye(89.6, 77.4, 0.7)
        cuisiniere(26.4, 90.4, 0.94, "#F2386E", "#9E1256", "#FFE27E", "#FFFFFF")
        panier(41.6, 70.4, 1.0)
        bras_au_panier(26.4, 90.4, 0.94, "#F2386E")
        anse()
        ti_racoun(72.0, 90.6, 0.94)
        ouassou(56.0, 66.4, 0.86, 10)
        tete_et_bras(72.0, 90.6, 0.94)
        assombrir_bords("#0E4E7E", 70)
        frise()
        drapeau()
    finally:
        painter.restore()
