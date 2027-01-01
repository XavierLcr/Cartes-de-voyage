################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_3_Dessins/_4_3_1_Icones                                      #
# 4.3.1.38 – Icône des paramètres de publication                               #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import QColor, QLinearGradient, QPainter

# 1 -- Fonction de création de l'icône -----------------------------------------


def _dessiner_icone_imprimante(
    painter: QPainter, centre: QPointF, taille: float
) -> None:
    """Une imprimante dont sort une carte."""

    painter.save()
    painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
    painter.translate(centre)
    painter.scale(taille, taille)
    painter.setPen(Qt.PenStyle.NoPen)

    # -- Feuilles à imprimer ---------------------------------------------------
    painter.setBrush(QColor("#E9EEF9"))
    painter.drawRoundedRect(QRectF(-0.24, -0.44, 0.48, 0.32), 0.04, 0.04)
    painter.setBrush(QColor("#C9D4EE"))
    painter.drawRoundedRect(QRectF(-0.16, -0.36, 0.32, 0.04), 0.02, 0.02)
    painter.drawRoundedRect(QRectF(-0.16, -0.28, 0.22, 0.04), 0.02, 0.02)

    # -- Corps -----------------------------------------------------------------
    corps = QLinearGradient(0, -0.20, 0, 0.26)
    corps.setColorAt(0.0, QColor("#8A9BE4"))
    corps.setColorAt(1.0, QColor("#6377CE"))
    painter.setBrush(corps)
    painter.drawRoundedRect(QRectF(-0.46, -0.20, 0.92, 0.46), 0.10, 0.10)
    painter.setBrush(QColor("#FFD36B"))
    painter.drawEllipse(QPointF(0.32, -0.08), 0.045, 0.045)
    painter.setBrush(QColor("#3F4E96"))
    painter.drawRoundedRect(QRectF(-0.32, 0.04, 0.64, 0.10), 0.05, 0.05)

    # -- Carte imprimée --------------------------------------------------------
    feuille = QRectF(-0.26, 0.09, 0.52, 0.36)
    painter.setBrush(QColor("#FFFFFF"))
    painter.drawRoundedRect(feuille, 0.03, 0.03)
    painter.fillRect(feuille.adjusted(0.05, 0.03, -0.05, -0.05), QColor("#A9DFEE"))
    painter.setBrush(QColor("#5DBFA5"))
    painter.drawEllipse(QPointF(-0.09, 0.24), 0.09, 0.075)
    painter.setBrush(QColor("#F6B77C"))
    painter.drawEllipse(QPointF(0.10, 0.29), 0.08, 0.07)

    painter.restore()
