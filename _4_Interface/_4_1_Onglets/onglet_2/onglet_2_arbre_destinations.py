################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_1_Onglets/onglet_2                                           #
# Onglet 2 – Résumé des destinations visitées                                  #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import QColor, QFont, QFontMetricsF, QPen

from _0_Utilitaires._0_07_fonctions_voyages import creer_liste_destinations, trier_noms
from _4_Interface._4_1_Onglets.onglet_2.onglet_2_arbre_cartes import (
    SEPARATEUR,
    ArbreCartes,
)
from _4_Interface._4_1_Onglets.onglet_2.onglet_2_dessin import (
    couleurs_billet,
    dessiner_chevron,
    dessiner_drapeau,
    ecrire,
    police,
)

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
        clef: valeur for clef, valeur in (dico_plat or {}).items() if valeur is not None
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


class ArbreDestinations(ArbreCartes):
    """Affiche une carte par pays visité, avec la part de ses lieux déjà vus.

    Une fois dépliée, la carte montre les régions ou les départements visités.
    """

    HAUTEUR_CARTE = 46

    def __init__(self, traduire_depuis_id, constantes, parent=None):
        super().__init__(constantes, traduire_depuis_id, parent)
        self.dicts_granu = {"granu_1": {}, "granu_2": {}}

    def set_dicts_granu(self, dict_nv: dict):
        """Remplace les destinations et reconstruit immédiatement l'arbre."""
        self.dicts_granu = dict_nv
        self.maj_layout_resume()

    # 2.1 -- Remplissage -------------------------------------------------------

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

        donnees = (liste_temp[0] or {}) | filtrer_hierarchie(
            dico_plat=(liste_temp[1] or {}),
            dico_hier=self.constantes.hierarchie_par_pays,
        )

        self.remplir(
            [
                (pays, *self._preparer_pays(pays, donnees[pays]))
                for pays in sorted(donnees, key=lambda x: trier_noms(self.nom_pays(x)))
            ]
        )

    def _preparer_pays(self, pays: str, lieux: dict | list | None):
        """Prépare la carte d'un pays et ses détails.

        `lieux` est une liste de régions, ou un dictionnaire dont les clefs sont
        les régions et les valeurs leurs départements.
        """

        hierarchie = self.constantes.hierarchie_par_pays.get(pays, {})

        if isinstance(lieux, dict):
            granularite = "Départements"
            visites = sum(len(deps) for deps in lieux.values())
            total = sum(len(deps) for deps in hierarchie.values())
            details = [
                {
                    "titre": region,
                    "texte": SEPARATEUR.join(sorted(lieux[region], key=trier_noms)),
                }
                for region in sorted(lieux, key=trier_noms)
            ]

        else:
            lieux = lieux or []
            granularite = "Régions"
            visites, total = len(lieux), len(hierarchie)
            details = [
                {
                    "titre": self.nom_granularite(granularite),
                    "texte": SEPARATEUR.join(sorted(lieux, key=trier_noms)),
                }
            ]

        contenu = {
            "titre": self.nom_pays(pays),
            "pays": pays,
            "continent": self.continent(pays),
            "granularite": self.nom_granularite(granularite),
            "visites": visites,
            "total": max(total, visites),
        }

        return contenu, details if visites else []

    # 2.2 -- Dessin d'une carte ------------------------------------------------

    def dessiner_carte(self, painter, zone, contenu, survol, ouvert):
        """Dessine la carte d'un pays : drapeau, nom et jauge des lieux visités."""

        carte = zone.adjusted(3, 2, -4, -4)

        # Avec le thème des cartes, toute la carte prend la couleur du pays.
        couleurs = couleurs_billet(
            self.couleurs,
            contenu["pays"],
            contenu["continent"],
            plein=bool(self.couleurs["theme"]),
        )

        # -- Ombre et fond -----------------------------------------------------
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor(30, 35, 70, 28 if survol else 16))
        painter.drawRoundedRect(carte.translated(0, 1.5), 9, 9)
        painter.setBrush(couleurs["papier"])
        painter.setPen(QPen(couleurs["bord_survol" if survol else "bord"], 1.0))
        painter.drawRoundedRect(carte, 9, 9)

        # -- Drapeau -----------------------------------------------------------
        dessiner_drapeau(
            painter,
            QRectF(carte.left() + 9, carte.center().y() - 11, 32, 22),
            self.drapeau(contenu["pays"]),
        )

        # -- Nom, et nombre de lieux à droite ----------------------------------
        ligne = QRectF(carte.left() + 51, carte.top() + 4, 0, 19)
        ligne.setRight(carte.right() - 28)

        compte = ""
        if contenu["visites"]:
            compte = f"{contenu['granularite']} : " + (
                f"{contenu['visites']} / {contenu['total']}"
            )
        petite = police(self.font(), 11)
        largeur = QFontMetricsF(petite).horizontalAdvance(compte) + 1

        ecrire(
            painter,
            ligne.adjusted(0, 0, -largeur - 8, 0),
            contenu["titre"],
            police(self.font(), 13.5, QFont.Weight.Bold),
            couleurs["texte"],
        )
        ecrire(
            painter,
            ligne.adjusted(ligne.width() - largeur, 0, 0, 0),
            compte,
            petite,
            couleurs["texte_doux"],
        )

        # -- Jauge -------------------------------------------------------------
        jauge = QRectF(ligne.left(), carte.bottom() - 12, ligne.width(), 5)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(couleurs["jauge_vide"])
        painter.drawRoundedRect(jauge, 2.5, 2.5)
        if contenu["visites"]:
            jauge.setWidth(
                max(5, jauge.width() * contenu["visites"] / contenu["total"])
            )
            painter.setBrush(couleurs["jauge"])
            painter.drawRoundedRect(jauge, 2.5, 2.5)

        # -- Flèche d'ouverture ------------------------------------------------
        if contenu["visites"]:
            dessiner_chevron(
                painter,
                QPointF(carte.right() - 14, carte.center().y()),
                ouvert,
                couleurs["texte_doux"],
            )
