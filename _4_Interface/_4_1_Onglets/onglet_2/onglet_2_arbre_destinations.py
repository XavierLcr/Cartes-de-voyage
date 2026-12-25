################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_1_Onglets/onglet_2                                           #
# Onglet 2 – Résumé des destinations visitées                                  #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from PyQt6 import QtGui, QtCore
from PyQt6.QtWidgets import QTreeWidget, QTreeWidgetItem

from _0_Utilitaires._0_2_fonctions_graphiques import (
    renvoyer_couleur_widget,
    creer_dictionnaire_drapeaux,
)
from _0_Utilitaires._0_07_fonctions_voyages import creer_liste_destinations

# 1 -- Fonctions utiles --------------------------------------------------------


## 1.1 -- Passe d'un dictionnaire Pays/Département à Pays/Région/Département ---


def filtrer_hierarchie(dico_plat, dico_hier):
    """
    Filtre le dictionnaire hiérarchique (pays -> régions -> départements)
    selon un dictionnaire plat (pays -> liste de départements).

    Args:
        dico_plat (dict[str, list[str]]): Dictionnaire pays -> départements
        dico_hier (dict[str, dict[str, list[str]]]): Dictionnaire pays -> régions -> départements

    Returns:
        dict[str, dict[str, list[str]]]: Dictionnaire hiérarchique filtré
    """
    dico_filtre = {}
    dico_plat = {
        clef: valeur
        for clef, valeur in (dico_plat or {}).items()
        if valeur is not None
    }

    for pays, regions in (dico_hier or {}).items():
        if pays not in dico_plat:
            continue  # garder seulement les pays communs

        deps_a_garder = set(dico_plat[pays])
        nouvelles_regions = {}

        for region, deps in regions.items():
            # Intersection entre les départements de la région et ceux à garder
            deps_communs = [dep for dep in deps if dep in deps_a_garder]
            if deps_communs:
                nouvelles_regions[region] = deps_communs

        if nouvelles_regions:
            dico_filtre[pays] = nouvelles_regions

    return dico_filtre


# 2 -- Classe de l'onglet de récapitulation des pays visités -------------------


