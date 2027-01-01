################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_3_Dessins/_4_3_1_Icones                                      #
# 4.3.1.28 – Icône de modification (crayon)                                    #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import QColor, QPainter, QPolygonF


# 1 -- Fonction de création de l'icône -----------------------------------------


def _dessiner_icone_crayon(painter: QPainter, centre: QPointF, taille: float) -> None:
    """Icône "modifier" : crayon jaune penché, mine en bas à gauche."""

    painter.save()
    painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
    painter.setPen(Qt.PenStyle.NoPen)
    painter.translate(centre)
    painter.rotate(45)

    # Le crayon est dessiné debout, la pointe en bas.
    demi = taille * 0.13
    haut, bas = -taille * 0.50, taille * 0.24
    pointe = taille * 0.54

    # -- Gomme et bague ----------------------------------------------------------
    painter.setBrush(QColor("#F2789F"))
    painter.drawRoundedRect(
        QRectF(-demi, haut, 2 * demi, taille * 0.20), taille * 0.06, taille * 0.06
    )
    painter.setBrush(QColor("#8C97B2"))
    painter.drawRect(QRectF(-demi, haut + taille * 0.12, 2 * demi, taille * 0.08))

    # -- Corps, avec une face éclairée et une face dans l'ombre --------------------
    dessus = haut + taille * 0.20
    for gauche, couleur in ((-demi, "#F9C74F"), (0.0, "#EE9F27")):
        painter.setBrush(QColor(couleur))
        painter.drawRect(QRectF(gauche, dessus, demi, bas - dessus))

    # -- Bois taillé et mine -------------------------------------------------------
    painter.setBrush(QColor("#F3D9B1"))
    painter.drawPolygon(
        QPolygonF([QPointF(-demi, bas), QPointF(demi, bas), QPointF(0, pointe)])
    )
    mine = 0.45
    y_mine = pointe - (pointe - bas) * mine
    painter.setBrush(QColor("#3D4663"))
    painter.drawPolygon(
        QPolygonF(
            [
                QPointF(-demi * mine, y_mine),
                QPointF(demi * mine, y_mine),
                QPointF(0, pointe),
            ]
        )
    )

    painter.restore()
