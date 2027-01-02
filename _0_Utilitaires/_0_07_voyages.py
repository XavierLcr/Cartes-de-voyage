################################################################################
# Projet de cartes de voyage                                                   #
# _0_Utilitaires                                                               #
# 0.7 – Manipulation des voyages                                               #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


import re
import unicodedata
from collections import Counter
import pandas as pd
from datetime import datetime, date
from typing import Literal, List

from _0_Utilitaires._0_05_isid import isid
from _0_Utilitaires._0_06_traductions import traduire_pays
from constantes import hierarchie_par_pays, pays_differentes_langues

# Nombre d'étoiles de la meilleure note d'un voyage
NOTE_MAX = 5

# Noms donnés aux lieux d'un voyage jusqu'en décembre 2026
ANCIENNES_CLEFS = {"region": "granu_1", "dep": "granu_2"}


# 1 -- Création d'un voyage ----------------------------------------------------


def creer_voyage(
    nom: str | None,
    compagnons: str | list | None,
    date_deb,
    date_fin,
    regions: dict,
    departements: dict,
    langue: str,
    referentiel: dict = pays_differentes_langues,
    lieu_de_vie: bool = False,
    note: int | None = None,
    commentaire: str = "",
):
    """
    Crée le dictionnaire décrivant un voyage, ou un lieu de vie.

    Convertit un compagnon unique en liste et génère un nom à partir des
    destinations lorsque le nom est absent.

    note : nombre d'étoiles, de 1 à 5, ou None si le voyage n'est pas noté.
    """

    # Gestion des compagnons
    if compagnons is not None:
        if isinstance(compagnons, str):
            compagnons = [compagnons]

    # Création du voyage
    resultat = {
        "nom": nom,
        "compagnons": compagnons,
        "date_debut": date_deb,
        "date_fin": date_fin,
        "granu_1": regions,
        "granu_2": departements,
        "lieu_de_vie": lieu_de_vie,
        "note": note,
        "commentaire": commentaire,
    }

    # Nom automatique s'il est inexistant
    if not resultat.get("nom"):
        nom_temp = list((resultat.get("granu_1", {})).keys()) + list(
            (resultat.get("granu_2", {})).keys()
        )

        resultat["nom"] = ", ".join(
            [
                traduire_pays(langue=langue, pays=pays, referentiel=referentiel)
                for pays in list(set(nom_temp))
            ]
        )

    return resultat


def date_fin_effective(voyage: dict) -> str | None:
    """
    Donne la date de fin d'un voyage, au format AAAA-MM-JJ.

    Un voyage commencé mais sans date de fin est encore en cours : il dure
    jusqu'à aujourd'hui.
    """

    debut, fin = voyage.get("date_debut"), voyage.get("date_fin")
    if debut and not fin:
        return max(str(debut)[:10], date.today().isoformat())

    return fin


def est_a_venir(voyage: dict, jour: date | None = None) -> bool:
    """
    Indique si un voyage n'a pas encore commencé.

    Un voyage sans date de début est considéré comme déjà fait. jour : aujourd'hui,
    par défaut.
    """

    debut = voyage.get("date_debut")
    return bool(debut) and str(debut)[:10] > (jour or date.today()).isoformat()


def lire_note(voyage: dict) -> int:
    """
    Donne la note d'un voyage, de 1 à 5 étoiles, ou 0 s'il n'en a pas.

    Un voyage à venir ne peut pas encore être noté. Une note impossible, venue d'un
    fichier importé, est ignorée.
    """

    note = voyage.get("note")
    valable = note in range(1, NOTE_MAX + 1) and not est_a_venir(voyage)
    return int(note) if valable else 0


def lire_commentaire(voyage: dict) -> str:
    """Donne le commentaire d'un voyage, ou un texte vide."""

    return str(voyage.get("commentaire") or "").strip()


def separer_voyages(voyages: dict, jour: date | None = None) -> tuple[dict, dict]:
    """Sépare les voyages déjà commencés de ceux à venir, dans le même ordre."""

    faits, a_venir = {}, {}
    for clef, voyage in voyages.items():
        (a_venir if est_a_venir(voyage, jour) else faits)[clef] = voyage
    return faits, a_venir


# 2 -- Voyages lus dans un fichier ---------------------------------------------


## 2.1 -- Détection du type d'un YAML chargé -----------------------------------


