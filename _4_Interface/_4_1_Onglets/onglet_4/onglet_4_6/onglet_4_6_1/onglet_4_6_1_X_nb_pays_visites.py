################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_1_Onglets/onglet_4/onglet_4_6/onglet_4_6_1                   #
# Onglet 4.6.1.X – Compteur de pays visités                                    #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from __future__ import annotations

import math
import time
from collections.abc import Callable

from PyQt6.QtCore import (
    QEasingCurve,
    QPointF,
    QPropertyAnimation,
    QRectF,
    QSize,
    Qt,
    QTimer,
    pyqtProperty,
)
from PyQt6.QtGui import QColor, QPainter, QPainterPath, QPen, QPixmap
from PyQt6.QtWidgets import QSizePolicy, QWidget

from _0_Utilitaires._0_3_fonctions_utiles_pyqt6 import ombre_onglet_4_6
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_6.onglet_4_6_1.onglet_4_6_1_1_theme import (
    CompteurTheme,
)
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_6.onglet_4_6_1.onglet_4_6_1_2_mer import (
    MerAnimee,
)
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_6.onglet_4_6_1.onglet_4_6_1_3_infographie import (
    CercleDonnees,
)
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_6.onglet_4_6_1.onglet_4_6_1_4_sable import (
    SableEtDecorMarin,
    part_versee,
)
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_6.onglet_4_6_1.onglet_4_6_1_5_bouteille import (
    BouteilleVerre,
)
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_6.onglet_4_6_1.onglet_4_6_1_6_ciel import (
    CielMarin,
)
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_6.onglet_4_6_1.onglet_4_6_1_7_bernard_l_ermite import (
    BernardLErmite,
)


# 1 -- Classe du compteur ------------------------------------------------------


