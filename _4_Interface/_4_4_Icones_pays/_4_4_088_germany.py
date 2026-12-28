################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.088 – Allemagne                                                          #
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


def draw_germany_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    Les Musiciens de Brême donnent leur concert sans jamais atteindre Brême, comme dans le
    conte des frères Grimm. Le coucou d'une horloge grande comme une maison, telle qu'il en
    existe en Forêt-Noire, leur répond, devant la cathédrale de Cologne, la porte de
    Brandebourg et Neuschwanstein ; la frise aligne cœurs de pain d'épices et bretzels.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (46.0, 23.0)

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

    # 1.2 -- Matin d'automne ---------------------------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 64),
            degrade(0, 0, 0, 60, "#1E66C2", "#4E9EE2", "#A2D6F0", "#FFF2CE", "#FFD69A"),
        )
        alea = random.Random(1812)
        halo(*SOLEIL, 44, 34, "#FFEFB8", 235)
        rayons(*SOLEIL, 34, 125, "#FFFBE2", 78)
        ovale(*SOLEIL, 5.0, 5.0, "#FFFDEE")
        for x, y, l, h in (
            (36, 8.4, 9, 1.4),
            (55, 13.4, 6, 0.9),
            (4, 24.0, 7, 1.1),
            (96, 6.4, 8, 1.2),
        ):
            nuage(x, y, l, h, "#FFFFFF", "#FFF0DC", "#A8C6E8", alea, 26)
        volee(
            ((37, 17.4, 0.7), (40.4, 15.6, 0.55), (34.0, 19.6, 0.5), (56.4, 20.0, 0.5)),
            "#3E5E92",
        )

    def alpes():
        alea = random.Random(2962)
        montagne(
            (
                (40, 48),
                (47, 40.4),
                (51, 43),
                (56.4, 34.6),
                (61, 38),
                (67, 27.4),
                (72, 33),
                (78, 24.6),
                (84, 31),
                (91, 21.6),
                (97, 29),
                (104, 24),
            ),
            60,
            "#8EB2E2",
            "#5E7EC2",
            alea,
            ("#FFFFFF", "#B2C8F0"),
            41,
            0.9,
        )
        brume(44, 16, "#FFF2D8", 220)

    def sapin(x, y, h):
        remplir(rect(x - 0.05 * h, y - 0.1 * h, 0.1 * h, 0.12 * h), "#6E4A3E")
        for k in range(4):
            b, l = y - (0.08 + 0.21 * k) * h, (0.27 - 0.05 * k) * h
            remplir(
                trace(
                    (x - l, b),
                    (x - 0.3 * l, b - 0.14 * h, x, b - 0.36 * h),
                    (x + 0.3 * l, b - 0.14 * h, x + l, b),
                    (x, b - 0.05 * h, x - l, b),
                ),
                degrade(x - l, 0, x + l, 0, "#5EAE62", "#2E7E52", "#12503E"),
            )

    def automne(x, y, r, alea):
        """Bouquet d'arbres roux, dorés ou verts."""
        tons = alea.choice(
            (
                ("#A83E1E", "#EE7A2E", "#FFC25E"),
                ("#B2661E", "#FFB23E", "#FFE68E"),
                ("#8E2E26", "#D8502E", "#FF9E5E"),
                ("#3E7E3E", "#7EB24E", "#CEE27E"),
            )
        )
        feuillu(x, y, r, 0.8 * r, *tons, alea, 1.1)

    # 1.3 -- Neuschwanstein ----------------------------------------------------

    BLANC, CREME, OMBRE = "#FFFDF4", "#F2E8DE", "#B2A6CC"
    ARDOISE = ("#8EA6DA", "#5268AE", "#2A366E")

    def baies(x1, x2, y, n, h=1.3, l=0.55):
        """Rangée de fenêtres cintrées."""
        for k in range(n):
            px = x1 + (x2 - x1) * (k + 0.5) / n
            remplir(
                trace(
                    (px - l / 2, y),
                    (px - l / 2, y - 0.7 * h),
                    (px - l / 2, y - h, px, y - h),
                    (px + l / 2, y - h, px + l / 2, y - 0.7 * h),
                    (px + l / 2, y),
                ),
                "#4E4A7E",
            )

    def tourelle(x, y, l, h, fleche, creneaux=True):
        """Tour ronde coiffée d'un cône."""
        remplir(
            rect(x - l / 2, y - h, l, h),
            degrade(x - l / 2, 0, x + l / 2, 0, BLANC, CREME, OMBRE),
        )
        d = 0.16 * l
        if creneaux:
            remplir(
                trace(
                    (x - l / 2, y - h + 1.5),
                    (x - l / 2 - d, y - h + 0.7),
                    (x - l / 2 - d, y - h - 1.6),
                    (x + l / 2 + d, y - h - 1.6),
                    (x + l / 2 + d, y - h + 0.7),
                    (x + l / 2, y - h + 1.5),
                ),
                degrade(x - l / 2, 0, x + l / 2, 0, BLANC, CREME, OMBRE),
            )
            baies(x - l / 2, x + l / 2, y - h + 0.2, 3, 1.2, 0.17 * l)
            ligne(
                x - l / 2 - d, y - h + 0.7, x + l / 2 + d, y - h + 0.7, "#C8B8CE", 0.2
            )
            h += 1.6
        remplir(
            trace(
                (x - 0.68 * l, y - h),
                (x - 0.24 * l, y - h - 0.4 * fleche, x, y - h - fleche),
                (x + 0.24 * l, y - h - 0.4 * fleche, x + 0.68 * l, y - h),
            ),
            degrade(x - 0.6 * l, 0, x + 0.6 * l, 0, *ARDOISE),
        )
        ligne(x, y - h - fleche - 1.0, x, y - h - fleche + 0.4, "#FFCB4E", 0.2)

    def aile(x1, x2, y, h, toit, rangs, n):
        """Corps de logis à toit d'ardoise."""
        remplir(
            rect(x1, y - h, x2 - x1, h), degrade(x1, 0, x2, 0, BLANC, CREME, "#D2C6DA")
        )
        remplir(
            trace(
                (x1 - 0.4, y - h + 0.2),
                (x1 + 0.7, y - h - toit),
                (x2 - 0.7, y - h - toit),
                (x2 + 0.4, y - h + 0.2),
            ),
            degrade(0, y - h - toit, 0, y - h, *ARDOISE[:2], "#3E5092"),
        )
        for k in range(int((x2 - x1) / 1.7)):  # lucarnes
            px = x1 + 1.4 + 1.7 * k
            remplir(
                trace(
                    (px - 0.4, y - h - 0.32 * toit),
                    (px, y - h - 0.32 * toit - 1.0),
                    (px + 0.4, y - h - 0.32 * toit),
                ),
                "#FFF2DC",
            )
        for j in range(rangs):
            yy = y - h + 1.0 + (h - 1.0) * (j + 0.72) / rangs
            baies(x1 + 0.4, x2 - 0.4, yy, n)
            ligne(x1, yy + 0.42, x2, yy + 0.42, "#D8CADA", 0.18)

    def neuschwanstein(x, y, e):
        with repere(x, y, e):
            # Grande tour, derrière le palais
            tourelle(-6.4, -10, 4.0, 25, 9.0)
            tourelle(-9.6, -10, 1.7, 22.4, 4.4, False)
            # Palais
            aile(-17.4, 0.6, 2, 21, 7.6, 5, 9)
            pignon = trace(
                (-19.6, 3), (-19.6, -19.4), (-16.2, -27.6), (-12.8, -19.4), (-12.8, 3)
            )
            remplir(pignon, degrade(-19.6, 0, -12.8, 0, "#FFFFFF", BLANC, "#E2D6E0"))
            trait(
                trace((-20.0, -18.8), (-16.2, -27.8), (-12.4, -18.8), ferme=False),
                "#4E62A2",
                0.6,
            )
            for j in range(5):
                baies(-18.6, -13.8, 0.4 - 4.1 * j, 4 if j < 4 else 3, 1.7, 0.6)
            remplir(rect(-18.4, -11.4, 4.4, 0.7), "#D2C2D2")  # balcon
            for k in range(5):
                ligne(-18.1 + 0.95 * k, -12.5, -18.1 + 0.95 * k, -11.4, "#C2B2CA", 0.2)
            ligne(-18.4, -12.5, -14.0, -12.5, "#FFFFFF", 0.32)
            ovale(-16.2, -22.6, 0.8, 0.8, "#FFCB4E")
            tourelle(-19.8, 3, 2.1, 22.6, 5.6)
            tourelle(-12.4, -18.6, 1.4, 3.4, 4.2, False)
            tourelle(1.2, 3, 3.2, 25.4, 7.4)
            # Aile basse et tour carrée
            aile(2.6, 13.4, 3, 12.4, 4.2, 3, 6)
            tourelle(7.6, 3, 2.0, 15.4, 5.0)
            remplir(
                rect(12.6, -20.4, 5.0, 23.4),
                degrade(12.6, 0, 17.6, 0, BLANC, CREME, OMBRE),
            )
            remplir(
                trace(
                    (12.6, -19.4),
                    (11.8, -20.4),
                    (11.8, -22.8),
                    (18.4, -22.8),
                    (18.4, -20.4),
                    (17.6, -19.4),
                ),
                degrade(11.8, 0, 18.4, 0, BLANC, CREME, OMBRE),
            )
            for k in range(5):
                remplir(rect(11.8 + 1.4 * k, -23.7, 0.9, 1.0), CREME)
                ovale(12.5 + 1.3 * k, -19.9, 0.36, 0.5, "#8E82B2")
            for yy in (-15.4, -10.4, -5.4, -0.6):
                baies(13.4, 16.8, yy, 2, 1.8, 0.7)
            tourelle(15.1, -22.8, 2.6, 4.6, 5.4)
            # Châtelet d'entrée
            aile(18.0, 25.0, 3.4, 7.6, 2.6, 2, 4)
            remplir(rect(18.0, -4.2, 7.0, 7.6), rgba("#F2A26E", 120))
            for px in (18.6, 24.8):
                tourelle(px, 3.6, 1.9, 10.4, 4.4)
            remplir(
                trace(
                    (20.6, 3.4),
                    (20.6, 1.0),
                    (20.6, -0.8, 21.8, -0.8),
                    (23.0, -0.8, 23.0, 1.0),
                    (23.0, 3.4),
                ),
                "#5E3E5A",
            )

    def piton():
        """Éperon rocheux et forêt d'automne."""
        alea = random.Random(1869)
        contour = trace(
            (46, 61.2),
            (51, 56.8),
            (54.0, 51.2),
            (56.4, 46.6),
            (59.0, 42.6),
            (70, 41.8),
            (84, 42.6),
            (95, 41.8),
            (102, 44.2),
            (102, 63.2),
            (46, 63.2),
        )
        remplir(contour, degrade(50, 0, 102, 0, "#F2DCD0", "#C2B2C2", "#7E7AA2"))
        with decoupe(contour):
            for _ in range(nombre(60)):
                px, py = alea.uniform(50, 97.2), alea.uniform(45, 60.2)
                l = alea.uniform(1.5, 5)
                remplir(
                    trace(
                        (px, py),
                        (px + 0.4 * l, py + 0.5 * l),
                        (px + 0.1 * l, py + l),
                        (px - 0.3 * l, py + 0.6 * l),
                    ),
                    rgba(alea.choice(("#FFF6EA", "#8E86AE", "#6E6A9A")), 110),
                )
        for px, py, r in (
            (52.4, 57.2, 2.6),
            (55.4, 53.6, 2.4),
            (57.4, 49.6, 2.2),
            (68.0, 50.2, 2.8),
            (72.6, 53.2, 3.2),
            (77.6, 49.6, 3.0),
            (82.4, 53.8, 3.2),
            (88.0, 50.2, 3.0),
            (93.0, 53.6, 3.4),
            (98.4, 50.6, 3.2),
            (56.0, 58.0, 2.6),
            (67.6, 57.2, 3.0),
            (75.6, 58.0, 3.0),
        ):
            automne(px, py, r, alea)
        for px, py, h in (
            (54.0, 57.8, 6.6),
            (63.4, 52.6, 5.4),
            (66.0, 54.2, 6.4),
            (70.2, 49.6, 5.2),
            (75.0, 52.8, 6.4),
            (80.0, 57.2, 7.4),
            (85.2, 50.6, 5.6),
            (90.6, 56.2, 7.4),
            (96.0, 50.8, 6.0),
            (99.6, 57.2, 7.6),
            (57.0, 60.2, 6.4),
            (71.4, 59.6, 7.0),
        ):
            sapin(px, py, h)

    # 1.4 -- Cologne et Berlin -------------------------------------------------

    def fleche_gothique(x, y, l, h):
        """Flèche ajourée, à crochets."""
        remplir(
            trace((x - l / 2, y), (x, y - h), (x + l / 2, y)),
            degrade(x - l / 2, 0, x + l / 2, 0, "#FFEEE0", "#CEB8C0", "#9284AA"),
        )
        for k in range(6):
            t = (k + 0.5) / 6.6
            w = 0.5 * l * (1 - t)
            ligne(x - w, y - h * t, x + w, y - h * t, rgba("#6E6290", 190), 0.24)
            for s in (-1, 1):
                ovale(x + s * w, y - h * t, 0.24, 0.3, "#E2CECE")
        ligne(x, y, x, y - 0.8 * h, rgba("#6E6290", 170), 0.22)
        ligne(x, y - h - 1.0, x, y - h, "#FFCB4E", 0.24)
        ligne(x - 0.4, y - h - 0.5, x + 0.4, y - h - 0.5, "#FFCB4E", 0.2)

    def cologne(x, y, e):
        clair, moyen, sombre, nuit = "#FFF0E2", "#D8C4C6", "#A292B2", "#6E6290"
        with repere(x, y, e):
            remplir(
                rect(-3.0, -17.0, 6.0, 17.0),
                degrade(-3, 0, 3, 0, moyen, "#D8C0BC", sombre),
            )
            remplir(
                trace((-2.6, -16.0), (0, -23.4), (2.6, -16.0)),
                degrade(-2.6, 0, 2.6, 0, clair, moyen, sombre),
            )
            remplir(
                trace(
                    (-1.5, -6.4),
                    (-1.5, -13.0),
                    (-1.4, -15.4, 0, -16.6),
                    (1.4, -15.4, 1.5, -13.0),
                    (1.5, -6.4),
                ),
                "#3E4E92",
            )
            for k in (-0.75, 0, 0.75):
                ligne(k, -14.8, k, -6.4, "#8EB2E8", 0.2)
            for s in (-1, 1):
                cx = 5.6 * s
                remplir(
                    rect(cx - 3.1, -22.0, 6.2, 22.0),
                    degrade(cx - 3.1, 0, cx + 3.1, 0, clair, moyen, sombre),
                )
                for yy, h in ((-14.2, 6.0), (-6.8, 5.6)):
                    for d in (-1.35, 1.35):
                        remplir(
                            trace(
                                (cx + d - 0.8, yy),
                                (cx + d - 0.8, yy - 0.66 * h),
                                (cx + d - 0.7, yy - 0.9 * h, cx + d, yy - h),
                                (
                                    cx + d + 0.7,
                                    yy - 0.9 * h,
                                    cx + d + 0.8,
                                    yy - 0.66 * h,
                                ),
                                (cx + d + 0.8, yy),
                            ),
                            nuit,
                        )
                        ligne(cx + d, yy - 0.86 * h, cx + d, yy, moyen, 0.22)
                    remplir(rect(cx - 3.3, yy + 0.2, 6.6, 0.5), clair)
                remplir(
                    rect(cx - 2.2, -27.4, 4.4, 5.6),
                    degrade(cx - 2.2, 0, cx + 2.2, 0, clair, moyen, sombre),
                )
                for d in (-1.1, 0, 1.1):
                    remplir(
                        trace(
                            (cx + d - 0.36, -22.6),
                            (cx + d - 0.36, -25.6),
                            (cx + d, -26.8),
                            (cx + d + 0.36, -25.6),
                            (cx + d + 0.36, -22.6),
                        ),
                        nuit,
                    )
                for d in (-3.0, -1.0, 1.0, 3.0):
                    remplir(
                        rect(cx + d - 0.32, -21.8, 0.64, 21.8),
                        degrade(cx + d - 0.32, 0, cx + d + 0.32, 0, "#FFFAF0", sombre),
                    )
                    remplir(
                        trace(
                            (cx + d - 0.5, -21.6),
                            (cx + d, -25.0 - (1.4 if abs(d) > 2 else 0)),
                            (cx + d + 0.5, -21.6),
                        ),
                        degrade(cx + d - 0.5, 0, cx + d + 0.5, 0, clair, sombre),
                    )
                fleche_gothique(cx, -27.2, 4.6, 15.0)
            for cx in (-5.6, 0, 5.6):  # portails
                remplir(
                    trace(
                        (cx - 1.8, 0),
                        (cx - 1.8, -2.6),
                        (cx - 1.6, -4.4, cx, -5.6),
                        (cx + 1.6, -4.4, cx + 1.8, -2.6),
                        (cx + 1.8, 0),
                    ),
                    clair,
                )
                remplir(
                    trace(
                        (cx - 1.2, 0),
                        (cx - 1.2, -2.4),
                        (cx - 1.0, -3.8, cx, -4.6),
                        (cx + 1.0, -3.8, cx + 1.2, -2.4),
                        (cx + 1.2, 0),
                    ),
                    "#9E5A66",
                )

    def brandebourg(x, y, e):
        clair, moyen, sombre = "#FFF0C8", "#EEC48E", "#A87A6E"
        with repere(x, y, e):
            for s in (-1, 1):  # pavillons latéraux
                for k in range(3):
                    remplir(
                        rect(12.4 * s + 1.3 * (k - 1) - 0.35, -5.4, 0.7, 5.4),
                        degrade(
                            12.4 * s + 1.3 * (k - 1) - 0.35,
                            0,
                            12.4 * s + 1.3 * (k - 1) + 0.35,
                            0,
                            clair,
                            sombre,
                        ),
                    )
                remplir(
                    rect(12.4 * s - 2.3, -6.4, 4.6, 1.1),
                    degrade(0, -6.4, 0, -5.3, clair, moyen),
                )
                remplir(
                    trace(
                        (12.4 * s - 2.6, -6.4), (12.4 * s, -8.0), (12.4 * s + 2.6, -6.4)
                    ),
                    moyen,
                )
            remplir(
                rect(-9.4, -10.4, 18.8, 10.4),
                degrade(0, -10, 0, 0, "#8E5E6E", "#D89E7E", "#FFDC9E"),
            )
            for k in range(6):
                px = -8.8 + 3.52 * k + (0.35 if k == 3 else -0.35 if k == 2 else 0)
                remplir(
                    rect(px - 0.85, -9.6, 1.7, 9.6),
                    degrade(px - 0.85, 0, px + 0.85, 0, clair, moyen, sombre),
                )
                for d in (-0.4, 0, 0.4):
                    ligne(px + d, -9.2, px + d, -0.6, rgba("#A87A6E", 150), 0.14)
                remplir(rect(px - 1.15, -0.7, 2.3, 0.7), clair)
                remplir(rect(px - 1.15, -10.2, 2.3, 0.7), clair)
            remplir(
                rect(-10.2, -12.2, 20.4, 2.0), degrade(0, -12.2, 0, -10.2, clair, moyen)
            )
            for k in range(12):
                remplir(rect(-9.6 + 1.66 * k, -11.8, 0.9, 1.2), "#C2926E")
            remplir(rect(-10.8, -12.9, 21.6, 0.8), clair)
            remplir(
                rect(-7.6, -15.2, 15.2, 2.4),
                degrade(-7.6, 0, 7.6, 0, clair, moyen, sombre),
            )
            remplir(rect(-3.0, -14.8, 6.0, 1.6), "#C2926E")
            remplir(rect(-8.2, -15.8, 16.4, 0.7), clair)
            # Quadrige de cuivre : quatre chevaux de front et la Victoire
            vert, menthe, bronze = "#3E9E8A", "#A2EED2", "#1E5E5E"
            teinte = degrade(0, -25, 0, -16, menthe, vert, bronze)
            for s in (-1, 1):
                remplir(
                    trace(
                        (0.4 * s, -23.4),
                        (2.0 * s, -28.6, 4.6 * s, -28.4),
                        (4.0 * s, -23.6, 0.8 * s, -20.4),
                    ),
                    degrade(0, -28, 0, -20, "#D2FFEA", vert),
                )
            remplir(
                trace((-1.3, -16), (-1.4, -21.6, 0, -23.6), (1.4, -21.6, 1.3, -16)),
                teinte,
            )
            ovale(0, -24.4, 0.95, 1.1, menthe)
            ligne(1.5, -20.6, 2.6, -30.0, "#FFCB4E", 0.4)
            ovale(2.6, -30.4, 1.15, 1.15, "#FFCB4E")
            ovale(2.6, -30.4, 0.6, 0.6, vert)
            for d in (-5.4, -2.6, 2.6, 5.4):
                s = 1 if d > 0 else -1
                with repere(d, -15.8, 1, 0, s):
                    for px in (-0.75, 0.75):
                        ligne(px, -2.4, px, 0, bronze, 0.55)
                    ligne(0.9, -2.6, 1.9, -2.2, bronze, 0.5)
                    ligne(1.9, -2.2, 1.7, -1.0, bronze, 0.5)
                    remplir(
                        trace(
                            (-1.2, -1.8),
                            (-1.6, -4.4, -0.7, -5.6),
                            (-0.6, -7.8, 0.4, -8.6),
                            (0.5, -9.6),
                            (0.95, -8.7),
                            (1.5, -7.8, 2.4, -6.6),
                            (2.2, -5.7),
                            (1.2, -6.1, 0.9, -5.4),
                            (1.7, -3.8, 1.2, -1.8),
                        ),
                        degrade(-1.4, -8, 1.6, -2, menthe, vert, bronze),
                    )

    def rive_lointaine():
        """Coteaux de vignes au bord du Rhin."""
        alea = random.Random(1248)
        coteau = trace(
            (-2, 61.2), (-2, 47.8), (8, 46.8, 16, 50.8), (23, 55.0, 28, 61.2)
        )
        remplir(coteau, degrade(0, 47, 0, 61, "#CEDE7E", "#8EBE5E", "#5E9E5E"))
        with decoupe(coteau):
            for k in range(13):
                px = -4 + 2.6 * k
                for j in range(9):
                    py = 47.8 + 1.5 * j + 0.13 * max(0, px)
                    ovale(
                        px + 0.6 * j,
                        py,
                        0.66,
                        0.42,
                        alea.choice(("#E2A23E", "#7EA23E", "#C2622E", "#4E8E4E")),
                    )

    def rhin():
        alea = random.Random(1840)
        remplir(
            rect(-1, 59.8, 102, 24),
            degrade(0, 59, 0, 80, "#FFE6B8", "#9ED6E2", "#4EA2D8", "#2E72BE"),
        )
        vagues(60.4, 80, ("#FFFFFF", "#D2F2FF", "#2E6EB2"), alea, 210)
        for x, l, c in (
            (8.6, 5.0, "#A28A9E"),
            (48, 6.0, "#F2CE9A"),
            (80, 9.0, "#FFFFFF"),
        ):
            for _ in range(nombre(16)):
                py = alea.uniform(60.6, 72)
                px, d = x + alea.gauss(0, l * 0.5), alea.uniform(0.6, 2.4)
                ligne(px - d, py, px + d, py, rgba(c, 130), alea.uniform(0.2, 0.44))
        reflets(46, 60, 77, ("#FFFBE2", "#FFFFFF", "#FFE29A"), alea, 60, 1.2)

    def prairie():
        alea = random.Random(1812)
        contour = trace(
            (-2, 100),
            (-2, 76.0),
            (12, 73.6, 30, 75.8),
            (46, 77.8, 60, 76.0),
            (80, 73.4, 102, 75.4),
            (102, 100),
        )
        remplir(contour, degrade(0, 74, 0, 94, "#BEDC6E", "#7EBE5E", "#3E9252"))
        with decoupe(contour):
            remplir(
                trace(
                    (-2, 100),
                    (-2, 88),
                    (20, 84.6, 46, 87.6),
                    (74, 90.6, 102, 86.0),
                    (102, 100),
                ),
                rgba("#2E7E4A", 90),
            )
            herbes(
                420,
                (-1, 76, 101, 95),
                1.8,
                ("#D8EE8E", "#9ED26E", "#4EA25A", "#2E7E4E"),
                alea,
            )
            for _ in range(nombre(46)):  # feuilles tombées
                px, py = alea.uniform(0, 100), alea.uniform(79, 93)
                with repere(px, py, alea.uniform(0.5, 0.9), alea.uniform(0, 360)):
                    remplir(
                        trace((-1.1, 0), (0, -0.8, 1.1, 0), (0, 0.8, -1.1, 0)),
                        alea.choice(("#E8622E", "#FFB23E", "#C23E2E", "#FFD86E")),
                    )

    # 1.5 -- Les Musiciens de Brême --------------------------------------------

    def ane():
        gris, clair, sombre, creme = "#9E9AB8", "#D2CEE2", "#5E5A80", "#F6EEE6"
        # Pattes du fond et queue
        for x1, x2 in ((-8.4, -6.0), (3.6, 5.0)):
            remplir(
                trace(
                    (x1, -9.6),
                    (x1 + 3.6, -9.6),
                    (x2 + 1.5, -4.8),
                    (x2 + 1.5, 0),
                    (x2 - 0.9, 0),
                    (x2 - 0.8, -4.8),
                ),
                "#565278",
            )
            remplir(rect(x2 - 1.0, -1.1, 2.6, 1.1), "#2E2A48")
        trait(
            trace((-11.2, -14.6), (-14.0, -12.6, -13.4, -8.6), ferme=False), sombre, 0.7
        )
        remplir(
            trace(
                (-13.9, -9.4),
                (-12.7, -9.4),
                (-12.0, -6.4, -13.2, -4.4),
                (-14.6, -6.4, -13.9, -9.4),
            ),
            "#3A3658",
        )
        # Oreille du fond
        remplir(
            trace((12.0, -24.4), (8.8, -28.4, 9.6, -32.2), (12.4, -30.2, 13.6, -25.4)),
            sombre,
        )
        corps = trace(
            (-11.0, -15.0),
            (-9.6, -17.6, -5.6, -17.2),
            (0, -16.2, 5.0, -17.2),
            (8.6, -18.4, 10.2, -22.0),
            (11.4, -25.8, 14.0, -25.6),
            (16.6, -25.4, 18.4, -22.8),
            (19.4, -21.2, 21.2, -20.8),
            (23.2, -20.2, 23.0, -18.6),
            (22.8, -17.0, 21.0, -17.1),
            (19.2, -17.2, 17.4, -18.2),
            (18.6, -16.9, 20.2, -16.4),
            (21.4, -15.6, 20.6, -14.8),
            (18.8, -13.8, 16.8, -14.6),
            (15.0, -15.4, 14.0, -16.2),
            (12.4, -14.8, 12.0, -12.6),
            (11.4, -10.0, 10.0, -8.8),
            (9.6, -5.0),
            (9.8, -1.2),
            (10.2, 0),
            (7.0, 0),
            (7.0, -1.4),
            (6.8, -5.0),
            (6.0, -8.6),
            (0, -7.0, -5.2, -8.4),
            (-6.2, -5.8, -7.4, -4.8),
            (-7.2, -1.2),
            (-6.8, 0),
            (-10.0, 0),
            (-10.0, -1.4),
            (-10.4, -5.0, -11.6, -7.6),
            (-12.8, -11.6, -11.0, -15.0),
        )
        remplir(corps, degrade(0, -26, 0, 0, clair, gris, gris, "#7E7A9E"))
        with decoupe(corps):
            halo(21.6, -17.6, 5.6, 5.0, creme, 255)
            halo(21.6, -17.6, 4.4, 4.0, "#FFFFFF", 235)
            halo(1, -7.2, 8, 2.6, creme, 210)
            for x in (-10, 6.4):
                remplir(rect(x - 0.6, -1.3, 4.6, 1.4), "#2E2A48")
            alea = random.Random(1)
            for _ in range(nombre(70)):
                px, py = alea.uniform(-12, 12), alea.uniform(-20, -4)
                ligne(
                    px,
                    py,
                    px - 0.4,
                    py + 1.0,
                    rgba(alea.choice(("#FFFFFF", sombre)), 70),
                    0.18,
                )
            courbe(8.4, -9.4, 10.6, -13.0, 9.4, -17.6, rgba(sombre, 110), 0.4)
            courbe(-6.4, -8.8, -6.8, -12.0, -9.4, -13.6, rgba(sombre, 110), 0.4)
        # Crinière et oreille proche
        for k in range(9):
            t = k / 8
            px, py = 12.4 - 6.6 * t, -25.0 + 7.4 * t**0.8
            remplir(
                trace(
                    (px + 0.9, py - 0.1),
                    (px - 0.4, py - 1.6, px - 1.9, py - 0.8),
                    (px - 1.4, py + 0.7, px - 0.4, py + 1.5),
                ),
                ("#3A3658", "#4E4A70")[k % 2],
            )
        remplir(
            trace(
                (13.0, -24.6), (11.8, -30.4, 14.8, -34.2), (17.0, -30.4, 15.8, -24.8)
            ),
            degrade(12, 0, 16.6, 0, clair, gris, sombre),
        )
        remplir(
            trace(
                (13.8, -25.4), (13.2, -30.0, 14.8, -32.6), (16.0, -29.6, 15.0, -25.4)
            ),
            "#F2C2C2",
        )
        remplir(
            trace(
                (12.4, -24.8), (14.2, -26.6, 16.6, -24.8), (15.4, -23.4, 13.8, -23.8)
            ),
            "#4E4A70",
        )
        # Gueule qui brait
        remplir(
            trace(
                (17.0, -18.5),
                (19.2, -17.0, 21.6, -17.2),
                (21.2, -16.2, 20.2, -15.9),
                (18.2, -16.4, 17.0, -18.5),
            ),
            "#8E2A3E",
        )
        remplir(
            trace(
                (18.0, -17.4), (19.6, -17.0, 20.9, -16.3), (20.0, -15.8, 18.0, -17.4)
            ),
            "#FF8E9A",
        )
        for k in range(3):
            remplir(rect(19.5 + 0.62 * k, -17.3, 0.5, 0.62), "#FFFFFF")
        ovale(21.6, -19.3, 0.36, 0.5, sombre)
        ovale(15.9, -22.2, 1.3, 1.3, creme)
        ovale(16.1, -22.1, 0.84, 0.92, "#241A2E")
        ovale(16.4, -22.5, 0.32, 0.32, "#FFFFFF")
        courbe(14.4, -23.6, 15.6, -24.8, 17.0, -23.9, sombre, 0.34)
        # Tapis de selle à la clé de Brême
        tapis = trace(
            (-8.4, -17.4),
            (0, -15.9, 4.4, -17.0),
            (5.0, -12.6, 4.4, -9.4),
            (-1.6, -7.9, -7.8, -9.4),
            (-8.8, -13.0, -8.4, -17.4),
        )
        remplir(tapis, degrade(0, -17, 0, -8, "#FF5E4E", "#DE1E2E", "#A80E2E"))
        with decoupe(tapis):
            trait(tapis, "#FFCB4E", 1.3)
            trait(tapis, "#A80E2E", 0.3)
        for k in range(9):
            t = k / 8
            px, py = 4.4 - 12.2 * t, -9.5 + 4.6 * t * (1 - t)
            ligne(px, py, px, py + 1.1, "#FFCB4E", 0.34)
        with repere(-1.7, -12.8, 1, -38):
            anneau = QPainterPath()
            anneau.addEllipse(QPointF(-2.4, 0), 1.05, 1.05)
            trait(anneau, "#FFFFFF", 0.56)
            ligne(-1.4, 0, 3.4, 0, "#FFFFFF", 0.6)
            remplir(
                trace(
                    (1.9, 0),
                    (3.5, 0),
                    (3.5, 1.7),
                    (2.9, 1.7),
                    (2.9, 1.1),
                    (2.5, 1.1),
                    (2.5, 1.7),
                    (1.9, 1.7),
                ),
                "#FFFFFF",
            )

    def teckel():
        roux, clair, sombre = "#B2562A", "#EE9A56", "#6E2E22"
        for px in (-5.0, 5.0):
            remplir(
                trace((px - 1.0, -3.4), (px + 1.3, -3.4), (px + 1.2, 0), (px - 0.9, 0)),
                sombre,
            )
        remplir(
            ruban(
                lisser([(-7.4, -5.4), (-10.4, -6.2), (-12.6, -8.8)], 8),
                (0.8, 0.5, 0.14),
            ),
            degrade(-13, 0, -7, 0, roux, clair, roux),
        )
        corps = trace(
            (-8.2, -5.0),
            (-7.6, -7.2, -4.4, -6.9),
            (0, -6.3, 3.6, -6.9),
            (5.4, -7.6, 5.8, -9.8),
            (6.2, -12.8, 8.4, -12.8),
            (10.0, -12.8, 10.7, -11.8),
            (13.0, -11.8, 14.6, -11.8),
            (15.4, -11.4, 14.9, -10.6),
            (13.4, -10.2, 11.6, -9.6),
            (13.0, -9.2, 13.6, -8.8),
            (13.4, -8.0, 12.4, -8.0),
            (10.6, -7.9, 9.6, -8.2),
            (8.8, -6.2, 8.5, -4.2),
            (8.4, -1.6, 8.8, 0),
            (6.0, 0),
            (6.0, -1.6, 5.4, -2.4),
            (0, -1.6, -4.0, -2.4),
            (-4.4, -1.2, -4.2, 0),
            (-7.4, 0),
            (-7.0, -1.4, -8.0, -2.4),
            (-8.8, -3.8, -8.2, -5.0),
        )
        remplir(corps, degrade(0, -13, 0, 0, clair, roux, "#8E3E24", "#C2703E"))
        with decoupe(corps):
            halo(8.8, -5.4, 2.0, 2.6, "#FFC88E", 190)
            halo(13.0, -9.6, 3.0, 2.0, "#FFD2A2", 190)
            courbe(-4.6, -2.6, -4.0, -4.6, -6.0, -5.6, rgba(sombre, 150), 0.3)
            courbe(6.0, -2.4, 5.6, -4.2, 6.6, -5.4, rgba(sombre, 150), 0.3)
        for px in (-5.6, 7.7):
            ovale(px, -0.35, 1.7, 0.62, "#FFC88E")
            for d in (0.3, 0.9):
                ligne(px + d, -0.6, px + d + 0.1, 0.0, sombre, 0.14)
        remplir(
            trace((11.0, -9.6), (12.6, -10.0, 13.8, -10.3), (13.2, -9.0), (12.0, -9.0)),
            "#8E1E32",
        )
        remplir(
            trace((11.6, -9.5), (12.8, -9.6), (13.3, -8.9), (12.2, -8.8)), "#FF8E9A"
        )
        ovale(14.7, -11.5, 0.66, 0.58, "#241420")
        ovale(14.6, -11.7, 0.2, 0.14, "#FFFFFF")
        ovale(9.7, -11.4, 0.62, 0.66, "#241420")
        ovale(9.9, -11.6, 0.22, 0.22, "#FFFFFF")
        ovale(9.6, -12.5, 0.5, 0.26, "#FFC88E")
        remplir(
            trace(
                (7.6, -12.4),
                (5.2, -12.2, 4.8, -8.8),
                (4.8, -6.2, 6.6, -6.4),
                (8.4, -7.0, 8.6, -10.2),
            ),
            degrade(5, 0, 8.6, 0, "#8E3E24", sombre),
        )
        courbe(5.4, -9.4, 5.6, -11.4, 7.0, -11.9, rgba(clair, 200), 0.26)
        courbe(6.0, -6.3, 7.4, -5.2, 9.0, -6.6, "#2E9E5E", 0.8)
        ovale(8.0, -5.4, 0.55, 0.6, "#FFCB4E")

    def chat():
        nuit, clair, sombre, blanc = "#3E3A62", "#7E7AAE", "#1E1A36", "#FFFDF6"
        remplir(
            ruban(
                lisser(
                    [
                        (-4.8, -4.6),
                        (-7.8, -5.4),
                        (-8.4, -8.6),
                        (-6.8, -11.0),
                        (-7.8, -13.2),
                    ],
                    8,
                ),
                (0.8, 0.8, 0.72, 0.62, 0.2),
            ),
            degrade(-9, 0, -5, 0, clair, nuit, sombre),
        )
        for px in (-3.0, 3.0):
            remplir(
                trace((px - 0.8, -4), (px + 1.2, -4), (px + 1.0, 0), (px - 0.8, 0)),
                sombre,
            )
        corps = trace(
            (-5.8, -4.2),
            (-5.4, -7.6, -2.2, -7.8),
            (0.6, -7.8, 2.6, -7.8),
            (3.4, -9.0, 3.3, -10.2),
            (2.8, -12.2, 3.2, -14.0),
            (4.4, -13.4, 5.2, -12.7),
            (6.2, -12.8, 6.9, -12.6),
            (7.8, -13.2, 8.7, -13.6),
            (9.0, -12.0, 8.7, -10.6),
            (9.6, -9.6, 9.0, -8.6),
            (8.4, -7.0, 6.6, -6.8),
            (6.2, -4.6, 5.2, -3.2),
            (5.0, -1.2, 5.3, 0),
            (3.4, 0),
            (3.5, -1.4, 3.0, -2.8),
            (0, -2.4, -2.4, -2.8),
            (-2.8, -1.2, -2.6, 0),
            (-4.9, 0),
            (-4.7, -1.2, -5.4, -2.0),
            (-6.2, -3.0, -5.8, -4.2),
        )
        remplir(corps, degrade(0, -14, 0, 0, clair, nuit, nuit, sombre))
        with decoupe(corps):
            remplir(
                trace(
                    (5.0, -7.4),
                    (6.8, -7.6, 7.2, -6.0),
                    (6.4, -3.6, 4.8, -2.8),
                    (4.0, -5.0, 5.0, -7.4),
                ),
                blanc,
            )
            for px in (-3.8, 4.4):
                ovale(px, 0.0, 1.5, 0.9, blanc)
            ovale(8.0, -8.4, 1.7, 1.5, blanc)
        for a, b, c in (
            ((3.6, -13.0), (4.6, -12.4), (3.8, -11.6)),
            ((8.3, -12.8), (7.6, -12.3), (8.4, -11.6)),
        ):
            remplir(trace(a, b, c), "#F2A2AE")
        for px in (5.2, 7.7):
            ovale(px, -10.5, 0.74, 0.78, "#C2F25E")
            ovale(px + 0.12, -10.5, 0.3, 0.62, "#16122A")
            ovale(px + 0.3, -10.8, 0.18, 0.18, "#FFFFFF")
        ovale(8.0, -9.3, 0.36, 0.26, "#F27E92")
        ovale(7.9, -8.1, 0.62, 0.74, "#8E1E32")
        ovale(7.9, -7.8, 0.4, 0.34, "#FF8E9A")
        for d in (-0.35, 0.1, 0.55):
            ligne(8.8, -8.9 + 0.5 * d, 11.0, -9.2 + 1.5 * d, rgba("#FFFFFF", 220), 0.12)
            ligne(6.6, -8.9 + 0.5 * d, 4.4, -9.0 + 1.5 * d, rgba("#FFFFFF", 220), 0.12)

    def coq():
        or_, feu, rouge = "#FFC23E", "#F2722E", "#E21E2E"
        for px in (-0.4, 1.6):
            ligne(px, -3.4, px + 0.2, -0.3, "#FFB22E", 0.5)
            for d in (-0.9, 0.2, 1.1):
                ligne(px + 0.2, -0.4, px + 0.2 + d, 0, "#FFB22E", 0.36)
        # Panache
        for k, (dx, dy, c, c2) in enumerate(
            (
                (-9.4, -4.0, "#1E5E8E", "#4EB2D2"),
                (-10.6, -6.8, "#1E7E6E", "#5EDCAE"),
                (-10.6, -9.8, "#2E4EA2", "#6E9EF2"),
                (-9.2, -12.4, "#1E7E6E", "#5EDCAE"),
                (-7.0, -14.2, "#1E5E8E", "#4EB2D2"),
                (-4.6, -14.4, "#2E9E7E", "#8EF2C2"),
            )
        ):
            axe = lisser(
                [
                    (-2.2, -5.4),
                    (-3.6 + 0.2 * k, -9.6 - 0.9 * k),
                    (0.62 * dx - 0.6, dy - 2.6 + 0.2 * k),
                    (dx, dy + 1.4),
                ],
                8,
            )
            plume_ = ruban(axe, (0.7, 1.15, 1.1, 0.16))
            remplir(plume_, degrade(dx, dy, -2, -6, c2, c))
            trait(trace(*axe[2:-2], ferme=False), rgba("#D8FFF2", 160), 0.16)
        # Corps, puis camail doré
        remplir(
            trace(
                (-4.0, -6.4),
                (-3.6, -3.0, 0.6, -2.7),
                (4.4, -2.8, 4.9, -6.6),
                (4.6, -9.6),
                (0, -9.4),
                (-2.0, -8.0, -4.0, -6.4),
            ),
            degrade(0, -10, 0, -2.6, "#C2402E", "#8E1E3E", "#3E1E4E"),
        )
        remplir(
            trace(
                (-3.4, -7.4),
                (0.6, -8.6, 2.4, -6.6),
                (1.4, -4.0, -1.8, -4.2),
                (-3.0, -4.8, -4.6, -4.6),
            ),
            degrade(-4, -8, 2, -4, "#5EDCAE", "#1E7E8E", "#1E4E8E"),
        )
        for k in range(4):
            courbe(
                -3.4 + 1.2 * k,
                -4.9,
                -2.2 + 1.2 * k,
                -5.8,
                -1.8 + 1.2 * k,
                -7.2,
                rgba("#D8FFF2", 170),
                0.18,
            )
        remplir(
            trace(
                (-2.6, -7.6),
                (0.2, -9.6, 1.0, -13.2),
                (1.6, -15.6, 3.6, -15.4),
                (5.2, -15.0, 5.0, -13.0),
                (4.8, -10.6, 5.6, -7.4),
                (4.4, -8.0),
                (3.6, -6.4),
                (2.6, -7.8),
                (1.2, -6.4),
                (0.4, -7.8),
                (-1.2, -6.6),
                (-1.2, -7.8),
            ),
            degrade(0, -15.6, 0, -6.4, "#FFE28E", or_, feu),
        )
        for k in range(5):
            courbe(
                2.0 + 0.5 * k,
                -13.4,
                1.4 + 0.7 * k,
                -10.6,
                0.0 + 1.1 * k,
                -8.0,
                rgba("#C2502E", 150),
                0.18,
            )
        # Crête, caroncule et bec ouvert
        remplir(
            trace(
                (1.2, -14.6),
                (0.4, -16.6, 1.5, -16.6),
                (1.4, -18.2, 2.6, -17.4),
                (3.0, -19.2, 4.0, -17.5),
                (5.0, -18.4, 5.0, -16.6),
                (5.6, -15.8, 4.6, -14.8),
                (2.8, -15.8, 1.2, -14.6),
            ),
            degrade(0, -19, 0, -14.6, "#FF6E5E", rouge),
        )
        remplir(
            trace((4.8, -14.6), (7.0, -15.6), (7.8, -15.4), (5.4, -13.5)), "#FFD23E"
        )
        remplir(
            trace((4.9, -13.6), (5.4, -13.5), (7.0, -12.7), (4.8, -12.6)), "#E89A1E"
        )
        ovale(5.0, -11.6, 0.6, 1.15, rouge)
        ovale(4.1, -11.9, 0.5, 0.9, "#FF5E4E")
        ovale(3.8, -14.0, 1.0, 0.86, "#FF6E5E")
        ovale(3.9, -14.1, 0.56, 0.58, "#FFFFFF")
        ovale(4.0, -14.1, 0.34, 0.38, "#1E1428")

    def musiciens(x, y, e):
        with repere(x, y, e):
            halo(0, 0.2, 14, 1.4, "#1E4E3E", 220)
            ane()
            with repere(-2.0, -16.6, 1):
                teckel()
            with repere(-2.4, -23.2, 1):
                chat()
            with repere(-2.6, -30.7, 1):
                coq()

    def note(x, y, r, c, double=False):
        """Note de musique, simple ou croches liées."""
        for px in (x, x + 2.6 * r) if double else (x,):
            with repere(px, y, r, -18):
                ovale(0, 0, 1.0, 0.74, c)
            ligne(px + 0.86 * r, y - 0.2 * r, px + 0.86 * r, y - 4.0 * r, c, 0.34 * r)
        if double:
            ligne(x + 0.86 * r, y - 3.8 * r, x + 3.46 * r, y - 3.8 * r, c, 0.8 * r)
        else:
            trait(
                trace(
                    (x + 0.86 * r, y - 3.9 * r),
                    (x + 1.3 * r, y - 3.0 * r, x + 2.4 * r, y - 2.9 * r),
                    (x + 2.5 * r, y - 2.2 * r, x + 2.0 * r, y - 1.6 * r),
                    ferme=False,
                ),
                c,
                0.42 * r,
            )

    LETTRES = {
        "B": (
            (0, 0),
            (0.7, 0),
            (0.95, 0.24),
            (0.7, 0.48),
            (0, 0.48),
            (0.75, 0.48),
            (1, 0.74),
            (0.75, 1),
            (0, 1),
            (0, 0),
        ),
        "E": ((1, 0), (0, 0), (0, 0.5), (0.8, 0.5), (0, 0.5), (0, 1), (1, 1)),
        "M": ((0, 1), (0, 0), (0.5, 0.6), (1, 0), (1, 1)),
        "N": ((0, 1), (0, 0), (1, 1), (1, 0)),
        "R": (
            (0, 1),
            (0, 0),
            (0.7, 0),
            (1, 0.25),
            (0.7, 0.5),
            (0, 0.5),
            (0.5, 0.5),
            (1, 1),
        ),
    }

    def poteau(x, y, e):
        """Panneau vers Brême, à l'opposé de leur marche."""
        with repere(x, y, e):
            halo(0, 0.2, 3.4, 0.6, "#1E4E3E", 210)
            remplir(
                rect(-0.7, -14.0, 1.4, 14.2),
                degrade(-0.7, 0, 0.7, 0, "#D89A62", "#9E6240", "#5E3230"),
            )
            remplir(trace((-0.9, -14.0), (0, -15.2), (0.9, -14.0)), "#C2804E")
            planche = trace(
                (-8.6, -10.2), (-6.4, -12.9), (6.8, -12.7), (6.6, -7.7), (-6.4, -7.5)
            )
            remplir(planche, degrade(0, -13, 0, -7.5, "#FFDCA2", "#E8AE6E", "#B2724A"))
            trait(planche, "#7E4632", 0.3)
            with decoupe(planche):
                for k in range(4):
                    courbe(
                        -8,
                        -12.0 + 1.2 * k,
                        -1,
                        -12.6 + 1.3 * k,
                        7,
                        -11.8 + 1.2 * k,
                        rgba("#A2623E", 110),
                        0.18,
                    )
            for k, lettre in enumerate("BREMEN"):
                trait(
                    trace(
                        *[
                            (-5.9 + 2.02 * k + 1.3 * a, -11.5 + 2.7 * b)
                            for a, b in LETTRES[lettre]
                        ],
                        ferme=False
                    ),
                    "#5E2A2E",
                    0.46,
                )

    # 1.6 -- Horloge à coucou grande comme une maison --------------------------

    def feuille_sculptee(x, y, angle, l):
        """Feuille de vigne taillée dans le bois."""
        with repere(x, y, l, angle):
            contour = trace(
                (-0.1, 0),
                (0.05, -0.34, 0.3, -0.24),
                (0.38, -0.52, 0.6, -0.34),
                (0.76, -0.4, 1.0, 0),
                (0.76, 0.4, 0.6, 0.34),
                (0.38, 0.52, 0.3, 0.24),
                (0.05, 0.34, -0.1, 0),
            )
            remplir(contour, degrade(0, -0.4, 0, 0.4, "#D8925A", "#A25E3A", "#6E3A2E"))
            ligne(0, 0, 0.86, 0, "#5E2E28", 0.06)
            for s in (-1, 1):
                ligne(0.3, 0, 0.55, 0.26 * s, "#5E2E28", 0.045)

    def pomme_de_pin(x, y1, y2, e):
        for k in range(int((y2 - y1) / 0.7)):
            ovale(x, y1 + 0.7 * k, 0.17, 0.3, "#FFD86E")
        with repere(x, y2, e):
            remplir(
                trace((-0.9, 0), (-1.5, 2.0, 0, 5.0), (1.5, 2.0, 0.9, 0)),
                degrade(-1.3, 0, 1.3, 0, "#C2824E", "#7E4632", "#4E2628"),
            )
            for j in range(4):
                for s in (-0.55, 0.1, 0.7):
                    ovale(
                        (s - 0.08 * (j % 2)) * (1 - 0.18 * j),
                        0.6 + 1.0 * j,
                        0.34,
                        0.28,
                        "#E8AE72",
                    )

    def coucou(x, y, e):
        """L'oiseau sort en criant, tourné vers la gauche."""
        with repere(x, y, e):
            remplir(rect(-4.6, 1.5, 6.6, 0.7), "#6E3A2E")
            remplir(trace((1.8, 0.6), (4.4, 1.4), (4.2, 0.2), (1.8, -1.0)), "#3E5E9E")
            corps = trace(
                (2.6, 0.6),
                (1.6, -2.4, -1.4, -2.6),
                (-2.2, -4.6, -4.0, -4.6),
                (-5.8, -4.4, -5.6, -2.6),
                (-5.0, 0.6, -2.0, 1.6),
                (0.8, 2.0, 2.6, 0.6),
            )
            remplir(corps, degrade(0, -4.6, 0, 1.6, "#8EB6F2", "#4E7ECE", "#EAF2FF"))
            with decoupe(corps):
                for k in range(4):
                    courbe(
                        -5.0 + 1.0 * k,
                        -0.4 + 0.5 * k,
                        -3.4 + 1.0 * k,
                        0.8 + 0.3 * k,
                        -1.8 + 1.1 * k,
                        0.4 + 0.2 * k,
                        "#4E6EB2",
                        0.24,
                    )
            remplir(
                trace(
                    (-1.6, -1.8),
                    (1.2, -2.2, 3.2, 0.4),
                    (0.8, 0.9, -0.8, 0.2),
                    (-1.8, -0.6, -1.6, -1.8),
                ),
                degrade(-2, -2, 3, 0, "#5E8EDA", "#2E4E92"),
            )
            remplir(trace((-5.4, -3.6), (-8.2, -4.4), (-5.6, -2.8)), "#FFD23E")
            remplir(trace((-5.5, -2.9), (-7.6, -2.0), (-5.4, -2.0)), "#F2A21E")
            ovale(-4.3, -3.5, 0.62, 0.62, "#FFFFFF")
            ovale(-4.45, -3.5, 0.36, 0.4, "#1E1A32")

    def horloge(x, y, e):
        bois, clair, sombre = "#8E4E32", "#D8925A", "#5A2C2A"
        alea = random.Random(1994)
        with repere(x, y, e):
            halo(0, 0.2, 14, 1.4, "#1E4E3E", 220)
            # Façade à colombages
            mur = trace((-9, 0), (-9, -21), (0, -33), (9, -21), (9, 0))
            remplir(mur, degrade(-9, 0, 9, 0, "#FFFDF0", "#FFF0D8", "#E2C2AE"))
            with decoupe(mur):
                for px in (-8.6, 8.6):
                    ligne(px, 0, px, -22, bois, 1.0)
                for yy in (-21.4, -9.0):
                    ligne(-9, yy, 9, yy, bois, 0.9)
                for s in (-1, 1):
                    ligne(8.4 * s, -9.4, 4.4 * s, -21, bois, 0.6)
                    ligne(8.4 * s, -21, 5.8 * s, -9.4, bois, 0.6)
                    ligne(3.4 * s, -21.6, 3.4 * s, -30, bois, 0.6)
                ligne(-9, -0.5, 9, -0.5, "#B2A2AA", 1.4)
            # Rez-de-chaussée : porte et fenêtres fleuries
            remplir(
                trace(
                    (-1.7, 0),
                    (-1.7, -4.4),
                    (-1.5, -6.2, 0, -6.2),
                    (1.5, -6.2, 1.7, -4.4),
                    (1.7, 0),
                ),
                degrade(-1.7, 0, 1.7, 0, clair, bois),
            )
            ligne(0, -6.0, 0, 0, sombre, 0.2)
            for s in (-1, 1):
                remplir(
                    trace(
                        (0.8 * s, -3.2),
                        (0.3 * s, -4.0, 0.8 * s, -4.4),
                        (1.3 * s, -4.0, 0.8 * s, -3.2),
                    ),
                    "#FFE28E",
                )
                remplir(rect(6.2 * s - 1.4, -6.8, 2.8, 3.4), "#FFFFFF")
                remplir(rect(6.2 * s - 1.1, -6.5, 2.2, 2.9), "#8EC6EE")
                ligne(6.2 * s, -6.6, 6.2 * s, -3.5, "#FFFFFF", 0.26)
                ligne(6.2 * s - 1.2, -5.2, 6.2 * s + 1.2, -5.2, "#FFFFFF", 0.26)
                for _ in range(16):
                    ovale(
                        6.2 * s + alea.uniform(-1.8, 1.8),
                        -3.0 + alea.uniform(-0.6, 0.7),
                        0.44,
                        0.4,
                        alea.choice(("#E21E3E", "#FF5E5E", "#4E9E4E", "#C2122E")),
                    )
            # Lucarne du coucou
            remplir(
                trace(
                    (-2.4, -23.2), (-2.4, -26.6), (0, -29.2), (2.4, -26.6), (2.4, -23.2)
                ),
                "#3A1E2A",
            )
            for s in (-1, 1):
                remplir(
                    trace(
                        (2.4 * s, -23.2),
                        (2.4 * s, -26.6),
                        (4.4 * s, -27.0),
                        (4.4 * s, -22.7),
                    ),
                    degrade(2.4 * s, 0, 4.4 * s, 0, clair, bois),
                )
            # Cadran
            ovale(0, -15.2, 6.5, 6.5, sombre)
            ovale(0, -15.2, 6.0, 6.0, radial(-1.5, -17, 9, clair, bois, "#6E3A2E"))
            ovale(0, -15.2, 3.4, 3.4, "#6E3A2E")
            for k in range(12):
                with repere(0, -15.2, 1, 30 * k):
                    for d in ((-0.34, 0.34) if k % 3 else (-0.5, 0, 0.5)):
                        ligne(d, -5.4, d * 0.8, -3.9, "#FFF6DC", 0.34)
            for k in range(8):
                feuille_sculptee(0, -15.2, 45 * k + 22, 2.9)
            for a, l, w in ((-52, 3.6, 0.9), (38, 5.2, 0.8)):
                with repere(0, -15.2, 1, a):
                    remplir(
                        trace(
                            (0, -0.24),
                            (0.55 * l, -0.24),
                            (0.7 * l, -w, l, 0),
                            (0.7 * l, w, 0.55 * l, 0.24),
                            (0, 0.24),
                        ),
                        "#FFFDEE",
                    )
            ovale(0, -15.2, 0.7, 0.7, "#FFFDEE")
            # Toit sculpté, bordé de feuilles
            for s in (-1, 1):
                pan = trace(
                    (0, -36.4), (12.8 * s, -19.6), (11.4 * s, -17.2), (0, -32.4)
                )
                remplir(pan, degrade(0, -36, 12 * s, -18, "#B2683E", bois, sombre))
                ligne(0, -36.0, 12.6 * s, -19.6, clair, 0.44)
                for k in range(7):
                    t = (k + 0.7) / 7.2
                    feuille_sculptee(
                        12.0 * s * t,
                        -33.6 + 15.2 * t,
                        (52 if s > 0 else 128) - 44 * s * (1 if k % 2 else -0.2),
                        3.1,
                    )
            for a, l in ((-90, 4.6), (-140, 4.4), (-40, 4.4), (-170, 3.8), (-10, 3.8)):
                feuille_sculptee(0, -35.2, a, l)
            ovale(0, -35.2, 0.9, 0.9, "#E8AE72")
            # Poids et balancier
            for px, yy in ((-3.6, -5.4), (3.6, -7.0)):
                pomme_de_pin(px, -8.9, yy, 0.9)
            coucou(-1.4, -25.2, 1.12)

    # 1.7 -- Serveuse en dirndl ------------------------------------------------

    def bretzel(x, y, r, sel=True):
        axe = lisser(
            [
                (0.66, 0.62),
                (0.16, 0.1),
                (-0.12, -0.22),
                (-0.52, -0.62),
                (-0.98, -0.34),
                (-0.84, 0.32),
                (-0.44, 0.76),
                (0, 0.88),
                (0.44, 0.76),
                (0.84, 0.32),
                (0.98, -0.34),
                (0.52, -0.62),
                (0.12, -0.22),
                (-0.16, 0.1),
                (-0.66, 0.62),
            ],
            6,
        )
        points = [(x + r * a, y + r * b) for a, b in axe]
        for c, ep, d in (
            ("#7E3E22", 0.38, 0.05),
            ("#D8843E", 0.31, 0),
            ("#FFC27A", 0.1, -0.07),
        ):
            trait(trace(*[(a, b + d * r) for a, b in points], ferme=False), c, ep * r)
        if sel:
            for k in range(5, len(points) - 5, 7):
                ovale(points[k][0], points[k][1], 0.05 * r, 0.05 * r, "#FFFFFF")

    def chope(x, y, e):
        with repere(x, y, e):
            trait(
                trace(
                    (1.7, -4.2),
                    (3.5, -4.4, 3.4, -2.6),
                    (3.3, -1.0, 1.7, -1.1),
                    ferme=False,
                ),
                "#E2F2FF",
                0.62,
            )
            verre = trace((-1.9, -5.4), (1.9, -5.4), (1.8, 0), (-1.8, 0))
            remplir(verre, degrade(-1.9, 0, 1.9, 0, "#FFE27E", "#FFB62E", "#D8781E"))
            with decoupe(verre):
                for j in range(3):
                    for k in range(3):
                        ovale(
                            -1.15 + 1.15 * k,
                            -0.8 - 1.4 * j,
                            0.42,
                            0.56,
                            rgba("#FFF6C2", 170),
                        )
            trait(verre, rgba("#FFFFFF", 200), 0.24)
            for px, py, r in (
                (-1.4, -5.6, 1.0),
                (0, -6.0, 1.2),
                (1.3, -5.6, 1.0),
                (-0.6, -6.6, 0.9),
                (0.8, -6.5, 0.8),
                (-1.7, -4.8, 0.55),
            ):
                ovale(px, py, r, 0.84 * r, "#FFFFFF")
            ovale(-0.4, -6.4, 0.7, 0.4, "#FFF6E2")

    def serveuse(x, y, e):
        peau, ombre, bleu, nuit, blanc = (
            "#FFD8B8",
            "#E8A27E",
            "#2E72D2",
            "#1A3E92",
            "#FFFFFF",
        )
        with repere(x, y, e):
            halo(0, 0.3, 9, 1.2, "#1E4E3E", 220)
            for s in (-1, 1):
                remplir(
                    rect(1.9 * s - 1.05, -7.6, 2.1, 6.9),
                    degrade(1.9 * s - 1.05, 0, 1.9 * s + 1.05, 0, blanc, "#DCE2F4"),
                )
                for k in range(3):
                    courbe(
                        1.9 * s - 1.0,
                        -5.6 + 1.4 * k,
                        1.9 * s,
                        -5.2 + 1.4 * k,
                        1.9 * s + 1.0,
                        -5.6 + 1.4 * k,
                        "#C2CCE8",
                        0.18,
                    )
                remplir(
                    trace(
                        (1.0 * s, -1.3),
                        (3.0 * s, -1.3),
                        (4.6 * s, -0.8, 4.4 * s, 0.2),
                        (0.8 * s, 0.2),
                    ),
                    "#2A2036",
                )
                ovale(2.6 * s, -0.8, 0.44, 0.36, "#E2E6F2")
            # Jupe et tablier
            jupe = trace(
                (-3.2, -18.0),
                (3.2, -18.0),
                (6.4, -13.6, 7.8, -6.8),
                (4, -5.2, 0, -5.2),
                (-4, -5.2, -7.8, -6.8),
                (-6.4, -13.6, -3.2, -18.0),
            )
            remplir(jupe, degrade(-7.6, 0, 7.6, 0, "#6EB2FF", bleu, bleu, nuit))
            with decoupe(jupe):
                for k in range(-4, 5):
                    courbe(
                        0.7 * k, -18, 1.3 * k, -12, 1.95 * k, -5, rgba(nuit, 150), 0.26
                    )
                courbe(-8, -8.0, 0, -6.0, 8, -8.0, "#FFFFFF", 0.4)
                for k in range(9):
                    corolle(
                        -6.8 + 1.7 * k,
                        -7.7 + 0.9 * math.sin(math.pi * k / 8) + 1.1,
                        0.6,
                        6,
                        0,
                        "#FFFFFF",
                        "#FFE28E",
                        0.36,
                    )
            tablier = trace(
                (-2.6, -18.0),
                (2.6, -18.0),
                (4.0, -13, 4.5, -7.6),
                (0, -6.2, -4.5, -7.6),
                (-4.0, -13, -2.6, -18.0),
            )
            remplir(tablier, degrade(-4, 0, 4, 0, "#FFC2D2", "#F27E9E", "#D2527E"))
            with decoupe(tablier):
                for k in range(-3, 4):
                    courbe(
                        0.66 * k,
                        -18,
                        1.0 * k,
                        -12,
                        1.3 * k,
                        -6,
                        rgba("#FFFFFF", 150),
                        0.24,
                    )
                courbe(-5, -8.6, 0, -7.2, 5, -8.6, "#FFFFFF", 0.5)
            # Bras levé au bretzel, bras aux chopes
            for axe, l in (
                ([(-3.4, -24.0), (-6.6, -23.2), (-8.6, -27.6)], (1.15, 1.0, 0.75)),
                ([(3.4, -24.0), (6.0, -20.0), (9.2, -20.8)], (1.15, 1.0, 0.75)),
            ):
                bras = ruban(lisser(axe, 10), l)
                bras.addEllipse(QPointF(*axe[1]), 0.95, 0.95)
                bras.setFillRule(Qt.FillRule.WindingFill)
                remplir(bras, degrade(0, -28, 0, -19, "#FFE6CE", peau, ombre))
            # Corsage lacé
            remplir(
                trace(
                    (-3.9, -24.4),
                    (-2.6, -26.4, 0, -26.4),
                    (2.6, -26.4, 3.9, -24.4),
                    (3.6, -21),
                    (-3.6, -21),
                ),
                blanc,
            )
            corsage = trace(
                (-3.2, -17.8),
                (-3.0, -20, -3.9, -22.6),
                (-3.8, -24.4, -3.0, -25.6),
                (-1.9, -25.8),
                (-1.8, -23.6, 0, -23.4),
                (1.8, -23.6, 1.9, -25.8),
                (3.0, -25.6),
                (3.8, -24.4, 3.9, -22.6),
                (3.0, -20, 3.2, -17.8),
                (0, -17.2, -3.2, -17.8),
            )
            remplir(corsage, degrade(-4, 0, 4, 0, "#4E9E72", "#1E6E52", "#124E42"))
            for k in range(4):
                yy = -22.4 + 1.15 * k
                ligne(-0.95, yy, 0.95, yy + 0.8, "#FFE28E", 0.24)
                ligne(0.95, yy, -0.95, yy + 0.8, "#FFE28E", 0.24)
                for s in (-1, 1):
                    ovale(1.0 * s, yy, 0.22, 0.22, "#FFFFFF")
            for s in (-1, 1):  # manches ballon
                ovale(
                    3.9 * s,
                    -24.0,
                    1.95,
                    1.75,
                    degrade(0, -26, 0, -22, blanc, "#D2DAF2"),
                )
                courbe(2.6 * s, -23.0, 3.9 * s, -22.0, 5.4 * s, -23.2, "#F27E9E", 0.34)
                for d in (-0.6, 0.4):
                    ligne(
                        (3.9 + d) * s, -25.2, (3.9 + 1.2 * d) * s, -22.8, "#C2CCE8", 0.2
                    )
            remplir(
                trace((-3.3, -18.4), (3.3, -18.4), (3.4, -17.4), (-3.4, -17.4)),
                "#D2527E",
            )
            for s in (-1, 1):
                remplir(
                    trace((1.6, -17.9), (1.6 + 1.5 * s, -19.2), (1.6 + 1.7 * s, -17.0)),
                    "#FF9EB8",
                )
                ligne(1.6, -17.8, 1.6 + 0.7 * s, -14.4, "#FF9EB8", 0.6)
            # Tête, couronne de nattes
            remplir(
                trace(
                    (-1.1, -28.4), (1.1, -28.4), (1.3, -25.8), (0, -24.8, -1.3, -25.8)
                ),
                ombre,
            )
            courbe(-1.5, -25.9, 0, -24.7, 1.5, -25.9, "#2A2036", 0.34)
            ovale(0, -25.0, 0.34, 0.42, "#E21E3E")
            ovale(0, -31.0, 3.4, 3.5, "#7E4228")
            visage = trace(
                (-2.7, -31.4),
                (-2.7, -33.4, 0, -33.6),
                (2.7, -33.4, 2.7, -31.4),
                (2.7, -28.8, 1.3, -27.7),
                (0, -27.0, -1.3, -27.7),
                (-2.7, -28.8, -2.7, -31.4),
            )
            remplir(visage, degrade(-2.7, 0, 2.7, 0, "#FFE8D2", peau, "#F2BC96"))
            remplir(
                trace(
                    (-2.9, -30.8),
                    (-3.0, -34.2, 0, -34.0),
                    (3.0, -34.2, 2.9, -30.8),
                    (2.2, -32.6, 0, -32.9),
                    (-2.2, -32.6, -2.9, -30.8),
                ),
                "#8E4E2E",
            )
            for k in range(11):
                t = math.pi * (0.04 + 0.92 * k / 10)
                px, py = -3.3 * math.cos(t), -32.2 - 2.4 * math.sin(t)
                ovale(px, py, 1.0, 0.82, "#6E3622")
                ovale(px - 0.15, py - 0.12, 0.78, 0.58, "#B26A3E")
            for px, py in ((-2.2, -34.0), (0, -34.9), (2.2, -34.0)):
                corolle(px, py, 0.95, 8, 0, "#FFFFFF", "#F2F2E2", 0.32)
                ovale(px, py, 0.3, 0.3, "#FFD23E")
            for s in (-1, 1):
                ovale(1.15 * s, -30.7, 0.42, 0.52, "#2A3A6E")
                ovale(1.15 * s + 0.12, -30.9, 0.15, 0.15, "#FFFFFF")
                courbe(0.6 * s, -31.9, 1.2 * s, -32.2, 1.8 * s, -31.7, "#7E4228", 0.22)
                ovale(1.75 * s, -29.5, 0.62, 0.42, rgba("#FF7E8E", 130))
            courbe(-0.25, -29.8, 0, -29.6, 0.3, -29.8, ombre, 0.24)
            remplir(
                trace(
                    (-1.1, -29.0),
                    (0, -28.7, 1.1, -29.0),
                    (0.6, -27.9, 0, -27.9),
                    (-0.6, -27.9, -1.1, -29.0),
                ),
                "#C22E4E",
            )
            remplir(
                trace(
                    (-0.8, -28.85), (0, -28.65, 0.8, -28.85), (0, -28.4, -0.8, -28.85)
                ),
                "#FFFFFF",
            )
            bretzel(-9.4, -30.6, 4.0)
            ovale(-8.8, -28.0, 1.0, 1.0, peau)
            for k in range(3):
                ligne(-9.4 + 0.5 * k, -28.5, -9.3 + 0.5 * k, -27.8, ombre, 0.2)
            chope(11.6, -18.0, 1.05)
            chope(8.4, -17.4, 1.12)
            ovale(10.4, -20.2, 1.15, 1.05, peau)
            for k in range(3):
                ligne(10.0, -20.8 + 0.5 * k, 10.9, -20.7 + 0.5 * k, ombre, 0.2)

    # 1.8 -- Premier plan ------------------------------------------------------

    def amanite(x, y, h, r):
        remplir(
            trace(
                (x - 0.3 * r, y),
                (x - 0.22 * r, y - 0.6 * h, x - 0.26 * r, y - h),
                (x + 0.26 * r, y - h),
                (x + 0.22 * r, y - 0.6 * h, x + 0.36 * r, y),
            ),
            degrade(x - 0.3 * r, 0, x + 0.3 * r, 0, "#FFFFFF", "#F6EAD8", "#CEB6AE"),
        )
        ovale(x, y - 0.72 * h, 0.44 * r, 0.14 * r, "#FFF6E6")
        chapeau = trace(
            (x - r, y - h),
            (x - 0.95 * r, y - h - 1.1 * r, x, y - h - 1.1 * r),
            (x + 0.95 * r, y - h - 1.1 * r, x + r, y - h),
            (x, y - h + 0.34 * r, x - r, y - h),
        )
        remplir(
            chapeau,
            degrade(x - r, y - h - r, x + r, y - h, "#FF7E5E", "#E21E2E", "#A00E2E"),
        )
        for dx, dy, q in (
            (-0.5, -0.36, 0.15),
            (0.0, -0.78, 0.13),
            (0.1, -0.3, 0.18),
            (0.56, -0.44, 0.14),
            (-0.28, -0.72, 0.09),
            (0.72, -0.12, 0.1),
            (-0.76, -0.1, 0.09),
        ):
            ovale(x + dx * r, y - h + dy * r, q * r, 0.8 * q * r, "#FFFFFF")

    def sous_bois():
        for x, y, h, r in (
            (43.0, 93.0, 3.0, 2.6),
            (39.4, 93.4, 1.8, 1.7),
            (54.6, 93.2, 2.0, 1.8),
            (72.6, 93.2, 3.0, 2.5),
            (75.8, 93.6, 1.7, 1.6),
            (4.4, 93.0, 3.4, 2.9),
            (8.6, 93.6, 2.0, 1.9),
        ):
            amanite(x, y, h, r)

    def coeur(x, y, r):
        return trace(
            (x, y + 0.95 * r),
            (
                x - 0.5 * r,
                y + 0.55 * r,
                x - 1.05 * r,
                y + 0.1 * r,
                x - 1.0 * r,
                y - 0.36 * r,
            ),
            (x - 0.92 * r, y - 0.95 * r, x - 0.2 * r, y - 0.95 * r, x, y - 0.42 * r),
            (
                x + 0.2 * r,
                y - 0.95 * r,
                x + 0.92 * r,
                y - 0.95 * r,
                x + 1.0 * r,
                y - 0.36 * r,
            ),
            (x + 1.05 * r, y + 0.1 * r, x + 0.5 * r, y + 0.55 * r, x, y + 0.95 * r),
        )

    def frise():
        """Cœurs de pain d'épices et bretzels sur losanges bavarois."""
        remplir(rect(-1, 93.2, 102, 8), "#FFFFFF")
        with decoupe(rect(-1, 93.8, 102, 8)):
            for j in range(3):
                for k in range(42):
                    x, y = 2.5 * k, 93.6 + 3.5 * j
                    remplir(
                        trace(
                            (x, y - 1.75), (x + 1.25, y), (x, y + 1.75), (x - 1.25, y)
                        ),
                        "#3E9EE2",
                    )
        for k in range(9):
            x = 6.0 + 11.0 * k
            if k % 2:
                bretzel(x, 96.9, 2.9)
                continue
            remplir(coeur(x, 97.1, 3.2), "#5E2A22")
            remplir(
                coeur(x, 97.0, 3.0),
                degrade(x - 3, 94, x + 3, 100, "#D28A4E", "#9E5630", "#7E3E28"),
            )
            trait(coeur(x, 97.0, 2.45), "#FFFFFF", 0.34)
            glace = ("#FF5E7E", "#FFD23E", "#5ECE8E")[k // 2 % 3]
            corolle(x, 96.7, 1.15, 6, 0, glace, "#FFFFFF", 0.6)
            for s in (-1, 1):
                ovale(x + 1.55 * s, 96.0, 0.24, 0.24, "#FFFFFF")
        remplir(rect(-1, 93.2, 102, 0.6), "#1E5EB2")

    def drapeau():
        l, h = 22.5, 13.5
        with cadre_drapeau(l, h):
            for k, c in enumerate(("#000000", "#DD0000", "#FFCE00")):
                remplir(rect(0, k * h / 3, l, h / 3), c)

    # 1.9 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        alpes()
        piton()
        neuschwanstein(77.4, 42.4, 0.86)
        rive_lointaine()
        cologne(8.8, 60.2, 0.92)
        brandebourg(49.6, 60.4, 0.76)
        rhin()
        prairie()
        horloge(87.0, 91.6, 0.94)
        musiciens(25.0, 91.4, 1.22)
        poteau(49.4, 92.0, 0.9)
        serveuse(64.8, 91.8, 0.84)
        note(34.4, 36.6, 0.8, "#C2284E")
        note(38.4, 45.6, 0.7, "#2E4EA2", True)
        note(74.6, 62.6, 0.7, "#C2284E")
        sous_bois()
        assombrir_bords("#1E3A7E", 70)
        frise()
        drapeau()
    finally:
        painter.restore()
