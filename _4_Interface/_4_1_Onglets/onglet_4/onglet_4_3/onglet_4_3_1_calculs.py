################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_1_Onglets/onglet_4/onglet_4_3                                #
# Onglet 4.3.1 – Calcul des suggestions de destinations                        #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from typing import NamedTuple

import numba
import numpy as np
import pandas as pd
from PyQt6.QtCore import pyqtSignal, QObject


from _0_Utilitaires._0_01_fonctions_generales import (
    distance_haversine,
)
from _0_Utilitaires._0_23_journal import journal, signaler_erreur
from _0_Utilitaires._0_05_isid import isid
from _0_Utilitaires._0_07_voyages import (
    compter_occurences_destinations_une_granu,
    compter_occurrences_regions_depuis_departements,
    lire_note,
    separer_voyages,
)

# Poids d'un voyage selon ses étoiles. Sans note, il compte comme trois étoiles.
POIDS_ETOILES = {0: 1, 1: 0.25, 2: 0.5, 3: 1, 4: 1.5, 5: 2}


# 1 -- Fonctions ---------------------------------------------------------------


## 1.1 -- Fonction de comptage du nombre de visites par région -----------------


def nombre_visites_par_region(dict_voyages: dict, df_superficie: pd.DataFrame):
    """Combine les visites aux régions et aux départements.

    Les deux comptages sont fusionnés sur le couple pays/région. Une région
    présente dans un seul des comptages reçoit zéro pour l'autre contribution.
    """

    # Création des tables départementales et régionales
    df_temp = compter_occurences_destinations_une_granu(
        dict_voyages=dict_voyages, granu=1
    )
    df_dep = compter_occurrences_regions_depuis_departements(
        dict_voyages=dict_voyages, df_superficie=df_superficie
    )

    # Tests de granularité
    assert isid(df=df_temp, colonnes=["pays", "subdivision"], blabla=1)
    assert isid(df=df_dep, colonnes=["pays", "subdivision"], blabla=1)

    # Jointure des tables régionale et départementale
    df_temp = (
        df_temp.merge(
            right=df_dep, on=["pays", "subdivision"], how="outer", suffixes=("_1", "_2")
        )
        .reset_index(drop=False)
        .assign(
            N_1=lambda x: x["N_1"].fillna(0),
            N_2=lambda x: x["N_2"].fillna(0),
            # Un comptage vide, sans région ou sans département, n'a pas de type
            N=lambda x: (x["N_1"] + x["N_2"]).astype(float),
        )[
            # Sélection des variables
            ["pays", "subdivision", "N"]
        ]
    )

    # Renvoi
    return df_temp


## 1.2 -- Fonction d'appréciation des régions visitées -------------------------


def apprecier_regions(dict_voyages: dict, df_superficie: pd.DataFrame) -> pd.DataFrame:
    """
    Ajoute au nombre de visites de chaque région son appréciation.

    C'est la moyenne des poids de ses voyages, selon leurs étoiles.
    """

    # Les voyages de même poids sont comptés ensemble
    groupes = {}
    for clef, voyage in dict_voyages.items():
        poids = POIDS_ETOILES[lire_note(voyage)]
        groupes.setdefault(poids, {})[clef] = voyage

    comptages = [
        nombre_visites_par_region(groupe, df_superficie).assign(
            appreciation=lambda x, poids=poids: poids * x["N"]
        )
        for poids, groupe in groupes.items()
    ]
    return (
        pd.concat(comptages)
        .groupby(["pays", "subdivision"], as_index=False)[["N", "appreciation"]]
        .sum()
        .assign(appreciation=lambda x: x["appreciation"] / x["N"])
    )


## 1.3 -- Fonction de calcul des scores entre régions --------------------------


