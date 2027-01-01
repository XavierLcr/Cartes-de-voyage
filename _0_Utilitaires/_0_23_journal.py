################################################################################
# Projet de cartes de voyage                                                   #
# _0_Utilitaires                                                               #
# 0.23 – Journal des erreurs et messages à montrer à l'utilisateur             #
################################################################################


# Deux besoins distincts :
#     journal.exception("...")     note une erreur, avec ses détails, dans un fichier
#     signaler_erreur("clef")      montre une phrase simple dans l'application
#
# Ce module n'importe rien du projet, ni PyQt : il sert dès la lecture des données,
# dans les fils de calcul et dans le processus qui crée les cartes.


# 0 -- Initialisation ----------------------------------------------------------


import logging
import os
import platform
import queue
import re
import sys
import time
import traceback

# Au-delà, le journal devient l'ancien journal, et un nouveau commence
TAILLE_MAX_JOURNAL = 500_000

# Une erreur très longue est coupée en son milieu
LONGUEUR_MAX_ERREUR = 20_000

# Durée, en secondes, pendant laquelle une même erreur n'est notée qu'une fois :
# un dessin qui échoue le fait à chaque image.
DELAI_REPETITION = 60

# Nombre d'appels notés avec un message de Qt, en partant du plus récent
APPELS_MAX_QT = 6


# 1 -- Écriture du journal -----------------------------------------------------


journal = logging.getLogger("mes_voyages")
journal.setLevel(logging.INFO)
journal.propagate = False


def masquer_donnees_privees(texte: str) -> str:
    """Retire les adresses e-mail et les noms de session Windows des chemins.

    L'utilisateur peut ainsi envoyer son journal sans rien relire. Son dossier peut
    être ailleurs que dans C:\\Users ; ceux du code compilé sont ceux de l'auteur.
    """

    separateur = r"[\\/]+"
    dossiers = [rf"[a-z]:{separateur}Users{separateur}[^\\/\n\"'<>|]+"]
    personnel = os.path.expanduser("~")
    if len(personnel) > 3:
        parties = re.split(separateur, personnel)
        dossiers.insert(0, separateur.join(map(re.escape, parties)))

    for dossier in dossiers:
        texte = re.sub(dossier, "~", texte, flags=re.IGNORECASE)

    return re.sub(r"[\w.+-]{1,64}@[\w-]+(\.[\w-]+)+", "<adresse e-mail>", texte)


def lieu_erreur(erreur: BaseException | None) -> tuple:
    """Renvoie ce qui identifie une erreur : son type et la ligne fautive."""

    if erreur is None:
        return ()

    trace = traceback.extract_tb(erreur.__traceback__)
    return (type(erreur).__name__, *((trace[-1][:2]) if trace else ()))


class FiltreRepetitions(logging.Filter):
    """Écarte une erreur qui vient déjà d'être notée."""

    def __init__(self):
        super().__init__()
        self.moments = {}

    def filter(self, record) -> bool:
        """Refuse une erreur déjà écrite il y a peu."""

        erreur = record.exc_info[1] if record.exc_info else None
        clef = (record.getMessage(), lieu_erreur(erreur))
        moment = time.monotonic()

        if moment - self.moments.get(clef, -DELAI_REPETITION) < DELAI_REPETITION:
            return False

        self.moments[clef] = moment
        return True


class FichierJournal(logging.Handler):
    """Ajoute les erreurs à un fichier de taille limitée, créé à la première.

    Le fichier est refermé après chaque erreur : l'application et le processus qui
    crée les cartes peuvent ainsi écrire dans le même.
    """

    def __init__(self, chemin: str, version: str):
        super().__init__()
        self.chemin = chemin
        self.version = version
        self.debut_session = True

    def emit(self, record):
        """Un journal impossible à écrire ne doit jamais gêner l'application."""

        try:
            texte = self.format(record)
            if len(texte) > LONGUEUR_MAX_ERREUR:
                moitie = LONGUEUR_MAX_ERREUR // 2
                texte = f"{texte[:moitie]}\n[…]\n{texte[-moitie:]}"
            texte = masquer_donnees_privees(texte)

            if self.debut_session:
                texte = (
                    f"\n===== Mes Voyages {self.version}, "
                    f"{platform.system()} {platform.version()}, "
                    f"Python {platform.python_version()} =====\n{texte}"
                )

            os.makedirs(os.path.dirname(self.chemin), exist_ok=True)
            self._limiter_taille()
            with open(
                self.chemin, "a", encoding="utf-8", errors="backslashreplace"
            ) as fichier:
                fichier.write(f"{texte}\n")
            self.debut_session = False

        except Exception:
            self.handleError(record)

    def _limiter_taille(self):
        """Met de côté un journal trop long, à la place du précédent."""

        if (
            os.path.exists(self.chemin)
            and os.path.getsize(self.chemin) > TAILLE_MAX_JOURNAL
        ):
            racine, extension = os.path.splitext(self.chemin)
            os.replace(self.chemin, f"{racine}_anciennes{extension}")


