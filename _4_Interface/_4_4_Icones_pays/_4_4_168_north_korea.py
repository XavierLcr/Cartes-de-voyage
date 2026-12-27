################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.168 – Corée du Nord                                                      #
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


def draw_north_korea_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    Au petit matin, le fleuve Taedong reflète la pyramide de l'hôtel Ryugyong
    et la tour du Juche ; à gauche veille Taedongmun, l'ancienne porte de la
    ville, sous un saule. Au loin, le mont Paektu et ses neiges. Un chien
    pungsan, race nationale, est assis sous un magnolia de Siebold, la fleur
    nationale.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (69.0, 40.0)
    HORIZON = 57.0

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

    def moellons(contour, zone, l, h, tons, joint, graine, alpha=255):
        """Appareil de pierres irrégulier, limité à un contour."""
        x1, y1, x2, y2 = zone
        alea = random.Random(graine)
        with decoupe(contour):
            remplir(contour, joint)
            y = y1
            while y < y2:
                ht = h * alea.uniform(0.85, 1.15)
                x = x1 - alea.random() * l
                while x < x2:
                    lg = l * alea.uniform(0.6, 1.35)
                    painter.fillRect(
                        QRectF(x + 0.05, y + 0.05, lg - 0.1, ht - 0.1),
                        rgba(alea.choice(tons), alpha),
                    )
                    x += lg
                y += ht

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

    # 1.2 -- Ciel et mont Paektu -----------------------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, HORIZON + 1),
            degrade(
                0,
                0,
                0,
                HORIZON,
                "#3E6FA8",
                "#7FA9CC",
                "#C9CFD9",
                "#FBD9CE",
                "#FFC4AE",
                "#FFD9A8",
            ),
        )
        halo(*SOLEIL, 50, 34, "#FFF0D8", 235)
        rayons(*SOLEIL, 24, 95, "#FFFFFF", 28)
        alea = random.Random(12)
        for x, y, l, h in ((40, 12, 9, 2.2), (62, 20, 7, 1.7)):
            nuage(x, y, l, h, "#FFFFFF", "#FFE6DA", "#B9BCD6", alea, 24)
        volee(((49, 24, 0.7), (45.6, 26, 0.55), (52.4, 27, 0.5)), "#4A5A86")

    def paektu():
        alea = random.Random(27)
        montagne(
            [
                (-6, 46),
                (4, 36),
                (9, 38.4),
                (18, 31),
                (24, 33.6),
                (30, 32),
                (37, 35.4),
                (44, 33),
                (54, 44),
                (62, 50),
            ],
            HORIZON,
            "#B9B4CE",
            "#8088B4",
            alea,
            ("#FFFDF8", "#B4BEE0"),
            41,
            1.0,
        )
        montagne(
            [(52, 52), (62, 45), (68, 47), (78, 40), (84, 43), (94, 37), (106, 44)],
            HORIZON,
            "#C9B4C6",
            "#9490B8",
            alea,
            ("#FFFAF4", "#C4C8E4"),
            42.6,
            0.8,
        )
        brume(40, 18, "#FFE0CE", 190)
        for y, c, g in ((51.4, "#8FA9B4", 1), (54, "#6E949A", 2)):
            a = random.Random(g)
            crete = lisser(
                [(-3 + i * 9, y + a.uniform(-1.6, 1.4)) for i in range(13)], 7
            )
            remplir(
                trace(*crete, (106, 62), (-3, 62)),
                degrade(0, y - 2, 0, y + 7, c, mix(c, "#FFE0CE", 0.5)),
            )

    # 1.3 -- Pyongyang ---------------------------------------------------------

    def immeuble(x, base, l, h, c, alea):
        painter.fillRect(
            QRectF(x, base - h, l, h),
            degrade(
                x, 0, x + l, 0, mix(c, "#5A6090", 0.42), c, mix(c, "#FFFFFF", 0.25)
            ),
        )
        painter.fillRect(
            QRectF(x - 0.12, base - h, l + 0.24, 0.35), mix(c, "#FFFFFF", 0.6)
        )
        if detail:
            vitres, balcons = QPainterPath(), QPainterPath()
            n = max(1, int(l / 0.9))
            for i in range(n):
                for j in range(int(h / 0.95)):
                    vitres.addRect(
                        QRectF(
                            x + (i + 0.26) * l / n,
                            base - h + 0.7 + j * 0.95,
                            0.44 * l / n,
                            0.46,
                        )
                    )
            for j in range(int(h / 0.95)):
                balcons.addRect(QRectF(x, base - h + 1.2 + j * 0.95, l, 0.1))
            remplir(vitres, rgba("#4A5A86", 190))
            remplir(balcons, rgba("#FFFFFF", 110))

    def ryugyong(x, base):
        """Hôtel Ryugyong : pyramide de verre de 330 mètres, cône annelé."""
        alea = random.Random(5)
        for s in (-1, 1):  # ailes latérales
            aile = trace(
                (x + s * 13.4, base),
                (x + s * 12.6, base - 2.4),
                (x + s * 2.2, base - 33),
                (x, base - 33),
                (x, base),
            )
            c = ("#2E4A78", "#5E86AE") if s < 0 else ("#7FB0CC", "#E9F2EE")
            remplir(aile, degrade(x + s * 13, 0, x, 0, *(c if s < 0 else c[::-1])))
            with decoupe(aile):
                for j in range(34 if detail else 12):
                    y = base - j * (33 / (34 if detail else 12))
                    ligne(
                        x,
                        y,
                        x + s * 13.4,
                        y,
                        rgba("#FFFFFF" if s > 0 else "#9CC4E0", 70),
                        0.1,
                    )
                for i in range(1, 5):
                    ligne(
                        x + s * i * 2.6,
                        base,
                        x + s * (0.5 + i * 0.36),
                        base - 33,
                        rgba("#1E3462", 90),
                        0.12,
                    )
        corps = trace(
            (x - 4.6, base), (x - 1.5, base - 40), (x + 1.5, base - 40), (x + 4.6, base)
        )
        remplir(
            corps,
            degrade(x - 4, 0, x + 4, 0, "#4A78A8", "#A9D4E4", "#FFFFFF", "#8FC0D8"),
        )
        with decoupe(corps):
            for j in range(42 if detail else 14):
                y = base - j * (40 / (42 if detail else 14))
                ligne(x - 5, y, x + 5, y, rgba("#2E5A88", 90), 0.1)
            for i in (-0.5, 0, 0.5):
                ligne(x + i * 6, base, x + i * 2, base - 40, rgba("#2E5A88", 120), 0.12)
        for s in (-1, 1):
            ligne(x + s * 4.6, base, x + s * 1.5, base - 40, rgba("#FFFFFF", 170), 0.16)
        # Cône : quinze anneaux et une flèche
        for i in range(8):
            w = 1.75 - i * 0.17
            remplir(
                rect(x - w, base - 40.8 - i * 0.92, 2 * w, 0.62),
                degrade(x - w, 0, x + w, 0, "#4A6A98", "#FFFFFF", "#8FB4CC"),
            )
            remplir(rect(x - w * 0.8, base - 41.1 - i * 0.92, 1.6 * w, 0.32), "#2E4A78")
        ligne(x, base - 47.8, x, base - 51.4, "#E9EEF4", 0.24)
        halo(x + 2, base - 38, 7, 12, "#FFF6E0", 110)
        remplir(
            rect(x - 14.6, base - 1.4, 29.2, 1.5),
            degrade(x - 14, 0, x + 14, 0, "#8E96B4", "#FFF3E4"),
        )
        for i in range(18):
            remplir(rect(x - 14 + i * 1.6, base - 1.05, 0.9, 0.8), "#4A6A98")

    def tour_du_juche(x, base, h):
        """Obélisque de granit surmonté de sa flamme."""
        remplir(rect(x - 3.4, base - 1.0, 6.8, 1.0), "#D9CFD0")
        remplir(rect(x - 2.4, base - 2.2, 4.8, 1.3), "#EDE4E0")
        n = 14
        for i in range(n):
            y1, y2 = base - 2.2 - h * i / n, base - 2.2 - h * (i + 1) / n
            w1, w2 = 1.25 - 0.55 * i / n, 1.25 - 0.55 * (i + 1) / n
            remplir(
                trace(
                    (x - w1, y1),
                    (x + w1, y1),
                    (x + w2 * 0.97, y2 + 0.1),
                    (x - w2 * 0.97, y2 + 0.1),
                ),
                degrade(x - w1, 0, x + w1, 0, "#A9A6BC", "#F7EFE6", "#FFFFFF"),
            )
        y = base - 2.2 - h
        remplir(
            trace((x - 1.0, y), (x + 1.0, y), (x + 1.3, y - 0.8), (x - 1.3, y - 0.8)),
            "#C9962E",
        )
        halo(x, y - 2.4, 4, 4, "#FF8A5A", 170)
        remplir(
            trace(
                (x - 0.9, y - 0.8),
                (x - 1.6, y - 2.6, x - 0.2, y - 2.8, x + 0.2, y - 4.8),
                (x + 1.7, y - 3.2, x + 1.5, y - 1.6, x + 0.8, y - 0.8),
            ),
            degrade(0, y - 4.8, 0, y - 0.8, "#FF7A4A", "#E2302E", "#A81E2E"),
        )

    def ville():
        alea = random.Random(81)
        tons = (
            "#F2B9A6",
            "#F7D9A0",
            "#B4D9CC",
            "#C9C4E4",
            "#FBEBD4",
            "#F2A9B4",
            "#A9CDE0",
        )
        x = 38.0
        while x < 101:  # tours pastel de l'avenue des Scientifiques
            l = alea.uniform(2.6, 4.4)
            h = alea.uniform(5, 13) * (0.62 if 46 < x < 74 else 1.0)
            immeuble(x, HORIZON + 0.4, l, h, alea.choice(tons), alea)
            x += l + alea.uniform(0, 0.7)
        ryugyong(59.6, HORIZON + 0.6)
        x = 36.0
        while x < 101:
            l, h = alea.uniform(3, 5.6), alea.uniform(2.6, 5.6)
            immeuble(x, HORIZON + 1.2, l, h, alea.choice(tons), alea)
            x += l + alea.uniform(-0.2, 0.8)
        tour_du_juche(86, HORIZON + 1.8, 26)
        for i in range(48 if detail else 24):
            x = 34 + i * (1.45 if detail else 2.9)
            feuillu(
                x, HORIZON + 1.3, 1.1, 0.8, "#4A8078", "#7FAF8A", "#E9E4A0", alea, 0.45
            )
        remplir(
            rect(-1, HORIZON + 1.6, 102, 1.0),
            degrade(0, HORIZON + 1.6, 0, HORIZON + 2.6, "#F7E9DC", "#A9A6BC"),
        )

    def fleuve():
        y0 = HORIZON + 2.5
        remplir(
            rect(-1, y0, 102, 44),
            degrade(
                0, y0, 0, 88, "#FBD9C4", "#C9CBD9", "#7FAEC6", "#4A86AE", "#2F6490"
            ),
        )
        painter.save()  # reflet de la ville
        painter.setClipRect(QRectF(0, y0, 100, 26), Qt.ClipOperation.IntersectClip)
        painter.translate(0, y0 * 1.5 - 1.2)
        painter.scale(1, -0.5)
        painter.setOpacity(0.42)
        ryugyong(59.6, HORIZON + 0.6)
        tour_du_juche(86, HORIZON + 1.8, 26)
        painter.restore()
        alea = random.Random(18)
        vagues(y0 + 0.5, 92, ("#FFFFFF", "#FFE3CE", "#3A6A98", "#D9E9F0"), alea, 560)
        reflets(SOLEIL[0], y0 + 0.3, 84, ("#FFFFFF", "#FFF0D4", "#FFD9B0"), alea, 210)
        # Bateau-restaurant aux avant-toits
        with repere(91, 70, 0.95):
            halo(0, 0.6, 9.5, 1.0, "#1E3A62", 170)
            remplir(
                trace((-8, -2), (8, -2), (9.4, -3.0), (7.4, 0.6), (-7.2, 0.6)),
                degrade(0, -3, 0, 0.6, "#FFFFFF", "#B9BCD6"),
            )
            ligne(-7.8, -0.9, 8.2, -0.9, "#C8322E", 0.4)
            for k, (l, y) in enumerate(((6.2, -2), (4.2, -4.6))):
                remplir(rect(-l, y - 1.8, 2 * l, 1.9), "#F7E9D4")
                for i in range(int(l * 1.5)):
                    remplir(
                        rect(-l + 0.3 + i * 1.3, y - 1.5, 0.8, 1.1),
                        "#C8553A" if i % 2 else "#4A6A98",
                    )
                remplir(
                    trace(
                        (-l - 1.5, y - 1.5),
                        (-l, y - 2.0, -l + 0.8, y - 3.0),
                        (l - 0.8, y - 3.0),
                        (l, y - 2.0, l + 1.5, y - 1.5),
                    ),
                    degrade(0, y - 3, 0, y - 1.5, "#4E9A86", "#23594E"),
                )
                ligne(-l - 1.4, y - 1.55, l + 1.4, y - 1.55, "#FFE3B0", 0.16)

    # 1.4 -- Taedongmun --------------------------------------------------------

    def toit(x, y, l, h, retrait):
        """Toit coréen à pans relevés, faîtière blanche et rangs de tuiles."""
        forme = trace(
            (x - l, y - 1.1),
            (x - l * 0.86, y + 0.4, x - l * 0.5, y + 0.5, x, y + 0.5),
            (x + l * 0.5, y + 0.5, x + l * 0.86, y + 0.4, x + l, y - 1.1),
            (x + l * 0.8, y - 0.9, x + retrait * 1.1, y - h * 0.62, x + retrait, y - h),
            (x - retrait, y - h),
            (x - retrait * 1.1, y - h * 0.62, x - l * 0.8, y - 0.9, x - l, y - 1.1),
        )
        remplir(forme, degrade(x - l, 0, x + l, 0, "#2E4650", "#4E7276", "#8FAFA8"))
        with decoupe(forme):
            tuiles = QPainterPath()
            n = int(l * 1.7) if detail else int(l * 0.8)
            for i in range(-n, n + 1):
                tuiles.moveTo(x + retrait * i / n, y - h)
                tuiles.quadTo(
                    x + (retrait * 1.15) * i / n,
                    y - h * 0.4,
                    x + l * 1.02 * i / n,
                    y + 0.8,
                )
            trait(tuiles, rgba("#1C2E3A", 150), 0.14)
            trait(
                trace(
                    (x - l, y - 0.6),
                    (x - l * 0.6, y + 0.4, x, y + 0.2),
                    (x + l * 0.6, y + 0.4, x + l, y - 0.6),
                    ferme=False,
                ),
                rgba("#D9E9DC", 150),
                0.2,
            )
        trait(
            trace(
                (x - l, y - 1.1),
                (
                    x - l * 0.8,
                    y - 0.9,
                    x - retrait * 1.1,
                    y - h * 0.62,
                    x - retrait,
                    y - h,
                ),
                ferme=False,
            ),
            "#EDE6DC",
            0.36,
        )
        trait(
            trace(
                (x + l, y - 1.1),
                (
                    x + l * 0.8,
                    y - 0.9,
                    x + retrait * 1.1,
                    y - h * 0.62,
                    x + retrait,
                    y - h,
                ),
                ferme=False,
            ),
            "#FFF9EE",
            0.36,
        )
        trait(
            trace(
                (x - retrait - 0.4, y - h - 0.25),
                (x, y - h + 0.35, x + retrait + 0.4, y - h - 0.25),
                ferme=False,
            ),
            "#FFF9EE",
            0.6,
        )
        for s in (-1, 1):
            remplir(
                trace(
                    (x + s * (retrait + 0.1), y - h),
                    (x + s * (retrait + 0.8), y - h - 1.4),
                    (x + s * (retrait - 0.6), y - h - 0.6),
                ),
                "#EDE6DC",
            )

    def consoles(x, y, l):
        """Dancheong : consoles et chevrons peints sous l'avant-toit."""
        remplir(rect(x - l, y, 2 * l, 1.9), "#1F5A54")
        n = int(l * 1.15) if detail else int(l * 0.6)
        for i in range(-n, n + 1):
            cx = x + l * 0.97 * i / n
            remplir(
                trace(
                    (cx - 0.34, y + 0.1),
                    (cx + 0.34, y + 0.1),
                    (cx + 0.2, y + 1.0),
                    (cx - 0.2, y + 1.0),
                ),
                ("#2FA08A", "#D9483A")[i % 2],
            )
            ovale(cx, y + 0.35, 0.17, 0.17, "#FFE9A8")
        remplir(rect(x - l, y + 1.05, 2 * l, 0.36), "#D9483A")
        remplir(rect(x - l, y + 1.45, 2 * l, 0.42), "#2F6AA0")
        for i in range(-n, n + 1, 2):
            remplir(rect(x + l * 0.97 * i / n - 0.4, y + 1.52, 0.8, 0.28), "#FFE9A8")

    def taedongmun(x, base):
        halo(x, base + 0.6, 25, 2.4, "#23405E", 190)
        # Socle de granit à passage voûté
        socle = trace(
            (x - 20.4, base), (x - 19, base - 13), (x + 19, base - 13), (x + 20.4, base)
        )
        moellons(
            socle,
            (x - 21, base - 13, x + 21, base),
            3.0,
            1.62,
            ("#D9C4AE", "#C9B09C", "#EBD9C4", "#B9A298", "#E2CBB0"),
            "#7E6E74",
            41,
        )
        remplir(
            socle,
            degrade(
                x - 20,
                0,
                x + 20,
                0,
                rgba("#3A3E6E", 120),
                rgba("#FFFFFF", 0),
                rgba("#FFE9C4", 110),
            ),
        )
        for s in (0.7, 0):
            remplir(
                trace(
                    (x - 3.6 - s, base),
                    (x - 3.6 - s, base - 5.4),
                    (
                        x - 3.6 - s,
                        base - 9.6 - s,
                        x + 3.6 + s,
                        base - 9.6 - s,
                        x + 3.6 + s,
                        base - 5.4,
                    ),
                    (x + 3.6 + s, base),
                ),
                "#A48E86" if s else degrade(0, base - 9, 0, base, "#2A2A48", "#5E5A74"),
            )
        remplir(
            trace(
                (x - 2.6, base),
                (x - 2.4, base - 5.6),
                (x - 2.2, base - 7.4, x + 2.2, base - 7.4, x + 2.4, base - 5.6),
                (x + 2.6, base),
            ),
            degrade(0, base - 7, 0, base, "#FBD9C4", "#A9C4D4"),
        )
        passant(
            x - 0.6, base - 0.1, 0.95, "#FFFFFF", "#D9486A", "#E9B994", "#1E1A26", True
        )
        # Créneaux
        for i in range(20):
            px = x - 19.2 + i * 1.96
            remplir(
                rect(px, base - 14.7, 1.55, 1.8),
                degrade(px, 0, px + 1.5, 0, "#B9A298", "#F2E0CA"),
            )
            ovale(px + 0.78, base - 13.8, 0.2, 0.26, "#5E5468")
        # Pavillon à deux étages
        for l, b, h, n in ((15.0, base - 13, 6.4, 5), (12.6, base - 24.6, 4.4, 5)):
            remplir(
                rect(x - l, b - h, 2 * l, h),
                degrade(x - l, 0, x + l, 0, "#3A2440", "#6E3A46"),
            )
            for i in range(n * 2 + 1):  # claustras verts
                px = x - l + 0.6 + i * (2 * l - 1.2) / (n * 2 + 1)
                remplir(
                    rect(
                        px + 0.25,
                        b - h * 0.8,
                        (2 * l - 1.2) / (n * 2 + 1) - 0.5,
                        h * 0.46,
                    ),
                    "#2F7A6A",
                )
                if detail:
                    for k in range(1, 3):
                        ligne(
                            px + 0.25,
                            b - h * (0.8 - 0.155 * k),
                            px - 0.25 + (2 * l - 1.2) / (n * 2 + 1),
                            b - h * (0.8 - 0.155 * k),
                            "#174A44",
                            0.1,
                        )
            for i in range(n + 1):
                px = x - l + 0.1 + i * (2 * l - 1.1) / n
                remplir(
                    rect(px, b - h, 0.9, h),
                    degrade(px, 0, px + 0.9, 0, "#7E1E2A", "#E2503E", "#B5342E"),
                )
            ligne(x - l - 0.4, b - 1.5, x + l + 0.4, b - 1.5, "#E2503E", 0.3)
            ligne(x - l - 0.4, b - 0.7, x + l + 0.4, b - 0.7, "#E2503E", 0.22)
            consoles(x, b - h - 1.6, l + 0.6)
        toit(x, base - 21.4, 21.4, 4.4, 13.6)
        toit(x, base - 31.2, 18.6, 6.4, 9.6)
        remplir(rect(x - 2.5, base - 29.8, 5.0, 2.1), "#22304E")  # tablette du nom
        trait(rect(x - 2.5, base - 29.8, 5.0, 2.1), "#FFE9A8", 0.22)
        for k in (-1.5, 0, 1.5):
            ligne(x + k - 0.4, base - 29.2, x + k + 0.4, base - 29.2, "#FFFFFF", 0.16)
            ligne(x + k, base - 29.5, x + k, base - 28.1, "#FFFFFF", 0.16)
            ligne(x + k - 0.35, base - 28.5, x + k + 0.35, base - 28.5, "#FFFFFF", 0.14)

    def rive():
        alea = random.Random(33)
        berge = trace(
            (-1, 74),
            (18, 73, 42, 74),
            (54, 76, 60, 82),
            (72, 89, 101, 86),
            (101, 101),
            (-1, 101),
        )
        remplir(berge, degrade(0, 74, 0, 101, "#A9C08A", "#6E9A74", "#35685E"))
        with decoupe(berge):
            allee = lisser([(21, 74), (22.4, 80), (25.6, 87), (25, 94), (21, 103)], 8)
            remplir(
                ruban(allee, (3.2, 3.6, 4.4, 5.6, 7.4)),
                degrade(0, 74, 0, 101, "#FBE9D4", "#D9B9A6"),
            )
            herbes(
                620,
                (-1, 76, 101, 101),
                1.7,
                ("#8FBF7A", "#C9DE8E", "#3E7A64", "#2F6656"),
                alea,
            )
            for _ in range(nombre(70)):
                x, y = alea.uniform(0, 100), alea.uniform(78, 101)
                ovale(x, y, 0.3, 0.26, alea.choice(("#FFFFFF", "#FFB4C4", "#FFE38A")))

    def promeneuses():
        for x, y, e, c in (
            (14.6, 78.4, 0.95, "#F2A0B4"),
            (17.4, 78.8, 1.0, "#8FC0DC"),
            (31, 80.4, 1.0, "#F7D47A"),
        ):  # promeneuses en joseonot
            passant(x, y, e, "#FFFFFF", c, "#F0C4A0", "#1E1A26", True)

    def saule(x, pied, h):
        alea = random.Random(77)
        branche(
            [
                (x, pied),
                (x + 0.8, pied - h * 0.4),
                (x - 0.4, pied - h * 0.72),
                (x + 1.6, pied - h),
            ],
            (1.4, 1.0, 0.7, 0.3),
            "#3A3044",
            "#7A6260",
            "#C9A88E",
        )
        for dx, dy in ((-7, -0.86), (7.6, -0.9), (-3.6, -1.0), (4.4, -1.02)):
            courbe(
                x,
                pied - h * 0.66,
                x + dx * 0.4,
                pied + h * dy,
                x + dx,
                pied + h * dy + 2,
                "#5E4A50",
                0.4,
            )
        for c, n in (
            ("#2F6A56", 44),
            ("#5E9A62", 52),
            ("#A9CB6E", 44),
            ("#E4EE9C", 22),
        ):
            lot, feuilles = QPainterPath(), QPainterPath()
            for _ in range(nombre(n)):
                u = alea.uniform(-1, 1)
                xa, ya = x + u * 9.6, pied - h * (1.06 - 0.24 * u * u) + alea.uniform(
                    -1, 2
                )
                l = alea.uniform(8, 20)
                xb = xa + u * 2.2 + 1.0
                lot.moveTo(xa, ya)
                lot.quadTo(xa + u * 2.0, ya + l * 0.3, xb, ya + l)
                for k in range(3, 11):
                    t = k / 10.5
                    px, py = xa + (xb - xa) * t, ya + l * t
                    s = 1 if k % 2 else -1
                    feuilles.moveTo(px, py)
                    feuilles.lineTo(px + s * 0.42, py + 0.85)
            trait(lot, c, 0.13)
            trait(feuilles, c, 0.24)

    # 1.5 -- Chien pungsan -----------------------------------------------------

    def pungsan(x, y, e):
        """Chien de chasse blanc, assis, queue enroulée."""
        blanc = ("#FFFFFF", "#F2ECE8", "#C9C6D9", "#9A9ABC")
        with repere(x, y, e):
            halo(1, 0.6, 14, 1.9, "#1E3E3E", 190)
            # Queue touffue
            q = lisser(
                [(8.4, -3.6), (13, -6.6), (13.4, -12.6), (9.0, -14.6), (7.0, -11.6)], 8
            )
            remplir(ruban(q, (1.4, 2.4, 2.7, 2.2, 0.6)), blanc[2])
            remplir(ruban(q, (1.4, 2.4, 2.7, 2.2, 0.6), -0.6, 1), blanc[0])
            pelage(
                [(12, -7), (13.2, -11), (10, -14)],
                1.7,
                1.4,
                0.2,
                -0.9,
                (blanc[2], blanc[3], "#FFFFFF"),
                0.12,
                4,
                110,
            )
            corps = trace(
                (-5.4, -20),
                (-7.4, -15, -7.0, -9, -6.4, -5),
                (-6.0, -2, -5.6, -1, -5.6, 0.2),
                (-1.4, 0.3, 4, 0.3, 9.4, 0.2),
                (12.0, -2, 11.6, -7.4, 8.8, -11),
                (6.4, -14.4, 5.0, -17, 4.2, -21),
            )
            remplir(corps, degrade(-7, -10, 11, -4, blanc[1], blanc[0], blanc[2]))
            with decoupe(corps):
                halo(9, -2, 7, 6, blanc[3], 130)
                courbe(3.4, -9.6, 8.6, -9.6, 9.6, -2.4, blanc[3], 0.36)
                pelage(
                    [(-4.6, -18), (-5, -12), (-3, -8)],
                    2.2,
                    2.0,
                    0.15,
                    1,
                    (blanc[2], "#FFFFFF", blanc[3]),
                    0.13,
                    5,
                    190,
                )
                pelage(
                    [(3, -17), (6, -12), (8, -6)],
                    2.4,
                    1.8,
                    0.35,
                    1,
                    (blanc[2], "#FFFFFF", blanc[3]),
                    0.13,
                    6,
                    190,
                )
            for dx, c in ((-0.6, blanc[2]), (-4.4, blanc[0])):  # pattes avant
                remplir(
                    trace(
                        (dx - 1.4, -13),
                        (dx - 1.5, -4, dx - 1.3, -1.4),
                        (dx - 2.4, -0.4, dx - 1.6, 0.6, dx, 0.6),
                        (dx + 1.8, 0.6, dx + 1.7, -0.6, dx + 1.3, -1.4),
                        (dx + 1.6, -5, dx + 1.7, -13),
                    ),
                    degrade(0, -12.6, 0, -5, rgba(c, 0), c),
                )
                for s in (-1, 1):
                    courbe(
                        dx + s * 1.45,
                        -7.4,
                        dx + s * 1.5,
                        -4,
                        dx + s * 1.3,
                        -1.6,
                        rgba(blanc[3], 130),
                        0.18,
                    )
                for k in (-0.5, 0.4):
                    ligne(dx + k, -0.3, dx + k, 0.4, blanc[3], 0.14)
            remplir(
                trace(
                    (4.4, 0.6),
                    (3.8, -1.0, 6.4, -1.6, 9.6, -0.6),
                    (10.2, 0.3, 9.6, 0.6, 8.6, 0.6),
                ),
                blanc[1],
            )
            # Oreilles, tête, truffe
            for s, c in ((-1, "#F2B9B0"), (1, "#E0A8A8")):
                remplir(
                    trace(
                        (-0.8 + s * 5.6, -25.4),
                        (-0.8 + s * 6.2, -31.8),
                        (-0.8 + s * 1.8, -29.4),
                    ),
                    blanc[1] if s < 0 else blanc[2],
                )
                remplir(
                    trace(
                        (-0.8 + s * 5.0, -26.4),
                        (-0.8 + s * 5.5, -30.4),
                        (-0.8 + s * 2.8, -28.6),
                    ),
                    c,
                )
            tete = trace(
                (-0.8, -30.0),
                (3.2, -30.2, 5.4, -27.4, 5.4, -24.2),
                (6.6, -21.6, 4.0, -18.4, 2.0, -17.2),
                (0.4, -16.0, -2.0, -16.0, -3.6, -17.2),
                (-5.6, -18.4, -8.2, -21.6, -7.0, -24.2),
                (-7.0, -27.4, -4.8, -30.2, -0.8, -30.0),
            )
            remplir(tete, radial(-2.6, -26, 11, "#FFFFFF", "#FBF6F2", "#D9D4E2"))
            with decoupe(tete):
                pelage(
                    [(-6, -23), (-5, -19.6), (-3, -17.4)],
                    1.0,
                    1.4,
                    -0.5,
                    0.8,
                    (blanc[2], blanc[3]),
                    0.12,
                    8,
                    60,
                )
                pelage(
                    [(4.6, -23), (3.6, -19.6), (1.8, -17.4)],
                    1.0,
                    1.4,
                    0.5,
                    0.8,
                    (blanc[2], blanc[3]),
                    0.12,
                    9,
                    60,
                )
            ovale(-0.8, -20.4, 2.7, 2.3, "#FFFFFF")
            remplir(
                trace(
                    (-2.1, -22.2),
                    (-1.2, -22.9, -0.4, -22.9, 0.5, -22.2),
                    (0.2, -20.8, -0.8, -20.4, -0.8, -20.4),
                    (-1.8, -20.6, -2.1, -22.2),
                ),
                "#1E1A26",
            )
            ovale(-1.3, -22.2, 0.36, 0.2, "#7A7488")
            courbe(-0.8, -20.4, -0.8, -19.5, -0.8, -19.3, "#1E1A26", 0.2)
            trait(
                trace(
                    (-3.2, -19.6),
                    (-2.0, -18.6, -0.8, -19.3),
                    (0.4, -18.6, 1.6, -19.6),
                    ferme=False,
                ),
                "#1E1A26",
                0.24,
            )
            remplir(
                trace(
                    (-1.6, -19.0),
                    (-1.6, -17.4, 0.0, -17.4, 0.0, -19.0),
                    (-0.8, -19.2, -1.6, -19.0),
                ),
                "#F2808A",
            )
            for s in (-1, 1):
                oeil(-0.8 + s * 3.0, -24.6, 0.62, "#5A3420", "#1E1A26")
                courbe(
                    -0.8 + s * 2.0,
                    -26.3,
                    -0.8 + s * 3.0,
                    -26.8,
                    -0.8 + s * 4.0,
                    -26.0,
                    blanc[3],
                    0.2,
                )
            # Collier rouge et grelot
            trait(
                trace((-4.6, -17.6), (-1, -14.6, 3.6, -17.4), ferme=False),
                "#C8322E",
                1.1,
            )
            ovale(
                -0.8,
                -15.0,
                0.95,
                0.95,
                radial(-1.1, -15.4, 1.4, "#FFF3B4", "#F2B93E", "#A8701E"),
            )
            ligne(-1.4, -14.8, -0.2, -14.8, "#7A4E1E", 0.2)

    # 1.6 -- Magnolia de Siebold -----------------------------------------------

    def magnolia(x, y, r, angle, aplati=0.86):
        """Fleur pendante : tépales blancs, couronne d'étamines pourpres."""
        corolle(x, y, r, 6, angle, "#FFFFFF", "#EDE4DC", 0.5, 0.1, aplati)
        corolle(x, y, r * 0.8, 3, angle + 34, "#FFFFFF", "#F2E9DE", 0.62, 0.05, aplati)
        for k in range(26 if detail else 12):
            a = k * 2 * math.pi / (26 if detail else 12)
            ligne(
                x + r * 0.1 * math.cos(a),
                y + r * 0.1 * math.sin(a),
                x + r * 0.3 * math.cos(a),
                y + r * 0.27 * math.sin(a),
                ("#B5204E", "#D9486E")[k % 2],
                0.05 * r,
            )
        ovale(x, y, r * 0.15, r * 0.17, "#E9EFA6")
        for k in range(5):
            ovale(
                x + r * 0.08 * math.cos(k * 1.26),
                y + r * 0.09 * math.sin(k * 1.26),
                r * 0.035,
                r * 0.035,
                "#8EB45A",
            )

    def ramure():
        for pts, larg in (
            ([(104, 10), (92, 9), (82, 5), (72, 6.4)], (1.8, 1.3, 0.9, 0.3)),
            ([(104, 30), (97, 24), (94, 15), (90, 8)], (1.5, 1.2, 1.0, 0.8)),
            ([(98, 25), (90, 26), (84, 30)], (0.9, 0.7, 0.25)),
            ([(104, 44), (97, 40), (92, 42)], (1.0, 0.7, 0.25)),
        ):
            branche(pts, larg, "#3A2E3E", "#7E6864", "#D9BCA6")
        alea = random.Random(10)
        for x, y, a in (
            (72, 6.4, 160),
            (74, 6.2, 80),
            (79, 5.4, -110),
            (80, 5.4, 60),
            (86, 7, -80),
            (88, 8, 110),
            (93, 13, 180),
            (95, 17, 20),
            (97, 22, 170),
            (86, 28.6, 140),
            (84, 30, 190),
            (90, 26, 60),
            (93, 41.6, 160),
            (92, 42, 100),
            (97, 40, 60),
            (100, 32, 30),
            (98, 4, 100),
            (100, 12, 60),
        ):
            feuille(
                x,
                y,
                a + alea.uniform(-14, 14),
                alea.uniform(7, 9.4),
                2.3,
                alea.choice(("#4E9A66", "#6FB572", "#357A5A")),
                "#E4F0B0",
            )
        for x, y, r, a in (
            (77.6, 12.0, 4.3, 10),
            (88.6, 16.0, 4.9, 40),
            (95.6, 5.6, 4.4, 0),
            (86.6, 35.4, 4.2, 25),
            (97.4, 30.6, 4.6, 55),
            (94.6, 48.2, 3.9, 10),
        ):
            magnolia(x, y, r, a)
        for x, y, a in ((71, 9.6, 110), (82.4, 21.6, 120), (100.4, 20, 80)):
            plume(x, y - 2, a, 3.6, 1.2, "#FFFFFF", "#D9D4CE")

    # 1.7 -- Drapeau -----------------------------------------------------------

    def drapeau():
        l, h = 21.0, 12.73
        with cadre_drapeau(l, h):
            for y1, y2, c in (
                (0, 720, "#034DA2"),
                (120, 600, "#FFFFFF"),
                (154, 566, "#EC1D25"),
            ):
                painter.fillRect(
                    QRectF(0, y1 * h / 720, l, (y2 - y1) * h / 720), QColor(c)
                )
            k = h / 720
            ovale(475.2 * k, 360 * k, 160 * k, 160 * k, "#FFFFFF")
            remplir(etoile(475.2 * k, 360 * k, 155 * k), "#EC1D25")

    # 1.8 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        paektu()
        ville()
        fleuve()
        rive()
        taedongmun(22, 75.4)
        promeneuses()
        saule(47.4, 80, 25)
        pungsan(75, 95.4, 1.12)
        ramure()
        assombrir_bords("#1A2A4E", 85)
        drapeau()
    finally:
        painter.restore()
