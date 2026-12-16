################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.150 – Mongolie                                                           #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import QColor, QPainter, QPolygonF, QPainterPath, QPen

# 1 -- Fonction de création du dessin ------------------------------------------


def draw_mongolia_icon(
    painter: QPainter,
    centre: QPointF,
    taille: float,
):
    """Dessine une yourte mongole et un cheval dans la steppe."""

    painter.save()

    try:

        # Repère local
        x = centre.x() - taille / 2
        y = centre.y() - taille / 2

        def pt(px, py):
            return QPointF(
                x + px * taille,
                y + py * taille,
            )

        def rect(x1, y1, x2, y2):
            return QRectF(pt(x1, y1), pt(x2, y2))

        def polygone(points):
            return QPolygonF([pt(px, py) for px, py in points])

        def ligne(points, couleur, epaisseur):
            pen = QPen(QColor(couleur))
            pen.setWidthF(taille * epaisseur)
            pen.setCapStyle(Qt.PenCapStyle.RoundCap)
            pen.setJoinStyle(Qt.PenJoinStyle.RoundJoin)
            painter.setPen(pen)
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.drawPolyline(polygone(points))

        # ----------------------------------------------------------------------
        # 1. Paysage et montagnes
        # ----------------------------------------------------------------------

        painter.setPen(Qt.PenStyle.NoPen)

        # Soleil
        painter.setBrush(QColor("#E8BE79"))
        painter.drawEllipse(rect(0.73, 0.09, 0.89, 0.25))

        # Montagnes lointaines
        painter.setBrush(QColor("#A6B6A1"))
        painter.drawPolygon(
            polygone(
                [
                    (0.00, 0.59),
                    (0.20, 0.31),
                    (0.36, 0.51),
                    (0.54, 0.34),
                    (0.77, 0.58),
                    (1.00, 0.42),
                    (1.00, 0.88),
                    (0.00, 0.88),
                ]
            )
        )

        # Crêtes plus claires
        painter.setBrush(QColor("#D7DCC8"))
        painter.drawPolygon(
            polygone(
                [
                    (0.12, 0.42),
                    (0.20, 0.31),
                    (0.29, 0.42),
                    (0.23, 0.40),
                    (0.20, 0.44),
                ]
            )
        )

        painter.drawPolygon(
            polygone(
                [
                    (0.44, 0.43),
                    (0.54, 0.34),
                    (0.66, 0.48),
                    (0.56, 0.43),
                    (0.53, 0.46),
                ]
            )
        )

        # Steppe
        painter.setBrush(QColor("#A5B487"))
        painter.drawPolygon(
            polygone(
                [
                    (0.00, 0.70),
                    (0.22, 0.63),
                    (0.45, 0.69),
                    (0.69, 0.62),
                    (1.00, 0.70),
                    (1.00, 1.00),
                    (0.00, 1.00),
                ]
            )
        )

        # ----------------------------------------------------------------------
        # 2. Cheval mongol en arrière-plan
        # ----------------------------------------------------------------------

        # Corps
        painter.setBrush(QColor("#916044"))
        painter.drawEllipse(rect(0.07, 0.57, 0.38, 0.77))

        # Poitrail
        painter.drawPolygon(
            polygone(
                [
                    (0.31, 0.61),
                    (0.39, 0.55),
                    (0.43, 0.65),
                    (0.37, 0.76),
                    (0.30, 0.72),
                ]
            )
        )

        # Encolure
        painter.drawPolygon(
            polygone(
                [
                    (0.34, 0.61),
                    (0.39, 0.48),
                    (0.45, 0.45),
                    (0.48, 0.50),
                    (0.43, 0.68),
                ]
            )
        )

        # Tête
        painter.setBrush(QColor("#80533E"))
        painter.drawPolygon(
            polygone(
                [
                    (0.42, 0.48),
                    (0.45, 0.40),
                    (0.49, 0.43),
                    (0.51, 0.49),
                    (0.47, 0.53),
                ]
            )
        )

        # Oreilles
        painter.setBrush(QColor("#684535"))
        painter.drawPolygon(
            polygone(
                [
                    (0.44, 0.43),
                    (0.43, 0.36),
                    (0.47, 0.42),
                ]
            )
        )

        painter.drawPolygon(
            polygone(
                [
                    (0.48, 0.43),
                    (0.50, 0.37),
                    (0.51, 0.46),
                ]
            )
        )

        # Crinière
        painter.setBrush(QColor("#49382F"))
        painter.drawPolygon(
            polygone(
                [
                    (0.39, 0.49),
                    (0.40, 0.44),
                    (0.44, 0.41),
                    (0.46, 0.47),
                    (0.43, 0.54),
                ]
            )
        )

        # Queue
        painter.setBrush(QColor("#49382F"))
        painter.drawPolygon(
            polygone(
                [
                    (0.09, 0.61),
                    (0.04, 0.60),
                    (0.01, 0.72),
                    (0.07, 0.70),
                    (0.13, 0.65),
                ]
            )
        )

        # Jambes
        painter.setBrush(QColor("#80533E"))

        for points in [
            [(0.13, 0.70), (0.18, 0.70), (0.17, 0.91), (0.12, 0.91)],
            [(0.22, 0.71), (0.27, 0.71), (0.29, 0.91), (0.24, 0.91)],
            [(0.32, 0.69), (0.36, 0.69), (0.36, 0.90), (0.31, 0.90)],
        ]:
            painter.drawPolygon(polygone(points))

        # Sabots
        painter.setBrush(QColor("#49382F"))
        painter.drawRect(rect(0.115, 0.89, 0.175, 0.92))
        painter.drawRect(rect(0.235, 0.89, 0.295, 0.92))
        painter.drawRect(rect(0.305, 0.88, 0.365, 0.91))

        # Œil
        painter.setBrush(QColor("#342C27"))
        painter.drawEllipse(rect(0.475, 0.46, 0.488, 0.473))

        # ----------------------------------------------------------------------
        # 3. Yourte traditionnelle
        # ----------------------------------------------------------------------

        # Ombre au sol
        painter.setBrush(QColor("#879A70"))
        painter.drawEllipse(rect(0.36, 0.84, 0.96, 0.95))

        # Corps de la yourte
        painter.setPen(QPen(QColor("#9E8A6D"), taille * 0.009))
        painter.setBrush(QColor("#F0E6D0"))
        painter.drawRoundedRect(
            rect(0.40, 0.53, 0.92, 0.88),
            taille * 0.045,
            taille * 0.045,
        )

        # Partie éclairée
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor("#FAF3E4"))
        painter.drawRect(rect(0.43, 0.58, 0.65, 0.85))

        # Bandeau supérieur
        painter.setBrush(QColor("#B99B70"))
        painter.drawRect(rect(0.41, 0.53, 0.91, 0.59))

        # Décoration du bandeau
        painter.setPen(QPen(QColor("#80664C"), taille * 0.009))

        for px in (0.47, 0.55, 0.63, 0.71, 0.79, 0.87):
            painter.drawLine(pt(px, 0.54), pt(px, 0.58))

        # Porte en bois
        painter.setPen(QPen(QColor("#78543D"), taille * 0.012))
        painter.setBrush(QColor("#A87853"))
        painter.drawRoundedRect(
            rect(0.65, 0.65, 0.81, 0.89),
            taille * 0.035,
            taille * 0.035,
        )

        # Encadrement de la porte
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.setPen(QPen(QColor("#E4C79F"), taille * 0.012))
        painter.drawRoundedRect(
            rect(0.67, 0.67, 0.79, 0.88),
            taille * 0.025,
            taille * 0.025,
        )

        # Motif décoratif sur la porte
        painter.setPen(QPen(QColor("#E2BD8D"), taille * 0.012))
        painter.drawLine(pt(0.73, 0.69), pt(0.73, 0.85))
        painter.drawLine(pt(0.69, 0.77), pt(0.77, 0.77))

        # ----------------------------------------------------------------------
        # 4. Toit arrondi de la yourte
        # ----------------------------------------------------------------------

        painter.setPen(QPen(QColor("#9E8A6D"), taille * 0.009))
        painter.setBrush(QColor("#DCCBAA"))

        toit = QPainterPath()
        toit.moveTo(pt(0.40, 0.55))
        toit.cubicTo(
            pt(0.41, 0.43),
            pt(0.54, 0.36),
            pt(0.66, 0.36),
        )
        toit.cubicTo(
            pt(0.79, 0.36),
            pt(0.90, 0.43),
            pt(0.92, 0.55),
        )
        toit.closeSubpath()

        painter.drawPath(toit)

        # Partie supérieure du toit
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor("#F2E6CF"))
        painter.drawEllipse(rect(0.54, 0.33, 0.78, 0.43))

        # Ouverture circulaire traditionnelle (toono)
        painter.setPen(QPen(QColor("#A88A61"), taille * 0.012))
        painter.setBrush(QColor("#AFC2B4"))
        painter.drawEllipse(rect(0.61, 0.345, 0.71, 0.405))

        # Petite structure supérieure
        painter.setPen(QPen(QColor("#A88A61"), taille * 0.009))
        painter.drawLine(pt(0.66, 0.35), pt(0.66, 0.40))
        painter.drawLine(pt(0.62, 0.375), pt(0.70, 0.375))

        # ----------------------------------------------------------------------
        # 5. Végétation au premier plan
        # ----------------------------------------------------------------------

        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor("#738C5F"))

        for px, py in [
            (0.10, 0.91),
            (0.30, 0.95),
            (0.43, 0.96),
            (0.91, 0.94),
            (0.97, 0.89),
        ]:
            painter.drawPolygon(
                polygone(
                    [
                        (px, py),
                        (px - 0.025, py - 0.08),
                        (px + 0.005, py - 0.035),
                        (px + 0.025, py - 0.09),
                        (px + 0.018, py),
                    ]
                )
            )

        # Quelques fleurs sauvages
        for px, py, couleur in [
            (0.24, 0.94, "#E4C16E"),
            (0.36, 0.97, "#E6E0D0"),
            (0.94, 0.96, "#D98C76"),
        ]:

            painter.setBrush(QColor(couleur))
            painter.drawEllipse(
                QRectF(
                    pt(px - 0.018, py - 0.018),
                    pt(px + 0.018, py + 0.018),
                )
            )

    finally:
        painter.restore()
