################################################################################
# Projet de cartes de voyage                                                   #
# _6_Tests                                                                     #
# 6.7 – Création de vraies cartes                                              #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


import os

import geopandas as gpd
import numpy as np
import pytest
import shapely
from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.figure import Figure
from PIL import Image

import constantes
from _0_Utilitaires._0_02_couleurs import COULEURS_CONTINENTS
from _3_Calculs._3_2_creer_graphique import creer_nom_fichier
from _3_Calculs._3_5_projection import Projection, _recoller, cadrer
from _3_Calculs._3_6_coloriage import (
    COLORIAGES,
    DESSINS,
    DRAPEAUX,
    NUANCES_CONTINENTS,
    VISITES,
    compter_visites,
    continents_des_pays,
    couleur_visites,
    couleurs_drapeau,
    palier_visites,
    regrouper_morceaux,
    remplir_territoires,
    rogner_image,
)
from _3_Calculs._3_7_reperes import (
    cadre_du_nom,
    choisir_noms,
    couper_nom,
    nommer_cercles,
    placer_nom,
    reperer_petites_iles,
)
from _4_Interface._4_1_Onglets.onglet_1.onglet_1_cartes import CARTES_A_PUBLIER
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

    onglet = camille.onglet_cartes
    choix = dict.fromkeys(CARTES_A_PUBLIER, False) | {"dossier_stockage": str(tmp_path)}
    if zone is not None:
        choix[zone] = True

    onglet.fonction_principale(settings=camille.creer_liste_parametres() | choix)
    [(nom, message)] = fenetres
    assert nom == "PopupInfo"
    assert message["contenu"].startswith(explication)
    assert onglet.processus_creation is None


def test_cartes_gardees(tmp_path):
    """La plus ancienne version d'une carte laisse sa place, et aucune autre image."""

    carte = "Alix (test) – Fidji"
    etrangers = [
        "vacances.jpg",
        "Camille – Fidji.png",
        f"{carte} (souvenir).png",
        f"{carte} (2).yaml",
    ]
    versions = [f"{carte} (2).jpg", f"{carte}.png", f"{carte} (3).png"]
    for i, nom in enumerate(etrangers + versions):
        (tmp_path / nom).touch()
        os.utime(tmp_path / nom, (i, i))

    # La limite n'est pas atteinte
    chemin = creer_nom_fichier(str(tmp_path), f"{carte}.png", max_cartes=5)
    assert os.path.basename(chemin) == f"{carte} (2).png"
    assert sorted(os.listdir(tmp_path)) == sorted(etrangers + versions)

    # La limite est atteinte : la plus ancienne des trois versions disparaît
    creer_nom_fichier(str(tmp_path), f"{carte}.png", max_cartes=3)
    assert sorted(os.listdir(tmp_path)) == sorted(etrangers + versions[1:])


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


def test_moities_bien_recollees(tables):
    """Aucune fente ne reste entre les deux moitiés d'une terre de Tchouktchie."""

    regions = tables[0][1]
    morceaux = shapely.get_parts(
        np.array(regions.geometry[regions["name_1"] == "Chukot"])
    )
    reunis, _ = _recoller(morceaux, np.zeros(len(morceaux), dtype=int))
    continent, wrangel = reunis[np.argsort(-shapely.area(reunis))][:2]
    for terre, sud, nord in ((continent, 66, 68.5), (wrangel, 71, 71.5)):
        for longitude in (179.9995, 180, 180.001, 180.002):
            points = shapely.points(longitude, np.linspace(sud, nord, 2000))
            assert shapely.contains(terre, points).all(), (sud, longitude)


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
    assert [palier_visites(n) for n in (0, 1, 2, 4, 9, 50)] == [0, 0, 1, 2, 3, 4]


def test_nuances_des_continents():
    """Le nombre de visites fonce la couleur habituelle du continent."""

    assert {nom: x[2] for nom, x in NUANCES_CONTINENTS.items()} == COULEURS_CONTINENTS
    for nuances in NUANCES_CONTINENTS.values():
        clartes = [sum(int(x[i : i + 2], 16) for i in (1, 3, 5)) for x in nuances]
        assert clartes == sorted(clartes, reverse=True)

    continents = continents_des_pays(constantes.liste_regions_monde)
    assert set(continents.values()) == set(COULEURS_CONTINENTS)
    assert continents["France"] == "Europe"
    assert couleur_visites("Europe", 3) == COULEURS_CONTINENTS["Europe"]
    assert couleur_visites(None, 1) == couleur_visites("Antarctica", 1)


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


