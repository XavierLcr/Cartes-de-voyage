################################################################################
# Projet de cartes de voyage                                                   #
# Application principale                                                       #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


import multiprocessing, os, sys, warnings

# PyQt6
from PyQt6.QtWidgets import QApplication, QSplashScreen
from PyQt6.QtGui import QPixmap
from PyQt6.QtCore import Qt, qInstallMessageHandler

# Scripts et fonctions du projet
import constantes
from _0_Utilitaires import _0_01_fonctions_generales
from _0_Utilitaires._0_11_pop_up import PopupErreur, PopupInfo
from _0_Utilitaires._0_23_journal import (
    journal,
    lire_erreurs,
    noter_erreur_imprevue,
    noter_message_qt,
)
from _5_Application._5_2_classe_principale import MesVoyagesApplication
from _5_Application._5_4_dossier_personnel import (
    preparer_dossier_profils,
    verrouiller,
)

# Suppression d'alertes, d'avis et de messages additionnels
warnings.filterwarnings("ignore")
os.environ["QT_LOGGING_RULES"] = "qt.text.font.db=false"


# 1 -- Import des données ------------------------------------------------------


## 1.1 -- Superficie des territoires -------------------------------------------


df_superficie = _0_01_fonctions_generales.ouvrir_fichier(
    direction_fichier=constantes.direction_donnees_application,
    nom_fichier="table_superficie.pkl",
    defaut=None,
    afficher_erreur="Problème avec la table de superficie.",
)


# 2 -- Ouverture impossible ----------------------------------------------------


def phrase_ouverture(clef: str, suffixe: str = "") -> str:
    """Donne une phrase en français : la langue du profil n'est pas encore connue."""

    # Les phrases peuvent elles-mêmes être le fichier introuvable
    secours = {
        "erreur_ouverture": "L'application n'a pas pu s'ouvrir",
        "application_deja_ouverte": "L'application est déjà ouverte",
    }
    return constantes.phrases_interface.get(clef, secours.get(clef, clef)) + suffixe


def expliquer_echec_ouverture() -> None:
    """Affiche une fenêtre, sans laquelle l'application semblerait ne rien faire."""

    # Des fichiers absents ou illisibles sont la cause la plus probable
    fichiers = [nom for noms in lire_erreurs().values() for nom in noms]

    PopupErreur(traducteur=phrase_ouverture).montrer(
        clef="erreur_ouverture", precisions=fichiers
    )


# 3 -- Lancement de la classe principale ---------------------------------------


if __name__ == "__main__":

    # Dans le .exe, la publication des cartes relance ce même programme : il crée
    # alors les cartes puis s'arrête ici, sans ouvrir de deuxième fenêtre.
    multiprocessing.freeze_support()

    # Une erreur imprévue est notée et signalée, sans fermer l'application
    sys.excepthook = noter_erreur_imprevue
    qInstallMessageHandler(noter_message_qt)

    app = QApplication(sys.argv)

    # Deux applications ouvertes effaceraient les modifications l'une de l'autre
    verrou = verrouiller(constantes.direction_personnelle)
    if verrou is None:
        PopupInfo().montrer(
            titre=phrase_ouverture("pop_up_attention_titre"),
            contenu=phrase_ouverture("application_deja_ouverte", suffixe="."),
            temps_max=None,
        )
        sys.exit(0)

    # Affichage du logo en splash screen
    splash = QSplashScreen(
        QPixmap(
            os.path.join(
                constantes.direction_donnees_application, "icone_application.ico"
            )
        ),
        Qt.WindowType.WindowStaysOnTopHint,
    )
    splash.show()
    app.processEvents()  # Force l'affichage

    # Lancement de la fenêtre principale
    try:
        window = MesVoyagesApplication(
            constantes=constantes,
            direction_profils=preparer_dossier_profils(
                ancien=constantes.direction_donnees_application,
                nouveau=constantes.direction_profils,
            ),
            df_superficie=df_superficie,
        )
    except Exception:
        journal.exception("L'application n'a pas pu s'ouvrir")
        splash.close()
        expliquer_echec_ouverture()
        sys.exit(1)

    window.show()

    # Fermeture du splash
    splash.finish(window)

    resultat = app.exec()
    verrou.unlock()
    sys.exit(resultat)
