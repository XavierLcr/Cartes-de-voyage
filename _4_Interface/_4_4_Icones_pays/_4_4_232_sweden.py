################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.227 – Suède                                                              #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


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


def draw_sweden_icon(
    painter: QPainter,
    centre: QPointF,
    taille: float,
    avec_ciel: bool = True,
):
    """
    Dessine une illustration de la Suède dans une zone locale de 100 x 100.

    Le cheval de Dalécarlie est le sujet principal ; le chalet, le drapeau,
    le lac et les aurores forment le décor. Sous 96 px, les détails trop fins
    sont omis. avec_ciel=False conserve la transparence du ciel.
    """

    detail = taille >= 96

    # 1.1 -- Outils ------------------------------------------------------------

    def poly(*points):
        path = QPainterPath(QPointF(*points[0]))
        for p in points[1:]:
            path.lineTo(*p)
        path.closeSubpath()
        return path

    def courbe(depart, *segments, ferme=True):
        """Suite de courbes cubiques (c1x, c1y, c2x, c2y, x, y)."""
        path = QPainterPath(QPointF(*depart))
        for s in segments:
            path.cubicTo(*s)
        if ferme:
            path.closeSubpath()
        return path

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
        # strokePath ne remplit jamais le contour, quel que soit le pinceau actif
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
        bord = QColor(couleur)
        bord.setAlpha(0)
        g.setColorAt(1, bord)
        disque(x, y, r, g)

    def sapin(x, pied, h, couleur):
        points = [(x, pied - h)]
        for k, (dy, dx) in enumerate(((0.66, 0.16), (0.36, 0.23), (0.04, 0.30))):
            points.append((x + dx * h, pied - dy * h))
            if k < 2:
                points.append((x + dx * h * 0.4, pied - (dy + 0.04) * h))
        gauche = [(2 * x - px, py) for px, py in reversed(points[1:])]
        remplir(poly(*points, *gauche), couleur)

    # 1.2 -- Ciel et aurores ---------------------------------------------------

    def ciel():
        painter.fillRect(
            QRectF(0, 0, 100, 100), degrade(0, 62, "#070E24", "#112B4A", "#2A6070")
        )
        etoiles = (
            (7, 9, 0.55),
            (17, 22, 0.35),
            (29, 6, 0.5),
            (50, 8, 0.6),
            (66, 20, 0.35),
            (78, 6, 0.55),
            (93, 15, 0.45),
            (41, 27, 0.3),
        )
        for x, y, r in etoiles:
            disque(x, y, r if detail else r * 1.4, QColor(255, 250, 230, 210))

        # Rideaux : des rais verticaux dont la base suit une ondulation
        onde = courbe(
            (-4, 36), (18, 18, 34, 46, 55, 30), (72, 17, 86, 30, 104, 14), ferme=False
        )
        n = 90 if detail else 45
        for i in range(n + 1):
            p = onde.pointAtPercent(i / n)
            h = 17 + 8 * ((i * 7 % 11) / 10)
            g = QLinearGradient(0, p.y() - h, 0, p.y() + 2)
            g.setColorAt(0, QColor(150, 120, 255, 0))
            g.setColorAt(0.45, QColor(90, 190, 220, 35))
            g.setColorAt(0.9, QColor(110, 250, 180, 85 if detail else 120))
            g.setColorAt(1, QColor(110, 250, 180, 0))
            painter.fillRect(QRectF(p.x() - 1.1, p.y() - h, 2.2, h + 2), g)

    # 1.3 -- Paysage -----------------------------------------------------------

    def paysage():
        remplir(
            poly(
                (0, 52),
                (17, 39),
                (27, 47),
                (44, 33),
                (60, 49),
                (76, 37),
                (89, 48),
                (100, 43),
                (100, 62),
                (0, 62),
            ),
            degrade(33, 62, "#41628A", "#1D3353"),
        )
        for sommet in (
            ((17, 39), (24, 45), (19, 44), (16, 48), (10, 44)),
            ((44, 33), (53, 42), (47, 41), (43, 46), (35, 40)),
            ((76, 37), (84, 44), (79, 43), (75, 47), (68, 42)),
        ):
            remplir(poly(*sommet), degrade(33, 48, "#E3F3F4", "#8FB0C8"))

        # Lac, puis reflet de l'aurore
        painter.fillRect(QRectF(0, 61, 100, 39), degrade(61, 84, "#2B6572", "#0C1E36"))
        for x, y, l in (
            (40, 65, 20),
            (68, 68, 14),
            (33, 72, 11),
            (80, 74, 15),
            (52, 77, 18),
        ):
            ligne(x, y, x + l, y, QColor(130, 245, 195, 110), 0.9)

        for i in range(17):
            sapin(i * 6.3, 62.5, (9, 13, 10, 15, 11)[i % 5], "#0C1D30")

    def premier_plan():
        neige = courbe(
            (0, 78), (20, 71, 34, 84, 55, 86), (74, 88, 84, 79, 100, 81), ferme=False
        )
        neige.lineTo(100, 100)
        neige.lineTo(0, 100)
        neige.closeSubpath()
        remplir(neige, degrade(74, 100, "#F4F9FC", "#A9C0D6"))

    # 1.4 -- Chalet et drapeau -------------------------------------------------

    def chalet():
        halo(17, 72, 17, QColor(255, 190, 80, 75))
        remplir(
            poly((6, 66), (18, 56), (30, 66), (30, 80), (6, 80)),
            degrade(56, 80, "#B8402F", "#8D2C27"),
        )
        toit = poly((6, 66), (18, 56), (30, 66))
        trait(poly((3, 68.5), (18, 56), (33, 68.5), (18, 58)), "#2C2433", 2)
        trait(
            courbe(
                (3.5, 67),
                (8, 63, 14, 58, 18, 54.8),
                (22, 58, 28, 63, 32.5, 67),
                ferme=False,
            ),
            "#F5FAFC",
            2.3,
        )
        for x in (9, 22):
            remplir(poly((x, 69), (x + 5, 69), (x + 5, 75), (x, 75)), "#FFD166")
            if detail:
                trait(poly((x, 69), (x + 5, 69), (x + 5, 75), (x, 75)), "#FBF4E6", 0.7)
                ligne(x + 2.5, 69, x + 2.5, 75, "#8D4A2A", 0.55)
        remplir(poly((15.5, 72), (20.5, 72), (20.5, 80), (15.5, 80)), "#44262A")
        disque(18, 63.5, 1.9, "#FFD166")
        ligne(5.5, 80, 30.5, 80, "#F5FAFC", 1.8)

    def drapeau():
        ligne(84, 40, 84, 85, "#D9C9A8", 1.3)
        disque(84, 39.5, 1.4, "#F2CD72")
        tissu = courbe((84.6, 41), (89, 38.5, 93, 43.5, 99, 41), ferme=False)
        tissu.lineTo(99, 51)
        tissu.cubicTo(93, 53.5, 89, 48.5, 84.6, 51)
        tissu.closeSubpath()
        remplir(tissu, "#0A67A8")
        painter.save()
        painter.setClipPath(tissu, Qt.ClipOperation.IntersectClip)
        # Proportions officielles : 5-2-9 en largeur, 4-2-4 en hauteur
        painter.fillRect(QRectF(89.1, 36, 1.8, 20), QColor("#FECC02"))
        painter.fillRect(QRectF(84, 45, 16, 2), QColor("#FECC02"))
        painter.restore()

    # 1.5 -- Cheval de Dalécarlie (repère local 56 x 52) -----------------------

    def cheval():
        # Silhouette taillée d'un seul bloc, comme le jouet en bois
        corps = courbe(
            (2, 17),
            (7, 13, 10, 7, 15, 4),
            (15.5, 2, 16, 1, 17, 0),
            (18, 1.5, 19, 2.5, 19.5, 3.5),
            (27, 6, 28, 13, 27, 18),
            (31, 21, 38, 20, 43, 18),
            (52, 16, 56, 25, 53, 34),
            (52, 40, 51, 45, 52, 51),
            (50, 51, 46, 51, 43, 51),
            (43, 47, 42, 43, 40, 40),
            (34, 36, 29, 36, 23, 40),
            (22, 44, 22, 47, 22, 51),
            (20, 51, 16, 51, 13, 51),
            (14, 43, 11, 37, 13, 28),
            (14, 23, 15, 20, 15, 16),
            (12, 17, 8, 20, 4, 22),
            (2, 22, 1, 19, 2, 17),
        )
        trait(corps, "#FFF3DF", 2.2)  # liseré : détache le cheval du décor
        remplir(corps, degrade(0, 51, "#E4553B", "#B52F27"))

        # Crinière, sabots, œil
        trait(courbe((19, 5), (25, 8, 26, 13, 25.5, 19), ferme=False), "#1F3F75", 2.4)
        for x in (13.5, 43.5):
            remplir(poly((x, 48), (x + 8, 48), (x + 8.5, 51), (x - 0.5, 51)), "#3B1F24")
        disque(12.5, 10.5, 1.3, "#21121A")

        # Harnais et selle peints (kurbits)
        ligne(8, 12, 9.5, 18.5, "#FFF3DF", 1.5)
        selle = courbe((27, 20), (32, 22, 38, 22, 43, 19), (43, 33, 29, 33, 27, 20))
        remplir(selle, "#FFF3DF")
        trait(selle, "#1F5C9E", 1.3)
        for x, y, c in (
            (31.5, 24.5, "#2E8B57"),
            (35, 26, "#E3A81C"),
            (38.5, 24, "#2E8B57"),
        ):
            disque(x, y, 1.8, c)
        if detail:
            for x, y in ((31.5, 24.5), (35, 26), (38.5, 24)):
                disque(x, y, 0.6, "#FFF3DF")
            for x, y, r in ((21, 27, 2.4), (47, 29, 3.1)):
                for dx, dy in ((0, -1), (1, 0), (0, 1), (-1, 0)):
                    disque(x + dx * r, y + dy * r, r * 0.55, "#FFF3DF")
                disque(x, y, r * 0.6, "#E3A81C")

    # 1.6 -- Composition -------------------------------------------------------

    painter.save()
    try:
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setClipRect(QRectF(0, 0, 100, 100), Qt.ClipOperation.IntersectClip)
        painter.setPen(Qt.PenStyle.NoPen)

        if avec_ciel:
            ciel()
        paysage()
        premier_plan()
        chalet()
        drapeau()

        remplir(
            courbe((34, 94), (44, 90, 74, 90, 86, 94), (74, 98, 44, 98, 34, 94)),
            QColor(45, 70, 100, 70),
        )
        painter.save()
        painter.translate(32, 44)
        cheval()
        painter.restore()

        if detail:
            for x, y, r in (
                (5, 90, 0.7),
                (24, 94, 0.5),
                (93, 89, 0.6),
                (68, 97, 0.5),
                (36, 16, 0.45),
                (90, 30, 0.5),
                (6, 44, 0.4),
            ):
                disque(x, y, r, QColor(255, 255, 255, 215))
    finally:
        painter.restore()