class ArbreDestinations(QTreeWidget):
    """Affiche les régions et départements visités sous forme d'arbre.

    Les noms de pays sont traduits à l'affichage et les drapeaux sont chargés
    une seule fois lors de l'initialisation.
    """

    def __init__(
        self,
        traduire_depuis_id,
        constantes,
        parent=None,
    ):
        super().__init__(parent)

        self.traduire_depuis_id = traduire_depuis_id
        self.emojis_pays = constantes.emojis_pays
        self.noms_pays = constantes.pays_differentes_langues
        self.liste_pays = constantes.hierarchie_par_pays
        self.taille_icone = 24
        self.drapeaux_icones = creer_dictionnaire_drapeaux(
            chemin=constantes.direction_donnees_drapeaux,
            liste_pays=list(constantes.granularite_max_pays.keys()),
            taille=self.taille_icone,
            fallback_onu=True,
        )
        self.dicts_granu = {"granu_1": {}, "granu_2": {}}
        self.langue_utilisee = "français"
        self.couleurs = {}
        self.utiliser_drapeau = True
        self.utiliser_emoji = False

        # Configuration de l'arbre
        self.setHeaderHidden(True)
        self.setAlternatingRowColors(False)
        self.setColumnCount(1)
        self.setIndentation(20)
        self.setExpandsOnDoubleClick(True)
        self.setAnimated(True)
        # Taille de l'icône
        self.setIconSize(QtCore.QSize(self.taille_icone, self.taille_icone))

    def set_dicts_granu(self, dict_nv: dict):
        """Remplace les destinations et reconstruit immédiatement l'arbre."""
        self.dicts_granu = dict_nv
        self.maj_layout_resume()

    def set_langue(self, nouvelle_langue):
        """Définit la langue utilisée pour les noms de pays."""
        self.langue_utilisee = nouvelle_langue

    def set_style(self, style, teinte, nuances):
        """Calcule les couleurs des deux niveaux hiérarchiques."""
        self.couleurs = {
            1: renvoyer_couleur_widget(
                style=style,
                teinte=teinte,
                nuances=nuances,
                clair="#EDE5FF",
                sombre="#1221C1",
            ),
            2: renvoyer_couleur_widget(
                style=style,
                teinte=teinte,
                nuances=nuances,
                clair="#DCF5FF",
                sombre="#7E0E5C",
            ),
        }

    def remplir_arbre(self, pays_donnees):
        """Reconstruit récursivement l'arbre à partir des destinations.

        Les dictionnaires représentent les niveaux hiérarchiques et les listes
        les lieux terminaux. Les couleurs et icônes sont appliquées à chaque
        élément créé.
        """

        self.clear()

        def ajouter_elements(parent_item, data, niveau=1):
            """Ajoute un nœud et ses descendants récursivement."""
            if isinstance(data, dict):
                for cle, valeur in sorted(
                    data.items(),
                    key=lambda x: (
                        self.noms_pays.get(x[0], {}).get(
                            self.langue_utilisee, str(x[0])
                        )
                        if niveau == 1
                        else str(x[0])
                    ),
                ):
                    nom = str(cle)

                    if niveau == 1:
                        nom = self.noms_pays.get(cle, {}).get(self.langue_utilisee, nom)

                    # Ajout de l'emoji (si souhaité)
                    if cle in self.emojis_pays and self.utiliser_emoji:
                        nom += f" {self.emojis_pays[cle]}"

                    child = QTreeWidgetItem(parent_item, [nom])

                    child.setBackground(
                        0,
                        QtGui.QBrush(
                            QtGui.QColor(self.couleurs.get(niveau, "#FFFFFF"))
                        ),
                    )

                    # Ajout du drapeau (si souhaité)
                    if self.utiliser_drapeau:
                        icone_temp = self.drapeaux_icones.get(cle)
                        if icone_temp is not None:
                            child.setIcon(0, icone_temp)

                    ajouter_elements(child, valeur, niveau + 1)

            elif isinstance(data, list):
                for item_temp in data:
                    nom = f"❉ {item_temp}"

                    # Ajout de l'emoji (si souhaité)
                    if item_temp in self.emojis_pays and self.utiliser_emoji:
                        nom += f" {self.emojis_pays[item_temp]}"

                    child = QTreeWidgetItem(parent_item, [nom])
                    child.setBackground(
                        0,
                        QtGui.QBrush(QtGui.QColor(QtCore.Qt.GlobalColor.transparent)),
                    )

                    # Ajout du drapeau (si souhaité)
                    if self.utiliser_drapeau:
                        icone_temp = self.drapeaux_icones.get(item_temp)
                        if icone_temp is not None:
                            child.setIcon(0, icone_temp)

            else:
                child = QTreeWidgetItem(parent_item, [str(data)])
                child.setBackground(
                    0,
                    QtGui.QBrush(QtGui.QColor(QtCore.Qt.GlobalColor.transparent)),
                )

        if pays_donnees:
            ajouter_elements(self.invisibleRootItem(), pays_donnees)

    def maj_layout_resume(self):
        """Prépare les données puis actualise le résumé des destinations.

        La fonction utilitaire retire les régions d'un pays lorsque des
        départements de ce pays sont présents : la priorité est ainsi donnée
        au niveau le plus précis.
        """
        liste_temp = creer_liste_destinations(
            dict_regions=self.dicts_granu.get("granu_1", {}),
            dict_dep=self.dicts_granu.get("granu_2", {}),
        )

        dict_temp = (liste_temp[0] or {}) | filtrer_hierarchie(
            dico_plat=(liste_temp[1] or {}),
            dico_hier=self.liste_pays,
        )

        self.remplir_arbre(dict_temp)
