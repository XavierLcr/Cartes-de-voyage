################################################################################
# Projet de cartes de voyage                                                   #
# _0_Utilitaires                                                               #
# 0.22 – Traduction par lots avec Gemini, et contrôle des traductions          #
################################################################################


# Réservé aux scripts de _2_Préparation : l'application ne doit pas l'importer.


# 0 -- Initialisation ----------------------------------------------------------


import json
import re
import textwrap
import time
import unicodedata
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor, as_completed

from _0_Utilitaires._0_15_dates import sleep_n_fois

# Un lot s'arrête à la première de ces deux limites
TEXTES_PAR_LOT = 12
CARACTERES_PAR_LOT = 600

# Attente maximale d'une réponse, en secondes
DELAI_MAXIMAL = 600

# Alphabets attendus ; une langue absente de la liste s'écrit en alphabet latin
ALPHABETS = {
    "arabe": {"ARABIC"},
    "arménien": {"ARMENIAN"},
    "bengali": {"BENGALI"},
    "birman": {"MYANMAR"},
    "bulgare": {"CYRILLIC"},
    "coréen": {"HANGUL"},
    "géorgien": {"GEORGIAN"},
    "grec": {"GREEK"},
    "grec ancien": {"GREEK"},
    "hindi": {"DEVANAGARI"},
    "japonais": {
        "CJK",
        "HIRAGANA",
        "KATAKANA",
        "KATAKANA-HIRAGANA",
        "IDEOGRAPHIC",
    },
    "kazakh": {"CYRILLIC"},
    "kirghize": {"CYRILLIC"},
    "macédonien": {"CYRILLIC"},
    "mandarin standard": {"CJK"},
    "mongol": {"CYRILLIC"},
    "népalais": {"DEVANAGARI"},
    "ourdou": {"ARABIC"},
    "pachto": {"ARABIC"},
    "persan": {"ARABIC"},
    "russe": {"CYRILLIC"},
    "tadjik": {"CYRILLIC"},
    "tamoul": {"TAMIL"},
    "thaï": {"THAI"},
    "tibétain": {"TIBETAN"},
    "ukrainien": {"CYRILLIC"},
}

# Mots qui restent en alphabet latin dans toutes les langues
MOTS_LATINS = re.compile(
    r"mes voyages|google|gmail|windows|ollama|internet|yaml|e-?mail|\bAI\b|</?b>",
    flags=re.IGNORECASE,
)

# Points finaux des différentes écritures
POINTS_FINAUX = ".。।։။۔"


# 1 -- Contrôle des traductions ------------------------------------------------


## 1.1 -- Alphabet d'un texte --------------------------------------------------


def alphabets_du_texte(texte: str) -> set:
    """Donne les alphabets des lettres d'un texte (LATIN, CYRILLIC, CJK...)."""

    return {
        unicodedata.name(lettre, "INCONNU").split(" ")[0]
        for lettre in MOTS_LATINS.sub("", texte)
        if unicodedata.category(lettre).startswith("L")
        and unicodedata.name(lettre, "")[:8] not in ("MODIFIER", "FEMININE")
    }


## 1.2 -- Mise au propre d'une traduction --------------------------------------


def nettoyer_traduction(texte: str, traduction):
    """Retire les espaces en trop et le point final que le texte n'a pas."""

    if not isinstance(traduction, str):
        return traduction

    traduction = traduction.strip()
    # L'interface ajoute elle-même le point final
    if not texte.endswith((".", "…")) and not traduction.endswith(".."):
        traduction = traduction.rstrip(POINTS_FINAUX).strip()

    return traduction


## 1.3 -- Anomalies d'une traduction -------------------------------------------


def anomalies_traduction(texte: str, traduction, langue: str) -> list:
    """Liste les anomalies visibles d'une traduction ; liste vide si tout va bien."""

    if not isinstance(traduction, str) or not traduction.strip():
        return ["vide"]

    anomalies = []

    if traduction != nettoyer_traduction(texte, traduction):
        anomalies.append("espaces ou point final en trop")

    intrus = alphabets_du_texte(traduction) - ALPHABETS.get(langue, {"LATIN"})
    if intrus:
        anomalies.append(f"alphabet inattendu : {', '.join(sorted(intrus))}")

    for balise in ("<b>", "</b>"):
        if texte.count(balise) != traduction.count(balise):
            anomalies.append(f"balise {balise} perdue ou ajoutée")

    # Une phrase recopiée du français n'a pas été traduite
    if langue != "français" and traduction == texte and len(texte.split()) >= 4:
        anomalies.append("identique au français")

    return anomalies


## 1.4 -- Tri des traductions existantes ---------------------------------------


