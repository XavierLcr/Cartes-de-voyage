################################################################################
# Projet de cartes de voyage                                                   #
# _0_Utilitaires/                                                              #
# 0.11 – Classes de pop-up                                                     #
################################################################################


# 0 -- Introduction ------------------------------------------------------------


from html import escape

from PyQt6.QtWidgets import QMessageBox, QLineEdit, QWidget, QVBoxLayout
from PyQt6.QtCore import QTimer, Qt

from _0_Utilitaires._0_1_fonctions_utiles_gen import montrer_fichier
from _0_Utilitaires._0_23_journal import chemin_du_journal


# 1 -- Pop-up informatif -------------------------------------------------------


class PopupInfo:
    """Pop-up informative modale avec fermeture automatique optionnelle."""

    def __init__(self, parent=None):
        self.parent = parent  # Widget parent (ex: self dans ta classe principale)

    def montrer(
        self,
        titre: str,
        contenu: str,
        temps_max: int | None = 5000,
        icone: QMessageBox.Icon = QMessageBox.Icon.Information,
    ) -> None:
        """
        Affiche une pop-up avec les options spécifiées.

        Args:
            titre: Titre de la pop-up.
            contenu: Contenu (texte) de la pop-up.
            temps_max: Temps en ms avant fermeture automatique (None = pas de timer).
            icone: Icône de la pop-up (Information, Question, Warning, etc.).
        """
        msg = QMessageBox(self.parent)
        msg.setWindowTitle(titre)
        msg.setText(contenu)
        msg.setTextFormat(Qt.TextFormat.RichText)
        msg.setIcon(icone)

        # Configuration des boutons
        msg.setStandardButtons(QMessageBox.StandardButton.Ok)
        msg.setDefaultButton(QMessageBox.StandardButton.Ok)

        # Timer pour fermeture automatique
        if temps_max is not None:
            QTimer.singleShot(max(temps_max, 3000), msg.close)

        msg.exec()  # Affiche la pop-up


# 2 -- Pop-up de choix de type Oui/Non -----------------------------------------


class PopupOuiNon:
    """Pop-up modale proposant deux choix traduits : Oui ou Non."""

    def __init__(self, traducteur, parent=None):
        """
        Args:
            parent: Widget parent (ex: self dans ta classe principale).
            traducteur: Fonction de traduction (ex: self.traduire_depuis_id).
                       Si None, utilise les textes par défaut.
        """
        self.parent = parent
        self.traducteur = traducteur

    def montrer(
        self,
        titre: str,
        contenu: str,
    ) -> bool:
        """
        Affiche une pop-up avec boutons Oui/Non et retourne le choix de l'utilisateur.

        Args:
            titre: Titre de la pop-up.
            contenu: Contenu (texte) de la pop-up.
            icone: Icône de la pop-up (Question par défaut).

        Returns:
            True si l'utilisateur clique sur Oui, False sinon.
        """
        msg = QMessageBox(self.parent)
        msg.setWindowTitle(titre)
        msg.setText(contenu)
        msg.setTextFormat(Qt.TextFormat.RichText)
        msg.setIcon(QMessageBox.Icon.Question)

        # Utilise le traducteur si disponible
        bouton_oui = msg.addButton(
            self.traducteur(clef="oui"),
            QMessageBox.ButtonRole.YesRole,
        )
        bouton_non = msg.addButton(
            self.traducteur(clef="non"),
            QMessageBox.ButtonRole.NoRole,
        )

        msg.exec()  # Affiche la pop-up

        # Retourne True si le bouton Oui est cliqué
        return msg.clickedButton() == bouton_oui


# 3 -- Pop-up de saisie de texte -----------------------------------------------


