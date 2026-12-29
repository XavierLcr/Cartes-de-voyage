################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_1_Onglets/onglet_2                                           #
# Onglet 2 – Arbre d'affichage des voyages                                     #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from datetime import datetime

from PyQt6.QtCore import QEvent, QRectF, Qt, QTimer, pyqtSignal
from PyQt6 import QtGui
from PyQt6.QtWidgets import (
    QStyledItemDelegate,
    QToolTip,
    QTreeWidget,
    QTreeWidgetItem,
)

from _0_Utilitaires._0_2_fonctions_graphiques import (
    renvoyer_couleur_widget,
)
from _4_Interface._4_3_Dessins._4_3_1_Icones._4_3_1_35_crayon import (
    _dessiner_icone_crayon,
)


# 1 -- Dessin du crayon sur la ligne survolée ----------------------------------


class DessinLigneVoyage(QStyledItemDelegate):
    """Dessine une ligne de l'arbre, avec un crayon si la souris la survole."""

    def paint(self, painter, option, index):
        super().paint(painter, option, index)

        arbre = self.parent()
        if arbre.voyage_survole is None or (
            index.data(Qt.ItemDataRole.UserRole) != arbre.voyage_survole
        ):
            return

        zone = arbre.zone_crayon(option.rect)
        _dessiner_icone_crayon(
            painter,
            zone.center(),
            arbre.TAILLE_CRAYON * (1.2 if arbre.crayon_survole else 1.0),
        )


# 2 -- Classe de création de l'arbre des voyages -------------------------------


class ArbreVoyages(QTreeWidget):
    """Affiche les voyages et leurs informations dans un arbre hiérarchique.

    L'identifiant de chaque voyage est stocké dans ``UserRole`` afin de permettre
    son édition lors d'un double-clic, ou d'un clic sur le crayon de sa ligne.
    """

    # Émis avec l'identifiant du voyage lors d'un double-clic
    voyage_double_clique = pyqtSignal(str)

    # Émis avec l'identifiant du voyage lors d'un clic sur son crayon
    crayon_clique = pyqtSignal(str)

    TAILLE_CRAYON = 14
    LARGEUR_ZONE_CRAYON = 30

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

        # Crayon de modification, sur la ligne du voyage survolé
        self.voyage_survole = None
        self.crayon_survole = False
        self.crayon_presse = None
        self.setMouseTracking(True)
        self.setItemDelegate(DessinLigneVoyage(self))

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

    # -- Crayon ----------------------------------------------------------

    def zone_crayon(self, rectangle) -> QRectF:
        """Donne la zone du crayon, à droite de la ligne visible."""

        return QRectF(
            self.viewport().width() - self.LARGEUR_ZONE_CRAYON,
            rectangle.top(),
            self.LARGEUR_ZONE_CRAYON,
            rectangle.height(),
        )

    def _survoler(self, position=None):
        """Retient le voyage et le crayon qui se trouvent sous la souris."""

        item = self.itemAt(position) if position is not None else None
        voyage = item.data(0, Qt.ItemDataRole.UserRole) if item else None
        crayon = voyage is not None and self.zone_crayon(
            self.visualItemRect(item)
        ).contains(position.toPointF())

        if (voyage, crayon) != (self.voyage_survole, self.crayon_survole):
            self.voyage_survole, self.crayon_survole = voyage, crayon
            self.viewport().setCursor(
                Qt.CursorShape.PointingHandCursor
                if crayon
                else Qt.CursorShape.ArrowCursor
            )
            self.viewport().update()

    def mouseMoveEvent(self, event):
        super().mouseMoveEvent(event)
        self._survoler(event.position().toPoint())

    def mousePressEvent(self, event):
        super().mousePressEvent(event)
        self._survoler(event.position().toPoint())
        self.crayon_presse = (
            self.voyage_survole
            if self.crayon_survole and event.button() == Qt.MouseButton.LeftButton
            else None
        )

    def mouseReleaseEvent(self, event):
        super().mouseReleaseEvent(event)
        self._survoler(event.position().toPoint())

        voyage, self.crayon_presse = self.crayon_presse, None
        if voyage and self.crayon_survole and voyage == self.voyage_survole:
            # Une fois le clic terminé : l'arbre est reconstruit après l'édition.
            QTimer.singleShot(0, lambda: self.crayon_clique.emit(voyage))

    def mouseDoubleClickEvent(self, event):
        """Ignore le double-clic sur le crayon, déjà traité au premier clic."""

        self._survoler(event.position().toPoint())
        if not self.crayon_survole:
            super().mouseDoubleClickEvent(event)

    def viewportEvent(self, event):
        """Gère l'infobulle du crayon et la sortie de la souris."""

        if event.type() == QEvent.Type.Leave:
            self._survoler()

        elif event.type() == QEvent.Type.ToolTip and self.crayon_survole:
            QToolTip.showText(
                event.globalPos(),
                self.fonction_traduire("bouton_modifier_voyage"),
                self.viewport(),
            )
            return True

        return super().viewportEvent(event)

    # -- Remplissage de l'arbre -------------------------------------------

    def peupler(self, voyages: dict, ordre_clefs: list):
        """Vide puis reconstruit l'arbre à partir de `voyages`, dans l'ordre donné."""

        self._survoler()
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
