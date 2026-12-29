################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_1_Onglets/onglet_2                                           #
# Onglet 2 – Sélection des destinations                                        #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from copy import deepcopy
from html import escape

import pandas as pd

from PyQt6.QtWidgets import (
    QDialog,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QGroupBox,
    QPushButton,
    QListWidget,
    QListWidgetItem,
    QLineEdit,
)
from PyQt6.QtCore import Qt, QSize

from _0_Utilitaires._0_10_selecteur_date import SelecteurDate
from _0_Utilitaires._0_12_toggle_checkbox import ToggleSwitch

from _0_Utilitaires._0_1_fonctions_utiles_gen import (
    construire_dictionnaire_imbrique,
    tronquer_dict,
)
from _0_Utilitaires._0_3_fonctions_utiles_pyqt6 import (
    _QLabelIcone,
    creer_ligne_verticale,
)
from _0_Utilitaires._0_07_fonctions_voyages import creer_voyage, voyage_id
from _0_Utilitaires._0_11_classes_pop_up import PopupInfo, PopupOuiNon
from _0_Utilitaires._0_16_selecteur_valeurs import SelecteurValeurs
from _0_Utilitaires._0_18_liste_deroulante import ListeDeroulante
from _4_Interface._4_1_Onglets.onglet_2.onglet_2_compagnons_voyage import SaisieTags
from _4_Interface._4_2_Style._4_2_2_styles_complementaires import (
    style_bouton_de_suppression,
)
from _4_Interface._4_3_Dessins._4_3_1_Icones._4_3_1_31_calendrier import (
    _dessiner_icone_calendrier,
)

# 1 -- Fonctions utiles --------------------------------------------------------


## 1.1 -- Fonction de filtrage de la table -------------------------------------


def filtrer_df(df: pd.DataFrame, pays: str, pattern: str | None):
    """Filtre la hiérarchie d'un pays et, optionnellement, ses subdivisions.

    La recherche textuelle est insensible à la casse et n'interprète pas
    ``pattern`` comme une expression régulière. Le DataFrame d'origine n'est
    pas modifié.
    """

    # Filtre sur le pays
    df_temp = df[df["name_0"] == pays].copy().drop(columns=["name_0"])

    # Filtre sur la valeur (si souhaité)
    if pattern:

        mask = (
            # Sélection des colonnes
            df_temp[[f"name_{i}" for i in range(1, 6)]].fillna("")
            # Agrégation des colonnes
            .agg(" ".join, axis=1)
            # Détection
            .str.contains(pattern, case=False, regex=False)
        )

        # Filtre
        df_temp = df_temp[mask]

    # Le filtre et la copie initiale garantissent déjà un DataFrame indépendant.
    return df_temp


## 1.2 -- Fonction de création du dictionnaire de destinations -----------------


def creer_dictionnaire(
    df: pd.DataFrame, pays: str, pattern: str | None, niveau_tronc: int
):
    """Construit la liste ou la hiérarchie des lieux à afficher.

    ``niveau_tronc`` détermine si le résultat est une liste de régions ou un
    dictionnaire région vers départements.
    """

    return tronquer_dict(
        d=construire_dictionnaire_imbrique(
            df=filtrer_df(df=df, pays=pays, pattern=pattern)[
                ["name_1", "name_2", "name_3"]
            ],
            niveaux=[f"name_{i}" for i in range(1, 3)],
            colonne_valeur="name_3",
        ),
        n=niveau_tronc,
    )


# 2 -- Pop-up d'ajout d'un voyage ----------------------------------------------


