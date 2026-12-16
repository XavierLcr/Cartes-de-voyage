################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.172 – Norvège                                                            #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import QColor, QPainter, QPolygonF, QPen

# 1 -- Fonction de création du dessin ------------------------------------------


def draw_norway_icon(painter: QPainter, centre: QPointF, taille: float):

    painter.save()

    try:

        # Repère local : dessin sur une surface de 100 x 100
        painter.translate(centre)
        painter.scale(taille / 100, taille / 100)
        painter.translate(-50, -50)

        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        # Palette
        ciel = QColor("#DCE8E9")
        montagne = QColor("#718B96")
        montagne_foncee = QColor("#536F7B")
        neige = QColor("#F3F0E7")
        eau = QColor("#729EAA")
        eau_foncee = QColor("#547F8C")
        rouge = QColor("#A94F43")
        rouge_clair = QColor("#C56C59")
        toit = QColor("#594B48")
        bois = QColor("#795B43")
        bois_clair = QColor("#B28B62")
        blanc = QColor("#F2E9D9")
        noir = QColor("#303B3C")

        # ----------------------------------------------------------------------
        # 1. Ciel
        # ----------------------------------------------------------------------

        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(ciel)
        painter.drawRoundedRect(QRectF(3, 3, 94, 94), 13, 13)

        # Soleil discret
        painter.setBrush(QColor("#EBCB94"))
        painter.drawEllipse(QRectF(73, 10, 12, 12))

        # ----------------------------------------------------------------------
        # 2. Montagnes du fjord
        # ----------------------------------------------------------------------

        # Montagne arrière
        painter.setBrush(montagne)
        painter.drawPolygon(
            QPolygonF(
                [
                    QPointF(3, 55),
                    QPointF(15, 30),
                    QPointF(23, 40),
                    QPointF(36, 17),
                    QPointF(48, 39),
                    QPointF(59, 27),
                    QPointF(76, 51),
                    QPointF(97, 34),
                    QPointF(97, 70),
                    QPointF(3, 70),
                ]
            )
        )

        # Neige sur les sommets
        painter.setBrush(neige)
        painter.drawPolygon(
            QPolygonF(
                [
                    QPointF(29, 30),
                    QPointF(36, 17),
                    QPointF(43, 30),
                    QPointF(38, 27),
                    QPointF(35, 31),
                    QPointF(33, 26),
                ]
            )
        )

        painter.drawPolygon(
            QPolygonF(
                [
                    QPointF(69, 40),
                    QPointF(76, 51),
                    QPointF(82, 43),
                    QPointF(78, 45),
                    QPointF(75, 41),
                    QPointF(73, 45),
                ]
            )
        )

        painter.drawPolygon(
            QPolygonF(
                [
                    QPointF(89, 42),
                    QPointF(97, 34),
                    QPointF(97, 45),
                    QPointF(94, 41),
                ]
            )
        )

        # Montagne au premier plan
        painter.setBrush(montagne_foncee)
        painter.drawPolygon(
            QPolygonF(
                [
                    QPointF(3, 59),
                    QPointF(17, 43),
                    QPointF(29, 58),
                    QPointF(42, 37),
                    QPointF(55, 58),
                    QPointF(69, 44),
                    QPointF(83, 60),
                    QPointF(97, 48),
                    QPointF(97, 72),
                    QPointF(3, 72),
                ]
            )
        )

        # Quelques zones enneigées
        painter.setBrush(neige)
        painter.drawPolygon(
            QPolygonF(
                [
                    QPointF(36, 47),
                    QPointF(42, 37),
                    QPointF(49, 48),
                    QPointF(45, 45),
                    QPointF(42, 48),
                    QPointF(40, 44),
                ]
            )
        )

        painter.drawPolygon(
            QPolygonF(
                [
                    QPointF(64, 51),
                    QPointF(69, 44),
                    QPointF(75, 53),
                    QPointF(71, 51),
                    QPointF(69, 54),
                ]
            )
        )

        # ----------------------------------------------------------------------
        # 3. Fjord
        # ----------------------------------------------------------------------

        painter.setBrush(eau)
        painter.drawRect(QRectF(3, 61, 94, 36))

        # Reflets sur l'eau
        painter.setPen(QPen(QColor("#B4CFCE"), 1.2))

        for x, y, largeur in [
            (5, 72, 17),
            (28, 78, 12),
            (70, 72, 20),
            (12, 87, 22),
            (67, 91, 18),
        ]:
            painter.drawLine(
                QPointF(x, y),
                QPointF(x + largeur, y),
            )

        # ----------------------------------------------------------------------
        # 4. Ponton et pilotis
        # ----------------------------------------------------------------------

        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(bois)

        # Pilotis
        for x in (45, 57, 72, 83):

            painter.drawPolygon(
                QPolygonF(
                    [
                        QPointF(x, 65),
                        QPointF(x + 3, 65),
                        QPointF(x + 2, 88),
                        QPointF(x, 88),
                    ]
                )
            )

        # Ponton horizontal
        painter.setBrush(bois_clair)
        painter.drawRect(QRectF(39, 62, 49, 4))

        painter.setPen(QPen(bois, 0.8))

        for x in (44, 54, 64, 74, 84):
            painter.drawLine(QPointF(x, 62), QPointF(x, 66))

        painter.setPen(Qt.PenStyle.NoPen)

        # ----------------------------------------------------------------------
        # 5. Cabane traditionnelle rouge
        # ----------------------------------------------------------------------

        # Façade
        painter.setBrush(rouge)
        painter.drawRect(QRectF(45, 36, 40, 27))

        # Pignon
        painter.setBrush(rouge_clair)
        painter.drawPolygon(
            QPolygonF(
                [
                    QPointF(42, 37),
                    QPointF(65, 20),
                    QPointF(88, 37),
                ]
            )
        )

        # Toit
        painter.setBrush(toit)
        painter.drawPolygon(
            QPolygonF(
                [
                    QPointF(39, 37),
                    QPointF(65, 17),
                    QPointF(91, 37),
                    QPointF(87, 39),
                    QPointF(65, 23),
                    QPointF(43, 39),
                ]
            )
        )

        # Façade avant
        painter.setBrush(rouge)
        painter.drawRect(QRectF(46, 37, 38, 25))

        # Planches verticales
        painter.setPen(QPen(QColor("#8D423A"), 0.7))

        for x in (50, 56, 62, 68, 74, 80):
            painter.drawLine(QPointF(x, 39), QPointF(x, 61))

        painter.setPen(Qt.PenStyle.NoPen)

        # Porte
        painter.setBrush(QColor("#68483D"))
        painter.drawRect(QRectF(61, 48, 9, 14))

        painter.setBrush(bois_clair)
        painter.drawEllipse(QRectF(67, 54, 1.5, 1.5))

        # Fenêtres blanches
        for x in (51, 74):

            painter.setBrush(blanc)
            painter.drawRect(QRectF(x, 42, 7, 8))

            painter.setBrush(QColor("#729BA5"))
            painter.drawRect(QRectF(x + 1, 43, 5, 6))

            painter.setPen(QPen(blanc, 0.8))
            painter.drawLine(
                QPointF(x + 3.5, 43),
                QPointF(x + 3.5, 49),
            )
            painter.drawLine(
                QPointF(x + 1, 46),
                QPointF(x + 6, 46),
            )
            painter.setPen(Qt.PenStyle.NoPen)

        # Cheminée
        painter.setBrush(toit)
        painter.drawRect(QRectF(75, 22, 5, 11))

        painter.setBrush(QColor("#76635A"))
        painter.drawRect(QRectF(74, 21, 7, 2))

        # ----------------------------------------------------------------------
        # 6. Petit drapeau norvégien
        # ----------------------------------------------------------------------

        painter.setBrush(blanc)
        painter.drawRect(QRectF(83, 29, 11, 7))

        painter.setBrush(QColor("#B84B4B"))
        painter.drawRect(QRectF(83, 29, 11, 7))

        painter.setBrush(blanc)
        painter.drawRect(QRectF(86, 29, 1.5, 7))
        painter.drawRect(QRectF(83, 31.5, 11, 1.5))

        painter.setBrush(QColor("#304B70"))
        painter.drawRect(QRectF(86.4, 29, 0.7, 7))
        painter.drawRect(QRectF(83, 31.8, 11, 0.7))

        # Mât
        painter.setPen(QPen(bois, 0.8))
        painter.drawLine(QPointF(83, 28), QPointF(83, 39))
        painter.setPen(Qt.PenStyle.NoPen)

        # ----------------------------------------------------------------------
        # 7. Séchoir à poissons
        # ----------------------------------------------------------------------

        # Structure en bois à gauche
        painter.setPen(QPen(bois, 1.5))
        painter.drawLine(QPointF(12, 54), QPointF(12, 76))
        painter.drawLine(QPointF(29, 54), QPointF(29, 76))
        painter.drawLine(QPointF(9, 54), QPointF(32, 54))
        painter.drawLine(QPointF(12, 59), QPointF(29, 59))

        # Poissons suspendus
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor("#D7C6A7"))

        for x in (15, 21, 27):

            painter.drawEllipse(QRectF(x - 1, 61, 3, 9))
            painter.drawPolygon(
                QPolygonF(
                    [
                        QPointF(x - 1, 62),
                        QPointF(x - 3, 60),
                        QPointF(x + 1, 61),
                    ]
                )
            )
            painter.drawPolygon(
                QPolygonF(
                    [
                        QPointF(x, 69),
                        QPointF(x - 2, 72),
                        QPointF(x + 2, 71),
                    ]
                )
            )

        # ----------------------------------------------------------------------
        # 8. Petit bateau de pêche
        # ----------------------------------------------------------------------

        # Coque
        painter.setBrush(QColor("#694C3D"))
        painter.drawPolygon(
            QPolygonF(
                [
                    QPointF(15, 82),
                    QPointF(43, 82),
                    QPointF(38, 89),
                    QPointF(20, 89),
                ]
            )
        )

        # Bord supérieur
        painter.setBrush(bois_clair)
        painter.drawRect(QRectF(17, 80, 26, 2))

        # Petite cabine
        painter.setBrush(blanc)
        painter.drawRect(QRectF(25, 74, 10, 6))

        painter.setBrush(QColor("#729BA5"))
        painter.drawRect(QRectF(27, 75, 6, 4))

        # Mât
        painter.setPen(QPen(bois, 1))
        painter.drawLine(QPointF(23, 73), QPointF(23, 82))
        painter.setPen(Qt.PenStyle.NoPen)

    finally:

        painter.restore()
