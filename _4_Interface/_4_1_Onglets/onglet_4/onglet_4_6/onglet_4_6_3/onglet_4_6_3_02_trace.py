################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_1_Onglets/onglet_4/onglet_4_6/onglet_4_6_3                   #
# Onglet 4.6.3.2 – Tracé du chemin : place des mois et des saisons             #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from __future__ import annotations

import math
from collections.abc import Sequence
from dataclasses import dataclass

from PyQt6.QtCore import QPointF, QRectF

from _4_Interface._4_1_Onglets.onglet_4.onglet_4_6.onglet_4_6_3.onglet_4_6_3_01_calculs import (
    saison_du_mois,
)


# 1 -- Étape d'une saison ------------------------------------------------------


@dataclass(frozen=True)
class Etape:
    """Partie du chemin qui traverse une saison, entière ou entamée."""

    saison: str
    rangs: tuple  # places des mois dans l'année affichée
    gauche: float
    droite: float
    origine: float  # début de la saison entière, même si on ne la voit pas
    largeur: float  # largeur de la saison entière

    @property
    def cadre(self) -> tuple[float, float]:
        return self.gauche, self.droite - self.gauche


# 2 -- Tracé -------------------------------------------------------------------


class Trace:
    """
    Donne la place de chaque mois et de chaque saison dans la carte.

    Chaque saison commence par un petit espace, et la carte par un plus grand,
    où se dresse l'enseigne du total. Une saison peut être coupée en deux, au
    début et à la fin de l'année affichée.
    """

    # Espaces à l'entrée, en tête de saison et à la sortie, en largeurs de mois
    ENTREE = 0.95
    ESPACE = 0.34
    MARGE = 0.24

    # Hauteurs de l'arbre et du chemin, en parts de celle de la carte
    PIED = 0.800
    CHEMIN = 0.888
    DEMI_CHEMIN = 0.034

    def __init__(self, rect: QRectF, mois: Sequence[int]) -> None:
        self.rect = rect
        self.mois = tuple(mois)

        suites = []
        for rang, numero in enumerate(self.mois):
            saison, place = saison_du_mois(numero)
            if suites and suites[-1][0] == saison and place > 0:
                suites[-1][1].append(rang)
            else:
                suites.append((saison, [rang], place))

        self.pas = rect.width() / (
            len(self.mois) + self.ENTREE + self.ESPACE * (len(suites) - 1) + self.MARGE
        )
        self.etapes, self._centres = [], []
        x = rect.left()
        for saison, rangs, place in suites:
            debut = x
            x += (self.ESPACE if self.etapes else self.ENTREE) * self.pas
            premier = x
            for _ in rangs:
                self._centres.append(x + self.pas / 2)
                x += self.pas
            fin = rect.right() if len(self._centres) == len(self.mois) else x
            self.etapes.append(
                Etape(
                    saison,
                    tuple(rangs),
                    debut,
                    fin,
                    premier - (place + self.ESPACE) * self.pas,
                    (3 + self.ESPACE) * self.pas,
                )
            )

        # Les plus grands arbres se touchent à peine, sans cacher l'enseigne
        self.taille_arbre = min(rect.height() * 0.46, self.pas * 3.45)

    def y(self, part: float) -> float:
        """Ordonnée d'une hauteur donnée en part de celle de la carte."""

        return self.rect.top() + part * self.rect.height()

    def pied(self, rang: int) -> QPointF:
        """Pied de l'arbre d'un mois : un sur deux est un peu en retrait."""

        recul = 0.012 if rang % 2 else 0.0
        return QPointF(self._centres[rang], self.y(self.PIED - recul))

    def y_chemin(self, x: float) -> float:
        """Milieu du chemin, qui ondule doucement d'un bout à l'autre."""

        t = (x - self.rect.left()) / self.rect.width()
        return self.y(self.CHEMIN + 0.0095 * math.sin(math.tau * 2.3 * t + 0.6))

    def y_bord_du_chemin(self, x: float) -> float:
        """Ordonnée où commence l'herbe du chemin, côté paysage."""

        h = self.rect.height()
        return self.y_chemin(x) - (1.18 * self.DEMI_CHEMIN + 0.008) * h

    @property
    def epaisseur_limite(self) -> float:
        """Épaisseur du filet qui sépare deux saisons."""

        return max(2.0, self.rect.height() * 0.0105)

    @property
    def enseigne(self) -> QRectF:
        """Place de la planche du total, suspendue à l'entrée du chemin."""

        h = self.rect.height()
        return QRectF(
            self.rect.left() + h * 0.098,
            self.y(0.108),
            min(self.rect.width() * 0.285, h * 0.51),
            h * 0.195,
        )

    def mois_sous(self, point: QPointF) -> int | None:
        """Rang du mois sous un point, ou None au-dessus des arbres."""

        if point.y() < self.y(self.PIED) - self.taille_arbre * 1.05:
            return None
        for rang, centre in enumerate(self._centres):
            if abs(point.x() - centre) <= self.pas / 2:
                return rang
        return None
