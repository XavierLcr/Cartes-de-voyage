################################################################################
# Projet de cartes de voyage                                                   #
# _2_Préparation/_2_2_application/2_2_1_traductions/                           #
# 2.2.1.1 – Fichier de traduction des paramètres                               #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


import os, sys

sys.path.append(os.getcwd())

from constantes import (
    direction_donnees_traductions,
    direction_donnees_autres,
    dictionnaire_arriere_plans,
    liste_ambiances,
    liste_couleurs,
    liste_langues,
    modeles_google,
)
from _0_Utilitaires._0_1_fonctions_utiles_gen import ouvrir_fichier, exporter_fichier
from _0_Utilitaires._0_15_dates import formater_temps_actuel
from _0_Utilitaires._0_22_traduction_gemini import (
    anomalies_traduction,
    doublons_traductions,
    garder_traductions_saines,
    traduire_textes,
)

from clefs_et_mots_de_passe import clef_api_gemini

# « --tout » retraduit aussi ce qui l'est déjà, par exemple avec un meilleur modèle
TOUT_REFAIRE = "--tout" in sys.argv

# Paramètres à traduire, et sens de chaque libellé quand il peut être mal compris
PARAMETRES = {
    "granularite": (
        ["Pays", "Région", "Département", "Amusant", "Régions", "Départements"],
        "niveau de découpage des cartes",
        {
            "Région": "subdivision administrative d'un pays",
            "Régions": "subdivisions administratives d'un pays",
            "Département": "subdivision administrative d'une région, comme les "
            "départements français ; jamais un service d'entreprise ou d'université. "
            "Le mot doit être différent de celui de « Région »",
            "Départements": "pluriel de « Département », même mot",
            "Amusant": "niveau choisi au hasard, pour s'amuser",
        },
    ),
    "themes_cartes": (
        list(liste_ambiances),
        "ambiance des couleurs d'une carte",
        {
            "Douceur": "couleurs douces ; ni gentillesse, ni goût sucré",
            "Fluorescent": "couleurs fluo",
            "Pastel": "couleurs pastel",
            "Sans restrictions": "toutes les couleurs sont permises",
        },
    ),
    "teintes_couleurs": (
        list(liste_couleurs),
        "nom poétique d'une palette de couleurs",
        {
            "Arc en ciel": "le phénomène météorologique",
            "Arcadie": "l'Arcadie de la Grèce antique",
            "Champ de lavande": "la plante",
            "Couleurs du drapeau": "drapeau du pays représenté par la carte",
            "Couleurs du drapeau (nuances)": "dégradés des couleurs du drapeau ; "
            "garder les parenthèses",
            "Crépuscule": "la tombée du jour",
            "Fantaisie": "imagination, originalité",
            "Nuit d’encre": "nuit très noire, noire comme l'encre",
            "Printemps": "la saison",
            "Teintes bohèmes": "style bohème, pas la région de Bohême",
            "Terre": "le sol, la terre que l'on cultive ; pas la planète",
            "Écailles de sirène": "écailles de la queue d'une sirène, créature "
            "marine ; ni balance, ni alarme",
        },
    ),
    "arrière_plans": (
        list(dictionnaire_arriere_plans),
        "couleur du fond d'une carte ; les bleus doivent tous avoir un nom différent",
        {},
    ),
}


# 1 -- Fonctions ---------------------------------------------------------------


## 1.1 -- Passage d'un classement par langue à un classement par texte ---------


def inverser(dictionnaire: dict) -> dict:
    """Transforme {a: {b: valeur}} en {b: {a: valeur}}."""

    resultat = {}
    for a, sous_dictionnaire in dictionnaire.items():
        for b, valeur in sous_dictionnaire.items():
            resultat.setdefault(b, {})[a] = valeur

    return resultat


## 1.2 -- Export des deux fichiers ---------------------------------------------


def exporter():
    """Enregistre les traductions et le nombre d'appels du jour."""

    exporter_fichier(
        objet=param_traduits,
        direction_fichier=direction_donnees_traductions,
        nom_fichier="parametres_cartes_traduction.yaml",
        sort_keys=True,
    )
    exporter_fichier(
        objet=api_dict,
        direction_fichier=direction_donnees_autres,
        nom_fichier="appels_api_par_jour.yaml",
        sort_keys=True,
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


## 2.2 -- Fichier de paramètres déjà traduits ----------------------------------


param_traduits = ouvrir_fichier(
    direction_fichier=direction_donnees_traductions,
    nom_fichier="parametres_cartes_traduction.yaml",
    defaut={},
    afficher_erreur="Fichier YAML des traductions des paramètres non trouvé.",
)


# 3 -- Traductions -------------------------------------------------------------


for nom_bouton, (textes, contexte, precisions) in PARAMETRES.items():

    print(nom_bouton)

    # Les textes et les langues retirés de l'application ne sont pas gardés ; les
    # traductions anormales non plus, pour être redemandées
    traductions = {
        texte: garder_traductions_saines(
            texte=texte, traductions=par_langue, langues=liste_langues
        )
        for texte, par_langue in inverser(param_traduits.get(nom_bouton, {})).items()
        if texte in textes
    }

    # Le français est la langue d'origine
    for texte in textes:
        traductions.setdefault(texte, {})["français"] = texte

    traductions = traduire_textes(
        textes=textes,
        traductions=traductions,
        langues=liste_langues,
        modeles=modeles_google,
        clef_api=clef_api_gemini,
        appels_du_jour=appels_du_jour,
        consigne="Ces textes sont de courts libellés de menus.",
        contextes={
            texte: (
                f"{contexte} : {precisions[texte]}" if texte in precisions else contexte
            )
            for texte in textes
        },
        tout_refaire=TOUT_REFAIRE,
    )

    param_traduits[nom_bouton] = inverser(traductions)
    exporter()


# 4 -- Contrôles ---------------------------------------------------------------


for nom_bouton, par_langue in param_traduits.items():
    for langue, traductions in par_langue.items():

        # L'application retrouve un paramètre par sa traduction : deux libellés
        # identiques dans une même liste enregistreraient le mauvais choix
        for traduction, textes in doublons_traductions(traductions).items():
            print(f"❌ {nom_bouton} > {langue} : {textes} donnent « {traduction} »")

        for texte, traduction in traductions.items():
            for anomalie in anomalies_traduction(texte, traduction, langue):
                print(f"❌ {nom_bouton} > {langue} > {texte} : {anomalie}")
