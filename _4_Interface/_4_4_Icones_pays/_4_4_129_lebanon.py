################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.129 – Liban                                                              #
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


def draw_lebanon_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    Fin de jour au Liban : un cèdre millénaire étend ses étages devant le mont Liban
    enneigé, entre les rochers de Raouché battus par la Méditerranée et les colonnes
    du temple de Bacchus à Baalbek. Un navire phénicien passe au large, des danseurs
    mènent la dabké près d'une dame coiffée du tantour et une hyène rayée s'avance
    parmi les cyclamens, sur une frise de murex et de pourpre.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 450))
    SOLEIL = (30.0, 32.0)
    # Contour du cèdre du drapeau, en unités de 2880 x 1920
    CEDRE = [
        (1426, 480),
        (1307, 609),
        (1349, 611),
        (1248, 683),
        (1284, 687),
        (1291, 709),
        (1108, 833),
        (1119, 846),
        (1191, 835),
        (1205, 879),
        (1031, 1017),
        (1071, 1031),
        (1138, 998),
        (1157, 1041),
        (1000, 1161),
        (960, 1168),
        (1006, 1189),
        (1150, 1128),
        (1194, 1135),
        (1138, 1189),
        (1014, 1231),
        (1042, 1254),
        (1116, 1246),
        (1262, 1187),
        (1312, 1215),
        (1316, 1265),
        (1284, 1323),
        (1134, 1440),
        (1359, 1340),
        (1432, 1345),
        (1510, 1422),
        (1504, 1381),
        (1578, 1391),
        (1635, 1440),
        (1663, 1439),
        (1543, 1304),
        (1539, 1208),
        (1558, 1175),
        (1647, 1199),
        (1784, 1204),
        (1891, 1266),
        (1921, 1252),
        (1740, 1117),
        (1770, 1089),
        (1845, 1116),
        (1885, 1109),
        (1770, 1008),
        (1695, 988),
        (1840, 954),
        (1697, 903),
        (1702, 887),
        (1805, 889),
        (1584, 732),
        (1601, 716),
        (1716, 733),
        (1614, 666),
        (1673, 660),
        (1587, 598),
        (1484, 562),
    ]
    JOURS = [
        [(1319, 662), (1336, 669), (1309, 692)],
        [(1478, 677), (1493, 699), (1462, 697)],
        [(1541, 682), (1545, 706), (1521, 714), (1517, 692)],
        [(1432, 682), (1440, 708), (1401, 721), (1388, 704)],
        [(1361, 715), (1358, 745), (1321, 766), (1312, 750)],
        [(1493, 776), (1488, 810), (1468, 803)],
        [(1439, 778), (1452, 788), (1438, 802), (1401, 793)],
        [(1555, 794), (1588, 811), (1581, 834), (1557, 837), (1523, 819)],
        [(1298, 799), (1324, 807), (1296, 841), (1278, 810)],
        [(1232, 809), (1272, 848), (1253, 857), (1214, 829)],
        [(1628, 870), (1648, 883), (1633, 908), (1605, 891)],
        [(1330, 916), (1356, 931), (1349, 945)],
        [(1446, 919), (1470, 946), (1464, 970), (1434, 950)],
        [(1224, 967), (1267, 989), (1186, 1017), (1167, 977)],
        [(1632, 1027), (1657, 1043), (1632, 1068), (1581, 1055)],
        [(1717, 1046), (1743, 1065), (1717, 1097), (1673, 1081)],
        [(1292, 1072), (1318, 1091), (1309, 1132)],
        [(1411, 1081), (1449, 1090), (1436, 1112), (1421, 1131)],
        [(1356, 1092), (1376, 1103), (1374, 1126)],
    ]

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

    # 1.2 -- Ciel, mer et montagne ---------------------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 62),
            degrade(0, 0, 0, 58, "#1E5EC0", "#5EAAE6", "#C4E2EC", "#FFE0AE", "#FFC98A"),
        )
        halo(*SOLEIL, 48, 34, "#FFF4BE", 235)
        rayons(*SOLEIL, 30, 118, "#FFFCDE", 42)
        ovale(*SOLEIL, 5.4, 5.4, "#FFFEF0")
        alea = random.Random(1943)
        for x, y, l, h in ((46, 9, 11, 2.8), (86, 9, 13, 3.0), (10, 27, 9, 2.0)):
            nuage(x, y, l, h, "#FFFFFF", "#FFEACE", "#9EB8E0", alea, 28)

    def mont_liban():
        alea = random.Random(3088)
        montagne(
            [
                (36, 57),
                (46, 46),
                (53, 49),
                (63, 36),
                (71, 41),
                (81, 31),
                (90, 38),
                (99, 33),
                (108, 40),
            ],
            66,
            "#B49EC0",
            "#7A6CAA",
            alea,
            ("#FFFFFF", "#BCC4EE"),
            44,
        )
        halo(82, 62, 40, 7, "#FFEBC8", 170)

    def mer():
        alea = random.Random(81)
        remplir(
            rect(-1, 54, 72, 26),
            degrade(0, 54, 0, 78, "#FFE2AE", "#7EC8DA", "#2E8EC4", "#1E5EA4"),
        )
        reflets(SOLEIL[0], 54.4, 76, ("#FFFFFF", "#FFF0BE", "#FFD898"), alea, 170, 1.5)
        vagues(55, 77, ("#FFFFFF", "#CFF2F6", "#1E6EB0"), alea, 190, -1, 70)

    def raouche():
        """La grande arche et l'aiguille des rochers aux Pigeons."""
        alea = random.Random(5)
        arche = trace(
            (1.0, 70),
            (0.6, 60),
            (2.4, 51.6),
            (4.8, 48.2, 9.4, 48.4),
            (14.8, 47.4, 17.0, 50.4),
            (18.6, 58),
            (18.4, 70),
            (12.8, 70),
            (13.2, 63.6),
            (11.8, 58.4, 9.4, 59.0),
            (7.0, 60.0, 7.2, 70),
        )
        aiguille = trace(
            (22.6, 70),
            (22.8, 60),
            (24.4, 53.0, 26.4, 52.6),
            (28.6, 54.0, 29.0, 61),
            (30.4, 70),
        )
        for bloc, x1, x2, h in ((arche, 0, 19, 48), (aiguille, 22, 31, 52)):
            remplir(
                bloc,
                (
                    degrade(x1, 0, x2, 0, "#E9B48A", "#FFE6BC", "#F2C492")
                    if x1
                    else degrade(x1, 0, x2, 0, "#C8906E", "#F6D2A2", "#FFF0CC")
                ),
            )
            with decoupe(bloc):
                for k in range(13):
                    y = h + 1.8 * k + alea.uniform(-0.3, 0.3)
                    courbe(
                        x1,
                        y,
                        (x1 + x2) / 2,
                        y + alea.uniform(-0.9, 0.9),
                        x2,
                        y + 0.4,
                        rgba(alea.choice(("#8E5A5E", "#FFFAE2", "#B87A62")), 90),
                        alea.uniform(0.16, 0.6),
                    )
                for _ in range(nombre(34)):
                    x, y = alea.uniform(x1, x2), alea.uniform(h, 69)
                    courbe(x, y, x + 0.4, y + 1.4, x, y + 3, rgba("#7E4E62", 80), 0.22)
            for _ in range(nombre(26)):
                x = alea.uniform(x1 + 3, x2 - 2.4)
                courbe(
                    x - 0.7,
                    h + 1.4,
                    x,
                    h - 0.4,
                    x + 0.7,
                    h + 1.4,
                    alea.choice(("#5E9A4E", "#A8C46A", "#3E7A4E")),
                    0.62,
                )
        for x1, x2 in ((-0.4, 7.8), (12.0, 19.4), (21.8, 31.2)):
            for k in range(3):
                courbe(
                    x1 - 0.4 * k,
                    69.4 + 0.6 * k,
                    (x1 + x2) / 2,
                    71.0 + 0.6 * k,
                    x2 + 0.4 * k,
                    69.4 + 0.6 * k,
                    rgba("#FFFFFF", 230 - 60 * k),
                    0.5,
                )

    def navire(x, y, e):
        """Navire marchand phénicien, proue à tête de cheval."""
        bois = degrade(0, -4, 0, 1.6, "#D98E52", "#9E5432", "#5E2E2E")
        with repere(x, y, e):
            ligne(0, -2, 0, -17.6, "#6E3E2A", 0.62)
            voile = trace(
                (-6.8, -15.8),
                (0, -17.0, 6.8, -15.8),
                (8.6, -10, 6.4, -4.8),
                (0, -3.0, -6.4, -4.8),
                (-4.6, -10, -6.8, -15.8),
            )
            remplir(voile, degrade(-7, 0, 8, 0, "#FFFFFF", "#FFEBCB", "#D9B0A8"))
            with decoupe(voile):
                for k in range(4):
                    courbe(
                        -5.6 + 3.7 * k,
                        -17.4,
                        -3.4 + 3.7 * k,
                        -10,
                        -5.4 + 3.7 * k,
                        -3,
                        "#8E1E5E",
                        1.0,
                    )
            ligne(-7.4, -15.8, 7.4, -15.8, "#6E3E2A", 0.5)
            coque = trace(
                (-11.4, -9.6),
                (-12.4, -3.6, -9.0, -1.0),
                (-6.0, 1.4, 0, 1.4),
                (6.6, 1.4, 9.4, -1.2),
                (12.0, -3.8, 11.0, -7.6),
                (9.4, -3.8, 6.4, -3.0),
                (0, -1.8, -7.0, -3.2),
                (-9.8, -4.6, -10.2, -9.0),
            )
            remplir(coque, bois)
            for k in range(8):
                ovale(
                    -6.0 + 1.75 * k,
                    -1.4 + 0.02 * (k - 4) ** 2 - 0.2,
                    0.72,
                    0.72,
                    ("#FFD26A", "#C8264E")[k % 2],
                )
                ligne(-6.0 + 1.75 * k, 0.2, -7.6 + 1.75 * k, 2.4, "#8E5A3E", 0.17)
            tete = trace(
                (10.2, -6.6),
                (10.4, -9.6, 12.0, -10.4),
                (12.6, -11.4),
                (13.0, -10.2),
                (14.8, -8.6),
                (14.2, -7.8),
                (12.4, -8.4),
                (12.0, -6.6, 11.2, -5.6),
            )
            remplir(tete, "#C8783E")
            ovale(12.5, -9.4, 0.22, 0.22, "#2A1420")
            for k in range(5):
                courbe(
                    -9 + 4.4 * k,
                    1.8,
                    -7 + 4.4 * k,
                    1.0,
                    -5 + 4.4 * k,
                    1.8,
                    "#FFFFFF",
                    0.28,
                )

    # 1.3 -- Baalbek -----------------------------------------------------------

    def baalbek(x, base, e):
        pierre = ("#FFF2D2", "#F2C898", "#C48E7E", "#8E6480")
        with repere(x, base, e):
            for k in range(4):
                remplir(
                    rect(-15.4 + 0.7 * k, -0.9 * (k + 1), 30.8 - 1.4 * k, 1.0),
                    degrade(-15, 0, 15, 0, *pierre),
                )
            remplir(
                rect(-11, -17.4, 22, 13.8), degrade(-11, 0, 11, 0, "#B0787E", "#7E5478")
            )
            remplir(
                trace((-2.6, -3.6), (-2.6, -11.4), (2.6, -11.4), (2.6, -3.6)), "#4A2E54"
            )
            for k in range(8):  # colonnes corinthiennes
                px = -12.4 + 3.54 * k
                haut = -17.6
                remplir(
                    trace(
                        (px - 0.95, -3.6),
                        (px - 0.8, haut),
                        (px + 0.8, haut),
                        (px + 0.95, -3.6),
                    ),
                    degrade(px - 0.9, 0, px + 0.9, 0, *pierre),
                )
                for d in (-0.35, 0.1, 0.5):
                    ligne(
                        px + d,
                        -4.2,
                        px + d * 0.9,
                        haut + 0.4,
                        rgba("#8E5A5E", 110),
                        0.12,
                    )
                remplir(
                    trace(
                        (px - 0.8, haut),
                        (px - 1.3, haut - 1.6),
                        (px + 1.3, haut - 1.6),
                        (px + 0.8, haut),
                    ),
                    "#FFE9C0",
                )
                for d in (-0.7, 0, 0.7):
                    courbe(
                        px + d * 0.6,
                        haut,
                        px + d,
                        haut - 0.6,
                        px + d * 1.3,
                        haut - 1.3,
                        "#C48E6E",
                        0.2,
                    )
                remplir(rect(px - 1.15, -4.2, 2.3, 0.7), "#FFE9C0")
            remplir(rect(-14.0, -21.4, 28, 2.3), degrade(-14, 0, 14, 0, *pierre))
            for k in range(17):
                ovale(-13.2 + 1.65 * k, -20.2, 0.36, 0.36, "#C48E6E")
            for y in (-21.4, -19.4):
                remplir(rect(-14.4, y - 0.3, 28.8, 0.5), "#FFF2D2")
            fronton = trace(
                (-14.4, -21.6),
                (-6, -25.6),
                (-2.6, -27.4),
                (0.6, -26.2),
                (2.4, -27.0),
                (7.0, -24.8),
                (8.8, -23.2),
                (14.4, -21.6),
            )
            remplir(fronton, degrade(-14, 0, 14, 0, *pierre))
            trait(
                trace((-14.2, -21.8), (-6, -25.8), (-2.6, -27.6), ferme=False),
                "#FFF6DC",
                0.5,
            )

    def terrasses():
        alea = random.Random(1840)
        remplir(
            trace(
                (50, 70),
                (56, 57.6, 72, 54.6),
                (88, 51.6, 102, 53.4),
                (102, 72),
                (50, 72),
            ),
            degrade(0, 52, 0, 68, "#B4A6B8", "#A2AE8E", "#8EA868"),
        )
        for _ in range(nombre(90)):
            x = alea.uniform(58, 101)
            y = alea.uniform(57.6 - 4.2 * min(1, (x - 56) / 22), 66)
            ovale(
                x,
                y,
                0.8,
                0.5,
                rgba(alea.choice(("#6E8E6E", "#C4C494", "#5E7E72")), 170),
            )
        remplir(
            trace(
                (43, 82),
                (46, 70, 58, 66.0),
                (70, 61.6, 84, 62.6),
                (94, 61.4, 102, 62.4),
                (102, 90),
                (43, 90),
            ),
            degrade(0, 61, 0, 84, "#E2D28A", "#A8B464", "#5E8A54"),
        )
        for k in range(4):  # murets et vignes
            y = 66.4 + 2.9 * k
            courbe(58 - 3.4 * k, y + 1.4, 78, y - 2.0, 102, y - 0.4, "#D9BE96", 0.62)
            for i in range(24):
                x = 59 - 3.4 * k + 2.5 * i + alea.uniform(-0.5, 0.5)
                if x < 101:
                    yy = (
                        y
                        - 0.5
                        - 1.2 * math.sin(math.pi * min(1, max(0, (x - 44) / 62)))
                    )
                    ovale(
                        x,
                        yy,
                        0.95,
                        0.72,
                        alea.choice(("#4E8A4A", "#7EAE56", "#3E7048")),
                    )
        for x, y in ((99, 67.6), (68.6, 68.4)):
            feuillu(x, y, 2.4, 2.0, "#5E7A5E", "#8EA878", "#D2DCA4", alea, 0.6)

    # 1.4 -- Le cèdre ----------------------------------------------------------

    def sol():
        alea = random.Random(12)
        remplir(
            trace(
                (-2, 78.4),
                (18, 73.6, 40, 75.4),
                (70, 78.6, 102, 73.8),
                (102, 96),
                (-2, 96),
            ),
            degrade(0, 74, 0, 95, "#F2DE98", "#C4BE66", "#6E9A4E", "#2E6A4E"),
        )
        for x, y, rx, ry in (
            (38, 79.4, 2.6, 1.4),
            (65, 80.4, 3.2, 1.7),
            (98, 79.0, 3.6, 2.0),
            (71, 82, 1.8, 1.0),
        ):
            rocher(x, y, rx, ry, "#FFF6E2", "#D9C2B4", "#8E7A92", alea)
        herbes(
            330,
            (-1, 78, 101, 94),
            2.8,
            ("#F6EBA0", "#8EB44E", "#3E8A4E", "#E2CE74"),
            alea,
            0.3,
        )

    def etage(x, y, l, h, alea):
        """Plateau de feuillage horizontal, bord inférieur plat."""
        pts = [(x - l, y)]
        n = max(6, int(l * 0.9))
        for i in range(1, n):
            t = i / n
            dome = h * (0.35 + 0.65 * math.sin(math.pi * t)) * alea.uniform(0.75, 1.15)
            pts.append((x - l + 2 * l * t, y - dome))
        pts.append((x + l, y))
        bas = [
            (x + l * (0.8 - 1.6 * k / 6), y + alea.uniform(0.2, 1.0)) for k in range(7)
        ]
        remplir(trace(*lisser(pts, 5), *bas), "#1E4E42")
        for _ in range(nombre(l * h * 3.4)):
            t = alea.uniform(-0.98, 0.98)
            v = alea.random()
            py = y + 0.6 - v * h * (0.4 + 0.75 * math.cos(t * 1.45))
            c = ("#2E6E4A", "#4E9250", "#8EBE5A", "#D2DE7A")[
                min(3, int(v * 3.1 + alea.uniform(0, 0.9)))
            ]
            r = alea.uniform(0.6, 1.05)
            courbe(
                x + l * t - r,
                py + 0.25,
                x + l * t,
                py - 0.7,
                x + l * t + r,
                py + 0.25,
                c,
                alea.uniform(0.36, 0.6),
            )

    def cedre(x, y, e):
        alea = random.Random(5000)
        sombre, moyen, clair = "#4E2E32", "#8E5E4A", "#D9A06E"
        with repere(x, y, e):
            halo(2, 0.6, 21, 2.0, "#2E4A3A", 210)
            for a, b, c, w in (
                ((-1, -18), (-10, -21), (-19, -21.6), 1.7),
                ((1, -20), (11, -23), (20, -23.6), 1.7),
                ((0, -26), (-8, -30), (-15, -30.6), 1.3),
                ((0.6, -27), (8, -31), (15.6, -32.0), 1.3),
                ((0, -34), (-5, -37), (-9.6, -38), 0.9),
                ((0.4, -34), (5, -37.6), (10, -39), 0.9),
            ):
                branche(
                    [a, b, c], (w * 1.6, w, w * 0.5), sombre, moyen, clair, int(w * 10)
                )
            tronc = trace(
                (-7.6, 0.4),
                (-3.6, -1.6, -3.2, -7),
                (-2.8, -14, -2.6, -20),
                (-1.2, -32, -0.6, -42),
                (0.6, -42),
                (1.4, -32, 2.8, -20),
                (3.0, -12, 3.8, -6),
                (4.6, -1.4, 8.8, 0.6),
                (4.4, 0.2, 2.6, 1.0),
                (0, 0.2, -2.6, 1.1),
                (-4.6, 0, -7.6, 0.4),
            )
            remplir(tronc, degrade(-4, 0, 4, 0, clair, moyen, sombre))
            with decoupe(tronc):
                for _ in range(nombre(60)):
                    px, py = alea.uniform(-4, 4), alea.uniform(-24, 0)
                    courbe(
                        px,
                        py,
                        px + alea.uniform(-0.4, 0.4),
                        py + 1.6,
                        px * 1.15,
                        py + 3.6,
                        rgba(alea.choice((sombre, "#F2C48E")), 130),
                        0.24,
                    )
            for px, py, l, h in (
                (-14.6, -20.0, 9.4, 3.6),
                (16.0, -21.8, 9.6, 3.8),
                (-2.0, -25.2, 10.4, 3.4),
                (-13.4, -29.0, 7.6, 3.6),
                (13.6, -30.4, 7.6, 3.6),
                (1.0, -33.0, 9.0, 3.4),
                (-8.4, -36.6, 6.0, 3.2),
                (9.0, -37.6, 5.8, 3.2),
                (0.2, -40.6, 6.2, 3.8),
                (0, -44.2, 3.6, 2.8),
            ):
                etage(px, py, l, h, alea)
            for px, py in (
                (-16, -23),
                (-10, -32.0),
                (12, -25),
                (17, -24.6),
                (3, -36),
                (-4, -28),
                (10, -33.4),
            ):  # cônes dressés
                ovale(px, py, 0.5, 0.78, "#D9B07A")
                ovale(px - 0.12, py - 0.1, 0.24, 0.5, "#F6DCA8")

    # 1.5 -- Dabké et dame au tantour ------------------------------------------

    def tete(x, y, peau, barbe=None, sens=1):
        ovale(x, y, 1.6, 1.95, peau)
        for s in (-0.55, 0.6):
            courbe(
                x + s - 0.32,
                y - 0.15,
                x + s,
                y - 0.5,
                x + s + 0.32,
                y - 0.15,
                "#2A1620",
                0.23,
            )
            courbe(
                x + s - 0.36,
                y - 0.85,
                x + s,
                y - 1.15,
                x + s + 0.36,
                y - 0.85,
                "#2A1620",
                0.2,
            )
        if barbe:
            remplir(
                trace(
                    (x - 0.95, y + 0.75),
                    (x, y + 0.2, x + 1.0, y + 0.75),
                    (x + 0.5, y + 0.95, x, y + 0.75),
                    (x - 0.5, y + 0.95, x - 0.95, y + 0.75),
                ),
                barbe,
            )
        courbe(
            x - 0.45,
            y + 1.05,
            x,
            y + 1.45,
            x + 0.45,
            y + 1.05,
            "#B8364A" if not barbe else "#8E3A32",
            0.24,
        )

    def danseur(x, y, e, gilet, leve):
        peau = "#E2AE84"
        with repere(x, y, e):
            ovale(0, 0.3, 4.6, 0.8, rgba("#2E4A3A", 140))
            jambes = (
                (
                    [(1.0, -8.6), (4.0, -7.2), (3.4, -3.4)],
                    [(-1.0, -8.6), (-1.4, -4), (-1.6, -0.6)],
                )
                if leve
                else (
                    [(1.0, -8.6), (1.7, -4), (1.5, -0.6)],
                    [(-1.0, -8.6), (-1.8, -4), (-2.0, -0.6)],
                )
            )
            for pts in jambes:
                remplir(ruban(lisser(pts, 6), (2.5, 2.1, 1.3)), "#1E1E3A")
                px, py = pts[2]
                remplir(
                    trace(
                        (px - 0.75, py - 1.6),
                        (px + 0.75, py - 1.6),
                        (px + 0.9, py + 0.1),
                        (px + 2.0, py + 0.5),
                        (px + 1.9, py + 0.95),
                        (px - 0.75, py + 0.8),
                    ),
                    "#8E4A2E",
                )
            remplir(
                trace((-2.4, -10.4), (2.4, -10.4), (2.6, -7), (0, -4.6), (-2.6, -7)),
                "#1E1E3A",
            )
            for pts in (
                [(-2.0, -16.2), (-4.8, -15.4), (-7.2, -13.6)],
                [(2.0, -16.2), (4.8, -15.4), (7.2, -13.6)],
            ):
                remplir(ruban(lisser(pts, 6), (1.7, 1.5, 0.95)), "#FFFFFF")
                ovale(*pts[2], 0.72, 0.72, peau)
            remplir(
                trace((-2.3, -17), (0, -16.2, 2.3, -17), (2.4, -10), (-2.4, -10)),
                "#FFFFFF",
            )
            for s in (-1, 1):
                remplir(
                    trace(
                        (s * 2.4, -17),
                        (s * 0.8, -16.2),
                        (s * 1.1, -10.6),
                        (s * 2.5, -10.4),
                    ),
                    gilet,
                )
                trait(
                    trace((s * 0.8, -16.2), (s * 1.1, -10.6), ferme=False),
                    "#FFD26A",
                    0.27,
                )
            remplir(rect(-2.5, -10.9, 5.0, 1.5), "#C8264E")
            for k in range(5):
                ligne(-2.2 + 1.1 * k, -10.8, -2.2 + 1.1 * k, -9.5, "#FFD26A", 0.15)
            remplir(rect(-0.6, -18.2, 1.2, 1.8), mix(peau, "#8E4E3A", 0.3))
            tete(0, -19.6, peau, "#2A1620")
            remplir(
                trace(
                    (-1.7, -20.4),
                    (-1.4, -23.6),
                    (0, -24.0, 1.4, -23.6),
                    (1.7, -20.4),
                    (0, -21.2, -1.7, -20.4),
                ),
                degrade(-1.7, 0, 1.7, 0, "#E2C8A4", "#A87E5E"),
            )

    def danseuse(x, y, e, c1, c2):
        peau = "#EABA92"
        with repere(x, y, e):
            ovale(0, 0.3, 5.0, 0.8, rgba("#2E4A3A", 140))
            for px in (-1.0, 1.4):
                ovale(px, -0.2, 1.0, 0.5, "#C8264E")
            robe = trace(
                (-1.9, -11),
                (-3.4, -6, -5.6, -1.4),
                (0, 0.6, 5.6, -1.4),
                (3.4, -6, 1.9, -11),
            )
            remplir(
                robe,
                degrade(
                    -5, 0, 5, 0, mix(c1, "#FFFFFF", 0.25), c1, mix(c1, "#2A1040", 0.35)
                ),
            )
            for k in range(2):
                courbe(
                    -5.2 + 0.4 * k,
                    -2.0 - 0.95 * k,
                    0,
                    -0.1 - 0.95 * k,
                    5.2 - 0.4 * k,
                    -2.0 - 0.95 * k,
                    c2,
                    0.42,
                )
            for k in range(7):
                ovale(
                    -3.9 + 1.3 * k,
                    -3.0 + 0.8 * math.sin(math.pi * k / 6),
                    0.3,
                    0.3,
                    "#FFFFFF",
                )
            for pts in (
                [(-1.7, -16), (-4.6, -15.4), (-7.2, -13.6)],
                [(1.7, -16), (4.6, -15.4), (7.2, -13.6)],
            ):
                remplir(
                    ruban(lisser(pts, 6), (1.5, 1.6, 1.3)), mix(c1, "#FFFFFF", 0.12)
                )
                ovale(*pts[2], 0.66, 0.66, peau)
            remplir(
                trace((-2.0, -16.8), (0, -16, 2.0, -16.8), (1.9, -10.6), (-1.9, -10.6)),
                c1,
            )
            remplir(trace((-0.8, -16.4), (0.8, -16.4), (0.5, -11), (-0.5, -11)), c2)
            remplir(rect(-2.0, -11.4, 4.0, 0.9), "#FFD26A")
            remplir(
                trace((-1.8, -20.4), (-3.0, -16, -2.4, -11.6), (-1.0, -14, -1.0, -17)),
                "#FFF6EA",
            )
            remplir(
                trace((1.8, -20.4), (3.0, -16, 2.4, -11.6), (1.0, -14, 1.0, -17)),
                "#FFF6EA",
            )
            remplir(rect(-0.55, -18, 1.1, 1.8), mix(peau, "#8E4E3A", 0.3))
            tete(0, -19.4, peau)
            remplir(
                trace(
                    (-1.8, -19.2),
                    (-2.2, -22.4, 0, -22.4),
                    (2.2, -22.4, 1.8, -19.2),
                    (1.2, -20.9, 0, -21.0),
                    (-1.2, -20.9, -1.8, -19.2),
                ),
                "#FFF6EA",
            )
            for k in range(6):
                ovale(
                    -1.35 + 0.54 * k,
                    -20.9 - 0.3 * math.sin(math.pi * k / 5),
                    0.24,
                    0.24,
                    "#FFD26A",
                )

    def dame_tantour(x, y, e):
        """Costume du XIXe siècle : haute corne d'argent et voile de mousseline."""
        peau = "#F2C8A2"
        with repere(x, y, e):
            halo(0, 0.4, 9, 1.2, "#2E4A3A", 200)
            voile = trace(
                (0.6, -39.4),
                (5.4, -32, 6.2, -22),
                (8.6, -10, 8.0, -1.4),
                (4.6, -0.4),
                (3.0, -14, 1.6, -26),
            )
            remplir(
                voile, degrade(0, 0, 8, 0, rgba("#FFFFFF", 235), rgba("#E9DCF6", 215))
            )
            for k in range(3):
                courbe(
                    1.4 + 0.5 * k,
                    -38 + k,
                    5 + 0.5 * k,
                    -24,
                    5.6 + 0.8 * k,
                    -2,
                    rgba("#B8A0D0", 130),
                    0.2,
                )
            robe = trace(
                (-3.0, -17),
                (-4.6, -9, -7.2, -1.4),
                (0, 0.9, 7.2, -1.4),
                (4.6, -9, 3.0, -17),
            )
            remplir(robe, degrade(-7, 0, 7, 0, "#B43A8A", "#8E1E6A", "#5A0E4E"))
            with decoupe(robe):
                remplir(trace((-1.6, -17), (1.6, -17), (2.9, 2), (-2.9, 2)), "#FFF0D6")
                for k in range(6):
                    corolle(
                        0,
                        -14.4 + 2.6 * k,
                        0.8 + 0.07 * k,
                        6,
                        0,
                        "#C8264E",
                        "#FFD26A",
                        0.4,
                    )
                for s in (-1, 1):
                    trait(
                        trace((s * 1.6, -17), (s * 2.9, 1.4), ferme=False),
                        "#FFD26A",
                        0.5,
                    )
                    for k in range(5):
                        courbe(
                            s * (3.2 + 0.32 * k),
                            -11 + 2.0 * k,
                            s * (4.6 + 0.3 * k),
                            -11.8 + 2.0 * k,
                            s * (4.4 + 0.3 * k),
                            -9.8 + 2.0 * k,
                            "#FFD26A",
                            0.27,
                        )
            for pts in (
                [(-3.0, -24.6), (-6.0, -19.0), (-3.2, -15.0)],
                [(3.0, -24.6), (6.2, -20.0), (4.0, -15.4)],
            ):
                manche = ruban(lisser(pts, 7), (2.2, 2.4, 2.8))
                remplir(manche, degrade(0, -25, 0, -14, "#B43A8A", "#6E1258"))
                ovale(pts[2][0] - 0.2, pts[2][1] + 0.3, 0.95, 0.8, peau)
            corsage = trace(
                (-3.0, -25.4),
                (0, -24.4, 3.0, -25.4),
                (3.1, -20, 2.9, -16.6),
                (0, -15.8, -2.9, -16.6),
                (-3.1, -20, -3.0, -25.4),
            )
            remplir(corsage, degrade(-3, 0, 3, 0, "#A82E7E", "#7E1660"))
            remplir(trace((-1.3, -25), (1.3, -25), (0.8, -17), (-0.8, -17)), "#FFF0D6")
            for k in range(3):
                courbe(
                    -1.7 - 0.2 * k,
                    -24.8 + 0.3 * k,
                    0,
                    -22.6 + 1.0 * k,
                    1.7 + 0.2 * k,
                    -24.8 + 0.3 * k,
                    "#FFD26A",
                    0.34,
                )
            remplir(rect(-3.0, -17.4, 6.0, 1.2), "#FFD26A")
            ovale(0, -16.8, 0.85, 0.75, "#C8264E")
            remplir(rect(-0.7, -26.6, 1.4, 2.0), mix(peau, "#A8604E", 0.35))
            ovale(0, -28.6, 2.1, 2.5, peau)
            for s in (-0.8, 0.8):
                courbe(s - 0.42, -28.6, s, -28.2, s + 0.42, -28.6, "#2A1620", 0.28)
                courbe(s - 0.5, -29.5, s, -29.9, s + 0.5, -29.5, "#2A1620", 0.23)
            ovale(0, -27.1, 0.5, 0.36, "#C8264E")
            for s in (-1, 1):
                remplir(
                    trace(
                        (s * 1.2, -30.8),
                        (s * 2.6, -30, s * 2.5, -26.4),
                        (s * 1.9, -27.4),
                    ),
                    "#2A1620",
                )
                ligne(s * 2.3, -27.4, s * 2.3, -26.0, "#FFD26A", 0.32)
            bandeau = trace(
                (-2.3, -29.8),
                (0, -31.4, 2.3, -29.8),
                (2.2, -31.6),
                (0, -32.8, -2.2, -31.6),
            )
            remplir(bandeau, "#C8264E")
            for k in range(7):
                ovale(
                    -1.8 + 0.6 * k,
                    -30.8 - 0.6 * math.sin(math.pi * k / 6),
                    0.28,
                    0.28,
                    "#FFD26A",
                )
            corne = trace(
                (-1.4, -31.8),
                (0.1, -40.6),
                (0.9, -40.6),
                (1.4, -31.8),
                (0, -32.4, -1.4, -31.8),
            )
            remplir(corne, degrade(-1.4, 0, 1.4, 0, "#FFFFFF", "#D9DEEA", "#8E98B4"))
            for k in range(5):
                courbe(
                    -1.2 + 0.2 * k,
                    -33.2 - 1.6 * k,
                    0.1,
                    -33.6 - 1.6 * k,
                    1.3 - 0.06 * k,
                    -33.2 - 1.6 * k,
                    "#6E7A9E",
                    0.18,
                )

    # 1.6 -- Hyène rayée -------------------------------------------------------

    def hyene(x, y, e):
        sable, clair, nuit = "#D2B08A", "#F6E2C0", "#2E2230"
        robe = degrade(0, -20, 0, -4, "#B8946E", sable, clair)
        with repere(x, y, e):
            halo(1, 0.4, 14, 1.3, "#1E4A36", 210)
            for pts, l in (
                ([(-5.6, -10), (-4.4, -5), (-5.0, -0.2)], (3.0, 1.5, 1.2)),
                ([(8.6, -9), (10.4, -5), (8.6, -0.2)], (3.4, 1.5, 1.2)),
            ):
                ovale(*pts[0], l[0] / 2, l[0] / 2, "#8E7060")
                remplir(ruban(lisser(pts, 7), l), "#8E7060")
                ovale(pts[2][0] - 0.5, -0.1, 1.25, 0.6, "#4E3A3E")
            queue = trace(
                (10.6, -13.4),
                (15.4, -13.6, 15.8, -6.4),
                (14.6, -3.4, 12.8, -2.8),
                (12.6, -7.4, 10.4, -10.0),
            )
            remplir(queue, degrade(0, -13, 0, -3, sable, "#6E5650"))
            for k in range(9):
                courbe(
                    12 + 0.3 * k,
                    -12.4 + 0.5 * k,
                    14.6 + 0.1 * k,
                    -9.6 + 0.4 * k,
                    13.4 + 0.1 * k,
                    -4.6 + 0.2 * k,
                    (nuit, clair, "#8E7060")[k % 3],
                    0.42,
                )
            corps = trace(
                (-11.0, -17.4),
                (-8.4, -20.8, -3.6, -19.4),
                (3, -17.2, 9.4, -15.0),
                (12.6, -13.0, 11.6, -8.6),
                (9.6, -5.8, 5.0, -6.4),
                (-1.0, -5.6, -5.4, -6.6),
                (-9.8, -8.4, -11.0, -17.4),
            )
            remplir(corps, robe)
            with decoupe(corps):
                for k in range(9):  # rayures
                    px = -5.4 + 2.0 * k
                    courbe(
                        px,
                        -20 + 0.52 * k,
                        px + 1.3,
                        -12.6,
                        px - 0.4 + 0.1 * k,
                        -6.4,
                        nuit,
                        0.95 - 0.04 * k,
                    )
                    if k % 2:
                        courbe(px + 1.0, -14, px + 1.7, -11, px + 0.9, -8.0, nuit, 0.5)
                pelage(
                    [(-7, -13), (1, -12), (9, -11)],
                    4.4,
                    1.1,
                    1.0,
                    0.5,
                    ("#E2C8A4", "#A8866A"),
                    0.11,
                    4,
                    90,
                )
            for pts, l in (
                ([(-8.4, -12), (-8.6, -6), (-8.0, -0.2)], (4.4, 1.9, 1.45)),
                (
                    [(8.2, -11.4), (8.0, -7.0), (10.6, -4.4), (10.0, -0.2)],
                    (5.4, 3.4, 1.7, 1.45),
                ),
            ):
                axe = lisser(pts, 7)
                jambe = ruban(axe, l)
                teinte = degrade(0, -13, 0, 0, sable, "#DFC29E", clair)
                ovale(pts[0][0], pts[0][1], l[0] / 2, l[0] / 2 + 0.4, teinte)
                remplir(jambe, teinte)
                with decoupe(jambe):
                    for k in range(6):
                        courbe(
                            pts[0][0] - 3,
                            -1.6 - 1.8 * k,
                            pts[0][0],
                            -1.0 - 1.8 * k,
                            pts[0][0] + 4,
                            -1.9 - 1.8 * k,
                            nuit,
                            0.52,
                        )
                ovale(pts[-1][0] - 0.6, -0.1, 1.5, 0.75, "#6E5650")
                for d in (-1.2, -0.5, 0.2):
                    ovale(pts[-1][0] + d - 0.4, 0.2, 0.22, 0.24, nuit)
            for k in range(26):  # crinière dorsale
                t = k / 25
                px, py = (
                    -10.6 + 21.0 * t,
                    -19.0 - 1.2 * math.sin(math.pi * t * 0.6) + 5.2 * t * t,
                )
                plume(
                    px,
                    py + 0.4,
                    -66 + 20 * t,
                    3.7 - 1.5 * t,
                    0.42,
                    (nuit, "#6E5650", clair)[k % 3],
                )
            cou = trace(
                (-7.6, -20.0),
                (-11.4, -22.4, -14.4, -20.8),
                (-16.0, -16.2, -13.0, -13.4),
                (-9, -11.4, -6.6, -13.4),
            )
            remplir(cou, robe)
            remplir(
                trace(
                    (-15.4, -16.4),
                    (-13.4, -12.6, -9.4, -12.4),
                    (-11.6, -15.6, -13.4, -17.4),
                ),
                nuit,
            )
            for s, px in ((0, -11.2), (1, -14.6)):  # grandes oreilles pointues
                remplir(
                    trace(
                        (px + 1.4, -21.2),
                        (px + 1.9, -25.2, px + 0.1, -27.6),
                        (px - 1.9, -25.4, px - 1.5, -21.4),
                    ),
                    "#A8866A" if s == 0 else sable,
                )
                remplir(
                    trace(
                        (px + 0.8, -21.8),
                        (px + 1.0, -24.6, px, -26.2),
                        (px - 1.2, -24.6, px - 0.8, -21.8),
                    ),
                    "#5E4648",
                )
            face = trace(
                (-9.8, -20.4),
                (-11.4, -23.2, -14.6, -22.4),
                (-17.2, -21.2, -18.2, -18.8),
                (-20.6, -17.4, -21.0, -16.0),
                (-20.8, -14.2, -18.4, -14.2),
                (-14.6, -13.8, -11.8, -15.4),
                (-9.6, -17.4, -9.8, -20.4),
            )
            remplir(face, degrade(0, -23, 0, -14, sable, "#C49E7A", clair))
            with decoupe(face):
                remplir(
                    trace(
                        (-17.4, -19.4),
                        (-22, -19),
                        (-22, -13),
                        (-16.4, -13),
                        (-15.8, -16, -17.4, -19.4),
                    ),
                    "#5E4648",
                )
                for k in range(3):
                    courbe(
                        -11.4 - 0.9 * k,
                        -15.2,
                        -11.0 - 0.9 * k,
                        -17.4,
                        -12.2 - 0.9 * k,
                        -19.4,
                        nuit,
                        0.36,
                    )
            ovale(-20.5, -16.4, 0.75, 0.62, "#140E18")
            courbe(-20.4, -14.9, -18.4, -14.6, -16.6, -15.6, "#140E18", 0.27)
            ovale(-15.5, -19.2, 0.68, 0.64, "#F2B43E")
            ovale(-15.6, -19.2, 0.4, 0.44, "#140E18")
            ovale(-15.75, -19.4, 0.16, 0.16, "#FFFFFF")
            courbe(-16.6, -19.9, -15.5, -20.4, -14.4, -19.6, nuit, 0.27)

    # 1.7 -- Cyclamens et frise de pourpre -------------------------------------

    def cyclamen(x, y, e):
        with repere(x, y, e):
            for a, l in ((-160, 3.0), (-20, 3.0), (-128, 2.4), (-52, 2.4)):
                px, py = (
                    l * math.cos(math.radians(a)),
                    l * 0.5 * math.sin(math.radians(a)) + 0.4,
                )
                remplir(
                    trace(
                        (px, py + 1.2),
                        (px - 2.2, py + 0.4, px - 1.6, py - 0.9),
                        (px, py - 1.8, px + 1.6, py - 0.9),
                        (px + 2.2, py + 0.4, px, py + 1.2),
                    ),
                    degrade(0, py - 1.4, 0, py + 1.2, "#5EA468", "#1E5E46"),
                )
                courbe(
                    px - 0.9,
                    py - 0.2,
                    px,
                    py - 1.2,
                    px + 0.9,
                    py - 0.2,
                    "#C4E2C0",
                    0.24,
                )
            for px, h, s in ((-1.9, 6.4, -1), (0.6, 8.6, 1), (2.5, 5.6, 1)):
                courbe(px * 0.3, 0.6, px * 0.6, -h * 0.8, px, -h, "#A8465E", 0.27)
                courbe(
                    px,
                    -h,
                    px + 0.3 * s,
                    -h - 0.7,
                    px + 0.9 * s,
                    -h + 0.2,
                    "#A8465E",
                    0.27,
                )
                with repere(px + 0.9 * s, -h + 0.3, 1):
                    for a in (-140, -112, -90, -68, -40):
                        plume(
                            0,
                            0,
                            a,
                            2.6,
                            0.62,
                            ("#F27AB8", "#FFA8D2")[a % 3 == 0],
                            "#C83E8E",
                        )
                    ovale(0, 0.1, 0.72, 0.42, "#A81E62")

    def pourpre():
        remplir(rect(-1, 94.2, 102, 7), "#6E124E")
        for y, c, h in (
            (94.2, "#FFD26A", 0.5),
            (94.95, "#B43A7E", 0.3),
            (99.2, "#B43A7E", 0.3),
            (99.6, "#FFD26A", 0.5),
        ):
            remplir(rect(-1, y, 102, h), c)
        for i in range(12):
            x = 9.1 * i + 1
            with repere(x, 97.2, 0.92, 0, 1 if i % 2 else -1):  # coquille de murex
                for a in (-70, -20, 40, 100, 150, 205):
                    ligne(
                        0,
                        0,
                        2.0 * math.cos(math.radians(a)),
                        1.8 * math.sin(math.radians(a)),
                        "#FFE9C4",
                        0.42,
                    )
                remplir(
                    trace(
                        (3.4, 0.4),
                        (1.2, -1.8, -0.4, -1.4),
                        (-2.0, -0.6, -1.4, 0.7),
                        (0.2, 1.8, 3.4, 0.4),
                    ),
                    "#FFE9C4",
                )
                trait(
                    trace(
                        (-0.9, 0.3),
                        (-0.8, -0.8, 0.3, -0.7),
                        (1.0, -0.4, 0.5, 0.3),
                        (0.1, 0.6, -0.1, 0.1),
                        ferme=False,
                    ),
                    "#B43A7E",
                    0.32,
                )
            for k in range(3):
                courbe(
                    x + 3.4 + 0.8 * k,
                    98.4,
                    x + 3.8 + 0.8 * k,
                    97.2,
                    x + 3.4 + 0.8 * k,
                    96.0,
                    ("#FFD26A", "#E27AB4", "#FFD26A")[k],
                    0.36,
                )

    # 1.8 -- Drapeau -----------------------------------------------------------

    def drapeau():
        l, h = 20.0, 13.333
        with cadre_drapeau(l, h):
            painter.fillRect(QRectF(0, 0, l, h), QColor("#D31624"))
            painter.fillRect(QRectF(0, h / 4, l, h / 2), QColor("#FFFFFF"))
            with repere(0, 0, l / 2880):
                remplir(trace(*CEDRE), "#008C3E")
                for points in JOURS:
                    remplir(trace(*points), "#FFFFFF")

    # 1.9 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        mont_liban()
        mer()
        with repere(8.0, 12.4, 0.8):
            raouche()
        navire(39.4, 71.6, 0.54)
        volee(((14, 41, 0.7), (18, 39, 0.5), (22, 43, 0.5), (52, 26, 0.5)), "#5E6E9E")
        terrasses()
        baalbek(88.0, 67.0, 0.86)
        sol()
        cedre(60.4, 82.4, 0.98)
        danseur(26.6, 88.6, 0.68, "#1E5E8E", True)
        danseuse(36.2, 89.0, 0.68, "#2E8A7E", "#FFF0D6")
        danseur(45.8, 89.4, 0.68, "#8E1E3E", True)
        dame_tantour(9.0, 92.0, 0.88)
        hyene(84.4, 91.4, 0.9)
        for x, y, e in ((57.0, 92.6, 0.78), (19.6, 93.2, 0.6), (98.2, 92.8, 0.66)):
            cyclamen(x, y, e)
        pourpre()
        assombrir_bords("#241A4E", 85)
        drapeau()
    finally:
        painter.restore()
