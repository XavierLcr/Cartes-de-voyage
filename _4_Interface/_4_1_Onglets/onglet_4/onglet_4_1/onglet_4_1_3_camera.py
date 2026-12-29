################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_1_Onglets/onglet_4/onglet_4_1                                #
# Onglet 4.1.3 – Caméra : cadrage, zoom et vols au-dessus de la carte          #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


import math
from collections.abc import Callable

from _4_Interface._4_1_Onglets.onglet_4.onglet_4_1.onglet_4_1_2_geographie import (
    PERIODE,
    POLE,
)
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_7.onglet_4_7_2_mappemonde import (
    projeter_planisphere,
)

ZOOM_MAX = 14.0

# Vue du monde : le centre évite de couper la Sibérie et les latitudes gardées
# vont du Spitzberg au cap Horn.
_X_MONDE, _Y_NORD = projeter_planisphere([11.0], [78.0])[0].tolist()
_Y_SUD = float(projeter_planisphere([11.0], [-57.0])[0, 1])


# 1 -- Caméra ------------------------------------------------------------------


class Camera:
    """Point visé et zoom, en coordonnées du monde.

    Horizontalement le monde est cyclique ; verticalement la vue s'arrête aux
    pôles.
    """

    def __init__(self):
        self.largeur, self.hauteur = 1.0, 1.0
        self.x, self.y, self.zoom = self.vue_monde()

    # 1.1 -- Cadrage -----------------------------------------------------------

    @staticmethod
    def vue_monde() -> tuple[float, float, float]:
        """Vue du monde entier : point visé et zoom."""

        return _X_MONDE, (_Y_NORD + _Y_SUD) / 2, 1.0

    def _echelle_monde(self) -> float:
        """Pixels par unité du monde au zoom 1."""

        return min(self.largeur / PERIODE, self.hauteur / (_Y_SUD - _Y_NORD))

    @property
    def echelle(self) -> float:
        """Pixels par unité du monde."""

        return self._echelle_monde() * self.zoom

    def redimensionner(self, largeur: float, hauteur: float) -> None:
        """Adapte le cadrage à la taille de l'écran."""

        self.largeur, self.hauteur = max(1.0, largeur), max(1.0, hauteur)
        self.contraindre()

    def contraindre(self) -> None:
        """Ramène la vue dans le monde et entre les pôles."""

        self.zoom = max(1.0, min(ZOOM_MAX, self.zoom))
        self.x = (self.x + PERIODE / 2) % PERIODE - PERIODE / 2

        libre = max(0.0, POLE - self.hauteur / (2 * self.echelle))
        self.y = max(-libre, min(libre, self.y))

    def vue_zone(
        self, x_1: float, x_2: float, y_1: float, y_2: float
    ) -> tuple[float, float, float]:
        """Vue cadrant au mieux un rectangle donné en coordonnées du monde."""

        echelle = min(self.largeur / (x_2 - x_1), self.hauteur / (y_2 - y_1))

        return (
            (x_1 + x_2) / 2,
            (y_1 + y_2) / 2,
            max(1.0, min(ZOOM_MAX, echelle / self._echelle_monde())),
        )

    # 1.2 -- Déplacements ------------------------------------------------------

    def glisser(self, dx: float, dy: float) -> None:
        """Fait suivre à la carte un déplacement en pixels."""

        self.x -= dx / self.echelle
        self.y -= dy / self.echelle
        self.contraindre()

    def zoomer(self, zoom: float, x_ecran: float, y_ecran: float) -> None:
        """Change le zoom en gardant le même lieu sous le point de l'écran."""

        dx, dy = x_ecran - self.largeur / 2, y_ecran - self.hauteur / 2
        x, y = self.x + dx / self.echelle, self.y + dy / self.echelle

        self.zoom = max(1.0, min(ZOOM_MAX, zoom))
        self.x, self.y = x - dx / self.echelle, y - dy / self.echelle
        self.contraindre()

    def placer(self, x: float, y: float, zoom: float) -> None:
        """Place la caméra sur une vue."""

        self.x, self.y, self.zoom = x, y, zoom
        self.contraindre()

    # 1.3 -- Vol ---------------------------------------------------------------

    def preparer_vol(
        self, vue: tuple[float, float, float]
    ) -> tuple[float, Callable[[float], tuple[float, float, float]]]:
        """Prépare un vol fluide vers une vue.

        La caméra prend de la hauteur, avance puis redescend, d'après la
        méthode de van Wijk et Nuij (2003). Renvoie la durée en millisecondes
        et la fonction donnant la vue pour un avancement entre 0 et 1.
        """

        x_0, y_0 = self.x, self.y
        dx = (vue[0] - x_0 + PERIODE / 2) % PERIODE - PERIODE / 2
        dy = vue[1] - y_0

        # Largeur du monde visible au départ et à l'arrivée
        unite = self.largeur / self._echelle_monde()
        w_0, w_1 = unite / self.zoom, unite / vue[2]
        distance = math.hypot(dx, dy)

        if distance < 1e-6 * w_0:
            longueur = abs(math.log(w_1 / w_0)) / math.sqrt(2)

            def position(t: float) -> tuple[float, float, float]:
                return x_0 + dx * t, y_0 + dy * t, unite / (w_0 * (w_1 / w_0) ** t)

        else:

            def hauteur(w: float, signe: int) -> float:
                b = (w_1**2 - w_0**2 + signe * 4 * distance**2) / (4 * w * distance)
                return -math.asinh(b)

            r_0, r_1 = hauteur(w_0, 1), hauteur(w_1, -1)
            longueur = (r_1 - r_0) / math.sqrt(2)

            def position(t: float) -> tuple[float, float, float]:
                r = r_0 + (r_1 - r_0) * t
                part = (
                    w_0
                    / (2 * distance)
                    * (math.cosh(r_0) * math.tanh(r) - math.sinh(r_0))
                )
                w = w_0 * math.cosh(r_0) / math.cosh(r)
                return x_0 + dx * part, y_0 + dy * part, unite / w

        return max(320.0, min(1100.0, 420.0 * abs(longueur))), position
