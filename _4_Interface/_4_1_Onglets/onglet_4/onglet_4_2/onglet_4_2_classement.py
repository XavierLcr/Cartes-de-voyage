################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_1_Onglets/onglet_4/onglet_4_2                                #
# Onglet 4.2 – Classement des pays les plus visités                            #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


import pandas as pd
from PyQt6.QtWidgets import QWidget, QHBoxLayout, QVBoxLayout

from _0_Utilitaires._0_03_fonctions_pyqt6 import vider_layout
from _0_Utilitaires._0_23_journal import journal
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_2.onglet_4_2_4_podium import (
    Podium,
    GaleriePaysTermines,
)
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_2.onglet_4_2_2_pays import (
    CarteClassementPays,
)
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_2.onglet_4_2_1_titre import (
    TitreClassement,
)
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_2.onglet_4_2_5_decor import (
    PanneauAutresPays,
)
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_2.onglet_4_2_6_zone_defilement import (
    ZonePalais,
)
from _4_Interface._4_4_Icones_pays._4_4_000_charger_icone_pays import charger_icone_pays


# 1 -- Fonctions ---------------------------------------------------------------


## 1.1 -- Fonction de création du classement des pays les plus visités ---------


def creer_classement_pays(
    gdf_visite,
    table_superficie,
    pays_traductions: dict,
    langue: str,
    granularite: int = 1,
    top_n: int | None = None,
    ndigits: int | None = None,
):
    """Classe les pays selon la part de leur superficie visitée."""

    df_temp = (
        # Ajout des superficies
        gdf_visite.copy()
        .merge(
            table_superficie,
            how="left",
            left_on=["pays", "subdivision"],
            right_on=["name_0", f"name_{granularite}"],
        )
        # Somme par pays des superficies visitées
        .groupby("pays")[["pct_superficie_pays", "superficie"]]
        .sum()
        .reset_index()
        # Tri des valeurs par ordre décroissant
        .sort_values(by=["pct_superficie_pays", "superficie"], ascending=[False, False])
        .assign(
            # Mise en forme du pourcentage
            pct_superficie_pays_label=lambda x: x["pct_superficie_pays"].apply(
                lambda y: f"{round(100 * (y or 0), ndigits=ndigits)} %".replace(
                    ".", ","
                )
            ),
            # Récupération du nom du pays dans la langue utilisée
            nom_pays=lambda x: x["pays"]
            .map({k: v.get(langue, k) for k, v in pays_traductions.items()})
            .fillna(x["pays"]),
        )
        .reset_index()
    )

    # Ajout du classement
    df_temp["classement"] = df_temp.index.to_series().apply(
        lambda i: ["🥇", "🥈", "🥉"][i] if i < 3 else f"{i+1}."
    )

    # Sélection du top pays si souhaité
    if top_n is not None:
        df_temp = df_temp.head(top_n)

    # Pays avec un pourcentage arrondi non nul ou dans les trois premières lignes
    df_temp = df_temp[
        (~df_temp["pct_superficie_pays_label"].str.startswith("0"))
        | (df_temp.index < 3)
    ]

    return df_temp


## 1.2 -- Fonction de création d'une carte pour une ligne du classement --------


def creer_label_pays(ligne, masquer_partie_non_visitee: bool = False):
    """
    Renvoie une carte (CarteClassementPays) pour une ligne du classement
    située au-delà du podium (rang 4 et plus), dans le même style que
    les widgets du tableau de bord et le podium.
    """
    classement_brut = str(ligne["classement"])

    return CarteClassementPays(
        classement=classement_brut,
        nom_pays=str(ligne["nom_pays"]),
        pct=float(ligne["pct_superficie_pays"]),
        pct_label=str(ligne["pct_superficie_pays_label"]),
        fonction_icone=charger_icone_pays(ligne["pays"]),
        autoriser_rotation=True,
        duree_affichage_icone=10.0,
        masquer_partie_non_visitee=masquer_partie_non_visitee,
    )


# 2 -- Classe affichant les pays les plus visités ------------------------------


