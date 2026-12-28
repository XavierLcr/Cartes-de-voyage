################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_1_Onglets/onglet_1/                                          #
# Onglet 1.07 – Choix entre la barre de progression et l'animation légère      #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from PyQt6.QtCore import QTimer, pyqtSignal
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
    Conteneur permettant de choisir entre deux représentations de la progression.

    Modes disponibles :
        - "classique" : barre de progression, en thème "clair" ou "sombre".
        - "animation" : vol d'un avion, identique dans les deux thèmes.

    API commune :
        set_texte_haut(texte)
        set_texte_bas(texte)
        set_maximum(maximum)
        set_valeur(valeur)
        set_style(style)
        demarrer()
        arreter()
        terminer(texte)

    Signal :
        fini : la progression peut être retirée de l'écran
    """

    fini = pyqtSignal()

    MODES = ("classique", "animation")

    # Délai (ms) pendant lequel la barre classique reste visible à 100 %.
    DELAI_FIN_CLASSIQUE = 800

    def __init__(
        self,
        mode="classique",
        parent=None,
        theme="clair",
    ):

        super().__init__(parent)

        if mode not in self.MODES:
            raise ValueError(f"Mode inconnu : {mode}. Modes disponibles : {self.MODES}")

        self.mode = mode
        self.theme = theme

        self._creer_widget()
        self._creer_interface()

    # 1.1 -- Création du widget -----------------------------------------------

    def _creer_widget(self):

        if self.mode == "classique":
            self.widget = BarreProgressionVoyage(theme=self.theme)
        else:
            self.widget = AnimationCreationLegere()
            self.widget.fini.connect(self.fini)

    # 1.2 -- Interface ---------------------------------------------------------

    def _creer_interface(self):

        layout = QVBoxLayout(self)

        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        layout.addWidget(self.widget)

    # 1.3 -- API commune : textes ---------------------------------------------

    def set_texte_haut(self, texte):

        self.widget.set_texte_haut(texte)

    # -------------------------------------------------------------------------

    def set_texte_bas(self, texte):

        self.widget.set_texte_bas(texte)

    # 1.4 -- API commune : progression ----------------------------------------

    def set_maximum(self, maximum):

        self.widget.set_maximum(maximum)

    # -------------------------------------------------------------------------

    def set_valeur(self, valeur):

        self.widget.set_valeur(valeur)

    # 1.5 -- Contrôle de l'animation ------------------------------------------

    def demarrer(self):

        self.widget.demarrer()

    # -------------------------------------------------------------------------

    def arreter(self):

        self.widget.arreter()

    # -------------------------------------------------------------------------

    def terminer(self, texte):
        """
        Toutes les cartes sont créées : la barre reste un instant à 100 %, ou
        l'avion atterrit sous le `texte` donné. `fini` est émis ensuite.
        """

        if self.mode == "classique":
            delai = QTimer(self, singleShot=True, interval=self.DELAI_FIN_CLASSIQUE)
            delai.timeout.connect(self.fini)
            delai.start()
        else:
            self.widget.set_texte_haut(texte)
            self.widget.terminer()

    # 1.6 -- Contrôle du thème -------------------------------------------------

    def set_style(self, style):

        # L'animation légère n'a qu'une version.
        if self.mode == "classique":
            self.widget.set_style(style="clair" if style == 1 else "sombre")
