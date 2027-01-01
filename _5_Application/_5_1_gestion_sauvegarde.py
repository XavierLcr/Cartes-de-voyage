################################################################################
# Projet de cartes de voyage                                                   #
# _5_Application                                                               #
# 5.1 – Gestion de la sauvegarde                                               #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


import copy
import filecmp
import os
import re
import shutil
from datetime import datetime

import yaml

from _0_Utilitaires._0_01_fonctions_generales import exporter_fichier
from _0_Utilitaires._0_07_voyages import moderniser_voyages
from _0_Utilitaires._0_15_dates import formater_temps_actuel
from _0_Utilitaires._0_23_journal import journal, signaler_erreur


# 1 -- Fonctions utiles --------------------------------------------------------


# Données d'un profil dont la modification déclenche une copie de secours. Les
# deux dernières ne concernent que les profils d'anciennes versions.
CLEFS_VOYAGES = (
    "dictionnaire_voyages",
    "dictionnaire_regions",
    "dictionnaire_departements",
)


def lire_sauvegarde(chemin: str) -> dict | None:
    """Lit une sauvegarde. Renvoie None si son contenu est illisible."""

    try:
        with open(chemin, "r", encoding="utf-8") as file:
            contenu = yaml.safe_load(file)
    except (yaml.YAMLError, UnicodeDecodeError):
        journal.exception("Sauvegarde illisible : %s", os.path.basename(chemin))
        return None

    return contenu if isinstance(contenu, dict) else None


def extraire_voyages(sauvegarde: dict) -> dict:
    """Renvoie une copie des profils et de leurs voyages, sans les paramètres."""

    return copy.deepcopy(
        {
            nom: {clef: (profil or {}).get(clef) or {} for clef in CLEFS_VOYAGES}
            for nom, profil in sauvegarde.items()
        }
    )


# 2 -- Classe des copies de secours --------------------------------------------


class CopiesSecours:
    """Gère les copies datées du fichier de sauvegarde.

    Toutes les copies du jour sont gardées. Pour les jours précédents, seule la
    dernière de chaque journée l'est, sur les `n_jours` derniers jours utilisés.
    """

    def __init__(self, dossier: str, n_jours: int = 10):
        self.dossier = dossier
        self.n_jours = n_jours
        self.echec_signale = False

    def lister(self) -> list:
        """Renvoie les noms des copies, de la plus ancienne à la plus récente."""

        if not os.path.isdir(self.dossier):
            return []

        return sorted(
            nom
            for nom in os.listdir(self.dossier)
            if re.fullmatch(r"sauvegarde_\d{4}-\d{2}-\d{2}_[\d-]+\.yaml", nom)
        )

    def creer(self, chemin: str):
        """Copie le fichier. Un échec ne doit pas empêcher de sauvegarder."""

        nom = f"sauvegarde_{datetime.now():%Y-%m-%d_%H-%M-%S-%f}.yaml"

        try:
            os.makedirs(self.dossier, exist_ok=True)
            shutil.copyfile(chemin, os.path.join(self.dossier, nom))
        except OSError:
            journal.exception("Copie de secours impossible")
            if not self.echec_signale:
                self.echec_signale = True
                signaler_erreur("erreur_copie_secours")
            return

        try:
            self.supprimer_anciennes()
        except OSError:
            journal.exception("Ancienne copie de secours impossible à supprimer")

    def creer_si_different(self, chemin: str):
        """Copie le fichier s'il n'est pas identique à la dernière copie."""

        if not os.path.exists(chemin):
            return

        copies = self.lister()
        if copies and filecmp.cmp(
            chemin, os.path.join(self.dossier, copies[-1]), shallow=False
        ):
            return

        self.creer(chemin=chemin)

    def supprimer_anciennes(self):
        """Applique la règle de conservation des copies."""

        aujourdhui = formater_temps_actuel(n=2)

        # Le tri fait que la dernière copie de chaque journée l'emporte.
        copies = self.lister()
        derniere_par_jour = {nom[11:21]: nom for nom in copies}
        jours_gardes = sorted(j for j in derniere_par_jour if j != aujourdhui)
        jours_gardes = jours_gardes[-self.n_jours :]

        for nom in copies:
            jour = nom[11:21]
            if jour != aujourdhui and not (
                jour in jours_gardes and nom == derniere_par_jour[jour]
            ):
                os.remove(os.path.join(self.dossier, nom))

    def recuperer_derniere(self) -> tuple:
        """Renvoie le contenu et la date de la copie lisible la plus récente."""

        for nom in reversed(self.lister()):
            contenu = lire_sauvegarde(os.path.join(self.dossier, nom))
            if contenu is not None:
                date_copie = datetime.strptime(nom[11:30], "%Y-%m-%d_%H-%M-%S")
                return contenu, date_copie.strftime("%d/%m/%Y, %H:%M")

        return None, None


# 3 -- Classe de sauvegarde ----------------------------------------------------


