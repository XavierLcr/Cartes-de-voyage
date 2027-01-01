################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_3_Dessins/_4_3_1_Icones                                      #
# 4.3.1.36 – Icône de la granularité des cartes                                #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import QColor, QPainter, QPainterPath, QPen

# 1 -- Fonction de création de l'icône -----------------------------------------


def _dessiner_icone_loupe(painter: QPainter, centre: QPointF, taille: float) -> None:
    """Une loupe qui montre des territoires de plus en plus fins."""

    painter.save()
    painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
    painter.translate(centre)
    painter.scale(taille, taille)
    painter.setPen(Qt.PenStyle.NoPen)

    # -- Territoires, rangés en mosaïque ---------------------------------------
    carte = QPainterPath()
    carte.addRoundedRect(QRectF(-0.45, -0.42, 0.72, 0.72), 0.09, 0.09)
    painter.save()
    painter.setClipPath(carte, Qt.ClipOperation.IntersectClip)
    painter.fillRect(QRectF(-0.45, -0.42, 0.36, 0.72), QColor("#6CC5B0"))
    painter.fillRect(QRectF(-0.09, -0.42, 0.36, 0.32), QColor("#F6B77C"))
    painter.fillRect(QRectF(-0.09, -0.10, 0.36, 0.40), QColor("#8FA6EC"))
    painter.setPen(QPen(QColor("#FFFFFF"), 0.035))
    painter.drawLine(QPointF(-0.09, -0.42), QPointF(-0.09, 0.30))
    painter.drawLine(QPointF(-0.45, -0.02), QPointF(-0.09, -0.02))
    painter.drawLine(QPointF(-0.09, -0.10), QPointF(0.27, -0.10))
    painter.restore()

    # -- Manche et verre -------------------------------------------------------
    painter.setPen(
        QPen(QColor("#B9793F"), 0.13, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap)
    )
    painter.drawLine(QPointF(0.31, 0.31), QPointF(0.41, 0.41))
    verre = QPainterPath()
    verre.addEllipse(QPointF(0.10, 0.10), 0.25, 0.25)
    painter.save()
    painter.setClipPath(verre, Qt.ClipOperation.IntersectClip)
    painter.fillRect(verre.boundingRect(), QColor("#FFFFFF"))
    couleurs = ("#6CC5B0", "#A9DDCF", "#F6B77C", "#FAD5B2", "#8FA6EC", "#C0CDF6")
    for i in range(4):
        for j in range(4):
            painter.fillRect(
                QRectF(-0.16 + 0.13 * i, -0.16 + 0.13 * j, 0.115, 0.115),
                QColor(couleurs[(i * 2 + j * 3) % 6]),
            )
    painter.restore()
    painter.setBrush(Qt.BrushStyle.NoBrush)
    painter.setPen(QPen(QColor("#E3A94B"), 0.065))
    painter.drawPath(verre)

    painter.restore()
