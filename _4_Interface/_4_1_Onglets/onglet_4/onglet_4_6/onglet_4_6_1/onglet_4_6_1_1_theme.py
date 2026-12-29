################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_1_Onglets/onglet_4/onglet_4_6/onglet_4_6_1                   #
# Onglet 4.6.1.1 – Thème du compteur de pays visités                           #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from _0_Utilitaires._0_2_fonctions_graphiques import interpoler_couleurs
from _0_Utilitaires._0_3_fonctions_utiles_pyqt6 import _QColor_avec_alpha
from _0_Utilitaires._0_15_dates import poids_moments
from _4_Interface._4_2_Style._4_2_1_style_principal import renvoyer_couleur_texte


# 1 -- Thème du widget ---------------------------------------------------------


class CompteurTheme:
    """
    Couleurs de la scène marine selon l'heure qu'il est.

    ``_PALETTE`` contient les couleurs du moment, ainsi que la part de chaque
    moment de la journée ('nuit', 'aube', 'jour' et 'crepuscule', somme = 1).
    """

    COULEURS = {
        "nuit": {
            "centre": "#232A52",
            "bord": "#12142B",
            "rim": "#B9C4E0",
            "fond": "#1A1F3D",
            "progression_debut": "#8A78C8",
            "progression_fin": "#C7B9F2",
            "cercle_tour": "#B9C4E0",
            "sable_debut": "#7E7A80",
            "sable_fin": "#A39C98",
            "ciel_haut": "#0D1230",
            "ciel_bas": "#2F3C70",
            "halo": "#9FB2E8",
            "nuage": "#3A4678",
            "mer_haut": "#3D6E9C",
            "mer_bas": "#0C2246",
            "ecume": "#A9C6E6",
            "verre": "#B9D2EE",
        },
        "aube": {
            "centre": "#FDE0B0",
            "bord": "#F3A66B",
            "rim": "#F7C88A",
            "fond": "#F2DAC0",
            "progression_debut": "#D98762",
            "progression_fin": "#F5C98D",
            "cercle_tour": "#F7C88A",
            "sable_debut": "#CBA478",
            "sable_fin": "#E6C69A",
            "ciel_haut": "#B9CBE4",
            "ciel_bas": "#FFDDB8",
            "halo": "#FFE3AE",
            "nuage": "#FFF0E2",
            "mer_haut": "#8CCBCB",
            "mer_bas": "#2F7396",
            "ecume": "#FFF3E4",
            "verre": "#6FA6A8",
        },
        "jour": {
            "centre": "#FFFCF2",
            "bord": "#FFF3D2",
            "rim": "#F0C452",
            "fond": "#E5EFF3",
            "progression_debut": "#C9902F",
            "progression_fin": "#F3D48C",
            "cercle_tour": "#FFCB61",
            "sable_debut": "#D2AC6C",
            "sable_fin": "#EFD398",
            "ciel_haut": "#A9DAF3",
            "ciel_bas": "#EFF8FB",
            "halo": "#FFFAE4",
            "nuage": "#FFFFFF",
            "mer_haut": "#6CD0E0",
            "mer_bas": "#1C74B0",
            "ecume": "#F4FEFF",
            "verre": "#5FA3A6",
        },
        "crepuscule": {
            "centre": "#F6B27C",
            "bord": "#D96A5C",
            "rim": "#F2914F",
            "fond": "#EFD4DE",
            "progression_debut": "#C85F5A",
            "progression_fin": "#F3A66F",
            "cercle_tour": "#F2914F",
            "sable_debut": "#B98A66",
            "sable_fin": "#D9AE84",
            "ciel_haut": "#8E86BC",
            "ciel_bas": "#FBBE9C",
            "halo": "#FFC38A",
            "nuage": "#F7C3B6",
            "mer_haut": "#8795BE",
            "mer_bas": "#28467E",
            "ecume": "#FFE0D2",
            "verre": "#7C87A6",
        },
    }

    def __init__(self):

        poids = poids_moments()

        # Mélange en RVB : entre l'orange du soir et le bleu de la nuit, un
        # mélange de teintes passerait par le vert ou le mauve
        self._PALETTE = {
            cle: interpoler_couleurs(
                {moment: self.COULEURS[moment][cle] for moment in poids},
                poids=poids,
                retour="qcolor",
                espace="rvb",
            )
            for cle in self.COULEURS["nuit"]
        } | poids

        # -- Ajout de la couleur du texte
        self._PALETTE["texte"] = renvoyer_couleur_texte(
            style=0, couleur=self._PALETTE["centre"].name()
        )
        # -- Ajout de la couleur de la piste
        self._PALETTE["piste"] = _QColor_avec_alpha(self._PALETTE["texte"], alpha=25)
