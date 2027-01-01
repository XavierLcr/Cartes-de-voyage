################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_1_Onglets/onglet_info                                        #
# Onglet d'informations – Onglet complet                                       #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from functools import partial
from typing import Callable

from PyQt6.QtCore import Qt, QUrl, QUrlQuery, pyqtSignal
from PyQt6.QtWidgets import (
    QHBoxLayout,
    QPushButton,
    QScrollArea,
    QVBoxLayout,
    QWidget,
)

from _0_Utilitaires._0_01_fonctions_generales import (
    montrer_fichier,
    ouvrir_lien,
)
from _0_Utilitaires._0_23_journal import chemin_du_journal
from _4_Interface._4_1_Onglets.onglet_2.onglet_2_02_bloc import Bloc, Panneau
from _4_Interface._4_1_Onglets.onglet_2.onglet_2_01_dessin import couleurs_onglet
from _4_Interface._4_1_Onglets.onglet_info.onglet_info_1_banniere import (
    HAUTEUR_BANNIERE,
    BanniereInformations,
)
from _4_Interface._4_1_Onglets.onglet_info.onglet_info_2_cartes import (
    CarteEtape,
    Itineraire,
    creer_texte,
    style_cartes,
)
from _4_Interface._4_1_Onglets.onglet_info.onglet_info_3_a_propos import (
    FenetreAPropos,
)
from _4_Interface._4_1_Onglets.onglet_info.onglet_info_5_enveloppe import (
    BoutonEnveloppe,
)
from _4_Interface._4_3_Dessins._4_3_1_Icones._4_3_1_11_valise import (
    _dessiner_icone_valise,
)
from _4_Interface._4_3_Dessins._4_3_1_Icones._4_3_1_18_peinture import (
    _dessiner_icone_peinture,
)
from _4_Interface._4_3_Dessins._4_3_1_Icones._4_3_1_20_statistiques import (
    _dessiner_icone_courbes,
)
from _4_Interface._4_3_Dessins._4_3_1_Icones._4_3_1_21_ajout_profil import (
    _dessiner_icone_ajout_profil,
)
from _4_Interface._4_3_Dessins._4_3_1_Icones._4_3_1_22_telecharger import (
    _dessiner_icone_telechargement,
)
from _4_Interface._4_3_Dessins._4_3_1_Icones._4_3_1_25_disquette import (
    _dessiner_icone_disquette,
)
from _4_Interface._4_3_Dessins._4_3_1_Icones._4_3_1_29_email import (
    _dessiner_icone_email,
)
from _4_Interface._4_3_Dessins._4_3_1_Icones._4_3_1_32_enregistrement_auto import (
    _dessiner_icone_enregistrement_auto,
)
from _4_Interface._4_3_Dessins._4_3_1_Icones._4_3_1_33_copies_secours import (
    _dessiner_icone_copies_secours,
)
from _4_Interface._4_3_Dessins._4_3_1_Icones._4_3_1_34_cadenas import (
    _dessiner_icone_cadenas,
)
from _4_Interface._4_3_Dessins._4_3_1_Icones._4_3_1_42_carte_pliee import (
    _dessiner_icone_carte_pliee,
)


# 1 -- Contenu -----------------------------------------------------------------


# Étapes du mode d'emploi : nom, qui sert aux phrases et à l'onglet ouvert, et icône.
ETAPES = (
    ("profil", _dessiner_icone_ajout_profil),
    ("voyages", _dessiner_icone_valise),
    ("cartes", _dessiner_icone_peinture),
    ("statistiques", _dessiner_icone_courbes),
)

# Explications sur la sauvegarde : nom, qui sert aux phrases, et icône.
POINTS_SAUVEGARDE = (
    ("continu", partial(_dessiner_icone_disquette, validee=True)),
    ("copies", _dessiner_icone_copies_secours),
    ("export", partial(_dessiner_icone_telechargement, validee=False)),
)


# 2 -- Classe de l'onglet ------------------------------------------------------


