################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_1_Onglets/onglet_2                                           #
# Onglet 2.2 – Blocs, fiches et panneaux, dans l'esprit des billets de voyage  #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from typing import Callable

from PyQt6.QtCore import QEvent, QPointF, QRectF, Qt
from PyQt6.QtGui import QColor, QFont, QFontMetricsF, QPainter, QPainterPath, QPen
from PyQt6.QtWidgets import (
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QLayout,
    QVBoxLayout,
    QWidget,
)

from _0_Utilitaires._0_20_textes import ajuster_texte, ecrire_lignes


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

        self._declarer(widget, style)
        self.ligne.addWidget(widget, stretch)

    def ajouter_rangees(self, *rangees: list, ecart: int = 2):
        """
        Ajoute des réglages sur plusieurs lignes, l'une sous l'autre.

        Chaque rangée est une liste de widgets, avec la part de largeur de chacun.
        ecart : espace entre deux rangées.
        """

        colonne = QVBoxLayout()
        colonne.setSpacing(0)
        colonne.addStretch(1)
        for i, rangee in enumerate(rangees):
            if i:
                colonne.addSpacing(ecart)
            ligne = QHBoxLayout()
            ligne.setSpacing(self.ligne.spacing())
            for widget, stretch in rangee:
                self._declarer(widget)
                ligne.addWidget(widget, stretch)
            colonne.addLayout(ligne, 1)
        colonne.addStretch(1)
        self.ligne.addLayout(colonne, 1)

    def _declarer(self, widget: QWidget, style: str = ""):
        """Retient un texte, dont la couleur suivra celle du bloc."""

        if isinstance(widget, QLabel):
            self.textes.append((widget, style))
            self._colorer_textes()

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


# 2 -- Fiche -------------------------------------------------------------------


class Fiche(QWidget):
    """Bloc dont le talon est en haut : son titre, puis un réglage dessous."""

    HAUTEUR_TALON = 26
    TAILLE_ICONE = 17
    RAYON = 9

    def __init__(self, couleurs: dict, icone: Callable, reglage: QWidget, parent=None):
        """
        icone : même fonction de dessin que pour un bloc.
        reglage : widget placé sous le titre, sur toute la largeur.
        """

        super().__init__(parent)
        self.couleurs = couleurs
        self.icone = icone
        self.titre = ""

        colonne = QVBoxLayout(self)
        colonne.setContentsMargins(4, self.HAUTEUR_TALON + 3, 4, 3)
        colonne.addWidget(reglage)

    def set_titre(self, titre: str):
        """Change le titre écrit sur le talon."""

        self.titre = titre
        self.update()

    def set_couleurs(self, couleurs: dict):
        """Applique les couleurs renvoyées par ``couleurs_onglet``."""

        self.couleurs = couleurs
        self.update()

    def paintEvent(self, event):
        """Dessine le fond, le talon, l'icône et le titre."""

        zone = QRectF(self.rect()).adjusted(0.5, 0.5, -0.5, -0.5)
        contour = QPainterPath()
        contour.addRoundedRect(zone, self.RAYON, self.RAYON)
        talon = QPainterPath()
        talon.addRect(QRectF(0, 0, self.width(), self.HAUTEUR_TALON))

        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.fillPath(contour, self.couleurs["fond"])
        painter.fillPath(contour.intersected(talon), self.couleurs["talon_bloc"])
        painter.setPen(QPen(self.couleurs["bord"], 1))
        painter.drawPath(contour)

        # L'icône et le titre sont centrés ensemble.
        ecart = 6
        place = QRectF(
            0, 0, self.width() - self.TAILLE_ICONE - ecart - 14, self.HAUTEUR_TALON - 2
        )
        fonte, lignes = ajuster_texte(
            self.titre, self.font(), place, tailles=(13, 12, 11, 10, 9)
        )
        mesure = QFontMetricsF(fonte)
        largeur = max(map(mesure.horizontalAdvance, lignes), default=0)
        x = (self.width() - self.TAILLE_ICONE - ecart - largeur) / 2
        y = self.HAUTEUR_TALON / 2 + 0.5
        self.icone(painter, QPointF(x + self.TAILLE_ICONE / 2, y), self.TAILLE_ICONE)
        ecrire_lignes(
            painter,
            QRectF(x + self.TAILLE_ICONE + ecart, 1, largeur + 1, self.HAUTEUR_TALON),
            fonte,
            lignes,
            self.couleurs["texte"],
        )
        painter.end()


# 3 -- Panneau -----------------------------------------------------------------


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
        self.sur_talon = None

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

    def placer_sur_talon(self, widget: QWidget):
        """Pose un réglage à droite du titre."""

        widget.setParent(self)
        widget.installEventFilter(self)
        self.sur_talon = widget
        self._ajuster_talon()

    def _ajuster_talon(self):
        """Garde le réglage du talon contre le bord droit."""

        if self.sur_talon is not None:
            taille = self.sur_talon.sizeHint()
            self.sur_talon.setGeometry(
                self.width() - taille.width() - 12,
                1 + (self.HAUTEUR_TALON - taille.height()) // 2,
                taille.width(),
                taille.height(),
            )
            self.update()

    def eventFilter(self, objet, event) -> bool:
        """Suit la taille du réglage, qui change avec son texte ou sa police."""

        if event.type() == QEvent.Type.LayoutRequest:
            self._ajuster_talon()
        return super().eventFilter(objet, event)

    def resizeEvent(self, event):

        super().resizeEvent(event)
        self._ajuster_talon()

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
        droite = zone.right() - 14
        if self.sur_talon is not None:
            droite = self.sur_talon.x() - 10
        place = QRectF(zone.left() + 42, y - 12, droite - zone.left() - 42, 24)
        ecrire_lignes(
            painter,
            place,
            *ajuster_texte(
                self.title(),
                self.font(),
                QRectF(0, 0, place.width(), 28),
                tailles=(14, 13, 12, 11),
                graisse=QFont.Weight.Bold,
            ),
            self.couleurs["texte"],
        )
        painter.end()
