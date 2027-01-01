################################################################################
# Projet de cartes de voyage                                                   #
# _X_Autres                                                                    #
# X.6 – Visualisation des icônes des pays                                      #
################################################################################

# Utilisation, depuis la racine du projet :
#   python _X_Autres/_X_6_visualiser_icones_pays.py                     fenêtre de visualisation
#   python _X_Autres/_X_6_visualiser_icones_pays.py --test              test de chargement
#   python _X_Autres/_X_6_visualiser_icones_pays.py --export DOSSIER    export en PNG
#   python _X_Autres/_X_6_visualiser_icones_pays.py --export DOSSIER --pays venezuela italy


# 0 -- Initialisation ----------------------------------------------------------


import argparse
import sys
import os
import importlib
import pkgutil
import re
import unicodedata

sys.path.append(os.getcwd())

from PyQt6.QtCore import Qt, QPointF, QTimer
from PyQt6.QtGui import QPainter, QPixmap, QKeySequence, QShortcut, QColor
from PyQt6.QtWidgets import (
    QApplication,
    QWidget,
    QLabel,
    QVBoxLayout,
    QHBoxLayout,
    QGridLayout,
    QScrollArea,
    QFrame,
)

from constantes import granularite_max_pays
from _4_Interface import _4_4_Icones_pays
from _4_Interface._4_4_Icones_pays._4_4_000_charger_icone_pays import (
    charger_icone_pays,
    normaliser_nom_pays,
)


# 1 -- Paramètres --------------------------------------------------------------


# Taille réelle du pixmap : les icônes sont sensiblement plus grandes qu'avant.
TAILLE_ICONE = 200
TAILLE_APERCU = 214

# Dimensions des cartes. Le nombre de colonnes s'adapte automatiquement
# à la largeur disponible (notamment lorsque la fenêtre est en plein écran).
LARGEUR_CARTE = 260
HAUTEUR_CARTE = 280
ESPACEMENT_CARTES = 18

# Export PNG : une grande image et une petite, proche de la taille d'affichage.
TAILLES_EXPORT = (800, 200)
COULEUR_FOND_EXPORT = "#FBF8F0"

COULEUR_FOND = "#F3F4F8"
COULEUR_CARTE = "#FFFFFF"
COULEUR_TEXTE = "#46515C"
COULEUR_TEXTE_SECONDAIRE = "#89929D"
COULEUR_ERREUR = "#C65B5B"


# 2 -- Chargement des icônes ---------------------------------------------------


def normaliser_texte(texte: str) -> str:
    """Normalise un texte pour obtenir un tri insensible aux accents."""
    texte = unicodedata.normalize("NFKD", texte)
    return "".join(c for c in texte if not unicodedata.combining(c)).casefold()


def charger_icones() -> list[dict]:

    icones = []

    for module_info in pkgutil.iter_modules(_4_4_Icones_pays.__path__):

        # Vérifier le format du nom du fichier.
        correspondance = re.fullmatch(r"_4_4_(\d+)_(.+)", module_info.name)

        if correspondance is None or correspondance.group(1) == "000":
            continue

        nom_pays = correspondance.group(2)

        try:

            # Import dynamique du module.
            module = importlib.import_module(
                f"{_4_4_Icones_pays.__name__}.{module_info.name}"
            )

            # Récupération de la fonction de dessin.
            fonction = getattr(module, f"draw_{nom_pays}_icon", None)

            if fonction is None:
                raise AttributeError(f"Fonction draw_{nom_pays}_icon introuvable")

            icones.append(
                {
                    "nom": nom_pays,
                    "fonction": fonction,
                    "erreur": None,
                }
            )

        except Exception as erreur:

            icones.append(
                {
                    "nom": nom_pays,
                    "fonction": None,
                    "erreur": str(erreur),
                }
            )

    return sorted(icones, key=lambda x: normaliser_texte(x["nom"]))


# 3 -- Création des aperçus ----------------------------------------------------


def creer_pixmap(
    fonction, taille: int = TAILLE_ICONE, fond=Qt.GlobalColor.transparent
) -> QPixmap:

    pixmap = QPixmap(taille, taille)
    pixmap.fill(fond)

    painter = QPainter(pixmap)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
    painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)

    try:

        fonction(
            painter,
            QPointF(taille / 2, taille / 2),
            taille * 0.94,
        )

    finally:
        painter.end()

    return pixmap


