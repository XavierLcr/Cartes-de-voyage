################################################################################
# Projet de cartes de voyage                                                   #
# _3_Calculs/                                                                  #
# 3.3 – Script permettant l'envoi d'un e-mail                                  #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


import os
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.image import MIMEImage
from clefs_et_mots_de_passe import mdp_google


# 1 -- Fonction d'envoi d'un e-mail --------------------------------------------


def envoyer_email_avec_piece_jointe_smtp(
    email_destinataire: str,
    sujet: str,
    contenu: str,
    chemin_fichier: str | None = None,
    nom_fichier_destinataire: str | None = None,
):
    """Envoie un e-mail avec une pièce jointe via le serveur SMTP Gmail.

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

    # Paramètres du compte SMTP Gmail utilisé pour l’envoi.
    smtp_server = "smtp.gmail.com"
    smtp_port = 587
    smtp_user = "mes.voyages.app@gmail.com"
    smtp_password = mdp_google

    # if nom_fichier_destinataire is None:
    #     nom_fichier_destinataire = os.path.basename(chemin_fichier)

    # Crée le message multipart et ajoute le corps en texte brut.
    message = MIMEMultipart()
    message["From"] = smtp_user
    message["To"] = email_destinataire
    message["Subject"] = sujet
    message.attach(MIMEText(contenu, "plain"))

    # Ajoute la pièce jointe seulement si son dossier et son nom sont fournis.
    if chemin_fichier is not None and nom_fichier_destinataire is not None:

        with open(
            os.path.join(chemin_fichier, nom_fichier_destinataire), "rb"
        ) as attachment:
            # Utilise MIMEImage pour les images
            png = MIMEImage(attachment.read(), name=nom_fichier_destinataire)
        png.add_header(
            "Content-Disposition", "attachment", filename=nom_fichier_destinataire
        )
        message.attach(png)

    # Envoie l'e-mail
    try:
        with smtplib.SMTP(smtp_server, smtp_port) as server:
            server.starttls()
            server.login(smtp_user, smtp_password)
            server.sendmail(smtp_user, email_destinataire, message.as_string())
        return True
    except Exception as e:
        # Renvoie l'exception au lieu de la propager à l'appelant.
        return e
