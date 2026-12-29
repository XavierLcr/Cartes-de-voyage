################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_1_Onglets/onglet_4/onglet_4_1                                #
# Onglet 4.1.X – Pays visités par continent : le centre de contrôle            #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


if __name__ == "__main__":
    import sys, os

    sys.path.append(os.getcwd())

from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import QColor, QPainter, QPen, QPixmap
from PyQt6.QtWidgets import QVBoxLayout, QWidget

from _0_Utilitaires._0_07_fonctions_voyages import table_pays_visites
from _0_Utilitaires._0_1_fonctions_utiles_gen import ouvrir_fichier
from _0_Utilitaires._0_3_fonctions_utiles_pyqt6 import _QColor_avec_alpha
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_1.onglet_4_1_1_theme import (
    CYAN,
    LISSAGE,
    LUMIERES,
    VITRE,
)
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_1.onglet_4_1_2_geographie import (
    ReseauPays,
)
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_1.onglet_4_1_5_ecran import EcranMonde
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_1.onglet_4_1_6_cadrans import (
    PupitreContinents,
)
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_3.onglet_4_3_8_dessin import (
    degrade_vertical,
    dessiner_rivet,
)
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_4.onglet_4_4_10_outils import (
    degrade_horizontal,
)


# 1 -- Onglet ------------------------------------------------------------------


