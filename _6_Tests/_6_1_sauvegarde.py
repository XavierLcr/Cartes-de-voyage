################################################################################
# Projet de cartes de voyage                                                   #
# _6_Tests                                                                     #
# 6.1 – La sauvegarde ne perd jamais un voyage                                 #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


import copy
import os
from datetime import datetime, timedelta

import pytest
import yaml

from _5_Application import _5_1_gestion_sauvegarde, _5_4_dossier_personnel
from _5_Application._5_1_gestion_sauvegarde import CopiesSecours, Sauvegarde
from _5_Application._5_4_dossier_personnel import (
    preparer_dossier_profils,
    verrouiller,
)

NOM_FICHIER = "sauvegarde_utilisateurs.yaml"


@pytest.fixture
def dossier(tmp_path, profils) -> str:
    """Dossier qui contient déjà la sauvegarde des profils fictifs."""

    with open(tmp_path / NOM_FICHIER, "w", encoding="utf-8") as fichier:
        yaml.safe_dump(profils, fichier, allow_unicode=True)
    return str(tmp_path)


def lire(dossier: str) -> dict:
    """Relit le fichier de sauvegarde, sans passer par l'application."""

    with open(os.path.join(dossier, NOM_FICHIER), encoding="utf-8") as fichier:
        return yaml.safe_load(fichier)


# 1 -- Lecture et écriture -----------------------------------------------------


def test_premiere_utilisation(tmp_path):
    """Sans fichier, la sauvegarde est vide et rien n'est signalé."""

    sauvegarde = Sauvegarde(str(tmp_path))
    assert sauvegarde.sauvegarde_vide()
    assert sauvegarde.probleme_ouverture is None


def test_profils_retrouves(dossier, profils):
    """Les profils enregistrés sont relus à l'identique."""

    sauvegarde = Sauvegarde(dossier)
    assert sauvegarde.renvoyer_liste_profils() == sorted(profils)
    assert sauvegarde.renvoyer_profil("Camille") == profils["Camille"]


def test_anciens_noms_des_lieux(tmp_path, profils):
    """Une sauvegarde où les lieux sont dans region et dep s'ouvre normalement."""

    attendus = copy.deepcopy(profils["Camille"]["dictionnaire_voyages"])
    for voyage in profils["Camille"]["dictionnaire_voyages"].values():
        voyage["region"] = voyage.pop("granu_1")
        voyage["dep"] = voyage.pop("granu_2")
    with open(tmp_path / NOM_FICHIER, "w", encoding="utf-8") as fichier:
        yaml.safe_dump(profils, fichier, allow_unicode=True)

    profil = Sauvegarde(str(tmp_path)).renvoyer_profil("Camille")
    assert profil["dictionnaire_voyages"] == attendus


def test_enregistrement(dossier, profils):
    """Un profil modifié est écrit ; les autres ne bougent pas."""

    camille = profils["Camille"]
    camille["dictionnaire_voyages"]["voyage_0000000004"]["nom"] = "Été 2021"
    Sauvegarde(dossier).actualiser_profil(parametres=camille, date_publication=False)

    contenu = lire(dossier)
    assert contenu["Camille"]["dictionnaire_voyages"]["voyage_0000000004"]["nom"] == (
        "Été 2021"
    )
    assert contenu["Dominique"] == profils["Dominique"]
    assert not [nom for nom in os.listdir(dossier) if nom.endswith(".tmp")]


def test_profil_renvoye_independant(dossier, profils):
    """Modifier le profil affiché ne change pas la sauvegarde en mémoire."""

    sauvegarde = Sauvegarde(dossier)
    sauvegarde.renvoyer_profil("Camille")["dictionnaire_voyages"].clear()
    assert sauvegarde.renvoyer_profil("Camille") == profils["Camille"]


def test_date_de_publication(dossier, profils):
    """Chaque publication ajoute une date, sans effacer les précédentes."""

    sauvegarde = Sauvegarde(dossier)
    for _ in range(2):
        sauvegarde.actualiser_profil(profils["Camille"], date_publication=True)
    assert len(lire(dossier)["Camille"]["date_publication"]) == 2


def test_changement_de_nom(dossier, profils):
    """Un profil renommé garde tout, à la même place, et l'ancien nom disparaît."""

    sauvegarde = Sauvegarde(dossier)
    noms = sauvegarde.renvoyer_liste_profils()
    copies = len(sauvegarde.copies.lister())
    assert sauvegarde.renommer_profil(ancien="Dominique", nouveau="Domi & Co")

    assert sauvegarde.renvoyer_liste_profils() == [
        "Domi & Co" if nom == "Dominique" else nom for nom in noms
    ]
    enregistres = lire(dossier)
    assert set(enregistres) == (set(profils) - {"Dominique"}) | {"Domi & Co"}
    assert enregistres["Domi & Co"] == profils["Dominique"] | {"nom": "Domi & Co"}
    assert enregistres["Camille"] == profils["Camille"]
    assert len(sauvegarde.copies.lister()) == copies + 1


