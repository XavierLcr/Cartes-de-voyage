################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.149 – Monaco                                                             #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import QColor, QPainter, QPolygonF, QPen

# 1 -- Fonction de création du dessin ------------------------------------------


def draw_monaco_icon(painter: QPainter, centre: QPointF, taille: float):

    painter.save()

    try:

        # Repère local : dessin sur une surface de 100 x 100
        painter.translate(centre)
        painter.scale(taille / 100, taille / 100)
        painter.translate(-50, -50)

        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        # Palette
        ciel = QColor("#DCE5E2")
        creme = QColor("#EAD9B9")
        creme_clair = QColor("#F3E9D5")
        or_fonce = QColor("#AA8048")
        or_clair = QColor("#D5B477")
        bordeaux = QColor("#873F43")
        rouge = QColor("#B84D4C")
        vert = QColor("#365B4D")
        vert_clair = QColor("#78947A")
        noir = QColor("#292D2B")
        blanc = QColor("#F7F1E5")

        # ----------------------------------------------------------------------
        # 1. Arrière-plan
        # ----------------------------------------------------------------------

        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(ciel)
        painter.drawRoundedRect(QRectF(3, 3, 94, 94), 13, 13)

        # Quelques nuages
        painter.setBrush(QColor("#F2EEE2"))
        painter.drawEllipse(QRectF(10, 12, 17, 5))
        painter.drawEllipse(QRectF(16, 9, 12, 7))
        painter.drawEllipse(QRectF(72, 13, 15, 5))

        # ----------------------------------------------------------------------
        # 2. Casino de Monte-Carlo en arrière-plan
        # ----------------------------------------------------------------------

        # Corps principal
        painter.setBrush(creme)
        painter.drawRect(QRectF(13, 29, 74, 34))

        # Ailes latérales
        painter.setBrush(QColor("#D7C29F"))
        painter.drawRect(QRectF(8, 37, 10, 23))
        painter.drawRect(QRectF(82, 37, 10, 23))

        # Toiture principale
        painter.setBrush(or_fonce)
        painter.drawPolygon(
            QPolygonF(
                [
                    QPointF(10, 30),
                    QPointF(50, 23),
                    QPointF(90, 30),
                    QPointF(86, 34),
                    QPointF(14, 34),
                ]
            )
        )

        # Dôme central
        painter.setBrush(vert)
        painter.drawEllipse(QRectF(38, 12, 24, 20))

        # Partie supérieure du dôme
        painter.setBrush(or_clair)
        painter.drawEllipse(QRectF(42, 10, 16, 13))

        # Petit lanternon
        painter.setBrush(or_fonce)
        painter.drawRect(QRectF(48, 7, 4, 5))
        painter.drawEllipse(QRectF(47, 5, 6, 4))

        # Fronton central
        painter.setBrush(creme_clair)
        painter.drawPolygon(
            QPolygonF(
                [
                    QPointF(33, 34),
                    QPointF(50, 27),
                    QPointF(67, 34),
                ]
            )
        )

        # Décor du fronton
        painter.setPen(QPen(or_fonce, 1.2))
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawLine(QPointF(38, 34), QPointF(50, 29))
        painter.drawLine(QPointF(50, 29), QPointF(62, 34))

        # Façade
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(creme_clair)
        painter.drawRect(QRectF(19, 35, 62, 24))

        # Fenêtres centrales
        for x in (24, 34, 45, 55, 66, 76):

            painter.setBrush(vert)
            painter.drawRoundedRect(QRectF(x - 2, 39, 5, 10), 2, 2)

            painter.setBrush(or_clair)
            painter.drawRect(QRectF(x - 2.5, 49, 6, 1.5))

        # Colonnes
        painter.setBrush(or_fonce)

        for x in (21, 31, 41, 51, 61, 71, 79):

            painter.drawRect(QRectF(x - 0.7, 35, 1.4, 21))
            painter.drawRect(QRectF(x - 1.5, 35, 3, 1.5))

        # Balcon et corniche
        painter.setBrush(or_clair)
        painter.drawRect(QRectF(17, 55, 66, 2))
        painter.drawRect(QRectF(13, 59, 74, 2))

        # ----------------------------------------------------------------------
        # 3. Végétation et sol
        # ----------------------------------------------------------------------

        painter.setBrush(vert_clair)
        painter.drawEllipse(QRectF(4, 53, 18, 12))
        painter.drawEllipse(QRectF(78, 52, 18, 13))

        painter.setBrush(vert)
        painter.drawPolygon(
            QPolygonF(
                [
                    QPointF(7, 63),
                    QPointF(12, 48),
                    QPointF(17, 63),
                ]
            )
        )
        painter.drawPolygon(
            QPolygonF(
                [
                    QPointF(83, 63),
                    QPointF(88, 47),
                    QPointF(94, 63),
                ]
            )
        )

        # Sol
        painter.setBrush(QColor("#B7A58A"))
        painter.drawRect(QRectF(3, 64, 94, 33))

        # ----------------------------------------------------------------------
        # 4. Roulette au premier plan
        # ----------------------------------------------------------------------

        # Ombre de la roulette
        painter.setBrush(QColor(48, 42, 34, 65))
        painter.drawEllipse(QRectF(12, 65, 78, 27))

        # Socle extérieur
        painter.setPen(QPen(or_fonce, 1.5))
        painter.setBrush(QColor("#795B3D"))
        painter.drawEllipse(QRectF(12, 57, 76, 33))

        # Bord doré
        painter.setPen(QPen(or_clair, 2))
        painter.setBrush(QColor("#B18A50"))
        painter.drawEllipse(QRectF(15, 58, 70, 29))

        # Surface de la roulette
        painter.setPen(QPen(QColor("#6C5038"), 1))
        painter.setBrush(QColor("#254A3C"))
        painter.drawEllipse(QRectF(19, 60, 62, 25))

        # Cases de la roulette
        couleurs_cases = [
            rouge,
            noir,
            rouge,
            noir,
            rouge,
            noir,
            rouge,
            noir,
            rouge,
            noir,
            rouge,
            noir,
        ]

        rect_roulette = QRectF(21, 61, 58, 23)

        for i, couleur in enumerate(couleurs_cases):

            painter.setPen(QPen(or_clair, 0.45))
            painter.setBrush(couleur)

            # 12 secteurs sur un tour complet
            painter.drawPie(
                rect_roulette,
                i * 30 * 16,
                30 * 16,
            )

        # Anneau intérieur
        painter.setPen(QPen(or_clair, 1.3))
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawEllipse(QRectF(30, 64, 40, 17))

        # Centre de la roulette
        painter.setPen(QPen(or_fonce, 1))
        painter.setBrush(or_clair)
        painter.drawEllipse(QRectF(43, 68, 14, 9))

        painter.setBrush(QColor("#F0D8A5"))
        painter.drawEllipse(QRectF(46, 70, 8, 5))

        # Bille blanche
        painter.setPen(QPen(QColor("#C4B99F"), 0.5))
        painter.setBrush(blanc)
        painter.drawEllipse(QRectF(63, 64, 4, 4))

        # Petit reflet sur la bille
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor("#FFFFFF"))
        painter.drawEllipse(QRectF(63.8, 64.5, 1.2, 1.2))

        # Détails dorés sur le bord
        painter.setPen(QPen(or_clair, 1.2))

        for x in (24, 35, 50, 65, 76):

            painter.drawPoint(QPointF(x, 60))
            painter.drawPoint(QPointF(x, 85))

    finally:

        painter.restore()
