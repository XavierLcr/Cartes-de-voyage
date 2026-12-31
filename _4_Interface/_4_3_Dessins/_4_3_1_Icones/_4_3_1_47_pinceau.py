################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_3_Dessins/_4_3_1_Icones                                      #
# 4.3.1.47 – Icône du choix du thème                                           #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import QColor, QLinearGradient, QPainter, QPainterPath, QPen

# 1 -- Fonction de création de l'icône -----------------------------------------


def _dessiner_icone_pinceau(painter: QPainter, centre: QPointF, taille: float) -> None:
    """Un pinceau et le trait qu'il laisse."""

    painter.save()
    painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
    painter.translate(centre)
    painter.scale(taille, taille)
    painter.setPen(Qt.PenStyle.NoPen)

    # -- Trait de peinture -----------------------------------------------------
    trait = QPainterPath(QPointF(-0.36, 0.32))
    trait.cubicTo(-0.10, 0.14, 0.00, 0.44, 0.38, 0.28)
    peinture = QLinearGradient(-0.40, 0, 0.42, 0)
    for part, couleur in ((0.0, "#F08A98"), (0.5, "#A987E8"), (1.0, "#69C3DE")):
        peinture.setColorAt(part, QColor(couleur))
    painter.setPen(QPen(peinture, 0.17, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
    painter.setBrush(Qt.BrushStyle.NoBrush)
    painter.drawPath(trait)
    painter.setPen(Qt.PenStyle.NoPen)

    # -- Pinceau, posé au début du trait ---------------------------------------
    painter.translate(-0.33, 0.27)
    painter.rotate(47)
    manche = QPainterPath(QPointF(-0.055, -0.32))
    manche.cubicTo(-0.09, -0.55, -0.03, -0.80, 0.0, -0.88)
    manche.cubicTo(0.03, -0.80, 0.09, -0.55, 0.055, -0.32)
    painter.setBrush(QColor("#E9A24A"))
    painter.drawPath(manche)
    painter.setBrush(QColor("#CBD3E3"))
    painter.drawRect(QRectF(-0.075, -0.34, 0.15, 0.14))
    painter.setBrush(QColor("#A8B3CB"))
    painter.drawRect(QRectF(-0.075, -0.29, 0.15, 0.03))
    poils = QPainterPath(QPointF(-0.075, -0.20))
    poils.cubicTo(-0.13, -0.06, -0.05, 0.0, 0.0, 0.08)
    poils.cubicTo(0.05, 0.0, 0.13, -0.06, 0.075, -0.20)
    painter.setBrush(QColor("#E5607A"))
    painter.drawPath(poils)

    painter.restore()
