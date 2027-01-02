################################################################################
# Projet de cartes de voyage                                                   #
# _2_Préparation/_2_1_nettoyage_et_consolidation/_2_1_5_table_caracteristiques #
# 2.1.5.7 – Relief, climat et bord de mer des régions, à partir de WorldClim   #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


import os

import numpy as np
import pandas as pd
import shapely
from PIL import Image, ImageDraw
from scipy import ndimage

from constantes import (
    direction_donnees_brutes,
    direction_donnees_geographiques,
    direction_donnees_intermediaires,
)
from _0_Utilitaires._0_01_fonctions_generales import ouvrir_fichier, exporter_fichier
from _0_Utilitaires._0_05_isid import isid
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_6.onglet_4_6_3.onglet_4_6_3_01_calculs import (
    saison_du_mois,
    SAISONS,
)

# Cases par degré de la grille du relief : chacune mesure 2,5 minutes, soit 4,6 km au
# plus. Celle du climat est quatre fois moins fine.
FINESSE = 24
LARGEUR, HAUTEUR = 360 * FINESSE, 180 * FINESSE
RAPPORT_CLIMAT = 4

# Une mer occupe au moins ce nombre de cases, ce qui garde la mer de Marmara
TAILLE_MER = 100
# Une côte est à ce nombre de cases au plus de la mer, et d'une case sans région
DISTANCE_MER = 4
DISTANCE_LARGE = 2
# Au-delà de ce nombre de cases, un climat voisin n'est plus repris
DISTANCE_CLIMAT = 12

# Agrément d'un mois pour un voyage, de 10 (idéal) à moins de 0 (pénible), selon la
# température de la journée en °C et la pluie en mm
AGREMENT_TEMPERATURE = ((-60, 0, 15, 22, 26, 40, 55), (-4, 2, 6.5, 10, 10, 1.5, -4))
AGREMENT_PLUIE = ((0, 50, 200, 400, 800), (10, 8.5, 3, 0, -4))
POIDS_PLUIE = 0.4

# Mer présente dans les cartes sous la forme d'un pays
MER_FERMEE = "Caspian Sea"
# Ports au bout d'un bras de mer trop étroit pour la grille
PORTS_ABRITES = (("Ireland", "Cork City"), ("Norway", "Oslo"))


# 1 -- Import des données ------------------------------------------------------


gdf_1 = ouvrir_fichier(
    direction_fichier=direction_donnees_geographiques,
    nom_fichier="carte_monde_niveau_1.pkl",
    defaut=None,
    afficher_erreur="Table non trouvée...",
)
df_milieux = gdf_1[["name_0", "name_1"]].copy()
geometries = gdf_1["geometry"].to_numpy()


def lire_grille(nom: str) -> np.ndarray:
    """Lit une image de WorldClim. Les cases sans donnée sont vides."""

    with Image.open(os.path.join(direction_donnees_brutes, "WorldClim", nom)) as image:
        grille = np.asarray(image).astype(np.float32)
    return np.where(grille < -1_000, np.nan, grille)


altitude = lire_grille("wc2.1_2.5m_elev.tif")
temperature = lire_grille("wc2.1_10m_bio_1.tif")
pluie = lire_grille("wc2.1_10m_bio_12.tif")


# 2 -- Régions sur la grille ---------------------------------------------------


## 2.1 -- Dessin des régions ---------------------------------------------------


def vers_cases(points: np.ndarray) -> np.ndarray:
    """Colonne et ligne de la grille où tombent des points (longitude, latitude)."""

    colonnes = (points[:, 0] + 180) * FINESSE
    lignes = (90 - points[:, 1]) * FINESSE
    cases = np.floor(np.column_stack([colonnes, lignes])).astype(int)
    return cases.clip(0, [LARGEUR - 1, HAUTEUR - 1])


def dessiner_regions(geometries: np.ndarray) -> np.ndarray:
    """
    Donne le numéro de la région de chaque case, ou -1.

    Les plus petites sont dessinées en dernier, pour ne pas être recouvertes.
    """

    morceaux, regions = shapely.get_parts(geometries, return_index=True)
    ordre = np.lexsort((-shapely.area(morceaux), -shapely.area(geometries)[regions]))

    image = Image.new("I", (LARGEUR, HAUTEUR), -1)
    dessin = ImageDraw.Draw(image)
    for i in ordre:
        cases = vers_cases(shapely.get_coordinates(morceaux[i].exterior))
        # Les sommets qui se suivent dans une même case sont réunis
        change = np.any(np.diff(cases, axis=0) != 0, axis=1)
        contour = [tuple(case) for case in cases[np.r_[True, change]].tolist()]
        if len(contour) < 3:
            dessin.point(contour, fill=int(regions[i]))
        else:
            dessin.polygon(contour, fill=int(regions[i]))

    return np.asarray(image)


