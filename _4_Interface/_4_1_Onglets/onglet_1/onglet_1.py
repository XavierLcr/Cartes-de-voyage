################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_1_Onglets/onglet_1/                                          #
# Onglet 1 – Création de l'onglet complet                                      #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


import os, multiprocessing, random
from functools import partial
from queue import Empty

from PyQt6.QtCore import QTimer
from PyQt6.QtGui import QColor
from PyQt6.QtWidgets import (
    QWidget,
    QHBoxLayout,
    QVBoxLayout,
    QLabel,
    QLayout,
    QSizePolicy,
    QStackedLayout,
    QStackedWidget,
)

from _0_Utilitaires._0_1_fonctions_utiles_gen import (
    obtenir_clef_par_valeur,
)
from _0_Utilitaires._0_07_fonctions_voyages import trier_noms
from _0_Utilitaires._0_3_fonctions_utiles_pyqt6 import (
    reset_combo,
    restaurer_valeur_combo,
)
from _0_Utilitaires._0_11_classes_pop_up import PopupInfo
from _0_Utilitaires._0_12_toggle_checkbox import ToggleSwitch
from _0_Utilitaires._0_16_selecteur_valeurs import SelecteurValeurs
from _0_Utilitaires._0_17_compte_email import lire_compte_email
from _0_Utilitaires._0_18_liste_deroulante import ListeDeroulante
from _0_Utilitaires._0_20_textes import TexteAjuste
from _0_Utilitaires._0_23_journal import journal, signaler_erreur
from _3_Calculs._3_6_coloriage import (
    COLORIAGES,
    DESSINS,
    CONTINENT_INCONNU,
    DRAPEAUX,
    NUANCES_CONTINENTS,
    TEINTE_DRAPEAU,
    VISITES,
    continents_des_pays,
)
from _4_Interface._4_1_Onglets.onglet_1.onglet_1_01_godets import ChoixFond
from _4_Interface._4_1_Onglets.onglet_1.onglet_1_02_vignettes import (
    CADRAGES,
    Coloriage,
    VignetteCarte,
    dessiner_icone_visite,
)
from _4_Interface._4_1_Onglets.onglet_1.onglet_1_03_bouton import BoutonCreationCartes
from _4_Interface._4_1_Onglets.onglet_1.onglet_1_04_publication_cartes import (
    CreerCartes,
    executer_creation_cartes,
)
from _4_Interface._4_1_Onglets.onglet_1.onglet_1_07_progression_locale import (
    ProgressionCreationLocale,
)
from _4_Interface._4_1_Onglets.onglet_1.onglet_1_08_animation_immersive import (
    AnimationTrainPublication,
)
from _4_Interface._4_1_Onglets.onglet_1.onglet_1_09_compte_email import (
    FenetreCompteEmail,
)
from _4_Interface._4_1_Onglets.onglet_1.onglet_1_10_nuancier import (
    DRAPEAUX_MAX,
    PAYS_EXEMPLE,
    Nuancier,
    couleurs_des_drapeaux,
    couleurs_des_teintes,
    couleurs_des_visites,
    images_des_pays,
)
from _4_Interface._4_1_Onglets.onglet_1.onglet_1_11_curseur import (
    CurseurQualite,
    dessiner_icone_qualite,
)
from _4_Interface._4_1_Onglets.onglet_2.onglet_2_bloc import Bloc, Fiche, Panneau
from _4_Interface._4_1_Onglets.onglet_2.onglet_2_dessin import (
    couleur_element,
    couleurs_onglet,
)
from _4_Interface._4_3_Dessins._4_3_1_Icones._4_3_1_29_email import (
    _dessiner_icone_email,
)
from _4_Interface._4_3_Dessins._4_3_1_Icones._4_3_1_30_stylo import (
    _dessiner_icone_stylo_plume,
)
from _4_Interface._4_3_Dessins._4_3_1_Icones._4_3_1_42_carte_pliee import (
    _dessiner_icone_carte_pliee,
)
from _4_Interface._4_3_Dessins._4_3_1_Icones._4_3_1_43_loupe import (
    _dessiner_icone_loupe,
)
from _4_Interface._4_3_Dessins._4_3_1_Icones._4_3_1_44_palette import (
    _dessiner_icone_palette,
)
from _4_Interface._4_3_Dessins._4_3_1_Icones._4_3_1_45_imprimante import (
    _dessiner_icone_imprimante,
)
from _4_Interface._4_3_Dessins._4_3_1_Icones._4_3_1_46_teintes import (
    _dessiner_icone_teintes,
)
from _4_Interface._4_3_Dessins._4_3_1_Icones._4_3_1_47_pinceau import (
    _dessiner_icone_pinceau,
)
from _4_Interface._4_3_Dessins._4_3_1_Icones._4_3_1_48_pot_de_peinture import (
    _dessiner_icone_pot_de_peinture,
)
from _4_Interface._4_3_Dessins._4_3_1_Icones._4_3_1_49_fenetre_coloree import (
    _dessiner_icone_fenetre_coloree,
)
from _4_Interface._4_3_Dessins._4_3_1_Icones._4_3_1_50_image import (
    _dessiner_icone_image,
)

# Listes plus basses que les autres, dont elles gardent les couleurs
STYLE_LISTE = """
    QComboBox {
        border-radius: 7px;
        padding: 2px 8px;
        padding-right: 24px;
        min-height: 20px;
        font-size: 12px;
    }
"""

