################################################################################
# Projet de cartes de voyage                                                   #
# _5_Application/                                                              #
# 5.3 – Création du .exe de l'application                                      #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from cx_Freeze import setup, Executable
import os, sys, traceback

sys.path.append(os.getcwd())

from constantes import (
    direction_donnees_geographiques,
    direction_donnees_application,
    direction_donnees_traductions,
    direction_donnees_autres,
    version_logiciel,
)

# 1 -- Création du .exe --------------------------------------------------------


try:

    setup(
        name="Mes Voyages",
        version=version_logiciel,
        description="Créez facilement vos cartes de voyages personnalisées et suivez vos aventures autour du monde !",
        options={
            "build_exe": {
                "build_exe": r"C:\Users\xaruo\Documents\Voyages\Application",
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

except Exception as e:
    print(e)
    with open("erreur_complete.txt", "w", encoding="utf-8") as f:
        f.write("Exception attrapée !\n")
        traceback.print_exc(file=f)