def detecter_type_yaml(dictionnaire: dict):
    """
    Détermine le type d'un dictionnaire issu d'un YAML chargé.

    Retourne True pour un format de voyages, ``granu_1`` ou ``granu_2``
    selon la hiérarchie des destinations, et False pour un dictionnaire vide.
    """

    # Cas 1 : le dictionnaire est vide
    if not dictionnaire:
        return False

    # Cas 2 : le dictionnaire est au bon format
    if all(cle.startswith("voyage_") for cle in dictionnaire.keys()):
        return True

    # Cas 3 : le dictionnaire correspond à un des deux anciens dictionnaires
    for pays, liste_div in dictionnaire.items():
        for div in liste_div:
            if div not in list(hierarchie_par_pays.get(pays, {}).keys()):
                return "granu_2"

    return "granu_1"


## 2.2 -- Profil complet -------------------------------------------------------


def separer_profil(contenu: dict) -> tuple[dict, dict]:
    """
    Sépare les voyages d'un fichier des réglages du profil.

    Les réglages sont vides si le fichier ne contient que des voyages.
    """

    if "dictionnaire_voyages" not in (contenu or {}):
        return contenu, {}

    reglages = dict(contenu)
    return reglages.pop("dictionnaire_voyages") or {}, reglages


## 2.3 -- Voyages des anciennes versions ---------------------------------------


def moderniser_voyages(voyages: dict) -> dict:
    """
    Renvoie les voyages avec les noms de clefs actuels.

    Les versions précédentes rangeaient les lieux dans ``region`` et ``dep``. Un
    voyage déjà au format actuel est renvoyé tel quel.
    """

    resultat = {}
    for clef, voyage in voyages.items():
        if any(ancienne in (voyage or {}) for ancienne in ANCIENNES_CLEFS):
            voyage = dict(voyage)
            for ancienne, actuelle in ANCIENNES_CLEFS.items():
                lieux = voyage.pop(ancienne, None)
                voyage[actuelle] = voyage.get(actuelle) or lieux or {}
        resultat[clef] = voyage
    return resultat


## 2.4 -- Voyages absents d'un profil ------------------------------------------


def _identite(voyage: dict) -> tuple:
    """Donne ce qui distingue un voyage : son nom, ses dates et ses lieux."""

    lieux = {
        (granu, pays, lieu)
        for granu in ("granu_1", "granu_2")
        for pays, liste in (voyage.get(granu) or {}).items()
        for lieu in liste or [None]
    }
    return (
        voyage.get("nom"),
        str(voyage.get("date_debut") or "")[:10],
        str(voyage.get("date_fin") or "")[:10],
        bool(voyage.get("lieu_de_vie")),
        frozenset(lieux),
    )


def voyages_absents(importes: list[dict], presents: dict) -> list[dict]:
    """
    Renvoie les voyages importés que le profil ne contient pas encore.

    Un voyage déjà présent garde donc ses compagnons, sa note et son commentaire.
    Un voyage en double dans le fichier reste en double.
    """

    deja = Counter(_identite(voyage) for voyage in presents.values())
    absents = []
    for voyage in importes:
        identite = _identite(voyage)
        if deja[identite]:
            deja[identite] -= 1
        else:
            absents.append(voyage)
    return absents


# 3 -- Créer l'identifiant d'un voyage -----------------------------------------


## 3.1 -- Fonction de renvoi de l'identifiant formaté du voyage ----------------


def identifiant_voyage(n: int, longueur: int):
    """Formate un numéro de voyage avec un préfixe et des zéros de remplissage."""

    return f"voyage_{n:0{longueur}d}"


## 3.2 -- Sélection de l'identifiant automatique et formatage ------------------


def voyage_id(voyages: dict, clef: str | None, longueur: int):
    """
    Retourne la clé fournie ou génère le prochain identifiant de voyage.

    Sans clé fournie, le numéro suivant est déduit du dernier identifiant
    existant après tri.
    """

    if clef is not None:
        return clef
    else:
        clefs_actu = sorted(list(voyages.keys()))

        if not clefs_actu:
            return identifiant_voyage(n=1, longueur=longueur)
        else:

            return identifiant_voyage(
                n=int(re.search(r"\d+$", clefs_actu[-1]).group()) + 1,
                longueur=longueur,
            )


# 4 -- Tri de l'ordre des voyages ----------------------------------------------