regions_grille = dessiner_regions(geometries)
centres = vers_cases(shapely.get_coordinates(shapely.point_on_surface(geometries)))


## 2.2 -- Moyenne par région ---------------------------------------------------


def moyenne_par_region(valeurs: np.ndarray) -> np.ndarray:
    """
    Moyenne des cases de chaque région.

    Une région trop petite pour garder une case prend la valeur de son centre.
    """

    valides = (regions_grille >= 0) & np.isfinite(valeurs)
    regions = regions_grille[valides]
    nombres = np.bincount(regions, minlength=len(centres))
    sommes = np.bincount(regions, weights=valeurs[valides], minlength=len(centres))
    return np.where(
        nombres > 0,
        sommes / np.maximum(nombres, 1),
        valeurs[centres[:, 1], centres[:, 0]],
    )


# 3 -- Montagne ----------------------------------------------------------------


# Le relief est l'écart d'altitude entre une case et ses huit voisines
sol = np.nan_to_num(altitude, nan=0)
relief = ndimage.maximum_filter(sol, 3) - ndimage.minimum_filter(sol, 3)

# Plus une case est haute, moins le relief compte
montagne = (
    (sol >= 2_500)
    | ((sol >= 1_500) & (relief >= 150))
    | ((sol >= 1_000) & (relief >= 200))
    | ((sol >= 300) & (relief >= 300))
)

df_milieux["part_montagne"] = moyenne_par_region(montagne.astype(float))

# Altitude dépassée par 1 % de la région
terres = regions_grille >= 0
df_milieux["altitude_haute"] = (
    pd.Series(sol[terres])
    .groupby(regions_grille[terres])
    .quantile(0.99)
    .reindex(df_milieux.index)
    .fillna(pd.Series(sol[centres[:, 1], centres[:, 0]], index=df_milieux.index))
)

# Plus les sommets sont hauts, moins il faut de relief pour une région de montagne
df_milieux["montagne"] = (
    (df_milieux["part_montagne"] >= 0.3)
    | ((df_milieux["part_montagne"] >= 0.1) & (df_milieux["altitude_haute"] >= 700))
    | ((df_milieux["part_montagne"] >= 0.05) & (df_milieux["altitude_haute"] >= 1_000))
)


# 4 -- Climat ------------------------------------------------------------------


def completer_grille(grille: np.ndarray) -> np.ndarray:
    """Étend les valeurs aux cases vides proches, pour les îles et les côtes."""

    distances, voisins = ndimage.distance_transform_edt(
        np.isnan(grille), return_indices=True
    )
    return np.where(distances <= DISTANCE_CLIMAT, grille[tuple(voisins)], np.nan)


def climat_par_region(grille: np.ndarray) -> np.ndarray:
    """Moyenne par région d'une grille du climat, moins fine que celle du relief."""

    return moyenne_par_region(
        completer_grille(grille)
        .repeat(RAPPORT_CLIMAT, axis=0)
        .repeat(RAPPORT_CLIMAT, axis=1)
    )


## 4.1 -- Moyennes de l'année --------------------------------------------------


df_milieux["temperature"] = climat_par_region(temperature)
df_milieux["pluie"] = climat_par_region(pluie)


## 4.2 -- Meilleure saison pour un voyage --------------------------------------


def noter_mois(mois: int) -> np.ndarray:
    """Agrément d'un mois dans chaque case : ni trop froid, ni trop chaud, et sec."""

    journee = lire_grille(f"wc2.1_10m_tmax_{mois:02d}.tif")
    pluie_du_mois = lire_grille(f"wc2.1_10m_prec_{mois:02d}.tif")
    return (1 - POIDS_PLUIE) * np.interp(journee, *AGREMENT_TEMPERATURE) + (
        POIDS_PLUIE * np.interp(pluie_du_mois, *AGREMENT_PLUIE)
    )


# Les saisons sont celles de l'hémisphère nord, partout : l'hiver va de décembre à
# février, même en Australie. Un voyageur sait ainsi à quelle date partir.
notes = {saison: 0 for saison in SAISONS}
for mois in range(1, 13):
    notes[saison_du_mois(mois)[0]] += noter_mois(mois) / 3

