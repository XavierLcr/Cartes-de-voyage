################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_1_Onglets/onglet_4/onglet_4_5                                #
# Onglet 4.5.1 – Voyages, lieux de vie, altitudes et placement                 #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from __future__ import annotations

import math
from dataclasses import dataclass
from datetime import date, timedelta
from operator import attrgetter

import numpy as np

from _0_Utilitaires._0_07_fonctions_voyages import date_fin_effective
from _0_Utilitaires._0_19_lieux_de_vie import (
    est_lieu_de_vie,
    garder_voyages,
    lieux_du_voyage,
    lire_dates,
)

# Engins, selon la durée du voyage
BALLON = "ballon"
CERF_VOLANT = "cerf_volant"
MONTGOLFIERE = "montgolfiere"

# Plus longs voyages, en jours, d'un ballon et d'un cerf-volant
JOURS_BALLON = 1
JOURS_CERF_VOLANT = 7

# Limites des étages du ciel, en km, et part du ciel laissée à chacun
LIMITES_KM = (300, 1000, 3000)
PARTS_ETAGES = (0.23, 0.31, 0.24, 0.22)

# Distance au sommet du ciel : la moitié du tour de la Terre
DISTANCE_MAX = 20000


# 1 -- Voyages -----------------------------------------------------------------


@dataclass(frozen=True, slots=True)
class Voyage:
    """
    Voyage daté, prêt à être dessiné.

    fin : dernier jour du voyage, ou aujourd'hui s'il est en cours.
    distance : distance du lieu le plus éloigné, en km, ou None si on l'ignore.
    depart : nom du lieu de vie d'où l'on est parti, s'il est connu.
    """

    clef: str
    nom: str
    debut: date
    fin: date
    en_cours: bool
    distance: int | None
    depart: str | None
    pays: str | None

    @property
    def jours(self) -> int:
        return (self.fin - self.debut).days + 1

    @property
    def engin(self) -> str:
        """Engin qui représente le voyage, d'après sa durée."""

        if self.jours <= JOURS_BALLON:
            return BALLON
        return CERF_VOLANT if self.jours <= JOURS_CERF_VOLANT else MONTGOLFIERE


def lire_voyages(voyages: dict) -> list[Voyage]:
    """
    Prépare les voyages datés, dans l'ordre des départs.

    Les lieux de vie et les voyages sans date, ou aux dates invalides, sont écartés.
    """

    resultat = []

    for clef, voyage in garder_voyages(voyages).items():
        dates = lire_dates(voyage | {"date_fin": date_fin_effective(voyage)})
        if dates is None or dates[1] == date.max:
            continue

        reference = voyage.get("reference") or {}
        depart = voyages.get(reference.get("voyage")) or {}
        lieux = lieux_du_voyage(voyage)
        resultat.append(
            Voyage(
                clef=str(clef),
                nom=str(voyage.get("nom") or ""),
                debut=dates[0],
                fin=dates[1],
                en_cours=not voyage.get("date_fin"),
                distance=reference.get("distance"),
                depart=depart.get("nom"),
                pays=lieux[0][0] if lieux else None,
            )
        )

    return sorted(resultat, key=attrgetter("debut", "fin", "nom"))


def garder_periode(voyages: list[Voyage], debut: date, fin: date) -> list[Voyage]:
    """Garde les voyages dont un jour au moins est dans la période."""

    return [v for v in voyages if v.fin >= debut and v.debut <= fin]


# 2 -- Lieux de vie ------------------------------------------------------------


@dataclass(frozen=True, slots=True)
class Sejour:
    """
    Période pendant laquelle on n'a pas déménagé.

    debut, fin : premier et dernier jours, ou None si la période n'a pas de limite.
    nom : lieu de vie, ou None si on ne le connaît pas.
    rang : numéro du lieu, dans l'ordre des emménagements.
    """

    debut: date | None
    fin: date | None
    nom: str | None = None
    rang: int | None = None


def lire_sejours(voyages: dict) -> list[Sejour]:
    """
    Découpe le temps en séjours, du plus ancien au plus récent.

    Comme pour les distances, le dernier emménagement l'emporte si des périodes se
    chevauchent, et un lieu de vie sans date occupe toutes les autres périodes.
    """

    lieux = {k: v for k, v in voyages.items() if est_lieu_de_vie(v)}
    dates = {clef: lire_dates(lieu) for clef, lieu in lieux.items()}
    periodes = {clef: periode for clef, periode in dates.items() if periode}
    sans_date = max((k for k, periode in dates.items() if not periode), default=None)

    ordre = sorted(periodes, key=lambda clef: (periodes[clef][0], clef))
    rangs = {clef: i for i, clef in enumerate(ordre)} | {sans_date: len(ordre)}

    # Le lieu ne peut changer qu'à l'arrivée quelque part, ou au lendemain d'un départ
    jour = timedelta(days=1)
    changements = {debut for debut, _ in periodes.values()}
    changements |= {fin + jour for _, fin in periodes.values() if fin != date.max}
    bornes = [None, *sorted(changements), None]

    sejours = []
    for debut, suivant in zip(bornes, bornes[1:]):
        habites = [
            clef
            for clef in ordre
            if debut is not None and periodes[clef][0] <= debut <= periodes[clef][1]
        ]
        clef = habites[-1] if habites else sans_date
        sejour = Sejour(
            debut=debut,
            fin=suivant - jour if suivant else None,
            nom=str(lieux[clef].get("nom") or "") if clef else None,
            rang=rangs[clef] if clef else None,
        )
        if sejours and sejours[-1].rang == sejour.rang:
            sejour = Sejour(sejours[-1].debut, sejour.fin, sejour.nom, sejour.rang)
            sejours.pop()
        sejours.append(sejour)

    return sejours


