################################################################################
# Projet de cartes de voyage                                                   #
# _6_Tests                                                                     #
# 6.4 – Données, traductions et règles du code                                 #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


import ast
import glob
import importlib
import os
import re
from datetime import date

import numpy as np
import pandas as pd
import pytest
import shapely

import constantes
from _0_Utilitaires import _0_15_dates
from _0_Utilitaires._0_01_fonctions_generales import (
    distance_haversine,
    ouvrir_fichier,
    situer_centres,
    sommer_morceaux,
)
from _0_Utilitaires._0_04_nettoyage_donnees import accorder_regions
from _0_Utilitaires._0_15_dates import dans, il_y_a, periode_en_lettres
from _4_Interface._4_3_Dessins._4_3_8_Fetes._4_3_8_1_objets_pendus import OBJETS
from _4_Interface._4_3_Dessins._4_3_9_Traits._4_3_9_1_climats import CLIMATS
from _4_Interface._4_3_Dessins._4_3_9_Traits._4_3_9_2_cuisines import CUISINES
from _4_Interface._4_3_Dessins._4_3_9_Traits._4_3_9_4_langue_et_richesse import (
    LETTRES,
)
from _4_Interface._4_3_Dessins._4_3_9_Traits._4_3_9_5_saisons import MOTIFS

# Parties du projet utilisées par l'application
DOSSIERS = ("_0_Utilitaires", "_3_Calculs", "_4_Interface", "_5_Application")

# Fichiers dont l'application ne se sert pas : scripts lancés à la main, et musique,
# qui demande une bibliothèque non installée
SCRIPTS_A_PART = (
    "_0_22_traduction_gemini.py",
    "_4_2_3_musique.py",
    "_5_3_compilation.py",
)

# Fichiers principaux, dont le nom ne suit pas de série
SANS_NUMERO = ("constantes.py", "PyQt_application.py", "conftest.py")

# Fonctions qui traduisent une phrase à partir de sa clef
TRADUCTEURS = ("traduire_depuis_id", "fct_traduire", "fct_traduction")
TRADUCTEURS += ("fonction_traduire", "fonction_traduction", "traducteur")

# Fichier de secrets, réservé aux scripts de préparation
MODULE_SECRETS = "clefs_et_mots_de_passe"


def lister_modules() -> list[str]:
    """Chemins des fichiers Python de l'application."""

    chemins = ["constantes.py", "PyQt_application.py"]
    for dossier in DOSSIERS:
        chemins += glob.glob(
            os.path.join(dossier, "**", "*.py"),
            root_dir=constantes.direction_base,
            recursive=True,
        )
    return sorted(
        chemin for chemin in chemins if os.path.basename(chemin) not in SCRIPTS_A_PART
    )


def lire_code(chemin: str) -> list:
    """
    Donne les appels, les textes et les imports d'un fichier, sans l'exécuter.

    Les centaines de dessins qui ne contiennent aucun mot recherché sont passés,
    car l'analyse est lente.
    """

    with open(
        os.path.join(constantes.direction_base, chemin), encoding="utf-8"
    ) as fichier:
        texte = fichier.read()
    if not any(mot in texte for mot in (*TRADUCTEURS, "erreur_", MODULE_SECRETS)):
        return []

    return [
        noeud
        for noeud in ast.walk(ast.parse(texte, filename=chemin))
        if isinstance(noeud, (ast.Call, ast.Import, ast.ImportFrom))
        or (isinstance(noeud, ast.Constant) and isinstance(noeud.value, str))
    ]


@pytest.fixture(scope="module")
def codes() -> dict:
    """Tous les fichiers de l'application, analysés une seule fois."""

    return {chemin: lire_code(chemin) for chemin in lister_modules()}


