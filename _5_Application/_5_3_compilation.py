################################################################################
# Projet de cartes de voyage                                                   #
# _5_Application/                                                              #
# 5.3 – Création du .exe de l'application                                      #
################################################################################


# Lancement, depuis n'importe quel dossier :
#     python _5_3_compilation.py              crée l'application
#     python _5_3_compilation.py --archive    crée aussi le .zip à diffuser


# 0 -- Initialisation ----------------------------------------------------------


import argparse
import importlib
import io
import os
import shutil
import sys
import time
import zipfile

from cx_Freeze import Executable, setup

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import constantes


NOM_APPLICATION = "Mes Voyages"

# Emplacement des données dans l'application, tel que lu par constantes.py
DOSSIER_GEOGRAPHIQUE = os.path.join("Données", "1 – Données géographiques")
DOSSIER_APPLICATION = os.path.join("Données", "2 – Données application")
DOSSIER_TRADUCTIONS = os.path.join("Données", "3 – Traductions")

# L'application ne descend pas en dessous des départements (niveau 2)
TABLES_GEOGRAPHIQUES = (
    "carte_monde_lacs.pkl",
    "carte_monde_niveau_0.pkl",
    "carte_monde_niveau_1.pkl",
    "carte_monde_niveau_2.pkl",
)

# Modules chargés par leur nom, donc invisibles pour cx_Freeze
MODULES_A_AJOUTER = [
    "_4_Interface._4_4_Icones_pays",
    "numba",
    # Utilisé par Numba pour les normes de l'onglet 4.3
    "scipy.linalg",
    # Ancien emplacement, demandé par la table des lacs
    "numpy.core",
]

# Fichier de secrets, réservé aux scripts de préparation
MODULE_SECRETS = "clefs_et_mots_de_passe"

# Outils de développement, que des bibliothèques proposent sans en avoir besoin
MODULES_A_EXCLURE = [
    MODULE_SECRETS,
    "IPython",
    "PyQt5",
    "_pytest",
    "debugpy",
    "google",
    "ipykernel",
    "jedi",
    "jupyter_client",
    "jupyter_core",
    "lief",
    "numba.tests",
    "pytest",
    "setuptools",
    "tkinter",
]

# Les tables géographiques, plus lourdes, ne sont pas contrôlées
TAILLE_MAX_CONTROLE = 50 * 10**6


# 1 -- Fichiers à embarquer ----------------------------------------------------


def est_un_profil(nom: str) -> bool:
    """Reconnaît les profils enregistrés et leurs copies de secours."""

    return nom.lower().startswith("sauvegarde")


def lister_fichiers() -> list[tuple[str, str]]:
    """Associe chaque fichier à embarquer à sa place dans l'application."""

    fichiers = [
        (constantes.chemin_licence, os.path.basename(constantes.chemin_licence)),
        (constantes.direction_donnees_traductions, DOSSIER_TRADUCTIONS),
    ]

    fichiers += [
        (
            os.path.join(constantes.direction_donnees_geographiques, nom),
            os.path.join(DOSSIER_GEOGRAPHIQUE, nom),
        )
        for nom in TABLES_GEOGRAPHIQUES
    ]

    fichiers += [
        (
            os.path.join(constantes.direction_donnees_application, nom),
            os.path.join(DOSSIER_APPLICATION, nom),
        )
        for nom in os.listdir(constantes.direction_donnees_application)
        if not est_un_profil(nom)
    ]

    absents = [source for source, _ in fichiers if not os.path.exists(source)]
    if absents:
        raise FileNotFoundError("Fichiers introuvables :\n" + "\n".join(absents))

    return fichiers


# 2 -- Contrôle des secrets ----------------------------------------------------


def lire_secrets() -> list[bytes]:
    """Renvoie les clefs et mots de passe à ne jamais diffuser."""

    return [
        valeur.encode("utf-8")
        for nom, valeur in vars(importlib.import_module(MODULE_SECRETS)).items()
        if nom.startswith(("clef_", "mdp_")) and isinstance(valeur, str) and valeur
    ]


def lire_fichier(nom: str, fichier):
    """Donne le nom et le contenu d'un fichier, ou de ceux d'une archive."""

    if zipfile.is_zipfile(fichier):
        with zipfile.ZipFile(fichier) as archive:
            for element in archive.infolist():
                if element.file_size < TAILLE_MAX_CONTROLE:
                    yield from lire_fichier(
                        nom=f"{nom} > {element.filename}",
                        fichier=io.BytesIO(archive.read(element)),
                    )

    elif fichier.seek(0, os.SEEK_END) < TAILLE_MAX_CONTROLE:
        fichier.seek(0)
        yield nom, fichier.read()


def lire_contenus(direction: str):
    """Parcourt tous les fichiers d'un dossier."""

    for dossier, _, fichiers in os.walk(direction):
        for nom in fichiers:
            chemin = os.path.join(dossier, nom)
            with open(chemin, "rb") as fichier:
                yield from lire_fichier(nom=chemin, fichier=fichier)


