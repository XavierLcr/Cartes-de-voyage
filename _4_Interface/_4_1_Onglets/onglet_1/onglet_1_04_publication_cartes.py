################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_1_Onglets/onglet_1                                           #
# Onglet 1.4 – Création des cartes                                             #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


import importlib
from PyQt6.QtCore import pyqtSignal, QObject

from _0_Utilitaires._0_19_lieux_de_vie import garder_voyages
from _3_Calculs._3_3_envoyer_email import solution_echec_email
from _3_Calculs._3_4_creer_toutes_les_cartes import (
    creer_multiples_cartes,
    lister_cartes_a_publier,
)
from _3_Calculs._3_6_coloriage import COLORIAGES
from _0_Utilitaires._0_01_fonctions_generales import (
    charger_gdfs,
    ouvrir_fichier,
    voyages_vers_destinations_une_granu,
)
from _0_Utilitaires._0_07_voyages import (
    creer_liste_destinations,
    separer_voyages,
    trier_voyages,
)
from _0_Utilitaires._0_23_journal import journal


# 1 -- Classe de suivi de l'avancement de la publication des cartes ------------


class TrackerPays(QObject):
    """Annonce le pays dont la carte est en cours de création."""

    tracker_pays_en_cours = pyqtSignal(str)

    def notify(self, libelle_pays: str):
        self.tracker_pays_en_cours.emit(libelle_pays)


# 2 -- Classe de création des cartes -------------------------------------------


class CreerCartes(QObject):
    """
    Création des cartes d'un profil.

    L'instance est légère et donne aussitôt la liste des cartes à créer
    (`liste_cartes`). Tout le travail long, y compris la lecture des tables
    géographiques, se fait dans `run`.
    """

    # Cartes non envoyées par e-mail, et clef de la phrase qui aide à y remédier
    finished = pyqtSignal(dict)
    tracker_signal = pyqtSignal(str)

    def __init__(self, params, constantes):

        super().__init__()

        # Récupération des paramètres
        self.parametres = params.copy()
        self.constantes = constantes

        # Les cartes montrent où l'on est allé, pas les voyages à venir
        self.parametres["dictionnaire_voyages"], _ = separer_voyages(
            params.get("dictionnaire_voyages") or {}
        )

        # Liste des cartes à publier
        self.liste_cartes = lister_cartes_a_publier(
            regroupements_pays_ref=constantes.liste_pays_groupes,
            continents_ref=constantes.liste_regions_monde,
            traductions_ref=constantes.pays_differentes_langues,
            langue=self.parametres["langue"],
            pays=self.parametres["cartes_des_pays"],
            monde=self.parametres["carte_du_monde"],
            continents=self.recuperer_continents(),
            voyages=self.parametres.get("dictionnaire_voyages", {}),
            sortir_cartes_granu_inf=self.parametres.get(
                "sortir_cartes_granu_inf", False
            ),
            granularite_objectif=self.recuperer_granularite_visite(
                clef=self.parametres["granularite"]
            ),
            perimetre_geo=self.recuperer_pays(),
        )

        # Drapeaux, dessins ou nombre de visites, à la place d'une liste de teintes
        couleur = self.parametres.get("couleur")
        self.coloriage = couleur if couleur in COLORIAGES else None

        if self.coloriage is not None:
            self.parametres["couleur"] = "Multicolore"

    def recuperer_granularite_visite(self, clef: str):
        return -1 if clef not in [0, 1, 2] else clef

    def recuperer_continents(self):
        """Régions du monde dont la carte est demandée, avec leurs pays."""

        dict_bouton_continent = {
            "afrique": ["Africa"],
            "amerique": ["South America", "North America"],
            "asie": ["Asia"],
            "europe": ["Europe"],
            "moyen_orient": ["Middle East"],
        }

        # Ajout des continents souhaités
        liste_regions_temp = {
            region: self.constantes.liste_regions_monde[region]
            for cle_param, regions in dict_bouton_continent.items()
            if self.parametres.get(cle_param, False)
            for region in regions
        }

        # Ajout des régions complémentaires (si souhaité)
        if self.parametres.get("autres_regions", False):

            liste_regions_temp.update(
                {
                    k: v
                    for k, v in self.constantes.liste_regions_monde.items()
                    if k
                    not in [
                        region
                        for regions in dict_bouton_continent.values()
                        for region in regions
                    ]
                }
            )

        # Renvoi
        return liste_regions_temp

    def recuperer_pays(self):
        """Pays dont la carte détaillée est demandée, ou None."""

        index_temp = self.parametres.get("cartes_pays_detail", 0)

        dict_temp = {
            2: ["Africa"],
            3: ["South America", "North America"],
            4: ["Asia"],
            5: ["Europe"],
            6: ["Middle East"],
            7: ["Oceania"],
            8: ["Antarctica"],
        }

        cont_temp = dict_temp.get(index_temp, None)

        if cont_temp is not None:
            res_temp = []
            for cont in cont_temp:
                res_temp = res_temp + self.constantes.liste_regions_monde.get(cont, [])
            return res_temp
        elif index_temp == 1:

            voyages_temp = self.parametres.get("dictionnaire_voyages", {}).copy()
            if voyages_temp is None:
                return None

            # Un emménagement n'est pas un voyage.
            voyages_temp = garder_voyages(voyages_temp) or voyages_temp

            voyages_tries = trier_voyages(voyages_temp, tri="date", date_max=False)
            voyage_ref = voyages_temp.get(voyages_tries[-1], {})
            return (
                voyage_ref.get("granu_1", {}).keys()
                | voyage_ref.get("granu_2", {}).keys()
            )

        return None

    def charger_tables(self, avec_departements: bool):
        """
        Lit les tables géographiques : une par granularité, puis les lacs.

        La table des départements, la plus lourde, n'est lue que si elle sert.
        """

        direction = self.constantes.direction_donnees_geographiques

        liste_dfs = charger_gdfs(
            direction_base=direction,
            max_niveau=max(
                1,
                2 if avec_departements else 0,
                self.recuperer_granularite_visite(clef=self.parametres["granularite"]),
                self.parametres["granularite_fond"],
            ),
        )
        if liste_dfs is None:
            raise FileNotFoundError(f"Tables géographiques absentes de {direction}")

        gdf_eau = ouvrir_fichier(
            direction_fichier=direction,
            nom_fichier="carte_monde_lacs.pkl",
            defaut=None,
            afficher_erreur="Lacs introuvables.",
        )

        return liste_dfs, gdf_eau

    def run(self):
        """Crée les cartes, les envoie si demandé, et signale la fin du travail."""

        # Ajustement des variables
        dict_regions = voyages_vers_destinations_une_granu(
            dict_voyages=self.parametres.get("dictionnaire_voyages", {}), clef="granu_1"
        )
        dict_deps = voyages_vers_destinations_une_granu(
            dict_voyages=self.parametres.get("dictionnaire_voyages", {}), clef="granu_2"
        )

        # Gestion de l'e-mail
        if not self.parametres.get("adresse_email") or not self.parametres.get(
            "envoi_email"
        ):
            self.parametres["adresse_email"] = None

        liste_dfs, gdf_eau = self.charger_tables(avec_departements=bool(dict_deps))

        # --- Partie calcul cartes ---
        tracker = TrackerPays()
        tracker.tracker_pays_en_cours.connect(self.tracker_signal.emit)

        cartes_non_envoyees = creer_multiples_cartes(
            # Données de création de la table
            liste_dfs=liste_dfs,
            gdf_eau=gdf_eau,
            liste_dicts=creer_liste_destinations(
                dict_regions=dict_regions, dict_dep=dict_deps
            ),
            # Granularités
            granularite_visite=self.recuperer_granularite_visite(
                clef=self.parametres["granularite"]
            ),
            granularite_reste=self.parametres["granularite_fond"],
            # Cartes à sortir
            dict_cartes=self.liste_cartes,
            # Format et taille
            qualite=self.parametres["qualite"],
            format=self.parametres["format"],
            # Informations liées à l'utilisateur
            individu_nom=self.parametres["nom"],
            adresse_email=self.parametres.get("adresse_email"),
            direction_dossier=self.parametres["dossier_stockage"],
            ouvrir_dossier_stockage=self.parametres["ouvrir_dossier_stockage"],
            limite_n_cartes=self.parametres["limite_n_cartes"],
            # Choix esthétiques de la carte
            theme=self.constantes.liste_ambiances[
                self.parametres.get("theme", "Pastel")
            ],
            teinte=self.constantes.liste_couleurs[
                self.parametres.get("couleur", "Multicolore")
            ],
            couleur_fond=self.constantes.dictionnaire_arriere_plans[
                self.parametres.get("couleur_fond_carte", "Blanc")
            ],
            couleur_non_visites="#DFDFDF",
            couleur_pays_contours="#EBEBEB",
            couleur_lacs="#CDEAF7",
            # Inclure le nom
            afficher_nom_lieu=self.parametres.get("labelliser_territoires", False),
            # Tracker
            tracker=tracker,
            langue=self.parametres.get("langue", "defaut"),
            dict_trad_pays=self.constantes.pays_differentes_langues,
            # Drapeaux, dessins et nombre de visites
            chemin_drapeaux=self.constantes.direction_donnees_drapeaux,
            coloriage=self.coloriage,
            voyages=self.parametres.get("dictionnaire_voyages", {}),
            regions_monde=self.constantes.liste_regions_monde,
            titre_legende=self.constantes.parametres_traduits.get(
                "teintes_couleurs", {}
            )
            .get(self.parametres.get("langue"), {})
            .get(self.coloriage, ""),
        )

        self.finished.emit(
            {
                nom: solution_echec_email(erreur)
                for nom, erreur in cartes_non_envoyees.items()
            }
        )


