################################################################################
# Projet de cartes de voyage                                                   #
# _0_Utilitaires/                                                              #
# 0.1 – Fonctions génériques utiles                                            #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


import os
import time
import pickle
import yaml
import numba
import subprocess
import platform
import json

import pandas as pd
import geopandas as gpd
import numpy as np
from shapely.wkb import loads

from _0_Utilitaires._0_23_journal import journal, signaler_erreur

# Lecteur YAML écrit en C, environ huit fois plus rapide pour le même résultat
LECTEUR_YAML = getattr(yaml, "CSafeLoader", yaml.SafeLoader)


# 1 -- Fonctions sur les dictionnaires -----------------------------------------


## 1.1 -- Retourne la première clef dont la valeur en vaut une de référence ----


def obtenir_clef_par_valeur(dictionnaire, valeur):
    """Retourne la clé associée à une valeur donnée dans un dictionnaire."""
    for clef, val in dictionnaire.items():
        if val == valeur:
            return clef
    return None


## 1.2 -- Tronquer un dictionnaire imbriqué ------------------------------------


def tronquer_dict(d, n):
    """Tronque récursivement un dictionnaire imbriqué à `n` niveaux.

    Au niveau terminal, retourne la liste des clefs au lieu du dictionnaire.
    """
    if n == 1:
        return list(d.keys())
    return {k: tronquer_dict(v, n - 1) for k, v in d.items()}


## 1.3 -- Aplanir un dictionnaire imbriqué -------------------------------------


def aplanir_dictionnaire(d):
    """Aplatis un dict de dict de dicts... avec listes finales"""
    resultat = {}

    # Parcourt récursivement les dictionnaires jusqu'aux listes terminales.
    def explorer(clef_top, valeur):
        if isinstance(valeur, dict):
            for sous_valeur in valeur.values():
                explorer(clef_top, sous_valeur)
        elif isinstance(valeur, list):
            resultat.setdefault(clef_top, []).extend(valeur)
        else:
            raise ValueError(f"Valeur inattendue : {valeur}")

    for clef, valeur in d.items():
        explorer(clef, valeur)

    return resultat


## 1.4 -- Fonction réordonnant un dictionnaire ---------------------------------


def reordonner_dict(dictionnaire: dict, clefs: list | None):
    """Réordonne un dictionnaire selon une liste de clefs.

    Si `clefs` est None, les clefs sont triées ; les clefs absentes sont ignorées.
    """

    if clefs is None:
        clefs = sorted(dictionnaire.keys())
    return {k: dictionnaire[k] for k in clefs if k in dictionnaire}


## 1.5 -- Filtrer un dictionnaire en deux --------------------------------------


def separer_combinaisons(dico1, dico2):
    """Sépare les régions selon leur présence dans un second dictionnaire.

    Retourne ``{True: ..., False: ...}``. Les pays sans régions, y compris
    ceux dont la valeur est ``None`` ou une liste vide, restent dans ``False``.
    """

    result = {True: {}, False: {}}

    for pays in dico1:
        regions_pays = dico1[pays]
        # Initialise les deux groupes ; le filtrage final retire les entrées vides.
        result[True].setdefault(pays, [])
        result[False].setdefault(pays, [])

        if regions_pays is not None:
            for region in regions_pays:
                if pays in dico2 and region in dico2[pays]:
                    result[True][pays].append(region)
                else:
                    result[False][pays].append(region)

    # Retirer les entrées vides en conservant les pays sans régions dans False.
    result[True] = {pays: regions for pays, regions in result[True].items() if regions}
    result[False] = {
        pays: regions
        for pays, regions in result[False].items()
        if regions or not dico1[pays]
    }

    return result


## 1.6 -- Créer un dictionnaire imbriqué ---------------------------------------


def construire_dictionnaire_imbrique(df, niveaux, colonne_valeur):
    """Construit un dictionnaire imbriqué à partir des lignes d'un DataFrame.

    Les valeurs de `colonne_valeur` sont regroupées dans des listes au
    dernier niveau précisé par `niveaux`.
    """
    resultat = {}

    for _, ligne in df.iterrows():

        niveau_courant = resultat

        # Parcours des niveaux intermédiaires
        for niveau in niveaux[:-1]:
            cle = ligne[niveau]
            niveau_courant = niveau_courant.setdefault(cle, {})

        # Dernier niveau : stockage des valeurs dans une liste
        derniere_cle = ligne[niveaux[-1]]
        niveau_courant.setdefault(derniere_cle, []).append(ligne[colonne_valeur])

    return resultat


## 1.7 -- Simplifier un voyage -------------------------------------------------


