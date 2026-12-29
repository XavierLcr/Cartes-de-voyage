################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_1_Onglets/onglet_4/onglet_4_1                                #
# Onglet 4.1.1 – Couleurs du centre de contrôle                                #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from PyQt6.QtGui import QColor, QPainter

from _4_Interface._4_1_Onglets.onglet_4.onglet_4_4.onglet_4_4_10_outils import melanger

LISSAGE = (
    QPainter.RenderHint.Antialiasing
    | QPainter.RenderHint.TextAntialiasing
    | QPainter.RenderHint.SmoothPixmapTransform
)


# 1 -- Continents --------------------------------------------------------------


# Lumière de chaque continent, d'ouest en est comme sur la carte
LUMIERES = {
    "North America": "#5F8BFF",
    "South America": "#3BEB88",
    "Europe": "#B873FF",
    "Africa": "#FFC02E",
    "Asia": "#FF625C",
    "Oceania": "#2FDFF0",
    "Antarctica": "#D3E8FF",
}


# 2 -- Écran et pupitre --------------------------------------------------------


OCEAN_BORD, OCEAN_CENTRE = "#050918", "#0E1B47"
TERRE, LITTORAL = "#17224E", "#5C7ACB"
LUEUR = "#4C7DFF"
RESEAU = "#7F9BE6"

VITRE = "#04060D"
TEXTE = "#EAF1FF"
TEXTE_DISCRET = "#9FB0DA"
CYAN = "#58D6FF"


# 3 -- Couleurs selon les visites ----------------------------------------------


def couleur_terre(continent: str, part: float) -> QColor:
    """Couleur des terres : elles s'éclairent avec la part de pays visités."""

    # Assombrir la lumière plutôt que la mêler au bleu garde une teinte franche
    teinte, saturation, _, _ = QColor(LUMIERES[continent]).getHsvF()
    sombre = QColor.fromHsvF(teinte, min(1.0, 0.25 + saturation * 0.65), 0.36)
    clarte = QColor(LUMIERES[continent])

    return melanger(melanger(TERRE, sombre, 0.72), clarte, 0.45 * part**0.9)


def couleur_littoral(continent: str, part: float) -> QColor:
    """Couleur des côtes, plus vive que celle des terres."""

    return melanger(LITTORAL, LUMIERES[continent], 0.2 + 0.6 * part**0.6)
