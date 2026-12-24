################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.197 – Saint-Pierre-et-Miquelon                                           #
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


def draw_saint_pierre_and_miquelon_icon(
    painter: QPainter,
    centre: QPointF,
    taille: float,
    avec_ciel: bool = True,
):
    """
    Dessine Saint-Pierre-et-Miquelon dans une zone locale de 100 x 100.

    Vue du port de Saint-Pierre au crépuscule : maisons colorées serrées au pied
    des collines, phare de la pointe aux Canons, rochers battus par l'Atlantique,
    chalutier de pêche, mouettes et fanion tricolore. La densité des détails
    s'adapte à la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 400))
    axe = 51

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

    # 1.2 -- Ciel atlantique ---------------------------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 76),
            degrade(
                0,
                76,
                "#142744",
                "#294568",
                "#63738A",
                "#B47776",
                "#E99A78",
                "#F8C18D",
            ),
        )
        alea = random.Random(197)
        # Premières étoiles, discrètes dans le bleu supérieur.
        for _ in range(48 if detail else 16):
            x, y = alea.uniform(0, 100), alea.uniform(1, 34)
            r = alea.uniform(0.12, 0.38)
            disque(x, y, r, rgba("#FFF2D7", int(alea.uniform(90, 210))))
        # Bancs de nuages allongés, avec une tranche chaude.
        for x, y, l, e, c in (
            (-12, 20, 49, 2.8, "#344765"),
            (53, 17, 58, 2.4, "#3A4B69"),
            (-7, 37, 43, 2.0, "#7D6477"),
            (61, 34, 48, 2.7, "#8B6577"),
            (-10, 51, 39, 1.7, "#B27679"),
            (75, 48, 33, 1.8, "#B87977"),
        ):
            forme = courbe(
                (x, y),
                (x + l * 0.22, y - e * 1.5, x + l * 0.62, y - e, x + l, y),
                (x + l * 0.7, y + e * 0.4, x + l * 0.28, y + e * 0.35, x, y),
            )
            remplir(forme, c)
            remplir(
                forme.subtracted(forme.translated(0.2, 0.8)),
                rgba("#F4B18A", 125),
            )
        halo(68, 58, 36, 24, rgba("#F6B47F", 150))
        disque(68, 58, 4.2, "#FFD8A0")
        disque(68, 58, 3.2, "#FFE6B7")

    # 1.3 -- Reliefs de l'archipel --------------------------------------------

    def reliefs():
        # Miquelon et Langlade, très bas sur l'horizon, dans la brume.
        remplir(
            courbe(
                (-4, 57),
                (8, 53, 15, 54, 25, 55),
                (34, 52, 40, 54, 49, 57),
                (57, 55, 66, 54, 76, 57),
                (87, 53, 93, 55, 104, 57),
                (104, 72, 100, 76, -4, 74),
            ),
            degrade(54, 75, "#66788B", "#536A7F", "#3B536A"),
        )
        # Crêtes rocheuses plus proches de Saint-Pierre.
        remplir(
            courbe(
                (-3, 65),
                (5, 58, 10, 57, 18, 59),
                (24, 55, 31, 56, 38, 61),
                (46, 58, 53, 59, 61, 64),
                (71, 58, 78, 59, 86, 63),
                (93, 61, 97, 63, 103, 66),
                (103, 78, 100, 80, -3, 80),
            ),
            degrade(58, 80, "#46566A", "#35465B", "#273B50"),
        )
        # Éboulis, arêtes et petites taches de végétation.
        alea = random.Random(198)
        for _ in range(int(100 * densite) + 20):
            x = alea.uniform(-2, 102)
            y = alea.uniform(62, 77)
            if y < 66 + 2 * math.sin(x / 8):
                continue
            couleur = alea.choice(
                ("#657080", "#77808A", "#25394B", "#536477", "#82909A")
            )
            ligne(
                x,
                y,
                x + alea.uniform(0.5, 2.4),
                y - alea.uniform(0.2, 1.0),
                rgba(couleur, alea.randint(65, 145)),
                alea.uniform(0.18, 0.45),
            )
        # Quelques pins battus par le vent sur les hauteurs.
        for x, y, e in ((8, 63, 0.75), (17, 61, 0.65), (86, 64, 0.8), (94, 66, 0.55)):
            trait(arc(x, y + 8 * e, x - 0.8 * e, y + 3 * e, x, y), "#263A3D", 0.7 * e)
            for k in range(4):
                yy = y + k * 1.45 * e
                sens = -1 if x < 50 else 1
                remplir(
                    poly(
                        (x, yy - 3.2 * e),
                        (x + sens * 3.4 * e, yy + 0.6 * e),
                        (x + sens * 0.2 * e, yy + 0.2 * e),
                        (x - sens * 2.3 * e, yy + 1.1 * e),
                    ),
                    "#263F43",
                )

    # 1.4 -- Mer et reflets ----------------------------------------------------

    def mer():
        remplir(
            rect(0, 70, 100, 30),
            degrade(70, 100, "#526D7D", "#31576C", "#193C55", "#102B43"),
        )
        # Grandes bandes de houle.
        alea = random.Random(199)
        for y in (73, 76, 80, 84, 89, 94, 98):
            for _ in range(10 if detail else 5):
                x = alea.uniform(-4, 100)
                l = alea.uniform(2.0, 10.0) * (1 + (y - 70) * 0.018)
                c = alea.choice(("#A8C1C4", "#D1C2AD", "#6F9AA8", "#183B52"))
                trait(
                    arc(x, y, x + l * 0.5, y - alea.uniform(0.1, 0.8), x + l, y),
                    rgba(c, alea.randint(65, 155)),
                    alea.uniform(0.2, 0.55),
                )
        # Reflet du soleil couchant.
        halo(68, 78, 19, 8, rgba("#F5B17C", 85))
        for i in range(24 if detail else 10):
            y = 72 + i * 0.92
            largeur = 2.2 + i * 0.43
            x = 68 + alea.uniform(-largeur, largeur)
            l = alea.uniform(0.8, 3.0 + i * 0.12)
            trait(
                arc(x - l, y, x, y - 0.15, x + l, y),
                rgba(alea.choice(("#FFD5A0", "#F3A77D", "#D6B6A1")), 155),
                0.35 + i * 0.012,
            )
        # Écume au pied des rochers.
        for x, y, l in ((3, 77, 12), (18, 82, 8), (85, 78, 11), (96, 84, 9)):
            trait(
                arc(x, y, x + l * 0.45, y - 1.0, x + l, y + 0.2),
                rgba("#D5E0D9", 175),
                0.55,
            )

    # 1.5 -- Phare de la pointe aux Canons -------------------------------------

    def phare():
        # Socle rocheux avancé dans l'eau.
        remplir(
            courbe(
                (3, 77),
                (8, 73, 14, 73, 20, 76),
                (25, 78, 28, 80, 31, 84),
                (20, 86, 8, 85, 0, 83),
            ),
            degrade(74, 86, "#56616B", "#263B4C"),
        )
        for x, y in ((5, 80), (10, 77), (17, 81), (24, 82), (27, 79)):
            disque(x, y, 0.8, "#87919A")
        # Tour blanche légèrement effilée.
        tour = poly((11.2, 45), (19.8, 45), (18.2, 77), (13.0, 77))
        remplir(tour, degrade(45, 77, "#F6E8D0", "#D9D4C7", "#A9B2B4"))
        trait(tour, "#344454", 0.55)
        # Face ombrée et liserés.
        remplir(poly((17.0, 45.5), (19.8, 45), (18.2, 77), (16.1, 77)), "#AAB4B7")
        ligne(12.8, 57, 18.9, 57, "#A54F43", 1.25)
        ligne(12.5, 68, 18.4, 68, "#A54F43", 1.1)
        # Porte et fenêtres.
        remplir(rect(14.3, 71, 2.2, 6), "#344657")
        remplir(rect(14.7, 72, 1.35, 3.7), "#D6A36D")
        for y in (52, 62):
            remplir(rect(14.3, y, 1.8, 3.1), "#35495A")
            ligne(15.2, y, 15.2, y + 3, "#E4D9C5", 0.25)
            ligne(14.3, y + 1.55, 16.1, y + 1.55, "#E4D9C5", 0.25)
        # Galerie et lanterne.
        remplir(rect(10.2, 43.8, 10.8, 1.5), "#344453")
        remplir(rect(11.0, 42.6, 9.2, 1.2), "#D8D6C9")
        remplir(rect(12.2, 37.2, 6.8, 5.4), degrade(37, 43, "#263E50", "#182D42"))
        remplir(rect(13.0, 37.9, 5.2, 4.2), rgba("#F9DDA2", 235))
        for x in (13.1, 15.5, 17.9):
            ligne(x, 37.5, x, 42.5, "#273B4D", 0.65)
        remplir(poly((11.7, 37.2), (15.6, 34.8), (19.5, 37.2)), "#263A4D")
        remplir(
            poly((11.7, 37.2), (15.6, 34.8), (19.5, 37.2), (18.8, 37.8), (12.4, 37.8)),
            "#A64E43",
        )
        remplir(rect(14.8, 33.6, 1.6, 1.4), "#293D4F")
        # Éclat de la lanterne et faisceau vers la mer.
        halo(15.6, 40, 10, 8, rgba("#FFE2A0", 120))
        remplir(
            poly((18.8, 39), (46, 32.8), (46, 35.2), (18.8, 41.5)), rgba("#FFE4A6", 27)
        )
        ligne(19, 39.5, 42, 34.2, rgba("#FFEBC0", 115), 0.45)
        # Petit garde-corps.
        ligne(10.5, 44, 20.5, 44, "#263B4B", 0.45)
        for x in (11, 13, 15, 17, 19, 20):
            ligne(x, 42.9, x, 44.1, "#263B4B", 0.35)

    # 1.6 -- Maisons du port ---------------------------------------------------

    def maison(x, y, l, h, facade, toit, graine, etage=True):
        alea = random.Random(graine)
        # Ombre portée et volume principal.
        remplir(
            poly(
                (x + 1.2, y),
                (x + l + 2, y - 1.2),
                (x + l + 2, y + h),
                (x + 1.2, y + h + 1),
            ),
            "#1D3447",
        )
        remplir(
            rect(x, y, l, h), degrade(y, y + h, facade, mix(facade, "#25394B", 0.28))
        )
        remplir(
            poly(
                (x + l * 0.72, y),
                (x + l, y - 0.7),
                (x + l, y + h),
                (x + l * 0.72, y + h),
            ),
            rgba("#172E42", 105),
        )
        # Toit à deux pans.
        remplir(
            poly(
                (x - 1.2, y + 0.5),
                (x + l * 0.48, y - h * 0.22),
                (x + l + 1.2, y + 0.5),
                (x + l, y + 1.8),
                (x + l * 0.48, y - h * 0.06),
                (x, y + 1.8),
            ),
            toit,
        )
        trait(
            arc(x - 0.5, y + 0.5, x + l * 0.5, y - h * 0.19, x + l + 0.5, y + 0.5),
            rgba("#F5D1A5", 150),
            0.35,
        )
        # Cheminée.
        if l > 7:
            remplir(rect(x + l * 0.72, y - h * 0.18, 1.3, h * 0.2), "#67565A")
            remplir(rect(x + l * 0.68, y - h * 0.2, 2.1, 0.8), "#8A6660")
        # Fenêtres avec encadrements, volets et lumière intérieure.
        n = max(1, int(l // 3.8))
        for i in range(n):
            wx = x + (i + 0.5) * l / n - 0.65
            wy = y + (3.0 if etage else h * 0.3)
            if wy + 2.7 > y + h - 1:
                wy = y + h * 0.35
            remplir(rect(wx - 0.25, wy - 0.25, 1.9, 2.8), "#F1D9B6")
            remplir(
                rect(wx, wy, 1.4, 2.3), alea.choice(("#F8C985", "#B6D1D1", "#263D52"))
            )
            ligne(wx + 0.7, wy, wx + 0.7, wy + 2.3, "#EAD8BD", 0.28)
            ligne(wx, wy + 1.15, wx + 1.4, wy + 1.15, "#EAD8BD", 0.25)
            # Volets très fins.
            for s in (-1, 1):
                remplir(
                    rect(wx - 0.55 if s < 0 else wx + 1.4, wy, 0.35, 2.4),
                    mix(facade, "#172B3E", 0.32),
                )
        # Porte.
        if l > 5.5:
            remplir(rect(x + l * 0.42, y + h - 5.1, 2.0, 5.1), "#283D4E")
            disque(x + l * 0.42 + 1.55, y + h - 2.5, 0.18, "#E9C78C")
        # Planches de façade.
        if detail and h > 10:
            for yy in range(int(y + 1), int(y + h - 1), 3):
                ligne(x + 0.4, yy, x + l - 0.5, yy, rgba("#FFF0D7", 32), 0.18)

    def quartier():
        # Rangée arrière : façades plus petites, serrées et légèrement brumeuses.
        maisons_lointaines = (
            (26, 62, 8, 11, "#C66F54", "#553B43"),
            (34, 60, 9, 13, "#D5B47E", "#52606A"),
            (43, 62, 8, 11, "#71969A", "#493F4D"),
            (51, 59, 9, 14, "#C77C61", "#493D4C"),
            (61, 62, 8, 11, "#D6C19A", "#4A4D59"),
            (70, 61, 9, 12, "#79969A", "#4A3F4A"),
            (80, 63, 8, 10, "#C66E55", "#4B3D4A"),
        )
        for i, (x, y, l, h, f, t) in enumerate(maisons_lointaines):
            maison(x, y, l, h, f, t, 210 + i, False)
        # Clocher de l'église au milieu du bourg.
        remplir(rect(54, 48, 5.5, 19), "#D8D2C2")
        remplir(poly((53.3, 48), (56.8, 42.5), (60.2, 48)), "#37495A")
        remplir(poly((54.2, 48), (56.8, 44), (59.3, 48)), "#A75D4D")
        remplir(rect(55.2, 53, 3.5, 5), "#34485A")
        disque(56.9, 55.2, 0.65, "#EBC98E")
        ligne(56.9, 42.7, 56.9, 39.8, "#2B3C4B", 0.5)
        ligne(55.2, 41.5, 58.6, 41.5, "#2B3C4B", 0.4)
        # Rangée avant, maisons typiques aux couleurs franches mais patinées.
        maisons = (
            (22, 70, 12, 16, "#D98B59", "#573D45"),
            (33, 68, 13, 18, "#E3C58F", "#4D4850"),
            (45, 70, 12, 16, "#6E9BA0", "#4B3D4B"),
            (57, 67, 13, 19, "#C96E58", "#51404B"),
            (69, 70, 12, 16, "#D6B77D", "#4C4850"),
            (80, 72, 10, 14, "#75989A", "#4D3D49"),
        )
        for i, (x, y, l, h, f, t) in enumerate(maisons):
            maison(x, y, l, h, f, t, 230 + i)
        # Quais, murets et alignement de petites lumières.
        remplir(rect(20, 85, 72, 2.4), "#263D4D")
        ligne(20, 85, 92, 85, "#D4B995", 0.55)
        for x in (27, 40, 54, 67, 81, 89):
            disque(x, 84.4, 0.42, "#FFD18A")
            halo(x, 84.4, 2.4, 2.0, rgba("#FFC47E", 75))

    # 1.7 -- Quai, rochers et barques ------------------------------------------

    def quai():
        remplir(
            poly(
                (0, 84),
                (22, 82),
                (35, 85),
                (58, 84),
                (77, 86),
                (100, 83),
                (100, 100),
                (0, 100),
            ),
            degrade(83, 100, "#53616A", "#344957", "#1A3448"),
        )
        # Parement du quai.
        ligne(0, 88, 100, 88, "#A6A39A", 0.55)
        for x in range(2, 100, 7):
            ligne(x, 88.5, x + 3.8, 88.5, rgba("#172F43", 170), 0.35)
            ligne(x + 1, 89.2, x + 1, 91.2, rgba("#B7B0A1", 100), 0.25)
        # Bollards et cordages.
        for x in (24, 40, 76, 91):
            remplir(rect(x - 0.65, 83.3, 1.3, 2.2), "#293D4A")
            ovale(x, 83.4, 1.0, 0.5, "#A5A29A")
        trait(arc(40, 85, 50, 88, 61, 86), rgba("#D3C3A8", 160), 0.35)

    def bateau():
        # Reflet sombre sous la coque.
        ovale(49, 94, 22, 2.2, rgba("#0B2237", 170))
        # Coque de chalutier, proue relevée à droite.
        coque = courbe(
            (29, 86),
            (35, 89, 43, 91, 56, 91),
            (69, 91, 78, 88, 84, 83),
            (81, 89, 78, 93, 73, 94),
            (57, 96, 39, 93, 29, 86),
        )
        remplir(coque, degrade(84, 95, "#D9D4C6", "#526A76", "#172E42"))
        trait(arc(30, 86, 56, 92, 83, 83), "#E5D4B7", 0.65)
        remplir(poly((31, 87), (79, 86), (73, 91), (42, 92)), "#263D50")
        # Bande rouge de coque et ligne de flottaison.
        trait(arc(37, 91, 56, 94, 76, 90), "#A84F45", 1.0)
        trait(arc(39, 92, 57, 95, 73, 91), rgba("#E3B18D", 160), 0.35)
        # Pont et cabine.
        remplir(rect(43, 80, 25, 5.5), "#D4D0C4")
        remplir(poly((45, 80), (48, 75), (62, 75), (67, 80)), "#E5DED0")
        remplir(rect(48, 76.5, 13.5, 4.0), "#36556A")
        for x in (49, 53, 57):
            remplir(rect(x, 77, 2.7, 2.5), "#A9C6C7")
            ligne(x + 1.35, 77, x + 1.35, 79.5, "#E6D9C1", 0.25)
        remplir(rect(47, 74.8, 16, 1.1), "#B74E43")
        remplir(rect(54, 72.8, 4, 2), "#D8D2C3")
        # Mât, antennes et gréement.
        ligne(57, 73, 57, 61, "#263B4D", 0.65)
        ligne(57, 64, 68, 75, "#3D4D58", 0.35)
        ligne(57, 65, 46, 76, "#3D4D58", 0.35)
        ligne(57, 61, 57, 58.5, "#263B4D", 0.35)
        ligne(54.5, 62.5, 59.5, 62.5, "#263B4D", 0.3)
        # Projecteurs, bouées et détails du pont.
        for x in (45, 65):
            disque(x, 81, 0.65, "#F0C77F")
        for x in (37, 72):
            ovale(x, 87, 1.1, 0.6, "#D9B15F")
        ligne(33, 87, 38, 88, "#E8D6B8", 0.35)
        # Petit sillage.
        for i in range(4):
            trait(
                arc(19 - i * 2, 92 + i * 0.8, 25, 91 + i, 31, 92 + i * 0.8),
                rgba("#B9D0D0", 145 - i * 22),
                0.4,
            )

    # 1.8 -- Oiseaux marins ----------------------------------------------------

    def mouette(x, y, e, angle=0, ailes_hautes=True):
        painter.save()
        painter.translate(x, y)
        painter.rotate(angle)
        painter.scale(e, e)
        # Silhouette stylisée, ailes en accent circonflexe.
        if ailes_hautes:
            aile = courbe(
                (-7, 1),
                (-5, -1, -2.8, -4.4, 0, -2.0),
                (2.5, -4.4, 5.2, -1.2, 7, 1),
                ferme=False,
            )
        else:
            aile = courbe(
                (-7, -1),
                (-4, -2.5, -2.5, 1, 0, 1.8),
                (2.5, 1, 4.5, -2.5, 7, -1),
                ferme=False,
            )
        trait(aile, "#26394B", 0.9)
        trait(arc(-1, 0, 0, 0.8, 1.5, 0.2), "#26394B", 0.55)
        painter.restore()

    def oiseaux():
        for x, y, e, a, h in (
            (26, 23, 0.75, -8, True),
            (39, 30, 0.58, 5, False),
            (80, 27, 0.8, 12, True),
            (91, 39, 0.48, -5, False),
            (31, 43, 0.42, 8, True),
            (72, 46, 0.5, -12, True),
        ):
            mouette(x, y, e, a, h)
        # Une mouette posée sur un bollard du quai.
        ovale(12, 83.4, 1.5, 0.8, "#E8E4D9")
        disque(13.2, 82.8, 0.55, "#E8E4D9")
        trait(arc(11, 83, 12, 81.8, 13.8, 83), "#58616A", 0.35)
        ligne(13.6, 82.8, 14.5, 83.1, "#C77B4E", 0.35)
        ligne(11.5, 84, 11.2, 85, "#B77D54", 0.3)
        ligne(12.5, 84, 12.7, 85, "#B77D54", 0.3)

    # 1.9 -- Drapeau français --------------------------------------------------

    def drapeau():
        painter.save()
        painter.translate(4, 4)
        fond = QPainterPath()
        fond.addRoundedRect(QRectF(0, 0, 17, 11.5), 1.1, 1.1)
        remplir(fond, "#F5EBDD")
        painter.save()
        painter.setClipPath(fond, Qt.ClipOperation.IntersectClip)
        for i, c in enumerate(("#153A70", "#F5F0E7", "#D94B45")):
            painter.fillRect(QRectF(i * 17 / 3, 0, 17 / 3 + 0.1, 11.5), QColor(c))
        painter.restore()
        trait(fond, "#F5EBDD", 0.8)
        # Fine attache dorée, sans alourdir le cartouche.
        ligne(1.5, 12.3, 15.5, 12.3, "#D6B77E", 0.45)
        painter.restore()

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
        reliefs()
        mer()
        phare()
        quartier()
        quai()
        bateau()
        oiseaux()
        drapeau()
    finally:
        painter.restore()