### Fonction pour une granularité donnée ---------------------------------------


def voyages_vers_destinations_une_granu(dict_voyages: dict, clef: str):
    """Extrait les destinations d'un voyage pour une granularité donnée.

    Les divisions de chaque pays sont fusionnées et dédupliquées.
    """

    resultat = {}

    for voyage_temp in dict_voyages.values():
        visite_temp = voyage_temp.get(clef, {})

        if visite_temp:

            for pays_temp, division_temp in visite_temp.items():
                if division_temp:
                    resultat[pays_temp] = list(
                        set(resultat.get(pays_temp, []) + division_temp)
                    )

    return resultat


### Fonction générale ----------------------------------------------------------


def voyages_vers_destinations(dict_voyages: dict):
    """Convertit les voyages en destinations pour les granularités 1 et 2."""

    return {
        granu: voyages_vers_destinations_une_granu(
            dict_voyages=dict_voyages, clef=granu
        )
        for granu in ["granu_1", "granu_2"]
    }


# 2 -- Fonctions spatiales -----------------------------------------------------


## 2.1 -- Fonction calculant la distance de Haversine --------------------------


@numba.njit
def distance_haversine(lat1, lon1, lat2, lon2):
    """Calcule la distance de Haversine avec un rayon terrestre de 6371 km."""

    return (
        2
        * 6371
        * np.arcsin(
            np.sqrt(
                np.sin((lat2 - lat1) / 2) ** 2
                + np.cos(lat1) * np.cos(lat2) * np.sin((lon2 - lon1) / 2) ** 2
            )
        )
    )


# 3 -- Fonctions d'import et d'export ------------------------------------------


## 3.1 -- Fonction d'ouverture d'un fichier de type .yaml ou .pkl --------------


def ouvrir_fichier(
    direction_fichier, nom_fichier, defaut, afficher_erreur: str | None = None
):
    """Ouvre un fichier YAML, pickle, Parquet ou GeoJSON.

    Retourne `defaut` si une erreur est interceptée. Avec `afficher_erreur`, elle
    est aussi notée dans le journal et signalée à l'utilisateur.
    """

    nom_court = nom_fichier
    nom_fichier = os.path.join(direction_fichier, nom_fichier)
    _, extention = os.path.splitext(nom_fichier)

    try:

        if extention == ".pkl":

            with open(
                nom_fichier,
                "rb",
            ) as file:
                return pickle.load(file)

        elif extention == ".yaml":

            with open(
                nom_fichier,
                "r",
                encoding="utf-8",
            ) as file:
                return yaml.load(file, Loader=LECTEUR_YAML)

        elif extention == ".parquet":
            df = pd.read_parquet(nom_fichier)

            # Conversion en GeoDataFrame si colonne geometry présente
            if "geometry" in df.columns:
                df["geometry"] = df["geometry"].apply(
                    lambda x: loads(x) if isinstance(x, bytes) and x else None
                )
                return gpd.GeoDataFrame(df, geometry="geometry")
            else:
                return df

        elif extention == ".geojson":

            with open(nom_fichier, "r", encoding="utf-8") as f:
                return json.load(f)

    except Exception:

        if afficher_erreur is not None:
            journal.exception(afficher_erreur)
            signaler_erreur("erreur_donnees", precision=nom_court)

        return defaut


## 3.2 -- Fonction de chargement des tables géographiques principales ----------


def charger_gdfs(direction_base, max_niveau):
    """
    Charge les fichiers pickle des différents niveaux
    de granularité.
    """

    liste_gdfs = []

    for i in range(max_niveau + 1):
        gdf = ouvrir_fichier(
            direction_fichier=direction_base,
            nom_fichier=f"carte_monde_niveau_{i}.pkl",
            defaut=None,
            afficher_erreur=f"Base de granularité {i} introuvable.",
        )

        if gdf is None:
            return None

        liste_gdfs.append(gdf)

    return liste_gdfs


## 3.3 -- Fonction d'écriture sécurisée d'un .yaml ------------------------------


def ecrire_yaml_securise(objet, chemin: str, sort_keys: bool = True):
    """Écrit un YAML sans jamais laisser de fichier à moitié écrit.

    Tout est écrit dans un fichier voisin, qui remplace ensuite l'original d'un
    seul coup. En cas d'échec, l'original reste intact.
    """

    chemin_temp = f"{chemin}.tmp"

    try:

        with open(chemin_temp, "w", encoding="utf-8") as file:
            yaml.dump(
                objet,
                file,
                allow_unicode=True,
                default_flow_style=False,
                sort_keys=sort_keys,
            )
            # Force l'écriture sur le disque
            file.flush()
            os.fsync(file.fileno())

        # Un antivirus ou OneDrive peut bloquer l'original un court instant.
        for essai in range(5):
            try:
                os.replace(chemin_temp, chemin)
                break
            except PermissionError:
                if essai == 4:
                    raise
                time.sleep(0.1)

    finally:
        if os.path.exists(chemin_temp):
            os.remove(chemin_temp)


