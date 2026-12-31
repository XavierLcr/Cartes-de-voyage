################################################################################
# Projet de cartes de voyage                                                   #
# _0_Utilitaires                                                               #
# 0.18 – Liste déroulante avec une flèche                                      #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from PyQt6.QtCore import QPointF, Qt
from PyQt6.QtGui import QColor, QPainter, QPalette, QPen, QPolygonF
from PyQt6.QtWidgets import QComboBox


# 1 -- Liste déroulante --------------------------------------------------------


class ListeDeroulante(QComboBox):
    """Liste déroulante dont la flèche suit la couleur du texte.

    Une feuille de style ne sait afficher une flèche qu'à partir d'une image, de
    couleur fixe. Elle est donc dessinée ici, pour convenir à tous les thèmes.
    """

    # Demi-largeur de la flèche et distance de son centre au bord droit
    DEMI_LARGEUR = 4.0
    DISTANCE_BORD = 14.0

    def showPopup(self):
        """Ouvre la liste, assez large pour lire les choix en entier."""

        self.view().setMinimumWidth(
            max(self.width(), self.view().sizeHintForColumn(0) + 30)
        )
        super().showPopup()

    def paintEvent(self, event):
        """Dessine la liste, puis la flèche à droite."""

        super().paintEvent(event)
        self.dessiner_fleche(self.palette().color(QPalette.ColorRole.ButtonText))

    def dessiner_fleche(self, couleur: QColor):
        """Dessine la flèche, plus pâle quand la liste est bloquée."""

        couleur = QColor(couleur)
        couleur.setAlphaF(couleur.alphaF() * (0.75 if self.isEnabled() else 0.5))

        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setPen(
            QPen(
                couleur,
                1.6,
                Qt.PenStyle.SolidLine,
                Qt.PenCapStyle.RoundCap,
                Qt.PenJoinStyle.RoundJoin,
            )
        )

        x, y = self.width() - self.DISTANCE_BORD, self.height() / 2
        d = self.DEMI_LARGEUR
        painter.drawPolyline(
            QPolygonF(
                [
                    QPointF(x - d, y - d / 2),
                    QPointF(x, y + d / 2),
                    QPointF(x + d, y - d / 2),
                ]
            )
        )
        painter.end()