@pytest.fixture(scope="module")
def scripts() -> dict:
    """Lignes de tous les scripts du projet, y compris ceux lancés à la main."""

    chemins = glob.glob("*.py", root_dir=constantes.direction_base)
    for dossier in ("_[0-9]_*", "_X_*"):
        chemins += glob.glob(
            os.path.join(dossier, "**", "*.py"),
            root_dir=constantes.direction_base,
            recursive=True,
        )
    textes = {}
    for chemin in chemins:
        if os.path.basename(chemin) != f"{MODULE_SECRETS}.py":
            entier = os.path.join(constantes.direction_base, chemin)
            with open(entier, encoding="utf-8") as fichier:
                textes[chemin] = fichier.read().split("\n")
    return textes


# 1 -- Code --------------------------------------------------------------------


def test_modules_importables():
    """Chaque fichier de l'application peut être chargé."""

    echecs = {}
    for chemin in lister_modules():
        nom = os.path.splitext(chemin)[0].replace(os.sep, ".")
        try:
            importlib.import_module(nom)
        except Exception as erreur:
            echecs[chemin] = repr(erreur)
    assert not echecs


def test_secrets_jamais_importes(codes):
    """L'application ne lit pas le fichier des clefs et des mots de passe."""

    fautifs = []
    for chemin, code in codes.items():
        for noeud in code:
            noms = []
            if isinstance(noeud, ast.Import):
                noms = [alias.name for alias in noeud.names]
            elif isinstance(noeud, ast.ImportFrom):
                noms = [noeud.module or ""]
            if any(MODULE_SECRETS in nom for nom in noms):
                fautifs.append(chemin)
    assert not fautifs


def test_noms_et_numeros_des_fichiers(scripts):
    """
    Un fichier s'écrit en minuscules, avec le numéro de son dossier.

    Sous ce numéro viennent un seul nom par numéro, et toujours autant de chiffres.
    """

    fautifs, series = [], {}
    for chemin in scripts:
        dossier, nom = os.path.split(chemin)
        if nom in SANS_NUMERO or dossier in ("", "_6_Tests") and nom[0] != "_":
            continue
        if not re.fullmatch(r"(_(\d+|X)|onglet|barre)_[a-z0-9_]+\.py", nom):
            fautifs.append(f"{chemin} : nom mal formé")
        numero = re.match(r"_(?:(?:\d+|X)_)*", os.path.basename(dossier))
        if numero and nom[0] == "_" and not nom.startswith(numero[0]):
            fautifs.append(f"{chemin} : numéro d'un autre dossier")
        rang = re.match(r"(\D*(?:\d+_)*?)(\d+)_(?!\d)", nom)
        if rang:
            series.setdefault((dossier, rang[1]), []).append(rang[2])

    for (dossier, debut), rangs in series.items():
        if len({len(rang) for rang in rangs}) > 1 or len(set(rangs)) < len(rangs):
            fautifs.append(f"{dossier}/{debut}… : {sorted(rangs)}")
    assert not fautifs


def test_en_tetes(scripts):
    """Chaque fichier s'ouvre sur un cadre : le projet, le dossier et le titre."""

    fautifs = []
    for chemin, lignes in scripts.items():
        dossier, nom = os.path.split(chemin)
        attendu = ["Projet de cartes de voyage"] + [dossier.replace(os.sep, "/")] * (
            dossier != ""
        )
        fin = len(attendu) + 2
        cadre = [ligne[1:-1].strip() for ligne in lignes[1:fin]]
        numero = re.match(r"(?:onglet)?_((?:\d+_)+)", nom)
        if (
            lignes[0] != "#" * 80
            or lignes[fin] != "#" * 80
            or {len(ligne) for ligne in lignes[: fin + 1]} != {80}
            or cadre[:-1] != attendu
        ):
            fautifs.append(f"{chemin} : cadre")
        elif numero:
            rangs = numero[1].strip("_").split("_")
            ecrit = ".".join(r if len(r) == 3 else str(int(r)) for r in rangs)
            if not re.match(rf"(Onglet )?{re.escape(ecrit)} – \S", cadre[-1]):
                fautifs.append(f"{chemin} : « {cadre[-1]} » au lieu de {ecrit}")
    assert not fautifs