## 3.4 -- Fonction d'export de .yaml et de .pkl --------------------------------


def exporter_fichier(objet, direction_fichier, nom_fichier, sort_keys: bool = True):
    """Exporte un objet en YAML, pickle, Parquet, CSV ou Excel."""

    nom_fichier = os.path.join(direction_fichier, nom_fichier)
    _, extention = os.path.splitext(nom_fichier)

    # Création de la direction de sauvegarde du résultat si nécessaire
    if not os.path.exists(direction_fichier):
        os.makedirs(direction_fichier)

    if extention == ".yaml":

        ecrire_yaml_securise(objet=objet, chemin=nom_fichier, sort_keys=sort_keys)

    elif extention == ".pkl":
        with open(
            nom_fichier,
            "wb",
        ) as f:
            pickle.dump(objet, f)

    elif extention == ".parquet":
        objet.to_parquet(nom_fichier, index=False)

    elif extention == ".csv":
        objet.to_csv(nom_fichier, index=False)

    elif extention in (".xlsx", ".xls"):
        objet.to_excel(nom_fichier, index=False)

    else:
        raise ValueError(f"Extension non supportée : {extention}")


## 3.4 -- Fonction créant les .yaml Pays × Région/Département/... --------------


def cree_yaml_un_pays(
    gdf,
    direction_fichier,
    nom_fichier,
    nom_pays: None | list = None,
    granularite: int = 1,
):
    """Crée les combinaisons pays × subdivision et les exporte en YAML.

    Args:
        gdf: GeoDataFrame avec les colonnes `name_0` et
            `name_{granularite}`.
        direction_fichier: Dossier de destination.
        nom_fichier: Nom du fichier YAML, ou None pour retourner le dictionnaire.
        nom_pays (list | None): Pays à filtrer ; None conserve tous les pays.
        granularite (int): Niveau de subdivision, de 1 (faible) à 5 (forte).

    Returns:
        dict | None: Combinaisons groupées par pays si `nom_fichier` est None.
    """

    if nom_pays is not None:
        gdf = gdf[gdf["name_0"].isin(nom_pays)]

    # Créer un DataFrame avec les résultats
    liste_combinaisons = (
        (
            pd.DataFrame(
                list(set(zip(gdf["name_0"], gdf[f"name_{granularite}"]))),
                columns=["nom1", "nom2"],
            )
            # Tri par nom2
            .sort_values(by="nom2", inplace=False)
        )
        .groupby("nom1")["nom2"]
        .apply(list)
        .to_dict()
    )

    if nom_fichier is None:
        return liste_combinaisons

    # Exporter vers YAML
    exporter_fichier(
        objet=liste_combinaisons,
        direction_fichier=direction_fichier,
        nom_fichier=nom_fichier,
        sort_keys=True,
    )


## 3.5 -- Ouverture d'un dossier -----------------------------------------------


def ouvrir_dossier(chemin: str):
    """Ouvre un dossier avec l'application associée du système d'exploitation."""
    systeme = platform.system()
    if systeme == "Windows":
        os.startfile(chemin)
    elif systeme == "Darwin":  # macOS
        subprocess.run(["open", chemin])
    else:  # Linux et autres
        subprocess.run(["xdg-open", chemin])


def ouvrir_lien(lien: str):
    """
    Ouvre un lien (page web, adresse e-mail) avec l'application associée.

    Sous Windows, le système propose un choix si aucune application n'est définie.
    Qt afficherait dans ce cas un avertissement dans la console.
    """

    try:
        ouvrir_dossier(lien)
    except OSError:
        journal.exception("Aucune application pour ouvrir un lien")
        # Adresse seule, à copier : sans « mailto: » ni objet de l'e-mail
        signaler_erreur(
            "erreur_lien", precision=lien.removeprefix("mailto:").split("?")[0]
        )


def montrer_fichier(chemin: str):
    """Ouvre le dossier d'un fichier, qui est sélectionné sous Windows."""

    if platform.system() == "Windows" and os.path.exists(chemin):
        subprocess.Popen(f'explorer /select,"{os.path.normpath(chemin)}"')
    else:
        ouvrir_dossier(os.path.dirname(chemin))
