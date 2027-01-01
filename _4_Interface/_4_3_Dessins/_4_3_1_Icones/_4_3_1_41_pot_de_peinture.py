################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_3_Dessins/_4_3_1_Icones                                      #
# 4.3.1.41 – Icône de la couleur de l'arrière-plan                             #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import QColor, QLinearGradient, QPainter, QPainterPath, QPen

# 1 -- Fonction de création de l'icône -----------------------------------------


def _dessiner_icone_pot_de_peinture(
    painter: QPainter, centre: QPointF, taille: float
) -> None:
    """Un pot dont la peinture bleue déborde."""

    painter.save()
    painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
    painter.translate(centre)
    painter.scale(taille, taille)
    painter.setPen(Qt.PenStyle.NoPen)

    # -- Anse ------------------------------------------------------------------
    painter.setBrush(Qt.BrushStyle.NoBrush)
    painter.setPen(QPen(QColor("#8993AF"), 0.05))
    painter.drawArc(QRectF(-0.32, -0.46, 0.64, 0.62), 0, 180 * 16)
    painter.setPen(Qt.PenStyle.NoPen)

    # -- Pot -------------------------------------------------------------------
    pot = QPainterPath(QPointF(-0.37, -0.14))
    pot.lineTo(0.37, -0.14)
    pot.lineTo(0.31, 0.36)
    pot.quadTo(0.0, 0.50, -0.31, 0.36)
    pot.closeSubpath()
    metal = QLinearGradient(-0.37, 0, 0.37, 0)
    for part, couleur in ((0.0, "#C3CCE0"), (0.35, "#EEF2F9"), (1.0, "#A9B4CF")):
        metal.setColorAt(part, QColor(couleur))
    painter.setBrush(metal)
    painter.drawPath(pot)

    # -- Peinture --------------------------------------------------------------
    coulures = QPainterPath(QPointF(-0.37, -0.15))
    coulures.lineTo(-0.35, 0.06)
    coulures.cubicTo(-0.34, 0.14, -0.23, 0.14, -0.23, 0.04)
    coulures.cubicTo(-0.22, -0.03, -0.13, -0.03, -0.12, 0.05)
    coulures.lineTo(-0.11, 0.20)
    coulures.cubicTo(-0.10, 0.28, 0.02, 0.28, 0.03, 0.20)
    coulures.lineTo(0.04, 0.06)
    coulures.cubicTo(0.05, 0.00, 0.14, 0.00, 0.15, 0.06)
    coulures.cubicTo(0.17, 0.14, 0.33, 0.14, 0.35, 0.02)
    coulures.lineTo(0.37, -0.15)
    coulures.closeSubpath()
    painter.setBrush(QColor("#5C8AE0"))
    painter.drawPath(coulures)
    painter.setBrush(QColor("#EEF2F9"))
    painter.drawEllipse(QPointF(0, -0.14), 0.385, 0.115)
    painter.setBrush(QColor("#86ACF0"))
    painter.drawEllipse(QPointF(0, -0.135), 0.33, 0.085)

    painter.restore()
