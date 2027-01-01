################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_1_Onglets/onglet_4/onglet_4_6                                #
# Onglet 4.6 – Tableau de bord                                                 #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from functools import partial

from PyQt6.QtCore import QRectF
from PyQt6.QtGui import QPainter
from PyQt6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout

from _0_Utilitaires._0_01_fonctions_generales import voyages_vers_destinations
from _0_Utilitaires._0_03_fonctions_pyqt6 import image_ombre_onglet_4_6
from _0_Utilitaires._0_19_lieux_de_vie import garder_voyages
from _4_Interface._4_1_Onglets.onglet_2.onglet_2_01_dessin import charger_drapeau
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_6.onglet_4_6_1.onglet_4_6_1_pays_visites import (
    CompteurCirculaireWidget,
)
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_6.onglet_4_6_2.onglet_4_6_2_nombre_voyages import (
    NombreVoyagesAnnu,
)
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_6.onglet_4_6_3.onglet_4_6_3_jours_par_mois import (
    JoursVoyagesParMoisWidget,
)
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_6.onglet_4_6_4.onglet_4_6_4_souvenir_du_jour import (
    SouvenirDuJourWidget,
)


# 1 -- Onglet du portrait client -----------------------------------------------


class OngletTableauDeBord(QWidget):
    """Page du tableau de bord : pays, voyages, jours par mois et souvenir du jour."""

    langue = "français"
    voyages = {}

    def __init__(
        self,
        constantes,
        fct_traduction,
        parent=None,
        duree_animation: int = 1000,  # ms
    ):
        super().__init__(parent=parent)

        # Les cartes sont alignées avec le haut du menu. Leur ombre, qui part vers le
        # bas, a besoin d'un peu de place pour ne pas être coupée net.
        layout = QVBoxLayout()
        layout.setContentsMargins(3, 1, 9, 9)

        # Nom de chaque langue dans cette langue
        self.langues = constantes.dict_langues_dispo

        # Compteur de pays visités
        self.compteur_pays = CompteurCirculaireWidget(
            maximum=len(constantes.granularite_max_pays.keys()),
            fonction_traduction=fct_traduction,
            duree_animation=duree_animation,
            n_poissons=15,
        )

        # Compteur de voyages
        self.n_voyages_histo = NombreVoyagesAnnu(
            fonction_traduction=fct_traduction,
            duree_animation=duree_animation,
            fete=constantes.dict_themes_temporaires.get("port"),
            ecritures=constantes.ecriture_des_dates,
            charger_drapeau=partial(
                charger_drapeau, constantes.direction_donnees_drapeaux
            ),
        )

        # Compteur de jours
        self.n_jours_voyages = JoursVoyagesParMoisWidget(
            fonction_traduction=fct_traduction, duree_animation=duree_animation
        )

        # Souvenir du jour, et son ombre gardée en image
        self._style = 1
        self._ombre = (None, None)
        self.souvenir_du_jour = SouvenirDuJourWidget(
            constantes=constantes,
            fonction_traduction=fct_traduction,
            duree_animation=duree_animation,
        )

        layout_temp = QHBoxLayout()
        layout_temp.addWidget(self.n_voyages_histo, stretch=1)
        layout_temp.addWidget(self.n_jours_voyages, stretch=1)
        layout.addLayout(layout_temp, stretch=1)

        layout_temp = QHBoxLayout()
        layout_temp.addWidget(self.compteur_pays, stretch=1)
        layout_temp.addWidget(self.souvenir_du_jour, stretch=1)
        layout_temp.addStretch()
        layout.addLayout(layout_temp, stretch=1)

        self.setLayout(layout)

    def set_langue(self, langue):
        """Traduit les textes des quatre panneaux."""
        self.langue = langue
        self.compteur_pays.set_langue()
        self.n_voyages_histo.set_langue(langue, self.langues.get(langue, ""))
        self.n_jours_voyages.set_langue(langue, self.langues.get(langue, ""))
        self.souvenir_du_jour.set_langue(langue=langue)

    def set_voyages(self, voyages: dict, a_venir: dict | None = None):
        """
        Change les voyages.

        a_venir : voyages pas encore commencés. Ils ne sont pas comptés, mais le
        port annonce ceux des prochaines semaines.
        """

        self.voyages = voyages

        # Habiter quelque part n'est ni un voyage, ni une suite de jours voyagés.
        sans_lieux_de_vie = garder_voyages(voyages)
        self.n_voyages_histo.set_voyages(
            voyages=sans_lieux_de_vie, a_venir=garder_voyages(a_venir or {})
        )
        self.n_jours_voyages.set_voyages(voyages=sans_lieux_de_vie)
        self.souvenir_du_jour.set_voyages(voyages=sans_lieux_de_vie)

        destinations_temp = voyages_vers_destinations(dict_voyages=voyages)
        destinations_temp = set(
            list((destinations_temp.get("granu_1") or {}).keys())
            + list((destinations_temp.get("granu_2") or {}).keys())
        )
        self.compteur_pays.set_value(value=len(destinations_temp))

    def set_style(self, style, nuances, teintes):
        """Transmet le style de l'application aux quatre panneaux."""

        self.compteur_pays.set_style(style=style)
        self.n_voyages_histo.set_style(style=style, nuances=nuances, teintes=teintes)
        self.n_jours_voyages.set_style(style=style, nuances=nuances, teintes=teintes)
        self.souvenir_du_jour.set_style(style=style, nuances=nuances, teintes=teintes)
        self._style = style
        self.update()

    def update_widgets(self):
        """Rejoue l'animation d'arrivée des quatre panneaux."""
        self.compteur_pays.relancer_animation()
        self.n_voyages_histo.relancer_animation()
        self.n_jours_voyages.relancer_animation()
        self.souvenir_du_jour.relancer_animation()

    def paintEvent(self, event):
        """
        Pose sous le souvenir du jour la même ombre que celle des cartes voisines.

        Un effet d'ombre serait recalculé à chaque flocon qui tombe : ici, l'image
        est gardée tant que la taille et le thème ne changent pas.
        """

        carte = self.souvenir_du_jour
        reglages = (carte.size(), self.devicePixelRatioF(), self._style)
        if self._ombre[0] != reglages:
            image = image_ombre_onglet_4_6(
                *reglages, rayon=carte.rayon_des_coins(carte.size())
            )
            self._ombre = (reglages, image)

        marge, image = self._ombre[1]
        painter = QPainter(self)
        painter.drawPixmap(
            QRectF(carte.geometry()).adjusted(-marge, -marge, marge, marge),
            image,
            QRectF(image.rect()),
        )
