################################################################################
# Projet de cartes de voyage                                                   #
# _6_Tests                                                                     #
# 6.2 – Voyages, lieux de vie, dates et recherche de lieux                     #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from datetime import date, timedelta

import pandas as pd
import pytest

import constantes
from _0_Utilitaires._0_07_voyages import (
    creer_voyage,
    date_fin_effective,
    destinations_vers_voyages,
    detecter_type_yaml,
    est_a_venir,
    lire_commentaire,
    lire_note,
    moderniser_voyages,
    separer_voyages,
    trier_noms,
    trier_voyages,
    voyage_id,
    voyages_absents,
)
from _0_Utilitaires._0_01_fonctions_generales import (
    ouvrir_fichier,
    voyages_vers_destinations,
)
from _0_Utilitaires._0_19_lieux_de_vie import (
    actualiser_references,
    choisir_lieu_de_vie,
    garder_voyages,
    lieux_du_voyage,
)
from _4_Interface._4_1_Onglets.onglet_2.onglet_2_04_recherche_lieux import (
    RechercheLieux,
)
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_3.onglet_4_3_1_calculs import (
    THEMES,
    apprecier_regions,
    calculer_recommandations,
    comparer_traits,
    WorkerRecommandation,
)
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_6.onglet_4_6_2.onglet_4_6_2_1_calculs import (
    departs_proches,
)
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_6.onglet_4_6_4.onglet_4_6_4_1_choix import (
    choisir_souvenir,
    est_un_anniversaire,
)


@pytest.fixture
def voyages(profils) -> dict:
    """Voyages et lieux de vie du profil complet."""

    return profils["Camille"]["dictionnaire_voyages"]


# 1 -- Création et tri ---------------------------------------------------------


def test_nom_automatique():
    """Un voyage sans nom prend celui de ses pays, dans la bonne langue."""

    voyage = creer_voyage(
        nom="",
        compagnons="Alix",
        date_deb=None,
        date_fin=None,
        regions={"Japan": ["Tokyo"]},
        departements={},
        langue="français",
    )
    assert voyage["nom"] == "Japon"
    assert voyage["compagnons"] == ["Alix"]


@pytest.mark.parametrize(
    "note, attendu",
    [(1, 1), (5, 5), (None, 0), (0, 0), (6, 0), (-1, 0), ("4", 0), (2.5, 0), ([], 0)],
)
def test_note(note, attendu):
    """Seules les notes de 1 à 5 étoiles comptent, et pas avant le départ."""

    assert lire_note({"note": note}) == attendu
    assert lire_note({"note": note, "date_debut": "2999-01-01"}) == 0
    assert lire_note({}) == 0


def test_commentaire():
    """Le commentaire est facultatif, même dans un ancien voyage."""

    assert lire_commentaire({"commentaire": " Superbe !\n"}) == "Superbe !"
    assert lire_commentaire({"commentaire": None}) == lire_commentaire({}) == ""


def test_identifiants():
    """Le nouvel identifiant suit le plus grand, même si d'autres sont supprimés."""

    assert voyage_id({}, clef=None, longueur=10) == "voyage_0000000001"
    voyages = {"voyage_0000000002": {}, "voyage_0000000011": {}}
    assert voyage_id(voyages, clef=None, longueur=10) == "voyage_0000000012"
    assert voyage_id(voyages, clef="voyage_0000000002", longueur=10) == (
        "voyage_0000000002"
    )


def test_tri(voyages):
    """Tri par date ou par nom ; les voyages sans date sont à la fin."""

    numeros = [int(clef[-2:]) for clef in trier_voyages(voyages, tri="date")]
    assert numeros == [1, 3, 2, 4, 7, 5, 6]

    noms = [voyages[clef]["nom"] for clef in trier_voyages(voyages, tri="nom")]
    assert noms == sorted(noms)


def test_tri_des_accents():
    """« Émirats » se range avec les E, et non après les Z."""

    assert sorted(["Zambie", "Émirats", "Espagne"], key=trier_noms) == [
        "Émirats",
        "Espagne",
        "Zambie",
    ]


def test_voyage_en_cours():
    """Sans date de fin, un voyage commencé dure jusqu'à aujourd'hui."""

    hier = (date.today() - timedelta(days=1)).isoformat()
    demain = (date.today() + timedelta(days=1)).isoformat()
    fin = {debut: date_fin_effective({"date_debut": debut}) for debut in (hier, demain)}
    assert fin == {hier: date.today().isoformat(), demain: demain}
    assert date_fin_effective({"date_debut": None}) is None