class Sauvegarde(dict):
    """Profils enregistrés : lecture, modification et écriture du fichier."""

    def __init__(self, chemin_sauvegarde):
        super().__init__()

        # Constantes
        self.chemin_sauvegarde = chemin_sauvegarde
        self.nom_fichier = "sauvegarde_utilisateurs.yaml"
        self.chemin_fichier = os.path.join(chemin_sauvegarde, self.nom_fichier)
        self.copies = CopiesSecours(
            dossier=os.path.join(chemin_sauvegarde, "Sauvegardes")
        )

        # Vrai tant que le dernier enregistrement n'a pas pu être écrit
        self.en_attente = False

        # Problème rencontré à l'ouverture : (clef de la phrase, précision)
        self.probleme_ouverture = None

        # Chargement de la sauvegarde
        self.charger_sauvegarde()

    def supprimer_profil(self, clef: str):
        """Permet de supprimer un profil s'il existe"""

        if clef in self.sauvegarde:
            del self.sauvegarde[clef]
            self.exporter_sauvegarde()
            return True
        else:
            return False

    def renommer_profil(self, ancien: str, nouveau: str) -> bool:
        """
        Change le nom d'un profil, sans toucher au reste ni à sa place.

        Renvoie False, sans rien changer, si ce profil n'existe pas, si le nouveau
        nom est vide ou s'il appartient déjà à un profil.
        """

        if (
            not nouveau
            or not self.profil_existant(ancien)
            or self.profil_existant(nouveau)
        ):
            return False

        self.sauvegarde = {
            nouveau if nom == ancien else nom: profil
            for nom, profil in self.sauvegarde.items()
        }
        self.sauvegarde[nouveau]["nom"] = nouveau
        self.exporter_sauvegarde()
        return True

    def renvoyer_liste_profils(self):
        """Renvoie tous les profils existants, par ordre alphabétique"""
        return list(self.sauvegarde.keys())

    def charger_sauvegarde(self):
        """Ouvre la sauvegarde, ou la dernière copie valide si c'est impossible."""

        fichier_present = os.path.exists(self.chemin_fichier)
        contenu = lire_sauvegarde(self.chemin_fichier) if fichier_present else None

        # Première utilisation
        if not fichier_present and not self.copies.lister():
            contenu = {}

        recuperation = contenu is None
        if recuperation:

            # Le fichier abîmé est mis de côté, jamais écrasé.
            nom_illisible = ""
            if fichier_present:
                nom_illisible = (
                    "sauvegarde_utilisateurs_illisible_"
                    f"{datetime.now():%Y-%m-%d_%H-%M-%S}.yaml"
                )
                os.replace(
                    self.chemin_fichier,
                    os.path.join(self.chemin_sauvegarde, nom_illisible),
                )

            contenu, date_copie = self.copies.recuperer_derniere()
            self.probleme_ouverture = (
                ("sauvegarde_recuperee", date_copie)
                if contenu is not None
                else ("sauvegarde_non_recuperee", nom_illisible)
            )

        self.sauvegarde = contenu or {}
        for profil in self.sauvegarde.values():
            if profil and profil.get("dictionnaire_voyages"):
                profil["dictionnaire_voyages"] = moderniser_voyages(
                    profil["dictionnaire_voyages"]
                )
        self.voyages_enregistres = extraire_voyages(self.sauvegarde)

        # Les profils récupérés redeviennent la sauvegarde principale.
        if recuperation and self.sauvegarde:
            self.exporter_sauvegarde()

        # Copie de secours à l'ouverture
        self.copier_si_different()

    def copier_si_different(self):
        """Crée une copie de secours si la dernière n'est plus à jour."""

        self.copies.creer_si_different(chemin=self.chemin_fichier)

    def exporter_sauvegarde(self):
        """
        Enregistre les profils, avec une copie si un voyage ou un profil change.

        En cas d'échec, rien n'est perdu : les profils restent en mémoire et
        `en_attente` indique qu'il faut essayer à nouveau.
        """

        try:
            exporter_fichier(
                objet=self.sauvegarde,
                direction_fichier=self.chemin_sauvegarde,
                nom_fichier=self.nom_fichier,
                sort_keys=True,
            )
        except OSError:
            if not self.en_attente:
                journal.exception("Enregistrement impossible")
            self.en_attente = True
            return

        if self.en_attente:
            journal.info("Enregistrement de nouveau possible")
        self.en_attente = False

        # Les simples changements de paramètres ne sont pas copiés.
        voyages = extraire_voyages(self.sauvegarde)
        if voyages != self.voyages_enregistres:
            self.copies.creer(chemin=self.chemin_fichier)
            self.voyages_enregistres = voyages

    def sauvegarde_vide(self):
        return self.sauvegarde == {}

    def actualiser_profil(self, parametres: dict, date_publication: bool):
        """Enregistre un profil, et la date si des cartes viennent d'être publiées."""

        # Création d'un nom de profil si nécessaire
        if parametres["nom"] is None or parametres["nom"] in [""]:
            parametres["nom"] = formater_temps_actuel(n=0)

        self.sauvegarde[parametres["nom"]] = (
            copy.deepcopy(parametres)
            # Ajout de la cate de publication si souhaité
            | {
                "date_publication": self.sauvegarde.get(parametres["nom"], {}).get(
                    "date_publication", []
                )
                + ([formater_temps_actuel(n=1)] if date_publication else [])
            }
        )

        # Export
        self.exporter_sauvegarde()

    def renvoyer_profil(self, nom: str):
        """Renvoie une copie du profil : la modifier ne change pas la sauvegarde."""
        return copy.deepcopy(self.sauvegarde.get(nom, {}))

    def profil_existant(self, profil):
        return profil in self.renvoyer_liste_profils()