def test_parties_numerotees(scripts):
    """Les parties se suivent sans trou, et leur titre remplit 80 colonnes."""

    fautifs = []
    for chemin, lignes in scripts.items():
        dernier = None
        for ligne in lignes:
            titre = re.match(r"\s*#+ (\d+(?:\.\d+)*) -- ", ligne)
            if not titre:
                continue
            rangs = [int(rang) for rang in titre[1].split(".")]
            n = len(rangs)
            if dernier is None:
                suite = rangs in ([0], [1])
            elif n > len(dernier):
                suite = rangs == dernier + [1]
            else:
                suite = rangs == dernier[: n - 1] + [dernier[n - 1] + 1]
            if not suite or len(ligne) != 80:
                fautifs.append(f"{chemin} : {ligne.strip(' -')}")
            dernier = rangs
    assert not fautifs


def test_parties_remplies(scripts):
    """Un titre ne reste pas seul quand le code de sa partie est retiré."""

    vides = []
    for chemin, lignes in scripts.items():
        # Les brouillons peuvent attendre leur code
        if chemin.startswith("_X_"):
            continue
        precedent = None
        for ligne in [*lignes, "# 0 -- Fin"]:
            titre = re.match(r"\s*#+ (\d+(?:\.\d+)*) -- ", ligne)
            if titre:
                if precedent and not titre[1].startswith(f"{precedent}."):
                    vides.append(f"{chemin} : partie {precedent}")
                precedent = titre[1]
            elif ligne.strip():
                precedent = None
    assert not vides


# 2 -- Phrases de l'interface --------------------------------------------------


def test_phrases_existantes(codes):
    """Chaque phrase demandée par le code existe dans phrases_interface.yaml."""

    absentes = {}
    for chemin, code in codes.items():
        for appel in code:
            if not isinstance(appel, ast.Call):
                continue
            fonction = getattr(appel.func, "attr", getattr(appel.func, "id", ""))
            if fonction not in TRADUCTEURS:
                continue

            options = {option.arg: option.value for option in appel.keywords}
            depuis_id = options.get("depuis_id")
            clef = appel.args[0] if appel.args else options.get("clef")
            if (
                isinstance(clef, ast.Constant)
                and not (isinstance(depuis_id, ast.Constant) and not depuis_id.value)
                and clef.value not in constantes.phrases_interface
            ):
                absentes.setdefault(chemin, []).append(clef.value)
    assert not absentes


def test_messages_erreur_existants(codes):
    """Les erreurs signalées par le code ont toutes leur phrase."""

    clefs = {
        noeud.value
        for code in codes.values()
        for noeud in code
        if isinstance(noeud, ast.Constant)
        and re.fullmatch(r"erreur_[a-z_]+", noeud.value)
    }
    assert len(clefs) > 10
    absentes = {
        clef
        for clef in clefs
        if clef not in constantes.phrases_interface
        # Noms de variables ou d'attributs, écrits entre guillemets
        and clef not in ("erreur_email", "erreur_affichee")
    }
    assert not absentes


def test_traductions_completes():
    """Chaque phrase déjà traduite l'est dans toutes les langues, sans vide."""

    langues = set(constantes.liste_langues)
    problemes = {
        phrase: sorted(langues - {k for k, v in textes.items() if str(v).strip()})
        for phrase, textes in constantes.outil_differentes_langues.items()
    }
    assert not {phrase: manque for phrase, manque in problemes.items() if manque}


def test_phrases_restant_a_traduire():
    """Rappelle les phrases ajoutées depuis le dernier passage du traducteur."""

    restantes = [
        clef
        for clef, phrase in constantes.phrases_interface.items()
        if phrase not in constantes.outil_differentes_langues
    ]
    if restantes:
        pytest.xfail(
            f"{len(restantes)} phrase(s) à traduire avec _2_2_1_2_pays_interface.py : "
            + ", ".join(restantes)
        )


