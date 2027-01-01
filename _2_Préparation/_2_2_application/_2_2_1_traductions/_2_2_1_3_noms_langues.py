################################################################################
# Projet de cartes de voyage                                                   #
# _2_Préparation/_2_2_application/_2_2_1_traductions                           #
# 2.2.1.3 – Traduction des noms de langues                                     #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


import os, sys

sys.path.append(os.getcwd())

from constantes import direction_donnees_traductions, liste_langues
from _0_Utilitaires._0_01_fonctions_generales import (
    ouvrir_fichier,
    exporter_fichier,
)
from _0_Utilitaires._0_13_modele_local import LLMClient
from _0_Utilitaires._0_22_traduction_gemini import anomalies_traduction


# 1 -- Fonctions ---------------------------------------------------------------


## 1.1 -- Fonction de création du prompt ---------------------------------------


def creer_prompt(langue: str):
    """Demande envoyée au modèle pour traduire le nom d'une langue."""

    prompt_temp = f"""
        Tu es un expert en langues du monde.

        Ta mission est de convertir un nom de langue écrit en français vers son nom dans cette langue (son endonyme).

        Règles :
        - Ne renvoie que le nom de la langue.
        - N'ajoute aucune explication.
        - N'ajoute aucune ponctuation.
        - N'ajoute aucune prononciation, translittération ou traduction.
        - Utilise l'écriture native lorsque la langue possède son propre alphabet.
        - Mets une majuscule uniquement lorsqu'elle est utilisée dans la langue concernée.

        Exemples :
        anglais → English
        allemand → Deutsch
        espagnol → Español
        français → français
        italien → Italiano
        grec → Ελληνικά
        russe → Русский
        japonais → 日本語
        coréen → 한국어
        chinois mandarin → 普通话
        ourdou → اردو
        persan → فارسی
        hindi → हिन्दी
        thaï → ไทย
        tibétain → བོད་སྐད།

        Langue française :
        {langue}

        Réponse :
        """

    return prompt_temp


## 1.2 -- Fonction de traduction des langues -----------------------------------


def creer_dictionnaire_langues(
    modele: str,
    liste_deja_existante: dict,
    liste_langues: list,
    blabla: bool = True,
):
    """
    Nom de chaque langue dans cette langue. Celles déjà connues ne sont pas redemandées.
    """

    resultat = liste_deja_existante or {}

    for i in sorted(liste_langues):

        if i not in list(resultat.keys()):

            if blabla:
                print(f"{i}")

            # Traduction
            try:
                llm_temp = LLMClient(
                    model=modele,
                    url="http://localhost:11434/api/generate",
                    timeout=300,
                    temperature=0,
                )
                llm_temp.set_prompt(prompt=creer_prompt(langue=i))
                resultat[i] = llm_temp.generate().strip(" .'\n")

            except Exception as e:
                print(f"Erreur : {e}")
                continue

    return resultat


# 2 -- Lecture des données -----------------------------------------------------


langues = ouvrir_fichier(
    direction_fichier=direction_donnees_traductions,
    nom_fichier="noms_langues_traduction.yaml",
    defaut={},
    afficher_erreur="Fichiers YAML des traductions des noms de langues non trouvé.",
)


# 3 -- Traduction --------------------------------------------------------------


langues_trad = creer_dictionnaire_langues(
    modele="mistral:7b",
    liste_deja_existante=langues,
    liste_langues=liste_langues,
    blabla=True,
)

# Langues retirées de l'application
langues_trad = {k: v for k, v in langues_trad.items() if k in liste_langues}

for langue, nom in langues_trad.items():
    for anomalie in anomalies_traduction(langue, nom, langue):
        print(f"❌ {langue} : {anomalie}")


# 4 -- Export ------------------------------------------------------------------


exporter_fichier(
    objet=langues_trad,
    direction_fichier=direction_donnees_traductions,
    nom_fichier="noms_langues_traduction.yaml",
    sort_keys=True,
)
