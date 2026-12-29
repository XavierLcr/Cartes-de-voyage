################################################################################
# Projet de cartes de voyage                                                   #
# _0_Utilitaires/                                                              #
# 0.17 – Compte Gmail d'envoi, conservé par Windows                            #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


import smtplib
import ssl

try:
    import pywintypes
    import win32cred
    import win32timezone  # Chargé en coulisses par CredRead : à compiler aussi
except ImportError:  # Hors de Windows
    win32cred = None


# Nom sous lequel le compte apparaît dans le gestionnaire d'identifiants
NOM_IDENTIFIANT = "Mes Voyages – Envoi par e-mail"

SERVEUR_SMTP = "smtp.gmail.com"
PORT_SMTP = 587
DELAI_MAX_SMTP = 20


# 1 -- Conservation du compte --------------------------------------------------


def lire_compte_email() -> tuple[str, str] | None:
    """Renvoie l'adresse et le mot de passe d'envoi, ou None sans compte."""

    if win32cred is None:
        return None

    try:
        identifiant = win32cred.CredRead(
            TargetName=NOM_IDENTIFIANT, Type=win32cred.CRED_TYPE_GENERIC
        )
    except pywintypes.error:
        return None

    return (
        identifiant["UserName"],
        identifiant["CredentialBlob"].decode("utf-16-le"),
    )


def enregistrer_compte_email(adresse: str, mot_de_passe: str) -> None:
    """
    Confie le compte au gestionnaire d'identifiants de Windows.

    Il y est chiffré avec la session de l'utilisateur. Le mot de passe ne doit
    jamais être écrit dans le code, la sauvegarde ou un fichier de l'application.
    """

    if win32cred is None:
        raise OSError("Gestionnaire d'identifiants de Windows indisponible")

    win32cred.CredWrite(
        {
            "Type": win32cred.CRED_TYPE_GENERIC,
            "TargetName": NOM_IDENTIFIANT,
            "UserName": adresse,
            "CredentialBlob": mot_de_passe,
            "Persist": win32cred.CRED_PERSIST_LOCAL_MACHINE,
        }
    )


def oublier_compte_email() -> None:
    """Supprime le compte enregistré, s'il existe."""

    if lire_compte_email() is not None:
        win32cred.CredDelete(
            TargetName=NOM_IDENTIFIANT, Type=win32cred.CRED_TYPE_GENERIC
        )


# 2 -- Connexion ---------------------------------------------------------------


def ouvrir_connexion_smtp(adresse: str, mot_de_passe: str) -> smtplib.SMTP:
    """Ouvre une connexion chiffrée à Gmail, à utiliser avec `with`."""

    serveur = smtplib.SMTP(SERVEUR_SMTP, PORT_SMTP, timeout=DELAI_MAX_SMTP)
    try:
        serveur.starttls(context=ssl.create_default_context())
        serveur.login(adresse, mot_de_passe)
    except Exception:
        serveur.close()
        raise
    return serveur
