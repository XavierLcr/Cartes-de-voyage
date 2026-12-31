################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_1_Onglets/onglet_4/onglet_4_6/onglet_4_6_4                   #
# Onglet 4.6.4.X – Souvenir du jour                                            #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from __future__ import annotations

import math
import time
from collections.abc import Callable
from datetime import date

from PyQt6.QtCore import (
    QEasingCurve,
    QPropertyAnimation,
    QRectF,
    QSize,
    Qt,
    QTimer,
    pyqtProperty,
)
from PyQt6.QtGui import QColor, QPainter, QPainterPath, QPen, QPixmap, QRadialGradient
from PyQt6.QtWidgets import QSizePolicy, QToolTip, QWidget

from _0_Utilitaires._0_15_dates import il_y_a, periode_en_lettres
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_6.onglet_4_6_1.onglet_4_6_1_1_theme import (
    CompteurTheme,
)
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_6.onglet_4_6_3.onglet_4_6_3_1_calculs import (
    saison_du_mois,
)
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_6.onglet_4_6_4.onglet_4_6_4_1_choix import (
    choisir_souvenir,
)
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_6.onglet_4_6_4.onglet_4_6_4_2_scene import (
    LumiereDuSalon,
    Places,
)
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_6.onglet_4_6_4.onglet_4_6_4_3_dehors import (
    Chute,
    Paysage,
)
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_6.onglet_4_6_4.onglet_4_6_4_4_fenetre import (
    Fenetre,
)
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_6.onglet_4_6_4.onglet_4_6_4_5_boule import (
    Boule,
    Flocons,
    dessiner_voile,
    image_du_pays,
)
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_6.onglet_4_6_4.onglet_4_6_4_6_objets import (
    Ardoise,
    dessiner_appareil_photo,
    dessiner_lavande,
    dessiner_tasse,
    dessiner_vapeur,
    ecrire,
)
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_6.onglet_4_6_4.onglet_4_6_4_7_bois import (
    Rebord,
)
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_6.onglet_4_6_4.onglet_4_6_4_8_rideaux import (
    dessiner_rideaux,
)
from _4_Interface._4_3_Dessins._4_3_2_Mer._4_3_2_00_outils import translucide


# 1 -- Classe du souvenir du jour ----------------------------------------------


