################################################################################
# Projet de cartes de voyage                                                   #
# _4_Interface/_4_1_Onglets/onglet_4/onglet_4_7                                #
# Onglet 4.7 – Création d'un portrait du voyageur par un modèle local          #
################################################################################


# 0 -- Initialisation ----------------------------------------------------------


import re
from textwrap import dedent

from PyQt6.QtCore import QThread, pyqtSignal
from PyQt6.QtWidgets import QApplication, QVBoxLayout, QWidget

from _0_Utilitaires._0_13_modele_local import LLMClient, tester_ollama
from _0_Utilitaires._0_19_lieux_de_vie import est_lieu_de_vie, garder_voyages
from _0_Utilitaires._0_23_journal import journal
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_7.onglet_4_7_7_scene import (
    SceneParchemin,
)
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_7.onglet_4_7_8_bouton import (
    BoutonPortrait,
)
from _4_Interface._4_1_Onglets.onglet_4.onglet_4_7.onglet_4_7_9_choix_modele import (
    ChoixModele,
)
from constantes import modeles_conseilles_ollama

# Un modèle trop petit pour tous les voyages s'arrête souvent sans rien écrire.
# La demande étant gardée en mémoire, chaque nouvel essai est rapide.
ESSAIS = 3

# Longueur maximale du portrait, en jetons : bien plus que les six phrases demandées
LONGUEUR_MAX = 2000


# 1 -- Description des voyages et des lieux de vie -----------------------------


def decrire_element(nature: str, clef: str, infos: dict) -> str:
    """
    Décrit un voyage ou un lieu de vie en une ligne.

    nature : ce dont il s'agit, rappelé au début de la ligne.
    """

    elements = [f"- {nature} : {infos.get('nom') or clef}"]

    # Gestion des dates
    debut = infos.get("date_debut")
    fin = infos.get("date_fin")

    if debut and fin:
        elements.append(f"({debut})" if debut == fin else f"({debut}→{fin})")
    elif debut:
        elements.append(f"(depuis {debut}, en cours)")
    elif fin:
        elements.append(f"(jusqu'à {fin})")

    # Gestion des compagnons
    compagnons = infos.get("compagnons")
    if compagnons:
        elements.append("Avec : " + ", ".join(compagnons))

    # Gestion des lieux
    lieux = [
        f"{pays}/{','.join(villes)}" if villes else pays
        for granularite in ("granu_2", "granu_1")
        for pays, villes in (infos.get(granularite) or {}).items()
    ]
    if lieux:
        elements.append("Lieux : " + ";".join(lieux))

    return ". ".join(elements)


def compacter_voyages(voyages: dict) -> str:
    """
    Transforme les voyages et les lieux de vie en texte compact pour un LLM.

    Ils sont séparés, et chaque ligne rappelle ce qu'elle décrit : un petit modèle
    perd vite de vue un titre placé loin au-dessus.
    """

    effectues = garder_voyages(voyages)
    habites = {clef: v for clef, v in voyages.items() if est_lieu_de_vie(v)}

    lignes = [f"VOYAGES EFFECTUÉS ({len(effectues)}) :"]
    lignes += [decrire_element("Voyage", clef, v) for clef, v in effectues.items()]

    if habites:
        lignes += ["", f"LIEUX HABITÉS ({len(habites)}), qui ne sont pas des voyages :"]
        lignes += [decrire_element("Lieu habité", k, v) for k, v in habites.items()]

    return "\n".join(lignes)


# 2 -- Classes des Workers pour les Threads ------------------------------------


class RechercheOllama(QThread):
    """Cherche Ollama sans faire attendre l'ouverture de l'application."""

    teste = pyqtSignal(dict)

    def __init__(self, url: str):
        super().__init__()
        self.url = url

    def run(self):
        self.teste.emit(tester_ollama(url=self.url))


