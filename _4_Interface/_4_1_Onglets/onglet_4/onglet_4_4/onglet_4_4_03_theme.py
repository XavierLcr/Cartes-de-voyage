################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_1_Onglets/onglet_4/onglet_4_4                                #
# Onglet 4.4.3 – Classe du thème                                               #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from PyQt6.QtGui import QColor

from _0_Utilitaires._0_2_fonctions_graphiques import interpoler_couleurs
from _0_Utilitaires._0_15_dates import poids_moments


# 1 -- Classe du thème ---------------------------------------------------------


class ThemeLeveeDrapeaux:
    """
    Gère l'ensemble des couleurs de la scène selon le moment de la journée.
    """

    def __init__(
        self,
        latitude: float | None = None,
        longitude: float | None = None,
    ):

        self.latitude = latitude
        self.longitude = longitude

        self._PALETTE = {
            "nuit": {
                "ciel_haut": "#11182F",
                "ciel_milieu": "#26365B",
                "ciel_bas": "#55698A",
                "montagne_loin": "#39445E",
                "montagne_proche": "#252D42",
                "pierre_claire": "#85878B",
                "pierre_foncee": "#55585E",
                "titre_couleur": "#E4E8EF",
                "astre": "#F6F2DF",
                "nuage": "#4A5B84",
                "nuage_ombre": "#26325A",
                "herbe": "#35483F",
                "bleu": "#34466C",
                "rouge": "#6B3D3B",
                "dore": "#C79E4E",
                "voile": "#0B1330",
            },
            "aube": {
                "ciel_haut": "#718AB5",
                "ciel_milieu": "#C49AA1",
                "ciel_bas": "#F1C6A0",
                "montagne_loin": "#9B8990",
                "montagne_proche": "#716C72",
                "pierre_claire": "#C1B4A8",
                "pierre_foncee": "#8C8179",
                "titre_couleur": "#37303D",
                "astre": "#FFE9BF",
                "nuage": "#FBE3D2",
                "nuage_ombre": "#C99FA6",
                "herbe": "#8C8F6A",
                "bleu": "#5C7292",
                "rouge": "#A8604E",
                "dore": "#D3A34C",
                "voile": "#B5776F",
            },
            "jour": {
                "ciel_haut": "#78BCE5",
                "ciel_milieu": "#A9D7EF",
                "ciel_bas": "#DDEEF5",
                "montagne_loin": "#9CAEB2",
                "montagne_proche": "#77898A",
                "pierre_claire": "#D6D2C9",
                "pierre_foncee": "#A29D94",
                "titre_couleur": "#405563",
                "astre": "#FFF6D2",
                "nuage": "#FFFFFF",
                "nuage_ombre": "#C6DAE6",
                "herbe": "#93A468",
                "bleu": "#4E7499",
                "rouge": "#B0614A",
                "dore": "#D6A840",
                "voile": "#FFFFFF",
            },
            "crepuscule": {
                "ciel_haut": "#515B88",
                "ciel_milieu": "#B06F7E",
                "ciel_bas": "#EEA275",
                "montagne_loin": "#88717C",
                "montagne_proche": "#5E5261",
                "pierre_claire": "#B69E94",
                "pierre_foncee": "#7F6D69",
                "titre_couleur": "#F0E1D8",
                "astre": "#FFD7A0",
                "nuage": "#F3B49B",
                "nuage_ombre": "#8E6482",
                "herbe": "#6F6B58",
                "bleu": "#4B557F",
                "rouge": "#94493F",
                "dore": "#CC9444",
                "voile": "#43294F",
            },
        }

        # Force du voile posé sur la végétation, dont les couleurs sont fixes
        self._FORCE_VOILE = {
            "nuit": 0.50,
            "aube": 0.16,
            "jour": 0.0,
            "crepuscule": 0.32,
        }

        self._TEINTES = {}
        self.actualiser()

    def actualiser(self) -> None:
        """Actualise toutes les couleurs de la scène."""

        poids = poids_moments(latitude=self.latitude, longitude=self.longitude)

        self._TEINTES = {
            cle: interpoler_couleurs(
                couleurs={moment: self._PALETTE[moment][cle] for moment in poids},
                poids=poids,
                retour="qcolor",
                espace="rvb",
            )
            for cle in self._PALETTE["nuit"]
        }

        # Titre : clair sur un ciel sombre, foncé sur un ciel clair. Mélanger les
        # deux donnerait un gris illisible pendant les transitions.
        sombre = poids["nuit"] + poids["crepuscule"] > 0.5
        moments = ("nuit", "crepuscule") if sombre else ("jour", "aube")
        self._TEINTES["titre_couleur"] = interpoler_couleurs(
            couleurs=[self._PALETTE[moment]["titre_couleur"] for moment in moments],
            poids=[poids[moment] for moment in moments],
            retour="qcolor",
            espace="rvb",
        )

        self._TEINTES |= poids

        self._TEINTES["force_voile"] = sum(
            self._FORCE_VOILE[moment] * part for moment, part in poids.items()
        )

    def couleur(self, cle: str) -> QColor:
        """Renvoie une couleur du thème."""

        return self._TEINTES[cle]

    def signature(self) -> tuple:
        """Résume les couleurs actuelles, pour savoir si le décor a changé."""

        return tuple(
            teinte.rgba() if isinstance(teinte, QColor) else round(teinte, 2)
            for teinte in self._TEINTES.values()
        )
