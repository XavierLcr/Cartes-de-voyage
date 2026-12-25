################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.175 – Pakistan                                                             #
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


def draw_pakistan_icon(painter: QPainter, centre: QPointF, taille: float):
    """
    Dessine le Pakistan dans une zone locale de 100 x 100.

    La vallée de la Hunza au printemps : les aiguilles de Passu, l'Ultar Sar
    enneigé et le Ladyfinger ; le fort de Baltit sur son éperon ; les cultures
    en terrasses, les peupliers et les abricotiers en fleurs ; au bord de la
    rivière, un camion décoré roule sur la route du Karakoram.

    La neige et les ombres sont découpées dans la silhouette des sommets, et les
    arbres sont plantés sur les courbes mêmes des terrasses. Les textures et les
    menus détails s'adaptent à la taille de l'icône.
    """

    densite = max(0.25, min(1.0, taille / 380))

    ROUTE = 93.5  # ligne sur laquelle roulent les roues du camion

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

    # 1.2 -- Ciel d'altitude ---------------------------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 66),
            degrade(0, 66, "#1D56A0", "#3F86C6", "#84B9DC", "#C9E2E8", "#F6E6C8"),
        )
        halo(68, 10, 24, 18, rgba("#FFF2C4", 170))
        ovale(68, 10, 4.2, 4.2, "#FFF8DC")
        alea = random.Random(1750)
        for x, y, l in ((-6, 27, 30), (30, 9, 26), (74, 21, 34), (44, 17, 20)):
            for k in range(3):
                xx = x + alea.uniform(-3, 4)
                arc(
                    xx,
                    y + k * 1.0,
                    xx + l * 0.5,
                    y - 1.6 + k * 1.0,
                    xx + l * (0.85 - k * 0.15),
                    y + k * 1.1,
                    rgba("#FFFFFF", 125 - k * 32),
                    0.8 - k * 0.18,
                )

    # 1.3 -- Sommets du Karakoram ----------------------------------------------

    def massif(crete, faces, neige, roche, graine, stries):
        """
        crete : silhouette du massif. faces : versants à l'ombre.
        neige : calottes. Faces et neige sont découpées dans la silhouette.
        """
        path = poly(*crete, (crete[-1][0], 68), (crete[0][0], 68))
        haut = min(y for _, y in crete)
        remplir(path, degrade(haut, 66, *roche))
        painter.save()
        painter.setClipPath(path, Qt.ClipOperation.IntersectClip)
        for calotte in neige:
            remplir(poly(*calotte), degrade(haut, 58, "#FFFFFF", "#F1F6FA", "#CFE0EC"))
        for face in faces:
            remplir(poly(*face), rgba("#2D4F7A", 105))
        alea = random.Random(graine)
        for _ in range(int(stries * densite) + 25):
            x = alea.uniform(crete[0][0], crete[-1][0])
            y = alea.uniform(haut, 66)
            l = alea.uniform(1.0, 4.0)
            pente = alea.choice((-0.8, 0.8))
            ligne(
                x,
                y,
                x + l * pente * 0.5,
                y + l,
                rgba(
                    alea.choice(("#FFFFFF", "#FFFFFF", "#33486A", "#7F9BBF")),
                    alea.randint(80, 190),
                ),
                alea.uniform(0.16, 0.4),
            )
        painter.restore()
        for (x1, y1), (x2, y2) in zip(crete, crete[1:]):
            ligne(x1, y1, x2, y2, rgba("#FFFFFF", 150), 0.2)

    def sommets():
        # Ultar Sar : grand massif central, entièrement englacé en altitude.
        massif(
            (
                (14, 62),
                (22, 47),
                (27, 44),
                (33, 31),
                (38, 28),
                (44, 19),
                (49, 24),
                (53, 22),
                (60, 33),
                (66, 37),
                (72, 50),
                (82, 62),
            ),
            (
                (
                    (44, 19),
                    (49, 24),
                    (53, 22),
                    (60, 33),
                    (66, 37),
                    (72, 50),
                    (64, 52),
                    (58, 40),
                    (53, 39),
                    (47, 27),
                ),
                ((33, 31), (38, 28), (35, 39), (37, 46), (30, 45)),
            ),
            (
                (
                    (20, 50),
                    (27, 44),
                    (33, 31),
                    (38, 28),
                    (44, 19),
                    (49, 24),
                    (53, 22),
                    (60, 33),
                    (66, 37),
                    (70, 46),
                    (64, 43),
                    (62, 50),
                    (57, 40),
                    (53, 47),
                    (48, 38),
                    (44, 48),
                    (40, 39),
                    (35, 50),
                    (31, 43),
                    (27, 54),
                ),
            ),
            ("#7F97B8", "#586C8E", "#4C5A73"),
            1751,
            210,
        )
        # Ladyfinger (Bublimotin) : aiguille de granit, trop raide pour la neige.
        massif(
            (
                (63, 62),
                (71, 45),
                (75, 41),
                (78, 30),
                (79.4, 17),
                (80.3, 15.5),
                (81.4, 22),
                (83, 34),
                (86, 39),
                (90, 36),
                (95, 45),
                (104, 55),
            ),
            (
                ((80.3, 15.5), (81.4, 22), (83, 34), (86, 39), (83, 52), (81, 36)),
                ((90, 36), (95, 45), (104, 55), (96, 58), (92, 46)),
            ),
            (
                ((70, 47), (75, 41), (76.5, 36), (77.6, 46), (74, 44), (71, 53)),
                (
                    (83, 36),
                    (86, 39),
                    (90, 36),
                    (95, 45),
                    (91, 43),
                    (89, 49),
                    (86, 42),
                    (84, 46),
                ),
                ((95, 45), (104, 55), (99, 54), (97, 50)),
            ),
            ("#A8968C", "#75686E", "#565065"),
            1752,
            110,
        )
        # Cônes de Passu : flèches dentelées serrées les unes contre les autres.
        massif(
            (
                (-3, 50),
                (1, 40),
                (3, 43),
                (6, 31),
                (8, 38),
                (10, 34),
                (12, 41),
                (15, 29),
                (17, 37),
                (19, 35),
                (22, 46),
                (25, 42),
                (31, 55),
                (38, 63),
            ),
            (
                ((6, 31), (8, 38), (10, 34), (12, 41), (11, 56), (7, 42)),
                (
                    (15, 29),
                    (17, 37),
                    (19, 35),
                    (22, 46),
                    (25, 42),
                    (31, 55),
                    (22, 58),
                    (17, 44),
                ),
            ),
            (
                ((3, 43), (6, 31), (7, 39), (5.6, 37), (4.5, 46)),
                ((13, 37), (15, 29), (16, 38), (14.6, 36), (13.4, 44)),
                ((23, 45), (25, 42), (28, 49), (25.5, 47)),
            ),
            ("#97867F", "#6C6272", "#4F5268"),
            1753,
            130,
        )
        # Brume bleutée qui sépare les sommets du fond de vallée.
        remplir(
            rect(-2, 48, 104, 18),
            degrade(48, 66, rgba("#D6E8EE", 0), rgba("#D6E8EE", 205)),
        )

    # 1.4 -- Versants, terrasses et village -----------------------------------

    def terrasse(k, x):
        """Bord supérieur de la terrasse k (0 = la plus haute)."""
        return 63.0 + k * 4.4 + 2.2 * math.sin(x / (13.0 + k) + k * 1.9)

    def peuplier(x, pied, h):
        ligne(x, pied, x, pied - h * 0.2, "#4A3626", 0.4)
        remplir(
            courbe(
                (x, pied - h * 0.1),
                (
                    x - h * 0.2,
                    pied - h * 0.3,
                    x - h * 0.11,
                    pied - h * 0.8,
                    x,
                    pied - h,
                ),
                (
                    x + h * 0.11,
                    pied - h * 0.8,
                    x + h * 0.2,
                    pied - h * 0.3,
                    x,
                    pied - h * 0.1,
                ),
            ),
            degrade(pied - h, pied, "#C7D45C", "#5F8E3C", "#3C6A36"),
        )
        for k in range(1, 5):
            y = pied - h * (0.15 + k * 0.15)
            arc(
                x - h * 0.08,
                y - h * 0.07,
                x,
                y + h * 0.02,
                x + h * 0.08,
                y - h * 0.07,
                rgba("#2F5530", 120),
                0.2,
            )

    def abricotier(x, pied, r, graine):
        arc(
            x, pied, x - r * 0.2, pied - r * 0.7, x, pied - r * 1.1, "#5A3A30", r * 0.22
        )
        alea = random.Random(graine)
        cy = pied - r * 1.55
        ovale(x, cy, r, r * 0.78, "#E9A9BC")
        for _ in range(int(16 * r * densite) + 10):
            a, d = alea.uniform(0, math.tau), math.sqrt(alea.random())
            ovale(
                x + math.cos(a) * r * 1.08 * d,
                cy + math.sin(a) * r * 0.85 * d,
                r * 0.17,
                r * 0.15,
                alea.choice(("#FFF6F4", "#FFE1E8", "#F7C3D2", "#D9849F")),
            )

    def maison(x, pied, l, h):
        remplir(rect(x, pied - h, l, h), "#D8C3A0")
        remplir(rect(x + l * 0.68, pied - h, l * 0.32, h), "#B49C7E")
        remplir(rect(x - 0.3, pied - h - 0.55, l + 0.6, 0.65), "#6E5238")
        for fx in (0.18, 0.44):
            remplir(rect(x + l * fx, pied - h * 0.72, l * 0.14, h * 0.32), "#4A3428")

    def vallee(premiere, derniere):
        """Terrasses de rang premiere (inclus) à derniere (exclu)."""
        teintes = (
            ("#8FAF4E", "#6E9440"),
            ("#B9C25A", "#8C9C44"),
            ("#7FA64A", "#5C8440"),
            ("#C9B665", "#9C8E4E"),
            ("#8CAE55", "#688A42"),
            ("#A8B452", "#7C8E3E"),
            ("#76994A", "#53753C"),
        )
        for k in range(premiere, derniere):
            clair, fonce = teintes[k]
            alea = random.Random(1754 + k * 31)
            bord = [(x, terrasse(k, x)) for x in range(-2, 103, 2)]
            remplir(
                poly(*bord, (102, 96), (-2, 96)),
                degrade(terrasse(k, 50) - 2, terrasse(k, 50) + 7, clair, fonce),
            )
            mur = QPainterPath(QPointF(*bord[0]))
            for p in bord[1:]:
                mur.lineTo(*p)
            painter.save()
            painter.translate(0, 0.65)
            trait(mur, "#8A7A68", 1.1)
            painter.restore()
            trait(mur, "#D5E078", 0.45)
            # Pierres du mur de soutènement et sillons.
            for i in range(int(52 * densite) + 8):
                x = (i + alea.random() * 0.5) * 102 / (int(52 * densite) + 8)
                y = terrasse(k, x)
                ligne(x, y + 0.3, x + 0.2, y + 1.1, rgba("#4E4238", 170), 0.18)
                if alea.random() < 0.7:
                    ligne(
                        x,
                        y + 2.4,
                        x + 1.0,
                        terrasse(k, x + 1.0) + 2.4,
                        rgba("#3F6030", 120),
                        0.2,
                    )
            # Peupliers, abricotiers et maisons plantés sur la terrasse.
            if k in (1, 2, 4):
                for x in {
                    1: (4, 6.4, 33, 35.2, 37.6, 91),
                    2: (16, 46, 48.4, 96, 98.2),
                    4: (2, 4.3, 6.8, 94, 96.5),
                }[k]:
                    peuplier(x, terrasse(k, x) + 0.4, alea.uniform(7.0, 9.5) + k * 0.4)
            if k in (1, 3):
                for x in {1: (13, 18.5, 27), 3: (25, 52, 58)}[k]:
                    maison(x, terrasse(k, x + 2) + 1.2, 4.4, 3.0)
            if k in (0, 2, 3, 5):
                for x in {
                    0: (7, 24, 40),
                    2: (8, 24.5, 36, 56),
                    3: (13, 40, 46, 93),
                    5: (6, 20, 34, 90),
                }[k]:
                    abricotier(
                        x, terrasse(k, x) + 0.6, 1.6 + k * 0.3, 1760 + int(x) + k
                    )

    # 1.5 -- Fort de Baltit ----------------------------------------------------

    def fort():
        # Éperon rocheux : son sommet plat est exactement la base du fort.
        base = 57.0
        eperon = poly(
            (56, 85),
            (59, 77),
            (61.5, 75),
            (61, 70),
            (64, 66.5),
            (63.8, 62),
            (66, base),
            (89, base),
            (90.5, 61),
            (93.5, 63),
            (92.8, 68),
            (96.5, 72),
            (96, 76),
            (100, 85),
        )
        remplir(eperon, degrade(base, 82, "#C0A884", "#93806A", "#6C6452"))
        painter.save()
        painter.setClipPath(eperon, Qt.ClipOperation.IntersectClip)
        alea = random.Random(1755)
        for _ in range(int(120 * densite) + 30):
            x, y = alea.uniform(56, 100), alea.uniform(base, 84)
            l = alea.uniform(1.0, 4.5)
            ligne(
                x,
                y,
                x + alea.uniform(-0.8, 0.8),
                y + l,
                rgba(alea.choice(("#4E463C", "#E3CFA8")), alea.randint(80, 170)),
                alea.uniform(0.2, 0.5),
            )
        painter.restore()
        for x, y, r in (
            (64.5, 66.5, 1.6),
            (92.5, 68.5, 1.8),
            (61.5, 75.0, 2.0),
            (95.5, 75.5, 1.5),
        ):
            for _ in range(int(30 * densite) + 8):
                ovale(
                    x + alea.uniform(-r, r),
                    y + alea.uniform(-r * 0.4, r * 0.4),
                    0.45,
                    0.35,
                    alea.choice(("#4F6B3A", "#6E8842", "#8FA04E")),
                )

        # Soubassement de pierre et de poutres, puis deux étages blanchis.
        soubassement = poly((66, base), (67, base - 4), (88, base - 4), (89, base))
        remplir(soubassement, "#A88C6C")
        for y in (base - 2.7, base - 1.35):
            ligne(66.4, y, 88.6, y, "#5F4634", 0.35)
        for x, largeur, haut in ((67.5, 8.0, 43.5), (75.5, 12.0, 41.0)):
            remplir(
                rect(x, haut, largeur, base - 4 - haut),
                degrade(haut, base - 4, "#FFF8E8", "#E8DCC4"),
            )
            remplir(rect(x - 0.4, haut - 0.8, largeur + 0.8, 0.9), "#7A5438")
            for k in range(int(largeur) + 1):
                ligne(x + k, haut - 0.8, x + k, haut + 0.5, "#5A3A26", 0.22)
        ligne(75.5, 41, 75.5, base - 4, rgba("#8A7458", 180), 0.3)
        # Petites fenêtres à linteau de bois.
        for x in (69.0, 72.4):
            for y in (45.6, 49.6):
                remplir(rect(x, y, 1.3, 1.8), "#3E2A20")
                ligne(x - 0.3, y - 0.2, x + 1.6, y - 0.2, "#8A5C38", 0.4)
        # Grande baie en encorbellement, à claustras sculptés.
        remplir(rect(77.0, 43.4, 9.0, 4.8), "#8A5632")
        remplir(rect(76.6, 42.8, 9.8, 0.8), "#5A3622")
        remplir(rect(76.6, 48.0, 9.8, 0.8), "#5A3622")
        for k in range(4):
            x = 77.5 + k * 2.1
            remplir(rect(x, 44.1, 1.55, 3.4), "#35221A")
            ligne(x + 0.78, 44.1, x + 0.78, 47.5, "#B8844E", 0.2)
            ligne(x, 45.8, x + 1.55, 45.8, "#B8844E", 0.2)
        for x in (77.6, 81.5, 85.4):
            ligne(x, 48.8, x + 0.0, 50.0, "#5A3622", 0.6)
        for x in (78.4, 81.0, 83.6):
            remplir(rect(x, 50.4, 1.1, 1.6), "#3E2A20")
        # Lanterneau et épi doré, centrés sur l'aile droite.
        remplir(rect(79.5, 37.6, 4.0, 2.7), "#F4E9D0")
        remplir(rect(78.9, 36.9, 5.2, 0.8), "#7A5438")
        for x in (80.2, 82.0):
            remplir(rect(x, 38.4, 0.8, 1.2), "#3E2A20")
        ligne(81.5, 36.9, 81.5, 34.6, "#D9A441", 0.35)
        ovale(81.5, 34.6, 0.55, 0.55, "#F2C14E")

    # 1.6 -- Rivière, route et camion décoré ----------------------------------

    def riviere():
        eau = courbe(
            (-2, 83),
            (10, 81, 24, 86, 40, 89),
            (58, 92, 80, 88, 102, 90),
            (102, 94, 102, 96, 102, 96),
            (60, 96, 30, 96, -2, 96),
        )
        remplir(eau, degrade(82, 94, "#9AD6D2", "#4FA9B4", "#2F7F92"))
        painter.save()
        painter.setClipPath(eau, Qt.ClipOperation.IntersectClip)
        alea = random.Random(1756)
        for _ in range(int(130 * densite) + 25):
            x, y = alea.uniform(-4, 100), alea.uniform(83, 92)
            l = alea.uniform(1.0, 4.0)
            arc(
                x,
                y,
                x + l / 2,
                y - 0.4,
                x + l,
                y + 0.3,
                rgba(
                    alea.choice(("#E9FFFB", "#C7EDE8", "#1F6276")),
                    alea.randint(80, 200),
                ),
                0.25,
            )
        painter.restore()

    def route():
        remplir(rect(-2, 90.6, 104, 6.0), degrade(90.6, 96.6, "#6E6A6C", "#45434A"))
        ligne(-2, 90.6, 102, 90.6, "#D9CDB4", 0.5)
        for k in range(12):
            ligne(-1 + k * 9.0, 95.3, 3.5 + k * 9.0, 95.3, "#F4E7C0", 0.45)
        remplir(rect(-2, 96.6, 104, 5), degrade(96.6, 101, "#A79276", "#6E5E4C"))
        alea = random.Random(1757)
        for _ in range(int(150 * densite) + 30):
            ovale(
                alea.uniform(-1, 101),
                alea.uniform(97.2, 100.6),
                alea.uniform(0.2, 0.8),
                0.35,
                alea.choice(("#D2C0A0", "#85735C", "#5C4E40")),
            )
        # Bornes de parapet peintes, à intervalles réguliers.
        for k in range(14):
            x = 2 + k * 7.6
            remplir(rect(x, 89.0, 1.6, 1.8), "#F4EBDD")
            remplir(rect(x, 89.0, 1.6, 0.6), "#C8342F")

    def motif(x, y, l, h):
        """Panneau de « truck art » : cadre, losange et fleur centrale."""
        remplir(rect(x, y, l, h), "#F2C14E")
        remplir(rect(x + 0.25, y + 0.25, l - 0.5, h - 0.5), "#1F6F8B")
        cx, cy = x + l / 2, y + h / 2
        remplir(
            poly((cx, y + 0.4), (x + l - 0.4, cy), (cx, y + h - 0.4), (x + 0.4, cy)),
            "#D7352F",
        )
        for k in range(6):
            a = math.tau * k / 6
            ovale(cx + 0.6 * math.cos(a), cy + 0.6 * math.sin(a), 0.33, 0.33, "#FFF4DC")
        ovale(cx, cy, 0.35, 0.35, "#1F9A5A")

    def camion(x):
        """Camion décoré tourné vers la gauche ; y = 0 est la route."""
        painter.save()
        painter.translate(x, ROUTE)
        ovale(13, 0.2, 15, 0.8, rgba("#1A171C", 130))
        remplir(rect(0.8, -3.4, 25.2, 1.2), "#3A2A2C")
        # Caisse haute, panneaux peints et frises.
        remplir(rect(8.2, -12.4, 18.0, 9.2), "#C8342F")
        for k in range(3):
            motif(9.0 + k * 5.65, -10.6, 5.1, 5.4)
        for y, couleur in ((-12.4, "#1F9A5A"), (-4.6, "#1F9A5A")):
            remplir(rect(8.2, y, 18.0, 1.4), couleur)
            for k in range(12):
                xx = 8.4 + k * 1.5
                remplir(
                    poly((xx, y + 1.2), (xx + 0.55, y + 0.2), (xx + 1.1, y + 1.2)),
                    "#FFD86B",
                )
        # Ridelles hautes au-dessus de la caisse.
        for k in range(13):
            ligne(8.6 + k * 1.43, -12.4, 8.6 + k * 1.43, -14.2, "#8A4A2A", 0.32)
        ligne(8.3, -14.2, 26.0, -14.2, "#F2C14E", 0.45)
        # Cabine et couronne (taj) en porte-à-faux.
        remplir(
            courbe(
                (1.0, -3.0),
                (0.6, -6.0, 1.2, -7.2, 1.8, -7.6),
                (2.4, -9.4, 2.8, -11.0, 3.4, -11.6),
                (5.0, -11.8, 6.6, -11.8, 8.2, -11.6),
                (8.2, -8.6, 8.2, -6.0, 8.2, -3.0),
            ),
            "#1F6F8B",
        )
        remplir(poly((3.4, -10.6), (5.4, -10.6), (5.4, -7.8), (2.6, -7.8)), "#CFEAF2")
        remplir(rect(5.9, -10.6, 1.7, 2.8), "#CFEAF2")
        remplir(rect(1.6, -6.8, 6.0, 2.2), "#F2C14E")
        for k in range(4):
            ovale(2.4 + k * 1.45, -5.7, 0.55, 0.55, "#D7352F" if k % 2 else "#1F9A5A")
        taj = courbe(
            (0.4, -11.6),
            (0.0, -14.8, 2.6, -16.2, 5.2, -16.0),
            (7.6, -15.9, 9.0, -14.6, 9.2, -12.0),
            (6.0, -11.6, 3.0, -11.6, 0.4, -11.6),
        )
        remplir(taj, "#F2C14E")
        trait(taj, "#C8342F", 0.45)
        motif(2.6, -15.0, 4.4, 2.8)
        for k in range(5):
            ovale(1.2 + k * 1.8, -16.2 + 0.09 * (k - 2) ** 2, 0.4, 0.4, "#D7352F")
        # Pare-chocs et pampilles métalliques.
        remplir(rect(-0.2, -3.6, 3.0, 1.4), "#D9DEE0")
        for k in range(6):
            ligne(0.1 + k * 0.5, -2.2, 0.1 + k * 0.5, -1.1, "#C9CED2", 0.18)
            ovale(0.1 + k * 0.5, -1.0, 0.2, 0.2, "#F2C14E")
        ovale(1.2, -4.3, 0.45, 0.55, "#FFF3B0")
        for cx in (5.0, 18.6, 23.2):
            ovale(cx, -2.2, 2.2, 2.2, "#17151A")
            ovale(cx, -2.2, 1.15, 1.15, "#C9CED2")
            ovale(cx, -2.2, 0.45, 0.45, "#C8342F")
        painter.restore()

    # 1.7 -- Drapeau pakistanais -----------------------------------------------

    def drapeau():
        painter.save()
        painter.translate(4, 4)
        ombre = QPainterPath()
        ombre.addRoundedRect(QRectF(0.8, 1.0, 22.5, 15.4), 1.45, 1.45)
        remplir(ombre, rgba("#10243F", 115))
        fond = QPainterPath()
        fond.addRoundedRect(QRectF(0, 0, 22.5, 15.4), 1.35, 1.35)
        painter.save()
        painter.setClipPath(fond, Qt.ClipOperation.IntersectClip)

        # Construction officielle, exprimée en fractions de la hauteur H.
        h, blanc = 15.4, 22.5 / 4
        vert = 22.5 - blanc
        painter.fillRect(QRectF(0, 0, blanc, h), QColor("#FFFFFF"))
        painter.fillRect(QRectF(blanc, 0, vert, h), QColor("#01411C"))
        ax, ay = blanc + vert / 2, h / 2  # centre du champ vert
        norme = math.hypot(vert, h)
        ux, uy = vert / norme, -h / norme  # diagonale vers l'angle supérieur libre

        def sur_diagonale(d):
            return QPointF((ax + ux * d * h) * 10, (ay + uy * d * h) * 10)

        grand, petit = QPainterPath(), QPainterPath()
        grand.addEllipse(sur_diagonale(0.0), 3.0 * h, 3.0 * h)  # rayon 3H/10
        petit.addEllipse(
            sur_diagonale(norme / h / 2 - 13 / 20), 2.75 * h, 2.75 * h
        )  # 11H/40
        painter.save()
        painter.scale(0.1, 0.1)
        remplir(grand.subtracted(petit), "#FFFFFF")
        painter.restore()
        # Étoile de rayon H/10 : une pointe touche le grand cercle sur la diagonale.
        cx, cy = ax + ux * 0.2 * h, ay + uy * 0.2 * h
        depart = math.atan2(uy, ux)
        points = []
        for k in range(10):
            r = 0.1 * h * (1.0 if k % 2 == 0 else 0.382)
            a = depart + k * math.pi / 5
            points.append((cx + r * math.cos(a), cy + r * math.sin(a)))
        remplir(poly(*points), "#FFFFFF")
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
        sommets()
        vallee(0, 4)
        fort()
        vallee(4, 7)
        riviere()
        route()
        camion(48.0)
        # Abricotiers du premier plan, au bord de la route.
        abricotier(7.0, 99.5, 6.0, 1790)
        abricotier(95.0, 99.0, 5.0, 1791)
        drapeau()
    finally:
        painter.restore()
