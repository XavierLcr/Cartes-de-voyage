################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_1_Onglets/onglet_4/onglet_4_6                                #
# Onglet 4.6.0 – Ce que les quatre panneaux animés ont en commun               #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from __future__ import annotations

import math
import time
from collections.abc import Callable

from PyQt6.QtCore import QAbstractAnimation, QRectF, QSizeF, Qt, QTimer
from PyQt6.QtGui import QColor, QPainter, QPixmap
from PyQt6.QtWidgets import QSizePolicy, QToolTip, QWidget

from _0_Utilitaires._0_03_fonctions_pyqt6 import ombre_onglet_4_6
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_6.onglet_4_6_1.onglet_4_6_1_1_theme import (
    CompteurTheme,
)


# 1 -- Scène animée ------------------------------------------------------------


class SceneAnimee(QWidget):
    """
    Panneau dont la scène bouge sans cesse et suit l'heure qu'il est.

    Chaque panneau définit ``_avancer``, ``paintEvent``, et son arrivée : l'animation
    ``_anim``, que lance ``relancer_animation``. Rien ne tourne quand l'onglet est
    caché.
    """

    INTERVALLE_ANIMATION_MS = 40
    INTERVALLE_COULEURS_S = 60  # la lumière change lentement
    ATTENTE_TAILLE_MS = 140  # une image est étirée tant que la taille change
    AVEC_OMBRE = True

    def __init__(self, fonction_traduction: Callable, parent: QWidget | None = None):

        super().__init__(parent)
        self.fonction_traduction = fonction_traduction
        self._PALETTE = CompteurTheme()._PALETTE
        self._temps = 0.0

        # Parties immobiles : à refaire aussitôt, ou une fois la taille stable
        self._couches = {}
        self._images = {}

        self.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Preferred)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)

        self._timer = QTimer(self)
        self._timer.setInterval(self.INTERVALLE_ANIMATION_MS)
        self._timer.timeout.connect(self._animer)
        self._instant = self._instant_couleurs = time.monotonic()

        self._timer_taille = QTimer(self)
        self._timer_taille.setSingleShot(True)
        self._timer_taille.setInterval(self.ATTENTE_TAILLE_MS)
        self._timer_taille.timeout.connect(self.update)

    # 1.1 -- Mouvement ---------------------------------------------------------

    def _avancer(self, delta_s: float) -> None:
        """Fait avancer la scène de cette durée, en secondes."""

        raise NotImplementedError

    def _animer(self) -> None:
        """Mesure le temps réellement écoulé depuis l'image précédente."""

        maintenant = time.monotonic()
        delta_s = min(0.1, maintenant - self._instant)
        self._instant = maintenant
        self._temps += delta_s

        if maintenant - self._instant_couleurs > self.INTERVALLE_COULEURS_S:
            self._actualiser()

        self._avancer(delta_s)
        self.update()

    def showEvent(self, event) -> None:
        """Reprend l'animation, à la lumière du moment."""

        super().showEvent(event)
        self._actualiser()
        self._instant = time.monotonic()
        self._timer.start()

    def hideEvent(self, event) -> None:
        """Arrête l'animation."""

        self._timer.stop()
        super().hideEvent(event)

    def resizeEvent(self, event) -> None:
        """Attend que la taille soit stable pour refaire les images étirées."""

        if self._images:
            self._timer_taille.start()
        super().resizeEvent(event)

    def leaveEvent(self, event) -> None:
        """Ferme l'infobulle quand la souris repart."""

        QToolTip.hideText()
        super().leaveEvent(event)

    # 1.2 -- Arrivée -----------------------------------------------------------

    def relancer_animation(self) -> None:
        """Rejoue l'arrivée du panneau depuis le début."""

        raise NotImplementedError

    def preparer_arrivee(self) -> None:
        """Place le panneau au tout début de son arrivée, et l'y laisse."""

        self.relancer_animation()
        if self._anim.state() == QAbstractAnimation.State.Running:
            self._anim.pause()

    def jouer_arrivee(self) -> int:
        """Joue l'arrivée préparée ; renvoie sa durée, 0 s'il n'y a rien à voir."""

        if self._anim.state() != QAbstractAnimation.State.Paused:
            return 0
        self._anim.resume()
        return self._anim.duration()

    # 1.3 -- Couleurs ----------------------------------------------------------

    def _actualiser(self) -> None:
        """Prend les couleurs de l'heure qu'il est."""

        self._instant_couleurs = time.monotonic()
        self._PALETTE = CompteurTheme()._PALETTE

    def set_style(self, style: int | None = None, nuances=None, teintes=None) -> None:
        """La scène suit l'heure ; seule l'ombre dépend du thème choisi."""

        self._PALETTE = CompteurTheme()._PALETTE
        if style is not None and self.AVEC_OMBRE:
            self.setGraphicsEffect(ombre_onglet_4_6(style=style, parent=self))
        self.update()

    # 1.4 -- Dessin ------------------------------------------------------------

    def _rect_carte(self) -> QRectF:
        """Place de la carte dans le widget."""

        return QRectF(self.rect()).adjusted(2, 2, -2, -2)

    def _couche(
        self,
        nom: str,
        cle: tuple,
        dessin: Callable,
        ratio: float,
        taille: QSizeF | None = None,
    ) -> QPixmap:
        """
        Image d'une couche, redessinée seulement si sa clé change.

        taille : celle de l'image, quand elle ne couvre pas toute la carte.
        """

        taille = taille or QSizeF(self.size())
        cle = (
            taille.width(),
            taille.height(),
            ratio,
            *cle,
            *(
                valeur.rgba() if isinstance(valeur, QColor) else valeur
                for valeur in self._PALETTE.values()
            ),
        )
        if self._couches.get(nom, (None,))[0] == cle:
            return self._couches[nom][1]

        image = QPixmap(
            math.ceil(taille.width() * ratio), math.ceil(taille.height() * ratio)
        )
        image.setDevicePixelRatio(ratio)
        image.fill(Qt.GlobalColor.transparent)
        painter = QPainter(image)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setRenderHint(QPainter.RenderHint.TextAntialiasing)
        dessin(painter)
        painter.end()

        self._couches[nom] = (cle, image)
        return image
