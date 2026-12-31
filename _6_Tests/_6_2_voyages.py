################################################################################
# Projet de cartes de voyage                                                   #
# _6_Tests                                                                     #
# 6.2 – Voyages, lieux de vie, dates et recherche de lieux                     #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from datetime import date, timedelta

import pytest

import constantes
from _0_Utilitaires._0_07_fonctions_voyages import (
    creer_voyage,
    date_fin_effective,
    destinations_vers_voyages,
    detecter_type_yaml,
    trier_noms,
    trier_voyages,
    voyage_id,
)
from _0_Utilitaires._0_1_fonctions_utiles_gen import voyages_vers_destinations
from _0_Utilitaires._0_19_lieux_de_vie import (
    actualiser_references,
    choisir_lieu_de_vie,
    garder_voyages,
    lieux_du_voyage,
)
from _4_Interface._4_1_Onglets.onglet_2.onglet_2_recherche_lieux import RechercheLieux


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