class OngletHemicycle(QWidget):
    """Grand écran montrant les pays visités, et pupitre des continents."""

    def __init__(self, constantes, fonction_traduction, drapeaux=None, parent=None):
        super().__init__(parent=parent)

        # Récupération des paramètres
        self.fonction_traduction = fonction_traduction
        self.regions_monde = constantes.liste_regions_monde
        self.traductions_pays = constantes.pays_differentes_langues
        self.liste_pays = set(constantes.hierarchie_par_pays)
        self.langue = "français"

        # Pays du graphe et leur continent
        table = self._creer_table({})
        reseau = ReseauPays(
            graphe_pays=constantes.graphe_pays,
            continents=dict(zip(table["pays"], table["continent"], strict=True)),
        )

        # Contours légers, créés par 2_1_5_contours_continents.py
        self.ecran = EcranMonde(
            contours=ouvrir_fichier(
                direction_fichier=constantes.direction_donnees_application,
                nom_fichier="contours_continents.pkl",
                defaut={},
                afficher_erreur="Contours des continents introuvables.",
            ),
            reseau=reseau,
        )
        self.ecran.set_drapeaux(drapeaux or {})
        self.pupitre = PupitreContinents()

        # Le pupitre commande l'écran, qui l'informe en retour
        self.pupitre.continent_choisi.connect(self.ecran.viser_continent)
        self.pupitre.continent_survole.connect(self.ecran.souligner_continent)
        self.ecran.continent_choisi.connect(self.pupitre.selectionner)
        self.ecran.allumage_avance.connect(self.pupitre.set_avancement)

        # Mise en page
        self._disposition = QVBoxLayout(self)
        self._disposition.setContentsMargins(14, 14, 14, 8)
        self._disposition.setSpacing(12)
        self._disposition.addWidget(self.ecran, stretch=1)
        self._disposition.addWidget(self.pupitre)

        self._boitier = QPixmap()
        self.set_pays_visites({})

    # 1.1 -- Données -----------------------------------------------------------

    def _creer_table(self, pays_visites: dict):
        """Table des pays, de leur continent et de leur visite."""

        table = table_pays_visites(
            dict_granu=pays_visites, continents=self.regions_monde, palette={}
        )
        return table[table["pays"].isin(self.liste_pays)]

    def set_pays_visites(self, pays_visites: dict):
        """Actualise les pays allumés et les cadrans."""

        table = self._creer_table(pays_visites)
        self.ecran.set_visites(set(table.loc[table["visite"], "pays"]))

        self._bilan = table.groupby("continent")["visite"].agg(["sum", "count"])
        for continent, visites, total in self._bilan.itertuples():
            self.pupitre.cadrans[continent].set_valeurs(int(visites), int(total))
        self._actualiser_textes()

    def _traduire_lieu(self, lieu: str) -> str:
        return self.traductions_pays.get(lieu, {}).get(self.langue, lieu)

    def _actualiser_textes(self):
        """Traduit les noms des continents et leurs infobulles."""

        self.pupitre.set_noms(
            {continent: self._traduire_lieu(continent) for continent in LUMIERES}
        )
        for continent, visites, total in self._bilan.itertuples():
            nom = self._traduire_lieu(continent)
            cadran = self.pupitre.cadrans[continent]
            cadran.setToolTip(
                f"{round(100 * visites / total)} % "
                + self.fonction_traduction("4_6_4_pays_visites")
            )
            cadran.setAccessibleName(f"{nom} : {visites} / {total}")

    def set_langue(self, langue):
        self.langue = langue
        self.ecran.set_noms(
            {pays: self._traduire_lieu(pays) for pays in self.ecran.reseau.pays}
        )
        self._actualiser_textes()

    def set_style(self, style, teinte, nuances):
        """Le centre de contrôle garde ses couleurs dans tous les thèmes."""

    def reinitialiser_vue(self):
        """Rétablit la vue du monde entier."""

        self.ecran.reinitialiser_vue()

    def initialiser_onglet(self, **kwargs):
        pass

    # 1.2 -- Boîtier -----------------------------------------------------------

    def resizeEvent(self, event):
        self._boitier = QPixmap()
        self.pupitre.setFixedHeight(round(max(76, min(118, self.height() * 0.205))))
        super().resizeEvent(event)

    def paintEvent(self, event):
        ratio = self.devicePixelRatioF()
        if self._boitier.isNull() or self._boitier.devicePixelRatio() != ratio:
            self._boitier = QPixmap(self.size() * ratio)
            self._boitier.setDevicePixelRatio(ratio)
            self._boitier.fill(Qt.GlobalColor.transparent)
            painter = QPainter(self._boitier)
            painter.setRenderHints(LISSAGE)
            self._dessiner_boitier(painter)
            painter.end()

        QPainter(self).drawPixmap(0, 0, self._boitier)

    def _dessiner_boitier(self, painter: QPainter) -> None:
        """Dessine le meuble de métal sombre qui porte l'écran et les cadrans."""

        cadre = QRectF(self.rect()).adjusted(1, 1, -1, -1)
        ecran = QRectF(self.ecran.geometry())

        # Meuble
        painter.setPen(QPen(QColor("#151A27"), 1.2))
        painter.setBrush(
            degrade_vertical(
                cadre,
                (0.0, "#4A556E"),
                (0.05, "#333C51"),
                (0.75, "#262D3F"),
                (0.8, "#2C3448"),
                (1.0, "#171C2A"),
            )
        )
        painter.drawRoundedRect(cadre, 13, 13)
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.setPen(QPen(QColor(255, 255, 255, 46), 1.0))
        painter.drawRoundedRect(cadre.adjusted(1.4, 1.4, -1.4, -1.4), 12, 12)

        # Joint noir de l'écran
        painter.setPen(QPen(QColor(255, 255, 255, 40), 1.0))
        painter.setBrush(QColor(VITRE))
        painter.drawRoundedRect(ecran.adjusted(-5, -5, 5, 5), 12, 12)

        # Pli du meuble et sa rampe lumineuse
        pli = ecran.bottom() + 9.5
        for epaisseur, alpha in ((7.0, 26), (3.6, 60), (1.4, 215)):
            rampe = QRectF(
                cadre.left() + 20, pli - epaisseur / 2, cadre.width() - 40, epaisseur
            )
            pleine, nulle = (
                _QColor_avec_alpha(QColor(CYAN), valeur) for valeur in (alpha, 0)
            )
            painter.fillRect(
                rampe,
                degrade_horizontal(
                    rampe, (0.0, nulle), (0.12, pleine), (0.88, pleine), (1.0, nulle)
                ),
            )

        # Vis
        for x in (cadre.left() + 9, cadre.right() - 9):
            for y in (cadre.top() + 9, cadre.bottom() - 9):
                dessiner_rivet(painter, QPointF(x, y), 2.6, fente=True)


# 2 -- Démonstration -----------------------------------------------------------


# À lancer depuis la racine du projet : la carte s'allume puis visite seule
# chaque continent avant de revenir au monde entier.
if __name__ == "__main__":

    from PyQt6.QtCore import QTimer
    from PyQt6.QtWidgets import QApplication

    import constantes

    application = QApplication([])

    onglet = OngletHemicycle(
        constantes=constantes,
        fonction_traduction=lambda clef, **_: constantes.phrases_interface[clef],
    )
    onglet.set_langue("français")
    # Un pays sur quatre, pour voir toutes les lumières
    onglet.set_pays_visites(
        {"granu_1": dict.fromkeys(onglet.ecran.reseau.pays[::4], ["Région"])}
    )
    onglet.resize(1000, 620)
    onglet.show()

    for rang, cadran in enumerate(onglet.pupitre.cadrans.values()):
        QTimer.singleShot(3000 + 2500 * rang, cadran.click)
    QTimer.singleShot(3000 + 2500 * len(LUMIERES), onglet.reinitialiser_vue)

    application.exec()