def garder_traductions_saines(texte: str, traductions: dict, langues: list) -> dict:
    """Met au propre les traductions d'un texte et écarte celles qui sont anormales."""

    propres = {
        langue: nettoyer_traduction(texte, traduction)
        for langue, traduction in traductions.items()
        if langue in langues
    }

    return {
        langue: traduction
        for langue, traduction in propres.items()
        if not anomalies_traduction(texte, traduction, langue)
    }


## 1.5 -- Traductions identiques -----------------------------------------------


def doublons_traductions(traductions: dict) -> dict:
    """Regroupe les textes différents qui ont reçu la même traduction."""

    groupes = defaultdict(list)
    for texte, traduction in traductions.items():
        groupes[traduction].append(texte)

    return {k: v for k, v in groupes.items() if len(v) > 1}


# 2 -- Préparation des demandes ------------------------------------------------


## 2.1 -- Textes à traduire ----------------------------------------------------


def langues_manquantes(textes: list, traductions: dict, langues: list) -> dict:
    """Donne, pour chaque texte incomplet, les langues à traduire."""

    resultat = {}
    for texte in dict.fromkeys(textes):
        deja_fait = traductions.get(texte) or {}
        manquantes = [langue for langue in langues if not deja_fait.get(langue)]
        if manquantes:
            resultat[texte] = manquantes

    return resultat


## 2.2 -- Découpage en lots ----------------------------------------------------


def creer_lots(manquantes: dict, langues: list, langues_par_lot: int = 0) -> list:
    """
    Découpe les textes en lots : couples (textes, langues demandées).

    Les textes presque complets sont traités à part, pour ne pas redemander
    toutes les langues quand il n'en manque que quelques-unes. `langues_par_lot`
    limite aussi le nombre de langues par lot : les réponses sont plus rapides et
    mélangent moins les langues, mais il faut plus d'appels.
    """

    seuil = len(langues) / 2
    groupes = [
        {k: v for k, v in manquantes.items() if len(v) > seuil},
        {k: v for k, v in manquantes.items() if len(v) <= seuil},
    ]

    lots = []
    for groupe in groupes:
        lot = []
        for texte in groupe:
            if lot and (
                len(lot) >= TEXTES_PAR_LOT
                or sum(map(len, lot)) + len(texte) > CARACTERES_PAR_LOT
            ):
                lots.append(lot)
                lot = []
            lot.append(texte)
        if lot:
            lots.append(lot)

    pas = langues_par_lot or len(langues)
    resultat = []
    for lot in lots:
        demandees = [i for i in langues if any(i in manquantes[t] for t in lot)]
        resultat.extend(
            (lot, demandees[i : i + pas]) for i in range(0, len(demandees), pas)
        )

    return resultat


## 2.3 -- Demande envoyée au modèle --------------------------------------------


def creer_prompt(textes: list, langues: list, consigne: str, contextes: dict) -> str:
    """Rédige la demande de traduction d'un lot de textes."""

    liste_textes = {
        str(i): {"texte": texte, "contexte": contextes.get(texte, "")}
        for i, texte in enumerate(textes, start=1)
    }

    return f"""
Tu traduis une application de bureau, « Mes Voyages », qui crée des cartes
géographiques des lieux visités par l'utilisateur. {consigne}

Textes, en français sauf indication contraire :
{json.dumps(liste_textes, ensure_ascii=False, indent=1)}

Langues : {json.dumps(langues, ensure_ascii=False)}

Règles :
- Traduis chaque texte dans chaque langue, de façon naturelle et concise.
- Le contexte sert à lever les ambiguïtés : ne le traduis pas.
- « Carte » désigne une carte géographique, jamais une carte à jouer, de
  paiement ou de visite.
- Vouvoie l'utilisateur dans les langues où c'est l'usage pour un logiciel.
- Écris chaque langue dans son écriture courante : kurde en kurmandji latin,
  serbo-croate, ouzbek et turkmène en alphabet latin, kazakh, kirghize, mongol
  et tadjik en cyrillique, mandarin en caractères simplifiés.
- Garde tels quels Mes Voyages, Google, Gmail, Windows, Ollama, YAML et les
  balises HTML.
- Pas de point final si le texte n'en a pas.
- N'invente jamais un mot.

Renvoie uniquement un objet JSON : les numéros des textes en clefs, puis pour
chacun un objet dont les clefs sont exactement les noms de langues fournis.
Exemple : {{"1": {{"anglais": "Maps", "allemand": "Karten"}}}}
"""


# 3 -- Traduction --------------------------------------------------------------


## 3.1 -- Envoi d'un lot -------------------------------------------------------


