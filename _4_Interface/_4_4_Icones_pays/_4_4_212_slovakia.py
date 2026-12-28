################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.212 – Slovaquie                                                          #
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


def draw_slovakia_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    Automne au pied des Tatras : un berger joue de la fujara, flûte géante de près de deux
    mètres inscrite au patrimoine de l'UNESCO, devant une maison de Čičmany, village aux
    rondins couverts de dentelle blanche à la chaux. Sous le Kriváň, sommet emblématique
    du pays, un chamois des Tatras veille sur son rocher, les brebis redescendent de
    l'estive et les ruines du château de Spiš couronnent leur colline. La frise reprend
    le « modrotlač », tissu imprimé à l'indigo.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (62, 22)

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

    # 1.2 -- Ciel d'octobre et Tatras ------------------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 56),
            degrade(0, 0, 0, 50, "#1E4EA2", "#4E92D8", "#A8DCEE", "#FFF0CE", "#FFD89A"),
        )
        x, y = SOLEIL
        halo(x, y, 44, 36, "#FFF0B2", 190)
        rayons(x, y, 24, 84, "#FFFFFF", 38)
        halo(x, y, 14, 14, "#FFF8CE", 240)
        ovale(x, y, 5.0, 5.0, radial(x, y, 5.0, "#FFFFFF", "#FFFBD8", "#FFDC7E"))
        for px, py, l, h, c in (
            (48, 7, 16, 1.0, "#FFFFFF"),
            (86, 11, 14, 1.0, "#FFF2E2"),
            (92, 27, 10, 0.7, "#FFEEDC"),
            (74, 5, 9, 0.7, "#F2F8FF"),
        ):
            remplir(
                trace(
                    (px - l, py),
                    (px - 0.4 * l, py - 1.6 * h, px + 0.3 * l, py - 1.1 * h),
                    (px + 0.8 * l, py - 0.9 * h, px + l, py - 0.1),
                    (px + 0.2 * l, py + 0.7 * h, px - l, py),
                ),
                rgba(c, 190),
            )

    def tatras():
        alea = random.Random(2495)
        montagne(
            [
                (-6, 42),
                (3, 33.6),
                (9, 38.4),
                (15, 30.0),
                (21, 35.4),
                (35.6, 14.4),
                (49, 28.6),
                (55, 26.2),
                (62, 34.4),
                (69, 30.6),
                (76, 37.4),
                (84, 32.4),
                (91, 38.6),
                (97, 34.0),
                (106, 42),
            ],
            56,
            "#C2B8D2",
            "#5E6EAE",
            alea,
            ("#FFFFFF", "#A2B8EA"),
            32.0,
            1.0,
        )
        brume(40, 14, "#FFEFD8", 200)

    def collines():
        alea = random.Random(8)
        tons = (
            ("#A8462E", "#D8703A", "#F2A24E"),
            ("#B27A2E", "#E2A83E", "#FFD86E"),
            ("#2E5E4E", "#3E7E56", "#6EA85E"),
            ("#8E3A2E", "#C2542E", "#E8863E"),
            ("#7E7A2E", "#B2A23E", "#E2D06E"),
        )
        remplir(
            trace(
                (-2, 68),
                (-2, 48.6),
                (16, 45.4, 34, 48.6),
                (54, 51.6, 72, 47.0),
                (88, 44.6, 103, 48.4),
                (103, 68),
            ),
            degrade(0, 45, 0, 64, "#D8A24E", "#A8923E", "#5E8E4A"),
        )
        for rang in range(3):  # hêtraies rousses, épicéas
            for k in range(26):
                x = -2 + 4.1 * k + alea.uniform(-1, 1)
                y = (
                    49.4
                    + 1.8 * rang
                    + 1.6 * math.sin(0.06 * x + 2)
                    + alea.uniform(-0.4, 0.4)
                )
                c = alea.choice(tons)
                if c[0] == "#2E5E4E":
                    h = alea.uniform(3.4, 5.2)
                    remplir(
                        trace(
                            (x - 0.27 * h, y + 1), (x, y + 1 - h), (x + 0.27 * h, y + 1)
                        ),
                        degrade(x - 1, 0, x + 1, 0, c[0], c[2]),
                    )
                else:
                    r = alea.uniform(1.1, 1.8)
                    ovale(x, y, 1.15 * r, r, c[0])
                    ovale(x + 0.2 * r, y - 0.16 * r, 0.86 * r, 0.74 * r, c[1])
                    ovale(x + 0.36 * r, y - 0.36 * r, 0.46 * r, 0.36 * r, c[2])

    def chateau_de_spis(x, y, e):
        """Une des plus vastes ruines d'Europe centrale, sur son rocher de travertin."""
        alea = random.Random(1209)
        clair, pierre, ombre = "#FFF6E2", "#E2CEB8", "#A28E9E"
        with repere(x, y, e):
            remplir(
                trace(
                    (-24, 9),
                    (-18, 1.6, -11, -0.6),
                    (0, -2.6, 9, -1.4),
                    (17, 0.6, 24, 9),
                ),
                degrade(0, -2, 0, 9, "#D2CE7E", "#A8A24E", "#7E8E4A"),
            )
            for px, py, l in ((-8, 1.6, 4), (2, 0.4, 5), (10, 2.0, 4)):
                remplir(
                    trace(
                        (px - l, py + 1.8),
                        (px - 0.6 * l, py - 0.8),
                        (px, py),
                        (px + 0.5 * l, py - 1.2),
                        (px + l, py + 1.8),
                    ),
                    "#F2E6D8",
                )
            murs = trace(
                (-14.6, 2.4),
                (-14.4, -2.6),
                (-13, -2.6),
                (-13, -1.8),
                (-10.6, -2.0),
                (-10.6, -4.6),
                (-8.4, -4.8),
                (-8.4, -3.8),
                (-5.0, -4.4),
                (-5.0, -9.4),
                (-3.6, -10.2),
                (-2.8, -9.2),
                (-1.8, -10.0),
                (0.6, -8.8),
                (0.6, -5.4),
                (6.0, -5.2),
                (6.0, -8.0),
                (7.2, -7.4),
                (8.4, -8.2),
                (9.6, -6.8),
                (9.8, -3.0),
                (14.0, -1.6),
                (14.4, 2.6),
                (0, -0.6),
            )
            remplir(murs, degrade(-14, 0, 14, 0, clair, pierre, ombre))
            tour = trace(
                (-1.0, -7.4),
                (-0.8, -17.6),
                (3.6, -17.6),
                (4.0, -7.4),
                (4.0, -4.4),
                (-1.0, -4.4),
            )
            remplir(tour, degrade(-1, 0, 4, 0, clair, pierre, ombre))
            for k in range(4):
                remplir(rect(-0.8 + 1.2 * k, -18.6, 0.7, 1.2), pierre)
            for px, py in (
                (-12, -0.8),
                (-9.4, -2.6),
                (-3.4, -6.8),
                (-1.8, -6.6),
                (1.0, -13.4),
                (2.0, -9.4),
                (7.6, -5.0),
                (12.0, 0.0),
            ):
                remplir(rect(px, py, 0.7, 1.3), "#6E5A72")
            for _ in range(nombre(50)):
                px, py = alea.uniform(-14, 13), alea.uniform(-9, 1)
                with decoupe(murs):
                    ligne(
                        px,
                        py,
                        px + 0.7,
                        py,
                        rgba(alea.choice((ombre, "#FFFFFF")), 130),
                        0.16,
                    )

    # 1.3 -- Prairie, brebis et chamois ----------------------------------------

    def prairie():
        alea = random.Random(16)
        remplir(
            trace(
                (-2, 101),
                (-2, 60.0),
                (12, 57.0, 30, 58.6),
                (50, 60.4, 70, 57.6),
                (90, 56.0, 103, 58.0),
                (103, 101),
            ),
            degrade(0, 57, 0, 94, "#E8D26E", "#B8BE4E", "#6E9E46", "#2E6E46"),
        )
        for x, y, rx, ry in ((40, 64, 26, 2.4), (74, 84, 30, 3.0)):
            halo(x, y, rx, ry, "#FFF2A2", 170)
        chemin = trace(
            (44, 101),
            (52, 88, 66, 82.6),
            (82, 79.0, 103, 79.6),
            (103, 86),
            (84, 84.6, 74, 89),
            (66, 93, 66, 101),
        )
        remplir(chemin, degrade(44, 0, 103, 0, "#E2C28E", "#F2DCAE", "#D8B27E"))
        herbes(
            420,
            (-1, 60, 101, 95),
            3.0,
            ("#5E8E3E", "#D8D25E", "#8EAE4A", "#F2E28E", "#C2823E"),
            alea,
            0.3,
        )

    def brebis(x, y, e, sens, graine):
        """Brebis valaque à longue toison."""
        alea = random.Random(graine)
        with repere(x, y, e, 0, sens):
            ovale(0, 0.1, 5.4, 0.7, rgba("#3E5E2E", 130))
            for px in (-2.8, -1.6, 1.8, 2.9):
                ligne(px, -3, px, 0, "#5E4A56", 0.62)
            for k in range(15):
                a = math.tau * k / 15
                ovale(
                    3.4 * math.cos(a) - 0.2,
                    -4.8 + 1.9 * math.sin(a),
                    1.4,
                    1.3,
                    "#E2D8E2" if math.sin(a) > 0.2 else "#FFFFFF",
                )
            ovale(-0.2, -4.8, 3.6, 2.2, "#FFFBF2")
            for _ in range(nombre(20)):
                px, py = alea.uniform(-3.4, 3), alea.uniform(-6.6, -3.4)
                courbe(px, py, px + 0.3, py + 0.8, px - 0.2, py + 1.3, "#D2C6D2", 0.2)
            remplir(
                trace(
                    (3.4, -7.0),
                    (5.0, -7.8, 6.0, -6.4),
                    (6.9, -5.0, 6.4, -4.4),
                    (5.4, -4.0, 4.4, -4.8),
                    (3.2, -5.4, 3.4, -7.0),
                ),
                "#6E5662",
            )
            remplir(trace((3.8, -6.6), (2.4, -6.2), (3.4, -5.6)), "#6E5662")
            trait(
                trace(
                    (4.2, -7.2),
                    (2.6, -8.8, 2.4, -6.8),
                    (3.0, -5.8, 3.8, -6.8),
                    ferme=False,
                ),
                "#D8B88E",
                0.6,
            )
            ovale(5.3, -6.3, 0.24, 0.24, "#FFFFFF")

    def chamois(x, y, e):
        """Kamzík, chamois endémique des Tatras."""
        robe, clair, noir, creme = "#A8663E", "#D89A5E", "#3A2430", "#FFF0D8"
        alea = random.Random(4)
        with repere(x, y, e):
            rocher(-1, 4.4, 15, 5.6, "#F2E6DC", "#A89AAE", "#5E5A7E", random.Random(6))
            rocher(9, 7.4, 8, 4.0, "#E2D6D2", "#988AA2", "#565274", random.Random(9))
            halo(0, 0.6, 9, 1.2, "#3E2E4E", 170)
            for pts in (
                [(-4.4, -9), (-5.0, -5.4), (-4.2, -3.0), (-4.8, 0)],
                [(5.0, -8.4), (5.4, -5.0), (6.0, -2.6), (5.6, 0.2)],
            ):
                remplir(ruban(lisser(pts, 6), (1.8, 0.9, 0.62, 0.62)), "#4E2E36")
            corps = trace(
                (-7.4, -10.6),
                (-7.0, -14.4, -2.0, -14.6),
                (2.0, -15.0, 4.4, -15.4),
                (6.4, -17.4, 7.0, -20.6),
                (7.4, -23.4, 9.4, -23.8),
                (11.4, -23.8, 12.6, -21.6),
                (14.2, -19.6, 15.0, -18.4),
                (15.0, -17.0, 13.6, -17.0),
                (12.0, -17.0, 11.2, -17.8),
                (10.4, -14.0, 8.6, -10.4),
                (6.6, -7.2, 3.0, -7.8),
                (-1, -7.4, -4.6, -7.4),
                (-7.8, -7.6, -7.4, -10.6),
            )
            remplir(corps, degrade(0, -20, 0, -7, clair, robe, "#7E4636"))
            with decoupe(corps):
                for _ in range(nombre(110)):
                    px, py = alea.uniform(-7, 9), alea.uniform(-20, -7)
                    courbe(
                        px,
                        py,
                        px - 0.4,
                        py + 0.6,
                        px - 0.8,
                        py + 1.3,
                        rgba(alea.choice((clair, noir, "#F2C28E")), 130),
                        0.17,
                    )
                trait(
                    trace(
                        (-7.4, -12.4),
                        (-2, -15.2, 4.6, -15.4),
                        (6.8, -18, 7.2, -21.6),
                        ferme=False,
                    ),
                    noir,
                    0.7,
                )
            remplir(
                trace(
                    (11.4, -23.0),
                    (13.2, -20.8, 15.0, -18.4),
                    (15.0, -17.0, 13.6, -17.0),
                    (11.8, -17.2, 10.4, -18.4),
                    (9.8, -20.6, 11.4, -23.0),
                ),
                creme,
            )
            remplir(
                trace(
                    (9.4, -21.8),
                    (11.6, -21.4, 14.0, -18.8),
                    (13.6, -18.2),
                    (11.2, -19.8, 9.2, -20.6),
                ),
                noir,
            )
            for pts in (
                [(-6.2, -10.4), (-7.2, -6.4), (-5.8, -3.6), (-6.4, 0.2)],
                [(6.0, -10.0), (6.6, -5.6), (7.4, -3.0), (7.2, 0.6)],
            ):
                axe = lisser(pts, 6)
                remplir(
                    ruban(axe, (2.3, 1.1, 0.72, 0.7)),
                    degrade(
                        0,
                        pts[0][1] + 0.2,
                        0,
                        0,
                        rgba("#7E4636", 0),
                        "#7E4636",
                        noir,
                        noir,
                    ),
                )
            for dx, c in ((-0.6, "#5E4A56"), (0.4, "#1E1420")):  # cornes en crochet
                trait(
                    trace(
                        (9.6 + dx, -23.4),
                        (9.8 + dx, -27.0, 9.2 + dx, -29.6),
                        (8.4 + dx, -31.4, 6.8 + dx, -29.4),
                        ferme=False,
                    ),
                    c,
                    0.62,
                )
            remplir(
                trace((8.2, -23.0), (6.4, -25.8, 5.6, -25.0), (6.2, -22.8, 8.2, -22.0)),
                robe,
            )
            ovale(11.2, -21.6, 0.42, 0.42, "#0E0A12")
            ovale(11.34, -21.75, 0.14, 0.14, "#FFFFFF")
            ovale(14.7, -18.1, 0.36, 0.3, noir)

    # 1.4 -- Maison de Čičmany -------------------------------------------------

    def ornements(x1, x2, y, h, motif, c="#FFFFFF"):
        """Bande de motifs à la chaux."""
        pas = h * (1.1 if motif != 2 else 0.9)
        n = max(1, int((x2 - x1) / pas))
        pas = (x2 - x1) / n
        ep = 0.13 * h
        for k in range(n):
            x = x1 + (k + 0.5) * pas
            m = y + h / 2
            if motif == 0:  # croisillons et points
                ligne(x - 0.36 * pas, m - 0.36 * h, x + 0.36 * pas, m + 0.36 * h, c, ep)
                ligne(x - 0.36 * pas, m + 0.36 * h, x + 0.36 * pas, m - 0.36 * h, c, ep)
                if detail:
                    for dx, dy in ((0, -0.32), (0, 0.32)):
                        ovale(x + dx * pas, m + dy * h, 0.075 * h, 0.075 * h, c)
            elif motif == 1:  # losanges
                losange = trace(
                    (x - 0.42 * pas, m),
                    (x, m - 0.42 * h),
                    (x + 0.42 * pas, m),
                    (x, m + 0.42 * h),
                )
                trait(losange, c, ep)
                ovale(x, m, 0.11 * h, 0.11 * h, c)
            elif motif == 2:  # zigzag
                trait(
                    trace(
                        (x - 0.5 * pas, m + 0.34 * h),
                        (x, m - 0.34 * h),
                        (x + 0.5 * pas, m + 0.34 * h),
                        ferme=False,
                    ),
                    c,
                    ep,
                )
            elif motif == 3:  # cœurs
                remplir(
                    trace(
                        (x, m + 0.42 * h),
                        (x - 0.6 * h, m - 0.06 * h, x - 0.3 * h, m - 0.38 * h),
                        (x - 0.06 * h, m - 0.46 * h, x, m - 0.14 * h),
                        (x + 0.06 * h, m - 0.46 * h, x + 0.3 * h, m - 0.38 * h),
                        (x + 0.6 * h, m - 0.06 * h, x, m + 0.42 * h),
                    ),
                    c,
                )
            else:  # épis
                for s in (-1, 1):
                    for d in (-0.22, 0.12):
                        ligne(
                            x,
                            m + d * h + 0.2 * h,
                            x + 0.34 * s * pas,
                            m + d * h - 0.12 * h,
                            c,
                            ep,
                        )

    def paroi(l, h, alea, fenetre):
        """Mur de rondins brun sombre, entièrement orné."""
        mur = rect(0, -h, l, h)
        remplir(mur, degrade(0, 0, l, 0, "#7E4A36", "#5E3230", "#3E1E28"))
        n = 9
        for k in range(n):
            y = -h + k * h / n
            ligne(0, y, l, y, "#2A1420", 0.2)
            ligne(0, y + 0.18, l, y + 0.18, rgba("#D8986E", 110), 0.12)
            ornements(
                0.3,
                l - 0.3,
                y + 0.12 * h / n,
                0.76 * h / n,
                (2, 0, 1, 3, 0, 4, 1, 0, 2)[k],
            )
        for x, y, a, b in fenetre:
            remplir(rect(x - 0.6, y - 0.6, a + 1.2, b + 1.2), "#2A1420")
            remplir(rect(x - 0.42, y - 0.42, a + 0.84, b + 0.84), "#E2783E")
            remplir(rect(x, y, a, b), degrade(0, y, 0, y + b, "#FFF2B2", "#FFC85E"))
            ligne(x + a / 2, y, x + a / 2, y + b, "#FFFFFF", 0.26)
            ligne(x, y + 0.45 * b, x + a, y + 0.45 * b, "#FFFFFF", 0.26)
            for k in range(5):
                ovale(
                    x + a * (k + 0.5) / 5,
                    y + b + 0.3 + 0.2 * (k % 2),
                    0.46,
                    0.42,
                    ("#E2203E", "#FF6E7E", "#3E8E4E")[k % 3],
                )

    def maison(x, y, e):
        alea = random.Random(1921)
        with repere(x, y, e):
            ovale(6, 0.6, 27, 1.8, rgba("#3E4E2E", 150))
            remplir(
                rect(-13.0, -1.6, 34, 2.2),
                degrade(0, -1.6, 0, 0.6, "#D2C6CE", "#8E8298"),
            )
            painter.save()  # long pan
            painter.translate(1.6, -1.2)
            paroi(19.4, 13.6, alea, ((3.0, -9.4, 3.4, 4.2), (10.6, -9.4, 3.4, 4.2)))
            remplir(rect(16.2, -8.6, 2.6, 8.6), "#C2622E")
            ligne(17.5, -8.6, 17.5, 0, "#5E2A26", 0.2)
            painter.restore()
            pignon = trace(
                (-12.6, -1.2), (-12.6, -14.8), (-5.4, -26.0), (1.6, -14.8), (1.6, -1.2)
            )
            with decoupe(pignon):
                painter.save()
                painter.translate(-12.6, -1.2)
                paroi(14.2, 13.6, alea, ((2.4, -9.4, 3.2, 4.2), (8.6, -9.4, 3.2, 4.2)))
                painter.restore()
                remplir(
                    rect(-13, -27, 15, 12.3),
                    degrade(-12, 0, 2, 0, "#A8663E", "#8E4E36", "#5E2E2E"),
                )
                for k in range(13):
                    ligne(
                        -12.6 + 1.15 * k,
                        -27,
                        -12.6 + 1.15 * k,
                        -14.8,
                        rgba("#3E1E28", 170),
                        0.18,
                    )
                ornements(-11.6, 0.8, -16.4, 1.4, 0)
                ornements(-9.4, -1.6, -18.6, 1.5, 3)
                remplir(rect(-6.5, -22.4, 2.2, 2.4), "#2A1420")
                remplir(rect(-6.2, -22.1, 1.6, 1.8), "#FFD86E")
            # Toit de bardeaux
            toit = trace((-5.4, -27.4), (16.4, -27.4), (23.2, -13.4), (2.6, -13.4))
            remplir(toit, degrade(0, -27, 0, -13, "#B2A8B2", "#8E7E8E", "#5E4E66"))
            with decoupe(toit):
                for j in range(9):
                    yy = -26.6 + 1.6 * j
                    ligne(-6, yy, 24, yy, rgba("#3E2E4A", 170), 0.17)
                    for k in range(26):
                        px = -5 + 1.1 * k + 0.55 * (j % 2) + 0.4 * j
                        ligne(
                            px,
                            yy,
                            px + 0.22,
                            yy + 1.6,
                            rgba("#3E2E4A" if k % 3 else "#E2D8E2", 120),
                            0.14,
                        )
            for a, b in (
                ((-5.4, -27.4), (-14.8, -12.6)),
                ((-5.4, -27.4), (3.2, -13.0)),
            ):
                ligne(*a, *b, "#3E1E28", 1.3)
                ligne(a[0], a[1] - 0.3, b[0], b[1] - 0.3, "#C28A5E", 0.36)
            ligne(2.6, -13.2, 23.2, -13.2, "#3E2A3A", 0.6)
            remplir(
                rect(9.6, -31.6, 2.6, 5.0),
                degrade(9.6, 0, 12.2, 0, "#FFFFFF", "#B2A2B2"),
            )
            remplir(rect(9.2, -32.0, 3.4, 0.8), "#8E4A3E")
            for k in range(8 if detail else 4):
                halo(
                    11.4 + 1.3 * k,
                    -33.0 - 0.7 * k,
                    1.1 + 0.3 * k,
                    0.9 + 0.16 * k,
                    "#FFFFFF",
                    130 - 15 * k,
                )

    # 1.5 -- Joueur de fujara --------------------------------------------------

    def fujariste(x, y, e):
        peau, peau2, blanc, ombre = "#F2BE96", "#C2805C", "#FFFFFF", "#D2C6DC"
        alea = random.Random(2005)
        with repere(x, y, e):
            halo(0, 0.6, 14, 1.8, "#2E3E1E", 210)
            # Krpce et pantalon de laine brodé
            for px, s in ((-3.4, -1), (3.0, 1)):
                remplir(
                    trace(
                        (px - 2.0, -2.4),
                        (px - 4.2, -0.6, px - 4.4, 0.6),
                        (px + 1.8, 0.7),
                        (px + 2.2, -2.4),
                    ),
                    "#8E4E2E",
                )
                for k in range(3):
                    ligne(
                        px - 1.8,
                        -2.4 - 0.9 * k,
                        px + 2.0,
                        -2.8 - 0.9 * k,
                        "#5E2E22",
                        0.32,
                    )
                jambe = trace(
                    (px - 2.8, -24),
                    (px - 2.7, -12, px - 1.9, -2.2),
                    (px + 2.2, -2.2),
                    (px + 2.9, -12, px + 3.0, -24),
                )
                remplir(jambe, degrade(px - 3, 0, px + 3, 0, blanc, "#F6F0F2", ombre))
                for k in range(3):
                    courbe(
                        px - 1.4 + 1.3 * k,
                        -21,
                        px - 1.0 + 1.1 * k,
                        -12,
                        px - 0.9 + 1.0 * k,
                        -5,
                        rgba("#A898B8", 110),
                        0.24,
                    )
            for s in (-1, 1):  # nœuds brodés bleus
                trait(
                    trace(
                        (3.4 * s - 1.0, -20.4),
                        (3.4 * s, -17.0, 3.4 * s + 1.0, -20.4),
                        (3.4 * s, -22.4, 3.4 * s - 1.0, -20.4),
                    ),
                    "#1E3E9E",
                    0.44,
                )
                ligne(3.4 * s, -18.6, 3.4 * s, -14.6, "#1E3E9E", 0.44)
            # Chemise blanche et gilet de peau
            torse = trace(
                (-5.0, -39.6),
                (-6.4, -32, -6.0, -22.0),
                (0, -20.6, 6.2, -22.0),
                (6.8, -32, 5.2, -39.6),
                (0, -42.0, -5.0, -39.6),
            )
            remplir(torse, degrade(-6, 0, 6, 0, blanc, "#FBF6F4", ombre))
            for s in (-1, 1):
                pan = trace(
                    (1.6 * s, -40.6),
                    (3.0 * s, -32, 2.6 * s, -23.4),
                    (6.2 * s, -22.6),
                    (6.9 * s, -32, 5.4 * s, -39.6),
                )
                remplir(pan, degrade(-6, 0, 6, 0, "#C27A42", "#8E4E32", "#5E2E2A"))
                with decoupe(pan):
                    for k in range(6):
                        corolle(
                            4.4 * s,
                            -37.4 + 2.7 * k,
                            1.0,
                            6,
                            15 * k,
                            ("#E2283E", "#FFC23E", "#3E9E5E")[k % 3],
                            "#FFF2DC",
                        )
                for k in range(13):
                    t = k / 12
                    ovale(
                        (1.6 + 2.2 * math.sin(math.pi * 0.72 * t) * 0.6) * s,
                        -40.4 + 17 * t,
                        0.62,
                        0.62,
                        "#FFF6E6",
                    )
            # Large ceinture « opasok » à boucles de laiton
            ceinture = trace(
                (-6.3, -26.4),
                (0, -25.0, 6.5, -26.4),
                (6.4, -20.8),
                (0, -19.2, -6.2, -20.8),
            )
            remplir(ceinture, degrade(-6, 0, 6, 0, "#C2703A", "#8E4228", "#5E2420"))
            for k in range(4):
                courbe(
                    -6.2,
                    -25.2 + 1.2 * k,
                    0,
                    -23.8 + 1.2 * k,
                    6.4,
                    -25.2 + 1.2 * k,
                    "#FFC84E",
                    0.26,
                )
            for k in range(3):
                remplir(rect(-1.6, -24.6 + 1.6 * k, 2.6, 1.1), "#FFD86E")
                remplir(rect(-1.1, -24.3 + 1.6 * k, 1.6, 0.5), "#6E3222")
            # Cou et tête
            remplir(rect(-1.8, -43.6, 3.8, 4.0), degrade(-2, 0, 2, 0, peau, peau2))
            remplir(
                trace(
                    (-3.4, -40.6),
                    (0, -38.4, 3.6, -40.6),
                    (2.4, -42.2),
                    (0, -40.4, -2.2, -42.2),
                ),
                blanc,
            )
            with repere(-0.4, -42.4, 1.06, -3):
                remplir(
                    trace(
                        (-3.6, -8.6),
                        (-4.4, -2.0, -3.2, 0.6),
                        (3.4, 0.6),
                        (4.6, -2, 3.9, -8.6),
                    ),
                    "#7E4A2E",
                )
                visage = trace(
                    (-3.8, -5.6),
                    (-3.9, -2.4, -2.4, -1.0),
                    (-0.6, 0.4, 1.0, -0.6),
                    (3.2, -2.0, 3.5, -5.6),
                    (3.2, -9.0, -0.2, -9.0),
                    (-3.6, -9.0, -3.8, -5.6),
                )
                remplir(visage, degrade(-3.8, 0, 3.6, 0, "#FFDCBE", peau, peau2))
                ovale(3.5, -4.9, 0.72, 1.05, peau2)
                for px in (-2.3, 0.7):
                    courbe(
                        px - 0.85, -5.3, px, -4.5, px + 0.85, -5.3, "#4E2A2A", 0.32
                    )  # yeux clos
                    courbe(px - 1.0, -6.5, px, -7.1, px + 1.0, -6.4, "#6E3E26", 0.36)
                ovale(1.4, -3.4, 1.0, 0.7, rgba("#F26E5E", 120))
                remplir(
                    trace(
                        (-1.1, -5.6),
                        (-2.0, -3.8, -1.7, -3.3),
                        (-1.0, -2.9, -0.4, -3.3),
                        (-0.5, -4.4, -1.1, -5.6),
                    ),
                    rgba("#E2A27E", 190),
                )
                remplir(
                    trace(
                        (-3.0, -2.3),
                        (-1.2, -3.4, 0.9, -2.2),
                        (1.8, -1.6, 2.4, -1.9),
                        (1.4, -0.6, -0.9, -1.8),
                        (-2.2, -1.3, -3.0, -2.3),
                    ),
                    "#7E4A2E",
                )
                # Chapeau noir à ruban et plume
                remplir(
                    trace(
                        (-6.6, -7.6),
                        (-0.2, -9.8, 6.4, -7.2),
                        (6.0, -6.4, 0, -8.2),
                        (-5.8, -6.6, -6.6, -7.6),
                    ),
                    "#1E1622",
                )
                remplir(
                    trace(
                        (-4.0, -8.4),
                        (-3.9, -11.6, 0, -11.8),
                        (4.0, -11.6, 3.9, -8.0),
                        (0, -9.4, -4.0, -8.4),
                    ),
                    degrade(-4, 0, 4, 0, "#4A3A4E", "#1E1622"),
                )
                trait(
                    trace((-3.9, -9.0), (0, -10.0, 3.9, -8.7), ferme=False),
                    "#E2283E",
                    0.8,
                )
                for k in range(5):
                    ovale(
                        -3.0 + 1.5 * k,
                        -9.4 - 0.24 * math.sin(math.pi * k / 4),
                        0.26,
                        0.26,
                        "#FFE28E",
                    )
                remplir(
                    trace(
                        (2.6, -9.4), (5.6, -12.6, 6.6, -16.6), (7.2, -12.2, 3.8, -8.6)
                    ),
                    degrade(3, -9, 7, -16, "#3E8E5E", "#FFFFFF"),
                )
            # Fujara : grand tube, petit tube d'insufflation
            with repere(-7.6, -29.0, 1, 2):
                ligne(1.75, -15.4, 5.0, -15.0, "#8E5230", 0.8)
                for px, y1, y2, w, c1, c2, c3 in (
                    (1.75, -24.6, -13.4, 0.72, "#F2C27A", "#D8924A", "#8E5230"),
                    (0, -26.0, 25.0, 1.3, "#FFDC96", "#E2A255", "#8E5230"),
                ):
                    tube = rect(px - w, y1, 2 * w, y2 - y1)
                    remplir(tube, degrade(px - w, 0, px + w, 0, c1, c2, c3))
                    for yy in (y1 + 0.3, y2 - 0.5):
                        remplir(rect(px - 1.1 * w, yy - 0.4, 2.2 * w, 0.9), "#6E3224")
                for yy in (-22.4, -14.8):  # liens de cuir
                    remplir(rect(-1.45, yy, 4.0, 1.0), "#6E3224")
                for k in range(9):  # décor gravé à l'acide
                    yy = -10.4 + 3.5 * k
                    corolle(0, yy, 0.98, 5, 12 * k, "#8E4426", "#C2703A")
                    for s in (-1, 1):
                        courbe(
                            0,
                            yy + 1.2,
                            0.95 * s,
                            yy + 1.5,
                            0.8 * s,
                            yy + 2.3,
                            "#8E4426",
                            0.2,
                        )
                for yy in (9.6, 13.4, 17.4):
                    ovale(-0.2, yy, 0.44, 0.52, "#3E1A18")

            # Bras : larges manches brodées, mains sur les trous
            for pts, larg, main in (
                (
                    [(4.6, -37.4), (9.2, -29.4), (2.4, -23.6), (-5.2, -20.8)],
                    (2.4, 3.0, 2.9, 1.5),
                    (-6.9, -20.2),
                ),
                (
                    [(-4.6, -37.0), (-11.8, -29.6), (-11.8, -20.4), (-9.0, -15.4)],
                    (2.4, 3.0, 2.7, 1.4),
                    (-8.2, -13.6),
                ),
            ):
                bras = lisser(pts, 8)
                manche = ruban(bras, larg)
                manche.addEllipse(QPointF(*pts[0]), 2.4, 2.4)
                manche.setFillRule(Qt.FillRule.WindingFill)
                remplir(
                    manche,
                    degrade(
                        min(p[0] for p in pts),
                        0,
                        max(p[0] for p in pts),
                        0,
                        blanc,
                        "#F8F2F4",
                        ombre,
                    ),
                )
                n = len(bras)
                for i in range(4, n - 5, 4):
                    courbe(
                        bras[i][0] - 1.2,
                        bras[i][1],
                        *bras[i + 1],
                        *bras[i + 2],
                        rgba("#A898B8", 110),
                        0.22
                    )
                for i, c in (
                    (n - 9, "#E2283E"),
                    (n - 7, "#1E3E9E"),
                    (n - 5, "#FFC23E"),
                ):
                    remplir(ruban(bras[i : i + 2], (larg[2] * 0.82, larg[2] * 0.76)), c)
                ovale(*main, 1.25, 1.1, peau)
                for k in range(4):
                    courbe(
                        main[0] - 1.1,
                        main[1] - 0.9 + 0.56 * k,
                        main[0],
                        main[1] - 1.1 + 0.56 * k,
                        main[0] + 0.9,
                        main[1] - 0.8 + 0.56 * k,
                        rgba(peau2, 220),
                        0.2,
                    )

    def feuilles_mortes():
        alea = random.Random(77)
        for _ in range(nombre(70)):
            x, y = alea.uniform(0, 100), alea.uniform(64, 93)
            with repere(x, y, alea.uniform(0.5, 1.1), alea.uniform(0, 360)):
                remplir(
                    trace((-0.8, 0), (0, -0.6, 0.8, 0), (0, 0.6, -0.8, 0)),
                    alea.choice(("#E2622E", "#FFB23E", "#C23A2E", "#FFDC6E")),
                )

    def sorbier():
        """Branche de sorbier chargée de baies."""
        branche(
            [(103, 60), (99, 66), (97.6, 74), (99.4, 84), (99, 96)],
            (0.4, 0.6, 0.8, 1.1),
            "#4E2E36",
            "#7E5A5E",
            "#C2A29A",
            4,
        )
        alea = random.Random(5)
        for x, y, a, l in (
            (98.6, 67, 196, 9),
            (98.0, 73, 160, 8.6),
            (98.8, 78.6, 190, 7.6),
            (100, 63, 206, 7),
        ):
            with repere(x, y, 1, a):
                ligne(0, 0, l, 0, "#8E4A36", 0.24)
                for k in range(6):
                    for s in (-1, 1):
                        with repere(l * (0.2 + 0.14 * k), 0, 1, 62 * s):
                            remplir(
                                trace((0, 0), (1.2, -0.7, 2.6, 0), (1.2, 0.7, 0, 0)),
                                alea.choice(("#E2562E", "#F29A3E", "#C2323A")),
                            )
        for x, y in ((92.4, 70.6), (95.0, 80.4)):
            for _ in range(16):
                ovale(
                    x + alea.gauss(0, 1.1),
                    y + alea.gauss(0, 0.8),
                    0.62,
                    0.6,
                    alea.choice(("#E2202E", "#FF4E3E", "#B81230")),
                )

    def frise():
        """Modrotlač : fleurs blanches réservées sur indigo."""
        indigo, blanc = "#16246E", "#F6F8FF"
        painter.fillRect(QRectF(0, 93.4, 100, 6.6), QColor(indigo))
        for y in (93.4, 99.6):
            painter.fillRect(QRectF(0, y, 100, 0.4), QColor(blanc))
        for k in range(50 if detail else 25):
            pas = 2.0 if detail else 4.0
            for y in (94.5, 99.0):
                ovale(pas * (k + 0.5), y, 0.22, 0.22, blanc)
        onde = [
            (x, 96.8 + 0.9 * math.sin(math.tau * x / 14)) for x in range(-2, 104, 2)
        ]
        trait(trace(*lisser(onde, 3), ferme=False), blanc, 0.24)
        for k in range(8):
            x = 14 * k + 1.0
            corolle(x, 96.8, 1.75, 8, 0, blanc, "#A2B2F2", 0.36)
            ovale(x, 96.8, 0.5, 0.5, indigo)
            for s in (-1, 1):
                remplir(
                    trace(
                        (x + 7, 96.8 + 1.4 * s),
                        (x + 6.0, 96.8 + 0.2 * s, x + 6.3, 96.8 - 0.4 * s),
                        (x + 6.8, 96.8 - 0.7 * s, x + 7, 96.8),
                        (x + 7.2, 96.8 - 0.7 * s, x + 7.7, 96.8 - 0.4 * s),
                        (x + 8.0, 96.8 + 0.2 * s, x + 7, 96.8 + 1.4 * s),
                    ),
                    blanc if s > 0 else rgba(blanc, 0),
                )
            for dx, a in ((3.2, -40), (4.0, 140), (10.0, 40), (10.8, 220)):
                with repere(
                    x + dx, 96.8 + 0.9 * math.sin(math.tau * (x + dx) / 14), 1, a
                ):
                    remplir(trace((0, 0), (0.7, -0.6, 1.6, 0), (0.7, 0.6, 0, 0)), blanc)

    def drapeau():
        """Écu à la croix patriarcale sur trois monts bleus."""
        l, h = 22.5, 15.0
        with cadre_drapeau(l, h):
            for k, c in enumerate(("#FFFFFF", "#0B4EA2", "#EE1C25")):
                painter.fillRect(QRectF(0, k * h / 3, l, h / 3 + 0.05), QColor(c))
            with repere(0.3 * l, 0.25 * h, h):

                def ecu(d):
                    return trace(
                        (-0.193 - d, 0.0 - d),
                        (0.193 + d, 0.0 - d),
                        (0.205 + d, 0.17),
                        (0.213 + d, 0.40, 0, 0.5 + 1.15 * d),
                        (-0.213 - d, 0.40, -0.205 - d, 0.17),
                    )

                remplir(ecu(0.016), "#FFFFFF")
                remplir(ecu(0.0), "#EE1C25")
                with decoupe(ecu(0.0)):
                    remplir(
                        trace(
                            (-0.03, 0.02),
                            (0.03, 0.02),
                            (0.016, 0.1),
                            (0.018, 0.34),
                            (-0.018, 0.34),
                            (-0.016, 0.1),
                        ),
                        "#FFFFFF",
                    )
                    for y, a in ((0.112, 0.1), (0.2, 0.122)):
                        remplir(
                            trace(
                                (-a, y - 0.03),
                                (0, y - 0.012, a, y - 0.03),
                                (a, y + 0.03),
                                (0, y + 0.012, -a, y + 0.03),
                            ),
                            "#FFFFFF",
                        )
                    for x, y, r in (
                        (-0.11, 0.41, 0.08),
                        (0.11, 0.41, 0.08),
                        (0, 0.4, 0.1),
                    ):
                        ovale(x, y, r, r, "#0B4EA2")
                    painter.fillRect(QRectF(-0.3, 0.41, 0.6, 0.2), QColor("#0B4EA2"))

    # 1.6 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        tatras()
        chateau_de_spis(83, 43.4, 0.66)
        collines()
        volee([(46, 20, 0.8), (50, 18.4, 0.6), (42.6, 22.4, 0.6)], "#3E3E6E")
        prairie()
        brebis(53.4, 62.4, 0.62, 1, 2)
        brebis(47.6, 64.6, 0.72, -1, 1)
        brebis(49.8, 71.4, 0.94, -1, 3)
        chamois(8.6, 58.0, 0.92)
        maison(70.0, 80.4, 1.0)
        feuilles_mortes()
        fujariste(31.6, 91.4, 1.02)
        sorbier()
        assombrir_bords("#1E1E4E", 80)
        frise()
        drapeau()
    finally:
        painter.restore()
