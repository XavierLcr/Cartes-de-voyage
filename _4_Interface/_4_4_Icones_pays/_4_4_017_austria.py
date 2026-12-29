################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.017 – Autriche                                                           #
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


def draw_austria_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    À Vienne, un orchestre bien réel ne joue que sur des légumes frais, taillés le jour même :
    flûtes de carotte, concombre à pavillon de poivron, violons de poireau, tambours de citrouille.
    Après le concert, le public reçoit un bol de soupe. Ici, l'orchestre est tenu par des marmottes
    des Alpes, dans les jardins de Schönbrunn, et dirigé par un lipizzan de l'École espagnole en
    pleine levade, coiffé à la Mozart ; il vient de voir un musicien croquer sa flûte. Derrière,
    les Alpes et la grande roue du Prater. Frise inspirée des spirales d'or de Gustav Klimt.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (6.0, 22.0)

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

    def brume(y, h, couleur, alpha):
        """Voile horizontal, plus dense en bas."""
        painter.fillRect(
            QRectF(-1, y, 102, h),
            degrade(0, y, 0, y + h, rgba(couleur, 0), rgba(couleur, alpha)),
        )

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

    def fronde(x, y, angle, l, couleur, reflet, courbure=0.12, ampleur=0.34, n=13):
        """Feuille plumeuse : fougère, flamboyant, palme."""
        with repere(x, y, 1, angle):
            axe = trace((0, 0), (l * 0.5, -l * courbure, l, l * courbure), ferme=False)
            n = n if detail else max(5, n // 2)
            pennes = QPainterPath()
            for i in range(1, n + 1):
                p = axe.pointAtPercent(i / (n + 0.6))
                w = l * ampleur * math.sin(math.pi * (0.16 + 0.76 * i / n))
                e = l * 0.32 / n
                for s in (-1, 1):
                    bx, by = p.x() + w * 0.5, p.y() + s * w
                    mx, my = p.x() + w * 0.2, p.y() + s * w * 0.55
                    pennes.moveTo(p)
                    pennes.quadTo(mx - e, my, bx, by)
                    pennes.quadTo(mx + e * 2, my, p.x() + e, p.y())
            remplir(pennes, couleur)
            trait(axe, reflet, 0.012 * l + 0.04)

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

    # 1.2 -- Les Alpes et Vienne -----------------------------------------------

    def membre(points, largeurs, couleur):
        """Bras, patte ou tuyau, articulations arrondies."""
        p = ruban(lisser(points, 8), largeurs)
        for k, q in enumerate(points):
            r = largeurs[round(k * (len(largeurs) - 1) / (len(points) - 1))]
            p.addEllipse(QPointF(*q), r, r)
        p.setFillRule(Qt.FillRule.WindingFill)
        remplir(p, couleur)

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 60),
            degrade(0, 0, 0, 44, "#3E9EE2", "#8ED2F2", "#FFEAC2", "#FFC2A2"),
        )
        halo(30, 30, 60, 26, "#FFF6C2", 170)

    def alpes():
        alea = random.Random(5)
        loin = (
            (-6, 34.0),
            (6, 24.6),
            (15, 31.0),
            (27, 20.6),
            (37, 28.4),
            (49, 17.0),
            (60, 27.4),
            (70, 19.6),
            (82, 28.6),
            (93, 21.6),
            (106, 32.0),
        )
        montagne(
            loin, 44.0, "#E2A2C2", "#9E82C2", alea, ("#FFF2EA", "#C2AEEA"), 32.0, 1.0
        )
        pres = (
            (-6, 37.0),
            (8, 31.4),
            (22, 38.0),
            (36, 33.0),
            (52, 38.6),
            (68, 32.4),
            (84, 38.0),
            (106, 34.0),
        )
        montagne(pres, 48.0, "#8EC29E", "#4E8E9E", alea)
        brume(34, 14, "#FFE6C2", 170)

    def grande_roue(x, y, r):
        """Riesenrad du Prater : quinze cabines rouges."""
        acier = "#7E4E72"
        for d in (-1, 1):
            ligne(x, y, x + 0.44 * r * d, y + 1.36 * r, acier, 0.7)
        ligne(x - 0.2 * r, y + 0.66 * r, x + 0.2 * r, y + 0.66 * r, acier, 0.4)
        rayon = QPainterPath()
        for k in range(30):
            a = math.radians(12 * k)
            rayon.moveTo(x, y)
            rayon.lineTo(x + r * math.cos(a), y + r * math.sin(a))
        trait(rayon, rgba(acier, 150), 0.14)
        for q in (1.0, 0.9):
            rond = QPainterPath()
            rond.addEllipse(QPointF(x, y), q * r, q * r)
            trait(rond, acier, 0.4)
        for k in range(15):
            a = math.radians(24 * k + 6)
            px, py = x + 1.07 * r * math.cos(a), y + 1.07 * r * math.sin(a)
            remplir(rect(px - 1.15, py - 0.8, 2.3, 1.7), "#E2344A")
            remplir(rect(px - 0.8, py - 0.4, 1.6, 0.6), "#FFF2D2")
            ligne(px - 1.2, py - 0.85, px + 1.2, py - 0.85, "#A21E3E", 0.36)
        ovale(x, y, 0.9, 0.9, "#E2344A")

    def baies(x1, x2, n, y, l, h, couleur, arc=0.0):
        p = QPainterPath()
        for k in range(n):
            x = x1 + (x2 - x1) * (k + 0.5) / n
            p.addPath(
                trace(
                    (x - l / 2, y + h),
                    (x - l / 2, y),
                    (x, y - 2 * arc, x + l / 2, y),
                    (x + l / 2, y + h),
                )
            )
        remplir(p, couleur)

    def schonbrunn():
        """Façade sur jardin, jaune impérial. Origine au milieu, au pied."""
        jaune, clair, ombre, vert = "#FFD25E", "#FFF6DA", "#E2A24A", "#3E7E7A"
        for x1, x2, h in (
            (-38, -9, 11.4),
            (9, 38, 11.4),
            (-38, -28, 12.0),
            (28, 38, 12.0),
            (-9.4, 9.4, 15.0),
        ):
            n = max(3, round((x2 - x1) / 2.5))
            l = x2 - x1
            remplir(
                trace(
                    (x1 - 0.2, -h),
                    (x1 + 1.0, -h - 2.6),
                    (x2 - 1.0, -h - 2.6),
                    (x2 + 0.2, -h),
                ),
                degrade(x1, 0, x2, 0, "#C26A5E", "#8E4A5A"),
            )
            remplir(
                rect(x1, -h, l, h), degrade(x1, 0, x2, 0, "#FFE28E", jaune, "#F2B64E")
            )
            remplir(rect(x1, -3.5, l, 3.5), rgba(ombre, 90))
            remplir(rect(x1 - 0.2, -h - 0.2, l + 0.4, 0.8), clair)
            remplir(rect(x1, -3.9, l, 0.5), clair)
            baies(x1, x2, n, -h + 1.6, 1.0, 0.9, clair)
            baies(x1, x2, n, -h + 1.7, 0.66, 0.7, vert)
            baies(x1, x2, n, -8.2, 1.3, 3.4, clair, 0.34)
            baies(x1, x2, n, -7.9, 0.8, 3.0, vert, 0.3)
            baies(x1, x2, n, -2.4, 1.1, 2.4, clair, 0.5)
            baies(x1, x2, n, -2.2, 0.72, 2.2, vert, 0.4)
            if detail:
                for k in range(n + 1):
                    x = x1 + l * k / n
                    ligne(x, -h + 0.6, x, -4.0, rgba(clair, 210), 0.24)
                for k in range(1, n):  # statues du toit
                    x = x1 + l * k / n
                    ligne(x, -h - 0.2, x, -h - 1.5, clair, 0.4)
        # Corps central : attique, aigle, double escalier
        remplir(rect(-6.0, -18.0, 12.0, 3.2), degrade(-6, 0, 6, 0, "#FFE28E", jaune))
        remplir(rect(-6.4, -18.4, 12.8, 0.8), clair)
        baies(-5.4, 5.4, 5, -17.0, 1.0, 1.4, vert, 0.2)
        ligne(0, -18.4, 0, -24.6, "#8E4A5A", 0.34)
        for k, c in enumerate(("#E2243E", "#FFFFFF", "#E2243E")):
            remplir(
                trace(
                    (0.1, -24.6 + 1.1 * k),
                    (2.6, -25.4 + 1.1 * k, 5.6, -24.4 + 1.1 * k),
                    (5.6, -23.3 + 1.1 * k),
                    (2.6, -24.3 + 1.1 * k, 0.1, -23.5 + 1.1 * k),
                ),
                c,
            )
        for s in (-1, 1):
            remplir(
                trace((3.6 * s, 0), (4.0 * s, -3.8), (7.0 * s, -3.8), (12.0 * s, 0)),
                "#F2DAB2",
            )
            trait(
                trace((4.0 * s, -4.4), (7.0 * s, -4.4), (12.2 * s, -0.6), ferme=False),
                clair,
                0.6,
            )

    def jardin():
        """Charmilles, parterres et allées de sable."""
        painter.fillRect(
            QRectF(-1, 52, 102, 42),
            degrade(0, 52, 0, 93, "#C2E26E", "#8ECE5E", "#4EA25E"),
        )
        remplir(
            trace((40, 53.6), (60, 53.6), (90, 95), (10, 95)),
            degrade(0, 53, 0, 93, "#FFF2D2", "#F6DAA2"),
        )
        remplir(rect(-1, 53.0, 102, 2.6), "#FFF2D2")
        alea = random.Random(4)
        for x, y, rx, ry in (
            (14, 58.8, 14, 2.0),
            (86, 58.8, 14, 2.0),
            (6, 65.6, 17, 3.0),
            (95, 65.6, 17, 3.0),
        ):
            ovale(x, y, rx, ry, "#2E8E52")
            ovale(x, y - 0.3, 0.92 * rx, 0.84 * ry, "#7ECE5E")
            for _ in range(nombre(60)):
                a, d = alea.uniform(0, 6.28), alea.choice((0.88, 0.5))
                ovale(
                    x + d * rx * math.cos(a),
                    y - 0.3 + d * 0.84 * ry * math.sin(a),
                    0.5,
                    0.36,
                    alea.choice(("#FF4E6E", "#FFFFFF", "#FF8EB2", "#FFD24E")),
                )

    def bosquets():
        alea = random.Random(8)
        for x, y, rx, ry in (
            (0.0, 49.0, 7.0, 7.0),
            (9.0, 51.4, 5.0, 4.0),
            (99.0, 48.0, 7.0, 8.0),
            (91.4, 51.4, 5.0, 4.0),
        ):
            feuillu(x, y, rx, ry, "#1E6E5A", "#3E9E5A", "#A2DA62", alea, 1.4)

    # 1.3 -- L'orchestre de légumes --------------------------------------------

    def fanes(x, y, angle, l):
        """Fanes de carotte."""
        for d in (-38, -14, 10, 34):
            fronde(
                x,
                y,
                angle + d,
                l * (1 - 0.004 * abs(d)),
                "#3EA24E",
                "#A2E26E",
                0.1,
                0.4,
                7,
            )

    def carotte(l, w, trous=0, croquee=False):
        """Pointe à l'origine, collet et fanes vers +x."""
        fanes(l - 0.4, 0, 0, (0.44 if croquee else 0.62) * l)
        corps = trace(
            (0, -0.5),
            (0.5 * l, -0.9 * w, l, -w),
            (1.06 * l, 0, l, w),
            (0.5 * l, 0.9 * w, 0, 0.5),
        )
        morsures = ((0.33 * l, -0.5 * w), (0.35 * l, 0.12 * w), (0.32 * l, 0.62 * w))
        if croquee:
            bouche = rect(-1, -w, 0.32 * l + 1, 2 * w)
            bouche.setFillRule(Qt.FillRule.WindingFill)
            for x, y in morsures:
                bouche.addEllipse(QPointF(x, y), 0.9, 0.36 * w)
            corps = corps.subtracted(bouche)
        remplir(corps, degrade(0, -w, 0, w, "#FFB24E", "#FF7E2E", "#D2522E"))
        with decoupe(corps):
            if croquee:
                for x, y in morsures:
                    ovale(x, y, 1.6, 0.5 * w, "#FFE2A2")
            for k in range(4):
                x = l * (0.24 + 0.2 * k)
                ligne(x, -0.7 * w * x / l, x + 0.5, -0.1 * w, "#C24E2E", 0.24)
        for k in range(trous):
            ovale(l * (0.46 + 0.15 * k), -0.12 * w, 0.46, 0.4, "#5E1E2E")

    def incisives(x, y):
        for d in (-0.95, 0.05):
            remplir(rect(x + d, y, 0.9, 1.9), "#FFFFFF")
        trait(rect(x - 0.95, y, 1.9, 1.9), "#8E7A72", 0.16)

    def marmotte(yeux="ouverts", joues=0.0, bouche="sourire", noeud="#E2243E"):
        """Marmotte debout, de face. Origine aux pieds, hauteur 21 ; les bras viennent après."""
        dos, poil, creme, sombre = "#7E6A66", "#B6977C", "#FFE2B6", "#4A3A44"
        halo(0, 0.4, 9.4, 1.6, "#1E5E3E", 150)
        membre([(4.6, -1.6), (8.0, -1.4), (9.8, -4.6)], (1.7, 1.7, 1.1), sombre)
        corps = trace(
            (-5.6, -0.4),
            (-8.0, -6.0, -4.6, -12.0),
            (4.6, -12.0),
            (8.0, -6.0, 5.6, -0.4),
            (0, 1.0, -5.6, -0.4),
        )
        remplir(corps, degrade(-7, 0, 7, 0, "#DCC2A2", poil, dos))
        with decoupe(corps):
            ovale(-0.3, -4.6, 4.6, 6.0, creme)
            halo(-0.3, -10, 4.6, 3, "#E2A262", 200)
        if detail:
            pelage(
                [(-5.6, -9.0), (-6.4, -5.0), (-5.0, -1.6)],
                0.7,
                1.4,
                0.2,
                0.9,
                ("#FFE2B2", dos),
                0.18,
                3,
                26,
            )
            pelage(
                [(5.4, -9.0), (6.2, -5.0), (5.0, -1.6)],
                0.7,
                1.4,
                -0.2,
                0.9,
                (poil, sombre),
                0.18,
                4,
                26,
            )
        for x in (-3.2, 3.2):
            ovale(x, 0.0, 2.5, 1.1, sombre)
        for x in (-5.0, 5.0):
            ovale(x, -17.9, 1.25, 1.3, dos)
            ovale(x, -17.8, 0.7, 0.75, "#F2A28E")
        tete = trace(
            (-5.6, -15.0),
            (-5.2, -20.2, 0, -20.2),
            (5.2, -20.2, 5.6, -15.0),
            (6.6 + joues, -11.0, 0, -10.8),
            (-6.6 - joues, -11.0, -5.6, -15.0),
        )
        remplir(tete, degrade(-6, 0, 6, 0, "#DCC2A2", poil, dos))
        with decoupe(tete):
            remplir(
                trace(
                    (-4.4, -21.0),
                    (-2.6, -18.6, -0.8, -16.4),
                    (0, -15.4, 0.8, -16.4),
                    (2.6, -18.6, 4.4, -21.0),
                ),
                sombre,
            )
        if joues:
            for s in (-1, 1):
                ovale(3.5 * s, -13.0, 2.1 + 0.3 * joues, 1.9 + 0.2 * joues, "#E6CDAE")
        ovale(0, -13.4, 3.2, 2.2, "#FFF2DE")
        for s in (-1, 1):
            ovale(4.0 * s, -14.2, 0.95, 0.65, rgba("#FF6E5E", 150))
        ovale(0, -15.0, 1.1, 0.75, "#2A1A2A")
        ovale(-0.3, -15.3, 0.36, 0.2, "#FFFFFF")
        if bouche == "rire":
            remplir(
                trace(
                    (-1.7, -13.4),
                    (0, -13.0, 1.7, -13.4),
                    (1.4, -11.2, 0, -11.2),
                    (-1.4, -11.2, -1.7, -13.4),
                ),
                "#8E2438",
            )
        if bouche != "pleine":
            incisives(0, -13.6)
            courbe(-2.0, -13.9, 0, -13.1, 2.0, -13.9, sombre, 0.34)
        for x in (-2.5, 2.5):
            if yeux == "fermés":
                courbe(x - 1.0, -16.8, x, -17.9, x + 1.0, -16.8, "#2A1A2A", 0.5)
            elif yeux == "ouverts":
                ovale(x, -17.0, 0.9, 1.1, "#2A1A2A")
                ovale(x - 0.28, -17.4, 0.32, 0.36, "#FFFFFF")
            else:  # regard en coin, vers le chef
                ovale(x, -17.2, 1.55, 1.65, "#FFFFFF")
                ovale(x + 0.6, -17.7, 0.85, 0.95, "#2A1A2A")
                ovale(x + 0.8, -18.1, 0.28, 0.3, "#FFFFFF")
        for s in (-1, 1):
            remplir(
                trace((0, -10.6), (2.8 * s, -12.2), (3.2 * s, -10.5, 2.8 * s, -8.8)),
                noeud,
            )
        ovale(0, -10.5, 0.8, 0.8, mix(noeud, "#000000", 0.3))

    def bras(points):
        membre(points, (1.7, 1.4, 1.2), "#93796C")
        ovale(*points[-1], 1.35, 1.25, "#4A3238")

    def concombrophone():
        """Concombre évidé, embouchure de carotte, pavillon de poivron."""
        marmotte("fermés", 0.9, "sourire", "#2E72C2")
        with repere(0.6, -12.6, 1, -14):
            remplir(trace((0, -0.7), (2.6, -1.0), (2.6, 1.0), (0, 0.7)), "#FF8E2E")
            corps = trace(
                (2.2, -1.3), (6, -1.9, 11.4, -1.6), (11.4, 1.6), (6, 1.9, 2.2, 1.3)
            )
            remplir(corps, degrade(0, -1.8, 0, 1.8, "#7ECE4E", "#2E8E3E", "#1E5E3A"))
            for k in range(4):
                ligne(3.4 + 2 * k, -0.7, 4.6 + 2 * k, -0.8, "#C2F28E", 0.3)
                ovale(4.4 + 1.8 * k, 0.2, 0.36, 0.3, "#0E3A2A")
            remplir(
                trace(
                    (10.8, -1.6),
                    (13.0, -2.4, 14.4, -4.6),
                    (17.0, -5.0, 17.2, -2.4),
                    (18.2, 0, 17.2, 2.4),
                    (17.0, 5.0, 14.4, 4.6),
                    (13.0, 2.4, 10.8, 1.6),
                ),
                degrade(0, -5, 0, 5, "#FF7E5E", "#E2243E", "#A2143A"),
            )
            ovale(16.6, 0, 1.3, 3.7, "#7E1232")
            courbe(12.6, -2.0, 14.0, -3.0, 14.8, -4.0, "#FFC2AE", 0.4)
        bras([(4.6, -9.6), (7.4, -9.6), (7.4, -13.0)])
        bras([(-4.6, -9.6), (-2.0, -8.0), (3.6, -11.6)])

    def timbales():
        """Citrouille battue avec deux radis au bout de baguettes."""
        marmotte("ouverts", 0.0, "rire", "#8E3EB2")
        bras([(-4.6, -9.6), (-8.4, -9.8), (-9.0, -14.0)])
        bras([(4.6, -9.6), (8.0, -8.0), (7.0, -10.0)])
        for x1, y1, x2, y2 in ((-9.4, -15.0, -5.4, -20.8), (7.6, -10.6, 3.0, -8.0)):
            ligne(x1 - 0.4 * (x2 - x1), y1 - 0.4 * (y2 - y1), x2, y2, "#F2DAA2", 0.8)
            ovale(x2, y2, 1.6, 1.5, "#E22E6E")
            ovale(x2 - 0.4, y2 - 0.5, 0.5, 0.4, "#FFC2DA")
        remplir(
            ruban(lisser([(0.2, -6.2), (0.6, -8.4), (2.0, -9.4)], 5), (1.1, 0.8, 0.9)),
            "#5E8E3E",
        )
        for x, l, c in (
            (-6.4, 3.6, "#D2622E"),
            (6.4, 3.6, "#C2522E"),
            (-3.8, 4.0, "#F2822E"),
            (3.8, 4.0, "#E2722E"),
            (0, 3.6, "#FF9E3E"),
        ):
            ovale(x, -1.8, l, 5.2, c)
        ovale(-1.0, -4.0, 1.2, 2.0, rgba("#FFE2A2", 150))

    def poireau(l, w):
        """Racines à l'origine, feuilles vertes vers +x."""
        for k in range(5):
            courbe(0.2, 0, -1.0, 0.6 * (k - 2), -1.8, 0.7 * (k - 2), "#F2E2B2", 0.24)
        for a, c in ((-22, "#2E7E4E"), (18, "#3E8E4E"), (-6, "#4EA252")):
            with repere(0.5 * l, 0, 1, a):
                remplir(
                    trace(
                        (0, -0.9 * w),
                        (0.3 * l, -1.7 * w, 0.62 * l, -0.4 * w),
                        (0.3 * l, 1.5 * w, 0, 0.9 * w),
                    ),
                    c,
                )
                ligne(0.04 * l, 0, 0.5 * l, -0.2 * w, "#A2DA72", 0.2)
        remplir(
            trace(
                (0, -w),
                (0.4 * l, -1.05 * w, 0.66 * l, -0.9 * w),
                (0.66 * l, 0.9 * w),
                (0.4 * l, 1.05 * w, 0, w),
                (-0.5 * w, 0, 0, -w),
            ),
            degrade(0, 0, 0.66 * l, 0, "#FFFFFF", "#F2FAD2", "#8ECE6E"),
        )
        ligne(0.1 * l, -0.2 * w, 0.5 * l, -0.2 * w, "#D2E6B2", 0.2)

    def violon():
        """Un poireau sous le menton, un autre pour archet."""
        marmotte("fermés", 0.0, "sourire", "#2E9E8E")
        with repere(-1.0, -9.8, 1, -4):
            poireau(16.0, 1.8)
        bras([(4.8, -8.6), (8.4, -5.4), (9.8, -9.0)])
        with repere(2.2, -2.6, 1, -60):
            poireau(18.0, 0.62)
        bras([(-4.8, -9.0), (-3.6, -4.8), (3.0, -4.4)])

    def gourmande():
        """Celle qui mange sa flûte en plein concert."""
        marmotte("coin", 1.4, "pleine", "#E2243E")
        courbe(-1.8, -12.4, 0, -11.4, 1.8, -12.6, "#4A3A44", 0.44)
        incisives(0.0, -13.2)
        with repere(0.0, -10.6, 1, -12):
            carotte(15.0, 2.6, 3, True)
        bras([(4.8, -8.8), (9.6, -6.0), (12.4, -10.4)])
        bras([(-4.8, -9.0), (-1.0, -4.4), (7.0, -9.4)])
        for x, y in (
            (-3.4, -11.8),
            (4.6, -12.0),
            (-4.8, -7.6),
            (0.2, -7.4),
            (2.4, -6.4),
            (-2.2, -6.6),
        ):  # miettes
            remplir(etoile(x, y, 0.7, 0.74, 3, 50 * x), "#FF8E2E")

    def note(x, y, e, angle, double=False, c="#5E1E4E"):
        with repere(x, y, e, angle):
            for d in ((0, 4.4) if double else (0,)):
                with repere(d, 0, 1, -20):
                    ovale(0, 0, 1.35, 1.0, c)
                ligne(d + 1.1, -0.4, d + 1.1, -6.6, c, 0.46)
            if double:
                trait(trace((1.1, -6.6), (5.5, -6.6), ferme=False), c, 1.1)
            else:
                remplir(
                    trace(
                        (1.0, -6.8),
                        (1.6, -5.0, 3.6, -4.6),
                        (4.0, -3.4, 3.2, -2.2),
                        (3.2, -3.8, 1.0, -4.4),
                    ),
                    c,
                )

    def marmite(x, y):
        """La soupe du public mijote pendant le concert."""
        with repere(x, y):
            halo(0, 0.4, 10, 1.8, "#8E6A3E", 170)
            for k in range(4):
                t = k / 3
                halo(
                    1.4 * math.sin(2.6 * t),
                    -12 - 7 * t,
                    3.2 - 0.6 * t,
                    3.4,
                    "#FFFFFF",
                    200 * (1 - 0.7 * t),
                )
            with repere(-3.0, -8.2, 1, -112):
                poireau(8.4, 0.9)
            with repere(0.6, -5.4, 1, -86):
                carotte(6.0, 1.2)
            for s in (-1, 1):
                anse = QPainterPath()
                anse.addEllipse(QPointF(7.0 * s, -5.6), 1.5, 1.2)
                trait(anse, "#5E2A4E", 0.7)
            remplir(
                trace(
                    (-6.6, -8.4),
                    (6.6, -8.4),
                    (6.8, -2.4, 5.6, -0.4),
                    (0, 0.8, -5.6, -0.4),
                    (-6.8, -2.4, -6.6, -8.4),
                ),
                degrade(-7, 0, 7, 0, "#FF7E6E", "#E2344E", "#8E1E42"),
            )
            ovale(0, -8.4, 7.0, 1.3, "#FFB2A2")
            ovale(0, -8.3, 6.2, 0.95, "#FFA23E")
            for px, c in ((-3.6, "#FF6E2E"), (0.4, "#7ECE4E"), (2.8, "#FFF2D2")):
                ovale(px, -8.3, 0.9, 0.42, c)
            courbe(-4.8, -5.6, -5.0, -3.0, -4.2, -1.6, "#FFD2C2", 0.6)

    # 1.4 -- Le chef d'orchestre -----------------------------------------------

    def tete_de_cheval():
        """De profil, repère le long du chanfrein, naseaux vers +x."""
        gris, noir = "#B2AADA", "#2E2242"
        tete = trace(
            (-1.0, -2.4),
            (4.0, -3.6, 8.4, -2.2),
            (12.4, -1.8, 14.6, -1.0),
            (16.4, 0.4, 15.6, 2.4),
            (14.4, 4.0, 12.0, 3.2),
            (9.0, 3.8, 6.4, 6.0),
            (3.0, 8.4, -0.4, 6.2),
            (-3.0, 2.0, -1.0, -2.4),
        )
        remplir(tete, degrade(2, -3, 5, 8, "#FFFFFF", "#FFFFFF", "#D6CEF2"))
        with decoupe(tete):
            halo(14.6, 1.6, 4.4, 3.4, "#F2A2B2", 220)
            halo(1.6, 6.2, 4.4, 2.6, gris, 150)
        ovale(13.8, -0.1, 0.8, 0.55, noir)
        remplir(
            trace((15.6, 2.2), (12.8, 3.0, 11.0, 1.8), (12.0, 4.6, 14.2, 3.9)),
            "#8E2A46",
        )
        courbe(4.0, 6.0, 7.0, 4.4, 6.4, 1.8, rgba(gris, 200), 0.3)
        # Regard indigné vers la marmotte
        ovale(6.4, -0.1, 2.1, 1.9, noir)
        ovale(6.4, -0.1, 1.75, 1.6, "#FFFFFF")
        ovale(7.2, 0.5, 1.0, 1.05, "#4E2E6E")
        ovale(7.5, 0.1, 0.36, 0.36, "#FFFFFF")
        courbe(3.6, -2.0, 6.2, -3.4, 8.8, -1.2, noir, 0.75)

    def boucle(x, y, l, h):
        """Rouleau de perruque poudrée."""
        ovale(x, y, l, h, "#A296CE")
        ovale(x - 0.1, y - 0.2, 0.9 * l, 0.84 * h, "#EAE4FA")
        courbe(
            x - 0.6 * l, y + 0.1, x, y + 0.7 * h, x + 0.6 * l, y - 0.1, "#B2A6DA", 0.3
        )
        courbe(
            x - 0.5 * l,
            y - 0.36 * h,
            x,
            y - 0.7 * h,
            x + 0.5 * l,
            y - 0.36 * h,
            "#FFFFFF",
            0.4,
        )

    def perruque():
        # Queue nouée d'un ruban noir
        remplir(
            ruban(
                lisser([(-6.8, -45.4), (-2.6, -43.4), (-1.6, -38.0), (-3.8, -33.4)], 8),
                (1.4, 2.3, 1.9, 0.5),
            ),
            degrade(-7, 0, 0, 0, "#EAE4FA", "#B2A6DA"),
        )
        for d in (-0.7, 0.6):
            courbe(
                -5.0 + d, -44.6, -1.4 + d, -42.0, -2.8 + 0.6 * d, -35.6, "#A296CE", 0.26
            )
        calotte = trace(
            (-19.0, -46.6),
            (-18.6, -51.8, -13.0, -52.0),
            (-6.6, -52.0, -6.2, -46.0),
            (-6.4, -41.6, -9.0, -40.6),
            (-13.6, -41.6, -15.0, -45.0),
            (-16.6, -46.4, -19.0, -46.6),
        )
        remplir(calotte, degrade(-18, -52, -8, -40, "#FFFFFF", "#E2DAF6", "#B2A6DA"))
        for d in (0.0, 1.6, 3.2):
            courbe(
                -17.6 + d,
                -47.2,
                -14.4 + d,
                -51.4 + 0.8 * d,
                -8.6 + 0.6 * d,
                -48.6 + d,
                "#B2A6DA",
                0.3,
            )
        for k in range(3):
            boucle(-11.2 + 0.9 * k, -43.6 + 3.0 * k, 3.0, 1.8)
        for s in (-1, 1):
            remplir(
                trace(
                    (-6.0, -45.8),
                    (-6.0 + 2.4 * s, -49.0 + 0.6 * s),
                    (-6.0 + 4.0 * s, -46.4, -6.0 + 2.6 * s, -43.4 + 0.4 * s),
                ),
                "#2E2242",
            )
        ovale(-6.0, -45.8, 0.9, 0.9, "#5E4E7E")

    def patte_avant(points, coude, tissu, poil):
        """Manche galonnée, manchette de dentelle, sabot."""
        membre(points, (3.0, 1.9, 1.5), poil)
        membre([points[0], coude], (3.5, 2.6), tissu)
        (xa, ya), (xb, yb) = points[0], coude
        a = math.degrees(math.atan2(yb - ya, xb - xa))
        with repere(xb, yb, 1, a):
            for y in (-2.0, -0.7, 0.7, 2.0):
                ovale(1.4, y, 1.0, 1.0, "#FFFFFF")
            remplir(rect(-1.0, -2.8, 1.6, 5.6), "#FFD24E")
        (xa, ya), (xb, yb) = points[-2], points[-1]
        with repere(xb, yb, 1, math.degrees(math.atan2(yb - ya, xb - xa))):
            remplir(trace((0.4, -1.5), (3.2, -2.1), (3.4, 2.1), (0.4, 1.5)), "#4A3858")

    def asperge():
        """Baguette de chef de saison, pointe vers +x."""
        remplir(
            trace(
                (0, -0.75),
                (11.4, -0.75),
                (13.4, -1.5, 16.6, 0),
                (13.4, 1.5, 11.4, 0.75),
                (0, 0.75),
            ),
            degrade(0, 0, 16, 0, "#FFFFFF", "#A2D65E", "#3E9E4E", "#6E4E9E"),
        )
        for x, d in ((3.4, 1), (6.4, -1), (9.2, 1), (11.6, -1), (12.6, 1), (13.8, -1)):
            remplir(
                trace((x, 0), (x + 0.6, 0.9 * d), (x + 2.0, 0.1 * d)),
                "#5E7E4E" if x < 11 else "#5E3E8E",
            )

    def cheval():
        """Lipizzan en levade, tourné vers la gauche. Origine sous les postérieurs."""
        blanc, gris, sabot = "#FFFFFF", "#B6AEDE", "#4A3858"
        halo(4, 0.8, 16, 2.4, "#8E6A3E", 190)
        axe = lisser([(12.0, -24.0), (18.4, -26.0), (20.6, -15.0), (16.2, -4.0)], 9)
        remplir(
            ruban(axe, (1.2, 2.9, 2.7, 0.3)),
            degrade(11, 0, 21, 0, "#FFFFFF", "#C6BEE8"),
        )
        for d in (-0.5, 0.1, 0.6):
            trait(
                trace(*[(x + d, y + 0.8 * d) for x, y in axe[3:-4]], ferme=False),
                "#A296CE",
                0.3,
            )
        # Postérieurs fléchis sous la masse
        for d, tons in ((-6.2, ("#C6BEE8", "#ACA2D6")), (0.0, (blanc, "#DED6F4"))):
            membre(
                [
                    (7.4 + 0.5 * d, -18.0),
                    (1.6 + d, -12.6),
                    (10.6 + d, -8.0),
                    (6.6 + d, -2.8),
                ],
                (5.6, 3.3, 1.8, 1.45),
                degrade(0, -18, 0, 0, *tons),
            )
            remplir(
                trace(
                    (4.9 + d, -2.8),
                    (7.9 + d, -2.4),
                    (7.4 + d, 0.4),
                    (2.6 + d, 0.4),
                    (3.4 + d, -1.0),
                ),
                sabot,
            )
        # Antérieur opposé, replié
        patte_avant(
            [(-11.0, -27.6), (-19.0, -20.6), (-14.2, -15.0)],
            (-16.2, -23.0),
            "#A2143A",
            "#CEC6EC",
        )
        corps = trace(
            (-3.6, -40.5),
            (3.0, -35.0, 7.4, -29.0),
            (13.8, -25.0, 14.2, -18.4),
            (13.8, -12.6, 8.4, -12.0),
            (2.4, -11.6, -0.8, -15.6),
            (-4.0, -20.0, -8.4, -23.2),
            (-15.0, -27.0, -17.4, -33.6),
            (-18.8, -39.6, -17.6, -46.0),
            (-12.0, -54.0),
            (-4.0, -52.0, -3.6, -40.5),
        )
        remplir(corps, degrade(-14, -44, 8, -10, blanc, blanc, "#F2EEFF", gris))
        with decoupe(corps):
            halo(-5, -17.6, 9, 4.4, gris, 200)
            halo(-7, -43, 5, 5, gris, 130)
        courbe(1.4, -20.6, 2.0, -15.4, 6.2, -12.6, rgba(gris, 190), 0.4)
        # Habit rouge à basques, galon d'or
        dos = (3.4, -36.2, 8.2, -29.4)
        pan = [
            (14.0, -25.0, 17.6, -12.6),
            (10.2, -16.6, 5.4, -23.4),
            (1.6, -21.4, -3.6, -20.0),
        ]
        habit = trace(
            (-3.2, -41.6),
            dos,
            *pan,
            (-8.6, -22.8),
            (-15.6, -26.4, -18.0, -33.4),
            (-19.2, -38.4, -18.8, -42.0),
            (-10.6, -39.4, -3.2, -41.6)
        )
        remplir(habit, degrade(-18, -36, 14, -16, "#FF5252", "#E2243E", "#A2143A"))
        trait(trace((8.2, -29.4), *pan, ferme=False), "#FFD24E", 0.75)
        trait(
            trace((-18.8, -42.0), (-10.6, -39.4, -3.2, -41.6), ferme=False),
            "#FFD24E",
            1.1,
        )
        for k in range(3):
            ovale(5.0 + 1.5 * k, -28.6 + 2.7 * k, 0.62, 0.62, "#FFE28E")
        for x, y, q in (
            (-18.6, -41.6, 2.2),
            (-20.0, -39.0, 2.1),
            (-20.0, -36.2, 1.8),
            (-19.4, -33.8, 1.4),
        ):  # jabot
            ovale(x, y, q, 0.8 * q, "#A296CE")
            ovale(x - 0.2, y - 0.4, 0.92 * q, 0.7 * q, "#FFFFFF")
        # Oreille, tête, perruque
        with repere(1.4, -6.4):
            remplir(
                trace(
                    (-14.6, -47.6),
                    (-18.4, -52.4, -17.4, -56.0),
                    (-13.4, -53.0, -11.8, -48.4),
                ),
                "#FFFFFF",
            )
            remplir(
                trace(
                    (-14.6, -48.6),
                    (-17.0, -52.0, -16.8, -54.4),
                    (-14.2, -52.2, -13.2, -48.8),
                ),
                "#F2B6C2",
            )
            with repere(-14.8, -44.6, 1.06, -36, -1):
                tete_de_cheval()
            perruque()
        # Antérieur qui bat la mesure
        with repere(-25.6, -30.4, 1.14, -138):
            asperge()
        membre([(-9.6, -32.4), (-18.0, -29.9)], (3.8, 2.9), "#BE1838")
        patte_avant(
            [(-9.4, -32.8), (-19.4, -29.4), (-27.4, -31.6)],
            (-18.0, -30.2),
            "#F2384E",
            "#FFFFFF",
        )

    def edelweiss(x, y, e, angle):
        with repere(x, y, e, angle):
            for k in range(16):
                a = 22.5 * k
                plume(
                    0,
                    0,
                    a,
                    3.2 if k % 2 else 4.4,
                    0.75,
                    "#FFFFFF" if k % 2 else "#EAF2EE",
                    "#B2C6BE",
                )
            for k in range(7):
                a = math.radians(60 * k)
                r = 0.0 if k == 6 else 0.95
                ovale(r * math.cos(a), r * math.sin(a), 0.6, 0.6, "#FFD23E")
                ovale(r * math.cos(a), r * math.sin(a), 0.28, 0.28, "#C28E2E")

    # 1.5 -- Frise et drapeau --------------------------------------------------

    def frise():
        """Spirales d'or à la Klimt, triangles et rectangles d'ivoire."""
        painter.fillRect(
            QRectF(-1, 92.9, 102, 8), degrade(0, 93, 0, 100, "#FFDC72", "#E2A83E")
        )
        alea = random.Random(6)
        for _ in range(nombre(90)):
            remplir(
                rect(alea.uniform(0, 100), alea.uniform(93.4, 99.6), 0.6, 0.5),
                rgba(alea.choice(("#FFF2B2", "#C2822E")), 150),
            )
        spires = QPainterPath()
        for k in range(-1, 9):
            x, s = 12.5 * k + 5.2, 1 if k % 2 else -1
            for i in range(40):
                a, r = 0.42 * i, 2.9 * (1 - i / 42)
                p = QPointF(x + r * math.cos(a), 96.6 - s * r * math.sin(a))
                spires.lineTo(p) if i else spires.moveTo(p)
            spires.moveTo(x + 2.9, 96.6)
            spires.quadTo(x + 5.0, 96.6 + 3.4 * s, x + 9.6, 96.6 + 2.2 * s)
        trait(spires, "#6E3A22", 0.62)
        for k in range(-1, 9):
            x, s = 12.5 * k + 5.2, 1 if k % 2 else -1
            remplir(
                trace(
                    (x + 4.4, 96.6 - 2.6 * s),
                    (x + 8.0, 96.6 - 2.6 * s),
                    (x + 6.2, 96.6 + 0.6 * s),
                ),
                "#C8102E",
            )
            remplir(
                trace(
                    (x + 5.4, 96.6 - 2.1 * s),
                    (x + 7.0, 96.6 - 2.1 * s),
                    (x + 6.2, 96.6 - 0.6 * s),
                ),
                "#FFF6DA",
            )
        ligne(-1, 92.9, 101, 92.9, "#6E3A22", 0.6)

    def drapeau():
        """Trois bandes égales, rouge, blanc, rouge."""
        with cadre_drapeau(18.9, 12.6):
            painter.fillRect(QRectF(0, 0, 18.9, 12.6), QColor("#C8102E"))
            remplir(rect(-1, 4.2, 21, 4.2), "#FFFFFF")

    # 1.6 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        nuages = random.Random(4)
        nuage(42.0, 13.0, 9.0, 3.4, "#FFFFFF", "#FFF2DA", "#C2D2F2", nuages, 16)
        nuage(94.0, 9.0, 9.0, 3.4, "#FFFFFF", "#FFF2DA", "#C2D2F2", nuages, 16)
        alpes()
        grande_roue(87.0, 33.0, 10.6)
        jardin()
        with repere(46.0, 53.6, 1.0):
            schonbrunn()
        bosquets()
        with repere(8.8, 70.6, 0.86):
            concombrophone()
        with repere(35.0, 70.6, 0.88):
            timbales()
        with repere(14.4, 91.4, 1.02):
            violon()
        with repere(83.4, 91.0, 0.9):
            cheval()
        marmite(64.8, 91.4)
        with repere(37.6, 91.4, 1.08):
            gourmande()
        for x, y, e, a, d, c in (
            (22.0, 49.6, 0.84, -10, True, "#7E1E52"),
            (13.6, 43.0, 0.72, 12, False, "#C8102E"),
            (28.0, 38.4, 0.66, -8, False, "#7E1E52"),
            (45.6, 49.4, 0.76, 10, False, "#C8102E"),
            (6.0, 34.4, 0.6, 8, True, "#7E1E52"),
            (47.0, 62.0, 0.66, -12, False, "#7E1E52"),
        ):
            note(x, y, e, a, d, c)
        herbes(60, (0, 90, 100, 93.4), 2.6, ("#2E8E4E", "#7ECE5E"), random.Random(3))
        edelweiss(4.0, 88.6, 0.86, 10)
        edelweiss(96.4, 88.4, 0.8, 30)
        assombrir_bords("#5E2A5E", 40)
        frise()
        drapeau()
    finally:
        painter.restore()
