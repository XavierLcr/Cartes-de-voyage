################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_3_Dessins/_4_3_4_Transports/_4_3_4_2_avion                   #
# 4.3.4.2 – Avion                                                              #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from PyQt6.QtCore import QPointF
from PyQt6.QtGui import QPainter

from _4_Interface._4_3_Dessins._4_3_4_Transports._4_3_4_2_avion import (
    _4_3_4_2_2_avion_ligne,
    _4_3_4_2_3_dassault_rafale,
)


# 1 -- Dictionnaire des fonctions de dessin des avions -------------------------


_AVIONS_MODELES = {
    "ligne": _4_3_4_2_2_avion_ligne._dessiner_avion_ligne,
    "rafale": _4_3_4_2_3_dassault_rafale._dessiner_rafale,
}


# 2 -- Classe de gestion de l'avion --------------------------------------------


class Avion:
    """
    Avion vu de dessus, dont les feux clignotent.

    Sa position et son orientation sont fournies à chaque dessin.
    """

    # Clignotement, en secondes : deux éclats rapides à chaque cycle.
    PERIODE_CLIGNOTEMENT = 2.0
    ECLATS = ((0.00, 0.10), (0.22, 0.32))

    def __init__(self, avion: str = "ligne", taille: float = 42.0) -> None:

        self._dessin = _AVIONS_MODELES[avion]
        self.taille = taille
        self._temps_animation = 0.0

    def animer(self, delta_s: float) -> None:
        """Fait avancer le clignotement des feux."""

        self._temps_animation += delta_s

    def _lumieres_allumees(self) -> bool:
        """Indique si les feux sont dans un moment d'éclat."""
        phase = self._temps_animation % self.PERIODE_CLIGNOTEMENT
        return any(debut <= phase < fin for debut, fin in self.ECLATS)

    def dessiner(
        self,
        painter: QPainter,
        position: QPointF,
        rotation: float = 0.0,
        echelle: float = 1.0,
        feux: bool = True,
        **kwargs,
    ) -> None:
        """
        Dessine l'avion à la position donnée, tourné de `rotation` degrés. `feux` à
        False masque ses éclats lumineux.
        """

        self._dessin(
            painter=painter,
            centre=position,
            taille=self.taille * echelle,
            rotation=rotation,
            lumieres=feux and self._lumieres_allumees(),
            **kwargs,
        )
