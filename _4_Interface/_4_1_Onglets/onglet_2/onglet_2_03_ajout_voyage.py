################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_1_Onglets/onglet_2                                           #
# Onglet 2.3 – Fenêtre d'ajout et de modification d'un voyage                  #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


from copy import deepcopy
from functools import partial
from html import escape

from PyQt6.QtWidgets import (
    QDialog,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QLineEdit,
    QStyleOptionViewItem,
)
from PyQt6.QtCore import QDate, QRectF, Qt, QSize, QTimer
from PyQt6.QtGui import QIcon

from _0_Utilitaires._0_10_selecteur_date import SelecteurDate
from _0_Utilitaires._0_03_fonctions_pyqt6 import ajuster_fenetre_a_ecran
from _0_Utilitaires._0_07_voyages import (
    creer_voyage,
    lire_commentaire,
    lire_note,
    trier_noms,
    voyage_id,
)
from _0_Utilitaires._0_11_pop_up import PopupInfo, PopupOuiNon
from _0_Utilitaires._0_16_selecteur_valeurs import SelecteurValeurs
from _0_Utilitaires._0_18_liste_deroulante import LigneDeListe, ListeDeroulante
from _0_Utilitaires._0_19_lieux_de_vie import est_lieu_de_vie
from _4_Interface._4_1_Onglets.onglet_2.onglet_2_02_bloc import Bloc
from _4_Interface._4_1_Onglets.onglet_2.onglet_2_06_compagnons_voyage import SaisieTags
from _4_Interface._4_1_Onglets.onglet_2.onglet_2_01_dessin import (
    charger_drapeau,
    couleur_element,
    dessiner_compagnons,
    dessiner_drapeau,
    dessiner_epingle,
)
from _4_Interface._4_1_Onglets.onglet_2.onglet_2_05_liste_lieux import (
    ROLE_LIEU,
    EtiquettesLieux,
    ListeLieux,
)
from _4_Interface._4_1_Onglets.onglet_2.onglet_2_04_recherche_lieux import (
    RechercheLieux,
)
from _4_Interface._4_1_Onglets.onglet_2.onglet_2_07_souvenir import (
    ChampCommentaire,
    NoteEtoiles,
    dessiner_commentaire,
)
from _4_Interface._4_2_Style._4_2_2_styles_complementaires import (
    style_bouton_de_suppression,
)
from _4_Interface._4_3_Dessins._4_3_1_Icones._4_3_1_11_valise import (
    _dessiner_icone_valise,
)
from _4_Interface._4_3_Dessins._4_3_1_Icones._4_3_1_21_panneaux_destination import (
    _dessiner_icone_voyage,
)
from _4_Interface._4_3_Dessins._4_3_1_Icones._4_3_1_23_stylo import (
    _dessiner_icone_stylo_plume,
)
from _4_Interface._4_3_Dessins._4_3_1_Icones._4_3_1_24_calendrier import (
    _dessiner_icone_calendrier,
)
from _4_Interface._4_3_Dessins._4_3_1_Icones._4_3_1_36_maison import (
    _dessiner_icone_maison,
)

# Nombre de lettres à partir duquel la recherche s'étend aux autres pays
LETTRES_AUTRES_PAYS = 3

# Nombre de lieux affichés au plus dans les autres pays
LIMITE_AUTRES_PAYS = 40

# Choix possibles pour les dates, dans l'ordre du sélecteur
SANS_DATE, PERIODE, EN_COURS = range(3)


# 1 -- Pop-up d'ajout d'un voyage ----------------------------------------------