class CompteurCirculaireWidget(QWidget):
    """
    Compteur de pays visités, sous la forme d'une plage au bord de l'eau.

    - Une bouteille plantée dans la dune se remplit de sable, à proportion des
      pays visités. Quand le nombre augmente, un seau vient y verser le sable.
    - Le cercle de données donne le nombre et le pourcentage. Il fait office de
      soleil le jour et de lune la nuit : les couleurs suivent l'heure.
    - La mer, vue en coupe, abrite des animaux différents à chaque ouverture.
    - Un des coquillages de la plage est un bernard-l'ermite, qui change de place
      de temps en temps.

    Ce qui est immobile (ciel, plage, bouteille au repos) est gardé en image ;
    seuls les nuages, la mouette, la mer et le bernard-l'ermite en promenade sont
    redessinés en continu.
    """

    INTERVALLE_ANIMATION_MS = 30

    # Les couleurs suivent l'heure : elles sont recalculées toutes les minutes
    INTERVALLE_COULEURS_S = 60

    # Verser du sable prend plus de temps que de faire défiler un nombre
    FACTEUR_VERSEMENT = 1.7

    # Part des pays à partir de laquelle le halo doré se déclenche
    SEUIL_PRESQUE_PLEIN = 0.92

    def __init__(
        self,
        fonction_traduction,
        plage_hauteur_debut_ratio: float = 0.6,
        value: int = 0,
        maximum: int = 220,
        parent: QWidget | None = None,
        duree_animation: int = 1000,
        n_poissons: int = 6,
        n_bouees: int = 2,
    ) -> None:
        super().__init__(parent)

        self.fonction_traduction = fonction_traduction
        self.maximum = max(1, maximum)  # jamais 0, évite la division par zéro
        self.duree_animation = duree_animation

        # Valeur affichée, valeur de départ de l'animation et valeur demandée
        self._value = 0.0
        self._valeur_depart = 0.0
        self.target_value = 0
        self._progression = 1.0
        self._glow_opacity = 0.0

        # Éléments de la scène
        self._ciel = CielMarin()
        self._cercle = CercleDonnees(start_angle=90, arc_width_ratio=0.10)
        self._bouteille = BouteilleVerre(angle_inclinaison=10.0)
        self._sable = SableEtDecorMarin(
            plage_hauteur_debut_ratio=plage_hauteur_debut_ratio
        )
        self._bernard = BernardLErmite(self._sable)
        self._mer = MerAnimee(n_bulles=18, n_poissons=n_poissons, n_bouees=n_bouees)

        # Images des parties immobiles : nom -> (clé, image)
        self._couches = {}

        self.setMinimumSize(140, 90)
        self.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Preferred)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)

        # Animations
        self._saluer = False
        self._timer = QTimer(self)
        self._timer.setInterval(self.INTERVALLE_ANIMATION_MS)
        self._timer.timeout.connect(self._animer)
        self._instant = time.monotonic()
        self._instant_couleurs = self._instant
        self._temps = 0.0

        self._anim_versement = QPropertyAnimation(self, b"progression", self)
        self._anim_versement.setStartValue(0.0)
        self._anim_versement.setEndValue(1.0)

        self._glow_anim = QPropertyAnimation(self, b"glowOpacity", self)
        self._glow_anim.setDuration(1400)
        self._glow_anim.setStartValue(0.0)
        self._glow_anim.setKeyValueAt(0.5, 1.0)
        self._glow_anim.setEndValue(0.0)
        self._glow_anim.setEasingCurve(QEasingCurve.Type.InOutQuad)

        self.set_langue()
        self.set_style()
        self.set_value(value, animate=True)

    # 1.1 -- Propriétés animables ----------------------------------------------

    def _get_progression(self) -> float:
        return self._progression

    def _set_progression(self, progression: float) -> None:
        self._progression = progression

        if self.target_value >= self._valeur_depart:
            # Le nombre monte au rythme du sable qui arrive dans la bouteille
            part = part_versee(progression)
        else:
            part = 1 - (1 - progression) ** 3

        self._value = (
            self._valeur_depart + (self.target_value - self._valeur_depart) * part
        )

        # Le halo salue une bouteille presque pleine, une fois le sable tombé
        if progression >= 1.0 and self._saluer:
            self._saluer = False
            self._glow_anim.start()

        self.update()

    progression = pyqtProperty(float, _get_progression, _set_progression)

    def _get_glow_opacity(self) -> float:
        return self._glow_opacity

    def _set_glow_opacity(self, opacite: float) -> None:
        self._glow_opacity = opacite
        self.update()

    glowOpacity = pyqtProperty(float, _get_glow_opacity, _set_glow_opacity)

    # 1.2 -- Données et réglages -----------------------------------------------

    def set_value(self, value: int | None, animate: bool = True) -> None:
        """Change le nombre de pays visités, avec ou sans animation."""

        if value is None:
            value = self.target_value
        value = max(0, min(value, self.maximum))

        # Même nombre : on laisse finir l'animation en cours
        if value == self.target_value and animate:
            return

        etait_plein = self.target_value >= self.SEUIL_PRESQUE_PLEIN * self.maximum
        est_plein = value >= self.SEUIL_PRESQUE_PLEIN * self.maximum
        self._lancer(
            depart=self._value if animate else value,
            arrivee=value,
            saluer=est_plein and not etait_plein,
            animate=animate,
        )

    def relancer_animation(self) -> None:
        """Rejoue le versement depuis une bouteille vide."""

        self._lancer(
            depart=0.0,
            arrivee=self.target_value,
            saluer=self.target_value >= self.SEUIL_PRESQUE_PLEIN * self.maximum,
        )

    def _lancer(
        self, depart: float, arrivee: int, saluer: bool, animate: bool = True
    ) -> None:
        """Anime le niveau du sable de depart à arrivee."""

        self._anim_versement.stop()
        self._valeur_depart = float(depart)
        self.target_value = arrivee
        self._saluer = saluer

        if not animate or arrivee == depart:
            self._set_progression(1.0)
            return

        facteur = self.FACTEUR_VERSEMENT if arrivee > depart else 1.0
        self._anim_versement.setDuration(max(1, round(self.duree_animation * facteur)))
        self._anim_versement.start()

    def set_maximum(self, maximum: int) -> None:
        self.maximum = max(1, maximum)
        self.update()

    def set_langue(self) -> None:
        self.label_text = self.fonction_traduction("granularite_pays_visites")
        self.update()

    def set_style(self, style: int | None = None) -> None:
        self._PALETTE = CompteurTheme()._PALETTE
        if style is not None:
            self.setGraphicsEffect(ombre_onglet_4_6(style=style, parent=self))
        self.update()

    def sizeHint(self) -> QSize:
        return QSize(240, 150)

    # 1.3 -- Animation continue ------------------------------------------------

    def showEvent(self, event) -> None:
        super().showEvent(event)
        self._PALETTE = CompteurTheme()._PALETTE
        self._instant = self._instant_couleurs = time.monotonic()
        self._timer.start()

    def hideEvent(self, event) -> None:
        self._timer.stop()
        super().hideEvent(event)

    def _animer(self) -> None:
        """Fait avancer le ciel, la mer et la plage du temps réellement écoulé."""

        maintenant = time.monotonic()
        delta_s = min(0.1, maintenant - self._instant)
        self._instant = maintenant
        self._temps += delta_s

        if maintenant - self._instant_couleurs > self.INTERVALLE_COULEURS_S:
            self._instant_couleurs = maintenant
            self._PALETTE = CompteurTheme()._PALETTE

        self._ciel.avancer(delta_s)
        self._mer.avancer(delta_s)
        self._bernard.avancer(delta_s, self._rect_carte())
        self.update()

    # 1.4 -- Rendu -------------------------------------------------------------

    def _couche(self, nom: str, cle: tuple, dessin: Callable, ratio: float) -> QPixmap:
        """Image d'une partie immobile, redessinée seulement si sa clé change."""

        cle = (
            self.width(),
            self.height(),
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
            math.ceil(self.width() * ratio), math.ceil(self.height() * ratio)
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

    def _rect_carte(self) -> QRectF:
        """Place de la carte dans le widget."""

        return QRectF(0, 0, self.width(), self.height()).adjusted(2, 2, -2, -2)

    def paintEvent(self, event) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        palette = self._PALETTE
        ratio = painter.device().devicePixelRatioF()
        cote = min(self.width(), self.height())

        # Carte aux coins arrondis, comme les cartes voisines
        rect = self._rect_carte()
        rayon = min(24, cote * 0.18)
        carte = QPainterPath()
        carte.addRoundedRect(rect, rayon, rayon)
        painter.setClipPath(carte)

        # Cercle de données, en haut à droite
        diametre = min(rect.height() * 0.56, rect.width() * 0.36)
        marge = cote * 0.05
        cercle = QRectF(
            rect.right() - diametre - marge, rect.top() + marge, diametre, diametre
        )

        # Bouteille : son pied s'enfonce dans le sable de la plage
        h_bouteille = cote * 0.445
        l_bouteille = h_bouteille * BouteilleVerre.PROPORTION
        x_bouteille = rect.left() + cote * 0.105
        y_sable = self._sable.y_plage(rect, x_bouteille + l_bouteille * 0.5)
        self._bouteille.placer(
            QRectF(
                x_bouteille,
                y_sable - h_bouteille * 0.88,
                l_bouteille,
                h_bouteille,
            )
        )
        # Le remplissage commence là où la dune cesse de cacher le verre : un seul
        # pays suffit pour voir du sable
        y_sable = min(
            self._sable.y_plage(rect, x_bouteille + l_bouteille * t)
            for t in (0.08, 0.30, 0.55, 0.80)
        )
        part = self._value / self.maximum
        verse = self._progression < 1.0 and self.target_value > self._valeur_depart

        # Ciel
        painter.drawPixmap(
            0,
            0,
            self._couche(
                "ciel",
                (),
                lambda p: self._ciel.dessiner_fond(p, rect, palette, cercle),
                ratio,
            ),
        )
        self._ciel.dessiner(painter, rect, palette)

        if diametre > 0:
            self._cercle.dessiner_glow(
                painter, cercle, diametre, palette, self._glow_opacity
            )
            painter.drawPixmap(
                0,
                0,
                self._couche(
                    "cercle",
                    (self._value, self.maximum, self.label_text),
                    lambda p: self._cercle.dessiner(
                        painter=p,
                        cercle_rect=cercle,
                        percent=part,
                        valeur=self._value,
                        label_text=self.label_text,
                        palette=palette,
                    ),
                    ratio,
                ),
            )

        # Mer, bouteille puis plage : chacune cache le pied de la précédente
        self._mer.dessiner(painter, rect, palette, self._sable.y_plage)

        if verse:
            self._sable.dessiner_seau(
                painter, palette, self._bec(cote), cote, self._progression
            )
            self._dessiner_bouteille(painter, rect, y_sable, part, True)
        else:
            painter.drawPixmap(
                0,
                0,
                self._couche(
                    "bouteille",
                    (part,),
                    lambda p: self._dessiner_bouteille(p, rect, y_sable, part, False),
                    ratio,
                ),
            )

        niveau_mer = self._mer.niveau(rect)
        painter.drawPixmap(
            0,
            0,
            self._couche(
                "plage",
                (),
                lambda p: self._sable.dessiner_plage(
                    p,
                    rect,
                    palette,
                    niveau_mer,
                    x_bouchon=x_bouteille + l_bouteille * 1.30,
                ),
                ratio,
            ),
        )
        self._bernard.dessiner(painter, rect, palette)
        self._sable.dessiner_ecume(painter, rect, palette, niveau_mer, self._temps)

        # Liseré clair, pour détacher la scène de la page
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.setPen(QPen(QColor(255, 255, 255, 70), 1.6))
        painter.drawPath(carte)

    def _bec(self, cote: float) -> QPointF:
        """Bord du seau d'où tombe le sable, à l'aplomb du goulot."""

        return self._bouteille.goulot - QPointF(0, cote * 0.088)

    def _dessiner_bouteille(
        self, painter: QPainter, rect: QRectF, y_sable: float, part: float, verse: bool
    ) -> None:
        """Dessine la bouteille, son sable et le filet qui y tombe."""

        palette = self._PALETTE
        progression = self._progression if verse else 1.0

        self._bouteille.dessiner_arriere(painter, palette)
        sommet = self._sable.dessiner_sable_bouteille(
            painter,
            self._bouteille,
            palette,
            y_sable,
            part,
            self._sable.debit(progression),
        )
        if verse:
            cote = min(rect.width(), rect.height())
            bec = self._bec(cote)
            self._sable.dessiner_filet(
                painter,
                palette,
                bec.x(),
                bec.y(),
                sommet,
                largeur=cote * 0.021,
                progression=progression,
            )
        self._bouteille.dessiner_avant(painter, palette)
