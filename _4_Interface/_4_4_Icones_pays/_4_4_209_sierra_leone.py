################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.209 – Sierra Leone                                                             #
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


def draw_sierra_leone_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    Dessine la Sierra Leone dans une zone locale de 100 x 100.

    Une plage de la péninsule de Freetown : les montagnes boisées (la « Serra
    Lyoa » des navigateurs portugais) descendent jusqu'à l'eau turquoise, les
    maisons colorées s'étagent sur la colline, des pirogues peintes reposent sur
    le sable et un grand fromager évoque le Cotton Tree de Freetown.

    La construction est entièrement vectorielle. Les textures et les menus
    détails s'adaptent à la taille de l'icône.
    """

    densite = max(0.25, min(1.0, taille / 380))

    HORIZON = 62.0

    # 1.1 -- Outils géométriques et colorimétriques ----------------------------

    def poly(*points):
        path = QPainterPath(QPointF(*points[0]))
        for p in points[1:]:
            path.lineTo(*p)
        path.closeSubpath()
        return path

    def rect(x, y, largeur, hauteur):
        return poly(
            (x, y), (x + largeur, y), (x + largeur, y + hauteur), (x, y + hauteur)
        )

    def courbe(depart, *segments):
        path = QPainterPath(QPointF(*depart))
        for segment in segments:
            path.cubicTo(*segment)
        path.closeSubpath()
        return path

    def rgba(couleur, alpha=255):
        q = QColor(couleur)
        q.setAlpha(alpha)
        return q

    def degrade(y1, y2, *couleurs):
        g = QLinearGradient(0, y1, 0, y2)
        for i, couleur in enumerate(couleurs):
            g.setColorAt(i / (len(couleurs) - 1), QColor(couleur))
        return g

    def remplir(path, couleur):
        brosse = QBrush(QColor(couleur) if isinstance(couleur, str) else couleur)
        painter.fillPath(path, brosse)

    def trait(path, couleur, epaisseur):
        pen = QPen(QColor(couleur), epaisseur)
        pen.setCapStyle(Qt.PenCapStyle.RoundCap)
        pen.setJoinStyle(Qt.PenJoinStyle.RoundJoin)
        painter.strokePath(path, pen)

    def ligne(x1, y1, x2, y2, couleur, epaisseur):
        path = QPainterPath(QPointF(x1, y1))
        path.lineTo(x2, y2)
        trait(path, couleur, epaisseur)

    def arc(x1, y1, cx, cy, x2, y2, couleur, epaisseur):
        path = QPainterPath(QPointF(x1, y1))
        path.quadTo(QPointF(cx, cy), QPointF(x2, y2))
        trait(path, couleur, epaisseur)

    def ovale(x, y, rx, ry, couleur):
        path = QPainterPath()
        path.addEllipse(QPointF(x, y), rx, ry)
        remplir(path, couleur)

    def halo(x, y, rx, ry, couleur):
        painter.save()
        painter.translate(x, y)
        painter.scale(rx / 10, ry / 10)
        g = QRadialGradient(QPointF(0, 0), 10)
        g.setColorAt(0, couleur)
        g.setColorAt(1, rgba(couleur, 0))
        ovale(0, 0, 10, 10, g)
        painter.restore()

    def feuillage(x, y, rx, ry, graine, teintes, nombre=40):
        alea = random.Random(graine)
        ovale(x, y, rx, ry, teintes[0])
        for _ in range(int(nombre * densite) + 8):
            a, d = alea.uniform(0, math.tau), math.sqrt(alea.random())
            ovale(
                x + math.cos(a) * rx * d,
                y + math.sin(a) * ry * d,
                alea.uniform(0.35, 0.95),
                alea.uniform(0.25, 0.6),
                alea.choice(teintes[1:]),
            )

    # 1.2 -- Ciel tropical -----------------------------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, HORIZON),
            degrade(0, HORIZON, "#1668B0", "#3E97CF", "#8CCBE4", "#D8EEE4", "#FFE7B8"),
        )
        halo(77, 16, 28, 22, rgba("#FFF0B8", 180))
        ovale(77, 16, 5.2, 5.2, "#FFF6D2")
        # Cumulus à base plate.
        for x, y, e in ((43, 22, 1.0), (92, 30, 0.8), (6, 34, 0.7), (60, 34, 0.55)):
            nuage = QPainterPath()
            nuage.setFillRule(Qt.FillRule.WindingFill)
            for dx, dy, r in (
                (-7, 0, 3.0),
                (-3, -2, 4.4),
                (2.5, -2.8, 5.0),
                (7, -0.5, 3.6),
            ):
                nuage.addEllipse(QPointF(x + dx * e, y + dy * e), r * e, r * e)
            painter.save()
            painter.setClipRect(
                QRectF(0, 0, 100, y + 1.5 * e), Qt.ClipOperation.IntersectClip
            )
            remplir(
                nuage, degrade(y - 8 * e, y + 1.5 * e, "#FFFFFF", "#F4F6F2", "#BFD6E4")
            )
            painter.restore()
        for x, y, e in ((33, 14, 1.0), (38, 17, 0.8), (29, 19, 0.65), (62, 12, 0.6)):
            arc(x - 2 * e, y, x - e, y - 1.6 * e, x, y, "#FFFFFF", 0.45 * e)
            arc(x, y, x + e, y - 1.6 * e, x + 2 * e, y, "#FFFFFF", 0.45 * e)

    # 1.3 -- Montagnes de la péninsule ----------------------------------------

    def chaine(points, graine, teintes, brume, nombre):
        """Massif boisé : la canopée reste à l'intérieur de la silhouette."""
        path = QPainterPath(QPointF(*points[0]))
        for (x1, y1), (x2, y2) in zip(points, points[1:]):
            path.cubicTo((x1 + x2) / 2, y1, (x1 + x2) / 2, y2, x2, y2)
        path.lineTo(102, HORIZON + 1)
        path.lineTo(-2, HORIZON + 1)
        path.closeSubpath()
        haut = min(y for _, y in points)
        remplir(path, degrade(haut, HORIZON, teintes[0], teintes[1]))
        alea = random.Random(graine)
        painter.save()
        painter.setClipPath(path, Qt.ClipOperation.IntersectClip)
        for _ in range(int(nombre * densite) + 30):
            x, y = alea.uniform(-2, 102), alea.uniform(haut, HORIZON)
            r = alea.uniform(0.5, 1.3)
            ovale(x, y, r, r * 0.8, rgba(teintes[1], 190))
            ovale(x - 0.2, y - 0.3, r * 0.65, r * 0.45, rgba(teintes[2], 170))
        painter.restore()
        remplir(
            rect(-2, HORIZON - 7, 104, 8),
            degrade(HORIZON - 7, HORIZON + 1, rgba(brume, 0), rgba(brume, 190)),
        )

    def montagnes():
        chaine(
            (
                (-2, 50),
                (14, 36),
                (27, 45),
                (44, 31),
                (60, 46),
                (74, 38),
                (88, 47),
                (102, 40),
            ),
            2090,
            ("#6F9FB0", "#5C8C9C", "#86B2B8"),
            "#E4F1E8",
            160,
        )
        chaine(
            ((-2, 45), (10, 50), (30, 41), (47, 54), (63, 45), (80, 55), (102, 46)),
            2091,
            ("#3E7F6A", "#2F6A59", "#62997A"),
            "#D6EBDD",
            260,
        )
        chaine(
            ((-2, 56), (16, 52), (34, 60), (52, 61), (70, 54), (86, 47), (102, 50)),
            2092,
            ("#2F6B3F", "#1F5234", "#5C9444"),
            "#BFE0C8",
            330,
        )

    def maisons():
        """Quartiers de Freetown étagés sur la colline de droite."""
        alea = random.Random(2093)
        for rang, (y, x1, x2) in enumerate(
            ((54.5, 82, 101), (58, 74, 101), (61.6, 66, 101))
        ):
            x = x1 + rang * 0.7
            while x < x2:
                l, h = alea.uniform(2.6, 3.8), alea.uniform(2.0, 2.8)
                remplir(
                    rect(x, y - h, l, h + 0.6),
                    alea.choice(
                        (
                            "#F4E4C1",
                            "#F2B45A",
                            "#E98A72",
                            "#8EC7D2",
                            "#FFFFFF",
                            "#C9D77A",
                        )
                    ),
                )
                remplir(
                    poly(
                        (x - 0.4, y - h),
                        (x + l * 0.5, y - h - 1.5),
                        (x + l + 0.4, y - h),
                    ),
                    alea.choice(("#B5452F", "#8E3B33", "#77808A", "#2F6F8F")),
                )
                for fx in (0.22, 0.65):
                    remplir(rect(x + l * fx, y - h + 0.6, 0.5, 0.7), "#2B4550")
                x += l + alea.uniform(0.4, 1.0)

    # 1.4 -- Baie et plage -----------------------------------------------------

    def rivage(x):
        """Limite entre l'eau et le sable."""
        return 77.0 + 3.0 * math.sin((x + 8) / 17.0)

    def mer():
        remplir(
            rect(-2, HORIZON, 104, 30),
            degrade(HORIZON, 82, "#14708F", "#1E98A8", "#4CC6BC", "#B4ECD6"),
        )
        alea = random.Random(2094)
        for _ in range(int(200 * densite) + 30):
            y = alea.uniform(HORIZON + 0.6, 78)
            x = alea.uniform(-2, 100)
            l = alea.uniform(0.5, 1.2) + (y - HORIZON) * 0.12
            ligne(
                x,
                y,
                x + l,
                y,
                rgba(
                    alea.choice(("#E9FFF8", "#BFF2E4", "#0F5D7C")),
                    alea.randint(70, 200),
                ),
                0.24,
            )

    def plage():
        points = [(x, rivage(x)) for x in range(-2, 103, 2)]
        sable = poly(*points, (102, 102), (-2, 102))
        remplir(sable, degrade(74, 101, "#FFF0CC", "#F2D59C", "#D7AC72"))
        # Écume : deux vagues parallèles au rivage.
        for decalage, epaisseur, alpha in ((0.0, 0.8, 255), (-2.2, 0.4, 170)):
            vague = QPainterPath(QPointF(-2, rivage(-2) + decalage))
            for x, y in points:
                vague.lineTo(x, y + decalage)
            trait(vague, rgba("#FFFFFF", alpha), epaisseur)
        alea = random.Random(2095)
        for _ in range(int(380 * densite) + 40):
            x = alea.uniform(0, 100)
            y = alea.uniform(rivage(x) + 1.2, 101)
            ovale(
                x,
                y,
                0.16,
                0.12,
                rgba(alea.choice(("#A97F52", "#FFFFFF", "#C79C66")), 190),
            )

    def pirogue(x, sol, e, bande, liseret):
        """Pirogue peinte posée sur le sable : la quille touche y = sol."""
        painter.save()
        painter.translate(x, sol)
        painter.scale(e, e)
        ovale(0.5, 0.1, 13.5, 1.1, rgba("#8A6438", 110))
        coque = courbe(
            (-15, -6.4),
            (-11, -1.4, -8, 0, -4, 0),
            (-1, 0, 2, 0, 5, 0),
            (10, 0, 13, -2.4, 15.5, -7.2),
            (9, -4.4, 3, -3.8, -2, -3.9),
            (-7, -4.0, -11, -4.8, -15, -6.4),
        )
        remplir(coque, "#F4EBDD")
        painter.save()
        painter.setClipPath(coque, Qt.ClipOperation.IntersectClip)
        remplir(rect(-16, -3.3, 33, 1.5), bande)
        remplir(rect(-16, -1.8, 33, 2.0), "#7A3E2C")
        for k in range(9):
            cx = -10 + k * 2.6
            remplir(
                poly((cx - 0.8, -2.55), (cx, -3.2), (cx + 0.8, -2.55), (cx, -1.9)),
                liseret,
            )
        painter.restore()
        arc(-15, -6.4, -2, -1.6, 15.5, -7.2, liseret, 0.7)
        trait(coque, "#4A2A24", 0.25)
        for bx in (-6, 1, 8):
            ligne(bx, -4.0, bx + 1.6, -4.2, "#6A4030", 0.6)
        painter.restore()

    # 1.5 -- Végétation --------------------------------------------------------

    def palmier(x, pied, dx, hauteur, graine):
        cx, cy = x + dx, pied - hauteur
        ovale(x, pied, 2.4, 0.6, rgba("#6E4E2C", 120))
        arc(x, pied, x + dx * 0.05, pied - hauteur * 0.6, cx, cy, "#6E4A34", 1.5)
        for k in range(1, 11):
            t = k / 11
            px = (1 - t) ** 2 * x + 2 * (1 - t) * t * (x + dx * 0.05) + t**2 * cx
            py = (
                (1 - t) ** 2 * pied
                + 2 * (1 - t) * t * (pied - hauteur * 0.6)
                + t**2 * cy
            )
            ligne(px - 0.7, py, px + 0.7, py - 0.3, "#C99766", 0.28)
        alea = random.Random(graine)
        for fx, fy in (
            (-11, 3),
            (-9, -3),
            (-4, -6.5),
            (3, -7),
            (9, -3.5),
            (11, 3),
            (-5, 4),
            (6, 4.5),
        ):
            bx, by = cx + fx, cy + fy + alea.uniform(-0.6, 0.6)
            mx, my = cx + fx * 0.5, cy + fy - 6.0
            arc(cx, cy, mx, my, bx, by, "#1D5B33", 0.55)
            for k in range(1, 12):
                t = k / 12
                px = (1 - t) ** 2 * cx + 2 * (1 - t) * t * mx + t**2 * bx
                py = (1 - t) ** 2 * cy + 2 * (1 - t) * t * my + t**2 * by
                for s in (-1, 1):
                    ligne(
                        px,
                        py,
                        px + s * 0.8 + fx * 0.08,
                        py + 2.6 * (1 - t * 0.5),
                        "#2C7A3C" if s < 0 else "#5CA044",
                        0.34,
                    )
        for ox in (-1.0, 0.2, 1.2):
            ovale(cx + ox, cy + 1.2, 0.8, 0.95, "#8A5A2A")

    def fromager():
        x, pied = 15.0, 90.0
        ovale(x + 1, pied + 0.3, 14, 1.6, rgba("#6E4E2C", 120))
        branches = ((-12, 46), (-6, 38), (3, 36), (12, 41), (18, 50))
        for bx, by in branches:
            arc(x, 58, x + bx * 0.25, by + 4, x + bx, by, "#6D5A4C", 1.8)
        # Tronc et contreforts, typiques du fromager.
        tronc = courbe(
            (x - 11, pied),
            (x - 5, pied - 3, x - 2.6, pied - 10, x - 2.8, 62),
            (x - 3, 56, x + 3, 56, x + 2.8, 62),
            (x + 2.6, pied - 10, x + 5, pied - 3, x + 11, pied),
            (x + 6, pied - 1.4, x + 3, pied - 1, x + 2, pied + 0.6),
            (x, pied - 1.4, x - 4, pied - 1.4, x - 11, pied),
        )
        remplir(tronc, degrade(56, pied, "#8C7666", "#76604F", "#574437"))
        for dx, fin in ((-1.8, -8.5), (-0.4, -2.5), (1.0, 2.0), (2.0, 7.5)):
            arc(
                x + dx,
                61,
                x + dx,
                pied - 7,
                x + fin,
                pied - 0.6,
                "#B7A08A" if dx < 0 else "#43332A",
                0.45,
            )
        teintes = ("#1F4A2A", "#2E6434", "#4C853A", "#86AA43")
        for i, (dx, y, rx, ry) in enumerate(
            (
                (-12, 45, 9, 4.6),
                (17, 49, 8, 4.0),
                (-6, 36.5, 10, 5.4),
                (11, 39.5, 11, 5.4),
                (2, 32.5, 10, 5.0),
                (1, 43, 9, 4.2),
            )
        ):
            feuillage(x + dx, y, rx, ry, 2096 + i, teintes, 90)

    # 1.6 -- Détails de la plage -----------------------------------------------

    def panier(x, y):
        ovale(x, y + 0.2, 4.4, 0.8, rgba("#8A6438", 110))
        for dx, angle in ((-1.8, -0.5), (0.2, -0.9), (1.8, -0.3)):
            painter.save()
            painter.translate(x + dx, y - 3.6)
            painter.rotate(math.degrees(angle))
            ovale(0, 0, 2.0, 0.7, "#AFC3CC")
            remplir(poly((1.6, 0), (2.9, -0.8), (2.9, 0.8)), "#7F98A6")
            ovale(-1.2, -0.15, 0.17, 0.17, "#15222A")
            painter.restore()
        corbeille = poly(
            (x - 3.8, y - 3.4), (x + 3.8, y - 3.4), (x + 2.7, y), (x - 2.7, y)
        )
        remplir(corbeille, degrade(y - 3.4, y, "#C9924E", "#8E5C2E"))
        for k in range(1, 4):
            ligne(
                x - 3.6 + k * 0.25,
                y - 3.4 + k * 0.85,
                x + 3.6 - k * 0.25,
                y - 3.4 + k * 0.85,
                "#6E4422",
                0.22,
            )
        ligne(x - 3.9, y - 3.4, x + 3.9, y - 3.4, "#E2B26E", 0.6)

    def coquillages():
        for x, y, couleur in (
            (31, 97, "#F6B8A0"),
            (57, 98, "#FFFFFF"),
            (72, 95, "#F2D0B0"),
        ):
            remplir(
                courbe((x - 1.4, y), (x - 1.6, y - 2.2, x + 1.6, y - 2.2, x + 1.4, y)),
                couleur,
            )
            for k in (-0.9, 0, 0.9):
                ligne(x, y, x + k, y - 1.4, "#B07A5E", 0.18)
        # Crabe fantôme.
        x, y = 66.0, 98.0
        for s in (-1, 1):
            for k in range(3):
                arc(
                    x + s * 1.1,
                    y - 0.3 + k * 0.3,
                    x + s * 2.6,
                    y - 1.4 + k * 0.6,
                    x + s * 2.9,
                    y + k * 0.7,
                    "#C9603C",
                    0.3,
                )
            arc(
                x + s * 0.8,
                y - 0.8,
                x + s * 2.2,
                y - 2.0,
                x + s * 1.7,
                y - 2.5,
                "#C9603C",
                0.45,
            )
            ovale(x + s * 0.5, y - 1.4, 0.25, 0.25, "#1B1418")
        ovale(x, y - 0.3, 1.5, 0.95, "#E5784C")

    # 1.7 -- Drapeau sierra-léonais --------------------------------------------

    def drapeau():
        painter.save()
        painter.translate(4, 4)
        ombre = QPainterPath()
        ombre.addRoundedRect(QRectF(0.8, 1.0, 22.5, 15.4), 1.45, 1.45)
        remplir(ombre, rgba("#0E2A45", 110))
        fond = QPainterPath()
        fond.addRoundedRect(QRectF(0, 0, 22.5, 15.4), 1.35, 1.35)
        painter.save()
        painter.setClipPath(fond, Qt.ClipOperation.IntersectClip)
        for i, couleur in enumerate(("#1EB53A", "#FFFFFF", "#0072C6")):
            painter.fillRect(
                QRectF(0, i * 15.4 / 3, 22.5, 15.4 / 3 + 0.05), QColor(couleur)
            )
        painter.restore()
        trait(fond, "#F7F0E3", 0.8)
        trait(fond, "#BDA77F", 0.25)
        ligne(1.2, 15.9, 21.3, 15.9, "#D1B77F", 0.42)
        painter.restore()

    # 1.8 -- Composition générale ----------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        montagnes()
        maisons()
        mer()
        plage()
        palmier(97, 88, -6, 45, 2100)
        fromager()
        pirogue(46, 88.0, 0.82, "#1EB53A", "#F6C453")
        pirogue(75, 93.0, 0.95, "#0072C6", "#E2483D")
        panier(45, 95.5)
        coquillages()
        drapeau()
    finally:
        painter.restore()
