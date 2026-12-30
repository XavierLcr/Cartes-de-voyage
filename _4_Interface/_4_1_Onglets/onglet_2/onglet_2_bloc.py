################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_1_Onglets/onglet_2                                           #
# Onglet 2 – Blocs qui regroupent les réglages d'un voyage                     #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from typing import Callable

from PyQt6.QtCore import QPointF, QRectF
from PyQt6.QtGui import QPainter, QPainterPath, QPen
from PyQt6.QtWidgets import QHBoxLayout, QLabel, QWidget


# 1 -- Bloc --------------------------------------------------------------------


class Bloc(QWidget):
    """
    Carte qui regroupe quelques réglages, avec une icône sur son talon.

    Elle reprend l'allure des billets de voyage de l'onglet.
    """

    LARGEUR_TALON = 34
    TAILLE_ICONE = 22
    RAYON = 9

    def __init__(self, couleurs: dict, icone: Callable, parent=None):
        """
        icone : fonction qui dessine l'icône, à partir d'un QPainter, d'un centre
            et d'une taille.
        """

        super().__init__(parent)
        self.couleurs = couleurs
        self.icone = icone

        self.ligne = QHBoxLayout(self)
        self.ligne.setContentsMargins(self.LARGEUR_TALON + 8, 5, 8, 5)
        self.ligne.setSpacing(8)

    def ajouter(self, widget: QWidget, stretch: int = 0):
        """Ajoute un réglage à droite des précédents."""

        if isinstance(widget, QLabel):
            widget.setStyleSheet(
                f"background: transparent; color: {self.couleurs['texte'].name()};"
            )
        self.ligne.addWidget(widget, stretch)

    def changer_icone(self, icone: Callable):
        """Remplace l'icône du talon."""

        self.icone = icone
        self.update()

    def paintEvent(self, event):
        """Dessine le fond, le talon coloré et l'icône."""

        zone = QRectF(self.rect()).adjusted(0.5, 0.5, -0.5, -0.5)
        contour = QPainterPath()
        contour.addRoundedRect(zone, self.RAYON, self.RAYON)
        talon = QPainterPath()
        talon.addRect(QRectF(0, 0, self.LARGEUR_TALON, self.height()))

        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.fillPath(contour, self.couleurs["fond"])
        painter.fillPath(contour.intersected(talon), self.couleurs["talon_bloc"])
        painter.setPen(QPen(self.couleurs["bord"], 1))
        painter.drawPath(contour)
        self.icone(
            painter,
            QPointF(self.LARGEUR_TALON / 2 + 0.5, self.height() / 2),
            self.TAILLE_ICONE,
        )
        painter.end()
