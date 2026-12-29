################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_3_Dessins/_4_3_1_Icones                                      #
# 4.3.1.34 – Icône de la confidentialité (cadenas)                             #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import QColor, QLinearGradient, QPainter, QPainterPath, QPen


# 1 -- Fonction de création de l'icône -----------------------------------------


def _dessiner_icone_cadenas(painter: QPainter, centre: QPointF, taille: float) -> None:
    """Icône "confidentialité" : cadenas fermé, anse grise et corps turquoise."""

    painter.save()
    painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
    painter.translate(centre)

    # -- Anse --------------------------------------------------------------------
    demi, haut = taille * 0.18, -taille * 0.40
    anse = QPainterPath(QPointF(-demi, taille * 0.02))
    anse.lineTo(-demi, haut + demi)
    anse.arcTo(QRectF(-demi, haut, 2 * demi, 2 * demi), 180, -180)
    anse.lineTo(demi, taille * 0.02)
    for couleur, epaisseur in (("#7C88A6", 0.115), ("#C3CBDD", 0.05)):
        painter.setPen(QPen(QColor(couleur), taille * epaisseur))
        painter.drawPath(anse)

    # -- Corps -------------------------------------------------------------------
    corps = QRectF(-taille * 0.31, -taille * 0.05, taille * 0.62, taille * 0.47)
    degrade = QLinearGradient(corps.topLeft(), corps.bottomRight())
    degrade.setColorAt(0.0, QColor("#45C9CF"))
    degrade.setColorAt(1.0, QColor("#2B86B8"))
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(degrade)
    painter.drawRoundedRect(corps, taille * 0.09, taille * 0.09)

    # -- Serrure -----------------------------------------------------------------
    painter.setBrush(QColor("#FFFFFF"))
    painter.drawEllipse(QPointF(0, taille * 0.14), taille * 0.065, taille * 0.065)
    painter.drawRoundedRect(
        QRectF(-taille * 0.028, taille * 0.15, taille * 0.056, taille * 0.15),
        taille * 0.028,
        taille * 0.028,
    )

    painter.restore()
