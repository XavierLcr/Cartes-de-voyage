################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.212 – Slovaquie                                                          #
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


def draw_slovakia_icon(
    painter: QPainter, centre: QPointF, taille: float, avec_ciel: bool = True
):
    """
    Dessine la Slovaquie dans une zone locale de 100 x 100.

    Vue panoramique du château de Spiš, posé sur son promontoire de travertin.
    Le donjon circulaire, le palais supérieur, les courtines ruinées et les
    enceintes successives sont traités comme un véritable ensemble médiéval.
    À l'arrière-plan : les Hautes Tatras et le bassin de Spiš ; au premier plan,
    la pente rocheuse, les bosquets et les prairies fleuries.

    La construction est entièrement vectorielle. Les textures et les menus
    détails s'adaptent à la taille de l'icône.
    """

    detail = taille >= 96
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

    def courbe(depart, *segments, ferme=True):
        path = QPainterPath(QPointF(*depart))
        for segment in segments:
            path.cubicTo(*segment)
        if ferme:
            path.closeSubpath()
        return path

    def arc(x1, y1, cx, cy, x2, y2):
        path = QPainterPath(QPointF(x1, y1))
        path.quadTo(QPointF(cx, cy), QPointF(x2, y2))
        return path

    def rgba(couleur, alpha=255):
        q = QColor(couleur)
        q.setAlpha(alpha)
        return q

    def melanger(c1, c2, t):
        a, b = QColor(c1), QColor(c2)
        t = max(0.0, min(1.0, t))
        return QColor(
            int(a.red() + (b.red() - a.red()) * t),
            int(a.green() + (b.green() - a.green()) * t),
            int(a.blue() + (b.blue() - a.blue()) * t),
            int(a.alpha() + (b.alpha() - a.alpha()) * t),
        )

    def degrade(y1, y2, *couleurs):
        g = QLinearGradient(0, y1, 0, y2)
        for i, couleur in enumerate(couleurs):
            g.setColorAt(i / (len(couleurs) - 1), QColor(couleur))
        return g

    def degrade_x(x1, x2, *couleurs):
        g = QLinearGradient(x1, 0, x2, 0)
        for i, couleur in enumerate(couleurs):
            g.setColorAt(i / (len(couleurs) - 1), QColor(couleur))
        return g

    def remplir(path, couleur):
        brosse = QBrush(QColor(couleur) if isinstance(couleur, str) else couleur)
        painter.fillPath(path, brosse)

    def trait(path, couleur, epaisseur):
        pen = QPen(QColor(couleur) if isinstance(couleur, str) else couleur, epaisseur)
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

    def disque(x, y, rayon, couleur):
        ovale(x, y, rayon, rayon, couleur)

    def halo(x, y, rx, ry, couleur):
        painter.save()
        painter.translate(x, y)
        painter.scale(rx / 10, ry / 10)
        g = QRadialGradient(QPointF(0, 0), 10)
        g.setColorAt(0, couleur)
        g.setColorAt(1, rgba(couleur, 0))
        disque(0, 0, 10, g)
        painter.restore()

    def texture_pierre(path, limites, graine, pas=2.2, intensite=1.0):
        """Maçonnerie irrégulière dessinée à l'intérieur d'une façade."""
        x1, y1, x2, y2 = limites
        alea = random.Random(graine)
        painter.save()
        painter.setClipPath(path, Qt.ClipOperation.IntersectClip)

        y = y1 + 0.6
        rang = 0
        while y < y2:
            decal = alea.uniform(-0.7, 0.7) if rang % 2 else 0
            ligne(
                x1 - 1,
                y,
                x2 + 1,
                y + alea.uniform(-0.12, 0.12),
                rgba("#4C514D", int(75 * intensite)),
                0.22,
            )
            x = x1 + decal
            while x < x2:
                largeur = alea.uniform(pas * 0.55, pas * 1.35)
                yy = y + alea.uniform(0.1, 0.65)
                ligne(
                    x,
                    yy,
                    x + alea.uniform(-0.12, 0.12),
                    min(y2, yy + pas * alea.uniform(0.55, 0.95)),
                    rgba("#555B56", int(65 * intensite)),
                    0.18,
                )
                if alea.random() < 0.48:
                    xx = x + largeur * 0.25
                    ligne(
                        xx,
                        yy + 0.25,
                        xx + largeur * 0.35,
                        yy + 0.25,
                        rgba("#F3E7CF", int(70 * intensite)),
                        0.18,
                    )
                x += largeur
            y += pas * alea.uniform(0.72, 1.15)
            rang += 1

        # Éclats de calcaire, petits éclats d'enduit et joints plus clairs.
        for _ in range(int(28 * densite * intensite)):
            x = alea.uniform(x1, x2)
            y = alea.uniform(y1, y2)
            couleur = alea.choice(("#F6E9D1", "#E4D7C0", "#6E7169"))
            ligne(
                x,
                y,
                x + alea.uniform(0.25, 0.9),
                y,
                rgba(couleur, alea.randint(35, 100)),
                0.18,
            )
        painter.restore()

    def fenetre_ogivale(x, y, largeur, hauteur, couleur_fond="#273943"):
        """Baie gothique profonde, avec voussure et traverse."""
        remplir(
            courbe(
                (x, y + hauteur),
                (
                    x,
                    y + hauteur * 0.55,
                    x + largeur * 0.08,
                    y + hauteur * 0.19,
                    x + largeur * 0.5,
                    y,
                ),
                (
                    x + largeur * 0.92,
                    y + hauteur * 0.19,
                    x + largeur,
                    y + hauteur * 0.55,
                    x + largeur,
                    y + hauteur,
                ),
            ),
            "#D7CBB5",
        )
        remplir(
            courbe(
                (x + 0.22, y + hauteur - 0.2),
                (
                    x + 0.22,
                    y + hauteur * 0.55,
                    x + largeur * 0.16,
                    y + hauteur * 0.25,
                    x + largeur * 0.5,
                    y + 0.28,
                ),
                (
                    x + largeur * 0.84,
                    y + hauteur * 0.25,
                    x + largeur - 0.22,
                    y + hauteur * 0.55,
                    x + largeur - 0.22,
                    y + hauteur - 0.2,
                ),
            ),
            couleur_fond,
        )
        ligne(
            x + largeur * 0.5,
            y + hauteur * 0.4,
            x + largeur * 0.5,
            y + hauteur - 0.25,
            "#C5B99F",
            0.22,
        )
        ligne(
            x + 0.25,
            y + hauteur * 0.68,
            x + largeur - 0.25,
            y + hauteur * 0.68,
            "#C5B99F",
            0.22,
        )

    # 1.2 -- Ciel du bassin de Spiš --------------------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 72),
            degrade(
                0, 72, "#243B5A", "#526985", "#87909A", "#C18E82", "#E8AA83", "#F8D0A0"
            ),
        )
        alea = random.Random(2120)

        # Voile lumineux bas, juste au-dessus des montagnes.
        halo(86, 37, 42, 27, rgba("#F8C28D", 95))
        disque(86, 37, 4.1, "#F6D2A4")
        disque(86, 37, 2.8, "#FFF0D5")

        # Nuages étagés : masses froides, sous-faces roses et liserés dorés.
        nuages = (
            (-13, 16, 49, 3.2, "#344A67"),
            (53, 13, 57, 2.7, "#40536D"),
            (-9, 29, 42, 2.1, "#6D6578"),
            (64, 27, 48, 2.7, "#806579"),
            (-10, 43, 39, 1.8, "#AA777D"),
            (76, 41, 34, 1.7, "#B77C78"),
        )
        for x, y, largeur, epaisseur, couleur in nuages:
            nuage = courbe(
                (x, y),
                (
                    x + largeur * 0.18,
                    y - epaisseur * 1.3,
                    x + largeur * 0.58,
                    y - epaisseur,
                    x + largeur,
                    y,
                ),
                (
                    x + largeur * 0.73,
                    y + epaisseur * 0.3,
                    x + largeur * 0.3,
                    y + epaisseur * 0.4,
                    x,
                    y,
                ),
            )
            remplir(nuage, couleur)
            remplir(nuage.subtracted(nuage.translated(0.1, 0.6)), rgba("#F4B58B", 120))

        # Fines stries atmosphériques et quelques oiseaux lointains.
        for _ in range(34 if detail else 12):
            x = alea.uniform(-2, 102)
            y = alea.uniform(4, 38)
            l = alea.uniform(1.0, 4.8)
            trait(
                arc(x, y, x + l * 0.5, y - 0.35, x + l, y),
                rgba("#F6D9C0", alea.randint(25, 65)),
                0.22,
            )
        for x, y, e in ((21, 24, 0.55), (30, 31, 0.42), (83, 22, 0.5), (91, 32, 0.38)):
            trait(
                arc(x - 1.6 * e, y, x, y - 1.0 * e, x + 1.6 * e, y),
                rgba("#34465A", 175),
                0.55 * e,
            )

        # Poussières dorées au-dessus de l'horizon.
        for _ in range(38 if detail else 12):
            x = alea.uniform(0, 100)
            y = alea.uniform(30, 50)
            disque(
                x, y, alea.uniform(0.08, 0.19), rgba("#FFF0D1", alea.randint(35, 105))
            )

    # 1.3 -- Hautes Tatras : trois plans de montagnes ---------------------------

    def montagnes():
        # Chaîne très lointaine, bleu-violet et adoucie par la brume.
        remplir(
            courbe(
                (-5, 58),
                (5, 54, 10, 51, 17, 53),
                (24, 49, 29, 45, 35, 50),
                (42, 46, 46, 43, 52, 48),
                (59, 43, 64, 46, 70, 50),
                (78, 45, 84, 48, 91, 53),
                (98, 49, 102, 52, 106, 56),
                (106, 73, 100, 76, -5, 75),
            ),
            degrade(43, 75, "#89929B", "#64788A", "#526D80"),
        )

        # Crêtes aiguës, avec un sommet central plus élevé.
        chaine = poly(
            (-5, 68),
            (3, 60),
            (9, 63),
            (16, 51),
            (20, 57),
            (27, 43),
            (31, 52),
            (37, 46),
            (43, 54),
            (51, 36),
            (57, 47),
            (63, 41),
            (69, 52),
            (76, 44),
            (82, 55),
            (89, 49),
            (96, 59),
            (105, 62),
            (105, 81),
            (-5, 81),
        )
        remplir(chaine, degrade(36, 81, "#687D8E", "#465F76", "#344E64"))

        # Faces rocheuses : alternance d'arêtes froides et de versants sombres.
        faces = (
            (((16, 51), (20, 57), (17, 55), (13, 61), (14, 56)), "#B1B8B8"),
            (((27, 43), (31, 52), (27, 49), (23, 55), (25, 48)), "#D0D0C6"),
            (((37, 46), (43, 54), (39, 51), (35, 56)), "#9FAEB2"),
            (((51, 36), (57, 47), (53, 44), (49, 48), (50, 42)), "#D6D4C9"),
            (((63, 41), (69, 52), (65, 49), (61, 55)), "#B3BFC0"),
            (((76, 44), (82, 55), (78, 52), (73, 58)), "#AAB8BA"),
            (((89, 49), (96, 59), (91, 56), (87, 61)), "#9EADB0"),
        )
        for points, couleur in faces:
            remplir(poly(*points), couleur)

        # Nappes de neige morcelées et corniches au bord des arêtes.
        plaques_neige = (
            ((16, 51), (18, 54), (16, 53), (14, 56)),
            ((27, 43), (30, 49), (27, 48), (25, 52), (26, 47)),
            ((51, 36), (55, 43), (52, 41), (49, 45), (50, 40)),
            ((63, 41), (67, 48), (64, 47), (61, 50)),
            ((76, 44), (80, 51), (77, 50), (74, 54)),
        )
        for i, points in enumerate(plaques_neige):
            remplir(poly(*points), ("#F1F0E7", "#DDE5E3", "#F7F1E5")[i % 3])

        # Strates, ravines et petits éboulis sous les névés.
        alea = random.Random(2121)
        for _ in range(int(105 * densite)):
            x = alea.uniform(1, 99)
            y = alea.uniform(54, 73)
            longueur = alea.uniform(0.5, 2.6)
            couleur = alea.choice(("#D2D1C8", "#263F55", "#AAB6B6", "#718697"))
            ligne(
                x,
                y,
                x + longueur,
                y - alea.uniform(0.1, 1.0),
                rgba(couleur, alea.randint(35, 105)),
                alea.uniform(0.18, 0.34),
            )

        # Nuages accrochés aux versants, sans effacer les sommets.
        for x, y, rx in ((7, 63, 8), (39, 59, 7), (83, 64, 10)):
            halo(x, y, rx, 2.0, rgba("#D7C8C0", 40))

    # 1.4 -- Plaine de Spiš, champs et village lointain -------------------------

    def plaine():
        remplir(
            courbe(
                (-3, 64),
                (9, 60, 18, 61, 28, 64),
                (40, 61, 50, 61, 61, 65),
                (74, 60, 86, 62, 103, 68),
                (103, 90, 103, 101, 103, 101),
                (60, 101, 20, 101, -3, 101),
            ),
            degrade(61, 100, "#8D947B", "#6C8067", "#455F50"),
        )

        # Parcelles agricoles en rubans doux, avec leurs sillons.
        parcelles = (
            (0, 68, 34, 8, "#9BA078"),
            (42, 67, 30, 7, "#B2A77B"),
            (75, 70, 31, 7, "#8C9974"),
            (4, 78, 25, 6, "#B5A77A"),
            (69, 79, 35, 5, "#A5A078"),
        )
        for x, y, largeur, hauteur, couleur in parcelles:
            champ = courbe(
                (x, y),
                (
                    x + largeur * 0.28,
                    y - hauteur,
                    x + largeur * 0.7,
                    y - hauteur * 0.8,
                    x + largeur,
                    y - 0.4,
                ),
                (
                    x + largeur * 0.8,
                    y + hauteur * 0.7,
                    x + largeur * 0.28,
                    y + hauteur,
                    x,
                    y,
                ),
            )
            remplir(champ, rgba(couleur, 115))
            for k in range(3):
                yy = y + (k - 1) * hauteur * 0.22
                trait(
                    arc(x + 1, yy, x + largeur * 0.5, yy - 1.2, x + largeur - 1, yy),
                    rgba("#E3D0A0", 80),
                    0.26,
                )

        # Lignes de haies et bouquets d'arbres dans la vallée.
        alea = random.Random(2122)
        for _ in range(int(160 * densite)):
            x = alea.uniform(-2, 102)
            y = alea.uniform(65, 84)
            r = alea.uniform(0.35, 1.25)
            c = alea.choice(("#425D4D", "#56694F", "#718060", "#354E46"))
            ovale(x, y, r * 1.3, r * 0.65, rgba(c, alea.randint(70, 170)))

        # Spišské Podhradie : petite ligne de toits au pied du château.
        def maison_lointaine(x, y, largeur, hauteur, facade, toit):
            remplir(rect(x, y, largeur, hauteur), facade)
            remplir(
                poly(
                    (x - 0.6, y + 0.5),
                    (x + largeur * 0.48, y - hauteur * 0.55),
                    (x + largeur + 0.6, y + 0.5),
                ),
                toit,
            )
            if largeur > 3.2:
                remplir(
                    rect(x + largeur * 0.42, y + hauteur * 0.38, 0.45, hauteur * 0.42),
                    "#36444A",
                )
                for wx in (x + largeur * 0.18, x + largeur * 0.67):
                    disque(wx, y + hauteur * 0.42, 0.2, "#F5D29A")

        # Lisière de sapins au pied des montagnes.
        bois = random.Random(2160)
        for i in range(int(90 * densite) + 20):
            x = bois.uniform(-1, 101)
            h = bois.uniform(1.4, 3.0)
            pied = 65.5 + bois.uniform(-1.2, 1.8)
            remplir(
                poly((x - h * 0.3, pied), (x, pied - h), (x + h * 0.3, pied)),
                bois.choice(("#35524E", "#415E55", "#2F4A4A")),
            )

        # Église Saint-Martin, puis les maisons alignées sur deux rues.
        remplir(rect(9.2, 68.0, 6.0, 6.0), "#D5C8AE")
        remplir(poly((8.7, 68.3), (12.2, 65.6), (15.7, 68.3)), "#754C45")
        remplir(rect(6.4, 65.0, 3.0, 9.0), "#C9BDA6")
        remplir(poly((6.0, 65.2), (7.9, 60.4), (9.8, 65.2)), "#754C45")
        ligne(7.9, 60.6, 7.9, 59.2, "#39464A", 0.28)
        ligne(7.3, 59.7, 8.5, 59.7, "#39464A", 0.25)
        disque(7.9, 67.0, 0.55, "#E8D3A3")
        for x in (10.4, 12.2, 14.0):
            fenetre_ogivale(x, 69.6, 0.9, 2.4)

        maisons = (
            (0.8, 73.5, 4.0, 3.2, "#D8C6A7", "#8A4F45"),
            (6.0, 76.0, 4.2, 3.2, "#CBAE88", "#A85D4A"),
            (11.6, 76.0, 4.2, 3.2, "#D8CDB5", "#795044"),
            (17.2, 73.5, 4.0, 3.2, "#BDAE91", "#984E45"),
            (85.0, 73.0, 4.0, 3.2, "#D8C6A7", "#8A5145"),
            (90.6, 73.0, 4.0, 3.2, "#C8B99A", "#A85B48"),
            (94.0, 77.5, 4.6, 3.2, "#D6C6A8", "#704940"),
            (88.4, 77.5, 4.2, 3.2, "#CBAE88", "#8A4F45"),
        )
        for args in maisons:
            maison_lointaine(*args)

    # 1.5 -- Bosquets de la vallée --------------------------------------------

    def houppier(x, y, rx, ry, graine, teinte="#315345"):
        alea = random.Random(graine)
        disque(x + 0.3, y + 0.5, max(rx, ry) * 0.72, rgba("#142F35", 75))
        ovale(x, y, rx, ry, teinte)
        for _ in range(int(18 * rx * densite) + 5):
            a = alea.uniform(0, math.tau)
            d = math.sqrt(alea.random())
            xx = x + math.cos(a) * rx * d
            yy = y + math.sin(a) * ry * d
            c = alea.choice(("#24473F", "#3C624B", "#57714E", "#82906A"))
            ovale(
                xx,
                yy,
                alea.uniform(0.25, 0.75),
                alea.uniform(0.2, 0.48),
                rgba(c, alea.randint(90, 190)),
            )

    def sapin(x, pied, hauteur, largeur, couleur, graine):
        alea = random.Random(graine)
        ligne(x, pied, x + 0.2, pied - hauteur, "#463F35", 0.48)
        for k in range(6):
            fraction = 0.16 + k * 0.135
            yy = pied - hauteur * fraction
            demi = largeur * (0.18 + 0.15 * k)
            pointe = yy - hauteur * 0.32
            branche = poly(
                (x + 0.2, pointe),
                (x + demi, yy + hauteur * 0.10),
                (x + demi * 0.58, yy + hauteur * 0.055),
                (x + demi * 0.78, yy + hauteur * 0.18),
                (x - demi * 0.76, yy + hauteur * 0.18),
                (x - demi * 0.52, yy + hauteur * 0.065),
                (x - demi, yy + hauteur * 0.10),
            )
            remplir(branche, melanger(couleur, "#172F35", k * 0.055))
            trait(
                arc(
                    x - demi * 0.76,
                    yy + hauteur * 0.17,
                    x - demi * 0.27,
                    yy + hauteur * 0.04,
                    x + 0.15,
                    pointe + hauteur * 0.06,
                ),
                rgba("#A9B38B", 80),
                0.28,
            )
            if detail_fin:
                for _ in range(4):
                    bx = x + alea.uniform(-demi * 0.75, demi * 0.75)
                    by = alea.uniform(pointe + 0.3, yy + hauteur * 0.12)
                    ligne(
                        bx,
                        by,
                        bx + alea.uniform(-0.7, 0.7),
                        by + 0.7,
                        rgba("#AAB28B", 90),
                        0.22,
                    )

    def bosquets_vallee():
        for i, (x, y, rx, ry) in enumerate(
            (
                (4, 82, 5.5, 3.0),
                (12, 80, 4.7, 2.5),
                (22, 83, 5.3, 2.8),
                (76, 82, 5.0, 2.7),
                (88, 82, 5.7, 3.1),
                (98, 85, 4.5, 2.8),
                (34, 79, 3.0, 1.7),
                (66, 80, 3.6, 1.9),
            )
        ):
            houppier(x, y, rx, ry, 2124 + i)

        # Deux silhouettes de conifères dans la profondeur.
        for i, args in enumerate(
            ((16, 83, 8, 3.5, "#25463D"), (84, 84, 9, 3.8, "#25463D"))
        ):
            sapin(*args, 2130 + i)

    # 1.6 -- Promontoire de travertin ------------------------------------------

    # Silhouette du rocher : tous les ouvrages sont posés à l'intérieur.
    CRETE = (
        (8, 93),
        (13, 84),
        (17, 76),
        (23, 67),
        (30, 58),
        (37, 55),
        (77, 54),
        (83, 61),
        (86, 70),
        (89, 77),
        (93, 85),
        (99, 93),
    )

    def falaise():
        masse = poly(*CRETE, (99, 101), (8, 101))
        remplir(masse, degrade(54, 96, "#A9A987", "#7E8B65", "#4C6449"))

        painter.save()
        painter.setClipPath(masse, Qt.ClipOperation.IntersectClip)

        # Parois de travertin : pans verticaux, face éclairée et face à l'ombre.
        alea = random.Random(2125)
        x = 14.0
        while x < 90:
            largeur = alea.uniform(3.2, 6.5)
            haut = alea.uniform(73, 78)
            bas = alea.uniform(83, 91)
            milieu = x + largeur * alea.uniform(0.45, 0.65)
            remplir(
                poly(
                    (x, haut + 1.5),
                    (milieu, haut),
                    (milieu - 0.6, bas),
                    (x - 1.0, bas - 2),
                ),
                degrade(haut, bas, "#E2D6B8", "#B9AF8F", "#7F8567"),
            )
            remplir(
                poly(
                    (milieu, haut),
                    (x + largeur, haut + 2),
                    (x + largeur + 0.8, bas - 1),
                    (milieu - 0.6, bas),
                ),
                degrade(haut, bas, "#B3A98B", "#888870", "#5D7056"),
            )
            ligne(milieu, haut, milieu - 0.6, bas, rgba("#F4E8CC", 150), 0.25)
            x += largeur

        # Fissures et ressauts.
        for _ in range(int(230 * densite)):
            x = alea.uniform(15, 92)
            y = alea.uniform(74, 89)
            if alea.random() < 0.6:
                ligne(
                    x,
                    y,
                    x + alea.uniform(-0.4, 0.4),
                    y + alea.uniform(0.8, 2.6),
                    rgba("#4F5B47", alea.randint(60, 150)),
                    0.22,
                )
            else:
                ligne(
                    x,
                    y,
                    x + alea.uniform(0.6, 2.2),
                    y - alea.uniform(0.0, 0.4),
                    rgba("#F1E4C8", alea.randint(60, 160)),
                    0.26,
                )

        # Touffes d'herbe rase sur les pentes.
        for _ in range(int(260 * densite)):
            x = alea.uniform(10, 98)
            y = alea.uniform(56, 96)
            ligne(
                x,
                y,
                x + alea.uniform(-0.3, 0.3),
                y - alea.uniform(0.4, 1.1),
                rgba(alea.choice(("#43583F", "#8F965F", "#5F7048")), 130),
                0.22,
            )
        painter.restore()

        for i, (x, y, rx) in enumerate(
            (
                (19, 84, 2.6),
                (27, 87, 2.0),
                (41, 86, 1.6),
                (66, 87, 2.2),
                (79, 86, 1.8),
                (90, 88, 2.4),
            )
        ):
            houppier(x, y, rx, rx * 0.62, 2140 + i, "#365444")

    # 1.7 -- Maçonnerie médiévale : outils de construction ----------------------

    def facade_maconnee(path, limites, graine, pas=1.5):
        remplir(path, degrade(limites[1], limites[3], "#E4D9C3", "#C3BAA6", "#8F9187"))
        texture_pierre(path, limites, graine, pas, 0.9)
        trait(path, rgba("#4E574F", 190), 0.22)

    def merlon(xa, ya, xb, yb, hauteur=1.25):
        """Merlon dont la base suit exactement l'arête du mur."""
        remplir(
            poly((xa, ya), (xb, yb), (xb, yb - hauteur), (xa, ya - hauteur)), "#CFC5AF"
        )
        ligne(xa, ya - hauteur, xb, yb - hauteur, "#F3E6CF", 0.3)
        ligne(xb, yb - hauteur, xb, yb, rgba("#4E574F", 200), 0.25)

    def mur(x1, y1, x2, y2, hauteur, graine):
        """Courtine : (x1, y1) et (x2, y2) sont les extrémités de l'arase."""
        path = poly((x1, y1), (x2, y2), (x2, y2 + hauteur), (x1, y1 + hauteur))
        facade_maconnee(path, (x1, min(y1, y2), x2, max(y1, y2) + hauteur), graine)
        ligne(x1, y1 + 0.2, x2, y2 + 0.2, "#F0E5D0", 0.55)
        ligne(x1, y1 + hauteur, x2, y2 + hauteur, rgba("#35453D", 200), 0.6)

        def point(t):
            return x1 + (x2 - x1) * t, y1 + (y2 - y1) * t

        n = max(2, round((x2 - x1) / 2.4))
        module = 1 / (n - 0.45)  # un merlon exactement à chaque extrémité
        for i in range(n):
            merlon(*point(i * module), *point(i * module + 0.55 * module))
        for i in range(1, n, 2):
            x, y = point(i / n)
            remplir(rect(x - 0.22, y + hauteur * 0.34, 0.44, 1.5), "#2F3F43")

    def tour_ronde(x, base, rayon, hauteur, graine, ruinee=False):
        """Tour cylindrique légèrement talutée, centrée sur l'axe x."""
        sommet = base - hauteur
        r = rayon * 0.9  # rayon au sommet
        corps = QPainterPath(QPointF(x - rayon, base))
        corps.lineTo(x - r, sommet)
        if ruinee:
            for fx, dy in (
                (-0.6, -1.3),
                (-0.25, 0.2),
                (0.15, -1.9),
                (0.5, -0.4),
                (0.75, -0.9),
            ):
                corps.lineTo(x + r * fx, sommet + dy)
        corps.lineTo(x + r, sommet)
        corps.lineTo(x + rayon, base)
        corps.quadTo(QPointF(x, base + rayon * 0.45), QPointF(x - rayon, base))
        facade_maconnee(
            corps, (x - rayon, sommet - 2, x + rayon, base + rayon * 0.3), graine, 1.4
        )

        # Modelé cylindrique, limité à la silhouette.
        ombre = QLinearGradient(x - rayon, 0, x + rayon, 0)
        for position, couleur in (
            (0.0, rgba("#24363C", 70)),
            (0.3, rgba("#FFF3D8", 70)),
            (0.6, rgba("#24363C", 20)),
            (1.0, rgba("#24363C", 150)),
        ):
            ombre.setColorAt(position, couleur)
        remplir(corps, ombre)

        # Meurtrières sur un même axe vertical.
        for fraction in (0.72, 0.46):
            fenetre_ogivale(
                x - rayon * 0.16,
                base - hauteur * fraction,
                rayon * 0.32,
                hauteur * 0.14,
            )

        if not ruinee:
            # Chemin de ronde en encorbellement, puis merlons réguliers.
            R = r * 1.16
            for k in range(6):
                cx = x - r * 0.85 + k * r * 1.7 / 5
                remplir(rect(cx - 0.22, sommet + 0.6, 0.44, 1.0), "#8E897B")
            couronne = rect(x - R, sommet - 1.0, 2 * R, 1.8)
            remplir(couronne, degrade_x(x - R, x + R, "#C9BFA9", "#EFE4CC", "#8B897D"))
            trait(couronne, rgba("#4E574F", 200), 0.22)
            largeur = 2 * R / 9  # 5 merlons, 4 créneaux
            for k in range(5):
                xa = x - R + 2 * k * largeur
                merlon(xa, sommet - 1.0, xa + largeur, sommet - 1.0, 1.4)

    def porte(x, base, largeur, hauteur):
        """Porte en plein cintre, avec claveaux et herse."""

        def arche(marge):
            g, d = x - largeur / 2 - marge, x + largeur / 2 + marge
            naissance, cle = base - hauteur * 0.6, base - hauteur - marge
            path = QPainterPath(QPointF(g, base))
            path.lineTo(g, naissance)
            path.cubicTo(g, cle + hauteur * 0.1, x - largeur * 0.25, cle, x, cle)
            path.cubicTo(x + largeur * 0.25, cle, d, cle + hauteur * 0.1, d, naissance)
            path.lineTo(d, base)
            path.closeSubpath()
            return path

        remplir(arche(0.55), "#E2D6BF")
        remplir(arche(0), "#24343A")
        painter.save()
        painter.setClipPath(arche(0), Qt.ClipOperation.IntersectClip)
        for k in (-0.25, 0.0, 0.25):
            ligne(
                x + largeur * k,
                base - hauteur,
                x + largeur * k,
                base - 0.8,
                "#8A7E69",
                0.22,
            )
        for k in (0.3, 0.6):
            ligne(
                x - largeur / 2,
                base - hauteur * k,
                x + largeur / 2,
                base - hauteur * k,
                "#8A7E69",
                0.22,
            )
        painter.restore()

    def toit(x1, y, x2, faite):
        milieu = (x1 + x2) / 2
        forme = poly((x1 - 0.7, y), (milieu, faite), (x2 + 0.7, y))
        remplir(forme, degrade(faite, y, "#A5624F", "#5B3F3C"))
        for k in range(1, 5):
            t = k / 5
            demi = ((x2 - x1) / 2 + 0.7) * t
            yy = faite + (y - faite) * t
            ligne(milieu - demi, yy, milieu + demi, yy, rgba("#2F2A2C", 110), 0.2)
        trait(forme, rgba("#3A3032", 200), 0.25)

    # 1.8 -- Château de Spiš : noyau supérieur et enceintes --------------------

    def chateau():
        # Palais roman : arase ruinée, deux niveaux de baies sur cinq travées.
        palais = poly(
            (45, 62),
            (45, 43),
            (48, 43),
            (48, 41),
            (51, 41),
            (51, 43.6),
            (55, 43),
            (55, 39.5),
            (57.5, 37.5),
            (60, 40),
            (60, 43),
            (63, 43.5),
            (64, 41.5),
            (68.5, 42),
            (68.5, 62),
        )
        facade_maconnee(palais, (45, 37.5, 68.5, 62), 2182)
        ligne(45.3, 49.8, 68.2, 49.8, "#EEE2C9", 0.55)
        for k in range(5):
            axe = 48.5 + k * 4.15
            fenetre_ogivale(axe - 1.05, 44.4, 2.1, 4.2)
            fenetre_ogivale(axe - 1.05, 51.4, 2.1, 4.2)
        fenetre_ogivale(56.55, 39.8, 1.9, 2.9)

        # Chapelle Sainte-Élisabeth : pignon, baie et croix sur le même axe.
        chapelle = rect(68.5, 47, 9, 15)
        facade_maconnee(chapelle, (68.5, 47, 77.5, 62), 2185)
        toit(68.5, 47.3, 77.5, 40.5)
        ligne(73.0, 40.8, 73.0, 37.6, "#3D4545", 0.45)
        ligne(71.9, 38.6, 74.1, 38.6, "#3D4545", 0.4)
        disque(73.0, 45.0, 0.8, "#2A3C45")
        fenetre_ogivale(71.6, 49.2, 2.8, 6.4)
        for x in (68.5, 76.6):
            remplir(rect(x, 50, 0.9, 8), "#D9CEB8")

        # Donjon circulaire.
        tour_ronde(39.8, 61, 5.4, 28, 2184)

        # Cour haute fermée par sa courtine.
        mur(31, 59, 45, 56.5, 6.5, 2180)
        mur(45, 56.5, 82, 58.5, 6.5, 2187)
        porte(58.5, 63.7, 3.4, 4.6)

        # Cour moyenne : pelouse, fondations et citerne.
        cour = poly(
            (31, 65), (45, 62.5), (82, 64.5), (87, 76), (70, 73), (30, 73), (23, 76)
        )
        remplir(cour, degrade(62, 75, "#939875", "#6F8161", "#566D51"))
        for x, y, w in ((47, 66.5, 8), (62, 67, 7)):
            remplir(
                poly((x, y), (x + w, y), (x + w + 1.2, y + 2.4), (x + 1.2, y + 2.4)),
                rgba("#CFC3A8", 210),
            )
            remplir(
                poly(
                    (x + 1.3, y + 0.5),
                    (x + w - 0.4, y + 0.5),
                    (x + w + 0.3, y + 1.8),
                    (x + 2.0, y + 1.8),
                ),
                "#6E7D5F",
            )
        ovale(39.5, 68.3, 2.6, 1.2, "#D8CDB5")
        ovale(39.5, 68.2, 1.6, 0.65, "#2C4147")

        # Murs latéraux, qui relient la courtine haute à l'enceinte basse.
        mur(19, 74, 31, 59, 5.0, 2181)
        mur(82, 58.5, 88, 74, 5.0, 2189)

        # Enceinte basse : chaque segment part du point où finit le précédent.
        noeuds = ((19, 74), (31, 70), (52, 71.5), (72, 70), (88, 74))
        for i, ((x1, y1), (x2, y2)) in enumerate(zip(noeuds, noeuds[1:])):
            mur(x1, y1, x2, y2, 5.5, 2190 + i)

        # Les tours sont centrées sur les angles de l'enceinte.
        tour_ronde(31, 76.5, 2.8, 10.5, 2186)
        tour_ronde(72, 76.5, 2.8, 10.5, 2196)
        tour_ronde(19, 80.5, 3.1, 10.0, 2193, ruinee=True)
        tour_ronde(88, 80.5, 3.1, 10.0, 2194, ruinee=True)

        # Châtelet d'entrée.
        facade_maconnee(rect(48, 66.5, 8, 11), (48, 66.5, 56, 77.5), 2197)
        remplir(rect(52.8, 66.5, 3.2, 11), rgba("#2B3C40", 55))
        toit(48, 66.8, 56, 61.5)
        porte(52, 77.5, 3.6, 5.8)
        for x in (49.4, 54.0):
            fenetre_ogivale(x, 67.8, 1.0, 2.0)

        # Fanion slovaque au sommet du donjon.
        ligne(39.8, 31.8, 39.8, 25.5, "#3D4545", 0.4)
        for k, couleur in enumerate(("#FFFFFF", "#24518C", "#D94343")):
            y = 25.7 + k * 0.9
            remplir(
                courbe(
                    (39.9, y),
                    (41.5, y - 0.6, 43, y + 0.6, 44.8, y),
                    (44.8, y + 0.3, 44.8, y + 0.6, 44.8, y + 0.9),
                    (43, y + 1.5, 41.5, y + 0.3, 39.9, y + 0.9),
                ),
                couleur,
            )

    # 1.9 -- Végétation alpine et détails du premier plan ----------------------

    def rocher(x, y, largeur, hauteur, graine):
        alea = random.Random(graine)
        profil = poly(
            (x - largeur * 0.55, y),
            (x - largeur * 0.38, y - hauteur * 0.48),
            (x - largeur * 0.08, y - hauteur),
            (x + largeur * 0.24, y - hauteur * 0.78),
            (x + largeur * 0.55, y - hauteur * 0.15),
            (x + largeur * 0.48, y + hauteur * 0.12),
        )
        remplir(
            profil,
            degrade(y - hauteur, y + hauteur * 0.2, "#C7BDA6", "#8B8C78", "#505F50"),
        )
        remplir(
            poly(
                (x - largeur * 0.38, y - hauteur * 0.48),
                (x - largeur * 0.08, y - hauteur),
                (x + largeur * 0.24, y - hauteur * 0.78),
                (x + largeur * 0.02, y - hauteur * 0.55),
            ),
            "#E2D8C2",
        )
        trait(
            arc(
                x - largeur * 0.35,
                y - hauteur * 0.42,
                x,
                y - hauteur * 0.68,
                x + largeur * 0.35,
                y - hauteur * 0.32,
            ),
            rgba("#F0E5CF", 170),
            0.4,
        )
        for _ in range(5):
            xx = alea.uniform(x - largeur * 0.35, x + largeur * 0.35)
            yy = alea.uniform(y - hauteur * 0.55, y - 0.2)
            ligne(
                xx,
                yy,
                xx + alea.uniform(0.3, 1.0),
                yy - 0.35,
                rgba("#4F5C50", 140),
                0.22,
            )

    def fleurs(x, y, rayon, couleur, graine):
        alea = random.Random(graine)
        # Tige légèrement inclinée et feuilles.
        ligne(x, y + rayon * 1.8, x + rayon * 0.12, y, "#526C49", 0.32)
        ligne(x, y + rayon, x - rayon * 0.85, y + rayon * 0.55, "#66804F", 0.25)
        ligne(x, y + rayon * 0.9, x + rayon * 0.8, y + rayon * 0.35, "#66804F", 0.25)
        for i in range(6):
            a = i * math.tau / 6
            disque(
                x + math.cos(a) * rayon * 0.58,
                y + math.sin(a) * rayon * 0.58,
                rayon * 0.32,
                couleur,
            )
        disque(x, y, rayon * 0.28, "#D9A94F")
        if detail_fin:
            for _ in range(2):
                disque(
                    x + alea.uniform(-0.15, 0.15),
                    y + alea.uniform(-0.15, 0.15),
                    0.08,
                    "#FFF3D2",
                )

    def vegetation():
        alea = random.Random(2126)

        # Sol de prairie, plus chaud au centre et plus sombre dans les angles.
        remplir(
            courbe(
                (0, 88),
                (18, 84, 27, 86, 43, 87),
                (61, 86, 77, 88, 100, 85),
                (100, 103, 0, 103, 0, 88),
            ),
            degrade(85, 100, "#8C9069", "#66744F", "#354D3C"),
        )

        # Chemin sinueux : il part exactement du seuil du châtelet.
        chemin = courbe(
            (50.2, 77.5),
            (50, 82, 58, 85, 54, 89),
            (50, 93, 42, 95, 41, 101),
            (46, 101, 52, 101, 54, 101),
            (53, 96, 62, 93, 61, 89),
            (60, 84, 53.5, 82, 53.8, 77.5),
        )
        remplir(chemin, degrade(77, 101, "#D9CBA5", "#B9A67C", "#94825F"))
        trait(chemin, rgba("#5E573F", 110), 0.3)
        for _ in range(int(90 * densite)):
            y = alea.uniform(80, 100)
            x = alea.uniform(46, 58)
            if chemin.contains(QPointF(x, y)):
                ovale(x, y, alea.uniform(0.2, 0.6), 0.18, rgba("#6F6448", 130))

        # Forêt de sapins de part et d'autre du chemin.
        arbres = []
        for gauche, droite, nombre in ((0, 36, 26), (66, 100, 24)):
            for _ in range(nombre):
                arbres.append((alea.uniform(88, 93), alea.uniform(gauche, droite)))
        for i, (pied, x) in enumerate(sorted(arbres)):
            sapin(
                x,
                pied,
                alea.uniform(4.0, 7.5),
                alea.uniform(1.8, 2.8),
                "#2C5043",
                2200 + i,
            )

        # Herbes fines en touffes, orientées par le vent.
        for _ in range(int(235 * densite) + 35):
            x = alea.uniform(-1, 101)
            y = alea.uniform(88, 101)
            hauteur = alea.uniform(0.7, 3.3)
            couleur = alea.choice(
                ("#334D3D", "#536A49", "#77845B", "#A3A070", "#C0A978")
            )
            ligne(
                x,
                y,
                x + alea.uniform(-1.0, 0.7),
                y - hauteur,
                rgba(couleur, alea.randint(100, 205)),
                alea.uniform(0.18, 0.34),
            )

        # Grandes touffes de graminées et quelques feuilles larges.
        for x, y, h in (
            (4, 96, 4.0),
            (13, 93, 3.5),
            (29, 99, 4.2),
            (69, 97, 3.8),
            (87, 95, 4.1),
            (97, 99, 3.7),
        ):
            for k in range(5):
                sens = -1 if k % 2 else 1
                ligne(
                    x,
                    y,
                    x + sens * (0.7 + k * 0.22),
                    y - h * (0.35 + k * 0.12),
                    "#405B40",
                    0.42,
                )

        # Roches du premier plan, en partie noyées dans l'herbe.
        rocher(7, 94, 5.5, 3.1, 2127)
        rocher(93, 96, 6.0, 3.7, 2128)
        rocher(74, 91, 3.0, 1.7, 2129)

        # Fleurs sauvages : marguerites, boutons jaunes et fleurs bleutées.
        for i, args in enumerate(
            (
                (17, 96, 1.1, "#F1EADB"),
                (25, 92, 0.82, "#E6C978"),
                (37, 98, 0.94, "#F2EADD"),
                (63, 95, 0.9, "#B7C7D1"),
                (80, 99, 1.0, "#E6C66E"),
                (89, 91, 0.78, "#F4EBDD"),
                (33, 95, 0.72, "#AFC4D1"),
                (70, 96, 0.68, "#E6C66E"),
            )
        ):
            fleurs(*args, 2150 + i)

        # Graines et petits cailloux qui accrochent la lumière.
        for _ in range(int(65 * densite)):
            x = alea.uniform(1, 99)
            y = alea.uniform(89, 100)
            disque(
                x,
                y,
                alea.uniform(0.06, 0.16),
                rgba(
                    alea.choice(("#E4D5B4", "#D1C49E", "#F1E4C8")),
                    alea.randint(45, 130),
                ),
            )

    # 1.10 -- Drapeau slovaque et blason ---------------------------------------

    def drapeau():
        painter.save()
        painter.translate(4, 4)

        # Ombre, cartouche ivoire et double filet discret.
        ombre = QPainterPath()
        ombre.addRoundedRect(QRectF(0.8, 1.0, 22.5, 15.4), 1.45, 1.45)
        remplir(ombre, rgba("#1D3045", 105))
        fond = QPainterPath()
        fond.addRoundedRect(QRectF(0, 0, 22.5, 15.4), 1.35, 1.35)
        remplir(fond, "#F4EBDD")

        painter.save()
        painter.setClipPath(fond, Qt.ClipOperation.IntersectClip)
        for i, couleur in enumerate(("#FFFFFF", "#24518C", "#D94343")):
            painter.fillRect(
                QRectF(0, i * 15.4 / 3, 22.5, 15.4 / 3 + 0.05), QColor(couleur)
            )

        # Écu centré en hauteur, décalé vers la hampe.
        ecusson = courbe(
            (3.6, 3.0),
            (5.6, 3.0, 7.8, 3.0, 9.8, 3.0),
            (9.8, 5.0, 9.8, 6.5, 9.8, 7.8),
            (9.8, 10.4, 8.4, 11.7, 6.7, 12.6),
            (5.0, 11.7, 3.6, 10.4, 3.6, 7.8),
        )
        remplir(ecusson, "#D72F3D")
        # Double croix, symétrique autour de l'axe de l'écu.
        remplir(rect(6.35, 3.9, 0.7, 5.8), "#FFFFFF")
        remplir(rect(5.4, 4.8, 2.6, 0.65), "#FFFFFF")
        remplir(rect(4.9, 6.5, 3.6, 0.65), "#FFFFFF")
        # Trois monts arrondis, le central plus haut.
        painter.save()
        painter.setClipPath(ecusson, Qt.ClipOperation.IntersectClip)
        ovale(4.8, 11.0, 1.7, 1.7, "#24518C")
        ovale(8.6, 11.0, 1.7, 1.7, "#24518C")
        ovale(6.7, 10.6, 1.8, 1.8, "#24518C")
        remplir(rect(3.6, 11.0, 6.2, 2.0), "#24518C")
        painter.restore()
        trait(ecusson, "#F7F0E3", 0.45)
        painter.restore()

        trait(fond, "#F7F0E3", 0.8)
        trait(fond, rgba("#BDA77F", 180), 0.28)
        ligne(1.2, 15.9, 21.3, 15.9, "#D1B77F", 0.42)
        painter.restore()

    # 1.11 -- Composition générale --------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        if avec_ciel:
            ciel()
        montagnes()
        plaine()
        bosquets_vallee()
        falaise()
        chateau()
        vegetation()
        drapeau()
    finally:
        painter.restore()
