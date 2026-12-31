################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_1_Onglets/onglet_4/onglet_4_5                                #
# Onglet 4.5.9 – Scène animée des voyages dans le ciel                         #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from __future__ import annotations

import html
import math
import time
from collections.abc import Callable
from datetime import date

from PyQt6.QtCore import QPointF, QRectF, QSize, QSizeF, Qt, QTimer
from PyQt6.QtGui import QColor, QFont, QPainter, QPen, QPixmap
from PyQt6.QtWidgets import QSizePolicy, QToolTip, QWidget

from _0_Utilitaires._0_15_dates import date_en_lettres, nom_du_mois
from _0_Utilitaires._0_19_lieux_de_vie import garder_voyages
from _0_Utilitaires._0_2_fonctions_graphiques import COULEURS_CONTINENTS
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_5.onglet_4_5_1_calculs import (
    Sejour,
    Voyage,
    garder_periode,
    lire_sejours,
    lire_voyages,
)
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_5.onglet_4_5_2_cadre import (
    Cadre,
    Images,
)
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_5.onglet_4_5_3_ciel import (
    CielVivant,
    dessiner_ciel,
    dessiner_etages,
)
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_5.onglet_4_5_6_sol import (
    Sol,
    melanger_panneaux,
)
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_5.onglet_4_5_7_engins import (
    aspect_du_voyage,
)
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_5.onglet_4_5_8_flotte import (
    Flotte,
    adoucir,
)
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_6.onglet_4_6_1.onglet_4_6_1_1_theme import (
    CompteurTheme,
)

# Continent dont la couleur sert aux pays inconnus
CONTINENT_INCONNU = "Antarctica"

DERNIER_JOUR = date(9998, 12, 31)


# 1 -- Scène -------------------------------------------------------------------


