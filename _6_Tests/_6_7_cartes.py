################################################################################
# Projet de cartes de voyage                                                   #
# _6_Tests                                                                     #
# 6.7 – Création de vraies cartes                                              #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


import os

import numpy as np
import pytest
import shapely
from PIL import Image

import constantes
from _3_Calculs._3_2_creer_graphique import creer_nom_fichier
from _3_Calculs._3_5_projection import Projection, cadrer
from _3_Calculs._3_6_coloriage import (
    COLORIAGES,
    DESSINS,
    DRAPEAUX,
    VISITES,
    compter_visites,
    couleurs_drapeau,
    palier_visites,
    regrouper_morceaux,
    rogner_image,
)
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


# 2 -- Coordonnées -------------------------------------------------------------


@pytest.mark.parametrize(
    "pays, largeur",
    [
        ("Russia", 80),
        ("United States", 80),
        ("New Zealand", 25),
        ("Kiribati", 50),
        ("Fiji", 10),
    ],
)
def test_pays_de_part_et_d_autre(tables, pays, largeur):
    """Un pays coupé par la ligne de changement de date est centré, sans trou."""

    monde = tables[0][0]
    table = monde[monde["name_0"] == pays].assign(visite=True)
    projection = Projection(gdf=table, monde=False, pixels=1000)
    xmin, xmax, ymin, ymax = cadrer(projection.appliquer(table), marge=0)
    assert 0 < xmax - xmin < largeur  # 360 auparavant
    assert ymax > ymin


@pytest.mark.parametrize("monde", [False, True])
def test_tchouktchie_entiere(tables, monde):
    """Les deux moitiés de la Tchouktchie se touchent, sans frontière entre elles."""

    pays = tables[0][0]
    russie = pays[pays["name_0"] == "Russia"]
    projection = Projection(gdf=russie, monde=monde, pixels=1000)
    morceaux = shapely.get_parts(
        np.array(projection.appliquer(russie, colonne_pays="name_0").geometry)
    )
    principal = morceaux[np.argmax(shapely.area(morceaux))]

    # De chaque côté de la ligne, puis Moscou. La carte du monde compte les
    # longitudes au-delà de 180 degrés.
    ouest = 185 if monde else -175
    points = projection._transformer.transform([178, ouest, 38], [67, 66.5, 55.5])
    assert shapely.contains_xy(principal, *points).all()


def test_monde_sans_coupure(tables):
    """Sur la carte du monde, l'Alaska est à gauche et la Russie à droite."""

    pays = tables[0][0]
    choix = pays[pays["name_0"].isin(["Russia", "United States", "Antarctica"])]
    projection = Projection(gdf=pays, monde=True, pixels=1000)
    carte = projection.appliquer(choix, colonne_pays="name_0")
    bornes = carte.set_index("name_0").bounds
    assert bornes.loc["United States", "maxx"] < bornes.loc["Russia", "minx"]
    assert bornes["maxx"].max() - bornes["minx"].min() < 360


# 3 -- Coloriages --------------------------------------------------------------


def test_choix_des_coloriages():
    """Chaque coloriage est proposé dans la liste des teintes."""

    assert {constantes.liste_couleurs[nom] for nom in COLORIAGES} == {None}


def test_compter_visites(tables):
    """Un voyage compte une fois par lieu, et un département compte pour sa région."""

    departements = tables[0][1].assign(name_2=lambda x: x["name_1"] + " (ville)")
    compteur = compter_visites(
        {
            "a": {"granu_1": {"France": ["Bretagne", "Corse"]}, "granu_2": {}},
            "b": {"granu_1": {"France": ["Bretagne"]}},
            "c": {"granu_2": {"Italy": ["Lazio (ville)", "Toscana (ville)"]}},
        },
        departements=departements,
    )
    assert compteur["France", 0, "France"] == 2
    assert compteur["France", 1, "Bretagne"] == 2
    assert compteur["France", 1, "Corse"] == 1
    assert compteur["Italy", 0, "Italy"] == 1
    assert compteur["Italy", 1, "Lazio"] == compteur["Italy", 2, "Lazio (ville)"] == 1
    assert [palier_visites(n) for n in (0, 1, 2, 4, 9, 50)] == [1, 1, 2, 3, 5, 10]


def test_couleurs_de_drapeau_sans_blanc():
    """Le blanc d'un drapeau ne sert pas : il serait invisible sur la carte."""

    couleurs, vives = couleurs_drapeau(constantes.direction_donnees_drapeaux, "Japan")
    assert couleurs and vives
    assert all(min(couleur) < 235 for couleur in couleurs)


def test_image_d_un_territoire():
    """Les îles proches partagent une image, qui a la forme du territoire."""

    continent, corse, hawai = shapely.box(
        [0, 11, 60], [0, 0, 0], [10, 12, 61], [10, 2, 1]
    )
    groupes = regrouper_morceaux(np.array([corse, hawai, continent]))
    assert sorted(len(groupe) for groupe in groupes) == [1, 2]

    drapeau = Image.new("RGB", (300, 200))
    for souplesse in (0, 0.5, 1):
        assert rogner_image(drapeau, 1, 4, 50, souplesse).size == (50, 200)


@pytest.mark.parametrize("coloriage", [DRAPEAUX, DESSINS, VISITES])
def test_carte_coloriee(parametres, tables, coloriage):
    """Les drapeaux, les dessins et le nombre de visites colorient la carte."""

    fichiers, _ = publier(parametres | {"couleur": coloriage}, tables)
    assert fichiers
    with Image.open(fichiers[0]) as image:
        pixels = np.asarray(image.convert("RGB").resize((150, 150))).reshape(-1, 3)
    if coloriage == DRAPEAUX:
        # Jaune et rouge de la Belgique
        for couleur in ((253, 218, 36), (239, 51, 64)):
            ecarts = np.abs(pixels.astype(int) - couleur).max(axis=1)
            assert (ecarts < 30).mean() > 0.02, couleur
    else:
        assert (np.ptp(pixels, axis=1) > 30).mean() > 0.15


# 4 -- Création ----------------------------------------------------------------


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


@pytest.mark.parametrize("couleur", ["Multicolore", DRAPEAUX])
def test_noms_sur_la_carte(parametres, tables, couleur):
    """Les noms des lieux s'écrivent, même dans un autre alphabet."""

    choix = {"labelliser_territoires": True, "langue": "japonais", "couleur": couleur}
    fichiers, _ = publier(parametres | choix, tables)
    assert fichiers


@pytest.mark.parametrize("extension", ["svg", "pdf", "raw", "ps"])
def test_formats_pays_coupe(parametres, tables, extension):
    """Un pays coupé par la ligne de changement de date existe dans tous les formats."""

    voyage = {"granu_1": {"Fiji": ["Eastern"]}, "granu_2": {}}
    choix = {"dictionnaire_voyages": {"a": voyage}, "format": extension}
    fichiers, _ = publier(parametres | choix, tables)
    assert [os.path.splitext(fichier)[1] for fichier in fichiers] == [f".{extension}"]


def test_carte_gardee_si_email_impossible(parametres, tables, journal_vide):
    """Si l'e-mail ne part pas, la carte est créée et l'échec est noté."""

    fichiers, non_envoyees = publier(parametres | {"envoi_email": True}, tables)
    assert len(fichiers) == len(non_envoyees) > 0
    assert set(non_envoyees.values()) <= {None, *constantes.phrases_interface}
    assert "Envoi par e-mail impossible" in journal_vide()
