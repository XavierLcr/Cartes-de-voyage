################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.108 – Iran                                                               #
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


def draw_iran_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    Au petit matin dans la mosquée Nasir-ol-Molk de Chiraz, sous les arcs et les
    coupoles que portent ses colonnes torses, le soleil traverse les vitraux et sème un
    kaléidoscope sur les tapis et le pelage d'un chat persan. Samovar, grenades et thé attendent ; par la porte ouverte, un
    jardin et le mont Damavand ; la frise reprend les botehs des tapis.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (50.0, 31.6)
    TRAVEES = (17.0, 50.0, 83.0)
    RETOMBEE = 30.0  # hauteur où les arcs se posent sur les chapiteaux
    VERRES = (
        "#F2203E",
        "#FFC21E",
        "#1E5EF2",
        "#1EB86E",
        "#FF6EB2",
        "#1EC8E2",
        "#8E3EE2",
        "#FF8E1E",
    )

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

    # 1.2 -- Salle de prière ---------------------------------------------------

    def arche(x, bas, l, h):
        """Arc persan, légèrement brisé, sur piédroits."""
        return trace(
            (x - l, bas),
            (x - l, bas - 0.62 * h),
            (x - l, bas - 0.85 * h, x - 0.42 * l, bas - 0.93 * h),
            (x, bas - h),
            (x + 0.42 * l, bas - 0.93 * h),
            (x + l, bas - 0.85 * h, x + l, bas - 0.62 * h),
            (x + l, bas),
        )

    def ogive(x, l):
        """Grand arc qui retombe sur les chapiteaux de deux colonnes voisines."""
        return trace(
            (x - l, RETOMBEE),
            (x - l, RETOMBEE - 14.0, x - 0.66 * l, RETOMBEE - 20.4, x, RETOMBEE - 27.4),
            (x + 0.66 * l, RETOMBEE - 20.4, x + l, RETOMBEE - 14.0, x + l, RETOMBEE),
            ferme=False,
        )

    def voute(x):
        """Voûte losangée et coupole nervurée d'une travée."""
        painter.fillRect(
            QRectF(x - 16.5, -1, 33, 38),
            degrade(0, 0, 0, 37, "#A84E6A", "#E8946E", "#FFD29E"),
        )
        lots = {}
        for k in range(6):  # losanges rayonnant depuis la coupole
            r1, r2 = 8.4 * 1.24**k, 8.4 * 1.24 ** (k + 1.5)
            for i in range(26):
                a = math.tau * (i + 0.5 * (k % 2)) / 26
                if 12 + 0.8 * r1 * math.sin(a) > 38 or abs(r1 * math.cos(a)) > 18:
                    continue
                m, da = (r1 + r2) / 2, 0.074
                points = [
                    (x + r * math.cos(b), 12 + 0.8 * r * math.sin(b))
                    for r, b in ((r1, a), (m, a - da), (r2, a), (m, a + da))
                ]
                c = ("#2E5EB8", "#1EA8B2", "#C2406E", "#FFF2D2")[k % 4]
                lots.setdefault(c, QPainterPath()).addPath(trace(*points))
        with decoupe(rect(x - 16.5, -1, 33, 38)):
            for c, losanges in lots.items():
                remplir(losanges, c)
        ovale(x, 12, 9.4, 6.9, "#4E1E46")
        for i in range(24):  # côtes
            a, b = math.tau * i / 24, math.tau * (i + 1) / 24
            m = (a + b) / 2
            cote = trace(
                (x, 12),
                (x + 8.4 * math.cos(a), 12 + 6.0 * math.sin(a)),
                (
                    x + 9.5 * math.cos(m),
                    12 + 6.9 * math.sin(m),
                    x + 8.4 * math.cos(b),
                    12 + 6.0 * math.sin(b),
                ),
            )
            remplir(
                cote,
                radial(
                    x,
                    12,
                    9,
                    "#FFF6D2",
                    ("#F2C27E", "#5EC8C8", "#F29EB2")[i % 3],
                    ("#A85E4E", "#1E6E8E", "#A83E6E")[i % 3],
                ),
            )
        for r in (0.36, 0.66):
            anneau = QPainterPath()
            anneau.addEllipse(QPointF(x, 12), 8.4 * r, 6.0 * r)
            trait(anneau, rgba("#6E2A4E", 150), 0.24)
        remplir(etoile(x, 12, 1.8, 0.6, 8), "#1E4E9E")
        ovale(x, 12, 0.6, 0.5, "#FFE28E")

    def mur(x):
        """Fond de la travée : arc de brique et embrasure de la baie."""
        remplir(
            rect(x - 16.6, 35.4, 33.2, 26),
            degrade(
                x - 16.6, 0, x + 16.6, 0, "#7E4650", "#B87462", "#B87462", "#7E4650"
            ),
        )
        fond = arche(x, 61, 13.0, 41.4)
        trait(fond, "#1E4E9E", 1.9)
        trait(fond, "#FFD24E", 1.1)
        trait(fond, "#1EA2B2", 0.5)
        remplir(fond, degrade(0, 20, 0, 60, "#FFDCB2", "#F2B88E", "#D88E72"))
        with decoupe(fond):
            for j in range(27):  # lits de briques
                y = 21 + 1.5 * j
                ligne(x - 13, y, x + 13, y, rgba("#A85E56", 110), 0.16)
                for i in range(9):
                    px = x - 13 + 3.0 * i + 1.5 * (j % 2)
                    ligne(px, y, px, y + 1.5, rgba("#A85E56", 90), 0.14)
        for l, h, c in (
            (11.2, 38.2, "#FFF2DA"),
            (10.6, 37.2, "#F2C89E"),
            (10.0, 36.3, "#8E4A3E"),
        ):
            remplir(arche(x, 60.4, l, h), c)

    def couleur_verre(i, j, graine):
        return VERRES[(3 * abs(i) + 2 * j + j // 4 + graine) % 8]

    def losange(x, y, l, h, c):
        remplir(
            trace((x, y - h), (x + l, y), (x, y + h), (x - l, y)),
            degrade(0, y - h, 0, y + h, mix(c, "#FFFFFF", 0.36), c),
        )

    def vitrail(x, graine):
        plomb, bois = "#3E1E2E", "#7E4632"
        baie = arche(x, 59.8, 9.4, 35.2)
        remplir(baie, plomb)
        with decoupe(baie):
            for j in range(16):  # losanges de verre
                for i in range(-4, 5):
                    c = couleur_verre(
                        i if j % 2 == 0 else (i if i >= 0 else -i - 1), j, graine
                    )
                    losange(
                        x + 2.35 * i + 1.175 * (j % 2), 24.4 + 2.35 * j, 1.05, 2.12, c
                    )
            ovale(x, 35.0, 6.9, 6.9, plomb)  # rosace
            for k in range(16):
                a, b = math.tau * k / 16 + 0.035, math.tau * (k + 1) / 16 - 0.035
                m = (a + b) / 2
                for r1, r2, decalage in ((4.4, 6.4, 0), (2.3, 4.1, 3)):
                    c = (
                        VERRES[(k * 3 + graine + decalage) % 8]
                        if (k + decalage) % 2
                        else ("#FFE27E", "#C2F2FF")[decalage % 2]
                    )
                    verre = trace(
                        (x + r1 * math.cos(a), 35 + r1 * math.sin(a)),
                        (x + r2 * math.cos(a), 35 + r2 * math.sin(a)),
                        (
                            x + 1.07 * r2 * math.cos(m),
                            35 + 1.07 * r2 * math.sin(m),
                            x + r2 * math.cos(b),
                            35 + r2 * math.sin(b),
                        ),
                        (x + r1 * math.cos(b), 35 + r1 * math.sin(b)),
                    )
                    remplir(verre, mix(c, "#FFFFFF", 0.2))
            remplir(etoile(x, 35, 2.1, 0.62, 8), "#F2203E")
            ovale(x, 35, 0.8, 0.8, "#FFF6C2")
            remplir(rect(x - 10, 42.6, 20, 4.8), plomb)  # bandeau
            for i in range(6):
                c = (
                    VERRES[(5 * i + graine) % 8]
                    if i < 3
                    else VERRES[(5 * (5 - i) + graine) % 8]
                )
                losange(x - 7.75 + 3.1 * i, 45.0, 1.42, 1.62, c)
            for y, h in ((42.3, 0.7), (47.0, 0.8), (57.6, 2.4)):
                remplir(
                    rect(x - 10, y, 20, h), degrade(0, y, 0, y + h, "#B8765A", bois)
                )
            for dx in (-9.4, -4.7, 0, 4.7, 9.4):  # vantaux
                remplir(
                    rect(x + dx - 0.55, 47.4, 1.1, 13),
                    degrade(x + dx - 0.55, 0, x + dx + 0.55, 0, "#B8765A", bois),
                )
        trait(baie, bois, 0.8)

    def porte_ouverte(x):
        """Vue sur la cour, le jardin et le Damavand."""
        baie = arche(x, 59.8, 9.4, 35.2)
        with decoupe(baie):
            remplir(
                rect(x - 10, 24, 20, 37),
                degrade(0, 24, 0, 50, "#3E9EE8", "#A8DEF6", "#FFF6D8"),
            )
            halo(*SOLEIL, 12, 10, "#FFF9C2", 255)
            ovale(*SOLEIL, 2.5, 2.5, "#FFFFF2")
            alea = random.Random(5610)
            montagne(
                ((38, 49), (43, 45), (48.6, 38.8), (50.4, 37.8), (54.6, 42), (62, 49)),
                51,
                "#FFFFFF",
                "#9EB8E6",
                alea,
            )
            remplir(
                rect(x - 10, 49.0, 20, 12), degrade(0, 49, 0, 60, "#8ECE6E", "#4EA25E")
            )
            for px, h in ((43.6, 13), (46.4, 9.4), (56.6, 13.6), (53.8, 9.8)):  # cyprès
                remplir(
                    trace(
                        (px - 1.2, 52.2),
                        (px - 1.6, 52.2 - 0.6 * h, px, 52.2 - h),
                        (px + 1.6, 52.2 - 0.6 * h, px + 1.2, 52.2),
                    ),
                    degrade(px - 1.2, 0, px + 1.2, 0, "#1E6E4E", "#5EAE5E"),
                )
            remplir(
                trace((48.0, 51.8), (52.0, 51.8), (55.0, 60), (45.0, 60)),
                degrade(0, 51, 0, 60, "#A8F2F2", "#1EA2C2"),
            )
            for y, r in ((53.4, 0.9), (56.6, 1.3)):  # jets d'eau
                for s in (-1, 0, 1):
                    courbe(
                        50,
                        y,
                        50 + 0.7 * s * r,
                        y - 3.4 * r,
                        50 + 1.4 * s * r,
                        y - 0.2,
                        rgba("#FFFFFF", 235),
                        0.26,
                    )
            for k in range(8):
                for s in (-1, 1):
                    corolle(
                        50 + (2.5 + 0.38 * k) * s,
                        52.2 + 1.1 * k,
                        0.6 + 0.04 * k,
                        6,
                        0,
                        "#F2407E",
                        "#FFC2D8",
                        0.5,
                    )
            for s in (-1, 1):  # battants vitrés
                x1, x2 = x + 9.4 * s, x + 6.6 * s
                remplir(
                    trace((x1, 60), (x1, 34.6), (x2, 36.4), (x2, 58.4)),
                    degrade(x2, 0, x1, 0, "#D8965E", "#7E4632"),
                )
                for k in range(4):
                    y = 37.0 + 5.3 * k
                    c = VERRES[(3 * k + 1) % 8]
                    remplir(
                        trace(
                            (x1 - 0.5 * s, y + 4.9),
                            (x1 - 0.5 * s, y),
                            (x2 + 0.5 * s, y + 0.5),
                            (x2 + 0.5 * s, y + 4.8),
                        ),
                        "#3E1E2E",
                    )
                    remplir(
                        trace(
                            (x + 8.0 * s, y + 0.5),
                            (x + 8.75 * s, y + 2.5),
                            (x + 8.0 * s, y + 4.7),
                            (x + 7.25 * s, y + 2.5),
                        ),
                        mix(c, "#FFFFFF", 0.2),
                    )
        trait(baie, "#7E4632", 0.9)

    def arcade():
        """Les grands arcs de carreaux aux roses, portés par les colonnes."""
        alea = random.Random(1888)
        l, bas = 14.2, RETOMBEE
        contour = [(102, -2), (102, bas)]
        for x in TRAVEES[::-1]:
            trait(ogive(x, l), rgba("#3E1236", 90), 5.0)
            trait(ogive(x, l), "#A85A56", 2.4)
            contour += [
                (x + l, bas),
                (x + l, bas - 14.0, x + 0.66 * l, bas - 20.4, x, bas - 27.4),
                (x - 0.66 * l, bas - 20.4, x - l, bas - 14.0, x - l, bas),
            ]
        ecran = trace((-2, -2), *contour, (-2, bas))
        remplir(ecran, degrade(0, 0, 0, RETOMBEE, "#C2567E", "#EE8EAA", "#FFC2BE"))
        with decoupe(ecran):
            for _ in range(nombre(95)):
                k = alea.randrange(4)
                y = alea.uniform(-1, 26)
                x = 0.5 + 33 * k + alea.uniform(-1, 1) * (1.2 + 0.021 * (27 - y) ** 2)
                c1, c2 = alea.choice(
                    (
                        ("#F2407E", "#FFD2E2"),
                        ("#FFC94E", "#FFF6C2"),
                        ("#FFFFFF", "#FFB2CE"),
                        ("#4E7EE2", "#C2DCFF"),
                    )
                )
                for a in (alea.uniform(0, 360), alea.uniform(0, 360)):
                    t = math.radians(a)
                    ovale(
                        x + 1.4 * math.cos(t),
                        y + 1.4 * math.sin(t),
                        0.75,
                        0.42,
                        "#3E9E8E",
                    )
                corolle(
                    x, y, alea.uniform(0.9, 1.5), 6, alea.uniform(0, 60), c1, c2, 0.55
                )
            for x in TRAVEES:
                for ep, c in (
                    (3.0, "#1E4E9E"),
                    (2.1, "#FFD24E"),
                    (1.6, "#1EA2B2"),
                    (0.5, "#FFF2DA"),
                ):
                    trait(ogive(x, l), c, ep)

    def colonne(x, l):
        """Colonne torse : base, fût, chapiteau en alvéoles et tailloir sous les arcs."""
        clair, moyen, sombre = "#FFF2DE", "#E2BC9E", "#96687A"
        halo(x, 65.6, 7.5, 1.4, "#2E0A2E", 190)
        fut = rect(x - l, 36, 2 * l, 27)
        remplir(fut, degrade(x - l, 0, x + l, 0, moyen, clair, moyen, sombre))
        with decoupe(fut):
            for k in range(15):  # cannelures torses
                y = 33 + 2.3 * k
                courbe(
                    x - l,
                    y + 2.8,
                    x,
                    y + 2.6,
                    x + l,
                    y - 1.8,
                    rgba("#8E5E6E", 160),
                    0.44,
                )
                courbe(
                    x - l,
                    y + 3.5,
                    x,
                    y + 3.3,
                    x + l,
                    y - 1.1,
                    rgba("#FFFFFF", 150),
                    0.3,
                )
            for dy, c in (
                (41, "#FFC21E"),
                (47, "#1E5EF2"),
                (53, "#1EB86E"),
                (59, "#FF6EB2"),
            ):
                halo(x + 0.4 * l, dy, 0.9 * l, 2.6, c, 120)
        for k in range(3):  # chapiteau
            w, y = l + 0.55 + 0.75 * k, 36.6 - 1.95 * k
            remplir(
                trace(
                    (x - w + 0.6, y),
                    (x - w, y - 2.0),
                    (x + w, y - 2.0),
                    (x + w - 0.6, y),
                ),
                degrade(x - w, 0, x + w, 0, moyen, clair, sombre),
            )
            n = 4 + k
            for i in range(n):
                px = x - w + (i + 0.5) * 2 * w / n
                remplir(
                    trace(
                        (px - 0.5, y - 0.2),
                        (px - 0.5, y - 1.1),
                        (px, y - 1.8),
                        (px + 0.5, y - 1.1),
                        (px + 0.5, y - 0.2),
                    ),
                    rgba("#A8687E", 200),
                )
        for w, y, h in (
            (l + 2.5, RETOMBEE - 0.4, 1.3),
            (l + 0.5, 62.4, 1.2),
            (l + 1.2, 63.6, 2.0),
        ):
            remplir(
                rect(x - w, y, 2 * w, h),
                degrade(x - w, 0, x + w, 0, clair, moyen, sombre),
            )
            ligne(x - w, y + 0.15, x + w, y + 0.15, "#FFFBF2", 0.3)

    # 1.3 -- Tapis et lumière --------------------------------------------------

    def sol(u, v):
        """Point du sol : u de gauche à droite, v du mur vers nous."""
        return 50 + u * (1 + 0.95 * v), 61 + 35 * v**1.12

    def tapis():
        alea = random.Random(33)
        remplir(
            rect(-1, 60.4, 102, 38),
            degrade(0, 60, 0, 95, "#7E1A32", "#B2243A", "#8E1630"),
        )

        def bande(v1, v2, c):
            remplir(trace(sol(-60, v1), sol(60, v1), sol(60, v2), sol(-60, v2)), c)

        for v1, v2, c in (
            (0.0, 0.03, "#FFD88E"),
            (0.03, 0.16, "#1E2E6E"),
            (0.16, 0.19, "#FFD88E"),
            (0.72, 0.75, "#FFD88E"),
            (0.75, 0.93, "#1E2E6E"),
            (0.93, 1.0, "#FFD88E"),
        ):
            bande(v1, v2, c)
        for v, r, pas in ((0.095, 1.0, 5.2), (0.84, 1.9, 7.4)):  # rosettes des bordures
            for k in range(-11, 12):
                x, y = sol(pas * k, v)
                if -3 < x < 103:
                    with repere(x, y, 1):
                        for a in range(0, 360, 45):
                            t = math.radians(a)
                            ovale(
                                0.62 * r * math.cos(t),
                                0.3 * r * math.sin(t),
                                0.36 * r,
                                0.2 * r,
                                ("#F2B24E", "#F27E7E")[a % 90 // 45],
                            )
                        ovale(0, 0, 0.34 * r, 0.18 * r, "#FFF2D2")
        for _ in range(nombre(150)):  # semis fleuri du champ
            u, v = alea.uniform(-52, 52), alea.uniform(0.21, 0.7)
            x, y = sol(u, v)
            r = 0.5 + 0.8 * v
            ovale(
                x,
                y,
                r,
                0.45 * r,
                alea.choice(("#F2B24E", "#FFE2C2", "#3E5EA8", "#E86E6E", "#3E9E8E")),
            )
            ovale(x, y, 0.4 * r, 0.18 * r, "#7E1A32")
        for u in (-26, 0, 26):  # médaillons
            for r, c in (
                (1.0, "#FFD88E"),
                (0.9, "#1E2E6E"),
                (0.62, "#F2B24E"),
                (0.5, "#C2304E"),
                (0.24, "#FFF2D2"),
            ):
                pts = []
                for k in range(16):
                    t = math.tau * k / 16
                    q = r * (1.0 if k % 2 == 0 else 0.8)
                    pts.append(
                        sol(u + 9.4 * q * math.cos(t), 0.455 + 0.2 * q * math.sin(t))
                    )
                remplir(trace(*pts), c)

    def lumiere():
        """Vitraux projetés au sol, et poussière dans les rayons."""
        for x, graine in ((17, 1), (83, 4)):
            for j in range(8):
                for i in range(-3, 4):
                    c = couleur_verre(i, j + 4, graine)
                    v, dv = 0.06 + 0.11 * j, 0.052
                    u = 0.86 * (x - 50) + 2.7 * i + 3.4 * v
                    du = 1.2
                    a = 235 - 12 * j
                    remplir(
                        trace(
                            sol(u, v - dv),
                            sol(u + du, v),
                            sol(u, v + dv),
                            sol(u - du, v),
                        ),
                        rgba(mix(c, "#FFFFFF", 0.12), a),
                    )
                    if detail:
                        remplir(
                            trace(
                                sol(u + 1.35, v - 0.02),
                                sol(u + 1.35 + 0.5, v + 0.045),
                                sol(u + 1.35, v + 0.09),
                                sol(u + 1.35 - 0.5, v + 0.045),
                            ),
                            rgba("#FFF6C2", a - 60),
                        )
            a, b = 0.86 * (x - 50) - 9.0, 0.86 * (x - 50) + 9.4
            for k, c in enumerate(VERRES[:5]):  # faisceaux
                y1 = 60.4 + 0.3 * k
                v = 0.94 - 0.17 * k
                faisceau = trace(
                    (x - 9.2, y1), (x + 9.2, y1), sol(b + 3 * v, v), sol(a + 3 * v, v)
                )
                remplir(
                    faisceau, degrade(0, y1, 0, sol(0, v)[1], rgba(c, 40), rgba(c, 8))
                )
        remplir(
            trace(sol(-9, 0), sol(9, 0), sol(9.4, 0.9), sol(-9.4, 0.9)),
            degrade(0, 60, 0, 92, rgba("#FFF6C2", 150), rgba("#FFF6C2", 0)),
        )
        alea = random.Random(2)
        for _ in range(nombre(90)):
            ovale(
                alea.uniform(2, 98),
                alea.uniform(24, 84),
                0.16,
                0.16,
                rgba("#FFFBE2", 190),
            )

    # 1.4 -- Chat persan -------------------------------------------------------

    def chat(x, y, e):
        clair, roux, sombre, creme = "#FFD8A2", "#F6A45A", "#C2683A", "#FFF4E2"
        alea = random.Random(7)

        def touffe(cx, cy, rx, ry, n, l, couleur, tombe=0.5):
            """Boule de poils au contour soyeux."""
            pas = math.tau / n
            segments, depart = [], None
            for k in range(n + 1):
                t = pas * k
                px, py = cx + rx * math.cos(t), cy + ry * math.sin(t)
                if depart is None:
                    depart = (px, py)
                    continue
                q = l * alea.uniform(0.6, 1.25)
                m = t - 0.35 * pas
                hx, hy = (
                    cx + (rx + q) * math.cos(m),
                    cy + (ry + q) * math.sin(m) + tombe * q,
                )
                u = t - 0.95 * pas
                segments.append(
                    (
                        cx + (rx + 0.55 * q) * math.cos(u),
                        cy + (ry + 0.55 * q) * math.sin(u),
                        hx,
                        hy,
                    )
                )
                segments.append(
                    (
                        cx + (rx + 0.1 * q) * math.cos(t),
                        cy + (ry + 0.1 * q) * math.sin(t),
                        px,
                        py,
                    )
                )
            remplir(trace(depart, *segments), couleur)

        def meches(cx, cy, rx, ry, n, l, tons, ep=0.24):
            for _ in range(nombre(n)):  # poils fins, ton sur ton
                t, q = alea.uniform(0, math.tau), math.sqrt(alea.random())
                px, py = cx + q * rx * math.cos(t), cy + q * ry * math.sin(t)
                dx, dy = l * q * math.cos(t), l * (0.5 + 0.7 * q * math.sin(t))
                courbe(
                    px,
                    py,
                    px + 0.6 * dx,
                    py + 0.4 * dy,
                    px + dx,
                    py + dy,
                    rgba(alea.choice(tons), 190),
                    ep,
                )

        with repere(x, y, e):
            halo(1, 0.4, 22, 2.6, "#3E0A1E", 220)
            # Queue en panache
            axe = lisser([(12, -4.4), (19.6, -6.4), (21.0, -14.0), (16.4, -19.6)], 5)
            for couleur, r, l in (
                (sombre, 3.9, 2.4),
                (roux, 3.2, 2.0),
                (clair, 1.7, 1.7),
            ):
                for k, (px, py) in enumerate(axe):
                    w = r * (
                        0.72 + 0.4 * math.sin(math.pi * min(1, k / len(axe) + 0.12))
                    )
                    touffe(px, py, w, w, 13, l, couleur, 0.1)
            # Corps couché
            teinte = degrade(0, -17, 0, 1, clair, roux, sombre)
            touffe(3.4, -7.6, 14.0, 6.4, 40, 2.2, sombre)
            touffe(3.0, -8.2, 13.6, 6.4, 38, 1.9, teinte)
            meches(4, -7.6, 11.6, 5.4, 150, 1.9, (clair, sombre, "#FFE6BE"))
            for px, py in (
                (5.0, -14.0),
                (8.6, -13.2),
                (12.0, -11.4),
            ):  # rayures fondues
                for k in range(6):
                    courbe(
                        px + 0.24 * k,
                        py + 1.0 * k,
                        px + 0.24 * k + 0.7,
                        py + 1.0 * k + 0.9,
                        px + 0.24 * k + 0.3,
                        py + 1.0 * k + 2.0,
                        rgba(sombre, 165),
                        0.7,
                    )
            # Pattes avant et plastron
            for px in (-10.6, -3.4):
                touffe(px, -1.7, 3.0, 1.3, 14, 0.7, "#E2A66E", 0)
                touffe(px, -1.9, 2.9, 1.2, 14, 0.6, creme, 0)
                for d in (-1.0, 0, 1.0):
                    courbe(
                        px + d, -1.2, px + d + 0.1, -0.5, px + d, -0.2, "#C2824E", 0.24
                    )
            touffe(-7, -8.4, 6.8, 4.6, 24, 2.6, "#F2C08E", 0.8)
            touffe(-7, -9.6, 6.0, 4.4, 22, 2.6, creme, 0.8)
            meches(-7, -8.6, 5.6, 4.6, 70, 2.0, ("#F2C08E", "#FFFFFF", "#FFE2BE"))
            # Oreilles
            for s in (-1, 1):
                remplir(
                    trace(
                        (-7 + 2.8 * s, -23.4),
                        (-7 + 5.0 * s, -28.6, -7 + 6.8 * s, -27.4),
                        (-7 + 8.2 * s, -23.4, -7 + 7.0 * s, -20.0),
                    ),
                    degrade(0, -28, 0, -20, roux, sombre),
                )
                remplir(
                    trace(
                        (-7 + 4.2 * s, -23.4),
                        (-7 + 5.4 * s, -26.8, -7 + 6.3 * s, -26.2),
                        (-7 + 6.9 * s, -23.4, -7 + 6.4 * s, -21.0),
                    ),
                    "#FFB2A2",
                )
                for k in range(6):
                    courbe(
                        -7 + 4.0 * s + 0.3 * k * s,
                        -21.4,
                        -7 + (4.4 + 0.4 * k) * s,
                        -23.8,
                        -7 + (4.4 + 0.56 * k) * s,
                        -25.6,
                        creme,
                        0.34,
                    )
            # Tête ronde, joues, museau plat
            touffe(-7, -17.6, 8.2, 6.4, 34, 2.0, sombre, 0.3)
            touffe(
                -7,
                -17.9,
                8.0,
                6.3,
                34,
                1.8,
                degrade(0, -25, 0, -11, roux, "#F9B670", clair),
                0.3,
            )
            meches(-7, -18.4, 7.4, 5.8, 80, 1.3, (clair, "#E2843E", "#FFE6BE"))
            for px in (-1.7, 0, 1.7):  # marques du front
                remplir(
                    trace(
                        (-7 + px - 0.36, -21.4),
                        (-7 + 1.3 * px - 0.2, -23, -7 + 1.5 * px, -24.4),
                        (-7 + 1.3 * px + 0.5, -23, -7 + px + 0.36, -21.4),
                    ),
                    rgba(sombre, 215),
                )
            for s in (-1, 1):
                for k in range(2):
                    courbe(
                        -7 + 6.0 * s,
                        -17.6 + 1.6 * k,
                        -7 + 7.4 * s,
                        -17.8 + 1.8 * k,
                        -7 + 8.6 * s,
                        -16.8 + 2.0 * k,
                        rgba(sombre, 170),
                        0.5,
                    )
                touffe(-7 + 2.0 * s, -14.4, 2.2, 1.7, 12, 0.6, creme, 0.2)
                ovale(-7 + 3.5 * s, -18.4, 2.35, 2.3, "#7E3E22")
                ovale(
                    -7 + 3.5 * s,
                    -18.4,
                    2.0,
                    2.0,
                    degrade(0, -20.4, 0, -16.6, "#E2701E", "#FFC94E"),
                )
                ovale(-7 + 3.5 * s, -18.4, 0.95, 1.45, "#160A10")
                ovale(-7 + 3.5 * s - 0.6, -19.2, 0.55, 0.56, "#FFFFFF")
                ovale(-7 + 3.5 * s + 0.6, -17.5, 0.26, 0.26, rgba("#FFFFFF", 200))
                courbe(
                    -7 + 1.3 * s,
                    -19.8,
                    -7 + 3.4 * s,
                    -21.3,
                    -7 + 5.8 * s,
                    -19.4,
                    "#6E301E",
                    0.4,
                )
            remplir(
                trace(
                    (-8.0, -17.0),
                    (-7, -17.4, -6.0, -17.0),
                    (-6.4, -15.9, -7, -15.6),
                    (-7.6, -15.9, -8.0, -17.0),
                ),
                "#F2707E",
            )
            ligne(-7, -15.7, -7, -14.7, "#8E3E3E", 0.3)
            for s in (-1, 1):
                courbe(
                    -7, -14.7, -7 + 1.0 * s, -13.7, -7 + 2.1 * s, -14.4, "#8E3E3E", 0.34
                )
                for k in range(4):
                    courbe(
                        -7 + 2.8 * s,
                        -14.4 + 0.4 * k,
                        -7 + 6.4 * s,
                        -15.6 + 0.9 * k,
                        -7 + 11.0 * s,
                        -15.4 + 1.6 * k,
                        rgba("#FFFFFF", 235),
                        0.18,
                    )
            # Taches de lumière sur le pelage
            for px, py, l, c in (
                (5.4, -10.4, 2.6, "#F2203E"),
                (10.0, -9.6, 2.6, "#1E5EF2"),
                (7.6, -6.0, 2.8, "#1EB86E"),
                (12.4, -5.4, 2.4, "#FFE21E"),
                (2.8, -6.6, 2.3, "#FF4EA2"),
                (-12.6, -7.6, 1.8, "#1EA8E2"),
                (14.6, -9.0, 2.0, "#8E3EE2"),
                (-11.4, -22.0, 1.5, "#F2203E"),
            ):
                remplir(
                    trace(
                        (px, py - 0.84 * l),
                        (px + 0.72 * l, py),
                        (px, py + 0.84 * l),
                        (px - 0.72 * l, py),
                    ),
                    rgba(c, 105),
                )

    # 1.5 -- Samovar et grenades -----------------------------------------------

    def grenade(x, y, r, ouverte=False):
        halo(x, y + 0.9 * r, 1.3 * r, 0.4 * r, "#2E0A1E", 190)
        remplir(
            trace(
                (x - 0.4 * r, y - 0.8 * r),
                (x - 0.62 * r, y - 1.5 * r),
                (x - 0.16 * r, y - 1.14 * r),
                (x, y - 1.6 * r),
                (x + 0.2 * r, y - 1.14 * r),
                (x + 0.62 * r, y - 1.46 * r),
                (x + 0.4 * r, y - 0.8 * r),
            ),
            "#C2404A",
        )
        ovale(
            x,
            y,
            r,
            0.96 * r,
            radial(x - 0.4 * r, y - 0.4 * r, 1.5 * r, "#FF9E7E", "#E2304A", "#8E1236"),
        )
        if ouverte:
            ovale(x + 0.1 * r, y + 0.04 * r, 0.8 * r, 0.74 * r, "#FFE8C2")
            alea = random.Random(9)
            for _ in range(26):
                t, d = alea.uniform(0, math.tau), 0.62 * r * math.sqrt(alea.random())
                ovale(
                    x + 0.1 * r + d * math.cos(t),
                    y + 0.04 * r + 0.92 * d * math.sin(t),
                    0.15 * r,
                    0.13 * r,
                    alea.choice(("#C2122E", "#F2304E", "#FF6E7E")),
                )

    def verre_de_the(x, y, e):
        with repere(x, y, e):
            ovale(0, 0, 3.2, 1.0, degrade(-3, 0, 3, 0, "#FFFFFF", "#8ED2E2"))
            ovale(0, -0.1, 2.0, 0.6, "#1E8EB2")
            profil = trace(
                (-1.5, -0.4),
                (-2.0, -1.8, -1.0, -3.0),
                (-1.2, -4.4, -1.8, -5.8),
                (1.8, -5.8),
                (1.2, -4.4, 1.0, -3.0),
                (2.0, -1.8, 1.5, -0.4),
                (0, 0.2, -1.5, -0.4),
            )
            remplir(profil, rgba("#FFFFFF", 130))
            with decoupe(profil):
                remplir(
                    rect(-2.4, -5.0, 4.8, 6), degrade(-2, 0, 2, 0, "#FF9E2E", "#C2481E")
                )
            trait(profil, rgba("#FFFFFF", 210), 0.2)
            ligne(-1.0, -5.4, -0.8, -3.6, rgba("#FFFFFF", 230), 0.3)
            courbe(0, -6.4, 1.2, -7.8, 0, -9.2, rgba("#FFFFFF", 150), 0.4)

    def samovar(x, y, e):
        laiton = lambda l: degrade(
            -l, 0, l, 0, "#B2682E", "#FFF2B2", "#F2B23E", "#7E3E22"
        )
        with repere(x, y, e):
            halo(0, 0.4, 9, 1.6, "#2E0A1E", 220)
            for s in (-1, 1):  # anses
                courbe(5.6 * s, -14.6, 9.8 * s, -15.6, 9.0 * s, -11.6, "#C2782E", 0.9)
                courbe(9.0 * s, -11.6, 8.6 * s, -9.6, 6.0 * s, -10.2, "#F2C25E", 0.6)
            remplir(
                trace(
                    (-5.0, 0),
                    (-4.6, -1.6),
                    (-2.6, -2.4),
                    (2.6, -2.4),
                    (4.6, -1.6),
                    (5.0, 0),
                ),
                laiton(5),
            )
            remplir(
                trace(
                    (-2.0, -2.2),
                    (-1.2, -3.6, -2.4, -5.0),
                    (2.4, -5.0),
                    (1.2, -3.6, 2.0, -2.2),
                ),
                laiton(2.4),
            )
            cuve = trace(
                (-2.6, -4.8),
                (-6.4, -8.6, -6.2, -13.6),
                (-6.0, -16.8, -4.0, -17.6),
                (4.0, -17.6),
                (6.0, -16.8, 6.2, -13.6),
                (6.4, -8.6, 2.6, -4.8),
            )
            remplir(cuve, laiton(6.2))
            with decoupe(cuve):
                for yy, c in ((-15.2, "#8E4E26"), (-8.6, "#8E4E26")):
                    courbe(-7, yy, 0, yy + 1.0, 7, yy, rgba(c, 170), 0.34)
                for k in range(7):
                    px = -5.0 + 1.67 * k
                    ovale(
                        px,
                        -11.6 + 0.5 * (1 - (px / 5) ** 2),
                        0.62,
                        1.7,
                        rgba("#8E4E26", 130),
                    )
            remplir(rect(-4.4, -18.6, 8.8, 1.2), laiton(4.4))
            remplir(
                trace((-3.6, -18.6), (-2.6, -21.0), (2.6, -21.0), (3.6, -18.6)),
                laiton(3.6),
            )
            # Théière de porcelaine
            remplir(
                trace(
                    (-2.8, -21.0),
                    (-4.2, -24.4, -1.6, -25.8),
                    (1.6, -25.8),
                    (4.2, -24.4, 2.8, -21.0),
                ),
                degrade(-3.5, 0, 3.5, 0, "#C2D8F2", "#FFFFFF", "#8EA2D8"),
            )
            courbe(3.2, -22.4, 5.0, -23.0, 5.8, -25.2, "#E2ECFA", 0.9)
            courbe(-3.2, -24.8, -5.8, -25.0, -3.2, -22.2, "#C2D8F2", 0.7)
            corolle(0, -23.4, 1.3, 6, 0, "#F2407E", "#FFC2D8", 0.5)
            ovale(0, -26.4, 1.7, 0.8, "#E2ECFA")
            ovale(0, -27.3, 0.6, 0.6, "#F2B23E")
            for dx in (-0.8, 1.0):
                courbe(
                    5.8 + dx,
                    -26.0,
                    7.4 + dx,
                    -28.4,
                    5.8 + dx,
                    -31.0,
                    rgba("#FFFFFF", 150),
                    0.5,
                )
            ligne(0, -7.6, 0, -6.0, "#7E3E22", 0.5)  # robinet
            remplir(rect(-0.8, -8.6, 1.6, 1.4), "#FFE28E")
            ligne(-1.5, -9.0, 1.5, -9.0, "#C2782E", 0.6)

    def plateau():
        ovale(17.6, 88.6, 18.0, 4.8, "#5E2A1E")
        ovale(
            17.6,
            88.0,
            18.0,
            4.7,
            degrade(0, 0, 36, 0, "#D8923E", "#FFF2B2", "#E8AE4E", "#A8622E"),
        )
        ovale(
            17.6, 88.0, 15.8, 3.9, degrade(0, 0, 36, 0, "#F2C25E", "#D89A3E", "#F2C25E")
        )
        samovar(11.4, 88.6, 0.92)
        grenade(20.8, 86.6, 2.7)
        grenade(26.4, 87.6, 2.6, True)
        verre_de_the(20.0, 91.6, 0.9)
        verre_de_the(31.4, 90.0, 0.84)
        alea = random.Random(2)
        for _ in range(12):  # pistaches
            px, py = 25.6 + alea.uniform(-2.6, 2.0), 91.2 + alea.uniform(-0.6, 0.7)
            ovale(px, py, 0.62, 0.42, "#F2DEB2")
            ovale(px + 0.1, py, 0.34, 0.2, "#8EBE3E")

    # 1.6 -- Frise et drapeau --------------------------------------------------

    def frise():
        """Bordure de tapis : botehs et rosettes."""
        remplir(rect(-1, 94.0, 102, 8), "#0E4E62")
        for y, c in ((94.0, "#FFD88E"), (99.3, "#FFD88E")):
            remplir(rect(-1, y, 102, 0.55), c)
        p = 8.4
        for k in range(13):
            x = 0.6 + p * k
            s = 1 if k % 2 else -1
            with repere(x + 4.2, 97.2, 1, 0, s):  # boteh
                for q, c in ((1.0, "#FFD88E"), (0.78, "#D2304E"), (0.42, "#FFF2D2")):
                    remplir(
                        trace(
                            (-0.4 * q, 1.75 * q),
                            (-2.5 * q, 1.5 * q, -1.9 * q, -0.3 * q),
                            (-1.3 * q, -1.9 * q, 0.9 * q, -1.9 * q),
                            (2.4 * q, -1.9 * q, 2.2 * q, -0.9 * q),
                            (0.8 * q, -1.4 * q, 1.0 * q, 0.1 * q),
                            (1.0 * q, 1.7 * q, -0.4 * q, 1.75 * q),
                        ),
                        c,
                    )
                ovale(-0.4, 0.3, 0.3, 0.3, "#0E4E62")
            corolle(x, 97.1, 1.5, 8, 0, "#F2B24E", "#FFF2D2", 0.5)
            ovale(x, 97.1, 0.44, 0.44, "#D2304E")

    def drapeau():
        l, h = 21.0, 12.0
        u = l / 630
        with cadre_drapeau(l, h):
            for k, c in enumerate(("#239F40", "#FFFFFF", "#DA0000")):
                remplir(rect(0, k * h / 3, l, h / 3 + 0.05), c)
            # Bandeaux de calligraphie
            signes = (
                (0, 1, 26, 1),
                (1, 10, 1, 5),
                (1, 5, 9, 5),
                (9, 5, 9, 9),
                (9, 9, 17, 9),
                (17, 9, 17, 5),
                (17, 5, 12, 5),
                (26, 9, 21, 9),
                (21, 9, 21, 5),
                (21, 5, 29, 5),
                (29, 0, 29, 9),
                (29, 9, 37, 9),
                (37, 9, 37, 0),
                (33, 0, 33, 9),
            )
            for y in (100.4, 245.6):
                bande = QPainterPath()
                for k in range(11):
                    for x1, y1, x2, y2 in signes:
                        bande.moveTo((8.4 + 56 * k + 1.4 * x1) * u, (y + 1.4 * y1) * u)
                        bande.lineTo((8.4 + 56 * k + 1.4 * x2) * u, (y + 1.4 * y2) * u)
                trait(bande, "#FFFFFF", 2.4 * u)
            # Emblème
            for s in (-1, 1):
                with repere(l / 2, h / 2, 45 * u, 0, s):
                    rouge = "#DA0000"
                    remplir(
                        trace(
                            (0.40, -0.775),
                            (0.93, -0.55, 1.016, -0.016),
                            (1.03, 0.42, 0.602, 0.67),
                            (1.10, -0.07, 0.444, -0.74),
                        ),
                        rouge,
                    )
                    remplir(
                        trace(
                            (0.334, -0.749),
                            (0.62, -0.46, 0.656, -0.047),
                            (0.50, 1.01, -0.557, 0.834),
                            (-0.508, 0.835),
                            (0.865, 0.549, 0.334, -0.749),
                        ),
                        rouge,
                    )
                    remplir(
                        trace(
                            (0, -0.81),
                            (0.03, -0.73, 0.12, -0.714),
                            (0.079, 0.892),
                            (0, 1.0),
                        ),
                        rouge,
                    )
                    remplir(
                        trace(
                            (0, -0.87),
                            (0.24, -0.82, 0.262, -0.944),
                            (0.25, -1.0),
                            (0.13, -0.86, 0, -0.97),
                        ),
                        rouge,
                    )

    # 1.7 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        for x in TRAVEES:
            voute(x)
            mur(x)
        vitrail(TRAVEES[0], 1)
        porte_ouverte(TRAVEES[1])
        vitrail(TRAVEES[2], 4)
        arcade()
        tapis()
        lumiere()
        for x in (0.5, 33.5, 66.5, 99.5):
            colonne(x, 2.2)
        plateau()
        chat(72.0, 91.8, 1.02)
        frise()
        assombrir_bords("#2E0A2E", 85)
        drapeau()
    finally:
        painter.restore()
