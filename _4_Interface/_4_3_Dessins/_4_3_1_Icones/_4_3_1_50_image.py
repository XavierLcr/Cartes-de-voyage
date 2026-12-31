################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_3_Dessins/_4_3_1_Icones                                      #
# 4.3.1.50 – Icône du format des images                                        #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import QColor, QPainter, QPainterPath, QPen, QPolygonF

# 1 -- Fonction de création de l'icône -----------------------------------------


def _dessiner_icone_image(painter: QPainter, centre: QPointF, taille: float) -> None:
    """Une photo de paysage au coin corné."""

    painter.save()
    painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
    painter.translate(centre)
    painter.scale(taille, taille)
    painter.setPen(Qt.PenStyle.NoPen)

    feuille = QPainterPath(QPointF(-0.36, -0.38))
    feuille.quadTo(-0.36, -0.45, -0.29, -0.45)
    feuille.lineTo(0.16, -0.45)
    feuille.lineTo(0.36, -0.25)
    feuille.lineTo(0.36, 0.38)
    feuille.quadTo(0.36, 0.45, 0.29, 0.45)
    feuille.lineTo(-0.29, 0.45)
    feuille.quadTo(-0.36, 0.45, -0.36, 0.38)
    feuille.closeSubpath()
    painter.setPen(QPen(QColor("#93A2D6"), 0.035))
    painter.setBrush(QColor("#FAFBFF"))
    painter.drawPath(feuille)
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(QColor("#B9C5EE"))
    painter.drawPolygon(
        QPolygonF([QPointF(0.16, -0.45), QPointF(0.16, -0.25), QPointF(0.36, -0.25)])
    )

    # -- Paysage ---------------------------------------------------------------
    cadre = QPainterPath()
    cadre.addRoundedRect(QRectF(-0.26, -0.16, 0.52, 0.50), 0.05, 0.05)
    painter.setClipPath(cadre, Qt.ClipOperation.IntersectClip)
    painter.fillRect(QRectF(-0.3, -0.2, 0.6, 0.6), QColor("#A9DFEE"))
    painter.setBrush(QColor("#FFD36B"))
    painter.drawEllipse(QPointF(0.13, -0.04), 0.065, 0.065)
    for couleur, points in (
        ("#8FA6EC", ((-0.30, 0.36), (-0.09, 0.02), (0.14, 0.36))),
        ("#5DBFA5", ((-0.06, 0.36), (0.14, 0.12), (0.34, 0.36))),
    ):
        painter.setBrush(QColor(couleur))
        painter.drawPolygon(QPolygonF([QPointF(x, y) for x, y in points]))

    painter.restore()
