################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.228 – Suisse                                                             #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import QColor, QPainter, QPolygonF

# 1 -- Fonction de création du dessin ------------------------------------------


def draw_switzerland_icon(
    painter: QPainter,
    centre: QPointF,
    taille: float,
):
    """
    Dessine une petite illustration de la Suisse.

    Éléments : montagnes alpines, chalet et drapeau suisse.
    Fond transparent.
    """

    painter.save()

    try:

        # ------------------------------------------------------------------
        # Repère graphique
        # ------------------------------------------------------------------

        x = centre.x() - taille / 2
        y = centre.y() - taille / 2

        def pt(px, py):
            return QPointF(
                x + px * taille,
                y + py * taille,
            )

        # ------------------------------------------------------------------
        # Soleil
        # ------------------------------------------------------------------

        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor("#E8B96C"))

        painter.drawEllipse(
            pt(0.68, 0.08),
            taille * 0.09,
            taille * 0.09,
        )

        # ------------------------------------------------------------------
        # Montagnes
        # ------------------------------------------------------------------

        # Montagne arrière
        painter.setBrush(QColor("#8DAFBD"))

        painter.drawPolygon(
            QPolygonF(
                [
                    pt(0.05, 0.76),
                    pt(0.42, 0.19),
                    pt(0.78, 0.76),
                ]
            )
        )

        # Sommet enneigé
        painter.setBrush(QColor("#F3F0E7"))

        painter.drawPolygon(
            QPolygonF(
                [
                    pt(0.31, 0.36),
                    pt(0.42, 0.19),
                    pt(0.53, 0.37),
                    pt(0.45, 0.34),
                    pt(0.41, 0.40),
                    pt(0.37, 0.34),
                ]
            )
        )

        # Montagne avant
        painter.setBrush(QColor("#6F929F"))

        painter.drawPolygon(
            QPolygonF(
                [
                    pt(0.36, 0.77),
                    pt(0.69, 0.34),
                    pt(0.98, 0.77),
                ]
            )
        )

        # Neige
        painter.setBrush(QColor("#F3F0E7"))

        painter.drawPolygon(
            QPolygonF(
                [
                    pt(0.59, 0.47),
                    pt(0.69, 0.34),
                    pt(0.80, 0.49),
                    pt(0.73, 0.46),
                    pt(0.68, 0.52),
                    pt(0.64, 0.46),
                ]
            )
        )

        # ------------------------------------------------------------------
        # Versant et prairie
        # ------------------------------------------------------------------

        painter.setBrush(QColor("#91A77C"))

        painter.drawPolygon(
            QPolygonF(
                [
                    pt(0.03, 0.73),
                    pt(0.97, 0.73),
                    pt(0.97, 0.94),
                    pt(0.03, 0.94),
                ]
            )
        )

        # ------------------------------------------------------------------
        # Chalet
        # ------------------------------------------------------------------

        # Corps du chalet
        painter.setBrush(QColor("#D7B58A"))

        painter.drawRect(
            QRectF(
                pt(0.12, 0.62),
                pt(0.43, 0.89),
            )
        )

        # Toit
        painter.setBrush(QColor("#955C49"))

        painter.drawPolygon(
            QPolygonF(
                [
                    pt(0.07, 0.65),
                    pt(0.275, 0.48),
                    pt(0.49, 0.65),
                ]
            )
        )

        # Porte
        painter.setBrush(QColor("#684D3D"))

        painter.drawRect(
            QRectF(
                pt(0.25, 0.75),
                pt(0.32, 0.89),
            )
        )

        # Fenêtre
        painter.setBrush(QColor("#A9C6CC"))

        painter.drawRect(
            QRectF(
                pt(0.15, 0.70),
                pt(0.22, 0.77),
            )
        )

        # ------------------------------------------------------------------
        # Drapeau suisse
        # ------------------------------------------------------------------

        drapeau = QRectF(
            pt(0.72, 0.59),
            pt(0.96, 0.82),
        )

        painter.setBrush(QColor("#C94D48"))
        painter.setPen(Qt.PenStyle.NoPen)

        painter.drawRoundedRect(
            drapeau,
            taille * 0.025,
            taille * 0.025,
        )

        # Croix blanche
        painter.setBrush(QColor("#F8F3E9"))

        painter.drawRect(
            QRectF(
                pt(0.82, 0.63),
                pt(0.86, 0.78),
            )
        )

        painter.drawRect(
            QRectF(
                pt(0.77, 0.685),
                pt(0.91, 0.725),
            )
        )

    finally:
        painter.restore()
