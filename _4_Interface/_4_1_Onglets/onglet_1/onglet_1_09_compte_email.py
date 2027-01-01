################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_1_Onglets/onglet_1                                           #
# Onglet 1.9 – Fenêtre de saisie du compte d'envoi des e-mails                 #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


import smtplib

from PyQt6.QtCore import QThread, pyqtSignal
from PyQt6.QtWidgets import (
    QDialog,
    QFormLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QVBoxLayout,
)

from _0_Utilitaires._0_17_compte_email import (
    enregistrer_compte_email,
    ouvrir_connexion_smtp,
)
from _0_Utilitaires._0_01_fonctions_generales import ouvrir_lien
from _0_Utilitaires._0_23_journal import journal

LIEN_MOT_DE_PASSE = "https://myaccount.google.com/apppasswords"


# 1 -- Vérification du compte --------------------------------------------------


class VerificationCompte(QThread):
    """Essaie le compte sans figer l'interface, puis l'enregistre s'il est bon."""

    # Clef de la phrase d'erreur, vide si le compte est enregistré
    verifie = pyqtSignal(str)

    def __init__(self, adresse: str, mot_de_passe: str, parent=None):
        super().__init__(parent)
        self.adresse = adresse
        self.mot_de_passe = mot_de_passe

    def run(self):
        """Essaie le compte, l'enregistre s'il fonctionne, et signale le résultat."""

        try:
            with ouvrir_connexion_smtp(self.adresse, self.mot_de_passe):
                pass
            enregistrer_compte_email(self.adresse, self.mot_de_passe)
            erreur = ""
        except smtplib.SMTPAuthenticationError:
            erreur = "compte_email_refuse"
        except Exception:
            journal.exception("Vérification du compte d'envoi impossible")
            erreur = "compte_email_injoignable"

        self.verifie.emit(erreur)


# 2 -- Fenêtre -----------------------------------------------------------------


class FenetreCompteEmail(QDialog):
    """Demande le compte Gmail d'envoi. `exec` renvoie vrai s'il est enregistré."""

    def __init__(self, fct_traduire, adresse: str = "", parent=None):
        super().__init__(parent)

        self.fonction_traduire = fct_traduire
        self.verification = None
        self.setWindowTitle(fct_traduire("compte_email_titre"))
        self.setMinimumWidth(460)

        explication = QLabel(
            fct_traduire("compte_email_texte", suffixe=".")
            + "\n\n"
            + fct_traduire("compte_email_mot_de_passe_texte", suffixe=".")
        )
        explication.setWordWrap(True)

        self.adresse = QLineEdit(adresse)
        self.adresse.setPlaceholderText("...@gmail.com")
        self.mot_de_passe = QLineEdit()
        self.mot_de_passe.setEchoMode(QLineEdit.EchoMode.Password)
        self.adresse.textChanged.connect(self._actualiser_boutons)
        self.mot_de_passe.textChanged.connect(self._actualiser_boutons)

        formulaire = QFormLayout()
        formulaire.addRow(fct_traduire("compte_email_adresse"), self.adresse)
        formulaire.addRow(fct_traduire("compte_email_mot_de_passe"), self.mot_de_passe)

        self.etat = QLabel()
        self.etat.setWordWrap(True)

        # Boutons
        bouton_creer = QPushButton(fct_traduire("compte_email_creer"))
        bouton_creer.setAutoDefault(False)
        bouton_creer.clicked.connect(lambda: ouvrir_lien(LIEN_MOT_DE_PASSE))
        self.bouton_annuler = QPushButton(fct_traduire("compte_email_annuler"))
        self.bouton_annuler.setAutoDefault(False)
        self.bouton_annuler.clicked.connect(self.reject)
        self.bouton_valider = QPushButton(fct_traduire("valider"))
        self.bouton_valider.setDefault(True)
        self.bouton_valider.clicked.connect(self.verifier)

        layout_boutons = QHBoxLayout()
        layout_boutons.addWidget(bouton_creer)
        layout_boutons.addStretch()
        layout_boutons.addWidget(self.bouton_annuler)
        layout_boutons.addWidget(self.bouton_valider)

        layout = QVBoxLayout(self)
        layout.setSpacing(12)
        layout.addWidget(explication)
        layout.addLayout(formulaire)
        layout.addWidget(self.etat)
        layout.addLayout(layout_boutons)

        self._actualiser_boutons()

    # 2.1 -- Vérification ------------------------------------------------------

    def _en_cours(self) -> bool:
        return self.verification is not None

    def _actualiser_boutons(self):
        """Bloque la saisie pendant la vérification."""

        libre = not self._en_cours()
        complet = "@" in self.adresse.text() and bool(self.mot_de_passe.text().strip())
        self.adresse.setEnabled(libre)
        self.mot_de_passe.setEnabled(libre)
        self.bouton_annuler.setEnabled(libre)
        self.bouton_valider.setEnabled(libre and complet)

    def verifier(self):
        """Lance l'essai du compte."""

        self.verification = VerificationCompte(
            adresse=self.adresse.text().strip(),
            # Google affiche ce mot de passe en groupes séparés par des espaces
            mot_de_passe="".join(self.mot_de_passe.text().split()),
            parent=self,
        )
        self.verification.verifie.connect(self._terminer)
        self.etat.setText(self.fonction_traduire("compte_email_verification") + "…")
        self._actualiser_boutons()
        self.verification.start()

    def _terminer(self, erreur: str):
        """Ferme la fenêtre si le compte est bon, sinon explique le problème."""

        self.verification.wait()
        self.verification = None
        self._actualiser_boutons()

        if erreur:
            self.etat.setText(self.fonction_traduire(erreur, suffixe="."))
        else:
            self.accept()

    def reject(self):
        """La fenêtre attend la fin de la vérification avant de se fermer."""

        if not self._en_cours():
            super().reject()