class CielDesVoyages(QWidget):
    """
    Voyages d'une période, dans le ciel au-dessus des lieux où l'on a vécu.

    - L'engin dépend de la durée : ballon, cerf-volant ou montgolfière.
    - Sa hauteur suit la distance, et sa couleur le continent.
    - Au sol, chaque lieu de vie a ses champs et sa maison. Une haie et un panneau
      marquent les déménagements, au-dessus d'une poutre où sont gravés les mois.
    """

    # Entre deux images, en millisecondes. Dans un ciel très rempli, ou sur un petit
    # ordinateur, on attend au moins 2,5 fois le temps que prend une image.
    INTERVALLE_ANIMATION_MS = 40
    INTERVALLE_MAX_MS = 80
    INTERVALLE_CHANGEMENT_MS = 20
    REPOS = 2.5

    # Durée d'un changement de période, en secondes
    DUREE_S = 1.7

    # Les couleurs suivent l'heure : elles sont recalculées toutes les minutes
    INTERVALLE_COULEURS_S = 60

    # Pendant un redimensionnement, la scène est étirée ; elle n'est refaite qu'une
    # fois la fenêtre immobile
    ATTENTE_TAILLE_MS = 140

    def __init__(
        self,
        fct_traduction,
        continents: dict[str, str],
        parent: QWidget | None = None,
    ) -> None:
        """continents : continent de chaque pays."""

        super().__init__(parent)
        self.fct_traduction = fct_traduction
        self._continents = continents

        # Données et période affichée, de son premier à son dernier jour
        self._voyages: list[Voyage] = []
        self._est_vide = True
        self._debut = self._fin = date.today()

        # Changement en cours : période de départ, panneaux avant et après, avancement
        self._depart = self._bornes()
        self._panneaux = {}, {}
        self._part = 1.0

        # Change à chaque fois que le sol doit être redessiné
        self._version = 0

        self._images = Images(CompteurTheme()._PALETTE)
        self._couches: dict[str, tuple[tuple, QPixmap]] = {}
        self._ciel = CielVivant()
        self._sol = Sol()
        self._flotte = Flotte()
        self._taille = QSizeF(self.size())

        self.setMouseTracking(True)
        self.setMinimumSize(320, 220)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)

        # Animations
        self._timer = QTimer(self)
        self._timer.setInterval(self.INTERVALLE_ANIMATION_MS)
        self._timer.timeout.connect(self._animer)
        self._instant = self._instant_couleurs = time.monotonic()
        self._duree_image = 0.0

        self._timer_taille = QTimer(self)
        self._timer_taille.setSingleShot(True)
        self._timer_taille.setInterval(self.ATTENTE_TAILLE_MS)
        self._timer_taille.timeout.connect(self._ajuster_taille)

        self.set_langue()

    # 1.1 -- Données et réglages -----------------------------------------------

    def set_voyages(self, voyages: dict) -> None:
        """Change les voyages et les lieux de vie."""

        self._preparer_changement()
        self._voyages = lire_voyages(voyages)
        self._est_vide = not garder_voyages(voyages)
        self._sol.set_sejours(lire_sejours(voyages))
        self._flotte.set_voyages(
            self._voyages,
            {
                v.clef: aspect_du_voyage(
                    v,
                    COULEURS_CONTINENTS[
                        self._continents.get(v.pays, CONTINENT_INCONNU)
                    ],
                )
                for v in self._voyages
            },
        )
        self._changer()

    def set_periode(self, debut: date, fin: date) -> None:
        """Change la période, dont les deux dates peuvent être inversées."""

        # Le lendemain du dernier jour, et l'année suivante, doivent aussi exister
        debut, fin = (min(jour, DERNIER_JOUR) for jour in sorted((debut, fin)))
        if (debut, fin) == (self._debut, self._fin):
            return
        self._preparer_changement()
        self._debut, self._fin = debut, fin
        self._changer()

    def set_langue(self, langue: str = "français", nom_natif: str = "") -> None:
        """langue : nom français de la langue ; nom_natif : son propre nom."""

        self._mois = {
            (mois, abrege): nom_du_mois(mois, langue, nom_natif, abrege)
            for mois in range(1, 13)
            for abrege in (False, True)
        }
        self._ecrire_date = lambda jour: date_en_lettres(jour, langue, nom_natif)
        self._texte_jours = self.fct_traduction("4_6_4_jours_voyages")
        self._texte_vide = self.fct_traduction("4_6_5_aucun_continent")
        self._version += 1
        self.update()

    def sizeHint(self) -> QSize:
        return QSize(694, 427)

    # 1.2 -- Changement de période ---------------------------------------------

    def _bornes(self) -> tuple[float, float]:
        """Premier jour de la période, et lendemain du dernier."""

        return self._debut.toordinal(), self._fin.toordinal() + 1

    def _cadre(self, debut: float, fin: float) -> Cadre:
        rect = QRectF(0, 0, self._taille.width(), self._taille.height())
        return Cadre(rect.adjusted(1, 1, -1, -1), debut, fin)

    def _cadre_actuel(self) -> Cadre:
        """Cadre affiché, entre deux périodes pendant un changement."""

        arrivee = self._bornes()
        if self._part >= 1 or self._depart == arrivee:
            return self._cadre(*arrivee)

        # La durée affichée est multipliée à vitesse constante : le mouvement reste
        # régulier entre un mois et vingt ans
        part = adoucir(self._part)
        avant, apres = (fin - debut for debut, fin in (self._depart, arrivee))
        if abs(apres / avant - 1) > 0.02:
            part = (avant * (apres / avant) ** part - avant) / (apres - avant)
        return self._cadre(*(a + (b - a) * part for a, b in zip(self._depart, arrivee)))

    def _panneaux_actuels(self, cadre: Cadre) -> dict:
        """Panneaux affichés pendant un changement."""

        return melanger_panneaux(
            *self._panneaux, self._sol.panneaux(cadre), adoucir(self._part)
        )

    def _preparer_changement(self) -> None:
        """Retient ce qui est affiché, avant de changer la période ou les données."""

        cadre = self._cadre_actuel()
        panneaux = (
            self._panneaux_actuels(cadre) if self._part < 1 else self._panneaux[1]
        )
        self._depart = (cadre.debut, cadre.fin)
        self._panneaux = panneaux, panneaux

    def _changer(self) -> None:
        """Lance le changement, ou le garde pour l'ouverture de la page."""

        QToolTip.hideText()
        self._version += 1
        if not self.isVisible():
            return

        cadre = self._cadre(*self._bornes())
        self._flotte.viser(
            cadre, garder_periode(self._voyages, self._debut, self._fin), self._part
        )
        self._panneaux = self._panneaux[0], self._sol.panneaux(cadre)
        self._part = 0.0
        self._timer.setInterval(self.INTERVALLE_CHANGEMENT_MS)
        self.update()

    def _placer(self) -> None:
        """Place tout pour la taille de la page, sans changement de période."""

        cadre = self._cadre(*self._bornes())
        self._flotte.viser(
            cadre, garder_periode(self._voyages, self._debut, self._fin), 1.0
        )
        self._flotte.terminer()
        self._depart = self._bornes()
        self._panneaux = (self._sol.panneaux(cadre),) * 2
        self._part = 1.0
        self._version += 1

    def _ajuster_taille(self) -> None:
        """Refait la scène à la nouvelle taille de la page."""

        self._taille = QSizeF(self.size())
        self._placer()
        self.update()

    # 1.3 -- Animation continue ------------------------------------------------

    def showEvent(self, event) -> None:
        """À l'ouverture de la page, les engins s'élèvent depuis le sol."""

        super().showEvent(event)
        self._images.set_palette(CompteurTheme()._PALETTE)
        self._taille = QSizeF(self.size())
        self._placer()
        self._flotte.decoller()
        self._part = 0.0
        self._instant = self._instant_couleurs = time.monotonic()
        self._timer.start(self.INTERVALLE_CHANGEMENT_MS)

    def hideEvent(self, event) -> None:
        self._timer.stop()
        self._couches.clear()
        super().hideEvent(event)

    def resizeEvent(self, event) -> None:
        if self.isVisible():
            self._timer_taille.start()
        super().resizeEvent(event)

    def _animer(self) -> None:
        """Fait avancer la scène du temps réellement écoulé."""

        maintenant = time.monotonic()
        delta_s = min(0.1, maintenant - self._instant)
        self._instant = maintenant

        if maintenant - self._instant_couleurs > self.INTERVALLE_COULEURS_S:
            self._instant_couleurs = maintenant
            self._images.oublier_inutiles("engin")
            self._images.set_palette(CompteurTheme()._PALETTE)

        if self._part < 1:
            self._part = min(1.0, self._part + min(0.05, delta_s) / self.DUREE_S)
            if self._part >= 1:
                self._flotte.terminer()
        else:
            attente = round(self.REPOS * 1000 * self._duree_image)
            attente = max(self.INTERVALLE_ANIMATION_MS, attente)
            self._timer.setInterval(min(self.INTERVALLE_MAX_MS, attente))

        self._ciel.avancer(delta_s, self._images.palette["nuit"])
        self._flotte.avancer(delta_s)
        self.update()

    # 1.4 -- Souris ------------------------------------------------------------

    def mouseMoveEvent(self, event) -> None:
        """Décrit le voyage ou le lieu de vie sous la souris."""

        cadre, texte = self._cadre_actuel(), ""
        if self._part >= 1:
            voyage = self._flotte.survoler(cadre, event.position())
            sejour = None if voyage else self._sol.sejour_sous(cadre, event.position())
            texte = (
                self._decrire_voyage(voyage)
                if voyage
                else self._decrire_sejour(sejour) if sejour else ""
            )
        if texte:
            QToolTip.showText(event.globalPosition().toPoint(), texte, self)
        else:
            QToolTip.hideText()

    def leaveEvent(self, event) -> None:
        self._flotte.survole = None
        QToolTip.hideText()
        super().leaveEvent(event)

    def _decrire_voyage(self, voyage: Voyage) -> str:
        """Nom, dates, durée et distance d'un voyage."""

        lignes = [f"<b>{html.escape(voyage.nom)}</b>", self._ecrire_date(voyage.debut)]
        if voyage.en_cours:
            lignes[-1] += " → …"
        elif voyage.fin != voyage.debut:
            lignes[-1] += f" → {self._ecrire_date(voyage.fin)}"
        lignes.append(f"{html.escape(self._texte_jours)} : {voyage.jours}")
        if voyage.distance is not None:
            distance = f"{voyage.distance:,.0f} km".replace(",", "\u202f")
            if voyage.depart:
                distance = f"{html.escape(voyage.depart)} → {distance}"
            lignes.append(distance)
        return "<p style='white-space:pre'>" + "<br>".join(lignes) + "</p>"

    def _decrire_sejour(self, sejour: Sejour) -> str:
        """Nom d'un lieu de vie, et dates où l'on y a vécu."""

        debut = self._ecrire_date(sejour.debut) if sejour.debut else "…"
        fin = self._ecrire_date(sejour.fin) if sejour.fin else "…"
        return (
            f"<p style='white-space:pre'><b>{html.escape(sejour.nom)}</b>"
            f"<br>{debut} → {fin}</p>"
        )

    # 1.5 -- Rendu -------------------------------------------------------------

    def _couche(
        self,
        painter: QPainter,
        nom: str,
        contenu: tuple,
        zone: QRectF,
        ratio: float,
        dessin: Callable[[QPainter], None],
    ) -> None:
        """
        Pose une partie immobile de la scène, gardée en image.

        contenu : ce dont elle dépend, en plus de la lumière et de la taille.
        """

        # L'image commence et finit sur un pixel entier de l'écran
        haut, bas = math.floor(zone.top() * ratio), math.ceil(zone.bottom() * ratio)
        clef = (contenu, self._images.heure, zone.width(), haut, bas, ratio)
        ancienne, image = self._couches.get(nom, (None, None))
        if clef != ancienne:
            image = QPixmap(math.ceil(zone.right() * ratio), max(1, bas - haut))
            image.setDevicePixelRatio(ratio)
            image.fill(Qt.GlobalColor.transparent)
            crayon = QPainter(image)
            crayon.setRenderHint(QPainter.RenderHint.Antialiasing)
            crayon.translate(0, -haut / ratio)
            self._images.commencer()
            dessin(crayon)
            crayon.end()
            # Une couche qui contient une ancienne lumière sera bientôt refaite
            self._couches[nom] = (None if self._images.en_retard else clef, image)
        painter.drawPixmap(QPointF(0, haut / ratio), image)

    def paintEvent(self, event) -> None:
        depart = time.perf_counter()
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        ratio = self.devicePixelRatioF()
        if self._taille != QSizeF(self.size()) and not self._taille.isEmpty():
            painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
            painter.scale(
                self.width() / self._taille.width(),
                self.height() / self._taille.height(),
            )

        cadre, images, flotte = self._cadre_actuel(), self._images, self._flotte
        rect, en_mouvement = cadre.rect, self._part < 1
        images.commencer()

        self._couche(
            painter, "ciel", (), rect, ratio, lambda p: dessiner_ciel(p, cadre, images)
        )
        painter.setClipRect(rect)
        self._ciel.dessiner_nuages(painter, cadre, images, ratio)
        self._couche(
            painter,
            "etages",
            (),
            QRectF(rect.left(), rect.top(), rect.width(), cadre.y_horizon - rect.top()),
            ratio,
            lambda p: dessiner_etages(p, cadre, images.palette["nuit"]),
        )
        self._ciel.dessiner_oiseaux(painter, cadre, images)
        if self._est_vide:
            self._ecrire_vide(painter, cadre)

        # -- Sol, gardé en image quand la période ne change pas ----------------
        panneaux = self._panneaux_actuels(cadre) if en_mouvement else self._panneaux[1]

        def sol(p: QPainter) -> None:
            self._sol.dessiner(p, cadre, images, ratio, self._nom_mois, panneaux)
            flotte.dessiner_reperes(p, cadre, images, self._part)

        def bois(p: QPainter) -> None:
            self._sol.dessiner_panneaux(p, cadre, images, panneaux)

        if en_mouvement:
            sol(painter)
        else:
            contenu = (self._version,)
            zone = rect.adjusted(0, 0, 0, 0)
            zone.setTop(cadre.y_horizon - 60 * cadre.u)
            self._couche(painter, "sol", contenu, zone, ratio, sol)

        # Les panneaux restent devant les engins, pour que leur nom se lise toujours
        flotte.dessiner_fils(painter, cadre, images, self._part)
        flotte.dessiner(painter, cadre, images, ratio, self._part)
        if en_mouvement:
            bois(painter)
        else:
            self._couche(painter, "bois", contenu, zone, ratio, bois)

        # Liseré clair, comme autour des cartes du tableau de bord
        painter.setClipping(False)
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.setPen(QPen(QColor(255, 255, 255, 70), 1.6))
        painter.drawPath(cadre.contour)
        painter.end()
        duree = time.perf_counter() - depart
        self._duree_image += 0.2 * (duree - self._duree_image)

    def _nom_mois(self, mois: int, abrege: bool) -> str:
        return self._mois[mois, abrege]

    def _ecrire_vide(self, painter: QPainter, cadre: Cadre) -> None:
        """Écrit dans le ciel qu'il n'y a pas encore de voyage."""

        fonte = QFont("Palatino Linotype")
        fonte.setPixelSize(round(18 * cadre.u))
        fonte.setItalic(True)
        painter.setFont(fonte)
        nuit = self._images.palette["nuit"] > 0.5
        painter.setPen(QColor("#E6ECFF" if nuit else "#1C3A6B"))
        zone = QRectF(cadre.gauche, cadre.y_altitude(0.62), 0, 0)
        zone.setRight(cadre.droite)
        zone.setBottom(cadre.y_altitude(0.30))
        painter.drawText(
            zone,
            int(Qt.AlignmentFlag.AlignCenter | Qt.TextFlag.TextWordWrap),
            self._texte_vide,
        )


# 2 -- Période par défaut ------------------------------------------------------


def il_y_a_un_an(jour: date) -> date:
    """Même jour, un an plus tôt."""

    try:
        return jour.replace(year=jour.year - 1)
    except ValueError:  # 29 février
        return jour.replace(year=jour.year - 1, day=28)
