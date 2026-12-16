################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_4_Icones_pays                                                #
# 4.4.000 – Script de récupération de l'icône d'un pays                        #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


import importlib
import pkgutil
import re

from functools import lru_cache

from _4_Interface import _4_4_Icones_pays

# Dossier contenant les icônes
PACKAGE_ICONES = _4_4_Icones_pays


# 1 -- Fonctions utiles --------------------------------------------------------


def normaliser_nom_pays(nom: str) -> str:
    """Normalise un nom de pays pour retrouver son module."""
    nom = nom.lower().strip()
    nom = re.sub(r"[^a-z0-9]+", "_", nom)
    return nom.strip("_")


# 2 -- Récupération de la fonction ---------------------------------------------


@lru_cache(maxsize=None)
def charger_icone_pays(nom_pays: str):
    """
    Charge dynamiquement la fonction de dessin associée à un pays.

    Retourne None si aucune icône n'est disponible.
    """

    nom_temp = normaliser_nom_pays(nom_pays)

    # Recherche du module correspondant
    for module_info in pkgutil.iter_modules(PACKAGE_ICONES.__path__):

        correspondance = re.fullmatch(
            r"_4_4_\d+_(.+)",
            module_info.name,
        )

        if correspondance is None:
            continue

        nom_module = correspondance.group(1)

        if nom_module != nom_temp:
            continue

        # Import dynamique du module
        module = importlib.import_module(
            f"{PACKAGE_ICONES.__name__}.{module_info.name}"
        )

        # Récupération de la fonction de dessin
        fonction = getattr(
            module,
            f"draw_{nom_temp}_icon",
            None,
        )

        return fonction

    return None