# La compilation prend plusieurs secondes : elle est gardée sur le disque d'un
# lancement à l'autre. Si distance_haversine change, supprimer __pycache__.
@numba.njit(parallel=True, nogil=True, cache=True)
def calculer_score_region(
    lats_visite,
    lons_visite,
    vals_visite,
    na_visite,
    superficie_visite,
    N_visite,
    appreciation_visite,
    lats_reste,
    lons_reste,
    vals_reste,
    na_reste,
    alpha,
    beta,
):
    """Calcule un score de similarité pour chaque région non visitée.

    Les latitudes et longitudes sont attendues en radians. Le score combine
    la proximité géographique et caractéristique, puis est normalisé par le
    poids total des régions visitées. Une région bien notée pèse plus.
    """
    n_reste = lats_reste.shape[0]
    n_visite = lats_visite.shape[0]
    scores = np.zeros(n_reste)
    pond_visite = (
        superficie_visite * N_visite**beta * appreciation_visite * (1 - na_visite)
    )
    pond_visite_total = np.sum(pond_visite) / 100

    # Sans visite ou sans poids positif, il n'y a pas de score à normaliser.
    if n_visite == 0 or pond_visite_total <= 0:
        return scores

    for i in numba.prange(n_reste):
        s = 0.0
        na_reste_i = 1 - na_reste[i]
        for j in range(n_visite):
            s += (
                # Un bon score est un score avec une faible norme
                (1 / (1 + np.linalg.norm(vals_reste[i] - vals_visite[j])))
                # Pondération par la distance
                / (
                    (
                        1
                        + distance_haversine(
                            lats_reste[i], lons_reste[i], lats_visite[j], lons_visite[j]
                        )
                    )
                    ** alpha
                )
                # Pondération par la superficie et les NA
                * pond_visite[j]
                * na_reste_i
            )

        scores[i] = s / pond_visite_total
    return scores


## 1.4 -- Fonction renvoyant les régions recommandées, à l'aide des scores -----


def calculer_recommandations(
    df_caracteristiques: pd.DataFrame,
    df_voyages: pd.DataFrame,
    top_n: int = 10,
    alpha: float = 1 / 3,
    beta: float = 1 / 3,
    par_pays: bool = False,
    n_par_pays: int = 3,
):
    """Classe les régions non visitées selon leur score de recommandation.

    ``top_n`` limite le nombre total de résultats. Si ``par_pays`` est vrai,
    au plus ``n_par_pays`` régions sont conservées pour chaque pays avant cette
    limitation globale. ``df_voyages`` donne le nombre de visites (N) et
    l'appréciation de chaque région visitée.
    """

    # Tests de granularité
    assert isid(df=df_caracteristiques, colonnes=["name_0", "name_1"], blabla=1)
    assert isid(df=df_voyages, colonnes=["pays", "subdivision"], blabla=1)

    # Ajout du nombre de visites à la table des caractéristiques
    df_temp = (
        df_caracteristiques.merge(
            right=df_voyages,
            left_on=["name_0", "name_1"],
            right_on=["pays", "subdivision"],
            how="left",
        )
        .assign(
            # Complétion des subdivisions sans visite
            N=lambda x: x["N"].fillna(0),
            appreciation=lambda x: x["appreciation"].fillna(1),
        )
        .drop(columns=["pays", "subdivision"])
    )

    # Séparer les colonnes
    mask_visite = df_temp["N"] > 0
    df_visite = df_temp[mask_visite]
    df_reste = df_temp[~mask_visite]

    # Extraire arrays NumPy
    cols_val = [
        c
        for c in df_temp.columns
        if c
        not in [
            "name_0",
            "name_1",
            "name_2",
            "latitude",
            "longitude",
            "superficie",
            "N",
            "appreciation",
            "population",
            "nombre_na",
        ]
    ]

    df_reste = (
        df_reste.assign(
            # Calcul des scores
            score_region=calculer_score_region(
                lats_visite=np.radians(df_visite["latitude"].to_numpy()),
                lons_visite=np.radians(df_visite["longitude"].to_numpy()),
                vals_visite=df_visite[cols_val].to_numpy(),
                na_visite=df_visite["nombre_na"].to_numpy(),
                superficie_visite=df_visite["superficie"].to_numpy(),
                N_visite=df_visite["N"].to_numpy(),
                appreciation_visite=df_visite["appreciation"].to_numpy(),
                lats_reste=np.radians(df_reste["latitude"].to_numpy()),
                lons_reste=np.radians(df_reste["longitude"].to_numpy()),
                vals_reste=df_reste[cols_val].to_numpy(),
                na_reste=df_reste["nombre_na"].to_numpy(),
                alpha=alpha,
                beta=beta,
            )
        )
        # Tri
        .sort_values("score_region", ascending=False)
    )

    # Limitation aux top pays (si souhaité) ; la table est déjà triée par score
    if par_pays:
        df_reste = df_reste.groupby("name_0", sort=False).head(n_par_pays)

    df_reste = (
        df_reste
        # Sélection du top des recommandations
        .nlargest(top_n, columns="score_region")
        # Sélection des colonnes
        .reset_index(drop=True)[
            ["name_0", "name_1", "latitude", "longitude", "superficie", "score_region"]
        ]
    )

    return df_reste


## 1.5 -- Traits des régions, comparés à ceux des régions visitées -------------


# Thèmes dans l'ordre de leurs icônes
THEMES = ("climat", "cuisines", "langues", "mer", "montagne", "richesse", "saison")

