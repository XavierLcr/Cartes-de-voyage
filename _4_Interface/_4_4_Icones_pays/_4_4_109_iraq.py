################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.109 – Irak                                                               #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


import math
import random

from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import (
    QBrush,
    QColor,
    QFont,
    QLinearGradient,
    QPainter,
    QPainterPath,
    QPen,
    QRadialGradient,
    QTransform,
)

# 1 -- Fonction de création du dessin ------------------------------------------


def draw_iraq_icon(
    painter: QPainter,
    centre: QPointF,
    taille: float,
    avec_ciel: bool = True,
):
    """
    Dessine une illustration de l'Irak dans une zone locale de 100 x 100.

    La porte d'Ishtar (aurochs et dragons mušḫuššu) au bout de la voie
    processionnelle (lions), la ziggurat d'Ur, le minaret de Samarra et le
    drapeau. Sous 96 px, les détails trop fins sont omis.
    """

    detail = taille >= 96
    horizon = 70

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

    def rgba(c, a=255):
        q = QColor(c)
        q.setAlpha(a)
        return q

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

    def disque(x, y, r, couleur):
        path = QPainterPath()
        path.addEllipse(QPointF(x, y), r, r)
        remplir(path, couleur)

    def halo(x, y, r, couleur):
        g = QRadialGradient(QPointF(x, y), r)
        g.setColorAt(0, couleur)
        g.setColorAt(1, rgba(couleur, 0))
        disque(x, y, r, g)

    def rosette(x, y, r):
        if not detail:
            disque(x, y, r, "#F4CD6A")
            return
        for k in range(8):
            a = k * math.pi / 4
            disque(
                x + math.cos(a) * r * 0.66,
                y + math.sin(a) * r * 0.66,
                r * 0.36,
                "#FFF3D2",
            )
        disque(x, y, r * 0.46, "#E7A52F")
        disque(x, y, r * 0.16, "#7A3E1D")

    def merlon(x, base, l, h, couleur):
        """Créneau à redans, caractéristique de Babylone."""
        a, b = l / 6, h / 3
        path = poly(
            (x, base),
            (x, base - b),
            (x + a, base - b),
            (x + a, base - 2 * b),
            (x + 2 * a, base - 2 * b),
            (x + 2 * a, base - h),
            (x + 4 * a, base - h),
            (x + 4 * a, base - 2 * b),
            (x + 5 * a, base - 2 * b),
            (x + 5 * a, base - b),
            (x + l, base - b),
            (x + l, base),
        )
        remplir(path, couleur)
        trait(path, "#E9B949", 0.35)

    def briques(zone, graine):
        """Glaçure : briques nuancées et joints, limités à la zone."""
        if not detail:
            return
        alea = random.Random(graine)
        r = zone.boundingRect()
        painter.save()
        painter.setClipPath(zone, Qt.ClipOperation.IntersectClip)
        y, rang = r.top(), 0
        while y < r.bottom():
            x = r.left() - (rang % 2) * 1.4
            while x < r.right():
                v = alea.random()
                if v < 0.22:
                    remplir(rect(x, y, 2.8, 1.35), rgba("#4FA6D8", int(30 + v * 260)))
                elif v > 0.84:
                    remplir(rect(x, y, 2.8, 1.35), rgba("#06163F", 75))
                ligne(x, y, x, y + 1.35, rgba("#04143A", 120), 0.16)
                x += 2.8
            ligne(r.left(), y, r.right(), y, rgba("#04143A", 140), 0.18)
            y += 1.35
            rang += 1
        painter.restore()

    # 1.2 -- Ciel --------------------------------------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, horizon + 4),
            degrade(0, horizon, "#151C4F", "#513576", "#C9557A", "#FF9A55", "#FFD885"),
        )
        alea = random.Random(2)
        for _ in range(45 if detail else 14):
            disque(
                alea.uniform(0, 100),
                alea.uniform(0, 20),
                alea.uniform(0.15, 0.42),
                rgba("#FFF6DC", alea.randint(110, 230)),
            )
        halo(50, 27, 40, rgba("#FFD27A", 215))
        for i in range(24):
            a = math.radians(i * 15 + 4)
            remplir(
                poly(
                    (50, 27),
                    (50 + 55 * math.cos(a - 0.04), 27 + 55 * math.sin(a - 0.04)),
                    (50 + 55 * math.cos(a + 0.04), 27 + 55 * math.sin(a + 0.04)),
                ),
                rgba("#FFE9A8", 22),
            )
        disque(50, 27, 10, degrade(17, 37, "#FFFBE0", "#FFC95F"))
        for x, y, l, c in (
            (-6, 30, 40, "#7C3F78"),
            (70, 24, 40, "#6E3A79"),
            (60, 37, 32, "#E0687A"),
            (2, 41, 30, "#F08872"),
        ):
            remplir(
                courbe(
                    (x, y),
                    (x + l * 0.3, y - 2.6, x + l * 0.6, y - 2.6, x + l, y),
                    (x + l * 0.6, y + 0.8, x + l * 0.3, y + 1, x, y),
                ),
                c,
            )

    # 1.3 -- Lointains : ziggurat, minaret, palmiers ---------------------------

    def ziggurat():
        for x1, x2, y1, y2 in ((-5, 25, 58, 70), (0, 20, 51, 58), (5, 15, 46, 51)):
            remplir(
                poly((x1, y2), (x1 + 2, y1), (x2 - 2, y1), (x2, y2)),
                degrade(y1, y2, "#C9785F", "#8F4F63"),
            )
            remplir(
                poly(
                    ((x1 + x2) / 2 + 2, y1),
                    (x2 - 2, y1),
                    (x2, y2),
                    ((x1 + x2) / 2 + 2, y2),
                ),
                rgba("#FFC07A", 90),
            )
            ligne(x1 + 2, y1, x2 - 2, y1, "#FFD39A", 0.45)
            if detail:
                x = x1 + 3
                while x < x2 - 3:
                    ligne(x, y1 + 1.2, x - 0.3, y2 - 0.5, rgba("#5E3055", 110), 0.7)
                    x += 2.3
        remplir(poly((7, 70), (9.2, 51), (11, 51), (13, 70)), "#E5A173")
        if detail:
            for i in range(13):
                y = 52.5 + i * 1.35
                ligne(9.1 - i * 0.15, y, 11.1 + i * 0.14, y, "#8F4F63", 0.3)

    def minaret():
        """La Malwiya de Samarra : rampe hélicoïdale autour d'un cône."""
        remplir(rect(82, 66, 18, 5), "#8F4F63")
        y, l = 66, 13.0
        for i in range(6):
            h = 4.4 - i * 0.25
            etage = poly(
                (91 - l / 2, y),
                (91 - l / 2 + 0.7, y - h + 1),
                (91 + l / 2 - 0.7, y - h - 0.6),
                (91 + l / 2, y),
            )
            g = QLinearGradient(91 - l / 2, 0, 91 + l / 2, 0)
            g.setColorAt(0, QColor("#FFC281"))
            g.setColorAt(1, QColor("#8A4A62"))
            remplir(etage, g)
            ligne(
                91 - l / 2 + 0.5,
                y - h + 1,
                91 + l / 2 - 0.5,
                y - h - 0.6,
                "#FFE0AA",
                0.6,
            )
            y -= h - 0.2
            l -= 1.75
        remplir(rect(89.6, y - 3.6, 2.8, 3.8), "#C9785F")
        remplir(rect(89.2, y - 4.2, 3.6, 0.8), "#FFD39A")

    def palmier(x, pied, hx, hy, e, graine):
        tronc = QPainterPath(QPointF(x, pied))
        tronc.quadTo(QPointF(x - (hx - x) * 0.2, (pied + hy) / 2), QPointF(hx, hy))
        trait(tronc, "#3B2038", 1.7 * e)
        alea = random.Random(graine)
        for dx, dy in (
            (-11, 4),
            (-10, -3),
            (-4, -7),
            (3, -7),
            (10, -3),
            (11, 4),
            (-5, 7),
            (6, 7),
        ):
            fx, fy = hx + dx * e, hy + dy * e
            nervure = QPainterPath(QPointF(hx, hy))
            nervure.quadTo(QPointF((hx + fx) / 2, min(hy, fy) - 5 * e), QPointF(fx, fy))
            couleur = alea.choice(("#1F3A3D", "#27493F", "#33573C"))
            trait(nervure, couleur, 0.6 * e)
            for i in range(1, 15 if detail else 8):
                p = nervure.pointAtPercent(i / (15 if detail else 8))
                for s in (-1, 1):
                    ligne(
                        p.x(),
                        p.y(),
                        p.x() + s * 1.1 * e + dx * 0.08 * e,
                        p.y() + 2.8 * e,
                        couleur,
                        (0.55 if detail else 1.0) * e,
                    )
        for ox in (-1.1, 0.2, 1.3):
            disque(hx + ox * e, hy + 1.4 * e, 0.9 * e, "#B0602C")

    # 1.4 -- Bestiaire (repère local d'environ 20 x 14, tête à droite) ---------

    def aurochs():
        poil, fonce = "#F2B24C", "#8A4B1F"
        for pts in (
            ((12.2, 8), (11, 10.5), (11.2, 13.2)),
            ((5.8, 8), (7.3, 10.3), (6.4, 13.2)),
        ):
            trait(poly_ouvert(pts), "#C98632", 1.35)
        trait(courbe((3, 4), (0, 5, 1.6, 8, 0.8, 10.6), ferme=False), poil, 0.65)
        remplir(
            courbe(
                (0.8, 9.8),
                (-0.6, 11.5, 0, 13, 1.1, 13.4),
                (2.1, 12.5, 1.8, 11, 0.8, 9.8),
            ),
            fonce,
        )
        corps = courbe(
            (2.4, 5),
            (3, 2.4, 7, 4, 10, 3),
            (12, 1.6, 13.5, 2.4, 15.8, 1.6),
            (17.6, 1.4, 18.4, 3, 19.8, 4.8),
            (20, 6.4, 18.6, 6.6, 17.4, 5.8),
            (15.8, 5.2, 16.2, 8, 14.4, 9),
            (11, 8.2, 8, 9.6, 5, 8.2),
            (2.6, 8.6, 1.8, 7, 2.4, 5),
        )
        remplir(corps, poil)
        for pts in (
            ((13.6, 8), (14.4, 10.5), (14.2, 13.2)),
            ((3.8, 7.4), (2.9, 10.2), (4, 13.2)),
        ):
            trait(poly_ouvert(pts), poil, 1.45)
        for x in (4, 6.4, 11.2, 14.2):
            remplir(poly((x - 0.9, 13), (x + 0.7, 13), (x + 1, 14), (x - 1, 14)), fonce)
        trait(
            courbe((16, 2), (16.4, -0.4, 18, -1.2, 20, -0.6), ferme=False),
            "#FFF0C4",
            0.8,
        )
        remplir(poly((15.3, 2.2), (13.8, 0.2), (16.2, 1.5)), poil)
        disque(17.5, 3.5, 0.5, "#10234F")
        if detail:  # toison bouclée
            for x, y in (
                (4.5, 4.4),
                (6, 4.5),
                (7.5, 4.5),
                (9, 4),
                (10.5, 3.6),
                (12, 3.2),
                (13.4, 3.4),
                (14.5, 4.2),
                (15, 5.8),
                (14.4, 7.2),
            ):
                disque(x, y, 0.48, "#1E5AA8")

    def poly_ouvert(points):
        path = QPainterPath(QPointF(*points[0]))
        for p in points[1:]:
            path.lineTo(*p)
        return path

    def dragon():
        blanc, or_ = "#F6ECCB", "#E9A832"
        trait(
            courbe(
                (4, 7),
                (-1, 7.4, -0.6, 3, 1, 1.6),
                (2.4, 0.4, 2.8, 2, 1.6, 2.6),
                ferme=False,
            ),
            blanc,
            1.0,
        )
        for pts in (
            ((11.4, 8), (10.6, 11), (11.2, 13.2)),
            ((6, 8), (7.4, 10.4), (6.8, 13.2)),
        ):
            trait(poly_ouvert(pts), "#C9B98F", 1.0)
        corps = courbe(
            (3.6, 6.6),
            (5, 4.4, 9, 5.6, 12, 5.2),
            (14.2, 4.4, 13.4, 1.6, 15, 0),
            (16.4, -1.2, 18, -0.4, 19.8, 0.8),
            (19.8, 2, 18, 1.8, 16.8, 2.2),
            (15.6, 3.6, 17, 6.8, 14, 8.8),
            (10, 9.8, 6, 9.4, 3.6, 6.6),
        )
        remplir(corps, blanc)
        for pts in (
            ((13, 8.4), (14, 10.8), (13.8, 13.4)),
            ((4.8, 7.6), (3.6, 10.4), (4.6, 13.2)),
        ):
            trait(poly_ouvert(pts), blanc, 1.15)
        for x in (4.6, 6.8, 11.2, 13.8):
            trait(poly_ouvert(((x - 0.9, 14), (x, 13), (x + 1.2, 13.8))), or_, 0.65)
        trait(
            courbe((15.6, -0.4), (14.6, -3.4, 17, -3.6, 17.2, -2.4), ferme=False),
            or_,
            0.65,
        )
        trait(courbe((15, 0.4), (12.8, 1.2, 13.6, 3.4, 12, 4.6), ferme=False), or_, 0.7)
        trait(poly_ouvert(((19.6, 1.6), (21, 2.6), (22, 2.2))), "#E4553B", 0.35)
        trait(poly_ouvert(((21, 2.6), (21.6, 3.4))), "#E4553B", 0.35)
        disque(17.2, 0.5, 0.48, "#10234F")
        if detail:  # écailles
            for j, y in enumerate((6.3, 7.4, 8.4)):
                for i in range(7):
                    x = 5.4 + i * 1.3 + (j % 2) * 0.6
                    trait(
                        courbe(
                            (x, y),
                            (x + 0.1, y + 0.8, x + 0.9, y + 0.8, x + 1, y),
                            ferme=False,
                        ),
                        or_,
                        0.22,
                    )

    def lion():
        robe, criniere = "#FBEFC9", "#E39A2E"
        for pts in (
            ((12, 8), (10.6, 10.6), (11, 13.2)),
            ((5.6, 8), (7.6, 10.4), (7, 13.2)),
        ):
            trait(poly_ouvert(pts), "#CDBB8B", 1.4)
        trait(
            courbe(
                (3, 5.4),
                (-0.5, 5, -1.4, 10, 0.6, 11.6),
                (2, 12.4, 2.6, 11, 1.8, 10.4),
                ferme=False,
            ),
            robe,
            0.8,
        )
        corps = courbe(
            (2.6, 5.4),
            (4, 3.4, 8, 5, 12, 3.6),
            (15, 3, 17, 4, 17, 8),
            (15.6, 9.6, 13, 8.8, 10.6, 8.4),
            (8, 8, 6.4, 9.2, 4, 8.6),
            (2.4, 8, 2, 6.6, 2.6, 5.4),
        )
        remplir(corps, robe)
        for pts in (
            ((14.4, 8), (16, 10.4), (16.6, 13.2)),
            ((4, 7.4), (2.8, 10.4), (4, 13.2)),
        ):
            trait(poly_ouvert(pts), robe, 1.7)
        for x in (4.4, 7.4, 11.4, 17):
            disque(x, 13.3, 0.85, robe)
        remplir(
            courbe(
                (10.8, 4),
                (11.6, 0.6, 15, -0.6, 17, 1.4),
                (18.4, 3, 17, 4.6, 17, 6),
                (17.6, 8, 15.6, 10, 14, 8.6),
                (13.4, 7, 11, 6.6, 10.8, 4),
            ),
            criniere,
        )
        remplir(
            courbe(
                (15.4, 2),
                (17, 0.8, 19.4, 1.6, 20.4, 3.4),
                (20, 4.2, 18.6, 3.8, 17.8, 4.4),
                (18.8, 5.2, 19.6, 5.2, 19.8, 5.8),
                (18.4, 7, 16, 6.4, 15.4, 2),
            ),
            robe,
        )
        disque(15.8, 1.2, 0.8, robe)
        disque(17.6, 2.6, 0.45, "#10234F")
        if detail:
            for x, y in (
                (12.2, 3.2),
                (13.8, 2.2),
                (12.8, 5),
                (14.4, 4.2),
                (15.4, 6),
                (14.6, 7.6),
                (16, 8),
                (13.2, 6.6),
            ):
                trait(poly_ouvert(((x, y - 0.5), (x - 0.5, y + 0.8))), "#9C5A1C", 0.3)

    def animal(dessin, x, y, echelle, miroir=False, cisaillement=0.0):
        painter.save()
        painter.translate(x, y)
        painter.shear(0, cisaillement)
        painter.scale(-echelle if miroir else echelle, echelle)
        painter.translate(-10, -7)
        dessin()
        painter.restore()

    # 1.5 -- Voie processionnelle ----------------------------------------------

    def sol():
        remplir(rect(0, horizon, 100, 30), degrade(horizon, 100, "#A9685A", "#5A3143"))
        voie = poly((22, 80), (78, 80), (112, 101), (-12, 101))
        remplir(voie, degrade(80, 100, "#FFD596", "#B4785C"))
        painter.save()
        painter.setClipPath(voie, Qt.ClipOperation.IntersectClip)
        for i in range(-9, 10):  # dalles fuyant vers l'horizon
            ligne(50 + i * 2.6, 72, 50 + i * 13, 108, rgba("#70404A", 150), 0.35)
        y, pas = 81.2, 1.4
        while y < 100:
            ligne(-12, y, 112, y, rgba("#70404A", 150), 0.35)
            y += pas
            pas *= 1.33
        halo(50, 82, 22, rgba("#FFE4A0", 150))
        painter.restore()

    def mur(miroir):
        """Mur latéral en perspective, orné d'un lion passant."""
        painter.save()
        if miroir:
            painter.translate(100, 0)
            painter.scale(-1, 1)
        haut = lambda x: 61 + x * 0.42
        bas = lambda x: 96 - x * 0.73
        face = poly((-1, haut(-1)), (22, haut(22)), (22, bas(22)), (-1, bas(-1)))
        x = 0.0
        for l in (5.6, 5.0, 4.4, 3.8):
            merlon(x, haut(x + l / 2) + 0.3, l * 0.82, l * 0.75, QColor("#1C4C9C"))
            x += l
        remplir(face, degrade(61, 96, "#2767B5", "#10306F"))
        briques(face, 41)
        for d, sens, f in ((2.3, 1, haut), (2.3, -1, bas)):
            remplir(
                poly(
                    (-1, f(-1)),
                    (22, f(22)),
                    (22, f(22) + sens * d * 1.1),
                    (-1, f(-1) + sens * d * 1.7),
                ),
                "#0C2156",
            )
            x = 1.2
            while x < 21:
                k = 1 - x / 55
                rosette(x, f(x) + sens * d * 0.72 * k, 1.05 * k)
                x += 3.3 * k
            ligne(-1, f(-1), 22, f(22), "#F4C65B", 0.65)
        animal(lion, 10.2, 76.3, 0.86, cisaillement=-0.09)
        if miroir:  # le mur opposé au soleil est légèrement ombré
            remplir(face, rgba("#08103A", 45))
        painter.restore()

    # 1.6 -- La porte d'Ishtar -------------------------------------------------

    def tour(x, miroir):
        face = rect(x, 23, 20, 57)
        flanc_x = x + 20 if not miroir else x - 3
        d = 1 if not miroir else -1
        cote = x + 20 if not miroir else x
        remplir(
            poly((cote, 23), (cote + 3 * d, 26), (cote + 3 * d, 78), (cote, 80)),
            degrade(23, 80, "#143A7C", "#081B4C"),
        )
        for k in range(3):
            merlon(
                x + 0.2 + k * 6.75,
                23.4,
                6.1,
                5.8,
                degrade(17, 24, "#3A85CC", "#1E55A8"),
            )
        remplir(face, degrade(23, 80, "#3380C8", "#1C55AA", "#112F73"))
        briques(face, 7 + int(x))

        for y in (27, 43.5, 60, 76.3):  # frises de rosettes
            remplir(rect(x, y - 1.9, 20, 3.8), "#0C2156")
            ligne(x, y - 1.9, x + 20, y - 1.9, "#F4C65B", 0.5)
            ligne(x, y + 1.9, x + 20, y + 1.9, "#F4C65B", 0.5)
            for k in range(5):
                rosette(x + 2.2 + k * 3.9, y, 1.45)

        for k, (dessin, y) in enumerate(
            ((dragon, 35.3), (aurochs, 51.8), (dragon, 68.2))
        ):
            animal(dessin, x + 10 + (0.4 if miroir else -0.4), y, 0.78, miroir)

        # Arête éclairée par le contre-jour
        ligne(
            x + (20 if not miroir else 0),
            23,
            x + (20 if not miroir else 0),
            79,
            "#FFCF7A",
            0.55,
        )
        ligne(x, 23.2, x + 20, 23.2, "#FFD98E", 0.8)

    def arche(x, l, naissance, pied):
        path = QPainterPath(QPointF(x, pied))
        path.lineTo(x, naissance)
        path.arcTo(QRectF(x, naissance - l / 2, l, l), 180, -180)
        path.lineTo(x + l, pied)
        path.closeSubpath()
        return path

    def corps_central():
        for k in range(4):
            merlon(
                36.5 + k * 6.9, 36.4, 6.2, 5.4, degrade(31, 37, "#3A85CC", "#1E55A8")
            )
        face = rect(36, 36, 28, 43)
        remplir(face, degrade(36, 79, "#2B72BC", "#15408C"))
        briques(face, 99)
        ligne(36, 36.2, 64, 36.2, "#FFD98E", 0.8)
        animal(aurochs, 44.3, 42, 0.47)
        animal(aurochs, 55.7, 42, 0.47, miroir=True)

        # Archivolte ornée
        remplir(arche(39.6, 20.8, 59, 79.5), "#0C2156")
        trait(arche(39.6, 20.8, 59, 79.5), "#F4C65B", 0.7)
        for k in range(11):
            a = math.pi * (1 - k / 10)
            rosette(50 + 9 * math.cos(a), 59 - 9 * math.sin(a), 1.25)
        for k in range(1, 8):
            rosette(41, 59 + k * 2.75, 1.25)
            rosette(59, 59 + k * 2.75, 1.25)

        # Passage : profondeur et lueur au bout
        passage = arche(42.6, 14.8, 59, 79.5)
        remplir(passage, degrade(51, 80, "#070B26", "#2A1638"))
        trait(passage, "#F4C65B", 0.65)
        remplir(arche(45.2, 9.6, 63, 78.5), "#160E2E")
        lointain = arche(46.8, 6.4, 67, 78)
        remplir(lointain, degrade(64, 78, "#FF9E55", "#FFE9A6"))
        halo(50, 76, 9, rgba("#FFCE6E", 130))
        if detail:  # un voyageur, pour donner l'échelle
            disque(50.2, 74.3, 0.75, "#3A1C36")
            remplir(poly((49.4, 75), (51, 75), (51.6, 78.6), (48.8, 78.6)), "#3A1C36")
            ligne(51.8, 73.6, 51.8, 78.8, "#3A1C36", 0.3)

    def porte():
        remplir(rect(14, 78.6, 72, 2), "#3A2348")
        corps_central()
        tour(16, False)
        tour(64, True)
        remplir(rect(15, 79.2, 24.5, 1.8), "#E2A468")
        remplir(rect(60.5, 79.2, 24.5, 1.8), "#E2A468")

    def brasero(x):
        halo(x, 79, 9, rgba("#FFAE45", 170))
        ligne(x, 84.5, x - 2, 90, "#3A2030", 0.8)
        ligne(x, 84.5, x + 2, 90, "#3A2030", 0.8)
        ligne(x, 84.5, x, 90.5, "#3A2030", 0.8)
        remplir(
            courbe((x - 2.8, 83), (x - 2, 86.4, x + 2, 86.4, x + 2.8, 83)), "#8A5A2C"
        )
        ligne(x - 2.8, 83, x + 2.8, 83, "#F4C65B", 0.7)
        for l, h, c in (
            (2.3, 8, "#E8432A"),
            (1.6, 6, "#FF9A2E"),
            (0.8, 3.8, "#FFF0A0"),
        ):
            remplir(
                courbe(
                    (x, 83),
                    (x - l * 1.5, 82, x - l * 0.2, 79, x + 0.4, 83 - h),
                    (x + l * 0.2, 80, x + l * 1.6, 81, x, 83),
                ),
                c,
            )

    # 1.7 -- Drapeau -----------------------------------------------------------

    def drapeau():
        painter.save()
        painter.translate(3, 3)
        fond = QPainterPath()
        fond.addRoundedRect(QRectF(0, 0, 19.5, 13), 1.3, 1.3)
        trait(fond, "#FFF1D6", 1.5)
        painter.setClipPath(fond, Qt.ClipOperation.IntersectClip)
        for i, couleur in enumerate(("#CE1126", "#FFFFFF", "#000000")):
            painter.fillRect(
                QRectF(0, i * 13 / 3, 19.5, 13 / 3 + 0.05), QColor(couleur)
            )
        # Takbir en vert sur la bande blanche, ajusté à la place disponible
        police = QFont()
        police.setFamilies(
            ["Noto Kufi Arabic", "Segoe UI", "Geeza Pro", "Noto Sans Arabic"]
        )
        police.setPixelSize(100)
        police.setBold(True)
        texte = QPainterPath()
        texte.addText(0, 0, police, "الله أكبر")
        r = texte.boundingRect()
        if not r.isEmpty():
            k = min(12.5 / r.width(), 3.6 / r.height())
            t = QTransform()
            t.translate(9.75, 6.5)
            t.scale(k, k)
            t.translate(-r.center().x(), -r.center().y())
            remplir(t.map(texte), "#007A3D")
        painter.restore()

    # 1.8 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        if avec_ciel:
            ciel()
        ziggurat()
        minaret()
        palmier(3, 74, 7, 46, 0.9, 1)
        palmier(99, 74, 95, 51, 0.8, 2)
        sol()
        porte()
        mur(False)
        mur(True)
        brasero(30)
        brasero(70)
        drapeau()
    finally:
        painter.restore()
