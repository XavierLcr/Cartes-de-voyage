################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.101 – Guyane française                                                   #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


import math
import random

from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import (
    QBrush,
    QColor,
    QLinearGradient,
    QPainter,
    QPainterPath,
    QPen,
    QRadialGradient,
)


# 1 -- Fonction de création du dessin ------------------------------------------


def draw_french_guiana_icon(
    painter: QPainter,
    centre: QPointF,
    taille: float,
    avec_ciel: bool = True,
):
    """
    Décollage d'Ariane à Kourou à l'aube, forêt amazonienne éclairée par la
    flamme, fleuve et pirogue, jaguar, ibis rouges, morphos, nénuphars géants
    et drapeau. La densité des détails suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 400))
    axe = 58  # axe de la fusée

    # 1.1 -- Outils ------------------------------------------------------------

    def poly(*points):
        path = QPainterPath(QPointF(*points[0]))
        for p in points[1:]:
            path.lineTo(*p)
        path.closeSubpath()
        return path

    def rect(x, y, l, h):
        return poly((x, y), (x + l, y), (x + l, y + h), (x, y + h))

    def courbe(depart, *segments, ferme=True):
        path = QPainterPath(QPointF(*depart))
        for s in segments:
            path.cubicTo(*s)
        if ferme:
            path.closeSubpath()
        return path

    def arc(x1, y1, cx, cy, x2, y2):
        path = QPainterPath(QPointF(x1, y1))
        path.quadTo(QPointF(cx, cy), QPointF(x2, y2))
        return path

    def rgba(c, a=255):
        q = QColor(c)
        q.setAlpha(a)
        return q

    def mix(c1, c2, t):
        a, b = QColor(c1), QColor(c2)
        return QColor(
            int(a.red() + (b.red() - a.red()) * t),
            int(a.green() + (b.green() - a.green()) * t),
            int(a.blue() + (b.blue() - a.blue()) * t),
        )

    def degrade(y1, y2, *couleurs):
        g = QLinearGradient(0, y1, 0, y2)
        for i, c in enumerate(couleurs):
            g.setColorAt(i / (len(couleurs) - 1), QColor(c))
        return g

    def remplir(path, couleur):
        painter.fillPath(
            path, QBrush(QColor(couleur) if isinstance(couleur, str) else couleur)
        )

    def trait(path, couleur, epaisseur):
        pen = QPen(QColor(couleur), epaisseur)
        pen.setCapStyle(Qt.PenCapStyle.RoundCap)
        pen.setJoinStyle(Qt.PenJoinStyle.RoundJoin)
        painter.strokePath(path, pen)

    def ligne(x1, y1, x2, y2, couleur, epaisseur):
        path = QPainterPath(QPointF(x1, y1))
        path.lineTo(x2, y2)
        trait(path, couleur, epaisseur)

    def ovale(x, y, rx, ry, couleur):
        path = QPainterPath()
        path.addEllipse(QPointF(x, y), rx, ry)
        remplir(path, couleur)

    def disque(x, y, r, couleur):
        ovale(x, y, r, r, couleur)

    def halo(x, y, rx, ry, couleur):
        painter.save()
        painter.translate(x, y)
        painter.scale(rx / 10, ry / 10)
        g = QRadialGradient(QPointF(0, 0), 10)
        g.setColorAt(0, couleur)
        g.setColorAt(1, rgba(couleur, 0))
        disque(0, 0, 10, g)
        painter.restore()

    # 1.2 -- Ciel d'aube -------------------------------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 76),
            degrade(
                0, 68, "#0B1440", "#2B2766", "#7A3F7E", "#E0636A", "#FFA860", "#FFD98A"
            ),
        )
        alea = random.Random(3)
        for _ in range(70 if detail else 20):
            y = alea.uniform(0, 30)
            disque(
                alea.uniform(0, 100),
                y,
                alea.uniform(0.12, 0.42),
                rgba("#FFF8E4", int(alea.uniform(90, 240) * (1 - y / 38))),
            )
        # Nuages effilés, ourlés par la lueur du décollage
        for x, y, l, e, c in (
            (-8, 25, 42, 2.2, "#4B2E6E"),
            (64, 19, 46, 2.4, "#4F2F70"),
            (2, 39, 36, 1.8, "#B14C74"),
            (70, 36, 40, 2.8, "#9E4576"),
            (-4, 52, 34, 2.0, "#F07F68"),
            (78, 50, 30, 1.6, "#EE7866"),
        ):
            forme = courbe(
                (x, y),
                (x + l * 0.25, y - e * 1.5, x + l * 0.6, y - e * 1.3, x + l, y),
                (x + l * 0.7, y + e * 0.2, x + l * 0.3, y + e * 0.35, x, y),
            )
            remplir(forme, c)
            vers = 1 if x < axe else -1
            remplir(
                forme.subtracted(forme.translated(-vers * 0.9, -0.6)),
                rgba("#FFC27A", 210),
            )
        halo(axe, 54, 46, 42, rgba("#FFC46A", 200))

    # 1.3 -- Pas de tir --------------------------------------------------------

    def mat(x, haut, pied, l):
        """Pylône paratonnerre en treillis."""
        couleur = "#3A2650"
        ligne(x - l, pied, x - l * 0.4, haut, couleur, 0.45)
        ligne(x + l, pied, x + l * 0.4, haut, couleur, 0.45)
        y, s = pied, 1
        while y - 2.6 > haut:
            k = lambda v: l * (0.4 + 0.6 * (v - haut) / (pied - haut))
            ligne(x - s * k(y), y, x + s * k(y - 2.6), y - 2.6, couleur, 0.22)
            ligne(x - k(y), y, x + k(y), y, couleur, 0.18)
            y -= 2.6
            s = -s
        ligne(x, haut, x, haut - 5, couleur, 0.3)
        disque(x, haut - 5, 0.45, "#FF5A4A")

    def pas_de_tir():
        # Portique mobile reculé
        remplir(rect(79, 50, 13, 20), degrade(50, 70, "#7A5A7E", "#45324F"))
        remplir(poly((79, 50), (85.5, 46.5), (92, 50)), "#8F6A88")
        ligne(79.3, 50, 79.3, 68, "#FFB97A", 0.4)
        for y in (53, 56.5, 60, 63.5):
            ligne(80, y, 91.5, y, rgba("#2E1F3C", 190), 0.35)
        for x in (82.5, 85.5, 88.5):
            ligne(x, 50.5, x, 68, rgba("#2E1F3C", 150), 0.25)
        mat(41.5, 28, 68, 2.3)
        mat(74.5, 24, 68, 2.4)
        mat(35, 45, 68, 1.6)

    # 1.4 -- Fusée Ariane ------------------------------------------------------

    def volume(x, l):
        g = QLinearGradient(x, 0, x + l, 0)
        for pos, c in (
            (0, "#8B86AE"),
            (0.3, "#F4F2F4"),
            (0.55, "#FFFFFF"),
            (0.85, "#B9B2CC"),
            (1, "#F2A874"),
        ):
            g.setColorAt(pos, QColor(c))
        return g

    def flamme():
        halo(axe, 53, 17, 17, rgba("#FFEFAE", 235))
        for l, fin, couleurs, a in (
            (10.5, 68, ("#FFD35A", "#FF7A2E", "#E2482F"), 215),
            (6.4, 66, ("#FFF3A8", "#FFC23E", "#FF7A2E"), 240),
            (2.8, 62, ("#FFFFFF", "#FFFBD0", "#FFD35A"), 255),
        ):
            forme = courbe(
                (axe - 6.6, 46),
                (axe - 7, 52, axe - l * 0.8, 58, axe - l, fin),
                (axe - l * 0.4, fin - 3, axe - l * 0.2, fin + 3, axe, fin + 1),
                (axe + l * 0.3, fin + 3, axe + l * 0.5, fin - 3, axe + l, fin),
                (axe + l * 0.8, 58, axe + 7, 52, axe + 6.6, 46),
            )
            g = degrade(46, fin + 3, *couleurs)
            for i, c in enumerate(couleurs):
                g.setColorAt(i / 2, rgba(c, a))
            remplir(forme, g)
        if detail:  # filets de gaz
            alea = random.Random(6)
            for _ in range(int(34 * densite)):
                dx = alea.uniform(-1, 1)
                y = alea.uniform(48, 58)
                ligne(
                    axe + dx * 5,
                    y,
                    axe + dx * 8,
                    y + alea.uniform(3, 9),
                    rgba("#FFFBE0", 150),
                    alea.uniform(0.2, 0.5),
                )

    def fusee():
        # Propulseurs d'appoint
        for cx in (axe - 5.3, axe + 5.3):
            x, l = cx - 1.9, 3.8
            remplir(rect(x, 26.5, l, 18), volume(x, l))
            remplir(
                courbe(
                    (x, 26.5),
                    (x, 23.5, cx - 0.5, 21.5, cx, 20),
                    (cx + 0.5, 21.5, x + l, 23.5, x + l, 26.5),
                ),
                volume(x, l),
            )
            remplir(rect(x, 29.5, l, 0.9), "#35335A")
            remplir(rect(x, 41.5, l, 3), rgba("#35335A", 225))
            remplir(
                poly((x + 0.7, 44.5), (x + l - 0.7, 44.5), (x + l, 47.2), (x, 47.2)),
                "#2B2440",
            )
            ligne(x + 0.2, 47.2, x + l - 0.2, 47.2, "#FFF2A8", 0.7)
        # Corps central et coiffe
        x, l = axe - 3.5, 7
        remplir(rect(x, 19, l, 26), volume(x, l))
        remplir(
            courbe(
                (x, 19),
                (x, 13.5, axe - 1.4, 8.5, axe, 6),
                (axe + 1.4, 8.5, x + l, 13.5, x + l, 19),
            ),
            volume(x, l),
        )
        ligne(axe, 6.2, axe, 3.8, "#D9D4E8", 0.4)
        remplir(rect(x, 19, l, 1), "#35335A")
        remplir(rect(x, 27.5, l, 2), "#2C3C74")  # inter-étage
        ligne(x, 27.5, x + l, 27.5, "#E9C46A", 0.35)
        if detail:
            for y in (23.5, 33, 39):
                ligne(x, y, x + l, y, rgba("#6F6A92", 170), 0.2)
            for y in (31.5, 35, 37.5, 41):
                for dx in (0.7, 6.3):
                    disque(x + dx, y, 0.18, "#6F6A92")
        # Petit drapeau sur le corps
        for i, c in enumerate(("#0055A4", "#FFFFFF", "#EF4135")):
            remplir(rect(axe - 1.8 + i * 1.2, 34.5, 1.2, 2.5), c)
        remplir(
            poly((x + 1.6, 45), (x + l - 1.6, 45), (x + l - 0.8, 48), (x + 0.8, 48)),
            "#2B2440",
        )
        # Attaches et reflet de la flamme
        for y in (30.5, 42):
            for s in (-1, 1):
                remplir(rect(axe + s * 3.5 - 0.35, y, 0.7, 1.1), "#4A4668")
        remplir(
            rect(axe - 7.2, 37, 14.4, 8),
            degrade(37, 45, rgba("#FF9A3C", 0), rgba("#FF9A3C", 70)),
        )

    def fumee():
        alea = random.Random(14)
        bouffees = []
        for _ in range(95):
            dx = max(-32, min(32, alea.gauss(0, 14)))
            y = 67 + alea.gauss(0, 2.2) - 3.5 * math.exp(-(((abs(dx) - 9) / 7) ** 2))
            r = alea.uniform(2.6, 6) * (1 - abs(dx) / 55)
            bouffees.append((axe + dx, y, r))
        for x, y, r in sorted(bouffees, key=lambda b: b[1]):
            chaud = max(0.0, 1 - abs(x - axe) / 30)
            vx, vy = axe - x, 56 - y
            n = math.hypot(vx, vy) or 1
            g = QRadialGradient(
                QPointF(x + vx / n * r * 0.55, y + vy / n * r * 0.55), r * 1.75
            )
            g.setColorAt(0, mix("#F6D3D3", "#FFF7C8", chaud))
            g.setColorAt(0.5, mix("#B493B8", "#FFAF66", chaud))
            g.setColorAt(1, mix("#5E4B80", "#B8567A", chaud))
            disque(x, y, r, g)

    # 1.5 -- Forêt amazonienne -------------------------------------------------

    def houppier(x, y, r, fond, moyen, clair, alea):
        """Couronne faite de petites feuilles, éclairée du côté de la flamme."""
        sens = 1 if x < axe else -1
        chaud = max(0.0, 1 - abs(x - axe) / 48)
        clair = mix(clair, "#FFB45A", chaud * 0.75)
        disque(x, y, r, fond)
        for _ in range(int(r * r * 3.4 * densite) + 6):
            a, d = alea.uniform(0, 2 * math.pi), math.sqrt(alea.random()) * r * 1.06
            dx, dy = d * math.cos(a), d * math.sin(a)
            v = (sens * dx * 0.7 - dy) / r + alea.uniform(-0.4, 0.4)
            couleur = clair if v > 0.7 else moyen if v > -0.2 else fond
            ovale(
                x + dx,
                y + dy,
                alea.uniform(0.5, 0.95),
                alea.uniform(0.35, 0.65),
                couleur,
            )

    def foret_lointaine():
        alea = random.Random(21)
        remplir(rect(0, 68, 100, 32), "#3B3A62")
        for x in range(-2, 105, 3):
            houppier(
                x,
                68 + alea.uniform(-2.2, 1.5),
                alea.uniform(2, 3.4),
                "#3B3A62",
                "#4E5878",
                "#8D7E92",
                alea,
            )

    def fromager(x, pied, cime, e, graine):
        """Arbre émergent : contreforts, long fût et large couronne étalée."""
        alea = random.Random(graine)
        remplir(
            courbe(
                (x - 3.5 * e, pied),
                (x - 0.8 * e, pied - 4, x - 0.7 * e, pied - 8, x - 0.7 * e, cime),
                (x, cime - 1, x, cime - 1, x + 0.7 * e, cime),
                (x + 0.7 * e, pied - 8, x + 0.8 * e, pied - 4, x + 3.5 * e, pied),
            ),
            "#2E2144",
        )
        for dx, dy in ((-7, 1), (-3, -3), (4, -2), (8, 2)):
            trait(
                arc(
                    x, cime + 6, x + dx * e * 0.3, cime + dy, x + dx * e, cime + dy * e
                ),
                "#2E2144",
                0.6,
            )
        for dx, dy, r in (
            (-8, 1.5, 3.4),
            (8, 2, 3.2),
            (-4, -2, 4.2),
            (4.5, -1.8, 4),
            (0, -3.6, 4),
            (0, 1, 3.4),
        ):
            houppier(
                x + dx * e, cime + dy * e, r * e, "#1C3346", "#2F5C55", "#8FB06A", alea
            )

    def palmier(x, pied, hx, hy, e, graine):
        trait(
            arc(x, pied, x - (hx - x) * 0.4, (pied + hy) / 2, hx, hy),
            "#2E2144",
            0.9 * e,
        )
        alea = random.Random(graine)
        for dx, dy in (
            (-7, 3),
            (-6, -2.5),
            (-2, -5),
            (3, -4.5),
            (7, -1.5),
            (6, 4),
            (-3, 5),
        ):
            nervure = arc(
                hx,
                hy,
                hx + dx * e * 0.5,
                hy + min(0, dy) * e - 3 * e,
                hx + dx * e,
                hy + dy * e,
            )
            couleur = alea.choice(("#24484A", "#35604A", "#1E3A45"))
            trait(nervure, couleur, 0.45 * e)
            n = 11 if detail else 7
            for i in range(1, n):
                p = nervure.pointAtPercent(i / n)
                for s in (-1, 1):
                    ligne(
                        p.x(),
                        p.y(),
                        p.x() + s * 0.9 * e,
                        p.y() + 2.2 * e * (1 - i / n * 0.5),
                        couleur,
                        (0.45 if detail else 0.9) * e,
                    )

    def foret_moyenne():
        alea = random.Random(33)
        fromager(10, 80, 55, 0.95, 1)
        fromager(93, 80, 53, 0.9, 2)
        for x, pied, hx, hy, e in (
            (31, 76, 29, 60, 0.9),
            (36, 77, 38, 64, 0.7),
            (78, 76, 81, 61, 0.85),
            (72, 77, 70, 66, 0.65),
        ):
            palmier(x, pied, hx, hy, e, int(x))
        for x in range(-2, 106, 5):
            if 46 < x < 68:
                continue  # trouée du fleuve
            houppier(
                x,
                75 + alea.uniform(-2, 2),
                alea.uniform(3.2, 4.8),
                "#1A3347",
                "#2B5654",
                "#79A368",
                alea,
            )

    # 1.6 -- Fleuve, pirogue et nénuphars --------------------------------------

    def fleuve():
        eau = courbe(
            (53, 73.5),
            (50, 78, 40, 82, 36, 88),
            (32, 93, 27, 97, 20, 101),
            (48, 101, 76, 101, 97, 101),
            (88, 96, 79, 93, 74, 87),
            (70, 82, 62, 78, 62, 73.5),
        )
        remplir(eau, degrade(73.5, 101, "#FFC873", "#E96F68", "#7A4581", "#1B1E52"))
        painter.save()
        painter.setClipPath(eau, Qt.ClipOperation.IntersectClip)
        alea = random.Random(5)
        for _ in range(int(150 * densite) + 20):
            x, y = alea.uniform(20, 96), alea.uniform(74, 101)
            l = 1 + (y - 72) * 0.16
            ligne(
                x,
                y,
                x + l,
                y,
                rgba(alea.choice(("#FFD9A0", "#2A2460", "#F4928A")), 120),
                0.35,
            )
        y = 74.5
        while y < 101:  # reflet de la flamme
            etale = 2 + (y - 73) * 0.26
            for _ in range(3 if detail else 1):
                x = axe + (y - 73) * -0.05 + alea.uniform(-etale, etale)
                l = alea.uniform(1, 3 + (y - 73) * 0.14)
                ligne(
                    x - l / 2,
                    y,
                    x + l / 2,
                    y,
                    rgba(alea.choice(("#FFFBD2", "#FFE07A", "#FFB04E")), 235),
                    0.5 + (y - 73) * 0.012,
                )
            y += 0.95 + (y - 73) * 0.035
        painter.restore()

    def pirogue():
        for k in range(3):
            ligne(
                36 - k * 3,
                88.6 + k * 0.9,
                46 - k * 2,
                88.6 + k * 0.9,
                rgba("#FFE3B0", 190 - k * 50),
                0.4,
            )
        ovale(58, 89, 15, 1.3, rgba("#14123A", 140))
        coque = courbe(
            (43, 84.2),
            (47, 88.8, 53, 89.6, 59, 89.4),
            (66, 89.2, 71, 87, 75, 82.8),
            (68, 85.4, 62, 86, 56, 86),
            (51, 86, 47, 85.6, 43, 84.2),
        )
        remplir(coque, degrade(83, 89.5, "#8C4A2C", "#3D1F24"))
        trait(arc(44, 84.7, 59, 88, 74, 83.5), "#FFCF7A", 0.6)
        # Décor tembé sur la proue et la poupe
        for x, y in ((67, 86.6), (69.5, 85.6), (49, 86.8)):
            remplir(
                poly((x - 1.2, y), (x, y - 1.2), (x + 1.2, y), (x, y + 1.2)), "#F2C230"
            )
            remplir(
                poly((x - 0.6, y), (x, y - 0.6), (x + 0.6, y), (x, y + 0.6)), "#D6362E"
            )
        # Pagayeur debout et passager assis
        silhouette = "#1E1430"
        disque(50.5, 75.4, 1.35, silhouette)
        remplir(
            courbe(
                (49.2, 77),
                (50, 76.4, 52, 76.6, 52.3, 78),
                (52, 80, 51.8, 82, 52, 82.5),
                (53, 86, 52.5, 86.4, 51.5, 86.4),
                (50.8, 84, 50.3, 83.5, 49.8, 84),
                (49.5, 86.4, 48.5, 86.4, 48.3, 86),
                (48.6, 82, 49, 79, 49.2, 77),
            ),
            silhouette,
        )
        ligne(52, 78.3, 55, 80.6, silhouette, 0.9)
        ligne(53.6, 77, 58, 88.5, "#C98A4B", 0.6)
        ovale(58.3, 89.2, 0.8, 1.7, "#C98A4B")
        disque(63, 81, 1.2, silhouette)
        remplir(
            courbe(
                (61.6, 82.5),
                (63, 81.8, 64.6, 82.6, 65, 86),
                (63, 86.2, 61.5, 86.2, 61, 86),
            ),
            silhouette,
        )
        ligne(50.9, 74.4, 52, 76, "#FFC070", 0.35)
        ligne(63.6, 80.2, 64.8, 84, "#FFC070", 0.35)

    def nenuphar(x, y, r, angle):
        ovale(x, y + 0.5, r, r * 0.4, rgba("#0E1038", 130))
        ovale(x, y, r, r * 0.4, "#B7C95A")
        ovale(
            x,
            y + 0.15,
            r * 0.9,
            r * 0.34,
            degrade(y - r * 0.34, y + r * 0.34, "#2E6B45", "#4E9152"),
        )
        if detail:
            for i in range(11):
                a = angle + i * math.pi / 5.5
                ligne(
                    x,
                    y + 0.15,
                    x + math.cos(a) * r * 0.84,
                    y + 0.15 + math.sin(a) * r * 0.31,
                    rgba("#B7D86A", 150),
                    0.22,
                )

    def fleur_de_nenuphar(x, y, e):
        for n, rayon, haut, c in (
            (9, 3.1, 1.3, "#F7B7D2"),
            (7, 2.2, 2.0, "#FFE3EE"),
            (5, 1.2, 2.3, "#FFFFFF"),
        ):
            for i in range(n):
                t = (i / (n - 1) - 0.5) * 2
                bx, by = x + t * rayon * e, y - haut * e * (1 - t * t * 0.6)
                remplir(
                    courbe(
                        (x, y),
                        (
                            x + t * e - 0.8 * e,
                            y - 0.4 * e,
                            bx - 0.7 * e,
                            by + 0.5 * e,
                            bx,
                            by,
                        ),
                        (
                            bx + 0.7 * e,
                            by + 0.5 * e,
                            x + t * e + 0.8 * e,
                            y - 0.4 * e,
                            x,
                            y,
                        ),
                    ),
                    c,
                )
        disque(x, y - 0.9 * e, 0.55 * e, "#FFD23F")

    # 1.7 -- Berges et végétation du premier plan ------------------------------

    def feuille(x, y, angle, l, couleur):
        painter.save()
        painter.translate(x, y)
        painter.rotate(angle)
        remplir(
            courbe(
                (0, 0),
                (l * 0.2, -l * 0.42, l * 0.75, -l * 0.34, l, 0),
                (l * 0.75, l * 0.3, l * 0.2, l * 0.36, 0, 0),
            ),
            couleur,
        )
        trait(arc(0, 0, l * 0.5, -l * 0.05, l * 0.93, 0), rgba("#B8D66A", 170), 0.35)
        if detail:
            for k in (0.25, 0.43, 0.61, 0.77):
                for s in (-1, 1):
                    ligne(
                        l * k,
                        -0.01 * l,
                        l * (k + 0.12),
                        s * l * 0.17 * (1 - k * 0.5),
                        rgba("#B8D66A", 90),
                        0.22,
                    )
        painter.restore()

    def berges():
        remplir(
            courbe(
                (-2, 74),
                (20, 72, 44, 74, 53, 74),
                (48, 80, 38, 84, 34, 90),
                (30, 96, 24, 99, 20, 102),
                (10, 102, 2, 102, -2, 102),
            ),
            "#132B3A",
        )
        remplir(
            courbe(
                (62, 74),
                (76, 72, 90, 74, 102, 73),
                (102, 84, 102, 92, 102, 102),
                (101, 102, 99, 102, 97, 102),
                (86, 94, 78, 92, 74, 86),
                (70, 80, 62, 78, 62, 74),
            ),
            "#132B3A",
        )
        alea = random.Random(44)
        for x, y, r in (
            (2, 85, 5),
            (10, 90, 5.5),
            (20, 87, 4.6),
            (28, 82, 4),
            (38, 79, 3.4),
            (45, 77, 2.8),
            (3, 97, 6),
            (15, 98, 5.5),
            (68, 77, 2.8),
            (75, 80, 3.8),
            (83, 83, 4.6),
            (92, 80, 4.5),
            (99, 87, 5.5),
            (91, 91, 5),
            (99, 99, 6),
        ):
            houppier(x, y, r, "#11303C", "#1F554A", "#6FA356", alea)

    def heliconia(x, y, sens):
        trait(arc(x, y + 14, x - sens, y + 6, x, y), "#2C6B3A", 0.9)
        for i in range(5):
            s = sens if i % 2 else -sens
            yy = y + i * 2.2
            remplir(
                courbe(
                    (x, yy + 1.6),
                    (x + s * 2, yy + 1.8, x + s * 4, yy, x + s * 4.8, yy - 2),
                    (x + s * 3, yy - 0.6, x + s * 1.4, yy - 0.2, x, yy - 0.4),
                ),
                "#E8341F",
            )
            trait(
                arc(x, yy - 0.4, x + s * 2.6, yy - 0.3, x + s * 4.8, yy - 2),
                "#FFD13F",
                0.5,
            )

    def premier_plan():
        alea = random.Random(8)
        for x, y, a in (
            (-2, 101, -62),
            (3, 102, -30),
            (8, 103, -88),
            (15, 103, -52),
            (-2, 92, -20),
            (103, 100, -120),
            (99, 103, -92),
            (94, 103, -145),
            (102, 91, -162),
            (89, 104, -68),
        ):
            feuille(
                x,
                y,
                a,
                alea.uniform(10, 15),
                alea.choice(("#0F3D33", "#17573D", "#237046")),
            )
        heliconia(92.5, 85, -1)
        heliconia(30.5, 90, 1)

    # 1.8 -- Faune -------------------------------------------------------------

    def ibis(x, y, e, battement):
        """Ibis rouge en vol, tête à droite."""
        painter.save()
        painter.translate(x, y)
        painter.scale(e, e)
        h = -6.5 if battement else 4.5
        remplir(
            courbe(
                (-0.5, 0),
                (-2, h * 0.6, -4, h, -7.5, h),
                (-4, h * 0.55, -3.5, h * 0.2, -3, 0.5),
            ),
            "#A81E2C",
        )
        for dy in (0.5, 1.2):
            trait(arc(-3.5, dy, -6, dy + 0.5, -8.5, dy + 0.2), "#C23B3B", 0.35)
        remplir(
            courbe(
                (-4, 0.6),
                (-2, -1.6, 2, -1.2, 3.5, -0.8),
                (5, -2, 6, -2.6, 7, -2.2),
                (8, -1.6, 7, -0.6, 6, -0.8),
                (4.5, -0.2, 3.5, 2, 0, 1.8),
                (-2, 1.8, -3, 1.4, -4, 0.6),
            ),
            "#EE3434",
        )
        trait(arc(7.4, -1.6, 10, -1.2, 10.8, 1.4), "#FF9C72", 0.55)
        disque(6.6, -1.7, 0.32, "#1A0E18")
        aile = courbe(
            (-1, -0.2),
            (0.5, h * 0.6, -1.5, h, -4.5, h * 1.12),
            (0, h * 1.05, 2.5, h * 0.45, 2.4, 0),
        )
        remplir(aile, "#F5453A")
        remplir(
            aile.intersected(rect(-6, h - 1.4 if h < 0 else h - 0.6, 5.2, 2.6)),
            "#24111F",
        )
        painter.restore()

    def morpho(x, y, e, angle):
        painter.save()
        painter.translate(x, y)
        painter.rotate(angle)
        painter.scale(e, e)
        for s in (-1, 1):
            painter.save()
            painter.scale(s, 1)
            haute = courbe(
                (0, -0.5), (1.5, -4, 4.5, -5.5, 6.5, -4.2), (6.4, -1.8, 4, 0.2, 0, 0.5)
            )
            basse = courbe(
                (0, 0.3), (2.5, 0.2, 5, 1, 4.6, 2.8), (3.8, 4.8, 1, 3.8, 0, 1.4)
            )
            for aile in (basse, haute):
                g = QRadialGradient(QPointF(0, 0), 7)
                for pos, c in (
                    (0, "#0F4FB8"),
                    (0.45, "#1E9BF0"),
                    (0.72, "#6FE3FF"),
                    (1, "#2A78E0"),
                ):
                    g.setColorAt(pos, QColor(c))
                remplir(aile, g)
                trait(aile, "#10102E", 0.55)
            for px, py in ((5.6, -4), (5.8, -2.8), (4, 3.2)):
                disque(px, py, 0.28, "#FFFFFF")
            painter.restore()
        ovale(0, 0.4, 0.45, 2.2, "#140E22")
        for s in (-1, 1):
            trait(arc(0, -1.6, s * 0.6, -3.4, s * 1.8, -4), "#140E22", 0.22)
        painter.restore()

    def branche():
        forme = courbe(
            (-3, 76),
            (10, 79.5, 24, 79, 41, 76.2),
            (41.6, 77, 41.6, 77.8, 40.8, 78.2),
            (26, 83, 10, 84.5, -3, 84),
        )
        remplir(forme, degrade(76, 84, "#A8673F", "#432632", "#241728"))
        painter.save()
        painter.setClipPath(forme, Qt.ClipOperation.IntersectClip)
        alea = random.Random(61)
        for _ in range(int(60 * densite) + 8):
            x, y = alea.uniform(-3, 40), alea.uniform(77, 84)
            ligne(
                x,
                y,
                x + alea.uniform(1.5, 5),
                y + alea.uniform(-0.4, 0.4),
                rgba("#241424", 160),
                0.3,
            )
        for x in (4, 7, 33, 36):
            ovale(x, 78.4 + (x > 20) * -0.6, 2.6, 0.9, "#6C8F3A")
        painter.restore()
        for x, y, l in ((35, 79.5, 13), (38, 78.5, 8), (4, 83, 11)):
            trait(arc(x, y, x - 2.5, y + l * 0.7, x + 0.5, y + l), "#3E5A34", 0.45)
            for i in range(1, 5):
                feuille(
                    x - 1.3 * math.sin(i * 0.63),
                    y + l * i / 5,
                    25 if i % 2 else 155,
                    2.4,
                    "#3F7F45",
                )

    def jaguar():
        robe, ombre, creme, noir = "#EFA83C", "#B86F22", "#FBE7BE", "#2A1712"
        painter.save()
        painter.translate(1.5, 59)
        # Queue pendante
        queue = courbe(
            (5, 14),
            (-0.5, 17, 4, 25, 1.5, 29),
            (0, 33, 4.5, 34.5, 7, 31.5),
            ferme=False,
        )
        trait(queue, ombre, 3)
        trait(queue, robe, 2.2)
        for t in (0.3, 0.45, 0.6, 0.74):
            p = queue.pointAtPercent(t)
            disque(p.x(), p.y(), 0.55, noir)
        for t in (0.86, 0.93, 0.99):
            p = queue.pointAtPercent(t)
            disque(p.x(), p.y(), 1.05, noir)
        # Corps allongé sur la branche
        corps = courbe(
            (3, 14),
            (3.5, 8, 9, 5.5, 14, 7.5),
            (18, 8.8, 20, 5.5, 25, 6),
            (30, 6.5, 32, 11, 30.5, 16),
            (29, 20, 24, 19.5, 18, 19),
            (12, 20.5, 4, 21, 3, 14),
        )
        remplir(corps, degrade(6, 21, "#FFC35A", robe, ombre))
        painter.save()
        painter.setClipPath(corps, Qt.ClipOperation.IntersectClip)
        ovale(19, 20.5, 14, 3.6, creme)
        alea = random.Random(4)
        for j, y in enumerate((8.6, 12.4, 16.2)):
            for i in range(8):
                x = 4.5 + i * 3.7 + (j % 2) * 1.85 + alea.uniform(-0.35, 0.35)
                yy = y + alea.uniform(-0.45, 0.45)
                disque(x, yy, 1.2, "#CF8226")
                for k in range(6):
                    if k != (i + j) % 6:
                        a = k * math.pi / 3 + i * 0.7
                        ovale(
                            x + math.cos(a) * 1.4,
                            yy + math.sin(a) * 1.2,
                            0.6,
                            0.48,
                            noir,
                        )
                disque(x + 0.15, yy - 0.1, 0.32, noir)
        painter.restore()
        trait(arc(4.5, 14.5, 8, 7.5, 13.5, 12), ombre, 0.6)  # galbe de la cuisse
        trait(arc(13.5, 12, 15.5, 16, 12, 18.5), ombre, 0.6)

        # Pattes : arrière repliée, avant tendue et avant pendante
        def patte(x, y, rx, ry):
            ovale(x, y, rx, ry, robe)
            for k in (-0.45, 0.05, 0.55):
                ligne(
                    x + rx * k + 0.3,
                    y + ry * 0.25,
                    x + rx * k + 0.3,
                    y + ry * 0.85,
                    noir,
                    0.28,
                )

        patte(12, 19.2, 4, 1.7)
        membre = courbe(
            (22, 13),
            (20.5, 18, 21, 22, 21.5, 25),
            (22.5, 27.5, 26.5, 27.5, 26.5, 25),
            (26, 21, 27, 17, 28, 14),
        )
        remplir(membre, degrade(13, 27, robe, ombre))
        for x, y in ((23, 17), (25.5, 19), (22.8, 21), (24.8, 23)):
            disque(x, y, 0.55, noir)
        patte(24, 25.8, 2.8, 1.8)
        patte(32.5, 18.2, 3.6, 1.6)
        # Tête, de face
        painter.save()
        painter.translate(27.5, 14)
        painter.scale(0.88, 0.88)
        painter.translate(-27.5, -14)
        for s in (-1, 1):
            disque(27.5 + s * 4.7, 2.6, 2.3, robe)
            disque(27.5 + s * 4.7, 2.8, 1.25, noir)
            disque(27.5 + s * 4.5, 3.2, 0.75, creme)
        tete = courbe(
            (27.5, 0.8),
            (32, 0.8, 34, 4, 34, 8),
            (35.5, 11, 32, 14.5, 27.5, 15),
            (23, 14.5, 19.5, 11, 21, 8),
            (21, 4, 23, 0.8, 27.5, 0.8),
        )
        trait(tete, ombre, 0.7)
        remplir(tete, degrade(1, 15, "#FFC866", robe))
        for s in (-1, 1):
            ovale(27.5 + s * 1.9, 11.6, 2.5, 2.1, creme)
        ovale(27.5, 13.6, 1.9, 1.2, creme)
        remplir(
            courbe(
                (26.7, 4.5),
                (27.2, 6, 27.1, 8, 26.4, 9.6),
                (27.2, 9.3, 27.8, 9.3, 28.6, 9.6),
                (27.9, 8, 27.8, 6, 28.3, 4.5),
            ),
            "#FFD27A",
        )
        for s in (-1, 1):
            x = 27.5 + s * 2.9
            oeil = courbe(
                (x - s * 1.35, 8.1),
                (x - s * 0.7, 6.8, x + s * 0.7, 6.3, x + s * 1.5, 6.6),
                (x + s * 1.0, 8.1, x - s * 0.3, 8.6, x - s * 1.35, 8.1),
            )
            remplir(oeil, "#E6B22E")
            ovale(x + s * 0.05, 7.45, 0.42, 0.68, noir)
            disque(x + 0.3, 7.15, 0.17, "#FFFFFF")
            trait(oeil, noir, 0.48)
            trait(arc(x - s * 1.5, 6.9, x, 5.4, x + s * 2.0, 5.5), ombre, 0.55)
            ligne(x - s * 1.35, 8.1, x - s * 1.55, 9.1, noir, 0.32)
        remplir(
            courbe(
                (26.2, 9.8),
                (27, 9.3, 28, 9.3, 28.8, 9.8),
                (28.6, 10.8, 28, 11.3, 27.5, 11.5),
                (27, 11.3, 26.4, 10.8, 26.2, 9.8),
            ),
            "#B4555A",
        )
        ligne(27.5, 11.5, 27.5, 12.4, noir, 0.28)
        trait(arc(25.6, 12.9, 26.6, 13.4, 27.5, 12.4), noir, 0.28)
        trait(arc(29.4, 12.9, 28.4, 13.4, 27.5, 12.4), noir, 0.28)
        for x, y, r in (
            (25.2, 3, 0.5),
            (27.5, 2.6, 0.45),
            (29.8, 3, 0.5),
            (24, 4.6, 0.55),
            (31, 4.6, 0.55),
            (22.6, 7, 0.5),
            (32.4, 7, 0.5),
            (22.6, 9.8, 0.6),
            (32.4, 9.8, 0.6),
            (26.2, 2.2, 0.3),
            (28.8, 2.2, 0.3),
        ):
            disque(27.5 + (x - 27.5), y, r, noir)
        if detail:
            for s in (-1, 1):
                for dy in (-0.3, 0.5, 1.3):
                    disque(
                        27.5 + s * (1.7 + abs(dy) * 0.3), 11.5 + dy * 0.6, 0.17, noir
                    )
                    trait(
                        arc(
                            27.5 + s * 2.6,
                            11.6 + dy * 0.6,
                            27.5 + s * 5.5,
                            10.9 + dy,
                            27.5 + s * 7.8,
                            11.6 + dy * 1.8,
                        ),
                        rgba("#FFF8E8", 210),
                        0.16,
                    )
        painter.restore()
        painter.restore()

    # 1.9 -- Drapeaux guyanais et français -------------------------------------

    def encadrer(x, y, l, h, motif):
        """Drapeau dans un cartouche arrondi, comme sur les autres pays."""
        painter.save()
        painter.translate(x, y)
        fond = QPainterPath()
        fond.addRoundedRect(QRectF(0, 0, l, h), 1.3, 1.3)
        painter.strokePath(fond, QPen(QColor("#FFF1D6"), 1.5))
        painter.setClipPath(fond, Qt.ClipOperation.IntersectClip)
        motif(l, h)
        painter.restore()

    def bandeau(x, y, l, h, couleur):
        painter.fillRect(QRectF(x, y, l, h), QColor(couleur))

    def aplat(couleur, *points):
        p = QPainterPath(QPointF(*points[0]))
        for point in points[1:]:
            p.lineTo(*point)
        p.closeSubpath()
        painter.fillPath(p, QColor(couleur))

    def astre(x, y, r, couleur, n=5, creux=0.382, angle=-90):
        """Étoile à n branches."""
        points = []
        for i in range(2 * n):
            a, d = math.radians(angle + i * 180 / n), r * (creux if i % 2 else 1)
            points.append((x + d * math.cos(a), y + d * math.sin(a)))
        aplat(couleur, *points)

    def guyane(l, h):
        """Drapeau adopté par le conseil général de Guyane en 2010."""
        bandeau(0, 0, l, h, "#078930")
        aplat("#FCDD09", (0, 0), (l, h), (0, h))
        astre(l / 2, 0.51 * h, 0.17 * h, "#DA121A")

    def france(l, h):
        """Drapeau français."""
        for i, c in enumerate(("#002654", "#FFFFFF", "#CE1126")):
            bandeau(i * l / 3, 0, l / 3 + 0.05, h, c)

    # 1.10 -- Composition ------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        if avec_ciel:
            ciel()
        pas_de_tir()
        flamme()
        fusee()
        foret_lointaine()
        fumee()
        foret_moyenne()
        halo(axe, 73, 40, 4, rgba("#FFD9A8", 170))
        fleuve()
        berges()
        pirogue()
        for x, y, r, a in (
            (68, 94.5, 6.5, 0.2),
            (81, 98.5, 6, 0.9),
            (56, 98.5, 5, 0.5),
            (77, 91, 3.6, 1.4),
        ):
            nenuphar(x, y, r, a)
        fleur_de_nenuphar(69, 93.8, 1.15)
        premier_plan()
        branche()
        jaguar()
        for x, y, e, b in (
            (30, 27, 0.75, True),
            (18, 35, 0.62, False),
            (33, 41, 0.55, True),
            (21, 48, 0.45, False),
            (12, 25, 0.42, True),
        ):
            ibis(x, y, e, b)
        morpho(9, 56, 0.85, -18)
        morpho(88, 76, 0.7, 22)
        encadrer(3, 3, 15.6, 10.4, guyane)
        encadrer(21.2, 3, 15.6, 10.4, france)
    finally:
        painter.restore()