def demander_lot(client, modele: str, prompt: str) -> dict:
    """Envoie une demande et décode la réponse."""

    config = {"response_mime_type": "application/json", "max_output_tokens": 65000}

    # Traduire demande peu de réflexion, qui rallonge beaucoup l'attente ; ce
    # réglage n'existe pas pour les modèles Gemma
    if modele.startswith("gemini"):
        config["thinking_config"] = {"thinking_level": "low"}

    reponse = client.models.generate_content(
        model=modele, contents=prompt, config=config
    )

    return json.loads(reponse.text)


## 3.2 -- Traduction de tous les textes ----------------------------------------


def traduire_textes(
    textes: list,
    traductions: dict,
    langues: list,
    modeles: list,
    clef_api: str,
    appels_du_jour: dict,
    consigne: str = "",
    contextes: dict | None = None,
    apres_lot=None,
    original_permis: bool = False,
    tout_refaire: bool = False,
) -> dict:
    """
    Complète `traductions` ({texte: {langue: traduction}}) avec Gemini.

    Les modèles sont essayés dans l'ordre, sans dépasser leur quota du jour ;
    `appels_du_jour` ({modèle: nombre}) est mis à jour sur place. `apres_lot` est
    appelée après chaque lot reçu, pour enregistrer sans attendre la fin.
    `original_permis` accepte un texte laissé tel quel, pour les noms de pays dont
    la traduction n'est pas certaine. `tout_refaire` redemande aussi les
    traductions existantes ; chacune reste en place tant que la nouvelle n'est pas
    reçue et contrôlée.
    """

    import google.genai

    client = google.genai.Client(
        vertexai=False,
        api_key=clef_api,
        http_options={"timeout": DELAI_MAXIMAL * 1000},
    )

    # Traductions acquises, qui ne seront plus demandées
    acquises = {
        texte: {
            langue: traduction
            for langue, traduction in traductions.get(texte, {}).items()
            if not tout_refaire or langue == "français"
        }
        for texte in textes
    }

    for modele in modeles:
        nom = modele["modèle"]

        manquantes = langues_manquantes(textes, acquises, langues)

        lots = creer_lots(
            manquantes, langues, langues_par_lot=modele.get("langues_par_appel", 0)
        )

        # Chaque lot envoyé compte dans le quota du jour
        permis = max(0, modele["limite_appels_jour"] - appels_du_jour.get(nom, 0))
        if len(lots) > permis:
            print(f"{nom} : {len(lots)} lots à traduire, {permis} appels permis.")

        # Les lots partent ensemble, au rythme permis par minute
        with ThreadPoolExecutor(max_workers=max(1, len(lots))) as executeur:
            demandes = {}
            for lot, langues_lot in lots[:permis]:
                # Inutile d'insister si Google annonce un quota épuisé
                if any(
                    d.done() and "RESOURCE_EXHAUSTED" in str(d.exception())
                    for d in demandes
                ):
                    print(f"{nom} : quota épuisé selon Google.")
                    break

                debut = time.time()
                appels_du_jour[nom] = appels_du_jour.get(nom, 0) + 1
                demandes[
                    executeur.submit(
                        demander_lot,
                        client=client,
                        modele=nom,
                        prompt=creer_prompt(
                            textes=lot,
                            langues=langues_lot,
                            consigne=consigne,
                            contextes=contextes or {},
                        ),
                    )
                ] = (lot, langues_lot)
                if len(demandes) < len(lots[:permis]):
                    sleep_n_fois(n=modele["limite_appels_minute"], time_ref=debut)

            for demande in as_completed(demandes):
                lot, langues_lot = demandes[demande]
                print(f"{nom} : lot « {textwrap.shorten(lot[0], width=50)} »")

                try:
                    recu = demande.result()
                except Exception as e:
                    print(f"    Erreur : {str(e)[:120]}")
                    # Un modèle surchargé n'a rien décompté
                    if "UNAVAILABLE" in str(e):
                        appels_du_jour[nom] -= 1
                    continue

                for i, texte in enumerate(lot, start=1):
                    par_langue = recu.get(str(i))
                    if not isinstance(par_langue, dict):
                        print(f"    Texte absent de la réponse : {texte[:50]}")
                        continue

                    for langue in langues_lot:
                        if langue not in manquantes[texte]:
                            continue

                        traduction = nettoyer_traduction(texte, par_langue.get(langue))

                        # Une traduction anormale sera redemandée
                        anomalies = anomalies_traduction(texte, traduction, langue)
                        if original_permis and traduction == texte:
                            anomalies = []
                        if anomalies:
                            print(
                                f"    Refusé ({langue}) : {', '.join(anomalies)} : "
                                f"{traduction}"
                            )
                        else:
                            traductions.setdefault(texte, {})[langue] = traduction
                            acquises[texte][langue] = traduction

                if apres_lot is not None:
                    apres_lot()

    reste = langues_manquantes(textes, acquises, langues)
    if reste:
        print(f"{len(reste)} texte(s) encore à compléter : relancer le script.")

    return traductions
