################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.261 – Zambie                                                             #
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


def draw_zambia_icon(
    painter: QPainter, centre: QPointF, taille: float, avec_ciel: bool = True
):
    """
    Dessine la Zambie dans une zone locale de 100 x 100.

    Les chutes Victoria (Mosi-oa-Tunya, « la fumée qui gronde ») au soleil
    couchant : rideaux d'eau, colonnes de basalte, embruns et arc-en-ciel.
    Devant, le pont métallique des chutes Victoria enjambe la gorge du Zambèze,
    entre un baobab et un acacia ; des hippopotames affleurent dans la rivière
    et un aigle pêcheur traverse le ciel.

    La construction est entièrement vectorielle. Les textures et les menus
    détails s'adaptent à la taille de l'icône.
    """

    detail_fin = taille >= 170
    densite = max(0.25, min(1.0, taille / 380))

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
        """Masse de feuilles : un fond puis des touches plus claires."""
        alea = random.Random(graine)
        ovale(x, y, rx, ry, teintes[0])
        for _ in range(int(nombre * densite) + 6):
            a = alea.uniform(0, math.tau)
            d = math.sqrt(alea.random())
            xx, yy = x + math.cos(a) * rx * d, y + math.sin(a) * ry * d
            ovale(
                xx,
                yy,
                alea.uniform(0.35, 0.95),
                alea.uniform(0.25, 0.55),
                alea.choice(teintes),
            )

    def herbes(x1, x2, y, nombre, graine, hauteur_max=2.6):
        alea = random.Random(graine)
        for _ in range(int(nombre * densite) + 10):
            x = alea.uniform(x1, x2)
            yy = y + alea.uniform(-0.2, 1.2)
            ligne(
                x,
                yy,
                x + alea.uniform(-0.9, 0.9),
                yy - alea.uniform(0.6, hauteur_max),
                alea.choice(("#6E6B2F", "#A58A3D", "#D2AE57", "#4F5B2C")),
                0.24,
            )

    # 1.2 -- Ciel africain -----------------------------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 48),
            degrade(0, 48, "#2B3158", "#6B4A72", "#BC5F62", "#EC8E4E", "#F9C567"),
        )
        halo(79, 33, 34, 22, rgba("#FFD98A", 150))
        ovale(79, 33, 5.4, 5.4, "#FFE9B0")
        for x, y, l, e, couleur in (
            (-8, 27, 46, 2.2, "#7E4A6B"),
            (38, 11, 52, 2.6, "#4A3F68"),
            (62, 24, 46, 1.7, "#A8566A"),
            (6, 37, 40, 1.4, "#C96B5C"),
            (64, 39, 42, 1.3, "#D9784F"),
        ):
            nuage = courbe(
                (x, y),
                (x + l * 0.2, y - e * 1.4, x + l * 0.6, y - e, x + l, y),
                (x + l * 0.7, y + e * 0.35, x + l * 0.3, y + e * 0.4, x, y),
            )
            remplir(nuage, couleur)
            remplir(nuage.subtracted(nuage.translated(0, -0.55)), rgba("#FFD08A", 170))

    def aigle(x, y, e):
        """Aigle pêcheur d'Afrique en vol : tête et queue blanches."""
        painter.save()
        painter.translate(x, y)
        painter.scale(e, e)
        for sens in (-1, 1):
            aile = courbe(
                (sens * 1.2, -0.6),
                (sens * 4, -4.4, sens * 8, -4.6, sens * 13, -3.6),
                (sens * 12, -3.0, sens * 11.6, -2.9, sens * 12.6, -2.2),
                (sens * 10.5, -2.0, sens * 10.4, -1.6, sens * 11.0, -0.9),
                (sens * 7, -0.6, sens * 4, 1.0, sens * 1.2, 1.4),
            )
            remplir(aile, "#2E1F22")
            arc(sens * 1.8, -0.2, sens * 6, -3.2, sens * 11.4, -3.2, "#6B4234", 0.5)
        remplir(
            poly((-1.2, 2.4), (-2.2, 5.6), (0, 4.9), (2.2, 5.6), (1.2, 2.4)), "#F6EFE2"
        )
        ovale(0, 0.8, 1.7, 2.7, "#7A3F27")
        ovale(0, -1.5, 1.35, 1.6, "#F8F2E6")
        remplir(poly((0.6, -2.2), (2.5, -1.5), (1.5, -0.8), (0.9, -1.3)), "#E8A62F")
        ovale(0.55, -1.8, 0.24, 0.24, "#1D1718")
        painter.restore()

    # 1.3 -- Plateau boisé et Zambèze en amont ---------------------------------

    def lointain():
        remplir(
            courbe(
                (-2, 42),
                (14, 36, 26, 41, 40, 39),
                (55, 36, 68, 42, 82, 39),
                (90, 37, 97, 39, 102, 38),
                (102, 48, -2, 48, -2, 48),
            ),
            "#8A5A66",
        )
        remplir(rect(-2, 41, 104, 3), "#8A5A66")  # raccord avec la rivière
        alea = random.Random(2610)
        for _ in range(int(150 * densite) + 25):
            x = alea.uniform(-1, 101)
            y = alea.uniform(41.0, 43.8)
            ovale(
                x,
                y,
                alea.uniform(0.8, 2.0),
                alea.uniform(0.6, 1.3),
                alea.choice(("#4E4A4C", "#5D5548", "#3F4440")),
            )
        # Quelques palmiers dépassent de la forêt.
        for x, pied, h in ((31, 43, 6.0), (34.5, 43.5, 4.5), (72, 43, 5.2)):
            arc(x, pied, x + 0.9, pied - h * 0.5, x + 0.3, pied - h, "#3B3436", 0.45)
            for dx, dy in (
                (-2.4, 0.8),
                (-1.8, -0.9),
                (0, -1.5),
                (1.9, -0.8),
                (2.4, 0.9),
            ):
                arc(
                    x + 0.3,
                    pied - h,
                    x + 0.3 + dx * 0.5,
                    pied - h + dy - 0.6,
                    x + 0.3 + dx,
                    pied - h + dy,
                    "#35403A",
                    0.5,
                )

        remplir(
            rect(-2, 43.5, 104, 5), degrade(43.5, 48.5, "#F4B56A", "#B98F86", "#7FA4AC")
        )
        for _ in range(int(80 * densite)):
            x = alea.uniform(0, 98)
            y = alea.uniform(44.2, 47.6)
            ligne(
                x,
                y,
                x + alea.uniform(0.6, 3.0),
                y,
                rgba("#FFF0CE", alea.randint(70, 190)),
                0.22,
            )

    # 1.4 -- Chutes Victoria ---------------------------------------------------

    LEVRE = 47.5  # arête d'où tombent tous les rideaux
    PIED = 80.0
    RIDEAUX = ((-2, 12), (17, 27), (31, 46), (51, 60), (65, 82), (87, 102))

    def chutes():
        # Muraille de basalte, visible entre les rideaux.
        remplir(
            rect(-2, LEVRE, 104, PIED - LEVRE + 4),
            degrade(LEVRE, PIED, "#5A4248", "#3A3440", "#27343F"),
        )
        alea = random.Random(2611)
        x = -2.0
        while x < 102:
            l = alea.uniform(1.0, 2.6)
            ligne(
                x,
                LEVRE + 1,
                x + alea.uniform(-0.3, 0.3),
                PIED,
                rgba("#1E2029", 170),
                0.3,
            )
            ligne(
                x + 0.4,
                LEVRE + 1,
                x + 0.4,
                LEVRE + alea.uniform(6, 24),
                rgba("#9A6E66", 120),
                0.28,
            )
            for _ in range(3):
                y = alea.uniform(LEVRE + 3, PIED - 3)
                ligne(
                    x, y, x + l, y + alea.uniform(-0.3, 0.3), rgba("#1E2029", 150), 0.25
                )
            x += l

        for gauche, droite in RIDEAUX:
            rideau = courbe(
                (gauche, LEVRE),
                (gauche + 3, LEVRE - 0.8, droite - 3, LEVRE - 0.8, droite, LEVRE),
                (droite + 0.1, 58, droite + 0.3, 70, droite + 0.5, PIED),
                (droite - 3, PIED + 2, gauche + 3, PIED + 2, gauche - 0.5, PIED),
                (gauche - 0.3, 70, gauche - 0.1, 58, gauche, LEVRE),
            )
            remplir(
                rideau, degrade(LEVRE, PIED, "#FFF3DC", "#DCEBEA", "#B4D0D6", "#E9F3F0")
            )
            for _ in range(int((droite - gauche) * 6 * densite) + 8):
                x = alea.uniform(gauche + 0.2, droite - 0.2)
                y = alea.uniform(LEVRE, PIED - 6)
                longueur = alea.uniform(3, 14)
                ligne(
                    x,
                    y,
                    x + alea.uniform(-0.25, 0.25),
                    min(PIED, y + longueur),
                    rgba(
                        alea.choice(("#FFFFFF", "#FFFFFF", "#7FA9B8", "#FFE3B8")),
                        alea.randint(80, 200),
                    ),
                    alea.uniform(0.18, 0.55),
                )
            arc(
                gauche,
                LEVRE,
                (gauche + droite) / 2,
                LEVRE - 1.2,
                droite,
                LEVRE,
                "#FFF8E8",
                0.8,
            )

        # Îlots boisés posés sur la lèvre, exactement entre deux rideaux.
        for i, ((_, fin), (debut, _)) in enumerate(zip(RIDEAUX, RIDEAUX[1:])):
            milieu, demi = (fin + debut) / 2, (debut - fin) / 2 + 0.6
            remplir(
                poly(
                    (milieu - demi, LEVRE + 0.6),
                    (milieu - demi * 0.5, LEVRE - 1.6),
                    (milieu + demi * 0.5, LEVRE - 1.6),
                    (milieu + demi, LEVRE + 0.6),
                    (milieu + demi * 0.4, LEVRE + 3),
                    (milieu - demi * 0.5, LEVRE + 2.2),
                ),
                "#4A3A3E",
            )
            feuillage(
                milieu,
                LEVRE - 2.2,
                demi,
                1.7,
                2620 + i,
                ("#2F4B37", "#47673F", "#6E8246"),
                24,
            )

    def embruns():
        alea = random.Random(2612)
        for x in range(2, 102, 9):
            halo(
                x + alea.uniform(-2, 2),
                78 + alea.uniform(-1.5, 1.5),
                9,
                7,
                rgba("#F4F6F2", 205),
            )
        # La « fumée qui gronde » s'élève au-dessus des chutes.
        for x, y, rx, ry, a in (
            (22, 62, 7, 14, 75),
            (56, 58, 8, 19, 90),
            (87, 64, 7, 13, 70),
        ):
            halo(x, y, rx, ry, rgba("#FFF6EA", a))
        for _ in range(int(220 * densite)):
            x = alea.uniform(0, 100)
            y = alea.triangular(58, 84, 77)
            r = alea.uniform(0.08, 0.26)
            ovale(x, y, r, r, rgba("#FFFFFF", alea.randint(60, 180)))

    def arc_en_ciel():
        painter.save()
        painter.setClipRect(QRectF(0, 40, 100, 40), Qt.ClipOperation.IntersectClip)
        for i, couleur in enumerate(
            ("#E8504A", "#F59A3C", "#F6DB55", "#6CC070", "#4FA3D9", "#7A6BC4")
        ):
            r = 30 - i * 0.85
            path = QPainterPath()
            path.addEllipse(QPointF(58, 82), r, r)
            painter.strokePath(path, QPen(rgba(couleur, 105), 0.9))
        painter.restore()

    # 1.5 -- Gorge du Zambèze et hippopotames ----------------------------------

    def riviere():
        remplir(
            rect(-2, 80, 104, 22),
            degrade(80, 102, "#CFE3E0", "#5E9AA0", "#2C6470", "#1C4050"),
        )
        alea = random.Random(2613)
        for _ in range(int(170 * densite) + 20):
            y = alea.uniform(82, 100)
            x = alea.uniform(28, 74)
            l = alea.uniform(0.8, 4.0) * (y - 74) / 20
            ligne(
                x,
                y,
                x + l,
                y,
                rgba(
                    alea.choice(("#E8F4EF", "#FFD59A", "#173B48")),
                    alea.randint(70, 180),
                ),
                0.28,
            )
        halo(53, 81, 30, 5, rgba("#FFFFFF", 190))

    def hippopotame(x, y, e):
        painter.save()
        painter.translate(x, y)
        painter.scale(e, e)
        for k, rx in enumerate((7.5, 9.0)):
            arc(-rx, 0.6 + k * 0.9, 0, 1.6 + k * 1.4, rx, 0.6 + k * 0.9, "#B9DAD6", 0.3)
        remplir(courbe((-6, 0.6), (-5.4, -3.2, -0.6, -3.4, 0.6, 0.6)), "#5B4650")
        remplir(
            courbe(
                (0.2, 0.6),
                (0.2, -2.6, 2.0, -3.4, 3.6, -2.6),
                (5.2, -1.8, 6.4, -1.8, 6.6, 0.6),
            ),
            "#6E5560",
        )
        for ex in (1.3, 3.1):
            ovale(ex, -3.0, 0.45, 0.7, "#6E5560")
            ovale(ex, -3.0, 0.2, 0.35, "#C98F8A")
        ovale(2.5, -1.8, 0.3, 0.3, "#1B1418")
        ovale(5.6, -0.8, 0.28, 0.2, "#2E2128")
        arc(-5.2, -0.6, -3.0, -2.8, -0.6, -1.2, "#9C7E82", 0.3)
        painter.restore()

    # 1.6 -- Berges de la gorge ------------------------------------------------

    BERGE = 73.0  # hauteur commune des deux berges et du tablier du pont

    def berges():
        alea = random.Random(2614)
        gauche = poly(
            (-2, BERGE), (28, BERGE), (31, 81), (33, 86), (37, 93), (39, 102), (-2, 102)
        )
        droite = poly(
            (102, BERGE),
            (78, BERGE),
            (75, 81),
            (73, 86),
            (69, 93),
            (67, 102),
            (102, 102),
        )
        for falaise, x1, x2 in ((gauche, -2, 40), (droite, 66, 102)):
            remplir(falaise, degrade(BERGE, 101, "#A96A45", "#754739", "#3D2D30"))
            painter.save()
            painter.setClipPath(falaise, Qt.ClipOperation.IntersectClip)
            x = x1
            while x < x2:
                l = alea.uniform(1.8, 3.8)
                haut = BERGE + alea.uniform(1, 5)
                remplir(
                    poly(
                        (x, haut + 1),
                        (x + l * 0.6, haut),
                        (x + l * 0.5, 102),
                        (x - 0.4, 102),
                    ),
                    rgba("#D08A58", alea.randint(45, 115)),
                )
                ligne(x + l, haut, x + l - 0.3, 102, rgba("#24181D", 160), 0.35)
                x += l
            for _ in range(int(70 * densite)):
                x = alea.uniform(x1, x2)
                y = alea.uniform(BERGE + 2, 100)
                ligne(
                    x,
                    y,
                    x + alea.uniform(0.6, 2.4),
                    y,
                    rgba("#F0B47C", alea.randint(50, 140)),
                    0.25,
                )
            painter.restore()

        for x1, x2, graine in ((-2, 28, 2615), (78, 102, 2616)):
            remplir(rect(x1, BERGE - 0.4, x2 - x1, 1.8), "#8A7A35")
            herbes(x1, x2, BERGE, 90, graine)
        for i, (x, y, rx) in enumerate(
            (
                (4, 88, 4.0),
                (17, 94, 4.6),
                (30, 99, 3.6),
                (96, 87, 4.2),
                (84, 95, 4.8),
                (72, 100, 3.4),
            )
        ):
            feuillage(
                x,
                y,
                rx,
                rx * 0.6,
                2630 + i,
                ("#27402F", "#3F5B34", "#6B7A36", "#94913F"),
            )

    # 1.7 -- Pont des chutes Victoria ------------------------------------------

    def pont():
        axe, demi, sommet, appui = 53.0, 21.5, BERGE + 2.6, 88.0

        def arche(x):
            return sommet + (appui - sommet) * ((x - axe) / demi) ** 2

        noeuds = [axe - demi + i * demi / 6 for i in range(13)]
        # Montants et diagonales, calés sur les mêmes nœuds que l'arche.
        for x in noeuds:
            ligne(x, BERGE, x, arche(x), "#2D3138", 0.55)
        for x1, x2 in zip(noeuds, noeuds[1:]):
            haut, bas = (x1, x2) if x1 < axe else (x2, x1)
            ligne(haut, BERGE + 0.6, bas, arche(bas), "#2D3138", 0.3)
        for decalage, epaisseur, couleur in (
            (0, 1.15, "#2D3138"),
            (-0.3, 0.3, "#E3A36A"),
        ):
            path = QPainterPath(QPointF(noeuds[0], arche(noeuds[0]) + decalage))
            for k in range(1, 49):
                x = axe - demi + k * demi / 24
                path.lineTo(x, arche(x) + decalage)
            trait(path, couleur, epaisseur)
        for x in (axe - demi, axe + demi):
            remplir(rect(x - 1.3, appui - 0.6, 2.6, 2.4), "#B9A690")

        # Tablier et garde-corps, d'une berge à l'autre.
        remplir(rect(25, BERGE - 0.6, 56, 1.4), "#34383F")
        ligne(25, BERGE - 0.6, 81, BERGE - 0.6, "#F0B47C", 0.3)
        ligne(25, BERGE - 2.0, 81, BERGE - 2.0, "#2D3138", 0.25)
        for k in range(29):
            ligne(25 + k * 2, BERGE - 2.0, 25 + k * 2, BERGE - 0.6, "#2D3138", 0.2)

    # 1.8 -- Baobab et acacia --------------------------------------------------

    def baobab():
        x, base = 12.0, BERGE + 0.4
        tronc = courbe(
            (x - 5.6, base),
            (x - 2.8, base - 2, x - 4.6, base - 12, x - 2.4, base - 17),
            (x - 0.8, base - 18.4, x + 0.8, base - 18.4, x + 2.4, base - 17),
            (x + 4.6, base - 12, x + 2.8, base - 2, x + 5.6, base),
        )
        branches = (
            (-2.0, -16, -11, -23),
            (-1.0, -17, -5, -27),
            (0.2, -17.5, 1, -28),
            (1.2, -17, 7, -26),
            (2.0, -16, 11, -21.5),
        )
        for dx1, dy1, dx2, dy2 in branches:
            x1, y1, x2, y2 = x + dx1, base + dy1, x + dx2, base + dy2
            arc(x1, y1, (x1 + x2) / 2, y2 + 2.5, x2, y2, "#5A3530", 1.7)
            for s in (-2.2, 2.2):
                arc(x2, y2, x2 + s * 0.4, y2 - 1.6, x2 + s, y2 - 2.2, "#5A3530", 0.65)
        remplir(tronc, degrade(base - 18, base, "#9A5E48", "#6E4036", "#4A2D2C"))
        for dx in (-2.8, -1.4, 0.2, 1.7, 2.9):
            arc(
                x + dx,
                base - 15,
                x + dx * 0.7,
                base - 8,
                x + dx * 1.5,
                base - 0.5,
                "#E09A68" if dx < 0 else "#3A2224",
                0.35,
            )
        for i, (_, _, dx, dy) in enumerate(branches):
            feuillage(
                x + dx,
                base + dy - 2.2,
                4.2,
                1.9,
                2640 + i,
                ("#35492F", "#56662F", "#8C8638"),
                30,
            )

    def acacia():
        x, base = 90.0, BERGE + 0.4
        arc(x, base, x - 1.6, base - 7, x + 0.4, base - 12, "#4A2D2C", 1.6)
        for dx, dy in ((-7.5, -15.5), (-2.5, -17), (5.5, -16)):
            arc(
                x + 0.1,
                base - 10,
                x + dx * 0.3,
                base - 12.5,
                x + dx,
                base + dy,
                "#4A2D2C",
                0.8,
            )
        for i, (dx, dy, rx) in enumerate(
            ((-7.0, -16.2, 6.5), (6.0, -17.0, 6.8), (-0.8, -19.0, 8.0))
        ):
            feuillage(
                x + dx,
                base + dy,
                rx,
                2.1,
                2650 + i,
                ("#2D4330", "#4C6031", "#7E8037"),
                55,
            )

    # 1.9 -- Drapeau zambien ---------------------------------------------------

    def drapeau():
        painter.save()
        painter.translate(4, 4)
        ombre = QPainterPath()
        ombre.addRoundedRect(QRectF(0.8, 1.0, 22.5, 15.4), 1.45, 1.45)
        remplir(ombre, rgba("#1D3045", 105))
        fond = QPainterPath()
        fond.addRoundedRect(QRectF(0, 0, 22.5, 15.4), 1.35, 1.35)

        painter.save()
        painter.setClipPath(fond, Qt.ClipOperation.IntersectClip)
        painter.fillRect(QRectF(0, 0, 22.5, 15.4), QColor("#198A00"))
        # Trois bandes verticales égales, en bas à droite.
        for i, couleur in enumerate(("#DE2010", "#000000", "#EF7D00")):
            painter.fillRect(QRectF(13.5 + i * 3, 5.6, 3.02, 9.8), QColor(couleur))
        # Aigle orange déployé, centré au-dessus des bandes.
        painter.save()
        painter.translate(18, 3.2)
        painter.scale(0.82, 0.82)
        painter.translate(-18, -2.7)
        for sens in (-1, 1):
            remplir(
                courbe(
                    (18, 2.8),
                    (18 + sens * 1.2, 1.0, 18 + sens * 2.8, 0.9, 18 + sens * 4.4, 1.3),
                    (18 + sens * 3.8, 1.9, 18 + sens * 3.6, 2.4, 18 + sens * 3.9, 2.7),
                    (18 + sens * 2.8, 2.6, 18 + sens * 2.2, 3.2, 18 + sens * 2.3, 3.7),
                    (18 + sens * 1.4, 3.3, 18 + sens * 0.7, 3.9, 18, 4.0),
                ),
                "#EF7D00",
            )
        remplir(poly((17.6, 3.2), (18.4, 3.2), (18.9, 4.9), (17.1, 4.9)), "#EF7D00")
        ovale(18, 2.3, 0.55, 0.7, "#EF7D00")
        painter.restore()
        painter.restore()

        trait(fond, "#F7F0E3", 0.8)
        trait(fond, "#BDA77F", 0.25)
        ligne(1.2, 15.9, 21.3, 15.9, "#D1B77F", 0.42)
        painter.restore()

    # 1.10 -- Composition générale ---------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        if avec_ciel:
            ciel()
        aigle(56, 21, 0.85 if detail_fin else 1.05)
        lointain()
        chutes()
        riviere()
        arc_en_ciel()
        embruns()
        hippopotame(47, 93, 0.95)
        hippopotame(61, 97.5, 0.7)
        berges()
        pont()
        baobab()
        acacia()
        drapeau()
    finally:
        painter.restore()