def verifier_absence_secrets(direction: str, secrets: list[bytes]) -> None:
    """Interrompt la compilation si l'application contient une donnée privée."""

    fuites = [
        nom
        for nom, contenu in lire_contenus(direction)
        if MODULE_SECRETS in nom
        or est_un_profil(os.path.basename(nom))
        or any(secret in contenu for secret in secrets)
    ]

    if fuites:
        raise RuntimeError(
            "NE PAS DIFFUSER : secrets ou profils présents dans\n" + "\n".join(fuites)
        )


# 3 -- Création de l'application -----------------------------------------------


def compiler(direction: str) -> None:
    """Crée l'application dans un dossier, que cx_Freeze commence par vider."""

    setup(
        name=NOM_APPLICATION,
        version=constantes.version_logiciel,
        description=(
            "Créez facilement vos cartes de voyages personnalisées et suivez vos "
            "aventures autour du monde !"
        ),
        script_args=["build_exe"],
        options={
            "build_exe": {
                "build_exe": direction,
                "packages": MODULES_A_AJOUTER,
                "excludes": MODULES_A_EXCLURE,
                "include_files": lister_fichiers(),
                # Seuls les vrais avertissements sont affichés
                "silent_level": 2,
            }
        },
        executables=[
            Executable(
                os.path.join(constantes.direction_base, "PyQt_application.py"),
                icon=os.path.join(
                    constantes.direction_donnees_application, "icone_application.ico"
                ),
                target_name=f"{NOM_APPLICATION}.exe",
                base="gui",
            )
        ],
    )


def creer_archive(direction: str, chemin: str) -> None:
    """Compresse l'application dans un .zip prêt à être diffusé."""

    provisoire = f"{chemin}.tmp"

    with zipfile.ZipFile(provisoire, "w", zipfile.ZIP_DEFLATED) as archive:
        for dossier, _, fichiers in os.walk(direction):
            for nom in fichiers:
                source = os.path.join(dossier, nom)
                archive.write(
                    source,
                    os.path.join(NOM_APPLICATION, os.path.relpath(source, direction)),
                )

    os.replace(provisoire, chemin)


# 4 -- Remplacement de l'ancienne version --------------------------------------


def recuperer_profils(ancienne: str, nouvelle: str) -> None:
    """Copie les profils de l'ancienne version dans la nouvelle."""

    source = os.path.join(ancienne, DOSSIER_APPLICATION)
    if not os.path.isdir(source):
        return

    for nom in filter(est_un_profil, os.listdir(source)):
        chemin = os.path.join(source, nom)
        copier = shutil.copytree if os.path.isdir(chemin) else shutil.copy2
        copier(chemin, os.path.join(nouvelle, DOSSIER_APPLICATION, nom))


def remplacer_application(nouvelle: str, destination: str) -> None:
    """Met la nouvelle version en place, sans perdre les profils enregistrés."""

    if not os.path.isdir(destination):
        os.rename(nouvelle, destination)
        return

    recuperer_profils(ancienne=destination, nouvelle=nouvelle)

    # Reste d'un remplacement dont le nettoyage avait échoué
    ancienne = f"{destination} (ancienne)"
    if os.path.isdir(ancienne):
        shutil.rmtree(ancienne)

    try:
        os.rename(destination, ancienne)
    except PermissionError as erreur:
        raise RuntimeError(
            f"Fermer {NOM_APPLICATION} et son dossier, puis relancer la compilation."
        ) from erreur

    # L'ancienne version n'est supprimée qu'une fois la nouvelle en place
    try:
        os.rename(nouvelle, destination)
    except OSError:
        os.rename(ancienne, destination)
        raise
    shutil.rmtree(ancienne)


# 5 -- Lancement ---------------------------------------------------------------


def creer_application(direction: str, archive: bool = False) -> None:
    """Compile, contrôle puis met en place l'application."""

    debut = time.perf_counter()
    destination = os.path.join(direction, NOM_APPLICATION)
    provisoire = f"{destination} (en cours)"

    # Lus en premier, pour ne pas découvrir leur absence après la compilation
    secrets = lire_secrets()

    print(f"Compilation de {NOM_APPLICATION} {constantes.version_logiciel}...")
    compiler(provisoire)

    print("Recherche de secrets et de profils...")
    verifier_absence_secrets(direction=provisoire, secrets=secrets)

    if archive:
        print("Création de l'archive...")
        chemin_archive = os.path.join(
            direction,
            f"MesVoyages_{constantes.version_logiciel}_{time.strftime('%Y%m%d')}.zip",
        )
        creer_archive(direction=provisoire, chemin=chemin_archive)
        print(f"Archive à diffuser : {chemin_archive}")

    remplacer_application(nouvelle=provisoire, destination=destination)

    minutes, secondes = divmod(round(time.perf_counter() - debut), 60)
    print(
        f"Terminé en {minutes} min {secondes:02d} s : "
        + os.path.join(destination, f"{NOM_APPLICATION}.exe")
    )


if __name__ == "__main__":

    parser = argparse.ArgumentParser(description=f"Crée {NOM_APPLICATION}.exe.")
    parser.add_argument(
        "--archive", action="store_true", help="crée aussi le .zip à diffuser"
    )

    creer_application(
        direction=constantes.direction_compilation,
        archive=parser.parse_args().archive,
    )
