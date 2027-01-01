################################################################################
# Projet de cartes de voyage                                                   #
# _5_Application                                                               #
# 5.2 – Classe principale de l'application                                     #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


import os, warnings, copy, textwrap

# PyQt6
from PyQt6.QtWidgets import (
    QWidget,
    QVBoxLayout,
)
from PyQt6.QtGui import QIcon
from PyQt6.QtCore import Qt, QTimer, pyqtSignal

# Scripts et fonctions du projet
from _0_Utilitaires._0_01_fonctions_generales import (
    voyages_vers_destinations,
    obtenir_clef_par_valeur,
)
from _0_Utilitaires._0_03_fonctions_pyqt6 import creer_icone
from _0_Utilitaires._0_07_voyages import (
    destinations_vers_voyages,
    separer_voyages,
)
from _0_Utilitaires._0_19_lieux_de_vie import (
    actualiser_references,
    references_manquantes,
)
from _0_Utilitaires._0_11_pop_up import (
    PopupErreur,
    PopupInfo,
    PopupOuiNon,
    PopupSaisieTexte,
)
from _0_Utilitaires._0_23_journal import (
    brancher_interface,
    lire_erreurs,
    signaler_erreur,
)
from _4_Interface._4_1_Onglets.barre_du_haut.barre_du_haut import PagesApplication
from _4_Interface._4_1_Onglets.onglet_1.onglet_1_cartes import OngletCartes
from _4_Interface._4_1_Onglets.onglet_2.onglet_2_01_dessin import couleurs_onglet
from _4_Interface._4_1_Onglets.onglet_2.onglet_2_voyages import OngletVoyages
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_statistiques import OngletStatistiques
from _4_Interface._4_1_Onglets.onglet_info.onglet_info import OngletInformations
from _4_Interface._4_1_Onglets.onglet_param_profil.onglet_param_profil import (
    OngletParametresProfil,
)
from _4_Interface._4_2_Style._4_2_1_style_principal import style_dynamique_application
from _4_Interface._4_3_Dessins._4_3_1_Icones._4_3_1_10_curseurs import (
    _dessiner_icone_curseurs,
)
from _4_Interface._4_3_Dessins._4_3_1_Icones._4_3_1_11_valise import (
    _dessiner_icone_valise,
)
from _4_Interface._4_3_Dessins._4_3_1_Icones._4_3_1_12_peinture import (
    _dessiner_icone_peinture,
)
from _4_Interface._4_3_Dessins._4_3_1_Icones._4_3_1_13_bulle_info import (
    _dessiner_icone_information,
)
from _4_Interface._4_3_Dessins._4_3_1_Icones._4_3_1_14_statistiques import (
    _dessiner_icone_courbes,
)
from _5_Application._5_1_gestion_sauvegarde import Sauvegarde

# Suppression d'alertes, d'avis et de messages additionnels
warnings.filterwarnings("ignore")
os.environ["QT_LOGGING_RULES"] = "qt.text.font.db=false"


# Nombre d'enregistrements manqués à la suite avant de prévenir l'utilisateur : un
# antivirus peut bloquer le fichier un court instant.
ECHECS_AVANT_MESSAGE = 3


# 1 -- Classe principale -------------------------------------------------------


