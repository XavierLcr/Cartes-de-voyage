################################################################################
# Projet de cartes de voyage                                                   #
# _6_Tests                                                                     #
# 6.3 – Journal des erreurs                                                    #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


import os
import sys

from _0_Utilitaires._0_1_fonctions_utiles_gen import ouvrir_fichier
from _0_Utilitaires._0_23_journal import (
    journal,
    lire_erreurs,
    masquer_donnees_privees,
    noter_erreur_imprevue,
    signaler_erreur,
)


# 1 -- Contenu du journal ------------------------------------------------------


def test_donnees_privees():
    """L'adresse e-mail et le nom de session n'apparaissent jamais."""

    dossier = os.path.join(os.path.expanduser("~"), "Documents", "cartes.yaml")
    texte = masquer_donnees_privees(f"{dossier} envoyé à camille.martin@exemple.fr")
    assert os.path.expanduser("~") not in texte
    assert "camille" not in texte
    assert "cartes.yaml" in texte


def test_erreur_notee_une_fois(journal_vide):
    """Une erreur répétée à chaque image ne remplit pas le journal."""

    for _ in range(50):
        try:
            raise ValueError("Dessin impossible")
        except ValueError:
            journal.exception("Dessin raté")

    contenu = journal_vide()
    assert contenu.count("Dessin raté") == 1
    assert "ValueError: Dessin impossible" in contenu


def test_erreur_imprevue(journal_vide):
    """Une erreur que rien n'attrape est notée, puis signalée une seule fois."""

    for _ in range(2):
        try:
            {}["clef absente"]
        except KeyError:
            noter_erreur_imprevue(*sys.exc_info())

    assert "KeyError" in journal_vide()
    assert len(lire_erreurs()) == 1


# 2 -- Messages à l'écran ------------------------------------------------------


def test_erreurs_reunies(journal_vide):
    """Deux fichiers illisibles donnent un seul message."""

    signaler_erreur("erreur_donnees", precision="a.pkl")
    signaler_erreur("erreur_donnees", precision="b.pkl")
    signaler_erreur("erreur_donnees", precision="b.pkl")
    assert lire_erreurs() == {("erreur_donnees", ()): ["a.pkl", "b.pkl"]}
    assert lire_erreurs() == {}


def test_fichier_de_donnees_illisible(tmp_path, journal_vide):
    """Un fichier abîmé donne la valeur par défaut, et l'utilisateur est prévenu."""

    (tmp_path / "abime.yaml").write_text("a: [", encoding="utf-8")
    resultat = ouvrir_fichier(
        direction_fichier=str(tmp_path),
        nom_fichier="abime.yaml",
        defaut={"a": 1},
        afficher_erreur="Fichier abîmé",
    )
    assert resultat == {"a": 1}
    assert "Fichier abîmé" in journal_vide()
    assert lire_erreurs() == {("erreur_donnees", ()): ["abime.yaml"]}
