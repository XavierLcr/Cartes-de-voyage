################################################################################
# Projet de cartes de voyage                                                   #
# _2_Préparation/_2_2_application/2_2_1_traductions/                           #
# 2.2.1.2 – Fichier de traduction des pays et de l'interface                   #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


import os, sys

sys.path.append(os.getcwd())

from constantes import (
    direction_donnees_traductions,
    direction_donnees_autres,
    phrases_interface,
    liste_regions_monde,
    hierarchie_par_pays,
    liste_pays_groupes,
    modeles_conseilles_ollama,
    liste_langues,
    modeles_google,
)
from _0_Utilitaires._0_1_fonctions_utiles_gen import ouvrir_fichier, exporter_fichier
from _0_Utilitaires._0_15_dates import formater_temps_actuel
from _0_Utilitaires._0_22_traduction_gemini import (
    anomalies_traduction,
    garder_traductions_saines,
    traduire_textes,
)

from clefs_et_mots_de_passe import clef_api_gemini

# « --tout » retraduit aussi l'interface déjà traduite, par exemple avec un meilleur modèle
TOUT_REFAIRE = "--tout" in sys.argv


# 1 -- Fonctions ---------------------------------------------------------------


## 1.1 -- Export des trois fichiers --------------------------------------------


def exporter():
    """Enregistre les traductions et le nombre d'appels du jour."""

    for objet, direction, nom in (
        (pays, direction_donnees_traductions, "noms_pays_traduction.yaml"),
        (interface, direction_donnees_traductions, "phrases_interface_traduction.yaml"),
        (api_dict, direction_donnees_autres, "appels_api_par_jour.yaml"),
    ):
        exporter_fichier(
            objet=objet, direction_fichier=direction, nom_fichier=nom, sort_keys=True
        )


# 2 -- Lecture des données -----------------------------------------------------


## 2.1 -- Appels API déjà effectués --------------------------------------------


api_dict = ouvrir_fichier(
    direction_fichier=direction_donnees_autres,
    nom_fichier="appels_api_par_jour.yaml",
    defaut={},
    afficher_erreur="Fichier YAML des appels API non trouvé.",
)
appels_du_jour = api_dict.setdefault(formater_temps_actuel(n=2), {})


## 2.2 -- Traductions des noms des pays ----------------------------------------


pays = ouvrir_fichier(
    direction_fichier=direction_donnees_traductions,
    nom_fichier="noms_pays_traduction.yaml",
    defaut={},
    afficher_erreur="Fichiers YAML des traductions des noms de pays non trouvé.",
)


## 2.3 -- Traductions de l'interface -------------------------------------------


interface = ouvrir_fichier(
    direction_fichier=direction_donnees_traductions,
    nom_fichier="phrases_interface_traduction.yaml",
    defaut={},
    afficher_erreur="Fichiers YAML des traductions des phrases de l'interface non trouvé.",
)


## 2.4 -- Liste des pays à traduire --------------------------------------------


## Monde
liste_pays = ["World Map", "World"]

# Continents
for continent in liste_regions_monde.keys():
    liste_pays.append(continent)
    if continent == "Middle East":
        liste_pays.append(f"Map of the {continent}")
    else:
        liste_pays.append(f"Map of {continent}")

# Pays regroupés
liste_pays.extend(gr["categorie"] for gr in liste_pays_groupes.values())

# Pays individuels
liste_pays.extend(list(hierarchie_par_pays.keys()))


## 2.5 -- Liste des phrases à traduire -----------------------------------------


# L'identifiant d'une phrase dit au modèle où elle apparaît
contextes = {}
for identifiant, phrase in phrases_interface.items():
    contextes.setdefault(phrase, []).append(identifiant)
contextes = {phrase: ", ".join(ids) for phrase, ids in contextes.items()}
contextes |= dict.fromkeys(
    modeles_conseilles_ollama, "catégorie de modèles d'intelligence artificielle"
)

# Les phrases et les langues retirées de l'application ne sont pas gardées ; les
# traductions anormales non plus, pour être redemandées
interface = {
    phrase: garder_traductions_saines(
        texte=phrase, traductions=interface.get(phrase, {}), langues=liste_langues
    )
    # Le français est la langue d'origine
    | {"français": phrase}
    for phrase in contextes
}


# 3 -- Traductions -------------------------------------------------------------


options = {
    "langues": liste_langues,
    "modeles": modeles_google,
    "clef_api": clef_api_gemini,
    "appels_du_jour": appels_du_jour,
    "apres_lot": exporter,
}

# Pays
pays = traduire_textes(
    textes=sorted(set(liste_pays)),
    traductions=pays,
    consigne=(
        "Les textes sont des noms anglais de pays, de territoires ou de groupes de "
        "pays. Si tu n'es pas certain d'un nom, garde le texte anglais."
    ),
    original_permis=True,
    **options,
)

# Interface
interface = traduire_textes(
    textes=list(contextes),
    traductions=interface,
    contextes=contextes,
    consigne=(
        "Les textes sont ceux de l'interface ; leur contexte est leur identifiant "
        "dans le code."
    ),
    tout_refaire=TOUT_REFAIRE,
    **options,
)


# 4 -- Export et contrôles -----------------------------------------------------


exporter()

for phrase, traductions in interface.items():
    for langue, traduction in traductions.items():
        for anomalie in anomalies_traduction(phrase, traduction, langue):
            print(f"❌ {phrase[:50]} > {langue} : {anomalie}")
