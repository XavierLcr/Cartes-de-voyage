################################################################################
# Projet de cartes de voyage                                                   #
# _6_Tests                                                                     #
# 6.0 – Lancement de tous les tests                                            #
################################################################################


# Lancement, depuis n'importe quel dossier :
#     python _6_0_lancer_les_tests.py                    tous les tests
#     python _6_0_lancer_les_tests.py voyages cartes     ceux de ces fichiers


# 0 -- Initialisation ----------------------------------------------------------


import glob
import os
import re
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

import psutil

DOSSIER = os.path.dirname(os.path.abspath(__file__))

# Longs fichiers, coupés en parties lancées en même temps
PARTIES = {"application": 2, "langues": 3}

# Mémoire utilisée par un fichier de tests, et supplément pour celui des cartes
MEMOIRE = 0.8e9
MEMOIRE_CARTES = 2.3e9
EN_MEME_TEMPS_MAX = 4

# Durée au bout de laquelle un fichier de tests est considéré comme bloqué
DUREE_MAX = 300  # en secondes


# 1 -- Un fichier de tests -----------------------------------------------------


def lister_taches(choix: list[str]) -> list[tuple[str, str]]:
    """Donne les fichiers choisis et leurs parties, les plus longs en premier."""

    fichiers = glob.glob(os.path.join(DOSSIER, "_6_[1-9]*.py"))
    if choix:
        fichiers = [
            fichier
            for fichier in fichiers
            if any(mot in os.path.basename(fichier) for mot in choix)
        ]

    taches = []
    for fichier in sorted(fichiers, reverse=True):
        total = PARTIES.get(nom_du_fichier(fichier).lower(), 1)
        taches += [(fichier, f"{i + 1}/{total}") for i in range(total)]
    return taches


def choisir_nombre() -> int:
    """Nombre de fichiers lancés en même temps, selon la mémoire disponible."""

    libre = psutil.virtual_memory().available - MEMOIRE_CARTES
    return max(1, min(EN_MEME_TEMPS_MAX, int(libre / MEMOIRE)))


def tester(fichier: str, partie: str) -> tuple[bool, str, str, float]:
    """Lance un fichier ; donne sa réussite, son bilan, ses détails et sa durée."""

    debut = time.perf_counter()
    try:
        resultat = subprocess.run(
            [sys.executable, "-X", "utf8", "-m", "pytest", "-q", "-rx"]
            + ["--disable-warnings", f"--partie={partie}", fichier],
            cwd=os.path.dirname(DOSSIER),
            capture_output=True,
            encoding="utf-8",
            errors="replace",
            timeout=DUREE_MAX,
        )
    except subprocess.TimeoutExpired:
        return False, f"bloqué après {DUREE_MAX} s", "", DUREE_MAX

    texte = resultat.stdout + resultat.stderr
    nombres = {
        mot: int(nombre)
        for nombre, mot in re.findall(r"(\d+) (passed|failed|error)", texte)
    }
    echecs = nombres.get("failed", 0) + nombres.get("error", 0)
    bilan = f"{nombres.get('passed', 0)} réussis"
    if echecs:
        bilan += f", {echecs} en échec"
    elif resultat.returncode:
        bilan += ", arrêt inattendu"
    return resultat.returncode == 0, bilan, texte, time.perf_counter() - debut


# 2 -- Bilan -------------------------------------------------------------------


def nom_du_fichier(fichier: str) -> str:
    """« _6_1_sauvegarde.py » devient « Sauvegarde »."""

    return re.sub(r"^_6_\d+_|\.py$", "", os.path.basename(fichier)).capitalize()


def lancer(choix: list[str]) -> bool:
    """Lance les tests en parallèle et affiche les résultats au fur et à mesure."""

    liste = lister_taches(choix)
    if not liste:
        print("Aucun fichier de tests ne porte ce nom.")
        return False

    print("Tests en cours, environ une minute...\n")
    debut = time.perf_counter()
    details, a_savoir = {}, []
    with ThreadPoolExecutor(max_workers=choisir_nombre()) as executeur:
        taches = {executeur.submit(tester, *tache): tache for tache in liste}
        for tache in as_completed(taches):
            fichier, partie = taches[tache]
            nom = nom_du_fichier(fichier)
            if not partie.endswith("/1"):
                nom += f" {partie}"
            reussi, bilan, texte, duree = tache.result()
            print(
                f"  {'OK   ' if reussi else 'ÉCHEC'}  {nom:<18}{bilan} ({duree:.0f} s)"
            )
            if not reussi:
                details[nom] = texte
            a_savoir += re.findall(r"^XFAIL .*? - (.+)$", texte, flags=re.MULTILINE)

    for nom, texte in details.items():
        print(f"\n{'=' * 80}\n{nom}\n{'=' * 80}\n{texte}")
    for remarque in a_savoir:
        print(f"\nÀ savoir : {remarque}")

    duree = time.perf_counter() - debut
    conclusion = (
        f"Problème dans : {', '.join(details)}" if details else "Tout fonctionne"
    )
    print(f"\n{conclusion} ({duree:.0f} s).")
    return not details


if __name__ == "__main__":
    # Un terminal Windows ne connaît pas toujours les accents.
    sys.stdout.reconfigure(encoding="utf-8", errors="replace", line_buffering=True)
    sys.exit(0 if lancer([mot.lower() for mot in sys.argv[1:]]) else 1)
