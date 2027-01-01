################################################################################
# Projet de cartes de voyage                                                   #
# _3_Calculs/                                                                  #
# 3.4 – Création de la base de données et de la production des graphiques      #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


import gc
import os

import pandas as pd
from _3_Calculs._3_1_creer_carte import cree_gdf_depuis_dicts
from _3_Calculs import _3_2_creer_graphique
from _0_Utilitaires._0_1_fonctions_utiles_gen import (
    ouvrir_dossier,
    reordonner_dict,
    voyages_vers_destinations_une_granu,
)
from _0_Utilitaires._0_06_fonctions_utiles_traductions import traduire_pays
from _3_Calculs._3_6_coloriage import (
    CONTINENT_INCONNU,
    DESSINS,
    DRAPEAUX,
    VISITES,
    compter_visites,
    continents_des_pays,
    regions_des_departements,
)
from _0_Utilitaires._0_23_journal import journal


# 1 -- Fonction de création d'un dictionnaire des cartes à sortir --------------


def lister_cartes_a_publier(
    regroupements_pays_ref: dict,
    continents_ref: dict,
    traductions_ref: dict,
    langue: str,
    pays: bool,
    monde: bool,
    continents: list | None,
    voyages: dict,
    sortir_cartes_granu_inf: bool,
    granularite_objectif: int,
    perimetre_geo: str | list | set | None = None,
):
    """Sélectionne les cartes à produire à partir des destinations visitées.

    Les destinations des granularités 1 et 2 sont combinées, puis éventuellement
    restreintes à ``perimetre_geo``. Le résultat associe le nom traduit de chaque
    carte à la liste de ses pays ; la carte du monde est associée à ``None``.

    Args:
        regroupements_pays_ref (dict): Regroupements de pays et leurs catégories.
        continents_ref (dict): Pays appartenant à chaque continent.
        traductions_ref (dict): Référentiel des traductions des noms.
        langue (str): Langue des noms de cartes.
        pays (bool): Indique si les cartes de pays ou de regroupements sont ajoutées.
        monde (bool): Indique si la carte du monde doit être ajoutée.
        continents (list | None): Continents à ajouter, ou None pour les exclure.
        voyages (dict): Voyages permettant de déterminer les destinations visitées.
        sortir_cartes_granu_inf (bool): Autorise les cartes d’une granularité inférieure.
        granularite_objectif (int): Granularité cible des cartes.
        perimetre_geo (str | list | set | None): Périmètre optionnel limitant les destinations.

    Returns:
        dict: Cartes à produire, ou un dictionnaire vide si aucune destination
            ne correspond.
    """

    # Pays visités
    pays_visites_regions = set(
        voyages_vers_destinations_une_granu(dict_voyages=voyages, clef="granu_1")
    )
    pays_visites_departements = set(
        voyages_vers_destinations_une_granu(dict_voyages=voyages, clef="granu_2")
    )

    if perimetre_geo is not None:

        # Normalisation
        if isinstance(perimetre_geo, str):
            perimetre_geo = [perimetre_geo]
        perimetre_geo = set(perimetre_geo)

        # Intersection
        pays_visites_regions = pays_visites_regions & perimetre_geo
        pays_visites_departements = pays_visites_departements & perimetre_geo

    # Union des destinations visitées aux deux granularités.
    pays_visites = pays_visites_regions | pays_visites_departements

    # Renvoi vide si aucun pays
    if not pays_visites:
        return {}

    # Initialisation du résultat
    dict_temp = {}

    # Ajout de la carte du monde ; None indique l’absence de filtre pays.
    if monde:
        dict_temp[
            traduire_pays(referentiel=traductions_ref, pays="World Map", langue=langue)
        ] = None

    # Ajout des continents (si souhaité)
    if continents:

        dict_cont = {}
        for cont, cont_pays in continents_ref.items():

            # Nom traduit du continent
            nom_temp = traduire_pays(
                referentiel=traductions_ref, pays=cont, langue=langue
            )

            # Continent souhaité
            if cont in continents:

                # Au moins un pays visité appartient au continent.
                if not pays_visites.isdisjoint(cont_pays):

                    # Pays à la bonne granularité
                    if (
                        sortir_cartes_granu_inf
                        or granularite_objectif <= 1
                        or not pays_visites_departements.isdisjoint(cont_pays)
                    ):

                        dict_cont[nom_temp] = cont_pays

        dict_temp = dict_temp | reordonner_dict(dictionnaire=dict_cont, clefs=None)

    # Ajout des pays ou regroupements de pays (si souhaité)
    # Sans cartes de granularité inférieure, utilise les destinations de niveau 2.
    if granularite_objectif >= 2 and sortir_cartes_granu_inf == False:
        pays_visites = pays_visites_departements.copy()

    if pays and pays_visites:

        dict_pays = {}
        for pays_temp in pays_visites:

            inclus = False

            # Le pays est présent dans un regroupement
            for val in regroupements_pays_ref.values():

                pays_regroup = val.get("liste")
                nom_regroup = traduire_pays(
                    referentiel=traductions_ref,
                    pays=val.get("categorie"),
                    langue=langue,
                )

                # Pays/Regroupement de pays visité
                if pays_temp in pays_regroup:
                    dict_pays[nom_regroup] = pays_regroup
                    inclus = True
                    continue

            # Le pays est isolé
            if not inclus:
                nom_pays = traduire_pays(
                    referentiel=traductions_ref,
                    pays=pays_temp,
                    langue=langue,
                )
                dict_pays[nom_pays] = [pays_temp]

        dict_temp = dict_temp | reordonner_dict(dictionnaire=dict_pays, clefs=None)

    # Renvoi
    return dict_temp


