################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.133 – Liechtenstein                                                      #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import QColor, QPainter, QPolygonF

# 1 -- Fonction de création du dessin ------------------------------------------


def draw_liechtenstein_icon(painter: QPainter, centre: QPointF, taille: float):
    """Château de Vaduz dans les Alpes, avec le drapeau du Liechtenstein."""

    painter.save()

    facteur = taille / 100
    painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
    painter.scale(facteur, facteur)

    # Palette de couleurs
    ciel = QColor("#B9D2D9")
    montagne = QColor("#849EAA")
    neige = QColor("#F0EDE2")
    montagne_foncee = QColor("#687F8C")
    herbe = QColor("#91A77C")
    chateau = QColor("#E8DDC7")
    pierre = QColor("#B99D7B")
    toit = QColor("#8D5548")
    fenetre = QColor("#657F8C")
    drapeau_bleu = QColor("#263C85")
    drapeau_rouge = QColor("#C94D48")
    drapeau_or = QColor("#E8B94F")

    # Fonctions de dessin
    def polygone(points, couleur):
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(couleur)
        painter.drawPolygon(QPolygonF([QPointF(x, y) for x, y in points]))

    def rectangle(x, y, largeur, hauteur, couleur):
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(couleur)
        painter.drawRect(QRectF(x, y, largeur, hauteur))

    def ellipse(x, y, largeur, hauteur, couleur):
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(couleur)
        painter.drawEllipse(QRectF(x, y, largeur, hauteur))

    # 1. -- Ciel ---------------------------------------------------------------

    rectangle(0, 0, 100, 100, ciel)

    # 2. -- Montagnes alpines --------------------------------------------------

    polygone(
        [
            (0, 55),
            (12, 35),
            (22, 43),
            (38, 17),
            (49, 37),
            (64, 13),
            (83, 43),
            (100, 26),
            (100, 75),
            (0, 75),
        ],
        montagne,
    )

    # Deuxième plan montagneux
    polygone(
        [
            (0, 61),
            (19, 42),
            (31, 52),
            (50, 34),
            (66, 51),
            (84, 36),
            (100, 54),
            (100, 78),
            (0, 78),
        ],
        montagne_foncee,
    )

    # Sommets enneigés
    polygone([(31, 27), (38, 17), (44, 30), (39, 27), (36, 31)], neige)
    polygone([(57, 25), (64, 13), (73, 29), (66, 24), (63, 28)], neige)
    polygone([(78, 42), (83, 36), (89, 46), (84, 43)], neige)

    # 3. -- Colline verdoyante -------------------------------------------------

    polygone(
        [
            (0, 70),
            (18, 63),
            (37, 67),
            (57, 60),
            (78, 66),
            (100, 57),
            (100, 100),
            (0, 100),
        ],
        herbe,
    )

    # 4. -- Château de Vaduz ---------------------------------------------------

    # Socle rocheux
    polygone([(20, 72), (80, 72), (87, 80), (13, 80)], pierre)

    # Corps principal du château
    rectangle(29, 48, 43, 26, chateau)
    rectangle(25, 55, 8, 19, pierre)
    rectangle(67, 55, 8, 19, pierre)

    # Corps central légèrement surélevé
    rectangle(38, 40, 27, 34, chateau)

    # Tour principale
    rectangle(43, 24, 19, 50, chateau)
    rectangle(46, 28, 13, 43, QColor("#F1E8D6"))

    # Toit de la tour
    polygone([(41, 25), (52, 13), (64, 25)], toit)
    rectangle(50, 9, 3, 5, toit)

    # Toitures des ailes
    polygone([(25, 55), (29, 45), (34, 55)], toit)
    polygone([(66, 55), (71, 45), (76, 55)], toit)

    # Toit du corps central
    polygone([(35, 41), (51, 32), (68, 41)], toit)

    # Créneaux et petits éléments architecturaux
    rectangle(37, 37, 4, 5, chateau)
    rectangle(45, 35, 4, 5, chateau)
    rectangle(53, 35, 4, 5, chateau)
    rectangle(61, 37, 4, 5, chateau)

    # Fenêtres de la tour
    for y in (35, 45, 55):
        rectangle(49, y, 4, 6, fenetre)
        rectangle(50, y, 1, 6, QColor("#D9E3DF"))

    # Fenêtres des ailes
    for x in (29, 70):
        rectangle(x, 60, 3, 6, fenetre)

    # Porte principale
    rectangle(47, 62, 9, 12, pierre)
    ellipse(47, 59, 9, 7, pierre)
    rectangle(50, 65, 3, 9, toit)

    # 5. -- Drapeau du Liechtenstein -------------------------------------------

    # Mât
    rectangle(61, 3, 1.2, 15, pierre)

    # Drapeau bleu et rouge
    rectangle(62, 4, 12, 8, drapeau_bleu)
    rectangle(62, 8, 12, 4, drapeau_rouge)

    # Couronne dorée
    ellipse(64, 5, 3, 2, drapeau_or)
    rectangle(65, 4, 1, 3, drapeau_or)
    rectangle(66, 5, 2, 1, drapeau_or)

    # 6. -- Quelques détails de végétation -------------------------------------

    ellipse(8, 76, 7, 9, QColor("#6F926C"))
    ellipse(83, 74, 8, 10, QColor("#6F926C"))

    painter.restore()