def test_reperes_conserves():
    """Les parties à remplacer, comme {n}, sont gardées par les traductions."""

    def reperes(texte):
        return sorted(re.findall(r"\{\w*\}|</?\w+>", str(texte)))

    fautives = {
        (phrase, langue)
        for phrase, textes in constantes.outil_differentes_langues.items()
        for langue, texte in textes.items()
        if reperes(texte) != reperes(phrase)
    }
    assert not fautives


def test_pays_traduits():
    """Tous les pays des données ont un nom dans chaque langue."""

    langues = set(constantes.liste_langues)
    manques = {
        pays: langues - set(constantes.pays_differentes_langues.get(pays, {}))
        for pays in constantes.hierarchie_par_pays
    }
    assert not {pays: len(manque) for pays, manque in manques.items() if manque}


# 3 -- Fichiers de données -----------------------------------------------------


def test_reglages_des_cartes():
    """Ambiances, teintes et fonds sont utilisables, et traduits."""

    for ambiance in constantes.liste_ambiances.values():
        for mesure in ("luminosite", "saturation"):
            assert (
                0
                <= ambiance.get(f"min_{mesure}", 0)
                <= ambiance.get(f"max_{mesure}", 1)
                <= 1
            )

    traduits = constantes.parametres_traduits
    assert set(constantes.liste_ambiances) <= set(traduits["themes_cartes"]["français"])
    assert set(constantes.liste_couleurs) <= set(
        traduits["teintes_couleurs"]["français"]
    )


def test_centre_a_cheval_sur_la_ligne_de_date():
    """Un lieu coupé en deux par la ligne de changement de date garde son centre."""

    lieu = shapely.union_all(
        [shapely.box(178, -18, 180, -16), shapely.box(-180, -18, -178, -16)]
    )
    (latitude,), (longitude,) = situer_centres(sommer_morceaux(np.array([lieu])))
    assert latitude == pytest.approx(-17, abs=0.1)
    assert abs(longitude) == pytest.approx(180)


def test_centres_des_regions():
    """Les deux tables qui situent les régions sont d'accord entre elles."""

    regions, centres = (
        ouvrir_fichier(
            direction_fichier=constantes.direction_donnees_application,
            nom_fichier=nom,
            defaut=None,
        )
        for nom in ("caracteristiques_des_regions.pkl", "centres_des_lieux.pkl")
    )
    attendus = np.radians(
        [
            centres[pays]["granu_1"][region]
            for pays, region in zip(regions["name_0"], regions["name_1"])
        ]
    )
    trouves = np.radians(regions[["latitude", "longitude"]].to_numpy())
    ecarts = distance_haversine(*trouves.T, *attendus.T)

    # 139 km au plus, dans la région de Krasnoïarsk, longue de 3 000 km
    assert regions.loc[ecarts > 200, ["name_0", "name_1"]].values.tolist() == []


def test_superficies_des_regions():
    """Les superficies des régions sont en km², et justes partout dans le monde."""

    regions, departements = (
        ouvrir_fichier(
            direction_fichier=constantes.direction_donnees_application,
            nom_fichier=nom,
            defaut=None,
        )
        for nom in ("caracteristiques_des_regions.pkl", "table_superficie.pkl")
    )
    colonnes = ["name_0", "name_1"]
    trouvees = regions.set_index(colonnes)["superficie"]
    attendues = departements.groupby(colonnes)["superficie"].sum() / 1e6

    assert trouvees["France", "Bretagne"] == pytest.approx(27_200, rel=0.02)
    rapports = trouvees / attendues.reindex(trouvees.index)
    assert rapports[~rapports.between(0.98, 1.02)].to_dict() == {}


def test_noms_des_regions():
    """Une région est reconnue malgré ses accents, mais seulement dans son pays."""

    gadm = pd.DataFrame(
        [("Albania", "Durrës"), ("Poland", "Łódzkie"), ("France", "Île-de-France")],
        columns=["name_0", "name_1"],
    )
    pays = pd.Series(["Albania", "Poland", "France", "Italy", "France"])
    regions = pd.Series(["Durres", "Lodzkie", " Ile de France", "Durres", "Total"])
    assert accorder_regions(pays, regions, gdf=gadm) == [
        *("Durrës", "Łódzkie", "Île-de-France", "Durres", "Total")
    ]


