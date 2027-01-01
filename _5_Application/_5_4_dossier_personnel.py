################################################################################
# Projet de cartes de voyage                                                   #
# _5_Application                                                               #
# 5.4 – Dossier personnel : déménagement des profils et ouverture unique       #
################################################################################


# Les profils étaient rangés dans le dossier de l'application. Ils sont maintenant
# dans le dossier personnel de Windows : remplacer l'application ne les efface plus.


# 0 -- Initialisation ----------------------------------------------------------


import filecmp
import os
import shutil

from PyQt6.QtCore import QLockFile

from _0_Utilitaires._0_23_journal import journal

NOM_SAUVEGARDE = "sauvegarde_utilisateurs.yaml"
NOM_COPIES = "Sauvegardes"

# Ajouté au nom de ce qui est en train d'être copié
SUFFIXE_EN_COURS = " (en cours)"


# 1 -- Déménagement des profils ------------------------------------------------


def contient_des_profils(dossier: str) -> bool:
    """Indique si un dossier contient une sauvegarde, ou au moins une copie."""

    copies = os.path.join(dossier, NOM_COPIES)
    return os.path.exists(os.path.join(dossier, NOM_SAUVEGARDE)) or (
        os.path.isdir(copies) and bool(os.listdir(copies))
    )


def copier_fichier(source: str, destination: str) -> None:
    """Copie un fichier, et vérifie que les deux sont identiques."""

    shutil.copy2(source, destination)
    if not filecmp.cmp(source, destination, shallow=False):
        raise OSError(f"Copie différente de l'original : {os.path.basename(source)}")


def copier_profils(ancien: str, nouveau: str) -> None:
    """
    Copie la sauvegarde et ses copies de secours, sans toucher aux originaux.

    Tout est d'abord copié sous un nom provisoire : une copie interrompue ne peut pas
    passer pour de vrais profils.
    """

    os.makedirs(nouveau, exist_ok=True)
    sauvegarde, copies = (
        os.path.join(nouveau, nom) for nom in (NOM_SAUVEGARDE, NOM_COPIES)
    )

    # Reste d'un déménagement interrompu
    shutil.rmtree(copies + SUFFIXE_EN_COURS, ignore_errors=True)

    source = os.path.join(ancien, NOM_COPIES)
    a_des_copies = os.path.isdir(source) and bool(os.listdir(source))
    if a_des_copies:
        shutil.copytree(source, copies + SUFFIXE_EN_COURS, copy_function=copier_fichier)

    source = os.path.join(ancien, NOM_SAUVEGARDE)
    if os.path.exists(source):
        copier_fichier(source, sauvegarde + SUFFIXE_EN_COURS)
        os.replace(sauvegarde + SUFFIXE_EN_COURS, sauvegarde)

    if a_des_copies:
        if os.path.isdir(copies):
            os.rmdir(copies)
        os.rename(copies + SUFFIXE_EN_COURS, copies)


def preparer_dossier_profils(ancien: str, nouveau: str) -> str:
    """
    Renvoie le dossier des profils, après y avoir copié ceux de l'ancien.

    Des profils déjà présents dans le nouveau dossier ne sont jamais remplacés. Si la
    copie échoue, l'ancien dossier sert encore, et elle sera tentée à l'ouverture
    suivante.
    """

    if contient_des_profils(nouveau) or not contient_des_profils(ancien):
        return nouveau

    try:
        copier_profils(ancien=ancien, nouveau=nouveau)
    except OSError:
        journal.exception("Déménagement des profils impossible")
        # La sauvegarde principale est la première à prendre son nom définitif
        return nouveau if contient_des_profils(nouveau) else ancien

    return nouveau


# 2 -- Une seule application ouverte -------------------------------------------


def verrouiller(dossier: str) -> QLockFile | None:
    """
    Réserve le dossier personnel à cette application, jusqu'à sa fermeture.

    Renvoie None si une autre l'utilise déjà : chacune effacerait les modifications
    de l'autre. Le verrou laissé par une application arrêtée brutalement est ignoré.
    """

    try:
        os.makedirs(dossier, exist_ok=True)
    except OSError:
        journal.exception("Dossier personnel impossible à créer")

    verrou = QLockFile(os.path.join(dossier, "application_ouverte.lock"))
    verrou.setStaleLockTime(0)

    # Un dossier où il est impossible d'écrire ne doit pas empêcher l'ouverture
    if not verrou.tryLock(200) and (
        verrou.error() == QLockFile.LockError.LockFailedError
    ):
        return None
    return verrou
