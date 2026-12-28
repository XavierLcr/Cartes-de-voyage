################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.153 – Maroc                                                              #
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


def draw_morocco_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    Sur la route de l'Atlas, des chèvres sont montées dans un arganier pour en croquer les
    fruits : elles recrachent ensuite les noyaux en ruminant, et ressèment ainsi l'arbre.
    Derrière, le ksar en terre d'Aït-ben-Haddou se dresse au bord de l'oued, au pied des
    sommets enneigés. À droite, un « guerrab », porteur d'eau de Marrakech, fait sonner sa
    clochette entre ses tasses de cuivre ; le thé à la menthe attend sur un tapis berbère.
    La frise est un zellige aux étoiles à huit branches.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (52, 17)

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

    def rocher(x, y, rx, ry, clair, moyen, sombre, alea):
        """Bloc de pierre : arêtes irrégulières, facettes, fissures et grain."""
        n = 11
        pts = []
        for i in range(n):
            a = i * 2 * math.pi / n + alea.uniform(-0.16, 0.16)
            k = alea.uniform(0.86, 1.08)
            pts.append(
                (
                    x + rx * k * math.cos(a),
                    y
                    + ry * k * (math.sin(a) if math.sin(a) < 0 else 0.8 * math.sin(a)),
                )
            )
        bloc = trace(*pts)
        ux = vers_soleil(x, y)[0]
        remplir(
            bloc,
            degrade(
                x + ux * rx,
                y - ry,
                x - ux * rx * 0.6,
                y + ry * 0.8,
                moyen,
                mix(moyen, sombre, 0.55),
                sombre,
            ),
        )
        with decoupe(bloc):
            cx, cy = x + rx * 0.12 * ux, y - ry * 0.12
            for i in range(n):
                (xa, ya), (xb, yb) = pts[i], pts[(i + 1) % n]
                v = ((xa + xb) / 2 - x) / rx * ux - ((ya + yb) / 2 - y) / ry * 0.9
                if v > 0.35:
                    remplir(
                        trace(
                            (xa, ya),
                            (xb, yb),
                            (cx + (xb - cx) * 0.42, cy + (yb - cy) * 0.42),
                            (cx + (xa - cx) * 0.5, cy + (ya - cy) * 0.5),
                        ),
                        rgba(
                            clair, 130 + 90 * min(1, v - 0.35) + alea.uniform(-25, 25)
                        ),
                    )
                elif v < -0.4:
                    remplir(trace((xa, ya), (xb, yb), (cx, cy)), rgba(sombre, 80))
            for _ in range(nombre(rx * ry * 1.6)):
                ovale(
                    x + alea.uniform(-rx, rx),
                    y + alea.uniform(-ry, ry),
                    alea.uniform(0.06, 0.2),
                    alea.uniform(0.05, 0.13),
                    rgba(alea.choice((clair, sombre)), 120),
                )
            for _ in range(2):
                i = alea.randrange(n)
                trait(
                    trace(
                        *zigzag(
                            *pts[i],
                            x + alea.uniform(-0.4, 0.4) * rx,
                            y + alea.uniform(-0.2, 0.5) * ry,
                            5,
                            0.08 * rx,
                            alea
                        ),
                        ferme=False
                    ),
                    rgba(sombre, 190),
                    0.12,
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

    # 1.2 -- Ciel et Haut Atlas ------------------------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 60),
            degrade(0, 0, 0, 52, "#1E6EC2", "#5EB2E2", "#C2E8E2", "#FFE8BE", "#FFC896"),
        )
        x, y = SOLEIL
        halo(x, y, 40, 32, "#FFF2BE", 210)
        rayons(x, y, 24, 88, "#FFFFFF", 44)
        halo(x, y, 13, 13, "#FFFBD6", 240)
        ovale(x, y, 5.4, 5.4, radial(x, y, 5.4, "#FFFFFF", "#FFFBD2", "#FFD86E"))
        for px, py, l, h, c in (
            (74, 8, 17, 1.1, "#FFFFFF"),
            (92, 16, 12, 0.9, "#FFF6E8"),
            (38, 6, 10, 0.8, "#FFFFFF"),
        ):
            remplir(
                trace(
                    (px - l, py),
                    (px - 0.4 * l, py - 1.6 * h, px + 0.3 * l, py - 1.1 * h),
                    (px + 0.8 * l, py - 0.9 * h, px + l, py),
                    (px + 0.2 * l, py + 0.7 * h, px - l, py),
                ),
                rgba(c, 190),
            )

    def atlas():
        alea = random.Random(4167)
        montagne(
            [
                (-6, 40),
                (6, 31),
                (14, 35),
                (24, 27.4),
                (34, 34.6),
                (44, 28.8),
                (53, 35.4),
                (63, 24.6),
                (72, 31.4),
                (81, 21.6),
                (90, 29.6),
                (98, 25.0),
                (108, 35),
            ],
            60,
            "#D2B2C2",
            "#8E7EB2",
            alea,
            ("#FFFFFF", "#C2D2F2"),
            34.0,
            1.0,
        )
        brume(45, 14, "#FFE2BE", 190)
        remplir(
            trace(
                (-2, 64),
                (-2, 47.4),
                (18, 44.0, 36, 48.0),
                (60, 50.6, 80, 46.0),
                (92, 44.6, 103, 47.0),
                (103, 64),
            ),
            degrade(0, 44, 0, 62, "#E2A07E", "#C27A5E"),
        )

    # 1.3 -- Ksar d'Aït-ben-Haddou ---------------------------------------------

    def tour(x, y, l, h, alea, decor=True):
        """Tour de pisé, plus étroite au sommet, à merlons et losanges de brique crue."""
        clair, terre, ombre, nuit = "#FFCE9A", "#E2946A", "#B2604E", "#6E3240"
        corps = trace(
            (x - 0.54 * l, y),
            (x - 0.44 * l, y - h),
            (x + 0.44 * l, y - h),
            (x + 0.54 * l, y),
        )
        remplir(corps, degrade(x - 0.5 * l, 0, x + 0.5 * l, 0, clair, terre, ombre))
        for s in (-1, 1):
            remplir(
                trace(
                    (x + 0.44 * l * s, y - h + 0.1),
                    (x + 0.44 * l * s, y - h - 0.9),
                    (x + 0.26 * l * s, y - h + 0.1),
                ),
                clair if s < 0 else ombre,
            )
        n = max(2, int(l / 0.9))
        for k in range(n):
            remplir(
                rect(x - 0.4 * l + 0.8 * l * k / n, y - h - 0.5, 0.42 * l / n, 0.6),
                terre,
            )
        if decor:
            m = max(2, int(l / 1.1))
            for j in range(2):
                for k in range(m):
                    px = x - 0.36 * l + 0.72 * l * (k + 0.5) / m
                    py = y - h + 1.0 + 1.25 * j
                    remplir(
                        trace(
                            (px - 0.34, py),
                            (px, py - 0.42),
                            (px + 0.34, py),
                            (px, py + 0.42),
                        ),
                        nuit,
                    )
            ligne(
                x - 0.43 * l,
                y - h + 2.9,
                x + 0.43 * l,
                y - h + 2.9,
                rgba(nuit, 150),
                0.2,
            )
        for j in range(max(1, int((h - 3.4) / 2.6))):
            for k in (-0.2, 0.2):
                if alea.random() < 0.82:
                    remplir(
                        rect(x + k * l - 0.3, y - h + 3.8 + 2.6 * j, 0.6, 1.05), nuit
                    )

    def ksar():
        alea = random.Random(1062)
        butte = trace(
            (40, 62),
            (45, 54, 52, 48.6),
            (60, 42.0, 70, 36.6),
            (76, 34.4, 82, 36.4),
            (92, 41.6, 103, 47.4),
            (103, 62),
        )
        remplir(butte, degrade(0, 35, 0, 62, "#F2BE92", "#D88E6A", "#B2604E"))
        tour(75.6, 37.4, 4.4, 6.6, alea)
        tour(79.6, 37.4, 2.6, 4.2, alea, False)
        ligne(66, 39.8, 88, 40.2, "#E29E76", 1.4)
        rangs = (
            (
                45.4,
                5.6,
                (
                    (63, 4.4),
                    (68, 5.2),
                    (73.6, 5.8),
                    (79.4, 5.2),
                    (85, 5.0),
                    (90.6, 5.4),
                ),
            ),
            (
                51.6,
                6.6,
                (
                    (56.4, 5.0),
                    (62, 5.8),
                    (68.4, 5.8),
                    (75, 6.4),
                    (82, 6.0),
                    (88.6, 6.2),
                    (95.6, 6.2),
                    (102, 6),
                ),
            ),
            (
                58.6,
                8.0,
                (
                    (49.6, 5.6),
                    (56, 6.4),
                    (63, 6.6),
                    (70.4, 6.8),
                    (78, 6.8),
                    (86, 7.0),
                    (94, 7.2),
                    (101.4, 6.6),
                ),
            ),
        )
        for y, h, tours in rangs:
            for x, l in tours:
                q = h * alea.uniform(0.82, 1.42)
                remplir(
                    rect(x - 0.8 * l, y - 0.6 * h, 1.7 * l, 0.62 * h),
                    degrade(
                        x - 0.8 * l, 0, x + 0.9 * l, 0, "#F2B68A", "#D8845E", "#B2604E"
                    ),
                )
                tour(x, y, 0.82 * l, q, alea, q > 0.9 * h)
        remplir(
            trace((69.2, 58.8), (69.2, 54.8), (71.0, 52.8, 72.8, 54.8), (72.8, 58.8)),
            "#6E3240",
        )
        for x in (42, 46, 51, 60, 66, 76, 83, 90, 97):
            feuillu(x, 58.8, 2.6, 1.6, "#2E6E4E", "#5EA25A", "#C2D86E", alea, 0.6)
        for x, h, e, g in (
            (47.4, 8.4, 0.42, 1),
            (52.4, 10, 0.48, 2),
            (81.4, 9.4, 0.46, 3),
            (90.4, 11, 0.52, 4),
            (98.0, 8.6, 0.44, 5),
        ):
            palmier(
                x,
                59.4,
                x + 0.6,
                59.4 - h,
                e,
                g,
                ("#1E5E4A", "#3E8E52", "#A8CE62"),
                ("#6E4232", "#C28E62"),
                "#E8C878",
                "#C2622E",
            )

    def oued():
        alea = random.Random(9)
        remplir(
            trace(
                (-2, 101),
                (-2, 58.6),
                (30, 58.0, 60, 59.0),
                (84, 59.4, 103, 58.4),
                (103, 101),
            ),
            degrade(0, 58, 0, 94, "#F2C28E", "#E2A06E", "#C27252", "#8E4642"),
        )
        remplir(
            trace(
                (-2, 63.0),
                (24, 60.0, 52, 61.2),
                (80, 62.4, 103, 60.4),
                (103, 64.2),
                (80, 66.4, 54, 65.0),
                (26, 63.8, -2, 67.0),
            ),
            degrade(0, 60, 0, 66, "#8ED2E2", "#4EA2C2", "#7EC2CE"),
        )
        reflets(SOLEIL[0], 60.8, 65.4, ("#FFFFFF", "#FFF2CE"), alea, 16, 8)
        for _ in range(nombre(110)):
            x, y = alea.uniform(0, 100), alea.uniform(67, 93)
            ovale(
                x,
                y,
                alea.uniform(0.3, 1.2),
                alea.uniform(0.12, 0.4),
                rgba(alea.choice(("#FFE6C2", "#8E4642", "#B2604E")), 140),
            )
        herbes(80, (0, 66, 100, 93), 2.2, ("#A8A24E", "#7E8E3E", "#E2CE7E"), alea, 0.3)

    # 1.4 -- Arganier et ses chèvres -------------------------------------------

    def chevre(x, y, e, sens, tons, angle=0.0, graine=1):
        """Tons : clair, moyen, sombre, tache."""
        clair, moyen, sombre, tache = tons
        alea = random.Random(graine)
        with repere(x, y, e, angle, sens):
            for pts in (
                [(-4.6, -6.4), (-5.8, -3.6), (-4.6, -1.8), (-4.2, 0.2)],
                [(4.2, -6.4), (5.6, -3.8), (4.6, -1.8), (5.2, 0.2)],
            ):
                remplir(ruban(lisser(pts, 6), (1.2, 0.7, 0.44, 0.5)), sombre)
            remplir(
                trace(
                    (-6.8, -9.6), (-8.8, -11.4, -8.6, -12.4), (-7.0, -12.0, -5.8, -10.2)
                ),
                moyen,
            )
            corps = trace(
                (-7.0, -7.6),
                (-7.0, -10.6, -3.4, -10.6),
                (1, -10.0, 3.6, -11.0),
                (5.2, -12.8, 5.8, -14.8),
                (6.6, -16.8, 8.4, -16.4),
                (10.6, -15.4, 12.4, -12.6),
                (12.8, -11.4, 11.6, -11.0),
                (10.0, -10.9, 9.0, -11.7),
                (8.6, -9.0, 6.6, -6.6),
                (2, -4.2, -3.4, -4.8),
                (-6.8, -5.2, -7.0, -7.6),
            )
            remplir(corps, degrade(0, -16, 0, -4, clair, moyen, sombre))
            with decoupe(corps):
                if tache:
                    remplir(
                        trace(
                            (-3.4, -12),
                            (-4.6, -7, -1.6, -3.6),
                            (2.6, -3.6),
                            (3.6, -8, 2.0, -12),
                        ),
                        tache,
                    )
                    remplir(
                        trace((9.6, -17), (10.4, -14, 13.4, -11.0), (13.6, -14)), tache
                    )
                for _ in range(nombre(34)):
                    px, py = alea.uniform(-6.6, 7), alea.uniform(-11.6, -5)
                    courbe(
                        px,
                        py,
                        px - 0.2,
                        py + 0.7,
                        px - 0.5,
                        py + 1.4,
                        rgba(alea.choice((clair, sombre)), 130),
                        0.18,
                    )
            for pts in (
                [(-5.4, -6.8), (-6.8, -3.8), (-5.6, -2.0), (-5.9, 0.2)],
                [(5.2, -7.0), (5.0, -4.0), (4.0, -2.0), (4.0, 0.2)],
            ):
                remplir(
                    ruban(lisser(pts, 6), (1.6, 0.8, 0.48, 0.5)),
                    degrade(0, pts[0][1], 0, 0, rgba(sombre, 0), sombre, sombre),
                )
                remplir(rect(pts[3][0] - 0.56, -0.3, 1.12, 0.7), "#2A1A22")
            for d, c in ((-0.5, mix("#C2AE92", "#2A1A22", 0.4)), (0.3, "#E2CEA8")):
                remplir(
                    ruban(
                        lisser(
                            [
                                (7.6 + d, -15.8),
                                (6.6 + d, -18.8),
                                (4.0 + d, -20.2),
                                (2.0 + d, -19.2),
                            ],
                            6,
                        ),
                        (0.62, 0.52, 0.36, 0.1),
                    ),
                    c,
                )
            remplir(
                trace((6.6, -15.4), (4.0, -15.2, 3.2, -13.0), (5.0, -12.4, 7.0, -14.2)),
                degrade(3, 0, 7, 0, sombre, moyen),
            )
            remplir(
                trace((9.4, -11.6), (9.4, -9.4, 8.6, -8.2), (10.8, -9.2, 10.8, -11.2)),
                sombre,
            )
            ovale(9.0, -14.6, 0.52, 0.46, "#FFD25E")
            ligne(8.7, -14.6, 9.3, -14.6, "#1A0E14", 0.26)
            ovale(12.0, -12.0, 0.2, 0.24, "#1A0E14")
            courbe(11.9, -11.4, 11.2, -11.3, 10.6, -11.7, "#1A0E14", 0.16)

    def arganier():
        alea = random.Random(200)
        tons = ("#2E5E3E", "#5E8E42", "#C2CE62")
        for x, y, rx, ry in (
            (6, 44, 8, 5),
            (17, 31, 9, 5),
            (29, 27, 9, 5),
            (39, 36, 8, 5),
            (43, 47, 6, 4),
            (24, 40, 10, 6),
            (3, 34, 7, 5),
            (12, 25.4, 7, 4),
            (34, 51, 6, 3.4),
            (12, 54, 6, 3),
        ):
            feuillu(
                x,
                y,
                rx,
                ry,
                mix(tons[0], "#1E2E3E", 0.3),
                mix(tons[1], "#1E3E3E", 0.3),
                mix(tons[2], "#3E6E3E", 0.3),
                alea,
                0.7,
            )
        halo(23, 90.6, 20, 2.0, "#5E2A32", 220)
        bois = ("#4E2E32", "#8E6256", "#E2B28E")
        branche(
            [(28.4, 91.2), (25.8, 84), (25.6, 77), (23.0, 66)],
            (3.4, 2.6, 2.2, 2.0),
            *bois,
            2
        )
        branche(
            [(19.4, 91.6), (21.6, 82), (20.4, 74), (22.2, 65)],
            (5.4, 4.0, 3.5, 3.2),
            *bois,
            1
        )
        for pts, larg, g in (
            ([(21, 68), (13, 62), (7, 56.4), (-2, 55.0)], (2.3, 1.8, 1.4, 0.8), 3),
            ([(22, 68), (20, 56), (15, 45.4), (6, 42.4)], (2.3, 1.7, 1.3, 0.6), 4),
            ([(22.6, 68), (26, 54), (27.6, 42), (26.8, 31.4)], (2.3, 1.7, 1.3, 0.6), 5),
            (
                [(23, 68), (31, 59.4), (37.4, 55.4), (46.4, 55.6)],
                (2.3, 1.8, 1.3, 0.6),
                6,
            ),
            ([(26, 50), (32, 43.6), (38, 41.2), (44, 41.4)], (1.3, 1.1, 0.9, 0.5), 7),
            ([(24.6, 38), (17, 33), (10, 31.4)], (0.9, 0.7, 0.4), 8),
        ):
            branche(pts, larg, *bois, g)
        for px, py, r in (
            (15.4, 91.6, 2.4),
            (21, 92.6, 2.8),
            (26.6, 92.2, 2.2),
            (31, 91.8, 1.8),
        ):  # pierres au pied
            rocher(px, py, r, 0.6 * r, "#FFDCB2", "#C28A6E", "#7E3E42", alea)
        blanc = ("#FFFFFF", "#F2E6DA", "#A88E92", "#8E4E36")
        noir = ("#6E5E72", "#2E2432", "#1A121E", None)
        roux = ("#F2B27E", "#C2703E", "#6E3428", "#FFF2E2")
        fauve = ("#FFE2B2", "#D8A26E", "#8E5E42", None)
        chevre(11.4, 56.6, 0.76, -1, blanc, 4, 1)
        chevre(14.0, 42.6, 0.72, -1, noir, -6, 2)
        chevre(38.4, 54.4, 0.80, 1, roux, 0, 3)
        chevre(37.4, 40.6, 0.70, 1, fauve, 2, 4)
        chevre(28.0, 31.4, 0.72, 1, noir[:3] + ("#FFF2E2",), -4, 5)
        for x, y, rx, ry in (
            (1.0, 53.4, 3.4, 2.2),
            (27.4, 34.6, 4.6, 2.4),
            (24.6, 47.4, 4.4, 2.6),
            (31.6, 57.4, 3.4, 1.8),
            (20.4, 57.4, 3.6, 2.0),
            (2.4, 37.6, 3.6, 2.0),
            (45.6, 58.4, 3.0, 1.6),
            (3.4, 60.4, 3.6, 1.8),
        ):
            feuillu(x, y, rx, ry, *tons, alea, 0.7)
            for _ in range(3):  # fruits de l'arganier
                px, py = (
                    x + alea.uniform(-0.7, 0.7) * rx,
                    y + alea.uniform(-0.6, 0.7) * ry,
                )
                ovale(px, py, 0.52, 0.66, "#FFD23E")
                ovale(px - 0.14, py - 0.2, 0.18, 0.2, "#FFFBD2")

    # 1.5 -- Guerrab et thé à la menthe ----------------------------------------

    def guerrab(x, y, e):
        peau, clair, sombre = "#A8623E", "#E2A272", "#5E2E2E"
        rouge, feu, vin, cuivre = "#D8202E", "#FF5E4E", "#8E0E2E", "#FFC24E"
        alea = random.Random(1071)

        def bras(pts, larg):
            m = ruban(lisser(pts, 8), larg)
            m.addEllipse(QPointF(*pts[0]), larg[0], larg[0])
            m.setFillRule(Qt.FillRule.WindingFill)
            remplir(
                m,
                degrade(
                    min(p[0] for p in pts) - 1,
                    0,
                    max(p[0] for p in pts) + 1,
                    0,
                    feu,
                    rouge,
                    vin,
                ),
            )
            for i in (0.62, 0.78):
                axe = lisser(pts, 8)
                k = int(i * len(axe))
                ovale(*axe[k], 0.5, 0.5, cuivre)
            ovale(*pts[-1], 1.15, 1.1, peau)

        with repere(x, y, e):
            halo(0, 0.6, 12, 1.5, "#4E1E2E", 230)
            for px, s in ((-2.6, -1), (2.6, 1)):
                remplir(
                    trace(
                        (px - 1.4, -9), (px - 1.1, -1), (px + 1.2, -1), (px + 1.6, -9)
                    ),
                    degrade(px - 1.4, 0, px + 1.6, 0, "#FFFFFF", "#D2BED2"),
                )
                remplir(
                    trace(
                        (px - 1.3, -1.4),
                        (px - 1.6, 0.6),
                        (px + 1.0 * s + 1.8, 0.7),
                        (px + 1.6 * s + 1.6, -0.4),
                        (px + 1.3, -1.6),
                    ),
                    "#FFD23E",
                )
            tunique = trace(
                (-4.4, -28.6),
                (-6.2, -18, -7.0, -7.4),
                (0, -5.6, 7.0, -7.4),
                (6.2, -18, 4.4, -28.6),
                (0, -31.0, -4.4, -28.6),
            )
            remplir(tunique, degrade(-7, 0, 7, 0, feu, rouge, vin))
            with decoupe(tunique):
                for k in range(13):
                    px = -6.6 + 1.1 * k
                    corolle(
                        px,
                        -9.0 + 0.9 * math.sin(math.pi * k / 12),
                        0.62,
                        5,
                        12 * k,
                        cuivre,
                        "#2E9E6E",
                        0.5,
                    )
                courbe(-8, -10.4, 0, -8.6, 8, -10.4, cuivre, 0.3)
                for k in range(-2, 3):
                    courbe(1.4 * k, -27, 1.8 * k, -18, 2.6 * k, -6, rgba(vin, 130), 0.3)
            # Outre de peau de chèvre
            outre = trace(
                (4.0, -24.6),
                (9.4, -23.4, 10.4, -16.4),
                (10.8, -10.0, 6.6, -8.8),
                (3.4, -9.6, 3.6, -16),
                (3.4, -21, 4.0, -24.6),
            )
            remplir(outre, degrade(3, 0, 10, 0, "#5E4246", "#3E2430", "#22121E"))
            for _ in range(nombre(50)):
                px, py = alea.uniform(4.4, 9.8), alea.uniform(-22, -9.6)
                courbe(
                    px,
                    py,
                    px + 0.2,
                    py + 0.6,
                    px - 0.1,
                    py + 1.3,
                    rgba("#A88276", 170),
                    0.18,
                )
            remplir(
                trace((3.8, -16.6), (0.6, -15.8), (0.4, -14.6), (4.0, -14.8)), cuivre
            )
            ligne(-4.6, -28.0, 5.6, -20.6, "#6E3A2A", 1.0)
            ligne(4.6, -28.0, -5.2, -19.4, "#6E3A2A", 1.0)
            for k in range(8):  # pièces cousues
                t = k / 7
                ovale(-4.6 + 10.2 * t, -28.0 + 7.4 * t, 0.42, 0.42, cuivre)
                ovale(4.6 - 9.8 * t, -28.0 + 8.6 * t, 0.42, 0.42, cuivre)
            for px, py in (
                (-4.4, -17.6),
                (-2.2, -16.2),
                (0.2, -17.4),
                (-3.4, -13.6),
                (-0.8, -12.8),
            ):  # tasses de cuivre
                ligne(px, py - 2.4, px, py - 0.8, "#6E3A2A", 0.2)
                remplir(
                    trace(
                        (px - 1.2, py - 0.9),
                        (px - 1.0, py + 1.1, px, py + 1.2),
                        (px + 1.0, py + 1.1, px + 1.2, py - 0.9),
                    ),
                    degrade(px - 1.2, 0, px + 1.2, 0, "#FFF2B2", cuivre, "#A85E22"),
                )
                ovale(px, py - 0.9, 1.2, 0.36, "#FFF6CE")
            bras(
                [(-4.0, -27.6), (-9.0, -26.6), (-11.0, -30.4), (-11.4, -35.0)],
                (1.9, 1.7, 1.4, 1.1),
            )
            bras(
                [(4.0, -27.6), (7.6, -22.4), (5.4, -17.6), (1.4, -15.8)],
                (1.9, 1.7, 1.4, 1.1),
            )
            # Clochette
            with repere(-11.6, -36.4, 1, 14):
                ligne(0, 0, 0, -1.4, "#6E3A2A", 0.6)
                remplir(
                    trace(
                        (-0.7, -1.2),
                        (-0.9, -3.6, -2.0, -5.2),
                        (2.0, -5.2),
                        (0.9, -3.6, 0.7, -1.2),
                    ),
                    degrade(-2, 0, 2, 0, "#FFF2B2", cuivre, "#A85E22"),
                )
                ovale(0, -5.2, 2.0, 0.5, "#FFF6CE")
                ovale(0.3, -5.8, 0.5, 0.5, "#A85E22")
                for a in (-150, -118, -62, -30):
                    r = math.radians(a)
                    ligne(
                        3.2 * math.cos(r),
                        -5 + 3.2 * math.sin(r),
                        4.8 * math.cos(r),
                        -5 + 4.8 * math.sin(r),
                        "#FFFFFF",
                        0.3,
                    )
            # Tête et grand chapeau à pompons
            remplir(rect(-1.4, -32.0, 2.8, 2.8), sombre)
            ovale(0, -34.4, 3.0, 3.5, degrade(-3, 0, 3, 0, clair, peau, sombre))
            for px in (-1.2, 1.0):
                ovale(px, -34.8, 0.6, 0.46, "#FFFFFF")
                ovale(px - 0.1, -34.8, 0.32, 0.38, "#1A0E14")
                courbe(px - 0.7, -35.8, px, -36.2, px + 0.7, -35.7, "#3E2028", 0.32)
            remplir(trace((-0.2, -34.6), (-0.7, -33.3), (0.5, -33.3)), sombre)
            remplir(
                trace(
                    (-2.5, -33.0),
                    (-1.4, -33.6, 0, -33.0),
                    (1.4, -33.6, 2.5, -33.0),
                    (2.4, -30.4, 0, -30.2),
                    (-2.4, -30.4, -2.5, -33.0),
                ),
                "#F2ECEA",
            )
            remplir(
                trace((-1.1, -32.4), (0, -31.8, 1.1, -32.4), (0, -31.3, -1.1, -32.4)),
                "#B23E3E",
            )
            for s in (-1, 1):
                ligne(2.8 * s, -35.6, 2.0 * s, -31.0, "#2E9E6E", 0.2)
            painter.translate(0, -1.5)
            chapeau = trace(
                (-9.4, -36.0),
                (-5.0, -38.0, -2.4, -42.4),
                (0, -46.0),
                (2.4, -42.4),
                (5.0, -38.0, 9.4, -36.0),
                (0, -35.2, -9.4, -36.0),
            )
            remplir(chapeau, degrade(-9, 0, 9, 0, feu, rouge, vin))
            with decoupe(chapeau):
                for y1, c in (
                    (-37.2, cuivre),
                    (-38.8, "#2E9E6E"),
                    (-40.4, "#FFFFFF"),
                    (-42.0, "#2E6EC2"),
                ):
                    trait(
                        trace(
                            *lisser(
                                [(-9 + 1.2 * k, y1 + 0.8 * (k % 2)) for k in range(16)],
                                1,
                            ),
                            ferme=False
                        ),
                        c,
                        0.46,
                    )
            for k in range(13):
                t = k / 12
                px = -9.2 + 18.4 * t
                py = -35.9 + 0.4 * math.sin(math.pi * t)
                pend = 1.3 if abs(px) > 3.6 else 0.3
                ligne(px, py, px, py + pend, "#FFFFFF", 0.18)
                ovale(
                    px,
                    py + pend + 0.2,
                    0.55,
                    0.55,
                    ("#FFD23E", "#2E9E6E", "#2E6EC2", "#FF5EA2")[k % 4],
                )
            ovale(0, -46.2, 0.95, 0.95, "#FFD23E")

    def tapis_et_the():
        tapis = trace((43.0, 86.0), (68.4, 84.0), (74.0, 92.2), (43.6, 93.6))
        remplir(tapis, degrade(43, 0, 74, 0, "#E23E3E", "#B21E3E"))
        with decoupe(tapis):
            for k in range(9):
                x = 44.6 + 3.6 * k
                y = 88.9 - 0.10 * (k - 4)
                for r, c in ((2.2, "#FFD27E"), (1.5, "#2E3E7E"), (0.8, "#FF8E4E")):
                    remplir(
                        trace(
                            (x - r, y), (x, y - 1.2 * r), (x + r, y), (x, y + 1.2 * r)
                        ),
                        c,
                    )
            trait(tapis, "#FFE9C2", 1.0)
            trait(tapis, "#2E3E7E", 0.4)
        for k in range(15):
            ligne(
                43.0 + 0.04 * k,
                86.2 + 0.5 * k,
                42.0 + 0.04 * k,
                86.4 + 0.5 * k,
                "#FFE9C2",
                0.2,
            )
        ovale(57.4, 87.4, 8.0, 2.4, rgba("#4E0E2E", 150))
        ovale(
            57.4, 86.6, 7.8, 2.3, degrade(50, 0, 65, 0, "#FFF6CE", "#F2B23E", "#A8621E")
        )
        ovale(57.4, 86.3, 6.6, 1.8, degrade(50, 0, 65, 0, "#FFE28E", "#D8922E"))
        with repere(56.0, 86.0, 0.94):  # théière d'argent
            remplir(
                trace(
                    (3.2, -3.8),
                    (6.0, -4.6, 6.6, -8.4),
                    (7.8, -8.4),
                    (7.2, -3.2, 3.0, -1.6),
                ),
                degrade(3, 0, 8, 0, "#D8E2EE", "#7E8EB2"),
            )
            trait(
                trace(
                    (-3.0, -6.8),
                    (-7.0, -7.6, -6.2, -3.8),
                    (-5.4, -1.8, -3.0, -2.4),
                    ferme=False,
                ),
                "#8E9EBE",
                0.8,
            )
            corps = trace(
                (-2.2, 0.2),
                (-4.8, -2.4, -3.2, -5.6),
                (-1.6, -7.2, -1.6, -8.0),
                (1.6, -8.0),
                (1.6, -7.2, 3.2, -5.6),
                (4.8, -2.4, 2.2, 0.2),
            )
            remplir(corps, degrade(-4, 0, 4, 0, "#FFFFFF", "#C2CEE2", "#6E7EA8"))
            for k in range(5):
                corolle(-2.4 + 1.2 * k, -3.0, 0.5, 6, 0, "#6E7EA8", "#FFFFFF", 0.4)
            remplir(
                trace((-1.8, -8.0), (-1.4, -10.4, 0, -11.4), (1.4, -10.4, 1.8, -8.0)),
                degrade(-1.8, 0, 1.8, 0, "#FFFFFF", "#8E9EBE"),
            )
            ovale(0, -11.8, 0.55, 0.62, "#C2CEE2")
        for x, c in ((50.8, "#2E9E6E"), (63.4, "#D8283E")):  # verres et menthe
            remplir(
                trace(
                    (x - 1.2, 83.0), (x - 0.9, 86.8), (x + 0.9, 86.8), (x + 1.2, 83.0)
                ),
                degrade(0, 83, 0, 87, "#FFE28E", "#E29A2E"),
            )
            for k in range(3):
                ovale(x - 0.7 + 0.7 * k, 85.0, 0.26, 0.3, c)
            ligne(x - 1.15, 83.8, x + 1.15, 83.8, "#FFFFFF", 0.24)
            for a in (-130, -90, -50):
                feuille(x, 83.4, a, 2.4, 0.75, "#2E9E52", "#C2F28E")

    def frise():
        """Zellige : étoiles à huit branches et croix."""
        painter.fillRect(QRectF(0, 93.2, 100, 6.8), QColor("#FFFFFF"))
        tons = ("#12568E", "#12826E", "#E2A21E", "#B2283E")
        with decoupe(rect(0, 93.2, 100, 6.8)):
            for k in range(17):
                x = 6.1 * k + 1.2
                c = tons[k % 4]
                remplir(etoile(x, 96.6, 3.02, 0.765, 8, 22.5), c)
                remplir(etoile(x, 96.6, 2.2, 0.765, 8, 22.5), "#FFFFFF")
                remplir(etoile(x, 96.6, 1.85, 0.6, 8, 22.5), tons[(k + 1) % 4])
                remplir(etoile(x, 96.6, 0.95, 0.765, 8, 22.5), "#FFF2C2")
                xm = x + 3.05
                for s in (-1, 1):
                    remplir(
                        trace(
                            (xm - 1.4, 96.6 + 3.4 * s),
                            (xm, 96.6 + 1.1 * s),
                            (xm + 1.4, 96.6 + 3.4 * s),
                        ),
                        tons[(k + 2) % 4],
                    )
                remplir(
                    trace((xm - 0.42, 96.6), (xm, 95.9), (xm + 0.42, 96.6), (xm, 97.3)),
                    "#12568E",
                )
        for y in (93.2, 99.5):
            painter.fillRect(QRectF(0, y, 100, 0.5), QColor("#0E3A62"))

    def drapeau():
        """Sceau de Salomon vert, tracé en ligne continue."""
        l, h = 22.5, 15.0
        with cadre_drapeau(l, h):
            painter.fillRect(QRectF(0, 0, l, h), QColor("#C1272D"))
            r = 0.236 * h
            sommets = [
                (
                    l / 2 + r * math.sin(math.tau * 2 * k / 5),
                    0.505 * h - r * math.cos(math.tau * 2 * k / 5),
                )
                for k in range(5)
            ]
            trait(trace(*sommets), "#006233", 0.036 * h)

    # 1.6 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        atlas()
        ksar()
        oued()
        volee([(60, 12, 0.8), (64.4, 10, 0.6), (56.6, 24.6, 0.6)], "#5E3E5E")
        arganier()
        guerrab(82.6, 90.6, 0.98)
        tapis_et_the()
        assombrir_bords("#3E1636", 100)
        frise()
        drapeau()
    finally:
        painter.restore()