agrements = np.column_stack([climat_par_region(notes[saison]) for saison in SAISONS])
df_milieux["saison"] = pd.Series(
    [
        None if np.isnan(agrement).any() else SAISONS[agrement.argmax()]
        for agrement in agrements
    ],
    dtype=object,
)


# 5 -- Bord de mer -------------------------------------------------------------


## 5.1 -- Cases proches de la mer ----------------------------------------------


VOISINES = np.ones((3, 3))

# Les cases sans altitude sont des mers ou, pour les petits groupes, des estuaires
groupes, _ = ndimage.label(np.isnan(altitude), structure=VOISINES)
tailles = np.bincount(groupes.ravel())
tailles[0] = 0
mer_fermee = np.isin(regions_grille, np.flatnonzero(df_milieux["name_0"] == MER_FERMEE))
mers = (tailles >= TAILLE_MER)[groupes] | mer_fermee

# Une case proche du large touche presque une case où aucune région n'est dessinée :
# deux régions mal superposées ne laissent pas un tel vide
pres_de_la_mer = ndimage.distance_transform_edt(~mers) <= DISTANCE_MER
pres_de_la_mer &= ndimage.binary_dilation(
    (regions_grille < 0) | mer_fermee, structure=VOISINES, iterations=DISTANCE_LARGE
)


## 5.2 -- Longueur de côte -----------------------------------------------------


def mesurer_cotes(terres: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """
    Longueurs, en km, de la côte et du contour de chaque région.

    Un point du contour qui n'appartient qu'à une région est sur une côte, s'il est
    proche de la mer. Ailleurs, c'est un lac ou une frontière mal superposée.

    terres : indique les régions à compter, sans celles qui sont une mer.
    """

    morceaux, regions = shapely.get_parts(geometries, return_index=True)
    points, anneaux = shapely.get_coordinates(
        shapely.get_exterior_ring(morceaux), return_index=True
    )
    regions = regions[anneaux]

    # Points communs à deux régions : ils se suivent une fois triés
    clefs = np.round((points + 180) * 1e6).astype(np.int64) @ [1_000_000_000, 1]
    clefs[~terres[regions]] = -1
    ordre = np.argsort(clefs, kind="stable")
    debuts = np.flatnonzero(np.diff(clefs[ordre], prepend=-2))
    premieres, dernieres = (
        fonction.reduceat(regions[ordre], debuts)
        for fonction in (np.minimum, np.maximum)
    )
    cotiers = np.empty(len(points), bool)
    cotiers[ordre] = np.repeat(
        premieres == dernieres, np.diff(debuts, append=len(points))
    )
    cases = vers_cases(points)
    cotiers &= pres_de_la_mer[cases[:, 1], cases[:, 0]]

    # Longueur de chaque trait, sans la coupure du 180e méridien
    ecarts = np.diff(points, axis=0)
    longueurs = 111.2 * np.hypot(
        ecarts[:, 0] * np.cos(np.radians(points[1:, 1])), ecarts[:, 1]
    )
    bord = np.abs(points[:, 0]) > 179.99
    longueurs[bord[1:] & bord[:-1]] = 0
    traits = anneaux[1:] == anneaux[:-1]

    return tuple(
        np.bincount(
            regions[1:][garde], weights=longueurs[garde], minlength=len(geometries)
        )
        for garde in (traits & cotiers[1:] & cotiers[:-1], traits)
    )


df_milieux["cote"], df_milieux["contour"] = mesurer_cotes(
    (df_milieux["name_0"] != MER_FERMEE).to_numpy()
)


## 5.3 -- Régions au bord de la mer --------------------------------------------


# Une côte d'au moins 10 km, ou une bonne part du contour pour les plus petites
ports = df_milieux.set_index(["name_0", "name_1"]).index.isin(PORTS_ABRITES)
df_milieux["mer"] = (
    (df_milieux["cote"] >= np.minimum(10, 0.15 * df_milieux["contour"]))
    & (df_milieux["cote"] > 0)
) | ports


# 6 -- Export ------------------------------------------------------------------


# Test de granularité
assert isid(df=df_milieux, colonnes=["name_0", "name_1"], blabla=1)

exporter_fichier(
    objet=df_milieux,
    direction_fichier=direction_donnees_intermediaires,
    nom_fichier="relief_et_climat.pkl",
)