class RedactionPortrait(QThread):
    """
    Écrit le portrait dans un autre fil, pour ne pas bloquer la fenêtre.

    Le résultat est vide si le modèle n'a rien écrit, même après plusieurs essais.
    """

    resultat = pyqtSignal(str)
    erreur = pyqtSignal(str)

    def __init__(self, modele, contexte, langue, voyages, timeout, url):
        super().__init__()

        self.modele = modele
        self.contexte = contexte
        self.langue = langue
        self.voyages = voyages
        self.timeout = timeout
        self.url = url

    def run(self):
        """Demande le portrait au modèle local, et transmet sa réponse."""

        try:
            profil_LLM = LLMClient(
                model=self.modele,
                url=self.url,
                timeout=self.timeout,
                contexte=self.contexte,
                temperature=0.5,
                longueur_max=LONGUEUR_MAX,
            )

            profil_LLM.set_langue(langue=self.langue)
            profil_LLM.set_data(data=self.voyages)

            profil_LLM.set_prompt(prompt=dedent("""
                Tu es un spécialiste des voyages.

                À partir de l'historique fourni,
                écris un portrait du voyageur.

                Les données distinguent deux types d'éléments :

                - Les voyages effectués :
                C'est sur eux que porte ton analyse.

                - Les lieux habités :
                Le voyageur y vit ou y a vécu. Ce ne sont pas des voyages :
                ne les compte ni dans la fréquence ou la durée des voyages,
                ni dans les destinations favorites. Ils indiquent d'où partent
                ses voyages et quand il a déménagé.
                Si aucun lieu habité n'est indiqué, n'en parle pas.

                Analyse le profil du voyageur selon les axes suivants :

                - Ses habitudes :
                Analyse la fréquence et la régularité de ses voyages,
                les périodes où il voyage le plus, la répartition entre
                courts séjours et voyages plus longs, les types d'occasions
                qui déclenchent ses déplacements.

                - Ses destinations favorites :
                Identifie les pays, régions ou zones géographiques qui
                reviennent le plus souvent dans son historique.
                Distingue les destinations fréquentes des visites ponctuelles,
                et les voyages proches du lieu habité à cette date des lointains.

                - Son style de voyage :
                Analyse les caractéristiques observables :
                types de destinations, diversité géographique, voyages avec
                des proches lorsque cela est explicitement indiqué,
                séjours urbains, nature, road trips ou expériences particulières.

                - Ses évolutions dans le temps :
                Analyse les changements visibles au fil des années :
                évolution de la fréquence, nouvelles zones visitées,
                apparition de nouveaux types de voyages,
                effet d'un changement de lieu habité.

                Règle d'interprétation :
                Une tendance doit être appuyée par plusieurs éléments.
                Une seule occurrence ne suffit pas pour conclure à une
                préférence ou une habitude.

                Style :
                - Adresse-toi directement au voyageur avec "vous".
                - Ton chaleureux, positif et naturel.
                - Texte fluide de 3 à 6 phrases.
                - Pas de listes à puces.
                - Reste factuel et nuancé.

                Ne fabrique aucune information.
                Ne parle que des voyages effectués et des lieux habités.
            """))

            profil_LLM.creer_prompt_profil()

            for _ in range(ESSAIS):
                portrait = profil_LLM.generate().strip()
                if portrait:
                    break
            else:
                journal.warning("Portrait vide avec le modèle %s", self.modele)

            self.resultat.emit(portrait)

        except Exception as e:
            journal.exception("Création du portrait impossible")
            self.erreur.emit(str(e))


# 3 -- Classe de l'onglet ------------------------------------------------------


