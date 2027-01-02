################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_1_Onglets/onglet_4/onglet_4_3                                #
# Onglet 4.3 – Suggestions de nouvelles destinations                           #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


import random

from PyQt6.QtCore import QThread
from PyQt6.QtWidgets import (
    QWidget,
    QHBoxLayout,
    QVBoxLayout,
    QGridLayout,
)

from _0_Utilitaires._0_01_fonctions_generales import voyages_vers_destinations
from _0_Utilitaires._0_03_fonctions_pyqt6 import vider_layout
from _0_Utilitaires._0_06_traductions import traduire_pays

from _4_Interface._4_1_Onglets.onglet_4.onglet_4_3.onglet_4_3_1_calculs import (
    WorkerRecommandation,
)
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_3.onglet_4_3_2_reco_par_pays import (
    CarteRecommandationPays,
)
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_3.onglet_4_3_3_titre import (
    TitreRecommandations,
)
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_3.onglet_4_3_4_reco_simple import (
    CarteRecommandationSimple,
)
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_3.onglet_4_3_5_bouton import (
    BoutonRecommandation,
)
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_3.onglet_4_3_6_choix_nombre import (
    SpinBoxGare,
)
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_3.onglet_4_3_7_zone_defilement import (
    ScrollAreaGare,
)
from _4_Interface._4_4_Icones_pays._4_4_000_charger_icone_pays import charger_icone_pays


# 1 -- Classe de recommandations -----------------------------------------------