# 4 -- Widget représentant une icône -------------------------------------------


class CarteIcone(QFrame):

    def __init__(self, icone: dict, parent=None):

        super().__init__(parent)

        self.setObjectName("carte_icone")
        self.setFixedSize(LARGEUR_CARTE, HAUTEUR_CARTE)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(14, 12, 14, 12)
        layout.setSpacing(7)

        # Aperçu de l'illustration.
        self.apercu = QLabel()
        self.apercu.setObjectName("apercu_icone")
        self.apercu.setFixedSize(TAILLE_APERCU, TAILLE_APERCU)
        self.apercu.setAlignment(Qt.AlignmentFlag.AlignCenter)

        if icone["erreur"] is None:

            try:
                pixmap = creer_pixmap(icone["fonction"])
                self.apercu.setPixmap(pixmap)

            except Exception as erreur:
                self.afficher_erreur(str(erreur))

        else:
            self.afficher_erreur(icone["erreur"])

        layout.addWidget(self.apercu, alignment=Qt.AlignmentFlag.AlignCenter)

        # Nom du pays.
        nom = QLabel(icone["nom"].replace("_", " ").title())
        nom.setObjectName("nom_pays")
        nom.setAlignment(Qt.AlignmentFlag.AlignCenter)
        nom.setWordWrap(True)
        layout.addWidget(nom)

    def afficher_erreur(self, message: str):

        self.apercu.setText("Erreur\n\n" + message[:160])
        self.apercu.setWordWrap(True)
        self.apercu.setObjectName("erreur_icone")


# 5 -- Fenêtre principale ------------------------------------------------------