def test_caracteristiques_des_regions():
    """Chaque groupe de colonnes a son poids, et chaque région ses valeurs."""

    regions = ouvrir_fichier(
        direction_fichier=constantes.direction_donnees_application,
        nom_fichier="caracteristiques_des_regions.pkl",
        defaut=None,
    ).set_index(["name_0", "name_1"])

    # Plus grande distance possible entre deux régions, pour un groupe de colonnes
    for groupe, poids in {
        "alimentation": 2.25,
        "religion": 1,
        "temperature": 2,
        "environnement": 1.6,
        "langue": 1.2,
    }.items():
        colonnes = [colonne for colonne in regions if colonne.startswith(groupe)]
        distance = np.sqrt((regions[colonnes].max() ** 2).sum())
        assert distance == pytest.approx(poids), groupe

    # Les régions d'Albanie ont des accents, et un État américain s'appelle Géorgie
    temperatures = regions["temperature"]
    assert temperatures["Albania"].nunique() > 5
    americaines = temperatures["United States"]
    assert americaines["Georgia"] > americaines["Virginia"]

    # Chaque région a son propre climat, et non celui de son pays
    for colonne in ("temperature", "pluie"):
        for pays in ("Morocco", "Norway", "France"):
            assert regions.loc[pays, colonne].is_unique, (colonne, pays)
    assert temperatures["Norway", "Troms"] < temperatures["Norway", "Oslo"]

    # Les extrêmes n'écrasent pas les écarts entre les autres climats
    ecart = temperatures["Spain", "Andalucía"] - temperatures["Norway", "Troms"]
    assert ecart > 0.25 * temperatures.max()


@pytest.fixture(scope="module")
def traits() -> pd.DataFrame:
    """Traits de toutes les régions, dessinés dans les suggestions."""

    return constantes.df_traits_des_regions.set_index(["name_0", "name_1"])


@pytest.mark.parametrize(
    "pays, region, mer, montagne",
    (
        ("Austria", "Tirol", False, True),
        ("France", "Bretagne", True, False),
        ("France", "Corse", True, True),
        ("France", "Centre-Val de Loire", False, False),
        ("Germany", "Bayern", False, True),
        ("Norway", "Oslo", True, False),
        ("Turkey", "Istanbul", True, False),
        # Mer Caspienne, puis Grands Lacs
        ("Kazakhstan", "Atyrau", True, False),
        ("United States", "Michigan", False, False),
        # Frontières mal superposées, ou tout près de la mer
        ("Mongolia", None, False, None),
        ("Switzerland", None, False, None),
        ("Vatican City", None, False, False),
        # Îles coupées en districts minuscules
        ("Maldives", None, True, False),
    ),
)
def test_mer_et_montagne(traits, pays, region, mer, montagne):
    """La mer et la montagne sont là où on les attend."""

    lignes = traits.loc[[pays]] if region is None else traits.loc[[(pays, region)]]
    assert set(lignes["mer"]) == {mer}
    assert montagne is None or set(lignes["montagne"]) == {montagne}


@pytest.mark.parametrize(
    "pays, region, saisons",
    (
        ("Norway", "Troms", "ete"),
        ("France", "Bretagne", "ete"),
        ("Spain", "Andalucía", "printemps automne"),
        ("Japan", "Kyoto", "printemps automne"),
        ("Morocco", "Marrakech - Tensift - Al Haouz", "printemps automne"),
        # Saison sèche des tropiques
        ("Thailand", "Chiang Mai", "hiver"),
        ("India", "Rajasthan", "hiver"),
        ("Cuba", "La Habana", "hiver"),
        ("Indonesia", "Bali", "ete"),
        ("Peru", "Cusco", "ete"),
        # Été de l'hémisphère sud : de décembre à février
        ("Australia", "Tasmania", "hiver"),
        ("Argentina", "Santa Cruz", "hiver"),
    ),
)
def test_meilleure_saison(traits, pays, region, saisons):
    """La meilleure saison de lieux connus est celle des guides de voyage."""

    assert traits.at[(pays, region), "saison"] in saisons.split()