# 2 -- Destinations ------------------------------------------------------------


def test_destinations(voyages):
    """Les lieux de tous les voyages sont réunis, sans doublon."""

    destinations = voyages_vers_destinations(voyages)
    assert set(destinations["granu_1"]) == {
        "Japan",
        "Belgium",
        "Luxembourg",
        "Iceland",
        "Peru",
    }
    assert sorted(destinations["granu_2"]["France"]) == [
        "Finistère",
        "Ille-et-Vilaine",
        "Loire-Atlantique",
        "Morbihan",
    ]


def test_ancienne_version(profils):
    """Les listes de lieux des premières versions deviennent des voyages."""

    ancien = profils["Dominique"]
    voyages = destinations_vers_voyages(
        regions=ancien["dictionnaire_regions"],
        departements=ancien["dictionnaire_departements"],
        langue="français",
        longueur_id_voyage=10,
    )
    assert sorted(voyage["nom"] for voyage in voyages.values()) == [
        "France",
        "Norvège",
        "Portugal",
    ]

    destinations = voyages_vers_destinations(voyages)
    for granularite, nom in (("granu_1", "regions"), ("granu_2", "departements")):
        assert {
            pays: sorted(lieux) for pays, lieux in destinations[granularite].items()
        } == {
            pays: sorted(lieux) for pays, lieux in ancien[f"dictionnaire_{nom}"].items()
        }


def test_type_de_fichier_importe(voyages, profils):
    """L'import reconnaît les trois formes de fichier."""

    ancien = profils["Dominique"]
    assert detecter_type_yaml({}) is False
    assert detecter_type_yaml(voyages) is True
    assert detecter_type_yaml(ancien["dictionnaire_regions"]) == "granu_1"
    assert detecter_type_yaml(ancien["dictionnaire_departements"]) == "granu_2"


def test_voyages_anciens(voyages):
    """Les anciens noms region et dep deviennent granu_1 et granu_2."""

    assert moderniser_voyages(voyages) == voyages

    anciens = {
        "voyage_1": {"nom": "A", "region": {"Japan": ["Kyoto"]}, "dep": {}},
        "voyage_2": {"nom": "B", "region": None, "dep": {"France": ["Morbihan"]}},
        # Importé puis modifié : les lieux actuels l'emportent
        "voyage_3": {
            "nom": "C",
            "granu_1": {"Peru": ["Cusco"]},
            "region": {"Peru": []},
        },
    }
    assert moderniser_voyages(anciens) == {
        "voyage_1": {"nom": "A", "granu_1": {"Japan": ["Kyoto"]}, "granu_2": {}},
        "voyage_2": {"nom": "B", "granu_1": {}, "granu_2": {"France": ["Morbihan"]}},
        "voyage_3": {"nom": "C", "granu_1": {"Peru": ["Cusco"]}, "granu_2": {}},
    }
    assert "region" in anciens["voyage_1"]


def test_voyages_deja_presents(voyages):
    """Seuls les voyages absents du profil sont importés."""

    importes = list(voyages.values())
    assert voyages_absents(importes, {}) == importes
    assert voyages_absents(importes, voyages) == []

    # Une note, un commentaire ou un autre ordre des lieux ne change pas le voyage
    fjords = {
        "nom": "Fjords",
        "date_debut": "2019-06-01",
        "date_fin": "2019-06-09",
        "granu_1": {"Norway": ["Oslo", "Rogaland"]},
        "granu_2": {},
    }
    annote = fjords | {"note": 5, "granu_1": {"Norway": ["Rogaland", "Oslo"]}}
    annote |= {"date_debut": date(2019, 6, 1), "commentaire": "Superbe"}
    assert voyages_absents([annote], {"voyage_1": fjords}) == []

    # D'autres dates, d'autres lieux ou un autre nom en font un nouveau voyage
    for difference in (
        {"nom": "Norvège"},
        {"date_fin": "2019-06-10"},
        {"granu_1": {"Norway": ["Oslo"]}},
        {"lieu_de_vie": True},
    ):
        nouveau = fjords | difference
        assert voyages_absents([fjords, nouveau], {"voyage_1": fjords}) == [nouveau]

    # Deux voyages semblables dans un même fichier sont tous les deux gardés
    assert voyages_absents([fjords, fjords], {}) == [fjords, fjords]
    assert voyages_absents([fjords, fjords], {"voyage_1": fjords}) == [fjords]


