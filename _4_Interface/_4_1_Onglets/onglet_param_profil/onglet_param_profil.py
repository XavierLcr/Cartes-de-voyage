################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_1_Onglets/onglet_param_profil                                #
# Paramètres du profil – Onglet complet                                        #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


import os
from functools import partial

from PyQt6.QtWidgets import (
    QWidget,
    QHBoxLayout,
    QVBoxLayout,
    QPushButton,
    QFileDialog,
    QButtonGroup,
    QLabel,
    QLineEdit,
    QSizePolicy,
)
from PyQt6.QtCore import Qt, QTimer, pyqtSignal

from _0_Utilitaires._0_01_fonctions_generales import (
    obtenir_clef_par_valeur,
)
from _0_Utilitaires._0_12_interrupteur import TexteInterrupteur, Interrupteur
from _0_Utilitaires._0_16_selecteur_valeurs import SelecteurValeurs
from _0_Utilitaires._0_18_liste_deroulante import ROLE_MENTION, ListeDeroulante
from _4_Interface._4_1_Onglets.onglet_1.onglet_1_05_barre_progression import (
    BarreProgressionVoyage,
)
from _4_Interface._4_1_Onglets.onglet_1.onglet_1_06_animation_legere import (
    AnimationCreationLegere,
)
from _4_Interface._4_1_Onglets.onglet_1.onglet_1_08_animation_immersive import (
    AnimationTrainPublication,
)
from _4_Interface._4_1_Onglets.onglet_2.onglet_2_02_bloc import Bloc, Panneau
from _4_Interface._4_1_Onglets.onglet_2.onglet_2_01_dessin import (
    couleur_element,
    couleurs_onglet,
)
from _4_Interface._4_1_Onglets.onglet_param_profil.onglet_param_profil_1_interrupteur import (
    InterrupteurTheme,
)
from _4_Interface._4_1_Onglets.onglet_param_profil.onglet_param_profil_2_vignettes import (
    Vignette,
    dessiner_carte_marine,
    dessiner_ciel,
)
from _4_Interface._4_2_Style._4_2_2_styles_complementaires import (
    style_bouton_de_suppression,
)
from _4_Interface._4_3_Dessins._4_3_1_Icones._4_3_1_07_pays_continents import (
    _dessiner_icone_pays_continents,
)
from _4_Interface._4_3_Dessins._4_3_1_Icones._4_3_1_12_peinture import (
    _dessiner_icone_peinture,
)
from _4_Interface._4_3_Dessins._4_3_1_Icones._4_3_1_21_panneaux_destination import (
    _dessiner_icone_voyage,
)
from _4_Interface._4_3_Dessins._4_3_1_Icones._4_3_1_22_email import (
    _dessiner_icone_email,
)
from _4_Interface._4_3_Dessins._4_3_1_Icones._4_3_1_26_copies_secours import (
    _dessiner_icone_copies_secours,
)
from _4_Interface._4_3_Dessins._4_3_1_Icones._4_3_1_30_dossier import (
    _dessiner_icone_dossier,
)
from _4_Interface._4_3_Dessins._4_3_1_Icones._4_3_1_31_langues import (
    _dessiner_icone_langues,
)
from _4_Interface._4_3_Dessins._4_3_1_Icones._4_3_1_32_jour_et_nuit import (
    _dessiner_icone_jour_et_nuit,
)
from _4_Interface._4_3_Dessins._4_3_1_Icones._4_3_1_33_profil import (
    _dessiner_icone_profil,
)

# Nombres de versions gardées pour chaque carte ; None s'il n'y a pas de limite
LIMITES_DE_CARTES = (5, 10, 15, None)

# Langues dont les traductions sont les moins sûres, signalées dans la liste
LANGUES_APPROXIMATIVES = (
    "breton",
    "corse",
    "grec ancien",
    "latin",
    "malgache",
    "tibétain",
    "zoulou",
)


# 1 -- Bouton du dossier -------------------------------------------------------


