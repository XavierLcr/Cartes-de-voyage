################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.133 – Liechtenstein                                                      #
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


def draw_liechtenstein_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    Fin d'été au Liechtenstein : le château de Vaduz et son donjon veillent sur le
    vignoble princier, la flèche de la cathédrale Saint-Florin et la vallée du Rhin,
    devant les cimes du Rätikon. Un aigle royal plane au-dessus d'une vache parée
    d'un cœur de bois pour la descente des alpages, conduite par une dame coiffée de
    la « Radhaube » ; gentianes, edelweiss et frise de cœurs sculptés.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (47.0, 15.0)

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

    def oeil(x, y, r, iris, cerne="#14101A"):
        ovale(x, y, r * 1.25, r * 1.2, cerne)
        ovale(x, y, r, r, iris)
        ovale(x, y, r * 0.55, r * 0.58, "#0B0810")
        ovale(x - r * 0.35, y - r * 0.38, r * 0.27, r * 0.27, "#FFFFFF")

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

    def assombrir_bords(couleur, alpha, x=52, y=46):
        bords = QRadialGradient(QPointF(x, y), 78)
        bords.setColorAt(0.6, rgba(couleur, 0))
        bords.setColorAt(1.0, rgba(couleur, alpha))
        painter.fillRect(QRectF(0, 0, 100, 100), QBrush(bords))

    # 1.2 -- Ciel et massif du Rätikon -----------------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 56),
            degrade(0, 0, 0, 52, "#1E5AC0", "#4EA6E6", "#A8DEF2", "#FFF2D0", "#FFDCAE"),
        )
        halo(*SOLEIL, 48, 32, "#FFF9C6", 235)
        rayons(*SOLEIL, 36, 122, "#FFFFE9", 54)
        ovale(*SOLEIL, 5.6, 5.6, "#FFFFF2")
        alea = random.Random(1719)
        for x, y, l, h in ((33, 9, 9, 2.4), (92, 9, 11, 2.8), (5, 27, 9, 2.2)):
            nuage(x, y, l, h, "#FFFFFF", "#FFF4DC", "#8EC0E2", alea, 30)

    def ratikon():
        alea = random.Random(2599)
        montagne(
            (
                (-6, 42),
                (6, 33),
                (16, 37),
                (27, 26.6),
                (36, 33),
                (46, 29),
                (56, 34),
                (64, 27),
                (74, 32),
                (84, 24.6),
                (94, 31),
                (106, 26),
            ),
            60,
            "#B4C2E2",
            "#7E8EC2",
            alea,
            ("#FFFFFF", "#D2DCF2"),
            37,
            1.0,
        )
        halo(50, 48, 60, 5, "#FFF6E4", 150)
        montagne(
            (
                (40, 58),
                (50, 47),
                (56, 49),
                (62, 41.4),
                (67, 38.0),
                (70, 42),
                (74, 37.0),
                (78.4, 41.6),
                (83, 36.4),
                (89, 44),
                (96, 41),
                (106, 47),
            ),
            64,
            "#A0B4BE",
            "#5E7296",
            alea,
            ("#FFFFFF", "#CFD9EE"),
            40,
            1.1,
        )

    def bois(points, bas, tons, graine, n, r):
        """Versant boisé : contour lissé et houppiers en arcs."""
        alea = random.Random(graine)
        crete = lisser(points, 6)
        x1, x2 = points[0][0], points[-1][0]
        haut = min(p[1] for p in points)
        forme = trace((x1, bas), *crete, (x2, bas))
        remplir(forme, degrade(0, haut, 0, bas, *tons[:3]))
        with decoupe(forme):
            for _ in range(nombre(n)):
                x, y = alea.uniform(x1, x2), alea.uniform(haut, bas)
                t = r * alea.uniform(0.7, 1.3)
                courbe(
                    x - t,
                    y + 0.5 * t,
                    x,
                    y - t,
                    x + t,
                    y + 0.5 * t,
                    alea.choice(tons[3:]),
                    0.52 * r,
                )

    def sapin(x, y, h):
        remplir(rect(x - 0.05 * h, y - 0.1 * h, 0.1 * h, 0.12 * h), "#6E4A3E")
        for k in range(4):
            b, l = y - (0.08 + 0.21 * k) * h, (0.27 - 0.05 * k) * h
            remplir(
                trace(
                    (x - l, b),
                    (x - 0.3 * l, b - 0.14 * h, x, b - 0.36 * h),
                    (x + 0.3 * l, b - 0.14 * h, x + l, b),
                    (x, b - 0.05 * h, x - l, b),
                ),
                degrade(x - l, 0, x + l, 0, "#5EAE62", "#2E7E52", "#12503E"),
            )

    # 1.3 -- Château de Vaduz --------------------------------------------------

    def corps_logis(x1, x2, haut, bas, toit, rangs, n, volets=True):
        """Corps de bâtiment crépi, volets rouges et blancs."""
        blanc, creme, ombre = "#FFFDF4", "#F0E4D2", "#B8AAB4"
        remplir(
            rect(x1, haut, x2 - x1, bas - haut),
            degrade(x1, 0, x2, 0, blanc, creme, ombre),
        )
        d = 0.7
        remplir(
            trace(
                (x1 - d, haut + 0.2),
                (x1 + 0.1 * (x2 - x1), haut - toit),
                (x2 - 0.1 * (x2 - x1), haut - toit),
                (x2 + d, haut + 0.2),
            ),
            degrade(x1, 0, x2, 0, "#C88462", "#9E5A4A", "#6E3E42"),
        )
        for k in range(int((x2 - x1) / 0.9)):
            px = x1 + 0.6 + 0.9 * k
            ligne(
                px * 0.8 + 0.1 * (x1 + x2),
                haut - toit + 0.1,
                px,
                haut,
                rgba("#4E2A32", 90),
                0.14,
            )
        for r in range(rangs):
            for k in range(n):
                px = x1 + (x2 - x1) * (k + 0.5) / n
                py = haut + 1.1 + 2.9 * r
                remplir(rect(px - 0.38, py, 0.76, 1.3), "#4E5E82")
                if volets:
                    for s in (-1, 1):
                        remplir(
                            rect(px + 0.68 * s - 0.28, py - 0.05, 0.56, 1.4), "#D2303E"
                        )
                        remplir(
                            trace(
                                (px + 0.68 * s - 0.28, py + 0.4),
                                (px + 0.68 * s + 0.28, py + 0.1),
                                (px + 0.68 * s + 0.28, py + 0.7),
                                (px + 0.68 * s - 0.28, py + 1.0),
                            ),
                            "#FFFFFF",
                        )

    def appareil(x1, y1, x2, y2, n, graine):
        alea = random.Random(graine)
        for _ in range(nombre(n)):
            remplir(
                rect(
                    alea.uniform(x1, x2 - 0.8),
                    alea.uniform(y1, y2 - 0.4),
                    alea.uniform(0.5, 1.1),
                    0.38,
                ),
                rgba(alea.choice(("#FFFFFF", "#8E7E86", "#C8B09E")), 140),
            )

    def vaduz(x, y, e):
        clair, moyen, sombre = "#FFF6E4", "#DECBB2", "#9A8890"
        with repere(x, y, e):
            # Rocher et mur d'enceinte
            remplir(
                trace((-23, 7), (-21, -0.6), (-10, -2.0), (8, -1.4), (22, -2), (25, 8)),
                degrade(0, -2, 0, 8, "#D9C2A2", "#8E8470", "#4E7E54"),
            )
            corps_logis(-19.4, -12.6, -9.6, 0.6, 3.4, 2, 3)
            remplir(
                trace((-20.0, -9.4), (-16.0, -14.4), (-12.0, -9.4)),
                degrade(-20, 0, -12, 0, "#FFFDF4", "#D2C4C4"),
            )
            for k in range(5):  # pignon à redents
                for s in (-1, 1):
                    remplir(
                        rect(
                            -16.0 + s * (3.6 - 0.8 * k) - 0.45,
                            -10.4 - 0.98 * k,
                            0.9,
                            1.4,
                        ),
                        degrade(-20, 0, -12, 0, "#FFFDF4", "#D2C4C4"),
                    )
            remplir(rect(-16.5, -12.4, 1.0, 1.6), "#4E5E82")
            corps_logis(-12.8, 4.6, -11.0, 1.0, 3.6, 3, 6)
            # Donjon
            remplir(
                rect(-5.4, -24.6, 10.0, 16.0),
                degrade(-5.4, 0, 4.6, 0, clair, moyen, sombre),
            )
            appareil(-5.2, -24.4, 4.4, -13, 42, 5)
            for px in (-3.0, 1.8):
                remplir(rect(px - 0.5, -22.4, 1.0, 1.7), "#4E4460")
                remplir(rect(px - 0.34, -17.6, 0.68, 1.3), "#4E4460")
            remplir(
                trace((-6.6, -24.4), (-2.0, -31.4), (1.2, -31.4), (5.8, -24.4)),
                degrade(-6, 0, 6, 0, "#D28E68", "#9E5A4A", "#6E3A40"),
            )
            for k in range(9):
                ligne(
                    -1.8 + 0.34 * k,
                    -31.2,
                    -5.8 + 1.34 * k,
                    -24.6,
                    rgba("#4E2A32", 100),
                    0.16,
                )
            # Corps central et tourelle
            corps_logis(3.6, 12.0, -13.4, 1.0, 4.0, 3, 3)
            remplir(
                rect(6.4, -9.0, 3.4, 9.6), degrade(6.4, 0, 9.8, 0, "#FFFDF4", "#C8BAC0")
            )
            remplir(
                trace((5.8, -8.8), (8.1, -12.4), (10.4, -8.8)),
                degrade(5.8, 0, 10.4, 0, "#C88462", "#6E3E42"),
            )
            remplir(rect(7.7, -7.0, 0.8, 1.4), "#4E5E82")
            # Grande rotonde
            remplir(
                trace(
                    (11.4, 2.0),
                    (11.4, -10.6),
                    (17, -9.6, 22.6, -10.6),
                    (22.6, 2.0),
                    (17, 3.2, 11.4, 2.0),
                ),
                degrade(11.4, 0, 22.6, 0, clair, moyen, sombre),
            )
            with decoupe(trace((11.4, 2.0), (11.4, -10.6), (22.6, -10.6), (22.6, 2.0))):
                appareil(11.6, -7.0, 22.4, 1.6, 60, 6)
            courbe(11.4, -8.0, 17, -7.0, 22.6, -8.0, "#C86A52", 0.7)
            for k in range(5):
                px = 12.6 + 2.2 * k
                remplir(
                    rect(
                        px - 0.42,
                        -9.9 + 0.3 * math.sin(math.pi * (k + 0.5) / 5),
                        0.84,
                        1.4,
                    ),
                    "#4E4460",
                )
            remplir(
                trace(
                    (10.6, -10.3),
                    (13.8, -14.6),
                    (20.2, -14.6),
                    (23.4, -10.3),
                    (17, -9.0, 10.6, -10.3),
                ),
                degrade(11, 0, 23, 0, "#C88462", "#8E5046", "#5E343C"),
            )
            # Muraille basse
            remplir(
                trace((-22, 5.0), (-21.6, -1.8), (-8, -1.0), (-7.6, 5.6)),
                degrade(-22, 0, -8, 0, clair, moyen, sombre),
            )
            appareil(-21.4, -1.2, -8.4, 4.6, 40, 7)
            # Bannière princière
            ligne(-0.4, -31.4, -0.4, -40.0, "#F6F0E4", 0.32)
            for k, c in enumerate(("#FFC72C", "#D2303E")):
                yy = -39.8 + 2.0 * k
                remplir(
                    trace(
                        (-0.3, yy),
                        (2.0, yy - 0.8, 3.8, yy),
                        (5.6, yy + 0.8, 7.4, yy),
                        (7.4, yy + 2.0),
                        (5.6, yy + 2.8, 3.8, yy + 2.0),
                        (2.0, yy + 1.2, -0.3, yy + 2.0),
                    ),
                    c,
                )

    # 1.4 -- Vallée : Rhin, vigne et cathédrale --------------------------------

    def vallee():
        alea = random.Random(410)
        remplir(
            rect(30, 56, 72, 26), degrade(0, 56, 0, 80, "#CFE89A", "#8ECB62", "#4E9E52")
        )
        halo(74, 57, 34, 3, "#FFF9E2", 170)
        for x1, x2, y1, y2, c in (
            (64, 78, 58.4, 60.0, "#F2E08E"),
            (84, 99, 58.0, 59.8, "#B4DC72"),
            (56, 70, 61.4, 63.4, "#A2D46A"),
            (88, 102, 61.6, 64.4, "#F6E69A"),
        ):
            remplir(trace((x1, y2), (x1 + 2.6, y1), (x2, y1), (x2 - 1.4, y2)), c)
        rhin = trace(
            (101, 57.4),
            (90, 58.6, 82, 60.6),
            (74, 62.8, 80, 65.4),
            (88, 68.4, 102, 69.0),
            (102, 73.6),
            (82, 73.0, 72, 68.0),
            (64, 63.0, 78, 59.4),
            (88, 57.2, 101, 56.8),
        )
        remplir(rhin, degrade(0, 57, 0, 73, "#FFF6DA", "#8ED8EA", "#3EA2D2"))
        with decoupe(rhin):
            vagues(58, 73, ("#FFFFFF", "#C4F0F6", "#2E8ABE"), alea, 60, 62, 102)
        for k in range(18):
            x = alea.uniform(58, 100)
            ovale(
                x,
                alea.uniform(57.4, 58.6),
                0.9,
                0.6,
                alea.choice(("#4E9E56", "#2E7E4E", "#8EC85E")),
            )

    def cathedrale(x, y, e):
        """Cathédrale Saint-Florin, néogothique, et maisons de Vaduz."""
        clair, moyen, sombre = "#FFFAEE", "#E6DCD6", "#A89EB4"
        ardoise = ("#8E9CC4", "#5E6A9A", "#3E4672")
        with repere(x, y, e):
            for px, l, h, c in (
                (-9.4, 4.4, 4.6, "#FFE9C8"),
                (13.6, 4.6, 5.0, "#F9D9C0"),
                (18.4, 4.2, 4.2, "#FFF6E2"),
            ):
                remplir(
                    rect(px, -h, l, h),
                    degrade(px, 0, px + l, 0, c, mix(c, "#8E7EAE", 0.26)),
                )
                remplir(
                    trace(
                        (px - 0.4, -h + 0.1),
                        (px + l / 2, -h - 2.4),
                        (px + l + 0.4, -h + 0.1),
                    ),
                    "#C86A52",
                )
                for k in range(2):
                    remplir(rect(px + 0.8 + 1.7 * k, -h + 1.4, 0.8, 1.2), "#5E7EA8")
            remplir(rect(0, -8.6, 13, 8.8), degrade(0, 0, 13, 0, clair, moyen, sombre))
            remplir(
                trace((0, -8.4), (0.8, -13.4), (11.6, -13.4), (13.6, -8.4)),
                degrade(0, 0, 13, 0, *ardoise),
            )
            for k in range(5):
                px = 3.6 + 2.1 * k
                remplir(
                    trace(
                        (px - 0.5, -1.4),
                        (px - 0.5, -5.4),
                        (px, -6.6, px + 0.5, -5.4),
                        (px + 0.5, -1.4),
                    ),
                    "#4E6EA2",
                )
                remplir(rect(px + 0.86, -8.0, 0.4, 8.2), clair)
            remplir(
                rect(-3.4, -20.0, 5.6, 20.2),
                degrade(-3.4, 0, 2.2, 0, clair, moyen, sombre),
            )
            remplir(
                trace((-1.7, 0.1), (-1.7, -3.4), (-0.6, -5.2, 0.5, -3.4), (0.5, 0.1)),
                "#6E4252",
            )
            ovale(-0.6, -8.0, 1.05, 1.05, "#4E6EA2")
            for px in (-2.0, 0.8):
                remplir(
                    trace(
                        (px - 0.5, -13.4),
                        (px - 0.5, -17.0),
                        (px, -18.4, px + 0.5, -17.0),
                        (px + 0.5, -13.4),
                    ),
                    "#5E5278",
                )
            for px in (-3.4, 2.2):
                remplir(trace((px - 0.6, -19.6), (px, -24.6), (px + 0.6, -19.6)), moyen)
            remplir(
                trace((-3.0, -19.8), (-0.6, -40.0), (1.8, -19.8)),
                degrade(-3, 0, 1.8, 0, clair, moyen, sombre),
            )
            for yy in (-24, -28, -32):
                ligne(
                    -2.6 + 0.12 * (-20 - yy),
                    yy,
                    1.4 - 0.12 * (-20 - yy),
                    yy,
                    rgba(sombre, 200),
                    0.24,
                )
            ligne(-0.6, -39.6, -0.6, -43.0, "#D2A03E", 0.3)
            ligne(-1.5, -41.6, 0.3, -41.6, "#D2A03E", 0.3)

    def vigne():
        """Rangs du Herawingert, le vignoble princier."""
        alea = random.Random(5)
        coteau = trace(
            (-2, 84), (-2, 68), (14, 65, 30, 67.4), (44, 69, 52, 75), (56, 79, 58, 84)
        )
        remplir(coteau, degrade(0, 65, 0, 84, "#D9E27A", "#9EC858", "#5E9E4E"))
        with decoupe(coteau):
            for k in range(12):
                x0 = -8 + 5.8 * k
                axe = lisser([(x0 + 12, 64.6), (x0 + 5, 72), (x0 - 4, 84)], 10)
                remplir(ruban(axe, (0.8, 1.6, 2.4)), rgba("#3E7E46", 150))
                for i, (px, py) in enumerate(axe[1:]):
                    t = 0.4 + (py - 64) / 24
                    ovale(
                        px,
                        py - 0.4 * t,
                        1.5 * t,
                        0.95 * t,
                        ("#5EAE4E", "#3E8E4A")[i % 2],
                    )
                    ovale(px - 0.5 * t, py - 0.8 * t, 0.7 * t, 0.42 * t, "#B4E06A")
                    if (i + k) % 3 == 0:
                        for d in ((0, 0), (0.4, 0.05), (0.2, 0.42)):
                            ovale(
                                px + d[0] * t,
                                py + d[1] * t,
                                0.3 * t,
                                0.3 * t,
                                "#6E3E9E",
                            )
        for _ in range(9):
            x = alea.uniform(1, 40)
            halo(x, 67, 3, 0.8, "#FFFBD2", 90)

    # 1.5 -- Aigle royal -------------------------------------------------------

    def aigle(x, y, e):
        brun, fonce, or_, clair = "#7E4E36", "#3E2630", "#E9A84E", "#C88E5A"
        with repere(x, y, e, -6):
            for k in range(9):  # queue
                plume(
                    5.4,
                    2.4,
                    6 + 7 * k,
                    11.4 - 0.12 * (k - 4) ** 2,
                    2.0,
                    (fonce, brun)[k % 2],
                    "#F2DCC0",
                )
            for s, tons in (
                (-1, (fonce, "#4E3034")),
                (1, (brun, fonce)),
            ):  # ailes déployées vers le haut
                ox, oy = (-3.0, -2.0) if s < 0 else (2.4, -2.4)
                bras = lisser(
                    (
                        [(ox, oy), (ox - 7.4, oy - 6.4), (ox - 14.6, oy - 11.4)]
                        if s < 0
                        else [(ox, oy), (ox + 6.4, oy - 8.4), (ox + 13.4, oy - 14.6)]
                    ),
                    12,
                )
                for i, (px, py) in enumerate(bras):
                    t = i / (len(bras) - 1)
                    a = 96 + 92 * t if s < 0 else 70 - 96 * t
                    l = 8.0 + 8.6 * t - 2.4 * t * t
                    plume(
                        px, py, a, l, 2.0, tons[i % 2], "#F2DCC0" if t > 0.3 else clair
                    )
                for i, (px, py) in enumerate(bras):
                    t = i / (len(bras) - 1)
                    a = 100 + 74 * t if s < 0 else 66 - 78 * t
                    plume(px, py, a, 6.6 + 1.0 * t, 1.7, (brun, clair)[i % 2], or_)
                remplir(
                    ruban(bras, (4.6, 3.2, 1.4)),
                    degrade(0, oy - 12, 0, oy, clair, brun),
                )
                for i in range(2, len(bras) - 1):
                    px, py = bras[i]
                    courbe(
                        px - 0.7,
                        py - 0.2,
                        px,
                        py + 0.7,
                        px + 0.7,
                        py - 0.2,
                        rgba(or_, 210),
                        0.32,
                    )
            corps = trace(
                (-5.4, -4.2),
                (-5.0, 0.4, -2.0, 3.4),
                (2.0, 6.2, 7.4, 5.0),
                (6.6, 1.0, 3.4, -2.6),
                (0.6, -5.4, -3.0, -6.0),
            )
            remplir(corps, degrade(-4, -5, 5, 5, clair, brun, fonce))
            with decoupe(corps):
                for k in range(20):
                    px, py = (
                        -4.0 + 1.5 * (k % 7) + 0.7 * (k // 7),
                        -4.0 + 1.1 * (k % 7) + 2.4 * (k // 7) - 1,
                    )
                    courbe(
                        px - 0.6,
                        py,
                        px,
                        py + 0.8,
                        px + 0.6,
                        py,
                        rgba((or_, fonce)[k % 2], 190),
                        0.32,
                    )
            for px, py in ((-0.6, 3.6), (2.4, 4.8)):  # serres
                remplir(
                    trace(
                        (px - 1.3, py - 1.0),
                        (px + 1.4, py - 0.6),
                        (px + 0.4, py + 2.6),
                        (px - 0.8, py + 2.4),
                    ),
                    brun,
                )
                for d in (-1.0, 0, 1.0):
                    courbe(
                        px - 0.2,
                        py + 2.2,
                        px + 0.7 * d - 0.4,
                        py + 3.0,
                        px + d - 0.6,
                        py + 4.4,
                        "#FFC23E",
                        0.62,
                    )
                    ovale(px + d - 0.65, py + 4.6, 0.25, 0.4, "#2A1A20")
            tete = trace(
                (-2.6, -5.6),
                (-3.4, -9.0, -6.6, -9.0),
                (-9.6, -8.6, -9.6, -5.8),
                (-9.0, -3.4, -5.8, -2.6),
                (-3.2, -2.6, -2.6, -5.6),
            )
            remplir(tete, degrade(-9.6, 0, -2.6, 0, "#FFD27E", or_, clair, brun))
            for k in range(9):
                courbe(
                    -3.0 - 0.4 * k,
                    -8.2 + 0.14 * k,
                    -2.4 - 0.34 * k,
                    -6.6,
                    -2.6 - 0.3 * k,
                    -4.6,
                    rgba(("#FFE9B4", brun)[k % 2], 200),
                    0.34,
                )
            remplir(
                trace(
                    (-9.0, -7.4), (-12.6, -7.6, -12.8, -4.0), (-11.0, -5.2, -9.0, -4.8)
                ),
                degrade(-12.8, 0, -9, 0, "#2E2630", "#6E6474"),
            )
            remplir(
                trace(
                    (-8.8, -7.4), (-10.6, -7.4, -10.4, -6.2), (-9.6, -5.4, -8.6, -5.2)
                ),
                "#FFC83E",
            )
            oeil(-7.6, -6.8, 0.82, "#F2B02E", "#5E3A32")
            courbe(-9.0, -7.9, -7.6, -8.2, -6.4, -7.4, fonce, 0.42)

    # 1.6 -- Descente des alpages ----------------------------------------------

    def alpage():
        alea = random.Random(1342)
        pre = trace(
            (-2, 97),
            (-2, 82),
            (18, 78.4, 38, 80.4),
            (62, 82.0, 80, 77.0),
            (92, 74.6, 102, 75.4),
            (102, 97),
        )
        remplir(pre, degrade(0, 76, 0, 95, "#B8E06E", "#62B050", "#2A7848"))
        with decoupe(pre):
            herbes(
                300,
                (-1, 81, 101, 95),
                2.3,
                ("#E2F28E", "#3E9248", "#94D05E", "#1E6A46"),
                alea,
                0.5,
            )

    def vache(x, y, e):
        """Brune des Alpes parée d'un cœur de bois doré et d'une grande cloche."""
        robe, clair, fonce = "#A8846E", "#E2CDB8", "#5E4648"
        alea = random.Random(98)
        with repere(x, y, e):
            halo(1, 0.4, 19, 1.6, "#1E5A38", 200)
            for membre in (
                (
                    (-9.4, -11),
                    (-9.6, -6, -8.4, -4.6),
                    (-8.8, -2, -8.6, 0),
                    (-6.4, 0),
                    (-6.2, -3, -5.4, -5.4),
                    (-4.4, -8, -4.4, -11),
                ),
                (
                    (9.0, -11),
                    (9.8, -7, 8.8, -4.6),
                    (9.6, -2, 9.4, 0),
                    (11.6, 0),
                    (11.8, -3, 12.0, -5),
                    (13.6, -8, 13.4, -12),
                ),
            ):
                remplir(trace(*membre), degrade(0, -11, 0, 0, "#7E605A", fonce))
            ruban_queue = lisser([(16.4, -19.0), (18.8, -14.0), (17.8, -8.0)], 9)
            remplir(ruban(ruban_queue, (1.2, 0.8, 0.7)), robe)
            for k in range(8):
                courbe(
                    17.8,
                    -8.6,
                    17.2 + 0.22 * k,
                    -6.4,
                    16.6 + 0.36 * k,
                    -4.0 + 0.2 * (k % 3),
                    (fonce, "#3E2E34")[k % 2],
                    0.42,
                )
            corps = trace(
                (-14.6, -15.4),
                (-14.0, -20.2, -9.6, -21.0),
                (-2.6, -20.6, 4.0, -20.4),
                (11.0, -21.6, 15.6, -20.0),
                (18.0, -18.6, 17.0, -13.0),
                (15.8, -9.4, 11.6, -8.6),
                (3.0, -6.4, -5.0, -7.6),
                (-13.0, -8.4, -14.6, -15.4),
            )
            remplir(corps, degrade(0, -21, 0, -7, "#D2B49A", robe, "#7E605A"))
            with decoupe(corps):
                halo(0, -20.4, 14, 2.0, "#F2E2CC", 170)
                halo(1, -7.4, 12, 2.4, clair, 190)
                pelage(
                    [
                        (-10, -17),
                        (-4, -16),
                        (2, -16),
                        (8, -17),
                        (13, -15),
                        (-7, -12),
                        (0, -12),
                        (7, -12),
                    ],
                    2.3,
                    1.3,
                    0.5,
                    0.8,
                    (rgba(clair, 150), rgba(fonce, 100), "#B8947E"),
                    0.2,
                    5,
                    100,
                )
            remplir(
                trace((6.6, -8.8), (7.0, -5.6, 9.4, -5.6), (11.8, -5.8, 11.4, -9.0)),
                "#F6C8B8",
            )
            for px in (8.0, 10.0):
                ligne(px, -5.8, px, -4.8, "#E2A498", 0.6)
            for membre in (
                (
                    (-13.2, -13.6),
                    (-13.8, -8.6, -12.2, -6.0),
                    (-12.8, -3, -12.6, 0),
                    (-10.0, 0),
                    (-9.9, -3.4, -9.2, -6.2),
                    (-7.6, -9.6, -7.8, -13.4),
                    (-10.4, -16.6, -13.2, -13.6),
                ),
                (
                    (10.6, -15.4),
                    (10.6, -10.2, 12.4, -7.4),
                    (13.0, -4, 12.8, 0),
                    (15.4, 0),
                    (15.8, -3.4, 15.6, -6.0),
                    (18.0, -9.6, 17.2, -15.6),
                    (13.8, -19.4, 10.6, -15.4),
                ),
            ):
                remplir(
                    trace(*membre),
                    degrade(0, -17, 0, 0, rgba("#B8947E", 0), robe, "#8E6E62", fonce),
                )
            for px in (-11.3, 14.1, -7.5, 10.5):
                remplir(
                    trace(
                        (px - 1.35, -1.1),
                        (px + 1.35, -1.1),
                        (px + 1.6, 0.4),
                        (px - 1.6, 0.4),
                    ),
                    "#2A2026",
                )
            # Cou, tête de trois quarts
            encolure = trace(
                (-6.0, -20.9),
                (-12.6, -22.6, -15.6, -23.6),
                (-19.4, -21.0, -18.4, -15.6),
                (-16.4, -10.4, -12.6, -9.8),
                (-7.6, -10.0, -4.4, -13.0),
            )
            remplir(
                encolure, degrade(-18, 0, -5, 0, "#8E6E62", "#A07C6A", rgba(robe, 0))
            )
            with repere(-17.4, -21.4, 1, 6):
                for s in (-1, 1):
                    remplir(
                        trace(
                            (2.6 * s, -4.0),
                            (5.4 * s, -6.6, 8.2 * s, -4.4),
                            (7.6 * s, -1.6, 3.0 * s, -1.8),
                        ),
                        degrade(0, -6, 0, -1, robe, fonce),
                    )
                    remplir(
                        trace(
                            (3.6 * s, -3.8),
                            (5.4 * s, -5.2, 7.0 * s, -4.0),
                            (6.4 * s, -2.4, 3.8 * s, -2.6),
                        ),
                        "#F2D9C8",
                    )
                    remplir(
                        trace(
                            (1.8 * s, -5.0),
                            (4.4 * s, -5.6, 5.0 * s, -8.6),
                            (5.6 * s, -11.0, 4.6 * s, -11.6),
                            (3.6 * s, -9.0, 1.4 * s, -7.0),
                        ),
                        degrade(0, -11.6, 0, -5, "#3A2E36", "#F6E9D2", "#D9C0A2"),
                    )
                tete = trace(
                    (0, -6.4),
                    (3.0, -6.4, 3.8, -4.2),
                    (4.4, -1.4, 3.2, 2.4),
                    (3.2, 5.2, 2.2, 6.2),
                    (0, 7.4, -2.2, 6.2),
                    (-3.2, 5.2, -3.2, 2.4),
                    (-4.4, -1.4, -3.8, -4.2),
                    (-3.0, -6.4, 0, -6.4),
                )
                remplir(tete, degrade(-4, 0, 4, 0, "#C4A48C", robe, "#7E605A"))
                ovale(0, 4.7, 3.0, 2.5, "#F6E9DA")
                remplir(
                    trace(
                        (-2.3, 4.0),
                        (-2.2, 2.5, 0, 2.5),
                        (2.2, 2.5, 2.3, 4.0),
                        (2.0, 5.3, 0, 5.4),
                        (-2.0, 5.3, -2.3, 4.0),
                    ),
                    degrade(0, 2.5, 0, 5.4, "#5E505E", "#241C26"),
                )
                for s in (-1, 1):
                    ovale(1.3 * s, 3.9, 0.5, 0.42, "#0E080E")
                    ovale(2.4 * s, -2.0, 0.98, 0.92, "#F2DEC8")
                    ovale(2.4 * s, -2.0, 0.8, 0.78, "#1A1018")
                    ovale(2.4 * s - 0.26, -2.3, 0.25, 0.25, "#FFFFFF")
                courbe(-1.5, 6.0, 0, 6.7, 1.5, 6.0, "#7E4E4A", 0.22)
                # Parure : cœur de bois doré, sapin et fleurs
                for k in range(13):
                    a = -168 + 13 * k
                    plume(
                        0, -6.0, a, 5.8, 1.5, ("#2E7E4E", "#4EA25A")[k % 2], "#A8DC7E"
                    )
                for k in range(9):
                    t = -1 + 0.25 * k
                    corolle(
                        4.9 * t,
                        -6.4 - 4.2 * (1 - t * t),
                        1.2,
                        7,
                        20 * k,
                        ("#F2505A", "#FFFFFF", "#FFC83E")[k % 3],
                        "#FFF2D0",
                        0.4,
                    )
                    ovale(4.9 * t, -6.4 - 4.2 * (1 - t * t), 0.36, 0.36, "#E2902E")
                coeur = trace(
                    (0, -2.6),
                    (-4.4, -5.6, -3.6, -8.4),
                    (-2.6, -10.6, 0, -8.6),
                    (2.6, -10.6, 3.6, -8.4),
                    (4.4, -5.6, 0, -2.6),
                )
                remplir(coeur, degrade(-3, -9, 3, -3, "#FFF0A8", "#F2BE3E", "#B87A2E"))
                trait(coeur, "#8E5A2A", 0.26)
                ligne(0, -8.0, 0, -4.4, "#D2303E", 0.36)
                ligne(-1.2, -6.8, 1.2, -6.8, "#D2303E", 0.36)
            # Cloche
            with decoupe(encolure):
                courbe(-20.6, -15.6, -16.0, -8.6, -5.6, -14.6, "#D2303E", 1.7)
                courbe(-20.6, -15.6, -16.0, -8.6, -5.6, -14.6, "#FFE2A0", 0.3)
            ovale(-15.8, -11.6, 0.9, 0.7, "#FFE2A0")
            remplir(
                trace(
                    (-17.4, -11.0),
                    (-14.6, -10.6),
                    (-13.6, -6.6, -13.0, -5.4),
                    (-15.6, -4.2, -18.6, -5.6),
                    (-17.6, -7.4, -17.4, -11.0),
                ),
                degrade(-18.6, 0, -13, 0, "#FFF0B4", "#E2AE3E", "#8E5E2A"),
            )
            ovale(-15.8, -4.7, 0.75, 0.7, "#8E5E2A")

    def dame(x, y, e):
        """Costume traditionnel : Radhaube noire et or, corsage et tablier."""
        peau = "#F9CDA8"
        with repere(x, y, e):
            halo(0, 0.4, 6.6, 0.9, "#1E5A38", 200)
            for px in (-1.4, 1.4):
                remplir(rect(px - 0.45, -2.4, 0.9, 2.2), "#FFFFFF")
                remplir(
                    trace(
                        (px - 0.7, -0.6),
                        (px + 0.7, -0.6),
                        (px + 1.3, 0.4),
                        (px - 0.9, 0.4),
                    ),
                    "#241A24",
                )
            jupe = trace(
                (-2.3, -13.4),
                (2.3, -13.4),
                (5.2, -8, 5.8, -2.0),
                (0, -0.6, -5.8, -2.0),
                (-5.2, -8, -2.3, -13.4),
            )
            remplir(jupe, degrade(-5.8, 0, 5.8, 0, "#4E6EC8", "#2E4496", "#1E2A66"))
            with decoupe(jupe):
                for k in range(11):
                    courbe(
                        -2.0 + 0.4 * k,
                        -13,
                        -4.2 + 0.84 * k,
                        -8,
                        -5.6 + 1.12 * k,
                        -1,
                        rgba("#121A4E", 110),
                        0.26,
                    )
                courbe(-6, -3.4, 0, -2.0, 6, -3.4, "#FFD25E", 0.36)
            tablier = trace(
                (-1.8, -13.4),
                (1.8, -13.4),
                (3.6, -8, 3.6, -3.0),
                (0, -2.2, -3.6, -3.0),
                (-3.6, -8, -1.8, -13.4),
            )
            remplir(tablier, degrade(-3.6, 0, 3.6, 0, "#FF8E9E", "#D2445E", "#A82A4E"))
            for k in range(5):
                courbe(
                    -1.2 + 0.6 * k,
                    -13,
                    -2.3 + 1.15 * k,
                    -8,
                    -2.7 + 1.35 * k,
                    -2.8,
                    rgba("#FFE2D9", 120),
                    0.2,
                )
            corsage = trace(
                (-2.4, -13.2),
                (-3.0, -18.0, -2.3, -19.4),
                (0, -20.0, 2.3, -19.4),
                (3.0, -18.0, 2.4, -13.2),
            )
            remplir(corsage, degrade(-2.6, 0, 2.6, 0, "#3E3A5E", "#1E1A36"))
            remplir(
                trace((-1.2, -19.8), (1.2, -19.8), (0.8, -14.0), (-0.8, -14.0)),
                "#D2303E",
            )
            for k in range(4):
                ligne(-0.9, -18.8 + 1.2 * k, 0.9, -18.2 + 1.2 * k, "#FFD25E", 0.2)
                ligne(0.9, -18.8 + 1.2 * k, -0.9, -18.2 + 1.2 * k, "#FFD25E", 0.2)
            for pts in (
                [(-2.2, -18.8), (-5.0, -15.6), (-4.6, -11.6)],
                [(2.2, -18.8), (5.0, -17.0), (7.6, -18.2)],
            ):
                remplir(
                    ruban(lisser(pts, 8), (2.4, 2.2, 1.2)),
                    degrade(0, -19, 0, -11, "#FFFFFF", "#D2DCF0"),
                )
                ovale(*pts[2], 0.72, 0.7, peau)
            with repere(-4.8, -10.4, 1):  # bouquet
                for k in range(7):
                    a = math.radians(-150 + 20 * k)
                    ligne(0, 0.8, 2.2 * math.cos(a), 2.0 * math.sin(a), "#3E8E4E", 0.26)
                    corolle(
                        2.4 * math.cos(a),
                        2.2 * math.sin(a),
                        0.85,
                        6,
                        0,
                        ("#FFFFFF", "#4E6EE2", "#FFC83E")[k % 3],
                        "#FFF6D9",
                        0.4,
                    )
            remplir(rect(-0.7, -20.8, 1.4, 1.5), "#E9AE88")
            remplir(
                trace(
                    (-1.6, -20.0),
                    (0, -19.2, 1.6, -20.0),
                    (1.9, -19.0, 0, -18.3),
                    (-1.9, -19.0, -1.6, -20.0),
                ),
                "#FFFFFF",
            )
            # Radhaube : roue de dentelle derrière la tête
            for k in range(26):
                a = math.radians(-205 + 9.2 * k)
                ligne(
                    0,
                    -23.4,
                    5.5 * math.cos(a),
                    -23.4 + 5.3 * math.sin(a),
                    ("#1E1826", "#C8963E")[k % 2],
                    0.86,
                )
            for r, c, w in (
                (5.4, "#1E1826", 0.75),
                (4.4, "#FFD25E", 0.3),
                (3.5, "#FFD25E", 0.24),
            ):
                a1, a2 = math.radians(-205), math.radians(25)
                pts = [
                    (
                        r * math.cos(a1 + (a2 - a1) * k / 24),
                        -23.4 + r * 0.965 * math.sin(a1 + (a2 - a1) * k / 24),
                    )
                    for k in range(25)
                ]
                trait(trace(*pts, ferme=False), c, w)
            ovale(0, -23.0, 2.35, 2.5, "#8E5A34")
            ovale(0, -22.7, 1.95, 2.25, peau)
            remplir(
                trace(
                    (-2.0, -23.2),
                    (-1.8, -25.4, 0, -25.4),
                    (1.8, -25.4, 2.0, -23.2),
                    (0.8, -24.6, 0, -24.4),
                    (-0.8, -24.6, -2.0, -23.2),
                ),
                "#8E5A34",
            )
            for s in (-1, 1):
                ovale(0.75 * s, -22.7, 0.25, 0.32, "#2A1E30")
                ovale(1.2 * s, -21.8, 0.42, 0.26, rgba("#F2747E", 140))
            courbe(-0.65, -21.4, 0, -20.8, 0.65, -21.4, "#C83A4E", 0.26)

    def gentiane(x, y, h, a):
        hx, hy = x + h * math.sin(math.radians(a)), y - h * math.cos(math.radians(a))
        courbe(x, y, x, y - h * 0.6, hx, hy, "#4E9A4E", 0.46)
        for s in (-1, 1):
            feuille(x, y - 0.4, -90 + 50 * s, 3.2, 0.9, "#2E8A4A", "#5EB85E")
        with repere(hx, hy, 1, a):
            remplir(
                trace(
                    (-0.65, 1.6),
                    (-1.5, -1.0, -1.7, -2.0),
                    (0, -1.2, 1.7, -2.0),
                    (1.5, -1.0, 0.65, 1.6),
                ),
                degrade(0, -2, 0, 1.6, "#4E6EF2", "#1E2E9E"),
            )
            for k in range(5):
                with repere(0, -1.8, 1, -72 + 36 * k):
                    remplir(
                        trace((0, 0.4), (-0.95, -0.6, 0, -2.0), (0.95, -0.6, 0, 0.4)),
                        degrade(0, -2, 0, 0.4, "#6E8EFF", "#2E46C8"),
                    )
            ovale(0, -1.8, 0.95, 0.5, "#141E66")
            ovale(0, -1.8, 0.32, 0.22, "#FFFFFF")

    def edelweiss(x, y, r):
        courbe(x, y, x - 0.2, y + r, x + 0.3, y + 2.2 * r, "#8EAE7E", 0.4)
        for k in range(9):
            a = 40 * k + 7 * (k % 2)
            plume(
                x,
                y,
                a,
                r * (1.0 if k % 2 else 0.82),
                r * 0.34,
                ("#FFFFFF", "#E9F0EA")[k % 2],
                "#C4D2C8",
            )
        for k in range(6):
            a = math.tau * k / 6
            ovale(
                x + 0.22 * r * math.cos(a),
                y + 0.22 * r * math.sin(a),
                0.14 * r,
                0.14 * r,
                "#F2D25E",
            )
        ovale(x, y, 0.15 * r, 0.15 * r, "#FFE68E")

    def fleurs():
        for x, y, h, a in (
            (2.4, 93.6, 4.6, -8),
            (6.2, 94.0, 6.0, 4),
            (10.4, 94.0, 4.2, 12),
            (43.4, 94.0, 4.8, -8),
            (47.4, 94.2, 6.2, 5),
            (95.6, 94.0, 5.2, 6),
            (99.2, 94.0, 4.0, 12),
        ):
            gentiane(x, y, h, a)
        for x, y, r in (
            (14.6, 90.6, 2.3),
            (3.6, 86.6, 2.0),
            (39.2, 91.0, 2.2),
            (52.0, 91.2, 2.3),
            (91.0, 91.4, 2.1),
        ):
            edelweiss(x, y, r)

    def frise():
        """Bois sculpté et peint : cœurs, edelweiss et feuillages."""
        remplir(rect(-1, 94.4, 102, 7), degrade(0, 94.4, 0, 100, "#1E3A8E", "#12265E"))
        for y in (94.4, 99.6):
            remplir(rect(-1, y, 102, 0.5), "#FFD25E")
        for i in range(12):
            x = 3.0 + 9.2 * i
            coeur = trace(
                (x, 99.2),
                (x - 3.0, 97.2, x - 2.1, 95.9),
                (x - 1.2, 94.9, x, 96.2),
                (x + 1.2, 94.9, x + 2.1, 95.9),
                (x + 3.0, 97.2, x, 99.2),
            )
            remplir(coeur, "#D2303E")
            trait(coeur, "#FFD25E", 0.24)
            ovale(x, 97.2, 0.42, 0.42, "#FFD25E")
            cx = x + 4.6
            for k in range(8):
                with repere(cx, 97.3, 1, 45 * k):
                    remplir(
                        trace((0, 0), (0.9, -0.42, 1.75, 0), (0.9, 0.42, 0, 0)),
                        "#FFFFFF",
                    )
            ovale(cx, 97.3, 0.5, 0.5, "#FFD25E")
            for s in (-1, 1):
                courbe(
                    cx + 1.9 * s,
                    97.3,
                    cx + 2.3 * s,
                    96.2,
                    cx + 2.8 * s,
                    95.6,
                    "#7ED28E",
                    0.34,
                )
                courbe(
                    cx + 1.9 * s,
                    97.3,
                    cx + 2.2 * s,
                    98.6,
                    cx + 2.6 * s,
                    99.0,
                    "#7ED28E",
                    0.34,
                )

    # 1.7 -- Drapeau -----------------------------------------------------------

    def drapeau():
        l, h = 20.0, 12.0
        with cadre_drapeau(l, h):
            painter.fillRect(QRectF(0, 0, l, h / 2 + 0.05), QColor("#002B7F"))
            painter.fillRect(QRectF(0, h / 2, l, h / 2), QColor("#CE1126"))
            with repere(4.0, 4.3, 1):  # chapeau princier
                remplir(
                    trace(
                        (-1.75, 0),
                        (-2.2, -1.7, -1.2, -2.0),
                        (-0.5, -2.2, 0, -1.7),
                        (0.5, -2.2, 1.2, -2.0),
                        (2.2, -1.7, 1.75, 0),
                    ),
                    "#FFD83D",
                )
                for s in (-1, 1):
                    courbe(0.2 * s, -0.7, 0.3 * s, -1.6, 0.9 * s, -1.6, "#1A1614", 0.13)
                    courbe(1.4 * s, -0.7, 1.6 * s, -1.4, 1.1 * s, -1.6, "#1A1614", 0.13)
                for k in range(5):
                    remplir(
                        trace(
                            (-1.8 + 0.72 * k, 0.05),
                            (-1.8 + 0.72 * k + 0.02, -0.7, -1.44 + 0.72 * k, -0.95),
                            (-1.1 + 0.72 * k, -0.7, -1.08 + 0.72 * k, 0.05),
                        ),
                        "#FFE98E",
                    )
                    ovale(-1.44 + 0.72 * k, -0.3, 0.09, 0.16, "#1A1614")
                remplir(rect(-1.8, -0.05, 3.6, 0.32), "#FFD83D")
                ovale(0, -2.2, 0.26, 0.26, "#FFD83D")
                ligne(0, -2.4, 0, -3.3, "#FFD83D", 0.22)
                ligne(-0.34, -2.95, 0.34, -2.95, "#FFD83D", 0.22)

    # 1.8 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        ratikon()
        vallee()
        bois(
            [
                (-4, 46),
                (8, 42),
                (20, 44),
                (34, 46.4),
                (45, 52.6),
                (54, 61.4),
                (61, 70.4),
                (68, 79.6),
            ],
            80,
            ("#8ECB72", "#3E9254", "#1E6246", "#B8E67E", "#2E7E4C", "#5EB45A"),
            2,
            330,
            1.15,
        )
        vaduz(24.4, 58.4, 0.88)
        bois(
            [
                (-4, 63),
                (8, 61.6),
                (22, 63.2),
                (36, 62.2),
                (46, 65.4),
                (54, 71.4),
                (61, 79.4),
            ],
            80,
            ("#7EC262", "#2E824C", "#1A5A42", "#A8DE72", "#1E6E46", "#4EA654"),
            3,
            190,
            1.2,
        )
        for x, y, h in ((2.4, 65, 8.6), (6.4, 66, 7.0), (43.0, 65, 7.4)):
            sapin(x, y, h)
        vigne()
        cathedrale(50.6, 78.0, 0.74)
        aigle(76.0, 34.0, 0.97)
        alpage()
        vache(79.6, 92.8, 0.9)
        dame(29.0, 92.6, 0.98)
        fleurs()
        frise()
        assombrir_bords("#12305E", 75)
        drapeau()
    finally:
        painter.restore()