# 3 -- Altitude ----------------------------------------------------------------


def altitude(distance: float | None) -> float:
    """
    Hauteur d'un engin dans le ciel, de 0 (au sol) à 1 (au sommet).

    Chaque étage a ses propres distances, de plus en plus étendues : les voyages
    lointains n'écrasent pas ceux des environs. Une distance inconnue reste au sol.
    """

    if not distance or distance <= 0:
        return 0.0

    bornes = (0, *LIMITES_KM, DISTANCE_MAX)
    distance = min(distance, DISTANCE_MAX)
    etage = sum(distance > limite for limite in LIMITES_KM)
    bas, haut = bornes[etage], bornes[etage + 1]
    part = math.log(distance / bas) / math.log(haut / bas) if etage else distance / haut
    return sum(PARTS_ETAGES[:etage]) + part * PARTS_ETAGES[etage]


def limites_etage(distance: float | None) -> tuple[float, float]:
    """Bas et haut de l'étage où se trouve une distance, de 0 à 1."""

    etage = sum((distance or 0) > limite for limite in LIMITES_KM)
    return sum(PARTS_ETAGES[:etage]), sum(PARTS_ETAGES[: etage + 1])


# 4 -- Placement ---------------------------------------------------------------


def ecarter(
    cibles: np.ndarray,
    demis: np.ndarray,
    bas: np.ndarray,
    haut: np.ndarray,
    n_pas: int | None = None,
) -> tuple[np.ndarray, float]:
    """
    Écarte les engins qui se chevauchent, sans trop les éloigner de leur place.

    cibles : place idéale de chaque engin (n × 2).
    demis : demi-largeur et demi-hauteur de chacun (n × 2).
    bas, haut : plus petites et plus grandes positions permises (n × 2).
    n_pas : nombre d'essais ; par défaut, moins nombreux s'il y a beaucoup d'engins.

    Renvoie les places, et la part de surface qui se chevauche encore.
    """

    n = len(cibles)
    places = np.clip(cibles, bas, haut)
    if n < 2:
        return places, 0.0

    if n_pas is None:
        n_pas = 160 if n <= 40 else 90
    somme = demis[:, None] + demis[None]
    libre = np.maximum(haut - bas, 1e-3)

    # Deux engins confondus partent chacun de leur côté, toujours le même
    ordre = np.sign(np.arange(n)[:, None] - np.arange(n)[None]).astype(float)

    def recouvrements(places):
        ecart = places[:, None] - places[None]
        trop = np.maximum(somme - np.abs(ecart), 0)
        trop[np.arange(n), np.arange(n)] = 0
        return ecart, np.where((trop > 0).all(axis=2, keepdims=True), trop, 0)

    for pas in range(n_pas):
        ecart, trop = recouvrements(places)
        sens = np.where(np.abs(ecart) > 1e-6, np.sign(ecart), ordre[..., None])

        # On s'écarte surtout dans la direction où il y a le moins à parcourir, et
        # où l'on a le droit de bouger
        cout = trop / (libre[:, None] + libre[None])
        total = cout.sum(axis=2, keepdims=True)
        poids = np.where(total > 0, 1 - cout / np.maximum(total, 1e-9), 0)
        poussee = (sens * trop * poids).sum(axis=1) * 0.30

        rappel = 0.05 * (1 - pas / n_pas)
        places = np.clip(places + poussee + rappel * (cibles - places), bas, haut)

    trop = recouvrements(places)[1].prod(axis=2).sum() / 2
    return places, float(trop / (4 * demis.prod(axis=1).sum()))


# 5 -- Graduations -------------------------------------------------------------


@dataclass(frozen=True, slots=True)
class Graduation:
    """
    Mois ou année de la poutre du temps.

    debut, fin : dates de ses deux encoches ; mois : None pour une année.
    """

    debut: date
    fin: date
    annee: int
    mois: int | None = None


def graduer_mois(debut: date, fin: date) -> list[Graduation]:
    """Donne tous les mois d'une période, même entamés."""

    indices = range(debut.year * 12 + debut.month - 1, fin.year * 12 + fin.month)
    return [
        Graduation(
            date(i // 12, i % 12 + 1, 1),
            date((i + 1) // 12, (i + 1) % 12 + 1, 1),
            i // 12,
            i % 12 + 1,
        )
        for i in indices
    ]


def graduer_annees(debut: date, fin: date) -> list[Graduation]:
    """Donne toutes les années d'une période, même entamées."""

    return [
        Graduation(date(annee, 1, 1), date(annee + 1, 1, 1), annee)
        for annee in range(debut.year, fin.year + 1)
    ]
