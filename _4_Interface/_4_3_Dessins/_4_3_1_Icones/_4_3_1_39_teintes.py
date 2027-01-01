################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_3_Dessins/_4_3_1_Icones                                      #
# 4.3.1.39 – Icône du choix des teintes                                        #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import QColor, QPainter, QPainterPath, QPen

# 1 -- Fonction de création de l'icône -----------------------------------------


def _dessiner_icone_teintes(painter: QPainter, centre: QPointF, taille: float) -> None:
    """Un nuancier ouvert en éventail."""

    painter.save()
    painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
    painter.translate(centre)
    painter.scale(taille, taille)
    painter.setPen(Qt.PenStyle.NoPen)

    # -- Lames, de la dernière à la première -----------------------------------
    painter.translate(-0.26, 0.32)
    for angle, clair, vif in (
        (88, "#F6B8C0", "#E9707F"),
        (62, "#FBD9A5", "#F2AE4C"),
        (36, "#A9E0D2", "#4FBBA0"),
        (10, "#B5CBF6", "#5C8AE0"),
        (-16, "#D2BFF3", "#9672DC"),
    ):
        painter.save()
        painter.rotate(angle)
        lame = QPainterPath()
        lame.addRoundedRect(QRectF(-0.115, -0.66, 0.23, 0.76), 0.06, 0.06)
        painter.setPen(QPen(QColor("#FFFFFF"), 0.03))
        painter.setBrush(QColor(clair))
        painter.drawPath(lame)
        painter.setPen(Qt.PenStyle.NoPen)
        haut = QPainterPath()
        haut.addRect(QRectF(-0.2, -0.7, 0.4, 0.36))
        painter.setBrush(QColor(vif))
        painter.drawPath(lame.intersected(haut))
        painter.restore()

    painter.setBrush(QColor("#FFFFFF"))
    painter.drawEllipse(QPointF(0, 0), 0.055, 0.055)
    painter.setBrush(QColor("#7480A6"))
    painter.drawEllipse(QPointF(0, 0), 0.032, 0.032)

    painter.restore()