# 2 -- Fonction créant une carte -----------------------------------------------


def creer_une_carte(
    gdf: pd.DataFrame,
    gdf_0: pd.DataFrame | None,
    gdf_1: pd.DataFrame | None,
    gdf_eau: pd.DataFrame | None,
    direction_dossier: str,
    **kwargs,
):
    """Crée une carte image à partir des données géographiques.

    Si ``carte_liste_pays`` est fourni, les données principales et régionales
    sont restreintes aux pays demandés. Le nom du fichier combine ``carte_nom``,
    le préfixe facultatif ``individu_nom`` et l’extension ``format``.

    Args:
        gdf (pd.DataFrame): Données géographiques principales.
        gdf_0 (pd.DataFrame | None): Données du monde, ou None.
        gdf_1 (pd.DataFrame | None): Données des régions, ou None.
        gdf_eau (pd.DataFrame | None): Données des plans d’eau, ou None.
        direction_dossier (str): Dossier de destination de l’image.
        **kwargs: Options de nommage, de style, d’affichage et
            d’envoi transmises à la création graphique.

    Returns:
        Exception | None: Erreur rencontrée lors de l’envoi par e-mail.
    """

    # Périmètre de la carte
    carte_nom = kwargs.get("carte_nom", None)
    carte_liste_pays = kwargs.get("carte_liste_pays")

    # Préférences techniques de l'individu
    individu_nom = kwargs.get("individu_nom", "")
    format = kwargs.get("format", "png")
    qualite = kwargs.get("qualite", 200)
    monde = kwargs.get("monde", False)
    limite_n_cartes = kwargs.get(
        "limite_n_cartes",
        10,
    )

    # Affichage des noms des lieux
    afficher_nom_lieu = kwargs.get(
        "afficher_nom_lieu",
        False,
    )
    langue = kwargs.get("langue", None)
    dict_trad_pays = kwargs.get("dict_trad_pays", {})

    # Style de la carte
    theme = kwargs.get(
        "theme",
        {
            "min_luminosite": 0.8,
            "max_luminosite": 0.95,
            "min_saturation": 0.2,
            "max_saturation": 0.4,
        },
    )
    teinte = kwargs.get("teinte", None)
    chemin_drapeaux = kwargs.get("chemin_drapeaux", "")
    coloriage = kwargs.get("coloriage", None)
    titre_legende = kwargs.get("titre_legende", "")
    couleur_non_visites = kwargs.get(
        "couleur_non_visites",
        "#ECEBED",
    )
    couleur_pays_contours = kwargs.get(
        "couleur_pays_contours",
        "#F9F9FA",
    )
    couleur_fond = kwargs.get(
        "couleur_fond",
        "#FFFFFF",
    )
    couleur_lacs = kwargs.get(
        "couleur_lacs",
        "#CEE3F5",
    )

    # Envoi des cartes
    adresse_email = kwargs.get(
        "adresse_email",
        None,
    )

    # Restreint les données aux pays demandés avant le tracé.
    if carte_liste_pays:
        gdf = gdf[gdf["Pays"].isin(carte_liste_pays)]
        gdf_1 = gdf_1[gdf_1["name_0"].isin(carte_liste_pays)]

    # Création du nom de la carte, avec « Temp » comme nom de secours.
    if not carte_nom:
        carte_nom = "Temp"

    if individu_nom:
        carte_nom = f"{individu_nom} – {carte_nom}"

    carte_nom = f"{carte_nom}.{format}"

    # Création du graphique
    return _3_2_creer_graphique.creer_image_carte(
        gdf=gdf,
        gdf_monde=gdf_0,
        gdf_regions=gdf_1,
        gdf_eau=gdf_eau,
        theme=theme,
        teintes_autorisees=teinte,
        couleur_non_visites=couleur_non_visites,
        couleur_pays_contours=couleur_pays_contours,
        couleur_de_fond=couleur_fond,
        couleur_lacs=couleur_lacs,
        chemin_impression=direction_dossier,
        nom=carte_nom,
        qualite=qualite,
        blabla=False,
        limite_n_cartes=limite_n_cartes,
        afficher_nom_lieu=afficher_nom_lieu,
        marge_carte=0.03,
        monde=monde,
        adresse_email=adresse_email,
        langue=langue,
        dict_trad_pays=dict_trad_pays,
        chemin_drapeaux=chemin_drapeaux,
        coloriage=coloriage,
        titre_legende=titre_legende,
    )