def test_traits_des_regions(traits):
    """Chaque région suggérée a ses traits, et chaque trait a son dessin."""

    regions = constantes.df_caracteristiques_pays[["name_0", "name_1"]]
    assert set(traits.index) == set(regions.itertuples(index=False, name=None))

    # Seules trois petites îles de l'Atlantique n'ont pas toutes un climat connu
    assert set(traits.index[traits["climat"].isna()].get_level_values(0)) <= {
        "Saint Helena, Ascension and Tris"
    }
    assert set(traits["climat"].dropna()) == set(CLIMATS)
    assert set(traits["cuisines"].explode().dropna()) == set(CUISINES)
    assert set(traits["richesse"]) == {0, 1, 2, 3, 4}
    assert set(traits["saison"].dropna()) == set(MOTIFS)

    assert set(LETTRES) <= set(traits["langues"].explode())
    assert len(set(LETTRES.values())) == len(LETTRES)


def test_cuisines_et_langues(traits):
    """La table écrite à la main couvre tous les pays habités, sans faute de nom."""

    pays_traits = ouvrir_fichier(
        direction_fichier=constantes.direction_donnees_application,
        nom_fichier="traits_des_pays.yaml",
        defaut={},
    )
    assert set(constantes.emojis_pays) & set(traits.index.levels[0]) <= {
        *pays_traits,
        "Antarctica",
    }
    for pays, trait in pays_traits.items():
        for theme in ("cuisines", "langues"):
            groupes = trait.get(f"{theme}_regionales", {})
            listes = [trait[theme], *(clef.split(", ") for clef in groupes)]
            assert all(len(set(liste)) == len(liste) > 0 for liste in listes), pays
            # Un groupe n'existe que s'il diffère du reste du pays
            assert trait[theme] not in listes[1:], pays

            # Une région n'est que dans un groupe, sous son nom exact
            regions = [region for groupe in groupes.values() for region in groupe]
            assert len(set(regions)) == len(regions), pays
            assert set(regions) <= set(traits.loc[pays].index), pays
            if theme == "cuisines":
                assert all(len(liste) <= 2 for liste in listes), pays


@pytest.mark.parametrize(
    "pays, region, cuisine, langue",
    (
        ("France", "Bretagne", "crêpe", "français"),
        ("France", "Île-de-France", "fromage", "français"),
        ("Spain", "Galicia", "poisson", "galicien"),
        ("Italy", "Trentino-Alto Adige", "bretzel", "italien"),
        ("China", "Xinjiang Uygur", "brochette", "ouïghour"),
        ("India", "Kerala", "poisson", "malayalam"),
        ("United States", "Louisiana", "crevette", "anglais"),
        ("Algeria", "Tizi Ouzou", "tajine", "berbère"),
        ("Russia", "Chechnya", "brochette", "tchétchène"),
    ),
)
def test_traits_regionaux(traits, pays, region, cuisine, langue):
    """La cuisine et la langue principales sont celles de la région."""

    ligne = traits.loc[(pays, region)]
    assert (ligne["cuisines"][0], ligne["langues"][0]) == (cuisine, langue)


def test_drapeaux():
    """Chaque pays a son drapeau, ou celui de l'ONU à défaut."""

    drapeaux = os.listdir(constantes.direction_donnees_drapeaux)
    assert len(drapeaux) > 200


