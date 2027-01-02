################################################################################
# Projet de cartes de voyage                                                   #
# _0_Utilitaires                                                               #
# 0.4 – Nettoyage d'une table de données                                       #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


import re
import unicodedata

import pandas as pd

# Lettres qui ne se séparent pas de leur accent ou de leur barre
LETTRES = str.maketrans(
    {"ł": "l", "ø": "o", "đ": "d", "ð": "d", "ı": "i", "ə": "a", "æ": "ae", "œ": "oe"}
)


# 1 -- Remplacement des noms des pays dans une colonne -------------------------


### Dictionnaire de mapping ----------------------------------------------------


mapping_pays = {
    "Aland Islands": "Åland",
    "Argentina urban": "Argentina",
    "Bahamas, The": "Bahamas",
    "Bahamas, The ": "Bahamas",
    "The Bahamas": "Bahamas",
    "Bosnia-Herzegovina": "Bosnia and Herzegovina",
    "Brunei Darussalam": "Brunei",
    "Cape Verde": "Cabo Verde",
    "Central African Republic CAR": "Central African Republic",
    "Chili": "Chile",
    "Cocos (Keeling) Islands": "Cocos Islands",
    "Congo, Dem. Rep.": "Democratic Republic of the Congo",
    "Dem. Rep. Congo": "Democratic Republic of the Congo",
    "Congo Democratic Republic": "Democratic Republic of the Congo",
    "Congo, Democratic Republic of the": "Democratic Republic of the Congo",
    "Congo": "Republic of the Congo",
    "Congo Brazzaville": "Republic of the Congo",
    "Congo, Rep.": "Republic of the Congo",
    "Congo, Republic of the ": "Republic of the Congo",
    "Republic of Congo": "Republic of the Congo",
    "Cote d'Ivoire": "Côte d'Ivoire",
    "Ivory Coast": "Côte d'Ivoire",
    "Curacao": "Curaçao",
    "Czech Republic": "Czechia",
    "Egypt, Arab Rep.": "Egypt",
    "Eswatini": "Swaziland",
    "Faeroe Islands": "Faroe Islands",
    "FInland": "Finland",
    "Gambia, The": "Gambia",
    "The Gambia": "Gambia",
    "Guinea Bissau": "Guinea-Bissau",
    "Holy See": "Vatican City",
    "Hong Kong SAR, China": "Hong Kong",
    "Iran, Islamic Rep.": "Iran",
    "Korea, North": "North Korea",
    "Korea, Dem. People's Rep.": "North Korea",
    "Korea, Rep.": "South Korea",
    "Korea, South": "South Korea",
    "Kyrgyz Republic": "Kyrgyzstan",
    "Lao PDR": "Laos",
    "Lao": "Laos",
    "Macedonia": "North Macedonia",
    "Mexico": "México",
    "Micronesia, Fed. Sts.": "Micronesia",
    "Micronesia, Federated States of ": "Micronesia",
    "Federated States of Micronesia": "Micronesia",
    "Netherlands Antilles": "Bonaire, Sint Eustatius and Saba",
    "Northern Marianas": "Northern Mariana Islands",
    "Pitcairn": "Pitcairn Islands",
    "Puerto Rico (US)": "Puerto Rico",
    "Russian Federation": "Russia",
    "Reunion": "Réunion",
    "St. Martin (French part)": "Saint-Martin",
    "Sint Maarten (Dutch part)": "Sint Maarten",
    "Sao Tome and Principe": "São Tomé and Príncipe",
    "Sao Tome & Principe": "São Tomé and Príncipe",
    "Slovak Republic": "Slovakia",
    "Saint Barthelemy": "Saint-Barthélemy",
    "Saint Helena, Ascension, and Tristan da Cunha": "Saint Helena, Ascension and Tris",
    "St. Kitts and Nevis": "Saint Kitts and Nevis",
    "St. Lucia": "Saint Lucia",
    "St. Vincent and the Grenadines": "Saint Vincent and the Grenadines",
    "Syrian Arab Republic": "Syria",
    "Timor Leste": "Timor-Leste",
    "East Timor": "Timor-Leste",
    "Turkiye": "Turkey",
    "Turks & Caicos Islands": "Turks and Caicos Islands",
    "United States of America": "United States",
    "Venezuela, RB": "Venezuela",
    "Virgin Islands (U.S.)": "Virgin Islands, US",
    "U.S. Virgin Islands": "Virgin Islands, US",
    "Viet Nam": "Vietnam",
    "Wallis and Futuna Islands": "Wallis and Futuna",
    "West Bank and Gaza": "Palestine",
    "Palestinian territories": "Palestine",
    "State of Palestine": "Palestine",
    "Yemen, Rep.": "Yemen",
}


