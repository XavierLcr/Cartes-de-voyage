################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.182 – Pérou                                                              #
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


def draw_peru_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    Lever du jour sur Machu Picchu : la cité inca et ses terrasses, le Huayna
    Picchu et les brumes de l'Urubamba. Un lama paré de pompons, un condor des
    Andes et une femme quechua filant la laine animent le premier plan, bordé
    d'un mur polygonal à la pierre aux douze angles et de fleurs de cantuta,
    fleur nationale.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (72.0, 17.0)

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

    def branche(points, largeurs, sombre, moyen, clair, graine=1):
        """Branche ou tronc, éclairé d'un côté, avec quelques fibres."""
        axe = lisser(points, 9)
        remplir(ruban(axe, largeurs), sombre)
        remplir(ruban(axe, largeurs, 0.0, 1), moyen)
        remplir(ruban(axe, largeurs, 0.5, 0.95), clair)
        if not detail:
            return
        alea = random.Random(graine)
        fibres = QPainterPath()
        for _ in range(nombre(10 + 1.5 * len(axe))):
            i = alea.randint(0, len(axe) - 4)
            x, y = axe[i]
            xb, yb = axe[min(len(axe) - 1, i + alea.randint(3, 8))]
            d = alea.uniform(-0.7, 0.7) * min(largeurs[0], largeurs[-1])
            fibres.moveTo(x + d, y + d)
            fibres.lineTo(xb + d, yb + d)
        trait(fibres, rgba(sombre, 130), 0.14)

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

    # 1.2 -- Ciel et cordillère ------------------------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 62),
            degrade(0, 0, 0, 56, "#1650A0", "#4F9CD9", "#B4DEE9", "#FFF0C4", "#FFD9A4"),
        )
        halo(*SOLEIL, 52, 38, "#FFF9DC", 235)
        rayons(*SOLEIL, 28, 112, "#FFFFFF", 32)
        ovale(*SOLEIL, 4.8, 4.8, "#FFFFF2")
        alea = random.Random(1911)
        for x, y, l, h in ((34, 22, 9, 3.0), (92, 27, 11, 3.8), (47, 9.4, 8, 2.2)):
            nuage(x, y, l, h, "#FFFFFF", "#FFF0D4", "#A8BEDC", alea, 28)

    def cordillere():
        alea = random.Random(6)
        montagne(
            [
                (-6, 42),
                (5, 31),
                (13, 36),
                (24, 28),
                (34, 38),
                (47, 32),
                (58, 38),
                (76, 29),
                (84, 34),
                (94, 27.4),
                (107, 37),
            ],
            62,
            "#A9B9D0",
            "#7488B8",
            alea,
            ("#FFFFFF", "#C2D2F0"),
            33.4,
            0.9,
        )
        brume(44, 14, "#FFF0D4", 190)

    def piton(profil, base, tons, graine, touffes):
        """Pain de sucre andin couvert de forêt de nuages."""
        contour = trace(*lisser(profil, 8), (profil[-1][0], base), (profil[0][0], base))
        x1, x2 = profil[0][0], profil[-1][0]
        remplir(contour, degrade(x1, 0, x2, 0, *tons))
        alea = random.Random(graine)
        haut = min(y for _, y in profil)
        with decoupe(contour):
            cx = min(profil, key=lambda p: p[1])[0]
            for _ in range(9):  # couloirs rocheux
                x = cx + alea.uniform(-0.5, 0.7) * (x2 - cx)
                y = haut + alea.uniform(2, 16)
                axe = zigzag(
                    x, y, x + (x - cx) * 0.7, y + alea.uniform(8, 20), 7, 0.9, alea
                )
                remplir(ruban(axe, (0.3, 1.5, 1.1, 0.3)), rgba("#D9CDBE", 130))
                remplir(
                    ruban(axe, (0.3, 1.5, 1.1, 0.3), 0.1, 0.9), rgba("#3E4A5E", 110)
                )
            for _ in range(nombre(touffes)):
                t = alea.random()
                y = haut + (base - haut) * t
                x = alea.uniform(x1, x2)
                c = mix(
                    alea.choice(("#2E6A4A", "#4A8A50", "#8EB45E", "#1E4E44")),
                    "#D9E4D2",
                    0.24,
                )
                ovale(
                    x, y, alea.uniform(0.4, 1.1), alea.uniform(0.3, 0.8), rgba(c, 190)
                )

    def pitons():
        piton(
            [(-4, 62), (2, 53), (8, 47), (14, 50), (20, 57), (27, 62)],
            66,
            ("#5E8A7E", "#7EA88A", "#4A7470"),
            3,
            200,
        )
        piton(
            [(66, 60), (74, 52), (82, 45), (90, 42.6), (97, 46), (105, 52)],
            66,
            ("#6E9A84", "#8EB48E", "#54806E"),
            4,
            230,
        )
        brume(57, 8, "#FFF6E4", 200)
        # Huayna Picchu et son épaule
        piton(
            [
                (26, 60),
                (31, 51),
                (35.6, 40),
                (39.6, 27),
                (43.4, 20.4),
                (47, 19.4),
                (50, 24),
                (53.4, 34),
                (57.4, 43),
                (60.4, 45),
                (63.4, 42),
                (66.4, 44),
                (70, 52),
                (75, 60),
            ],
            66,
            ("#2E5E54", "#5E9462", "#8EB46A", "#4A7E5E"),
            5,
            520,
        )
        for x, y, l, h in ((24, 54, 13, 3.2), (76, 53, 13, 3.4), (49, 58, 15, 2.4)):
            nuage(
                x, y, l, h, "#FFFFFF", "#FFF6E6", "#D2DCE6", random.Random(int(x)), 30
            )

    # 1.3 -- Cité inca ---------------------------------------------------------

    def eperon():
        alea = random.Random(18)
        terre = trace(
            (-2, 66),
            (12, 62, 24, 58.4),
            (40, 55.4, 56, 56),
            (74, 56.4, 88, 60),
            (96, 61.6, 102, 62.4),
            (102, 102),
            (-2, 102),
        )
        remplir(
            terre, degrade(0, 55, 0, 96, "#A9D46A", "#6EAE4E", "#3E8246", "#1F563E")
        )
        herbes(140, (0, 60, 100, 70), 0.9, ("#D9F08E", "#8EC95A", "#3E7E44"), alea)

    def gradins(x, y, l, n, pas, retrait, courbure, tons):
        """Terrasses agricoles : murets de pierre et bandes d'herbe."""
        alea = random.Random(int(x * 7 + y))
        for k in range(n):
            yy = y + k * pas
            a, b = x - k * retrait, x + l + k * retrait
            m = (a + b) / 2
            remplir(
                trace(
                    (a, yy),
                    (m, yy + courbure, b, yy),
                    (b, yy + pas),
                    (m, yy + pas + courbure, a, yy + pas),
                ),
                degrade(0, yy, 0, yy + pas * 1.4, *tons),
            )
            n_pierres = max(6, int((b - a) / 0.62))
            for i in range(n_pierres):
                t = (i + 0.5) / n_pierres
                px = a + (b - a) * t
                py = yy + pas + 2 * courbure * t * (1 - t)
                h = pas * 0.42
                remplir(
                    rect(px - 0.29, py - h + alea.uniform(-0.05, 0.05), 0.56, h),
                    alea.choice(("#D9CFBE", "#B9AFA4", "#EDE4D0", "#9A9290")),
                )

    def maison(x, y, l, h, d, alea):
        """Bâtiment inca sans toit : pignon, portes et niches trapézoïdales."""
        mur1, mur2 = degrade(x, 0, x + l, 0, "#A89E98", "#D9CFBE"), degrade(
            x + l, 0, x + l + d, 0, "#F7EFDC", "#D2C6B4"
        )
        halo(x + l / 2, y + 0.2, l * 0.9, 0.5, "#2E4A3A", 150)
        remplir(
            trace(
                (x + 0.6, y - h * 0.5),
                (x + l + d, y - h * 0.5),
                (x + l + d, y - h),
                (x + 0.6, y - h),
            ),
            "#8E8688",
        )
        remplir(rect(x, y - h, l, h), mur1)
        remplir(
            trace(
                (x + l, y),
                (x + l, y - h),
                (x + l + d / 2, y - h * 1.62),
                (x + l + d, y - h * 0.94),
                (x + l + d, y - 0.24),
            ),
            mur2,
        )
        for i in range(max(1, int(l / 1.5))):
            px = x + (i + 0.5) * l / max(1, int(l / 1.5))
            remplir(
                trace(
                    (px - 0.3, y),
                    (px - 0.22, y - h * 0.62),
                    (px + 0.22, y - h * 0.62),
                    (px + 0.3, y),
                ),
                "#4A4450",
            )
        remplir(
            trace(
                (x + l + d * 0.38, y - h * 0.7),
                (x + l + d * 0.42, y - h * 1.1),
                (x + l + d * 0.58, y - h * 1.1),
                (x + l + d * 0.62, y - h * 0.7),
            ),
            "#5E5660",
        )
        if detail:
            for _ in range(int(l * h * 1.4)):
                px, py = alea.uniform(x, x + l - 0.4), alea.uniform(y - h, y - 0.2)
                ligne(px, py, px + 0.4, py, rgba("#6E6468", 130), 0.08)
        ligne(x, y - h, x + l, y - h, "#FFF9E9", 0.2)

    def cite():
        alea = random.Random(15)
        # Intihuatana et temples, sur leur pyramide de terrasses
        gradins(27, 52.6, 9, 6, 1.0, 1.3, 0.3, ("#BCE07A", "#7EBE5A"))
        maison(27.4, 53, 3.4, 1.9, 1.4, alea)
        maison(32.4, 53, 2.0, 1.5, 1.0, alea)
        remplir(
            trace((30.8, 51.4), (31.0, 49.9), (31.6, 49.9), (31.9, 51.4)), "#E9DFCE"
        )
        for y, xs in (
            (58.4, (41, 46.4, 51.6, 57.4, 63.6, 69.4)),
            (61.2, (38, 43.6, 49.4, 55.6, 61.4, 67.8, 74.2)),
            (64.2, (42, 48, 54.6, 60.6, 66.8, 73.4, 79)),
        ):
            ligne(xs[0] - 1, y + 0.3, xs[-1] + 5, y + 0.3, "#C9BFB0", 0.5)
            for x in xs:
                maison(
                    x + alea.uniform(-0.4, 0.4),
                    y,
                    alea.uniform(2.6, 3.8),
                    alea.uniform(1.5, 2.1),
                    1.4,
                    alea,
                )
        # Grande place herbeuse et longues terrasses
        remplir(trace((20, 61), (32, 59.4), (38, 62), (24, 65)), "#A9DC6A")
        gradins(44, 66.4, 44, 8, 1.75, 1.2, 1.5, ("#B4DC6E", "#6EB04E"))
        gradins(3, 66.6, 26, 7, 1.7, 1.7, 1.1, ("#A4D064", "#5EA048"))
        for x, y, e in ((13, 70.4, 0.42), (17, 73.4, 0.5), (92, 72, 0.5)):  # visiteurs
            passant(
                x,
                y,
                e,
                alea.choice(("#E2443A", "#2F8AD9", "#FFC83E")),
                "#3E4A6E",
                "#B97A56",
                "#FFF3D0",
            )

    # 1.4 -- Condor des Andes --------------------------------------------------

    def condor(x, y, e, angle):
        with repere(x, y, e, angle):
            for s in (-1, 1):
                axe = lisser([(0, 0), (s * 7, -3.4), (s * 16, -3.0), (s * 23, -4.6)], 9)
                for i in range(20):  # rémiges, doigts écartés au bout
                    t = i / 19
                    px, py = axe[int(t * (len(axe) - 1))]
                    a = 90 - s * (4 + 78 * max(0, t - 0.45) ** 1.1 * 1.6)
                    l = 6.2 if t < 0.7 else 6.2 + 8 * (t - 0.7)
                    plume(
                        px,
                        py,
                        a,
                        l,
                        1.5 if t < 0.7 else 0.95,
                        ("#1E2030", "#2E3348")[i % 2],
                        rgba("#6E7A9A", 150),
                    )
                for i in range(12):
                    t = 0.1 + i / 11 * 0.56
                    px, py = axe[int(t * (len(axe) - 1))]
                    plume(
                        px,
                        py,
                        90 - s * 6,
                        3.4,
                        1.4,
                        ("#FFFFFF", "#D9E0EC")[i % 2],
                        rgba("#8E9ABA", 150),
                    )
                remplir(ruban(axe, (1.8, 1.5, 1.2, 0.4)), "#1A1C2A")
            for i in range(5):
                plume(0, 3.6, 66 + i * 12, 6.0, 1.7, "#1E2030", "#5E6A8A")
            ovale(0, 1.4, 1.9, 4.4, "#1A1C2A")
            ovale(0, -2.8, 1.5, 1.0, "#FFFFFF")
            ovale(0, -4.0, 0.85, 1.05, "#D98A7E")
            remplir(trace((-0.4, -4.7), (0, -6.2), (0.4, -4.7)), "#FFF0CE")

    # 1.5 -- Mur polygonal -----------------------------------------------------

    def mur_inca():
        """Pierres polygonales ajustées sans mortier."""
        alea = random.Random(23)
        haut = lisser([(-2, 87.6), (20, 86.6), (46, 88.4), (74, 87.0), (102, 88.4)], 8)
        mur = trace(*haut, (102, 102), (-2, 102))
        remplir(mur, "#3E3642")
        lits, joints = (86.0, 91.8, 96.8, 102.4), []
        for j in range(3):  # joints verticaux, décalés d'un rang à l'autre
            x, rang = -6.0 - 3.2 * j, []
            while x < 110:
                rang.append((x + alea.uniform(-0.7, 0.7), x + alea.uniform(-0.7, 0.7)))
                x += alea.uniform(6.4, 11.6)
            joints.append(rang)
        bords = []
        for j, y in enumerate(lits):  # chaque lit épouse les angles des deux rangs
            xs = [p[1] for p in joints[j - 1]] if j else []
            xs += [p[0] for p in joints[j]] if j < 3 else []
            bords.append(
                sorted(
                    (x, y + (alea.uniform(-1.0, 1.0) if 0 < j < 3 else 0)) for x in xs
                )
            )
        with decoupe(mur):
            for j, rang in enumerate(joints):
                for (a1, a2), (b1, b2) in zip(rang, rang[1:]):
                    pts = [p for p in bords[j] if a1 <= p[0] <= b1] + [
                        p for p in reversed(bords[j + 1]) if a2 <= p[0] <= b2
                    ]
                    mx, my = sum(p[0] for p in pts) / len(pts), sum(
                        p[1] for p in pts
                    ) / len(pts)
                    ton = alea.choice(
                        ("#B9AC9E", "#A89C98", "#C9BCA8", "#9A9094", "#B4A28E")
                    )
                    pierre = trace(*pts)
                    remplir(
                        pierre,
                        degrade(
                            mx - 3,
                            my - 3,
                            mx + 3,
                            my + 3,
                            mix(ton, "#FFF6E0", 0.5),
                            ton,
                            mix(ton, "#2E2A44", 0.38),
                        ),
                    )
                    with decoupe(pierre):
                        for _ in range(9 if detail else 3):
                            ovale(
                                mx + alea.uniform(-4, 4),
                                my + alea.uniform(-2.4, 2.4),
                                alea.uniform(0.15, 0.5),
                                alea.uniform(0.1, 0.24),
                                rgba(
                                    alea.choice(("#FFFBEA", "#5E545E", "#C9C27A")), 120
                                ),
                            )
                        trait(
                            trace(*[(px + 0.24, py + 0.3) for px, py in pts]),
                            rgba("#FFF9EA", 130),
                            0.3,
                        )
                    trait(pierre, "#3E3642", 0.42)
        for x, _ in haut[::2]:
            ovale(x, 87.4 + alea.uniform(-0.1, 0.4), 2.2, 0.62, "#6EA04A")
        herbes(130, (-1, 86.4, 101, 88.4), 2.2, ("#B4DC6A", "#6EA84A", "#3E7A42"), alea)

    # 1.6 -- Lama --------------------------------------------------------------

    def lama(x, y, e, sens=1):
        creme, ombre = "#FFF6E4", "#D2B9A4"
        with repere(x, y, e, 0, sens):
            halo(0, 0.4, 14, 1.7, "#1E3A2E", 170)
            for px, c in ((-4.6, ombre), (6.8, ombre), (-7.4, creme), (9.2, creme)):
                jambe = lisser([(px, -13), (px - 0.3, -7), (px + 0.2, -0.4)], 6)
                remplir(
                    ruban(jambe, (2.1, 1.25, 0.8)),
                    degrade(px - 2, 0, px + 2, 0, c, mix(c, "#A8887A", 0.35)),
                )
                remplir(
                    trace(
                        (px - 0.9, -1.0),
                        (px + 1.0, -1.0),
                        (px + 1.2, 0.2),
                        (px - 1.3, 0.2),
                    ),
                    "#4A3634",
                )
            corps = trace(
                (-10.6, -20),
                (-11.4, -13.6, -8.0, -10.4),
                (0, -8.6, 8.6, -10.4),
                (12.6, -12.4, 12.4, -18.4),
                (12.0, -23.4, 6.0, -23.6),
                (-1, -23.0, -5.0, -23.4),
                (-9.6, -24, -10.6, -20),
            )
            remplir(corps, degrade(-8, -24, 8, -9, "#FFFFFF", creme, ombre))
            with decoupe(corps):
                pelage(
                    [(-10, -20), (0, -21), (11, -20)],
                    2.6,
                    1.9,
                    0.1,
                    1,
                    ("#FFFFFF", "#D9C2AC", "#FFFBF0"),
                    0.3,
                    3,
                    190,
                )
                pelage(
                    [(-9, -13), (0, -12), (11, -13)],
                    1.8,
                    1.9,
                    0.1,
                    1,
                    ("#FFFFFF", "#C9AE9A", "#F7E9D4"),
                    0.3,
                    4,
                    150,
                )
            remplir(
                trace(
                    (11.6, -21.6),
                    (14.8, -20.6, 14.4, -16.0),
                    (13.2, -15.0, 12.0, -16.4),
                ),
                creme,
            )
            # Couverture tissée et pompons
            tapis = trace(
                (-4.6, -23.7),
                (1, -23.0, 6.6, -23.8),
                (8.2, -18.4, 7.4, -13.4),
                (1.0, -12.2, -5.4, -13.4),
                (-6.4, -18.4, -4.6, -23.7),
            )
            remplir(tapis, "#C8243E")
            with decoupe(tapis):
                for k, c in enumerate(
                    ("#FFC83E", "#2F8AB4", "#FFFFFF", "#7E2A7E", "#2FA06A", "#FF7A2E")
                ):
                    yy = -22.4 + k * 1.62
                    courbe(-7, yy, 1, yy + 1.0, 9, yy, c, 0.62)
                    for i in range(9):
                        px = -5.6 + i * 1.6
                        remplir(
                            trace(
                                (px, yy + 0.8),
                                (px + 0.5, yy + 1.35),
                                (px, yy + 1.9),
                                (px - 0.5, yy + 1.35),
                            ),
                            rgba("#FFF3CE", 220),
                        )
            for i in range(12):
                px = -5.2 + i * 1.12
                py = -13.3 + 0.9 * math.sin(math.pi * i / 11)
                ligne(
                    px, py, px, py + 1.5, ("#FFC83E", "#E2307A", "#2FA06A")[i % 3], 0.42
                )
            # Cou laineux
            cou = lisser([(-7.0, -17.6), (-10.4, -25), (-10.8, -33), (-10.6, -37.4)], 8)
            remplir(
                ruban(cou, (4.4, 3.0, 2.3, 2.2)),
                degrade(-13, 0, -6, 0, "#FFFFFF", creme, ombre),
            )
            pelage(
                [(-7.6, -19), (-10.4, -26), (-10.6, -35)],
                2.2,
                1.7,
                0.1,
                1,
                ("#FFFFFF", "#D2B9A2", "#FFFBF0"),
                0.28,
                5,
                160,
            )
            # Colliers et clochette
            for k, (px, py, l) in enumerate(((-10.7, -30.0, 2.8), (-10.2, -25.4, 3.2))):
                courbe(
                    px - l,
                    py,
                    px,
                    py + 2.0,
                    px + l,
                    py - 0.4,
                    ("#E2303A", "#2F8AB4")[k],
                    0.9,
                )
                for i in range(7):
                    t = i / 6
                    qx = px - l + 2 * l * t
                    qy = py + 4 * t * (1 - t) * 1.0 + 0.7
                    ovale(
                        qx,
                        qy,
                        0.6,
                        0.66,
                        ("#FFC83E", "#E2307A", "#2FA06A", "#FF7A2E")[(i + k) % 4],
                    )
            ovale(
                -10.4, -22.6, 0.9, 1.05, radial(-10.7, -23, 1.4, "#FFF0A8", "#D9962E")
            )
            # Tête
            for s, c in ((1.6, ombre), (-0.6, creme)):
                remplir(
                    trace(
                        (-10.4 + s, -40.0),
                        (-12.0 + s, -43.4, -10.6 + s, -46.4),
                        (-8.8 + s, -44.6, -9.0 + s, -41.4),
                        (-9.2 + s, -40.2, -10.4 + s, -40.0),
                    ),
                    c,
                )
                remplir(
                    trace(
                        (-10.3 + s, -41),
                        (-11.2 + s, -43.4, -10.5 + s, -45.2),
                        (-9.5 + s, -43.4, -9.7 + s, -41),
                    ),
                    "#E2A898",
                )
            tete = trace(
                (-8.4, -39.4),
                (-8.6, -42.2, -11.4, -42.0),
                (-13.4, -41.6, -14.2, -39.6),
                (-16.2, -39.0, -17.4, -37.6),
                (-18.0, -36.0, -16.6, -35.2),
                (-14.8, -34.6, -13.0, -34.6),
                (-9.6, -34.2, -8.4, -36.4),
                (-8.0, -37.8, -8.4, -39.4),
            )
            remplir(tete, degrade(-16, -42, -9, -34, "#FFFFFF", creme, ombre))
            pelage(
                [(-13, -41.4), (-10.6, -41.8), (-8.8, -39)],
                1.2,
                1.3,
                -0.3,
                1,
                ("#FFFFFF", "#D9C2AC"),
                0.26,
                6,
                60,
            )
            remplir(
                trace(
                    (-17.4, -37.6),
                    (-16.4, -38.2, -15.8, -37.4),
                    (-16.4, -36.6, -17.5, -36.8),
                ),
                "#5E4444",
            )
            courbe(-17.2, -35.8, -15.6, -35.6, -14.4, -36.6, "#7E5A54", 0.24)
            ovale(-13.2, -38.8, 0.92, 0.86, "#241820")
            ovale(-13.5, -39.1, 0.28, 0.28, "#FFFFFF")
            for k in range(4):
                ligne(-13.9 + k * 0.4, -39.5, -14.3 + k * 0.4, -40.1, "#3E2A2A", 0.14)
            trait(
                trace((-15.4, -39.0), (-14.8, -37, -15.0, -35.0), ferme=False),
                "#E2303A",
                0.42,
            )
            trait(
                trace((-15.0, -37.4), (-12, -37.0, -8.6, -38.8), ferme=False),
                "#E2303A",
                0.42,
            )
            for s, c in ((-10.2, "#E2307A"), (-8.0, "#FFC83E")):
                for k in range(6):
                    courbe(
                        s,
                        -41.4,
                        s + 0.8,
                        -40.6,
                        s + 1.0 + 0.14 * k,
                        -38.6 + 0.16 * k,
                        c,
                        0.26,
                    )
                ovale(s, -41.6, 0.7, 0.7, c)

    # 1.7 -- Fileuse quechua ---------------------------------------------------

    def fileuse(x, y, e):
        with repere(x, y, e):
            halo(0.4, 0.4, 8, 1.2, "#1E3A2E", 180)
            for px in (-1.7, 1.7):
                ligne(px, -3.4, px, -0.4, "#A8684A", 1.2)
                ovale(px - 0.3, 0, 1.3, 0.55, "#4A2E2A")
            # Jupes superposées
            for k, (bas, l, c1, c2) in enumerate(
                ((-2.4, 6.4, "#2F6A4A", "#4F9A62"), (-3.4, 6.2, "#1A1624", "#3E3248"))
            ):
                remplir(
                    trace(
                        (-2.6, -14),
                        (-5.0, -9, -l, bas),
                        (0, bas + 1.5, l, bas),
                        (5.0, -9, 2.6, -14),
                    ),
                    degrade(-6, 0, 6, 0, c1, c2),
                )
            for i in range(17):
                t = i / 16
                px = -6.0 + 12 * t
                py = -4.3 + 4 * t * (1 - t) * 1.0
                remplir(
                    trace(
                        (px - 0.36, py), (px, py - 0.6), (px + 0.36, py), (px, py + 0.6)
                    ),
                    ("#FFC83E", "#E2307A", "#38B4D4")[i % 3],
                )
            # Buste, mante lliclla
            remplir(
                trace((-2.9, -21.4), (2.9, -21.4), (3.2, -13.4), (-3.2, -13.4)),
                "#C8243E",
            )
            mante = trace(
                (-1.6, -23.0),
                (-5.0, -21, -5.4, -13.6),
                (-3.4, -12.4, -2.0, -13.4),
                (-1.6, -18, 0, -19.6),
                (1.6, -18, 2.0, -13.4),
                (3.4, -12.4, 5.4, -13.6),
                (5.0, -21, 1.6, -23.0),
            )
            remplir(mante, "#E2304A")
            with decoupe(mante):
                for k, c in enumerate(
                    ("#FFC83E", "#FFFFFF", "#2F8AB4", "#FFC83E", "#2FA06A")
                ):
                    for s in (-1, 1):
                        courbe(
                            s * (0.6 + k),
                            -22.6,
                            s * (2.4 + k * 0.8),
                            -18,
                            s * (2.2 + k * 0.8),
                            -12,
                            c,
                            0.34,
                        )
            ovale(0, -20.2, 0.7, 0.7, "#FFE08A")
            for pts in (
                [(-4.4, -19.6), (-6.4, -16.0), (-3.4, -13.6)],
                [(4.4, -19.6), (6.8, -20.0), (7.4, -24.6)],
            ):
                axe = lisser(pts, 6)
                remplir(ruban(axe, (1.25, 1.15, 0.8)), "#B91E3E")
                ovale(*pts[2], 0.8, 0.8, "#B9744E")
            # Quenouille et fuseau
            ligne(7.4, -21.6, 7.8, -29.6, "#8E5E3E", 0.32)
            ovale(7.8, -29.4, 1.5, 2.1, radial(7.3, -30, 2.6, "#FFFFFF", "#E9DCC9"))
            courbe(7.6, -27.6, 1.4, -18, -3.6, -13.4, "#FFFFFF", 0.14)
            ligne(-3.6, -13.4, -3.8, -8.4, "#FFFFFF", 0.14)
            ligne(-3.8, -9, -3.9, -4.6, "#8E5E3E", 0.3)
            ovale(-3.85, -7.2, 0.8, 1.1, "#E2307A")
            ovale(-3.9, -5.4, 0.9, 0.3, "#5E3E2E")
            # Tresses, visage, montera
            for s in (-1, 1):
                for k in range(6):
                    ovale(s * (1.9 + 0.06 * k), -24.4 + k * 1.05, 0.55, 0.62, "#1A1218")
            ovale(0, -26.2, 2.2, 2.6, "#C98458")
            halo(0.7, -25.6, 1.4, 1.7, "#F2B486", 150)
            remplir(
                trace(
                    (-2.2, -26.4),
                    (-2.0, -29.2, 0, -29.2),
                    (2.0, -29.2, 2.2, -26.4),
                    (1.2, -28.0, 0, -28.2),
                    (-1.2, -28.0, -2.2, -26.4),
                ),
                "#1A1218",
            )
            for s in (-0.8, 0.8):
                ovale(s, -26.2, 0.25, 0.19, "#1A1016")
                courbe(s - 0.42, -26.9, s, -27.2, s + 0.42, -26.9, "#2E1A1A", 0.15)
                halo(s * 1.4, -25.2, 0.7, 0.5, "#E2604A", 150)
            courbe(-0.8, -24.7, 0, -24.1, 0.8, -24.7, "#8E3A34", 0.24)
            chapeau = trace(
                (-6.2, -29.6),
                (-3.0, -31.2, 0, -31.2),
                (3.0, -31.2, 6.2, -29.6),
                (3.4, -28.0, 0, -27.8),
                (-3.4, -28.0, -6.2, -29.6),
            )
            remplir(chapeau, "#C8243E")
            for i in range(13):
                px = -5.0 + i * 0.84
                ovale(
                    px,
                    -28.6 - 0.6 * (abs(px) / 6) ** 1.4 + 0.1,
                    0.36,
                    0.36,
                    ("#FFC83E", "#38B4D4", "#FFFFFF")[i % 3],
                )
            remplir(
                trace(
                    (-2.6, -30.4),
                    (-2.0, -33.2, 0, -33.2),
                    (2.0, -33.2, 2.6, -30.4),
                    (0, -29.6, -2.6, -30.4),
                ),
                "#8E1A34",
            )
            courbe(-2.4, -31.0, 0, -30.2, 2.4, -31.0, "#FFC83E", 0.42)

    # 1.8 -- Cantuta, fleur nationale ------------------------------------------

    def cantuta(x, y, l, angle):
        """Longue clochette rouge à gorge jaune."""
        with repere(x, y, l, angle):
            remplir(
                trace(
                    (-0.09, 0),
                    (-0.1, 0.4, -0.17, 0.74),
                    (0, 0.8, 0.17, 0.74),
                    (0.1, 0.4, 0.09, 0),
                ),
                degrade(-0.15, 0, 0.17, 0, "#A8122E", "#F2384A", "#C81E3A"),
            )
            remplir(
                trace(
                    (-0.09, 0.02),
                    (-0.09, 0.18),
                    (0.0, 0.26),
                    (0.09, 0.18),
                    (0.09, 0.02),
                ),
                "#FFC83E",
            )
            for k in (-2, -1, 0, 1, 2):
                remplir(
                    trace(
                        (k * 0.06, 0.7),
                        (k * 0.17 - 0.12, 0.86, k * 0.17, 1.0),
                        (k * 0.17 + 0.12, 0.86, k * 0.06 + 0.04, 0.72),
                    ),
                    ("#F2384A", "#FF6A6E")[k % 2],
                )
            for k in (-0.05, 0.05):
                ligne(k, 0.8, k * 1.4, 1.14, "#FFE9A0", 0.024)
            remplir(
                trace(
                    (-0.11, 0.03),
                    (0, -0.1),
                    (0.11, 0.03),
                    (0.05, 0.1),
                    (0, 0.04),
                    (-0.05, 0.1),
                ),
                "#6E9A44",
            )

    def bouquet():
        branche(
            [(103, 99), (96, 92.6), (90, 84), (82, 79.6)],
            (1.0, 0.8, 0.5, 0.2),
            "#4A3A34",
            "#7E6A4E",
            "#C9B486",
        )
        branche(
            [(96, 92.6), (99, 82), (97, 74)],
            (0.7, 0.45, 0.2),
            "#4A3A34",
            "#7E6A4E",
            "#C9B486",
        )
        alea = random.Random(4)
        for x, y, a in (
            (97, 91, -150),
            (95, 90, -20),
            (92, 86, -160),
            (90, 84, -60),
            (86, 81, -110),
            (83, 79.8, 170),
            (98.6, 84, -40),
            (98.6, 80, 200),
            (97, 74.6, -100),
            (100, 95, 190),
            (87, 81.6, 60),
        ):
            for d in (-24, 14):
                feuille(
                    x,
                    y,
                    a + d,
                    alea.uniform(3.4, 4.8),
                    0.9,
                    alea.choice(("#2E7A48", "#4F9E54", "#1F5E44")),
                    "#B4DC8A",
                )
        for x, y, l, a in (
            (82.4, 79.6, 7.6, 14),
            (85.4, 80.6, 7.8, -4),
            (88.4, 82.6, 7.6, -16),
            (97.0, 74.6, 7.4, 12),
            (99.0, 77.4, 7.4, -14),
            (93.4, 87.6, 7.8, 8),
            (97.0, 91.6, 7.6, -10),
        ):
            cantuta(x, y, l, a)

    # 1.9 -- Drapeau -----------------------------------------------------------

    def drapeau():
        l, h = 19.5, 13.0
        with cadre_drapeau(l, h):
            painter.fillRect(QRectF(0, 0, l, h), QColor("#FFFFFF"))
            for x in (0, 2 * l / 3):
                painter.fillRect(QRectF(x, 0, l / 3, h), QColor("#D91023"))

    # 1.10 -- Composition ------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        cordillere()
        pitons()
        eperon()
        cite()
        condor(79, 33, 0.72, -10)
        mur_inca()
        lama(27, 90.4, 1.02)
        fileuse(60, 90.6, 0.86)
        bouquet()
        assombrir_bords("#1A2A4A", 95)
        drapeau()
    finally:
        painter.restore()
