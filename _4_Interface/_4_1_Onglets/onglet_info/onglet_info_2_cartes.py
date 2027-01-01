################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_1_Onglets/onglet_info                                        #
# Onglet d'informations 2 – Itinéraire en quatre étapes et textes              #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from typing import Callable

from PyQt6.QtCore import QPointF, QRectF, Qt, pyqtSignal
from PyQt6.QtGui import QColor, QFont, QPainter, QPainterPath, QPen
from PyQt6.QtWidgets import QHBoxLayout, QLabel, QVBoxLayout, QWidget

from _0_Utilitaires._0_02_couleurs import melanger
from _0_Utilitaires._0_20_textes import ajuster_texte, ecrire_lignes
from _0_Utilitaires._0_21_mouvement import Mouvement
from _4_Interface._4_1_Onglets.onglet_2.onglet_2_01_dessin import ecrire, police
from _4_Interface._4_1_Onglets.onglet_info.onglet_info_1_banniere import ENCRE_ROUTE


# 1 -- Style des textes et des petits boutons ----------------------------------


def style_cartes(couleurs: dict) -> str:
    """
    Feuille de style de l'onglet et de la fenêtre « À propos ».

    couleurs : couleurs renvoyées par ``couleurs_onglet``.
    """

    fond, texte = couleurs["fond"], couleurs["texte"]
    lien = melanger(couleurs["accent"], texte, 0.25)
    survol = melanger(fond, couleurs["accent"], 0.17)

    return f"""
        QScrollArea#zoneInformations {{ border: none; }}
        QWidget#contenuInformations {{ background: transparent; }}

        QPushButton#petitBouton {{
            background-color: {fond.name()}; color: {texte.name()};
            border: 1px solid {couleurs["accent_doux"].name()}; border-radius: 8px;
            font-size: 12px; font-weight: 700; padding: 3px 11px;
        }}
        QPushButton#petitBouton:hover, QPushButton#petitBouton:focus {{
            background-color: {survol.name()};
            border-color: {couleurs["accent"].name()};
        }}

        QFrame#carte {{
            background-color: {fond.name()};
            border: 1px solid {couleurs["bord"].name()};
            border-radius: 9px;
        }}
        QLabel#titreCarte, QLabel#texteCarte, QLabel#lienCarte {{
            background: transparent; color: {texte.name()};
        }}
        QLabel#titreCarte {{ font-size: 14px; font-weight: 800; }}
        QLabel#texteCarte {{ font-size: 12px; }}
        QLabel#lienCarte {{ font-size: 12px; font-weight: 800; color: {lien.name()}; }}
        QLabel#lienCarte[cliquable="false"] {{
            font-weight: 500; font-style: italic;
            color: {couleurs["texte_doux"].name()};
        }}
    """


def creer_texte(nom: str) -> QLabel:
    """Texte sur plusieurs lignes, mis en forme d'après son nom."""

    label = QLabel(wordWrap=True)
    label.setObjectName(nom)
    return label


# 2 -- Étape du mode d'emploi --------------------------------------------------