# Thèmes où une région a plusieurs valeurs, la principale en premier
THEMES_MULTIPLES = ("cuisines", "langues")

# Thèmes qui donnent un conseil, et non une ressemblance : toujours en couleurs
THEMES_CONSEILS = ("saison",)


class Trait(NamedTuple):
    """Trait d'une région, en couleurs s'il se retrouve dans une région visitée."""

    theme: str
    # None si la région n'a pas ce trait, ou s'il est inconnu
    valeur: object
    en_couleurs: bool


def comparer_traits(
    df_regions: pd.DataFrame, df_voyages: pd.DataFrame, df_traits: pd.DataFrame
) -> list[list[Trait]]:
    """
    Donne les traits de chaque région, toujours dans l'ordre des thèmes.

    Une cuisine ou une langue déjà rencontrée passe avant la principale.
    """

    traits = df_traits.set_index(["name_0", "name_1"])
    visites = df_voyages.loc[df_voyages["N"] > 0, ["pays", "subdivision"]]
    df_vus = traits[traits.index.isin(pd.MultiIndex.from_frame(visites))]
    vus = {
        theme: set(
            df_vus[theme].explode() if theme in THEMES_MULTIPLES else df_vus[theme]
        )
        for theme in THEMES
    }

    resultat = []
    for region in zip(df_regions["name_0"], df_regions["name_1"]):
        ligne = []
        for theme in THEMES:
            valeur = traits.at[region, theme]
            if theme in THEMES_MULTIPLES:
                communes = [element for element in valeur if element in vus[theme]]
                valeur = (*communes, *valeur, None)[0]
            # Ni mer ni montagne, ou richesse inconnue
            valeur = valeur or None
            en_couleurs = valeur is not None and (
                theme in THEMES_CONSEILS or valeur in vus[theme]
            )
            ligne.append(Trait(theme, valeur, en_couleurs))
        resultat.append(ligne)
    return resultat


# 2 -- Classe de calcul du tableau de recommandations --------------------------


class WorkerRecommandation(QObject):
    """Exécute les calculs de recommandations hors du thread graphique."""

    finished = pyqtSignal(object)  # Signal pour retourner le résultat

    def __init__(
        self,
        top_n: int,
        alpha: float,
        beta: float,
        df_caracteristiques: pd.DataFrame,
        df_traits: pd.DataFrame | None,
        df_superficie: pd.DataFrame,
        dict_voyages: dict,
        par_pays: bool,
        n_par_pays: int,
    ):
        """Mémorise les données et les paramètres nécessaires au calcul."""
        super().__init__()
        self.df_caracteristiques = df_caracteristiques
        self.df_traits = df_traits
        self.df_superficie = df_superficie
        self.dict_voyages = dict_voyages

        self.top_n = top_n
        self.alpha = alpha
        self.beta = beta
        self.par_pays = par_pays
        self.n_par_pays = n_par_pays

    def creer_df_recommandations(self):
        """Construit la table des visites puis celle des recommandations."""

        # Table de comptage des visites
        df_visites = apprecier_regions(
            dict_voyages=self.dict_voyages, df_superficie=self.df_superficie
        )

        # Table des recommandations
        df_temp = calculer_recommandations(
            df_caracteristiques=self.df_caracteristiques,
            df_voyages=df_visites,
            top_n=self.top_n,
            alpha=self.alpha,
            beta=self.beta,
            par_pays=self.par_pays,
            n_par_pays=self.n_par_pays,
        )

        # Traits à dessiner, aucun si leur table manque. Un voyage à venir évite de
        # suggérer ses lieux, mais ne dit encore rien de ce qui est connu.
        traits = [[] for _ in range(len(df_temp))]
        if self.df_traits is not None:
            faits, _ = separer_voyages(self.dict_voyages)
            traits = comparer_traits(
                df_regions=df_temp,
                df_voyages=nombre_visites_par_region(faits, self.df_superficie),
                df_traits=self.df_traits,
            )
        df_temp["traits"] = pd.Series(traits, dtype=object)

        # Renvoi
        return df_temp

    def calculer(self):
        """Calcule le résultat et l'émet via ``finished``.

        Sans voyage enregistré, ``None`` est émis pour vider l'affichage. Il
        l'est aussi en cas d'erreur, qui est signalée à l'utilisateur : sans
        signal, le bouton resterait bloqué.
        """
        resultat = None

        try:
            if self.dict_voyages:
                resultat = self.creer_df_recommandations()
        except Exception:
            journal.exception("Calcul des recommandations impossible")
            signaler_erreur("erreur_suggestions")

        self.finished.emit(resultat)
