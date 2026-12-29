################################################################################
# Projet de cartes de voyage                                                   #
# _2_Préparation/_2_1_nettoyage_et_considation                                 #
# 2.1.5 – Table à la granularité continent                                     #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


import os, sys

sys.path.append(os.getcwd())

from constantes import (
    direction_donnees_geographiques,
    liste_regions_monde,
)
from _0_Utilitaires._0_1_fonctions_utiles_gen import ouvrir_fichier, exporter_fichier
from _0_Utilitaires._0_05_isid import isid
from _0_Utilitaires._0_07_fonctions_voyages import table_pays_visites

# 1 -- Import des données ------------------------------------------------------


gdf = ouvrir_fichier(
    direction_fichier=direction_donnees_geographiques,
    nom_fichier="carte_monde_niveau_0.pkl",
    defaut=None,
).reset_index(drop=True)

# Suppression de la Mer Caspienne
gdf = gdf[gdf["name_0"] != "Caspian Sea"]


# 2 -- Ajout du continent ------------------------------------------------------


df_continents = table_pays_visites(
    dict_granu={"granu_1": {p: "" for p in gdf["name_0"].unique()}},
    continents=liste_regions_monde,
    palette={},
)[["continent", "pays"]]


# 3 -- Jointure ----------------------------------------------------------------


# Tests de granularité
assert isid(df=gdf, colonnes="name_0", blabla=0)
assert isid(df=df_continents, colonnes="pays", blabla=0)

# Jointure
gdf = gdf.merge(
    right=df_continents, left_on="name_0", right_on="pays", how="outer"
).reset_index(drop=True, inplace=False)

# Tests de réussite
assert (gdf["name_0"] == gdf["pays"]).all()
assert not (gdf["name_0"].isna()).any()
assert not (gdf["pays"].isna()).any()
assert not (gdf["continent"].isna()).any()

# Suppression des pays
gdf.drop(columns=["pays", "name_0"], inplace=True)


# 4 -- Conservation des frontières de continents uniquement --------------------


gdf = gdf[["continent", "geometry"]].dissolve(by="continent").reset_index()


# 5 -- Export ------------------------------------------------------------------


# Test de granularite
assert isid(df=gdf, colonnes="continent", blabla=0)

# Export
exporter_fichier(
    objet=gdf,
    direction_fichier=direction_donnees_geographiques,
    nom_fichier="carte_monde_continents.pkl",
)
