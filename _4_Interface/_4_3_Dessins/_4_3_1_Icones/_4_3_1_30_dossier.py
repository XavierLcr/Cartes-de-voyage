################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_3_Dessins/_4_3_1_Icones                                      #
# 4.3.1.30 – Icône du dossier des cartes                                       #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import QColor, QLinearGradient, QPainter, QPainterPath


# 1 -- Fonction de création de l'icône -----------------------------------------


def _dessiner_icone_dossier(painter: QPainter, centre: QPointF, taille: float) -> None:
    """Icône "dossier des cartes" : un dossier jaune d'où dépasse une carte."""

    painter.save()
    painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
    painter.translate(centre)
    painter.scale(taille, taille)
    painter.setPen(Qt.PenStyle.NoPen)

    # -- Dos du dossier, avec son onglet -------------------------------------------
    painter.setBrush(QColor("#E29A2D"))
    painter.drawRoundedRect(QRectF(-0.45, -0.26, 0.90, 0.62), 0.07, 0.07)
    painter.drawRoundedRect(QRectF(-0.45, -0.37, 0.36, 0.24), 0.07, 0.07)

    # -- Carte coloriée, un peu inclinée -------------------------------------------
    painter.save()
    painter.rotate(-5)
    carte = QPainterPath()
    carte.addRoundedRect(QRectF(-0.27, -0.42, 0.62, 0.50), 0.05, 0.05)
    painter.setClipPath(carte)
    for gauche, couleur in ((-0.27, "#4CC3DD"), (-0.06, "#8D7BEA"), (0.15, "#F07C82")):
        painter.fillRect(QRectF(gauche, -0.42, 0.23, 0.50), QColor(couleur))
    painter.restore()

    # -- Devant du dossier ---------------------------------------------------------
    devant = QPainterPath(QPointF(-0.45, -0.08))
    devant.quadTo(-0.45, -0.14, -0.39, -0.14)
    devant.lineTo(0.39, -0.14)
    devant.quadTo(0.45, -0.14, 0.45, -0.08)
    devant.lineTo(0.45, 0.31)
    devant.quadTo(0.45, 0.38, 0.38, 0.38)
    devant.lineTo(-0.38, 0.38)
    devant.quadTo(-0.45, 0.38, -0.45, 0.31)
    devant.closeSubpath()
    volume = QLinearGradient(0, -0.14, 0, 0.38)
    volume.setColorAt(0.0, QColor("#FFD978"))
    volume.setColorAt(1.0, QColor("#F6B63F"))
    painter.setBrush(volume)
    painter.drawPath(devant)

    painter.restore()
