################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_1_Onglets/onglet_4/onglet_4_5                                #
# Onglet 4.5.2 – Mesures de la scène, et images gardées                        #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from __future__ import annotations

import math
import time
from collections.abc import Callable

from PyQt6.QtCore import QPointF, QRectF, QSizeF, Qt
from PyQt6.QtGui import QPainter, QPainterPath, QPixmap

from _4_Interface._4_1_Onglets.onglet_4.onglet_4_6.onglet_4_6_2.onglet_4_6_2_2_lumiere import (
    LumiereGardee,
)
from _4_Interface._4_3_Dessins._4_3_2_Mer._4_3_2_00_outils import translucide

# 1 -- Mesures de la scène -----------------------------------------------------


class Cadre:
    """
    Place de chaque chose dans la scène : le ciel, les champs et la poutre du temps.

    debut, fin : premier jour affiché, et lendemain du dernier, en nombre de jours
    (`date.toordinal`). Ils peuvent tomber entre deux jours pendant un changement de
    période.
    """

    # Hauteur pour laquelle les tailles sont données, en pixels
    HAUTEUR_REFERENCE = 427

    HAUTEUR_POUTRE = 42
    HAUTEUR_CHAMPS = 66

    # Arrondi des coins, comme celui des cartes du tableau de bord
    RAYON = 16

    # Place des distances, à gauche, et marge de droite
    MARGE_GAUCHE = 66
    MARGE_DROITE = 44

    def __init__(self, rect: QRectF, debut: float, fin: float) -> None:
        self.rect = rect
        self.debut = debut
        self.fin = max(fin, debut + 1)

        # Unité : un pixel, dans une scène de la hauteur de référence
        self.u = max(0.70, min(1.45, rect.height() / self.HAUTEUR_REFERENCE))
        self.poutre = QRectF(rect)
        self.poutre.setTop(rect.bottom() - self.HAUTEUR_POUTRE * self.u)
        self.y_sol = self.poutre.top()
        self.y_horizon = self.y_sol - self.HAUTEUR_CHAMPS * self.u

        self.gauche = rect.left() + self.MARGE_GAUCHE * self.u
        self.droite = rect.right() - self.MARGE_DROITE * self.u

        self.contour = QPainterPath()
        self.contour.addRoundedRect(rect, self.RAYON, self.RAYON)

    def x(self, jour: float) -> float:
        """Abscisse d'un jour, même hors de la période."""

        part = (jour - self.debut) / (self.fin - self.debut)
        return self.gauche + part * (self.droite - self.gauche)

    def x_borne(self, jour: float) -> float:
        """Abscisse d'un jour, ramené dans la période."""

        return max(self.gauche, min(self.droite, self.x(jour)))

    def y_altitude(self, altitude: float) -> float:
        """Ordonnée d'une altitude, de 0 au ras des champs à 1 au sommet."""

        haut = self.rect.top() + 20 * self.u
        bas = self.y_horizon - 4 * self.u
        return bas + (haut - bas) * altitude

    def y_crete(self, x: float) -> float:
        """Ordonnée du fond des champs, qui suit une légère pente."""

        t = (x - self.rect.left()) / self.rect.width()
        vague = 3.2 * math.sin(5.1 * t + 0.6) + 1.8 * math.sin(13 * t + 2)
        return self.y_horizon + vague * self.u

    def x_fond(self, x: float) -> float:
        """Abscisse, au fond des champs, d'une haie qui part de x à l'avant."""

        return x + (self.rect.center().x() - x) * 0.07


# 2 -- Images gardées ----------------------------------------------------------


class Images:
    """
    Garde en images les parties de la scène qui ne bougent pas.

    Une image est refaite si sa taille ou la lumière change. Pour que rien ne se
    fige, celles dont seule la lumière a changé sont refaites petit à petit.
    """

    # Temps accordé, à chaque affichage, pour refaire des images
    RETOUCHES_S = 0.012

    def __init__(self, palette: dict) -> None:
        self._gardees = {}
        self._servies = set()
        self._fin_retouches = 0.0

        # Indique si une image donnée depuis ``commencer`` a une ancienne lumière
        self.en_retard = False
        self.set_palette(palette)

    def set_palette(self, palette: dict) -> None:
        """Change les couleurs du moment."""

        self.palette = palette
        self.lumiere = LumiereGardee(palette)
        self.heure = tuple(
            round(palette[moment], 2)
            for moment in ("nuit", "aube", "jour", "crepuscule")
        )

    def commencer(self) -> None:
        """À appeler au début de chaque affichage."""

        self._fin_retouches = time.perf_counter() + self.RETOUCHES_S
        self.en_retard = False

    def oublier_inutiles(self, famille: str) -> None:
        """Retire les images d'une famille qui n'ont pas servi depuis peu."""

        for nom in [n for n in self._gardees if n[0] == famille]:
            if nom not in self._servies:
                del self._gardees[nom]
        self._servies.clear()

    def image(
        self,
        nom: tuple,
        taille: QSizeF,
        ratio: float,
        dessin: Callable[[QPainter], None],
        teinter: bool = False,
    ) -> QPixmap:
        """
        Donne une image, dessinée au besoin.

        nom : sa famille, puis ce dont elle dépend ;
        dessin : fonction qui la peint, à partir du coin en haut à gauche ;
        teinter : indique si elle est peinte en plein jour, et doit ensuite prendre
        la lumière du moment.
        """

        mesures = (round(taille.width(), 1), round(taille.height(), 1), ratio)
        anciennes, heure, image = self._gardees.get(nom, (None, None, None))
        self._servies.add(nom)
        if mesures == anciennes and heure == self.heure:
            return image
        if mesures == anciennes and time.perf_counter() > self._fin_retouches:
            self.en_retard = True
            return image

        image = QPixmap(
            max(1, math.ceil(taille.width() * ratio)),
            max(1, math.ceil(taille.height() * ratio)),
        )
        image.setDevicePixelRatio(ratio)
        image.fill(Qt.GlobalColor.transparent)
        crayon = QPainter(image)
        crayon.setRenderHint(QPainter.RenderHint.Antialiasing)
        crayon.setPen(Qt.PenStyle.NoPen)
        crayon.save()
        dessin(crayon)
        crayon.restore()
        if teinter:
            self._teinter(crayon, QRectF(QPointF(0, 0), taille))
        crayon.end()

        self._gardees[nom] = (mesures, self.heure, image)
        return image

    def _teinter(self, crayon: QPainter, zone: QRectF) -> None:
        """Couvre ce qui est peint de la couleur du soir ou de la nuit."""

        zone = zone.adjusted(-1, -1, 1, 1)
        crayon.setCompositionMode(QPainter.CompositionMode.CompositionMode_SourceAtop)
        rasante = self.palette["aube"] + self.palette["crepuscule"]
        for couleur, force in (
            ("#E88A5E", 0.16 * rasante),
            ("#16204A", 0.52 * self.palette["nuit"]),
        ):
            if force > 0.005:
                crayon.fillRect(zone, translucide(couleur, round(255 * force)))