# 3 -- Lieux de vie et distances -----------------------------------------------


@pytest.mark.parametrize(
    "depart, attendu",
    [
        ("2016-05-01", "voyage_0000000001"),  # pendant les études
        ("2020-05-01", "voyage_0000000002"),  # dans la maison, toujours habitée
        ("2010-05-01", "voyage_0000000001"),  # avant tout : le plus proche
    ],
)
def test_choix_du_lieu_de_vie(voyages, depart, attendu):
    """Un voyage part de là où l'on vivait à ce moment."""

    lieux = {k: v for k, v in voyages.items() if v["lieu_de_vie"]}
    voyage = {"date_debut": depart, "date_fin": depart}
    assert choisir_lieu_de_vie(voyage, lieux)[1] == attendu


def test_distances(voyages):
    """Chaque voyage connaît son point de départ et sa distance."""

    actualiser_references(voyages, centres=constantes.centres_des_lieux)
    japon = voyages["voyage_0000000003"]["reference"]
    assert japon["voyage"] == "voyage_0000000001"
    assert 9_000 < japon["distance"] < 10_500
    assert voyages["voyage_0000000001"]["reference"] is None
    assert voyages["voyage_0000000006"]["reference"]["distance"] < 400


def test_sans_lieu_de_vie(voyages):
    """Sans lieu de vie, on part du lieu le plus visité."""

    voyages = garder_voyages(voyages)
    assert len(voyages) == 5
    actualiser_references(voyages, centres=constantes.centres_des_lieux)
    assert all(
        voyage["reference"]["lieu"] and voyage["reference"]["distance"] is not None
        for voyage in voyages.values()
    )


def test_lieux_connus(profils):
    """Les lieux des profils fictifs existent bien dans les données."""

    for voyage in profils["Camille"]["dictionnaire_voyages"].values():
        for pays, granularite, lieu in lieux_du_voyage(voyage):
            assert lieu in constantes.centres_des_lieux[pays][granularite], lieu


# 4 -- Recherche de lieux ------------------------------------------------------


def test_recherche_par_commune():
    """Taper « Angers » donne le Maine-et-Loire."""

    recherche = RechercheLieux(
        df=constantes.hierarchie_complete_par_pays,
        granularite_max_pays=constantes.granularite_max_pays,
    )
    regions = recherche.lieux_du_pays("France", "angers")
    assert "Maine-et-Loire" in regions["Pays de la Loire"]

    ailleurs = recherche.lieux_ailleurs("Angers", pays_exclu="Japan", departements=True)
    assert any(
        (lieu.pays, lieu.lieu) == ("France", "Maine-et-Loire") for lieu in ailleurs
    )


# 5 -- Voyages à venir ---------------------------------------------------------


def test_voyages_a_venir(voyages):
    """Un voyage est fait dès son premier jour, ou s'il n'a pas de date."""

    jour = date(2021, 8, 1)  # premier jour du voyage à Bruxelles
    assert not est_a_venir(voyages["voyage_0000000004"], jour)
    assert est_a_venir(voyages["voyage_0000000004"], jour - timedelta(days=1))
    assert not est_a_venir(voyages["voyage_0000000006"], jour)  # sans date

    faits, a_venir = separer_voyages(voyages, jour)
    assert [voyage["nom"] for voyage in a_venir.values()] == ["Tour d'Islande", "Pérou"]
    assert faits | a_venir == voyages and not faits.keys() & a_venir.keys()


def test_prochains_departs(voyages):
    """Seuls les départs des trente prochains jours sont annoncés, dans l'ordre."""

    def noms(jour):
        return [depart.nom for depart in departs_proches(voyages, jour)]

    assert noms(date(2022, 4, 9)) == []
    assert noms(date(2022, 4, 10)) == noms(date(2022, 5, 9)) == ["Pérou"]
    assert noms(date(2022, 5, 10)) == []  # le voyage a commencé

    voyages["voyage_0000000007"]["date_debut"] = "2023-12-20"
    assert noms(date(2023, 12, 1)) == ["Pérou", "Tour d'Islande"]
    assert [d.pays for d in departs_proches(voyages, date(2023, 12, 1))] == [
        "Peru",
        "Iceland",
    ]


# 6 -- Souvenir du jour --------------------------------------------------------


