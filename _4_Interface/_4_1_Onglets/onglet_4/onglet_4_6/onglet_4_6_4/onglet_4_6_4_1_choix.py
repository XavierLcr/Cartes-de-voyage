################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_1_Onglets/onglet_4/onglet_4_6/onglet_4_6_4                   #
# Onglet 4.6.4.1 – Choix du souvenir du jour                                   #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from datetime import date
from hashlib import sha256

from _0_Utilitaires._0_19_lieux_de_vie import lieux_du_voyage, lire_dates


# 1 -- Souvenir ----------------------------------------------------------------


@dataclass(frozen=True)
class Souvenir:
    """
    Voyage à se rappeler, et le pays dont on montre la scène.

    Sans dates connues, ``debut`` et ``fin`` valent None.
    """

    pays: str
    nom: str
    debut: date | None = None
    fin: date | None = None


def pays_principal(voyage: dict) -> str | None:
    """Donne le pays où le voyage compte le plus de lieux."""

    pays = Counter(pays for pays, _, _ in lieux_du_voyage(voyage))
    return pays.most_common(1)[0][0] if pays else None


def est_un_anniversaire(debut: date, fin: date, jour: date) -> bool:
    """Indique si l'on était en voyage ce même jour, une année passée."""

    for annee in range(debut.year, min(fin.year, jour.year - 1) + 1):
        try:
            if debut <= jour.replace(year=annee) <= fin:
                return True
        except ValueError:
            pass  # 29 février d'une année ordinaire
    return False


# 2 -- Choix du jour -----------------------------------------------------------


def tirer(candidats: dict[str, Souvenir], jour: date) -> Souvenir:
    """
    Tire un souvenir au sort : toujours le même au cours d'une journée.

    Le pays est tiré avant le voyage, pour qu'un pays où l'on va souvent ne
    revienne pas chaque jour. Ajouter un voyage ne change pas les autres tirages.
    """

    def sort(nom: str) -> str:
        return sha256(f"{jour.isoformat()} {nom}".encode()).hexdigest()

    pays = min({souvenir.pays for souvenir in candidats.values()}, key=sort)
    clef = min((c for c, s in candidats.items() if s.pays == pays), key=sort)
    return candidats[clef]


def choisir_souvenir(voyages: dict, jour: date) -> Souvenir | None:
    """
    Choisit le souvenir du jour parmi des voyages, sans les lieux de vie.

    Un voyage fait ce même jour une année passée est préféré, puis n'importe quel
    voyage terminé, puis un voyage en cours ou sans date. Renvoie None s'il n'y a
    aucun voyage, ou s'ils sont tous à venir.
    """

    anniversaires, termines, autres = {}, {}, {}

    for clef, voyage in voyages.items():
        pays = pays_principal(voyage)
        if pays is None:
            continue

        nom, dates = voyage.get("nom") or "", lire_dates(voyage)
        if dates is None:
            autres[clef] = Souvenir(pays, nom)
            continue

        debut, fin = dates
        if fin < jour:
            termines[clef] = Souvenir(pays, nom, debut, fin)
            if est_un_anniversaire(debut, fin, jour):
                anniversaires[clef] = termines[clef]
        elif debut <= jour:
            autres[clef] = Souvenir(pays, nom)

    candidats = anniversaires or termines or autres
    return tirer(candidats, jour) if candidats else None
