################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_1_Onglets/onglet_2                                           #
# Onglet 2 – Sélection des destinations                                        #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from PyQt6.QtWidgets import QHBoxLayout, QLabel, QPushButton, QLineEdit, QWidget
from PyQt6.QtCore import Qt

from _0_Utilitaires._0_3_fonctions_utiles_pyqt6 import creer_scroll
from _4_Interface._4_1_Onglets.onglet_2.onglet_2_dessin import couleurs_pastille

# 1 -- Style du widget ---------------------------------------------------------


def style_qscroll_compagnons():
    """Retourne le style compact de la zone de défilement des compagnons."""

    return """
            QWidget {
                background-color: transparent;       
                border: 0px transparent;         
            }
        
            QScrollBar:vertical {
                background: transparent;
                width: 8px;
                margin: 0px;
                padding: 0px;
                border: 0px transparent;
            }

            QScrollBar::handle:vertical {
                background: #c0c0c0;
                border: none;
                margin: 0px;
                padding: 0px;
                min-height: 20px;
                border-radius: 4px;
            }

            QScrollBar::handle:vertical:hover {
                background: #a0a0a0;
            }

            QScrollBar::add-line:vertical,
            QScrollBar::sub-line:vertical {
                height: 0px;
                width: 0px;
                background: transparent;
                border: none;
            }

            QScrollBar::add-page:vertical,
            QScrollBar::sub-page:vertical {
                background: transparent;
                border: none;
            }

            QScrollBar:horizontal {
                background: transparent;
                height: 8px;
                margin: 0px;
                padding: 0px;
                border: none;
            }

            QScrollBar::handle:horizontal {
                background: #c0c0c0;
                border: none;
                margin: 0px;
                padding: 0px;
                min-width: 20px;
                border-radius: 4px;
            }

            QScrollBar::handle:horizontal:hover {
                background: #a0a0a0;
            }

            QScrollBar::add-line:horizontal,
            QScrollBar::sub-line:horizontal {
                height: 0px;
                width: 0px;
                background: transparent;
                border: none;
            }

            QScrollBar::add-page:horizontal,
            QScrollBar::sub-page:horizontal {
                background: transparent;
                border: none;
            }
        """


# 2 -- Liste des compagnons de voyage ------------------------------------------


class SaisieTags(QWidget):
    """Widget de saisie de compagnons sous forme de pilules supprimables."""

    def __init__(self, fct_traduction, couleurs: dict, tags_initiaux=None):
        """Initialise le champ, la zone de tags et les valeurs initiales.

        Args:
            fct_traduction: Fonction utilisée pour traduire les textes.
            couleurs: Couleurs renvoyées par ``couleurs_onglet``.
            tags_initiaux: Liste de chaînes à importer au démarrage,
                par exemple ``["Alice", "Bob"]``.
        """
        super().__init__()
        self.fct_traduction = fct_traduction
        self.couleurs = couleurs

        # --- Layout principal ---
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        # Champ de saisie
        self.champ_saisie = QLineEdit()
        self.champ_saisie.setPlaceholderText("Ajouter un voyageur...")
        self.champ_saisie.returnPressed.connect(self.ajouter_tag)
        layout.addWidget(self.champ_saisie)

        # Conteneur pour les tags (horizontal)
        self.conteneur_tags = QHBoxLayout()
        self.conteneur_tags.setSpacing(6)
        self.conteneur_tags.setContentsMargins(0, 4, 0, 0)
        self.conteneur_tags.addStretch()  # pousse les tags à gauche
        scroll_temp = creer_scroll(self.conteneur_tags)
        scroll_temp.setStyleSheet(style_qscroll_compagnons())
        layout.addWidget(scroll_temp)

        # Import des tags initiaux (si fournis)
        if tags_initiaux:
            for tag in tags_initiaux:
                self.ajouter_tag_manuel(tag)

    def ajouter_tag_manuel(self, texte):
        """Ajoute une pilule sans modifier le contenu du champ de saisie.

        Les espaces en début et en fin sont supprimés et une chaîne vide est
        ignorée. Cette méthode sert aussi à importer les tags initiaux.
        """
        texte = texte.strip()
        if not texte:
            return

        _, fond_tag, texte_tag = couleurs_pastille(self.couleurs, texte, "secondaire")

        # --- Widget "pilule" englobant le tag ---
        tag_widget = QWidget()
        tag_widget.setStyleSheet(f"""
            QWidget {{
                background-color: {fond_tag.name()};
                color: {texte_tag.name()};
                border-radius: 11px;
                font-weight: 600;
            }}
            """)

        tag_layout = QHBoxLayout(tag_widget)
        tag_layout.setContentsMargins(8, 2, 4, 2)
        tag_layout.setSpacing(4)

        # Label du nom
        label = QLabel(texte)
        label.setStyleSheet("background: transparent; border: none;")
        tag_layout.addWidget(label)

        # Bouton de suppression (plat, collé au texte)
        btn_supprimer = QPushButton("✕")
        btn_supprimer.setFlat(True)
        btn_supprimer.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_supprimer.setFixedSize(16, 16)
        btn_supprimer.setStyleSheet(f"""
            QPushButton {{
                border: none;
                background: transparent;
                color: {texte_tag.name()};
                font-weight: bold;
                padding: 1px 1px;
            }}
            QPushButton:hover {{
                color: #c0392b;
            }}
            """)
        btn_supprimer.clicked.connect(lambda: self.supprimer_tag(tag_widget))
        tag_layout.addWidget(btn_supprimer)

        # Insère le tag juste avant le stretch final
        self.conteneur_tags.insertWidget(self.conteneur_tags.count() - 1, tag_widget)

    def ajouter_tag(self):
        """Ajoute le texte saisi puis vide le champ si le tag est valide."""
        texte = self.champ_saisie.text().strip()
        if texte:
            self.ajouter_tag_manuel(texte)
            self.champ_saisie.clear()  # Vide le champ après ajout

    def supprimer_tag(self, tag_widget):
        """Retire une pilule du layout et planifie la suppression du widget."""
        self.conteneur_tags.removeWidget(tag_widget)
        tag_widget.deleteLater()

    def obtenir_liste(self):
        """Renvoie les noms des compagnons dans leur ordre d'affichage.

        Le texte encore présent dans le champ est ajouté avant la lecture des
        pilules, afin de ne pas perdre une saisie en cours.
        """

        # Ajout du nom saisi actuel
        self.ajouter_tag()

        valeurs = []
        for i in range(self.conteneur_tags.count()):
            item = self.conteneur_tags.itemAt(i)
            widget = item.widget()
            if widget:  # ignore le stretch (qui n'a pas de widget)
                label = widget.findChild(QLabel)
                if label:
                    valeurs.append(label.text())
        return valeurs

    def set_langue(self):
        """Met à jour le texte d'aide et l'infobulle du champ de saisie."""

        self.champ_saisie.setPlaceholderText(
            self.fct_traduction("compagnons_liste_placeholder")
        )
        self.champ_saisie.setToolTip(
            self.fct_traduction("compagnons_liste_tooltip", suffixe=".")
        )
