################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_1_Onglets/onglet_4/onglet_4_6/onglet_4_6_1                   #
# Onglet 4.6.1.6 – Ciel : dégradé, étoiles, nuages et mouette                  #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from __future__ import annotations

import math
import random

from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import (
    QColor,
    QLinearGradient,
    QPainter,
    QPainterPath,
    QPixmap,
    QRadialGradient,
)

from _0_Utilitaires._0_2_fonctions_graphiques import dessiner_image_mobile
from _4_Interface._4_3_Dessins._4_3_2_Mer._4_3_2_00_outils import translucide
from _4_Interface._4_3_Dessins._4_3_2_Mer._4_3_2_11_mouette import _dessiner_mouette
from _4_Interface._4_3_Dessins._4_3_3_Ciel_vegetation._4_3_3_1_etoile import Etoiles


# 1 -- Classe du ciel ----------------------------------------------------------


class CielMarin:
    """
    Ciel de la scène marine. Le cercle de données y tient lieu de soleil le
    jour et de lune la nuit : c'est de lui que vient le halo.
    """

    def __init__(self) -> None:

        self._rng = random.Random()
        self._etoiles = Etoiles(n=26, taille_min=0.012, taille_max=0.032)
        self._temps = 0.0

        # Nuages : position et vitesse en largeurs de carte
        self._nuages = [
            {
                "x": (i + self._rng.uniform(0.1, 0.9)) / 3 * 1.4 - 0.2,
                "y": y,
                "echelle": echelle,
                "vitesse": 0.0045 * echelle * self._rng.uniform(0.8, 1.2),
                "bosses": self._generer_bosses(),
            }
            for i, (y, echelle) in enumerate(((0.10, 1.0), (0.25, 0.72), (0.17, 0.55)))
        ]
        self._images_nuages = {}

        self._mouette = None
        self._prochain_vol = self._rng.uniform(2.0, 6.0)

    def _generer_bosses(self) -> list:
        """Bosses d'un nuage : (x, y, rayon), avec une base plate."""

        n = 5
        return [
            (
                -0.36 + 0.72 * i / (n - 1),
                -0.05 - 0.10 * math.sin(math.pi * i / (n - 1)),
                0.10
                + 0.11 * math.sin(math.pi * i / (n - 1))
                + self._rng.uniform(-0.015, 0.025),
            )
            for i in range(n)
        ]

    # 1.1 -- Animation ---------------------------------------------------------

    @property
    def mouette_en_vol(self) -> bool:
        """Vrai pendant que la mouette traverse le ciel."""

        return self._mouette is not None

    def avancer(self, delta_s: float, libre: bool = True) -> None:
        """
        Fait dériver les nuages et voler la mouette.

        libre : personne d'autre n'est dans le ciel ; sinon, la mouette attend.
        """

        self._temps += delta_s

        for nuage in self._nuages:
            nuage["x"] += nuage["vitesse"] * delta_s
            if nuage["x"] > 1.25:
                nuage["x"] = -0.25

        if self._mouette is None:
            if self._temps >= self._prochain_vol and libre:
                self._mouette = {
                    "debut": self._temps,
                    "duree": self._rng.uniform(7.0, 10.0),
                    "y": self._rng.uniform(0.17, 0.36),
                    "sens": self._rng.choice([-1, 1]),
                    "phase": 0.0,
                    "amplitude": 1.0,
                }
            return

        vol = self._mouette
        ecoule = self._temps - vol["debut"]

        if ecoule > vol["duree"]:
            self._mouette = None
            self._prochain_vol = self._temps + self._rng.uniform(8.0, 20.0)
            return

        # Quelques battements, puis elle plane, et ainsi de suite
        bat = math.sin(ecoule * 1.9 + 0.6) > -0.15
        vol["amplitude"] += ((1.0 if bat else 0.0) - vol["amplitude"]) * min(
            1.0, 4.0 * delta_s
        )
        vol["phase"] += delta_s * 9.5

    # 1.2 -- Fond immobile -----------------------------------------------------

    def dessiner_fond(
        self, painter: QPainter, rect: QRectF, palette: dict, astre: QRectF
    ) -> None:
        """Dessine le dégradé du ciel et le halo autour du cercle de données."""

        ciel = QLinearGradient(rect.topLeft(), rect.bottomLeft())
        ciel.setColorAt(0.0, palette["ciel_haut"])
        ciel.setColorAt(0.66, palette["ciel_bas"])
        ciel.setColorAt(1.0, palette["ciel_bas"])
        painter.fillRect(rect, ciel)

        rayon = astre.width() * 1.45
        halo = QRadialGradient(astre.center(), rayon)
        force = 1.0 - 0.45 * palette["nuit"]
        for i in range(11):
            t = i / 10
            # Décroissance douce, sans limite visible dans le ciel
            clarte = (1 - t * t * (3 - 2 * t)) ** 1.5
            halo.setColorAt(
                t, translucide(palette["halo"], round(245 * force * clarte))
            )
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(halo)
        painter.drawEllipse(astre.center(), rayon, rayon)

    # 1.3 -- Nuages ------------------------------------------------------------

    def _image_nuage(
        self, i: int, largeur: float, couleur: QColor, ratio: float
    ) -> QPixmap:
        """Image d'un nuage, gardée tant que sa taille et sa couleur tiennent."""

        cle = (round(largeur), couleur.rgba(), ratio)
        if self._images_nuages.get(i, (None,))[0] == cle:
            return self._images_nuages[i][1]

        image = QPixmap(math.ceil(largeur * ratio), math.ceil(largeur * 0.5 * ratio))
        image.setDevicePixelRatio(ratio)
        image.fill(Qt.GlobalColor.transparent)

        forme = QPainterPath()
        forme.setFillRule(Qt.FillRule.WindingFill)
        for x, y, r in self._nuages[i]["bosses"]:
            forme.addEllipse(QPointF(x, y), r, r)
        forme.addRoundedRect(QRectF(-0.46, -0.09, 0.92, 0.16), 0.08, 0.08)

        painter = QPainter(image)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.translate(largeur / 2, largeur * 0.40)
        painter.scale(largeur, largeur)
        # Le dessous se fond dans le ciel
        degrade = QLinearGradient(0, -0.36, 0, 0.08)
        degrade.setColorAt(0.0, translucide(couleur, 250))
        degrade.setColorAt(0.55, translucide(couleur, 215))
        degrade.setColorAt(1.0, translucide(couleur, 70))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(degrade)
        painter.drawPath(forme)
        painter.end()

        self._images_nuages[i] = (cle, image)
        return image

    # 1.4 -- Rendu animé -------------------------------------------------------

    def dessiner(self, painter: QPainter, rect: QRectF, palette: dict) -> None:
        """Dessine les étoiles, les nuages et la mouette."""

        cote = min(rect.width(), rect.height())
        nuit = palette["nuit"]

        self._etoiles.dessiner_etoiles(
            painter=painter, rect=rect, side=cote, opacite=nuit
        )

        ratio = painter.device().devicePixelRatioF()
        painter.save()
        painter.setOpacity(0.92 - 0.50 * nuit)
        for i, nuage in enumerate(self._nuages):
            largeur = cote * 0.46 * nuage["echelle"]
            image = self._image_nuage(i, largeur, palette["nuage"], ratio)
            dessiner_image_mobile(
                painter,
                QPointF(
                    rect.left() + nuage["x"] * rect.width() - largeur / 2,
                    rect.top() + nuage["y"] * rect.height() - largeur * 0.20,
                ),
                image,
            )
        painter.restore()

        # La nuit, la mouette dort
        if self._mouette is not None and nuit < 0.95:
            self._dessiner_vol(painter, rect, cote, 1.0 - nuit)

    def _dessiner_vol(
        self, painter: QPainter, rect: QRectF, cote: float, opacite: float
    ) -> None:
        """Dessine la mouette là où son vol l'a menée."""

        vol = self._mouette
        t = (self._temps - vol["debut"]) / vol["duree"]
        taille = cote * 0.17

        # Elle entre et sort hors de la carte
        avance = -taille + t * (rect.width() + 2 * taille)
        x = rect.left() + avance if vol["sens"] == 1 else rect.right() - avance
        y = rect.top() + rect.height() * vol["y"] + cote * 0.035 * math.sin(t * 8.0)
        pique = 6.0 * math.cos(t * 8.0)

        painter.save()
        painter.setOpacity(opacite)
        _dessiner_mouette(
            painter,
            centre=QPointF(x, y),
            taille=taille,
            rotation=pique,
            phase=vol["phase"],
            amplitude=vol["amplitude"],
            inverse=vol["sens"] == -1,
        )
        painter.restore()