@pytest.mark.parametrize(
    "ancien, nouveau", [("Camille", "Zoé"), ("Camille", ""), ("Inconnu", "Alix")]
)
def test_changement_de_nom_refuse(dossier, profils, ancien, nouveau):
    """Un nom vide ou déjà pris n'efface aucun profil."""

    assert not Sauvegarde(dossier).renommer_profil(ancien=ancien, nouveau=nouveau)
    assert lire(dossier) == profils


def test_suppression(dossier):
    """Un profil supprimé disparaît du fichier, mais reste dans les copies."""

    sauvegarde = Sauvegarde(dossier)
    assert sauvegarde.supprimer_profil("Dominique")
    assert not sauvegarde.supprimer_profil("Inconnu")
    assert "Dominique" not in lire(dossier)

    copies = sauvegarde.copies
    with open(
        os.path.join(copies.dossier, copies.lister()[0]), encoding="utf-8"
    ) as fichier:
        assert "Dominique" in yaml.safe_load(fichier)


# 2 -- Écriture impossible -----------------------------------------------------


def test_ecriture_impossible(dossier, profils, monkeypatch):
    """Si le fichier est bloqué, rien n'est perdu et l'essai suivant réussit."""

    sauvegarde = Sauvegarde(dossier)
    profils["Camille"]["qualite"] = 777

    def refuser(**kwargs):
        raise PermissionError("Fichier bloqué")

    with monkeypatch.context() as remplacement:
        remplacement.setattr(_5_1_gestion_sauvegarde, "exporter_fichier", refuser)
        sauvegarde.actualiser_profil(profils["Camille"], date_publication=False)
        assert sauvegarde.en_attente
        assert lire(dossier)["Camille"]["qualite"] == 400

    sauvegarde.exporter_sauvegarde()
    assert not sauvegarde.en_attente
    assert lire(dossier)["Camille"]["qualite"] == 777


def test_ecriture_interrompue(dossier, profils, monkeypatch):
    """Une coupure au milieu de l'écriture laisse l'ancien fichier intact."""

    sauvegarde = Sauvegarde(dossier)
    avant = lire(dossier)
    profils["Camille"]["dictionnaire_voyages"] = {}

    def couper(objet, fichier, **kwargs):
        fichier.write("Camille:\n  nom: Cam")
        raise OSError("Disque plein")

    with monkeypatch.context() as remplacement:
        remplacement.setattr(yaml, "dump", couper)
        sauvegarde.actualiser_profil(profils["Camille"], date_publication=False)

    assert lire(dossier) == avant
    assert not [nom for nom in os.listdir(dossier) if nom.endswith(".tmp")]


# 3 -- Copies de secours -------------------------------------------------------


def test_copie_si_voyage_modifie(dossier, profils):
    """Un voyage modifié crée une copie ; un simple réglage n'en crée pas."""

    sauvegarde = Sauvegarde(dossier)
    assert len(sauvegarde.copies.lister()) == 1  # celle de l'ouverture

    profils["Camille"]["qualite"] = 900
    sauvegarde.actualiser_profil(profils["Camille"], date_publication=False)
    assert len(sauvegarde.copies.lister()) == 1

    del profils["Camille"]["dictionnaire_voyages"]["voyage_0000000007"]
    sauvegarde.actualiser_profil(profils["Camille"], date_publication=False)
    assert len(sauvegarde.copies.lister()) == 2


def test_copies_gardees(tmp_path):
    """Toutes celles du jour, puis la dernière des dix jours précédents."""

    aujourdhui = datetime.now()
    for jour in range(15):
        for heure in ("08-00-00-000000", "20-00-00-000000"):
            date = aujourdhui - timedelta(days=jour)
            (tmp_path / f"sauvegarde_{date:%Y-%m-%d}_{heure}.yaml").touch()
    (tmp_path / "notes personnelles.txt").touch()

    copies = CopiesSecours(dossier=str(tmp_path), n_jours=10)
    copies.supprimer_anciennes()

    noms = copies.lister()
    du_jour = [nom for nom in noms if nom[11:21] == f"{aujourdhui:%Y-%m-%d}"]
    assert len(du_jour) == 2 and len(noms) == 12
    assert all("20-00-00" in nom for nom in noms if nom not in du_jour)
    assert (tmp_path / "notes personnelles.txt").exists()


def test_fichier_illisible(dossier, profils):
    """Un fichier abîmé est mis de côté, et la dernière copie prend sa place."""

    Sauvegarde(dossier)
    with open(os.path.join(dossier, NOM_FICHIER), "w", encoding="utf-8") as fichier:
        fichier.write("Camille: {nom: [")

    sauvegarde = Sauvegarde(dossier)
    assert sauvegarde.probleme_ouverture[0] == "sauvegarde_recuperee"
    assert sauvegarde.renvoyer_profil("Camille") == profils["Camille"]
    assert lire(dossier) == profils
    assert [nom for nom in os.listdir(dossier) if "illisible" in nom]


