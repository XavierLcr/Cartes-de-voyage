################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_1_Onglets/onglet_info/                                       #
# Onglet d'informations 2 – Cartes de texte                                    #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtWidgets import QFrame, QHBoxLayout, QLabel, QVBoxLayout

from _0_Utilitaires._0_2_fonctions_graphiques import (
    renvoyer_couleur_texte,
    renvoyer_couleur_widget,
)
from _0_Utilitaires._0_3_fonctions_utiles_pyqt6 import _QLabelIcone


# 1 -- Style -------------------------------------------------------------------


def style_cartes(style: int, teinte, nuances) -> str:
    """
    Feuille de style de l'onglet, selon le thème de l'application.

    Avec le style de l'utilisateur (0), les fonds sont tirés au hasard : tous les
    textes prennent alors la couleur lisible sur leur fond.
    """

    def couleur(clair, sombre):
        return renvoyer_couleur_widget(
            style=style, teinte=teinte, nuances=nuances, clair=clair, sombre=sombre
        )

    fond = couleur("#FFFFFF", "#1A2130")
    fond_accent = couleur("#EAF3FB", "#16324A")
    texte = renvoyer_couleur_texte(style=style, couleur=fond)
    texte_accent = renvoyer_couleur_texte(style=style, couleur=fond_accent)

    if style == 0:
        discret = lien = bord = survol = texte
        discret_accent = bord_accent = texte_accent
    elif style == 1:
        discret, discret_accent, lien = "#5B6275", "#4C566B", "#4F56B8"
        bord, survol, bord_accent = "#E1E1F0", "#8E93E0", "#A9CDE6"
    else:
        discret, discret_accent, lien = "#A9B4C6", "#B9CADB", "#9DB2FF"
        bord, survol, bord_accent = "#2C3A4F", "#6F86D8", "#2E7393"

    return f"""
        QScrollArea#zoneInformations {{ border: none; }}
        QWidget#contenuInformations {{ background: transparent; }}
        QLabel#titreSection {{
            background: transparent; font-size: 16px; font-weight: 800;
        }}

        QPushButton#petitBouton {{
            font-size: 12px; font-weight: 700; padding: 5px 12px; border-radius: 8px;
        }}

        QFrame#carte {{
            background-color: {fond};
            border: 1px solid {bord};
            border-radius: 14px;
        }}
        QFrame#carte[cliquable="true"]:hover, QFrame#carte[cliquable="true"]:focus {{
            border: 2px solid {survol};
        }}
        QFrame#carteAccent {{
            background-color: {fond_accent};
            border: 2px solid {bord_accent};
            border-radius: 14px;
        }}

        QFrame#carte QLabel {{ background: transparent; color: {texte}; }}
        QFrame#carteAccent QLabel {{ background: transparent; color: {texte_accent}; }}

        QFrame#carte QLabel#titreCarte {{ font-size: 14px; font-weight: 800; }}
        QFrame#carteAccent QLabel#titreCarte {{ font-size: 16px; font-weight: 800; }}
        QFrame#carte QLabel#texteCarte {{ font-size: 12px; color: {discret}; }}
        QFrame#carteAccent QLabel#texteCarte {{
            font-size: 12px; color: {discret_accent};
        }}
        QFrame#carte QLabel#lienCarte {{
            font-size: 12px; font-weight: 800; color: {lien};
        }}
        QFrame#carte[cliquable="false"] QLabel#lienCarte {{
            font-weight: 500; font-style: italic; color: {discret};
        }}
        QFrame#carte QLabel#numeroCarte {{
            background-color: #5A62C6; color: #FFFFFF; border-radius: 11px;
            font-size: 12px; font-weight: 800;
        }}
    """


# 2 -- Éléments communs --------------------------------------------------------


def creer_texte(nom: str) -> QLabel:
    """Texte sur plusieurs lignes, mis en forme d'après son nom."""

    label = QLabel(wordWrap=True)
    label.setObjectName(nom)
    return label


# 3 -- Étape du mode d'emploi --------------------------------------------------


class CarteEtape(QFrame):
    """Étape numérotée, qui ouvre l'onglet concerné quand on clique dessus."""

    clic = pyqtSignal()

    def __init__(self, numero: int, fonction_dessin, parent=None):
        super().__init__(parent)

        self.setObjectName("carte")

        self.numero = QLabel(str(numero))
        self.numero.setObjectName("numeroCarte")
        self.numero.setFixedSize(22, 22)
        self.numero.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.titre = creer_texte("titreCarte")
        self.texte = creer_texte("texteCarte")
        self.lien = creer_texte("lienCarte")

        haut = QHBoxLayout()
        haut.setSpacing(9)
        haut.addWidget(_QLabelIcone(fonction_dessin=fonction_dessin, taille_px=38))
        haut.addWidget(self.titre, stretch=1)
        haut.addWidget(self.numero, alignment=Qt.AlignmentFlag.AlignTop)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 10, 11, 9)
        layout.setSpacing(5)
        layout.addLayout(haut)
        layout.addWidget(self.texte)
        layout.addStretch()
        layout.addWidget(self.lien)

        self.definir_cliquable(True)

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
        self.setProperty("cliquable", cliquable)
        for widget in (self, self.lien):
            widget.style().unpolish(widget)
            widget.style().polish(widget)

    def definir_textes(self, titre: str, texte: str, lien: str):
        """Renseigne les textes de l'étape."""

        self.titre.setText(titre)
        self.texte.setText(texte)
        self.lien.setText(lien)
        self.setAccessibleName(titre)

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


# 4 -- Ligne d'explication, avec une petite icône ------------------------------


class LigneIcone(QHBoxLayout):
    """Petite icône suivie d'un texte."""

    def __init__(self, fonction_dessin):
        super().__init__()

        self.setSpacing(10)
        self.texte = creer_texte("texteCarte")
        self.addWidget(
            _QLabelIcone(fonction_dessin=fonction_dessin, taille_px=24),
            alignment=Qt.AlignmentFlag.AlignVCenter,
        )
        self.addWidget(self.texte, stretch=1)
