################################################################################
# Projet de cartes de voyage                                                   #
# _2_Préparation/_2_1_nettoyage_et_consolidation/_2_1_5_table_caracteristiques #
# 2.1.5.8 – Traits lisibles des régions, pour les icônes de l'onglet 4.3       #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


import numpy as np
import pandas as pd

from constantes import (
    direction_donnees_application,
    direction_donnees_intermediaires,
)
from _0_Utilitaires._0_01_fonctions_generales import ouvrir_fichier, exporter_fichier
from _0_Utilitaires._0_05_isid import isid


# 1 -- Import des données ------------------------------------------------------


df_milieux, df_gdl_reg, df_gdl_nat = (
    ouvrir_fichier(
        direction_fichier=direction_donnees_intermediaires,
        nom_fichier=nom,
        defaut=None,
    )
    for nom in ("relief_et_climat.pkl", "gdl_regionale.pkl", "gdl_nationale.pkl")
)

# Cuisines et langues des pays et de leurs régions, écrites à la main
traits_des_pays = ouvrir_fichier(
    direction_fichier=direction_donnees_application,
    nom_fichier="traits_des_pays.yaml",
    defaut={},
)


# 2 -- Traits ------------------------------------------------------------------


df_traits = df_milieux[["name_0", "name_1"]].copy()


## 2.1 -- Climat ---------------------------------------------------------------


def nommer_climat(temperature: pd.Series, pluie: pd.Series) -> pd.Series:
    """
    Nomme un climat d'après ses moyennes : °C sur l'année et mm de pluie par an.

    Le premier cas vérifié l'emporte. Sans donnée, le climat est None.
    """

    cas = (
        (temperature.isna() | pluie.isna(), None),
        (temperature < 3, "grand froid"),
        ((pluie < 250) & (temperature > 8), "désert"),
        (temperature < 9, "frais"),
        (temperature < 14.2, "tempéré"),
        (temperature < 20, "doux"),
        (pluie < 1_200, "savane"),
    )
    climats = np.select(
        [condition for condition, _ in cas],
        [np.array(nom, dtype=object) for _, nom in cas],
        default=np.array("tropical", dtype=object),
    )
    return pd.Series(climats, dtype=object)


df_traits["climat"] = nommer_climat(df_milieux["temperature"], df_milieux["pluie"])


## 2.2 -- Cuisines et langues --------------------------------------------------


def lister_valeurs(theme: str, pays: str, region: str) -> tuple:
    """Cuisines ou langues d'une région, à défaut celles de son pays."""

    traits = traits_des_pays.get(pays, {})
    for valeurs, regions in traits.get(f"{theme}_regionales", {}).items():
        if region in regions:
            return tuple(valeurs.split(", "))
    return tuple(traits.get(theme, ()))


for theme in ("cuisines", "langues"):
    df_traits[theme] = [
        lister_valeurs(theme, pays, region)
        for pays, region in zip(df_traits["name_0"], df_traits["name_1"])
    ]


## 2.3 -- Mer, montagne et meilleure saison ------------------------------------


for nom in ("mer", "montagne", "saison"):
    df_traits[nom] = df_milieux[nom].to_numpy()


## 2.4 -- Richesse -------------------------------------------------------------


# Tests de granularité
assert isid(df=df_gdl_reg, colonnes=["name_0", "name_1"], blabla=1)
assert isid(df=df_gdl_nat, colonnes="name_0", blabla=1)

idh = (
    df_traits[["name_0", "name_1"]]
    .merge(df_gdl_reg[["name_0", "name_1", "IDH"]], on=["name_0", "name_1"], how="left")
    .merge(
        df_gdl_nat[["name_0", "IDH"]], on="name_0", how="left", suffixes=("", "_nat")
    )
)
idh = idh["IDH"].fillna(idh["IDH_nat"])

# De 1 à 4, selon les paliers de l'ONU, et 0 quand l'IDH est inconnu
df_traits["richesse"] = (
    pd.cut(idh, bins=[0, 0.55, 0.7, 0.8, 1], labels=False, right=False)
    .add(1)
    .fillna(0)
    .astype(int)
)


# 3 -- Export ------------------------------------------------------------------


# Test de granularité
assert isid(df=df_traits, colonnes=["name_0", "name_1"], blabla=1)

exporter_fichier(
    objet=df_traits,
    direction_fichier=direction_donnees_application,
    nom_fichier="traits_des_regions.pkl",
)
