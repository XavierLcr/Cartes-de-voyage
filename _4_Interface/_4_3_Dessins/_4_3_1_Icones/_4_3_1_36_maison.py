################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_3_Dessins/_4_3_1_Icones                                      #
# 4.3.1.36 – Icône d'un lieu de vie (maison)                                   #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import QColor, QPainter, QPainterPath, QPen, QPolygonF


# 1 -- Silhouette --------------------------------------------------------------


def silhouette_maison(rayon: float) -> QPainterPath:
    """Silhouette d'une maison centrée sur l'origine, la porte découpée."""

    def points(liste):
        return QPolygonF([QPointF(x * rayon, y * rayon) for x, y in liste])

    maison = QPainterPath()
    maison.addPolygon(points([(-1.0, 0.06), (0, -0.88), (1.0, 0.06), (-1.0, 0.06)]))
    murs = QPainterPath()
    murs.addRect(QRectF(-0.72 * rayon, 0, 1.44 * rayon, 0.86 * rayon))
    cheminee = QPainterPath()
    cheminee.addRect(QRectF(0.42 * rayon, -0.86 * rayon, 0.24 * rayon, 0.60 * rayon))
    porte = QPainterPath()
    porte.addRoundedRect(
        QRectF(-0.20 * rayon, 0.24 * rayon, 0.40 * rayon, 0.80 * rayon),
        0.16 * rayon,
        0.16 * rayon,
    )

    return maison.united(murs).united(cheminee).subtracted(porte)


# 2 -- Fonction de création de l'icône -----------------------------------------


def _dessiner_icone_maison(painter: QPainter, centre: QPointF, taille: float) -> None:
    """Icône "lieu de vie" : maison bleue au toit corail, porte entrouverte."""

    painter.save()
    painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
    painter.translate(centre)
    painter.scale(taille, taille)
    painter.setPen(Qt.PenStyle.NoPen)

    # -- Cheminée ----------------------------------------------------------------
    painter.setBrush(QColor("#B9546A"))
    painter.drawRect(QRectF(0.19, -0.45, 0.13, 0.26))

    # -- Murs, avec une face éclairée et une face dans l'ombre --------------------
    for gauche, couleur in ((-0.36, "#DCE6FA"), (0.0, "#C3D2F1")):
        painter.setBrush(QColor(couleur))
        painter.drawRect(QRectF(gauche, -0.08, 0.36, 0.52))

    # -- Fenêtres et porte -------------------------------------------------------
    painter.setBrush(QColor("#5B7FD1"))
    porte = QPainterPath()
    porte.addRoundedRect(QRectF(-0.10, 0.12, 0.20, 0.32), 0.07, 0.07)
    painter.drawPath(porte)
    painter.setBrush(QColor("#F9C74F"))
    for x in (-0.28, 0.16):
        painter.drawRoundedRect(QRectF(x, 0.10, 0.12, 0.13), 0.02, 0.02)

    # -- Toit --------------------------------------------------------------------
    painter.setBrush(QColor("#E5738A"))
    painter.setPen(
        QPen(
            QColor("#E5738A"),
            0.08,
            Qt.PenStyle.SolidLine,
            Qt.PenCapStyle.RoundCap,
            Qt.PenJoinStyle.RoundJoin,
        )
    )
    painter.drawPolygon(
        QPolygonF([QPointF(-0.44, 0.0), QPointF(0, -0.42), QPointF(0.44, 0.0)])
    )

    painter.restore()