class PopupSaisieTexte:
    """Pop-up modale avec champ de texte, validation et annulation."""

    def __init__(self, traducteur, parent=None):
        """
        Args:
            parent: Widget parent (ex: self dans ta classe principale).
            traducteur: Fonction de traduction (ex: self.traduire_depuis_id).
                       Si None, utilise les textes par défaut.
        """

        self.parent = parent
        self.traducteur = traducteur

    def montrer(
        self,
        titre: str,
        texte: str,
        placeholder: str = "",
        largeur: int = 250,
        valeur: str = "",
    ) -> str | None:
        """
        Affiche une pop-up avec un champ de saisie, à valider ou à annuler.

        Args:
            titre: Titre de la pop-up.
            texte: Texte affiché dans la pop-up.
            placeholder: Texte d'aide dans le champ de saisie.
            largeur: Largeur du champ de saisie.
            valeur: Texte déjà présent dans le champ, sélectionné à l'ouverture.

        Returns:
            Le texte saisi par l'utilisateur, ou None si annulé.
        """
        msg_box = QMessageBox(self.parent)
        msg_box.setMinimumWidth(300)
        msg_box.setWindowTitle(titre)
        msg_box.setText(texte)
        msg_box.setTextFormat(Qt.TextFormat.RichText)

        # Champ de saisie
        line_edit = QLineEdit()
        line_edit.setPlaceholderText(placeholder)
        line_edit.setFixedWidth(largeur)
        line_edit.setText(valeur)
        line_edit.selectAll()

        # Widget pour intégrer le champ de saisie
        widget = QWidget()
        layout = QVBoxLayout()
        layout.addWidget(line_edit)
        widget.setLayout(layout)

        # Ajout du widget dans la QMessageBox
        # Le champ s'étend sur toutes les colonnes disponibles.
        msg_box.layout().addWidget(widget, 1, 0, 1, msg_box.layout().columnCount())

        # Bouton Valider
        bouton_valider = msg_box.addButton(
            self.traducteur(clef="valider"),
            QMessageBox.ButtonRole.AcceptRole,
        )

        # Sans ce bouton, Échap et la croix compteraient comme une validation.
        bouton_annuler = msg_box.addButton(
            self.traducteur(clef="compte_email_annuler"),
            QMessageBox.ButtonRole.RejectRole,
        )
        msg_box.setDefaultButton(bouton_valider)
        msg_box.setEscapeButton(bouton_annuler)

        # Le champ est prêt à écrire, une fois la pop-up affichée
        QTimer.singleShot(0, line_edit.setFocus)

        # Affichage et récupération du résultat
        msg_box.exec()

        # Si l'utilisateur clique sur Valider, retourne le texte saisi
        if msg_box.clickedButton() == bouton_valider:
            return line_edit.text().strip()
        return None


# 4 -- Pop-up d'erreur ---------------------------------------------------------


class PopupErreur:
    """Pop-up modale qui explique un problème et donne accès au journal."""

    def __init__(self, traducteur, parent=None):
        """
        Args:
            parent: Widget parent (ex: self dans ta classe principale).
            traducteur: Fonction de traduction (ex: self.traduire_depuis_id).
        """

        self.parent = parent
        self.traducteur = traducteur

    def montrer(self, clef: str, suites: tuple = (), precisions: tuple = ()) -> None:
        """
        Affiche le problème, jusqu'à ce que l'utilisateur ferme la pop-up.

        Args:
            clef: Clef de la phrase qui explique le problème.
            suites: Clefs des phrases suivantes, par exemple une solution.
            precisions: Éléments en cause, comme des noms de fichiers.
        """

        # Au-delà de dix éléments, la pop-up sortirait de l'écran. Pas de point à la
        # fin : il serait copié avec une adresse.
        liste = escape(", ".join(precisions[:10]))
        if len(precisions) > 10:
            liste += "…"
        phrases = [
            self.traducteur(
                clef, suffixe=f" :<br><b>{liste}</b>" if precisions else "."
            )
        ]
        phrases += [self.traducteur(suite, suffixe=".") for suite in suites]

        msg = QMessageBox(self.parent)
        msg.setWindowTitle(self.traducteur("pop_up_probleme_titre"))
        msg.setTextFormat(Qt.TextFormat.RichText)
        msg.setText("<br><br>".join(phrases))
        msg.setIcon(QMessageBox.Icon.Warning)

        # Un lien ou un nom de fichier doit pouvoir être copié
        msg.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)

        bouton_ok = msg.addButton(QMessageBox.StandardButton.Ok)
        msg.setDefaultButton(bouton_ok)
        msg.setEscapeButton(bouton_ok)

        # Le journal n'existe pas s'il est impossible d'écrire dans son dossier
        chemin = chemin_du_journal()
        bouton_journal = None
        if chemin is not None:
            msg.setInformativeText(self.traducteur("erreur_journal", suffixe="."))
            bouton_journal = msg.addButton(
                self.traducteur("erreur_journal_ouvrir"),
                QMessageBox.ButtonRole.ActionRole,
            )

        msg.exec()  # Affiche la pop-up

        if bouton_journal is not None and msg.clickedButton() == bouton_journal:
            montrer_fichier(chemin)