def test_image_du_niveau_superieur():
    """Un drapeau couvre le pays ou la région, mais ne se voit qu'aux lieux visités."""

    # La France en trois bandes, dont la dernière est détaillée en départements
    def lieu(x: int, largeur: int, visite: bool, region: str = ""):
        return "France", visite, region, shapely.box(x, 0, x + largeur, 20)

    lignes = [
        lieu(0, 10, True),
        lieu(10, 10, False),
        lieu(20, 3, True, "Est"),
        lieu(23, 7, False, "Est"),
    ]
    table = gpd.GeoDataFrame(lignes, columns=["Pays", "visite", "region", "geometry"])

    figure = Figure(figsize=(3, 2), dpi=100)
    axe = figure.add_axes((0, 0, 1, 1))
    axe.set_axis_off()
    remplir_territoires(
        axe, table, DRAPEAUX, constantes.direction_donnees_drapeaux, pixel=0.1
    )
    axe.set_xlim(0, 30)
    axe.set_ylim(0, 20)
    toile = FigureCanvasAgg(figure)
    toile.draw()
    pixels = np.asarray(toile.buffer_rgba())[100, :, :3].astype(int)

    # La région de l'ouest n'a que le bleu du pays ; le département, celui de sa région
    for x in (30, 70, 205, 215):
        rouge, _, bleu = pixels[x]
        assert bleu > rouge + 30, x
    for x in (120, 180, 250, 290):
        assert (pixels[x] == 255).all(), x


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


# 4 -- Noms et petites îles ----------------------------------------------------


def test_nom_dans_son_territoire():
    """Un nom tient dans son territoire, sur plusieurs lignes s'il y gagne."""

    nom = "Provence-Alpes-Côte d'Azur"
    for largeur, hauteur in ((100, 100), (100, 12), (30, 90)):
        zone = shapely.box(0, 0, largeur, hauteur)
        lignes, taille, centre = placer_nom(zone, nom, taille_min=0.1, taille_max=50)
        assert "".join(lignes).replace(" ", "") == nom.replace(" ", "")
        cote = next(facon[1:] for facon in couper_nom(nom) if facon[0] == lignes)
        moitie = np.array(cote) * taille / 2
        cadre = shapely.box(*(centre - moitie), *(centre + moitie))
        assert cadre.intersection(zone).area > 0.9 * cadre.area

    assert len(placer_nom(shapely.box(0, 0, 100, 12), nom, 0.1, 50)[0]) == 1
    assert len(placer_nom(shapely.box(0, 0, 30, 90), nom, 0.1, 50)[0]) > 2
    assert placer_nom(shapely.box(0, 0, 3, 3), nom, taille_min=2, taille_max=50) is None


def test_petites_iles_entourees():
    """Seules les petites îles visitées, et les pays minuscules, ont un cercle."""

    grand, region = shapely.box(0, 0, 100, 100), shapely.box(50, 50, 51, 51)
    table = gpd.GeoDataFrame(
        {
            "Pays": ["A", "A", "A", "B", "C", "D"],
            "visite": [False, True, True, True, True, False],
        },
        geometry=[
            grand.difference(region),
            region,  # petite région au milieu des terres
            shapely.box(102, 50, 103, 51),  # île, près de la côte de son pays
            shapely.MultiPolygon([shapely.box(200, y, 201, y + 1) for y in (0, 5)]),
            shapely.box(100, 20, 101, 21),  # pays minuscule au bord d'un grand
            shapely.box(150, 90, 151, 91),  # île non visitée
        ],
    )
    cercles = reperer_petites_iles(table, None, point=1)
    assert sorted(rangs for _, rangs in cercles) == [[2], [3], [4]]
    for cercle, (rang,) in cercles:
        assert cercle.contains(table.geometry[rang])

    # L'île d'un grand pays garde son nom, et un pays minuscule est cité en entier
    lieux, pays = [f"lieu {i}" for i in range(6)], [f"pays {x}" for x in table["Pays"]]
    noms = choisir_noms(cercles, table, lieux, pays, point=1)
    assert sorted(noms) == [("lieu 2",), ("pays B",), ("pays C",)]

    # Les noms ne se chevauchent pas, et restent dans la carte
    limites = (0, 230, -10, 110)
    places = nommer_cercles([x for x, _ in cercles], noms, limites, point=1)
    assert sorted(lignes for lignes, _, _ in places) == sorted(noms)

    # Ils laissent aussi la place aux noms déjà écrits sur les territoires
    ecrits = [cadre_du_nom(*place) for place in places]
    deplaces = nommer_cercles(
        [x for x, _ in cercles], noms, limites, point=1, ecrits=ecrits
    )
    assert deplaces
    for place in deplaces:
        cadre = cadre_du_nom(*place)
        assert all(cadre.intersection(x).area <= 0.02 * cadre.area for x in ecrits)


def test_region_d_un_pays_moyen():
    """Un pays bien visible n'est pas entouré, même si ses régions sont petites."""

    x, y = (axe.ravel() for axe in np.meshgrid(np.arange(8), np.arange(8)))
    lieux = gpd.GeoDataFrame(geometry=shapely.box(x, y, x + 1, y + 1))
    for visites in ([0], [27], [18, 19, 20, 26, 27, 28, 34, 35, 36]):  # bord, centre
        table = lieux.assign(Pays="Portugal", visite=lieux.index.isin(visites))
        assert reperer_petites_iles(table, None, point=1) == [], visites


# 5 -- Création ----------------------------------------------------------------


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
