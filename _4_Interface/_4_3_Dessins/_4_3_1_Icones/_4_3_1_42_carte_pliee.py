################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_3_Dessins/_4_3_1_Icones                                      #
# 4.3.1.42 – Icône des cartes à publier                                        #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import QColor, QPainter, QPainterPath, QPen, QPolygonF

# 1 -- Fonction de création de l'icône -----------------------------------------


def _dessiner_icone_carte_pliee(
    painter: QPainter, centre: QPointF, taille: float
) -> None:
    """Une carte dépliée, avec un trajet et une épingle."""

    painter.save()
    painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
    painter.translate(centre)
    painter.scale(taille, taille)
    painter.setPen(Qt.PenStyle.NoPen)

    # -- Trois volets, vus de biais un sur deux --------------------------------
    volets = (
        (-0.46, -0.16, -0.30, -0.38, "#8CD3E6", "#5DBFA5"),
        (-0.16, 0.16, -0.38, -0.30, "#A9DFEE", "#F6C667"),
        (0.16, 0.46, -0.30, -0.38, "#8CD3E6", "#B08BE8"),
    )
    for gauche, droite, haut_g, haut_d, mer, terre in volets:
        volet = QPolygonF(
            [
                QPointF(gauche, haut_g),
                QPointF(droite, haut_d),
                QPointF(droite, haut_d + 0.68),
                QPointF(gauche, haut_g + 0.68),
            ]
        )
        contour = QPainterPath()
        contour.addPolygon(volet)
        painter.setBrush(QColor(mer))
        painter.drawPath(contour)
        ile = QPainterPath()
        milieu = QPointF((gauche + droite) / 2, (haut_g + haut_d) / 2)
        ile.addEllipse(milieu + QPointF(-0.05, 0.12), 0.17, 0.12)
        ile.addEllipse(milieu + QPointF(0.07, 0.27), 0.13, 0.13)
        painter.setBrush(QColor(terre))
        painter.drawPath(ile.simplified().intersected(contour))

    # -- Trajet et épingle -----------------------------------------------------
    trajet = QPainterPath(QPointF(-0.33, 0.24))
    trajet.cubicTo(-0.16, 0.02, 0.02, 0.38, 0.23, 0.10)
    painter.setBrush(Qt.BrushStyle.NoBrush)
    trait = QPen(QColor("#FFFFFF"), 0.055, Qt.PenStyle.CustomDashLine)
    trait.setDashPattern([1.7, 1.5])
    painter.setPen(trait)
    painter.drawPath(trajet)
    painter.setPen(Qt.PenStyle.NoPen)
    epingle = QPainterPath(QPointF(0.24, 0.12))
    epingle.cubicTo(0.20, 0.00, 0.10, -0.06, 0.10, -0.17)
    epingle.arcTo(QRectF(0.10, -0.31, 0.28, 0.28), 180, -180)
    epingle.cubicTo(0.38, -0.06, 0.28, 0.00, 0.24, 0.12)
    painter.setBrush(QColor("#E5607A"))
    painter.drawPath(epingle)
    painter.setBrush(QColor("#FFFFFF"))
    painter.drawEllipse(QPointF(0.24, -0.17), 0.055, 0.055)

    painter.restore()