@pytest.mark.parametrize(
    "jour", [date(2024, 12, 31), date(2025, 1, 2), date(2026, 12, 27)]
)
def test_souvenir_anniversaire(voyages, jour):
    """Un voyage fait ce même jour une année passée est toujours choisi."""

    souvenir = choisir_souvenir(garder_voyages(voyages), jour)
    assert (souvenir.nom, souvenir.pays) == ("Tour d'Islande", "Iceland")


def test_souvenir_tire_au_sort(voyages):
    """Le souvenir reste le même toute la journée, et varie d'un jour à l'autre."""

    voyages = garder_voyages(voyages)
    jours = [date(2026, 9, 1) + timedelta(days=i) for i in range(60)]
    souvenirs = [choisir_souvenir(voyages, jour) for jour in jours]
    assert souvenirs == [choisir_souvenir(voyages, jour) for jour in jours]
    assert len({souvenir.pays for souvenir in souvenirs}) >= 3
    assert all(souvenir.fin < jour for souvenir, jour in zip(souvenirs, jours))


def test_souvenir_sans_voyage_termine(voyages):
    """Un voyage sans date peut servir, mais pas un voyage à venir."""

    jour = date(2015, 1, 1)
    assert choisir_souvenir(garder_voyages(voyages), jour).nom == "Sentiers bretons"
    a_venir = {k: v for k, v in voyages.items() if v["date_debut"] is not None}
    assert choisir_souvenir(garder_voyages(a_venir), jour) is None
    assert choisir_souvenir({}, jour) is None


def test_anniversaire_du_29_fevrier():
    """Un 29 février ne se fête que les années bissextiles, sans erreur."""

    debut, fin = date(2023, 2, 20), date(2024, 3, 3)
    assert est_un_anniversaire(debut, fin, date(2028, 2, 29))
    assert not est_un_anniversaire(
        date(2023, 2, 20), date(2023, 3, 3), date(2024, 2, 29)
    )


# 7 -- Suggestions -------------------------------------------------------------


@pytest.fixture(scope="module")
def superficies() -> pd.DataFrame:
    """Table des départements et de leur région."""

    return ouvrir_fichier(
        direction_fichier=constantes.direction_donnees_application,
        nom_fichier="table_superficie.pkl",
        defaut=None,
    )


def noter(regions: dict, note: int = 0) -> dict:
    """Crée un voyage noté dans ces régions."""

    return {"granu_1": regions, "granu_2": {}, "note": note}


def test_appreciation_des_regions(superficies):
    """Les étoiles d'une région sont la moyenne de celles de ses voyages."""

    paris = {"granu_1": {}, "granu_2": {"France": ["Paris"]}, "note": 5}
    voyages = [
        noter({"Japan": ["Tokyo", "Kyoto"]}, 5),
        noter({"Japan": ["Tokyo"]}, 3),
        noter({"Italy": ["Lazio"]}, 1),
        noter({"Spain": ["Aragón"]}),
        # Un voyage à venir n'est pas encore noté
        {**noter({"Peru": ["Cusco"]}, 5), "date_debut": "2999-01-01"},
        noter({}),
        paris,
    ]
    regions = apprecier_regions(dict(enumerate(voyages)), superficies)
    regions = regions.set_index("subdivision")[["N", "appreciation"]].T.to_dict("list")
    assert regions == {
        "Tokyo": [2, 1.5],
        "Kyoto": [1, 2],
        "Lazio": [1, 0.25],
        "Aragón": [1, 1],
        "Cusco": [1, 1],
        "Île-de-France": [1, 2],
    }


def test_etoiles_et_suggestions(superficies):
    """Les suggestions ressemblent davantage au voyage le mieux noté."""

    def suggerer(*notes):
        lieux = ({"Italy": ["Toscana"]}, {"Morocco": ["Grand Casablanca", "Oriental"]})
        voyages = dict(enumerate(map(noter, lieux, notes)))
        suggestions = calculer_recommandations(
            constantes.df_caracteristiques_pays,
            apprecier_regions(voyages, superficies),
            top_n=30,
            alpha=0,
        )
        return suggestions["name_0"].tolist()

    italie, maroc = suggerer(5, 1), suggerer(1, 5)
    assert italie[0] == "Italy" and maroc[0] == "Morocco"
    assert italie.count("Italy") > maroc.count("Italy")