# 3 -- Processus ---------------------------------------------------------------


def solution_echec_creation(erreur: Exception) -> str | None:
    """Renvoie la clef de la phrase qui aide à résoudre l'échec, s'il y en a une."""

    if isinstance(erreur, MemoryError):
        return "erreur_memoire"

    # Avec un numéro, l'erreur vient de Windows : disque plein, dossier protégé...
    if isinstance(erreur, OSError) and erreur.errno is not None:
        return "erreur_dossier"

    return None


def executer_creation_cartes(
    nom_module_constantes,
    file_parametres,
    file_messages,
):
    """
    Exécute CreerCartes dans un processus Python indépendant.

    Les paramètres sont lus dans `file_parametres`. Les signaux PyQt restent
    internes au processus et sont convertis en petits messages transmis à
    l'interface principale.
    """

    constantes = importlib.import_module(nom_module_constantes)

    try:

        creation_cartes = CreerCartes(
            params=file_parametres.get(),
            constantes=constantes,
        )

        # Début de la création d'une carte
        creation_cartes.tracker_signal.connect(
            lambda nom_pays: file_messages.put(
                (
                    "progression",
                    nom_pays,
                )
            )
        )

        # Fin
        creation_cartes.finished.connect(
            lambda cartes_non_envoyees: file_messages.put(
                (
                    "finished",
                    cartes_non_envoyees,
                )
            )
        )

        creation_cartes.run()

    except Exception as erreur:

        journal.exception("Création des cartes impossible")
        file_messages.put(
            (
                "erreur",
                solution_echec_creation(erreur),
            )
        )
