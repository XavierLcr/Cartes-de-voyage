################################################################################
# Projet de cartes de voyage                                                   #
# _0_Utilitaires                                                               #
# 0.19 – Lieux de vie, et distance de chaque voyage au lieu de vie du moment   #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from collections import Counter
from datetime import date

import numpy as np

from _0_Utilitaires._0_01_fonctions_generales import distance_haversine

# Façons de choisir le point de départ d'un voyage, gardées avec le voyage
MODE_UNIQUE = "lieu_de_vie_unique"
MODE_PERIODE = "lieu_de_vie_a_cette_date"
MODE_SANS_DATE = "lieu_de_vie_sans_date"
MODE_PROCHE = "lieu_de_vie_le_plus_proche_dans_le_temps"
MODE_PLUS_VISITE = "lieu_le_plus_visite"


# 1 -- Voyages et lieux de vie -------------------------------------------------


def est_lieu_de_vie(voyage: dict) -> bool:
    """Indique si l'élément est un lieu de vie, et non un voyage."""

    return bool(voyage.get("lieu_de_vie"))


def garder_voyages(voyages: dict) -> dict:
    """Retire les lieux de vie d'un dictionnaire de voyages."""

    return {k: v for k, v in voyages.items() if not est_lieu_de_vie(v)}


def lieux_du_voyage(voyage: dict) -> list:
    """
    Donne les lieux d'un voyage : triplets (pays, granularité, lieu).

    Comme ailleurs dans l'application, les départements d'un pays l'emportent sur
    ses régions. Le lieu vaut None si seul le pays est connu.
    """

    departements = voyage.get("granu_2") or {}
    regions = {
        pays: lieux
        for pays, lieux in (voyage.get("granu_1") or {}).items()
        if not departements.get(pays)
    }

    return [
        (pays, granularite, lieu)
        for granularite, dictionnaire in (
            ("granu_1", regions),
            ("granu_2", departements),
        )
        for pays, lieux in dictionnaire.items()
        for lieu in lieux or [None]
    ]


# 2 -- Choix du point de départ ------------------------------------------------


def lire_dates(voyage: dict) -> tuple | None:
    """
    Donne les dates de début et de fin, ou None sans date de début.

    Sans date de fin, l'élément est en cours : sa période ne se termine jamais.
    """

    try:
        debut = date.fromisoformat(str(voyage.get("date_debut"))[:10])
    except ValueError:
        return None

    try:
        fin = date.fromisoformat(str(voyage.get("date_fin"))[:10])
    except ValueError:
        fin = date.max

    return debut, max(debut, fin)


def choisir_lieu_de_vie(voyage: dict, lieux_de_vie: dict) -> tuple:
    """
    Choisit le lieu de vie d'où part un voyage : couple (mode, identifiant).

    1. S'il n'y en a qu'un, c'est lui, avec ou sans dates.
    2. Sinon, celui où l'on vivait le jour du départ. Sans date de fin, on y vit
       toujours. Si plusieurs se chevauchent, le dernier où l'on s'est installé.
    3. Sinon, le lieu de vie sans date, qui sert pour toutes les autres périodes.
    4. Sinon, le plus proche dans le temps.
    """

    if len(lieux_de_vie) == 1:
        return MODE_UNIQUE, next(iter(lieux_de_vie))

    dates = {clef: lire_dates(lieu) for clef, lieu in lieux_de_vie.items()}
    periodes = {clef: periode for clef, periode in dates.items() if periode}
    sans_date = [clef for clef, periode in dates.items() if not periode]
    depart = (lire_dates(voyage) or (None,))[0]

    # À égalité, l'élément ajouté le plus récemment l'emporte.
    def installation(clef):
        return periodes[clef][0], clef

    if depart is not None:
        en_cours = [k for k, (debut, fin) in periodes.items() if debut <= depart <= fin]
        if en_cours:
            return MODE_PERIODE, max(en_cours, key=installation)

    if sans_date:
        return MODE_SANS_DATE, max(sans_date)

    # Un voyage sans date part du dernier lieu de vie.
    if depart is None:
        return MODE_PROCHE, max(periodes, key=installation)

    def ecart(clef):
        debut, fin = periodes[clef]
        return max((debut - depart).days, (depart - fin).days)

    plus_petit = min(map(ecart, periodes))
    return MODE_PROCHE, max(
        (k for k in periodes if ecart(k) == plus_petit), key=installation
    )