def trier_voyages(
    dictionnaire: dict,
    tri: Literal["nom", "date", "clef"],
    date_max: bool = True,
) -> List[str]:
    """
    Trie les voyages selon le nom, les dates ou la clé.

    Les dates manquantes sont remplacées par des bornes de date pour le tri,
    sans modifier le dictionnaire d'origine. Un lieu de vie passe avant les voyages
    commencés le même jour, puisqu'il ouvre une période. Retourne les clés triées.
    """

    # Copie du dictionnaire
    dict_temp = dictionnaire.copy()

    # Définir l'ordre des critères de tri
    if tri == "nom":
        criteres_tri = ["nom", "date_debut", "date_fin", "clef"]
    elif tri == "date":
        criteres_tri = ["date_debut", "rang", "date_fin", "nom", "clef"]
    else:  # tri == "clef"
        criteres_tri = ["clef"]

    # Préparer les données : remplacer None par date.max et ajouter la clé
    voyages_prepares = []
    for id_voyage, infos in dict_temp.items():
        infos = infos.copy()  # Éviter de modifier l'original
        infos["date_debut"] = infos.get("date_debut") or (
            date.max if date_max else date.min
        )
        infos["date_fin"] = infos.get("date_fin") or (
            date.max if date_max else date.min
        )
        infos["clef"] = id_voyage
        infos["rang"] = 0 if infos.get("lieu_de_vie") else 1
        voyages_prepares.append((id_voyage, infos))

    # Fonction de clé de tri
    def cle_tri(item):
        id_voyage, infos = item
        return tuple(
            (
                datetime.strptime(infos[criteres], "%Y-%m-%d").date()
                if criteres in ["date_debut", "date_fin"]
                and isinstance(infos[criteres], str)
                else infos[criteres]
            )
            for criteres in criteres_tri
        )

    # Renvoi des clefs triées
    return [id_voyage for id_voyage, _ in sorted(voyages_prepares, key=cle_tri)]


def trier_noms(nom: str) -> str:
    """Donne la clef de tri d'un nom, sans tenir compte des accents.

    « Émirats arabes unis » se range ainsi avec les E, et non après les Z.
    """

    return "".join(
        lettre
        for lettre in unicodedata.normalize("NFKD", str(nom).casefold())
        if not unicodedata.combining(lettre)
    )


# 5 -- Opérations sur les destinations et voyages ------------------------------


def creer_liste_destinations(dict_regions: dict, dict_dep: dict) -> list:
    """
    Prépare les dictionnaires de régions et de départements.

    Retire des régions les pays présents dans les départements et convertit
    les dictionnaires vides en None dans la liste retournée.
    """

    # Stabilisation
    dict_regions = dict_regions or {}
    dict_dep = dict_dep or {}

    # Suppression des pays présents dans les départements
    dict_regions = {
        pays: regions for pays, regions in dict_regions.items() if pays not in dict_dep
    }

    # Renvoi
    return [dict_regions or None, dict_dep or None]


# 6 -- Transformer les destinations en dictionnaire de voyages -----------------


def destinations_vers_voyages(
    regions: dict, departements: dict, langue: str, longueur_id_voyage
):
    """
    Convertit les régions et départements en voyages individuels.

    Un voyage est créé pour chaque pays avec un identifiant automatique.
    """

    # Initialisation du résultat
    voyages_temp = {}

    # Régions
    if regions:
        for pays in list(regions.keys()):
            voyages_temp[
                voyage_id(
                    voyages=voyages_temp,
                    clef=None,
                    longueur=longueur_id_voyage,
                )
            ] = creer_voyage(
                nom=None,
                date_deb=None,
                date_fin=None,
                compagnons=None,
                regions={pays: regions.get(pays)},
                departements={},
                langue=langue,
            )

    # Départements
    if departements:
        for pays in list(departements.keys()):
            voyages_temp[
                voyage_id(
                    voyages=voyages_temp,
                    clef=None,
                    longueur=longueur_id_voyage,
                )
            ] = creer_voyage(
                nom=None,
                date_deb=None,
                date_fin=None,
                compagnons=None,
                regions={},
                departements={pays: departements.get(pays)},
                langue=langue,
            )

    # Renvoi
    return voyages_temp


# 7 -- Comptage des voyages ----------------------------------------------------


## 7.1 -- Même granularité -----------------------------------------------------


