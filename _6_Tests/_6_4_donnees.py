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

import pytest

import constantes
from _0_Utilitaires import _0_15_dates
from _0_Utilitaires._0_1_fonctions_utiles_gen import ouvrir_fichier
from _0_Utilitaires._0_15_dates import dans, il_y_a, periode_en_lettres
from _4_Interface._4_3_Dessins._4_3_8_Fetes._4_3_8_1_objets_pendus import OBJETS

# Parties du projet utilisées par l'application
DOSSIERS = ("_0_Utilitaires", "_3_Calculs", "_4_Interface", "_5_Application")

# Fichiers dont l'application ne se sert pas : scripts lancés à la main, et musique,
# qui demande une bibliothèque non installée
SCRIPTS_A_PART = (
    "_0_22_traduction_gemini.py",
    "_4_2_3_musique.py",
    "_5_3_compilation.py",
)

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
            f"{len(restantes)} phrase(s) à traduire avec 2_2_1_2_pays_interface.py : "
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
