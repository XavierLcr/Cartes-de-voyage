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


def lire_dossiers(sauvegarde: dict) -> dict:
    """Renvoie le dossier des cartes de chaque profil."""

    return {
        nom: (profil or {}).get("dossier_stockage")
        for nom, profil in sauvegarde.items()
    }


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


# 3 -- Classe des profils exportés ---------------------------------------------


class ProfilsExportes:
    """
    Garde le profil complet de chacun dans son dossier de cartes.

    Ce fichier sert à retrouver le profil sur un autre ordinateur. Il est écrit en
    même temps que les copies de secours, si le dossier existe.
    """

    def __init__(self):
        # Fichiers écrits depuis l'ouverture, à remplacer sans les relire
        self.ecrits = set()
        self.echec_signale = False

    @staticmethod
    def chemin(profil: dict) -> str | None:
        """Donne la place du fichier d'un profil, ou None sans dossier de cartes."""

        dossier = profil.get("dossier_stockage")
        if not dossier or not os.path.isdir(dossier):
            return None

        # Caractères que Windows refuse dans un nom de fichier
        nom = re.sub(r'[\\/:*?"<>|]', "_", profil["nom"])
        return os.path.join(dossier, f"{nom} – Mes Voyages.yaml")

    def exporter(self, profil: dict, avant: dict):
        """
        Écrit le profil. Un échec ne doit pas empêcher de sauvegarder.

        avant : voyages de ce profil lors de l'enregistrement précédent.
        """

        # Un profil vidé garde son dernier fichier
        chemin = self.chemin(profil)
        if chemin is None or not profil.get("dictionnaire_voyages"):
            return

        try:
            self._proteger(chemin, avant)
            exporter_fichier(
                objet=profil,
                direction_fichier=os.path.dirname(chemin),
                nom_fichier=os.path.basename(chemin),
                sort_keys=True,
            )
        except OSError:
            journal.exception("Export du profil impossible")
            if not self.echec_signale:
                self.echec_signale = True
                signaler_erreur("export_pas_fonctionnel", "erreur_dossier")
            return

        self.ecrits.add(chemin)
        self.echec_signale = False

    def renommer(self, ancien: dict, nouveau: dict):
        """Renomme le fichier d'un profil qui change de nom."""

        source, destination = self.chemin(ancien), self.chemin(nouveau)
        if (
            source is None
            or not os.path.exists(source)
            or (
                os.path.exists(destination)
                # Seules les majuscules changent : c'est le même fichier
                and os.path.normcase(source) != os.path.normcase(destination)
            )
            or not self._est_celui(source, ancien.get("dictionnaire_voyages"))
        ):
            return

        try:
            os.replace(source, destination)
        except OSError:
            journal.exception("Profil exporté impossible à renommer")
            return
        self.ecrits.add(destination)

    def _est_celui(self, chemin: str, voyages: dict | None) -> bool:
        """Indique si un fichier contient bien ces voyages."""

        if chemin in self.ecrits:
            return True
        contenu = lire_sauvegarde(chemin) or {}
        return contenu.get("dictionnaire_voyages") == voyages

    def _proteger(self, chemin: str, avant: dict):
        """
        Met de côté un fichier qui contient d'autres voyages.

        Sur un nouvel ordinateur, un profil à peine créé remplacerait sinon le
        fichier complet qui attend d'être importé.
        """

        if os.path.exists(chemin) and not self._est_celui(chemin, avant):
            racine, extension = os.path.splitext(chemin)
            os.replace(
                chemin, f"{racine} ({datetime.now():%Y-%m-%d %Hh%M %S}){extension}"
            )


# 4 -- Classe de sauvegarde ----------------------------------------------------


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
        self.exports = ProfilsExportes()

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

        profil = self.sauvegarde[ancien]
        self.exports.renommer(
            ancien=profil | {"nom": ancien}, nouveau=profil | {"nom": nouveau}
        )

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
        self.dossiers_enregistres = lire_dossiers(self.sauvegarde)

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
        voyages, dossiers = (
            extraire_voyages(self.sauvegarde),
            lire_dossiers(self.sauvegarde),
        )
        if voyages != self.voyages_enregistres:
            self.copies.creer(chemin=self.chemin_fichier)

        # Un nouveau dossier de cartes reçoit aussitôt le profil.
        for nom, profil in self.sauvegarde.items():
            avant = self.voyages_enregistres.get(nom)
            if voyages[nom] != avant or dossiers[nom] != self.dossiers_enregistres.get(
                nom
            ):
                self.exports.exporter(
                    profil=profil, avant=(avant or {}).get("dictionnaire_voyages")
                )

        self.voyages_enregistres = voyages
        self.dossiers_enregistres = dossiers

    def sauvegarde_vide(self):
        return self.sauvegarde == {}

    def actualiser_profil(self, parametres: dict):
        """Enregistre un profil, nouveau ou modifié."""

        # Création d'un nom de profil si nécessaire
        if parametres["nom"] is None or parametres["nom"] in [""]:
            parametres["nom"] = formater_temps_actuel(n=0)

        self.sauvegarde[parametres["nom"]] = copy.deepcopy(parametres)

        # Export
        self.exporter_sauvegarde()

    def renvoyer_profil(self, nom: str):
        """Renvoie une copie du profil : la modifier ne change pas la sauvegarde."""
        return copy.deepcopy(self.sauvegarde.get(nom, {}))

    def profil_existant(self, profil):
        return profil in self.renvoyer_liste_profils()
