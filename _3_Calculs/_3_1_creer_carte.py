################################################################################
# Projet de cartes de voyage                                                   #
# _3_Calculs                                                                   #
# 3.1 – Création de la table des lieux visités                                 #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


import pandas as pd
import geopandas as gpd
import numpy as np
from shapely.geometry import LineString

from _0_Utilitaires._0_05_isid import isid


# 1 -- Fonctions de création de la table ---------------------------------------


## 1.1 -- Création de la table de visite pour un pays à une granularité donnée -


def creer_base_une_granularite(
    gdf,
    liste_destinations: dict,
    granularite: int = 1,
):
    """Crée la base pour une liste de pays à un niveau de granularité donnée.

    Args:
        gdf : la base geopandas du monde.
        liste_destinations : le dictionnaire des destinations à ce niveau de granularité.
        granularite : le niveau de granularité souhaité (entre 0 et 5).

    Returns:
        GeoDataFrame avec les colonnes ``Pays``, ``subdivision``, ``visite``,
        ``geometry`` et ``Granu``.
    """

    return (
        # Filtre sur les pays visités
        gdf.loc[gdf["name_0"].isin(liste_destinations.keys())]
        # Création de l'indicatrice des lieux visités
        .assign(
            # Indicatrice de visite
            visite=lambda x: x.apply(
                lambda row: row[f"name_{granularite}"]
                in liste_destinations.get(row["name_0"], []),
                axis=1,
            ),
            # Ajout de la granularité
            Pays=lambda x: x["name_0"],
            subdivision=lambda x: x[f"name_{granularite}"],
            Granu=granularite,
        )
        # Sélection des colonnes
        [["Pays", "subdivision", "visite", "geometry", "Granu"]]
    )


## 1.2 -- Création de la table de visite pour un pays --------------------------


def creer_base_double_granularite(
    df_donnee,
    df_obj,
    liste_destinations: dict,
    granularite_obj: int = 1,
    granularite_donnee: int = 1,
):
    """Construit la table des visites à la granularité cible.

    Les destinations dont la valeur est ``None`` sont ignorées. Si la
    granularité cible est au moins celle des données, la table est construite
    directement depuis ``df_donnee`` ; sinon, les paires pays/région visitées
    sont extraites puis appliquées à ``df_obj``.

    Args:
        df_donnee: GeoDataFrame source des visites.
        df_obj: GeoDataFrame de la granularité cible.
        liste_destinations: Dictionnaire associant chaque pays à ses subdivisions visitées.
        granularite_obj: Granularité de la table cible.
        granularite_donnee: Granularité de la table source.

    Returns:
        Une table avec les colonnes ``Pays``, ``subdivision``, ``visite``,
        ``geometry`` et ``Granu``.
    """

    # Suppression des pays sans régions assorties
    liste_destinations = {k: v for k, v in liste_destinations.items() if v is not None}

    # Renvoi de la granularité maximale possible si la souhaitée n'est pas disponible
    if granularite_obj >= granularite_donnee:
        return creer_base_une_granularite(
            gdf=df_donnee,
            granularite=granularite_donnee,
            liste_destinations=liste_destinations,
        )

    # Sélection des lieux visités
    resultat = df_donnee.loc[
        df_donnee.apply(
            lambda row: row["name_0"] in liste_destinations
            and row[f"name_{granularite_donnee}"] in liste_destinations[row["name_0"]],
            axis=1,
        )
    ]

    return creer_base_une_granularite(
        gdf=df_obj,
        granularite=granularite_obj,
        liste_destinations=pd.DataFrame(
            # Création des paires Pays/Région visités
            list(set(zip(resultat["name_0"], resultat[f"name_{granularite_obj}"]))),
            columns=["nom1", "nom2"],
        )
        # Mise sous la forme d'un dictionnaire
        .groupby("nom1")["nom2"].apply(list).to_dict(),
    )


## 1.3 -- Création du mode 'Amusant' -------------------------------------------


### Fonction unissant les territoires pour un niveau de granularité ------------


