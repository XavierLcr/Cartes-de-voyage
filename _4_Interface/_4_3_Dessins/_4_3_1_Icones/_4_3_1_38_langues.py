################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_3_Dessins/_4_3_1_Icones                                      #
# 4.3.1.38 – Icône de la langue                                                #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import QColor, QPainter, QPen, QPolygonF


# 1 -- Fonction de création de l'icône -----------------------------------------


def _dessiner_icone_langues(painter: QPainter, centre: QPointF, taille: float) -> None:
    """Icône "langue" : deux bulles, l'une avec un A et l'autre avec un 文."""

    painter.save()
    painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
    painter.translate(centre)
    painter.scale(taille, taille)

    def bulle(zone: QRectF, pointe: list, couleur: str):
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor(couleur))
        painter.drawRoundedRect(zone, 0.12, 0.12)
        painter.drawPolygon(QPolygonF([QPointF(*p) for p in pointe]))

    def traits(*lignes):
        painter.setPen(
            QPen(
                QColor("#FFFFFF"),
                0.065,
                Qt.PenStyle.SolidLine,
                Qt.PenCapStyle.RoundCap,
                Qt.PenJoinStyle.RoundJoin,
            )
        )
        for ligne in lignes:
            painter.drawPolyline(QPolygonF([QPointF(*p) for p in ligne]))

    # -- Bulle de derrière, avec le caractère « 文 » ---------------------------------
    bulle(
        QRectF(-0.04, -0.16, 0.50, 0.48),
        [(0.20, 0.26), (0.40, 0.26), (0.38, 0.45)],
        "#E5738A",
    )
    traits(
        [(0.25, -0.07), (0.25, -0.04)],
        [(0.10, 0.02), (0.40, 0.02)],
        [(0.33, 0.02), (0.27, 0.14), (0.12, 0.23)],
        [(0.17, 0.02), (0.23, 0.14), (0.38, 0.23)],
    )

    # -- Bulle de devant, avec la lettre « A » ---------------------------------------
    bulle(
        QRectF(-0.46, -0.44, 0.50, 0.50),
        [(-0.40, 0.0), (-0.20, 0.0), (-0.38, 0.20)],
        "#5B7FD1",
    )
    traits(
        [(-0.33, -0.06), (-0.21, -0.33), (-0.09, -0.06)],
        [(-0.28, -0.155), (-0.14, -0.155)],
    )

    painter.restore()
