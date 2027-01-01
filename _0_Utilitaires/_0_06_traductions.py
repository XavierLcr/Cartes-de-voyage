################################################################################
# Projet de cartes de voyage                                                   #
# _0_Utilitaires                                                               #
# 0.6 – Noms traduits des pays                                                 #
################################################################################


# 1 -- Fonction de récupération du nom d'un pays -------------------------------


def traduire_pays(pays: str, langue: str, referentiel: dict = {}):
    """Retourne la traduction d'un pays, ou son nom d'origine si elle est absente."""
    return referentiel.get(pays, {}).get(langue, pays)
