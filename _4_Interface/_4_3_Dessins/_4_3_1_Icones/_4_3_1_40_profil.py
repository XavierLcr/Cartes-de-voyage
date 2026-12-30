################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_3_Dessins/_4_3_1_Icones                                      #
# 4.3.1.40 – Icône du profil                                                   #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import QColor, QPainter, QPainterPath, QPen


# 1 -- Fonction de création de l'icône -----------------------------------------


def _dessiner_icone_profil(painter: QPainter, centre: QPointF, taille: float) -> None:
    """Icône "profil" : la photo ronde d'une personne, en bleu et corail."""

    painter.save()
    painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
    painter.translate(centre)
    painter.scale(taille, taille)
    painter.setPen(Qt.PenStyle.NoPen)

    photo = QPainterPath()
    photo.addEllipse(QPointF(0, 0), 0.44, 0.44)
    painter.setBrush(QColor("#CFE6F7"))
    painter.drawPath(photo)

    # -- Épaules et col, coupés par le bord de la photo ----------------------------
    painter.save()
    painter.setClipPath(photo)
    painter.setBrush(QColor("#5B7FD1"))
    painter.drawRoundedRect(QRectF(-0.31, 0.13, 0.62, 0.50), 0.24, 0.24)
    painter.restore()
    painter.setBrush(QColor("#E5738A"))
    painter.drawEllipse(QPointF(0, 0.13), 0.13, 0.09)

    # -- Tête ----------------------------------------------------------------------
    painter.setBrush(QColor("#3F5DA8"))
    painter.drawEllipse(QPointF(0, -0.09), 0.17, 0.18)

    painter.setBrush(Qt.BrushStyle.NoBrush)
    painter.setPen(QPen(QColor("#5B7FD1"), 0.05))
    painter.drawPath(photo)

    painter.restore()
