################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.084 – Terres australes françaises                                        #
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


def draw_french_southern_territories_icon(
    painter: QPainter, centre: QPointF, taille: float
):
    """
    En 1772, Yves de Kerguelen croit découvrir un continent austral et en rapporte à Louis XV une
    description bien trop flatteuse. Le voici de retour, grelottant sous la neige fondue, son tableau
    de paradis tropical à la main : l'éléphant de mer et les manchots royaux en pleurent de rire.
    Derrière, la frégate, l'Arche des Kerguelen et le mont Ross ; au sol, le chou de Kerguelen ; frise
    de timbres, que collectionnent les philatélistes du monde entier.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (70.0, 14.0)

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

    # 1.2 -- Désolation --------------------------------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 60),
            degrade(0, 0, 0, 54, "#2E4668", "#5E7E9E", "#9EBCCB", "#DCE8E6"),
        )
        halo(70, 15, 26, 17, "#F2FBFF", 190)
        ovale(70, 14, 4.0, 4.0, rgba("#FFFFFF", 170))
        alea = random.Random(1772)
        for cx, cy, l, h in (
            (54.0, 9.0, 13.0, 4.6),
            (86.0, 9.6, 15.0, 5.4),
            (12.0, 27.0, 12.0, 4.0),
            (76.0, 20.0, 11.0, 3.0),
        ):
            nuage(cx, cy, l, h, "#E2EEF6", "#A2B8CC", "#4E6684", alea, 26)

    def iles():
        """Mont Ross, glaciers et Arche des Kerguelen."""
        alea = random.Random(1850)
        montagne(
            (
                (40, 56),
                (52, 44),
                (58, 47),
                (66, 34),
                (71, 38),
                (79, 23.6),
                (85, 32),
                (91, 28),
                (106, 44),
                (112, 52),
            ),
            57,
            "#8E9EAE",
            "#46607E",
            alea,
            ("#FFFFFF", "#B2CAE2"),
            40,
            1.1,
        )
        montagne(
            ((-10, 50), (-2, 38), (6, 45), (13, 40), (26, 52), (34, 56)),
            57,
            "#7E8E92",
            "#3E566E",
            alea,
            ("#FFFFFF", "#B2CAE2"),
            43,
            1.0,
        )
        remplir(
            rect(-1, 40, 102, 17),
            degrade(0, 40, 0, 56, rgba("#DCE8EC", 0), rgba("#DCE8EC", 170)),
        )
        arche = trace(
            (28.0, 57),
            (30.4, 44.0),
            (31.6, 41.6),
            (36.0, 40.6),
            (41.6, 40.8),
            (45.4, 42.4),
            (46.6, 47.0),
            (48.4, 57),
            (43.0, 57),
            (42.2, 49.0),
            (40.0, 45.6, 38.2, 45.8),
            (35.6, 46.2, 35.2, 50.0),
            (35.4, 57),
        )
        remplir(arche, degrade(29, 0, 48, 0, "#5E6E7E", "#3E4A62"))
        with decoupe(arche):
            for y in (43.4, 46.4, 50.0, 53.4):
                trait(
                    trace(*zigzag(28, y, 50, y + 0.4, 9, 0.4, alea), ferme=False),
                    rgba("#A2B2BE", 130),
                    0.34,
                )
            remplir(
                trace(
                    (28, 40),
                    (50, 40),
                    (50, 42.2),
                    (44, 41.8),
                    (39, 43.0),
                    (34, 42.0),
                    (28, 44),
                ),
                "#FFFFFF",
            )

    def mer():
        alea = random.Random(49)
        remplir(
            rect(-1, 55.0, 102, 20),
            degrade(0, 55, 0, 72, "#8EB2BE", "#3E7286", "#264E6A"),
        )
        vagues(55.4, 72, ("#F2FBFF", "#1E3E5E"), alea, 200)
        for x, y, l in (
            (2, 60, 9),
            (30, 58.6, 8),
            (68, 59.4, 9),
            (86, 61.4, 10),
            (52, 62.4, 8),
        ):
            remplir(
                trace(
                    (x, y),
                    (x + 0.3 * l, y - 1.9, x + 0.5 * l, y - 1.4),
                    (x + 0.8 * l, y - 0.4, x + l, y),
                    (x + 0.5 * l, y + 0.4, x, y),
                ),
                rgba("#FFFFFF", 210),
            )

    def fregate(x, y, e, angle):
        """La frégate, voiles gonflées, à la cape."""
        with repere(x, y, e, angle):
            for px, h, l in ((-6.0, 15.0, 3.4), (0.4, 18.0, 4.0), (6.4, 14.0, 3.2)):
                ligne(px, -2, px, -h - 1.6, "#4E3A3A", 0.5)
                for k in range(3):
                    b, c, d = (
                        -3.4 - k * (h - 4) / 3,
                        -3.4 - (k + 0.86) * (h - 4) / 3,
                        l * (1 - 0.18 * k),
                    )
                    remplir(
                        trace(
                            (px - d, b),
                            (px - d - 1.4, (b + c) / 2, px - 0.86 * d, c),
                            (px + 0.86 * d, c),
                            (px + d - 1.2, (b + c) / 2, px + d, b),
                            (px, b + 0.9, px - d, b),
                        ),
                        degrade(px - d, 0, px + d, 0, "#FFFFFF", "#CEDAE2"),
                    )
            remplir(
                trace(
                    (-6, -16.4), (-10.4, -17.4, -10.6, -15.8), (-8, -15.4, -6, -14.6)
                ),
                "#FFFFFF",
            )
            ligne(9.4, -2.0, 15.0, -5.0, "#4E3A3A", 0.5)
            coque = trace(
                (-11.0, -4.0),
                (-8, -2.4),
                (9.6, -2.2),
                (11.6, -3.0),
                (9.6, 2.4),
                (-8.6, 2.4),
                (-11.0, -4.0),
            )
            remplir(coque, degrade(0, -4, 0, 2.4, "#8E5A3E", "#4E302E"))
            ligne(-9.4, -0.6, 10.2, -0.5, "#F2C25E", 0.9)
            for k in range(7):
                ovale(-7.6 + 2.6 * k, -0.55, 0.42, 0.42, "#2A1A22")
        remplir(
            trace(
                (x - 12 * e, y + 1.4 * e),
                (x - 5 * e, y - 0.6 * e, x, y + 1.4 * e),
                (x + 6 * e, y + 3 * e, x + 13 * e, y + 1.2 * e),
                (x + 4 * e, y + 4.4 * e, x - 12 * e, y + 1.4 * e),
            ),
            "#E2F2F6",
        )

    def rivage():
        """Lande rase, neige et galets."""
        alea = random.Random(1924)
        sol = trace(
            (-1, 70.0),
            (18, 65.4, 40, 68.4),
            (62, 71.0, 82, 66.8),
            (94, 65.0, 101, 66.6),
            (101, 95),
            (-1, 95),
        )
        trait(
            trace(
                (-1, 69.6),
                (18, 65.0, 40, 68.0),
                (62, 70.6, 82, 66.4),
                (94, 64.6, 101, 66.2),
                ferme=False,
            ),
            "#F2FBFF",
            1.5,
        )
        remplir(sol, degrade(0, 66, 0, 94, "#8E9E7E", "#5E7A62", "#3E5A56"))
        with decoupe(sol):
            for x, y, rx, ry in (
                (6, 72, 13, 1.9),
                (40, 74, 11, 1.4),
                (70, 71.6, 13, 1.5),
                (96, 78, 10, 1.9),
                (20, 84, 9, 1.2),
                (52, 89.6, 13, 1.7),
                (92, 91, 10, 1.4),
            ):
                ovale(x, y, rx, ry, rgba("#FFFFFF", 215))
            for _ in range(nombre(90)):
                x, y = alea.uniform(0, 100), alea.uniform(70, 93)
                r = alea.uniform(0.3, 1.0)
                ovale(x, y, r, 0.6 * r, alea.choice(("#7E8A92", "#A2AEB2", "#4E5E66")))
        herbes(
            150, (-1, 72, 101, 94), 2.6, ("#7E8E4E", "#A8AE6A", "#4E6E52"), alea, -0.7
        )

    # 1.3 -- Le beau tableau ---------------------------------------------------

    def membre(points, largeurs, couleur):
        """Bras ou jambe, articulation arrondie."""
        p = ruban(lisser(points, 8), largeurs)
        p.addEllipse(QPointF(*points[0]), largeurs[0], largeurs[0])
        p.setFillRule(Qt.FillRule.WindingFill)
        remplir(p, couleur)

    def tableau(x, y, angle):
        """Le paradis promis au roi, dans son cadre doré."""
        with repere(x, y, 1, angle):
            remplir(rect(-13.6, -10.4, 28.4, 22.0), rgba("#1E2E3E", 90))
            remplir(
                rect(-14.2, -11.2, 28.4, 22.4),
                degrade(-14, -11, 14, 11, "#FFE69E", "#E2A83E", "#FFE28E", "#B2742E"),
            )
            trait(rect(-13.2, -10.2, 26.4, 20.4), "#B2742E", 0.36)
            for sx in (-1, 1):
                for sy in (-1, 1):
                    corolle(13.0 * sx, 10.0 * sy, 2.0, 6, 0, "#FFE69E", "#E2A83E", 0.5)
            toile = rect(-11.6, -8.6, 23.2, 17.2)
            remplir(toile, degrade(0, -8.6, 0, 2, "#2EA2F2", "#8EE2F6", "#FFF6C2"))
            with decoupe(toile):
                for k in range(14):
                    a = math.radians(360 * k / 14)
                    remplir(
                        trace(
                            (5.6, -4.0),
                            (
                                5.6 + 22 * math.cos(a - 0.08),
                                -4 + 22 * math.sin(a - 0.08),
                            ),
                            (
                                5.6 + 22 * math.cos(a + 0.08),
                                -4 + 22 * math.sin(a + 0.08),
                            ),
                        ),
                        rgba("#FFFFFF", 90),
                    )
                ovale(5.6, -4.0, 2.5, 2.5, "#FFD22E")
                remplir(
                    rect(-12, 1.0, 24, 9), degrade(0, 1, 0, 6, "#1EA2D2", "#5EE8DC")
                )
                remplir(
                    trace(
                        (-12, 4.8),
                        (-4, 2.6, 3, 5.0),
                        (8, 6.6, 12, 6.0),
                        (12, 9),
                        (-12, 9),
                    ),
                    "#FFE2A2",
                )
                for px, pied, hx, hy, e in (
                    (-6.6, 5.6, -4.6, -4.0, 0.74),
                    (-9.6, 5.8, -9.6, -1.0, 0.56),
                ):
                    palmier(
                        px,
                        pied,
                        hx,
                        hy,
                        e,
                        int(9 - px),
                        ("#1E8E4E", "#3EB25E", "#7ED26E"),
                    )
                trait(
                    trace((-5.4, 1.0), (-1.0, 5.4, 3.6, 2.0), ferme=False),
                    "#FF5E7E",
                    1.2,
                )
                ligne(3.6, 2.2, 3.8, 6.2, "#8E5A36", 0.6)
                remplir(
                    trace((6.4, 5.8), (6.8, 8.0), (9.0, 8.0), (9.4, 5.8)), "#FF9E3E"
                )
                ligne(8.4, 5.8, 9.6, 3.6, "#FFFFFF", 0.34)
                ovale(6.8, 5.6, 1.0, 1.0, "#FFE25E")
            trait(toile, "#8E5A26", 0.4)
            neige_posee(-14.2, -11.2, 28.4)

    def neige_posee(x, y, l):
        """Bourrelet de neige sur une arête."""
        n = 9
        p = trace(
            (x - 0.4, y + 0.5),
            *(
                (
                    x + l * (k + 0.5) / n,
                    y - (2.6 if k % 2 else 1.8),
                    x + l * (k + 1) / n,
                    y - 0.6,
                )
                for k in range(n)
            ),
            (x + l + 0.4, y + 0.5)
        )
        remplir(p, "#FFFFFF")

    def navigateur():
        """Tourné vers la droite du repère, transi mais fier de son œuvre."""
        peau, ombre, clair = "#F2BCA2", "#C28E8E", "#FFDCC6"
        bleu, nuit = "#2E4E9E", "#1A2A5E"
        ovale(0, 0.4, 11, 1.7, rgba("#1E2E3E", 110))
        # Basques au vent
        remplir(
            trace(
                (-3.0, -25.0),
                (-9.0, -20.0, -19.0, -20.6),
                (-15.4, -17.0, -17.6, -12.6),
                (-10.0, -11.4, -4.0, -13.6),
                (1.0, -16.0, 2.0, -20.0),
            ),
            degrade(-19, 0, 0, 0, nuit, bleu),
        )
        trait(
            trace(
                (-18.6, -20.4),
                (-15.4, -17.0, -17.4, -12.8),
                (-10.0, -11.6, -4.0, -13.8),
                ferme=False,
            ),
            "#F2C23E",
            0.7,
        )
        # Jambes flageolantes
        for a, b, c, q in ((2.6, 1.0, 5.4, 0), (-2.4, 0.4, -4.4, 1)):
            membre(
                [(a, -17.6), (b + 2.0 * (1 - q) - 0.6, -9.0), (c, -1.8)],
                (2.6, 1.9, 1.3),
                "#FFFFFF" if q else "#CEDAE8",
            )
            membre(
                [(b + 2.0 * (1 - q) - 0.6, -10.4), (b + 2.0 * (1 - q) - 0.6, -8.4)],
                (2.1, 2.0),
                "#E2D2A8" if q else "#C2B28E",
            )
            remplir(
                trace(
                    (c - 1.8, -2.4),
                    (c + 1.4, -2.4),
                    (c + 2.4, -1.4, c + 5.0, -1.0),
                    (c + 5.0, 0.4),
                    (c - 2.0, 0.4),
                ),
                "#22202E",
            )
            remplir(rect(c + 0.6, -2.4, 1.6, 1.2), "#F2C23E")
        # Bras du fond
        membre([(4.0, -30.0), (9.0, -31.6), (14.0, -31.8)], (2.0, 1.7, 1.3), nuit)
        membre([(13.4, -31.8), (14.6, -31.9)], (1.6, 1.6), "#FFFFFF")
        # Habit, gilet et jabot
        habit = trace(
            (-6.0, -15.6),
            (-7.4, -24.0, -5.6, -31.0),
            (-2.0, -34.6, 3.4, -33.8),
            (6.4, -32.0, 6.6, -26.0),
            (6.4, -20.0, 5.4, -15.0),
            (0, -13.4, -6.0, -15.6),
        )
        remplir(habit, degrade(-7, 0, 7, 0, nuit, bleu, "#4E72C2"))
        gilet = trace(
            (1.4, -33.6),
            (4.4, -33.4, 6.0, -30.0),
            (6.8, -22.0, 5.4, -15.4),
            (3.0, -14.4, 0.4, -15.0),
            (1.0, -24.0, 1.4, -33.6),
        )
        remplir(gilet, degrade(0, 0, 7, 0, "#B21E36", "#F24E4E"))
        for k in range(4):
            ovale(3.6 + 0.16 * k, -26.4 + 3.0 * k, 0.46, 0.46, "#FFD25E")
        remplir(
            trace(
                (1.0, -34.0),
                (4.6, -35.0, 5.6, -32.8),
                (6.6, -30.4, 4.6, -28.0),
                (2.8, -28.4, 2.2, -31.0),
            ),
            "#FFFFFF",
        )
        trait(
            trace((1.2, -33.0), (0.8, -24.0, 0.2, -15.4), ferme=False), "#F2C23E", 0.7
        )
        # Tête et perruque
        remplir(
            ruban(
                lisser([(-3.0, -40.0), (-9.4, -40.6), (-15.6, -43.6)], 8),
                (1.6, 1.5, 0.5),
            ),
            "#E2E8F2",
        )
        remplir(
            trace(
                (-6.0, -40.4),
                (-9.6, -44.6, -10.6, -43.0),
                (-9.4, -40.6),
                (-11.0, -37.4, -9.4, -36.8),
            ),
            "#22202E",
        )
        ovale(1.2, -40.0, 5.2, 5.6, degrade(-4, 0, 6.4, 0, ombre, peau, clair))
        perruque = QPainterPath()
        for px, py, r in (
            (-3.6, -43.4, 2.5),
            (-0.8, -45.6, 2.7),
            (2.6, -45.8, 2.3),
            (-4.4, -40.2, 2.2),
            (-3.8, -37.2, 2.0),
        ):
            perruque.addEllipse(QPointF(px, py), r, 0.94 * r)
        perruque.setFillRule(Qt.FillRule.WindingFill)
        remplir(perruque, degrade(-6, -48, 0, -36, "#FFFFFF", "#CED8E8"))
        for py in (-40.2, -37.2):
            courbe(-5.4, py, -3.8, py - 1.7, -2.7, py + 0.2, "#9EAEC6", 0.36)
        for px in (2.0, 5.0):
            ovale(px, -41.0, 1.3, 1.5, "#FFFFFF")
            ovale(px + 0.45, -40.8, 0.66, 0.8, "#1E1A2E")
        trait(
            trace((0.6, -43.2), (2.0, -44.2, 3.0, -43.0), ferme=False), "#8E98AE", 0.6
        )
        trait(
            trace((4.2, -43.0), (5.2, -44.2, 6.4, -43.2), ferme=False), "#8E98AE", 0.6
        )
        ovale(5.6, -38.6, 1.6, 1.25, "#F2526A")  # nez gelé et sa goutte
        remplir(trace((5.2, -37.6), (6.6, -37.6), (6.0, -34.4)), "#C2F2FF")
        sourire = trace(
            (0.0, -36.8),
            (2.4, -35.9, 4.8, -36.8),
            (4.4, -34.9, 2.4, -34.8),
            (0.6, -34.9, 0.0, -36.8),
        )
        remplir(sourire, "#FFFFFF")
        trait(sourire, "#8E4E6E", 0.36)
        for k in range(4):
            ligne(0.9 + 1.0 * k, -36.5, 0.9 + 1.0 * k, -35.0, "#8E4E6E", 0.2)
        ovale(0.4, -38.2, 1.2, 0.8, rgba("#7EA2E2", 130))
        # Bras proche, épaulette et neige
        membre(
            [(-2.6, -29.6), (2.0, -20.0), (12.6, -17.0)],
            (2.7, 2.2, 1.6),
            degrade(-4, 0, 12, 0, bleu, "#5E82D2"),
        )
        membre([(11.4, -17.2), (13.0, -16.9)], (1.9, 1.8), "#FFFFFF")
        for k in range(5):
            ligne(-5.2 + 1.3 * k, -31.0, -5.6 + 1.4 * k, -28.4, "#F2C23E", 0.7)
        ovale(-2.6, -31.4, 3.6, 1.2, "#FFE28E")
        ovale(-2.6, -32.2, 3.0, 0.8, "#FFFFFF")
        ovale(-0.4, -47.9, 3.0, 0.8, "#FFFFFF")
        for s, py in ((-1, -8.0), (1, -7.0), (-1, -4.6), (1, -3.6)):  # frissons
            a = 9.0 * s
            trait(
                trace(
                    (a, py),
                    (a + 0.8 * s, py - 1.0),
                    (a + 1.6 * s, py),
                    (a + 2.4 * s, py - 1.0),
                    ferme=False,
                ),
                "#C2F2FF",
                0.5,
            )

    def mains():
        """Doigts gourds agrippés au cadre."""
        for x, y, a in ((14.6, -32.0, 20), (14.0, -16.8, -8)):
            with repere(x, y, 1, a):
                ovale(0, 0, 1.7, 1.5, "#FFCEBE")
                for k in range(3):
                    ligne(0.6, -0.8 + 0.8 * k, 2.4, -0.9 + 0.9 * k, "#FFCEBE", 0.8)

    def tricorne(x, y, angle):
        """Le chapeau part avec la bourrasque."""
        for k, l in enumerate((6.0, 9.0, 5.0)):
            ligne(
                x + 7.6,
                y + 2.6 * k - 2.0,
                x + 7.6 + l,
                y + 2.6 * k - 1.0,
                rgba("#FFFFFF", 220),
                0.5,
            )
        with repere(x, y, 1, angle):
            remplir(
                trace((-3.6, 0.4), (-3.4, -4.4, 0, -4.4), (3.4, -4.4, 3.6, 0.4)),
                "#2E2C42",
            )
            bord = trace(
                (-7.6, -1.8),
                (-3.0, 0.6, 0, -2.6),
                (3.0, 0.6, 7.6, -1.8),
                (4.4, 3.4, 0, 3.2),
                (-4.4, 3.4, -7.6, -1.8),
            )
            remplir(bord, "#1E1C2E")
            trait(
                trace(
                    (-7.6, -1.8),
                    (-3.0, 0.6, 0, -2.6),
                    (3.0, 0.6, 7.6, -1.8),
                    ferme=False,
                ),
                "#F2C23E",
                0.7,
            )
            ovale(-2.8, 0.8, 1.2, 1.2, "#FFFFFF")
            ovale(-2.8, 0.8, 0.5, 0.5, "#F2C23E")

    # 1.4 -- Un public difficile -----------------------------------------------

    def elephant_de_mer():
        """Tourné vers la gauche, plié de rire."""
        brun, clair, sombre = "#9E8272", "#D2B8A2", "#5E4A4E"
        ovale(6, 0.4, 24, 2.2, rgba("#1E2E3E", 120))
        # Nageoires caudales
        remplir(
            trace(
                (22.0, -6.0),
                (28.0, -9.0, 31.0, -14.0),
                (31.6, -9.6, 29.0, -6.6),
                (33.6, -6.6, 35.0, -8.0),
                (33.6, -2.0, 24.0, -0.8),
            ),
            degrade(22, 0, 34, 0, brun, sombre),
        )
        corps = trace(
            *lisser(
                [
                    (-6.0, 0.2),
                    (-11.6, -4.0),
                    (-13.4, -14.0),
                    (-12.4, -25.0),
                    (-10.6, -33.0),
                    (-4.0, -36.6),
                    (2.6, -32.6),
                    (6.0, -22.0),
                    (12.6, -13.0),
                    (21.0, -8.0),
                    (26.0, -3.6),
                    (22.0, 0.0),
                    (8.0, 0.8),
                    (-6.0, 0.2),
                ],
                8,
            )
        )
        remplir(corps, degrade(-14, -10, 16, -24, clair, brun, sombre))
        with decoupe(corps):
            halo(-9.0, -10.0, 9.0, 15.0, "#F2DCC6", 200)
            halo(14, -14, 16, 6, "#3E2E3A", 90)
            for k in range(5):  # plis du cou
                courbe(
                    -14.0,
                    -24.0 + 3.0 * k,
                    -4.0,
                    -19.4 + 3.6 * k,
                    7.0 + 1.0 * k,
                    -24.6 + 3.2 * k,
                    rgba("#5E4A4E", 150),
                    0.44,
                )
            for px, py in ((8, -10), (14, -7), (3, -5), (10, -4), (18, -4)):
                ovale(px, py, 1.0, 0.6, rgba("#5E4A4E", 90))
        # Gueule grande ouverte
        machoire = trace(
            (-10.0, -24.0),
            (-16.0, -20.4, -20.4, -22.6),
            (-22.4, -24.0, -20.6, -26.0),
            (-16.0, -25.6, -11.0, -30.0),
        )
        remplir(machoire, degrade(-21, 0, -9, 0, clair, brun))
        gueule = trace(
            (-20.4, -25.6),
            (-19.4, -31.6, -17.0, -33.6),
            (-12.0, -33.4, -8.4, -30.0),
            (-9.0, -26.4, -12.6, -24.6),
            (-16.6, -23.4, -20.4, -25.6),
        )
        remplir(gueule, "#8E2A42")
        with decoupe(gueule):
            ovale(-15.4, -24.4, 4.6, 2.2, "#FF8E9E")
        for px, py, s in ((-18.6, -25.4, -1), (-17.4, -32.4, 1)):
            remplir(
                trace((px - 0.8, py), (px + 0.8, py), (px, py + 2.4 * s)), "#FFFFFF"
            )
        # Trompe gonflée, retroussée par le rire
        trompe = trace(
            *lisser(
                [
                    (-8.6, -33.0),
                    (-13.0, -32.6),
                    (-17.0, -32.4),
                    (-21.6, -32.2),
                    (-24.6, -34.6),
                    (-24.2, -39.0),
                    (-20.0, -41.2),
                    (-14.6, -40.0),
                    (-9.4, -39.2),
                    (-5.4, -36.6),
                    (-8.6, -33.0),
                ],
                8,
            )
        )
        remplir(trompe, degrade(0, -41, 0, -32, clair, brun, "#7E645E"))
        for k in range(3):
            courbe(
                -13.4 - 2.8 * k,
                -40.0,
                -12.4 - 2.8 * k,
                -37.4,
                -13.6 - 2.8 * k,
                -34.6,
                rgba("#5E4A4E", 140),
                0.44,
            )
        ovale(-23.6, -35.0, 0.6, 0.9, "#3E2A32")
        ovale(-21.8, -33.8, 0.8, 0.5, "#3E2A32")
        # Yeux plissés et larmes
        trait(
            trace((-9.4, -35.4), (-7.6, -37.8, -5.4, -35.6), ferme=False),
            "#2A1C26",
            0.9,
        )
        larmes = QPainterPath()
        for px, py, r in (
            (-3.6, -34.2, 0.9),
            (-1.6, -36.6, 1.0),
            (0.8, -39.4, 0.9),
            (-5.0, -40.4, 0.8),
            (3.0, -36.0, 0.8),
        ):
            larmes.addEllipse(QPointF(px, py), r, 1.2 * r)
        larmes.setFillRule(Qt.FillRule.WindingFill)
        remplir(larmes, "#8EE6FF")
        # Nageoire sur le ventre
        remplir(
            trace(
                (4.6, -20.0),
                (0.0, -10.4, -9.0, -9.6),
                (-12.0, -10.4, -11.6, -12.8),
                (-5.0, -14.0, -1.0, -23.0),
                (3.0, -25.0, 4.6, -20.0),
            ),
            degrade(-12, 0, 5, 0, brun, sombre),
        )
        for k in range(4):
            ligne(
                -11.8 + 0.8 * k,
                -12.4 + 0.8 * k,
                -13.0 + 0.9 * k,
                -12.2 + 1.0 * k,
                "#3E2E36",
                0.5,
            )

    def manchot(x, y, e, angle, sens):
        """Manchot royal hilare."""
        with repere(x, y, e, angle, sens):
            ovale(0, 0.2, 4.6, 0.8, rgba("#1E2E3E", 110))
            for px in (-1.6, 1.6):
                ovale(px, -0.3, 1.6, 0.6, "#2A2A36")
            remplir(
                trace(
                    (-4.0, -1.0),
                    (-6.0, -10.0, -2.6, -17.0),
                    (0, -19.0, 2.6, -17.0),
                    (6.0, -10.0, 4.0, -1.0),
                    (0, 0.4, -4.0, -1.0),
                ),
                degrade(-5, 0, 5, 0, "#4E607A", "#8EA2B6"),
            )
            remplir(
                trace(
                    (-2.4, -0.8),
                    (-3.6, -9.0, -0.8, -16.6),
                    (3.0, -17.0, 4.2, -9.4),
                    (4.8, -4.0, 3.2, -0.8),
                    (0.6, 0.2, -2.4, -0.8),
                ),
                degrade(0, -17, 0, -8, "#FFC23E", "#FFFFFF", "#FFFFFF"),
            )
            remplir(
                trace(
                    (-3.4, -14.4), (-7.6, -11.4, -8.8, -6.6), (-6.4, -7.0, -3.4, -10.4)
                ),
                "#2E3A52",
            )
            remplir(
                trace(
                    (2.8, -14.0),
                    (6.4, -11.8, 1.8, -7.4),
                    (0.6, -7.4, 1.0, -8.6),
                    (3.0, -10.6, 2.8, -14.0),
                ),
                "#3E4E6A",
            )
            ovale(0.6, -19.4, 3.1, 3.0, "#1E2230")
            remplir(
                trace(
                    (-2.0, -20.0), (-2.6, -16.4, 0.0, -15.8), (0.4, -17.6, -0.6, -19.6)
                ),
                "#FFA22E",
            )
            remplir(
                trace((3.0, -20.8), (6.4, -22.6, 8.0, -22.4), (5.4, -20.4, 3.2, -19.6)),
                "#2A2A36",
            )
            remplir(
                trace((3.0, -19.0), (5.2, -17.8, 7.0, -17.6), (4.6, -16.8, 2.4, -17.8)),
                "#FF9E3E",
            )
            courbe(0.6, -20.2, 1.5, -21.6, 2.5, -20.2, "#FFFFFF", 0.5)
            ovale(0.2, -18.4, 0.4, 0.6, "#8EE6FF")

    def feuille_ronde(x, y, angle, l, large, couleur, cote):
        """Feuille de chou, large et charnue."""
        with repere(x, y, 1, angle):
            contour = trace(
                (0, 0),
                (0.1 * l, -1.0 * large, 0.7 * l, -1.3 * large, 0.94 * l, -0.5 * large),
                (1.06 * l, 0, 0.94 * l, 0.5 * large),
                (0.7 * l, 1.3 * large, 0.1 * l, 1.0 * large, 0, 0),
            )
            remplir(contour, couleur)
            trait(contour, rgba("#2E5E42", 120), 0.24)
            ligne(0, 0, 0.88 * l, 0, cote, 0.5)
            for k in (0.28, 0.5, 0.7):
                for s in (-1, 1):
                    ligne(k * l, 0, (k + 0.16) * l, 0.56 * s * large, cote, 0.24)

    def chou(x, y, e):
        """Chou de Kerguelen, longtemps mangé contre le scorbut."""
        ovale(x, y + 0.6 * e, 8.4 * e, 1.6 * e, rgba("#1E2E3E", 110))
        for a, l in (
            (180, 8.6),
            (0, 8.6),
            (-160, 8.6),
            (-20, 8.6),
            (-140, 8.0),
            (-40, 8.0),
            (-118, 7.4),
            (-62, 7.4),
            (-92, 7.4),
        ):
            feuille_ronde(
                x,
                y - 0.6 * e,
                a,
                l * e,
                2.7 * e,
                degrade(0, 0, l * e, 0, "#2E7E4E", "#7EBE66"),
                "#D2F2B2",
            )
        for a, l in ((-150, 5.4), (-30, 5.4), (-118, 5.0), (-62, 5.0), (-90, 5.2)):
            feuille_ronde(
                x,
                y - 1.6 * e,
                a,
                l * e,
                2.0 * e,
                degrade(0, 0, l * e, 0, "#4E9E56", "#BEE28E"),
                "#F2FAC2",
            )

    def neige_fondue():
        """La bourrasque, de droite à gauche."""
        alea = random.Random(40)
        lots = [QPainterPath(), QPainterPath()]
        for _ in range(nombre(150)):
            x, y, l = (
                alea.uniform(-2, 104),
                alea.uniform(12, 92),
                alea.uniform(1.2, 3.4),
            )
            lots[l > 2.4].moveTo(x, y)
            lots[l > 2.4].lineTo(x - l, y + 0.42 * l)
        trait(lots[0], rgba("#FFFFFF", 130), 0.26)
        trait(lots[1], rgba("#FFFFFF", 175), 0.4)
        for _ in range(nombre(60)):
            r = alea.uniform(0.25, 0.7)
            ovale(
                alea.uniform(0, 100), alea.uniform(14, 92), r, r, rgba("#FFFFFF", 210)
            )

    # 1.5 -- Frise et drapeaux -------------------------------------------------

    def frise():
        """Timbres dentelés : chou, manchot, baleine et cristal."""
        remplir(rect(-1, 92.9, 102, 8), "#24406E")
        c = 100 / 9
        for k in range(10):
            x = c * k
            timbre = QPainterPath()
            timbre.addRect(QRectF(x - 4.6, 93.8, 9.2, 5.6))
            for q in range(9):
                for py in (93.8, 99.4):
                    timbre.addEllipse(QPointF(x - 4.4 + 1.1 * q, py), 0.36, 0.36)
            for q in range(5):
                for s in (-1, 1):
                    timbre.addEllipse(QPointF(x + 4.6 * s, 94.5 + 1.05 * q), 0.36, 0.36)
            timbre.setFillRule(Qt.FillRule.WindingFill)
            remplir(timbre, "#FFFBF2")
            remplir(
                rect(x - 3.9, 94.5, 7.8, 4.2),
                ("#7ECEDC", "#FFB27E", "#5E8ED2", "#B29EE2")[k % 4],
            )
            if k % 4 == 0:  # manchot
                ovale(x, 97.2, 1.0, 1.5, "#1E2230")
                ovale(x + 0.2, 97.5, 0.62, 1.1, "#FFFFFF")
                ovale(x, 95.6, 0.7, 0.7, "#1E2230")
                remplir(
                    trace((x + 0.5, 95.4), (x + 1.7, 95.6), (x + 0.5, 95.9)), "#FF9E3E"
                )
            elif k % 4 == 1:  # chou
                for a in (180, 0, -150, -30, -115, -65):
                    plume(
                        x,
                        98.3,
                        a,
                        2.7,
                        0.8,
                        "#3E8E4E" if a in (180, 0, -115) else "#6EBE5E",
                    )
            elif k % 4 == 2:  # baleine
                remplir(
                    trace(
                        (x - 2.6, 97.4),
                        (x - 2.0, 95.4, x + 0.6, 96.0),
                        (x + 2.0, 96.6, x + 2.4, 95.4),
                        (x + 3.2, 95.0),
                        (x + 2.9, 97.8, x + 0.4, 98.0),
                        (x - 2.0, 98.2, x - 2.6, 97.4),
                    ),
                    "#1E2E5E",
                )
                ovale(x - 1.6, 96.9, 0.22, 0.22, "#FFFFFF")
                courbe(x - 1.0, 95.6, x - 1.0, 94.8, x - 1.7, 94.9, "#FFFFFF", 0.26)
            else:  # cristal de neige
                for q in range(3):
                    a = math.radians(60 * q)
                    dx, dy = 1.8 * math.cos(a), 1.8 * math.sin(a)
                    ligne(x - dx, 96.6 - dy, x + dx, 96.6 + dy, "#FFFFFF", 0.4)
        ligne(-1, 92.9, 101, 92.9, "#F2FBFF", 0.5)

    def drapeau():
        """Drapeau des TAAF, puis drapeau tricolore."""
        l, h = 15.6, 10.4
        with cadre_drapeau(l, h):
            painter.fillRect(QRectF(0, 0, l, h), QColor("#21468B"))
            remplir(rect(0, 0, 0.502 * l, 0.502 * h), "#FFFFFF")
            remplir(rect(0, 0, 0.165 * l, 0.492 * h), "#21468B")
            remplir(rect(0.335 * l, 0, 0.16 * l, 0.492 * h), "#EF2B2D")
            with repere(0.757 * l, 0.66 * h, h / 100):
                sigle = QPainterPath()
                for pts in (
                    (
                        (-15, -13),
                        (15, -13),
                        (13, -7),
                        (3.4, -7),
                        (3.4, -3),
                        (9, -3),
                        (9, 2),
                        (3.4, 2),
                        (3.4, 14),
                        (0, 18),
                        (-3.4, 14),
                        (-3.4, -7),
                        (-13, -7),
                    ),
                    (
                        (-26, 11),
                        (-17, -5),
                        (-11, -5),
                        (-3, 11),
                        (-10, 11),
                        (-14, 1),
                        (-19, 11),
                    ),
                    (
                        (26, 11),
                        (17, -5),
                        (11, -5),
                        (3, 11),
                        (10, 11),
                        (14, 1),
                        (19, 11),
                    ),
                ):
                    sigle.addPath(trace(*pts))
                sigle.setFillRule(Qt.FillRule.WindingFill)
                remplir(sigle, "#FFFFFF")
                for px, py in ((-24, -6), (24, -6), (-12, 18), (12, 18), (0, 26)):
                    remplir(etoile(px, py, 4.2), "#FFFFFF")
        with cadre_drapeau(l, h, 21.2):
            for k, c in enumerate(("#002654", "#FFFFFF", "#CE1126")):
                painter.fillRect(QRectF(k * l / 3, 0, l / 3 + 0.02, h), QColor(c))

    # 1.6 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        iles()
        mer()
        fregate(54.4, 53.8, 0.6, 6)
        rivage()
        tricorne(10.0, 32.6, -24)
        manchot(97.4, 75.0, 0.94, -10, -1)
        with repere(85.4, 90.2, 0.94):
            elephant_de_mer()
        manchot(66.0, 90.4, 0.92, 8, -1)
        with repere(17.6, 90.6, 1.0):
            navigateur()
        tableau(44.8, 66.2, -4)
        with repere(17.6, 90.6, 1.0):
            mains()
        chou(43.0, 90.8, 0.98)
        chou(3.6, 91.4, 0.7)
        neige_fondue()
        assombrir_bords("#1E2E4E", 70)
        frise()
        drapeau()
    finally:
        painter.restore()