class DrapeauxListe(LigneDeListe):
    """Ajoute les drapeaux à une liste de pays, au moment où ils apparaissent."""

    def __init__(self, direction_drapeaux: str, parent=None):
        super().__init__(parent)
        self.direction_drapeaux = direction_drapeaux

    def initStyleOption(self, option, index):
        """Retire l'icône du pays choisi, dont le drapeau est déjà dessiné ici."""

        super().initStyleOption(option, index)
        option.icon = QIcon()
        option.features &= ~QStyleOptionViewItem.ViewItemFeature.HasDecoration

    def paint(self, painter, option, index):
        """Dessine une ligne de la liste, avec son drapeau."""

        super().paint(painter, option, index)
        painter.save()
        dessiner_drapeau(
            painter,
            QRectF(option.rect.right() - 34, option.rect.center().y() - 7, 22, 15),
            charger_drapeau(
                self.direction_drapeaux, index.data(Qt.ItemDataRole.UserRole)
            ),
        )
        painter.restore()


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
        recherche: RechercheLieux,
        couleurs: dict,
        parent=None,
        longueur: int = 10,
        langue: str = "français",
    ):
        super().__init__(parent)

        ajuster_fenetre_a_ecran(
            self, largeur=1080, hauteur=640, parent=parent, part=0.92
        )

        self.granularite_traductions = constantes.parametres_traduits.get(
            "granularite", {}
        )
        self.liste_pays = list(constantes.hierarchie_par_pays.keys())
        self.direction_drapeaux = constantes.direction_donnees_drapeaux
        self.couleurs = couleurs
        self.recherche = recherche
        self.traductions_pays = constantes.pays_differentes_langues
        self.granularite_max_pays = constantes.granularite_max_pays
        self.clef = clef
        self.visites = visites
        self.langue = langue
        self.fct_traduction = fct_traduction
        self.resultat = None
        self.id_longueur = longueur

        layout = QVBoxLayout(self)
        layout.setSpacing(8)

        # Titres des deux parties : le voyage, puis ses lieux
        self.titre_voyage = QLabel()
        self.titre_lieux = QLabel()
        for titre in (self.titre_voyage, self.titre_lieux):
            titre.setStyleSheet("font-size: 14px; font-weight: 700;")

        if clef is not None:
            # Copie profonde pour isoler les listes et dictionnaires imbriqués.
            self.visite_temp = deepcopy(visites.get(clef) or {})
        else:
            self.visite_temp = {}

        self.dicts_granu = {
            "granu_1": self.visite_temp.get("granu_1") or {},
            "granu_2": self.visite_temp.get("granu_2") or {},
        }

        # Voyage ou lieu de vie
        self.choix_type = SelecteurValeurs(valeurs=["Voyage", "Lieu de vie"])
        self.choix_type.definir_valeur(index=int(est_lieu_de_vie(self.visite_temp)))
        self.choix_type.valeur_changee.connect(self.montrer_type)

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

        # Utilisation des dates : aucune, début et fin, ou début seulement
        self.choix_dates = SelecteurValeurs(
            valeurs=["Sans date", "Période", "En cours"]
        )
        if self.visite_temp.get("date_debut"):
            self.choix_dates.definir_valeur(
                index=PERIODE if self.visite_temp.get("date_fin") else EN_COURS
            )
        self.choix_dates.valeur_changee.connect(self.afficher_dates)
        self.debut_voyage.dateChanged.connect(self.afficher_note)

        # Ajout de compagnons de voyages
        self.compagnons_liste = SaisieTags(
            fct_traduction=self.fct_traduction,
            tags_initiaux=self.visite_temp.get("compagnons"),
            couleurs=couleurs,
        )

        # Note et commentaire
        self.note = NoteEtoiles(couleurs, note=lire_note(self.visite_temp))
        self.commentaire = ChampCommentaire(lire_commentaire(self.visite_temp))

        # --- Ligne 1 : Voyage ou lieu de vie, et nom ---
        self.bloc_type = Bloc(couleurs, icone=_dessiner_icone_valise)
        self.bloc_type.ajouter(self.choix_type)

        bloc_nom = Bloc(couleurs, icone=_dessiner_icone_stylo_plume)
        bloc_nom.ajouter(self.nom_voyage, stretch=1)

        # --- Compagnons ---
        bloc_compagnons = Bloc(
            couleurs, icone=partial(dessiner_compagnons, couleur=couleurs["secondaire"])
        )
        bloc_compagnons.ajouter(self.compagnons_liste, stretch=1)

        # --- Ligne 2 : Dates ---
        bloc_dates = Bloc(couleurs, icone=_dessiner_icone_calendrier)
        bloc_dates.ajouter(self.choix_dates)
        bloc_dates.ligne.addSpacing(16)
        bloc_dates.ajouter(self.debut_voyage_label)
        bloc_dates.ajouter(self.debut_voyage)
        bloc_dates.ligne.addSpacing(16)
        bloc_dates.ajouter(self.fin_voyage_label)
        bloc_dates.ajouter(self.fin_voyage)
        bloc_dates.ligne.addStretch()  # pousse tout à gauche proprement

        # --- Ligne 3 : Note et commentaire ---
        bloc_souvenir = Bloc(couleurs, icone=dessiner_commentaire)
        bloc_souvenir.ajouter(self.note)
        bloc_souvenir.ajouter(self.commentaire, stretch=1)

        # Ajout au layout principal
        ligne_nom = QHBoxLayout()
        ligne_nom.setSpacing(8)
        ligne_nom.addWidget(self.bloc_type)
        ligne_nom.addWidget(bloc_nom, stretch=2)
        ligne_nom.addWidget(bloc_compagnons, stretch=3)
        layout.addWidget(self.titre_voyage)
        layout.addLayout(ligne_nom)
        layout.addWidget(bloc_dates)
        layout.addWidget(bloc_souvenir)
        self.montrer_type()
        self.afficher_dates()

        # Sélection du pays
        # Les noms sont traduits, la clef du pays reste dans les données.
        self.liste_des_pays = ListeDeroulante()
        self.liste_des_pays.setIconSize(QSize(24, 16))
        for pays in sorted(self.liste_pays, key=lambda x: trier_noms(self.nom_pays(x))):
            self.liste_des_pays.addItem(self.nom_pays(pays), pays)
        self.liste_des_pays.setItemDelegate(
            DrapeauxListe(self.direction_drapeaux, parent=self.liste_des_pays)
        )
        self.liste_des_pays.currentIndexChanged.connect(self.afficher_drapeau_pays)
        self.liste_des_pays.currentIndexChanged.connect(self.supprimer_filtre_pattern)
        self.liste_des_pays.currentIndexChanged.connect(self.maj_liste_reg_dep_pays)

        # Sélection de la granularité
        self.liste_niveaux = SelecteurValeurs(valeurs=["Régions", "Départements"])
        self.liste_niveaux.setMinimumWidth(210)  # place du cadenas
        self.liste_niveaux.valeur_changee.connect(self.maj_liste_reg_dep_pays)

        # Couleurs des sélecteurs
        for nom, selecteur in (
            ("type", self.choix_type),
            ("dates", self.choix_dates),
            ("niveaux", self.liste_niveaux),
        ):
            selecteur.set_style(
                style="sombre" if couleurs["sombre"] else "clair",
                accent=couleur_element(couleurs, nom),
            )

        # Filtre textuel, appliqué une fois la saisie en pause
        self.attente_recherche = QTimer(self)
        self.attente_recherche.setSingleShot(True)
        self.attente_recherche.setInterval(250)
        self.attente_recherche.timeout.connect(self.maj_liste_reg_dep_pays)

        self.filtre_pattern = QLineEdit()
        self.filtre_pattern.setPlaceholderText("...")
        self.filtre_pattern.setClearButtonEnabled(True)
        self.filtre_pattern.textChanged.connect(
            lambda _: self.attente_recherche.start()
        )

        bloc_recherche = Bloc(couleurs, icone=_dessiner_icone_voyage)
        bloc_recherche.ajouter(self.liste_des_pays, stretch=3)
        bloc_recherche.ajouter(self.liste_niveaux, stretch=3)
        bloc_recherche.ajouter(self.filtre_pattern, stretch=4)

        # Étiquettes des lieux choisis, tous pays confondus
        self.etiquettes = EtiquettesLieux(couleurs=couleurs)
        self.etiquettes.lieu_retire.connect(self.retirer_lieu)
        bloc_etiquettes = Bloc(couleurs, icone=dessiner_epingle)
        bloc_etiquettes.ajouter(self.etiquettes, stretch=1)

        # Liste des lieux
        self.liste_endroits = ListeLieux(couleurs=couleurs)
        self.liste_endroits.lieu_change.connect(self.changer_lieu)

        layout.addSpacing(8)
        layout.addWidget(self.titre_lieux)
        layout.addWidget(bloc_recherche)
        layout.addWidget(bloc_etiquettes)
        layout.addWidget(self.liste_endroits, 1)

        # Bouton de validation
        bouton_valider = QPushButton(self.fct_traduction("valider", suffixe=""))
        bouton_valider.setAutoDefault(False)
        bouton_valider.setDefault(False)
        bouton_valider.clicked.connect(self.valider)
        bouton_valider.setFixedHeight(36)

        # Bouton de suppression
        self.bouton_supprimer = QPushButton(
            self.fct_traduction("supprimer", suffixe="")
        )
        self.bouton_supprimer.setAutoDefault(False)
        self.bouton_supprimer.setDefault(False)
        self.bouton_supprimer.clicked.connect(self.supprimer_voyage)
        self.bouton_supprimer.setStyleSheet(
            style_bouton_de_suppression(sombre=couleurs["sombre"])
        )
        self.bouton_supprimer.setFixedHeight(36)
        if clef is None:
            self.bouton_supprimer.hide()

        layout_boutons = QHBoxLayout()
        layout_boutons.addWidget(self.bouton_supprimer, stretch=1)
        layout_boutons.addWidget(bouton_valider, stretch=4)
        layout.addLayout(layout_boutons)

        self.setLayout(layout)

        self.set_langue(langue=None)

        for i, granu_temp in enumerate(["granu_1", "granu_2"]):

            # Granularité présente
            if self.visite_temp.get(granu_temp):

                # Sélection du pays
                self.liste_des_pays.setCurrentIndex(
                    self.liste_des_pays.findData(
                        sorted(self.visite_temp.get(granu_temp, {}).keys())[0]
                    )
                )

                # Sélection de la granularité
                self.liste_niveaux.definir_valeur(index=i)

                # Sortie de la boucle
                break

        self.afficher_drapeau_pays()
        self.maj_liste_reg_dep_pays()
        self.maj_etiquettes()

    def nom_pays(self, pays: str) -> str:
        """Traduit le nom d'un pays dans la langue de l'interface."""
        return self.traductions_pays.get(pays, {}).get(self.langue, pays)

    def drapeau(self, pays: str):
        """Donne le drapeau d'un pays."""
        return charger_drapeau(self.direction_drapeaux, pays)

    def afficher_drapeau_pays(self, *_):
        """Montre le drapeau du pays choisi dans la liste déroulante."""

        self.liste_des_pays.setItemIcon(
            self.liste_des_pays.currentIndex(),
            QIcon(self.drapeau(self.liste_des_pays.currentData())),
        )

    def montrer_type(self, *_):
        """Montre une valise pour un voyage, une maison pour un lieu de vie."""

        self.bloc_type.changer_icone(
            _dessiner_icone_maison
            if self.choix_type.obtenir_valeur(index=True)
            else _dessiner_icone_valise
        )

    def afficher_dates(self, *_):
        """Affiche les dates utiles selon le choix : aucune, une ou deux."""

        choix = self.choix_dates.obtenir_valeur(index=True)
        for widget in (self.debut_voyage_label, self.debut_voyage):
            widget.setVisible(choix != SANS_DATE)
        for widget in (self.fin_voyage_label, self.fin_voyage):
            widget.setVisible(choix == PERIODE)
        self.afficher_note()

    def est_a_venir(self) -> bool:
        """Indique si la date de début choisie n'est pas encore passée."""

        return (
            self.choix_dates.obtenir_valeur(index=True) != SANS_DATE
            and self.debut_voyage.date() > QDate.currentDate()
        )

    def afficher_note(self, *_):
        """Montre les étoiles, sauf pour un voyage qui n'a pas encore eu lieu."""

        self.note.setVisible(not self.est_a_venir())

    def nommer_choix(self, selecteur: SelecteurValeurs, clefs: tuple):
        """Traduit les choix d'un sélecteur, et ajuste sa largeur à leur texte."""

        textes = [self.fct_traduction(clef) for clef in clefs]
        selecteur.definir_valeurs(valeurs=textes)
        largeur = max(self.fontMetrics().horizontalAdvance(texte) for texte in textes)
        selecteur.setFixedWidth(len(textes) * (largeur + 30))

    def set_langue(self, langue: str | None):
        """Met à jour les textes du formulaire selon la langue courante."""

        # Mise à jour de la langue
        if langue is not None:
            self.langue = langue

        # Informations générales
        self.titre_voyage.setText(self.fct_traduction("general_voyage_groupbox"))
        self.nom_voyage.setPlaceholderText(self.fct_traduction("general_voyage_nom"))

        # Voyage ou lieu de vie
        self.nommer_choix(self.choix_type, ("type_voyage", "type_lieu_de_vie"))
        self.choix_type.setToolTip(
            self.fct_traduction("type_lieu_de_vie_explication", suffixe=".")
        )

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
        self.nommer_choix(
            self.choix_dates, ("dates_aucune", "dates_periode", "dates_en_cours")
        )

        # Note et commentaire
        self.note.setToolTip(self.fct_traduction("voyage_note"))
        self.note.setAccessibleName(self.fct_traduction("voyage_note"))
        self.commentaire.setPlaceholderText(
            self.fct_traduction("voyage_commentaire", suffixe="...")
        )
        self.commentaire.setToolTip(
            self.fct_traduction("compagnons_liste_tooltip", suffixe=".")
        )

        # Compagnons de voyage
        self.compagnons_liste.set_langue()

        # Étiquettes
        self.etiquettes.texte_vide = self.fct_traduction("etiquettes_vides")

        # Sélection des lieux
        self.titre_lieux.setText(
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

    # 1.1 -- Liste des lieux ---------------------------------------------------

    def maj_liste_reg_dep_pays(self, *_):
        """
        Remplit la liste des lieux selon le pays et la granularité choisis.

        Les arguments éventuellement émis par les signaux Qt sont ignorés.
        - Si niveau == "Régions" : on affiche une liste de régions cochables.
        - Si niveau == "Départements" : on affiche les régions (non cochables) puis
        les départements (cochables) sous chaque région.
        - Si un lieu est recherché, ceux des autres pays s'ajoutent à la suite.
        """

        self.attente_recherche.stop()

        # Récupération du pays et de la recherche
        pays_i = self.liste_des_pays.currentData()
        texte = self.filtre_pattern.text().strip()
        chercher_ailleurs = len(texte) >= LETTRES_AUTRES_PAYS

        # Si le pays a moins de deux niveaux de granularité, mise automatique sur la
        # Région, sauf si la recherche porte aussi sur d'autres pays
        sans_departement = self.granularite_max_pays.get(pays_i, 2) < 2
        if sans_departement and not chercher_ailleurs:
            self.liste_niveaux.blockSignals(True)
            self.liste_niveaux.definir_valeur(index=0)
            self.liste_niveaux.setEnabled(False)
            self.liste_niveaux.blockSignals(False)
        else:
            self.liste_niveaux.setEnabled(True)

        # Récupération du niveau de granularité
        departements = self.liste_niveaux.obtenir_valeur(index=True) == 1

        self.liste_endroits.clear()
        self.liste_endroits.scrollToTop()

        self.ajouter_lieux_du_pays(
            pays=pays_i,
            data=self.recherche.lieux_du_pays(pays=pays_i, texte=texte),
            departements=departements and not sans_departement,
            bandeau=chercher_ailleurs,
        )

        if chercher_ailleurs:
            self.ajouter_lieux_ailleurs(
                lieux=self.recherche.lieux_ailleurs(
                    texte=texte, pays_exclu=pays_i, departements=departements
                )
            )

    def est_choisi(self, pays: str, clef: str, lieu: str) -> bool:
        """Indique si un lieu fait partie du voyage."""
        return lieu in (self.dicts_granu[clef].get(pays) or [])

    def ajouter_lieux_du_pays(
        self, pays: str, data: dict, departements: bool, bandeau: bool
    ):
        """Ajoute à la liste les régions ou les départements du pays choisi."""

        # Le bandeau distingue ce pays des autres pendant une recherche.
        if bandeau and data:
            self.liste_endroits.ajouter_bandeau(
                self.nom_pays(pays), pays=pays, drapeau=self.drapeau(pays)
            )

        clef = "granu_2" if departements else "granu_1"
        groupes = data if departements else {None: data}

        for region in sorted(groupes, key=trier_noms):
            if departements:
                self.liste_endroits.ajouter_region(region)
            for lieu in sorted(groupes[region], key=trier_noms):
                self.liste_endroits.ajouter_lieu(
                    lieu=(pays, clef, lieu), coche=self.est_choisi(pays, clef, lieu)
                ).setToolTip(lieu)

    def ajouter_lieux_ailleurs(self, lieux: list):
        """Ajoute à la liste les lieux trouvés dans les autres pays."""

        if not lieux:
            return

        self.liste_endroits.ajouter_bandeau(
            self.fct_traduction("recherche_autres_pays")
        )

        for trouve in lieux[:LIMITE_AUTRES_PAYS]:

            # Sous le lieu : la commune qui a permis de le trouver, et le pays
            pays = self.nom_pays(trouve.pays)
            precision = [trouve.nom_trouve, pays]
            if trouve.nom_trouve == trouve.lieu:
                precision = [pays]

            # Chemin complet, de la commune trouvée au pays
            chemin = [trouve.nom_trouve, trouve.lieu, trouve.region, pays]

            self.liste_endroits.ajouter_lieu(
                lieu=(trouve.pays, trouve.clef, trouve.lieu),
                coche=self.est_choisi(trouve.pays, trouve.clef, trouve.lieu),
                precision=", ".join(precision),
                drapeau=self.drapeau(trouve.pays),
            ).setToolTip(" › ".join(dict.fromkeys(chemin)))

        if len(lieux) > LIMITE_AUTRES_PAYS:
            self.liste_endroits.ajouter_note(
                self.fct_traduction("recherche_a_preciser", suffixe="...")
            )

    # 1.2 -- Lieux choisis -----------------------------------------------------

    def changer_lieu(self, pays: str, clef: str, lieu: str | None, coche: bool):
        """Ajoute un lieu au voyage, ou l'en retire."""

        lieux = set(self.dicts_granu[clef].get(pays) or [])
        lieux = lieux | {lieu} if coche else lieux - {lieu}

        # Les pays sont gardés dans l'ordre alphabétique, sans pays vide
        dict_temp = self.dicts_granu[clef] | {pays: sorted(lieux)}
        self.dicts_granu[clef] = {
            x: dict_temp[x] for x in sorted(dict_temp) if x != pays or lieux
        }

        self.maj_etiquettes()

    def retirer_lieu(self, pays: str, clef: str, lieu: str | None):
        """Retire un lieu depuis son étiquette, et le décoche dans la liste."""

        self.changer_lieu(pays, clef, lieu, coche=False)

        for i in range(self.liste_endroits.count()):
            item = self.liste_endroits.item(i)
            if item.data(ROLE_LIEU) == (pays, clef, lieu):
                self.liste_endroits.cocher(item, False)

    def maj_etiquettes(self):
        """Affiche une étiquette par lieu choisi, pays par pays."""

        etiquettes = []
        for clef, lieux_par_pays in self.dicts_granu.items():
            for pays, lieux in lieux_par_pays.items():
                # Un ancien voyage peut contenir un pays sans aucun lieu.
                for lieu in lieux or [None]:
                    nom = self.nom_pays(pays)
                    etiquettes.append(
                        (
                            (pays, clef, lieu),
                            lieu or nom,
                            f"{lieu} › {nom}" if lieu else nom,
                            self.drapeau(pays),
                        )
                    )

        self.etiquettes.afficher(
            sorted(etiquettes, key=lambda x: trier_noms(self.nom_pays(x[0][0])))
        )

    def get_voyage(self):
        """Construit le couple ``(identifiant, voyage)`` à partir du formulaire.

        Les dates sont stockées au format ISO ; si la date de fin est antérieure
        à la date de début, la date de début est conservée comme borne finale. Un
        voyage en cours n'a pas de date de fin.
        """

        # Création de l'identifiant
        clef = voyage_id(
            voyages=self.visites, clef=self.clef, longueur=self.id_longueur
        )

        # Récupération de la date si utilisée
        choix_dates = self.choix_dates.obtenir_valeur(index=True)
        date_debut = date_fin = None
        if choix_dates != SANS_DATE:
            date_debut = self.debut_voyage.obtenir_date_str()
        if choix_dates == PERIODE:
            date_fin = max(date_debut, self.fin_voyage.obtenir_date_str())

        # Création du voyage
        voyage = creer_voyage(
            nom=self.nom_voyage.text(),
            date_deb=date_debut,
            date_fin=date_fin,
            compagnons=self.compagnons_liste.obtenir_liste(),
            regions=self.dicts_granu.get("granu_1", {}),
            departements=self.dicts_granu.get("granu_2", {}),
            langue=self.langue,
            lieu_de_vie=self.choix_type.obtenir_valeur(index=True) == 1,
            note=None if self.est_a_venir() else self.note.note or None,
            commentaire=self.commentaire.obtenir_texte(),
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
        self.filtre_pattern.blockSignals(True)
        self.filtre_pattern.clear()
        self.filtre_pattern.blockSignals(False)

    def keyPressEvent(self, event):
        """Empêche la validation implicite lorsque la touche Entrée est pressée."""
        if event.key() in (Qt.Key.Key_Return, Qt.Key.Key_Enter):
            # On bloque le traitement par défaut de QDialog (qui cliquerait sur un bouton)
            event.ignore()
            return
        super().keyPressEvent(event)
