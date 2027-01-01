################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_1_Onglets/onglet_4/onglet_4_5                                #
# Onglet 4.5 – Calendrier des visites                                          #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from __future__ import annotations

from datetime import date

from PyQt6.QtCore import QPointF, QRectF, QSize, Qt
from PyQt6.QtGui import QFont, QFontMetricsF, QPainter
from PyQt6.QtWidgets import QHBoxLayout, QSizePolicy, QVBoxLayout, QWidget

from _0_Utilitaires._0_07_voyages import table_pays_visites
from _0_Utilitaires._0_10_selecteur_date import SelecteurDate
from _0_Utilitaires._0_20_textes import TexteAjuste
from _4_Interface._4_1_Onglets.onglet_2.onglet_2_02_bloc import Bloc
from _4_Interface._4_1_Onglets.onglet_2.onglet_2_01_dessin import couleurs_onglet
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_5.onglet_4_5_1_calculs import (
    BALLON,
    CERF_VOLANT,
    JOURS_BALLON,
    JOURS_CERF_VOLANT,
    MONTGOLFIERE,
)
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_5.onglet_4_5_9_scene import (
    CielDesVoyages,
    il_y_a_un_an,
)
from _4_Interface._4_3_Dessins._4_3_1_Icones._4_3_1_24_calendrier import (
    _dessiner_icone_calendrier,
)
from _4_Interface._4_3_Dessins._4_3_1_Icones._4_3_1_39_jour_et_nuit import (
    _dessiner_icone_jour_et_nuit,
)
from _4_Interface._4_3_Dessins._4_3_4_Transports._4_3_4_6_montgolfiere import (
    Montgolfiere,
)
from _4_Interface._4_3_Dessins._4_3_4_Transports._4_3_4_8_cerf_volant import (
    dessiner_cerf_volant,
)
from _4_Interface._4_3_Dessins._4_3_4_Transports._4_3_4_9_ballon import dessiner_ballon


# 1 -- Légende -----------------------------------------------------------------


class Legende(QWidget):
    """Engins de la scène, et nombre de jours des voyages qu'ils représentent."""

    ENGINS = (
        (BALLON, f"{JOURS_BALLON}"),
        (CERF_VOLANT, f"{JOURS_BALLON + 1} – {JOURS_CERF_VOLANT}"),
        (MONTGOLFIERE, f"{JOURS_CERF_VOLANT + 1} +"),
    )

    LARGEUR_ENGIN = 21
    ECART_NOMBRE = 4
    ECART = 11

    def __init__(self, couleurs: dict, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.couleurs = couleurs
        self.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Expanding)
        self.setFixedWidth(round(self._largeur()))

    def _fonte(self) -> QFont:
        """Police des nombres de la légende."""
        fonte = QFont(self.font())
        fonte.setPixelSize(13)
        fonte.setBold(True)
        return fonte

    def _largeur(self) -> float:
        """Largeur totale de la légende."""
        mesure = QFontMetricsF(self._fonte())
        largeur = sum(
            self.LARGEUR_ENGIN + self.ECART_NOMBRE + mesure.horizontalAdvance(nombre)
            for _, nombre in self.ENGINS
        )
        return largeur + self.ECART * (len(self.ENGINS) - 1) + 4

    def sizeHint(self) -> QSize:
        return QSize(self.width(), 28)

    def set_couleurs(self, couleurs: dict) -> None:
        """Applique les couleurs renvoyées par ``couleurs_onglet``."""

        self.couleurs = couleurs
        self.update()

    def paintEvent(self, event) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        fonte, y = self._fonte(), self.height() / 2
        mesure = QFontMetricsF(fonte)
        accent, secondaire = self.couleurs["accent"], self.couleurs["secondaire"]

        x = 1.0
        for engin, nombre in self.ENGINS:
            centre = QPointF(x + self.LARGEUR_ENGIN / 2, y)
            if engin == BALLON:
                dessiner_ballon(painter, centre, 22, accent)
            elif engin == CERF_VOLANT:
                centre -= QPointF(0, 3)
                dessiner_cerf_volant(painter, centre, 24, accent, secondaire, 0)
            else:
                Montgolfiere(
                    taille=25,
                    epaisseur_contour=0.7,
                    epaisseur_cordes=0.6,
                    couleur_ballon=accent,
                    couleur_ballon_secondaire=secondaire,
                    couleur_ballon_centre="#FFF3D6",
                    afficher_tressage=False,
                ).dessiner(painter, centre - QPointF(0, 12.8), phase_flamme=0)
            x += self.LARGEUR_ENGIN + self.ECART_NOMBRE

            largeur = mesure.horizontalAdvance(nombre)
            painter.setFont(fonte)
            painter.setPen(self.couleurs["texte"])
            painter.drawText(
                QRectF(x, 0, largeur + 2, self.height()),
                int(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter),
                nombre,
            )
            x += largeur + self.ECART
        painter.end()