class FenetreTestIcones(QWidget):

    def __init__(self):

        super().__init__()

        self.setObjectName("fenetre_principale")
        self.setWindowTitle("Visualisation des icônes de pays")
        self.setMinimumSize(900, 600)
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)

        self.cartes = []
        self.nombre_colonnes = 0

        self.setStyleSheet(f"""
            QWidget#fenetre_principale {{
                background-color: {COULEUR_FOND};
            }}

            QFrame#entete {{
                background-color: #FFFFFF;
                border: 1px solid #E5E8EF;
                border-radius: 17px;
            }}

            QLabel#titre {{
                color: {COULEUR_TEXTE};
                font-size: 25px;
                font-weight: 700;
                background: transparent;
                border: none;
            }}

            QLabel#information {{
                color: {COULEUR_TEXTE_SECONDAIRE};
                font-size: 13px;
                background: transparent;
                border: none;
            }}

            QLabel#aide_clavier {{
                color: #788493;
                font-size: 12px;
                background: transparent;
                border: none;
            }}

            QFrame#carte_icone {{
                background-color: {COULEUR_CARTE};
                border: 1px solid #E2E6ED;
                border-radius: 17px;
            }}

            QFrame#carte_icone:hover {{
                background-color: #FBFCFF;
                border: 1px solid #B9C9DD;
            }}

            QLabel#apercu_icone {{
                background-color: transparent;
                border: none;
            }}

            QLabel#nom_pays {{
                color: {COULEUR_TEXTE};
                font-size: 15px;
                font-weight: 600;
                background-color: transparent;
                border: none;
                padding-top: 2px;
            }}

            QLabel#erreur_icone {{
                color: {COULEUR_ERREUR};
                font-size: 11px;
                background-color: #FFF6F5;
                border: 1px solid #F0D8D5;
                border-radius: 10px;
                padding: 8px;
            }}

            QScrollArea {{
                border: none;
                background: transparent;
            }}

            QScrollArea QWidget#qt_scrollarea_viewport {{
                background: transparent;
                border: none;
            }}

            QScrollBar:vertical {{
                background: #E8EBF1;
                width: 12px;
                margin: 4px 2px 4px 2px;
                border-radius: 6px;
            }}

            QScrollBar::handle:vertical {{
                background: #C4CCD8;
                min-height: 42px;
                border-radius: 6px;
            }}

            QScrollBar::handle:vertical:hover {{
                background: #AAB6C6;
            }}

            QScrollBar::add-line:vertical,
            QScrollBar::sub-line:vertical {{
                height: 0px;
                border: none;
            }}

            QScrollBar::add-page:vertical,
            QScrollBar::sub-page:vertical {{
                background: transparent;
            }}

            QScrollBar:horizontal {{
                height: 0px;
                border: none;
            }}
            """)

        layout_principal = QVBoxLayout(self)
        layout_principal.setContentsMargins(24, 20, 24, 22)
        layout_principal.setSpacing(15)

        # En-tête.
        entete = QFrame()
        entete.setObjectName("entete")

        layout_entete = QVBoxLayout(entete)
        layout_entete.setContentsMargins(22, 16, 22, 16)
        layout_entete.setSpacing(7)

        self.titre = QLabel("Collection des icônes de pays")
        self.titre.setObjectName("titre")
        layout_entete.addWidget(self.titre)

        ligne_informations = QHBoxLayout()
        ligne_informations.setSpacing(12)

        self.information = QLabel("Chargement des icônes…")
        self.information.setObjectName("information")
        ligne_informations.addWidget(self.information)

        ligne_informations.addStretch()

        self.aide_clavier = QLabel(
            "F11 : plein écran / fenêtre   ·   Échap : quitter le plein écran"
        )
        self.aide_clavier.setObjectName("aide_clavier")
        ligne_informations.addWidget(self.aide_clavier)

        layout_entete.addLayout(ligne_informations)
        layout_principal.addWidget(entete)

        # Zone défilante.
        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.scroll.setFrameShape(QFrame.Shape.NoFrame)
        self.scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.scroll.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)

        contenu = QWidget()
        contenu.setObjectName("contenu_grille")

        self.grille = QGridLayout(contenu)
        self.grille.setContentsMargins(8, 8, 8, 8)
        self.grille.setHorizontalSpacing(ESPACEMENT_CARTES)
        self.grille.setVerticalSpacing(ESPACEMENT_CARTES)
        self.grille.setAlignment(Qt.AlignmentFlag.AlignTop)

        self.scroll.setWidget(contenu)
        layout_principal.addWidget(self.scroll)

        # Chargement et création des cartes.
        icones = charger_icones()
        nb_erreurs = sum(icone["erreur"] is not None for icone in icones)

        self.information.setText(
            f"{len(icones)} icônes trouvées"
            + (
                f"  ·  {nb_erreurs} erreur(s)"
                if nb_erreurs
                else "  ·  Aucune erreur détectée"
            )
        )

        for icone in icones:
            self.cartes.append(CarteIcone(icone, contenu))

        # Raccourcis clavier.
        self.raccourci_plein_ecran = QShortcut(QKeySequence("F11"), self)
        self.raccourci_plein_ecran.activated.connect(self.basculer_plein_ecran)

        self.raccourci_echap = QShortcut(QKeySequence("Escape"), self)
        self.raccourci_echap.activated.connect(self.quitter_plein_ecran)

        # Le premier calcul est différé pour disposer de la largeur réelle
        # de la zone défilante après l'affichage de la fenêtre.
        QTimer.singleShot(0, self.actualiser_grille)

    def actualiser_grille(self):
        """Réorganise les cartes en fonction de la largeur disponible."""

        if not self.cartes:
            return

        largeur = self.scroll.viewport().width()
        largeur_utile = max(1, largeur - 16)

        colonnes = max(
            1,
            (largeur_utile + ESPACEMENT_CARTES) // (LARGEUR_CARTE + ESPACEMENT_CARTES),
        )
        colonnes = min(colonnes, len(self.cartes))

        if colonnes == self.nombre_colonnes:
            return

        # Retirer les cartes de leur ancienne position sans les détruire.
        for carte in self.cartes:
            self.grille.removeWidget(carte)

        # Réinitialiser les éventuels étirements des anciennes colonnes.
        for colonne in range(self.nombre_colonnes):
            self.grille.setColumnStretch(colonne, 0)

        # Replacer les cartes avec un nombre de colonnes adapté à l'écran.
        derniere_ligne_reste = len(self.cartes) % colonnes
        derniere_ligne = (len(self.cartes) - 1) // colonnes
        decalage_derniere_ligne = (colonnes - derniere_ligne_reste) // 2

        for i, carte in enumerate(self.cartes):
            ligne = i // colonnes
            colonne = i % colonnes

            # Centrer la dernière ligne lorsqu'elle est incomplète.
            if ligne == derniere_ligne and derniere_ligne_reste:
                colonne += decalage_derniere_ligne

            self.grille.addWidget(
                carte,
                ligne,
                colonne,
                alignment=Qt.AlignmentFlag.AlignCenter,
            )

        # Les colonnes se partagent la largeur disponible.
        for colonne in range(colonnes):
            self.grille.setColumnStretch(colonne, 1)

        self.nombre_colonnes = colonnes

    def resizeEvent(self, event):
        super().resizeEvent(event)
        QTimer.singleShot(0, self.actualiser_grille)

    def basculer_plein_ecran(self):
        if self.isFullScreen():
            self.showMaximized()
        else:
            self.showFullScreen()

    def quitter_plein_ecran(self):
        if self.isFullScreen():
            self.showMaximized()