class BoutonChemin(QPushButton):
    """Bouton dont le texte est raccourci au milieu quand il manque de place."""

    # Bord et marge du style principal, de chaque côté du texte
    MARGE = 20

    def __init__(self, parent=None):

        super().__init__(parent)
        self.texte = ""
        self.setMinimumWidth(130)
        self.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Preferred)

    def definir_texte(self, texte: str):
        """Change le texte complet du bouton."""

        self.texte = texte
        self._raccourcir()

    def _raccourcir(self):
        """Coupe le milieu du chemin, s'il est trop long pour le bouton."""

        self.setText(
            self.fontMetrics().elidedText(
                self.texte,
                Qt.TextElideMode.ElideMiddle,
                self.width() - 2 * self.MARGE,
            )
        )

    def resizeEvent(self, event):
        """Adapte le texte à la nouvelle largeur."""

        super().resizeEvent(event)
        self._raccourcir()


# 2 -- Classe des paramètres individuels ---------------------------------------


class OngletParametresProfil(QWidget):
    """Page des paramètres du profil : langue, dossier, e-mail et animations."""

    # Signaux
    signal_langue = pyqtSignal(str)
    signal_theme_application = pyqtSignal(bool)

    def __init__(self, constantes, fct_traduction):

        super().__init__()

        # Initialisation des variables
        self.langue = "français"
        self.constantes = constantes
        self.fonction_traduction = fct_traduction
        self.dict_langues = constantes.dict_langues_dispo
        self.dossier_stockage = None
        self.theme_application = True
        self.couleurs = couleurs_onglet(style=1)
        self.blocs = []

        # Panneaux, de haut en bas
        ligne = QHBoxLayout()
        ligne.setSpacing(10)
        ligne.addWidget(self._creer_panneau_profil(), stretch=36)
        ligne.addWidget(self._creer_panneau_cartes(), stretch=64)

        layout = QVBoxLayout(self)
        layout.setSpacing(8)
        layout.addLayout(ligne)
        layout.addWidget(self._creer_panneau_animation(), stretch=1)

        # Nouveau nom et suppression, pour le profil choisi
        self.renommer_profil = QPushButton()
        self.renommer_profil.setStyleSheet(
            "QPushButton { font-size: 12px; padding: 6px 16px; }"
        )
        self.suppression_profil = QPushButton()
        self.actions_profil = QWidget()
        actions = QHBoxLayout(self.actions_profil)
        actions.setContentsMargins(0, 0, 0, 0)
        actions.setSpacing(8)
        actions.addStretch(1)
        actions.addWidget(self.renommer_profil)
        actions.addWidget(self.suppression_profil)
        layout.addWidget(self.actions_profil)

        self.signal_theme_application.emit(self.theme_application)

    # 2.1 -- Construction ------------------------------------------------------

    def _creer_bloc(self, icone) -> Bloc:
        """Crée un bloc qui suivra les couleurs de l'onglet."""

        bloc = Bloc(self.couleurs, icone)
        bloc.setMinimumHeight(48)
        self.blocs.append(bloc)
        return bloc

    @staticmethod
    def _creer_texte() -> QLabel:
        """Crée le nom d'un réglage, sur plusieurs lignes si besoin."""

        texte = QLabel()
        texte.setWordWrap(True)
        texte.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Preferred)
        return texte

    @staticmethod
    def _empiler(panneau: Panneau, blocs: list):
        """Place des blocs de même hauteur les uns sous les autres."""

        colonne = QVBoxLayout()
        colonne.setSpacing(7)
        for bloc in blocs:
            colonne.addWidget(bloc, stretch=1)
        panneau.accueillir_reglages(colonne)

    def _creer_panneau_profil(self) -> Panneau:
        """Langue, adresse e-mail et thème de l'application."""

        # Langue
        self.langues_dispos = ListeDeroulante()
        self.langues_dispos.addItems(
            ["Français", "English"]
            + sorted(
                langue
                for langue in self.dict_langues.values()
                if langue not in {"Français", "English"}
            )
        )
        self.langues_dispos.setSizePolicy(
            QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Preferred
        )
        self.langues_dispos.currentIndexChanged.connect(self.get_langue)
        self.label_langue = self._creer_texte()
        bloc_langue = self._creer_bloc(_dessiner_icone_langues)
        bloc_langue.ajouter(self.label_langue, stretch=5)
        bloc_langue.ajouter(self.langues_dispos, stretch=8)

        # Adresse e-mail
        self.email_input = QLineEdit()
        self.email_input.setPlaceholderText("...")
        self.email_input.setStyleSheet("QLineEdit { padding: 6px 9px; }")
        self.email_input.setSizePolicy(
            QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Preferred
        )
        self.label_email = self._creer_texte()
        self.bloc_email = self._creer_bloc(
            partial(
                _dessiner_icone_email,
                arobase=True,
                couleur="#6CD9F1",
                couleur_badge="#F58E3B",
            )
        )
        self.bloc_email.ajouter(self.label_email, stretch=5)
        self.bloc_email.ajouter(self.email_input, stretch=8)

        # Thème de l'application
        self.theme_application_bouton = InterrupteurTheme()
        self.theme_application_bouton.stateChanged.connect(self.set_theme_application)
        self.label_theme = self._creer_texte()
        bloc_theme = self._creer_bloc(_dessiner_icone_jour_et_nuit)
        bloc_theme.ajouter(self.label_theme, stretch=1)
        bloc_theme.ajouter(self.theme_application_bouton)

        self.panneau_profil = Panneau(self.couleurs, _dessiner_icone_profil)
        self._empiler(self.panneau_profil, [bloc_langue, self.bloc_email, bloc_theme])
        return self.panneau_profil

    def _creer_panneau_cartes(self) -> Panneau:
        """Dossier, cartes à publier et nombre de versions à garder."""

        # Dossier de stockage, et son ouverture après la publication des cartes
        self.dossier_stockage_bouton = BoutonChemin()
        self.dossier_stockage_bouton.clicked.connect(self.choisir_dossier)
        self.dossier_stockage_ouverture = Interrupteur()
        self.label_ouverture = TexteInterrupteur(self.dossier_stockage_ouverture)
        self.label_ouverture.setWordWrap(False)
        self.bloc_dossier = self._creer_bloc(_dessiner_icone_dossier)
        self.bloc_dossier.ajouter(self.dossier_stockage_bouton, stretch=1)
        self.bloc_dossier.ajouter(self.label_ouverture)
        self.bloc_dossier.ajouter(self.dossier_stockage_ouverture)

        # Cartes à faible granularité
        self.sortir_cartes_granu_inf = Interrupteur()
        self.label_granu_inf = TexteInterrupteur(self.sortir_cartes_granu_inf)
        self.bloc_granu_inf = self._creer_bloc(_dessiner_icone_pays_continents)
        self.bloc_granu_inf.ajouter(self.label_granu_inf, stretch=1)
        self.bloc_granu_inf.ajouter(self.sortir_cartes_granu_inf)

        # Nombre limite de cartes
        self.limite_de_cartes = SelecteurValeurs(
            valeurs=[str(limite) for limite in LIMITES_DE_CARTES],
            valeur_initiale_index=1,
        )
        self.limite_de_cartes.setFixedHeight(38)
        self.label_nb_copies_cartes = self._creer_texte()
        self.bloc_copies = self._creer_bloc(_dessiner_icone_copies_secours)
        self.bloc_copies.ajouter(self.label_nb_copies_cartes, stretch=10)
        self.bloc_copies.ajouter(self.limite_de_cartes, stretch=19)

        self.panneau_cartes = Panneau(self.couleurs, _dessiner_icone_peinture)
        self._empiler(
            self.panneau_cartes,
            [self.bloc_dossier, self.bloc_granu_inf, self.bloc_copies],
        )
        return self.panneau_cartes

    def _creer_panneau_animation(self) -> Panneau:
        """Suivi de la progression : une vignette pour chaque animation."""

        # L'ordre des vignettes est celui des numéros gardés dans la sauvegarde.
        self.type_animation = QButtonGroup(self)
        self.vignettes = [
            Vignette(
                clef=nom,
                creer_animation=fonction,
                couleurs=self.couleurs,
                decor=decor,
            )
            for nom, fonction, decor in (
                ("barre_simple", self._creer_barre, dessiner_carte_marine),
                ("avion", self._creer_avion, dessiner_ciel),
                ("train", self._creer_train, None),
            )
        ]

        ligne = QHBoxLayout()
        ligne.setSpacing(10)
        for i, vignette in enumerate(self.vignettes):
            self.type_animation.addButton(vignette, i)
            ligne.addWidget(vignette, stretch=1)
        self.vignettes[1].setChecked(True)

        # Les images sont préparées l'une après l'autre, une fois l'onglet affiché.
        self._preparation = QTimer(
            self, singleShot=True, interval=40, timeout=self._preparer_vignette
        )

        self.panneau_animation = Panneau(self.couleurs, _dessiner_icone_voyage)
        self.panneau_animation.accueillir_reglages(ligne)
        return self.panneau_animation

    # 2.2 -- Vignettes des animations ------------------------------------------

    def _illustrer(self, animation: QWidget, largeur: int):
        """Donne à une barre ou à un billet l'aspect d'une création en cours."""

        pays = self.constantes.pays_differentes_langues.get("Italy", {})
        animation.resize(largeur, animation.height())
        animation.set_texte_haut(pays.get(self.langue, "Italia"))
        animation.set_texte_bas(
            self.fonction_traduction("progression_locale_texte_bas")
        )
        animation.set_maximum(12)
        animation.set_valeur(5)

    def _creer_barre(self, largeur: int, hauteur: int) -> QWidget:
        """Crée la barre de progression montrée en exemple."""
        barre = BarreProgressionVoyage(
            theme="sombre" if self.couleurs["sombre"] else "clair"
        )
        self._illustrer(barre, largeur)
        return barre

    def _creer_avion(self, largeur: int, hauteur: int) -> QWidget:
        """Crée l'animation de l'avion montrée en exemple."""
        avion = AnimationCreationLegere()
        self._illustrer(avion, largeur)
        avion.montrer_en_route()
        return avion

    def _creer_train(self, largeur: int, hauteur: int) -> QWidget:
        """Crée l'animation du train montrée en exemple."""
        # Plus petit que d'habitude, le train va moins vite.
        train = AnimationTrainPublication(n=1, vitesse=largeur * 0.4)
        train.resize(largeur, hauteur)
        train.montrer_en_route()
        return train

    def _preparer_vignette(self):
        """Prépare la prochaine image qui manque, si l'onglet est affiché."""

        if not self.isVisible():
            return

        for vignette in self.vignettes:
            if not vignette.a_jour:
                vignette.preparer()
                self._preparation.start()
                return

    def _renouveler_vignettes(self, *numeros: int):
        """Refait des images, dont la langue ou les couleurs ont changé."""

        for i in numeros:
            self.vignettes[i].renouveler()
        self._preparation.start()

    def showEvent(self, event):
        """Lance la préparation des images qui manquent."""

        super().showEvent(event)
        self._preparation.start()

    # 2.3 -- Langue et style ---------------------------------------------------

    def get_langue(self):
        """Lit la langue choisie, et l'annonce à l'application."""
        self.langue = obtenir_clef_par_valeur(
            dictionnaire=self.dict_langues,
            valeur=self.langues_dispos.currentText(),
        )
        self.signal_langue.emit(self.langue)

    def _signaler_langues_approximatives(self):
        """Prévient que certaines langues sont traduites approximativement."""

        mention = self.fonction_traduction("langue_approximative")
        for langue in LANGUES_APPROXIMATIVES:
            self.langues_dispos.setItemData(
                self.langues_dispos.findText(self.dict_langues[langue]),
                mention,
                ROLE_MENTION,
            )

        # La liste fermée, trop étroite, ne montre que le nom de la langue
        self.langues_dispos.setToolTip(
            mention if self.langue in LANGUES_APPROXIMATIVES else ""
        )

    def set_langue(self):
        """Traduit tous les textes de la page."""

        trad = self.fonction_traduction

        # Profil
        self.panneau_profil.setTitle(trad("nom_individu_label"))
        self.label_langue.setText(trad("langue_individu"))
        self._signaler_langues_approximatives()
        self.label_email.setText(trad("email_groupbox"))
        self.bloc_email.setToolTip(trad("email_tooltip", suffixe="."))
        self.label_theme.setText(trad("theme_application"))

        # Préférences de cartes
        self.panneau_cartes.setTitle(trad("preferences_cartes_groupbox"))

        # Dossier
        self.dossier_stockage_bouton.definir_texte(
            trad("dossier_stockage_individu")
            if self.dossier_stockage is None
            else os.sep.join(os.path.normpath(self.dossier_stockage).split(os.sep)[-3:])
        )
        self.dossier_stockage_bouton.setToolTip(
            trad("dossier_stockage_titre")
            if self.dossier_stockage is None
            else f"{trad('dossier_stockage_titre')} :\n{self.dossier_stockage}"
        )
        self.label_ouverture.setText(trad("dossier_stockage_ouverture"))
        self.bloc_dossier.setToolTip(trad("dossier_stockage_ouverture_description"))

        # Sorties des cartes avec une faible granularité
        self.label_granu_inf.setText(
            trad("publier_cartes_faible_granularite_uniquement", largeur_max=None)
        )
        self.bloc_granu_inf.setToolTip(
            trad(
                clef="description_publier_cartes_faible_granularite_uniquement",
                largeur_max=None,
            )
        )

        # Nombre limite de cartes
        self.label_nb_copies_cartes.setText(trad("nombre_exemplaires_cartes"))
        self.bloc_copies.setToolTip(
            trad("description_nombre_exemplaires_cartes", suffixe=".")
        )
        self.limite_de_cartes.definir_valeurs(
            [
                str(limite) if limite else trad("pas_de_limite_de_cartes")
                for limite in LIMITES_DE_CARTES
            ]
        )

        # Type d'animation
        self.panneau_animation.setTitle(trad("type_animation_titre"))
        for vignette in self.vignettes:
            vignette.setText(trad(f"type_animation_{vignette.clef}"))
        self.vignettes[2].setToolTip(trad("type_animation_tooltip", suffixe="."))
        self._renouveler_vignettes(0, 1)

        # Nom et suppression du profil
        self.renommer_profil.setText(trad("renommer_profil"))
        self.suppression_profil.setText(trad("supprimer_profil"))

    def set_style(self, style: int, teinte=None, nuances=None, sombre=False):
        """
        Applique le style de l'application à l'onglet.

        Avec le thème des cartes (style 0), seuls les petits éléments en prennent
        les couleurs : `sombre` donne alors celles des cadres.
        """

        etait_sombre = self.couleurs["sombre"]
        self.couleurs = couleurs_onglet(
            style=style, teinte=teinte, nuances=nuances, sombre=sombre
        )
        sombre = self.couleurs["sombre"]

        for element in (
            self.panneau_profil,
            self.panneau_cartes,
            self.panneau_animation,
            *self.blocs,
            *self.vignettes,
        ):
            element.set_couleurs(self.couleurs)

        for interrupteur in (
            self.dossier_stockage_ouverture,
            self.sortir_cartes_granu_inf,
        ):
            interrupteur.set_style(style=style, preset=nuances or {}, teintes=teinte)

        self.limite_de_cartes.set_style(
            style="sombre" if sombre else "clair",
            accent=couleur_element(self.couleurs, "limite_de_cartes"),
        )
        self.suppression_profil.setStyleSheet(
            style_bouton_de_suppression(sombre=sombre)
            + "QPushButton { padding: 6px 16px; }"
        )

        if sombre != etait_sombre:
            self._renouveler_vignettes(0)

    # 2.4 -- Valeurs des paramètres --------------------------------------------

    def set_profil_choisi(self, choisi: bool):
        """Cache les boutons qui agissent sur un profil quand il n'y en a pas."""

        self.actions_profil.setVisible(choisi)

    def get_dossier(self):
        return self.dossier_stockage

    def set_dossier(self, dossier):
        """Change le dossier des cartes."""
        self.dossier_stockage = dossier
        self.set_langue()

    def choisir_dossier(self):
        """Demande un dossier à l'utilisateur."""
        dossier = QFileDialog.getExistingDirectory(
            self, self.fonction_traduction("dossier_stockage_pop_up")
        )
        if dossier:
            self.set_dossier(dossier=dossier)

    def get_ouvrir_dossier(self):
        return self.dossier_stockage_ouverture.isChecked()

    def set_ouvrir_dossier(self, ouvrir):
        self.dossier_stockage_ouverture.setChecked(ouvrir)

    def get_theme_application(self):
        return self.theme_application

    def set_theme_application(self, theme: bool):
        self.theme_application = theme
        self.signal_theme_application.emit(self.theme_application)

    def get_sortir_cartes_granu_inf(self):
        return self.sortir_cartes_granu_inf.isChecked()

    def set_sortir_cartes_granu_inf(self, sortir):
        self.sortir_cartes_granu_inf.setChecked(sortir)

    def get_limite_de_cartes(self):
        return LIMITES_DE_CARTES[self.limite_de_cartes.obtenir_valeur()]

    def set_limite_de_cartes(self, n_limite: int | None):
        """Change le nombre maximal de cartes (None : aucune limite)."""
        self.limite_de_cartes.definir_valeur(
            index=LIMITES_DE_CARTES.index(
                n_limite if n_limite in LIMITES_DE_CARTES else None
            )
        )

    def get_email(self):
        return self.email_input.text()

    def set_email(self, email: str):
        self.email_input.setText(email)

    def get_type_animation(self):
        return self.type_animation.checkedId()

    def initialiser_param_profil(self, **kwargs):
        """Remet la page dans l'état enregistré avec le profil."""

        # Récupération des valeurs avec des valeurs par défaut
        langue = kwargs.get("langue", None)
        dossier = kwargs.get("dossier_stockage", None)
        ouvrir_dossier = kwargs.get("ouvrir_dossier_stockage", False)
        sortir_cartes_granu_inf = kwargs.get("sortir_cartes_granu_inf", False)
        n_limite_cartes = kwargs.get("limite_n_cartes", 10)
        theme_application = kwargs.get("theme_application", True)
        adresse_email = kwargs.get("adresse_email", "")
        type_animation = kwargs.get("type_animation") or 0

        # Type de l'animation
        self.type_animation.button(type_animation).setChecked(True)

        # Langue
        self.langues_dispos.setCurrentIndex(
            self.langues_dispos.findText(
                self.dict_langues.get(langue or self.langue, "Français")
            )
        )
        self.get_langue()

        # Dossier
        self.set_dossier(dossier=dossier)
        self.set_ouvrir_dossier(ouvrir=ouvrir_dossier)

        # Thème de l'application
        self.theme_application_bouton.set_position(checked=theme_application)

        # Sortir les cartes à une granularité inférieure
        self.set_sortir_cartes_granu_inf(sortir=sortir_cartes_granu_inf)

        # Limite de cartes
        self.set_limite_de_cartes(n_limite=n_limite_cartes)

        # Adresse e-mail
        self.set_email(email=adresse_email)

    def creer_dict_parametres(self):
        """Paramètres de la page, à enregistrer avec le profil."""

        return {
            # Adresse e-mail
            "adresse_email": self.get_email(),
            # Thème de l'application
            "theme_application": self.get_theme_application(),
            # Paramètres de stockage
            "dossier_stockage": self.get_dossier(),
            "ouvrir_dossier_stockage": self.get_ouvrir_dossier(),
            # Paramètres des cartes
            "sortir_cartes_granu_inf": self.get_sortir_cartes_granu_inf(),
            "limite_n_cartes": self.get_limite_de_cartes(),
            "type_animation": self.get_type_animation(),
        }
