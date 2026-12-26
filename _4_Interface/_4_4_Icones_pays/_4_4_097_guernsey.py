################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.097 – Guernesey                                                         #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import QColor, QPainter, QPolygonF, QPainterPath

# 1 -- Fonction de création du dessin ------------------------------------------


def draw_guernsey_icon(painter: QPainter, centre: QPointF, taille: float):
    """Chapelle de Guernesey ornée de mosaïques, avec mer et végétation."""

    painter.save()

    try:

        # Mise à l'échelle
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)

        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        # Palette
        ciel = QColor("#B9D7DC")
        mer = QColor("#77B4C0")
        sable = QColor("#D8C6A5")
        pierre = QColor("#E8D8B9")
        contour = QColor("#806C56")
        bleu = QColor("#315B78")

        mosaiques = [
            "#315D83",
            "#477F9B",
            "#D5A75F",
            "#E6C99A",
            "#A84E43",
            "#D87555",
            "#718D72",
            "#A9B6A0",
            "#E9E0CA",
            "#8C6D85",
            "#D7B94F",
        ]

        # 1. Décor --------------------------------------------------------------

        painter.fillRect(QRectF(0, 0, 100, 100), ciel)

        # Quelques nuages
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor("#F4EBDD"))
        painter.drawEllipse(QRectF(7, 12, 19, 6))
        painter.drawEllipse(QRectF(13, 9, 12, 8))
        painter.drawEllipse(QRectF(76, 17, 18, 5))
        painter.drawEllipse(QRectF(81, 14, 10, 7))

        # Mer et horizon
        painter.setBrush(mer)
        painter.drawRect(QRectF(0, 66, 100, 34))

        painter.setPen(QColor("#A5D0D0"))
        painter.drawLine(QPointF(0, 72), QPointF(100, 72))
        painter.drawLine(QPointF(0, 78), QPointF(100, 78))

        # Petite côte à gauche
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor("#A9B9A2"))
        painter.drawPolygon(
            QPolygonF(
                [
                    QPointF(0, 61),
                    QPointF(9, 58),
                    QPointF(17, 62),
                    QPointF(20, 67),
                    QPointF(0, 67),
                ]
            )
        )

        # Sol
        painter.setBrush(QColor("#91A47B"))
        painter.drawRect(QRectF(0, 86, 100, 14))

        # 2. Silhouette de la chapelle ------------------------------------------

        # Murs principaux
        painter.setPen(QColor("#79664F"))
        painter.setBrush(pierre)
        painter.drawRect(QRectF(20, 43, 60, 49))

        # Pignon triangulaire
        pignon = QPolygonF([QPointF(17, 45), QPointF(50, 23), QPointF(83, 45)])
        painter.drawPolygon(pignon)

        # Toiture
        painter.setPen(QColor("#725B47"))
        painter.setBrush(QColor("#A98D6C"))
        painter.drawPolygon(
            QPolygonF(
                [
                    QPointF(13, 45),
                    QPointF(50, 20),
                    QPointF(87, 45),
                    QPointF(83, 49),
                    QPointF(50, 26),
                    QPointF(17, 49),
                ]
            )
        )

        # 3. Mosaïques de la façade ---------------------------------------------

        mosaiques = [
            "#315D83",
            "#477F9B",
            "#D5A75F",
            "#E6C99A",
            "#A84E43",
            "#D87555",
            "#718D72",
            "#A9B6A0",
            "#E9E0CA",
            "#8C6D85",
            "#D7B94F",
            "#55718C",
            "#C18B65",
            "#B5C5B0",
            "#D9B6A0",
            "#7896A0",
            "#E2C77E",
            "#A65B51",
            "#66836D",
            "#E6D8BE",
        ]

        # Silhouette générale de la chapelle
        silhouette = QPolygonF(
            [
                QPointF(17, 45),
                QPointF(50, 20),
                QPointF(83, 45),
                QPointF(80, 92),
                QPointF(20, 92),
            ]
        )

        # Petites pièces de mosaïque disposées en quinconce
        pas_x = 3.8
        pas_y = 3.5

        ligne = 0

        y = 23.0

        while y < 91:

            decalage = (ligne % 2) * (pas_x / 2)
            colonne = 0
            x = 19.0 + decalage

            while x < 82:

                # Légère variation déterministe des dimensions
                variation = (ligne * 17 + colonne * 13) % 7

                largeur = 2.8 + variation * 0.13
                hauteur = 2.5 + (variation % 4) * 0.15

                # Centre du fragment
                cx = x + largeur / 2
                cy = y + hauteur / 2

                # On ne dessine que dans la silhouette de la chapelle
                if silhouette.containsPoint(QPointF(cx, cy), Qt.FillRule.OddEvenFill):

                    # Irrégularité des quatre coins
                    j1 = ((ligne * 11 + colonne * 7) % 5) * 0.15
                    j2 = ((ligne * 3 + colonne * 9) % 5) * 0.15

                    fragment = QPolygonF(
                        [
                            QPointF(x + j1, y + j2),
                            QPointF(x + largeur - j2, y + j1),
                            QPointF(x + largeur - j1, y + hauteur - j2),
                            QPointF(x + j2, y + hauteur - j1),
                        ]
                    )

                    # Alternance des couleurs pour éviter les répétitions
                    index = (ligne * 7 + colonne * 11 + (ligne * colonne) % 13) % len(
                        mosaiques
                    )

                    couleur = QColor(mosaiques[index])

                    painter.setPen(QColor("#A58D70"))
                    painter.setBrush(couleur)
                    painter.drawPolygon(fragment)

                x += pas_x
                colonne += 1

            y += pas_y
            ligne += 1

        # Contour général de la chapelle pour retrouver une silhouette nette
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.setPen(QColor("#806A50"))
        painter.drawPolygon(silhouette)

        # 4. Clocher ------------------------------------------------------------

        painter.setPen(QColor("#806A50"))
        painter.setBrush(pierre)
        painter.drawRoundedRect(QRectF(40, 13, 20, 18), 4, 4)

        # Toit du clocher
        painter.setBrush(QColor("#A98D6C"))
        painter.drawPolygon(
            QPolygonF([QPointF(37, 15), QPointF(50, 5), QPointF(63, 15)])
        )

        # Petite cloche
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor("#514F49"))
        painter.drawEllipse(QRectF(46, 19, 8, 8))
        painter.drawRect(QRectF(45, 25, 10, 2))

        # Croix au sommet
        painter.setPen(QColor("#806A50"))
        painter.setBrush(QColor("#E9D9B9"))
        painter.drawRoundedRect(QRectF(48.5, 1, 3, 10), 1, 1)
        painter.drawRoundedRect(QRectF(45, 4, 10, 2.5), 1, 1)

        # 5. Porte principale ----------------------------------------------------

        # Encadrement en pierre
        painter.setPen(QColor("#9B8061"))
        painter.setBrush(QColor("#EAD9B8"))
        painter.drawRoundedRect(QRectF(38, 67, 24, 26), 12, 12)

        # Porte bleue
        painter.setPen(QColor("#263F52"))
        painter.setBrush(bleu)
        painter.drawRoundedRect(QRectF(41, 71, 18, 22), 9, 9)

        # Panneaux de la porte
        painter.setPen(QColor("#54758A"))
        painter.drawLine(QPointF(50, 73), QPointF(50, 91))
        painter.drawLine(QPointF(44, 82), QPointF(56, 82))

        # Poignée
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor("#D6B56E"))
        painter.drawEllipse(QRectF(55, 82, 1.8, 1.8))

        # 6. Fenêtre ronde -------------------------------------------------------

        painter.setPen(QColor("#9B8061"))
        painter.setBrush(QColor("#EAD9B8"))
        painter.drawEllipse(QRectF(43, 31, 14, 14))

        painter.setPen(QColor("#36566A"))
        painter.setBrush(QColor("#527D91"))
        painter.drawEllipse(QRectF(45, 33, 10, 10))

        painter.setPen(QColor("#E8D8B9"))
        painter.drawLine(QPointF(50, 33), QPointF(50, 43))
        painter.drawLine(QPointF(45, 38), QPointF(55, 38))

        # 7. Coquillages décoratifs ---------------------------------------------

        painter.setPen(QColor("#B18A60"))
        painter.setBrush(QColor("#F0D8AD"))

        coquillages = [(29, 61), (71, 61), (29, 77), (71, 77)]

        for x, y in coquillages:

            coquillage = QPainterPath()
            coquillage.moveTo(x - 3, y + 2)
            coquillage.quadTo(x - 3, y - 3, x, y - 4)
            coquillage.quadTo(x + 3, y - 3, x + 3, y + 2)
            coquillage.quadTo(x, y + 4, x - 3, y + 2)

            painter.drawPath(coquillage)

            painter.drawLine(QPointF(x, y - 3), QPointF(x, y + 2))

        # 8. Végétation ---------------------------------------------------------

        painter.setPen(Qt.PenStyle.NoPen)

        # Buissons
        painter.setBrush(QColor("#617D5B"))
        painter.drawEllipse(QRectF(4, 82, 17, 10))
        painter.drawEllipse(QRectF(79, 82, 17, 10))

        # Petites fleurs
        fleurs = [
            (10, 82, "#D98CA1"),
            (16, 86, "#E8B5C4"),
            (85, 84, "#D6A0BE"),
            (91, 87, "#E5C0D0"),
        ]

        for x, y, couleur in fleurs:

            painter.setBrush(QColor(couleur))

            for dx, dy in [(0, -2), (2, 0), (0, 2), (-2, 0)]:
                painter.drawEllipse(QRectF(x + dx - 1, y + dy - 1, 2, 2))

            painter.setBrush(QColor("#E7C36E"))
            painter.drawEllipse(QRectF(x - 1, y - 1, 2, 2))

    finally:
        painter.restore()