# 3 -- Fonction créant un ensemble de graphiques -------------------------------


def creer_multiples_cartes(
    liste_dfs: list,
    liste_dicts: list,
    gdf_eau: pd.DataFrame | None,
    granularite_visite: int,
    granularite_reste: int,
    dict_cartes: dict,
    direction_dossier,
    voyages: dict | None = None,
    regions_monde: dict | None = None,
    **kwargs,
):
    """Crée successivement les cartes décrites dans ``dict_cartes``.

    La table des visites est construite une seule fois, puis ``creer_une_carte``
    est appelée pour chaque entrée. Le dictionnaire associe un nom de carte à
    sa liste de pays ; ``None`` désigne la carte du monde.

    Args:
        liste_dfs (list): Données géographiques utilisées pour les cartes.
        liste_dicts (list): Dictionnaires sources des visites.
        gdf_eau (pd.DataFrame | None): Données des plans d’eau, ou None.
        granularite_visite (int): Granularité des destinations visitées.
        granularite_reste (int): Granularité du reste des données.
        dict_cartes (dict): Cartes à produire et leurs listes de pays.
        direction_dossier: Dossier racine de destination.
        voyages (dict | None): Voyages, pour colorier selon le nombre de visites.
        regions_monde (dict | None): Pays de chaque continent, pour ce même coloriage.
        **kwargs: Options transmises à ``creer_une_carte``. Les options
            ``tracker`` (avec une méthode ``notify``) et
            ``ouvrir_dossier_stockage`` pilotent respectivement les notifications
            et l’ouverture du dossier de résultats.

    Returns:
        dict: Cartes créées mais non envoyées par e-mail, avec l'exception.
    """

    # Table des visites
    df_temp = cree_gdf_depuis_dicts(
        liste_dfs=liste_dfs,
        liste_dicts=liste_dicts,
        granularite_visite=granularite_visite,
        granularite_reste=granularite_reste,
    )

    # Région de chaque département visité, qui partage son drapeau ou son dessin
    if kwargs.get("coloriage") in (DRAPEAUX, DESSINS):
        detail = df_temp["Granu"] == 2
        regions = regions_des_departements(
            pays=set(df_temp.loc[detail & df_temp["visite"].astype(bool), "Pays"]),
            departements=liste_dfs[-1],
        )
        df_temp["region"] = [
            regions.get((pays, lieu), "") if est_detaille else ""
            for pays, lieu, est_detaille in zip(
                df_temp["Pays"], df_temp["subdivision"], detail
            )
        ]

    # Nombre de visites de chaque territoire, et continent qui donne sa couleur
    if kwargs.get("coloriage") == VISITES:
        compteur = compter_visites(voyages=voyages or {}, departements=liste_dfs[-1])
        continents = continents_des_pays(regions_monde)
        df_temp["continent"] = [
            continents.get(pays, CONTINENT_INCONNU) for pays in df_temp["Pays"]
        ]
        df_temp["visites"] = [
            compteur[clef]
            for clef in zip(df_temp["Pays"], df_temp["Granu"], df_temp["subdivision"])
        ]

    # Récupération des arguments
    tracker = kwargs.get("tracker", None)
    ouvrir_dossier_stockage = kwargs.get("ouvrir_dossier_stockage", False)

    cartes_non_envoyees = {}

    # Itération sur les cartes à publier, dans l’ordre du dictionnaire.
    for nom, liste_pays in dict_cartes.items():

        # Signale la carte en cours de production.
        if tracker:
            tracker.notify(f"{nom}")

        erreur_email = creer_une_carte(
            gdf=df_temp,
            gdf_0=liste_dfs[0],
            gdf_1=liste_dfs[1],
            gdf_eau=gdf_eau,
            # La carte du monde reste à la racine ; les autres ont leur sous-dossier.
            direction_dossier=(
                direction_dossier
                if liste_pays is None
                else os.path.join(direction_dossier, nom)
            ),
            carte_nom=nom,
            carte_liste_pays=liste_pays,
            monde=liste_pays is None,
            **kwargs,
        )
        if erreur_email is not None:
            cartes_non_envoyees[nom] = erreur_email

        # Force le ramasse-miettes après chaque carte.
        gc.collect()

    # Ouverture du dossier des résultats
    if ouvrir_dossier_stockage:
        try:
            ouvrir_dossier(chemin=direction_dossier)
        except OSError:
            # Les cartes, elles, sont bien créées
            journal.exception("Dossier de stockage impossible à ouvrir")

    return cartes_non_envoyees
