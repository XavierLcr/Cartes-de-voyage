################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_3_Dessins/_4_3_1_Icones                                      #
# 4.3.1.49 – Icône du style de l'application                                   #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import QColor, QPainter, QPainterPath, QPen

# 1 -- Fonction de création de l'icône -----------------------------------------


def _dessiner_icone_fenetre_coloree(
    painter: QPainter, centre: QPointF, taille: float
) -> None:
    """Une fenêtre aux couleurs des cartes."""

    painter.save()
    painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
    painter.translate(centre)
    painter.scale(taille, taille)
    painter.setPen(Qt.PenStyle.NoPen)

    fenetre = QPainterPath()
    fenetre.addRoundedRect(QRectF(-0.45, -0.38, 0.90, 0.76), 0.10, 0.10)
    painter.setBrush(QColor("#F6F8FD"))
    painter.drawPath(fenetre)

    # -- Barre du haut et ses boutons ------------------------------------------
    barre = QPainterPath()
    barre.addRect(QRectF(-0.5, -0.4, 1.0, 0.21))
    painter.setBrush(QColor("#7D8FDD"))
    painter.drawPath(fenetre.intersected(barre))
    painter.setBrush(QColor("#FFFFFF"))
    for x in (-0.35, -0.24, -0.13):
        painter.drawEllipse(QPointF(x, -0.285), 0.035, 0.035)

    # -- Éléments colorés ------------------------------------------------------
    for x, y, l, h, couleur in (
        (-0.36, -0.10, 0.22, 0.39, "#6CC5B0"),
        (-0.08, -0.10, 0.44, 0.16, "#F6B77C"),
        (-0.08, 0.13, 0.19, 0.16, "#EE8390"),
        (0.17, 0.13, 0.19, 0.16, "#B08BE8"),
    ):
        painter.setBrush(QColor(couleur))
        painter.drawRoundedRect(QRectF(x, y, l, h), 0.045, 0.045)

    painter.setBrush(Qt.BrushStyle.NoBrush)
    painter.setPen(QPen(QColor("#7D8FDD"), 0.035))
    painter.drawPath(fenetre)

    painter.restore()
