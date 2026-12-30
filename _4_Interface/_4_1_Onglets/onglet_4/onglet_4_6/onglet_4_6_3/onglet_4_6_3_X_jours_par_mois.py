################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_1_Onglets/onglet_4/onglet_4_6/onglet_4_6_3                   #
# Onglet 4.6.3.X – Jours voyagés par mois                                      #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from __future__ import annotations

import math
import time
from collections.abc import Callable

from PyQt6.QtCore import (
    QEasingCurve,
    QPropertyAnimation,
    QRectF,
    QSize,
    Qt,
    QTimer,
    pyqtProperty,
)
from PyQt6.QtGui import QColor, QPainter, QPainterPath, QPen, QPixmap
from PyQt6.QtWidgets import QSizePolicy, QToolTip, QWidget

from _0_Utilitaires._0_3_fonctions_utiles_pyqt6 import ombre_onglet_4_6
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_6.onglet_4_6_1.onglet_4_6_1_1_theme import (
    CompteurTheme,
)
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_6.onglet_4_6_2.onglet_4_6_2_2_lumiere import (
    Lumiere,
)
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_6.onglet_4_6_3.onglet_4_6_3_1_calculs import (
    jours_voyages_par_mois,
)
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_6.onglet_4_6_3.onglet_4_6_3_2_trace import (
    Trace,
)
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_6.onglet_4_6_3.onglet_4_6_3_3_paysages import (
    dessiner_paysages,
)
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_6.onglet_4_6_3.onglet_4_6_3_4_route import (
    dessiner_bornes,
    dessiner_limites,
    dessiner_plaque,
    dessiner_route,
)
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_6.onglet_4_6_3.onglet_4_6_3_5_vie import (
    Vie,
)
from _4_Interface._4_3_Dessins._4_3_3_Ciel_vegetation._4_3_3_5_arbres_des_mois import (
    dessiner_arbre_du_mois,
)


# 1 -- Classe des jours voyagés par mois ---------------------------------------