class ClassementPays(QWidget):
    """Page du classement des pays les plus visités, par régions et départements."""

    def __init__(
        self,
        constantes,
        fct_traduction,
        table_superficie,
        parent=None,
        drapeaux_dict: dict | None = None,
    ):
        super().__init__(parent)

        # === Variables globales === #
        self.pays_traductions = constantes.pays_differentes_langues
        self.table_superficie = table_superficie
        self.top_n = constantes.parametres_application["top_n_pays"]
        self.ndigits = constantes.parametres_application["pct_ndigits"]
        self.ndigits = None if self.ndigits == 0 else self.ndigits
        self.fonction_traduction = fct_traduction
        self.dicts_granu = {"granu_1": {}, "granu_2": {}}
        self.langue_utilisee = "français"
        self.n_colonnes = 3
        self.drapeaux_dict = drapeaux_dict
        self.masquer_partie_non_visitee = True

        # === Layout principal === #
        # Les cadres vont jusqu'aux bords, pour être alignés avec le menu.
        self.layout = QHBoxLayout(self)
        self.layout.setContentsMargins(0, 0, 0, 0)

    def creer_layout_classement(self, df: pd.DataFrame, vbox: QVBoxLayout):
        """
        Affiche la salle d'honneur (podium ou galerie), puis les autres pays.
        - df : DataFrame contenant 'pays' et 'pct_superficie_pays'
        - vbox : QVBoxLayout où ajouter les widgets
        """

        if df is None or df.empty:
            return

        df_temp = df.copy()

        # === Détection des pays entièrement visités === #

        pourcentages = pd.to_numeric(
            df_temp["pct_superficie_pays"],
            errors="coerce",
        )

        # Petite tolérance pour éviter les problèmes de précision des flottants
        masque_pays_termines = pourcentages >= (1.0 - 1e-9)

        n_pays_termines = int(masque_pays_termines.sum())

        # === Ajout de la première partie === #

        # Jusqu'à trois pays terminés : podium classique
        if n_pays_termines <= 3:

            podium_temp = Podium(
                titre=self.fonction_traduction("titre_sous_onglet_4_2")
            )

            podium_temp.set_donnees(
                donnees=df_temp.head(n=3).to_dict(orient="records"),
                drapeaux_dict=self.drapeaux_dict,
            )

            # Ajout au layout
            vbox.addWidget(podium_temp)

            # Suppression des trois premières lignes
            df_temp = df_temp.iloc[3:]

        # Plus de trois pays terminés : galerie animée
        else:

            galerie_temp = GaleriePaysTermines(
                titre=self.fonction_traduction("onglet_4_2_pays_termines")
            )

            galerie_temp.set_donnees(
                donnees=df_temp.loc[masque_pays_termines].to_dict(orient="records"),
                drapeaux_dict=self.drapeaux_dict,
            )

            # Ajout au layout
            vbox.addWidget(galerie_temp)

            # Suppression des pays entièrement visités
            df_temp = df_temp.loc[~masque_pays_termines].copy()

        # === Ajout des autres lignes === #

        if df_temp.empty:
            return

        n_col_temp = self.n_colonnes_actu
        panneau_temp = PanneauAutresPays(
            titre=self.fonction_traduction("onglet_4_2_autres_pays")
        )

        # Toutes les colonnes gardent la même largeur, même peu remplies
        for i in range(n_col_temp):
            panneau_temp.grille.setColumnStretch(i, 1)

        for i, (_, ligne) in enumerate(df_temp.iterrows()):
            panneau_temp.grille.addWidget(
                creer_label_pays(
                    ligne=ligne,
                    masquer_partie_non_visitee=self.masquer_partie_non_visitee,
                ),
                i // n_col_temp,
                i % n_col_temp,
            )

        # Espace marqué entre la salle d'honneur et le panneau
        vbox.addSpacing(8)
        vbox.addWidget(panneau_temp)

    def creer_classement(self, granularite: int, dict_territoire: dict):
        """Crée le titre et le classement d'une granularité."""

        layout_final = QVBoxLayout()
        titre = self.fonction_traduction(
            f"classement_selon_{'regions' if granularite==1 else 'departements'}"
        )

        layout_final.addWidget(TitreClassement(titre=titre))

        try:

            # Création de la table des lieux visités
            df_temp = pd.DataFrame(
                [(k, v) for k, lst in (dict_territoire.items()) for v in (lst or [])],
                columns=["pays", "subdivision"],
            )

            # Classement des pays
            df_temp = creer_classement_pays(
                # Transformation du dictionnaire en Data.frame
                gdf_visite=df_temp,
                table_superficie=self.table_superficie,
                pays_traductions=self.pays_traductions,
                langue=self.langue_utilisee,
                granularite=granularite,
                top_n=self.top_n,
                ndigits=self.ndigits,
            )

            self.creer_layout_classement(
                df=df_temp,
                vbox=layout_final,
            )

        except Exception:
            journal.exception("Classement des pays impossible")
            return None

        layout_final.addStretch()

        # Mise en scroll et renvoi
        return ZonePalais(layout=layout_final)

    def lancer_classement_par_granularite(self):
        """Vide la page, puis y remet un classement par granularité."""

        # Nettoyage du layout
        vider_layout(self.layout)

        # Création des dictionnaires
        dict_regions = self.dicts_granu.get("granu_1") or {}
        dict_departements = self.dicts_granu.get("granu_2") or {}

        for pays, deps in dict_departements.items():
            mask = (self.table_superficie["name_0"] == pays) & (
                self.table_superficie["name_2"].isin(deps)
            )
            dict_regions[pays] = (
                self.table_superficie.loc[mask, "name_1"].unique().tolist()
            )

        # Choix de self.n_colonnes
        if (dict_regions == {}) or (dict_departements == {}):
            self.n_colonnes_actu = self.n_colonnes * 2
        else:
            self.n_colonnes_actu = self.n_colonnes * 1

        for granu, dict_temp in {1: dict_regions, 2: dict_departements}.items():

            if dict_temp:

                # Création du layout
                res_temp = self.creer_classement(
                    granularite=granu, dict_territoire=dict_temp
                )

                # Ajout
                if res_temp is not None:
                    self.layout.addWidget(res_temp, stretch=1)

    def set_dicts_granu(self, dict_nv):
        self.dicts_granu = dict_nv

    def set_langue(self, nouvelle_langue):
        self.langue_utilisee = nouvelle_langue
        self.lancer_classement_par_granularite()
