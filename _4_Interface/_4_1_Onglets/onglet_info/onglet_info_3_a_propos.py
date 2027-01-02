################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_1_Onglets/onglet_info                                        #
# Onglet d'informations 3 – Fenêtre sur les données, les droits et les sources #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


import os

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QApplication,
    QDialog,
    QFrame,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QScrollArea,
    QStackedWidget,
    QTextBrowser,
    QVBoxLayout,
    QWidget,
)

from _0_Utilitaires._0_03_fonctions_pyqt6 import ajuster_fenetre_a_ecran
from _0_Utilitaires._0_17_compte_email import lire_compte_email, oublier_compte_email
from _4_Interface._4_1_Onglets.onglet_info.onglet_info_2_cartes import creer_texte


# 1 -- Sources des données -----------------------------------------------------


# Clef de la phrase qui décrit les données, puis nom et site de chaque source
SOURCES = (
    ("info_source_frontieres", {"GADM": "https://gadm.org"}),
    (
        "info_source_developpement",
        {
            "Global Data Lab": "https://globaldatalab.org",
            "WorldClim": "https://www.worldclim.org",
        },
    ),
    ("info_source_tourisme", {"World Bank": "https://data.worldbank.org"}),
    ("info_source_environnement", {"Yale EPI": "https://epi.yale.edu"}),
    ("info_source_langues", {"USITC (DICL)": "https://www.usitc.gov"}),
    ("info_source_religions", {"Pew Research Center": "https://www.pewresearch.org"}),
    (
        "info_source_alimentation",
        {"Global Dietary Database": "https://globaldietarydatabase.org"},
    ),
)


# 2 -- Classe de la fenêtre ----------------------------------------------------


class FenetreAPropos(QDialog):
    """
    Confidentialité, droits d'usage, sources et traductions.

    Un bouton affiche à la place le texte complet de la licence. La fenêtre hérite
    du style de son parent, l'onglet d'informations.
    """

    def __init__(self, fct_traduire, chemin_licence: str, parent=None):
        super().__init__(parent)

        self.fonction_traduire = fct_traduire
        self.setWindowTitle(fct_traduire("info_a_propos_titre"))

        self.pages = QStackedWidget()
        self.pages.addWidget(self._creer_page_sections())

        self.licence = QTextBrowser(openExternalLinks=True)
        self.pages.addWidget(self.licence)

        # Boutons
        self.bouton_licence = QPushButton(fct_traduire("info_licence_ouvrir"))
        self.bouton_licence.setAutoDefault(False)
        self.bouton_licence.clicked.connect(self.basculer_licence)
        bouton_fermer = QPushButton(fct_traduire("info_fermer"))
        bouton_fermer.clicked.connect(self.accept)

        layout_boutons = QHBoxLayout()
        layout_boutons.addWidget(self.bouton_licence)
        layout_boutons.addStretch()
        layout_boutons.addWidget(bouton_fermer)

        layout = QVBoxLayout(self)
        layout.addWidget(self.pages)
        layout.addLayout(layout_boutons)

        self.texte_sources.setText(self._colorer_liens(self.texte_sources.text()))

        # Texte de la licence, s'il accompagne bien l'application
        if os.path.exists(chemin_licence):
            with open(chemin_licence, "r", encoding="utf-8") as file:
                self.licence.setMarkdown(file.read())
            self.licence.ensurePolished()  # Police de l'application
            self.licence.setHtml(self._colorer_liens(self.licence.toHtml()))
        else:
            self.bouton_licence.hide()

        ajuster_fenetre_a_ecran(self, largeur=640, hauteur=520, parent=parent)

    # 2.1 -- Contenu -----------------------------------------------------------

    def _creer_section(self, titre: str, *paragraphes: str) -> QFrame:
        """Carte composée d'un titre et de paragraphes."""

        carte = QFrame()
        carte.setObjectName("carte")
        layout = QVBoxLayout(carte)
        layout.setContentsMargins(14, 10, 14, 11)
        layout.setSpacing(5)

        label = creer_texte("titreCarte")
        label.setText(self.fonction_traduire(titre))
        layout.addWidget(label)

        for paragraphe in paragraphes:
            label = creer_texte("texteCarte")
            label.setOpenExternalLinks(True)
            label.setText(paragraphe)
            layout.addWidget(label)

        return carte

    def _creer_page_sections(self) -> QScrollArea:
        """Page principale, qui défile si les textes sont longs."""

        def phrase(clef: str) -> str:
            return self.fonction_traduire(clef, suffixe=".")

        sources = "<br>".join(
            f"{self.fonction_traduire(clef)} – "
            + ", ".join(f'<a href="{site}">{nom}</a>' for nom, site in sites.items())
            for clef, sites in SOURCES
        )

        contenu = QWidget()
        contenu.setObjectName("contenuInformations")
        layout = QVBoxLayout(contenu)
        layout.setContentsMargins(2, 2, 8, 2)
        layout.setSpacing(8)
        carte = self._creer_section(
            "info_confidentialite_titre",
            phrase("info_confidentialite_texte"),
            phrase("info_confidentialite_email"),
        )
        if lire_compte_email() is not None:
            self.bouton_oublier = QPushButton(
                self.fonction_traduire("compte_email_oublier")
            )
            self.bouton_oublier.setObjectName("petitBouton")
            self.bouton_oublier.setAutoDefault(False)
            self.bouton_oublier.clicked.connect(self.oublier_compte)
            carte.layout().addWidget(
                self.bouton_oublier, alignment=Qt.AlignmentFlag.AlignLeft
            )
        layout.addWidget(carte)
        layout.addWidget(
            self._creer_section("info_droits_titre", phrase("info_droits_texte"))
        )
        carte_sources = self._creer_section(
            "info_sources_titre", phrase("info_sources_texte"), sources
        )
        self.texte_sources = carte_sources.findChildren(QLabel)[-1]
        layout.addWidget(carte_sources)
        layout.addWidget(
            self._creer_section(
                "info_traductions_titre", phrase("info_traductions_texte")
            )
        )
        layout.addStretch()

        zone = QScrollArea(widgetResizable=True)
        zone.setObjectName("zoneInformations")
        zone.setWidget(contenu)
        return zone

    def _colorer_liens(self, html: str) -> str:
        """
        Donne aux liens la couleur du texte, lisible dans tous les thèmes.

        Qt leur donne sinon un bleu foncé, illisible sur un fond sombre.
        """

        self.texte_sources.ensurePolished()
        couleur = self.texte_sources.palette().windowText().color().name()
        bleu_qt = QApplication.palette().link().color().name()
        return html.replace(bleu_qt, couleur).replace(
            "<a ", f'<a style="color: {couleur};" '
        )

    def oublier_compte(self):
        """Supprime le compte d'envoi gardé par Windows."""

        oublier_compte_email()
        self.bouton_oublier.hide()

    # 2.2 -- Licence -----------------------------------------------------------

    def basculer_licence(self):
        """Affiche la licence, ou revient aux explications."""

        vers_licence = self.pages.currentWidget() is not self.licence
        self.pages.setCurrentIndex(1 if vers_licence else 0)
        self.bouton_licence.setText(
            self.fonction_traduire(
                "info_licence_retour" if vers_licence else "info_licence_ouvrir"
            )
        )
