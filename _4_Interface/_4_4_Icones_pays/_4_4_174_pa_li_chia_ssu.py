################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.174 – Pa-li-chia-ssu (secteur de Demchok)                                #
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


def draw_pa_li_chia_ssu_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    Haute vallée de l'Indus à plus de 4 000 mètres, dans le secteur disputé de
    Demchok : l'eau turquoise serpente entre des montagnes nues et des sommets
    enneigés. Près d'un chorten, des nomades ont dressé leur tente en poil de
    yak et gardent leurs chèvres ; une grue à cou noir et un kiang, l'âne
    sauvage du Tibet, occupent la rive. Sans drapeau, le statut du territoire
    étant contesté.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (17.0, 16.0)
    VALLEE = 52.0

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

    def croissant(x, y, r, dx, dy, r2, couleur):
        """Disque de rayon r, échancré par un disque de rayon r2 décalé de (dx, dy)."""
        with repere(x, y, r / 100):  # grande échelle : contours nets
            plein, creux = QPainterPath(), QPainterPath()
            plein.addEllipse(QPointF(0, 0), 100, 100)
            creux.addEllipse(
                QPointF(dx * 100 / r, dy * 100 / r), r2 * 100 / r, r2 * 100 / r
            )
            remplir(plein.subtracted(creux), couleur)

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

    def passant(x, y, e, haut, bas, peau="#8A5A3E", coiffe=None, robe=False):
        """Petit personnage debout, vu de loin."""
        ovale(x + 0.5 * e, y, 1.0 * e, 0.22 * e, rgba("#1A1230", 90))
        if robe:
            remplir(
                trace(
                    (x - 0.5 * e, y - 2.3 * e),
                    (x + 0.5 * e, y - 2.3 * e),
                    (x + 0.85 * e, y),
                    (x - 0.85 * e, y),
                ),
                bas,
            )
        else:
            for s in (-1, 1):
                ligne(
                    x + s * 0.2 * e,
                    y - 1.6 * e,
                    x + s * 0.34 * e,
                    y - 0.15 * e,
                    bas,
                    0.42 * e,
                )
        remplir(
            trace(
                (x - 0.62 * e, y - 3.0 * e),
                (x, y - 3.5 * e, x + 0.62 * e, y - 3.0 * e),
                (x + 0.5 * e, y - 1.5 * e),
                (x - 0.5 * e, y - 1.5 * e),
            ),
            haut,
        )
        for s in (-1, 1):
            courbe(
                x + s * 0.55 * e,
                y - 2.95 * e,
                x + s * 0.95 * e,
                y - 2.3 * e,
                x + s * 0.62 * e,
                y - 1.7 * e,
                haut,
                0.28 * e,
            )
        ovale(x, y - 3.75 * e, 0.42 * e, 0.48 * e, peau)
        if coiffe:
            remplir(
                trace(
                    (x - 0.48 * e, y - 3.75 * e),
                    (
                        x - 0.5 * e,
                        y - 4.45 * e,
                        x + 0.5 * e,
                        y - 4.45 * e,
                        x + 0.48 * e,
                        y - 3.75 * e,
                    ),
                    (x, y - 4.0 * e, x - 0.48 * e, y - 3.75 * e),
                ),
                coiffe,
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

    def assombrir_bords(couleur, alpha, x=52, y=46):
        bords = QRadialGradient(QPointF(x, y), 78)
        bords.setColorAt(0.6, rgba(couleur, 0))
        bords.setColorAt(1.0, rgba(couleur, alpha))
        painter.fillRect(QRectF(0, 0, 100, 100), QBrush(bords))

    # 1.2 -- Ciel et montagnes -------------------------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, VALLEE + 1),
            degrade(
                0, 0, 0, VALLEE, "#0B3F92", "#1F6FC4", "#5FAAE2", "#BFE2F0", "#FFF0D8"
            ),
        )
        halo(*SOLEIL, 50, 34, "#FFF9E4", 235)
        rayons(*SOLEIL, 26, 110, "#FFFFFF", 28)
        halo(*SOLEIL, 11, 11, "#FFFFFF", 240)
        ovale(*SOLEIL, 4.4, 4.4, "#FFFFF8")
        alea = random.Random(40)
        for x, y, l, h in ((52, 14, 13, 4.2), (86, 22, 11, 3.8), (34, 27, 8, 2.4)):
            nuage(x, y, l, h, "#FFFFFF", "#FFF4E6", "#9DBCE0", alea, 32)

    def montagnes():
        alea = random.Random(17)
        montagne(
            [
                (-6, 40),
                (6, 31),
                (12, 34),
                (24, 25),
                (31, 30),
                (40, 26),
                (50, 33),
                (61, 22),
                (68, 27),
                (74, 24.6),
                (84, 32),
                (94, 26),
                (106, 34),
            ],
            VALLEE + 2,
            "#C9BCCB",
            "#7C86B4",
            alea,
            ("#FFFFFF", "#AFC2EA"),
            36.5,
            1.0,
        )
        brume(36, 14, "#F2D9CE", 130)
        # Versants nus : ocre, violet, vert-de-gris
        for sommets, jour, ombre in (
            (
                [(-6, 44), (3, 39), (10, 42), (19, 37), (30, 45), (38, 49)],
                "#D99A6E",
                "#8E5E74",
            ),
            (
                [
                    (56, 50),
                    (66, 42),
                    (72, 44),
                    (83, 35.4),
                    (91, 40),
                    (98, 37),
                    (108, 45),
                ],
                "#C98A78",
                "#7E527A",
            ),
            (
                [(26, 50), (37, 43), (44, 45.4), (52, 42), (62, 50)],
                "#E2B07E",
                "#9C7280",
            ),
            ([(-8, 50), (6, 45.6), (14, 48), (24, 52)], "#C9A06E", "#84606E"),
            ([(72, 52), (84, 45.4), (92, 47), (106, 43)], "#D9A678", "#8A5C72"),
        ):
            montagne(sommets, VALLEE + 4, jour, ombre, alea, None, 0, 0.8)
        # Strates colorées
        strates = QPainterPath()
        for _ in range(nombre(60)):
            x, y = alea.uniform(-2, 100), alea.uniform(43, 53)
            strates.moveTo(x, y)
            strates.quadTo(x + 2, y - 0.5, x + alea.uniform(3, 6), y + 0.2)
        trait(strates, rgba("#FFE2B8", 90), 0.2)
        brume(46, 9, "#FFE4C4", 130)

    # 1.3 -- Vallée de l'Indus -------------------------------------------------

    COURS = (
        (66, 54.4),
        (54, 55.6),
        (47, 57.6),
        (56, 60),
        (66, 62.4),
        (60, 66),
        (42, 68),
        (30, 71.6),
        (34, 77),
        (50, 81),
        (56, 87),
        (44, 94),
        (30, 103),
    )

    def vallee():
        alea = random.Random(23)
        remplir(
            trace(
                (-1, 53),
                (30, 51.6, 60, 53.4),
                (80, 54, 101, 51.6),
                (101, 101),
                (-1, 101),
            ),
            degrade(0, 52, 0, 101, "#E9C58E", "#D9B56E", "#A9A05A", "#6E7A4A"),
        )
        # Prairies humides en touches
        for c, n in (
            ("#C9B45E", 260),
            ("#8FA857", 330),
            ("#F2DA9A", 200),
            ("#5E8450", 200),
        ):
            painter.setBrush(rgba(c, 135))
            for _ in range(nombre(n)):
                p = alea.random()
                painter.drawEllipse(
                    QPointF(alea.uniform(-2, 102), 53.4 + 47 * p),
                    (0.8 + 3.6 * p) * alea.uniform(0.6, 1.3),
                    (0.12 + 0.75 * p) * alea.uniform(0.6, 1.2),
                )
        axe = lisser([*COURS], 9)
        larg = (0.25, 0.45, 0.6, 0.8, 1.0, 1.35, 1.8, 2.2, 2.7, 3.4, 4.2, 5.2, 7.0)
        remplir(ruban(axe, larg, -1.24, 1.24), "#FFF0CC")
        remplir(ruban(axe, larg, -1.08, 1.08), "#5E7A5A")
        riviere = ruban(axe, larg)
        remplir(
            riviere,
            degrade(
                0, 54, 0, 101, "#D9F2F2", "#5FC9D9", "#1F9CC4", "#0F6CA4", "#0D4F86"
            ),
        )
        with decoupe(riviere):
            vagues(56, 101, ("#FFFFFF", "#BFF0F2", "#0C5A94"), alea, 330)
        # Bras morts et mares
        for x, y, rx, ry in (
            (14, 61, 6, 0.7),
            (82, 60, 8, 0.8),
            (9, 68, 7, 1.0),
            (88, 71.6, 8, 1.2),
            (74, 57, 4, 0.4),
        ):
            ovale(x, y, rx * 1.08, ry * 1.3, "#6E8450")
            ovale(x, y, rx, ry, degrade(x - rx, 0, x + rx, 0, "#E9F9F4", "#4FB8D4"))
        herbes(
            520,
            (-1, 62, 101, 101),
            2.0,
            ("#E9D27A", "#B9AE58", "#7F9450", "#F7E9A8", "#5E7A4A"),
            alea,
        )

    # 1.4 -- Chorten et drapeaux de prière -------------------------------------

    def chorten(x, base, e):
        with repere(x, base, e):
            halo(1.6, 0.2, 10, 1.3, "#4A3E4E", 170)
            blanc = degrade(-6, 0, 6, 0, "#FFFFFF", "#F7F0E6", "#B4BCD6")
            for l, y, h in ((6.6, 0, 2.2), (5.8, -2.2, 0.8), (5.0, -3.0, 3.4)):
                remplir(rect(-l, y - h, 2 * l, h), blanc)
            ligne(-5.6, -6.6, 5.6, -6.6, "#FFFFFF", 0.7)
            remplir(rect(-5.0, -6.2, 10, 0.7), "#C8553A")
            for px in (-2.8, 0, 2.8):
                remplir(
                    trace((px, -5.2), (px + 0.8, -4.4), (px, -3.6), (px - 0.8, -4.4)),
                    "#E2A03E",
                )
            for i in range(4):
                l = 4.4 - i * 0.55
                remplir(rect(-l, -7.6 - i * 0.8, 2 * l, 0.8), blanc)
            remplir(
                trace(
                    (-2.4, -10.0),
                    (-3.6, -13, -3.0, -14.6, 0, -14.6),
                    (3.0, -14.6, 3.6, -13, 2.4, -10.0),
                ),
                radial(-1.2, -13.4, 5, "#FFFFFF", "#EFE9E4", "#A9B4D2"),
            )
            remplir(
                trace(
                    (-0.9, -10.6), (-0.9, -12.2), (0, -13.4, 0.9, -12.2), (0.9, -10.6)
                ),
                "#8E3A34",
            )
            remplir(rect(-1.1, -15.8, 2.2, 1.3), "#E2A03E")
            for i in range(9):
                l = 1.0 - 0.085 * i
                remplir(
                    rect(-l, -16.5 - i * 0.72, 2 * l, 0.56),
                    degrade(-1, 0, 1, 0, "#FFE08A", "#C8622E"),
                )
            croissant(0, -23.8, 1.0, 0, -0.55, 0.95, "#FFE08A")
            ovale(0, -24.4, 0.5, 0.5, "#FFF6CC")

    def prieres(x1, y1, x2, y2, creux, e, graine):
        """Guirlande de lungta : bleu, blanc, rouge, vert, jaune."""
        corde = trace(
            (x1, y1), ((x1 + x2) / 2, (y1 + y2) / 2 + creux, x2, y2), ferme=False
        )
        trait(corde, "#5E4A4C", 0.12)
        n = int(corde.length() / (1.3 * e))
        alea = random.Random(graine)
        for i in range(1, n):
            p, q = corde.pointAtPercent((i - 0.42) / n), corde.pointAtPercent(
                (i + 0.42) / n
            )
            d, h = alea.uniform(-0.2, 0.9) * e, 1.6 * e
            c = ("#2F6FC4", "#FFFDF4", "#DE3A40", "#2F9A5A", "#FFD23E")[i % 5]
            tissu = trace(
                (p.x(), p.y()),
                (q.x(), q.y()),
                (q.x() + d * 0.7, q.y() + h * 0.5, q.x() + d, q.y() + h),
                ((p.x() + q.x()) / 2 + d, p.y() + h * 1.2, p.x() + d, p.y() + h),
                (p.x() + d * 0.3, p.y() + h * 0.5, p.x(), p.y()),
            )
            remplir(tissu, c)
            remplir(
                tissu,
                degrade(p.x(), 0, q.x(), 0, rgba("#FFFFFF", 60), rgba("#10204A", 60)),
            )

    def muret_mani():
        alea = random.Random(6)
        for i in range(46 if detail else 22):
            x = 25.6 + (i % 23) * 0.62 + alea.uniform(-0.2, 0.2)
            y = 58.6 - (i // 23) * 0.62 + alea.uniform(-0.1, 0.1)
            remplir(
                trace(
                    (x - 0.42, y + 0.3),
                    (x - 0.34, y - 0.34),
                    (x + 0.3, y - 0.4),
                    (x + 0.44, y + 0.26),
                ),
                alea.choice(("#C9B4A0", "#A98E86", "#E2CDB4", "#8E7A80")),
            )
            ligne(x - 0.2, y - 0.04, x + 0.2, y - 0.06, "#FFF6E6", 0.09)

    # 1.5 -- Campement nomade --------------------------------------------------

    def tente(x, y, e):
        """Rebo : tente noire en poil de yak, tendue par des cordes."""
        with repere(x, y, e):
            halo(2, 0.4, 16, 1.7, "#4A3644", 180)
            for x1, y1, x2, y2 in (
                (-7, -5.6, -13.6, 0.6),
                (-3, -8.8, -10, -11.4),
                (4, -8.8, 11.4, -11),
                (8, -5.4, 15, 0.4),
                (-10, -11.4, -13, 0.4),
                (11.4, -11, 14.4, 0),
            ):
                ligne(x1, y1, x2, y2, "#D9C4A0", 0.16)
            for px, py in ((-10, -11.6), (11.4, -11.2)):
                ligne(px, 0.3, px, py, "#6E4A3A", 0.3)
            toile = trace(
                (-10.8, 0),
                (-9.4, -3.6, -7.0, -5.6),
                (-4.6, -6.6, -3, -9.0),
                (0.6, -8.0, 4, -9.0),
                (5.4, -6.6, 8.2, -5.4),
                (10.4, -3.4, 11.8, 0),
            )
            remplir(toile, degrade(-10, 0, 11, 0, "#5E4E58", "#33293A", "#1A1626"))
            with decoupe(toile):
                for i in range(9):  # lés cousus
                    t = i / 8
                    courbe(
                        -3 + 7 * t,
                        -9,
                        -6 + 13 * t,
                        -5,
                        -10.8 + 22.6 * t,
                        0,
                        rgba("#8E7A86", 130),
                        0.16,
                    )
                remplir(
                    trace((-1.6, 0), (-0.8, -5.8), (2.6, -5.8), (3.8, 0)), "#120E1A"
                )
                remplir(
                    trace((-0.9, 0), (-0.3, -4.0), (2.0, -4.0), (2.8, 0)),
                    degrade(0, -4, 0, 0, "#8E3A24", "#FFB45A"),
                )
            trait(trace((-3, -9.0), (0.6, -8.0, 4, -9.0), ferme=False), "#A9929E", 0.26)
            for i, (px, py, r) in enumerate(
                (
                    (0.8, -10.2, 0.6),
                    (1.6, -11.8, 0.9),
                    (1.2, -13.8, 1.2),
                    (2.6, -16, 1.6),
                    (4.6, -18.4, 2.0),
                )
            ):
                halo(px, py, r * 1.4, r, "#FFFFFF", 150 - 22 * i)

    def chevre(x, y, e, c, sens):
        with repere(x, y, e, 0, sens):
            for dx in (-1.4, -0.9, 1.1, 1.6):
                ligne(dx, -1.4, dx, 0, "#4A3A40", 0.3)
            remplir(
                trace(
                    (-2.1, -1.9),
                    (-2.2, -3.6, -0.6, -3.7, 1.2, -3.5),
                    (2.4, -3.4, 2.4, -2, 2.0, -1.2),
                    (0.4, -0.7, -1.2, -0.7, -1.9, -1.1),
                ),
                c,
            )
            remplir(
                trace(
                    (1.6, -3.4),
                    (2.2, -4.8, 3.0, -4.9),
                    (4.0, -4.4),
                    (3.9, -3.8),
                    (3.0, -3.6, 2.4, -2.8),
                ),
                c,
            )
            courbe(2.7, -4.8, 2.4, -6.0, 1.6, -6.4, "#5E4A46", 0.24)
            ovale(3.1, -4.4, 0.13, 0.13, "#1A1420")
            for i in range(4):
                ligne(-1.6 + i, -1.4, -1.6 + i, -0.7, mix(c, "#FFFFFF", 0.4), 0.2)

    def campement():
        tente(77, 63.6, 0.92)
        alea = random.Random(19)
        for i in range(17):
            y = 60.6 + 5.4 * i / 17
            x = 28.4 + (i * 7.3) % 15 + alea.uniform(-0.6, 0.6)
            chevre(
                x,
                y,
                0.5 + (y - 60) * 0.06,
                alea.choice(("#FFFBEF", "#FFFFFF", "#E9D2B4", "#8E6A5A", "#F2E4D0")),
                alea.choice((-1, 1)),
            )
        for x, y, e, r, c in (
            (71.0, 65.6, 1.05, "#A82E36", "#FFC24A"),
            (74, 65.2, 0.8, "#2F6A9E", "#FFFFFF"),
            (46.6, 65.4, 1.0, "#6E2A4A", "#3AA08A"),
        ):
            passant(x, y, e, r, r, "#A86E4C", c, True)
            ligne(
                x - 0.6 * e,
                y - 1.75 * e,
                x + 0.6 * e,
                y - 1.75 * e,
                "#FFD98A",
                0.24 * e,
            )

    # 1.6 -- Grue à cou noir ---------------------------------------------------

    def grue(x, y, e, sens):
        gris = ("#FFFFFF", "#E4E9F2", "#A9B6CE")
        with repere(x, y, e, 0, sens):
            halo(1, 0.3, 9, 1.0, "#3E4A3A", 170)
            for pts in (
                ((1.6, -16.0), (2.6, -8.6), (1.6, 0)),
                ((-0.6, -16.0), (-1.6, -8.0), (-0.8, 0.2)),
            ):
                trait(trace(*pts, ferme=False), "#1E2230", 0.6)
                ovale(*pts[1], 0.5, 0.6, "#1E2230")
                for a in (-1.7, -0.9, 1.0):
                    courbe(
                        pts[2][0],
                        pts[2][1],
                        pts[2][0] + a * 0.5,
                        pts[2][1] - 0.2,
                        pts[2][0] + a,
                        pts[2][1] + 0.4,
                        "#1E2230",
                        0.36,
                    )
            # Tertiaires noires retombantes
            for i in range(8):
                a = math.radians(24 + i * 10)
                courbe(
                    6.0,
                    -19.6 + i * 0.3,
                    10 + i * 0.1,
                    -20 + i * 0.7,
                    6.4 + 8.4 * math.cos(a),
                    -19 + 9.0 * math.sin(a),
                    ("#1E2230", "#3A4058")[i % 2],
                    1.0,
                )
            corps = trace(
                (-6.2, -23.4),
                (-7.0, -19.6, -4.6, -15.8, 0, -15.4),
                (4.4, -15.0, 8.0, -16.4, 9.2, -18.6),
                (7.0, -21.4, 2.0, -24.4, -2.6, -25.6),
                (-4.4, -25.8, -5.8, -25, -6.2, -23.4),
            )
            remplir(corps, degrade(-6, -25, 6, -15, *gris))
            with decoupe(corps):
                plumes(
                    [(-5.6, -23), (-1, -24.6), (4, -22.4)],
                    [(-4, -17.6), (1, -16.4), (8, -17.4)],
                    5,
                    9,
                    lambda s, t: 32 + 8 * s,
                    3.2,
                    0.95,
                    ("#FFFFFF", "#B9C6DC", "#F2F5FA"),
                    rgba("#7A8AAA", 130),
                )
            # Cou noir en S
            cou = lisser(
                [
                    (-4.6, -23.2),
                    (-7.0, -26.6),
                    (-6.4, -31.0),
                    (-4.4, -35.4),
                    (-5.2, -39.0),
                ],
                9,
            )
            remplir(ruban(cou, (2.0, 1.35, 1.05, 0.95, 1.1)), "#12141E")
            remplir(ruban(cou, (2.0, 1.35, 1.05, 0.95, 1.1), 0.25, 0.85), "#3A4260")
            remplir(
                trace(
                    (-3.9, -39.2),
                    (-4.0, -41.4, -7.0, -42.0, -8.0, -40.0),
                    (-8.0, -38.6, -6.6, -37.6, -5.2, -37.8),
                    (-4.2, -38.0, -3.9, -38.6, -3.9, -39.2),
                ),
                "#12141E",
            )
            remplir(
                trace(
                    (-4.8, -41.1),
                    (-6.6, -42.0, -7.8, -40.8),
                    (-7.0, -40.4, -5.8, -40.6, -4.8, -41.1),
                ),
                "#D9302E",
            )
            remplir(
                trace((-7.6, -40.4), (-13.4, -38.4), (-7.4, -38.7)),
                degrade(-13, 0, -7, 0, "#6E7A5E", "#C9CDA6"),
            )
            ovale(-6.5, -39.7, 0.46, 0.44, "#FFE27A")
            ovale(-6.55, -39.7, 0.22, 0.22, "#0A0A12")
            courbe(-5.6, -39.4, -5.0, -39.0, -4.7, -39.6, "#E4E9F2", 0.3)

    # 1.7 -- Kiang -------------------------------------------------------------

    def kiang(x, y, e):
        """Âne sauvage du Tibet : robe châtaine, ventre et membres blancs."""
        roux, clair, creme, noir = "#A85E36", "#D98E52", "#FFF0D6", "#2E1C22"
        with repere(x, y, e):
            painter.save()
            painter.shear(-0.9, 0)
            remplir(
                trace(
                    (-9, 0.4), (-6, 3.6, 8, 4.6, 16, 3.6), (18, 1.8, 11, -0.2, 7, 0.2)
                ),
                rgba("#3E4A3A", 110),
            )
            painter.restore()
            for pts, c in (
                ([(-5.6, -11), (-4.4, -6.4), (-4.6, -3.4), (-3.4, -0.3)], "#D9BE9E"),
                ([(7.0, -11), (5.4, -6.6), (7.0, -3.6), (6.0, -0.3)], "#D9BE9E"),
                ([(-7.6, -11), (-8.0, -6.4), (-8.4, -3.4), (-9.4, -0.1)], creme),
                ([(9.4, -12), (9.0, -7.0), (11.0, -3.8), (10.8, -0.1)], creme),
            ):
                jambe = lisser(pts, 7)
                remplir(ruban(jambe, (2.0, 1.1, 0.72, 0.66)), c)
                trait(
                    ruban(jambe, (2.0, 1.1, 0.72, 0.66), 0.7, 0.75),
                    rgba("#A87A5E", 130),
                    0.12,
                )
                xb, yb = pts[-1]
                remplir(
                    trace(
                        (xb - 0.7, yb - 0.5),
                        (xb + 0.65, yb - 0.5),
                        (xb + 0.9, yb + 0.5),
                        (xb - 1.2, yb + 0.5),
                    ),
                    noir,
                )
            trait(trace((11.4, -17.4), (13.6, -15, 13.4, -11), ferme=False), roux, 0.8)
            remplir(
                trace(
                    (12.9, -12),
                    (12.2, -8, 13.4, -4.4),
                    (14.8, -7, 14.6, -10, 13.9, -12),
                ),
                noir,
            )
            corps = trace(
                (-7.4, -20.4),
                (-3.4, -19.6, 3, -19.4, 7.0, -20.2),
                (10.4, -20.6, 12.2, -18.4, 12.2, -15.4),
                (12.0, -12.6, 11.0, -10.6, 9.4, -9.6),
                (5.6, -9.4, 0, -7.6, -5.4, -8.6),
                (-8.8, -9.4, -10.6, -12.0, -11.4, -15.4),
                (-12.0, -18.4, -13.6, -21.0, -15.0, -22.4),
                (-14.8, -26.0, -12.8, -27.0),
                (-10.6, -25.2, -9.0, -22.2, -7.4, -20.4),
            )
            remplir(corps, degrade(-4, -21, 2, -9, "#E9A868", clair, roux, "#8E4A34"))
            with decoupe(corps):
                remplir(
                    trace(
                        (-15.4, -22.4),
                        (-12, -18.4, -11, -13.6, -6.4, -12.4),
                        (0, -11.4, 5.4, -11.4, 9.4, -13.0),
                        (12.6, -14.4, 13, -8, 13, -7),
                        (-15, -7),
                    ),
                    creme,
                )
                trait(
                    trace((-6.8, -20.1), (0, -19.0, 8, -20.0), ferme=False), noir, 0.55
                )
                halo(-1, -8.4, 9, 1.7, "#B98E72", 150)
                halo(-2, -18.6, 9, 2.4, "#FFE2B0", 130)
                courbe(6.0, -18.6, 4.6, -15, 6.4, -12.2, rgba("#6E3A2C", 120), 0.4)
                pelage(
                    [(-7, -18), (0, -17), (8, -17.4)],
                    2.2,
                    0.7,
                    1,
                    0.3,
                    ("#F2BE82", "#B9683E"),
                    0.07,
                    5,
                    230,
                )
                pelage(
                    [(-13, -23), (-10, -18)],
                    1.6,
                    0.7,
                    0.3,
                    1,
                    ("#F2BE82", "#B9683E"),
                    0.07,
                    6,
                    90,
                )
            crin = trace(
                (-13.6, -27.4),
                (-12.4, -28.6),
                (-10.6, -26.6),
                (-8.4, -23.2),
                (-6.4, -20.2),
                (-7.8, -20.4),
                (-9.6, -22.8, -11.4, -25.4, -13.6, -27.4),
            )
            remplir(crin, noir)
            for s, c in ((0.9, "#7A4230"), (0, clair)):  # oreilles
                remplir(
                    trace(
                        (-13.0 + s, -27.0),
                        (-14.0 + s, -30.4, -12.4 + s, -32.0),
                        (-11.2 + s, -30.4, -11.4 + s, -28, -11.8 + s, -26.8),
                    ),
                    c,
                )
            remplir(
                trace(
                    (-12.7, -27.6),
                    (-13.2, -30, -12.4, -31.2),
                    (-11.8, -29.8, -12.0, -28, -12.1, -27.4),
                ),
                "#4A2A2A",
            )
            tete = trace(
                (-12.4, -27.6),
                (-14.4, -28.4, -16, -27.4, -17.2, -25.4),
                (-18.8, -23, -20.4, -20.6, -20.8, -19.4),
                (-21.2, -17.8, -20, -17.0, -18.6, -17.2),
                (-16.8, -17.6, -15, -19.2, -13.4, -20.6),
                (-11.6, -22.2, -10.8, -25.4, -12.4, -27.6),
            )
            remplir(tete, degrade(-18, -26, -12, -20, "#E9A868", clair, roux))
            with decoupe(tete):
                remplir(
                    trace(
                        (-21.4, -21.6),
                        (-18.6, -20.4, -16.8, -17),
                        (-17, -15),
                        (-22, -15),
                    ),
                    creme,
                )
                halo(-20.4, -18.2, 1.8, 1.4, "#8E7A78", 160)
            ovale(-15.9, -24.6, 0.56, 0.5, "#14101A")
            ovale(-16.1, -24.8, 0.16, 0.16, "#FFFFFF")
            courbe(-16.7, -25.1, -15.8, -25.7, -15.0, -24.9, noir, 0.2)
            ovale(-20.2, -19.0, 0.3, 0.24, noir)
            courbe(-20.6, -17.8, -19.6, -18.0, -18.6, -18.4, "#6E4A44", 0.16)
            trait(
                trace((-14.6, -28.0), (-16.6, -26.8, -18.6, -23.4), ferme=False),
                "#FFE9C0",
                0.26,
            )

    def premier_plan():
        alea = random.Random(62)
        for x, y, rx, ry in (
            (3, 99, 6, 3.6),
            (12, 101, 5, 2.6),
            (96, 99.6, 7, 3.4),
            (84, 101.6, 5, 2.4),
            (61, 100.6, 3.6, 2.2),
        ):
            rocher(x, y, rx, ry, "#F7D9B0", "#A9807A", "#4E3E54", alea)
        for x, y in (
            (18, 97),
            (8, 93),
            (70, 99),
            (90, 95),
            (99, 92),
            (55, 99),
        ):  # coussins d'edelweiss et de potentilles
            for _ in range(9):
                a, d = alea.uniform(0, 6.3), alea.random() * 2.4
                c = alea.choice(("#FFFFFF", "#FFD23E", "#F2A0C4"))
                corolle(
                    x + d * math.cos(a),
                    y + d * 0.5 * math.sin(a),
                    0.62,
                    5,
                    alea.uniform(0, 72),
                    c,
                    "#F2B93E",
                    0.5,
                )

    # 1.8 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        montagnes()
        volee(((44, 32, 0.6), (48, 30.4, 0.75), (52.4, 32.6, 0.55)), "#33416E")
        vallee()
        chorten(9.4, 63, 0.92)
        muret_mani()
        prieres(9.4, 41.4, -3, 50, 2.6, 0.8, 1)
        prieres(9.4, 41.4, 42, 35, 7, 0.85, 3)
        campement()
        grue(17, 92, 1.0, -1)
        kiang(74, 94, 1.3)
        premier_plan()
        assombrir_bords("#141A3E", 95)
    finally:
        painter.restore()
