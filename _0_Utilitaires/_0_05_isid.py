################################################################################
# Projet de cartes de voyage                                                   #
# _0_Utilitaires/                                                              #
# 0.5 – Fonction testant si une table est isid                                 #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


import pandas as pd

from _0_Utilitaires._0_23_journal import journal


# 1 -- Fonction isid -----------------------------------------------------------


def isid(df: pd.DataFrame, colonnes: str | list, blabla: int):
    """Vérifie l'unicité des lignes selon un ensemble de colonnes.

    Args:
        df: Table à examiner.
        colonnes: Colonne ou liste de colonnes formant la clé.
        blabla: 0 ne dit rien, 1 note les doublons dans le journal, 2 affiche
            toujours les effectifs et 3 les lignes en double.

    Returns:
        bool: True si aucune duplication n'est détectée, False sinon.
    """
    vals_uniques = len(df.drop_duplicates(subset=colonnes))
    len_df = len(df)
    # keep=False marque toutes les occurrences d'un doublon.
    doublons_id = df.duplicated(subset=colonnes, keep=False)

    effectifs = f"Lignes : {len_df}, valeurs uniques de {colonnes} : {vals_uniques}"

    if blabla == 1 and vals_uniques != len_df:
        journal.error("Doublons dans une table. %s", effectifs)
    elif blabla == 2:
        print(effectifs)
    elif blabla == 3:
        print(df[doublons_id])

    return doublons_id.sum() == 0
