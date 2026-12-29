################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.045 – Canada                                                             #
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


def draw_canada_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    Une histoire vraie, à peine romancée : en 2011 et 2012, des voleurs ont vidé près de 3 000
    tonnes de sirop dans la réserve stratégique du Québec, un butin de 18 millions de dollars !
    Ici, deux castors masqués s'enfuient en canot avec les barils et, dans leur élan, sautent les
    chutes du Niagara. La police montée, sur son orignal, freine juste à temps. En bas, sur le
    bateau des touristes (ponchos rouges du côté canadien), un ours polaire recueille le sirop sur
    ses crêpes. Au fond : les dix pics du lac Moraine dans les Rocheuses, la tour CN de Toronto et
    le château Frontenac de Québec. Frise en ceinture fléchée, l'écharpe tissée des voyageurs.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (30.0, 4.0)

    ERABLE = (
        (0, -2000),
        (332, -1348),
        (423, -1321),
        (750, -1510),
        (546, -458),
        (657, -401),
        (1080, -855),
        (1185, -608),
        (1258, -570),
        (1800, -685),
        (1614, -113),
        (1648, -34),
        (1860, 65),
        (919, 827),
        (899, 900),
        (1015, 1220),
        (156, 1069),
        (45, 1167),
        (90, 2030),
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

    def frondaison(boules, tons, alea, finesse=1.0):
        """Couronne d'arbre : masses bosselées, puis feuilles tournées vers le jour."""
        masses = []
        for x, y, r in boules:
            lobes = [(x, y, r * 0.8)]
            for i in range(5):
                a = i * 1.257 + alea.uniform(-0.4, 0.4)
                lobes.append(
                    (
                        x + r * 0.56 * math.cos(a),
                        y + r * 0.46 * math.sin(a),
                        r * alea.uniform(0.44, 0.62),
                    )
                )
            for lx, ly, lr in lobes:
                ovale(lx, ly, lr, lr * 0.9, tons[0])
            masses.append((x, y, r, lobes))
        for x, y, r, lobes in masses:
            ux, _ = vers_soleil(x, y)
            lots = [QPainterPath() for _ in tons]
            for _ in range(nombre(r * r * 13 / finesse)):
                lx, ly, lr = alea.choice(lobes)
                a, d = alea.uniform(0, 2 * math.pi), math.sqrt(alea.random()) * 1.12
                px, py = lx + d * lr * math.cos(a), ly + d * lr * math.sin(a) * 0.9
                dx, dy = (px - x) / r, (py - y) / r
                v = (
                    0.47
                    + 0.44 * (dx * ux * 0.8 - dy * 0.75)
                    + alea.uniform(-0.15, 0.15)
                )
                lot = lots[max(0, min(len(tons) - 1, int(v * len(tons))))]
                b, l = (
                    math.atan2(dy, dx) + alea.uniform(-0.9, 0.9),
                    alea.uniform(0.25, 0.55) * finesse,
                )
                lot.moveTo(px, py)
                lot.lineTo(px + l * math.cos(b), py + l * math.sin(b) * 0.8 + 0.12)
            for lot, ton in zip(lots, tons):
                trait(lot, ton, 0.36 * finesse)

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

    # 1.2 -- Le ciel d'automne et les Rocheuses --------------------------------

    def membre(points, largeurs, couleur):
        """Bras, patte ou tuyau, articulations arrondies."""
        p = ruban(lisser(points, 8), largeurs)
        for k, q in enumerate(points):
            r = largeurs[round(k * (len(largeurs) - 1) / (len(points) - 1))]
            p.addEllipse(QPointF(*q), r, r)
        p.setFillRule(Qt.FillRule.WindingFill)
        remplir(p, couleur)

    def erable(x, y, e, angle, c):
        """La feuille du drapeau, haute de deux fois e."""
        k = e / 2000
        pts = [(k * a, k * b) for a, b in ERABLE] + [
            (-k * a, k * b) for a, b in ERABLE[:0:-1]
        ]
        with repere(x, y, 1, angle):
            remplir(trace(*pts), c)

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 60),
            degrade(0, 0, 0, 44, "#2A86DE", "#6EBEF2", "#CEEEFA", "#FFF6E2"),
        )
        alea = random.Random(3)
        nuage(44.0, 11.4, 12.0, 3.4, "#FFFFFF", "#F2F8FF", "#A2C6EA", alea, 20)
        nuage(72.0, 6.6, 9.0, 2.6, "#FFFFFF", "#F2F8FF", "#A2C6EA", alea, 16)
        nuage(12.0, 24.0, 12.0, 3.4, "#FFFFFF", "#F2F8FF", "#AED2F0", alea, 18)
        volee(
            [(50 + 2.6 * k, 5.6 + 1.0 * abs(k), 0.72) for k in range(-4, 5)], "#3E4E7E"
        )  # bernaches en V

    def rocheuses():
        alea = random.Random(12)
        montagne(
            [
                (33, 36),
                (38.6, 24),
                (42.4, 28.4),
                (47.2, 17.2),
                (51.4, 24.0),
                (56.6, 13.4),
                (61.4, 22.6),
                (65.4, 16.8),
                (69.6, 24.4),
                (74.0, 17.6),
                (79.0, 26.4),
                (84.0, 19.6),
                (91, 34),
            ],
            44,
            "#8E9EC6",
            "#4E629A",
            alea,
            ("#FFFFFF", "#A6C6EE"),
            28.4,
        )
        brume(33, 9, "#D6EEF6", 150)

    def sapin(x, y, h, c1, c2):
        for k in range(4):
            t = k / 4
            l = 0.23 * h * (1 - 0.7 * t)
            remplir(
                trace(
                    (x - l, y - h * t),
                    (x, y - h * (t + 0.42)),
                    (x + l, y - h * t),
                    (x, y - h * (t - 0.03)),
                ),
                mix(c1, c2, t),
            )

    def tour_cn():
        """La tour de Toronto et quelques gratte-ciel."""
        for x, h, l, c in (
            (31.0, 9.0, 2.2, "#8EB2D6"),
            (33.4, 12.6, 2.0, "#6E96C6"),
            (41.6, 11.0, 2.4, "#7EA6CE"),
            (44.2, 7.6, 2.2, "#9EBEDE"),
            (29.0, 6.4, 2.0, "#A2C2DE"),
        ):
            remplir(rect(x, 44 - h, l, h), c)
            for k in range(int(h)):
                ligne(
                    x + 0.3, 43.6 - k, x + l - 0.3, 43.6 - k, rgba("#FFFFFF", 90), 0.16
                )
        x = 38.2
        remplir(
            trace(
                (x - 1.7, 44),
                (x - 0.7, 34, x - 0.5, 22.6),
                (x + 0.5, 22.6),
                (x + 0.7, 34, x + 1.7, 44),
            ),
            degrade(x - 1.6, 0, x + 1.6, 0, "#FFFFFF", "#D2DAE6", "#8E9EBE"),
        )
        remplir(
            trace(
                (x - 1.0, 23.8),
                (x - 2.9, 22.4),
                (x - 2.9, 21.0),
                (x - 1.8, 19.8),
                (x + 1.8, 19.8),
                (x + 2.9, 21.0),
                (x + 2.9, 22.4),
                (x + 1.0, 23.8),
            ),
            degrade(x - 3, 0, x + 3, 0, "#FFFFFF", "#C2CCDE", "#7E8EB2"),
        )
        ligne(x - 2.8, 21.7, x + 2.8, 21.7, "#3E5682", 0.7)
        remplir(rect(x - 0.5, 14.8, 1.0, 5.2), "#D2DAE6")
        ligne(x, 15.0, x, 8.6, "#E2304A", 0.42)
        ligne(x, 12.6, x, 11.0, "#FFFFFF", 0.42)
        remplir(rect(x - 0.9, 15.6, 1.8, 1.0), "#FFFFFF")

    def lac_moraine():
        """Eau d'un bleu laiteux au pied des dix pics."""
        remplir(
            trace((40, 40.4), (60, 39.4, 82, 40.4), (82, 46), (40, 46)),
            degrade(0, 39.6, 0, 45, "#2EB6E2", "#4EDEE2"),
        )
        for x, y, l in ((52, 40.8, 6), (62, 41.4, 8), (57, 42.4, 5), (70, 42.2, 5)):
            ligne(x - l / 2, y, x + l / 2, y, rgba("#FFFFFF", 180), 0.22)

    def foret():
        """Sapins et érables en feu, au bord de la rivière."""
        alea = random.Random(15)
        remplir(
            trace(
                (-3, 44),
                (-3, 36.6),
                (14, 37.4),
                (30, 40.2),
                (46, 42.0),
                (54, 44.4),
                (54, 50),
                (-3, 56),
            ),
            degrade(0, 36, 0, 50, "#3E7E4E", "#1E5E4A"),
        )
        remplir(
            trace((70, 45), (78, 40), (104, 38), (104, 60), (84, 52)),
            degrade(0, 38, 0, 56, "#3E7E4E", "#1E5E4A"),
        )
        for k in range(17):
            x = -1.6 + 3.3 * k + alea.uniform(-0.6, 0.6)
            sapin(x, 43.6 + 0.02 * x, alea.uniform(5.0, 8.6), "#1E5E4E", "#5E9E5E")
        for k in range(6):
            x = 48 + 3.1 * k
            sapin(x, 40.8, alea.uniform(2.0, 3.0), "#1E5E5E", "#4E8E72")
        rouge, orange, or_ = (
            ("#A2203A", "#DE3A36", "#FF6E3E", "#FFB25E"),
            ("#C24E26", "#F2802E", "#FFB23E", "#FFE27E"),
            ("#D28E1E", "#FFBE2E", "#FFDE5E", "#FFF6A2"),
        )
        for x, y, q, t in (
            (1.0, 42.6, 3.4, rouge),
            (6.6, 44.2, 2.8, orange),
            (12.0, 44.6, 2.6, or_),
            (45.0, 43.2, 2.0, orange),
            (48.6, 43.8, 1.7, rouge),
            (41.6, 43.6, 1.8, or_),
        ):
            frondaison([(x, y, q)], t, alea, 0.8)

    # 1.3 -- Québec ------------------------------------------------------------

    def tourelle(x, y, l, h, toit):
        """Tour ronde au toit pointu."""
        remplir(
            rect(x - l, y - h, 2 * l, h),
            degrade(x - l, 0, x + l, 0, "#F29A62", "#D2704A", "#8E4648"),
        )
        for k in range(int(h / 2.2)):
            remplir(rect(x - 0.36 * l, y - h + 0.7 + 2.2 * k, 0.5 * l, 1.1), "#FFF2D2")
        remplir(
            trace((x - 1.2 * l, y - h), (x, y - h - 3.4 * l), (x + 1.2 * l, y - h)),
            degrade(
                x - l,
                0,
                x + l,
                0,
                mix(toit, "#FFFFFF", 0.3),
                toit,
                mix(toit, "#1E2E4E", 0.5),
            ),
        )
        ligne(x, y - h - 3.2 * l, x, y - h - 4.2 * l, "#3E4E5E", 0.2)

    def aile(x, y, l, h, t, toit, n):
        """Corps de bâtiment : briques, fenêtres, toit raide à lucarnes."""
        remplir(rect(x, y - h, l, h), degrade(x, 0, x + l, 0, "#F2965E", "#CE6E48"))
        fen = QPainterPath()
        for i in range(n):
            for j in range(max(1, int(h / 1.9))):
                fen.addRect(
                    QRectF(
                        x + l * (i + 0.28) / n, y - h + 0.5 + 1.9 * j, 0.44 * l / n, 1.0
                    )
                )
        remplir(fen, "#FFF2D2")
        ligne(x - 0.2, y - h, x + l + 0.2, y - h, "#FFE2BE", 0.36)
        remplir(
            trace(
                (x - 0.3, y - h),
                (x + 0.07 * l, y - h - t),
                (x + 0.93 * l, y - h - t),
                (x + l + 0.3, y - h),
            ),
            degrade(0, y - h - t, 0, y - h, mix(toit, "#FFFFFF", 0.24), toit),
        )
        for i in range(max(2, n - 2)):
            u = x + l * (i + 0.7) / (max(2, n - 2) + 0.4)
            remplir(
                trace(
                    (u - 0.42, y - h - 0.1),
                    (u - 0.42, y - h - 0.9),
                    (u, y - h - 1.5),
                    (u + 0.42, y - h - 0.9),
                    (u + 0.42, y - h - 0.1),
                ),
                "#FFE2BE",
            )

    def frontenac():
        """Le château Frontenac, perché sur le cap Diamant."""
        vert, cuivre = "#4E9E86", "#8E5A4E"
        remplir(
            trace(
                (69, 47.5),
                (71.0, 43.6),
                (74, 42.4),
                (104, 41.6),
                (104, 58),
                (90, 53.4),
                (78, 49),
            ),
            degrade(0, 42, 0, 56, "#C2B2A6", "#7E7A8E"),
        )
        aile(76.6, 42.6, 7.4, 7.4, 3.6, vert, 6)
        aile(93.0, 42.4, 9.0, 8.6, 3.8, vert, 6)
        tourelle(75.8, 42.8, 1.35, 8.6, vert)
        # Donjon central
        aile(83.4, 42.4, 9.8, 17.0, 6.8, cuivre, 6)
        for x in (83.6, 93.0):
            tourelle(x, 42.4, 1.1, 18.4, cuivre)
        for x in (86.6, 90.0):
            ligne(x, 18.8, x, 15.2, "#5E4E5E", 0.3)
        remplir(trace((90.0, 15.2), (92.4, 15.7), (90.0, 16.6)), "#E2304A")
        remplir(rect(87.9, 17.6, 0.9, 2.0), "#CE6E48")
        aile(80.4, 43.4, 6.2, 5.6, 2.8, vert, 5)
        aile(89.6, 43.4, 6.8, 5.2, 2.8, vert, 5)
        tourelle(88.2, 43.8, 1.6, 7.0, vert)
        tourelle(97.6, 43.6, 1.6, 7.6, vert)
        remplir(rect(72.6, 43.4, 32, 1.1), "#FFE6CE")
        alea = random.Random(18)
        for x, y, q, t in (
            (72.4, 46.4, 2.0, 0),
            (76.4, 47.4, 1.9, 1),
            (81.0, 48.4, 2.1, 0),
            (86.0, 49.6, 2.0, 1),
            (91.0, 51.0, 2.3, 0),
            (96.4, 52.0, 2.3, 1),
            (101, 53.4, 2.5, 0),
        ):
            frondaison(
                [(x, y, q)],
                (
                    ("#A2203A", "#DE3A36", "#FF6E3E", "#FFB25E"),
                    ("#C24E26", "#F2802E", "#FFB23E", "#FFE27E"),
                )[t],
                alea,
                0.8,
            )

    # 1.4 -- Les chutes du Niagara ---------------------------------------------

    LEVRE = lisser(
        [
            (-4, 58.4),
            (10, 55.6),
            (22, 53.2),
            (31, 50.2),
            (42, 47.0),
            (56, 45.8),
            (69, 47.0),
            (81, 50.0),
            (92, 54.2),
            (104, 59.0),
        ],
        8,
    )
    FOND = lisser(
        [
            (-4, 87),
            (10, 81),
            (22, 76.4),
            (31, 73.0),
            (42, 70.4),
            (56, 69.6),
            (69, 70.8),
            (81, 74.0),
            (92, 79.0),
            (104, 85),
        ],
        8,
    )

    def riviere():
        """L'eau file vers le vide."""
        remplir(
            trace(
                (-4, 46.6),
                (22, 45.4),
                (44, 44.2),
                (72, 45.2),
                (88, 49.6),
                (104, 55.4),
                *LEVRE[::-1]
            ),
            degrade(0, 44, 0, 58, "#4EDEE2", "#2EBEC6", "#8EEEE2"),
        )
        alea = random.Random(30)
        for _ in range(nombre(110)):
            x = alea.uniform(-2, 80)
            k = min(range(len(LEVRE)), key=lambda i: abs(LEVRE[i][0] - x))
            y = LEVRE[k][1] - alea.uniform(0.4, 8.0)
            if y > 45.2:
                ligne(
                    x,
                    y,
                    x + alea.uniform(0.8, 2.6),
                    y + alea.uniform(-0.2, 0.3),
                    rgba("#FFFFFF", 200),
                    0.3,
                )

    def chutes():
        """Le fer à cheval, vu du bassin."""
        rideau = trace(*LEVRE, *FOND[::-1])
        remplir(
            rideau,
            degrade(
                0,
                0,
                100,
                0,
                "#5EC6D6",
                "#A6EAF0",
                "#E6FCFF",
                "#D2F6FA",
                "#8EDEE8",
                "#4EB2CA",
            ),
        )
        with decoupe(rideau):
            alea = random.Random(31)
            for _ in range(2):
                for k in range(0, len(LEVRE), 1):
                    (x, y), (_, yb) = LEVRE[k], FOND[k]
                    x += alea.uniform(-0.7, 0.7)
                    u = (x - 54) / 54
                    plume(
                        x,
                        y - 0.6,
                        90 - 7 * u,
                        (yb - y) * alea.uniform(0.6, 1.1),
                        alea.uniform(0.34, 0.8),
                        rgba(
                            alea.choice(("#FFFFFF", "#FFFFFF", "#D2F6FA", "#5ECEDA")),
                            215,
                        ),
                    )
        trait(
            trace(*[(x, y + 0.7) for x, y in LEVRE], ferme=False),
            rgba("#1EA6A6", 170),
            1.5,
        )
        trait(trace(*[(x, y - 0.2) for x, y in LEVRE], ferme=False), "#F2FFFF", 0.7)

    def bassin():
        remplir(
            trace(*FOND, (104, 96), (-4, 96)),
            degrade(0, 70, 0, 93, "#A2F2EA", "#3EC2BE", "#0E8296"),
        )
        alea = random.Random(32)
        vagues(76, 93, ("#FFFFFF", "#D2FCF6", "#0E7286"), alea, 170)
        for x, y, rx, ry, a in (
            (54, 66, 26, 11, 210),
            (30, 74, 20, 7, 230),
            (80, 74, 20, 7, 230),
            (56, 72, 36, 6, 235),
            (5, 83, 20, 7, 235),
            (100, 84, 14, 5, 220),
            (62, 56, 12, 12, 90),
        ):
            halo(x, y, rx, ry, "#FFFFFF", a)

    def arc_en_ciel():
        for k, c in enumerate(
            ("#FF4E5E", "#FF9E3E", "#FFE24E", "#5ED27E", "#4EB2F2", "#9E7EE2")
        ):
            q = 27.0 - 0.95 * k
            p = trace(
                *[
                    (
                        77 - q * math.cos(math.radians(a)),
                        87 - 1.02 * q * math.sin(math.radians(a)),
                    )
                    for a in range(8, 173, 4)
                ],
                ferme=False
            )
            trait(p, rgba(c, 120), 1.05)

    # 1.5 -- La police montée --------------------------------------------------

    def bois(c, ombre):
        """Une palme de bois d'orignal, dressée vers la droite."""
        pts = [
            (0, 0),
            (1.6, -2.6),
            (3.4, -3.2),
            (6.6, -2.0),
            (9.6, -2.6),
            (7.6, -3.6),
            (10.8, -5.4),
            (8.0, -5.4),
            (10.4, -8.4),
            (7.4, -7.2),
            (8.4, -10.8),
            (5.6, -8.4),
            (5.4, -11.6),
            (3.6, -8.2),
            (2.0, -9.6),
            (1.8, -6.4),
            (0.4, -4.4),
            (-1.2, -1.0),
        ]
        p = trace(*lisser(pts, 5))
        remplir(p, degrade(0, 0, 8, -9, ombre, c, mix(c, "#FFFFFF", 0.35)))
        trait(p, rgba("#5E3E2E", 120), 0.22)

    def orignal():
        """Il freine des quatre sabots au bord du vide. Origine aux sabots avant, tourné vers la droite."""
        brun, clair, sombre, patte = "#7E5240", "#A87656", "#4A2E32", "#D2BEAA"
        # Pattes du fond
        membre([(-7.6, -13.0), (-3.6, -6.4), (-0.6, 0.2)], (2.4, 1.2, 0.95), sombre)
        membre([(-19.6, -11.0), (-15.4, -6.6), (-11.0, 0.8)], (3.0, 1.3, 0.95), sombre)
        with repere(0.8, -25.4, 0.86, -14, -1):
            bois("#D2A67A", "#8E664E")
        # Corps
        corps = trace(
            *lisser(
                [
                    (-3.0, -20.0),
                    (-6.6, -22.4),
                    (-10.4, -22.0),
                    (-15.0, -18.8),
                    (-20.4, -17.0),
                    (-23.6, -13.6),
                    (-22.6, -8.8),
                    (-17.6, -7.4),
                    (-10.0, -7.2),
                    (-4.4, -8.6),
                    (-1.4, -13.0),
                    (-3.0, -20.0),
                ],
                8,
            )
        )
        remplir(corps, degrade(0, -23, 0, -7, clair, brun, sombre))
        remplir(trace((-23.0, -14.6), (-24.8, -12.6), (-23.4, -11.4)), sombre)
        # Pattes du dessus, raidies
        for pts in (
            [(-6.0, -13.0), (-1.4, -6.6), (2.0, 0.0)],
            [(-19.4, -12.0), (-18.4, -6.2), (-13.0, 0.4)],
        ):
            a, b, c = pts
            membre(pts, (3.3 if a[0] < -10 else 2.9, 1.5, 1.1), brun)
            membre([((b[0] + c[0]) / 2, (b[1] + c[1]) / 2), c], (1.15, 1.05), patte)
            remplir(
                trace(
                    (c[0] - 1.1, c[1] - 0.6),
                    (c[0] + 1.2, c[1] - 0.8),
                    (c[0] + 2.4, c[1] + 0.9),
                    (c[0] - 1.0, c[1] + 0.9),
                ),
                "#2E2230",
            )
        # Encolure, longue tête au nez bombé, barbiche
        remplir(
            trace((1.0, -17.4), (1.4, -14.0, 0.4, -11.0), (3.2, -13.0, 3.6, -17.6)),
            sombre,
        )
        tete = trace(
            *lisser(
                [
                    (-6.4, -19.6),
                    (-3.6, -23.4),
                    (0.2, -25.8),
                    (3.4, -25.4),
                    (6.2, -22.8),
                    (9.2, -20.8),
                    (11.0, -18.4),
                    (10.2, -15.8),
                    (7.6, -15.2),
                    (5.2, -16.8),
                    (2.6, -17.8),
                    (-0.6, -15.4),
                    (-4.0, -13.4),
                ],
                8,
            )
        )
        remplir(tete, degrade(-2, -26, 4, -14, clair, brun, "#64403A"))
        with decoupe(tete):
            halo(9.6, -17.0, 3.6, 2.8, "#C29A7E", 230)
        ovale(9.7, -18.9, 0.62, 0.8, sombre)
        courbe(5.8, -16.6, 8.0, -15.8, 10.2, -16.8, sombre, 0.36)
        for x in (4.0, 1.7):
            ovale(x, -23.0, 1.35, 1.6, "#FFFFFF")
            ovale(x + 0.45, -22.7, 0.7, 0.9, "#1E1420")
            ovale(x + 0.6, -23.2, 0.24, 0.26, "#FFFFFF")
        remplir(
            trace(
                (-1.4, -24.6), (-5.4, -27.6, -6.6, -25.2), (-5.0, -23.0, -1.6, -23.4)
            ),
            brun,
        )
        remplir(
            trace(
                (-2.0, -24.4), (-4.8, -26.2, -5.6, -25.0), (-4.4, -23.8, -2.0, -23.8)
            ),
            "#E2B29A",
        )
        with repere(0.8, -25.4, 1.0, -8):
            bois("#F2CE9E", "#A27A56")

    def gendarme():
        """Tunique rouge, chapeau à large bord ; il tire sur les rênes."""
        rouge, sombre, peau, cuir = "#EE2A34", "#A2142E", "#E8AE86", "#7E4A2E"
        # Jambe : culotte marine à bande jaune, botte
        membre(
            [(-12.6, -19.0), (-7.6, -17.0), (-9.0, -12.0)], (2.4, 2.0, 1.4), "#263056"
        )
        courbe(-13.0, -20.2, -8.2, -19.4, -6.6, -16.4, "#FFD23E", 0.5)
        membre([(-8.8, -13.6), (-9.6, -8.0)], (1.6, 1.4), cuir)
        remplir(
            trace(
                (-11.0, -8.6), (-8.4, -8.8), (-5.8, -7.2), (-5.8, -6.4), (-11.0, -6.4)
            ),
            "#5E3224",
        )
        # Rênes
        courbe(-6.2, -25.0, 0.0, -20.4, 6.6, -18.4, "#4A2A22", 0.4)
        # Buste penché en arrière
        buste = trace(
            (-15.6, -19.2),
            (-16.6, -25.0, -15.2, -29.4),
            (-12.4, -31.0, -9.8, -29.0),
            (-9.4, -24.0, -9.8, -19.0),
        )
        remplir(buste, degrade(-16, 0, -9, 0, sombre, rouge, "#FF5E52"))
        with decoupe(buste):
            ligne(-17, -21.6, -8, -21.2, cuir, 1.2)
            ligne(-15.8, -29.4, -9.4, -21.4, cuir, 0.7)
        ovale(-10.7, -21.3, 0.62, 0.62, "#FFD23E")
        for k in range(3):
            ovale(-10.7, -27.6 + 1.9 * k, 0.32, 0.32, "#FFD23E")
        # Bras tendu vers les rênes
        membre(
            [(-13.0, -27.4), (-10.0, -23.6), (-6.6, -25.0)], (1.75, 1.4, 1.15), sombre
        )
        membre(
            [(-12.9, -27.6), (-9.9, -23.9), (-6.7, -25.2)], (1.45, 1.1, 0.9), "#FF4A46"
        )
        ovale(-6.0, -25.2, 1.1, 1.0, cuir)
        # Tête, chapeau
        remplir(
            trace(
                (-14.2, -35.2),
                (-14.8, -31.6, -13.2, -30.8),
                (-12.6, -32.0, -12.6, -35.2),
            ),
            "#8E5236",
        )
        membre([(-12.4, -30.0), (-12.0, -31.6)], (1.1, 1.0), "#CE8E6A")
        ovale(
            -11.4,
            -33.2,
            2.5,
            2.7,
            radial(-10.6, -34.0, 4.0, "#FFD2AE", peau, "#D2926E"),
        )
        remplir(
            trace(
                (-14.0, -35.4),
                (-14.4, -32.8, -13.4, -31.4),
                (-12.8, -33.0, -12.9, -35.4),
            ),
            "#8E5236",
        )
        ovale(-12.9, -32.7, 0.6, 0.8, "#D2926E")
        ovale(-10.0, -33.4, 0.66, 0.84, "#FFFFFF")
        ovale(-9.8, -33.3, 0.38, 0.5, "#1E1420")
        ovale(-11.7, -33.4, 0.6, 0.8, "#FFFFFF")
        ovale(-11.5, -33.3, 0.36, 0.48, "#1E1420")
        ovale(-9.0, -32.4, 0.6, 0.44, "#E29A76")
        ovale(-10.1, -31.5, 0.62, 0.5, "#8E2230")
        remplir(
            trace(
                (-12.9, -32.2),
                (-13.6, -30.6, -11.0, -30.2),
                (-12.6, -31.0, -12.5, -32.6),
            ),
            "#D2926E",
        )
        remplir(
            trace(
                (-14.4, -35.4),
                (-14.2, -38.4, -12.8, -39.2),
                (-11.6, -38.6),
                (-10.4, -39.2),
                (-9.2, -38.2, -8.8, -35.6),
            ),
            degrade(-14, 0, -9, 0, "#D2AE7E", "#A27E56"),
        )
        ligne(-14.4, -35.9, -8.8, -35.9, "#5E3224", 0.7)
        ovale(-11.6, -35.2, 5.6, 0.95, "#8E6A46")
        ovale(-11.6, -35.4, 5.6, 0.8, "#D2AE7E")

    def eclaboussures(liste):
        for x, y, q in liste:
            remplir(
                trace(
                    (x, y - 1.2 * q),
                    (x + 0.8 * q, y + 0.2 * q, x, y + 0.6 * q),
                    (x - 0.8 * q, y + 0.2 * q, x, y - 1.2 * q),
                ),
                "#FFFFFF",
            )

    # 1.6 -- Les voleurs de sirop ----------------------------------------------

    def baril(x, y, e, angle):
        """Baril de sirop, marqué d'une feuille."""
        with repere(x, y, e, angle):
            p = trace(
                (-3.2, -4.6),
                (0, -5.4, 3.2, -4.6),
                (4.2, 0, 3.2, 4.6),
                (0, 5.4, -3.2, 4.6),
                (-4.2, 0, -3.2, -4.6),
            )
            remplir(p, degrade(-4, 0, 4, 0, "#FFFFFF", "#E2E8F2", "#9EAACA"))
            with decoupe(p):
                for yy in (-3.4, 3.4):
                    ligne(-5, yy, 5, yy, "#7E8EB2", 0.7)
            ovale(0, -4.6, 3.1, 0.8, "#C27A1E")
            ovale(0, -4.5, 2.5, 0.5, "#FFB22E")
            erable(0, 0.2, 2.0, 0, "#E2203A")

    def queue_plate(x, y, angle):
        """Queue de castor à écailles."""
        with repere(x, y, 1, angle):
            p = trace(
                (0, -0.8),
                (2.4, -2.8, 6.4, -2.2),
                (8.4, 0, 6.4, 2.2),
                (2.4, 2.8, 0, 0.8),
            )
            remplir(p, degrade(0, -2.4, 0, 2.4, "#7E6A6E", "#4A3A46"))
            with decoupe(p):
                for k in range(-3, 9):
                    ligne(k, -3, k + 3, 3, rgba("#1E1420", 110), 0.2)
                    ligne(k + 3, -3, k, 3, rgba("#1E1420", 110), 0.2)

    def castor(cri, regard):
        """Buste de castor masqué ; origine à l'assise."""
        brun, vif, sombre = "#9E5A36", "#D28A52", "#5E3028"
        remplir(
            trace(
                (-4.4, 1.0),
                (-5.0, -5.0, -2.4, -7.4),
                (2.4, -7.4),
                (5.0, -5.0, 4.4, 1.0),
            ),
            degrade(-5, 0, 5, 0, brun, vif, brun),
        )
        ovale(0, -2.4, 2.7, 3.4, "#E8B27E")
        for s in (-1, 1):
            ovale(3.3 * s, -13.2, 1.25, 1.25, sombre)
            ovale(3.3 * s, -13.1, 0.66, 0.66, "#D28A72")
        tete = trace(
            (-4.5, -9.6),
            (-4.6, -14.6, 0, -14.6),
            (4.6, -14.6, 4.5, -9.6),
            (3.9, -5.8, 0, -5.8),
            (-3.9, -5.8, -4.5, -9.6),
        )
        remplir(tete, radial(-1.0, -12.6, 7.0, vif, brun, "#8E4A30"))
        with decoupe(tete):
            remplir(
                trace(
                    (-6, -12.6), (0, -13.4, 6, -12.6), (6, -9.6), (0, -8.8, -6, -9.6)
                ),
                "#241C2E",
            )
        for s in (-1, 1):  # nœud du masque et joues
            ovale(2.4 * s, -7.6, 1.9, 1.35, "#E8B27E")
            ovale(1.9 * s, -10.9, 1.25, 1.35, "#FFFFFF")
            ovale(
                1.9 * s + 0.5 * regard[0],
                -10.9 + 0.5 * regard[1],
                0.66,
                0.76,
                "#1E1420",
            )
            ovale(
                1.9 * s + 0.5 * regard[0] + 0.2,
                -11.2 + 0.5 * regard[1],
                0.22,
                0.24,
                "#FFFFFF",
            )
        ovale(0, -8.9, 1.2, 0.85, "#2E1A22")
        ovale(-0.3, -9.2, 0.4, 0.2, "#C2A2A2")
        if cri:
            ovale(0, -6.3, 1.9, 1.7, "#7E1430")
            ovale(0, -5.5, 1.1, 0.6, "#FF7E8E")
        else:
            courbe(-1.7, -6.8, 0, -5.8, 1.7, -6.8, sombre, 0.36)
        remplir(rect(-0.95, -7.8, 0.9, 1.6), "#FFFBE2")
        remplir(rect(0.05, -7.8, 0.9, 1.6), "#FFFBE2")

    def canot():
        """Canot rouge en plein vol, chargé de barils. Origine au milieu de la coque, long de 34."""
        vif = trace(
            (-17.6, -5.8),
            (-9, -1.4, 0, -1.4),
            (9, -1.4, 17.6, -5.8),
            (17.4, -3.2, 15.0, 0.6),
            (12.6, 4.2, 7.0, 4.2),
            (-7.0, 4.2),
            (-12.6, 4.2, -15.0, 0.6),
            (-17.4, -3.2, -17.6, -5.8),
        )
        queue_plate(12.4, -3.4, -24)
        baril(-2.2, -4.6, 0.92, -4)
        baril(4.6, -4.4, 0.92, 5)
        baril(1.4, -11.6, 0.86, 8)
        baril(-15.4, -9.6, 0.96, -118)
        with repere(-8.0, -2.4, 0.94, -6):
            castor(False, (-0.6, 0.8))
        with repere(11.4, -3.0, 0.98, 5):
            # Pagaie brandie, bras en l'air
            ligne(-5.6, -17.6, 6.2, -14.4, "#8E5A36", 0.9)
            ligne(-5.6, -17.8, 6.2, -14.6, "#E2B27E", 0.36)
            remplir(
                trace(
                    (6.0, -15.6), (9.2, -15.8, 11.4, -13.4), (9.6, -11.8, 5.6, -13.4)
                ),
                degrade(6, 0, 11, 0, "#E2B27E", "#C28A56"),
            )
            castor(True, (0.5, 0.9))
            for s in (-1, 1):
                bras = [
                    (3.6 * s, -5.0),
                    (5.8 * s, -8.6),
                    (4.2 * s + 0.2, -15.0 + 0.8 * s),
                ]
                membre(bras, (1.5, 1.2, 1.0), "#8E4A30")
                membre([(a, b - 0.2) for a, b in bras], (1.1, 0.85, 0.75), "#B26A40")
        # Pattes du premier castor sur son baril
        membre(
            [(-10.6, -6.4), (-12.6, -6.8), (-13.4, -9.4)], (1.3, 1.1, 1.0), "#B26A40"
        )
        remplir(vif, degrade(0, -5, 0, 4.4, "#FF5E4E", "#E2203A", "#8E1232"))
        with decoupe(vif):
            for k in range(-3, 4):
                courbe(5 * k, -4, 5 * k + 1.0, 1, 4.2 * k, 5, rgba("#6E0E2E", 90), 0.24)
            halo(-2, 0.4, 13, 1.1, "#FFFFFF", 110)
        trait(
            trace(
                (-17.6, -5.8), (-9, -1.4, 0, -1.4), (9, -1.4, 17.6, -5.8), ferme=False
            ),
            "#8E5A36",
            1.2,
        )
        trait(
            trace(
                (-17.6, -6.0), (-9, -1.7, 0, -1.7), (9, -1.7, 17.6, -6.0), ferme=False
            ),
            "#F2C28E",
            0.5,
        )

    def sirop(x, y1, y2):
        """Filet de sirop doré."""
        p = trace(
            (x + 3.0, y1 - 2.6),
            (x - 0.2, y1 - 2.4, x - 1.1, y1 + 3.0),
            (x - 0.8, y1 + 8, x - 0.8, y2),
            (x + 0.9, y2),
            (x + 0.8, y1 + 8, x + 1.2, y1 + 4.0),
            (x + 1.6, y1 + 1.8, x + 3.2, y1 + 1.6),
        )
        remplir(p, degrade(x - 1.2, 0, x + 1.4, 0, "#FFD25E", "#F29E1E", "#B2621E"))
        courbe(
            x + 1.6,
            y1 - 1.4,
            x - 0.3,
            y1 + 0.6,
            x - 0.2,
            y1 + 6,
            rgba("#FFFBD2", 210),
            0.4,
        )
        ligne(x - 0.2, y1 + 7.4, x - 0.2, y2 - 3.0, rgba("#FFFBD2", 210), 0.4)

    # 1.7 -- Le bateau des touristes -------------------------------------------

    def poncho(x, y, e, peau, bras):
        """Touriste en poncho rouge, tête levée."""
        with repere(x, y, e):
            if bras:
                membre(
                    [(1.6, -4.6), (3.4, -7.4), (3.2, -9.6)], (1.0, 0.8, 0.6), "#E2203A"
                )
                ovale(3.2, -10.2, 0.72, 0.8, peau)
                ovale(3.4, -11.0, 2.7, 0.5, "#FFFFFF")
                for k in range(2):
                    ovale(3.4, -11.6 - 0.7 * k, 2.0, 0.5, "#D28E3E")
                    ovale(3.4, -11.8 - 0.7 * k, 2.0, 0.46, "#F2BE72")
            remplir(
                trace((-2.0, -6.0), (0, -7.4, 2.0, -6.0), (3.8, 1.0), (-3.8, 1.0)),
                degrade(-3.6, 0, 3.6, 0, "#FF5E52", "#EE2A34", "#A2142E"),
            )
            ovale(0, -8.4, 2.5, 2.7, "#EE2A34")
            ovale(0.2, -8.4, 1.8, 2.0, peau)
            for s in (-1, 1):
                ovale(0.3 + 0.75 * s, -8.9, 0.28, 0.36, "#1E1420")
            remplir(
                trace(
                    (-0.7, -7.9),
                    (0.3, -7.5, 1.3, -7.9),
                    (1.0, -6.9, 0.3, -6.8),
                    (-0.4, -6.9, -0.7, -7.9),
                ),
                "#8E2230",
            )
            remplir(
                trace(
                    (-1.4, -9.4),
                    (-1.0, -10.6, 0.2, -10.4),
                    (1.6, -10.6, 1.8, -9.4),
                    (0.8, -9.9, -1.4, -9.4),
                ),
                "#5E3A2E",
            )
            erable(0, -3.2, 1.3, 0, "#FFFFFF")

    def crepes(x, y):
        """Pile de crêpes nappée de sirop ; origine au bord de l'assiette."""
        ovale(x, y + 0.4, 8.0, 1.5, "#B2C2DE")
        ovale(x, y, 8.0, 1.4, "#FFFFFF")
        for k in range(5):
            yy = y - 0.8 - 1.3 * k
            d = 0.4 * (-1) ** k
            ovale(x + d, yy + 0.3, 6.1, 1.25, "#B26A2E")
            ovale(x + d, yy - 0.1, 6.1, 1.15, "#F2BE72")
        yy = y - 6.3
        nappe = trace(
            (x - 5.0, yy),
            (x - 3, yy - 1.3, x, yy - 1.3),
            (x + 3, yy - 1.3, x + 5.0, yy),
            (x + 5.2, yy + 3.0, x + 4.2, yy + 3.6),
            (x + 3.2, yy + 3.2, x + 3.0, yy + 1.4),
            (x + 2.0, yy + 1.2, x + 1.4, yy + 3.0),
            (x + 1.2, yy + 5.4, x + 0.2, yy + 5.2),
            (x - 0.8, yy + 4.8, x - 1.0, yy + 1.8),
            (x - 2.4, yy + 1.4, x - 2.8, yy + 2.6),
            (x - 3.2, yy + 4.4, x - 4.2, yy + 3.8),
            (x - 5.2, yy + 3.0, x - 5.0, yy),
        )
        remplir(nappe, degrade(0, yy - 1, 0, yy + 5, "#FFC23E", "#E2861E", "#C26A1E"))
        ovale(x - 2.4, yy - 0.3, 1.5, 0.4, rgba("#FFFBD2", 210))

    def ours():
        """Ours polaire en poncho rouge, langue pendante, assiette tendue. Origine au bastingage."""
        blanc, creme, ombre = "#FFFFFF", "#F6F2E6", "#C2CEE2"
        # Bras du fond
        membre([(5.4, -7.4), (10.4, -8.4), (14.6, -13.2)], (2.7, 2.3, 1.9), ombre)
        cape = trace(
            (-5.4, -13.0),
            (0, -15.6, 5.6, -13.0),
            (9.4, -6.6, 10.2, 2.0),
            (-10.6, 2.0),
            (-9.6, -6.6, -5.4, -13.0),
        )
        remplir(
            cape, degrade(-10, 0, 10, 0, "#B2182E", "#F2343A", "#FF6256", "#D2203A")
        )
        for x1, x2 in ((-3.4, -5.6), (0.4, 0.6), (3.6, 5.8)):
            courbe(
                x1, -9.6, 0.6 * x1 + 0.4 * x2, -4.0, x2, 2.0, rgba("#7E0E2A", 120), 0.4
            )
        # Tête renversée vers le sirop
        with repere(0.6, -17.4, 1.0, -14):
            for s in (-1, 1):
                ovale(4.6 * s, -4.6, 1.9, 1.9, ombre)
                ovale(4.6 * s, -4.4, 1.05, 1.05, "#7E7A92")
            tete = trace(
                (-6.0, 0),
                (-6.4, -6.4, 0, -6.6),
                (6.4, -6.4, 6.0, 0),
                (5.2, 5.2, 0, 5.2),
                (-5.2, 5.2, -6.0, 0),
            )
            remplir(tete, radial(-1.4, -3.0, 9.4, blanc, creme, ombre))
            ovale(1.0, 0.8, 3.4, 2.7, blanc)
            ovale(1.4, -1.0, 1.7, 1.15, "#1E1A2E")
            ovale(1.0, -1.4, 0.56, 0.3, "#A2AAC2")
            remplir(
                trace(
                    (-1.8, 1.0),
                    (1.0, 2.2, 4.0, 0.8),
                    (4.0, 4.4, 1.4, 4.4),
                    (-1.4, 4.2, -1.8, 1.0),
                ),
                "#8E1A36",
            )
            remplir(
                trace(
                    (0.2, 2.8),
                    (1.4, 2.0, 2.8, 2.6),
                    (3.4, 5.8, 2.0, 6.2),
                    (0.4, 6.0, 0.2, 2.8),
                ),
                "#FF7E96",
            )
            ligne(1.5, 3.0, 1.8, 5.2, "#D24E72", 0.24)
            for x in (-2.7, 3.7):
                ovale(x, -2.6, 0.9, 1.15, "#1E1A2E")
                ovale(x + 0.3, -3.0, 0.34, 0.4, "#FFFFFF")
                courbe(x - 1.0, -4.6, x, -5.4, x + 1.0, -4.6, "#8E92AE", 0.36)
            ovale(-4.0, 0.4, 1.1, 0.66, rgba("#FF9EAE", 170))
        # Capuche rabattue et bras tendu
        trait(trace((-5.6, -12.2), (0, -9.6, 5.8, -12.2), ferme=False), "#FF8A7E", 1.6)
        bras = [(-5.6, -8.4), (0.8, -6.4), (8.0, -8.8), (12.0, -12.6)]
        membre(bras, (2.9, 2.6, 2.3, 2.0), "#CED8EA")
        membre([(x, y - 0.4) for x, y in bras], (2.5, 2.2, 1.9, 1.7), blanc)
        membre([(-5.8, -8.6), (-1.6, -7.2)], (3.1, 3.0), "#F2343A")

    def bateau():
        """Avant du bateau, bastingage et drapeaux."""
        halo(37, 93, 36, 3, "#FFFFFF", 200)
        coque_ = trace((8.0, 84.6), (66.0, 84.6), (60.6, 95), (14.0, 95))
        remplir(coque_, degrade(0, 84, 0, 94, "#FFFFFF", "#E2ECF6", "#A2BAD6"))
        remplir(trace((9.4, 87.0), (64.8, 87.0), (63.8, 89.0), (10.6, 89.0)), "#E2203A")
        for k in range(9):
            ovale(15.4 + 5.4 * k, 90.8, 0.95, 0.95, "#3E5E8E")
            ovale(15.2 + 5.4 * k, 90.5, 0.36, 0.36, "#D2F2FF")
        ligne(7.4, 84.4, 66.6, 84.4, "#8EA6CA", 1.0)
        ligne(7.4, 84.1, 66.6, 84.1, "#FFFFFF", 0.5)

    # 1.8 -- La bernache -------------------------------------------------------

    def bernache():
        """Outrée par tout ce raffut ; tournée vers la gauche, origine aux pattes."""
        brun, clair, noir = "#8E6E5A", "#D2B292", "#241E2E"
        for x in (0.4, 3.2):
            ligne(x, -3.4, x - 0.4, 0, noir, 0.8)
            remplir(trace((x + 0.4, -0.5), (x - 2.6, 0.5), (x + 0.4, 0.6)), noir)
        remplir(trace((7.4, -6.6), (11.6, -7.4), (10.6, -4.8), (6.4, -3.8)), noir)
        corps = trace(
            *lisser(
                [
                    (-4.6, -8.4),
                    (-1.6, -11.0),
                    (4.0, -10.0),
                    (9.0, -6.8),
                    (6.0, -3.4),
                    (0.6, -2.4),
                    (-3.8, -4.2),
                    (-4.6, -8.4),
                ],
                8,
            )
        )
        remplir(corps, degrade(0, -11, 0, -2, clair, brun, "#FFF6E6"))
        # Aile dressée, bord en dents de plumes
        for k in range(7):
            a = -118 + 13 * k
            plume(
                0.6 + 0.8 * k,
                -8.0 + 0.2 * k,
                a,
                11.0 - 0.7 * k,
                1.35,
                mix("#5E4642", "#A2826A", k / 6),
                "#D2B292",
            )
        plumes(
            [(-0.6, -8.6), (3.0, -8.4), (6.6, -7.0)],
            [(0.6, -5.4), (3.8, -5.2), (6.6, -4.8)],
            3,
            6,
            lambda u, v: 16 + 14 * u,
            3.4,
            0.9,
            ("#7E5E4E", "#A2826A", "#E2C6A2"),
            "#E2C6A2",
        )
        ovale(-3.2, -7.2, 2.4, 3.0, "#E8D2B6")
        membre(
            [(-3.0, -8.4), (-4.8, -12.2), (-3.8, -15.6), (-5.0, -18.0)],
            (1.9, 1.35, 1.2, 1.5),
            noir,
        )
        ovale(-5.4, -18.4, 2.1, 1.8, noir)
        remplir(
            trace(
                (-4.6, -19.8),
                (-3.0, -18.4, -4.2, -16.4),
                (-6.0, -16.4, -6.2, -17.4),
                (-5.2, -18.2, -4.6, -19.8),
            ),
            "#FFFFFF",
        )
        remplir(
            trace((-7.0, -19.2), (-9.6, -20.6), (-10.4, -20.0), (-7.2, -17.8)),
            "#3A3242",
        )
        remplir(
            trace((-7.0, -17.8), (-9.6, -16.2), (-9.2, -15.6), (-6.6, -16.6)), "#3A3242"
        )
        remplir(
            trace(
                (-7.0, -18.4),
                (-9.2, -19.4),
                (-8.4, -17.8),
                (-9.0, -16.6),
                (-6.8, -17.2),
            ),
            "#E2506E",
        )
        ovale(-6.2, -19.2, 0.6, 0.62, "#FFFFFF")
        ovale(-6.35, -19.15, 0.34, 0.38, "#1E1420")
        ligne(-7.1, -20.3, -5.5, -20.1, "#FFFFFF", 0.3)

    def rive():
        """Rochers et érables au premier plan, à droite."""
        alea = random.Random(40)
        branche(
            [(103, 95), (99.6, 82), (98.8, 72), (101, 62)],
            (2.2, 1.6, 1.2, 0.8),
            "#4E3438",
            "#8E6256",
            "#C2927A",
            7,
        )
        branche(
            [(99.0, 74), (94.6, 68.6), (90.0, 66.4)],
            (0.9, 0.6, 0.3),
            "#4E3438",
            "#8E6256",
            "#C2927A",
            8,
        )
        frondaison(
            [
                (101, 60.6, 5.0),
                (95.0, 63.6, 4.0),
                (90.4, 66.0, 2.8),
                (101.6, 68.4, 3.6),
            ],
            ("#A2203A", "#DE3036", "#FF5E3A", "#FFA24E"),
            alea,
            1.1,
        )
        for x, y, rx, ry in (
            (98, 92.6, 6.6, 4.4),
            (79, 93.4, 5.0, 3.0),
            (88.4, 92.2, 7.4, 4.2),
        ):
            rocher(x, y, rx, ry, "#E6D6CE", "#A29AA6", "#4E4E6E", alea)

    # 1.9 -- Frise et drapeau --------------------------------------------------

    def frise():
        """Ceinture fléchée : têtes de flèches et éclairs."""
        painter.fillRect(QRectF(-1, 92.9, 102, 8), QColor("#D2202E"))
        tons = ("#FFF2D6", "#1E3E8E", "#FFC62E", "#1E7E5A", "#FFF2D6", "#D2202E")
        for k in range(-2, 15):
            x = 7.6 * k
            for i, c in enumerate(tons):
                u = x + 0.9 * i
                remplir(
                    trace(
                        (u, 93.2),
                        (u + 1.8, 94.6),
                        (u + 0.8, 94.6),
                        (u + 3.2, 96.6),
                        (u + 0.8, 98.6),
                        (u + 1.8, 98.6),
                        (u, 100),
                        (u + 0.9, 100),
                        (u + 2.9, 98.4),
                        (u + 1.9, 98.4),
                        (u + 4.1, 96.6),
                        (u + 1.9, 94.8),
                        (u + 2.9, 94.8),
                        (u + 0.9, 93.2),
                    ),
                    c,
                )
        ligne(-1, 92.9, 101, 92.9, "#FFF2D6", 0.7)

    def drapeau():
        l, h = 22.4, 11.2
        with cadre_drapeau(l, h):
            remplir(rect(0, 0, l, h), "#FFFFFF")
            for x in (0, 0.75 * l):
                remplir(rect(x, 0, 0.25 * l, h), "#EE1C25")
            erable(l / 2, h / 2, 2000 / 4800 * h, 0, "#EE1C25")

    # 1.10 -- Composition ------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        rocheuses()
        tour_cn()
        lac_moraine()
        foret()
        frontenac()
        riviere()
        chutes()
        bassin()
        arc_en_ciel()
        with repere(25.6, 51.8, 0.84):
            orignal()
            gendarme()
        halo(24.6, 52.6, 7.0, 1.6, "#FFFFFF", 230)
        halo(14.0, 53.4, 6.0, 1.4, "#FFFFFF", 220)
        eclaboussures(
            (
                (30.4, 49.0, 1.0),
                (32.6, 46.4, 0.8),
                (34.4, 49.8, 0.9),
                (36.6, 46.0, 0.7),
                (39.0, 49.0, 0.9),
                (41.6, 45.6, 0.7),
                (43.6, 49.6, 0.8),
                (10.6, 50.6, 0.8),
                (8.4, 48.4, 0.6),
            )
        )
        rive()
        with repere(88.0, 89.0, 0.86):
            bernache()
        for x, e, p, b in (
            (13.6, 0.94, "#C28A62", True),
            (19.8, 0.8, "#FFD2B2", False),
            (60.4, 0.9, "#8E5A42", True),
        ):
            poncho(x, 84.4, e, p, b)
        with repere(33.0, 84.6, 0.94):
            ours()
        crepes(47.4, 72.0)
        bateau()
        with repere(67.4, 53.4, 0.98, 11):
            canot()
        sirop(47.2, 40.6, 66.0)
        for x, y, e, a, c in (
            (79.6, 63.0, 1.1, 24, "#FF5E3A"),
            (72.0, 78.4, 1.3, -30, "#E2303A"),
            (77.0, 84.6, 1.0, 50, "#FFA23E"),
            (5.0, 72.6, 1.2, -20, "#F2503A"),
            (68.6, 33.0, 0.9, 36, "#E2303A"),
        ):
            erable(x, y, e, a, c)
        assombrir_bords("#1E2E6E", 40)
        frise()
        drapeau()
    finally:
        painter.restore()
