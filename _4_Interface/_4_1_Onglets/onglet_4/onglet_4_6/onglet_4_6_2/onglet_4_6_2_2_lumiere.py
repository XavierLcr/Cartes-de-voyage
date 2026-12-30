################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_1_Onglets/onglet_4/onglet_4_6/onglet_4_6_2                   #
# Onglet 4.6.2.2 – Lumière du moment                                           #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from PyQt6.QtGui import QColor

from _4_Interface._4_3_Dessins._4_3_2_Mer._4_3_2_00_outils import melanger

# 1 -- Lumière du moment -------------------------------------------------------


class Lumiere:
    """Donne à une couleur de plein jour la lumière de l'heure qu'il est."""

    def __init__(self, palette: dict) -> None:
        self._nuit = palette["nuit"]
        self._rasante = palette["aube"] + palette["crepuscule"]

    def __call__(self, couleur: QColor | str) -> QColor:
        couleur = melanger(couleur, "#E88A5E", 0.16 * self._rasante)
        return melanger(couleur, "#16204A", 0.52 * self._nuit)

    def toile(self, couleur: QColor | str) -> QColor:
        """
        Lumière sur une voile ou un fanion : la lune les éclaire davantage, pour
        que le nombre qu'ils portent se lise aussi la nuit.
        """

        couleur = melanger(couleur, "#E88A5E", 0.12 * self._rasante)
        return melanger(couleur, "#5C74B4", 0.30 * self._nuit)


class LumiereGardee(Lumiere):
    """
    Même lumière, pour les décors aux milliers de touches de couleur.

    Chaque teinte n'est calculée qu'une fois. La couleur renvoyée est partagée :
    il ne faut pas la modifier.
    """

    def __init__(self, palette: dict) -> None:
        super().__init__(palette)
        self._teintes = {}

    def __call__(self, couleur: QColor | str) -> QColor:
        cle = couleur if isinstance(couleur, str) else couleur.rgba()
        if cle not in self._teintes:
            self._teintes[cle] = super().__call__(couleur)
        return self._teintes[cle]