### Fonction générique de remplacement de valeurs dans une colonne -------------


def remplacer_valeurs_colonne(df, colonne, mapping):
    """
    Remplace les valeurs d'une colonne selon un dictionnaire.

    Args:
        df (pd.DataFrame): ton DataFrame
        colonne (str): nom de la colonne à modifier
        mapping (dict): dictionnaire {ancien_nom: nouveau_nom}

    Returns:
        pd.DataFrame: le DataFrame modifié
    """
    df[colonne] = df[colonne].replace(mapping)
    return df


# 2 -- Valeurs d'une colonne absentes d'une autre table ------------------------


def valeurs_contenues(df1: pd.DataFrame, col1: str, df2: pd.DataFrame, col2: str):
    """Retourne les valeurs uniques de la première table absentes de la seconde.

    Les valeurs de `df1[col1]` sont comparées à `df2[col2]`, puis triées.
    """

    return df1[~df1[col1].isin(df2[col2])][col1].drop_duplicates().sort_values()


# 3 -- Modifier les noms de colonnes avec des années ---------------------------


def nettoyer_nom_colonne(nom):
    """Nettoie un nom de colonne en conservant ses chiffres.

    Si le nom ne contient aucun chiffre, retourne le nom en minuscules.
    """
    chiffres = "".join(filter(str.isdigit, nom))
    return chiffres if chiffres else str.lower(nom)


# 4 -- Fonction de sélection de la dernière valeur existante -------------------


def derniere_valeur_valide_par_ligne(df: pd.DataFrame) -> pd.Series:
    """
    Retourne la dernière valeur valide pour chaque ligne,
    en ne considérant que les colonnes dont le nom est un nombre entier.

    Args:
        df (pd.DataFrame): DataFrame d'entrée.

    Returns:
        pd.Series: Série contenant la dernière valeur valide pour chaque ligne.
    """
    # Filtrer les colonnes dont le nom est un nombre entier
    colonnes_chiffrees = [col for col in df.columns if str(col).isdigit()]

    # Extraire uniquement ces colonnes
    df_chiffres = df[colonnes_chiffrees]

    # Appliquer la logique pour obtenir la dernière valeur valide par ligne
    return df_chiffres.apply(
        lambda row: (
            row[row.last_valid_index()] if row.last_valid_index() is not None else pd.NA
        ),
        axis=1,
    )


# 5 -- Rapprochement des noms de régions ---------------------------------------


def simplifier_nom(nom: str) -> str:
    """Réduit un nom à ses lettres et à ses chiffres, sans accents ni majuscules."""

    nom = unicodedata.normalize("NFKD", str(nom).casefold().translate(LETTRES))
    return re.sub(r"[^a-z0-9]", "", nom)


def accorder_regions(pays: pd.Series, regions: pd.Series, gdf) -> list:
    """Donne aux régions leur nom exact dans la table du GADM.

    « Durres » devient « Durrës ». Une région inconnue garde son nom.
    """

    noms = {
        (pays_gadm, simplifier_nom(region)): region
        for pays_gadm, region in zip(gdf["name_0"], gdf["name_1"])
    }
    return [
        noms.get((pays_i, simplifier_nom(region)), region)
        for pays_i, region in zip(pays, regions)
    ]
