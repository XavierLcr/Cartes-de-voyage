################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_1_Onglets/onglet_1/                                          #
# Onglet 1.07 – Choix entre la barre de progression et l'animation légère      #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from PyQt6.QtCore import pyqtSignal
from PyQt6.QtWidgets import QWidget, QVBoxLayout

from _4_Interface._4_1_Onglets.onglet_1.onglet_1_06_animation_legere import (
    AnimationCreationLegere,
)
from _4_Interface._4_1_Onglets.onglet_1.onglet_1_05_barre_progression import (
    BarreProgressionVoyage,
)


# 1 -- Classe de sélection -----------------------------------------------------


class ProgressionCreationLocale(QWidget):
    """
    Progression affichée à la place du bouton de création des cartes.

    Modes disponibles :
        - "classique" : barre de progression, en thème "clair" ou "sombre" ;
        - "animation" : vol d'un avion, identique dans les deux thèmes.

    Elle se pilote exactement comme l'animation immersive :
        demarrer()
        recevoir_signal(i, nom_pays) : la création de la carte `i` commence
        terminer()                   : toutes les cartes sont créées
        arreter()

    Signal :
        fini : la progression peut être retirée de l'écran
    """

    fini = pyqtSignal()

    MODES = ("classique", "animation")

    def __init__(
        self,
        n: int,
        mode: str = "classique",
        theme: str = "clair",
        texte_attente: str = "Préparation des données",
        texte_carte: str = "Carte en cours de création",
        texte_bas: str = "Création de vos cartes de voyage",
        message_fin: str = "Toutes les cartes ont été ajoutées",
        parent=None,
    ):

        super().__init__(parent)

        if mode not in self.MODES:
            raise ValueError(f"Mode inconnu : {mode}. Modes disponibles : {self.MODES}")

        self.texte_carte = texte_carte
        self.message_fin = message_fin

        if mode == "classique":
            self.widget = BarreProgressionVoyage(theme=theme)
        else:
            self.widget = AnimationCreationLegere()

        self.widget.set_maximum(n)
        self.widget.set_valeur(0)
        self.widget.set_texte_haut(texte_attente)
        self.widget.set_texte_bas(texte_bas)
        self.widget.fini.connect(self.fini)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(self.widget)

    def demarrer(self) -> None:
        """Lance l'animation, pendant la préparation des données."""

        self.widget.demarrer()

    def arreter(self) -> None:
        """Fige l'animation."""

        self.widget.arreter()

    def recevoir_signal(self, i: int, nom_pays: str) -> None:
        """Signale que la création de la carte `i` commence."""

        self.widget.set_valeur(i)
        self.widget.set_texte_haut(f"{self.texte_carte} : {nom_pays}")

    def terminer(self) -> None:
        """
        Toutes les cartes sont créées : la barre reste un instant pleine, ou
        l'avion atterrit. `fini` est émis ensuite.
        """

        self.widget.set_texte_haut(self.message_fin)
        self.widget.terminer()
