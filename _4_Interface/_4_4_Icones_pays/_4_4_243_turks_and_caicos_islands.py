################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.243 – Îles Turques-et-Caïques                                            #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


import math
import random

from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import (
    QColor,
    QLinearGradient,
    QPainter,
    QPainterPath,
    QPen,
    QRadialGradient,
)


# 1 -- Fonction de création du dessin ------------------------------------------


def draw_turks_and_caicos_islands_icon(
    painter: QPainter,
    centre: QPointF,
    taille: float,
):
    """Marais salants, phare de Grand Turk et emblèmes des îles (zone 100 x 100).

    Géométrie commune :
    - horizon à y = 40, point de fuite des bassins en (54, 40) ;
    - un objet posé à la profondeur z est réduit d'un facteur 1 / z ;
    - soleil haut à gauche : faces gauches claires, ombres vers la droite ;
    - reflets obtenus par symétrie de chaque objet sur sa ligne d'eau.
    """

    HORIZON = 40.0
    FUITE_X = 54.0
    blanc = "#FFFBF0"
    noir = "#1C2023"
    bois = "#8A6040"
    bois_clair = "#C99A68"
    bois_sombre = "#4A3022"
    pierre = "#D9CBAE"
    pierre_sombre = "#A08D72"

    # Graine fixe : relief, grains et ridules identiques à chaque dessin.
    alea = random.Random(243)

    def forme(depart, *segments):
        """Contour fermé : (x, y) = droite, (cx, cy, x, y) = courbe quadratique."""
        path = QPainterPath(QPointF(*depart))
        for seg in segments:
            if len(seg) == 2:
                path.lineTo(*seg)
            else:
                path.quadTo(*seg)
        path.closeSubpath()
        return path

    def poly(points):
        return forme(points[0], *points[1:])

    def degrade(p1, p2, *couleurs):
        g = QLinearGradient(QPointF(*p1), QPointF(*p2))
        for i, couleur in enumerate(couleurs):
            g.setColorAt(i / (len(couleurs) - 1), QColor(couleur))
        return g

    def remplir(path, couleur):
        brosse = QColor(couleur) if isinstance(couleur, str) else couleur
        painter.setPen(Qt.PenStyle.NoPen)
        painter.fillPath(path, brosse)

    def stylo(couleur, epaisseur):
        pen = QPen(QColor(couleur), epaisseur)
        pen.setCapStyle(Qt.PenCapStyle.RoundCap)
        pen.setJoinStyle(Qt.PenJoinStyle.RoundJoin)
        return pen

    def tracer(path, couleur, epaisseur):
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.setPen(stylo(couleur, epaisseur))
        painter.drawPath(path)
        painter.setPen(Qt.PenStyle.NoPen)

    def trait(p1, p2, couleur, epaisseur):
        painter.setPen(stylo(couleur, epaisseur))
        painter.drawLine(QPointF(*p1), QPointF(*p2))
        painter.setPen(Qt.PenStyle.NoPen)

    def courbe(p1, controle, p2, couleur, epaisseur):
        path = QPainterPath(QPointF(*p1))
        path.quadTo(*controle, *p2)
        tracer(path, couleur, epaisseur)

    def disque(x, y, rx, ry, couleur, contour=None, epaisseur=0.2):
        painter.setBrush(QColor(couleur))
        if contour is None:
            painter.setPen(Qt.PenStyle.NoPen)
        else:
            painter.setPen(stylo(contour, epaisseur))
        painter.drawEllipse(QPointF(x, y), rx, ry)
        painter.setPen(Qt.PenStyle.NoPen)

    def ombre(x, y, rx, ry, opacite=75):
        """Ombre posée au sol, décalée à l'opposé du soleil."""
        disque(x + rx * 0.45, y + ry * 0.2, rx, ry, QColor(72, 52, 45, opacite))

    def sol(X, z, hauteur=0.0):
        """Projection en perspective d'un point des marais salants."""
        return (FUITE_X + X / z, HORIZON + (60.0 - hauteur) / z)

    # 1.1 -- Ciel et large -----------------------------------------------------

    def nuage(x, y, e):
        """Cumulus d'alizé à base plate."""
        for dx, dy, r in (
            (-5.2, 0.2, 2.6),
            (-2.2, -1.6, 3.6),
            (1.6, -2.3, 3.9),
            (4.8, -0.2, 2.9),
        ):
            disque(x + dx * e, y + dy * e, r * e, r * e * 0.78, "#CFE2F0")
            disque(
                x + (dx - 0.5) * e,
                y + (dy - 0.55) * e,
                r * e * 0.84,
                r * e * 0.64,
                "#FFFDF7",
            )
        disque(x, y + 1.4 * e, 8.0 * e, 1.0 * e, "#C3D9EA")

    nuages = (
        (30, 21, 1.0),
        (54, 23, 0.7),
        (8, 27, 0.65),
        (66, 32, 0.45),
        (96, 16, 0.8),
        (40, 33.5, 0.32),
    )

    def baleine(miroir=1):
        """Caudale de baleine à bosse sondant au large."""
        painter.save()
        painter.translate(43.5, 45.4)
        painter.scale(0.9, 0.9 * miroir)
        remplir(
            forme(
                (-0.9, 0),
                (-0.6, -2.6, -1.0, -3.4),
                (-3.0, -5.8, -6.6, -5.6),
                (-4.0, -4.0, -3.6, -2.6),
                (-1.6, -3.4, 0, -2.6),
                (1.6, -3.4, 3.6, -2.6),
                (4.0, -4.0, 6.6, -5.6),
                (3.0, -5.8, 1.0, -3.4),
                (0.6, -2.6, 0.9, 0),
            ),
            "#21384B",
        )
        courbe((-6.2, -5.4), (-3.2, -5.0), (-1.0, -3.4), "#6F97AE", 0.3)
        painter.restore()

    def voilier(x, y, e, miroir=1):
        painter.save()
        painter.translate(x, y)
        painter.scale(e, e * miroir)
        remplir(poly([(0, -8.4), (0, -1.0), (-4.2, -1.2)]), blanc)
        remplir(poly([(0.6, -7.0), (3.8, -1.2), (0.6, -1.2)]), "#E4EEF2")
        remplir(forme((-4.8, -0.6), (4.8, -0.6), (3.0, 1.2), (-3.2, 1.2)), "#C8463C")
        painter.restore()

    # 1.2 -- Pointe calcaire et phare de 1852 ----------------------------------

    falaise = [(x, alea.uniform(-0.8, 0.8)) for x in range(66, 103, 3)]

    def pointe(miroir=1):
        base = 49.0

        def m(y):
            return y if miroir == 1 else 2 * base - y

        roche = poly(
            [(62, m(base))]
            + [(x, m(39.0 + dy - min(2.5, (x - 66) * 0.2))) for x, dy in falaise]
            + [(101, m(base))]
        )
        remplir(roche, degrade((0, m(36)), (0, m(base)), "#EFE0BC", "#B89C77"))
        painter.save()
        painter.setClipPath(roche, Qt.ClipOperation.IntersectClip)
        # Ravines de largeurs et de hauteurs variées, puis strates calcaires.
        for x, haut, large in (
            (68.5, 41.5, 1.8),
            (74.0, 38.5, 3.6),
            (77.5, 43.0, 1.2),
            (85.5, 39.5, 4.2),
            (91.0, 42.0, 1.6),
            (97.5, 38.0, 3.0),
        ):
            remplir(
                forme(
                    (x, m(haut)),
                    (x - large * 0.2, m((haut + base) / 2), x - large, m(base)),
                    (x + large * 0.3, m(base)),
                    (x + large * 0.6, m((haut + base) / 2), x, m(haut)),
                ),
                QColor(130, 94, 70, 105),
            )
            courbe(
                (x + 0.4, m(haut + 0.5)),
                (x + large * 0.8, m((haut + base) / 2)),
                (x + large * 0.5, m(base - 0.8)),
                "#FFF3D4",
                0.35,
            )
        for y, c in ((40.8, "#D5B98E"), (43.6, "#FAEBC8"), (46.2, "#C3A278")):
            path = QPainterPath(QPointF(62, m(y)))
            for i, (x, dy) in enumerate(falaise):
                path.lineTo(x, m(y + dy * 0.8 + (0.5 if i % 3 == 0 else -0.2)))
            tracer(path, c, 0.5)
        # Éboulis au pied, battus par le ressac.
        for x, r in ((66, 1.4), (69, 0.9), (80, 1.7), (83, 0.8), (94, 1.3)):
            disque(x, m(base - r * 0.4), r, r * 0.7, "#A88E6C")
            disque(x - r * 0.25, m(base - r * 0.7), r * 0.55, r * 0.32, "#E5D2A8")
        painter.restore()
        for x, dy in falaise:
            y = 39.0 + dy - min(2.5, (x - 66) * 0.2)
            disque(x + 1.0, m(y), 2.4, 1.2, "#4F8A55")
            disque(x + 0.3, m(y - 0.4), 1.4, 0.75, "#79AD62")

    def phare(miroir=1):
        """Phare blanc en fonte de Grand Turk, galerie et lanterne rouge."""
        x, base = 84.0, 36.0

        def m(y):
            return y if miroir == 1 else 2 * 49.0 - y

        tour = poly(
            [
                (x - 3.7, m(base)),
                (x - 2.3, m(14.5)),
                (x + 2.3, m(14.5)),
                (x + 3.7, m(base)),
            ]
        )
        remplir(
            tour, degrade((x - 3.7, 0), (x + 3.7, 0), "#FFFFFF", "#F2F1E9", "#9FB0BC")
        )
        for y in (30.0, 24.5, 19.5):
            d = 2.3 + 1.4 * (y - 14.5) / 21.5
            trait((x - d, m(y)), (x + d, m(y)), "#B9C4CB", 0.25)
            painter.fillRect(
                QRectF(x - 0.55, min(m(y - 2.4), m(y - 0.8)), 1.1, 1.6),
                QColor("#2F4A5C"),
            )
        remplir(
            forme(
                (x - 1.1, m(base)),
                (x - 1.1, m(33.2)),
                (x, m(31.8), x + 1.1, m(33.2)),
                (x + 1.1, m(base)),
            ),
            "#2F4A5C",
        )
        # Galerie et garde-corps.
        trait((x - 3.7, m(14.3)), (x + 3.7, m(14.3)), "#2C3338", 1.0)
        for i in range(8):
            gx = x - 3.5 + i
            trait((gx, m(14.0)), (gx, m(12.4)), "#2C3338", 0.22)
        trait((x - 3.6, m(12.4)), (x + 3.6, m(12.4)), "#2C3338", 0.3)
        # Lanterne vitrée, coupole et girouette.
        painter.fillRect(
            QRectF(x - 2.0, min(m(13.9), m(10.2)), 4.0, 3.7), QColor("#FCE9A0")
        )
        for dx in (-2.0, -0.7, 0.7, 2.0):
            trait((x + dx, m(13.9)), (x + dx, m(10.2)), "#2C3338", 0.28)
        remplir(
            forme(
                (x - 2.6, m(10.3)),
                (x - 2.0, m(7.4), x, m(7.0)),
                (x + 2.0, m(7.4), x + 2.6, m(10.3)),
            ),
            "#C93A34",
        )
        trait((x - 1.6, m(9.2)), (x - 0.4, m(7.8)), "#F07B68", 0.4)
        disque(x, m(6.6), 0.65, 0.65, "#2C3338")
        trait((x, m(6.4)), (x, m(4.4)), "#2C3338", 0.28)

    def filao(x, y, h):
        """Casuarina couché par les alizés."""
        courbe(
            (x, y),
            (x + h * 0.02, y - h * 0.5),
            (x + h * 0.18, y - h),
            bois_sombre,
            h * 0.08,
        )
        for i in range(9):
            t = i / 8
            cx, cy = x + h * (0.05 + 0.18 * t), y - h * (0.4 + 0.65 * t)
            for dx in (-1, 1):
                courbe(
                    (cx, cy),
                    (cx + dx * h * 0.14, cy - h * 0.03),
                    (cx + dx * h * 0.24 * (1 - t * 0.6) + h * 0.08, cy + h * 0.09),
                    "#3F7052" if dx > 0 else "#5B8F62",
                    h * 0.05,
                )

    # 1.3 -- Saliculture : moulins, tas de sel et âne --------------------------

    def moulin(x, y, e, miroir=1):
        """Éolienne en bois qui pompait la saumure vers les bassins."""
        painter.save()
        painter.translate(x, y)
        painter.scale(e, e * miroir)
        moyeu = (0.0, -58.0)
        for px, py, c in (
            (-6.0, -5.0, bois_sombre),
            (7.0, -4.0, bois_sombre),
            (-13.0, 0.0, bois),
            (13.0, 1.0, bois),
        ):
            trait((px, py), (px * 0.16, -54), c, 2.2)
        for niveau, demi in ((-14.0, 10.5), (-28.0, 7.8), (-42.0, 5.0)):
            trait((-demi, niveau), (demi, niveau + 0.8), bois, 1.3)
        for a, b in (
            ((-10.5, -14), (7.8, -28)),
            ((10.5, -13), (-7.8, -28)),
            ((-7.8, -28), (5.0, -42)),
            ((7.8, -27), (-5.0, -42)),
        ):
            trait(a, b, bois_clair, 0.8)
        # Gouvernail, puis roue à pales.
        trait(moyeu, (17, -59), bois_sombre, 1.3)
        remplir(poly([(14, -59), (23, -65), (22, -53)]), "#B8513D")
        for i in range(10):
            a = math.radians(36 * i + 9)
            a1, a2 = a - 0.19, a + 0.19
            remplir(
                poly(
                    [
                        (moyeu[0] + 4 * math.cos(a), moyeu[1] + 4 * math.sin(a)),
                        (moyeu[0] + 16 * math.cos(a1), moyeu[1] + 16 * math.sin(a1)),
                        (moyeu[0] + 16 * math.cos(a2), moyeu[1] + 16 * math.sin(a2)),
                    ]
                ),
                "#E9DCC0" if math.cos(a) + math.sin(a) < 0 else "#B7A689",
            )
            trait(
                moyeu,
                (moyeu[0] + 16.5 * math.cos(a), moyeu[1] + 16.5 * math.sin(a)),
                bois_sombre,
                0.6,
            )
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.setPen(stylo(bois, 0.9))
        painter.drawEllipse(QPointF(*moyeu), 11.5, 11.5)
        painter.setPen(Qt.PenStyle.NoPen)
        disque(*moyeu, 2.4, 2.4, bois_sombre)
        painter.restore()

    def tas_de_sel(x, y, e, miroir=1):
        painter.save()
        painter.translate(x, y)
        painter.scale(e, e * miroir)
        remplir(
            forme(
                (-18, 0),
                (-7, -10, -2, -22),
                (0, -25, 2, -22),
                (7, -10, 18, 0),
                (0, 4, -18, 0),
            ),
            degrade((-18, 0), (18, 0), "#FFFFFF", "#F6F1EC", "#B9BCD2"),
        )
        for px, py in ((-8, -4), (-3, -12), (4, -7), (8, -2), (-12, -1), (1, -17)):
            trait((px, py), (px + 2.5, py + 1.8), "#FFFFFF", 0.9)
        courbe((0, -24), (3, -10), (9, 1.6), "#C6C9DB", 1.2)
        painter.restore()

    def ane(x, y, e, miroir=1):
        """Âne sauvage de Grand Turk, héritier des salines."""
        gris, gris_sombre, clair = "#8D7B70", "#5E4F49", "#E8DCCB"
        painter.save()
        painter.translate(x, y)
        painter.scale(e, e * miroir)
        for hx, sx, c in (
            (-3.0, -3.8, gris_sombre),
            (8.0, 8.8, gris_sombre),
            (-4.8, -5.0, gris),
            (6.0, 6.2, gris),
        ):
            trait((hx, -9.0), (sx, -4.4), c, 2.0)
            trait((sx, -4.4), (sx, -0.6), c, 1.35)
            trait((sx, -0.5), (sx, 0.2), noir, 1.8)
        courbe((9.6, -12.4), (12.4, -10), (11.6, -5.6), gris_sombre, 0.8)
        disque(11.6, -5.0, 0.9, 1.5, noir)
        remplir(
            forme(
                (-7.0, -12.0),
                (-3.0, -15.4, 3.0, -14.0),
                (10.6, -15.0, 10.4, -10.0),
                (9.4, -6.4, 3.0, -7.0),
                (-6.0, -6.4, -7.0, -12.0),
            ),
            gris,
        )
        courbe((-4.0, -7.6), (1.0, -5.6), (6.0, -7.8), clair, 1.7)
        remplir(
            forme(
                (-6.8, -11.0),
                (-9.0, -17.0, -11.4, -19.4),
                (-8.0, -20.6),
                (-4.6, -16.0, -2.6, -14.2),
            ),
            gris,
        )
        courbe((-8.0, -20.2), (-5.0, -16.8), (-2.6, -14.6), noir, 0.9)
        courbe((-3.4, -14.4), (-3.0, -11.6), (-3.8, -9.6), gris_sombre, 0.8)
        for dx, angle in ((-10.0, -16), (-8.0, 14)):
            painter.save()
            painter.translate(dx, -20.0)
            painter.rotate(angle)
            disque(0, -2.8, 1.05, 3.2, gris)
            disque(0, -2.8, 0.45, 2.2, "#D8B8A8")
            disque(0, -5.6, 0.5, 0.6, noir)
            painter.restore()
        remplir(
            forme(
                (-11.6, -19.8),
                (-9.0, -20.6, -8.6, -17.6),
                (-10.8, -14.4, -13.0, -12.8),
                (-16.0, -12.6, -15.2, -15.2),
            ),
            gris,
        )
        disque(-13.9, -13.9, 2.1, 1.65, clair)
        disque(-14.8, -14.0, 0.35, 0.45, noir)
        disque(-10.8, -17.6, 0.75, 0.75, noir, contour=clair, epaisseur=0.3)
        painter.restore()

    # 1.4 -- Oiseaux et flore --------------------------------------------------

    def flamant(x, y, e, sens=1, tete_basse=False, miroir=1):
        painter.save()
        painter.translate(x, y)
        painter.scale(e * sens, e * miroir)
        rose, vif, clair = "#FA8E92", "#E4526A", "#FFC0B8"
        trait((-0.6, -5.8), (-1.0, -2.8), vif, 0.38)
        trait((-1.0, -2.8), (-0.5, 0), vif, 0.38)
        trait((0.8, -5.8), (2.0, -4.1), vif, 0.38)
        trait((2.0, -4.1), (0.4, -3.1), vif, 0.38)
        remplir(
            forme(
                (-3.0, -6.4),
                (-2.2, -8.8, 0.6, -8.4),
                (3.0, -8.0, 2.4, -6.2),
                (0.4, -4.8, -3.0, -6.4),
                (-4.8, -5.4),
            ),
            rose,
        )
        remplir(
            forme((-2.4, -7.4), (0.2, -8.2, 2.0, -6.8), (-0.6, -5.4, -4.4, -5.4)), vif
        )
        courbe((-2.0, -8.0), (0, -8.8), (2.0, -7.8), clair, 0.45)
        trait((-4.0, -5.7), (-4.9, -5.3), noir, 0.5)
        cou = QPainterPath(QPointF(1.8, -7.3))
        if tete_basse:
            cou.cubicTo(5.6, -9.2, 5.6, -4.0, 4.4, -1.7)
            tete, bec = (4.4, -1.5), (3.4, 0.2)
        else:
            cou.cubicTo(5.8, -8.0, 0.8, -11.0, 3.0, -12.8)
            tete, bec = (3.4, -12.8), (5.3, -11.1)
        tracer(cou, rose, 0.85)
        disque(*tete, 0.95, 0.8, rose)
        trait(tete, bec, "#FBE8D2", 0.7)
        trait(((tete[0] + bec[0]) / 2, (tete[1] + bec[1]) / 2 - 0.1), bec, noir, 0.55)
        disque(tete[0] + 0.1, tete[1] - 0.25, 0.2, 0.2, "#FFF2A0")
        painter.restore()

    def pelican(x, y, e, miroir=1):
        """Pélican brun posé, long bec replié sur la poitrine."""
        painter.save()
        painter.translate(x, y)
        painter.scale(e, e * miroir)
        brun, brun_clair = "#6D5A4D", "#9C8977"
        for dx in (-1.0, 2.0):
            trait((dx, -2.6), (dx - 0.3, 0), "#3A3B3D", 0.9)
            trait((dx - 1.6, 0.1), (dx + 0.6, 0.1), "#3A3B3D", 0.7)
        remplir(
            forme(
                (-4.6, -6.0),
                (-3.0, -10.8, 2.0, -9.0),
                (6.0, -6.8, 10.0, -0.8),
                (6.0, -2.6),
                (2.0, -1.2, -2.0, -2.4),
                (-4.8, -3.4, -4.6, -6.0),
            ),
            degrade((-4, -9), (6, -2), brun_clair, brun, "#43362F"),
        )
        for dx, dy in ((0, 0), (1.6, 0.9), (3.2, 1.8), (-0.6, 1.8)):
            courbe(
                (-1.6 + dx, -7.4 + dy),
                (1.0 + dx, -6.4 + dy),
                (3.0 + dx, -4.2 + dy),
                "#BCAB98",
                0.35,
            )
        cou = QPainterPath(QPointF(-2.8, -6.6))
        cou.cubicTo(-0.6, -10.8, 0.2, -12.0, -2.4, -14.4)
        tracer(cou, "#5A3526", 3.0)
        courbe((-3.6, -7.0), (-1.8, -10.6), (-3.6, -13.0), "#F4EEDC", 0.9)
        disque(-3.0, -14.6, 2.0, 1.75, "#F6F1DF")
        disque(-2.6, -15.7, 1.5, 0.8, "#E9C85A")
        remplir(
            forme((-4.4, -15.2), (-7.4, -12.0, -8.6, -5.6), (-6.6, -7.4, -3.8, -13.2)),
            "#8C8A80",
        )
        courbe((-4.4, -15.2), (-8.0, -11.6), (-8.6, -5.6), "#D9CDB2", 0.8)
        disque(-3.7, -14.9, 0.42, 0.42, noir)
        painter.restore()

    def sisal(x, y, e):
        """Rosette de sisal aux feuilles en glaive."""
        for i, angle in enumerate((-165, -148, -128, -108, -90, -72, -50, -30, -14)):
            a = math.radians(angle)
            long = e * (8.5 + 2.0 * (i % 3))
            bout = (x + long * math.cos(a), y + long * math.sin(a))
            nx, ny = -math.sin(a) * 0.9 * e, math.cos(a) * 0.9 * e
            remplir(
                poly([(x - nx, y - ny), bout, (x + nx, y + ny)]),
                ("#3F7A5B", "#5E9A6A", "#82B176")[i % 3],
            )
            trait((x, y), bout, "#B9D39A", 0.2 * e)
            trait(
                (bout[0] - math.cos(a) * e, bout[1] - math.sin(a) * e),
                bout,
                "#5A3A28",
                0.35 * e,
            )

    def cactus(x, y, r):
        """Cactus « tête de Turc » : globe côtelé coiffé d'un fez rouge."""
        ombre(x, y, r * 1.05, r * 0.26, 110)
        cy = y - r * 0.82
        globe = QPainterPath()
        globe.addEllipse(QPointF(x, cy), r, r * 0.9)
        g = QRadialGradient(
            QPointF(x, cy), r * 1.15, QPointF(x - r * 0.45, cy - r * 0.4)
        )
        g.setColorAt(0.0, QColor("#A8D377"))
        g.setColorAt(0.55, QColor("#4F9250"))
        g.setColorAt(1.0, QColor("#1F4F39"))
        remplir(globe, g)
        # Côtes méridiennes et bouquets d'épines.
        sommet, pied = (x, cy - r * 0.86), (x, cy + r * 0.9)
        for k in (-1.22, -0.88, -0.45, 0.0, 0.45, 0.88, 1.22):
            cote = QPainterPath(QPointF(*sommet))
            cote.cubicTo(
                x + k * r * 0.95, cy - r * 0.72, x + k * r * 0.95, cy + r * 0.72, *pied
            )
            tracer(cote, "#2D6440", r * 0.075)
            tracer(cote.translated(-r * 0.05, 0), "#C3E294", r * 0.025)
            for i in range(1, 6):
                p = cote.pointAtPercent(i / 6)
                for angle in (-160, -110, -40, 10, 70, 140):
                    a = math.radians(angle)
                    trait(
                        (p.x(), p.y()),
                        (
                            p.x() + r * 0.14 * math.cos(a),
                            p.y() + r * 0.14 * math.sin(a),
                        ),
                        "#F7E3B0",
                        r * 0.018,
                    )
                disque(p.x(), p.y(), r * 0.035, r * 0.035, "#B4793F")
        # Céphalium : cylindre laineux rouge et petites fleurs roses.
        haut, large = cy - r * 1.42, r * 0.42
        base = cy - r * 0.72
        fez = forme(
            (x - large, base),
            (x - large * 0.96, haut),
            (x, haut - r * 0.2, x + large * 0.96, haut),
            (x + large, base),
            (x, base + r * 0.22, x - large, base),
        )
        remplir(
            fez,
            degrade((x - large, 0), (x + large, 0), "#F2764A", "#D43C2E", "#8E2025"),
        )
        for j in range(6):
            yy = base - (base - haut) * j / 6
            for i in range(9):
                xx = x - large * 0.86 + i * large * 0.215
                trait(
                    (xx, yy),
                    (xx + r * 0.02, yy - r * 0.07),
                    "#FFC9A0" if (i + j) % 3 else "#F9EAD8",
                    r * 0.022,
                )
        disque(x, haut - r * 0.03, large * 0.94, r * 0.11, "#F4E0CB")
        for dx in (-0.55, 0.05, 0.6):
            for i in range(5):
                a = math.radians(72 * i)
                disque(
                    x + dx * large + r * 0.055 * math.cos(a),
                    haut - r * 0.1 + r * 0.045 * math.sin(a),
                    r * 0.045,
                    r * 0.038,
                    "#FF6FA8",
                )
            disque(x + dx * large, haut - r * 0.1, r * 0.022, r * 0.022, "#FFE480")

    # 1.5 -- Lambi et langouste ------------------------------------------------

    def lambi(x, y):
        """Lambi (Aliger gigas) : spire noueuse et large pavillon rose."""
        ombre(x + 0.5, y + 6.0, 13.0, 2.0, 105)
        painter.save()
        painter.translate(x, y)
        nacre = degrade((-10, -8), (12, 8), "#FFF0D2", "#EBC190", "#B47C55")
        # Dernier tour et spire.
        corps = forme(
            (-15.0, -3.5),
            (-11.0, -7.0, -8.0, -7.4),
            (-3.0, -11.4, 3.0, -8.6),
            (11.0, -7.4, 13.6, 0.0),
            (15.0, 4.6, 11.0, 6.0),
            (2.0, 8.6, -6.0, 4.0),
            (-12.0, 1.0, -15.0, -3.5),
        )
        remplir(corps, nacre)
        tracer(corps, "#8E5B3C", 0.35)
        for p1, c, p2 in (
            ((-12.6, -5.6), (-10.6, -2.6), (-10.8, 0.6)),
            ((-9.4, -7.2), (-6.4, -2.6), (-7.0, 2.6)),
            ((-4.6, -9.4), (0.4, -4.0), (-2.4, 5.2)),
        ):
            courbe(p1, c, p2, "#9A6240", 0.55)
            courbe(
                (p1[0] + 0.6, p1[1]),
                (c[0] + 0.6, c[1]),
                (p2[0] + 0.6, p2[1]),
                "#FFF3DA",
                0.35,
            )
        # Nodules de l'épaule.
        for nx, ny, s in (
            (-12.0, -6.2, 0.7),
            (-9.0, -7.6, 1.0),
            (-5.6, -9.4, 1.3),
            (-1.4, -10.2, 1.7),
            (3.4, -9.2, 2.0),
            (8.2, -7.0, 1.7),
        ):
            remplir(
                forme(
                    (nx - s, ny + s * 0.8),
                    (nx - s * 0.3, ny - s * 1.5, nx + s * 0.2, ny - s * 1.3),
                    (nx + s * 0.9, ny + s),
                    (nx, ny + s * 1.2, nx - s, ny + s * 0.8),
                ),
                "#F3D4A6",
            )
            trait(
                (nx + s * 0.25, ny - s), (nx + s * 0.85, ny + s * 0.8), "#A86D47", 0.3
            )
        # Pavillon évasé, brillant, et ouverture plus sombre.
        pavillon = forme(
            (-7.0, 0.4),
            (-2.0, -7.6, 6.0, -6.0),
            (13.0, -5.0, 12.4, 2.2),
            (12.0, 9.0, 4.0, 8.2),
            (-3.0, 7.6, -11.6, 3.6),
            (-9.0, 2.6, -7.0, 0.4),
        )
        g = QRadialGradient(QPointF(2.0, 2.2), 11.0)
        g.setColorAt(0.0, QColor("#C8435E"))
        g.setColorAt(0.35, QColor("#F2708A"))
        g.setColorAt(0.75, QColor("#FFB2AC"))
        g.setColorAt(1.0, QColor("#FFE0C8"))
        remplir(pavillon, g)
        tracer(pavillon, "#FFF3E2", 0.75)
        remplir(
            forme(
                (-9.6, 3.2),
                (-3.0, 0.4, 4.0, -1.8),
                (8.4, -1.2, 7.0, 1.6),
                (1.0, 3.4, -9.6, 3.2),
            ),
            "#9E2F4C",
        )
        courbe((-6.0, 2.8), (0.0, 1.4), (6.4, -0.6), "#FFC8C0", 0.45)
        courbe((-2.0, -4.8), (5.0, -5.8), (10.4, -0.6), "#FFFFFF", 0.55)
        painter.restore()

    def langouste(x, y):
        """Langouste blanche des Caraïbes, sans pinces, aux longues antennes."""
        rouge, rouge_sombre, creme = "#C8572F", "#7F2F22", "#F6D9A0"
        painter.save()
        painter.translate(x, y)
        for s in (-1, 1):
            courbe((-6.2, s * 0.7), (-9.0, s * 8.0), (3.0, s * 5.8 - 0.6), rouge, 0.55)
            courbe(
                (-6.4, s * 0.4), (-9.6, s * 1.6), (-10.6, s * 3.4), rouge_sombre, 0.3
            )
            for i in range(5):
                bx = -3.8 + i * 1.5
                trait((bx, s * 1.4), (bx - 0.6, s * 3.4), rouge, 0.6)
                trait((bx - 0.6, s * 3.4), (bx + 0.5, s * 4.8), rouge_sombre, 0.4)
        # Queue en éventail, abdomen annelé puis carapace.
        for angle in (-42, -20, 0, 20, 42):
            a = math.radians(angle)
            disque(7.4 + 2.0 * math.cos(a), 2.2 * math.sin(a), 1.45, 0.85, rouge)
            trait((7.4, 0), (7.4 + 3.0 * math.cos(a), 3.0 * math.sin(a)), creme, 0.18)
        for i in range(5, -1, -1):
            px, demi = 1.0 + i * 1.15, 2.05 - i * 0.17
            disque(
                px,
                0,
                1.15,
                demi,
                rouge if i % 2 else "#B5482B",
                contour=rouge_sombre,
                epaisseur=0.22,
            )
            for s in (-1, 1):
                disque(px + 0.2, s * demi * 0.55, 0.3, 0.3, creme)
        disque(-2.4, 0, 3.9, 2.35, rouge, contour=rouge_sombre, epaisseur=0.3)
        trait((-5.8, 0), (1.0, 0), rouge_sombre, 0.25)
        for px, py in ((-4.4, -1.0), (-3.0, 1.2), (-1.4, -1.3), (-0.2, 0.9)):
            disque(px, py, 0.34, 0.34, creme)
        for s in (-1, 1):
            trait((-5.6, s * 0.9), (-6.6, s * 1.6), creme, 0.35)
            disque(-5.5, s * 1.35, 0.48, 0.48, noir)
        painter.restore()

    # 1.6 -- Bassins et digues -------------------------------------------------

    profondeurs = (1.2, 1.64, 2.25, 3.15, 4.5, 6.4)
    bassins = []
    for i, (z1, z2) in enumerate(zip(profondeurs, profondeurs[1:])):
        for j in range(-9, 8):
            X1, X2 = j * 46 + 12, (j + 1) * 46 + 12
            pres, loin = z1 * 1.035, z2 * 0.968
            points = [
                sol(X1 + 2.6, pres),
                sol(X2 - 2.6, pres),
                sol(X2 - 2.6, loin),
                sol(X1 + 2.6, loin),
            ]
            if max(p[0] for p in points) < 0 or min(p[0] for p in points) > 100:
                continue
            bassins.append((X1 + 2.6, X2 - 2.6, loin, points, (i + j) % 4, i))

    eaux = QPainterPath()
    for *_, points, _teinte, _rang in bassins:
        eaux.addPath(poly(points))

    # 1.7 -- Drapeaux ----------------------------------------------------------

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

    def releve(couleur, contours, k):
        """Contours relevés sur le drapeau officiel, pour une hauteur de 100."""
        p = QPainterPath()
        p.setFillRule(Qt.FillRule.WindingFill)
        for contour in contours.split(" / "):
            points = [[float(v) * k for v in xy.split(",")] for xy in contour.split()]
            p.moveTo(*points[0])
            for point in points[1:]:
                p.lineTo(*point)
            p.closeSubpath()
        painter.fillPath(p, QColor(couleur))

    def union_jack(l, h, bleu="#012169", rouge="#C8102E"):
        """Drapeau britannique dans le rectangle (0, 0, l, h)."""

        def barre(x1, y1, x2, y2, couleur, epaisseur):
            p = QPainterPath(QPointF(x1, y1))
            p.lineTo(x2, y2)
            plat, droit = Qt.PenCapStyle.FlatCap, Qt.PenStyle.SolidLine
            painter.strokePath(p, QPen(QColor(couleur), epaisseur, droit, plat))

        painter.save()
        painter.setClipRect(QRectF(0, 0, l, h), Qt.ClipOperation.IntersectClip)
        painter.fillRect(QRectF(0, 0, l, h), QColor(bleu))
        for y1, y2 in ((0, h), (h, 0)):
            barre(0, y1, l, y2, "#FFFFFF", h * 0.2)
        triangles = QPainterPath()
        for a, b in (
            ((0, 0), (0, h / 2)),
            ((l / 2, 0), (l, 0)),
            ((l, h), (l, h / 2)),
            ((l / 2, h), (0, h)),
        ):
            triangles.moveTo(l / 2, h / 2)
            triangles.lineTo(*a)
            triangles.lineTo(*b)
            triangles.closeSubpath()
        painter.save()
        painter.setClipPath(triangles, Qt.ClipOperation.IntersectClip)
        for y1, y2 in ((0, h), (h, 0)):
            barre(0, y1, l, y2, rouge, h * 0.133)
        painter.restore()
        for couleur, e in (("#FFFFFF", h / 3), (rouge, h / 5)):
            barre(l / 2, 0, l / 2, h, couleur, e)
            barre(0, h / 2, l, h / 2, couleur, e)
        painter.restore()

    def turques_et_caiques(l, h):
        """Pavillon bleu : écu à la conque, à la langouste et au cactus."""
        conque = (
            "137.6,31.7 140.8,34.4 140.3,35.8 141.9,35.7 141.6,38 142.3,33.5 "
            "143.1,32.5 144.1,33.2 146.5,37.3 147.1,41.3 144.8,45.3 143.3,45.7 "
            "141.7,42.2 143.4,45.9 142,46.3 139.7,43.4 136.1,41.2 135.5,40.2 "
            "137.7,37.3 135.5,37.2 138.8,35.9 137.5,35.8 138.3,34.9 137.1,35 "
            "138.1,34.4 136.8,34.4 137.8,33.8 137,33.8"
        )
        langouste = (
            "155.9,33.5 158.2,35.1 158.2,37.9 157.4,38 158.2,38 158.2,42 157.6,42.1 "
            "158.2,44.7 157.6,44.8 158.3,48.3 159,44.8 158.4,42.2 159.1,42.1 "
            "158.4,42 158.7,34.3 160.6,33.5 162.7,35.5 166.2,35.3 162.7,35.5 "
            "163,49.2 161.8,34.7 159.9,36.2 162.1,35.8 160.5,37.6 162.3,37.4 "
            "162.2,38.1 160.5,38 160.7,39.5 162.3,39.5 160.7,40 159.3,45.5 161,47.7 "
            "158.9,49 155.6,47.9 157.5,45.5 155.9,40.1 154.3,39.5 155.9,38.9 "
            "154.2,37.5 155.9,38 156.2,37 154.4,36.1 156.6,36.3 155.2,34.5 "
            "157.1,35.8 156.1,34.1 157.8,35.5 157.1,34.1 155.9,34 154.1,36.1 "
            "154.3,46.9 153.6,49.3 153.8,35.9"
        )
        cactus = (
            "146.8,50.7 149.9,51.9 153.1,50.7 155.3,54.5 156.9,62.2 156.2,63.5 "
            "151.7,65.2 150.1,64.8 150,64 149.8,64.8 147.8,65.1 143.4,63.1 143.9,57"
        )
        k = h / 100
        bandeau(0, 0, l, h, "#002868")
        union_jack(l / 2, h / 2, "#002868", "#CE1126")
        for couleur, d in (("#FFFFFF", 0), ("#FCD116", 1.6)):
            ecu = QPainterPath(QPointF((131.8 + d) * k, (28.8 + d) * k))
            ecu.lineTo((168.0 - d) * k, (28.8 + d) * k)
            ecu.lineTo((168.0 - d) * k, 46 * k)
            ecu.quadTo((167.6 - d) * k, 62 * k, 149.9 * k, (71.4 - d) * k)
            ecu.quadTo((132.2 + d) * k, 62 * k, (131.8 + d) * k, 46 * k)
            ecu.closeSubpath()
            painter.fillPath(ecu, QColor(couleur))
        releve("#FF9EA8", conque, k)
        releve("#9C540A", langouste, k)
        releve("#009E49", cactus, k)
        bandeau(147.0 * k, 45.4 * k, 5.8 * k, 5.4 * k, "#CE1126")

    painter.save()

    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        # 1.7.1 -- Ciel des alizés ---------------------------------------------
        painter.fillRect(
            QRectF(0, 0, 100, HORIZON + 1),
            degrade((0, 0), (0, HORIZON), "#2386D6", "#6CBDEA", "#D9F3F2"),
        )
        halo = QRadialGradient(QPointF(58, 9), 16)
        halo.setColorAt(0.0, QColor(255, 248, 190, 245))
        halo.setColorAt(1.0, QColor(255, 248, 190, 0))
        painter.setBrush(halo)
        painter.drawEllipse(QPointF(58, 9), 16, 16)
        disque(58, 9, 4.2, 4.2, "#FFF4A8")
        for x, y, e in nuages:
            nuage(x, y, e)

        # 1.7.2 -- Lagon turquoise, récif et baleine ---------------------------
        painter.fillRect(
            QRectF(0, HORIZON, 100, 12),
            degrade((0, HORIZON), (0, 50), "#1667A6", "#0FA5BE", "#62E0CF", "#BFF4DC"),
        )
        for i in range(60):
            x, y = alea.uniform(0, 98), alea.uniform(40.6, 48.6)
            trait(
                (x, y),
                (x + 0.6 + (y - 40) * 0.3, y),
                QColor(230, 255, 250, 150),
                0.14 + (y - 40) * 0.018,
            )
        for x in range(1, 66, 4):
            y = 43.0 + 0.4 * math.sin(x)
            courbe((x, y), (x + 1.4, y - 0.7), (x + 3.0, y), "#FFFFFF", 0.35)
        painter.save()
        painter.setOpacity(0.32)
        baleine(-1)
        voilier(56.0, 43.0, 0.55, -1)
        phare(-1)
        pointe(-1)
        painter.restore()
        baleine()
        for dx, r in ((-3.4, 1.1), (-1.0, 0.7), (1.6, 0.9), (3.6, 0.6)):
            disque(43.5 + dx, 45.5, r, r * 0.4, "#FFFFFF")
        voilier(56.0, 43.0, 0.55)
        pointe()
        filao(94.5, 37.0, 13.0)
        filao(70.5, 39.2, 7.0)
        phare()
        trait((63, 49.2), (101, 49.2), "#FFFFFF", 0.55)

        # 1.7.3 -- Terre blonde et bassins de saumure --------------------------
        remplir(
            forme(
                (-1, 49.4),
                (25, 48.2, 55, 49.6),
                (80, 50.6, 101, 49.4),
                (101, 101),
                (-1, 101),
            ),
            degrade((0, 49), (0, 100), "#F6E3B8", "#E2C48F", "#C9A26F"),
        )
        for _ in range(320):
            x, y = alea.uniform(0, 100), alea.uniform(50, 90)
            r = 0.1 + (y - 49) * 0.006
            disque(x, y, r, r * 0.6, alea.choice(("#FFF4D6", "#B99B70", "#A8B98A")))

        teintes = (
            ("#F2A9A8", "#C96F86"),
            ("#BFE8E2", "#5CAAB0"),
            ("#F7C3B0", "#D98A86"),
            ("#CFE9F0", "#7BB3C9"),
        )
        for *_, points, teinte, _rang in bassins:
            clair, fonce = teintes[teinte]
            remplir(
                poly(points),
                degrade((0, points[2][1]), (0, points[0][1]), clair, fonce),
            )

        # 1.7.4 -- Reflets dans la saumure -------------------------------------
        objets_salins = [
            (sol(-95, 4.5)[1], lambda m: moulin(*sol(-95, 4.5), 1 / 4.5, m)),
            (sol(-36, 3.15)[1], lambda m: tas_de_sel(*sol(-36, 3.15), 0.34, m)),
            (sol(12, 3.15)[1], lambda m: tas_de_sel(*sol(12, 3.15), 0.40, m)),
            (sol(52, 3.15)[1], lambda m: tas_de_sel(*sol(52, 3.15), 0.30, m)),
            (63.0, lambda m: flamant(25.5, 63.0, 0.62, -1, False, m)),
            (64.0, lambda m: flamant(31.5, 64.0, 0.66, 1, True, m)),
            (sol(-88, 2.25)[1], lambda m: moulin(*sol(-88, 2.25), 1 / 2.25, m)),
            (sol(70, 2.25)[1], lambda m: tas_de_sel(*sol(70, 2.25), 0.42, m)),
            (sol(35, 1.64)[1], lambda m: ane(*sol(35, 1.64), 0.95, m)),
            (80.6, lambda m: flamant(44.0, 80.6, 1.15, 1, False, m)),
            (82.6, lambda m: flamant(54.0, 82.6, 1.2, -1, True, m)),
            (84.5, lambda m: flamant(36.0, 84.5, 1.3, 1, True, m)),
        ]

        painter.save()
        painter.setClipPath(eaux, Qt.ClipOperation.IntersectClip)
        # Le ciel et ses nuages, symétriques par rapport à l'horizon.
        painter.save()
        painter.setOpacity(0.55)
        painter.translate(0, 2 * HORIZON)
        painter.scale(1, -1)
        for x, y, e in nuages:
            nuage(x, y, e)
        painter.restore()
        for y_eau, dessin in objets_salins:
            painter.save()
            painter.setOpacity(0.46)
            # Les fonctions reçoivent miroir = -1 : symétrie sur leur pied.
            dessin(-1)
            painter.restore()
        for i in range(150):
            x, y = alea.uniform(0, 98), alea.uniform(50.5, 88)
            k = (y - HORIZON) / 48
            trait(
                (x, y),
                (x + 0.8 + 3.4 * k * alea.random(), y),
                QColor(255, 255, 255, 120 if i % 2 else 70),
                0.1 + 0.2 * k,
            )
        painter.restore()

        # Paroi intérieure du fond de chaque bassin, puis croûtes de sel.
        for X1, X2, loin, points, _teinte, rang in bassins:
            mur = poly(
                [sol(X1, loin), sol(X2, loin), sol(X2, loin, -3.2), sol(X1, loin, -3.2)]
            )
            remplir(mur, pierre_sombre)
            a, b = sol(X1, loin, -1.6), sol(X2, loin, -1.6)
            trait(a, b, "#7E6C56", 0.5 / loin)
            for k in range(1, 8):
                X = X1 + (X2 - X1) * k / 8
                trait(sol(X, loin), sol(X, loin, -1.6), "#C9B89A", 0.55 / loin)
            trait(sol(X1, loin), sol(X2, loin), pierre, 1.1 / loin)
            trait(sol(X1, loin, -3.4), sol(X2, loin, -3.4), "#FFFFFF", 0.9 / loin)
            tracer(poly(points), QColor(255, 255, 255, 170), 0.55 / (1 + rang * 0.5))

        # 1.7.5 -- Objets des salines, du plus lointain au plus proche ---------
        for X, z, rx in (
            (-95, 4.5, 3.0),
            (-36, 3.15, 6.5),
            (12, 3.15, 7.5),
            (52, 3.15, 5.8),
            (-88, 2.25, 6.0),
            (70, 2.25, 7.8),
            (35, 1.64, 8.5),
        ):
            ombre(*sol(X, z), rx, rx * 0.16, 65)
        for _, dessin in sorted(objets_salins, key=lambda o: o[0]):
            dessin(1)

        # Poteau du pélican et sisals.
        ombre(92.0, 86.0, 7.0, 1.5, 100)
        remplir(
            poly([(89.6, 86.5), (90.2, 68.0), (94.0, 68.0), (94.8, 86.5)]),
            degrade((89.6, 0), (94.8, 0), bois_clair, bois, bois_sombre),
        )
        disque(92.1, 68.0, 1.95, 0.7, "#DDB787", contour=bois_sombre)
        for y in (72.0, 73.3, 74.6):
            courbe((89.9, y), (92.2, y + 1.0), (94.3, y), "#EAD9A8", 0.6)
        pelican(92.4, 67.8, 1.05)
        sisal(97.5, 87.0, 1.1)
        sisal(86.0, 86.0, 0.75)

        # 1.7.6 -- Platier calcaire et flaque de marée -------------------------
        platier = forme(
            (-1, 87.5),
            (8, 85.0, 17, 87.6),
            (26, 89.6, 34, 87.4),
            (46, 86.0, 58, 88.6),
            (70, 90.4, 80, 87.0),
            (90, 85.0, 101, 87.4),
            (101, 101),
            (-1, 101),
        )
        remplir(platier, degrade((0, 85), (0, 100), "#EBDDBB", "#C3AB84", "#9E8768"))
        painter.save()
        painter.setClipPath(platier, Qt.ClipOperation.IntersectClip)
        for _ in range(90):
            x, y = alea.uniform(0, 100), alea.uniform(87, 100)
            r = alea.uniform(0.3, 1.1)
            disque(x + 0.25, y + 0.2, r, r * 0.55, "#FFF2D2")
            disque(x, y, r * 0.85, r * 0.45, "#8F775B")
        painter.restore()

        flaque = forme(
            (34.0, 93.0),
            (38.0, 87.6, 49.0, 89.4),
            (60.0, 88.0, 65.0, 92.6),
            (70.0, 98.0, 58.0, 99.4),
            (48.0, 101.0, 40.0, 98.6),
            (31.0, 97.0, 34.0, 93.0),
        )
        remplir(flaque, degrade((0, 88), (0, 100), "#8FDCD6", "#2D97A6"))
        painter.save()
        painter.setClipPath(flaque, Qt.ClipOperation.IntersectClip)
        # Fond sableux, ombre portée de la langouste, puis l'animal immergé.
        for x, y in ((38, 96), (45, 99), (58, 97), (63, 94), (40, 91)):
            disque(x, y, 2.6, 0.9, "#6DA89C")
        disque(52.6, 96.2, 10.0, 2.8, QColor(20, 66, 82, 100))
        langouste(50.5, 94.2)
        painter.fillRect(QRectF(30, 86, 40, 16), QColor(90, 210, 205, 45))
        for x, y in ((37, 92), (43, 98), (56, 91), (60, 96), (47, 90.5)):
            courbe(
                (x, y),
                (x + 3, y - 1.2),
                (x + 6, y + 0.3),
                QColor(235, 255, 250, 170),
                0.28,
            )
        painter.restore()
        tracer(flaque, "#7C664C", 0.8)
        courbe((35.0, 92.6), (40.0, 88.4), (49.0, 89.9), "#E8FFF8", 0.4)

        # 1.7.7 -- Premier plan : cactus, lambi --------------------------------
        cactus(28.0, 96.0, 5.4)
        cactus(13.0, 95.0, 9.2)
        cactus(3.0, 100.0, 4.2)
        lambi(79.0, 92.0)

        # 1.7.8 -- Drapeaux ----------------------------------------------------
        encadrer(3, 3, 20.8, 10.4, turques_et_caiques)
        encadrer(26.4, 3, 20.8, 10.4, union_jack)
    finally:
        painter.restore()
