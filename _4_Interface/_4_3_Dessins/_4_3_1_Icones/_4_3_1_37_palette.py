################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_3_Dessins/_4_3_1_Icones                                      #
# 4.3.1.37 – Icône des paramètres esthétiques                                  #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import QColor, QLinearGradient, QPainter, QPainterPath

# 1 -- Fonction de création de l'icône -----------------------------------------


def _dessiner_icone_palette(painter: QPainter, centre: QPointF, taille: float) -> None:
    """Une palette de peintre et son pinceau."""

    painter.save()
    painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
    painter.translate(centre)
    painter.scale(taille, taille)
    painter.setPen(Qt.PenStyle.NoPen)

    # -- Palette en bois clair -------------------------------------------------
    palette = QPainterPath(QPointF(0.02, -0.36))
    palette.cubicTo(-0.30, -0.38, -0.47, -0.15, -0.46, 0.07)
    palette.cubicTo(-0.44, 0.34, -0.12, 0.44, 0.10, 0.38)
    palette.cubicTo(0.24, 0.34, 0.12, 0.20, 0.20, 0.12)
    palette.cubicTo(0.28, 0.04, 0.46, 0.14, 0.45, -0.04)
    palette.cubicTo(0.43, -0.25, 0.24, -0.35, 0.02, -0.36)
    bois = QLinearGradient(0, -0.38, 0, 0.42)
    bois.setColorAt(0.0, QColor("#F3CD9B"))
    bois.setColorAt(1.0, QColor("#DDA468"))
    painter.setBrush(bois)
    painter.drawPath(palette)

    # -- Couleurs --------------------------------------------------------------
    for x, y, rayon, couleur in (
        (-0.26, 0.08, 0.085, "#5B8FE0"),
        (-0.20, -0.14, 0.085, "#56BFA6"),
        (0.02, -0.22, 0.080, "#F5C04E"),
        (0.23, -0.14, 0.080, "#EE7B86"),
        (-0.08, 0.24, 0.085, "#A57FE3"),
    ):
        painter.setBrush(QColor(couleur))
        painter.drawEllipse(QPointF(x, y), rayon, rayon * 0.92)

    # -- Pinceau ---------------------------------------------------------------
    painter.translate(0.17, 0.10)
    painter.rotate(38)
    painter.setBrush(QColor("#6C78C9"))
    painter.drawRoundedRect(QRectF(-0.035, -0.50, 0.07, 0.42), 0.035, 0.035)
    painter.setBrush(QColor("#D8DEEA"))
    painter.drawRect(QRectF(-0.045, -0.10, 0.09, 0.09))
    poils = QPainterPath(QPointF(-0.05, -0.01))
    poils.cubicTo(-0.09, 0.08, -0.03, 0.12, 0.0, 0.20)
    poils.cubicTo(0.03, 0.12, 0.09, 0.08, 0.05, -0.01)
    painter.setBrush(QColor("#E5607A"))
    painter.drawPath(poils)

    painter.restore()
