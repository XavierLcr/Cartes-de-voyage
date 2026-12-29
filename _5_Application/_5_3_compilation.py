################################################################################
# Projet de cartes de voyage                                                   #
# _5_Application/                                                              #
# 5.3 – Création du .exe de l'application                                      #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from cx_Freeze import setup, Executable
import io, os, sys, traceback, zipfile

sys.path.append(os.getcwd())

from constantes import (
    direction_donnees_geographiques,
    direction_donnees_application,
    direction_donnees_traductions,
    direction_donnees_autres,
    version_logiciel,
)

direction_compilation = r"C:\Users\xaruo\Documents\Voyages\Application"

# Fichier de secrets, réservé aux scripts de préparation
module_secrets = "clefs_et_mots_de_passe"

# Les tables géographiques, plus lourdes, ne sont pas contrôlées
taille_max_controle = 50 * 10**6


# 1 -- Contrôle des secrets ----------------------------------------------------


def lire_fichier(nom: str, fichier):
    """Donne le nom et le contenu d'un fichier, ou de ceux d'une archive."""

    if zipfile.is_zipfile(fichier):
        with zipfile.ZipFile(fichier) as archive:
            for element in archive.infolist():
                if element.file_size < taille_max_controle:
                    yield from lire_fichier(
                        nom=f"{nom} > {element.filename}",
                        fichier=io.BytesIO(archive.read(element)),
                    )

    elif fichier.seek(0, os.SEEK_END) < taille_max_controle:
        fichier.seek(0)
        yield nom, fichier.read()


def lire_contenus(direction: str):
    """Parcourt tous les fichiers d'un dossier."""

    for dossier, _, fichiers in os.walk(direction):
        for nom in fichiers:
            chemin = os.path.join(dossier, nom)
            with open(chemin, "rb") as fichier:
                yield from lire_fichier(nom=chemin, fichier=fichier)


def verifier_absence_secrets(direction: str) -> None:
    """Interrompt la compilation si un secret se trouve dans l'application."""

    secrets = [
        valeur.encode("utf-8")
        for nom, valeur in vars(__import__(module_secrets)).items()
        if nom.startswith(("clef_", "mdp_")) and isinstance(valeur, str) and valeur
    ]

    fuites = [
        nom
        for nom, contenu in lire_contenus(direction)
        if module_secrets in nom or any(secret in contenu for secret in secrets)
    ]

    if fuites:
        raise RuntimeError(
            "NE PAS DIFFUSER : secrets présents dans\n" + "\n".join(fuites)
        )
    print("Aucun secret dans l'application.")


# 2 -- Création du .exe --------------------------------------------------------


try:

    setup(
        name="Mes Voyages",
        version=version_logiciel,
        description="Créez facilement vos cartes de voyages personnalisées et suivez vos aventures autour du monde !",
        options={
            "build_exe": {
                "build_exe": direction_compilation,
                # Jamais de secrets dans l'application diffusée
                "excludes": [module_secrets],
                "packages": [
                    "os",
                    "sys",
                    "gc",
                    "time",
                    "threading",
                    "warnings",
                    "copy",
                    "PyQt6",
                    "numpy",
                    "pandas",
                    "geopandas",
                    "math",
                    "random",
                    "matplotlib",
                    "colorsys",
                    "yaml",
                    "pickle",
                    "json",
                    "textwrap",
                    "numba",
                    # "pygame",
                    "subprocess",
                    "platform",
                    # Icônes de pays, importées par leur nom et donc invisibles
                    # pour cx_Freeze
                    "_4_Interface._4_4_Icones_pays",
                ],
                # Liste des fichiers/dossiers à inclure
                "include_files": (
                    [
                        os.path.join(direction_donnees_autres, nom)
                        for nom in [
                            # Licence
                            "LICENSE – MesVoyages.md",
                        ]
                    ]
                    + [
                        # Traductions
                        (
                            direction_donnees_traductions,
                            os.path.join("Données", "3 – Traductions"),
                        ),
                    ]
                    # Paramètres, interface, ... (sans les profils enregistrés)
                    + [
                        (
                            os.path.join(direction_donnees_application, f),
                            os.path.join("Données", "2 – Données application", f),
                        )
                        for f in os.listdir(direction_donnees_application)
                        if not f.lower().startswith("sauvegarde")
                    ]
                    # Données pickle des frontières géographiques
                    + [
                        (
                            os.path.join(direction_donnees_geographiques, f),
                            os.path.join("Données", "1 – Données géographiques", f),
                        )
                        for f in os.listdir(direction_donnees_geographiques)
                        if not any(chiffre in f for chiffre in "345")
                    ]
                ),
            }
        },
        executables=[
            Executable(
                "PyQt_application.py",
                icon=os.path.join(
                    direction_donnees_application, "icone_application.ico"
                ),
                target_name="Mes Voyages.exe",
                base="gui",
            )
        ],
    )

    verifier_absence_secrets(direction_compilation)

except Exception as e:
    print(e)
    with open("erreur_complete.txt", "w", encoding="utf-8") as f:
        f.write("Exception attrapée !\n")
        traceback.print_exc(file=f)
