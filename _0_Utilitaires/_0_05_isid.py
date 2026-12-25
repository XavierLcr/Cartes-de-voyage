################################################################################
# Projet de cartes de voyage                                                   #
# _0_Utilitaires/                                                              #
# 0.5 – Fonction testant si une table est isid                                 #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


import pandas as pd


# 1 -- Fonction isid -----------------------------------------------------------


def isid(df: pd.DataFrame, colonnes: str | list, blabla: int):
    """Vérifie l'unicité des lignes selon un ensemble de colonnes.

    Args:
        df: Table à examiner.
        colonnes: Colonne ou liste de colonnes formant la clé.
        blabla: Mode d'affichage des diagnostics.

    Returns:
        bool: True si aucune duplication n'est détectée, False sinon.
    """
    # Le paramètre blabla contrôle les messages de diagnostic affichés.

    vals_uniques = len(df.drop_duplicates(subset=colonnes))
    len_df = len(df)
    # keep=False marque toutes les occurrences d'un doublon.
    doublons_id = df.duplicated(subset=colonnes, keep=False)

    if (blabla == 1 and vals_uniques != len_df) or blabla == 2:
        print(f"Valeurs uniques : {vals_uniques}" f"Lignes : {len_df}")
    elif blabla == 3:
        print(df[doublons_id])

    return doublons_id.sum() == 0
