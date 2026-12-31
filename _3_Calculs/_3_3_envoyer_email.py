################################################################################
# Projet de cartes de voyage                                                   #
# _3_Calculs/                                                                  #
# 3.3 – Script permettant l'envoi d'un e-mail                                  #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


import os
import smtplib
from email.mime.application import MIMEApplication
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.image import MIMEImage

from _0_Utilitaires._0_17_compte_email import (
    lire_compte_email,
    oublier_compte_email,
    ouvrir_connexion_smtp,
)
from _0_Utilitaires._0_23_journal import journal


# 1 -- Fonction d'envoi d'un e-mail --------------------------------------------


def envoyer_email_avec_piece_jointe_smtp(
    email_destinataire: str,
    sujet: str,
    contenu: str,
    chemin_fichier: str | None = None,
    nom_fichier_destinataire: str | None = None,
):
    """Envoie un e-mail avec une pièce jointe depuis le compte Gmail enregistré.

    La pièce jointe est ajoutée lorsque ``chemin_fichier`` et
    ``nom_fichier_destinataire`` sont tous deux fournis. Le corps du message
    est envoyé en texte brut.

    Args:
        email_destinataire (str): Adresse e-mail du destinataire.
        sujet (str): Sujet de l'e-mail.
        contenu (str): Corps du message en texte brut.
        chemin_fichier (str, optionnel): Dossier contenant la pièce jointe.
        nom_fichier_destinataire (str, optionnel): Nom du fichier à lire dans
            ``chemin_fichier`` et à utiliser dans le message.

    Returns:
        bool | Exception: ``True`` si l'envoi aboutit, sinon l'exception capturée.
    """

    # Compte de l'utilisateur, conservé par Windows
    compte = lire_compte_email()
    if compte is None:
        journal.error("Envoi par e-mail impossible : aucun compte enregistré")
        return LookupError("Aucun compte d'envoi enregistré")
    adresse_envoi, mot_de_passe = compte

    # if nom_fichier_destinataire is None:
    #     nom_fichier_destinataire = os.path.basename(chemin_fichier)

    # Crée le message multipart et ajoute le corps en texte brut.
    message = MIMEMultipart()
    message["From"] = adresse_envoi
    message["To"] = email_destinataire
    message["Subject"] = sujet
    message.attach(MIMEText(contenu, "plain"))

    # Ajoute la pièce jointe seulement si son dossier et son nom sont fournis.
    if chemin_fichier is not None and nom_fichier_destinataire is not None:

        with open(
            os.path.join(chemin_fichier, nom_fichier_destinataire), "rb"
        ) as attachment:
            contenu_fichier = attachment.read()

        try:
            carte = MIMEImage(contenu_fichier, name=nom_fichier_destinataire)
        except TypeError:
            # Formats que Python ne reconnaît pas comme des images : PDF, SVG...
            carte = MIMEApplication(contenu_fichier, name=nom_fichier_destinataire)

        carte.add_header(
            "Content-Disposition", "attachment", filename=nom_fichier_destinataire
        )
        message.attach(carte)

    # Envoie l'e-mail
    try:
        with ouvrir_connexion_smtp(adresse_envoi, mot_de_passe) as serveur:
            serveur.sendmail(adresse_envoi, email_destinataire, message.as_string())
        return True
    except smtplib.SMTPAuthenticationError as e:
        # Mot de passe révoqué : il sera redemandé à la prochaine publication.
        # Les autres codes sont des refus temporaires de Gmail.
        journal.exception("Envoi par e-mail refusé")
        if e.smtp_code == 535:
            oublier_compte_email()
        return e
    except Exception as e:
        # Renvoie l'exception au lieu de la propager à l'appelant.
        journal.exception("Envoi par e-mail impossible")
        return e


# 2 -- Explication d'un échec --------------------------------------------------


def solution_echec_email(erreur: Exception) -> str | None:
    """Renvoie la clef de la phrase qui aide à résoudre l'échec, s'il y en a une."""

    # Un compte refusé est oublié : l'absence de compte a donc la même cause.
    if isinstance(erreur, (smtplib.SMTPAuthenticationError, LookupError)):
        return "compte_email_refuse"

    if isinstance(erreur, (smtplib.SMTPServerDisconnected, smtplib.SMTPConnectError)):
        return "erreur_connexion"

    # Les autres refus de Gmail, comme une image trop lourde, sont aussi des OSError
    if isinstance(erreur, OSError) and not isinstance(erreur, smtplib.SMTPException):
        return "erreur_connexion"

    return None