def test_fichier_supprime(dossier, profils):
    """Sans le fichier principal, les profils reviennent de la dernière copie."""

    Sauvegarde(dossier)
    os.remove(os.path.join(dossier, NOM_FICHIER))
    assert Sauvegarde(dossier).renvoyer_profil("Camille") == profils["Camille"]


def test_fichier_illisible_sans_copie(tmp_path):
    """Sans copie, l'application s'ouvre et le fichier abîmé est conservé."""

    (tmp_path / NOM_FICHIER).write_text("Camille: {nom: [", encoding="utf-8")
    sauvegarde = Sauvegarde(str(tmp_path))
    assert sauvegarde.sauvegarde_vide()

    clef, nom = sauvegarde.probleme_ouverture
    assert clef == "sauvegarde_non_recuperee"
    assert (tmp_path / nom).read_text(encoding="utf-8") == "Camille: {nom: ["


# 4 -- Dossier personnel -------------------------------------------------------


def contenus(dossier) -> dict:
    """Contenu de tous les fichiers d'un dossier, selon leur chemin."""

    return {
        os.path.relpath(os.path.join(racine, nom), dossier): open(
            os.path.join(racine, nom), "rb"
        ).read()
        for racine, _, noms in os.walk(dossier)
        for nom in noms
    }


@pytest.fixture
def ancien(dossier, profils) -> str:
    """Ancien dossier des profils, avec des copies de secours et d'autres fichiers."""

    sauvegarde = Sauvegarde(dossier)
    sauvegarde.supprimer_profil("Dominique")
    with open(os.path.join(dossier, "emojis_pays.yaml"), "w") as fichier:
        fichier.write("France: F")
    assert len(sauvegarde.copies.lister()) == 2
    return dossier


def test_demenagement(ancien, tmp_path_factory):
    """Les profils et leurs copies sont copiés ; l'ancien dossier ne change pas."""

    nouveau = str(tmp_path_factory.mktemp("personnel") / "Mes Voyages" / "Profils")
    avant = contenus(ancien)
    assert preparer_dossier_profils(ancien=ancien, nouveau=nouveau) == nouveau

    assert contenus(ancien) == avant
    del avant["emojis_pays.yaml"]
    assert contenus(nouveau) == avant
    assert sorted(os.listdir(nouveau)) == ["Sauvegardes", NOM_FICHIER]
    assert Sauvegarde(nouveau).renvoyer_liste_profils() == ["Camille", "Zoé"]


def test_demenagement_une_seule_fois(ancien, tmp_path_factory):
    """L'ancienne sauvegarde ne remplace jamais la nouvelle, même effacée."""

    nouveau = str(tmp_path_factory.mktemp("personnel"))
    preparer_dossier_profils(ancien=ancien, nouveau=nouveau)
    Sauvegarde(nouveau).renommer_profil(ancien="Camille", nouveau="Alix")

    for _ in range(2):
        assert preparer_dossier_profils(ancien=ancien, nouveau=nouveau) == nouveau
        assert Sauvegarde(nouveau).renvoyer_liste_profils() == ["Alix", "Zoé"]
        os.remove(os.path.join(nouveau, NOM_FICHIER))


def test_demenagement_sans_ancien_profil(tmp_path):
    """Une première utilisation commence directement dans le nouveau dossier."""

    nouveau = str(tmp_path / "Profils")
    assert preparer_dossier_profils(ancien=str(tmp_path), nouveau=nouveau) == nouveau
    assert Sauvegarde(nouveau).sauvegarde_vide()


@pytest.mark.parametrize("n_reussies", [0, 1, 2])
def test_demenagement_interrompu(
    ancien, profils, tmp_path_factory, monkeypatch, journal_vide, n_reussies
):
    """Un disque plein ne fait rien perdre, et la copie reprend la fois suivante."""

    nouveau = str(tmp_path_factory.mktemp("personnel"))
    copier, faites = _5_4_dossier_personnel.shutil.copy2, []

    def copier_puis_echouer(source, destination):
        if len(faites) == n_reussies:
            raise OSError("Disque plein")
        faites.append(source)
        return copier(source, destination)

    with monkeypatch.context() as remplacement:
        remplacement.setattr(
            _5_4_dossier_personnel.shutil, "copy2", copier_puis_echouer
        )
        assert preparer_dossier_profils(ancien=ancien, nouveau=nouveau) == ancien
    if n_reussies == 0:  # la même erreur n'est notée qu'une fois par minute
        assert "Disque plein" in journal_vide()

    assert preparer_dossier_profils(ancien=ancien, nouveau=nouveau) == nouveau
    attendus = contenus(ancien)
    del attendus["emojis_pays.yaml"]
    assert contenus(nouveau) == attendus


def test_une_seule_application_ouverte(qapp, tmp_path):
    """Une deuxième application est refusée, tant que la première est ouverte."""

    dossier = str(tmp_path / "Mes Voyages")
    premiere = verrouiller(dossier)
    assert premiere is not None and verrouiller(dossier) is None
    premiere.unlock()
    assert verrouiller(dossier) is not None