def agreger_lieux_constants_une_granu(
    liste_dfs: list, df_visite: pd.DataFrame, granularite: int = 1
):
    """Agrège les territoires dont le statut de visite est constant.

    Pour la granularité demandée, les niveaux plus grossiers sont parcourus.
    Les groupes dont toutes les subdivisions ont le même statut ``visite``
    sont regroupés ; les autres lignes sont conservées à leur granularité
    initiale.

    Args:
        liste_dfs: Liste des GeoDataFrames de référence, indexés par granularité.
        df_visite: Table des visites contenant notamment ``Pays``, ``subdivision``,
            ``visite`` et ``Granu``.
        granularite: Granularité de départ à agréger.

    Returns:
        Une table concaténant les territoires agrégés et les visites restantes.
    """

    if granularite == 0:
        return df_visite[df_visite["Granu"] == granularite]

    # Tests de cohérence
    assert (
        len(liste_dfs) > granularite
    ), "Tables non disponibles à la granularité souhaitée"
    assert granularite >= 0, "granularite doit être positive"

    # Récupération des tables
    df_visite = df_visite[df_visite["Granu"] == granularite][
        ["Pays", "subdivision", "visite"]
    ].copy()
    df_granu = liste_dfs[granularite].filter(regex="^name_").copy()
    cols_df_granu = [col for col in df_granu.columns if col.startswith("name_")]
    df_granu = df_granu[df_granu["name_0"].isin(set(df_visite["Pays"]))].assign(
        Pays=lambda x: x["name_0"], subdivision=lambda x: x[max(cols_df_granu)]
    )

    # Tests de granularité
    assert isid(df=df_visite, colonnes=["Pays", "subdivision"], blabla=0)
    assert isid(df=df_granu, colonnes=["Pays", "subdivision"], blabla=0)

    # Jointure
    df_visite = df_visite.merge(right=df_granu, how="left", on=["Pays", "subdivision"])

    # Tentatives d'agrégation
    # Les niveaux 0 à granularite - 1 sont traités successivement.
    for granu in range(granularite):

        # Indicatrice d'agrégation
        df_visite["joindre"] = (
            df_visite.groupby(cols_df_granu[: (granu + 1)])["visite"].transform(
                "nunique"
            )
            == 1
        )

        df_agregee = df_visite[df_visite["joindre"] == True][
            cols_df_granu[: (granu + 1)] + ["visite"]
        ].drop_duplicates()

        # Tests de granularité
        assert isid(df=df_agregee, colonnes=cols_df_granu[: (granu + 1)], blabla=0)
        assert isid(
            df=liste_dfs[granu], colonnes=cols_df_granu[: (granu + 1)], blabla=0
        )

        # Jointure
        df_agregee = df_agregee.merge(
            right=liste_dfs[granu], how="left", on=cols_df_granu[: (granu + 1)]
        ).assign(
            Pays=lambda x: x["name_0"],
            subdivision=lambda x: x[cols_df_granu[granu]],
            Granu=granu,
        )[
            ["Pays", "subdivision", "visite", "geometry", "Granu"]
        ]

        # Concaténation
        if granu == 0:
            df_resultat = df_agregee.copy()
        else:
            df_resultat = pd.concat([df_resultat, df_agregee], ignore_index=True)

        # Parties non agrégées à tester à une granularité plus fine
        df_visite = df_visite[df_visite["joindre"] == False].drop(
            columns=["joindre"], inplace=False
        )

    # Normalisation de df_visite
    if len(df_visite) > 0:
        df_visite = df_visite.assign(Granu=granularite)[
            ["Pays", "subdivision", "visite", "Granu"]
        ]

        # Tests de granularité
        assert isid(df=df_visite, colonnes=["Pays", "subdivision"], blabla=0)
        assert isid(
            df=liste_dfs[granularite],
            colonnes=["name_0", f"name_{granularite}"],
            blabla=0,
        )

        # Jointure
        df_visite = df_visite.merge(
            right=liste_dfs[granularite].assign(
                Pays=lambda x: x["name_0"],
                subdivision=lambda x: x[f"name_{granularite}"],
            )[["Pays", "subdivision", "geometry"]],
        )

        # Concaténation
        df_resultat = pd.concat([df_resultat, df_visite], ignore_index=True)

    # Renvoi
    return df_resultat


