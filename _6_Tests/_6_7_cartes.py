################################################################################
# Projet de cartes de voyage                                                   #
# _6_Tests                                                                     #
# 6.7 – Création de vraies cartes                                              #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


import os

import pytest
from PIL import Image

import constantes
from _3_Calculs._3_2_creer_graphique import creer_nom_fichier
from _4_Interface._4_1_Onglets.onglet_1.onglet_1 import CARTES_A_PUBLIER
from _4_Interface._4_1_Onglets.onglet_1.onglet_1_04_publication_cartes import (
    CreerCartes,
)

pytestmark = pytest.mark.usefixtures("sans_erreur")


@pytest.fixture(scope="module")
def tables():
    """Tables des pays, des régions et des lacs, lues une seule fois."""

    parametres = {
        "langue": "français",
        "granularite": 1,
        "granularite_fond": 0,
        "cartes_des_pays": False,
        "carte_du_monde": False,
    }
    return CreerCartes(parametres, constantes).charger_tables(avec_departements=False)


@pytest.fixture
def parametres(profils, tmp_path) -> dict:
    """Réglages d'une petite carte : la Belgique et le Luxembourg, par région."""

    voyage = profils["Camille"]["dictionnaire_voyages"]["voyage_0000000004"]
    return profils["Camille"] | {
        "dictionnaire_voyages": {"voyage_0000000001": voyage},
        "dossier_stockage": str(tmp_path),
        "europe": False,
        "cartes_des_pays": True,
        "couleur_fond_carte": "Blanc",
        "qualite": 100,
    }


def publier(parametres: dict, tables) -> tuple[list, dict]:
    """Crée les cartes ; donne leurs fichiers et celles qui n'ont pas été envoyées."""

    creation = CreerCartes(parametres, constantes)
    creation.charger_tables = lambda avec_departements: tables
    non_envoyees = []
    creation.finished.connect(non_envoyees.append)
    creation.run()

    fichiers = [
        os.path.join(dossier, nom)
        for dossier, _, noms in os.walk(parametres["dossier_stockage"])
        for nom in noms
    ]
    return sorted(fichiers), non_envoyees[0]


# 1 -- Choix des cartes --------------------------------------------------------


def test_cartes_a_publier(profils):
    """Seules les cartes demandées, et où l'on est allé, sont créées."""

    camille = profils["Camille"]

    def cartes(**choix):
        return set(CreerCartes(camille | choix, constantes).liste_cartes)

    assert cartes() == {"Europe"}
    assert cartes(europe=False) == set()
    assert cartes(europe=False, afrique=True) == set()  # aucun voyage en Afrique
    assert cartes(asie=True, carte_du_monde=True) == {
        "Europe",
        "Asie",
        "Carte du monde",
    }
    assert {"Pérou", "Islande"} <= cartes(cartes_des_pays=True)
    assert cartes(langue="anglais", asie=True) == {"Europe", "Asia"}

    # Un voyage à venir ne donne pas de carte.
    camille["dictionnaire_voyages"]["voyage_0000000007"]["date_debut"] = "9000-01-01"
    assert "Pérou" not in cartes(cartes_des_pays=True)


@pytest.mark.parametrize(
    "zone, explication",
    [
        (None, "Aucune carte à publier n'est cochée"),
        ("afrique", "Aucun de vos voyages ne correspond"),
    ],
)
def test_aucune_carte(camille, fenetres, tmp_path, zone, explication):
    """Sans carte à créer, un message en donne la raison et rien ne se lance."""

    onglet = camille.onglet_parametres
    choix = dict.fromkeys(CARTES_A_PUBLIER, False) | {"dossier_stockage": str(tmp_path)}
    if zone is not None:
        choix[zone] = True

    onglet.fonction_principale(settings=camille.creer_liste_parametres() | choix)
    [(nom, message)] = fenetres
    assert nom == "PopupInfo"
    assert message["contenu"].startswith(explication)
    assert onglet.processus_creation is None


def test_cartes_gardees(tmp_path):
    """La plus ancienne carte laisse sa place, et aucune n'est écrasée."""

    for i, nom in enumerate(("a.png", "b.png")):
        (tmp_path / nom).touch()
        os.utime(tmp_path / nom, (i, i))

    chemin = creer_nom_fichier(str(tmp_path), "b.png", max_cartes=2)
    assert os.path.basename(chemin) == "b (2).png"
    assert os.listdir(tmp_path) == ["b.png"]


# 2 -- Création ----------------------------------------------------------------


@pytest.mark.parametrize("granularite", [0, 1])
def test_carte(parametres, tables, granularite):
    """La carte existe, et les lieux visités y sont en couleur."""

    fichiers, non_envoyees = publier(parametres | {"granularite": granularite}, tables)
    assert fichiers and non_envoyees == {}

    for fichier in fichiers:
        assert os.path.basename(fichier).startswith("Camille – ")
        with Image.open(fichier) as image:
            assert min(image.size) > 300
            couleurs = image.convert("RGB").resize((60, 60)).getcolors(3600)

        # Le fond est blanc et les pays voisins sont gris : la couleur ne vient que
        # des lieux visités, qui occupent une bonne part de la carte.
        part = sum(n for n, rvb in couleurs if max(rvb) - min(rvb) > 12) / 3600
        assert part > 0.15, fichier


@pytest.mark.parametrize("extension", ["jpg", "svg", "pdf", "tif", "webp", "raw", "ps"])
def test_formats(parametres, tables, extension):
    """Les autres formats donnent aussi un fichier."""

    fichiers, _ = publier(parametres | {"format": extension}, tables)
    assert fichiers
    for fichier in fichiers:
        assert fichier.endswith(f".{extension}")
        assert os.path.getsize(fichier) > 2_000  # une carte vide en fait 400


def test_noms_sur_la_carte(parametres, tables):
    """Les noms des lieux s'écrivent, même dans un autre alphabet."""

    fichiers, _ = publier(
        parametres | {"labelliser_territoires": True, "langue": "japonais"}, tables
    )
    assert fichiers


def test_carte_gardee_si_email_impossible(parametres, tables, journal_vide):
    """Si l'e-mail ne part pas, la carte est créée et l'échec est noté."""

    fichiers, non_envoyees = publier(parametres | {"envoi_email": True}, tables)
    assert len(fichiers) == len(non_envoyees) > 0
    assert set(non_envoyees.values()) <= {None, *constantes.phrases_interface}
    assert "Envoi par e-mail impossible" in journal_vide()