def configurer_journal(chemin: str, version: str, console: bool):
    """Choisit le fichier du journal.

    console : écrit aussi les erreurs dans le terminal, utile au développement.
    L'application compilée n'en a pas.
    """

    journal.handlers.clear()
    journal.filters.clear()
    journal.addFilter(FiltreRepetitions())

    sorties = [FichierJournal(chemin=chemin, version=version)]
    if console and sys.stderr is not None:
        sorties.append(logging.StreamHandler())

    for sortie in sorties:
        sortie.setFormatter(
            logging.Formatter(
                "%(asctime)s  %(levelname)s  %(message)s", "%d/%m/%Y %H:%M:%S"
            )
        )
        journal.addHandler(sortie)


def chemin_du_journal() -> str | None:
    """Renvoie le fichier du journal, ou None si rien n'y a encore été écrit."""

    for sortie in journal.handlers:
        if isinstance(sortie, FichierJournal) and os.path.exists(sortie.chemin):
            return sortie.chemin
    return None


# 2 -- Messages à montrer dans l'application -----------------------------------


# File commune à tous les fils : seul celui de l'interface peut ouvrir une fenêtre
_erreurs_a_montrer = queue.SimpleQueue()
_prevenir_interface = None


def signaler_erreur(clef: str, *suites: str, precision: str = ""):
    """
    Demande à l'application de montrer un problème, depuis n'importe quel fil.

    clef : phrase de phrases_interface.yaml qui explique le problème.
    suites : clefs des phrases à ajouter, par exemple une solution.
    precision : élément affiché après la première phrase, comme un nom de fichier.
    """

    _erreurs_a_montrer.put((clef, suites, precision))
    if _prevenir_interface is not None:
        _prevenir_interface()


def brancher_interface(prevenir):
    """Donne la fonction à appeler quand une erreur est à montrer."""

    global _prevenir_interface
    _prevenir_interface = prevenir


def lire_erreurs() -> dict:
    """
    Vide la file des erreurs à montrer.

    Les erreurs identiques sont réunies : { (clef, suites) : liste de précisions }.
    """

    erreurs = {}
    while True:
        try:
            clef, suites, precision = _erreurs_a_montrer.get_nowait()
        except queue.Empty:
            return erreurs

        precisions = erreurs.setdefault((clef, suites), [])
        if precision and precision not in precisions:
            precisions.append(precision)


# 3 -- Erreurs imprévues et messages de Qt -------------------------------------


_lieux_montres = set()


def noter_erreur_imprevue(type_erreur, erreur, trace):
    """
    Note une erreur que rien n'a interceptée, et la signale une seule fois.

    À placer dans `sys.excepthook` : sans cela, PyQt ferme l'application.
    """

    if issubclass(type_erreur, KeyboardInterrupt):
        sys.__excepthook__(type_erreur, erreur, trace)
        return

    journal.critical("Erreur imprévue", exc_info=(type_erreur, erreur, trace))

    lieu = lieu_erreur(erreur)
    if lieu not in _lieux_montres:
        _lieux_montres.add(lieu)
        signaler_erreur("erreur_inattendue")


def noter_message_qt(type_message, contexte, texte: str):
    """
    Note un avertissement de Qt, avec les lignes du projet qui l'ont provoqué.

    À placer dans `qInstallMessageHandler` : Qt l'écrirait sinon dans le terminal,
    sans dire d'où il vient, et l'application compilée n'en a pas.
    """

    if type_message.name in ("QtDebugMsg", "QtInfoMsg"):
        return

    lignes = "".join(traceback.format_stack()[:-1][-APPELS_MAX_QT:])
    journal.warning("Message de Qt : %s\n%s", texte, lignes.rstrip())