### Fonction générale d'union des territoires ----------------------------------


def agreger_lieux_constants(liste_dfs: list, df_visite: pd.DataFrame):
    """Agrège les visites pour chaque niveau de granularité.

    La granularité maximale est déduite de la colonne ``Granu``. Pour chaque
    niveau de zéro à cette valeur, la fonction délègue à
    ``agreger_lieux_constants_une_granu``, puis réinitialise l'index.

    Args:
        liste_dfs: Liste des GeoDataFrames de référence par granularité.
        df_visite: Table des visites à agréger.

    Returns:
        Une table concaténée avec un index réinitialisé.
    """

    granu_max = df_visite["Granu"].max()

    return pd.concat(
        [
            agreger_lieux_constants_une_granu(
                liste_dfs=liste_dfs, df_visite=df_visite, granularite=g
            )
            for g in range(granu_max + 1)
        ]
    ).reset_index(drop=True, inplace=False)


## 1.4 -- Création de la table complète des pays visités -----------------------


def cree_base_toutes_granularites(
    liste_dfs: list,
    liste_dicts: list,
    granularite_objectif: int = 1,
):
    """Construit une table combinée à partir des destinations par granularité.

    Args:
        liste_dfs: GeoDataFrames de référence indexés par granularité.
        liste_dicts: Dictionnaires de destinations ; les entrées qui ne sont
            pas des dictionnaires sont ignorées.
        granularite_objectif: Granularité cible. Si elle est négative, la
            granularité maximale renseignée est utilisée.

    Returns:
        DataFrame combinant les résultats de toutes les granularités spécifiées.
    """

    # Numéros et dictionnaires des granularités renseignées
    granu = [i + 1 for i, val in enumerate(liste_dicts) if isinstance(val, dict)]
    dicos = [val for val in liste_dicts if isinstance(val, dict)]
    # Test de cohérence
    assert len(granu) == len(dicos), "Problème."

    if granularite_objectif < 0:
        granularite_objectif = int(max(granu))

    for i in range(len(granu)):

        # Pays non détaillés
        clefs_none_i = [k for k, v in dicos[i].items() if v is None]

        # Calcul du dataframe de chaque granularité
        res_i = creer_base_double_granularite(
            df_donnee=liste_dfs[granu[i]],
            granularite_donnee=granu[i],
            liste_destinations=dicos[i],
            granularite_obj=granularite_objectif,
            df_obj=liste_dfs[granularite_objectif],
        )

        resultat, pays_reste = (
            (res_i, clefs_none_i)
            if i == 0
            else (
                pd.concat([resultat, res_i], ignore_index=True),
                pays_reste + clefs_none_i,
            )
        )

    if pays_reste:

        resultat = pd.concat(
            [
                # Table des pays détaillés
                resultat,
                # Table des pays non détaillés
                liste_dfs[0][liste_dfs[0]["name_0"].isin(pays_reste)].assign(
                    Pays=lambda x: x["name_0"] * 1,
                    Region=lambda x: x["name_0"] * 1,
                    Granu=0,
                    Visite=1,
                )[["Pays", "subdivision", "visite", "geometry", "Granu"]],
            ],
            ignore_index=True,
        )

    # Renvoi
    return resultat


## 1.5 -- Complétion de la carte du monde avec les pays non visités ------------


