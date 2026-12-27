################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.074 – Érythrée                                                           #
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


def draw_eritrea_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    À Asmara, la station-service futuriste Fiat Tagliero déploie ses ailes de
    béton près du campanile de Notre-Dame-du-Rosaire, tandis que la vieille
    locomotive à vapeur passe un viaduc des hauts plateaux. Un peloton de
    cyclistes traverse la ville ; au premier plan, un dromadaire richement
    harnaché, animal national, et le service à café traditionnel.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (27.0, 23.0)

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

    # 1.2 -- Ciel et hauts plateaux --------------------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 60),
            degrade(0, 0, 0, 54, "#1650AC", "#3E92DC", "#A9D9EC", "#FFEFC4", "#FFCB8E"),
        )
        halo(*SOLEIL, 50, 36, "#FFF6CE", 235)
        rayons(*SOLEIL, 28, 112, "#FFFFFF", 32)
        ovale(*SOLEIL, 4.8, 4.8, "#FFFFF0")
        alea = random.Random(291)
        for x, y, l, h in ((42, 10, 9, 2.6), (90, 9, 11, 3.4), (62, 24, 8, 2.0)):
            nuage(x, y, l, h, "#FFFFFF", "#FFEFCE", "#A4BCDC", alea, 28)

    def montagnes():
        alea = random.Random(2)
        for sommets, base, jour, ombre in (
            (
                [
                    (-6, 42),
                    (6, 34),
                    (14, 39),
                    (25, 32),
                    (36, 40),
                    (48, 33),
                    (58, 39),
                    (70, 30),
                    (82, 37),
                    (92, 31),
                    (106, 38),
                ],
                62,
                "#C9A9B4",
                "#8E82B0",
            ),
            (
                [
                    (-6, 48),
                    (8, 41),
                    (18, 46),
                    (32, 40),
                    (44, 47),
                    (58, 42),
                    (68, 45),
                    (80, 38.6),
                    (90, 44),
                    (106, 41),
                ],
                64,
                "#D9A684",
                "#9A7088",
            ),
        ):
            montagne(sommets, base, jour, ombre, alea, None, 0, 0.8)
            brume(base - 16, 9, "#FFE4C4", 110)
        # Versant en terrasses, figuiers de Barbarie et eucalyptus
        pts = lisser(
            [(-3, 50), (14, 47.6), (32, 51), (52, 53), (74, 50), (90, 48.4), (103, 50)],
            8,
        )
        remplir(
            trace(*pts, (103, 70), (-3, 70)),
            degrade(0, 48, 0, 64, "#E2B87A", "#C08A5A", "#8E6A4E"),
        )
        terrasses = QPainterPath()
        for k in range(7):
            y = 53 + k * 1.7
            terrasses.moveTo(-2, y)
            terrasses.cubicTo(30, y - 2 + 0.4 * k, 60, y + 2.4, 102, y - 1.4)
        trait(terrasses, rgba("#6E4A3E", 110), 0.24)
        for _ in range(nombre(110)):
            x, y = alea.uniform(-1, 101), alea.uniform(51.6, 64)
            ovale(
                x,
                y,
                alea.uniform(0.5, 1.1),
                alea.uniform(0.35, 0.7),
                alea.choice(("#5E8A4A", "#8EA85A", "#3E6E48")),
            )

    def viaduc():
        """Ligne Massaoua-Asmara : arches de pierre et locomotive Mallet."""
        pierre = trace((54, 47), (102, 45.4), (102, 58), (54, 58))
        with decoupe(pierre):
            moellons(
                pierre,
                (54, 45, 102, 58),
                1.8,
                0.8,
                ("#D9B48A", "#C49A74", "#E9CBA0", "#B48866"),
                "#7E5A4E",
                3,
            )
            for k in range(8):
                x = 57.4 + k * 6.2
                y = 47.9 - 0.034 * (x - 54)
                arche = trace(
                    (x - 2.3, 60),
                    (x - 2.3, y + 3.4),
                    (x - 2.3, y + 0.9, x, y + 0.9),
                    (x + 2.3, y + 0.9, x + 2.3, y + 3.4),
                    (x + 2.3, 60),
                )
                remplir(arche, degrade(0, y, 0, 58, "#C9A48E", "#9A7A62"))
                trait(arche, "#F7E0B9", 0.32)
        ligne(54, 47, 102, 45.4, "#F7E0B9", 0.7)
        ligne(54, 46.6, 102, 45.0, "#5E4A4E", 0.22)
        bouffees(
            [
                (63.6, 38.4, 1.3),
                (66, 36.8, 1.7),
                (69.4, 35.6, 2.1),
                (73.4, 34.6, 2.4),
                (78, 34, 2.7),
                (83, 34, 2.8),
                (88.4, 34.4, 2.8),
            ],
            "#FFFFFF",
            "#F4ECE6",
            "#A9AFC4",
        )
        with repere(64, 46.5, 0.92, -1.9):
            remplir(
                rect(-2.4, -3.4, 7.0, 2.3),
                degrade(0, -3.4, 0, -1.1, "#6E7A8E", "#2E3444", "#171A26"),
            )
            remplir(rect(4.4, -4.9, 3.2, 4.0), "#23283A")
            remplir(rect(5.0, -4.2, 1.9, 1.4), "#FFE9A8")
            remplir(rect(4.0, -5.3, 4.0, 0.5), "#171A26")
            remplir(
                trace((-1.9, -3.4), (-2.2, -5.5), (-0.6, -5.5), (-0.9, -3.4)), "#171A26"
            )
            for px in (1.0, 2.8):
                ovale(px, -3.5, 0.6, 0.55, "#D9A23E")
            remplir(
                trace((-2.4, -1.4), (-3.6, -0.2), (7.4, -0.2), (7.4, -1.4)), "#C8322E"
            )
            for px in (-1.4, 0.4, 2.2, 4.0, 5.8):
                ovale(px, -0.5, 0.8, 0.8, "#14161F")
                ovale(px, -0.5, 0.34, 0.34, "#E9A23E")
            ovale(-2.6, -2.3, 0.4, 0.4, "#FFF3B0")
            for w, c in ((8.6, "#A8442E"), (17.2, "#2F6E5E"), (25.8, "#A8442E")):
                remplir(
                    rect(w, -4.0, 8.0, 3.2),
                    degrade(0, -4, 0, -0.8, mix(c, "#FFFFFF", 0.3), c),
                )
                remplir(rect(w - 0.2, -4.4, 8.4, 0.6), "#3E3444")
                for k in range(5):
                    remplir(rect(w + 0.6 + k * 1.5, -3.3, 1.0, 1.1), "#FFF0C4")
                for px in (1.4, 6.6):
                    ovale(w + px, -0.5, 0.62, 0.62, "#14161F")

    # 1.3 -- Asmara ------------------------------------------------------------

    def campanile(x, base, e):
        brique = ("#8E3E34", "#C4684A", "#F0A070")
        with repere(x, base, e):
            halo(6, 0.5, 18, 1.4, "#5E3A3E", 160)
            # Nef lombarde, pignon et coupole
            remplir(rect(3, -13, 17, 13), degrade(3, 0, 20, 0, "#A84E3E", "#D98058"))
            remplir(
                trace((2.4, -12.8), (5, -16.4), (18, -16.4), (20.6, -12.8)), "#8E4A44"
            )
            remplir(
                trace((7.6, -16.2), (8, -20.4), (14, -20.4), (14.4, -16.2)),
                degrade(8, 0, 14, 0, *brique),
            )
            remplir(
                trace((7.4, -20.2), (11, -25.4, 14.6, -20.2)),
                degrade(8, 0, 14, 0, "#7E6A76", "#C9B4B0"),
            )
            ligne(11, -22.8, 11, -25.4, "#FFE9A0", 0.24)
            facade = trace((16, 0), (16, -14), (22, -21), (28, -14), (28, 0))
            remplir(facade, degrade(16, 0, 28, 0, *brique))
            trait(
                trace((15.6, -13.8), (22, -21.4), (28.4, -13.8), ferme=False),
                "#FFE4BE",
                0.6,
            )
            for k in range(7):
                px = 17.2 + k * 1.6
                remplir(
                    trace(
                        (px - 0.4, -13.6 - 1.1 * (3 - abs(k - 3))),
                        (
                            px,
                            -15.0 - 1.1 * (3 - abs(k - 3)),
                            px + 0.4,
                            -13.6 - 1.1 * (3 - abs(k - 3)),
                        ),
                    ),
                    "#FFE4BE",
                )
            ovale(22, -11.4, 2.0, 2.0, "#FFE4BE")
            ovale(22, -11.4, 1.55, 1.55, "#3E3A6A")
            for k in range(8):
                a = k * math.pi / 4
                ligne(
                    22,
                    -11.4,
                    22 + 1.55 * math.cos(a),
                    -11.4 + 1.55 * math.sin(a),
                    "#FFE4BE",
                    0.17,
                )
            for px, l, h in ((22, 1.5, 5.4), (18.4, 0.9, 3.8), (25.6, 0.9, 3.8)):
                remplir(
                    trace(
                        (px - l, 0),
                        (px - l, -h + l),
                        (px, -h - l * 0.4, px + l, -h + l),
                        (px + l, 0),
                    ),
                    "#FFE4BE",
                )
                remplir(
                    trace(
                        (px - l * 0.66, 0),
                        (px - l * 0.66, -h + l),
                        (px, -h, px + l * 0.66, -h + l),
                        (px + l * 0.66, 0),
                    ),
                    "#4A2A34",
                )
            for k in range(5):
                px = 5.2 + k * 2.3
                remplir(
                    trace(
                        (px - 0.6, -3),
                        (px - 0.6, -8),
                        (px, -9.4, px + 0.6, -8),
                        (px + 0.6, -3),
                    ),
                    "#4A2E44",
                )
            # Campanile à horloge
            remplir(rect(-3.4, -38, 6.8, 38), degrade(-3.4, 0, 3.4, 0, *brique))
            for px in (-3.0, 3.0):
                ligne(px, 0, px, -38, "#FFD9AE", 0.42)
            for y in (-8, -16.4, -24.6, -31.6, -38):
                remplir(rect(-3.8, y - 0.4, 7.6, 0.8), "#FFE4BE")
                for k in range(6):
                    ovale(-2.9 + k * 1.16, y + 0.8, 0.34, 0.42, "#FFD9AE")
            for y, h in ((-10, 4.4), (-18.4, 4.4)):
                remplir(
                    trace(
                        (-0.7, y), (-0.7, y - h), (0, y - h - 1, 0.7, y - h), (0.7, y)
                    ),
                    "#3A2438",
                )
            ovale(0, -28, 2.1, 2.1, "#FFFFFF")
            ovale(0, -28, 1.7, 1.7, "#FFF6E0")
            ligne(0, -28, 0, -29.3, "#2A1A2A", 0.24)
            ligne(0, -28, 0.9, -27.6, "#2A1A2A", 0.24)
            for px in (-1.7, 0, 1.7):
                remplir(
                    trace(
                        (px - 0.6, -32.6),
                        (px - 0.6, -35.4),
                        (px, -36.6, px + 0.6, -35.4),
                        (px + 0.6, -32.6),
                    ),
                    "#3A2438",
                )
            remplir(
                trace((-3.4, -38.4), (0, -49), (3.4, -38.4)),
                degrade(-3.4, 0, 3.4, 0, "#7E3A34", "#E2906A"),
            )
            for px in (-3.2, 3.2):
                remplir(
                    trace((px - 0.6, -38.4), (px, -42), (px + 0.6, -38.4)), "#D9805A"
                )
            ligne(0, -48.6, 0, -52, "#FFE9A0", 0.3)
            ligne(-0.9, -50.8, 0.9, -50.8, "#FFE9A0", 0.3)

    def fiat_tagliero(x, base, e):
        """Avion de béton : deux ailes de quinze mètres sans pilier."""
        blanc, creme, gris = "#FFFFFF", "#F4EBDA", "#B4A9B4"
        with repere(x, base, e):
            halo(0, 0.6, 30, 1.8, "#4A2E3E", 180)
            # Atelier sous les ailes
            remplir(
                rect(-19, -5.6, 38, 5.6), degrade(0, -6, 0, 0, "#8E7E8E", "#C9B4A8")
            )
            for k in range(10):
                remplir(
                    rect(-18 + k * 3.7, -4.6, 2.8, 4.2),
                    "#4E6A8E" if k % 3 else "#3A4668",
                )
                ligne(-16.6 + k * 3.7, -4.6, -16.6 + k * 3.7, -0.4, "#D9E2EC", 0.13)
            # Ailes en porte-à-faux
            for s, c1, c2 in ((-1, gris, blanc), (1, blanc, creme)):
                aile = trace(
                    (s * 5.6, -10.4),
                    (s * 30, -7.6),
                    (s * 30.6, -7.0, s * 30, -6.2),
                    (s * 5.6, -6.6),
                )
                remplir(
                    aile,
                    degrade(-30 if s < 0 else 5, 0, -5 if s < 0 else 30, 0, c1, c2),
                )
                remplir(
                    trace(
                        (s * 5.6, -7.6),
                        (s * 30, -6.6),
                        (s * 29.6, -5.9),
                        (s * 5.6, -5.4),
                    ),
                    rgba("#5E4E6E", 130),
                )
                ligne(s * 5.6, -9.7, s * 30, -7.3, "#D9303E", 0.32)
            # Fuselage arrondi et passerelle vitrée
            corps = trace(
                (-6.6, 0),
                (-6.6, -10.4),
                (-6.0, -12.4, 0, -12.4),
                (6.0, -12.4, 6.6, -10.4),
                (6.6, 0),
            )
            remplir(corps, degrade(-6.6, 0, 6.6, 0, gris, blanc, blanc, "#D9CEC9"))
            vitre = trace(
                (-6.7, -9.9), (0, -8.4, 6.7, -9.9), (6.7, -7.3), (0, -5.8, -6.7, -7.3)
            )
            remplir(vitre, degrade(-6, 0, 6, 0, "#2F4E7E", "#6EA4CC", "#2F4E7E"))
            for k in range(-5, 6):
                ligne(
                    k * 1.25,
                    -9.0 - 0.02 * k * k * 1.4,
                    k * 1.25,
                    -6.5 - 0.02 * k * k * 1.4,
                    blanc,
                    0.24,
                )
            for px in (-4.6, 4.6):
                remplir(
                    trace(
                        (px - 1.1, 0), (px - 1.1, -4.6), (px + 1.1, -4.6), (px + 1.1, 0)
                    ),
                    "#3E5A86",
                )
            remplir(trace((-2.0, 0), (-2.0, -4.4), (2.0, -4.4), (2.0, 0)), "#8E3A34")
            ligne(0, 0, 0, -4.4, "#FFE4BE", 0.2)
            # Pylône central et mâts
            remplir(
                trace((-3.0, -12.2), (-2.4, -24), (2.4, -24), (3.0, -12.2)),
                degrade(-3, 0, 3, 0, gris, blanc, blanc, "#D9CEC9"),
            )
            remplir(rect(-2.8, -24.8, 5.6, 1.0), blanc)
            for px in (-1.7, 1.7):
                ligne(px, -24.6, px, -31, "#6E6478", 0.24)
            remplir(rect(-1.5, -22.6, 3.0, 8.6), "#D9303E")
            for j, lettre in enumerate(("F", "I", "A", "T")):
                y = -22.0 + j * 2.0
                if lettre == "F":
                    trait(
                        trace((-0.5, y + 1.4), (-0.5, y), (0.6, y), ferme=False),
                        blanc,
                        0.3,
                    )
                    ligne(-0.5, y + 0.7, 0.4, y + 0.7, blanc, 0.3)
                elif lettre == "I":
                    ligne(0, y, 0, y + 1.4, blanc, 0.32)
                elif lettre == "A":
                    trait(
                        trace((-0.62, y + 1.4), (0, y), (0.62, y + 1.4), ferme=False),
                        blanc,
                        0.3,
                    )
                    ligne(-0.36, y + 0.95, 0.36, y + 0.95, blanc, 0.26)
                else:
                    ligne(-0.66, y, 0.66, y, blanc, 0.3)
                    ligne(0, y, 0, y + 1.4, blanc, 0.3)

    def cite():
        alea = random.Random(6)
        for x, l, h, c in (
            (-2, 6.4, 8, "#F2C48E"),
            (4.6, 5.4, 6.4, "#FFE9C4"),
            (34, 5.4, 7, "#FFDCA4"),
            (39.6, 5.0, 8.8, "#F2B49A"),
            (92, 6.0, 8, "#FFE9C4"),
            (97.6, 6, 6.6, "#F2C48E"),
        ):
            remplir(
                rect(x, 66 - h, l, h),
                degrade(x, 0, x + l, 0, mix(c, "#6E4A6E", 0.24), c),
            )
            remplir(rect(x - 0.2, 65.6 - h, l + 0.4, 0.7), "#FFFBEE")
            for j in range(int(h / 2.6)):
                for i in range(3):
                    remplir(
                        rect(x + 0.5 + i * l / 3, 67.0 - h + j * 2.6, 0.95, 1.3),
                        "#4E6A8E" if alea.random() < 0.8 else "#FFE49A",
                    )
        for x, h in ((3.6, 13), (32.6, 12), (45.6, 10), (94.6, 13.6)):
            palmier(
                x,
                67,
                x + alea.uniform(-0.8, 0.8),
                67 - h,
                0.82,
                int(x * 2),
                ("#2A5E44", "#4A8E50", "#9CC46A", "#E2E89A"),
                "#7E5E4E",
                "#DCB48A",
            )

    def avenue():
        remplir(
            rect(-1, 66, 102, 36),
            degrade(0, 66, 0, 84, "#D9C0A8", "#A8909A", "#7E6E84"),
        )
        remplir(rect(-1, 65.8, 102, 1.2), "#F7E9D2")
        for k in range(11):
            x = -4 + k * 10.6
            remplir(
                trace((x, 73.6), (x + 5, 73.6), (x + 4.4, 74.3), (x - 0.7, 74.3)),
                "#FFF6DC",
            )
        # Petite citadine italienne jaune
        with repere(86, 71.6, 0.9):
            halo(0, 0.4, 5.6, 0.7, "#3A2A3E", 170)
            remplir(
                trace(
                    (-4.6, -0.6),
                    (-4.8, -2.4, -3.2, -2.7),
                    (-2.2, -4.6, -0.6, -4.7),
                    (1.4, -4.8, 2.4, -3.0),
                    (4.6, -2.8, 4.7, -0.6),
                ),
                degrade(0, -4.8, 0, -0.6, "#FFE27A", "#F2B02E"),
            )
            remplir(
                trace((-2.6, -2.8), (-1.8, -4.1, -0.7, -4.2), (0.9, -4.2, 1.7, -2.9)),
                "#4E6A8E",
            )
            ligne(-0.4, -4.2, -0.4, -1.0, "#C8862E", 0.17)
            for px in (-2.9, 2.9):
                ovale(px, -0.4, 1.0, 1.0, "#241C2A")
                ovale(px, -0.4, 0.45, 0.45, "#E9E4EC")
            ovale(-4.4, -1.8, 0.36, 0.4, "#FFFDE4")

    def cycliste(x, y, e, c1, c2, phase):
        """Coureur en danseuse : le cyclisme est le sport roi du pays."""
        peau = "#7E4A34"
        with repere(x, y, e, 0, -1):
            halo(0, 0.2, 5.6, 0.6, "#2A1E34", 170)
            painter.setBrush(Qt.BrushStyle.NoBrush)
            for px in (-3.4, 3.4):
                painter.setPen(QPen(QColor("#1E1A28"), 0.32))
                painter.drawEllipse(QPointF(px, -2.2), 2.1, 2.1)
                painter.setPen(QPen(rgba("#FFFFFF", 150), 0.07))
                for k in range(6):
                    a = k * math.pi / 6 + phase
                    painter.drawLine(
                        QPointF(px - 2 * math.cos(a), -2.2 - 2 * math.sin(a)),
                        QPointF(px + 2 * math.cos(a), -2.2 + 2 * math.sin(a)),
                    )
            painter.setPen(Qt.PenStyle.NoPen)
            trait(
                trace(
                    (-3.4, -2.2),
                    (-1.4, -5.6),
                    (2.6, -5.8),
                    (0.2, -2.0),
                    (-3.4, -2.2),
                    ferme=False,
                ),
                c2,
                0.36,
            )
            ligne(-1.6, -6.4, 0.2, -2.0, c2, 0.36)
            trait(trace((3.4, -2.2), (2.5, -6.4), (3.6, -6.8), ferme=False), c2, 0.36)
            for s, c in ((math.pi, "#5E3628"), (0, peau)):
                px, py = 0.2 + 0.95 * math.cos(phase + s), -1.9 + 0.95 * math.sin(
                    phase + s
                )
                axe = lisser(
                    [
                        (-1.6, -7.0),
                        (
                            1.0 + 0.3 * math.cos(phase + s),
                            -4.9 + 0.5 * math.sin(phase + s),
                        ),
                        (px, py),
                    ],
                    6,
                )
                remplir(ruban(axe, (1.35, 0.95, 0.55)), c)
                remplir(ruban(axe[:5], (1.45, 1.1)), "#1E1A28")
                ovale(px + 0.3, py + 0.1, 0.62, 0.3, "#FFFFFF")
            remplir(
                trace(
                    (-2.4, -6.8),
                    (-2.2, -8.8, 1.0, -9.9),
                    (2.2, -9.8, 2.0, -8.6),
                    (0.2, -7.4, -0.8, -6.4),
                ),
                degrade(0, -10, 0, -6, mix(c1, "#FFFFFF", 0.3), c1),
            )
            remplir(
                ruban(
                    lisser([(1.4, -9.2), (2.8, -7.8), (3.7, -6.9)], 5), (0.8, 0.6, 0.45)
                ),
                peau,
            )
            ovale(2.7, -10.6, 0.92, 1.0, peau)
            remplir(
                trace(
                    (1.6, -10.8),
                    (1.6, -12.2, 3.0, -12.0),
                    (3.9, -11.7, 3.8, -11.0),
                    (2.6, -11.2, 1.6, -10.4),
                ),
                c1,
            )
            ligne(2.0, -11.9, 3.4, -11.6, "#FFFFFF", 0.17)

    # 1.4 -- Dromadaire harnaché, animal national ------------------------------

    def dromadaire(x, y, e):
        clair, moyen, sombre = "#FFE2B4", "#DCA66C", "#8E5A44"
        with repere(x, y, e):
            halo(-2, 2, 22, 26, "#2A1430", 90)
            cou = lisser([(18, 27), (12, 15), (9.0, 3), (9.4, -9)], 10)
            remplir(
                ruban(cou, (22, 14.4, 9.6, 8.4)),
                degrade(-1, 0, 22, 0, clair, moyen, sombre),
            )
            with decoupe(ruban(cou, (22, 14.4, 9.6, 8.4))):
                pelage(
                    [(9, -6), (9, 4), (12, 16), (17, 26)],
                    7,
                    2.6,
                    -0.2,
                    1,
                    (clair, sombre, "#F2C890"),
                    0.24,
                    4,
                    330,
                )
            for px, a in ((12.4, -58), (6.6, -112)):  # oreilles
                plume(px, -15.0, a, 5.2, 2.6, moyen, "#7E4A42")
            tete = trace(
                (13.4, -13.4),
                (11.6, -18.4, 5.4, -17.6),
                (0.6, -17.0, -3.0, -12.6),
                (-7.4, -10.4, -12.4, -8.6),
                (-16.4, -7.0, -16.4, -3.8),
                (-16.0, 0.4, -11.4, 0.6),
                (-6.4, 1.6, -2.0, 0.4),
                (4.4, 2.6, 9.6, -0.6),
                (14.4, -5.0, 13.4, -13.4),
            )
            remplir(tete, degrade(-10, -16, 8, 2, clair, "#F4C88E", moyen, sombre))
            with decoupe(tete):
                pelage(
                    [(11, -14), (5, -14), (-2, -9), (-9, -5)],
                    6,
                    1.7,
                    -0.6,
                    1,
                    (clair, sombre, "#F2C890"),
                    0.18,
                    7,
                    260,
                )
                halo(-13, -4.4, 4.4, 3.4, "#FFF0D4", 170)
                halo(4, -1, 6, 3, sombre, 120)
            pelage(
                [(4, -17.4), (8, -18), (12, -16)],
                1.4,
                2.2,
                -0.3,
                -1,
                (moyen, sombre),
                0.34,
                9,
                60,
            )
            # Œil aux longs cils, naseau, lèvres
            ovale(0.2, -10.8, 1.95, 1.65, sombre)
            ovale(0.1, -10.7, 1.55, 1.35, "#1E1014")
            ovale(-0.4, -11.2, 0.46, 0.44, "#FFFFFF")
            ovale(0.7, -10.1, 0.24, 0.24, "#C98A5E")
            trait(
                trace((-2.2, -11.0), (0, -13.6, 2.6, -11.4), ferme=False),
                "#4A2A2A",
                0.62,
            )
            for k in range(7):
                ligne(
                    -1.8 + k * 0.6,
                    -12.1 - 0.4 * math.sin(k / 2),
                    -2.7 + k * 0.62,
                    -13.9 - 0.4 * math.sin(k / 2),
                    "#2A1418",
                    0.22,
                )
            trait(
                trace((-14.8, -5.8), (-13.4, -7.4, -11.4, -6.6), ferme=False),
                "#4A2A2A",
                0.62,
            )
            trait(
                trace(
                    (-16.0, -2.8),
                    (-12.4, -1.2, -8.4, -2.6),
                    (-6.4, -3.2, -5.4, -4.6),
                    ferme=False,
                ),
                "#6E3E38",
                0.5,
            )
            # Bride tressée, pompons, perles et amulettes
            rouge, or_, turq = "#C81E3E", "#FFC83E", "#1FA8B4"
            for pts in (
                ((-7.6, -10.8), (-6.4, -5, -7.4, 1.2)),
                ((4.4, -17.6), (5.6, -8, 3.6, 1.6)),
                ((-6.9, -5.2), (-1, -5.6, 5.0, -7.6)),
            ):
                chemin = trace(*pts, ferme=False)
                trait(chemin, rouge, 1.5)
                for k in range(9 if detail else 6):
                    p = chemin.pointAtPercent((k + 0.5) / (9 if detail else 6))
                    ovale(p.x(), p.y(), 0.42, 0.42, (or_, "#FFFFFF", turq)[k % 3])
            for px, py, c in (
                (5.0, -18.4, rouge),
                (-7.6, -11.6, or_),
                (-7.4, 2.0, turq),
                (3.6, 2.6, rouge),
                (5.3, -7.7, or_),
            ):
                for k in range(11):
                    a = math.radians(20 + 14 * k)
                    ligne(
                        px,
                        py,
                        px + 2.4 * math.cos(a),
                        py + 2.7 * math.sin(a),
                        mix(c, "#FFFFFF", 0.3 * (k % 2)),
                        0.42,
                    )
                ovale(px, py, 1.15, 1.15, c)
                ovale(px - 0.3, py - 0.3, 0.42, 0.42, mix(c, "#FFFFFF", 0.6))
            for r, (py, l, c) in enumerate(
                ((7.6, 6.6, rouge), (11.6, 7.8, turq), (15.8, 9.4, or_))
            ):
                cx = 9.2 + r * 1.1
                bande = trace(
                    (cx - l, py - 1.0), (cx, py + 3.4, cx + l, py - 1.4), ferme=False
                )
                trait(bande, c, 1.7)
                n = 13 if detail else 8
                for k in range(n):
                    p = bande.pointAtPercent((k + 0.5) / n)
                    if r == 2:
                        remplir(
                            trace(
                                (p.x(), p.y() + 0.6),
                                (p.x() + 0.8, p.y() + 2.0),
                                (p.x(), p.y() + 3.4),
                                (p.x() - 0.8, p.y() + 2.0),
                            ),
                            ("#E9EEF6", "#C9D2E2")[k % 2],
                        )
                    ovale(
                        p.x(),
                        p.y(),
                        0.52,
                        0.52,
                        ("#FFFFFF", rouge, or_, "#1F4E8E")[(k + r) % 4],
                    )

    # 1.5 -- Cérémonie du café -------------------------------------------------

    def cafe(x, y, e):
        """Jebena de terre noire, tasses sans anse et plateau tressé."""
        with repere(x, y, e):
            halo(0, 1.4, 17, 2.6, "#1E1028", 200)
            for r, c in (
                (15, "#7E3A34"),
                (13.6, "#F2B04A"),
                (12, "#C8323E"),
                (10.2, "#FFE4AE"),
                (8.4, "#2F7E6E"),
                (6.4, "#F2B04A"),
            ):
                ovale(0, 0, r, r * 0.2, c)
            for k in range(30 if detail else 16):
                a = k * 2 * math.pi / (30 if detail else 16)
                ligne(
                    6.6 * math.cos(a),
                    1.3 * math.sin(a),
                    14.6 * math.cos(a),
                    2.9 * math.sin(a),
                    rgba("#5E2A2A", 130),
                    0.2,
                )
            # Jebena
            ventre = trace(
                (-4.6, -1.0),
                (-7.6, -4.4, -4.6, -8.2),
                (-1.8, -9.6, -1.4, -12.4),
                (-1.3, -14.6, -1.6, -16.4),
                (1.6, -16.4),
                (1.3, -14.6, 1.4, -12.4),
                (1.8, -9.6, 4.6, -8.2),
                (7.6, -4.4, 4.6, -1.0),
                (0, 0.4, -4.6, -1.0),
            )
            trait(
                trace((-1.6, -13.6), (-7.0, -13.4, -5.4, -7.0), ferme=False),
                "#2A1E2A",
                1.1,
            )
            remplir(
                trace(
                    (3.6, -7.6),
                    (7.0, -9.2, 9.4, -12.2),
                    (10.2, -11.4),
                    (8.8, -7.4, 4.8, -4.6),
                ),
                degrade(4, 0, 10, 0, "#3E2E3A", "#6E5660"),
            )
            remplir(ventre, degrade(-6, 0, 6, 0, "#8E7480", "#4A3844", "#241A26"))
            with decoupe(ventre):
                for yy in (-8.6, -7.6, -2.8):
                    courbe(-7, yy, 0, yy + 1.0, 7, yy, "#F2B04A", 0.24)
                for k in range(9):
                    px = -5.4 + k * 1.35
                    remplir(
                        trace(
                            (px, -6.6), (px + 0.6, -5.2), (px, -3.8), (px - 0.6, -5.2)
                        ),
                        "#C8503E",
                    )
                halo(-3, -5.4, 1.5, 3.0, "#FFFFFF", 90)
            remplir(trace((-1.8, -16.2), (0, -19.4, 1.8, -16.2)), "#C9A05E")
            for k, r in enumerate((0.8, 1.2, 1.6, 2.0)):
                halo(
                    10.2 + 0.7 * math.sin(k * 1.7),
                    -14.6 - k * 2.4,
                    r,
                    r * 1.2,
                    "#FFFFFF",
                    150 - 26 * k,
                )
            for px, py in ((-10.4, 0.4), (-6.8, 2.0), (6.8, 1.8), (10.6, 0.2)):
                remplir(
                    trace(
                        (px - 1.7, py - 2.5),
                        (px - 1.5, py - 0.4, px - 0.7, py),
                        (px + 0.7, py),
                        (px + 1.5, py - 0.4, px + 1.7, py - 2.5),
                    ),
                    degrade(px - 1.6, 0, px + 1.6, 0, "#FFFFFF", "#FFFFFF", "#C9BCD2"),
                )
                ligne(px - 1.6, py - 1.8, px + 1.6, py - 1.8, "#C8323E", 0.24)
                ligne(px - 1.4, py - 1.3, px + 1.4, py - 1.3, "#E2A23E", 0.18)
                ovale(px, py - 2.5, 1.7, 0.46, "#FFFFFF")
                ovale(px, py - 2.46, 1.35, 0.33, "#4A2418")

    def tapis():
        remplir(
            trace((-2, 90), (40, 88.4, 102, 90.4), (102, 102), (-2, 102)),
            degrade(0, 88, 0, 101, "#B9323E", "#7E1E36"),
        )
        for y, c in ((91.0, "#F2B04A"), (99.4, "#F2B04A")):
            for i in range(52):
                x = i * 2 - 1
                remplir(
                    trace((x, y + 0.9), (x + 1, y - 0.1), (x + 2, y + 0.9)),
                    c if i % 2 else "#1FA08E",
                )
        for i in range(9):
            x = 5 + i * 11.4
            for r, c in (
                (3.0, "#FFE4AE"),
                (2.3, "#1F4E7E"),
                (1.5, "#F2B04A"),
                (0.7, "#B9323E"),
            ):
                remplir(
                    trace(
                        (x, 95.6 - r),
                        (x + r * 1.3, 95.6),
                        (x, 95.6 + r),
                        (x - r * 1.3, 95.6),
                    ),
                    c,
                )

    # 1.6 -- Drapeau -----------------------------------------------------------

    def drapeau():
        l, h = 21.0, 10.5
        with cadre_drapeau(l, h):
            remplir(trace((0, 0), (l, 0), (l, h / 2)), "#43B02A")
            remplir(trace((0, h), (l, h), (l, h / 2)), "#418FDE")
            remplir(trace((0, 0), (l, h / 2), (0, h)), "#E4002B")
            painter.translate(l / 4, h / 2)
            for s in (-1, 1):  # couronne d'olivier
                for k in range(11):
                    a = math.radians(90 - s * (12 + 14.6 * k))
                    px, py = 2.3 * math.cos(a), 2.3 * math.sin(a)
                    d = math.degrees(a) - s * 90
                    for q in (-34, 26):
                        plume(px, py, d + q, 0.95, 0.36, "#FFC72C")
            ligne(0, 1.9, 0, -1.4, "#FFC72C", 0.16)
            for k in range(4):
                for s in (-1, 1):
                    plume(
                        0, 1.1 - k * 0.72, -90 + s * 44, 1.1 - 0.1 * k, 0.4, "#FFC72C"
                    )
            plume(0, -1.2, -90, 0.85, 0.38, "#FFC72C")
            ligne(-0.5, 2.5, 0.5, 2.5, "#FFC72C", 0.24)

    # 1.7 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        montagnes()
        viaduc()
        volee(((46, 24, 0.7), (49.4, 22.6, 0.55), (43, 22.8, 0.5)), "#4A5A8E")
        cite()
        campanile(12.6, 67, 0.92)
        fiat_tagliero(63, 67.4, 0.92)
        avenue()
        cycliste(38, 77.6, 0.92, "#E2303A", "#FFFFFF", 0.4)
        cycliste(47.4, 78.8, 1.0, "#FFC83E", "#1F4E9E", 1.7)
        cycliste(28.6, 79.4, 1.04, "#2F9A4E", "#E2303A", 2.6)
        cycliste(57.4, 80.6, 1.08, "#418FDE", "#FFC83E", 3.6)
        tapis()
        cafe(22, 95.0, 1.0)
        dromadaire(82, 78.6, 1.0)
        assombrir_bords("#241034", 95)
        drapeau()
    finally:
        painter.restore()