def lieu_le_plus_visite(voyages: dict) -> tuple | None:
    """
    Donne le lieu le plus visité du pays le plus visité.

    À égalité, le pays où l'on a vu le plus de lieux l'emporte, puis l'ordre
    alphabétique : le choix reste ainsi le même d'une fois à l'autre.
    """

    lieux = [set(lieux_du_voyage(voyage)) for voyage in voyages.values()]
    pays = Counter(nom for voyage in lieux for nom in {lieu[0] for lieu in voyage})
    if not pays:
        return None

    n_lieux = Counter(lieu[0] for lieu in set().union(*lieux))
    favori = min(pays, key=lambda nom: (-pays[nom], -n_lieux[nom], nom))
    compte = Counter(lieu for voyage in lieux for lieu in voyage if lieu[0] == favori)

    return min(compte, key=lambda lieu: (-compte[lieu], lieu[2] is None, str(lieu[2])))


# 3 -- Distances ---------------------------------------------------------------


def position(lieu: tuple, centres: dict) -> tuple | None:
    """Donne la latitude et la longitude d'un lieu, en radians."""

    pays, granularite, nom = lieu
    infos = centres.get(pays)
    if infos is None:
        return None

    latitude, longitude = infos[granularite].get(nom, infos["centre"])
    return np.radians(latitude), np.radians(longitude)


def distance_maximale(departs: list, arrivees: list) -> int | None:
    """
    Mesure la distance, en km, jusqu'au lieu le plus éloigné.

    Elle part du lieu de départ le plus proche, s'il y en a plusieurs.
    """

    if not (departs and arrivees):
        return None

    # Sans la compilation de Numba, bien plus longue que ces quelques calculs
    mesurer = distance_haversine.py_func

    return round(
        max(
            min(float(mesurer(*depart, *arrivee)) for depart in departs)
            for arrivee in arrivees
        )
    )


# 4 -- Mise à jour des voyages -------------------------------------------------


def references_manquantes(voyages: dict) -> bool:
    """Indique si un voyage n'a pas encore de point de départ."""

    return any("reference" not in voyage for voyage in voyages.values())


def actualiser_references(voyages: dict, centres: dict) -> None:
    """
    Note dans chaque voyage son point de départ et sa distance.

    Le dictionnaire `reference` d'un voyage contient :
    - mode     : façon dont le point de départ a été choisi ;
    - voyage   : identifiant du lieu de vie, ou None ;
    - lieu     : [pays, granularité, lieu] le plus visité, sans aucun lieu de vie ;
    - distance : distance du lieu le plus éloigné, en km.
    Il vaut None pour un lieu de vie.
    """

    lieux_de_vie = {k: v for k, v in voyages.items() if est_lieu_de_vie(v)}
    par_defaut = None if lieux_de_vie else lieu_le_plus_visite(voyages)

    def positions(lieux):
        return [p for p in (position(lieu, centres) for lieu in lieux) if p]

    departs = {
        clef: positions(lieux_du_voyage(lieu)) for clef, lieu in lieux_de_vie.items()
    }
    departs[None] = positions([par_defaut] if par_defaut else [])

    for voyage in voyages.values():

        if est_lieu_de_vie(voyage):
            voyage["reference"] = None
            continue

        mode, clef = MODE_PLUS_VISITE, None
        if lieux_de_vie:
            mode, clef = choisir_lieu_de_vie(voyage, lieux_de_vie)

        voyage["reference"] = {
            "mode": mode,
            "voyage": clef,
            "lieu": list(par_defaut) if par_defaut else None,
            "distance": distance_maximale(
                departs[clef], positions(lieux_du_voyage(voyage))
            ),
        }
