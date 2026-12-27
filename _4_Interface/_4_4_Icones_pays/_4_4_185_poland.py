################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.185 – Pologne                                                            #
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


def draw_poland_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    Cracovie au soleil couchant : la basilique Sainte-Marie aux deux tours
    inégales et la halle aux Draps, devant les Tatras. Un bison d'Europe sort
    de la forêt de Białowieża, une cigogne blanche couve son nid et un fiacre
    traverse la place. Une frise fleurie de Łowicz borde le bas, parmi les
    coquelicots, fleur emblématique du pays.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (47.0, 25.0)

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

    def passant(x, y, e, haut, bas, peau="#8A5A3E", coiffe=None, robe=False):
        """Petit personnage debout, vu de loin."""
        ovale(x + 0.5 * e, y, 1.0 * e, 0.22 * e, rgba("#1A1230", 90))
        if robe:
            remplir(
                trace(
                    (x - 0.5 * e, y - 2.3 * e),
                    (x + 0.5 * e, y - 2.3 * e),
                    (x + 0.85 * e, y),
                    (x - 0.85 * e, y),
                ),
                bas,
            )
        else:
            for s in (-1, 1):
                ligne(
                    x + s * 0.2 * e,
                    y - 1.6 * e,
                    x + s * 0.34 * e,
                    y - 0.15 * e,
                    bas,
                    0.42 * e,
                )
        remplir(
            trace(
                (x - 0.62 * e, y - 3.0 * e),
                (x, y - 3.5 * e, x + 0.62 * e, y - 3.0 * e),
                (x + 0.5 * e, y - 1.5 * e),
                (x - 0.5 * e, y - 1.5 * e),
            ),
            haut,
        )
        for s in (-1, 1):
            courbe(
                x + s * 0.55 * e,
                y - 2.95 * e,
                x + s * 0.95 * e,
                y - 2.3 * e,
                x + s * 0.62 * e,
                y - 1.7 * e,
                haut,
                0.28 * e,
            )
        ovale(x, y - 3.75 * e, 0.42 * e, 0.48 * e, peau)
        if coiffe:
            remplir(
                trace(
                    (x - 0.48 * e, y - 3.75 * e),
                    (
                        x - 0.5 * e,
                        y - 4.45 * e,
                        x + 0.5 * e,
                        y - 4.45 * e,
                        x + 0.48 * e,
                        y - 3.75 * e,
                    ),
                    (x, y - 4.0 * e, x - 0.48 * e, y - 3.75 * e),
                ),
                coiffe,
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

    # 1.2 -- Ciel et Tatras ----------------------------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 60),
            degrade(0, 0, 0, 56, "#2A5CA8", "#6E9ED2", "#C4D4DE", "#FFE0B0", "#FFC08A"),
        )
        halo(*SOLEIL, 52, 36, "#FFF2C8", 235)
        rayons(*SOLEIL, 28, 112, "#FFFFFF", 32)
        ovale(*SOLEIL, 4.8, 4.8, "#FFFFF0")
        alea = random.Random(966)
        for x, y, l, h in ((35, 9, 9, 2.6), (54, 13, 9, 3.0), (92, 10, 12, 4.0)):
            nuage(x, y, l, h, "#FFFFFF", "#FFE9C8", "#A9B4D4", alea, 28)

    def tatras():
        alea = random.Random(2499)
        montagne(
            [
                (-6, 47),
                (4, 40),
                (11, 44),
                (19, 35),
                (27, 41),
                (35, 33),
                (42, 39),
                (49, 35),
                (57, 42),
                (66, 34),
                (74, 41),
                (84, 36),
                (92, 42),
                (106, 38),
            ],
            62,
            "#B4B9D4",
            "#7480B0",
            alea,
            ("#FFFFFF", "#C2CEEE"),
            40.4,
            1.0,
        )
        brume(47, 12, "#FFE4C0", 190)
        for y, c, g in ((49.6, "#5E8A86", 1), (52.6, "#3E6E66", 2)):  # forêts d'épicéas
            a = random.Random(g)
            for _ in range(nombre(90)):
                x, h = a.uniform(-1, 101), a.uniform(1.8, 3.8)
                yy = y + a.uniform(-0.6, 0.8)
                remplir(
                    trace((x - h * 0.24, yy), (x, yy - h), (x + h * 0.24, yy)),
                    mix(c, "#FFD9A8", a.uniform(0, 0.3)),
                )
            remplir(
                rect(-1, y, 102, 15),
                degrade(0, y, 0, y + 6, c, mix(c, "#FFE0B0", 0.45)),
            )

    # 1.3 -- Vieille ville -----------------------------------------------------

    BRIQUE = ("#8E3E34", "#C8664A", "#F2A06E")

    def appareil(x, y, l, h, graine):
        """Joints de brique en traits clairs et sombres."""
        alea = random.Random(graine)
        joints = QPainterPath()
        for j in range(int(h / 0.56)):
            yy = y + j * 0.56
            for i in range(int(l / 1.1)):
                if alea.random() < 0.5:
                    joints.moveTo(x + i * 1.1 + 0.55 * (j % 2), yy)
                    joints.lineTo(min(x + l, x + i * 1.1 + 0.55 * (j % 2) + 0.8), yy)
        trait(joints, rgba("#6E2A2A", 90), 0.1)

    def tour(x, base, l, h, graine):
        remplir(
            rect(x - l / 2, base - h, l, h),
            degrade(x - l / 2, 0, x + l / 2, 0, *BRIQUE),
        )
        if detail:
            appareil(x - l / 2, base - h, l, h, graine)
        for s in (-1, 1):
            remplir(
                rect(x + s * l / 2 - 0.4, base - h * 0.6, 0.8, h * 0.6),
                "#E9D2B0" if s > 0 else "#A8584A",
            )
        n = int(h / 5.4)
        for k in range(n):
            y = base - 6.6 - k * 5.4
            ligne(x - l / 2, y + 1.0, x + l / 2, y + 1.0, "#F2DEC0", 0.32)
            for s in (-1, 1):
                px = x + s * l * 0.2
                remplir(
                    trace(
                        (px - l * 0.12, y + 0.4),
                        (px - l * 0.12, y - 2.2),
                        (px, y - 3.6),
                        (px + l * 0.12, y - 2.2),
                        (px + l * 0.12, y + 0.4),
                    ),
                    "#F2DEC0",
                )
                remplir(
                    trace(
                        (px - l * 0.08, y + 0.4),
                        (px - l * 0.08, y - 2.0),
                        (px, y - 3.0),
                        (px + l * 0.08, y - 2.0),
                        (px + l * 0.08, y + 0.4),
                    ),
                    "#3A2A44",
                )

    def basilique(x, base):
        """Sainte-Marie : Hejnalica couronnée et tour des cloches."""
        # Nef
        remplir(
            trace(
                (x - 4.4, base),
                (x - 4.4, base - 20),
                (x + 0.6, base - 27),
                (x + 5.6, base - 20),
                (x + 5.6, base),
            ),
            degrade(x - 4, 0, x + 5, 0, *BRIQUE),
        )
        for k in range(5):
            px = x - 3.0 + k * 1.8
            h = 4.6 - abs(k - 2) * 1.4
            remplir(
                trace(
                    (px - 0.45, base - 18.6),
                    (px - 0.45, base - 18.6 - h),
                    (px, base - 19.6 - h),
                    (px + 0.45, base - 18.6 - h),
                    (px + 0.45, base - 18.6),
                ),
                "#F2DEC0",
            )
        remplir(
            trace(
                (x - 1.8, base - 7.6),
                (x - 1.8, base - 15),
                (x + 0.6, base - 18.2),
                (x + 3.0, base - 15),
                (x + 3.0, base - 7.6),
            ),
            "#F2DEC0",
        )
        remplir(
            trace(
                (x - 1.3, base - 7.6),
                (x - 1.3, base - 14.8),
                (x + 0.6, base - 17.2),
                (x + 2.5, base - 14.8),
                (x + 2.5, base - 7.6),
            ),
            degrade(0, base - 17, 0, base - 7, "#4A3E72", "#8E5A7E"),
        )
        for k in (-0.35, 0.6, 1.55):
            ligne(x + k, base - 16.4, x + k, base - 7.6, "#F2DEC0", 0.2)
        # Porche baroque
        remplir(
            rect(x - 3.4, base - 6.0, 8.0, 6.0),
            degrade(x - 3, 0, x + 5, 0, "#D9C2A0", "#FFF3DC"),
        )
        remplir(
            trace(
                (x - 3.8, base - 5.8),
                (x - 2.0, base - 8.4, x + 0.6, base - 8.6),
                (x + 3.2, base - 8.4, x + 5.0, base - 5.8),
            ),
            degrade(x - 3, 0, x + 5, 0, "#3E7E74", "#8EC9B0"),
        )
        remplir(
            trace(
                (x - 0.7, base),
                (x - 0.7, base - 3.2),
                (x + 0.6, base - 4.6, x + 1.9, base - 3.2),
                (x + 1.9, base),
            ),
            "#4A2E34",
        )
        # Tour sud, plus basse, bulbe Renaissance
        bx = x + 9.6
        tour(bx, base, 7.4, 32, 2)
        remplir(rect(bx - 4.1, base - 33, 8.2, 1.1), "#F2DEC0")
        vert = degrade(bx - 4, 0, bx + 4, 0, "#2E6E66", "#7EC4A8", "#4A9484")
        remplir(
            trace(
                (bx - 3.8, base - 33),
                (bx - 4.4, base - 37.4, bx - 1.2, base - 38.4),
                (bx - 1.0, base - 40.4),
                (bx + 1.0, base - 40.4),
                (bx + 1.2, base - 38.4),
                (bx + 4.4, base - 37.4, bx + 3.8, base - 33),
            ),
            vert,
        )
        for s in (-3.2, 3.2):
            ovale(bx + s, base - 34.6, 0.7, 0.9, vert)
            ligne(bx + s, base - 35.2, bx + s, base - 36.8, "#E2B04A", 0.16)
        remplir(
            trace(
                (bx - 1.2, base - 40.4),
                (bx - 1.6, base - 42.6, bx, base - 43.6),
                (bx + 1.6, base - 42.6, bx + 1.2, base - 40.4),
            ),
            vert,
        )
        ligne(bx, base - 43.4, bx, base - 46, "#E2B04A", 0.24)
        ovale(bx, base - 44.8, 0.36, 0.36, "#FFE08A")
        # Hejnalica : flèche gothique, clochetons et couronne dorée
        hx = x - 8.4
        tour(hx, base, 8.0, 38, 1)
        octo = trace(
            (hx - 3.4, base - 37.6),
            (hx - 3.4, base - 47),
            (hx + 3.4, base - 47),
            (hx + 3.4, base - 37.6),
        )
        remplir(octo, degrade(hx - 3.4, 0, hx + 3.4, 0, *BRIQUE))
        for s in (-1.7, 0, 1.7):
            remplir(
                trace(
                    (hx + s - 0.6, base - 39),
                    (hx + s - 0.6, base - 43.6),
                    (hx + s, base - 45.4),
                    (hx + s + 0.6, base - 43.6),
                    (hx + s + 0.6, base - 39),
                ),
                "#F2DEC0",
            )
            remplir(
                trace(
                    (hx + s - 0.36, base - 39),
                    (hx + s - 0.36, base - 43.4),
                    (hx + s, base - 44.6),
                    (hx + s + 0.36, base - 43.4),
                    (hx + s + 0.36, base - 39),
                ),
                "#3A2A44",
            )
        remplir(rect(hx - 4.3, base - 38.2, 8.6, 0.9), "#F2DEC0")
        ardoise = degrade(hx - 4, 0, hx + 4, 0, "#2A3A56", "#7E94B4", "#4A5E82")
        for s in (-3.6, -2.0, 2.0, 3.6):
            remplir(rect(hx + s - 0.5, base - 49.6, 1.0, 2.8), "#B9624A")
            remplir(
                trace(
                    (hx + s - 0.7, base - 49.4),
                    (hx + s, base - 54),
                    (hx + s + 0.7, base - 49.4),
                ),
                ardoise,
            )
            ovale(hx + s, base - 54.2, 0.22, 0.22, "#FFD98A")
        remplir(
            trace(
                (hx - 2.4, base - 47),
                (hx - 0.9, base - 53),
                (hx, base - 65),
                (hx + 0.9, base - 53),
                (hx + 2.4, base - 47),
            ),
            ardoise,
        )
        couronne = trace(
            (hx - 1.3, base - 55.0),
            (hx - 1.7, base - 57.2),
            (hx - 0.9, base - 56.3),
            (hx - 0.5, base - 57.7),
            (hx, base - 56.5),
            (hx + 0.5, base - 57.7),
            (hx + 0.9, base - 56.3),
            (hx + 1.7, base - 57.2),
            (hx + 1.3, base - 55.0),
        )
        remplir(
            couronne, degrade(hx - 1.6, 0, hx + 1.6, 0, "#C98A1E", "#FFF0A0", "#F2B93E")
        )
        ovale(hx, base - 65.2, 0.42, 0.42, "#FFE08A")
        # Trompette du hejnał
        ligne(hx + 1.8, base - 41.6, hx + 5.4, base - 42.6, "#FFD23E", 0.36)
        remplir(
            trace(
                (hx + 5.0, base - 42.8),
                (hx + 6.4, base - 43.8),
                (hx + 6.7, base - 42.2),
                (hx + 5.1, base - 42.2),
            ),
            "#FFD23E",
        )

    def halle(x, base, l):
        """Sukiennice : arcades, attique à mascarons et pavillons."""
        remplir(
            rect(x, base - 9, l, 9),
            degrade(0, base - 9, 0, base, "#FFE9B4", "#F2C98A", "#D9A46E"),
        )
        n = int(l / 2.5)
        for k in range(n):
            px = x + (k + 0.5) * l / n
            remplir(
                trace(
                    (px - 0.95, base),
                    (px - 0.95, base - 3.6),
                    (px, base - 5.6),
                    (px + 0.95, base - 3.6),
                    (px + 0.95, base),
                ),
                degrade(0, base - 5, 0, base, "#4A3248", "#8E5A4E"),
            )
            trait(
                trace(
                    (px - 1.0, base),
                    (px - 1.0, base - 3.6),
                    (px, base - 5.7),
                    (px + 1.0, base - 3.6),
                    (px + 1.0, base),
                    ferme=False,
                ),
                "#FFF6DC",
                0.2,
            )
            remplir(rect(px - 0.4, base - 8.0, 0.8, 1.2), "#7E5A6E")
            # Attique
            remplir(rect(px - 0.7, base - 11.6, 1.4, 1.8), "#C98A64")
            ovale(px, base - 12.8, 0.55, 0.6, "#FFE9B4")
            remplir(
                trace(
                    (px - 0.9, base - 12.2), (px, base - 14.0), (px + 0.9, base - 12.2)
                ),
                "#FFE0A4",
            )
            ovale(px, base - 14.0, 0.26, 0.3, "#FFFBEA")
        remplir(rect(x - 0.4, base - 9.8, l + 0.8, 0.9), "#FFF6DC")
        remplir(rect(x - 0.2, base - 12.2, l + 0.4, 0.5), "#FFF6DC")

    def kamienice(x0, base, graine, n):
        """Maisons bourgeoises de la place."""
        alea = random.Random(graine)
        x = x0
        for k in range(n):
            l, h = alea.uniform(4.6, 6.0), alea.uniform(12, 16)
            c = ("#F2C06E", "#E89A7E", "#A9CFC0", "#FFE9BE", "#D98A8E", "#C9D9A4")[
                (k + graine) % 6
            ]
            remplir(
                rect(x, base - h, l, h),
                degrade(
                    x, 0, x + l, 0, mix(c, "#5E3A5A", 0.22), c, mix(c, "#FFFFFF", 0.3)
                ),
            )
            if k % 2:
                remplir(
                    trace(
                        (x - 0.2, base - h),
                        (x + 0.6, base - h - 1.6),
                        (x + 1.4, base - h - 1.8),
                        (x + l / 2, base - h - 4.4),
                        (x + l - 1.4, base - h - 1.8),
                        (x + l - 0.6, base - h - 1.6),
                        (x + l + 0.2, base - h),
                    ),
                    mix(c, "#FFFFFF", 0.2),
                )
            else:
                remplir(
                    trace(
                        (x - 0.3, base - h),
                        (x + 0.6, base - h - 3.0),
                        (x + l - 0.6, base - h - 3.0),
                        (x + l + 0.3, base - h),
                    ),
                    degrade(x, 0, x + l, 0, "#8E3A34", "#D9704E"),
                )
            for j in range(int(h / 3.4)):
                for i in range(3):
                    px, py = x + (i + 0.5) * l / 3, base - h + 1.4 + j * 3.3
                    remplir(rect(px - 0.55, py - 0.2, 1.1, 1.9), "#FFFBEA")
                    remplir(
                        rect(px - 0.38, py, 0.76, 1.5),
                        "#3E5A86" if (i + j) % 3 else "#FFD98A",
                    )
            ligne(x, base - h, x + l, base - h, "#FFFBEA", 0.36)
            x += l

    def place():
        remplir(
            rect(-1, 65.4, 102, 37),
            degrade(0, 65, 0, 86, "#E9CFA8", "#C9A68E", "#9A7E86"),
        )
        alea = random.Random(12)
        paves = QPainterPath()
        for _ in range(nombre(260)):
            y = 66 + 16 * alea.random() ** 1.4
            e = 0.5 + (y - 66) * 0.07
            x = alea.uniform(-1, 100)
            paves.moveTo(x, y)
            paves.quadTo(x + 0.8 * e, y - 0.5 * e, x + 1.6 * e, y)
        trait(paves, rgba("#FFF6DC", 150), 0.18)
        for x, y, e in (
            (23.6, 68.6, 0.6),
            (26.4, 69.4, 0.66),
            (40, 68.4, 0.6),
            (43.4, 70.6, 0.74),
            (51, 69, 0.62),
            (93, 70.8, 0.78),
            (90, 69.4, 0.7),
        ):
            passant(
                x,
                y,
                e,
                alea.choice(("#D9303E", "#2F6AB4", "#F2B02E", "#3E8E5E", "#FFFFFF")),
                "#33304E",
                "#E9B48E",
                None,
                alea.random() < 0.5,
            )
        for x in (30.4, 33.6, 36.6):  # parasols des fleuristes
            ligne(x, 69.4, x, 66.4, "#6E4A3E", 0.2)
            remplir(
                trace((x - 1.7, 66.8), (x, 64.6), (x + 1.7, 66.8)),
                "#D9303E" if x != 33.6 else "#FFFFFF",
            )
            for k in range(6):
                ovale(
                    x - 1.4 + k * 0.56,
                    69.0 - 0.3 * (k % 2),
                    0.4,
                    0.4,
                    ("#E2307A", "#FFD23E", "#FFFFFF")[k % 3],
                )

    def fiacre(x, y, e):
        """Dorożka cracovienne et son cheval blanc empanaché."""
        with repere(x, y, e):
            halo(0, 0.4, 13, 1.1, "#3E2A44", 170)

            def roue(rx, r):
                painter.setPen(QPen(QColor("#2A1A24"), 0.42))
                painter.setBrush(Qt.BrushStyle.NoBrush)
                painter.drawEllipse(QPointF(rx, -r), r, r)
                painter.setPen(Qt.PenStyle.NoPen)
                for k in range(6):
                    a = k * math.pi / 6
                    ligne(
                        rx - r * math.cos(a),
                        -r - r * math.sin(a),
                        rx + r * math.cos(a),
                        -r + r * math.sin(a),
                        "#D9303E",
                        0.2,
                    )
                ovale(rx, -r, 0.4, 0.4, "#FFD23E")

            roue(8.2, 2.3)
            roue(1.4, 1.8)
            caisse = trace(
                (0, -3.6),
                (0.4, -6.4, 2.6, -5.6),
                (4.0, -4.6, 5.0, -4.6),
                (6.4, -5.0, 7.0, -8.0),
                (9.4, -8.4),
                (10.4, -5.0, 8.6, -3.0),
                (4, -2.0, 0, -3.6),
            )
            remplir(caisse, degrade(0, -8, 0, -2, "#FFFFFF", "#E9DCD9", "#B9A4B0"))
            remplir(
                trace((6.4, -7.6), (6.0, -12.4, 10.6, -12.2), (12.0, -10.4, 9.8, -7.4)),
                degrade(6, 0, 12, 0, "#A81E32", "#5E1428"),
            )
            ovale(1.2, -9.4, 0.9, 1.0, "#E9B48E")
            remplir(
                trace((0.0, -5.6), (0.2, -8.6), (2.2, -8.6), (2.6, -5.6)), "#2A2A4A"
            )
            remplir(rect(0.4, -11.2, 1.7, 1.3), "#1A1624")
            ligne(0.0, -10.0, 2.5, -10.0, "#1A1624", 0.28)
            for px, py, c in ((5.2, -7.4, "#FFD23E"), (7.4, -8.4, "#7EB4D9")):
                ovale(px, py - 1.1, 0.66, 0.76, "#E9B48E")
                remplir(
                    trace(
                        (px - 0.9, py + 2),
                        (px - 0.7, py - 0.5),
                        (px + 0.7, py - 0.5),
                        (px + 0.9, py + 2),
                    ),
                    c,
                )
            ligne(-9, -4.0, 0.4, -3.4, "#5E3A2E", 0.24)
            for pts in (
                [(-9.6, -4.4), (-11.4, -2.6), (-10.8, 0)],
                [(-9.0, -4.4), (-8.4, -2.2), (-8.8, 0)],
                [(-4.0, -4.4), (-3.0, -2.2), (-4.0, 0)],
                [(-3.6, -4.4), (-5.0, -2.2), (-5.4, 0)],
            ):
                remplir(ruban(lisser(pts, 5), (1.1, 0.6, 0.55)), "#EDE6EA")
            corps = trace(
                (-10.0, -5.2),
                (-10.0, -7.6, -8.0, -7.4),
                (-5.4, -7.0, -3.4, -7.4),
                (-1.8, -7.0, -2.2, -4.6),
                (-2.6, -3.4, -4.4, -3.6),
                (-7.0, -3.2, -9.0, -3.6),
            )
            remplir(corps, degrade(0, -7.4, 0, -3.4, "#FFFFFF", "#D9CFDC"))
            remplir(
                trace(
                    (-10.0, -5.6),
                    (-11.6, -8.4, -12.4, -10.4),
                    (-14.4, -9.4, -15.0, -8.2),
                    (-15.0, -7.4, -14.0, -7.6),
                    (-13.0, -8.2, -12.6, -8.0),
                    (-12.0, -6.4, -10.0, -4.6),
                ),
                "#FFFFFF",
            )
            remplir(
                trace(
                    (-12.6, -10.4),
                    (-11.0, -9.4, -9.4, -6.6),
                    (-9.0, -7.6, -11.0, -10.6),
                    (-12.0, -11.4),
                ),
                "#C9BCCB",
            )
            ovale(-13.2, -9.2, 0.22, 0.22, "#1A1624")
            plume(-12.4, -10.8, -80, 2.6, 0.9, "#D9303E")
            courbe(-2.2, -6.6, -0.6, -6.0, -1.0, -3.0, "#C9BCCB", 0.6)
            for px in (-9.2, -3.6):
                ligne(px, -7.3, px, -3.6, "#A81E32", 0.34)

    # 1.4 -- Cigogne sur son nid -----------------------------------------------

    def cigogne(x, y, e, sens):
        with repere(x, y, e, 0, sens):
            # Poteau et nid de branches
            remplir(
                rect(-1.3, 2, 2.6, 46),
                degrade(-1.3, 0, 1.3, 0, "#5E4438", "#A87E5E", "#4A3432"),
            )
            alea = random.Random(7)
            ovale(0, 0.6, 10.4, 3.3, "#4A3230")
            brins = {
                c: QPainterPath() for c in ("#8E6A4A", "#C9A06E", "#5E4234", "#E2C48E")
            }
            for i in range(nombre(190)):
                a, r = alea.uniform(0, 6.283), alea.uniform(0.5, 1.0)
                px, py = 10.2 * r * math.cos(a), 0.4 + 3.2 * r * math.sin(a)
                chemin = brins[list(brins)[i % 4]]
                chemin.moveTo(px - alea.uniform(1, 2.6), py + alea.uniform(-0.8, 0.8))
                chemin.lineTo(px + alea.uniform(1, 2.6), py + alea.uniform(-0.8, 0.8))
            for c, chemin in brins.items():
                trait(chemin, c, 0.3)
            for px, h in ((5.6, 1.0), (7.6, 0.8)):  # cigogneaux
                ovale(px, -2.4 * h, 1.3 * h, 1.7 * h, "#F2EEF4")
                ovale(px - 0.2, -4.6 * h, 0.95 * h, 0.95 * h, "#FFFFFF")
                remplir(
                    trace(
                        (px - 0.9, -5.0 * h), (px - 3.4, -5.8 * h), (px - 0.9, -4.2 * h)
                    ),
                    "#4A3A40",
                )
                ovale(px - 0.5, -4.8 * h, 0.2, 0.2, "#14101A")
            for px in (-1.6, 0.8):
                ligne(px, -1.0, px + 0.2, -9.0, "#E2402E", 0.6)
                ovale(px + 0.1, -5.0, 0.46, 0.46, "#E2402E")
            # Corps, ailes noires repliées
            corps = trace(
                (-5.4, -15.6),
                (-5.6, -10.6, -1.8, -8.4),
                (3.0, -7.0, 6.6, -9.0),
                (8.6, -10.4, 9.0, -11.4),
                (6.0, -14.6, 0.6, -17.6),
                (-3.4, -18.6, -5.4, -15.6),
            )
            remplir(corps, degrade(-4, -18, 5, -8, "#FFFFFF", "#F7F4F4", "#C4C6DA"))
            for i in range(9):
                plume(
                    1.2 + 0.5 * i,
                    -14.4 + 0.5 * i,
                    33 + 2.6 * i,
                    10.6 - 0.7 * i,
                    1.4,
                    ("#1A1C2A", "#343A54")[i % 2],
                    rgba("#8E9AC0", 150),
                )
            remplir(
                trace(
                    (-2.4, -16.8),
                    (3.4, -15.6, 6.6, -11.0),
                    (3.0, -10.4, -0.4, -12.0),
                    (-2.6, -13.6, -2.4, -16.8),
                ),
                "#FFFFFF",
            )
            for k in range(4):
                courbe(
                    -1.4 + k,
                    -14.8 + k * 0.6,
                    1.4 + k,
                    -13.4 + k * 0.6,
                    3.4 + k * 0.7,
                    -11.4 + k * 0.2,
                    "#C4C6DA",
                    0.17,
                )
            cou = lisser(
                [(-3.4, -14.4), (-6.0, -18.4), (-5.4, -23.0), (-6.6, -26.6)], 8
            )
            remplir(
                ruban(cou, (3.6, 2.0, 1.45, 1.4)),
                degrade(-8, 0, -3, 0, "#FFFFFF", "#FFFFFF", "#D2D2E2"),
            )
            for k in range(6):
                courbe(
                    -5.8 + k * 0.5,
                    -17,
                    -5.6 + k * 0.5,
                    -14.6,
                    -4.8 + k * 0.6,
                    -12.6,
                    "#D9D9E6",
                    0.24,
                )
            ovale(-6.9, -27.0, 1.85, 1.6, "#FFFFFF")
            remplir(
                trace(
                    (-8.2, -27.9),
                    (-13.0, -27.0, -18.4, -24.6),
                    (-13.0, -25.2, -8.2, -26.0),
                ),
                degrade(-18, 0, -8, 0, "#F27A3E", "#E2402E", "#B92A2A"),
            )
            courbe(-8.2, -26.9, -13, -26.3, -18, -24.7, "#7E1A22", 0.14)
            remplir(
                trace(
                    (-8.4, -27.2),
                    (-7.6, -27.7, -6.8, -27.3),
                    (-7.6, -26.7, -8.4, -27.0),
                ),
                "#1A1624",
            )
            ovale(-7.5, -27.25, 0.24, 0.24, "#FFFFFF")
            ovale(-7.5, -27.25, 0.13, 0.13, "#0A0A12")

    # 1.5 -- Bison d'Europe ----------------------------------------------------

    def bison(x, y, e, sens):
        fonce, brun, roux = "#3A2220", "#6E4430", "#B97E4E"
        with repere(x, y, e, 0, sens):
            halo(1, 0.6, 21, 2.2, "#241A30", 200)
            for pts, l, c in (
                (
                    [(9.6, -12), (11.0, -7), (9.4, -4), (10.0, 0)],
                    (4.4, 2.6, 1.7, 1.7),
                    fonce,
                ),
                ([(-7.6, -10), (-7.0, -5.4), (-7.0, 0)], (4.0, 2.4, 1.9), fonce),
                (
                    [(13.6, -12), (15.6, -7), (13.8, -3.8), (14.6, 0.4)],
                    (5.4, 3.0, 1.9, 1.8),
                    brun,
                ),
                ([(-3.6, -10), (-3.4, -5), (-3.6, 0.4)], (4.8, 2.8, 2.1), brun),
            ):
                remplir(ruban(lisser(pts, 7), l), c)
                px, py = pts[-1]
                remplir(
                    trace(
                        (px - 1.2, py - 1.0),
                        (px + 1.2, py - 1.0),
                        (px + 1.5, py + 0.6),
                        (px - 1.7, py + 0.6),
                    ),
                    "#1A1218",
                )
            trait(trace((17.0, -19), (19.4, -15, 18.4, -8.6), ferme=False), fonce, 0.8)
            for k in range(5):
                courbe(
                    18.4,
                    -9.0,
                    18.2 + k * 0.3,
                    -6.6,
                    17.6 + k * 0.5,
                    -4.2,
                    "#241618",
                    0.4,
                )
            corps = trace(
                (-12.0, -20),
                (-10.8, -27.4, -4.0, -29.6),
                (2.0, -30.0, 6.6, -24.4),
                (10.6, -21.6, 14.6, -21.6),
                (18.6, -20.6, 18.0, -14.4),
                (17.4, -9.6, 12.6, -8.8),
                (6.0, -8.4, 1.6, -7.4),
                (-5.4, -6.2, -9.6, -8.4),
                (-13.0, -12.4, -12.0, -20),
            )
            remplir(corps, degrade(-6, -29, 8, -7, roux, "#8E5A3C", brun, fonce))
            with decoupe(corps):
                pelage(
                    [(-9, -25), (0, -26), (8, -20), (16, -18)],
                    4,
                    1.5,
                    0.3,
                    1,
                    (roux, brun, "#D9A06A"),
                    0.17,
                    8,
                    330,
                )
                pelage(
                    [(-10, -14), (0, -13), (12, -13)],
                    4,
                    1.6,
                    0.3,
                    1,
                    (brun, fonce, "#A86E46"),
                    0.17,
                    9,
                    330,
                )
            # Crinière, barbe et tête basse
            tete = trace(
                (-8.0, -23.4),
                (-12.6, -24.6, -15.6, -21.6),
                (-18.4, -18.0, -19.6, -12.6),
                (-20.2, -9.4, -18.4, -8.4),
                (-15.4, -7.6, -13.4, -10.0),
                (-9.6, -12.4, -7.0, -14.6),
                (-5.6, -20, -8.0, -23.4),
            )
            pelage(
                [(-8, -16), (-9.6, -11), (-11, -8.6)],
                2.6,
                4.2,
                -0.1,
                1,
                ("#241618", fonce, brun),
                0.42,
                3,
                100,
            )
            remplir(tete, degrade(-19, -16, -7, -16, brun, "#5E3A2C", fonce))
            with decoupe(tete):
                pelage(
                    [(-9, -21), (-13, -20), (-16, -14)],
                    3.4,
                    1.5,
                    -0.1,
                    1,
                    (roux, "#4A2C24", "#8E5A3C"),
                    0.18,
                    5,
                    190,
                )
            for px, py, s in ((-14.4, -22.6, -1), (-8.4, -23.0, 1)):  # cornes
                axe = lisser(
                    [
                        (px, py),
                        (px + s * 2.6, py - 1.4),
                        (px + s * 2.7, py - 4.8),
                        (px + s * 1.5, py - 6.8),
                    ],
                    7,
                )
                remplir(ruban(axe, (1.8, 1.6, 1.0, 0.15)), "#1E161E")
                trait(ruban(axe, (1.8, 1.6, 1.0, 0.15), 0.3, 0.42), "#8E8494", 0.17)
            pelage(
                [(-13.4, -23.4), (-11, -24.0), (-8.6, -22.6)],
                1.6,
                2.4,
                -0.5,
                1,
                (roux, brun, fonce),
                0.36,
                6,
                60,
            )
            remplir(
                trace(
                    (-7.0, -20.6),
                    (-4.0, -21.8, -3.0, -19.8),
                    (-4.6, -18.4, -7.2, -18.8),
                ),
                brun,
            )
            remplir(
                trace(
                    (-19.7, -12.4),
                    (-20.6, -9.0, -18.6, -8.2),
                    (-16.4, -7.6, -15.2, -9.6),
                    (-15.4, -11.8, -17.6, -12.8),
                ),
                "#2A1A20",
            )
            remplir(
                trace(
                    (-19.8, -9.0), (-18, -7.7, -15.4, -9.0), (-17.4, -9.4, -19.8, -9.0)
                ),
                "#D9C2B4",
            )
            for px in (-18.9, -17.0):
                ovale(px, -10.6, 0.4, 0.5, "#0A0810")
            ovale(-15.0, -16.8, 0.86, 0.78, "#120C14")
            ovale(-15.3, -17.1, 0.24, 0.24, "#FFFFFF")
            courbe(-16.2, -17.6, -15, -18.4, -13.6, -17.4, "#D9A06A", 0.3)
            pelage(
                [(-14.8, -8.6), (-13.4, -9.4), (-11.6, -10.6)],
                0.6,
                4.0,
                0.1,
                1,
                (brun, fonce, "#241618"),
                0.36,
                7,
                46,
            )

    # 1.6 -- Prairie, coquelicots et frise de Łowicz ---------------------------

    def coquelicot(x, y, r, pied):
        courbe(x, y, x + 1, (y + pied) / 2, x - 0.4, pied, "#5E8A44", 0.34)
        for a, c in (
            (180, "#B9141E"),
            (0, "#C81A24"),
            (-90, "#F2342E"),
            (90, "#E2242A"),
        ):
            with repere(x, y, r, a):
                petale = trace(
                    (-0.05, 0),
                    (0.0, -0.62, 0.42, -0.98, 0.74, -0.7),
                    (1.0, -0.5, 0.92, -0.24, 1.0, 0.0),
                    (0.92, 0.26, 1.0, 0.5, 0.74, 0.72),
                    (0.42, 0.98, 0.0, 0.62, -0.05, 0),
                )
                remplir(
                    petale,
                    degrade(
                        0, 0, 1, 0, mix(c, "#4A0A1A", 0.45), c, mix(c, "#FF9A7E", 0.35)
                    ),
                )
                for q in (-0.4, -0.1, 0.2, 0.46):
                    courbe(
                        0.3, q * 0.5, 0.6, q, 0.9, q * 0.9, rgba("#7E0A1A", 90), 0.04
                    )
        ovale(x, y, r * 0.24, r * 0.22, "#1E1420")
        for k in range(8 if detail else 4):
            a = k * 0.785
            ovale(
                x + r * 0.36 * math.cos(a),
                y + r * 0.32 * math.sin(a),
                r * 0.05,
                r * 0.05,
                "#1E1420",
            )

    def prairie():
        alea = random.Random(31)
        pts = lisser(
            [(-2, 80), (18, 81.6), (38, 80.4), (60, 79.4), (82, 78.6), (102, 80)], 8
        )
        remplir(
            trace(*pts, (102, 102), (-2, 102)),
            degrade(0, 78, 0, 98, "#A9C45A", "#6E9E4A", "#3E7244"),
        )
        herbes(
            520,
            (-1, 80, 101, 97),
            3.0,
            ("#D9DC7A", "#8EBE54", "#3E7E44", "#F2E4A0"),
            alea,
        )

    def fleurs():
        alea = random.Random(5)
        for x, y, r in (
            (3.6, 86.4, 2.3),
            (31.6, 86.6, 2.2),
            (36.8, 90.0, 2.7),
            (43.4, 86.6, 2.2),
            (48.4, 90.6, 2.4),
            (24.6, 89.6, 2.5),
            (9.6, 89.8, 2.7),
            (95.6, 88.4, 2.4),
            (90, 91, 2.1),
        ):
            coquelicot(x, y, r, 97)
        for _ in range(nombre(24)):  # bleuets
            x, y = alea.uniform(0, 100), alea.uniform(86, 93)
            corolle(x, y, 0.95, 8, alea.uniform(0, 45), "#3E62D9", "#1E2A8E", 0.34, 0.3)

    def frise():
        """Découpage de papier de Łowicz : coqs, fleurs et rubans."""
        remplir(rect(-1, 92.8, 102, 9), "#16141E")
        for y in (93.1, 99.5):
            for i in range(68):
                ovale(
                    -0.6 + i * 1.5,
                    y + 0.2,
                    0.42,
                    0.42,
                    ("#F2342E", "#FFD23E", "#3EAE5E", "#38A0E2", "#F26AAE")[i % 5],
                )
        for i in range(7):
            x = 7.4 + i * 14.2
            for a, l in (
                (-150, 4.4),
                (-172, 5.2),
                (165, 4.4),
                (-30, 4.4),
                (-8, 5.2),
                (15, 4.4),
            ):
                plume(x, 96.6, a, l, 1.0, "#2E9E52", "#A9E07A")
            for r, c in (
                (2.7, "#E2242A"),
                (2.0, "#FFD23E"),
                (1.35, "#F26AAE"),
                (0.7, "#FFFFFF"),
            ):
                corolle(x, 96.4, r, 10, i * 9, c, c, 0.42, 0.2)
            ovale(x, 96.4, 0.42, 0.42, "#2F62D9")
            xc = x + 7.1
            for s in (-1, 1):  # coqs affrontés
                with repere(xc + s * 1.5, 97.0, 0.5, 0, s):
                    for k, c in enumerate(("#38A0E2", "#3EAE5E", "#FFD23E", "#F26AAE")):
                        courbe(
                            1.6,
                            -0.6,
                            4.2,
                            -5.4 + k,
                            5.4 - 0.2 * k,
                            0.4 + k * 0.6,
                            c,
                            0.8,
                        )
                    remplir(
                        trace(
                            (-2.4, -1.4),
                            (-2.0, 1.6, 0.6, 1.8),
                            (2.8, 1.4, 2.6, -0.8),
                            (0, -0.6, -1.2, -3.4),
                            (-2.0, -3.8, -2.4, -1.4),
                        ),
                        "#E2242A",
                    )
                    ovale(-1.8, -3.6, 1.0, 1.0, "#FFD23E")
                    remplir(trace((-2.6, -3.8), (-3.8, -3.3), (-2.6, -3.0)), "#F27A2E")
                    for q in (-2.3, -1.7, -1.1):
                        ovale(q, -4.8, 0.44, 0.6, "#E2242A")
                    ovale(-2.0, -3.7, 0.2, 0.2, "#16141E")
                    ligne(0, 1.6, 0, 3.4, "#FFD23E", 0.36)

    # 1.7 -- Drapeau -----------------------------------------------------------

    def drapeau():
        l, h = 20.0, 12.5
        with cadre_drapeau(l, h):
            painter.fillRect(QRectF(0, 0, l, h), QColor("#DC143C"))
            painter.fillRect(QRectF(0, 0, l, h / 2), QColor("#FFFFFF"))

    # 1.8 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        tatras()
        volee(((90, 24, 0.7), (93.4, 22.4, 0.55), (87, 22.6, 0.5)), "#4A5A8E")
        kamienice(-3, 66, 1, 5)
        kamienice(87, 66, 4, 3)
        halle(21, 66, 34)
        basilique(70, 66.4)
        place()
        fiacre(37, 77.4, 0.62)
        prairie()
        cigogne(11.4, 54.6, 0.98, -1)
        bison(73, 91.4, 0.98, 1)
        fleurs()
        frise()
        assombrir_bords("#241A3E", 95)
        drapeau()
    finally:
        painter.restore()
