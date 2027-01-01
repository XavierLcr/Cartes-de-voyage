################################################################################
# Projet de cartes de voyage                                                   #
# _2_Préparation/_2_2_application                                              #
# 2.2.4 – Création du YAML de l'écriture des dates                             #
################################################################################


# Le référentiel public CLDR décrit la façon d'écrire « il y a 2 ans », « dans 12
# jours » ou « 3 – 12 mars » dans chaque langue. Ce script en tire ce dont
# l'application a besoin. Il n'est à relancer qu'en cas d'ajout d'une langue, après :
#     pip install babel


# 0 -- Initialisation ----------------------------------------------------------


import os
import re
import sys

import yaml

sys.path.append(os.getcwd())

import constantes
from _0_Utilitaires._0_15_dates import _locale_de_la_langue
from babel import Locale

ENTETE = """\
# Écriture des dates et des durées, créée par _2_2_4_creer_yaml_dates.py.
#
# - jour et periode : formats de date de Qt. Ceux d'une période dépendent de ce qui
#   change entre ses deux dates : l'année, le mois ou seulement le jour.
# - il_y_a et dans : la formule de « autres » vaut pour tous les nombres, sauf ceux des
#   exceptions.
#
# D'après CLDR, © Unicode, Inc. (licence Unicode-3.0,
# https://www.unicode.org/license.txt).

"""

# Unités de CLDR, et plus grand nombre utile à chacune
UNITES = {"annees": ("year", 99), "mois": ("month", 11), "jours": ("day", 31)}

# Dates du plus petit au plus grand élément, ou l'inverse
JOUR_D_ABORD = {
    "yMMMd": "d MMM y",
    "y": ["d MMM y – ", "d MMM y"],
    "M": ["d MMM – ", "d MMM y"],
    "d": ["d–", "d MMM y"],
}
ANNEE_D_ABORD = {
    "yMMMd": "y MMM d",
    "y": ["y MMM d – ", "y MMM d"],
    "M": ["y MMM d – ", "MMM d"],
    "d": ["y MMM d–", "d"],
}

# Langues dont CLDR ne donne pas les périodes, ou d'une façon peu lisible
DATES_ABSENTES = {
    "basque": ANNEE_D_ABORD,
    "corse": JOUR_D_ABORD,
    "malgache": JOUR_D_ABORD,
    "maltais": JOUR_D_ABORD,
    "mongol": {
        "yMMMd": "y 'оны' MMM'ын' d",
        "y": ["y 'оны' MMM'ын' d – ", "y 'оны' MMM'ын' d"],
        "M": ["y 'оны' MMM'ын' d – ", "MMM'ын' d"],
        "d": ["y 'оны' MMM'ын' d–", "d"],
    },
    "swahili": JOUR_D_ABORD,
    "tibétain": ANNEE_D_ABORD,
}

# Durées absentes de CLDR : formule générale, puis formule pour 1
DUREES_ABSENTES = {
    "past": {
        "corse": {
            "annees": ("{n} anni fà", "{n} annu fà"),
            "mois": ("{n} mesi fà", "{n} mese fà"),
            "jours": ("{n} ghjorni fà", "{n} ghjornu fà"),
        },
        "grec ancien": {
            "annees": ("πρὸ {n} ἐτῶν", "πρὸ {n} ἔτους"),
            "mois": ("πρὸ {n} μηνῶν", "πρὸ {n} μηνός"),
            "jours": ("πρὸ {n} ἡμερῶν", "πρὸ {n} ἡμέρας"),
        },
        "latin": {
            "annees": ("abhinc {n} annos", "abhinc {n} annum"),
            "mois": ("abhinc {n} menses", "abhinc {n} mensem"),
            "jours": ("abhinc {n} dies", "abhinc {n} diem"),
        },
        "malgache": {
            "annees": ("{n} taona lasa izay",) * 2,
            "mois": ("{n} volana lasa izay",) * 2,
            "jours": ("{n} andro lasa izay",) * 2,
        },
        "tibétain": {
            "annees": ("ལོ་ {n} སྔོན་ལ",) * 2,
            "mois": ("ཟླ་བ་ {n} སྔོན་ལ",) * 2,
            "jours": ("ཉིན་ {n} སྔོན་ལ",) * 2,
        },
    },
    "future": {
        "corse": {
            "annees": ("frà {n} anni", "frà {n} annu"),
            "mois": ("frà {n} mesi", "frà {n} mese"),
            "jours": ("frà {n} ghjorni", "frà {n} ghjornu"),
        },
        "grec ancien": {
            "annees": ("μετὰ {n} ἔτη", "μετὰ {n} ἔτος"),
            "mois": ("μετὰ {n} μῆνας", "μετὰ {n} μῆνα"),
            "jours": ("μετὰ {n} ἡμέρας", "μετὰ {n} ἡμέραν"),
        },
        "latin": {
            "annees": ("post {n} annos", "post {n} annum"),
            "mois": ("post {n} menses", "post {n} mensem"),
            "jours": ("post {n} dies", "post {n} diem"),
        },
        "malgache": {
            "annees": ("afaka {n} taona",) * 2,
            "mois": ("afaka {n} volana",) * 2,
            "jours": ("afaka {n} andro",) * 2,
        },
        "tibétain": {
            "annees": ("ལོ་ {n} རྗེས་ལ",) * 2,
            "mois": ("ཟླ་བ་ {n} རྗེས་ལ",) * 2,
            "jours": ("ཉིན་ {n} རྗེས་ལ",) * 2,
        },
    },
}