class CarteEtape(QWidget):
    """Étape dont le talon porte l'icône et le titre. Un clic ouvre son onglet."""

    clic = pyqtSignal()
    survolee = pyqtSignal(bool)

    HAUTEUR_TALON = 32
    TAILLE_ICONE = 23
    RAYON = 9

    def __init__(self, couleurs: dict, icone: Callable, parent=None):
        """
        icone : fonction qui dessine l'icône, à partir d'un QPainter, d'un centre
            et d'une taille.
        """

        super().__init__(parent)

        self.couleurs = couleurs
        self.icone = icone
        self.titre = ""
        self.texte = creer_texte("texteCarte")
        self.lien = creer_texte("lienCarte")
        self._survol = Mouvement(self, duree=160)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, self.HAUTEUR_TALON + 7, 10, 5)
        layout.setSpacing(2)
        layout.addWidget(self.texte)
        layout.addStretch()
        layout.addWidget(self.lien)

        self.definir_cliquable(True)

    def set_couleurs(self, couleurs: dict):
        """Applique les couleurs renvoyées par ``couleurs_onglet``."""

        self.couleurs = couleurs
        self.update()

    def definir_cliquable(self, cliquable: bool):
        """Autorise ou non l'ouverture de l'onglet."""

        self.cliquable = cliquable
        self.setCursor(
            Qt.CursorShape.PointingHandCursor
            if cliquable
            else Qt.CursorShape.ArrowCursor
        )
        self.setFocusPolicy(
            Qt.FocusPolicy.TabFocus if cliquable else Qt.FocusPolicy.NoFocus
        )

        # La feuille de style dépend de cette propriété.
        self.lien.setProperty("cliquable", cliquable)
        self.lien.style().unpolish(self.lien)
        self.lien.style().polish(self.lien)

    def definir_textes(self, titre: str, texte: str, lien: str):
        """Renseigne les textes de l'étape."""

        self.titre = titre
        self.texte.setText(texte)
        self.lien.setText(lien)
        self.setAccessibleName(titre)
        self.update()

    # 2.1 -- Souris et clavier -------------------------------------------------

    def _eclairer(self, allumee: bool):
        """Une étape qui ne s'ouvre pas ne réagit pas à la souris."""

        allumee = allumee and self.cliquable
        self._survol.aller(allumee)
        self.survolee.emit(allumee)

    def enterEvent(self, event):
        super().enterEvent(event)
        self._eclairer(True)

    def leaveEvent(self, event):
        super().leaveEvent(event)
        self._eclairer(self.hasFocus())

    def focusInEvent(self, event):
        super().focusInEvent(event)
        self._eclairer(True)

    def focusOutEvent(self, event):
        super().focusOutEvent(event)
        self._eclairer(False)

    def mouseReleaseEvent(self, event):
        """Un clic n'est validé que s'il se termine sur la carte."""

        super().mouseReleaseEvent(event)
        if (
            self.cliquable
            and event.button() == Qt.MouseButton.LeftButton
            and self.rect().contains(event.position().toPoint())
        ):
            self.clic.emit()

    def keyPressEvent(self, event):
        """Entrée et Espace équivalent à un clic."""

        if self.cliquable and event.key() in (
            Qt.Key.Key_Return,
            Qt.Key.Key_Enter,
            Qt.Key.Key_Space,
        ):
            self.clic.emit()
        else:
            super().keyPressEvent(event)

    # 2.2 -- Dessin ------------------------------------------------------------

    def paintEvent(self, event):
        """Dessine le fond, le talon, l'icône et le titre."""

        survol = self._survol.valeur
        zone = QRectF(self.rect()).adjusted(0.75, 0.75, -0.75, -0.75)
        contour = QPainterPath()
        contour.addRoundedRect(zone, self.RAYON, self.RAYON)
        talon = QPainterPath()
        talon.addRect(QRectF(0, 0, self.width(), self.HAUTEUR_TALON))

        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.fillPath(contour, self.couleurs["fond"])
        painter.fillPath(
            contour.intersected(talon),
            melanger(
                self.couleurs["talon_bloc"], self.couleurs["accent"], 0.2 * survol
            ),
        )
        painter.setPen(
            QPen(
                melanger(self.couleurs["bord"], self.couleurs["accent"], survol),
                1 + 0.5 * survol,
            )
        )
        painter.drawPath(contour)

        milieu = self.HAUTEUR_TALON / 2 + 0.5
        self.icone(painter, QPointF(23, milieu), self.TAILLE_ICONE)
        place = QRectF(41, 1, self.width() - 41 - 8, self.HAUTEUR_TALON)
        ecrire_lignes(
            painter,
            place,
            *ajuster_texte(
                self.titre,
                self.font(),
                place,
                tailles=(14, 13, 12, 11, 10),
                graisse=QFont.Weight.Bold,
            ),
            self.couleurs["texte"],
        )
        painter.end()


