################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_1_Onglets/onglet_4/                                          #
# Onglet 4 – Création de l'onglet complet                                      #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


import copy

from PyQt6.QtWidgets import QWidget, QHBoxLayout, QStackedWidget

from _0_Utilitaires._0_07_fonctions_voyages import separer_voyages
from _0_Utilitaires._0_1_fonctions_utiles_gen import voyages_vers_destinations
from _0_Utilitaires._0_2_fonctions_graphiques import Drapeaux
from _4_Interface._4_1_Onglets.onglet_2.onglet_2_dessin import couleurs_onglet
from _4_Interface._4_1_Onglets.onglet_4 import onglet_4_0_vignettes as vignettes
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_0_menu import CarnetNav
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_1.onglet_4_1 import OngletHemicycle
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_2 import onglet_4_2_classement
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_3 import onglet_4_3_X_recommendations
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_4 import onglet_4_4_X
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_5 import onglet_4_5_X_calendrier
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_6 import onglet_4_6
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_7.onglet_4_7_portrait_IA import (
    ProfilVoyageurIA,
)


# 1 -- Classe de l'onglet contenant les statistiques ---------------------------


class OngletTopPays(QWidget):

    dict_voyages = {}

    def __init__(
        self,
        constantes,
        fct_traduction,
        table_superficie,
        parent,
    ):
        super().__init__(parent)

        # Fonction de traduction
        self.fonction_traduction = fct_traduction

        # Drapeaux, chargés au moment où ils s'affichent
        self.drapeaux_dict = Drapeaux(
            chemin=constantes.direction_donnees_drapeaux,
            liste_pays=list(constantes.granularite_max_pays.keys()),
        )

        # Hémicycle
        self.hemicycle = OngletHemicycle(
            constantes=constantes,
            fonction_traduction=fct_traduction,
            drapeaux=self.drapeaux_dict,
        )

        # Pays les plus visités (en %)
        self.classement_widget = onglet_4_2_classement.ClassementPays(
            constantes=constantes,
            table_superficie=table_superficie,
            fct_traduction=self.fonction_traduction,
            drapeaux_dict=self.drapeaux_dict,
        )

        # Recommandations de voyage
        self.recommandations = onglet_4_3_X_recommendations.PaysAVisiter(
            constantes=constantes,
            table_superficie=table_superficie,
            fct_traduire=fct_traduction,
            parent=None,
        )

        # Pays visités les plus de fois
        self.pays_souvent_visites = onglet_4_4_X.PaysLesPlusVisites(
            constantes=constantes, fct_traduction=fct_traduction, parent=None
        )

        # Calendrier des visites
        self.calendrier_visites = onglet_4_5_X_calendrier.CalendrierVisite(
            constantes=constantes, fct_traduction=fct_traduction, parent=None
        )

        # Tableau de bord
        self.tableau_de_bord = onglet_4_6.OngletTableauDeBord(
            fct_traduction=fct_traduction,
            parent=None,
            constantes=constantes,
            duree_animation=2000,
        )

        self.portrait_IA = ProfilVoyageurIA(
            fct_traduction=fct_traduction,
            parent=self,  # contexte=131072
        )

        # Mise en page des sous-onglets
        layout = QHBoxLayout(self)

        # Pages
        self.pages = QStackedWidget()
        self.pages.addWidget(self.tableau_de_bord)
        self.pages.addWidget(self.hemicycle)
        self.pages.addWidget(self.classement_widget)
        self.pages.addWidget(self.recommandations)
        self.pages.addWidget(self.pays_souvent_visites)
        self.pages.addWidget(self.calendrier_visites)
        self.pages.addWidget(self.portrait_IA)

        # Menu : un billet par page, dans l'ordre d'affichage
        self.menu = CarnetNav()
        self.btn_tableau_de_bord = self.menu.ajouter_billet(
            vignettes.vignette_tableau_de_bord
        )
        self.btn_hemicycle = self.menu.ajouter_billet(vignettes.vignette_continents)
        self.btn_top_pays = self.menu.ajouter_billet(vignettes.vignette_podium)
        self.btn_recommandations = self.menu.ajouter_billet(vignettes.vignette_quai)
        self.btn_pays_souvent_visites = self.menu.ajouter_billet(
            vignettes.vignette_temple
        )
        self.btn_calendrier = self.menu.ajouter_billet(vignettes.vignette_calendrier)
        self.btn_portrait_IA = self.menu.ajouter_billet(vignettes.vignette_portrait)

        # Association entre les pages et leurs billets, qui sert aussi à choisir le
        # bon billet quand une page s'ouvre sans clic (ex. : initialiser_onglet)
        self._boutons_pages = [
            (self.tableau_de_bord, self.btn_tableau_de_bord),
            (self.hemicycle, self.btn_hemicycle),
            (self.classement_widget, self.btn_top_pays),
            (self.recommandations, self.btn_recommandations),
            (self.pays_souvent_visites, self.btn_pays_souvent_visites),
            (self.calendrier_visites, self.btn_calendrier),
            (self.portrait_IA, self.btn_portrait_IA),
        ]
        for page, bouton in self._boutons_pages:
            bouton.clicked.connect(
                lambda _, page=page: self.cliquer_bouton_onglet(
                    num_onglet=self.pages.indexOf(page)
                )
            )

        # Layout principal : la page garde l'essentiel de la largeur
        layout.addWidget(self.menu, stretch=1)
        layout.addWidget(self.pages, stretch=4)

    def set_langue(self, nouvelle_langue):
        self.hemicycle.set_langue(langue=nouvelle_langue)
        self.classement_widget.set_langue(nouvelle_langue)
        self.recommandations.set_langue(langue=nouvelle_langue)
        self.pays_souvent_visites.set_langue(langue=nouvelle_langue)
        self.calendrier_visites.set_langue(langue=nouvelle_langue)
        self.tableau_de_bord.set_langue(langue=nouvelle_langue)
        self.portrait_IA.set_langue(langue=nouvelle_langue)

        texte_onglet_1 = self.fonction_traduction("titre_sous_onglet_4_1")
        texte_onglet_2 = self.fonction_traduction("titre_sous_onglet_4_2")
        texte_onglet_3 = self.fonction_traduction("titre_sous_onglet_4_3")
        texte_onglet_4 = self.fonction_traduction("titre_sous_onglet_4_4")
        texte_onglet_5 = self.fonction_traduction("titre_sous_onglet_4_5")
        texte_onglet_6 = self.fonction_traduction("titre_sous_onglet_4_6")
        texte_onglet_7 = self.fonction_traduction("titre_sous_onglet_4_7")

        self.btn_hemicycle.set_texte(texte_onglet_1)
        self.btn_top_pays.set_texte(texte_onglet_2)
        self.btn_top_pays.setToolTip(
            self.fonction_traduction("description_onglet_4", suffixe=".")
        )
        self.btn_recommandations.set_texte(texte_onglet_3)
        self.btn_pays_souvent_visites.set_texte(texte_onglet_4)
        self.btn_calendrier.set_texte(texte_onglet_5)
        self.btn_tableau_de_bord.set_texte(texte_onglet_6)
        self.btn_portrait_IA.set_texte(texte_onglet_7)

    def set_style(self, style: int, teinte, nuances, sombre: bool = False):
        """
        Applique le style de l'application au menu et aux pages.

        sombre : indique si l'application est sombre, sous le thème des cartes.
        """

        # Style de l'hémicycle
        self.hemicycle.set_style(style=style, teinte=teinte, nuances=nuances)

        # Style du menu
        self.menu.set_couleurs(
            couleurs_onglet(style=style, teinte=teinte, nuances=nuances, sombre=sombre)
        )

        # Décor des recommandations (quai de jour ou de nuit)
        self.recommandations.set_style(style=style, teinte=teinte, nuances=nuances)

        # Graphiques
        self.pays_souvent_visites.set_style(style=style, teinte=teinte, nuances=nuances)
        self.calendrier_visites.set_style(
            style=style, teinte=teinte, nuances=nuances, sombre=sombre
        )

        # Onglet de tableau de bord
        self.tableau_de_bord.set_style(style=style, teintes=teinte, nuances=nuances)

    def set_dicts_granu(self, dict_nv):
        """
        Donne les voyages à chaque page.

        Les statistiques ne comptent que les voyages déjà commencés. Le calendrier
        montre aussi les autres, si sa période va dans le futur, et les suggestions
        en tiennent compte pour ne pas proposer un lieu déjà prévu.
        """

        # Attention, la màj de self.classement_widget se fait dans cliquer_bouton_onglet
        dict_copy = copy.deepcopy(dict_nv)
        self.dict_voyages = dict_copy
        self.recommandations.set_dicts_granu(dict_nv=dict_copy)
        self.calendrier_visites.set_voyages(voyages=dict_copy)

        faits, a_venir = separer_voyages(dict_copy)
        dict_temp = voyages_vers_destinations(faits)
        self.hemicycle.set_pays_visites(pays_visites=dict_temp)
        self.classement_widget.set_dicts_granu(dict_nv=dict_temp)
        self.pays_souvent_visites.set_voyages(voyages=faits)
        self.tableau_de_bord.set_voyages(voyages=faits, a_venir=a_venir)
        self.portrait_IA.set_voyages(voyages=faits)

    def initialiser_onglet(self, **kwargs):
        self.cliquer_bouton_onglet(num_onglet=self.pages.indexOf(self.tableau_de_bord))
        self.recommandations.initialiser_onglet(**kwargs)
        self.portrait_IA.initialiser_onglet(**kwargs)
        self.hemicycle.initialiser_onglet(**kwargs)

    def get_recommandations_nb(self):
        return self.recommandations.get_recommandations_nb()

    def get_modele_IA(self):
        return self.portrait_IA.get_modele_IA()

    def creer_dict_parametres(self):

        return {
            # Recommandations
            "recommandations_nb": self.get_recommandations_nb(),
            # Modèle IA
            "modele_IA": self.get_modele_IA(),
        }

    def cliquer_bouton_onglet(self, num_onglet: int | None):

        if num_onglet is not None:
            self.pages.setCurrentIndex(num_onglet)
        else:
            num_onglet = self.pages.currentIndex()

        # Met en évidence le billet correspondant à la page affichée, même
        # quand cette méthode est appelée sans passer par un clic
        for page, bouton in self._boutons_pages:
            if self.pages.indexOf(page) == num_onglet:
                bouton.setChecked(True)
                break

        if num_onglet == self.pages.indexOf(self.classement_widget):
            self.classement_widget.lancer_classement_par_granularite()

        if num_onglet == self.pages.indexOf(self.tableau_de_bord):
            self.tableau_de_bord.update_widgets()

        if num_onglet == self.pages.indexOf(self.pays_souvent_visites):
            self.pays_souvent_visites.creer_graphique()