def compter_occurences_destinations_une_granu(dict_voyages: dict, granu: int):
    """
    Compte les occurrences des destinations selon la granularité demandée.

    ``granu=0`` compte par pays, ``granu=1`` par région et ``granu=2`` par
    département. Retourne un DataFrame trié par nombre d'occurrences
    décroissant.
    """
    compteur_temp = Counter()

    for voyage in dict_voyages.values():

        # Comptage par pays
        if granu == 0:
            for niveau in ("granu_1", "granu_2"):
                if niveau not in voyage:
                    continue

                for pays in voyage[niveau].keys():
                    compteur_temp[pays] += 1

        # Comptage par région
        elif granu == 1:
            if "granu_1" not in voyage:
                continue

            for pays, regions in voyage["granu_1"].items():
                for region in regions:
                    compteur_temp[(pays, region)] += 1

        # Comptage par département
        elif granu == 2:
            if "granu_2" not in voyage:
                continue

            for pays, deps in voyage["granu_2"].items():
                for dep in deps:
                    compteur_temp[(pays, dep)] += 1

    # Conversion en DataFrame
    if granu == 0:
        df = pd.DataFrame(
            [(pays, n) for pays, n in compteur_temp.items()], columns=["pays", "N"]
        )

    else:
        df = pd.DataFrame(
            [(pays, lieu, n) for (pays, lieu), n in compteur_temp.items()],
            columns=["pays", "subdivision", "N"],
        )

    return df.sort_values("N", ascending=False).reset_index(drop=True)


## 7.2 -- Départements vers régions --------------------------------------------


def compter_occurrences_regions_depuis_departements(
    dict_voyages: dict, df_superficie: pd.DataFrame
):
    """
    Compte le nombre de voyages contenant chaque région à partir des
    départements visités.

    Si plusieurs départements d'une même région sont visités lors d'un
    même voyage, la région n'est comptée qu'une seule fois.

    Renvoie un DataFrame avec les colonnes :
        - pays
        - subdivision (région)
        - N
    """

    # Test de granularité
    assert isid(df=df_superficie, colonnes=["name_0", "name_2"], blabla=1)

    compteur = Counter()

    for voyage in dict_voyages.values():

        if "granu_2" not in voyage:
            continue

        for pays, deps in voyage["granu_2"].items():

            regions = (
                pd.DataFrame(
                    {
                        "pays": pays,
                        "subdivision": deps,
                    }
                )
                .merge(
                    df_superficie,
                    left_on=["pays", "subdivision"],
                    right_on=["name_0", "name_2"],
                    how="left",
                )["name_1"]
                .dropna()
                .unique()
            )

            for region in regions:
                compteur[(pays, region)] += 1

    return pd.DataFrame(
        [(pays, region, n) for (pays, region), n in compteur.items()],
        columns=["pays", "subdivision", "N"],
    )


# 8 -- Fonction de calcul du nombre de pays visités par continent --------------


def table_pays_visites(
    dict_granu: dict,
    continents: dict,
    palette: dict,
    a_supprimer: dict | None = None,
):
    """
    Construit la table des pays visités par continent.

    Applique les exclusions et la palette fournies, puis indique pour chaque
    pays s'il figure parmi les destinations du voyage.
    """

    continents = continents.copy()
    if a_supprimer is None:
        a_supprimer = {
            "Africa": [
                "French Southern Territories",
                "Portugal",
                "Saint Helena, Ascension and Tris",
                "Spain",
            ],
            "Asia": [
                "Akrotiri and Dhekelia",
                "Armenia",
                "Azerbaijan",
                "Cyprus",
                "Egypt",
                "Georgia",
                "Northern Cyprus",
                "Turkey",
            ],
            "Oceania": ["Indonesia"],
            "North America": [
                "United States Minor Outlying Isl",
                "Grenada",
            ],
            "South America": [
                "Bonaire, Sint Eustatius and Saba",
                "Panama",
            ],
        }

    # Suppression du Moyen-Orient
    if "Middle East" in continents:
        del continents["Middle East"]

    # Suppression doublons
    continents = {
        continent: [
            pays for pays in liste_pays if pays not in a_supprimer.get(continent, [])
        ]
        for continent, liste_pays in continents.items()
    }

    # Récupération des pays visités
    pays_visites = set(
        list((dict_granu.get("granu_1") or {}).keys())
        + list((dict_granu.get("granu_2") or {}).keys())
    )

    # Création de la table
    lignes = []
    for continent, liste_pays in continents.items():

        # Couleur du continent
        couleur_temp = palette.get(continent, None)

        for pays in sorted(liste_pays):

            if pays == "Caspian Sea":
                continue

            lignes.append(
                {
                    "continent": continent,
                    "pays": pays,
                    "visite": pays in pays_visites,
                    "couleur": couleur_temp if couleur_temp else "#000000",
                }
            )

    # Mise au format DataFrame
    df_temp = pd.DataFrame(lignes)

    # Test de granularité
    assert isid(df=df_temp, colonnes="pays", blabla=0)

    # Renvoi
    return df_temp
