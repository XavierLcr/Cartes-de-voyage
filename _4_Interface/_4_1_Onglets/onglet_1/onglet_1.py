################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_1_Onglets/onglet_1/                                          #
# Onglet 1 – Création de l'onglet complet                                      #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


import os, multiprocessing, random
from functools import partial
from queue import Empty

from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtWidgets import (
    QWidget,
    QHBoxLayout,
    QVBoxLayout,
    QGridLayout,
    QLabel,
    QCheckBox,
    QSlider,
    QGroupBox,
    QStackedLayout,
    QStackedWidget,
)

from _0_Utilitaires._0_1_fonctions_utiles_gen import (
    obtenir_clef_par_valeur,
)
from _0_Utilitaires._0_2_fonctions_graphiques import renvoyer_couleur_widget
from _0_Utilitaires._0_3_fonctions_utiles_pyqt6 import (
    reset_combo,
    creer_QLabel_centre,
    creer_ligne_horizontale,
    creer_ligne_verticale,
    restaurer_valeur_combo,
    QHBoxLayout_centre,
)
from _0_Utilitaires._0_11_classes_pop_up import PopupInfo
from _0_Utilitaires._0_12_toggle_checkbox import ToggleSwitch
from _0_Utilitaires._0_16_selecteur_valeurs import SelecteurValeurs
from _0_Utilitaires._0_17_compte_email import lire_compte_email
from _0_Utilitaires._0_18_liste_deroulante import ListeDeroulante
from _4_Interface._4_1_Onglets.onglet_1.onglet_1_04_publication_cartes import (
    TEINTES_DRAPEAUX,
    CreerCartes,
    executer_creation_cartes,
)
from _4_Interface._4_1_Onglets.onglet_1.onglet_1_03_bouton import BoutonCreationCartes
from _4_Interface._4_1_Onglets.onglet_1.onglet_1_01_combobox_coloree import (
    FondCarteCombo,
)
from _4_Interface._4_1_Onglets.onglet_1.onglet_1_08_animation_immersive import (
    AnimationTrainPublication,
)
from _4_Interface._4_1_Onglets.onglet_1.onglet_1_09_compte_email import (
    FenetreCompteEmail,
)
from _4_Interface._4_1_Onglets.onglet_1.onglet_1_07_progression_locale import (
    ProgressionCreationLocale,
)
from _4_Interface._4_1_Onglets.onglet_1.onglet_1_10_nuancier import (
    DRAPEAUX_MAX,
    PAYS_EXEMPLE,
    Nuancier,
    couleurs_des_drapeaux,
    couleurs_des_teintes,
)
from _4_Interface._4_1_Onglets.onglet_2.onglet_2_dessin import charger_drapeau
from _4_Interface._4_3_Dessins._4_3_1_Icones._4_3_1_30_stylo import (
    _dessiner_icone_stylo_plume,
)
from _4_Interface._4_3_Dessins._4_3_1_Icones._4_3_1_29_email import (
    _dessiner_icone_email,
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
        layout.setContentsMargins(0, 0, 0, 0)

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
        # Granularité
        # --------------------------------------------------------------------------

        self.groupe_granularite = QGroupBox()

        # Granularité des pays visités
        self.label_granularite_visite = creer_QLabel_centre()
        self.granularite_visite = SelecteurValeurs(
            valeurs=["Pays", "Région", "Département", "Amusant"],
            layout_horizontal=False,
        )
        layout_granularite_visite = QVBoxLayout()
        layout_granularite_visite.addWidget(self.label_granularite_visite)
        layout_granularite_visite.addWidget(self.granularite_visite)

        # Granularité de fond
        self.label_granularite_fond = creer_QLabel_centre()
        self.granularite_fond = SelecteurValeurs(
            valeurs=["Pays", "Région", "Département"], layout_horizontal=False
        )
        layout_granularite_fond = QVBoxLayout()
        layout_granularite_fond.addWidget(self.label_granularite_fond)
        layout_granularite_fond.addWidget(self.granularite_fond)
        layout_granularite_fond.addStretch()

        # Possibilité d'écrire le nom du territoire sur la carte
        self.labellisation_checkbox = ToggleSwitch(
            fonction_dessin=_dessiner_icone_stylo_plume, taille_icone=40
        )

        # Ajouter les layouts horizontaux à la group box
        layout_granularite_temp = QHBoxLayout()
        layout_granularite = QVBoxLayout()
        layout_granularite_temp.addLayout(layout_granularite_visite, stretch=1)
        layout_granularite_temp.addLayout(layout_granularite_fond, stretch=1)
        layout_granularite.addLayout(layout_granularite_temp)
        layout_granularite.addLayout(QHBoxLayout_centre(self.labellisation_checkbox))
        self.groupe_granularite.setLayout(layout_granularite)

        # --------------------------------------------------------------------------
        # Cartes à créer
        # --------------------------------------------------------------------------

        self.groupe_cartes_a_creer = QGroupBox()
        self.carte_monde = QCheckBox()
        self.carte_pays = QCheckBox()
        self.cartes_pays_detail = ListeDeroulante()

        # Plus petite que les autres listes, dont elle garde les couleurs
        self.cartes_pays_detail.setStyleSheet("""
        QComboBox {
            border-radius: 6px;
            padding: 3px 8px;
            min-height: 20px;
            font-size: 11px;
        }

        QComboBox::drop-down {
            border: none;
            width: 20px;
        }
        """)

        layout_cartes_pays = QHBoxLayout()
        layout_cartes_pays.addWidget(self.carte_pays)
        layout_cartes_pays.addWidget(self.cartes_pays_detail)

        self.europe = QCheckBox()
        self.asie = QCheckBox()
        self.amerique = QCheckBox()

        self.afrique = QCheckBox()
        self.moyen_orient = QCheckBox()
        self.autres_regions = QCheckBox()

        self.carte_pays.setChecked(True)
        self.europe.setChecked(True)

        # Layout des cartes à créer
        layout_cartes_a_creer = QGridLayout()
        layout_cartes_a_creer.addWidget(
            self.carte_monde, 0, 0, 1, 3, alignment=Qt.AlignmentFlag.AlignCenter
        )
        layout_cartes_a_creer.addLayout(
            layout_cartes_pays, 0, 3, 1, 3, alignment=Qt.AlignmentFlag.AlignCenter
        )

        layout_cartes_a_creer.addWidget(
            creer_ligne_horizontale(lStretch=0, ligne_largeur=1, rStretch=0),
            1,
            0,
            1,
            6,
        )

        ligne_regions_1 = 2
        layout_cartes_a_creer.addWidget(self.afrique, ligne_regions_1, 0, 1, 2)
        layout_cartes_a_creer.addWidget(self.amerique, ligne_regions_1, 2, 1, 2)
        layout_cartes_a_creer.addWidget(self.asie, ligne_regions_1, 4, 1, 2)

        ligne_regions_2 = 3
        layout_cartes_a_creer.addWidget(self.europe, ligne_regions_2, 0, 1, 2)
        layout_cartes_a_creer.addWidget(self.moyen_orient, ligne_regions_2, 2, 1, 2)
        layout_cartes_a_creer.addWidget(self.autres_regions, ligne_regions_2, 4, 1, 2)

        self.groupe_cartes_a_creer.setLayout(layout_cartes_a_creer)

        # Colonne de gauche : granularité + cartes à créer
        layout_granu_cartes_a_creer = QVBoxLayout()
        layout_granu_cartes_a_creer.addWidget(self.groupe_granularite)

        # --------------------------------------------------------------------------
        # Couleurs
        # --------------------------------------------------------------------------

        self.groupe_couleurs = QGroupBox()
        layout_theme_couleurs = QVBoxLayout(self.groupe_couleurs)

        # La marge du bas laisse sa place au nuancier.
        layout_theme_couleurs.setContentsMargins(9, 9, 9, 0)

        # Choix du thème
        self.theme_label = QLabel()
        self.theme_combo = ListeDeroulante()

        # Choix des couleurs
        self.color_label = QLabel()
        self.color_combo = ListeDeroulante()

        # Exemples des couleurs obtenues avec ce thème et ces teintes
        self.nuancier = Nuancier()
        self.contenu_nuancier = None
        self.pays_visites = []

        # Choix de la couleur de fond
        self.couleur_fond_label = QLabel()
        self.combo_couleur_fond = FondCarteCombo(constantes=self.constantes)

        # Layout général
        layout_theme_teintes = QGridLayout()
        layout_theme_teintes.addWidget(
            self.theme_label, 0, 0, alignment=Qt.AlignmentFlag.AlignLeft
        )
        layout_theme_teintes.addWidget(self.theme_combo, 0, 1)

        # Le texte reste à la hauteur de la liste, au-dessus du nuancier.
        layout_label_teintes = QVBoxLayout()
        layout_label_teintes.setSpacing(0)
        layout_label_teintes.addWidget(self.color_label)
        layout_label_teintes.addSpacing(self.nuancier.height() + 2)
        layout_theme_teintes.addLayout(layout_label_teintes, 1, 0)

        layout_teintes = QVBoxLayout()
        layout_teintes.setSpacing(2)
        layout_teintes.addWidget(self.color_combo)
        layout_teintes.addWidget(self.nuancier)
        layout_theme_teintes.addLayout(layout_teintes, 1, 1)

        layout_theme_teintes.addWidget(
            self.couleur_fond_label, 2, 0, alignment=Qt.AlignmentFlag.AlignLeft
        )
        layout_theme_teintes.addWidget(self.combo_couleur_fond, 2, 1)

        # Répartition des colonnes
        layout_theme_teintes.setColumnStretch(0, 1)
        layout_theme_teintes.setColumnStretch(1, 2)

        # Utilisation ou non du thème dans l'interface
        self.utiliser_theme = ToggleSwitch()

        # Ajout des widgets au layout vertical
        layout_theme_couleurs.addLayout(layout_theme_teintes)
        layout_theme_couleurs.addWidget(
            self.utiliser_theme, alignment=Qt.AlignmentFlag.AlignCenter
        )

        # Ajout des groupbox des cartes et des couleurs
        layout_cartes_et_couleurs = QHBoxLayout()
        layout_cartes_et_couleurs.addLayout(layout_granu_cartes_a_creer)
        layout_cartes_et_couleurs.addWidget(self.groupe_couleurs)

        layout.addLayout(layout_cartes_et_couleurs, stretch=8)

        # --------------------------------------------------------------------------
        # Paramètres de publication
        # --------------------------------------------------------------------------

        # Curseur pour la qualité de l’image
        self.label_qualite = creer_QLabel_centre()
        self.label_qualite_min = creer_QLabel_centre()
        self.label_qualite_max = creer_QLabel_centre()
        self.curseur_qualite = QSlider(Qt.Orientation.Horizontal)
        self.curseur_qualite_min = self.constantes.parametres_application.get(
            "qualite_min", 100
        )
        self.curseur_qualite_max = self.constantes.parametres_application.get(
            "qualite_max", 4500
        )
        self.curseur_qualite.setMinimum(self.curseur_qualite_min)
        self.curseur_qualite.setMaximum(self.curseur_qualite_max)
        self.curseur_qualite.setValue(
            int((self.curseur_qualite_min + self.curseur_qualite_max) / 2)
        )
        layout_qualite = QHBoxLayout()
        layout_qualite.addWidget(self.label_qualite)
        layout_qualite.addWidget(self.label_qualite_min)
        layout_qualite.addWidget(self.curseur_qualite)
        layout_qualite.addWidget(self.label_qualite_max)

        # Choix du format d'image
        self.label_format = creer_QLabel_centre()
        self.format_cartes = ListeDeroulante()
        self.format_cartes.addItems(
            ["png", "jpg", "svg", "pdf", "tif", "webp", "raw", "ps"]
        )

        # Possibilité d'envoi par e-mail
        self.email_checkbox = ToggleSwitch(
            fonction_dessin=partial(
                _dessiner_icone_email,
                arobase=False,
                couleur="#B9C6F5",
                couleur_badge="#000000",
            ),
            taille_icone=40,
        )
        # `clicked` ne réagit qu'à l'utilisateur, pas au chargement d'un profil
        self.email_checkbox.clicked.connect(self._cocher_envoi_email)

        layout_param_l1 = QHBoxLayout()
        layout_param_l1.addWidget(self.label_format, stretch=2)
        layout_param_l1.addWidget(self.format_cartes, stretch=3)
        layout_param_l1.addWidget(creer_ligne_verticale(), stretch=1)
        layout_param_l1.addWidget(self.email_checkbox, stretch=5)

        # Layout vertical des paramètres techniques
        self.groupe_params_publication = QGroupBox()
        layout_params_tech = QVBoxLayout(self.groupe_params_publication)
        layout_params_tech.addLayout(layout_param_l1)
        layout_params_tech.addLayout(layout_qualite)

        # Ajouter le QGroupBox au layout principal
        layout_bas = QHBoxLayout()
        layout_bas.addWidget(self.groupe_cartes_a_creer)
        layout_bas.addWidget(self.groupe_params_publication)

        layout.addLayout(layout_bas)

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
        layout.addWidget(self.zone_action, stretch=2)

    # 2 -- Langue et style -------------------------------------------------------

    def set_langue(self, langue: str | None):

        # Les listes déroulantes vont être recréées : leurs choix sont relus dans
        # l'ancienne langue, puis rétablis dans la nouvelle.
        choix = self.creer_dict_parametres() if self.langue is not None else {}

        # Récupération de la langue
        self.langue = langue

        if self.langue is None:
            return

        # Granularité des cartes
        self.groupe_granularite.setTitle(self.fonction_traduction("titre_granularite"))
        self.label_granularite_visite.setText(
            self.fonction_traduction("granularite_pays_visites")
        )
        self.label_granularite_fond.setText(
            self.fonction_traduction("granularite_pays_non_visites")
        )

        # Choix des cartes à publier
        self.groupe_cartes_a_creer.setTitle(
            self.fonction_traduction("titre_cartes_a_publier")
        )
        self.carte_monde.setText(self.fonction_traduction("carte_du_monde"))
        self.carte_pays.setText(
            self.fonction_traduction("cartes_pays_visites", suffixe=" :")
        )
        self.afrique.setText(self.fonction_traduction("afrique"))
        self.amerique.setText(self.fonction_traduction("amerique"))
        self.asie.setText(self.fonction_traduction("asie"))
        self.europe.setText(self.fonction_traduction("europe"))
        self.moyen_orient.setText(self.fonction_traduction("moyen_orient"))
        self.autres_regions.setText(self.fonction_traduction("autres_regions_monde"))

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
        liste_clefs = [self.fonction_traduction(val_temp) for val_temp in liste_clefs]
        reset_combo(
            combo=self.cartes_pays_detail,
            items=liste_clefs,
        )

        # Paramètres visuels
        self.groupe_couleurs.setTitle(
            self.fonction_traduction("titre_params_esthetiques")
        )
        self.color_label.setText(
            self.fonction_traduction(clef="cartes_couleurs", suffixe=" :")
        )
        self.theme_label.setText(
            self.fonction_traduction(clef="cartes_theme", suffixe=" :")
        )
        self.utiliser_theme.setText(self.fonction_traduction("tick_style_dans_app"))
        self.utiliser_theme.setToolTip(
            self.fonction_traduction("description_tick_style_dans_app", suffixe=".")
        )

        self.couleur_fond_label.setText(
            self.fonction_traduction("cartes_couleurs_fond", suffixe=" :")
        )
        self.couleur_fond_label.setToolTip(
            self.fonction_traduction(clef="cartes_couleurs_fond_tool_tip", suffixe=".")
        )
        self.combo_couleur_fond.set_langue(langue=self.langue, taille=20)

        # Paramètres de format et de qualité
        self.groupe_params_publication.setTitle(
            self.fonction_traduction("titre_params_techniques")
        )
        self.label_format.setText(
            self.fonction_traduction("cartes_format", suffixe=" :")
        )
        self.label_qualite.setText(
            self.fonction_traduction("cartes_qualite", suffixe=" :")
        )
        self.label_qualite_max.setText(self.fonction_traduction("qualite_elevee"))
        self.label_qualite_min.setText(self.fonction_traduction("qualite_faible"))

        # Envoi par e-mail
        self.email_checkbox.setText(self.fonction_traduction("email_checkbox"))
        self.email_checkbox.setToolTip(
            self.fonction_traduction("email_checkbox_tooltip", suffixe=".")
        )

        # Nom du territoire écrit
        self.labellisation_checkbox.setText(
            self.fonction_traduction("ecrire_nom_checkbox")
        )
        self.labellisation_checkbox.setToolTip(
            self.fonction_traduction("ecrire_nom_checkbox_tooltip", suffixe=".")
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

        # Mise à jour des teintes
        reset_combo(
            combo=self.color_combo,
            items=sorted(
                self.constantes.parametres_traduits.get("teintes_couleurs", {})
                .get(self.langue, {})
                .values()
            ),
        )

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
        drapeaux = TEINTES_DRAPEAUX.get(teinte)

        contenu = (teinte, theme, self.pays_visites if drapeaux else None)
        if contenu == self.contenu_nuancier:
            return
        self.contenu_nuancier = contenu

        nombre = Nuancier.NOMBRE
        if teintes:
            couleurs = couleurs_des_teintes(teintes, nuances, nombre)
        elif drapeaux:
            pays = self.pays_visites or PAYS_EXEMPLE
            couleurs = couleurs_des_drapeaux(
                drapeaux=[
                    charger_drapeau(self.constantes.direction_donnees_drapeaux, x)
                    for x in random.sample(pays, min(DRAPEAUX_MAX, len(pays)))
                ],
                nuances=nuances if drapeaux == 2 else None,
                nombre=nombre,
            )
        else:
            couleurs = []

        self.nuancier.afficher(couleurs)

    def set_style(self, style, preset, teintes, sombre=False):
        """
        Applique le style de l'application à l'onglet.

        sombre : indique si l'application est sombre, sous le thème des cartes.
        """

        self.style = style
        # Bouton de style
        self.utiliser_theme.set_style(style=style, preset=preset, teintes=teintes)

        # Paramètres de cartes
        self.email_checkbox.set_style(style=style, preset=preset, teintes=teintes)
        self.labellisation_checkbox.set_style(
            style=style, preset=preset, teintes=teintes
        )

        # Granularité
        for selecteur in (self.granularite_visite, self.granularite_fond):
            selecteur.set_style(
                style="sombre" if sombre else "clair",
                accent=renvoyer_couleur_widget(
                    style=style, teinte=teintes, nuances=preset, clair=None, sombre=None
                ),
            )

        # Exemples de couleurs
        self.maj_nuancier()

    # 3 -- Progression de la création --------------------------------------------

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

    # 4 -- Vérifications ---------------------------------------------------------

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

    # 5 -- Processus de création -------------------------------------------------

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
                return True

            elif type_message == "erreur":
                print(f"Erreur pendant la création des cartes : {valeur}")
                self._terminer_processus_creation()
                self._nettoyer_progression()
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

            print("Le processus de création des cartes s'est arrêté prématurément.")
            self._terminer_processus_creation()
            self._nettoyer_progression()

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
            return

        # Le compte d'envoi peut manquer sur cet ordinateur ou avoir été révoqué.
        # Sans lui, les cartes sont créées mais pas envoyées.
        if settings.get("envoi_email") and settings.get("adresse_email"):
            settings["envoi_email"] = self.verifier_compte_email()

        self.lancer_creation_cartes_processus(settings=settings)
        self._afficher_progression(n=nb_cartes)

    # 6 -- Initialisation et export des paramètres -------------------------------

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
            },
            # Couleur de la mer
            self.combo_couleur_fond: {
                "dict_key": "arrière_plans",
                "valeur": kwargs.get("couleur_fond_carte"),
            },
        }

        trads = self.constantes.parametres_traduits
        for combo, config in combo_configs.items():
            restaurer_valeur_combo(
                combo=combo,
                dict_parent=trads.get(config["dict_key"], {}),
                langue=self.langue,
                valeur=config["valeur"] or None,
                defaut_index=0,
            )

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
            "couleur_fond_carte": self.combo_couleur_fond.valeur_en_francais(),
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
