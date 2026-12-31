################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_1_Onglets/onglet_info/                                       #
# Onglet d'informations générales                                              #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from functools import partial

from PyQt6.QtCore import QUrl, QUrlQuery, pyqtSignal
from PyQt6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QScrollArea,
    QVBoxLayout,
    QWidget,
)

from _0_Utilitaires._0_1_fonctions_utiles_gen import (
    montrer_fichier,
    ouvrir_lien,
)
from _0_Utilitaires._0_3_fonctions_utiles_pyqt6 import _QLabelIcone
from _0_Utilitaires._0_23_journal import chemin_du_journal
from _4_Interface._4_1_Onglets.onglet_2.onglet_2_dessin import couleurs_onglet
from _4_Interface._4_1_Onglets.onglet_info.onglet_info_1_banniere import (
    BanniereInformations,
)
from _4_Interface._4_1_Onglets.onglet_info.onglet_info_2_cartes import (
    CarteEtape,
    LigneIcone,
    creer_texte,
    style_cartes,
)
from _4_Interface._4_1_Onglets.onglet_info.onglet_info_3_a_propos import (
    FenetreAPropos,
)
from _4_Interface._4_3_Dessins._4_3_1_Icones._4_3_1_17_valise import (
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

        contenu = QWidget()
        contenu.setObjectName("contenuInformations")
        layout = QVBoxLayout(contenu)
        layout.setContentsMargins(4, 2, 8, 2)
        layout.setSpacing(8)

        self.banniere = BanniereInformations(
            direction=direction_donnees, regions_monde=regions_monde
        )
        layout.addWidget(self.banniere)
        layout.addWidget(self._creer_titre_etapes())
        layout.addLayout(self._creer_etapes())

        layout_bas = QHBoxLayout()
        layout_bas.setSpacing(10)
        layout_bas.addWidget(self._creer_carte_sauvegarde(), stretch=5)
        layout_bas.addWidget(self._creer_carte_contact(), stretch=3)
        layout.addLayout(layout_bas)
        layout.addWidget(self._creer_bandeau_donnees())
        layout.addStretch()

        # Le contenu peut dépasser la fenêtre, surtout dans certaines langues.
        zone = QScrollArea(widgetResizable=True)
        zone.setObjectName("zoneInformations")
        zone.setWidget(contenu)

        layout_onglet = QVBoxLayout(self)
        layout_onglet.setContentsMargins(6, 6, 0, 0)
        layout_onglet.addWidget(zone)

    # 2.1 -- Création des parties ----------------------------------------------

    def _creer_titre_etapes(self) -> QLabel:
        self.titre_etapes = QLabel()
        self.titre_etapes.setObjectName("titreSection")
        return self.titre_etapes

    def _creer_etapes(self) -> QHBoxLayout:
        """Quatre cartes de même largeur."""

        layout = QHBoxLayout()
        layout.setSpacing(10)

        self.etapes = {}
        for numero, (nom, fonction_dessin) in enumerate(ETAPES, start=1):
            carte = CarteEtape(numero=numero, fonction_dessin=fonction_dessin)
            carte.clic.connect(partial(self.signal_etape.emit, nom))
            layout.addWidget(carte, stretch=1)
            self.etapes[nom] = carte

        return layout

    def _creer_carte_sauvegarde(self) -> QFrame:
        """Carte mise en valeur : l'enregistrement est automatique."""

        carte = QFrame()
        carte.setObjectName("carteAccent")

        self.titre_sauvegarde = creer_texte("titreCarte")
        self.bouton_dossier = self._creer_petit_bouton()
        self.bouton_dossier.clicked.connect(
            lambda: montrer_fichier(self.chemin_sauvegarde)
        )

        haut = QHBoxLayout()
        haut.setSpacing(12)
        haut.addWidget(
            _QLabelIcone(
                fonction_dessin=_dessiner_icone_enregistrement_auto, taille_px=40
            )
        )
        haut.addWidget(self.titre_sauvegarde, stretch=1)
        haut.addWidget(self.bouton_dossier)

        layout = QVBoxLayout(carte)
        layout.setContentsMargins(14, 6, 14, 8)
        layout.setSpacing(3)
        layout.addLayout(haut)

        self.points_sauvegarde = {}
        for nom, fonction_dessin in POINTS_SAUVEGARDE:
            ligne = LigneIcone(fonction_dessin=fonction_dessin)
            ligne.setContentsMargins(10, 0, 0, 0)
            layout.addLayout(ligne)
            self.points_sauvegarde[nom] = ligne
        layout.addStretch()

        return carte

    def _creer_carte_contact(self) -> QFrame:
        """Carte de contact, avec un bouton qui prépare un e-mail."""

        carte = QFrame()
        carte.setObjectName("carte")

        self.titre_contact = creer_texte("titreCarte")
        self.texte_contact = creer_texte("texteCarte")
        self.bouton_contact = QPushButton(self.adresse_contact)
        self.bouton_contact.clicked.connect(self.ecrire_message)

        haut = QHBoxLayout()
        haut.setSpacing(10)
        haut.addWidget(
            _QLabelIcone(
                fonction_dessin=partial(
                    _dessiner_icone_email,
                    arobase=True,
                    couleur="#6CD9F1",
                    couleur_badge="#F58E3B",
                ),
                taille_px=38,
            )
        )
        haut.addWidget(self.titre_contact, stretch=1)

        layout = QVBoxLayout(carte)
        layout.setContentsMargins(14, 8, 14, 10)
        layout.setSpacing(5)
        layout.addLayout(haut)
        layout.addWidget(self.texte_contact)
        layout.addStretch()
        layout.addWidget(self.bouton_contact)

        return carte

    def _creer_bandeau_donnees(self) -> QFrame:
        """Confidentialité et droits en une ligne, détaillés dans une fenêtre.

        Après une erreur, un bouton donne aussi accès au journal des erreurs.
        """

        carte = QFrame()
        carte.setObjectName("carte")

        self.ligne_donnees = LigneIcone(fonction_dessin=_dessiner_icone_cadenas)
        self.bouton_donnees = self._creer_petit_bouton()
        self.bouton_donnees.clicked.connect(self.ouvrir_a_propos)
        self.bouton_journal = self._creer_petit_bouton()
        self.bouton_journal.clicked.connect(
            lambda: montrer_fichier(chemin_du_journal())
        )

        layout = QHBoxLayout(carte)
        layout.setContentsMargins(14, 3, 14, 3)
        layout.addLayout(self.ligne_donnees, stretch=1)
        layout.addWidget(self.bouton_journal)
        layout.addWidget(self.bouton_donnees)

        return carte

    @staticmethod
    def _creer_petit_bouton() -> QPushButton:
        bouton = QPushButton()
        bouton.setObjectName("petitBouton")
        return bouton

    # 2.2 -- Actions -----------------------------------------------------------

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

        self.titre_etapes.setText(self.fonction_traduire("info_titre_etapes"))
        self._traduire_etapes()

        self.titre_sauvegarde.setText(self.fonction_traduire("info_sauvegarde_titre"))
        for nom, ligne in self.points_sauvegarde.items():
            ligne.texte.setText(
                self.fonction_traduire(f"info_sauvegarde_{nom}", suffixe=".")
            )
        self.bouton_dossier.setText(self.fonction_traduire("info_sauvegarde_dossier"))
        self.bouton_dossier.setToolTip(
            self.fonction_traduire("info_sauvegarde_dossier_tooltip", suffixe=".")
        )

        self.titre_contact.setText(self.fonction_traduire("info_contact_titre"))
        self.texte_contact.setText(
            self.fonction_traduire("info_contact_texte", suffixe=".")
        )

        self.ligne_donnees.texte.setText(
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

        self.banniere.set_couleurs(
            couleurs_onglet(style=style, teinte=teinte, nuances=nuances, sombre=sombre)
        )
        self.setStyleSheet(style_cartes(style=style, teinte=teinte, nuances=nuances))
