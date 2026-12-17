################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.XXX – Svalbard et Jan Mayen                                              #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import QColor, QPainter, QPolygonF

# 1 -- Fonction de création du dessin ------------------------------------------


def draw_svalbard_and_jan_mayen_icon(painter: QPainter, centre: QPointF, taille: float):

    painter.save()

    try:

        # Mise à l'échelle
        facteur = taille / 100
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(facteur, facteur)

        # Palette de couleurs
        ciel = QColor("#B9D0D9")
        montagne = QColor("#8299A6")
        montagne_foncee = QColor("#657F8C")
        neige = QColor("#F4F1E8")
        neige_ombre = QColor("#D8E1E0")
        rouge = QColor("#B96859")
        jaune = QColor("#D5AD65")
        bleu = QColor("#638A9B")
        bois = QColor("#745C4B")
        fenetre = QColor("#E8D59D")
        lumiere = QColor("#F5D99A")
        ombre = QColor("#A6B7B8")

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

        # 1. -- Ciel arctique --------------------------------------------------

        rectangle(0, 0, 100, 100, ciel)

        # Soleil pâle
        ellipse(76, 10, 12, 12, QColor("#E9E1C9"))

        # 2. -- Montagnes enneigées --------------------------------------------

        polygone(
            [
                (0, 54),
                (12, 35),
                (22, 43),
                (39, 13),
                (54, 39),
                (69, 21),
                (86, 46),
                (100, 31),
                (100, 78),
                (0, 78),
            ],
            montagne,
        )

        # Versants plus sombres
        polygone(
            [
                (0, 60),
                (18, 45),
                (29, 55),
                (45, 37),
                (57, 55),
                (76, 39),
                (91, 56),
                (100, 48),
                (100, 78),
                (0, 78),
            ],
            montagne_foncee,
        )

        # Neige sur les sommets
        polygone([(29, 33), (39, 13), (49, 33), (41, 28), (37, 32)], neige)
        polygone([(61, 34), (69, 21), (79, 39), (70, 32), (67, 35)], neige)
        polygone([(82, 44), (86, 46), (93, 39), (90, 48)], neige)

        # 3. -- Neige au sol ---------------------------------------------------

        polygone(
            [
                (0, 68),
                (20, 64),
                (40, 69),
                (62, 63),
                (82, 67),
                (100, 62),
                (100, 100),
                (0, 100),
            ],
            neige,
        )

        # Ombres dans la neige
        polygone(
            [(0, 85), (30, 79), (52, 83), (75, 77), (100, 82), (100, 100), (0, 100)],
            neige_ombre,
        )

        # 4. -- Pilotis des maisons --------------------------------------------

        # Maison de gauche
        for x in (13, 19, 25):
            rectangle(x, 68, 2, 13, bois)

        # Maison centrale
        for x in (40, 47, 54):
            rectangle(x, 65, 2, 16, bois)

        # Maison de droite
        for x in (69, 76, 83):
            rectangle(x, 70, 2, 12, bois)

        # 5. -- Maison de gauche : rouge ---------------------------------------

        rectangle(10, 53, 21, 17, rouge)

        polygone([(8, 54), (20, 43), (33, 54)], bois)

        # Toit enneigé
        polygone([(8, 54), (20, 43), (33, 54), (30, 53), (20, 47), (11, 55)], neige)

        # Fenêtres
        rectangle(14, 58, 5, 6, fenetre)
        rectangle(22, 58, 5, 6, fenetre)
        rectangle(19, 62, 4, 8, bois)

        # 6. -- Maison centrale : jaune ---------------------------------------

        rectangle(36, 47, 25, 21, jaune)

        polygone([(33, 48), (48, 34), (64, 48)], bois)

        # Neige sur le toit
        polygone([(33, 48), (48, 34), (64, 48), (60, 47), (48, 39), (37, 49)], neige)

        # Façade et fenêtres
        rectangle(40, 52, 6, 8, fenetre)
        rectangle(51, 52, 6, 8, fenetre)

        # Croisillons
        rectangle(42, 52, 1, 8, bois)
        rectangle(40, 55, 6, 1, bois)
        rectangle(53, 52, 1, 8, bois)
        rectangle(51, 55, 6, 1, bois)

        # Porte
        rectangle(46, 59, 5, 9, bois)
        ellipse(49, 63, 1, 1, lumiere)

        # Cheminée
        rectangle(54, 36, 4, 9, bois)
        rectangle(53, 35, 6, 2, neige)

        # Fumée
        ellipse(56, 27, 4, 5, QColor("#DCE3E1"))
        ellipse(59, 21, 5, 5, QColor("#DCE3E1"))

        # 7. -- Maison de droite : bleu ---------------------------------------

        rectangle(67, 57, 22, 16, bleu)

        polygone([(64, 58), (78, 46), (92, 58)], bois)

        # Toit enneigé
        polygone([(64, 58), (78, 46), (92, 58), (88, 57), (78, 51), (68, 59)], neige)

        rectangle(71, 61, 5, 6, fenetre)
        rectangle(81, 61, 5, 6, fenetre)
        rectangle(78, 66, 4, 7, bois)

        # 8. -- Neige sur les toits et les pilotis -----------------------------

        # Accumulations de neige au pied des maisons
        ellipse(7, 77, 29, 6, neige)
        ellipse(33, 78, 34, 7, neige)
        ellipse(64, 79, 29, 6, neige)

        # Quelques traces dans la neige
        rectangle(9, 88, 12, 1, ombre)
        rectangle(72, 91, 14, 1, ombre)
        rectangle(43, 95, 10, 1, ombre)

        # 9. -- Petits détails arctiques ---------------------------------------

        # Rochers
        ellipse(3, 83, 7, 4, montagne_foncee)
        ellipse(91, 84, 6, 4, montagne_foncee)

    finally:
        painter.restore()