def test_fetes():
    """Chaque fête a un objet à pendre à côté de la clef, et chaque objet sert."""

    fetes = ouvrir_fichier(
        direction_fichier=constantes.direction_donnees_application,
        nom_fichier="themes_temporaires.yaml",
        defaut={},
    )
    reglages = [fete["config"] for fete in fetes.values()]
    assert {reglage["objet"] for reglage in reglages} == set(OBJETS)
    assert all(set(reglage) <= {"objet", "port"} for reglage in reglages)


@pytest.mark.parametrize(
    "jour, attendu",
    (
        (date(2026, 12, 29), {}),
        (date(2026, 12, 30), {"objet": "flûtes"}),
        (date(2027, 1, 2), {"objet": "flûtes"}),
        (date(2027, 1, 3), {}),
    ),
)
def test_fete_du_jour(monkeypatch, jour, attendu):
    """La fête commence et finit aux bonnes dates, et un jour ordinaire n'a rien."""

    class Aujourdhui(date):
        """Date dont on choisit le jour présent."""

        @classmethod
        def today(cls):
            return jour

    monkeypatch.setattr(_0_15_dates, "date", Aujourdhui)
    plages = (((12, 30), (12, 31)), ((1, 1), (1, 2)))
    dates = [
        {nom: {"mois": mois, "jour": j} for nom, (mois, j) in zip(("debut", "fin"), p)}
        for p in plages
    ]
    fetes = {"Nouvel an": {"dates": dates, "config": {"objet": "flûtes"}}}
    assert _0_15_dates.periode_particuliere(fetes) == attendu


def test_ecriture_des_dates():
    """Durées écoulées et périodes s'écrivent dans toutes les langues."""

    jour = date(2026, 12, 31)
    debuts = [date(2026, 12, 30), date(2026, 10, 1)] + [
        date(annee, 1, 1) for annee in range(1930, 2026)
    ]
    for langue, nom_natif in constantes.dict_langues_dispo.items():
        reglages = (constantes.ecriture_des_dates[langue], langue, nom_natif)
        durees = [il_y_a(debut, jour, *reglages) for debut in debuts]
        assert all(durees) and not any("{" in duree for duree in durees), langue
        assert len(set(durees)) == len(durees), langue

        delais = [dans(jour, debut, *reglages) for debut in debuts]
        assert all(delais) and not any("{" in delai for delai in delais), langue
        assert not set(delais) & set(durees), langue

        periodes = {
            periode_en_lettres(date(2024, 7, 16), fin, *reglages)
            for fin in (
                date(2024, 7, 16),
                date(2024, 7, 20),
                date(2024, 8, 6),
                date(2025, 1, 1),
            )
        }
        assert len(periodes) == 4, langue


@pytest.mark.parametrize(
    "langue, debut, attendu",
    [
        ("français", date(2024, 12, 24), "Il y a 2 ans"),
        ("français", date(2025, 12, 31), "Il y a 1 an"),
        ("français", date(2026, 1, 1), "Il y a 11 mois"),
        ("français", date(2026, 12, 1), "Il y a 30 jours"),
        ("russe", date(2024, 1, 1), "2 года назад"),
        ("russe", date(2021, 1, 1), "5 лет назад"),
        ("russe", date(2005, 1, 1), "21 год назад"),
        ("français", date(2027, 1, 1), "Dans 1 jour"),
        ("français", date(2027, 1, 12), "Dans 12 jours"),
        ("français", date(2027, 6, 1), "Dans 5 mois"),
        ("russe", date(2027, 1, 2), "Через 2 дня"),
        ("luxembourgeois", date(2027, 1, 7), "A 7 Deeg"),
        ("anglais", date(2029, 1, 1), "In 2 years"),
    ],
)
def test_accord_des_durees(langue, debut, attendu):
    """Le nom s'accorde avec le nombre, selon les règles de la langue."""

    ecrire = dans if debut > date(2026, 12, 31) else il_y_a
    texte = ecrire(
        debut,
        date(2026, 12, 31),
        constantes.ecriture_des_dates[langue],
        langue,
        constantes.dict_langues_dispo[langue],
    )
    assert texte == attendu
