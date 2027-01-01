################################################################################
# Projet de cartes de voyage                                                   #
# _6_Tests                                                                     #
# Préparation commune à tous les tests                                         #
################################################################################


# Les tests n'ont aucune conséquence : la vraie sauvegarde, le vrai journal, le
# compte e-mail et Internet leur sont inaccessibles, et rien ne s'affiche à l'écran.


# 0 -- Initialisation ----------------------------------------------------------


import copy
import os
import socket
import tempfile

# Dossier personnel de Windows pendant les tests, pour tous les programmes lancés. À
# choisir avant d'importer les constantes, qui en déduisent leurs chemins.
DOSSIER_WINDOWS = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
os.environ["APPDATA"] = DOSSIER_WINDOWS.name

import pytest
import yaml

import constantes
from _0_Utilitaires import _0_11_pop_up, _0_17_compte_email
from _0_Utilitaires._0_01_fonctions_generales import ouvrir_fichier
from _0_Utilitaires._0_23_journal import (
    chemin_du_journal,
    configurer_journal,
    lire_erreurs,
)
from _5_Application._5_1_gestion_sauvegarde import Sauvegarde

CHEMIN_PROFILS = os.path.join(os.path.dirname(__file__), "profils_fictifs.yaml")

# Taille de la fenêtre pendant les tests : la plus petite prévue
LARGEUR, HAUTEUR = 1000, 560


# 1 -- Partage du travail ------------------------------------------------------


def pytest_addoption(parser):
    """Ajoute l'option qui coupe un long fichier de tests en plusieurs parties."""

    parser.addoption("--partie", default="1/1", help="2/3 : un test sur 3, dès le 2e")


def pytest_collection_modifyitems(config, items):
    """Ne garde que les tests de la partie demandée."""

    numero, total = map(int, config.getoption("--partie").split("/"))
    items[:] = items[numero - 1 :: total]


# 2 -- Protection des vraies données -------------------------------------------


class Fenetres(list):
    """
    Fenêtres que l'application aurait ouvertes : couples (classe, contenu).

    Elles ne s'affichent pas, sinon le test attendrait un clic. Les réponses aux
    questions sont choisies par le test.
    """

    def __init__(self):
        super().__init__()
        self.preparer()

    def preparer(self):
        """Oublie tout avant un nouveau test."""

        self.clear()
        self.oui = False
        self.texte = None

    def noms(self) -> list[str]:
        """Classes des fenêtres ouvertes, dans l'ordre."""

        return [nom for nom, _ in self]


FENETRES = Fenetres()


def remplacer_fenetre(nom: str, reponse):
    """Fabrique la méthode `montrer` d'une fenêtre qui répond toute seule."""

    def montrer(self, *args, **kwargs):
        FENETRES.append((nom, kwargs or args))
        return reponse()

    return montrer


def refuser_connexion(*args, **kwargs):
    """Répond comme un ordinateur sans Internet."""

    raise ConnectionRefusedError("Internet est coupé pendant les tests")


@pytest.fixture(scope="session", autouse=True)
def isolement(tmp_path_factory):
    """Rend impossible tout effet hors du dossier temporaire des tests."""

    configurer_journal(
        chemin=str(tmp_path_factory.mktemp("journal") / "erreurs.log"),
        version=constantes.version_logiciel,
        console=False,
    )

    initialiser = Sauvegarde.__init__

    def initialiser_ailleurs(self, chemin_sauvegarde):
        assert not os.path.abspath(chemin_sauvegarde).startswith(
            constantes.direction_base
        ), "Un test ne doit pas ouvrir la vraie sauvegarde"
        initialiser(self, chemin_sauvegarde)

    with pytest.MonkeyPatch.context() as remplacement:
        remplacement.setattr(Sauvegarde, "__init__", initialiser_ailleurs)
        remplacement.setattr(socket.socket, "connect", refuser_connexion)
        remplacement.setattr(_0_17_compte_email, "win32cred", None)
        remplacement.setattr(os, "startfile", lambda *args: None)

        for nom, reponse in {
            "PopupInfo": lambda: None,
            "PopupErreur": lambda: None,
            "PopupOuiNon": lambda: FENETRES.oui,
            "PopupSaisieTexte": lambda: FENETRES.texte,
        }.items():
            remplacement.setattr(
                getattr(_0_11_pop_up, nom),
                "montrer",
                remplacer_fenetre(nom, reponse),
            )
        yield