class ProfilVoyageurIA(QWidget):
    """Portrait du voyageur, écrit sur un parchemin par un modèle local."""

    langue = "français"
    voyages = ""
    url = "http://localhost:11434/api/generate"

    # Émis lorsque les modèles installés sont connus
    modeles_listes = pyqtSignal()

    def __init__(self, fct_traduction, parent=None, contexte=32768):
        super().__init__(parent=parent)

        self.fonction_traduction = fct_traduction
        self.contexte = contexte
        self.thread_profil = None

        # Le profil a changé pendant la création : le portrait sera ignoré.
        self.portrait_perime = False

        # Bureau et parchemin, avec les commandes dans le tiroir
        self.scene = SceneParchemin()
        self.creer_description_profil_btn = BoutonPortrait()
        self.creer_description_profil_btn.clicked.connect(self.creer_descriptif)
        self.modele = ChoixModele()
        self.scene.commandes.addWidget(self.creer_description_profil_btn, stretch=1)
        self.scene.commandes.addWidget(self.modele)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(self.scene)

        # Les commandes attendent de savoir si Ollama et ses modèles sont là.
        self.ollama_teste = False
        self.clef_probleme = None
        self.modele_voulu = None
        self.creer_description_profil_btn.hide()
        self.modele.hide()

        self.thread_ollama = RechercheOllama(
            url=re.match(r"^([^\d]*\d*)", self.url).group(1)
        )
        self.thread_ollama.teste.connect(self.terminer_test_ollama)
        # Un thread encore actif ferait planter la fermeture de l'application.
        QApplication.instance().aboutToQuit.connect(lambda: self.thread_ollama.wait())
        self.thread_ollama.start()

    # 3.1 -- Recherche d'Ollama ------------------------------------------------

    def terminer_test_ollama(self, test_ollama: dict):
        """Affiche les commandes, ou explique ce qui manque pour les utiliser."""

        self.ollama_teste = True
        self.lister_modeles(liste_modeles_dispo=test_ollama.get("modeles", []))

        if not test_ollama.get("disponible", False):
            self.clef_probleme = "probleme_label_4_7_ollama"
        elif self.modele.count() == 0:
            self.clef_probleme = "probleme_label_4_7_modele"

        if self.clef_probleme is not None:
            self.afficher_probleme()
        else:
            self.choisir_modele_voulu()
            self.creer_description_profil_btn.show()
            self.modele.show()
            self.scene.afficher_accueil()

        self.modeles_listes.emit()

    def afficher_probleme(self):
        """Montre ce qui manque, et les modèles conseillés."""

        self.scene.afficher_message(
            message=self.fonction_traduction(self.clef_probleme),
            categories=self.categories_modeles(),
        )

    # 3.2 -- Paramètres --------------------------------------------------------

    def categories_modeles(self) -> list:
        """Donne les modèles conseillés, sous leur catégorie traduite."""

        return [
            (self.fonction_traduction(categorie, depuis_id=False), modeles)
            for categorie, modeles in modeles_conseilles_ollama.items()
        ]

    def lister_modeles(self, liste_modeles_dispo):
        """Ajoute au sélecteur les modèles installés, sans doublon."""

        self.modele.addItems(sorted(set(liste_modeles_dispo)))

    def set_langue(self, langue):
        """Actualise les textes traduits."""

        self.langue = langue

        self.creer_description_profil_btn.set_textes(
            texte=self.fonction_traduction("creer_description_profil_btn"),
            texte_attente=self.fonction_traduction("attente_label_4_7").strip() + "…",
        )

        self.modele.setToolTip(
            self.fonction_traduction("modele_4_7_tooltip", suffixe=" :\n")
            + "\n".join(
                f"\n  • {categorie}\n" + "\n".join(f"      – {m}" for m in modeles)
                for categorie, modeles in self.categories_modeles()
            )
        )

        self.scene.set_titre(self.fonction_traduction("groupbox_description_profil"))

        if self.clef_probleme is not None:
            self.afficher_probleme()

    def set_voyages(self, voyages: dict):
        """Prépare les voyages et les lieux de vie à transmettre au modèle."""

        self.voyages = compacter_voyages(voyages)

    def initialiser_onglet(self, **kwargs):
        """Revient à l'accueil avec les paramètres du profil fourni."""

        # Pendant une création, terminer_attente se charge de l'affichage.
        if self.thread_profil is not None:
            self.portrait_perime = True
        elif self.ollama_teste and self.clef_probleme is None:
            self.scene.afficher_accueil()

        # Récupération du modèle
        self.modele_voulu = kwargs.get("modele_IA")
        self.choisir_modele_voulu()

    def choisir_modele_voulu(self):
        """Sélectionne le modèle du profil, s'il est installé."""

        if self.modele_voulu is not None:
            self.modele.setCurrentText(self.modele_voulu)

    def get_modele_IA(self):
        """Renvoie le modèle choisi, ou celui du profil tant qu'aucun n'est listé."""

        return self.modele.currentText() or self.modele_voulu or ""

    # 3.3 -- Création du portrait ----------------------------------------------

    def creer_descriptif(self):
        """Lance le modèle dans un thread, pendant que la plume écrit."""

        self.portrait_perime = False
        self._bloquer_commandes(True)
        self.scene.commencer_attente()

        self.thread_profil = RedactionPortrait(
            modele=self.get_modele_IA(),
            contexte=self.contexte,
            langue=self.langue,
            voyages=self.voyages,
            timeout=None,
            url=self.url,
        )

        self.thread_profil.resultat.connect(self.terminer_attente)
        self.thread_profil.erreur.connect(
            lambda message: self.terminer_attente(message, erreur=True)
        )

        self.thread_profil.start()

    def terminer_attente(self, descriptif, erreur=False):
        """Affiche le portrait, ou l'erreur rencontrée, et libère les commandes."""

        # Le thread émet son résultat juste avant de s'achever.
        self.thread_profil.wait()
        self.thread_profil = None
        self._bloquer_commandes(False)

        if self.portrait_perime:
            self.scene.annuler_attente()
        elif descriptif:
            self.scene.livrer(descriptif, erreur=erreur)
        else:
            self.scene.livrer(
                self.fonction_traduction("probleme_label_4_7_vide"),
                erreur=True,
                categories=self.categories_modeles(),
            )

    def _bloquer_commandes(self, attente: bool):
        """Désactive le bouton et le choix du modèle pendant la création."""

        self.creer_description_profil_btn.set_attente(attente)
        self.modele.setEnabled(not attente)