def ajouter_indicatrice_visite(gdf_monde, gdf_visite, granularite=1):
    r"""
    Cette fonction ajoute une indicatrice de visite à un GeoDataFrame mondial (`gdf_monde`) en fonction des informations
    sur les pays ou régions visitées dans un autre GeoDataFrame (`gdf_visite`). Les pays non visités sont marqués avec une
    valeur `False` dans la colonne "visite", tandis que les pays ou régions visités auront cette valeur définie sur `True`.
    Les pays et régions visités sont également concaténés avec ceux non visités pour produire un GeoDataFrame complet.

    Paramètres :
    – gdf_monde (GeoDataFrame) : Un GeoDataFrame contenant les informations mondiales, incluant des colonnes comme `name_0` pour les pays
      et `name_{granularite}` pour les régions (selon le niveau de granularité).
    – gdf_visite (GeoDataFrame) : Un GeoDataFrame contenant les informations des pays ou régions visités, avec une colonne "Pays" ou
      "subdivision" correspondante.
    – granularite (int, optionnel) : Le niveau de granularité pour la région (par défaut, 1 représente la région, mais cela peut être
      modifié pour les granularités supérieures). Par exemple, 0 représente les pays, et des valeurs plus grandes pour des
      niveaux plus fins (comme des départements ou des villes).

    Retourne :
    – (GeoDataFrame) : Un GeoDataFrame combiné avec une nouvelle colonne "visite", indiquant si chaque pays ou région a été visité.
    """

    # Concaténation des deux tables et renvoi
    return pd.concat(
        [
            # Table des pays visités
            gdf_visite,
            # Table des pays non visités
            (
                # Suppression des pays visités
                gdf_monde[gdf_monde["name_0"].isin(gdf_visite["Pays"]) == False].assign(
                    # Création de la région
                    subdivision=lambda x: x[f"name_{granularite}"]
                )
                # Renommage
                .rename(columns={"name_0": "Pays"})
                # Ajout de la granularité
                .assign(Granu=granularite)
                # Ajout de l'indicatrice de visite
                .assign(visite=False)
                # Sélection des colonnes
                [["Pays", "subdivision", "visite", "geometry", "Granu"]]
            ),
        ],
        ignore_index=True,
    )


## 1.6 -- Création de la table complète ----------------------------------------


def cree_gdf_depuis_dicts(
    liste_dfs: list,
    liste_dicts: list,
    granularite_visite=1,
    granularite_reste=1,
):
    r"""
    Cette fonction crée la table complète d'un individu aux granularités souhaitées.

    Paramètres :
    – liste_dfs : liste des GeoDataFrames.
    – liste_dicts: liste des lieux visités pour chaque niveau de granularité.
    – granularite_visite (int, optionnel) : Le niveau de granularité des pays visités.
    – granularite_reste (int, optionnel) : Le niveau de granularité des pays non visités.
    """

    # Création de la table à la granularité souhaité
    df_temp = cree_base_toutes_granularites(
        liste_dfs=liste_dfs,
        liste_dicts=liste_dicts,
        granularite_objectif=granularite_visite,
    )

    # Agréagtion des lieux constantes (si souhaité)
    if granularite_visite == -1:
        df_temp = agreger_lieux_constants(
            liste_dfs=liste_dfs,
            df_visite=df_temp,
        )

    # Ajout du reste du monde
    df_temp = ajouter_indicatrice_visite(
        gdf_monde=liste_dfs[granularite_reste],
        gdf_visite=df_temp,
        granularite=granularite_reste,
    )

    # Renvoi
    return df_temp


# 2 -- Fonction de création de la table des parallèles notables ----------------


def creer_paralleles_notables(crs_obj, n_points=2000):
    """
    Crée les lignes :
    - Équateur
    - Tropiques
    - Cercles polaires

    puis les reprojette dans le CRS cible.

    Parameters
    ----------
    crs_obj : str | pyproj.CRS
        Projection finale de la carte.

    n_points : int
        Nombre de points utilisés pour construire les lignes.

    Returns
    -------
    GeoDataFrame
    """

    # Parallèles à produire
    paralleles = [
        ("Équateur", 0.0, "equateur"),
        ("Tropique du Cancer", 23.4366, "tropique"),
        ("Tropique du Capricorne", -23.4366, "tropique"),
        ("Cercle polaire arctique", 66.5634, "polaire"),
        ("Cercle polaire antarctique", -66.5634, "polaire"),
    ]

    longitudes = np.linspace(-180, 180, n_points)

    geometries = []
    noms = []
    types = []

    # Ajout des données de chaque parallèle
    for nom, latitude, type_parallele in paralleles:

        geometries.append(LineString([(lon, latitude) for lon in longitudes]))
        noms.append(nom)
        types.append(type_parallele)

    # Mise au format GeoDataFrame
    gdf = gpd.GeoDataFrame(
        {
            "nom": noms,
            "type": types,
        },
        geometry=geometries,
        crs="EPSG:4326",
    )

    # Renvoi
    return gdf.to_crs(crs_obj)
