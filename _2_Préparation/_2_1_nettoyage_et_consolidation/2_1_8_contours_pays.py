################################################################################
# Projet de cartes de voyage                                                   #
# _2_Préparation/_2_1_nettoyage_et_considation                                 #
# 2.1.8 – Contours légers des pays, pour les vignettes de l'onglet 1           #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


import os, sys

sys.path.append(os.getcwd())

import numpy as np
import shapely

from constantes import (
    direction_donnees_application,
    direction_donnees_geographiques,
)
from _0_Utilitaires._0_1_fonctions_utiles_gen import ouvrir_fichier, exporter_fichier
from _0_Utilitaires._0_05_isid import isid

# Tout est en degrés. Une vignette montre un continent sur une centaine de pixels :
# les détails plus fins ne s'y verraient pas.
PRECISION = 0.02
TOLERANCE = 0.15
AIRE_MIN = 0.03


# 1 -- Import des données ------------------------------------------------------


gdf = ouvrir_fichier(
    direction_fichier=direction_donnees_geographiques,
    nom_fichier="carte_monde_niveau_0.pkl",
    defaut=None,
)
if gdf.crs.to_epsg() != 4326:
    gdf = gdf.to_crs("EPSG:4326")

# Suppression de la Mer Caspienne
gdf = gdf[gdf["name_0"] != "Caspian Sea"]

# Test de granularité
assert isid(df=gdf, colonnes="name_0", blabla=0)

noms = gdf["name_0"].to_numpy()
geometries = gdf.geometry.to_numpy()
del gdf


# 2 -- Fonctions associées -----------------------------------------------------


def garder_visibles(geometrie) -> np.ndarray:
    """Garde les îles assez grandes pour être vues, et toujours la plus grande."""

    morceaux = shapely.get_parts(geometrie)
    aires = shapely.area(morceaux)
    return morceaux[(aires >= AIRE_MIN) | (aires == aires.max())]


def arrondir(polygone) -> list:
    """
    Arrondit les sommets d'un polygone, sans ses lacs ni ses enclaves.

    Une frontière commune à deux pays garde exactement les mêmes sommets des
    deux côtés : elle sera donc simplifiée de la même façon.
    """

    points = shapely.get_coordinates(polygone.exterior)
    arrondis = np.round(points / PRECISION) * PRECISION
    differents = np.r_[True, np.any(np.diff(arrondis, axis=0) != 0, axis=1)]

    if differents.sum() < 4:
        return []

    # L'arrondi peut pincer le contour : il est alors redécoupé, parfois en
    # polygones rangés dans un ensemble qui contient aussi des lignes.
    valide = shapely.make_valid(shapely.Polygon(arrondis[differents]))
    morceaux = [
        shapely.Polygon(morceau.exterior)
        for morceau in shapely.get_parts(shapely.get_parts(valide))
        if morceau.geom_type == "Polygon" and morceau.area > 0
    ]

    # Les miettes ainsi détachées ne se verraient pas, et empêcheraient de
    # simplifier le bord qu'elles touchent.
    aire_max = max((morceau.area for morceau in morceaux), default=0)
    return [morceau for morceau in morceaux if morceau.area >= min(AIRE_MIN, aire_max)]


# 3 -- Simplification ----------------------------------------------------------


morceaux, rangs, minuscules = [], [], {}
for rang, geometrie in enumerate(geometries):
    visibles = garder_visibles(geometrie)
    arrondis = [morceau for polygone in visibles for morceau in arrondir(polygone)]
    morceaux += arrondis
    rangs += [rang] * len(arrondis)

    # L'arrondi efface les tout petits pays, comme Monaco : un cadre suffit.
    if not arrondis:
        minuscules[str(noms[rang])] = [
            shapely.get_coordinates(shapely.envelope(polygone))[:-1].astype("float32")
            for polygone in visibles
        ]

# Les pays sont simplifiés ensemble, pour rester jointifs.
simplifies = shapely.coverage_simplify(np.array(morceaux), TOLERANCE)

contours = dict(minuscules)
for rang, polygone in zip(rangs, simplifies, strict=True):
    contours.setdefault(str(noms[rang]), []).append(
        shapely.get_coordinates(polygone.exterior)[:-1].astype("float32")
    )

# Tests de réussite
assert set(contours) == set(noms)
sommets = sum(len(contour) for liste in contours.values() for contour in liste)
assert sommets < 35_000
assert len(minuscules) < 30

print("Pays :", len(contours), "– sommets :", sommets, "– minuscules :", *minuscules)


# 4 -- Export ------------------------------------------------------------------


exporter_fichier(
    objet=contours,
    direction_fichier=direction_donnees_application,
    nom_fichier="contours_pays.pkl",
)