# 3 -- Outils des tests --------------------------------------------------------


@pytest.fixture
def fenetres():
    """Fenêtres ouvertes pendant le test."""

    FENETRES.preparer()
    return FENETRES


def lire_journal() -> str:
    """Contenu du journal des erreurs."""

    chemin = chemin_du_journal()
    if chemin is None:
        return ""
    with open(chemin, encoding="utf-8") as fichier:
        return fichier.read()


def vider_journal():
    """Efface le journal des tests et les erreurs qui attendent d'être montrées."""

    lire_erreurs()
    if (chemin := chemin_du_journal()) is not None:
        os.remove(chemin)


@pytest.fixture
def journal_vide():
    """Part d'un journal vide, et le donne à lire au test."""

    vider_journal()
    yield lire_journal
    vider_journal()


@pytest.fixture
def sans_erreur(fenetres):
    """Vérifie qu'un usage normal ne note et ne montre aucune erreur."""

    vider_journal()
    yield
    journal, erreurs = lire_journal(), lire_erreurs()
    vider_journal()
    assert journal == "" and not erreurs
    assert "PopupErreur" not in fenetres.noms(), fenetres


# 4 -- Profils et application --------------------------------------------------


@pytest.fixture(scope="session")
def _profils():
    with open(CHEMIN_PROFILS, encoding="utf-8") as fichier:
        return yaml.safe_load(fichier)


@pytest.fixture
def profils(_profils) -> dict:
    """Copie des profils fictifs, que le test peut modifier."""

    return copy.deepcopy(_profils)


@pytest.fixture(scope="module")
def ouvrir_application(qapp, tmp_path_factory):
    """
    Donne la fonction qui ouvre l'application avec des profils fictifs.

    Tout se passe comme dans la vraie, mais la fenêtre reste invisible.
    """

    from PyQt6.QtCore import Qt

    from _5_Application._5_2_classe_principale import MesVoyagesApplication

    ouvertes = []
    superficies = ouvrir_fichier(
        direction_fichier=constantes.direction_donnees_application,
        nom_fichier="table_superficie.pkl",
        defaut=None,
    )

    def ouvrir(profils: dict):
        dossier = tmp_path_factory.mktemp("sauvegarde")
        if profils:
            with open(
                dossier / "sauvegarde_utilisateurs.yaml", "w", encoding="utf-8"
            ) as fichier:
                yaml.safe_dump(profils, fichier, allow_unicode=True)

        application = MesVoyagesApplication(
            constantes=constantes,
            direction_profils=str(dossier),
            df_superficie=superficies,
        )
        application.setAttribute(Qt.WidgetAttribute.WA_DontShowOnScreen)
        application.resize(LARGEUR, HAUTEUR)
        application.show()
        qapp.processEvents()
        ouvertes.append(application)
        return application

    yield ouvrir

    for application in ouvertes:
        application.close()


@pytest.fixture(scope="module")
def application(ouvrir_application, _profils):
    """Application ouverte une seule fois pour tous les tests d'un fichier."""

    return ouvrir_application(copy.deepcopy(_profils))


@pytest.fixture
def camille(application):
    """Application où le profil complet est affiché, dans son état d'origine."""

    choisir_profil(application, "Camille")
    return application


def choisir_profil(application, nom: str):
    """Affiche un profil, comme avec la liste déroulante."""

    if application.nom_individu.currentText() != nom:
        application.nom_individu.setCurrentText(nom)
    assert application.profil_actif == nom