# 1 -- Formats de date ---------------------------------------------------------


def format_qt(modele: str) -> str:
    """Traduit un format de date de CLDR dans l'écriture de Qt."""

    # Les espaces fines manquent à certaines polices
    modele = modele.replace("\u2009", " ").replace("\u202f", "\u00a0")

    resultat = ""
    for texte, champ, autre in re.findall(r"'([^']*)'|([yMLd]+)|([^'])", modele):
        if champ:
            resultat += "yyyy" if champ[0] == "y" else champ.replace("L", "M")
        else:
            # Hors des guillemets, une lettre serait lue comme un champ
            resultat += re.sub(r"([A-Za-z]+)", r"'\1'", texte or autre)
    return resultat


def formats_de_date(langue: str, regles: Locale | None) -> dict:
    """Donne les formats d'un jour et d'une période, vides en l'absence de règles."""

    if regles is None:
        return {}

    periodes = DATES_ABSENTES.get(langue) or {
        "yMMMd": str(regles.datetime_skeletons["yMMMd"]),
        **regles.interval_formats["yMMMd"],
    }

    return {
        "jour": format_qt(periodes["yMMMd"]),
        "periode": {
            nom: [format_qt(modele) for modele in periodes[clef]]
            for nom, clef in (("annee", "y"), ("mois", "M"), ("jour", "d"))
        },
    }


# 2 -- Durées ------------------------------------------------------------------


def n_final(nombre: int) -> str:
    """Le n de « viru(n) » et « a(n) », en luxembourgeois : il dépend du son suivant."""

    # Un nombre se lit par ses unités, sauf les dizaines rondes
    chiffre = nombre % 10 if nombre % 10 else nombre // 10
    return "" if chiffre in (4, 5, 6, 7) else "n"


def formules(langue: str, regles: Locale | None, unite: str, sens: str) -> dict:
    """
    Donne la formule la plus courante, et celles des autres nombres.

    sens : « past » pour « il y a 2 ans », « future » pour « dans 2 ans ».
    """

    champ, maximum = UNITES[unite]
    nombres = {}
    for n in range(1, maximum + 1):
        if langue in DUREES_ABSENTES[sens]:
            formule = DUREES_ABSENTES[sens][langue][unite][n == 1]
        else:
            durees = regles._data["date_fields"][champ][sens]
            formule = durees.get(regles.plural_form(n)) or durees["other"]
            formule = formule.replace("(n)", n_final(n)).replace("{0}", "{n}")
            formule = formule.rstrip(".")
        nombres.setdefault(formule, []).append(n)

    courante = max(nombres, key=lambda formule: len(nombres[formule]))
    exceptions = {f: liste for f, liste in nombres.items() if f != courante}
    return {"autres": courante} | ({"exceptions": exceptions} if exceptions else {})


# 3 -- Création du fichier -----------------------------------------------------


def regles_de_la_langue(langue: str, nom_natif: str) -> Locale | None:
    """Règles de CLDR pour une langue de l'application."""

    locale = _locale_de_la_langue(langue, nom_natif)
    if locale is None:
        return None
    code = locale.name().split("_")[0]
    return Locale.parse("sr_Latn" if code == "sr" else code)


ecritures = {}
for langue, nom_natif in constantes.dict_langues_dispo.items():
    regles = regles_de_la_langue(langue, nom_natif)
    ecritures[langue] = formats_de_date(langue, regles) | {
        nom: {unite: formules(langue, regles, unite, sens) for unite in UNITES}
        for nom, sens in (("il_y_a", "past"), ("dans", "future"))
    }

chemin = os.path.join(
    constantes.direction_donnees_application, "ecriture_des_dates.yaml"
)
with open(chemin, "w", encoding="utf-8") as fichier:
    fichier.write(ENTETE)
    yaml.dump(
        ecritures,
        fichier,
        allow_unicode=True,
        default_flow_style=None,
        sort_keys=False,
        width=88,
    )
print(len(ecritures), "langues :", chemin)
