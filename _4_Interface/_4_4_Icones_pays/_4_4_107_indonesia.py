################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.107 – Indonésie                                                          #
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


def draw_indonesia_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    La nuit, le cratère du Kawah Ijen brûle en bleu : ses gaz soufrés s'enflamment au
    contact de l'air pendant que les porteurs remontent leurs paniers de soufre. Un
    dragon de Komodo, un orang-outan et la plus grande fleur du monde, la rafflésie,
    veillent près des stupas de Borobudur ; la frise reprend le batik kawung.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (84.0, 11.0)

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

    # 1.2 -- Nuit sur le cratère -----------------------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 66),
            degrade(0, 0, 0, 52, "#0C1048", "#2A2A86", "#7E3E9E", "#FF8E7E"),
        )
        etoiles(150, 36, random.Random(4))
        halo(*SOLEIL, 20, 17, "#C2D2FF", 160)
        croissant(*SOLEIL, 4.6, 1.9, -1.1, 4.0, "#FFFBE2")
        alea = random.Random(6)
        for x, y, l, h in ((52, 21, 8, 1.5), (94, 25, 8, 1.6)):
            nuage(x, y, l, h, "#E2B2E2", "#C27EC8", "#4E3A92", alea, 26)

    def cratere():
        alea = random.Random(2769)
        montagne(
            (
                (26, 48),
                (34, 37),
                (42, 40),
                (52, 30),
                (61, 36.6),
                (70, 33),
                (82, 40),
                (104, 36),
            ),
            58,
            "#6E4E9E",
            "#3E2E72",
            alea,
        )
        # Lac acide turquoise
        remplir(
            rect(-1, 55, 102, 14),
            degrade(0, 55, 0, 67, "#5EF2DA", "#1EB8B8", "#0E6E8E"),
        )
        halo(48, 57, 24, 5, "#5EC2FF", 200)
        vagues(55.6, 66, ("#D2FFF6", "#0E8E9E"), alea, 120, 20, 80)
        paroi = trace(
            (-2, 74),
            (-2, 30),
            (8, 27, 16, 31),
            (24, 34, 31, 38),
            (37, 43, 41, 50),
            (45, 56, 54, 62),
            (40, 72, -2, 74),
        )
        remplir(paroi, degrade(0, 30, 50, 60, "#1E1A46", "#3E3468", "#5E5A8E"))
        with decoupe(paroi):
            for _ in range(nombre(150)):
                x, y = alea.uniform(-1, 50), alea.uniform(30, 72)
                l = alea.uniform(1, 4)
                ligne(
                    x,
                    y,
                    x + 0.8 * l,
                    y + l,
                    rgba(alea.choice(("#8E8ACE", "#14103A", "#6E9EE2")), 110),
                    alea.uniform(0.2, 0.6),
                )
            for x, y, rx in (
                (37, 56, 7),
                (45, 61, 6),
                (27, 62, 6),
                (33, 49, 4),
            ):  # croûtes de soufre
                for _ in range(nombre(26)):
                    ovale(
                        x + alea.gauss(0, 0.45) * rx,
                        y + alea.gauss(0, 0.9),
                        alea.uniform(0.4, 1.4),
                        alea.uniform(0.3, 0.7),
                        rgba(alea.choice(("#FFE23E", "#E2C22E", "#FFF28E")), 210),
                    )

    def flamme(x, y, h, l, penche=0.0):
        """Langue de feu bleue, plus pâle au cœur."""
        for k, c, a in (
            (1.35, "#1E3EF2", 80),
            (1.0, "#2E6EFF", 200),
            (0.66, "#5EC2FF", 235),
            (0.34, "#E6FBFF", 255),
        ):
            w, hh = l * k, h * (0.55 + 0.45 * k)
            remplir(
                trace(
                    (x - w, y),
                    (
                        x - 1.25 * w,
                        y - 0.42 * hh,
                        x - 0.2 * w + 0.4 * penche,
                        y - 0.62 * hh,
                    ),
                    (x + 0.1 * w + 0.6 * penche, y - 0.8 * hh, x + penche, y - hh),
                    (
                        x + 0.9 * w + 0.5 * penche,
                        y - 0.7 * hh,
                        x + 0.8 * w,
                        y - 0.36 * hh,
                    ),
                    (x + 1.2 * w, y - 0.16 * hh, x + w, y),
                    (x, y + 0.36 * w, x - w, y),
                ),
                rgba(c, a),
            )

    def feu_bleu():
        alea = random.Random(600)
        halo(33, 50, 26, 22, "#2E6EFF", 200)
        halo(33, 48, 12, 14, "#7ECBFF", 150)
        coulees = (
            ((19, 36), (24, 42), (27, 50), (34, 56), (44, 60.6)),
            ((29, 40), (32, 46), (38, 52), (45, 58)),
            ((12, 42), (15, 50), (21, 57), (27, 63)),
        )
        for pts, w in zip(coulees, (1.5, 1.1, 1.0)):
            axe = lisser(pts, 9)
            for k, c, a in (
                (3.0, "#1E3EF2", 70),
                (1.7, "#2E7EFF", 210),
                (0.8, "#8EE2FF", 245),
                (0.34, "#FFFFFF", 255),
            ):
                remplir(
                    ruban(axe, (0.4 * w * k, w * k, 0.9 * w * k, 0.3 * w * k)),
                    rgba(c, a),
                )
            for x, y in axe[:: 2 if detail else 4]:
                flamme(
                    x + alea.uniform(-0.8, 0.8),
                    y + 0.6,
                    alea.uniform(3.4, 8.4),
                    alea.uniform(0.7, 1.5),
                    alea.uniform(-0.6, 1.8),
                )
        for x, y, h, l in (
            (26.6, 49.6, 13.0, 2.5),
            (36.4, 56.6, 14.0, 2.7),
            (31.6, 45.6, 10.4, 1.9),
            (17.6, 53.4, 9.0, 1.8),
            (44.6, 60.8, 9.4, 1.8),
        ):
            flamme(x, y, h, l, 1.4)
        for k in range(20 if detail else 12):  # vapeurs soufrées
            t = k / (19 if detail else 11)
            halo(
                33 + 24 * t + alea.gauss(0, 2.4),
                41 - 13 * t + alea.gauss(0, 2.6),
                alea.uniform(4, 8),
                alea.uniform(2, 3.6),
                "#B8D8FF",
                62,
            )

    # 1.3 -- Borobudur ---------------------------------------------------------

    def stupa(x, y, r, ajoure=True):
        pierre = degrade(x - r, 0, x + r, 0, "#FFE2A8", "#C2946E", "#5E4668")
        remplir(rect(x - 1.15 * r, y - 0.3 * r, 2.3 * r, 0.34 * r), pierre)
        remplir(
            trace(
                (x - r, y - 0.3 * r),
                (x - 1.05 * r, y - 1.7 * r, x - 0.3 * r, y - 1.9 * r),
                (x + 0.3 * r, y - 1.9 * r),
                (x + 1.05 * r, y - 1.7 * r, x + r, y - 0.3 * r),
            ),
            pierre,
        )
        if ajoure:
            for j in range(3):
                for i in range(-1, 2):
                    px, py = (
                        x + (0.52 * i + 0.24 * (j % 2) - 0.1) * r,
                        y - (0.6 + 0.4 * j) * r,
                    )
                    remplir(
                        trace(
                            (px, py - 0.19 * r),
                            (px + 0.15 * r, py),
                            (px, py + 0.19 * r),
                            (px - 0.15 * r, py),
                        ),
                        "#4E3352",
                    )
        remplir(rect(x - 0.36 * r, y - 2.2 * r, 0.72 * r, 0.34 * r), pierre)
        remplir(
            trace(
                (x - 0.24 * r, y - 2.2 * r),
                (x, y - 3.4 * r),
                (x + 0.24 * r, y - 2.2 * r),
            ),
            pierre,
        )

    def borobudur(x, y, e):
        with repere(x, y, e):
            halo(0, -9, 27, 13, "#FFB45E", 170)
            for k in range(5):
                w, yy = 21.6 - 2.9 * k, -2.5 * k
                remplir(
                    rect(-w, yy - 2.6, 2 * w, 2.7),
                    degrade(-w, 0, w, 0, "#FFDC9E", "#C28E6A", "#5A4066"),
                )
                remplir(
                    rect(-w - 0.4, yy - 2.9, 2 * w + 0.8, 0.5),
                    degrade(-w, 0, w, 0, "#FFF0C8", "#D8A884", "#6E5278"),
                )
                n = int(w / 1.55)
                for i in range(n):
                    px = -w + (i + 0.5) * 2 * w / n
                    remplir(
                        trace(
                            (px - 0.4, yy - 0.4),
                            (px - 0.4, yy - 1.5),
                            (px, yy - 2.1, px + 0.4, yy - 1.5),
                            (px + 0.4, yy - 0.4),
                        ),
                        "#4E3048" if i % 3 else "#FFC24E",
                    )
                    remplir(
                        trace(
                            (px - 0.34, yy - 2.9), (px, yy - 4.1), (px + 0.34, yy - 2.9)
                        ),
                        "#D8AC86" if px < 4 else "#7E6282",
                    )
            for w, yy, n in ((8.6, -12.6, 7), (5.8, -14.0, 5)):
                remplir(
                    rect(-w - 0.6, yy - 0.2, 2 * w + 1.2, 1.4),
                    degrade(-w, 0, w, 0, "#FFE2A8", "#B8866A", "#5E4668"),
                )
                for i in range(n):
                    stupa(-w + 0.7 + i * (2 * w - 1.4) / (n - 1), yy, 0.98)
            stupa(0, -15.0, 2.7, False)

    # 1.4 -- Porteur de soufre -------------------------------------------------

    def porteur(x, y, e):
        peau, noir = "#9E6242", "#1E1426"
        with repere(x, y, e):
            remplir(
                trace((1.0, -16.4), (17, -20.4), (17, -11.0)),
                degrade(1, 0, 17, 0, rgba("#FFF6C2", 170), rgba("#FFF6C2", 0)),
            )
            halo(0, 0.2, 5, 0.9, "#0E0A2A", 200)
            remplir(
                trace(
                    (-1.6, -7.4),
                    (-3.4, -0.2),
                    (-1.7, 0),
                    (0.1, -5.0),
                    (1.8, 0),
                    (3.6, -0.2),
                    (1.7, -7.4),
                ),
                degrade(-3, 0, 3, 0, "#3E4E8E", "#22264E"),
            )
            remplir(
                trace((-2.0, -13.4), (1.8, -13.4), (2.0, -7.0), (-1.9, -7.0)),
                degrade(-2, 0, 2, 0, "#F2704E", "#A8303E"),
            )
            courbe(-7.6, -13.0, 0, -15.6, 7.6, -13.0, "#D8A262", 0.62)  # palanche
            for s in (-1, 1):
                for d in (-1.5, 1.5):
                    ligne(7.2 * s, -13.0, 7.2 * s + d, -7.4, "#E8C27E", 0.2)
                for px, py, r in (
                    (-1.2, -7.8, 1.1),
                    (0.4, -8.4, 1.3),
                    (1.5, -7.7, 1.0),
                ):
                    remplir(
                        trace(
                            (7.2 * s + px - r, py + 0.6),
                            (7.2 * s + px - 0.4 * r, py - r),
                            (7.2 * s + px + 0.7 * r, py - 0.8 * r),
                            (7.2 * s + px + r, py + 0.6),
                        ),
                        ("#FFE83E", "#FFF68E", "#E8C82E")[int(px) % 3],
                    )
                remplir(
                    trace(
                        (7.2 * s - 2.6, -7.6),
                        (7.2 * s + 2.6, -7.6),
                        (7.2 * s + 1.9, -4.2),
                        (7.2 * s - 1.9, -4.2),
                    ),
                    degrade(7.2 * s - 2.6, 0, 7.2 * s + 2.6, 0, "#D8A25E", "#8E5A3A"),
                )
                for k in range(4):
                    ligne(
                        7.2 * s - 1.9 + 1.25 * k,
                        -7.4,
                        7.2 * s - 1.4 + 0.95 * k,
                        -4.4,
                        rgba("#5E3626", 170),
                        0.18,
                    )
            courbe(1.4, -12.6, 3.8, -11.6, 3.4, -14.2, peau, 0.9)
            ovale(0, -15.6, 1.7, 1.9, peau)
            remplir(
                trace((-1.9, -15.9), (-1.9, -18.4, 0, -18.4), (1.9, -18.4, 1.9, -15.9)),
                "#FFC93E",
            )
            ovale(1.1, -16.8, 0.6, 0.6, "#FFFFF2")
            ovale(0.8, -15.3, 0.22, 0.26, noir)

    # 1.5 -- Orang-outan -------------------------------------------------------

    def orang_outan(x, y, e):
        """Suspendu d'une main à une liane, un ramboutan dans l'autre."""
        vif, roux, sombre, cuir = "#FF9A4E", "#D2582A", "#6E2428", "#5A4650"
        alea = random.Random(11)

        def membre(points, largeurs, n):
            axe = lisser(points, 8)
            remplir(
                ruban(axe, largeurs),
                degrade(0, points[0][1], 0, points[-1][1] + 2, roux, "#B2441E"),
            )
            for _ in range(nombre(n)):  # longs poils pendants
                k = alea.randrange(1, len(axe))
                px, py = axe[k]
                w = largeurs[min(len(largeurs) - 1, int(k / len(axe) * len(largeurs)))]
                px += alea.uniform(-1, 1) * w
                courbe(
                    px,
                    py,
                    px + 0.2,
                    py + 1.4,
                    px + alea.uniform(-0.5, 0.5),
                    py + alea.uniform(2.0, 3.4),
                    rgba(alea.choice((vif, roux, sombre, "#E8743A")), 220),
                    0.34,
                )

        with repere(x, y, e):
            for px, py, a in (
                (-9.6, 0.6, 200),
                (9, 0.4, -14),
                (5.4, -0.6, -60),
                (-6, -0.4, 240),
                (12.4, 1.4, 24),
            ):
                feuille(px, py, a, 7.0, 2.3, "#1E7E5A", "#6ED28E")
            branche(
                [(-13, 1.4), (-2, 0.2), (8, 1.0), (17, -0.8)],
                (1.3, 1.1, 0.9, 0.4),
                "#2A1E3E",
                "#5E4252",
                "#A87E72",
                5,
            )
            # Jambe du fond, corps, jambe repliée
            membre([(6.4, 27.4), (12.2, 27.0), (11.0, 33.4)], (2.5, 2.3, 1.5), 46)
            remplir(
                trace((9.6, 33.2), (13.4, 33.0, 13.2, 36.2), (11.0, 37.4, 9.4, 35.6)),
                cuir,
            )
            corps = trace(
                (-0.8, 14.6),
                (-4.8, 21.4, -2.0, 28.2),
                (1.2, 33.0, 6.8, 31.0),
                (11.4, 27.4, 9.6, 19.6),
                (8.6, 14.0, 5.6, 12.4),
            )
            remplir(corps, degrade(-3, 14, 10, 32, vif, roux, sombre))
            for _ in range(nombre(200)):
                t, d = alea.uniform(0, math.tau), math.sqrt(alea.random())
                px, py = 3.2 + 5.8 * d * math.cos(t), 21.6 + 8.0 * d * math.sin(t)
                courbe(
                    px,
                    py,
                    px + 0.2,
                    py + 1.6,
                    px + alea.uniform(-0.6, 0.6),
                    py + alea.uniform(2.0, 3.4),
                    rgba(alea.choice((vif, roux, sombre, "#E8743A")), 210),
                    0.34,
                )
            membre([(0.4, 28.0), (-5.6, 28.4), (-3.8, 34.6)], (2.7, 2.4, 1.5), 50)
            remplir(
                trace((-5.4, 34.2), (-1.8, 33.8, -1.6, 36.8), (-3.4, 38.8, -5.8, 36.8)),
                cuir,
            )
            # Bras levé et bras tenant le fruit
            membre([(-1.6, 0.6), (-2.4, 7.6), (0.4, 15.6)], (1.25, 1.9, 2.8), 70)
            for d in (-1.2, -0.4, 0.4, 1.1):
                courbe(-1.8 + d, 1.8, -2.0 + 1.1 * d, -0.6, -1.4 + d, -1.2, cuir, 0.72)
            membre([(7.6, 15.6), (12.6, 20.0), (10.0, 24.4)], (2.6, 2.0, 1.4), 54)
            for k in range(18):  # ramboutan
                t = math.tau * k / 18
                ligne(
                    9.8,
                    25.6,
                    9.8 + 2.5 * math.cos(t),
                    25.6 + 2.3 * math.sin(t),
                    ("#FF5E4E", "#C2EE5E")[k % 2],
                    0.24,
                )
            ovale(9.8, 25.6, 1.75, 1.65, degrade(8, 24, 11.4, 27, "#FF5E4E", "#B21E3E"))
            for d in (-1.0, -0.2, 0.6):
                courbe(9.2 + d, 24.0, 8.6 + d, 25.0, 8.9 + d, 26.2, cuir, 0.6)
            # Tête
            for k in range(30 if detail else 18):
                t = math.radians(-205 + 7.9 * k * (1 if detail else 1.7))
                courbe(
                    3.6 + 3.6 * math.cos(t),
                    11.0 + 3.8 * math.sin(t),
                    3.6 + 5.0 * math.cos(t),
                    11.0 + 5.2 * math.sin(t),
                    3.6 + 5.4 * math.cos(t + 0.12),
                    11.8 + 5.4 * math.sin(t + 0.12),
                    (vif, roux, sombre)[k % 3],
                    0.7,
                )
            ovale(3.6, 11.0, 4.5, 4.8, degrade(0, 6, 7, 15, vif, roux, "#A83E22"))
            remplir(
                trace(
                    (0.6, 10.4),
                    (0.2, 7.4, 2.4, 7.6),
                    (3.6, 8.2, 4.8, 7.6),
                    (7.0, 7.4, 6.6, 10.4),
                    (6.4, 12.0, 7.2, 13.2),
                    (6.8, 16.4, 3.6, 16.4),
                    (0.4, 16.4, 0, 13.2),
                    (0.8, 12.0, 0.6, 10.4),
                ),
                degrade(0, 7, 0, 16, "#8E727A", cuir),
            )
            ovale(3.6, 13.6, 2.8, 2.2, "#A08488")
            for s in (-1, 1):
                ovale(3.6 + 1.35 * s, 9.9, 0.86, 0.74, "#3A2A34")
                ovale(3.6 + 1.35 * s, 9.95, 0.6, 0.6, "#7E4A26")
                ovale(3.6 + 1.35 * s, 9.95, 0.36, 0.38, "#120A14")
                ovale(3.45 + 1.35 * s, 9.75, 0.17, 0.17, "#FFFFFF")
                courbe(
                    3.6 + 0.4 * s,
                    9.0,
                    3.6 + 1.4 * s,
                    8.3,
                    3.6 + 2.5 * s,
                    9.3,
                    "#3A2A34",
                    0.36,
                )
                ovale(3.6 + 0.5 * s, 12.4, 0.3, 0.22, "#2A1C28")
            courbe(1.6, 14.2, 3.6, 15.7, 5.6, 14.0, "#3A2630", 0.36)

    # 1.6 -- Rafflésie ---------------------------------------------------------

    def rafflesie(x, y, r):
        alea = random.Random(110)
        with repere(x, y, r / 10):
            halo(0, 2.6, 13, 6, "#0E0A2A", 220)
            for a in (188, 226, -44, -6):
                feuille(
                    4.0 * math.cos(math.radians(a)),
                    1.4 + 2.0 * math.sin(math.radians(a)),
                    a,
                    10.6,
                    3.4,
                    "#1E6E4E",
                    "#6EC27E",
                )
            for k in (0, 1, 4, 2, 3):  # cinq lobes charnus
                a = -90 + 72 * k
                t = math.radians(a)
                with repere(3.4 * math.cos(t), 0.72 * 3.4 * math.sin(t), 1):
                    ux, uy = math.cos(t), 0.72 * math.sin(t)
                    vx, vy = -math.sin(t), 0.72 * math.cos(t)

                    def p(u, v, ux=ux, uy=uy, vx=vx, vy=vy):
                        return u * ux + v * vx, u * uy + v * vy

                    lobe = trace(
                        p(0.4, -2.8),
                        (*p(2.2, -6.0), *p(6.0, -4.2)),
                        (*p(9.4, -2.6), *p(8.6, 0.4)),
                        (*p(8.6, 3.6), *p(5.4, 4.6)),
                        (*p(2.0, 5.6), *p(0.4, 2.8)),
                    )
                    remplir(
                        lobe,
                        degrade(*p(0, 0), *p(9, 0), "#8E1424", "#E2342E", "#FF6E4E"),
                    )
                    with decoupe(lobe):
                        for _ in range(nombre(30)):
                            u, v = alea.uniform(1.2, 8.4), alea.uniform(-4.4, 4.4)
                            ovale(
                                *p(u, v),
                                alea.uniform(0.24, 0.62),
                                alea.uniform(0.2, 0.42),
                                "#FFDCC2"
                            )
                    trait(lobe, rgba("#7E0E22", 200), 0.3)
            # Coupe centrale et disque hérissé
            ovale(0, 0, 5.2, 3.9, degrade(0, -4, 0, 4, "#FF8E6E", "#C2262E"))
            for k in range(20):
                t = math.tau * k / 20
                ovale(4.6 * math.cos(t), 3.4 * math.sin(t), 0.3, 0.22, "#FFDCC2")
            ovale(0, 0.1, 3.7, 2.7, "#4E0A1E")
            ovale(0, 0.7, 3.0, 1.9, degrade(0, -1, 0, 2.4, "#C23A2E", "#FF9A5E"))
            for px, py in (
                (0, 0.2),
                (-1.4, 0.4),
                (1.4, 0.4),
                (-0.7, 1.2),
                (0.7, 1.2),
                (-1.9, 1.1),
                (1.9, 1.1),
                (0, 1.9),
            ):
                ligne(px, py + 0.2, px, py - 0.8, "#FFD29E", 0.36)

    # 1.7 -- Dragon de Komodo --------------------------------------------------

    def komodo(x, y, e, sens):
        clair, moyen, sombre = "#D2C09E", "#8A7A6C", "#3E3448"
        alea = random.Random(17)

        def patte(points, largeurs, c1, c2, pied):
            px, py = pied
            for k in range(5):  # doigts griffus
                a = math.radians(-26 + 15 * k)
                bx, by = px + 3.4 * math.cos(a), py + 1.5 * math.sin(a)
                ligne(px, py - 0.2, bx, by, c2, 1.05)
                courbe(bx, by, bx + 1.0, by - 0.2, bx + 1.5, by + 0.7, "#F2E6CE", 0.42)
            remplir(
                ruban(lisser(points, 8), largeurs),
                degrade(points[0][0] - 3, points[0][1], points[-1][0] + 2, 0, c1, c2),
            )

        with repere(x, y, e, 0, sens):
            halo(0, 0.2, 34, 2.6, "#0A0826", 230)
            patte(
                [(-3.0, -7.6), (2.0, -4.8), (-1.6, -1.4)],
                (2.6, 2.0, 1.3),
                "#5E4E56",
                "#38304A",
                (-1.4, -1.0),
            )
            patte(
                [(16.0, -8.6), (21.0, -5.4), (19.4, -1.6)],
                (2.6, 2.0, 1.3),
                "#5E4E56",
                "#38304A",
                (19.6, -1.2),
            )
            # Langue fourchue
            courbe(32.6, -11.6, 35.0, -10.6, 37.0, -11.2, "#FFC24E", 0.62)
            for dy in (-1.4, 0.9):
                courbe(36.8, -11.2, 38.4, -11.4, 39.6, -11.2 + dy, "#FFC24E", 0.42)
            corps = trace(
                (-40, -4.6),
                (-34, -9.4, -24, -7.8),
                (-15, -13.8, -6, -14.6),
                (4, -15.6, 11, -14.0),
                (15, -14.8, 18.4, -17.0),
                (21.4, -19.6, 25.6, -18.8),
                (30.0, -18.0, 33.4, -14.6),
                (35.2, -12.6, 33.4, -11.3),
                (28.4, -10.0, 24.8, -9.6),
                (21.4, -8.0, 18.2, -5.8),
                (14, -3.0, 8, -3.0),
                (-2, -1.8, -10, -3.6),
                (-20, -3.0, -28, -3.4),
                (-35, -3.0, -40, -4.6),
            )
            peau = degrade(0, -18, 0, 1, clair, moyen, sombre)
            remplir(corps, peau)
            with decoupe(corps):
                halo(2, -15.0, 17, 2.6, "#7EC2FF", 190)  # lueur des flammes
                halo(-22, -8.6, 13, 1.7, "#7EC2FF", 170)
                halo(24.6, -18.2, 6, 1.7, "#A8DCFF", 190)
                for _ in range(nombre(420)):  # écailles
                    px, py = alea.uniform(-39, 33), alea.uniform(-19, -2)
                    r = 0.34 if px < 18 else 0.24
                    ovale(
                        px,
                        py,
                        r,
                        0.7 * r,
                        rgba(
                            alea.choice(("#F2E2BE", "#4E4250", "#C2AE8E", "#2E2640")),
                            130,
                        ),
                    )
                for k in range(6):  # plis du cou
                    courbe(
                        15.4 + 1.3 * k,
                        -15.0 - 0.6 * k,
                        13.8 + 1.5 * k,
                        -10.0,
                        16.4 + 1.2 * k,
                        -5.0 - 0.7 * k,
                        rgba(sombre, 170),
                        0.42,
                    )
                for k in range(7):  # plis des flancs
                    courbe(
                        -6 + 2.3 * k,
                        -8.6,
                        -7 + 2.3 * k,
                        -5.6,
                        -5 + 2.3 * k,
                        -2.6,
                        rgba(sombre, 120),
                        0.4,
                    )
                for k in range(9):
                    courbe(
                        -14 - 2.6 * k,
                        -10.6 + 0.35 * k,
                        -15 - 2.6 * k,
                        -6.6,
                        -13.6 - 2.6 * k,
                        -3.0,
                        rgba(sombre, 110),
                        0.34,
                    )
            # Pattes proches, fondues dans le flanc
            for px in (-7.4, 12.6):
                for k in range(5):
                    a = math.radians(-22 + 14 * k)
                    bx, by = px + 4.2 * math.cos(a), -0.9 + 1.7 * math.sin(a)
                    ligne(px, -1.1, bx, by, "#54465A", 1.1)
                    courbe(
                        bx, by, bx + 1.0, by - 0.2, bx + 1.5, by + 0.7, "#F2E6CE", 0.42
                    )
            cuisse = trace(
                (-13.6, -9.0),
                (-13.4, -4.4, -9.8, -3.2),
                (-9.8, -1.4, -9.2, -0.3),
                (-5.6, -0.3),
                (-5.0, -1.8, -6.0, -2.8),
                (-2.2, -4.0, -1.6, -8.0),
                (-2.0, -12.4, -7.4, -12.6),
                (-12.4, -12.6, -13.6, -9.0),
            )
            epaule = trace(
                (5.4, -10.6),
                (4.2, -5.6, 8.6, -3.8),
                (10.2, -2.6, 10.6, -0.3),
                (14.4, -0.3),
                (14.8, -2.0, 13.4, -3.4),
                (13.0, -4.6, 14.8, -8.2),
                (15.6, -12.0, 11.4, -13.2),
                (7.0, -13.6, 5.4, -10.6),
            )
            for membre, cx, cy in ((cuisse, -7.6, -8.0), (epaule, 10.0, -8.6)):
                remplir(membre, peau)
                with decoupe(membre):
                    halo(cx - 0.6, cy - 1.0, 4.4, 3.4, "#E8D8B2", 95)
                    for _ in range(nombre(46)):
                        ovale(
                            cx + alea.uniform(-6, 5),
                            cy + alea.uniform(-5, 7),
                            0.32,
                            0.23,
                            rgba(alea.choice(("#F2E2BE", "#4E4250")), 140),
                        )
            for pts in (
                (-13.6, -9.0, -13.4, -4.4, -9.8, -3.2),
                (-6.0, -2.8, -2.2, -4.0, -1.6, -8.0),
                (5.4, -10.6, 4.2, -5.6, 8.6, -3.8),
                (13.4, -3.4, 13.0, -4.6, 14.8, -8.2),
            ):
                courbe(*pts, rgba(sombre, 190), 0.4)
            # Gueule, narine et œil
            courbe(33.8, -12.4, 28.6, -12.6, 23.4, -13.4, "#2A1C2C", 0.42)
            courbe(33.2, -11.9, 28.6, -12.0, 24.6, -12.6, rgba("#FFD2B2", 170), 0.3)
            ovale(32.4, -14.0, 0.5, 0.32, "#2A1C2C")
            ovale(26.6, -15.7, 1.35, 1.05, "#3E3040")
            ovale(26.7, -15.7, 0.86, 0.8, "#FFB23E")
            ovale(26.8, -15.7, 0.36, 0.62, "#120A14")
            ovale(26.5, -16.0, 0.2, 0.2, "#FFFFFF")
            courbe(24.8, -16.4, 26.6, -17.6, 28.6, -16.0, "#2A1C2C", 0.44)
            ovale(21.6, -14.4, 0.8, 0.6, rgba("#2A1C2C", 190))

    def premier_plan():
        alea = random.Random(45)
        sol = trace(
            (-2, 98),
            (-2, 70),
            (16, 64.6, 34, 66.4),
            (48, 67.4, 57, 62.0),
            (74, 56.4, 102, 57.4),
            (102, 98),
        )
        remplir(sol, degrade(0, 60, 0, 95, "#5E5286", "#3A3264", "#1E1A42"))
        with decoupe(sol):
            halo(36, 66, 26, 7, "#4E9EFF", 140)
            for _ in range(nombre(200)):
                y = alea.uniform(62, 94)
                r = 0.2 + 0.03 * (y - 60)
                ovale(
                    alea.uniform(-1, 101),
                    y,
                    r,
                    0.6 * r,
                    rgba(alea.choice(("#8E82BE", "#14103A", "#6E8ED8")), 180),
                )
            herbes(
                110,
                (-2, 80, 102, 95),
                3.2,
                ("#3E8E6E", "#1E5E5A", "#6EC28E"),
                alea,
                0.2,
            )

    # 1.8 -- Frise et drapeau --------------------------------------------------

    def frise():
        """Batik kawung : quatre pétales de palmier à sucre."""
        remplir(rect(-1, 94.0, 102, 8), degrade(0, 94, 0, 100, "#5E2A1E", "#3E1A1A"))
        for y in (94.0, 99.4):
            remplir(rect(-1, y, 102, 0.45), "#F2B24E")
        p = 4.7
        for k in range(23):
            x = p * k
            for a in (45, 135, 225, 315):
                t = math.radians(a)
                with repere(x + 1.5 * math.cos(t), 97.0 + 1.5 * math.sin(t), 1, a):
                    ovale(0, 0, 1.36, 0.8, "#F6DEAA")
                    ovale(0, 0, 0.9, 0.42, "#B2642E")
                    ovale(-0.3, 0, 0.17, 0.17, "#3E1A1A")
                    ovale(0.34, 0, 0.17, 0.17, "#3E1A1A")
            remplir(
                trace((x, 96.4), (x + 0.6, 97.0), (x, 97.6), (x - 0.6, 97.0)), "#2E6EB2"
            )
            remplir(etoile(x + p / 2, 97.0, 0.7, 0.4, 4), "#FFC94E")

    def drapeau():
        l, h = 20.0, 13.4
        with cadre_drapeau(l, h):
            remplir(rect(0, 0, l, h / 2), "#FF0000")
            remplir(rect(0, h / 2, l, h / 2), "#FFFFFF")

    # 1.9 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        cratere()
        feu_bleu()
        premier_plan()
        borobudur(79.0, 64.0, 0.96)
        porteur(49.0, 73.0, 0.86)
        orang_outan(12.6, 20.6, 0.96)
        rafflesie(15.0, 85.6, 10.0)
        komodo(66.4, 91.4, 0.92, -1)
        frise()
        assombrir_bords("#0A0630", 80)
        drapeau()
    finally:
        painter.restore()