# 6 -- Test de chargement et export PNG ----------------------------------------


def tester_chargement() -> bool:
    """Vérifie que chaque icône est trouvée à partir du vrai nom de son pays."""

    # Les clefs de granularite_max_pays sont les noms utilisés par l'application.
    noms_par_module = {normaliser_nom_pays(nom): nom for nom in granularite_max_pays}
    problemes = []
    icones = charger_icones()

    for icone in icones:
        nom_pays = noms_par_module.get(icone["nom"])

        if icone["erreur"] is not None:
            problemes.append(f"{icone['nom']} : {icone['erreur']}")
        elif nom_pays is None:
            problemes.append(f"{icone['nom']} : aucun pays ne correspond à ce nom")
        elif charger_icone_pays(nom_pays) is not icone["fonction"]:
            problemes.append(f"{icone['nom']} : introuvable avec « {nom_pays} »")

    print(f"{len(icones)} icônes testées, {len(problemes)} problème(s)")
    for probleme in problemes:
        print(f"  - {probleme}")

    return not problemes


def exporter_png(dossier: str, pays: list[str] | None = None) -> bool:
    """Exporte les icônes en PNG ; toutes si pays est vide."""

    icones = charger_icones()
    succes = True

    if pays:
        demandes = {normaliser_nom_pays(nom) for nom in pays}
        for nom in sorted(demandes - {icone["nom"] for icone in icones}):
            print(f"  - {nom} : aucun script trouvé")
            succes = False
        icones = [icone for icone in icones if icone["nom"] in demandes]

    os.makedirs(dossier, exist_ok=True)
    nb_exportees = 0

    for icone in icones:
        try:
            if icone["erreur"] is not None:
                raise RuntimeError(icone["erreur"])

            for taille in TAILLES_EXPORT:
                chemin = os.path.join(dossier, f"{icone['nom']}_{taille}.png")
                pixmap = creer_pixmap(
                    icone["fonction"], taille, QColor(COULEUR_FOND_EXPORT)
                )
                if not pixmap.save(chemin):
                    raise OSError(f"écriture impossible de {chemin}")
            nb_exportees += 1

        except Exception as erreur:
            print(f"  - {icone['nom']} : {erreur}")
            succes = False

    print(f"{nb_exportees} icône(s) exportée(s) dans {dossier}")
    return succes


# 7 -- Lancement ---------------------------------------------------------------


if __name__ == "__main__":

    # Console Windows : évite les erreurs sur les noms accentués.
    if sys.stdout is not None:
        sys.stdout.reconfigure(encoding="utf-8")

    parseur = argparse.ArgumentParser(description="Icônes des pays")
    parseur.add_argument("--test", action="store_true", help="teste le chargement")
    parseur.add_argument("--export", metavar="DOSSIER", help="exporte en PNG")
    parseur.add_argument("--pays", nargs="+", help="limite l'export à ces pays")
    arguments = parseur.parse_args()

    if arguments.pays and not arguments.export:
        parseur.error("--pays s'utilise avec --export")

    app = QApplication(sys.argv[:1])

    if arguments.test or arguments.export:
        succes = True
        if arguments.test:
            succes = tester_chargement()
        if arguments.export:
            succes = exporter_png(arguments.export, arguments.pays) and succes
        sys.exit(0 if succes else 1)

    fenetre = FenetreTestIcones()
    fenetre.showFullScreen()

    sys.exit(app.exec())
