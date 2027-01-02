################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_1_Onglets/onglet_2                                           #
# Onglet 2 – Voyages : onglet complet                                          #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


import os
import yaml
from functools import partial

from PyQt6.QtCore import pyqtSignal
from PyQt6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QFileDialog,
    QSizePolicy,
    QDialog,
    QToolBar,
)

from _0_Utilitaires._0_01_fonctions_generales import voyages_vers_destinations
from _0_Utilitaires._0_03_fonctions_pyqt6 import reset_combo
from _0_Utilitaires._0_07_voyages import (
    detecter_type_yaml,
    voyage_id,
    creer_voyage,
    moderniser_voyages,
    separer_profil,
    separer_voyages,
    trier_voyages,
    voyages_absents,
)
from _0_Utilitaires._0_14_bouton_icone import (
    QPushButtonIcone,
)
from _0_Utilitaires._0_18_liste_deroulante import ListeDeroulante
from _0_Utilitaires._0_23_journal import journal, signaler_erreur
from _4_Interface._4_1_Onglets.onglet_2.onglet_2_03_ajout_voyage import CreerVoyage
from _4_Interface._4_1_Onglets.onglet_2.onglet_2_09_arbre_voyages import ArbreVoyages
from _4_Interface._4_1_Onglets.onglet_2.onglet_2_10_arbre_destinations import (
    ArbreDestinations,
)
from _4_Interface._4_1_Onglets.onglet_2.onglet_2_02_bloc import Bloc, Panneau
from _4_Interface._4_1_Onglets.onglet_2.onglet_2_01_dessin import (
    couleurs_onglet,
    dessiner_epingle,
)
from _4_Interface._4_1_Onglets.onglet_2.onglet_2_04_recherche_lieux import (
    RechercheLieux,
)
from _4_Interface._4_3_Dessins._4_3_1_Icones._4_3_1_11_valise import (
    _dessiner_icone_valise,
)
from _4_Interface._4_3_Dessins._4_3_1_Icones._4_3_1_16_telecharger import (
    _dessiner_icone_telechargement,
)
from _4_Interface._4_3_Dessins._4_3_1_Icones._4_3_1_18_eventail import (
    _dessiner_icone_arbre_deplier,
    _dessiner_icone_arbre_replier,
)
from _4_Interface._4_3_Dessins._4_3_1_Icones._4_3_1_20_attention import (
    _dessiner_icone_avertissement,
)
from _4_Interface._4_3_Dessins._4_3_1_Icones._4_3_1_21_panneaux_destination import (
    _dessiner_icone_voyage,
)

# Correspondances entre les identifiants de tri et les critères utilisés
# par la fonction utilitaire de tri des voyages.
CORRESPONDANCES_TRI = {
    "tri_ordre_creation_voyages": "clef",
    "tri_nom_voyages": "nom",
    "tri_dates_debut_voyages": "date",
}


# 1 -- Classe de sélection des destinations ------------------------------------