class CreerVoyage(QDialog):
    """Boîte de dialogue de création ou d'édition d'un voyage.

    Les destinations sont éditées dans une copie locale : annuler la boîte de
    dialogue ne doit pas modifier le voyage déjà enregistré.
    """

    def __init__(
        self,
        visites: dict,
        clef: str | None,
        constantes,
        fct_traduction,
        parent=None,
        style: int = 1,
        longueur: int = 10,
        langue: str = "français",
    ):
        super().__init__(parent)

        self.resize(900, 500)

        self.granularite_traductions = constantes.parametres_traduits.get(
            "granularite", {}
        )
        self.liste_pays = list(constantes.hierarchie_par_pays.keys())
        self.df_hierarchie = constantes.hierarchie_complete_par_pays
        self.granularite_max_pays = constantes.granularite_max_pays
        self.clef = clef
        self.visites = visites
        self.langue = langue
        self.fct_traduction = fct_traduction
        self.resultat = None
        self.id_longueur = longueur

        layout = QVBoxLayout(self)

        if clef is not None:
            # Copie profonde pour isoler les listes et dictionnaires imbriqués.
            self.visite_temp = deepcopy(visites.get(clef) or {})
        else:
            self.visite_temp = {}

        self.dicts_granu = {
            "granu_1": self.visite_temp.get("granu_1", {}),
            "granu_2": self.visite_temp.get("granu_2", {}),
        }

        # Nom du voyage
        self.nom_voyage = QLineEdit()
        self.nom_voyage.setText(self.visite_temp.get("nom", ""))
        self.nom_voyage.setPlaceholderText("...")

        # Début du voyage
        self.debut_voyage_label = QLabel()
        self.debut_voyage = SelecteurDate(
            parent=self, date=self.visite_temp.get("date_debut")
        )

        # Fin du voyage
        self.fin_voyage_label = QLabel()
        self.fin_voyage = SelecteurDate(
            parent=self, date=self.visite_temp.get("date_fin")
        )

        # Utilisation des dates
        self.utiliser_date = ToggleSwitch(style=style)
        self.utiliser_date.setChecked(self.visite_temp.get("date_fin") is not None)

        # Ajout de compagnons de voyages
        self.compagnons_liste = SaisieTags(
            fct_traduction=self.fct_traduction,
            tags_initiaux=self.visite_temp.get("compagnons"),
        )

        # Layout principal du groupbox
        self.general_groupbox = QGroupBox()
        general_layout = QVBoxLayout()
        general_layout.setSpacing(12)
        general_layout.setContentsMargins(15, 15, 15, 15)

        # --- Ligne 1 : Nom du voyage et des compagnons ---
        ligne_nom = QHBoxLayout()
        ligne_nom.addWidget(self.nom_voyage, stretch=1)
        ligne_nom.addWidget(creer_ligne_verticale())
        ligne_nom.addWidget(self.compagnons_liste, stretch=4)

        # --- Ligne 2 : Dates ---
        ligne_dates = QHBoxLayout()
        ligne_dates.setSpacing(10)

        ligne_dates.addWidget(
            _QLabelIcone(fonction_dessin=_dessiner_icone_calendrier, taille_px=40)
        )

        ligne_dates.addWidget(self.utiliser_date)
        ligne_dates.addSpacing(20)

        ligne_dates.addWidget(self.debut_voyage_label)
        ligne_dates.addWidget(self.debut_voyage)
        ligne_dates.addSpacing(20)

        ligne_dates.addWidget(self.fin_voyage_label)
        ligne_dates.addWidget(self.fin_voyage)

        ligne_dates.addStretch()  # pousse tout à gauche proprement

        # Les dates n'apparaissent que si elles sont utilisées.
        self.utiliser_date.toggled.connect(self.afficher_dates)

        # Ajout au layout principal
        general_layout.addLayout(ligne_nom)
        general_layout.addLayout(ligne_dates)

        self.general_groupbox.setLayout(general_layout)
        layout.addWidget(self.general_groupbox, 0)
        self.afficher_dates(self.utiliser_date.isChecked())

        # Sélection des lieux de destination
        self.groupe_selection_lieux = QGroupBox()
        layout_selection_lieux = QVBoxLayout()

        # Sélection du pays
        self.liste_des_pays = ListeDeroulante()
        self.liste_des_pays.addItems(self.liste_pays)
        self.liste_des_pays.currentIndexChanged.connect(self.supprimer_filtre_pattern)
        self.liste_des_pays.currentIndexChanged.connect(self.maj_liste_reg_dep_pays)

        # Sélection de la granularité
        self.liste_niveaux = SelecteurValeurs(
            valeurs=["Régions", "Départements"],
            style="clair" if style == 1 else "sombre",
        )
        self.liste_niveaux.valeur_changee.connect(self.supprimer_filtre_pattern)
        self.liste_niveaux.valeur_changee.connect(self.maj_liste_reg_dep_pays)

        # Filtre textuel
        self.filtre_pattern = QLineEdit()
        self.filtre_pattern.setPlaceholderText("...")
        self.filtre_pattern.textChanged.connect(self.maj_liste_reg_dep_pays)

        layout_selection_params = QHBoxLayout()
        layout_selection_params.addWidget(self.liste_des_pays, stretch=3)
        layout_selection_params.addWidget(self.liste_niveaux, stretch=3)
        layout_selection_params.addWidget(self.filtre_pattern, stretch=4)

        # Liste des lieux
        self.liste_endroits = QListWidget()
        self.liste_endroits.setWrapping(True)
        self.liste_endroits.setResizeMode(QListWidget.ResizeMode.Adjust)
        self.liste_endroits.setGridSize(QSize(180, 25))
        self.liste_endroits.itemChanged.connect(self.changer_item_liste_pays)

        layout_selection_lieux.addLayout(layout_selection_params)
        layout_selection_lieux.addWidget(self.liste_endroits)
        self.groupe_selection_lieux.setLayout(layout_selection_lieux)
        layout.addWidget(self.groupe_selection_lieux, 1)

        # Bouton de validation
        bouton_valider = QPushButton(self.fct_traduction("valider", suffixe=""))
        bouton_valider.setAutoDefault(False)
        bouton_valider.setDefault(False)
        bouton_valider.clicked.connect(self.valider)
        layout.addWidget(bouton_valider)

        # Bouton de suppression
        self.bouton_supprimer = QPushButton(
            self.fct_traduction("supprimer", suffixe="")
        )
        self.bouton_supprimer.setAutoDefault(False)
        self.bouton_supprimer.setDefault(False)
        self.bouton_supprimer.clicked.connect(self.supprimer_voyage)
        self.bouton_supprimer.setStyleSheet(
            style_bouton_de_suppression(sombre=style > 1)
        )
        if clef is None:
            self.bouton_supprimer.hide()
        layout.addWidget(self.bouton_supprimer)

        self.setLayout(layout)

        self.set_langue(langue=None)

        for i, granu_temp in enumerate(["granu_1", "granu_2"]):

            # Granularité présente
            if self.visite_temp.get(granu_temp):

                # Sélection du pays
                self.liste_des_pays.setCurrentIndex(
                    self.liste_pays.index(
                        sorted(self.visite_temp.get(granu_temp, {}).keys())[0]
                    )
                )

                # Sélection de la granularité
                self.liste_niveaux.definir_valeur(index=i)

                # Sortie de la boucle
                break

        self.maj_liste_reg_dep_pays()

    def afficher_dates(self, visible: bool):
        """Affiche ou masque les dates de début et de fin."""

        for widget in (
            self.debut_voyage_label,
            self.debut_voyage,
            self.fin_voyage_label,
            self.fin_voyage,
        ):
            widget.setVisible(visible)

    def set_langue(self, langue: str | None):
        """Met à jour les textes du formulaire selon la langue courante."""

        # Mise à jour de la langue
        if langue is not None:
            self.langue = langue

        # Groupbox des infos générales
        self.general_groupbox.setTitle(self.fct_traduction("general_voyage_groupbox"))
        self.nom_voyage.setPlaceholderText(self.fct_traduction("general_voyage_nom"))

        # Nom du voyage
        self.nom_voyage.setToolTip(
            self.fct_traduction("compagnons_liste_tooltip", suffixe=".")
        )

        # Dates
        self.debut_voyage_label.setText(
            self.fct_traduction("general_voyage_debut", suffixe=" :")
        )
        self.fin_voyage_label.setText(
            self.fct_traduction("general_voyage_fin", suffixe=" :")
        )
        self.utiliser_date.setText(self.fct_traduction("general_voyage_utiliser_date"))

        # Compagnons de voyage
        self.compagnons_liste.set_langue()

        # Sélection des lieux
        self.groupe_selection_lieux.setTitle(
            self.fct_traduction("titre_choix_destinations_visitees")
        )
        self.liste_niveaux.definir_valeurs(
            valeurs=[
                self.granularite_traductions[self.langue][k]
                for k in ["Régions", "Départements"]
            ]
        )
        self.filtre_pattern.setPlaceholderText(
            self.fct_traduction("onglet_2_filtre_pattern", suffixe="...")
        )
        self.liste_des_pays.setToolTip(
            self.fct_traduction("precision_diplomatique_onglet_2", suffixe=".")
        )

    def creer_item(
        self,
        texte: str,
        coche: bool | None = None,
        gras: bool = False,
        souligne: bool = False,
        selectable: bool = True,
        enabled: bool = True,
    ):
        """Crée un élément avec ses flags, son état de case et sa police."""
        item = QListWidgetItem(texte)

        flags = item.flags()

        if selectable:
            flags |= Qt.ItemFlag.ItemIsSelectable
        else:
            flags &= ~Qt.ItemFlag.ItemIsSelectable

        if enabled:
            flags |= Qt.ItemFlag.ItemIsEnabled
        else:
            flags &= ~Qt.ItemFlag.ItemIsEnabled

        if coche is not None:
            flags |= Qt.ItemFlag.ItemIsUserCheckable
        else:
            flags &= ~Qt.ItemFlag.ItemIsUserCheckable

        item.setFlags(flags)

        if coche is not None:
            item.setCheckState(
                Qt.CheckState.Checked if coche else Qt.CheckState.Unchecked
            )

        if gras or souligne:

            font = item.font()

            if font.pointSize() <= 0:
                font.setPointSize(9)

            font.setBold(gras)
            font.setUnderline(souligne)

            item.setFont(font)

        return item

    def maj_liste_reg_dep_pays(self, *_):
        """
        Remplit self.liste_endroits (QListWidget) selon la granularité choisie.

        Les arguments éventuellement émis par les signaux Qt sont ignorés.
        - Si niveau == "Régions" : on affiche une liste de régions cochables.
        - Si niveau == "Départements" : on affiche les régions (non cochables) puis
        les départements (cochables) sous chaque région.
        """

        # Récupération du pays
        pays_i = self.liste_des_pays.currentText()

        # Si le pays a moins de deux niveaux de granularité, mise automatique sur la Région
        if self.granularite_max_pays.get(pays_i, 2) < 2:
            self.liste_niveaux.blockSignals(True)
            self.liste_niveaux.definir_valeur(index=0)
            self.liste_niveaux.setEnabled(False)
            self.liste_niveaux.blockSignals(False)
        else:
            self.liste_niveaux.setEnabled(True)

        # Récupération du niveau de granularité
        niveau_i = self.liste_niveaux.obtenir_valeur(index=True)

        # Liste vidée
        self.liste_endroits.blockSignals(True)
        self.liste_endroits.clear()

        # Création des données à utiliser
        data = creer_dictionnaire(
            df=self.df_hierarchie,
            pays=pays_i,
            pattern=self.filtre_pattern.text(),
            niveau_tronc=niveau_i + 1,
        )

        if not data:
            self.liste_endroits.blockSignals(False)
            return

        if niveau_i == 0:

            # Liste plate de régions cochables
            for region in data:

                self.liste_endroits.addItem(
                    self.creer_item(
                        texte=region,
                        coche=region
                        in (self.dicts_granu.get("granu_1", {}).get(pays_i, [])),
                        gras=False,
                        souligne=False,
                        selectable=True,
                        enabled=True,
                    )
                )

        else:

            # Afficher régions (non cochables) puis départements cochables
            for i, region in enumerate(sorted(data.keys())):

                self.liste_endroits.addItem(
                    self.creer_item(
                        texte=region,
                        coche=None,
                        gras=True,
                        souligne=True,
                        selectable=False,
                        enabled=True,
                    )
                )

                for dep in sorted(data[region]):

                    self.liste_endroits.addItem(
                        self.creer_item(
                            texte=dep,
                            coche=dep
                            in (self.dicts_granu.get("granu_2", {}).get(pays_i, [])),
                            gras=False,
                            souligne=False,
                            selectable=True,
                            enabled=True,
                        )
                    )

                # Ligne vide pour lisibilité
                if i < len(data) - 1:
                    spacer = QListWidgetItem()
                    spacer.setFlags(Qt.ItemFlag.NoItemFlags)
                    spacer.setSizeHint(QSize(0, 3))
                    self.liste_endroits.addItem(spacer)

        # La connexion itemChanged est conservée : les signaux étaient bloqués
        # pendant le repeuplement, il n'est pas nécessaire de la reconnecter.
        self.liste_endroits.blockSignals(False)

    def changer_item_liste_pays(self, item):
        """Met à jour les destinations après un changement de case à cocher."""

        pays_i = self.liste_des_pays.currentText()
        texte = item.text()

        # Détermine la clé du dictionnaire selon le niveau
        clef = (
            "granu_1"
            if self.liste_niveaux.obtenir_valeur(index=True) == 0
            else "granu_2"
        )

        # Initialise le dictionnaire pour le pays s’il n’existe pas
        self.dicts_granu[clef] = self.dicts_granu.get(clef) or {}
        self.dicts_granu[clef][pays_i] = self.dicts_granu[clef].get(pays_i) or []

        # Ajoute ou retire l’élément selon son état
        if item.checkState() == Qt.CheckState.Checked:
            if texte not in self.dicts_granu[clef][pays_i]:
                self.dicts_granu[clef][pays_i].append(texte)
                self.dicts_granu[clef][pays_i].sort()
                self.dicts_granu[clef] = {
                    pays: self.dicts_granu[clef][pays]
                    for pays in sorted(self.dicts_granu[clef])
                }
        else:
            if texte in self.dicts_granu[clef][pays_i]:
                self.dicts_granu[clef][pays_i].remove(texte)
                if self.dicts_granu[clef][pays_i] == []:
                    del self.dicts_granu[clef][pays_i]

    def get_voyage(self):
        """Construit le couple ``(identifiant, voyage)`` à partir du formulaire.

        Les dates sont stockées au format ISO ; si la date de fin est antérieure
        à la date de début, la date de début est conservée comme borne finale.
        """

        # Création de l'identifiant
        clef = voyage_id(
            voyages=self.visites, clef=self.clef, longueur=self.id_longueur
        )

        # Récupération de la date si utilisée
        if self.utiliser_date.isChecked():
            date_debut = self.debut_voyage.obtenir_date_str()
            date_fin = max(date_debut, self.fin_voyage.obtenir_date_str())
        else:
            date_debut = None
            date_fin = None

        # Création du voyage
        voyage = creer_voyage(
            nom=self.nom_voyage.text(),
            date_deb=date_debut,
            date_fin=date_fin,
            compagnons=self.compagnons_liste.obtenir_liste(),
            regions=self.dicts_granu.get("granu_1", {}),
            departements=self.dicts_granu.get("granu_2", {}),
            langue=self.langue,
        )

        # Renvoi
        return (clef, voyage)

    def valider(self):
        """Valide le voyage si au moins une destination est sélectionnée."""

        clef, voyage = self.get_voyage()
        if voyage.get("granu_1", {}) or voyage.get("granu_2", {}):

            self.ajouter = True
            self.resultat = (clef, voyage)
            self.accept()

        else:

            PopupInfo(parent=self).montrer(
                titre=self.fct_traduction("pop_up_probleme_titre"),
                contenu=self.fct_traduction("pop_up_aucun_lieu_coche_2", suffixe=" !"),
                temps_max=10000,
            )

    def supprimer_voyage(self):
        """Demande confirmation, puis ferme la boîte pour supprimer le voyage."""

        nom = self.visite_temp.get("nom")

        if not PopupOuiNon(traducteur=self.fct_traduction, parent=self).montrer(
            titre=self.fct_traduction("titre_pop_up_suppression_voyage"),
            contenu=self.fct_traduction(
                "contenu_pop_up_suppression_voyage",
                prefixe=f"<b>{escape(nom)}</b><br>" if nom else "",
            ),
        ):
            return

        self.ajouter = False
        self.accept()

    def supprimer_filtre_pattern(self, *_):
        """Efface le filtre, en ignorant les arguments des signaux Qt."""
        self.filtre_pattern.setText("")

    def keyPressEvent(self, event):
        """Empêche la validation implicite lorsque la touche Entrée est pressée."""
        if event.key() in (Qt.Key.Key_Return, Qt.Key.Key_Enter):
            # On bloque le traitement par défaut de QDialog (qui cliquerait sur un bouton)
            event.ignore()
            return
        super().keyPressEvent(event)
