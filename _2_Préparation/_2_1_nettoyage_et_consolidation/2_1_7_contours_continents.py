################################################################################
# Projet de cartes de voyage                                                   #
# _2_Préparation/_2_1_nettoyage_et_considation                                 #
# 2.1.7 – Contours légers des continents pour l'onglet 4.1                     #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


import os, sys
from itertools import combinations

sys.path.append(os.getcwd())

import numpy as np
import shapely
from shapely.ops import linemerge

from constantes import (
    direction_donnees_application,
    direction_donnees_geographiques,
)
from _0_Utilitaires._0_1_fonctions_utiles_gen import ouvrir_fichier, exporter_fichier

# Tout est en degrés. Au-delà du cercle polaire, la carte est très étirée et
# presque vide de pays : on y garde beaucoup moins de détails.
PRECISION = 0.02
TOLERANCE, AIRE_MIN = 0.17, 0.03
TOLERANCE_POLAIRE, AIRE_MIN_POLAIRE = 0.45, 0.8
LATITUDE_POLAIRE = 66

# Un bras de mer plus étroit est comblé, un lac plus petit est ignoré
LARGEUR_BRAS = 0.08
AIRE_MIN_LAC = 1.0

# Une frontière entre continents est prolongée en mer pour bien couper la côte
PROLONGEMENT = 0.5


# 1 -- Import des données ------------------------------------------------------


gdf = ouvrir_fichier(
    direction_fichier=direction_donnees_geographiques,
    nom_fichier="carte_monde_continents.pkl",
    defaut=None,
).to_crs("EPSG:4326")


# 2 -- Fonctions associées -----------------------------------------------------


## 2.1 -- Réduction des polygones ----------------------------------------------


def est_polaire(polygone) -> bool:
    """Indique si le polygone est entièrement au-delà d'un cercle polaire."""

    _, sud, _, nord = polygone.bounds
    return sud > LATITUDE_POLAIRE or nord < -60


def alleger_polygone(polygone) -> list:
    """
    Arrondit les sommets d'un polygone, sans ses lacs.

    Une frontière commune à deux continents garde exactement les mêmes sommets
    des deux côtés.
    """

    aire_min = AIRE_MIN_POLAIRE if est_polaire(polygone) else AIRE_MIN
    if polygone.area < aire_min:
        return []

    points = shapely.get_coordinates(polygone.exterior)
    points = np.round(points / PRECISION) * PRECISION
    differents = np.r_[True, np.any(np.diff(points, axis=0) != 0, axis=1)]
    if differents.sum() < 4:
        return []

    # L'arrondi peut pincer le contour : il est alors redécoupé
    allege = shapely.make_valid(shapely.Polygon(points[differents]))

    return [
        morceau
        for morceau in shapely.get_parts(shapely.get_parts(allege)).tolist()
        if morceau.geom_type == "Polygon" and morceau.area >= aire_min
    ]


## 2.2 -- Frontières entre continents ------------------------------------------


def prolonger(ligne):
    """Prolonge une ligne à ses deux bouts."""

    points = shapely.get_coordinates(ligne)
    bouts = []

    for bout, voisin in ((points[0], points[1]), (points[-1], points[-2])):
        direction = bout - voisin
        bouts.append(bout + direction / np.hypot(*direction) * PROLONGEMENT)

    return shapely.LineString([bouts[0], *points, bouts[1]])


def trouver_frontieres(polygones_1: list, polygones_2: list) -> list:
    """Renvoie les frontières terrestres entre deux continents."""

    frontieres = []
    arbre = shapely.STRtree(polygones_1)

    for j, i in arbre.query(polygones_2, predicate="intersects").T:
        commun = shapely.intersection(polygones_1[i].boundary, polygones_2[j].boundary)
        lignes = [
            ligne
            for ligne in shapely.get_parts(commun)
            if ligne.geom_type == "LineString"
        ]
        if lignes:
            frontieres += [
                prolonger(ligne.simplify(TOLERANCE * 0.7))
                for ligne in shapely.get_parts(linemerge(lignes))
                if ligne.length > 0.3
            ]

    return frontieres


## 2.3 -- Simplification des terres --------------------------------------------


def simplifier_terres(polygones: list, tolerance: float) -> list:
    """Réunit des polygones voisins puis simplifie leurs côtes."""

    marge = LARGEUR_BRAS / 2
    terres = shapely.union_all(polygones).simplify(PRECISION)
    terres = terres.buffer(marge, quad_segs=1).buffer(-marge, quad_segs=1)

    # Une petite île est simplifiée à sa mesure, sans quoi elle disparaîtrait
    terres = shapely.get_parts(terres)
    tolerances = np.minimum(tolerance, 0.2 * np.sqrt(shapely.area(terres)))

    resultat = []
    for terre in shapely.simplify(terres, tolerances):
        lacs = [
            lac for lac in terre.interiors if shapely.Polygon(lac).area > AIRE_MIN_LAC
        ]
        resultat.append(shapely.Polygon(terre.exterior, lacs))

    return resultat


# 3 -- Application -------------------------------------------------------------


### Polygones assez grands pour être visibles ----------------------------------


tempere, polaire = {}, {}

for ligne in gdf.itertuples(index=False):
    for polygone in shapely.get_parts(ligne.geometry):
        for allege in alleger_polygone(polygone):
            groupe = polaire if est_polaire(allege) else tempere
            groupe.setdefault(ligne.continent, []).append(allege)

del gdf


### Simplification -------------------------------------------------------------


# Les terres sont simplifiées ensemble puis découpées le long des frontières :
# deux continents voisins restent ainsi parfaitement jointifs.
frontieres = [
    frontiere
    for continent_1, continent_2 in combinations(sorted(tempere), 2)
    for frontiere in trouver_frontieres(tempere[continent_1], tempere[continent_2])
]
terres = simplifier_terres(sum(tempere.values(), []), tolerance=TOLERANCE)
reperes = {continent: shapely.union_all(liste) for continent, liste in tempere.items()}

morceaux = {}

for terre in terres:

    lignes = [frontiere for frontiere in frontieres if frontiere.intersects(terre)]
    decoupe = shapely.get_parts(
        shapely.polygonize([shapely.union_all([terre.boundary, *lignes])])
    )

    for morceau in decoupe:
        # Mers intérieures et éclats laissés par la découpe
        if morceau.area < AIRE_MIN / 2 or not terre.contains(
            morceau.representative_point()
        ):
            continue
        continent = max(reperes, key=lambda c: reperes[c].intersection(morceau).area)
        morceaux.setdefault(continent, []).append(morceau)

for continent, liste in polaire.items():
    morceaux.setdefault(continent, []).extend(
        simplifier_terres(liste, tolerance=TOLERANCE_POLAIRE)
    )


### Formatage ------------------------------------------------------------------


# Longitudes et latitudes des sommets ; un contour intérieur est une mer fermée
contours = {
    continent: [
        shapely.get_coordinates(anneau)[:-1].astype("float32")
        for morceau in liste
        for anneau in (morceau.exterior, *morceau.interiors)
    ]
    for continent, liste in morceaux.items()
}

# Tests de réussite
assert set(contours) == set(tempere) | set(polaire)
assert sum(map(len, sum(contours.values(), []))) < 15_000

print(
    "Sommets par continent :",
    {continent: sum(map(len, liste)) for continent, liste in contours.items()},
)


# 4 -- Export ------------------------------------------------------------------


exporter_fichier(
    objet=contours,
    direction_fichier=direction_donnees_application,
    nom_fichier="contours_continents.pkl",
)
