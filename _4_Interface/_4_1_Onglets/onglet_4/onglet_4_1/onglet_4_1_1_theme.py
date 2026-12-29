################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_1_Onglets/onglet_4/onglet_4_1                                #
# Onglet 4.1.1 – Couleurs et matières de la passerelle                         #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from functools import lru_cache

from PyQt6.QtCore import QPointF, QRectF
from PyQt6.QtGui import QColor, QConicalGradient, QLinearGradient, QPainter

from _0_Utilitaires._0_3_fonctions_utiles_pyqt6 import _trouver_police_disponible
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_4.onglet_4_4_10_outils import (
    POLICES,
    degrade_vertical,
    melanger,
)

LISSAGE = (
    QPainter.RenderHint.Antialiasing
    | QPainter.RenderHint.TextAntialiasing
    | QPainter.RenderHint.SmoothPixmapTransform
)


@lru_cache(maxsize=None)
def police_marine() -> str:
    """Police à empattements de la carte et des instruments."""

    return _trouver_police_disponible(POLICES)


# 1 -- Continents --------------------------------------------------------------


# Encre de chaque continent, d'ouest en est comme sur la carte
COULEURS = {
    "North America": "#2F60C4",
    "South America": "#2E8B57",
    "Europe": "#7D4BAA",
    "Africa": "#CC841C",
    "Asia": "#BF433B",
    "Oceania": "#0F838C",
    "Antarctica": "#6E8299",
}


# 2 -- Carte marine ------------------------------------------------------------


MER_BORD, MER_CENTRE = "#8DB4C8", "#ABCBD9"
HAUTS_FONDS = "#EDF8FA"
TERRE = "#F5F1E6"

ENCRE = "#1F3247"
ENCRE_DISCRETE = "#52677C"
PORCELAINE, PORCELAINE_OMBRE = "#FCFBF7", "#DCE0E0"


def couleur_terre(continent: str, part: float) -> QColor:
    """Aquarelle des terres : plus soutenue quand la part visitée augmente."""

    return melanger(TERRE, COULEURS[continent], 0.4 + 0.32 * part**0.9)


def couleur_littoral(continent: str, part: float) -> QColor:
    """Trait de côte, à l'encre du continent."""

    return melanger(melanger(COULEURS[continent], ENCRE, 0.35), TERRE, 0.3 - 0.3 * part)


# 3 -- Laque et laiton ---------------------------------------------------------


LAQUE_CLAIRE, LAQUE, LAQUE_SOMBRE = "#3B7F93", "#235C70", "#163F50"
LAITON_CLAIR, LAITON, LAITON_SOMBRE = "#FBE7B2", "#CFA24C", "#76521D"
CONTOUR_LAITON = "#4A3414"

# Largeur du cadre de laiton de la carte
MONTURE = 5.0

# Texte gravé sur la laque
IVOIRE, IVOIRE_DISCRET = "#FFF6DD", "#C6D8DC"


def laiton_tourne(centre: QPointF) -> QConicalGradient:
    """Laiton d'une pièce ronde, aux reflets opposés."""

    metal = QConicalGradient(centre, 60)
    for position, couleur in (
        (0.0, LAITON_CLAIR),
        (0.13, LAITON),
        (0.36, LAITON_SOMBRE),
        (0.5, "#EBCB84"),
        (0.64, LAITON_SOMBRE),
        (0.87, LAITON),
        (1.0, LAITON_CLAIR),
    ):
        metal.setColorAt(position, QColor(couleur))

    return metal


def laiton_poli(rect: QRectF) -> QLinearGradient:
    """Laiton d'une barre ou d'un cadre, éclairé par le haut."""

    return degrade_vertical(
        rect,
        (0.0, LAITON),
        (0.25, LAITON_CLAIR),
        (0.55, LAITON),
        (1.0, LAITON_SOMBRE),
    )
