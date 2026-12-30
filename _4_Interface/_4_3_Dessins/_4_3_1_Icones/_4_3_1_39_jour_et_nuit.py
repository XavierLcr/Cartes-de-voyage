################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_3_Dessins/_4_3_1_Icones                                      #
# 4.3.1.39 – Icône du thème clair ou sombre                                    #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import QColor, QPainter, QPen


# 1 -- Fonction de création de l'icône -----------------------------------------


def _dessiner_icone_jour_et_nuit(
    painter: QPainter, centre: QPointF, taille: float
) -> None:
    """Icône "thème" : un hublot partagé entre le soleil et la lune."""

    painter.save()
    painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
    painter.translate(centre)
    painter.scale(taille, taille)
    painter.setPen(Qt.PenStyle.NoPen)

    # -- Ciels ---------------------------------------------------------------------
    hublot = QRectF(-0.43, -0.43, 0.86, 0.86)
    painter.setBrush(QColor("#8FD0F2"))
    painter.drawEllipse(hublot)
    nuit = QColor("#3A4684")
    painter.setBrush(nuit)
    painter.drawChord(hublot, -135 * 16, 180 * 16)

    # -- Soleil et ses rayons ------------------------------------------------------
    painter.setBrush(QColor("#FFC93C"))
    painter.drawEllipse(QPointF(-0.15, -0.15), 0.115, 0.115)
    painter.save()
    painter.translate(-0.15, -0.15)
    painter.setPen(
        QPen(QColor("#FFC93C"), 0.04, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap)
    )
    for _ in range(8):
        painter.drawLine(QPointF(0.165, 0), QPointF(0.195, 0))
        painter.rotate(45)
    painter.restore()

    # -- Croissant de lune et étoiles ----------------------------------------------
    for x, y, r, couleur in (
        (0.16, 0.17, 0.12, QColor("#F4F1FF")),
        (0.215, 0.13, 0.105, nuit),
    ):
        painter.setBrush(couleur)
        painter.drawEllipse(QPointF(x, y), r, r)
    painter.setBrush(QColor("#F4F1FF"))
    for x, y, r in ((0.30, -0.10, 0.022), (-0.05, 0.32, 0.020), (0.32, 0.10, 0.016)):
        painter.drawEllipse(QPointF(x, y), r, r)

    # -- Cadre du hublot -----------------------------------------------------------
    painter.setBrush(Qt.BrushStyle.NoBrush)
    painter.setPen(QPen(QColor("#A9B4D6"), 0.055))
    painter.drawEllipse(QRectF(-0.445, -0.445, 0.89, 0.89))

    painter.restore()
