################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_1_Onglets/onglet_4/onglet_4_6                                #
# Onglet 4.6 – Tableau de bord                                                 #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from functools import partial

from PyQt6.QtCore import QRectF, Qt, QTimer
from PyQt6.QtGui import QPainter
from PyQt6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout

from _0_Utilitaires._0_01_fonctions_generales import voyages_vers_destinations
from _0_Utilitaires._0_03_fonctions_pyqt6 import image_ombre_onglet_4_6
from _0_Utilitaires._0_19_lieux_de_vie import garder_voyages
from _0_Utilitaires._0_21_mouvement import Mouvement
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


# 1 -- Arrivée des panneaux ----------------------------------------------------


class ArriveeDesPanneaux(QWidget):
    """
    Fait arriver les panneaux l'un après l'autre, pour que l'œil suive chacun.

    Posée devant eux sans gêner la souris, elle estompe ceux qui attendent leur tour.
    """

    OPACITE = 0.62  # du voile posé sur un panneau qui attend
    DUREE_VOILE = 450  # pour qu'il se lève, en millisecondes
    PREMIER_DELAI = 350  # les décors sont dessinés pendant ce temps
    PART_ATTENDUE = 0.7  # part d'une arrivée qui s'est jouée avant la suivante

    def __init__(self, panneaux: list, rayon, parent: QWidget):
        """
        panneaux : dans l'ordre de leur arrivée ;
        rayon : fonction qui donne l'arrondi des coins selon la taille.
        """

        super().__init__(parent)
        self.panneaux = panneaux
        self.rayon = rayon
        self.suite = []  # panneaux qui attendent encore

        self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        self.setStyleSheet("background: transparent;")
        self.hide()

        self._voiles = [Mouvement(self, self.DUREE_VOILE) for _ in panneaux]
        self._timer = QTimer(self)
        self._timer.setSingleShot(True)
        self._timer.timeout.connect(self._suivant)

    def lancer(self) -> None:
        """Estompe les panneaux, puis commence par le premier."""

        self._timer.stop()
        self.suite = list(self.panneaux)
        for panneau, voile in zip(self.panneaux, self._voiles):
            panneau.preparer_arrivee()
            voile.stop()
            voile.valeur = voile.cible = 1.0

        self.setGeometry(self.parentWidget().rect())
        self.raise_()
        self.show()
        self._timer.start(self.PREMIER_DELAI)

    def finir(self) -> None:
        """Fait arriver ensemble tous ceux qui attendent encore."""

        self._timer.stop()
        while self.suite:
            self._accueillir()
        self._timer.start(self.DUREE_VOILE)  # le temps que les voiles se lèvent

    def _accueillir(self) -> int:
        """Éclaire et anime le prochain panneau ; renvoie la durée de son arrivée."""

        panneau = self.suite.pop(0)
        self._voiles[self.panneaux.index(panneau)].aller(0)
        return panneau.jouer_arrivee()

    def _suivant(self) -> None:
        """Accueille un panneau, et prévoit le suivant."""

        if self.suite:
            duree = self._accueillir()
            self._timer.start(max(self.DUREE_VOILE, round(duree * self.PART_ATTENDUE)))
        else:
            self.hide()

    def paintEvent(self, event) -> None:
        """Dessine les voiles, de la couleur de la page."""

        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(self.parentWidget().palette().window())
        for panneau, voile in zip(self.panneaux, self._voiles):
            if voile.valeur > 0:
                rayon = self.rayon(panneau.size())
                painter.setOpacity(self.OPACITE * voile.valeur)
                painter.drawRoundedRect(
                    QRectF(panneau.geometry()).adjusted(2, 2, -2, -2), rayon, rayon
                )


# 2 -- Onglet du tableau de bord -----------------------------------------------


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

        self.arrivee = ArriveeDesPanneaux(
            panneaux=[
                self.n_voyages_histo,
                self.n_jours_voyages,
                self.compteur_pays,
                self.souvenir_du_jour,
            ],
            rayon=self.souvenir_du_jour.rayon_des_coins,
            parent=self,
        )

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
        """Rejoue l'arrivée des quatre panneaux, l'un après l'autre."""

        # Une page cachée n'a rien à montrer : elle sera relancée à son ouverture
        if self.isVisible():
            self.arrivee.lancer()

    def mousePressEvent(self, event):
        """Un clic fait arriver tout de suite les panneaux qui attendent."""

        self.arrivee.finir()
        super().mousePressEvent(event)

    def hideEvent(self, event):
        """Ne laisse aucun panneau en attente quand on quitte la page."""

        self.arrivee.finir()
        self.arrivee.hide()
        super().hideEvent(event)

    def resizeEvent(self, event):
        """Le voile couvre toujours toute la page."""

        self.arrivee.setGeometry(self.rect())
        super().resizeEvent(event)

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
