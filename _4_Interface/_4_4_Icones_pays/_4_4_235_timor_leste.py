################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.235 – Timor-Leste                                                        #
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


def draw_timor_leste_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    La légende de Lafaek Diak, « le bon crocodile » : pour remercier l'enfant qui l'avait
    sauvé, le vieux crocodile l'emmena voir la mer, puis devint l'île de Timor. Ses écailles
    forment les montagnes ; sur son dos poussent les caféiers, les cocotiers et les uma
    lulik, maisons sacrées de Lospalos, et le Cristo Rei de Dili ouvre les bras sur son
    globe. Sous l'eau, les coraux d'Atauro, parmi les récifs les plus riches du monde.
    La frise reprend un tais tissé.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (30, 33)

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

    def etoiles(n, bas, alea):
        """Ciel étoilé, plus clairsemé vers l'horizon."""
        for _ in range(nombre(n)):
            x, y = alea.uniform(0, 100), bas * alea.random() ** 1.4
            r = alea.uniform(0.07, 0.2) if alea.random() < 0.9 else 0.3
            ovale(
                x,
                y,
                r,
                r,
                rgba(
                    alea.choice(("#FFFFFF", "#FFF1CE", "#CFE3FF")),
                    (1 - 0.75 * y / bas) * alea.uniform(120, 255),
                ),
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

    # 1.2 -- Crépuscule sur la mer de Savu -------------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 60),
            degrade(
                0,
                0,
                0,
                56,
                "#1E1656",
                "#5A2A8E",
                "#B83E8E",
                "#F2707A",
                "#FFB46A",
                "#FFE29A",
            ),
        )
        etoiles(110, 24, random.Random(2002))
        x, y = SOLEIL
        halo(x, y, 54, 34, "#FFD27E", 180)
        rayons(x, y, 24, 90, "#FFF2C2", 32)
        halo(x, y, 18, 18, "#FFF0B2", 235)
        ovale(x, y, 7.0, 7.0, radial(x, y, 7.0, "#FFFFFF", "#FFF8CC", "#FFD86E"))
        for px, py, l, h, c in (
            (52, 10, 17, 1.0, "#E27EB2"),
            (86, 8, 16, 1.0, "#C25EA8"),
            (72, 17, 13, 0.8, "#FF9E92"),
            (10, 25, 12, 0.8, "#FFAE8E"),
            (94, 24, 10, 0.7, "#FFBE92"),
        ):
            remplir(
                trace(
                    (px - l, py),
                    (px - 0.4 * l, py - 1.6 * h, px + 0.3 * l, py - 1.1 * h),
                    (px + 0.8 * l, py - 0.9 * h, px + l, py - 0.1),
                    (px + 0.2 * l, py + 0.7 * h, px - l, py),
                ),
                rgba(c, 165),
            )

    def mer():
        alea = random.Random(3)
        remplir(
            rect(-1, 55, 102, 40),
            degrade(
                0, 55, 0, 92, "#FFC27E", "#D86E8E", "#5E4EA8", "#1E5EA2", "#0E8EA2"
            ),
        )
        reflets(30, 55.6, 68, ("#FFF6C2", "#FFE08E", "#FFB27E"), alea, 150, 1.2)
        vagues(57, 72, ("#FFD2A2", "#8E5EB2", "#FF9E8E"), alea, 170)
        remplir(
            trace((60, 55.2), (68, 52.4, 76, 53.2), (86, 51.2, 103, 53.4), (103, 55.2)),
            "#A84E92",
        )  # Atauro au loin

    # 1.3 -- L'île-crocodile ---------------------------------------------------

    def montagnes():
        """Les écailles du dos sont devenues des montagnes ; au centre, le Ramelau."""
        alea = random.Random(2963)
        montagne(
            [
                (46, 56),
                (51.6, 48.6),
                (55.4, 51.4),
                (61, 42.0),
                (65.0, 47.4),
                (71.4, 35.4),
                (76.4, 44.8),
                (81.6, 40.4),
                (86, 49),
                (90.4, 46.8),
                (96, 57),
            ],
            62,
            "#7EC27E",
            "#1E5E66",
            alea,
            None,
            0,
            0.9,
        )
        with repere(71.4, 35.2, 1):  # Vierge du sommet
            ligne(0, 0.2, 0, -1.6, "#FFFFFF", 0.44)
        for k in range(5):
            halo(56 + 8 * k, 51.4 + 0.8 * math.sin(2 * k), 6, 1.4, "#FFE2D2", 130)

    def crocodile():
        """Tête et corps d'un seul tenant, à fleur d'eau."""
        clair, vert, fonce, nuit = "#D2DE8E", "#7EA85E", "#3E7256", "#1E3E4E"
        alea = random.Random(1515)
        corps = trace(
            (105, 68),
            (105, 60.6),
            (94, 57.6, 82, 56.8),
            (70, 55.6, 60, 57.0),
            (52, 58.2, 46.0, 57.8),
            (42.6, 57.4, 40.8, 54.6),
            (39.4, 52.8, 36.8, 53.4),
            (34.6, 54.2, 34.0, 57.0),
            (28.0, 60.4, 20.4, 61.6),
            (14.0, 62.4, 10.0, 61.4),
            (7.4, 60.2, 5.2, 61.6),
            (2.6, 63.4, 3.0, 66.4),
            (3.6, 69.0, 7.4, 69.4),
            (14.0, 69.8, 20.0, 71.6),
            (28.0, 73.4, 36.0, 73.2),
            (42.0, 73.0, 47.0, 74.6),
            (62, 77.6, 82, 75.6),
            (95, 74.4, 105, 72.6),
        )
        remplir(corps, degrade(40, 52, 44, 77, clair, vert, fonce, nuit))
        with decoupe(corps):
            halo(16, 63.4, 14, 2.4, "#F2F2B2", 170)
            halo(24, 71.8, 20, 2.6, "#FFEFC2", 190)
            halo(62, 60, 26, 3.4, "#C2DE82", 150)
            for j in range(6):  # écailles
                for k in range(28 if detail else 13):
                    pas = 2.3 if detail else 5.0
                    x, y = 43.4 + pas * k + 1.1 * (
                        j % 2
                    ), 61.6 + 2.3 * j + 1.1 * math.sin(0.06 * (43.4 + pas * k))
                    r = 1.02 if detail else 2.0
                    remplir(
                        trace(
                            (x - r, y - 0.6),
                            (x, y - 1.2, x + r, y - 0.6),
                            (x + 0.9 * r, y + 0.7),
                            (x, y + 1.1, x - 0.9 * r, y + 0.7),
                        ),
                        rgba(
                            mix(vert, nuit, 0.12 * j + alea.uniform(-0.05, 0.12)), 200
                        ),
                    )
                    courbe(
                        x - 0.8 * r,
                        y - 0.6,
                        x,
                        y - 1.1,
                        x + 0.8 * r,
                        y - 0.6,
                        rgba(clair, 120),
                        0.18,
                    )
            for _ in range(nombre(80)):  # peau du museau
                x = alea.uniform(5, 42)
                y = alea.uniform(60, 72)
                ovale(
                    x,
                    y,
                    alea.uniform(0.2, 0.52),
                    alea.uniform(0.14, 0.34),
                    rgba(alea.choice((fonce, clair, fonce)), 120),
                )
        # Gueule : longue ligne ondulée et dents
        gueule = [
            (3.4, 66.2),
            (8, 65.4),
            (13, 66.8),
            (18.6, 65.6),
            (25, 67.6),
            (31, 66.4),
            (37.0, 68.0),
            (41.6, 65.6),
        ]
        ligne_g = lisser(gueule, 6)
        trait(trace(*ligne_g, ferme=False), nuit, 0.6)
        for i in range(1, len(ligne_g) - 6, 2):
            x, y = ligne_g[i]
            if i % 4 == 1:
                remplir(
                    trace((x - 0.56, y), (x + 0.56, y), (x + 0.1, y + 1.8)), "#FFFBEA"
                )
            else:
                remplir(
                    trace((x - 0.5, y + 0.1), (x + 0.5, y + 0.1), (x, y - 1.5)),
                    "#FFF2D2",
                )
        # Œil bienveillant, sourcil osseux, narines
        remplir(
            trace(
                (33.4, 57.6),
                (34.4, 52.6, 38.4, 52.6),
                (41.6, 52.8, 42.8, 57.4),
                (38, 60.2, 33.4, 57.6),
            ),
            degrade(34, 52, 42, 60, clair, vert, fonce),
        )
        ovale(37.9, 56.4, 2.5, 2.1, nuit)
        ovale(
            37.9,
            56.4,
            2.15,
            1.85,
            radial(37.6, 57.0, 2.6, "#FFF29E", "#FFB82E", "#C2622A"),
        )
        remplir(
            trace((37.9, 54.7), (38.7, 56.4, 37.9, 58.1), (37.1, 56.4, 37.9, 54.7)),
            "#140E16",
        )
        ovale(37.0, 55.6, 0.56, 0.5, "#FFFFFF")
        remplir(
            trace(
                (34.6, 55.6),
                (37.6, 52.8, 41.6, 55.8),
                (41.0, 53.2, 37.8, 52.6),
                (35.4, 53.0, 34.6, 55.6),
            ),
            fonce,
        )
        courbe(35.4, 58.4, 38.0, 59.8, 40.8, 58.2, fonce, 0.44)
        ovale(6.6, 61.8, 0.9, 0.5, nuit)
        ovale(9.6, 62.0, 0.6, 0.36, rgba(nuit, 170))
        # Patte et griffes
        patte = trace(
            (50.6, 69.0),
            (55, 66.4, 59.8, 69.0),
            (61.4, 73.0, 58.0, 77.0),
            (54.6, 79.4, 50.0, 79.0),
            (48.0, 77.4, 51.0, 75.8),
            (52.4, 73.4, 50.6, 69.0),
        )
        remplir(patte, degrade(50, 67, 59, 79, vert, fonce, nuit))
        with decoupe(patte):
            for k in range(24):
                ovale(
                    alea.uniform(50, 60),
                    alea.uniform(68, 78),
                    0.6,
                    0.44,
                    rgba(alea.choice((clair, nuit)), 90),
                )
        for k in range(4):
            remplir(
                trace(
                    (49.4 + 1.6 * k, 78.0),
                    (50.6 + 1.6 * k, 78.2),
                    (48.6 + 1.8 * k, 80.4),
                ),
                "#FFF6DC",
            )
        for k in range(17):  # crêtes le long du dos
            x = 44.6 + 1.5 * k
            y = 57.4 - 1.7 * math.sin(math.pi * (x - 44) / 44)
            remplir(
                trace((x - 0.9, y + 0.9), (x + 0.2, y - 1.6), (x + 1.0, y + 0.8)),
                mix(vert, clair, 0.3 * (k % 2)),
            )

    def sauriens_details():
        """Écume au ras de l'eau."""
        alea = random.Random(12)
        for k in range(40 if detail else 20):
            x = 2 + 98 * k / (40 if detail else 20)
            y = 69.4 + 0.1 * x if x < 48 else 75.8 - 0.04 * (x - 48)
            ovale(
                x,
                y + alea.uniform(-0.2, 0.4),
                alea.uniform(1.0, 2.2),
                alea.uniform(0.3, 0.6),
                rgba("#FFFFFF", 200),
            )

    def bosquet(x, y, r, alea):
        feuillu(x, y, 1.3 * r, r, "#0E4E46", "#2E8E52", "#C2DE6E", alea, 0.6)

    def uma_lulik(x, y, e):
        """Maison sacrée fataluku : quatre piliers, haut toit de palmes, coquillages."""
        alea = random.Random(int(x))
        clair, bois, ombre = "#E29A56", "#8E4A36", "#4E2238"
        with repere(x, y, e):
            ovale(0.4, 0.2, 5.6, 0.8, rgba("#0E3E3E", 150))
            for px in (-3.2, -1.2, 1.4, 3.2):
                ligne(px, 0, px, -6.4, ombre if abs(px) < 2 else bois, 0.7)
            for px in (-3.2, 3.2):
                ovale(px, -4.6, 0.95, 0.26, "#C2703E")  # disques anti-rongeurs
            ligne(-1.4, 0, 0.4, -6, clair, 0.24)
            ligne(-0.6, 0, 1.2, -6, clair, 0.24)
            remplir(
                trace((-4.6, -6.2), (4.6, -6.2), (4.1, -10.0), (-4.1, -10.0)),
                degrade(-4.4, 0, 4.4, 0, clair, bois, ombre),
            )
            for k in range(7):
                remplir(
                    trace(
                        (-3.9 + 1.2 * k, -6.6),
                        (-3.3 + 1.2 * k, -8.0),
                        (-2.7 + 1.2 * k, -6.6),
                    ),
                    ("#E8323E", "#FFF2DC", "#1E1620")[k % 3],
                )
            ligne(-4.2, -8.5, 4.2, -8.5, "#FFE2A2", 0.24)
            toit = trace(
                (-5.6, -9.2),
                (-3.0, -13, -1.4, -22.0),
                (0, -23.4),
                (1.4, -22.0),
                (3.0, -13, 5.6, -9.2),
                (0, -8.2, -5.6, -9.2),
            )
            remplir(toit, degrade(-5, 0, 5, 0, "#F2C27E", "#B27A4E", "#5E3A4A"))
            with decoupe(toit):
                for _ in range(nombre(70)):
                    t = alea.uniform(-1, 1)
                    h = alea.uniform(0, 1)
                    ligne(
                        t * (1.2 + 3.6 * (1 - h)),
                        -10 - 11 * h,
                        t * (1.5 + 4.0 * (1 - h)),
                        -8 - 11 * h,
                        rgba(alea.choice(("#FFE2A8", ombre, "#8E5A42")), 150),
                        0.18,
                    )
            for s in (-1, 1):  # faîtage à cornes et oiseaux sculptés
                courbe(0, -22.6, 1.4 * s, -23.6, 2.2 * s, -25.6, ombre, 0.44)
                ovale(2.3 * s, -25.8, 0.5, 0.36, "#FFF2DC")
            ligne(0, -23, 0, -26.4, ombre, 0.34)
            ovale(0, -26.6, 0.42, 0.42, "#FFFFFF")

    def cristo_rei(x, y, e):
        """Cristo Rei de Dili, 27 m, debout sur un globe."""
        clair, bronze, ombre, nuit = "#FFD2A2", "#B87A5E", "#6E3E52", "#3E2242"
        with repere(x, y, e):
            halo(0, -16, 15, 16, "#FFE8A8", 170)
            remplir(
                trace((-15, 12), (-10, 3.0, -6.4, 0.4), (6.4, 0.4), (10, 3.0, 15, 12)),
                degrade(-10, 0, 12, 0, "#7EC27E", "#3E8E6E", "#1E5E66"),
            )
            remplir(
                trace((-5.4, 1), (-4.4, -1.6), (4.4, -1.6), (5.4, 1)),
                degrade(-5, 0, 5, 0, "#FFF2E2", "#C2A2B2", "#7E5E8E"),
            )
            ovale(
                0,
                -5.6,
                4.9,
                4.9,
                radial(-1.8, -7.6, 8.4, "#A2EAFA", "#2E9ED2", "#1E4E9E"),
            )
            with decoupe(
                trace(
                    (-4.9, -5.6),
                    (-4.9, -10.5, 0, -10.5),
                    (4.9, -10.5, 4.9, -5.6),
                    (4.9, -0.7, 0, -0.7),
                    (-4.9, -0.7, -4.9, -5.6),
                )
            ):
                for pts in (
                    (
                        (-3.4, -9.4),
                        (-0.6, -9.6),
                        (0.2, -7.6),
                        (-1.6, -5.6),
                        (-3.8, -6.6),
                    ),
                    ((-1.4, -4.8), (0.8, -4.4), (0.2, -1.6), (-1.2, -2.4)),
                    ((2.0, -9.0), (4.6, -7.4), (4.2, -4.6), (2.2, -5.4)),
                    ((2.4, -3.6), (4.0, -3.4), (3.0, -1.8)),
                ):
                    remplir(trace(*pts), "#B27A56")
                for s in (-2.6, 0, 2.6):
                    courbe(s, -10.6, 2.0 * s, -5.6, s, -0.6, rgba("#FFFFFF", 90), 0.14)
            robe = trace(
                (-2.8, -10.2),
                (-2.6, -16, -2.4, -20.4),
                (-1.6, -23.0),
                (1.6, -23.0),
                (2.4, -20.4),
                (2.6, -16, 2.8, -10.2),
                (0, -9.4, -2.8, -10.2),
            )
            remplir(robe, degrade(-3, 0, 3, 0, clair, bronze, ombre))
            for k in range(5):
                courbe(
                    -1.4 + 0.7 * k,
                    -21.4,
                    -1.7 + 0.85 * k,
                    -16,
                    -2.0 + 1.0 * k,
                    -10.4,
                    rgba(nuit, 130),
                    0.24,
                )
            for s in (-1, 1):  # bras ouverts, manches tombantes
                manche = trace(
                    (1.0 * s, -22.6),
                    (4.6 * s, -22.4, 7.4 * s, -24.8),
                    (8.0 * s, -23.4),
                    (6.0 * s, -20.0, 5.0 * s, -15.4),
                    (3.6 * s, -18.0, 1.8 * s, -18.6),
                )
                remplir(
                    manche,
                    degrade(
                        0,
                        -25,
                        0,
                        -15,
                        clair if s < 0 else bronze,
                        bronze if s < 0 else ombre,
                    ),
                )
                courbe(
                    2.4 * s, -21.4, 4.6 * s, -20.2, 5.0 * s, -16.4, rgba(nuit, 120), 0.2
                )
                ligne(7.4 * s, -24.2, 8.8 * s, -26.2, bronze, 0.72)
                for d in (-0.4, 0.1, 0.6):
                    ligne(8.8 * s, -26.1, (9.0 + d) * s, -27.4, bronze, 0.24)
            remplir(
                trace(
                    (-1.3, -23.0),
                    (-1.6, -26.4, 0, -26.6),
                    (1.6, -26.4, 1.3, -23.0),
                    (0, -21.8, -1.3, -23.0),
                ),
                ombre,
            )
            ovale(0, -24.6, 0.95, 1.2, degrade(-1, 0, 1, 0, clair, bronze))
            remplir(
                trace((-0.8, -24.2), (0, -22.0, 0.8, -24.2), (0, -23.6, -0.8, -24.2)),
                ombre,
            )
            for s in (-0.36, 0.36):
                ligne(s - 0.14, -24.8, s + 0.14, -24.8, nuit, 0.14)

    # 1.4 -- L'enfant et l'oiseau ----------------------------------------------

    def enfant(x, y, e):
        """L'enfant de la légende, assis sur la tête du crocodile."""
        peau, clair, ombre = "#A8623E", "#D8925E", "#6E3436"
        with repere(x, y, e):
            # Jambes pendantes
            for pts, c in (
                ([(1.0, -1.4), (5.4, -1.8), (6.4, 2.0), (6.0, 5.0)], ombre),
                ([(-0.6, -1.0), (3.8, -0.8), (4.4, 3.0), (3.6, 6.0)], peau),
            ):
                axe = lisser(pts, 7)
                remplir(ruban(axe, (1.7, 1.4, 1.05, 0.85)), c)
                ovale(axe[-1][0] + 0.7, axe[-1][1] + 0.2, 1.5, 0.76, c)
            # Pagne en tais
            remplir(
                trace(
                    (-3.4, -4.4),
                    (2.0, -4.8),
                    (4.8, -2.4),
                    (4.4, 0.6),
                    (-1.0, 1.0, -3.4, 0.2),
                ),
                degrade(-3, 0, 5, 0, "#F2463E", "#C21E3A", "#7E1238"),
            )
            for k, c in enumerate(("#FFC72C", "#1E1620", "#FFFFFF", "#FFC72C")):
                courbe(
                    -2.6 + 1.7 * k,
                    -4.6 + 0.3 * k,
                    -2.2 + 1.8 * k,
                    -2.4,
                    -2.4 + 1.8 * k,
                    0.5,
                    c,
                    0.44,
                )
            torse = trace(
                (-2.9, -11.4),
                (-3.4, -7.6, -2.9, -4.2),
                (0, -3.6, 2.4, -4.4),
                (2.7, -8, 2.3, -11.4),
                (0, -12.8, -2.9, -11.4),
            )
            remplir(torse, degrade(-3, 0, 3, 0, clair, peau, ombre))
            # Bras : l'un caresse l'écaille, l'autre salue
            for pts, c, c2 in (
                ([(-2.4, -10.8), (-5.6, -7.6), (-5.4, -3.2), (-5.0, 0.0)], clair, peau),
                ([(2.0, -10.8), (5.4, -12.4), (6.6, -17.4)], peau, clair),
            ):
                axe = lisser(pts, 7)
                ovale(*pts[0], 1.2, 1.2, c)
                remplir(ruban(axe, (1.2, 1.0, 0.75)), c)
                ovale(*axe[-1], 0.95, 0.95, c)
            for d in (-0.9, -0.3, 0.3, 0.9):
                ligne(6.7 + 0.4 * d, -17.8, 6.9 + 0.9 * d, -19.4, peau, 0.4)
            # Collier et disque de cuivre
            courbe(-1.8, -11.9, 0, -9.6, 1.6, -11.9, "#FFC72C", 0.34)
            ovale(-0.1, -10.3, 0.62, 0.62, "#FFE28E")
            # Tête
            with repere(-0.2, -12.4, 1.06, -4):
                remplir(rect(-0.9, -0.8, 1.9, 1.8), ombre)
                for s in (-1, 1):
                    ovale(3.1 * s, -4.0, 0.6, 0.9, peau)
                visage = trace(
                    (-3.1, -4.6),
                    (-3.1, -1.9, -1.6, -0.7),
                    (0, 0.2, 1.6, -0.7),
                    (3.1, -1.9, 3.1, -4.6),
                    (2.8, -7.4, 0, -7.4),
                    (-2.8, -7.4, -3.1, -4.6),
                )
                remplir(visage, degrade(-3, 0, 3.1, 0, "#E8A872", clair, peau))
                for s in (-1, 1):
                    ovale(1.35 * s, -4.0, 0.78, 0.7, "#FFFFFF")
                    ovale(1.35 * s + 0.08, -3.95, 0.5, 0.56, "#1E1020")
                    ovale(1.35 * s - 0.1, -4.2, 0.17, 0.17, "#FFFFFF")
                    courbe(0.6 * s, -5.3, 1.4 * s, -5.8, 2.2 * s, -5.1, "#2A141E", 0.3)
                    ovale(2.0 * s, -2.7, 0.62, 0.42, rgba("#E2523E", 110))
                courbe(-0.4, -2.9, 0, -2.5, 0.4, -2.9, ombre, 0.24)
                remplir(
                    trace((-1.1, -2.0), (0, -1.9, 1.1, -2.0), (0, -0.6, -1.1, -2.0)),
                    "#FFFFFF",
                )
                trait(
                    trace((-1.1, -2.0), (0, -1.9, 1.1, -2.0), (0, -0.6, -1.1, -2.0)),
                    "#8E2A36",
                    0.2,
                )
                alea = random.Random(4)
                for k in range(26):  # boucles
                    a = math.radians(-190 + 200 * k / 25)
                    ovale(
                        2.9 * math.cos(a),
                        -5.0 + 2.9 * math.sin(a),
                        1.0,
                        0.95,
                        "#241622",
                    )
                for _ in range(12):
                    ovale(
                        alea.uniform(-2.2, 2.2),
                        alea.uniform(-8.2, -6.6),
                        0.6,
                        0.5,
                        rgba("#5E3A46", 170),
                    )
                trait(
                    trace((-3.0, -5.6), (0, -7.6, 3.0, -5.6), ferme=False),
                    "#E8323E",
                    0.62,
                )

    def cacatoes(x, y, e, a):
        """Cacatoès soufré en vol."""
        with repere(x, y, e, a):
            for pts, c in (
                (
                    (
                        (0.4, -0.6),
                        (3.4, -6.6, 9.4, -9.0),
                        (8.8, -6.4),
                        (10.2, -6.0),
                        (8.4, -4.0),
                        (9.0, -3.0),
                        (5.6, -0.6, 1.8, 1.0),
                    ),
                    "#D8C8E8",
                ),
                (
                    (
                        (-2.4, -0.4),
                        (-2.0, -7.2, 2.6, -12.0),
                        (3.2, -9.4),
                        (4.8, -9.4),
                        (4.0, -6.8),
                        (4.8, -5.8),
                        (3.8, -2.0, 1.6, 0.8),
                    ),
                    "#FFFFFF",
                ),
            ):
                remplir(trace(*pts), c)
            remplir(
                trace((3.4, -0.6), (8.6, 0.6), (8.0, 1.6), (9.0, 2.6), (3.0, 1.6)),
                "#F2E8FA",
            )
            remplir(
                trace(
                    (-4.6, -1.0),
                    (-4.0, -2.9, -1.8, -2.4),
                    (2.0, -1.8, 4.2, 0.2),
                    (1.6, 2.4, -1.4, 1.6),
                    (-4.4, 0.9, -4.6, -1.0),
                ),
                degrade(0, -3, 0, 2, "#FFFFFF", "#FFF2E8", "#D2BEDE"),
            )
            for k in range(4):
                courbe(
                    -3.2,
                    -2.2,
                    -3.0 + 0.5 * k,
                    -4.4,
                    -4.2 + 1.3 * k,
                    -5.4 + 0.3 * k,
                    "#FFD23E",
                    0.5,
                )
            remplir(
                trace((-4.4, -1.4), (-5.8, -1.0, -5.4, 0.6), (-4.4, 0.2)), "#2A2238"
            )
            ovale(-3.4, -1.2, 0.34, 0.34, "#1A1020")

    # 1.5 -- Récif d'Atauro ----------------------------------------------------

    def recif():
        alea = random.Random(253)
        surface = lisser(
            [
                (-3, 80.6),
                (10, 79.4),
                (24, 81.0),
                (40, 80.2),
                (58, 81.6),
                (76, 80.0),
                (90, 81.2),
                (103, 80.0),
            ],
            7,
        )
        eau = trace(*surface, (103, 101), (-3, 101))
        remplir(eau, degrade(0, 80, 0, 95, "#1EB2C2", "#0E7EB2", "#123E8E"))
        trait(trace(*surface, ferme=False), rgba("#E2FFFA", 230), 0.44)
        with decoupe(eau):
            for x in (12, 34, 58, 84):
                remplir(
                    trace((x, 78), (x + 3, 78), (x + 9, 96), (x - 4, 96)),
                    rgba("#C2FFF2", 40),
                )
            for x, y, r, c, m in (
                (3, 94, 4.2, "#FF5E7E", 0),
                (10, 94.4, 3.0, "#FFB23E", 1),
                (17, 94.6, 3.6, "#B25EE2", 2),
                (26, 94.6, 2.6, "#FF7E4E", 0),
                (44, 94.8, 3.2, "#FF5E9E", 1),
                (52, 94.6, 2.6, "#5EE2A2", 2),
                (68, 94.8, 3.4, "#FFC23E", 0),
                (76, 94.4, 3.0, "#E24E8E", 2),
                (85, 94.6, 3.8, "#8E6EF2", 1),
                (95, 94.4, 4.4, "#FF6E5E", 0),
            ):
                if m == 0:  # corail branchu
                    for k in range(9):
                        a = math.radians(-165 + 19 * k)
                        l = r * alea.uniform(0.8, 1.2)
                        courbe(
                            x,
                            y,
                            x + 0.4 * l * math.cos(a),
                            y + 0.7 * l * math.sin(a),
                            x + l * math.cos(a),
                            y + 1.3 * l * math.sin(a),
                            c,
                            0.2 * r,
                        )
                        ovale(
                            x + l * math.cos(a),
                            y + 1.3 * l * math.sin(a),
                            0.15 * r,
                            0.15 * r,
                            mix(c, "#FFFFFF", 0.55),
                        )
                elif m == 1:  # corail cerveau
                    ovale(
                        x,
                        y,
                        1.2 * r,
                        1.1 * r,
                        radial(
                            x - 0.3 * r,
                            y - 0.6 * r,
                            1.8 * r,
                            mix(c, "#FFFFFF", 0.4),
                            c,
                            mix(c, "#1E1E5E", 0.4),
                        ),
                    )
                    for k in range(5):
                        courbe(
                            x - r + 0.4 * k * r,
                            y - 0.2 * r,
                            x - 0.8 * r + 0.4 * k * r,
                            y - 0.9 * r,
                            x - 0.5 * r + 0.4 * k * r,
                            y - 0.3 * r,
                            rgba("#FFFFFF", 130),
                            0.09 * r,
                        )
                else:  # gorgone en éventail
                    for k in range(11):
                        a = math.radians(-160 + 14 * k)
                        ligne(
                            x,
                            y,
                            x + 1.5 * r * math.cos(a),
                            y + 1.6 * r * math.sin(a),
                            c,
                            0.14,
                        )
                    for k in (0.6, 1.0, 1.4):
                        trait(
                            trace(
                                *[
                                    (
                                        x
                                        + k * r * math.cos(math.radians(-160 + 14 * i)),
                                        y
                                        + 1.07
                                        * k
                                        * r
                                        * math.sin(math.radians(-160 + 14 * i)),
                                    )
                                    for i in range(11)
                                ],
                                ferme=False
                            ),
                            c,
                            0.12,
                        )
        for x, y, e, c, d, s in (
            (31, 87.4, 1.0, "#FFD23E", "#1E2A6E", 1),
            (36.6, 89.6, 0.8, "#FFD23E", "#1E2A6E", 1),
            (62, 87.0, 1.0, "#FF6A3E", "#FFFFFF", -1),
            (57.6, 89.4, 0.7, "#FF6A3E", "#FFFFFF", -1),
            (78, 86.4, 0.9, "#4ED2F2", "#FFE24E", 1),
            (21, 86.0, 0.8, "#4ED2F2", "#FFE24E", -1),
            (91, 87.0, 0.8, "#FFD23E", "#1E2A6E", -1),
        ):
            with repere(x, y, e, 0, s):  # poissons
                remplir(trace((-1.8, 0), (-3.4, -1.4), (-3.0, 0), (-3.4, 1.4)), c)
                corps = trace((2.4, 0), (0.8, -2.0, -2.0, 0), (0.8, 2.0, 2.4, 0))
                remplir(corps, c)
                with decoupe(corps):
                    for px in (-0.6, 0.8):
                        ligne(px, -2, px, 2, d, 0.44)
                ovale(1.6, -0.2, 0.2, 0.2, "#0E0E1E")
        for _ in range(nombre(30)):
            x, y = alea.uniform(0, 100), alea.uniform(82.4, 93)
            trait(
                trace((x - 0.24, y), (x, y - 0.4, x + 0.24, y), ferme=False),
                rgba("#FFFFFF", 150),
                0.12,
            )

    def tortue(x, y, e):
        """Tortue verte."""
        with repere(x, y, e, -8):
            for pts in (
                ((3.0, -0.6), (7.6, -4.6, 9.4, -4.0), (7.4, -0.6, 3.4, 1.2)),
                ((2.6, 1.0), (5.0, 4.4, 4.0, 6.0), (1.4, 4.2, 0.6, 1.8)),
                ((-4.0, 0.6), (-7.0, 1.6, -7.8, 3.4), (-5.2, 3.4, -3.0, 1.8)),
            ):
                remplir(trace(*pts), degrade(-6, 0, 8, 0, "#5EA262", "#C2DE82"))
            ovale(6.4, 0.2, 1.7, 1.25, "#A2CE76")
            ovale(7.0, -0.2, 0.26, 0.28, "#0E1620")
            carapace = trace(
                (-5.2, 0.8),
                (-4.0, -3.8, 0.8, -3.8),
                (4.4, -3.4, 5.2, 0.4),
                (3.0, 2.4, -1, 2.2),
                (-4.4, 2.0, -5.2, 0.8),
            )
            remplir(carapace, degrade(0, -4, 0, 2.4, "#C28E4E", "#7E5E3E", "#3E4E46"))
            with decoupe(carapace):
                for k in range(4):
                    trait(
                        trace(
                            *[
                                (
                                    -3.4
                                    + 2.4 * k
                                    + 1.3 * math.cos(math.radians(60 * i)),
                                    -1.2 + 1.3 * math.sin(math.radians(60 * i)),
                                )
                                for i in range(6)
                            ]
                        ),
                        rgba("#FFE8B2", 170),
                        0.24,
                    )

    def frise():
        """Tais : bandes tissées, losanges et crochets."""
        noir, rouge, jaune, blanc, vert = (
            "#1A1220",
            "#DA291C",
            "#FFC72C",
            "#FFFFFF",
            "#1E8E5E",
        )
        for y, h, c in (
            (94.6, 5.4, noir),
            (94.6, 0.44, jaune),
            (95.04, 0.5, rouge),
            (99.0, 0.4, rouge),
            (99.4, 0.6, jaune),
        ):
            painter.fillRect(QRectF(0, y, 100, h), QColor(c))
        for k in range(17):
            x = 6 * k + 2
            c = (rouge, vert, jaune)[k % 3]
            for r, cc in ((1.0, c), (0.62, noir), (0.3, blanc)):
                remplir(
                    trace(
                        (x - 2.3 * r, 97.2),
                        (x, 97.2 - 1.5 * r),
                        (x + 2.3 * r, 97.2),
                        (x, 97.2 + 1.5 * r),
                    ),
                    cc,
                )
            for s in (-1, 1):
                remplir(
                    trace(
                        (x + 3, 97.2),
                        (x + 3 - 0.5, 97.2 + 1.5 * s),
                        (x + 3 + 0.5, 97.2 + 1.5 * s),
                    ),
                    blanc,
                )

    def drapeau():
        l, h = 23.0, 11.5
        with cadre_drapeau(l, h):
            painter.fillRect(QRectF(0, 0, l, h), QColor("#DA291C"))
            remplir(trace((0, 0), (l / 2, h / 2), (0, h)), "#FFC72C")
            remplir(trace((0, 0), (l / 3, h / 2), (0, h)), "#000000")
            remplir(etoile(l / 9, h / 2, 0.079 * l, 0.382, 5, -112), "#FFFFFF")

    # 1.6 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        alea = random.Random(20)
        ciel()
        volee([(48, 24, 0.9), (52, 22.4, 0.7), (56, 25, 0.8)], "#3E1E5E")
        mer()
        montagnes()
        cristo_rei(90.0, 47.6, 0.84)
        crocodile()
        for x, y, r in (
            (49, 55.6, 2.0),
            (53, 55.4, 2.4),
            (84.6, 56.6, 2.4),
            (92.4, 58.0, 2.6),
            (78.6, 56.0, 2.0),
            (69.6, 55.4, 1.9),
        ):
            bosquet(x, y, r, alea)
        for x, p, hx, hy, e, g in (
            (50.6, 58, 48.6, 43.6, 0.86, 3),
            (82.0, 58, 84.0, 47.6, 0.66, 5),
        ):
            palmier(x, p, hx, hy, e, g, ("#0E5E4A", "#2E8E4E", "#6EBE56"))
        uma_lulik(60.4, 58.6, 0.92)
        uma_lulik(74.6, 58.2, 0.72)
        sauriens_details()
        enfant(25.0, 60.2, 1.06)
        cacatoes(39.6, 37.0, 0.8, -8)
        recif()
        tortue(47.6, 86.4, 0.86)
        assombrir_bords("#1E0E4E", 90)
        frise()
        drapeau()
    finally:
        painter.restore()