def test_suggestions_et_voyages_a_venir(superficies):
    """Un voyage prévu n'est pas suggéré, mais n'allume encore aucune icône."""

    def suggerer(debut):
        voyage = noter({"Japan": ["Kyoto"]}) | {"date_debut": debut}
        return WorkerRecommandation(
            top_n=40,
            alpha=1 / 3,
            beta=1 / 3,
            df_caracteristiques=constantes.df_caracteristiques_pays,
            df_traits=constantes.df_traits_des_regions,
            df_superficie=superficies,
            dict_voyages={"voyage": voyage},
            par_pays=False,
            n_par_pays=3,
        ).creer_df_recommandations()

    demain = (date.today() + timedelta(days=1)).isoformat()
    fait, prevu = suggerer("2020-01-01"), suggerer(demain)
    assert fait["name_1"].tolist() == prevu["name_1"].tolist()
    assert ("Japan", "Kyoto") not in set(zip(prevu["name_0"], prevu["name_1"]))

    def allumes(suggestions):
        traits = suggestions["traits"].explode()
        return {trait.theme for trait in traits if trait.en_couleurs}

    assert allumes(prevu) == {"saison"} < allumes(fait)


@pytest.mark.parametrize("granu", ("granu_1", "granu_2"))
def test_suggestions_avec_un_seul_niveau(superficies, granu):
    """Un profil sans département, ou sans région, a aussi des suggestions."""

    voyage = {"granu_1": {}, "granu_2": {}, granu: {"Italy": ["Toscana"]}}
    if granu == "granu_2":
        voyage[granu] = {"France": ["Paris"]}
    suggestions = calculer_recommandations(
        constantes.df_caracteristiques_pays,
        apprecier_regions({"voyage": voyage}, superficies),
        top_n=5,
    )
    assert len(suggestions) == 5


def test_traits_en_commun():
    """Une icône s'allume si un lieu visité a le même trait, à sa place."""

    visites = pd.DataFrame(
        [("Switzerland", "Genève", 2), ("Morocco", "Grand Casablanca", 1)]
        # Région jamais visitée, présente dans la table avec zéro voyage
        + [("Japan", "Tokyo", 0)],
        columns=["pays", "subdivision", "N"],
    )
    regions = [("Canada", "Québec"), ("Switzerland", "Zürich"), ("Japan", "Kyoto")]
    regions = pd.DataFrame(
        [*regions, ("Cameroon", "Littoral")], columns=["name_0", "name_1"]
    )
    quebec, zurich, kyoto, littoral = comparer_traits(
        regions, visites, constantes.df_traits_des_regions
    )
    for ligne in (quebec, zurich, kyoto, littoral):
        assert tuple(trait.theme for trait in ligne) == THEMES
    quebec, zurich, kyoto, littoral = (
        {trait.theme: (trait.valeur, trait.en_couleurs) for trait in ligne}
        for ligne in (quebec, zurich, kyoto, littoral)
    )

    # Le fromage de Genève passe devant les frites
    assert quebec["cuisines"] == ("fromage", True)
    assert quebec["langues"] == ("français", True)
    assert quebec["mer"] == (True, True)
    assert zurich["cuisines"] == ("fromage", True)
    assert zurich["langues"] == ("allemand", False)
    assert zurich["mer"] == (None, False)
    assert kyoto["cuisines"] == ("baguettes", False)
    assert kyoto["richesse"] == (4, True)
    assert littoral["langues"] == ("français", True)
    # La saison est un conseil, qui ne dépend pas des voyages
    assert quebec["saison"] == zurich["saison"] == ("ete", True)
    assert kyoto["saison"] == ("automne", True)
    assert littoral["saison"] == ("hiver", True)


def test_trait_en_commun_affiche():
    """Une seconde langue ou cuisine passe devant la principale si elle est connue."""

    visites = pd.DataFrame(
        [("United Kingdom", "England", 1)], columns=["pays", "subdivision", "N"]
    )
    region = pd.DataFrame([("India", "Kerala")], columns=["name_0", "name_1"])
    for voyages, langue, cuisine in (
        (visites, ("anglais", True), ("poisson", False)),
        (visites[:0], ("malayalam", False), ("poisson", False)),
        (
            visites.assign(pays="Sri Lanka", subdivision="Badulla"),
            ("malayalam", False),
            ("coco", True),
        ),
    ):
        (ligne,) = comparer_traits(region, voyages, constantes.df_traits_des_regions)
        assert ligne[THEMES.index("langues")][1:] == langue
        assert ligne[THEMES.index("cuisines")][1:] == cuisine