class SouvenirDuJourWidget(QWidget):
    """
    Un voyage à se rappeler chaque jour, dans une boule à neige.

    - La boule contient la scène du pays, dont le nom est gravé sur le socle.
    - L'ardoise dit quand c'était. Le nom du voyage s'affiche au survol.
    - Sans date, l'ardoise porte directement ce nom.
    - Le paysage, derrière la fenêtre, suit l'heure et la saison.

    La scène est gardée en images ; seuls bougent les flocons de la boule, la vapeur
    du thé et ce qui tombe du ciel, dehors. Un nouveau souvenir arrive derrière un
    tourbillon de neige.
    """

    INTERVALLE_ANIMATION_MS = 40

    # Les couleurs suivent l'heure : elles sont recalculées toutes les minutes
    INTERVALLE_COULEURS_S = 60

    # Pendant un redimensionnement, les images sont étirées ; elles ne sont
    # refaites qu'une fois la fenêtre immobile
    ATTENTE_TAILLE_MS = 140

    # Le tourbillon dure plus longtemps que ne défile un nombre
    FACTEUR_TOURBILLON = 2.4

    # Moments du tourbillon : la neige cache la scène, puis se dissipe. À
    # l'ouverture de la page, elle la cache déjà
    CACHEE, DEGAGEE = 0.36, 0.48

    def __init__(
        self,
        constantes,
        fonction_traduction,
        parent: QWidget | None = None,
        duree_animation: int = 1000,
    ) -> None:
        super().__init__(parent)

        self.fonction_traduction = fonction_traduction
        self.noms_pays = constantes.pays_differentes_langues
        self.noms_langues = constantes.dict_langues_dispo
        self.ecritures = constantes.ecriture_des_dates
        self.langue = "français"

        # Souvenir affiché, et celui qui le remplacera une fois la scène cachée
        self.voyages = {}
        self.jour = date.today()
        self.souvenir = self._suivant = None

        self._flocons = Flocons()
        self._chute = Chute()
        self._temps = 0.0
        self._progression = 1.0
        self._images = {}
        self._retouche_possible = True

        self.setMouseTracking(True)
        self.setMinimumSize(320, 180)
        self.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Preferred)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)

        # Animations
        self._timer = QTimer(self)
        self._timer.setInterval(self.INTERVALLE_ANIMATION_MS)
        self._timer.timeout.connect(self._animer)
        self._instant = self._instant_couleurs = time.monotonic()

        self._timer_taille = QTimer(self)
        self._timer_taille.setSingleShot(True)
        self._timer_taille.setInterval(self.ATTENTE_TAILLE_MS)
        self._timer_taille.timeout.connect(self.update)

        self._duree = max(1, round(duree_animation * self.FACTEUR_TOURBILLON))
        self._anim = QPropertyAnimation(self, b"progression", self)
        self._anim.setEndValue(1.0)

        self._PALETTE = CompteurTheme()._PALETTE
        self.set_langue()

    # 1.1 -- Tourbillon --------------------------------------------------------

    def _get_progression(self) -> float:
        return self._progression

    def _set_progression(self, progression: float) -> None:
        # L'image est rafraîchie par l'animation continue
        self._progression = progression
        if progression >= self.CACHEE:
            self._montrer_suivant()

    progression = pyqtProperty(float, _get_progression, _set_progression)

    def _tourbillonner(self, depart: float) -> None:
        """Secoue la boule ; depart : moment du tourbillon où commencer."""

        self._anim.stop()
        self._flocons.secouer()
        self._anim.setStartValue(depart)
        self._anim.setDuration(max(1, round(self._duree * (1 - depart))))
        self._anim.start()
        self.update()

    def _montrer_suivant(self) -> None:
        """Remplace le souvenir affiché, quand la neige cache la scène."""

        if self._suivant != self.souvenir:
            self.souvenir = self._suivant
            self._ecrire_textes()

    def _voile(self) -> float:
        """Épaisseur de la neige devant la scène, de 0 à 1."""

        p = self._progression
        adoucir = QEasingCurve(QEasingCurve.Type.InOutSine).valueForProgress
        if p < self.CACHEE:
            return adoucir(p / self.CACHEE)
        if p < self.DEGAGEE:
            return 1.0
        return 1 - adoucir((p - self.DEGAGEE) / (1 - self.DEGAGEE))

    # 1.2 -- Données et réglages -----------------------------------------------

    def set_voyages(self, voyages: dict) -> None:
        """Change les voyages, sans les lieux de vie."""

        self.voyages = voyages
        self._choisir()

    def _choisir(self) -> None:
        """Choisit le souvenir du jour ; un tourbillon l'amène si la page est vue."""

        self.jour = date.today()
        suivant = choisir_souvenir(self.voyages, self.jour)
        if suivant == self._suivant:
            self._ecrire_textes()
            return

        self._suivant = suivant
        if self.isVisible():
            self._tourbillonner(0.0)
        else:
            self._montrer_suivant()

    def relancer_animation(self) -> None:
        """Secoue la boule à l'ouverture de la page : la scène se dévoile."""

        self._montrer_suivant()
        self._tourbillonner(self.CACHEE)

    def set_langue(self, langue: str = "français") -> None:
        """langue : nom français de la langue."""

        self.langue = langue
        self._ecrire_textes()

    def _ecrire_textes(self) -> None:
        """Prépare le nom du pays et les trois lignes de l'ardoise."""

        souvenir, entete = self.souvenir, self.fonction_traduction(
            "4_6_5_souvenir_du_jour"
        )
        if souvenir is None:
            aucun = self.fonction_traduction("4_6_5_aucun_continent")
            self.textes = ("", entete, aucun, "")
        else:
            pays = self.noms_pays.get(souvenir.pays, {}).get(self.langue, souvenir.pays)
            titre, detail = souvenir.nom, ""
            if souvenir.debut is not None:
                ecriture = (
                    self.ecritures.get(self.langue, {}),
                    self.langue,
                    self.noms_langues.get(self.langue, ""),
                )
                titre = il_y_a(souvenir.debut, self.jour, *ecriture)
                detail = periode_en_lettres(souvenir.debut, souvenir.fin, *ecriture)
            self.textes = (pays, entete, titre, detail)
        self.update()

    def set_style(self, style: int | None = None, nuances=None, teintes=None) -> None:
        """La scène suit l'heure, et non le thème choisi."""

        self._PALETTE = CompteurTheme()._PALETTE
        self.update()

    def sizeHint(self) -> QSize:
        return QSize(320, 180)

    # 1.3 -- Animation continue ------------------------------------------------

    def showEvent(self, event) -> None:
        super().showEvent(event)
        self._actualiser()
        self._instant = time.monotonic()
        self._timer.start()

    def hideEvent(self, event) -> None:
        self._timer.stop()
        super().hideEvent(event)

    def resizeEvent(self, event) -> None:
        if self._images:
            self._timer_taille.start()
        super().resizeEvent(event)

    def _actualiser(self) -> None:
        """Suit l'heure et, après minuit, change de souvenir."""

        self._instant_couleurs = time.monotonic()
        self._PALETTE = CompteurTheme()._PALETTE
        if self.jour != date.today():
            self._choisir()

    def _animer(self) -> None:
        """Fait avancer la scène du temps réellement écoulé."""

        maintenant = time.monotonic()
        delta_s = min(0.1, maintenant - self._instant)
        self._instant = maintenant
        self._temps += delta_s

        if maintenant - self._instant_couleurs > self.INTERVALLE_COULEURS_S:
            self._actualiser()

        self._flocons.avancer(delta_s)
        self.update()

    # 1.4 -- Souris ------------------------------------------------------------

    def mouseMoveEvent(self, event) -> None:
        """Donne le pays et le nom du voyage sur la boule et sur l'ardoise."""

        places, point = self._places(), event.position()
        ecart = point - places.boule
        sur_boule = math.hypot(ecart.x(), ecart.y()) <= places.rayon
        sur_socle = places.plaque().contains(point)
        if self.souvenir and (sur_boule or sur_socle or places.ardoise.contains(point)):
            QToolTip.showText(
                event.globalPosition().toPoint(),
                "\n".join(filter(None, (self.textes[0], self.souvenir.nom))),
                self,
            )
        else:
            QToolTip.hideText()

    def leaveEvent(self, event) -> None:
        QToolTip.hideText()
        super().leaveEvent(event)

    # 1.5 -- Images gardées ----------------------------------------------------

    def _rect_carte(self) -> QRectF:
        return QRectF(self.rect()).adjusted(2, 2, -2, -2)

    @staticmethod
    def rayon_des_coins(taille: QSize) -> float:
        """Arrondi des coins, le même que sur les cartes voisines."""

        return min(24, min(taille.width(), taille.height()) * 0.18)

    def _places(self) -> Places:
        return Places(self._rect_carte(), self.devicePixelRatioF())

    def _poser_couche(
        self,
        painter: QPainter,
        nom: str,
        contenu: tuple,
        zone: QRectF,
        dessin: Callable,
        eclairee: bool = True,
    ) -> None:
        """
        Pose une partie de la scène, redessinée seulement si elle change.

        contenu : ce dont dépend le dessin, en plus de la lumière et de la taille ;
        eclairee : False si le dessin est le même à toute heure.

        Quand seule la lumière ou la taille change, l'ancienne image fait l'affaire
        un instant : une seule est refaite à chaque fois, et rien ne se fige.
        """

        # La zone commence et finit sur un pixel entier de l'écran
        ratio = self.devicePixelRatioF()
        x0, y0, x1, y1 = (
            arrondi(round(bord * ratio, 3))
            for arrondi, bord in (
                (math.floor, zone.left()),
                (math.floor, zone.top()),
                (math.ceil, zone.right()),
                (math.ceil, zone.bottom()),
            )
        )
        zone = QRectF(x0 / ratio, y0 / ratio, (x1 - x0) / ratio, (y1 - y0) / ratio)

        moments = [round(self._PALETTE[m], 2) for m in LumiereDuSalon.MOMENTS]
        reglages = (x0, y0, x1, y1, ratio, *(moments if eclairee else ()))
        ancien, anciens_reglages, image = self._images.get(nom, (None, None, None))

        a_refaire = contenu != ancien
        if not a_refaire and reglages != anciens_reglages:
            a_refaire = self._retouche_possible and not self._timer_taille.isActive()
            self._retouche_possible = self._retouche_possible and not a_refaire

        if a_refaire:
            image = QPixmap(x1 - x0, y1 - y0)
            image.setDevicePixelRatio(ratio)
            image.fill(Qt.GlobalColor.transparent)
            crayon = QPainter(image)
            crayon.setRenderHint(QPainter.RenderHint.Antialiasing)
            crayon.translate(-zone.topLeft())
            dessin(crayon)
            crayon.end()
            self._images[nom] = (contenu, reglages, image)

        if (image.width(), image.height()) == (x1 - x0, y1 - y0):
            painter.drawPixmap(zone.topLeft(), image)
        else:
            painter.drawPixmap(zone, image, QRectF(image.rect()))

    # 1.6 -- Rendu -------------------------------------------------------------

    def paintEvent(self, event) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        self._retouche_possible = True

        rect, places = self._rect_carte(), self._places()
        lumiere = LumiereDuSalon(self._PALETTE)
        saison, _ = saison_du_mois(self.jour.month)
        rayon = self.rayon_des_coins(self.size())
        carte = QPainterPath()
        carte.addRoundedRect(rect, rayon, rayon)

        # Du paysage vers le premier plan
        dehors = QRectF(rect)
        dehors.setBottom(places.rebord)
        self._poser_couche(
            painter,
            "dehors",
            (saison,),
            dehors,
            lambda p: self._dessiner_dehors(p, dehors, places, lumiere, saison, carte),
        )
        if Chute.existe(saison):
            painter.save()
            painter.setClipRect(dehors.adjusted(rayon, 0, -rayon, 0))
            self._chute.dessiner(
                painter, dehors, places.unite, saison, lumiere, self._temps
            )
            painter.restore()

        # Le salon, en plusieurs couches : aucune n'est longue à refaire
        rebord = QRectF(rect)
        rebord.setTop(places.rebord - 2 * places.unite)
        for nom, contenu, zone, dessin in (
            (
                "fenêtre",
                (saison,),
                dehors.adjusted(0, 0, 0, 2 * places.unite),
                Fenetre(places, lumiere, saison).dessiner,
            ),
            ("rebord", (), rebord, Rebord(places, lumiere).dessiner),
            (
                "rideaux",
                (),
                rect,
                lambda p: dessiner_rideaux(p, places, lumiere),
            ),
            ("objets", (), rect, lambda p: self._dessiner_objets(p, places, lumiere)),
        ):

            def dans_la_carte(p: QPainter, dessin: Callable = dessin) -> None:
                p.setClipPath(carte)
                dessin(p)

            self._poser_couche(painter, nom, contenu, zone, dans_la_carte)

        dessiner_vapeur(painter, places.tasse, places.unite, lumiere.nuit, self._temps)

        # La boule : scène du pays, neige soulevée, flocons, verre et socle
        pays, boule = self.souvenir.pays if self.souvenir else None, places.zone_boule()
        voile = self._voile()
        self._poser_couche(
            painter,
            "pays",
            (pays,),
            boule,
            lambda p: p.drawImage(
                boule,
                image_du_pays(pays, round(boule.width() * self.devicePixelRatioF())),
            ),
            eclairee=False,
        )
        dessiner_voile(painter, places.boule, places.rayon - 0.5, voile, lumiere.nuit)
        self._flocons.dessiner(painter, places.boule, places.rayon)
        verre = boule.adjusted(-1, -1, 1, 0)
        verre.setBottom(places.boule.y() + 0.8 * places.rayon + places.socle)
        self._poser_couche(painter, "verre", (), verre, Boule(places, lumiere).dessiner)

        # Les textes s'effacent pendant que la neige cache la scène
        painter.setOpacity(max(0.0, 1 - 1.25 * voile))
        self._poser_couche(
            painter,
            "textes",
            self.textes,
            rect,
            lambda p: self._dessiner_textes(p, places, lumiere),
            eclairee=False,
        )
        painter.setOpacity(1.0)

        # Liseré clair, pour détacher la scène de la page
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.setPen(QPen(QColor(255, 255, 255, 70), 1.6))
        painter.drawPath(carte)

    @staticmethod
    def _dessiner_dehors(
        painter: QPainter,
        zone: QRectF,
        places: Places,
        lumiere: LumiereDuSalon,
        saison: str,
        carte: QPainterPath,
    ) -> None:
        """Dessine le paysage, derrière les carreaux."""

        painter.setClipPath(carte)
        Paysage(lumiere, saison).dessiner(painter, zone, places.unite, fenetre=True)

    @staticmethod
    def _dessiner_objets(
        painter: QPainter, places: Places, lumiere: LumiereDuSalon
    ) -> None:
        """Dessine les objets posés sur le rebord, sans la boule ni les textes."""

        u, rect = places.unite, places.rect
        dessiner_lavande(painter, places.lavande, u, lumiere)
        Ardoise(places, lumiere).dessiner(painter)
        Boule(places, lumiere).dessiner_ombre(painter)
        dessiner_tasse(painter, places.tasse, u, lumiere)
        dessiner_appareil_photo(painter, places.appareil, u, lumiere)

        # La nuit, la pièce n'est éclairée qu'autour de la boule
        ombre = QRadialGradient(places.boule, rect.width() * 0.85)
        ombre.setColorAt(0.25, translucide("#0B1034", 0))
        ombre.setColorAt(1, translucide("#0B1034", round(105 * lumiere.nuit)))
        painter.fillRect(rect, ombre)

    def _dessiner_textes(
        self, painter: QPainter, places: Places, lumiere: LumiereDuSalon
    ) -> None:
        """Écrit à la craie sur l'ardoise, et grave le nom du pays."""

        pays, entete, titre, detail = self.textes
        Ardoise(places, lumiere).ecrire(painter, entete, titre, detail)
        u = places.unite
        ecrire(
            painter,
            places.plaque().adjusted(5 * u, 0, -5 * u, -u),
            pays,
            18.5 * u,
            QColor("#3A2509"),
            gras=True,
            relief=translucide("#FFF6DC", 170),
        )
