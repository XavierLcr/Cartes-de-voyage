################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.081 – France                                                             #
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


def draw_france_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    Versailles, 19 septembre 1783 : les tout premiers passagers de l'histoire de l'aviation sont un
    mouton, un canard et un coq, dans une montgolfière bleu et or. Le mouton n'en revient pas, le
    coq chante le lever du soleil, et le canard s'ennuie : voler, il savait déjà. Sous la nacelle,
    la France comme une carte : Mont-Saint-Michel à l'ouest, Loire et Chambord, Mont Blanc à l'est,
    lavande au sud et la tour Eiffel dans la brume. Guirlande de bleuets, marguerites et
    coquelicots ; frise en toile de Jouy, qui célébra les ballons dès 1784.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (90.0, 41.5)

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

    def plumes(axe_1, axe_2, rangs, n, angle, l, w, couleurs, rachis=None):
        """
        Rangées de plumes imbriquées entre deux lignes (listes de points) ; le premier
        rang est posé en dernier, comme sur une aile.
        """
        a1, a2 = lisser(axe_1, 8), lisser(axe_2, 8)
        for r in range(rangs - 1, -1, -1):
            t = r / max(1, rangs - 1)
            c = mix(couleurs[0], couleurs[1], t)
            for i in range(n):
                s = (i + 0.5 * (r % 2)) / n
                x1, y1 = a1[min(len(a1) - 1, int(s * (len(a1) - 1)))]
                x2, y2 = a2[min(len(a2) - 1, int(s * (len(a2) - 1)))]
                plume(
                    x1 + (x2 - x1) * t,
                    y1 + (y2 - y1) * t,
                    angle(s, t) if callable(angle) else angle,
                    l,
                    w,
                    c if (i + r) % 2 else mix(c, couleurs[2], 0.28),
                    rachis,
                )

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

    # 1.2 -- L'aube ------------------------------------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 62),
            degrade(0, 0, 0, 58, "#3E9CDC", "#8ECBEA", "#D6ECEA", "#FFEBC6", "#FFC79E"),
        )
        x, y = SOLEIL
        halo(x, y, 52, 44, "#FFE2A2", 215)
        rayons(x, y, 28, 130, "#FFFBE2", 66)
        halo(x, y, 19, 18, "#FFF4C2", 250)
        ovale(x, y, 4.8, 4.8, "#FFFEEC")
        alea = random.Random(1783)
        for cx, cy, l, h in (
            (15.0, 27.4, 9.4, 3.2),
            (4.0, 34.6, 6.4, 2.0),
            (91.0, 15.6, 7.4, 2.6),
            (99.0, 27.0, 5.4, 1.8),
        ):
            nuage(cx, cy, l, h, "#FFFFFF", "#FFF0DE", "#B6D2EA", alea, 26)

    # 1.3 -- La France vue du ciel ---------------------------------------------

    def montagnes():
        """Les Alpes à l'est, Mont Blanc en tête."""
        alea = random.Random(4807)
        remplir(
            trace(
                (55, 62),
                (62, 56.0, 69, 55.6),
                (78, 50.4, 86, 51.0),
                (94, 48.0, 101, 50.0),
                (101, 64),
                (55, 64),
            ),
            "#C2BCDC",
        )
        montagne(
            [
                (58, 60),
                (64.0, 54.4),
                (67.6, 56.8),
                (74.0, 49.4),
                (77.6, 52.6),
                (84.4, 43.4),
                (89.8, 49.0),
                (94.4, 45.0),
                (97.6, 49.6),
                (102.0, 46.6),
            ],
            64,
            "#A2A2D2",
            "#6E72B2",
            alea,
            ("#FFF8F0", "#AEBCE6"),
            54.0,
            0.75,
        )
        brume(50, 9, "#FFE2C6", 170)
        for y, c, graine in (
            (55.0, "#A2B8C6", 3),
            (56.4, "#A6C29E", 8),
        ):  # contreforts boisés
            bosses = random.Random(graine)
            pts = lisser(
                [
                    (56 + 5 * k, y - bosses.uniform(-0.2, 1.7) * min(1, k / 3))
                    for k in range(10)
                ],
                5,
            )
            remplir(trace((56, 60), *pts, (101, 60)), c)

    def campagne():
        """Mer à l'ouest, champs en mosaïque, Loire en lacets."""
        alea = random.Random(36)
        remplir(
            rect(-1, 56.6, 102, 38),
            degrade(0, 56, 0, 82, "#D6E2B2", "#B6D284", "#86B65E", "#5E9A4E"),
        )
        couleurs = (
            "#C8DA84",
            "#F2D67E",
            "#A2C86E",
            "#E6C46A",
            "#8EBE66",
            "#F6E29A",
            "#B2D27A",
            "#7EB05A",
        )
        y, h = 57.2, 0.9
        while y < 81:  # parcelles de plus en plus grandes
            x = -4 + alea.uniform(-4, 0)
            while x < 101:
                l = h * alea.uniform(3.0, 6.0)
                f = 0.035 * (x - 50)
                c = alea.choice(couleurs)
                p = trace(
                    (x + f * h, y),
                    (x + l + f * h, y),
                    (x + l + f * h * 2.6, y + h),
                    (x + f * h * 2.6, y + h),
                )
                remplir(p, mix(c, "#F2E2C2", max(0, 0.55 - (y - 57) / 16)))
                if detail and h > 1.6 and alea.random() < 0.5:  # sillons
                    with decoupe(p):
                        for k in range(1, 5):
                            ligne(
                                x + k * l / 5 + f * h,
                                y,
                                x + k * l / 5 + f * h * 2.6,
                                y + h,
                                rgba("#6E8E3E", 80),
                                0.16,
                            )
                x += l
            for _ in range(int(15 / h**0.4)):  # haies et bosquets
                hx, g = alea.uniform(0, 100), min(h, 1.9)
                f = max(0, 0.62 - (y - 57) / 15)
                tons = [mix(c, "#E2DCC2", f) for c in ("#3E7E4E", "#6EA856", "#C6D27E")]
                if h < 1.3 or not detail:
                    ovale(hx, y, 0.6 * h * alea.uniform(0.7, 1.5), 0.3 * h, tons[0])
                else:
                    for j in range(alea.randint(1, 3)):
                        feuillu(
                            hx + 0.62 * g * j, y, 0.44 * g, 0.36 * g, *tons, alea, 0.55
                        )
            y += h
            h *= 1.24
        # La Loire
        eau = lisser(
            [
                (101, 80.0),
                (91, 79.0),
                (80, 78.6),
                (70, 74.6),
                (61, 73.6),
                (52, 70.4),
                (45, 70.2),
                (38, 67.0),
                (30, 66.0),
            ],
            9,
        )
        remplir(ruban(eau, (1.7, 1.6, 1.4, 1.1, 0.95, 0.8, 0.7, 0.75, 1.2)), "#F6EBC2")
        lit = ruban(eau, (1.4, 1.3, 1.1, 0.85, 0.7, 0.58, 0.5, 0.55, 1.0))
        remplir(lit, degrade(101, 0, 30, 0, "#A6DCE8", "#6EC2E2", "#4EAAD6"))
        with decoupe(lit):
            reflets(90, 77.0, 80.6, ("#FFFFFF", "#FFF0C2"), alea, 70, 2.4)

    def ocean():
        alea = random.Random(708)
        mer = trace(
            (-1, 56.4),
            (28.6, 56.4),
            (31.4, 58.0, 30.0, 60.0),
            (28.6, 62.0, 31.6, 64.4),
            (34.4, 66.8, 30.4, 69.6),
            (27.6, 72.6, 21.4, 73.4),
            (10.0, 76.6, -1, 75.4),
        )
        trait(mer, "#FBEFC6", 1.5)
        remplir(mer, degrade(0, 56, 0, 76, "#CDE8EA", "#7EC6DE", "#3E9ECA", "#6EC2D2"))
        with decoupe(mer):
            for x0, y0, rx, ry in (
                (15, 68.4, 17.4, 2.7),
                (22, 71.4, 9.0, 1.3),
                (6, 72.6, 6.0, 0.9),
            ):  # bancs de sable
                ovale(x0, y0, rx, ry, rgba("#F6E6C2", 190))
            vagues(57, 76, ("#FFFFFF", "#E2F6FA", "#2E8EBE"), alea, 260, -3, 34)
        voilier(4.2, 61.0, 0.5)
        voilier(26.6, 59.4, 0.34)

    def tour_eiffel(x, y, h):
        """Toute petite, dans la brume."""
        c = "#8E8AB2"
        with repere(x, y, h / 30):
            for s in (-1, 1):
                remplir(
                    trace(
                        (5.6 * s, 0),
                        (3.0 * s, -6.0, 2.4 * s, -10.4),
                        (1.0 * s, -18.0, 0.4 * s, -27.0),
                        (0, -27.0),
                        (0, -18.0, 0.7 * s, -10.4),
                        (1.4 * s, -4.4, 2.8 * s, 0),
                    ),
                    c,
                )
            trait(trace((-3.4, -2.2), (0, -7.4, 3.4, -2.2), ferme=False), c, 0.8)
            for ly, l in ((-6.4, 4.4), (-12.0, 2.7), (-24.6, 0.9)):
                ligne(-l, ly, l, ly, c, 1.0)
            ligne(0, -26, 0, -30, c, 0.5)

    # 1.4 -- Le Mont-Saint-Michel ----------------------------------------------

    def maison(x, y, l, h, mur, toit, long=False):
        """Pignon ou long pan de face."""
        remplir(
            rect(x - l / 2, y - h, l, h + 0.4),
            degrade(x - l / 2, 0, x + l / 2, 0, mix(mur, "#7E6296", 0.42), mur),
        )
        jour = degrade(x - l / 2, 0, x + l / 2, 0, mix(toit, "#3E3A6E", 0.35), toit)
        if long:
            remplir(
                rect(x + 0.16 * l, y - h - 0.74 * l, 0.16 * l, 0.5 * l),
                mix(mur, "#A86E5E", 0.4),
            )
            remplir(
                trace(
                    (x - 0.62 * l, y - h),
                    (x - 0.42 * l, y - h - 0.5 * l),
                    (x + 0.42 * l, y - h - 0.5 * l),
                    (x + 0.62 * l, y - h),
                ),
                jour,
            )
            for d in (-0.24, 0.24):
                remplir(
                    rect(x + (d - 0.09) * l, y - 0.74 * h, 0.18 * l, 0.36 * h),
                    "#5E4A6E",
                )
        else:
            remplir(
                trace(
                    (x - 0.6 * l, y - h), (x, y - h - 0.78 * l), (x + 0.6 * l, y - h)
                ),
                jour,
            )
            ovale(x, y - 0.55 * h, 0.12 * l, 0.17 * h, "#5E4A6E")

    def tourelle(x, y, l, h, mur, toit, pointe):
        remplir(
            rect(x - l / 2, y - h, l, h),
            degrade(
                x - l / 2,
                0,
                x + l / 2,
                0,
                mix(mur, "#6E5A92", 0.5),
                mur,
                mix(mur, "#FFFFFF", 0.4),
                mur,
            ),
        )
        if pointe:
            remplir(
                trace(
                    (x - 0.62 * l, y - h), (x, y - h - pointe), (x + 0.62 * l, y - h)
                ),
                degrade(
                    x - l / 2,
                    0,
                    x + l / 2,
                    0,
                    mix(toit, "#2E2A5E", 0.4),
                    toit,
                    mix(toit, "#FFFFFF", 0.3),
                ),
            )
        else:
            for k in range(4):
                remplir(rect(x - l / 2 + k * l / 3.5, y - h - 0.36, l / 7, 0.5), mur)

    def mont_saint_michel():
        """Remparts, village en escalier, abbaye et flèche."""
        alea = random.Random(966)
        mur, ombre, toit = "#F6D9A8", "#A88AA2", "#6E7EA2"
        # Reflet sur la grève mouillée
        for k in range(11):
            y = 0.9 + 0.62 * k
            l = 12.6 * (1 - k / 11) ** 1.2 + 0.5
            ovale(0.5 * math.sin(2.4 * k), y, l, 0.24, rgba("#B2826E", 150 - 9 * k))
        # Rocher
        remplir(
            trace(
                (-12.6, 0),
                (-11.4, -4.2),
                (-8.4, -8.4),
                (-6.8, -12.4),
                (6.6, -12.4),
                (8.6, -8.0),
                (11.6, -4.0),
                (12.8, 0),
            ),
            degrade(-12, 0, 12, 0, "#7E7292", "#A8927E", "#D6B686"),
        )
        for x, y, r in (
            (-9.6, -5.6, 2.0),
            (-7.6, -8.8, 1.7),
            (-10.8, -3.6, 1.5),
            (-5.6, -7.6, 1.6),
            (8.4, -7.8, 1.5),
            (3.4, -7.4, 1.5),
            (-1.0, -7.4, 1.3),
            (10.0, -4.8, 1.2),
        ):
            feuillu(x, y, 1.15 * r, r, "#3E6E5A", "#5E9A5A", "#B2C86E", alea, 0.6)
        # La Merveille et ses contreforts
        for x, y, l, h in (
            (-4.9, -8.6, 4.8, 7.0),
            (0.2, -8.6, 6.0, 6.4),
            (5.2, -8.4, 4.6, 5.4),
        ):
            remplir(
                rect(x - l / 2, y - h, l, h),
                degrade(x - l / 2, 0, x + l / 2, 0, "#C2A2A6", mur, "#FFEBC2"),
            )
            n = 4
            for k in range(n + 1):
                bx = x - l / 2 + k * l / n
                remplir(rect(bx - 0.17, y - h + 0.5, 0.34, h), "#FFF2D2")
                remplir(rect(bx - 0.36, y - h + 0.5, 0.2, h), rgba("#7E628E", 130))
            for k in range(n):
                bx = x - l / 2 + (k + 0.5) * l / n
                for j in range(2):
                    remplir(
                        trace(
                            (bx - 0.2, y - 0.4 * h + 2.2 * j - 1.4),
                            (bx, y - 0.4 * h + 2.2 * j - 2.6),
                            (bx + 0.2, y - 0.4 * h + 2.2 * j - 1.4),
                        ),
                        "#5E4A72",
                    )
        remplir(
            trace((-7.6, -15.4), (-6.8, -17.4), (-3.0, -17.4), (-2.4, -15.4)),
            degrade(0, -17.4, 0, -15, toit, "#4E5A86"),
        )
        remplir(
            trace((2.8, -13.7), (3.4, -15.2), (7.0, -15.2), (7.7, -13.7)),
            degrade(0, -15.2, 0, -13.6, "#8E9EBE", toit),
        )
        # Église : nef, chœur, tour
        remplir(
            rect(-3.6, -17.4, 8.0, 3.0),
            degrade(-3.6, 0, 4.4, 0, "#D2B2A6", mur, "#FFF0CE"),
        )
        remplir(
            trace((-3.9, -17.3), (-3.2, -19.2), (4.0, -19.2), (4.7, -17.3)),
            degrade(0, -19.2, 0, -17.2, "#7E8EB2", "#4E5A86"),
        )
        for k in range(6):
            ligne(-2.9 + 1.4 * k, -14.8, -2.9 + 1.4 * k, -16.5, "#6E5A82", 0.36)
            remplir(
                trace(
                    (-3.8 + 1.62 * k, -16.8),
                    (-3.6 + 1.62 * k, -19.4),
                    (-3.4 + 1.62 * k, -16.8),
                ),
                "#FFEBC2",
            )
        tourelle(0.2, -19.0, 2.7, 3.4, mur, toit, 0)
        for s in (-1, 1):
            ligne(0.2 + 0.55 * s, -19.6, 0.2 + 0.55 * s, -21.4, "#5E4A72", 0.44)
            remplir(
                trace(
                    (0.2 + 1.2 * s - 0.26, -22.2),
                    (0.2 + 1.2 * s, -24.2),
                    (0.2 + 1.2 * s + 0.26, -22.2),
                ),
                "#6E7EA2",
            )
        remplir(
            trace(
                (-1.15, -22.4), (-0.5, -24.8), (0.2, -31.0), (0.9, -24.8), (1.55, -22.4)
            ),
            degrade(-1, 0, 1.4, 0, "#3E4A7E", "#8E9EC2"),
        )
        ovale(0.2, -31.2, 0.34, 0.44, "#FFD24E")
        for s in (-1, 1):
            ligne(0.2, -31.1, 0.2 + 0.7 * s, -31.6, "#FFD24E", 0.22)
        # Village
        rangs = (
            (-6.4, 7.4, 8, 1.5, 1.4),
            (-4.0, 9.6, 10, 1.7, 1.5),
            (-1.6, 11.2, 11, 1.9, 1.7),
        )
        for y, demi, n, l, h in rangs:
            for k in range(n):
                x = -demi + 2 * demi * (k + 0.5) / n + alea.uniform(-0.25, 0.25)
                maison(
                    x,
                    y + 0.02 * x * x * 0.4 + alea.uniform(-0.3, 0.3),
                    l * alea.uniform(0.85, 1.15),
                    h * alea.uniform(0.9, 1.3),
                    alea.choice(("#FFEBC6", "#F6D6A2", "#FFF4DE")),
                    alea.choice(("#6E7EA2", "#7E8EAE", "#A8706E")),
                    (k + int(demi)) % 2 == 0,
                )
        # Remparts
        remplir(
            trace(
                (-12.8, 0.4),
                (-12.6, -2.1),
                (0, -1.5, 12.8, -2.1),
                (13.0, 0.4),
                (0, 1.3, -12.8, 0.4),
            ),
            degrade(-12, 0, 12, 0, ombre, "#E2BE96", "#FFE8BE"),
        )
        for k in range(30):
            x = -12.2 + 24.4 * k / 29
            remplir(
                rect(x, -2.36 + 0.0038 * (150 - x * x) * 0.5, 0.42, 0.5),
                mix(ombre, "#FFE8BE", k / 24),
            )
        for x, l, h in (
            (-12.4, 1.9, 2.9),
            (-6.6, 1.8, 2.7),
            (0.6, 2.0, 2.7),
            (7.2, 1.9, 2.9),
            (12.4, 2.0, 3.1),
        ):
            tourelle(
                x, 0.9 - 0.004 * x * x, l, h, "#F2D2A0", toit, 1.7 if abs(x) > 12 else 0
            )

    # 1.5 -- Chambord ----------------------------------------------------------

    def chambord():
        """Pierre blanche, ardoises bleues, forêt de cheminées."""
        mur, bleu = "#FFF9EC", "#5E78AE"
        ombre = "#C2B6D2"
        remplir(trace((-14.4, 0), (14.4, 0), (15.6, 2.0), (-15.6, 2.0)), "#8EC26A")

        def fenetres(x1, x2, y, n, l=0.42, h=0.9):
            for k in range(n):
                remplir(
                    rect(x1 + (x2 - x1) * (k + 0.5) / n - l / 2, y - h, l, h), "#6E7AA6"
                )

        def corps(x, l, h, etages, n):
            remplir(
                rect(x - l / 2, -h, l, h),
                degrade(x - l / 2, 0, x + l / 2, 0, ombre, mur, mur),
            )
            for e in range(etages):
                fenetres(x - l / 2, x + l / 2, -h * (e + 0.24) / etages, n)
                ligne(
                    x - l / 2,
                    -h * (e + 1) / etages,
                    x + l / 2,
                    -h * (e + 1) / etages,
                    rgba("#B2A2C2", 200),
                    0.16,
                )

        def tour(x, l, h, cone, etages):
            remplir(
                rect(x - l / 2, -h, l, h),
                degrade(
                    x - l / 2,
                    0,
                    x + l / 2,
                    0,
                    "#A89EC2",
                    "#EEE6EA",
                    "#FFFFFF",
                    "#F6E6CE",
                ),
            )
            for e in range(etages):
                for d in (-0.26, 0.04, 0.3):
                    remplir(
                        rect(x + d * l - 0.2, -h * (e + 0.24) / etages - 0.9, 0.4, 0.9),
                        "#6E7AA6",
                    )
                ligne(
                    x - l / 2,
                    -h * (e + 1) / etages,
                    x + l / 2,
                    -h * (e + 1) / etages,
                    rgba("#B2A2C2", 200),
                    0.16,
                )
            remplir(
                trace((x - 0.56 * l, -h), (x, -h - cone), (x + 0.56 * l, -h)),
                degrade(x - l / 2, 0, x + l / 2, 0, "#34487E", bleu, "#A2B6D6"),
            )
            remplir(rect(x - 0.3, -h - cone - 0.7, 0.6, 1.1), mur)
            remplir(
                trace(
                    (x - 0.42, -h - cone - 0.6),
                    (x, -h - cone - 2.0),
                    (x + 0.42, -h - cone - 0.6),
                ),
                bleu,
            )

        corps(-9.4, 7.0, 5.4, 2, 6)
        corps(9.4, 7.0, 5.4, 2, 6)
        # Toits, lucarnes et cheminées du donjon
        remplir(
            trace((-6.4, -8.0), (-4.6, -11.4), (4.6, -11.4), (6.4, -8.0)),
            degrade(-6, 0, 6, 0, "#34487E", bleu, "#8EA2CA"),
        )
        for x, y, h in (
            (-5.0, -9.0, 4.0),
            (-3.2, -10.6, 3.6),
            (-1.9, -10.8, 2.6),
            (1.9, -10.8, 3.0),
            (3.2, -10.6, 4.0),
            (5.0, -9.0, 4.2),
        ):
            remplir(
                rect(x - 0.42, y - h, 0.84, h),
                degrade(x - 0.4, 0, x + 0.4, 0, ombre, mur),
            )
            remplir(rect(x - 0.58, y - h - 0.2, 1.16, 0.4), mur)
            ovale(x, y - 0.6 * h, 0.2, 0.32, bleu)
        for x in (-2.6, 0, 2.6):
            remplir(
                trace(
                    (x - 0.8, -8.0),
                    (x - 0.8, -9.6),
                    (x, -10.8),
                    (x + 0.8, -9.6),
                    (x + 0.8, -8.0),
                ),
                mur,
            )
            remplir(rect(x - 0.32, -9.5, 0.64, 1.3), "#6E7AA6")
        # Tour-lanterne
        remplir(rect(-1.1, -14.4, 2.2, 3.4), degrade(-1.1, 0, 1.1, 0, ombre, mur))
        for x in (-0.55, 0.55):
            remplir(rect(x - 0.26, -13.8, 0.52, 2.2), bleu)
        remplir(rect(-1.4, -14.8, 2.8, 0.5), mur)
        remplir(rect(-0.66, -16.8, 1.32, 2.1), degrade(-0.7, 0, 0.7, 0, ombre, mur))
        remplir(rect(-0.24, -16.5, 0.48, 1.4), bleu)
        remplir(
            trace((-0.9, -16.7), (0, -19.4), (0.9, -16.7)),
            degrade(-0.9, 0, 0.9, 0, "#34487E", "#8EA2CA"),
        )
        ovale(0, -19.6, 0.36, 0.36, "#FFD24E")
        corps(0, 8.4, 8.0, 3, 7)
        for x, l, h, c, e in (
            (-13.0, 3.2, 5.8, 3.4, 2),
            (13.0, 3.2, 5.8, 3.4, 2),
            (-5.4, 3.8, 8.4, 4.6, 3),
            (5.4, 3.8, 8.4, 4.6, 3),
        ):
            tour(x, l, h, c, e)
        remplir(
            trace((-0.8, 0), (-0.8, -1.6), (0, -2.3, 0.8, -1.6), (0.8, 0)), "#7E6A92"
        )

    def parc():
        alea = random.Random(1519)
        for x, y, r in (
            (71.2, 76.6, 1.7),
            (73.0, 77.2, 1.3),
            (99.4, 77.4, 1.9),
            (69.2, 76.2, 1.2),
        ):
            feuillu(x, y, r, 0.95 * r, "#3E7A4E", "#6EA856", "#D6D67E", alea, 0.7)
        for k in range(5):  # peupliers
            x, h = 34.8 + 1.7 * k, 4.8 - 0.3 * k
            ligne(x, 74.6, x, 73.4, "#7E5E4E", 0.3)
            feuillu(
                x,
                73.6 - 0.5 * h,
                0.72,
                0.55 * h,
                "#3E7A4E",
                "#6EA856",
                "#D6D67E",
                alea,
                0.6,
            )

    def village(x, y, e):
        """Trois maisons et un clocher."""
        with repere(x, y, e):
            for hx, hy, l, h in (
                (-3.4, 0, 2.6, 1.6),
                (3.0, 0.2, 2.8, 1.7),
                (-0.8, 0.8, 2.6, 1.6),
                (5.2, 0.9, 2.4, 1.4),
            ):
                if hx == -0.8:
                    tourelle(0.6, 0.4, 1.5, 4.4, "#FFF0D2", "#6E7EA2", 3.6)
                    ovale(0.6, -3.2, 0.3, 0.42, "#6E5A82")
                maison(hx, hy, l, h, "#FFF0D2", "#D2764E", hx > 0)

    # 1.6 -- La lavande --------------------------------------------------------

    def lavande():
        """Touffes rondes, en rangs qui fuient vers l'horizon."""
        alea = random.Random(84)
        fx, fy = 49.0, 73.4
        champ = trace(
            (-1, 80.4), (22, 78.8, 50, 79.4), (76, 80.2, 101, 79.4), (101, 95), (-1, 95)
        )
        remplir(champ, degrade(0, 79, 0, 93, "#DCAE8E", "#B2807E", "#7E5676"))
        lots = {}
        with decoupe(champ):
            y0 = 79.0
            while y0 < 95.8:  # du fond vers l'avant
                for k in range(-20, 21):
                    y = (
                        y0
                        + ((k % 2) * 1.1 + alea.uniform(-0.2, 0.2)) * (y0 - fy) / 20.0
                    )
                    e = (y - fy) / 20.0
                    x = fx + (k + alea.uniform(-0.05, 0.05)) * 8.2 * e
                    if -4 < x < 104:
                        ovale(x - 0.6 * e, y, 3.2 * e, 1.4 * e, rgba("#3E2A6E", 120))
                        ovale(
                            x,
                            y - 0.7 * e,
                            2.7 * e,
                            1.8 * e,
                            (
                                degrade(
                                    x - 3 * e,
                                    0,
                                    x + 3 * e,
                                    0,
                                    "#5236A0",
                                    "#6E4CC2",
                                    "#9474DE",
                                )
                                if detail
                                else "#6E4CC2"
                            ),
                        )
                        for _ in range(nombre(15)):  # épis en gerbe
                            a = max(-1.4, min(1.4, alea.gauss(0, 0.62)))
                            d = alea.uniform(0.5, 1.0)
                            px, py = (
                                x + 2.6 * e * math.sin(a) * d,
                                y - 0.4 * e - 2.0 * e * math.cos(a) * d,
                            )
                            t = 0.42 + 0.34 * math.sin(a) + alea.uniform(-0.3, 0.34)
                            c = ("#5E3EB2", "#8662D8", "#B090F4", "#DCC4FF")[
                                max(0, min(3, int(4 * t)))
                            ]
                            lot = lots.setdefault(c, QPainterPath())
                            lot.moveTo(px, py)
                            lot.lineTo(px + 0.95 * e * math.sin(a), py - 1.35 * e)
                for c, lot in lots.items():
                    trait(lot, c, 0.42 * (y0 - fy) / 20.0 + 0.1)
                lots.clear()
                y0 += 2.3 * (y0 - fy) / 20.0

    def brin(x, y, h, penche):
        """Brin de lavande au premier plan."""
        bout = (x + penche, y - h)
        courbe(x, y, x + 0.2 * penche, y - 0.6 * h, *bout, "#5E8E5E", 0.42)
        a = math.degrees(math.atan2(-0.42 * h, 0.8 * penche))
        for k in range(7):
            t = k / 6
            px, py = bout[0] - 0.42 * penche * (1 - t) * 0.9, bout[1] + 0.44 * h * (
                1 - t
            )
            r = 0.95 - 0.5 * t
            for s in (-1, 1):
                plume(
                    px,
                    py,
                    a + 42 * s,
                    2.0 * r,
                    0.62 * r,
                    "#7E56CE" if s < 0 else "#AE86F0",
                )
            plume(px, py, a, 1.7 * r, 0.55 * r, "#D2B2FF")

    def coquelicot(x, y, r, tige):
        courbe(x + 0.6, y + tige, x - 0.6, y + 0.5 * tige, x, y, "#4E8A4E", 0.4)
        corolle(x, y, r, 5, 18, "#E2232E", "#FF6E4E", 0.86, 0, 0.86)
        ovale(x, y, 0.27 * r, 0.24 * r, "#2E1E3E")

    def bleuet(x, y, r, tige):
        courbe(x, y + tige, x + 0.5, y + 0.5 * tige, x, y, "#5E8E6E", 0.36)
        corolle(x, y, r, 9, 10, "#2E56D2", "#7E9AF6", 0.3, 0.4, 0.9)
        corolle(x, y, 0.5 * r, 7, 0, "#4E3EC2", "#8E7EF2", 0.36, 0.4, 0.9)

    def marguerite(x, y, r, tige):
        courbe(x, y + tige, x - 0.4, y + 0.5 * tige, x, y, "#4E8A4E", 0.36)
        corolle(x, y, r, 12, 0, "#FFFFFF", "#F2EEE2", 0.23, 0, 0.9)
        ovale(
            x,
            y,
            0.34 * r,
            0.3 * r,
            radial(x + 0.1, y - 0.2, 0.4 * r, "#FFE27E", "#FFB22E"),
        )

    def premier_plan():
        alea = random.Random(12)
        herbes(70, (-1, 90, 17, 95), 6.0, ("#3E7E4E", "#5E9E56", "#8EBE66"), alea)
        herbes(50, (88, 90.6, 101, 95), 5.4, ("#3E7E4E", "#5E9E56", "#8EBE66"), alea)
        for x, h, p in (
            (1.0, 15.0, -1.2),
            (3.2, 18.4, 0.4),
            (6.0, 16.0, 1.6),
            (98.6, 16.0, 0.8),
            (96.0, 13.0, -1.6),
        ):
            brin(x, 94.0, h, p)
        marguerite(1.8, 87.4, 2.1, 7)
        coquelicot(9.6, 84.0, 2.6, 10)
        bleuet(13.8, 86.6, 2.0, 8)
        coquelicot(6.4, 89.4, 2.3, 6)
        marguerite(16.0, 90.4, 1.9, 5)
        coquelicot(92.6, 86.6, 2.4, 8)
        bleuet(97.8, 88.4, 1.9, 6)
        marguerite(93.4, 91.0, 1.7, 5)

    # 1.7 -- La montgolfière de 1783 -------------------------------------------

    RAYON = 21.6

    def profil(y):
        """Demi-largeur de l'enveloppe à la hauteur y, centre du globe en 0."""
        y0, r0, r1, bas = 9.0, math.sqrt(RAYON**2 - 81), 5.6, 24.4
        if y <= y0:
            return math.sqrt(max(0, RAYON**2 - y * y))
        t, d = min(1, (y - y0) / (bas - y0)), bas - y0
        p0, p1 = -y0 / r0 * d, -0.12 * d
        return (
            (2 * t**3 - 3 * t**2 + 1) * r0
            + (t**3 - 2 * t**2 + t) * p0
            + (3 * t**2 - 2 * t**3) * r1
            + (t**3 - t**2) * p1
        )

    def point(lam, y):
        """Longitude en degrés et hauteur, vues d'un peu plus bas."""
        a, r = math.radians(lam), profil(y)
        return r * math.sin(a), y - 0.085 * r * math.cos(a) * (1 - 0.012 * y)

    def cercle(y):
        return [point(lam, y) for lam in range(-90, 91, 9)]

    def bande(y1, y2, couleur):
        remplir(trace(*cercle(y1), *cercle(y2)[::-1]), couleur)

    def draperie(y, chute, n, couleur, sombre):
        """Festons à franges d'or accrochés à un cercle."""
        pas = 180 / n
        for k in range(-1, n + 1):
            a, b = -90 + k * pas + pas / 2, -90 + (k + 1) * pas + pas / 2
            a, b = max(-90, min(90, a)), max(-90, min(90, b))
            if a == b:
                continue
            pts = [
                point(
                    a + (b - a) * i / 10, y + chute * math.sin(math.pi * i / 10) ** 0.8
                )
                for i in range(11)
            ]
            haut = [point(a + (b - a) * i / 10, y) for i in range(11)]
            remplir(trace(*haut, *pts[::-1]), couleur)
            for j in (0.34, 0.68):
                pli = [
                    point(
                        a + (b - a) * i / 10,
                        y + j * chute * math.sin(math.pi * i / 10) ** 0.8,
                    )
                    for i in range(11)
                ]
                trait(trace(*pli, ferme=False), rgba(sombre, 170), 0.3)
            trait(trace(*pts, ferme=False), "#FFD25E", 0.62)
            xa, ya = point(a, y)
            ligne(xa, ya, xa, ya + 0.62 * chute, "#FFD25E", 0.62)
            ovale(xa, ya + 0.7 * chute, 0.5, 0.62, "#FFE28E")

    def soleil_or(lam, y, r):
        """Soleil doré, écrasé par la rondeur du globe."""
        x, yy = point(lam, y)
        painter.save()
        painter.translate(x, yy)
        painter.scale(math.cos(math.radians(lam)), 1)
        remplir(etoile(0, 0, r, 0.62, 16, 0), "#F2A92E")
        remplir(etoile(0, 0, 0.9 * r, 0.66, 16, 11.25), "#FFD25E")
        ovale(
            0,
            0,
            0.56 * r,
            0.56 * r,
            radial(0.2 * r, -0.1 * r, 0.8 * r, "#FFF6C6", "#FFD866", "#F2AE36"),
        )
        for s in (-1, 1):  # visage paisible, comme sur l'original
            courbe(
                0.14 * r * s,
                -0.05 * r,
                0.24 * r * s,
                0.04 * r,
                0.34 * r * s,
                -0.05 * r,
                "#A8621E",
                0.055 * r,
            )
            ovale(0.32 * r * s, 0.14 * r, 0.09 * r, 0.06 * r, rgba("#F27E4E", 150))
        courbe(
            -0.15 * r, 0.21 * r, 0, 0.34 * r, 0.15 * r, 0.21 * r, "#A8621E", 0.055 * r
        )
        painter.restore()

    def rinceau(lam, y, h):
        """Deux feuilles de laurier nouées, entre les soleils."""
        x, yy = point(lam, y)
        painter.save()
        painter.translate(x, yy)
        painter.scale(math.cos(math.radians(lam)), 1)
        for s in (-1, 1):
            trait(
                trace(
                    (0, 0.5 * h),
                    (0.42 * h * s, 0.1 * h, 0.16 * h * s, -0.5 * h),
                    ferme=False,
                ),
                "#F2B23E",
                0.34,
            )
            for k in range(5):
                t = (k + 0.5) / 5
                px, py = s * h * (0.84 * t * (1 - t) + 0.16 * t * t), h * (
                    0.5 * (1 - t) ** 2 + 0.2 * t * (1 - t) - 0.5 * t * t
                )
                for d in (-1, 1):
                    plume(
                        px,
                        py,
                        -90 + 20 * s * (0.5 - t) + 44 * d,
                        0.24 * h,
                        0.07 * h,
                        "#FFD866" if d == s else "#F2AE36",
                    )
        ovale(0, 0.5 * h, 0.09 * h, 0.09 * h, "#FFF0A8")
        painter.restore()

    def globe():
        enveloppe = trace(
            *[
                (-profil(y), y)
                for y in [-RAYON + 0.02 * k * k for k in range(0, 33)]
                + [0.6 * k for k in range(0, 41)]
                if y <= 24.4
            ],
            *[
                (profil(y), y)
                for y in (
                    [0.6 * k for k in range(40, -1, -1)]
                    + [-RAYON + 0.02 * k * k for k in range(32, -1, -1)]
                )
            ]
        )
        remplir(enveloppe, "#2A56B8")
        with decoupe(enveloppe):
            for k in range(-6, 6):  # fuseaux
                hauts = [-21.4, -19, -15, -9, -3, 3, 9, 14, 19, 24.4]
                a = [point(15 * k, y) for y in hauts]
                b = [point(15 * (k + 1), y) for y in hauts]
                remplir(trace(*a, *b[::-1]), "#2E5EC2" if k % 2 else "#234BA6")
                trait(trace(*a, ferme=False), rgba("#8EB6F2", 120), 0.2)
            # Calotte rayonnante
            for k in range(-6, 7):
                for e, c in ((7.0, "#F2AE36"), (4.2, "#FFD866")):
                    p = trace(
                        point(15 * k - e, -14.4),
                        point(15 * k, -21.2),
                        point(15 * k + e, -14.4),
                    )
                    remplir(p, c)
            bande(-14.8, -12.4, degrade(-20, 0, 20, 0, "#E29A2E", "#FFD866", "#FFF0A8"))
            for k in range(-8, 9):
                x, y = point(11 * k, -13.6)
                ovale(x, y, 0.62 * math.cos(math.radians(11 * k)), 0.62, "#C2283E")
            draperie(-12.4, 4.4, 10, "#D6283E", "#8E1230")
            # Zone des soleils
            for lam in (-56, 0, 56):
                soleil_or(lam, 1.4, 6.6)
            for lam in (-28, 28):
                rinceau(lam, 1.4, 9.0)
            bande(8.6, 9.2, "#FFD25E")
            bande(9.2, 10.8, "#FFF6E0")
            bande(10.8, 11.4, "#FFD25E")
            for k in range(-11, 12):
                x, y = point(8 * k, 10.0)
                ovale(
                    x,
                    y,
                    0.46 * math.cos(math.radians(8 * k)),
                    0.46,
                    "#C2283E" if k % 2 else "#2E5EC2",
                )
            draperie(11.4, 3.6, 10, "#D6283E", "#8E1230")
            for k in range(-6, 7):  # acanthes
                p = trace(
                    point(15 * k, 16.0),
                    point(15 * k + 6.4, 19.6),
                    point(15 * k + 4.4, 23.0),
                    point(15 * k - 4.4, 23.0),
                    point(15 * k - 6.4, 19.6),
                )
                remplir(p, "#F2AE36" if k % 2 else "#FFD866")
            bande(22.2, 24.4, degrade(-6, 0, 6, 0, "#E29A2E", "#FFD866", "#FFF0A8"))
            # Modelé : jour à droite, ombre à gauche
            painter.fillRect(
                QRectF(-24, -24, 48, 50),
                degrade(
                    -21,
                    4,
                    21,
                    -2,
                    rgba("#0E1450", 165),
                    rgba("#0E1450", 62),
                    rgba("#0E1450", 0),
                    rgba("#FFE2A2", 0),
                    rgba("#FFE2A2", 95),
                ),
            )
            halo(9.0, -9.0, 9.0, 10.0, "#FFFFFF", 105)
            painter.fillRect(
                QRectF(-24, 8, 48, 18),
                degrade(0, 8, 0, 25, rgba("#1A1450", 0), rgba("#1A1450", 60)),
            )
        ovale(0, -RAYON - 1.3, 0.8, 0.9, "#FFD25E")
        # Ouverture, vue d'en dessous, et sa galerie drapée
        ovale(0, 25.0, 6.2, 1.25, "#5E2A2E")
        halo(0, 25.2, 5.4, 1.0, "#FFB24E", 230)

    def galerie():
        """Balcon drapé sous l'ouverture, où s'attachent les cordages."""
        pts = [
            (6.6 * math.sin(math.radians(a)), 24.4 - 0.9 * math.cos(math.radians(a)))
            for a in range(-90, 91, 10)
        ]
        trait(trace(*pts, ferme=False), "#C27E2E", 1.3)
        trait(trace(*pts, ferme=False), "#FFD866", 0.8)

    # 1.8 -- La nacelle --------------------------------------------------------

    def cordages(liste, epaisseur=0.42):
        for xa, ya, xb, yb in liste:
            ligne(xa, ya, xb, yb, "#7E4E2E", epaisseur + 0.22)
            ligne(xa + 0.05, ya, xb + 0.05, yb, "#E2B26E", epaisseur)

    def nacelle():
        """Osier tressé ; le bord est à la hauteur 0."""
        l1, l2, h = 17.0, 13.8, 12.6
        corps = trace(
            (-l1, 0),
            (0, 1.8, l1, 0),
            (l2, h - 1.4),
            (l2 - 0.4, h + 0.2, l2 - 2, h + 0.5),
            (0, h + 1.8, -l2 + 2, h + 0.5),
            (-l2 + 0.4, h + 0.2, -l2, h - 1.4),
        )
        remplir(corps, degrade(-16, 0, 16, 0, "#7E4626", "#A8662E", "#C2843E"))
        with decoupe(corps):
            rangs, n = 9, 21
            for r in range(rangs):
                y = 0.6 + r * h / rangs
                l = l1 - (l1 - l2) * y / h
                for k in range(-1, n + 1):
                    x = -l + 2 * l * (k + 0.5 * (r % 2) + 0.25) / n
                    b = 1.5 * (1 - (x / l) ** 2)
                    ovale(
                        x,
                        y + b + 0.7,
                        0.98,
                        0.56,
                        mix("#A8622E", "#FFDC92", 0.25 + 0.55 * (x + l) / (2 * l)),
                    )
                    courbe(
                        x - 0.8,
                        y + b + 1.0,
                        x,
                        y + b + 1.45,
                        x + 0.8,
                        y + b + 1.0,
                        rgba("#5E2E1E", 170),
                        0.22,
                    )
            painter.fillRect(
                QRectF(-18, 0, 36, 16),
                degrade(
                    -16,
                    0,
                    16,
                    0,
                    rgba("#3E1A2E", 120),
                    rgba("#3E1A2E", 0),
                    rgba("#FFE2A2", 60),
                ),
            )
        for y0, l, c in (
            (0, l1 + 0.3, "#FFDC92"),
            (h - 0.2, l2 - 0.2, "#E2AE62"),
        ):  # bourrelets
            p = trace((-l, y0), (0, y0 + 2.0, l, y0), ferme=False)
            trait(p, "#7E4626", 1.9)
            trait(p, c, 1.3)
            for k in range(26):
                t = k / 25
                x, y = -l + 2 * l * t, y0 + 4.0 * t * (1 - t)
                ligne(x - 0.3, y + 0.5, x + 0.3, y - 0.5, rgba("#8E5226", 200), 0.26)

    def guirlande():
        """Bleuets, marguerites et coquelicots des moissons."""
        for a, b in ((-16.0, 0.0), (0.0, 16.0)):
            for k in range(17):
                t = k / 16
                x, y = a + (b - a) * t, 1.4 + 1.0 * (
                    1 - (abs(a + b) / 2 / 15 + abs(t - 0.5)) ** 2
                ) + 4.4 * math.sin(math.pi * t)
                for s in (-1, 1):
                    plume(
                        x,
                        y,
                        90 + 78 * s + 14 * math.sin(5 * k),
                        1.7,
                        0.5,
                        "#3E7E46" if (k + s) % 3 else "#7EB65A",
                    )
            for k in range(8):
                t = (k + 0.5) / 8
                x, y = a + (b - a) * t, 2.1 + 4.4 * math.sin(math.pi * t)
                if k % 3 == 0:
                    corolle(x, y, 1.45, 9, 10, "#2E56D2", "#7E9AF6", 0.3, 0.4)
                    ovale(x, y, 0.42, 0.42, "#3E1E7E")
                elif k % 3 == 1:
                    corolle(x, y, 1.5, 11, 0, "#FFFFFF", "#F6F2E2", 0.24)
                    ovale(x, y, 0.52, 0.52, "#FFC22E")
                else:
                    corolle(x, y, 1.5, 5, 18, "#E2232E", "#FF6E4E", 0.86)
                    ovale(x, y, 0.38, 0.38, "#2E1E3E")

    def plaque():
        """1783, en lettres d'or."""
        p = QPainterPath()
        p.addRoundedRect(QRectF(-4.3, 6.9, 8.6, 4.0), 1.1, 1.1)
        trait(p, "#FFD866", 0.9)
        remplir(p, degrade(0, 6.9, 0, 11, "#2E5EC2", "#1E3E8E"))
        formes = {
            "1": (((0.2, 0.9), (1.1, 0), (1.1, 4)),),
            "7": (((0, 0), (2, 0), (0.7, 4)),),
            "8": (
                (
                    (1, 1.9),
                    (0.2, 1.3),
                    (0.3, 0.3),
                    (1, 0),
                    (1.7, 0.3),
                    (1.8, 1.3),
                    (1, 1.9),
                    (0, 2.8),
                    (0.3, 3.8),
                    (1, 4),
                    (1.7, 3.8),
                    (2, 2.8),
                    (1, 1.9),
                ),
            ),
            "3": (
                (
                    (0.1, 0.5),
                    (1, 0),
                    (1.8, 0.6),
                    (1.6, 1.6),
                    (0.8, 1.9),
                    (1.8, 2.4),
                    (1.9, 3.4),
                    (1, 4),
                    (0, 3.5),
                ),
            ),
        }
        x = -3.05
        for signe in "1783":
            for points in formes[signe]:
                trait(
                    trace(
                        *[(x + 0.56 * px, 7.8 + 0.56 * py) for px, py in points],
                        ferme=False
                    ),
                    "#FFE9A2",
                    0.44,
                )
            x += 1.62

    # 1.9 -- Les trois premiers aéronautes -------------------------------------

    def mouton():
        """Montauciel, les yeux comme des soucoupes."""
        laine, ombre = "#FFFBF0", "#D6C6D6"
        toison = QPainterPath()
        toison.setFillRule(Qt.FillRule.WindingFill)
        boucles = [
            (
                6.4 * math.cos(math.radians(a)),
                -4.6 + 5.2 * math.sin(math.radians(a)),
                2.3,
            )
            for a in range(0, 360, 30)
        ]
        toison.addEllipse(QPointF(0, -4.4), 6.6, 5.6)
        for x, y, r in boucles:
            toison.addEllipse(QPointF(x, y), r, r)
        remplir(toison, radial(3, -8, 14, laine, "#F6EAE6", ombre))
        for x, y, r in boucles + [
            (-3.6, -2.0, 2.0),
            (3.6, -2.0, 2.0),
            (-6.0, -1.6, 1.8),
            (6.0, -1.6, 1.8),
        ]:
            trait(
                trace(
                    (x - 0.6 * r, y - 0.3 * r),
                    (x, y + 0.9 * r, x + 0.65 * r, y - 0.2 * r),
                    ferme=False,
                ),
                rgba("#C2AEC6", 170),
                0.3,
            )
        for s in (-1, 1):  # oreilles
            with repere(3.2 * s, -10.2, 1, 0, s):
                remplir(
                    trace((0, -0.9), (2.6, -2.6, 5.4, -0.2), (3.6, 1.8, 0, 1.1)),
                    degrade(0, -1, 0, 1.6, "#F6DAC6", "#D2A6A2"),
                )
                remplir(
                    trace((0.9, -0.3), (2.6, -1.3, 4.5, -0.1), (3.0, 1.0, 0.9, 0.6)),
                    "#F29EA2",
                )
        tete = trace(
            (0, -13.6),
            (3.9, -13.4, 3.9, -9.6),
            (3.6, -6.4, 2.9, -4.4),
            (2.2, -2.2, 0, -2.2),
            (-2.2, -2.2, -2.9, -4.4),
            (-3.6, -6.4, -3.9, -9.6),
            (-3.9, -13.4, 0, -13.6),
        )
        remplir(tete, degrade(-4, 0, 4, 0, "#E2BEB2", "#FBE6D2", "#FFF2E2"))
        for x, y, r in (
            (-2.5, -12.7, 1.7),
            (2.5, -12.7, 1.7),
            (0, -13.9, 2.1),
            (-1.2, -12.2, 1.4),
            (1.2, -12.2, 1.4),
        ):
            ovale(x, y, r, r, laine)
        for x, y in ((-2.4, -12.8), (0.2, -13.6), (2.6, -12.8)):
            courbe(x - 0.8, y, x, y + 1.2, x + 0.9, y, rgba("#C2AEC6", 190), 0.3)
        for s in (-1, 1):
            ovale(1.75 * s, -8.5, 1.62, 1.8, "#8E6A72")
            ovale(1.75 * s, -8.5, 1.45, 1.64, "#FFFFFF")
            ovale(1.6 * s - 0.1, -8.0, 0.62, 0.72, "#2A1A2E")
            ovale(1.6 * s - 0.3, -8.3, 0.2, 0.22, "#FFFFFF")
            ovale(2.7 * s, -5.8, 0.75, 0.5, rgba("#FF8E8E", 130))
        remplir(
            trace(
                (-0.95, -5.9),
                (0, -6.3, 0.95, -5.9),
                (0.5, -5.0, 0, -4.9),
                (-0.5, -5.0, -0.95, -5.9),
            ),
            "#E27E8E",
        )
        ovale(0, -3.6, 0.72, 0.86, "#8E2E46")
        ovale(0, -3.2, 0.46, 0.38, "#FF8E9E")
        # Ruban et grelot
        trait(trace((-3.4, -1.4), (0, 0.2, 3.4, -1.4), ferme=False), "#2E5EC2", 0.9)
        ovale(
            0, 0.2, 1.05, 1.05, radial(0.3, -0.2, 1.3, "#FFF2A8", "#FFC83E", "#C27E1E")
        )
        ligne(-0.6, 0.5, 0.6, 0.5, "#8E4E1E", 0.22)

    def sabots():
        for s in (-1, 1):
            remplir(rect(5.6 * s - 1.05, -1.6, 2.1, 2.2), "#F6E2D2")
            for d in (-0.95, 0.95, 0):  # manchette de laine
                ovale(5.6 * s + d, -1.7 + 0.3 * abs(d), 1.0, 0.95, "#FFFBF0")
            courbe(
                5.6 * s - 0.6,
                -1.7,
                5.6 * s,
                -1.0,
                5.6 * s + 0.6,
                -1.7,
                rgba("#C2AEC6", 190),
                0.26,
            )
            remplir(
                trace(
                    (5.6 * s - 1.25, 0.2),
                    (5.6 * s + 1.25, 0.2),
                    (5.6 * s + 1.35, 2.2),
                    (5.6 * s - 1.35, 2.2),
                ),
                "#5E4256",
            )
            ligne(5.6 * s, 0.7, 5.6 * s, 2.2, "#2E1E2E", 0.3)

    def coq():
        """Il chante, évidemment. Profil droit, pattes à l'origine."""
        # Queue en panache
        for (bx, by), (mx, my), l, c in (
            ((-12.4, -15.4), (-6.8, -19.0), 1.25, "#0E3E5E"),
            ((-12.6, -10.0), (-8.6, -16.0), 1.2, "#125A6E"),
            ((-11.6, -20.6), (-4.8, -23.0), 1.25, "#1E7E7E"),
            ((-10.0, -5.6), (-9.6, -12.0), 1.1, "#2E9A86"),
            ((-8.6, -24.2), (-2.6, -23.0), 1.15, "#0E3E5E"),
            ((-5.0, -23.0), (-1.4, -18.0), 1.0, "#2E9A86"),
        ):
            axe = [
                (
                    (1 - t) ** 2 * -3.4 + 2 * t * (1 - t) * mx + t * t * bx,
                    (1 - t) ** 2 * -8.0 + 2 * t * (1 - t) * my + t * t * by,
                )
                for t in [k / 14 for k in range(15)]
            ]
            remplir(ruban(axe, (0.9, l, l, 0.8 * l, 0.1)), c)
            trait(trace(*axe[1:-1], ferme=False), rgba("#BEF2DE", 120), 0.2)
        for x in (0.0, 2.2):  # pattes
            ligne(x, -4.0, x + 0.2, 0, "#E29A2E", 0.8)
            for d in (-1.4, 0.1, 1.5):
                ligne(x + 0.2, -0.1, x + 0.2 + d, 0.6, "#F2B23E", 0.62)
            ligne(x + 0.1, -1.4, x - 0.9, -1.8, "#F2B23E", 0.42)
        corps = trace(
            (-0.8, -13.6),
            (6.6, -14.4, 7.0, -8.6),
            (6.6, -3.4, 1.4, -3.0),
            (-4.2, -3.2, -6.2, -8.8),
            (-3.0, -8.4, -0.8, -13.6),
        )
        remplir(corps, degrade(-5, -6, 7, -8, "#8E2238", "#C23A2E", "#F2743E"))
        for k in range(9):  # plastron écaillé
            t = k / 8
            plume(
                5.6 - 2.4 * abs(t - 0.4),
                -11.0 + 6.6 * t,
                108 + 26 * t,
                1.9,
                0.62,
                "#FF9A56" if k % 2 else "#E25A36",
            )
        # Camail d'or
        cou = trace(
            (2.6, -19.0),
            (6.0, -18.0, 6.2, -14.6),
            (7.0, -12.4, 6.6, -10.4),
            (3.0, -8.4, -2.0, -10.0),
            (0.4, -13.4, 1.0, -16.4),
            (1.2, -18.4, 2.6, -19.0),
        )
        remplir(cou, degrade(-1, 0, 7, 0, "#F2962E", "#FFC83E", "#FFE28E"))
        for k in range(8):
            t = k / 7
            plume(
                1.4 + 4.0 * t,
                -13.8 + 0.2 * k,
                122 - 58 * t,
                4.8,
                0.62,
                ("#F2A22E", "#FFD866", "#E2822E")[k % 3],
            )
        # Aile
        for k in range(5):
            plume(
                1.8 - 0.5 * k,
                -9.0 + 0.7 * k,
                168 + 5 * k,
                6.4 - 0.4 * k,
                0.95,
                ("#0E4E6E", "#1E7E8E", "#0E3E5E", "#2E9A86", "#125A6E")[k],
            )
        plumes(
            [(3.0, -9.4), (0.4, -9.8)],
            [(1.4, -6.6), (-1.4, -7.2)],
            2,
            4,
            160,
            2.8,
            0.8,
            ("#FFB23E", "#E2622E", "#FFE28E"),
        )
        # Tête levée
        with repere(4.0, -18.6, 1, -24):
            remplir(
                trace(
                    (-1.8, -1.4),
                    (-3.4, -3.2, -2.4, -5.0),
                    (-1.4, -3.8),
                    (-1.0, -6.0, 0.4, -6.0),
                    (0.5, -4.2),
                    (1.6, -5.8, 2.8, -4.8),
                    (2.2, -3.2),
                    (3.4, -3.6, 3.6, -2.2),
                    (2.6, -0.8, 1.6, -0.6),
                ),
                degrade(0, -6, 0, 0, "#FF5E5E", "#D2182E"),
            )
            ovale(0, 0, 2.5, 2.4, "#FFC83E")
            remplir(
                trace(
                    (0.4, -1.6),
                    (2.4, -1.8, 2.6, 0.2),
                    (2.4, 1.8, 0.8, 1.8),
                    (-0.8, 0.6, 0.4, -1.6),
                ),
                "#E2283A",
            )
            remplir(
                trace((2.0, -1.0), (4.2, -1.8, 5.8, -0.9), (3.8, -0.5, 2.3, 0.1)),
                "#F2A22E",
            )
            remplir(
                trace((2.2, 0.4), (3.4, 0.9, 4.6, 2.2), (3.2, 2.2, 1.9, 1.4)), "#D2822E"
            )
            remplir(trace((2.1, 0.0), (3.2, -0.3), (3.4, 1.0), (2.1, 0.6)), "#8E1E2E")
            remplir(
                trace(
                    (1.0, 1.6),
                    (2.8, 2.0, 2.4, 4.4),
                    (1.4, 5.4, 0.6, 4.2),
                    (0.2, 2.6, 1.0, 1.6),
                ),
                degrade(0, 1.6, 0, 5, "#FF5E5E", "#C2142E"),
            )
            ovale(0.6, -0.5, 0.86, 0.86, "#FFF6D2")
            trait(
                trace((-0.1, -0.4), (0.6, -1.3, 1.3, -0.4), ferme=False),
                "#2A1424",
                0.42,
            )

    def canard():
        """Blasé : voler, la belle affaire. Profil gauche, coude sur l'osier."""
        remplir(
            trace(
                (-5.0, 1),
                (-6.2, -3.4, -2.8, -6.4),
                (2.0, -7.8, 5.0, -6.4),
                (8.4, -4.0, 7.8, 1),
            ),
            degrade(-5, 0, 7, 0, "#7E3A32", "#A85E46", "#E2E2EA", "#FFFFFF"),
        )
        for x, y in ((5.4, -4.8), (6.4, -3.0), (6.6, -1.0), (4.6, -3.4)):
            courbe(x - 0.7, y, x, y + 0.7, x + 0.7, y, "#B6B8CC", 0.24)
        remplir(
            trace((-2.7, -5.4), (0, -4.2, 2.7, -5.6), (2.6, -7.2), (-2.6, -7.0)),
            "#FFFFFF",
        )
        with repere(0, -7.0, 1, -7):
            cou = trace(
                (-2.4, 0.8),
                (0, 1.9, 2.5, 0.8),
                (2.6, -1.6, 3.2, -3.6),
                (3.2, -7.6, -0.6, -7.6),
                (-4.4, -7.4, -4.2, -3.6),
                (-4.0, -1.6, -2.4, -0.8),
            )
            remplir(cou, degrade(-4, 0, 3, -6, "#0E5A4A", "#1E9462", "#4EC27E"))
            halo(1.2, -5.4, 1.9, 1.5, "#BEFFD2", 150)
            remplir(
                trace(
                    (-3.3, -4.6),
                    (-5.4, -4.2, -7.6, -3.0),
                    (-8.6, -1.9, -7.2, -1.4),
                    (-5.0, -1.0, -3.0, -1.5),
                ),
                degrade(0, -4.6, 0, -1, "#FFDC56", "#F2A22E"),
            )
            courbe(-3.2, -2.2, -5.4, -1.9, -7.4, -2.2, "#B2661E", 0.32)
            ovale(-5.8, -3.4, 0.26, 0.18, "#8E4E1E")
            # Œil mi-clos
            ovale(-0.9, -4.5, 1.5, 1.55, "#0E4A40")
            ovale(-0.9, -4.5, 1.34, 1.4, "#FFFFFF")
            ovale(-1.2, -3.9, 0.7, 0.76, "#14101E")
            ovale(-1.4, -4.15, 0.2, 0.18, "#FFFFFF")
            with decoupe(trace((-3, -7), (1.4, -7), (1.4, -3.5), (-3, -4.9))):
                ovale(-0.9, -4.5, 1.6, 1.65, "#46B27C")
            courbe(-2.45, -4.8, -0.9, -4.5, 0.65, -3.8, "#0E4A40", 0.34)
            courbe(-2.2, -6.9, -1.4, -7.5, -0.2, -6.9, "#0E4A40", 0.36)

    def aile_canard():
        """L'aile soutient la joue."""
        aile = lisser(
            [(3.6, -4.6), (3.4, -1.4), (1.7, 0.6), (0.2, -2.2), (0.0, -5.4)], 7
        )
        p = ruban(aile, (1.2, 1.7, 1.8, 1.55, 1.5))
        p.addEllipse(QPointF(3.6, -4.6), 1.2, 1.2)
        p.setFillRule(Qt.FillRule.WindingFill)
        remplir(p, degrade(-2, 0, 5.4, 0, "#8A7E92", "#A89CA8", "#8A7A86"))
        for a, b, c in ((17, 24, "#FFFFFF"), (18, 23, "#2E5EC2")):
            remplir(ruban(aile[a:b], (1.72, 1.6)), c)
        for k, d in enumerate((34, 12, -10, -32)):  # rémiges posées sur la joue
            plume(
                0.1 + 0.12 * k,
                -4.8,
                -90 + d,
                4.6 - 0.24 * k,
                1.05,
                "#C2C4D4" if k % 2 else "#9A98B0",
            )

    def chant():
        """Cocorico : trois arcs dorés."""
        for r in (2.4, 4.4, 6.4):
            p = [
                (r * math.cos(math.radians(t)), r * math.sin(math.radians(t)))
                for t in range(-56, 9, 8)
            ]
            trait(trace(*p, ferme=False), "#FFFFFF", 0.62)

    # 1.10 -- Frise et drapeau -------------------------------------------------

    def frise():
        """Toile de Jouy : camaïeu garance sur écru, ballons et guirlandes."""
        remplir(rect(-1, 92.9, 102, 8), "#FFF8EA")
        rouge, rose = "#B8263E", "#E28E96"
        for k in range(6):
            x = 100 / 6 * k + 50 / 6
            # Ballon
            ovale(x, 95.8, 1.9, 1.95, rose)
            for r in (0.65, 1.35):
                trait(
                    trace((x, 93.85), (x - r * 1.4, 95.8, x, 97.7), ferme=False),
                    rouge,
                    0.2,
                )
                trait(
                    trace((x, 93.85), (x + r * 1.4, 95.8, x, 97.7), ferme=False),
                    rouge,
                    0.2,
                )
            cadre = QPainterPath()
            cadre.addEllipse(QPointF(x, 95.8), 1.9, 1.95)
            trait(cadre, rouge, 0.34)
            ligne(x - 1.9, 95.8, x + 1.9, 95.8, rouge, 0.34)
            for s in (-1, 1):
                ligne(x + 1.0 * s, 97.4, x + 0.5 * s, 98.6, rouge, 0.2)
            remplir(
                trace(
                    (x - 0.7, 98.5), (x + 0.7, 98.5), (x + 0.5, 99.4), (x - 0.5, 99.4)
                ),
                rouge,
            )
            # Guirlande jusqu'au ballon suivant
            for s in (-1, 1):
                a, b = x + 2.6 * s, x + 50 / 6 * s
                trait(
                    trace((a, 94.6), ((a + b) / 2, 98.6, b, 97.6), ferme=False),
                    rouge,
                    0.3,
                )
                for j in range(5):
                    t = (j + 0.5) / 5
                    px, py = (1 - t) ** 2 * a + 2 * t * (1 - t) * (
                        a + b
                    ) / 2 + t * t * b, (1 - t) ** 2 * 94.6 + 2 * t * (
                        1 - t
                    ) * 98.6 + t * t * 97.6
                    for d in (-1, 1):
                        plume(
                            px,
                            py,
                            90 - 90 * s + (40 * s * (1 - t)) + 52 * d,
                            1.5,
                            0.42,
                            rouge if d < 0 else rose,
                        )
            m = x + 50 / 6
            corolle(m, 96.9, 1.7, 6, 0, rouge, rose, 0.6)
            ovale(m, 96.9, 0.5, 0.5, "#FFF8EA")
        ligne(-1, 92.9, 101, 92.9, "#B8263E", 0.7)

    def drapeau():
        """Bleu, blanc, rouge."""
        l, h = 18.9, 12.6
        with cadre_drapeau(l, h):
            for k, c in enumerate(("#002654", "#FFFFFF", "#CE1126")):
                painter.fillRect(QRectF(k * l / 3, 0, l / 3 + 0.05, h), QColor(c))

    # 1.11 -- Composition ------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        montagnes()
        campagne()
        ocean()
        tour_eiffel(33.2, 58.6, 9.8)
        with repere(14.8, 67.6, 0.98):
            mont_saint_michel()
        with repere(85.9, 76.0, 0.88):
            chambord()
        parc()
        village(31.0, 75.6, 0.66)
        volee(((28.0, 40.6, 0.8), (31.6, 38.6, 0.6), (25.6, 44.0, 0.55)), "#5E7EA8")
        lavande()
        premier_plan()
        with repere(56.0, 24.0):
            globe()
        with repere(56.0, 64.6):
            cordages(((-4.6, -16.0, -11.0, 0.6), (4.6, -16.0, 11.0, 0.6)), 0.3)
            cordages(((-6.6, -16.0, -16.8, 0.4), (6.6, -16.0, 16.8, 0.4)))
            with repere(13.9, 0.0, 0.92):
                coq()
            with repere(1.7, -0.4, 0.98):
                mouton()
            with repere(-10.6, 0.4, 1.06):
                canard()
        with repere(56.0, 24.0):
            galerie()
        with repere(56.0, 64.6):
            nacelle()
            guirlande()
            plaque()
            with repere(1.7, 0.4, 0.98):
                sabots()
            with repere(-10.6, 0.4, 1.06):
                aile_canard()
        with repere(76.6, 45.2, 1.0, -8):
            chant()
        assombrir_bords("#3E2E6E", 45)
        frise()
        drapeau()
    finally:
        painter.restore()
