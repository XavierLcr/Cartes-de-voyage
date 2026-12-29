################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_1_Onglets/onglet_4/onglet_4_4                                #
# Onglet 4.4.4 – Classe du ciel                                                #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


import math
import random
import time

from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import QBrush, QImage, QPainter

from _0_Utilitaires._0_2_fonctions_graphiques import dessiner_image_mobile
from _0_Utilitaires._0_3_fonctions_utiles_pyqt6 import _QColor_avec_alpha
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_4.onglet_4_4_10_outils import (
    degrade_vertical,
    dessiner_tache,
    melanger,
    polygone,
)
from _4_Interface._4_3_Dessins._4_3_1_Icones._4_3_1_08_lune_avec_phase import (
    phase_lunaire,
)


# 1 -- Classe du ciel ----------------------------------------------------------


class Ciel:
    """
    Dessine le ciel de la scène : dégradé, soleil ou lune, et nuages.

    Le dégradé et l'astre sont fixes ; les nuages dérivent lentement et sont
    donc dessinés à part, à partir d'images conservées.
    """

    # Position de l'astre, d'où vient toute la lumière de la scène
    ASTRE_HAUT = (0.150, 0.165)
    ASTRE_BAS = (0.050, 0.330)

    def __init__(self, n_nuages: int = 4, graine: int | None = None):

        rng = random.Random(graine)

        self.nuages = [
            {
                "x": (i + rng.uniform(0.1, 0.7)) / n_nuages,
                "y": rng.uniform(0.07, 0.30),
                "largeur": rng.uniform(0.15, 0.27),
                # Traversée complète de la scène en 5 à 9 minutes
                "vitesse": 1 / rng.uniform(300, 540),
                "graine": rng.random(),
            }
            for i in range(n_nuages)
        ]

        self._images = []
        self._clef_images = None

    # 1.1 -- Dégradé et astre --------------------------------------------------

    def dessiner(self, painter: QPainter, rect: QRectF, theme) -> None:
        """Dessine la partie fixe du ciel."""

        painter.fillRect(
            rect,
            QBrush(
                degrade_vertical(
                    rect,
                    (0.0, theme.couleur("ciel_haut")),
                    (0.34, theme.couleur("ciel_milieu")),
                    (0.62, theme.couleur("ciel_bas")),
                    (1.0, theme.couleur("ciel_bas")),
                )
            ),
        )

        painter.save()
        painter.setClipRect(rect)

        self._dessiner_soleil(painter, rect, theme)
        self._dessiner_lune(painter, rect, theme)

        painter.restore()

    def _dessiner_soleil(self, painter: QPainter, rect: QRectF, theme) -> None:
        """Soleil qui monte de l'aube au plein jour, et redescend le soir."""

        jour, aube = theme.couleur("jour"), theme.couleur("aube")
        crepuscule = theme.couleur("crepuscule")
        couleur = theme.couleur("astre")
        rayon = min(rect.width(), rect.height()) * 0.043

        # Il apparaît avec l'aube, et s'efface en se couchant
        presence = min(1.0, aube + 2.5 * jour)

        if presence > 0:
            x, y = (
                bas + (haut - bas) * jour
                for bas, haut in zip(self.ASTRE_BAS, self.ASTRE_HAUT, strict=True)
            )
            halo = 9.0 - 3.0 * jour
            centre = QPointF(
                rect.left() + rect.width() * x, rect.top() + rect.height() * y
            )
            painter.setOpacity(presence)

            for facteur, alpha in ((halo, 70), (halo * 0.5, 85), (2.0, 120)):
                dessiner_tache(
                    painter,
                    centre,
                    rayon * facteur,
                    rayon * facteur,
                    _QColor_avec_alpha(couleur, alpha),
                )

            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(melanger(couleur, "#FFFFFF", 0.45))
            painter.drawEllipse(centre, rayon, rayon)

        # Le soleil couché éclaire encore l'horizon
        if crepuscule > 0:
            painter.setOpacity(crepuscule)
            dessiner_tache(
                painter,
                QPointF(rect.left() + rect.width() * 0.08, rect.center().y()),
                rect.width() * 0.55,
                rect.height() * 0.30,
                _QColor_avec_alpha(couleur, 150),
            )

        painter.setOpacity(1.0)

    def _dessiner_lune(self, painter: QPainter, rect: QRectF, theme) -> None:
        """Lune dans sa phase du jour."""

        nuit = theme.couleur("nuit")

        if nuit <= 0:
            return

        couleur = theme.couleur("astre")
        rayon = min(rect.width(), rect.height()) * 0.047

        painter.save()
        painter.setOpacity(nuit)
        painter.translate(
            rect.left() + rect.width() * self.ASTRE_HAUT[0],
            rect.top() + rect.height() * self.ASTRE_HAUT[1],
        )

        phase = phase_lunaire()
        eclairement = (1 - math.cos(2 * math.pi * phase)) / 2

        for facteur, alpha in ((5.5, 45), (2.4, 70)):
            dessiner_tache(
                painter,
                QPointF(0, 0),
                rayon * facteur,
                rayon * facteur,
                _QColor_avec_alpha(couleur, round(alpha * (0.35 + 0.65 * eclairement))),
            )

        # Disque sombre, à peine visible, puis partie éclairée. La lune qui
        # décroît est l'image en miroir de celle qui croît.
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(melanger(theme.couleur("ciel_haut"), couleur, 0.14))
        painter.drawEllipse(QPointF(0, 0), rayon, rayon)

        painter.rotate(-18)
        if phase > 0.5:
            painter.scale(-1, 1)

        angles = [math.radians(a) for a in range(-90, 91, 6)]
        limite = math.cos(2 * math.pi * phase)
        eclairee = polygone(
            *((rayon * math.cos(a), rayon * math.sin(a)) for a in angles),
            *(
                (rayon * limite * math.cos(a), rayon * math.sin(a))
                for a in reversed(angles)
            ),
        )
        painter.setBrush(couleur)
        painter.drawPolygon(eclairee)

        # Mers lunaires
        painter.setBrush(_QColor_avec_alpha(theme.couleur("ciel_bas"), 60))
        for x, y, r in ((0.30, -0.28, 0.20), (0.05, 0.10, 0.15), (0.46, 0.22, 0.12)):
            if x > limite * 0.9 + r:
                painter.drawEllipse(QPointF(x * rayon, y * rayon), r * rayon, r * rayon)

        painter.restore()

    # 1.2 -- Nuages ------------------------------------------------------------

    @staticmethod
    def _creer_nuage(largeur: int, graine: float, theme) -> QImage:
        """Crée l'image d'un nuage : boules fondues sur une base plate."""

        hauteur = max(1, round(largeur * 0.34))
        image = QImage(largeur, hauteur, QImage.Format.Format_ARGB32_Premultiplied)
        image.fill(Qt.GlobalColor.transparent)

        rng = random.Random(graine)
        boules = []
        n = 15

        for i in range(n):
            x = -1 + 2 * (i + 0.5) / n + rng.uniform(-0.05, 0.05)
            enveloppe = 1 - abs(x) ** 1.7
            r = largeur * (0.050 + 0.080 * enveloppe * rng.uniform(0.60, 1.15))
            boules.append((largeur * (0.5 + 0.36 * x), hauteur * 0.80 - r * 0.75, r))

        boules.sort(key=lambda boule: boule[1])

        painter = QPainter(image)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        for couleur, alpha, dx, dy, facteur in (
            (theme.couleur("nuage_ombre"), 120, 0.10, 0.22, 1.05),
            (theme.couleur("nuage"), 185, 0.0, 0.0, 1.0),
            (theme.couleur("nuage"), 150, -0.22, -0.28, 0.62),
        ):
            for x, y, r in boules:
                dessiner_tache(
                    painter,
                    QPointF(x + dx * r, y + dy * r),
                    r * facteur * 1.25,
                    r * facteur,
                    _QColor_avec_alpha(couleur, alpha),
                    coeur=0.30,
                )

        painter.end()

        return image

    def dessiner_nuages(
        self, painter: QPainter, rect: QRectF, theme, ratio: float = 1.0
    ) -> None:
        """Dessine les nuages à leur position du moment."""

        clef = (rect.width(), rect.height(), ratio, theme.signature())

        if clef != self._clef_images:
            self._images = []
            for nuage in self.nuages:
                largeur = min(rect.width(), rect.height() * 1.9) * nuage["largeur"]
                image = self._creer_nuage(
                    max(1, round(largeur * ratio)), nuage["graine"], theme
                )
                image.setDevicePixelRatio(ratio)
                self._images.append((largeur, image))
            self._clef_images = clef

        maintenant = time.monotonic()

        painter.save()
        painter.setClipRect(rect)
        painter.setOpacity(0.92 - 0.42 * theme.couleur("nuit"))

        for nuage, (largeur, image) in zip(self.nuages, self._images, strict=True):
            # Un nuage entre et sort toujours en dehors de la scène
            parcours = (nuage["x"] + maintenant * nuage["vitesse"]) % 1.0
            x = rect.left() - largeur + parcours * (rect.width() + largeur)
            dessiner_image_mobile(
                painter, QPointF(x, rect.top() + rect.height() * nuage["y"]), image
            )

        painter.restore()