# Réglages du panneau « Cartes à publier »
CARTES_A_PUBLIER = (
    "carte_du_monde",
    "cartes_des_pays",
    "asie",
    "amerique",
    "afrique",
    "europe",
    "moyen_orient",
    "autres_regions",
)


# 1 -- Classe de l'onglet des paramètres de cartes -----------------------------


class OngletParametres(QWidget):

    def __init__(self, constantes, fct_traduction):

        super().__init__()

        self.constantes = constantes
        self.fonction_traduction = fct_traduction
        self.langue = "français"

        # --------------------------------------------------------------------------
        # Processus de création des cartes
        # --------------------------------------------------------------------------

        self.processus_creation = None
        self.file_messages_creation = None

        self.timer_messages_creation = QTimer(self)
        self.timer_messages_creation.setInterval(30)
        self.timer_messages_creation.timeout.connect(self._lire_messages_creation)

        # --------------------------------------------------------------------------
        # Pages de l'onglet
        # --------------------------------------------------------------------------

        self.layout_principal = QStackedLayout()
        self.setLayout(self.layout_principal)

        # --------------------------------------------------------------------------
        # Page 1 : paramètres des cartes
        # --------------------------------------------------------------------------

        self.page_parametres = QWidget()

        layout = QVBoxLayout(self.page_parametres)
        layout.setContentsMargins(9, 9, 9, 3)

        self.layout_principal.addWidget(self.page_parametres)

        # --------------------------------------------------------------------------
        # Page 2 : animation immersive (uniquement pour le mode "immersif")
        # --------------------------------------------------------------------------

        # Valeurs possibles : "immersif", "animation", "classique"
        self.mode_progression = "classique"

        self.page_animation = QWidget()
        self.layout_animation = QVBoxLayout(self.page_animation)
        self.layout_animation.setContentsMargins(0, 0, 0, 0)

        self.layout_principal.addWidget(self.page_animation)

        # La page normale est affichée au lancement.
        self.layout_principal.setCurrentWidget(self.page_parametres)

        # Progression affichée : elle occupe toute la page en mode "immersif" et
        # remplace le bouton de création dans les autres modes.
        self.progression = None
        self._indice_publication = 0

        # --------------------------------------------------------------------------
        # Panneaux
        # --------------------------------------------------------------------------

        self.couleurs = couleurs_onglet(style=1)
        self.elements = []  # blocs, fiches et vignettes, qui suivent les couleurs
        self.contenu_nuancier = None
        self.pays_visites = []

        ligne = QHBoxLayout()
        ligne.setSpacing(10)
        ligne.addWidget(self._creer_panneau_granularite(), stretch=34)
        ligne.addWidget(self._creer_panneau_esthetique(), stretch=35)
        ligne.addWidget(self._creer_panneau_publication(), stretch=31)

        layout.setSpacing(7)
        layout.addWidget(self._creer_panneau_cartes(), stretch=40)
        layout.addLayout(ligne, stretch=60)
        self._colorier_vignettes()

        # --------------------------------------------------------------------------
        # Zone d'action : bouton « Créer cartes » OU progression locale
        # --------------------------------------------------------------------------

        # Bouton de création
        self.creation_cartes_bouton = BoutonCreationCartes(
            fonction_traduction=self.fonction_traduction, parent=self
        )

        # Conteneur qui accueillera la progression locale
        self.conteneur_progression_locale = QWidget()
        self.layout_progression_locale = QVBoxLayout(self.conteneur_progression_locale)
        self.layout_progression_locale.setContentsMargins(0, 0, 0, 0)

        # Pile : un seul des deux est visible à la fois
        self.zone_action = QStackedWidget()
        self.zone_action.addWidget(self.creation_cartes_bouton)  # index 0
        self.zone_action.addWidget(self.conteneur_progression_locale)  # index 1
        self.zone_action.setCurrentWidget(self.creation_cartes_bouton)

        # IMPORTANT : le bouton « Créer cartes » n'est PAS ajouté ici. Il
        # appartient déjà à `zone_action` ; l'ajouter une seconde fois au layout
        # l'en retirerait.
        layout.addWidget(self.zone_action)

    # 2 -- Construction des panneaux -------------------------------------------

    def _creer_bloc(self, icone) -> Bloc:
        """Crée un bloc qui suivra les couleurs de l'onglet."""

        bloc = Bloc(self.couleurs, icone)
        bloc.ligne.setContentsMargins(Bloc.LARGEUR_TALON + 8, 3, 8, 3)
        bloc.setMinimumHeight(30)
        self.elements.append(bloc)
        return bloc

    def _creer_panneau(self, icone, contenu: QLayout) -> Panneau:
        """Crée un panneau autour de réglages déjà disposés."""

        panneau = Panneau(self.couleurs, icone)
        panneau.accueillir_reglages(contenu)
        contenu.setContentsMargins(10, Panneau.HAUTEUR_TALON + 7, 10, 10)
        self.elements.append(panneau)
        return panneau

    @staticmethod
    def _creer_liste() -> ListeDeroulante:
        """Crée une liste assez basse pour tenir dans un bloc."""

        liste = ListeDeroulante()
        liste.setStyleSheet(STYLE_LISTE)
        liste.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Fixed)
        return liste

    def _creer_panneau_cartes(self) -> Panneau:
        """Cartes à publier : une vignette par carte, et le choix des pays."""

        self.coloriage = Coloriage(self.constantes.direction_donnees_application)
        self.coloriage.regions = self.constantes.liste_regions_monde
        self.continents = continents_des_pays(self.constantes.liste_regions_monde)

        ligne = QHBoxLayout()
        ligne.setSpacing(7)
        self.vignettes = []
        for clef in (*CADRAGES, "pays"):
            vignette = VignetteCarte(clef, self.coloriage, self.couleurs)
            self.vignettes.append(vignette)
            ligne.addWidget(vignette, stretch=1)
        self.elements += self.vignettes

        (
            self.carte_monde,
            self.afrique,
            self.amerique,
            self.asie,
            self.europe,
            self.moyen_orient,
            self.autres_regions,
            self.carte_pays,
        ) = self.vignettes

        # Pays dont les cartes sont publiées, au-dessus de leur vignette
        self.label_pays_detail = QLabel()
        self.cartes_pays_detail = self._creer_liste()
        self.cartes_pays_detail.setSizePolicy(
            QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed
        )
        self.cartes_pays_detail.setFixedWidth(215)
        self.choix_pays = QWidget(objectName="choix_pays")
        ligne_pays = QHBoxLayout(self.choix_pays)
        ligne_pays.setContentsMargins(0, 0, 0, 0)
        ligne_pays.setSpacing(8)
        ligne_pays.addWidget(self.label_pays_detail)
        ligne_pays.addWidget(self.cartes_pays_detail)
        self.carte_pays.toggled.connect(self.choix_pays.setEnabled)

        self.carte_pays.setChecked(True)
        self.europe.setChecked(True)

        self.panneau_cartes = self._creer_panneau(_dessiner_icone_carte_pliee, ligne)
        self.panneau_cartes.placer_sur_talon(self.choix_pays)
        return self.panneau_cartes

    def _creer_panneau_granularite(self) -> Panneau:
        """Finesse des cartes, et noms des territoires."""

        # Granularité des pays visités, puis des autres
        self.granularite_visite = SelecteurValeurs(
            valeurs=["Pays", "Région", "Département", "Amusant"],
            layout_horizontal=False,
        )
        self.granularite_fond = SelecteurValeurs(
            valeurs=["Pays", "Région", "Département"], layout_horizontal=False
        )
        self.fiches = []
        ligne = QHBoxLayout()
        ligne.setSpacing(7)
        for selecteur, visite in (
            (self.granularite_visite, True),
            (self.granularite_fond, False),
        ):
            selecteur.setMinimumHeight(92)
            fiche = Fiche(
                self.couleurs, partial(dessiner_icone_visite, visite=visite), selecteur
            )
            self.fiches.append(fiche)
            ligne.addWidget(fiche, stretch=1)
        self.elements += self.fiches

        # Possibilité d'écrire le nom du territoire sur la carte
        self.labellisation_checkbox = ToggleSwitch()
        self.label_labellisation = TexteAjuste(self.labellisation_checkbox)
        self.bloc_labellisation = self._creer_bloc(_dessiner_icone_stylo_plume)
        self.bloc_labellisation.ajouter(self.label_labellisation, stretch=1)
        self.bloc_labellisation.ajouter(self.labellisation_checkbox)

        colonne = QVBoxLayout()
        colonne.setSpacing(6)
        colonne.addLayout(ligne, stretch=1)
        colonne.addWidget(self.bloc_labellisation)
        self.bloc_labellisation.setFixedHeight(34)

        self.panneau_granularite = self._creer_panneau(_dessiner_icone_loupe, colonne)
        return self.panneau_granularite

    def _creer_panneau_esthetique(self) -> Panneau:
        """Thème, teintes et arrière-plan des cartes, et leur usage à l'écran."""

        # Choix du thème
        self.theme_label = TexteAjuste()
        self.theme_combo = self._creer_liste()
        bloc_theme = self._creer_bloc(_dessiner_icone_pinceau)
        bloc_theme.ajouter(self.theme_label, stretch=3)
        bloc_theme.ajouter(self.theme_combo, stretch=8)

        # Choix des teintes, avec des exemples des couleurs obtenues
        self.color_label = TexteAjuste()
        self.color_combo = self._creer_liste()
        self.nuancier = Nuancier()
        bloc_teintes = self._creer_bloc(_dessiner_icone_teintes)
        bloc_teintes.ajouter_rangees(
            [(self.color_label, 3), (self.color_combo, 8)], [(self.nuancier, 1)]
        )

        # Choix de la couleur de fond
        self.couleur_fond_label = TexteAjuste()
        self.fond = ChoixFond(self.constantes.dictionnaire_arriere_plans, self.couleurs)
        self.fond.couleur_changee.connect(self._colorier_vignettes)
        self.elements.append(self.fond)
        self.bloc_fond = self._creer_bloc(_dessiner_icone_pot_de_peinture)
        self.bloc_fond.ajouter(self.couleur_fond_label, stretch=1)
        self.bloc_fond.ajouter(self.fond)

        # Utilisation ou non du thème dans l'interface
        self.utiliser_theme = ToggleSwitch()
        self.label_utiliser_theme = TexteAjuste(self.utiliser_theme)
        self.bloc_utiliser_theme = self._creer_bloc(_dessiner_icone_fenetre_coloree)
        self.bloc_utiliser_theme.ajouter(self.label_utiliser_theme, stretch=1)
        self.bloc_utiliser_theme.ajouter(self.utiliser_theme)

        colonne = QVBoxLayout()
        colonne.setSpacing(5)
        colonne.addWidget(bloc_theme, stretch=33)
        colonne.addWidget(bloc_teintes, stretch=53)
        colonne.addWidget(self.bloc_fond, stretch=34)
        colonne.addWidget(self.bloc_utiliser_theme, stretch=33)

        self.panneau_esthetique = self._creer_panneau(_dessiner_icone_palette, colonne)
        return self.panneau_esthetique

    def _creer_panneau_publication(self) -> Panneau:
        """Format et qualité des images, et envoi par e-mail."""

        # Choix du format d'image
        self.label_format = TexteAjuste()
        self.format_cartes = self._creer_liste()
        self.format_cartes.addItems(
            ["png", "jpg", "svg", "pdf", "tif", "webp", "raw", "ps"]
        )
        bloc_format = self._creer_bloc(_dessiner_icone_image)
        bloc_format.ajouter(self.label_format, stretch=1)
        bloc_format.ajouter(self.format_cartes, stretch=1)

        # Curseur pour la qualité de l’image
        self.curseur_qualite_min = self.constantes.parametres_application.get(
            "qualite_min", 100
        )
        self.curseur_qualite_max = self.constantes.parametres_application.get(
            "qualite_max", 4500
        )
        self.curseur_qualite = CurseurQualite(self.couleurs)
        self.curseur_qualite.setMinimum(self.curseur_qualite_min)
        self.curseur_qualite.setMaximum(self.curseur_qualite_max)
        self.curseur_qualite.setValue(
            int((self.curseur_qualite_min + self.curseur_qualite_max) / 2)
        )
        self.elements.append(self.curseur_qualite)

        self.label_qualite = TexteAjuste()
        self.label_qualite_min = TexteAjuste()
        self.label_qualite_max = TexteAjuste()
        bloc_qualite = self._creer_bloc(
            lambda painter, centre, taille: dessiner_icone_qualite(
                painter, centre, taille, part=self.curseur_qualite.part()
            )
        )
        bloc_qualite.ajouter_rangees(
            [(self.label_qualite, 1)],
            [
                (self.label_qualite_min, 0),
                (self.curseur_qualite, 1),
                (self.label_qualite_max, 0),
            ],
            ecart=7,
        )
        self.curseur_qualite.valueChanged.connect(lambda _: bloc_qualite.update())

        # Possibilité d'envoi par e-mail
        self.email_checkbox = ToggleSwitch()
        # `clicked` ne réagit qu'à l'utilisateur, pas au chargement d'un profil
        self.email_checkbox.clicked.connect(self._cocher_envoi_email)
        self.label_envoi_email = TexteAjuste(self.email_checkbox)
        self.bloc_envoi_email = self._creer_bloc(
            partial(
                _dessiner_icone_email,
                arobase=False,
                couleur="#B9C6F5",
                couleur_badge="#000000",
            )
        )
        self.bloc_envoi_email.ajouter(self.label_envoi_email, stretch=1)
        self.bloc_envoi_email.ajouter(self.email_checkbox)

        colonne = QVBoxLayout()
        colonne.setSpacing(6)
        colonne.addWidget(bloc_format, stretch=40)
        colonne.addWidget(bloc_qualite, stretch=66)
        colonne.addWidget(self.bloc_envoi_email, stretch=40)

        self.panneau_publication = self._creer_panneau(
            _dessiner_icone_imprimante, colonne
        )
        return self.panneau_publication

    # 3 -- Langue et style -----------------------------------------------------

    def set_langue(self, langue: str | None):

        # Les listes déroulantes vont être recréées : leurs choix sont relus dans
        # l'ancienne langue, puis rétablis dans la nouvelle.
        choix = self.creer_dict_parametres() if self.langue is not None else {}

        # Récupération de la langue
        self.langue = langue

        if self.langue is None:
            return

        trad = self.fonction_traduction

        # Granularité des cartes
        self.panneau_granularite.setTitle(trad("titre_granularite"))
        for fiche, clef in zip(
            self.fiches, ("granularite_pays_visites", "granularite_pays_non_visites")
        ):
            fiche.set_titre(trad(clef))

        # Choix des cartes à publier
        self.panneau_cartes.setTitle(trad("titre_cartes_a_publier"))
        for vignette, clef in zip(
            self.vignettes,
            (
                "carte_du_monde",
                "afrique",
                "amerique",
                "asie",
                "europe",
                "moyen_orient",
                "autres_regions_monde",
                "cartes_pays_visites",
            ),
        ):
            vignette.setText(trad(clef))
        self.label_pays_detail.setText(trad("cartes_pays_visites", suffixe=" :"))

        liste_clefs = [
            "cartes_pays_visites_tous",
            "cartes_pays_visites_dernier_voyage",
            "afrique",
            "amerique",
            "asie",
            "europe",
            "moyen_orient",
            "oceanie",
            "antarctique",
        ]
        reset_combo(
            combo=self.cartes_pays_detail,
            items=[trad(clef) for clef in liste_clefs],
        )

        # Paramètres visuels
        self.panneau_esthetique.setTitle(trad("titre_params_esthetiques"))
        self.theme_label.setText(trad("cartes_theme"))
        self.color_label.setText(trad("cartes_couleurs"))
        self.label_utiliser_theme.setText(trad("tick_style_dans_app"))
        self.bloc_utiliser_theme.setToolTip(
            trad("description_tick_style_dans_app", suffixe=".")
        )

        self.couleur_fond_label.setText(trad("cartes_couleurs_fond"))
        self.bloc_fond.setToolTip(trad("cartes_couleurs_fond_tool_tip", suffixe="."))
        self.fond.set_langue(
            self.constantes.parametres_traduits.get("arrière_plans", {}).get(
                self.langue, {}
            )
        )

        # Paramètres de format et de qualité
        self.panneau_publication.setTitle(trad("titre_params_techniques"))
        self.label_format.setText(trad("cartes_format"))
        self.label_qualite.setText(trad("cartes_qualite"))
        for label, clef in (
            (self.label_qualite_min, "qualite_faible"),
            (self.label_qualite_max, "qualite_elevee"),
        ):
            label.setText(trad(clef))
            label.serrer(largeur_max=74)

        # Envoi par e-mail
        self.label_envoi_email.setText(trad("email_checkbox"))
        self.bloc_envoi_email.setToolTip(trad("email_checkbox_tooltip", suffixe="."))

        # Nom du territoire écrit
        self.label_labellisation.setText(trad("ecrire_nom_checkbox"))
        self.bloc_labellisation.setToolTip(
            trad("ecrire_nom_checkbox_tooltip", suffixe=".")
        )

        # Boutons en bas de l'onglet 1
        self.creation_cartes_bouton.set_langue()

        # Mise à jour des listes déroulantes
        liste_granularite = [
            self.constantes.parametres_traduits["granularite"][self.langue][k]
            for k in ["Pays", "Région", "Département", "Amusant"]
        ]

        self.granularite_visite.definir_valeurs(
            valeurs=liste_granularite, valeur_initiale_index=None
        )
        self.granularite_fond.definir_valeurs(
            valeurs=liste_granularite[:-1], valeur_initiale_index=None
        )

        # Mise à jour des teintes : d'abord celles qui dépendent des pays ou des visites
        teintes = self.constantes.parametres_traduits.get("teintes_couleurs", {}).get(
            self.langue, {}
        )
        speciales = [teintes[clef] for clef in COLORIAGES if clef in teintes]
        autres = [nom for clef, nom in teintes.items() if clef not in COLORIAGES]
        reset_combo(
            combo=self.color_combo,
            items=speciales + sorted(autres, key=trier_noms),
        )
        self.color_combo.insertSeparator(len(speciales))

        # Mise à jour de l'ambiance
        reset_combo(
            self.theme_combo,
            sorted(
                self.constantes.parametres_traduits.get("themes_cartes", {})
                .get(self.langue, {})
                .values()
            ),
        )

        self.restaurer_listes(**choix)

    def set_pays_visites(self, pays: list):
        """Actualise les pays dont les drapeaux peuvent colorer les cartes."""

        self.pays_visites = pays
        self.maj_nuancier()
        self._colorier_vignettes()

    def _colorier_vignettes(self):
        """Montre les cartes avec les pays, les teintes et le fond du moment."""

        self.coloriage.mer = self.fond.couleur()
        self.coloriage.visites = tuple(self.pays_visites)
        if self.nuancier.couleurs:
            self.coloriage.palette = self.nuancier.couleurs
        for vignette in self.vignettes:
            vignette.renouveler()

    def maj_nuancier(self):
        """Montre des couleurs du thème et des teintes choisis.

        Les couleurs ne sont tirées à nouveau que si l'un de ces choix a changé.
        """

        trads = self.constantes.parametres_traduits
        teinte, theme = (
            obtenir_clef_par_valeur(
                dictionnaire=trads.get(clef, {}).get(self.langue, {}),
                valeur=liste.currentText(),
            )
            for clef, liste in (
                ("teintes_couleurs", self.color_combo),
                ("themes_cartes", self.theme_combo),
            )
        )
        teintes = self.constantes.liste_couleurs.get(teinte)
        nuances = self.constantes.liste_ambiances.get(theme) or {}
        par_pays = teinte in COLORIAGES

        contenu = (teinte, theme, self.pays_visites if par_pays else None)
        if contenu == self.contenu_nuancier:
            return
        self.contenu_nuancier = contenu

        nombre, images, palettes = Nuancier.NOMBRE, [], {}
        if teintes:
            couleurs = couleurs_des_teintes(teintes, nuances, nombre)
        elif teinte == VISITES:
            couleurs = couleurs_des_visites(
                continents=[
                    self.continents.get(pays, CONTINENT_INCONNU)
                    for pays in self.pays_visites or PAYS_EXEMPLE
                ],
                nombre=nombre,
            )
            # Les vignettes ne comptent pas les visites : elles montrent les nuances
            # les plus courantes de chaque continent.
            palettes = {
                pays: [QColor(x) for x in NUANCES_CONTINENTS[continent][:3]]
                for pays, continent in self.continents.items()
            }
        elif par_pays:
            pays = self.pays_visites or PAYS_EXEMPLE
            pays = random.sample(pays, min(DRAPEAUX_MAX, len(pays)))
            chemin = self.constantes.direction_donnees_drapeaux
            couleurs = couleurs_des_drapeaux(
                chemin=chemin,
                pays=pays,
                nuances=nuances if teinte == TEINTE_DRAPEAU else None,
                nombre=nombre,
            )
            if teinte in (DRAPEAUX, DESSINS):
                images = images_des_pays(teinte, chemin=chemin, pays=pays)
        else:
            couleurs = []

        self.coloriage.palettes_pays = palettes
        self.nuancier.afficher(couleurs, images)
        self._colorier_vignettes()

    def set_style(self, style, preset, teintes, sombre=False):
        """
        Applique le style de l'application à l'onglet.

        sombre : indique si l'application est sombre, sous le thème des cartes.
        """

        self.style = style
        self.couleurs = couleurs_onglet(
            style=style, teinte=teintes, nuances=preset, sombre=sombre
        )
        for element in (*self.elements, self.creation_cartes_bouton):
            element.set_couleurs(self.couleurs)

        for interrupteur in (
            self.utiliser_theme,
            self.email_checkbox,
            self.labellisation_checkbox,
        ):
            interrupteur.set_style(style=style, preset=preset, teintes=teintes)

        # Le choix des pays, posé sur un talon, n'est pas dans un bloc.
        texte, pale = (self.couleurs[nom].name() for nom in ("texte", "texte_doux"))
        self.choix_pays.setStyleSheet(f"""
            #choix_pays, QLabel {{ background: transparent; color: {texte}; }}
            QComboBox {{ color: {texte}; }}
            QLabel:disabled, QComboBox:disabled {{ color: {pale}; }}
        """)

        for selecteur, clef in (
            (self.granularite_visite, "granularite"),
            (self.granularite_fond, "granularite_fond"),
        ):
            selecteur.set_style(
                style="sombre" if self.couleurs["sombre"] else "clair",
                accent=couleur_element(self.couleurs, clef),
            )

        # Exemples de couleurs
        self.maj_nuancier()

    # 4 -- Progression de la création ------------------------------------------

    def _afficher_progression(self, n: int) -> None:
        """
        Affiche la progression adaptée au mode choisi, pour `n` cartes à créer.

        Toutes les progressions se pilotent de la même façon : `demarrer`,
        `recevoir_signal`, `terminer`, `arreter` et le signal `fini`.
        """

        self._nettoyer_progression()  # sécurité si un ancien widget traîne

        # Évite plusieurs clics pendant le travail.
        self.creation_cartes_bouton.setEnabled(False)
        self._indice_publication = 0

        trad = self.fonction_traduction

        # Le train remplace toute la page des paramètres.
        if self.mode_progression == "immersif":
            self.progression = AnimationTrainPublication(
                n=n,
                message_fin=trad("animation_immersive_fin"),
                texte_retour=trad("animation_immersive_retour"),
            )
            self.layout_animation.addWidget(self.progression)
            self.layout_principal.setCurrentWidget(self.page_animation)

        # La barre ou l'avion remplacent uniquement le bouton de création.
        else:
            self.progression = ProgressionCreationLocale(
                n=n,
                mode=self.mode_progression,
                theme="clair" if self.style == 1 else "sombre",
                texte_attente=trad("progression_locale_texte_haut_init"),
                texte_carte=trad("progression_locale_texte_haut"),
                texte_bas=trad("progression_locale_texte_bas"),
                message_fin=trad("animation_immersive_fin"),
            )
            # Évite une zone d'action plus petite que le bouton qu'elle remplace.
            self.progression.setMinimumHeight(
                self.creation_cartes_bouton.sizeHint().height()
            )
            self.layout_progression_locale.addWidget(self.progression)
            self.zone_action.setCurrentWidget(self.conteneur_progression_locale)

        self.progression.fini.connect(self._nettoyer_progression)
        self.progression.demarrer()

    def _nettoyer_progression(self) -> None:
        """Retire la progression et rend le bouton de création."""

        if self.progression is not None:
            self.progression.arreter()
            self.progression.parentWidget().layout().removeWidget(self.progression)
            self.progression.deleteLater()
            self.progression = None

        self.layout_principal.setCurrentWidget(self.page_parametres)
        self.zone_action.setCurrentWidget(self.creation_cartes_bouton)
        self.creation_cartes_bouton.setEnabled(True)

    def afficher_avancement(self, libelle_pays: str) -> None:
        """Signale à la progression qu'une nouvelle carte est en cours."""

        self._indice_publication += 1
        self.progression.recevoir_signal(
            i=self._indice_publication, nom_pays=libelle_pays
        )

    # 5 -- Vérifications -------------------------------------------------------

    def soulever_probleme(self, dict_voyages: dict, dossier_stockage: str):

        # Pas de problème au départ
        probleme = False

        # Initialisation du message
        message = PopupInfo(parent=self)
        temps_max = 10**4

        # Pas de voyages effectués
        if not dict_voyages:

            message.montrer(
                titre=self.fonction_traduction("pop_up_probleme_titre", suffixe="."),
                contenu=self.fonction_traduction("pop_up_aucun_lieu_coche"),
                temps_max=temps_max,
            )
            probleme = True

        # Dossier de stockage inexistant
        elif dossier_stockage is None:

            message.montrer(
                titre=self.fonction_traduction("pop_up_probleme_titre", suffixe="."),
                contenu=self.fonction_traduction(
                    "pop_up_pas_de_dossier_de_stockage",
                    suffixe=".",
                ),
                temps_max=temps_max,
            )
            probleme = True

        # Dossier de stockage invalide
        elif not os.path.exists(dossier_stockage):

            message.montrer(
                titre=self.fonction_traduction("pop_up_probleme_titre", suffixe="."),
                contenu=self.fonction_traduction(
                    "pop_up_dossier_de_stockage_faux",
                    suffixe=".",
                ),
                temps_max=temps_max,
            )
            probleme = True

        # Renvoi
        return probleme

    def _signaler_aucune_carte(self, settings: dict) -> None:
        """Explique pourquoi il n'y a rien à publier, et comment y remédier."""

        cochee = any(settings.get(clef) for clef in CARTES_A_PUBLIER)
        PopupInfo(parent=self).montrer(
            titre=self.fonction_traduction("pop_up_probleme_titre", suffixe="."),
            contenu=self.fonction_traduction(
                (
                    "pop_up_aucune_carte_possible"
                    if cochee
                    else "pop_up_aucune_carte_cochee"
                ),
                suffixe=".",
            ),
            temps_max=10**4,
        )

    def verifier_compte_email(self) -> bool:
        """Demande le compte d'envoi s'il manque. Renvoie vrai s'il est connu."""

        return lire_compte_email() is not None or bool(
            FenetreCompteEmail(
                fct_traduire=self.fonction_traduction, parent=self
            ).exec()
        )

    def _cocher_envoi_email(self, coche: bool) -> None:
        """L'envoi ne reste coché qu'avec un compte."""

        if coche and not self.verifier_compte_email():
            self.email_checkbox.setChecked(False)

    # 6 -- Processus de création -----------------------------------------------

    def lancer_creation_cartes_processus(self, settings) -> None:
        """
        Lance la création des cartes dans un processus indépendant.

        Rien de lourd ne doit passer par l'interface, sinon elle se fige : le
        processus lit lui-même les tables géographiques.
        """

        contexte = multiprocessing.get_context("spawn")

        self.file_messages_creation = contexte.Queue()

        # Les paramètres passent par une file, qui les envoie en arrière-plan. En
        # argument du processus, de longs voyages bloqueraient l'interface jusqu'à
        # ce qu'il ait fini de démarrer.
        file_parametres = contexte.Queue()
        file_parametres.cancel_join_thread()
        file_parametres.put(settings)

        self.processus_creation = contexte.Process(
            target=executer_creation_cartes,
            args=(
                self.constantes.__name__,
                file_parametres,
                self.file_messages_creation,
            ),
        )

        self.processus_creation.start()
        file_parametres.close()

        self.timer_messages_creation.start()

    def _vider_file_messages(self) -> bool:
        """Traite les messages en attente.

        Renvoie True si un message final (« finished » ou « erreur ») a été
        traité, c'est-à-dire si la lecture doit s'arrêter.
        """

        while self.file_messages_creation is not None:

            try:
                type_message, valeur = self.file_messages_creation.get_nowait()
            except Empty:
                return False

            if type_message == "progression":
                self.afficher_avancement(libelle_pays=valeur)

            elif type_message == "finished":
                self._terminer_processus_creation()
                # `fini` rendra le bouton : après un instant pour la barre, une fois
                # l'avion posé, ou au clic sur le bouton de retour pour le train.
                self.progression.terminer()
                self._signaler_cartes_non_envoyees(cartes=valeur)
                return True

            elif type_message == "erreur":
                self._interrompre_creation(solution=valeur)
                return True

        return True

    def _lire_messages_creation(self) -> None:
        """Appelée par le timer : lit les messages du processus de création."""

        if self.file_messages_creation is None:
            return

        if self._vider_file_messages():
            return

        # Le processus est mort sans avoir envoyé de message final (plantage) :
        # on relit une dernière fois la file, puis on débloque l'interface.
        if (
            self.processus_creation is not None
            and not self.processus_creation.is_alive()
        ):

            if self._vider_file_messages():
                return

            journal.error(
                "Le processus de création des cartes s'est arrêté avec le code %s",
                self.processus_creation.exitcode,
            )
            self._interrompre_creation()

    def _interrompre_creation(self, solution: str | None = None) -> None:
        """Rend l'onglet utilisable après un échec, qui est expliqué."""

        self._terminer_processus_creation()
        self._nettoyer_progression()

        # La carte en cours a échoué, mais pas celles qui la précèdent
        suites = ["erreur_cartes_pretes"] if self._indice_publication > 1 else []
        if solution is not None:
            suites.append(solution)
        signaler_erreur("erreur_creation_cartes", *suites)

    @staticmethod
    def _signaler_cartes_non_envoyees(cartes: dict) -> None:
        """Liste les cartes créées dont l'envoi par e-mail a échoué."""

        # La première carte donne la cause : les suivantes en découlent souvent.
        solution = next(iter(cartes.values()), None)
        for nom in cartes:
            signaler_erreur(
                "erreur_envoi_email",
                *([] if solution is None else [solution]),
                precision=nom,
            )

    def _terminer_processus_creation(self) -> None:
        """Nettoie le processus lorsque le calcul est terminé."""

        self.timer_messages_creation.stop()

        if self.processus_creation is not None:

            self.processus_creation.join(timeout=0.1)
            self.processus_creation = None

        if self.file_messages_creation is not None:

            self.file_messages_creation.close()
            self.file_messages_creation = None

    def fonction_principale(self, settings):

        # Modification du type d'animation
        self.set_mode_progression(mode=settings.get("type_animation", 0))

        # ----------------------------------------------------------------------
        # Vérification des paramètres
        # ----------------------------------------------------------------------

        if self.soulever_probleme(
            dict_voyages=settings["dictionnaire_voyages"],
            dossier_stockage=settings["dossier_stockage"],
        ):
            return

        # ----------------------------------------------------------------------
        # Création des cartes
        # ----------------------------------------------------------------------

        creation = CreerCartes(params=settings, constantes=self.constantes)
        nb_cartes = len(creation.liste_cartes)

        # Aucune carte ne correspond aux choix : inutile de lancer un processus.
        if nb_cartes == 0:
            self._signaler_aucune_carte(settings)
            return

        # Le compte d'envoi peut manquer sur cet ordinateur ou avoir été révoqué.
        # Sans lui, les cartes sont créées mais pas envoyées.
        if settings.get("envoi_email") and settings.get("adresse_email"):
            settings["envoi_email"] = self.verifier_compte_email()

        self.lancer_creation_cartes_processus(settings=settings)
        self._afficher_progression(n=nb_cartes)

    # 7 -- Initialisation et export des paramètres -----------------------------

    def restaurer_listes(self, **kwargs):
        """Sélectionne dans les listes déroulantes les valeurs d'un profil."""

        combo_configs = {
            # Thème
            self.theme_combo: {
                "dict_key": "themes_cartes",
                "valeur": kwargs.get("theme"),
            },
            # Teintes
            self.color_combo: {
                "dict_key": "teintes_couleurs",
                "valeur": kwargs.get("couleur"),
                # Sans choix, la première teinte après la séparation
                "defaut": len(COLORIAGES) + 1,
            },
        }

        trads = self.constantes.parametres_traduits
        for combo, config in combo_configs.items():
            restaurer_valeur_combo(
                combo=combo,
                dict_parent=trads.get(config["dict_key"], {}),
                langue=self.langue,
                valeur=config["valeur"] or None,
                defaut_index=config.get("defaut", 0),
            )

        # Couleur de la mer
        self.fond.choisir(kwargs.get("couleur_fond_carte"))

        self.cartes_pays_detail.setCurrentIndex(kwargs.get("cartes_pays_detail", 0))

    def initialiser_onglet(self, **kwargs):

        # Indicatrices
        checkboxes = {
            # Cartes à publier
            "carte_du_monde": self.carte_monde,
            "cartes_des_pays": self.carte_pays,
            "asie": self.asie,
            "amerique": self.amerique,
            "afrique": self.afrique,
            "europe": self.europe,
            "moyen_orient": self.moyen_orient,
            "autres_regions": self.autres_regions,
            # Utilisation du thème
            "utiliser_theme": self.utiliser_theme,
            # Envoi par e-mail
            "envoi_email": self.email_checkbox,
            # Labellisation du territoire
            "labelliser_territoires": self.labellisation_checkbox,
        }
        for nom_cle, checkbox in checkboxes.items():
            checkbox.setChecked(
                kwargs.get(nom_cle)
                if kwargs.get(nom_cle) is not None
                else (nom_cle in ["europe", "cartes_des_pays"])
            )

        # Paramètres de stockage
        self.curseur_qualite.setValue(
            # Valeur passée
            kwargs.get("qualite")
            or int((self.curseur_qualite_min + self.curseur_qualite_max) / 2)
        )
        self.format_cartes.setCurrentText(kwargs.get("format") or "png")

        # Sélecteurs
        select_configs = [
            # Granularité des pays visités
            (self.granularite_visite, kwargs.get("granularite")),
            # Granularités des pays non visités
            (self.granularite_fond, kwargs.get("granularite_fond")),
        ]
        for selecteur, valeur in select_configs:
            if not isinstance(valeur, int):
                valeur = 0

            selecteur.definir_valeur(index=valeur)

        # Menus déroulants
        self.restaurer_listes(**kwargs)

    def creer_dict_parametres(self):

        langue = self.langue
        trad_temp = self.constantes.parametres_traduits

        return {
            "granularite": self.granularite_visite.obtenir_valeur(index=True),
            "granularite_fond": self.granularite_fond.obtenir_valeur(index=True),
            "couleur": obtenir_clef_par_valeur(
                valeur=self.color_combo.currentText(),
                dictionnaire=trad_temp["teintes_couleurs"][langue],
            ),
            "theme": obtenir_clef_par_valeur(
                valeur=self.theme_combo.currentText(),
                dictionnaire=trad_temp["themes_cartes"][langue],
            ),
            "couleur_fond_carte": self.fond.clef(),
            "qualite": self.curseur_qualite.value(),
            "format": self.format_cartes.currentText(),
            "envoi_email": self.email_checkbox.isChecked(),
            # Cartes à publier
            "carte_du_monde": self.carte_monde.isChecked(),
            "europe": self.europe.isChecked(),
            "asie": self.asie.isChecked(),
            "amerique": self.amerique.isChecked(),
            "afrique": self.afrique.isChecked(),
            "moyen_orient": self.moyen_orient.isChecked(),
            "autres_regions": self.autres_regions.isChecked(),
            "cartes_des_pays": self.carte_pays.isChecked(),
            "cartes_pays_detail": self.cartes_pays_detail.currentIndex(),
            # Labelliser les territoires
            "labelliser_territoires": self.labellisation_checkbox.isChecked(),
        }

    def set_mode_progression(self, mode: int):

        self.mode_progression = {
            0: "classique",
            1: "animation",
            2: "immersif",
        }.get(mode, "classique")
