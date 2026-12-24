################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.262 – Zimbabwe                                                            #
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


def draw_zimbabwe_icon(
    painter: QPainter,
    centre: QPointF,
    taille: float,
    avec_ciel: bool = True,
):
    """
    Dessine le Zimbabwe dans une zone locale de 100 x 100.

    Fin d'après-midi : les chutes Victoria, leurs embruns et leur arc-en-ciel,
    la tour conique et la muraille de granit du Grand Zimbabwe, un baobab,
    un éléphant dans la savane et le drapeau.

    La densité des textures suit la taille demandée.
    """

    detail = taille >= 96
    densite = max(0.25, min(1.0, taille / 500))
    HORIZON = 41.0

    # 1.1 -- Outils de dessin --------------------------------------------------

    def nombre(n):
        """Nombre d'éléments de texture, adapté à la taille."""
        return max(6, int(n * densite))

    def rgba(couleur, alpha=255):
        q = QColor(couleur)
        q.setAlpha(max(0, min(255, int(alpha))))
        return q

    def melanger(c1, c2, t):
        a, b = QColor(c1), QColor(c2)
        t = max(0.0, min(1.0, t))
        return QColor(
            *(
                int(u + (v - u) * t)
                for u, v in (
                    (a.red(), b.red()),
                    (a.green(), b.green()),
                    (a.blue(), b.blue()),
                )
            )
        )

    def degrade(x1, y1, x2, y2, *arrets):
        g = QLinearGradient(x1, y1, x2, y2)
        for position, couleur in arrets:
            g.setColorAt(
                position, rgba(couleur) if isinstance(couleur, str) else couleur
            )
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

    def arc(x1, y1, cx, cy, x2, y2):
        path = QPainterPath(QPointF(x1, y1))
        path.quadTo(QPointF(cx, cy), QPointF(x2, y2))
        return path

    def poly(points, ferme=True):
        path = QPainterPath(QPointF(*points[0]))
        for point in points[1:]:
            path.lineTo(*point)
        if ferme:
            path.closeSubpath()
        return path

    def forme(depart, *segments):
        path = QPainterPath(QPointF(*depart))
        for segment in segments:
            path.cubicTo(*segment)
        path.closeSubpath()
        return path

    def ovale(x, y, rx, ry, couleur):
        path = QPainterPath()
        path.addEllipse(QPointF(x, y), rx, ry)
        remplir(path, couleur)

    def lueur(x, y, rx, ry, couleur, alpha):
        """Tache de lumière ou de fumée aux bords fondus."""
        painter.save()
        painter.translate(x, y)
        painter.scale(rx, ry)
        g = QRadialGradient(QPointF(0, 0), 1)
        g.setColorAt(0, rgba(couleur, alpha))
        g.setColorAt(0.55, rgba(couleur, alpha * 0.65))
        g.setColorAt(1, rgba(couleur, 0))
        ovale(0, 0, 1, 1, g)
        painter.restore()

    def crete(points, rugosite, graine, niveaux=5):
        """Affine une ligne de relief par déplacements successifs des milieux."""
        alea = random.Random(graine)
        for _ in range(niveaux):
            nouveaux = [points[0]]
            for (x1, y1), (x2, y2) in zip(points, points[1:]):
                nouveaux.append(
                    ((x1 + x2) / 2, (y1 + y2) / 2 + alea.uniform(-rugosite, rugosite))
                )
                nouveaux.append((x2, y2))
            points, rugosite = nouveaux, rugosite * 0.55
        return points

    def vegetation(ligne_haute, bas, couleur, graine, rayon, quantite):
        """Masse végétale : un fond plein hérissé de petites feuilles."""
        alea = random.Random(graine)
        fond = poly(ligne_haute + [(ligne_haute[-1][0], bas), (ligne_haute[0][0], bas)])
        remplir(fond, couleur)
        for _ in range(nombre(quantite)):
            x, y = alea.choice(ligne_haute)
            x += alea.uniform(-1.2, 1.2)
            y += alea.uniform(-rayon * 0.4, rayon)
            painter.save()
            painter.translate(x, y)
            painter.rotate(alea.uniform(-70, 70))
            ovale(
                0,
                0,
                rayon * alea.uniform(0.25, 0.5),
                rayon * alea.uniform(0.6, 1.2),
                couleur,
            )
            painter.restore()

    # 1.2 -- Ciel et lointains -------------------------------------------------

    def ciel():
        fond = (
            QColor("#6E9BA3")
            if not avec_ciel
            else degrade(
                0,
                0,
                0,
                HORIZON,
                (0.0, "#2C5F93"),
                (0.45, "#6C9CBB"),
                (0.75, "#E4C9A0"),
                (1.0, "#F7AE68"),
            )
        )
        painter.fillRect(QRectF(0, 0, 100, HORIZON + 8), QBrush(fond))
        if avec_ciel:
            lueur(2, 34, 55, 28, "#FFE2A0", 170)
            alea = random.Random(262)
            for cx, cy, l in ((66, 13, 22), (90, 24, 18), (42, 27, 17), (72, 33, 24)):
                for _ in range(nombre(75)):
                    x, y = cx + alea.gauss(0, l * 0.27), cy + alea.gauss(0, 1.1)
                    r = alea.uniform(0.8, 3.4)
                    lueur(x, y + 0.45, r * 2.1, r * 0.25, "#B9788A", 100)
                    lueur(x, y - 0.15, r * 1.7, r * 0.17, "#FFE8C4", 130)
        remplir(
            poly(
                crete(
                    [
                        (-2, 39),
                        (18, 37),
                        (30, 40),
                        (52, 38),
                        (64, 35),
                        (73, 35.5),
                        (82, 41),
                        (102, 38),
                    ],
                    0.7,
                    4,
                )
                + [(102, 52), (-2, 52)]
            ),
            "#7F7890",
        )

    # 1.3 -- Chutes Victoria ---------------------------------------------------

    def chutes():
        bord = crete(
            [(-2, 43), (14, 41.6), (32, 43), (50, 41.8), (70, 43.5), (102, 42)], 0.6, 31
        )
        falaise = poly(bord + [(102, 72), (-2, 72)])
        remplir(
            falaise,
            degrade(0, 42, 0, 68, (0.0, "#8A5A45"), (0.5, "#4E3434"), (1.0, "#241E26")),
        )
        alea = random.Random(32)
        painter.save()
        painter.setClipPath(falaise, Qt.ClipOperation.IntersectClip)
        # Strates et fissures du basalte.
        for _ in range(nombre(420)):
            x, y = alea.uniform(-2, 102), alea.uniform(42, 68)
            ligne(
                x,
                y,
                x + alea.uniform(-0.4, 0.4),
                y + alea.uniform(1, 4.5),
                rgba(alea.choice(("#1C1218", "#C08A66")), alea.randint(50, 130)),
                alea.uniform(0.15, 0.6),
            )
        # Rideaux d'eau, filet par filet.
        for gauche, droite, filets in (
            (-2, 11, 90),
            (15, 31, 120),
            (34, 39, 30),
            (43, 59, 110),
            (63, 68, 25),
        ):
            lueur(
                (gauche + droite) / 2, 54, (droite - gauche) * 0.62, 17, "#D8E6EC", 150
            )
            for _ in range(nombre(filets * 2)):
                x = alea.uniform(gauche, droite)
                y0 = (
                    42.3
                    + alea.uniform(-0.4, 1.0)
                    + (alea.random() < 0.4) * alea.uniform(2, 14)
                )
                y1 = min(68, y0 + alea.uniform(6, 25))
                trait(
                    arc(
                        x,
                        y0,
                        x + alea.uniform(-0.2, 0.5),
                        (y0 + y1) / 2,
                        x + alea.uniform(-0.3, 1.1),
                        y1,
                    ),
                    rgba(
                        alea.choice(("#FFFFFF", "#F4F1EA", "#C6DCE6", "#8FB4C6")),
                        alea.randint(70, 215),
                    ),
                    alea.uniform(0.1, 0.5),
                )
        painter.restore()

        # Forêt sur le plateau.
        vegetation([(x, y - 0.5) for x, y in bord], 43.2, "#2E4434", 33, 0.75, 520)

        # Arc-en-ciel dans les embruns.
        for i, couleur in enumerate(
            (
                "#FF5A4C",
                "#FF9C3E",
                "#FFE45C",
                "#6FD36B",
                "#4FB4E8",
                "#5E6FD6",
                "#9A66C8",
            )
        ):
            r = 25 - i * 0.62
            arche = QPainterPath()
            cadre = QRectF(34 - r, 70 - r, 2 * r, 2 * r)
            arche.arcMoveTo(cadre, 20)
            arche.arcTo(cadre, 20, 130)
            trait(arche, rgba(couleur, 72), 0.75)

        # Nuées d'embruns au pied des chutes.
        for _ in range(nombre(240)):
            x = alea.uniform(-4, 70)
            y = 66 - abs(alea.gauss(0, 5.5))
            r = alea.uniform(1.2, 4.8)
            lueur(
                x,
                y,
                r,
                r * 0.75,
                alea.choice(("#FFFFFF", "#E8E4E6", "#F6DCC4")),
                alea.randint(28, 90),
            )

    # 1.4 -- Savane ------------------------------------------------------------

    def savane():
        sol = poly(
            crete(
                [(-2, 67), (20, 65), (40, 68), (60, 66), (80, 69), (102, 66)], 0.9, 41
            )
            + [(102, 102), (-2, 102)]
        )
        vegetation(
            crete([(-2, 66.5), (20, 64.5), (42, 67), (62, 65), (102, 66)], 1.3, 42, 6),
            72,
            "#3C4A2A",
            43,
            1.3,
            520,
        )
        remplir(
            sol,
            degrade(
                0, 66, 0, 100, (0.0, "#C9903F"), (0.35, "#B47735"), (1.0, "#4A2E1C")
            ),
        )
        alea = random.Random(44)
        for _ in range(nombre(90)):
            x, y = alea.uniform(0, 100), alea.uniform(69, 100)
            lueur(
                x,
                y,
                alea.uniform(3, 10),
                alea.uniform(0.4, 1.4),
                alea.choice(("#E8B75C", "#7A4A24", "#D6762F")),
                110,
            )
        herbes(68, 100, 1500, 45)

    def herbes(haut, bas, quantite, graine):
        alea = random.Random(graine)
        for y in sorted(alea.uniform(haut, bas) for _ in range(nombre(quantite))):
            x = alea.uniform(-2, 102)
            h = 0.5 + max(0, y - 66) * 0.07 * alea.uniform(0.6, 1.4)
            trait(
                arc(x, y, x, y - h * 0.6, x + alea.uniform(-0.3, 0.9), y - h),
                rgba(alea.choice(("#F2CC74", "#D89C44", "#8C5A28", "#5C3A1E")), 200),
                0.17,
            )

    # 1.5 -- Grand Zimbabwe ----------------------------------------------------

    def granit(contour, graine, clair, sombre, x1, x2):
        """Assises de petits blocs de granit posés sans mortier."""
        zone = contour.boundingRect()
        alea = random.Random(graine)
        remplir(contour, "#59392A")
        painter.save()
        painter.setClipPath(contour, Qt.ClipOperation.IntersectClip)
        y = zone.top()
        while y < zone.bottom():
            x = zone.left() - alea.uniform(0, 1.5)
            while x < zone.right():
                l = alea.uniform(0.7, 2.2)
                t = max(0.0, min(1.0, (x - x1) / (x2 - x1)))
                pierre = melanger(clair, sombre, t**0.8 + alea.uniform(-0.14, 0.14))
                bloc = QPainterPath()
                bloc.addRoundedRect(
                    QRectF(
                        x + 0.05,
                        y + alea.uniform(0, 0.18),
                        l - 0.1,
                        alea.uniform(0.74, 0.95),
                    ),
                    0.3,
                    0.3,
                )
                remplir(bloc, pierre)
                if detail and alea.random() < 0.6:
                    ligne(
                        x + 0.3,
                        y + 0.22,
                        x + l - 0.35,
                        y + 0.22,
                        rgba("#FFE3B0", 95),
                        0.12,
                    )
                if detail and alea.random() < 0.07:
                    ovale(x + l / 2, y + 0.5, 0.45, 0.28, rgba("#D9C860", 150))
                x += l
            y += 1.0
        painter.restore()

    def tour_conique():
        lueur(83, 85, 15, 3, "#1F1008", 200)
        tour = forme(
            (72, 86),
            (73.2, 70, 75, 55, 76.2, 42),
            (78, 40.3, 85, 40.3, 87, 42),
            (88.3, 55, 90.5, 70, 92, 86),
        )
        granit(tour, 51, "#E7B678", "#4E3027", 73, 92)
        remplir(
            tour,
            degrade(
                73,
                0,
                92,
                0,
                (0.0, rgba("#FFD08A", 30)),
                (0.28, rgba("#FFD08A", 55)),
                (0.7, rgba("#1C0C10", 70)),
                (1.0, rgba("#1C0C10", 170)),
            ),
        )
        for i in range(9):
            x = 76.2 + i * 1.22
            remplir(
                poly(
                    [
                        (x, 41.6),
                        (x + 0.2, 40.3 + 0.5 * (i % 3)),
                        (x + 1.1, 40.5),
                        (x + 1.2, 41.8),
                    ]
                ),
                melanger("#C89560", "#4E3027", i / 9),
            )

    def muraille():
        mur = forme(
            (60, 80),
            (60, 76.5, 61, 75, 63.5, 74.5),
            (76, 72.5, 89, 76, 103, 71.5),
            (103, 80, 103, 86, 103, 93),
            (88, 96, 72, 92, 60, 89.5),
        )
        lueur(81, 92.5, 25, 3.5, "#24120A", 200)
        granit(mur, 52, "#D7A36A", "#6B4633", 60, 110)
        remplir(
            mur,
            degrade(
                0,
                72,
                0,
                94,
                (0.0, rgba("#FFD79A", 35)),
                (0.55, rgba("#000000", 0)),
                (1.0, rgba("#1C0C08", 140)),
            ),
        )

        sommet = QPainterPath(QPointF(63.5, 74.5))
        sommet.cubicTo(76, 72.5, 89, 76, 103, 71.5)
        points = [sommet.pointAtPercent(i / 76) for i in range(77)]
        for decalage in (2.2, 3.6):
            zigzag = poly(
                [
                    (p.x(), p.y() + decalage + (i % 2) * 0.85)
                    for i, p in enumerate(points)
                ],
                ferme=False,
            )
            trait(zigzag, rgba("#2A170F", 215), 0.42)
            painter.save()
            painter.translate(0, -0.26)
            trait(zigzag, rgba("#EDC283", 180), 0.2)
            painter.restore()

        # Pierres de couronnement, posées une à une.
        alea = random.Random(53)
        for p in points[::3]:
            bloc = QPainterPath()
            bloc.addRoundedRect(
                QRectF(
                    p.x() - 0.85,
                    p.y() - alea.uniform(0.4, 0.9),
                    alea.uniform(1.4, 1.9),
                    1.0,
                ),
                0.35,
                0.35,
            )
            remplir(
                bloc,
                melanger(
                    "#EFC48A", "#8A5C42", (p.x() - 60) / 45 + alea.uniform(-0.1, 0.1)
                ),
            )

    # 1.6 -- Baobab ------------------------------------------------------------

    def baobab():
        alea = random.Random(61)
        bois = "#3A231F"
        lueur(17, 90, 17, 2.6, "#24120A", 200)

        def branche(x, y, angle, longueur, epaisseur, niveau):
            bx = x + math.cos(angle) * longueur
            by = y + math.sin(angle) * longueur
            coude = (x + bx) / 2 + alea.uniform(-1.3, 1.3), (y + by) / 2 + alea.uniform(
                -1.3, 1.3
            )
            trait(arc(x, y, *coude, bx, by), bois, epaisseur)
            trait(
                arc(
                    x - epaisseur * 0.25,
                    y,
                    coude[0] - epaisseur * 0.25,
                    coude[1],
                    bx - epaisseur * 0.1,
                    by,
                ),
                rgba("#D98E55", 150),
                epaisseur * 0.2,
            )
            if niveau > 0:
                for ecart in (-0.6, 0.55):
                    branche(
                        bx,
                        by,
                        angle + ecart + alea.uniform(-0.25, 0.25),
                        longueur * 0.68,
                        epaisseur * 0.55,
                        niveau - 1,
                    )
            else:
                for _ in range(nombre(16)):
                    ovale(
                        bx + alea.gauss(0, 1.3),
                        by + alea.gauss(0, 0.9),
                        0.55,
                        0.32,
                        rgba(alea.choice(("#46542A", "#6B6A2E", "#2F3D22")), 235),
                    )

        for x, y, angle, l, e in (
            (9.5, 58, -2.55, 9, 2.5),
            (11.5, 55, -2.0, 10, 2.8),
            (14.5, 54, -1.45, 11, 2.9),
            (17.5, 56, -0.95, 10, 2.6),
            (18.5, 60, -0.45, 8, 2.0),
        ):
            branche(x, y, angle, l, e, 3)

        tronc = forme(
            (2, 91),
            (7, 87, 5.5, 79, 6.5, 70),
            (7, 63, 8, 59, 8.5, 56),
            (12, 52.5, 17, 52.5, 20, 57),
            (21, 63, 23, 72, 21.5, 80),
            (21, 86, 24, 89, 27, 91),
            (19, 93, 9, 93, 2, 91),
        )
        remplir(
            tronc,
            degrade(5, 0, 23, 0, (0.0, "#D39560"), (0.35, "#8D5A44"), (1.0, "#2E1B1C")),
        )
        painter.save()
        painter.setClipPath(tronc, Qt.ClipOperation.IntersectClip)
        for _ in range(nombre(190)):
            x, y = alea.uniform(4, 24), alea.uniform(53, 90)
            trait(
                arc(
                    x,
                    y,
                    x + alea.uniform(-0.8, 0.8),
                    y + 3,
                    x + alea.uniform(-0.4, 0.4),
                    y + alea.uniform(3, 9),
                ),
                rgba(alea.choice(("#2A1614", "#E8B078")), alea.randint(50, 140)),
                alea.uniform(0.15, 0.55),
            )
        painter.restore()

    # 1.7 -- Éléphant ----------------------------------------------------------

    def elephant():
        lueur(44, 90.2, 16, 2, "#1F1008", 210)
        painter.save()
        painter.translate(30, 90 - 78 * 0.29)
        painter.scale(0.29, 0.29)
        peau = degrade(
            20, 8, 45, 78, (0.0, "#8A6A62"), (0.45, "#59444A"), (1.0, "#2F242D")
        )
        fond = "#2B2028"
        # Pattes du côté opposé.
        remplir(
            forme(
                (52, 46),
                (54, 58, 53, 68, 52, 76),
                (55, 77, 59, 77, 61, 76),
                (61, 66, 63, 58, 66, 50),
            ),
            fond,
        )
        remplir(
            forme(
                (30, 46),
                (33, 58, 37, 66, 38, 76),
                (41, 77, 44, 77, 46, 76),
                (45, 66, 44, 58, 42, 50),
            ),
            fond,
        )
        trait(forme_ouverte_courbe((15, 28), (8, 34, 10, 46, 9, 56)), fond, 2.0)
        ligne(9, 54, 8, 62, fond, 3.2)

        corps = QPainterPath(QPointF(14, 27))
        for c in (
            (20, 18, 30, 19, 40, 21),
            (46, 18, 52, 13, 61, 14),
            (67, 7, 80, 8, 84, 19),
            (89, 27, 88, 35, 88, 41),
            (89, 50, 89, 61, 94, 65),
            (97, 66, 98, 63, 99, 60),
            (103, 65, 99, 72, 93, 70),
            (85, 68, 82, 57, 79, 49),
            (76, 51, 72, 51, 70, 47),
            (70, 57, 69, 68, 71, 77),
            (68, 79, 64, 79, 61, 78),
            (61, 68, 59, 60, 57, 53),
            (50, 56, 41, 55, 34, 50),
            (33, 60, 32, 69, 34, 77),
            (31, 79, 27, 79, 24, 78),
            (25, 68, 22, 62, 18, 56),
            (12, 49, 9, 37, 14, 27),
        ):
            corps.cubicTo(*c)
        remplir(corps, peau)
        painter.save()
        painter.setClipPath(corps, Qt.ClipOperation.IntersectClip)
        alea = random.Random(71)
        for _ in range(nombre(300)):
            x, y = alea.uniform(8, 100), alea.uniform(10, 78)
            trait(
                arc(x, y, x + 2, y + alea.uniform(0.2, 1.6), x + alea.uniform(2, 5), y),
                rgba(alea.choice(("#1E141A", "#B8948A")), alea.randint(40, 100)),
                0.6,
            )
        painter.restore()
        trait(
            forme_ouverte_courbe(
                (15, 26),
                (22, 19, 30, 19, 40, 21),
                (46, 18, 52, 13, 61, 14),
                (67, 7, 80, 8, 84, 19),
            ),
            rgba("#FFC27A", 220),
            1.3,
        )

        oreille = forme(
            (68, 15),
            (60, 11, 50, 17, 52, 30),
            (53, 40, 57, 52, 64, 52),
            (69, 49, 70, 43, 74, 38),
            (77, 28, 75, 19, 68, 15),
        )
        remplir(oreille, degrade(52, 15, 74, 48, (0.0, "#8E6C64"), (1.0, "#43323A")))
        trait(oreille, "#261A22", 1.1)
        trait(
            forme_ouverte_courbe(
                (67, 16), (60, 13, 52, 19, 53, 30), (54, 40, 57, 49, 63, 51)
            ),
            rgba("#F2B57C", 190),
            0.8,
        )

        defense = forme((78, 46), (81, 55, 88, 57, 95, 51), (89, 61, 79, 58, 75, 48))
        remplir(defense, degrade(75, 46, 95, 58, (0.0, "#C9B493"), (1.0, "#FFF3D6")))
        ovale(79.5, 27, 1.2, 0.9, "#140C10")
        trait(
            forme_ouverte_courbe((77, 25), (79, 23.5, 81, 24, 82.5, 26)), "#2E2028", 0.8
        )
        for y in (48, 53, 58, 62):
            trait(
                arc(82 + (y - 48) * 0.3, y + 1, 85, y + 2, 88.5 + (y - 48) * 0.18, y),
                rgba("#20151C", 140),
                0.6,
            )
        painter.restore()

    def forme_ouverte_courbe(depart, *segments):
        path = QPainterPath(QPointF(*depart))
        for segment in segments:
            path.cubicTo(*segment)
        return path

    # 1.8 -- Drapeau du Zimbabwe, sans mât -------------------------------------

    def drapeau():
        # Proportions officielles : 126 x 252 unités.
        h = 12.0
        u = h / 126
        l = 252 * u
        painter.save()
        painter.translate(5, 5)
        cadre = QPainterPath()
        cadre.addRoundedRect(QRectF(0, 0, l, h), 0.7, 0.7)
        for d, a in ((1.0, 30), (0.6, 45), (0.3, 60)):
            ombre = QPainterPath()
            ombre.addRoundedRect(QRectF(d * 0.6, d, l, h), 1.0, 1.0)
            remplir(ombre, rgba("#000000", a))
        painter.setClipPath(cadre, Qt.ClipOperation.IntersectClip)

        vert, or_, rouge = "#006400", "#FFD200", "#D40000"
        for i, couleur in enumerate((vert, or_, rouge, "#000000", rouge, or_, vert)):
            painter.fillRect(QRectF(0, i * h / 7, l, h / 7 + 0.03), QColor(couleur))

        # Triangle blanc bordé de noir.
        triangle = poly([(0, 0), (84 * u, h / 2), (0, h)])
        remplir(triangle, "#FFFFFF")
        trait(triangle, "#000000", 4 * u)

        cx, cy = 34 * u, h / 2
        points = []
        for i in range(10):
            a = math.radians(-90 + i * 36)
            r = 32 * u if i % 2 == 0 else 32 * u * 0.382
            points.append((cx + r * math.cos(a), cy + r * math.sin(a)))
        remplir(poly(points), rouge)

        # Oiseau du Zimbabwe, tourné vers la hampe, sur son socle.
        def pt(x, y):
            return ((16 + x) * u, (36 + y) * u)

        oiseau = poly(
            [
                pt(*p)
                for p in (
                    (7, 4),
                    (13, 0),
                    (17, 3),
                    (16, 11),
                    (19, 16),
                    (27, 21),
                    (40, 28),
                    (31, 29),
                    (24, 27),
                    (19, 31),
                    (9, 33),
                    (5, 30),
                    (10, 25),
                    (11, 17),
                    (12, 9),
                    (11, 6),
                    (6, 7),
                )
            ]
        )
        socle = poly([pt(*p) for p in ((8, 31), (28, 31), (30, 46), (10, 46))])
        for forme_ in (oiseau, socle):
            remplir(forme_, or_)
            trait(forme_, "#000000", 0.13)
        if detail:
            trait(
                poly(
                    [pt(9 + i * 2.5, 37 + 3 * (i % 2)) for i in range(9)], ferme=False
                ),
                "#000000",
                0.14,
            )
            ligne(*pt(9, 42), *pt(29, 42), "#000000", 0.12)
            ovale(*pt(12.5, 4), 0.11, 0.11, "#000000")
        painter.restore()

    # 1.9 -- Composition générale ----------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        ciel()
        chutes()
        savane()
        tour_conique()
        muraille()
        baobab()
        elephant()
        herbes(91, 104, 420, 81)
        drapeau()
    finally:
        painter.restore()
