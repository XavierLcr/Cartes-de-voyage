################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_1_Onglets/onglet_4/onglet_4_4                                #
# Onglet 4.4.5 – Classe du sol                                                 #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


import math
import random

from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import QPainter, QPen

from _0_Utilitaires._0_3_fonctions_utiles_pyqt6 import _QColor_avec_alpha
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_4.onglet_4_4_10_outils import (
    degrade_vertical,
    dessiner_tache,
    melanger,
    polygone,
)


# 1 -- Classe du sol -----------------------------------------------------------


class Sol:
    """
    Dessine l'esplanade du temple, dallée de marbre et bordée de verdure.

    Toutes les lignes fuient vers un même point, que les blocs de marbre
    utilisent aussi. La profondeur z vaut 1 au bord inférieur de la scène et
    augmente vers l'horizon : à la profondeur z, tout est z fois plus petit.
    """

    # Hauteur du point de fuite au-dessus du sol, en part de la hauteur du sol
    HAUTEUR_FUITE = 0.45

    # Dimensions d'une dalle au premier plan
    LARGEUR_DALLE = 0.145  # en part de la largeur de la scène
    PROFONDEUR_DALLE = 0.19  # en unités de profondeur

    # Part du sol occupée par la verdure, le long de l'horizon
    PART_VERDURE = 0.115

    def __init__(
        self,
        proportion_hauteur: float = 0.40,
        largeur_voie: float = 0.205,
        pied_temple: float = 1 / 3,
    ):
        """
        largeur_voie : largeur de la voie centrale au pied du temple.
        pied_temple : position du pied du temple dans la hauteur du sol.
        """

        self.proportion_hauteur = proportion_hauteur
        self.largeur_voie = largeur_voie
        self.pied_temple = pied_temple

    # 1.1 -- Géométrie ---------------------------------------------------------

    def rect_sol(self, rect_scene: QRectF) -> QRectF:
        """Renvoie la zone occupée par le sol."""

        hauteur = rect_scene.height() * self.proportion_hauteur

        return QRectF(
            rect_scene.left(),
            rect_scene.bottom() - hauteur,
            rect_scene.width(),
            hauteur,
        )

    def point_fuite(self, rect_scene: QRectF) -> QPointF:
        """Point vers lequel fuient toutes les lignes de la scène."""

        rect = self.rect_sol(rect_scene)

        return QPointF(
            rect.center().x(), rect.top() - rect.height() * self.HAUTEUR_FUITE
        )

    def _projeter(self, rect: QRectF, x: float, z: float) -> tuple[float, float]:
        """
        Place un point du sol dans la scène.

        x : écart au centre, mesuré au premier plan, en part de la largeur.
        """

        y_fuite = rect.top() - rect.height() * self.HAUTEUR_FUITE

        return (
            rect.center().x() + rect.width() * x / z,
            y_fuite + (rect.bottom() - y_fuite) / z,
        )

    def _profondeur(self, part: float) -> float:
        """Profondeur z à une hauteur donnée du sol (0 = horizon, 1 = bas)."""

        return (1 + self.HAUTEUR_FUITE) / (part + self.HAUTEUR_FUITE)

    # 1.2 -- Dallage -----------------------------------------------------------

    def _dessiner_dalles(self, painter: QPainter, rect: QRectF, theme) -> None:
        """Dessine les dalles, en quinconce de part et d'autre de la voie."""

        claire = theme.couleur("pierre_claire")
        foncee = theme.couleur("pierre_foncee")
        brume = theme.couleur("ciel_bas")
        joint = melanger(foncee, "#2E2A28", 0.18)
        lumiere = melanger(claire, "#FFFFFF", 0.55)

        z_fin = self._profondeur(self.PART_VERDURE)
        demi_voie = self.largeur_voie / 2 * self._profondeur(self.pied_temple)

        rng = random.Random(18)
        rangee = 0
        z = 1.0

        while z < z_fin:
            z_suivant = min(z_fin, z + self.PROFONDEUR_DALLE)
            eloignement = (z - 1) / (z_fin - 1)
            bord = 0.5 * z_suivant + self.LARGEUR_DALLE
            decalage = self.LARGEUR_DALLE / 2 if rangee % 2 else 0.0

            # Voie centrale en trois dalles, puis dalles courantes à l'extérieur
            limites = [-demi_voie, -demi_voie / 3, demi_voie / 3, demi_voie]
            x = demi_voie + self.LARGEUR_DALLE - decalage
            while x < bord + self.LARGEUR_DALLE:
                limites.append(x)
                limites.insert(0, -x)
                x += self.LARGEUR_DALLE

            for x_1, x_2 in zip(limites, limites[1:]):
                dans_voie = abs(x_1 + x_2) / 2 < demi_voie
                teinte = melanger(claire, foncee, rng.uniform(0.02, 0.26))

                # La voie sacrée est taillée dans un marbre plus clair
                if dans_voie:
                    teinte = melanger(teinte, "#FFFFFF", 0.24)

                teinte = melanger(teinte, brume, 0.22 * eloignement)

                bas_1, bas_2 = (self._projeter(rect, x, z) for x in (x_1, x_2))
                haut_1, haut_2 = (
                    self._projeter(rect, x, z_suivant) for x in (x_1, x_2)
                )

                painter.setPen(
                    QPen(_QColor_avec_alpha(joint, round(150 - 85 * eloignement)), 0.9)
                )
                painter.setBrush(teinte)
                painter.drawPolygon(polygone(haut_1, haut_2, bas_2, bas_1))

                # Arêtes éclairées, sous le joint du fond et le long du gauche
                painter.setPen(
                    QPen(
                        _QColor_avec_alpha(lumiere, round(120 - 70 * eloignement)), 0.8
                    )
                )
                painter.drawPolyline(
                    polygone(
                        (haut_2[0], haut_2[1] + 1.0),
                        (haut_1[0] + 1.0, haut_1[1] + 1.0),
                        (bas_1[0] + 1.0, bas_1[1]),
                    )
                )

            z = z_suivant
            rangee += 1

        # Bandes de marbre bleuté qui bordent la voie
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(_QColor_avec_alpha(theme.couleur("bleu"), 120))
        epaisseur = 0.013
        for cote in (-1, 1):
            painter.drawPolygon(
                polygone(
                    self._projeter(rect, cote * (demi_voie - epaisseur / 2), z_fin),
                    self._projeter(rect, cote * (demi_voie + epaisseur / 2), z_fin),
                    self._projeter(rect, cote * (demi_voie + epaisseur / 2), 0.98),
                    self._projeter(rect, cote * (demi_voie - epaisseur / 2), 0.98),
                )
            )

    # 1.3 -- Verdure -----------------------------------------------------------

    def _dessiner_verdure(self, painter: QPainter, rect: QRectF, theme) -> None:
        """Dessine la bande d'herbe du fond et sa bordure de pierre."""

        herbe = theme.couleur("herbe")
        bande = QRectF(
            rect.left(), rect.top(), rect.width(), rect.height() * self.PART_VERDURE
        )

        painter.fillRect(
            bande,
            degrade_vertical(
                bande,
                (0.0, melanger(herbe, theme.couleur("ciel_bas"), 0.35)),
                (0.45, herbe),
                (1.0, melanger(herbe, "#26301C", 0.22)),
            ),
        )

        # Brins d'herbe
        rng = random.Random(7)
        for _ in range(math.ceil(rect.width() / 2.2)):
            x = rng.uniform(bande.left(), bande.right())
            y = bande.top() + bande.height() * rng.uniform(0.15, 1.0)
            hauteur = bande.height() * rng.uniform(0.10, 0.24)
            brin = melanger(herbe, rng.choice(("#22301C", "#F0EFB4")), 0.28)
            painter.setPen(QPen(brin, 0.7))
            painter.drawLine(
                QPointF(x, y), QPointF(x + rng.uniform(-1.4, 1.4), y - hauteur)
            )

        # Bordure : dessus éclairé, face avant, ombre sur les dalles
        claire = theme.couleur("pierre_claire")
        foncee = theme.couleur("pierre_foncee")
        epaisseur = max(1.6, rect.height() * 0.016)

        for y, hauteur, couleur in (
            (bande.bottom() - epaisseur, epaisseur, melanger(claire, "#FFFFFF", 0.5)),
            (bande.bottom(), epaisseur * 1.1, melanger(claire, foncee, 0.45)),
        ):
            painter.fillRect(QRectF(rect.left(), y, rect.width(), hauteur), couleur)

        ombre = QRectF(
            rect.left(), bande.bottom() + epaisseur * 1.1, rect.width(), epaisseur * 2
        )
        painter.fillRect(
            ombre,
            degrade_vertical(
                ombre,
                (0.0, _QColor_avec_alpha(melanger(foncee, "#1E1C22", 0.6), 80)),
                (1.0, _QColor_avec_alpha(foncee, 0)),
            ),
        )

    # 1.4 -- Margelle d'un arbre -----------------------------------------------

    def dessiner_margelle(
        self, painter: QPainter, centre: QPointF, rayon: float, theme
    ) -> None:
        """Dessine le muret rond et la terre d'un arbre planté dans le dallage."""

        claire = theme.couleur("pierre_claire")
        foncee = theme.couleur("pierre_foncee")
        aplati = 0.27
        muret = rayon * 0.17

        dessiner_tache(
            painter,
            centre + QPointF(rayon * 0.18, muret * 1.1),
            rayon * 1.28,
            rayon * aplati * 1.45,
            _QColor_avec_alpha(melanger(foncee, "#1B1920", 0.75), 120),
            coeur=0.45,
        )

        # Face du muret, du haut à gauche éclairé vers la droite dans l'ombre
        face = QRectF(centre.x() - rayon, centre.y(), 2 * rayon, muret)
        painter.setPen(QPen(melanger(foncee, "#2E2A28", 0.25), 0.8))
        teinte_face = melanger(claire, foncee, 0.40)
        painter.setBrush(teinte_face)
        painter.drawEllipse(centre + QPointF(0, muret), rayon, rayon * aplati)
        painter.fillRect(face, teinte_face)

        # Joints des pierres, resserrés vers les bords
        painter.setPen(
            QPen(_QColor_avec_alpha(melanger(foncee, "#2E2A28", 0.3), 170), 0.8)
        )
        for i in range(1, 9):
            angle = math.pi * i / 9
            x = centre.x() + rayon * math.cos(angle)
            y = centre.y() + rayon * aplati * math.sin(angle)
            painter.drawLine(QPointF(x, y), QPointF(x, y + muret))

        # Dessus du muret, puis terre
        painter.setPen(QPen(melanger(foncee, "#2E2A28", 0.15), 0.7))
        painter.setBrush(melanger(claire, "#FFFFFF", 0.42))
        painter.drawEllipse(centre, rayon, rayon * aplati)

        terre = melanger(theme.couleur("herbe"), "#6B4A33", 0.62)
        painter.setBrush(terre)
        painter.drawEllipse(centre, rayon * 0.80, rayon * aplati * 0.76)

    # 1.5 -- Dessin principal --------------------------------------------------

    def dessiner(self, painter: QPainter, rect_scene: QRectF, theme) -> None:
        """Dessine l'ensemble du sol."""

        rect = self.rect_sol(rect_scene)

        painter.save()
        painter.setClipRect(rect)

        painter.fillRect(rect, theme.couleur("pierre_claire"))
        self._dessiner_dalles(painter, rect, theme)
        self._dessiner_verdure(painter, rect, theme)

        # Premier plan légèrement assombri, pour asseoir les blocs de marbre
        sombre = melanger(theme.couleur("pierre_foncee"), "#1E1C22", 0.45)
        painter.fillRect(
            rect,
            degrade_vertical(
                rect,
                (0.0, _QColor_avec_alpha(sombre, 0)),
                (0.45, _QColor_avec_alpha(sombre, 0)),
                (1.0, _QColor_avec_alpha(sombre, 80)),
            ),
        )

        painter.restore()