class OngletVoyages(QWidget):
    """Coordonne les voyages, leurs destinations et les actions de l'onglet.

    La classe conserve le dictionnaire des voyages et délègue leur affichage
    aux deux arbres spécialisés. Les modifications sont signalées par
    ``dict_modif`` afin que le profil principal reste synchronisé.
    """

    # Signal de modification des lieux visités
    dict_modif = pyqtSignal(dict)

    # Réglages trouvés dans un fichier importé, avant l'ajout de ses voyages
    reglages_importes = pyqtSignal(dict)

    def __init__(self, constantes, fct_traduire, longueur=10):
        super().__init__()

        # Variables globales de la classe
        self.voyages = {}
        self.langue = "français"
        self.couleurs = couleurs_onglet(style=1)
        self.longueur = longueur

        # Initialisé vide puis rempli avec les libellés traduits dans set_langue.
        # Cela permet aussi d'appeler afficher_voyages avant la première traduction.
        self.dict_correspondances_tri = {}

        # Fonctions et constantes
        self.constantes = constantes
        self.fonction_traduire = fct_traduire

        # Recherche de lieux, gardée d'une fenêtre de voyage à l'autre
        self.recherche = RechercheLieux(
            df=constantes.hierarchie_complete_par_pays,
            granularite_max_pays={
                pays: constantes.granularite_max_pays.get(pays, 2)
                for pays in constantes.hierarchie_par_pays
            },
        )

        # Layout de l'onglet
        layout = QVBoxLayout()

        # Avertissement
        self.avertissement_prio = QLabel()
        self.avertissement_prio.setWordWrap(True)
        bloc_avertissement = Bloc(self.couleurs, icone=_dessiner_icone_avertissement)
        bloc_avertissement.ajouter(
            self.avertissement_prio, stretch=1, style="font-size: 9pt;"
        )

        # Bouton d'ajout de voyages
        self.ajouter_voyage_bouton = QPushButtonIcone(
            fonction_dessin=_dessiner_icone_voyage, taille=40
        )
        self.ajouter_voyage_bouton.clicked.connect(
            lambda x: self.creer_voyage_ui(clef=None)
        )

        # Liste des options de tri
        self.options_tri = ListeDeroulante()
        self.options_tri.currentTextChanged.connect(lambda x: self.afficher_voyages())

        # Bouton d'import d'un YAML
        self.chargement_yaml_bouton = QPushButtonIcone(
            fonction_dessin=partial(_dessiner_icone_telechargement, export=False),
            taille=40,
        )
        self.chargement_yaml_bouton.clicked.connect(self.charger_yaml)

        # Bouton de dépliage
        self.deplier = QPushButtonIcone(
            fonction_dessin=_dessiner_icone_arbre_deplier, taille=40
        )
        self.deplier.clicked.connect(lambda: self.replier_deplier_arbres(False))
        self.replier = QPushButtonIcone(
            fonction_dessin=_dessiner_icone_arbre_replier, taille=40
        )
        self.replier.clicked.connect(lambda: self.replier_deplier_arbres(True))

        # Barre d'outils
        spacer = QWidget()
        spacer.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)
        spacer.setStyleSheet("background: transparent;")
        toolbar_temp = QToolBar()
        toolbar_temp.setMovable(False)  # On ne peut pas la déplacer
        toolbar_temp.setFloatable(False)
        toolbar_temp.setStyleSheet("QToolBar { padding: 0px; }")
        toolbar_temp.addWidget(self.ajouter_voyage_bouton)
        toolbar_temp.addWidget(self.chargement_yaml_bouton)
        toolbar_temp.addWidget(spacer)
        toolbar_temp.addWidget(self.options_tri)
        toolbar_temp.addWidget(self.deplier)
        toolbar_temp.addWidget(self.replier)
        bloc_outils = Bloc(self.couleurs)
        bloc_outils.ajouter(toolbar_temp, stretch=1)

        # Liste des voyages
        self.liste_voyage_groupbox = Panneau(
            self.couleurs, icone=_dessiner_icone_valise
        )
        self.liste_voyage_groupbox.setSizePolicy(
            QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Expanding
        )

        self.arbre_voyages = ArbreVoyages(
            constantes=self.constantes,
            fonction_traduire=self.fonction_traduire,
            parent=self,
        )
        self.arbre_voyages.voyage_double_clique.connect(self.creer_voyage_ui)
        self.arbre_voyages.crayon_clique.connect(self.creer_voyage_ui)
        self.arbre_voyages.ajout_clique.connect(lambda: self.creer_voyage_ui(None))
        self.liste_voyage_groupbox.accueillir(self.arbre_voyages)

        # Destinations visitées
        self.liste_destinations_groupbox = Panneau(
            self.couleurs, icone=dessiner_epingle
        )
        self.arbre_destinations = ArbreDestinations(
            traduire_depuis_id=self.fonction_traduire,
            constantes=constantes,
            parent=self,
        )
        self.liste_destinations_groupbox.accueillir(self.arbre_destinations)

        # Layout des voyages et destinations
        layout_temp = QHBoxLayout()
        layout_temp.addWidget(self.liste_voyage_groupbox, stretch=1)
        layout_temp.addWidget(self.liste_destinations_groupbox, stretch=1)

        # Layout complet
        layout.addWidget(bloc_outils)
        layout.addLayout(layout_temp, stretch=1)
        layout.addWidget(bloc_avertissement)

        # Éléments dont les couleurs suivent le style de l'application
        self.elements_colores = [
            bloc_outils,
            self.liste_voyage_groupbox,
            self.arbre_voyages,
            self.liste_destinations_groupbox,
            self.arbre_destinations,
            bloc_avertissement,
        ]

        self.setLayout(layout)

    def charger_yaml(self):
        """Importe le fichier YAML d'un profil, de voyages ou d'anciens lieux.

        Le format est détecté avant l'ajout ; chaque voyage importé reçoit un
        identifiant automatique, et ceux déjà présents sont laissés de côté.
        L'interface est actualisée après l'import.
        """

        chemin_yaml, _ = QFileDialog.getOpenFileName(
            self,
            self.fonction_traduire("pop_up_yaml"),
            "",
            "YAML Files (*.yaml *.yml)",
        )

        if chemin_yaml:

            try:
                with open(chemin_yaml, "r", encoding="utf-8") as file:
                    data, reglages = separer_profil(yaml.safe_load(file))
                type_yaml = detecter_type_yaml(dictionnaire=data)
                if not type_yaml:
                    raise ValueError("Aucun voyage dans le fichier")
            except Exception:
                journal.exception("Import de voyages impossible")
                signaler_erreur(
                    "erreur_import", precision=os.path.basename(chemin_yaml)
                )
                return

            if reglages:
                self.reglages_importes.emit(reglages)

            # Ce sont des voyages
            if type_yaml is True:
                voyages = list(moderniser_voyages(data).values())

            # Ce sont des lieux visités, rangés par pays
            else:
                voyages = [
                    creer_voyage(
                        nom=None,
                        date_deb=None,
                        date_fin=None,
                        compagnons=None,
                        regions={clef: valeur} if type_yaml == "granu_1" else {},
                        departements={clef: valeur} if type_yaml == "granu_2" else {},
                        langue=self.langue,
                    )
                    for clef, valeur in data.items()
                ]

            for voyage in voyages_absents(voyages, self.voyages):
                self.ajouter_voyage(voyage=voyage, clef=None)

            self.dict_modif.emit(self.voyages)
            self.set_langue(langue=None)
            self.chargement_yaml_bouton.valider_temporairement(temps_ms=3000)

    def set_voyages(self, dictionnaire: dict):
        """Remplace le dictionnaire des voyages et actualise les arbres."""
        self.voyages = dictionnaire
        self.afficher_voyages()

    def set_langue(self, langue):
        """Met à jour la langue, les libellés et les options de tri."""

        # Mise à jour de la langue
        if langue is not None:
            self.langue = langue

        # Mise à jour de l'interface
        self.liste_voyage_groupbox.setTitle(
            self.fonction_traduire("titre_liste_voyages")
        )
        self.liste_destinations_groupbox.setTitle(
            self.fonction_traduire("titre_liste_destinations")
        )

        # Avertissement
        self.avertissement_prio.setText(
            self.fonction_traduire("avertissement_onglet_2", suffixe=".")
        )

        # Boutons
        self.ajouter_voyage_bouton.setToolTip(
            self.fonction_traduire("bouton_ajouter_voyage")
        )

        # Chargement des YAMLs
        self.chargement_yaml_bouton.setToolTip(
            self.fonction_traduire("description_titre_chargement_yaml", suffixe=".")
        )

        # Options de tri
        self.dict_correspondances_tri = {
            self.fonction_traduire(clef): corresp
            for clef, corresp in CORRESPONDANCES_TRI.items()
        }
        reset_combo(
            self.options_tri,
            list(self.dict_correspondances_tri.keys()),
        )

        # Dépliage et repliage des arbres
        self.deplier.setToolTip(self.fonction_traduire("arbre_deplier"))
        self.replier.setToolTip(self.fonction_traduire("arbre_replier"))

        # Arbre des voyages
        self.arbre_voyages.set_langue(self.langue)
        self.arbre_destinations.set_langue(self.langue)
        self.afficher_voyages()

    def set_style(self, style, teinte, nuances, sombre=False):
        """
        Applique le style graphique aux arbres et à leur cadre.

        sombre : indique si l'application est sombre, sous le thème des cartes.
        """

        self.couleurs = couleurs_onglet(
            style=style, teinte=teinte, nuances=nuances, sombre=sombre
        )

        for element in self.elements_colores:
            element.set_couleurs(self.couleurs)

    def ajouter_voyage(self, voyage: dict, clef: str | None):
        """Ajoute un voyage en conservant ou en générant son identifiant."""

        clef = voyage_id(voyages=self.voyages, clef=clef, longueur=self.longueur)
        self.voyages[clef] = voyage

    def creer_voyage_ui(self, clef):
        """Ouvre la boîte de création ou d'édition d'un voyage.

        Seule une validation explicite modifie le dictionnaire des voyages ;
        la suppression est traitée via le résultat de la boîte de dialogue.
        """

        objet = CreerVoyage(
            visites=self.voyages,
            clef=clef,
            constantes=self.constantes,
            fct_traduction=self.fonction_traduire,
            recherche=self.recherche,
            couleurs=self.couleurs,
            parent=self,
            longueur=self.longueur,
            langue=self.langue,
        )

        if objet.exec() == QDialog.DialogCode.Accepted:
            if objet.ajouter:
                clef, voyage = objet.resultat
                self.ajouter_voyage(voyage=voyage, clef=clef)
            else:
                clef = objet.clef
                if clef in self.voyages:
                    del self.voyages[clef]

            self.dict_modif.emit(self.voyages)

        self.afficher_voyages()

    def afficher_voyages(self):
        """Met à jour l'arbre avec le contenu de self.voyages."""

        clefs_temp = trier_voyages(
            dictionnaire=self.voyages,
            tri=self.dict_correspondances_tri.get(self.options_tri.currentText()),
        )

        self.arbre_voyages.peupler(voyages=self.voyages, ordre_clefs=clefs_temp)

        faits, a_venir = separer_voyages(self.voyages)
        self.arbre_destinations.set_dicts_granu(
            dict_nv=voyages_vers_destinations(faits), a_venir=a_venir
        )
        self.arbre_destinations.setVisible(bool(self.voyages))

    def replier_deplier_arbre(self, arbre, replier: bool):
        """Replie ou déplie tous les nœuds d'un arbre."""
        if replier:
            arbre.collapseAll()
        else:
            arbre.expandAll()

    def replier_deplier_arbres(self, replier: bool):
        """Applique la même action de repli ou de dépliage aux deux arbres."""

        self.replier_deplier_arbre(arbre=self.arbre_voyages, replier=replier)
        self.replier_deplier_arbre(arbre=self.arbre_destinations, replier=replier)