# 3 -- Itinéraire --------------------------------------------------------------


class Itineraire(QWidget):
    """
    Étapes côte à côte, reliées par une route comme sur la carte de la bannière.

    La route est en pointillés. Elle se trace à l'encre jusqu'à l'étape survolée.
    """

    RAYON_ESCALE = 10.5

    def __init__(self, couleurs: dict, etapes: list[CarteEtape], parent=None):

        super().__init__(parent)
        self.couleurs = couleurs
        self.etapes = etapes
        self._avancee = Mouvement(self, duree=420)

        self.ligne = QHBoxLayout(self)
        self.ligne.setSpacing(10)
        self.set_hauteur_route(28)
        for numero, etape in enumerate(etapes, start=1):
            self.ligne.addWidget(etape, stretch=1)
            etape.survolee.connect(
                lambda allumee, n=numero: self._avancee.aller(n if allumee else 0)
            )

    def set_couleurs(self, couleurs: dict):
        """Applique les couleurs renvoyées par ``couleurs_onglet``."""

        self.couleurs = couleurs
        for etape in self.etapes:
            etape.set_couleurs(couleurs)
        self.update()

    def set_hauteur_route(self, hauteur: int):
        """Change la place de la route, au-dessus des étapes."""

        self.hauteur_route = hauteur
        self.ligne.setContentsMargins(0, hauteur, 0, 0)
        self.update()

    def paintEvent(self, event):
        """Dessine la route, puis une escale numérotée au-dessus de chaque étape."""

        encre = QColor(ENCRE_ROUTE)
        if self.couleurs["sombre"]:
            encre = melanger(encre, "#FFFFFF", 0.3)

        y = self.hauteur_route - self.RAYON_ESCALE - 5
        escales = [QPointF(etape.geometry().center().x(), y) for etape in self.etapes]

        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setBrush(Qt.BrushStyle.NoBrush)

        # -- Route : un arc entre deux escales, tracé au fur et à mesure ---------
        for numero, (depart, arrivee) in enumerate(zip(escales, escales[1:]), 1):
            arc = QPainterPath(depart)
            arc.quadTo((depart + arrivee) / 2 - QPointF(0, 2 * y - 4), arrivee)
            pale = QColor(encre)
            pale.setAlpha(140)
            trait = QPen(pale, 1.5)
            trait.setDashPattern([3, 3.2])
            painter.setPen(trait)
            painter.drawPath(arc)

            part = min(1.0, max(0.0, self._avancee.valeur - numero))
            if part > 0:
                epaisseur, longueur = 2.2, arc.length()
                trait = QPen(encre, epaisseur)
                trait.setCapStyle(Qt.PenCapStyle.FlatCap)
                trait.setDashPattern(
                    [part * longueur / epaisseur, 2 * longueur / epaisseur]
                )
                painter.setPen(trait)
                painter.drawPath(arc)

        # -- Escales -------------------------------------------------------------
        for numero, (escale, etape) in enumerate(zip(escales, self.etapes), 1):
            atteinte = min(1.0, max(0.0, self._avancee.valeur - numero + 1))
            contour = encre if etape.cliquable else self.couleurs["texte_doux"]
            painter.setPen(QPen(contour, 2))
            painter.setBrush(melanger(self.couleurs["fond"], encre, atteinte))
            painter.drawEllipse(escale, self.RAYON_ESCALE, self.RAYON_ESCALE)
            ecrire(
                painter,
                QRectF(escale.x() - 10, escale.y() - 10, 20, 20),
                str(numero),
                police(self.font(), 12, QFont.Weight.ExtraBold),
                melanger(contour, "#FFFFFF", atteinte),
                Qt.AlignmentFlag.AlignHCenter,
            )
        painter.end()
