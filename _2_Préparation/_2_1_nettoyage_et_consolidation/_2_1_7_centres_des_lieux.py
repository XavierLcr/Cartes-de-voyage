################################################################################
# Projet de cartes de voyage                                                   #
# _2_Préparation/_2_1_nettoyage_et_consolidation                               #
# 2.1.7 – Centre des pays, régions et départements, pour mesurer les distances #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


import os, sys

sys.path.append(os.getcwd())

import numpy as np
import pandas as pd
import shapely

from constantes import (
    direction_donnees_application,
    direction_donnees_geographiques,
)
from _0_Utilitaires._0_01_fonctions_generales import ouvrir_fichier, exporter_fichier
from _0_Utilitaires._0_05_isid import isid

# Nombre de lieux traités à la fois, pour ménager la mémoire
TAILLE_LOT = 2000


# 1 -- Import des données ------------------------------------------------------


gdf = ouvrir_fichier(
    direction_fichier=direction_donnees_geographiques,
    nom_fichier="carte_monde_niveau_2.pkl",
    defaut=None,
).reset_index(drop=True)

# Test de granularité
assert isid(df=gdf, colonnes=["name_0", "name_2"], blabla=1)


# 2 -- Somme des morceaux de chaque lieu ---------------------------------------


# Chaque morceau est un point sur une sphère, pesé par sa superficie. La somme
# de ces points donne un centre juste, même pour un lieu coupé en deux par la
# ligne de changement de date (Fidji, Tchoukotka...).


def sommer_morceaux(geometries: np.ndarray) -> np.ndarray:
    """Donne, pour chaque géométrie, la somme (x, y, z) de ses morceaux."""

    morceaux, lieux = shapely.get_parts(geometries, return_index=True)
    centres = shapely.centroid(morceaux)
    longitudes = np.radians(shapely.get_x(centres))
    latitudes = np.radians(shapely.get_y(centres))
    poids = shapely.area(morceaux) * np.cos(latitudes)

    points = np.column_stack(
        [
            np.cos(latitudes) * np.cos(longitudes),
            np.cos(latitudes) * np.sin(longitudes),
            np.sin(latitudes),
        ]
    )
    sommes = np.zeros((len(geometries), 3))
    np.add.at(sommes, lieux, points * poids[:, None])

    return sommes


geometries = gdf["geometry"].to_numpy()
sommes = np.vstack(
    [
        sommer_morceaux(geometries[i : i + TAILLE_LOT])
        for i in range(0, len(geometries), TAILLE_LOT)
    ]
)
df = pd.concat(
    [gdf[["name_0", "name_1", "name_2"]], pd.DataFrame(sommes, columns=list("xyz"))],
    axis=1,
)


# 3 -- Centres -----------------------------------------------------------------


def calculer_centres(df: pd.DataFrame, colonnes: list) -> dict:
    """Donne la latitude et la longitude, en degrés, de chaque groupe de lieux."""

    total = df.groupby(colonnes)[["x", "y", "z"]].sum()
    latitudes = np.degrees(np.arctan2(total["z"], np.hypot(total["x"], total["y"])))
    longitudes = np.degrees(np.arctan2(total["y"], total["x"]))

    return {
        lieu: (round(float(latitude), 3), round(float(longitude), 3))
        for lieu, latitude, longitude in zip(total.index, latitudes, longitudes)
    }


pays = calculer_centres(df, ["name_0"])
centres = {
    nom[0] if isinstance(nom, tuple) else nom: {
        "centre": centre,
        "granu_1": {},
        "granu_2": {},
    }
    for nom, centre in pays.items()
}
for granularite, colonne in (("granu_1", "name_1"), ("granu_2", "name_2")):
    for (nom, lieu), centre in calculer_centres(df, ["name_0", colonne]).items():
        centres[nom][granularite][lieu] = centre


# 4 -- Export ------------------------------------------------------------------


exporter_fichier(
    objet=centres,
    direction_fichier=direction_donnees_application,
    nom_fichier="centres_des_lieux.pkl",
)
