################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_1_Onglets/onglet_2                                           #
# Onglet 2 – Blocs et panneaux, dans l'esprit des billets de voyage            #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from typing import Callable

from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import QColor, QFont, QPainter, QPainterPath, QPen
from PyQt6.QtWidgets import QGroupBox, QHBoxLayout, QLabel, QLayout, QWidget

from _4_Interface._4_1_Onglets.onglet_2.onglet_2_dessin import ecrire, police

# 1 -- Bloc --------------------------------------------------------------------


class Bloc(QWidget):
    """Carte qui regroupe quelques réglages, avec une icône sur son talon."""

    LARGEUR_TALON = 34
    TAILLE_ICONE = 22
    RAYON = 9

    def __init__(self, couleurs: dict, icone: Callable | None = None, parent=None):
        """
        icone : fonction qui dessine l'icône, à partir d'un QPainter, d'un centre
            et d'une taille. Sans icône, le bloc n'a pas de talon.
        """

        super().__init__(parent)
        self.couleurs = couleurs
        self.icone = icone
        self.textes = []

        self.ligne = QHBoxLayout(self)
        self.ligne.setContentsMargins(
            self.LARGEUR_TALON + 8 if icone is not None else 8, 5, 8, 5
        )
        self.ligne.setSpacing(8)
        self._colorer_textes()

    def ajouter(self, widget: QWidget, stretch: int = 0, style: str = ""):
        """
        Ajoute un réglage à droite des précédents.

        style : complément de style pour un texte, comme la taille de sa police.
        """

        if isinstance(widget, QLabel):
            self.textes.append((widget, style))
            self._colorer_textes()
        self.ligne.addWidget(widget, stretch)

    def _colorer_textes(self):
        """Donne aux textes et aux listes une couleur lisible sur le fond du bloc."""

        couleur = self.couleurs["texte"].name()
        self.setStyleSheet(f"QComboBox {{ color: {couleur}; }}")
        for texte, style in self.textes:
            texte.setStyleSheet(f"background: transparent; color: {couleur}; {style}")

    def set_couleurs(self, couleurs: dict):
        """Applique les couleurs renvoyées par ``couleurs_onglet``."""

        self.couleurs = couleurs
        self._colorer_textes()
        self.update()

    def changer_icone(self, icone: Callable):
        """Remplace l'icône du talon."""

        self.icone = icone
        self.update()

    def paintEvent(self, event):
        """Dessine le fond, le talon coloré et l'icône."""

        zone = QRectF(self.rect()).adjusted(0.5, 0.5, -0.5, -0.5)
        contour = QPainterPath()
        contour.addRoundedRect(zone, self.RAYON, self.RAYON)

        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.fillPath(contour, self.couleurs["fond"])
        if self.icone is not None:
            talon = QPainterPath()
            talon.addRect(QRectF(0, 0, self.LARGEUR_TALON, self.height()))
            painter.fillPath(contour.intersected(talon), self.couleurs["talon_bloc"])
        painter.setPen(QPen(self.couleurs["bord"], 1))
        painter.drawPath(contour)
        if self.icone is not None:
            self.icone(
                painter,
                QPointF(self.LARGEUR_TALON / 2 + 0.5, self.height() / 2),
                self.TAILLE_ICONE,
            )
        painter.end()


# 2 -- Panneau -----------------------------------------------------------------


class Panneau(QGroupBox):
    """
    Grand billet qui contient une liste ou des réglages : son titre est écrit sur le talon.

    Le talon est en haut, séparé du reste par une perforation et deux encoches.
    """

    HAUTEUR_TALON = 32
    TAILLE_ICONE = 20
    RAYON = 11
    ENCOCHE = 5

    def __init__(self, couleurs: dict, icone: Callable, parent=None):
        """icone : même fonction de dessin que pour un bloc."""

        super().__init__(parent)
        self.couleurs = couleurs
        self.icone = icone

        # Le cadre est dessiné ici : celui du style principal est retiré.
        self.setStyleSheet("QGroupBox { border: none; margin: 0px; padding: 0px; }")

    def accueillir(self, liste: QWidget):
        """Place la liste sous le talon, sur le fond du panneau."""

        # Sans ce fond, la barre de défilement garderait celui de la fenêtre.
        liste.setStyleSheet(
            "QAbstractItemView, #qt_scrollarea_vcontainer { background: transparent; }"
        )
        ligne = QHBoxLayout(self)
        ligne.setContentsMargins(8, self.HAUTEUR_TALON + 7, 5, 9)
        ligne.addWidget(liste)

    def accueillir_reglages(self, contenu: QLayout):
        """Place une disposition de blocs ou d'autres réglages sous le talon."""

        contenu.setContentsMargins(10, self.HAUTEUR_TALON + 9, 10, 12)
        self.setLayout(contenu)

    def set_couleurs(self, couleurs: dict):
        """Applique les couleurs renvoyées par ``couleurs_onglet``."""

        self.couleurs = couleurs
        self.update()

    def paintEvent(self, event):
        """Dessine le billet, son talon, l'icône et le titre."""

        zone = QRectF(self.rect()).adjusted(1, 1, -1, -3)
        y_talon = zone.top() + self.HAUTEUR_TALON

        contour = QPainterPath()
        contour.addRoundedRect(zone, self.RAYON, self.RAYON)
        encoches = QPainterPath()
        for x in (zone.left(), zone.right()):
            encoches.addEllipse(QPointF(x, y_talon), self.ENCOCHE, self.ENCOCHE)
        contour = contour.subtracted(encoches)
        talon = QPainterPath()
        talon.addRect(QRectF(0, 0, self.width(), y_talon))

        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        # -- Ombre, papier et talon ----------------------------------------------
        painter.fillPath(contour.translated(0, 1.8), QColor(30, 35, 70, 22))
        painter.fillPath(contour, self.couleurs["panneau"])
        painter.fillPath(contour.intersected(talon), self.couleurs["talon_bloc"])
        painter.setPen(QPen(self.couleurs["bord"], 1))
        painter.drawPath(contour)

        # -- Perforation ---------------------------------------------------------
        painter.setPen(
            QPen(
                self.couleurs["accent_doux"],
                1.4,
                Qt.PenStyle.DotLine,
                Qt.PenCapStyle.RoundCap,
            )
        )
        painter.drawLine(
            QPointF(zone.left() + self.ENCOCHE + 4, y_talon),
            QPointF(zone.right() - self.ENCOCHE - 4, y_talon),
        )

        # -- Icône et titre ------------------------------------------------------
        y = zone.top() + self.HAUTEUR_TALON / 2
        self.icone(painter, QPointF(zone.left() + 24, y), self.TAILLE_ICONE)
        ecrire(
            painter,
            QRectF(zone.left() + 42, y - 12, zone.width() - 56, 24),
            self.title(),
            police(self.font(), 14, QFont.Weight.Bold),
            self.couleurs["texte"],
        )
        painter.end()
