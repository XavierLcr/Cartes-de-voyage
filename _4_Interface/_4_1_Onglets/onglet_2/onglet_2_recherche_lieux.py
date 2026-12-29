################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_1_Onglets/onglet_2                                           #
# Onglet 2 – Recherche d'un lieu dans tous les pays                            #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


import re
import unicodedata
from dataclasses import dataclass

import pandas as pd

# Colonnes de la hiérarchie, de la région à la commune
COLONNES_LIEUX = [f"name_{i}" for i in range(1, 6)]

ACCENTS = re.compile("[\u0300-\u036f]")


# 1 -- Fonctions utiles --------------------------------------------------------


def simplifier(texte: str) -> str:
    """Met un texte en minuscules et sans accents."""

    texte = texte.lower()
    if texte.isascii():
        return texte
    return ACCENTS.sub("", unicodedata.normalize("NFKD", texte))


def noter(nom: str, texte: str) -> int:
    """Note la ressemblance entre un nom et la recherche : 0 est la meilleure."""

    if nom == texte:
        return 0
    if nom.startswith(texte):
        return 1
    if f" {texte}" in nom or f"-{texte}" in nom:
        return 2
    return 3


# 2 -- Lieu trouvé -------------------------------------------------------------


@dataclass(frozen=True)
class LieuTrouve:
    """Région ou département à cocher, et nom qui a permis de le trouver."""

    pays: str
    clef: str  # "granu_1" pour une région, "granu_2" pour un département
    lieu: str
    region: str
    nom_trouve: str


# 3 -- Recherche ---------------------------------------------------------------


class RechercheLieux:
    """Cherche des lieux dans la hiérarchie complète, communes comprises.

    Une commune permet ainsi de retrouver sa région ou son département :
    « Angers » donne le Maine-et-Loire.
    """

    def __init__(self, df: pd.DataFrame, granularite_max_pays: dict):
        self.df = df
        self.granularite_max_pays = granularite_max_pays

        # Noms simplifiés de chaque ligne, préparés à la première recherche
        self._textes = None

    def _trouver_lignes(self, texte: str) -> list:
        """Donne la position des lignes dont un des noms contient le texte."""

        if self._textes is None:
            colonnes = [self.df[colonne].fillna("") for colonne in COLONNES_LIEUX]
            self._textes = [simplifier("\t".join(noms)) for noms in zip(*colonnes)]

        return [i for i, noms in enumerate(self._textes) if texte in noms]

    def lieux_du_pays(self, pays: str, texte: str = "") -> dict:
        """Donne les régions d'un pays et, pour chacune, ses départements."""

        texte = simplifier(texte.strip())
        df = self.df.iloc[self._trouver_lignes(texte)] if texte else self.df
        df = df.loc[df["name_0"] == pays, ["name_1", "name_2"]].drop_duplicates()

        resultat = {}
        for region, departement in zip(df["name_1"], df["name_2"]):
            resultat.setdefault(region, []).append(departement)

        return resultat

    def lieux_ailleurs(self, texte: str, pays_exclu: str, departements: bool) -> list:
        """Cherche dans les autres pays, du nom le plus ressemblant au moins.

        Les pays sans département sont toujours cherchés par région.
        """

        texte = simplifier(texte.strip())
        lignes = self._trouver_lignes(texte)
        df = self.df.iloc[lignes]

        trouves = {}
        for i, pays, *noms in zip(
            lignes, df["name_0"], *(df[colonne] for colonne in COLONNES_LIEUX)
        ):

            if pays == pays_exclu or pays not in self.granularite_max_pays:
                continue

            # Meilleur nom de la ligne, le plus général en cas d'égalité
            note, niveau = min(
                (noter(nom, texte), niveau)
                for niveau, nom in enumerate(self._textes[i].split("\t"))
                if texte in nom
            )

            par_departement = departements and self.granularite_max_pays[pays] >= 2
            lieu = LieuTrouve(
                pays=pays,
                clef="granu_2" if par_departement else "granu_1",
                lieu=noms[1] if par_departement else noms[0],
                region=noms[0],
                nom_trouve=noms[niveau],
            )

            # Un même lieu n'est gardé qu'une fois, avec son meilleur nom.
            identifiant = (lieu.pays, lieu.region, lieu.lieu)
            rang = (note, niveau, len(lieu.nom_trouve))
            if identifiant not in trouves or rang < trouves[identifiant][0]:
                trouves[identifiant] = (rang, lieu)

        return [
            lieu
            for _, lieu in sorted(
                trouves.values(), key=lambda x: (x[0], x[1].pays, x[1].lieu)
            )
        ]