class PaysAVisiter(QWidget):
    """Interface des suggestions de destinations et de leur calcul."""

    def __init__(
        self,
        constantes,
        table_superficie,
        fct_traduire,
        parent=None,
        par_pays: bool = True,
    ):
        """Initialise les données, les paramètres et les widgets de l'onglet."""
        super().__init__(parent)

        # Données générales
        self.df_caracteristiques = constantes.df_caracteristiques_pays
        self.df_traits = constantes.df_traits_des_regions
        self.table_superficie = table_superficie
        self.pays_traductions = constantes.pays_differentes_langues
        self.emojis_pays = constantes.emojis_pays
        self.liste_pays = list(constantes.granularite_max_pays)
        self.fonction_traduire = fct_traduire

        # Paramètres des recommandations
        parametres = constantes.parametres_application

        self.alpha = min(max(parametres.get("recommandations_alpha", 0.05), 0), 1)
        self.beta = min(max(parametres.get("recommandations_beta", 1 / 3), 0), 1)

        self.n_par_pays = 3
        self.recommandations_par_ligne = 3
        self.recommandations_par_pays = par_pays
        self.n_affiches = 4

        # État courant
        self.langue = "français"
        self.dict_voyages = {}
        self.df = None
        self.pays_affiches = []

        # Voyages sur lesquels porte le calcul en cours
        self.dict_voyages_calcul = None

        # Thread de calcul
        self.thread_temp = None
        self.worker_temp = None

        self._creer_interface()

    # 1.1 -- Création de l'interface -------------------------------------------

    def _creer_interface(self):
        """Crée le bouton, la zone de résultat et le sélecteur de taille."""

        # Le décor va jusqu'aux bords, pour être aligné avec le menu.
        layout_principal = QVBoxLayout(self)
        layout_principal.setContentsMargins(0, 0, 0, 0)

        # Bouton de lancement
        self.bouton_recommandations = BoutonRecommandation(
            fonction_traduction=self.fonction_traduire
        )
        self.bouton_recommandations.clicked.connect(self.calculer_prochaine_destination)
        layout_principal.addWidget(self.bouton_recommandations)

        # Zone des recommandations : le défilement et le décor de gare sont
        # centralisés dans ScrollAreaGare.
        self.scroll_area = ScrollAreaGare()
        self.corps_recommandations = self.scroll_area.corps
        layout_principal.addWidget(self.scroll_area)

        # Nombre de recommandations
        self.recommandations_nb = SpinBoxGare(minimum=5, maximum=100, pas=1)

        layout_nb = QHBoxLayout()
        layout_nb.addStretch()
        layout_nb.addWidget(self.recommandations_nb)

        layout_principal.addLayout(layout_nb)

    # 1.2 -- Calcul des recommandations ----------------------------------------

    def calculer_prochaine_destination(self):
        """Lance le calcul dans un thread et désactive le bouton pendant celui-ci."""

        # Le bouton est bloqué avant de vider la zone : vider_layout traite les
        # évènements en attente, dont un éventuel second clic.
        self.bouton_recommandations.setEnabled(False)
        self.df = None
        self.vider_recommandations()

        self.scroll_area.afficher_quai(attente=True)
        self.scroll_area.demarrer_train()

        self.dict_voyages_calcul = self.dict_voyages

        self.thread_temp = QThread()
        self.worker_temp = WorkerRecommandation(
            df_caracteristiques=self.df_caracteristiques,
            df_traits=self.df_traits,
            df_superficie=self.table_superficie,
            alpha=self.alpha,
            beta=self.beta,
            top_n=self.get_recommandations_nb(),
            par_pays=self.get_recommandations_par_pays(),
            dict_voyages=self.dict_voyages,
            n_par_pays=self.n_par_pays,
        )

        self.worker_temp.moveToThread(self.thread_temp)

        self.thread_temp.started.connect(self.worker_temp.calculer)

        self.worker_temp.finished.connect(self.on_calcul_fini)
        self.worker_temp.finished.connect(self.thread_temp.quit)
        self.worker_temp.finished.connect(self.worker_temp.deleteLater)

        self.thread_temp.finished.connect(self.thread_temp.deleteLater)

        self.thread_temp.start()

    def on_calcul_fini(self, df):
        """Affiche le résultat reçu et réactive le bouton de calcul."""

        # Un résultat devenu obsolète (changement de profil ou de voyages
        # pendant le calcul) est ignoré.
        obsolete = self.dict_voyages_calcul is not self.dict_voyages
        self.df = None if obsolete else df

        self.afficher_recommandation(animer=True)
        self.bouton_recommandations.setEnabled(True)

    # 1.3 -- Affichage ---------------------------------------------------------

    def afficher_recommandation(self, animer: bool = False):
        """Reconstruit l'affichage à partir du dernier résultat disponible.

        ``animer`` fait basculer les volets des tableaux : utile pour un nouveau
        résultat, superflu lors d'un simple changement de langue.
        """

        self.vider_recommandations()

        # Sans résultat, le quai de gare occupe toute la zone.
        resultats = self.df is not None and not self.df.empty
        self.scroll_area.afficher_quai(attente=not resultats)

        if not resultats:
            return

        self.scroll_area.verticalScrollBar().setValue(0)

        self.corps_recommandations.addWidget(
            TitreRecommandations(texte=self.fonction_traduire("titre_recommandations"))
        )
        self.corps_recommandations.addSpacing(4)

        if self.get_recommandations_par_pays():
            self._afficher_recommandations_par_pays(animer=animer)
        else:
            self._afficher_recommandations_simples()

        self.corps_recommandations.addStretch()

    def _traduire_pays(self, pays: str) -> str:
        """Renvoie le nom d'un pays dans la langue courante."""
        return traduire_pays(
            pays=pays, langue=self.langue, referentiel=self.pays_traductions
        )

    def _afficher_recommandations_par_pays(self, animer: bool):
        """Affiche une carte groupant les régions recommandées par pays."""

        for pays, df_pays in self.df.groupby("name_0", sort=False):

            carte = CarteRecommandationPays(
                pays_nom=self._traduire_pays(pays),
                emoji=self.emojis_pays.get(pays, ""),
                regions=df_pays["name_1"].tolist(),
                traits=df_pays["traits"].tolist(),
                fonction_traduction=self.fonction_traduire,
                fonction_dessin_icone=charger_icone_pays(pays),
                animer=animer,
            )

            self.corps_recommandations.addWidget(carte)

    def _afficher_recommandations_simples(self):
        """Affiche les recommandations dans une grille de cartes compactes."""

        # Une seule grille : la dernière ligne, même incomplète, reste alignée.
        n_colonnes = self.recommandations_par_ligne
        grille = QGridLayout()
        grille.setSpacing(10)

        for colonne in range(n_colonnes):
            grille.setColumnStretch(colonne, 1)

        for i, ligne in enumerate(self.df.itertuples(index=False)):

            carte = CarteRecommandationSimple(
                rang=i + 1,
                pays_nom=self._traduire_pays(ligne.name_0),
                emoji=self.emojis_pays.get(ligne.name_0, ""),
                region=str(ligne.name_1),
                traits=ligne.traits,
            )
            grille.addWidget(carte, i // n_colonnes, i % n_colonnes)

        self.corps_recommandations.addLayout(grille)

    # 1.4 -- Affiches du quai --------------------------------------------------

    def _choisir_affiches(self):
        """Tire au sort des pays illustrés et jamais visités pour les affiches."""

        visites = {
            pays
            for destinations in voyages_vers_destinations(self.dict_voyages).values()
            for pays in destinations
        }

        # Générateur indépendant : d'autres onglets fixent la graine globale.
        candidats = [p for p in self.liste_pays if p not in visites]
        random.Random().shuffle(candidats)

        self.pays_affiches = []

        for pays in candidats:
            if charger_icone_pays(pays) is not None:
                self.pays_affiches.append(pays)
            if len(self.pays_affiches) == self.n_affiches:
                break

    def _actualiser_affiches(self):
        """Accroche les affiches, avec le nom des pays dans la langue courante."""
        self.scroll_area.set_affiches(
            [
                (self._traduire_pays(pays), charger_icone_pays(pays))
                for pays in self.pays_affiches
            ]
        )

    def showEvent(self, event):
        """Prépare les affiches à la première ouverture de l'onglet."""
        super().showEvent(event)
        if not self.pays_affiches:
            self._choisir_affiches()
            self._actualiser_affiches()

    # 1.5 -- Paramètres --------------------------------------------------------

    def set_dicts_granu(self, dict_nv: dict):
        """Met à jour les destinations déjà sélectionnées.

        Les suggestions affichées sont retirées si les voyages ont changé :
        elles pourraient proposer une région qui vient d'être visitée.
        """

        if dict_nv == self.dict_voyages:
            return

        self.dict_voyages = dict_nv
        self.df = None

        # Pendant un calcul, on_calcul_fini se charge de l'affichage.
        if self.bouton_recommandations.isEnabled():
            self.afficher_recommandation()

    def set_style(self, style: int, teinte=None, nuances=None):
        """Accorde le décor au thème : quai de nuit pour le thème sombre."""
        self.scroll_area.set_nuit(style == 2)

    def set_langue(self, langue: str):
        """Met à jour les textes traduits et reconstruit l'affichage."""

        self.langue = langue

        self.bouton_recommandations.set_langue()

        self.recommandations_nb.setSuffix(
            self.fonction_traduire(
                "recommandations_nb",
                prefixe=" ",
            )
        )

        self._actualiser_affiches()

        # Pendant un calcul, on_calcul_fini se charge de l'affichage.
        if self.bouton_recommandations.isEnabled():
            self.afficher_recommandation()

    def get_recommandations_par_pays(self):
        """Indique si les résultats sont groupés par pays."""
        return self.recommandations_par_pays

    def get_recommandations_nb(self):
        """Renvoie le nombre maximal de recommandations demandées."""
        return self.recommandations_nb.value()

    def set_recommandations_nb(self, val: int):
        """Renseigne le nombre maximal de recommandations demandées."""
        self.recommandations_nb.setValue(val)

    # 1.6 -- Utilitaires -------------------------------------------------------

    def vider_recommandations(self):
        """Supprime les widgets et sous-layouts de la zone de résultats."""
        vider_layout(self.corps_recommandations)

    def initialiser_onglet(self, **kwargs):
        """Réinitialise l'onglet avec les paramètres de sauvegarde fournis."""

        self.set_recommandations_nb(kwargs.get("recommandations_nb", 20))

        # Les suggestions et les affiches du profil précédent sont oubliées.
        self.df = None
        self.pays_affiches = []

        if self.bouton_recommandations.isEnabled():
            self.afficher_recommandation()