class MesVoyagesApplication(QWidget):
    """Fenêtre de l'application : elle réunit les pages et le profil ouvert."""

    # Une erreur est à montrer. Le signal peut venir d'un autre fil.
    signal_erreur = pyqtSignal()

    def __init__(self, constantes, direction_profils: str, df_superficie=None):

        super().__init__()

        self.setWindowTitle("Cartes de voyage")
        self.setGeometry(
            constantes.parametres_application.get("application_position_largeur", 100),
            constantes.parametres_application.get("application_position_hauteur", 100),
            constantes.parametres_application.get("application_largeur", 800),
            constantes.parametres_application.get("application_hauteur", 600),
        )
        self.setWindowIcon(
            QIcon(
                os.path.join(
                    constantes.direction_donnees_application, "icone_application.ico"
                )
            )
        )

        # Variables globales
        self.constantes = constantes
        self.langue = "français"
        self.theme_application = True
        self.voyages = {}
        self.longueur_id_voyage = 10

        # Enregistrement automatique : profil affiché et dernier état enregistré
        self.profil_actif = None
        self.etat_enregistre = None
        self.chargement_en_cours = False
        self.echecs_enregistrement = 0

        # Sauvegarde
        self.sauvegarde = Sauvegarde(chemin_sauvegarde=direction_profils)

        # Barre du haut : pages et profil sélectionné
        self.liste_onglets = PagesApplication(
            objet_fete=self.constantes.dict_themes_temporaires.get("objet")
        )
        self.nom_individu = self.liste_onglets.etiquette.liste
        self.nom_individu.addItems(self.sauvegarde.renvoyer_liste_profils())

        # Bouton d'ajout d'un profil
        self.bouton_ajout = self.liste_onglets.etiquette.bouton_ajout
        self.bouton_ajout.clicked.connect(self.ajouter_profil)

        # Bouton de réinitialisation
        self.reinit_parametres = self.liste_onglets.etiquette.bouton_reinitialisation
        self.reinit_parametres.clicked.connect(
            lambda: self.initialiser_sauvegarde(reinitialiser=True)
        )

        # Page : Cartes
        self.onglet_cartes = OngletCartes(
            constantes=self.constantes,
            fct_traduction=self.traduire_depuis_id,
        )
        # Chargement d'un individu
        self.nom_individu.currentIndexChanged.connect(
            lambda: self.initialiser_sauvegarde(reinitialiser=False)
        )
        # Publication des cartes
        self.onglet_cartes.creation_cartes_bouton.clicked.connect(self.publier_cartes)
        # Mise à jour du style
        self.onglet_cartes.utiliser_theme.stateChanged.connect(
            lambda: self.set_style(theme_application=None)
        )
        self.onglet_cartes.color_combo.currentTextChanged.connect(
            lambda: self.set_style(theme_application=None)
        )
        self.onglet_cartes.theme_combo.currentTextChanged.connect(
            lambda: self.set_style(theme_application=None)
        )

        # Page : Voyages
        self.onglet_voyages = OngletVoyages(
            constantes=self.constantes,
            fct_traduire=self.traduire_depuis_id,
            longueur=self.longueur_id_voyage,
        )
        self.onglet_voyages.dict_modif.connect(self.modifier_voyages)
        self.onglet_voyages.reglages_importes.connect(self.reprendre_reglages)

        # Page : Statistiques
        self.onglet_statistiques = OngletStatistiques(
            constantes=self.constantes,
            table_superficie=df_superficie,
            parent=None,
            fct_traduction=self.traduire_depuis_id,
        )
        self.onglet_statistiques.portrait_IA.modeles_listes.connect(
            self.actualiser_modele_IA
        )

        # Page : Paramètres du profil
        self.onglet_param_profil = OngletParametresProfil(
            constantes=self.constantes, fct_traduction=self.traduire_depuis_id
        )

        # Langue
        self.onglet_param_profil.signal_langue.connect(self.set_langue_interface)

        # Thème de l'application
        self.onglet_param_profil.signal_theme_application.connect(self.set_style)

        # Changement de nom d'un individu
        self.onglet_param_profil.renommer_profil.clicked.connect(self.renommer_profil)

        # Suppression d'un individu
        self.onglet_param_profil.suppression_profil.clicked.connect(
            lambda: self.supprimer_clef(self.nom_individu.currentText())
        )

        # Page : Informations
        self.onglet_informations = OngletInformations(
            fct_traduire=self.traduire_depuis_id,
            version_logiciel=self.constantes.version_logiciel,
            adresse_contact=self.constantes.adresse_contact,
            chemin_licence=self.constantes.chemin_licence,
            chemin_sauvegarde=self.sauvegarde.chemin_fichier,
            direction_donnees=self.constantes.direction_donnees_application,
            regions_monde=self.constantes.liste_regions_monde,
        )
        self.onglet_informations.signal_etape.connect(self.ouvrir_etape)

        # === Mise en forme === #

        # Création des onglets
        self.liste_onglets.addTab(
            self.onglet_cartes,
            creer_icone(_dessiner_icone_peinture, taille_px=64),
            "Cartes",
        )
        self.liste_onglets.addTab(
            self.onglet_voyages,
            creer_icone(_dessiner_icone_valise, taille_px=64),
            "Voyages",
        )
        self.liste_onglets.addTab(
            self.onglet_statistiques,
            creer_icone(_dessiner_icone_courbes, taille_px=64),
            "Statistiques",
        )
        self.liste_onglets.addTab(
            self.onglet_param_profil,
            creer_icone(_dessiner_icone_curseurs, taille_px=64),
            "",
        )
        self.liste_onglets.addTab(
            self.onglet_informations,
            creer_icone(_dessiner_icone_information, taille_px=64),
            "Informations",
        )

        self.liste_onglets.currentChanged.connect(self.changement_onglet)

        main_layout = QVBoxLayout(self)
        main_layout.addWidget(self.liste_onglets)

        self.initialiser_sauvegarde(reinitialiser=True)

        # À la première utilisation, l'application s'ouvre sur le mode d'emploi.
        if self.sauvegarde.sauvegarde_vide():
            self.liste_onglets.setCurrentWidget(self.onglet_informations)

        # Enregistrement régulier des paramètres modifiés
        self.timer_enregistrement = QTimer(self)
        self.timer_enregistrement.setInterval(2000)
        self.timer_enregistrement.timeout.connect(self.enregistrer_si_modifie)
        self.timer_enregistrement.start()

        # Affichage des erreurs, une fois rendue la main à l'interface : une fenêtre
        # ne peut pas s'ouvrir pendant un dessin.
        self.erreur_affichee = False
        self.signal_erreur.connect(
            self.montrer_erreurs, Qt.ConnectionType.QueuedConnection
        )
        brancher_interface(self.signal_erreur.emit)

        # Une fois la fenêtre affichée, signale les problèmes de l'ouverture.
        QTimer.singleShot(500, self.signaler_problemes_ouverture)

    # 1.1 -- Erreurs -----------------------------------------------------------

    def signaler_problemes_ouverture(self):
        """Prévient des problèmes rencontrés avant l'affichage de la fenêtre."""

        if self.sauvegarde.probleme_ouverture is not None:

            clef, precision = self.sauvegarde.probleme_ouverture

            PopupInfo(parent=self).montrer(
                titre=self.traduire_depuis_id("pop_up_attention_titre"),
                contenu=self.traduire_depuis_id(clef, suffixe=f" : {precision}."),
                temps_max=None,
            )

        self.montrer_erreurs()

    def montrer_erreurs(self):
        """Montre, l'une après l'autre, les erreurs signalées dans l'application."""

        # Une erreur survenue pendant l'affichage d'une autre attend son tour.
        if self.erreur_affichee:
            return

        self.erreur_affichee = True
        try:
            while erreurs := lire_erreurs():
                for (clef, suites), precisions in erreurs.items():
                    PopupErreur(
                        traducteur=self.traduire_depuis_id, parent=self
                    ).montrer(clef=clef, suites=suites, precisions=precisions)
        finally:
            self.erreur_affichee = False

    # 1.2 -- Langue et couleurs ------------------------------------------------

    def set_langue_interface(self, langue: str | None = None):
        """Met à jour les textes des widgets selon la langue sélectionnée."""

        if langue is not None:
            self.langue = langue

        # Titres généraux
        self.setWindowTitle(self.traduire_depuis_id("titre_application"))

        # Profil sélectionné
        self.nom_individu.setPlaceholderText(
            self.traduire_depuis_id("nom_individu_placeholder", suffixe="...")
        )

        self.bouton_ajout.setToolTip(
            self.traduire_depuis_id("nom_individu_pop_up_titre")
        )
        self.reinit_parametres.setToolTip(
            self.traduire_depuis_id(
                "description_bouton_reinitialisation_interface", suffixe="."
            )
        )

        # Onglet 1
        self.liste_onglets.setTabText(
            self.liste_onglets.indexOf(self.onglet_cartes),
            self.traduire_depuis_id("titre_onglet_1"),
        )
        self.liste_onglets.setTabToolTip(
            self.liste_onglets.indexOf(self.onglet_cartes),
            self.traduire_depuis_id("description_onglet_1"),
        )
        self.onglet_cartes.set_langue(langue=self.langue)

        # Onglet 2
        self.liste_onglets.setTabText(
            self.liste_onglets.indexOf(self.onglet_voyages),
            self.traduire_depuis_id("titre_onglet_2"),
        )
        self.onglet_voyages.set_langue(langue=self.langue)

        # Onglet des statistiques
        self.liste_onglets.setTabText(
            self.liste_onglets.indexOf(self.onglet_statistiques),
            self.traduire_depuis_id("titre_onglet_4"),
        )
        self.liste_onglets.setTabToolTip(
            self.liste_onglets.indexOf(self.onglet_statistiques),
            self.traduire_depuis_id("titre_onglet_4"),
        )
        self.onglet_statistiques.set_langue(nouvelle_langue=self.langue)

        # Onglet des paramètres du profil
        self.liste_onglets.setTabText(
            self.liste_onglets.indexOf(self.onglet_param_profil),
            self.traduire_depuis_id("titre_onglet_param_profil"),
        )

        self.onglet_param_profil.set_langue()

        # Onglet informationnel titre_informations
        self.liste_onglets.setTabText(
            self.liste_onglets.indexOf(self.onglet_informations),
            self.traduire_depuis_id("titre_informations"),
        )
        self.onglet_informations.set_langue()

    def traduire_depuis_id(
        self,
        clef: str,
        prefixe: str = "",
        suffixe: str = "",
        depuis_id: bool = True,
        largeur_max: int | None = None,
    ) -> str:
        """
        Traduit une clé ou un ID de phrase selon la langue spécifiée.

        Args:
            clef: La clé ou l'ID de la phrase à traduire.
            prefixe: Préfixe à ajouter avant la traduction.
            suffixe: Suffixe à ajouter après la traduction.
            depuis_id: Si True, traite `cle` comme un ID à chercher dans `self.constantes.phrases_interface`.
            largeur_max: Si spécifié, tronque le texte à cette largeur maximale.

        Returns:
            str: La traduction formatée.
        """

        # Résolution de la clé si on part d'un ID
        clef = self.constantes.phrases_interface.get(clef, clef) if depuis_id else clef

        # Récupération de la traduction
        traduction = (
            prefixe
            + self.constantes.outil_differentes_langues.get(clef, {}).get(
                self.langue, clef
            )
            + suffixe
        )

        # Troncature si nécessaire
        return (
            textwrap.wrap(
                traduction,
                width=largeur_max,
                break_long_words=False,
                break_on_hyphens=False,
            )[0]
            if largeur_max is not None
            else traduction
        )

    def set_style(self, theme_application: bool | None = None):
        """Applique à toutes les pages le thème et les teintes choisis."""

        if theme_application is not None:
            self.theme_application = theme_application

        try:

            # Correspondance des paramètres
            params_trad = self.constantes.parametres_traduits

            # Récupération de l'ambiance
            theme_temp = self.constantes.liste_ambiances.get(
                obtenir_clef_par_valeur(
                    dictionnaire=params_trad["themes_cartes"].get(self.langue, {}),
                    valeur=self.onglet_cartes.theme_combo.currentText(),
                )
            )

            # Récupération des teintes utilisées
            teinte_temp = self.constantes.liste_couleurs.get(
                obtenir_clef_par_valeur(
                    dictionnaire=params_trad["teintes_couleurs"].get(self.langue, {}),
                    valeur=self.onglet_cartes.color_combo.currentText(),
                )
            )

        except:
            return

        # Sortie si une valeur n'existe pas
        if theme_temp is None or teinte_temp is None:
            self.onglet_cartes.utiliser_theme.setEnabled(False)
            self.onglet_cartes.utiliser_theme.setChecked(checked=False)
            theme_temp = theme_temp or {}
            teinte_temp = teinte_temp or None
        else:
            # Bouton de style
            self.onglet_cartes.utiliser_theme.setEnabled(True)

        # Appliquer les styles dynamiques
        style_temp = (
            0
            if self.onglet_cartes.utiliser_theme.isChecked()
            else 1 if self.theme_application else 2
        )

        # Cas général
        self.setStyleSheet(
            style_dynamique_application(
                style=style_temp,
                nuances=theme_temp,
                teinte=teinte_temp,
                limite_essais=50,
                font_size=13,
            )
        )

        # Barre du haut
        self.liste_onglets.set_couleurs(
            couleurs_onglet(
                style=style_temp,
                teinte=teinte_temp,
                nuances=theme_temp,
                sombre=not self.theme_application,
            )
        )

        # Onglet 1
        self.onglet_cartes.set_style(
            style=style_temp,
            teintes=teinte_temp,
            preset=theme_temp,
            sombre=not self.theme_application,
        )

        # Onglet 2
        self.onglet_voyages.set_style(
            style=style_temp,
            teinte=teinte_temp,
            nuances=theme_temp,
            sombre=not self.theme_application,
        )

        # Onglet de statistiques
        self.onglet_statistiques.set_style(
            style=style_temp,
            teinte=teinte_temp,
            nuances=theme_temp,
            sombre=not self.theme_application,
        )

        # Onglet des paramètres de profil
        self.onglet_param_profil.set_style(
            style=style_temp,
            teinte=teinte_temp,
            nuances=theme_temp,
            sombre=not self.theme_application,
        )

        # Onglet informationnel
        self.onglet_informations.set_style(
            style=style_temp,
            teinte=teinte_temp,
            nuances=theme_temp,
            sombre=not self.theme_application,
        )

    # 1.3 -- Enregistrement automatique ----------------------------------------

    def creer_liste_parametres(self):
        """Paramètres de toutes les pages, à enregistrer avec le profil."""

        return (
            {
                # Paramètres individuels
                "nom": self.nom_individu.currentText(),
                "langue": self.langue,
                # Lieux visités
                "dictionnaire_voyages": self.voyages,
            }
            # Onglet des paramètres de cartes
            | self.onglet_cartes.creer_dict_parametres()
            # Onglet de statistiques
            | self.onglet_statistiques.creer_dict_parametres()
            # Onglet des paramètres de profil
            | self.onglet_param_profil.creer_dict_parametres()
        )

    def exporter_liste_parametres(self):
        """Enregistre le profil, et l'ajoute à la liste s'il est nouveau."""

        # Récupération des paramètres
        parametres = self.creer_liste_parametres()

        # Actualisation du profil
        self.sauvegarde.actualiser_profil(parametres=parametres)

        # Ajout à la liste déroulante (si nécessaire)
        if parametres["nom"] not in [
            self.nom_individu.itemText(i) for i in range(self.nom_individu.count())
        ]:
            self.nom_individu.addItem(parametres["nom"])

        # Sans profil choisi, celui qui vient d'être créé devient le profil affiché.
        if self.profil_actif is None:
            self.nom_individu.blockSignals(True)
            self.nom_individu.setCurrentText(parametres["nom"])
            self.nom_individu.blockSignals(False)
            self.profil_actif = parametres["nom"]
            self.onglet_param_profil.set_profil_choisi(True)

        self.etat_enregistre = self.lire_etat()

    def lire_etat(self) -> dict:
        """Renvoie une copie de l'état actuel du profil affiché."""

        etat = copy.deepcopy(self.creer_liste_parametres())

        # La liste déroulante peut déjà afficher le profil suivant.
        etat["nom"] = self.profil_actif

        # Si Ollama est fermé, le modèle choisi auparavant est conservé.
        if not etat.get("modele_IA"):
            etat["modele_IA"] = self.sauvegarde.renvoyer_profil(
                nom=self.profil_actif
            ).get("modele_IA")

        return etat

    def enregistrer_si_modifie(self):
        """Enregistre le profil affiché s'il a changé depuis la dernière fois.

        Un enregistrement qui avait échoué est tenté à nouveau.
        """

        if self.chargement_en_cours:
            return

        etat = None if self.profil_actif is None else self.lire_etat()
        if etat is not None and etat != self.etat_enregistre:
            self.sauvegarde.actualiser_profil(parametres=etat)
            self.etat_enregistre = etat
        elif self.sauvegarde.en_attente:
            self.sauvegarde.exporter_sauvegarde()

        if not self.sauvegarde.en_attente:
            self.echecs_enregistrement = 0
            return

        self.echecs_enregistrement += 1
        if self.echecs_enregistrement == ECHECS_AVANT_MESSAGE:
            signaler_erreur("erreur_enregistrement")

    def actualiser_modele_IA(self):
        """Prend en compte les modèles d'Ollama, connus après l'ouverture.

        Leur arrivée peut changer le modèle affiché : ce n'est pas une modification
        du profil, qui ne doit donc pas être réenregistré.
        """

        if self.etat_enregistre is not None:
            self.etat_enregistre["modele_IA"] = self.lire_etat()["modele_IA"]

    def modifier_voyages(self, dictionnaire: dict):
        """Prend en compte des voyages modifiés et les enregistre aussitôt."""

        # Un nouveau lieu de vie peut changer le point de départ de tous les voyages.
        actualiser_references(
            voyages=dictionnaire, centres=self.constantes.centres_des_lieux
        )

        self.set_dictionnaire_destinations(dictionnaire=dictionnaire)
        self.enregistrer_si_modifie()

    def closeEvent(self, event):
        """Enregistre les dernières modifications avant la fermeture."""

        self.timer_enregistrement.stop()
        self.enregistrer_si_modifie()

        # Fermer maintenant ferait perdre les dernières modifications.
        if self.sauvegarde.en_attente and not PopupOuiNon(
            traducteur=self.traduire_depuis_id, parent=self
        ).montrer(
            titre=self.traduire_depuis_id("pop_up_attention_titre"),
            contenu=self.traduire_depuis_id("erreur_fermeture"),
        ):
            self.timer_enregistrement.start()
            event.ignore()
            return

        super().closeEvent(event)

    # 1.4 -- Voyages et cartes -------------------------------------------------

    def set_dictionnaire_destinations(self, dictionnaire: dict):
        """Change les voyages, et met à jour les pages qui s'en servent."""

        # Profils enregistrés avant l'arrivée des lieux de vie
        if references_manquantes(dictionnaire):
            actualiser_references(
                voyages=dictionnaire, centres=self.constantes.centres_des_lieux
            )

        self.voyages = dictionnaire
        self.onglet_voyages.set_voyages(dictionnaire=self.voyages)

        # Un voyage à venir ne donne encore ni statistique, ni pays visité
        dict_temp = voyages_vers_destinations(
            dict_voyages=separer_voyages(self.voyages)[0]
        )
        bool_temp = dict_temp != {"granu_1": {}, "granu_2": {}}

        self.liste_onglets.setTabVisible(
            self.liste_onglets.indexOf(self.onglet_statistiques),
            bool_temp,
        )
        self.onglet_informations.set_statistiques_disponibles(bool_temp)

        self.onglet_statistiques.set_dicts_granu(dict_nv=copy.deepcopy(dictionnaire))
        self.onglet_cartes.set_pays_visites(
            sorted({pays for granu in dict_temp.values() for pays in granu or {}})
        )

    def publier_cartes(self):
        """Enregistre le profil, puis lance la création des cartes."""

        # Export
        self.exporter_liste_parametres()

        # Publication des cartes
        self.onglet_cartes.fonction_principale(settings=self.creer_liste_parametres())

    # 1.5 -- Profils -----------------------------------------------------------

    def initialiser_sauvegarde(self, reinitialiser: bool):
        """Enregistre le profil affiché, puis charge celui qui est sélectionné."""

        self.enregistrer_si_modifie()
        self.sauvegarde.copier_si_different()

        # Pendant le chargement, les réglages changent un par un.
        self.chargement_en_cours = True
        try:
            self.charger_profil(reinitialiser=reinitialiser)
        finally:
            self.chargement_en_cours = False

        nom = self.nom_individu.currentText()
        self.profil_actif = nom if self.sauvegarde.profil_existant(nom) else None
        self.onglet_param_profil.set_profil_choisi(self.profil_actif is not None)
        self.etat_enregistre = self.lire_etat()

    def charger_profil(self, reinitialiser: bool):
        """Affiche le profil choisi, ou un profil vide."""

        if not reinitialiser:
            nom = self.nom_individu.currentText()
            sauv = self.sauvegarde.renvoyer_profil(nom=nom)
        else:
            self.nom_individu.setCurrentText("")
            self.nom_individu.blockSignals(True)
            self.nom_individu.setCurrentIndex(-1)
            self.nom_individu.blockSignals(False)
            sauv = {}

        self.liste_onglets.setCurrentIndex(
            self.liste_onglets.indexOf(self.onglet_cartes)
        )

        self.afficher_reglages(sauv)

        # Récupération des destinations
        if "dictionnaire_voyages" in list(sauv.keys()):

            # Version actuelle
            self.set_dictionnaire_destinations(
                dictionnaire=sauv.get("dictionnaire_voyages", {})
            )

        else:

            # Version ancienne
            self.set_dictionnaire_destinations(
                dictionnaire=destinations_vers_voyages(
                    regions=sauv.get("dictionnaire_regions") or {},
                    departements=sauv.get("dictionnaire_departements") or {},
                    langue=self.langue,
                    longueur_id_voyage=self.longueur_id_voyage,
                )
            )

        self.set_style()

    def afficher_reglages(self, sauv: dict):
        """Place les réglages d'un profil dans toutes les pages."""

        # Onglet des paramètres du profil
        self.onglet_param_profil.initialiser_param_profil(**sauv)

        self.set_langue_interface()

        # Onglet des paramètres de cartes
        self.onglet_cartes.initialiser_onglet(**sauv)

        # Onglet de statistiques
        self.onglet_statistiques.initialiser_onglet(**sauv)

    def reprendre_reglages(self, reglages: dict):
        """
        Reprend les réglages d'un profil importé, si celui affiché est encore vide.

        Un profil qui a déjà des voyages reçoit ceux du fichier, mais garde ses
        propres réglages.
        """

        if self.voyages:
            return

        # Le dossier de l'autre ordinateur n'existe peut-être pas sur celui-ci
        dossier = self.onglet_param_profil.get_dossier()
        importe = reglages.get("dossier_stockage")
        if dossier is None and importe and os.path.isdir(importe):
            dossier = importe

        self.chargement_en_cours = True
        try:
            self.afficher_reglages(reglages | {"dossier_stockage": dossier})
            self.set_style()
        finally:
            self.chargement_en_cours = False

    def supprimer_clef(self, clef):
        """Supprime un profil, après confirmation."""

        # Pop-up afin de s'assurer de la décision
        if not PopupOuiNon(traducteur=self.traduire_depuis_id).montrer(
            titre=self.traduire_depuis_id(clef="titre_pop_up_suppression"),
            contenu=self.traduire_depuis_id(
                clef="contenu_pop_up_suppression", suffixe="."
            ),
        ):
            return

        # Suppression de l'individu
        suppression_ok = self.sauvegarde.supprimer_profil(clef=clef)

        if suppression_ok:

            # Le profil supprimé ne doit pas être enregistré à nouveau.
            self.profil_actif = None

            # Mise à jour de la liste déroulante
            self.nom_individu.clear()
            self.nom_individu.addItems(self.sauvegarde.renvoyer_liste_profils())

            # Réinitialisation des paramètres
            self.initialiser_sauvegarde(reinitialiser=True)

    def ajouter_profil(self):
        """Demande un nom, puis crée le profil."""

        nouveau_profil = PopupSaisieTexte(
            traducteur=self.traduire_depuis_id, parent=self
        ).montrer(
            titre=self.traduire_depuis_id("nom_individu_pop_up_titre"),
            texte=self.traduire_depuis_id("nom_individu_pop_up_texte", suffixe=" :"),
            placeholder=self.traduire_depuis_id(
                "nom_individu_pop_up_placeholder", suffixe="..."
            ),
            largeur=250,
        )

        # Valeur cohérente
        if nouveau_profil:

            # Valeur existante
            if self.sauvegarde.profil_existant(profil=nouveau_profil):
                self.signaler_nom_pris()

            # Valeur non existante
            else:

                # Ajout du nom à la liste existante
                self.nom_individu.addItem(nouveau_profil)

                # Export sous forme de YAML
                param_temp = self.creer_liste_parametres()
                param_temp["nom"] = nouveau_profil
                self.sauvegarde.actualiser_profil(parametres=param_temp)

                # Pop-up de fin
                PopupInfo(parent=self).montrer(
                    titre=self.traduire_depuis_id("nom_individu_pop_up_titre"),
                    contenu=self.traduire_depuis_id(
                        "nom_individu_pop_up_reussite", suffixe=" !"
                    ),
                    temps_max=8000,
                )

                # Utilisation du profil en question
                self.nom_individu.setCurrentText(nouveau_profil)
                self.initialiser_sauvegarde(reinitialiser=False)

    def signaler_nom_pris(self):
        """Prévient qu'un autre profil porte déjà le nom saisi."""

        PopupInfo(parent=self).montrer(
            titre=self.traduire_depuis_id("pop_up_probleme_titre"),
            contenu=self.traduire_depuis_id("nom_individu_deja_pris", suffixe="."),
            temps_max=10000,
        )

    def renommer_profil(self):
        """Demande un nouveau nom pour le profil affiché, et le lui donne."""

        ancien = self.profil_actif
        nouveau = PopupSaisieTexte(
            traducteur=self.traduire_depuis_id, parent=self
        ).montrer(
            titre=self.traduire_depuis_id("renommer_profil"),
            texte=self.traduire_depuis_id("nom_individu_pop_up_texte", suffixe=" :"),
            placeholder=self.traduire_depuis_id(
                "nom_individu_pop_up_placeholder", suffixe="..."
            ),
            largeur=250,
            valeur=ancien,
        )
        if not nouveau or nouveau == ancien:
            return

        if self.sauvegarde.profil_existant(profil=nouveau):
            self.signaler_nom_pris()
            return

        # Les derniers réglages sont enregistrés avant de changer de nom.
        self.enregistrer_si_modifie()
        if not self.sauvegarde.renommer_profil(ancien=ancien, nouveau=nouveau):
            return

        self.profil_actif = self.etat_enregistre["nom"] = nouveau
        self.nom_individu.setItemText(self.nom_individu.findText(ancien), nouveau)
        self.nom_individu.updateGeometry()  # L'étiquette suit la longueur du nom.

    # 1.6 -- Pages -------------------------------------------------------------

    def ouvrir_etape(self, etape: str):
        """Ouvre l'onglet d'une étape du mode d'emploi."""

        self.liste_onglets.setCurrentWidget(
            {
                "profil": self.onglet_param_profil,
                "voyages": self.onglet_voyages,
                "cartes": self.onglet_cartes,
                "statistiques": self.onglet_statistiques,
            }[etape]
        )

    def changement_onglet(self, index):
        if index == self.liste_onglets.indexOf(self.onglet_statistiques):
            self.onglet_statistiques.cliquer_bouton_onglet(num_onglet=None)
