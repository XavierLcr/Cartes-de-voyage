################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.120 – Kazakhstan                                                         #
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


def draw_kazakhstan_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    Aube sur la steppe kazakhe : la tour Baïterek, le chapiteau du Khan Chatyr et
    les tours dorées d'Astana s'illuminent, un Soyouz décolle de Baïkonour et les
    Tian Shan ferment l'horizon. Un berkoutchi à cheval lève le poing où se pose
    son aigle royal, une saïga broute parmi les tulipes sauvages, et des pommes
    d'Almaty voisinent avec une frise de cornes de bélier, le koshkar-muiz.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (46.0, 33.0)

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

    # 1.2 -- Ciel --------------------------------------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 62),
            degrade(0, 0, 0, 58, "#0A6EA8", "#2FA6C8", "#9ED9DC", "#FFEDBE", "#FFCB8E"),
        )
        halo(*SOLEIL, 50, 36, "#FFF6CE", 240)
        rayons(*SOLEIL, 32, 112, "#FFFCE2", 40)
        ovale(*SOLEIL, 5.8, 5.8, "#FFFFEE")
        alea = random.Random(1991)
        for x, y, l, h in ((36, 9, 9, 2.5), (90, 10, 10, 2.8), (9, 27, 8, 2.1)):
            nuage(x, y, l, h, "#FFFFFF", "#FFEBD2", "#9EB8D9", alea, 28)

    def tian_shan():
        alea = random.Random(7010)
        montagne(
            [
                (38, 56),
                (46, 50),
                (53, 53),
                (61, 44),
                (67, 48),
                (77, 33),
                (86, 45),
                (92, 40),
                (97, 45),
                (105, 41),
            ],
            62,
            "#7E9AC4",
            "#4E5E9A",
            alea,
            ("#FFF6EE", "#A9B9E4"),
            50,
        )

    def soyouz(x, y, e):
        """Lanceur en vol, sur sa colonne de feu."""
        trainee = trace(
            (x - 0.8 * e, y + 5 * e),
            (x - 3.6, y + 22, x - 7.4, 60),
            (x - 3.4, 60),
            (x + 0.6, y + 22, x + 0.8 * e, y + 5 * e),
        )
        remplir(
            trainee,
            degrade(
                0,
                y,
                0,
                60,
                rgba("#FFFFFF", 240),
                rgba("#FFF2DC", 190),
                rgba("#FFFFFF", 60),
            ),
        )
        alea = random.Random(12)
        for k in range(15):
            t = k / 14
            halo(
                x - 5.6 * t**1.7 + alea.uniform(-0.5, 0.5),
                y + 5 * e + (55 - y - 5 * e) * t,
                1.4 + 2.2 * t,
                1.6 + 1.4 * t,
                "#FFFFFF",
                165 - 70 * t,
            )
        with repere(x, y, e, 4):
            halo(0, 7.6, 4.2, 6.4, "#FFB43E", 220)
            for dx, l in ((-1.5, 5.0), (0, 8.0), (1.5, 5.0)):
                remplir(
                    trace(
                        (dx - 0.6, 5.2),
                        (dx - 0.5, 5.2 + l * 0.5, dx, 5.2 + l),
                        (dx + 0.5, 5.2 + l * 0.5, dx + 0.6, 5.2),
                    ),
                    degrade(0, 5, 0, 5.2 + l, "#FFFFFF", "#FFE46E", "#FF8A2E"),
                )
            for s in (-1, 1):  # blocs latéraux
                remplir(
                    trace((s * 0.9, -1.8), (s * 2.3, 5.2), (s * 0.8, 5.2)),
                    degrade(-2, 0, 2, 0, "#FFFFFF", "#9EA8BE"),
                )
                remplir(rect(s * 1.5 - 0.7, 3.8, 1.4, 1.2), "#E8762E")
            remplir(
                trace(
                    (-0.9, 5.2),
                    (-0.9, -6.0),
                    (-0.75, -9.0),
                    (0.75, -9.0),
                    (0.9, -6.0),
                    (0.9, 5.2),
                ),
                degrade(-0.9, 0, 0.9, 0, "#FFFFFF", "#F2F2F6", "#8E9ABA"),
            )
            remplir(rect(-0.9, -3.2, 1.8, 0.8), "#E8762E")
            remplir(rect(-0.9, 0.2, 1.8, 0.4), "#5E6E8E")
            remplir(
                trace((-0.95, -9.0), (-1.1, -11.4, 0, -13.4), (1.1, -11.4, 0.95, -9.0)),
                degrade(-1, 0, 1, 0, "#FFFFFF", "#A8B2C8"),
            )
            ligne(0, -13.2, 0, -15.6, "#5E6E8E", 0.24)
            remplir(rect(-0.5, -8.4, 1.0, 0.66), "#00ABC2")

    # 1.3 -- Astana ------------------------------------------------------------

    def baiterek(x, base, e):
        """Le « grand peuplier » : arbre d'acier portant l'œuf d'or de Samrouk."""
        with repere(x, base, e):
            remplir(
                trace((-7, 0.6), (-5, -2.6), (5, -2.6), (7, 0.6)),
                degrade(-7, 0, 7, 0, "#FFFFFF", "#C2CEE2"),
            )
            fut = trace(
                (-3.6, -2.4),
                (-1.5, -12, -1.5, -20),
                (-1.8, -26, -5.4, -31.4),
                (5.4, -31.4),
                (1.8, -26, 1.5, -20),
                (1.5, -12, 3.6, -2.4),
            )
            remplir(
                fut,
                degrade(
                    -4,
                    0,
                    4,
                    0,
                    rgba("#FFFFFF", 235),
                    rgba("#D9E9F4", 235),
                    rgba("#8EA4C8", 235),
                ),
            )
            with decoupe(fut):
                for k in range(-6, 7):  # treillis
                    trait(
                        trace(
                            (k * 1.1, 0),
                            (k * 0.2 + 0.7, -16, k * 1.3 - 1.6, -32),
                            ferme=False,
                        ),
                        "#FFFFFF",
                        0.24,
                    )
                    trait(
                        trace(
                            (k * 1.1, 0),
                            (k * 0.2 - 0.7, -16, k * 1.3 + 1.6, -32),
                            ferme=False,
                        ),
                        rgba("#5E7AAE", 170),
                        0.18,
                    )
            remplir(rect(-0.62, -30, 1.24, 27.6), rgba("#4E6A9E", 110))
            for k in range(11):  # branches
                a = -1 + 2 * k / 10
                courbe(
                    a * 1.7,
                    -22,
                    a * 2.4,
                    -28,
                    a * 6.6,
                    -34.6 + 1.1 * abs(a),
                    "#FFFFFF" if k % 2 else "#C2D2EA",
                    0.36,
                )
            ovale(
                0,
                -34.6,
                4.4,
                4.4,
                radial(-1.4, -36.2, 6.4, "#FFF9C8", "#FFCB3E", "#D98A1E", "#8E4E1E"),
            )
            boule = QPainterPath()
            boule.addEllipse(QPointF(0, -34.6), 4.4, 4.4)
            with decoupe(boule):
                for k in range(-3, 4):
                    courbe(
                        -4.6,
                        -34.6 + 1.3 * k,
                        0,
                        -34.6 + 1.75 * k,
                        4.6,
                        -34.6 + 1.3 * k,
                        rgba("#7E4A1E", 110),
                        0.13,
                    )
                    courbe(
                        k * 0.5,
                        -39.2,
                        k * 2.4,
                        -34.6,
                        k * 0.5,
                        -30.0,
                        rgba("#7E4A1E", 110),
                        0.13,
                    )
            for k in range(11):
                a = -1 + 2 * k / 10
                courbe(
                    a * 5.6,
                    -31.8,
                    a * 6.2,
                    -33.2,
                    a * 6.6,
                    -34.6 + 1.1 * abs(a),
                    "#FFFFFF",
                    0.32,
                )

    def khan_chatyr(x, base, e):
        with repere(x, base, e):
            remplir(
                trace((-14, 0.6), (-12.6, -2.2), (12.6, -2.2), (14, 0.6)),
                degrade(0, -2, 0, 1, "#8EC46E", "#4E9E5E"),
            )
            tente = trace(
                (-12.4, -2.0),
                (-5, -4.0, -0.9, -17.6),
                (1.0, -17.6),
                (6.4, -4.4, 12.4, -2.0),
                (0, -0.2, -12.4, -2.0),
            )
            remplir(
                tente,
                degrade(-12, 0, 12, 0, "#FFFFFF", "#D2EEF4", "#8EC4DC", "#5E92BE"),
            )
            with decoupe(tente):
                for k in range(-6, 7):
                    courbe(
                        k * 0.12,
                        -18,
                        k * 0.7,
                        -6,
                        k * 2.2,
                        0,
                        rgba("#FFFFFF", 200),
                        0.17,
                    )
                for k in range(7):
                    courbe(
                        -13,
                        -1.8 - 2.3 * k,
                        0,
                        0.2 - 2.3 * k,
                        13,
                        -1.8 - 2.3 * k,
                        rgba("#4E7EAE", 110),
                        0.14,
                    )
            remplir(rect(-1.1, -18.6, 2.2, 1.2), "#C98E5A")
            remplir(
                trace((-0.34, -18.6), (-0.06, -27.0), (0.12, -27.0), (0.4, -18.6)),
                "#FFFFFF",
            )

    def tour(x, base, l, h, c1, c2, coiffe=None):
        forme = trace(
            (x - l, base),
            (x - l, base - h),
            (x + l * 0.4, base - h - l * 0.8),
            (x + l, base - h),
            (x + l, base),
        )
        remplir(forme, degrade(x - l, 0, x + l, 0, mix(c1, "#FFFFFF", 0.3), c1, c2))
        with decoupe(forme):
            for k in range(int(h / 1.1)):
                ligne(
                    x - l,
                    base - h + 1.1 * k,
                    x + l,
                    base - h + 1.1 * k,
                    rgba("#FFFFFF", 100),
                    0.17,
                )
            ligne(
                x + l * 0.4, base, x + l * 0.4, base - h - l, rgba("#FFFFFF", 120), 0.14
            )
        if coiffe:
            remplir(
                trace(
                    (x - l, base - h),
                    (x - l * 0.4, base - h - 2.6 * l),
                    (x + l * 0.4, base - h - 2.6 * l),
                    (x + l, base - h),
                ),
                coiffe,
            )

    def ak_orda(x, base, e):
        """Le palais présidentiel et sa coupole bleue."""
        with repere(x, base, e):
            for l, h in ((9.4, 5.0), (6.4, 7.0)):
                remplir(
                    rect(-l, -h, 2 * l, h),
                    degrade(-l, 0, l, 0, "#FFFFFF", "#F2EEEA", "#B9BCD2"),
                )
                n = int(l * 1.4)
                for k in range(n):
                    remplir(
                        rect(-l + 0.5 + k * (2 * l - 0.6) / n, -h + 0.9, 0.62, h - 1.6),
                        "#4E8EBE",
                    )
            remplir(rect(-3.0, -9.4, 6.0, 2.6), "#FFFFFF")
            remplir(
                trace((-2.9, -9.4), (-3.2, -13.4, 0, -13.8), (3.2, -13.4, 2.9, -9.4)),
                degrade(-3, 0, 3, 0, "#9EE4F2", "#2F9EC8", "#1A5E9A"),
            )
            ligne(0, -13.6, 0, -18.4, "#FFC93E", 0.36)
            ovale(0, -18.2, 0.62, 0.62, "#FFC93E")

    def astana():
        for x, l, h, a, b in (
            (20.4, 1.6, 9.0, "#4EB4C8", "#1E5E9A"),
            (33.6, 1.7, 12.4, "#4EA4C8", "#1E4E8E"),
            (37.2, 1.5, 9.4, "#6EC4C8", "#2E7EA8"),
            (16.8, 1.4, 6.8, "#6EC4C8", "#2E7EA8"),
        ):
            tour(x, 59.4, l, h, a, b)
        for x in (22.6, 30.6):  # tours dorées
            tour(
                x,
                59.6,
                1.35,
                8.4,
                "#F2C44E",
                "#A8702E",
                degrade(0, 48, 0, 52, "#FFE9A4", "#C98A2E"),
            )
        khan_chatyr(7.4, 60, 0.74)
        ak_orda(42.6, 60, 0.62)
        baiterek(26.6, 60.2, 0.86)

    # 1.4 -- Steppe ------------------------------------------------------------

    def steppe():
        alea = random.Random(2)
        remplir(
            trace(
                (-2, 59.4), (26, 58.6, 52, 60), (78, 58.4, 102, 60), (102, 96), (-2, 96)
            ),
            degrade(0, 59, 0, 95, "#F2DC96", "#C9C46A", "#8EA856", "#3E7E4E"),
        )
        for x in range(-1, 50, 3):
            feuillu(
                x + alea.uniform(-0.8, 0.8),
                60.4,
                1.4,
                0.75,
                "#2F7E56",
                "#6EB45E",
                "#D9E88E",
                alea,
                0.7,
            )
        remplir(
            trace(
                (-2, 70), (30, 66.4, 58, 69), (80, 71, 102, 67.6), (102, 78), (-2, 78)
            ),
            rgba("#FFF0B4", 80),
        )
        # Yourte et chevaux
        for x, y, e in ((55, 65.4, 0.62), (62.4, 63.6, 0.46)):
            with repere(x, y, e):
                ovale(1, 0.2, 7, 0.7, rgba("#3E4E2E", 120))
                remplir(
                    trace((-5.4, 0), (-5.6, -4.2), (5.6, -4.2), (5.4, 0)),
                    degrade(-5.6, 0, 5.6, 0, "#FFFFFF", "#F2E6D9", "#B9A4B0"),
                )
                remplir(
                    trace(
                        (-5.9, -4.1),
                        (-4.4, -7.4, -1.3, -8.4),
                        (1.3, -8.4),
                        (4.4, -7.4, 5.9, -4.1),
                    ),
                    degrade(-6, 0, 6, 0, "#FFFFFF", "#F6ECDE", "#B4A0B0"),
                )
                ligne(-5.6, -4.0, 5.6, -4.0, "#C8322E", 0.7)
                for k in range(9):
                    ovale(-4.8 + 1.2 * k, -4.0, 0.24, 0.24, "#FFE2A4")
                remplir(rect(-1.1, -3.6, 2.2, 3.6), "#C8322E")
                remplir(rect(-0.7, -3.2, 1.4, 3.2), "#8E4A2E")
                ovale(0, -8.4, 1.4, 0.36, "#8E4A3A")
        for x, y, e, c, s in (
            (47, 65.6, 0.3, "#8E4A2E", 1),
            (49.8, 66.8, 0.33, "#FFF3E2", -1),
            (44, 67, 0.33, "#3A2A34", 1),
        ):
            petit_cheval(x, y, e, c, s)
        herbes(
            330, (-1, 66, 101, 82), 2.6, ("#E9DC8E", "#A4B45E", "#FFF2BE"), alea, 0.5
        )

    def petit_cheval(x, y, e, c, sens):
        with repere(x, y, e, 0, sens):
            for dx in (-3.6, -2.4, 3.0, 4.0):
                ligne(dx, -4, dx + 0.2, 0, c, 0.7)
            remplir(
                trace(
                    (-5, -5.4),
                    (-4.6, -8, 0, -7.4),
                    (4, -7.6, 5.4, -9.4),
                    (7.0, -12, 8.0, -11.8),
                    (10.4, -9.4),
                    (9.6, -8.4),
                    (7.6, -9.4),
                    (6.8, -6.4, 5.2, -4.4),
                    (0, -3.6, -5, -5.4),
                ),
                c,
            )
            courbe(-5, -7, -6.6, -5, -6.0, -2.4, mix(c, "#1A1020", 0.4), 0.8)

    # 1.5 -- Berkoutchi, cheval et aigle royal ---------------------------------

    def aigle(x, y, e):
        """Aigle royal, ailes ouvertes, posé sur le gant."""
        nuit, brun, or_ = "#3E2A2A", "#7E5438", "#E9B45E"
        with repere(x, y, e):
            for i in range(7):  # queue
                plume(
                    0,
                    -1.6,
                    66 + 8 * i,
                    6.2,
                    1.05,
                    (nuit, brun)[i % 2],
                    rgba("#FFE9C4", 120),
                )
            for s in (-1, 1):
                axe = lisser(
                    [
                        (s * 1.2, -7.6),
                        (s * 6.0, -13.4),
                        (s * 12.0, -15.0),
                        (s * 17.0, -14.0),
                    ],
                    9,
                )
                for rang, (n, l0, l1, w, c1, c2, fin) in enumerate(
                    (
                        (17, 8.0, 12.4, 1.45, nuit, "#5A3C32", 1.0),
                        (13, 5.6, 6.6, 1.35, brun, "#96683E", 0.86),
                        (11, 3.4, 3.6, 1.15, "#A8763E", or_, 0.76),
                    )
                ):
                    for i in range(n):
                        t = i / (n - 1) * fin
                        px, py = axe[int(t * (len(axe) - 1))]
                        a = 92 - 122 * t**1.35
                        plume(
                            px,
                            py,
                            a if s > 0 else 180 - a,
                            l0 + (l1 - l0) * t,
                            w,
                            (c1, c2)[i % 2],
                            rgba("#FFE2B4", 110),
                        )
                        if rang == 0 and t > 0.55 and detail:
                            r = math.radians(a if s > 0 else 180 - a)
                            ovale(
                                px + 4.6 * math.cos(r),
                                py + 4.6 * math.sin(r),
                                0.5,
                                0.5,
                                rgba("#FFF0DC", 120),
                            )
                remplir(
                    ruban(axe, (1.5, 1.6, 1.2, 0.4)),
                    degrade(0, -16, 0, -8, or_, "#96683E"),
                )
            corps = trace(
                (-2.4, -11.4),
                (0, -13, 2.4, -11.4),
                (3.6, -6.6, 1.8, -1.6),
                (0, -0.4, -1.8, -1.6),
                (-3.6, -6.6, -2.4, -11.4),
            )
            remplir(corps, degrade(-3, 0, 3, 0, "#A8763E", brun, nuit))
            with decoupe(corps):
                for j in range(8):
                    for i in range(6):
                        plume(
                            -2.8 + 1.1 * i + 0.55 * (j % 2),
                            -11.8 + 1.4 * j,
                            90,
                            1.8,
                            0.6,
                            mix(brun, or_, 0.75 - 0.09 * j),
                            rgba(nuit, 110),
                        )
            for s in (-1, 1):  # culottes et serres
                remplir(
                    trace(
                        (s * 0.2, -3.6), (s * 2.4, -4.0, s * 2.0, -0.8), (s * 0.6, -0.6)
                    ),
                    brun,
                )
                for k in range(3):
                    courbe(
                        s * 1.2,
                        -0.8,
                        s * (0.5 + 0.6 * k),
                        -0.4,
                        s * (0.4 + 0.7 * k),
                        0.8,
                        "#FFC83E",
                        0.52,
                    )
                    ligne(
                        s * (0.4 + 0.7 * k),
                        0.7,
                        s * (0.42 + 0.7 * k),
                        1.3,
                        "#1E161E",
                        0.28,
                    )
            tete = trace(
                (1.8, -11.4),
                (2.6, -15.4, 0.2, -16.6),
                (-2.4, -17.0, -3.0, -14.8),
                (-3.2, -13.4, -2.2, -12.2),
                (-2.0, -11.6, -1.8, -11.0),
            )
            remplir(tete, degrade(-3, 0, 2.4, 0, "#C98E4E", or_, "#D99E4A"))
            for k in range(6):
                plume(
                    -0.4 + 0.4 * k,
                    -15.6 + 0.4 * k,
                    76 - 3 * k,
                    3.2,
                    0.5,
                    ("#FFD98A", "#D99E4A")[k % 2],
                )
            remplir(
                trace(
                    (-2.8, -15.4),
                    (-4.8, -15.5, -5.1, -13.6),
                    (-5.1, -12.8, -4.7, -12.3),
                    (-4.4, -13.3, -2.8, -13.5),
                ),
                degrade(-5, 0, -2.8, 0, "#2A2430", "#6E6A7E"),
            )
            remplir(
                trace(
                    (-2.6, -15.4),
                    (-3.5, -15.5, -3.6, -14.6),
                    (-3.2, -13.8, -2.6, -13.6),
                ),
                "#FFC83E",
            )
            ovale(-1.9, -14.9, 0.5, 0.48, "#F2A41E")
            ovale(-1.95, -14.9, 0.26, 0.28, "#120A10")
            courbe(-2.7, -15.6, -1.9, -15.8, -1.1, -15.3, nuit, 0.32)

    def cavalier(x, y, e):
        """Berkoutchi sur son cheval bai, tourné vers la gauche."""
        with repere(x, y, e, 0, -1):
            halo(1, 0.6, 19, 1.8, "#22402E", 200)
            bai, clair, noir = "#8E4A2C", "#C8784A", "#2E1C22"
            for pts, c in (
                ([(-7.8, -11), (-8.6, -6.6), (-6.8, -3.4), (-7.4, -0.5)], "#5E2E26"),
                ([(6.6, -11), (6.4, -6.4), (6.0, -3.4), (6.0, -0.5)], "#5E2E26"),
                ([(-9.8, -11.6), (-11.4, -7.0), (-10.4, -3.6), (-11.0, -0.5)], bai),
                ([(8.8, -11.4), (9.8, -6.8), (9.6, -3.4), (10.0, -0.5)], bai),
            ):
                jambe = lisser(pts, 7)
                remplir(
                    ruban(jambe, (2.1, 1.15, 0.7, 0.66)),
                    degrade(0, -11, 0, -1, c, mix(c, noir, 0.75)),
                )
                xb = pts[-1][0]
                remplir(
                    trace(
                        (xb - 0.8, -0.6),
                        (xb + 0.8, -0.6),
                        (xb + 1.2, 0.5),
                        (xb - 1.0, 0.5),
                    ),
                    "#1E1620",
                )
            remplir(
                trace(
                    (-12.0, -17.4),
                    (-16.0, -16.4, -16.4, -10, -15.0, -3.4),
                    (-13.0, -4.6, -12.6, -11, -11.2, -14.2),
                ),
                degrade(-16, 0, -11, 0, noir, "#5E3A34"),
            )
            corps = trace(
                (-12.2, -15),
                (-12.2, -19.4, -8.4, -20.0),
                (-3, -18.4, 3, -18.6),
                (6.2, -19.4, 8.0, -22.4),
                (9.8, -26.0, 11.4, -29.2),
                (12.2, -31.0, 14.0, -30.6),
                (16.8, -28.4, 19.6, -24.4),
                (20.6, -22.6, 19.4, -21.6),
                (17.6, -21.2, 16.4, -23.0),
                (15.4, -24.0, 14.6, -24.2),
                (14.0, -17.6, 11.2, -11.6),
                (8.6, -8.8, 3.4, -9.8),
                (-3, -10.0, -8.6, -9.2),
                (-11.6, -10, -12.2, -15),
            )
            remplir(corps, degrade(-8, -9, 6, -28, "#5E2E26", bai, clair))
            with decoupe(corps):
                halo(-9, -17.6, 4.4, 2.6, "#F2B484", 130)
                halo(0, -9.6, 12, 2.6, noir, 130)
            remplir(trace((11.0, -30.0), (11.4, -33.0), (13.0, -30.8)), bai)
            for i in range(12):  # crinière
                t = i / 11
                courbe(
                    11.8 - 5.0 * t,
                    -30.6 + 10.4 * t,
                    8.8 - 4.8 * t,
                    -30.0 + 10.8 * t,
                    7.6 - 4.4 * t,
                    -25.6 + 10.0 * t,
                    (noir, "#4E2E2E")[i % 2],
                    0.72,
                )
            courbe(12.4, -31.0, 14.4, -30.6, 14.6, -28.0, noir, 0.66)
            ovale(15.0, -27.3, 0.56, 0.52, "#140A10")
            ovale(15.15, -27.5, 0.18, 0.18, "#FFFFFF")
            ovale(19.0, -23.4, 0.36, 0.28, "#2A1418")
            trait(trace((15.2, -29.2), (13.8, -24.4), ferme=False), "#D9A43E", 0.42)
            trait(trace((17.6, -26.8), (16.0, -23.0), ferme=False), "#D9A43E", 0.42)
            ligne(14.4, -26.0, 17.0, -25.2, "#D9A43E", 0.36)
            for k in range(3):
                ovale(9.6 + 0.9 * k, -17.4 + 2.2 * k * 0.4, 0.5, 0.5, "#D9A43E")
            trait(
                trace((6.4, -19.0), (10.2, -15.0, 12.8, -16.4), ferme=False),
                "#C8322E",
                0.7,
            )
            # Tapis de selle brodé
            tapis = trace(
                (-7.4, -19.8),
                (-1, -20.6, 4.8, -19.0),
                (5.0, -11.4),
                (-1.4, -10.0, -7.8, -11.4),
            )
            remplir(tapis, "#0E7E9E")
            trait(tapis, "#FFC83E", 0.6)
            for k in range(3):
                volute(-4.8 + 3.4 * k, -13.2, 0.42, "#FFC83E")
            # Cavalier : pelisse bordée de fourrure
            botte = trace(
                (-2.4, -18),
                (1.4, -16.4, 2.4, -11),
                (2.0, -7.4),
                (4.6, -6.6),
                (4.4, -5.6),
                (0.0, -5.6),
                (-0.4, -10.6),
                (-3.4, -13),
            )
            remplir(botte, degrade(0, -18, 0, -6, "#5E3A2E", "#2E1E24"))
            manteau = trace(
                (-4.4, -31.4),
                (-0.4, -33.0, 3.4, -31.2),
                (4.6, -25, 4.4, -19.4),
                (2.2, -14.4, -1.0, -14.6),
                (-6.4, -15.4, -7.0, -19.0),
                (-6.4, -26, -4.4, -31.4),
            )
            remplir(manteau, degrade(-7, 0, 5, 0, "#5E1E2E", "#A82E3E", "#D24E4E"))
            with decoupe(manteau):
                for k in range(6):
                    volute(
                        -4.6 + 2.0 * (k % 3) * 1.6,
                        -28.0 + 7.4 * (k // 3),
                        0.44,
                        "#FFC83E",
                    )
            for px, py, r in (
                (-6.4, -15.6, 1.0),
                (-4.6, -15.0, 1.1),
                (-2.6, -14.8, 1.1),
                (-0.6, -14.8, 1.1),
                (1.4, -15.4, 1.1),
                (3.0, -16.8, 1.0),
            ):
                ovale(px, py, r, 0.8 * r, "#F2E2CC")
            remplir(
                trace(
                    (-6.6, -21.2),
                    (-1, -20.0, 4.6, -21.2),
                    (4.6, -19.8),
                    (-1, -18.6, -6.8, -19.8),
                ),
                "#6E3A2A",
            )
            ovale(-0.4, -20.0, 1.0, 0.8, "#FFC83E")
            # Bras tendu, gant de cuir
            remplir(
                ruban(
                    lisser([(1.6, -29.6), (8.0, -30.6), (12.2, -35.0)], 7),
                    (2.1, 1.8, 1.4),
                ),
                degrade(0, -36, 0, -28, "#D24E4E", "#8E2434"),
            )
            gant = trace(
                (10.6, -34.6),
                (12.4, -38.6, 14.6, -39.6),
                (17.2, -40.0, 17.0, -38.0),
                (16.6, -36.0, 13.6, -33.0),
            )
            remplir(gant, degrade(11, -34, 17, -40, "#8E5A36", "#C98E5A", "#E2B07A"))
            with repere(12.0, -34.0, 1, -48):
                ovale(0, 0, 0.85, 2.0, "#F2E2CC")
            remplir(
                ruban(
                    lisser([(-3.0, -29.4), (-1.6, -25.0), (3.6, -23.4)], 7),
                    (1.9, 1.7, 1.1),
                ),
                degrade(0, -30, 0, -22, "#A82E3E", "#7E1E2E"),
            )
            ovale(4.2, -23.4, 0.95, 0.85, "#5E3A2E")
            courbe(4.6, -23.6, 10, -22.4, 16.0, -23.6, "#D9A43E", 0.26)
            # Tête et tymaq de renard
            peau = "#D99E74"
            with repere(0.2, -32.6, 1.14):
                remplir(rect(-1.0, -1.4, 1.8, 2.4), mix(peau, "#5E2E1E", 0.35))
                visage = trace(
                    (-2.0, -3.6),
                    (-2.0, -5.6, 0.4, -5.8),
                    (2.3, -5.6, 2.3, -3.6),
                    (2.9, -2.9, 2.2, -2.5),
                    (2.2, -0.9, 1.2, 0.2),
                    (0.2, 0.9, -0.9, 0.2),
                    (-2.0, -1.0, -2.0, -3.6),
                )
                remplir(
                    visage,
                    degrade(-2, 0, 2.6, 0, mix(peau, "#8E4E36", 0.35), peau, "#F2C49A"),
                )
                remplir(
                    trace(
                        (-1.4, -1.4),
                        (0.2, -0.9, 2.1, -1.5),
                        (2.0, 0.2, 1.0, 1.4),
                        (-0.6, 1.0, -1.4, -1.4),
                    ),
                    "#E9E2E2",
                )
                courbe(0.9, -1.3, 1.5, -1.0, 2.0, -1.4, "#A84E3E", 0.26)
                ovale(1.35, -3.3, 0.27, 0.27, "#241418")
                courbe(0.7, -4.0, 1.4, -4.4, 2.1, -4.0, "#E9E2E2", 0.3)
                # Bonnet de velours bordé de renard, rabats sur les joues
                remplir(
                    trace(
                        (-2.5, -4.6),
                        (-2.4, -8.6, 0.1, -9.4),
                        (2.8, -8.6, 2.7, -4.8),
                        (0.2, -5.8, -2.5, -4.6),
                    ),
                    degrade(-2, 0, 3, 0, "#7E1E2E", "#D2404A"),
                )
                ligne(0.1, -9.2, 0.3, -5.8, rgba("#FFC83E", 200), 0.24)
                fourrure = trace(
                    (3.0, -4.4),
                    (3.5, -6.0, 2.4, -6.7),
                    (0.0, -7.3, -2.4, -6.6),
                    (-4.0, -5.8, -3.6, -3.2),
                    (-3.4, -0.6, -2.0, 0.9),
                    (-0.9, 0.7, -1.1, -1.2),
                    (-1.4, -3.4, -0.6, -4.6),
                    (1.4, -5.0, 3.0, -4.4),
                )
                remplir(fourrure, degrade(-3.6, -2, 2, -6, "#B9622E", "#F2A45E"))
                with decoupe(fourrure):
                    pelage(
                        [(-2.4, 0), (-2.4, -3.4), (-0.8, -5.8), (2.4, -5.6)],
                        1.0,
                        0.8,
                        0.2,
                        -0.5,
                        ("#FFE2BE", "#8E4A26"),
                        0.11,
                        4,
                        90,
                    )

    def volute(x, y, e, c):
        """Double corne de bélier, motif koshkar-muiz."""
        with repere(x, y, e):
            for s in (-1, 1):
                trait(
                    trace(
                        (0, 2.4),
                        (0, -0.6),
                        (s * 0.2, -3.2, s * 2.2, -3.0),
                        (s * 4.0, -2.6, s * 3.6, -0.9),
                        (s * 3.0, 0.4, s * 1.9, -0.4),
                        (s * 1.5, -1.3, s * 2.4, -1.4),
                        ferme=False,
                    ),
                    c,
                    0.74,
                )
            ovale(0, 2.6, 0.62, 0.62, c)

    # 1.6 -- Saïga, tulipes et pommes ------------------------------------------

    def saiga(x, y, e):
        sable, clair, ombre = "#E2B47A", "#FFF0D6", "#A8764E"
        with repere(x, y, e):
            halo(0, 0.4, 12, 1.2, "#22402E", 190)
            for pts, l in (
                (
                    [(-6.6, -12), (-7.6, -7.4), (-5.8, -4), (-6.4, -0.4)],
                    (2.2, 1.0, 0.56, 0.52),
                ),
                (
                    [(5.0, -11), (4.4, -6.6), (4.8, -3.4), (4.2, -0.4)],
                    (1.6, 0.8, 0.54, 0.5),
                ),
            ):
                remplir(ruban(lisser(pts, 7), l), ombre)
                ovale(pts[3][0] + 0.2, -0.1, 0.72, 0.4, "#3A2A2E")
            corps = trace(
                (-10.4, -14.6),
                (-10.4, -18.6, -6.4, -18.8),
                (0, -17.8, 5.4, -18.8),
                (9.6, -19.2, 9.4, -14.6),
                (8.8, -10.6, 4.6, -10.0),
                (-2, -9.0, -6.8, -10.0),
                (-10.2, -10.6, -10.4, -14.6),
            )
            remplir(corps, degrade(0, -19, 0, -9, "#F6D09A", sable, clair))
            with decoupe(corps):
                pelage(
                    [(-9, -15), (0, -15), (8, -15)],
                    3.8,
                    1.0,
                    -1,
                    0.3,
                    ("#FFDCA8", "#D2A06A"),
                    0.11,
                    3,
                    160,
                )
            plume(-10.0, -17.0, 128, 3.0, 0.9, clair)
            for pts, l in (
                (
                    [(-8.4, -13), (-10.0, -7.6), (-8.4, -4), (-9.2, -0.4)],
                    (2.8, 1.25, 0.62, 0.56),
                ),
                (
                    [(7.4, -12), (7.8, -7), (7.4, -3.4), (7.8, -0.4)],
                    (2.1, 0.95, 0.58, 0.54),
                ),
            ):
                remplir(
                    ruban(lisser(pts, 7), l), degrade(0, -13, 0, 0, sable, "#F2CE9E")
                )
                ovale(pts[3][0] + 0.25, -0.05, 0.82, 0.46, "#3A2A2E")
            encolure = trace(
                (3.6, -18.6),
                (6.4, -21.6, 8.6, -25.0),
                (12.6, -25.4, 13.4, -21.8),
                (12.4, -16.4, 9.2, -12.0),
                (5.4, -12.8, 3.6, -18.6),
            )
            remplir(encolure, degrade(4, 0, 13, 0, sable, "#F2CE9E", clair))
            remplir(
                trace((9.0, -25.0), (6.8, -27.0, 5.4, -25.8), (6.4, -24.0, 8.8, -23.8)),
                degrade(5, 0, 9, 0, "#F2B4A0", sable),
            )
            # Cornes annelées, couleur de cire
            for dx, s, c1, c2 in (
                (1.7, 1, "#C98E4E", "#E9BE7E"),
                (0, -1, "#F2BE6E", "#FFE9B4"),
            ):
                axe = lisser(
                    [
                        (10.4 + dx, -26.6),
                        (10.3 + dx + 0.9 * s, -29.0),
                        (10.3 + dx + 1.5 * s, -31.4),
                        (10.2 + dx + 0.8 * s, -33.8),
                        (10.2 + dx + 1.0 * s, -35.6),
                    ],
                    8,
                )
                larg = (0.82, 0.78, 0.66, 0.46, 0.12)
                remplir(ruban(axe, larg), degrade(0, -26, 0, -36, c1, c2, "#5E3E2E"))
                for k in range(2, len(axe) - 7, 2):
                    ligne(
                        axe[k][0] - 0.8,
                        axe[k][1] + 0.1,
                        axe[k][0] + 0.8,
                        axe[k][1] - 0.1,
                        rgba("#7E4E2A", 150),
                        0.24,
                    )
            # Tête au nez en trompe
            tete = trace(
                (8.4, -24.6),
                (8.8, -27.8, 11.8, -27.4),
                (14.6, -27.0, 16.6, -24.6),
                (19.4, -23.4, 19.8, -20.4),
                (19.8, -18.0, 17.8, -17.6),
                (16.0, -17.6, 15.4, -19.0),
                (12.6, -19.4, 10.6, -20.6),
                (8.4, -21.8, 8.4, -24.6),
            )
            remplir(tete, degrade(8, -27, 19, -18, "#F6D09A", sable, "#D9A878"))
            with decoupe(tete):
                for k in range(4):  # plis de la trompe
                    courbe(
                        15.6 + 0.8 * k,
                        -25.4 + 0.7 * k,
                        17.4 + 0.6 * k,
                        -22.4,
                        16.0 + 0.7 * k,
                        -18.4,
                        rgba(ombre, 120),
                        0.24,
                    )
                halo(17.8, -19, 2.4, 1.6, "#FFF0D6", 170)
            ovale(18.2, -18.8, 0.86, 0.6, "#5E3A3A")
            ovale(16.9, -18.6, 0.5, 0.42, "#5E3A3A")
            ovale(12.6, -24.6, 0.76, 0.7, "#2A1A1E")
            ovale(12.8, -24.85, 0.24, 0.24, "#FFFFFF")
            courbe(11.6, -25.0, 12.6, -25.8, 13.6, -25.0, ombre, 0.24)

    def tulipe(x, y, r, pied, c):
        courbe(x, y, x + 0.5, (y + pied) / 2, x, pied, "#4E8E4E", r * 0.2)
        for a, k in ((-122, 0.74), (-58, 0.66)):
            feuille(x, pied, a, (pied - y) * k, r * 0.6, "#3E8E54", "#B4E08A")
        clair, sombre = mix(c, "#FFFFFF", 0.42), mix(c, "#4A0A1E", 0.36)
        for s in (-1, 1):
            remplir(
                trace(
                    (x, y + r * 0.2),
                    (x + s * r * 1.3, y + r * 0.1, x + s * r * 1.05, y - r * 1.0),
                    (x + s * r * 0.98, y - r * 1.5, x + s * r * 0.86, y - r * 1.8),
                    (x + s * r * 0.1, y - r * 1.4, x, y + r * 0.2),
                ),
                degrade(x - r, 0, x + r, 0, c, sombre),
            )
        remplir(
            trace(
                (x, y + r * 0.3),
                (x - r * 0.95, y - r * 0.1, x - r * 0.52, y - r * 1.2),
                (x - r * 0.3, y - r * 1.6, x, y - r * 1.95),
                (x + r * 0.3, y - r * 1.6, x + r * 0.52, y - r * 1.2),
                (x + r * 0.95, y - r * 0.1, x, y + r * 0.3),
            ),
            degrade(x - r * 0.6, 0, x + r * 0.6, 0, clair, c, sombre),
        )

    def premier_plan():
        alea = random.Random(16)
        remplir(
            trace((-2, 84), (20, 80.6, 46, 84), (74, 87, 102, 83), (102, 96), (-2, 96)),
            degrade(0, 82, 0, 95, "#A8BE5E", "#4E9252", "#1E5E46"),
        )
        herbes(
            320,
            (-1, 85, 101, 95),
            3.6,
            ("#D9DC7E", "#6EA850", "#2F7E4A", "#F6F0AE"),
            alea,
            0.4,
        )

    def fleurs():
        for x, y, r, c in (
            (2.6, 85.6, 1.7, "#E8342E"),
            (8, 88.6, 1.6, "#F2B41E"),
            (30.6, 86.8, 1.7, "#E8342E"),
            (35.4, 89.0, 1.6, "#F2722E"),
            (40.6, 87.0, 1.7, "#F2B41E"),
            (13.4, 90.8, 1.4, "#F2722E"),
            (45.6, 90.0, 1.5, "#E8342E"),
            (25.6, 91.0, 1.3, "#F2B41E"),
            (97, 88.4, 1.6, "#E8342E"),
            (92.4, 90.6, 1.4, "#F2B41E"),
        ):
            tulipe(x, y, r, 95.4, c)
        for x, y, r, c1, c2 in (
            (52.6, 92.0, 2.0, "#E8342E", "#8E0E2A"),
            (56.6, 92.6, 1.9, "#F2A43E", "#C8322E"),
        ):  # pommes d'Almaty
            forme = trace(
                (x, y - r * 0.8),
                (x - r * 0.5, y - r * 1.1, x - r, y - r * 0.6),
                (x - r * 1.3, y + r * 0.7, x - r * 0.3, y + r),
                (x, y + r * 0.9, x + r * 0.3, y + r),
                (x + r * 1.3, y + r * 0.7, x + r, y - r * 0.6),
                (x + r * 0.5, y - r * 1.1, x, y - r * 0.8),
            )
            ovale(x + 0.3, y + r, r * 1.1, 0.4, rgba("#122E22", 130))
            remplir(
                forme,
                radial(
                    x - r * 0.4, y - r * 0.5, r * 1.9, mix(c1, "#FFFFFF", 0.45), c1, c2
                ),
            )
            courbe(
                x,
                y - r * 0.75,
                x + 0.1,
                y - r * 1.2,
                x + 0.5,
                y - r * 1.5,
                "#5E3A2E",
                0.3,
            )
            feuille(x + 0.2, y - r * 1.15, -24, 2.0, 0.6, "#4E9E4E", "#C4EA8E")

    def koshkar_muiz():
        remplir(rect(-1, 94.4, 102, 7), degrade(0, 94, 0, 100, "#00A4BC", "#007E9E"))
        for y in (94.4, 99.6):
            remplir(rect(-1, y, 102, 0.45), "#FFD23E")
        for i in range(12):
            x = 4.2 + 8.35 * i
            volute(x, 97.0, 0.72, "#FFE04E")
            with repere(x + 4.17, 97.3, 1, 180):
                volute(0, 0, 0.46, "#FFF6C8")

    # 1.7 -- Drapeau -----------------------------------------------------------

    def drapeau():
        l, h = 21.0, 10.5
        or_ = "#FFEC2D"
        with cadre_drapeau(l, h):
            painter.fillRect(QRectF(0, 0, l, h), QColor("#00ABC2"))
            with repere(0, 0, l / 1000):
                for i in range(32):
                    with repere(540.2, 210, 1, i * 11.25):
                        remplir(
                            trace(
                                (0, -76.4),
                                (-6, -77, -5.6, -84),
                                (-3, -96, 0, -105),
                                (3, -96, 5.6, -84),
                                (6, -77, 0, -76.4),
                            ),
                            or_,
                        )
                ovale(540.2, 210, 67.3, 67.3, or_)
                for s in (-1, 1):  # aigle des steppes
                    aile = trace(
                        (540, 336),
                        (540 + s * 60, 330, 540 + s * 104, 290),
                        (540 + s * 134, 262, 540 + s * 138, 222),
                        (540 + s * 152, 262, 540 + s * 154, 236),
                        (540 + s * 146, 300, 540 + s * 96, 336),
                        (540 + s * 60, 356, 540, 352),
                    )
                    remplir(aile, or_)
                remplir(
                    trace(
                        (500, 338),
                        (520, 322, 548, 336),
                        (590, 344, 620, 372),
                        (590, 392, 552, 380),
                        (516, 376, 500, 338),
                    ),
                    or_,
                )
                remplir(
                    trace((548, 372), (590, 366, 622, 360), (600, 386, 560, 390)), or_
                )
                for k in range(7):  # ornement national
                    y = 42 + 69.3 * k
                    for s in (-1, 1):
                        trait(
                            trace(
                                (62, y + 30),
                                (62 + s * 4, y - 12, 62 + s * 22, y - 8),
                                (62 + s * 30, y + 6, 62 + s * 14, y + 10),
                                ferme=False,
                            ),
                            or_,
                            6,
                        )
                    ligne(62, y - 24, 62, y + 32, or_, 5)

    # 1.8 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        soyouz(66, 13.4, 0.74)
        tian_shan()
        astana()
        volee(((52, 25, 0.7), (56, 22.6, 0.5), (38, 26, 0.5)), "#4E6E8E")
        steppe()
        premier_plan()
        cavalier(80, 91.6, 0.98)
        aigle(65.0, 52.9, 0.94)
        saiga(17, 91.0, 0.94)
        fleurs()
        koshkar_muiz()
        assombrir_bords("#0A2E4E", 90)
        drapeau()
    finally:
        painter.restore()
