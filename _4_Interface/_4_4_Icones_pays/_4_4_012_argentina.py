################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.012 – Argentine                                                          #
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


def draw_argentina_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    À La Boca, un promeneur de chiens de Buenos Aires se laisse prendre par le tango, toutes ses
    laisses encore à la ceinture ; un beagle chante avec le bandonéon. Au bout de la rue, l'Obélisque,
    le glacier Perito Moreno et le Fitz Roy sous un soleil de Mai. Fleurs de ceibo ; frise en fileteado.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (73.0, 17.6)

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

    # 1.2 -- Ciel du soir, Fitz Roy et glacier ---------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 60),
            degrade(0, 0, 0, 46, "#2E5EA8", "#6EA2D2", "#F2C6B2", "#FFD69A"),
        )
        x, y = SOLEIL
        rayons(x, y, 22, 90, "#FFF2C2", 60)
        halo(x, y, 24, 22, "#FFF2B2", 235)
        for k in range(32):  # soleil de Mai : rayons droits et ondulés
            with repere(x, y, 1, 11.25 * k):
                if k % 2:
                    remplir(trace((0, -0.9), (9.6, 0), (0, 0.9)), "#FFB62E")
                else:
                    trait(
                        trace(
                            (4.0, 0),
                            (5.4, -1.0, 6.6, 0),
                            (7.8, 1.0, 9.2, 0),
                            ferme=False,
                        ),
                        "#FF9E1E",
                        0.6,
                    )
        ovale(
            x,
            y,
            5.2,
            5.2,
            radial(x - 1.4, y - 1.6, 7.4, "#FFF6C2", "#FFD23E", "#FFAE1E"),
        )
        alea = random.Random(9)
        for cx, cy, l, h in (
            (36.0, 9.0, 6.0, 2.4),
            (92.0, 26.0, 7.0, 2.6),
            (31.0, 25.0, 4.6, 1.8),
        ):
            nuage(cx, cy, l, h, "#FFFFFF", "#FFE2C2", "#D29EB2", alea, 18)

    def tour(x, l, haut, base, alea):
        """Tour de granite aux parois verticales, dorée du côté du soleil."""
        h = base - haut
        contour = trace(
            (x - 1.5 * l, base),
            (x - 0.96 * l, haut + 0.52 * h),
            (x - 0.72 * l, haut + 0.24 * h),
            (x - 0.5 * l, haut + 0.17 * h),
            (x - 0.3 * l, haut + 0.04 * h),
            (x, haut),
            (x + 0.26 * l, haut + 0.05 * h),
            (x + 0.44 * l, haut + 0.2 * h),
            (x + 0.7 * l, haut + 0.28 * h),
            (x + 0.86 * l, haut + 0.56 * h),
            (x + 1.4 * l, base),
        )
        remplir(
            contour,
            degrade(x - l, 0, x + l, 0, "#6E5A92", "#A87E9E", "#F29E7E", "#FFCE92"),
        )
        with decoupe(contour):
            for _ in range(nombre(5 + 5 * l)):
                u, y = alea.uniform(-1, 0.95), alea.uniform(haut, base - 0.2 * h)
                w, q = alea.uniform(0.08, 0.2) * l, alea.uniform(0.2, 0.5) * h
                c = (
                    alea.choice(("#5E4A86", "#8E6A9A"))
                    if u < 0.05
                    else alea.choice(("#FFE2AE", "#D27E76", "#FFB286"))
                )
                remplir(
                    trace(
                        (x + u * l, y),
                        (x + u * l + w, y - 0.04 * h),
                        (x + u * l + 1.2 * w, y + 0.8 * q),
                        (x + u * l + 0.3 * w, y + q),
                    ),
                    rgba(c, 130),
                )
            for _ in range(nombre(2 + 1.6 * l)):  # neige sur les vires
                u, y = alea.uniform(-0.8, 0.8), alea.uniform(haut + 0.2 * h, base)
                q = alea.uniform(0.1, 0.28) * l
                remplir(
                    trace(
                        (x + u * l - q, y + 0.5 * q),
                        (x + u * l, y - 0.1 * q),
                        (x + u * l + q, y - 0.7 * q),
                        (x + u * l + 0.4 * q, y + 0.5 * q),
                    ),
                    "#FFF6F2" if u > 0 else "#D2C6EA",
                )
            remplir(
                trace(
                    (x - 0.5 * l, haut + 0.1 * h),
                    (x, haut - 0.1),
                    (x + 0.3 * l, haut + 0.06 * h),
                    (x, haut + 0.08 * h),
                    (x - 0.3 * l, haut + 0.13 * h),
                ),
                "#FFFBF6",
            )

    def patagonie():
        """Aiguilles du Fitz Roy, puis mur de glace du Perito Moreno."""
        alea = random.Random(1952)
        for x, l, haut, base in (
            (36.6, 3.0, 17.4, 36),
            (61.2, 3.6, 17.0, 36),
            (66.4, 3.0, 23.0, 36),
            (31.6, 2.4, 25.0, 36),
            (50.6, 8.0, 8.4, 38),
        ):
            tour(x, l, haut, base, alea)
        montagne(
            [
                (20, 40),
                (27, 32.6),
                (32, 36.0),
                (39, 29.0),
                (43, 32.0),
                (47, 29.2),
                (53, 33.6),
                (58, 28.2),
                (63, 32.4),
                (69, 27.6),
                (75, 32.0),
                (84, 38),
            ],
            44,
            "#F2A67E",
            "#7E5E8E",
            alea,
            ("#FFF6EE", "#BEB2DC"),
            37.0,
            1.0,
        )
        brume(30, 12, "#FFE2D2", 170)
        mur = trace(
            (18, 53),
            (18, 41.4),
            (26, 39.6),
            (34, 40.4),
            (42, 38.4),
            (50, 39.4),
            (58, 37.8),
            (66, 39.4),
            (74, 38.0),
            (84, 40.4),
            (84, 53),
        )
        remplir(mur, degrade(0, 38, 0, 52, "#FFFFFF", "#C2E8F6", "#5EB6DE", "#2E86BE"))
        with decoupe(mur):
            for _ in range(nombre(90)):
                x, y = alea.uniform(18, 84), alea.uniform(38.4, 47)
                l, h = alea.uniform(0.5, 1.7), alea.uniform(2.4, 7)
                remplir(
                    trace(
                        (x, y + h),
                        (x + 0.15 * l, y),
                        (x + 0.7 * l, y - 0.8),
                        (x + l, y + h),
                    ),
                    rgba(
                        alea.choice(("#FFFFFF", "#E2F6FC", "#4EA6D6", "#8ED2EA")), 150
                    ),
                )
            ligne(18, 41.6, 84, 40.4, rgba("#FFFFFF", 120), 0.8)
        remplir(rect(14, 50.6, 74, 7), degrade(0, 50.6, 0, 57, "#8EDCE2", "#3E9EB6"))
        vagues(51, 57, ("#E2FAF6", "#2E7E9E"), alea, 70, 20, 82)
        for x, y, r in ((36, 53.4, 1.6), (70, 53.0, 1.3), (44, 55.2, 1.1)):
            remplir(
                trace(
                    (x - r, y),
                    (x - 0.4 * r, y - 0.9 * r),
                    (x + 0.2 * r, y - 0.6 * r),
                    (x + 0.7 * r, y - 1.1 * r),
                    (x + 1.2 * r, y),
                ),
                "#F2FCFF",
            )

    def obelisque(x):
        remplir(
            rect(x - 2.2, 53.4, 4.4, 3.4),
            degrade(x - 2.2, 0, x + 2.2, 0, "#B2A2B6", "#FFF2E2"),
        )
        remplir(trace((x - 1.7, 54), (x - 1.15, 23.0), (x, 20.4), (x, 54)), "#C6B2C2")
        remplir(trace((x, 54), (x, 20.4), (x + 1.15, 23.0), (x + 1.7, 54)), "#FFF6E6")
        remplir(rect(x - 0.2, 25.0, 0.5, 1.0), "#5E4E6E")

    # 1.3 -- Caminito ----------------------------------------------------------

    def lettres(texte, x, y, h, c, ep):
        """Capitales en lignes brisées."""
        formes = {
            "A": (((0, 4), (1.1, 0), (2.2, 4)), ((0.45, 2.7), (1.75, 2.7))),
            "C": (
                (
                    (2.1, 0.7),
                    (1.5, 0),
                    (0.6, 0),
                    (0, 0.8),
                    (0, 3.2),
                    (0.6, 4),
                    (1.5, 4),
                    (2.1, 3.3),
                ),
            ),
            "I": (((1.1, 0), (1.1, 4)),),
            "M": (((0, 4), (0, 0), (1.2, 2.2), (2.4, 0), (2.4, 4)),),
            "N": (((0, 4), (0, 0), (2, 4), (2, 0)),),
            "O": (
                (
                    (0.6, 0),
                    (1.5, 0),
                    (2.1, 0.8),
                    (2.1, 3.2),
                    (1.5, 4),
                    (0.6, 4),
                    (0, 3.2),
                    (0, 0.8),
                    (0.6, 0),
                ),
            ),
            "T": (((0, 0), (2.2, 0)), ((1.1, 0), (1.1, 4))),
        }
        for signe in texte:
            for points in formes[signe]:
                trait(
                    trace(
                        *[(x + px * h / 4, y + py * h / 4) for px, py in points],
                        ferme=False
                    ),
                    c,
                    ep,
                )
            x += 0.78 * h

    def facade(x, y, l, h, mur, cadre, pas=0.9):
        """Maison de tôle ondulée, repeinte avec les restes du port."""
        remplir(
            rect(x, y, l, h),
            degrade(
                x, 0, x + l, 0, mix(mur, "#FFFFFF", 0.2), mur, mix(mur, "#2E1E4E", 0.25)
            ),
        )
        for d, c, ep in (
            (0.5, rgba(mix(mur, "#1E1238", 0.45), 110), 0.18),
            (0.75, rgba("#FFFFFF", 90), 0.16),
        ):
            ondes = QPainterPath()
            for k in range(int(l / pas)):
                ondes.moveTo(x + pas * (k + d), y)
                ondes.lineTo(x + pas * (k + d), y + h)
            trait(ondes, c, ep)
        remplir(rect(x - 0.4, y - 1.0, l + 0.8, 1.5), cadre)
        remplir(rect(x - 0.4, y + 0.3, l + 0.8, 0.4), rgba("#1E1238", 90))

    def fenetre(x, y, l, h, cadre, volet, fleurs=False):
        remplir(rect(x - 0.6, y - 0.6, l + 1.2, h + 1.2), cadre)
        remplir(rect(x, y, l, h), degrade(0, y, 0, y + h, "#4E3E6E", "#FFC96E"))
        for s in (0, 1):
            vx = x - 0.42 * l if s == 0 else x + l
            remplir(rect(vx, y - 0.2, 0.42 * l, h + 0.4), volet)
            lames = QPainterPath()
            for k in range(int(h / 0.7)):
                lames.moveTo(vx + 0.2, y + 0.4 + 0.7 * k)
                lames.lineTo(vx + 0.42 * l - 0.2, y + 0.4 + 0.7 * k)
            trait(lames, rgba("#1E1238", 90), 0.18)
        ligne(x + l / 2, y, x + l / 2, y + h, cadre, 0.4)
        if fleurs:
            alea = random.Random(int(100 * x))
            for k in range(9):
                ovale(
                    x - 0.6 + (l + 1.2) * k / 8,
                    y + h + 0.4 + alea.uniform(-0.5, 0.3),
                    0.72,
                    0.62,
                    alea.choice(("#4E9E4E", "#F2387E", "#FFD23E", "#6EB25E")),
                )

    def balcon(x, y, l, c):
        for k in range(int(l / 0.9) + 1):
            ligne(x + 0.9 * k, y - 3.4, x + 0.9 * k, y, c, 0.3)
        remplir(rect(x - 0.4, y - 3.8, l + 0.8, 0.7), c)
        remplir(rect(x - 0.6, y, l + 1.2, 0.9), c)

    def rue():
        """Pavés, façades de La Boca et guirlande d'ampoules."""
        alea = random.Random(1959)
        remplir(
            rect(-1, 56, 102, 46),
            degrade(0, 56, 0, 93, "#D2A2A2", "#A87E96", "#6E5278"),
        )
        paves = {}
        for j in range(17):
            y = 57 + 36 * (j / 16) ** 1.5
            h = 0.7 + 2.1 * (j / 16)
            l = 1.5 * h
            for k in range(int(104 / l)):
                centre_pave = QPointF(
                    -2 + l * (k + 0.5 * (j % 2)) + alea.uniform(-0.1, 0.1), y
                )
                teinte = alea.choice(("#E2B2A6", "#C294A2", "#8E6A8A", "#B286A0"))
                paves.setdefault(teinte, QPainterPath()).addEllipse(
                    centre_pave, 0.45 * l, 0.42 * h
                )
        for teinte, lot in paves.items():
            remplir(lot, rgba(teinte, 170))
        # À gauche, la maison d'angle
        facade(-1, 22.0, 13.4, 19.6, "#F27EA2", "#2EA6A2")
        facade(-1, 42.6, 13.4, 18.6, "#FFC92E", "#2E7EB2")
        facade(13.0, 25.0, 12.4, 17.0, "#2EB2BE", "#F2502E")
        facade(13.0, 43.0, 12.4, 17.4, "#E2503E", "#FFD23E")
        fenetre(2.8, 27.0, 4.6, 9.0, "#FFF2D2", "#2E8E6E")
        fenetre(16.8, 30.0, 4.4, 7.6, "#FFF2D2", "#FFC92E", True)
        balcon(0.2, 39.8, 10.4, "#1E5E8E")
        remplir(rect(0.0, 44.0, 24.4, 4.4), "#FFF2D2")
        remplir(rect(0.5, 44.5, 23.4, 3.4), "#1E5E8E")
        lettres("CAMINITO", 4.9, 45.0, 2.4, "#FFE28E", 0.44)
        fenetre(16.6, 51.0, 4.6, 6.0, "#FFF2D2", "#2E9E6E")
        # À droite, l'enfilade
        facade(75.0, 27.0, 9.6, 34.0, "#5EB26E", "#FFD23E")
        facade(84.8, 21.0, 16.6, 19.0, "#F28E2E", "#1E7EB2")
        facade(84.8, 41.0, 16.6, 20.0, "#4E8ED2", "#F2387E")
        fenetre(77.8, 32.0, 3.6, 6.4, "#FFF2D2", "#F2502E", True)
        fenetre(77.8, 44.4, 3.6, 7.0, "#FFF2D2", "#F2502E")
        fenetre(90.4, 26.4, 5.2, 8.4, "#FFF2D2", "#1E9E92")
        balcon(87.0, 39.4, 12.6, "#8E2A5E")
        for k, (d, c) in enumerate(
            ((0.4, "#FFFFFF"), (3.2, "#F2387E"), (6.0, "#FFE23E"), (8.8, "#6ECAEA"))
        ):  # lessive
            remplir(
                trace(
                    (87.4 + d, 36.0),
                    (89.6 + d, 36.0),
                    (89.8 + d, 39.2),
                    (88.5 + d, 38.6, 87.2 + d, 39.3),
                ),
                c,
            )
        for a, b, creux in (
            ((11, 22.0), (86, 21.4), 8.0),
            ((24, 26.0), (76, 28.0), 7.0),
        ):
            fil = trace(a, ((a[0] + b[0]) / 2, a[1] + 2 * creux, *b), ferme=False)
            trait(fil, rgba("#2E1E4E", 170), 0.2)
            for k in range(1, 15):
                p = fil.pointAtPercent(k / 15)
                halo(p.x(), p.y() + 0.8, 1.7, 1.7, "#FFF2A2", 190)
                ovale(
                    p.x(),
                    p.y() + 0.8,
                    0.52,
                    0.66,
                    ("#FFFBE2", "#FF9EB6", "#B2F2FF", "#FFE27E")[k % 4],
                )

    def ceibo():
        """Branche de ceibo, la fleur nationale."""
        alea = random.Random(1942)
        branche(
            [(102, 3.4), (92, 5.0), (83.4, 3.0)],
            (0.9, 0.6, 0.3),
            "#4E3440",
            "#8E6450",
            "#D29E72",
        )
        for x, y, a, l in (
            (97, 3.8, 100, 7.6),
            (92, 4.4, -40, 6.0),
            (91, 5.0, 128, 7.0),
            (86, 3.4, 160, 6.4),
            (87, 3.6, -70, 5.0),
            (99, 3.6, 40, 6.4),
            (84, 3.0, 200, 5.4),
        ):
            feuille(
                x,
                y,
                a,
                l,
                0.3 * l,
                alea.choice(("#2E7E4E", "#4E9E4E", "#3E8E5E")),
                "#C2E28E",
            )
        for x, y, n in ((95.0, 5.4, 7), (87.6, 4.4, 6)):
            ligne(x, y - 0.6, x - 0.4, y + 9.0, "#8E2A36", 0.36)
            for k in range(n):
                s, py = 1 if k % 2 else -1, y + 1.6 + 1.24 * k
                with repere(x - 0.04 * k, py, 1.05 - 0.05 * k, 0, s):
                    remplir(
                        trace(
                            (0, 0),
                            (1.4, -1.8, 3.8, -0.8),
                            (4.8, 1.0, 3.2, 3.0),
                            (1.0, 2.4, 0, 0),
                        ),
                        degrade(0, -1, 4, 3, "#FF6E5E", "#E2203E", "#9E1236"),
                    )
                    courbe(0.4, 0.2, 2.6, 0.2, 3.3, 2.6, "#FFB2A2", 0.22)

    # 1.4 -- Le tango ----------------------------------------------------------

    def profil(peau, ombre):
        """Visage de profil, tourné vers la droite."""
        tete = trace(
            (-0.8, -3.9),
            (1.6, -4.1, 2.2, -2.6),
            (2.3, -1.6, 2.5, -1.2),
            (3.2, -0.2, 3.9, 0.6),
            (3.4, 1.1, 2.8, 1.0),
            (3.0, 1.4, 3.3, 1.7),
            (3.0, 2.0, 3.1, 2.4),
            (2.8, 2.6, 2.9, 3.0),
            (2.6, 4.1, 1.2, 4.0),
            (-0.4, 3.8, -1.4, 2.4),
            (-3.2, 1.2, -3.0, -1.4),
            (-2.6, -3.6, -0.8, -3.9),
        )
        remplir(tete, degrade(-3, -2, 3, 3, mix(peau, "#FFE8C2", 0.2), peau, ombre))
        ovale(-0.9, 0.4, 0.62, 0.95, ombre)
        ovale(-0.8, 0.4, 0.36, 0.62, peau)

    def danseur_derriere(x, y, e):
        """Bras des mains jointes, passés derrière les têtes."""
        with repere(x, y, e):
            bras = ruban(
                lisser([(-1, -41), (8, -46.4), (17.0, -51.6)], 9), (2.2, 1.8, 1.3)
            )
            remplir(bras, degrade(0, -52, 0, -42, "#F2F2FA", "#C6C2DA"))
            bras = ruban(
                lisser([(9.4, -39.4), (16.4, -43.0), (17.8, -51.4)], 9),
                (1.7, 1.35, 0.95),
            )
            remplir(bras, degrade(9, 0, 19, 0, "#E2A27E", "#FFD0A6"))
            ovale(17.6, -52.2, 1.5, 1.3, "#E2A67E")
            for k in range(4):
                ovale(
                    16.6 + 0.62 * k,
                    -52.8 + 0.1 * k,
                    0.42,
                    0.85,
                    "#FFCEA2" if k % 2 else "#F2B68E",
                )

    def soulier(x, y, angle, e, sens, c1, c2):
        with repere(x, y, e, angle, sens):
            remplir(
                trace(
                    (-1.8, -2.0),
                    (1.0, -2.0),
                    (2.0, -0.9, 4.4, -0.5),
                    (5.0, 0.1, 4.6, 0.7),
                    (-1.9, 0.7),
                ),
                c1,
            )
            remplir(
                trace((2.2, -0.95), (4.4, -0.5), (5.0, 0.1, 4.6, 0.7), (2.4, 0.7)), c2
            )
            ligne(-1.8, 0.7, 4.5, 0.7, "#1A1020", 0.34)

    def couple(x, y, e):
        """Elle s'étire, il fléchit : un pas de tango."""
        noir, gris, nuit = "#2A2440", "#4A4268", "#161028"
        with repere(x, y, e):
            halo(8, 0.4, 27, 2.4, "#2E1238", 210)
            # Jambe arrière du danseur
            jambe = ruban(
                lisser([(-4.6, -26), (-9.4, -13.6), (-14.4, -2.0)], 9), (3.5, 2.7, 1.8)
            )
            remplir(jambe, degrade(-15, 0, -2, 0, nuit, noir))
            soulier(-14.8, -0.7, 6, 1.0, 1, "#FFF6EA", "#1A1424")
            # Jambe d'appui et jambe étirée de la danseuse
            peau = degrade(6, 0, 34, 0, "#FFD0A6", "#F2B68E", "#D28E6E")
            remplir(
                ruban(
                    lisser([(13.0, -25), (10.8, -12.6), (12.0, -2.6)], 9),
                    (3.0, 1.9, 0.9),
                ),
                degrade(8, 0, 15, 0, "#FFD0A6", "#D28E6E"),
            )
            remplir(
                ruban(
                    lisser([(14.4, -24), (22.8, -12.6), (32.0, -2.4)], 9),
                    (3.4, 2.1, 0.85),
                ),
                peau,
            )
            for px, py, a in ((11.8, -1.0, -10), (32.6, -1.0, 40)):  # escarpins
                with repere(px, py, 1, 0, -1 if px < 20 else 1):
                    remplir(
                        trace(
                            (-1.5, -2.2),
                            (0.8, -1.8),
                            (3.6, 0.5),
                            (3.4, 1.0),
                            (1.6, 0.9),
                            (-0.6, -0.4),
                            (-1.1, 1.0),
                            (-1.6, 1.0),
                        ),
                        "#C2123E",
                    )
            # Robe rouge
            jupe = trace(
                (8.4, -29),
                (6.2, -22, 5.4, -12.0),
                (4.8, -8.6, 7.4, -7.0),
                (11.0, -9.6, 14.2, -7.4),
                (18.0, -3.6, 23.4, -4.6),
                (27.4, -5.0, 28.8, -3.4),
                (25.6, -14.0, 19.2, -22.0),
                (17.6, -26.0, 16.6, -29.4),
            )
            remplir(
                jupe,
                degrade(5, -28, 27, -4, "#FF5E5E", "#E2183E", "#B20E3A", "#7E0E3A"),
            )
            with decoupe(jupe):
                for k, (a, b, c, d) in enumerate(
                    (
                        (9.6, -28, 8.0, -7),
                        (11.6, -27, 12.6, -6),
                        (13.6, -27, 18.0, -4),
                        (15.4, -27, 23.4, -3.6),
                        (16.6, -26, 27.0, -3.6),
                    )
                ):
                    courbe(
                        a,
                        b,
                        (a + c) / 2 - 0.6,
                        (b + d) / 2 - 1.4,
                        c,
                        d,
                        rgba("#6E0A32" if k % 2 else "#FF9E8E", 170),
                        0.55,
                    )
            trait(
                trace(
                    (7.4, -7.0),
                    (11.0, -9.6, 14.2, -7.4),
                    (18.0, -3.6, 23.4, -4.6),
                    (27.4, -5.0, 28.8, -3.4),
                    ferme=False,
                ),
                "#FFB2A2",
                0.34,
            )
            buste = trace(
                (5.6, -39.6),
                (4.0, -35.6, 6.4, -31.6),
                (8.0, -29.6, 8.2, -27.4),
                (13.0, -25.4, 17.2, -27.6),
                (15.6, -32.6, 12.6, -36.8),
                (11.0, -40.2, 8.8, -40.4),
            )
            remplir(buste, degrade(4, -40, 16, -27, "#FF6E62", "#E2183E", "#D2163E"))
            courbe(8.0, -28.0, 12.6, -25.6, 17.3, -27.9, "#FFB2A2", 0.5)
            remplir(
                trace(
                    (8.6, -40.6),
                    (12.4, -37.4),
                    (14.6, -33.6),
                    (12.0, -35.2, 9.6, -37.6),
                ),
                degrade(8, 0, 15, 0, "#FFCEA2", "#D8966E"),
            )  # dos nu
            # Jambe avant et buste du danseur
            jambe = ruban(
                lisser([(-3.6, -26), (2.6, -13.6), (0.6, -2.0)], 9), (4.0, 2.9, 1.9)
            )
            remplir(jambe, degrade(-6, 0, 5, 0, nuit, noir, gris))
            soulier(0.6, -0.7, 0, 1.05, 1, "#FFF6EA", "#1A1424")
            gilet = trace(
                (-6.8, -40.8),
                (-8.4, -32.6, -7.8, -24.4),
                (-3.6, -22.8, 0.8, -24.2),
                (3.2, -30.0, 3.4, -36.0),
                (3.0, -41.4, -0.6, -42.6),
                (-4.0, -42.8, -6.8, -40.8),
            )
            remplir(gilet, degrade(-8, 0, 4, 0, nuit, noir, gris))
            for a in (0.0, 1.5, 3.0):
                courbe(
                    -6.0 + a,
                    -40.6,
                    -7.2 + a,
                    -32,
                    -6.4 + a,
                    -24.6,
                    rgba("#8E86B2", 90),
                    0.2,
                )
            remplir(
                trace(
                    (-8.2, -26.4),
                    (-3.4, -24.4, 1.4, -26.2),
                    (1.0, -23.6),
                    (-3.4, -21.8, -8.0, -23.8),
                ),
                "#8E4E2E",
            )  # ceinture
            ovale(-7.6, -24.8, 0.9, 0.9, "#FFE28E")
            ovale(-7.6, -24.8, 0.46, 0.46, "#8E4E2E")
            # Têtes
            remplir(
                trace((-2.6, -44.6), (1.2, -45.0), (1.6, -40.8), (-3.0, -40.6)),
                "#C27E5A",
            )
            remplir(
                trace(
                    (-3.6, -42.6),
                    (0.2, -41.0, 2.4, -42.4),
                    (2.2, -40.4),
                    (-1.0, -39.4, -4.2, -40.8),
                ),
                "#FFFFFF",
            )
            with repere(-0.4, -47.6, 1.0, 8):
                profil("#E2A67E", "#B2714E")
                remplir(
                    trace(
                        (-0.4, -3.8),
                        (-3.6, -4.0, -3.5, -0.6),
                        (-3.4, 1.4, -1.9, 2.0),
                        (-1.7, 0.2, -0.7, -1.0),
                        (-0.2, -2.4, 2.2, -2.8),
                        (1.6, -4.2),
                    ),
                    "#241A30",
                )
                courbe(1.0, -1.2, 1.7, -1.6, 2.4, -1.3, "#241A30", 0.34)
                courbe(1.2, -0.5, 1.7, -0.1, 2.2, -0.4, "#241A30", 0.3)
                courbe(1.6, 1.4, 2.4, 1.0, 3.1, 1.4, "#241A30", 0.42)
                courbe(1.7, 2.1, 2.4, 2.5, 3.0, 2.0, "#8E3E36", 0.28)
                # Feutre
                remplir(
                    trace(
                        (-3.6, -2.7),
                        (-3.9, -6.6, -2.4, -7.2),
                        (-0.6, -6.4, 1.0, -7.4),
                        (2.8, -7.0, 2.9, -3.3),
                        (0, -2.0, -3.6, -2.7),
                    ),
                    degrade(-4, 0, 3, 0, nuit, noir, gris),
                )
                remplir(
                    trace(
                        (-3.6, -2.7),
                        (-3.7, -4.0),
                        (0, -3.2, 2.9, -4.5),
                        (2.9, -3.2),
                        (0, -2.0, -3.6, -2.7),
                    ),
                    "#E2183E",
                )
                remplir(
                    trace(
                        (-5.6, -1.6),
                        (-4.0, -3.4, 0.4, -3.0),
                        (3.6, -3.4, 5.8, -3.0),
                        (4.4, -1.8, 0.6, -1.9),
                        (-3.0, -1.6, -5.6, -1.6),
                    ),
                    degrade(-6, 0, 6, 0, nuit, gris),
                )
            remplir(
                trace((6.8, -42.8), (9.6, -43.4), (10.8, -38.4), (6.6, -38.0)),
                "#F2B68E",
            )
            with repere(9.4, -45.6, 0.95, -12, -1):
                profil("#FFCEA2", "#D8966E")
                remplir(
                    trace(
                        (1.9, -3.0),
                        (0.8, -4.9, -1.6, -4.4),
                        (-4.4, -3.4, -3.6, 0.0),
                        (-3.2, 1.8, -1.6, 2.0),
                        (-1.8, 0.0, -0.4, -0.8),
                        (0.6, -2.4, 1.9, -3.0),
                    ),
                    degrade(0, -5, 0, 2, "#6E3E34", "#3A1E26"),
                )
                ovale(-4.0, 0.6, 1.9, 1.8, radial(-4.4, 0.0, 2.2, "#7E4A3A", "#3A1E26"))
                courbe(1.0, -1.5, 1.7, -1.9, 2.3, -1.4, "#4E2A2A", 0.26)
                courbe(1.0, -0.6, 1.6, 0.0, 2.2, -0.4, "#2E1620", 0.36)
                remplir(
                    trace(
                        (2.4, 1.6),
                        (3.0, 1.3, 3.3, 1.7),
                        (3.1, 2.1, 3.1, 2.4),
                        (2.6, 2.5, 2.4, 1.6),
                    ),
                    "#D2143E",
                )
                halo(1.4, 1.0, 1.1, 0.8, "#FF7E6E", 110)
                for k in range(5):
                    a = math.radians(72 * k)
                    ovale(
                        -2.9 + 0.95 * math.cos(a),
                        -2.4 + 0.95 * math.sin(a),
                        0.72,
                        0.72,
                        "#FF3E4E",
                    )
                ovale(-2.9, -2.4, 0.5, 0.5, "#FFE27E")
                ovale(-0.9, 1.7, 0.36, 0.5, "#FFD23E")
            # Bras de devant : lui à la taille, elle à l'épaule
            bras = ruban(
                lisser([(-3.4, -39.6), (3.4, -33.8), (11.0, -32.8)], 10),
                (2.7, 2.1, 1.3),
            )
            bras.addEllipse(QPointF(-3.4, -39.4), 2.7, 2.7)
            bras.setFillRule(Qt.FillRule.WindingFill)
            remplir(bras, degrade(0, -42, 0, -30, "#FFFFFF", "#E6E2F2", "#A8A2C6"))
            ovale(11.8, -32.8, 1.3, 1.25, "#E2A67E")
            for k in range(4):
                ligne(
                    12.0,
                    -33.6 + 0.58 * k,
                    14.3,
                    -34.0 + 0.7 * k,
                    "#E2A67E" if k % 2 else "#D2946E",
                    0.6,
                )
            bras = ruban(
                lisser([(8.8, -39.0), (2.6, -37.0), (-4.2, -41.0)], 10),
                (1.65, 1.25, 0.85),
            )
            bras.addEllipse(QPointF(8.8, -39.0), 1.65, 1.65)
            bras.setFillRule(Qt.FillRule.WindingFill)
            remplir(bras, degrade(0, -41, 0, -36, "#FFDCB6", "#F2B68E", "#D28E6E"))
            for k in range(4):
                ligne(
                    -4.2,
                    -41.6 + 0.5 * k,
                    -6.4,
                    -42.0 + 0.62 * k,
                    "#FFCEA2" if k % 2 else "#F2B68E",
                    0.52,
                )

    # 1.5 -- La meute ----------------------------------------------------------

    def chien(
        x,
        y,
        e,
        robe,
        ombre,
        museau,
        oreilles,
        collier,
        taches=None,
        langue=False,
        incline=0.0,
        houppes=False,
    ):
        """Chien assis de face."""
        alea = random.Random(int(37 * x))
        with repere(x, y, e):
            halo(0, 0.2, 8.4, 1.6, "#2E1238", 200)
            courbe(4.6, -1.6, 10.4, -1.0, 9.6, -6.4, ombre, 1.6)
            corps = trace(
                (-3.4, -15),
                (-6.0, -9.0, -7.4, -3.6),
                (-7.8, 0.4, -4.4, 0.4),
                (4.4, 0.4),
                (7.8, 0.4, 7.4, -3.6),
                (6.0, -9.0, 3.4, -15),
            )
            remplir(corps, degrade(-7, 0, 7, 0, ombre, robe, robe, ombre))
            with decoupe(corps):
                halo(0, -8.4, 3.6, 5.6, museau, 220)
                if taches:
                    for _ in range(20):
                        ovale(
                            alea.uniform(-7, 7),
                            alea.uniform(-14, 0),
                            alea.uniform(0.5, 1.0),
                            alea.uniform(0.45, 0.85),
                            taches,
                        )
            for s in (-1, 1):
                remplir(
                    trace(
                        (0.6 * s, -9.6),
                        (4.2 * s, -9.0),
                        (3.7 * s, -0.6),
                        (0.9 * s, -0.6),
                    ),
                    degrade(0, -9, 0, 0, robe, mix(robe, ombre, 0.4)),
                )
                ovale(2.4 * s, -0.4, 2.1, 1.15, mix(robe, "#FFFFFF", 0.2))
                for k in (-0.6, 0.6):
                    ligne(2.4 * s + k, -0.8, 2.4 * s + k, 0.2, ombre, 0.24)
            if houppes:
                for px, py, r in (
                    (-2.4, -1.6, 1.9),
                    (2.4, -1.6, 1.9),
                    (0, -11.6, 4.0),
                    (9.6, -7.0, 2.1),
                ):
                    touffe(px, py, r, robe, ombre, alea)
            remplir(
                trace(
                    (-3.5, -15.2),
                    (0, -13.4, 3.5, -15.2),
                    (3.9, -13.2),
                    (0, -11.2, -3.9, -13.2),
                ),
                collier,
            )
            ovale(0, -11.8, 0.9, 0.9, "#FFE28E")
            with repere(0, -18.6, 1, incline):
                if oreilles == "dressees":
                    for s in (-1, 1):
                        remplir(
                            trace(
                                (1.4 * s, -3.6),
                                (3.0 * s, -8.6, 4.6 * s, -9.2),
                                (5.8 * s, -5.0, 4.6 * s, -0.8),
                            ),
                            degrade(0, -9, 0, 0, ombre, robe),
                        )
                        remplir(
                            trace(
                                (2.6 * s, -3.8),
                                (3.6 * s, -7.0, 4.4 * s, -7.6),
                                (5.0 * s, -4.6, 4.2 * s, -2.2),
                            ),
                            "#E29E9E",
                        )
                crane = trace(
                    (-4.4, -2.4),
                    (-3.8, -5.6, 0, -5.6),
                    (3.8, -5.6, 4.4, -2.4),
                    (4.6, 1.4, 2.8, 3.4),
                    (0, 5.4, -2.8, 3.4),
                    (-4.6, 1.4, -4.4, -2.4),
                )
                remplir(
                    crane,
                    degrade(-4, -4, 4, 3, mix(robe, "#FFFFFF", 0.25), robe, ombre),
                )
                if taches:
                    with decoupe(crane):
                        for px, py, r in (
                            (-3.4, -3.4, 1.0),
                            (2.6, -4.6, 0.8),
                            (3.6, 1.6, 0.7),
                            (-0.6, -4.4, 0.55),
                        ):
                            ovale(px, py, r, 0.9 * r, taches)
                remplir(
                    trace((-0.7, -5.2), (0.7, -5.2), (1.1, -0.6), (-1.1, -0.6)),
                    rgba(museau, 200),
                )
                if langue:
                    remplir(
                        trace(
                            (-1.0, 3.0),
                            (1.2, 3.0),
                            (1.3, 6.4, 0.1, 6.6),
                            (-1.1, 6.4, -1.0, 3.0),
                        ),
                        "#FF6E8E",
                    )
                    ligne(0.1, 3.4, 0.1, 5.6, "#C23E66", 0.24)
                for s in (-1, 1):
                    ovale(1.25 * s, 2.0, 1.85, 1.6, museau)
                ovale(0, 0.3, 1.45, 1.05, "#1E1420")
                ovale(-0.4, 0.0, 0.44, 0.28, "#A89EB2")
                for s in (-1, 1):
                    courbe(0, 1.6, 0.4 * s, 3.0, 2.2 * s, 2.5, "#2E1A26", 0.34)
                    ovale(2.05 * s, -1.6, 0.98, 1.05, "#1E1420")
                    ovale(2.05 * s - 0.32, -2.0, 0.36, 0.36, "#FFFFFF")
                    courbe(1.2 * s, -3.4, 2.2 * s, -4.0, 3.1 * s, -3.2, ombre, 0.4)
                if oreilles == "tombantes":
                    for s in (-1, 1):
                        remplir(
                            trace(
                                (2.6 * s, -5.0),
                                (5.6 * s, -5.4, 6.4 * s, -1.0),
                                (7.0 * s, 3.4, 5.0 * s, 4.2),
                                (3.6 * s, 2.8, 4.0 * s, -0.6),
                                (3.8 * s, -3.4, 2.6 * s, -5.0),
                            ),
                            degrade(0, -5, 0, 4, mix(ombre, robe, 0.35), ombre),
                        )
                if houppes:
                    for px, py, r in (
                        (-4.8, 0.4, 2.3),
                        (4.8, 0.4, 2.3),
                        (-1.9, -5.6, 2.4),
                        (1.9, -5.6, 2.4),
                        (0, -7.0, 2.5),
                    ):
                        touffe(px, py, r, robe, ombre, alea)

    def touffe(x, y, r, clair, sombre, alea):
        """Pompon bouclé."""
        ovale(x, y, r, r, sombre)
        for _ in range(16 if detail else 7):
            a, d = alea.uniform(0, math.tau), r * math.sqrt(alea.random()) * 0.85
            px, py, q = (
                x + d * math.cos(a),
                y + d * math.sin(a),
                alea.uniform(0.26, 0.36) * r,
            )
            ovale(
                px,
                py,
                q,
                q,
                radial(px - 0.3 * q, py - 0.4 * q, 1.5 * q, "#FFFFFF", clair, sombre),
            )

    def beagle(x, y, e):
        """Le ténor : assis de profil, truffe au ciel."""
        blanc, feu, noir = "#FFF6EA", "#C6783E", "#3A2836"
        with repere(x, y, e):
            halo(0, 0.2, 8.4, 1.5, "#2E1238", 200)
            corps = trace(
                (1.4, -15),
                (-3.4, -11.6, -6.8, -4.4),
                (-8.0, 0.4, -4.6, 0.6),
                (4.6, 0.6),
                (5.0, -0.8, 3.0, -1.2),
                (3.4, -6.6, 5.6, -13.4),
            )
            remplir(corps, degrade(-7, 0, 5, 0, noir, feu, blanc, blanc))
            ovale(-3.6, -2.8, 3.4, 3.2, degrade(0, -6, 0, 1, feu, "#A85E36"))
            ovale(-1.4, 0.0, 2.8, 0.9, blanc)
            remplir(
                trace(
                    (1.0, -15.2),
                    (3.6, -13.0, 6.0, -13.6),
                    (5.6, -11.6),
                    (2.8, -11.2, 0.0, -13.2),
                ),
                "#2E9ED2",
            )
            ovale(4.0, -11.4, 0.8, 0.8, "#FFE28E")
            with repere(2.6, -17.2, 1, -52):
                tete = trace(
                    (-3.6, -1.0),
                    (-3.4, -4.4, 0.4, -4.2),
                    (2.4, -4.0, 3.4, -2.2),
                    (7.4, -1.8, 8.0, -0.6),
                    (7.8, 0.6, 5.6, 0.6),
                    (3.4, 0.8, 3.0, 1.4),
                    (4.6, 1.9, 5.8, 2.6),
                    (5.2, 3.6, 2.2, 3.4),
                    (-1.4, 3.6, -3.6, -1.0),
                )
                remplir(tete, degrade(0, -4, 0, 3, feu, mix(feu, blanc, 0.4), blanc))
                remplir(
                    trace(
                        (3.0, 1.4),
                        (4.6, 1.9, 5.8, 2.6),
                        (5.4, 1.4, 5.6, 0.6),
                        (3.4, 0.8, 3.0, 1.4),
                    ),
                    "#8E1E3E",
                )
                ovale(7.7, -1.0, 0.9, 0.8, "#1E1420")
                courbe(1.4, -2.2, 2.2, -1.5, 3.0, -2.0, "#1E1420", 0.42)
                remplir(
                    trace(
                        (-1.6, -3.4),
                        (-4.8, -3.0, -5.4, 1.4),
                        (-4.4, 4.4, -2.0, 3.0),
                        (-0.4, 0.6, -1.6, -3.4),
                    ),
                    degrade(0, -3, 0, 4, "#8E4E2E", "#6E3A2A"),
                )

    def teckel(x, y, e):
        """Teckel couché, résigné."""
        noir, feu = "#4E3040", "#D28A4E"
        with repere(x, y, e):
            halo(0, 0.3, 14, 1.4, "#2E1238", 200)
            courbe(-11.4, -2.6, -15.0, -3.0, -16.4, -5.6, noir, 0.9)
            corps = trace(
                (-12.0, 0.4),
                (-13.4, -5.4, -7.0, -5.8),
                (2.0, -6.4, 7.6, -5.6),
                (10.4, -4.0, 9.8, 0.4),
            )
            remplir(corps, degrade(0, -6, 0, 0.4, "#7E5262", noir, "#3A2230"))
            for px in (-9.4, 7.4):
                remplir(
                    trace(
                        (px - 1.6, -2.0),
                        (px + 1.4, -2.0),
                        (px + 5.0, -1.2, px + 5.0, 0.5),
                        (px - 1.6, 0.5),
                    ),
                    degrade(0, -2, 0, 0.5, noir, feu),
                )
            remplir(
                trace(
                    (6.6, -6.2),
                    (9.0, -4.4, 9.8, -1.6),
                    (8.0, -1.0),
                    (6.8, -3.6, 4.8, -5.8),
                ),
                "#FFD23E",
            )
            tete = trace(
                (6.6, -5.0),
                (6.8, -9.0, 10.6, -8.6),
                (12.6, -8.2, 13.4, -6.4),
                (17.0, -5.4, 18.4, -3.6),
                (18.6, -2.2, 16.6, -2.0),
                (12.0, -1.6, 9.6, -2.2),
                (6.8, -2.6, 6.6, -5.0),
            )
            remplir(tete, degrade(0, -9, 0, -2, "#7E5262", noir, feu))
            ovale(18.0, -3.6, 1.0, 0.85, "#1E1420")
            ovale(12.0, -6.2, 0.84, 0.9, "#1A0E16")
            ovale(11.8, -6.5, 0.3, 0.3, "#FFFFFF")
            ovale(12.0, -8.0, 0.6, 0.34, feu)
            courbe(17.4, -2.6, 15.0, -2.4, 13.4, -3.2, "#1E1420", 0.3)
            remplir(
                trace(
                    (8.4, -8.4),
                    (5.2, -7.4, 5.4, -2.4),
                    (6.6, -0.4, 8.6, -1.6),
                    (10.2, -4.4, 8.4, -8.4),
                ),
                degrade(0, -8, 0, -1, "#6E4252", "#3A2230"),
            )

    MEUTE = (
        (8.6, 71.6, 3.4, "#F2387E"),
        (21.0, 68.6, 3.4, "#2E9ED2"),
        (32.6, 70.8, 3.4, "#5EC26E"),
        (16.2, 87.2, -1.6, "#FFD23E"),
        (37.0, 80.2, 3.4, "#FF8E2E"),
    )

    def laisses():
        """Cinq laisses, une seule ceinture."""
        for x, y, creux, c in MEUTE:
            cx, cy = 0.45 * x + 0.55 * 47.4, max(y, 63.4) * 0.52 + 0.48 * 63.4 + creux
            trait(
                trace((47.4, 63.4), (cx, cy, x, y), ferme=False),
                rgba("#2E1238", 170),
                1.05,
            )
            trait(trace((47.4, 63.4), (cx, cy, x, y), ferme=False), c, 0.66)

    def musicien(x, y, e):
        """Bandonéoniste sur sa chaise, l'instrument déployé en éventail sur les genoux."""
        with repere(x, y, e):
            halo(0, 0.4, 10, 1.6, "#2E1238", 200)
            for px in (-5.0, 5.0):  # chaise de paille
                ligne(px, -21, px, 0, "#8E4E36", 1.0)
            for py in (-19.6, -16.4):
                ligne(-5, py, 5, py, "#D2944E", 0.9)
            remplir(rect(-5.8, -10.0, 11.6, 1.8), "#D2944E")
            for s in (-1, 1):
                remplir(
                    ruban(
                        lisser([(2.2 * s, -9.6), (4.6 * s, -8.8), (4.2 * s, -1.4)], 8),
                        (2.4, 2.1, 1.4),
                    ),
                    degrade(0, -10, 0, 0, "#5E5682", "#2E2648"),
                )
                remplir(
                    trace(
                        (2.6 * s, -1.8), (5.4 * s, -1.8), (6.2 * s, 0.6), (2.6 * s, 0.6)
                    ),
                    "#1A1424",
                )
            buste = trace(
                (-4.4, -9),
                (-6.4, -17.0, -4.4, -21.0),
                (0, -23.0, 4.4, -21.0),
                (6.4, -17.0, 4.4, -9),
            )
            remplir(buste, degrade(-6, 0, 6, 0, "#C2D8F2", "#F6FAFF", "#9EB2DA"))
            for s in (-1, 1):
                ligne(2.6 * s, -21.0, 3.0 * s, -10.6, "#C2203E", 0.8)
            for s in (-1, 1):
                bras = ruban(
                    lisser([(4.6 * s, -19.4), (9.0 * s, -15.6), (11.2 * s, -9.6)], 8),
                    (1.9, 1.7, 1.1),
                )
                bras.addEllipse(QPointF(4.6 * s, -19.4), 1.9, 1.9)
                bras.setFillRule(Qt.FillRule.WindingFill)
                remplir(bras, degrade(0, -21, 0, -9, "#FFFFFF", "#A8BADE"))
            # Soufflet plissé, caisses vernies à boutons de nacre
            soufflet = trace(
                (-8.0, -13.4),
                (0, -18.4, 8.0, -13.4),
                (6.2, -5.8),
                (0, -9.0, -6.2, -5.8),
            )
            remplir(soufflet, "#2A1A2E")
            with decoupe(soufflet):
                for k in range(13):
                    t = -1 + 2 * k / 12
                    remplir(
                        trace(
                            (7.8 * t - 0.42, -21),
                            (7.8 * t + 0.42, -21),
                            (6.0 * t + 0.3, -4),
                            (6.0 * t - 0.3, -4),
                        ),
                        degrade(0, -16, 0, -6, "#FFF6E2", "#E2BE9A"),
                    )
            trait(
                trace((-8.0, -13.4), (0, -18.4, 8.0, -13.4), ferme=False),
                "#C2203E",
                0.5,
            )
            trait(
                trace((-6.2, -5.8), (0, -9.0, 6.2, -5.8), ferme=False), "#C2203E", 0.5
            )
            for s in (-1, 1):
                with repere(7.4 * s, -9.6, 1, 14 * s, s):
                    caisse = QPainterPath()
                    caisse.addRoundedRect(QRectF(-0.8, -4.4, 4.0, 8.6), 0.7, 0.7)
                    remplir(
                        caisse, degrade(-1, 0, 3.4, 0, "#C2502E", "#7E2A2E", "#4E1628")
                    )
                    trait(caisse, "#FFC96E", 0.3)
                    for k in range(8):
                        ovale(0.6 + 1.3 * (k % 2), -3.0 + 0.86 * k, 0.4, 0.4, "#FFF6E2")
                    for k in range(4):
                        ovale(
                            3.0,
                            -1.6 + 1.05 * k,
                            1.05,
                            0.6,
                            "#E2A67E" if k % 2 else "#D2946E",
                        )
            remplir(rect(-1.4, -23.4, 2.8, 2.6), "#C27E5A")
            ovale(0, -26.0, 3.5, 4.0, degrade(-3, 0, 3, 0, "#FFCEA2", "#D8966E"))
            remplir(
                trace(
                    (-3.3, -25.4),
                    (-3.4, -22.0, 0, -21.4),
                    (3.4, -22.0, 3.3, -25.4),
                    (1.6, -24.2, 0, -24.6),
                    (-1.6, -24.2, -3.3, -25.4),
                ),
                "#F2F2F6",
            )  # barbe
            for s in (-1, 1):
                courbe(0.8 * s, -26.6, 1.6 * s, -27.2, 2.4 * s, -26.6, "#241A30", 0.4)
            ovale(0, -25.4, 0.7, 0.6, "#D28E6E")
            courbe(-1.0, -23.8, 0, -23.0, 1.0, -23.8, "#A83E46", 0.4)
            remplir(
                trace(
                    (-4.0, -27.6),
                    (-4.0, -31.0, 0, -31.2),
                    (4.6, -31.0, 4.4, -28.0),
                    (6.0, -27.8, 5.4, -26.8),
                    (0, -28.6, -4.0, -27.6),
                ),
                degrade(-4, 0, 5, 0, "#6E7E9E", "#3E4A6E"),
            )

    def notes():
        for x, y, e, c in (
            (25.6, 57.4, 0.95, "#FFFFFF"),
            (22.0, 52.6, 0.75, "#FFE27E"),
            (79.4, 58.2, 0.95, "#FFFFFF"),
            (77.0, 64.0, 0.8, "#FFE27E"),
        ):
            for cc, ep in (("#3A1E4E", 0.95), (c, 0.5)):
                with repere(x, y, e, 8):
                    trait(
                        trace(
                            (0.9, 0), (0.9, -4.6), (2.4, -3.8, 2.4, -2.4), ferme=False
                        ),
                        cc,
                        ep,
                    )
                    trait(trace((-0.4, 0), (0.6, 0), ferme=False), cc, ep + 1.1)

    # 1.6 -- Frise et drapeau --------------------------------------------------

    def frise():
        """Fileteado porteño : volutes, dragées et fleurs."""
        remplir(rect(-1, 92.9, 102, 8), degrade(0, 93, 0, 100, "#241A4E", "#16103A"))
        ligne(-1, 92.9, 101, 92.9, "#FFC92E", 0.5)
        ligne(-1, 99.6, 101, 99.6, "#74ACDF", 0.4)
        for k in range(6):
            x = 10 + 20 * k - 10
            for s in (-1, 1):
                volute = trace(
                    (x + 1.8 * s, 96.6),
                    (x + 4.4 * s, 92.4, x + 6.6 * s, 95.4),
                    (x + 7.4 * s, 98.0, x + 5.4 * s, 98.0),
                    (x + 4.2 * s, 97.4, x + 5.2 * s, 96.6),
                    ferme=False,
                )
                trait(volute, "#2E6EB2", 1.25)
                trait(volute, "#8ECAF2", 0.8)
                trait(volute, "#FFFFFF", 0.22)
                feuillage = trace(
                    (x + 6.8 * s, 95.4),
                    (x + 8.4 * s, 93.6, x + 10.0 * s, 94.4),
                    (x + 9.4 * s, 96.4, x + 7.2 * s, 96.8),
                )
                remplir(feuillage, degrade(0, 94, 0, 97, "#8EDC7E", "#1E8E5E"))
                for m in range(3):
                    ovale(
                        x + (8.4 + 0.75 * m) * s,
                        98.2 - 0.2 * m,
                        0.42 - 0.07 * m,
                        0.42 - 0.07 * m,
                        "#FFD23E",
                    )
            corolle(x, 96.4, 2.5, 6, 0, "#F2387E", "#FFD2DE", 0.52, 0.1)
            ovale(x, 96.4, 0.72, 0.72, "#FFD23E")

    def drapeau():
        l, h = 20.2, 12.6
        with cadre_drapeau(l, h):
            remplir(rect(0, 0, l, h), "#74ACDF")
            remplir(rect(0, h / 3, l, h / 3), "#FFFFFF")
            for k in range(32):
                with repere(l / 2, h / 2, 1, 11.25 * k):
                    if k % 2:
                        trait(
                            trace(
                                (0.9, 0),
                                (1.25, -0.16, 1.5, 0),
                                (1.65, 0.1, 1.76, 0),
                                ferme=False,
                            ),
                            "#D8951E",
                            0.13,
                        )
                    else:
                        remplir(trace((0.8, -0.14), (1.8, 0), (0.8, 0.14)), "#D8951E")
            ovale(l / 2, h / 2, 0.86, 0.86, "#85340A")
            ovale(l / 2, h / 2, 0.76, 0.76, "#F6B40E")

    # 1.7 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        patagonie()
        obelisque(31.4)
        rue()
        ceibo()
        musicien(88.6, 80.4, 0.86)
        danseur_derriere(55.4, 89.6, 1.05)
        chien(
            5.8,
            85.0,
            1.0,
            "#FFFFFF",
            "#C2B8CE",
            "#FFFFFF",
            "tombantes",
            "#F2387E",
            "#2A2236",
        )
        beagle(16.4, 80.6, 1.0)
        chien(
            29.6,
            84.6,
            0.98,
            "#FFF2EA",
            "#D2A2B2",
            "#FFFFFF",
            "caniche",
            "#5EC26E",
            None,
            False,
            -8,
            True,
        )
        laisses()
        couple(55.4, 89.6, 1.05)
        teckel(12.4, 91.6, 0.84)
        chien(
            34.8,
            91.4,
            0.84,
            "#D8A46E",
            "#8E5A46",
            "#4E3240",
            "dressees",
            "#FF8E2E",
            None,
            True,
            6,
        )
        notes()
        assombrir_bords("#3E1246", 70)
        frise()
        drapeau()
    finally:
        painter.restore()