# 2 -- Page --------------------------------------------------------------------


class CalendrierVisite(QWidget):
    """Voyages d'une période, dans le ciel, et choix de cette période."""

    # Place du nom de chaque date, au moins et au plus
    LARGEURS_NOM = (48, 130)

    def __init__(
        self, constantes, fct_traduction, parent: QWidget | None = None
    ) -> None:
        super().__init__(parent)
        self.fct_traduction = fct_traduction
        self.langues = constantes.dict_langues_dispo
        couleurs = couleurs_onglet(style=1)

        # -- Période : depuis un an, au départ ---------------------------------
        aujourdhui = date.today()
        self.debut_voyage_label = TexteAjuste()
        self.debut_voyage = SelecteurDate(
            parent=self, date=il_y_a_un_an(aujourdhui).isoformat()
        )
        self.fin_voyage_label = TexteAjuste()
        self.fin_voyage = SelecteurDate(parent=self, date=aujourdhui.isoformat())

        self.bloc_dates = Bloc(couleurs, icone=_dessiner_icone_calendrier)
        self.bloc_dates.ajouter(self.debut_voyage_label, stretch=100)
        self.bloc_dates.ajouter(self.debut_voyage)
        self.bloc_dates.ligne.addSpacing(6)
        self.bloc_dates.ajouter(self.fin_voyage_label, stretch=100)
        self.bloc_dates.ajouter(self.fin_voyage)
        self.bloc_dates.ligne.addStretch(1)

        # -- Légende -----------------------------------------------------------
        self.legende = Legende(couleurs)
        self.bloc_legende = Bloc(couleurs, icone=_dessiner_icone_jour_et_nuit)
        self.bloc_legende.ajouter(self.legende)

        # -- Scène -------------------------------------------------------------
        table = table_pays_visites(
            dict_granu={}, continents=constantes.liste_regions_monde, palette={}
        )
        self.scene = CielDesVoyages(
            fct_traduction=fct_traduction,
            continents=dict(zip(table["pays"], table["continent"])),
        )

        # -- Disposition -------------------------------------------------------
        ligne = QHBoxLayout()
        ligne.setSpacing(8)
        ligne.addWidget(self.bloc_dates, stretch=1)
        ligne.addWidget(self.bloc_legende)
        disposition = QVBoxLayout(self)
        disposition.setSpacing(8)
        disposition.addLayout(ligne)
        disposition.addWidget(self.scene, stretch=1)

        self.debut_voyage.dateChanged.connect(self.changer_periode)
        self.fin_voyage.dateChanged.connect(self.changer_periode)
        self.changer_periode()

    def changer_periode(self) -> None:
        """Montre les voyages entre les deux dates choisies."""

        self.scene.set_periode(
            self.debut_voyage.date().toPyDate(), self.fin_voyage.date().toPyDate()
        )

    def set_langue(self, langue: str) -> None:
        """Traduit les textes de la page."""

        for texte, clef in (
            (self.debut_voyage_label, "general_voyage_debut"),
            (self.fin_voyage_label, "general_voyage_fin"),
        ):
            texte.setText(self.fct_traduction(clef))
            # Dans une petite fenêtre, il passe à la ligne au lieu de l'élargir
            mini, maxi = self.LARGEURS_NOM
            texte.serrer(maxi)
            texte.setMinimumWidth(min(mini, texte.maximumWidth()))
            texte.setSizePolicy(
                QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding
            )
        self.bloc_legende.setToolTip(self.fct_traduction("4_6_4_jours_voyages"))
        self.scene.set_langue(langue, self.langues.get(langue, ""))

    def set_voyages(self, voyages: dict) -> None:
        """Change les voyages et les lieux de vie."""

        self.scene.set_voyages(voyages)

    def set_style(self, style: int, teinte, nuances, sombre: bool = False) -> None:
        """
        Applique les couleurs de l'application aux réglages.

        La scène n'en dépend pas : elle suit l'heure qu'il est.
        """

        couleurs = couleurs_onglet(
            style=style, teinte=teinte, nuances=nuances, sombre=sombre
        )
        for bloc in (self.bloc_dates, self.bloc_legende):
            bloc.set_couleurs(couleurs)
        self.legende.set_couleurs(couleurs)
