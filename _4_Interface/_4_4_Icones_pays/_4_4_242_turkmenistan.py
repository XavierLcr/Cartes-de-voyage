################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.242 – Turkménistan                                                       #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import QColor, QPainter, QPolygonF, QPainterPath

# 1 -- Fonction de création du dessin ------------------------------------------


def draw_turkmenistan_icon(painter: QPainter, centre: QPointF, taille: float):

    painter.save()

    try:

        # Repère local de 100 x 100
        painter.translate(centre.x() - taille / 2, centre.y() - taille / 2)
        painter.scale(taille / 100, taille / 100)

        # Palette
        ciel = QColor("#26394B")
        ciel_clair = QColor("#526273")
        sable = QColor("#C69A62")
        sable_clair = QColor("#DDB77E")
        sable_fonce = QColor("#8D6346")
        roche = QColor("#59483D")
        roche_claire = QColor("#80634A")

        # Fond transparent : ciel et horizon
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(ciel)
        painter.drawRect(QRectF(0, 0, 100, 100))

        # Lueur crépusculaire à l'horizon
        painter.setBrush(ciel_clair)
        painter.drawEllipse(QRectF(15, 25, 70, 38))

        painter.setBrush(QColor("#D69A62"))
        painter.drawEllipse(QRectF(29, 42, 42, 17))

        # Dunes à l'arrière-plan
        dunes = QPainterPath()
        dunes.moveTo(0, 61)
        dunes.cubicTo(20, 45, 34, 51, 49, 61)
        dunes.cubicTo(68, 47, 83, 49, 100, 59)
        dunes.lineTo(100, 100)
        dunes.lineTo(0, 100)
        dunes.closeSubpath()

        painter.setBrush(QColor("#A87950"))
        painter.drawPath(dunes)

        # Sol désertique au premier plan
        sol = QPainterPath()
        sol.moveTo(0, 73)
        sol.cubicTo(20, 65, 34, 68, 50, 72)
        sol.cubicTo(70, 65, 85, 67, 100, 73)
        sol.lineTo(100, 100)
        sol.lineTo(0, 100)
        sol.closeSubpath()

        painter.setBrush(sable)
        painter.drawPath(sol)

        # Ombre sous le cratère
        painter.setBrush(QColor("#604A3C"))
        painter.drawEllipse(QRectF(7, 51, 86, 43))

        # Lèvre extérieure du cratère
        painter.setBrush(sable_fonce)
        painter.drawEllipse(QRectF(10, 36, 80, 48))

        # Relief rocheux irrégulier autour du cratère
        contour = QPainterPath()
        contour.moveTo(11, 59)
        contour.lineTo(17, 47)
        contour.lineTo(27, 43)
        contour.lineTo(35, 38)
        contour.lineTo(45, 40)
        contour.lineTo(54, 35)
        contour.lineTo(65, 40)
        contour.lineTo(77, 42)
        contour.lineTo(86, 50)
        contour.lineTo(91, 62)
        contour.lineTo(86, 75)
        contour.lineTo(74, 81)
        contour.lineTo(58, 84)
        contour.lineTo(40, 83)
        contour.lineTo(24, 79)
        contour.lineTo(14, 71)
        contour.closeSubpath()

        painter.setBrush(roche)
        painter.drawPath(contour)

        # Couronne intérieure du cratère
        painter.setBrush(QColor("#A96B3F"))
        painter.drawEllipse(QRectF(18, 44, 64, 34))

        # Intérieur incandescent
        painter.setBrush(QColor("#D65A27"))
        painter.drawEllipse(QRectF(22, 47, 56, 27))

        # Noyau de flammes
        feu = QPainterPath()
        feu.moveTo(23, 64)
        feu.cubicTo(28, 55, 30, 50, 36, 54)
        feu.cubicTo(37, 45, 43, 43, 47, 55)
        feu.cubicTo(52, 39, 59, 45, 60, 55)
        feu.cubicTo(67, 48, 73, 55, 77, 64)
        feu.cubicTo(65, 72, 35, 74, 23, 64)
        feu.closeSubpath()

        painter.setBrush(QColor("#F18B32"))
        painter.drawPath(feu)

        # Grandes langues de feu
        flammes = [
            [(28, 63), (32, 52), (37, 60), (38, 67)],
            [(39, 64), (43, 48), (48, 59), (49, 68)],
            [(50, 63), (57, 46), (61, 58), (61, 68)],
            [(62, 65), (68, 53), (73, 62), (70, 69)],
        ]

        couleurs_flammes = [
            "#F6B443",
            "#FFD36A",
            "#FFE08A",
            "#F4A13A",
        ]

        for points, couleur in zip(flammes, couleurs_flammes):

            painter.setBrush(QColor(couleur))
            painter.drawPolygon(QPolygonF([QPointF(x, y) for x, y in points]))

        # Points de combustion au fond
        painter.setBrush(QColor("#FFF0B0"))

        for x, y, r in [
            (34, 64, 2),
            (44, 67, 2.5),
            (56, 65, 2),
            (66, 66, 1.8),
            (49, 58, 2),
        ]:
            painter.drawEllipse(QRectF(x - r, y - r, 2 * r, 2 * r))

        # Reflets orangés sur la lèvre rocheuse
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.setPen(QColor("#D88B4E"))
        painter.drawArc(QRectF(16, 43, 68, 35), 15 * 16, 150 * 16)

        # Quelques reliefs et cailloux au premier plan
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(roche_claire)

        painter.drawPolygon(
            QPolygonF(
                [
                    QPointF(9, 83),
                    QPointF(17, 76),
                    QPointF(23, 83),
                    QPointF(19, 88),
                    QPointF(10, 88),
                ]
            )
        )

        painter.drawPolygon(
            QPolygonF(
                [
                    QPointF(77, 84),
                    QPointF(85, 77),
                    QPointF(93, 85),
                    QPointF(89, 90),
                    QPointF(80, 89),
                ]
            )
        )

        # Petites traces de sable
        painter.setPen(QColor("#E2BD88"))
        painter.drawLine(QPointF(5, 94), QPointF(17, 92))
        painter.drawLine(QPointF(79, 96), QPointF(94, 94))
        painter.drawLine(QPointF(23, 97), QPointF(30, 96))

    finally:
        painter.restore()
