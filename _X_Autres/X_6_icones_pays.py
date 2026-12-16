################################################################################
# Projet de cartes de voyage                                                   #
# _X_Autres/                                                                   #
# X.6 – Visualisation des icônes des pays                                      #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------

import sys, os
import importlib
import pkgutil
import re

sys.path.append(os.getcwd())

from PyQt6.QtCore import Qt, QPointF
from PyQt6.QtGui import QPainter, QPixmap
from PyQt6.QtWidgets import (
    QApplication,
    QWidget,
    QLabel,
    QVBoxLayout,
    QGridLayout,
    QScrollArea,
    QFrame,
)

from _4_Interface import _4_4_Icones_pays

# 1 -- Paramètres ---------------------------------------------------------------


TAILLE_ICONE = 140
NOMBRE_COLONNES = 4

COULEUR_FOND = "#F3F4F8"
COULEUR_CARTE = "#FFFFFF"
COULEUR_TEXTE = "#46515C"
COULEUR_ERREUR = "#C65B5B"


# 2 -- Chargement des icônes ----------------------------------------------------


def charger_icones():

    icones = []

    for module_info in pkgutil.iter_modules(_4_4_Icones_pays.__path__):

        # Vérifier le format du nom du fichier
        correspondance = re.fullmatch(
            r"_4_4_(\d+)_(.+)",
            module_info.name,
        )

        if correspondance is None or correspondance.group(1) == "000":
            continue

        nom_pays = correspondance.group(2)

        try:

            # Import dynamique du module
            module = importlib.import_module(
                f"{_4_4_Icones_pays.__name__}.{module_info.name}"
            )

            # Récupération de la fonction de dessin
            fonction = getattr(
                module,
                f"draw_{nom_pays}_icon",
                None,
            )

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

    return sorted(icones, key=lambda x: x["nom"].lower())


# 3 -- Création des aperçus -----------------------------------------------------


def creer_pixmap(fonction):

    pixmap = QPixmap(TAILLE_ICONE, TAILLE_ICONE)
    pixmap.fill(Qt.GlobalColor.transparent)

    painter = QPainter(pixmap)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
    painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)

    try:

        fonction(
            painter,
            QPointF(TAILLE_ICONE / 2, TAILLE_ICONE / 2),
            TAILLE_ICONE * 0.90,
        )

    finally:
        painter.end()

    return pixmap


# 4 -- Widget représentant une icône -------------------------------------------


class CarteIcone(QFrame):

    def __init__(self, icone: dict, parent=None):

        super().__init__(parent)

        self.setObjectName("carte_icone")
        self.setFixedSize(190, 205)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(5)

        # Aperçu de l'illustration
        self.apercu = QLabel()
        self.apercu.setFixedSize(150, 150)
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

        # Nom du pays
        nom = QLabel(icone["nom"].replace("_", " ").title())
        nom.setAlignment(Qt.AlignmentFlag.AlignCenter)
        nom.setStyleSheet(
            f"color: {COULEUR_TEXTE};" "font-size: 13px;" "font-weight: 600;"
        )

        layout.addWidget(nom)

    def afficher_erreur(self, message):

        self.apercu.setText("Erreur\n\n" + message[:100])
        self.apercu.setWordWrap(True)
        self.apercu.setStyleSheet(f"color: {COULEUR_ERREUR};" "font-size: 10px;")


# 5 -- Fenêtre principale -------------------------------------------------------


class FenetreTestIcones(QWidget):

    def __init__(self):

        super().__init__()

        self.setWindowTitle("Visualisation des icônes de pays")
        self.resize(900, 850)

        self.setStyleSheet(f"""
            QWidget {{
                background-color: {COULEUR_FOND};
            }}

            QFrame#carte_icone {{
                background-color: {COULEUR_CARTE};
                border: 1px solid #E1E4EA;
                border-radius: 12px;
            }}

            QScrollArea {{
                border: none;
                background-color: transparent;
            }}
            """)

        layout_principal = QVBoxLayout(self)
        layout_principal.setContentsMargins(20, 20, 20, 20)
        layout_principal.setSpacing(15)

        # En-tête
        self.titre = QLabel("Collection des icônes de pays")
        self.titre.setStyleSheet(
            "font-size: 22px;" "font-weight: 700;" f"color: {COULEUR_TEXTE};"
        )

        layout_principal.addWidget(self.titre)

        # Chargement des icônes
        icones = charger_icones()

        nb_erreurs = sum(icone["erreur"] is not None for icone in icones)

        self.information = QLabel(
            f"{len(icones)} icônes trouvées"
            + (f" · {nb_erreurs} erreur(s)" if nb_erreurs else "")
        )

        self.information.setStyleSheet("font-size: 12px;" "color: #89929D;")

        layout_principal.addWidget(self.information)

        # Zone défilante
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)

        contenu = QWidget()
        grille = QGridLayout(contenu)
        grille.setContentsMargins(5, 5, 5, 5)
        grille.setSpacing(15)

        # Ajout des cartes
        for i, icone in enumerate(icones):

            ligne = i // NOMBRE_COLONNES
            colonne = i % NOMBRE_COLONNES

            carte = CarteIcone(icone)

            grille.addWidget(
                carte,
                ligne,
                colonne,
                alignment=Qt.AlignmentFlag.AlignCenter,
            )

        scroll.setWidget(contenu)
        layout_principal.addWidget(scroll)


# 6 -- Lancement ----------------------------------------------------------------


if __name__ == "__main__":

    app = QApplication(sys.argv)

    fenetre = FenetreTestIcones()
    fenetre.show()

    sys.exit(app.exec())