class OngletInformations(QWidget):
    """
    Présentation de l'application, comme un carnet de route : une bannière, quatre
    étapes, le fonctionnement de la sauvegarde, le contact et les données.
    """

    # Nom de l'étape dont il faut ouvrir l'onglet
    signal_etape = pyqtSignal(str)

    # Hauteurs entre lesquelles la page s'aère peu à peu
    HAUTEURS = (500, 600)

    def __init__(
        self,
        fct_traduire,
        version_logiciel,
        adresse_contact,
        chemin_licence,
        chemin_sauvegarde,
        direction_donnees,
        regions_monde,
        parent=None,
    ):
        """
        direction_donnees : dossier des données de l'application.
        regions_monde : pays de chaque continent.
        """

        super().__init__(parent)

        self.fonction_traduire = fct_traduire
        self.version_logiciel = version_logiciel
        self.adresse_contact = adresse_contact
        self.chemin_licence = chemin_licence
        self.chemin_sauvegarde = chemin_sauvegarde
        self.statistiques_disponibles = False
        self.couleurs = couleurs_onglet(style=1)

        contenu = QWidget()
        contenu.setObjectName("contenuInformations")
        layout = self.layout_contenu = QVBoxLayout(contenu)
        layout.setContentsMargins(4, 1, 8, 0)

        self.banniere = BanniereInformations(
            direction=direction_donnees, regions_monde=regions_monde
        )
        layout.addWidget(self.banniere)
        layout.addWidget(self._creer_panneau_etapes())

        layout_bas = QHBoxLayout()
        layout_bas.setSpacing(10)
        layout_bas.addWidget(self._creer_panneau_sauvegarde(), stretch=5)
        layout_bas.addWidget(self._creer_panneau_contact(), stretch=3)
        layout.addLayout(layout_bas, stretch=1)
        layout.addWidget(self._creer_bandeau_donnees())

        # Le contenu peut dépasser la fenêtre, surtout dans certaines langues.
        zone = QScrollArea(widgetResizable=True)
        zone.setObjectName("zoneInformations")
        zone.setWidget(contenu)

        layout_onglet = QVBoxLayout(self)
        layout_onglet.setContentsMargins(6, 6, 0, 0)
        layout_onglet.addWidget(zone)

    # 2.1 -- Création des parties ----------------------------------------------

    def _creer_panneau_etapes(self) -> Panneau:
        """Itinéraire en quatre étapes, reliées par une route."""

        self.etapes = {}
        for nom, fonction_dessin in ETAPES:
            carte = CarteEtape(self.couleurs, fonction_dessin)
            carte.clic.connect(partial(self.signal_etape.emit, nom))
            self.etapes[nom] = carte

        self.itineraire = Itineraire(self.couleurs, list(self.etapes.values()))
        contenu = QVBoxLayout()
        contenu.addWidget(self.itineraire)

        self.panneau_etapes = Panneau(self.couleurs, _dessiner_icone_carte_pliee)
        self.panneau_etapes.accueillir_reglages(contenu)
        contenu.setContentsMargins(10, Panneau.HAUTEUR_TALON + 2, 10, 10)
        return self.panneau_etapes

    def _creer_bloc(self, icone: Callable) -> Bloc:
        """Crée un bloc qui contient une explication et une petite icône."""

        bloc = Bloc(self.couleurs, icone)
        bloc.setMinimumHeight(28)
        bloc.texte = creer_texte("texteCarte")
        bloc.ajouter(bloc.texte, stretch=1, style="font-size: 12px;")
        return bloc

    def _creer_panneau_sauvegarde(self) -> Panneau:
        """Explique l'enregistrement automatique."""

        self.bouton_dossier = self._creer_petit_bouton()
        self.bouton_dossier.clicked.connect(
            lambda: montrer_fichier(self.chemin_sauvegarde)
        )

        colonne = QVBoxLayout()
        colonne.setSpacing(5)
        self.points_sauvegarde = {}
        for nom, fonction_dessin in POINTS_SAUVEGARDE:
            bloc = self._creer_bloc(fonction_dessin)
            colonne.addWidget(bloc, stretch=1)
            self.points_sauvegarde[nom] = bloc

        self.panneau_sauvegarde = Panneau(
            self.couleurs, _dessiner_icone_enregistrement_auto
        )
        self.panneau_sauvegarde.accueillir_reglages(colonne)
        self.panneau_sauvegarde.placer_sur_talon(self.bouton_dossier)
        return self.panneau_sauvegarde

    def _creer_panneau_contact(self) -> Panneau:
        """Contact, avec une enveloppe qui prépare un e-mail."""

        self.texte_contact = creer_texte("texteCarte")
        self.texte_contact.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.bouton_contact = BoutonEnveloppe(self.couleurs, self.adresse_contact)
        self.bouton_contact.clicked.connect(self.ecrire_message)

        # L'enveloppe reste au milieu quand elle a atteint sa plus grande largeur.
        rangee = QHBoxLayout()
        rangee.addWidget(self.bouton_contact)

        colonne = QVBoxLayout()
        colonne.setSpacing(6)
        colonne.addStretch()
        colonne.addWidget(self.texte_contact)
        colonne.addLayout(rangee)
        colonne.addStretch()

        self.panneau_contact = Panneau(
            self.couleurs,
            partial(
                _dessiner_icone_email,
                arobase=True,
                couleur="#6CD9F1",
                couleur_badge="#F58E3B",
            ),
        )
        self.panneau_contact.accueillir_reglages(colonne)
        return self.panneau_contact

    def _creer_bandeau_donnees(self) -> Bloc:
        """Confidentialité et droits en une ligne, détaillés dans une fenêtre.

        Après une erreur, un bouton donne aussi accès au journal des erreurs.
        """

        self.bandeau_donnees = self._creer_bloc(_dessiner_icone_cadenas)
        self.bouton_donnees = self._creer_petit_bouton()
        self.bouton_donnees.clicked.connect(self.ouvrir_a_propos)
        self.bouton_journal = self._creer_petit_bouton()
        self.bouton_journal.clicked.connect(
            lambda: montrer_fichier(chemin_du_journal())
        )
        self.bandeau_donnees.ajouter(self.bouton_journal)
        self.bandeau_donnees.ajouter(self.bouton_donnees)
        return self.bandeau_donnees

    @staticmethod
    def _creer_petit_bouton() -> QPushButton:
        """Crée un petit bouton de la page."""
        bouton = QPushButton()
        bouton.setObjectName("petitBouton")
        return bouton

    # 2.2 -- Actions -----------------------------------------------------------

    def resizeEvent(self, event):
        """Une grande fenêtre aère la page ; une petite évite de défiler."""

        petite, grande = self.HAUTEURS
        aise = min(1.0, max(0.0, (self.height() - petite) / (grande - petite)))
        self.layout_contenu.setSpacing(round(5 + 3 * aise))
        self.banniere.setMinimumHeight(round(HAUTEUR_BANNIERE + 14 * aise))
        self.itineraire.set_hauteur_route(round(28 + 20 * aise))
        super().resizeEvent(event)

    def showEvent(self, event):
        """Le journal n'est proposé que s'il contient une erreur."""

        self.bouton_journal.setVisible(chemin_du_journal() is not None)
        super().showEvent(event)

    def ecrire_message(self):
        """Ouvre la messagerie avec l'adresse et la version déjà remplies."""

        parametres = QUrlQuery()
        parametres.addQueryItem("subject", f"Mes Voyages {self.version_logiciel}")

        adresse = QUrl(f"mailto:{self.adresse_contact}")
        adresse.setQuery(parametres)
        ouvrir_lien(adresse.toString(QUrl.ComponentFormattingOption.FullyEncoded))

    def ouvrir_a_propos(self):
        """Ouvre la fenêtre sur les données, les droits et les sources."""

        FenetreAPropos(
            fct_traduire=self.fonction_traduire,
            chemin_licence=self.chemin_licence,
            parent=self,
        ).exec()

    def set_statistiques_disponibles(self, disponibles: bool):
        """Sans voyage, l'onglet des statistiques est masqué : il ne s'ouvre pas."""

        self.statistiques_disponibles = disponibles
        self.etapes["statistiques"].definir_cliquable(disponibles)
        self._traduire_etapes()

    # 2.3 -- Langue et style ---------------------------------------------------

    def _traduire_etapes(self):
        """Met à jour les textes des quatre étapes."""

        for nom, carte in self.etapes.items():
            carte.definir_textes(
                titre=self.fonction_traduire(f"info_etape_{nom}_titre"),
                texte=self.fonction_traduire(f"info_etape_{nom}_texte", suffixe="."),
                lien=(
                    self.fonction_traduire("info_etape_ouvrir", suffixe=" →")
                    if carte.cliquable
                    else self.fonction_traduire("info_etape_statistiques_vide")
                ),
            )

    def set_langue(self):
        """Met à jour la langue."""

        self.banniere.definir_textes(
            slogan=self.fonction_traduire("info_slogan"),
            version=self.fonction_traduire(
                "version", suffixe=f" {self.version_logiciel}"
            ),
        )

        self.panneau_etapes.setTitle(self.fonction_traduire("info_titre_etapes"))
        self._traduire_etapes()

        self.panneau_sauvegarde.setTitle(
            self.fonction_traduire("info_sauvegarde_titre")
        )
        for nom, bloc in self.points_sauvegarde.items():
            bloc.texte.setText(
                self.fonction_traduire(f"info_sauvegarde_{nom}", suffixe=".")
            )
        self.bouton_dossier.setText(self.fonction_traduire("info_sauvegarde_dossier"))
        self.bouton_dossier.setToolTip(
            self.fonction_traduire("info_sauvegarde_dossier_tooltip", suffixe=".")
        )

        self.panneau_contact.setTitle(self.fonction_traduire("info_contact_titre"))
        self.texte_contact.setText(
            self.fonction_traduire("info_contact_texte", suffixe=".")
        )

        self.bandeau_donnees.texte.setText(
            self.fonction_traduire("info_donnees_resume", suffixe=".")
        )
        self.bouton_donnees.setText(self.fonction_traduire("info_donnees_ouvrir"))
        self.bouton_journal.setText(self.fonction_traduire("erreur_journal_ouvrir"))
        self.bouton_journal.setToolTip(
            self.fonction_traduire("erreur_journal", suffixe=".")
        )

    def set_style(self, style, teinte, nuances, sombre=False):
        """
        Applique le thème de l'application.

        sombre : indique si l'application est sombre, sous le thème des cartes.
        """

        self.couleurs = couleurs_onglet(
            style=style, teinte=teinte, nuances=nuances, sombre=sombre
        )
        for element in (
            self.banniere,
            self.panneau_etapes,
            self.itineraire,
            self.panneau_sauvegarde,
            *self.points_sauvegarde.values(),
            self.panneau_contact,
            self.bouton_contact,
            self.bandeau_donnees,
        ):
            element.set_couleurs(self.couleurs)
        self.setStyleSheet(style_cartes(self.couleurs))
