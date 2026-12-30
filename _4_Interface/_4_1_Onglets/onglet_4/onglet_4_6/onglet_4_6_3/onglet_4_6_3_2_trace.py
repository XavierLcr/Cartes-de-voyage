################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_1_Onglets/onglet_4/onglet_4_6/onglet_4_6_3                   #
# Onglet 4.6.3.2 – Tracé de la route : place des mois et des saisons           #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass

from PyQt6.QtCore import QPointF, QRectF

from _4_Interface._4_1_Onglets.onglet_4.onglet_4_6.onglet_4_6_3.onglet_4_6_3_1_calculs import (
    saison_du_mois,
)


# 1 -- Étape d'une saison ------------------------------------------------------


@dataclass(frozen=True)
class Etape:
    """Partie de la route qui traverse une saison, entière ou entamée."""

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

    Chaque saison commence par un espace, où se dresse sa borne. L'hiver peut
    être coupé en deux, au début et à la fin de l'année affichée.
    """

    # Espace en tête de saison et marge à droite, en largeurs de mois
    ESPACE = 0.76
    MARGE = 0.20

    # Hauteurs, en parts de celle de la carte
    PIED = 0.795
    ROUTE = (0.835, 0.957)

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
            len(self.mois) + self.ESPACE * len(suites) + self.MARGE
        )
        self.etapes, self._centres = [], []
        x = rect.left()
        for saison, rangs, place in suites:
            debut = x
            x += self.ESPACE * self.pas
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
                    debut - place * self.pas,
                    (3 + self.ESPACE) * self.pas,
                )
            )

        self.taille_badge = min(rect.height() * 0.088, self.pas * 0.84)

        # Les plus grands arbres se touchent à peine, sans cacher la plaque
        self.taille_arbre = min(rect.height() * 0.46, self.pas * 3.45)

    def y(self, part: float) -> float:
        """Ordonnée d'une hauteur donnée en part de celle de la carte."""

        return self.rect.top() + part * self.rect.height()

    def pied(self, rang: int) -> QPointF:
        """Pied de l'arbre d'un mois : un sur deux est un peu en retrait."""

        recul = 0.012 if rang % 2 else 0.0
        return QPointF(self._centres[rang], self.y(self.PIED - recul))

    def borne(self, etape: Etape) -> QPointF:
        """Pied de la borne d'une saison, juste après la limite."""

        return QPointF(
            etape.gauche + self.taille_badge * 0.58 + self.rect.height() * 0.014,
            self.y(0.808),
        )

    @property
    def plaque(self) -> QRectF:
        """Place de la plaque du total, accrochée à la première borne."""

        h = self.rect.height()
        return QRectF(
            self.borne(self.etapes[0]).x() + h * 0.022,
            self.y(0.070),
            min(self.rect.width() * 0.345, h * 0.62),
            h * 0.188,
        )

    def mois_sous(self, point: QPointF) -> int | None:
        """Rang du mois sous un point, ou None au-dessus des arbres."""

        if point.y() < self.y(self.PIED) - self.taille_arbre * 1.05:
            return None
        for rang, centre in enumerate(self._centres):
            if abs(point.x() - centre) <= self.pas / 2:
                return rang
        return None
