################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.159 – Népal                                                              #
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


def draw_nepal_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    Les yeux du Bouddha veillent sur la vallée de Katmandou depuis le grand
    stupa de Bodnath, d'où partent les drapeaux de prière. Derrière lui se
    dressent l'Ama Dablam et l'Everest au soleil levant ; un lophophore,
    oiseau national, se pose parmi les rhododendrons, fleur nationale.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (90.0, 14.0)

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

    def oeil(x, y, r, iris, cerne="#14101A"):
        ovale(x, y, r * 1.25, r * 1.2, cerne)
        ovale(x, y, r, r, iris)
        ovale(x, y, r * 0.55, r * 0.58, "#0B0810")
        ovale(x - r * 0.35, y - r * 0.38, r * 0.27, r * 0.27, "#FFFFFF")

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

    def assombrir_bords(couleur, alpha, x=52, y=46):
        bords = QRadialGradient(QPointF(x, y), 78)
        bords.setColorAt(0.6, rgba(couleur, 0))
        bords.setColorAt(1.0, rgba(couleur, alpha))
        painter.fillRect(QRectF(0, 0, 100, 100), QBrush(bords))

    # 1.2 -- Ciel et Himalaya --------------------------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 70),
            degrade(0, 0, 0, 62, "#123C86", "#2E74BE", "#7DB6E0", "#F6D3B8", "#FFC49A"),
        )
        halo(*SOLEIL, 62, 46, "#FFF2DC", 235)
        halo(*SOLEIL, 20, 20, "#FFF9E0", 255)
        rayons(*SOLEIL, 22, 110, "#FFFFFF", 24)
        ovale(*SOLEIL, 3.4, 3.4, "#FFFFF6")
        alea = random.Random(3)
        for x, y, l, h in ((33, 23, 9, 3.4), (62, 21, 8, 2.8), (7, 34, 8, 3.2)):
            nuage(x, y, l, h, "#FFFFFF", "#FFE2C6", "#A9B8DC", alea, 24)

    def himalaya():
        alea = random.Random(88)
        montagne(
            [
                (-4, 40),
                (4, 33),
                (11, 36.5),
                (20, 28),
                (27, 32),
                (37, 21.5),
                (43, 25),
                (49, 22.6),
                (58, 31),
                (66, 27),
                (75, 33),
                (86, 25),
                (94, 31),
                (104, 27),
            ],
            60,
            "#B9C9E4",
            "#7F97C6",
            alea,
            ("#FFF4E6", "#A9BEE4"),
            60,
        )
        halo(44, 23, 16, 4, "#FFFFFF", 90)
        brume(36, 20, "#FFD9BC", 150)
        # Ama Dablam, reconnaissable à ses deux épaules
        montagne(
            [
                (44, 60),
                (52, 47),
                (56, 48),
                (65.4, 31),
                (69, 31.8),
                (77.4, 18.6),
                (86, 32),
                (89.4, 30.4),
                (97, 44),
                (101, 42),
                (110, 56),
            ],
            74,
            "#B79CA0",
            "#565C92",
            alea,
            ("#FFF9EC", "#93ACDC"),
            47,
            1.25,
        )
        montagne(
            [
                (-6, 48),
                (3, 43.6),
                (9, 47),
                (17, 40),
                (25, 49),
                (33, 46.4),
                (44, 58),
                (52, 64),
            ],
            74,
            "#A4A0BE",
            "#5C689C",
            alea,
            ("#FFF4E4", "#A4B8E2"),
            47.6,
            1.1,
        )
        brume(46, 20, "#F9CFC0", 170)
        # Contreforts boisés et terrasses de la vallée
        for y, c1, c2, g in (
            (60, "#6D95A2", "#8FB49E", 1),
            (64, "#46808A", "#6FA07C", 2),
        ):
            a = random.Random(g)
            crete = lisser(
                [
                    (-3, y + a.uniform(-3, 2)),
                    *((8 + i * 12, y + a.uniform(-3.4, 2.4)) for i in range(8)),
                    (103, y - 2),
                ],
                8,
            )
            remplir(
                trace(*crete, (103, 84), (-3, 84)), degrade(0, y - 4, 0, y + 14, c1, c2)
            )
            for _ in range(nombre(260)):
                x, d = a.uniform(-2, 102), a.random()
                k = min(len(crete) - 1, int((x + 3) / 106 * len(crete)))
                ovale(
                    x,
                    crete[k][1] + 0.4 + d * 10,
                    0.55,
                    0.42,
                    rgba(a.choice(("#2F6A6C", "#8FC08A", "#D9DE9A")), 120),
                )

    # 1.3 -- Vallée de Katmandou -----------------------------------------------

    def vallee():
        alea = random.Random(27)
        remplir(rect(-1, 72, 102, 30), degrade(0, 72, 0, 100, "#5C8E62", "#2F5E4E"))
        for y in (67.5, 70, 73, 76.5):  # maisons de brique et temples à toits étagés
            e = 0.5 + (y - 67) * 0.07
            x = -2.0
            while x < 102:
                l, h = (
                    alea.uniform(2.2, 3.8) * e * 1.5,
                    alea.uniform(2.6, 4.6) * e * 1.4,
                )
                mur = alea.choice(
                    ("#C9694A", "#E08A5E", "#F2D3A6", "#D9A27C", "#B5523E", "#F4E7CE")
                )
                painter.fillRect(
                    QRectF(x, y - h, l, h + 3),
                    degrade(x, 0, x + l, 0, mix(mur, "#4A2A48", 0.4), mur),
                )
                painter.fillRect(
                    QRectF(x - 0.15, y - h - 0.35 * e, l + 0.3, 0.5 * e),
                    QColor("#8E3A34" if alea.random() < 0.6 else "#F7E4C2"),
                )
                if detail:
                    for i in range(int(l / (0.95 * e))):
                        for j in range(int(h / (1.5 * e))):
                            painter.fillRect(
                                QRectF(
                                    x + (0.35 + i * 0.95) * e,
                                    y - h + (0.7 + j * 1.5) * e,
                                    0.42 * e,
                                    0.75 * e,
                                ),
                                QColor("#3E2838" if alea.random() < 0.7 else "#FFD98A"),
                            )
                x += l + alea.uniform(0, 0.3)
        for x, y, e, n in ((13, 76, 1.25, 5), (92, 72, 0.8, 3)):
            pagode(x, y, e, n)

    def pagode(x, y, e, n):
        """Temple néwar : toits de tuiles superposés, étais sculptés, pinacle doré."""
        with repere(x, y, e):
            for k in range(3):
                painter.fillRect(
                    QRectF(-4.6 + k * 0.6, -0.8 - k * 0.8, 9.2 - k * 1.2, 0.9),
                    degrade(-4, 0, 4, 0, "#8E4A3E", "#D9835A"),
                )
            bas = -2.4
            for i in range(n):
                w = 3.0 * (1 - i * 0.72 / n)
                h = 1.9 - 0.12 * i
                remplir(
                    rect(-w * 0.72, bas - h, w * 1.44, h),
                    degrade(-w, 0, w, 0, "#5E2A2C", "#A84A36"),
                )
                for s in (-0.42, 0, 0.42):
                    painter.fillRect(
                        QRectF(w * s - 0.16, bas - h * 0.62, 0.34, h * 0.6),
                        QColor("#FFD27A"),
                    )
                toit = trace(
                    (-w * 1.75, bas - h + 0.5),
                    (-w * 0.6, bas - h - 0.2, -w * 0.5, bas - h - 1.35),
                    (w * 0.5, bas - h - 1.35),
                    (w * 0.6, bas - h - 0.2, w * 1.75, bas - h + 0.5),
                )
                remplir(
                    toit,
                    degrade(-w * 1.5, 0, w * 1.5, 0, "#6E2E34", "#B9523A", "#F09A5A"),
                )
                ligne(-w * 1.75, bas - h + 0.5, w * 1.75, bas - h + 0.5, "#F7C36A", 0.2)
                bas -= h + 1.1
            remplir(
                trace(
                    (-0.5, bas),
                    (0.5, bas),
                    (0.3, bas - 1.2),
                    (0, bas - 2.6),
                    (-0.3, bas - 1.2),
                ),
                "#FFD35A",
            )

    # 1.4 -- Stupa de Bodnath --------------------------------------------------

    def stupa(x, y, e):
        or1, or2, or3 = "#FFE79A", "#F2B23C", "#A8661E"
        with repere(x, y, e):
            halo(0, 1, 34, 4, "#1E3A40", 170)
            # Terrasses en croix
            for k in range(3):
                l, h, b = 30 - k * 3.9, 3.0, -k * 3.0
                remplir(
                    rect(-l, b - h, 2 * l, h),
                    degrade(-l, 0, l, 0, "#A7B3D0", "#EFF0F2", "#FFFFFF"),
                )
                for s in (-1, 1):  # redents de la croix
                    x0 = -l if s < 0 else l - 5.4
                    remplir(
                        rect(x0, b - h, 5.4, h),
                        degrade(
                            x0,
                            0,
                            x0 + 5.4,
                            0,
                            "#8E9CC2" if s < 0 else "#E4E2E2",
                            "#C6CDDF" if s < 0 else "#FFF7E6",
                        ),
                    )
                ligne(-l, b - h, l, b - h, "#FFFDF2", 0.5)
                ligne(-l, b - h + 0.75, l, b - h + 0.75, "#F0A54A", 0.26)
                if detail:
                    for i in range(int(2 * l / 1.7)):  # niches à moulins à prières
                        xn = -l + 0.9 + i * 1.7
                        remplir(
                            trace(
                                (xn - 0.36, b - 0.3),
                                (xn - 0.36, b - 1.4),
                                (xn, b - 1.95, xn + 0.36, b - 1.4),
                                (xn + 0.36, b - 0.3),
                            ),
                            "#7A4A5C" if i % 2 else "#D98C3C",
                        )
            remplir(
                trace((-3.6, 0), (-2.2, -9), (2.2, -9), (3.6, 0)),
                degrade(0, -9, 0, 0, "#F6EEDC", "#BFC4D6"),
            )  # escalier
            for i in range(12):
                ligne(
                    -2.3 - i * 0.11,
                    -8.4 + i * 0.72,
                    2.3 + i * 0.11,
                    -8.4 + i * 0.72,
                    "#8E9ABA",
                    0.14,
                )
            remplir(
                trace((-1.7, 0), (-1.7, -3), (0, -4.6, 1.7, -3), (1.7, 0)), "#5E2A34"
            )
            remplir(
                trace((-1.05, 0), (-1.05, -2.6), (0, -3.8, 1.05, -2.6), (1.05, 0)),
                "#FFC96A",
            )
            # Dôme chaulé, coulures de safran en pétales
            dome = trace(
                (-17, -9),
                (-17.6, -19, -9.6, -25.4, 0, -25.4),
                (9.6, -25.4, 17.6, -19, 17, -9),
            )
            remplir(
                dome, radial(7, -20, 30, "#FFFFFF", "#FBF3E6", "#CBD2E6", "#8E9CC6")
            )
            with decoupe(dome):
                for i in range(-4, 5):
                    cx = 17.4 * math.sin(i * 0.345)
                    w = 3.1 * math.cos(i * 0.33)
                    trait(
                        trace(
                            (cx - w, -9),
                            (
                                cx - w * 1.05,
                                -15.4,
                                cx * 0.86 - w * 0.3,
                                -18.4,
                                cx * 0.8,
                                -19.2,
                            ),
                            (
                                cx * 0.86 + w * 0.3,
                                -18.4,
                                cx + w * 1.05,
                                -15.4,
                                cx + w,
                                -9,
                            ),
                            ferme=False,
                        ),
                        rgba("#EFA03A", 190),
                        0.8,
                    )
                    trait(
                        trace(
                            (cx - w * 0.6, -9),
                            (cx - w * 0.6, -13.4, cx * 0.9, -16.4),
                            (cx + w * 0.6, -13.4, cx + w * 0.6, -9),
                            ferme=False,
                        ),
                        rgba("#F7C877", 150),
                        0.4,
                    )
                halo(-13, -12, 9, 13, "#6E7FB4", 120)
            remplir(
                rect(-17.6, -10.2, 35.2, 1.5),
                degrade(-17, 0, 17, 0, "#B9682C", "#F2B23C", "#FFE08A"),
            )
            # Harmika : les yeux du Bouddha
            remplir(
                rect(-6.3, -27.2, 12.6, 2.2), degrade(-6, 0, 6, 0, "#C6CDE0", "#FFFFFF")
            )
            remplir(
                rect(-5.2, -34.4, 10.4, 7.4), degrade(-5, 0, 5, 0, "#C07A26", or2, or1)
            )
            trait(rect(-5.2, -34.4, 10.4, 7.4), or3, 0.24)
            for s in (-1, 1):
                courbe(s * 0.6, -32.5, s * 2.5, -34.1, s * 4.6, -32.4, "#23305E", 0.5)
                blanc = trace(
                    (s * 0.7, -30.7),
                    (s * 1.8, -32.2, s * 3.6, -32.2, s * 4.6, -30.9),
                    (s * 3.2, -30.0, s * 1.8, -30.0, s * 0.7, -30.7),
                )
                remplir(blanc, "#FFFFFF")
                with decoupe(blanc):
                    ovale(s * 2.6, -31.1, 0.86, 0.92, "#2C62B8")
                    ovale(s * 2.6, -31.1, 0.45, 0.5, "#10142C")
                trait(
                    trace(
                        (s * 0.7, -30.7),
                        (s * 1.8, -32.3, s * 3.6, -32.3, s * 4.7, -30.9),
                        ferme=False,
                    ),
                    "#1A1A34",
                    0.42,
                )
                trait(
                    trace(
                        (s * 0.7, -30.7),
                        (s * 1.8, -29.9, s * 3.2, -29.9, s * 4.7, -30.9),
                        ferme=False,
                    ),
                    "#C23A34",
                    0.2,
                )
            trait(
                trace(
                    (0.2, -30.6),
                    (-0.9, -29.8, 0.9, -29.4, 0.1, -28.7),
                    (-0.8, -28.1, -0.5, -27.7, 0.5, -27.9),
                    ferme=False,
                ),
                "#23305E",
                0.34,
            )
            ovale(0, -32.4, 0.42, 0.42, "#D43A3A")
            # Volants, treize degrés de l'éveil, parasol et pinacle
            remplir(
                trace((-6.0, -34.4), (6.0, -34.4), (5.4, -36.0), (-5.4, -36.0)),
                degrade(-6, 0, 6, 0, "#8E2F4A", "#D9486A", "#FF8A7A"),
            )
            for i in range(15):
                ligne(
                    -5.6 + i * 0.8,
                    -34.5,
                    -5.2 + i * 0.75,
                    -35.9,
                    rgba("#FFE08A", 170),
                    0.16,
                )
            for i in range(13):
                w = 4.9 - i * 0.29
                remplir(
                    rect(-w, -37.1 - i * 0.98, 2 * w, 1.0),
                    degrade(-w, 0, w, 0, or3, or2, or1),
                )
                ligne(
                    -w,
                    -36.1 - i * 0.98,
                    w,
                    -36.1 - i * 0.98,
                    rgba("#7A3E14", 200),
                    0.17,
                )
            remplir(
                trace((-2.5, -49.0), (2.5, -49.0), (1.7, -50.6), (-1.7, -50.6)),
                degrade(-2, 0, 2, 0, or3, or2, "#FFF6C8"),
            )
            for i in range(9):
                ligne(-2.4 + i * 0.6, -49.0, -2.4 + i * 0.6, -48.2, "#FFF0B4", 0.2)
            remplir(
                trace(
                    (-0.95, -50.6),
                    (-1.3, -52.6, -0.4, -53.4, 0, -55.6),
                    (0.4, -53.4, 1.3, -52.6, 0.95, -50.6),
                ),
                degrade(-1, 0, 1, 0, or3, or1),
            )
            halo(0, -53, 4, 4, "#FFF3B4", 150)

    def prieres(x1, y1, x2, y2, creux, e, graine):
        """Guirlande de drapeaux de prière : bleu, blanc, rouge, vert, jaune."""
        corde = trace(
            (x1, y1), ((x1 + x2) / 2, (y1 + y2) / 2 + creux, x2, y2), ferme=False
        )
        trait(corde, "#6E5A5C", 0.13)
        n = int(corde.length() / (1.35 * e))
        alea = random.Random(graine)
        for i in range(1, n):
            k = 0.7 + 0.5 * i / n
            p, q = corde.pointAtPercent((i - 0.42) / n), corde.pointAtPercent(
                (i + 0.42) / n
            )
            d = alea.uniform(-0.5, 0.7) * e
            h = 1.75 * e * k
            c = ("#2F6FC4", "#FFFDF4", "#DE3A40", "#2F9A5A", "#FFD23E")[i % 5]
            tissu = trace(
                (p.x(), p.y()),
                (q.x(), q.y()),
                (q.x() + d * 0.7, q.y() + h * 0.5, q.x() + d, q.y() + h),
                ((p.x() + q.x()) / 2 + d, p.y() + h * 1.25, p.x() + d, p.y() + h),
                (p.x() + d * 0.3, p.y() + h * 0.5, p.x(), p.y()),
            )
            remplir(tissu, c)
            if detail:
                remplir(
                    tissu,
                    degrade(
                        p.x(), 0, q.x(), 0, rgba("#10204A", 70), rgba("#FFFFFF", 50)
                    ),
                )
                for j in (0.35, 0.55, 0.75):
                    ligne(
                        p.x() + d * j + 0.18,
                        p.y() + h * j,
                        q.x() + d * j - 0.18,
                        q.y() + h * j,
                        rgba("#26304E", 110),
                        0.07,
                    )

    # 1.5 -- Rhododendrons -----------------------------------------------------

    def rhododendron(x, y, r, alea):
        """Bouquet terminal : feuilles coriaces en collerette, clochettes froissées."""
        for i in range(9):
            a = i * 40 + alea.uniform(-9, 9)
            plume(
                x,
                y,
                a,
                r * 1.95,
                r * 0.36,
                alea.choice(("#1F5A44", "#2F7650", "#174838")),
                "#A9CB82",
            )
        ovale(x, y, r * 0.95, r * 0.86, "#8E1436")
        places = (
            [(0, 0)]
            + [
                (0.58 * math.cos(k * 1.257 + 0.3), 0.52 * math.sin(k * 1.257 + 0.3))
                for k in range(5)
            ]
            + [
                (0.98 * math.cos(k * 0.898), 0.84 * math.sin(k * 0.898))
                for k in range(7)
            ]
        )
        for dx, dy in reversed(places):
            cx, cy = x + dx * r, y + dy * r
            ux, uy = vers_soleil(cx, cy)
            jour = dx * ux + dy * uy
            c = mix("#C4143E", "#FF8A98", 0.45 + 0.6 * jour + alea.uniform(-0.12, 0.12))
            corolle(
                cx,
                cy,
                r * 0.58,
                5,
                alea.uniform(0, 72),
                c,
                mix(c, "#6E0E2E", 0.8),
                0.52,
                0,
                0.92,
            )
            if detail:
                for k in range(6):
                    a = math.radians(k * 60 + 20)
                    ligne(
                        cx,
                        cy,
                        cx + r * 0.24 * math.cos(a),
                        cy + r * 0.24 * math.sin(a),
                        "#FFD3CE",
                        0.07,
                    )
                    ovale(
                        cx + r * 0.25 * math.cos(a),
                        cy + r * 0.25 * math.sin(a),
                        0.1,
                        0.1,
                        "#FFF1B0",
                    )

    def buisson():
        alea = random.Random(61)
        for x, y, r in (
            (2, 88, 7),
            (11, 93, 7),
            (22, 97, 7),
            (34, 100, 6),
            (60, 101, 5),
            (72, 98, 7),
            (84, 98, 8),
            (96, 93, 9),
        ):
            feuillu(x, y, r * 1.2, r, "#103A36", "#1F5C48", "#6E9E58", alea, 1.1)
        for pts, larg in (
            ([(-2, 97), (8, 92), (18, 90.4), (27, 92)], (0.9, 0.7, 0.3)),
            (
                [(103, 96.6), (88, 94), (74, 91.4), (57, 91.8), (47, 95.4)],
                (1.9, 1.7, 1.3, 0.8, 0.3),
            ),
        ):
            branche(pts, larg, "#3A2430", "#7A5046", "#D99A72")
        for x, y, r in (
            (3, 82, 3.4),
            (10.6, 87.6, 3.9),
            (20, 91.6, 3.7),
            (4, 94.6, 4.4),
            (29.6, 95.6, 3.6),
            (14, 98.6, 4.0),
            (47.6, 97, 3.4),
            (92.6, 86, 3.2),
            (98, 91.4, 3.8),
            (88.4, 97.4, 4.2),
            (60, 98.4, 3.7),
        ):
            rhododendron(x, y, r, alea)

    # 1.6 -- Lophophore, l'oiseau aux neuf couleurs ----------------------------

    def lophophore(x, y, e):
        with repere(x, y, e):
            # Queue rousse
            for i, a in enumerate((58, 51, 44, 37)):
                plume(
                    7.2,
                    -5.6,
                    a,
                    12.5 - i * 0.5,
                    1.55,
                    ("#B4501E", "#D9702A", "#F0913A", "#FFB65C")[i],
                    "#8A3A18",
                )
            for s in (0, 1.9):  # pattes
                trait(
                    trace(
                        (1.0 + s, -2.4), (0.9 + s, -0.6), (0.2 + s, 0.1), ferme=False
                    ),
                    "#8E8A6A",
                    0.5,
                )
                for a in (-1.0, -0.1, 0.9):
                    ligne(0.2 + s, 0.1, 0.2 + s + a, 0.75, "#8E8A6A", 0.36)
            corps = trace(
                (-5.0, -16.6),
                (-6.0, -14, -6.6, -10.6, -5.0, -7.0),
                (-3.4, -3.2, 0.4, -1.6, 3.8, -2.4),
                (7.0, -3.2, 9.6, -5.0, 10.2, -7.0),
                (7.4, -11.0, 3.0, -14.4, -0.6, -18.0),
            )
            remplir(corps, degrade(-6, 0, 8, 0, "#0E1C36", "#1C2F58", "#2A3F78"))
            with decoupe(corps):
                plumes(
                    [(-5.6, -15), (-6, -10), (-3.6, -4)],
                    [(-1.4, -14), (-0.6, -9), (3, -4)],
                    4,
                    11,
                    62,
                    2.0,
                    0.62,
                    ("#14284E", "#1E5A6E", "#2FA08A"),
                )
            # Croupion blanc, dos et ailes irisés
            remplir(
                trace(
                    (3.0, -11.6),
                    (6.8, -10.4, 9.6, -7.8, 10.4, -6.4),
                    (8, -5.6, 5, -7, 3.0, -11.6),
                ),
                "#FFF6E6",
            )
            aile = trace(
                (-1.6, -17.0),
                (2.6, -16.0, 7.6, -11.4, 9.8, -6.2),
                (6.4, -3.6, 1.6, -4.6, -1.4, -8.0),
                (-3.4, -10.6, -3.4, -14.4, -1.6, -17.0),
            )
            remplir(
                aile,
                degrade(-3, -16, 8, -4, "#2F7AC4", "#3A46C0", "#5A2EA0", "#2A1C66"),
            )
            with decoupe(aile):
                plumes(
                    [(-1.6, -16.6), (3.4, -14.2), (7.6, -9.6)],
                    [(-2.6, -8.6), (2, -5), (8.4, -4.4)],
                    6,
                    9,
                    lambda s, t: 40 + 26 * s,
                    3.0,
                    0.92,
                    ("#3FC2C8", "#4A34B4", "#8FA8FF"),
                    rgba("#0E1440", 120),
                )
            trait(
                trace((-1.6, -17.0), (2.6, -16.0, 7.6, -11.4, 9.8, -6.2), ferme=False),
                rgba("#CFF6FF", 200),
                0.24,
            )
            # Cou : vert, cuivre, or
            cou = trace(
                (-7.4, -22.2),
                (-6.4, -19.4, -6.2, -17.4, -6.0, -15.0),
                (-3.4, -13.6, -0.8, -14.8, 0.6, -17.6),
                (-1.6, -19.4, -3.0, -21.4, -3.6, -23.6),
            )
            remplir(
                cou,
                degrade(
                    -6,
                    -23,
                    -2,
                    -14.4,
                    "#1C8A6A",
                    "#C9402C",
                    "#F28A2E",
                    "#F7D24A",
                    "#2FA08A",
                ),
            )
            with decoupe(cou):
                plumes(
                    [(-7.0, -22), (-3.6, -23)],
                    [(-6.0, -15), (0.4, -16.6)],
                    7,
                    6,
                    72,
                    1.5,
                    0.52,
                    ("#D9502E", "#FFD04A", "#FFF0A0"),
                )
            # Tête, bec et aigrette
            tete = trace(
                (-8.6, -24.0),
                (-8.6, -26.6, -5.4, -27.0, -3.8, -25.4),
                (-2.6, -23.8, -3.2, -21.8, -4.6, -21.2),
                (-6.8, -20.8, -8.4, -22.0, -8.6, -24.0),
            )
            remplir(tete, radial(-5, -25, 4.4, "#5FE0A0", "#1F9A6E", "#0E4A48"))
            remplir(
                trace(
                    (-8.4, -24.6),
                    (-10.4, -24.4, -11.4, -23.0, -11.2, -21.8),
                    (-10.0, -22.4, -9.0, -22.6, -8.2, -22.6),
                ),
                degrade(-11, -24, -8, -22, "#2A2630", "#8E8478"),
            )
            remplir(
                trace(
                    (-7.6, -24.6),
                    (-6.6, -25.4, -5.0, -25.0, -4.6, -23.8),
                    (-5.4, -22.8, -7.0, -23.0, -7.6, -24.6),
                ),
                "#3F9CE0",
            )
            oeil(-6.2, -24.1, 0.52, "#5A3418")
            for i, (dx, dy) in enumerate(
                ((-3.0, -4.6), (-1.6, -5.4), (-0.2, -5.6), (1.2, -5.2), (2.4, -4.4))
            ):
                xb, yb = -5.6 + dx * 0.9, -26.4 + dy
                courbe(
                    -5.4,
                    -26.4,
                    -5.6 + dx * 0.3,
                    -26.4 + dy * 0.7,
                    xb,
                    yb,
                    "#1F8A6A",
                    0.17,
                )
                plume(
                    xb - 0.35,
                    yb + 0.75,
                    -72 + i * 16,
                    1.7,
                    0.46,
                    ("#1F9A6E", "#5FE0A0")[i % 2],
                )

    # 1.7 -- Drapeau -----------------------------------------------------------

    def drapeau():
        """Seul drapeau national non rectangulaire : deux fanions superposés."""
        contour = trace(
            (-15, -4.664 + 4.664),
            (45, 37.573593),
            (-15 + 24.853, 37.573593),
            (45, 80),
            (-15, 80),
        )
        with repere(6.6, 4.8, 0.268, 0):
            painter.translate(15, 0)
            trait(contour, "#FFF1D6", 13.5)
            trait(contour, "#003893", 5.165)
            remplir(contour, "#DC143C")
            # Lune : un croissant et un disque rayonnant ; soleil à douze rayons
            croissant, creux = QPainterPath(), QPainterPath()
            croissant.addEllipse(QPointF(0, 23.483), 11.95, 11.95)
            creux.addEllipse(QPointF(0, 18.787), 12.84, 12.84)
            remplir(croissant.subtracted(creux), "#FFFFFF")
            remplir(etoile(0, 29.045, 1.3888 * 5.561, 0.72, 16, 11.25), "#FFFFFF")
            remplir(etoile(0, 58.787, 1.5767 * 8.1434, 0.6342, 12), "#FFFFFF")

    # 1.8 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        himalaya()
        volee(
            (
                (24, 30, 0.8),
                (28, 32.6, 0.6),
                (20.6, 33.4, 0.55),
                (60, 12, 0.7),
                (64, 14, 0.55),
            ),
            "#3A4A78",
        )
        vallee()
        stupa(43, 86, 1.18)
        for x2, y2, c, e, g in (
            (-3, 50, 7, 1.0, 1),
            (-3, 70, 6, 1.1, 2),
            (8, 88, 3, 1.15, 3),
            (103, 33, 9, 1.0, 4),
            (103, 56, 8, 1.1, 5),
            (84, 86, 4, 1.15, 6),
        ):
            prieres(43 + (1.6 if x2 > 43 else -1.6), 27, x2, y2, c, e, g)
        for x, y, e, h, b in (
            (21, 88.6, 0.9, "#D9486A", "#8E2F4A"),
            (24, 89, 0.95, "#F2B23C", "#7A2A3A"),
            (29, 88.4, 0.85, "#8E2430", "#8E2430"),
            (33, 89.4, 1.0, "#8E2430", "#A8323A"),
            (50.4, 88.6, 0.9, "#3F8FD0", "#2A3A5E"),
            (54, 89.4, 1.0, "#FFF3DC", "#4A5A8E"),
            (57, 88.6, 0.85, "#E8743A", "#5A2A4A"),
            (64, 88.8, 0.9, "#3A9A7A", "#22404A"),
        ):
            passant(x, y, e, h, b, "#A8704A", None, h == b)
        buisson()
        lophophore(74, 90.8, 1.12)
        assombrir_bords("#0E1440", 100)
        drapeau()
    finally:
        painter.restore()
