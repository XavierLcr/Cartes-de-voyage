################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_1_Onglets/onglet_2                                           #
# Onglet 2 – Arbre d'affichage des voyages                                     #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from datetime import datetime

from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6 import QtGui
from PyQt6.QtWidgets import QTreeWidget, QTreeWidgetItem

from _0_Utilitaires._0_2_fonctions_graphiques import (
    renvoyer_couleur_widget,
)

# 1 -- Classe de création de l'arbre des voyages -------------------------------


class ArbreVoyages(QTreeWidget):
    """Affiche les voyages et leurs informations dans un arbre hiérarchique.

    L'identifiant de chaque voyage est stocké dans ``UserRole`` afin de permettre
    son édition lors d'un double-clic.
    """

    # Émis avec l'identifiant du voyage lors d'un double-clic
    voyage_double_clique = pyqtSignal(str)

    def __init__(self, constantes, fonction_traduire, parent=None):
        super().__init__(parent)

        self.constantes = constantes
        self.fonction_traduire = fonction_traduire
        self.langue = "français"
        self.couleurs = {}

        # Configuration de l'arbre
        self.setHeaderHidden(True)
        self.setColumnCount(1)
        self.setIndentation(20)
        self.setExpandsOnDoubleClick(True)
        self.setAlternatingRowColors(False)
        self.setAnimated(True)

        self.itemDoubleClicked.connect(self._on_double_clique)

    # -- Configuration -------------------------------------------------

    def set_langue(self, langue):
        """Définit la langue utilisée pour les libellés des sections."""
        self.langue = langue

    def set_style(self, style, teinte, nuances):
        """Calcule les couleurs associées aux trois niveaux de l'arbre."""

        self.couleurs = {
            1: renvoyer_couleur_widget(
                style=style,
                teinte=teinte,
                nuances=nuances,
                clair="#C1D9EE",
                sombre="#1A3B9B",
            ),
            2: renvoyer_couleur_widget(
                style=style,
                teinte=teinte,
                nuances=nuances,
                clair="#D6E4F0",
                sombre="#2A5BB8",
            ),
            3: renvoyer_couleur_widget(
                style=style,
                teinte=teinte,
                nuances=nuances,
                clair="#E2F0FD",
                sombre="#3A7BD5",
            ),
        }

    def _appliquer_fond(self, item, niveau=None, transparent=False):
        """Applique uniformément le fond d'un élément selon son niveau."""
        couleur = (
            Qt.GlobalColor.transparent
            if transparent
            else self.couleurs.get(niveau, "#FFFFFF")
        )
        item.setBackground(0, QtGui.QBrush(QtGui.QColor(couleur)))

    # -- Interactions ----------------------------------------------------

    def _on_double_clique(self, item, column):
        """Émet l'identifiant du voyage lorsque son nœud est double-cliqué."""
        voyage_identifiant = item.data(column, Qt.ItemDataRole.UserRole)
        if voyage_identifiant:
            self.voyage_double_clique.emit(voyage_identifiant)

    # -- Remplissage de l'arbre -------------------------------------------

    def peupler(self, voyages: dict, ordre_clefs: list):
        """Vide puis reconstruit l'arbre à partir de `voyages`, dans l'ordre donné."""

        self.clear()

        for voyage_ident in ordre_clefs:

            voyage_temp = voyages.get(voyage_ident, {})

            voyage_item = QTreeWidgetItem(
                self.invisibleRootItem(),
                [voyage_temp.get("nom") or voyage_ident],
            )
            self._appliquer_fond(voyage_item, niveau=1)
            voyage_item.setData(0, Qt.ItemDataRole.UserRole, voyage_ident)

            self._ajouter_elements(voyage_item, voyage_temp, niveau=2)

        self.collapseAll()

    def _ajouter_elements(self, parent_item, data, niveau=1):
        """Ajoute récursivement les informations d'un voyage à l'arbre.

        Les dictionnaires sont parcourus par clé, les listes triées et les
        valeurs scalaires affichées directement. Les dates sont converties au
        format jour/mois/année pour l'affichage.
        """

        if isinstance(data, dict):
            for cle, valeur in data.items():

                if cle == "nom":
                    continue

                elif cle in ("date_debut", "date_fin"):
                    if valeur:
                        child = QTreeWidgetItem(
                            parent_item,
                            [
                                f"{self.fonction_traduire(f'voyage_{cle}')} : "
                                f"{datetime.strptime(str(valeur), '%Y-%m-%d').strftime('%d/%m/%Y')}"
                            ],
                        )
                        self._appliquer_fond(child, niveau=niveau)

                elif cle in ("granu_1", "granu_2"):
                    if valeur:
                        child = QTreeWidgetItem(
                            parent_item,
                            [
                                self.constantes.parametres_traduits.get(
                                    "granularite", {}
                                )
                                .get(self.langue, {})
                                .get(
                                    "Départements"
                                    if str(cle) == "granu_2"
                                    else "Régions"
                                )
                            ],
                        )
                        self._appliquer_fond(child, niveau=niveau)
                        self._ajouter_elements(child, valeur, niveau + 1)

                elif cle == "compagnons":

                    if valeur:
                        child = QTreeWidgetItem(
                            parent_item,
                            [self.fonction_traduire(f"voyage_{cle}")],
                        )
                        self._appliquer_fond(child, niveau=niveau)
                        self._ajouter_elements(child, valeur, niveau + 1)

                else:
                    child = QTreeWidgetItem(parent_item, [str(cle)])
                    self._appliquer_fond(child, niveau=niveau)
                    self._ajouter_elements(child, valeur, niveau + 1)

        elif isinstance(data, list):
            for item in sorted(data):
                child = QTreeWidgetItem(parent_item, [f"❉ {str(item)}"])
                self._appliquer_fond(child, transparent=True)

        else:
            child = QTreeWidgetItem(parent_item, [str(data)])
            self._appliquer_fond(child, transparent=True)
