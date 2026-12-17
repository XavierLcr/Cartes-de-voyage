################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.101 – Guyane française                                                   #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import QColor, QPainter, QPainterPath, QPolygonF

# 1 -- Fonction de création du dessin ------------------------------------------


def draw_french_guiana_icon(painter: QPainter, centre: QPointF, taille: float):

    def polygone(points):
        return QPolygonF([QPointF(x, y) for x, y in points])

    def chemin(points):
        path = QPainterPath()
        path.moveTo(*points[0])
        for point in points[1:]:
            path.lineTo(*point)
        path.closeSubpath()
        return path

    painter.save()

    try:

        # Mise à l'échelle sur une zone de 100 x 100
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        # Palette
        ciel = QColor("#AFCBD1")
        ciel_clair = QColor("#D8E2D9")
        foret = QColor("#426B50")
        foret_foncee = QColor("#294D40")
        foret_claire = QColor("#75936B")
        blanc = QColor("#F1F0E7")
        blanc_ombre = QColor("#C9D3D0")
        gris = QColor("#899B9A")
        rouge = QColor("#C66E55")
        orange = QColor("#E99B52")
        jaune = QColor("#F3D28A")

        # Ciel
        painter.fillRect(QRectF(0, 0, 100, 100), ciel)

        # Lueur derrière la fusée
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(ciel_clair)
        painter.drawEllipse(QRectF(28, 8, 48, 48))

        # Nuages légers
        painter.setBrush(QColor("#E8E8DC"))
        painter.drawEllipse(QRectF(2, 20, 24, 8))
        painter.drawEllipse(QRectF(10, 17, 18, 10))
        painter.drawEllipse(QRectF(77, 25, 22, 7))

        # Forêt tropicale en arrière-plan
        painter.setBrush(foret_foncee)
        painter.drawPolygon(
            polygone(
                [
                    (0, 62),
                    (8, 55),
                    (15, 59),
                    (22, 51),
                    (30, 58),
                    (39, 53),
                    (48, 59),
                    (58, 52),
                    (67, 57),
                    (77, 51),
                    (88, 57),
                    (96, 53),
                    (100, 58),
                    (100, 100),
                    (0, 100),
                ]
            )
        )

        painter.setBrush(foret)
        painter.drawPolygon(
            polygone(
                [
                    (0, 68),
                    (9, 60),
                    (17, 65),
                    (27, 57),
                    (37, 64),
                    (48, 57),
                    (57, 64),
                    (68, 57),
                    (78, 64),
                    (89, 57),
                    (100, 65),
                    (100, 100),
                    (0, 100),
                ]
            )
        )

        # Quelques cimes de palmiers
        painter.setBrush(foret_claire)
        for x, y, largeur in [(5, 65, 12), (21, 63, 11), (83, 62, 12), (96, 67, 10)]:
            painter.drawEllipse(QRectF(x, y, largeur, 8))

        # Tour de lancement discrète à l'arrière
        painter.setBrush(QColor("#778B87"))
        painter.drawRect(QRectF(31, 32, 3, 32))
        painter.drawRect(QRectF(66, 32, 3, 32))
        painter.drawRect(QRectF(29, 34, 42, 2))

        painter.setPen(QColor("#A9B9B2"))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor("#91A39C"))
        painter.drawRect(QRectF(32, 35, 2, 25))
        painter.drawRect(QRectF(66, 35, 2, 25))

        # Flamme principale derrière la fusée
        painter.setBrush(orange)
        painter.drawPolygon(
            polygone(
                [(43, 61), (47, 69), (45, 80), (50, 95), (55, 80), (53, 68), (57, 61)]
            )
        )

        painter.setBrush(jaune)
        painter.drawPolygon(
            polygone(
                [(47, 61), (49, 70), (49, 83), (51, 91), (54, 77), (52, 68), (54, 61)]
            )
        )

        # Fumée à la base
        painter.setBrush(QColor(231, 231, 215, 210))
        painter.drawEllipse(QRectF(31, 78, 20, 12))
        painter.drawEllipse(QRectF(43, 81, 24, 13))
        painter.drawEllipse(QRectF(58, 77, 19, 13))

        # Booster gauche
        painter.setBrush(blanc_ombre)
        painter.drawPolygon(
            polygone([(37, 39), (40, 35), (43, 39), (44, 66), (42, 72), (39, 68)])
        )

        painter.setBrush(blanc)
        painter.drawPolygon(
            polygone([(37, 39), (40, 34), (42, 39), (42, 65), (40, 70), (37, 65)])
        )

        # Booster droit
        painter.setBrush(blanc_ombre)
        painter.drawPolygon(
            polygone([(57, 39), (60, 35), (63, 39), (63, 68), (60, 72), (58, 66)])
        )

        painter.setBrush(blanc)
        painter.drawPolygon(
            polygone([(58, 39), (60, 34), (62, 39), (62, 65), (60, 70), (58, 65)])
        )

        # Corps central de la fusée
        painter.setBrush(blanc_ombre)
        painter.drawPolygon(
            polygone(
                [
                    (44, 27),
                    (48, 17),
                    (52, 17),
                    (56, 27),
                    (57, 65),
                    (54, 72),
                    (46, 72),
                    (43, 65),
                ]
            )
        )

        painter.setBrush(blanc)
        painter.drawPolygon(
            polygone(
                [
                    (45, 27),
                    (49, 16),
                    (51, 16),
                    (55, 27),
                    (55, 64),
                    (52, 70),
                    (47, 70),
                    (44, 64),
                ]
            )
        )

        # Coiffe et pointe
        painter.setBrush(QColor("#E9E8DD"))
        painter.drawPolygon(polygone([(45, 27), (49, 16), (51, 16), (55, 27)]))

        # Bandeau supérieur
        painter.setBrush(QColor("#D4D8D0"))
        painter.drawRect(QRectF(45, 27, 10, 3))

        # Marquage central stylisé
        painter.setBrush(QColor("#6B8586"))
        painter.drawRect(QRectF(48, 34, 4, 9))

        # Détails des boosters
        painter.setBrush(rouge)
        painter.drawRect(QRectF(38, 48, 4, 3))
        painter.drawRect(QRectF(58, 48, 4, 3))

        # Ailerons
        painter.setBrush(blanc_ombre)
        painter.drawPolygon(polygone([(44, 59), (38, 69), (45, 66)]))
        painter.drawPolygon(polygone([(55, 59), (62, 69), (55, 66)]))

        # Flamme visible sous les boosters
        painter.setBrush(orange)
        painter.drawPolygon(polygone([(38, 69), (41, 76), (43, 69)]))
        painter.drawPolygon(polygone([(57, 69), (60, 76), (62, 69)]))

        # Végétation au premier plan
        painter.setBrush(foret_foncee)
        painter.drawPolygon(
            polygone(
                [
                    (0, 88),
                    (5, 78),
                    (9, 88),
                    (13, 82),
                    (18, 91),
                    (22, 86),
                    (27, 100),
                    (0, 100),
                ]
            )
        )
        painter.drawPolygon(
            polygone(
                [
                    (76, 100),
                    (81, 86),
                    (86, 93),
                    (91, 81),
                    (96, 91),
                    (100, 86),
                    (100, 100),
                ]
            )
        )

        # Petites touches de lumière dans la végétation
        painter.setBrush(foret_claire)
        painter.drawPolygon(polygone([(4, 91), (8, 84), (11, 92), (8, 90)]))
        painter.drawPolygon(polygone([(88, 94), (92, 85), (96, 94), (92, 91)]))

    finally:
        painter.restore()