class JoursVoyagesParMoisWidget(QWidget):
    """
    Jours voyagés lors des douze derniers mois : une route à travers les saisons.

    - Chaque saison a son paysage, séparé du suivant par un filet blanc, et une
      borne qui porte son badge.
    - Chaque mois a son arbre, d'autant plus haut et fourni qu'on y a voyagé. Un
      mois sans voyage n'a qu'un jeune plant.
    - Le total est écrit sur une plaque émaillée, à l'entrée de la route.

    La scène est presque immobile : elle est gardée en images, et seuls bougent
    un peu de vent, quelques flocons et, parfois, un petit animal.
    """

    INTERVALLE_ANIMATION_MS = 40

    # Les couleurs suivent l'heure : elles sont recalculées toutes les minutes
    INTERVALLE_COULEURS_S = 60

    # Pendant un redimensionnement, les images sont étirées ; elles ne sont
    # refaites qu'une fois la fenêtre immobile
    ATTENTE_TAILLE_MS = 140

    # Les arbres poussent plus lentement que ne défile un nombre
    FACTEUR_VALEURS = 1.5

    # Un mois a son arbre le plus haut à partir de ce nombre de jours
    JOURS_MIN_ECHELLE = 8

    # Place de l'arbre dans son image, en parts de la taille de l'arbre
    CADRE_ARBRE = QRectF(-0.42, -1.10, 0.84, 1.18)

    def __init__(
        self,
        fonction_traduction,
        parent: QWidget | None = None,
        duree_animation: int = 1000,
        n_mois: int = 12,
    ) -> None:
        super().__init__(parent)

        self.fonction_traduction = fonction_traduction
        self.n_mois = n_mois

        # Jours voyagés, mois affichés et part de l'arbre le plus fourni
        self.jours, self.mois_numeros, _ = jours_voyages_par_mois({}, n_mois)
        self._parts = [0.0] * n_mois

        # Avant le changement en cours : total, et parts des arbres à remplacer
        self._ancien_total = 0
        self._anciennes_parts = list(self._parts)
        self._progression = 1.0

        self._vie = Vie()
        self._images = {}
        self._images_arbres = {}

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

        self._anim = QPropertyAnimation(self, b"progression", self)
        self._anim.setDuration(max(1, round(duree_animation * self.FACTEUR_VALEURS)))
        self._anim.setStartValue(0.0)
        self._anim.setEndValue(1.0)

        self.set_langue()
        self.set_style()

    # 1.1 -- Propriété animable ------------------------------------------------

    def _get_progression(self) -> float:
        return self._progression

    def _set_progression(self, progression: float) -> None:
        # L'image est rafraîchie par l'animation continue
        self._progression = progression

    progression = pyqtProperty(float, _get_progression, _set_progression)

    def _total_affiche(self) -> int:
        """Total écrit sur la plaque, qui défile jusqu'à sa valeur."""

        part = QEasingCurve(QEasingCurve.Type.OutCubic).valueForProgress(
            self._progression
        )
        return round(self._ancien_total + (sum(self.jours) - self._ancien_total) * part)

    def _pousse(self, rang: int) -> tuple[float, float]:
        """
        Arbre à montrer pour un mois : sa part, et l'avancement de sa pousse.

        Un arbre qui change se retire dans le sol avant de repousser. Les arbres
        poussent l'un après l'autre, le long de la route.
        """

        ancienne, nouvelle = self._anciennes_parts[rang], self._parts[rang]
        if ancienne == nouvelle:
            return nouvelle, 1.0

        retard = 0.45 * rang / max(1, self.n_mois - 1)
        t = min(1.0, max(0.0, (self._progression - retard) / 0.55))
        adoucir = QEasingCurve(QEasingCurve.Type.InOutCubic).valueForProgress
        if ancienne is None:
            return nouvelle, adoucir(t)
        if t < 0.5:
            return ancienne, 1 - adoucir(2 * t)
        return nouvelle, adoucir(2 * t - 1)

    # 1.2 -- Données et réglages -----------------------------------------------

    def set_voyages(self, voyages: dict) -> None:
        """Change les voyages : les arbres dont le mois change repoussent."""

        jours, mois, total = jours_voyages_par_mois(voyages, self.n_mois)
        if (jours, mois) == (self.jours, self.mois_numeros):
            return

        ancien_total = self._total_affiche()
        anciennes = [self._pousse(rang) for rang in range(self.n_mois)]
        maximum = max(self.JOURS_MIN_ECHELLE, *jours)
        self._parts = [n / maximum for n in jours]

        # Un arbre qui n'avait pas fini de pousser repart du sol
        self._lancer(
            ancien_total,
            [part if etat == 1 else None for part, etat in anciennes],
        )
        self.jours, self.mois_numeros = jours, mois

    def relancer_animation(self) -> None:
        """Fait repousser tous les arbres, et défiler le total."""

        self._lancer(0, [None] * self.n_mois)

    def _lancer(self, ancien_total: int, anciennes_parts: list) -> None:
        self._anim.stop()
        self._ancien_total = ancien_total
        self._anciennes_parts = anciennes_parts
        self._anim.start()
        self.update()

    def set_langue(self) -> None:
        self.textes = (
            self.fonction_traduction("4_6_4_jours_voyages"),
            self.fonction_traduction("4_6_4_annee_glissante"),
        )
        self.update()

    def set_style(self, style: int | None = None, nuances=None, teintes=None) -> None:
        """La scène suit l'heure ; seule l'ombre dépend du thème choisi."""

        self._PALETTE = CompteurTheme()._PALETTE
        if style is not None:
            self.setGraphicsEffect(ombre_onglet_4_6(style=style, parent=self))
        self.update()

    def sizeHint(self) -> QSize:
        return QSize(320, 180)

    # 1.3 -- Animation continue ------------------------------------------------

    def showEvent(self, event) -> None:
        super().showEvent(event)
        self._PALETTE = CompteurTheme()._PALETTE
        self._instant = self._instant_couleurs = time.monotonic()
        self._timer.start()

    def hideEvent(self, event) -> None:
        self._timer.stop()
        super().hideEvent(event)

    def resizeEvent(self, event) -> None:
        if self._images:
            self._timer_taille.start()
        super().resizeEvent(event)

    def _animer(self) -> None:
        """Fait avancer la scène du temps réellement écoulé."""

        maintenant = time.monotonic()
        delta_s = min(0.1, maintenant - self._instant)
        self._instant = maintenant

        if maintenant - self._instant_couleurs > self.INTERVALLE_COULEURS_S:
            self._instant_couleurs = maintenant
            self._PALETTE = CompteurTheme()._PALETTE

        self._vie.avancer(delta_s, self._PALETTE["nuit"])
        self.update()

    # 1.4 -- Souris ------------------------------------------------------------

    def mouseMoveEvent(self, event) -> None:
        """Donne les jours voyagés du mois sous la souris."""

        rang = Trace(self._rect_carte(), self.mois_numeros).mois_sous(event.position())
        if rang is None:
            QToolTip.hideText()
            return
        QToolTip.showText(
            event.globalPosition().toPoint(),
            f"{self.textes[0]} : {self.jours[rang]}",
            self,
        )

    def leaveEvent(self, event) -> None:
        QToolTip.hideText()
        super().leaveEvent(event)

    # 1.5 -- Images gardées ----------------------------------------------------

    def _rect_carte(self) -> QRectF:
        return QRectF(0, 0, self.width(), self.height()).adjusted(2, 2, -2, -2)

    def _cle_lumiere(self) -> tuple:
        """Moment de la journée, dont dépendent toutes les couleurs."""

        return tuple(
            round(self._PALETTE[moment], 2)
            for moment in ("nuit", "aube", "jour", "crepuscule")
        )

    def _poser_couche(
        self, painter: QPainter, nom: str, cle: tuple, dessin: Callable
    ) -> None:
        """
        Pose une couche de la taille de la carte, redessinée si sa clé change.

        Pendant un redimensionnement, l'ancienne image est seulement étirée.
        """

        ratio = painter.device().devicePixelRatioF()
        cle = (self.width(), self.height(), ratio, self._cle_lumiere(), *cle)
        ancienne, image = self._images.get(nom, (None, None))

        if image is None or (ancienne != cle and not self._timer_taille.isActive()):
            image = QPixmap(
                math.ceil(self.width() * ratio), math.ceil(self.height() * ratio)
            )
            image.setDevicePixelRatio(ratio)
            image.fill(Qt.GlobalColor.transparent)
            crayon = QPainter(image)
            crayon.setRenderHint(QPainter.RenderHint.Antialiasing)
            dessin(crayon)
            crayon.end()
            self._images[nom] = (cle, image)
            ancienne = cle

        if ancienne[:2] == cle[:2]:
            painter.drawPixmap(0, 0, image)
        else:
            painter.drawPixmap(self.rect(), image)

    def _image_arbre(
        self, rang: int, part: float, taille: float, ratio: float
    ) -> QPixmap:
        """
        Image de l'arbre d'un mois.

        Quand la lumière ou la taille change, une seule image est refaite à la
        fois : l'ancienne fait l'affaire en attendant, et rien ne se fige.
        """

        mois = self.mois_numeros[rang]
        arbre = (mois, part)
        reglages = (round(taille, 2), ratio, self._cle_lumiere())
        ancien, anciens_reglages, image = self._images_arbres.get(
            rang, (None, None, None)
        )

        if arbre == ancien:
            if (
                reglages == anciens_reglages
                or self._timer_taille.isActive()
                or self._arbre_refait
            ):
                return image
            self._arbre_refait = True

        # Plus fine que l'écran : penchée par le vent, elle reste nette
        finesse = ratio * 1.25
        cadre = self.CADRE_ARBRE
        image = QPixmap(
            math.ceil(cadre.width() * taille * finesse),
            math.ceil(cadre.height() * taille * finesse),
        )
        image.setDevicePixelRatio(finesse)
        image.fill(Qt.GlobalColor.transparent)
        crayon = QPainter(image)
        dessiner_arbre_du_mois(
            crayon,
            -cadre.topLeft() * taille,
            taille,
            mois,
            part,
            Lumiere(self._PALETTE),
        )
        crayon.end()
        self._images_arbres[rang] = (arbre, reglages, image)
        return image

    # 1.6 -- Rendu -------------------------------------------------------------

    def paintEvent(self, event) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        palette, rect = self._PALETTE, self._rect_carte()
        trace = Trace(rect, self.mois_numeros)
        mois = tuple(self.mois_numeros)

        # Carte aux coins arrondis, comme les cartes voisines. Seuls le décor et
        # la météo touchent les coins : découper aussi le reste coûterait cher
        rayon = min(24, min(self.width(), self.height()) * 0.18)
        carte = QPainterPath()
        carte.addRoundedRect(rect, rayon, rayon)

        # Du ciel vers la route
        self._poser_couche(
            painter, "decor", mois, lambda p: self._decor(p, trace, carte)
        )
        self._dessiner_arbres(painter, trace)
        painter.save()
        painter.setClipPath(carte)
        self._vie.dessiner_meteo(painter, trace, palette)
        painter.restore()

        total = str(self._total_affiche())
        self._poser_couche(
            painter,
            "bornes",
            (*mois, total, *self.textes),
            lambda p: self._panneaux(p, trace, total),
        )
        painter.save()
        painter.setClipRect(rect)
        self._vie.dessiner_animal(painter, trace, palette)
        painter.restore()

        # Liseré clair, pour détacher la scène de la page
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.setPen(QPen(QColor(255, 255, 255, 70), 1.6))
        painter.drawPath(carte)

    def _decor(self, painter: QPainter, trace: Trace, carte: QPainterPath) -> None:
        """Dessine tout ce qui est derrière les arbres."""

        painter.setClipPath(carte)
        dessiner_paysages(painter, trace, self._PALETTE)
        dessiner_route(painter, trace, self._PALETTE)
        dessiner_limites(painter, trace, self._PALETTE)

    def _panneaux(self, painter: QPainter, trace: Trace, total: str) -> None:
        """Dessine les bornes des saisons et la plaque du total."""

        dessiner_bornes(painter, trace, self._PALETTE)
        dessiner_plaque(painter, trace, self._PALETTE, total, self.textes)

    def _dessiner_arbres(self, painter: QPainter, trace: Trace) -> None:
        """Dessine les arbres, à peine penchés par la brise."""

        self._arbre_refait = False
        ratio, taille = painter.device().devicePixelRatioF(), trace.taille_arbre
        cadre = self.CADRE_ARBRE

        for rang in range(self.n_mois):
            part, pousse = self._pousse(rang)
            if pousse <= 0.01:
                continue
            image = self._image_arbre(rang, part, taille, ratio)
            painter.save()
            painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
            painter.translate(trace.pied(rang))
            painter.shear(-self._vie.brise(rang), 0)
            painter.scale(pousse, pousse)
            painter.drawPixmap(
                QRectF(
                    cadre.left() * taille,
                    cadre.top() * taille,
                    cadre.width() * taille,
                    cadre.height() * taille,
                ),
                image,
                QRectF(image.rect()),
            )
            painter.restore()
